"""Blok AC-CDI (arkusz 3.1) — próg ogranicznika, rozładowanie, straty, sterowanie klucza kill.

Decyzje Pawła 3.12.2026: dwa klucze na uzwojeniu wzbudzającym — tyrystor ogranicznika (TN3050H, wyzwalany
łańcuchem TVS z kondensatora, bez zasilania ECU) i MOSFET ścieżki 1 kill (IPBE65R145CFD7A, bramka z VBAT przy
włączonym PMIC); kondensator 1 µF + miejsce na drugi. Od 21.12.2026 (decyzja Pawła, krok BOM): 2 × 0,47 µF R76 raster 22,5 mm
(AEC-Q200) = 0,94 µF ±5 %; opcja 1,88 µF (C3104 + C3105) usunięta 23.12.2026 (decyzja Pawła: mniejsza płytka).
Decyzje Pawła 8.12.2026 (uniwersalność — różne cewki, jedna naraz): blok liczony na obwiednię zamiast na Betę —
prąd zwarcia uzwojenia wzbudzającego ≤ 3,5 A szczytu (ECU mierzy go sam i ostrzega powyżej, ECU-IGN-042), cewka WN o
indukcyjności pierwotnej ≥ 3 µH (Z55; od 30.12.2026 przy 250 V ≥ 60 µH ze względu na D3101, p. 5); obudowa z tworzywa + płyta aluminiowa pod ECU, połączona z PCB przez podkładki
izolacyjne (Z54). Beta: ładowanie fabrycznego kondensatora 0,8–2,3 V/µs → 0,8–2,3 A przy 1 µF (pojemność nieznana, Z45).
Od 30.12.2026 (decyzja Pawła) ładuje ECU: Q3103 zwiera i puszcza uzwojenie, koniec ładowania przy 250 V (scripts/zaplon.py); ogranicznik jest tylko
zabezpieczeniem. Uzwojenie bez obciążenia daje ok. 0,046 V na obr/min (pomiar 30.12.2026), nie 0,4 V — Z37 obalone.
Źródła: Bourns SMBJ-Q (SMBJ130A-Q: VBR 144–159 V przy 1 mA, VC 209 V przy 2,9 A, IR ≤ 1 µA, AEC-Q101; od 22.12.2026 zamiast Littelfuse TPSMB130A-VR o tych samych danych);
  αT: Littelfuse TPSMB-VR ≤ 0,108 %/K (maks.), Bourns typowo 0,1 %/K — w obliczeniach 0,108 %/K (założenie Z63);
ST TN3050H Rev 3 (IGT 10–50 mA, VGT ≤ 1,3 V w 25 °C; produkt.md 3.2); Infineon IPBE65R145CFD7A Rev 2.1
(650 V, RDS(on) ≤ 145 mΩ przy VGS 10 V, VGS(th) 3,5–4,5 V, Qg 36 nC, VSD 1,1 V typ. przy 8,5 A);
Vishay BYG23M (1000 V, 1,5 A, VF ≤ 1,7 V przy 1 A), S3M (1000 V, 3 A, VF ≤ 1,15 V przy 3 A, RθJA 47 K/W przy polu 8×8 mm,
RθJL 13 K/W — Vishay 88713); TN3050H: VTO ≤ 0,88 V, RD ≤ 14 mΩ (Tj 150 °C), Rth(j-a) 45 K/W przy 1 cm² miedzi, Rth(j-c) 0,8 K/W
(DS11813 Rev 3 s. 2–3); IPBE65R145CFD7A: RDS(on) 0,121 → 0,271 Ω typ. od 25 do 150 °C (× 2,24), Rth(j-c) ≤ 1,27 K/W, RthJA
w karcie brak (Z54); KEMET R76PN34705050J 0,47 µF 630 V (22,5 mm, AEC-Q200): dU/dt 1500 V/µs przy UR, × UR/U poniżej, szczyt 705 A (karta producenta); Nexperia BC847B-Q.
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
print(f'   Najniższy próg {progi[-40][0]:.0f} V > szczyt fabryczny 259 V i kopnięcie 249 V: '
      f'{"OK" if progi[-40][0] > 259 else "ZA NISKO"}; najwyższy {LIM_MAX:.0f} V ≤ 60 % VDRM 720 V, < 650 V MOSFET, < 630 V kondensatora')

# ---------------- 2. rozładowanie (ECU-IGN-026) ----------------
R_DIS = 3 * 390e3
C_MAX = 2 * 0.47e-6 * 1.05                       # C3101 ‖ C3102, +5 % (R76 ±5 %)
C_NOM = 2 * 0.47e-6                              # C3101 ‖ C3102 (rew. K arkusza 3.1)
C_MIN = C_NOM * 0.95                             # −5 % — najszybsze narastanie przy ładowaniu
R_POM = 5 * 1.00e6                               # łańcuch pomiarowy kondensatora (arkusz 3.3) — dodatkowo, nie liczony do wymagania
V0 = LIM_MAX
t60 = R_DIS * 1.01 * C_MAX * math.log(V0 / 60)
print(f'\n2. Rozładowanie: R_dis = 3 × 390 kΩ = {R_DIS/1e6:.2f} MΩ, C ≤ {C_MAX*1e6:.1f} µF: '
      f'{V0:.0f} V → 60 V w {t60:.2f} s (wymagane ≤ 5 s): {"OK" if t60 <= 5 else "ZA DŁUGO"}')
r_par = 1 / (1 / R_DIS + 1 / R_POM)
spadek = 1 - math.exp(-20e-3 / (r_par * C_NOM))
print(f'   Spadek napięcia między ostatnim impulsem ładującym a iskrą przy kopnięciu (20 ms, 0,94 µF, oba łańcuchy): '
      f'{spadek*100:.1f} % (≈ {spadek*250:.0f} V przy 250 V)')
print(f'   Moc łańcucha przy {V0:.0f} V: {V0**2/R_DIS*1e3:.0f} mW ({V0**2/R_DIS/3*1e3:.0f} mW na rezystor, {V0/3:.0f} V na rezystor)')

# ---------------- 3. straty w funkcji prądu zwarcia uzwojenia (8.12.2026 — model ostrożny) ----------------
# Ogranicznik przewodzi w każdym dodatnim półokresie (uzwojenie bez obciążenia daje kV — ECU-IGN-034); półokres ujemny
# zachowawczo całym prądem przez S3M albo całym przez diodę ciała; w STOP i przy odcięciu ogranicznikiem obrotów (ECU-IGN-041)
# kanał Q3103 przewodzi oba półokresy (w ujemnym dzieli prąd z S3M). Dawny model (do 8.12.2026): jeden półokres w STOP
# (0,45 W przy 2,5 A) i ogranicznik w 3 z 4 półokresów — zaniżał straty.
I_GRANICA = 3.5                                  # A — granica uniwersalna (decyzja Pawła 8.12.2026, ECU-IGN-042)
I_BETA = 2.3                                     # A — Beta: 0,8–2,3 V/µs zmierzone na fabrycznym kondensatorze, przeliczone na 1 µF (Z45/Z46)
R_ON_HOT = 0.145 * 2.24                          # RDS(on) maks. przy 150 °C
VTO, RD_THY = 0.88, 0.014
f_max = 10000 / 60
p_chg = C_MAX * LIM_MAX * f_max * 1.4            # dioda ładująca BYG23M: ładunek na obrót × VF
p_snub = 4.7e-9 * LIM_MAX ** 2 * f_max           # obwód RC: ładowanie i rozładowanie raz na obrót
p_dis = LIM_MAX ** 2 / R_DIS
P_RESZTA = p_chg + p_snub + p_dis


T_MILLER = 12e-9 / ((12 - 5) / 3.3e3)            # s — Q3103 załącza się przy naładowanym kondensatorze: Qgd 12 nC, bramka przez 3,3 kΩ z 12 V


def przelaczanie(i_pk, u=261.):
    """Q3103 ładuje kondensator (30.12.2026): na obrót 1 załączenie przy pełnym napięciu i ≤ 2 wyłączenia z prądem (≤ 1 µs)."""
    return .5 * u * i_pk * (T_MILLER + 2 * 1e-6) * f_max


def straty(i_pk, r_on=R_ON_HOT, n=400):
    """Średnie straty [W]: tyrystor ogranicznika, S3M (cały ujemny), dioda ciała (cały ujemny), Q3103 w STOP."""
    thy = s3m = ciala = mos = 0.0
    for k in range(n):
        i = i_pk * math.sin(math.pi * (k + 0.5) / n)
        thy += (VTO * i + RD_THY * i * i) / n / 2
        s3m += (0.75 + 0.133 * i) * i / n / 2    # VF ≈ 0,75 V + 0,133 Ω · i (1,15 V przy 3 A)
        ciala += 0.9 * i / n / 2
        im = i if i * r_on <= 0.75 else (i + 0.75 / 0.133) / (1 / r_on + 1 / 0.133) / r_on
        mos += (r_on * i * i + r_on * im * im) / n / 2
    return thy, s3m, ciala, mos


print('\n3. Straty bloku (10 000 obr/min, model ostrożny):')
for i_pk, opis in ((I_BETA, 'Beta przy 1 µF'), (I_GRANICA, 'granica uniwersalna')):
    thy, s3m, ciala, mos = straty(i_pk)
    print(f'   I_zw {i_pk:.1f} A ({opis}): ogranicznik {thy:.2f} W, półokres ujemny ≤ {max(s3m, ciala):.2f} W, '
          f'reszta {P_RESZTA:.2f} W → praca {thy + max(s3m, ciala) + P_RESZTA:.2f} W; Q3103 w STOP {mos:.2f} W')

for i_pk, opis in ((I_BETA, 'Beta — dawny szacunek'), (I_GRANICA, 'granica uniwersalna')):
    print(f'   Q3103 w pracy (ładuje kondensator, liczone jakby zwierał cały czas): przewodzenie {straty(i_pk)[3]:.2f} W + przełączanie {przelaczanie(i_pk):.2f} W '
          f'przy {i_pk} A ({opis}); Beta w modelu zaplon.py najwyżej 1,7 A')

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
print(f'\n6. Zapas firmware (ECU-IGN-041): Q3102 rozwarty, procesor zwiera uzwojenie przy 380 V; I_zw ≤ {I_GRANICA} A, C ≥ {C_MIN*1e6:.3f} µF (0,94 µF − 5 %)')
U_PROJ = 600.0                                   # napięcie projektowe ECU-IGN-027 (decyzja Pawła 21.12.2026)
V_FW, BLAD = 380.0, 0.038                        # próg i błąd pomiaru (dzielnik, odniesienie, próbkowanie) — pomiary_wn.py
NARAST = I_GRANICA / C_MIN / 1e6                 # V/µs — narastanie ładowania przy I_zw 3,5 A i najmniejszej C
T_FILTR, T_SKAN, T_PRZERW = 4.7e-6, 5e-6, 2e-6   # filtr RC dzielnika (arkusz 3.3), okres próbkowania ADC1, obsługa przerwania
for v in (12.0, 7.0):
    t = T_FILTR + T_SKAN + T_PRZERW + T_ON[v]
    szczyt = V_FW * (1 + BLAD) + NARAST * t * 1e6
    print(f'   VBAT {v:4.0f} V: opóźnienie {t*1e6:4.1f} µs → szczyt ≤ {szczyt:.0f} V (kondensator 630 V, MOSFET 650 V, VDRM 1200 V; '
          f'napięcie projektowe ECU-IGN-027 {U_PROJ:.0f} V → {"OK" if szczyt <= U_PROJ else "PRZEKROCZONE"})')
    assert szczyt <= U_PROJ, 'pojedyncza usterka ogranicznika przekracza napięcie projektowe ECU-IGN-027'
print('   Dawna wartość „≤ 410 V” w ECU-IGN-041 pomijała czas załączenia MOSFET-u (przy R3112 10 kΩ i C3110 10 nF szczyt byłby ~600 V)')

# ---------------- 5. obwód rozładowania tyrystora (Z22, Z55, O-080) — poprawione 30.12.2026 ----------------
# Impuls 20 µs na cewce to ĆWIARTKA okresu drgań LC, nie połowa (15 iskier z 2.12.2026): fabryczne CDI ma diodę przy cewce, która obcina dalszy ciąg.
# U nas tej diody nie ma — po przejściu napięcia przez zero prąd cewki wraca przez D3102 i D3101.
LC_BETA = 1.52e-10                               # s² — dopasowanie do impulsów na cewce (2.12.2026, 7000 obr/min), błąd 0,3 V; stan z palącym się łukiem
U_REG = 261.0                                    # V — najwyższe napięcie iskry przy ładowaniu do 250 V z błędem pomiaru (pomiary_wn.py)
print('\n5. Obwód rozładowania (Z22): impuls na cewce = ćwiartka okresu')
for c in (2.1e-6, 2.5e-6, 2.8e-6):               # pojemność fabrycznego CDI policzona 30.12.2026
    L = LC_BETA / c
    print(f'   Kondensator fabryczny {c*1e6:.2f} µF → L ≈ {L*1e6:5.0f} µH; u nas przy {U_REG:.0f} V szczyt prądu ≤ {U_REG/math.sqrt(L/C_NOM):3.0f} A, '
          f'di/dt ≤ {U_REG/L/1e6:4.1f} A/µs, przy progu ogranicznika {LIM_MAX/L/1e6:4.1f} A/µs (limit 200 A/µs)')
L_UNI = 600 / 200e6
DUDT_C = 1500e6 * 630 / 600 / 2                  # R76PN34705050J przy 600 V, zapas 2× (każdy z dwóch niesie połowę prądu)
print(f'   Tyrystor i kondensator (Z55): L ≥ {L_UNI*1e6:.0f} µH — 200 A/µs także przy 600 V (podwójna usterka); '
      f'dU/dt = {600/math.sqrt(L_UNI*C_NOM)/1e6:.0f} V/µs ≤ {DUDT_C/1e6:.0f} V/µs (połowa dopuszczalnego); '
      f'szczyt prądu {600/math.sqrt(L_UNI/C_NOM):.0f} A — {600/math.sqrt(L_UNI/C_NOM)/2:.0f} A na kondensator ≤ 705 A')
assert 600 / math.sqrt(L_UNI * C_NOM) <= DUDT_C


def powrot(L, R, u=U_REG, c=C_NOM):
    """Rozładowanie C przez cewkę L, R: szczyt prądu tyrystora i prądu powrotnego przez D3102 + D3101 (spadki 0,88 i 2 × 1,7 V)."""
    i, v, dt, i1, i2 = 0.0, u, 2e-8, 0.0, 0.0
    for _ in range(20000):
        if i >= 0 and i2 == 0.0:
            i += (v - R * i - 0.88) / L * dt
            i1 = max(i1, i)
            if i < 0:
                i2 = 1e-9
        else:
            if v > -3.4 and i >= 0:
                break
            i += (v - R * i + 3.4) / L * dt
            i2 = max(i2, -i)
            if i > 0:
                break
        v -= i / c * dt
    return i1, i2, v


print(f'   Prąd powrotny przez D3101 (BYG23M, jednorazowo ≤ 30 A) przy {U_REG:.0f} V, bez obciążenia cewki iskrą:')
for L, R, opis in ((61e-6, 0.4, 'Beta, L z pomiaru, R 0,4 Ω'), (61e-6, 1.3, 'Beta, R 1,3 Ω ze zmierzonego tłumienia'), (90e-6, 0.4, 'większa cewka'), (40e-6, 0.4, 'mała cewka')):
    i1, i2, vk = powrot(L, R)
    print(f'      L {L*1e6:4.0f} µH, R {R:.1f} Ω ({opis}): tyrystor {i1:4.1f} A, powrót {i2:4.1f} A {"OK" if i2 <= 30 else "ZA DUŻO"}, na kondensatorze zostaje {vk:+4.0f} V')
assert powrot(60e-6, 0.4)[1] <= 30                 # granica Z55
print(f'   Kondensator 1,64 µF i cewka Bety: powrót {powrot(61e-6, 1.3, c=1.64e-6)[1]:.0f}–{powrot(61e-6, 0.4, c=1.64e-6)[1]:.0f} A — potrzebna dioda przy cewce (O-081)')
print(f'   Energia iskry: {C_NOM*1e6:.2f} µF przy 250 V → {0.5*C_NOM*250**2*1e3:.0f} mJ (239–261 V: {0.5*C_NOM*239**2*1e3:.0f}–{0.5*C_NOM*261**2*1e3:.0f} mJ); fabryczne CDI 246–251 V')

# ---------------- 7. obwiednia cieplna (8.12.2026) ----------------
# Otoczenie 50 °C (SYS-ENV-003), reszta ECU: PMIC 1,5 W (najgorzej, scripts/bilans_szyn.py, 23.12.2026; wcześniej 0,5 W szacunku) + PROFET 0,36 W
# (produkt.md 9.2), granica złącza 130 °C (20 K poniżej 150 °C z kart).
# Obudowa z tworzywa + płyta aluminiowa pod ECU, połączona z PCB przez izolacyjne podkładki (decyzja Pawła 8.12.2026):
# złącze → płyta: Rth(j-c) z karty + przelotki pod padem + podkładka; płyta → otoczenie — Z54 (do sprawdzenia na prototypie).
P_PMIC, P_PROFET = 1.50, 0.36
T_PTC = 85.0     # °C — Bourns MF-SM: zakres pracy F1101, F5401 do +85 °C (wnętrze przyjęte jak płyta)
T_OT, P_ECU, TJ_DOP = 50.0, P_PMIC + P_PROFET, 130.0
WARIANTY = {  # opis: (tyrystor, S3M, MOSFET → płyta lub otoczenie wnętrza [K/W], płyta/obudowa → otoczenie [K/W])
    'tworzywo bez płyty (karty: 45 / 47 / 45 K/W, obudowa 20 K/W)': (45, 47, 45, 20),
    'płyta Al — ostrożnie (20 / 35 / 20 K/W, płyta 7 K/W)': (20, 35, 20, 7),     # do 23.12.2026: 8 K/W — wnętrze 86 °C, ponad zakres PTC
    'płyta Al — typowo (15 / 30 / 15 K/W, płyta 5 K/W)': (15, 30, 15, 5),
}


def tj_maks(i_pk, rt, rs, rm, rp):
    """Najgorsze z trzech: ogranicznik w każdym obrocie (Q3103 nie zwiera — usterka), Q3103 w STOP, Q3103 ładuje kondensator (praca od 30.12.2026)."""
    thy, s3m, ciala, mos = straty(i_pk)
    p_q = mos + przelaczanie(i_pk)
    t_lad = T_OT + rp * (p_q + P_RESZTA + P_ECU)
    t_praca = T_OT + rp * (thy + max(s3m, ciala) + P_RESZTA + P_ECU)
    t_stop = T_OT + rp * (mos + p_dis + P_ECU)
    return max(t_praca + rt * thy, t_praca + rs * s3m, t_praca + rm * ciala, t_stop + rm * mos, t_lad + rm * p_q)


print(f'\n7. Obwiednia cieplna — największy prąd uzwojenia przy złączu ≤ {TJ_DOP:.0f} °C, otoczenie {T_OT:.0f} °C:')
for opis, (rt, rs, rm, rp) in WARIANTY.items():
    lo, hi = 0.5, 30.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if tj_maks(m, rt, rs, rm, rp) <= TJ_DOP else (lo, m)
    print(f'   {opis:62s}: {lo:4.2f} A; przy {I_GRANICA} A złącze {tj_maks(I_GRANICA, rt, rs, rm, rp):5.1f} °C, '
          f'przy {I_BETA} A {tj_maks(I_BETA, rt, rs, rm, rp):5.1f} °C')
for opis, (rt, rs, rm, rp) in WARIANTY.items():
    if 'płyta Al' not in opis:
        continue
    thy, s3m, ciala, _m = straty(I_GRANICA)
    t_pl = T_OT + rp * (thy + max(s3m, ciala) + P_RESZTA + P_ECU)
    # TPS65381A-Q1: RθJA 26,3 K/W (karta, płytka JEDEC) wobec powietrza w obudowie ~ temperatura płyty; z podkładką do płyty przyjęte ≤ 15 K/W
    print(f'   PMIC {P_PMIC:.1f} W, {opis.split(" (")[0]}: płyta {t_pl:.0f} °C → złącze {t_pl + 15*P_PMIC:.0f} °C z podkładką do płyty, '
          f'{t_pl + 26.3*P_PMIC:.0f} °C bez podkładki (≤ {TJ_DOP:.0f} °C; karta 150 °C)')
    assert t_pl + 26.3 * P_PMIC <= TJ_DOP, 'PMIC za gorący'
    assert t_pl <= T_PTC, 'wnętrze ponad zakres pracy PTC'
assert all(tj_maks(I_GRANICA, *w) <= TJ_DOP for o, w in WARIANTY.items() if 'płyta Al' in o), 'granica prądu uzwojenia nie mieści się cieplnie'
print(f'   Granica {I_GRANICA} A mieści się z płytą Al w obu wariantach; bez płyty — nie (ani Beta w tworzywie).')

