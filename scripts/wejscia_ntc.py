#!/usr/bin/env python3
"""Arkusz 4.2 — wejścia NTC z wiązki (PC1 ciecz, PE12 powietrze): dobór rezystora podciągającego i błąd pomiaru.

Układ: VSOUT1 — R_PU — węzeł (przewód) — NTC — masa czujników; węzeł → dzielnik 47 kΩ / 10 kΩ (O-073) → pin, C przy pinie.
Pomiar stosunkowy do VSOUT1 (ECU-SEN-011): VSOUT1 na PC2 przez taki sam dzielnik 47 k / 10 k — błędy dzielników się znoszą
w granicy ich dopasowania. Wymagania: ECU-SEN-004 ciecz ±3 °C w 0…120 °C, ECU-SEN-005 powietrze ±3 °C w −20…+80 °C
(błąd ECU — T-SEN-004 sprawdza rezystorami wzorcowymi, bez tolerancji czujnika); ECU-SEN-007 przerwa/zwarcie < 3 % / > 97 %;
budżet VSOUT1 2,5 mA na NTC (produkt.md 3.3, Z28).

Czujniki:
  A — ciecz: TDK EPCOS B57301K0103A001 (informacja Pawła 5.12.2026 — czujnik w Becie): R25 = 9959 Ω, R60 = 3000 Ω ±2 %,
      B25/100 = 3460 K ±1 %, krzywa R/T nr 2908, Top,max 110 °C (karta K301-A001; punkty RT/R25 niżej).
      Powietrze w A — bez czujnika (decyzja Pawła 5.12.2026).
  B/C — ciecz i powietrze: czujniki KTM — krzywa NIEPOTWIERDZONA (Z50): przyjęta wg instrukcji KTM LC8:
      −20 °C 15 kΩ, 20 °C 2,45 kΩ, 80 °C 318 Ω (typowe NTC 2,5 kΩ / 20 °C); powyżej 80 °C model B z punktów 20/80 °C.
"""
import math

VS = 5.0
LSB = 3.3 / 4096
TUE_LSB = 4                 # jak pomiary_wn.py
R_PU, TOL_PU = 2.0e3, 0.001
K_DZ = 10e3 / 57e3          # 47 k / 10 k
R_DZ = 57e3                 # obciążenie węzła
TOL_DZ = 0.001              # 0,1 % — dzielnik NTC i dzielnik VSOUT1 (PC2) z tej samej serii
TCR_DZ = 25e-6 * 100        # ±25 ppm/K × 100 K (rezystory obok siebie — w praktyce mniej)

# TDK krzywa 2908: T [°C] -> RT/R25 (karta K301-A001)
EPCOS = {-5: 3.4109, 0: 2.7396, 25: 1.0, 60: 0.30124, 100: 0.097017, 155: 0.027859}
R25_EPCOS = 9959.0
KTM = {-20: 15000.0, 20: 2450.0, 80: 318.0}


def interp(tab, t, skala=1.0):
    """Interpolacja ln R w funkcji 1/T między sąsiednimi punktami (model B odcinkami); ekstrapolacja ostatnim odcinkiem."""
    pts = sorted(tab.items())
    for (t1, r1), (t2, r2) in zip(pts, pts[1:]):
        if t <= t2 or (t2, r2) == pts[-1]:
            b = math.log(r1 / r2) / (1 / (t1 + 273.15) - 1 / (t2 + 273.15))
            return skala * r1 * math.exp(b * (1 / (t + 273.15) - 1 / (t1 + 273.15)))


def v_pin(r_ntc):
    r = r_ntc * R_DZ / (r_ntc + R_DZ)
    return VS * r / (R_PU + r) * K_DZ


def blad_c(r_of_t, t):
    """Najgorszy błąd temperatury [K] od: R_PU, niedopasowania dzielników, TUE ADC."""
    v = v_pin(r_of_t(t))
    dvdt = (v_pin(r_of_t(t + 0.5)) - v_pin(r_of_t(t - 0.5)))   # V/K (ujemne)
    e_zysk = v * (TOL_PU + 2 * TOL_DZ + TCR_DZ)                 # błędy względne → napięcie
    e_adc = TUE_LSB * LSB
    return (e_zysk + e_adc) / abs(dvdt), v, abs(dvdt) / LSB


def raport(nazwa, r_of_t, zakres, wym):
    print(f'\n{nazwa}: R_PU = {R_PU/1e3:.1f} kΩ ({TOL_PU*100:.1f} %), dzielnik 47 k / 10 k ({TOL_DZ*100:.1f} %)')
    najg = 0
    for t in zakres:
        e, v, kod = blad_c(r_of_t, t)
        najg = max(najg, e)
        print(f'   {t:4d} °C: R = {r_of_t(t):8.0f} Ω, pin {v*1e3:6.1f} mV, {kod:5.1f} kodu/K, błąd ECU ±{e:4.2f} K')
    i_max = VS / (R_PU + r_of_t(zakres[-1]))
    u_min = v_pin(r_of_t(zakres[-1])) / K_DZ / VS * 100
    u_max = v_pin(r_of_t(zakres[0])) / K_DZ / VS * 100
    print(f'   Najgorszy błąd ±{najg:.2f} K (wymaganie ±{wym} K): {"OK" if najg <= wym else "PRZEKROCZONE"}; '
          f'prąd z VSOUT1 ≤ {i_max*1e3:.2f} mA (budżet pary NTC 5 mA, Z28); węzeł {u_min:.0f}–{u_max:.0f} % VSOUT1 (progi usterek 3 % / 97 %)')


WYBOR = (  # (opis, krzywa, zakres, R_PU) — wartości wariantowe, te same pola lutownicze
    ('A — ciecz PC1, TDK B57301K0103A001', lambda t: interp(EPCOS, t, R25_EPCOS), list(range(0, 121, 10)), 4.7e3),
    ('B/C — ciecz PC1, czujnik KTM (Z50)', lambda t: interp(KTM, t), list(range(0, 121, 10)), 1.5e3),
    ('A/B/C — powietrze PE12, czujnik KTM (Z50; w A bez czujnika)', lambda t: interp(KTM, t), list(range(-20, 81, 10)), 2.7e3),
)
for opis, f, zak, rpu in WYBOR:
    R_PU = rpu
    raport(opis, f, zak, 3)
print('\nPrzegląd R_PU (najgorszy błąd ECU w zakresie, prąd z VSOUT1 w gorącym końcu):')
for opis, f, zak, _ in WYBOR:
    for rpu in (1.0e3, 1.5e3, 2.0e3, 2.7e3, 3.3e3, 4.7e3, 6.8e3):
        R_PU = rpu
        e, t = max((blad_c(f, x)[0], x) for x in range(zak[0], zak[-1] + 1, 5))
        print(f'   {opis[:22]:22s} R_PU {rpu/1e3:3.1f} k: ±{e:5.2f} K (przy {t:4d} °C), {VS/(rpu+f(zak[-1]))*1e3:4.2f} mA')
print('\nUwaga: B57301K0103A001 ma Top,max 110 °C — zakres ECU-SEN-004 do 120 °C wykracza poza kartę czujnika (pomiar ECU sprawdzany rezystorami).')
print(f'Tolerancja samego czujnika A przy 100 °C (R60 ±2 %, B ±1 %): ok. ±{(0.02 + 0.01*3460*(1/333.15-1/373.15)) / (3460/373.15**2):.1f} K — poza budżetem ECU.')
