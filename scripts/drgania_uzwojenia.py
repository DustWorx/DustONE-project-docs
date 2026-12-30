#!/usr/bin/env python3
"""Napięcie na przewodzie uzwojenia wzbudzającego po zaniku prądu w diodzie szeregowej (O-081, Z70, ECU-IGN-027).

Gdy prąd uzwojenia spada do zera, dioda przestaje przewodzić i napięcie przewodu skacze z ok. 0 V do napięcia uzwojenia (ujemnego),
z przerzutem na pojemności uzwojenia, przewodów i diody. Wolna dioda przewodzi jeszcze chwilę wstecz i powiększa przerzut.
Model uzwojenia dopasowany do zapisów uzw_drg_1, 2 i 5 z 30.12.2026 (stator na stole, przerwany prąd 1,3 mA): trzy indukcyjności,
dwie z równoległym rezystorem (straty w rdzeniu), i pojemność. Zgodność z zapisami: błąd skuteczny 0,08–0,09 V przy szczycie 18–23 V.
Wynik: jaka dioda i jaki tłumik RC mieszczą się w 600 V (ECU-IGN-027). Błąd = kod 1."""
import numpy as np

R0, LA, LB, RB, LC, RC, C_UZW, C_SONDA = 13.9, .0201, .02242, 9809., .02734, 2001., 86.7e-12, 80.9e-12   # C_UZW z sondą P4100, C_SONDA = Rigol 1X
E_ZANIK = 453.          # V — najwyższe napięcie uzwojenia w chwili zaniku prądu, 10 000 obr/min, uzwojenie +5 % (model ładowania)
U_PROJ = 600.           # V — ECU-IGN-027
KROK = 2e-9
DIODY = {'S3M (trr 2,5 µs)': 6.2e-6, 'S3M gorąca (trr przyjęte 5 µs)': 12.4e-6, 'HS3MH (trr 75 ns)': .19e-6, 'HS3MH gorąca (trr przyjęte 200 ns)': .5e-6}   # czas życia nośników z warunków trr: IF 0,5 A, IR 1 A, Irr 0,25 A
C_DOD = (30e-12, 150e-12, 400e-12)      # przewody + dioda
SKALA_L = (1., 1.45)                    # 0,07 H z zapisów bez koła … 0,10 H z kołem magnesowym
TLUMIKI = ((1., 0.), (10e3, 1e-9), (15e3, 1e-9), (20e3, 1e-9))


def przebieg(E, tau, cd, rs, cs, k, t_po=30e-6):
    """Wszystkie przypadki naraz (tablice). Zwraca najniższe napięcie przewodu."""
    la, lb, rb, lc, rc = (x * k for x in (LA, LB, RB, LC, RC))
    c, s = C_UZW + cd, E / (la + lb + lc)
    t0 = np.maximum(6 * tau, 2e-6)
    i = s * t0
    q, ib, ic = tau * (i + s * tau), i + s * lb / rb, i + s * lc / rc
    v = np.zeros_like(i); vs = np.zeros_like(i); vmin = np.zeros_like(i); d = np.ones_like(i, bool)
    ma = cs > 0
    csx = np.where(ma, cs, 1.)
    for _ in range(int((t0.max() + t_po) / KROK)):
        va = -E - v - R0 * i - rb * (i - ib) - rc * (i - ic)
        ib, ic, i = ib + rb * (i - ib) / lb * KROK, ic + rc * (i - ic) / lc * KROK, i + va / la * KROK
        isn = np.where(ma, (v - vs) / rs, 0.)
        vs = vs + isn / csx * KROK
        q = np.where(d, q + (i - isn - q / tau) * KROK, q)
        d = d & (q > 0)
        v = np.where(d, 0., v + (i - isn) / c * KROK)
        vmin = np.minimum(vmin, v)
    return vmin


def sprawdz_pomiar():
    """Odtworzenie prób na stole: prąd 12,83 V / 9,66 kΩ przerwany, stosunek drugiego szczytu do pierwszego."""
    w = []
    for c in (C_UZW, C_UZW + C_SONDA):
        i = ib = ic = 12.83 / 9674
        v, o = i * R0, []
        for _ in range(int(25e-6 / KROK)):
            va = v - R0 * i - RB * (i - ib) - RC * (i - ic)
            ib, ic, i = ib + RB * (i - ib) / LB * KROK, ic + RC * (i - ic) / LC * KROK, i + va / LA * KROK
            v -= i / c * KROK
            o.append(v)
        k = int(np.argmin(o))
        w.append((o[k], max(o[k:])))
    return w


if __name__ == '__main__':
    print('1. Model wobec zapisów (stator na stole)')
    for (a, b), (za, zb), opis in zip(sprawdz_pomiar(), ((-23.4, 6.3), (-17.6, 5.6)), ('uzw_drg_1, samo uzwojenie', 'uzw_drg_5, z sondą 1X (+81 pF)')):
        print(f'   {opis}: model {a:.1f} / +{b:.1f} V ({-100*b/a:.0f} %), pomiar {za:.1f} / +{zb:.1f} V ({-100*zb/za:.0f} %)')
        assert abs(a / za - 1) < .05 and abs(b / zb - 1) < .1, 'model nie odtwarza pomiaru'
    siatka = [(dn, t, rs, cs, cd, k) for dn, t in DIODY.items() for rs, cs in TLUMIKI for cd in C_DOD for k in SKALA_L]
    v = przebieg(E_ZANIK, *(np.array([g[j] for g in siatka]) for j in (1, 4, 2, 3, 5)))
    print(f'\n2. Najniższe napięcie przewodu przy 10 000 obr/min (zanik przy −{E_ZANIK:.0f} V, przewody i dioda 30–400 pF, 0,07–0,10 H), granica {U_PROJ:.0f} V')
    wyn = {}
    for g, x in zip(siatka, v):
        wyn.setdefault((g[0], g[2], g[3]), []).append(-x)
    for (dn, rs, cs), x in wyn.items():
        print(f'   {dn:36s} {"bez tłumika" if not cs else f"{rs/1e3:.0f} kΩ + {cs*1e9:.0f} nF":14s} −{min(x):.0f} … −{max(x):.0f} V  {"OK" if max(x) <= U_PROJ else "ZA DUŻO"}')
    assert max(wyn['S3M gorąca (trr przyjęte 5 µs)', 15e3, 1e-9]) > U_PROJ                 # wolna dioda się nie nadaje, także z tłumikiem
    assert max(wyn['HS3MH gorąca (trr przyjęte 200 ns)', 15e3, 1e-9]) <= .9 * U_PROJ       # propozycja: szybka dioda i tłumik, zapas ≥ 10 %
    P = .5 * 1e-9 * (520**2 + 2 * 250**2) * 4 * 10000 / 60
    print(f'\n3. Moc tracona w rezystorze tłumika (1 nF, 4 okresy na obrót, 10 000 obr/min): ok. {P:.2f} W')
