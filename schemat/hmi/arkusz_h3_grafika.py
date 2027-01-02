"""Arkusz H3 (HMI) — Układ graficzny BT818Q-R (EVE4) z pamięcią obrazów S25FL256L i kwarcem 12 MHz.

Decyzje Pawła 31.12.2026: BT818Q-R (produkt.md H.3a), pamięć S25FL256LAGMFM000 (H.12). Wartości: scripts/hmi_grafika.py.
Źródła: Bridgetek BRT_000302 v1.2 (karta BT817/8: rozdz. 3.3, 4.1.1, 4.4, 4.9, tab. 4-23, 6-3…6-10, rys. 7-1); BRT_000325 v1.0 (płytka producenta ME817EV,
rys. 4-1, 4-3); Infineon 002-00124 Rev. *L (rozdz. 3, rys. 1, tab. 63, 64); Abracon ABM8AIG (06-13-19).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = 'H3', 'Układ graficzny BT818Q, pamięć obrazów, kwarc 12 MHz'
REW, DATA = 'D', '2027-01-02'
STATUS = 'DO PRZEGLĄDU: pin 26 AUDIO_L → H9'
BT, EV, FL = 'BRT_000302', 'ME817EV', '002-00124'
# wyjścia obrazu: numer pinu -> sieć (karta rozdz. 3.3)
OBRAZ = [('1', 'R0')] + [(str(65 - i), f'R{i}') for i in range(1, 8)] + [(str(56 - i), f'G{i}') for i in range(8)] + \
        [(str(47 - i), f'B{i}') for i in range(8)] + [('39', 'PCLK'), ('35', 'DE'), ('37', 'HSYNC'), ('36', 'VSYNC')]


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('U301', 'BT818Q-R', 'BT818Q-R — decyzja Pawła 31.12.2026', 'VQFN-64, 9×9 mm',
      f'produkt.md H.3a. Karta {BT} v1.2: 3,0–3,6 V, 30 mA, −40…+85 °C; bez AEC-Q (zatwierdzone odstępstwo). BT818Q-T to ten sam układ, inne opakowanie')
    E('U302', 'S25FL256LAGMFM000, 32 MB', 'S25FL256LAGMFM000 — decyzja Pawła 31.12.2026', 'SO-16, 300 mil',
      f'produkt.md H.12; ta sama pamięć jest w układzie producenta ({BT} rys. 7-1). Karta {FL} Rev. *L: odczyt do 133 MHz, u nas 72 MHz')
    E('Y301', 'kwarc 12 MHz, CL 12 pF', 'ABM8AIG-12.000MHZ-12-2Z-T3 — decyzja Pawła 31.12.2026', 'SMD 3,2×2,5 (4 pady)',
      f'{BT} tab. 6-9: 12 MHz. Ta sama seria co kwarc procesora (AEC-Q200, −40…+125 °C): ESR ≤ 100 Ω, C0 ≤ 2 pF, do 100 µW. Pady 2 i 4 = pokrywa → GND')
    for r in ('C311', 'C312'):
        E(r, '15 pF 50 V C0G', 'do doboru', '0603', 'jw.' if r == 'C312' else
          '(15 pF + pin i płytka 3–12 pF) / 2 = 9,0–13,5 pF wobec 12 pF kwarcu; start łatwiejszy niż z 18 pF producenta (hmi_grafika.py p. 1)')
    E('R305', '10 kΩ 1 % 0,1 W', 'do doboru', '0603',
      f'Trzyma pamięć w resecie, dopóki procesor nie ruszy: 2 µA daje 0,02 V. Przez pierwsze 4 µs pamięć ciągnie 150 µA, ale wtedy pinu nie czyta ({FL} tab. 63, uw. 74)')
    E('R304', '0 Ω', 'do doboru', '0603',
      'Miejsce na ok. 470 Ω: moc w kwarcu do 100 µW, a amplitudy na X1 karta układu nie podaje. Pomiar na gotowej płytce: powyżej 1,4 V zmienić (p. 1)')
    E('C301', '10 µF 10 V X7R', 'do doboru', '0805', f'{BT} pin 25: co najmniej 3,3 µF, typowo 4,7 albo 10 µF; pod napięciem i w temperaturze zostaje ≥ 6,6 µF (p. 2)')
    E('C302', '100 nF 16 V X7R', 'do doboru', '0603', f'{BT} rys. 7-1; pin 25')
    E('C303', '1 µF 16 V X7R', 'do doboru', '0603', f'{BT} rozdz. 3.3: 1 µF i 100 nF przy pinie 2')
    E('C304', '100 nF 16 V X7R', 'do doboru', '0603', 'jw.; pin 2')
    E('C305', '100 nF 16 V X7R', 'do doboru', '0603', f'{BT} rozdz. 3.3: 100 nF przy pinie 57')
    for r, p in (('C306', 'pin 9'), ('C307', 'pin 17'), ('C308', 'pin 24'), ('C309', 'piny 27 i 28')):
        E(r, '100 nF 16 V X7R', 'do doboru', '0603', f'{BT} rys. 7-1 i {EV} rys. 4-1: 4 × 100 nF; {p}. 24 linie obrazu naraz: zapad 22 mV (p. 7)' if r == 'C306' else f'jw.; {p}')
    E('C310', '100 nF 16 V X7R', 'do doboru', '0603', f'{BT} rys. 7-1: 100 nF przy pinie 2 pamięci')
    E('R301', '10 kΩ 1 % 0,1 W', 'do doboru', '0603', 'Trzyma układ graficzny w resecie, dopóki procesor nie ruszy: upływ 10 µA daje 0,1 V wobec granicy 0,8 V (p. 6)')
    E('R302', '4,7 kΩ 1 %', 'do doboru', '0603', f'{EV} rys. 4-3: 4,7 kΩ; INT_N zwiera tylko do masy (otwarty dren)')
    E('R303', '10 kΩ 1 % 0,1 W', 'do doboru', '0603', f'{EV} rys. 4-1: 10 kΩ. CS# pamięci musi rosnąć razem z zasilaniem, a w resecie BT818Q nie steruje tą linią ({BT} tab. 4-23)')

    # ---------------- U301: zasilanie, łącza, zegar ----------------
    lewe = [('11', 'INT_N'), ('6', 'CS_N'), ('3', 'SCK'), ('5', 'MOSI/IO0'), ('4', 'MISO/IO1'), ('7', 'IO2/GPIO0'), ('8', 'IO3/GPIO1'), ('10', 'GPIO2'), ('13', 'GPIO3'), ('12', 'PD_N')]
    prawe = [('15', 'SPIM_SS_N'), ('14', 'SPIM_SCLK'), ('16', 'SPIM_MOSI'), ('18', 'SPIM_MISO'), ('19', 'SPIM_IO2'), ('20', 'SPIM_IO3'), ('21', 'X1/CLK'), ('22', 'X2')]
    gora = [('9', 'VCCIO1'), ('17', 'VCCIO3'), ('24', 'VCC'), ('28', 'VCCIO2'), ('27', 'VCCA'), ('25', 'VOUT1V2'), ('2', 'VCC1V2'), ('57', 'VCC1V2')]
    dol = [('23', 'GND'), ('33', 'GND'), ('48', 'GND'), ('65', 'EP')]
    P = a.ic('U301', 'BT818Q-R\nzasilanie, łącza, zegar', (15.5, 4), (20.5, 22),
             [(n, t, s) for s, l in (('L', lewe), ('R', prawe), ('T', gora), ('B', dol)) for n, t in l], odstep={'L': 2.1, 'R': 2.2, 'T': 2.5, 'B': 2.5})
    pn, nn = a.ic_piny['U301'], a.ic_nazwy['U301']
    YT = 34.0
    # szyna 3,15 V
    v33 = ['9', '17', '24', '28', '27']
    for p in v33:
        a.pin('U301', p, 'VDD3_15', P[p]); a.kreska([P[p], (P[p][0], YT)], 'VDD3_15')
        if p != '27':
            a.kropka((P[p][0], YT), 'VDD3_15')
    a.kreska([(6.6, YT), (P['27'][0], YT)], 'VDD3_15'); a.zewnetrzna((6.6, YT), 'VDD3_15', 'H1')
    for ref, x in (('C306', 7.2), ('C307', 9.6), ('C308', 12.0), ('C309', 14.4)):
        a.kropka((x, YT), 'VDD3_15')
        a.dwojnik('C', ref, (x, YT), (x, YT - 3), 'VDD3_15', 'GND', '100 nF', strona='left'); a.masa((x, YT - 3))
    # szyna 1,2 V
    for p in ('25', '2', '57'):
        a.pin('U301', p, 'VDD1V2', P[p]); a.kreska([P[p], (P[p][0], YT)], 'VDD1V2')
        if p != '25':
            a.kropka((P[p][0], YT), 'VDD1V2')
    a.kreska([(P['25'][0], YT), (47.4, YT)], 'VDD1V2')
    a.tekst((39.0, YT + 0.5), 'VDD1V2 — 1,2 V ze stabilizatora w U301')
    for ref, x, o in (('C301', 37.0, '10 µF'), ('C302', 39.6, '100 nF'), ('C303', 42.2, '1 µF'), ('C304', 44.8, '100 nF'), ('C305', 47.4, '100 nF')):
        if ref != 'C305':
            a.kropka((x, YT), 'VDD1V2')
        a.dwojnik('C', ref, (x, YT), (x, YT - 3), 'VDD1V2', 'GND', o, strona='left'); a.masa((x, YT - 3))
    # masa
    yg = P['23'][1] - 0.8
    for p, _ in dol:
        a.pin('U301', p, 'GND', P[p]); a.kreska([P[p], (P[p][0], yg)], 'GND')
        if p != '23':
            a.kropka((P[p][0], yg), 'GND')
    a.kreska([(P['23'][0], yg), (P['65'][0], yg)], 'GND'); a.kreska([(P['65'][0], yg), (P['65'][0] + 1.5, yg)], 'GND'); a.masa((P['65'][0] + 1.5, yg))
    # łącze z procesorem
    XL = 7.6
    for p, s in (('6', 'EVE_CS_N'), ('3', 'EVE_SCK'), ('5', 'EVE_IO0'), ('4', 'EVE_IO1'), ('7', 'EVE_IO2'), ('8', 'EVE_IO3')):
        a.pin('U301', p, s, P[p]); a.kreska([P[p], (XL, P[p][1])], s); a.zewnetrzna((XL, P[p][1]), s, 'H2')
    yi = P['11'][1]
    a.pin('U301', '11', 'EVE_INT_N', P['11']); a.kreska([P['11'], (XL, yi)], 'EVE_INT_N'); a.zewnetrzna((XL, yi), 'EVE_INT_N', 'H2'); a.kropka((10.5, yi), 'EVE_INT_N')
    a.dwojnik('R', 'R302', (10.5, yi), (10.5, yi + 3), 'EVE_INT_N', 'VDD3_15', '4,7 kΩ', strona='right'); a.zasilanie((10.5, yi + 3), 'VDD3_15')
    yp = P['12'][1]
    a.pin('U301', '12', 'EVE_PD_N', P['12']); a.kreska([P['12'], (XL, yp)], 'EVE_PD_N'); a.zewnetrzna((XL, yp), 'EVE_PD_N', 'H2')
    a.kropka((9.0, yp), 'EVE_PD_N')
    a.dwojnik('R', 'R301', (9.0, yp), (9.0, yp - 3), 'EVE_PD_N', 'GND', '10 kΩ', strona='left'); a.masa((9.0, yp - 3))
    for p in ('10', '13'):
        a.nc('U301', p, P[p], '', strona='left')

    # ---------------- pamięć ----------------
    M = a.ic('U302', 'S25FL256L\n32 MB', (46.5, 9.2), (9, 16),
             [('7', 'CS#', 'L'), ('16', 'SCK', 'L'), ('15', 'SI/IO0', 'L'), ('8', 'SO/IO1', 'L'), ('9', 'WP#/IO2', 'L'), ('1', 'IO3/RESET#', 'L'),
              ('4', 'NC', 'R'), ('5', 'NC', 'R'), ('6', 'RFU', 'R'), ('14', 'RFU', 'R'), ('11', 'DNU', 'R'), ('12', 'DNU', 'R'), ('13', 'DNU', 'R'),
              ('2', 'VCC', 'T'), ('3', 'RESET#', 'B'), ('10', 'VSS', 'B')], odstep={'L': 2.2, 'R': 1.6, 'T': 2.2, 'B': 3.0})
    for pu, pm, s in (('15', '7', 'FLASH_CS_N'), ('14', '16', 'FLASH_SCK'), ('16', '15', 'FLASH_IO0'), ('18', '8', 'FLASH_IO1'), ('19', '9', 'FLASH_IO2'), ('20', '1', 'FLASH_IO3')):
        a.pin('U301', pu, s, P[pu]); a.pin('U302', pm, s, M[pm]); a.kreska([P[pu], M[pm]], s)
        a.tekst((38.4, P[pu][1] + 0.25), s, fontsize=6.5)
    yc = P['15'][1]
    a.kropka((43.0, yc), 'FLASH_CS_N')
    a.dwojnik('R', 'R303', (43.0, yc), (43.0, yc + 3), 'FLASH_CS_N', 'VDD3_15', '10 kΩ', strona='right'); a.zasilanie((43.0, yc + 3), 'VDD3_15')
    xv, yv = M['2']
    a.pin('U302', '2', 'VDD3_15', M['2']); a.kreska([M['2'], (xv, yv + 1.5)], 'VDD3_15'); a.zasilanie((xv, yv + 1.5), 'VDD3_15')
    a.kropka((xv, yv + 0.7), 'VDD3_15'); a.kreska([(xv, yv + 0.7), (xv + 3.5, yv + 0.7)], 'VDD3_15')
    a.dwojnik('C', 'C310', (xv + 3.5, yv + 0.7), (xv + 6.3, yv + 0.7), 'VDD3_15', 'GND', '100 nF', strona='right'); a.masa((xv + 6.3, yv + 0.7))
    a.pin('U302', '10', 'GND', M['10']); a.masa(M['10'])
    xr, yr = M['3'][0], 4.6
    a.pin('U302', '3', 'FLASH_RST_N', M['3']); a.kreska([M['3'], (xr, yr)], 'FLASH_RST_N'); a.kropka((xr, yr), 'FLASH_RST_N')
    a.kreska([(xr, yr), (xr + 2, yr)], 'FLASH_RST_N'); a.zewnetrzna((xr + 2, yr), 'FLASH_RST_N', 'H2', 'right')
    a.dwojnik('R', 'R305', (xr, yr), (xr, yr - 3), 'FLASH_RST_N', 'GND', '10 kΩ', strona='left'); a.masa((xr, yr - 3))
    for p in ('4', '5', '6', '14', '11', '12', '13'):
        a.nc('U302', p, M[p], '', strona='right')

    # ---------------- kwarc ----------------
    y1, y2, xk = P['21'][1], P['22'][1], 41.0
    a.pin('U301', '21', 'XTAL_IN', P['21']); a.kreska([P['21'], (xk, y1)], 'XTAL_IN'); a.kropka((xk, y1), 'XTAL_IN'); a.kreska([(xk, y1), (xk + 1.4, y1)], 'XTAL_IN')
    a.pin('U301', '22', 'XTAL_OUT', P['22'])
    a.dwojnik('R', 'R304', P['22'], (P['22'][0] + 3, y2), 'XTAL_OUT', 'XTAL_DRV', '0 Ω', strona='left')
    a.kreska([(P['22'][0] + 3, y2), (xk, y2)], 'XTAL_DRV'); a.kropka((xk, y2), 'XTAL_DRV'); a.kreska([(xk, y2), (xk + 1.4, y2)], 'XTAL_DRV')
    a.dwojnik('C', 'C311', (xk + 1.4, y1), (xk + 4.0, y1), 'XTAL_IN', 'GND', '15 pF', strona='right'); a.masa((xk + 4.0, y1))
    a.dwojnik('C', 'C312', (xk + 1.4, y2), (xk + 4.0, y2), 'XTAL_DRV', 'GND', '15 pF', strona='left'); a.masa((xk + 4.0, y2))
    a.dwojnik('Y', 'Y301', (xk, y1), (xk, y2), 'XTAL_IN', 'XTAL_DRV', '12 MHz', strona='left', piny=('1', '3'))
    gx, gy = 38.6, 4.6
    a.pin('Y301', '2', 'GND', (gx, gy)); a.pin('Y301', '4', 'GND'); a.masa((gx, gy)); a.tekst((gx + 0.7, gy - 0.4), 'Y301 pady 2, 4', fontsize=6.5)

    # ---------------- wyjścia obrazu ----------------
    wolne = [('38', 'DISP'), ('34', 'BACKLIGHT'), ('29', 'XP'), ('30', 'YP'), ('31', 'XM'), ('32', 'YM')]
    Q = a.ic('U301', 'BT818Q-R\nobraz', (64.2, 0.8), (6.5, 36.4), [(n, t, 'R') for n, t in OBRAZ] + [('26', 'AUDIO_L', 'L')] + [(n, t, 'L') for n, t in wolne], odstep={'L': 2.0, 'R': 1.26, 'T': 2, 'B': 2})
    a.ic_piny['U301'] = pn | set(Q)
    a.ic_nazwy['U301'] = {**nn, **dict(OBRAZ), **dict(wolne), '26': 'AUDIO_L'}
    for n, t in OBRAZ:
        a.pin('U301', n, f'LCD_{t}', Q[n]); a.zewnetrzna(Q[n], f'LCD_{t}', 'H4', 'right')
    for n, _ in wolne:
        a.nc('U301', n, Q[n], '', strona='left')
    a.pin('U301', '26', 'AUDIO_L', Q['26']); a.zewnetrzna(Q['26'], 'AUDIO_L', 'H9', 'left')
    return uzasadnienia(a)


def uzasadnienia(a):
    a.uwagi += [
        'Procesor resetuje układ graficzny (EVE_PD_N) i pamięć (FLASH_RST_N) osobnymi pinami — decyzja Pawła 31.12.2026. Po każdym restarcie procesora jego piny są bez sterowania, '
        'a R301 i R305 same ściągają obie linie do masy: oba układy startują od zera i pamięć nie zostaje w szybkim trybie. Żaden z układów nie steruje tymi liniami.',
        'PCB: C301 i C302 przy pinie 25, C303 i C304 przy 2, C305 przy 57, C306 przy 9, C307 przy 17, C308 przy 24, C309 przy 27 i 28. Pole U301 do masy przelotkami.',
        'PCB: pamięć U302 do 15 mm od U301 (72 MHz; dane ma do 6 ns przy obciążeniu ≤ 15 pF), linie bez odgałęzień nad jednolitą płaszczyzną. Kwarc z C311, C312 i R304 przy pinach 21 i 22.',
        'Program: obie linie niskie ≥ 5 ms, najpierw zwolnić pamięć, potem układ graficzny, potem ACTIVE; uruchomienie do 300 ms. Zegar pamięci na 10 mA (PINDRIVE 14h) — przy domyślnych 5 mA zbocze 0,95 V/ns jest za wolne (p. 5). '
        'Na liniach EVE_IO0…3 podciąganie w procesorze: przy zmianie kierunku nikt nimi nie steruje (karta rozdz. 4.1.1). GPIO2 i GPIO3 jako wyjścia, dotyk wyłączony.',
        'Rezystory szeregowe linii obrazu są na arkuszu H4, ale na płytce leżą przy U301. Program ustawia REG_SWIZZLE = 2: piny R0–R7 niosą wtedy kolor niebieski, a B0–B7 czerwony (H4, uwaga 2).',
    ]
    U = a.uzasadnij
    V = f'Zasilanie 3,15 V (karta: 3,0–3,6 V, {BT} tab. 6-3)'
    for p, t in [
        ('9', f'{V} — piny łącza z procesorem; C306.'), ('17', f'{V} — piny pamięci; C307.'), ('24', f'{V} — układ i stabilizator 1,2 V; C308.'),
        ('27', f'{V} — część analogowa; C309.'), ('28', f'{V} — piny obrazu; C309 wspólny z pinem 27.'),
        ('25', 'Wyjście wewnętrznego stabilizatora 1,2 V: C301 i C302; nic innego nie wolno dołączać.'),
        ('2', 'Zasilanie rdzenia 1,2 V z pinu 25: C303 i C304.'), ('57', 'Zasilanie rdzenia 1,2 V z pinu 25: C305.'),
        ('23', 'Masa.'), ('33', 'Masa.'), ('48', 'Masa.'), ('65', 'Pole pod układem — masa i odprowadzanie ciepła.'),
        ('6', 'Wybór układu przez procesor (PA2).'), ('3', 'Zegar łącza, 20 MHz (karta: do 30 MHz), PA3.'), ('5', 'Dane, linia 0 (PB1); jako MOSI przed włączeniem czterech linii.'),
        ('4', 'Dane, linia 1 (PB0); jako MISO przed włączeniem czterech linii.'), ('7', 'Dane, linia 2 (PA7).'), ('8', 'Dane, linia 3 (PA6).'),
        ('11', 'Zgłoszenie zdarzenia do procesora (PA5); otwarty dren, podciąga R302.'), ('12', 'Reset i uśpienie, aktywny niskim (PA4); R301 trzyma reset do startu programu.'),
        ('10', 'Nieużywany; program ustawia go jako wyjście.'), ('13', 'Nieużywany; program ustawia go jako wyjście.'),
        ('15', 'Wybór pamięci; podciąga R303.'), ('14', 'Zegar pamięci, 72 MHz.'), ('16', 'Pamięć, dane 0.'), ('18', 'Pamięć, dane 1.'), ('19', 'Pamięć, dane 2.'), ('20', 'Pamięć, dane 3.'),
        ('21', 'Kwarc 12 MHz: Y301 i C311.'), ('22', 'Kwarc 12 MHz przez R304: Y301 i C312.'),
        ('38', 'Nieużywany: włączaniem panelu steruje procesor (LCD_RESET_N).'), ('34', 'Nieużywany: jasnością steruje procesor (BL_PWM, arkusz H5).'), ('26', 'Dźwięk: szybkie impulsy 0 / 3,15 V, z których filtr na arkuszu H9 robi sygnał dla wzmacniacza głośniczka (decyzja Pawła 2.01.2027).'),
        ('29', 'Dotyk nieużywany (panel bez dotyku, obsługa przyciskami).'), ('30', 'Dotyk nieużywany.'), ('31', 'Dotyk nieużywany.'), ('32', 'Dotyk nieużywany.')]:
        U('U301', p, t)
    ROLA = {'PCLK': 'Zegar obrazu, 12 MHz.', 'DE': 'Znacznik ważnych punktów obrazu.', 'HSYNC': 'Początek linii obrazu.', 'VSYNC': 'Początek obrazu.'}
    for n, t in OBRAZ:
        U('U301', n, ROLA.get(t) or f'Kolor {dict(R="niebieski", G="zielony", B="czerwony")[t[0]]}, bit {t[1]}' + (' (najmłodszy)' if t[1] == '0' else ' (najstarszy)' if t[1] == '7' else '') + ('.' if t[0] == 'G' else ' — po zamianie grup R i B (REG_SWIZZLE = 2, arkusz H4).'))
    for p, t in [
        ('2', 'Zasilanie 3,15 V (karta: 2,7–3,6 V); C310.'), ('10', 'Masa.'), ('7', 'Wybór pamięci z U301; R303.'), ('16', 'Zegar z U301.'), ('15', 'Dane 0.'), ('8', 'Dane 1.'),
        ('9', 'Dane 2; do włączenia czterech linii działa jako WP# z podciąganiem w pamięci.'), ('1', 'Dane 3; funkcja RESET# na tym pinie jest fabrycznie wyłączona (CR2NV[7] = 0).'),
        ('3', f'Reset z procesora (PE2), R305 trzyma go do startu programu: impuls ≥ 200 ns, gotowość po 100 µs ({FL} tab. 63).'),
        ('4', 'Pin bez połączenia w środku.'), ('5', 'Pin bez połączenia w środku.'), ('6', 'Zarezerwowany przez producenta — zostaje wolny.'), ('14', 'Zarezerwowany przez producenta — zostaje wolny.'),
        ('11', 'Do testów producenta — zostaje wolny.'), ('12', 'Do testów producenta — zostaje wolny.'), ('13', 'Do testów producenta — zostaje wolny.')]:
        U('U302', p, t)
    a.uzasadnij_siec('XTAL_DRV', 'Kwarc 12 MHz za rezystorem R304.')
    return a
