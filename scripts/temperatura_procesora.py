#!/usr/bin/env python3
"""Temperatura krzemu procesora STM32G474VET3 (koncowka 3) w ECU i w HMI - decyzja Pawla 1.01.2027.

Zrodlo: ST DS12288 Rev 6 - tab. 17 (zlacze do 130 st.C dla koncowki 3, do 105 st.C dla koncowki 6), tab. 16 (150 st.C:
granica bez uszkodzenia), tab. 22 (rdzen), tab. 35 (bloki, wartosci typowe), tab. 123 (46,2 K/W, LQFP100).
Temperatury wnetrza: produkt.md 9.2 (ECU), termika_hmi.py (HMI).
Kod wyjscia 1, gdy zlacze przekracza granice karty albo zapas jest mniejszy niz 15 st.C (SYS-ENV-003b).
"""
import sys

RTH, TJ3, TJ6, ZAPAS = 46.2, 130, 105, 15
WSZYSTKIE, HRTIM = 369.0, 69.98                    # uA/MHz, tab. 35, tryb Boost
NIEUZYWANE = {                                     # bloki wylaczone w ECU wariant A
    'FSMC': 10.21, 'QUADSPI': 4.05, 'FMAC': 4.59, 'DAC1-4': 16.14, 'SAI': 6.03, 'SPI4': 1.99, 'TIM1/8/20': 32.23,
    'UART': 15.16 + 40.60, 'I2C': 5.08 + 14.48, 'I2S': 3.01, 'LPTIM': 5.11, 'UCPD': 2.46}
VDD3 = 3.366                                       # PMIC, +2 %
T3 = 120                                           # st.C we wnetrzu, zgaszenie silnika (ECU-SAF-020)
bledy = []


def wiersz(nazwa, rdzen, bloki, analog, u, wnetrze, granica=TJ3, wymog=True):
    i = rdzen + bloki + analog
    dt = i / 1e3 * u * RTH
    tj = wnetrze + dt
    print(f'  {nazwa:46s}{i:4.0f} mA  {i/1e3*u:4.2f} W  +{dt:4.1f}  zlacze {tj:5.1f}  zapas {granica-tj:5.1f}  wnetrze graniczne {granica-dt:5.1f}')
    if wymog and granica - tj < ZAPAS:
        bledy.append(f'{nazwa}: zapas {granica-tj:.1f} st.C < {ZAPAS} (zlacze {tj:.1f}, granica {granica})')
    return dt


uzywane = WSZYSTKIE - HRTIM - sum(NIEUZYWANE.values())
print(f'ECU, 170 MHz; bloki uzywane w wariancie A {uzywane:.0f} uA/MHz; granica zlacza {TJ3} st.C (st.C, wnetrze 83 = najgorszy przypadek, 78 = Beta)')
dt_a = wiersz('wariant A, wnetrze 83', 48, uzywane * .17, 8, VDD3, 83)
wiersz('wariant A, Beta 78', 48, uzywane * .17, 8, VDD3, 78)
wiersz('wszystkie bloki naraz (gorzej niz B/C), wn. 83', 56, WSZYSTKIE * .17, 8, VDD3, 83)
print(f'  Przy progu T3 ({T3} st.C we wnetrzu, tylko usterka chlodzenia) krzem ma {T3+dt_a:.1f} st.C wobec {TJ3} z karty i 150 bez uszkodzenia')
print('\nHMI, 80 MHz, 3,15 V + 3,2 %, za panelem 70 st.C')
wiersz('wszystkie bloki naraz', 30, (316.04 - 65.11) * .08, 3, 3.252, 70)
print(f'\nDla porownania zamiennik z koncowka 6 (STM32G483VET6, STM32G474VET6), granica {TJ6} st.C - regule {ZAPAS} st.C lamie')
wiersz('wariant A, wnetrze 83', 48, uzywane * .17, 8, VDD3, 83, TJ6, wymog=False)
print('\nBLAD:\n  ' + '\n  '.join(bledy) if bledy else f'\nOK - wszedzie co najmniej {ZAPAS} st.C zapasu')
sys.exit(1 if bledy else 0)
