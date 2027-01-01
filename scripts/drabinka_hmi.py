#!/usr/bin/env python3
"""Analiza najgorszego przypadku drabinki przycisków HMI (O-035, 9.11.2026).

Węzeł drabinki: jeden stały rezystor Rb 2,2 kΩ od VBAT_HMI, w pracy i w uśpieniu (decyzja Pawła 1.01.2027; wcześniej
2,2 kΩ tylko w pracy i 150 kΩ na stałe). Przyciski 1–4 zwierają do masy rezystory R1–R4 (równolegle).
Mierzony stosunek r = U_węzła / U_zasilania_drabinki (dzielniki odcinane w uśpieniu).
Funkcji odstep() używa hmi_can.py (budzenie przy wilgoci).
Uruchomienie: python3 scripts/drabinka_hmi.py  — kod wyjścia 1, gdy okna nie są rozłączne.
"""
import sys
RB, REXB = 2200.0, None
R = [2260.0, 1500.0, 499.0, 118.0]          # przyciski 1–4, E96, 1 %
TOL = 0.015                                  # 1 % + dryf 100 ppm/K
STYK = (0.0, 10.0)                           # rezystancja styku, Ω
UPLYW_MASA, UPLYW_B = 50e3, 100e3
UPLYW = (None, ('masa', UPLYW_MASA), ('B+', UPLYW_B))
POMIAR = 0.01                                # dwa dzielniki 0,5 %
ADC = 0.001                                  # ułamek zakresu
NAZWA = {1: 'P1', 2: 'P2', 4: 'P3', 8: 'P4'}


def okno(n, rb=RB, rexb=REXB, r_p=R):
    """Najmniejszy i największy stosunek r dla kombinacji przycisków n; rexb None = bez drugiego rezystora."""
    wc = [i for i in range(4) if n >> i & 1]; v = []
    for sr in (-1, 1):
        for sb in (-1, 1):
            for c in STYK:
                for lk in UPLYW:
                    gd = sum(1 / (r_p[i] * (1 + sr * TOL) + c) for i in wc)
                    gb = 1 / (rb * (1 - sb * TOL)) + (1 / rexb if rexb else 0)
                    if lk and lk[0] == 'masa': gd += 1 / lk[1]
                    if lk and lk[0] == 'B+': gb += 1 / lk[1]
                    r = gb / (gb + gd)
                    v += [r * (1 - POMIAR) - ADC, r * (1 + POMIAR) + ADC]
    return min(v), max(v)


def odstep(rb=RB, rexb=REXB, r_p=R):
    """(najmniejszy odstęp okien, nakładania, okna) dla danego układu."""
    W = {n: okno(n, rb, rexb, r_p) for n in range(16)}
    zle, najmniej = [], 1
    for a, ai in {1: 0, 2: 1, 4: 2, 8: 3}.items():
        for b in range(16):
            if a == b or (b >> ai & 1): continue      # kombinacja zawierająca a może czytać się jako a
            gap = max(W[a][0] - W[b][1], W[b][0] - W[a][1]); najmniej = min(najmniej, gap)
            if gap <= 0: zle.append(f'{NAZWA[a]} i stan {b}')
    for b in range(1, 16):
        if W[0][0] <= W[b][1]: zle.append(f'brak naciśnięcia i stan {b}')
    return najmniej, zle, W


def main():
    najmniej, zle, W = odstep()
    for z in zle:
        print(f'NAKŁADANIE: {z}')
    print(f'Minimalny odstęp okien: {najmniej:.4f} zakresu ({najmniej*4096:.0f} LSB)')
    print('Budzenie i wilgoć w uśpieniu: scripts/hmi_can.py p. 2')
    for n in sorted(W, key=lambda k: -W[k][0]):
        p = '+'.join(NAZWA[1 << i] for i in range(4) if n >> i & 1) or 'brak'
        print(f'  {p:12s} {W[n][0]:.4f} – {W[n][1]:.4f}')
    return 1 if zle else 0


if __name__ == '__main__':
    sys.exit(main())
