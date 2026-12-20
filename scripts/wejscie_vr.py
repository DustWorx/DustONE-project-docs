#!/usr/bin/env python3
"""Wejście VR arkusza 4.1 — MAX9926 (oba kanały, przeciwna polaryzacja) — wzmocnienie, czułość, prąd wstrzykiwany do VDD5.

Źródło danych układu: MAX9924–MAX9927 karta 19-4283 Rev 5 (Analog Devices):
  RIN 65/100/135 kΩ (s. 3), wzmocnienie wewnętrzne 1 V/V, próg minimalny 4/15/30 mV (s. 3),
  próg adaptacyjny = 1/3 szczytu poprzedniego cyklu, powrót do progu minimalnego po 45/85/140 ms bez przekroczenia (s. 3, 13),
  zalecany rezystor szeregowy 10 kΩ na każde wejście i kondensator między wejściami (s. 14),
  wejścia −0,3 V…VCC+0,3 V, prąd wejść ±40 mA (s. 2), VCC 4,5–5,5 V.
Karta nie podaje topologii wewnętrznej — liczone dla dwóch interpretacji RIN:
  (1) każdy z czterech rezystorów wzmacniacza różnicowego = RIN, (2) różnicowa rezystancja wejściowa = RIN (R = RIN/2).
Topologia: przewód VR_A i VR_B → 2 × 10 kΩ szeregowo → węzeł wspólny dla obu kanałów;
  kanał 1: IN1+ = VR_A, IN1− = VR_B (płat krawędzi natarcia); kanał 2: IN2+ = VR_B, IN2− = VR_A (płat krawędzi spływu).
"""
import numpy as np

R_EXT = 2 * 10e3          # na przewód
R_SENS = 88.0             # pick-up Bety (pomiar 30.11.2026: 87,9 Ω; 90,5 Ω przy 2 °C)
C_DM = 100e-12            # kondensator różnicowy przy pinach
VTH_MAX = 0.030           # próg minimalny MAX9926, maks.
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
    M[2, A] += g + 2 * gr; M[2, SA] -= g; M[2, X1] -= gr; M[2, X2] -= gr
    # KCL B: do IN1- (y1=x1), do IN2+ (x2)
    M[3, B] += g + 2 * gr; M[3, SB] -= g; M[3, X1] -= gr; M[3, X2] -= gr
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

print(f'R_EXT na przewód {R_EXT/1e3:.0f} kΩ, C_DM {C_DM*1e12:.0f} pF')
gmin = 1.0
for interp, skala in [('(1) R = RIN', 1.0), ('(2) R = RIN/2', 0.5)]:
    for rin in (65e3, 100e3, 135e3):
        g1, g2, vab = wzmocnienia(rin * skala)
        gmin = min(gmin, abs(g1), abs(g2))
        print(f'{interp:14s} RIN {rin/1e3:5.0f} kΩ: wzmocnienie kanał 1 {g1:+.3f}, kanał 2 {g2:+.3f} (napięcie między pinami {vab:.3f} Vd)')
print(f'Najmniejsze wzmocnienie {gmin:.3f} -> najmniejsza wykrywana amplituda {VTH_MAX/gmin*1e3:.0f} mV (ECU-SEN-001: 0,1 V)')

# Prąd wstrzykiwany przez diody ESD do VDD5 przy dużym sygnale: pętla czujnik – R_EXT – dioda do VCC – VDD5 – masa – dioda – R_EXT
for vd in (15, 39, 100, 200):
    i = max(0.0, (vd - (VCC + 2 * VD_CLAMP)) / (2 * R_EXT + R_SENS))
    p = i * i * R_EXT / 2
    print(f'Vd {vd:4d} V: prąd do VDD5 ≤ {i*1e3:5.2f} mA, napięcie na rezystorze 10 kΩ ≤ {i*10e3:5.1f} V, moc ≤ {p*1e3:5.1f} mW (impulsowo)')
print('Wniosek: obciążenie minimalne VDD5 musi być większe niż prąd wstrzykiwany przy 200 V -> rezystor stałego obciążenia (arkusz 4.1)')

# Opóźnienie filtra różnicowego
tau = 2 * R_EXT * C_DM
for rpm in (1000, 5000, 10000):
    print(f'{rpm:6d} obr/min: τ = {tau*1e6:.1f} µs = {tau*rpm*6:.2f}° (stałe w czasie — kompensowane jak t_op, Z27)')
# Uśpienie: czujnik daje impulsy przy kopnięciu, ECU śpi (VDD5 = 0)
for vd in (15, 39):
    i = max(0.0, (vd - 2 * 0.6) / (2 * R_EXT))
    print(f'Uśpienie, kopnięcie Vd {vd} V: zasilanie wsteczne VDD5 ≤ {i*1e3:.2f} mA impulsowo')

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
VTH_MIN = (0.004, 0.015, 0.030)
print('\nPowrót progu do minimum (watchdog 45/85/140 ms):')
for n, opis in ((1, 'Beta — jeden płat na obrót na kanał'),):
    rpm_zawsze = 60 / (n * T_WD[0])   # powyżej: okres < 45 ms, próg zawsze adaptacyjny
    rpm_nigdy = 60 / (n * T_WD[2])    # poniżej: okres > 140 ms, próg zawsze wraca do minimum
    print(f'  {opis}: próg adaptacyjny pewny powyżej {rpm_zawsze:.0f} obr/min, '
          f'zawsze minimalny poniżej {rpm_nigdy:.0f} obr/min (pomiędzy — zależnie od egzemplarza)')
gmax = 0.771  # największe wzmocnienie (interpretacja 1, RIN 135 kΩ)
print(f'  Przy progu minimalnym zakłócenie różnicowe na przewodzie ≥ {VTH_MIN[0]/gmax*1e3:.0f}–{VTH_MAX/gmin*1e3:.0f} mV '
      f'(egzemplarz, interpretacja RIN) przełącza komparator — kopnięcie z iskrą do sprawdzenia na płytce testowej (Z48)')
