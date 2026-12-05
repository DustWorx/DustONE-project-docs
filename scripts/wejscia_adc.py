#!/usr/bin/env python3
"""O-073 — napięcie na pinach ADC przy zwarciu przewodu wiązki do akumulatora i przy procesorze bez zasilania.

Źródło: ST DS12288 Rev 6 (STM32G474xB/xC/xE):
  tab. 11 (s. 56)  FT = 5 V tolerant, TT = 3,6 V tolerant, _a = przełącznik analogowy zasilany z VDDA;
  tab. 12 (s. 57)  typy wyprowadzeń LQFP100 (niżej, PIN_TYP);
  tab. 14 (s. 82)  wartości graniczne VIN: FT_xxx ≤ min(VDD, VDDA) + 4,0 V; TT_xx ≤ 4,0 V;
  tab. 15 (s. 83)  IINJ(PIN) −5 / 0 mA — „dodatnie wstrzykiwanie (VIN > VDD) nie jest możliwe na tych wyprowadzeniach”;
  tab. 17 (s. 84)  warunki pracy VIN: TT_xx ≤ VDD + 0,3 V; FT (poza FT_c) ≤ min(min(VDD, VDDA) + 3,6 V; 5,5 V).
Wniosek: pin nie ma diody do VDD, więc rezystor szeregowy niczego nie ogranicza — napięcie na pinie wyznacza sam dzielnik.
Kryteria:
  (1) procesor bez zasilania (uśpienie, VDD = VDDA = 0), przewód zwarty do 18 V — wartość graniczna 4,0 V (FT i TT);
  (2) procesor pracuje przy najniższym VDD (próg UV PMIC 3,00 V), przewód zwarty do 18 V —
      TT: warunki pracy VDD + 0,3 = 3,30 V (gwarancja braku wpływu na inne kanały, ECU-SEN-018); FT: 5,5 V.
"""

U_ZWARCIE = 18.0          # ECU-SEN-018
VDD_MIN = 3.00            # próg UV VDD3/5 PMIC, min. (produkt.md, karta PMIC)
TOL, TCR, DT = 0.01, 100e-6, 100   # rezystory 1 %, ≤ 100 ppm/K, rozrzut temperatury 100 K

PIN_TYP = {  # DS12288 Rev 6 tab. 12, LQFP100
    'PC0': 'FT_a', 'PC1': 'TT_a', 'PC2': 'FT_a', 'PC4': 'FT_fa', 'PA4': 'TT_a', 'PB2': 'TT_a', 'PB12': 'TT_a',
    'PB13': 'TT_a', 'PD8': 'TT_a', 'PD9': 'TT_a', 'PD13': 'FT_a', 'PD14': 'TT_a', 'PE7': 'TT_a', 'PE8': 'FT_a',
    'PE9': 'FT_a', 'PE11': 'FT_a', 'PE12': 'FT_a', 'PE13': 'FT_a', 'PE14': 'FT_a', 'PE15': 'FT_a',
}


def k_max(r_gora, r_dol):
    """Najgorszy (największy) współczynnik dzielnika: tolerancja i TCR w przeciwnych kierunkach."""
    d = TOL + TCR * DT
    return r_dol * (1 + d) / (r_gora * (1 - d) + r_dol * (1 + d))


def granice(typ, zasilony):
    if not zasilony:
        return 4.0                                   # tab. 14: FT: min(VDD, VDDA) + 4,0 = 4,0; TT: 4,0
    return VDD_MIN + 0.3 if typ.startswith('TT') else 5.5   # tab. 17


def sprawdz(nazwa, pin, k, u=U_ZWARCIE):
    typ = PIN_TYP[pin]
    wynik = []
    for zasilony in (True, False):
        g = granice(typ, zasilony)
        v = u * k
        wynik.append(f'{"pracuje" if zasilony else "bez zasilania"}: {v:5.2f} V / {g:.2f} V {"OK" if v <= g else "PRZEKROCZONE"}')
    print(f'  {nazwa:34s} {pin:5s} {typ:6s} k_maks {k:.4f}: ' + '; '.join(wynik))
    return all('OK' in w for w in wynik)


print('1. Wejścia z wiązki — obecna reguła produkt.md 5.1 (dzielnik ≤ 0,6):')
for nazwa, pin in (('NTC cieczy', 'PC1'), ('NTC powietrza', 'PE12'), ('Bieg MLX90316', 'PD8'), ('TPS [B/C]', 'PA4'),
                   ('Ciśnienie [B/C]', 'PE8'), ('Prąd akumulatora (opcja)', 'PB13')):
    sprawdz(nazwa, pin, 0.6)

print('\n2. Propozycja: dzielnik samoograniczający 47 kΩ / 10 kΩ (jak kill PE7), 1 %, ≤ 100 ppm/K:')
K_PROP = k_max(47e3, 10e3)
ok = True
for nazwa, pin in (('NTC cieczy', 'PC1'), ('NTC powietrza', 'PE12'), ('Bieg MLX90316', 'PD8'), ('TPS [B/C]', 'PA4'),
                   ('Ciśnienie [B/C]', 'PE8'), ('Prąd akumulatora (opcja)', 'PB13'), ('Kill (arkusz 4.3)', 'PE7')):
    ok &= sprawdz(nazwa, pin, K_PROP)
k_nom = 10 / 57
print(f'   Czujniki 0,5–4,5 V przy k = {k_nom:.4f}: {0.5*k_nom:.3f}–{4.5*k_nom:.3f} V na pinie = {4.0*k_nom/(3.3/4096):.0f} kodów zakresu '
      f'(12 bitów; nadpróbkowanie ×16 sprzętowe → +2 bity)')
print(f'   Granica dla TT: k_maks ≤ {(VDD_MIN+0.3)/U_ZWARCIE:.4f}; dla FT: ≤ {4.0/U_ZWARCIE:.4f} (bez zasilania)')

print('\n3. Szyny i pomiary już zaprojektowane:')
sprawdz('VSOUT1 (dzielnik ≤ 0,18)', 'PC2', 0.18 * 1.02)
sprawdz('Akumulator (≤ 0,08, przełączany)', 'PE15', 0.08 * 1.002, u=40.0)
# WN: dzielnik 1 : 501, procesor bez zasilania przy kopnięciu — kondensator i uzwojenie do 355 V (ogranicznik)
for nazwa, pin in (('Kondensator WN (1 : 501)', 'PC0'), ('Uzwojenie WN (1 : 501)', 'PC4')):
    sprawdz(nazwa + ', kopnięcie przy uśpieniu', pin, 1 / 501 * 1.02, u=355.0)
sprawdz('Faza alternatora B/C (1 : 67,7)', 'PC4', 1 / 67.7 * 1.02, u=200.0)
print('   PC0/PC4 przy 1500 V: 3,05 V — FT, granica pracy 5,5 V, bez zasilania 4,0 V: OK (pomiary_wn.py)')

print('\n4. Do sprawdzenia przy arkuszu 5.1: wyjście IS PROFET-u 4 na PB12 (TT_a) — napięcie przy prądzie usterki '
      f'≤ VDD_min + 0,3 = {VDD_MIN+0.3:.2f} V (warunki pracy TT przy VDD na progu UV PMIC)')
print(f'\nWniosek: reguła ≤ 0,6 + rezystor szeregowy jest błędna dla wszystkich sześciu wejść z wiązki; '
      f'dzielnik 47 k / 10 k spełnia oba kryteria: {"TAK" if ok else "NIE"}')
