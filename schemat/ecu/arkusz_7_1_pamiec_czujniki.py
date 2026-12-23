"""Arkusz 7.1 — Pamięć logów i czujniki na płytce: S25FL128L (SPI1), AIS2IH i KP464 (SPI2).

Decyzje Pawła 13.12.2026: pamięć Infineon S25FL128LAGMFM010 (AEC-Q100 Grade 1, 16 MB = 128 Mbit, ta sama obudowa SOIC-8 208 mil
co wcześniejszy W25Q128JV — wersja motoryzacyjna W25Q niedostępna), C1215 na arkuszu 1.2 zmniejszony do 1,5 µF, żeby odsprzęganie
tego arkusza zmieściło się w limicie 5 µF szyny VDD3_3. AIS2IH — decyzja 25.10.2026 (O-027); KP464 — montowany od MVP-A (25.10.2026).
Obliczenia: scripts/pamiec_czujniki.py.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '7.1', 'Pamięć logów i czujniki — S25FL128L, AIS2IH, KP464'
REW, DATA = 'B', '2026-12-23'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
SP = 'scripts/pamiec_czujniki.py'
IF = 'Infineon S25FL128L 002-00124 Rev. *M/*N'
ST = 'ST AIS2IH DS12421 Rev 4'
KP = 'Infineon KP464 Rev. 1.20'


def c_pion(a, ref, x, y_od, opis, dl=2.4, siec='VDD3_3'):
    """Kondensator pionowy z sieci zasilania w dół do masy, opis z prawej."""
    a.d.add(elm.Capacitor().endpoints((x, y_od), (x, y_od - dl)))
    a.pin(ref, '1', siec, (x, y_od)); a.pin(ref, '2', 'GND', (x, y_od - dl))
    a.masa((x, y_od - dl))
    a.ax.text(x + 0.45, y_od - dl / 2, f'{ref}\n{opis}', ha='left', va='center', fontsize=7)


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('U7101', 'S25FL128L, 128 Mbit (16 MB)', 'S25FL128LAGMFM010 — zatwierdzony przez Pawła 13.12.2026', 'SOIC-8 208 mil',
      f'{IF}: AEC-Q100 Grade 1 (−40…+125 °C), 2,7–3,6 V; odczyt 03h ≤ 50 MHz, 0Bh ≤ 133 MHz; czuwanie 20 µA, uśpienie głębokie 2 µA; '
      'program/kasowanie ≤ 40 mA; start ≤ 300 µs od 2,7 V; sektory 4 kB, 100 000 cykli; ID 01h 60h 18h. Domyślnie CR2NV = 60h (RESET# na pinie 7 '
      'wyłączony, adres 3-bajtowy), CR1NV = 00h (QUAD = 0 — piny 3 i 7 to WP# i IO3/RESET#). TME, Mouser, DigiKey (13.12.2026)')
    E('C7101', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{IF}: ok. 0,1 µF przy pinie VCC')
    E('R7101', '10 kΩ', 'do doboru (O-063)', '0603',
      'CS# pamięci w stanie wysokim, gdy pin procesora jest w wysokiej impedancji (reset, start) — karta nie podaje wewnętrznego podciągania CS#')
    E('U7102', 'AIS2IH', 'AIS2IHTR — decyzja Pawła 25.10.2026 (O-027)', 'LGA-12 2 × 2 mm',
      f'{ST}: AEC-Q100, −40…+115 °C (Z17), SPI ≤ 10 MHz, tryb 3 (SPC wysoko przy CS wysokim); 140/180 µA (wysoka wydajność), 0,1/5 µA wyłączony; '
      'CS i SDO/SA0 z wewnętrznym podciąganiem 20–54 kΩ; INT1 przeciwsobny, aktywny wysoki (domyślnie); RES do masy')
    E('C7102', '100 nF 16 V X7R', 'do doboru (O-063)', '0603',
      f'{ST} rozdz. 5: 100 nF przy VDD (pin 9). 10 µF z „typowej praktyki” pominięty — szyna VDD3_3 ma limit 5 µF (kontrola 6, {SP} p. 4)')
    E('C7103', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{ST} rys. 6: 100 nF przy Vdd_IO (pin 10)')
    E('R7102', '0 Ω (opcja 100 Ω)', 'do doboru (O-063)', '0603',
      'Pole na filtr zasilania AIS2IH (propozycja Pawła 13.12.2026, Z59). Domyślnie 0 Ω — ACC_VDD = VDD3_3. Opcja filtra: 100 Ω + C7105 — '
      f'spadek ≤ 18 mV przy 180 µA, narost VDD ok. 1 ms; VDD i Vdd_IO razem za rezystorem, bo karta wymaga Vdd_IO ≤ Vdd + 0,1 V ({ST} tab. 4)')
    E('C7105', '10 µF 10 V X7R — nieobsadzony', 'nieobsadzony (opcja Z59) — do doboru (O-063)', '0805',
      f'{ST} rozdz. 4: 100 nF + 10 µF przy pinie 9 jako „typowa praktyka”. Opcja A (R7102 0 Ω): szyna VDD3_3 14,42 µF — ponad 1–5 µF z karty PMIC, '
      'tylko jako próba na stole (T-PWR-015 i start). Opcja B (R7102 100 Ω): filtr RC, pojemność za rezystorem jak w Z44')
    E('U7103', 'KP464', 'KP464XTMA2 — decyzja Pawła 23.12.2026 (aktualny numer Infineon; XTMA1 wycofywany; KP464E = rozszerzony zakres pomiaru temperatury, niepotrzebny)', 'PG-DFN-8-1 4,5 × 5,1 mm',
      f'{KP}: AEC-Q103-002, −40…+125 °C, 40–115 kPa, ±1,0 kPa (0…85 °C); 3,0–5,25 V, ≤ 3,5 mA, uśpienie ≤ 10 µA; start ≤ 10 ms; SPI ≤ 5 MHz, '
      'SDI próbkowane na zboczu opadającym CLK; wejścia NCS/CLK/SDI z prądem podciągającym 5–100 µA; SDO w wysokiej impedancji przy NCS wysokim; '
      'VPROG do masy (tylko programowanie EEPROM 16,1 V — płytka ewaluacyjna Infineon: 0 Ω do masy)')
    E('C7104', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{KP}: 100 nF typ. (min. 30 nF), < 10 mm od VDD')

    # ---------------- AIS2IH (SPI2) ----------------
    LA = [('12', 'INT1', 'L'), ('2', 'CS', 'L'), ('3', 'SDO', 'L'), ('1', 'SPC', 'L'), ('4', 'SDI', 'L'),
          ('9', 'VDD', 'R'), ('10', 'Vdd_IO', 'R'), ('11', 'INT2', 'R'), ('5', 'NC', 'R'), ('7', 'RES', 'R'), ('6', 'GND', 'R'), ('8', 'GND', 'R')]
    A = a.ic('U7102', 'AIS2IH', (24, 21), (8, 12), LA, odstep={'L': 2.0, 'R': 1.5, 'T': 2, 'B': 2})
    for p, siec, cel in (('12', 'ACC_INT', '2.2 PE0 (97)'), ('2', 'ACC_CS', '2.2 PD7 (89)'), ('3', 'SPI2_MISO', '2.2 PB14 (53) · 5.5 · U7103'),
                         ('1', 'SPI2_SCK', '2.2 PF10 (11) · 5.5 · U7103'), ('4', 'SPI2_MOSI', '2.2 PB15 (54) · 5.5 · U7103')):
        a.pin('U7102', p, siec, A[p]); a.kreska([A[p], (14.0, A[p][1])], siec)
        a.zewnetrzna((14.0, A[p][1]), siec, cel, 'left')
    xr = A['9'][0] + 1.5
    for p in ('9', '10'):
        a.pin('U7102', p, 'ACC_VDD', A[p]); a.kreska([A[p], (xr, A[p][1])], 'ACC_VDD')
    a.kreska([(xr, A['10'][1]), (xr, A['9'][1])], 'ACC_VDD')
    a.kropka((xr, A['9'][1]), 'ACC_VDD')
    a.dwojnik('R', 'R7102', (xr, A['9'][1]), (xr, A['9'][1] + 2.8), 'ACC_VDD', 'VDD3_3', '0 Ω\n(opcja 100 Ω)', strona='left')
    a.zasilanie((xr, A['9'][1] + 2.8), 'VDD3_3')
    a.kreska([(xr, A['9'][1]), (43.2, A['9'][1])], 'ACC_VDD')
    a.kropka((37.8, A['9'][1]), 'ACC_VDD'); a.kropka((40.5, A['9'][1]), 'ACC_VDD')
    c_pion(a, 'C7102', 37.8, A['9'][1], '100 nF\n(pin 9)', siec='ACC_VDD')
    c_pion(a, 'C7103', 40.5, A['9'][1], '100 nF\n(pin 10)', siec='ACC_VDD')
    c_pion(a, 'C7105', 43.2, A['9'][1], '10 µF\nnieobsadzony', siec='ACC_VDD')
    a.nc('U7102', '11', A['11'], 'NC'); a.nc('U7102', '5', A['5'], 'NC')
    for p in ('7', '6', '8'):
        a.pin('U7102', p, 'GND', A[p]); a.kreska([A[p], (xr, A[p][1])], 'GND')
    a.kreska([(xr, A['7'][1]), (xr, A['8'][1])], 'GND'); a.kropka((xr, A['6'][1]), 'GND')
    a.masa((xr, A['8'][1]))

    # ---------------- KP464 (SPI2) ----------------
    LK = [('4', 'SDO', 'L'), ('2', 'CLK', 'L'), ('3', 'SDI', 'L'), ('1', 'NCS', 'L'),
          ('5', 'VDD', 'R'), ('7', 'NC', 'R'), ('6', 'VPROG', 'R'), ('8', 'GND', 'R')]
    K = a.ic('U7103', 'KP464', (24, 4), (8, 10), LK, odstep={'L': 2.0, 'R': 2.0, 'T': 2, 'B': 2})
    for p, siec, cel in (('4', 'SPI2_MISO', '2.2 PB14 (53) · 5.5 · U7102'), ('2', 'SPI2_SCK', '2.2 PF10 (11) · 5.5 · U7102'),
                         ('3', 'SPI2_MOSI', '2.2 PB15 (54) · 5.5 · U7102'), ('1', 'KP464_CS', '2.2 PF2 (19)')):
        a.pin('U7103', p, siec, K[p]); a.kreska([K[p], (14.0, K[p][1])], siec)
        a.zewnetrzna((14.0, K[p][1]), siec, cel, 'left')
    a.pin('U7103', '5', 'VDD3_3', K['5'])
    a.kreska([K['5'], (xr, K['5'][1]), (xr, K['5'][1] + 1.6)], 'VDD3_3'); a.zasilanie((xr, K['5'][1] + 1.6), 'VDD3_3')
    a.kropka((xr, K['5'][1]), 'VDD3_3')
    a.kreska([(xr, K['5'][1]), (38.5, K['5'][1])], 'VDD3_3')
    c_pion(a, 'C7104', 38.5, K['5'][1], '100 nF\n(< 10 mm)')
    a.nc('U7103', '7', K['7'], 'NC')
    for p in ('6', '8'):
        a.pin('U7103', p, 'GND', K[p]); a.kreska([K[p], (xr, K[p][1])], 'GND')
    a.kreska([(xr, K['6'][1]), (xr, K['8'][1])], 'GND'); a.masa((xr, K['8'][1]))

    # ---------------- S25FL128L (SPI1) ----------------
    LF = [('8', 'VCC', 'L'), ('3', 'WP#', 'L'), ('7', 'IO3/RESET#', 'L'), ('4', 'VSS', 'L'),
          ('1', 'CS#', 'R'), ('2', 'SO', 'R'), ('6', 'SCK', 'R'), ('5', 'SI', 'R')]
    F = a.ic('U7101', 'S25FL128L', (53, 14), (9, 10), LF, odstep={'L': 2.0, 'R': 2.0, 'T': 2, 'B': 2})
    xl = F['8'][0] - 1.5
    for p in ('8', '3', '7'):
        a.pin('U7101', p, 'VDD3_3', F[p]); a.kreska([F[p], (xl, F[p][1])], 'VDD3_3')
    a.kreska([(xl, F['7'][1]), (xl, F['8'][1]), (xl, F['8'][1] + 1.6)], 'VDD3_3'); a.zasilanie((xl, F['8'][1] + 1.6), 'VDD3_3')
    a.kropka((xl, F['8'][1]), 'VDD3_3'); a.kropka((xl, F['3'][1]), 'VDD3_3')
    a.kreska([(xl, F['8'][1]), (47.0, F['8'][1])], 'VDD3_3')
    c_pion(a, 'C7101', 47.0, F['8'][1], '100 nF')
    a.pin('U7101', '4', 'GND', F['4']); a.kreska([F['4'], (xl, F['4'][1])], 'GND'); a.masa((xl, F['4'][1]))
    xc = F['1'][0] + 2.0
    for p, siec, cel in (('1', 'MEM_CS', '2.2 PD5 (87)'), ('2', 'MEM_MISO', '2.2 PA6 (28)'), ('6', 'MEM_SCK', '2.2 PA5 (27)'), ('5', 'MEM_MOSI', '2.2 PA7 (29)')):
        a.pin('U7101', p, siec, F[p]); a.kreska([F[p], (68.0, F[p][1])], siec)
        a.zewnetrzna((68.0, F[p][1]), siec, cel, 'right')
    a.kropka((xc, F['1'][1]), 'MEM_CS')
    a.dwojnik('R', 'R7101', (xc, F['1'][1]), (xc, F['1'][1] + 3.0), 'MEM_CS', 'VDD3_3', '10 kΩ', strona='right')
    a.zasilanie((xc, F['1'][1] + 3.0), 'VDD3_3')

    a.uwagi += [
        'Pamięć logów (decyzja Pawła 13.12.2026): Infineon S25FL128LAGMFM010 zamiast W25Q128JV — wersja motoryzacyjna W25Q (W25Q128JVSAQ, Grade 2) '
        'bez stanów u dystrybutorów, Grade 1 w SOIC-8 nie istnieje. Ta sama pojemność (128 Mbit = 16 MB), obudowa SOIC-8 208 mil i podstawowe komendy '
        '(03h/0Bh, 02h, 20h, D8h, 05h, 06h, 9Fh); firmware rozpoznaje układ po ID (01h 60h 18h). Tryb jednobitowy SPI1 — QUAD zostaje 0.',
        'WP# i IO3/RESET# wprost do VDD3_3: zapis rejestrów nie jest blokowany pinem (ochrona programowa w firmware), RESET# wyłączony fabrycznie (CR2NV[7] = 0). '
        'Wewnętrzne podciąganie tych pinów (~4,5 MΩ) zbyt słabe na zakłócenia — dlatego połączenie bezpośrednie. Przy QUAD = 0 układ nigdy ich nie wysterowuje.',
        'SPI2 wspólna: AIS2IH, KP464, TLE9104 [B/C] (5.5). Tryby różne — AIS2IH: tryb 3 do 10 MHz; KP464: SDI na zboczu opadającym, do 5 MHz; '
        'firmware ustawia tryb i zegar przed każdą transakcją. SDO/SA0 AIS2IH ma niewyłączalne podciąganie ~20 kΩ — przy CS wysokim działa jak słabe podciąganie MISO (bez skutków).',
        'Odsprzęganie: 4 × 100 nF na VDD3_3 → szyna 4,42 µF po zmianie C1215 na 1,5 µF (arkusz 1.2 rew. C), limit 5 µF. 10 µF z „typowej praktyki” ST przy AIS2IH '
        'jako pole nieobsadzone C7105 za R7102 (propozycja Pawła 13.12.2026, Z59): domyślnie R7102 = 0 Ω, C7105 pusty. Opcja A — C7105 przy 0 Ω: szyna 14,42 µF, '
        'tylko próba zachowania PMIC na stole. Opcja B — R7102 = 100 Ω + C7105: filtr RC (spadek ≤ 18 mV), szyna bez zmian.',
        'PCB: AIS2IH z dala od CDI, TLE9104 i PMIC (Z17: ≤ 100 °C w miejscu czujnika), z dala od krawędzi i otworów montażowych (naprężenia płytki); '
        'KP464 pod membraną odpowietrzającą, osłonięty od światła (> 1 lx zaburza pomiar — produkt.md 9); kondensatory przy pinach (C7104 < 10 mm).',
        f'Obliczenia: {SP} (pobory z VDD3_3, pojemność szyny, zegary SPI, czasy startu, poziomy logiczne).',
    ]
    U = a.uzasadnij
    U('U7101', '1', 'CS# ← PD5 (MEM_CS), podciąganie R7101 10 kΩ.'); U('U7101', '2', 'SO → PA6 (MEM_MISO).')
    U('U7101', '6', 'SCK ← PA5 (MEM_SCK), ≤ 50 MHz dla 03h.'); U('U7101', '5', 'SI ← PA7 (MEM_MOSI).')
    U('U7101', '8', 'VCC = VDD3_3, C7101 100 nF przy pinie.'); U('U7101', '4', 'VSS = GND.')
    U('U7101', '3', 'WP#/IO2 do VDD3_3 — bez blokady sprzętowej; QUAD = 0.'); U('U7101', '7', 'IO3/RESET# do VDD3_3 — RESET# wyłączony fabrycznie.')
    U('U7102', '12', 'INT1 → PE0 (ACC_INT), przeciwsobny, aktywny wysoki.'); U('U7102', '2', 'CS ← PD7 (ACC_CS), wewnętrzne podciąganie.')
    U('U7102', '3', 'SDO → SPI2_MISO (PB14).'); U('U7102', '1', 'SPC ← SPI2_SCK (PF10).'); U('U7102', '4', 'SDI ← SPI2_MOSI (PB15), SPI 4-przewodowe.')
    U('U7102', '9', 'VDD = ACC_VDD (za R7102), C7102 100 nF, pole C7105 10 µF.'); U('U7102', '10', 'Vdd_IO = ACC_VDD razem z VDD (Vdd_IO ≤ Vdd + 0,1 V), C7103 100 nF.')
    U('U7102', '11', 'INT2 — nieużywane.'); U('U7102', '5', 'NC — wolny (karta).'); U('U7102', '7', 'RES — do masy (karta).')
    U('U7102', '6', 'GND.'); U('U7102', '8', 'GND.')
    U('U7103', '1', 'NCS ← PF2 (KP464_CS), wewnętrzny prąd podciągający.'); U('U7103', '4', 'SDO → SPI2_MISO, wysoka impedancja przy NCS wysokim.')
    U('U7103', '2', 'CLK ← SPI2_SCK, ≤ 5 MHz.'); U('U7103', '3', 'SDI ← SPI2_MOSI.')
    U('U7103', '5', 'VDD = VDD3_3 (3,0–5,25 V), C7104 100 nF < 10 mm.'); U('U7103', '6', 'VPROG do masy — tylko programowanie EEPROM.')
    U('U7103', '7', 'NC — niepodłączony w układzie (karta).'); U('U7103', '8', 'GND.')
    a.uzasadnij_siec('VDD3_3', 'Szyna 3,3 V z PMIC (arkusz 1.2), wyłączona w uśpieniu — pamięć i czujniki bez zasilania.')
    a.uzasadnij_siec('ACC_VDD', 'Zasilanie AIS2IH za R7102 (0 Ω domyślnie, opcja filtra 100 Ω + C7105) — kontrola liczy ją do VDD3_3, C7105 jako opcję.')
    a.uzasadnij_siec('GND', 'Masa ECU.')
    return a
