#!/usr/bin/env python3
"""Analiza najgorszego przypadku drabinki przycisków HMI (O-035, 9.11.2026).

Węzeł drabinki: jeden stały rezystor Rb 2,2 kΩ od VBAT_HMI, w pracy i w uśpieniu (decyzja Pawła 1.01.2027; wcześniej
2,2 kΩ tylko w pracy i 150 kΩ na stałe). Przyciski 1–4 zwierają do masy rezystory R1–R4 (równolegle).
Mierzony stosunek r = KEY_NODE / VBAT_SENSE: napięcie węzła do napięcia zasilania drabinki, przez dwa jednakowe dzielniki
100 k / 20 k 0,1 % odcinane w uśpieniu (arkusz H7, 1.01.2027). Dzielnik węzła obciąża drabinkę (120 kΩ do masy) — policzone.
Błąd pomiaru z kart: rezystory 0,1 % i 25 ppm/K (60 K), ADC ±8 LSB i upływ pinu 150 nA (ST DS12997 tab. 54, 63, 67).
Funkcji odstep() używają hmi_can.py (budzenie przy wilgoci) i hmi_przyciski.py (arkusz H7).
Uruchomienie: python3 scripts/drabinka_hmi.py  — kod wyjścia 1, gdy okna nie są rozłączne.
"""
import sys
RB, REXB = 2200.0, None
R = [2260.0, 1500.0, 499.0, 118.0]          # przyciski 1–4, E96, 1 %
TOL = 0.015                                  # 1 % + dryf 100 ppm/K
STYK = (0.0, 10.0)                           # rezystancja styku, Ω
UPLYW_MASA, UPLYW_B = 50e3, 100e3
UPLYW = (None, ('masa', UPLYW_MASA), ('B+', UPLYW_B))
R_G, R_D, D_REZ = 100e3, 20e3, 0.001 + 25e-6 * 60    # dzielniki R702/R703 i R704/R705, ERA-3AEB
K_DZ, R_OBC = R_D / (R_G + R_D), R_G + R_D
POMIAR = 2 * (1 - K_DZ) * 2 * D_REZ          # oba dzielniki odchylone w przeciwne strony
VREF, LSB_ADC, I_PIN = 3.15, 8, 150e-9
LSB = LSB_ADC + I_PIN * R_G * K_DZ / (VREF / 4096)
VB = (6.5, 12.0, 18.0)                       # V na VBAT_HMI; najgorzej przy najniższym
NAZWA = {1: 'P1', 2: 'P2', 4: 'P3', 8: 'P4'}


def okno(n, rb=RB, rexb=REXB, r_p=R, vb=VB[0]):
    """Najmniejszy i największy stosunek r dla kombinacji przycisków n; rexb None = bez drugiego rezystora."""
    wc = [i for i in range(4) if n >> i & 1]; v = []
    adc = LSB / (vb * K_DZ / VREF * 4096)        # błąd ADC jako część napięcia zasilania drabinki
    for sr in (-1, 1):
        for sb in (-1, 1):
            for c in STYK:
                for lk in UPLYW:
                    gd = sum(1 / (r_p[i] * (1 + sr * TOL) + c) for i in wc) + 1 / R_OBC
                    gb = 1 / (rb * (1 - sb * TOL)) + (1 / rexb if rexb else 0)
                    if lk and lk[0] == 'masa': gd += 1 / lk[1]
                    if lk and lk[0] == 'B+': gb += 1 / lk[1]
                    r = gb / (gb + gd)
                    v += [r * (1 - POMIAR) - adc * (1 + r), r * (1 + POMIAR) + adc * (1 + r)]
    return min(v), max(v)


def odstep(rb=RB, rexb=REXB, r_p=R, vb=VB[0]):
    """(najmniejszy odstęp okien, nakładania, okna) dla danego układu."""
    W = {n: okno(n, rb, rexb, r_p, vb) for n in range(16)}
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
    for vb in VB:
        od, zle, _ = odstep(vb=vb)
        print(f'Zasilanie drabinki {vb:4.1f} V: najmniejszy odstęp okien {od*100:.1f} % ({od*vb*K_DZ/VREF*4096:.0f} LSB ADC)' + ('  NAKŁADANIE: ' + '; '.join(zle) if zle else ''))
    najmniej, zle, W = odstep()
    print(f'Okna przy {VB[0]} V (najgorzej):')
    print('Budzenie i wilgoć w uśpieniu: scripts/hmi_can.py p. 2')
    for n in sorted(W, key=lambda k: -W[k][0]):
        p = '+'.join(NAZWA[1 << i] for i in range(4) if n >> i & 1) or 'brak'
        print(f'  {p:12s} {W[n][0]:.4f} – {W[n][1]:.4f}')
    return 1 if zle else 0


if __name__ == '__main__':
    sys.exit(main())
