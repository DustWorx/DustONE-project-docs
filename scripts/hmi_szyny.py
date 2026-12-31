#!/usr/bin/env python3
"""HMI: drzewo zasilania plytki z BT818Q-R i panelem RVT35HITNWC00-B (O-082) - napiecie szyny logiki,
porownanie ukladow przetwornic i pobor z ECU wobec bezpiecznika F5401 (arkusz 5.4).

Pobor "ciagly" = najwieksza srednia z wielu sekund (bezpiecznik PTC reaguje na nagrzanie, nie na szczyt).
Sprawnosci przetwornic sa zalozeniem do czasu doboru ukladow; wtedy wpisac wartosci z kart.
Kod wyjscia 1, gdy wybrany uklad przekracza granice.
"""
import sys

bledy = []
VLOG = 3.15
F_CPU = 80        # MHz; ekran wzorcowy zajmuje <= 4 % procesora przy 170 MHz (budzet_wykonalnosci.py), czyli <= 9 % przy 80 MHz

# (nazwa, szyna, mA typowo, mA ciagle najwyzej, zrodlo)
ODBIORY = [
    (f'STM32G483VET6, {F_CPU} MHz', 'LOG', 21, 45, 'ST DS12288 Rev 6 tab. 22, 80 MHz: 14 mA typ., <= 25 mA (85 st.C), <= 30 mA (105 st.C); peryferia 7 / 15 mA - PRZYDZIAL (tab. 35: wszystkie 30 mA)'),
    ('BT818Q-R rdzen (VCC)', 'LOG', 30, 45, 'BRT_000302 tab. 6-3: 30 mA typ.; najwiekszej karta nie podaje - PRZYDZIAL x 1,5'),
    ('BT818Q-R wyjscia do panelu', 'LOG', 5, 10, '24 linie po 3 / 6 MHz i zegar 12 MHz, 20 pF, 3,15 V: C*U*f'),
    ('pamiec flash 32 MB', 'LOG', 5, 25, 'odczyt poczwornym laczem <= 25 mA - PRZYDZIAL do doboru numeru'),
    ('panel: logika i sterownik ILI9488', 'LOG', 20, 40, 'karta Riverdi Rev 1.2 nie podaje pradu VCI - PRZYDZIAL, zmierzyc'),
    ('czujniki temperatury i swiatla', 'LOG', 0.5, 1, 'PRZYDZIAL'),
    ('TJA1043 VIO, dzielniki, dioda serwisowa', 'LOG', 2, 4, 'NXP TJA1043 IIO <= 0,5 mA + PRZYDZIAL'),
    ('TJA1043 VCC', 'V5', 12, 23, 'NXP: 9 mA recesywnie, 65 mA dominujaco; HMI nadaje <= 10 % / 25 % czasu'),
    ('LED przyciskow', 'VBAT', 10, 20, 'PRZYDZIAL: 4 diody, przez zabezpieczone wyjscie'),
]
P_LED = (14.0 * 0.080, 17.0 * 0.080)       # W, karta panelu: VF 14,0 typ., 17,0 najwyzej; prad 80 mA


def szyna(s, k):
    return sum(o[2 + k] for o in ODBIORY if o[1] == s)


print('1. Napiecie wspolnej szyny logiki (procesor, BT818Q, flash, panel, czujniki)')
D_REF, D_REZ, V_ZAK = 0.015, 0.0015, 0.050
dol, gora = VLOG * (1 - D_REF - D_REZ) - V_ZAK, VLOG * (1 + D_REF + D_REZ) + V_ZAK
print(f'  {VLOG} V, napiecie odniesienia +-1,5 %, dzielnik 0,1 %, skoki i tetnienia +-50 mV: {dol:.3f}...{gora:.3f} V')
for opis, ok, zapas in (
        ('BT818Q VCC/VCCIO >= 3,0 V', dol >= 3.0, dol - 3.0),
        ('panel VCI <= 3,3 V (powyzej uszkodzenie)', gora <= 3.3, 3.3 - gora)):
    print(f'  {opis:46s} zapas {zapas*1e3:4.0f} mV  {"OK" if ok else "BLAD"}')
    if not ok:
        bledy.append(opis)
voh, vih = dol - 0.5, 0.7 * dol
print(f'  poziomy BT818Q -> panel: VOH >= {voh:.2f} V wobec VIH {vih:.2f} V, zapas {1e3*(voh-vih):.0f} mV  {"OK" if voh > vih else "BLAD"}')
print('  jedna szyna = wejscie panelu nigdy nie jest wyzej niz jego zasilanie (karta: VCI + 0,3 V)')

print('\n2. Odbiory')
for o in ODBIORY:
    print(f'  {o[0]:42s}{o[1]:5s}{o[2]:6.1f}{o[3]:7.1f} mA   {o[4]}')
print(f'  {"podswietlenie 80 mA":42s}{"LED":5s}{P_LED[0]:6.2f}{P_LED[1]:7.2f} W')
print(f'  szyna {VLOG} V: {szyna("LOG",0):.0f} mA typowo, {szyna("LOG",1):.0f} mA ciagle najwyzej; '
      f'5 V: {szyna("V5",0):.0f} / {szyna("V5",1):.0f} mA (szczyt 65 mA)')


def pobor(uklad, vb, k):
    """Moc pobierana z 12 V [W]; k = 0 typowo, 1 najwyzej."""
    plog, i5, pled = szyna('LOG', k) / 1e3 * VLOG, szyna('V5', k) / 1e3, P_LED[k]
    b12, b5, led = ((0.88, 0.90, 0.85), (0.85, 0.87, 0.80))[k]
    if uklad == 'A':      # 12 -> 5 V, z 5 V: 3,15 V i podwyzszajaca dla podswietlenia
        p = (plog / b5 + i5 * 5 + pled / led) / b12
    elif uklad == 'B':    # 12 -> 3,15 V; 5 V liniowo; podswietlenie wprost z 12 V
        p = plog / (b12 - 0.02) + i5 * vb + pled / led
    else:                 # C: 12 -> 5 V -> 3,15 V; podswietlenie wprost z 12 V
        p = (plog / b5 + i5 * 5) / b12 + pled / led
    return p + szyna('VBAT', k) / 1e3 * vb + 0.02 * vb / 12     # ochrona wejscia


UKLADY = {
    'A': '12 -> 5 V, z 5 V szyna 3,15 V i podswietlenie',
    'B': '12 -> 3,15 V, 5 V z malego stabilizatora, podswietlenie wprost z 12 V',
    'C': '12 -> 5 V -> 3,15 V, podswietlenie wprost z 12 V',
}
print('\n3. Pobor z ECU')
for u, opis in UKLADY.items():
    t, m = pobor(u, 12, 0), pobor(u, 12, 1)
    print(f'  {u}: {opis:72s} typowo {t:4.2f} W = {t/12*1e3:3.0f} mA, ciagle najwyzej {m:4.2f} W = {m/12*1e3:3.0f} mA')


def trzyma(t):
    pkt = ((23, 0.50), (70, 0.29), (82, 0.24), (85, 0.2275))      # Bourns MF-SM050-2; 85 st.C - przedluzenie prostej
    for (t0, i0), (t1, i1) in zip(pkt, pkt[1:]):
        if t <= t1:
            return i0 + (i1 - i0) * (t - t0) / (t1 - t0)
    return pkt[-1][1]


WYBRANY = 'B'
R_ECU, P_ECU_STOP = 7.0, 1.86      # K/W i W: plyta ECU -> otoczenie (ostroznie), ECU bez iskier (blok_cdi.py p. 7)
T_STOP = 50 + R_ECU * P_ECU_STOP
PUNKTY = [
    ('jazda, 10 000 obr/min bez przerwy, 50 st.C (akumulator ladowany)', 83, 13.5),
    ('zaraz po zgaszeniu goracego silnika', 83, 12.6),
    ('dlugi postoj ze zgaszonym silnikiem, 50 st.C', T_STOP, 12.0),
    ('dlugi postoj, slaby akumulator, 50 st.C', T_STOP, 11.0),
    ('dlugi postoj, 23 st.C, akumulator prawie pusty', 23, 9.0),
]
print(f'\n4. Bezpiecznik F5401 w ECU, uklad {WYBRANY}, pobor ciagly najwyzszy')
for opis, t, vb in PUNKTY:
    i, tr = pobor(WYBRANY, vb, 1) / vb, trzyma(t)
    print(f'  {opis:66s}{t:4.0f} st.C {vb:5.1f} V: {i*1e3:4.0f} mA wobec {tr*1e3:4.0f} mA  {"OK" if i <= tr else "BLAD"}')
    if i > tr:
        bledy.append(f'{opis}: {i*1e3:.0f} mA > {tr*1e3:.0f} mA')
print(f'  stabilizator 5 V: ciagle {0.023*(14.4-5):.2f} W przy 14,4 V, w szczycie nadawania {0.065*(16-5):.2f} W przy 16 V')
print('\nBLAD: ' + '; '.join(bledy) if bledy else f'\nOK - uklad {WYBRANY} miesci sie w granicach')
sys.exit(1 if bledy else 0)
