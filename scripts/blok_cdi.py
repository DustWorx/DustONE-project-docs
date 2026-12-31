"""Blok AC-CDI (arkusz 3.1) — próg ogranicznika, rozładowanie, straty, sterowanie klucza kill.

Decyzje Pawła 3.12.2026: dwa klucze na uzwojeniu wzbudzającym — tyrystor ogranicznika (TN3050H, wyzwalany
łańcuchem TVS z kondensatora, bez zasilania ECU) i MOSFET ścieżki 1 kill (IPBE65R145CFD7A, bramka z VBAT przy
włączonym PMIC). Decyzje Pawła 30.12.2026 (O-081, arkusz 3.1 rew. T): kondensator 2 × 1,2 µF, dioda HS3MH (D3102) w szeregu z uzwojeniem
i tłumik 15 kΩ + 1 nF przed nią (scripts/drgania_uzwojenia.py), dioda S3M (D3107) przy cewce, jak w fabrycznym CDI.
Decyzje Pawła 8.12.2026 (uniwersalność — różne cewki, jedna naraz): blok liczony na obwiednię zamiast na Betę — szczytowy prąd
uzwojenia wzbudzającego do granicy I_GRANICA (ECU mierzy go sam i ostrzega powyżej, ECU-IGN-042), cewka WN o indukcyjności
pierwotnej ≥ 30 µH (Z55, p. 5); obudowa z tworzywa + płyta aluminiowa pod ECU, połączona z PCB przez podkładki izolacyjne (Z54).
Od 30.12.2026 (decyzja Pawła) ładuje ECU: Q3103 zwiera i puszcza uzwojenie, koniec ładowania przy 250 V (scripts/zaplon.py); ogranicznik jest tylko
zabezpieczeniem. Uzwojenie bez obciążenia daje ok. 0,046 V na obr/min (pomiar 30.12.2026), nie 0,4 V — Z37 obalone.
Źródła: Bourns SMBJ-Q (SMBJ130A-Q: VBR 144–159 V przy 1 mA, VC 209 V przy 2,9 A, IR ≤ 1 µA, AEC-Q101; od 22.12.2026 zamiast Littelfuse TPSMB130A-VR o tych samych danych);
  αT: Littelfuse TPSMB-VR ≤ 0,108 %/K (maks.), Bourns typowo 0,1 %/K — w obliczeniach 0,108 %/K (założenie Z63);
ST TN3050H Rev 3 (IGT 10–50 mA, VGT ≤ 1,3 V w 25 °C; produkt.md 3.2); Infineon IPBE65R145CFD7A Rev 2.1
(650 V, RDS(on) ≤ 145 mΩ przy VGS 10 V, VGS(th) 3,5–4,5 V, Qg 36 nC, VSD 1,1 V typ. przy 8,5 A);
Vishay BYG23M (1000 V, 1,5 A, VF ≤ 1,7 V przy 1 A), S3M (1000 V, 3 A, VF ≤ 1,15 V przy 3 A, IFSM 100 A, Tj ≤ 175 °C, RθJA 47 K/W przy polu 8×8 mm,
RθJL 13 K/W — Vishay 88713); Taiwan Semiconductor HS3MH (A2102: 1000 V, 3 A, VF ≤ 1,7 V przy 3 A, typowo 1,1 V przy 1 A i 1,31 V przy 3 A, Tj ≤ 150 °C,
wykres obciążalności: 3 A do 105 °C na wyprowadzeniach, 0 A przy 150 °C → RθJL ok. 11 K/W); TN3050H: VTO ≤ 0,88 V, RD ≤ 14 mΩ (Tj 150 °C), Rth(j-a) 45 K/W przy 1 cm² miedzi, Rth(j-c) 0,8 K/W
(DS11813 Rev 3 s. 2–3); IPBE65R145CFD7A: RDS(on) 0,121 → 0,271 Ω typ. od 25 do 150 °C (× 2,24), Rth(j-c) ≤ 1,27 K/W, RthJA
w karcie brak (Z54); KEMET F862DU125K310ZLH0J 1,2 µF ±10 % 630 V DC (F3092, 22,5 mm, AEC-Q200): dU/dt 200 V/µs, tan δ ≤ 0,2 % przy 1 kHz; Nexperia BC847B-Q.
"""
import math

# ---------------- 1. próg ogranicznika ----------------
VBR_MIN, VBR_MAX, IT = 144.0, 159.0, 1e-3       # SMBJ130A-Q przy IT = 1 mA, 25 °C
ALFA = 0.108e-2                                  # 1/K — maks. Littelfuse TPSMB-VR; Bourns podaje typowo 0,1 %/K (Z63)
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


print('1. Próg ogranicznika (2 × SMBJ130A-Q + 22 Ω, R_GK 150 Ω, TN3050H)')
progi = {}
for tj in (-40, 25, 125):
    lo, ilo = prog(tj, 'min'); hi, ihi = prog(tj, 'max')
    progi[tj] = (lo, hi)
    print(f'   Tj {tj:4d} °C: {lo:6.1f} … {hi:6.1f} V   (prąd bramki przy zadziałaniu {ilo*1e3:.0f}–{ihi*1e3:.0f} mA)')
t330 = 25 + ((330 - (progi[25][1] - N_TVS * VBR_MAX)) / (N_TVS * VBR_MAX) - 1) / ALFA
print(f'   W 25 °C w oknie 270–330 V: {"TAK" if 270 <= progi[25][0] and progi[25][1] <= 330 else "NIE"}; '
      f'górna granica przekracza 330 V od Tj ≈ {t330:.0f} °C')
LIM_MAX = max(v[1] for v in progi.values())
print(f'   Najniższy próg {progi[-40][0]:.0f} V > koniec ładowania przez ECU z błędem pomiaru 261 V: '
      f'{"OK" if progi[-40][0] > 261 else "ZA NISKO"}; najwyższy {LIM_MAX:.0f} V ≤ 60 % VDRM 720 V, < 650 V MOSFET, < 630 V kondensatora')

# ---------------- 2. rozładowanie (ECU-IGN-026) ----------------
R_DIS = 3 * 330e3
C_NOM, TOL_C = 2 * 1.2e-6, 0.10                  # C3101 ‖ C3102, F862 ±10 % (decyzja Pawła 30.12.2026)
C_MAX, C_MIN = C_NOM * (1 + TOL_C), C_NOM * (1 - TOL_C)
R_POM = 5 * 1.00e6                               # łańcuch pomiarowy kondensatora (arkusz 3.3) — dodatkowo, nie liczony do wymagania
V0, U_REG = LIM_MAX, 261.0                       # najwyższe napięcie przy usterce i w pracy (250 V + błąd pomiaru, pomiary_wn.py)
t60 = R_DIS * 1.01 * C_MAX * math.log(V0 / 60)
print(f'\n2. Rozładowanie: R_dis = 3 × 330 kΩ = {R_DIS/1e6:.2f} MΩ, C ≤ {C_MAX*1e6:.2f} µF: '
      f'{V0:.0f} V → 60 V w {t60:.2f} s, z {U_REG:.0f} V w {R_DIS * 1.01 * C_MAX * math.log(U_REG / 60):.2f} s (wymagane ≤ 5 s): {"OK" if t60 <= 5 else "ZA DŁUGO"}')
assert t60 <= 5, 'ECU-IGN-026'
r_par = 1 / (1 / R_DIS + 1 / R_POM)
spadek = 1 - math.exp(-20e-3 / (r_par * C_NOM))
print(f'   Spadek napięcia między ostatnim impulsem ładującym a iskrą przy kopnięciu (20 ms, {C_NOM*1e6:.1f} µF, oba łańcuchy): '
      f'{spadek*100:.1f} % (≈ {spadek*250:.0f} V przy 250 V)')
print(f'   Moc łańcucha przy {V0:.0f} V: {V0**2/R_DIS*1e3:.0f} mW ({V0**2/R_DIS/3*1e3:.0f} mW na rezystor, {V0/3:.0f} V na rezystor)')

# ---------------- 3. straty w funkcji szczytowego prądu uzwojenia (30.12.2026 — dioda w szeregu) ----------------
# Dioda D3102 przepuszcza prąd tylko w jedną stronę, więc uzwojenie trzymane w zwarciu ma prąd zmienny od zera do szczytu, bez połówki ujemnej.
# Średnia i skuteczna wobec szczytu przy 10 000 obr/min z modelu płytki (scripts/zaplon.py D: 0,81 i 1,04 A przy 1,67 A; 0,94 i 1,22 A przy 1,95 A).
I_GRANICA = 2.2                                  # A — granica ostrzeżenia ECU-IGN-042 (do 30.12.2026: 3,5 A)
I_BETA = 1.7                                     # A — Beta, model z pomiaru uzwojenia 30.12.2026 (mocne uzwojenie: 1,95 A)
K_SR, K_SK = 0.49, 0.63                          # uzwojenie zwarte cały czas: praca i STOP
K_SR_O, K_SK_O, K_SR_T, K_SK_T = 0.36, 0.50, 0.30, 0.46   # usterka: Q3103 nie zwiera, w każdym obrocie działa ogranicznik — D3102 i osobno Q3102
R_ON_HOT = 0.145 * 2.24                          # RDS(on) maks. przy 150 °C
VTO, RD_THY = 0.88, 0.014
VF0, RF = 1.27, 0.143                            # HS3MH: krzywa typowa 0,98 V + 0,11 Ω·i podniesiona do VF maks. 1,7 V przy 3 A (25 °C; na gorąco mniej)
f_max = 10000 / 60
T_MILLER = 12e-9 / ((12 - 5) / 3.3e3)            # s — Q3103 załącza się przy naładowanym kondensatorze: Qgd 12 nC, bramka przez 3,3 kΩ z 12 V


def dioda_cewki(u, c, L, R):
    """Iskra: tyrystor do przejścia napięcia przez zero, potem prąd cewki gaśnie w D3107. Zwraca szczyt prądu, energię w D3107 i w tyrystorze."""
    v, i, dt, e_d, e_t, pk = u, 0.0, 2e-8, 0.0, 0.0, 0.0
    while v > 0:
        ut = VTO + RD_THY * i
        i += (v - R * i - ut) / L * dt
        v -= i / c * dt
        e_t += ut * i * dt
        pk = max(pk, i)
    while i > 0:
        ud = 0.75 + 0.133 * i if i < 3 else 1.15 + 0.02 * (i - 3)      # S3M: ≤ 1,15 V przy 3 A, wyżej przyjęte 20 mΩ
        e_d += ud * i * dt
        i -= (R * i + ud) / L * dt
    return pk, e_d, e_t


L_BETA, R_LUK, R_MIEDZ = 61e-6, 1.3, 0.4         # cewka Bety: L i R z impulsu z palącym się łukiem (2.12.2026); 0,4 Ω = sam drut, bez łuku


def reszta(u):
    """D3101, obwód RC, łańcuch rozładowujący, D3107 i Q3101 przy iskrze w każdym obrocie, kondensator zapłonowy."""
    _, e_d, e_t = dioda_cewki(u, C_MAX, L_BETA, R_LUK)
    return C_MAX * u * f_max * 1.4 + 4.7e-9 * u ** 2 * f_max + u ** 2 / R_DIS + (e_d + e_t) * f_max + 0.05


def straty(i_pk):
    """[W]: D3102, Q3103 przewodzenie i przełączanie, D3102 i Q3102 przy usterce Q3103. Przełączanie: 1 załączenie przy pełnym napięciu i ≤ 2 wyłączenia (≤ 1 µs) na obrót."""
    d = lambda sr, sk: VF0 * sr * i_pk + RF * (sk * i_pk) ** 2
    return (d(K_SR, K_SK), R_ON_HOT * (K_SK * i_pk) ** 2, .5 * U_REG * i_pk * (T_MILLER + 2e-6) * f_max,
            d(K_SR_O, K_SK_O), VTO * K_SR_T * i_pk + RD_THY * (K_SK_T * i_pk) ** 2)


P_RESZTA, P_RESZTA_O = reszta(U_REG), reszta(LIM_MAX)
print('\n3. Straty bloku (10 000 obr/min, wszystkie maksima naraz):')
for i_pk, opis in ((I_BETA, 'Beta'), (I_GRANICA, 'granica ostrzeżenia')):
    d, q, sw, d_o, thy = straty(i_pk)
    print(f'   {i_pk:.1f} A ({opis}): D3102 {d:.2f} W, Q3103 {q:.2f} + {sw:.2f} W, reszta {P_RESZTA:.2f} W → praca {d + q + sw + P_RESZTA:.2f} W; '
          f'STOP: D3102 {d:.2f} W, Q3103 {q:.2f} W; usterka Q3103: D3102 {d_o:.2f} W, Q3102 {thy:.2f} W, razem {d_o + thy + P_RESZTA_O:.2f} W')

# ---------------- 4. sterowanie bramki MOSFET-u kill (rew. C, 4.12.2026) ----------------
print('\n4. Bramka MOSFET-u kill (IPBE65R145CFD7A) — rew. C: R3112 3,3 kΩ, C3110 4,7 nF, bazy 22 kΩ')
R_G, VZ = 3.3e3, (13.8, 15.6)                    # onsemi SZBZX84C15LT1G przy 5 mA
C_GS, C_ISS_EF, QGD = 4.7e-9, 3.6e-9, 12e-9      # C_ISS_EF = Qg 36 nC / 10 V
for vbat in (7.0, 12.0, 18.0, 35.0):
    vg = min(vbat - 0.1, VZ[1])
    i_run = (vbat - 0.1 - 0.2) / R_G
    p_z = max(0.0, (vbat - 0.1 - VZ[1]) / R_G) * VZ[1]
    print(f'   VBAT {vbat:4.0f} V: VGS w STOP {vg:4.1f} V; prąd ściągania w RUN {i_run*1e3:5.2f} mA; Zener w STOP {p_z*1e3:3.0f} mW (SZBZX84C15L 225 mW)')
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
print(f'\n6. Zapas firmware (ECU-IGN-041): Q3102 rozwarty, procesor zwiera uzwojenie przy 380 V; prąd ≤ {I_GRANICA} A, C ≥ {C_MIN*1e6:.2f} µF (2,4 µF − 10 %)')
U_PROJ = 600.0                                   # napięcie projektowe ECU-IGN-027 (decyzja Pawła 21.12.2026)
V_FW, BLAD = 380.0, 0.038                        # próg i błąd pomiaru (dzielnik, odniesienie, próbkowanie) — pomiary_wn.py
NARAST = I_GRANICA / C_MIN / 1e6                 # V/µs — narastanie ładowania przy granicy prądu i najmniejszej C
T_FILTR, T_SKAN, T_PRZERW = 4.7e-6, 5e-6, 2e-6   # filtr RC dzielnika (arkusz 3.3), okres próbkowania ADC1, obsługa przerwania
for v in (12.0, 7.0):
    t = T_FILTR + T_SKAN + T_PRZERW + T_ON[v]
    szczyt = V_FW * (1 + BLAD) + NARAST * t * 1e6
    print(f'   VBAT {v:4.0f} V: opóźnienie {t*1e6:4.1f} µs → szczyt ≤ {szczyt:.0f} V (kondensator 630 V, MOSFET 650 V, VDRM 1200 V; '
          f'napięcie projektowe ECU-IGN-027 {U_PROJ:.0f} V → {"OK" if szczyt <= U_PROJ else "PRZEKROCZONE"})')
    assert szczyt <= U_PROJ, 'pojedyncza usterka ogranicznika przekracza napięcie projektowe ECU-IGN-027'

# ---------------- 5. obwód rozładowania tyrystora (Z22, Z55, O-081) ----------------
# Impuls 20 µs na cewce to ĆWIARTKA okresu drgań LC (15 iskier z 2.12.2026): dalszy ciąg obcina dioda przy cewce — w fabrycznym CDI, a od rew. T także u nas (D3107).
LC_BETA = 1.52e-10                               # s² — dopasowanie do impulsów na cewce (2.12.2026, 7000 obr/min), błąd 0,3 V; stan z palącym się łukiem
IFSM_S3M, DI_THY, DUDT_C = 100.0, 200e6, 200e6   # S3M jednorazowo 8,3 ms, TN3050H, F862 (karta)
print('\n5. Obwód rozładowania: impuls na cewce = ćwiartka okresu')
print(f'   Cewka Bety: L = {LC_BETA/2.5e-6*1e6:.0f} µH przy fabrycznym kondensatorze 2,5 µF ({LC_BETA/2.8e-6*1e6:.0f}–{LC_BETA/2.1e-6*1e6:.0f} µH dla 2,8–2,1 µF)')
for L, R, u, opis in ((L_BETA, R_LUK, U_REG, 'Beta, z łukiem'), (L_BETA, R_MIEDZ, U_REG, 'Beta, sam drut 0,4 Ω — najgorzej dla D3107'),
                      (30e-6, R_MIEDZ, U_REG, 'najmniejsza dopuszczalna cewka'), (30e-6, R_MIEDZ, LIM_MAX, 'jw. przy progu ogranicznika — usterka')):
    pk, e_d, e_t = dioda_cewki(u, C_MAX, L, R)
    di, du = u / L, pk / C_MIN
    print(f'      L {L*1e6:3.0f} µH, R {R:.1f} Ω, {u:.0f} V ({opis}): szczyt {pk:3.0f} A przez Q3101, potem D3107 (IFSM {IFSM_S3M:.0f} A); di/dt {di/1e6:.1f} A/µs; '
          f'dU/dt {du/1e6:.0f} V/µs (≤ 200); strata przy 10 000 obr/min D3107 {e_d*f_max:.2f} W, Q3101 {e_t*f_max:.2f} W')
    assert pk <= IFSM_S3M * (1 if u > U_REG else .9) and di <= DI_THY and du <= DUDT_C / 2, 'obwód rozładowania poza kartą'
print(f'   Energia iskry: {C_NOM*1e6:.1f} µF przy 250 V → {0.5*C_NOM*250**2*1e3:.0f} mJ ({C_MIN*1e6:.2f} µF i 239 V: {0.5*C_MIN*239**2*1e3:.0f} mJ, {C_MAX*1e6:.2f} µF i 261 V: {0.5*C_MAX*261**2*1e3:.0f} mJ); fabryczne CDI ok. 2,5 µF i 246–251 V → ok. 78 mJ')
pk = dioda_cewki(U_REG, C_NOM, L_BETA, R_MIEDZ)[0]
i_sk = pk * math.sqrt(math.pi / 4 * math.sqrt(L_BETA * C_NOM) * f_max) / 2      # ćwiartka sinusa na iskrę, połowa prądu na kondensator
print(f'   Każdy z kondensatorów: {i_sk:.1f} A skutecznie, strata {i_sk**2 * 0.002 * math.sqrt(L_BETA*C_NOM) / (C_NOM/2) * 1e3:.0f} mW przy tan δ 0,2 %')

# ---------------- 7. obwiednia cieplna ----------------
# Otoczenie 50 °C (SYS-ENV-003), reszta ECU: PMIC 1,5 W (najgorzej, scripts/bilans_szyn.py, 23.12.2026) + PROFET 0,36 W (produkt.md 9.2).
# Granice złącza: 20 K poniżej karty dla Q3102 i Q3103 (130 °C), 10 K dla D3102 (140 °C; VF liczone z maksimum w 25 °C), 20 K dla D3107 (155 °C, karta 175 °C).
# Obudowa z tworzywa + płyta aluminiowa pod ECU, połączona z PCB przez izolacyjne podkładki (decyzja Pawła 8.12.2026):
# złącze → płyta: Rth z karty + przelotki pod padem + podkładka; płyta → otoczenie — Z54 (do sprawdzenia na prototypie).
P_ECU, P_PMIC, T_PTC, T_OT = 1.50 + 0.36, 1.50, 85.0, 50.0        # T_PTC: Bourns MF-SM — zakres pracy F1101, F5401 do +85 °C (wnętrze przyjęte jak płyta)
WARIANTY = {  # opis: (Q3102 i Q3103, D3102, D3107 → płyta [K/W], płyta → otoczenie [K/W])
    'płyta Al — ostrożnie (20 / 33 / 35 K/W, płyta 6 K/W)': (20, 33, 35, 6),     # do 30.12.2026: płyta 7 K/W
    'płyta Al — typowo (15 / 28 / 30 K/W, płyta 5 K/W)': (15, 28, 30, 5),
}


def temperatury(i_pk, rq, rs, rw, rp):
    """[°C]: płyta, D3102, Q3103, Q3102, D3107 — najgorsze z pracy przy 10 000 obr/min i usterki, w której Q3103 nie zwiera."""
    d, q, sw, d_o, thy = straty(i_pk)
    t1 = T_OT + rp * (d + q + sw + P_RESZTA + P_ECU)
    t2 = T_OT + rp * (d_o + thy + P_RESZTA_O + P_ECU)
    e_w = dioda_cewki(U_REG, C_MAX, L_BETA, R_MIEDZ)[1] * f_max                  # sam drut, bez łuku
    return max(t1, t2), max(t1 + rs * d, t2 + rs * d_o), t1 + rq * (q + sw), t2 + rq * thy, t1 + rw * e_w


print(f'\n7. Obwiednia cieplna, otoczenie {T_OT:.0f} °C, 10 000 obr/min bez przerwy, wszystkie maksima naraz:')
for opis, w in WARIANTY.items():
    for i_pk in (I_BETA, I_GRANICA, 3.5):
        t = temperatury(i_pk, *w)
        dobrze = t[0] <= T_PTC and t[1] <= 140 and t[2] <= 130 and t[3] <= 130 and t[4] <= 155
        print(f'   {opis}, {i_pk:.1f} A: płyta i wnętrze {t[0]:.0f} °C (≤ {T_PTC:.0f}), D3102 {t[1]:.0f} °C (≤ 140), Q3103 {t[2]:.0f} °C, Q3102 {t[3]:.0f} °C (≤ 130), D3107 {t[4]:.0f} °C (≤ 155) — {"OK" if dobrze else "ZA GORĄCO"}')
        assert dobrze or i_pk > I_GRANICA, 'granica prądu uzwojenia nie mieści się cieplnie'
    # TPS65381A-Q1: RθJA 26,3 K/W (karta, płytka JEDEC) wobec powietrza w obudowie ~ temperatura płyty; z podkładką do płyty przyjęte ≤ 15 K/W
    t_pl = temperatury(I_GRANICA, *w)[0]
    print(f'      PMIC {P_PMIC:.1f} W: złącze {t_pl + 15*P_PMIC:.0f} °C z podkładką do płyty, {t_pl + 26.3*P_PMIC:.0f} °C bez podkładki (≤ 130 °C; karta 150 °C)')
    assert t_pl + 26.3 * P_PMIC <= 130, 'PMIC za gorący'
d, q, sw, _, _ = straty(I_BETA)
print(f'   Beta przy płycie 7 K/W: wnętrze {T_OT + 7*(d + q + sw + P_RESZTA + P_ECU):.0f} °C. Razem ECU: Beta {d + q + sw + P_RESZTA + P_ECU:.1f} W, przy {I_GRANICA} A {sum(straty(I_GRANICA)[:3]) + P_RESZTA + P_ECU:.1f} W')
