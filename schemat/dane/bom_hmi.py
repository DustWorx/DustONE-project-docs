"""Numery katalogowe HMI (od 31.12.2026) — uzupełnienie bom.py; wartości wspólne z ECU biorą numer z bom.WG_WARTOSCI.

CZESCI: numer → (producent, opis, kwalifikacja). WG_OZNACZENIA: oznaczenie na arkuszach H1…H9 → numer.
STATUS: numer → (status, źródło, data) — tak jak w bom.py. ZAMIENNIKI jak w bom.py; POZA_PLYTKA: ekran, wtyk, przyciski.
Generator: scripts/bom.py → schemat/wynik/HMI-BOM.xlsx (do zakupu) i HMI-BOM.csv.
"""
import bom

OGOLNE = bom.OGOLNE

CZESCI = {
    'MCP16331T-E/CH': ('Microchip', 'przetwornica 50 V 0,5 A, SOT-23-6', 'AEC-Q100 G1'),
    'TLS810D1EJV50XUMA1': ('Infineon', 'stabilizator liniowy 5 V 100 mA, SO-8 z polem', 'AEC-Q100'),
    'BAT46WQ-7-F': ('Diodes Inc.', 'Schottky 100 V 150 mA, SOD-123', 'AEC-Q101'),
    'SRP4020TA-150M': ('Bourns', 'dławik 15 µH 1,5 A (nasycenie 1,9 A), 4,45 × 4,06 × 2,0 mm', 'AEC-Q200'),
    'ERA-3AEB163V': ('Panasonic', 'R 16 kΩ 0,1 % 0603 cienkowarstwowy', 'AEC-Q200'),
    'BT818Q-R': ('Bridgetek', 'układ graficzny EVE4, VQFN-64 9 × 9 mm', 'bez AEC-Q — odstępstwo 31.12.2026'),
    'S25FL256LAGMFM000': ('Infineon', 'pamięć NOR flash 256 Mbit, SO-16', 'AEC-Q100'),
    'ABM8AIG-12.000MHZ-12-2Z-T3': ('Abracon', 'kwarc 12 MHz 12 pF, 3,2 × 2,5 mm', 'AEC-Q200'),
    'FH28K-50S-0.5SH': ('Hirose', 'gniazdo taśmy 50 × 0,5 mm, styki od spodu, zatrzask', 'bez AEC-Q — złącze'),
    'EXB38V470JV': ('Panasonic', 'drabinka 4 × 47 Ω ±5 %, 1206 (4 × 0603)', 'AEC-Q200'),
    'TLD5097EPXUMA1': ('Infineon', 'sterownik przetwornicy LED, TSDSO-14 z polem', 'AEC-Q100'),
    'DMN10H220LQ-7': ('Diodes Inc.', 'MOSFET N 100 V 250 mΩ przy 4,5 V, SOT-23', 'AEC-Q101'),
    'SRF0703HA-100M': ('Bourns', 'dławik sprzężony 2 × 10 µH, 7,6 × 7,6 × 3,4 mm', 'AEC-Q200'),
    'ERJ-8BWFR082V': ('Panasonic', 'R 82 mΩ 1 % 1 W 1206, pomiar prądu', 'AEC-Q200'),
    'CRCW06037R50FKEA': ('Vishay', 'R 7,5 Ω 1 % 0,1 W 100 ppm/K 0603', 'AEC-Q200'),
    'ERJ-3EKF1432V': ('Panasonic', 'R 14,3 kΩ 1 % 0,1 W 0603', 'AEC-Q200'),
    'AC0603FR-076K2L': ('Yageo', 'R 6,2 kΩ 1 % 0,1 W 0603', 'AEC-Q200'),
    'AC0603FR-0710RL': ('Yageo', 'R 10 Ω 1 % 0,1 W 0603', 'AEC-Q200'),
    'C0603C224K4RACAUTO': ('KEMET', 'MLCC 220 nF 16 V X7R 0603', 'AEC-Q200'),
    'AC0603JRNPO9BN150': ('Yageo', 'MLCC 15 pF ±5 % 50 V C0G 0603', 'AEC-Q200'),
    'VEML6031X00': ('Vishay', 'czujnik światła otoczenia I2C, 2,67 × 2,45 mm', 'AEC-Q100'),
    'TLD11141EPXUMA1': ('Infineon', 'źródło prądowe LED 1-kan., TSDSO-14 z polem', 'AEC-Q100'),
    'ERJ-P06F2201V': ('Panasonic', 'R 2,2 kΩ 1 % 0,5 W 0805, na impulsy', 'AEC-Q200'),
    'ERJ-3EKF2742V': ('Panasonic', 'R 27,4 kΩ 1 % 0,1 W 0603', 'AEC-Q200'),
    'ERJ-3EKF22R0V': ('Panasonic', 'R 22 Ω 1 % 0,1 W 0603', 'AEC-Q200'),
    'LTST-C191KGKT': ('Lite-On', 'LED zielona 571 nm 0603 — albo dowolna zielona 0603 ok. 2 V', 'bez AEC-Q — dioda serwisowa'),
    'LTST-C191KFKT': ('Lite-On', 'LED pomarańczowa 0603 — albo dowolna pomarańczowa lub żółta 0603 ok. 2 V', 'bez AEC-Q — dioda serwisowa'),
    'SML-D15UWT86C': ('ROHM', 'LED czerwona 620 nm 0603 — albo dowolna czerwona 0603 ok. 2 V', 'AEC-Q102'),
    'M12A-08PMMP-SF8002': ('Amphenol LTW', 'złącze M12 kod A, 8 styków męskich, do lutowania w płytkę, nakrętka od zewnątrz', 'bez AEC-Q — złącze'),
    'TPA2005D1DGN': ('Texas Instruments', 'wzmacniacz głośniczka klasy D, HVSSOP-8 z polem', 'bez AEC-Q — odstępstwo 2.01.2027'),
    'SM02B-GHS-TB(LF)(SN)': ('JST', 'złącze GH 1,25 mm, 2 styki, boczne, z zatrzaskiem', 'bez AEC-Q — złącze'),
    'ERJ-3EKF3903V': ('Panasonic', 'R 390 kΩ 1 % 0,1 W 0603', 'AEC-Q200'),
    'AC0603FR-073R3L': ('Yageo', 'R 3,3 Ω 1 % 0,1 W 0603', 'AEC-Q200'),
}

WG_OZNACZENIA = {
    # H1 zasilanie
    'D101': 'PMEG100T20ELP-QX', 'D102': 'PMEG100T20ELP-QX', 'D103': 'BAT46WQ-7-F',
    'U101': 'MCP16331T-E/CH', 'U102': 'TLS810D1EJV50XUMA1', 'L101': 'SRP4020TA-150M',
    'R102': 'ERA-3VEB4702V', 'R103': 'ERA-3AEB163V',
    # H2 procesor
    'U201': 'STM32G474VET3', 'FB201': 'BLM18KG601SH1D', 'Y201': 'ABM8AIG-8.000MHZ-8-V1R-T', 'J201': 'FTSH-105-01-L-DV-007-K',
    # H3 układ graficzny
    'U301': 'BT818Q-R', 'U302': 'S25FL256LAGMFM000', 'Y301': 'ABM8AIG-12.000MHZ-12-2Z-T3', 'C311': 'AC0603JRNPO9BN150', 'C312': 'AC0603JRNPO9BN150',
    # H4 ekran
    'J401': 'FH28K-50S-0.5SH', **{f'RN40{i}': 'EXB38V470JV' for i in range(1, 8)},
    # H5 podświetlenie
    'U501': 'TLD5097EPXUMA1', 'Q501': 'DMN10H220LQ-7', 'L501': 'SRF0703HA-100M', 'D501': 'PMEG100T20ELP-QX', 'D502': 'BAT46WQ-7-F',
    'R501': 'ERJ-8BWFR082V', 'R502': 'CRCW06037R50FKEA', 'R503': 'CRCW06037R50FKEA', 'R504': 'ERJ-3EKF1432V', 'R506': 'AC0603FR-0710RL', 'R508': 'AC0603FR-076K2L',
    'C505': 'C0603C224K4RACAUTO',
    # H6 CAN
    'U601': 'TJA1043T/1J', 'D601': 'ESD2CANFD24DBZRQ1',
    # H7 przyciski, pomiary, czujnik światła
    'U701': 'VEML6031X00', 'U702': 'TLD11141EPXUMA1', 'Q701': 'BVSS138LT1G', 'Q702': 'BVSS138LT1G', 'RT701': 'NTCGS163JF103FT8',
    'R701': 'ERJ-P06F2201V', 'R703': 'ERA-3AEB203V', 'R705': 'ERA-3AEB203V', 'R711': 'ERJ-3EKF2742V', 'R714': 'ERJ-3EKF22R0V',
    # H8 złącze główne, obudowa, diody serwisowe (numery przykładowe — diody wybiera Paweł, decyzja 1.01.2027)
    'J801': 'M12A-08PMMP-SF8002', **{f'D80{i}': 'LTST-C191KGKT' for i in (1, 2, 3, 4)}, 'D805': 'LTST-C191KFKT', 'D806': 'SML-D15UWT86C',
    # H9 głośniczek
    'U901': 'TPA2005D1DGN', 'J901': 'SM02B-GHS-TB(LF)(SN)', 'FB901': 'BLM18KG601SH1D', 'FB902': 'BLM18KG601SH1D', 'R904': 'ERJ-3EKF3903V', 'R905': 'ERJ-3EKF3903V', 'R907': 'AC0603FR-073R3L', 'C906': 'GCM32ER71C226KE19L',
}

# Miedź na płytce, bez zakupu: pola testowe i otwór śruby łączący obudowę (arkusz H8)
BEZ_ZAKUPU = ('TP', 'H8')

STATUS = {
    'MCP16331T-E/CH': ('Active', 'TME 608, DigiKey 2012, Farnell 104 997 szt.', '2027-01-01'),
    'TLS810D1EJV50XUMA1': ('Active', 'Mouser 7000 szt. (sprawdził Paweł), DigiKey 3542, Farnell 1539 szt.; TME 0', '2027-01-01'),
    'BAT46WQ-7-F': ('Active', 'TME 2921 szt.; DigiKey 0, 40 tyg.', '2027-01-01'),
    'SRP4020TA-150M': ('Active', 'DigiKey ok. 2000 szt., Farnell ok. 2700 szt., RS; TME tylko w paczce 841 szt.', '2026-12-31'),
    'ERA-3AEB163V': ('Active', 'DigiKey 36 734 szt., RS; TME 7 szt., 5000 szt. 26.02.2027', '2027-01-01'),
    'BT818Q-R': ('Active', 'DigiKey 1657 szt.; TME: tylko szpula 2600 szt.', '2027-01-01'),
    'S25FL256LAGMFM000': ('Active', 'DigiKey 998, Mouser 931, Farnell 263 szt.; TME: tylko paczka 480 szt.', '2027-01-01'),
    'AC0603FR-0715KL': ('na stanie, cykl życia niesprawdzony', 'DigiKey, RS (stan z wyników wyszukiwania — sprawdzić przy zakupie)', '2027-01-01'),
    'PMEG100T20ELP-QX': ('Active', 'DigiKey 1270 szt.; TME nie prowadzi', '2027-01-01'),
    'NTCGS163JF103FT8': ('Active', 'DigiKey 4288 szt.; TME na zapytanie', '2027-01-01'),
    'TJA1043T/1J': ('Active', 'DigiKey na sztuki, kilka tys. szt. (z wyników wyszukiwania — sprawdzić przy zakupie); TME: 0 na półce, od 11.01.2027 tylko szpula 2500', '2027-01-01'),
    'ABM8AIG-12.000MHZ-12-2Z-T3': ('Active', 'DigiKey ok. 71 000 szt., Farnell ok. 5000 szt.; TME nie prowadzi', '2026-12-31'),
    'FH28K-50S-0.5SH': ('Active', 'TME 1989 szt. (symbol FH28K-50S-05SH), Mouser 2700 szt. (sprawdził Paweł), DigiKey 4345 szt.', '2027-01-01'),
    'EXB38V470JV': ('Active', 'TME 15 000 szt., DigiKey ok. 36 900 szt. (EXB-38V470JV)', '2027-01-01'),
    'TLD5097EPXUMA1': ('Active', 'Mouser 2700 szt. (sprawdził Paweł), DigiKey 4924, Farnell 2852 szt.; TME: tylko szpula 3000', '2027-01-01'),
    'DMN10H220LQ-7': ('Active', 'TME 5894 szt.; DigiKey 0, 40 tyg.', '2027-01-01'),
    'SRF0703HA-100M': ('Active', 'Mouser 1200 szt. (sprawdził Paweł), DigiKey 1336 szt.', '2026-12-31'),
    'ERJ-8BWFR082V': ('Active', 'TME 244 szt., DigiKey ok. 31 000 szt.', '2027-01-01'),
    'CRCW06037R50FKEA': ('Active', 'DigiKey 32 650 szt.; TME 0 na półce, 55 000 szt. w magazynie zewnętrznym od 13.01.2027', '2027-01-01'),
    'ERJ-3EKF1432V': ('Active', 'TME 177 szt., DigiKey 3935 szt.', '2027-01-01'),
    'AC0603FR-076K2L': ('na stanie, cykl życia niesprawdzony', 'TME 21 260 szt. (oznaczony: trudno dostępny)', '2027-01-01'),
    'AC0603FR-0710RL': ('na stanie, cykl życia niesprawdzony', 'TME 17 340 szt. (oznaczony: trudno dostępny)', '2027-01-01'),
    'C0603C224K4RACAUTO': ('na stanie, cykl życia niesprawdzony', 'TME 3970 szt. (oznaczony: trudno dostępny)', '2027-01-01'),
    'AC0603JRNPO9BN150': ('na stanie, cykl życia niesprawdzony', 'TME 3030 szt. (oznaczony: trudno dostępny)', '2026-12-31'),
    'VEML6031X00': ('Active', 'Mouser 6000 szt. (sprawdził Paweł), DigiKey 4170 szt.; TME nie prowadzi', '2027-01-01'),
    'TLD11141EPXUMA1': ('Active', 'DigiKey 5925 szt.; TME 0 na półce, tylko szpula 3000 szt.', '2027-01-01'),
    'ERJ-P06F2201V': ('Active', 'TME 5343 szt., DigiKey 18 506 szt.', '2027-01-01'),
    'ERJ-3EKF2742V': ('Active', 'TME 7070 szt., DigiKey 72 878 szt.', '2027-01-01'),
    'ERJ-3EKF22R0V': ('Active', 'TME 62 040 szt.; DigiKey 0', '2027-01-01'),
    'LTST-C191KGKT': ('na stanie, cykl życia niesprawdzony', 'TME 209 351 szt.', '2027-01-01'),
    'LTST-C191KFKT': ('na stanie, cykl życia niesprawdzony', 'TME 8345 szt.', '2027-01-01'),
    'SML-D15UWT86C': ('Active', 'TME 834 szt.', '2027-01-01'),
    'M12A-08PMMP-SF8002': ('Active', 'TME 20 szt. (DigiKey: Active)', '2026-12-31'),
    'TPA2005D1DGN': ('Active', 'TME 578 szt.; sklep TI: brak', '2027-01-02'),
    'SM02B-GHS-TB(LF)(SN)': ('Active', 'TME 6443 szt., DigiKey 21 718 szt.', '2027-01-02'),
    'ERJ-3EKF3903V': ('Active', 'DigiKey 32 888 szt., TME 1097 szt. i 95 000 szt. w magazynie zewnętrznym od 18.01.2027', '2027-01-02'),
    'AC0603FR-073R3L': ('na stanie, cykl życia niesprawdzony', 'TME 24 990 szt. (oznaczony: trudno dostępny); DigiKey 0', '2027-01-02'),
}


# --- zamienniki pozycji o słabej dostępności, jak w bom.py; części wspólne z ECU mają wpis w bom.ZAMIENNIKI ---
ZAMIENNIKI = {
    'BT818Q-R': ('DigiKey 1657 szt.; TME: tylko szpula 2600 szt. (1.01.2027)', [
        ('BT818Q-T', 'Bridgetek', '1:1', 'ten sam układ na tacce; TME 45 szt., tylko do wyczerpania (1.01.2027)')]),
    'TPA2005D1DGN': ('TME 578 szt.; w sklepie TI brak (2.01.2027)', [
        ('TPA2005D1TDGNRQ1', 'Texas Instruments', '1:1', 'AEC-Q100 grade 2, −40…+105 °C; DigiKey 268 szt., TME 0 (2.01.2027)'),
        ('TPA2005D1DGNRQ1', 'Texas Instruments', '1:1', 'AEC-Q100 grade 3, −40…+85 °C; DigiKey 2054 szt., TME 0 (2.01.2027)')]),
}

# --- poza płytką: (grupa, numer, producent, opis, ilość, uwaga) ---
POZA_PLYTKA = [
    ('Ekran', 'SM-RVT35HITNWC00-B', 'Riverdi', 'goły panel 3,5 cala 480 × 320, szkło klejone, taśma 50 żył', 1,
     'TME 10 szt., Mouser 17 szt. (odczyt 31.12.2026); w karcie producenta numer bez „SM-”. Nie mylić z RVT35HHB… (moduł 320 × 240) ani RVT35HITNWN00 (bez klejonego szkła)'),
    ('Wtyk główny (J801)', 'M12A-08BFFM-SL8D01', 'Amphenol LTW', 'wtyk M12 kod A, 8 styków żeńskich, z przewodem 1 m', 1, 'TME 16 szt. (symbol 12-08AFFM-SL7A01), 50 szt. 5.03.2027 (odczyt 31.12.2026)'),
    ('Przyciski P1–P4', '', '', 'R 2,26 kΩ, 1,50 kΩ, 499 Ω i 118 Ω, 1 %, 100 ppm/K, ≥ 0,25 W — po jednym', 4, 'przy przyciskach na kierownicy, zalane; numery dowolne (produkt.md 8.3)'),
    ('Głośniczek (J901)', 'GHR-02V-S', 'JST', 'obudowa wtyku GH, 2 styki', 1, 'TME 132 937 szt. (2.01.2027)'),
    ('Głośniczek (J901)', 'SSHL-002T-P0.2', 'JST', 'styk do wtyku GH, przewód AWG 26–30', 2, 'TME 88 638 szt. (2.01.2027); można też kupić gotowy przewód z wtykiem GH 2-stykowym'),
    ('Głośniczek (J901)', '', '', 'głośniczek 8 Ω, ≥ 1 W, np. Visaton K 28 WP 8 Ω (Ø 28 × 5,4 mm, −40…+70 °C)', 1, 'TME VS-K28WP-8: 10 szt. (2.01.2027). Nie 4 Ω. Otwór w obudowie wymaga membrany — produkt.md 8.5'),
    ('Złącze przycisków', 'DTM04-3P', 'TE Deutsch', 'złącze 3-stykowe w odgałęzieniu wiązki, z drugą połową i stykami', 1, 'produkt.md 8.1 H.9; pełne numery kompletu dobierze się przy wiązce'),
]


def numer(ref, e):
    return WG_OZNACZENIA.get(ref) or bom.WG_WARTOSCI.get((e['wartosc'], e['obudowa']))


def numer_na_arkusz(ref, e):
    """Tekst kolumny „Numer katalogowy”, gdy arkusz podaje tylko wartość; None — zostaje tekst z arkusza."""
    if not OGOLNE.search(e['numer']):
        return None
    n = numer(ref, e)
    return f'{n} (BOM)' if n else None


def braki(arkusze):
    """Każdy element ma numer, numer ma opis, arkusz nie podaje innego numeru niż ten plik, żaden wpis nie jest zbędny."""
    bledy, refy = [], {}
    for a in arkusze:
        refy.update(a.elementy)
    for ref, e in sorted(refy.items()):
        n = numer(ref, e)
        if ref.startswith(BEZ_ZAKUPU):
            if n or 'bez zakupu' not in e['numer']:
                bledy.append(f'bom_hmi: {ref} — pole na płytce, a ma numer albo brak dopisku „bez zakupu”')
            continue
        if n is None:
            bledy.append(f'bom_hmi: {ref} — brak numeru dla „{e["wartosc"]}”, {e["obudowa"]}')
        elif n not in CZESCI and n not in bom.CZESCI:
            bledy.append(f'bom_hmi: {ref} — numer {n} bez opisu w CZESCI')
        elif not OGOLNE.search(e['numer']) and n not in e['numer']:
            bledy.append(f'bom_hmi: {ref} — na arkuszu „{e["numer"][:50]}”, w bom_hmi {n}')
    bledy += [f'bom_hmi: WG_OZNACZENIA {r} — nie ma na arkuszach' for r in WG_OZNACZENIA if r not in refy]
    uzyte = {numer(r, e) for r, e in refy.items()}
    return bledy + [f'bom_hmi: CZESCI {n} — nieużywany' for n in CZESCI if n not in uzyte]
