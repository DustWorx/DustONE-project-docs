#!/usr/bin/env python3
"""Wejście VR arkusza 4.1 — MAX9926 (oba kanały, przeciwna polaryzacja) — wzmocnienie, czułość, prąd wstrzykiwany do VDD5.

Źródło danych układu: MAX9924–MAX9927 karta 19-4283 Rev 5 (Analog Devices):
  RIN 65/100/135 kΩ (s. 3), wzmocnienie wewnętrzne 1 V/V, próg minimalny 4/15/30 mV (s. 3),
  próg adaptacyjny = 1/3 szczytu poprzedniego cyklu, powrót do progu minimalnego po 45/85/140 ms bez przekroczenia (s. 3, 13),
  zalecany rezystor szeregowy 10 kΩ na każde wejście (s. 14),
  wejścia −0,3 V…VCC+0,3 V, prąd wejść ±40 mA (s. 2), VCC 4,5–5,5 V.
Karta nie podaje topologii wewnętrznej — liczone dla dwóch interpretacji RIN:
  (1) każdy z czterech rezystorów wzmacniacza różnicowego = RIN, (2) różnicowa rezystancja wejściowa = RIN (R = RIN/2).
Topologia: przewód VR_A i VR_B → 2 × 10 kΩ szeregowo → węzeł wspólny dla obu kanałów;
  kanał 1: IN1+ = VR_A, IN1− = VR_B (płat krawędzi natarcia); kanał 2: IN2+ = VR_B, IN2− = VR_A (płat krawędzi spływu).
Od rew. E (decyzja Pawła 29.12.2026): między węzłami przy układzie rezystor R4109 1 kΩ zamiast kondensatora 100 pF — dzielnik ok. 1:41.
Powód: przy 100 pF układ nasycał się już przy ok. 3–6 V z czujnika (Beta daje do 39 V), próg 1/3 szczytu malał względem sygnału,
a kondensator przesuwał zbocza zależnie od amplitudy.
Od rew. F (decyzja Pawła 31.12.2026): oba kanały z odniesieniem z zewnątrz (dzielnik R4114 4,7 kΩ / R4115 180 Ω / R4116 4,7 kΩ z VDD5, C4107 + C4108);
kanał 1 (początek wypustu) — tryb A1, próg dopasowujący się; kanał 2 (koniec wypustu) — tryb B, stały próg z EXT2, ok. 3,9 V na przewodzie.
Powód: przy rozruszniku koło drga i czujnik daje do 2,2 V; próg dopasowujący się wraca do minimum po 45–140 ms, a obrót trwa ok. 110 ms.
"""
import numpy as np

R_EXT = 2 * 10e3          # na przewód
R_SENS = 88.0             # pick-up Bety (pomiar 30.11.2026: 87,9 Ω; 90,5 Ω przy 2 °C)
R_DM = 1000.0             # R4109 między węzłami przy pinach (rew. E; do rew. D kondensator 100 pF)
VCC, VD_CLAMP = 5.0, 0.3  # szyna VDD5 nominalna, przewodzenie diod ESD (granica karty)

def wzmocnienia(R):
    """MNA: niewiadome vA, vB (węzły przy pinach), x1, o1, x2, o2; czujnik pływający Vd=1 V z rezystancją R_SENS."""
    # źródło pływające: prąd i płynie z VR_A do VR_B przez czujnik; vSA - vSB = 1 - i*R_SENS; węzły czujnika SA, SB
    # niewiadome: SA, SB, A, B, x1, o1, x2, o2, i
    n = 9; M = np.zeros((n, n)); b = np.zeros(n)
    SA, SB, A, B, X1, O1, X2, O2, I = range(9)
    g = 1 / R_EXT; gr = 1 / R
    # KCL SA: prąd wychodzący ze źródła i = (SA-A)/R_EXT
    M[0, SA] += g; M[0, A] -= g; M[0, I] -= 1
    # KCL SB: prąd wpływający i = (B-SB)/R_EXT -> (SB-B)/R_EXT + i = 0
    M[1, SB] += g; M[1, B] -= g; M[1, I] += 1
    # KCL A: z SA przez R_EXT, do IN1+ (R do x1), do IN2- (R do x2, bo y2=x2)
    gd = 1 / R_DM
    M[2, A] += g + 2 * gr + gd; M[2, B] -= gd; M[2, SA] -= g; M[2, X1] -= gr; M[2, X2] -= gr
    # KCL B: do IN1- (y1=x1), do IN2+ (x2)
    M[3, B] += g + 2 * gr + gd; M[3, A] -= gd; M[3, SB] -= g; M[3, X1] -= gr; M[3, X2] -= gr
    # wzmacniacz 1: x1 = (A + BIAS)/2 przez dzielnik R/R (BIAS = 0 w analizie małosygnałowej)
    M[4, X1] = 2; M[4, A] = -1
    # KCL na wejściu odwracającym 1 (y1=x1): (B-x1)/R = (x1-o1)/R
    M[5, B] = 1; M[5, X1] = -2; M[5, O1] = 1
    # wzmacniacz 2: x2 = (B + 0)/2 ; KCL y2: (A-x2) = (x2-o2)
    M[6, X2] = 2; M[6, B] = -1
    M[7, A] = 1; M[7, X2] = -2; M[7, O2] = 1
    # źródło: SA - SB + i*R_SENS = 1
    M[8, SA] = 1; M[8, SB] = -1; M[8, I] = R_SENS; b[8] = 1
    v = np.linalg.solve(M, b)
    return v[O1], v[O2], (v[A] - v[B])

print(f'R_EXT na przewód {R_EXT/1e3:.0f} kΩ, R_DM {R_DM/1e3:.1f} kΩ')
gmin, gmax, vabmax = 1.0, 0.0, 0.0
for interp, skala in [('(1) R = RIN', 1.0), ('(2) R = RIN/2', 0.5)]:
    for rin in (65e3, 100e3, 135e3):
        g1, g2, vab = wzmocnienia(rin * skala)
        gmin = min(gmin, abs(g1), abs(g2)); gmax = max(gmax, abs(g1), abs(g2)); vabmax = max(vabmax, abs(vab))
        print(f'{interp:14s} RIN {rin/1e3:5.0f} kΩ: wzmocnienie kanał 1 {g1:+.4f}, kanał 2 {g2:+.4f} (napięcie między pinami {vab:.4f} Vd)')
VTH_MIN = (0.004, 0.015, 0.030)   # próg minimalny min., typ., maks. (karta s. 3)
progi = [v / g for v, g in zip(VTH_MIN, (gmax, (gmin + gmax) / 2, gmin))]
print(f'Najmniejsze wzmocnienie {gmin:.4f} -> próg minimalny na przewodzie czujnika: {progi[0]:.2f} / {progi[1]:.2f} / {progi[2]:.2f} V (4 / 15 / 30 mV)')
SEN001, PIN_MIN = 1.3, 1.57        # ECU-SEN-001: amplituda, od której wejście musi działać; najmniejszy płat dodatni ze wszystkich nagrań Bety (6a, najwolniejsze przejście) [V]
print(f'ECU-SEN-001: dolna granica {SEN001} V; najsłabszy zmierzony płat Bety {PIN_MIN} V (najwolniejsze przejście wału; pierwsze przejście przy kopnięciu 1,9 V) -> zapas {PIN_MIN/progi[2]:.2f}x')
if progi[2] > SEN001: raise SystemExit('BŁĄD: próg minimalny powyżej granicy ECU-SEN-001')
ZAKRES = 2.5                       # zakres liniowy wzmacniacza różnicowego wokół odniesienia 2,45 V (do szyn 0–5 V)
print(f'Nasycenie wzmacniacza: ok. {ZAKRES/gmax:.0f} V z czujnika (Beta: 39 V przy 9470 obr/min); przy 100 pF było ok. 3–6 V')

# Napięcie na pinach przy dużym sygnale: czujnik pływa, środek trzyma odniesienie VR_BIAS z dzielnika (rew. F; do rew. E wewnętrzne 2,46 V)
VBIAS = VCC * 4.7 / 9.58
for vd in (15, 39, 100, 200):
    i = vd / (2 * R_EXT + R_DM + R_SENS); d = vabmax * vd / 2
    wstrzyk = max(0.0, VBIAS + d - (VCC + VD_CLAMP), d - VBIAS - VD_CLAMP)
    print(f'Vd {vd:4d} V: piny {VBIAS-d:5.2f}…{VBIAS+d:4.2f} V (granica −0,3…{VCC+VD_CLAMP:.1f} V), diody ESD {"nie przewodzą" if wstrzyk == 0 else "PRZEWODZĄ"}, '
          f'rezystory 10 kΩ po {i*i*R_EXT/2*1e3:.0f} mW, R4109 {i*i*R_DM*1e3:.0f} mW')
    if wstrzyk: raise SystemExit('BŁĄD: prąd do VDD5')
print('Wniosek: od rew. E sygnał czujnika do 200 V nie wpycha prądu do VDD5; R4105 (stałe obciążenie 5 mA) zostaje na płytce, choć nie jest już potrzebny')

# Przerwa R4109: wejście wraca do stanu bez dzielnika — sygnał jest, ale układ się nasyca (jak w rew. D bez kondensatora)
i = (200 - (VCC + 2 * VD_CLAMP)) / (2 * R_EXT + R_SENS)
print(f'Przerwa R4109 przy 200 V: prąd do VDD5 {i*1e3:.1f} mA — mniej niż R4105 pobiera ({VCC/1.0:.1f} mA); zwarcie R4109: brak sygnału, silnik nie pracuje')

# Uśpienie: czujnik daje impulsy przy kopnięciu, ECU śpi (VDD5 = 0); prąd wsteczny dopiero, gdy na R4109 > 2 diody (1,2 V)
for vd in (15, 39):
    print(f'Uśpienie, kopnięcie Vd {vd} V: na R4109 {vd*R_DM/(2*R_EXT+R_DM+R_SENS):.2f} V < 1,2 V -> bez zasilania wstecznego VDD5')

# ---- Ścieżka Halla [opcja] (ECU-SEN-002): wejście 22 kΩ / 10 kΩ na bazę BC847B-Q, kolektor na CRANK_SIG (2,2 kΩ do 3,3 V)
# Od 20.12.2026 (decyzja Pawła) na pinie VR+ (VR_A): w wariancie Hall R4101 nieobsadzony, linię obciąża tylko C4101 4,7 nF i dzielnik —
# progi poniżej bez zmian; w wariancie VR ścieżka Halla nieobsadzona (R4110, D4110, R4111).
# Nexperia BC847x-Q: VBE 580–700 mV przy IC = 2 mA, 25 °C; VBE maleje ok. 2 mV/K; hFE (grupa B) 200–450 przy 2 mA.
R1, R2, R_PU_MCU, VDD = 22e3, 10e3, 2.2e3, 3.3
IC_ON = (VDD - 1.0) / R_PU_MCU            # prąd kolektora, przy którym CRANK_SIG < 1,0 V (VIL procesora z zapasem)
dVbe_dekada = 0.060                        # ok. 60 mV na dekadę prądu przy 25 °C
import math
for t, opis in [(-40, 'zimno'), (25, ''), (125, 'gorąco')]:
    vmin = 0.580 - dVbe_dekada * math.log10(2e-3 / IC_ON) + (-0.002) * (t - 25)
    vmax = 0.700 - dVbe_dekada * math.log10(2e-3 / IC_ON) + (-0.002) * (t - 25)
    hfe_min = 200 * (0.5 if t < 0 else 1.0)  # przy −40 °C przyjęte 50 % (karta podaje 25 °C)
    ib = IC_ON / hfe_min
    th_min = vmin * (1 + R1 / R2) + ib * R1
    th_max = vmax * (1 + R1 / R2) + ib * R1
    print(f'Hall {t:4d} °C: próg przełączenia {th_min:4.2f}–{th_max:4.2f} V (wymaganie: niski ≤ 1,0 V, wysoki ≥ 3,5 V) {opis}')
for v in (35, -35):
    i = (abs(v) - 0.8) / R1
    print(f'Hall linia {v:+d} V: prąd {i*1e3:.2f} mA, moc w 22 kΩ {v*v/R1*1e3:.0f} mW')

# ---- Powrót progu adaptacyjnego do minimum (karta s. 3, 13; rys. s. 8 dla MAX9924 podaje 65 ms — niespójność karty)
# Gdy przez T_WD nic nie przekroczy progu, próg wraca do minimum 4/15/30 mV. Przy N płatach dodatnich na obrót
# na kanał okres między płatami = 60 / (N × obr/min).
T_WD = (0.045, 0.085, 0.140)   # min., typ., maks. [s]
print('\nPowrót progu do minimum, kanał 1 (watchdog 45/85/140 ms):')
for n, opis in ((1, 'Beta — jeden płat na obrót na kanał'),):
    rpm_zawsze = 60 / (n * T_WD[0])   # powyżej: okres < 45 ms, próg zawsze adaptacyjny
    rpm_nigdy = 60 / (n * T_WD[2])    # poniżej: okres > 140 ms, próg zawsze wraca do minimum
    print(f'  {opis}: próg adaptacyjny pewny powyżej {rpm_zawsze:.0f} obr/min, '
          f'zawsze minimalny poniżej {rpm_nigdy:.0f} obr/min (pomiędzy — zależnie od egzemplarza)')
print(f'  Przy progu minimalnym zakłócenie różnicowe na przewodzie ≥ {progi[0]:.2f}–{progi[2]:.2f} V '
      f'(egzemplarz, interpretacja RIN) przełącza komparator kanału 1 — fałszywy początek wypustu odrzuca synchronizacja z uzwojeniem (zaplon.py E)')

# ---- Kanał 2: stały próg końca wypustu (rew. F, tryb B: ZERO_EN = VCC, INT_THRS2 = GND, próg = EXT2 − BIAS2)
# Karta s. 3: EXT 1,5 V…VCC − 1,1 V, prąd EXT ≤ 10 µA, BIAS ≤ 1 µA; przejście przez zero −6,5…+10 mV (przyjęte jako przesunięcie progu).
R_G, R_S, R_D, TOL, DVDD = 4.7e3, 180., 4.7e3, .01, .02
print('\nKanał 2 — stały próg końca wypustu (R4114 4,7 kΩ / R4115 180 Ω / R4116 4,7 kΩ z VDD5):')
nom = VCC * R_S / (R_G + R_S + R_D)
skr = []
for v5 in (VCC * (1 - DVDD), VCC * (1 + DVDD)):
    for a in (-TOL, TOL):
        for b in (-TOL, TOL):
            i = v5 / ((R_G + R_D) * (1 - a) + R_S * (1 + b))
            for ie in (-10e-6, 10e-6):
                skr += [i * R_S * (1 + b) + ie * R_S + off for off in (-6.5e-3, 10e-3)]
ext = VBIAS + nom
d_nom, d_min, d_max = nom / ((gmin + gmax) / 2), min(skr) / gmax, max(skr) / gmin
U_DRG, U_100 = 2.2, 1.8          # V: najwyższe drgania przy rozruszniku; szczyt końca wypustu na każde 100 obr/min (pomiary 30.12.2026)
print(f'  VR_BIAS {VBIAS:.2f} V, VR_THR {ext:.2f} V (dozwolone 1,5…{VCC*(1-DVDD)-1.1:.1f} V), różnica {nom*1e3:.0f} mV ({min(skr)*1e3:.0f}…{max(skr)*1e3:.0f} mV)')
print(f'  Próg na przewodzie {d_nom:.1f} V, skrajnie {d_min:.1f}…{d_max:.1f} V; drgania ≤ {U_DRG} V → zapas ≥ {d_min/U_DRG:.2f}×')
print(f'  Najwolniejszy obrót z iskrą: {100*d_nom/U_100:.0f} obr/min, skrajnie {100*d_min/U_100:.0f}…{100*d_max/U_100:.0f} obr/min (rozrusznik kręci ok. 540, kopnięcie szybciej)')
print(f'  Pobór z VDD5 {VCC/(R_G+R_S+R_D)*1e3:.2f} mA; filtr VR_BIAS: 10,1 µF × {R_G*R_D/(R_G+R_D)/1e3:.2f} kΩ → {10.1e-6*R_G*R_D/(R_G+R_D)*1e3:.0f} ms')
if not (d_min >= 1.5 * U_DRG and d_max <= 4.7 and 1.5 < ext < VCC * (1 - DVDD) - 1.1):
    raise SystemExit('BŁĄD: stały próg końca wypustu poza granicami')
