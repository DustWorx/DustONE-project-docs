"""Arkusz H1 (HMI) — Zasilanie: wejście 12 V, szyna logiki 3,15 V (MCP16331), 5 V dla transceivera CAN (TLS810D1EJV50).

Decyzje Pawła 31.12.2026 (O-082, produkt.md H.11 i 8.4): jedna szyna logiki 3,15 V dla procesora, BT818Q, pamięci i panelu; stabilizator 5 V
tylko dla TJA1043; trzy układy zasilania włączane wyjściem INH transceivera; bez diody TVS w HMI, diody i dławik na tym arkuszu. Podświetlenie jest na arkuszu H5.
Obliczenia: scripts/hmi_wejscie.py (elementy tego arkusza), scripts/hmi_szyny.py (pobór i okno napięcia).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = 'H1', 'Zasilanie HMI — wejście 12 V, 3,15 V i 5 V'
REW, DATA = 'A', '2026-12-31'
STATUS = 'SPRAWDZONY przez Pawła 31.12.2026'
SW, SS = 'scripts/hmi_wejscie.py', 'scripts/hmi_szyny.py'
MCP = 'Microchip MCP16331 DS20005308C'
TLS = 'Infineon TLS810D1EJV50 rev. 1.1'
PIN_U1 = [('5', 'VIN', 'L'), ('4', 'EN', 'L'), ('1', 'BOOST', 'R'), ('6', 'SW', 'R'), ('3', 'VFB', 'R'), ('2', 'GND', 'B')]
PIN_U2 = [('1', 'I', 'L'), ('3', 'EN', 'L'), ('8', 'Q', 'R'), ('6', 'RO', 'R'), ('5', 'D', 'R'),
          ('2', 'NC', 'B'), ('4', 'GND', 'B'), ('9', 'EP', 'B'), ('7', 'NC', 'B')]


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('C101', '1 µF 50 V X7R', 'do doboru', '1206',
      f'Przy styku złącza: przyjmuje wyładowanie elektrostatyczne (15 kV z 330 pF podnosi napięcie o 6,4 V) i tłumi szybkie zakłócenia ({SW} p. 6)')
    E('D101', 'Schottky 100 V 2 A', 'PMEG100T20ELP-QX — ten sam co D1102 w ECU', 'CFP5',
      f'Nexperia PMEG100T20ELP-Q tab. 5, 7: 100 V, 2 A, AEC-Q101. Odwrotnie podłączony akumulator nie dochodzi do układów (klucz w ECU go nie zatrzyma — '
      f'przewodzi jego dioda ciała); wstecznie ≤ 47 V przy impulsie −150 V ({SW} p. 6)')
    for r in ('C102', 'C103'):
        E(r, '10 µF 50 V X7S', 'do doboru', '1210', 'jw.' if r == 'C103' else
          f'{MCP} tab. 5-2: na wejściu 4,7–20 µF ceramicznie, przy pinie VIN; 50 V > 35 V na wejściu przy zakłóceniach; miękkie wyprowadzenia. '
          'Trzeci taki sam przy podświetleniu (H5): razem z C101 31 µF ≤ 47 µF, na które policzony jest łagodny start w ECU (5.4)')
    E('U101', 'MCP16331', 'MCP16331T-E/CH — decyzja Pawła 31.12.2026', 'SOT-23-6',
      f'{MCP} (AEC-Q100 G1): wejście 4,4–50 V, 0,5 A, 500 kHz, VFB 0,784–0,816 V, wyłączony ≤ 10 µA. U nas ≤ 0,17 A, krzem 80 °C przy 70 °C za panelem ({SW} p. 5)')
    E('L101', '15 µH 1,5 A', 'SRP4020TA-150M — decyzja Pawła 31.12.2026', '4,5×4,1 mm',
      f'{MCP} tab. 5-1: 15 µH dla 3,3 V. Bourns SRP4020TA (AEC-Q200, wysokość 2,0 mm): ±20 %, ≤ 374 mΩ, nasycenie 1,9 A, nagrzewanie 1,5 A, −55…+150 °C; '
      f'szczyt w pracy ≤ 0,49 A, ograniczenie w U101 1,3 A typ. ({SW} p. 2)')
    E('D102', 'Schottky 100 V 2 A', 'PMEG100T20ELP-QX — ten sam co D101', 'CFP5',
      f'{MCP} rozdz. 5.7: szybka dioda Schottky\'ego o napięciu wyższym niż wejście; przewodzi prąd dławika, gdy klucz w U101 jest zamknięty (ok. 0,13 A średnio)')
    E('D103', 'Schottky 100 V 0,15 A', 'BAT46WQ-7-F — decyzja Pawła 31.12.2026', 'SOD-123',
      f'Diodes BAT46WQ DS38295 Rev. 3-2 (AEC-Q101): 100 V, ≤ 0,45 V przy 10 mA. {MCP} rozdz. 5.8: dioda ładująca C104, wstecznie widzi całe wejście (35 V, '
      f'więc BAT54 30 V odpada); mały spadek, bo szyna ma tylko 3,15 V ({SW} p. 3)')
    E('C104', '100 nF 50 V X7R', 'do doboru', '0603', f'{MCP} rozdz. 5.9: 100 nF między BOOST i SW — zasila klucz w U101')
    for i in range(5, 9):
        E(f'C10{i}', '10 µF 10 V X7R', 'do doboru', '0805', 'jw.' if i > 5 else
          f'{MCP} tab. 5-2: ≥ 20 µF na wyjściu. 4 szt.: pod napięciem 3,15 V typowo 33 µF, najmniej 22 µF; skok prądu 0,1 A zmienia napięcie o 15 mV ({SW} p. 2)')
    E('R102', '47 kΩ 0,1 %', 'ERA-3VEB4702V — jak R4202 w ECU', '0603',
      f'0,8 V × (1 + 47/16) = 3,150 V; po wszystkich odchyłkach 3,022–3,278 V między 3,0 V (BT818Q) a 3,3 V (panel) ({SS} p. 1). 0,1 %, bo 1 % dałoby samo 3,10–3,20 V')
    E('R103', '16 kΩ 0,1 %', 'ERA-3AEB163V', '0603', 'jw.; zamiast pary 29,4 k / 10 k, której TME nie ma')
    E('C109', '10 pF 50 V C0G', 'do doboru', '0603', f'{MCP} rozdz. 4.2.3: 10–47 pF równolegle do górnego rezystora usuwa drżenie taktu przy małym prądzie')
    E('R101', '22 kΩ 1 %', 'do doboru', '0603',
      f'Bez niego U101 włączyłby się sam: jego EN jest wewnątrz podciągnięte. W uśpieniu ≤ 0,28 V (granica 0,4 V); w pracy obciąża INH 21 kΩ (≥ 10 kΩ, NXP AH1014) ({SW} p. 4)')
    E('U102', 'TLS810D1EJV50', 'TLS810D1EJV50XUMA1 — decyzja Pawła 31.12.2026', 'SO-8 z polem',
      f'{TLS} (AEC-Q100): 5 V ± 2 %, 100 mA, wejście do 42 V, wyłączony ≤ 1 µA. Zasila tylko TJA1043: ≤ 23 mA ciągle, 65 mA szczytowo; krzem ≤ 119 °C ({SW} p. 5)')
    E('C110', '100 nF 50 V X7R', 'do doboru', '0603', f'{TLS} s. 5: 100 nF tuż przy wejściu I')
    E('C111', '2,2 µF 16 V X7R', 'do doboru', '0805', f'{TLS}: na wyjściu ≥ 1 µF; pod napięciem 5 V zostaje ≥ 1 µF (scripts/dc_bias.py, jak C1214 w ECU)')

    # ---------------- wejście ----------------
    Y = 34.0
    a.zewnetrzna((14, Y), 'HMI_PWR', 'H8 złącze, styk 1', 'left')
    a.kreska([(14, Y), (19, Y)], 'HMI_PWR')
    a.kropka((16, Y), 'HMI_PWR')
    a.dwojnik('C', 'C101', (16, Y), (16, Y - 4), 'HMI_PWR', 'GND', '1 µF', strona='left'); a.masa((16, Y - 4))
    a.dwojnik('D', 'D101', (19, Y), (23, Y), 'HMI_PWR', 'VBAT_HMI', 'PMEG100T20ELP-QX', piny=('A', 'K'))
    xv = 31.0
    a.kreska([(23, Y), (xv, Y)], 'VBAT_HMI')
    for r, x in (('C102', 25.5), ('C103', 28.5)):
        a.kropka((x, Y), 'VBAT_HMI')
        a.dwojnik('C', r, (x, Y), (x, Y - 4), 'VBAT_HMI', 'GND', '10 µF', strona='left'); a.masa((x, Y - 4))
    a.kropka((xv, Y), 'VBAT_HMI')
    a.kreska([(xv, Y), (xv, Y + 2.5)], 'VBAT_HMI')
    a.zewnetrzna((xv, Y + 2.5), 'VBAT_HMI', 'H5 podświetlenie · H6 TJA1043 · H7 pomiar', 'right')

    # ---------------- przetwornica 3,15 V ----------------
    P = a.ic('U101', 'MCP16331', (36.0, 22.0), (7, 7.5), PIN_U1, odstep={'L': 3.0, 'R': 2.6, 'T': 2.5, 'B': 2.5})
    for p_, s_ in {'5': 'VBAT_HMI', '4': 'PWR_EN', '1': 'BUCK_BOOST', '6': 'BUCK_SW', '3': 'BUCK_FB', '2': 'GND'}.items():
        a.pin('U101', p_, s_, P[p_])
    yv = P['5'][1]
    a.kreska([(xv, Y), (xv, yv), P['5']], 'VBAT_HMI'); a.kropka((xv, yv), 'VBAT_HMI')
    a.kreska([P['2'], (P['2'][0], P['2'][1] - 0.8)], 'GND'); a.masa((P['2'][0], P['2'][1] - 0.8))
    ybo, ysw, yfb = P['1'][1], P['6'][1], P['3'][1]
    x0 = P['1'][0]
    xc, xd, xl, xo = x0 + 2.5, x0 + 5.5, x0 + 7.5, x0 + 13.0
    # klucz: C104 między BOOST i SW, D103 z wyjścia
    yd = ybo + 2.6
    a.kreska([P['1'], (xc, ybo)], 'BUCK_BOOST')
    a.kreska([(xc, ybo), (xc, yd), (xl, yd)], 'BUCK_BOOST'); a.kropka((xc, ybo), 'BUCK_BOOST')
    a.dwojnik('C', 'C104', (xc, ybo), (xc, ysw), 'BUCK_BOOST', 'BUCK_SW', '100 nF')
    a.dwojnik('D', 'D103', (xo, yd), (xl, yd), 'VDD3_15', 'BUCK_BOOST', 'BAT46WQ', strona='left', piny=('A', 'K'))
    a.kreska([(xo, yd), (xo, ysw)], 'VDD3_15')
    # SW: D102 i dławik
    a.kreska([P['6'], (xc, ysw)], 'BUCK_SW'); a.kropka((xc, ysw), 'BUCK_SW')
    a.kreska([(xc, ysw), (xd, ysw)], 'BUCK_SW'); a.kropka((xd, ysw), 'BUCK_SW')
    a.kreska([(xd, ysw), (xl, ysw)], 'BUCK_SW')
    a.dwojnik('D', 'D102', (xd, ysw - 4), (xd, ysw), 'GND', 'BUCK_SW', 'PMEG100T20\nELP-QX', strona='left', piny=('A', 'K')); a.masa((xd, ysw - 4))
    a.dwojnik('L', 'L101', (xl, ysw), (xo, ysw), 'BUCK_SW', 'VDD3_15', '15 µH')
    a.kropka((xo, ysw), 'VDD3_15')
    # wyjście
    xe = 77.0
    a.kreska([(xo, ysw), (xe, ysw)], 'VDD3_15')
    for i, x in enumerate((67.0, 70.0, 73.0, 76.0), 5):
        a.kropka((x, ysw), 'VDD3_15')
        a.dwojnik('C', f'C10{i}', (x, ysw), (x, ysw - 4), 'VDD3_15', 'GND', '10 µF', strona='left'); a.masa((x, ysw - 4))
    a.kreska([(xe, ysw), (xe, ysw + 3.5)], 'VDD3_15')
    a.zewnetrzna((xe, ysw + 3.5), 'VDD3_15', 'H2 · H3 · H4 · H6 · H7', 'left')
    # dzielnik
    xr = xo
    yn = ysw - 6.5
    a.dwojnik('R', 'R102', (xr, ysw), (xr, yn), 'VDD3_15', 'BUCK_FB', '47 kΩ\n0,1 %', strona='left')
    a.kropka((xr, yn), 'BUCK_FB')
    a.dwojnik('R', 'R103', (xr, yn), (xr, yn - 4.5), 'BUCK_FB', 'GND', '16 kΩ\n0,1 %', strona='left'); a.masa((xr, yn - 4.5))
    xk = xr - 3.0
    a.kreska([(xr, ysw - 1.0), (xk, ysw - 1.0)], 'VDD3_15'); a.kropka((xr, ysw - 1.0), 'VDD3_15')
    a.dwojnik('C', 'C109', (xk, ysw - 1.0), (xk, yn), 'VDD3_15', 'BUCK_FB', '10 pF', strona='left')
    a.kropka((xk, yn), 'BUCK_FB')
    a.kreska([(xk, yn), (xr, yn)], 'BUCK_FB')
    xf = x0 + 1.2
    a.kreska([P['3'], (xf, yfb), (xf, yn), (xk, yn)], 'BUCK_FB')

    # ---------------- stabilizator 5 V ----------------
    Q = a.ic('U102', 'TLS810D1EJV50', (36.0, 6.0), (9, 6.0), PIN_U2, odstep={'L': 2.6, 'R': 1.9, 'T': 2.0, 'B': 2.0})
    for p_, s_ in {'1': 'VBAT_HMI', '3': 'PWR_EN', '8': 'VDD5_CAN', '4': 'GND', '9': 'GND'}.items():
        a.pin('U102', p_, s_, Q[p_])
    yi = Q['1'][1]
    a.kreska([(xv, yv), (xv, yi)], 'VBAT_HMI'); a.kreska([(xv, yi), Q['1']], 'VBAT_HMI'); a.kropka((xv, yi), 'VBAT_HMI')
    a.kreska([(xv, yi), (27.0, yi)], 'VBAT_HMI')
    a.dwojnik('C', 'C110', (27.0, yi), (27.0, yi - 3.5), 'VBAT_HMI', 'GND', '100 nF', strona='left'); a.masa((27.0, yi - 3.5))
    for p_ in ('4', '9'):
        a.kreska([Q[p_], (Q[p_][0], Q[p_][1] - 0.5)], 'GND'); a.masa((Q[p_][0], Q[p_][1] - 0.5))
    for p_ in ('6', '5'):
        a.nc('U102', p_, Q[p_], 'nieużywane', 'right')
    for p_ in ('2', '7'):
        a.nc('U102', p_, Q[p_], '')
    yq = Q['8'][1]
    a.kreska([Q['8'], (62.0, yq)], 'VDD5_CAN')
    a.kropka((55.0, yq), 'VDD5_CAN')
    a.dwojnik('C', 'C111', (55.0, yq), (55.0, yq - 4), 'VDD5_CAN', 'GND', '2,2 µF'); a.masa((55.0, yq - 4))
    a.zewnetrzna((62.0, yq), 'VDD5_CAN', 'H6 VCC · H7 pomiar', 'right')

    # ---------------- włączanie ----------------
    ye1, ye2, xen = P['4'][1], Q['3'][1], 33.5
    a.kreska([P['4'], (xen, ye1), (xen, ye2)], 'PWR_EN'); a.kreska([(xen, ye2), Q['3']], 'PWR_EN'); a.kropka((xen, ye2), 'PWR_EN')
    ypw = 19.0
    a.kropka((xen, ypw), 'PWR_EN')
    a.kreska([(14.0, ypw), (xen, ypw)], 'PWR_EN')
    a.zewnetrzna((14.0, ypw), 'PWR_EN', 'H6 INH (7) · H5 EN', 'left')
    a.kropka((18.0, ypw), 'PWR_EN')
    a.dwojnik('R', 'R101', (18.0, ypw), (18.0, ypw - 4), 'PWR_EN', 'GND', '22 kΩ'); a.masa((18.0, ypw - 4))
    return opis(a)


def opis(a):
    a.uwagi += [
        'Bez diody TVS na wejściu HMI (decyzja Pawła 31.12.2026): TVS w ECU trzyma ten sam przewód na ≤ 33,8 V, a układy HMI pracują do 42 V: zapas 8,9 V. '
        f'Druga dioda o niższym progu przejęłaby część udaru z ECU: do 13 A przez styk złącza 2 A ({SW} p. 6–7).',
        'Trzy układy zasilania (U101, U102 i sterownik podświetlenia na H5) włącza jeden sygnał PWR_EN — wyjście INH transceivera TJA1043. W uśpieniu INH jest '
        'odłączone, R101 ściąga PWR_EN do masy i zostaje zasilony tylko TJA1043 (H6).',
        'PCB: pętla C102 – U101.VIN – U101.SW – D102 – masa C102 możliwie mała (płyną w niej strome prądy 500 kHz); C104 i D103 tuż przy pinach 1 i 6; '
        'miedź węzła BUCK_SW mała, z dala od BUCK_FB i czujnika światła; R102, R103 i C109 przy pinie 3.',
        'PCB: C101 przy styku 1 złącza, przed D101. Pole U102 (EP) na miedź ≥ 300 mm² z przelotkami do masy; C110 przy pinie 1.',
        'Elementy po stronie tylnej ściany niższe niż 5 mm (produkt.md 8.5): najwyższe tutaj C102, C103 — 2,5 mm.',
    ]
    U = a.uzasadnij
    for p, t in [('5', 'Wejście za diodą D101; C102 i C103 tuż przy pinie (tab. 5-2).'), ('4', 'Włączanie z INH; ≥ 1,9 V włącza, ≤ 0,4 V wyłącza (tab. DC); wewnątrz podciągnięte — stąd R101.'),
                 ('2', 'Masa.'), ('1', 'Zasilanie klucza: C104 do SW, ładowany z 3,15 V przez D103 (rozdz. 4.2.4).'),
                 ('6', 'Węzeł przełączany: L101, D102, C104.'), ('3', 'Napięcie odniesienia 0,8 V — dzielnik R102 / R103 (równanie 5-1).')]:
        U('U101', p, t)
    for p, t in [('1', 'Wejście za D101; praca do 42 V.'), ('3', 'Włączanie z INH: ≥ 2 V włącza, ≤ 0,8 V wyłącza (P_5.3).'), ('4', 'Masa.'), ('9', 'Pole lutownicze pod układem — do masy, chłodzenie (s. 5).'),
                 ('8', 'Wyjście 5 V → VCC transceivera (H6); C111.'), ('6', 'Wyjście resetu nieużywane — karta: zostawić otwarte.'), ('5', 'Czas opóźnienia resetu nieużywany — karta: zostawić otwarte.'),
                 ('2', 'Niepodłączony wewnątrz (s. 5).'), ('7', 'Niepodłączony wewnątrz (s. 5).')]:
        U('U102', p, t)
    S = a.uzasadnij_siec
    for s_, t in [('HMI_PWR', 'Plus 12 V z ECU: klucz Q5401 i bezpiecznik F5401 (arkusz ECU 5.4), styk 1 złącza HMI.'), ('GND', 'Masa HMI (styk 2 złącza).'),
                  ('VDD3_15', 'Wspólna szyna logiki 3,15 V: procesor (H2), BT818Q i pamięć (H3), panel (H4), VIO transceivera (H6), czujniki (H7); ≤ 0,17 A ciągle.')]:
        S(s_, t)
    return a
