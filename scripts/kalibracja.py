#!/usr/bin/env python3
"""Kalibracja (firmware.md G): dokładności i granice, z których wynikają kroki w aplikacji.

1. Dane koła: o ile różni się iskra między sztukami MAX9926 i przy innym sygnale czujnika wału (ECU-IGN-037: 0,3°).
2. Sprawdzenie pliku koła na pracującym silniku: długość wypustu zmierzona przez ECU wobec pliku, granica 2°.
3. Najwcześniejszy dopuszczalny koniec wypustu w pliku: iskra przy rozruchu nie może cofnąć wału (model z zaplon_wal.py).
4. Wywrotka: zero czujnika z sześciu położeń ECU, położenie „prosto”, przechył, przy którym ECU gasi; strome podjazdy (ECU-SAF-036).
5. Czujnik biegu: błąd wskazania wobec okienka ±10° (ECU-SEN-021).
6. Obwód koła z pięciu obrotów (ECU-SEN-010).
Karty: AIS2IH DS12421 rev. 4 tab. 3; MLX90316 rev. 011. Kod 1, gdy granica nie jest dotrzymana. Numpy; ok. 15 s.
"""
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zaplon as Z
import zaplon_wal as W

GRANICA_DL = 2.0                     # st., komunikat „dane koła nie pasują”
KONIEC_MAX = 3.0                     # st. przed GMP, najwcześniejszy koniec wypustu w pliku
OKNO = 10.0                          # st. obrotu bębna na bieg
OBR = 1200, 3000, 6000, 10000
bledy = []


def sprawdz(warunek, opis):
    print('   %s %s' % ('OK  ' if warunek else 'BŁĄD', opis))
    if not warunek:
        bledy.append(opis)


# ---------------------------------------------------------------- 1
def katy(n, dolny=.62, udzial=1 / 3, p2=4., wzm=1.):
    """Początek i koniec wypustu [st. przed GMP], jakie widzi ECU przy n obr/min."""
    a, v = np.arange(720) / 8 - 45 + 1 / 16, n * Z.dane()['vr'] * wzm
    f = np.linspace(-45, 45, 90001)
    y = np.interp(f, a, v)
    return 13.9 - f[np.argmax(-y > max(dolny, udzial * (-v).max()))], 13.9 - f[np.argmax(y > p2)]


def sztuki(n, sygnal):
    """Błąd kąta iskry i długości wypustu po zmianie ECU (i sygnału) przy tych samych danych koła; próg 33 % ± 3,3 % — Z75."""
    p0, k0 = katy(n)
    L0, ek, el = p0 - k0, [], []
    for d, u, p2, w in itertools.product((.33, 1.24), (.30, 1 / 3, .367), (3.4, 4.6), sygnal):
        p, k = katy(n, d, u, p2, w)
        el.append(p - k - L0)
        for wyp in ((17,) if n < 5000 else (11, 16)):
            ek.append(p - (p0 - wyp) / L0 * (p - k) - wyp)
    return min(ek), max(ek), min(el), max(el)


# ---------------------------------------------------------------- 2
def dlugosc(a):
    """Mediana długości wypustu z 24 obrotów, liczonej z odstępu impulsów uzwojenia; wał zwalnia i przyspiesza w obrocie."""
    n, am0, m = a
    dt, am, r = 5e-6, am0 * min(1, 700 / n) ** .6, np.random.default_rng(n)
    N, hk = int(24 * 60 / n / dt) + 1, 1 + .01 * r.standard_normal(27)
    X, x = np.empty(N), 60.
    for k in range(N):
        X[k] = x
        x += 6 * n * hk[int(x // 360)] * (1 - am * np.cos(np.radians(x - 13.9))) * dt
    _, e, _, E = Z.sygnaly(X, dt)
    z, _ = Z.jedz(e.tolist(), E, Z.Plytka(**Z.TORY[m]), dt)
    imp, q = np.array(z.imp), []
    for w in z.wynik[3:]:
        i = np.searchsorted(imp, w[2])
        if 0 < i < len(imp):
            q.append(w[3] / (imp[i] - imp[i - 1]) * 90)
    return n, float(np.median(q) - (Z.KAT_F1 - Z.kat_f2(n)))


# ---------------------------------------------------------------- 4
def jed(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def obrot(v, k, a):
    c, s = np.cos(a)[..., None], np.sin(a)[..., None]
    return v * c + np.cross(k, v) * s + k * np.sum(k * v, -1)[..., None] * (1 - c)


def szesc(krzywo, r, ile=4000):
    """Zero i czułość trzech osi z 6 położeń: 6 równań, 6 niewiadomych, położenia krzywe do `krzywo` stopni."""
    S = np.vstack([np.eye(3), -np.eye(3)])
    ez, ec = [], []
    for _ in range(ile):
        o, g = .3 * r.uniform(-1, 1, 3), 1 + .1 * r.uniform(-1, 1, 3)                       # karta: ±300 mg, ±10 %
        A = obrot(S, jed(r.normal(size=(6, 3))), np.radians(r.uniform(0, krzywo, 6))) * g + o + .001 * r.normal(size=(6, 3))
        x = np.linalg.solve(np.c_[A ** 2, A], np.ones(6))
        zero = -x[3:] / 2 / x[:3]
        ez.append(np.abs(zero - o).max())
        ec.append(np.abs(np.sqrt((1 + np.sum(x[3:] ** 2 / 4 / x[:3])) / x[:3]) / g - 1).max())
    return max(ez) * 1e3, max(ec) * 100


def wywrotka(zero, reszta, mocowanie, reka, r, n=4000):
    """Zakres prawdziwego przechyłu, przy którym ECU liczy 65°. mocowanie = None: z zapisem „prosto”, trzymanym ±reka."""
    poz = lambda: jed(np.c_[r.normal(size=(n, 2)), np.zeros(n)])
    znak = lambda: np.sign(r.uniform(-1, 1, (n, 3)))
    pion, os_ = np.tile([0, 0, 1.], (n, 1)), poz()
    o, d = zero * znak(), reszta * znak()
    odn = obrot(pion, poz(), np.full(n, np.radians(reka))) + o if mocowanie is None else obrot(pion, poz(), np.full(n, np.radians(mocowanie)))
    th = np.arange(0, 180, .25)
    kat = np.array([np.sum(jed(obrot(pion, os_, np.full(n, np.radians(t))) + o + d) * jed(odn), -1) for t in th])
    g = th[(np.degrees(np.arccos(np.clip(kat, -1, 1))) > 65).argmax(0)]
    return g.min(), g.max()


def podjazd(prog, przysp):
    """Najłagodniejszy podjazd [st.], na którym przy przyspieszeniu `przysp` g ECU widzi przechył > prog (ważny przy 0,8–1,2 g)."""
    s = np.radians(np.arange(0, 90, .1))
    wzdluz, prost = np.sin(s) + przysp, np.cos(s)
    m = np.hypot(wzdluz, prost)
    zle = (np.degrees(np.arctan2(wzdluz, prost)) > prog) & (m >= .8) & (m <= 1.2)
    return float(np.degrees(s[zle.argmax()])) if zle.any() else None


def main():
    r = np.random.default_rng(1)
    with ProcessPoolExecutor(10) as pp:
        fd = [pp.submit(dlugosc, (n, a, m)) for n in (3000, 4000, 6000) for a in (.15, .25, .35) for m in range(len(Z.TORY))]
        fo = {a: pp.submit(W.odbicie, a) for a in (None, KONIEC_MAX, KONIEC_MAX + 1)}
        dl, odb = [f.result() for f in fd], {a: f.result()[1:] for a, f in fo.items()}

    print('1. Dane koła a sztuka ECU (błąd kąta iskry, + = wcześniej)')
    zap, roz = [], []
    for n in OBR:
        a, b = sztuki(n, (1.,)), sztuki(n, (.8, 1.2))
        zap.append(max(-a[0], a[1]))
        roz.append(max(-b[2], b[3]) if 3000 <= n <= 6000 else 0)
        print('   %5d obr/min: inne ECU %+.2f…%+.2f°, także inny sygnał ±20 %% %+.2f…%+.2f°' % (n, a[0], a[1], b[0], b[1]))
    sprawdz(max(zap) <= .3, 'po wymianie samego ECU ≤ 0,3° (jest %.2f°; z dokładnością pomiaru 0,15° razem %.2f°)' % (max(zap), max(zap) + .15))

    print('2. Długość wypustu zmierzona przez ECU na pracującym silniku minus długość z pliku')
    for n in (3000, 4000, 6000):
        q = [d for m, d in dl if m == n]
        print('   %5d obr/min: %+.2f…%+.2f°' % (n, min(q), max(q)))
    lo, hi = min(d for _, d in dl) - max(roz), max(d for _, d in dl) + max(roz)
    sprawdz(-GRANICA_DL < lo and hi < GRANICA_DL, 'dobry plik, najgorsza sztuka i sygnał: %+.2f…%+.2f° — bez komunikatu przy granicy %g°' % (lo, hi, GRANICA_DL))
    zly = GRANICA_DL - min(d for _, d in dl), GRANICA_DL + max(d for _, d in dl)
    k = (Z.KAT_F1 - 17) / (Z.KAT_F1 - Z.kat_f2(3000))
    print('   wykrywany błąd długości w pliku: od %.1f° (za krótki) albo %.1f° (za długi), czyli iskra przesunięta o %.1f–%.1f°' % (*zly, zly[0] * k, zly[1] * k))

    print('3. Koniec wypustu w pliku a cofnięcie wału przy rozruchu (% prób, które bez iskry przeszłyby GMP)')
    dobre, X, M = odb[None]
    for al in (KONIEC_MAX, KONIEC_MAX + 1):
        zle = [100 * float((s & ~odb[al][0]).sum() / s.sum()) for lo_, hi_ in ((300, 500), (500, 650), (650, 900), (900, 1200))
               for s in (dobre & (X >= lo_) & (X < hi_) & (M == 0), dobre & (X >= lo_) & (X < hi_) & (M > 0)) if s.any()]
        print('   koniec %g° przed GMP: najgorzej %.1f %%' % (al, max(zle)))
        if al == KONIEC_MAX:
            sprawdz(max(zle) == 0, 'do %g° przed GMP wał nie cofa się ani razu' % al)

    print('4. Wywrotka (próg 65°)')
    ez, ec = szesc(30, r)
    sprawdz(ez <= 5 and ec <= .5, 'sześć położeń, każde krzywe do 30°: zero ≤ %.1f mg, czułość ≤ %.2f %%' % (ez, ec))
    reszta = ez / 1e3 + .0002 * 60                                     # karta: 0,2 mg/K, 60 K różnicy
    opcje = (('bez kalibracji, ECU równo, zero 300 mg (karta)', (.3, 0, 0, 0)), ('bez kalibracji, ECU krzywo o 15°', (.02, 0, 15, 0)),
             ('tylko „prosto” ±3°, zero 300 mg', (.3, .012, None, 3)), ('tylko „prosto” ±3°, zero 20 mg (typowo)', (.02, .012, None, 3)),
             ('sześć położeń i „prosto” ±3°', (0, reszta, None, 3)), ('jw., zero przesunięte później o 50 mg', (0, .05, None, 3)))
    for nz, a in opcje:
        g = wywrotka(*a, r)
        print('   %-48s gasi od %.0f–%.0f°' % (nz, *g))
        if nz.startswith('sześć'):
            prog = g[0]
            sprawdz(g[0] >= 60 and g[1] <= 70, 'po obu krokach 65 ± 5°')
    for a in (0, .1, .2, .3):
        s = podjazd(prog, a)
        print('   podjazd lub zjazd z przyspieszeniem %.1f g: %s' % (a, 'ECU liczy czas od %.0f°' % s if s else 'nigdy (kąt nieważny powyżej 1,2 g)'))
        sprawdz(s is None or s >= 55, 'zbocze 50° (119 %) nie daje wywrotki') if a == .2 else None

    print('5. Czujnik biegu MLX90316 w wersji -200 (0,5–4,5 V na 360°)')
    mv, lsb = .8 * 5000 / 360, 3300 / 4096
    skl = (('dryf układu', .3), ('stopień wyjściowy 0,3 % VDD', 15 / mv), ('czułość', .1), ('stosunek do zasilania 0,1 % VDD', 5 / mv),
           ('szum', .06), ('ADC 4 kody', 4 * lsb / (mv * 10 / 57)))
    suma = sum(b for _, b in skl)
    print('   %.1f mV/°, %.1f kodu/°; ' % (mv, mv * 10 / 57 / lsb) + ', '.join('%s %.2f°' % x for x in skl))
    sprawdz(suma <= OKNO / 2, 'suma %.1f° przy okienku ±%g°' % (suma, OKNO))
    sprawdz(300 + 2 * (OKNO + suma) <= 360, 'położenia 1…6 co 60° z okienkami zajmują %.0f° z 360°' % (300 + 2 * (OKNO + suma)))

    print('6. Obwód koła 2180 mm z pięciu obrotów')
    e5, e1 = 100 * 15 / (5 * 2180), 100 * 15 / 2180
    sprawdz(e5 <= .2, 'błąd miarki i znaków 15 mm daje %.2f %% (z jednego obrotu %.1f %%), granica ECU-SEN-010 2 %%' % (e5, e1))

    print('\n' + ('BŁĘDY: %d' % len(bledy) if bledy else 'Wszystkie granice dotrzymane.'))
    return 1 if bledy else 0


if __name__ == '__main__':
    sys.exit(main())
