"""Arkusz 5.5 — [B/C] Wtryskiwacze: driver TLE9104SH (EN, RESN, IN1/IN2, SPI2).

Decyzje Pawła: EN = komparator ścieżki 2 × ENDRV × żądanie MCU, RESN = komparator ścieżki 1 (1.11.2026, ECU-SAF-016);
9.12.2026: wtryskiwacze wysokoimpedancyjne ≥ 10 Ω w trybie nasyconym (ECU-INJ-002), kanały 3 i 4 nieużywane, pompka oleju 2T
poza zakresem (tylko mieszanka). EN z wolnej bramki 3 U5201 (arkusz 5.2) przez dzielnik 10 k / 15 k (wejścia TLE9104 ≤ VIO + 0,3 V).
Obliczenia: scripts/wtrysk.py. Źródło: Infineon TLE9104SH Datasheet Rev. 1.31 (2020-09-30).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '5.5', '[B/C] Wtryskiwacze — TLE9104SH'
REW, DATA = 'A', '2026-12-09'
STATUS = 'SPRAWDZONY przez Pawła 12.12.2026'
SW = 'scripts/wtrysk.py'
R06 = 'do doboru (O-063)'
TLE = ('Infineon TLE9104SH Rev. 1.31 (AEC-Q100/101, aktywny): 4 kanały low-side, VDD 4,5–5,5 V, VIO 3,0–5,5 V, wejścia ≤ VIO + 0,3 V, '
       'OUT ≤ 50 V, VDS(AZ) 50–60 V, RDS(on) ≤ 350 mΩ przy 150 °C, 3 A ciągle, IOC 1–4 A, ISCB 4,5–5,6 A, EAR 14 mJ (10⁹ cykli), '
       'EN: ściąganie 30–100 µA, RESN i IN: podciąganie 30–100 µA, IDD ≤ 10 mA, watchdog SPI 50 ms → wyjścia wyłączone, RthJC ≤ 1,25 K/W')
PINY = [('14', 'EN', 'L'), ('13', 'RESN', 'L'), ('6', 'SI', 'L'), ('8', 'SCK', 'L'), ('7', 'CSN', 'L'), ('5', 'SO', 'L'),
        ('4', 'IN3', 'L'), ('17', 'IN4', 'L'), ('3', 'IN1', 'L'), ('18', 'IN2', 'L'),
        ('1', 'OUT1', 'R'), ('20', 'OUT2', 'R'), ('10', 'OUT3', 'R'), ('11', 'OUT4', 'R'),
        ('16', 'VDD', 'T'), ('15', 'VIO', 'T'),
        ('2', 'GND', 'B'), ('9', 'GND', 'B'), ('12', 'GND', 'B'), ('19', 'GND', 'B'), ('EP', 'EP', 'B')]


def dw(a, rodzaj, ref, p, q, sp, sq, opis, gdzie='R', fs=7.0):
    e = {'R': elm.Resistor, 'C': elm.Capacitor}[rodzaj]().endpoints(p, q)
    a.d.add(e)
    a.pin(ref, '1', sp, p); a.pin(ref, '2', sq, q)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    t = f'{ref}\n{opis}'
    if gdzie == 'L':
        a.ax.text(mx - 0.5, my, t, ha='right', va='center', fontsize=fs)
    elif gdzie == 'R':
        a.ax.text(mx + 0.5, my, t, ha='left', va='center', fontsize=fs)
    else:
        a.ax.text(mx, my + 0.4, t, ha='center', va='bottom', fontsize=fs)


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('U5501', 'TLE9104SH', 'TLE9104SHXUMA1 — wybór Pawła (produkt.md 3.1)', 'PG-DSO-20-88 (pad)',
      f'{TLE}. Kanały 1 i 2 — wtryskiwacze ≥ 10 Ω (≤ 1,65 A na zimno przy 14,4 V; IOC przez SPI 3 A); kanały 3 i 4 nieużywane. '
      f'Przy 10 000 obr/min 3,0 W przy L 4 mH — pad przez przelotki i podkładkę do płyty Al (Z54, Z57) ({SW} p. 1–3)')
    E('C5501', '47 nF 50 V X7R', R06, '0603', 'VDD przy układzie (karta, rys. 8-1); pojemność VDD5 +0,047 µF')
    E('C5502', '47 nF 50 V X7R', R06, '0603', 'VIO przy układzie (karta, rys. 8-1)')
    E('R5501', '4,7 kΩ 1 %', R06, '0603',
      f'Ściąganie IN1 (O-017): wewnętrzne podciąganie ≤ 100 µA → ≤ 0,47 V < VIL 1 V przy procesorze w resecie; obciążenie pinu 0,7 mA ({SW} p. 4)')
    E('R5502', '4,7 kΩ 1 %', R06, '0603', 'Ściąganie IN2 — jak R5501')
    E('R5503', '10 kΩ 1 %', R06, '0603',
      f'Dzielnik EN z bramki 5 V (U5201, arkusz 5.2): z R5504 2,34–2,88 V z wewnętrznym ściąganiem (VIH ≥ 2 V, maks. ≤ VIO + 0,3 V) ({SW} p. 4)')
    E('R5504', '15 kΩ 1 %', R06, '0603',
      'Dolny rezystor dzielnika EN: bramka bez zasilania albo stan niski → EN = 0 V, wyjścia wyłączone (ECU-SAF-016)')
    E('C5503', '22 nF 100 V X7R', R06, '0603', 'OUT1 przy złączu (karta, rys. 8-1): ESD i zaburzenia z wiązki; 8 kV × 150 pF / 22 nF ≈ 55 V — w zakresie zacisku')
    E('C5504', '22 nF 100 V X7R', R06, '0603', 'OUT2 przy złączu — jak C5503')

    P = a.ic('U5501', 'TLE9104SH', (34.0, 7.0), (9, 18.0), PINY,
             odstep={'L': 1.6, 'R': 3.0, 'T': 3.0, 'B': 1.5})
    siec = {'14': 'TLE9104_EN', '13': 'KILL_EN1', '6': 'SPI2_MOSI', '8': 'SPI2_SCK', '7': 'TLE9104_CS', '5': 'SPI2_MISO',
            '4': 'GND', '17': 'GND', '3': 'INJ1_IN', '18': 'INJ2_IN', '1': 'INJ1_OUT', '20': 'INJ2_OUT',
            '16': 'VDD5', '15': 'VDD3_3', '2': 'GND', '9': 'GND', '12': 'GND', '19': 'GND', 'EP': 'GND'}
    for p, s_ in siec.items():
        a.pin('U5501', p, s_, P[p])
    xt = 18.0
    # SPI i RESN — wprost do etykiet
    for p, cel in (('13', '3.2 · 5.2'), ('6', '2.2 PB15 (54) · 7.1'), ('8', '2.2 PF10 (11) · 7.1'), ('7', '2.2 PD2 (84)'),
                   ('5', '2.2 PB14 (53) · 7.1')):
        y = P[p][1]
        a.kreska([(xt, y), P[p]], siec[p]); a.zewnetrzna((xt, y), siec[p], cel, 'left')
    # EN: TLE9104_EN5 → R5503 → węzeł → EN; R5504 do masy w górę
    ye = P['14'][1]
    a.zewnetrzna((xt, ye), 'TLE9104_EN5', '5.2 U5201 3Y', 'left')
    dw(a, 'R', 'R5503', (xt, ye), (xt + 4.0, ye), 'TLE9104_EN5', 'TLE9104_EN', '10 kΩ', 'B', fs=6.8)
    xn = xt + 6.0
    a.kreska([(xt + 4.0, ye), P['14']], 'TLE9104_EN'); a.kropka((xn, ye), 'TLE9104_EN')
    dw(a, 'R', 'R5504', (xn, ye), (xn, ye + 2.4), 'TLE9104_EN', 'GND', '15 kΩ', 'R', fs=6.8)
    a.masa((xn, ye + 2.4), gora=True)
    # IN3, IN4 → masa
    xg = P['4'][0] - 1.5
    a.kreska([P['4'], (xg, P['4'][1]), (xg, P['17'][1]), P['17']], 'GND')
    a.kropka((xg, P['17'][1]), 'GND'); a.masa((xg, P['17'][1]))
    a.ax.text(xg - 0.4, P['4'][1], 'IN3, IN4 nieużywane', ha='right', va='center', fontsize=6.5, color='#b45309')
    # IN1: etykieta, ściąganie w dół (przed załamaniem IN2)
    y1 = P['3'][1]
    a.kreska([(xt, y1), P['3']], 'INJ1_IN'); a.zewnetrzna((xt, y1), 'INJ1_IN', '2.2 PC7 (66)', 'left')
    xr1 = xt + 5.0
    a.kropka((xr1, y1), 'INJ1_IN')
    dw(a, 'R', 'R5501', (xr1, y1), (xr1, y1 - 2.2), 'INJ1_IN', 'GND', '4,7 kΩ', 'L', fs=6.8)
    a.masa((xr1, y1 - 2.2))
    # IN2: załamanie w dół, etykieta niżej, ściąganie w dół
    y2 = P['18'][1]; xb = P['18'][0] - 2.5; y2n = y2 - 3.6
    a.kreska([P['18'], (xb, y2), (xb, y2n), (xt, y2n)], 'INJ2_IN'); a.zewnetrzna((xt, y2n), 'INJ2_IN', '2.2 PA8 (69)', 'left')
    xr2 = xt + 5.0
    a.kropka((xr2, y2n), 'INJ2_IN')
    dw(a, 'R', 'R5502', (xr2, y2n), (xr2, y2n - 2.2), 'INJ2_IN', 'GND', '4,7 kΩ', 'L', fs=6.8)
    a.masa((xr2, y2n - 2.2))
    # zasilanie
    for p, s_, ref, txt, k in (('16', 'VDD5', 'C5501', '47 nF', -1), ('15', 'VDD3_3', 'C5502', '47 nF', 1)):
        v = P[p]
        a.kreska([v, (v[0], v[1] + 2.2)], s_); a.zasilanie((v[0], v[1] + 2.2), s_)
        a.kropka((v[0], v[1] + 1.0), s_)
        dw(a, 'C', ref, (v[0] + k * 0.8, v[1] + 1.0), (v[0] + k * 3.2, v[1] + 1.0), s_, 'GND', txt, 'T', fs=6.8)
        a.kreska([(v[0], v[1] + 1.0), (v[0] + k * 0.8, v[1] + 1.0)], s_)
        a.masa((v[0] + k * 3.2, v[1] + 1.0))
    # masa i pad
    for p in ('2', '9', '12', '19', 'EP'):
        a.masa(P[p])
    # wyjścia
    xk = 60.0
    for p, s_, ref, cel, k in (('1', 'INJ1_OUT', 'C5503', '8.1 wtryskiwacz 1 (−)', 1), ('20', 'INJ2_OUT', 'C5504', '8.1 wtryskiwacz 2 (−)', -1)):
        y = P[p][1]
        a.kreska([P[p], (xk, y)], s_); a.zewnetrzna((xk, y), s_, cel, 'right')
        xc = xk - 4.0
        a.kropka((xc, y), s_)
        dw(a, 'C', ref, (xc, y), (xc, y + k * 2.2), s_, 'GND', '22 nF 100 V', 'L', fs=6.8)
        a.masa((xc, y + k * 2.2), gora=(k > 0))
    for p in ('10', '11'):
        a.nc('U5501', p, P[p], 'nieużywany')

    a.tekst((3, 38.0), '[B/C] TLE9104SH: EN = żądanie MCU × KILL_OK2 × ENDRV (5.2), RESN = KILL_EN1 — STOP z obu ścieżek kill wyłącza wtrysk niezależnie '
            'od procesora; wtryskiwacze ≥ 10 Ω, tryb nasycony (scripts/wtrysk.py)', fontsize=6.5, color='#b45309')
    a.uwagi += [
        'Stan bezpieczny (ECU-SAF-016, produkt.md rozdz. 7): EN niski wyłącza wszystkie wyjścia niezależnie od IN i rejestrów — bramka bez zasilania, procesor '
        'w resecie (R5213 na 5.2), KILL_OK2 = STOP albo ENDRV niski. KILL_EN1 = STOP → RESN niski → reset układu (OUT_EN = 0); po zwolnieniu firmware '
        'konfiguruje układ od nowa (DTC-INJ-04). Watchdog SPI 50 ms wyłącza wyjścia przy zawieszeniu procesora.',
        'Wtryskiwacze (ECU-INJ-002, 9.12.2026): wysokoimpedancyjne ≥ 10 Ω, tryb nasycony; niskoimpedancyjne (2–4 Ω, peak-and-hold) poza zakresem. Prąd ≤ 1,65 A '
        '(10 Ω na zimno, 14,4 V); IOC ustawiany przez SPI na 3 A. Energia wyłączenia ≤ 5,4 mJ przy L ≤ 4 mH (EAR 14 mJ; Z57).',
        'Ciepło przy 10 000 obr/min (2T, 2 kanały): ~3,0 W (zacisk 1,8 W + przewodzenie 1,2 W) — pad przez przelotki i izolacyjną podkładkę do płyty Al pod ECU '
        '(obudowa z tworzywa, Z54): złącze ≈ 100 °C typowo, ≈ 132 °C ostrożnie; bez płyty za gorąco.',
        'Pompka oleju 2T (KTM TPI/TBI) poza zakresem — decyzja Pawła 9.12.2026: tylko mieszanka. Kanały 3 i 4 nieużywane: IN3, IN4 do masy, OUT3, OUT4 '
        'niepodłączone (diagnostyka tych kanałów wyłączona w firmware).',
        'PCB: C5501, C5502 przy pinach; pad i piny GND do pola masy z przelotkami pod pad; C5503, C5504 przy złączu; prowadzenie OUT z dala od strefy WN '
        'i od wejść VR (produkt.md 4.4).',
    ]
    U = a.uzasadnij
    for p, t in [('14', 'EN — TLE9104_EN z dzielnika R5503/R5504 (bramka 3 U5201, 5.2).'), ('13', 'RESN — KILL_EN1 (ścieżka 1, logika 3,3 V).'),
                 ('6', 'SI — SPI2_MOSI.'), ('8', 'SCK — SPI2_SCK.'), ('7', 'CSN — TLE9104_CS (PD2).'), ('5', 'SO — SPI2_MISO.'),
                 ('4', 'IN3 — masa (kanał nieużywany).'), ('17', 'IN4 — masa (kanał nieużywany).'),
                 ('3', 'IN1 — INJ1_IN (PC7, HRTIM1_CHF2), R5501 do masy.'), ('18', 'IN2 — INJ2_IN (PA8, HRTIM1_CHA1), R5502 do masy.'),
                 ('1', 'OUT1 — minus wtryskiwacza 1.'), ('20', 'OUT2 — minus wtryskiwacza 2.'), ('10', 'OUT3 — nieużywany.'),
                 ('11', 'OUT4 — nieużywany.'), ('16', 'VDD — VDD5.'), ('15', 'VIO — VDD3_3 (poziom SPI 3,3 V).'),
                 ('2', 'Masa.'), ('9', 'Masa.'), ('12', 'Masa.'), ('19', 'Masa.'), ('EP', 'Pad — masa (karta: niepodłączony wewnętrznie), ciepło do płyty Al.')]:
        U('U5501', p, t)
    for s_, t in [('TLE9104_EN5', 'Zezwolenie z bramki 3 U5201 (5 V).'), ('TLE9104_EN', 'EN po dzielniku (≤ 3,1 V).'),
                  ('KILL_EN1', 'RUN ścieżki 1 (3.2): niski = reset TLE9104.'), ('SPI2_MOSI', 'SPI2 MOSI (wspólna z 7.1).'),
                  ('SPI2_SCK', 'SPI2 SCK (wspólna z 7.1).'), ('SPI2_MISO', 'SPI2 MISO (wspólna z 7.1); SO w stanie wysokiej impedancji przy CSN wysokim.'),
                  ('TLE9104_CS', 'CS TLE9104 (PD2).'), ('INJ1_IN', 'Impuls wtrysku 1 z HRTIM (PC7).'), ('INJ2_IN', 'Impuls wtrysku 2 z HRTIM (PA8).'),
                  ('INJ1_OUT', 'Minus wtryskiwacza 1 (złącze 8.1); plus wtryskiwacza z instalacji motocykla.'),
                  ('INJ2_OUT', 'Minus wtryskiwacza 2 (złącze 8.1).'), ('VDD5', 'Szyna 5 V PMIC.'), ('VDD3_3', 'Szyna 3,3 V.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(s_, t)
    return a
