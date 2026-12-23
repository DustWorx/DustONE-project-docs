#!/usr/bin/env python3
"""Z61 — pojemność MLCC X7R/X7S pod napięciem pracy (DC-bias) dla elementów, od których zależy wymaganie.

Metoda: Murata SimSurfing podaje krzywe tylko w interaktywnym narzędziu, więc zamiast krzywej jednego numeru użyte jest
dopasowanie do krzywych zmierzonych (Murata) i symulowanych (KEMET, KYOCERA AVX) dla 1764 kondensatorów X7R ≥ 100 nF
(switchmode.io „MLCC DC Bias Derating”, odczyt 23.12.2026):
    R = C(U)/C(0) = 1 / (1 + (E*/13,34)^1,77),  E* = U · √(C/V)  [V·√(µF/mm³)], V — objętość obudowy.
Błąd dopasowania: 90 % kondensatorów w ±0,10 (p90). Zakres potwierdzony przez autora: 25–100 % napięcia znamionowego; niżej
ubytek jest mniejszy, a do wyniku i tak odejmowane jest 0,10. To oszacowanie, nie karta producenta: wynik przyjmowany jest
dopiero po odjęciu 0,10 (p90), tolerancji −10 % i temperatury −15 % (X7R) / −22 % (X7S).
Potwierdzenie końcowe: pomiar C3244 i C1215 na prototypie (stała RC przy napięciu pracy).
"""
import math, sys
E0, N, P90 = 13.34, 1.77, 0.10


def zachowana(u, c_uf, obj, margines=0.0):
    """Ułamek pojemności przy napięciu stałym u [V]; margines — odjęty błąd dopasowania."""
    return max(0.05, 1 / (1 + (abs(u) * math.sqrt(c_uf / obj) / E0) ** N) - margines)


# ref: (C µF, objętość mm³, U pracy, U znam., temperatura, wymaganie µF, opis)
V1210, V1206, V0805 = 3.2 * 2.5 * 2.5, 3.2 * 1.6 * 1.6, 2.0 * 1.25 * 1.25
ELEMENTY = {
    'C3244': (22.0, V1210, 5.0, 16, 0.85, 6.5, 'zbiornik impulsu bramki tyrystora (bramka_tyrystora.py: ≥ 6,5 µF)'),
    'C1214': (2.2, V0805, 5.0, 25, 0.85, 1.0, 'VDD5 przy pinie 20 PMIC (TI SLVA611A: ≥ 1 µF)'),
    'C1213': (4.7, V1210, 5.0, 50, 0.85, 0.5, 'VSOUT1 przy pinie 17 PMIC (TI: ≥ 0,5 µF)'),
    'C5204': (1.0, 3.2 * 1.6 * 1.1, 14.4, 50, 0.85, 0.11, 'START_SW — ESD (esd_wejscia.py)'),
}


def main():
    ok = True
    print('1. Pojedyncze kondensatory (najgorzej: −10 % tolerancja, temperatura, dopasowanie −0,10)')
    for ref, (c, v, u, un, kt, wym, opis) in ELEMENTY.items():
        typ, c_min = zachowana(u, c, v), c * 0.9 * kt * zachowana(u, c, v, P90)
        ok &= c_min >= wym
        print(f'   {ref}: {c:g} µF {un} V przy {u:g} V — typowo {typ:.0%}, najmniej {c_min:.2f} µF ≥ {wym:g} µF '
              f'{"OK" if c_min >= wym else "ZA MAŁO"} — {opis}')
    print('   → C3244: drugi kondensator 1210 niepotrzebny')

    print('\n2. Szyna VDD3_3 (karta PMIC 4.5: 1–5 µF łącznie z odsprzęganiem)')
    r = zachowana(3.3, 1.5, V0805, P90)
    c1215, reszta = 1.5 * 0.9 * 0.85 * r, (4.42 - 1.5) * 0.9 * 0.85 * 0.8
    print(f'   C1215 1,5 µF 16 V 0805 przy 3,3 V: najmniej {c1215:.2f} µF; z odsprzęganiem procesora i układów (2,9 µF nominalnie, '
          f'po 80 %): {c1215 + reszta:.1f} µF ≥ 1 µF')
    ok &= c1215 + reszta >= 1.0

    print('\n3. VBUS izolatora USB (TI ISOUSB211: ≥ 5 µF; ECU podłączane do laptopa w 0…50 °C, więc bez −15 % na krańcach X7R)')
    c_vbus = 0.9 * (4.7 * zachowana(5.25, 4.7, V1210, P90) + 2.2 * zachowana(5.25, 2.2, V1206, P90) + 0.1 * 0.8)
    print(f'   C6202 + C6203 + C6201: najmniej {c_vbus:.2f} µF; w −40 °C ok. {c_vbus*0.85:.1f} µF')
    ok &= c_vbus >= 5.0

    print('\n4. Bufor VBAT_PROT 4 × 10 µF 50 V X7S 1210 przy 14 V (TI SLVA611A: 10–100 µF)')
    c_typ, c_min = 40 * zachowana(14, 10, V1210), 40 * 0.9 * 0.78 * zachowana(14, 10, V1210, P90)
    print(f'   typowo {c_typ:.0f} µF (przyjęte 24 µF w ochrona_wejscia.py), najmniej {c_min:.0f} µF ≥ 10 µF; impuls 2a przy 15 µF: '
          f'VBATP 26,4 V < 34,7 V (sprawdzone 23.12.2026 — wrażliwość w ochrona_wejscia.py)')
    ok &= c_min >= 10

    print('\n5. Wyjście przetwornicy VDD6 4 × 10 µF przy 6 V (karta PMIC 4.5: 22–47 µF)')
    c6_typ, c6_min = 40 * zachowana(6, 10, V1210), 40 * 0.9 * zachowana(6, 10, V1210, P90)
    print(f'   typowo {c6_typ:.0f} µF; z tolerancją i błędem dopasowania {c6_min:.0f} µF ≥ 22 µF')
    ok &= c6_min >= 22
    print('Z61: OK' if ok else 'Z61: wymaganie niespełnione')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
