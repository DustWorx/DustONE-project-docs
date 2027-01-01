"""Arkusz 6.1 — Komunikacja: CAN (TJA1043), wybudzanie, sterowanie zasilaniem (INH).

Źródła: karta NXP TJA1043 Rev. 7.0 (29.09.2026), NXP AH1014 Rev. 1.4, TI TPS65381A-Q1 SLVSDJ1A; produkt.md 3.1 (piny MCU),
4.3 (terminacja), 4.4 (TVS CAN), 6.2 (reguły schematu TJA1043).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '6.1', 'Komunikacja — CAN, wybudzanie, INH'


REW, DATA = 'J', '2027-01-01'
STATUS = 'DO PRZEGLĄDU — rew. J, C6103 do masy'


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    a.element('U6101', 'TJA1043T', 'NXP TJA1043T/1J (SO14, AEC-Q100, Active)', 'SO14',
              'karta NXP TJA1043 Rev. 7.0 (29.09.2026): piny SO14 (rozdz. 6), VBAT/WAKE do 58 V (tab. 7)')
    a.element('R6101', '1 kΩ', 'do doboru (O-063)', '0603', 'NXP AH1014 Rev. 1.4 rozdz. 6.3, rys. 32: 1 kΩ w linii BAT; I_BAT ≤ 70 µA → spadek ≤ 70 mV')
    a.element('C6101', '10 nF 50 V X7R', 'do doboru (O-063)', '0603', 'NXP AH1014 Rev. 1.4 rozdz. 6.3: ok. 10 nF przy pinie BAT (filtr z R6101); 50 V ≥ 40 V (produkt.md 13.1)')
    a.element('C6102', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'NXP AH1014 Rev. 1.4 rozdz. 7.1.1: 47–100 nF przy VCC; zasobnik 5 V po stronie PMIC (arkusz 1.2)')
    a.element('C6103', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'NXP AH1014 Rev. 1.4 rys. 32 (TJA1043): kondensator z VIO do masy, np. 47 nF; przy pinie 5. Pęknięty (zwarty) wyłącza tylko 3,3 V')
    a.element('R6102', '12 kΩ 1 %', 'do doboru (O-063)', '0603', 'TI TPS65381A-Q1 SLVSDJ1A 5.3.7: ≥ 10 kΩ; tab. 7.1, 7.4: próg IGN 2–3 V, upływ ≤ 50 µA → IGN ≥ 4,9 V przy 7 V akumulatora; NXP AH1014 Rev. 1.4 6.3: obciążenie INH ≥ 10 kΩ')
    a.element('R6103', '3,3 kΩ 1 %', 'do doboru (O-063)', '0603', 'NXP AH1014 Rev. 1.4 6.4: 3 kΩ przy VBAT ≤ 40 V (pin ≤ 15 mA, karta NXP TJA1043 Rev. 7.0 (29.09.2026) tab. 7); 3,3 kΩ → 12 mA')
    a.element('R6104', '20 kΩ 1 %', 'do doboru (O-063)', '0603', 'NXP AH1014 Rev. 1.4 6.4: typowo 20 kΩ (maks. ok. 150 kΩ); prąd styku ok. 0,7 mA; puszczony: spadek ≤ 0,23 V przy I_IH ≤ 10 µA (tab. 9) vs próg VBAT−2 V')
    a.element('R6105', '60,4 Ω 1 % 0,25 W', 'do doboru (O-063)', '1206', 'NXP AH1014 Rev. 1.4 rozdz. 6.3: RT = 60 Ω na końcu magistrali (terminacja dzielona); 0,25 W — decyzja Pawła 28.11.2026')
    a.element('R6106', '60,4 Ω 1 % 0,25 W', 'do doboru (O-063)', '1206', 'jw.')
    a.element('C6104', '4,7 nF 50 V X7R', 'do doboru (O-063)', '0603', 'NXP AH1014 Rev. 1.4 rys. 32 i karta TJA1043 Rev. 7.0 tab. 9 (CSPLIT = 4,7 nF); produkt.md 4.3')
    a.element('C6105', '68 pF 50 V C0G', 'do doboru (O-063)', '0603', 'NXP AH1014 Rev. 1.4 8.2: pojemność linii do masy < 100 pF przy 500 kbit/s — 68 pF ±5 % + TVS ≤ 20 pF')
    a.element('C6106', '68 pF 50 V C0G', 'do doboru (O-063)', '0603', 'jw.')
    a.element('D6101', 'TVS CAN 2-kan., ±24 V, 2,5 pF', 'TI ESD2CANFD24-Q1 (SOT-23, AEC-Q101) — zatwierdzona przez Pawła 1.01.2027', 'SOT-23', 'TI SLVSFW5D: 2 kanały, ±24 V, 2,5 pF typ. (≤ 4,2), ±25 kV, 36 V przy 16 A, piny 1 IO1, 2 IO2, 3 GND; zamiast ESD2CAN24-Q1 (stan 0 do 04.2027) — ta sama karta, piny i pole. Przy złączu; z 68 pF C0G suma < 100 pF')

    P = a.ic('U6101', 'TJA1043T', (26, 12), (12, 10), [
        ('1', 'TXD', 'L'), ('4', 'RXD', 'L'), ('6', 'EN', 'L'), ('14', 'STB_N', 'L'), ('8', 'ERR_N', 'L'),
        ('13', 'CANH', 'R'), ('11', 'SPLIT', 'R'), ('12', 'CANL', 'R'),
        ('5', 'VIO', 'T'), ('3', 'VCC', 'T'), ('10', 'VBAT', 'T'),
        ('2', 'GND', 'B'), ('7', 'INH', 'B'), ('9', 'WAKE', 'B'),
    ], odstep={'L': 1.5, 'R': 1.5, 'T': 4, 'B': 4})

    # --- strona procesora: sygnały do arkusza 2.2 -------------------------
    for pin, siec, cel in [('1', 'CAN_TXD', '2.2 PD1 (83)'), ('4', 'CAN_RXD', '9.1 · 2.2 PD0 (82)'),
                           ('6', 'CAN_EN', '2.2 PE2 (1)'), ('14', 'CAN_STB_N', '2.2 PD3 (85)'),
                           ('8', 'CAN_ERR_N', '2.2 PC9 (68)')]:
        x, y = P[pin]
        a.pin('U6101', pin, siec, (x, y))
        a.kreska([(x, y), (16, y)], siec)
        a.zewnetrzna((16, y), siec, cel, 'left')

    # --- zasilanie: VIO, VCC (odsprzęganie), VBAT (1 kΩ + 10 nF) ----------
    for pin, siec in [('5', 'VDD3_3'), ('3', 'VDD5')]:
        x, y = P[pin]
        a.pin('U6101', pin, siec, (x, y))
        a.kreska([(x, y), (x, 30)], siec)
        a.zasilanie((x, 30), siec)
    (xi, _), (xc, _) = P['5'], P['3']
    a.kropka((xi, 25.5), 'VDD3_3')
    a.kreska([(xi, 25.5), (xi - 2, 25.5)], 'VDD3_3')
    a.dwojnik('C', 'C6103', (xi - 2, 25.5), (xi - 2, 23.5), 'VDD3_3', 'GND', '100 nF', strona='right')
    a.masa((xi - 2, 23.5))
    a.kropka((xc, 25.5), 'VDD5')
    a.kreska([(xc, 25.5), (xc + 2.6, 25.5)], 'VDD5')
    a.dwojnik('C', 'C6102', (xc + 2.6, 25.5), (xc + 2.6, 23.5), 'VDD5', 'GND', '100 nF')
    a.masa((xc + 2.6, 23.5))
    x, y = P['10']
    a.pin('U6101', '10', 'CAN_VBAT', (x, y))
    a.kreska([(x, y), (x, 26)], 'CAN_VBAT')
    a.kropka((x, 26), 'CAN_VBAT')
    a.kreska([(x, 26), (x + 2.5, 26)], 'CAN_VBAT')
    a.dwojnik('C', 'C6101', (x + 2.5, 26), (x + 2.5, 23.8), 'CAN_VBAT', 'GND', '10 nF')
    a.masa((x + 2.5, 23.8))
    a.dwojnik('R', 'R6101', (x, 26), (x, 30), 'CAN_VBAT', 'VBAT_PROT', '1 kΩ')
    a.zasilanie((x, 30), 'VBAT_PROT')
    a.tekst((x + 1.2, 31.3), 'za diodą i filtrem LC → 1.1', fontsize=6.5)

    # --- masa ---------------------------------------------------------------
    x, y = P['2']
    a.pin('U6101', '2', 'GND', (x, y)); a.kreska([(x, y), (x, y - 1.5)], 'GND'); a.masa((x, y - 1.5))

    # --- INH → IGN PMIC -----------------------------------------------------
    x, y = P['7']
    a.pin('U6101', '7', 'CAN_INH', (x, y))
    a.dwojnik('R', 'R6102', (x, y), (x, y - 4), 'CAN_INH', 'INH_IGN', '12 kΩ', strona='left')
    a.kreska([(x, y - 4), (x, y - 6), (16, y - 6)], 'INH_IGN')
    a.zewnetrzna((16, y - 6), 'INH_IGN', '1.2 PMIC IGN', 'left')

    # --- WAKE: RS do węzła przycisku, Rexbias do VBAT_PROT -----------------
    x, y = P['9']
    a.pin('U6101', '9', 'CAN_WAKE', (x, y))
    a.dwojnik('R', 'R6103', (x, y), (x, y - 4), 'CAN_WAKE', 'WAKE_SW', '3,3 kΩ', strona='left')
    n = (x, y - 5.5)
    a.kreska([(x, y - 4), n], 'WAKE_SW'); a.kropka(n, 'WAKE_SW')
    a.kreska([n, (x + 4, n[1])], 'WAKE_SW')
    a.dwojnik('R', 'R6104', (x + 4, n[1]), (x + 4, n[1] + 4), 'WAKE_SW', 'VBAT_PROT', '20 kΩ')
    a.zasilanie((x + 4, n[1] + 4), 'VBAT_PROT')
    a.kreska([n, (x, n[1] - 2.5), (x + 8, n[1] - 2.5)], 'WAKE_SW')
    a.zewnetrzna((x + 8, n[1] - 2.5), 'WAKE_SW', '5.2 D5202 (przycisk START)', 'right')

    # --- CAN: linie rozsunięte, terminacja dzielona, 68 pF, TVS, złącze -----
    xh, yh = P['13']; xl, yl = P['12']
    a.pin('U6101', '13', 'CANH', (xh, yh)); a.pin('U6101', '12', 'CANL', (xl, yl))
    XT, YH, YL = xh + 5, 23, 11
    X1, X2, X3, XZ = XT + 3, XT + 7, XT + 10, XT + 15
    a.kreska([(xh, yh), (XT, yh), (XT, YH), (XZ, YH)], 'CANH')
    a.kreska([(xl, yl), (XT, yl), (XT, YL), (XZ, YL)], 'CANL')
    a.zewnetrzna((XZ, YH), 'CANH', '8 złącze', 'right'); a.zewnetrzna((XZ, YL), 'CANL', '8 złącze', 'right')
    ym = P['11'][1]   # środek terminacji na wysokości pinu SPLIT
    a.kropka((X1, YH), 'CANH'); a.kropka((X1, YL), 'CANL')
    a.dwojnik('R', 'R6105', (X1, YH), (X1, ym), 'CANH', 'CAN_TERM', '60,4 Ω', strona='left')
    a.kropka((X1, ym), 'CAN_TERM')
    a.dwojnik('R', 'R6106', (X1, ym), (X1, YL), 'CAN_TERM', 'CANL', '60,4 Ω', strona='left')
    a.dwojnik('C', 'C6104', (X1, ym), (X1 + 2.5, ym), 'CAN_TERM', 'GND', '4,7 nF')
    a.masa((X1 + 2.5, ym))
    for ref, yy, s_ in [('C6105', YH, 'CANH'), ('C6106', YL, 'CANL')]:
        a.kropka((X2, yy), s_)
        a.dwojnik('C', ref, (X2, yy), (X2, yy - 2.2), s_, 'GND', '68 pF')
        a.masa((X2, yy - 2.2))
    a.kropka((X3, YH), 'CANH'); a.kropka((X3, YL), 'CANL')
    a.tvs_podwojny('D6101', (X3, YH - 2.2), (X3, YH), (X3, YL - 2.2), (X3, YL), 'CANH', 'CANL', 'TVS CAN')
    a.masa((X3, YH - 2.2)); a.masa((X3, YL - 2.2))
    # SPLIT do środka terminacji (decyzja Pawła 28.11.2026)
    x, y = P['11']
    a.pin('U6101', '11', 'CAN_TERM', (x, y))
    a.kreska([(x, y), (X1, y)], 'CAN_TERM')
    a.uwagi += [
        'ECU jest stałym końcem magistrali — terminacja dzielona na stałe (produkt.md 4.3); w HMI terminację odłącza się przez wylutowanie R603 i R604 (arkusz H6).',
        'STB_N i EN wprost do portów MCU, bez rezystorów (decyzja Pawła 18.10.2026, założenie Z16). ERR_N — podciąganie wewnętrzne MCU.',
        'INH → IGN PMIC: opadnięcie INH wyłącza PMIC; bit IGN_PWRL nieużywany (produkt.md 6.2).',
        'WAKE_SW w uśpieniu ma napięcie akumulatora (przez R6104). Od 8.12.2026 przycisk START ściąga WAKE_SW przez diodę D5202 (5.2) z osobnego przewodu START_SW. Rew. F (12.12.2026, decyzja Pawła): USB nie budzi ECU — port USB jest izolowany (arkusz 6.2), WAKE_SW ściąga tylko przycisk START.',
        'PCB: C6101 przy pinie 10, C6102 przy pinie 3, C6103 przy pinie 5, z własną przelotką do masy; terminacja, C6105, C6106 i D6101 przy złączu; CANH/CANL jako para.',
    ]
    a.decyzje += [
    ]
    a.uwagi.append('Ryzyko przyjęte (Paweł 28.11.2026): podwójne zwarcie w wiązce (CANH do +16 V i CANL do masy) daje ~1,1 W na R6105 i R6106 — '
                   'rezystory 0,25 W się przerwą; ECU pracuje dalej bez HMI (SYS-COM-008).')
    U = a.uzasadnij
    U('U6101', '1', 'Nadawanie CAN z FDCAN1 — produkt.md 3.1 (PD1, pin 83).')
    U('U6101', '2', 'Masa układu.')
    U('U6101', '3', 'Zasilanie nadajnika 5 V z PMIC (VDD5), odsprzęganie przy pinie — produkt.md 6.2.')
    U('U6101', '4', 'Odbiór CAN do FDCAN1 — produkt.md 3.1 (PD0, pin 82).')
    U('U6101', '5', 'Poziom logiki 3,3 V procesora (produkt.md 6.2). C6103 z VIO do masy — NXP AH1014 Rev. 1.4 rys. 32 (do rew. I był wpięty do VCC; decyzja Pawła 1.01.2027).')
    U('U6101', '6', 'Wybór trybu, wprost z portu MCU bez rezystora — decyzja Pawła 18.10.2026 (Z16); produkt.md 3.1 (PE2, pin 1).')
    U('U6101', '7', 'Wyjście INH steruje wejściem IGN PMIC: opadnięcie INH wyłącza zasilanie ECU; rezystor ≥ 10 kΩ — produkt.md 6.2.')
    U('U6101', '8', 'Sygnalizacja usterki i przyczyny wybudzenia; podciąganie wewnętrzne MCU — produkt.md 3.1 (PC9, pin 68), 6.2.')
    U('U6101', '9', 'Wybudzenie lokalne: przycisk START (przez D5202) ściąga WAKE_SW do masy; USB nie budzi (12.12.2026). R6103 ogranicza prąd pinu do ≤ 15 mA przy 40 V — produkt.md 6.2.')
    U('U6101', '10', 'Zasilanie z akumulatora za ochroną wejścia; R6101 1 kΩ + C6101 10 nF przy pinie ograniczają prąd i filtrują przepięcia — produkt.md 6.2.')
    U('U6101', '11', 'Wyjście 0,5·VCC do środka terminacji: stabilizuje poziom recesywny przy wyłączonym HMI — decyzja Pawła 28.11.2026; karta TJA1043 (SPLIT), NXP TR1135.')
    U('U6101', '12', 'Linia CANL do złącza: terminacja dzielona, 68 pF do masy, TVS; suma pojemności < 100 pF (NXP AH1014 Rev. 1.4 8.2) — produkt.md 4.3, 4.4.')
    U('U6101', '13', 'Linia CANH do złącza: terminacja dzielona, 68 pF do masy, TVS; suma pojemności < 100 pF (NXP AH1014 Rev. 1.4 8.2) — produkt.md 4.3, 4.4.')
    U('U6101', '14', 'Wybór trybu (czuwanie), wprost z portu MCU bez rezystora — decyzja Pawła 18.10.2026 (Z16); produkt.md 3.1 (PD3, pin 85).')
    a.uzasadnij_siec('WAKE_SW', 'Węzeł wybudzenia: w uśpieniu R6104 utrzymuje VBAT, START (przez D5202) ściąga do masy; prąd tylko przy wciśnięciu. R6104 20 kΩ — NXP AH1014 Rev. 1.4 6.4.')
    a.uzasadnij_siec('INH_IGN', 'Wejście IGN PMIC za rezystorem R6102 — produkt.md 6.2.')
    a.uzasadnij_siec('VBAT_PROT', 'Szyna akumulatora za diodą i filtrem LC (arkusz 1.1).')
    a.uzasadnij_siec('GND', 'Masa.')
    return a
