#!/usr/bin/env python3
"""HMI, arkusz H8: zlacze glowne M12, polaczenie metalowej obudowy z masa, diody serwisowe, pola testowe - najgorsze przypadki.

1. Przydzial stykow J801: arkusz H8 = tabela w produkt.md 8.5 = etykiety arkuszy H1, H6, H7 = styki J8101 w netliscie ECU.
2. Prad i napiecie stykow, sasiedztwo przy wodzie w zlaczu.
3. Obudowa: bez polaczenia, wprost do masy, przez opornik i kondensator - porownanie przy wyladowaniu 8 i 15 kV i roznicy mas.
4. Wolny styk 8 przy wyladowaniu.  5. Diody serwisowe (6, dowolne LED 0603).  6. Pola testowe.
Zrodla: Amphenol LTW M12A-08PMMP rysunek rev. J (2 A, 30 V, okrag 5,5 mm, otwory 1,0 mm); ISO 10605 (330 pF, 8 i 15 kV);
ISO 16750-2 (przesuniecie mas 1 V); Lite-On LTST-C191KGKT (VF <= 2,4 V przy 20 mA, -55...+85 st.C), ROHM SML-D15UW i D13FW s. 15 (VF przy 1 mA); ST DS12288 Rev 6. Pojemnosc pod napieciem: dc_bias.py.
Przeskok w powietrzu: U = 24,22 d + 6,08 pierw(d) kV, d w cm (pole rownomierne, 1 bar) - przy ostrych krawedziach mniej, wiec to gorna granica.
Zalozenia: masa HMI od zlacza do ECU 0,05 om (hmi_wejscie.py); obudowa wobec otoczenia 50 pF; droga sruba-slupek-kondensator 5 nH.
Blad = kod 1 (ok. 2 s).
"""
import csv, math, os, re, sys
TU = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(TU, '..', 'schemat')
sys.path[:0] = [TU, os.path.join(S, 'hmi'), os.path.join(S, 'lib')]
import matplotlib; matplotlib.use('Agg')
from arkusz_h8_zlacze import DIODY, POLA, STYKI
from dc_bias import P90, V1206, zachowana

I_HMI, I_STYK, U_STYK = 0.29, 2.0, 30.0          # A ciagle przy 12 V (produkt.md 8.4); karta zlacza
V_DOL, V_GORA = 3.022, 3.278                     # szyna logiki (hmi_szyny.py)
VB_CIAGLE, VB_ZRZUT = 18.0, 36.0
bledy = []


def ocen(co, war, opis):
    print(f'   {"OK   " if war else "BLAD "} {co}: {opis}')
    if not war:
        bledy.append(co)


def przeskok(mm):
    """Napiecie przeskoku w powietrzu [kV] dla przerwy mm - gorna granica."""
    d = mm / 10
    return 24.22 * d + 6.08 * math.sqrt(d)


print('1. Przydzial stykow J801')
md = open(os.path.join(TU, '..', 'produkt.md'), encoding='utf-8').read()
md = md[md.index('### 8.5 Złącza HMI'):]
tab = {m[0]: m[1:] for m in re.findall(r'^\| (\d) \| (\w+) \| ([^|]+) \| ([^|]+) \|', md[md.index('**Przydział styków'):], re.M)}
OPIS = {'1': '+12 V HMI', '2': 'masa HMI', '3': 'CAN H', '4': 'CAN L', '5': 'masa przycisków', '6': 'drabinka przycisków', '7': 'podświetlenie przycisków', '8': 'wolny'}
ocen('kolory i obwody jak w produkt.md 8.5', len(tab) == 8 and all(tab[n][0] == kol and tab[n][1].startswith(OPIS[n]) for n, kol, *_ in STYKI), f'{len(tab)} stykow')
with open(os.path.join(S, 'wynik', 'ECU-netlista.csv'), encoding='utf-8-sig') as f:
    ecu = {w['pin']: w['siec'] for w in csv.DictReader(f, delimiter=';') if w['element'] == 'J8101'}
zle = [(n, siec, ecu.get(p)) for n, _, _, siec, _, p in STYKI if p and ecu.get(p) != siec]
ocen('druga strona przewodu w ECU (J8101)', not zle, ', '.join(f'{n}-{p} {siec}' for n, _, _, siec, _, p in STYKI if p) if not zle else str(zle))
etyk = {}
for plik in sorted(os.listdir(os.path.join(S, 'hmi'))):
    if plik.startswith('arkusz_h') and 'h8' not in plik:
        for siec, n in re.findall(r"'(\w+)', 'H8[^']*?styk (\d)", open(os.path.join(S, 'hmi', plik), encoding='utf-8').read()):
            etyk[siec] = n
moje = {siec: n for n, _, _, siec, *_ in STYKI if siec not in ('GND', 'NC')}
ocen('etykiety na arkuszach H1, H6, H7', etyk == moje, ', '.join(f'{k} styk {v}' for k, v in sorted(etyk.items(), key=lambda x: x[1])))

print('\n2. Styki')
ocen('prad styku 1 i 2', I_HMI < I_STYK / 2, f'najwyzej {I_HMI} A wobec {I_STYK:g} A; po zwarciu F5401 rozlacza od 1,5 A')
ocen('napiecie', VB_CIAGLE < U_STYK, f'{VB_CIAGLE:g} V ciagle wobec {U_STYK:g} V')
okrag = [next(s for s in STYKI if s[0] == str(i))[3] for i in range(1, 8)]
sas = {n: {okrag[(i - 1) % 7], okrag[(i + 1) % 7]} for i, n in enumerate(okrag)}
ocen('woda w zlaczu: sasiedzi +12 V', not sas['HMI_PWR'] & {'CANH', 'CANL', 'KEY_LADDER'}, ' i '.join(sorted(sas['HMI_PWR'])) + ' (styk 8 w srodku wolny)')

print('\n3. Metalowa obudowa: trzy sposoby')
C_ESD, C_OB, R_M, L_DR = 330e-12, 50e-12, 0.05, 5e-9
C, R, U_C = 1.0, 1e6, 50.0                      # C801 uF, R801 om, V


def esd(c_uf, kv, u0=0.0):
    """Napiecie na C801 po wyladowaniu: ladunek 330 pF, pojemnosc X7R maleje z napieciem, -10 % tolerancji i -15 % temperatury."""
    q, u, du = C_ESD * kv * 1000, u0, 0.01
    while q > 0 and u < 1000:
        q -= (c_uf * 1e-6 * 0.765 * zachowana(u, c_uf, V1206, P90) + C_ESD) * du; u += du
    return u


u_bez = 8.0 * C_ESD / (C_ESD + C_OB)
print(f'         a) bez polaczenia: po wyladowaniu 8 kV obudowa ma {u_bez:.1f} kV, a przerwa 1 mm trzyma najwyzej {przeskok(1):.1f} kV - iskra skacze na plytke')
i_prosto = 1.0 / R_M
print(f'         b) wprost do masy: roznica mas 1 V (ISO 16750-2) pcha {i_prosto:.0f} A przewodem HMI; styk (2 A) przekroczony juz od {I_STYK*R_M:.1f} V')
u8, u15 = esd(C, 8), esd(C, 15)
print('         c) kondensator i opornik:')
ocen('wyladowanie 8 kV', u8 < U_C / 2, f'obudowa {u8:.1f} V wobec {U_C:g} V kondensatora; 100 nF daloby {esd(0.1, 8):.0f} V, a przy 15 kV {esd(0.1, 15):.0f} V')
ocen('wyladowanie 15 kV', u15 < U_C / 2, f'{u15:.1f} V')
uk = {w[0]: (float(w[1]), float(w[2])) for w in (l.split() for l in open(os.path.join(TU, '..', 'pcb', 'narzedzia', 'hmi', 'uklad_hmi.txt'), encoding='utf-8')) if w}
dl_m = math.dist(uk['H801'], uk['C801']) - 3.5                                  # mm miedzi od podkladki O7 do srodka C801
l_m = lambda szer: 0.4e-9 * math.pi / (szer / 0.2 + 1.393 + 0.667 * math.log(szer / 0.2 + 1.444)) * dl_m   # H: pasek nad masa In2, laminat 0,2 mm (Hammerstad)
u_l = (L_DR + l_m(3.0)) * 30 / 0.8e-9
ocen('pierwsza nanosekunda', u_l / 1000 < przeskok(0.3), f'30 A w 0,8 ns na 5 nH i {dl_m:.1f} mm miedzi szerokiej na 3 mm ({l_m(3.0)*1e9:.1f} nH): {u_l:.0f} V, przy sciezce 0,5 mm {(L_DR + l_m(0.5)) * 30 / 0.8e-9:.0f} V; przerwa 0,3 mm trzyma do {przeskok(0.3):.1f} kV')
tau = R * C * 1e-6
u = 0.0
for _ in range(10):
    u_max = esd(C, 15, u); u = u_max * math.exp(-1.0 / tau)
ocen('10 wyladowan 15 kV co 1 s', u_max < U_C / 2, f'najwyzej {u_max:.1f} V (stala czasu {tau:.1f} s); bez opornika napiecie roslo by po kazdym: 10 x {u15:.1f} V')
ocen('roznica mas 1 V i obudowa dotykajaca +12 V', VB_ZRZUT / R < 1e-4, f'{1/R*1e6:.0f} uA i {VB_ZRZUT/R*1e6:.0f} uA; kondensator trzyma {VB_ZRZUT:g} V')
ocen('peknieta para', True, 'zwarty C801 = obudowa wprost do masy, przerwany = jak bez polaczenia; zaden nie zatrzymuje HMI')

print('\n4. Wolny styk 8 przy wyladowaniu')
przerwa = 5.5 / 2 - 1.6
ocen('iskra idzie na sasiada, nie w glab plytki', przeskok(przerwa) < 8 and przerwa < 2, f'przerwa miedzy polami {przerwa:.2f} mm trzyma do {przeskok(przerwa):.1f} kV; wszystkie styki 1-7 maja mase, kondensator albo diode ochronna')
OCHRONA = {'HMI_PWR': 'C101', 'GND': 'masa', 'CANH': 'D601', 'CANL': 'D601', 'KEY_LADDER': 'C701', 'KEY_LED_OUT': 'C708'}
with open(os.path.join(S, 'wynik', 'HMI-netlista.csv'), encoding='utf-8-sig') as f:
    hmi = {(w['siec'], w['element']) for w in csv.DictReader(f, delimiter=';')}
ocen('ochrona kazdego styku jest na schemacie', all(s == 'GND' or (s, OCHRONA[s]) in hmi for s in okrag), ', '.join(f'{s} {o}' for s, o in OCHRONA.items()))

print('\n5. Diody serwisowe D801-D806: dowolna LED 0603, VF 1,7-2,2 V przy ok. 1 mA (zielona, zolta, pomaranczowa, czerwona)')
VF, V5 = (1.70, 2.20), (4.90, 5.10)
razem = {'LOG': 0.0, 'V5': 0.0}
for d, _, napis, _, _, siec, *_ in DIODY:
    (lo, hi), r_, szyna = (V5, 2200, 'V5') if siec == 'VDD5_CAN' else ((V_DOL - (0.1 if siec.startswith('LED_') else 0), V_GORA), 1000, 'LOG')
    i_min, i_max, i_zw = (lo - VF[1]) / (r_ * 1.01), (hi - VF[0]) / (r_ * 0.99), hi / (r_ * 0.99)
    razem[szyna] += i_max
    ocen(f'{d} {napis}', i_min > 0.4e-3 and i_zw < 8e-3, f'{i_min*1e3:.2f}-{i_max*1e3:.2f} mA, po zwarciu diody {i_zw*1e3:.1f} mA (pin daje 8 mA)')
i12 = razem['LOG'] * 3.15 / 0.85 / 12 + razem['V5']
ocen('razem', i12 < 5e-3, f'{razem["LOG"]*1e3:.1f} mA z 3,15 V i {razem["V5"]*1e3:.1f} mA z 5 V = najwyzej {i12*1e3:.1f} mA z 12 V; w uspieniu 0, bo obie szyny sa wylaczone')
i_nb = (V_DOL - 0.1 - 2.9) / 1010
ocen('niebieska albo biala (ok. 2,6-2,9 V) tylko na D802', i_nb < 0.4e-3, f'z 3,15 V w najgorszym razie {max(0, i_nb)*1e3:.2f} mA - moze nie swiecic; z 5 V {(V5[0]-2.9)/2222*1e3:.1f} mA')

piny = dict(re.findall(r"^    \('(LED_\w+)', '(P[A-G]\d+)'", open(os.path.join(TU, 'piny_hmi.py'), encoding='utf-8').read(), re.M))
ocen('piny procesora jak w piny_hmi.py', all(piny.get(x[5]) == x[6].split()[1] for x in DIODY if x[5].startswith('LED_')) and len(piny) == 4, ', '.join(f'{k} {v}' for k, v in piny.items()))

print('\n6. Pola testowe')
ocen('kazde pole ma siec i opis po angielsku', len({p[0] for p in POLA}) == len(POLA) and all(re.fullmatch(r'[A-Z0-9_]+', p[2]) for p in POLA), ', '.join(f'{p[0]} {p[2]}' for p in POLA))
ocen('bez pol na szybkich liniach', all(s in ('GND', 'VBAT_HMI', 'VDD3_15', 'VDD5_CAN', 'PWR_EN', 'DBG_TX', 'DBG_RX') for _, s, *_ in POLA), 'szyny, wlaczanie i port szeregowy')

print('\nWynik: ' + ('wszystko w granicach' if not bledy else 'NIE: ' + '; '.join(bledy)))
sys.exit(1 if bledy else 0)
