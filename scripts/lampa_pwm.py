#!/usr/bin/env python3
"""Arkusz 5.3 — wyjście PWM jasności przedniej lampy LED (ECU-AUX-005) i odczyt zwrotny linii.

Układ: PA2 (LAMP_PWM) → bramka Q5301 BVSS138L (100 kΩ do masy); dren → R5302 1,0 kΩ (ERJ-P08, przeciwudarowy) → linia
do lampy (LAMP_OUT, złącze 8.1); na linii D5301 PESD1IVN24-A do masy; odczyt: linia → 47,0 kΩ / 10,0 kΩ (jak arkusz 4.2,
O-073) → PA3 (LAMP_FB), 470 pF przy pinie. Podciągnięcie linii — w lampie (interfejs produkt.md rozdz. 5).
Wymagania: ECU-AUX-005 — otwarty dren bez podciągania w ECU, trwałe zwarcie linii do masy i do +B ≤ 18 V bez uszkodzenia,
PWM 100 Hz – 5 kHz, odczyt w fazie włączenia i wyłączenia, DTC-OUT-07 po 200 ms niezgodności.
Źródła: onsemi BVSS138LT1G (VDS 50 V, VGS ±20 V, VGSth 0,85–1,5 V, RDSon ≤ 3,5 Ω przy 5 V, ≤ 10 Ω przy 2,75 V — jak arkusz 4.3);
Panasonic ERJ-P08 (1206, 0,66 W przy 70 °C, liniowo do 0 przy 155 °C, 500 V, AEC-Q200);
Nexperia PESD1IVN24-A (SOD323, dwukierunkowa, VRWM 24 V, VBR ≥ 25,5 V, VCL ≤ 42 V przy 3,5 A 8/20 µs, Cd 14 pF typ.,
30 kV IEC 61000-4-2, AEC-Q101, Tj ≤ 150 °C); ST DS12288 (PA3 TT_a: ≤ VDD + 0,3 V; jak PA4 w arkuszu 4.2).
"""
import math

R_S = 1.0e3            # R5302
R_DZ, K_DZ = 57e3, 10 / 57
RDS = 10.0 * 1.7       # Ω — BVSS138L: ≤ 10 Ω przy VGS 2,75 V (25 °C), zachowawczo × 1,7 na gorąco
VDD_MIN = 3.0
OFFSET_MAS = 0.3       # V — różnica mas ECU–lampa przy prądzie lampy 2–3 A (produkt.md rozdz. 5)
PROG_LAMPY = 1.0       # V — próg stanu niskiego wejścia drivera lampy (interfejs)

print('1. Poziomy na linii (podciągnięcie w lampie) i na pinie PA3')
print('   lampa                 | niski na linii (+ różnica mas) | wysoki na linii | pin: niski / wysoki')
for v, rpu in ((5.0, 10e3), (5.0, 22e3), (5.0, 4.7e3), (3.3, 4.7e3), (3.3, 10e3), (3.3, 22e3)):
    v_lo = v * (R_S + RDS) / (rpu + R_S + RDS)
    v_hi = v * R_DZ / (rpu + R_DZ)
    ok = 'OK' if v_lo + OFFSET_MAS < PROG_LAMPY else 'ZA WYSOKO'
    print(f'   {v:.1f} V, {rpu/1e3:4.1f} kΩ          | {v_lo:4.2f} V (+{OFFSET_MAS} = {v_lo+OFFSET_MAS:4.2f} V) {ok:9s} | {v_hi:4.2f} V          '
          f'| {v_lo*K_DZ*1e3:4.0f} / {v_hi*K_DZ*1e3:4.0f} mV')
print('   → interfejs lampy: podciągnięcie 10–22 kΩ do 5 V albo 4,7–22 kΩ do 3,3 V (przy 4,7 kΩ do 5 V niski poziom ok. 1,2 V > 1 V)')

print('\n2. Zwarcia linii (ECU-AUX-005: trwale, do 18 V)')
for vb in (14.5, 18.0):
    i = vb / (R_S + RDS)
    p_r = i * i * R_S
    print(f'   do +B {vb:4.1f} V, tranzystor załączony: {i*1e3:4.1f} mA, R5302 {p_r*1e3:4.0f} mW, Q5301 {i*i*RDS*1e3:4.1f} mW')
for t in (70, 85, 105):
    p_dop = 0.66 * min(1.0, (155 - t) / (155 - 70))
    print(f'   ERJ-P08 dopuszczalnie przy {t} °C: {p_dop*1e3:4.0f} mW (wymagane {18**2/(R_S+RDS)**2*R_S*1e3:.0f} mW)')
print(f'   do +B, tranzystor wyłączony: tylko dzielnik odczytu {18/R_DZ*1e3:.2f} mA; dren {18:.0f} V < 50 V (VDS BVSS138L)')
print(f'   pin PA3 przy 18 V: {18*K_DZ:.2f} V ≤ 3,30 V (TT_a przy VDD 3,0 V) — ten sam dzielnik co 4.2 (scripts/wejscia_adc.py)')
print('   do masy: tranzystor bez prądu (dren na potencjale źródła); w fazie wyłączenia odczyt niski = jak przerwa')

print('\n3. ESD i impulsy (D5301 PESD1IVN24-A)')
vcl = 42.0
print(f'   zacisk ≤ {vcl:.0f} V: dren przez 1 kΩ ≤ {vcl:.0f} V < 50 V (VDS BVSS138L); prąd do drenu ≤ {vcl/R_S*1e3:.0f} mA')
tau = (47e3 * 10e3 / 57e3) * 470e-12
print(f'   pin PA3: filtr τ = 8,25 kΩ × 470 pF = {tau*1e6:.1f} µs — impuls ESD (~0,1 µs) do {vcl*K_DZ*(1-math.exp(-0.1e-6/tau)):.2f} V')
print('   zwarcie do +B w czasie zrzutu obciążenia (35,5 V za TVS wejścia) — podwójna usterka, D5301 może się uszkodzić (zwarcie do masy linii,')
print('   lampa świeci według swojego poziomu domyślnego) — nie obejmuje ECU-AUX-005')

print('\n4. Czasy (PWM do 5 kHz, okres 200 µs)')
c_lin = 150e-12 + 17e-12 + 330e-12     # przewód ~1,5 m, D5301 maks., filtr wejścia lampy
for rpu in (4.7e3, 10e3, 22e3):
    print(f'   narastanie linii (podciągnięcie {rpu/1e3:4.1f} kΩ, ≤ {c_lin*1e12:.0f} pF): τ = {rpu*c_lin*1e6:4.1f} µs, do 90 % w {2.3*rpu*c_lin*1e6:4.1f} µs')
print(f'   opadanie przez 1 kΩ: τ = {(R_S+RDS)*c_lin*1e6:.2f} µs; przy 5 kHz i 22 kΩ zbocze narastające zajmuje ~25 µs z okresu 200 µs —')
print('   w interfejsie: przy 5 kHz podciągnięcie ≤ 10 kΩ; przy domyślnym 1 kHz bez ograniczeń')
t99 = tau * math.log(100)
print(f'   odczyt PA3: ustalenie do 1 % w {t99*1e6:.0f} µs → przy 5 kHz pełne fazy ≥ {2*t99*1e6:.0f} µs (wypełnienie {2*t99/200e-6*100:.0f}–'
      f'{100-2*t99/200e-6*100:.0f} %); krótsza faza pomijana (firmware.md, tryb LED z PWM)')

print('\n5. Progi odczytu — zatwierdzone przez Pawła 8.12.2026 (DTC-OUT-07)')
p_lo, p_hi, p_plus = 1.0, 1.6, 3.0
print(f'   faza wyłączenia: linia < {p_lo} V (pin < {p_lo*K_DZ*1e3:.0f} mV) → przerwa albo zwarcie do masy; norma ≥ '
      f'{3.3*R_DZ/(22e3+R_DZ):.2f} V (3,3 V, 22 kΩ)')
print(f'   faza załączenia: linia > {p_plus} V (pin > {p_plus*K_DZ*1e3:.0f} mV) → zwarcie do plusa; norma ≤ '
      f'{5*(R_S+RDS)/(10e3+R_S+RDS):.2f} V (5 V, 10 kΩ)')
print(f'   strefa między {p_lo} V a {p_hi} V w fazie wyłączenia — bez decyzji (histereza)')
print('   diagnostyka tylko przy włączonym kanale mijania ≥ 100 ms, poza rozruchem i przy VBAT ≥ 9 V — lampa bez zasilania')
print('   ma linię na 0 V, co bez tego warunku wyglądałoby jak przerwa')

print('\n6. Odbiornik lampy HighBeam A1 (arkusz 04/14, schemat Pawła 8.12.2026): D1 + R1 do VREF5, R2 33 k, D2 do masy, R5 68 k,')
print('   R6 20 k do masy, R8 220 k do VREF5, R7 1,21 MΩ z wyjścia, IN− = 5 V × 10 k / 85 k (R36/R37), TL331 + R9 4,7 k')
VREF, VD1 = 5.0, 0.7
V_INM = VREF * 10 / 85
G5, G6, G8, G7 = 1 / 68e3, 1 / 20e3, 1 / 220e3, 1 / (1.21e6 + 4.7e3)
GS = G5 + G6 + G8 + G7


def prog_drutu(v_out):
    """Napięcie na przewodzie, przy którym IN+ = IN− (zbocze przełączenia) — dla danego stanu wyjścia komparatora."""
    v_b = (V_INM * GS - VREF * G8 - v_out * G7) / G5
    return v_b + 33e3 * (v_b - V_INM) / 68e3


p_dol, p_gora = prog_drutu(VREF), prog_drutu(0.0)
print(f'   progi na przewodzie (masa lampy): stan niski poniżej {p_dol:.2f} V, wysoki powyżej {p_gora:.2f} V (histereza {p_gora-p_dol:.2f} V)')


def drut(r1, ecu_on):
    """Napięcie przewodu: źródło VREF5 − VD1 przez R1; obciążenia: dzielnik ECU 57 k, wejście lampy ~ R2+R5+R6 (zachowawczo 121 k),
    w stanie załączenia ECU — R5302 + RDS."""
    g = 1 / R_DZ + 1 / 121e3 + (1 / (R_S + RDS) if ecu_on else 0.0)
    return (VREF - VD1) / r1 / (1 / r1 + g)


for r1 in (1.5e3, 4.7e3, 6.8e3, 10e3):
    lo, hi = drut(r1, True), drut(r1, False)
    ok_lo = lo + OFFSET_MAS < p_dol
    print(f'   R1 {r1/1e3:4.1f} kΩ: ECU załączony → {lo:4.2f} V (+{OFFSET_MAS} = {lo+OFFSET_MAS:4.2f} V) {"OK" if ok_lo else "LAMPA NIE WIDZI STANU NISKIEGO"}; '
          f'wyłączony → {hi:4.2f} V {"OK" if hi - OFFSET_MAS > p_gora else "ZA NISKO"}; prąd przez Q5301 {(VREF-VD1)/(r1+R_S)*1e3:.1f} mA')
print('   → z R1 1,5 kΩ (obecna lampa) i R5302 1 kΩ lampa zawsze świeci pełną jasnością; ECU tego nie wykryje (1,7 V < progu 3,0 V)')
