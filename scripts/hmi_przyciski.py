#!/usr/bin/env python3
"""HMI, arkusz H7: wejscie przyciskow, dzielniki pomiarowe, podswietlenie przyciskow, czujnik swiatla - najgorsze przypadki.

Uklad (decyzje Pawla 1.01.2027): Rb 2,2 kom na stale z VBAT_HMI, 1 uF przy zlaczu; dwa dzielniki 100 k / 20 k odlaczane w uspieniu
tranzystorami BVSS138L z bramka na VDD5_CAN; podswietlenie przyciskow ze zrodla pradowego TLD1114-1EP 40 mA.
Zrodla: Infineon TLD1114-1EP Rev. 1.20 (tab. 2-5, 7, 8; rozdz. 2.2, 5.1); onsemi BVSS138LT1G; ST DS12288 Rev 6 (tab. 14, 54, 68, 72);
Vishay VEML6031X00 80007 Rev. 1.4; TDK NTCGS163JF103FT8; Infineon TLS810D1 (5 V +-2 %). Blad = kod 1 (ok. 1 s).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dc_bias import P90, V1210, zachowana
from drabinka_hmi import K_DZ, R as R_PRZYC, RB, R_D, R_G, TOL, VB, VREF, odstep

V_DOL, V_GORA = 3.022, 3.278              # szyna logiki (hmi_szyny.py)
V5 = (4.9, 5.1)
VB_MAX, VB_ZRZUT = 18.0, 34.5             # V na VBAT_HMI
bledy = []


def ocen(co, war, opis):
    print(f'   {"OK   " if war else "BLAD "} {co}: {opis}')
    if not war:
        bledy.append(co)


def esd(c_uf, obj, u0, cesd, znak):
    """Napiecie na kondensatorze X7R po wyladowaniu 8 kV; pojemnosc maleje z napieciem, tolerancja -10 % i -15 % od temperatury."""
    q, u, du = cesd * 8000.0, u0, 0.01
    while q > 0 and abs(u) < 300:
        q -= (c_uf * 1e-6 * 0.765 * zachowana(u, c_uf, obj, P90) + cesd) * du
        u += znak * du
    return u


print('1. Przyciski: rozpoznawanie i czas reakcji (okna: drabinka_hmi.py)')
for vb in VB:
    od, zle, _ = odstep(vb=vb)
    print(f'         zasilanie {vb:4.1f} V: najmniejszy odstep okien {od*100:.1f} % po odjeciu wszystkich bledow')
# tetnienie ladowania: 1 V miedzyszczytowo przy 100 Hz; oba dzielniki maja ten sam filtr, wezel drabinki dodatkowo C701
C_LAD, C_ADC = 1e-6, 100e-9
t_adc = (R_G * K_DZ) * C_ADC
od12 = odstep(vb=12.0)[0]
tl = 1 / (1 / RB + 1 / R_PRZYC[0]) * C_LAD
w = 2 * math.pi * 100
blad_t = 0.5 * 0.5 / math.hypot(1, w * t_adc) / 12 * abs(1 - 1 / complex(1, w * tl))
ocen('tetnienie akumulatora nie myli przyciskow', blad_t < od12 / 2, f'1 V przy 100 Hz zmienia odczyt o {blad_t*100:.1f} % wobec odstepu {od12*100:.1f} %')
t_ust = 5 * (RB * C_LAD + t_adc)
ocen('czas ustalenia odczytu', t_ust < 30e-3, f'{t_ust*1e3:.0f} ms z 100 ms na cala reakcje (HMI-UI-001)')
p16, p18, p35 = (u * u / RB for u in (16, VB_MAX, VB_ZRZUT))
p_85 = 0.5 * (155 - 85) / (155 - 70)
ocen('moc R701 przy zwartym kablu', p18 < p_85 / 2, f'{p16:.2f} W przy 16 V, {p18:.2f} W przy 18 V, {p35:.2f} W przez 0,4 s przy zrzucie; ERJ-P06F (0805) {p_85:.2f} W przy 85 st.C')
for n, c in (('150 pF', 150e-12), ('330 pF', 330e-12)):
    p, m = esd(1.0, 3.2 * 1.6 * 1.1, 14.4, c, +1), esd(1.0, 3.2 * 1.6 * 1.1, 6.5, c, -1)
    ocen(f'wyladowanie 8 kV, {n}, przewod drabinki', p < 40 and m > 0, f'C701: +8 kV -> {p:.1f} V (tranzystor 50 V, WAKE 58 V), -8 kV -> {m:+.1f} V')

print('\n2. Dzielniki KEY_NODE i VBAT_SENSE: 100 kom / 20 kom, odlaczane tranzystorem z bramka na VDD5_CAN')
u18 = VB_MAX * K_DZ
ocen('zakres pomiaru', 16 * K_DZ * 1.003 < V_DOL - 0.02 and u18 < V_DOL, f'16 V -> {16*K_DZ:.2f} V, 18 V -> {u18:.2f} V wobec VDDA >= {V_DOL-0.003:.2f} V')
VTH = (0.85, 1.5)
vth_zimno = VTH[1] + 2e-3 * 65
ocen('tranzystor otwarty w calym zakresie', V5[0] - u18 > vth_zimno, f'bramka-zrodlo >= {V5[0]-u18:.2f} V wobec progu <= {vth_zimno:.2f} V przy -40 st.C (prad dzielnika {VB_MAX/(R_G+R_D)*1e6:.0f} uA, prog podany dla 1 mA)')
u_pin = V5[1] - (VTH[0] - 2e-3 * 80) + 0.0
ocen('pin procesora przy zrzucie 35 V i przy rozwartym R703 / R705', u_pin <= 5.5, f'tranzystor nie przepusci wiecej niz {u_pin:.1f} V wobec 5,5 V (pin FT)')
ocen('uspienie', True, f'VDD5_CAN = 0, tranzystory zatkane: uplyw 2 x 0,5 uA (karta, 50 V); bez nich dzielniki bralyby {2*14.4/(R_G+R_D)*1e6:.0f} uA przez cala dobe')
ocen('prad dzielnika w pinie', True, f'zrodlo {R_G*K_DZ/1e3:.1f} kom z kondensatorem 100 nF; stala czasowa {t_adc*1e3:.1f} ms')

print('\n3. Pomiar 5 V i temperatury')
ocen('V5_SENSE', 5.1 / 2 * 1.02 < V_DOL, f'5,0 V -> 2,50 V; rezystory 1 %: +-{0.5*2*0.016*100:.1f} %; rozwarty dolny rezystor: pin 5,1 V przez 10 kom (granica 5,5 V)')
R25, B, R_PU = 10e3, 3453.0, 10e3
ntc = lambda t, d=0.0, db=0.0: R25 * (1 + d) * math.exp(B * (1 + db) * (1 / (t + 273.15) - 1 / 298.15))


def temp(r):
    return 1 / (math.log(r / R25) / B + 1 / 298.15) - 273.15


for t in (25, 70, 85):
    zle_t = []
    for d in (-.01, .01):
        for db in (-.01, .01):
            for dp in (-.016, .016):
                for lsb in (-8, 8):
                    r = ntc(t, d, db); u = r / (r + R_PU * (1 + dp)) + lsb / 4096
                    zle_t.append(temp(R_PU * u / (1 - u)) - t)
    print(f'         {t} st.C: TEMP_PANEL {VREF*ntc(t)/(ntc(t)+R_PU):.2f} V, blad od {min(zle_t):+.1f} do {max(zle_t):+.1f} K')
    if t == 70:
        ocen('temperatura przy granicy panelu 70 st.C', max(map(abs, zle_t)) < 2.0, f'najwyzej {max(map(abs, zle_t)):.1f} K; zwykly rezystor 1 % wystarcza')

# przerwa i zwarcie termistora (DTC-HMI-06, firmware.md J.3): stosunek TEMP_PANEL / VDDA poza 5-97 %
GR_ZW, GR_PRZ = 0.05, 0.97
stos = []
for t in (-40, 100):
    for bb in (3380.0, B):                      # B25/50 dla zimna, B25/100 dla ciepla - liczone oba
        for db in (-.01, .01):
            for dp in (-.016, .016):
                r = R25 * (1.01 if t < 25 else .99) * math.exp(bb * (1 + db) * (1 / (t + 273.15) - 1 / 298.15))
                stos.append(r / (r + R_PU * (1 + dp)) + (8 if t < 25 else -8) / 4096)
ocen('granice przerwy i zwarcia termistora', GR_ZW < min(stos) and max(stos) < GR_PRZ,
     f'-40...+100 st.C daje {min(stos)*100:.1f}-{max(stos)*100:.1f} % napiecia VDDA; usterka dopiero ponizej {GR_ZW*100:.0f} % (zwarcie) albo powyzej {GR_PRZ*100:.0f} % (przerwa)')

print('\n4. Podswietlenie przyciskow: TLD1114-1EP (zrodlo pradowe od strony plusa)')
R_SET, R_S, C_OUT = 27.4e3, 22.0, 4.7
i_typ = 900 * 1.22 / R_SET
i_min, i_max = 837 * 1.184 / (R_SET * 1.016), 963 * 1.256 / (R_SET * 0.984)
ocen('prad', 0.030 <= i_typ <= 0.180, f'{i_typ*1e3:.0f} mA typowo, {i_min*1e3:.0f}-{i_max*1e3:.0f} mA w skrajnosciach (karta: wyjscie OUTL dla 30-180 mA)')
p_zw = VB_MAX * (i_max + 3e-3)
tj = 85 + 61 * p_zw
ocen('zwarcie przewodu do masy, bez konca', tj < 150, f'plynie dalej {i_max*1e3:.0f} mA, {14.4*(i_typ+0.0015):.2f} W przy 14,4 V, {p_zw:.2f} W przy 18 V; krysztal {tj:.0f} st.C przy 85 st.C wokol (61 K/W, plytka jednostronna z karty) wobec 150 st.C')
for vb in (6.5, 12.0):
    print(f'         przy {vb:4.1f} V na wejsciu zostaje dla diod {vb - 1.0 - i_typ*R_S:.1f} V (spadek ukladu 1,0 V, rezystor {i_typ*R_S:.1f} V)')
ocen('sterowanie wprost z procesora', V_DOL - 0.1 > 1.8, f'EN: stan wysoki >= {V_DOL-0.1:.1f} V wobec progu <= 1,8 V; niski = uklad uspiony, <= 2 uA')
ocen('wejscie PWMI pominiete celowo', True, f'jego prog 3,0 V wobec {V_DOL:.2f} V najnizszej szyny zostawia 20 mV - dlatego do masy, a sciemnianie idzie przez EN')
f = 200
ocen('sciemnianie', 25e-6 * f < 0.01, f'{f} Hz: start ukladu <= 25 us to {25e-6*f*100:.1f} % okresu; osobny licznik TIM8, bo TIM3 pracuje 20 kHz dla ekranu')
for n, c in (('150 pF', 150e-12), ('330 pF', 330e-12)):
    p, m = esd(C_OUT, V1210, 14.0, c, +1), esd(C_OUT, V1210, 0.0, c, -1)
    ocen(f'wyladowanie 8 kV, {n}, przewod podswietlenia', p < 18 and m > -1.0, f'C708: +8 kV -> {p:.1f} V (wyjscie znosi VS + 18 V), -8 kV -> {m:.2f} V (wyjscie znosi -1 V)')
m1 = esd(1.0, 3.2 * 1.6 * 1.1, 0.0, 330e-12, -1)
print(f'         dla porownania 1 uF: {m1:.1f} V - za malo')
ocen('R714', i_max**2 * R_S < 0.05, f'{R_S:.0f} om oddziela zrodlo pradowe od C708 (karta pokazuje na wyjsciu najwyzej 10 nF); strata {i_max**2*R_S*1e3:.0f} mW')

print('\n5. Czujnik swiatla VEML6031X00')
ocen('zasilanie', 2.5 <= V_DOL and V_GORA <= 3.6, f'{V_DOL:.2f}-{V_GORA:.2f} V wobec 2,5-3,6 V')
ocen('zakres', 172e3 > 130e3, 'do 172 000 lx; pelne slonce ok. 100 000-130 000 lx, noc od 0,003 lx')
R_I2C, C_I2C = 4.7e3, 100e-12
ocen('lacze I2C 100 kHz', 0.8473 * R_I2C * C_I2C < 1e-6, f'narastanie {0.8473*R_I2C*C_I2C*1e6:.2f} us przy 100 pF wobec 1,0 us; prad {V_GORA/R_I2C*1e3:.1f} mA wobec 3 mA')

print('\n6. Nowe odbiory: diody przyciskow ' + f'{(i_typ+0.0015)*1e3:.0f} mA typowo, {(i_max+0.003)*1e3:.0f} mA najwyzej; w uspieniu +2 uA (TLD1114) i +1 uA (tranzystory) - wliczone w hmi_szyny.py')
print('\nBLAD: ' + '; '.join(bledy) if bledy else '\nOK - arkusz H7 miesci sie w granicach')
sys.exit(1 if bledy else 0)
