"""Arkusz 1.2 — Zasilanie: PMIC TI TPS65381A-Q1.

Źródła: karta TI TPS65381A-Q1 SLVSDJ1A (rev. A, maj 2017) — piny (rozdz. 3), warunki
zalecane (4.5), charakterystyki (4.6), opis (5.3); lista kontrolna TI SLVA611A
(kwiecień 2017) — tab. 1 pin po pinie; TDK SPM7054VC-330M-D (33 µH ±20 %: DCR 101 mΩ typ., ≤ 116 mΩ, Isat 3,8 / 5,1 A typ. przy spadku L o 20 / 30 %, Itemp 3,3 A przy +40 °C, 80 V, AEC-Q200);
produkt.md 3.1 (piny MCU), 4.1, 4.5, 5.1; ECU-PWR-008a/b.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '1.2', 'Zasilanie — PMIC TPS65381A-Q1'
REW, DATA = 'J', '2026-12-23'
STATUS = 'DO PRZEGLĄDU — rew. J: tylko nazwy pinów D1201 (A/K zamiast 1/2)'
K = 'TPS65381A-Q1 SLVSDJ1A'
L = 'TI SLVA611A tab. 1'


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    a.element('U1201', 'TPS65381A-Q1', 'TPS65381AQDAPRQ1', 'HTSSOP-32', f'{K} rozdz. 3 (piny); produkt.md 4.5 (arkusz kwalifikacji, decyzja Pawła 1.11.2026)')
    a.element('C1201', '100 nF 50 V X7R', 'do doboru (O-063)', '0603', f'{L} pin 29: 0,1 µF + 0,01 µF przy VBATP, zasobnik 10–100 µF (C1102…C1105, arkusz 1.1)')
    a.element('C1202', '10 nF 50 V X7R', 'do doboru (O-063)', '0603', 'jw.; filtr wejściowy R1101 + C1102…C1105: fg ≈ 5 kHz ≤ fSW/10 = 40 kHz')
    a.element('C1203', '100 nF 50 V X7R', 'do doboru (O-063)', '0603', f'{L} pin 1: ≥ 0,1 µF przy VBAT_SAFING, napięcie znamionowe powyżej zasilania')
    a.element('C1204', '100 nF 50 V X7R', 'do doboru (O-063)', '0603', f'{L} pin 2: 0,1 µF między VCP a VBATP, > 20 V; {K} 4.5')
    a.element('C1205', '10 nF 50 V X7R', 'do doboru (O-063)', '0603', f'{L} pin 3/4: 0,01 µF między CP1 a CP2, napięcie powyżej zasilania')
    a.element('L1201', '33 µH ±20 %', 'TDK SPM7054VC-330M-D — decyzja Pawła 23.12.2026', 'SMD 7,5×7,0×5,4', f'{K} 4.5: 22–33 µH; min. 26,4 µH, przy limicie SDN6 2,5 A ({K} 4.6 wiersz 1.4) spadek L ≤ 13 % (liniowo do Isat 3,8 A przy −20 %) → ≥ 22,9 µH; TDK (karta serii SPM7054VC-D): Isat 3,8 / 5,1 A typ. przy −20 / −30 % L, DCR ≤ 116 mΩ, Itemp 3,3 A (+40 °C), 80 V ≥ 40 V na SDN6, drgania 30 g, AEC-Q200. Strata przy 0,5 A: 29 mW; spadek napięcia przy rozruchu z 7 V większy o ok. 25 mV niż na dławiku Coilcraft')
    a.element('D1201', 'Schottky 100 V 3 A', 'Nexperia PMEG100T30ELP-QX — zatwierdzona przez Pawła 21.12.2026', 'CFP5 (SOD128)',
              f'Nexperia PMEG100T30ELP-Q: 100 V, 3 A, VF ≤ 0,8 V przy 3 A, AEC-Q101, Tj ≤ 175 °C — ta sama rodzina i obudowa co D1102. {L}: przykład SS3H09/10 lub MBRS340T3; SDN6 maks. 40 V ({K} 4.1); przy zwarciu VDD6 dioda niesie do 2,5 A średnio — 3 A')
    for i, ref in enumerate(['C1209', 'C1210', 'C1211', 'C1212']):
        a.element(ref, '10 µF 50 V X7S', 'GCJ32EC71H106KA01L (jak C1102)' if i == 0 else 'jw.', '1210',
                  f'{K} 4.5: VDD6 22–47 µF, ESR 100–300 mΩ; 4 × 10 µF ≈ 32–40 µF przy 6 V (50 V znamionowe — zapas na uszkodzenie przetwornicy)' if i == 0 else 'jw.')
    a.element('R1202', '0,15 Ω 1 %', 'do doboru (O-063)', '0805', f'{K} 4.5, 6.2.2.1: ESR wyjścia VDD6 100–300 mΩ (przykład karty: 100 mΩ) — rezystor szeregowy z C1209…C1212')
    a.element('C1206', '100 nF 50 V X7R', 'do doboru (O-063)', '0603', f'{L} pin 27: opcjonalnie 0,1 µF ‖ 0,01 µF przy VDD6')
    a.element('C1207', '10 nF 50 V X7R', 'do doboru (O-063)', '0603', 'jw.')
    a.element('C1208', '100 nF 50 V X7R', 'do doboru (O-063)', '0603', f'{L} pin 16: ≥ 0,1 µF przy VSIN; VSIN z VDD6 dla VSOUT1 ≤ 5 V (karta TPS65381-Q1 rozdz. 6)')
    a.element('C1213', '4,7 µF 50 V X7R', 'do doboru (O-063)', '1210', f'{K} 4.5: VSOUT1 0,5–10 µF; {L} pin 17: ≥ 0,5 µF efektywnie; 50 V — VSOUT1 znosi zwarcie do 18 V (produkt.md 4.5)')
    a.element('C1214', '2,2 µF 16 V X7R', 'do doboru (O-063)', '0805', f'{K} 4.5: VDD5 1–5 µF łącznie z odsprzęganiem odbiorników (suma sprawdzana kontrolą); {L} pin 20: ≥ 1 µF efektywnie')
    a.element('C1215', '1,5 µF 16 V X7R', 'do doboru (O-063) — z krzywą DC-bias: ≥ 1 µF przy 3,3 V', '0805 albo 1206', f'{K} 4.5: VDD3/5 1–5 µF łącznie z odsprzęganiem procesora i peryferiów; {L} pin 21: ≥ 1 µF efektywnie. Rew. C (13.12.2026, decyzja Pawła): 2,2 → 1,5 µF, żeby odsprzęganie arkusza 7.1 zmieściło się w 5 µF (szyna 4,42 µF po 7.1)')
    a.element('C1216', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{L} pin 22: ≥ 0,1 µF przy VDDIO; VDDIO = 3,3 V (poziom logiki SPI, NRES, ENDRV)')
    a.element('R1201', '22 kΩ 1 %', 'do doboru (O-063)', '0603', f'{K} 4.5 wiersz 9.3: 0–22 kΩ; 4.6 wiersz 9.4a: 22 kΩ → przedłużenie resetu 4,05–4,95 ms; otwarty pin = stały RESET')

    P = a.ic('U1201', 'TPS65381A-Q1', (34, 6), (14, 28), [
        ('29', 'VBATP', 'L'), ('1', 'VBAT_SAFING', 'L'), ('2', 'VCP', 'L'), ('3', 'CP1', 'L'), ('4', 'CP2', 'L'),
        ('30', 'IGN', 'L'), ('14', 'CANWU', 'L'), ('31', 'SEL_VDD3/5', 'L'),
        ('6', 'NRES', 'L'), ('7', 'DIAG_OUT', 'L'), ('8', 'NCS', 'L'), ('9', 'SDI', 'L'), ('10', 'SDO', 'L'),
        ('11', 'SCLK', 'L'), ('13', 'ERROR/WDI', 'L'), ('32', 'ENDRV', 'L'),
        ('28', 'SDN6', 'R'), ('27', 'VDD6', 'R'), ('16', 'VSIN', 'R'), ('17', 'VSOUT1', 'R'), ('15', 'VSFB1', 'R'),
        ('18', 'VTRACK1', 'R'), ('20', 'VDD5', 'R'), ('21', 'VDD3/5', 'R'), ('22', 'VDDIO', 'R'),
        ('24', 'VDD1_SENSE', 'R'), ('26', 'VDD1_G', 'R'),
        ('12', 'RSTEXT', 'B'), ('5', 'PGND', 'B'), ('25', 'PGND', 'B'), ('19', 'GND', 'B'), ('23', 'GND', 'B'), ('EP', 'PAD', 'B'),
    ], odstep={'L': 1.5, 'R': 2.5, 'T': 2, 'B': 2.2})
    y = lambda p: P[p][1]

    # --- zasilanie z akumulatora: VBATP, VBAT_SAFING, VCP, CP1/CP2 ----------------------
    XB = 24
    a.pin('U1201', '29', 'VBAT_PROT', P['29']); a.kreska([P['29'], (XB, y('29'))], 'VBAT_PROT'); a.kropka((XB, y('29')), 'VBAT_PROT')
    a.pin('U1201', '1', 'VBAT_PROT', P['1']); a.kreska([P['1'], (XB, y('1')), (XB, 35)], 'VBAT_PROT')
    a.kreska([(XB, 35), (9, 35)], 'VBAT_PROT')
    a.zewnetrzna((9, 35), 'VBAT_PROT', '1.1', 'left')
    for x, ref, opis in [(21, 'C1201', '100 nF'), (18, 'C1202', '10 nF'), (15, 'C1203', '100 nF')]:
        a.kropka((x, 35), 'VBAT_PROT')
        a.dwojnik('C', ref, (x, 35), (x, 32.3), 'VBAT_PROT', 'GND', opis, strona='left')
        a.masa((x, 32.3))
    a.pin('U1201', '2', 'PMIC_VCP', P['2']); a.kreska([P['2'], (28, y('2'))], 'PMIC_VCP')
    a.dwojnik('C', 'C1204', (28, y('2')), (26, y('2')), 'PMIC_VCP', 'VBAT_PROT', '100 nF', strona='left')
    a.kreska([(26, y('2')), (26, y('1'))], 'VBAT_PROT'); a.kropka((26, y('1')), 'VBAT_PROT')
    a.pin('U1201', '3', 'PMIC_CP1', P['3']); a.kreska([P['3'], (30, y('3'))], 'PMIC_CP1')
    a.pin('U1201', '4', 'PMIC_CP2', P['4']); a.kreska([P['4'], (30, y('4'))], 'PMIC_CP2')
    a.dwojnik('C', 'C1205', (30, y('3')), (30, y('4')), 'PMIC_CP1', 'PMIC_CP2', '10 nF', strona='left')

    # --- budzenie i konfiguracja ----------------------------------------------------------
    a.pin('U1201', '30', 'INH_IGN', P['30']); a.kreska([P['30'], (22, y('30'))], 'INH_IGN')
    a.zewnetrzna((22, y('30')), 'INH_IGN', '6.1 (INH przez R6102)', 'left')
    a.nc('U1201', '14', P['14'], 'NC — budzenie przez IGN', strona='left')
    a.nc('U1201', '31', P['31'], 'NC = 3,3 V', strona='left')

    # --- interfejs procesora ----------------------------------------------------------------
    for pin, siec, cel in [('6', 'PMIC_NRES', '2.1 NRST'), ('7', 'PMIC_DIAG', '2.2 PD9 (56)'),
                           ('8', 'PMIC_NCS', '2.2 PD6 (88)'), ('9', 'PMIC_SDI', '2.2 PC12 (81)'),
                           ('10', 'PMIC_SDO', '2.2 PC11 (80)'), ('11', 'PMIC_SCLK', '2.2 PC10 (79)'),
                           ('13', 'PMIC_WDI', '2.2 PE4 (3)'), ('32', 'ENDRV', '3.2 · 5.2 · 9.1 · 2.2 PE5 (4)')]:
        a.pin('U1201', pin, siec, P[pin]); a.kreska([P[pin], (22, y(pin))], siec)
        a.zewnetrzna((22, y(pin)), siec, cel, 'left')

    # --- RSTEXT i masy (dół) -----------------------------------------------------------------
    x, yy = P['12']
    a.pin('U1201', '12', 'PMIC_RSTEXT', P['12'])
    a.dwojnik('R', 'R1201', (x, yy), (x, yy - 3), 'PMIC_RSTEXT', 'GND', '22 kΩ', strona='left')
    a.masa((x, yy - 3))
    masy = ['5', '25', '19', '23', 'EP']
    yb = P['5'][1] - 1.5
    for p in masy:
        a.pin('U1201', p, 'GND', P[p]); a.kreska([P[p], (P[p][0], yb)], 'GND')
    a.kreska([(P['5'][0], yb), (P['EP'][0], yb)], 'GND')
    for p in masy[1:-1]:
        a.kropka((P[p][0], yb), 'GND')
    a.kreska([(P['EP'][0], yb), (P['EP'][0] + 1.5, yb)], 'GND'); a.masa((P['EP'][0] + 1.5, yb))

    # --- przetwornica VDD6 -----------------------------------------------------------------
    ys, yv = y('28'), y('27')
    a.pin('U1201', '28', 'PMIC_SDN6', P['28']); a.kreska([P['28'], (51, ys)], 'PMIC_SDN6'); a.kropka((51, ys), 'PMIC_SDN6')
    a.dwojnik('D', 'D1201', (51, ys + 3), (51, ys), 'GND', 'PMIC_SDN6', 'PMEG100T30ELP-Q', strona='right', piny=('A', 'K'))
    a.masa((51, ys + 3), gora=True)
    a.dwojnik('L', 'L1201', (52.5, ys), (57, ys), 'PMIC_SDN6', 'VDD6', '33 µH')
    a.kreska([(51, ys), (52.5, ys)], 'PMIC_SDN6')
    a.kreska([(57, ys), (57, yv)], 'VDD6'); a.kropka((57, yv), 'VDD6')
    a.pin('U1201', '27', 'VDD6', P['27']); a.kreska([P['27'], (68.5, yv)], 'VDD6')
    for x, ref, opis in [(59.5, 'C1206', '100 nF'), (62.5, 'C1207', '10 nF'), (65.5, 'C1208', '100 nF')]:
        a.kropka((x, yv), 'VDD6')
        a.dwojnik('C', ref, (x, yv), (x, yv + 3), 'VDD6', 'GND', opis, strona='right')
        a.masa((x, yv + 3), gora=True)
        a.dwojnik('R', 'R1202', (68.5, yv), (68.5, yv + 2.5), 'VDD6', 'PMIC_VDD6_ESR', '0,15 Ω', strona='left')
    a.kreska([(68.5, yv + 2.5), (77.5, yv + 2.5)], 'PMIC_VDD6_ESR')
    for i, x in enumerate([70, 72.5, 75, 77.5]):
        ref = f'C12{9 + i:02d}'
        if x < 77.5:
            a.kropka((x, yv + 2.5), 'PMIC_VDD6_ESR')
        a.dwojnik('C', ref, (x, yv + 2.5), (x, yv + 5.5), 'PMIC_VDD6_ESR', 'GND', '', strona='right')
        a.masa((x, yv + 5.5), gora=True)
    a.tekst((69.5, yv + 7.3), 'C1209…C1212: 4 × 10 µF 50 V', fontsize=7)

    # --- VSIN, VSOUT1, VSFB1, VTRACK1 ------------------------------------------------------
    a.pin('U1201', '16', 'VDD6', P['16']); a.kreska([P['16'], (53, y('16')), (53, yv)], 'VDD6'); a.kropka((53, yv), 'VDD6')
    a.pin('U1201', '17', 'VSOUT1', P['17']); a.kreska([P['17'], (70, y('17'))], 'VSOUT1')
    a.zewnetrzna((70, y('17')), 'VSOUT1', '4.2', 'right')
    a.kropka((58, y('17')), 'VSOUT1')
    a.dwojnik('C', 'C1213', (58, y('17')), (58, y('17') + 2.7), 'VSOUT1', 'GND', '4,7 µF', strona='right')
    a.masa((58, y('17') + 2.7), gora=True)
    a.pin('U1201', '15', 'VSOUT1', P['15']); a.kreska([P['15'], (51, y('15')), (51, y('17'))], 'VSOUT1'); a.kropka((51, y('17')), 'VSOUT1')
    a.pin('U1201', '18', 'VDD5', P['18']); a.kreska([P['18'], (52, y('18')), (52, y('20'))], 'VDD5'); a.kropka((52, y('20')), 'VDD5')

    # --- VDD5, VDD3/5, VDDIO ---------------------------------------------------------------
    a.pin('U1201', '20', 'VDD5', P['20']); a.kreska([P['20'], (70, y('20'))], 'VDD5')
    a.zewnetrzna((70, y('20')), 'VDD5', '3.2 4.1 6.1', 'right')
    a.kropka((58, y('20')), 'VDD5')
    a.dwojnik('C', 'C1214', (58, y('20')), (58, y('20') + 2.7), 'VDD5', 'GND', '2,2 µF', strona='right')
    a.masa((58, y('20') + 2.7), gora=True)
    a.pin('U1201', '21', 'VDD3_3', P['21']); a.kreska([P['21'], (70, y('21'))], 'VDD3_3')
    a.zewnetrzna((70, y('21')), 'VDD3_3', '2.1 6.1 7.1', 'right')
    for x, ref, opis in [(58, 'C1215', '1,5 µF'), (54.5, 'C1216', '100 nF')]:
        a.kropka((x, y('21')), 'VDD3_3')
        a.dwojnik('C', ref, (x, y('21')), (x, y('21') - 2.7), 'VDD3_3', 'GND', opis, strona='left')
        a.masa((x, y('21') - 2.7))
    a.pin('U1201', '22', 'VDD3_3', P['22']); a.kreska([P['22'], (51, y('22')), (51, y('21'))], 'VDD3_3'); a.kropka((51, y('21')), 'VDD3_3')
    a.nc('U1201', '24', P['24'], 'NC — VDD1 nieużywany')
    a.nc('U1201', '26', P['26'], 'NC')

    a.uwagi += [
        f'PGND (5, 25), GND (19, 23) i pad termiczny łączone pod układem; przelotki termiczne do płaszczyzny masy ({L}).',
        'Pętla przetwornicy SDN6–L1201–D1201–C1209…C1212 jak najkrótsza; C1206, C1207 przy pinie 27, C1208 przy pinie 16 (VSIN), C1216 przy pinie 22 (VDDIO).',
        f'VSOUT1 wychodzi do wiązki — ochrona przepięciowa i filtr linii na arkuszu 4.2 ({L} pin 17). VSFB1 jako wtórnik (VSOUT1 = VDD5 ±35 mV, ECU-PWR-008b).',
        f'Łączna pojemność na VDD5 i VDD3_3 z odsprzęganiem odbiorników na innych arkuszach: 1–5 µF ({K} 4.5) — sumuje kontrola schematu.',
        'ENDRV ma poziom VDDIO = 3,3 V: bramka AND na arkuszu 3.2 (zasilana z VDD5) musi mieć wejścia o progu TTL (np. HCT/AHCT).',
        f'SEL_VDD3/5 otwarty = 3,3 V, zatrzaskiwany przy pierwszym starcie; VDD1 nieużywany — piny 24 i 26 otwarte; CANWU otwarty — budzenie przez IGN ({L}).',
        'R6102 (arkusz 6.1) umieścić przy pinie 30 (IGN).',
        'C1102…C1105 (arkusz 1.1) umieścić między R1101 a pinem 29 — zasobnik VBATP blisko układu; C1201…C1203 tuż przy pinach 29 i 1 '
        '(odsprzęganie wysokiej częstotliwości). Łącznie na VBAT_PROT 40,3 µF nominalnie — w granicach 10–100 µF (TI SLVA611A pin 29), sumuje kontrola.',
    ]
    U = a.uzasadnij
    U('U1201', '1', f'Wejście nadzoru napięcia — łączone z VBATP, wejście chronione przed odwróceniem polaryzacji ({K} rozdz. 3; {L}).')
    U('U1201', '2', f'Wyjście pompy ładunku; C1204 100 nF do VBATP ({L} pin 2). Obciążenie VCP < 100 µA ({K} 5.3.6).')
    U('U1201', '3', f'Kondensator pompy 10 nF do CP2 ({L}).')
    U('U1201', '4', f'Kondensator pompy 10 nF do CP1 ({L}).')
    U('U1201', '5', 'Masa mocy przetwornicy.')
    U('U1201', '6', f'Reset procesora, otwarty dren z podciąganiem wewn. 3–6 kΩ ({K} 4.6 wiersz 9.2).')
    U('U1201', '7', 'Multiplekser diagnostyczny do ADC (PD9): VMON_BG 2,5 V, szyny /2, /4, /10 — produkt.md 5.1; bez filtra, długi czas próbkowania.')
    U('U1201', '8', 'SPI3 — wybór układu (osobna magistrala PMIC, decyzja Pawła 3.11.2026); podciąganie wewnętrzne.')
    U('U1201', '9', 'SPI3 MOSI → SDI; ściąganie wewnętrzne.')
    U('U1201', '10', 'SPI3 MISO ← SDO.')
    U('U1201', '11', 'SPI3 SCK; ściąganie wewnętrzne.')
    U('U1201', '12', f'R1201 22 kΩ: przedłużenie resetu 4,05–4,95 ms ({K} 4.6 wiersz 9.4a); otwarty = stały RESET.')
    U('U1201', '13', 'Sygnał usterki procesora w trybie watchdoga pytanie–odpowiedź (O-012); z PE4.')
    U('U1201', '14', f'Nieużywany — budzenie przez IGN; ściąganie wewnętrzne, pin otwarty ({L} pin 14).')
    U('U1201', '15', f'VSFB1 = VSOUT1 (wtórnik) — tryb śledzenia VDD5 ({K} 5.3.5; {L} pin 15).')
    U('U1201', '16', f'Zasilanie VSOUT1 z VDD6 (VSOUT1 ≤ 5 V); C1208 100 nF przy pinie ({L} pin 16).')
    U('U1201', '17', f'Zasilanie czujników w wiązce, C1213 4,7 µF (0,5–10 µF, {K} 4.5); ograniczenie prądu 120–500 mA (wiersz 5.14).')
    U('U1201', '18', f'VTRACK1 = VDD5 (> 1,2 V) → tryb śledzenia ({K} 5.3.5).')
    U('U1201', '19', 'Masa analogowa.')
    U('U1201', '20', f'Szyna 5 V (4,9–5,1 V, {K} wiersz 2.1): TJA1043, MAX9926, komparator, bramka AND; C1214 2,2 µF.')
    U('U1201', '21', 'Szyna 3,3 V (SEL otwarty): procesor, pamięć, AIS2IH, VIO TJA1043; C1215 1,5 µF (rew. C).')
    U('U1201', '22', f'VDDIO = 3,3 V — poziom logiki pinów do procesora ({K} R1.4: 3,3–5 V); C1216 100 nF.')
    U('U1201', '23', 'Masa analogowa.')
    U('U1201', '24', f'VDD1 nieużywany — pin otwarty ({K} 5.3.4).')
    U('U1201', '25', 'Masa mocy.')
    U('U1201', '26', f'VDD1 nieużywany — pin otwarty ({K} 5.3.4).')
    U('U1201', '27', f'Wyjście przetwornicy 6 V i zasilanie regulatorów: 4 × 10 µF przez R1202 0,15 Ω (ESR 100–300 mΩ, {K} 4.5) + 100 nF ‖ 10 nF.')
    U('U1201', '28', f'Węzeł przełączający: L1201 33 µH do VDD6, D1201 do masy; limit prądu szczytowego 1,5–2,5 A ({K} wiersz 1.4).')
    U('U1201', '29', f'Zasilanie główne z VBAT_PROT (arkusz 1.1, za diodą); C1201 100 nF + C1202 10 nF przy pinie ({L} pin 29).')
    U('U1201', '30', 'Budzenie z INH TJA1043 przez R6102 12 kΩ (arkusz 6.1); filtr wewnętrzny 7,5–22 ms.')
    U('U1201', '31', f'Otwarty = 3,3 V na VDD3/5 ({K} 5.3.3); podciąganie wewnętrzne 20 µA.')
    U('U1201', '32', f'ENDRV — sprzętowe zezwolenie: bramka AND zapłonu (3.2), PROFET rozrusznika (5.2), odczyt PE5; podciąganie wewn. do VDDIO ({K} wiersz 9.2).')
    U('U1201', 'EP', f'Pad termiczny do GND i PGND, przelotki termiczne ({K} rozdz. 3; {L}).')
    a.uzasadnij_siec('VDD6', 'Szyna 6 V przetwornicy wstępnej (5,4–6,6 V) — tylko wewnątrz arkusza: VDD5, VDD3/5, VSIN.')
    a.uzasadnij_siec('PMIC_VDD6_ESR', f'Węzeł między R1202 a C1209…C1212 — rezystor ustala ESR wyjścia VDD6 ({K} 4.5).')
    a.uzasadnij_siec('VBAT_PROT', 'Szyna logiki z arkusza 1.1.')
    a.uzasadnij_siec('PMIC_VCP', 'Pompa ładunku — C1204 do VBATP.')
    return a
