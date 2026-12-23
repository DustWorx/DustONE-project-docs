#!/usr/bin/env python3
"""Arkusz 5.2 — blokady sprzętowe wyjść stałych: rozrusznik (PROFET OUT3 + klucz masy cewki przekaźnika) i pompa (OUT5).

Decyzje Pawła 8.12.2026: (1) przycisk START na osobnym przewodzie START_SW, z wybudzaniem (WAKE_SW) połączony diodą — USB
ściąga WAKE_SW, ale nie udaje przycisku; (2) klucz masy = START wciśnięty × kill RUN ścieżki 1 × polecenie procesora
(STARTER_CMD) — przy zatrzymaniu przez firmware klucz masy otwiera się przed PROFET-em i cewka gaśnie w diodzie + TVS 24 V.
Wcześniejsze: ECU-SAF-019, -022 (dwa klucze, różne źródła polecenia), ECU-PWR-013 (uniwersalnie: cewka ≤ 6 A, ≤ 200 mH, ≤ 5 s; dioda + Zener ~24 V).

Źródła:
  Nexperia 74HC11-Q100; 74HCT11-Q100 Rev. 4 (11.08.2021): AEC-Q100 Grade 1, VCC 4,5–5,5 V (HCT), wejścia TTL VIH 2,0 V,
    VIL 0,8 V, wyjście ±4 mA; piny 1A 1, 1B 2, 1C 13, 1Y 12; 2A 3, 2B 4, 2C 5, 2Y 6; 3A 9, 3B 10, 3C 11, 3Y 8; GND 7, VCC 14.
  Nexperia BUK9Y15-100E (4.11.2016), AEC-Q101: VDS 100 V; RDS(on) ≤ 15 mΩ (VGS 5 V, 20 A, 25 °C); VGS ±10 V DC (±15 V impuls);
    ID 69 A, IDM 274 A, Ptot 195 W; VGS(th) ≤ 2,1 V; CISS ≤ 6139 pF, Qg ≤ 45,8 nC (5 V); piny 1–3 S, 4 G, mb D.
  Diodes SMCJ24AQ (AEC-Q101): VRWM 24 V, VBR 26,7–29,5 V, VC 38,9 V przy IPP 38,6 A (10/1000 µs), 1500 W, IR ≤ 5 µA.
  Nexperia PNE20030EP-Q (arkusz 5.1): IFSM 75 A (8,3 ms). Diodes BC807-40Q-7-F, Nexperia BAS16-Q (AEC-Q101) — jak na arkuszach 3.1, 3.2.
  Infineon BTS7008-2EPA Rev. 1.20: VDI(TH) 0,8–2,0 V, IDI ≤ 25 µA. onsemi BVSS138LT1G: VGS(th) 0,85–1,5 V, IDSS ≤ 0,5 µA.\n  TI SN74ACT10-Q1 SCAS784C (07.2025): VCC 4,5–5,5 V, VIH 2,0 V, VIL 0,8 V, IOH/IOL ±24 mA (VOH ≥ 3,7 V przy −24 mA, 4,5 V), ICC ≤ 80 µA, ΔICC ≤ 1,6 mA na wejście przy 3,4 V; piny jak 74HCT10.
"""
VDD5 = (4.75, 5.25)
VBAT = (6.0, 12.6, 18.0)
VC_TVS_WE = 35.5                   # SMCJ22CAQ na wejściu (arkusz 1.1)
I_CEWKA = 6.0                      # uniwersalnie: dowolna cewka ≥ 3 Ω przy 18 V (ECU-PWR-013, 8.12.2026)
L_MAX = 0.2                        # uniwersalnie: ≤ 200 mH

print('1. Wykrycie wciśnięcia START: Q5201 BVSS138L (bramka VDD5, dren START_SW, źródło START_N z R5202 10 kΩ do VDD5) → U5202 bramka 1')
VTH = (0.8, 1.5)
print(f'   wciśnięty: START_SW ≈ 0 V → VGS = VDD5 ≥ {VDD5[0]} V > VGS(th) maks. {VTH[1]} V → START_N ≤ 0,8 V (BVSS138L ≤ 10 Ω × 0,5 mA pomijalne)')
print(f'   puszczony: START_SW = VBAT_PROT (≥ 5,4 V przy 6 V) ≥ VDD5 → tranzystor zatkany, START_N = VDD5 przez R5202')
print(f'   próg przełączenia na START_SW ≈ VDD5 − VGS(th) = {VDD5[0] - VTH[1]:.2f}…{VDD5[1] - VTH[0]:.2f} V; wejście HCT: VIL ≤ 0,8 V, VIH ≥ 2,0 V')
i_przycisk = 12.6 / 20e3 + (12.6 - 0.7) / 20e3 + 3.3 / 10e3 + 5.0 / 10e3
print(f'   prąd przez styk przycisku przy 12,6 V ≈ {i_przycisk * 1e3:.1f} mA (R5201, R6104 przez D5202, Q4301, Q5201) — prąd zwilżania')
print('   procesor nie wpływa na START_N (osobny przesuwnik od Q4301 na arkuszu 4.3)')

print('2. Wejście PROFET rozrusznika: U5201 bramka 1 = STARTER_CMD × KILL_OK2 × ENDRV → R5208 10 kΩ / C5203 10 nF → STARTER_IN')
VOH = 4.4                          # HCT przy −4 mA, VCC 4,5 V
v_in = VOH * 47 / (10 + 47) - 25e-6 * 4.7e3
print(f'   stan wysoki na IN0 U5102 ≥ {v_in:.2f} V wobec VDI(TH) maks. 2,0 V')
assert v_in > 2.0 + 0.19
import math
tau = (10e3 * 47e3 / 57e3) * 10e-9
t_20 = tau * math.log(VOH * 47 / 57 / 2.0)
print(f'   opóźnienie wyłączenia: τ = {tau * 1e6:.0f} µs; spadek poniżej 2,0 V najwcześniej po {t_20 * 1e6:.0f} µs (+ opóźnienie własne PROFET)')

print('3. Klucz masy: U5202 (SN74ACT10-Q1): NAND(START_N) → NAND(START_PRESSED, KILL_EN1, STARTER_CMD) → NAND → R5211 220 Ω → Q5202 BUK9Y15-100E')
QG, RG, RDRV = 45.8e-9, 220.0, (4.5 - 3.7) / 24e-3   # SN74ACT10-Q1: VOH ≥ 3,7 V przy −24 mA
i_g = 5.25 / (RG + 0)
print(f'   prąd wyjścia bramki chwilowo ≤ {i_g * 1e3:.0f} mA (≤ 24 mA zalecane SN74ACT10-Q1)')
assert i_g <= 24e-3
t_off = (RG + RDRV) * QG / 2.5
print(f'   wyłączenie Q5202 ≈ {t_off * 1e6:.1f} µs (Qg / prąd przy plateau 2,5 V) < {t_20 * 1e6:.0f} µs — klucz masy otwiera się pierwszy')
assert t_off < t_20 / 3
RDS = 15e-3 * 1.2 * 2.0            # 5 V → 4,4 V: ×1,2; gorące złącze ×2 (zachowawczo)
p = I_CEWKA ** 2 * RDS
print(f'   straty przy {I_CEWKA} A: ≤ {p:.2f} W przez ≤ 5 s (RDS ≤ {RDS * 1e3:.0f} mΩ) → TJ ≤ {85 + p * 50:.0f} °C przy 50 K/W')
vbr_max, vc, ipp = 29.5, 38.9, 38.6
v_tvs = vbr_max + (vc - vbr_max) * I_CEWKA / ipp
for nazwa, vs in (('praca 18 V', VBAT[2]), ('impuls na wejściu (VC TVS wejścia)', VC_TVS_WE)):
    vds = vs + 0.9 + v_tvs
    print(f'   VDS przy otwarciu ({nazwa}): {vs} + 0,9 + {v_tvs:.1f} = {vds:.1f} V ≤ 100 V')
    assert vds < 100
print(f'   obciążenie KILL_EN1: R5207 100 kΩ → ≤ 33 µA (budżet ścieżki 1: ≤ 0,25 mA, scripts/kill_progi.py)')

print('4. Gaszenie cewki: D5203 PNE20030EP-Q + D5204 SMCJ24AQ między RLY_N a OUT3 — wyjście uniwersalne: ≤ 6 A, ≤ 200 mH')
for L in (0.02, 0.1, L_MAX):
    t = L * I_CEWKA / (v_tvs + 0.9)
    e = 0.5 * L * I_CEWKA ** 2
    i2t = I_CEWKA ** 2 * t / 3
    p_dop = 1500 * (t / 2 / 1e-3) ** -0.5      # krzywa mocy impulsu TVS: PPK ∝ td^−½ od 1,5 kW przy 1 ms (Z53); td = połowa trójkąta
    print(f'   L = {L * 1e3:3.0f} mH: zanik {t * 1e3:4.1f} ms, energia ≤ {e:.2f} J, szczyt TVS {v_tvs * I_CEWKA:.0f} W wobec ok. {p_dop:.0f} W '
          f'dopuszczalnych, I²t diody {i2t:.2f} A²s (≤ 11,7)')
    assert i2t < 11.7 and v_tvs * I_CEWKA < p_dop
print('   bez pomiaru cewki: granice wyjścia (6 A, 200 mH) obejmują typowe przekaźniki rozrusznika motocykli (3–6 Ω) z zapasem')
print('   PROFET wyłącza się pierwszy (np. spadek ENDRV albo KILL_OK2 przy trzymanym START): prąd cewki płynie przez D5153 (5.1),')
print('   przekaźnik puszcza wolniej (τ = L/R) — stan awaryjny, bez uszkodzenia')

print('5. Pompa: U5201 bramka 2 = PROFET_PUMP × ENDRV × ENDRV → PUMP_IN (47 kΩ do masy) → R5130 → IN0 U5103')
print('6. Uśpienie: R5201 i R6104 do VBAT_PROT — bez prądu przy puszczonym przycisku; D5202 bez napięcia;')
print('   Q5201 zatkany przy VDD5 = 0, START_SW = VBAT: IDSS ≤ 0,5 µA przy 50 V (jak Q4301); U5201, U5202, Q5202 bez zasilania')
print('7. Pojemność VDD5: C5201 + C5202 = 0,2 µF (wspólne opakowanie dla PROFET i pompy; klucz masy w osobnym — niezależność)')
