"""Arkusz 6.2 — USB z izolacją galwaniczną: gniazdo USB-C, ochrona ESD, izolator ISOUSB211-Q1, sygnał obecności kabla.

Decyzje Pawła 12.12.2026: izolacja galwaniczna USB na płytce ECU (izolator TI ISOUSB211-Q1), ochrona ESD ST USBLC6-2SC6Y,
ECU wie, że kabel jest włożony (V1OK izolatora → PC13, sieć USB_DET), USB nie budzi uśpionego ECU (wybudzenie przyciskiem).
Strona laptopa (GND_USB) zasilana z VBUS kabla, bez połączenia z masą ECU. Obliczenia: scripts/usb.py. Źródła w tabeli elementów.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '6.2', 'Komunikacja — USB z izolacją galwaniczną'
REW, DATA = 'E', '2026-12-23'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
SU = 'scripts/usb.py'
TI = 'TI ISOUSB211-Q1 SLLSFW6B (07.2026)'
ST = 'ST USBLC6-2SC6Y Doc ID 023201 Rev 2'


def masa_usb(a, xy, gora=False):
    """Masa strony laptopa (GND_USB) — inny symbol niż masa ECU."""
    a.d.add(elm.GroundChassis().at(xy).theta(180 if gora else 0))
    a._punkt(xy, 'GND_USB')


def c_pion(a, ref, x, y_od, y_do, siec, opis, gnd_usb=True, strona='L'):
    """Kondensator pionowy z sieci do masy (GND_USB albo GND); opis z boku."""
    a.d.add(elm.Capacitor().endpoints((x, y_od), (x, y_do)))
    a.pin(ref, '1', siec, (x, y_od)); a.pin(ref, '2', 'GND_USB' if gnd_usb else 'GND', (x, y_do))
    if gnd_usb:
        masa_usb(a, (x, y_do), gora=y_do > y_od)
    else:
        a.masa((x, y_do), gora=y_do > y_od)
    my = (y_od + y_do) / 2
    if strona == 'L':
        a.ax.text(x - 0.45, my, f'{ref}\n{opis}', ha='right', va='center', fontsize=6.5)
    else:
        a.ax.text(x + 0.45, my, f'{ref}\n{opis}', ha='left', va='center', fontsize=6.5)


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('J6201', 'gniazdo USB-C 2.0, 16 styków, IP67', 'GCT USB4720-03-A (IP67 także bez wtyku, uszczelka LIM fabrycznie) — zatwierdzona przez Pawła 21.12.2026', 'SMT mid-mount, poziome',
      'Numeracja styków wg USB Type-C Rel. 2.x (A1–A12, B1–B12; wersja 16-stykowa bez linii SuperSpeed). produkt.md 2: złącze USB-C '
      'uszczelnione albo z zaślepką IP67. Wybrane gniazdo IP67 (decyzja Pawła 21.12.2026) — obudowa bez zaślepki. Karta GCT: −30…+85 °C — '
      'ODSTĘPSTWO od SYS-ENV-004 (−40 °C) przyjęte przez Pawła 21.12.2026 (gniazdo serwisowe; zamiennik −40 °C: Same Sky UJ20-C-G-MSMT-TR-68). '
      'MSL 6 (PCN GCT): przed lutowaniem rozpływowym wygrzewanie wg karty; dwie blaszki masy na płytce środkowej')
    E('R6201', '5,1 kΩ 1 %', 'do doboru (O-063)', '0603', f'USB Type-C: Rd 5,1 kΩ ±10 % na CC1 (tryb urządzenia) — źródło włącza VBUS po wykryciu Rd ({SU} p. 6)')
    E('R6202', '5,1 kΩ 1 %', 'do doboru (O-063)', '0603', 'jw., CC2 (wtyk odwracalny)')
    E('U6201', 'USBLC6-2SC6Y', 'USBLC6-2SC6Y — zatwierdzony przez Pawła 12.12.2026', 'SOT23-6L',
      f'{ST}: AEC-Q101, Tj −40…+150 °C, 2 linie + VBUS, pojemność 2,5 pF typ., VBR ≥ 6 V, upływ ≤ 150 nA, ISO 10605 15 kV kontakt / '
      '25 kV powietrze. Piny: 1, 6 I/O1; 3, 4 I/O2; 5 VBUS; 2 GND. TME: na stanie (12.12.2026). Nie przeżyje VBUS > 6 V z zasilacza niezgodnego z USB')
    E('C6201', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{TI} 8.2.2: 100 nF przy VBUS gniazda (przepięcia)')
    E('C6202', '4,7 µF 50 V X7R', 'Murata GCM32ER71H475KA55K (AEC-Q200; od 23.12.2026)', '1210',
      f'{TI} 8.2.2: VBUS łącznie ≥ 5 µF; USB 2.0 7.2.4.1: ≤ 10 µF; razem z C6201 i C6203 7,0 µF nominalnie, 5,7–7,7 µF w skrajnych ({SU} p. 3). '
      'Rew. C (21.12.2026): 1210 50 V zamiast 0805 16 V — przy 5 V traci kilka %, nie ~35 % (krok BOM, DC-bias do potwierdzenia krzywą producenta)')
    E('C6203', '2,2 µF 50 V X7R', 'Murata GCM31CR71H225KA55K (AEC-Q200; od 23.12.2026)', '1206', f'{TI} 8.5: ≥ 1 µF przy pinie VBUS1. Rew. C: 2,2 µF 50 V 1206 zamiast 1 µF 16 V 0603 — suma VBUS ≥ 5 µF także przy tolerancji −10 % i DC-bias ({SU} p. 3, Z61)')
    E('U6202', 'ISOUSB211-Q1', 'ISOUSB211DPRQ1 — zatwierdzony przez Pawła 12.12.2026', 'SSOP-28 (DP), 10,3 × 7,5 mm',
      f'{TI}: motoryzacyjny, TA −40…+125 °C; izolacja 5000 V rms, VIOTM 8000 VPK, VIOSM 12800 VPK, CIO 1,2 pF, ±8 kV kontakt przez barierę; '
      'CMTI ≥ 100 kV/µs; LS/FS/HS, odbicie podciągania D+ przez barierę (sterowanie połączeniem z procesora); V1OK = strona 1 zasilona. '
      f'Pobór: strona 1 z VBUS ≤ 15,9 mA, strona 2 z VDD3_3 ≤ 15,9 mA (bez kabla ≤ 9,5 mA) ({SU} p. 2, 4). Dostępność -Q1 u 2 dystrybutorów — krok BOM')
    E('C6204', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{TI} 8.5: 0,1 µF przy V3P3V1 (wyjście LDO 3,3 V strony 1)')
    E('C6205', '2,2 µF 16 V X7R', 'do doboru (O-063)', '0805', f'{TI} 8.5: V1P8V1 — 2 µF + 0,1 µF + 10 nF, najmniejszy najbliżej pinów 4 i 11. Rew. C: 0805 16 V zamiast 0603 10 V — ≥ 2 µF po DC-bias przy 1,8 V')
    E('C6206', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'jw.')
    E('C6207', '10 nF 50 V X7R', 'do doboru (O-063)', '0603', 'jw. (karta zaleca 0402 — 0603 przy montażu ręcznym, tuż przy pinie)')
    E('C6208', '100 nF 16 V X7R', 'do doboru (O-063)', '0603',
      f'{TI} 8.5: 0,1 µF przy V3P3V2. VBUS2, V3P3V2 i VCC2 w jednym węźle VDD3_3 (tryb 3,3 V — LDO zwarte), więc 1 µF dla VBUS2 '
      f'pominięty: szyna VDD3_3 ma limit 1–5 µF (kontrola 6) ({SU} p. 4)')
    E('C6209', '2,2 µF 16 V X7R', 'do doboru (O-063)', '0805', f'{TI} 8.5: V1P8V2 — 2 µF + 0,1 µF + 10 nF, najmniejszy najbliżej pinów 18 i 25. Rew. C: 0805 16 V zamiast 0603 10 V')
    E('C6210', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'jw.')
    E('C6211', '10 nF 50 V X7R', 'do doboru (O-063)', '0603', 'jw.')

    # --- strefa strony laptopa i bariera -------------------------------------------------------
    a.ax.plot([49, 49, 0.4, 0.4, 49, 49], [28.0, 37.2, 37.2, 4.3, 4.3, 6.0], ls=(0, (4, 3)), lw=0.7, color='#2563eb')
    for y0, y1 in ((3.0, 6.0), (28.0, 37.2)):      # bariera poza obrysem izolatora (przechodzi przez jego środek)
        a.ax.plot([49, 49], [y0, y1], ls=(0, (6, 3)), lw=1.1, color='#2563eb')
    a.tekst((1.0, 36.4), 'STRONA LAPTOPA — masa GND_USB (symbol masy obudowy), bez połączenia z masą ECU; zasilanie z VBUS kabla', fontsize=7, color='#2563eb')
    a.tekst((49.4, 3.3), 'bariera izolacyjna 5 kV — odstęp miedzi ≥ 4 mm na wszystkich warstwach', fontsize=7, color='#2563eb')
    a.tekst((50.0, 36.4), 'STRONA ECU — masa GND, zasilanie VDD3_3 (tylko gdy ECU nie śpi)', fontsize=7)

    # --- gniazdo USB-C --------------------------------------------------------------------------
    J = [('A4', 'VBUS'), ('A9', 'VBUS'), ('B4', 'VBUS'), ('B9', 'VBUS'), ('A6', 'D+'), ('B6', 'D+'), ('A7', 'D−'), ('B7', 'D−'),
         ('A5', 'CC1'), ('B5', 'CC2'), ('A8', 'SBU1'), ('B8', 'SBU2'), ('A1', 'GND'), ('A12', 'GND'), ('B1', 'GND'), ('B12', 'GND'),
         ('S', 'SHIELD')]
    Q = a.ic('J6201', 'USB-C', (0.8, 9), (7.2, 19), [(p, n, 'R') for p, n in J], odstep={'L': 1, 'R': 1.1, 'T': 2, 'B': 2})
    XJ = Q['A4'][0] + 1.5
    for grupa, siec in ((('A4', 'A9', 'B4', 'B9'), 'USB_VBUS'), (('A6', 'B6'), 'USB_UDP'), (('A7', 'B7'), 'USB_UDM'),
                        (('A1', 'A12', 'B1', 'B12', 'S'), 'GND_USB')):
        for p in grupa:
            a.pin('J6201', p, siec, Q[p]); a.kreska([Q[p], (XJ, Q[p][1])], siec)
        ys = [Q[p][1] for p in grupa]
        a.kreska([(XJ, max(ys)), (XJ, min(ys))], siec)
        for y in ys[1:-1]:
            a.kropka((XJ, y), siec)
    for p in ('A8', 'B8'):
        a.nc('J6201', p, Q[p], 'NC')

    # --- VBUS: szyna u góry, kondensatory do GND_USB w górę ----------------------------------
    YV = 31.0
    a.kreska([(XJ, Q['A4'][1]), (XJ, YV), (41.5, YV), (41.5, 25.25)], 'USB_VBUS')
    for ref, x, opis in (('C6201', 13.0, '100 nF'), ('C6202', 28.0, '4,7 µF'), ('C6203', 38.5, '2,2 µF')):
        a.kropka((x, YV), 'USB_VBUS')
        c_pion(a, ref, x, YV, YV + 2.4, 'USB_VBUS', opis)
    a.kropka((16.0, YV), 'USB_VBUS')
    a.kreska([(16.0, YV), (16.0, 35.0), (17.5, 35.0)], 'USB_VBUS')
    a.zewnetrzna((17.5, 35.0), 'USB_VBUS', '9.1 dioda serwisowa USB (strona laptopa)', 'right')

    # --- CC: Rd 5,1 kΩ do GND_USB -----------------------------------------------------------------
    for p, siec, ref, x in (('A5', 'USB_CC1', 'R6201', 17.0), ('B5', 'USB_CC2', 'R6202', 12.8)):
        x0, y0 = Q[p]
        a.pin('J6201', p, siec, (x0, y0))
        a.kreska([(x0, y0), (x, y0)], siec)
        a.d.add(elm.Resistor().endpoints((x, y0), (x, y0 - 3.0)))
        a.pin(ref, '1', siec, (x, y0)); a.pin(ref, '2', 'GND_USB', (x, y0 - 3.0))
        a.ax.text(x + 0.5, y0 - 1.5, f'{ref}\n5,1 kΩ', ha='left', va='center', fontsize=7)
        masa_usb(a, (x, y0 - 3.0))

    # --- masa gniazda: etykieta do 9.1 -------------------------------------------------------------
    ys = Q['S'][1]
    a.kreska([(XJ, ys), (XJ, ys - 1.4)], 'GND_USB'); masa_usb(a, (XJ, ys - 1.4))
    a.kropka((XJ, ys), 'GND_USB')
    a.kreska([(XJ, ys), (13.5, ys)], 'GND_USB')
    a.zewnetrzna((13.5, ys), 'GND_USB', '9.1 powrót diody USB', 'right')

    # --- ESD: USBLC6-2SC6Y na D+, D− i VBUS ------------------------------------------------------
    yp, ym = Q['A6'][1], Q['A7'][1]
    S = a.ic('U6201', 'USBLC6-2SC6Y', (19.5, ym - 1.2), (7, yp - ym + 2.4),
             [('1', 'I/O1', 'L'), ('3', 'I/O2', 'L'), ('6', 'I/O1', 'R'), ('4', 'I/O2', 'R'), ('5', 'VBUS', 'T'), ('2', 'GND', 'B')],
             odstep={'L': yp - ym, 'R': yp - ym, 'T': 2, 'B': 2})
    for p, siec in (('1', 'USB_UDP'), ('6', 'USB_UDP'), ('3', 'USB_UDM'), ('4', 'USB_UDM'), ('5', 'USB_VBUS'), ('2', 'GND_USB')):
        a.pin('U6201', p, siec, S[p])
    a.kreska([(XJ, yp), (S['1'][0], yp)], 'USB_UDP')
    a.kreska([(XJ, ym), (S['3'][0], ym)], 'USB_UDM')
    a.kreska([S['5'], (S['5'][0], YV)], 'USB_VBUS'); a.kropka((S['5'][0], YV), 'USB_VBUS')
    a.kreska([S['2'], (S['2'][0], S['2'][1] - 0.6)], 'GND_USB'); masa_usb(a, (S['2'][0], S['2'][1] - 0.6))

    # --- izolator ISOUSB211-Q1 ---------------------------------------------------------------------
    L = [('1', 'VBUS1'), ('5', 'VCC1'), ('2', 'V3P3V1'), ('13', 'CDPENZ1'), ('4', 'V1P8V1'), ('11', 'V1P8V1'), ('6', 'V2OK'), ('14', 'NC'),
         ('9', 'EQ10'), ('10', 'EQ11'), ('3', 'GND1'), ('12', 'GND1'), ('8', 'UD+'), ('7', 'UD−')]
    R = [('28', 'VBUS2'), ('27', 'V3P3V2'), ('24', 'VCC2'), ('16', 'CDPENZ2'), ('25', 'V1P8V2'), ('18', 'V1P8V2'), ('15', 'NC'),
         ('20', 'EQ20'), ('19', 'EQ21'), ('17', 'GND2'), ('26', 'GND2'), ('23', 'V1OK'), ('21', 'DD+'), ('22', 'DD−')]
    P = a.ic('U6202', 'ISOUSB211-Q1', (44, 6), (10, 22), [(p, n, 'L') for p, n in L] + [(p, n, 'R') for p, n in R],
             odstep={'L': 1.5, 'R': 1.5, 'T': 2, 'B': 2})
    XL, XR = 41.5, 56.5

    def grupa(piny, siec, x):
        for p in piny:
            a.pin('U6202', p, siec, P[p]); a.kreska([P[p], (x, P[p][1])], siec)
        ys_ = [P[p][1] for p in piny]
        a.kreska([(x, max(ys_)), (x, min(ys_))], siec)
        for y in ys_[1:-1]:
            a.kropka((x, y), siec)

    # strona 1
    grupa(('1', '5'), 'USB_VBUS', XL)
    a.kropka((XL, P['1'][1]), 'USB_VBUS')
    grupa(('2', '13'), 'USB_V3P3V1', XL)
    a.kropka((XL, P['2'][1]), 'USB_V3P3V1')
    a.dwojnik('C', 'C6204', (XL, P['2'][1]), (38.5, P['2'][1]), 'USB_V3P3V1', 'GND_USB', '100 nF')
    masa_usb(a, (38.5, P['2'][1]))
    grupa(('4', '11'), 'USB_V1P8V1', XL)
    y18 = P['11'][1]
    a.kreska([(XL, y18), (35.0, y18)], 'USB_V1P8V1')
    for ref, x, opis in (('C6207', 39.8, '10 nF'), ('C6206', 37.4, '100 nF'), ('C6205', 35.0, '2,2 µF')):
        if x != 35.0:
            a.kropka((x, y18), 'USB_V1P8V1')
        c_pion(a, ref, x, y18, y18 - 2.2, 'USB_V1P8V1', opis)
    a.nc('U6202', '6', P['6'], 'NC', strona='left')
    a.nc('U6202', '14', P['14'], 'NC', strona='left')
    grupa(('9', '10', '3', '12'), 'GND_USB', XL)
    a.kreska([(XL, P['3'][1]), (39.5, P['3'][1])], 'GND_USB'); masa_usb(a, (39.5, P['3'][1]))
    # linie danych od ESD do izolatora
    xm, xp = 30.0, 31.5
    a.kreska([S['6'], (xp, S['6'][1]), (xp, P['8'][1]), P['8']], 'USB_UDP'); a.pin('U6202', '8', 'USB_UDP', P['8'])
    a.kreska([S['4'], (xm, S['4'][1]), (xm, P['7'][1]), P['7']], 'USB_UDM'); a.pin('U6202', '7', 'USB_UDM', P['7'])

    # strona 2
    grupa(('28', '27', '24', '16'), 'VDD3_3', XR)
    a.kreska([(XR, P['28'][1]), (XR, 29.5)], 'VDD3_3'); a.zasilanie((XR, 29.5), 'VDD3_3')
    a.kropka((XR, P['28'][1]), 'VDD3_3')
    a.dwojnik('C', 'C6208', (XR, P['27'][1]), (59.5, P['27'][1]), 'VDD3_3', 'GND', '100 nF')
    a.masa((59.5, P['27'][1]))
    grupa(('25', '18'), 'USB_V1P8V2', XR)
    y28 = P['18'][1]
    a.kreska([(XR, y28), (63.6, y28)], 'USB_V1P8V2')
    for ref, x, opis in (('C6211', 58.2, '10 nF'), ('C6210', 60.9, '100 nF'), ('C6209', 63.6, '2,2 µF')):
        if x != 63.6:
            a.kropka((x, y28), 'USB_V1P8V2')
        c_pion(a, ref, x, y28, y28 - 2.2, 'USB_V1P8V2', opis, gnd_usb=False, strona='R')
    a.nc('U6202', '15', P['15'], 'NC')
    grupa(('20', '19', '17', '26'), 'GND', XR)
    a.kreska([(XR, P['17'][1]), (58.5, P['17'][1])], 'GND'); a.masa((58.5, P['17'][1]))
    for p, siec, cel in (('23', 'USB_DET', '2.2 PC13 (7)'), ('21', 'USB_DP', '2.2 PA12 (73)'), ('22', 'USB_DM', '2.2 PA11 (72)')):
        a.pin('U6202', p, siec, P[p]); a.kreska([P[p], (66.0, P[p][1])], siec)
        a.zewnetrzna((66.0, P[p][1]), siec, cel, 'right')

    a.uwagi += [
        'Izolacja galwaniczna USB (decyzja Pawła 12.12.2026): masa laptopa (GND_USB) nie łączy się z masą motocykla — prąd z ładowarki laptopa '
        'nie płynie kablem USB, a skoki masy przy zapłonie przenosi bariera (CMTI ≥ 100 kV/µs). Bez kondensatora mostkującego masy: izolator ma ±8 kV kontakt przez barierę.',
        'USB nie budzi uśpionego ECU (decyzja Pawła 12.12.2026): przed podłączeniem ECU budzi się przyciskiem na kierownicy albo krótkim START; '
        'aplikacja to podpowiada. Gdy ECU śpi, strona 2 izolatora nie ma zasilania — z akumulatora nic nie płynie (bilans uśpienia bez zmian).',
        'USB_DET (PC13) = V1OK: stan wysoki = strona laptopa zasilona z VBUS, czyli kabel włożony do włączonego portu. Firmware czyta USB_DET '
        'najwcześniej 10 ms po starcie (start izolatora ≤ 8 ms) i włącza podciąganie D+ procesora tylko przy USB_DET wysokim; izolator odbija '
        'podciąganie na stronę laptopa, więc procesor decyduje, kiedy ECU zgłasza się laptopowi. PC13: zbocze tylko przy włożeniu/wyjęciu kabla i starcie ECU (errata LSE).',
        'D+/D− bez rezystorów szeregowych — zakończenie w izolatorze (FS 28–44 Ω). EQ na masę (korekcja tylko dla HS), CDPENZ wysoko (CDP wyłączone), '
        'V2OK i NC wolne. Dioda serwisowa USB (9.1) po stronie laptopa: z USB_VBUS do GND_USB.',
        'PCB: wyspa GND_USB (gniazdo, U6201, C6201–C6207) oddzielona od reszty miedzi ≥ 4 mm na wszystkich warstwach, nic pod izolatorem w poprzek bariery; '
        'U6201 przy gnieździe; D+/D− jako para 90 Ω różnicowo; kondensatory przy pinach, najmniejszy najbliżej. Obudowa gniazda do GND_USB.',
        f'Obliczenia: {SU} (VBUS ≥ 4,25 V, pobór z laptopa ≤ 17 mA, pojemność VBUS 5,8 µF, obciążenie VDD3_3 ≤ 15,9 mA, poziomy V1OK wobec PC13, ESD).',
    ]
    U = a.uzasadnij
    for p in ('A4', 'A9', 'B4', 'B9'):
        U('J6201', p, 'VBUS kabla — zasila stronę laptopa izolatora (VBUS1, VCC1) i diodę serwisową USB; wszystkie styki VBUS razem.')
    for p in ('A6', 'B6'):
        U('J6201', p, 'D+ — oba styki razem (wtyk odwracalny), do ESD i UD+ izolatora.')
    for p in ('A7', 'B7'):
        U('J6201', p, 'D− — oba styki razem (wtyk odwracalny), do ESD i UD− izolatora.')
    U('J6201', 'A5', 'CC1 — Rd 5,1 kΩ do GND_USB: ECU jest urządzeniem, laptop włącza VBUS po wykryciu Rd.')
    U('J6201', 'B5', 'CC2 — Rd 5,1 kΩ do GND_USB (druga orientacja wtyku).')
    U('J6201', 'A8', 'SBU1 — nieużywane w USB 2.0.'); U('J6201', 'B8', 'SBU2 — nieużywane w USB 2.0.')
    for p in ('A1', 'A12', 'B1', 'B12'):
        U('J6201', p, 'Masa kabla = GND_USB (strona laptopa), nie masa ECU.')
    U('J6201', 'S', 'Obudowa gniazda do GND_USB — wyładowania z obudowy wracają do masy laptopa, nie przez barierę.')
    U('U6201', '1', 'D+ od gniazda (I/O1, przelotowo z pinem 6).'); U('U6201', '6', 'D+ do izolatora (I/O1).')
    U('U6201', '3', 'D− od gniazda (I/O2, przelotowo z pinem 4).'); U('U6201', '4', 'D− do izolatora (I/O2).')
    U('U6201', '5', 'VBUS — szyna diod sterujących i ochrona VBUS (karta: VBUS do linii zasilania USB).')
    U('U6201', '2', 'Masa ochrony = GND_USB, przy gnieździe — wyładowanie nie przechodzi przez barierę.')
    U('U6202', '1', 'VBUS1 z kabla 4,25–5,5 V — wewnętrzne LDO 3,3 V strony 1; 2,2 µF przy pinie (karta: ≥ 1 µF).')
    U('U6202', '5', 'VCC1 z VBUS (2,4–5,5 V) — wewnętrzne LDO 1,8 V strony 1; w FS ≤ 0,55 mA.')
    U('U6202', '2', 'V3P3V1 — wyjście LDO 3,3 V strony 1, 0,1 µF.')
    U('U6202', '13', 'CDPENZ1 wysoko (V3P3V1) — bez ogłaszania CDP na stronie laptopa.')
    U('U6202', '4', 'V1P8V1 — wyjście LDO 1,8 V strony 1, połączone z pinem 11; 2 µF + 0,1 µF + 10 nF.')
    U('U6202', '11', 'V1P8V1 — drugi pin, połączony z pinem 4 (karta).')
    U('U6202', '6', 'V2OK (strona 1) — nieużywane, wyjście wolne.')
    U('U6202', '14', 'NC — wolny (karta: wolny albo V3P3V1).')
    U('U6202', '9', 'EQ10 na GND_USB — bez korekcji (tylko HS; ECU pracuje w FS, krótkie ścieżki).')
    U('U6202', '10', 'EQ11 na GND_USB — jw.')
    U('U6202', '3', 'GND1 = GND_USB.'); U('U6202', '12', 'GND1 = GND_USB.')
    U('U6202', '8', 'UD+ — strona laptopa, przez U6201 do gniazda.'); U('U6202', '7', 'UD− — strona laptopa, przez U6201 do gniazda.')
    U('U6202', '28', 'VBUS2 = VDD3_3 (tryb 3,3 V: VBUS2 zwarte z V3P3V2, LDO pominięte).')
    U('U6202', '27', 'V3P3V2 = VDD3_3, 0,1 µF przy pinie (C6208).')
    U('U6202', '24', 'VCC2 z VDD3_3 (2,4–5,5 V) — wewnętrzne LDO 1,8 V strony 2.')
    U('U6202', '16', 'CDPENZ2 wysoko (VDD3_3) — bez ogłaszania CDP do procesora.')
    U('U6202', '25', 'V1P8V2 — wyjście LDO 1,8 V strony 2, połączone z pinem 18; 2 µF + 0,1 µF + 10 nF.')
    U('U6202', '18', 'V1P8V2 — drugi pin, połączony z pinem 25 (karta).')
    U('U6202', '15', 'NC — wolny (karta: wolny albo V3P3V2).')
    U('U6202', '20', 'EQ20 na GND — bez korekcji (tylko HS).'); U('U6202', '19', 'EQ21 na GND — jw.')
    U('U6202', '17', 'GND2 = masa ECU.'); U('U6202', '26', 'GND2 = masa ECU.')
    U('U6202', '23', 'V1OK → PC13 (USB_DET): wysoki = strona laptopa zasilona = kabel włożony (decyzja Pawła 12.12.2026).')
    U('U6202', '21', 'DD+ → PA12 (USB_DP) wprost; podciąganie D+ w procesorze (odbijane na stronę laptopa).')
    U('U6202', '22', 'DD− → PA11 (USB_DM) wprost.')
    a.uzasadnij_siec('USB_VBUS', 'VBUS kabla (strona laptopa): zasila stronę 1 izolatora i diodę serwisową USB; 5,8 µF łącznie (≤ 10 µF wg USB 2.0).')
    a.uzasadnij_siec('GND_USB', 'Masa strony laptopa — odizolowana od GND (bariera U6202).')
    a.uzasadnij_siec('USB_DET', 'Obecność kabla USB (V1OK izolatora) do PC13.')
    a.uzasadnij_siec('VDD3_3', 'Szyna 3,3 V z PMIC (arkusz 1.2) — strona 2 izolatora, tylko gdy ECU nie śpi.')
    a.uzasadnij_siec('GND', 'Masa ECU.')
    return a
