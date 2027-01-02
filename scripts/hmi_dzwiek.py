#!/usr/bin/env python3
"""HMI, arkusz H9 - wyjscie na glosniczek: filtr z wyjscia AUDIO_L, wzmacniacz TPA2005D1DGN, prad z szyny 3,15 V.

Zrodla: TI TPA2005D1 SLOS369G (tab. 7.1-7.6, rozdz. 9.3.3.6, 10.2.1.2, 11.1, 12.1); Bridgetek BRT_000302 v1.2 (pin 26, rozdz. 4.7, tab. 6-4);
FTDI AN_252 v1.0 (rozdz. 3.3: filtr 3 x 1 kom / 4,7 nF, ok. 34 kHz); BRT_AN_033 (rozdz. 2.10: dzwieki "mute" i "unmute");
Visaton K 28 WP 8 om (art. 2909); Murata BLM18KG601SH1D; Microchip DS20005308C rys. 2-28 (MCP16331: 65 mV przy skoku 0,4 A i 20 uF);
halas pod kaskiem: Lower i in., Inter-Noise 96. Blad = kod 1 (ok. 5 s).
"""
import math
import sys

from dc_bias import V1210, zachowana

bledy = []


def ocen(opis, ok, tekst):
    print(f'   {"OK  " if ok else "BLAD"}  {opis}: {tekst}')
    if not ok:
        bledy.append(opis)


V = 3.15                                    # szyna (hmi_szyny.py)
V_MIN, V_MAX = 3.022, 3.278                 # najnizsza i najwyzsza po wszystkich odchylkach (hmi_szyny.py p. 1)
R_F, C_F = 1e3, 4.7e-9                      # R901-R903, C901-C903
R_I, C_I = 390e3, 4.7e-9                    # R904, R905 i C904, C905
R_Z, C_Z = 3.3, 22.0                        # R907 [om], C906 [uF, 16 V X7R 1210]: wlasny zapas ladunku wzmacniacza za opornikiem
R_SPR = (142e3, 150e3, 158e3)               # opor sprzezenia w ukladzie (SLOS369G tab. 7.5)
R_G, R_G_MIN = 8.0, 6.8                     # glosniczek 8 om; najmniej 85 % - ZALOZENIE (karta podaje tylko 8 om)
SPR = 0.80                                  # sprawnosc przy 0,1-0,3 W na 8 om i 3,6 V (SLOS369G rys. 1: 79-84 %)
I_Q = 3e-3                                  # 2,8 mA przy 3,6 V


def filtr(f, stopnie=3, r=R_F, c=C_F, ci=C_I):
    """Napiecie na rezystorze wejsciowym R904 / napiecie AUDIO_L: lancuch R-C obciazony C904 i R904 (wejscie wzmacniacza = masa pozorna)."""
    s = 2j * math.pi * f
    z = R_I + 1 / (s * ci)                  # impedancja za filtrem
    k = R_I / z
    for _ in range(stopnie):                # od konca do poczatku
        z = 1 / (1 / z + s * c)
        k *= z / (z + r)
        z += r
    return k


def db(x):
    return 20 * math.log10(abs(x))


def wzm(rf=1, dr=0.0):
    return 2 * R_SPR[rf] / (R_I * (1 + dr))


def moc(u, rg=R_G):
    """Prostokat: najwieksza moc srednia = u^2 / R; sinus: polowa."""
    return u * u / rg


def prad_szyny(u, vdd=V, rg=R_G):
    """Chwilowy prad z szyny przy napieciu u na glosniczku."""
    return moc(u, rg) / SPR / vdd + I_Q


# szczyt na glosniczku: AUDIO_L w calym zakresie 0...VCCA, skladowa zmienna +-VCCA/2
F_TON = 2000.0
U_TYP = V / 2 * abs(filtr(F_TON)) * wzm()
U_MAX = V_MAX / 2 * abs(filtr(4000)) * wzm(2, -0.01)
C_Z_MIN = C_Z * 0.9 * 0.85 * zachowana(V, C_Z, V1210, 0.10)           # uF, najgorszy zestaw
I_SINUS = moc(U_TYP) / 2 / SPR / V + I_Q                              # ton ciagly, sinus, pelna glosnosc
I_PROST = moc(U_MAX, R_G_MIN) / SPR / V_MAX + I_Q                     # prostokat ciagly w najgorszym zestawie (amplituda idzie za szyna)


def zapad(ksztalt, f, ri=R_I, ci=C_I, rz=R_Z, cz=C_Z_MIN * 1e-6, c=22e-6):
    """Najwiekszy ruch szyny 3,15 V od pradu wzmacniacza [V], od pierwszej chwili dzwieku. Przetwornica: petla o tlumieniu krytycznym
    dobrana tak, zeby skok 0,4 A przy 20 uF dal 65 mV z karty; c - najmniejsza pojemnosc przy przetwornicy (hmi_wejscie.py p. 2)."""
    gm = 2 * 0.4 / (0.065 * math.e)
    ki = gm * gm / (4 * 20e-6)
    g = 2 * R_SPR[2] / (ri * 0.99) * V_MIN / 2
    dt = min(2.5e-7, 1 / f / 400)
    v = cal = vc = s0 = s1 = s2 = xc = t = wyn = 0.0
    while t < max(6 / f, 3e-3):
        we = math.sin(2 * math.pi * f * t)
        if ksztalt == 'prostokat':
            we = 1.0 if we >= 0 else -1.0
        i1, i2, i3, i4 = (we - s0) / R_F, (s0 - s1) / R_F, (s1 - s2) / R_F, (s2 - xc) / ri
        s0 += dt * (i1 - i2) / C_F
        s1 += dt * (i2 - i3) / C_F
        s2 += dt * (i3 - i4) / C_F
        xc += dt * i4 / ci
        i = prad_szyny(g * (s2 - xc), V_MIN, R_G_MIN)
        if rz:
            ir = (v - vc) / rz
            vc += dt * (ir - i) / cz
            i = ir
        cal += ki * v * dt
        v += dt * (-gm * v - cal - i) / c
        if t > 1e-4:                        # sam spoczynkowy prad 3 mA wlacza sie wczesniej
            wyn = max(wyn, abs(v))
        t += dt
    return wyn


def main():
    print('1. Filtr R901-R903 / C901-C903 i kondensatory C904, C905: z szybkich impulsow 0 / 3,15 V na AUDIO_L robi sie dzwiek')
    print('          Hz      300    500   1000   2000   4000   8000  16000')
    print('          dB ' + ''.join(f'{db(filtr(f)):7.1f}' for f in (300, 500, 1000, 2000, 4000, 8000, 16000)))
    p = {n: (db(filtr(250e3, n)), db(filtr(1e6, n))) for n in (1, 2, 3)}
    for n, (a, b) in p.items():
        print(f'         {n} stopnie: {a:4.0f} dB przy 250 kHz (takt wzmacniacza), {b:4.0f} dB przy 1 MHz')
    ocen('resztki impulsow przy takcie wzmacniacza', p[3][0] <= -40, f'{p[3][0]:.0f} dB z trzema stopniami (uklad producenta, AN_252 rozdz. 3.3); z dwoma {p[2][0]:.0f} dB. '
         'Czestotliwosci impulsow AUDIO_L karta nie podaje')
    ocen('pasmo alarmow 1-4 kHz', min(db(filtr(f)) for f in (1000, 2000, 4000)) > -3, 'spadek ponizej 3 dB')
    f_d = 1 / (2 * math.pi * (R_I + 3 * R_F) * C_I)
    ocen('odciecie dolu', f_d <= 300, f'{f_d:.0f} Hz, glosniczek gra od 300 Hz. Z 1 nF (400 Hz) prostokat przechodzilby z podwojnym skokiem i ciagnal z szyny cztery razy wiecej')
    ocen('prad pinu AUDIO_L', V_MAX / R_F < 5e-3, f'<= {V_MAX / R_F * 1e3:.1f} mA wobec 5 mA (BRT_000302 tab. 6-4, domyslny stopien) - bufor z noty dla FT800 niepotrzebny')

    print('\n2. Wzmocnienie i glosnosc')
    print(f'         wzmocnienie 2 x 150 kom / 390 kom = {wzm():.2f} (najmniej {wzm(0, .01):.2f}, najwiecej {wzm(2, -.01):.2f}); karta zaleca <= 2')
    print(f'         ton 2 kHz, pelna glosnosc: {U_TYP:.2f} V szczytu, {moc(U_TYP) / 2 * 1e3:.0f} mW na 8 om')
    spl = 75 + 10 * math.log10(moc(U_TYP) / 2)
    for r in (0.5, 0.7, 1.0):
        print(f'         w odleglosci {r} m: {spl - 20 * math.log10(r):.0f} dB')
    print('         pod kaskiem w jezdzie: 78-90 dB(A) przy 48 km/h, 90-109 dB(A) przy 80-113 km/h - alarm slychac na postoju i przy bardzo wolnej jezdzie, nie w jezdzie')
    ocen('moc glosniczka', moc(U_MAX, R_G_MIN) < 1.0, f'najwyzej {moc(U_MAX, R_G_MIN):.2f} W (prostokat bez przerwy) wobec 1 W')
    ocen('opor obciazenia', R_G_MIN > 3.2, f'{R_G_MIN} om wobec >= 3,2 om (tab. 7.1, VDD <= 4,2 V). Glosniczka 4 om nie podlaczac: prad z szyny bylby dwa razy wiekszy')

    print('\n3. Prad z szyny 3,15 V')
    print(f'         cisza, wzmacniacz wylaczony: <= 2 uA; ton 2 kHz pelna glosnosc {I_SINUS * 1e3:.0f} mA srednio; najgorszy prostokat bez przerwy {I_PROST * 1e3:.0f} mA')
    TONY = [(k, f) for k in ('sinus', 'prostokat') for f in (500, 1000, 2000, 4000)]
    WAR = (('jak na arkuszu H9', {}), ('bez R907 i C906', dict(rz=0)), ('bez nich i z R904, R905 = 330 kom', dict(rz=0, ri=330e3)))
    print('         ruch szyny [mV] przy pelnej glosnosci:  ' + ' '.join(f'{k[:3]}.{f}' for k, f in TONY))
    for opis, kw in WAR:
        r = [zapad(k, f, **kw) for k, f in TONY]
        naj = max(r) if not kw else naj
        print(f'         {opis:40s}' + ' '.join(f'{x * 1e3:8.1f}' for x in r))
    WOLNE = 30 - 15 - 8                      # mV: granica, skok 0,1 A innych ukladow, tetnienia (hmi_wejscie.py p. 2)
    ocen('ruch szyny', naj * 1e3 <= WOLNE, f'{naj * 1e3:.1f} mV wobec {WOLNE} mV, ktore zostaja obok skokow innych ukladow (15 mV) i tetnien (8 mV) w granicy 30 mV')
    v_w = V_MIN - I_PROST * R_Z
    ocen('zasilanie wzmacniacza za R907', v_w >= 2.6 and U_MAX < 0.8 * v_w, f'najmniej {v_w:.2f} V wobec 2,5 V (tab. 7.3); w R907 najwyzej {I_PROST ** 2 * R_Z * 1e3:.0f} mW wobec 100 mW; C906 {C_Z:g} uF, najmniej {C_Z_MIN:.0f} uF')

    print('\n4. Wlaczanie, sterowanie i cisza')
    ocen('AUDIO_EN wysoki', V_MIN - 0.4 >= 2.0, f'>= {V_MIN - 0.4:.2f} V wobec 2,0 V (tab. 7.3)')
    u_pd = (1e-6 + 2e-6) * 100e3 * 1.01
    ocen('AUDIO_EN bez sterowania', u_pd <= 0.8, f'R906 100 kom i 3 uA uplywu: {u_pd:.2f} V wobec 0,8 V - po wlaczeniu, w resecie i w uspieniu glosniczek milczy')
    tau = (R_I + 3 * R_F) * C_I
    t_cisza = 5 * tau
    print(f'         po dzwieku "unmute" wyjscie AUDIO_L skacze z 0 na {V / 2:.2f} V; C904 i C905 ustalaja sie w {t_cisza * 1e3:.1f} ms - program czeka 10 ms i dopiero wlacza wzmacniacz (sam rusza w 9 ms), zeby nie bylo trzasku')
    ocen('czas do dzwieku', t_cisza < 10e-3 and 10 + 9 < 50, '19 ms od polecenia do tonu')

    print('\n5. Cieplo i wyjscie')
    p_str = moc(U_MAX, R_G_MIN) * (1 / SPR - 1) + 0.003 * V_MAX
    t_j = 70 + 15 + p_str * 57.2
    ocen('uklad', t_j < 125, f'{p_str * 1e3:.0f} mW x 57,2 K/W: krzem {t_j:.0f} st.C przy 85 st.C obok ukladu (granica 150); powietrze obok <= 85 st.C z karty')
    i_s = U_MAX / R_G_MIN
    ocen('koraliki FB901, FB902', i_s < 0.5, f'{i_s:.2f} A szczytu wobec 1 A')
    p_c = 2 * 1e-9 * V_MAX ** 2 * 300e3
    ocen('C908, C909', p_c < 0.02, f'przeladowanie 1 nF 300 kHz: {p_c * 1e3:.0f} mW; z koralikiem tlumia zbocza powyzej 30 MHz (SLOS369G rys. 35)')
    print('         przewod do glosniczka do 100 mm, skrecony: z taka dlugoscia producent przeszedl proby emisji nawet bez koralikow (rozdz. 9.3.3.6)')

    print('\n6. Czego uklad NIE robi')
    print('         - nie powie, ze glosniczek jest odlaczony albo przerwany (ekran nadal pokazuje ostrzezenie - glosniczek jest tylko dodatkiem);')
    print('         - nie zglasza procesorowi zwarcia ani przegrzania, tylko sam sie broni;')
    print('         - nie chroni wyjsc przed wyladowaniem z zewnatrz (wytrzymuje 3 kV HBM) - zlacze i glosniczek musza zostac w zamknietej obudowie.')
    print('\n' + ('BLAD: ' + ', '.join(bledy) if bledy else 'OK - wyjscie na glosniczek miesci sie w granicach'))
    return 1 if bledy else 0


if __name__ == '__main__':
    sys.exit(main())
