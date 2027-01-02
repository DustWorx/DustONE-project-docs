#!/usr/bin/env python3
"""HMI, arkusz H1 - wejscie 12 V, przetwornica 3,15 V (MCP16331) i stabilizator 5 V (TLS810D1EJV50).

Uklad: styk 1 zlacza (HMI_PWR) - C101 - dioda D101 - VBAT_HMI: 2 x 10 uF przy przetwornicy, 1 x 10 uF przy podswietleniu (H5).
Zrodla: Microchip DS20005308C (tab. DC, 5-1, 5-2, rys. 2-13, 2-28, rozdz. 4.2.3, 4.2.4, 5.7, 5.8); Infineon TLS810D1EJV50 rev. 1.1
(P_5.1.x, P_5.3.x, RthJA 71 K/W przy 300 mm2); Infineon TLD5097EP rev. 1.00 (EN); NXP TJA1043 Rev. 7.0 (INH); Nexperia PMEG100T20ELP-Q
(19.07.2024, tab. 7); Diodes BAT46WQ DS38295 Rev. 3-2; Bourns SRP4020TA; ochrona_wejscia.py (TVS i zaklocenia po stronie ECU).
Zalozenia: przewod HMI 2 uH i 0,05-0,10 om; pojemnosc pod napieciem z dc_bias.py. Blad = kod 1 (ok. 5 s).
"""
import math
import sys

from dc_bias import V0805, V1206, V1210, zachowana
from hmi_szyny import V_NOM, buck, szyna
from ochrona_wejscia import IPP, RD, VBR_MAX, VBR_MIN, VC_IPP, VF0_25, impuls

bledy = []


def ocen(opis, ok, tekst):
    print(f'   {"OK  " if ok else "BLAD"}  {opis}: {tekst}')
    if not ok:
        bledy.append(opis)


# --- 1. dzielnik ---
R_G, R_D, D_R = 47.0, 16.0, 0.0015          # kom; 0,1 % i 25 ppm/K w obu
print('1. Dzielnik R102 / R103 - napiecie szyny logiki')
v = 0.8 * (1 + R_G / R_D)
ocen('napiecie nominalne', abs(v - V_NOM) < 1e-6 and 3.124 <= v <= 3.175,
     f'0,8 V x (1 + {R_G:.0f} / {R_D:.0f}) = {v:.3f} V; okno 3,124-3,175 V, zeby po wszystkich odchylkach zostac miedzy 3,0 a 3,3 V (hmi_szyny.py p. 1)')
v1 = [0.8 * (1 + R_G * (1 + s) / (R_D * (1 - s))) for s in (-0.01, 0.01)]
print(f'         rezystory 1 % zamiast 0,1 %: sam dzielnik dalby {v1[0]:.3f}-{v1[1]:.3f} V - poza oknem')

# --- 2. dlawik i kondensatory wyjscia ---
print('\n2. Dlawik L101 i kondensatory wyjsciowe')
I_MAX, I_START = szyna('LOG', 1) / 1e3, 1.3
L_N, VD = 15e-6, 0.45
print(f'         nachylenie K = {V_NOM / 15:.2f} V/uH (karta: 0,22 przy 3,3 V i 15 uH)')
naj = 0
for vin in (6.6, 12.0, 14.0, 18.0, 35.0):
    l, f = L_N * 0.8, 425e3
    d = (V_NOM + VD) / (vin - 0.6 * I_MAX + VD)
    di = (V_NOM + VD) * (1 - d) / l / f
    naj = max(naj, di)
    print(f'         {vin:4.1f} V: wypelnienie {d*100:3.0f} %, tetnienie pradu {di*1e3:3.0f} mA, szczyt {1e3*(I_MAX + di/2):3.0f} mA (L -20 %, 425 kHz)')
ocen('nasycenie dlawika', 1.9 > 1.3 * I_START, f'1,9 A wobec ograniczenia pradu w przetwornicy {I_START} A typ. (karta nie podaje najwyzszego)')
N_CO = 4
c_typ, c_min = N_CO * 10 * zachowana(V_NOM, 10, V0805), N_CO * 10 * 0.9 * 0.85 * zachowana(V_NOM, 10, V0805, 0.10)
ocen('pojemnosc na wyjsciu', c_min >= 20, f'{N_CO} x 10 uF 10 V 0805: typowo {c_typ:.0f} uF, najmniej {c_min:.0f} uF; karta: >= 20 uF')
C_SZYNA = 75.7                                  # uF nominalnie na calej szynie 3,15 V: 53,6 (schemat/generuj.py hmi) i 22,1 za R907 przy wzmacniaczu glosniczka
i_lad = C_SZYNA * 1.1e-6 * 0.9 * V_NOM / 600e-6
ocen('rozruch calej szyny', i_lad + I_MAX < I_START / 1.5, f'{C_SZYNA:g} uF +10 % laduje sie w 600 us (karta, tSS) pradem {i_lad*1e3:.0f} mA; z poborem {1e3*(i_lad+I_MAX):.0f} mA wobec ograniczenia {I_START} A typ.; gornej granicy pojemnosci karta nie podaje (tab. 5-2)')
skok, tet = 0.065 * 0.1 / 0.4 * 20 / c_min, naj / (8 * 425e3 * c_min * 1e-6)
ocen('skok pradu 0,1 A i tetnienia', skok + tet <= 0.030, f'{skok*1e3:.0f} mV (karta rys. 2-28: 65 mV przy skoku 0,4 A i 20 uF) + {tet*1e3:.0f} mV wobec 30 mV z hmi_szyny.py')

# --- 3. zasilanie klucza ---
print('\n3. Zasilanie klucza (kondensator C104 i dioda D103)')
V_KL = {opis: vn * 0.97 - 0.030 - vf + 0.35 for opis, vn, vf in (('u nas: 3,15 V i BAT46WQ', V_NOM, 0.45), ('uklad z karty: 3,3 V i 1N4148', 3.3, 0.855),
                                                                ('3,15 V i 1N4148', V_NOM, 0.855))}
for opis, vb in V_KL.items():
    print(f'         {opis}: najmniej {vb:.2f} V (szyna najnizsza - dioda + D102 0,35)')
u_nas, z_karty, _ = V_KL.values()
ocen('klucz', u_nas >= z_karty + 0.1, f'{u_nas - z_karty:.2f} V lepiej niz uklad zalecany w karcie; karta chce 3,0-5,5 V, przy 2,9 V opor klucza 0,67 zamiast 0,60 om (rys. 2-13)')
ocen('napiecie wsteczne D103', 100 > 1.5 * 35, '100 V z karty wobec 35 V na wejsciu; BAT54 ma tylko 30 V')

# --- 4. wlaczanie ---
print('\n4. Wspolne wlaczanie PWR_EN (wyjscie INH transceivera, R101 do masy)')
R_EN = 22e3
i_sen = 10e-6 + 2e-6 + 0.5e-6
ocen('uspienie', R_EN * i_sen < 0.4, f'{R_EN*i_sen:.2f} V przy {i_sen*1e6:.1f} uA wobec 0,4 V (MCP16331), 0,8 V (TLS810D1, TLD5097EP)')
for vb in (7.0, 12.0):
    u = vb - 0.4
    r_inh = 0.8 / 0.18e-3
    v_en = u * R_EN / (R_EN + r_inh)
    ocen(f'praca przy {vb:g} V', v_en >= 3.0, f'{v_en:.1f} V wobec 3,0 V (TLD5097EP)')
r_obc = 1 / (1 / R_EN + 1 / 1.25e6 + 30e-6 / 16)
ocen('obciazenie INH', r_obc >= 10e3, f'{r_obc/1e3:.0f} kom wobec >= 10 kom (NXP AH1014)')

# --- 5. cieplo ---
print('\n5. Cieplo przy 70 st.C za panelem')
T0 = 70
p_b = buck(14.0, I_MAX)
p_ic = p_b - 0.45 * I_MAX * 0.75 - I_MAX ** 2 * 0.374
ocen('przetwornica U101', T0 + p_ic * 190.5 < 150, f'{p_ic*1e3:.0f} mW x 190,5 K/W: krzem {T0 + p_ic*190.5:.0f} st.C (granica 160)')
i5 = szyna('V5', 1) / 1e3
for opis, i, u in (('stabilizator U102 ciagle, 14,4 V', i5, 14.4), ('stabilizator U102, nadawanie bez przerwy, 16 V', 0.065, 16.0)):
    p = i * (u - 0.4 - 5)
    ocen(opis, T0 + p * 71 < 150, f'{p*1e3:.0f} mW x 71 K/W (pole 300 mm2): krzem {T0 + p*71:.0f} st.C (granica 150)')
ocen('dioda D101', 0.6 * 0.42 * 100 < 60, f'{0.6*0.42*1e3:.0f} mW przy 0,42 A (7 V): ok. {0.6*0.42*100:.0f} K')

# --- 6. zaklocenia na wejsciu ---
print('\n6. Zaklocenia na wejsciu HMI: ochrona ECU + przewod + C101 i 3 x 10 uF')
C1 = 1e-6 * zachowana(14, 1.0, V1206) * 0.9
C2 = 30e-6 * zachowana(14, 10, V1210) * 0.9
GRANICA = 42.0                               # V: TLS810D1 praca; 45 V najwyzsze dla TLS810D1 i TLD5097EP, 50 V kondensatory i MCP16331


def wejscie(em, ri, czas, dt, vbr_ecu, r_w, tvs_hmi=None, u0=13.5, start0=False, poziom=None):
    """em(t) za ri na zacisku ECU z TVS; poziom: narzucone napiecie zacisku. Zwraca najwyzsze HMI_PWR, VBAT_HMI, prad przewodu, prad TVS w HMI."""
    va = u0
    vh, vc, i, t = (0.0, 0.0, 0.0, 0.0) if start0 else (u0, u0 - 0.5, 0.17, 0.0)
    naj = [vh, vc, 0.0, 0.0, vh]
    r_ecu, ca = (VC_IPP - vbr_ecu) / IPP, 1.6e-6
    while t < czas:
        if poziom:
            va = poziom(t)
        else:
            i_t = math.copysign(max(0.0, abs(va) - vbr_ecu) / r_ecu, va)
            va += ((em(t) - va) / ri - i_t - i) / ca * dt
        i += (va - vh - i * r_w) / 2e-6 * dt
        i_d = max(0.0, (vh - vc - VF0_25) / RD)
        i_h = max(0.0, vh - tvs_hmi) / 0.263 if tvs_hmi else 0.0
        vh += (i - i_d - i_h) / C1 * dt
        vc += (i_d - (3.27 / max(vc, 7) if vc > 5 else 0)) / C2 * dt
        naj = [max(naj[0], vh), max(naj[1], vc), max(naj[2], i), max(naj[3], i_h), min(naj[4], vh)]
        t += dt
    return naj


R_W = 0.0161 + 0.23 + 0.05                   # om: Q5401, najmniejszy F5401, przewod i styki
PRZYPADKI = [
    ('wlozenie wtyku przy 14,4 V', dict(em=None, ri=1, czas=150e-6, dt=5e-9, vbr_ecu=VBR_MAX, r_w=R_W, start0=True, poziom=lambda t: 14.4)),
    ('wlozenie wtyku przy 18 V', dict(em=None, ri=1, czas=150e-6, dt=5e-9, vbr_ecu=VBR_MAX, r_w=R_W, start0=True, poziom=lambda t: 18.0)),
    ('impuls 2a (112 V, 2 om, 50 us)', dict(em=impuls(112, 50e-6, 1e-6, 13.5), ri=2.0, czas=300e-6, dt=5e-9, vbr_ecu=VBR_MAX, r_w=R_W)),
    ('utrata akumulatora: 50 V, 0,5 om, 2 polokresy', dict(em=lambda t: max(13.5, 50 * abs(math.sin(2 * math.pi * 640 * t))) if t < 1.6e-3 else 13.5,
                                                             ri=0.5, czas=2e-3, dt=10e-9, vbr_ecu=VBR_MAX, r_w=R_W)),
    ('skok zacisku ECU do 33,8 V w 1 us', dict(em=None, ri=1, czas=150e-6, dt=5e-9, vbr_ecu=VBR_MAX, r_w=R_W, poziom=lambda t: 13.5 + 20.3 * min(t / 1e-6, 1))),
    ('impuls 1 (-150 V, 10 om)', dict(em=impuls(-150, 2e-3, 1e-6, 13.5), ri=10.0, czas=400e-6, dt=5e-9, vbr_ecu=VBR_MAX, r_w=R_W)),
]
wsteczne = 0.0
for opis, k in PRZYPADKI:
    w = wejscie(**k)
    if opis.startswith('impuls 1'):
        wsteczne = 14.4 - w[4]
        ocen(opis, wsteczne < 80 and w[4] > -50, f'HMI_PWR do {w[4]:.0f} V, na D101 wstecznie {wsteczne:.0f} V wobec 100 V')
    else:
        ocen(opis, w[1] < GRANICA and w[0] < 45, f'HMI_PWR <= {w[0]:.1f} V, uklady (VBAT_HMI) <= {w[1]:.1f} V wobec {GRANICA:.0f} V, prad w przewodzie <= {w[2]:.0f} A')
for kv, opis in ((8, 'dotyk 8 kV'), (15, 'przez powietrze 15 kV')):
    dv = 330e-12 * kv * 1e3 / C1
    ocen(f'wyladowanie elektrostatyczne, {opis}, 330 pF', 14.4 + dv < 45, f'C101 podnosi napiecie o {dv:.1f} V: do {14.4 + dv:.0f} V')

print('\n7. Drugi TVS w HMI (taki sam jak w ECU) - porownanie przy utracie akumulatora')
k = PRZYPADKI[3][1]
bez, z = wejscie(**k), wejscie(**k, tvs_hmi=VBR_MIN)
print(f'         bez niego: uklady HMI <= {bez[1]:.1f} V, przewod i styki <= {bez[2]:.1f} A')
print(f'         z nim: uklady HMI <= {z[1]:.1f} V, ale przez F5401, przewod i styk zlacza (2 A) idzie do {z[2]:.0f} A - dioda w HMI o nizszym progu bierze czesc udaru z ECU')
ocen('bez drugiego TVS', bez[1] < GRANICA, f'zapas {GRANICA - bez[1]:.1f} V do granicy pracy, {45 - bez[1]:.1f} V do uszkodzenia')
c_we = 1 + 3 * 10
ocen('pojemnosc wejscia', c_we <= 47, f'{c_we} uF nominalnie wobec <= 47 uF (lagodny start w hmi_zasilanie.py p. 3)')

print('\nBLAD: ' + '; '.join(bledy) if bledy else '\nOK - wejscie i zasilanie HMI w granicach')
sys.exit(1 if bledy else 0)
