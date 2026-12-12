#!/usr/bin/env python3
"""Arkusz 5.5 [B/C] — driver wtryskiwaczy TLE9104SH: obwiednia wtryskiwaczy, energia wyłączenia, ciepło, sterowanie EN/RESN/IN.

Decyzje Pawła 9.12.2026: wtryskiwacze wysokoimpedancyjne ≥ 10 Ω, tryb nasycony (ECU-INJ-002); kanały 3 i 4 nieużywane;
pompka oleju 2T poza zakresem (tylko mieszanka). EN = żądanie MCU × KILL_OK2 × ENDRV (wolna bramka 3 U5201, arkusz 5.2),
RESN = KILL_EN1 (decyzja Pawła 1.11.2026).
Źródło: Infineon TLE9104SH Datasheet Rev. 1.31 (2020-09-30): VDD 4,5–5,5 V, VIO 3,0–5,5 V; wejścia ≤ VIO + 0,3 V; OUT 50 V maks.;
VDS(AZ) 50–60 V; RDS(on) ≤ 350 mΩ przy 150 °C; ID 3 A ciągle; IOC 1–4 A (domyślnie 2 A, filtr 60 µs); ISCB 4,5–5,6 A;
EAR 14 mJ przy ID(0) 1,4 A, TJ(0) 110 °C (10⁹ cykli), EAS 25 mJ przy 145 °C; EN: ściąganie 30–100 µA, VIH ≥ 2 V, VIL ≤ 1 V;
RESN i IN1–4: podciąganie 30–100 µA; IDD(on) ≤ 10 mA; tON/tOFF 15 µs typ.; RthJC ≤ 1,25 K/W; watchdog SPI 50 ms → wyjścia
wyłączone; pad niepodłączony wewnętrznie — do masy.
"""
R_MIN, RDS, D_MAX = 10.0, 0.35, 0.85
VCL = 50.0
EAR = 14e-3

print('1. Prąd wtryskiwacza (tryb nasycony, ECU-INJ-002: ≥ 10 Ω)')
for vb in (14.4, 16.0):
    for r in (10.0, 0.84 * 10.0, 11.7, 16.0):
        i = vb / (r + RDS)
        print(f'   VBAT {vb:4.1f} V, R {r:5.2f} Ω{" (10 Ω przy −40 °C, miedź −16 %)" if abs(r-8.4)<0.01 else ""}: {i:4.2f} A')
print('   → IOC ustawić przez SPI na 3 A (domyślne 2 A za blisko 1,9 A na zimno); ID 3 A ciągle, ISCB ≥ 4,5 A')

print('\n2. Energia wyłączenia na zacisku (E = ½·L·I² · VCL/(VCL − VBAT)) wobec EAR 14 mJ (10⁹ cykli)')
i = 14.4 / (R_MIN + RDS)
k = VCL / (VCL - 14.4)
for l_mh in (2, 4, 6, 8, 10):
    e = 0.5 * l_mh * 1e-3 * i * i * k
    print(f'   L {l_mh:2d} mH, I {i:.2f} A: {e*1e3:5.2f} mJ {"OK (≤ ½ EAR)" if e <= EAR/2 else ("≤ EAR" if e <= EAR else "PONAD EAR")}')
l_max = 2 * (EAR / 2) / (i * i * k)
print(f'   → granica uniwersalna z zapasem 2×: L ≤ {l_max*1e3:.1f} mH przy 10 Ω (Z57)')

print('\n3. Ciepło przy 10 000 obr/min (2T: jeden wtrysk na obrót na wtryskiwacz, 2 kanały), VBAT 14,4 V')
f = 10000 / 60
for l_mh in (4, 6):
    e = 0.5 * l_mh * 1e-3 * i * i * k
    p_cl = 2 * f * e
    p_cond = 2 * i * i * RDS * D_MAX
    p = p_cl + p_cond + 0.05
    print(f'   L {l_mh} mH: zacisk {p_cl:4.2f} W + przewodzenie {p_cond:4.2f} W + VDD 0,05 W = {p:4.2f} W')
    for opis, rth, tp in (('pad → płyta Al, ostrożnie', 20, 72), ('pad → płyta Al, typowo', 12, 64), ('bez płyty (PCB → wnętrze 85 °C)', 30, 85)):
        print(f'      {opis:32s}: Tj ≈ {tp + rth*p:5.1f} °C')
print('   → TLE9104 w B/C oddaje ciepło przez pad, przelotki i podkładkę do płyty Al (jak blok CDI w A, Z54); bez płyty za gorąco')

print('\n4. Sterowanie')
for vdd5 in (4.9, 5.1):
    v = vdd5 * 15 / 25
    print(f'   EN z bramki 74HCT11 (VDD5 {vdd5} V) przez 10 k / 15 k: {v:.2f} V bez obciążenia; z wewn. ściąganiem 30–100 µA '
          f'{v - 100e-6*6e3:.2f}–{v - 30e-6*6e3:.2f} V (VIH ≥ 2 V, maks. VIO + 0,3 ≥ 3,53 V)')
print('   bramka bez zasilania albo stan niski: 15 k + wewn. ściąganie → 0 V — wyjścia wyłączone (ECU-SAF-016)')
print('   RESN = KILL_EN1 (logika 3,3 V, wysoki ≥ 2,68 V, arkusz 3.2): VIH ≥ 2 V; wewnętrzne podciąganie RESN tylko zasila węzeł —')
print('   bez obciążenia budżetu ścieżki 1 (0,25 mA); STOP → KILL_EN1 niski → reset TLE9104, rejestry domyślne (OUT_EN = 0)')
print('   IN1/IN2 z procesora (3,3 V) + 4,7 kΩ do masy: wewn. podciąganie ≤ 100 µA → ≤ 0,47 V < VIL 1 V przy procesorze w resecie;')
print('   obciążenie pinu przy stanie wysokim 0,7 mA. IN3/IN4 wprost do masy (kanały nieużywane), OUT3/OUT4 niepodłączone')
print('   Kolejność bezpieczeństwa: EN niski wyłącza wyjścia niezależnie od IN i rejestrów; watchdog SPI 50 ms wyłącza je przy zawieszeniu')
