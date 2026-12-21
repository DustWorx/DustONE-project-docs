"""Arkusz 3.5 — Stopień zapłonu TCI [B/C], część 2: stopień mocy — IGBT STGB25N40LZAG, LVC, sterowanie bramki, ograniczenie prądu.

Decyzje Pawła 6.12.2026: LVC na stałe (uzbrojone z budowy układu), odniesione do akumulatora — kolektor ≤ U_akum + 17–26 V
(MMBTA92Q, BZX84-C20-Q do VBAT_IN; zastępuje Zener 27 V do masy, który przy zrzucie obciążenia załączał IGBT) i ograniczenie mocy
(BZX84-C22-Q + 2 × 22 kΩ z kolektora do bazy Q3502); wartości zatwierdzone 6.12.2026;
zamierzona iskra = silne ściągnięcie bramki Q3505 (TCI_HG z arkusza 3.4); usterka = bramkę trzyma tylko RGE i Zener;
ograniczenie prądu 7–11 A tranzystorem BC847B-Q na boczniku 68 mΩ (zatwierdzone); PC0 = prąd cewki (R3510, tylko B/C).
Sterowanie bramki z VDD6 przez BC807-40-Q (zatwierdzone 6.12.2026: wyjście AHCT przez diodę daje VGE < 4 V przy 7 A).
Arkusz obsadzany tylko w wariantach B/C (produkt.md 3.3). Obliczenia: scripts/tci.py.
Źródła: Diodes MMBTA92Q (DS30060: VCEO/VCBO −300 V, VEBO −5 V, IC −500 mA, hFE ≥ 25 przy 1 i 30 mA, ≥ 40 przy 10 mA, AEC-Q101);
ST STGB25N40LZAG DS12284 (VCE(sat) ≤ 1,25 V przy VGE 4 V / 6 A, ≤ 1,55 V przy 4,5 V / 10 A / 175 °C; RG 120 Ω, RGE
11–22 kΩ; ograniczenie 375–435 V; ESCIS 320 / 180 mJ; td(off) 4,6 µs); Nexperia BZX84-Q (C20: 18,8–21,2 V, C22: 20,8–23,3 V przy 5 mA,
SZ ~16–18 mV/K, PZSM 40 W, AEC-Q101); Nexperia BAT54-Q (30 V, VF ≤ 400 mV przy 10 mA, IR ≤ 2 µA przy 25 V, AEC-Q101);
Vishay WSR (WSR3: 3 W przy 70 °C, 4527, AEC-Q200); Panasonic ERJ-P08 (1206 przeciwudarowy, 0,66 W, 500 V, AEC-Q200);
TI TPS65381A-Q1 SLVSDJ1A (VDD6 5,4–6,6 V przy VBAT > 7 V, poniżej 7 V praca 100 %); Nexperia BC847B-Q, BC807-40-Q, BAS16-Q,
BSS138AK-Q (arkusze 3.2, 4.3).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz
from arkusz_3_4_tci import dw

NR, TYTUL = '3.5', 'TCI [B/C] — stopień mocy'
REW, DATA = 'B', '2026-12-21'
STATUS = 'SPRAWDZONY przez Pawła 21.12.2026 (rew. B: tylko nazwy sieci po angielsku)'
TC = 'scripts/tci.py'
BSS = 'Nexperia BSS138AK-Q (AEC-Q101): VDS 60 V, VGSth 0,8–1,5 V, RDSon ≤ 3,9 Ω przy 4,5 V'


def masa_zap(a, xy):
    a.d.add(elm.Ground().at(xy))
    a.ax.text(xy[0] + 0.5, xy[1] - 0.5, 'GND_IGN', fontsize=6, color='#b45309')
    a._punkt(xy, 'GND_IGN')


def elementy(E):
    E('Q3501', 'STGB25N40LZAG', 'STGB25N40LZAG (D²PAK) — produkt.md 3.4, O-063', 'D²PAK',
      'IGBT zapłonowy, AEC-Q101 (G = 1, C = 2/tab, E = 3). VCE(sat) ≤ 1,25 V przy VGE 4 V / 6 A; wewnątrz RG 120 Ω, RGE 11–22 kΩ '
      '(bramka niesterowana — wyłączony) i ograniczenie 375–435 V; ESCIS 320 / 180 mJ. Kontakt termiczny z obudową B/C (O-065 pkt 6)')
    E('R3501', '68 mΩ 1 % 3 W', 'Vishay WSR3R0680FEA — dostępność O-063', '4527',
      f'Vishay WSR3 (AEC-Q200, 3 W przy 70 °C, ±75 ppm/K). Bocznik emitera: próg Q3502 7,1–10,7 A (85…−40 °C); 0,56 W przy 7 A, '
      f'3 ms / 6 ms ({TC}). Kelvin: R3502 i R3510 od strony emitera; NT3101 przy dolnym końcu')
    E('Q3502', 'BC847B-Q', 'BC847B-Q (AEC-Q101) — jak Q4110', 'SOT23',
      f'Ograniczenie prądu (zatwierdzone 6.12.2026): VBE z R3501 ściąga TCI_DRV przed diodą D3503, nie bramkę — po zdjęciu sterowania '
      f'nie zbija LVC (inaczej przy wyłączeniu z prądu ograniczenia kolektor doszedłby do ~160 V, ~15 kV na wtórnym). ≤ 18 mA, ≤ 55 mW ({TC})')
    E('R3502', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza Q3502 z emitera IGBT (Kelvin)')
    E('C3501', '1 nF 50 V C0G', 'do doboru (O-063)', '0603', 'Baza–emiter Q3502: z R3502 filtr 1 µs na zbocza przy załączeniu')
    for r in ('R3503', 'R3504'):
        E(r, '2,2 kΩ 1 % 0,66 W', 'Panasonic ERJ-P08F2201V — O-063', '1206',
          f'Panasonic ERJ-P08 (przeciwudarowy, 500 V, AEC-Q200). Emiter Q3506 z kolektora IGBT (dwa — napięcie i odstęp): przy iskrze '
          f'(kolektor do 435 V) prąd ≤ 92 mA, ≤ 210 V na rezystor przez czas zbocza (µs); przy LVC spadek ≤ 1,4 V ({TC})')
    E('D3501', 'BZX84-C20-Q', 'Nexperia BZX84-C20-Q — O-063', 'SOT23',
      f'Nexperia BZX84-Q (AEC-Q101): VZ 18,8–21,2 V przy 5 mA, SZ ~16 mV/K, PZSM 40 W. Odniesienie LVC: kolektor ≤ U_akum + 17–26 V '
      f'(−40…125 °C), na wtórnym ≤ 2,6 kV przy każdym napięciu akumulatora; przy iskrze prąd bazy ≤ 3,7 mA ({TC})')
    E('D3502', 'BAS16-Q', 'BAS16-Q (AEC-Q101) — jak D4301', 'SOT23',
      'W emiterze Q3506: w trakcie ładowania baza Q3506 ~U_akum (D3501 w kierunku przewodzenia), emiter ~1 V — blokuje wsteczne złącze E–B (VEBO 5 V)')
    E('Q3506', 'MMBTA92Q', 'Diodes MMBTA92Q-7-F — O-063 (alternatywa onsemi SMMBTA92LT1G)', 'SOT23',
      f'PNP −300 V, IC −500 mA, AEC-Q101. LVC: gdy kolektor IGBT > U_akum + ΔU, podaje prąd na bramkę (≤ 0,3 mA przy miękkim wyłączeniu, '
      f'≤ 92 mA przy iskrze — wtedy bramkę trzyma Q3505); VCE ≤ U_akum + 26 V, 3,7 W przez µs ({TC})')
    E('R3511', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603',
      'D3501 → VBAT_IN: ogranicza prąd przy impulsach na linii zasilania (ISO 7637) i przy iskrze (≤ 3,7 mA); bez zasilania ECU VBAT_IN → 0 V — '
      'granica LVC ~U_akum… ~21 V względem masy, wyłączenie nadal bez iskry')
    for r in ('R3512', 'R3513'):
        E(r, '22 kΩ 1 % 0,66 W', 'Panasonic ERJ-P08F2202V — O-063', '1206',
          f'Panasonic ERJ-P08 (500 V, AEC-Q200). Ograniczenie mocy: prąd z kolektora do bazy Q3502 obniża próg ograniczenia prądu; '
          f'przy iskrze ≤ 9,4 mA, ≤ 210 V na rezystor przez µs ({TC})')
    E('D3504', 'BZX84-C22-Q', 'Nexperia BZX84-C22-Q — O-063', 'SOT23',
      f'Nexperia BZX84-Q (AEC-Q101): VZ 20,8–23,3 V przy 5 mA. Ograniczenie mocy działa dopiero przy VCE > 19–26 V — przy 18 V (awaria '
      f'regulatora) VCE w ograniczeniu ≤ 14,4 V, bez wpływu; przy zasilaniu 45 V limit 0,6–2,6 A, ≤ 120 W w IGBT ({TC})')
    E('D3503', 'BAT54-Q', 'Nexperia BAT54-QR — O-063', 'SOT23',
      'Nexperia BAT54-Q (AEC-Q101): VF ≤ 400 mV przy 10 mA, IR ≤ 2 µA przy 25 V. Odcina klucz i Q3502 od bramki po zdjęciu sterowania — '
      'bramkę trzyma wtedy tylko RGE i Zener (LVC); Schottky — mniejszy spadek niż BAS16')
    E('R3505', '220 Ω 1 %', 'do doboru (O-063)', '0805',
      f'Kolektor Q3503 → TCI_DRV: ogranicza prąd ściągany przez Q3502 (≤ 18 mA, 71 mW przez czas ograniczenia) i prąd przy jednoczesnym '
      f'przewodzeniu z Q3505 (≤ 30 mA przez ~1 µs); VGE ≥ 4,4 V przy 7 A i VDD6 5,4 V ({TC})')
    E('Q3503', 'BC807-40-Q', 'BC807-40-Q (AEC-Q101) — jak Q3241', 'SOT23',
      'Klucz bramki z VDD6 (zatwierdzone 6.12.2026): wyjście AHCT przez diodę dałoby VGE 3,95 V przy 7 A (poniżej warunku VCE(sat) karty 4 V / 6 A). '
      'Zatkany = bramka tylko na RGE. VDD6 bez programu = brak sterowania (TCI_GON z U3402 niski)')
    E('R3506', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza–emiter Q3503: klucz zatkany bez sterowania')
    E('R3507', '2,2 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza Q3503 z kolektora Q3504: ok. 2,4 mA → nasycenie')
    E('C3502', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Odsprzęganie VDD6 przy emiterze Q3503')
    E('Q3504', 'BC847B-Q', 'BC847B-Q (AEC-Q101) — jak Q4110', 'SOT23', 'Steruje bazą Q3503 z TCI_GON')
    E('R3508', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza Q3504 z TCI_GON: ok. 0,28 mA w stanie wysokim (TCI_GON 4,3 V)')
    E('R3509', '4,7 kΩ 1 %', 'do doboru (O-063)', '0603',
      'Baza–emiter Q3504: po zadziałaniu limitu TCI_GON ≈ 1,0 V (VOL + D3402) → baza ≤ 0,34 V, tranzystor zatkany')
    E('Q3505', 'BSS138AK-Q', 'BSS138AK-Q (AEC-Q101) — jak Q4301', 'SOT23',
      f'{BSS}. Silne ściągnięcie bramki = zamierzona iskra; trzyma bramkę wbrew prądowi Zenera przy iskrze (≤ 94 mA → ≤ 0,37 V < 1,05 V)')
    E('R3510', '1,00 kΩ 0,1 %', 'Panasonic ERA-3AEB102V — O-063', '0603',
      f'Panasonic ERA-3A (AEC-Q200). [B/C] Prąd cewki → CAP_V_SENSE (PC0): z 2 × 20 kΩ arkusza 3.3 61,8 mV/A, 10,7 A → 0,66 V; '
      f'R3501 rozwarty → pin ≤ 5,0 V (FT_a ≤ 5,5 V, O-073) ({TC})')


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    elementy(E)

    # ======================= sterowanie bramki z VDD6 =======================
    yG = 28.0
    a.zewnetrzna((11.0, yG), 'TCI_GON', '3.4', 'left'); a.kreska([(11.0, yG), (12.0, yG)], 'TCI_GON')
    dw(a, 'R', 'R3508', (12.0, yG), (15.5, yG), 'TCI_GON', 'TCI_QB', '10 kΩ', 'T')
    a.kreska([(15.5, yG), (18.0, yG)], 'TCI_QB'); a.kropka((16.8, yG), 'TCI_QB')
    dw(a, 'R', 'R3509', (16.8, yG), (16.8, yG - 3.0), 'TCI_QB', 'GND', '4,7 kΩ', 'L')
    a.masa((16.8, yG - 3.0))
    cN, eN = a.bjt_npn('Q3504', (18.0, yG), 'TCI_QB', 'TCI_PBD', 'GND', 'BC847B-Q')
    a.kreska([eN, (eN[0], eN[1] - 0.4)], 'GND'); a.masa((eN[0], eN[1] - 0.4))
    yP = 32.5
    dw(a, 'R', 'R3507', cN, (cN[0], yP), 'TCI_PBD', 'TCI_PB', '2,2 kΩ', 'L')
    a.kreska([(cN[0], yP), (23.0, yP)], 'TCI_PB'); a.kropka((21.0, yP), 'TCI_PB')
    eP, cP = a.bjt_pnp('Q3503', (23.0, yP), 'TCI_PB', 'TCI_PC', 'VDD6', 'BC807-40-Q')
    yV = 35.5
    dw(a, 'R', 'R3506', (21.0, yP), (21.0, yV), 'TCI_PB', 'VDD6', '10 kΩ', 'L')
    a.kreska([eP, (eP[0], yV)], 'VDD6')
    a.kreska([(21.0, yV), (eP[0], yV), (28.0, yV)], 'VDD6'); a.kropka((eP[0], yV), 'VDD6')
    a.zasilanie((21.0, yV), 'VDD6')
    dw(a, 'C', 'C3502', (28.0, yV), (28.0, yV - 3.0), 'VDD6', 'GND', '100 nF', 'R')
    a.masa((28.0, yV - 3.0))

    # ======================= IGBT =======================
    C = (50.0, 30.0)
    IG = elm.IgbtN().right().scale(2.2).anchor('collector').at(C)
    a.d.add(IG); a.d.draw(show=False)
    G = (round(IG.absanchors['base'].x, 3), round(IG.absanchors['base'].y, 3))
    Em = (round(IG.absanchors['emitter'].x, 3), round(IG.absanchors['emitter'].y, 3))
    a.ax.text(C[0] + 0.8, C[1] - 1.2, 'Q3501\nSTGB25N40LZAG', fontsize=7.5, va='top')
    for lit, (px, py), dx in (('G', G, -0.6), ('C', C, 0.2), ('E', Em, 0.2)):
        a.ax.text(px + dx, py + 0.2, lit, fontsize=7, color='#1d4ed8', fontweight='bold')
    a.pin('Q3501', 'G', 'TCI_G', G); a.pin('Q3501', 'C', 'COIL_OUT', C); a.pin('Q3501', 'E', 'TCI_E', Em)
    yg = G[1]
    dw(a, 'R', 'R3505', cP, (cP[0], yg), 'TCI_PC', 'TCI_DRV', '220 Ω', 'L')
    a.kreska([(cP[0], yg), (30.0, yg)], 'TCI_DRV')
    dw(a, 'D', 'D3503', (30.0, yg), (33.5, yg), 'TCI_DRV', 'TCI_G', 'BAT54-Q', 'T', piny=('A', 'K'))
    a.kreska([(33.5, yg), G], 'TCI_G')
    # LVC odniesione do akumulatora: kolektor → R3503 → R3504 → D3502 → emiter Q3506; baza → D3501 → R3511 → VBAT_IN; kolektor Q3506 → bramka
    a.kreska([C, (C[0], 35.0), (61.0, 35.0)], 'COIL_OUT')
    a.zewnetrzna((61.0, 35.0), 'COIL_OUT', '3.1 (J3101.3)', 'right')
    a.kropka((C[0], 33.0), 'COIL_OUT')
    dw(a, 'R', 'R3503', (C[0], 33.0), (46.0, 33.0), 'COIL_OUT', 'TCI_Z1', '2,2 kΩ', 'T')
    dw(a, 'R', 'R3504', (46.0, 33.0), (42.0, 33.0), 'TCI_Z1', 'TCI_Z2', '2,2 kΩ', 'T')
    dw(a, 'Dsi', 'D3502', (42.0, 33.0), (39.0, 33.0), 'TCI_Z2', 'TCI_ZE', 'BAS16-Q', 'T', piny=('A', 'K'))
    eC, cC = a.bjt_pnp('Q3506', (37.5, 31.5), 'TCI_ZB', 'TCI_G', 'TCI_ZE', 'MMBTA92Q')
    a.kreska([(39.0, 33.0), (eC[0], 33.0), eC], 'TCI_ZE')
    a.kreska([cC, (cC[0], yg)], 'TCI_G'); a.kropka((cC[0], yg), 'TCI_G')
    a.kreska([(37.5, 31.5), (36.0, 31.5)], 'TCI_ZB')
    dw(a, 'Z', 'D3501', (36.0, 34.5), (36.0, 31.5), 'TCI_ZR', 'TCI_ZB', 'BZX84-C20-Q', 'L', piny=('A', 'K'))
    dw(a, 'R', 'R3511', (36.0, 34.5), (36.0, 37.3), 'TCI_ZR', 'VBAT_IN', '1,0 kΩ', 'L')
    a.kreska([(36.0, 37.3), (35.5, 37.3)], 'VBAT_IN')
    a.zewnetrzna((35.5, 37.3), 'VBAT_IN', '1.1 (przed D1102)', 'left')
    # ograniczenie mocy: kolektor → R3512 → R3513 → D3504 → baza Q3502 (etykieta TCI_LB)
    a.kropka((57.0, 35.0), 'COIL_OUT')
    dw(a, 'R', 'R3512', (57.0, 35.0), (57.0, 31.5), 'COIL_OUT', 'TCI_F1', '22 kΩ', 'R')
    dw(a, 'R', 'R3513', (57.0, 31.5), (57.0, 28.0), 'TCI_F1', 'TCI_F2', '22 kΩ', 'R')
    dw(a, 'Z', 'D3504', (57.0, 25.0), (57.0, 28.0), 'TCI_LB', 'TCI_F2', 'BZX84-C22-Q', 'R', piny=('A', 'K'))
    a.kreska([(57.0, 25.0), (57.0, 24.0), (57.5, 24.0)], 'TCI_LB')
    a.zewnetrzna((57.5, 24.0), 'TCI_LB', '3.5', 'right')
    # silne ściągnięcie bramki Q3505 (zamierzona iskra)
    xH = 45.0
    a.kropka((xH, yg), 'TCI_G')
    e = elm.NFet(bulk=True).scale(1.8).anchor('drain').at((xH, yg)).theta(0).reverse()
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, (px, py) in (('D', A['drain']), ('S', A['source']), ('G', A['gate'])):
        a.ax.text(px + 0.15, py + 0.2, lit, fontsize=7, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    a.ax.text(A['source'][0] - 0.8, A['source'][1] - 0.3, 'Q3505\nBSS138AK-Q', fontsize=7.5, va='top', ha='right')
    a.pin('Q3505', 'D', 'TCI_G', A['drain']); a.pin('Q3505', 'S', 'GND_IGN', A['source']); a.pin('Q3505', 'G', 'TCI_HG', A['gate'])
    a.kreska([A['source'], (A['source'][0], A['source'][1] - 0.4)], 'GND_IGN'); masa_zap(a, (A['source'][0], A['source'][1] - 0.4))
    gH = A['gate']
    a.kreska([gH, (gH[0] - 1.0, gH[1])], 'TCI_HG')
    a.zewnetrzna((gH[0] - 1.0, gH[1]), 'TCI_HG', '3.4', 'left')
    # emiter → R3501 → GND_IGN; Kelvin do Q3502 i R3510
    yE = 20.0
    a.kreska([Em, (C[0], yE)], 'TCI_E'); a.kropka((C[0], yE), 'TCI_E')
    dw(a, 'R', 'R3501', (C[0], yE), (C[0], yE - 5.0), 'TCI_E', 'GND_IGN', '68 mΩ 3 W', 'L')
    masa_zap(a, (C[0], yE - 5.0))
    a.kreska([(C[0], yE), (55.0, yE)], 'TCI_E'); a.kropka((53.5, yE), 'TCI_E')
    dw(a, 'R', 'R3510', (55.0, yE), (58.5, yE), 'TCI_E', 'CAP_V_SENSE', '1,00 kΩ [B/C]', 'T')
    a.zewnetrzna((58.5, yE), 'CAP_V_SENSE', '3.3 · 2.2 PC0 (15)', 'right')
    dw(a, 'R', 'R3502', (53.5, yE), (53.5, 16.5), 'TCI_E', 'TCI_LB', '1,0 kΩ', 'R')
    yB = 13.0
    a.kreska([(53.5, 16.5), (53.5, yB), (48.0, yB)], 'TCI_LB'); a.kropka((53.5, yB), 'TCI_LB')
    a.kreska([(53.5, yB), (55.0, yB)], 'TCI_LB'); a.zewnetrzna((55.0, yB), 'TCI_LB', '3.5', 'right')
    e = elm.BjtNpn(circle=True).right().reverse().anchor('base').at((48.0, yB))
    a.d.add(e); a.d.draw(show=False)
    cL = (round(e.absanchors['collector'].x, 3), round(e.absanchors['collector'].y, 3))
    eL = (round(e.absanchors['emitter'].x, 3), round(e.absanchors['emitter'].y, 3))
    a.ax.text(cL[0] - 0.6, (cL[1] + eL[1]) / 2, 'Q3502\nBC847B-Q', va='center', ha='right', fontsize=7.5)
    a.pin('Q3502', 'B', 'TCI_LB', (48.0, yB)); a.pin('Q3502', 'C', 'TCI_DRV', cL); a.pin('Q3502', 'E', 'GND_IGN', eL)
    a.kreska([eL, (eL[0], eL[1] - 0.5)], 'GND_IGN'); masa_zap(a, (eL[0], eL[1] - 0.5))
    a.kropka((51.5, yB), 'TCI_LB')
    dw(a, 'C', 'C3501', (51.5, yB), (51.5, yB - 3.0), 'TCI_LB', 'GND_IGN', '1 nF', 'R')
    masa_zap(a, (51.5, yB - 3.0))
    xL = 28.0
    a.kreska([cL, (cL[0], 14.8), (xL, 14.8), (xL, yg)], 'TCI_DRV'); a.kropka((xL, yg), 'TCI_DRV')

    # ======================= opisy =======================
    T = [('Stany bramki IGBT (wspólne z arkuszem 3.4):', True),
         ('• ładowanie: TCI_GON wysoki → Q3504, Q3503 → VGE 4,4–6,5 V; Q3505 zablokowany przez Q3401', False),
         ('• iskra: TCI_GON niski, TCI_HG wysoki → Q3505 ściąga bramkę ≤ 0,4 V (prąd Q3506 ≤ 92 mA)', False),
         ('• usterka (kill, ENDRV, reset, PB4, limit 8,7–11,4 ms, zanik VDD5): TCI_GON i TCI_HG niskie →', False),
         ('   bramkę trzyma RGE i LVC → kolektor ≤ U_akum + 17–26 V, wtórne ≤ 2,6 kV przy każdym U_akum (N ~100, Z29)', False),
         ('• ograniczenie prądu: Q3502 ściąga TCI_DRV (przed D3503) — 10,7 / 8,8 / 7,1 A przy −40 / 25 / 85 °C', False),
         ('• ograniczenie mocy (VCE > 19–26 V, np. zrzut obciążenia): limit spada — przy 45 V 0,6–2,6 A, ≤ 120 W', False),
         ('• PC0 (B/C): 61,8 mV/A; 10,7 A → 0,66 V', False)]
    for i, (t, b) in enumerate(T):
        a.tekst((4.0, 12.0 - 1.1 * i), t, fontsize=6.8, fontweight='bold' if b else 'normal', color='#374151')

    a.uwagi += [
        'Obsadzany wyłącznie w B/C (produkt.md 3.3). W B/C nieobsadzony blok AC-CDI arkusza 3.1 (C3101, C3102, łańcuch R3104–R3106 na COIL_OUT) '
        'i łańcuch WN R3301–R3305 arkusza 3.3; R3306/R3307 i C3301 zostają — dzielnik prądu z R3510.',
        'LVC na stałe, odniesione do akumulatora (decyzja Pawła 6.12.2026): po zdjęciu sterowania bramkę trzyma RGE i Q3506 — kolektor ≤ U_akum + 17–26 V, '
        'na wtórnym ≤ 2,6 kV przy każdym napięciu akumulatora (N ~100, Z29). Przy zrzucie obciążenia granica rośnie razem z instalacją — LVC nie załącza IGBT '
        '(Zener do masy załączałby go liniowo, a prąd cewki rósłby wbrew ograniczeniu). Energia miękkiego wyłączenia ≤ 0,56 J w ≤ 3,2 ms (L 5 mH, 10,7 A, 16 V) — '
        'sprawdzenie impedancją termiczną z karty po pomiarze L (Z29). Bez zasilania ECU (VBAT_IN → 0 V) granica ~21 V względem masy — nadal bez iskry.',
        'Ograniczenie prądu ściąga TCI_DRV przed diodą D3503, nie bramkę: po zdjęciu sterowania D3503 odcina Q3502 i nie zbija LVC. '
        'Ograniczenie mocy (R3512, R3513, D3504) obniża próg przy VCE > 19–26 V — tylko przy przepięciu instalacji; przy 18 V bez wpływu. '
        'Pętla: biegun RGE × Cies (11–22 µs) dominuje — stabilność sprawdzić oscyloskopem na prototypie.',
        'Sterowanie z VDD6 (5,4–6,6 V): VGE ≥ 4,4 V przy 7 A wobec 3,95 V z wyjścia AHCT przez Schottky — warunek karty VCE(sat) to VGE 4 V przy 6 A. '
        'Opóźnienie wyłączenia przy zamierzonej iskrze: Q3401 + Q3505 ~0,2 µs, czas magazynowania Q3503 ≤ ~1 µs, td(off) IGBT 4,6 µs — stała w firmware.',
        'Q3505 — źródło do GND_IGN przy emiterze IGBT; R3501, Q3502, C3501 — masa przy dolnym końcu R3501; NT3101 (arkusz 3.1) przy dolnym końcu R3501. '
        'Ścieżka prądu cewki: J3101.3 → Q3501 → R3501 → J3101.2/4 (para skręcona do punktu masy cewki).',
        'R3503, R3504, D3502, Q3506, R3512, R3513, D3504 w strefie wysokiego napięcia kolektora (do 435 V): odstępy jak ECU-IGN-027. '
        'Etykieta TCI_LB → 3.5 — połączenie w obrębie arkusza.',
        'Ryzyko zostające (decyzja Pawła 6.12.2026): utajone usterki logiki arkusza 3.4 (U3405 zablokowany w stanie wysokim, kanał 2 bez działania) — '
        'kill w trakcie ładowania daje iskrę; wykrywa test końcowy T-IGN-031.',
    ]
    U = a.uzasadnij
    U('Q3501', 'G', 'TCI_G: klucz z VDD6 przez D3503, LVC (Q3506), Q3505.'); U('Q3501', 'C', 'COIL_OUT — minus cewki (J3101.3).'); U('Q3501', 'E', 'TCI_E → R3501.')
    U('Q3502', 'B', 'Z R3501 przez R3502.'); U('Q3502', 'C', 'TCI_DRV.'); U('Q3502', 'E', 'GND_IGN przy R3501.')
    U('Q3503', 'B', 'Z Q3504 przez R3507.'); U('Q3503', 'E', 'VDD6.'); U('Q3503', 'C', 'Przez R3505 do TCI_DRV.')
    U('Q3504', 'B', 'TCI_GON przez R3508.'); U('Q3504', 'C', 'Baza Q3503.'); U('Q3504', 'E', 'Masa.')
    U('Q3506', 'E', 'Z kolektora IGBT przez R3503, R3504, D3502.'); U('Q3506', 'B', 'Odniesienie: D3501 + R3511 do VBAT_IN.'); U('Q3506', 'C', 'Bramka IGBT.')
    U('Q3505', 'D', 'Bramka IGBT.'); U('Q3505', 'G', 'TCI_HG (arkusz 3.4).'); U('Q3505', 'S', 'GND_IGN przy emiterze.')
    for siec, t in [('TCI_GON', 'Sterowanie klucza bramki (arkusz 3.4).'), ('TCI_HG', 'Silne ściągnięcie bramki (arkusz 3.4).'),
                    ('TCI_QB', 'Baza Q3504.'), ('TCI_PBD', 'Kolektor Q3504.'), ('TCI_PB', 'Baza Q3503.'), ('TCI_PC', 'Kolektor Q3503.'),
                    ('TCI_DRV', 'Węzeł przed D3503 — tu ściąga ograniczenie prądu.'), ('TCI_G', 'Bramka IGBT.'),
                    ('TCI_Z1', 'Między R3503 i R3504.'), ('TCI_Z2', 'Anoda D3502.'), ('TCI_ZE', 'Emiter Q3506.'), ('TCI_ZB', 'Baza Q3506 — katoda D3501.'),
                    ('TCI_ZR', 'Anoda D3501 — R3511.'), ('VBAT_IN', 'Napięcie akumulatora na wejściu ECU (arkusz 1.1) — odniesienie LVC.'),
                    ('TCI_F1', 'Między R3512 i R3513.'), ('TCI_F2', 'Katoda D3504.'),
                    ('TCI_E', 'Emiter IGBT, górny koniec bocznika.'), ('TCI_LB', 'Baza Q3502; ograniczenie mocy przez D3504.'), ('COIL_OUT', 'Minus cewki zapłonowej (J3101.3, arkusz 3.1).'),
                    ('CAP_V_SENSE', 'PC0 — w B/C prąd cewki.'), ('VDD6', 'Szyna 6 V przetwornicy wstępnej PMIC.'), ('GND_IGN', 'Masa zapłonu.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(siec, t)
    return a
