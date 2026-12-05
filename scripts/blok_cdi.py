"""Blok AC-CDI (arkusz 3.1) — próg ogranicznika, rozładowanie, straty, sterowanie klucza kill.

Decyzje Pawła 3.12.2026: dwa klucze na uzwojeniu wzbudzającym — tyrystor ogranicznika (TN3050H, wyzwalany
łańcuchem TVS z kondensatora, bez zasilania ECU) i MOSFET ścieżki 1 kill (IPBE65R145CFD7A, bramka z VBAT przy
włączonym PMIC); kondensator 1 µF + miejsce na drugi; prąd zwarcia uzwojenia — pomiar na prototypie (projekt na 2,5 A).
Źródła: Littelfuse TPSMB-VR (TPSMB130A-VR: VBR 144–159 V przy 1 mA, VC 209 V przy 2,9 A, αT ≤ 0,108 %/K, AEC-Q101);
ST TN3050H Rev 3 (IGT 10–50 mA, VGT ≤ 1,3 V w 25 °C; produkt.md 3.2); Infineon IPBE65R145CFD7A Rev 2.1
(650 V, RDS(on) ≤ 145 mΩ przy VGS 10 V, VGS(th) 3,5–4,5 V, Qg 36 nC, VSD 1,1 V typ. przy 8,5 A);
Vishay BYG23M (1000 V, 1,5 A, VF ≤ 1,7 V przy 1 A), S3M (1000 V, 3 A, VF ≤ 1,15 V przy 2,5 A); Nexperia BC847B-Q.
"""
import math

# ---------------- 1. próg ogranicznika ----------------
VBR_MIN, VBR_MAX, IT = 144.0, 159.0, 1e-3       # TPSMB130A-VR przy IT = 1 mA, 25 °C
ALFA = 0.108e-2                                  # 1/K — maksymalny współczynnik temperaturowy VBR z karty
RDYN = (209.0 - VBR_MAX) / 2.9                   # Ω — z VC przy Ipp (zachowawczo, cała różnica jako rezystancja)
N_TVS, R_S, R_GK = 2, 22.0, 150.0
IGT_25 = (10e-3, 50e-3); VGT_25 = (0.6, 1.3)     # TN3050H; minimum VGT przyjęte 0,6 V
K_IGT = {-40: 2.5, 25: 1.0, 125: 0.5}            # Z43 (−40 °C) i odczyt krzywej (125 °C) — względem 25 °C
K_VGT = {-40: 1.25, 25: 1.0, 125: 0.7}


def prog(tj, skrajny):
    vbr = (VBR_MIN if skrajny == 'min' else VBR_MAX) * (1 + ALFA * (tj - 25))
    igt = IGT_25[0 if skrajny == 'min' else 1] * K_IGT[tj]
    vgt = VGT_25[0 if skrajny == 'min' else 1] * K_VGT[tj]
    i = igt + vgt / R_GK
    return N_TVS * vbr + i * (N_TVS * RDYN + R_S) + vgt, i


print('1. Próg ogranicznika (2 × TPSMB130A-VR + 22 Ω, R_GK 150 Ω, TN3050H)')
progi = {}
for tj in (-40, 25, 125):
    lo, ilo = prog(tj, 'min'); hi, ihi = prog(tj, 'max')
    progi[tj] = (lo, hi)
    print(f'   Tj {tj:4d} °C: {lo:6.1f} … {hi:6.1f} V   (prąd bramki przy zadziałaniu {ilo*1e3:.0f}–{ihi*1e3:.0f} mA)')
t330 = 25 + ((330 - (progi[25][1] - N_TVS * VBR_MAX)) / (N_TVS * VBR_MAX) - 1) / ALFA
print(f'   W 25 °C w oknie 270–330 V: {"TAK" if 270 <= progi[25][0] and progi[25][1] <= 330 else "NIE"}; '
      f'górna granica przekracza 330 V od Tj ≈ {t330:.0f} °C')
LIM_MAX = max(v[1] for v in progi.values())
print(f'   Najniższy próg {progi[-40][0]:.0f} V > szczyt fabryczny 259 V i kopnięcie 249 V: '
      f'{"OK" if progi[-40][0] > 259 else "ZA NISKO"}; najwyższy {LIM_MAX:.0f} V ≤ 60 % VDRM 720 V, < 650 V MOSFET, < 630 V kondensatora')

# ---------------- 2. rozładowanie (ECU-IGN-026) ----------------
R_DIS = 3 * 390e3
C_MAX = 2 * 1e-6 * 1.10                          # C3101 + C3102 (obsadzony 1 µF), +10 %
C_NOM = 1e-6
R_POM = 5 * 1.00e6                               # łańcuch pomiarowy kondensatora (arkusz 3.3) — dodatkowo, nie liczony do wymagania
V0 = LIM_MAX
t60 = R_DIS * 1.01 * C_MAX * math.log(V0 / 60)
print(f'\n2. Rozładowanie: R_dis = 3 × 390 kΩ = {R_DIS/1e6:.2f} MΩ, C ≤ {C_MAX*1e6:.1f} µF: '
      f'{V0:.0f} V → 60 V w {t60:.2f} s (wymagane ≤ 5 s): {"OK" if t60 <= 5 else "ZA DŁUGO"}')
r_par = 1 / (1 / R_DIS + 1 / R_POM)
spadek = 1 - math.exp(-20e-3 / (r_par * C_NOM))
print(f'   Spadek napięcia między ostatnim impulsem ładującym a iskrą przy kopnięciu (20 ms, 1 µF, oba łańcuchy): '
      f'{spadek*100:.1f} % (≈ {spadek*250:.0f} V przy 250 V)')
print(f'   Moc łańcucha przy {V0:.0f} V: {V0**2/R_DIS*1e3:.0f} mW ({V0**2/R_DIS/3*1e3:.0f} mW na rezystor, {V0/3:.0f} V na rezystor)')

# ---------------- 3. straty przy prądzie zwarcia uzwojenia 2,5 A (Z46) ----------------
I_PK = 2.5
I_AVG_HALF = I_PK / math.pi                     # średnia z półokresu sinusoidy w całym okresie
I_RMS_HALF = I_PK / 2
R_ON_HOT = 0.145 * 2.0                          # RDS(on) w 125 °C ≈ 2 × wartość z 25 °C (CoolMOS — wykres 7 karty)
p_mos = I_RMS_HALF ** 2 * R_ON_HOT
p_neg = I_AVG_HALF * 0.9                         # dioda ciała MOSFET-u / S3M — półokres ujemny, zawsze przy obrotach
p_lim = I_AVG_HALF * 0.75 * 1.1                  # tyrystor ogranicznika: ~3 z 4 półokresów dodatnich przy wysokich obrotach
f_max = 10000 / 60
p_chg = C_MAX * LIM_MAX * f_max * 1.4            # dioda ładująca BYG23M: ładunek na obrót × VF
p_snub = 4.7e-9 * LIM_MAX ** 2 * f_max           # obwód RC: ładowanie i rozładowanie raz na obrót
p_dis = LIM_MAX ** 2 / R_DIS
print(f'\n3. Straty przy I_zwarcia = {I_PK} A (szczyt, Z46), 10 000 obr/min:')
for n, p in (('MOSFET kill — STOP, półokres dodatni', p_mos), ('półokres ujemny (dioda ciała + S3M) — zawsze', p_neg),
             ('tyrystor ogranicznika — praca regulacyjna', p_lim), ('dioda ładująca BYG23M (C 2,2 µF)', p_chg),
             ('obwód RC na tyrystorze', p_snub), ('łańcuch rozładowujący', p_dis)):
    print(f'   {n:48s}: {p:.2f} W')
p_praca = p_neg + p_lim + p_chg + p_snub + p_dis
print(f'   Razem w normalnej pracy (bez kill): {p_praca:.1f} W (dotychczasowy szacunek bloku ≤ 1,5 W — produkt.md 9)')

# ---------------- 4. sterowanie bramki MOSFET-u kill (rew. C, 4.12.2026) ----------------
print('\n4. Bramka MOSFET-u kill (IPBE65R145CFD7A) — rew. C: R3112 3,3 kΩ, C3110 4,7 nF, bazy 22 kΩ')
R_G, VZ = 3.3e3, (14.2, 15.8)                    # BZX84-C15
C_GS, C_ISS_EF, QGD = 4.7e-9, 3.6e-9, 12e-9      # C_ISS_EF = Qg 36 nC / 10 V
for vbat in (7.0, 12.0, 18.0, 35.0):
    vg = min(vbat - 0.1, VZ[1])
    i_run = (vbat - 0.1 - 0.2) / R_G
    p_z = max(0.0, (vbat - 0.1 - VZ[1]) / R_G) * VZ[1]
    print(f'   VBAT {vbat:4.0f} V: VGS w STOP {vg:4.1f} V; prąd ściągania w RUN {i_run*1e3:5.2f} mA; Zener w STOP {p_z*1e3:3.0f} mW (BZX84 250 mW)')
kill_hi = 3.234 - 0.25e-3 * 2.2e3                # VDD3_3 min − spadek na podciągnięciu przy obciążeniu 0,25 mA
ib = (kill_hi - 0.8) / 22e3 - 0.7 / 100e3
print(f'   Baza Q3106 z KILL_EN1 (≥ {kill_hi:.2f} V) przez 22 kΩ: {ib*1e6:.0f} µA → kolektor do {ib*200*1e3:.1f} mA (hFE ≥ 200) '
      f'wobec {(35-0.3)/R_G*1e3:.1f} mA przy 35 V')
print(f'   Ładunek Millera ~{QGD*1e9:.0f} nC na C_GS + Ciss: {QGD/(C_GS+1.7e-9):.2f} V bez udziału tranzystora — poniżej VGS(th) min. 3,5 V')
tau_on = R_G * (C_GS + C_ISS_EF)
T_ON = {v: tau_on * math.log((v - 0.1) / (v - 0.1 - 5.0)) for v in (7.0, 12.0)}
print(f'   Załączenie: τ = {tau_on*1e6:.0f} µs → VGS 5 V po {T_ON[12.0]*1e6:.0f} µs przy 12 V, {T_ON[7.0]*1e6:.0f} µs przy 7 V (kill: budżet 10 ms)')
print(f'   Obciążenie KILL_EN1 bazą 22 kΩ: ≈ {(kill_hi-0.8)/22e3*1e6:.0f} µA (w kill_progi.py do 0,25 mA)')

# ---------------- 6. zapas firmware ECU-IGN-041 — szczyt napięcia przy rozwartym ogranicznikiem ----------------
print('\n6. Zapas firmware (ECU-IGN-041): Q3102 rozwarty, procesor zwiera uzwojenie przy 380 V')
V_FW, BLAD = 380.0, 0.038                        # próg i błąd pomiaru (dzielnik, odniesienie, próbkowanie) — pomiary_wn.py
NARAST = 2.5                                     # V/µs — narastanie ładowania przy I_zw 2,5 A i 1 µF (Z46)
T_FILTR, T_SKAN, T_PRZERW = 4.7e-6, 5e-6, 2e-6   # filtr RC dzielnika (arkusz 3.3), okres próbkowania ADC1, obsługa przerwania
for v in (12.0, 7.0):
    t = T_FILTR + T_SKAN + T_PRZERW + T_ON[v]
    szczyt = V_FW * (1 + BLAD) + NARAST * t * 1e6
    print(f'   VBAT {v:4.0f} V: opóźnienie {t*1e6:4.1f} µs → szczyt ≤ {szczyt:.0f} V (kondensator 630 V, MOSFET 650 V, VDRM 1200 V)')
print('   Dawna wartość „≤ 410 V” w ECU-IGN-041 pomijała czas załączenia MOSFET-u (przy R3112 10 kΩ i C3110 10 nF szczyt byłby ~600 V)')

# ---------------- 5. obwód rozładowania tyrystora (Z22) ----------------
T_IMP = 20e-6                                    # zmierzony czas impulsu na cewce (wynik-pomiaru-wzbudzajacego.md)
print('\n5. Obwód rozładowania (Z22)')
for c in (0.47e-6, 1e-6, 2.2e-6):
    L = (T_IMP / math.pi) ** 2 / c
    print(f'   C = {c*1e6:.2f} µF → L ≈ {L*1e6:5.1f} µH, szczyt prądu {LIM_MAX/math.sqrt(L/c):4.0f} A, '
          f'di/dt maks. {LIM_MAX/L/1e6:4.1f} A/µs (limit 200 A/µs)')
print(f'   Narastanie napięcia na kondensatorze przy rozładowaniu: π·U/T ≈ {math.pi*LIM_MAX/T_IMP/1e6:.0f} V/µs '
      '(niezależne od C) — wymaganie dla kondensatora ≥ 2×')
L_MIN = LIM_MAX / 200e6
print(f'   Wymagane L ≥ {L_MIN*1e6:.1f} µH przy {LIM_MAX:.0f} V (200 A/µs); spełnione dla każdej C fabrycznej ≤ {(T_IMP/math.pi)**2/L_MIN*1e6:.0f} µF, '
      'jeśli impuls 20 µs jest półokresem drgań LC — bez dławika (decyzja Pawła 3.12.2026), pomiar na prototypie (Z22)')
