#!/usr/bin/env python3
"""HMI, arkusz H6 - transceiver CAN TJA1043, wybudzanie z magistrali i przyciskami.

Zrodla: NXP TJA1043 Rev. 7.0 (tab. 7, 9, 10; rozdz. 7.3, 7.7); NXP AH1014 Rev. 1.4 (rozdz. 6.3, 6.4, 7.1, 8.2, rys. 32); TI ESD2CANFD24-Q1 SLVSFW5D
(tab. 5.1, 5.3, 5.7); Infineon TLS810D1EJV50 rev. 1.1 (P_5.1.1, P_5.1.3); ST DS12997 Rev 4 (podciagniecie 25-55 kom, progi 0,3 i 0,7 szyny).
Prad ERR_N w stanie niskim: Rev. 7.0 pisze 0,1-2 uA, Rev. 6 (10.11.2017) 0,1-2 mA - przyjete mA, bo zmiana jednostki wyglada na pomylke w druku.
Uplyw w zlaczu przyciskow: 50 kom do masy - ta sama granica co w drabinka_hmi.py (zalozenie z O-035). Blad = kod 1 (ok. 1 s).
"""
import sys

from dc_bias import P90, V0805, zachowana
from drabinka_hmi import R as R_PRZYC, R_OBC, TOL, UPLYW_MASA, odstep
from hmi_szyny import D_OBC, D_REF, D_REZ, D_WE, V_NOM, V_ZAK

STAT = D_REF + D_REZ + D_OBC + D_WE * 6
V_DOL, V_GORA = V_NOM * (1 - STAT) - V_ZAK, V_NOM * (1 + STAT) + V_ZAK
bledy = []


def ocen(opis, ok, tekst):
    print(f'   {"OK  " if ok else "BLAD"}  {opis}: {tekst}')
    if not ok:
        bledy.append(opis)


# --- 1. zasilanie z akumulatora (pin VBAT) ---
R_BAT, R_INH = 1.0e3, 21e3                       # R601; obciazenie INH (R101 i wejscia EN, hmi_wejscie.py p. 4)
I_N, I_SEN = 70e-6, 30e-6                        # pobor pinu VBAT: praca, uspienie
print('1. Pin VBAT: R601 1 kom i C601 10 nF')
for v in (6.5, 12.0, 14.4):
    i = I_N + v / (R_INH + R_BAT)
    print(f'         VBAT_HMI {v:4.1f} V: prad {i*1e3:.2f} mA (z wyjsciem INH), na pinie {v - i*R_BAT:.2f} V')
v7 = 6.5 - (I_N + 6.5 / (R_INH + R_BAT)) * R_BAT
ocen('najnizsze napiecie', v7 >= 4.5, f'{v7:.1f} V przy 7 V na akumulatorze (0,5 V na diodzie i kluczu w ECU) wobec 4,5 V z karty')
ocen('najwyzsze napiecie', 34.5 <= 40, 'do 34,5 V przy zakloceniach (hmi_wejscie.py p. 6) wobec 40 V w pracy i 58 V do uszkodzenia')

# --- 2. budzenie przyciskami ---
# Pin WAKE budzi przy KAZDYM przejsciu przez prog VBAT - 3...VBAT - 2 V. W pracy wezel drabinki trzyma 2,2 kom, po zasnieciu tylko to, co zostaje na stale.
print('\n2. Wezel przyciskow = WAKE: czy wilgoc w zlaczu obudzi HMI zaraz po zasnieciu')
PROG = (2.0, 3.0)
UKLADY = {
    'A. 150 kom na stale, 2,2 kom tylko w pracy (do 1.01.2027)': (150e3, 2200., 150e3),
    'B. 7,5 kom na stale, 2,2 kom tylko w pracy': (7.5e3, 2200., 7.5e3),
    'C. 2,2 kom na stale, bez przelacznika': (2200., 2200., None),          # wybrany przez Pawla 1.01.2027
}
AH = 4.0                                          # pojemnosc domyslna akumulatora (firmware.md)
WYBRANY = 'C. 2,2 kom na stale, bez przelacznika'
for nazwa, (r_sen, rb, rexb) in UKLADY.items():
    print(f'   {nazwa}')
    gr = {v: r_sen * (1 + TOL) * (v / (PROG[0] - I_SEN * R_BAT) - 1) for v in (12.6, 13.4, 14.4)}
    wez = 12.6 * UPLYW_MASA / (UPLYW_MASA + r_sen * (1 + TOL))
    print(f'         uplyw 50 kom przy 12,6 V: wezel spada do {wez:.1f} V, prog budzenia 9,6-10,6 V')
    print('         nie budzi sie, gdy uplyw >= ' + ', '.join(f'{g/1e3:.0f} kom ({v} V)' for v, g in gr.items()))
    od, zle, _ = odstep(rb, rexb, R_PRZYC)
    zw = 12.6 / r_sen
    p1 = 12.6 / (r_sen + R_PRZYC[0])
    print(f'         przycisk wcisniety na stale w uspieniu: {p1*1e3:.2f}-{zw*1e3:.2f} mA, akumulator {AH:.0f} Ah starcza na {AH/(zw+196e-6)/24:.0f}-{AH/(p1+196e-6)/24:.0f} dni; '
          f'odstep okien odczytu {od*100:.1f} %')
    r1 = R_PRZYC[0] * (1 + TOL) + 10
    dol7 = 6.5 * r1 / (r1 + r_sen * (1 - TOL)) + 10e-6 * 3300
    print(f'         nacisniecie P1 przy 7 V: wezel {dol7:.2f} V, prog najnizszy {6.5 - 0.03 - PROG[1]:.2f} V')
    if nazwa == WYBRANY:
        ocen('wilgoc 50 kom nie budzi, takze przy ladowaniu 14,4 V', max(gr.values()) <= UPLYW_MASA, f'granica {max(gr.values())/1e3:.0f} kom')
        ocen('kazdy przycisk budzi przy 7 V', dol7 < 6.5 - 0.03 - PROG[1], f'{dol7:.2f} V')
        ocen('okna odczytu rozlaczne', not zle and od > 0.02, f'odstep {od*100:.1f} % przy 6,5 V po odjeciu bledow; tetnienie akumulatora zmienia odczyt o 0,8 % (hmi_przyciski.py)')
        # uplyw, przy ktorym odczyt "nic nie wcisniete" wychodzi poza okno 0,90; rownolegle dzielnik 120 kom
        r_kod = 1 / ((1 - 0.90) / 0.90 / rb - 1 / R_OBC)
        ocen('uplyw grozny dla snu widac wczesniej', r_kod > max(gr.values()), f'ponizej {r_kod/1e3:.0f} kom odczyt wychodzi poza okno i HMI zglasza DTC-HMI-01, zanim zasnie; budzenie dopiero ponizej {max(gr.values())/1e3:.0f} kom')
R_WAKE = 3.3e3
ocen('rezystor R602 przy pinie WAKE', 40 / R_WAKE <= 15e-3, f'40 V / 3,3 kom = {40/R_WAKE*1e3:.0f} mA wobec 15 mA z karty')

# --- 3. poziomy ---
print('\n3. Poziomy miedzy transceiverem a procesorem (wspolna szyna 3,15 V)')
ocen('VIO', V_DOL >= 2.8, f'{V_DOL:.3f}-{V_GORA:.3f} V wobec 2,8-5,5 V')
r_up = 25e3
v_err = V_GORA * 4e3 / (4e3 + r_up)                # 0,4 V przy 0,1 mA = 4 kom
ocen('ERR_N niski', v_err <= 0.3 * V_DOL, f'{v_err:.2f} V z podciagnieciem 25 kom w procesorze wobec progu {0.3*V_DOL:.2f} V')
ocen('TXD niski', 300e-6 <= 8e-3, 'transceiver podciaga TXD pradem do 0,3 mA, wyjscie procesora przyjmuje 8 mA przy 0,4 V')
print('         STB_N i EN niewysterowane: transceiver sam sciaga je do masy (1-10 uA) - czuwanie, nic nie nadaje')

# --- 4. zasilanie 5 V przy nadawaniu ---
print('\n4. Szyna 5 V przy nadawaniu: skok pradu i kondensator C607')
DI, T_DOM = 65e-3 - 3e-3, 17 * 2e-6                # tab. 9; 5 bitow + ramka bledu 12 bitow przy 500 kbit/s
V_MIN5, V_TJA = 4.90, 4.5


def c_pod(c_uf, v):
    return c_uf * 0.9 * 0.85 * zachowana(v, c_uf, V0805, P90)


c111, c607 = c_pod(2.2, 5), c_pod(10, 5)
for opis, c in (('sam C111 2,2 uF', c111), ('C111 i C607 10 uF', c111 + c607)):
    print(f'         {opis}: pod napieciem najmniej {c:.1f} uF; gdyby stabilizator nie zdazyl zareagowac, po 10 us {V_MIN5 - DI*10e-6/(c*1e-6):.2f} V, po 34 us {V_MIN5 - DI*T_DOM/(c*1e-6):.2f} V')
t_wolno = (V_MIN5 - V_TJA) * (c111 + c607) * 1e-6 / DI
ocen('C607 wystarcza bez liczenia na szybkosc stabilizatora', V_MIN5 - DI * 10e-6 / ((c111 + c607) * 1e-6) >= V_TJA,
     f'zwykla ramka (najwyzej 5 bitow dominujacych, 10 us); stabilizator ma {t_wolno*1e6:.0f} us na reakcje wobec {(V_MIN5-V_TJA)*c111*1e-6/DI*1e6:.0f} us z samym C111 - karta TLS810D1 czasu reakcji nie podaje')
t5 = (2.2 + 10) * 1.1e-6 * 5.1 / 0.110
ocen('start szyny 5 V', t5 < 100e-3, f'ladowanie {t5*1e3:.1f} ms przy 110 mA wobec 100 ms, po ktorych transceiver bez VCC wraca do uspienia')

# --- 5. magistrala ---
print('\n5. Magistrala 500 kbit/s')
c_l = 68 * 1.05 + 4.2 + 20
ocen('pojemnosc linii do masy', c_l < 100, f'68 pF + 5 %, dioda 4,2 pF, pin 20 pF: {c_l:.0f} pF wobec 100 pF (AH1014 rozdz. 8.2)')
r_sum = [1 / (2 / (2 * 60.4 * (1 + s))) for s in (-0.01, 0.01)]
ocen('terminacja', 50 <= r_sum[0] and r_sum[1] <= 65, f'ECU i HMI razem {r_sum[0]:.1f}-{r_sum[1]:.1f} om wobec 50-65 om z karty')
p_d = (3.0 / 120.8) ** 2 * 60.4
ocen('ciepło w rezystorach terminacji'.replace('ł', 'l'), p_d < 0.25, f'{p_d*1e3:.0f} mW przy ciaglym nadawaniu wobec 250 mW')
print(f'         zwarcie w wiazce CANH do 16 V i CANL do masy: {(16/120.8)**2*60.4:.1f} W na rezystor - przerwie sie (ryzyko przyjete 28.11.2026, jak w ECU)')
tq, prob = 2e-6 / 16, 13 / 16                      # 16 kwantow, probka po 13
t_prop = 2 * (240e-9 + 2.5 * 5.5e-9)
ocen('czas na odpowiedz drugiego konca', t_prop < 12 * tq, f'tam i z powrotem {t_prop*1e9:.0f} ns (2 x 240 ns z karty, 2,5 m przewodu) wobec {12*tq*1e9:.0f} ns do probki w {prob*100:.0f} % bitu')

# --- 6. wyladowania i zwarcia ---
print('\n6. Dioda D601 ESD2CANFD24-Q1')
ocen('zwykla praca', 24 >= 16, 'nie przewodzi do 24 V: zwarcie przewodu CAN do akumulatora (16 V) i start z 24 V jej nie otwiera')
ocen('wyladowanie 8 kV', 36 + 4 < 58, 'przy 16 A trzyma 36 V wobec 58 V, ktore wytrzymuja piny; dioda znosi 25 kV, same piny 8 kV')
print('         z ESD2CAN24-Q1: 35 V, 30 kV, 5 pF - roznica bez znaczenia u nas')

# --- 7. uspienie ---
print('\n7. Uspienie')
ocen('pobor transceivera i wezla przyciskow', 30 + 10 <= 40, '30 uA (pin VBAT) + 10 uA (pin WAKE) - jak w bilansie hmi_szyny.py; suchy i nienacisniety wezel nic nie pobiera')

print('\n' + ('OK - CAN i wybudzanie HMI w granicach' if not bledy else 'BLAD: ' + '; '.join(bledy)))
sys.exit(1 if bledy else 0)
