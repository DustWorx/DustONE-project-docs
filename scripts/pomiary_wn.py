"""Arkusz 3.3 — dzielniki pomiarowe WN: napięcie kondensatora (CAP_V_SENSE, PC0) i uzwojenia wzbudzającego (EXC_V_SENSE, PC4).

Wymagania: ECU-IGN-028 (próbka przed iskrą), ECU-IGN-029 (> 60 V po 5 s), ECU-IGN-041 (zapas firmware 380 V, watchdog
analogowy), ECU-IGN-025 (koniec ładowania przy 250 V), ECU-IGN-019 (początek impulsu uzwojenia: powrót z < −8 V powyżej −4 V; kierunek ze znaku: < −4 V; okres próbkowania ≤ 5 µs), ECU-SAF-021 (zanik napięcia
uzwojenia w STOP), O-073 (bez dodatniego wstrzykiwania do pinów — dzielnik samoograniczający).
Od rew. F arkusza 3.3 (O-081, decyzja Pawła 30.12.2026) uzwojenie mierzone ze znakiem: R3318 do VDDA, zero w VDDA/3, 1 : 751 (pkt 1a, 2a).
Źródła: KOA HV73V (HV73V2B 1206: 800 V roboczo, 1200 V przeciążenie, ±100 ppm/K dla 100 k–1 M, ±0,5 % do 1 MΩ, AEC-Q200);
Panasonic ERA-3A (0,1 %, ±25 ppm/K, AEC-Q200); STM32G474 DS12288 (C_ADC ≈ 5 pF, 12 bitów); produkt.md 5.1 (VREF+ = VDDA
z VDD3/5 przez filtr LC, korekta VREFINT).
"""
import math

N_GORA, R_G1, TOL_G, TCR_G = 5, 1.00e6, 0.005, 100e-6     # 5 × 1,00 MΩ HV73V2B ±0,5 %
R_D1, N_DOL, TOL_D, TCR_D = 20.0e3, 2, 0.001, 25e-6        # 2 × 20,0 kΩ równolegle, ERA-3A 0,1 %
VCR = 0.2e-2 / 76                                          # współczynnik napięciowy grubowarstwowych: ≤ 0,2 % przy 76 V na rezystor (założenie, Z47)
C_F = 470e-12
VDDA = (3.234 - 0.003, 3.366)                              # VDD3/5 ±2 %, spadek na koraliku ≤ 3 mV
LSB = 3.3 / 4096
B_REF = 0.01                                               # VREFINT ±0,6 % (Z24) + przetwornik 0,3 % — zaokrąglone do 1 %
B_PROB = 0.007                                             # ładunek C_ADC przy próbkowaniu ≥ 92,5 cykla z przeplotem kanałów (pkt 3)
TUE_LSB = 4

R_T = N_GORA * R_G1
R_B = R_D1 / N_DOL
K = R_B / (R_T + R_B)
print(f'Dzielnik: {N_GORA} × {R_G1/1e6:.2f} MΩ / ({N_DOL} × {R_D1/1e3:.1f} kΩ) → 1 : {1/K:.0f}; impedancja węzła {R_T*R_B/(R_T+R_B)/1e3:.2f} kΩ')

# 1. samoograniczenie (O-073)
print('\n1. Napięcie na pinie (VDDA min. {:.3f} V) — bez dodatniego wstrzykiwania'.format(VDDA[0]))
def k_skrajne(dt, n_rb=N_DOL):
    rb = R_D1 * (1 + TOL_D) * (1 + TCR_D * dt) / n_rb
    rt = R_T * (1 - TOL_G) * (1 - TCR_G * dt)
    return rb / (rt + rb)
for v, opis in ((1500, 'granica fizyczna (powyżej VDRM tyrystorów)'), (750, 'lawina Q3103 — górna granica przy obecnym kluczu'),
                (442, 'szczyt w trybie zapasu firmware (blok_cdi.py)')):
    p = v * k_skrajne(100)
    p1 = v * k_skrajne(100, n_rb=1)
    assert p < VDDA[0]
    print(f'   {v:5d} V ({opis}): {p:.2f} V; po rozwarciu jednego z rezystorów dolnych {p1:.2f} V '
          f'— {"OK" if p < VDDA[0] else "PRZEKROCZONE"} / {"OK" if p1 < VDDA[0] else "przekroczone (pojedyncza usterka + > 750 V)"}')

# 1a. uzwojenie ze znakiem (A): 5 × 1,00 MΩ / (2 × 20 kΩ), R3318 = 20 kΩ do VDDA — R_G, R_D i R_P liczone niezależnie w skrajnościach
def pin_uzw(u, vdda, eg=0., ed=0., ep=0., n_rb=N_DOL):
    gg, gd, gp = 1 / (R_T * (1 + eg)), n_rb / (R_D1 * (1 + ed)), 1 / (R_D1 * (1 + ep))
    return (u * gg + vdda * gp) / (gg + gd + gp)
K_U = pin_uzw(1, 0)
E_G, E_D = TOL_G + TCR_G * 100, TOL_D + TCR_D * 100
u_min, u_max = -pin_uzw(0, 3.3) / K_U, (3.3 - pin_uzw(0, 3.3)) / K_U
print(f'\n1a. Uzwojenie ze znakiem (A): 1 : {1/K_U:.0f}, zero przy {pin_uzw(0, 3.3):.2f} V (VDDA/3), zakres {u_min:.0f}…+{u_max:.0f} V, {LSB/K_U:.2f} V na kod')
for u, opis in ((1500, 'granica fizyczna'), (-517, 'najniższe napięcie przewodu z tłumikiem (drgania_uzwojenia.py)'), (-600, 'napięcie projektowe ECU-IGN-027')):
    x = [pin_uzw(u, vd, a * E_G, b * E_D, c * E_D) for vd in VDDA for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    print(f'   {u:5d} V ({opis}): pin {min(x):.2f}…{max(x):.2f} V')
    assert max(x) < VDDA[0] + .15 and min(x) > 0
x = max(pin_uzw(1500, VDDA[0], a * E_G, b * E_D, c * E_D) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1))
x1 = max(pin_uzw(750, VDDA[0], a * E_G, b * E_D, c * E_D, 1) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1))
print(f'   Przy VDDA {VDDA[0]:.2f} V: 1500 V → {x:.2f} V; rozwarty R3316 albo R3317, 750 V → {x1:.2f} V — {"OK" if max(x, x1) < VDDA[0] else "PRZEKROCZONE"}')
assert max(x, x1) < VDDA[0]
print(f'   Usterki przy stojącym silniku: rozwarty R3318 → 0,00 V, rozwarty R3316 albo R3317 → {pin_uzw(0, 3.3, n_rb=1):.2f} V, zamiast {pin_uzw(0, 3.3):.2f} V')
print(f'   Procesor bez zasilania (kopnięcie w uśpieniu): prąd do pinu ≤ {517/R_T*1e6:.0f} µA przy −517 V (granica STM32G4 −5 mA), napięcie dodatnie ≤ {355*pin_uzw(1, 0, -E_G, E_D, E_D):.2f} V przy 355 V')

# 2. dokładność
print('\n2. Błąd odczytu (najgorszy przypadek, liniowo)')
b_dziel = TOL_G + TOL_D + (TCR_G + TCR_D) * 100 + VCR * 76
for v, nazwa in ((250, 'koniec ładowania, ECU-IGN-025'), (60, 'próg rozładowania ECU-IGN-029'),
                 (355, 'najwyższy próg ogranicznika'),
                 (380, 'próg zapasu firmware ECU-IGN-041')):
    kody = v * K / LSB
    dv = v * (b_dziel + B_REF + B_PROB) + TUE_LSB * LSB / K
    print(f'   {v:4d} V ({nazwa}): {kody:6.0f} kodów, ±{dv:4.1f} V → {v-dv:5.1f}…{v+dv:5.1f} V')
lo380 = 380 * (1 - b_dziel - B_REF - B_PROB) - TUE_LSB * LSB / K
print(f'   Zapas firmware zadziała najwcześniej przy {lo380:.0f} V > 355 V (ogranicznik): '
      f'{"OK" if lo380 > 355 else "ZA BLISKO"} — margines {lo380-355:.0f} V')
print(f'   Błąd dzielnika {b_dziel*100:.2f} % + odniesienie {B_REF*100:.0f} % + próbkowanie {B_PROB*100:.1f} % = {(b_dziel+B_REF+B_PROB)*100:.1f} % (do blok_cdi.py)')

# 2a. błąd uzwojenia: zero zdjęte przy stojącym silniku, potem dryf rezystorów (25 ppm/K każdy) o 60 K, 4 LSB i nieczułość na VDDA (ten sam pin odniesienia)
print('   Uzwojenie (1 : 751, zero odjęte przy stojącym silniku, potem nagrzanie o 60 K):')
E_Z = max(abs(pin_uzw(0, 3.3, 0, b * TCR_D * 60, c * TCR_D * 60) - pin_uzw(0, 3.3)) for b in (-1, 1) for c in (-1, 1)) / K_U
for v, nazwa in ((-4, 'początek impulsu i kierunek na końcu wypustu, ECU-IGN-019'), (-8, 'uzwojenie ujemne, C.1.3'), (-300, 'ujemny półokres')):
    dv = abs(v) * (E_G + E_D + B_REF + B_PROB) + TUE_LSB / 2 * LSB / K_U + E_Z
    print(f'   {v:4d} V ({nazwa}): ±{dv:.1f} V → {v-dv:.1f}…{v+dv:.1f} V')
    if abs(v) < 10:
        assert dv <= 3.2                                        # zaplon.py sprawdza zasadę z błędem ±3,2 V
print(f'   Dryf zera ≤ {E_Z:.1f} V; bez zdejmowania zera (rozrzut rezystorów 0,1 %) dodatkowo ≤ {max(abs(pin_uzw(0, 3.3, 0, b*TOL_D, c*TOL_D)-pin_uzw(0, 3.3)) for b in (-1,1) for c in (-1,1))/K_U:.1f} V')

# 3. dynamika
r_wez = R_T * R_B / (R_T + R_B)
tau = r_wez * C_F
print(f'\n3. Filtr: τ = {tau*1e6:.1f} µs (C {C_F*1e12:.0f} pF C0G)')
print(f'   Opóźnienie przy narastaniu 2,5 V/µs: {2.5*tau*1e6:.0f} V (ECU-IGN-041, wliczone w blok_cdi.py)')
for ts_cyk in (24.5, 92.5):
    ts = ts_cyk / 42.5e6
    blad = 5e-12 / (C_F + 5e-12) * math.exp(-ts / (r_wez * (C_F + 5e-12)))
    print(f'   Próbkowanie {ts_cyk} cykli ({ts*1e6:.2f} µs przy 42,5 MHz): błąd ładunku C_ADC ≤ {blad*100:.2f} %')
print('   Impulsy uzwojenia (PC4): okres próbkowania ≤ 5 µs (decyzja Pawła 29.12.2026) — 0,3° przy 10 000 obr/min')
print(f'   Filtr uzwojenia: τ = {1/(1/R_T + 3/R_D1)*C_F*1e6:.1f} µs')
print('   Zakłócenia pracującego silnika na uzwojeniu ≤ 5,8 V (pomiar 30.12.2026) — poniżej progu −8 V; zero (VDDA/3) firmware odejmuje przy stojącym wale')

# 4. moc i napięcie na rezystorach
for v in (355, 442, 1500):
    print(f'\n4. Przy {v} V: {v/N_GORA:.0f} V i {(v/N_GORA)**2/R_G1*1e3:.1f} mW na rezystor górny (HV73V2B: 800 V, 0,33 W)', end='')
print()
print(f'   Łańcuch kondensatora rozładowuje go dodatkowo (τ z 2,4 µF = {R_T*2.4e-6:.0f} s) — w blok_cdi.py jako R_POM')

# 5. Wariant B/C — faza alternatora na tym samym torze (O-074, decyzja Pawła 5.12.2026)
# W B/C pin uzwojenia wzbudzającego w złączu zapłonu jest wolny (brak AC-CDI); dostaje fazę alternatora.
# Kierunek obrotu: znak SEM fazy w chwili zbocza z czujnika wału (SEM = dΦ/dθ × ω — odwrócenie ω odwraca znak).
# Te same pola lutownicze; w B/C inne rezystory dolne. Górne 5 × 1,00 MΩ bez zmian (jeden typ WN w BOM).
# Źródło wartości: Panasonic ERA-3AEB154V — 150 kΩ, 0,1 %, ±25 ppm/K, 0603, 75 V, AEC-Q200 (RS 566-856, Future Electronics; seria ERA-3A 47,5 Ω–301 kΩ — Mouser).
# Założenia (Z49): SEM fazy ≤ 200 V szczytowo w każdym stanie (także z odłączonym regulatorem); ≥ 1 V przy rozruchu.
R_D1_BC = 150e3
R_B_BC = R_D1_BC / N_DOL
K_BC = R_B_BC / (R_T + R_B_BC)
def k_bc_max(dt=100, n_rb=N_DOL):
    rb = R_D1_BC * (1 + TOL_D) * (1 + TCR_D * dt) / n_rb
    rt = R_T * (1 - TOL_G) * (1 - TCR_G * dt)
    return rb / (rt + rb)
v_lim = VDDA[0] / k_bc_max()
v_lim1 = VDDA[0] / k_bc_max(n_rb=1)
print(f'\n5. Wariant B/C — faza alternatora: {N_GORA} × {R_G1/1e6:.2f} MΩ / ({N_DOL} × {R_D1_BC/1e3:.0f} kΩ) → 1 : {1/K_BC:.1f}')
print(f'   Samoograniczenie: pin < VDDA min. do {v_lim:.0f} V (założenie Z49: ≤ 200 V) — {"OK" if v_lim > 200 else "ZA MAŁO"}; '
      f'po rozwarciu jednego rezystora dolnego do {v_lim1:.0f} V')
for v in (1.0, 2.0, 15.0, 50.0):
    print(f'   SEM {v:5.1f} V: pin {v*K_BC*1e3:7.1f} mV = {v*K_BC/LSB:6.0f} kodów')
r_wez_bc = R_T * R_B_BC / (R_T + R_B_BC)
print(f'   Filtr: węzeł {r_wez_bc/1e3:.1f} kΩ × {C_F*1e12:.0f} pF → τ = {r_wez_bc*C_F*1e6:.0f} µs '
      f'(opóźnienie fazy {math.degrees(math.atan(2*math.pi*1e3*r_wez_bc*C_F)):.0f}° el. przy 1 kHz; przy rozruchu pomijalne)')
print(f'   Półokres ujemny: D3102, tłumik i R3318 w B/C NIEOBSADZONE; prąd przez diody ESD pinu ≤ {200/R_T*1e6:.0f} µA przy −200 V '
      f'(limit wstrzykiwania ujemnego STM32G4 −5 mA; wpływ na inne kanały ADC2 — do sprawdzenia przy etapie B/C, DS12288)')
print(f'   Moc w rezystorze dolnym przy 200 V: {(200*K_BC)**2/R_D1_BC*1e6:.0f} µW (ERA-3A 0,1 W)')
