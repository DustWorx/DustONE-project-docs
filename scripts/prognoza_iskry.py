#!/usr/bin/env python3
"""Moment iskry przy szybkiej zmianie obrotow: ktory pomiar predkosci i jakie okno sygnalu (firmware.md C.1.4, C.1.6).

Dane: zapisy oscyloskopem z Bety 300 RR 2015, 2.12.2026 (fabryczne CDI). Uzwojenie wzbudzajace daje 4 impulsy na
obrot, a dwa ostatnie wypadaja ok. 100 i 10 st. przed wypustem. Odstep miedzy nimi (X) to predkosc walu z tego
samego obrotu, tuz przed iskra; czas wypustu L = X / f(X), f(X) = A (1 - C X^2) - wal zwalnia przy sprezaniu.

A. Trzy sposoby liczenia iskry na zmierzonych obrotach.
B. Model walu dopasowany do pomiaru (opor i sprezanie na jednostke bezwladnosci) - sprawdzenie zgodnosci.
C. Symulacja: nierowne wolne obroty, przegazowki, zablokowane kolo - bledy kata i polozenie sygnalu w oknie.
D. Do jakich obrotow uzywac uzwojenia. E. Wrazliwosc na zalozenia. F. Od ilu stopni liczyc za wczesna iskre.
G. Bledny pojedynczy pomiar odstepu: iskra pozniejsza z dwoch obliczen (uzwojenie, poprzednie obroty) wobec samego uzwojenia.
H. Sygnal walu: miedzy kolejnymi wypustami sa zawsze 4 impulsy uzwojenia - zamiast okna w stopniach.
I. Kontrola sygnalu na liczbie impulsow (firmware.md C.1.6): reakcja na pojedyncze i trwale usterki.
Kat dodatni = iskra za pozno, ujemny = za wczesnie; stopnie walu. Czasy w ms.
Kod wyjscia 1, gdy nowy sposob daje na zmierzonych obrotach blad ponad 1 st. albo w symulacji jazdy bez usterki 3 iskry na 100 obrotow wczesniejsze niz prog F.
Zalozenia: Z64 (moment, bezwladnosc), Z66 (uklad ECU daje impulsy uzwojenia w tych samych miejscach).
"""
import math
import random
import sys

RPM = math.pi / 30
# (okres obrotu od tego wypustu, X przed wypustem, czas wypustu L, od ostatniego impulsu do wypustu); 0 = brak danych
POMIAR = {
    'rozrusznik': [
        (78.14, 43.330, 19.535, 10.423), (43.58, 12.093, 5.954, 1.846), (43.29, 9.896, 4.598, 1.322), (48.94, 10.933, 5.254, 1.533),
        (57.05, 12.266, 6.195, 1.770), (41.46, 14.133, 8.350, 2.323), (33.53, 7.976, 3.584, 0.973), (36.05, 8.501, 3.878, 1.010),
        (38.81, 9.085, 4.156, 1.083), (0.00, 9.738, 4.505, 1.182),],
    'kopniecie 1': [
        (48.19, 20.635, 12.878, 4.013), (34.16, 8.200, 3.857, 1.054), (36.16, 8.626, 4.038, 1.038), (34.04, 9.070, 4.211, 1.078),
        (32.38, 8.083, 3.653, 0.916), (33.92, 8.050, 3.626, 0.900), (36.40, 8.579, 3.897, 0.969), (38.81, 9.163, 4.189, 1.062),
        (42.03, 9.699, 4.471, 1.157), (36.51, 10.528, 4.954, 1.319), (34.64, 8.194, 3.643, 0.931), (0.00, 8.765, 3.954, 1.006),],
    'kopniecie 2': [
        (81.94, 24.122, 18.100, 4.970), (50.26, 16.261, 13.178, 3.176), (34.29, 8.126, 3.805, 1.033), (37.04, 8.696, 4.080, 1.045),
        (39.56, 9.323, 4.365, 1.119), (43.02, 9.870, 4.638, 1.206), (32.43, 10.771, 5.162, 1.386), (28.90, 6.981, 3.098, 0.797),
        (30.58, 7.349, 3.314, 0.815), (32.01, 7.715, 3.482, 0.849), (33.74, 8.037, 3.634, 0.887), (35.93, 8.478, 3.856, 0.946),
        (37.78, 9.006, 4.123, 1.034), (0.00, 9.384, 4.289, 1.095),],
    'wolne obroty': [
        (40.02, 0.000, 6.924, 2.010), (33.76, 8.010, 3.586, 0.936), (36.25, 8.554, 3.877, 0.984), (0.00, 9.131, 4.165, 1.061),],
    '3000': [
        (18.86, 4.672, 2.058, 1.582), (19.20, 4.757, 2.087, 1.600), (19.52, 4.844, 2.127, 1.615), (19.81, 4.917, 2.158, 1.629),
        (20.02, 4.986, 2.186, 1.644), (19.29, 5.029, 2.206, 1.653), (19.07, 4.756, 2.082, 0.507), (0.00, 4.827, 2.108, 0.498),],
}
A_EL, C_SPR = 2.334, 0.00204 / 2.334     # f(X) z pomiaru; X/L = 2,334 (1 - 0,00087 X^2)
UCZ = 0.3                                # udzial poprawki z poprzedniego obrotu
N_MIN = 1200.                            # obr/min chwilowe (15000 / X), ponizej iskra na krawedzi splywu (GMP)
N_UZW = 4000.                            # obr/min, powyzej prognoza z poprzednich obrotow (C.1.4)
X_HAM = 1.15                              # X wobec X z poprzedniego obrotu; powyzej (gwaltowne hamowanie walu) iskra w GMP
LICZ_WCZ = 2.0                           # st., od tylu za wczesna iskra liczy sie do DTC-IGN-07
STAT = 0.3                               # st., blad statyczny z budzetu ECU-IGN-022
# impulsy uzwojenia miedzy kolejnymi wypustami w 11 zapisach i odleglosc ostatniego impulsu od wypustu, st. (2.12.2026)
IMPULSY = [('rozrusznik', 768, 1790, 9, 10.0, 48.0), ('kopniecia', 732, 2076, 24, 9.5, 30.0), ('wolne obroty', 1499, 1777, 3, 9.8, 18.1),
           ('3000', 2997, 3182, 7, 9.6, 30.9), ('5000', 5078, 5209, 6, 34.6, 35.0), ('7000', 7144, 7218, 3, 25.9, 38.4),
           ('najwyzsze', 9466, 9587, 4, 15.4, 38.7), ('kopniecia, zapasowa swieca', 555, 879, 6, 10.7, 22.2)]
KR = 0.5                                 # st., krok symulacji


def f(x, a=A_EL):
    return a * max(1 - C_SPR * x * x, 0.3)


def moment(n):
    return 28 + 12 * min(max((n - 3000) / 3700, 0), 1) if n <= 6700 else max(40 - 5 * (n - 6700) / 1700, 0)


def mapa(n):                             # C.2.1, st. przed GMP
    p = [(2000, 8), (3000, 16), (5000, 16), (6000, 14), (7200, 11)]
    if n <= p[0][0]:
        return p[0][1]
    for (a, x), (b, y) in zip(p, p[1:]):
        if n <= b:
            return x + (y - x) * (n - a) / (b - a)
    return p[-1][1]


def prognozy(r, p, pp, a=A_EL):
    """Czas wypustu trzema sposobami: poprzedni obrot; to samo z korekta okresow (E1); uzwojenie w tym obrocie."""
    e1 = p['L'] * p['T'] / pp['T'] if pp and pp['T'] else None
    u = r['X'] / f(r['X'], a) if r['X'] else None
    if u and p['X'] and 15000 / p['X'] > N_MIN:                              # poprawka z poprzedniego obrotu, gdy wal wtedy nie stawal
        u *= (p['L'] * f(p['X'], a) / p['X']) ** UCZ
    return p['L'], e1, u


def w_gmp(r, p):                         # iskra na krawedzi splywu: wal prawie staje albo gwaltownie hamuje
    return 15000 / r['X'] < N_MIN or r['X'] / p['X'] > X_HAM


def jazda(J, n0, sterow, obr, p_pal=1., rozrzut=0., obc=None, k_mom=1., k_spr=1., ziarno=1):
    """Obroty walu. sterow(t, n) -> otwarcie gazu 0-1; obc(t) -> moment z zewnatrz, Nm. Opor i sprezanie z pomiaru (B)."""
    los = random.Random(ziarno)
    opor, s0, s1 = 290 * J, 2700 * J * k_spr, 55. * k_spr
    w, t, wyn, xa, xb = n0 * RPM, 0., [], None, None
    k, m, kr = math.radians(KR), int(360 / KR), math.radians(90)
    for _ in range(obr):
        t0, n = t, w / RPM
        otw, sila = sterow(t, n), (los.random() < p_pal) * max(0, 1 + los.gauss(0, rozrzut))
        spal = (moment(n) * k_mom * otw + opor) * sila * 360 / 110
        c = (s0 + (s1 - s0) * otw) / kr
        r = dict(t0=t0, X=(xb - xa) * 1e3 if xa else None, g=(t0 - xb) * 1e3 if xb else None, luk=[0.])
        for i in range(m):
            x = i * KR
            if x == 261:
                xa = t
            elif x == 351:
                xb = t
            M = -opor + (spal if 30 <= x < 140 else 0) - (c if x < 30 or x >= 300 else 0) + (c if 30 <= x < 120 else 0)
            if obc:
                M += obc(t)
            w = max(w + M * k / (J * w), 250 * RPM)
            t += k / w
            if x < 90:
                r['luk'].append((t - t0) * 1e3)
        r['L'], r['T'] = r['luk'][int(30 / KR)], (t - t0) * 1e3
        r['n'] = 60000 / r['T']
        wyn.append(r)
    return wyn


def kat(r, czas):                        # polozenie walu po czasie od krawedzi natarcia
    q = r['luk']
    for i in range(1, len(q)):
        if q[i] >= czas:
            return KR * (i - (q[i] - czas) / (q[i] - q[i - 1]))
    return KR * (len(q) - 1)


def ocena(w, n_uzw=N_UZW, dwa=True, blad=1., los=None):
    """Bledy kata starego (E1) i nowego sposobu; polozenie krawedzi natarcia wobec starego okna C.1.6.
    dwa: iskra pozniejsza z dwoch obliczen; blad: mnoznik odstepu impulsow w pojedynczych, losowych obrotach (co >= 25)."""
    los, ost = los or random.Random(7), -99
    st, no, okno, gmp = [], [], [], 0
    for i, (pp, p, r) in enumerate(zip(w, w[1:], w[2:])):
        if not p['X']:
            continue
        q = dict(r)
        q['X'] = r['X'] + los.uniform(-0.01, 0.01)                         # odczyt przetwornika co 10 us
        if blad != 1 and i - ost > 25 and los.random() < 0.05:
            q['X'], ost = q['X'] * blad, i
        _, e1, u = prognozy(q, p, pp, 3.0)
        d = 30 - mapa(60000 / p['T'])
        st.append(kat(r, d / 30 * e1) - d)
        t3 = ppT(w, pp)
        okno.append(abs(360 * (p['T'] - pp['T'] ** 2 / t3) / p['T']) > (20 if 60000 / p['T'] < 2000 else 10) if t3 else False)
        if w_gmp(q, p):
            gmp += 1
            no.append(0.)
        else:
            x = (max(u, e1) if dwa else u) if 15000 / q['X'] < n_uzw else e1
            no.append(min(kat(r, d / 30 * x), 30) - d)
    return st, no, okno, gmp


def ppT(w, pp):
    i = w.index(pp)
    return w[i - 1]['T'] if i else None


def najwiecej(fl, okno=100):
    return max(sum(fl[i:i + okno]) for i in range(max(1, len(fl) - okno + 1)))


def podryad(fl):
    a = b = 0
    for x in fl:
        a = a + 1 if x else 0
        b = max(b, a)
    return b


class Gaz:                               # przegazowki: otwieranie i zamykanie w czasie t_gaz
    def __init__(self, dol, gora, t_gaz):
        self.dol, self.gora, self.tg, self.otw, self.t, self.wl = dol, gora, t_gaz, 0., 0., True

    def __call__(self, t, n):
        if self.wl and n > self.gora:
            self.wl = False
        elif not self.wl and n < self.dol:
            self.wl = True
        self.otw = min(max(self.otw + (1 if self.wl else -1) * (t - self.t) / self.tg, 0), 1)
        self.t = t
        return self.otw


def sytuacje(J, **kw):
    yield 'nierowne wolne obroty', [jazda(J, 1700, lambda t, n: 0.34 if n < 2200 else 0., 200, p_pal=0.27, rozrzut=0.3, ziarno=z, **kw) for z in (1, 2)]
    for n0 in (1200, 1500, 1800):
        yield f'przegazowki od {n0}', [jazda(J, n0, Gaz(n0 + 100, s, g), 220, rozrzut=0.15, **kw) for g in (0.05, 0.15, 0.30) for s in (4000, 7000)]
    for n0 in (2000, 3000, 5000, 8000):
        yield f'zablokowane kolo {n0}', [jazda(J, n0, Gaz(n0, n0 + 1000, 0.15), 200, rozrzut=0.15, ziarno=z, obc=lambda t: -80. if t % 0.5 > 0.42 else 0., **kw) for z in (1, 2)]


PROBY = [('pojedynczy zgubiony impuls uzwojenia', '', dict(zgub=1)), ('pojedynczy dodatkowy impuls', '', dict(dodaj=1)),
         ('pojedynczy zgubiony sygnal czujnika walu', '', dict(bez_zbocza=1)), ('zaklocenie od iskry w kazdym obrocie', '', dict(zakl=(5, 999))),
         ('zaklocenie w polowie obrotu, w kazdym obrocie', '', dict(zakl=(180, 999))), ('stale o jeden impuls za malo', 'DTC-IGN-02', dict(zgub=999)),
         ('stale o jeden impuls za duzo', 'DTC-IGN-02', dict(dodaj=999)), ('przerwa czujnika walu', 'DTC-IGN-01', dict(bez_zbocza=999)),
         ('brak impulsow uzwojenia', 'DTC-IGN-08', dict(zgub=999, wszystkie=True)),
         ('silnik gasnie (ani impulsow, ani zboczy)', '', dict(stop=True))]


def kontrola_sygnalu(zgub=0, dodaj=0, bez_zbocza=0, zakl=None, stop=False, wszystkie=False):
    """Automat C.1.6 na kolejnosci zdarzen: impulsy 280, 215, 140 i 70 st. przed wypustem. Zwraca: obroty bez iskry, z iskra w GMP, kod."""
    zdarz = []
    for n in range(200):
        us = n - 100
        if stop and us >= 0:
            break
        imp = [280, 215, 140, 70]
        if 0 <= us < zgub:
            imp = [] if wszystkie else imp[:2] + imp[3:]
        if 0 <= us < dodaj:
            imp.append(100)
        zdarz += [(n * 360 - x, 'imp') for x in imp]
        if not 0 <= us < bez_zbocza:
            zdarz.append((n * 360, 'zb'))
        if zakl and 0 <= us < zakl[1]:
            zdarz.append((n * 360 + 30 + zakl[0], 'zb'))
    licz, zle, gmp, iskry, puste = 4, 0, 0, 0, 0
    for i, (_, co) in enumerate(sorted(zdarz)):
        if co == 'imp':
            puste = 0
            licz += i > 3                                                  # pierwszy obrot: stan po synchronizacji
            if licz == 9:                                                  # dwa wypusty z rzedu bez sygnalu czujnika
                return 0, gmp, 'DTC-IGN-01'
        elif licz >= 4:
            zle = zle + 1 if licz != 4 else 0
            gmp += licz != 4
            iskry += 1
            licz = 0
            if zle == 2:
                return 0, gmp, 'DTC-IGN-02'
        elif licz == 0:
            puste += 1                                                     # zbocze bez ani jednego impulsu: bez iskry
            if puste == 3:
                return 0, gmp, 'DTC-IGN-08'
    return (100 if stop else 200) - iskry, gmp, ''


def spalanie(iskra, n=3000., t0=330., p0=1.05e5):
    """Jednostrefowy model spalania (Wiebe) przy pelnym gazie: cisnienie szczytowe, bar, i calka samozaplonu
    Douglasa-Eyzata (1,0 = spalanie stukowe). Tylko do porownan: 293 cm3, 72 x 72 mm, 6,5 : 1 po zamknieciu wydechu."""
    A, S, LK, RC = math.pi * 0.072 ** 2 / 4, 0.072, 0.130, 6.5
    zam = 95.                                                              # st. przed GMP, zamkniecie wydechu
    poz = lambda x: S / 2 * (1 - math.cos(math.radians(x))) + LK - math.sqrt(LK ** 2 - (S / 2 * math.sin(math.radians(x))) ** 2)
    v0 = A * poz(zam) / (RC - 1)
    V = lambda x: v0 + A * poz(x)
    p, T, tn, calka, pmax = p0, t0, t0, 0., 0.
    masa = p0 * V(zam) / (287 * t0)
    Q = masa * 0.80 / 15.0 * 43e6 * 0.90                                   # 80 % swiezego ladunku, sprawnosc spalania 90 %
    pocz, dl, kr = -iskra + 8, 45., 0.1                                    # opoznienie zaplonu 8 st., spalanie 45 st.
    xb = lambda x: 0. if x < pocz else 1 - math.exp(-5 * ((x - pocz) / dl) ** 3)
    x = -zam
    while x < 80:
        g = 1.33
        dV, dQ = V(x + kr) - V(x), Q * (xb(x + kr) - xb(x))
        p1 = p + (g - 1) / V(x) * dQ - g * p / V(x) * dV
        tn *= (p1 / p) ** ((g - 1) / g)                                    # niespalona reszta sprezana adiabatycznie
        p = p1
        pmax = max(pmax, p)
        if xb(x) < 0.95:
            tau = 17.68 * (98 / 100) ** 3.402 * (p / 1.01325e5) ** -1.7 * math.exp(3800 / tn)   # ms
            calka += kr / (6 * n) * 1e3 / tau
        x += kr
    return pmax / 1e5, calka


def main():
    ok = True
    print('A. Zmierzone obroty Bety: blad kata iskry zadanej na 8 st. przed GMP (3000: 16 st.)')
    zb = {k: [] for k in ('z poprzedniego obrotu (jak fabryczne CDI)', 'jw. z korekta okresow (dotychczasowy zapis)', 'z uzwojenia, ten sam obrot', 'pozniejsza z dwoch powyzszych (wybrane)')}
    gas = 0
    for nazwa, dane in POMIAR.items():
        w = [dict(T=a, X=b, L=c) for a, b, c, _ in dane]
        for i in range(1, len(w)):
            r, p, pp = w[i], w[i - 1], w[i - 2] if i > 1 else None
            if not (r['X'] and p['X']) or p['L'] > 7.5:                      # pierwsze obroty rozruchu: iskra w GMP
                continue
            if w_gmp(r, p):
                gas += 1
                continue
            d = 14 if nazwa == '3000' else 22
            y = prognozy(r, p, pp)
            for k, v in zip(zb, y + (max(y[2], y[1]) if y[1] else y[2],)):
                if v:
                    zb[k].append(d * (v / r['L'] - 1))
    for k, v in zb.items():
        print(f'   {k:46} obrotow {len(v):2d}  od {min(v):+5.1f} do {max(v):+5.1f}   poza +1/-2 st.: {sum(x < -1 or x > 2 for x in v):2d}')
    print(f'   Obroty z iskra w GMP (wal prawie staje albo gwaltownie hamuje): {gas}')
    ok &= max(map(abs, zb['z uzwojenia, ten sam obrot'])) <= 1 and min(zb['pozniejsza z dwoch powyzszych (wybrane)']) >= -1

    print('\nB. Zgodnosc modelu z pomiarem: stosunek kolejnych okresow bez spalania i spadek predkosci przy sprezaniu')
    w = jazda(0.008, 2100, lambda t, n: 0., 8, p_pal=0.)
    print('   model:  ' + ', '.join(f"{r['n']:.0f}: {r['T'] / p['T']:.2f}" for p, r in zip(w, w[1:]) if 1400 < r['n'] < 2000)
          + '; C = %.5f' % (sum((1 - r['X'] / r['L'] / 3) / r['X'] ** 2 for r in w[1:6]) / 5))
    print('   pomiar: 1950: 1.05, 1870: 1.05, 1780: 1.05, 1670: 1.06, 1590: 1.05, 1545: 1.07, 1430: 1.08; C = %.5f' % C_SPR)

    print('\nC. Symulacja (za wczesne iskry: najwiecej w dowolnych 100 obrotach)')
    print('   sytuacja                J kg m2 | dotychczas: blad kata   sygnal poza oknem pod rzad | nowy sposob: blad kata   > 1 st.  > 2 st. za wczesnie   iskra w GMP')
    naj, licz = 0., 0
    for J in (0.008, 0.0107):
        for nazwa, w in sytuacje(J):
            o = [ocena(x) for x in w]
            s, n = [x for a in o for x in a[0]], [x for a in o for x in a[1]]
            naj = min(naj, min(n))
            zs = max(podryad(a[2]) for a in o)
            w1, w2 = (max(najwiecej([x < -lim for x in a[1]]) for a in o) for lim in (1, LICZ_WCZ))
            licz = max(licz, w2)
            print(f'   {nazwa:23} {J:.4f}  | {min(s):+6.1f} … {max(s):+6.1f}        {zs:2d}{"!" if zs > 1 else " "}                        | {min(n):+5.1f} … {max(n):+5.1f}            {w1:2d}       {w2:2d}                    {100 * sum(a[3] for a in o) / len(n):3.0f} %')
    print('   ! = dotychczasowy zapis zgasilby silnik (DTC-IGN-02: 2 obroty pod rzad)')

    print('\nD. Do jakich obrotow uzywac uzwojenia (0,008 kg m2, najgorsze ze wszystkich sytuacji):')
    dane, dane2 = ([x for _, w in sytuacje(J) for x in w] for J in (0.008, 0.0107))
    for g in (0, 3000, 4000, 5000, 6000):
        o = [ocena(x, g) for x in dane]
        print(f'   do {g:4d}: najwczesniej {min(min(a[1]) for a in o):+5.1f} st., > 1 st. za wczesnie najwyzej {max(najwiecej([x < -1 for x in a[1]]) for a in o)} na 100')

    print('\nE. Wrazliwosc (0,008 kg m2):')
    skr = 0
    for nazwa, kw in (('moment silnika x 1,4', dict(k_mom=1.4)), ('sprezanie x 1,4', dict(k_spr=1.4)), ('sprezanie x 0,7', dict(k_spr=0.7))):
        o = [ocena(x) for _, w in sytuacje(0.008, **kw) for x in w]
        m = min(min(a[1]) for a in o)
        skr = max(skr, max(najwiecej([x < -LICZ_WCZ for x in a[1]]) for a in o))
        print(f'   {nazwa:22} najwczesniej {m:+5.1f} st., > 1 st. za wczesnie najwyzej {max(najwiecej([x < -1 for x in a[1]]) for a in o)} na 100, > 2 st.: {max(najwiecej([x < -2 for x in a[1]]) for a in o)}')

    print('\nF. Prog za wczesnej iskry (DTC-IGN-07)')
    print(f'   najgorszy blad bez usterki: {-naj:.1f} st. (C) + {STAT} st. (blad statyczny) = {-naj + STAT:.1f} st.; prog {LICZ_WCZ:.0f} st.; '
          f'iskier ponad prog na 100 obrotow: {licz} (C), {skr} przy skrajnych zalozeniach (E); tryb zastepczy od 3')
    ok &= -naj + STAT <= LICZ_WCZ and licz == 0 and skr < 3
    b = spalanie(16)
    for d in (1, 2, 3, 5):
        q = spalanie(16 + d)
        t = 0.
        while spalanie(16, t0=330 + t)[1] < q[1]:
            t += 0.5
        print(f'   3000 obr/min, 16 st.: iskra o {d} st. wczesniej = cisnienie szczytowe {100 * (q[0] / b[0] - 1):+.0f} %, sklonnosc do spalania stukowego {100 * (q[1] / b[1] - 1):+.0f} % - tyle co powietrze cieplejsze o {t:.0f} st. C')

    print('\nG. Bledny pomiar odstepu impulsow w pojedynczych obrotach (ok. 2 na 100; oba momenty bezwladnosci, 12 losowan)')
    for dwa in (False, True):
        il = wcz = 0
        mn, na100 = 0., 0
        for J in (0.008, 0.0107):
            zestaw = dane if J == 0.008 else dane2
            for b in (0.8, 0.6):
                for z in range(12):
                    for x in zestaw:
                        n = ocena(x, dwa=dwa, blad=b, los=random.Random(z * 1000 + len(x)))[1]
                        q = [v < -2 for v in n]
                        il, wcz, mn, na100 = il + len(n), wcz + sum(q), min(mn, min(n)), max(na100, najwiecej(q))
        print(f"   {'pozniejsza z dwoch' if dwa else 'samo uzwojenie':19} > 2 st. za wczesnie: {wcz} z {il} obrotow, najgorsza {mn:+.1f} st., najwyzej {na100} na 100")
    ok &= na100 < 3

    print('\nH. Impulsy uzwojenia miedzy kolejnymi wypustami (pomiar)')
    for nazwa, a, b, n, x, y in IMPULSY:
        print(f'   {nazwa:27} {a:4d}-{b:4d} obr/min: {n:2d} obrotow, zawsze 4 impulsy; ostatni {x:.0f}-{y:.0f} st. przed wypustem')
    print(f'   razem {sum(x[3] for x in IMPULSY)} obrotow bez wyjatku')
    print('\nI. Kontrola sygnalu: 200 obrotow przy stalej predkosci, usterka od 100. obrotu')
    print('   usterka                                             bez iskry  w GMP  skutek')
    for nazwa, chce, kw in PROBY:
        brak, gmp, kod = kontrola_sygnalu(**kw)
        ok &= kod == chce
        print(f"   {nazwa:52} {brak:5d} {gmp:6d}   {'gasnie, ' + kod if kod else 'pracuje dalej'}{'' if kod == chce else '  BLAD, oczekiwane: ' + str(chce)}")
    print('OK' if ok else 'PRZEKROCZENIE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
