"""Arkusz H7 (HMI) — Przyciski i ich podświetlenie, pomiary napięć i temperatury, czujnik światła.

Decyzje Pawła 1.01.2027: drabinka zasilana na stałe przez 2,2 kΩ; VBAT_SENSE jest też odniesieniem dla przycisków (bez osobnego pomiaru);
podświetlenie przycisków ze źródła prądowego TLD1114-1EP, 40 mA. Obliczenia: scripts/hmi_przyciski.py, scripts/drabinka_hmi.py.
Źródła: Infineon TLD1114-1EP Rev. 1.20; Vishay VEML6031X00 80007 Rev. 1.4; onsemi BVSS138LT1G; ST DS12288 Rev 6; produkt.md 8.3.
"""
import sys, os
import schemdraw.elements as elm
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = 'H7', 'Przyciski, pomiary, czujnik światła'
REW, DATA = 'B', '2027-01-02'
STATUS = 'SPRAWDZONY przez Pawła 2.01.2027'
SP = 'hmi_przyciski.py'
TL = 'Infineon TLD1114-1EP Rev. 1.20'
VE = 'Vishay VEML6031X00 80007 Rev. 1.4'
PIN_U = [('9', 'VS', 'L'), ('8', 'EN', 'L'), ('6', 'PWMI', 'L'), ('4', 'IN_SET', 'L'), ('5', 'CFG', 'L'), ('2', 'OUT_SET', 'L'),
         ('13', 'OUTL', 'R'), ('12', 'OUTH', 'R'), ('10', 'PWR_SHG', 'R'), ('11', 'PWR_SHS', 'R'), ('14', 'ERRN', 'R'), ('1', 'NC', 'R'), ('3', 'NC', 'R'),
         ('7', 'GND', 'B'), ('15', 'EP', 'B')]


def mosfet(a, ref, dren, siec_d, siec_s, siec_g, opis):
    """N-MOSFET pionowo: dren u góry, źródło na dole, bramka z lewej. SOT-23: 1 G, 2 S, 3 D. Zwraca (źródło, bramka)."""
    e = elm.NFet(bulk=True).scale(1.8).anchor('drain').at(dren).theta(0).reverse()
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, (px, py), dx, dy in (('3 D', A['drain'], 0.2, -0.35), ('2 S', A['source'], 0.2, 0.05), ('1 G', A['gate'], -0.5, 0.25)):
        a.ax.text(px + dx, py + dy, lit, fontsize=6.5, color='#1d4ed8', ha='left', va='bottom')
    a.ax.text(A['drain'][0] + 0.9, (A['drain'][1] + A['source'][1]) / 2, f'{ref}\n{opis}', fontsize=7.5, va='center')
    a.ic_piny[ref], a.ic_nazwy[ref] = {'1', '2', '3'}, {'1': 'G', '2': 'S', '3': 'D'}
    a.pin(ref, '3', siec_d, A['drain']); a.pin(ref, '2', siec_s, A['source']); a.pin(ref, '1', siec_g, A['gate'])
    return A['source'], A['gate']


def do_masy(a, rodzaj, ref, xy, siec, opis, strona, dl=3.2):
    x, y = xy
    a.dwojnik(rodzaj, ref, (x, y), (x, y - dl), siec, 'GND', opis, strona=strona); a.masa((x, y - dl))


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    # --- przyciski ---
    E('R701', '2,2 kΩ 1 % 0,5 W', 'ERJ-P06F2201V', '0805',
      f'Trzyma drabinkę na poziomie akumulatora, w pracy i w uśpieniu (decyzja Pawła 1.01.2027). Zwarty kabel: 0,15 W przy 18 V, 0,54 W przez 0,4 s przy zrzucie 35 V ({SP} p. 1). Wersja na impulsy')
    E('C701', '1 µF 50 V X7R', 'do doboru', '1206', f'Przyjmuje wyładowanie z przewodu: 8 kV podnosi napięcie najwyżej o 5,3 V. Wygładza też drgania styku ({SP} p. 1). Przy złączu')
    for r, t in (('R702', f'Z R703 dzieli przez 6: 18 V → 3,0 V, pod zakresem pomiaru 3,02 V ({SP} p. 2). 0,1 %, bo przycisk poznaje się po stosunku dwóch takich dzielników'), ('R704', 'jw., z R705')):
        E(r, '100 kΩ 0,1 %', 'do doboru', '0603', t)
    for r in ('R703', 'R705'):
        E(r, '20 kΩ 0,1 %', 'ERA-3AEB203V', '0603', 'jw.')
    for r in ('Q701', 'Q702'):
        E(r, 'MOSFET N 50 V', 'BVSS138LT1G — jak w ECU', 'SOT-23', 'jw.' if r == 'Q702' else
          f'Odłącza dzielnik w uśpieniu (bramka na 5 V, które wtedy znika): 1 µA zamiast 240 µA. Ogranicza też pin procesora do 4,4 V przy zrzucie 35 V ({SP} p. 2)')
    for r in ('C702', 'C703'):
        E(r, '100 nF 16 V X7R', 'do doboru', '0603', 'jw.' if r == 'C703' else 'Zapas ładunku dla przetwornika i filtr 1,7 ms; oba dzielniki mają taki sam, żeby tętnienie akumulatora skracało się w stosunku')
    # --- 5 V i temperatura ---
    E('R706', '10 kΩ 1 %', 'do doboru', '0603', 'Z R707 dzieli 5 V na pół: 2,5 V na pinie')
    E('R707', '10 kΩ 1 %', 'do doboru', '0603', 'jw.')
    E('C704', '100 nF 16 V X7R', 'do doboru', '0603', 'Zapas ładunku dla przetwornika')
    E('R708', '10 kΩ 1 %', 'do doboru', '0603', f'Z RT701 tworzy dzielnik z VDDA. Zwykły 1 % wystarcza: przy 70 °C cały błąd ≤ 1,9 K ({SP} p. 3)')
    E('RT701', 'NTC 10 kΩ ±1 %', 'NTCGS163JF103FT8 — jak w ECU', '0603', 'Opornik malejący z temperaturą: 10 kΩ przy 25 °C, 2,2 kΩ przy 70 °C. AEC-Q200; na płytce od strony panelu (granica 70 °C)')
    E('C705', '100 nF 16 V X7R', 'do doboru', '0603', 'jak C704')
    # --- czujnik światła ---
    E('U701', 'VEML6031X00', 'VEML6031X00 — produkt.md H.9', '2,67×2,45 mm',
      f'{VE} (AEC-Q100): 2,5–3,6 V, −40…+110 °C, do 172 000 lx; w pełnym słońcu ok. 100 000. Adres 0x29. Z niego jasność ekranu i przycisków')
    for r in ('R709', 'R710'):
        E(r, '4,7 kΩ 1 %', 'do doboru', '0603', 'jw.' if r == 'R710' else f'Podnoszą linie I2C, bo układy umieją je tylko ściągać w dół. Karta: 2,2–4,7 kΩ; narastanie 0,4 µs wobec 1 µs ({SP} p. 5)')
    E('C706', '100 nF 16 V X7R', 'do doboru', '0603', f'{VE} rys. 10: 100 nF przy pinie VDD')
    # --- podświetlenie przycisków ---
    E('U702', 'TLD1114-1EP', 'TLD11141EPXUMA1 — decyzja Pawła 1.01.2027', 'TSDSO-14 z polem',
      f'{TL} (AEC-Q100): źródło prądowe 5,5–40 V. Trzyma 40 mA niezależnie od napięcia akumulatora; zwarcie przewodu do masy znosi bez końca ({SP} p. 4)')
    E('R711', '27,4 kΩ 1 %', 'ERJ-3EKF2742V', '0603', f'Ustala prąd: 900 · 1,22 V / 27,4 kΩ = 40 mA, w skrajnościach 36–45 mA ({TL} tab. 7, 8)')
    E('R712', '10 kΩ 1 %', 'do doboru', '0603', f'{TL} rozdz. 6.1: ERRN musi być podciągnięty, niski wyłącza wyjście')
    E('R713', '100 kΩ 1 %', 'do doboru', '0603', 'Trzyma EN nisko, dopóki program nie ruszy — podświetlenie zgaszone')
    E('C707', '100 nF 50 V X7R', 'do doboru', '0603', 'Przy pinie VS')
    E('R714', '22 Ω 1 %', 'ERJ-3EKF22R0V', '0603', f'Oddziela wyjście układu od C708 i od wyładowań z przewodu; 0,9 V i 44 mW ({SP} p. 4)')
    E('C708', '4,7 µF 50 V X7R', 'do doboru', '1210', f'Wyładowanie −8 kV zostawia na przewodzie −0,8 V, a wyjście U702 znosi −1 V; z 1 µF byłoby −3,9 V ({SP} p. 4). Przy złączu')

    # ================= drabinka i jej dzielnik =================
    YL = 32.0
    a.zasilanie((14, 36.3), 'VBAT_HMI')
    a.dwojnik('R', 'R701', (14, 36.3), (14, YL), 'VBAT_HMI', 'KEY_LADDER', '2,2 kΩ 0,5 W'); a.kropka((14, YL), 'KEY_LADDER')
    a.kreska([(12, YL), (14, YL)], 'KEY_LADDER'); a.zewnetrzna((12, YL), 'KEY_LADDER', 'H8 styk 6 · H6', 'left')
    do_masy(a, 'C', 'C701', (14, YL), 'KEY_LADDER', '1 µF', 'left')
    a.kreska([(14, YL), (22.5, YL)], 'KEY_LADDER')

    def dzielnik(x, yg, zr, r_g, q, r_d, c, srodek, wyj, cel):
        a.dwojnik('R', r_g, (x, yg), (x, yg - 3.6), zr, srodek, '100 kΩ 0,1 %')
        s, g = mosfet(a, q, (x, yg - 3.6), srodek, wyj, 'VDD5_CAN', 'BVSS138L')
        yw = s[1] - 0.8
        a.kreska([g, (g[0] - 1.0, g[1]), (g[0] - 1.0, g[1] + 1.0)], 'VDD5_CAN'); a.zasilanie((g[0] - 1.0, g[1] + 1.0), 'VDD5_CAN')
        a.kreska([s, (x, yw)], wyj); a.kropka((x, yw), wyj)
        do_masy(a, 'R', r_d, (x, yw), wyj, '20 kΩ 0,1 %', 'right')
        a.kreska([(x, yw), (x + 2.6, yw)], wyj); a.kropka((x + 2.6, yw), wyj)
        do_masy(a, 'C', c, (x + 2.6, yw), wyj, '100 nF', 'left')
        a.kreska([(x + 2.6, yw), (x + 5.0, yw)], wyj); a.zewnetrzna((x + 5.0, yw), wyj, cel, 'right')

    dzielnik(22.5, YL, 'KEY_LADDER', 'R702', 'Q701', 'R703', 'C702', 'KEY_DIV', 'KEY_NODE', 'H2 PC0 (15)')
    a.zasilanie((43.5, 33.5), 'VBAT_HMI'); a.kreska([(43.5, 33.5), (43.5, YL)], 'VBAT_HMI')
    dzielnik(43.5, YL, 'VBAT_HMI', 'R704', 'Q702', 'R705', 'C703', 'VBAT_DIV', 'VBAT_SENSE', 'H2 PC2 (17)')

    # ================= 5 V i temperatura =================
    def pomiar(x, y0, zr, gora, og, dol, od, c, siec, cel, rodz='R'):
        if zr == 'VDDA':
            a.zewnetrzna((x, y0), zr, 'H2 FB201', 'left')
        else:
            a.zasilanie((x, y0), zr)
        a.dwojnik('R', gora, (x, y0), (x, y0 - 3.4), zr, siec, og, strona='right'); yw = y0 - 3.4; a.kropka((x, yw), siec)
        do_masy(a, rodz, dol, (x, yw), siec, od, 'right')
        a.kreska([(x, yw), (x + 2.6, yw)], siec); a.kropka((x + 2.6, yw), siec); do_masy(a, 'C', c, (x + 2.6, yw), siec, '100 nF', 'left')
        a.kreska([(x + 2.6, yw), (x + 5.0, yw)], siec); a.zewnetrzna((x + 5.0, yw), siec, cel, 'right')

    pomiar(63.5, 36.3, 'VDD5_CAN', 'R706', '10 kΩ', 'R707', '10 kΩ', 'C704', 'V5_SENSE', 'H2 PA9 (70)')
    pomiar(63.5, 26.8, 'VDDA', 'R708', '10 kΩ', 'RT701', 'NTC 10 kΩ', 'C705', 'TEMP_PANEL', 'H2 PB2 (34)')

    # ================= podświetlenie przycisków =================
    P = a.ic('U702', 'TLD1114-1EP\nźródło prądowe', (20.5, 2.6), (11.5, 12.6), PIN_U, odstep={'L': 2.0, 'R': 1.7, 'T': 2.5, 'B': 3.0})
    for p, s in {'9': 'VBAT_HMI', '8': 'KEY_LED_PWM', '6': 'GND', '4': 'KEY_LED_SET', '13': 'KEY_LED_DRV', '14': 'KEY_LED_ERR_N', '7': 'GND', '15': 'GND'}.items():
        a.pin('U702', p, s, P[p])
    for p in ('7', '15'):
        a.masa(P[p])
    for p, st in (('5', 'left'), ('2', 'left'), ('12', 'right'), ('10', 'right'), ('11', 'right'), ('1', 'right'), ('3', 'right')):
        a.nc('U702', p, P[p], '', strona=st)
    x, y = P['9']
    a.kreska([(x, y), (17.5, y)], 'VBAT_HMI'); a.kropka((17.5, y), 'VBAT_HMI'); a.kreska([(17.5, y), (17.5, y + 1.6)], 'VBAT_HMI'); a.zasilanie((17.5, y + 1.6), 'VBAT_HMI')
    a.kreska([(17.5, y), (15.3, y)], 'VBAT_HMI'); a.kreska([(15.3, y), (15.3, y + 1.6)], 'VBAT_HMI')
    a.dwojnik('C', 'C707', (15.3, y + 1.6), (12.5, y + 1.6), 'VBAT_HMI', 'GND', '100 nF'); a.masa((12.5, y + 1.6))
    x, y = P['8']
    a.kreska([(x, y), (14.0, y)], 'KEY_LED_PWM'); a.kropka((14.0, y), 'KEY_LED_PWM'); a.kreska([(14.0, y), (12.0, y)], 'KEY_LED_PWM')
    a.zewnetrzna((12.0, y), 'KEY_LED_PWM', 'H2 PC7 (66)', 'left')
    do_masy(a, 'R', 'R713', (14.0, y), 'KEY_LED_PWM', '100 kΩ', 'right')
    x, y = P['6']; a.kreska([(x, y), (x - 0.8, y)], 'GND'); a.masa((x - 0.8, y))
    x, y = P['4']; a.kreska([(x, y), (16.5, y)], 'KEY_LED_SET'); do_masy(a, 'R', 'R711', (16.5, y), 'KEY_LED_SET', '27,4 kΩ', 'right')
    x, y = P['13']
    a.kreska([(x, y), (34.5, y)], 'KEY_LED_DRV')
    a.dwojnik('R', 'R714', (34.5, y), (37.5, y), 'KEY_LED_DRV', 'KEY_LED_OUT', '22 Ω'); a.kropka((37.5, y), 'KEY_LED_OUT')
    do_masy(a, 'C', 'C708', (37.5, y), 'KEY_LED_OUT', '4,7 µF', 'left')
    a.kreska([(37.5, y), (39.5, y)], 'KEY_LED_OUT'); a.zewnetrzna((39.5, y), 'KEY_LED_OUT', 'H8 styk 7', 'right')
    x, y = P['14']
    a.kreska([(x, y), (35.0, y)], 'KEY_LED_ERR_N')
    a.dwojnik('R', 'R712', (35.0, y), (35.0, y + 3.2), 'KEY_LED_ERR_N', 'VDD3_15', '10 kΩ', strona='left'); a.zasilanie((35.0, y + 3.2), 'VDD3_15')

    # ================= czujnik światła =================
    Q = a.ic('U701', 'VEML6031X00\nczujnik światła', (52.5, 5.0), (9.5, 7), [('5', 'SCL', 'R'), ('2', 'SDA', 'R'), ('3', 'INT', 'R'), ('6', 'VDD', 'L'), ('1', 'GND', 'B'), ('4', 'GND', 'B')],
             odstep={'L': 2.0, 'R': 2.0, 'T': 2, 'B': 2.5})
    for p, s in {'5': 'I2C_SCL', '2': 'I2C_SDA', '6': 'VDD3_15', '1': 'GND', '4': 'GND'}.items():
        a.pin('U701', p, s, Q[p])
    for p in ('1', '4'):
        a.masa(Q[p])
    a.nc('U701', '3', Q['3'], '', strona='right')
    x, y = Q['6']
    a.kreska([(x, y), (49.5, y)], 'VDD3_15'); a.kropka((49.5, y), 'VDD3_15'); a.kreska([(49.5, y), (49.5, y + 1.6)], 'VDD3_15'); a.zasilanie((49.5, y + 1.6), 'VDD3_15')
    do_masy(a, 'C', 'C706', (49.5, y), 'VDD3_15', '100 nF', 'right')
    for p, xr, s, r, cel in (('5', 68.0, 'I2C_SCL', 'R709', 'H2 PA15 (78)'), ('2', 64.0, 'I2C_SDA', 'R710', 'H2 PB7 (94)')):
        x, y = Q[p]
        a.kreska([(x, y), (xr, y)], s); a.kropka((xr, y), s); a.kreska([(xr, y), (69.5, y)], s)
        a.zewnetrzna((69.5, y), s, cel, 'right')
        a.dwojnik('R', r, (xr, y), (xr, 15.0), s, 'VDD3_15', '4,7 kΩ', strona='left'); a.zasilanie((xr, 15.0), 'VDD3_15')
    return uzasadnienia(a)


def uzasadnienia(a):
    a.uwagi += [
        'Jak poznać przycisk: każdy przycisk zwiera inny opornik do masy (2,26 kΩ, 1,50 kΩ, 499 Ω, 118 Ω — w obudowie na kierownicy), więc węzeł drabinki spada do innego ułamka napięcia akumulatora. '
        'Procesor dzieli KEY_NODE przez VBAT_SENSE: stosunek nie zależy od tego, czy akumulator ma 11 V czy 14 V. Poznaje każdy pojedynczy przycisk; kilku naraz nie wykonuje, a przycisk z najmniejszym opornikiem wygrywa z pozostałymi.',
        'W uśpieniu: 5 V znika, Q701 i Q702 rozłączają dzielniki, EN jest niskie. Z drabinki prąd nie płynie, dopóki nikt nie naciśnie przycisku; wtedy węzeł spada i budzi transceiver (H6).',
        'Dzielnik węzła (120 kΩ do masy) lekko obciąża drabinkę: bez przycisku stosunek wynosi 0,98, nie 1,00 — uwzględnione w oknach (drabinka_hmi.py).',
        'Podświetlenie przycisków: procesor steruje EN impulsami 200 Hz. W obudowie przycisków dwie gałęzie po dwie białe diody z opornikiem 47 Ω dostają po 20 mA. Zwarcie przewodu do masy albo przerwa nie szkodzi płytce.',
        'U702: PWMI do masy celowo — jego próg „wysoki” to do 3,0 V, a szyna ma najmniej 3,02 V. EN ma próg 1,8 V. Wyjście OUTL i otwarty CFG: dokładniejszy zakres 30–180 mA.',
        'PCB: C701 i C708 przy złączu J801; Q701, Q702 i dzielniki przy procesorze; R711 przy pinie 4. RT701 od strony panelu, z dala od U101 i U501. U701 patrzy w tę samą stronę co ekran — miejsce i otwór w obudowie ustalić z Pawłem przy płytce.',
    ]
    U = a.uzasadnij
    for p, t in [('9', 'Zasilanie z VBAT_HMI, 5,5–40 V; 100 nF przy pinie. Ma ochronę przed odwrotną biegunowością.'), ('8', 'EN: wprost z PC7; próg 1,4–1,8 V. Niski = uśpienie, ≤ 2 µA.'),
                 ('6', f'PWMI nieużywany — do masy ({TL} rozdz. 2.2).'), ('4', 'R711 ustala prąd wyjścia.'), ('5', 'CFG otwarty: dokładniejszy zakres małych prądów (tab. 5).'),
                 ('2', 'OUT_SET: do łączenia kilku takich układów; nieużywany, otwarty.'), ('13', 'Wyjście dla 30–180 mA; przez R714 na styk 7.'), ('12', 'Wyjście dla dużych prądów; nieużywane, otwarte.'),
                 ('10', 'Zewnętrzny tranzystor mocy — niepotrzebny, otwarte.'), ('11', 'jw.'), ('14', 'Zgłasza tylko przegrzanie; podciągnięty, bo niski wyłącza wyjście. Bez połączenia z procesorem.'),
                 ('1', 'Niepodłączony w układzie — zostaje otwarty.'), ('3', 'jw.'), ('7', 'Masa.'), ('15', 'Pole chłodzące do masy, z przelotkami.')]:
        U('U702', p, t)
    for p, t in [('6', 'Zasilanie 3,15 V (2,5–3,6 V).'), ('5', 'Zegar I2C z PA15.'), ('2', 'Dane I2C do PB7.'), ('3', 'Przerwanie nieużywane — procesor sam pyta o jasność kilka razy na sekundę.'), ('1', 'Masa.'), ('4', 'Masa.')]:
        U('U701', p, t)
    for q, co in (('Q701', 'drabinki'), ('Q702', '12 V')):
        U(q, '1', 'Bramka na 5 V: w pracy załączony, w uśpieniu wyłączony.'); U(q, '2', f'Do pinu procesora; dzielnik {co}.'); U(q, '3', 'Z górnego opornika dzielnika.')
    for s, t in [('GND', 'Masa HMI.'), ('VBAT_HMI', '12 V za diodą D101 (H1).'), ('VDD5_CAN', '5 V ze stabilizatora U102 (H1); w uśpieniu wyłączone.'), ('VDDA', 'Zasilanie części pomiarowej procesora (H2).'),
                 ('KEY_LADDER', 'Przewód do przycisków i budzenie transceivera (H6).'),
                 ('KEY_LED_OUT', 'Przewód podświetlenia przycisków, 40 mA; C708 i R714 przyjmują wyładowania z przewodu (hmi_przyciski.py p. 4).'),
                 ('TEMP_PANEL', 'Temperatura przy panelu: dzielnik R708 i termistora RT701, zasilany z VDDA jak przetwornik — wahania zasilania się znoszą.'),
                 ('V5_SENSE', 'Połowa szyny 5 V transceivera (2,5 V) do PA9; ten pin znosi 5 V, gdyby R707 pękł (H2).')]:
        a.uzasadnij_siec(s, t)
    return a
