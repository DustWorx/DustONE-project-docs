"""Arkusz 1.3 — Zasilanie: domena podtrzymywana procesora (RTC, rejestry podtrzymywane).

Decyzja Pawła 29.11.2026: ogniwo CR2032 żaroodporne w gnieździe zamiast stabilizatora TPS7B8133
i superkondensatora (O-066). Ogniwo nie jest ładowane. Obliczenia: scripts/podtrzymanie.py.
Źródła: ST DS12712 Rev 1 (tab. 17, 37), ST AN5093 Rev 2 rozdz. 2.1.3, ST open pin data
(STM32G474V(B-C-E)Tx: VBAT = pin 6); Murata CR2032W (XII 2019), Panasonic CR2032A (2024);
Nexperia BAS416-Q (18.04.2023), BAS416 (02.10.2020, tab. 7), NXP BAS416 (26.01.2004); TDK CGA6P3X7S1H106;
Renata SMTU (strona serii, Mouser; karta SMTU2032-C 2013/2022).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '1.3', 'Zasilanie — domena podtrzymywana (VBAT)'
REW, DATA = 'B', '2026-12-21'
STATUS = 'SPRAWDZONY przez Pawła 21.12.2026 (rew. B: tylko nazwy sieci po angielsku)'
SKRYPT = 'scripts/podtrzymanie.py'
ST = 'ST DS12712 Rev 1'


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    a.element('BT1301', 'gniazdo CR2032 + ogniwo CR2032 3 V',
              'gniazdo Renata SMTU2032-C (zatrzask ogniwa; decyzja Pawła 29.11.2026; Mouser 4809, TME 264 szt.); '
              'ogniwo Li-MnO2 o zakresie co najmniej −40…+85 °C: Murata CR2032W, Panasonic CR2032A (−40…+125 °C) lub Murata CR2032X (−40…+85 °C)',
              'SMD 28,5×20×5,4',
              'Murata CR2032W / Panasonic CR2032A: 3 V, 210 mAh, −40…+125 °C; zwykłe CR2032 (od −20/−30 °C) nie spełniają SYS-ENV-003; '
              'Renata SMTU-C: zatrzask ogniwa przeciw wstrząsom i drganiom, LCP, −40…+100 °C, do rozpływu; TME: styki ze stali nierdzewnej niklowanej; '
              f'{SKRYPT}: praca ogniwa najgorzej 5,8 roku (przydział 3 µA), typowo ponad 20 lat')
    a.element('D1301', 'dioda krzemowa 75 V, mały upływ', 'BAS416-Q (AEC-Q101) — numer w O-063', 'SOD323',
              'Nexperia BAS416-Q (18.04.2023): AEC-Q101, IR ≤ 5 nA przy 75 V, 25 °C; Nexperia BAS416 (02.10.2020) tab. 7: VF ≤ 0,9 V przy 1 mA; NXP BAS416 (26.01.2004): IR ≤ 80 nA przy 75 V, 150 °C. '
              'Blokuje prąd do ogniwa (ładowanie zabronione) — ST AN5093 Rev 2 rozdz. 2.1.3 zaleca diodę między źródłem a VBAT, '
              'bo przy starcie, gdy VDD > VBAT + 0,6 V, prąd może wpływać do źródła; blokuje też ogniwo włożone odwrotnie')
    a.element('R1301', '1,0 kΩ 1 % 0,1 W', 'do doboru (O-063)', '0603',
              f'Ogranicza prąd przy włożeniu ogniwa (≤ 3,3 mA w C1302) i prąd do ogniwa przy zwartej D1301 (≤ 0,4 mA); '
              f'spadek przy poborze domeny ≤ 3 µA: 3 mV ({SKRYPT})')
    a.element('C1302', '10 µF 50 V X7S', 'CGA6P3X7S1H106 (jak C1102)', '1210',
              f'Podtrzymuje VBAT przy chwilowej przerwie styku gniazda (drgania): najgorzej 1,4 s, typowo 19 s ({SKRYPT}); '
              'TDK CGA6P3X7S1H106: IR ≥ 50 MΩ → upływ 60 nA; w obliczeniu −20 % pojemności (element 50 V pracuje przy 3 V)')
    a.element('C1303', '100 nF 16 V X7R', 'do doboru (O-063)', '0603',
              'Odsprzęganie wysokiej częstotliwości tuż przy pinie 6. ST AN5093 Rev 2 rozdz. 2.1.3 podaje 100 nF ceramiczny tylko dla VBAT '
              'połączonego z VDD; dla zasilania z ogniwa wartości nie podaje — 100 nF przyjęte jak przy VDD. IR ≥ 500 MΩ·µF (upływ pomijalny)')

    Y = 24.0
    # ogniwo: + u góry
    a.dwojnik('BAT', 'BT1301', (22, Y), (22, Y - 6), 'BKP_CELL', 'GND', 'CR2032', strona='left', piny=('+', '−'))
    a.masa((22, Y - 6))
    a.kreska([(22, Y), (27, Y)], 'BKP_CELL')
    a.dwojnik('Dsi', 'D1301', (27, Y), (31, Y), 'BKP_CELL', 'BKP_D', 'BAS416-Q', piny=('A', 'K'))
    a.dwojnik('R', 'R1301', (31, Y), (35, Y), 'BKP_D', 'VBAT_MCU', '1,0 kΩ')
    a.kreska([(35, Y), (52, Y)], 'VBAT_MCU')
    for x, ref, opis in [(40, 'C1302', '10 µF'), (46, 'C1303', '100 nF')]:
        a.kropka((x, Y), 'VBAT_MCU')
        a.dwojnik('C', ref, (x, Y), (x, Y - 4), 'VBAT_MCU', 'GND', opis, strona='left')
        a.masa((x, Y - 4))
    a.zewnetrzna((52, Y), 'VBAT_MCU', '2.1 VBAT (6)', 'right')
    a.tekst((24, Y + 4.5), 'Ogniwo NIE jest ładowane: D1301 blokuje prąd do ogniwa, R1301 ogranicza go przy zwartej diodzie,\n'
                           'firmware nigdy nie włącza ładowania VBAT (PWR_CR4.VBE = 0).', fontsize=7.5, color='#b45309')

    a.uwagi += [
        'C1303 tuż przy pinie 6 (VBAT) procesora; C1302 przy C1303. BT1301, D1301, R1301 mogą stać dalej — ścieżka prowadzona z dala od przetwornicy VDD6 i wyjść mocy.',
        'Gniazdo dostępne do wymiany ogniwa po otwarciu obudowy; na sitodruku przy gnieździe: „CR2032 −40 °C" i biegunowość. Zwykłe CR2032 nie spełniają −40 °C (SYS-ENV-003).',
        'Lakier (O-037): gniazdo i ogniwo maskowane — styki muszą pozostać czyste.',
        'Mocowanie gniazda: pady lutownicze i otwory lutownicze wg karty Renata; przy profilu drgań (SYS-ENV-006) sprawdzić zatrzask ogniwa.',
        f'Wyniki ({SKRYPT}): praca ogniwa najgorzej 5,8 roku przy przydziale 3 µA (typowo ponad 20 lat — ogranicza starzenie ogniwa, karty nie podają trwałości); '
        'VBAT 2,1–2,65 V przy ogniwie 3,0 V; przerwa styku pokryta: najgorzej 1,4 s.',
        'Bilans uśpienia 12 V spada o 12,5 µA (bez stabilizatora, domeny i upływu superkondensatora): ≤ 131,0 µA, zapas 19 µA (produkt.md 6.1).',
        'Firmware: VBE = 0 (ładowanie VBAT wyłączone) — reguła bezwzględna. Ostrzeżenie o słabym ogniwie DTC-SYS-19 (ECU-PWR-014): pomiar VBAT/3 raz na wybudzenie, '
        'mostek VBAT/3 włączany tylko na pomiar (inaczej do 77 µA z ogniwa); zapala się przy ogniwie ok. 2,6–2,8 V.',
    ]
    U = a.uzasadnij_siec
    U('BKP_CELL', 'Biegun + ogniwa: tylko do anody D1301.')
    U('BKP_D', 'Między diodą a rezystorem.')
    U('VBAT_MCU', f'Zasilanie domeny podtrzymywanej (RTC, LSE, rejestry): 1,55–3,6 V ({ST} tab. 17); przy obecnym VDD procesor przełącza domenę na VDD.')
    U('GND', 'Masa — biegun − ogniwa (obudowa gniazda), C1302, C1303.')
    return a
