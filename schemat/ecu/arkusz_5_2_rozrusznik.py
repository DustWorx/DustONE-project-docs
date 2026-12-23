"""Arkusz 5.2 — Blokady sprzętowe wyjść stałych: rozrusznik (PROFET OUT3 + klucz masy cewki przekaźnika) i pompa (OUT5).

Decyzje Pawła: ECU-SAF-019 i -022 (dwa klucze z różnych źródeł polecenia; STOP blokuje oba), ECU-PWR-013 (≤ 5,4 A przez 5 s,
dioda + Zener ~24 V na cewce), bramka pompy PROFET_PUMP × ENDRV (7.12.2026); 8.12.2026: przycisk START na osobnym przewodzie
START_SW połączonym z wybudzaniem (WAKE_SW) diodą — USB nie udaje przycisku; klucz masy = START × kill RUN ścieżki 1 × STARTER_CMD
(przy zatrzymaniu przez firmware klucz masy otwiera się przed PROFET-em). Rew. B 9.12.2026: wolna bramka 3 U5201 daje [B/C] EN
TLE9104 = żądanie MCU × KILL_OK2 × ENDRV (arkusz 5.5) — bez nowego układu. Obliczenia: scripts/rozrusznik.py, scripts/wtrysk.py.
Źródła: Nexperia 74HC11-Q100; 74HCT11-Q100 Rev. 4 (11.08.2021); TI SN74ACT10-Q1 SCAS784C (07.2025);
Nexperia BUK9Y15-100E (4.11.2016); Diodes SMCJ24AQ (DS40741 Rev. 12); onsemi BVSS138LT1G;
Nexperia PNE20030EP-Q, BAS16-Q (AEC-Q101); Infineon BTS7008-2EPA Rev. 1.20 (wejścia IN).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '5.2', 'Rozrusznik i pompa — blokady, klucz masy'
REW, DATA = 'E', '2026-12-22'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
SP = 'scripts/rozrusznik.py'
HCT = 'Nexperia 74HCT11-Q100 Rev. 4 (AEC-Q100 Grade 1; VCC 4,5–5,5 V; wejścia TTL VIH 2,0 V; ±4 mA)'
R06 = 'do doboru (O-063)'
GATE_PINY = [('1', '1A', 'L'), ('2', '1B', 'L'), ('13', '1C', 'L'), ('4', '2B', 'L'), ('5', '2C', 'L'), ('3', '2A', 'L'),
             ('12', '1Y', 'R'), ('6', '2Y', 'R'), ('8', '3Y', 'R'), ('14', 'VCC', 'T'),
             ('9', '3A', 'B'), ('10', '3B', 'B'), ('11', '3C', 'B'), ('7', 'GND', 'B')]
KEY_PINY = [('4', '2B', 'L'), ('5', '2C', 'L'), ('1', '1A', 'L'), ('2', '1B', 'L'), ('13', '1C', 'L'),
            ('12', '1Y', 'R'), ('3', '2A', 'R'), ('6', '2Y', 'R'), ('9', '3A', 'R'), ('10', '3B', 'R'), ('11', '3C', 'R'), ('8', '3Y', 'R'),
            ('14', 'VCC', 'T'), ('7', 'GND', 'B')]
HCT10 = 'TI SN74ACT10-Q1 (automotive, −40…+125 °C; VCC 4,5–5,5 V; wejścia TTL VIH 2,0 V; ±24 mA; potrójna NAND 3-wejściowa, piny jak 74HCT10)'


def dw(a, rodzaj, ref, p, q, sp, sq, opis, gdzie='R', piny=('1', '2'), fs=7.0):
    e = {'R': elm.Resistor, 'C': elm.Capacitor, 'D': elm.Diode, 'TVS': elm.DiodeTVS}[rodzaj]().endpoints(p, q)
    a.d.add(e)
    a.pin(ref, piny[0], sp, p); a.pin(ref, piny[1], sq, q)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    t = f'{ref}\n{opis}' if opis else ref
    kw = dict(fontsize=fs)
    if gdzie == 'L':
        a.ax.text(mx - 0.5, my, t, ha='right', va='center', **kw)
    elif gdzie == 'R':
        a.ax.text(mx + 0.5, my, t, ha='left', va='center', **kw)
    elif gdzie == 'T':
        a.ax.text(mx, my + 0.4, t, ha='center', va='bottom', **kw)
    else:
        a.ax.text(mx, my - 0.4, t, ha='center', va='top', **kw)


def elementy(E):
    E('U5201', '74HCT11-Q100', '74HCT11PW-Q100J — zatwierdzony przez Pawła 8.12.2026', 'TSSOP-14',
      f'{HCT}. Bramka 1: STARTER_CMD × KILL_OK2 × ENDRV → STARTER_IN (PROFET rozrusznika, ECU-SAF-019/-022); bramka 2: '
      'PROFET_PUMP × ENDRV × ENDRV → PUMP_IN; bramka 3 (od 9.12.2026): TLE9104_EN_REQ × KILL_OK2 × ENDRV → TLE9104_EN5 → dzielnik → EN TLE9104 '
      '[B/C] (arkusz 5.5, ECU-SAF-016). Osobne opakowanie niż klucz masy — niezależność kluczy')
    E('U5202', 'SN74ACT10-Q1', 'SN74ACT10QPWRG4Q1 — zamiennik 74HCT10PW-Q100J (Mouser 24 tyg.; decyzja Pawła 22.12.2026)', 'TSSOP-14',
      f'{HCT10}. Bramka 1 (wejścia razem): START_N → START_PRESSED (odwrócenie); bramka 2: START_PRESSED × KILL_EN1 × STARTER_CMD → KEY_N; '
      'bramka 3 (wejścia razem): KEY_N → KEY_DRV (bramka Q5202). Osobny układ niż U5201 — niezależność kluczy')
    E('C5201', '100 nF 16 V X7R', R06, '0603', 'Odsprzęganie U5201 (VDD5)')
    E('C5202', '100 nF 16 V X7R', R06, '0603', 'Odsprzęganie U5202 (VDD5)')
    E('R5205', '47 kΩ 1 %', R06, '0603', 'Ściąganie STARTER_CMD (ECU-SAF-016, O-017): procesor w resecie = oba klucze rozrusznika otwarte')
    E('R5206', '47 kΩ 1 %', R06, '0603', 'Ściąganie PROFET_PUMP (O-017)')
    E('R5213', '47 kΩ 1 %', R06, '0603', 'Ściąganie TLE9104_EN_REQ (PD11) na wejściu bramki 3 U5201 (ECU-SAF-016): procesor w resecie albo wariant A = EN TLE9104 niski')
    E('R5207', '100 kΩ 1 %', R06, '0603', f'Ściąganie KILL_EN1 na wejściu U5202 (ECU-SAF-016): +33 µA wobec budżetu ścieżki 1 ≤ 0,25 mA ({SP} p. 3)')
    E('R5208', '10 kΩ 1 %', R06, '0603', f'Z C5203 opóźnia wyłączenie PROFET rozrusznika o ≥ 49 µs — klucz masy (≈ 6 µs) otwiera się pierwszy ({SP} p. 2)')
    E('C5203', '10 nF 50 V X7R', R06, '0603', f'τ 82 µs z R5208 ∥ R5209 ({SP} p. 2)')
    E('R5209', '47 kΩ 1 %', R06, '0603', f'Ściąganie STARTER_IN: bramka bez zasilania = kanał wyłączony; stan wysoki ≥ 3,51 V na IN0 U5102 ({SP} p. 2)')
    E('R5210', '47 kΩ 1 %', R06, '0603', 'Ściąganie PUMP_IN: bramka bez zasilania = pompa wyłączona')
    E('R5211', '220 Ω 1 %', R06, '0603', f'Bramka Q5202: prąd wyjścia U5202 ≤ 24 mA (IOH/IOL SN74ACT10-Q1 ±24 mA); wyłączenie ≈ 6 µs ({SP} p. 3)')
    E('R5212', '100 kΩ 1 %', R06, '0603', 'Bramka–źródło Q5202: U5202 bez zasilania = klucz masy otwarty')
    E('Q5202', 'BUK9Y15-100E', 'BUK9Y15-100E,115 — zatwierdzony przez Pawła 8.12.2026', 'LFPAK56 (SOT669)',
      'Nexperia BUK9Y15-100E (4.11.2016), AEC-Q101: N, 100 V, RDS(on) ≤ 15 mΩ (VGS 5 V, 25 °C), VGS ±10 V, VGS(th) ≤ 2,1 V, ID 69 A, '
      f'Ptot 195 W; piny 1–3 S, 4 G, mb D. Klucz masy cewki przekaźnika: ≤ 6 A przez 5 s → ≤ 1,3 W; VDS przy otwarciu ≤ 67 V ({SP} p. 3)')
    E('D5203', 'PNE20030EP-Q', 'PNE20030EP-QX (jak D5151)', 'CFP5 (SOD128)',
      f'Dioda gaszenia cewki (ECU-PWR-013): z RLY_N do D5204; blokuje przewodzenie przy załączonej cewce; I²t ≤ 0,47 A²s ({SP} p. 4)')
    E('D5204', 'SMCJ24AQ', 'SMCJ24AQ-13-F — zatwierdzony przez Pawła 8.12.2026', 'SMC (DO-214AB)',
      'Diodes SMCJ24AQ (DS40741 Rev. 12), AEC-Q101: 1500 W, VRWM 24 V, VBR 26,7–29,5 V, VC 38,9 V przy 38,6 A, IR ≤ 0,5 µA. „Zener ~24 V” '
      'z ECU-PWR-013: przy otwarciu klucza masy napięcie na cewce ≈ 32 V — szybkie puszczanie. Dobrany na każdą cewkę w granicach wyjścia '
      f'(≤ 6 A, ≤ 200 mH): ≤ 3,6 J, szczyt ≤ 190 W przez ≤ 38 ms (Z53, {SP} p. 4)')
    E('R5201', '20 kΩ 1 %', R06, '0603', 'Podciągnięcie START_SW do VBAT_PROT (jak R6104 na WAKE_SW): w uśpieniu bez prądu przy puszczonym przycisku; '
      f'prąd przez styk przy wciśnięciu ≈ 2 mA łącznie ({SP} p. 1)')
    E('C5204', '1 µF 50 V X7R', R06, '1206', 'START_SW przy złączu (O-077, 22.12.2026: 1 µF zamiast 10 nF): ESD 8 kV / 330 pF → ≤ 5,3 V + 14,4 V < 50 V (VDS Q4301, Q5201) — dren bez przebicia; τ z R5201 20 ms; po podłączeniu akumulatora linia przekracza próg po ≤ 6,5 ms (scripts/esd_wejscia.py)')
    E('D5202', 'BAS16-Q', 'Nexperia BAS16-Q (AEC-Q101)', 'SOT23',
      'WAKE_SW → START_SW (decyzja Pawła 8.12.2026): przycisk ściąga WAKE_SW (wybudzenie), WAKE_SW nie ściąga START_SW; od 12.12.2026 USB nie budzi ECU (arkusz 6.2)')
    E('Q5201', 'BVSS138L', 'onsemi BVSS138LT1G (AEC-Q101) — jak Q4301', 'SOT23',
      'onsemi BVSS138LT1G: VDS 50 V, VGSth 0,85–1,5 V, IDSS ≤ 0,5 µA. Przesuwnik START_SW → START_N (5 V) dla klucza masy, osobny od Q4301 '
      f'(procesor) — procesor nie może udać wciśnięcia. W uśpieniu (VDD5 = 0) zatkany: upływ ≤ 1 µA ({SP} p. 1, 6)')
    E('R5202', '10 kΩ 1 %', R06, '0603', 'Podciągnięcie START_N do VDD5: przycisk puszczony = 1 (klucz masy otwarty)')


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    elementy(a.element)
    U = a.uzasadnij
    # ===================== U5201: PROFET rozrusznika i pompa =====================
    P = a.ic('U5201', '74HCT11\n-Q100', (20, 23), (6, 10), GATE_PINY, odstep={'L': 1.6, 'R': 3.0, 'T': 2.5, 'B': 1.2})
    siec = {'1': 'STARTER_CMD', '2': 'KILL_OK2', '13': 'ENDRV', '4': 'ENDRV', '5': 'ENDRV', '3': 'PROFET_PUMP',
            '12': 'ST_GATE', '6': 'PUMP_IN', '14': 'VDD5', '9': 'TLE9104_EN_REQ', '10': 'KILL_OK2', '11': 'ENDRV', '7': 'GND',
            '8': 'TLE9104_EN5'}
    for p, s in siec.items():
        a.pin('U5201', p, s, P[p])
    xt = 12.0
    for p, cel in (('1', '2.2 PD10 (57)'), ('2', '3.2'), ('3', '2.2 PE10 (41)')):
        y = P[p][1]
        a.kreska([(xt, y), P[p]], siec[p]); a.zewnetrzna((xt, y), siec[p], cel, 'left')
    xn = 14.5
    a.kropka((xn, P['1'][1]), 'STARTER_CMD')
    dw(a, 'R', 'R5205', (xn, P['1'][1]), (xn, P['1'][1] + 2.2), 'STARTER_CMD', 'GND', '47 kΩ', 'L')
    a.masa((xn, P['1'][1] + 2.2), gora=True)
    a.kropka((xn, P['3'][1]), 'PROFET_PUMP')
    dw(a, 'R', 'R5206', (xn, P['3'][1]), (xn, P['3'][1] - 2.2), 'PROFET_PUMP', 'GND', '47 kΩ', 'L')
    a.masa((xn, P['3'][1] - 2.2))
    xb = 17.6
    for p in ('13', '4', '5'):
        a.kreska([(xb, P[p][1]), P[p]], 'ENDRV')
    a.kreska([(xb, P['13'][1]), (xb, P['5'][1])], 'ENDRV')
    for p in ('13', '5'):
        a.kropka((xb, P[p][1]), 'ENDRV')
    a.kreska([(xt, P['4'][1]), (xb, P['4'][1])], 'ENDRV'); a.kropka((xb, P['4'][1]), 'ENDRV')
    a.zewnetrzna((xt, P['4'][1]), 'ENDRV', '1.2 · 3.2', 'left')
    a.masa(P['7'])
    v = P['14']
    a.zasilanie((v[0], v[1] + 1.6), 'VDD5'); a.kreska([v, (v[0], v[1] + 1.6)], 'VDD5'); a.kropka((v[0], v[1] + 0.6), 'VDD5')
    dw(a, 'C', 'C5201', (v[0] + 0.6, v[1] + 0.6), (v[0] + 3.0, v[1] + 0.6), 'VDD5', 'GND', '100 nF', 'T', fs=6.8)
    a.kreska([(v[0], v[1] + 0.6), (v[0] + 0.6, v[1] + 0.6)], 'VDD5')
    a.masa((v[0] + 3.0, v[1] + 0.6))
    # wyjście 1Y → R5208 → STARTER_IN (C5203, R5209 do góry)
    y1 = P['12'][1]; x0 = P['12'][0]
    dw(a, 'R', 'R5208', P['12'], (x0 + 3.0, y1), 'ST_GATE', 'STARTER_IN', '10 kΩ', 'B', fs=6.8)
    xc, xr, xtag = x0 + 4.0, x0 + 6.4, x0 + 8.0
    a.kreska([(x0 + 3.0, y1), (xtag, y1)], 'STARTER_IN')
    for x, ref, rod, w in ((xc, 'C5203', 'C', '10 nF'), (xr, 'R5209', 'R', '47 kΩ')):
        a.kropka((x, y1), 'STARTER_IN')
        dw(a, rod, ref, (x, y1), (x, y1 + 2.2), 'STARTER_IN', 'GND', w, 'R', fs=6.8)
        a.masa((x, y1 + 2.2), gora=True)
    a.zewnetrzna((xtag, y1), 'STARTER_IN', '5.1 IN0 U5102', 'right')
    # 2Y → PUMP_IN
    y2 = P['6'][1]
    a.kreska([P['6'], (xtag, y2)], 'PUMP_IN'); a.kropka((xr, y2), 'PUMP_IN')
    dw(a, 'R', 'R5210', (xr, y2), (xr, y2 - 2.2), 'PUMP_IN', 'GND', '47 kΩ', 'R', fs=6.8)
    a.masa((xr, y2 - 2.2))
    a.zewnetrzna((xtag, y2), 'PUMP_IN', '5.1 IN0 U5103', 'right')
    # bramka 3 (rew. B 9.12.2026): [B/C] EN TLE9104 = żądanie MCU × KILL_OK2 × ENDRV (arkusz 5.5)
    p9, p10, p11, p8 = P['9'], P['10'], P['11'], P['8']
    a.kreska([p9, (p9[0], 20.3), (xt, 20.3)], 'TLE9104_EN_REQ')
    a.zewnetrzna((xt, 20.3), 'TLE9104_EN_REQ', '2.2 PD11 (58)', 'left')
    a.kropka((17.0, 20.3), 'TLE9104_EN_REQ')
    dw(a, 'R', 'R5213', (17.0, 20.3), (17.0, 22.6), 'TLE9104_EN_REQ', 'GND', '47 kΩ', 'L', fs=6.8)
    a.masa((17.0, 22.6), gora=True)
    a.kreska([p10, (p10[0], 19.5), (29.5, 19.5)], 'KILL_OK2')
    a.zewnetrzna((29.5, 19.5), 'KILL_OK2', '3.2', 'right')
    a.kreska([p11, (p11[0], 20.8), (29.5, 20.8)], 'ENDRV')
    a.zewnetrzna((29.5, 20.8), 'ENDRV', '1.2 · 3.2', 'right')
    a.kreska([p8, (29.0, p8[1]), (29.0, 23.4), (36.0, 23.4)], 'TLE9104_EN5')
    a.zewnetrzna((36.0, 23.4), 'TLE9104_EN5', '5.5 EN (dzielnik)', 'right')
    a.tekst((3.0, 37.9), 'PROFET rozrusznika: STARTER_CMD × KILL_OK2 × ENDRV  ·  pompa: PROFET_PUMP × ENDRV  ·  [B/C] EN TLE9104: EN_REQ × KILL_OK2 × ENDRV', fontsize=7.5, fontweight='bold')

    # ===================== U5202 (74HCT10) + Q5202: klucz masy cewki przekaźnika =====================
    K = a.ic('U5202', 'SN74ACT10\n-Q1', (55, 19.0), (8, 8.5), KEY_PINY, odstep={'L': 1.6, 'R': 1.1, 'T': 2.5, 'B': 2.5})
    ks = {'4': 'KILL_EN1', '5': 'STARTER_CMD', '1': 'START_N', '2': 'START_N', '13': 'START_N', '12': 'START_PRESSED',
          '3': 'START_PRESSED', '6': 'KEY_N', '9': 'KEY_N', '10': 'KEY_N', '11': 'KEY_N', '8': 'KEY_DRV', '14': 'VDD5', '7': 'GND'}
    for p, s_ in ks.items():
        a.pin('U5202', p, s_, K[p])
    xt2 = 47.5
    for p, cel in (('4', '3.2'), ('5', '2.2 PD10 (57)')):
        y = K[p][1]
        a.kreska([(xt2, y), K[p]], ks[p]); a.zewnetrzna((xt2, y), ks[p], cel, 'left')
    a.kropka((50.5, K['4'][1]), 'KILL_EN1')
    dw(a, 'R', 'R5207', (50.5, K['4'][1]), (50.5, K['4'][1] + 2.2), 'KILL_EN1', 'GND', '100 kΩ', 'L', fs=6.8)
    a.masa((50.5, K['4'][1] + 2.2), gora=True)
    xb2 = K['1'][0] - 0.8
    for p in ('1', '2', '13'):
        a.kreska([(xb2, K[p][1]), K[p]], 'START_N')
    a.kreska([(xb2, K['1'][1]), (xb2, K['13'][1])], 'START_N')
    a.kropka((xb2, K['2'][1]), 'START_N'); a.kropka((xb2, K['13'][1]), 'START_N')
    xr2 = K['12'][0] + 0.6
    a.kreska([K['12'], (xr2, K['12'][1]), (xr2, K['3'][1]), K['3']], 'START_PRESSED')
    for p in ('6', '9', '10', '11'):
        a.kreska([K[p], (xr2, K[p][1])], 'KEY_N')
    a.kreska([(xr2, K['6'][1]), (xr2, K['11'][1])], 'KEY_N')
    for p in ('9', '10'):
        a.kropka((xr2, K[p][1]), 'KEY_N')
    a.masa(K['7'])
    v = K['14']
    a.zasilanie((v[0], v[1] + 1.6), 'VDD5'); a.kreska([v, (v[0], v[1] + 1.6)], 'VDD5'); a.kropka((v[0], v[1] + 0.6), 'VDD5')
    dw(a, 'C', 'C5202', (v[0] + 0.6, v[1] + 0.6), (v[0] + 3.0, v[1] + 0.6), 'VDD5', 'GND', '100 nF', 'T', fs=6.8)
    a.kreska([(v[0], v[1] + 0.6), (v[0] + 0.6, v[1] + 0.6)], 'VDD5')
    a.masa((v[0] + 3.0, v[1] + 0.6))
    # 3Y → R5211 → bramka Q5202
    yk = K['8'][1]; xk = K['8'][0]
    dw(a, 'R', 'R5211', K['8'], (xk + 2.6, yk), 'KEY_DRV', 'KEY_G', '220 Ω', 'T', fs=6.8)
    xs = xk + 6.4
    e = elm.NFet(bulk=True).scale(1.8).reverse().anchor('source').at((xs, yk - 1.35))
    a.d.add(e); a.d.draw(show=False)
    Q = {k: (round(v_.x, 3), round(v_.y, 3)) for k, v_ in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, k, s_ in (('S', 'source', 'GND'), ('D', 'drain', 'RLY_N'), ('G', 'gate', 'KEY_G')):
        a.pin('Q5202', lit, s_, Q[k])
        a.ax.text(Q[k][0] + 0.2, Q[k][1] + 0.15, lit, fontsize=7, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    a.ax.text(xs + 0.8, Q['source'][1] - 0.9, 'Q5202 BUK9Y15-100E', fontsize=7.2, ha='left', va='center')
    xg = xk + 3.2
    a.kreska([(xk + 2.6, yk), Q['gate']], 'KEY_G'); a.kropka((xg, yk), 'KEY_G')
    dw(a, 'R', 'R5212', (xg, yk), (xg, yk - 2.4), 'KEY_G', 'GND', '100 kΩ', 'L', fs=6.8)
    a.masa((xg, yk - 2.4))
    a.masa(Q['source'])
    # dren → RLY_N; gaszenie D5203 + D5204 do OUT3
    d = Q['drain']; yr = d[1] + 2.0; xcl = d[0] - 1.5
    a.kreska([d, (d[0], yr)], 'RLY_N'); a.kropka((d[0], yr), 'RLY_N')
    a.kreska([(xcl, yr), (d[0] + 1.2, yr)], 'RLY_N')
    a.zewnetrzna((d[0] + 1.2, yr), 'RLY_N', '8.1', 'right')
    dw(a, 'D', 'D5203', (xcl, yr), (xcl, yr + 2.2), 'RLY_N', 'CLAMP_K', 'PNE20030EP-Q', 'L', piny=('A', 'K'), fs=6.8)
    dw(a, 'TVS', 'D5204', (xcl, yr + 4.4), (xcl, yr + 2.2), 'OUT3', 'CLAMP_K', 'SMCJ24AQ', 'L', piny=('A', 'K'), fs=6.8)
    a.kropka((xcl, yr + 2.2), 'CLAMP_K')
    a.kreska([(xcl, yr + 4.4), (d[0] + 1.2, yr + 4.4)], 'OUT3')
    a.zewnetrzna((d[0] + 1.2, yr + 4.4), 'OUT3', '5.1', 'right')
    a.tekst((44.0, 37.9), 'Klucz masy: START_SW × KILL_EN1 × STARTER_CMD', fontsize=7.5, fontweight='bold')

    # ===================== START_SW: przycisk, wybudzanie, przesuwnik =====================
    ys = 9.0
    a.zewnetrzna((9.0, ys), 'START_SW', '8.1 · 4.3', 'left')
    a.kropka((10.8, ys), 'START_SW')
    dw(a, 'R', 'R5201', (10.8, ys), (10.8, ys + 2.6), 'START_SW', 'VBAT_PROT', '20 kΩ', 'L', fs=6.8)
    a.zasilanie((10.8, ys + 2.6), 'VBAT_PROT')
    a.kropka((13.0, ys), 'START_SW')
    dw(a, 'C', 'C5204', (13.0, ys), (13.0, ys - 2.4), 'START_SW', 'GND', '1 µF', 'R', fs=6.8)
    a.masa((13.0, ys - 2.4))
    a.kropka((15.6, ys), 'START_SW')
    dw(a, 'D', 'D5202', (15.6, ys + 2.6), (15.6, ys), 'WAKE_SW', 'START_SW', 'BAS16-Q', 'R', piny=('A', 'K'), fs=6.8)
    a.kreska([(15.6, ys + 2.6), (15.6, ys + 5.0), (16.8, ys + 5.0)], 'WAKE_SW')
    a.zewnetrzna((16.8, ys + 5.0), 'WAKE_SW', '6.1 (wybudzenie)', 'right')
    xq = 20.5
    e = elm.NFet(bulk=True).scale(1.8).anchor('drain').at((xq, ys)).theta(90)
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v_.x, 3), round(v_.y, 3)) for k, v_ in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, k, s_ in (('D', 'drain', 'START_SW'), ('S', 'source', 'START_N'), ('G', 'gate', 'VDD5')):
        a.pin('Q5201', lit, s_, A[k])
    a.ax.text(A['drain'][0] + 0.2, ys - 0.9, 'Q5201 BVSS138L', fontsize=7.2, va='top')
    a.kreska([(9.0, ys), A['drain']], 'START_SW')
    g = A['gate']
    a.kreska([g, (g[0], g[1] + 0.8)], 'VDD5'); a.zasilanie((g[0], g[1] + 0.8), 'VDD5')
    s0 = A['source']; xpu = s0[0] + 2.0
    a.kropka((xpu, ys), 'START_N')
    dw(a, 'R', 'R5202', (xpu, ys), (xpu, ys + 2.6), 'START_N', 'VDD5', '10 kΩ', 'R', fs=6.8)
    a.zasilanie((xpu, ys + 2.6), 'VDD5')
    a.kreska([s0, (xb2 - 1.5, ys), (xb2 - 1.5, K['2'][1]), (xb2, K['2'][1])], 'START_N')
    a.tekst((3.0, 19.0), 'START_SW: przycisk START do masy (osobny przewód, decyzja Pawła 8.12.2026)', fontsize=7.5, fontweight='bold')

    a.uwagi += [
        'Rozrusznik wymaga dwóch kluczy (ECU-SAF-022): PROFET OUT3 (strona zasilania, arkusz 5.1) z U5201: STARTER_CMD × KILL_OK2 × ENDRV; '
        'klucz masy Q5202 z U5202: przycisk START (START_SW) × KILL_EN1 × STARTER_CMD. Bramki w osobnych układach. Zwarcie jednego klucza nie '
        'uruchomi rozrusznika bez fizycznie wciśniętego START (klucz masy) albo bez polecenia procesora przy RUN obu ścieżek (PROFET); STOP otwiera oba.',
        'Przycisk czytany z przewodu START_SW przez Q5201 (osobny od Q4301 procesora — procesor nie może udać wciśnięcia). U5202: bramka 1 odwraca '
        'START_N, bramka 2 to AND (NAND), bramka 3 odwraca wynik. D5202 przenosi wciśnięcie na WAKE_SW (wybudzenie), '
        'nie odwrotnie (decyzja Pawła 8.12.2026); od 12.12.2026 USB nie budzi ECU (arkusz 6.2).',
        'Kolejność wyłączania: R5208/C5203 opóźnia wejście PROFET o ≥ 49 µs, Q5202 wyłącza się w ok. 6 µs — przy zatrzymaniu przez firmware '
        '(5 s, 700 obr/min) albo przy STOP pierwszy otwiera się klucz masy i prąd cewki gaśnie w D5203 + D5204 (ok. 32 V na cewce, szybkie puszczanie). '
        'Gdy pierwszy wyłączy się PROFET (np. spadek ENDRV przy trzymanym START), prąd cewki płynie przez D5153 — przekaźnik puszcza wolniej.',
        'Wyjście rozrusznika — uniwersalne (ECU-PWR-013): dowolna cewka przekaźnika ≤ 6 A i ≤ 200 mH, ≤ 5 s. D5203 + D5204 na płytce między pinami cewki: '
        '≤ 3,6 J; Q5202: ≤ 1,3 W przez 5 s, VDS przy otwarciu ≤ 50 V przy 18 V i ≤ 67 V przy impulsie wejściowym (scripts/rozrusznik.py).',
        'Ściąganie wejść (ECU-SAF-016): STARTER_CMD R5205, PROFET_PUMP R5206, KILL_EN1 R5207; START_N podciągnięty (R5202) = puszczony; KILL_OK2 '
        'i ENDRV — R3241, R3242 (arkusz 3.2); TLE9104_EN_REQ R5213. Wyjścia: STARTER_IN R5209, PUMP_IN R5210, bramka Q5202 R5212, TLE9104_EN5 — dzielnik na 5.5.',
        'Uśpienie: R5201 i R6104 do VBAT_PROT bez prądu przy puszczonym przycisku; Q5201 zatkany (VDD5 = 0) — upływ ≤ 1 µA; U5201, U5202 bez '
        'zasilania. Pojemność VDD5: +0,2 µF.',
    ]
    for p, t in [('1', 'STARTER_CMD (PD10).'), ('2', 'KILL_OK2 — RUN ścieżki 2.'), ('13', 'ENDRV.'), ('4', 'ENDRV.'), ('5', 'ENDRV (trzecie wejście bramki pompy).'),
                 ('3', 'PROFET_PUMP (PE10).'), ('12', '1Y → R5208 → STARTER_IN.'), ('6', '2Y → PUMP_IN.'), ('8', '3Y → TLE9104_EN5 (5.5).'),
                 ('14', 'VDD5.'), ('9', 'TLE9104_EN_REQ (PD11), R5213 do masy.'), ('10', 'KILL_OK2 — RUN ścieżki 2.'), ('11', 'ENDRV.'), ('7', 'Masa.')]:
        U('U5201', p, t)
    for p, t in [('4', 'KILL_EN1 — RUN ścieżki 1.'), ('5', 'STARTER_CMD (PD10).'), ('1', 'START_N.'), ('2', 'START_N.'), ('13', 'START_N.'),
                 ('12', '1Y = START_PRESSED.'), ('3', 'START_PRESSED.'), ('6', '2Y = KEY_N.'), ('9', 'KEY_N.'), ('10', 'KEY_N.'), ('11', 'KEY_N.'),
                 ('8', '3Y → R5211 → bramka Q5202.'), ('14', 'VDD5.'), ('7', 'Masa.')]:
        U('U5202', p, t)
    U('Q5202', 'D', 'RLY_N — minus cewki przekaźnika (złącze).'); U('Q5202', 'S', 'Masa mocy.'); U('Q5202', 'G', 'KEY_G przez R5211.')
    U('Q5201', 'D', 'START_SW.'); U('Q5201', 'S', 'START_N.'); U('Q5201', 'G', 'VDD5 — bez zasilania zatkany.')
    for s_, t in [('STARTER_CMD', 'Polecenie rozrusznika z procesora (PD10) — do obu kluczy.'), ('KILL_OK2', 'RUN ścieżki 2 (3.2).'),
                  ('KILL_EN1', 'RUN ścieżki 1 (3.2).'), ('ENDRV', 'Zezwolenie PMIC.'), ('PROFET_PUMP', 'Polecenie pompy (PE10).'),
                  ('ST_GATE', 'Wyjście bramki PROFET rozrusznika przed opóźnieniem.'), ('STARTER_IN', 'Wejście PROFET rozrusznika (5.1).'),
                  ('PUMP_IN', 'Wejście PROFET pompy (5.1).'), ('TLE9104_EN_REQ', '[B/C] Żądanie zezwolenia TLE9104 z procesora (PD11).'),
                  ('TLE9104_EN5', '[B/C] Zezwolenie TLE9104 (logika 5 V) → dzielnik 10 k / 15 k na arkuszu 5.5.'), ('KEY_N', 'Zanegowane zezwolenie klucza masy.'), ('KEY_DRV', 'Wyjście bramki klucza masy.'),
                  ('KEY_G', 'Bramka Q5202.'), ('RLY_N', 'Minus cewki przekaźnika rozrusznika.'), ('CLAMP_K', 'Między D5203 a D5204.'),
                  ('OUT3', 'Plus cewki — wyjście PROFET (5.1).'), ('START_SW', 'Przewód przycisku START (do masy).'), ('WAKE_SW', 'Wybudzanie TJA1043 (6.1).'),
                  ('START_N', 'Niski = START wciśnięty (z Q5201).'), ('START_PRESSED', 'Wysoki = START wciśnięty (wewnątrz U5202).'),
                  ('VDD5', 'Szyna 5 V.'), ('VBAT_PROT', 'Za ochroną wejścia.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(s_, t)
    return a
