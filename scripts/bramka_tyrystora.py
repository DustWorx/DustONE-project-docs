#!/usr/bin/env python3
"""Impuls bramki tyrystora TN3050H-12GY (arkusz 3.2) — najgorszy przypadek prądu i obciążenia zasilania.

Tor: bramka AND (SN74AHCT1G08-Q1) → BC847B-Q → klucz PNP Diodes BC807-40Q z VDD5_IGN (VDD5 przez 100 Ω, zbiornik 22 µF X7R)
→ kondensator sprzęgający C_c → R_s → bramka (R_GK 150 Ω przy tyrystorze, arkusz 3.1).
Źródła: TN3050H karta ST Rev 3 (produkt.md 3.2): IGT ≤ 50 mA, VGT ≤ 1,3 V (25 °C), IGM 8 A, PG(AV) 1 W, VRGM 5 V;
wymaganie: impuls ≥ 2 × IGT maks. w −40 °C, narastanie ≤ 100 ns. Stosunek IGT(−40 °C)/IGT(25 °C) z rys. 10 karty — Z43 (≤ 2,5).
BC807-40Q-7-F (Diodes, AEC-Q101): VCEO −45 V, IC −500 mA, ICM −1 A, hFE 250–600 przy −100 mA; VCEsat ≤ 0,7 V przy 500 mA/50 mA.
"""
K_ZIMNO = 2.5            # Z43
IGT_MAX, VGT = 0.050, {'zimno': 1.5, 'gorąco': 0.8}   # VGT przy −40 °C przyjęte 1,5 V (karta: ≤ 1,3 V przy 25 °C)
VDD5 = {'zimno': 4.50, 'gorąco': 5.20}                 # 4,50 V — dolna granica pracy (O-044)
R_ISO, C_ZB_EF = 100.0, 10e-6                          # zbiornik 22 µF 16 V X7R 1210 (od 22.12.2026) — efektywnie ≥ 12,4 µF przy 5 V (−10 % tol., −26 % DC-bias z marginesem, −15 % temp.; scripts/dc_bias.py), przyjęte 10 µF
C_C, R_S, R_GK, R_E = 1.0e-6, 8.2, 150.0, 470.0
TOL_RS = 0.05                                          # R3249 ERJ-P08J8R2V ±5 % (ERJ-P08 w 1 % dopiero od 10 Ω; 21.12.2026)
VCE_SAT = {'zimno': 0.30, 'gorąco': 0.15}
F_MAX = 10000 / 60.0                                   # iskry na sekundę (1 na obrót)

wym = 2 * IGT_MAX * K_ZIMNO
for war in ('zimno', 'gorąco'):
    q = C_C * (VDD5[war] - VCE_SAT[war] + 0.7)         # ładunek na impuls (C_c od −0,7 V do pełnego)
    i_sr = q * F_MAX
    v_zb = VDD5[war] - i_sr * R_ISO - q / C_ZB_EF / 2 if war == 'zimno' else VDD5[war]
    rs = R_S * (1 + TOL_RS) if war == 'zimno' else R_S * (1 - TOL_RS)   # najgorzej: zimno — mniej prądu, gorąco — więcej
    i0 = (v_zb - VCE_SAT[war] - VGT[war]) / rs - VGT[war] / R_GK
    tau = (rs + VGT[war] / max(i0, 1e-3)) * C_C
    print(f'{war:7s}: VDD5_IGN {v_zb:.2f} V, prąd bramki na starcie {i0*1e3:.0f} mA (wymagane ≥ {wym*1e3:.0f} mA), '
          f'τ ≈ {tau*1e6:.0f} µs, ładunek {q*1e6:.1f} µC, prąd średni z VDD5 {i_sr*1e3:.2f} mA przy 10 000 obr/min')
print(f'Moc bramki średnio ≤ {0.5*1.5*15e-6*F_MAX*1e3:.1f} mW (PG(AV) 1 W); szczyt ≤ 0,55 A (IGM 8 A, ICM BC807 1 A)')
print(f'Rozładowanie C_c między impulsami: τ = {R_E*C_C*1e3:.2f} ms wobec {1e3/F_MAX:.1f} ms przy 10 000 obr/min')
print('Wyjście AND zawieszone w stanie wysokim: C_c ładuje się do pełna po ~5τ — jeden impuls, potem prąd bramki 0 (ECU-IGN-005)')
print(f'Spadek VDD5 bez zbiornika (ładunek z 3,51 µF szyny): {C_C*5.4/3.51e-6:.2f} V — dlatego zbiornik za 100 Ω')
# Najmniejsza pojemność efektywna zbiornika C3244, przy której prąd na zimno spełnia wymaganie (R_S +5 %)
q = C_C * (VDD5['zimno'] - VCE_SAT['zimno'] + 0.7)
v_min = VCE_SAT['zimno'] + VGT['zimno'] + (wym + VGT['zimno'] / R_GK) * R_S * (1 + TOL_RS)
c_min = q / 2 / (VDD5['zimno'] - q * F_MAX * R_ISO - v_min)
print(f'C3244: wymagane efektywnie ≥ {c_min*1e6:.1f} µF (przyjęte {C_ZB_EF*1e6:.0f} µF; 22 µF 16 V X7R: najmniej 12,4 µF wg scripts/dc_bias.py)')
assert C_ZB_EF >= c_min, 'C3244 za mały'
print(f'R3249 10 Ω 1 % zamiast 8,2 Ω 5 %: na zimno {((VDD5["zimno"] - q*F_MAX*R_ISO - q/C_ZB_EF/2 - VCE_SAT["zimno"] - VGT["zimno"]) / (10*1.01) - VGT["zimno"]/R_GK)*1e3:.0f} mA < {wym*1e3:.0f} mA — odrzucone')
