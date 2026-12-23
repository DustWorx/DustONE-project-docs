#!/usr/bin/env python3
"""Bilans prądu szyn PMIC (VDD3_3, VDD5, VSOUT1, VDD6) z netlisty — każdy element podłączony do szyny ma pozycję.

Zasada (dyscyplina projektowa p. 4): budżet z wyliczonej listy elementów, nie z pamięci. Skrypt zbiera z arkuszy wszystkie
elementy na szynach i ich odgałęzieniach (VDDA za koralikiem, ACC_VDD za R7102, VDD5_IGN za R3250) i dla każdego:
- rezystor: najgorzej U_szyny / R (drugi koniec na 0 V — podciągnięcie ściągnięte, dioda zwarta, dzielnik bez dolnej
  gałęzi); 0 Ω i koralik — przejście do sieci za nimi;
- kondensator: nie dotyczy (upływ pomijalny);
- układ scalony, tranzystor, dioda, złącze: wartość z tabeli POBORY (maksimum z karty producenta albo PRZYDZIAŁ — oznaczony,
  do potwierdzenia kartą); brak pozycji = błąd.
Sumy porównuje z wydajnością TPS65381A-Q1 (ti.com: przetwornica 6 V 1,3 A; regulator 5 V CAN 300 mA; regulator 3,3 V
300 mA; VSOUT1 100 mA — przy 16 V cieplnie ≤ 50 mA, produkt.md 4.5) i liczy straty PMIC do produkt.md 9.2.

Uruchomienie: python3 scripts/bilans_szyn.py   (kod wyjścia 1 przy elemencie bez pozycji albo przekroczeniu)
"""
import os, sys, re, collections
TU = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(TU, '..', 'schemat')
sys.path[:0] = [S, os.path.join(S, 'ecu'), os.path.join(S, 'lib'), os.path.join(S, 'dane')]
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import generuj
import bom as D

SZYNY = {'VDD3_3': 3.6, 'VDD5': 5.5, 'VSOUT1': 5.0, 'VDD6': 6.6}       # najwyższe napięcie robocze (karta PMIC)
GALEZIE = {'VDDA': 'VDD3_3', 'ACC_VDD': 'VDD3_3', 'VDD5_IGN': 'VDD5'}    # sieci za koralikiem / 0 Ω / 100 Ω
LIMIT_MA = {'VDD3_3': 300, 'VDD5': 300, 'VSOUT1': 50, 'VDD6': 1300}
MASY = {'GND', 'GND_IGN', 'GND_USB', 'GND_FW'}
PRZEJSCIA = {'FB2101', 'R7102', 'R3250'}                                 # prąd liczony w sieci za elementem

# Pobór elementów czynnych: (ref, pin) albo ref → (mA, źródło). PRZYDZIAŁ = brak maksimum w zebranych kartach.
POBORY = {
    'U2101': (119.0, 'ST DS12288 Rev 6 tab. 22: Run 170 MHz, Flash, bez peryferiów ≤ 56 mA (125 °C) + tab. 35 wszystkie peryferia 369 µA/MHz typ. × 170 MHz = 63 mA (używana część jest mniejsza)'),
    ('U2101', 'VDDA'): (8.0, 'PRZYDZIAŁ: VDDA — 5 ADC w ciągłej konwersji (~0,7 mA każdy); DS12288 Rev 6: komparator ≤ 0,72 mA, DAC ≤ 0,67 mA, VREFBUF ≤ 0,08 mA'),
    'U6101': (65.0, 'NXP TJA1043 ICC Normal, bus dominant ≤ 65 mA (recesywny ≤ 9 mA); VIO ≤ 0,5 mA'),
    ('U6101', 'VIO'): (0.5, 'NXP TJA1043 IIO dominant ≤ 500 µA'),
    'U4101': (10.0, 'ADI MAX9926 ICC ≤ 10 mA (19-4283 Rev 5, tab. Electrical Characteristics)'),
    'U7101': (50.0, 'Infineon S25FL128L 002-00124 Rev *M tab. 61–63: ICC2 programowanie ≤ 50 mA (−40…+125 °C); odczyt ≤ 35 mA, kasowanie ≤ 35 mA'),
    'U7103': (3.5, 'Infineon KP464 — pobór ≤ 3,5 mA (karta, product brief)'),
    'U7102': (0.2, 'PRZYDZIAŁ: ST AIS2IH tryb wysokiej wydajności ≤ ~0,2 mA (DS12421)'),
    'U3201': (0.02, 'TI TLV1822-Q1 5 µA/kanał typ., wykres ≤ 8 µA/kanał (SNOSDC9C)'),
    'U3406': (0.02, 'TI TLV1822-Q1 jw.'),
    'U3202': (0.8, 'TI LM2903B-Q1 całkowity prąd zasilania 0,6–0,8 mA (SLCS141M)'),
    'U5501': (10.0, 'Infineon TLE9104SH Rev 1.31 tab. 5-1 P_5.1.3: IDD(on) ≤ 10 mA'),
    ('U5501', 'VIO'): (1.0, 'PRZYDZIAŁ: TLE9104SH — karta nie podaje prądu VIO (zasila tylko wyjście SPI)'),
    'U6202': (15.85, 'TI ISOUSB211-Q1 strona 2 ≤ 15,3 mA + VCC2 ≤ 0,55 mA (produkt.md 6, scripts/usb.py)'),
    'U1201': (0.0, 'PMIC — źródło szyn (piny wyjść i sprzężenia)'),
    'Q9101': (1.0, 'PRZYDZIAŁ: ładowanie C9101 przez R9106 (szczyt 10 mA, τ 34 µs na ramkę CAN) — średnio ≤ 1 mA'),
    'Q5201': (0.0, 'bramka MOSFET — bez prądu stałego'),
    'Q3241': (1.0, 'impuls bramki tyrystora ze zbiornika C3244 — VDD5 widzi średnio ≤ 1 mA (arkusz 3.2, R3250)'),
    'Q3503': (20.0, 'PRZYDZIAŁ: sterowanie bramki IGBT z VDD6 (B/C) — scripts/tci.py'),
    'D4301': (10.2, 'okno kill: STOP 10,2 mA przez R4301 (scripts/kill_okno.py, decyzja Pawła 3.12.2026)'),
    'J2101': (0.0, 'VTref debuggera — pomiar napięcia, bez obciążenia'),
    'J8101': ({'A': 12.0, 'B': 32.0, 'C': 32.0}, 'VSOUT1 do wiązki (produkt.md 4.5, Z18): MLX90316 ≤ 12 mA; B/C + TPS ≤ 10 + ciśnienie ≤ 10; podciągnięcia NTC i koła liczone jako rezystory'),
    'L1201': (0.0, 'dławik przetwornicy — źródło VDD6'),
}
# 74HCT / AHCT z wejściami sterowanymi z 3,3 V: dodatkowy prąd na wejście przy VI = VCC − 2,1 V (ΔICC).
for r in ('U3241', 'U3242', 'U3401', 'U3402', 'U3403', 'U3404', 'U3405'):
    POBORY[r] = (2.7, 'TI SN74AHCT1G08-Q1: ICC ≤ 10 µA + ΔICC 1,35 mA na wejście na poziomie TTL × 2 wejścia')
POBORY['U5201'] = (4.5, 'Nexperia 74HCT11-Q100: ΔICC ≤ 490 µA na wejście (−40…+125 °C) × 9 wejść + ICC ≤ 40 µA')
POBORY['U5202'] = (3.3, 'TI SN74ACT10-Q1 SCAS784C: ICC ≤ 80 µA + ΔICC ≤ 1,6 mA × 2 wejścia z 3,3 V (KILL_EN1, STARTER_CMD); pozostałe z 5 V')


def main():
    bledy, wiersze = [], []
    ark = []
    for m in generuj.ARKUSZE:
        ark.append(m.rysuj()); plt.close('all')
    piny = {}                                   # (ref, pin) → sieć
    nazwy = {}
    for a in ark:
        piny.update(a.piny)
        for r, n in getattr(a, 'ic_nazwy', {}).items():
            nazwy.setdefault(r, {}).update(n)
    el = {r: e for a in ark for r, e in a.elementy.items()}
    sieci_el = collections.defaultdict(dict)
    for (r, p), s in piny.items():
        sieci_el[r][p] = s
    warianty = lambda r: D.ELEMENT_WARIANTY.get(r, D.ARKUSZ_WARIANTY.get(next(a.nr for a in ark if r in a.elementy), 'ABC'))

    def szyna(s):
        return s if s in SZYNY else GALEZIE.get(s)

    suma = {w: collections.defaultdict(float) for w in 'ABC'}
    policzone = set()
    for (r, p), s in sorted(piny.items()):
        sz = szyna(s)
        if not sz or r in PRZEJSCIA:
            continue
        # rezystor liczony raz na szynę; układ — raz na pozycję POBORY (VDD i VDDA procesora to dwie pozycje na VDD3_3)
        if r[0] == 'C' or (r[0] == 'R' and (r, sz) in policzone):
            continue
        war = warianty(r)
        if not war:
            continue
        if r[0] == 'R' and not r.startswith('RT'):
            if r in PRZEJSCIA:
                continue
            inne = [x for x in sieci_el[r].values() if x != s]
            if inne and (szyna(inne[0]) or inne[0] in SZYNY):
                continue                         # rezystor między szynami — bez poboru netto
            if inne and all(r2[0] == 'C' or r2 == r for (r2, p2), s2 in piny.items() if s2 == inne[0]):
                continue                         # za rezystorem tylko kondensatory (np. R1202 — ESR wyjścia VDD6)
            wart = el[r]['wartosc']
            m = re.match(r'([\d,]+)\s*(k|M)?Ω', wart.replace('3,32 kΩ [A] / 10,0 kΩ [B] / 30,1 kΩ [C], 1 %', '3,32 kΩ'))
            if not m:
                bledy.append(f'{r}: nie odczytano wartości „{wart}”'); continue
            om = float(m.group(1).replace(',', '.')) * {None: 1, 'k': 1e3, 'M': 1e6}[m.group(2)]
            ma = SZYNY[sz] / om * 1e3
            zr = f'{wart}: {SZYNY[sz]} V / R (drugi koniec na 0 V)'
        else:
            klucz = (r, nazwy.get(r, {}).get(p, ''))
            nazwa_pinu = nazwy.get(r, {}).get(p, '')
            k2 = (r, 'VDDA') if nazwa_pinu.startswith('VDDA') else (r, 'VIO') if nazwa_pinu.startswith('VIO') else r
            if k2 not in POBORY:
                k2 = r
            if k2 not in POBORY:
                bledy.append(f'{r}.{p} ({nazwa_pinu}) na {s}: brak pozycji w POBORY'); continue
            if (k2, sz) in policzone:
                continue
            policzone.add((k2, sz))
            ma, zr = POBORY[k2]
        policzone.add((r, sz))
        for w in war:
            suma[w][sz] += ma[w] if isinstance(ma, dict) else ma
        wiersze.append((sz, r, s, war, max(ma.values()) if isinstance(ma, dict) else ma, zr))

    print('Bilans prądu szyn PMIC — najgorzej (maksima z kart, przydziały oznaczone)')
    for sz in SZYNY:
        print(f'\n{sz} (limit {LIMIT_MA[sz]} mA):')
        for (s_, r, siec, war, ma, zr) in sorted(w for w in wiersze if w[0] == sz):
            if ma >= 0.5:
                print(f'   {r:7s} {siec:10s} [{war:3s}] {ma:7.2f} mA  {zr[:110]}')
        male = sum(w[4] for w in wiersze if w[0] == sz and w[4] < 0.5)
        print(f'   pozostałe < 0,5 mA: {male:.2f} mA (' + str(sum(1 for w in wiersze if w[0] == sz and w[4] < 0.5)) + ' pozycji)')
        for w in 'ABC':
            print(f'   suma {w}: {suma[w][sz]:7.1f} mA  ({suma[w][sz]/LIMIT_MA[sz]:.0%} limitu)')
            if suma[w][sz] > LIMIT_MA[sz]:
                bledy.append(f'{sz} w {w}: {suma[w][sz]:.0f} mA > {LIMIT_MA[sz]} mA')
    print('\nStraty PMIC (najgorzej, VDD6 6,6 V, VBAT 16 V, sprawność przetwornicy 85 %):')
    for w in 'ABC':
        i3, i5, iv, i6 = (suma[w][k] / 1e3 for k in ('VDD3_3', 'VDD5', 'VSOUT1', 'VDD6'))
        p_lin = (6.6 - 3.3) * i3 + (6.6 - 5.0) * i5 + (16 - 5.0) * iv
        p_out6 = 6.6 * (i3 + i5 + i6)
        p_buck = p_out6 * (1 / 0.85 - 1)
        print(f'   {w}: regulatory liniowe {p_lin:.2f} W (VDD3 {(6.6-3.3)*i3:.2f}, VDD5 {(6.6-5.0)*i5:.2f}, VSOUT1 {(16-5.0)*iv:.2f}) + '
              f'przetwornica 6 V {p_buck:.2f} W = {p_lin + p_buck:.2f} W; z akumulatora {(p_out6/0.85/12 + iv)*1e3:.0f} mA przy 12 V, '
              f'{(p_out6/0.85/14 + iv)*1e3:.0f} mA przy 14 V, {(i3 + i5 + i6 + iv)*1e3:.0f} mA poniżej 7 V (przetwornica przewodzi ciągle)')
    przydzialy = sorted({r for (_, r, _, _, _, zr) in wiersze if zr.startswith('PRZYDZIAŁ')})
    print(f'\nPozycje z przydziałem (do potwierdzenia kartą): {", ".join(przydzialy)}')
    for b in bledy:
        print('  ✗ ' + b)
    print('Bilans szyn: OK' if not bledy else f'Bilans szyn: {len(bledy)} błędów')
    return 1 if bledy else 0


if __name__ == '__main__':
    sys.exit(main())
