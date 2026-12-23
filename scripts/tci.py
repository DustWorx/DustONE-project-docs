#!/usr/bin/env python3
"""Arkusz 3.4 — stopień zapłonu TCI [B/C]: LVC, sterowanie bramki, limit czasu ładowania, ograniczenie prądu,
opóźnienie ponownego uzbrojenia silnego wyłączenia, energia miękkiego wyłączenia, pomiar prądu na PC0.

Decyzje Pawła 6.12.2026: LVC na stałe (uzbrojone z budowy układu), odniesione do akumulatora (MMBTA92Q + BZX84-C20-Q) z ograniczeniem mocy; PB4 → zezwolenie silnego ściągnięcia
bramki (zamierzona iskra), PC0 → pomiar prądu cewki; limit czasu ładowania RC + TLV1822-Q1; progi zatwierdzone: limit 10 ms
(8,4–11,6 ms), Zener 27 V, ograniczenie prądu 7–11 A (BC847B-Q + 68 mΩ).
Źródła: ST STGB25N40LZAG DS12284 (VCE(sat) ≤ 1,25 V przy VGE 4 V / 6 A, ≤ 1,55 V przy VGE 4,5 V / 10 A / 175 °C; VGE(th)
1,3–2,1 V, 1,05 V przy 175 °C; RG 120 Ω; RGE 11–22 kΩ; ograniczenie 375–435 V; ESCIS 320 / 180 mJ; IC 25 A); Nexperia
BZX84-Q (C20: 18,8–21,2 V, C22: 20,8–23,3 V przy 5 mA, SZ ~16–18 mV/K, PZSM 40 W, AEC-Q101); Diodes MMBTA92Q (−300 V, VEBO −5 V, IC −500 mA, hFE ≥ 25 przy 1 i 30 mA, AEC-Q101); Nexperia BAT54-Q (VF ≤ 400 mV
przy 10 mA, IR ≤ 2 µA przy 25 V); TI TPS65381A-Q1 SLVSDJ1A (VDD6 5,4–6,6 V przy VBAT > 7 V, poniżej 7 V praca 100 %);
KTM 250/300 EXC TPI 2019 rozdz. 23 (pierwotne 0,337–0,412 Ω). Indukcyjność i przekładnia cewki — NIEZNANE (Z29): L 2–5 mH, N ~100.
"""
import math

R_COIL = (0.337, 0.412)
L_COIL = (2e-3, 5e-3)        # Z29
N = 100                      # Z29
U_PRZEB = 3000.0             # przebicie świecy przy ciśnieniu atmosferycznym (rząd wielkości, Z29)
T_PLYTKA = (-40.0, 125.0)    # zakres temperatury elementów na płytce

# --- 1. LVC odniesione do akumulatora (decyzja Pawła 6.12.2026, zastępuje Zener 27 V do masy):
#     COIL_OUT → R_E 2 × 2,2 kΩ → BAS16-Q → emiter MMBTA92Q; baza → BZX84-C20-Q → 1 kΩ → VBAT_IN; kolektor → bramka.
#     Kolektor IGBT ≤ U_akum + ΔU. Przy zrzucie obciążenia granica idzie w górę razem z instalacją — LVC nie załącza IGBT.
VZ20, SZ20 = (18.8, 21.2), 16.2e-3         # BZX84-C20-Q przy 5 mA; SZ typ. (karta: ±5 % seria C)
KOLANO = 2.0                               # prąd bazy ~10 µA, daleko poniżej 5 mA — VZ niższe (przyjęte do 2 V)
VZ = (VZ20[0] - SZ20 * (25 - T_PLYTKA[0]) - KOLANO, VZ20[1] + SZ20 * (T_PLYTKA[1] - 25))
R_E = 2 * 2.2e3
RGE = (11e3, 22e3)
VGE_I = (1.05, 3.5)                        # napięcie bramki potrzebne do prowadzenia prądu cewki
VD = (0.5, 0.75)                           # BAS16-Q w emiterze
VEB = (0.5, 0.75)                          # MMBTA92Q
dU = (VZ[0] + VD[0] + VEB[0] + VGE_I[0] / RGE[1] * R_E,
      VZ[1] + VD[1] + VEB[1] + VGE_I[1] / RGE[0] * R_E)
print(f'1. LVC: kolektor ≤ U_akum + {dU[0]:.1f}…{dU[1]:.1f} V (−40…125 °C, nieskorelowane) — niezależnie od akumulatora')
print(f'   na wtórnym przy miękkim wyłączeniu ≤ {dU[1]*N/1e3:.1f} kV przy każdym napięciu akumulatora (N {N}, Z29); '
      f'dawniej (Zener 27 V do masy) do 3,0 kV przy 7 V')
U_ZRZ = 50.0
print(f'   zrzut obciążenia {U_ZRZ:.0f} V (SYS-ENV-009): granica ≥ {U_ZRZ + dU[0]:.0f} V przy odniesieniu do linii; '
      f'przy odniesieniu ściętym przez TVS wejścia do ~35 V: ≥ {35 + dU[0]:.0f} V — powyżej {U_ZRZ:.0f} V, LVC nie załącza IGBT')
u_lvc = dU                                 # do dalszych obliczeń jako przyrost ponad akumulator
R_QH = 3.5 * 1.7                           # BVSS138L RDSon ≤ 3,5 Ω przy 5 V (25 °C), zachowawczo × 1,7 na gorąco
for uc in (45, 250, 435):
    ie = max(0.0, (uc - 14.4 - dU[0]) / R_E)
    print(f'   iskra: kolektor {uc:3d} V → prąd do bramki {ie*1e3:5.1f} mA, bramka {ie*R_QH:.2f} V < 1,05 V — '
          f'{"OK" if ie * R_QH < 1.05 else "ZA DUŻO"}; MMBTA92Q: {ie*(14.4+dU[1]):.1f} W przez µs, prąd bazy ≤ {ie/25*1e3:.1f} mA (hFE ≥ 25)')

# --- 1a. Ograniczenie mocy (foldback, decyzja Pawła 6.12.2026): COIL_OUT → 2 × 22 kΩ → BZX84-C22-Q → baza Q3502
VZ22, SZ22 = (20.8, 23.3), 18.0e-3
R_F, R_B = 2 * 22e3, 1.0e3
vzf = (VZ22[0] - SZ22 * (25 - T_PLYTKA[0]) - 1.0, VZ22[1] + SZ22 * (T_PLYTKA[1] - 25))
print(f'\n1a. Ograniczenie mocy: zaczyna przy VCE > {vzf[0] + 0.4:.1f}…{vzf[1] + 0.7:.1f} V')
vce_18 = 18.0 - 10.7 * 0.337
print(f'   awaria regulatora 18 V: VCE w ograniczeniu ≤ {vce_18:.1f} V < {vzf[0] + 0.4:.1f} V — bez wpływu (test negatywny)')
VBE_T = {-40: 0.73, 25: 0.60, 85: 0.48}
for u_s in (35.0, 45.0):
    for t, vbe in VBE_T.items():
        def i_lim(i):
            vce = u_s - i * 0.337
            i_f = max(0.0, (vce - vzf[1 if t > 0 else 0] - 0.5) / R_F)   # słabszy foldback: wyższy Zener
            return max(0.0, (vbe - i_f * R_B) / 0.068)
        i = 10.0
        for _ in range(50):
            i = 0.5 * i + 0.5 * i_lim(i)
        print(f'   zasilanie {u_s:.0f} V, {t:4d} °C: limit {i:4.1f} A, moc w IGBT {(u_s - i*0.337)*i:5.0f} W '
              f'(bez ograniczenia mocy: {(u_s - vbe/0.068*0.337)*vbe/0.068:4.0f} W)')
print('   limit 0 A → IGBT gasi cewkę przez LVC (ΔU ponad instalację) — jak miękkie wyłączenie, pkt 5')

# --- 2. Sterowanie bramki z VDD6 przez BC807-40Q, 220 Ω, BAT54-Q
VDD6 = (5.4, 6.6)
VCE_P, R_D, VF_S = 0.1, 220.0, 0.32
i_g = VDD6[0] / RGE[0]
print('\n2. Napięcie bramka–emiter w przewodzeniu (VDD6 min 5,4 V; spadek na R_S w emiterze):')
for i in (6.0, 7.0, 8.8):
    vge = VDD6[0] - VCE_P - i_g * R_D - VF_S - i * 0.068
    print(f'   {i:4.1f} A: VGE {vge:.2f} V (karta: VCE(sat) ≤ 1,25 V przy 4 V / 6 A, ≤ 1,55 V przy 4,5 V / 10 A)')
print(f'   VGE maks. {VDD6[1] - 0.05:.1f} V < ograniczenie bramki 12 V. Dla porównania wyjście AHCT przez Schottky: '
      f'{4.85 - 0.1 - VF_S - 7*0.068:.2f} V przy 7 A — poniżej 4 V')

# --- 3. Limit czasu ładowania: RC z X = ENS × IGN_GATE_CMD (5 V), próg 0,635 × VDD5, rozładowanie przez BAS16-Q + 1 kΩ
R_T, C_T = 105e3, 100e-9     # ERA-3A 0,1 % / C0G ±5 %
K = 17.4 / (10.0 + 17.4)     # dzielnik progu 10,0 k / 17,4 k
VX = 4.95                    # wyjście AHCT przy obciążeniu ~0,5 mA
k = K * 5.0 / VX
tol = 0.001 + 0.05 + 0.002 + 0.01   # R, C, dzielnik progu, przesunięcie i histereza
def t_lim(v0):
    return R_T * C_T * math.log((1 - v0 / VX) / (1 - k))
t_hi, t_lo = t_lim(0.0), t_lim(0.65)  # pełne rozładowanie / resztka na diodzie po krótkiej przerwie
T_MIN, T_MAX = t_lo * (1 - tol), t_hi * (1 + tol)
print(f'\n3. Limit czasu ładowania: R {R_T/1e3:.0f} kΩ, C {C_T*1e9:.0f} nF, próg {K:.3f} × VDD5 → {t_lo*1e3:.1f}–{t_hi*1e3:.1f} ms '
      f'(resztka na diodzie 0–0,65 V), z tolerancjami {T_MIN*1e3:.1f}–{T_MAX*1e3:.1f} ms (zatwierdzone 8,4–11,6 ms)')
assert T_MIN >= 8.4e-3 and T_MAX <= 11.6e-3
for ub in (7.0, 14.4):
    for L in L_COIL:
        r, i_cel = R_COIL[1], 7.0
        t = -L / r * math.log(1 - i_cel * r / ub)
        print(f'   najdłuższe zamierzone ładowanie do {i_cel:.0f} A: akumulator {ub:4.1f} V, L {L*1e3:.0f} mH → {t*1e3:.1f} ms '
              f'— {"poniżej limitu" if t < T_MIN else "LIMIT ZADZIAŁA"} (test negatywny T-IGN-032)')
rpm, dw = 10000, 3e-3
okres = 60 / rpm
v_pk = VX * (1 - math.exp(-dw / (R_T * C_T)))
print(f'   {rpm} obr/min, okres {okres*1e3:.0f} ms, ładowanie {dw*1e3:.0f} ms: RC dochodzi do {v_pk:.2f} V, próg {K*5:.2f} V — '
      f'rozładowanie przez 1 kΩ (τ 0,1 ms) przed następnym ładowaniem')

# --- 4. Ograniczenie prądu: R_S w emiterze, BC847B-Q ściąga węzeł przed diodą BAT54-Q (nie bramkę)
R_S = 0.068
VBE = {-40: 0.73, 25: 0.60, 85: 0.48, 125: 0.40}
print(f'\n4. Ograniczenie prądu: R_S {R_S*1e3:.0f} mΩ, próg VBE BC847B-Q (−2 mV/K):')
for t, v in VBE.items():
    print(f'   {t:4d} °C: {v/R_S:5.1f} A')
i_max = VBE[-40] / R_S
p_rs = 7.0**2 * R_S / 3 * dw / okres
print(f'   Moc R_S przy 7 A szczytowo, rampa, {dw*1e3:.0f} ms / {okres*1e3:.0f} ms: {p_rs:.2f} W (WSR3 3 W przy 70 °C)')
i_lim_sink = (VDD6[1] - 0.1 - 2.5) / R_D
print(f'   BC847B-Q w ograniczeniu: ≤ {i_lim_sink*1e3:.0f} mA, ≤ {i_lim_sink*3e3:.0f} mW (VCE ~3 V); dioda BAT54-Q odcina go od bramki '
      f'po zdjęciu sterowania — nie zbija LVC przy miękkim wyłączeniu z prądu ograniczenia')

# --- 5. Energia i czas miękkiego wyłączenia: kolektor = U_akum + ΔU → E = ½·L·I²·(U_akum + ΔU)/ΔU, t = L·I/ΔU
print('\n5. Miękkie wyłączenie (najgorzej: najmniejsze ΔU, najwyższy akumulator):')
t_soft_max = 0
for L in L_COIL:
    for i in (7.0, i_max):
        for ub in (14.4, 16.0):
            du = u_lvc[0]
            e = 0.5 * L * i**2 * (ub + du) / du
            t = L * i / du
            t_soft_max = max(t_soft_max, t)
            print(f'   L {L*1e3:.0f} mH, I {i:4.1f} A, akumulator {ub:4.1f} V: {e*1e3:4.0f} mJ w {t*1e3:.1f} ms '
                  f'(szczyt {i*(ub+du):.0f} W)')
print('   ESCIS (320 / 180 mJ) dotyczy impulsu ~400 V trwającego dziesiątki µs — właściwe sprawdzenie: Zth z karty dla zmierzonych L i I (Z29)')

# --- 6. Opóźnienie ponownego uzbrojenia silnego wyłączenia (ta sama stała RC co limit)
print(f'\n6. Ponowne uzbrojenie silnego wyłączenia po usterce: {T_MIN*1e3:.1f}–{T_MAX*1e3:.1f} ms '
      f'≥ najdłuższe miękkie wyłączenie {t_soft_max*1e3:.1f} ms — {"OK" if T_MIN > t_soft_max else "ZA KRÓTKO"} (dla L ≤ 5 mH, Z29)')
assert T_MIN > t_soft_max

# --- 7. Pomiar prądu na PC0: R_S → 1,00 kΩ → CAP_V_SENSE (2 × 20 kΩ = 10 kΩ do masy na arkuszu 3.3)
k_adc = 10e3 / (10e3 + 1e3)
print(f'\n7. PC0: {R_S*k_adc*1e3:.1f} mV/A; {i_max:.1f} A → {i_max*R_S*k_adc:.2f} V; 1 LSB (0,81 mV) = {0.81e-3/(R_S*k_adc)*1e3:.0f} mA')
print(f'   R_S rozwarty: emiter ≤ VDD6 − VGE(th) ≈ {VDD6[1]-1.05:.1f} V → pin ≤ {(VDD6[1]-1.05)*k_adc:.1f} V (FT_a ≤ 5,5 V, O-073)')
