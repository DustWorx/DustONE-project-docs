#!/usr/bin/env python3
"""Arkusz 5.4 — przełącznik zasilania HMI (ECU-PWR-011, SYS-COM-010): domyślnie załączony, ochrona zwarciowa, ≤ 5 µA w uśpieniu.

Układ: VBAT_IN (gałąź mocy, przed D1102 — zwarcie kabla HMI nie dotyka zasilania logiki ECU) → Q5401 BUK6M61-60P (P-MOSFET,
źródło do VBAT_IN) → F5401 PTC MF-SM050-2 → HMI_PWR (złącze 8.1). Bramka: R5401 2,2 MΩ do masy (domyślnie załączony),
D5401 SZBZX84C15L bramka–źródło (VGS ≥ −15,6 V). Wyłączenie: PB1 (HMI_PWR_OFF, wysoki) → U5401 PUMD3: NPN (R1 = R2 = 10 kΩ)
ściąga wejście PNP, PNP zwiera bramkę do źródła. Bez zasilania procesora NPN zatkany (R2 baza–emiter) → HMI zasilane.
Odwrotna polaryzacja: HMI ma własną ochronę wejścia (produkt.md H.11 — architektura jak ECU).
Źródła: Nexperia BUK6M61-60P (LFPAK33, −60 V, RDS(on) ≤ 61 mΩ przy −10 V, ≤ 93 mΩ przy −4,5 V, VGS(th) typ. −2 V, Ciss 1060 pF,
QGD 4,3 nC, QG(tot) 19 nC, Tj ≤ 175 °C, AEC-Q101 — strona produktu i tabela parametryczna 2024-09-02); Nexperia PUMD3
(SOT363, 50 V, 100 mA, R1 7–13 kΩ, R2/R1 0,8–1,2, AEC-Q101; NXP Rev. 11); onsemi SZBZX84C15LT1G (13,8–15,6 V przy 5 mA,
IR ≤ 50 nA przy 10,5 V); Bourns MF-SM050-2 (60 V, Imax 40 A, Ihold 0,5 A, Itrip 1,0 A przy 23 °C, Rmin 0,35 Ω,
R1max 1,4 Ω, trip ≤ 4,0 s przy 2,5 A, −40…+85 °C, AEC-Q200). Pobór HMI ~210 mA przy 12 V (produkt.md 9.1, ~2,3 W).
"""
import math

R_G, VZ = 2.2e6, (13.8, 15.6)
CISS, QGD = 1060e-12, 4.3e-9
P_HMI = 2.3

print('1. Napięcie bramki Q5401 (załączony, PNP zatkany)')
for vb in (7.0, 9.0, 12.6, 14.4, 18.0, 35.5):
    vgs = -min(vb, VZ[1])
    i_z = max(0.0, vb - VZ[0]) / R_G
    print(f'   VBAT {vb:4.1f} V: VGS {vgs:6.1f} V (≤ 20 V), prąd przez R5401 i Zener {i_z*1e6:4.1f} µA; prąd HMI {P_HMI/vb*1e3:4.0f} mA')
print('   VGS(th) typ. −2 V: przy 7 V nadwyżka ~5 V — pełne załączenie także przy rozruchu')

print('\n2. Uśpienie (przełącznik załączony, procesor bez zasilania)')
i_z = 0.05e-6 + max(0.0, 14.4 - VZ[0]) / R_G
i_tot = i_z + 0.1e-6 + 0.1e-6
print(f'   Zener ≤ {i_z*1e6:.2f} µA przy 14,4 V (IR 50 nA przy 10,5 V + przewodzenie przy dolnym VZ), IGSS ≤ 0,1 µA, PNP ICBO ≤ 0,1 µA')
print(f'   Razem ≤ {i_tot*1e6:.1f} µA wobec przydziału 5 µA (produkt.md 6.1) — bez prądu dzielnika')

print('\n3. Czasy')
tau = R_G * CISS
for vb in (7.0, 12.6):
    t1 = tau * math.log(vb / (vb - 3.0))
    t2 = QGD / ((min(vb, VZ[1]) - 3.5) / R_G)
    print(f'   załączenie przy {vb:4.1f} V: do progu {t1*1e3:.2f} ms + plateau Millera {t2*1e3:.2f} ms — łagodny start pojemności HMI')
print('   wyłączenie: PNP ładuje bramkę prądem mA — µs')

print('\n4. Sterowanie z PB1 przez PUMD3')
r1_max, r1_min = 13e3, 7e3
for vdd in (3.0, 3.3):
    voh = vdd - 0.1
    ib = (voh - 0.75) / r1_max - 0.75 / (0.8 * r1_max)
    print(f'   VDD {vdd} V: prąd bazy NPN ≥ {ib*1e3:.3f} mA (R1 maks., R2/R1 0,8) → kolektor do {ib*30*1e3:.1f} mA przy hFE ≥ 30')
for vb in (12.6, 14.4, 35.5):
    i_in = (vb - 0.75) / r1_min
    print(f'   VBAT {vb:4.1f} V: prąd wejścia PNP ≤ {i_in*1e3:.1f} mA (R1 min.); moc R1 ≤ {i_in**2*r1_min*1e3:.0f} mW (Ptot PUMD3 300 mW, '
          f'tylko przy wyłączonym HMI)')
print('   PNP potrzebuje µA kolektora (bramka przez 2,2 MΩ) — nasyca się nawet wtedy, gdy NPN nie zbierze całego prądu przy 35,5 V')
print(f'   wyłączony: VGS ≈ −VCEsat ≈ −0,1 V; zatkany PNP: VCE = VBAT − |VGS| ≤ {35.5-VZ[1]:.1f} V < 50 V')

print('\n5. Zwarcie kabla HMI (szacunek — Z56)')
for vb in (12.6, 14.4):
    i = vb / (0.35 + 0.1 + 0.05)
    t = 4.0 * (2.5 / i) ** 2
    print(f'   VBAT {vb:4.1f} V: prąd początkowy ≤ {i:4.1f} A (PTC Rmin 0,35 Ω + RDS na gorąco 0,1 Ω + przewody 0,05 Ω; Imax PTC 40 A); '
          f'zadziałanie PTC ~{t*1e3:.0f} ms (skalowanie I²·t od 2,5 A/4 s); energia w Q5401 ≈ {i*i*0.1*t:.1f} J')
print('   zwarcie płynie z gałęzi mocy (VBAT_IN) — D1102, F1101 i zasilanie logiki ECU poza obwodem (SYS-COM-008)')
print('   Hold PTC (karta Bourns MF-SM): 0,50 A przy 23 °C, 0,29 A przy 70 °C, 0,24 A przy 82 °C (najgorsze wnętrze) wobec HMI 0,16 A przy 14,4 V, '
      '0,19 A przy 12 V — zapas do ok. 9,5 V; przy 7 V (0,33 A) tylko krótko, przy rozruchu')
