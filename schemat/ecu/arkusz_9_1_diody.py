"""Arkusz 9.1 — Diody serwisowe (ECU-DIA-006).

Decyzje Pawła 2.12.2026 (12 diod, znaczenie, kolory) i 3.12.2026 (test diod, polaryzacje pinów procesora, niebieskie z 5 V);
tabela stanów — produkt.md 3.5, wzory firmware — firmware.md E.1. Zasady: diody nie zmieniają sygnałów, które pokazują,
ani poboru w uśpieniu (zasilane z szyn PMIC, z VBUS albo z kondensatora zapłonowego); bufory na KILL_EN1, KILL_OK2, ENDRV
z rezystorem bramki 1 MΩ (pojedyncza usterka tranzystora ≤ 3,4 µA na sygnale); dioda HV wyłącznie informacyjna.
Nazwy sieci i oznaczenia diod (sitodruk) po angielsku — decyzja Pawła 21.12.2026.
Obliczenia: scripts/diody_serwisowe.py.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '9.1', 'Diody serwisowe'
REW, DATA = 'D', '2026-12-22'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
SD = 'scripts/diody_serwisowe.py'
R06 = 'do doboru (O-063)'
DIODA_DO_ZATW = 'zatwierdzona przez Pawła 21.12.2026'
ROHM_D15 = ('ROHM SML-D15xWT86C (AEC-Q102, −40…+100 °C, AlGaInP, 1608, jedna klasa jasności; VF typ. 2,0–2,1 V przy 20 mA, '
            'przy 1 mA 1,75–1,95 V; IF ≤ 35 mA, VR 5 V)')
ROHM_B = 'ROHM SMLD12BN1WT86C (AEC-Q102, −40…+100 °C, InGaN 470 nm, 1608; VF typ. 2,9 V przy 5 mA, przy 1 mA 2,55–2,85 V)'
BSS = ('onsemi BVSS138LT1G (AEC-Q101): VDS 50 V, VGS ±20 V, VGSth 0,85–1,5 V, IDSS ≤ 0,5 µA, RDSon ≤ 3,5 Ω przy 5 V; '
       'ta sama część co Q4301, Q5301')
BSS84 = ('Nexperia BSS84AK (AEC-Q101): −50 V, VGS ±20 V, VGSth −1,1…−2,1 V, IDSS ≤ 1 µA (25 °C), ≤ 2 µA (150 °C); '
         'ta sama część co Q4401 (zatwierdzona 5.12.2026)')
KOA = 'KOA HV73V2BTTD3903F (HV73V2B, AEC-Q200, 800 V, 0,33 W) — jak R3104–R3106'


def dw(a, rodzaj, ref, p, q, sp, sq, opis, gdzie='T', fs=7.0):
    """Dwójnik z opisem obok środka. 'LED' i 'Dsi': anoda w p, katoda w q (piny A, K)."""
    e = {'R': elm.Resistor, 'C': elm.Capacitor, 'LED': elm.LED, 'Dsi': elm.Diode}[rodzaj]().endpoints(p, q)
    a.d.add(e)
    piny = ('A', 'K') if rodzaj in ('LED', 'Dsi') else ('1', '2')
    a.pin(ref, piny[0], sp, p); a.pin(ref, piny[1], sq, q)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    t = f'{ref}\n{opis}'
    if gdzie == 'L':
        a.ax.text(mx - 0.6, my, t, ha='right', va='center', fontsize=fs)
    elif gdzie == 'R':
        a.ax.text(mx + 0.6, my, t, ha='left', va='center', fontsize=fs)
    elif gdzie == 'B':
        a.ax.text(mx, my - 0.5, t, ha='center', va='top', fontsize=fs)
    else:
        a.ax.text(mx, my + (1.0 if rodzaj == 'LED' else 0.5), t, ha='center', va='bottom', fontsize=fs)


def fet(a, ref, rodzaj, bramka, siec, opis):
    """Bramka z lewej w punkcie `bramka`; N: dren u góry, źródło na dole; P: źródło u góry, dren na dole."""
    e = (elm.NFet if rodzaj == 'N' else elm.PFet)(bulk=True).scale(1.8).reverse().anchor('gate').at(bramka).theta(0)
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for k, lit in (('drain', 'D'), ('source', 'S'), ('gate', 'G')):
        a.pin(ref, lit, siec[k], A[k])
        a.ax.text(A[k][0] + 0.15, A[k][1] + 0.2, lit, fontsize=6.5, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    a.ax.text(A['drain'][0] + 0.7, (A['drain'][1] + A['source'][1]) / 2, f'{ref}\n{opis}', fontsize=7, va='center')
    return A


def masa_zap(a, xy):
    a.d.add(elm.Ground().at(xy))
    a.ax.text(xy[0] + 0.5, xy[1] - 0.5, 'GND_IGN', fontsize=6, color='#b45309')
    a._punkt(xy, 'GND_IGN')


def elementy(E):
    zw = 'żółtozielona 571 nm'
    for ref, nazwa, kol, czesc in (('D9101', '3V3', zw, 'SML-D15MWT86C'), ('D9102', '5V', zw, 'SML-D15MWT86C'),
                                   ('D9103', 'VSEN', zw, 'SML-D15MWT86C'), ('D9109', 'RUN', zw, 'SML-D15MWT86C'),
                                   ('D9106', 'ENDRV', 'żółta 590 nm', 'SML-D15YWT86C'), ('D9107', 'KILL1', 'żółta 590 nm', 'SML-D15YWT86C'),
                                   ('D9108', 'KILL2', 'żółta 590 nm', 'SML-D15YWT86C'), ('D9110', 'ERR', 'czerwona 630 nm', 'SML-D15VWT86C'),
                                   ('D9111', 'IGN', 'pomarańczowa 605 nm', 'SML-D15DWT86C')):
        E(ref, f'LED {kol}', f'ROHM {czesc} — {DIODA_DO_ZATW}', '0603',
          f'{ROHM_D15}. Dioda {nazwa} (produkt.md 3.5); prąd 0,7–1,1 mA ({SD} p. 1)')
    E('D9112', 'LED czerwona 630 nm', f'ROHM SML-D15VWT86C — {DIODA_DO_ZATW}', '0603',
      f'{ROHM_D15}. Dioda HV (produkt.md 3.5): 31 µA przy 50 V, 0,19 mA przy 300 V, 0,38 mA przy napięciu projektowym 600 V — wyłącznie informacyjna; '
      f'jasność rośnie z napięciem ({SD} p. 5)')
    for ref, nazwa in (('D9104', 'USB'), ('D9105', 'CAN')):
        E(ref, 'LED niebieska 470 nm', f'ROHM SMLD12BN1WT86C — {DIODA_DO_ZATW}', '0603',
          f'{ROHM_B}. Dioda {nazwa}; niebieska tylko z 5 V (decyzja 3.12.2026); prąd 0,7–1,2 mA ({SD} p. 1)')
    E('R9101', '1,5 kΩ 1 %', R06, '0603', f'3V3: (3,2–3,4 V − VF) / 1,5 kΩ = 0,83–1,10 mA ({SD} p. 1)')
    E('R9102', '3,3 kΩ 1 %', R06, '0603', f'5V: 0,89–1,02 mA ({SD} p. 1)')
    E('R9103', '3,3 kΩ 1 %', R06, '0603', f'VSEN: obciążenie VSOUT1 ≤ 1,0 mA (ograniczenie prądu PMIC ≥ 100 mA) ({SD} p. 1)')
    E('R9104', '2,2 kΩ 1 %', R06, '0603', f'USB: VBUS 4,4–5,25 V → 0,70–1,23 mA, z kabla — nie z akumulatora ({SD} p. 1)')
    E('R9105', '10 kΩ 1 %', R06, '0603',
      f'Bramka Q9101 z CAN_RXD: izoluje pojemność bramki od RXD; pojedyncza usterka Q9101 (G–S, G–D) obciąża RXD ≤ 0,34 mA ({SD} p. 4)')
    E('R9106', '330 Ω 1 %', R06, '0603', f'Ładowanie C9101 z VDD3_3 przez Q9101: τ = 34 µs, szczyt 10 mA w impulsie ({SD} p. 4)')
    E('C9101', '100 nF 16 V X7R', R06, '0603',
      f'Wydłużenie impulsu: najkrótsza ramka (40 µs dominujących) → 2,2 V, dioda świeci 9–22 ms; ramka 8 B → 16–30 ms ({SD} p. 4)')
    E('R9107', '220 kΩ 1 %', R06, '0603',
      f'Rozładowanie C9101: τ = 22 ms; upływ Q9101 ≤ 2 µA (150 °C) × 220 kΩ = 0,44 V < VGSth min Q9102 ({SD} p. 4)')
    E('R9108', '2,2 kΩ 1 %', R06, '0603', f'CAN: 0,93–1,16 mA z VDD5 ({SD} p. 1)')
    for ref, syg in (('R9109', 'ENDRV'), ('R9111', 'KILL_EN1'), ('R9113', 'KILL_OK2')):
        E(ref, '1,0 MΩ 1 %', R06, '0603',
          f'Bramka bufora z {syg} (reguła produkt.md 3.5): zwarcie G–S albo G–D tranzystora obciąża sygnał ≤ 3,4 µA → zmiana poziomu '
          f'≤ 7,5 mV przy podciągnięciu 2,2 kΩ (ENDRV: ≤ 20 mV przy 6 kΩ) wobec 250 µA dopuszczalnych w scripts/kill_progi.py ({SD} p. 3)')
    for ref in ('R9110', 'R9112', 'R9114'):
        E(ref, '3,3 kΩ 1 %', R06, '0603', f'Dioda żółta z VDD5: 0,89–1,01 mA ({SD} p. 1)')
    E('R9115', '1,5 kΩ 1 %', R06, '0603', f'RUN z PA9 (VOH 3,05–3,4 V przy 1 mA): 0,73–1,10 mA ({SD} p. 1)')
    E('R9116', '100 kΩ 1 %', R06, '0603',
      'PA9 do masy (decyzja 2.12.2026, arkusz 2.2): w resecie PA9 = UCPD1_DBCC1 — stan wysoki włączałby 5,1 kΩ do masy na PB6 '
      '(PROFET2_DEN); firmware ustawia UCPD1_DBDIS jako pierwszą czynność (firmware.md A.4). Obciążenie PA9 0,034 mA')
    E('R9117', '1,5 kΩ 1 %', R06, '0603',
      f'ERR z VDD3_3 do PA15 (aktywny niski): 0,83–1,10 mA. W resecie PA15 = JTDI z podciągnięciem → zgaszona ({SD} p. 1)')
    E('R9118', '1,5 kΩ 1 %', R06, '0603', f'IGN z PB10 (aktywny wysoki): 0,73–1,10 mA; w resecie wejście → zgaszona ({SD} p. 1)')
    for ref, opis in (('Q9101', 'P-MOSFET — klucz ładowania C9101 przy stanie dominującym RXD (VGS −3,3 V); RXD recesywny = VDD3_3 → VGS 0, zatkany'),
                      ):
        E(ref, 'BSS84AK', 'Nexperia BSS84AK,215 — jak Q4401', 'SOT23', f'{BSS84}. {opis}')
    for ref, opis in (('Q9102', 'dioda CAN — bramka z węzła wydłużenia CAN_STR'), ('Q9103', 'bufor ENDRV'),
                      ('Q9104', 'bufor KILL_EN1 (ścieżka 1)'), ('Q9105', 'bufor KILL_OK2 (ścieżka 2)')):
        E(ref, 'BVSS138L', 'onsemi BVSS138LT1G — jak Q4301', 'SOT23',
          f'{BSS}. {opis}; sygnał wysoki 3,2–3,4 V ≥ 2× VGSth maks.; dren ≤ 5,1 V')
    for ref in ('R9119', 'R9120', 'R9121', 'R9122'):
        E(ref, '390 kΩ 1 % 0,33 W, 800 V', KOA, '1206',
          f'Łańcuch diody HV 4 × 390 kΩ: przy napięciu projektowym 600 V (ECU-IGN-027) 150 V i 58 mW na rezystor (≤ 50 % z 330 mW, ≤ 800 V); '
          f'0,19 mA przy 300 V, 0,38 mA przy 600 V. Ta sama część co łańcuch rozładowujący (BOM) ({SD} p. 5)')
    E('D9113', 'BAS16-Q', 'Nexperia BAS16-Q — jak arkusz 3.2', 'SOT23',
      f'Antyrównolegle na D9112: ujemny przerzut kondensatora po iskrze ≤ 0,32 mA omija diodę LED (VR 5 V) ({SD} p. 5)')


def kanal_poziomy(a, y, zrodlo, ref_r, opis_r, ref_d, opis_d, siec_ra, koniec='GND', siec_k=None, tag_k=None):
    """Kanał poziomy: źródło (szyna albo etykieta) w x = 12 → R → dioda → masa albo etykieta."""
    x0, x1, x2 = 12.0, 16.0, 20.0
    siec_zr, cel = zrodlo
    if cel is None:
        a.zasilanie((x0, y), siec_zr)
    else:
        a.zewnetrzna((x0, y), siec_zr, cel, 'left')
    dw(a, 'R', ref_r, (x0, y), (x1, y), siec_zr, siec_ra, opis_r)
    siec_k = siec_k or koniec
    dw(a, 'LED', ref_d, (x1, y), (x2, y), siec_ra, siec_k, opis_d)
    if koniec == 'GND':
        a.masa((x2, y))
    else:
        a.kreska([(x2, y), (x2 + 2, y)], siec_k)
        a.zewnetrzna((x2 + 2, y), siec_k, tag_k, 'right')


def bufor(a, y, ref_rg, syg, cel, ref_q, opis_q, ref_d, opis_d, ref_r, siec_g, siec_d, siec_a):
    """Bufor: etykieta → R bramki 1 MΩ → N-MOSFET; dren → dioda ← R ← VDD5."""
    a.zewnetrzna((36, y), syg, cel, 'left')
    a.kreska([(36, y), (37, y)], syg)
    dw(a, 'R', ref_rg, (37, y), (41, y), syg, siec_g, '1,0 MΩ')
    Q = fet(a, ref_q, 'N', (41, y), {'gate': siec_g, 'drain': siec_d, 'source': 'GND'}, opis_q)
    a.masa(Q['source'])
    d = Q['drain']; yl = d[1] + 1.2
    a.kreska([d, (d[0], yl)], siec_d)
    dw(a, 'LED', ref_d, (d[0] + 4.5, yl), (d[0], yl), siec_a, siec_d, opis_d)
    dw(a, 'R', ref_r, (d[0] + 8.5, yl), (d[0] + 4.5, yl), 'VDD5', siec_a, '3,3 kΩ' if ref_d != 'D9105' else '2,2 kΩ')
    a.zasilanie((d[0] + 8.5, yl), 'VDD5')
    return Q


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    elementy(a.element)

    # ---------------- kanały z szyn, USB i z procesora (lewa kolumna) ----------------
    a.tekst((1.0, 37.6), 'Z szyn, z VBUS i z procesora', fontsize=8, weight='bold')
    kanal_poziomy(a, 35.0, ('VDD3_3', None), 'R9101', '1,5 kΩ', 'D9101', '3V3', 'LED_3V3_A')
    kanal_poziomy(a, 31.0, ('VDD5', None), 'R9102', '3,3 kΩ', 'D9102', '5V', 'LED_5V_A')
    kanal_poziomy(a, 27.0, ('VSOUT1', None), 'R9103', '3,3 kΩ', 'D9103', 'VSEN', 'LED_VSEN_A')
    kanal_poziomy(a, 23.0, ('USB_VBUS', '6.2'), 'R9104', '2,2 kΩ', 'D9104', 'USB', 'LED_USB_A',
                  koniec='tag', siec_k='GND_USB', tag_k='6.2 (strona laptopa)')
    kanal_poziomy(a, 19.0, ('LED_IGN', '2.2 PB10 (47)'), 'R9118', '1,5 kΩ', 'D9111', 'IGN', 'LED_IGN_A')
    kanal_poziomy(a, 15.0, ('VDD3_3', None), 'R9117', '1,5 kΩ', 'D9110', 'ERR', 'LED_ERR_A',
                  koniec='tag', siec_k='LED_ERR', tag_k='2.2 PA15 (78)')
    # STAN: PA9 z rezystorem do masy
    y = 11.0
    a.zewnetrzna((10.0, y), 'LED_RUN', '2.2 PA9 (70)', 'left')
    a.kreska([(10.0, y), (12.0, y)], 'LED_RUN')
    a.kropka((11.0, y), 'LED_RUN')
    dw(a, 'R', 'R9116', (11.0, y), (11.0, y - 3.5), 'LED_RUN', 'GND', '100 kΩ', 'L')
    a.masa((11.0, y - 3.5))
    dw(a, 'R', 'R9115', (12.0, y), (16.0, y), 'LED_RUN', 'LED_RUN_A', '1,5 kΩ')
    dw(a, 'LED', 'D9109', (16.0, y), (20.0, y), 'LED_RUN_A', 'GND', 'RUN')
    a.masa((20.0, y))

    # ---------------- bufory sygnałów bezpieczeństwa ----------------
    a.tekst((29.0, 37.6), 'Bufory — dioda nie leży w torze sygnału, bramka przez 1 MΩ', fontsize=8, weight='bold')
    bufor(a, 32.0, 'R9111', 'KILL_EN1', '3.2', 'Q9104', 'BVSS138L', 'D9107', 'KILL1', 'R9112', 'KILL1_G', 'KILL1_D', 'KILL1_A')
    bufor(a, 25.5, 'R9113', 'KILL_OK2', '3.2', 'Q9105', 'BVSS138L', 'D9108', 'KILL2', 'R9114', 'KILL2_G', 'KILL2_D', 'KILL2_A')
    bufor(a, 19.0, 'R9109', 'ENDRV', '1.2 · 2.2 PE5 (4)', 'Q9103', 'BVSS138L', 'D9106', 'ENDRV', 'R9110', 'ENDRV_G', 'ENDRV_LD', 'ENDRV_LA')

    # ---------------- CAN: wydłużenie impulsu RXD ----------------
    a.tekst((36.5, 15.0), 'CAN — wydłużenie impulsu RXD (dominujący = niski)', fontsize=8, weight='bold')
    y = 10.0
    a.zewnetrzna((36, y), 'CAN_RXD', '6.1 · 2.2 PD0 (82)', 'left')
    a.kreska([(36, y), (37, y)], 'CAN_RXD')
    dw(a, 'R', 'R9105', (37, y), (40, y), 'CAN_RXD', 'CAN_LED_G', '10 kΩ')
    P = fet(a, 'Q9101', 'P', (40, y), {'gate': 'CAN_LED_G', 'source': 'VDD3_3', 'drain': 'CAN_LED_P'}, 'BSS84AK')
    s = P['source']
    a.kreska([s, (s[0], s[1] + 1.0)], 'VDD3_3')
    a.zasilanie((s[0], s[1] + 1.0), 'VDD3_3')
    dr = P['drain']; yb = dr[1] - 1.0
    a.kreska([dr, (dr[0], yb)], 'CAN_LED_P')
    xn = dr[0] + 4.0
    dw(a, 'R', 'R9106', (dr[0], yb), (xn, yb), 'CAN_LED_P', 'CAN_STR', '330 Ω', 'B')
    a.kropka((xn, yb), 'CAN_STR')
    xc = xn + 4.5
    a.kreska([(xn, yb), (xc, yb)], 'CAN_STR')
    a.kropka((xc, yb), 'CAN_STR')
    dw(a, 'C', 'C9101', (xn, yb), (xn, yb - 3.5), 'CAN_STR', 'GND', '100 nF', 'R')
    a.masa((xn, yb - 3.5))
    dw(a, 'R', 'R9107', (xc, yb), (xc, yb - 3.5), 'CAN_STR', 'GND', '220 kΩ', 'R')
    a.masa((xc, yb - 3.5))
    xg = xc + 2.5
    a.kreska([(xc, yb), (xg, yb)], 'CAN_STR')
    Q = fet(a, 'Q9102', 'N', (xg, yb), {'gate': 'CAN_STR', 'drain': 'CAN_LED_D', 'source': 'GND'}, 'BVSS138L')
    a.masa(Q['source'])
    d = Q['drain']; yl = d[1] + 1.2
    a.kreska([d, (d[0], yl)], 'CAN_LED_D')
    dw(a, 'LED', 'D9105', (d[0] + 4.5, yl), (d[0], yl), 'CAN_LED_A', 'CAN_LED_D', 'CAN')
    dw(a, 'R', 'R9108', (d[0] + 8.5, yl), (d[0] + 4.5, yl), 'VDD5', 'CAN_LED_A', '2,2 kΩ')
    a.zasilanie((d[0] + 8.5, yl), 'VDD5')

    # ---------------- dioda HV (strefa WN) ----------------
    x, y0 = 70.0, 36.0
    a.ax.add_patch(__import__('matplotlib').patches.Rectangle((65.0, 15.0), 14.5, 23.0, fill=False, ls='--', lw=0.8, ec='#b45309'))
    a.tekst((65.3, 37.3), 'STREFA WN (ECU-IGN-027)', fontsize=7.5, color='#b45309', weight='bold')
    a.zewnetrzna((x, y0), 'CAP_HV', '3.1 · 3.3', 'left')
    sieci = ['CAP_HV', 'LED_HV_1', 'LED_HV_2', 'LED_HV_3', 'LED_HV_A']
    for i, ref in enumerate(('R9119', 'R9120', 'R9121', 'R9122')):
        dw(a, 'R', ref, (x, y0 - 3.2 * i), (x, y0 - 3.2 * (i + 1)), sieci[i], sieci[i + 1], '390 kΩ 800 V', 'L')
    ya = y0 - 12.8
    yk = ya - 4.0
    a.kropka((x, ya), 'LED_HV_A')
    dw(a, 'LED', 'D9112', (x, ya), (x, yk), 'LED_HV_A', 'GND_IGN', 'HV', 'L')
    a.kropka((x, yk), 'GND_IGN')
    xd = x + 3.5
    a.kreska([(x, ya), (xd, ya)], 'LED_HV_A')
    a.kreska([(x, yk), (xd, yk)], 'GND_IGN')
    dw(a, 'Dsi', 'D9113', (xd, yk), (xd, ya), 'GND_IGN', 'LED_HV_A', 'BAS16-Q', 'R')
    a.kreska([(x, yk), (x, yk - 1.0)], 'GND_IGN')
    masa_zap(a, (x, yk - 1.0))
    a.tekst((65.3, 16.0), 'Sitodruk: „OFF ≠ NO VOLTAGE”\nŁańcuch poza ECU-IGN-026 i -028', fontsize=6.5, color='#b45309')

    a.tekst((1.0, 1.0), 'Jedenaście diod w jednym rzędzie przy krawędzi płytki obok J2101 (SWD), opisy na sitodruku; dioda HV w strefie WN przy C3101. '
            'Wszystkie diody zgaszone w uśpieniu (szyny PMIC wyłączone) — bilans uśpienia bez zmian.', fontsize=6.5, color='#b45309')

    a.uwagi += [
        'Obsadzenie (21.12.2026, krok BOM): dioda HV z łańcuchem (D9112, D9113, R9119–R9122) tylko w wariancie A — węzeł CAP_HV istnieje tylko w A (produkt.md 3.3).',
        'Znaczenie i stany diod — produkt.md 3.5; wzory RUN, ERR, IGN — firmware.md E.1 (test diod 0,5 s po starcie). Iskra możliwa tylko, gdy świecą '
        'jednocześnie IGN, ENDRV, KILL1, KILL2 i HV; IGN pokazuje polecenie procesora, nie iskrę. KILL1 i KILL2 zmieniają się razem — rozbieżność = usterka ścieżki.',
        'Bufory KILL_EN1, KILL_OK2, ENDRV: N-MOSFET z bramką przez 1 MΩ, dioda w obwodzie drenu z VDD5. Pojedyncza usterka tranzystora (zwarcie G–S, G–D) '
        'obciąża sygnał ≤ 3,4 µA — zmiana poziomu ≤ 7,5 mV (2,2 kΩ) / ≤ 20 mV (ENDRV, 6 kΩ wewn.); progi okna kill bez zmian (scripts/kill_progi.py: obciążenie do 250 µA). '
        'Zwarcie D–S: dioda świeci stale — fałszywe wskazanie, sygnał bez zmian.',
        'CAN: stan dominujący RXD (niski) otwiera Q9101 i ładuje C9101 z VDD3_3 przez 330 Ω; C9101 rozładowuje 220 kΩ (τ 22 ms). Najkrótsza ramka przy 500 kbit/s '
        'daje błysk 9–22 ms, ramka 8 B 16–30 ms. Magistrala zablokowana w stanie dominującym = dioda świeci ciągle. RXD do procesora bez zmian (bramka przez 10 kΩ).',
        'Dioda HV: 4 × 390 kΩ (KOA HV73V2B, jak łańcuch rozładowujący) do GND_IGN, BAS16-Q antyrównolegle. Przy 300 V 0,19 mA; przy napięciu projektowym 600 V 150 V i 58 mW na rezystor. '
        'Nie jest dowodem rozładowania (ECU-IGN-026, -029); świeci > 5 s po zatrzymaniu wału = nie działa łańcuch rozładowujący. Test negatywny T-DIA-006: czas rozładowania '
        'bez łańcucha diody nadal ≤ 5 s do 60 V.',
        'Diody: ROHM SML-D15xWT86C i SMLD12BN1WT86C (AEC-Q102, −40…+100 °C) — zatwierdzone przez Pawła 21.12.2026. Ryzyko zakupu (O-063) — Mouser 20.12.2026: SML-D15DWT86C i SML-D15VWT86C '
        '„fabryka nie przyjmuje zamówień” (zapas 7820 i 753 szt., 53 tyg.); ROHM: SML-D15MW(C), SML-D15YW(C) „Recommended”, SMLD12BN1W(C) „Active”. '
        'Rezystory diod liczone dla VF przy 1 mA z charakterystyk — po zatwierdzeniu i pomiarze na prototypie (jasność) wartości mogą się zmienić tylko w BOM.',
    ]

    U = a.uzasadnij
    for ref, s_, t in (('Q9101', 'S', 'VDD3_3 — poziom RXD (VIO TJA1043 = VDD3_3), zatkany przy RXD wysokim.'),
                       ('Q9101', 'G', 'CAN_RXD przez R9105 10 kΩ.'), ('Q9101', 'D', 'Ładowanie C9101 przez R9106.'),
                       ('Q9102', 'G', 'Węzeł wydłużenia CAN_STR.'), ('Q9102', 'D', 'Katoda D9105.'), ('Q9102', 'S', 'Masa.'),
                       ('Q9103', 'G', 'ENDRV przez R9109 1 MΩ.'), ('Q9103', 'D', 'Katoda D9106.'), ('Q9103', 'S', 'Masa.'),
                       ('Q9104', 'G', 'KILL_EN1 przez R9111 1 MΩ.'), ('Q9104', 'D', 'Katoda D9107.'), ('Q9104', 'S', 'Masa.'),
                       ('Q9105', 'G', 'KILL_OK2 przez R9113 1 MΩ.'), ('Q9105', 'D', 'Katoda D9108.'), ('Q9105', 'S', 'Masa.')):
        U(ref, s_, t)
    for s_, t in [('VDD3_3', 'Szyna 3,3 V PMIC (arkusz 1.2) — diody 3V3, BŁĄD, ładowanie wydłużenia CAN.'),
                  ('VDD5', 'Szyna 5 V PMIC (arkusz 1.2) — dioda 5V i diody za buforami (niebieska CAN tylko z 5 V).'),
                  ('VSOUT1', 'Zasilanie czujników w wiązce (arkusz 1.2) — dioda VSEN.'),
                  ('USB_VBUS', 'VBUS z kabla po stronie laptopa izolatora (arkusz 6.2) — dioda USB świeci także przy uśpionym ECU.'),
                  ('GND_USB', 'Masa strony laptopa (arkusz 6.2) — powrót diody USB, izolowana od GND.'),
                  ('CAN_RXD', 'RXD TJA1043 (arkusz 6.1) do PD0 — tylko bramka Q9101 przez 10 kΩ.'),
                  ('ENDRV', 'Zezwolenie PMIC (arkusz 1.2, podciągnięcie wewn. 3–6 kΩ) — tylko bramka Q9103 przez 1 MΩ.'),
                  ('KILL_EN1', 'Wyjście ścieżki 1 kill (arkusz 3.2, podciągnięcie 2,2 kΩ) — tylko bramka Q9104 przez 1 MΩ.'),
                  ('KILL_OK2', 'Wyjście ścieżki 2 kill (arkusz 3.2, podciągnięcie 2,2 kΩ) — tylko bramka Q9105 przez 1 MΩ.'),
                  ('LED_RUN', 'PA9 (aktywny wysoki) — R9116 do masy (UCPD dead battery).'),
                  ('LED_ERR', 'PA15 (aktywny niski, JTDI z podciągnięciem w resecie).'),
                  ('LED_IGN', 'PB10 (aktywny wysoki).'),
                  ('CAP_HV', 'Kondensator zapłonowy (arkusz 3.1) — łańcuch diody HV.'),
                  ('GND_IGN', 'Masa zapłonu (wyspa WN, arkusz 3.1, NT3101) — powrót diody HV bez przejścia przez granicę stref.'),
                  ('CAN_LED_G', 'Bramka Q9101.'), ('CAN_LED_P', 'Dren Q9101 — przed R9106.'), ('CAN_STR', 'Węzeł wydłużenia impulsu (C9101, R9107, bramka Q9102).'),
                  ('CAN_LED_D', 'Dren Q9102 — katoda D9105.'), ('CAN_LED_A', 'Anoda D9105.'),
                  ('KILL1_G', 'Bramka Q9104.'), ('KILL1_D', 'Dren Q9104.'), ('KILL1_A', 'Anoda D9107.'),
                  ('KILL2_G', 'Bramka Q9105.'), ('KILL2_D', 'Dren Q9105.'), ('KILL2_A', 'Anoda D9108.'),
                  ('ENDRV_G', 'Bramka Q9103.'), ('ENDRV_LD', 'Dren Q9103.'), ('ENDRV_LA', 'Anoda D9106.'),
                  ('LED_3V3_A', 'Anoda D9101.'), ('LED_5V_A', 'Anoda D9102.'), ('LED_VSEN_A', 'Anoda D9103.'), ('LED_USB_A', 'Anoda D9104.'),
                  ('LED_IGN_A', 'Anoda D9111.'), ('LED_ERR_A', 'Anoda D9110.'), ('LED_RUN_A', 'Anoda D9109.'),
                  ('LED_HV_1', 'Łańcuch diody HV.'), ('LED_HV_2', 'Łańcuch diody HV.'), ('LED_HV_3', 'Łańcuch diody HV.'),
                  ('LED_HV_A', 'Anoda D9112, katoda D9113.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(s_, t)
    return a
