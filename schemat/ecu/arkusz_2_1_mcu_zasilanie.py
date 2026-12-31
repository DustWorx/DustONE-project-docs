"""Arkusz 2.1 — Procesor STM32G483VET6 [A] / STM32G474VET3 [B/C]: zasilanie, odsprzęganie, VDDA/VREF+, zegary, reset, BOOT0, SWD.
Rew. E (31.12.2026): w wariancie A STM32G483VET6 (decyzja Pawła 31.12.2026) — tylko opis, piny i połączenia bez zmian.

Część systemowa układu U2101 (piny zasilania, zegarów, resetu, BOOT0, SWD, VBAT). Wyprowadzenia
peryferiów — arkusz 2.2. Decyzje Pawła 29.11.2026: łączna pojemność szyny 3,3 V ≤ 5 µF (karta PMIC),
PMIC blisko procesora, pomiar spadku na prototypie; złącze SWD Cortex 10-pin 1,27 mm.
Źródła: ST open pin data STM32G474V(B-C-E)Tx (numery pinów); ST DS12712 Rev 1 (STM32G473 — ta sama
struktura; tab. 17, 44, 45, 61, rys. 26); ST AN5093 Rev 2 (rozdz. 2.1, 4, 5, 6.4, 7.4, tab. 10, rys. 8);
TI TPS65381A-Q1 SLVSDJ1A (wiersze CVDD3/5, 3.3a, 3.11, 3.14, 6.12, 6.13); Abracon ABM8AIG (06-13-19);
Micro Crystal CM7V-T1A; Murata BLM18KG601SH1D (seria BLM18_H, AEC-Q200: 600 Ω ±25 %, ≤ 0,15 Ω); ARM „Cortex-M Debug Connectors”.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '2.1', 'Procesor — zasilanie, zegary, reset, SWD'
REW, DATA = 'E', '2026-12-31'
STATUS = 'DO PRZEGLĄDU — tylko opis procesora'
DS = 'ST DS12712 Rev 1'
AN = 'ST AN5093 Rev 2'
TI = 'TPS65381A-Q1 SLVSDJ1A'


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    a.element('U2101', 'STM32G4 (część systemowa)', 'STM32G483VET6 [A] / STM32G474VET3 [B/C]', 'LQFP-100',
              'produkt.md 3, 3.1; te same piny w obu układach (ST open pin data STM32G483VETx i STM32G474V(B-C-E)Tx); G483 nie ma HRTIM; peryferia — arkusz 2.2')
    for i in range(1, 6):
        a.element(f'C210{i}', '100 nF 16 V X7R', 'do doboru (O-063)', '0603',
                  f'{AN} 7.4 i rys. 8: 100 nF przy każdym pinie VDD; pin {[24, 49, 64, 75, 100][i-1]}' if i == 1 else
                  f'jw.; pin {[24, 49, 64, 75, 100][i-1]}')
    a.element('C2106', '1 µF 16 V X7R', 'do doboru (O-063)', '0603',
              f'Zasobnik przy procesorze. {AN} 7.4 zaleca ok. 10 µF — ograniczone, bo {TI}: CVDD3/5 1–5 µF łącznie na szynie '
              '(decyzja Pawła 29.11.2026); zasobnikiem jest też C1215 2,2 µF przy PMIC (PMIC blisko procesora)')
    a.element('FB2101', 'koralik 600 Ω / 100 MHz, 1 A, ≤ 0,15 Ω', 'Murata BLM18KG601SH1D (AEC-Q200) — zamiast TDK MPZ1608S601ATD25 (Mouser 15 tyg., 22.12.2026)', '0603',
              f'{AN} 2.1.1 i tab. 10: VDDA z VDD przez filtr (koralik opcjonalny, EMC); produkt.md 5.1 (filtr VDDA/VREF+, decyzja Pawła 9.11.2026). '
              'TDK: 600 Ω ±25 % przy 100 MHz, 1 A, DCR ≤ 150 mΩ, −55…+125 °C; spadek przy VDDA ≤ 20 mA: ≤ 3 mV')
    a.element('C2107', '470 nF 16 V X7R', 'do doboru (O-063)', '0603',
              f'Zasobnik VDDA/VREF+ (za koralikiem). {AN} 7.4 zaleca ok. 1 µF na VDDA i na VREF+ — zmniejszone przez limit 5 µF szyny 3,3 V '
              '(pojemność za koralikiem liczona do szyny — kontrola schematu)')
    a.element('C2108', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{AN} 7.4: 100 nF przy VDDA (pin 37), do VSSA')
    a.element('C2109', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{AN} 7.4: 100 nF przy VREF+ (pin 36), do VSSA; VREF+ = VDDA (produkt.md 5.1)')
    a.element('Y2101', 'kwarc 8 MHz, CL 8 pF', 'Abracon ABM8AIG-8.000MHZ-8-V1R-T (AEC-Q200) — numer w O-063', 'SMD 3,2×2,5 (4 pady)',
              'Abracon ABM8AIG (06-13-19): 8–9,999 MHz ESR ≤ 500 Ω, C0 2 pF, poziom wzbudzenia 10–100 µW, AEC-Q200; opcje: 8 = CL 8 pF, V = −40…+150 °C, '
              '1 = ±10 ppm, R = ±150 ppm w temperaturze. gm_crit = 4·ESR·(2πf)²·(C0+CL)² = 0,51 mA/V ≤ Gm_critmax 1,5 mA/V '
              f'({DS} tab. 44). Pady 2 i 4 = pokrywa → GND. Częstotliwość: produkt.md 3 (8 MHz)')
    a.element('C2110', '10 pF 50 V C0G', 'do doboru (O-063)', '0603',
              f'Obciążenie kwarcu: CL = C/2 + C_stray → C = 2·(8 − 3) = 10 pF przy C_stray ≈ 3 pF ({AN} tab. 4: 2–7 pF; {DS}: kondensatory 5–20 pF, wysokiej jakości ceramika). '
              'Korekta po pomiarze częstotliwości na prototypie')
    a.element('C2111', '10 pF 50 V C0G', 'do doboru (O-063)', '0603', 'jw.')
    a.element('Y2102', 'kwarc 32,768 kHz, CL 7 pF', 'Micro Crystal CM7V-T1A-32.768kHz-7pF-20PPM-TB-QA — numer w O-063', 'SMD 3,2×1,5',
              'Micro Crystal CM7V-T1A: CL 7 pF, ESR typ./maks. 50/70 kΩ, C0 1,2 pF, maks. 1 µW; QA = AEC-Q200, TB = −40…+125 °C. '
              f'gm_crit = 0,80 µA/V → napęd LSE średnio-wysoki LSEDRV = 10 (Gm_critmax 1,7 µA/V, IDD 500 nA — {DS} tab. 45); '
              'w obliczeniu czasu pracy ogniwa mieści się w przydziale 3 µA')
    a.element('C2112', '8,2 pF 50 V C0G', 'do doboru (O-063)', '0603',
              f'C = 2·(7 − 2,6) ≈ 8,8 pF → 8,2 pF (E12); proporcja jak w {AN} tab. 10 (kwarc 6 pF, 6,8 pF). {DS}: bez rezystora między OSC32_IN a OSC32_OUT (zabronione)')
    a.element('C2113', '8,2 pF 50 V C0G', 'do doboru (O-063)', '0603', 'jw.')
    a.element('C2114', '100 nF 16 V X7R', 'do doboru (O-063)', '0603',
              f'Kondensator NRST: {AN} tab. 10 (C5 100 nF przy przycisku resetu), {AN} 2.2.3 (100 nF, można zmniejszyć do 10 nF); '
              f'{DS} rys. 26: tuż przy pinie. Podciąganie: wewn. 25–55 kΩ ({DS} tab. 61) i 3–6 kΩ NRES PMIC')
    a.element('R2101', '10 kΩ 1 % 0,1 W', 'do doboru (O-063)', '0603',
              f'Ściąga PB8-BOOT0 do masy — start z Flash, gdy bajty opcji jeszcze nie ustawione ({AN} 5, rys. 8: 10 kΩ). '
              'W produkcji nSWBOOT0 = 0, nBOOT0 = 1 (start z Flash niezależnie od pinu)')
    a.element('J2101', 'złącze Cortex Debug 10-pin 1,27 mm', 'Samtec FTSH-105-01-L-DV-007-K — bez pinu 7 (KEY), typ: decyzja Pawła 29.11.2026', '2×5, raster 1,27 mm',
              'Wersja -007: brak pinu 7 — pasują też kable z zaślepionym gniazdem 7 (klucz ARM). ARM „Cortex-M Debug Connectors”: 1 VCC (VTref), 2 SWDIO, 3 GND, 4 SWCLK, 5 GND, 6 SWO, 7 KEY, 8 NC/TDI, 9 GNDDetect, 10 nRESET. '
              f'{AN} 6.4.2: bez zewnętrznych rezystorów na SWD (podciągania wewnętrzne)')

    P = a.ic('U2101', 'STM32G4 (LQFP-100)', (34, 6), (14, 25), [
        ('24', 'VDD', 'L'), ('49', 'VDD', 'L'), ('64', 'VDD', 'L'), ('75', 'VDD', 'L'), ('100', 'VDD', 'L'),
        ('6', 'VBAT', 'L'), ('37', 'VDDA', 'L'), ('36', 'VREF+', 'L'),
        ('14', 'PG10-NRST', 'R'), ('95', 'PB8-BOOT0', 'R'), ('76', 'PA13 SWDIO', 'R'), ('77', 'PA14 SWCLK', 'R'),
        ('90', 'PB3 SWO', 'R'), ('12', 'PF0 OSC_IN', 'R'), ('13', 'PF1 OSC_OUT', 'R'),
        ('8', 'PC14 OSC32_IN', 'R'), ('9', 'PC15 OSC32_OUT', 'R'),
        ('23', 'VSS', 'B'), ('48', 'VSS', 'B'), ('63', 'VSS', 'B'), ('74', 'VSS', 'B'), ('99', 'VSS', 'B'), ('35', 'VSSA', 'B'),
    ], odstep={'L': 2.5, 'R': 2.4, 'T': 2, 'B': 2})
    y = lambda p: P[p][1]

    # --- VDD: szyna i odsprzęganie -------------------------------------------------------------
    XB, YT = 27, 36.0
    for p in ['24', '49', '64', '75', '100']:
        a.pin('U2101', p, 'VDD3_3', P[p]); a.kreska([P[p], (XB, y(p))], 'VDD3_3')
        if p not in ('24', '100'):
            a.kropka((XB, y(p)), 'VDD3_3')
    a.kropka((XB, y('24')), 'VDD3_3')
    a.kreska([(XB, y('100')), (XB, y('24')), (XB, YT)], 'VDD3_3')
    a.kreska([(XB, YT), (5, YT)], 'VDD3_3')
    a.zewnetrzna((5, YT), 'VDD3_3', '1.2', 'left')
    for i, x in enumerate([24.5, 22, 19.5, 17, 14.5, 12], start=1):
        ref = f'C210{i}'
        a.kropka((x, YT), 'VDD3_3')
        a.dwojnik('C', ref, (x, YT), (x, YT - 2.7), 'VDD3_3', 'GND', '1 µF' if i == 6 else '100 nF', strona='left')
        a.masa((x, YT - 2.7))
    a.tekst((12, YT + 1.2), 'C2101…C2105 — każdy przy swoim pinie VDD (24, 49, 64, 75, 100); C2106 przy procesorze', fontsize=7)

    # --- VDDA / VREF+ za koralikiem ------------------------------------------------------------
    XF = 9
    a.kropka((XF, YT), 'VDD3_3')
    a.dwojnik('FB', 'FB2101', (XF, YT), (XF, 22), 'VDD3_3', 'VDDA', '600 Ω @ 100 MHz', strona='left')
    ya = y('37')
    a.kreska([(XF, 22), (XF, ya), (31, ya)], 'VDDA')
    a.pin('U2101', '37', 'VDDA', P['37']); a.kreska([(31, ya), P['37']], 'VDDA')
    a.pin('U2101', '36', 'VDDA', P['36']); a.kreska([P['36'], (31, y('36')), (31, ya)], 'VDDA'); a.kropka((31, ya), 'VDDA')
    for x, ref, opis in [(13, 'C2107', '470 nF'), (19, 'C2108', '100 nF'), (25, 'C2109', '100 nF')]:
        a.kropka((x, ya), 'VDDA')
        a.dwojnik('C', ref, (x, ya), (x, ya - 2.7), 'VDDA', 'GND', opis, strona='left')
        a.masa((x, ya - 2.7))

    # --- VBAT ------------------------------------------------------------------------------------
    a.pin('U2101', '6', 'VBAT_MCU', P['6']); a.kreska([P['6'], (24, y('6'))], 'VBAT_MCU')
    a.zewnetrzna((24, y('6')), 'VBAT_MCU', '1.3', 'left')

    # --- masy --------------------------------------------------------------------------------------
    yb = P['23'][1] - 1.5
    masy = ['23', '48', '63', '74', '99', '35']
    for p in masy:
        a.pin('U2101', p, 'GND', P[p]); a.kreska([P[p], (P[p][0], yb)], 'GND')
    a.kreska([(P['23'][0], yb), (P['35'][0], yb)], 'GND')
    for p in masy[1:-1]:
        a.kropka((P[p][0], yb), 'GND')
    a.kreska([(P['35'][0], yb), (P['35'][0] + 1.5, yb)], 'GND'); a.masa((P['35'][0] + 1.5, yb))

    # --- prawa strona: NRST, BOOT0 ----------------------------------------------------------------
    XR = P['14'][0]
    yn = y('14')
    a.pin('U2101', '14', 'PMIC_NRES', P['14']); a.kreska([P['14'], (64, yn)], 'PMIC_NRES')
    a.kropka((53, yn), 'PMIC_NRES')
    a.dwojnik('C', 'C2114', (53, yn), (53, yn - 2.2), 'PMIC_NRES', 'GND', '100 nF', strona='right')
    a.masa((53, yn - 2.2))
    a.kropka((58, yn), 'PMIC_NRES')
    a.kreska([(58, yn), (58, yn + 2.5)], 'PMIC_NRES')
    a.zewnetrzna((58, yn + 2.5), 'PMIC_NRES', '1.2 (NRES PMIC) · 3.4', 'right')
    a.pin('U2101', '95', 'MCU_BOOT0', P['95']); a.kreska([P['95'], (55, y('95'))], 'MCU_BOOT0')
    a.dwojnik('R', 'R2101', (55, y('95')), (59, y('95')), 'MCU_BOOT0', 'GND', '10 kΩ', strona='right')
    a.masa((59, y('95')))

    # --- złącze SWD -----------------------------------------------------------------------------
    J = a.ic('J2101', 'Cortex 10-pin', (66.5, 15), (8, 9), [
        ('2', 'SWDIO', 'L'), ('4', 'SWCLK', 'L'), ('6', 'SWO', 'L'), ('8', 'NC', 'L'), ('10', 'nRESET', 'L'),
        ('1', 'VTref', 'R'), ('3', 'GND', 'R'), ('5', 'GND', 'R'), ('7', 'KEY', 'R'), ('9', 'GNDDet', 'R'),
    ], odstep={'L': 1.6, 'R': 1.6, 'T': 2, 'B': 2})
    a.pin('J2101', '10', 'PMIC_NRES', J['10']); a.kreska([(64, yn), (64, J['10'][1]), J['10']], 'PMIC_NRES')
    for pj, pm, siec, xj in [('2', '76', 'SWDIO', 60), ('4', '77', 'SWCLK', 61.5), ('6', '90', 'SWO', 63)]:
        a.pin('U2101', pm, siec, P[pm]); a.pin('J2101', pj, siec, J[pj])
        a.kreska([P[pm], (xj, y(pm)), (xj, J[pj][1]), J[pj]], siec)
    a.nc('J2101', '8', J['8'], 'NC', strona='left')
    xg = J['3'][0] + 1.5
    a.pin('J2101', '1', 'VDD3_3', J['1']); a.kreska([J['1'], (xg + 1.5, J['1'][1])], 'VDD3_3')
    a.zasilanie((xg + 1.5, J['1'][1]), 'VDD3_3')
    for pj in ['3', '5', '9']:
        a.pin('J2101', pj, 'GND', J[pj]); a.kreska([J[pj], (xg, J[pj][1])], 'GND')
    a.kreska([(xg, J['3'][1]), (xg, J['9'][1]), (xg, J['9'][1] - 1.2)], 'GND')
    a.kropka((xg, J['5'][1]), 'GND'); a.kropka((xg, J['9'][1]), 'GND')
    a.masa((xg, J['9'][1] - 1.2))
    a.nc('J2101', '7', J['7'], 'KEY', strona='right')

    # --- kwarce -------------------------------------------------------------------------------------
    for pin_in, pin_out, ref, ca, cb, opis, ca_opis, sin, sout, xk in [
            ('12', '13', 'Y2101', 'C2110', 'C2111', '8 MHz', '10 pF', 'MCU_OSC_IN', 'MCU_OSC_OUT', 53),
            ('8', '9', 'Y2102', 'C2112', 'C2113', '32,768 kHz', '8,2 pF', 'MCU_OSC32_IN', 'MCU_OSC32_OUT', 53)]:
        yi, yo = y(pin_in), y(pin_out)
        a.pin('U2101', pin_in, sin, P[pin_in]); a.kreska([P[pin_in], (xk + 4, yi)], sin)
        a.pin('U2101', pin_out, sout, P[pin_out]); a.kreska([P[pin_out], (xk + 4, yo)], sout)
        a.kropka((xk, yi), sin); a.kropka((xk, yo), sout)
        a.dwojnik('Y', ref, (xk, yi), (xk, yo), sin, sout, opis, strona='left', piny=('1', '3') if ref == 'Y2101' else ('1', '2'))
        for yy, c, s in [(yi, ca, sin), (yo, cb, sout)]:
            a.dwojnik('C', c, (xk + 4, yy), (xk + 6.5, yy), s, 'GND', ca_opis, strona='right')
            a.masa((xk + 6.5, yy))
        if ref == 'Y2101':
            gx, gy = xk - 1.6, (yi + yo) / 2
            a.pin(ref, '2', 'GND', (gx, gy)); a.pin(ref, '4', 'GND')
            a.masa((gx, gy))
            a.tekst((gx - 3.6, gy + 0.4), 'Y2101 pady 2, 4', fontsize=6.5)

    a.uwagi += [
        f'Szyna 3,3 V: łącznie ≤ 5 µF ({TI}, CVDD3/5; decyzja Pawła 29.11.2026) — sumuje kontrola schematu razem z VDDA za koralikiem. '
        'PMIC (arkusz 1.2) na PCB w odległości 2–3 cm od procesora, połączenie szeroką ścieżką lub płaszczyzną — C1215 jest zasobnikiem procesora.',
        'Pomiar na prototypie (ECU-PWR-015): spadek napięcia na pinie VDD ≤ 75 mV przy wybudzeniu → 170 MHz, kasowaniu Flash i serii ADC '
        f'(połowa marginesu resetu PMIC 155 mV — {TI} wiersz 6.13).',
        'C2101…C2105 każdy przy swoim pinie VDD/VSS, przelotka do masy przy padzie; C2108 przy pinie 37, C2109 przy pinie 36, do VSSA (35).',
        'Kwarce: krótkie ścieżki, bez przelotek w pętli kwarc–kondensatory, pod spodem masa bez innych sygnałów; PC13 statyczny (errata 2.2.8 — LSE).',
        'Firmware: LSEDRV = 10 (średnio-wysoki) ustawiony przed włączeniem LSE; HSE 8 MHz → PLL. Bajty opcji w produkcji: nSWBOOT0 = 0, nBOOT0 = 1.',
        'C2114 tuż przy pinie 14 (NRST). NRST wspólny: PMIC NRES (otwarty dren), reset procesora, złącze SWD pin 10.',
        'J2101 dostępne po otwarciu obudowy (produkt.md 11); maskowane przy lakierowaniu (O-037).',
    ]
    U = a.uzasadnij
    for p in ['24', '49', '64', '75', '100']:
        U('U2101', p, f'Zasilanie 3,3 V z VDD3/5 PMIC; 100 nF przy pinie ({AN} 7.4).')
    for p in ['23', '48', '63', '74', '99']:
        U('U2101', p, 'Masa — płaszczyzna, przelotka przy padzie.')
    U('U2101', '35', 'Masa analogowa — do płaszczyzny przy C2108/C2109.')
    U('U2101', '37', f'VDDA z szyny 3,3 V przez koralik FB2101; 100 nF + zasobnik 470 nF ({AN} 2.1.1, 7.4).')
    U('U2101', '36', f'VREF+ = VDDA (produkt.md 5.1, decyzja Pawła 9.11.2026); {AN} 2.1: przy VDDA ≥ 2 V VREF+ 2 V…VDDA.')
    U('U2101', '6', f'Domena podtrzymywana z ogniwa CR2032 (arkusz 1.3); 1,55–3,6 V ({DS} tab. 17).')
    U('U2101', '14', f'Reset: PMIC NRES (otwarty dren, 3–6 kΩ do VDDIO), C2114 100 nF, SWD pin 10; podciąganie wewn. 25–55 kΩ ({DS} tab. 61).')
    U('U2101', '95', 'BOOT0 ściągnięty R2101 10 kΩ — start z Flash; po ustawieniu bajtów opcji pin nieużywany (produkt.md 3.1).')
    U('U2101', '76', 'SWDIO → J2101 pin 2; podciąganie wewnętrzne.')
    U('U2101', '77', 'SWCLK → J2101 pin 4; ściąganie wewnętrzne.')
    U('U2101', '90', 'SWO (śledzenie SWV) → J2101 pin 6; PB3 był wolny (produkt.md 3.1).')
    U('U2101', '12', 'HSE 8 MHz: Y2101 + C2110.')
    U('U2101', '13', 'HSE 8 MHz: Y2101 + C2111.')
    U('U2101', '8', 'LSE 32,768 kHz: Y2102 + C2112.')
    U('U2101', '9', 'LSE 32,768 kHz: Y2102 + C2113.')
    for p, t in [('1', 'VTref — napięcie odniesienia dla programatora (3,3 V).'), ('2', 'SWDIO.'), ('3', 'GND.'), ('4', 'SWCLK.'),
                 ('5', 'GND.'), ('6', 'SWO.'), ('7', 'KEY — brak pinu (klucz).'), ('8', 'NC/TDI — nieużywany (tylko SWD).'),
                 ('9', 'GNDDetect → GND.'), ('10', 'nRESET → NRST procesora.')]:
        U('J2101', p, t)
    a.uzasadnij_siec('VDDA', 'Zasilanie analogowe i VREF+ za koralikiem; pojemność liczona do szyny 3,3 V (≤ 5 µF).')
    a.uzasadnij_siec('MCU_BOOT0', 'PB8-BOOT0 — R2101 do masy.')
    for s_ in ['MCU_OSC_IN', 'MCU_OSC_OUT', 'MCU_OSC32_IN', 'MCU_OSC32_OUT']:
        a.uzasadnij_siec(s_, 'Węzeł kwarcu — krótka ścieżka.')
    return a
