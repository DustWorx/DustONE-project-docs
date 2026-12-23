#!/usr/bin/env python3
"""O-077 — wyładowanie ESD ±8 kV na przewodach wejść z wiązki: czy ładunek trafia do masy, a nie do tranzystora lub pinu procesora.

Poprawka 23.12.2026: poprzednia wersja (22.12) przyjmowała stałą pojemność przy złączu i tylko dodatnie wyładowanie. Kondensator X7R
traci pojemność podczas ładowania (scripts/dc_bias.py), a ujemne wyładowanie przechodzi przez diodę podłoża przesuwnika wprost do pinu.
Decyzje Pawła 23.12.2026: koło i wałek — TVS PESD1IVN24-A przy złączu i 1 kΩ przed drenem; wejścia analogowe 4.2 — TVS zamiast 4,7 nF.

Wymaganie: SYS-ENV-012 — ±8 kV. Modele: 150 pF (IEC 61000-4-2) i 330 pF (ISO 10605, gorszy).
Źródła: Nexperia PESD1IVN24-A (VRWM 24 V, VBR ≥ 25,5 V, VCL ≤ 42 V przy 3,5 A 8/20 µs, 30 kV IEC 61000-4-2); onsemi BVSS138LT1G (VDS 50 V,
ID 200 mA); BAS16-Q (VR 100 V); ST DS12288 tab. 14–15 (TT_a ≤ 4,0 V, FT_a ≤ 5,5 V, wstrzykiwanie ujemne ≤ 5 mA ciągle; odporność pinu
HBM 2 kV = 100 pF × 2 kV = 0,2 µC, 1,33 A). Napięcie TVS przy 16 A (8 kV, 30 ns) — z nachylenia karty 8/20 µs (4,7 Ω), ostrożnie: karta nie
podaje krzywej dla krótkich impulsów.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dc_bias import zachowana, P90
U_ESD, MODELE = 8000.0, {'150 pF': 150e-12, '330 pF': 330e-12}
VDS, V_TVS = 50.0, 25.5 + 16 * (42 - 25.5) / 3.5
Q_HBM, I_HBM = 100e-12 * 2000, 2000 / 1500
bledy = []


def ocen(war, opis):
    print(f'   {"OK  " if war else "BŁĄD"} {opis}')
    if not war:
        bledy.append(opis)


def po_wyladowaniu(c_uf, obj, u0, cesd, znak, k=1.0, m=0.0):
    """Napięcie na kondensatorze X7R po wyładowaniu — całka C(U)·dU = Q (pojemność maleje w trakcie)."""
    q, u, du = cesd * U_ESD, u0, 0.01
    while q > 0 and abs(u) < 300:
        q -= (c_uf * 1e-6 * k * zachowana(u, c_uf, obj, m) + cesd) * du
        u += znak * du
    return u


print('1. START_SW: C5204 1 µF 50 V 1206 (−10 % tolerancja, −15 % temperatura, DC-bias z marginesem)')
for nazwa, c in MODELE.items():
    p = po_wyladowaniu(1.0, 3.2 * 1.6 * 1.1, 14.4, c, +1, 0.765, P90)
    n = po_wyladowaniu(1.0, 3.2 * 1.6 * 1.1, 7.0, c, -1, 0.765, P90)
    ocen(p <= VDS - 10 and n >= 0, f'{nazwa}: +8 kV → {p:.1f} V (VDS {VDS:.0f} V, zapas ≥ 10 V); −8 kV przy akumulatorze 7 V → {n:+.1f} V — '
         'dioda podłoża Q4301 / Q5201 nie przewodzi')

print('\n2. WHEEL_SW (D4311, R4313) i CAM_IN [4T, nieobsadzone] (D4321, R4323)')
for nazwa, c in MODELE.items():
    p, n = (po_wyladowaniu(0.1, 1.6 * 0.8 * 0.8, 5.0, c, z, 0.765, 0.0) for z in (1, -1))
    print(f'   dawniej 100 nF 50 V 0603, {nazwa}: +8 kV → {p:.0f} V na drenie (VDS 50 V), −8 kV → {n:.0f} V przez diodę podłoża wprost do pinu')
i_p, i_n, t = (V_TVS - VDS) / 1e3, (V_TVS - 1.4) / 1e3, 0.3e-6
ocen(i_p <= 0.2, f'+8 kV: linia ≤ {V_TVS:.0f} V (TVS), prąd drenu przez 1 kΩ ≤ {i_p*1e3:.0f} mA przez < 0,3 µs (ID 200 mA)')
ocen(i_n < I_HBM / 5 and i_n * t < Q_HBM / 5, f'−8 kV: prąd do pinu PE1 ≤ {i_n*1e3:.0f} mA, ładunek ≤ {i_n*t*1e9:.0f} nC — '
     f'odporność pinu HBM 2 kV: {I_HBM*1e3:.0f} mA, {Q_HBM*1e9:.0f} nC')
ocen(V_TVS - 5 <= 100, f'D4310 zaporowo ≤ {V_TVS-5:.0f} V (BAS16-Q 100 V)')
v_low = 0.25 + (3.6 - 0.25) * 1e3 / 11e3
ocen(v_low < 0.3 * 3.0, f'poziom niski WHEEL_SPD przy zwartym kontaktronie ≤ {v_low:.2f} V < VIL {0.3*3.0:.2f} V (1 kΩ / 10 kΩ, przesunięcie masy 0,25 V)')


def pin_adc(c_l, u_l, r_p, u_p, c_p, u0, r_d=10e3, r_s=47e3, dt=2e-7, t_k=5e-3):
    """Linia C_L z u_l rozładowuje się przez 47 kΩ na C_P przy pinie i przez rezystor linii r_p. Zwraca (maks. U pinu, prąd diody pinu)."""
    ul, up, mx, im = u_l, u0, u0, 0.0
    for _ in range(int(t_k / dt)):
        i = (ul - up) / r_s
        ul -= dt * (i + ((ul - u_p) / r_p if r_p else 0.0)) / c_l
        nowy = up + dt * (i - up / r_d) / c_p
        if nowy < -0.6:
            im, nowy = min(im, i), -0.6
        up = nowy; mx = max(mx, up)
    return mx, im


print('\n3. Wejścia analogowe 4.2 (D4201–D4206), wyładowanie w przewód z odpiętym czujnikiem')
#        linia     rezystor linii, do napięcia, C pinu (−10 %), U pinu przed, granica pinu
KANALY = [('CLT_IN', 2.2e3, 5.0, 0.9e-6, 0.87, 4.0), ('IAT_IN', 5.6e3, 5.0, 0.9e-6, 0.87, 5.5), ('GEAR_IN', 10e3, 0.0, 90e-9, 0.79, 4.0),
          ('TPS_W', None, 0.0, 90e-9, 0.0, 4.0), ('PRESS_W', None, 0.0, 90e-9, 0.0, 5.5), ('IBAT_W', None, 0.0, 90e-9, 0.0, 4.0)]
for linia, rp, up, cp, u0, gran in KANALY:
    v0 = U_ESD * 330e-12 / (4.7e-9 + 330e-12)
    dawniej = pin_adc(4.7e-9, v0 + up, rp, up, cp, u0)[0]
    # z TVS: linia trzymana na V_TVS w czasie wyładowania (≤ 0,3 µs), potem ładunek pojemności przewodu ≤ 0,3 nF od VBR
    q_imp = V_TVS / 47e3 * 0.3e-6 / cp
    p, _ = pin_adc(0.3e-9, 42.0, rp, up, cp, u0 + q_imp)
    _, im = pin_adc(0.3e-9, -42.0, rp, up, cp, u0)
    ocen(p <= gran and im >= -5e-3, f'{linia:8s}: pin ≤ {p:.2f} V (granica {gran} V), −8 kV: prąd diody pinu {abs(im)*1e3:.1f} mA (≤ 5 mA); dawniej z 4,7 nF: {dawniej:.1f} V')

print('\n4. KILL_SW: C4301 100 nF 50 V 0603, za nim D4301 (do VDD5) i R4302 1 kΩ + C4302')
for nazwa, c in MODELE.items():
    p, n = (po_wyladowaniu(0.1, 1.6 * 0.8 * 0.8, 2.5, c, z, 0.765, 0.0) for z in (1, -1))
    i5 = (5.2 - n - 0.8) / 470
    ocen(p - 5 < 100 and p < 125 and i5 < 0.18, f'{nazwa}: +8 kV → {p:.0f} V (D4301 100 V, próba kondensatora 125 V); −8 kV → {n:.0f} V: z VDD5 przez 470 Ω '
         f'≤ {i5*1e3:.0f} mA przez < 0,1 ms (szyna 119 mA + impuls < 300 mA)')
print('   Okna kill i PE7 widzą linię przez 1 kΩ / 100 nF i dzielniki ≥ 47 kΩ: prąd < 1 mA; skutek najwyżej chwilowe odcięcie zapłonu (kierunek bezpieczny)')
print('   VR (4.1): 2 × 10 kΩ na przewód — ≤ 26 mA przez < 0,1 ms do diod MAX9926 (karta: ≤ 40 mA); CAN, USB, lampa — własne TVS')
print('ESD wejść: OK' if not bledy else f'ESD wejść: {len(bledy)} błędów')
sys.exit(1 if bledy else 0)
