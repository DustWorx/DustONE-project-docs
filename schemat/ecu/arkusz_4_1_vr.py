"""Arkusz 4.1 — Wejście wału: VR (MAX9926, oba kanały) i Hall [opcja].

Decyzje Pawła 2.12.2026: oba kanały MAX9926 z przeciwną polaryzacją (kanał 1 — płat krawędzi natarcia → PC6,
kanał 2 — płat krawędzi spływu → PB5; w wariancie A liczy TIM3_CH1 i CH2 — decyzja Pawła 30.12.2026, w B/C HRTIM1_EEV10 i EEV6); wybór VR/Hall zworką lutowaną (rezystory 0 Ω, obsadzenie wariantowe);
ECU-SEN-001 0,1–100 V. Rew. C (decyzja Pawła 20.12.2026): Hall [opcja] na tym samym pinie złącza co VR+ (VR_A) — ścieżki
rozdzielone obsadzeniem (wariant VR: ścieżka Halla nieobsadzona; wariant Hall: R4101 nieobsadzony), C4110 usunięty (rolę pełni C4101). Obliczenia: scripts/wejscie_vr.py.
Rew. E (decyzja Pawła 29.12.2026): R4109 1 kΩ w miejsce C4103 100 pF — te same pola lutownicze, miedź bez zmian.
Rew. F (decyzja Pawła 31.12.2026): koniec wypustu (kanał 2) ze stałym progiem ok. 4 V na przewodzie — tryb B z dzielnika R4114–R4116.
Powód: przy rozruszniku koło drży i czujnik daje w wypuście do 2,2 V, a próg własny układu po 45–140 ms spada do minimum
(obrót trwa ok. 110 ms). Symulacja na pomiarach z 30.12.2026: bez progu 24 ze 100 iskier za wcześnie, z progiem 0 ze 124.
Źródła: ADI MAX9924–MAX9927 19-4283 Rev 5 (s. 2 wartości graniczne, s. 3 charakterystyki, s. 4 zakres EXT i BIAS, s. 7 piny,
s. 12 tab. 1 tryby, s. 13–14 progi, filtr wejściowy, odsprzęganie; s. 15–16 rys. 2 i 4); ADI MAX9926U EV kit (2 × 4,99 kΩ na wejście); Nexperia BC847x-Q;
onsemi SBAS116LT1G (BAS116LT1/D) — jak arkusz 1.3; ST STM32_open_pin_data (PC6 = TIM3_CH1 / HRTIM1_EEV10,
PB5 = TIM3_CH2 / HRTIM1_EEV6); ST RM0440.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '4.1', 'Wejście wału — VR (MAX9926) i Hall [opcja]'
REW, DATA = 'F', '2026-12-31'
STATUS = 'DO PRZEGLĄDU — stały próg końca wypustu 4 V'
MAX = 'ADI MAX9924–MAX9927 19-4283 Rev 5'
SKR = 'scripts/wejscie_vr.py'


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('U4101', 'MAX9926UAEE/V+', 'MAX9926UAEE/V+ (decyzja Pawła 25.11.2026, O-033)', 'QSOP-16',
      f'{MAX}: piny s. 7; tryby tab. 1 s. 12: kanał 1 — A1 (ZERO_EN = INT_THRS1 = VCC, próg = 1/3 poprzedniego szczytu), kanał 2 — B (INT_THRS2 = GND, próg stały z EXT2); '
      'oba z odniesieniem z zewnątrz (BIAS1, BIAS2 = VR_BIAS); VCC 4,5–5,5 V, 4,7 mA typ., 10 mA maks. (s. 2); wejścia ±40 mA (s. 2)')
    for r in ('R4101', 'R4102', 'R4103', 'R4104'):
        E(r, '10 kΩ 0,1 % 0,25 W ≥ 200 V', 'cienkowarstwowy — numer w O-063', '1206',
          f'{MAX} s. 14: rezystor szeregowy 10 kΩ ogranicza prąd diod ESD przy sygnale > VCC; EV kit: 2 × 4,99 kΩ na wejście. '
          f'Dwa w szeregu na przewód, z R4109 tworzą dzielnik: przy 200 V ≤ 49 V i ≤ 0,24 W impulsowo na rezystor ({SKR}). '
          '0,1 % — tłumienie zakłóceń wspólnych (masa silnika)'
          + ('. W wariancie Hall [opcja] nieobsadzony — odcina MAX9926 od linii Halla na wspólnym pinie VR+ (decyzja Pawła 20.12.2026)'
             if r == 'R4101' else ''))
    for r in ('C4101', 'C4102'):
        E(r, '4,7 nF 630 V C0G', 'do doboru (O-063)', '1206',
          'ESD na przewodzie czujnika (IEC 61000-4-2, 8 kV, 150 pF): 8 kV × 150 pF / 4,7 nF = 255 V < 630 V; '
          'z czujnikiem 88 Ω bez wpływu na sygnał; para dopasowana (C0G ±5 %)'
          + ('. Obsadzony w obu wariantach — w wariancie Hall [opcja] chroni linię Halla na wspólnym pinie (zastępuje dawny C4110, 20.12.2026)'
             if r == 'C4101' else ''))
    E('R4109', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603',
      f'Dzielnik sygnału czujnika ok. 1:41 między pinami układu (decyzja Pawła 29.12.2026; do rew. D kondensator C4103 100 pF). '
      f'Bez niego układ nasyca się od ok. 3–6 V, a Beta daje do 39 V: próg 1/3 szczytu liczy się wtedy od uciętego sygnału i miejsce zbocza zależy od obrotów. '
      f'Z nim nasycenie od ok. 103 V, próg minimalny kanału 1 na przewodzie 0,17 / 0,63 / 1,27 V (4 / 15 / 30 mV), przy 200 V piny 0,04…4,87 V i brak prądu do VDD5 — {SKR}. '
      '24 mW przy 200 V. Dla innego czujnika (B/C) wartość dobiera się do jego amplitudy')
    E('C4104', '10 nF 50 V X7R', 'do doboru (O-063)', '0603', f'{MAX} s. 14: 10 nF najbliżej pinów VCC i GND')
    E('C4105', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{MAX} s. 14: 0,1 µF równolegle')
    E('C4106', '1 µF 16 V X7R', 'do doboru (O-063)', '0805',
      f'{MAX} s. 14: 1 µF równolegle; suma na VDD5 po arkuszu 4.1 = 3,51 µF w granicy 1–5 µF (karta PMIC 4.5)')
    for r in ('R4114', 'R4116'):
        E(r, '4,7 kΩ 1 %', 'do doboru (O-063)', '0603',
          'Dzielnik 4,7 k / 180 / 4,7 k z VDD5: środek zasilania (2,45 V) dla BIAS1 i BIAS2 oraz próg końca wypustu dla EXT2. 0,52 mA. '
          f'{MAX} s. 4: BIAS ≤ 1 µA, EXT ≤ 10 µA — przesunięcie progu ≤ 0,9 mV')
    E('R4115', '180 Ω 1 %', 'do doboru (O-063)', '0603',
      f'Próg końca wypustu: EXT2 − BIAS2 = 94 mV, czyli 3,9 V na przewodzie czujnika (3,4–4,6 V w skrajnościach) — {SKR}. '
      'Pomiar 30.12.2026: drżenie koła przy rozruszniku ≤ 2,2 V, prawdziwy koniec zwykle 8–13 V. Dla innego czujnika (B/C) wartość dobiera się do jego sygnału')
    E('C4107', '10 µF 10 V X7R', 'do doboru (O-063)', '0805',
      f'{MAX} s. 7 i 13: BIAS odsprzęgnięty 10 µF + 0,1 µF. Ładuje się przez 2,35 kΩ: 0,1 s po włączeniu VDD5 próg jest gotowy (wcześniej wyższy — brak iskry)')
    E('C4108', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'{MAX} s. 7 i 13: 0,1 µF równolegle, najbliżej pinów 3 i 6')
    E('R4105', '1,0 kΩ 1 % 0,125 W', 'do doboru (O-063)', '0805',
      f'Stałe obciążenie VDD5 5 mA. Od rew. E sygnał do 200 V nie wpycha prądu do VDD5; rezystor chroni szynę już tylko przy przerwie R4109 (4,8 mA przy 200 V, {SKR}). '
      'VDD5 to stabilizator liniowy — nie pobiera prądu; bez obciążenia szyna mogłaby dojść do progu przepięcia PMIC '
      '(5,20–5,45 V) i zdjąć ENDRV. 25 mW')
    E('R4106', '0 Ω', 'do doboru (O-063)', '0603',
      '[VR — A, B, C] obsadzony: VR → CRANK_SIG. Zworka lutowana zamiast kołków (decyzja Pawła 2.12.2026 — wibracje); nieobsadzony tylko z czujnikiem Halla [opcja]')
    E('R4107', '2,2 kΩ 1 %', 'do doboru (O-063)', '0603',
      f'Podciągnięcie wyjścia z otwartym drenem do 3,3 V ({MAX} s. 7; warunki pomiaru s. 2: 1 kΩ). 1,5 mA, VOL ≤ 0,2 V; '
      'narastanie ok. 50 ns przy 20 pF. Wspólne dla VR i Halla')
    E('R4108', '2,2 kΩ 1 %', 'do doboru (O-063)', '0603', 'jw. dla COUT2 (CRANK_SIG2)')
    # --- ścieżka Halla [opcja] — na pinie VR+ (VR_A), od 20.12.2026 ---
    E('R4110', '2,2 kΩ 1 % 0,125 W', 'do doboru (O-063)', '0805',
      '[opcja, czujnik z otwartym kolektorem] podciągnięcie do zasilania czujnika VSOUT1 („konfigurowalny rezystor podciągający”, '
      'produkt.md 2.4); dla wyjścia push-pull nieobsadzony. Przy zwartym wyjściu 2 mA, 9 mW. Wisi na linii VR_A — w wariancie VR '
      'nieobsadzony (nie polaryzuje pick-upu)')
    E('D4110', 'SBAS116L', 'onsemi SBAS116LT1G (AEC-Q101) — jak D1301', 'SOT23',
      '[opcja] Blokuje wpływ prądu z przewodu do VSOUT1 przy zwarciu do akumulatora (35 V, ECU-SEN-002): bez diody 14 mA i 0,4 W w R4110. '
      'onsemi SBAS116LT1G: 75 V; VF ≤ 0,9 V przy 1 mA → poziom wysoki ≥ 3,9 V ≥ 3,5 V')
    E('R4111', '22 kΩ 1 % 0,125 W', 'do doboru (O-063)', '0805',
      f'[opcja] Dzielnik bazy 22 k / 10 k: próg 1,28–2,83 V w −40…+125 °C, w oknie ECU-SEN-002 (niski ≤ 1,0 V, wysoki ≥ 3,5 V) — {SKR}; '
      'przy ±35 V na przewodzie 1,55 mA, 56 mW. Wejście z linii VR_A — w wariancie VR nieobsadzony (linia VR do 200 V nie trafia na ścieżkę Halla)')
    E('R4112', '10 kΩ 1 %', 'do doboru (O-063)', '0603', f'[opcja] dolny rezystor dzielnika bazy — {SKR}')
    E('C4111', '100 pF 50 V C0G', 'do doboru (O-063)', '0603',
      '[opcja] Filtr wejścia: τ = (22 k ∥ 10 k) × 100 pF = 0,7 µs (0,04° przy 10 000 obr/min)')
    E('D4111', 'SBAS116L', 'onsemi SBAS116LT1G (AEC-Q101) — jak D1301', 'SOT23',
      '[opcja] Ogranicza ujemne napięcie baza–emiter do ok. −0,9 V przy ujemnym napięciu na przewodzie (VEBO tranzystora 6 V; '
      'bez diody przy −35 V: −11 V)')
    E('Q4110', 'BC847B-Q', 'BC847B-Q (AEC-Q101) — numer w O-063', 'SOT23',
      'Nexperia BC847x-Q: VCEO 45 V, IC 100 mA; VBE 580–700 mV przy 2 mA, −2 mV/K; hFE (B) 200–450 przy 2 mA; '
      'piny SOT23: 1 B, 2 E, 3 C. Kolektor otwarty na CRANK_SIG (podciągnięcie R4107) — sygnał Halla odwrócony (firmware)')
    E('R4113', '0 Ω', 'do doboru (O-063)', '0603', '[opcja] obsadzony tylko z czujnikiem Halla: Hall → CRANK_SIG; w A, B i C nieobsadzony (zworka lutowana, decyzja Pawła 2.12.2026)')

    # ======================= MAX9926 =======================
    P = a.ic('U4101', 'MAX9926', (40, 16), (15, 12), [
        ('16', 'IN1+', 'L'), ('15', 'IN1−', 'L'), ('9', 'IN2+', 'L'), ('10', 'IN2−', 'L'),
        ('4', 'COUT1', 'R'), ('5', 'COUT2', 'R'), ('12', 'DIRN', 'R'), ('2', 'EXT1', 'R'),
        ('14', 'VCC', 'T'), ('13', 'ZERO_EN', 'T'), ('1', 'INT_THRS1', 'T'),
        ('11', 'GND', 'B'), ('8', 'INT_THRS2', 'B'), ('3', 'BIAS1', 'B'), ('6', 'BIAS2', 'B'), ('7', 'EXT2', 'B'),
    ], odstep={'L': 2.0, 'R': 1.5, 'T': 3.0, 'B': 3.2})

    # --- wejścia VR: złącze → C do masy → 2 × 10 kΩ → węzeł przy układzie ---
    YA, YB = 27.0, 18.0
    for siec_z, siec_m, siec_n, y, rc, r1, r2, kolor, pin_z in [('VR_A', 'VR_A_M', 'VR_A_N', YA, 'C4101', 'R4101', 'R4102', 'zielony', '12'),
                                                                ('VR_B', 'VR_B_M', 'VR_B_N', YB, 'C4102', 'R4103', 'R4104', 'czerwony', '23')]:
        a.zewnetrzna((15, y), siec_z, f'8.1 ({pin_z}) pick-up, Beta: {kolor}', 'left')
        a.kreska([(15, y), (17, y)], siec_z)
        a.kropka((17, y), siec_z)
        a.dwojnik('C', rc, (17, y), (17, y - 2.5), siec_z, 'GND', '4,7 nF', strona='left')
        a.masa((17, y - 2.5))
        a.dwojnik('R', r1, (17, y), (21, y), siec_z, siec_m, '10 kΩ')
        a.dwojnik('R', r2, (21, y), (25, y), siec_m, siec_n, '10 kΩ')
        a.kreska([(25, y), (29, y)], siec_n)
    a.kropka((29, YA), 'VR_A_N'); a.kropka((29, YB), 'VR_B_N')
    a.dwojnik('R', 'R4109', (29, YA), (29, YB), 'VR_A_N', 'VR_B_N', '1,0 kΩ', strona='left')
    # szyny: VR_A_N na x=36, VR_B_N na x=37,5; kanał 1: IN1+ = A, IN1− = B; kanał 2: IN2+ = B, IN2− = A
    XA, XB = 36.0, 37.5
    ys = {p: P[p][1] for p in ('16', '15', '9', '10')}
    a.kreska([(29, YA), (XA, YA), (XA, ys['10'])], 'VR_A_N')
    a.kreska([(29, YB), (XB, YB)], 'VR_B_N')
    a.kreska([(XB, YB), (XB, ys['15'])], 'VR_B_N')
    a.kreska([(XB, YB), (XB, ys['9'])], 'VR_B_N')
    for pin, siec, xb in [('16', 'VR_A_N', XA), ('15', 'VR_B_N', XB), ('9', 'VR_B_N', XB), ('10', 'VR_A_N', XA)]:
        x, y = P[pin]
        a.pin('U4101', pin, siec, (x, y))
        a.kreska([(xb, y), (x, y)], siec)
        a.kropka((xb, y), siec)
    a.kropka((XB, YB), 'VR_B_N')

    # --- zasilanie i odsprzęganie, stałe obciążenie VDD5 ---
    x, y = P['14']
    a.pin('U4101', '14', 'VDD5', (x, y))
    a.kreska([(x, y), (x, 35)], 'VDD5')
    a.zasilanie((x, 35), 'VDD5')
    a.kropka((x, 33.5), 'VDD5')
    a.kreska([(x, 33.5), (x - 10, 33.5)], 'VDD5')
    for i, (ref, opis) in enumerate([('C4104', '10 nF'), ('C4105', '100 nF'), ('C4106', '1 µF'), ('R4105', '1,0 kΩ')]):
        xx = x - 2.5 * (i + 1)
        if i < 3:
            a.kropka((xx, 33.5), 'VDD5')
        a.dwojnik('R' if ref.startswith('R') else 'C', ref, (xx, 33.5), (xx, 31), 'VDD5', 'GND', opis, strona='left')
        a.masa((xx, 31))
    a.tekst((x - 12, 36.6), 'R4105: stałe obciążenie VDD5 5 mA (przy przerwie R4109 i 200 V z wejść VR do 4,8 mA)', fontsize=6.5, color='#b45309')

    # --- tryby: ZERO_EN i INT_THRS1 do VDD5, INT_THRS2 do masy (kanał 1 — A1, kanał 2 — B) ---
    xv = x
    for pin in ('13', '1'):
        x, y = P[pin]
        a.pin('U4101', pin, 'VDD5', (x, y))
        a.kreska([(x, y), (x, 33.5)], 'VDD5')
        if pin == '13':
            a.kropka((x, 33.5), 'VDD5')
    a.kreska([(xv, 33.5), (P['1'][0], 33.5)], 'VDD5')
    x11, y = P['11']
    x8 = P['8'][0]
    a.pin('U4101', '11', 'GND', (x11, y)); a.pin('U4101', '8', 'GND', (x8, y))
    a.kreska([(x8, y), (x8, y - 0.7), (x11, y - 0.7)], 'GND')
    a.kreska([(x11, y), (x11, y - 0.7)], 'GND')
    a.kropka((x11, y - 0.7), 'GND')
    a.kreska([(x11, y - 0.7), (x11, y - 1.4)], 'GND')
    a.masa((x11, y - 1.4))

    # --- odniesienie VR_BIAS i stały próg końca wypustu VR_THR ---
    YD = 13.2
    x3, x6, x7 = P['3'][0], P['6'][0], P['7'][0]
    for pin, xx in (('3', x3), ('6', x6)):
        a.pin('U4101', pin, 'VR_BIAS', (xx, y))
        a.kreska([(xx, y), (xx, YD)], 'VR_BIAS')
        a.kropka((xx, YD), 'VR_BIAS')
    a.kreska([(x8, YD), (x3, YD)], 'VR_BIAS')
    a.kreska([(x3, YD), (x6, YD)], 'VR_BIAS')
    a.dwojnik('C', 'C4108', (x8, YD), (x8, YD - 2.5), 'VR_BIAS', 'GND', '100 nF', strona='left'); a.masa((x8, YD - 2.5))
    a.dwojnik('C', 'C4107', (x3, YD), (x3, YD - 2.5), 'VR_BIAS', 'GND', '10 µF', strona='left'); a.masa((x3, YD - 2.5))
    a.dwojnik('R', 'R4116', (x6, YD), (x6, YD - 2.5), 'VR_BIAS', 'GND', '4,7 kΩ', strona='left'); a.masa((x6, YD - 2.5))
    a.pin('U4101', '7', 'VR_THR', (x7, y))
    a.kreska([(x7, y), (x7, YD)], 'VR_THR')
    a.kropka((x7, YD), 'VR_THR')
    a.dwojnik('R', 'R4115', (x6, YD), (x7, YD), 'VR_BIAS', 'VR_THR', '180 Ω')
    a.dwojnik('R', 'R4114', (x7, YD), (x7 + 3.6, YD), 'VR_THR', 'VDD5', '4,7 kΩ', strona='left')
    a.zasilanie((x7 + 3.6, YD), 'VDD5')
    a.tekst((x7 + 0.4, YD - 3.0), 'próg końca wypustu:\n94 mV = 3,9 V\nna przewodzie', fontsize=6.5, color='#b45309')

    # --- wyjścia ---
    for pin, opis in [('12', 'nieużywany'), ('2', 'wolny (tryb A1)')]:
        a.nc('U4101', pin, P[pin], opis)
    x1, y1 = P['4']
    XN = x1 + 5
    a.pin('U4101', '4', 'COUT1', (x1, y1))
    a.dwojnik('R', 'R4106', (x1, y1), (x1 + 4, y1), 'COUT1', 'CRANK_SIG', '0 Ω [VR]')
    a.kreska([(x1 + 4, y1), (XN, y1)], 'CRANK_SIG')
    a.kropka((XN, y1), 'CRANK_SIG')
    a.kreska([(XN, y1), (XN, 31), (XN + 8, 31)], 'CRANK_SIG')
    a.kropka((XN + 3, 31), 'CRANK_SIG')
    a.dwojnik('R', 'R4107', (XN + 3, 31), (XN + 3, 35), 'CRANK_SIG', 'VDD3_3', '2,2 kΩ', strona='left')
    a.zasilanie((XN + 3, 35), 'VDD3_3')
    a.zewnetrzna((XN + 8, 31), 'CRANK_SIG', '2.2 PC6 (65)', 'right')
    x2, y2 = P['5']
    a.pin('U4101', '5', 'CRANK_SIG2', (x2, y2))
    a.kreska([(x2, y2), (XN + 8, y2)], 'CRANK_SIG2')
    a.kropka((XN + 5, y2), 'CRANK_SIG2')
    a.dwojnik('R', 'R4108', (XN + 5, y2), (XN + 5, y2 + 3.2), 'CRANK_SIG2', 'VDD3_3', '2,2 kΩ', strona='left')
    a.zasilanie((XN + 5, y2 + 3.2), 'VDD3_3')
    a.zewnetrzna((XN + 8, y2), 'CRANK_SIG2', '2.2 PB5 (92)', 'right')

    # ======================= Hall [opcja] =======================
    YH = 6.0
    a.zewnetrzna((15, YH), 'VR_A', '8.1 (12) — węzeł VR+ wyżej, Hall', 'left')
    a.kreska([(15, YH), (20, YH)], 'VR_A')
    a.kropka((20, YH), 'VR_A')
    a.dwojnik('Dsi', 'D4110', (20, YH + 3.5), (20, YH), 'HALL_PU', 'VR_A', 'SBAS116L', strona='right', piny=('A', 'K'))
    a.dwojnik('R', 'R4110', (20, YH + 7), (20, YH + 3.5), 'VSOUT1', 'HALL_PU', '2,2 kΩ [OC]', strona='left')
    a.zasilanie((20, YH + 7), 'VSOUT1')
    a.dwojnik('R', 'R4111', (20, YH), (24.5, YH), 'VR_A', 'HALL_B', '22 kΩ')
    a.kreska([(24.5, YH), (35, YH)], 'HALL_B')
    for xx, ref, typ, opis, piny in [(26, 'R4112', 'R', '10 kΩ', ('1', '2')), (29, 'C4111', 'C', '100 pF', ('1', '2')),
                                    (32.5, 'D4111', 'Dsi', 'SBAS116L', ('K', 'A'))]:
        a.kropka((xx, YH), 'HALL_B')
        a.dwojnik(typ, ref, (xx, YH), (xx, YH - 3), 'HALL_B', 'GND', opis, strona='right', piny=piny)
        a.masa((xx, YH - 3))
    c, em = a.bjt_npn('Q4110', (35, YH), 'HALL_B', 'HALL_OC', 'GND', 'BC847B-Q')
    a.kreska([em, (em[0], em[1] - 1.5)], 'GND'); a.masa((em[0], em[1] - 1.5))
    YO = 8.9
    a.kreska([c, (c[0], YO), (54, YO)], 'HALL_OC')
    a.dwojnik('R', 'R4113', (54, YO), (58, YO), 'HALL_OC', 'CRANK_SIG', '0 Ω [opcja]', strona='left')
    a.kreska([(58, YO), (XN, YO), (XN, y1)], 'CRANK_SIG')
    a.tekst((41, 6.2), 'Hall [opcja]: próg 1,28–2,83 V (−40…+125 °C); przewód znosi ±35 V; na CRANK_SIG sygnał odwrócony', fontsize=6.5, color='#b45309')
    a.tekst((41, 4.8), 'MAX9926: kanał 1 — tryb A1 (próg dopasowuje się sam), kanał 2 — tryb B (stały próg z EXT2)', fontsize=6.5)

    a.uwagi += [
        'Stały próg końca wypustu (rew. F, decyzja Pawła 31.12.2026): przy rozruszniku koło drży i w czasie wypustu czujnik daje do 2,2 V. '
        'Próg własny układu (1/3 poprzedniego szczytu) wystarczyłby, ale układ zapomina go po 45–140 ms, a obrót trwa ok. 110 ms. Kanał 2 ma więc próg stały 3,4–4,6 V na przewodzie. '
        'Symulacja na pomiarach z 30.12.2026: rozrusznik 124 iskry, 0 za wczesnych, także przy drżeniu 1,5 raza większym; kopnięcia bez strat. '
        'Koniec wypustu daje 1,8 V na 100 obr/min, więc poniżej ok. 200–260 obr/min nie jest widziany i iskry nie ma.',
        'Zwarcie R4115 kasuje próg — wykrywa to sprawdzenie każdej sztuki na stole (ECU-SEN-020). Przerwa R4114, R4115 albo R4116: brak końca wypustu albo obu sygnałów, silnik nie rusza.',
        'Kanał 1 (IN1+ = VR_A, IN1− = VR_B) widzi płat krawędzi natarcia, kanał 2 (odwrotnie) — płat krawędzi spływu; jeden kanał reaguje tylko na płat dodatni (Z40, firmware.md C.1.12). '
        'Odwrotnie podłączony pick-up zamienia role kanałów — wybór zdarzenia startującego timer iskry jest parametrem kalibracji.',
        'Karta Rev 5 s. 7: nazwy pinów 15 = IN1−, 16 = IN1+ (jak 9 = IN2+, 10 = IN2−), ale kolumna opisu ma je zamienione — przyjęte nazwy z rysunku wyprowadzeń (Z41). '
        'Gdyby było odwrotnie, oba kanały widzą ten sam płat — sprawdzenie generatorem przy uruchomieniu (T-SEN-001).',
        'Warianty A, B i C (czujnik VR — decyzja Pawła 4.12.2026): obsadzone U4101, R4101–R4109, R4114–R4116, C4101, C4102, C4104–C4108; ścieżka Halla nieobsadzona. Opcja Hall (motocykle spoza odniesienia): R4110–R4113, C4111, D4110, D4111, Q4110; '
        'R4106 i R4101 nieobsadzone; R4110 i D4110 tylko dla czujnika z otwartym kolektorem. Obsadzenie — produkt.md 3.3.',
        'Wspólny pin VR+ / Hall (decyzja Pawła 20.12.2026 — jedno złącze AMPSEAL 35, arkusz 8.1): czujnik Halla [opcja] podłączany do pinu VR+ (12), '
        'zasilanie +5 V (34) i masa czujników (35). Wariant VR: na linii tylko C4101 i R4101 — żaden element Halla nie widzi napięcia VR do 200 V '
        '(R4110, D4110, R4111 nieobsadzone, węzeł HALL_B bez połączenia). Wariant Hall: R4101 nieobsadzony, linia ±35 V (ECU-SEN-002) obciążona C4101 '
        '(630 V) i dzielnikiem 22 k / 10 k — progi bez zmian ({SKR}); pin VR− (23) bez połączenia. Obu wariantów naraz nie obsadzać.'.format(SKR=SKR),
        'Uśpienie: VDD5 wyłączone; impulsy VR przy kopnięciu (do 39 V) dają na R4109 poniżej 1 V — diody ESD nie zasilają wstecznie VDD5 (scripts/wejscie_vr.py).',
        'PCB: R4101–R4104, R4109, C4101 i C4102 symetrycznie, przewody VR jako para; C4104 tuż przy pinach 14 i 11; R4115 i C4108 tuż przy pinach 3, 6 i 7; strefa VR po przeciwnej stronie płytki niż strefa WN (produkt.md 4.4).',
    ]
    U = a.uzasadnij
    U('U4101', '16', 'Wejście nieodwracające kanału 1 ← VR_A (płat krawędzi natarcia dodatni).')
    U('U4101', '15', 'Wejście odwracające kanału 1 ← VR_B.')
    U('U4101', '9', 'Wejście nieodwracające kanału 2 ← VR_B (odwrócona polaryzacja: płat krawędzi spływu dodatni) — decyzja Pawła 2.12.2026.')
    U('U4101', '10', 'Wejście odwracające kanału 2 ← VR_A.')
    U('U4101', '4', 'COUT1, otwarty dren → CRANK_SIG (PC6) przez R4106 [VR — A, B, C].')
    U('U4101', '5', 'COUT2, otwarty dren → CRANK_SIG2 (PB5).')
    U('U4101', '12', 'DIRN — kierunek dla czujników kwadraturowych; tu oba kanały czytają ten sam czujnik — nieużywany.')
    U('U4101', '2', 'EXT1 — w trybie A1 niepodłączony (karta s. 7).')
    U('U4101', '7', 'EXT2 — próg kanału 2 w trybie B: VR_THR, 94 mV nad VR_BIAS (karta s. 12, rys. 4 s. 16; zakres 1,5 V…VCC − 1,1 V, s. 4).')
    U('U4101', '14', 'VCC z VDD5 (4,5–5,5 V); odsprzęganie 10 nF + 100 nF + 1 µF (karta s. 14).')
    U('U4101', '11', 'Masa.')
    U('U4101', '3', 'BIAS1 = VR_BIAS 2,45 V — tryb A1, odniesienie z zewnątrz (karta s. 13, rys. 2 s. 15).')
    U('U4101', '6', 'BIAS2 = VR_BIAS 2,45 V — tryb B, odniesienie z zewnątrz.')
    U('U4101', '1', 'INT_THRS1 = VCC — kanał 1 w trybie A1 (tab. 1).')
    U('U4101', '8', 'INT_THRS2 = GND — kanał 2 w trybie B (tab. 1).')
    U('U4101', '13', 'ZERO_EN = VCC — tryby A1 i B (tab. 1), wspólny dla obu kanałów.')
    for s, t in [('VR_A', 'Pin 12 złącza: przewód pick-upu VR+ (Beta: zielony; fabrycznie masa w CDI, w ECU pływający) albo wyjście czujnika Halla [opcja] — wspólny pin od 20.12.2026.'),
                 ('VR_B', 'Przewód pick-upu do złącza; Beta: czerwony.'),
                 ('VR_A_N', 'Węzeł przy układzie: IN1+ i IN2−.'), ('VR_B_N', 'Węzeł przy układzie: IN1− i IN2+.'),
                 ('VR_BIAS', 'Odniesienie obu kanałów 2,45 V (dzielnik R4114–R4116).'), ('VR_THR', 'Próg końca wypustu: 94 mV nad VR_BIAS.'),
                 ('VR_A_M', 'Środek pary rezystorów.'), ('VR_B_M', 'Środek pary rezystorów.'),
                 ('COUT1', 'Wyjście kanału 1 przed zworką R4106.'), ('CRANK_SIG', 'Sygnał wału do PC6: kanał 1 VR albo Hall [opcja].'),
                 ('CRANK_SIG2', 'Sygnał wału do PB5: kanał 2 VR.'),
                 ('HALL_PU', 'Między rezystorem a diodą podciągnięcia.'), ('HALL_B', 'Baza Q4110.'),
                 ('HALL_OC', 'Kolektor Q4110 przed zworką R4113.'), ('VSOUT1', 'Zasilanie czujników z PMIC (arkusz 1.2).'),
                 ('VDD5', 'Szyna 5 V PMIC.'), ('VDD3_3', 'Szyna 3,3 V PMIC.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(s, t)
    return a
