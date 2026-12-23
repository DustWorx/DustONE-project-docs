"""Arkusz 3.4 — Stopień zapłonu TCI [B/C], część 1: zezwolenia, limit czasu ładowania, zezwolenie silnego wyłączenia.

Decyzje Pawła 6.12.2026: LVC (Zener kolektor → bramka) na stałe; zamierzona iskra = silne ściągnięcie bramki (arkusz 3.5),
usterka = tylko RGE; PB4 (EXC_CHG_EN, w B/C przez R3415 0 Ω) = zezwolenie silnego ściągnięcia; limit czasu ładowania RC + TLV1822-Q1,
10 ms (8,4–11,6 ms). Opóźnienie ponownego uzbrojenia silnego wyłączenia (kanał 2) 8,7–11,4 ms i odczyt TCI_GON na PB7 — zatwierdzone 6.12.2026.
Arkusz obsadzany tylko w wariantach B/C (produkt.md 3.3). Obliczenia: scripts/tci.py.
Źródła: TI SN74AHCT1G08-Q1 SCLS941A (VCC 4,5–5,5 V, VIH 2,0 V, VIL 0,8 V, ±8 mA, Δt/Δv ≤ 20 ns/V; piny 1 A, 2 B, 3 GND, 4 Y, 5 VCC);
TI TLV1822-Q1 SNOSDC9D (piny 1 OUT1, 2 IN1−, 3 IN1+, 4 V−, 5 IN2+, 6 IN2−, 7 OUT2, 8 V+; otwarty dren, POR = wysoka impedancja,
VOL ≤ 250 mV przy 4 mA, VOS ±4 mV); onsemi BVSS138LT1G, BAS16-Q (arkusz 4.3); Panasonic ERA-3A; Murata GCM31C5C1H104JA16
(100 nF C0G ±5 %, 50 V, AEC-Q200).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '3.4', 'TCI [B/C] — zezwolenia i limit czasu ładowania'
REW, DATA = 'D', '2026-12-22'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
TC = 'scripts/tci.py'
AHCT = 'TI SCLS941A (SN74AHCT1G08-Q1)'
TLV = 'TI SNOSDC9D (TLV1822-Q1)'
ERA3A = 'Panasonic ERA-3A (0,1 %, ±25 ppm/K, AEC-Q200)'
BSS = 'onsemi BVSS138LT1G (AEC-Q101): VDS 50 V, VGSth 0,85–1,5 V, RDSon ≤ 3,5 Ω przy 5 V, ≤ 10 Ω przy 2,75 V'
C0G = 'Murata GCM31C5C1H104JA16 — O-063'
GATE = [('1', 'A', 'L'), ('2', 'B', 'L'), ('4', 'Y', 'R'), ('5', 'VCC', 'T'), ('3', 'GND', 'B')]
OD = {'L': 2.0, 'R': 2.0, 'T': 2.0, 'B': 2.0}


def lok(a, xy, siec, kier):
    """Etykieta połączenia w obrębie arkusza (→ 3.4)."""
    a.zewnetrzna(xy, siec, '3.4', kier)


def bramka(a, ref, xy, a_siec, b_siec, y_siec):
    P = a.ic(ref, 'AHCT1G08', xy, (5, 4), GATE, odstep=OD)
    a.pin(ref, '1', a_siec, P['1']); a.pin(ref, '2', b_siec, P['2']); a.pin(ref, '4', y_siec, P['4'])
    v = P['5']; a.pin(ref, '5', 'VDD5', v); a.kreska([v, (v[0], v[1] + 0.6)], 'VDD5'); a.zasilanie((v[0], v[1] + 0.6), 'VDD5')
    g = P['3']; a.pin(ref, '3', 'GND', g); a.kreska([g, (g[0], g[1] - 0.4)], 'GND'); a.masa((g[0], g[1] - 0.4))
    return P


def elementy(E):
    for u, opis in [('U3401', 'EN_IGN × KILL_EN1 → TCI_ENS: zezwolenie z obu ścieżek kill i ENDRV'),
                    ('U3402', 'TCI_ENS × IGN_GATE_CMD → TCI_X: polecenie ładowania cewki; z TCI_X liczy limit czasu ładowania'),
                    ('U3403', 'PMIC_NRES × TCI_HARD_EN → TCI_H0: reset procesora albo PB4 niski zdejmuje silne wyłączenie natychmiast'),
                    ('U3404', 'TCI_ENS × TCI_H0 → TCI_HE: kill / ENDRV zdejmuje silne wyłączenie natychmiast'),
                    ('U3405', 'TCI_HE × TCI_DWOK → TCI_HSEL: zadziałanie limitu zdejmuje silne wyłączenie natychmiast; z TCI_HSEL liczy opóźnienie ponownego uzbrojenia')]:
        E(u, 'SN74AHCT1G08-Q1', 'CAHCT1G08QDBVRQ1 (numer zamówieniowy SN74AHCT1G08-Q1, Mouser 595-CAHCT1G08QDBVRQ1)', 'SOT-23-5', f'{AHCT}. {opis}')
    for i in range(1, 6):
        E(f'C340{i}', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'Odsprzęganie U340{i} — na płytce przy nóżce 5')
    E('U3406', 'TLV1822-Q1', 'TLV1822QDRQ1 — jak U3201', 'SOIC-8',
      f'{TLV}. Kanał 1 — limit czasu ładowania (wyjście TCI_DWOK); kanał 2 — opóźnienie ponownego uzbrojenia silnego wyłączenia '
      '(ściąga TCI_HG). Brak zasilania / POR → wyjścia w wysokiej impedancji, ale wtedy U3401–U3405 też bez zasilania (wejścia ściągnięte)')
    E('C3406', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Odsprzęganie U3406 — na płytce przy nóżce 8')
    E('Q3401', 'BVSS138L', 'onsemi BVSS138LT1G (AEC-Q101) — jak Q4301', 'SOT23',
      f'{BSS}. Blokada: w trakcie ładowania (TCI_GON wysoki) zwiera TCI_HG — silne ściągnięcie bramki (Q3505) nie przewodzi razem z kluczem Q3503')
    E('R3401', '2,2 kΩ 1 %', 'do doboru (O-063)', '0603',
      'TCI_HSEL → TCI_HG: Q3401 i kanał 2 U3406 ściągają TCI_HG wbrew U3405 — 2,3 mA; z wejściem Q3505 opóźnienie ok. 0,1 µs')
    E('R3402', '1,5 kΩ 1 %', 'do doboru (O-063)', '0603',
      'TCI_X → TCI_GON: zadziałanie limitu (kanał 1 przez D3402) ściąga TCI_GON wbrew U3402 — 2,6 mA, z R3408 ≤ 4 mA (VOL ≤ 250 mV)')
    E('R3403', '105 kΩ 0,1 %', 'Panasonic ERA-3AEB1053V — O-063', '0603',
      f'{ERA3A}. RC limitu czasu ładowania: 9,3–10,8 ms, z tolerancjami 8,7–11,4 ms — w zatwierdzonych 8,4–11,6 ms ({TC})')
    E('C3407', '100 nF 50 V C0G', C0G, '1206', 'RC limitu czasu ładowania: C0G ±5 %, bez zależności od napięcia i temperatury')
    E('R3404', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603', 'Rozładowanie C3407 po zakończeniu ładowania cewki: τ 0,1 ms; ogranicza prąd do wyjścia U3402')
    E('D3401', 'BAS16-Q', 'BAS16-Q (AEC-Q101) — jak D4301', 'SOT23', 'Rozładowanie C3407 do TCI_X; resztka 0–0,65 V wliczona w tolerancję limitu')
    E('R3405', '10,0 kΩ 0,1 %', 'Panasonic ERA-3AEB103V — O-063', '0603', f'{ERA3A}. Próg kanału 1: 0,635 × VDD5 — ratiometrycznie z wyjściem U3402')
    E('R3406', '17,4 kΩ 0,1 %', 'Panasonic ERA-3AEB1742V — O-063', '0603', f'{ERA3A}. Dolny rezystor progu kanału 1')
    E('R3407', '1 MΩ 1 %', 'do doboru (O-063)', '0603', 'Histereza kanału 1 (TCI_DWOK → próg): ok. 30 mV — bez drgań wyjścia przy wolnym narastaniu RC')
    E('R3408', '4,7 kΩ 1 %', 'do doboru (O-063)', '0603', 'Podciągnięcie TCI_DWOK do VDD5: zbocze ≤ 20 ns/V na wejściu U3405')
    E('D3402', 'BAS16-Q', 'BAS16-Q (AEC-Q101) — jak D4301', 'SOT23',
      'TCI_GON → TCI_DWOK: limit zdejmuje sterowanie bramki niezależnie od U3402 (TCI_GON ≤ 1,0 V); zablokowane wyjście U3402 nie omija limitu')
    E('R3409', '105 kΩ 0,1 %', 'Panasonic ERA-3AEB1053V — O-063', '0603',
      f'{ERA3A}. RC opóźnienia ponownego uzbrojenia silnego wyłączenia (zatwierdzone 6.12.2026): 8,7–11,4 ms ≥ miękkie wyłączenie ≤ 3,2 ms (L ≤ 5 mH, {TC})')
    E('C3408', '100 nF 50 V C0G', C0G, '1206', 'RC opóźnienia ponownego uzbrojenia')
    E('R3410', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603', 'Rozładowanie C3408 do TCI_HSEL: każda usterka i zadziałanie limitu restartuje opóźnienie')
    E('D3403', 'BAS16-Q', 'BAS16-Q (AEC-Q101) — jak D4301', 'SOT23', 'Rozładowanie C3408 do TCI_HSEL')
    E('R3412', '10,0 kΩ 0,1 %', 'Panasonic ERA-3AEB103V — O-063', '0603', f'{ERA3A}. Próg kanału 2: 0,635 × VDD5')
    E('R3413', '17,4 kΩ 0,1 %', 'Panasonic ERA-3AEB1742V — O-063', '0603', f'{ERA3A}. Dolny rezystor progu kanału 2')
    E('R3414', '4,7 MΩ 1 %', 'do doboru (O-063)', '0603', 'Histereza kanału 2 (TCI_HG → TCI_HE_D): skok ok. 0,1 V po uzbrojeniu')
    E('R3415', '0 Ω', 'do doboru (O-063)', '0603',
      '[B/C] PB4 (EXC_CHG_EN) → TCI_HARD_EN. W A nieobsadzony; w B/C nieobsadzony R3121 (podciągnięcie EXC_CHG_EN, arkusz 3.1) — produkt.md 3.3')
    E('R3416', '4,7 kΩ 1 %', 'do doboru (O-063)', '0603',
      'TCI_HARD_EN do masy: PB4 po resecie = NJTRST z podciąganiem ~40 kΩ → 0,35 V < VIL 0,8 V; procesor bez programu = brak iskry')
    E('R3417', '10 kΩ 1 %', 'do doboru (O-063)', '0603',
      '[B/C] TCI_GON → IGN_FIRE_CAP (PB7; R3252 22 kΩ na arkuszu 3.2, R3251 w B/C nieobsadzony): 4,3 V → 3,0 V; limit / usterka → ≤ 0,7 V. '
      'Odczyt rzeczywistego sterowania bramki (HRTIM EEV3) — zatwierdzone 6.12.2026')


def dw(a, rodzaj, ref, p, q, sp, sq, opis, gdzie='R', piny=('1', '2')):
    """Element dwukońcówkowy z opisem w ustalonym miejscu: 'L', 'R' (pionowe), 'T', 'B' (poziome)."""
    e = {'R': elm.Resistor, 'C': elm.Capacitor, 'Dsi': elm.Diode, 'D': elm.Schottky, 'Z': elm.Zener}[rodzaj]().endpoints(p, q)
    a.d.add(e)
    a.pin(ref, piny[0], sp, p); a.pin(ref, piny[1], sq, q)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    t = f'{ref}\n{opis}' if opis else ref
    if gdzie == 'L':
        a.ax.text(mx - 0.55, my, t, ha='right', va='center', fontsize=7.5)
    elif gdzie == 'R':
        a.ax.text(mx + 0.55, my, t, ha='left', va='center', fontsize=7.5)
    elif gdzie == 'T':
        a.ax.text(mx, my + 0.45, t, ha='center', va='bottom', fontsize=7.5)
    else:
        a.ax.text(mx, my - 0.45, t, ha='center', va='top', fontsize=7.5)


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    elementy(E)

    # ======================= logika zezwoleń =======================
    P1 = bramka(a, 'U3401', (15, 31), 'EN_IGN', 'KILL_EN1', 'TCI_ENS')
    a.zewnetrzna((13, P1['1'][1]), 'EN_IGN', '3.2', 'left'); a.kreska([(13, P1['1'][1]), P1['1']], 'EN_IGN')
    a.zewnetrzna((13, P1['2'][1]), 'KILL_EN1', '3.2', 'left'); a.kreska([(13, P1['2'][1]), P1['2']], 'KILL_EN1')
    P2 = bramka(a, 'U3402', (27, 31), 'TCI_ENS', 'IGN_GATE_CMD', 'TCI_X')
    P3 = bramka(a, 'U3403', (15, 20), 'PMIC_NRES', 'TCI_HARD_EN', 'TCI_H0')
    P4 = bramka(a, 'U3404', (27, 20), 'TCI_ENS', 'TCI_H0', 'TCI_HE')
    xe, ye = 22.5, P1['4'][1]
    a.kreska([P1['4'], (xe, ye)], 'TCI_ENS'); a.kropka((xe, ye), 'TCI_ENS')
    a.kreska([(xe, ye), (xe, P2['1'][1]), P2['1']], 'TCI_ENS')
    a.kreska([(xe, ye), (xe, P4['1'][1]), P4['1']], 'TCI_ENS')
    a.zewnetrzna((24.6, 27.5), 'IGN_GATE_CMD', '2.2 PC8 (67)', 'left')
    a.kreska([(24.6, 27.5), (25.2, 27.5), (25.2, P2['2'][1]), P2['2']], 'IGN_GATE_CMD')
    a.zewnetrzna((13, P3['1'][1]), 'PMIC_NRES', '2.1', 'left'); a.kreska([(13, P3['1'][1]), P3['1']], 'PMIC_NRES')
    yb = P3['2'][1]
    a.kreska([(9.0, yb), P3['2']], 'TCI_HARD_EN')
    dw(a, 'R', 'R3415', (9.0, yb - 3.5), (9.0, yb), 'EXC_CHG_EN', 'TCI_HARD_EN', '0 Ω [B/C]', 'L')
    a.kreska([(9.0, yb - 3.5), (8.5, yb - 3.5)], 'EXC_CHG_EN')
    a.zewnetrzna((8.5, yb - 3.5), 'EXC_CHG_EN', '2.2 PB4 (91)', 'left')
    a.kropka((11.5, yb), 'TCI_HARD_EN')
    dw(a, 'R', 'R3416', (11.5, yb), (11.5, yb - 2.8), 'TCI_HARD_EN', 'GND', '4,7 kΩ', 'R')
    a.masa((11.5, yb - 2.8))
    a.kreska([P3['4'], (24.0, P3['4'][1]), (24.0, P4['2'][1]), P4['2']], 'TCI_H0')

    # ======================= U3405 i kanał 2 (opóźnienie uzbrojenia silnego wyłączenia) =======================
    P5 = bramka(a, 'U3405', (15, 9), 'TCI_HE', 'TCI_DWOK', 'TCI_HSEL')
    yh = 16.0
    a.kreska([P4['4'], (34.0, P4['4'][1]), (34.0, yh), (12.5, yh), (12.5, P5['1'][1]), P5['1']], 'TCI_HE')
    lok(a, (13.0, P5['2'][1]), 'TCI_DWOK', 'left'); a.kreska([(13.0, P5['2'][1]), P5['2']], 'TCI_DWOK')
    ys = P5['4'][1]
    a.kreska([P5['4'], (23.0, ys)], 'TCI_HSEL'); a.kropka((22.0, ys), 'TCI_HSEL'); a.kropka((23.0, ys), 'TCI_HSEL')
    dw(a, 'R', 'R3409', (23.0, ys), (26.5, ys), 'TCI_HSEL', 'TCI_HE_D', '105 kΩ', 'T')
    U2 = a.ic('U3406', 'channel 2', (30, 6.5), (9, 5), [('5', 'IN2+', 'L'), ('6', 'IN2−', 'B'), ('7', 'OUT2', 'R')],
              odstep=OD)
    nazwy2 = dict(a.ic_nazwy['U3406'])
    a.pin('U3406', '5', 'TCI_HE_D', U2['5']); a.pin('U3406', '6', 'TCI_REF2', U2['6']); a.pin('U3406', '7', 'TCI_HG', U2['7'])
    xd = 28.5
    a.kreska([(26.5, ys), (xd, ys), (xd, U2['5'][1]), U2['5']], 'TCI_HE_D')
    a.kropka((xd, ys), 'TCI_HE_D'); a.kropka((xd, U2['5'][1]), 'TCI_HE_D')
    a.kreska([(23.0, ys), (23.0, 8.0)], 'TCI_HSEL')
    dw(a, 'Dsi', 'D3403', (25.5, 8.0), (23.0, 8.0), 'TCI_HED1', 'TCI_HSEL', 'BAS16-Q', 'T', piny=('A', 'K'))
    dw(a, 'R', 'R3410', (xd, 8.0), (25.5, 8.0), 'TCI_HE_D', 'TCI_HED1', '1,0 kΩ', 'T')
    a.kreska([(xd, U2['5'][1]), (xd, 8.0)], 'TCI_HE_D'); a.kropka((xd, 8.0), 'TCI_HE_D')
    dw(a, 'C', 'C3408', (xd, 8.0), (xd, 5.0), 'TCI_HE_D', 'GND', '100 nF C0G', 'L')
    a.masa((xd, 5.0))
    p6 = U2['6']
    a.kreska([p6, (p6[0], 4.5)], 'TCI_REF2'); a.kropka((p6[0], 4.5), 'TCI_REF2')
    dw(a, 'R', 'R3412', (p6[0] - 3.0, 4.5), (p6[0], 4.5), 'VDD5', 'TCI_REF2', '10,0 kΩ', 'B')
    a.zasilanie((p6[0] - 3.0, 4.5), 'VDD5')
    dw(a, 'R', 'R3413', (p6[0], 4.5), (p6[0] + 3.0, 4.5), 'TCI_REF2', 'GND', '17,4 kΩ', 'B')
    a.masa((p6[0] + 3.0, 4.5))
    # histereza kanału 2: TCI_HG → R3414 → TCI_HE_D
    o2 = U2['7']
    xh = o2[0] + 2.5
    a.kreska([o2, (xh, o2[1])], 'TCI_HG'); a.kropka((o2[0] + 1.0, o2[1]), 'TCI_HG')
    a.kreska([(o2[0] + 1.0, o2[1]), (o2[0] + 1.0, 13.2)], 'TCI_HG')
    dw(a, 'R', 'R3414', (o2[0] + 1.0, 13.2), (35.0, 13.2), 'TCI_HG', 'TCI_HE_D', '4,7 MΩ', 'T')
    a.kreska([(35.0, 13.2), (xd, 13.2), (xd, ys)], 'TCI_HE_D')
    # TCI_HSEL → R3401 → TCI_HG (dołem)
    yr = 1.5
    a.kreska([(22.0, ys), (22.0, yr), (37.0, yr)], 'TCI_HSEL')
    dw(a, 'R', 'R3401', (37.0, yr), (40.5, yr), 'TCI_HSEL', 'TCI_HG', '2,2 kΩ', 'T')
    a.kreska([(40.5, yr), (xh, yr), (xh, o2[1])], 'TCI_HG')
    yg = 7.5
    a.kropka((xh, yg), 'TCI_HG')
    xq = 64.0
    a.kreska([(xh, yg), (xq, yg)], 'TCI_HG')
    a.kropka((62.0, yg), 'TCI_HG')
    a.kreska([(62.0, yg), (62.0, 2.6), (62.5, 2.6)], 'TCI_HG')
    a.zewnetrzna((62.5, 2.6), 'TCI_HG', '3.5', 'right')

    # ======================= kanał 1: limit czasu ładowania =======================
    yx = P2['4'][1]
    xx = 34.8
    a.kreska([P2['4'], (xx, yx)], 'TCI_X'); a.kropka((xx, yx), 'TCI_X')
    dw(a, 'R', 'R3402', (xx, yx), (38.3, yx), 'TCI_X', 'TCI_GON', '1,5 kΩ', 'T')
    a.kreska([(xx, yx), (xx, 20.0), (36.0, 20.0)], 'TCI_X'); a.kropka((36.0, 20.0), 'TCI_X')
    a.kreska([(36.0, 20.0), (36.0, 22.3)], 'TCI_X')
    dw(a, 'R', 'R3403', (36.0, 20.0), (39.5, 20.0), 'TCI_X', 'TCI_DW', '105 kΩ', 'T')
    dw(a, 'Dsi', 'D3401', (39.0, 22.3), (36.0, 22.3), 'TCI_DWD', 'TCI_X', 'BAS16-Q', 'T', piny=('A', 'K'))
    dw(a, 'R', 'R3404', (42.5, 22.3), (39.0, 22.3), 'TCI_DW', 'TCI_DWD', '1,0 kΩ', 'T')
    U1 = a.ic('U3406', 'channel 1', (45, 16), (9, 5),
              [('2', 'IN1−', 'L'), ('3', 'IN1+', 'B'), ('4', 'V−', 'B'), ('1', 'OUT1', 'R'), ('8', 'V+', 'T')],
              odstep={'L': 2.0, 'R': 2.0, 'T': 2.0, 'B': 3.0})
    a.ic_piny['U3406'] = {'1', '2', '3', '4', '5', '6', '7', '8'}
    a.ic_nazwy['U3406'] = {**nazwy2, **a.ic_nazwy['U3406']}
    p2 = U1['2']; a.pin('U3406', '2', 'TCI_DW', p2)
    a.kreska([(39.5, 20.0), (42.5, 20.0), (42.5, p2[1]), p2], 'TCI_DW')
    a.kreska([(42.5, 22.3), (42.5, 20.0)], 'TCI_DW'); a.kropka((42.5, 20.0), 'TCI_DW')
    a.kropka((40.8, 20.0), 'TCI_DW')
    dw(a, 'C', 'C3407', (40.8, 20.0), (40.8, 17.0), 'TCI_DW', 'GND', '100 nF\nC0G', 'L')
    a.masa((40.8, 17.0))
    p3 = U1['3']; a.pin('U3406', '3', 'TCI_REF1', p3)
    yr1 = 13.8
    a.kreska([p3, (p3[0], yr1)], 'TCI_REF1'); a.kropka((p3[0], yr1), 'TCI_REF1')
    dw(a, 'R', 'R3405', (p3[0] - 3.2, yr1), (p3[0], yr1), 'VDD5', 'TCI_REF1', '10,0 kΩ', 'T')
    a.kreska([(p3[0] - 4.4, yr1), (p3[0] - 3.2, yr1)], 'VDD5'); a.zasilanie((p3[0] - 4.4, yr1), 'VDD5')
    dw(a, 'R', 'R3406', (p3[0], yr1), (p3[0], yr1 - 3.0), 'TCI_REF1', 'GND', '17,4 kΩ', 'L')
    a.masa((p3[0], yr1 - 3.0))
    p4 = U1['4']; a.pin('U3406', '4', 'GND', p4); a.kreska([p4, (p4[0], p4[1] - 0.4)], 'GND'); a.masa((p4[0], p4[1] - 0.4))
    p8 = U1['8']; a.pin('U3406', '8', 'VDD5', p8); a.kreska([p8, (p8[0], p8[1] + 0.6)], 'VDD5'); a.zasilanie((p8[0], p8[1] + 0.6), 'VDD5')
    o1 = U1['1']; a.pin('U3406', '1', 'TCI_DWOK', o1)
    xw = o1[0] + 4.0
    a.kreska([o1, (xw, o1[1])], 'TCI_DWOK')
    xr7, xr8 = o1[0] + 1.0, o1[0] + 2.5
    a.kropka((xr7, o1[1]), 'TCI_DWOK'); a.kropka((xr8, o1[1]), 'TCI_DWOK')
    dw(a, 'R', 'R3407', (xr7, o1[1]), (xr7, 15.0), 'TCI_DWOK', 'TCI_REF1', '1 MΩ', 'R')
    a.kreska([(xr7, 15.0), (xr7, 12.8), (p3[0] + 1.3, 12.8), (p3[0] + 1.3, yr1), (p3[0], yr1)], 'TCI_REF1')
    dw(a, 'R', 'R3408', (xr8, o1[1]), (xr8, o1[1] + 3.0), 'TCI_DWOK', 'VDD5', '4,7 kΩ', 'L')
    a.zasilanie((xr8, o1[1] + 3.0), 'VDD5')

    # ======================= TCI_GON =======================
    xg_end = 72.0
    a.kreska([(38.3, yx), (xg_end, yx)], 'TCI_GON')
    a.zewnetrzna((xg_end, yx), 'TCI_GON', '3.5', 'right')
    a.kropka((40.0, yx), 'TCI_GON')
    dw(a, 'R', 'R3417', (40.0, yx), (40.0, 36.3), 'TCI_GON', 'IGN_FIRE_CAP', '10 kΩ [B/C]', 'R')
    a.kreska([(40.0, 36.3), (40.5, 36.3)], 'IGN_FIRE_CAP')
    a.zewnetrzna((40.5, 36.3), 'IGN_FIRE_CAP', '2.2 PB7 (94) · 3.2', 'right')
    a.kropka((xw, yx), 'TCI_GON')
    dw(a, 'Dsi', 'D3402', (xw, yx), (xw, 30.0), 'TCI_GON', 'TCI_DWOK', 'BAS16-Q', 'R', piny=('A', 'K'))
    a.kreska([(xw, 30.0), (xw, o1[1])], 'TCI_DWOK')
    # blokada Q3401: dren na TCI_HG, bramka z TCI_GON (z prawej)
    e = elm.NFet(bulk=True).scale(1.8).anchor('drain').at((xq, yg)).theta(0)
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, (px, py) in (('D', A['drain']), ('S', A['source']), ('G', A['gate'])):
        a.ax.text(px + 0.15, py + 0.2, lit, fontsize=7, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    a.ax.text(A['gate'][0] + 0.6, A['gate'][1] - 0.8, 'Q3401\nBVSS138L', fontsize=7.5, va='top')
    a.pin('Q3401', 'D', 'TCI_HG', A['drain']); a.pin('Q3401', 'S', 'GND', A['source']); a.pin('Q3401', 'G', 'TCI_GON', A['gate'])
    a.kreska([A['source'], (A['source'][0], A['source'][1] - 0.4)], 'GND'); a.masa((A['source'][0], A['source'][1] - 0.4))
    xgq = A['gate'][0]
    a.kreska([A['gate'], (xgq, yx)], 'TCI_GON'); a.kropka((xgq, yx), 'TCI_GON')

    # ======================= odsprzęganie VDD5 =======================
    yv = 5.0
    a.zasilanie((45.0, yv), 'VDD5')
    xs = [47.0 + 2.4 * i for i in range(6)]
    a.kreska([(45.0, yv), (xs[-1], yv)], 'VDD5')
    for i, x in enumerate(xs):
        ref = f'C340{i + 1}'
        if x != xs[-1]:
            a.kropka((x, yv), 'VDD5')
        dw(a, 'C', ref, (x, yv), (x, yv - 2.2), 'VDD5', 'GND', '', 'R')
        a.masa((x, yv - 2.2))
    a.tekst((45.0, 1.0), 'Odsprzęganie U3401…U3406: 100 nF przy nóżce zasilania każdego układu', fontsize=6.5, color='#374151')

    a.uwagi += [
        'Arkusz 3.4 i 3.5 obsadzane wyłącznie w B/C (produkt.md 3.3). W A: R3415 nieobsadzony (PB4 steruje kluczem kill arkusza 3.1), R3417 nieobsadzony. '
        'W B/C nieobsadzone: R3121 (podciągnięcie EXC_CHG_EN, 3.1) — inaczej TCI_HARD_EN 1,05 V, w strefie nieokreślonej AHCT; R3251 (3.2).',
        'Logika: TCI_GON = EN_IGN × KILL_EN1 × IGN_GATE_CMD × TCI_DWOK (ładowanie cewki). Silne wyłączenie (zamierzona iskra, arkusz 3.5) wymaga jednocześnie: '
        'PB4 wysoki, NRES wysoki, EN_IGN × KILL_EN1, brak zadziałania limitu, upływ 8,7–11,4 ms od ostatniej usterki (kanał 2) i TCI_GON niski (Q3401). '
        'Każda usterka zdejmuje zezwolenie natychmiast (U3403–U3405) — wyłączenie idzie przez LVC, bez iskry (ECU-IGN-031).',
        'Opóźnienie ponownego uzbrojenia (kanał 2, zatwierdzone 6.12.2026): po usterce LVC rozładowuje cewkę do 3,2 ms (L ≤ 5 mH, 10,7 A, 16 V — scripts/tci.py); '
        'gdyby zezwolenie wróciło w tym czasie (np. drganie kill, zdjęcie polecenia po zadziałaniu limitu), silne ściągnięcie przerwałoby LVC = iskra. '
        'Kanał 2 trzyma TCI_HG nisko 8,7–11,4 ms od ostatniego zdjęcia TCI_HSEL; sprawdzić po pomiarze L (Z29).',
        'Limit czasu ładowania liczy z TCI_X (polecenie), nie z TCI_GON: po zadziałaniu C3407 zostaje naładowany, dopóki polecenie trwa — '
        'zawieszone polecenie daje jedno ładowanie ≤ 11,4 ms, potem cisza (bez powtarzanych cykli cieplnych). Ponowne ładowanie dopiero po zdjęciu polecenia.',
        'Limit działa niezależnie od U3402: kanał 1 ściąga TCI_GON przez D3402 (≤ 1,0 V) — zablokowane w stanie wysokim wyjście U3402 nie omija limitu. '
        'Wspólny zasób: VDD5 (U3401–U3406) — zanik VDD5 = brak sterowania (TCI_GON niski) = LVC; PMIC zdejmuje ENDRV już przy UV VDD5 4,50–4,85 V.',
        'PMIC_NRES narasta wolno (C2114 100 nF, ~0,5 ms) — U3403 może drgać przy przejściu progu; TCI_HARD_EN jest wtedy niski (PB4 po resecie), wyjście stabilne.',
        'Firmware (firmware.md B.2.3a): PB4 ustawiany po starcie; pierwsze ładowanie nie wcześniej niż 12 ms po PB4 i po każdym powrocie zezwolenia; '
        'PB7 (R3417) czyta rzeczywiste sterowanie bramki — zadziałanie limitu i odcięcie widoczne jako zbocze bez zbocza HRTIM.',
        'Etykieta „→ 3.4” — połączenie w obrębie arkusza. Kondensatory C3401–C3406 przy nóżkach zasilania swoich układów.',
    ]
    U = a.uzasadnij
    for u in ('U3401', 'U3402', 'U3403', 'U3404', 'U3405'):
        U(u, '5', 'VDD5 (zakres 4,5–5,5 V).'); U(u, '3', 'Masa.')
    U('U3401', '1', 'EN_IGN (3.2) = KILL_OK2 × ENDRV.'); U('U3401', '2', 'KILL_EN1 (ścieżka 1 kill).'); U('U3401', '4', 'TCI_ENS.')
    U('U3402', '1', 'TCI_ENS.'); U('U3402', '2', 'IGN_GATE_CMD z HRTIM (PC8), ściągany R3243 na 3.2.'); U('U3402', '4', 'TCI_X — polecenie ładowania.')
    U('U3403', '1', 'PMIC_NRES — reset procesora.'); U('U3403', '2', 'TCI_HARD_EN (PB4 przez R3415, R3416 do masy).'); U('U3403', '4', 'TCI_H0.')
    U('U3404', '1', 'TCI_ENS.'); U('U3404', '2', 'TCI_H0.'); U('U3404', '4', 'TCI_HE.')
    U('U3405', '1', 'TCI_HE.'); U('U3405', '2', 'TCI_DWOK (limit).'); U('U3405', '4', 'TCI_HSEL — natychmiastowe zezwolenie silnego wyłączenia i start RC kanału 2.')
    U('U3406', '2', 'IN1− ← RC limitu (TCI_DW).'); U('U3406', '3', 'IN1+ ← próg 0,635 × VDD5 z histerezą R3407.')
    U('U3406', '1', 'OUT1 = TCI_DWOK: niski po przekroczeniu limitu.'); U('U3406', '5', 'IN2+ ← RC opóźnienia (TCI_HE_D).')
    U('U3406', '6', 'IN2− ← próg 0,635 × VDD5.'); U('U3406', '7', 'OUT2 → TCI_HG: niski do upływu opóźnienia.')
    U('U3406', '8', 'VDD5.'); U('U3406', '4', 'Masa.')
    U('Q3401', 'D', 'TCI_HG.'); U('Q3401', 'G', 'TCI_GON — blokada w trakcie ładowania.'); U('Q3401', 'S', 'Masa.')
    for siec, t in [('EN_IGN', 'Zezwolenie zapłonu KILL_OK2 × ENDRV (arkusz 3.2).'), ('KILL_EN1', 'Ścieżka 1 kill (arkusz 3.2).'),
                    ('IGN_GATE_CMD', 'Polecenie ładowania z HRTIM (PC8).'), ('PMIC_NRES', 'Reset procesora z PMIC (arkusz 2.1).'),
                    ('EXC_CHG_EN', 'PB4 — w B/C zezwolenie silnego wyłączenia.'), ('TCI_HARD_EN', 'PB4 po R3415, ściągany R3416.'),
                    ('TCI_ENS', 'EN_IGN × KILL_EN1.'), ('TCI_X', 'Polecenie ładowania po zezwoleniach.'), ('TCI_H0', 'NRES × PB4.'),
                    ('TCI_HE', 'Zezwolenie silnego wyłączenia przed limitem.'), ('TCI_HSEL', 'Zezwolenie silnego wyłączenia (natychmiastowe).'),
                    ('TCI_HE_D', 'RC opóźnienia ponownego uzbrojenia.'), ('TCI_HED1', 'Węzeł rozładowania C3408.'), ('TCI_REF2', 'Próg kanału 2.'),
                    ('TCI_HG', 'Sterowanie silnego ściągnięcia bramki (Q3505, arkusz 3.5).'), ('TCI_DW', 'RC limitu czasu ładowania.'),
                    ('TCI_DWD', 'Węzeł rozładowania C3407.'), ('TCI_REF1', 'Próg kanału 1 z histerezą.'), ('TCI_DWOK', 'Wyjście limitu: wysoki = w limicie.'),
                    ('TCI_GON', 'Sterowanie klucza bramki (arkusz 3.5).'), ('IGN_FIRE_CAP', 'PB7 — odczyt rzeczywistego sterowania (B/C).'),
                    ('VDD5', 'Szyna 5 V PMIC.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(siec, t)
    return a
