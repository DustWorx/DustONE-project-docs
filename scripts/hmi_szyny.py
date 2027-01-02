#!/usr/bin/env python3
"""HMI: drzewo zasilania plytki z BT818Q-R i panelem RVT35HITNWC00-B (O-082) - napiecie szyny logiki,
porownanie ukladow przetwornic i pobor z ECU wobec bezpiecznika F5401 (arkusz 5.4).

Pobor "ciagly" = najwieksza srednia z wielu sekund (bezpiecznik PTC reaguje na nagrzanie, nie na szczyt).
Uklad B (wybrany przez Pawla 31.12.2026) liczony z danych kart: MCP16331T-E/CH (szyna logiki), TLS810D1EJV50 (5 V), TLD5097EP z DMN10H220LQ
w ukladzie SEPIC (podswietlenie); sprawnosci ukladow A i C to zalozenia do porownania.
Kod wyjscia 1, gdy wybrany uklad przekracza granice.
"""
import sys

from podswietlenie import L_LED, R_FB, VD, sepic

bledy = []
VLOG = 3.15
F_CPU = 80        # MHz; ekran wzorcowy zajmuje <= 4 % procesora przy 170 MHz (budzet_wykonalnosci.py), czyli <= 9 % przy 80 MHz

# (nazwa, szyna, mA typowo, mA ciagle najwyzej, zrodlo)
ODBIORY = [
    (f'STM32G474VET3, {F_CPU} MHz', 'LOG', 21, 45, 'ST DS12288 Rev 6 tab. 22, 80 MHz: 14 mA typ., <= 25 mA (85 st.C), <= 30 mA (105 st.C); peryferia 7 / 15 mA - PRZYDZIAL (tab. 35: wszystkie 30 mA)'),
    ('BT818Q-R rdzen (VCC)', 'LOG', 30, 45, 'BRT_000302 tab. 6-3: 30 mA typ.; najwiekszej karta nie podaje - PRZYDZIAL x 1,5'),
    ('BT818Q-R wyjscia do panelu', 'LOG', 5, 10, '24 linie po 3 / 6 MHz i zegar 12 MHz, 20 pF, 3,15 V: C*U*f'),
    ('pamiec flash S25FL256L', 'LOG', 5, 25, 'Infineon 002-00124 tab. 60: odczyt poczworny 108 MHz 25 mA typ., 35 mA najwyzej, tylko w czasie ladowania obrazow; srednia - PRZYDZIAL'),
    ('panel: logika i sterownik ILI9488', 'LOG', 20, 40, 'karta Riverdi Rev 1.2 nie podaje pradu VCI - PRZYDZIAL, zmierzyc'),
    ('czujniki temperatury i swiatla', 'LOG', 0.5, 1, 'PRZYDZIAL'),
    ('TJA1043 VIO, dzielniki', 'LOG', 1, 3, 'NXP TJA1043 IIO <= 0,5 mA + PRZYDZIAL'),
    ('5 diod serwisowych z 3,15 V', 'LOG', 4, 8, 'hmi_zlacze.py p. 5: najwyzej 1,6 mA na diode; typowo ERR zgaszona, RUN i CAN migaja'),
    ('wzmacniacz glosniczka TPA2005D1', 'LOG', 0, 76, 'hmi_dzwiek.py p. 3: cisza <= 2 uA, ton 2 kHz pelna glosnosc 36 mA, najgorszy prostokat bez przerwy 76 mA'),
    ('TJA1043 VCC', 'V5', 12, 23, 'NXP: 9 mA recesywnie, 65 mA dominujaco; HMI nadaje <= 10 % / 25 % czasu'),
    ('dioda serwisowa 5V', 'V5', 1.4, 1.6, 'hmi_zlacze.py p. 5'),
    ('LED przyciskow (U702) i dzielniki', 'VBAT', 42, 48, 'TLD1114-1EP: 40 mA typ., 45 mA najwyzej + pobor wlasny 1,5 / 3 mA (hmi_przyciski.py p. 4)'),
]
P_LED = (14.0 * 0.080, 17.0 * 0.080)       # W, karta panelu: VF 14,0 typ., 17,0 najwyzej; prad 80 mA


def szyna(s, k):
    return sum(o[2 + k] for o in ODBIORY if o[1] == s)


# MCP16331 (Microchip DS20005308C, tabela DC, -40...+125 st.C): VFB 0,784...0,816 V; wejscie <= 0,1 %/V (pomiar przy 12 V);
# obciazenie <= 0,35 %. Dzielnik 47 k / 16 k, 0,1 % (R102, R103 na arkuszu H1; do 31.12.2026 29,4 k / 10 k - TME 0 szt.).
D_REF, D_REZ, D_OBC, D_WE = 0.02, 0.0015, 0.0035, 0.001
V_NOM = 0.8 * (1 + 47 / 16)
V_ZAK = 0.030                      # skok pradu 0,1 A i tetnienia przy najmniejszej pojemnosci wyjscia: hmi_wejscie.py p. 2


def buck(vb, i):
    """Straty MCP16331 [W]: klucz 0,6 om, przelaczanie 500 kHz, dioda Schottky, dlawik 15 uH 0,374 om (SRP4020TA-150M), wlasny pobor."""
    d = (V_NOM + 0.45) / (vb - 0.6 * i + 0.45)
    return i * i * 0.6 * d + 0.5 * vb * i * 40e-9 * 500e3 + 0.45 * i * (1 - d) + i * i * 0.374 + 0.0017 * vb


def pobor(uklad, vb, k):
    """Moc pobierana z 12 V [W]; k = 0 typowo, 1 najwyzej."""
    plog, i5, pled = szyna('LOG', k) / 1e3 * VLOG, szyna('V5', k) / 1e3, P_LED[k]
    b12, b5, led = ((0.88, 0.90, 0.85), (0.85, 0.87, 0.80))[k]
    if uklad == 'A':      # 12 -> 5 V, z 5 V: 3,15 V i podwyzszajaca dla podswietlenia
        p = (plog / b5 + i5 * 5 + pled / led) / b12
    elif uklad == 'B':    # 12 -> 3,15 V; 5 V liniowo; podswietlenie wprost z 12 V
        vin = vb - 0.4                                           # dioda PMEG100T20ELP-QX na wejsciu
        p = (plog + buck(vin, szyna('LOG', k) / 1e3)) * vb / vin + i5 * vb + sepic(vin, (14.0, 17.0)[k])[3] * vb / vin
    else:                 # C: 12 -> 5 V -> 3,15 V; podswietlenie wprost z 12 V
        p = (plog / b5 + i5 * 5) / b12 + pled / led
    return p + szyna('VBAT', k) / 1e3 * vb + 0.02 * vb / 12     # ochrona wejscia


UKLADY = {
    'A': '12 -> 5 V, z 5 V szyna 3,15 V i podswietlenie',
    'B': '12 -> 3,15 V, 5 V z malego stabilizatora, podswietlenie wprost z 12 V',
    'C': '12 -> 5 V -> 3,15 V, podswietlenie wprost z 12 V',
}


def trzyma(t):
    pkt = ((23, 0.75), (40, 0.63), (50, 0.57), (60, 0.49), (70, 0.45), (85, 0.36))      # Bourns MF-SM075-2, "Thermal Derating Chart" (decyzja 31.12.2026)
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
SPANIE = [('MCP16331 wylaczony', 10), ('TLS810D1 wylaczony', 1), ('TLD5097EP wylaczony', 10),
          ('TJA1043 w uspieniu', 30), ('przyciski (WAKE)', 10), ('TLD1114 wylaczony', 2), ('tranzystory dzielnikow', 1), ('kondensatory wejsciowe 3 x 10 uF', 1)]      # bez TVS w HMI (decyzja Pawla 31.12.2026); GCJ32EC71H106KA01L: IR >= 50 Mom
ECU_SPI = 134              # produkt.md 6.1, suma od 8.12.2026
HMI_MAX = 100              # przydzial HMI; z granica ECU 150 uA daje dokladnie 250 uA zestawu


def main():
    print('1. Napiecie wspolnej szyny logiki (procesor, BT818Q, flash, panel, czujniki)')
    stat = D_REF + D_REZ + D_OBC + D_WE * 6          # 12 V -> 18 V
    dol, gora = V_NOM * (1 - stat) - V_ZAK, V_NOM * (1 + stat) + V_ZAK
    print(f'  {V_NOM:.3f} V, wszystkie odchylki MCP16331 naraz +-{stat*100:.1f} %, skoki i tetnienia +-{V_ZAK*1e3:.0f} mV: {dol:.3f}...{gora:.3f} V')
    print(f'  dla porownania BD9P105EFV-C (VFB +-1,5 %): {V_NOM*(1-0.0165)-V_ZAK:.3f}...{V_NOM*(1+0.0165)+V_ZAK:.3f} V')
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

    print('\n3. Pobor z ECU')
    for u, opis in UKLADY.items():
        t, m = pobor(u, 12, 0), pobor(u, 12, 1)
        print(f'  {u}: {opis:72s} typowo {t:4.2f} W = {t/12*1e3:3.0f} mA, ciagle najwyzej {m:4.2f} W = {m/12*1e3:3.0f} mA')

    swieci, led = pobor(WYBRANY, 12, 0) / 12, sepic(12, 14.0)[3] / 12
    print(f'  po wygaszeniu ekranu (3 min): {(swieci-led)*1e3:.0f} zamiast {swieci*1e3:.0f} mA; 30 min czuwania po zgaszeniu silnika: '
          f'{(swieci*3+(swieci-led)*27)/60*1e3:.0f} zamiast {swieci*30/60*1e3:.0f} mAh')

    print(f'\n4. Bezpiecznik F5401 w ECU, uklad {WYBRANY}, pobor ciagly najwyzszy')
    for opis, t, vb in PUNKTY:
        i, tr = pobor(WYBRANY, vb, 1) / vb, trzyma(t)
        print(f'  {opis:66s}{t:4.0f} st.C {vb:5.1f} V: {i*1e3:4.0f} mA wobec {tr*1e3:4.0f} mA  {"OK" if i <= tr else "BLAD"}')
        if i > tr:
            bledy.append(f'{opis}: {i*1e3:.0f} mA > {tr*1e3:.0f} mA')
    print(f'  stabilizator 5 V: ciagle {0.023*(14.4-5):.2f} W przy 14,4 V, w szczycie nadawania {0.065*(16-5):.2f} W przy 16 V')

    print(f'\n5. Podswietlenie: TLD5097EP w ukladzie SEPIC, dlawik sprzezony 2 x {L_LED*1e6:.0f} uH, klucz DMN10H220LQ (100 V) - prady, stabilnosc i start: podswietlenie.py')
    for vin in (7, 9, 12, 14.4, 18, 35.5):
        d, sz, vds, p = sepic(vin, 17.0)
        p2 = sepic(vin, 14.0)[3]
        print(f'  wejscie {vin:4.1f} V: wypelnienie {d*100:3.0f} %, szczyt pradu {sz:4.2f} A, na kluczu {vds:4.1f} V, '
              f'sprawnosc {14*0.08/p2*100:3.0f} % (diody 14 V) / {17*0.08/p*100:3.0f} % (17 V)  {"OK" if vds < 80 else "BLAD"}')
        if vds >= 80:
            bledy.append(f'SEPIC przy {vin} V')
    print(f'  prad diod {300/R_FB:.0f} mA +-5 %; gdyby uzyc TPS61193: przy impulsie 35,5 V na jego kluczu {35.5+17.3+VD:.0f} V wobec 50 V z karty - odpada')

    print('\n6. Uspienie (najwyzsze wartosci z kart, <= 105 st.C)')
    hmi = sum(v for _, v in SPANIE)
    print('  ' + ', '.join(f'{n} {v}' for n, v in SPANIE) + f' uA: razem HMI {hmi} uA')
    print(f'  HMI {hmi} uA wobec przydzialu {HMI_MAX} uA; ECU {ECU_SPI} uA + HMI {hmi} uA = {ECU_SPI+hmi} uA wobec 250 uA (SYS-PWR-002)  {"OK" if hmi <= HMI_MAX and ECU_SPI+hmi <= 250 else "BLAD"}')
    if hmi > HMI_MAX or ECU_SPI + hmi > 250:
        bledy.append('uspienie')

    print('\nBLAD: ' + '; '.join(bledy) if bledy else f'\nOK - uklad {WYBRANY} miesci sie w granicach')
    return 1 if bledy else 0


if __name__ == '__main__':
    sys.exit(main())
