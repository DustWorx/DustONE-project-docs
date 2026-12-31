#!/usr/bin/env python3
"""Zapłon wariantu A a ruch wału: słabe kopnięcia, cofanie, zablokowane koło, skutek za wczesnej iskry (firmware.md C.1.4–C.1.9).

Zasada zapłonu i próby na pomiarach: scripts/zaplon.py. Tutaj to, czego w pomiarach nie ma — wał liczony ze sprężania, tarcia i spalania.
A. Losowe słabe kopnięcia i puszczony rozrusznik: pełny program na modelu płytki; iskry do przodu, iskry przy cofaniu.
B. Za wczesna iskra przy rozruchu: ile razy cofa wał, który bez niej przeszedłby GMP (dlatego koniec wypustu ma stały próg 4 V, arkusz 4.1).
C. Jazda, przegazówki, zablokowane koło: błąd kąta i liczba iskier > 2° za wcześnie na 100 obrotów (DTC-IGN-07), z granicą 1,15 i bez.
D. Wał zatrzymywany z zewnątrz: ile razy iskra cofa wał — zasada, bez granicy 1,15, zwłoka z poprzedniego wypustu jak w fabrycznym CDI.
E. Najmniejsza prędkość, przy której wał z iskrą z mapy przechodzi GMP (skąd próg 1200 obr/min). F. Co daje iskra 1–5° za wcześnie.
Model: 293 cm³ (72 × 72 mm, korbowód 130 mm), 6,5–7,2 : 1 od zamknięcia wydechu 95° przed GMP, spalanie Wiebego 40–55°, tarcie 2,3–5 Nm,
bezwładność 0,008–0,0107 kg·m² (Z64). Uproszczony: do porównania zasad, nie do kąta w silniku. Kod 1 przy przekroczeniu granic. Numpy; ok. 70 s.
"""
import itertools
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zaplon as Z

R, LK, ZAM, P0, G = 0.036, 0.130, math.radians(95.), 1e5, 1.33
AT = math.pi * 0.072 ** 2 / 4
RPM = math.pi / 30
TA, TB, TK = Z.KAT_F1, -.4, 13.9          # st. przed GMP: początek, koniec wypustu, koło 90° uzwojenia
IMP = int(Z.KAT_IMP)                      # st. przed GMP: ostatni początek impulsu uzwojenia (75–79° od 1300 obr/min, 77–87° przy 400–800); poprzednie co 90°
poz = lambda x: R * (1 - np.cos(x)) + LK - np.sqrt(LK ** 2 - (R * np.sin(x)) ** 2)
dpoz = lambda x: R * np.sin(x) + R * R * np.sin(x) * np.cos(x) / np.sqrt(LK ** 2 - (R * np.sin(x)) ** 2)


# ---------------------------------------------------------------- A
def paczka(a):
    ziarno, ile, noga = a
    r = np.random.default_rng(ziarno)
    U = lambda p, q: r.uniform(p, q, ile)
    J, nap, rc, tar = U(.008, .0107), r.choice([0., .5, .8, 1.], ile, p=[.1, .3, .3, .3]), U(6.5, 7.2), U(2.3, 5.)
    x, w = np.radians(U(-500, -200)), np.full(ile, 1e-3)
    if noga:
        M, odj, tk, nk = U(12, 60), np.radians(U(-300, 10)), U(.02, .5), 1500        # noga odjeżdża w losowym miejscu
    else:
        M, odj, tk, nk = U(25, 45), np.full(ile, 99.), U(.05, .9), 1300              # przycisk puszczony w losowej chwili
    dt, N = 2e-5, 37500
    VO = AT * poz(ZAM) / (rc - 1)
    VZ = VO + AT * poz(ZAM)
    X, W = np.empty((N // 2, ile), np.float32), np.empty((N // 2, ile), np.float32)
    for j in range(N):
        y = (x + np.pi) % (2 * np.pi) - np.pi
        gz = np.where(np.abs(y) < ZAM, (P0 * nap * (VZ / (VO + AT * poz(y))) ** G - P0 * (nap > 0)) * AT * dpoz(y), 0.)
        mm = np.where((x < odj) & (j * dt < tk) & (w >= 0), M * np.clip(1 - w / RPM / nk, 0, 1), 0)
        w = w + (gz - np.sign(w) * tar + mm) / J * dt
        w = np.where((np.abs(w) < .3) & (np.abs(gz + mm) < tar), 0, w)
        x = x + w * dt
        if j % 2 == 0:
            X[j // 2], W[j // 2] = np.degrees(x), w / RPM
    d, o, kody = Z.dane(), [], []
    for k in range(ile):
        f = X[:, k] + TK
        e = W[:, k] * np.interp(f % 90, np.arange(360) / 4 + .125, d['sem'], period=90)
        v = W[:, k] * np.interp((f + 180) % 360 - 180, np.arange(720) / 8 - 45 + 1 / 16, d['vr'], left=0, right=0)
        E = Z.zdarzenia(v, None, 4e-5, r.choice([.33, .62, 1.24]), r.choice([3.4, 3.9, 4.6]))
        e = np.interp(np.arange(len(e) * 4) * 1e-5, np.arange(len(e)) * 4e-5, e)
        z, isk = Z.jedz(e.tolist(), E, Z.Plytka(**Z.TORY[r.integers(3)]), 1e-5, not noga, None if noga else tk[k])
        kody += z.kody
        F1 = [(t, i) for i, (t, c) in enumerate(E) if c == 'F1']
        for g, (t1, i) in enumerate(F1):
            nx = F1[g + 1][0] if g + 1 < len(F1) else 9.
            t2 = next((t for t, c in E[i:] if c == 'F2' and t < nx), None)
            if t2 is None or W[int(t1 / 4e-5), k] <= 0:
                continue
            tyl = any(q[1] == 'tył' and abs(q[2] - t1) < 5e-4 for q in z.wynik)
            o.append((W[int(t2 / 4e-5), k] < 0, any(t1 < t < min(nx, t2 + .02) for t, _ in isk), max([V for t, V in isk if t1 < t < nx] or [0.]), tyl))
    return noga, o, kody


# ---------------------------------------------------------------- B
KATY = 0., 3., 6., 9., 12., 16.


def odbicie(al):
    q = np.array(list(itertools.product((.008, .0107), (.8, 1.), (6.5, 7.2), (2.3, 5.), (40., 55.), (0., 25., 35., 45.), range(200, 1201, 20))), float)
    J, nap, rc, tar, sp, M, n0 = q.T
    n = len(q)
    V0 = AT * poz(ZAM) / (rc - 1)
    V = lambda x: V0 + AT * poz(x)
    Q = nap * P0 * V(ZAM) / (287 * 330) * .8 / 15.5 * 43e6 * .85 * .8
    x, w, p, dt = np.full(n, np.radians(-130.)), n0 * RPM, nap * P0, 4e-5
    ti, tb, xb, kon, t4, t = np.full(n, np.inf), np.ones(n), np.zeros(n), np.zeros(n, int), np.full(n, np.nan), 0.
    for _ in range(6000):
        a = kon == 0
        if not a.any():
            break
        if al is not None:
            z = a & (x >= -np.radians(al)) & np.isinf(ti) & (w > 0)
            nt = np.maximum(w[z] / RPM, 250)
            ti[z], tb[z] = t, sp[z] * (nt / 1500) ** .4 / (6 * nt)
        s = np.where(np.isfinite(ti), np.clip((t - ti) / tb - .12, 0, 1), 0)
        b = 1 - np.exp(-5 * s ** 3)
        x1, g = x + w * dt, np.abs(x) < ZAM
        p = np.where(a & g, p * (V(x) / V(x1)) ** G + (G - 1) * Q * np.maximum(b - xb, 0) / V(x1), p)
        xb = np.maximum(xb, b)
        mm = np.where((M > 0) & (w >= 0), M * np.clip(1 - w / RPM / 1300, 0, 1), 0)
        w = np.where(a, w + (np.where(g, (p - P0) * AT * dpoz(x), 0) - np.sign(w) * tar + mm) / J * dt, w)
        x, t = np.where(a, x1, x), t + dt
        t4 = np.where(np.isnan(t4) & (x >= -np.radians(40)), t, t4)
        kon = np.where(a & (x > np.radians(60)), 1, np.where(a & (w < 0) & (x < -np.radians(40)), 2, kon))
    return al, kon == 1, 15 / t4, M


# ---------------------------------------------------------------- C
KR, POC = .5, 38.                         # krok i początek obrotu w modelu, st. przed GMP (tuż przed wypustem)


def moment(n):
    return 28 + 12 * min(max((n - 3000) / 3700, 0), 1) if n <= 6700 else max(40 - 5 * (n - 6700) / 1700, 0)


def jazda(J, n0, sterow, obr, p_pal=1., rozrzut=0., obc=None, k_mom=1., k_spr=1., ziarno=1):
    """sterow(t, n) -> gaz 0–1; obc(t) -> moment z zewnątrz. Opór i sprężanie dopasowane do pomiaru 2.12.2026."""
    los = random.Random(ziarno)
    opor, s0, s1 = 290 * J, 2700 * J * k_spr, 55. * k_spr
    w, t, wyn, imp = n0 * RPM, 0., [], []
    k, kr = math.radians(KR), math.radians(90)
    for _ in range(obr):
        t0, n = t, w / RPM
        otw, sila = sterow(t, n), (los.random() < p_pal) * max(0, 1 + los.gauss(0, rozrzut))
        spal = (moment(n) * k_mom * otw + opor) * sila * 360 / 110
        c, luk, przed = (s0 + (s1 - s0) * otw) / kr, [0.], list(imp)
        for i in range(int(360 / KR)):
            x = (i * KR - POC) % 360                                  # 0 = GMP
            if (x + IMP) % 90 == 0:
                imp = imp[-3:] + [t]
            M = -opor + (spal if x < 110 else 0) - (c if x >= 270 else 0) + (c if x < 90 else 0) + (obc(t) if obc else 0.)
            w = max(w + M * k / (J * w), 250 * RPM)
            t += k / w
            if i * KR < 60:
                luk.append(t - t0)
        wyn.append(([q - t0 for q in przed], luk))
    return wyn


def czas(luk, st):
    q = (POC - st) / KR
    i = int(q)
    return luk[i] + (luk[i + 1] - luk[i]) * (q - i)


def kat(luk, t):
    i = min(max(int(np.searchsorted(luk, t)), 1), len(luk) - 1)
    return POC - KR * (i - (luk[i] - t) / (luk[i] - luk[i - 1]))


class Gaz:                                # przegazówki: otwieranie i zamykanie w czasie tg
    def __init__(s, dol, gora, tg):
        s.dol, s.gora, s.tg, s.otw, s.t, s.wl = dol, gora, tg, 0., 0., True

    def __call__(s, t, n):
        s.wl = n <= s.gora if s.wl else n < s.dol
        s.otw = min(max(s.otw + (1 if s.wl else -1) * (t - s.t) / s.tg, 0), 1)
        s.t = t
        return s.otw


SYT = ('wolne obroty i przegazówki', {}), ('moment × 1,4', dict(k_mom=1.4)), ('sprężanie × 1,4', dict(k_spr=1.4)), ('sprężanie × 0,7', dict(k_spr=.7)), \
      ('koło blokowane, 80 Nm', 80.), ('koło blokowane, 160 Nm', 160.), ('koło blokowane, 300 Nm', 300.)


def przejazdy(J, co):
    if isinstance(co, dict):
        for z in (1, 2):
            yield jazda(J, 1700, lambda t, n: .34 if n < 2200 else 0., 200, p_pal=.27, rozrzut=.3, ziarno=z, **co)
        for n0, g, s in itertools.product((1200, 1500, 1800), (.05, .15, .30), (4000, 7000)):
            yield jazda(J, n0, Gaz(n0 + 100, s, g), 220, rozrzut=.15, **co)
    else:
        cz = 6.4 / co                                                 # im mocniejsze hamowanie, tym krótsze
        for n0, z in itertools.product((1500, 2000, 3000, 5000, 8000), (1, 2)):
            yield jazda(J, n0, Gaz(n0, n0 + 1000, .15), 200, rozrzut=.15, ziarno=z, obc=lambda t: -co if t % .5 > .5 - cz else 0.)


def bledy(a):
    """Błędy kąta iskier z mapy wg zasady; najwięcej > 2° za wcześnie w 100 obrotach; iskry na końcu wypustu."""
    i, J = a
    W = list(przejazdy(J, SYT[i][1]))
    o = {}
    for ham in (Z.X_HAM, 9.):
        B, kon, naj2 = [], 0, 0
        for w in W:
            los, wyp, Xq, zle = random.Random(3), [], None, []
            for nr, (imp, luk) in enumerate(w[1:]):
                if len(imp) < 4:
                    continue
                f1, D = czas(luk, TA), czas(luk, TB) - czas(luk, TA)
                X = (f1 - imp[3] + los.uniform(-5e-6, 5e-6)) * 90 / (IMP - TA)        # od początku impulsu do początku wypustu, przeliczone na 90°
                if X <= Z.X_WOLNO and len(wyp) > 1 and Xq and X <= ham * Xq:
                    m = Z.mapa(15 / (imp[3] - imp[2]))
                    k = kat(luk, f1 + sorted(wyp)[len(wyp) // 2] * X * (TA - m) / (TA - TB))
                    B.append((k - m, k))
                    zle += [nr] * (k - m > 2)
                else:
                    kon += 1
                wyp = (wyp + [D / X])[-3:] if X <= 1.3 * Z.X_WOLNO else []
                Xq = X
            naj2 = max([naj2] + [sum(n <= q < n + 100 for q in zle) for n in zle])
        o[ham] = min(B)[0], max(B)[0], max(k for _, k in B), min(k for _, k in B), naj2, len(B), kon
    return i, o


# ---------------------------------------------------------------- D, E
def symul(n0, M, poc, nap, faza, J, zasada, al=None, sp=50., rc=6.5, tar=2.3):
    """Dwa równe obroty n0, od położenia poc [st. przed GMP] stały moment M z zewnątrz; w ostatnim obrocie gaz w cylindrze i spalanie.
    zasada: 'ecu', 'bez 1,15', 'fabryka' (zwłoka z poprzedniego wypustu, bez progów), 'brak' iskry, 'zawsze' (iskra al st. przed GMP).
    Zwraca: przeszedł GMP, prędkość wału w chwili iskry [obr/min]."""
    n = len(n0)
    V0 = AT * poz(ZAM) / (rc - 1)
    V = lambda x: V0 + AT * poz(x)
    x, w, t = np.full(n, -math.radians(550.)), n0 * RPM, np.zeros(n)
    prz = {'3p': -(faza + 450), '4p': -(faza + 360), 'Fp': np.full(n, -TA - 360), 'Kp': np.full(n, -TB - 360),
           '3': -(faza + 90), '4': -faza, 'F': np.full(n, -TA), 'K': np.full(n, -TB)}
    tz = {k: np.full(n, np.nan) for k in prz}
    ti, wi = np.full(n, np.inf), np.full(n, np.nan)
    p, Q = nap * P0, nap * P0 * V(-ZAM) / (287 * 330) * np.where(nap > .7, .8, .6) / 15.5 * 43e6 * .85 * .8
    xb0, tb, kon, zrob = np.zeros(n), np.ones(n), np.zeros(n, int), np.zeros(n, bool)
    al = np.array([Z.mapa(v) for v in n0]) if al is None else al
    c1 = nap * 36 / (np.pi / 2)                                       # sprężanie w poprzednim obrocie, J/rad
    for _ in range(9000):
        act = kon == 0
        if not act.any():
            break
        xs, dt = np.degrees(x), np.clip(math.radians(.5) / np.maximum(np.abs(w), 1e-3), 5e-6, 1e-4)
        ig = act & (t >= ti) & np.isnan(wi)
        if ig.any():
            wi[ig] = w[ig] / RPM
            nt = np.maximum(np.abs(wi[ig]), 250)
            tb[ig] = sp * (nt / 1500) ** .4 / (6 * nt)
        s = np.where(np.isnan(wi), 0, (np.where(np.isinf(ti), 0, t - ti)) / tb - .12)
        xb = np.where(s > 0, 1 - np.exp(-5 * np.clip(s, 0, 1) ** 3), 0)
        gaz, ham = x > -ZAM, -xs <= poc
        Mg = np.where(gaz, (p - P0) * AT * dpoz(x), np.where((xs < -360) & (xs > -450), -c1, np.where((xs > -360) & (xs < -270), c1, 0)))
        w1 = w + (Mg - np.sign(w) * tar * ham + np.where((w > 0) & ham, M, 0)) / J * dt
        x1 = x + w * dt * act
        for k, q in prz.items():
            c = act & np.isnan(tz[k]) & (xs < q) & (np.degrees(x1) >= q)
            if c.any():
                tz[k][c] = t[c] + (np.radians(q[c]) - x[c]) / np.maximum(w[c], 1e-6)
        if zasada == 'zawsze':
            ti = np.where(act & (-xs <= al) & np.isinf(ti), t, ti)
        elif zasada != 'brak':
            now = act & np.isfinite(tz['F']) & ~zrob
            if now.any():
                X, Xp, Dp = (tz['F'] - tz['4']) * 90 / (IMP - TA), (tz['Fp'] - tz['4p']) * 90 / (IMP - TA), tz['Kp'] - tz['Fp']
                if zasada == 'fabryka':
                    z = (TA - al) / (TA - TB) * Dp
                else:
                    z = np.where((X > Z.X_WOLNO) | (zasada == 'ecu') & (X > Z.X_HAM * Xp), np.inf, Dp / Xp * X * (TA - al) / (TA - TB))
                ti, zrob = np.where(now, tz['F'] + z, ti), zrob | now
            ti = np.where(act & zrob & np.isfinite(tz['K']) & np.isinf(ti), tz['K'], ti)       # koniec wypustu do przodu
        pg = act & gaz
        p = np.where(pg, p * (V(x) / V(x1)) ** G + (G - 1) * Q * (xb - xb0) / V(x1), p)
        xb0 = np.maximum(xb0, xb)
        x, w, t = np.where(act, x1, x), np.where(act, w1, w), np.where(act, t + dt, t)
        kon = np.where((kon == 0) & (x >= math.radians(3)), 1, kon)
        kon = np.where((kon == 0) & (w < 0) & (x < -ZAM), 2, kon)
    return kon == 1, wi


def stop(a):
    J, M = a
    q = np.array(list(itertools.product(range(1000, 5001, 200), range(0, 400, 16), (.5, 1.), (0, 3, 9))), float)
    d = q[:, 0], np.full(len(q), -M), q[:, 1], q[:, 2], IMP + q[:, 3], J
    bez = symul(*d, 'brak')[0]
    return len(q), {z: int((bez & ~symul(*d, z)[0]).sum()) for z in ('ecu', 'bez 1,15', 'fabryka')}


PE = [('typowo, pełny gaz', dict(J=.0095, sp=55.), 0., 17.), ('najgorzej: lekki wał, sprężanie 7,2 : 1, szybkie spalanie, zimny olej', dict(J=.008, rc=7.2, sp=40., tar=5.), 0., 17.),
      ('najgorzej i napęd hamuje 10 Nm', dict(J=.008, rc=7.2, sp=40., tar=5.), -10., 17.), ('najgorzej, bez iskry', dict(J=.008, rc=7.2, sp=40., tar=5.), 0., 0.)]


def najmniej(a):
    """Najmniejsza prędkość, jaką mierzy ECU (średnia 76–32° przed GMP), przy której wał przechodzi GMP."""
    nz, kw, M, iskra = a
    kw = dict(kw)
    N, J = np.arange(300., 1600., 10.), kw.pop('J')
    e = np.ones(len(N))
    k = symul(N, e * M, e * IMP, e, e * IMP, J, 'zawsze' if iskra else 'brak', al=e * iskra, **kw)[0]
    V0 = AT * float(poz(ZAM)) / (kw['rc'] - 1 if 'rc' in kw else 5.5)

    def sr(n0):
        x, w, t, dt = -math.radians(IMP), n0 * RPM, 0., 5e-5
        while x < -math.radians(TA):
            F = 0. if x < -ZAM else (P0 * ((V0 + AT * float(poz(ZAM))) / (V0 + AT * float(poz(x)))) ** G - P0) * AT * float(dpoz(x))
            x, w, t = x + w * dt, w + (F - kw.get('tar', 2.3) + M) / J * dt, t + dt
            if w <= 0:
                return 0.
        return (IMP - TA) / 6 / t
    return nz, max([sr(v) for v, q in zip(N, k) if not q] or [0.])


# ---------------------------------------------------------------- F
def spalanie(iskra, n=3000., t0=330., p0=1.05e5):
    """Jednostrefowy model spalania przy pełnym gazie: ciśnienie szczytowe [bar] i całka samozapłonu Douglasa–Eyzata. Tylko do porównań."""
    zam, v0 = 95., AT * poz(ZAM) / 5.5
    V = lambda x: v0 + AT * poz(np.radians(x))
    p, tn, calka, pmax, kr = p0, t0, 0., 0., .1
    Q = p0 * V(zam) / (287 * t0) * .80 / 15. * 43e6 * .90
    xb = lambda x: 0. if x < -iskra + 8 else 1 - math.exp(-5 * ((x + iskra - 8) / 45.) ** 3)
    for x in np.arange(-zam, 80., kr):
        p1 = p + (G - 1) / V(x) * Q * (xb(x + kr) - xb(x)) - G * p / V(x) * (V(x + kr) - V(x))
        tn *= (p1 / p) ** ((G - 1) / G)
        p = p1
        pmax = max(pmax, p)
        if xb(x) < .95:
            calka += kr / (6 * n) * 1e3 / (17.68 * .98 ** 3.402 * (p / 1.01325e5) ** -1.7 * math.exp(3800 / tn))
    return pmax / 1e5, calka


def main():
    ok = True
    with ProcessPoolExecutor(min(12, max(1, (os.cpu_count() or 2) - 3))) as pp:
        fa = [pp.submit(paczka, (i, 40, noga)) for noga in (True, False) for i in range(14)]
        fb = [pp.submit(odbicie, al) for al in (None,) + KATY]
        fc = [pp.submit(bledy, (i, J)) for i in range(len(SYT)) for J in (.008, .0107)]
        fd = [pp.submit(stop, a) for a in itertools.product((.008, .0107), (10., 40., 80.))]
        fe = [pp.submit(najmniej, a) for a in PE]

        print('A. Losowe słabe kopnięcia (12–60 Nm) i rozrusznik (25–45 Nm, puszczany w losowej chwili), tor płytki i skrajne progi czujnika')
        R_ = [f.result() for f in fa]
        for noga, nz in ((True, 'kopnięcia'), (False, 'rozrusznik')):
            o, kody = [q for a, b, _ in R_ if a == noga for q in b], [q for a, _, c in R_ if a == noga for q in c]
            p, c = [q for q in o if not q[0]], [q for q in o if q[0]]
            print(f'   {nz:11} wypust do przodu {len(p)}, iskra {sum(q[1] for q in p)} ({100 * sum(q[1] for q in p) / len(p):.0f} %), błędnie uznane za cofanie {sum(q[3] for q in p)} | wał zawrócił w wypuście {len(c)}, iskra {sum(q[1] for q in c)}'
                  f' | kondensator do {max(q[2] for q in o):.0f} V | kody {len(kody) or "brak"}')
            ok &= not kody and not any(q[1] for q in c) and sum(q[1] for q in p) > .8 * len(p) and sum(q[3] for q in p) <= .002 * len(p)

        print('\nB. Iskra za wcześnie przy rozruchu: cofa wał, który bez niej przeszedłby GMP [% przypadków]; prędkość 130–40° przed GMP')
        O = {al: (k, X, M) for al, k, X, M in (f.result() for f in fb)}
        k0, X, M = O[None]
        for nz, m in (('noga', M == 0), ('rozrusznik', M > 0)):
            for lo, hi in ((300, 500), (500, 650), (650, 900), (900, 1200)):
                s = m & k0 & (X >= lo) & (X < hi)
                if s.any():
                    print(f'   {nz:10} {lo:4d}–{hi:4d} obr/min, {int(s.sum()):5d} prób: ' + ', '.join(f'{al:g}° {100 * (s & ~O[al][0]).sum() / s.sum():.1f}' for al in KATY))

        print(f'\nC. Jazda: błąd kąta iskier z mapy (+ = za wcześnie); najwięcej > 2° w dowolnych 100 obrotach — z granicą {Z.X_HAM} | bez granicy')
        S = {}
        for f in fc:
            i, o = f.result()
            for h, q in o.items():
                S.setdefault((i, h), []).append(q)
        for i, (nz, co) in enumerate(SYT):
            t = []
            for h in (Z.X_HAM, 9.):
                q = S[i, h]
                g = max(a[1] for a in q)
                t.append(f'{min(a[0] for a in q):+5.1f}…{g:+5.1f}°, > 2°: {max(a[4] for a in q)}, na końcu wypustu {100 * sum(a[6] for a in q) / sum(a[5] + a[6] for a in q):.0f} %')
                if h < 9:
                    ok &= max(a[4] for a in q) < 3 and min(a[3] for a in q) > 0 and (g <= 1.7 if isinstance(co, dict) else g <= 5)
            print(f'   {nz:28} ' + ' | '.join(t))
        print(f'   najpóźniejsza iskra z mapy {min(a[3] for (i, h), q in S.items() if h < 9 for a in q):.1f}° przed GMP')

        print('\nD. Wał zatrzymywany z zewnątrz 10–80 Nm, 1000–5000 obr/min, hamowanie od każdego miejsca obrotu: iskra cofa wał, który by przeszedł')
        ile, T = 0, {}
        for f in fd:
            n, o = f.result()
            ile += n
            for k, v in o.items():
                T[k] = T.get(k, 0) + v
        print(f'   z {ile}: ' + ', '.join(f'{k} {v}' for k, v in T.items()))
        ok &= T['ecu'] <= ile / 1000

        print('\nE. Wał przechodzi GMP z iskrą 17° przed nim, gdy ECU zmierzy przed wypustem co najmniej [obr/min]:')
        e = [f.result() for f in fe]
        for nz, v in e:
            print(f'   {nz:72} {v:5.0f}')
        print(f'   próg w ECU {15 / Z.X_WOLNO:.0f}')
        ok &= max(v for _, v in e) <= 15 / Z.X_WOLNO

    print('\nF. 3000 obr/min, 16°, pełny gaz')
    b = spalanie(16)
    for d in (1, 2, 3, 5):
        q, t = spalanie(16 + d), 0.
        while spalanie(16, t0=330 + t)[1] < q[1]:
            t += 1
        print(f'   iskra {d}° wcześniej: ciśnienie szczytowe {100 * (q[0] / b[0] - 1):+.0f} %, skłonność do spalania stukowego jak przy powietrzu cieplejszym o {t:.0f} °C')
    print('OK' if ok else 'PRZEKROCZENIE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
