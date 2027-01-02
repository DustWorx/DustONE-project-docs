"""Arkusz H9 (HMI) — Wyjście na głośniczek: filtr, wzmacniacz, złącze.

Decyzje Pawła 2.01.2027: wyjście na głośniczek na płytce HMI, złącze JST GH, wzmacniacz TPA2005D1DGN. Obliczenia: scripts/hmi_dzwiek.py.
Źródła: TI TPA2005D1 SLOS369G; Bridgetek BRT_000302 v1.2; FTDI AN_252 v1.0; Bridgetek BRT_AN_033; JST eGH.pdf; Visaton K 28 WP.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = 'H9', 'Wyjście na głośniczek'
REW, DATA = 'A', '2027-01-02'
STATUS = 'SPRAWDZONY przez Pawła 2.01.2027'
SP = 'hmi_dzwiek.py'
TI = 'TI SLOS369G'
BT = 'BRT_000302'


def do_masy(a, rodzaj, ref, xy, siec, opis, strona, dl=3.2):
    x, y = xy
    a.dwojnik(rodzaj, ref, (x, y), (x, y - dl), siec, 'GND', opis, strona=strona); a.masa((x, y - dl))


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    for i in (1, 2, 3):
        E(f'R90{i}', '1,0 kΩ 1 %', 'do doboru', '0603', 'jw.' if i > 1 else
          f'Z C901 tworzy filtr: przepuszcza dźwięk, a szybkie impulsy z AUDIO_L gasi. Trzy takie stopnie jak w układzie producenta (FTDI AN_252 rozdz. 3.3): −53 dB przy 250 kHz ({SP} p. 1)')
        E(f'C90{i}', '4,7 nF 50 V X7R', 'do doboru', '0603', 'jw.' if i > 1 else f'Druga połowa filtra: 1 kΩ i 4,7 nF; granica ok. 34 kHz')
    for i in (4, 5):
        E(f'C90{i}', '4,7 nF 50 V X7R', 'do doboru', '0603', f'jw., w drugim wejściu — oba muszą widzieć to samo ({TI} rys. 43)' if i == 5 else
          f'Przepuszcza tylko zmiany, czyli dźwięk, a zatrzymuje stałe napięcie z AUDIO_L. Z R904 gra od ok. 90 Hz ({SP} p. 1)')
        E(f'R90{i}', '390 kΩ 1 %', 'ERJ-3EKF3903V', '0603', 'jw., w drugim wejściu' if i == 5 else
          f'Ustala głośność: wzmocnienie 2 · 150 kΩ / 390 kΩ = 0,77 ({TI} tab. 7.5). Mniejszy opornik = głośniej, ale większy prąd z szyny 3,15 V ({SP} p. 2, 3)')
    E('R906', '100 kΩ 1 %', 'do doboru', '0603', f'Trzyma AUDIO_EN nisko, dopóki program nie ruszy — głośniczek milczy. Bez sterowania 0,30 V wobec 0,8 V ({SP} p. 4)')
    E('U901', 'TPA2005D1DGN', 'TPA2005D1DGN — decyzja Pawła 2.01.2027', 'HVSSOP-8 z polem',
      f'{TI}: wzmacniacz klasy D, 2,5–5,5 V, −40…+85 °C, status Active. Bez AEC-Q — odstępstwo (otwarte.md rozdz. 9). Zamiennik 1:1 z AEC-Q100: TPA2005D1TDGNRQ1. 83 mW dla 2 kHz ({SP} p. 2)')
    E('R907', '3,3 Ω 1 %', 'AC0603FR-073R3L', '0603', f'Z C906 tworzy osobny zapas ładunku wzmacniacza: bez nich głośny dźwięk ruszałby szyną 3,15 V o 13 mV, z nimi o 5,5 mV ({SP} p. 3)')
    E('C906', '22 µF 16 V X7R', 'GCM32ER71C226KE19L', '1210', 'Zapas ładunku za R907; przyjmuje impulsy prądu wzmacniacza. Ta sama część co w ECU')
    E('C907', '100 nF 16 V X7R', 'do doboru', '0603', f'{TI} rozdz. 11.1: do 2 mm od pinu VDD')
    for i in (1, 2):
        E(f'FB90{i}', 'koralik 600 Ω / 100 MHz, 1 A, ≤ 0,15 Ω', 'BLM18KG601SH1D — jak FB201', '0603', 'jw.' if i == 2 else
          f'Opornik tylko dla bardzo szybkich zmian: dźwięk przepuszcza, zakłóceń nie wypuszcza na przewód głośniczka ({TI} rys. 35)')
        E(f'C90{i + 7}', '1 nF 50 V C0G', 'do doboru', '0603', 'jw.' if i == 2 else f'Z koralikiem domyka filtr zakłóceń przy złączu ({TI} rys. 35)')
    E('J901', 'JST GH, 2 styki, boczne', 'SM02B-GHS-TB(LF)(SN) — decyzja Pawła 2.01.2027', 'raster 1,25 mm',
      'JST eGH.pdf: 1 A, 50 V, −40…+105 °C, z zatrzaskiem; z wtykiem 4,35 mm nad płytką, do tylnej ściany jest 5 mm. Wtyk GHR-02V-S, styki SSHL-002T-P0.2')

    # ================= filtr =================
    K = a.ic('U901', 'TPA2005D1DGN\nwzmacniacz', (36.0, 19.0), (10, 15.5), [
        ('4', 'IN−', 'L'), ('3', 'IN+', 'L'), ('1', 'SHUTDOWN_N', 'L'), ('2', 'NC', 'L'), ('6', 'VDD', 'R'), ('5', 'VO+', 'R'), ('8', 'VO−', 'R'), ('7', 'GND', 'B'), ('9', 'EP', 'B')],
        odstep={'L': 4.5, 'R': 5.0, 'T': 2, 'B': 3})
    a.ic_piny['U901'] = {str(i) for i in range(1, 10)}
    y = K['4'][1]
    a.zewnetrzna((7.5, y), 'AUDIO_L', 'H3', 'left')
    x, poprz = 7.5, 'AUDIO_L'
    for i in (1, 2, 3):
        w = f'AUDIO_F{i}'
        a.dwojnik('R', f'R90{i}', (x, y), (x + 3.2, y), poprz, w, '1,0 kΩ'); a.kreska([(x + 3.2, y), (x + 4.4, y)], w); a.kropka((x + 4.4, y), w)
        do_masy(a, 'C', f'C90{i}', (x + 4.4, y), w, '4,7 nF', 'left')
        x, poprz = x + 4.4, w
    a.dwojnik('C', 'C904', (x, y), (x + 4.4, y), 'AUDIO_F3', 'AMP_IN_AC', '4,7 nF')
    a.dwojnik('R', 'R904', (x + 4.4, y), (x + 8.8, y), 'AMP_IN_AC', 'AMP_IN_N', '390 kΩ'); a.kreska([(x + 8.8, y), K['4']], 'AMP_IN_N'); a.pin('U901', '4', 'AMP_IN_N', K['4'])
    yp = K['3'][1]
    a.kreska([(x + 1.0, yp - 0.8), (x + 1.0, yp), (x + 1.6, yp)], 'GND'); a.masa((x + 1.0, yp - 0.8))
    a.dwojnik('C', 'C905', (x + 1.6, yp), (x + 4.4, yp), 'GND', 'AMP_REF', '4,7 nF', strona='left')
    a.dwojnik('R', 'R905', (x + 4.4, yp), (x + 8.8, yp), 'AMP_REF', 'AMP_IN_P', '390 kΩ', strona='left'); a.kreska([(x + 8.8, yp), K['3']], 'AMP_IN_P'); a.pin('U901', '3', 'AMP_IN_P', K['3'])
    a.tekst((7.5, y + 3.2), 'Trzy stopnie filtra: z szybkich impulsów 0 / 3,15 V robi się dźwięk', fontsize=8, color='#475569')
    # ================= włączanie =================
    ye, xe = K['1'][1], 28.0
    a.zewnetrzna((xe - 3, ye), 'AUDIO_EN', 'H2', 'left'); a.kreska([(xe - 3, ye), (xe, ye), K['1']], 'AUDIO_EN'); a.kropka((xe, ye), 'AUDIO_EN')
    a.pin('U901', '1', 'AUDIO_EN', K['1']); do_masy(a, 'R', 'R906', (xe, ye), 'AUDIO_EN', '100 kΩ', 'left')
    a.nc('U901', '2', K['2'], '', strona='left')
    for p in ('7', '9'):
        a.pin('U901', p, 'GND', K[p]); a.masa(K[p])
    # ================= zasilanie =================
    yv, xv = K['6'][1], 50.0
    a.pin('U901', '6', 'VDD_AMP', K['6']); a.kreska([K['6'], (xv, yv), (xv + 4.5, yv), (xv + 6, yv)], 'VDD_AMP')
    for xx, r, o in ((xv, 'C907', '100 nF'), (xv + 4.5, 'C906', '22 µF')):
        a.kropka((xx, yv), 'VDD_AMP'); do_masy(a, 'C', r, (xx, yv), 'VDD_AMP', o, 'left', dl=2.6)
    a.dwojnik('R', 'R907', (xv + 6, yv), (xv + 10, yv), 'VDD_AMP', 'VDD3_15', '3,3 Ω'); a.kreska([(xv + 10, yv), (xv + 11.5, yv)], 'VDD3_15'); a.zasilanie((xv + 11.5, yv), 'VDD3_15')
    # ================= wyjście =================
    J = a.ic('J901', 'JST GH\ngłośniczek 8 Ω', (69.0, K['8'][1] - 2.0), (7.5, 9.0), [('1', 'SPK+', 'L'), ('2', 'SPK−', 'L'), ('MP1', 'MP', 'B'), ('MP2', 'MP', 'B')], odstep={'L': 5.0, 'R': 2, 'T': 2, 'B': 2.5})
    for p, n, fb, c, j, lit in (('5', 'P', 'FB901', 'C908', '1', 0), ('8', 'N', 'FB902', 'C909', '2', 1)):
        w1, w2, yo, yj = f'AMP_OUT_{n}', f'SPK_{n}', K[p][1], J[j][1]; assert abs(yo - yj) < 0.01, (yo, yj)
        a.pin('U901', p, w1, K[p]); a.kreska([K[p], (53.5, yo)], w1)
        a.dwojnik('FB', fb, (53.5, yo), (57.0, yo), w1, w2, '600 Ω\n100 MHz', strona='left'); xc = 61.0
        a.kreska([(57.0, yo), (xc, yo), J[j]], w2); a.kropka((xc, yo), w2)
        do_masy(a, 'C', c, (xc, yo), w2, '1 nF', 'left', dl=2.6); a.pin('J901', j, w2, J[j])
    for p in ('MP1', 'MP2'):
        a.pin('J901', p, 'GND', J[p]); a.masa(J[p])
    a.tekst((69.0, K['5'][1] + 4.6), 'na brzegu płytki od strony tylnej\nściany, wtyk wchodzi z lewej\n(patrząc od kierowcy)', fontsize=8, color='#475569')
    return uzasadnienia(a)


def uzasadnienia(a):
    a.uwagi += [
        'Głośniczek: 8 Ω, ≥ 1 W, przewód skręcony do 100 mm. Przykład: Visaton K 28 WP 8 Ω (Ø 28 × 5,4 mm, −40…+70 °C). Głośniczka 4 Ω nie podłączać — prąd z szyny byłby dwa razy większy.',
        f'Głośność ok. 67 dB z 0,7 m: słychać na postoju i przy bardzo wolnej jeździe, w jeździe pod kaskiem nie ({SP} p. 2). Dlatego każdy alarm ma znak na ekranie, a dźwięk jest tylko dodatkiem.',
        'Program: po starcie dźwięk „unmute”, 10 ms później AUDIO_EN wysoki; przed uśpieniem i resetem układu graficznego AUDIO_EN niski i dźwięk „mute” (BRT_AN_033 rozdz. 2.10) — bez trzasków.',
        'PCB: C907 przy pinie 6, C904, C905, R904 i R905 przy wejściach, pole U901 do masy przelotkami. FB901 i FB902 przy wzmacniaczu, C908 i C909 przy złączu. Wyjścia 0,4 mm, z dala od linii obrazu.',
        'Gdy głośniczka nie będzie, całego arkusza można nie lutować: AUDIO_L i AUDIO_EN zostają wtedy bez obciążenia.',
    ]
    U = a.uzasadnij
    for p, t in [('1', f'Włączanie: wysoki = gra; z procesora PE11 (pin 42). Karta: wysoki ≥ 2 V, u nas ≥ 2,6 V ({SP} p. 4).'), ('2', 'Pin bez połączenia w środku.'),
                 ('3', f'Drugie wejście: przez C905 i R905 do masy, tak jak przy jednym przewodzie sygnału ({TI} rys. 43).'), ('4', 'Wejście sygnału przez C904 i R904.'),
                 ('5', 'Wyjście głośniczka.'), ('6', f'Zasilanie 2,5–5,5 V; u nas 2,77–3,28 V za R907 ({SP} p. 3). C907 i C906.'), ('7', 'Masa.'), ('8', 'Wyjście głośniczka, w przeciwfazie do pinu 5.'),
                 ('9', f'Pole pod układem — musi być przylutowane do masy ({TI} rozdz. 5).')]:
        U('U901', p, t)
    for p, t in [('1', 'Plus głośniczka. Zamiana przewodów niczego nie zmienia, głośniczek jest jeden.'), ('2', 'Minus głośniczka — nie jest masą.'), ('MP1', 'Mocowanie złącza, przylutowane do masy.'), ('MP2', 'Mocowanie złącza, przylutowane do masy.')]:
        U('J901', p, t)
    S = a.uzasadnij_siec
    S('AUDIO_L', f'Z układu graficznego, pin 26: impulsy 0 / 3,15 V, najwyżej 3,3 mA wobec 5 mA ({BT} tab. 6-4).')
    for i, t in ((1, 'Po pierwszym stopniu filtra.'), (2, 'Po drugim stopniu filtra.'), (3, 'Po trzecim stopniu: gładki dźwięk.')):
        S(f'AUDIO_F{i}', t)
    S('AMP_IN_AC', 'Dźwięk bez stałego napięcia, między C904 a R904.'); S('AMP_REF', 'Drugie wejście: przez C905 do masy, między C905 a R905.')
    S('VDD3_15', f'Szyna logiki; wzmacniacz bierze z niej przez R907: cisza ≤ 2 µA, głośny ton 36 mA, najwyżej 76 mA ({SP} p. 3).')
    return a
