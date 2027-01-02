#!/usr/bin/env python3
"""HMI, arkusz H3 - uklad graficzny BT818Q-R, pamiec S25FL256LAGMFM000 i kwarc 12 MHz.

Liczy: kondensatory kwarcu i zapas startu wobec ukladu producenta, moc w kwarcu, pojemnosc stabilizatora 1,2 V, poziomy logiczne
procesor <-> BT818Q <-> pamiec przy najnizszej szynie, czasy lacza z procesorem (20 MHz) i z pamiecia (72 MHz), rezystory
podciagajace i sciagajace, zapady szyny przy przelaczaniu linii obrazu, nadzor programu i ukladu graficznego (najdluzszy zamrozony obraz).
Zrodla: Bridgetek BRT_000302 v1.2 (BT817/8: rozdz. 4.1.1, 4.9, tab. 4-23, 6-3...6-5, 6-9, 6-10, rys. 7-1) i BRT_000325 v1.0 (plytka ME817EV,
rys. 4-1, 4-3); Infineon 002-00124 Rev. *L (S25FL256L: rozdz. 3.10, tab. 62-64); ST DS12288 Rev 6 (tab. 45, 54, 55, 108); Abracon ABM8AIG (06-13-19).
Szyna 3,15 V: hmi_szyny.py; pojemnosc pod napieciem: dc_bias.py. Blad = kod 1 (ponizej 1 s).
"""
import math
import sys

from dc_bias import V0805, zachowana
from hmi_szyny import D_OBC, D_REF, D_REZ, D_WE, V_NOM, V_ZAK

STAT = D_REF + D_REZ + D_OBC + D_WE * 6
V_DOL, V_GORA = V_NOM * (1 - STAT) - V_ZAK, V_NOM * (1 + STAT) + V_ZAK
bledy = []


def ocen(opis, ok, tekst):
    print(f'   {"OK  " if ok else "BLAD"}  {opis}: {tekst}')
    if not ok:
        bledy.append(opis)


# --- 1. kwarc 12 MHz ---
W = 2 * math.pi * 12e6
ESR, C0, CL = 100.0, 2e-12, 12e-12            # ABM8AIG: 10-15,999 MHz <= 100 om, C0 <= 2 pF, wersja 12 pF
C_ZEWN, C_PROD = 15e-12, 18e-12               # u nas; uklad producenta (rys. 7-1 i ME817EV): 2 x 18 pF
PIN = (3e-12, 12e-12)                         # pin X1/X2 do 10 pF (tab. 6-9) + 2 pF plytki; najmniej 3 pF

print('1. Kwarc Y301 12 MHz, kondensatory C311 i C312')


def cl(c, p):
    return (c + p) / 2


def gm(c, p):
    return 4 * ESR * W ** 2 * (C0 + cl(c, p)) ** 2 * 1e3      # mA/V


a, b = cl(C_ZEWN, PIN[0]), cl(C_ZEWN, PIN[1])
ocen('obciazenie kwarcu', a < CL < b, f'(15 pF + pin i plytka 3-12 pF) / 2 = {a*1e12:.1f}-{b*1e12:.1f} pF, srodek {(a+b)/2*1e12:.1f} pF wobec 12 pF kwarcu')
odch = max(abs(4e-15 / 2 * (1 / (C0 + x) - 1 / (C0 + CL))) for x in (a, b)) * 1e6
print(f'         wplyw na czestotliwosc: najwyzej {odch:.0f} ppm (pojemnosc ruchoma 4 fF - zalozenie), czyli {odch/1e4:.4f} % odswiezania obrazu - bez znaczenia')
ocen('latwosc startu wobec ukladu producenta', gm(C_ZEWN, PIN[1]) < gm(C_PROD, PIN[1]),
     f'potrzebne wzmocnienie najwyzej {gm(C_ZEWN, PIN[1]):.2f} mA/V, z 18 pF producenta {gm(C_PROD, PIN[1]):.2f} mA/V (ten sam kwarc 100 om); '
     'wzmocnienia ukladu karta nie podaje')


def moc(vpp, c):
    """Moc w kwarcu [uW] przy napieciu miedzyszczytowym vpp na wejsciu X1 i calkowitej pojemnosci c."""
    return (W * c * vpp / (2 * math.sqrt(2))) ** 2 * ESR * 1e6


v_gr = 100 ** 0.5 / moc(1, C_ZEWN + PIN[1]) ** 0.5
print(f'         moc w kwarcu (karta: do 100 uW): 100 uW przy {v_gr:.1f} V na X1; przy pelnym wahaniu {V_GORA:.2f} V byloby {moc(V_GORA, C_ZEWN+PIN[1]):.0f} uW')
r_x2 = 1 / (W * (C_ZEWN + PIN[1]))
print(f'         amplitudy karta nie podaje -> R304 = 0 om przy X2; gdy pomiar na gotowej plytce pokaze wiecej niz {v_gr:.1f} V, wlutowac ok. {r_x2:.0f} om (470 om)')

# --- 2. stabilizator 1,2 V w BT818Q ---
print('\n2. Szyna 1,2 V (stabilizator wewnetrzny, pin 25)')
c_min = 10 * 0.9 * 0.85 * zachowana(1.2, 10, V0805, 0.10)
ocen('pojemnosc przy pinie 25', c_min >= 3.3, f'C301 10 uF 10 V 0805 przy 1,2 V: najmniej {c_min:.1f} uF, karta: >= 3,3 uF (typowo 4,7 albo 10 uF)')

# --- 3. poziomy logiczne ---
print(f'\n3. Poziomy logiczne, szyna {V_DOL:.3f}-{V_GORA:.3f} V (najgorzej przy najnizszej)')
WY = {'procesor': (V_DOL - 0.4, 0.4), 'BT818Q': (V_DOL - 0.5, 0.4), 'pamiec': (V_DOL - 0.2, 0.2)}
WE = {'procesor': (0.7 * V_DOL, 0.3 * V_DOL), 'BT818Q': (2.0, 0.8), 'pamiec': (0.7 * V_DOL, 0.3 * V_DOL)}
for z, do in (('procesor', 'BT818Q'), ('BT818Q', 'procesor'), ('BT818Q', 'pamiec'), ('pamiec', 'BT818Q'), ('procesor', 'pamiec')):
    zh, zl = WY[z][0] - WE[do][0], WE[do][1] - WY[z][1]
    ocen(f'{z} -> {do}', min(zh, zl) >= 0.2, f'zapas {zh:.2f} V w stanie wysokim, {zl:.2f} V w niskim' + (' (FLASH_RST_N)' if (z, do) == ('procesor', 'pamiec') else ''))

# --- 4. lacze z procesorem ---
print('\n4. Lacze procesor <-> BT818Q, Quad-SPI 20 MHz, tryb 0')
T, TL = 50.0, 0.4                             # ns; sciezka do 50 mm
ocen('szybkosc', 20 <= 30, '20 MHz wobec 30 MHz (tab. 4-1; Quad: takze najwyzej polowa zegara ukladu, 72 / 2 = 36 MHz)')
ocen('zapis do ukladu', T / 2 - 1.5 - TL - 3 > 0, f'polowa okresu 25 ns - 1,5 ns (procesor) - {TL} ns (sciezka) - 3 ns (wymagane wyprzedzenie) = {T/2-1.5-TL-3:.1f} ns zapasu')
ocen('odczyt z ukladu', T / 2 - 11 - 2 * TL - 1 > 0, f'25 ns - 11 ns (BT818Q) - {2*TL:.1f} ns (sciezka tam i z powrotem) - 1 ns (procesor) = {T/2-11-2*TL-1:.1f} ns zapasu')

# --- 5. lacze z pamiecia ---
print('\n5. Lacze BT818Q <-> pamiec, Quad 72 MHz (zegar ukladu)')
T2, C_PAM, C_SCIEZKI = 1e3 / 72, 8.0, 2.1      # ns, pF: wejscie pamieci <= 8 pF; sciezka zegara na plytce 16 mm = 2,1 pF (pcb/narzedzia/trasy_przeglad.py)
ocen('zegar pamieci', 72 <= 133, '72 MHz wobec 133 MHz (tab. 64, odczyt Quad)')
print(f'         okres {T2:.1f} ns, pamiec oddaje dane do 6 ns po zboczu przy <= 15 pF; na uklad i sciezki zostaje {T2-6:.1f} ns (odczyt nastepnym takim samym zboczem) albo {T2/2-6:.1f} ns (zboczem przeciwnym)')
print('         ktorym zboczem czyta BT818Q i ile potrzebuje, karta nie podaje; ta sama pamiec jest w ukladzie producenta (rys. 7-1) -> u nas pamiec do 15 mm od BT818Q')
C_CLK = (C_PAM + C_SCIEZKI + 5) * 1e-12        # wlasny pin BT818Q ok. 5 pF (zalozenie)
for st, i in (('DSD1', 5e-3), ('DSD2', 10e-3), ('DSD3', 15e-3)):
    r = 0.5 / i
    s = 0.4 * V_DOL / (r * C_CLK * math.log(0.7 / 0.3)) * 1e-9
    print(f'         zbocze zegara, wyjscie {st} ({i*1e3:.0f} mA): najmniej {s:.2f} V/ns (pamiec: >= 1,0 V/ns do 50 MHz, >= 1,5 V/ns przy 108 MHz)')
    if st == 'DSD2':
        ocen('zegar pamieci ustawiony na 10 mA (PINDRIVE 14h)', s >= 1.5, f'{s:.2f} V/ns')

# --- 6. rezystory ---
print('\n6. Rezystory podciagajace i sciagajace')
R_PD = 10e3 * 1.01
ocen('R301 10 kom w dol na EVE_PD_N', 10e-6 * R_PD < 0.8 / 2, f'uplyw BT818Q do 10 uA: {10e-6*R_PD:.2f} V wobec 0,8 V; stan wysoki kosztuje {V_GORA/10e3*1e3:.2f} mA')
ocen('R305 10 kom w dol na FLASH_RST_N', 2e-6 * R_PD < 0.3 * V_DOL / 2,
     f'podciaganie w pamieci do 2 uA: {2e-6*R_PD:.2f} V wobec {0.3*V_DOL:.2f} V; przez pierwsze 4 us 150 uA = {150e-6*R_PD:.1f} V, ale przez 300 us od wlaczenia pamiec tego pinu nie czyta (uw. 74)')
ocen('czas resetu pamieci', 5e-3 > 100e-6, 'linia niska 5 ms wobec 0,1 ms potrzebnych pamieci; po zwolnieniu gotowa po 150 ns')
ocen('R302 4,7 kom w gore na EVE_INT_N', V_GORA / 4700 < 5e-3, f'{V_GORA/4700*1e3:.2f} mA wobec 5 mA wyjscia; narastanie {2.2*4700*20e-12*1e6:.2f} us')
ocen('R303 10 kom w gore na CS# pamieci', V_DOL - 12e-6 * 10100 > 0.7 * V_DOL, f'uplywy do 12 uA: {V_DOL-12e-6*10100:.2f} V wobec {0.7*V_DOL:.2f} V')

# --- 7. zapady szyny ---
print('\n7. Kondensatory 100 nF przy pinach zasilania')
q = 24 * 20e-12 * V_GORA
ocen('24 linie obrazu naraz', q / (100e-9 * 0.7) < 0.1, f'{q*1e9:.1f} nC z jednego 100 nF (70 % pod napieciem i w temperaturze): {q/(100e-9*0.7)*1e3:.0f} mV')

# --- 8. nadzor: ile najdluzej moze swiecic zamrozony obraz (HMI-SYS-001, HMI-SYS-003, firmware.md J.3) ---
print('\n8. Zamrozony obraz po zawieszeniu programu albo ukladu graficznego')
LSI = (29.5e3, 34e3)                            # DS12288 tab. 45, caly zakres napiecia i temperatury
WDG, GASNIE = 250 * 32, 7e-3                    # licznik 250 przy podziale przez 32; podswietlenie gasnie w 7 ms (arkusz H5)
t_min, t_max = WDG / LSI[1], WDG / LSI[0]
ocen('straznik procesora 250 ms', t_max + GASNIE <= 0.300, f'zadziala po {t_min*1e3:.0f}-{t_max*1e3:.0f} ms, ekran ciemny najpozniej po {(t_max+GASNIE)*1e3:.0f} ms wobec 300 ms (HMI-UI-003)')
ocen('dobry program nie zostanie zresetowany', t_min > 5 * 1 / 60.1, f'najkrotszy czas straznika to {t_min*60.1:.0f} klatek obrazu')
T_LICZ = 50e-3                                  # najgorzej obraz staje tuz po odczycie, w ktorym licznik jeszcze sie zmienil: trzy okresy
ocen('uklad graficzny: dwa kolejne odczyty licznika klatek co 50 ms bez zmiany', 3 * T_LICZ + GASNIE <= 0.300, f'ekran ciemny najpozniej po {(3*T_LICZ+GASNIE)*1e3:.0f} ms; miedzy odczytami przybywa normalnie {T_LICZ*60.1:.0f} klatki')

print()
print('BLAD: ' + '; '.join(bledy) if bledy else 'OK - wartosci arkusza H3 policzone')
sys.exit(1 if bledy else 0)
