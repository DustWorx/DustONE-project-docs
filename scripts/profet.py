#!/usr/bin/env python3
"""Arkusz 5.1 — wyjścia PROFET: 4 × BTS7008-2EPA (8 kanałów). Obwód IS, wejścia, masa układu, termika, dioda gasząca na każdym
wyjściu (decyzja Pawła 7.12.2026), pobór w uśpieniu.

Źródło: Infineon BTS7008-2EPA Data Sheet Rev. 1.20 (2020-12-14):
  tab. 2 (s. 6)    piny: 1 GND, 2 IN0, 3 DEN, 4 IS, 5 DSEL, 6 IN1, 7 i 11 n.c., 8–10 OUT1, 12–14 OUT0 (rys. 4), EP = VS;
                   nieużywane IN/DEN/DSEL — 10 kΩ do masy;
  tab. 3 (s. 7–8)  VS −0,3…28 V; VBAT(LD) 35 V (Ri 2 Ω); −VBAT(REV) 16 V / 2 min; IGND ±50 mA; IDI −1…2 mA, IDI(REV) ≤ 10 mA;
                   VIS −1,5…VS; IIS −25 mA…IIS(SAT),max; TJ −40…150 °C;
  tab. 7 (s. 14)   VDI(TH) 0,8 / 1,3 / 2,0 V; IDI(H), IDI(L) 2 / 10 / 25 µA (prąd do układu — wewnętrzne ściąganie); VDI(CLAMP2) ≥ 6,5 V;
  tab. 10 (s. 19)  IGND(ACTIVE) ≤ 4 mA (wszystkie kanały, DEN wysoki, VS 18 V); IGND(STBY) ≤ 1,8 mA; IVS(SLEEP) ≤ 0,6 µA (TJ ≤ 85 °C);
  tab. 12, 13      tON ≤ 110 µs, tOFF ≤ 100 µs, narastanie 0,3–0,9 V/µs;
  tab. 17          IL(OVL0) 77–99 A (−40…25 °C), 65–85 A (150 °C); IL(NOM) 7,5 A (TA 85 °C); RDS(on) 9 mΩ typ. 25 °C, ≤ 16 mΩ 150 °C;
                   VDS(CLAMP) 33–42 V (−40 °C), 35–44 V (≥ 25 °C); EAS ≤ 75 mJ (IL = 2 × IL(NOM), TJ0 150 °C, VS 28 V); RthJA 30,9 K/W (2s2p);
  rozdz. 9 (s. 42) RSENSE > 820 Ω (400 Ω przy centralnej ochronie odwrotnej polaryzacji), typowo 1,2 kΩ;
  tab. 20–22       IIS(FAULT) 4,4 / 5,5 / 10 mA; IIS(SAT) 4,4–15 mA (VS 8–18 V), 4,1–15 mA (VS 6–18 V), przy RSENSE 1,2 kΩ;
                   IIS(OLOFF) 1,9 / 2,5 / 3,5 mA; IIS(EN) ≤ 1 µA; IIS(OFF) ≤ 0,5 µA; kILIS 5400 ± 35 % (20 mA) … ± 13,5 % (1 A) …
                   5450 ± 4 % (5,5 A), ± 3,9 % (10 A); tsIS(ON), tsIS(CC) ≤ 20 µs, ≤ 60 µs przy małym obciążeniu;
  tab. 24 (rozdz. 10)  RIN, RDEN, RDSEL 4,7 kΩ; RPD 47 kΩ; COUT 10 nF; CVS 100 nF; CVSGND 47 nF (miejsce); RGND 47 Ω;
                   RSENSE 1,2 kΩ; RIS_PROT, RADC 4,7 kΩ; RADC × CSENSE > 1 µs.
Nexperia PNE20030EP Product data sheet 18.12.2019 (wersja -Q: 9.03.2023, AEC-Q101): tab. 2 pin 1 K, pin 2 A; tab. 5 VRRM 200 V,
  IF(AV) 3 A, IFSM 75 A (8,3 ms, półsinus, Tj(init) 25 °C), Tj ≤ 175 °C; tab. 6 Rth(j-a) ≤ 185 K/W (standardowe pole), ≤ 115 K/W
  (pole katody 1 cm²); tab. 7 VF ≤ 0,98 V (3 A, 25 °C), ≤ 0,82 V (3 A, 125 °C); IR ≤ 1 µA (200 V, 25 °C), ≤ 35 µA (200 V, 125 °C);
  Qrr typ. 16 nC. Karta nie podaje VF przy 7,5 A — przyjęte ≤ 1,5 V (założenie Z52).
Diodes SMCJ22CAQ (arkusz 1.1): VC 35,5 V przy 42,2 A — najwyższe napięcie VBAT przy impulsach.
Infineon IAUC120N06S5L015 Rev. 1.0 (2022-07-12), AEC-Q101: 60 V, RDS(on) ≤ 2,13 mΩ (4,5 V), VGS(th) 1,2–2,2 V, VGS ±20 V, Qg ≤ 114 nC,
  IDSS ≤ 1 µA (25 °C). onsemi SZBZX84C15LT1G, AEC-Q101: VZ 13,8–15,6 V przy 5 mA, IR ≤ 50 nA przy 10,5 V.
ST DS12288 Rev 6 (STM32G474): PB12 TT_a (praca ≤ VDD + 0,3 V; graniczne 4,0 V), PE13, PD13, PE14 FT_a (praca ≤ 5,5 V);
  IINJ(PIN) −5 / 0 mA — dodatnie wstrzykiwanie niemożliwe (tab. 15). VDD ≥ 3,00 V (próg UV PMIC).
"""
import math

TOL = 0.01 + 100e-6 * 100            # rezystor 1 %, ≤ 100 ppm/K, rozrzut temperatury 100 K
VDD_MIN, VREF = 3.00, 3.30
LSB = VREF / 4096

# ---------- 1. Obwód IS: RA (IS → węzeł) + RB (węzeł → masa); węzeł → RF → pin ADC, CF przy pinie ----------
RA, RB, RF, CF = 1.02e3, 180.0, 4.7e3, 33e-9   # CF: X7R 0603 od 22.12.2026 (wcześniej C0G) — ±10 % tol., ±15 % temp.
I_SAT_MAX, I_FAULT, I_SAT_MIN6 = 15e-3, (4.4e-3, 10e-3), 4.1e-3
I_OLOFF = (1.9e-3, 3.5e-3)
K_NOM = 5450 * (1 - 0.04)             # kILIS przy 5,5–10 A, najmniejszy → największy IIS
print('1. Obwód IS (RA 1,02 kΩ + RB 180 Ω, RF 4,7 kΩ, CF 33 nF)')
r_sum = ((RA + RB) * (1 - TOL), (RA + RB) * (1 + TOL))
print(f'   RSENSE = RA + RB = {r_sum[0]:.0f}…{r_sum[1]:.0f} Ω  (karta: > 820 Ω bez centralnej ochrony; warunek IIS(SAT): 1,2 kΩ)')
assert r_sum[0] > 820
v_max = I_SAT_MAX * RB * (1 + TOL)
print(f'   ADC najwyżej {v_max:.2f} V przy IIS(SAT) 15 mA — granica pracy TT (PB12) {VDD_MIN + 0.3:.2f} V')
assert v_max <= VDD_MIN + 0.3
i_4v = 4.0 / (RB * (1 + TOL))
print(f'   wartość graniczna 4,0 V (TT, także bez zasilania) dopiero przy IIS {i_4v * 1e3:.1f} mA — zapas {i_4v / I_SAT_MAX - 1:.0%} '
      f'ponad IIS(SAT) z karty (podanej dla VS ≤ 18 V)')
v_f = (I_FAULT[0] * RB * (1 - TOL), I_FAULT[1] * RB * (1 + TOL))
v_sat6 = I_SAT_MIN6 * RB * (1 - TOL)
v_nom = 7.5 / K_NOM * RB * (1 + TOL)
v_ol = (I_OLOFF[0] * RB * (1 - TOL), I_OLOFF[1] * RB * (1 + TOL))
print(f'   usterka IIS(FAULT): {v_f[0]:.2f}…{v_f[1]:.2f} V; przy VS 6 V najmniej {v_sat6:.2f} V (IIS(SAT) 4,1 mA)')
print(f'   7,5 A (kILIS −4 %): ≤ {v_nom:.3f} V; obciążenie w stanie WYŁ. zwarte do VS — IIS(OLOFF): {v_ol[0]:.2f}…{v_ol[1]:.2f} V')
assert v_f[0] > 2 * v_nom
print(f'   rozdzielczość: {LSB * 1e3:.3f} mV/kod → {LSB / RB * 1e6:.2f} µA → {LSB / RB * 5450 * 1e3:.0f} mA prądu obciążenia na kod')
for il, k in ((0.1, 0.30), (0.5, 0.295), (3.0, 0.058)):
    v = il / 5400 * RB
    print(f'   {il:4.1f} A → {v * 1e3:5.1f} mV = {v / LSB:5.1f} kodu (kILIS ±{k:.0%})')
p_ra = (10e-3 ** 2 * RA, 14e-3 ** 2 * RA)
print(f'   moc RA: usterka trwała 10 mA → {p_ra[0] * 1e3:.0f} mW; nasycenie przy VS 18 V (≤ 14 mA) → {p_ra[1] * 1e3:.0f} mW → 1206 (0,25 W)')
p_rb = I_SAT_MAX ** 2 * RB
print(f'   moc RB przy 15 mA: {p_rb * 1e3:.0f} mW → 0603')
fg = 1 / (2 * math.pi * RF * CF)
tau = RF * CF
t_ust = 60e-6 + 1.25 * tau * math.log(4096 * 2)   # C X7R do +25 % (tolerancja + temperatura)
print(f'   filtr RF × CF: fg {fg:.0f} Hz, τ {tau * 1e6:.0f} µs (X7R: do {1.25*tau*1e6:.0f} µs); ustalenie do ½ kodu po zmianie DEN/DSEL ≤ {t_ust * 1e3:.2f} ms '
      f'(tsIS ≤ 60 µs + {math.log(8192):.1f} τ); RADC × CSENSE = {tau * 1e6:.0f} µs > 1 µs (tab. 24)')
assert tau > 1e-6

# ---------- 2. Odwrotna polaryzacja: PROFET-y z VBAT_IN, diody gaszące odcinane kluczem Q5101 ----------
print('2. Odwrotna polaryzacja (decyzja Pawła 7.12.2026: klucz w powrocie diod gaszących zamiast ochrony całej gałęzi mocy)')
print('   PROFET: VS = VBAT_IN; przy −16 V układ znosi odwrotną polaryzację sam (ReverseON, RGND, RSENSE > 820 Ω):')
i_is = 16 / r_sum[0]
print(f'   prąd pinu IS {i_is * 1e3:.1f} mA ≤ 25 mA (tab. 3)')
assert i_is <= 25e-3
RIN = 4.7e3
i_in_rev = 16 / (RIN * (1 - TOL))
print(f'   wejścia IN, DEN, DSEL przez 4,7 kΩ: ≤ {i_in_rev * 1e3:.1f} mA (IDI(REV) ≤ 10 mA)')
assert i_in_rev <= 10e-3
print('   Diody gaszące: anody do GND_FW, GND_FW do masy przez Q5101 (dren = masa, źródło = GND_FW).')
print('   Bez Q5101: masa (+) → dioda gasząca → OUT → dioda podłoża PROFET → VBAT (−) = zwarcie akumulatora przez dwie diody.')
VZ = (13.8, 15.6); R_G = 1e6; IR_Z = 50e-9; VGS_MAX = 20.0; VDS_Q = 60.0; VC_TVS = 35.5
vgs6 = 6.0 - IR_Z * R_G
print(f'   dobra polaryzacja: VGS = VBAT_IN (≥ {vgs6:.2f} V przy 6 V; upływ Zenera ≤ 50 nA × 1 MΩ) — RDS(on) ≤ 2,13 mΩ od 4,5 V')
assert vgs6 >= 4.5
i_z = (VC_TVS - VZ[0]) / R_G
print(f'   VBAT_IN {VC_TVS} V: VGS ≤ {VZ[1]} V < ±{VGS_MAX:.0f} V, prąd Zenera {i_z * 1e6:.0f} µA; w uśpieniu (≤ 13 V < VZ min {VZ[0]} V) tylko upływ')
assert VZ[1] < VGS_MAX
print(f'   odwrotny akumulator −14 V: D5101 przewodzi → VGS ≈ −0,7 V, Q5101 wyłączony; dioda podłoża Q5101 (źródło → dren) blokuje masa → GND_FW;')
print(f'   VDS ≈ 14 V; ujemny impuls do −{VC_TVS} V → VDS ≤ {VC_TVS + 1:.0f} V < {VDS_Q:.0f} V')
assert VC_TVS + 1 < VDS_Q
QG, I_RG = 114e-9, (12.6 - 0) / R_G
print(f'   włączenie przy podłączeniu akumulatora: Qg ≤ 114 nC / {I_RG * 1e6:.1f} µA ≈ {QG / I_RG * 1e3:.0f} ms (statycznie — bez znaczenia)')
print('   impuls ISO 7637-1 (2 ms): bramka rozładowuje się przez 1 MΩ wolniej niż impuls — Q5101 przewodzi, prąd przez diody gaszące')
print('   ogranicza rezystancja źródła impulsu (10 Ω): ≤ 11,5 A łącznie z TVS — w granicach IFSM diod i układów')

# ---------- 3. Poziomy wejść ----------
print('3. Wejścia IN, DEN, DSEL')
RGND = 47.0
dv_gnd = 4e-3 * RGND * (1 + TOL)
v_h = VDD_MIN - 25e-6 * RIN * (1 + TOL)
print(f'   stan wysoki z procesora: ≥ {v_h:.2f} V wobec progu ≤ 2,0 V + podniesienie masy układu ≤ {dv_gnd:.2f} V (IGND 4 mA × RGND)')
assert v_h > 2.0 + dv_gnd + 0.5
RPD_MCU = 47e3
print(f'   procesor w resecie (wysoka impedancja): wejście ściągane przez {RPD_MCU / 1e3:.0f} kΩ + wewnętrzne 2–25 µA → < 0,1 V')
v_bramka = 5.5 - 0 * RIN
print(f'   wyjście bramki AND (VDD5 ≤ 5,5 V) przez 4,7 kΩ: ≤ {v_bramka:.1f} V < VDI(CLAMP2) min 6,5 V')

# ---------- 4. Termika ----------
print('4. Termika (RDS(on) ≤ 16 mΩ przy 150 °C, RthJA 30,9 K/W, otoczenie w obudowie 85 °C)')
RDS, RTH, TA = 16e-3, 30.9, 85.0
UKLADY = {
    'U5101 postojowe + wentylator': (0.5, 6.0),
    'U5102 rozrusznik + aux 1': (5.4, 7.5),
    'U5103 pompa [B/C] / aux 3 [A] + aux 2': (4.0, 7.5),
    'U5104 mijania + drogowe': (3.5, 4.6),
}
for nazwa, (i0, i1) in UKLADY.items():
    p = (i0 ** 2 + i1 ** 2) * RDS
    tj = TA + p * RTH
    print(f'   {nazwa:40s} {i0:3.1f} A + {i1:3.1f} A → {p:4.2f} W, TJ ≤ {tj:4.0f} °C')
    assert tj < 150
p2 = 2 * 7.5 ** 2 * RDS
print(f'   granica kanału: oba kanały 7,5 A → {p2:.2f} W, TJ ≤ {TA + p2 * RTH:.0f} °C')

# ---------- 5. Dioda gasząca PNE20030EP-Q na każdym wyjściu ----------
print('5. Dioda gasząca PNE20030EP-Q (anoda do GND_FW → Q5101 → masa, katoda do OUT)')
VC_TVS, VRRM = 35.5, 200.0
print(f'   napięcie wsteczne = VS ≤ {VC_TVS} V (VC SMCJ22CAQ) wobec VRRM {VRRM:.0f} V')
assert VC_TVS < 0.5 * VRRM
IFSM, TP = 75.0, 8.3e-3
i2t_dop = IFSM ** 2 * TP / 2 * 0.5           # półsinus; 50 % — Tj(init) w ECU do 85 °C zamiast 25 °C z karty
print(f'   pojedynczy impuls: I²t dopuszczalne {i2t_dop:.1f} A²s (IFSM 75 A 8,3 ms, ½ na Tj(init) do 85 °C)')
for nazwa, i0, tau in (('kanał 7,5 A, τ = L/R 100 ms', 7.5, 0.1), ('przekaźnik 1 A, τ 20 ms', 1.0, 0.02),
                       ('zwarcie wiązki: IL(OVL0) 99 A, L ≤ 5 µH, R ≥ 20 mΩ → τ ≤ 250 µs', 99.0, 250e-6)):
    i2t = i0 ** 2 * tau / 2
    print(f'   {nazwa:62s} I²t {i2t:6.3f} A²s')
    assert i2t < i2t_dop
VF = 1.5                                       # Z52 — karta nie podaje VF przy 7,5 A
TJ_DOP, TA = 150.0, 85.0
for rth, pole in ((185.0, 'standardowe pole'), (115.0, 'pole katody 1 cm²')):
    p_dop = (TJ_DOP - TA) / rth
    print(f'   powtarzane wyłączanie ({pole}, Rth {rth:.0f} K/W): P ≤ {p_dop:.2f} W → częstość × I × τ ≤ {p_dop / VF:.2f} A '
          f'(energia w diodzie na wyłączenie ≤ VF × I × τ, VF ≤ {VF} V)')
f_dop = (TJ_DOP - TA) / 185.0 / VF / (7.5 * 0.03)
print(f'   przykład: 7,5 A, τ 30 ms → ≤ {f_dop:.1f} wyłączenia/s; wyjścia bez PWM (wymaganie)')
IR = 35e-6
print(f'   upływ przy kanale WŁ.: ≤ {IR * 1e6:.0f} µA (200 V, 125 °C) → ≤ {IR * VC_TVS * 1e3:.1f} mW; kanał WYŁ. i uśpienie: 0 V na diodzie, bez upływu')
print('   włączenie kanału w trakcie gaszenia: Qrr typ. 16 nC przy narastaniu PROFET 0,3–0,9 V/µs — pomijalne')
print('   przerwa masy ECU: prąd logiki (~0,12 A) wraca przez Q5101, diody gaszące i odbiorniki — masa ECU wyżej o ~0,7 V, ECU pracuje')
RDS_Q = 2.13e-3 * 2.0                          # ≤ 2,13 mΩ przy 4,5 V; ×2 — gorące złącze (zachowawczo)
e_q = 30.0 ** 2 * RDS_Q * 0.1 / 2
print(f'   Q5101: suma kanałów 30 A wyłączona naraz, τ 100 ms → energia w Q5101 ≤ {e_q:.2f} J (I²·RDS·τ/2, RDS ≤ {RDS_Q * 1e3:.2f} mΩ); '
      f'zwarcie wiązki 99 A × 250 µs → {99 ** 2 * RDS_Q * 250e-6 / 2 * 1e3:.0f} mJ — pomijalne wobec obudowy SSO8 (Ptot 167 W przy TC 25 °C)')

# ---------- 6. Uśpienie ----------
print('6. Uśpienie (IN i DEN niskie)')
i_sl = 4 * 0.6e-6
print(f'   4 × IVS(SLEEP) ≤ {i_sl * 1e6:.1f} µA (przydział produkt.md 6.1: ≤ 4 µA); RPD wyjść i obwód IS bez prądu przy wyłączonym układzie')
assert i_sl <= 4e-6
