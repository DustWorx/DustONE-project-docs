#!/usr/bin/env python3
"""Arkusz 4.4 — pomiary wewnętrzne: VSOUT1 (PC2), VDD5 (PD14), akumulator (PE15) przez klucz, NTC na płytce (PE9, PE11),
rezystor kodu wariantu (PB2).

Źródła: ST DS12288 Rev 6 tab. 12/14/17 (PC2, PE9, PE11, PE15 — FT_a; PB2, PD14 — TT_a); Nexperia BSS84AK (VDS −50 V,
VGS ±20 V, VGSth −1,1…−2,1 V, IDSS ≤ 1 µA przy −50 V i 25 °C, ≤ 2 µA przy 150 °C, RDSon ≤ 8,5 Ω przy −5 V; AEC-Q101);
onsemi BVSS138LT1G (arkusz 4.3); TDK NTCGS163JF103FT8 (10 kΩ ±1 %, B25/50 3380 K, B25/85 3435 K, B25/100 3453 K ±1 %,
−55…+150 °C, AEC-Q200); Panasonic ERA-3A (0,1 %, ±25 ppm/K, 0,1 W, 75 V).
"""
import math

LSB = 3.3 / 4096
TUE = 4 * LSB

# ---- 1. Akumulator: klucz P-MOSFET + dzielnik 115 k / 10 k (dolny 2 × 20 k równolegle — O-076, rozwarcie jednego: wejscia_adc.py p. 5)
RT, RB = 115e3, 1 / (1 / 20e3 + 1 / 20e3)
k = RB / (RT + RB)
print(f'1. Akumulator (PE15, FT_a): dzielnik {RT/1e3:.0f} k / {RB/1e3:.0f} k = {k:.4f}')
for v in (7.0, 16.0, 18.0, 36.0, 40.0):
    print(f'   {v:4.1f} V → pin {v*k:5.3f} V')
budzet = 0.006 + 0.002 + 0.003   # VREFINT (Z24) + dzielnik 0,1 % ×2 + ADC (produkt.md 5.1)
i_dz = 16.0 / (RT + RB)
print(f'   Budżet błędu przy 16 V: {budzet*100:.1f} % = ±{16*budzet:.2f} V (ECU-SEN-006: ±0,2 V); '
      f'spadek na kluczu {i_dz*12*1e3:.1f} mV przy RDSon 12 Ω')
# Bramka BSS84AK: R_GS 100 k do źródła, R_G 100 k do drenu BVSS138L → VGS = −VBAT/2
for v in (7.0, 14.4, 18.0, 36.0):
    print(f'   VBAT {v:4.1f} V: VGS = {-v/2:6.2f} V (granica ±20 V; VGSth ≤ −2,1 V)')
print('   Odwrotna polaryzacja −14 V: dioda podłożowa BSS84AK przewodzi z dzielnika do VBAT_IN; pin ≈ −0,5 V (dioda do VSS), '
      f'prąd wstrzykiwany ≈ {(13.3-0.5)/RT*1e3 - 0.5/RB*1e3:.2f} mA (granica −5 mA, DS12288 tab. 15); '
      'VGS BSS84AK ≈ +6,6 V — zatkany')
print('   Uśpienie: VDD3_3 = 0 → BVSS138L zatkany → VGS BSS84AK = 0 → dzielnik bez prądu; upływ ≤ 1 µA (25 °C) ≤ 2 µA (150 °C)')

# ---- 2. VDD5 i VSOUT1
print(f'\n2. VDD5 (PD14, TT_a): 10 k / (2 × 20 k) = 0,5; 5,45 V → {5.45*0.5:.3f} V; 6,0 V (awaria PMIC) → 3,00 V ≤ 3,30 V')
print(f'   VSOUT1 (PC2, FT_a): 47 k / 10 k (jak arkusz 4.2); 5,0 V → {5*10/57:.3f} V; zwarcie wiązki do 18 V → {18*10/57:.2f} V ≤ 5,5 V / 4,0 V bez zasilania')

# ---- 3. NTC na płytce: VDDA — R_PU — pin — NTC — masa (pomiar stosunkowy do VREF+ = VDDA)
R25, B = 10e3, 3453.0          # B25/100 — dla zakresu 25…100 °C; powyżej ekstrapolacja
R_PU = 4.7e3
def r_ntc(t):
    return R25 * math.exp(B * (1 / (t + 273.15) - 1 / 298.15))
print(f'\n3. NTC na płytce (PE9, PE11; FT_a): TDK NTCGS163JF103FT8, R_PU {R_PU/1e3:.1f} kΩ 0,1 % z VDDA')
for t in (-40, 25, 95, 105, 120, 130):
    r = r_ntc(t)
    u = r / (r + R_PU)
    dudt = (r_ntc(t + 0.5) / (r_ntc(t + 0.5) + R_PU) - r_ntc(t - 0.5) / (r_ntc(t - 0.5) + R_PU)) * 3.3
    e_ecu = (TUE + u * 3.3 * 0.001) / abs(dudt)
    tol = 0.01 + 0.01 * B * abs(1 / 298.15 - 1 / (t + 273.15))   # R25 ±1 % i B ±1 %
    e_cz = tol / (B / (t + 273.15) ** 2)
    i = 3.3 / (r + R_PU)
    print(f'   {t:4d} °C: R {r:8.0f} Ω, pin {u*100:5.1f} % VREF+, {abs(dudt)/LSB:5.1f} kodu/K, błąd ECU ±{e_ecu:.2f} K, '
          f'czujnik ±{e_cz:.1f} K, prąd {i*1e3:.2f} mA, moc w NTC {i*i*r*1e3:.2f} mW')
print('   ECU-SAF-020: progi 95 / 105 / 120 °C — łączny błąd przy 120 °C poniżej ±2 K')
print(f'   Przerwa NTC → 100 % VREF+; −40 °C → {r_ntc(-40)/(r_ntc(-40)+R_PU)*100:.1f} %; zwarcie → 0 %')

# ---- 4. Kod wariantu: VDDA — R_GORA 10 k — PB2 — R_DOL (wariantowy) — masa
R_G, TOL = 10.0e3, 0.01 + 100e-6 * 100        # 1 % + 100 ppm/K × 100 K
WAR = {'A': 3.32e3, 'B': 10.0e3, 'C': 30.1e3}
print(f'\n4. Kod wariantu (PB2, TT_a): R_GÓRA {R_G/1e3:.1f} kΩ 1 %, R_DÓŁ wariantowy; tolerancja z temperaturą ±{TOL*100:.0f} %, TUE ±4 kody')
zakresy = {}
for w, rd in WAR.items():
    kmin = rd * (1 - TOL) / (R_G * (1 + TOL) + rd * (1 - TOL))
    kmax = rd * (1 + TOL) / (R_G * (1 - TOL) + rd * (1 + TOL))
    lo, hi = kmin * 4096 - 4, kmax * 4096 + 4
    zakresy[w] = (lo, hi)
    print(f'   {w}: R_DÓŁ {rd/1e3:5.2f} kΩ → {rd/(R_G+rd):.3f} nominalnie, {lo:5.0f}…{hi:5.0f} kodów w najgorszym przypadku')
okna = {'A': (850, 1250), 'B': (1850, 2250), 'C': (2900, 3300)}
ok = all(okna[w][0] < zakresy[w][0] and zakresy[w][1] < okna[w][1] for w in WAR)
print(f'   Okna firmware: A {okna["A"]}, B {okna["B"]}, C {okna["C"]} kodów; poza oknami (w tym 0 i 4095 — brak R_DÓŁ albo R_GÓRA) → blokada startu. '
      f'Wszystkie zakresy wewnątrz okien z zapasem: {"TAK" if ok else "NIE"}')
