#!/usr/bin/env python3
"""Temperatura krzemu procesora STM32G483VET6 (koncowka 6) w ECU wariant A i w HMI - decyzja Pawla 31.12.2026.

Zrodlo: ST DS12288 Rev 6 - tab. 17 (zlacze do 105 st.C dla koncowki 6, do 130 st.C dla koncowki 3), tab. 16 (150 st.C:
granica bez uszkodzenia), tab. 22 (rdzen), tab. 35 (bloki, wartosci typowe), tab. 123 (46,2 K/W, LQFP100).
Karta opisuje STM32G474; G483 ma te sama strukture krzemu bez HRTIM (baza ST STM32_open_pin_data: obie DIE469).
Temperatury wnetrza: produkt.md 9.2 (ECU), termika_hmi.py (HMI).
Kod wyjscia 1, gdy zlacze przekracza granice karty albo HMI nie ma 15 st.C zapasu.
"""
import sys

RTH, TJ6, TJ3 = 46.2, 105, 130
WSZYSTKIE, HRTIM = 369.0, 69.98                    # uA/MHz, tab. 35, tryb Boost
NIEUZYWANE = {                                     # bloki wylaczone w ECU wariant A
    'FSMC': 10.21, 'QUADSPI': 4.05, 'FMAC': 4.59, 'DAC1-4': 16.14, 'SAI': 6.03, 'SPI4': 1.99, 'TIM1/8/20': 32.23,
    'UART': 15.16 + 40.60, 'I2C': 5.08 + 14.48, 'I2S': 3.01, 'LPTIM': 5.11, 'UCPD': 2.46}
VDD3 = 3.366                                       # PMIC, +2 %
bledy = []


def wiersz(nazwa, rdzen, bloki, analog, u, wnetrze, granica=TJ6):
    i = rdzen + bloki + analog
    dt = i / 1e3 * u * RTH
    tj = wnetrze + dt
    print(f'  {nazwa:46s}{i:4.0f} mA  {i/1e3*u:4.2f} W  +{dt:4.1f}  zlacze {tj:5.1f}  zapas {granica-tj:5.1f}  wnetrze graniczne {granica-dt:5.1f}')
    if tj > granica:
        bledy.append(f'{nazwa}: zlacze {tj:.1f} st.C > {granica}')
    return granica - tj


uzywane = WSZYSTKIE - HRTIM - sum(NIEUZYWANE.values())
print(f'ECU wariant A, 170 MHz; uzywane bloki {uzywane:.0f} uA/MHz; granica zlacza {TJ6} st.C (st.C, wnetrze 83 = najgorszy przypadek, 78 = Beta)')
wiersz('uzywane bloki, wnetrze 83', 48, uzywane * .17, 8, VDD3, 83)
wiersz('uzywane bloki, Beta 78', 48, uzywane * .17, 8, VDD3, 78)
wiersz('wszystkie bloki naraz, wnetrze 83', 56, (WSZYSTKIE - HRTIM) * .17, 8, VDD3, 83)
print(f'  Regula SYS-ENV-003b wymaga 15 st.C zapasu - ECU jej nie spelnia, odstepstwo zatwierdzone (otwarte.md rozdz. 9).')
print(f'\nDla porownania STM32G474VET3 (koncowka 3), warianty B/C, granica {TJ3} st.C')
wiersz('wszystkie bloki naraz, wnetrze 83', 56, WSZYSTKIE * .17, 8, VDD3, 83, TJ3)
print('\nHMI, 80 MHz, 3,15 V + 3,2 %, za panelem 70 st.C')
if wiersz('wszystkie bloki naraz', 30, (316.04 - 65.11) * .08, 3, 3.252, 70) < 15:
    bledy.append('HMI: zapas < 15 st.C')
print('BLAD:\n  ' + '\n  '.join(bledy) if bledy else '\nOK - zlacze w granicach karty')
sys.exit(1 if bledy else 0)
