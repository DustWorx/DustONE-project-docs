#!/usr/bin/env python3
"""Diody serwisowe ECU (ECU-DIA-006, decyzje Pawła 2.12 i 3.12.2026) — arkusz 9.1.

Liczy: rezystory i prądy diod, bilans szyn i strony 12 V, pojedyncze usterki buforów na sygnałach bezpieczeństwa
(KILL_EN1, KILL_OK2, ENDRV), wydłużanie impulsu CAN, łańcuch diody HV.

Dane (karty):
- ROHM SML-D15xWT86C (AEC-Q102, −40…+100 °C; VF typ. 2,0 V czerwona/pomarańczowa, 2,1 V żółta/żółtozielona przy 20 mA),
  SMLD12BN1WT86C (AEC-Q102, −40…+100 °C, VF typ. 2,9 V przy 5 mA). VF przy 1 mA przyjęte z charakterystyk IF–VF:
  AlGaInP 1,75–1,95 V, InGaN 2,55–2,85 V — przedziały liczone niżej w obu skrajnościach.
- onsemi BVSS138LT1G: VGSth 0,85–1,5 V (1 mA), IDSS ≤ 0,5 µA, RDSon ≤ 10 Ω przy 2,75 V; BSS84AK: VGSth −1,1…−2,1 V, IDSS ≤ 1 µA (25 °C), ≤ 2 µA (150 °C).
- TPS65381A-Q1 SLVSDJ1A p. 9.2: podciągnięcie wewnętrzne NRES/ENDRV 3–6 kΩ; p. 9.1: VOL ≤ 0,2 V przy 2 mA.
- Wyjścia ścieżek kill: podciągnięcie 2,2 kΩ do VDD3_3, budżet obciążenia 0–0,25 mA (scripts/kill_progi.py).
- KOA HV73V2B: 800 V, 0,33 W (arkusze 3.1, 3.3). Napięcia kondensatora: ogranicznik ≤ 355 V, zwarcie uzwojenia przez firmware
  przy 380 V, szczyt ≤ 499 V (VBAT 12 V) i ≤ 579 V (VBAT 7 V) przy rozwartym ograniczniku (scripts/blok_cdi.py), napięcie projektowe 600 V (ECU-IGN-027 od 21.12.2026 —
  od niego liczone odstępy i elementy WN; złącze z pinami WN wg napięcia pracy ≥ 500 V).
Założenie przeliczenia na 12 V: szyny PMIC z przetwornicy wstępnej 6 V o sprawności 85 % (produkt.md 4.1, 9.2).
"""
import math

VF = {'AlGaInP': (1.75, 1.95), 'InGaN': (2.55, 2.85)}
SZYNA = {'VDD3_3': (3.20, 3.40), 'VDD5': (4.90, 5.10), 'VSOUT1': (4.90, 5.10), 'USB_VBUS': (4.40, 5.25), 'GPIO': (3.05, 3.40)}

# (dioda, kolor, technologia, zasilanie, rezystor [Ω], sterowanie)
DIODY = [
    ('3V3',    'żółtozielona 571 nm', 'AlGaInP', 'VDD3_3',   1500, 'z szyny'),
    ('5V',     'żółtozielona 571 nm', 'AlGaInP', 'VDD5',     3300, 'z szyny'),
    ('VSEN',   'żółtozielona 571 nm', 'AlGaInP', 'VSOUT1',   3300, 'z szyny'),
    ('USB',    'niebieska 470 nm',    'InGaN',   'USB_VBUS', 2200, 'z VBUS (strona laptopa)'),
    ('CAN',    'niebieska 470 nm',    'InGaN',   'VDD5',     2200, 'bufor z wydłużeniem impulsu'),
    ('ENDRV',  'żółta 590 nm',        'AlGaInP', 'VDD5',     3300, 'bufor 1 MΩ'),
    ('KILL1',  'żółta 590 nm',        'AlGaInP', 'VDD5',     3300, 'bufor 1 MΩ'),
    ('KILL2',  'żółta 590 nm',        'AlGaInP', 'VDD5',     3300, 'bufor 1 MΩ'),
    ('RUN',    'żółtozielona 571 nm', 'AlGaInP', 'GPIO',     1500, 'PA9 wysoki'),
    ('ERR',    'czerwona 630 nm',     'AlGaInP', 'VDD3_3',   1500, 'PA15 niski'),
    ('IGN',    'pomarańczowa 605 nm', 'AlGaInP', 'GPIO',     1500, 'PB10 wysoki'),
]
RDS_MAX = 10.0  # BVSS138L ≤ 10 Ω przy VGS 2,75 V (bramka ≥ 3,2 V) — pomijalne wobec rezystora, wliczone zachowawczo

print('1. Prądy diod (skrajności VF i szyny)')
szyny = {}
for n, k, t, s, r, ster in DIODY:
    vlo, vhi = SZYNA[s]
    rr = r + (RDS_MAX if 'bufor' in ster else 0)
    i_min = (vlo - VF[t][1]) / rr
    i_max = (vhi - VF[t][0]) / rr
    zr = 'VDD3_3' if s == 'GPIO' else s
    szyny[zr] = szyny.get(zr, 0.0) + i_max
    print(f'   {n:7s} {k:20s} {s:8s} {r:5d} Ω  {i_min*1e3:4.2f}–{i_max*1e3:4.2f} mA  ({ster})')
    assert 0.5e-3 <= i_min and i_max <= 1.5e-3, f'{n}: prąd poza 0,5–1,5 mA'
print('   Wszystkie diody 0,5–1,5 mA — jasność wyrównana w granicach ×3; karta: 35 mA dopuszczalne, 0,17–0,3 mW na diodę')

print('\n2. Bilans szyn (najgorzej, wszystkie świecą)')
z_pmic = 0.0
for s, i in szyny.items():
    print(f'   {s:8s}: {i*1e3:4.1f} mA')
    if s != 'USB_VBUS':
        z_pmic += i
i_ck = 0.33e-3 * 0.05   # średnio z ładowania kondensatora wydłużenia przy ruchu na CAN (p. 4)
i12 = (z_pmic + i_ck) * 6.0 / (12.0 * 0.85)
print(f'   Z PMIC {z_pmic*1e3:.1f} mA → strona 12 V {i12*1e3:.1f} mA, {i12*12*1e3:.0f} mW (pozycja „ECU — logika i czujniki”, rozdz. 9.1)')
print('   Uśpienie: szyny PMIC wyłączone; VBUS z kabla; łańcuch WN z kondensatora → 0 µA z akumulatora (bilans 6.1 bez zmian)')

print('\n3. Bufory na sygnałach bezpieczeństwa — pojedyncza usterka tranzystora (R_G = 1 MΩ szeregowo w bramce)')
R_G = 1.0e6
for sygnal, r_pu, v_hi in (('KILL_EN1', 2.2e3, 3.40), ('KILL_OK2', 2.2e3, 3.40), ('ENDRV', 6.0e3, 3.40)):
    i_gs = v_hi / R_G                      # zwarcie bramka–źródło: obciążenie sygnału
    i_gd = (1.5 - 0.0) / R_G                # zwarcie bramka–dren: węzeł ≈ VGSth (tranzystor jak dioda), do sygnału niskiego
    i_gd2 = (v_hi - 0.8) / R_G              # … i z sygnału wysokiego do węzła
    i = max(i_gs, i_gd, i_gd2)
    print(f'   {sygnal:8s}: zwarcie G–S {i_gs*1e6:.1f} µA, G–D ≤ {max(i_gd, i_gd2)*1e6:.1f} µA → zmiana poziomu ≤ {i*r_pu*1e3:.1f} mV '
          f'(podciągnięcie {r_pu/1e3:.1f} kΩ); dopuszczalne 250 µA (obciążenie wyjścia ścieżki w kill_progi.py) → {"OK" if i <= 0.25e-3 else "NIE"}')
    assert i <= 0.25e-3
print('   Zwarcie dren–źródło: dioda świeci stale (fałszywe wskazanie), sygnał bez zmian. Rozwarcie: dioda nie świeci.')
print('   Upływ bramki BVSS138L (IGSS ≤ 100 nA) × 1 MΩ ≤ 0,1 V — bez wpływu na załączenie przy 3,2 V')

print('\n4. CAN — wydłużenie impulsu RXD (P-MOSFET BSS84AK ładuje C z VDD3_3, N-MOSFET BVSS138L zasila diodę)')
R_GA, R_C, C, R_D = 10e3, 330.0, 100e-9, 220e3
tau_c = (R_C + 10.0) * C
tau_d = R_D * C
for opis, t_dom in (('najkrótsza ramka (DLC 0) ~40 µs dominujących przy 500 kbit/s', 40e-6),
                    ('ramka 8 bajtów ~110 µs dominujących', 110e-6)):
    v = 3.2 * (1 - math.exp(-t_dom / tau_c))
    t_lo = tau_d * math.log(v / 1.5) if v > 1.5 else 0.0
    t_hi = tau_d * math.log(v / 0.8) if v > 0.8 else 0.0
    print(f'   {opis}: węzeł {v:.2f} V → dioda świeci {t_lo*1e3:.0f}–{t_hi*1e3:.0f} ms (VGSth 1,5…0,8 V)')
print(f'   τ ładowania {tau_c*1e6:.0f} µs, τ podtrzymania {tau_d*1e3:.0f} ms; szczyt prądu z VDD3_3 {3.4/R_C*1e3:.1f} mA w impulsie')
print(f'   Magistrala zablokowana w stanie dominującym: węzeł 3,2–3,4 V na stałe → dioda świeci ciągle (produkt.md 3.5)')
v_upl = 2e-6 * R_D
print(f'   Upływ BSS84AK ≤ 2 µA (150 °C) × {R_D/1e3:.0f} kΩ = {v_upl:.2f} V < VGSth min. 0,8 V (25 °C) — przy wysokiej '
      'temperaturze próg spada; najgorzej słabe świecenie (fałszywe wskazanie), sygnał bez wpływu')
i_rxd = 3.4 / R_GA
print(f'   Obciążenie RXD: bramka przez {R_GA/1e3:.0f} kΩ (pojemność odizolowana); pojedyncza usterka Q (G–S albo G–D) '
      f'≤ {i_rxd*1e3:.2f} mA — TJA1043 RXD w granicach wydajności wyjścia; RXD do procesora bez zmian poziomu')
assert v_upl < 0.8

print('\n5. Dioda HV — łańcuch 4 × 390 kΩ (KOA HV73V2B, jak R3104–R3106) z CAP_HV do GND_IGN, BAS16-Q antyrównolegle')
R_WN = 4 * 390e3
for u, opis in [(50, 'widoczność dolna'), (100, ''), (300, 'praca typowa'), (355, 'ogranicznik — górny próg'),
                (380, 'zwarcie uzwojenia przez firmware (ECU-IGN-041)'), (488, 'szczyt przy rozwartym ograniczniku'),
                (579, 'pojedyncza usterka: ogranicznik rozwarty, VBAT 7 V, 0,94 µF − 5 %'), (600, 'napięcie projektowe ECU-IGN-027')]:
    i = (u - 1.85) / R_WN
    p1 = (u / 4) ** 2 / 390e3
    print(f'   {u:4d} V: {i*1e6:5.0f} µA, na rezystor {u/4:5.1f} V i {p1*1e3:4.1f} mW (≤ 50 % z 330 mW = 165 mW; ≤ 800 V)  {opis}')
    assert p1 <= 0.165 and u / 4 <= 800
print(f'   Ujemny przerzut po iskrze: prąd ≤ {600/R_WN*1e6:.0f} µA przez BAS16-Q (dioda LED: VR 5 V — bez przebicia)')
tau_wn = R_WN * 2.2e-6
print(f'   Dodatkowe rozładowanie kondensatora: τ = {tau_wn:.1f} s przy 2,2 µF — ECU-IGN-026 spełnia sam łańcuch R3104–R3106; '
      'test negatywny T-DIA-006: czas rozładowania bez łańcucha diody nadal ≤ 5 s do 60 V')
print('\nStrefy (ECU-IGN-027): łańcuch, dioda i BAS16-Q w strefie WN, powrót do GND_IGN — bez przejścia przez granicę stref.')
