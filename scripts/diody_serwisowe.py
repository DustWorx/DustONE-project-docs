#!/usr/bin/env python3
"""Diody serwisowe ECU (ECU-DIA-006, 2.12.2026) — bilans prądu szyn, przeliczenie na 12 V, łańcuch diody WN.

Wartości wstępne do doboru elementów na arkuszu 9.1 (O-063): napięcia przewodzenia przy ~1 mA
typowe dla klas diod (AlInGaP czerwona/pomarańczowa/żółta/zielona 570 nm ~2,0 V, InGaN niebieska ~2,8 V);
potwierdzenie z kartą wybranych diod przy arkuszu 9.1.
Założenie przeliczenia na 12 V: VDD5, VDD3/5 i VSOUT1 liniowe z VDD6 6 V (produkt.md 4.1),
przetwornica wstępna VDD6 o sprawności 85 % (szacunek, jak rozdz. 9.2).
"""
VF = {'zielona': 2.0, 'czerwona': 1.9, 'pomarańczowa': 2.0, 'żółta': 2.0, 'niebieska': 2.8}
I_LED = 1.0e-3  # prąd projektowy diody [A]

# (oznaczenie, kolor, szyna zasilająca diodę, napięcie szyny, sterowanie, współczynnik wypełnienia najgorszy)
DIODY = [
    ('3V3',    'zielona',      'VDD3/5', 3.3, 'szyna',          1.0),
    ('5V',     'zielona',      'VDD5',   5.0, 'szyna',          1.0),
    ('VSEN',   'zielona',      'VSOUT1', 5.0, 'szyna',          1.0),
    ('USB',    'niebieska',    'VBUS',   5.0, 'szyna',          1.0),
    ('CAN',    'niebieska',    'VDD5',   5.0, 'bufor RXD',      1.0),
    ('ENDRV',  'żółta',        'VDD5',   5.0, 'bufor ENDRV',    1.0),
    ('KILL1',  'żółta',        'VDD5',   5.0, 'bufor ścieżki 1', 1.0),
    ('KILL2',  'żółta',        'VDD5',   5.0, 'bufor ścieżki 2', 1.0),
    ('STAN',   'zielona',      'VDD3/5', 3.3, 'PA9 (stan wysoki = świeci)', 1.0),
    ('BŁĄD',   'czerwona',     'VDD3/5', 3.3, 'PA15 (stan niski = świeci)', 1.0),
    ('ZAPŁON', 'pomarańczowa', 'VDD3/5', 3.3, 'PB10 (stan wysoki = świeci)', 1.0),
]
ETA_VDD6, V_VDD6, V_BAT = 0.85, 6.0, 12.0

print('Dioda    kolor         szyna    R [Ω]   I [mA]')
szyny = {}
for n, k, s, v, ster, d in DIODY:
    r = (v - VF[k]) / I_LED
    szyny[s] = szyny.get(s, 0.0) + I_LED * d
    print(f'{n:8s} {k:13s} {s:8s} {r:6.0f}  {I_LED*1e3:5.2f}')
print()
z_pmic = 0.0
for s, i in szyny.items():
    print(f'Szyna {s:8s}: {i*1e3:4.1f} mA')
    if s != 'VBUS':
        z_pmic += i
i12 = z_pmic * V_VDD6 / (V_BAT * ETA_VDD6)
print(f'Razem z PMIC: {z_pmic*1e3:.1f} mA -> strona 12 V: {i12*1e3:.1f} mA, {i12*V_BAT*1e3:.0f} mW '
      f'(VBUS z kabla USB, nie z akumulatora)')
print('Uśpienie: wszystkie szyny PMIC wyłączone, VBUS i kondensator WN nie są akumulatorem -> 0 µA dodatkowo')

# Dioda WN: łańcuch rezystorów z kondensatora zapłonowego do masy, dioda czerwona + dioda antyrównoległa
R_WN = 1.5e6
for u, opis in [(50, 'widoczność dolna'), (100, ''), (300, 'próg nominalny ogranicznika'),
                (330, 'górna granica ogranicznika ECU-IGN-034'), (900, 'napięcie projektowe WN ECU-IGN-027')]:
    i = (u - VF['czerwona']) / R_WN
    print(f'WN {u:4d} V: {i*1e6:6.0f} µA, strata łańcucha {u*u/R_WN*1e3:6.0f} mW  {opis}')
print('Łańcuch WN: ≥ 3 rezystory w szeregu, napięcie robocze sumy ≥ 900 V, każdy ≤ 1/3 napięcia i ≤ 50 % mocy '
      'znamionowej przy 900 V; dioda antyrównoległa na diodzie LED (przerzut ujemny po iskrze)')
