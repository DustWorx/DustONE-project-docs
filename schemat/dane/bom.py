"""Dane listy materiałowej ECU (BOM) — numery producentów i obsadzenie wariantowe.

Źródło prawdy dla numerów katalogowych elementów, których arkusz podaje tylko wartość
(„do doboru (O-063)”, „jw.”, „cienkowarstwowy”). Elementy z numerem na arkuszu mają tu
ten sam numer — scripts/bom.py sprawdza zgodność (pole NA_ARKUSZU).

Generator: scripts/bom.py → schemat/wynik/ECU-BOM.xlsx (do zakupu, z zamiennikami) i ECU-BOM.csv (A/B/C, pełna).
Obsadzenie wariantowe: produkt.md 3.3 (A — gaźnik, AC-CDI; B — TPI; C — TBI).

Dobór biernych (Claude, 21.12.2026; bierne nie wymagają zatwierdzenia, poza wartościami
ustalającymi progi — te są na arkuszach i nie zmieniają się tutaj):
- rezystory grubowarstwowe 1 %: Yageo AC (AEC-Q200): 0603 0,1 W 75 V, 0805 0,125 W 150 V, 1206 0,25 W 200 V;
- impulsowe / przeciwudarowe: Panasonic ERJ-P08 (1206, 0,66 W), Vishay CRCW-HP (2010, 1 W);
- cienkowarstwowe 0,1 %: Panasonic ERA-3AEB (0603, ±25 ppm/K), Vishay TNPW1206 (200 V), Vishay TNPW0603 (E192);
  seria ERA-V (ERA-3V, ERA-6V) ma kod wartości zawsze czterocyfrowy (ERA-3VEB1002V = 10 kΩ) — sprawdzone 21.12.2026 u DigiKey/RS;
- MLCC: Yageo AC / Samsung …VPJ / KEMET …AUTO / Murata GCM / TDK CGA (wszystkie AEC-Q200); od 22.12.2026 najtańsze z równoważnych (koszt).
Etap BOM zamknięty 23.12.2026 (decyzja Pawła): zakup i dostawców prowadzi Paweł; zamienniki dla pozycji o słabej
dostępności w ZAMIENNIKI poniżej, następne dobierane na jego pytanie.
"""

import re

# Pole numeru na arkuszu bez numeru producenta — numer bierze się z tego pliku.
OGOLNE = re.compile(r'do doboru|^jw\.|^jak |cienkowarstwowy|nie obsadzać|^—$|^np\. ')

# --- części: numer → (producent, opis, kwalifikacja) -------------------------------------------
CZESCI = {
    # półprzewodniki i układy scalone
    'TPS65381AQDAPRQ1': ('Texas Instruments', 'PMIC, watchdog, nadzór szyn', 'AEC-Q100 G1'),
    'STM32G483VET6': ('STMicroelectronics', 'MCU Cortex-M4 170 MHz, LQFP-100, −40…+85 °C (złącze do +105 °C), bez HRTIM', 'bez AEC-Q'),
    'STM32G474VET3': ('STMicroelectronics', 'MCU Cortex-M4 170 MHz, LQFP-100, −40…+125 °C', 'bez AEC-Q'),
    'TLV1822QDRQ1': ('Texas Instruments', 'komparator ×2, push-pull, SOIC-8', 'AEC-Q100 G1'),
    'LM2903BQDRQ1': ('Texas Instruments', 'komparator ×2, otwarty kolektor, SOIC-8', 'AEC-Q100 G1'),
    'CAHCT1G08QDBVRQ1': ('Texas Instruments', 'bramka AND SN74AHCT1G08-Q1, wejścia TTL, SOT-23-5', 'AEC-Q100'),
    'MAX9926UAEE/V+': ('Analog Devices', 'interfejs czujnika VR ×2, QSOP-16', 'AEC-Q100'),
    'BTS70082EPAXUMA1': ('Infineon', 'PROFET+2 2×8 mΩ, TSDSO-14', 'AEC-Q100'),
    '74HCT11PW-Q100J': ('Nexperia', 'AND ×3, TSSOP-14', 'AEC-Q100'),
    'PUMD3,115': ('Nexperia', 'NPN/PNP z rezystorami, SOT363', 'AEC-Q101'),
    'TLE9104SHXUMA1': ('Infineon', 'driver low-side ×4, PG-DSO-20', 'AEC-Q100'),
    'TJA1043T/1J': ('NXP', 'transceiver CAN FD z wybudzaniem, SO14', 'AEC-Q100'),
    'USBLC6-2SC6Y': ('STMicroelectronics', 'ochrona ESD USB, SOT23-6L', 'AEC-Q101'),
    'ISOUSB211DPRQ1': ('Texas Instruments', 'izolator USB 2.0, SSOP-28', 'AEC-Q100'),
    'S25FL128LAGMFM010': ('Infineon', 'Flash SPI 128 Mbit, SOIC-8 208 mil', 'AEC-Q100 G1'),
    'AIS2IHTR': ('STMicroelectronics', 'akcelerometr 3-osiowy, LGA-12', 'AEC-Q100'),
    'KP464XTMA2': ('Infineon', 'czujnik ciśnienia bezwzględnego 40–115 kPa, SPI, PG-DFN-8', 'AEC-Q103-002'),
    'TN3050H-12GY-TR': ('STMicroelectronics', 'tyrystor 1200 V 30 A, D²PAK', 'AEC-Q101'),
    'IPBE65R145CFD7AATMA1': ('Infineon', 'MOSFET 650 V CoolMOS CFD7A, D²PAK-7', 'AEC-Q101'),
    'STGB25N40LZAG': ('STMicroelectronics', 'IGBT zapłonowy 400 V, D²PAK', 'AEC-Q101'),
    'IAUC120N06S5L015ATMA1': ('Infineon', 'MOSFET 60 V 1,5 mΩ, TDSON-8', 'AEC-Q101'),
    'BUK9Y15-100E,115': ('Nexperia', 'MOSFET 100 V, LFPAK56', 'AEC-Q101'),
    'SQS415ENW-T1_GE3': ('Vishay', 'MOSFET P 40 V 16 mΩ, PowerPAK 1212-8W', 'AEC-Q101'),
    'BC847B-QR': ('Nexperia', 'NPN 45 V 100 mA, SOT23', 'AEC-Q101'),
    'BSS84AK,215': ('Nexperia', 'MOSFET P 50 V, SOT23', 'AEC-Q101'),
    'MMBTA92Q-7-F': ('Diodes Inc.', 'PNP 300 V, SOT23', 'AEC-Q101'),
    'SMCJ22CAQ-13-F': ('Diodes Inc.', 'TVS dwukierunkowa 22 V 1500 W, SMC', 'AEC-Q101'),
    'SMCJ24AQ-13-F': ('Diodes Inc.', 'TVS 24 V 1500 W, SMC', 'AEC-Q101'),
    'PMEG100T20ELP-QX': ('Nexperia', 'Schottky 100 V 2 A, CFP5', 'AEC-Q101'),
    'PMEG100T30ELP-QX': ('Nexperia', 'Schottky 100 V 3 A, CFP5', 'AEC-Q101'),
    'PNE20030EP-QX': ('Nexperia', 'dioda 200 V 3 A, CFP5', 'AEC-Q101'),
    # Zamienniki Nexperii -Q z długim terminem (decyzja Pawła 22.12.2026)
    'SBAS116LT1G': ('onsemi', 'dioda małego upływu 75 V, SOT23', 'AEC-Q101'),
    'BVSS138LT1G': ('onsemi', 'MOSFET N 50 V, SOT23', 'AEC-Q101'),
    'BC807-40Q-7-F': ('Diodes Inc.', 'PNP 45 V 500 mA, SOT23', 'AEC-Q101'),
    'SZBZX84C15LT1G': ('onsemi', 'Zener 15 V, SOT23', 'AEC-Q101'),
    'SN74ACT10QPWRG4Q1': ('Texas Instruments', 'NAND ×3, wejścia TTL, TSSOP-14', 'AEC-Q100'),
    'BLM18KG601SH1D': ('Murata', 'koralik 600 Ω / 100 MHz 1 A, 0603', 'AEC-Q200'),
    'ERJ-3EKF1004V': ('Panasonic', 'R 1,0 MΩ 1 % 0,1 W 0603', 'AEC-Q200'),
    'ERJ-3EKF3300V': ('Panasonic', 'R 330 Ω 1 % 0,1 W 0603', 'AEC-Q200'),
    'ERJ-3EKF4703V': ('Panasonic', 'R 470 kΩ 1 % 0,1 W 0603', 'AEC-Q200'),
    'ERJ-6ENF4700V': ('Panasonic', 'R 470 Ω 1 % 0,125 W 0805', 'AEC-Q200'),
    'BAS16-QR': ('Nexperia', 'dioda 100 V 215 mA, SOT23', 'AEC-Q101'),
    'BAT54-QR': ('Nexperia', 'Schottky 30 V, SOT23', 'AEC-Q101'),
    'BZX84-C20-QR': ('Nexperia', 'Zener 20 V, SOT23', 'AEC-Q101'),
    'BZX84-C22-QR': ('Nexperia', 'Zener 22 V, SOT23', 'AEC-Q101'),
    'PESD1IVN24-AX': ('Nexperia', 'ESD 24 V, SOD323', 'AEC-Q101'),
    'ESD2CANFD24DBZRQ1': ('Texas Instruments', 'ESD CAN 2-kan. ±24 V 2,5 pF, SOT-23', 'AEC-Q101'),
    'BYG23MHM3_A/H': ('Vishay', 'dioda 1000 V 1,5 A, SMA', 'AEC-Q101'),
    'S3MHE3_A/I': ('Vishay', 'dioda 1000 V 3 A, SMC', 'AEC-Q101'),
    'HS3MH': ('Taiwan Semiconductor', 'dioda szybka 1000 V 3 A, trr 75 ns, SMC', 'AEC-Q101'),
    'SMBJ130A-Q': ('Bourns', 'TVS VRWM 130 V (VBR 144–159 V) 600 W, SMB', 'AEC-Q101'),
    'SML-D15MWT86C': ('ROHM', 'LED żółtozielona 571 nm, 0603', 'AEC-Q102'),
    'SML-D15YWT86C': ('ROHM', 'LED żółta 590 nm, 0603', 'AEC-Q102'),
    'SML-D15DWT86C': ('ROHM', 'LED pomarańczowa 605 nm, 0603', 'AEC-Q102'),
    'SML-D15VWT86C': ('ROHM', 'LED czerwona 630 nm, 0603', 'AEC-Q102'),
    'SMLD12BN1WT86C': ('ROHM', 'LED niebieska 470 nm, 0603', 'AEC-Q102'),
    # złącza, elementy indukcyjne, kwarce, bezpieczniki, ogniwo
    '1-776163-1': ('TE Connectivity', 'AMPSEAL 35 styków, kątowe, złocone, klucz 1', '—'),
    '19427-0032': ('Molex', 'MX150L 2×2, kątowe, cyna', '—'),
    'FTSH-105-01-L-DV-007-K': ('Samtec', 'Cortex Debug 10 pin 1,27 mm, SMD, bez pinu 7 (klucz)', '—'),
    'USB4720-03-A': ('GCT', 'gniazdo USB-C 2.0 16 styków, IP67, mid-mount', '—'),
    'SMTU2032-C': ('Renata', 'gniazdo CR2032 SMD', '—'),
    'CR2032A': ('Panasonic', 'ogniwo CR2032 −40…+125 °C, bez blaszek, do gniazda BT1301', '—'),
    'SPM7054VC-330M-D': ('TDK', 'dławik 33 µH ±20 %, ≤ 116 mΩ, 7,5 × 7,0 × 5,4 mm', 'AEC-Q200'),
    'MF-SM050-2': ('Bourns', 'PTC 0,5 A 60 V, SMD', 'AEC-Q200'),
    'MF-SM075-2': ('Bourns', 'PTC 0,75 A 30 V, SMD', 'AEC-Q200'),
    'ABM8AIG-8.000MHZ-8-V1R-T': ('Abracon', 'kwarc 8 MHz CL 8 pF, 3,2×2,5', 'AEC-Q200'),
    'CM7V-T1A-32.768kHz-7pF-20PPM-TB-QA': ('Micro Crystal', 'kwarc 32,768 kHz CL 7 pF', 'AEC-Q200'),
    'NTCGS163JF103FT8': ('TDK', 'NTC 10 kΩ ±1 %, 0603', 'AEC-Q200'),
    # kondensatory
    'F862DU125K310ZLH0J': ('KEMET', 'PP 1,2 µF ±10 % 630 V DC (X2 310 V AC), raster 22,5 mm, 26×13×22 mm', 'AEC-Q200'),
    'C1206X102JDGACAUTO': ('KEMET', 'MLCC 1 nF 1 kV C0G 1206, miękkie wyprowadzenia', 'AEC-Q200'),
    'GCM21BR71C155KA37L': ('Murata', 'MLCC 1,5 µF 16 V X7R 0805', 'AEC-Q200'),
    # MLCC tańsze (22.12.2026, Paweł: koszt MLCC za duży) — Yageo AC / Samsung …VPJ / KEMET …AUTO, wszystkie AEC-Q200
    'GCJ32EC71H106KA01L': ('Murata', 'MLCC 10 µF 50 V X7S 1210, miękkie wyprowadzenia', 'AEC-Q200'),
    'AC0603KRX7R9BB104': ('Yageo', 'MLCC 100 nF 50 V X7R 0603', 'AEC-Q200'),
    'AC0603KRX7R9BB103': ('Yageo', 'MLCC 10 nF 50 V X7R 0603', 'AEC-Q200'),
    'AC0603KRX7R9BB333': ('Yageo', 'MLCC 33 nF 50 V X7R 0603', 'AEC-Q200'),
    'AC0603KRX7R9BB472': ('Yageo', 'MLCC 4,7 nF 50 V X7R 0603', 'AEC-Q200'),
    'GCM188R71E474KA64D': ('Murata', 'MLCC 470 nF 25 V X7R 0603', 'AEC-Q200'),
    'GCM188R71C105KA64D': ('Murata', 'MLCC 1 µF 16 V X7R 0603', 'AEC-Q200'),
    'AC0603JRNPO9BN101': ('Yageo', 'MLCC 100 pF 50 V C0G 0603', 'AEC-Q200'),
    'AC0603JRNPO9BN471': ('Yageo', 'MLCC 470 pF 50 V C0G 0603', 'AEC-Q200'),
    'AC0603JRNPO9BN100': ('Yageo', 'MLCC 10 pF ±5 % (±0,5 pF) 50 V C0G 0603', 'AEC-Q200'),
    'GCM1885C2A680JA16D': ('Murata', 'MLCC 68 pF ±5 % 100 V C0G 0603', 'AEC-Q200'),
    'GCM1885C2A8R2DA16D': ('Murata', 'MLCC 8,2 pF ±0,5 pF 100 V C0G 0603', 'AEC-Q200'),
    'GCM21BR71H105KA03L': ('Murata', 'MLCC 1 µF 50 V X7R 0805', 'AEC-Q200'),
    'GCM21BR71E225KA73L': ('Murata', 'MLCC 2,2 µF 25 V X7R 0805', 'AEC-Q200'),
    'GCM31CR71H225KA55K': ('Murata', 'MLCC 2,2 µF 50 V X7R 1206', 'AEC-Q200'),
    'GCM32ER71H475KA55K': ('Murata', 'MLCC 4,7 µF 50 V X7R 1210', 'AEC-Q200'),
    'C1206C105K5RACAUTO': ('KEMET', 'MLCC 1 µF 50 V X7R 1206', 'AEC-Q200'),
    'GCM32ER71C226KE19L': ('Murata', 'MLCC 22 µF 16 V X7R 1210', 'AEC-Q200'),
    'CGA6M1C0G3A472J200AE': ('TDK', 'MLCC 4,7 nF ±5 % 1 kV C0G 1210, miękkie wyprowadzenia', 'AEC-Q200'),
    'CGA5F4C0G2J472J085AA': ('TDK', 'MLCC 4,7 nF 630 V C0G 1206', 'AEC-Q200'),
    'GCM188R71H473KA55D': ('Murata', 'MLCC 47 nF 50 V X7R 0603', 'AEC-Q200'),
    'GCM188R72A223KA37D': ('Murata', 'MLCC 22 nF 100 V X7R 0603', 'AEC-Q200'),
    'GCM188R71H102KA37D': ('Murata', 'MLCC 1 nF 50 V X7R 0603', 'AEC-Q200'),
    'GCM31C5C1H104JA16L': ('Murata', 'MLCC 100 nF 50 V C0G 1206', 'AEC-Q200'),
    'GCM1885C1H102JA16D': ('Murata', 'MLCC 1 nF 50 V C0G 0603', 'AEC-Q200'),
    'GCM21BR71A106KE22L': ('Murata', 'MLCC 10 µF 10 V X7R 0805 (BIAS MAX9926; opcja Z59)', 'AEC-Q200'),
    # rezystory specjalne
    'HV73V2BTTD3303F': ('KOA Speer', 'R 330 kΩ 1 % 0,33 W 800 V 1206', 'AEC-Q200'),
    'HV73V2BTTD3903F': ('KOA Speer', 'R 390 kΩ 1 % 0,33 W 800 V 1206', 'AEC-Q200'),
    'HV73V2BTTD1004D': ('KOA Speer', 'R 1,00 MΩ 0,5 % 0,33 W 800 V 1206', 'AEC-Q200'),
    'WSR3R0680FEA': ('Vishay', 'bocznik 68 mΩ 1 % 3 W 4527', 'AEC-Q200'),
    'CRCW201047R0FKEFHP': ('Vishay', 'R 47 Ω 1 % 1 W impulsowy 2010 (CRCW-HP)', 'AEC-Q200'),
    'ERJ-6BSFR15V': ('Panasonic', 'R 0,15 Ω 1 % 1/3 W 0805 (niskoomowy)', 'AEC-Q200'),
    'ERJ-PA3F3301V': ('Panasonic', 'R 3,3 kΩ 1 % 0,25 W 0603 (przeciwudarowy)', 'AEC-Q200'),
    'TNPW120610K0BEEA': ('Vishay', 'R 10 kΩ 0,1 % 25 ppm/K 1206, 200 V (cienkowarstwowy)', 'AEC-Q200'),
    # 31,2 kΩ to wartość E192 — Panasonic ERA-3A ma tylko E24/E96 (ERA-3AEB3122V nie występuje u dystrybutorów, 21.12.2026)
    'TNPW060331K2BEEA': ('Vishay', 'R 31,2 kΩ 0,1 % 25 ppm/K 0603 (cienkowarstwowy, odporny na siarkę)', 'AEC-Q200'),
}


def _yageo(rozmiar, kod):
    return f'AC{rozmiar}FR-07{kod}L'


def _p08(kod):
    return f'ERJ-P08F{kod}V'


# Rezystory 1 % (grubowarstwowe) — kod Yageo wartości; ERJ-P08 dla 0,66 W i impulsów.
for rozmiar, kod, opis in [
    ('0603', '1K', '1,0 kΩ'), ('0603', '1K5', '1,5 kΩ'), ('0603', '2K2', '2,2 kΩ'), ('0603', '3K3', '3,3 kΩ'),
    ('0603', '4K7', '4,7 kΩ'), ('0603', '5K1', '5,1 kΩ'), ('0603', '10K', '10 kΩ'), ('0603', '12K', '12 kΩ'),
    ('0603', '15K', '15 kΩ'), ('0603', '20K', '20 kΩ'), ('0603', '47K', '47 kΩ'),
    ('0603', '100K', '100 kΩ'), ('0603', '220K', '220 kΩ'), ('0603', '1M2', '1,2 MΩ'),
    ('0603', '2M7', '2,7 MΩ'), ('0603', '4M7', '4,7 MΩ'), ('0603', '47R', '47 Ω'),
    ('0603', '180R', '180 Ω'), ('0603', '220R', '220 Ω'), ('0603', '390R', '390 Ω'),
    ('0603', '3K32', '3,32 kΩ'), ('0603', '30K1', '30,1 kΩ'),
    ('0805', '100R', '100 Ω'), ('0805', '220R', '220 Ω'), ('0805', '1K', '1,0 kΩ'),
    ('0805', '22K', '22 kΩ'),
    ('1206', '150R', '150 Ω'), ('1206', '470R', '470 Ω'), ('1206', '60R4', '60,4 Ω'), ('1206', '1K02', '1,02 kΩ'),
]:
    moc = {'0603': '0,1 W 75 V', '0805': '0,125 W 150 V', '1206': '0,25 W 200 V'}[rozmiar]
    CZESCI[_yageo(rozmiar, kod)] = ('Yageo', f'R {opis} 1 % {moc} {rozmiar}', 'AEC-Q200')
CZESCI['ERJ-3GEY0R00V'] = ('Panasonic', 'R 0 Ω 0603 (zworka 1 A)', 'AEC-Q200')   # Yageo AC0603JR-070RL: Mouser brak, 16 tyg. (22.12.2026)
CZESCI['ERJ-3EKF2202V'] = ('Panasonic', 'R 22 kΩ 1 % 0,1 W 0603', 'AEC-Q200')   # Yageo AC0603FR-0722KL: Mouser brak, 16 tyg.
CZESCI['ERJ-6ENF2201V'] = ('Panasonic', 'R 2,2 kΩ 1 % 0,125 W 0805', 'AEC-Q200')   # Yageo AC0805FR-072K2L: Mouser brak, 16 tyg.
for kod, opis in [('1001', '1,00 kΩ'), ('2201', '2,2 kΩ'), ('2202', '22 kΩ'), ('22R0', '22 Ω'), ('7501', '7,5 kΩ')]:
    CZESCI[_p08(kod)] = ('Panasonic', f'R {opis} 1 % 0,66 W 1206 (przeciwudarowy)', 'AEC-Q200')
CZESCI['ERJ-P08J1R0V'] = ('Panasonic', 'R 1,0 Ω 5 % 0,66 W 1206 (przeciwudarowy)', 'AEC-Q200')
CZESCI['ERJ-P08J8R2V'] = ('Panasonic', 'R 8,2 Ω 5 % 0,66 W 1206 (przeciwudarowy)', 'AEC-Q200')
for numer, opis in [('ERA-3AEB104V', '100 kΩ'), ('ERA-3AEB9312V', '93,1 kΩ'), ('ERA-3AEB752V', '7,50 kΩ'),
                    ('ERA-3AEB6982V', '69,8 kΩ'), ('ERA-3AEB1053V', '105 kΩ'), ('ERA-3AEB203V', '20,0 kΩ'),
                    ('ERA-3AEB103V', '10,0 kΩ'), ('ERA-3AEB1742V', '17,4 kΩ'), ('ERA-3AEB102V', '1,00 kΩ'),
                    ('ERA-3AEB1153V', '115 kΩ'), ('ERA-3AEB472V', '4,7 kΩ'), ('ERA-3AEB154V', '150 kΩ'),
                    ('ERA-3VEB4702V', '47,0 kΩ'), ('ERA-3VEB1002V', '10,0 kΩ'),
                    ('ERA-3VEB5601V', '5,6 kΩ'), ('ERA-6VEB2201V', '2,20 kΩ')]:
    CZESCI[numer] = ('Panasonic', f'R {opis} 0,1 % ' + ('0805' if numer.startswith('ERA-6') else '0603') + ' cienkowarstwowy', 'AEC-Q200')

# --- przypisanie po (wartość, obudowa) z arkusza — elementy bez numeru na arkuszu --------------
WG_WARTOSCI = {
    ('1 µF 50 V X7R', '1206'): 'C1206C105K5RACAUTO',
    ('10 µF 50 V X7S', '1210'): 'GCJ32EC71H106KA01L',
    ('100 nF 50 V X7R', '0603'): 'AC0603KRX7R9BB104',   # Murata GCM188R71H104KA57D: Mouser tylko szpula 40 000
    ('10 nF 50 V X7R', '0603'): 'AC0603KRX7R9BB103',
    ('10 nF 16 V X7R', '0603'): 'AC0603KRX7R9BB103',       # 50 V zamiast 16 V — ta sama pozycja
    ('0,15 Ω 1 %', '0805'): 'ERJ-6BSFR15V',
    ('4,7 µF 50 V X7R', '1210'): 'GCM32ER71H475KA55K',
    ('2,2 µF 16 V X7R', '0805'): 'GCM21BR71E225KA73L',   # 25 V; TME 0,57 zł wobec 2,47 zł Yageo w Mouser (23.12.2026)
    ('1,5 µF 16 V X7R', '0805 albo 1206'): 'GCM21BR71C155KA37L',
    ('100 nF 16 V X7R', '0603'): 'AC0603KRX7R9BB104',      # 50 V zamiast 16 V (16 V — NRND; DigiKey: „Upgrade”)
    ('22 kΩ 1 %', '0603'): 'ERJ-3EKF2202V',
    ('1,0 kΩ 1 % 0,1 W', '0603'): _yageo('0603', '1K'),
    ('1 µF 16 V X7R', '0603'): 'GCM188R71C105KA64D',
    ('470 nF 16 V X7R', '0603'): 'GCM188R71E474KA64D',
    ('10 pF 50 V C0G', '0603'): 'AC0603JRNPO9BN100',   # ±5 % = ±0,5 pF jak dotąd
    ('8,2 pF 50 V C0G', '0603'): 'GCM1885C2A8R2DA16D',   # wersja 100 V: GCM1885C1H8R2DA16D (50 V) ma w DigiKey status NRND (1.01.2027)
    ('10 kΩ 1 % 0,1 W', '0603'): _yageo('0603', '10K'),
    ('150 Ω 1 % 0,25 W', '1206'): _yageo('1206', '150R'),
    ('47 Ω 0,5 W, impulsowy', '2010'): 'CRCW201047R0FKEFHP',
    ('22 Ω 1 % 0,25 W', '1206'): _p08('22R0'),               # prąd bramki z łańcucha TVS — impuls
    ('100 kΩ 1 %', '0603'): _yageo('0603', '100K'),
    ('4,7 nF 25 V X7R', '0603'): 'AC0603KRX7R9BB472',
    ('3,3 kΩ 1 % 0,25 W', '0603'): 'ERJ-PA3F3301V',
    ('10 kΩ 1 %', '0603'): _yageo('0603', '10K'),
    ('10 kΩ', '0603'): _yageo('0603', '10K'),
    ('10,0 kΩ 1 %', '0603'): _yageo('0603', '10K'),
    ('47 kΩ 1 %', '0603'): _yageo('0603', '47K'),
    ('100 kΩ 0,1 %', '0603'): 'ERA-3AEB104V',
    ('93,1 kΩ 0,1 %', '0603'): 'ERA-3AEB9312V',
    ('7,50 kΩ 0,1 %', '0603'): 'ERA-3AEB752V',
    ('69,8 kΩ 0,1 %', '0603'): 'ERA-3AEB6982V',
    ('31,2 kΩ 0,1 %', '0603'): 'TNPW060331K2BEEA',
    ('1,2 MΩ 1 %', '0603'): _yageo('0603', '1M2'),
    ('2,7 MΩ 1 %', '0603'): _yageo('0603', '2M7'),
    ('2,2 kΩ 1 %', '0603'): _yageo('0603', '2K2'),
    ('4,7 kΩ 1 %', '0603'): _yageo('0603', '4K7'),
    ('390 Ω 1 %', '0603'): _yageo('0603', '390R'),
    ('470 Ω 1 % 0,125 W', '0805'): 'ERJ-6ENF4700V',   # Yageo AC0805FR-07470RL: Mouser 16 tyg., TME brak (22.12.2026)
    ('1 µF 16 V X7R', '0805'): 'GCM21BR71H105KA03L',
    ('8,2 Ω 5 % 0,25 W', '1206'): 'ERJ-P08J8R2V',             # impuls bramki tyrystora 0,5 A; ERJ-P08 1 % dopiero od 10 Ω
    ('100 Ω 1 % 0,125 W', '0805'): _yageo('0805', '100R'),
    ('22 µF 16 V X7R', '1210'): 'GCM32ER71C226KE19L',     # 22 µF X7R zamiast 47 µF X7S (22.12.2026): wystarcza ≥ 6,5 µF efektywnie (bramka_tyrystora.py)
    ('1,0 kΩ 1 %', '0603'): _yageo('0603', '1K'),
    ('1 kΩ', '0603'): _yageo('0603', '1K'),
    ('470 pF 50 V C0G', '0603'): 'AC0603JRNPO9BN471',
    ('1,5 kΩ 1 %', '0603'): _yageo('0603', '1K5'),
    ('1 MΩ 1 %', '0603'): 'ERJ-3EKF1004V',    # Yageo AC0603FR-071ML: Mouser 16 tyg., TME brak (22.12.2026)
    ('1,0 MΩ 1 %', '0603'): 'ERJ-3EKF1004V',
    ('4,7 MΩ 1 %', '0603'): _yageo('0603', '4M7'),
    ('0 Ω', '0603'): 'ERJ-3GEY0R00V',
    ('0 Ω (opcja 100 Ω)', '0603'): 'ERJ-3GEY0R00V',
    ('1 nF 50 V C0G', '0603'): 'GCM1885C1H102JA16D',
    ('220 Ω 1 %', '0805'): _yageo('0805', '220R'),
    ('10 kΩ 0,1 % 0,25 W ≥ 200 V', '1206'): 'TNPW120610K0BEEA',
    ('4,7 nF 630 V C0G', '1206'): 'CGA5F4C0G2J472J085AA',
    ('100 pF 50 V C0G', '0603'): 'AC0603JRNPO9BN101',
    ('1,0 kΩ 1 % 0,125 W', '0805'): _yageo('0805', '1K'),
    ('2,2 kΩ 1 % 0,125 W', '0805'): 'ERJ-6ENF2201V',
    ('22 kΩ 1 % 0,125 W', '0805'): _yageo('0805', '22K'),
    ('470 Ω 1 % 0,25 W', '1206'): _yageo('1206', '470R'),
    ('1 nF 16 V X7R', '0603'): 'GCM188R71H102KA37D',
    ('1,02 kΩ 1 %', '1206'): _yageo('1206', '1K02'),
    ('180 Ω 1 %', '0603'): _yageo('0603', '180R'),
    ('47 Ω 1 %', '0603'): _yageo('0603', '47R'),
    ('33 nF 50 V X7R', '0603'): 'AC0603KRX7R9BB333',
    ('47 nF 50 V X7R [nieobsadzony]', '0603'): 'GCM188R71H473KA55D',
    ('47 nF 50 V X7R', '0603'): 'GCM188R71H473KA55D',
    ('220 Ω 1 %', '0603'): _yageo('0603', '220R'),
    ('20 kΩ 1 %', '0603'): _yageo('0603', '20K'),
    ('470 kΩ 1 %', '0603'): 'ERJ-3EKF4703V',   # Yageo AC0603FR-07470KL: TME 0, trudno dostępny (31.12.2026)
    ('15 kΩ 1 %', '0603'): _yageo('0603', '15K'),
    ('22 nF 100 V X7R', '0603'): 'GCM188R72A223KA37D',
    ('12 kΩ 1 %', '0603'): _yageo('0603', '12K'),
    ('3,3 kΩ 1 %', '0603'): _yageo('0603', '3K3'),
    ('60,4 Ω 1 % 0,25 W', '1206'): _yageo('1206', '60R4'),
    ('4,7 nF 50 V X7R', '0603'): 'AC0603KRX7R9BB472',
    ('68 pF 50 V C0G', '0603'): 'GCM1885C2A680JA16D',   # wersja 100 V: GCM1885C1H680JA16D (50 V) ma w DigiKey status NRND (1.01.2027)
    ('5,1 kΩ 1 %', '0603'): _yageo('0603', '5K1'),
    ('10 µF 10 V X7R — nieobsadzony', '0805'): 'GCM21BR71A106KE22L',
    ('10 µF 10 V X7R', '0805'): 'GCM21BR71A106KE22L',                 # BIAS MAX9926 (4.1 rew. F)
    ('330 Ω 1 %', '0603'): 'ERJ-3EKF3300V',   # Yageo AC0603FR-07330RL: Mouser 16 tyg., TME brak (22.12.2026)
    ('220 kΩ 1 %', '0603'): _yageo('0603', '220K'),
}

# --- przypisanie po oznaczeniu — elementy z numerem na arkuszu ---------------------------------
# NA_ARKUSZU: fragment, który musi wystąpić w polu numeru na arkuszu (zgodność arkusz ↔ BOM);
# None — arkusz odsyła do innego elementu („jak …”, „jw.”) albo podaje tylko rodzinę.
_G = [
    (['U1201'], 'TPS65381AQDAPRQ1', 'TPS65381AQDAPRQ1'),
    (['U3201', 'U3406'], 'TLV1822QDRQ1', 'TLV1822'),
    (['U3202'], 'LM2903BQDRQ1', 'LM2903B-Q1'),
    (['U3241', 'U3242', 'U3401', 'U3402', 'U3403', 'U3404', 'U3405'], 'CAHCT1G08QDBVRQ1', 'CAHCT1G08QDBVRQ1'),
    (['U4101'], 'MAX9926UAEE/V+', 'MAX9926UAEE/V+'),
    (['U5101', 'U5102', 'U5103', 'U5104'], 'BTS70082EPAXUMA1', None),
    (['U5201'], '74HCT11PW-Q100J', '74HCT11PW-Q100J'),
    (['U5202'], 'SN74ACT10QPWRG4Q1', 'SN74ACT10QPWRG4Q1'),
    (['U5401'], 'PUMD3,115', 'PUMD3,115'),
    (['U5501'], 'TLE9104SHXUMA1', 'TLE9104SHXUMA1'),
    (['U6101'], 'TJA1043T/1J', 'TJA1043T/1J'),
    (['U6201'], 'USBLC6-2SC6Y', 'USBLC6-2SC6Y'),
    (['U6202'], 'ISOUSB211DPRQ1', 'ISOUSB211DPRQ1'),
    (['U7101'], 'S25FL128LAGMFM010', 'S25FL128LAGMFM010'),
    (['U7102'], 'AIS2IHTR', 'AIS2IHTR'),
    (['U7103'], 'KP464XTMA2', 'KP464XTMA2'),
    (['Q3101', 'Q3102'], 'TN3050H-12GY-TR', 'TN3050H-12GY-TR'),
    (['Q3103'], 'IPBE65R145CFD7AATMA1', 'IPBE65R145CFD7A'),
    (['Q3501'], 'STGB25N40LZAG', 'STGB25N40LZAG'),
    (['Q5101'], 'IAUC120N06S5L015ATMA1', 'IAUC120N06S5L015ATMA1'),
    (['Q5202'], 'BUK9Y15-100E,115', 'BUK9Y15-100E,115'),
    (['Q5401'], 'SQS415ENW-T1_GE3', 'SQS415ENW-T1_GE3'),
    (['Q3105', 'Q3106', 'Q3107', 'Q3201', 'Q3221', 'Q3242', 'Q3502', 'Q3504', 'Q4110'], 'BC847B-QR', None),
    (['Q3104', 'Q3241', 'Q3503'], 'BC807-40Q-7-F', None),
    (['Q3401', 'Q3505', 'Q5201', 'Q4301', 'Q4310', 'Q4320', 'Q5301', 'Q4402', 'Q9102', 'Q9103', 'Q9104', 'Q9105'], 'BVSS138LT1G', None),
    (['Q4401', 'Q9101'], 'BSS84AK,215', None),
    (['Q3506'], 'MMBTA92Q-7-F', 'MMBTA92Q-7-F'),
    (['D1101'], 'SMCJ22CAQ-13-F', 'SMCJ22CAQ-13-F'),
    (['D5204'], 'SMCJ24AQ-13-F', 'SMCJ24AQ-13-F'),
    (['D1102'], 'PMEG100T20ELP-QX', 'PMEG100T20ELP-Q'),
    (['D1201'], 'PMEG100T30ELP-QX', 'PMEG100T30ELP-QX'),
    (['D5151', 'D5152', 'D5153', 'D5154', 'D5155', 'D5156', 'D5157', 'D5158', 'D5203'], 'PNE20030EP-QX', 'PNE20030EP-QX'),
    (['D1301', 'D4110', 'D4111'], 'SBAS116LT1G', 'SBAS116L'),
    (['D3105', 'D5202', 'D3241', 'D3401', 'D3402', 'D3403', 'D3502', 'D4301', 'D4310', 'D4320', 'D9113'], 'BAS16-QR', 'BAS16-Q'),
    (['D3503'], 'BAT54-QR', 'BAT54-QR'),
    (['D3106', 'D5101', 'D5401'], 'SZBZX84C15LT1G', 'SZBZX84C15L'),
    (['D3501'], 'BZX84-C20-QR', 'BZX84-C20-Q'),
    (['D3504'], 'BZX84-C22-QR', 'BZX84-C22-Q'),
    (['D5301', 'D4201', 'D4202', 'D4203', 'D4204', 'D4205', 'D4206', 'D4311', 'D4321'], 'PESD1IVN24-AX', 'PESD1IVN24-AX'),
    (['D6101'], 'ESD2CANFD24DBZRQ1', 'ESD2CANFD24-Q1'),
    (['D3101'], 'BYG23MHM3_A/H', 'BYG23MHM3_A/H'),
    (['D3102'], 'HS3MH', 'HS3MH'),
    (['D3107'], 'S3MHE3_A/I', 'S3MHE3_A/I'),
    (['R3122', 'R3123'], 'ERJ-P08F7501V', 'ERJ-P08F7501V'),
    (['C3111'], 'C1206X102JDGACAUTO', 'C1206X102JDGACAUTO'),
    (['D3103', 'D3104'], 'SMBJ130A-Q', 'SMBJ130A-Q'),
    (['D9101', 'D9102', 'D9103', 'D9109'], 'SML-D15MWT86C', 'SML-D15MWT86C'),
    (['D9106', 'D9107', 'D9108'], 'SML-D15YWT86C', 'SML-D15YWT86C'),
    (['D9111'], 'SML-D15DWT86C', 'SML-D15DWT86C'),
    (['D9110', 'D9112'], 'SML-D15VWT86C', 'SML-D15VWT86C'),
    (['D9104', 'D9105'], 'SMLD12BN1WT86C', 'SMLD12BN1WT86C'),
    (['J8101'], '1-776163-1', '1-776163-1'),
    (['J3101'], '19427-0032', '19427-0032'),
    (['J2101'], 'FTSH-105-01-L-DV-007-K', 'FTSH-105-01-L-DV-007-K'),
    (['J6201'], 'USB4720-03-A', 'USB4720'),
    (['L1201'], 'SPM7054VC-330M-D', 'SPM7054VC-330M-D'),
    (['FB2101'], 'BLM18KG601SH1D', 'BLM18KG601SH1D'),
    (['F1101'], 'MF-SM050-2', 'MF-SM050-2'),
    (['F5401'], 'MF-SM075-2', 'MF-SM075-2'),
    (['Y2101'], 'ABM8AIG-8.000MHZ-8-V1R-T', 'ABM8AIG-8.000MHZ-8-V1R-T'),
    (['Y2102'], 'CM7V-T1A-32.768kHz-7pF-20PPM-TB-QA', 'CM7V-T1A-32.768kHz-7pF-20PPM-TB-QA'),
    (['C3101', 'C3102'], 'F862DU125K310ZLH0J', 'F862DU125K310ZLH0J'),
    (['RT4401', 'RT4402'], 'NTCGS163JF103FT8', 'NTCGS163JF103FT8'),
    (['C1102', 'C1209', 'C1302'], 'GCJ32EC71H106KA01L', 'GCJ32EC71H106KA01L'),
    (['C3103'], 'CGA6M1C0G3A472J200AE', 'CGA6M1C0G3A472J200AE'),
    (['C3407', 'C3408'], 'GCM31C5C1H104JA16L', 'GCM31C5C1H104JA16'),
    (['C6202'], 'GCM32ER71H475KA55K', 'GCM32ER71H475KA55K'),
    (['C6203'], 'GCM31CR71H225KA55K', 'GCM31CR71H225KA55K'),
    (['R3104', 'R3105', 'R3106'], 'HV73V2BTTD3303F', 'HV73V2BTTD3303F'),
    (['R9119', 'R9120', 'R9121', 'R9122'], 'HV73V2BTTD3903F', 'HV73V2BTTD3903F'),
    (['R3301', 'R3302', 'R3303', 'R3304', 'R3305', 'R3311', 'R3312', 'R3313', 'R3314', 'R3315'], 'HV73V2BTTD1004D', 'HV73V2BTTD1004D'),
    (['R3306', 'R3307', 'R3316', 'R3317', 'R3318'], 'ERA-3AEB203V', 'ERA-3AEB203V'),
    (['R3403', 'R3409'], 'ERA-3AEB1053V', 'ERA-3AEB1053V'),
    (['R3405', 'R3412', 'R4406'], 'ERA-3AEB103V', 'ERA-3AEB103V'),
    (['R4405', 'R4407', 'R4414', 'R4415'], 'ERA-3AEB203V', 'ERA-3AEB203V'),
    (['R3406', 'R3413'], 'ERA-3AEB1742V', 'ERA-3AEB1742V'),
    (['R3501'], 'WSR3R0680FEA', 'WSR3R0680FEA'),
    (['R3503', 'R3504'], 'ERJ-P08F2201V', 'ERJ-P08F2201V'),
    (['R3510'], 'ERA-3AEB102V', 'ERA-3AEB102V'),
    (['R3512', 'R3513'], 'ERJ-P08F2202V', 'ERJ-P08F2202V'),
    (['R4201'], 'ERA-6VEB2201V', 'ERA-6VEB2201V'),
    (['R4202', 'R4205', 'R4208', 'R4211', 'R4214', 'R4217', 'R4408', 'R5303'], 'ERA-3VEB4702V', 'ERA-3VEB4702V'),
    (['R4207'], 'ERA-3VEB1002V', 'ERA-3VEB1002V'),   # na wejściu z wiązki — zostaje seria odporna na ESD
    (['R4206', 'R4215', 'R4409'], 'ERA-3AEB103V', 'ERA-3AEB103V'),
    (['R4203', 'R4209', 'R4212', 'R4218', 'R4219', 'R4220', 'R4221', 'R4222', 'R5304', 'R5305'], 'ERA-3AEB203V', 'ERA-3AEB203V'),
    (['R4204'], 'ERA-3VEB5601V', 'ERA-3VEB5601V'),
    (['R4404'], 'ERA-3AEB1153V', 'ERA-3AEB1153V'),
    (['R4410', 'R4411'], 'ERA-3AEB472V', 'ERA-3AEB472V'),
    (['R5302'], 'ERJ-P08F1001V', 'ERJ-P08F1001V'),
    (['R1101'], 'ERJ-P08J1R0V', 'ERJ-P08'),
    (['BT1301'], 'SMTU2032-C', 'SMTU2032-C'),
]
WG_OZNACZENIA = {}
NA_ARKUSZU = {}
for refy, numer, wzor in _G:
    for r in refy:
        assert r not in WG_OZNACZENIA, r
        WG_OZNACZENIA[r] = numer
        NA_ARKUSZU[r] = wzor

# Pozycje dodatkowe BOM (nie są elementami schematu): ogniwo w gnieździe BT1301.
DODATKOWE = [('BT1301-OGNIWO', 'CR2032A', 'ABC', 'ogniwo do gniazda BT1301 (wymienne; produkt.md 4.7)')]

# Elementy bez pozycji w BOM (cecha płytki, nie część).
BEZ_BOM = {'NT3101': 'zwora sieci — miedź na PCB'}

# --- obsadzenie wariantowe (produkt.md 3.3) ---------------------------------------------------
# Domyślnie element obsadzony w A, B i C. '' = nieobsadzony we wszystkich (pole rezerwowe / opcja).
ARKUSZ_WARIANTY = {'3.1': 'A', '3.4': 'BC', '3.5': 'BC', '5.5': 'BC'}
_E = {}
for r in ['J3101']:
    _E[r] = 'ABC'                                                       # złącze zapłonu wspólne (COIL_OUT = IGBT w B/C)
for r in ['U3242', 'C3242', 'C3243', 'C3244', 'C3245', 'Q3241', 'Q3242', 'D3241',
          'R3244', 'R3245', 'R3246', 'R3247', 'R3248', 'R3249', 'R3250', 'R3251']:
    _E[r] = 'A'                                                         # impuls bramki tyrystora (3.2)
for r in ['R3301', 'R3302', 'R3303', 'R3304', 'R3305', 'R3318']:
    _E[r] = 'A'                                                         # łańcuch WN PC0 i przesunięcie zera PC4 (3.3)
for r in ['D9112', 'D9113', 'R9119', 'R9120', 'R9121', 'R9122']:
    _E[r] = 'A'                                                         # dioda HV — węzeł CAP_HV istnieje tylko w A
for r in ['R3415', 'R3417']:
    _E[r] = 'BC'                                                        # 3.4 — już z arkusza, jawnie dla czytelności
for r in ['R4110', 'R4111', 'R4112', 'R4113', 'Q4110', 'D4110', 'D4111', 'C4111',
          'D4321', 'R4323', 'R4320', 'D4320', 'Q4320', 'R4321', 'R4322', 'C4321',
          'C5113', 'C5123', 'C5133', 'C5143', 'C7105']:
    _E[r] = ''                                                          # opcje i pola rezerwowe
ELEMENT_WARIANTY = _E

# Wartość zależna od wariantu: oznaczenie → {wariant: numer}
WARTOSC_WARIANTU = {
    # procesor: te same 100 pinów i ta sama struktura krzemu; HRTIM (zapłon TCI, wtrysk) ma tylko G474 — decyzja Pawła 31.12.2026
    'U2101': {'A': 'STM32G483VET6', 'B': 'STM32G474VET3', 'C': 'STM32G474VET3'},
    'R4413': {'A': _yageo('0603', '3K32'), 'B': _yageo('0603', '10K'), 'C': _yageo('0603', '30K1')},
    'R3316': {'A': 'ERA-3AEB203V', 'B': 'ERA-3AEB154V', 'C': 'ERA-3AEB154V'},
    'R3317': {'A': 'ERA-3AEB203V', 'B': 'ERA-3AEB154V', 'C': 'ERA-3AEB154V'},
}

# --- zamienniki dla pozycji o słabej dostępności (23.12.2026) ----------------------------------
# numer główny → (dostępność numeru głównego, [(zamiennik, producent, zgodność, uwaga), ...])
# zgodność: „1:1” — ta sama obudowa i wyprowadzenia, wartości w granicach obliczeń, kupować bez zmian w schemacie;
#           „z warunkiem” — ta sama obudowa, ale parametr gorszy (opisany); „inny footprint” — wymaga zmiany PCB.
# Dostępność: eksport BOM Mouser (Paweł) 22.12.2026, tme.eu i lcsc.com 23.12.2026; DigiKey i Farnell z wyników wyszukiwania
# (data odczytu dystrybutora nieznana). Przeliczenia: scripts/blok_cdi.py, pomiary_wn.py, kill_progi.py z podstawioną wartością.
ZAMIENNIKI = {
    'STM32G483VET6': ('Farnell 1546 szt. (nr 3246928), Mouser 0 (1050 zamówionych), TME brak w ofercie (31.12.2026)', [
        ('STM32G474VET3', 'STMicroelectronics', '1:1', 'układ wariantów B i C, do +125 °C; LCSC 1898 szt., TME, Mouser i Farnell 0 (31.12.2026)'),
        ('STM32G474VET6', 'STMicroelectronics', '1:1', 'ta sama klasa temperatury; TME, Mouser, Farnell i RS 0 szt. (31.12.2026)')]),
    'STM32G474VET3': ('TME, Mouser i Farnell: 0 szt. (Mouser 52 tyg., Farnell 54 tyg.); LCSC 1898 szt. (31.12.2026)', [
        ('STM32G474VET3TR', 'STMicroelectronics', '1:1', 'ten sam układ na taśmie'),
        ('STM32G474VET6', 'STMicroelectronics', 'z warunkiem', 'ten sam układ w klasie −40…+85 °C zamiast +125 °C; TME, Mouser, Farnell i RS 0 szt. (31.12.2026)')]),
    'TPS65381AQDAPRQ1': ('Mouser 0 szt. (3739 zamówionych), Farnell nie prowadzi, TME: szpula 2000 (31.12.2026); kupić wersję …PTQ1', [
        ('TPS65381AQDAPTQ1', 'Texas Instruments', '1:1', 'ten sam układ, mniejsza szpula (T zamiast R); Mouser 413 szt. (31.12.2026)')]),
    'MAX9926UAEE/V+': ('Farnell 67 szt. (31.12.2026); Mouser i TME nie prowadzą; DigiKey 364 szt. (23.12.2026)', [
        ('MAX9926UAEE/V+T', 'Analog Devices', '1:1', 'ten sam układ na taśmie'),
        ('MAX9926UAEE+T', 'Analog Devices', 'z warunkiem', 'ten sam układ, −40…+125 °C, bez AEC-Q100 (brak /V); Farnell 7008 szt. (31.12.2026)')]),
    'AIS2IHTR': ('Mouser 0, Farnell 0 (dostawa od 16.04.2027), TME nie prowadzi; LCSC 4608 szt. (31.12.2026); DigiKey ok. 7 tys. szt. (23.12.2026)', [
        ('AIS2DW12TR', 'STMicroelectronics', 'z warunkiem', 'te same wyprowadzenia i obudowa, AEC-Q100, ale −40…+85 °C zamiast +115 °C i zakres ±2/±4 g zamiast ±16 g; inny sterownik; Farnell 3484, Mouser 3400 szt. (31.12.2026)')]),
    'KP464XTMA2': ('Mouser 3233, Farnell 3299 szt. (31.12.2026)', [
        ('KP464XTMA1', 'Infineon', '1:1', 'ten sam układ, poprzedni numer, do wyczerpania: Mouser 344 szt., Farnell ok. 3 tys. szt.'),
        ('KP464EXTMA1', 'Infineon', '1:1', 'ta sama obudowa, dokładność i SPI, szerszy zakres pomiaru temperatury; aktywny; Avnet szpula 3400')]),
    'IPBE65R145CFD7AATMA1': ('Farnell 1000 szt. na sztuki (31.12.2026); Mouser i TME: tylko szpula 1000', [
        ('IPBE65R115CFD7AATMA1', 'Infineon', '1:1', 'ta sama obudowa D²PAK-7 i seria, 115 mΩ, Qg 41 nC; przeliczone: szczyt przy usterce ogranicznika 587 V ≤ 600 V (ECU-IGN-027); Mouser 393 szt. (31.12.2026)')]),
    'IAUC120N06S5L015ATMA1': ('Farnell 3066 szt. na sztuki (31.12.2026); Mouser i TME: tylko szpula 5000', [
        ('IAUC120N06S5N017ATMA1', 'Infineon', 'z warunkiem', 'ta sama obudowa PG-TDSON-8-43, 1,7 mΩ przy 10 V, próg bramki do 3,4 V (nie logic level) — większy RDS(on) przy akumulatorze < 8 V; DigiKey ok. 3,4 tys. szt.')]),
    'BC847B-QR': ('Mouser: 0 szt. (100 tyg.); TME 3770 szt.', [
        ('SBC847BLT1G', 'onsemi', '1:1', 'AEC-Q101; TME 15 tys. szt., Mouser 6 tys. szt.'),
        ('BC847BQ-7-F', 'Diodes Inc.', '1:1', 'AEC-Q101; Mouser 21 tys. szt.')]),
    'F862DU125K310ZLH0J': ('TME 352 szt., Mouser 753 szt., Farnell 833 szt. (30.12.2026)', [
        ('B32653A4105J', 'TDK', 'z warunkiem', '1,0 µF ±5 % 400 V, ten sam raster 22,5 mm; energia iskry 62 mJ zamiast 75 mJ przy 250 V; oba naraz; Mouser 2599 szt., Farnell 1558 szt.')]),
    'CGA5F4C0G2J472J085AA': ('Mouser 30 szt. (potrzeba 2), TME szpula 4000', [
        ('C1206C472JBGACAUTO', 'KEMET', '1:1', '4,7 nF 630 V C0G 1206, AEC-Q200; Mouser 318 szt.'),
        ('GCM31C5C2J472JX03L', 'Murata', '1:1', '4,7 nF 630 V C0G 1206, AEC-Q200; TME od 2000 szt.')]),
    'HV73V2BTTD1004D': ('Mouser 0, dostawa 5000 szt. 11.01.2027; Farnell nie prowadzi, TME szpula 5000 (31.12.2026)', [
        ('HV732BTTD1004D', 'KOA Speer', 'z warunkiem', 'ta sama wartość, 0,5 %, 100 ppm/K, 800 V, 1206; wersja bez AEC-Q200, 0,25 W zamiast 0,33 W; DigiKey ok. 85 tys. szt.'),
        ('RV1206FR-071ML', 'Yageo', 'z warunkiem', '1 %, 200 ppm/K, 500 V (na rezystorze ≤ 120 V), AEC-Q200; przeliczone: 358 V > 355 V, zapas tylko 3 V; TME 9521 szt.')]),
    'TNPW060331K2BEEA': ('Mouser: 0 szt. (10 tyg.), TME nie prowadzi; LCSC 110 szt.', [
        ('TNPW060331K2BEEN', 'Vishay', '1:1', 'ten sam rezystor, inne opakowanie; Mouser 135 szt. (31.12.2026)'),
        ('ERA-3AEB3092V', 'Panasonic', '1:1', '30,9 kΩ zamiast 31,2 kΩ, wymieniać oba (R3206 i R3226); przeliczone: górny próg kill 2,88–3,24 V w oknie; TME 2130 szt.')]),
    'ERA-3AEB472V': ('Mouser: 0 szt. (41 tyg.), TME 16 szt.; LCSC 1375 szt.', [
        ('ERA-3VEB4701V', 'Panasonic', '1:1', '0,1 %, 25 ppm/K, AEC-Q200; Mouser 7571 szt.'),
        ('TNPW06034K70BEEA', 'Vishay', '1:1', '0,1 %, 25 ppm/K, AEC-Q200')]),
    'ERA-3VEB4702V': ('Farnell 9290 szt. (31.12.2026); Mouser 81 szt.', [
        ('TNPW060347K0BEEA', 'Vishay', 'z warunkiem', '0,1 %, 25 ppm/K, AEC-Q200; bez podwyższonej odporności ESD serii ERA-V na wejściach z wiązki; LCSC 2320 szt.')]),
    'GCM1885C2A680JA16D': ('TME 400 szt., Mouser 4000 szt. (sprawdził Paweł 1.01.2027), DigiKey 12 966 szt.', [
        ('CGA3E2C0G1H680J080AA', 'TDK', '1:1', '68 pF 50 V C0G ±5 %, AEC-Q200; DigiKey 3900 szt. (1.01.2027)')]),
    'GCM1885C2A8R2DA16D': ('Mouser 28 000 szt. (sprawdził Paweł 1.01.2027), DigiKey 2260 szt.', [
        ('C0603C829D5GACAUTO', 'KEMET', '1:1', '8,2 pF ±0,5 pF 50 V C0G, AEC-Q200; DigiKey 3417 szt. (1.01.2027)')]),
    'CM7V-T1A-32.768kHz-7pF-20PPM-TB-QA': ('Mouser: 0 szt. (5 tyg.), TME nie prowadzi; LCSC 5500 szt.', [
        ('ABS07AIG-32.768KHZ-7-T', 'Abracon', '1:1', '7 pF, 70 kΩ, 20 ppm, −40…+125 °C, AEC-Q200, 3,2 × 1,5 mm; LCSC 2917 szt.'),
        ('ABS07AIG-32.768KHZ-7-1-T', 'Abracon', '1:1', 'jak wyżej, 10 ppm; Mouser 6903 szt. (31.12.2026)')]),
    # diody serwisowe: dowolne LED 0603, wybiera Paweł (decyzja 1.01.2027, otwarte.md rozdz. 9); niebieskie tylko na D9104 i D9105 (5 V)
    'SML-D15MWT86C': ('Mouser 0 szt., TME 0 szt. Dioda dowolna 0603 w tym kolorze, ok. 2 V — wybiera Paweł (1.01.2027)', [
        ('LTST-C191KGKT', 'Lite-On', '1:1', 'zielona 571 nm; TME 209 tys. szt. (1.01.2027)'),
        ('SML-D13FWT86C', 'ROHM', '1:1', 'zielona 565 nm, AEC-Q102; TME 323 szt. (1.01.2027)')]),
    'SML-D15YWT86C': ('Mouser 0 szt., TME 0 szt. Dioda dowolna 0603 w tym kolorze, ok. 2 V — wybiera Paweł (1.01.2027)', [
        ('LTST-C191KSKT', 'Lite-On', '1:1', 'żółta; TME 14 957 szt. (1.01.2027)')]),
    'SML-D15DWT86C': ('Mouser 7,8 tys. szt., fabryka nie przyjmuje zamówień. Dioda dowolna 0603 w tym kolorze, ok. 2 V — wybiera Paweł (1.01.2027)', [
        ('LTST-C191KFKT', 'Lite-On', '1:1', 'pomarańczowa; TME 8345 szt. (1.01.2027)')]),
    'SML-D15VWT86C': ('Mouser 188 szt., fabryka nie przyjmuje zamówień. Dioda dowolna 0603 w tym kolorze, ok. 2 V — wybiera Paweł (1.01.2027)', [
        ('SML-D15UWT86C', 'ROHM', '1:1', 'czerwona 620 nm, AEC-Q102; TME 834 szt. (1.01.2027)'),
        ('SML-D13VWT86C', 'ROHM', '1:1', 'czerwona 630 nm; DigiKey ok. 8,4 tys. szt.')]),
    'SMLD12BN1WT86C': ('TME 0 szt. Dioda dowolna niebieska 0603 — wybiera Paweł (1.01.2027)', [
        ('LTST-C191TBKT', 'Lite-On', '1:1', 'niebieska; TME 7728 szt. (1.01.2027)')]),
    '19427-0032': ('Mouser 51 szt. (26 tyg.), TME nie prowadzi; Farnell 841 szt.', [
        ('194270107', 'Molex', 'z warunkiem', 'to samo gniazdo z pinami złoconymi — wtedy styki we wtyku też złocone (nie mieszać z cyną)')]),
    'CR2032A': ('Mouser 316 szt., TME nie prowadzi', [
        ('CR2032W', 'Murata', '1:1', '−40…+125 °C; końcówka serii'),
        ('CR2032HR', 'Maxell', '1:1', '−40…+125 °C; Maxell sprzedaje tylko producentom urządzeń')]),
}

# --- poza płytką: wtyki, styki, narzędzia (arkusze 3.1, 8.1; produkt.md 11) --------------------
# (grupa, numer, producent, opis, ilość potrzebna, uwaga)
WIAZKA = [
    ('Wtyk główny (J8101)', '776164-1', 'TE Connectivity', 'wtyk AMPSEAL 35, klucz 1', 1, 'do gniazda 1-776163-1'),
    ('Wtyk główny (J8101)', '770854-3', 'TE Connectivity', 'styk AMPSEAL złocony, 0,5–1,25 mm², luzem', 34, 'pin 19 wolny; doliczyć zapas na zaciskanie'),
    ('Wtyk główny (J8101)', '770678-1', 'TE Connectivity', 'zaślepka komory AMPSEAL', 1, 'pin 19'),
    ('Wtyk zapłonu (J3101)', '19418-0005', 'Molex', 'wtyk MX150L 2×2 z CPA, uszczelka 18–22 AWG', 1, 'do gniazda 19427-0032'),
    ('Wtyk zapłonu (J3101)', '19420-0010', 'Molex', 'styk MX150L cynowany, 18–22 AWG, luzem', 4, 'przewód o izolacji 2,36–2,74 mm; doliczyć zapas na zaciskanie'),
    ('Przycisk kill', '', '', 'R_par 470 Ω 1 %, ≥ 0,25 W, zalany przy przycisku', 1, 'obowiązkowy — bez niego ECU odcina zapłon; numer dowolny'),
    ('Narzędzia', '58529-1', 'TE Connectivity', 'zaciskarka AMPSEAL', 1, 'z matrycą 58529-2'),
    ('Narzędzia', '58529-2', 'TE Connectivity', 'matryca do 58529-1', 1, ''),
    ('Narzędzia', '63811-4400', 'Molex', 'zaciskarka MX150L', 1, ''),
    ('Narzędzia', '63813-1500', 'Molex', 'wyjmak styków MX150L', 1, ''),
]

# Odczyty dostępności (22–23.12.2026): numery bez wpisu w STATUS
# — w eksporcie BOM Mouser, bez oznaczenia wycofania (End of Life / NRND)
MOUSER_BEZ_WYCOFANIA = '''
TPS65381AQDAPRQ1 STM32G474VET3 TLV1822QDRQ1 LM2903BQDRQ1 BTS70082EPAXUMA1 74HCT11PW-Q100J PUMD3,115 USBLC6-2SC6Y
ISOUSB211DPRQ1 S25FL128LAGMFM010 AIS2IHTR TN3050H-12GY-TR IPBE65R145CFD7AATMA1 IAUC120N06S5L015ATMA1
BUK9Y15-100E,115 BSS84AK,215 SMCJ22CAQ-13-F SMCJ24AQ-13-F PMEG100T20ELP-QX PMEG100T30ELP-QX
PNE20030EP-QX PESD1IVN24-AX BYG23MHM3_A/H S3MHE3_A/I SML-D15MWT86C SML-D15YWT86C SMLD12BN1WT86C 1-776163-1
19427-0032 FTSH-105-01-L-DV-007-K ABM8AIG-8.000MHZ-8-V1R-T CM7V-T1A-32.768kHz-7pF-20PPM-TB-QA NTCGS163JF103FT8
GCM21BR71C155KA37L GCM188R71C105KA64D HV73V2BTTD3903F HV73V2BTTD1004D ERJ-6BSFR15V ERJ-PA3F3301V TNPW120610K0BEEA
AC0603FR-071KL AC0603FR-071K5L AC0603FR-072K2L AC0603FR-073K3L AC0603FR-074K7L AC0603FR-075K1L AC0603FR-0710KL
AC0603FR-0712KL AC0603FR-0720KL AC0603FR-0747KL AC0603FR-07100KL AC0603FR-07220KL AC0603FR-071M2L
AC0603FR-072M7L AC0603FR-0747RL AC0603FR-07180RL AC0603FR-07220RL AC0603FR-07390RL AC0603FR-073K32L AC0805FR-07100RL
AC0805FR-071KL AC1206FR-07150RL AC1206FR-07470RL AC1206FR-0760R4L AC1206FR-071K02L ERJ-P08F1001V ERJ-P08F22R0V
ERJ-P08J1R0V ERJ-P08J8R2V ERA-3AEB104V ERA-3AEB9312V ERA-3AEB752V ERA-3AEB6982V ERA-3AEB103V ERA-3AEB1153V
ERA-3AEB472V
'''.split()
# — na stanie Mouser, TME lub LCSC; oznaczenia cyklu życia nie odczytano
NA_STANIE = '''
GCJ32EC71H106KA01L AC0603KRX7R9BB104 AC0603KRX7R9BB103 AC0603KRX7R9BB333 AC0603KRX7R9BB472 GCM188R71E474KA64D
AC0603JRNPO9BN101 AC0603JRNPO9BN471 AC0603JRNPO9BN100 GCM21BR71H105KA03L
GCM21BR71E225KA73L GCM31CR71H225KA55K GCM32ER71H475KA55K C1206C105K5RACAUTO ERJ-3GEY0R00V ERJ-3EKF2202V
ERJ-6ENF2201V
'''.split()
STATUS_ODCZYT = {}
for _n in MOUSER_BEZ_WYCOFANIA:
    STATUS_ODCZYT[_n] = ('bez oznaczenia wycofania', 'eksport BOM Mouser', '2026-12-22')
for _n in NA_STANIE:
    STATUS_ODCZYT[_n] = ('na stanie, cykl życia niesprawdzony', 'Mouser / tme.eu / lcsc.com', '2026-12-23')

# --- status: numer → (status, źródło, data); brak wpisu tu i w STATUS_ODCZYT = niesprawdzony ---
STATUS = {
    'SQS415ENW-T1_GE3': ('Active', 'Mouser 3300 (sprawdził Paweł), DigiKey 14 854 szt.; TME 0 (od 3000 szt.); karta Vishay 77427 Rev. C', '2026-12-31'),
    'MF-SM075-2': ('Active', 'TME 4335, DigiKey 21 635 szt.; karta Bourns MF-SM (AEC-Q200)', '2026-12-31'),
    'ERJ-3EKF4703V': ('na stanie, cykl życia niesprawdzony', 'TME 2957 szt.', '2026-12-31'),
    'GCM21BR71A106KE22L': ('bez oznaczenia wycofania', 'Mouser 1 108 085, TME 33 032, Farnell 246 035 szt.', '2026-12-31'),
    'F862DU125K310ZLH0J': ('Active', 'TME 352, Mouser 753, Farnell 833 szt.; karta KEMET F3092 (AEC-Q200)', '2026-12-30'),
    'HS3MH': ('Active', 'Mouser 878 szt.; TME na zamówienie 18 tyg.; karta Taiwan Semiconductor A2102 (AEC-Q101)', '2026-12-30'),
    'C1206X102JDGACAUTO': ('Active', 'Mouser 2427 szt.', '2026-12-30'),
    'ERJ-P08F7501V': ('Active', 'Mouser 5025 szt.; TME od 5000 szt.', '2026-12-30'),
    'HV73V2BTTD3303F': ('Active', 'Mouser 4980 szt.; TME od 5000 szt.', '2026-12-30'),
    'SPM7054VC-330M-D': ('Active', 'product.tdk.com: w produkcji; Mouser ok. 1 tys. szt., Farnell ok. 1 tys. szt.', '2026-12-23'),
    'CGA6M1C0G3A472J200AE': ('Active', 'product.tdk.com: w produkcji; stany z 21.12.2026: Mouser 1801, DigiKey 2452, Farnell 400', '2026-12-23'),
    'KP464XTMA2': ('Active', 'infineon.com: aktywny, planowany do 2039; zamiennik wskazany w PD_033_25 Infineon', '2026-12-23'),
    'MF-SM050-2': ('Active', 'karta Bourns MF-SM (AEC-Q200); TME 3900, LCSC 4295', '2026-12-23'),
    'CGA5F4C0G2J472J085AA': ('Active', 'TME: szpula 4000, nie do zamówienia', '2026-12-22'),
    'GCM32ER71C226KE19L': ('Active', 'TME 5 szt. (22.12.2026)', '2026-12-22'),
    'CAHCT1G08QDBVRQ1': ('Active', 'Mouser 595-CAHCT1G08QDBVRQ1 (seria SN74AHCT1G08, automotive): 948 szt., 1,25 zł (mouser.pl 22.12.2026); DigiKey ok. 1,9 tys.', '2026-12-22'),
    'SMBJ130A-Q': ('Active', 'karta Bourns SMBJ-Q (VBR 144–159 V, VC 209 V przy 2,9 A); DigiKey ok. 9 tys.; TME 0', '2026-12-22'),
    'BVSS138LT1G': ('Active', 'onsemi BSS138LT1/D Rev. 15; TME 5768 szt. (22.12.2026)', '2026-12-22'),
    'BC807-40Q-7-F': ('Active', 'Diodes DS (BC807-40Q, ICM −1 A); TME 6000, Farnell 2575 (22.12.2026)', '2026-12-22'),
    'SZBZX84C15LT1G': ('Active', 'onsemi BZX84C2V4LT1/D; TME 4346 (22.12.2026)', '2026-12-22'),
    'SBAS116LT1G': ('Active', 'onsemi BAS116LT1/D; Farnell; TME tylko szpula', '2026-12-22'),
    'SN74ACT10QPWRG4Q1': ('Active', 'TI SN74ACT10-Q1; DigiKey ok. 2,1 tys. (strona DigiKey, 22.12.2026)', '2026-12-22'),
    'BLM18KG601SH1D': ('Active', 'Murata BLM18_H (AEC-Q200); TME 2630 (22.12.2026)', '2026-12-22'),
    'ERJ-3EKF1004V': ('Active', 'TME 8929 (22.12.2026)', '2026-12-22'),
    'ERJ-3EKF3300V': ('Active', 'TME 62 tys. (22.12.2026)', '2026-12-22'),
    'ERJ-6ENF4700V': ('Active', 'TME 1950 (22.12.2026)', '2026-12-22'),
    'USB4720-03-A': ('Active', 'DigiKey (21.12.2026, 1233 szt.)', '2026-12-21'),
    'ESD2CANFD24DBZRQ1': ('Active', 'karta TI SLVSFW5D; Mouser 37 705 szt. (31.12.2026), DigiKey 48 818 szt.; TME nie prowadzi', '2027-01-01'),
    'GCM1885C2A680JA16D': ('Active', 'TME 400 szt., Mouser 4000 szt. (sprawdził Paweł), DigiKey 12 966 szt.', '2027-01-01'),
    'GCM1885C2A8R2DA16D': ('Active', 'Mouser 28 000 szt. (sprawdził Paweł), DigiKey 2260 szt.', '2027-01-01'),
    'CRCW201047R0FKEFHP': ('Active', 'DigiKey (AEC-Q200, 3991 szt.)', '2026-12-21'),
    'CR2032A': ('do potwierdzenia', 'energy.panasonic.com: −40…+125 °C; Mouser 316 szt. (22.12.2026)', '2026-12-21'),
    'STM32G483VET6': ('Active', 'st.com (STM32G483VE: ACTIVE); Farnell 3246928: 1546 szt., Mouser 0', '2026-12-31'),
    'BAS16-QR': ('Active', 'Arrow / Nexperia', '2026-12-21'),
    'BC847B-QR': ('Active', 'nexperia.com', '2026-12-21'),
    'SML-D15DWT86C': ('fabryka nie przyjmuje zamówień', 'Mouser 20.12.2026 (7820 szt.)', '2026-12-20'),
    'SML-D15VWT86C': ('fabryka nie przyjmuje zamówień', 'Mouser 20.12.2026 (753 szt.)', '2026-12-20'),
    'SMTU2032-C': ('Active', 'Mouser 4809, TME 264 szt.', '2026-11-29'),
    'TJA1043T/1J': ('Active', 'DigiKey: AEC-Q100; „temporary constrained supply”', '2026-12-21'),
    'ERA-3VEB1002V': ('Active', 'Mouser / RS 241-xxxx (ERA-xV)', '2026-12-21'),
    'ERA-3VEB4702V': ('Active', 'RS 241-3323', '2026-12-21'),
    'ERA-3VEB5601V': ('Active', 'DigiKey 10-ERA-3VEB5601V', '2026-12-21'),
    'ERA-6VEB2201V': ('Active', 'RS 241-3355 (0,25 W, AEC-Q200)', '2026-12-21'),
    'ERA-3AEB203V': ('Active', 'DigiKey P20KDB (AEC-Q200)', '2026-12-21'),
    'TNPW060331K2BEEA': ('do potwierdzenia', 'LCSC C4212132; DigiKey ma wersję -BEEN — ten sam rezystor w innym opakowaniu', '2026-12-21'),
}


def numer_na_arkusz(ref, e):
    """Tekst kolumny „Numer katalogowy” w tabeli elementów arkusza, gdy arkusz podaje tylko wartość
    (lib/arkusz.py). None — zostaje tekst z arkusza."""
    if ref in BEZ_BOM or not OGOLNE.search(e['numer']):
        return None
    if ref in WARTOSC_WARIANTU:
        return 'wg wariantu (BOM): ' + ', '.join(f'{w} {n}' for w, n in WARTOSC_WARIANTU[ref].items())
    n = WG_OZNACZENIA.get(ref) or WG_WARTOSCI.get((e['wartosc'], e['obudowa']))
    if n is None:
        return None
    return f'{n} (BOM' + (', nieobsadzony)' if ELEMENT_WARIANTY.get(ref) == '' else ')')
