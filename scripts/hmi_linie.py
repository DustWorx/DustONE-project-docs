#!/usr/bin/env python3
"""HMI, arkusz H4 - linie obrazu z BT818Q-R do panelu RVT35HITNWC00-B, rezystory szeregowe RN401...RN407, lacze ustawien ILI9488.

Liczy: poziomy logiczne, zaklocenie zegara obrazu PCLK, gdy przelaczaja sie wszystkie linie kolorow (tasma jako 28 sprzezonych zyl z powrotem
przez piny 1, 2, 42 i 48: bez warstwy masy i z warstwa masy - karta panelu tego nie podaje, Z73), czasy ustawienia i trzymania danych, lacze SPI
panelu, reset, kondensatory i prad stykow. Zrodla: Riverdi RVT35HITNWC00-B V1.0A (rozdz. 4, 5, 6, 9, 10), ILI9488 V090 (rozdz. 3.3, 13.4, 17.4.3,
17.4.4), Bridgetek BRT_000302 v1.2 (rozdz. 4.5, tab. 4-13, 6-4, 6-11), Hirose FH28 (s. 2), Panasonic EXB (AOC0000C14), ST DS12288 Rev 6.
Blad = kod 1 (ok. 10 s).
"""
import itertools
import math
import sys

import numpy as np

from dc_bias import zachowana
from hmi_szyny import D_OBC, D_REF, D_REZ, D_WE, V_NOM, V_ZAK

STAT = D_REF + D_REZ + D_OBC + D_WE * 6
V_DOL, V_GORA = V_NOM * (1 - STAT) - V_ZAK, V_NOM * (1 + STAT) + V_ZAK   # szyna 3,15 V, jak hmi_grafika.py
R_WYBR = 47                                    # RN401...RN407, om
F_PCLK, T_SYS = 12e6, 1e9 / 72e6               # zegar obrazu; takt ukladu w ns (REG_CSPREAD przesuwa kolory o jeden takt)
R_WY = (53, 70, 90, 120, 160)                  # wyjscie 2,5 mA: 0,4 V / 2,5 mA = 160 om, najmocniejszy egzemplarz 3 razy mniej (zalozenie Z73)
C_PANEL = (5, 10, 15)                          # wejscie ILI9488 z szyba, pF (karta nie podaje, Z73)
HIST = 0.20                                    # histereza wejscia: BT818Q 0,20-0,30 V (tab. 6-5, 6-6), STM32G474 0,2 V; panel jej nie podaje (Z73)
SKEW = (0.5, 2.0, 4.0)                         # opoznienie danych za PCLK (tab. 6-11), ns
bledy = []


def ocen(opis, ok, tekst):
    print(f'   {"OK  " if ok else "BLAD"}  {opis}: {tekst}')
    if not ok:
        bledy.append(opis)


# --- model tasmy: V, mA, ns, pF, uH, kiloomy ---
SYG, MASA = list(range(7, 35)), [1, 2, 42, 48]          # piny tasmy: 7 VSYNC, 8 HSYNC, 9 PCLK, 10 DE, 11-34 dane; powroty: masa i zasilanie
KOLOR = {s: (s - 11) // 8 - 1 for s in range(11, 35)}   # -1 / 0 / +1: takt wczesniej, razem z PCLK, takt pozniej
N_S, N_Z = len(SYG), len(SYG) + len(MASA)
DLUG, SZER = 50.0, 0.355                                # zyla: 46,5 mm tasmy i droga na szybie; 0,32 mm + grubosc
DT, T0 = 0.04, 25.0
CZAS = np.arange(0, 70, DT)
IP = SYG.index(9)


def indukcyjnosc(masa):
    p = np.array(SYG + MASA) * 0.5
    d = abs(p[:, None] - p[None, :])
    np.fill_diagonal(d, 1.0)
    if masa:                                            # warstwa masy 0,1 mm pod zylami
        L = 0.1 * DLUG * np.log(1 + 0.04 / d ** 2)
        np.fill_diagonal(L, 0.2 * DLUG * math.log(0.8 / SZER + SZER / 0.4))
    else:
        L = 0.2 * DLUG * (np.log(2 * DLUG / d) - 1 + d / DLUG)
        np.fill_diagonal(L, 0.2 * DLUG * (math.log(2 * DLUG / SZER) + 0.5))
    return (L + np.diag([14.0] * N_S + [1.0] * len(MASA))) * 1e-3   # + 40 mm sciezki na plytce, przelotka masy


L_TASMY = {m: indukcyjnosc(m) for m in (True, False)}


def symuluj(r_szer, r_wy, c_pan, masa, skew, w_gore, rozsun=True, narost=0.7):
    """Napiecia na wejsciach panelu wzgledem jego masy; PCLK opada, dane i DE zmieniaja sie wszystkie w jedna strone."""
    n, nn = N_S, 2 * N_S + 1 + N_Z
    E, F, g, k = np.zeros((nn, nn)), np.zeros((nn, nn)), 2 * N_S, np.arange(N_S)
    rk = (r_szer + r_wy) * 1e-3
    cs, cm = 0.0135 * DLUG * (0.3 if masa else 1), 0.06 * DLUG if masa else 0
    E[k, k] = 5.5 + cm
    E[n + k, n + k] = c_pan + cm
    for o in (0, n):
        for a in range(n - 1):
            E[o + a, o + a] += cs; E[o + a + 1, o + a + 1] += cs; E[o + a, o + a + 1] -= cs; E[o + a + 1, o + a] -= cs
    F[k, k] = 1 / rk
    i = g + 1 + k
    F[k, i] = 1; F[n + k, i] = -1; F[i, k] = -1; F[i, n + k] = 1
    E[g + 1:, g + 1:] = L_TASMY[masa]
    q = np.arange(g + 1, nn)
    F[q, q] += 1e-4
    if masa:
        F[g, g] = 1
    else:
        E[g, g] = n * c_pan; E[g, n + k] = -c_pan; E[n + k, g] = -c_pan
        i = g + 1 + np.arange(n, N_Z)
        F[g, i] = -1; F[i, g] = 1
    U, x = np.zeros((len(CZAS), nn)), np.zeros(nn)
    for j, s in enumerate(SYG):
        if s == 9:
            a, b, z = V_GORA, 0, T0
        elif s == 10 or s in KOLOR:
            a, b = (0, V_GORA) if w_gore else (V_GORA, 0)
            z = T0 + skew + T_SYS * KOLOR.get(s, 0) * rozsun
        else:
            a, b, z = 0, 0, T0
        x[j] = x[n + j] = a
        U[:, j] = (a + (b - a) * np.clip((CZAS - z) / narost, 0, 1)) / rk
    ai = np.linalg.inv(E / DT + F / 2)
    ab, au = ai @ (E / DT - F / 2), (U[1:] + U[:-1]) / 2 @ ai.T
    X = np.empty((len(CZAS), nn))
    X[0] = x
    for i in range(len(CZAS) - 1):
        x = ab @ x + au[i]
        X[i + 1] = x
    return X[:, n:2 * n] - X[:, [g]]


VIL, VIH = 0.3 * V_GORA, 0.7 * V_GORA


def najgorszy(r_szer, masa, rozsun=True):
    """[zawrocenie PCLK w strefie nieokreslonej, przeskok poza zasilanie, dane gotowe po zboczu, narastanie PCLK 30-70 %]"""
    w = np.zeros(4)
    for r_wy, c, sk, g in itertools.product(R_WY, C_PANEL, SKEW, (True, False)):
        v = symuluj(r_szer, r_wy, c, masa, sk, g, rozsun)
        p, d = v[:, IP], v[:, 4:]
        przed, po = p[CZAS < T0], p[CZAS >= T0]
        zawr = max((po - np.maximum(np.minimum.accumulate(po), VIL)).max(), VIH - przed.min(), 0)
        gotowe = max(CZAS[np.where(d[:, i] < VIH if g else d[:, i] > VIL)[0][-1]] for i in range(24)) - T0
        opad = CZAS[np.argmax(p < VIL)] - CZAS[np.argmax((p < VIH) & (CZAS > T0))]
        w = np.maximum(w, [zawr, max(d.max() - V_GORA, -d.min()), gotowe, opad])
    return w


def main():
    print(f'1. Poziomy logiczne przy szynie {V_DOL:.3f}-{V_GORA:.3f} V')
    ocen('BT818Q -> panel', V_DOL - 0.4 > 0.7 * V_DOL and 0.4 < 0.3 * V_DOL,
         f'wysoki co najmniej {V_DOL-0.4:.2f} V wobec {0.7*V_DOL:.2f} V, niski najwyzej 0,40 V wobec {0.3*V_DOL:.2f} V')
    ocen('panel -> procesor (SDO)', 0.8 * V_DOL > 0.7 * V_DOL, f'wysoki co najmniej {0.8*V_DOL:.2f} V wobec {0.7*V_DOL:.2f} V')
    ocen('zasilanie panelu', 2.5 < V_DOL and V_GORA <= 3.3, f'{V_DOL:.3f}-{V_GORA:.3f} V wobec 2,5-3,3 V z karty')

    print('\n2. Rezystory szeregowe: najgorszy z 90 przypadkow (wyjscie 53-160 om, panel 5-15 pF, opoznienie 0,5-4 ns, wszystkie kolory naraz w jedna strone)')
    print('   zawrocenie = o ile PCLK cofa sie miedzy 0,3 a 0,7 zasilania, czyli tam, gdzie panel moglby policzyc drugie zbocze')
    print('   R [om] | tasma bez masy: zawrocenie, przeskok | z masa: zawrocenie, przeskok | dane gotowe | narastanie PCLK')
    wyn = {}
    for r in (0, 33, R_WYBR, 68, 100):
        b, m = najgorszy(r, False), najgorszy(r, True)
        wyn[r] = b, m
        print(f'   {r:5d}  | {b[0]:.2f} V, {b[1]:.2f} V | {m[0]:.2f} V, {m[1]:.2f} V | {max(b[2], m[2]):.1f} ns | {max(b[3], m[3]):.1f} ns')
    b, m = wyn[R_WYBR]
    razem = najgorszy(R_WYBR, False, rozsun=False)[0]
    ocen(f'{R_WYBR} om, zegar PCLK', max(b[0], m[0]) <= HIST, f'zawrocenie {b[0]:.2f} V bez masy w tasmie i {m[0]:.2f} V z masa, granica {HIST:.2f} V; bez rezystorow {wyn[0][0][0]:.2f} V')
    ocen('rozsuniecie kolorow REG_CSPREAD = 1 jest potrzebne', razem > b[0], f'przy wszystkich 24 liniach w tej samej chwili zawrocenie {razem:.2f} V')
    ocen('przeskok ponad zasilanie, tasma z masa', m[1] <= 0.3, f'{m[1]:.2f} V wobec 0,3 V z karty')
    print(f'   UWAGA tasma bez masy: przeskok {b[1]:.2f} V przez pojedyncze ns, prad diod wejsciowych do {1e3*max(b[1]-0.6, 0)/(R_WYBR+min(R_WY)):.0f} mA - pomiar na gotowej plytce (Z73)')
    ocen('zbocze PCLK', max(b[3], m[3]) <= 15, f'{max(b[3], m[3]):.1f} ns wobec 15 ns')

    print('\n3. Czasy danych: BT818Q zmienia dane na opadajacym zboczu PCLK (REG_PCLK_POL = 0), panel czyta na narastajacym (B0h: DPL = 0)')
    pol = 0.5e9 / F_PCLK
    ocen('ustawienie danych', pol - max(b[2], m[2]) >= 15, f'{pol:.1f} - {max(b[2], m[2]):.1f} = {pol-max(b[2], m[2]):.1f} ns wobec 15 ns')
    trzym = pol - T_SYS + 0.5 - max(b[3], m[3]) * 1.75
    ocen('trzymanie danych', trzym >= 15, f'{pol:.1f} - {T_SYS:.1f} (kolor o takt wczesniej) - opoznienie zegara = {trzym:.1f} ns wobec 15 ns')
    ocen('okres zegara', 50 <= 1e9 / F_PCLK <= 100 and pol >= 20, f'{1e9/F_PCLK:.1f} ns wobec 50-100 ns, polowa {pol:.1f} ns wobec 20 ns')
    c_lin = (15 + 5.5 + 6) * 1e-12
    p_r = c_lin * V_GORA ** 2 * F_PCLK / 2 * R_WYBR / (R_WYBR + min(R_WY))
    ocen('moc w jednym rezystorze', p_r < 0.063 / 2, f'{p_r*1e3:.2f} mW wobec 63 mW')

    print('\n4. Lacze ustawien panelu (SPI2, tylko przy starcie)')
    f_spi = 80e6 / 16
    ocen('zegar SPI', 1e9 / f_spi >= 150 and 0.5e9 / f_spi >= 60, f'{f_spi/1e6:.0f} MHz: okres {1e9/f_spi:.0f} ns (odczyt co najmniej 150 ns, polowa 60 ns; zapis 50 ns)')
    ocen('odczyt SDO', 50 + 10 < 0.5e9 / f_spi, f'dane panelu do 50 ns po zboczu, polowa okresu {0.5e9/f_spi:.0f} ns')
    ocen('R401 10 kom w dol na LCD_RESET_N', 2e-6 * 10.1e3 < 0.3 * V_DOL / 2, f'uplywy do 2 uA: {2e-6*10.1e3:.2f} V wobec {0.3*V_DOL:.2f} V; stan wysoki kosztuje {V_GORA/10:.2f} mA')

    print('\n5. Zasilanie i styki')
    c = 1e-6 * 0.9 * 0.85 * zachowana(V_GORA, 1.0, 1.6 * 0.8 * 0.8, 0.10)
    ocen('C401 1 uF i C402 100 nF przy pinie 2', 0.040 * 0.5e-6 / c < 0.05, f'zostaje {c*1e6:.2f} uF; 40 mA panelu przez 0,5 us, zanim odda je reszta szyny: {0.040*0.5e-6/c*1e3:.0f} mV')
    ocen('prad stykow gniazda', 0.080 < 0.5 * 0.7, 'podswietlenie 80 mA (piny 49 i 50), panel do 40 mA (pin 2) wobec 0,35 A na styk')
    ocen('spadek na masie i zasilaniu', 0.040 * 0.050 * 2 < 0.05, f'{0.040*0.05*2*1e3:.0f} mV przy 50 mom na styk')
    print('\nBLAD: ' + '; '.join(bledy) if bledy else '\nOK - linie obrazu i lacze panelu mieszcza sie w granicach kart')
    sys.exit(1 if bledy else 0)


if __name__ == '__main__':
    main()
