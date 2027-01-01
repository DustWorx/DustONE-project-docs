"""Arkusz H8 (HMI) — Złącze główne M12, połączenie metalowej obudowy z masą, diody serwisowe, pola testowe.

Przydział styków: decyzja Pawła 31.12.2026 (produkt.md 8.5). Obudowa przez opornik i kondensator: produkt.md 4.4.1 (O-039).
Obliczenia: scripts/hmi_zlacze.py. Źródła: Amphenol LTW M12A-08PMMP rysunek rev. J; Lite-On LTST-C191KGKT BNS-OD-C131/A4; ST DS12288 Rev 6; ISO 16750-2, ISO 10605.
"""
import sys, os
import schemdraw.elements as elm
from matplotlib.patches import Circle
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = 'H8', 'Złącze główne, obudowa, diody serwisowe, pola testowe'
REW, DATA = 'D', '2027-01-01'
STATUS = 'SPRAWDZONY przez Pawła 1.01.2027'
SP = 'hmi_zlacze.py'
# styk, kolor żyły wtyku, nazwa pinu, sieć w HMI, arkusz, pin J8101 w ECU (None: przewód idzie do przycisków)
STYKI = [('1', 'biały', '+12V', 'HMI_PWR', 'H1 D101', '10'), ('2', 'brązowy', 'GND', 'GND', None, '21'), ('3', 'zielony', 'CANH', 'CANH', 'H6 D601', '9'),
         ('4', 'żółty', 'CANL', 'CANL', 'H6 D601', '20'), ('5', 'szary', 'KEY_GND', 'GND', None, None), ('6', 'różowy', 'KEY_LADDER', 'KEY_LADDER', 'H7 R701 · H6', None),
         ('7', 'niebieski', 'KEY_LED', 'KEY_LED_OUT', 'H7 R714', None), ('8', 'czerwony', 'NC', 'NC', None, None)]
# dioda, opornik, napis na płytce, kolor, przykładowy numer, zasilanie, skąd, kiedy świeci (wybór zestawu: decyzja Pawła 1.01.2027)
DIODY = [('D801', 'R802', '3V15', 'zielona', 'LTST-C191KGKT', 'VDD3_15', 'H1', 'jest zasilanie logiki (bez udziału programu)'),
         ('D802', 'R803', '5V', 'zielona', 'LTST-C191KGKT', 'VDD5_CAN', 'H1', 'jest zasilanie CAN (bez udziału programu)'),
         ('D803', 'R804', 'RUN', 'zielona', 'LTST-C191KGKT', 'LED_RUN', 'H2 PD2 (84)', 'miga, gdy program działa'),
         ('D804', 'R805', 'GFX', 'zielona', 'LTST-C191KGKT', 'LED_GFX', 'H2 PD3 (85)', 'układ graficzny i panel odpowiedziały przy starcie'),
         ('D805', 'R806', 'CAN', 'pomarańczowa', 'LTST-C191KFKT', 'LED_CAN', 'H2 PD4 (86)', 'miga, gdy przychodzą dane z ECU'),
         ('D806', 'R807', 'ERR', 'czerwona', 'SML-D15UWT86C', 'LED_ERR', 'H2 PD5 (87)', 'jest aktywna usterka HMI')]
# pole, sieć, opis na sitodruku, po co
POLA = [('TP801', 'VBAT_HMI', '12V', '12 V za diodą wejściową'), ('TP802', 'VDD3_15', '3V15', 'szyna logiki: 3,02–3,28 V'), ('TP803', 'VDD5_CAN', '5V', '5 V transceivera: 4,9–5,1 V, w uśpieniu 0'),
        ('TP804', 'PWR_EN', 'PWR_EN', 'włączanie zasilania: w pracy ok. napięcia akumulatora, w uśpieniu ≤ 0,28 V'), ('TP805', 'DBG_TX', 'TX', 'komunikaty z programu'),
        ('TP806', 'DBG_RX', 'RX', 'polecenia do programu'), ('TP807', 'GND', 'GND', 'masa przy szynach'), ('TP808', 'GND', 'GND', 'masa przy TX i RX')]


def pole(a, ref, xy, siec, napis):
    """Pole testowe: kółko miedzi bez elementu."""
    a.ax.add_patch(Circle(xy, 0.35, fc='#fde68a', ec='#92400e', lw=1.2, zorder=5))
    a.ax.text(xy[0], xy[1] + 0.55, f'{ref}\n„{napis}”', ha='center', va='bottom', fontsize=7.5)
    a.pin(ref, '1', siec, xy)


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('J801', 'M12 kod A, 8 styków męskich', 'M12A-08PMMP-SF8002 — decyzja Pawła 31.12.2026', 'otwory 8 × 1,0 mm',
      f'Amphenol LTW, rysunek rev. J: 2 A i 30 V na styk, −40…+105 °C, szczelne IP68. U nas najwyżej 0,29 A ({SP} p. 2). Najpierw dokręcić nakrętkę, dopiero potem lutować styki')
    E('H801', 'otwór śruby M3 z polem Ø 7 mm', 'bez zakupu — miedź na płytce', 'otwór metalizowany',
      'Przez śrubę i słupek łączy metalową obudowę z siecią CHASSIS. Jedyny otwór z miedzią; pozostałe bez metalizacji. Przy złączu J801')
    E('C801', '1 µF 50 V X7R', 'do doboru', '1206',
      f'Przejmuje wyładowanie z palca w obudowę: 8 kV podnosi ją tylko o ok. 4 V, a 15 kV o ok. 7 V ({SP} p. 3). Ta sama część co C101')
    E('R801', '1,0 MΩ 1 %', 'do doboru', '0603', f'Rozładowuje C801 w kilka sekund, żeby kolejne wyładowania się nie sumowały. Prądu z ramy nie przepuszcza: ≤ 36 µA ({SP} p. 3)')
    for d, r, napis, kol, nr, siec, skad, opis in DIODY:
        v5 = siec == 'VDD5_CAN'
        E(d, f'LED {kol}', f'dowolna, np. {nr} — wybiera Paweł', '0603', f'„{napis}”: {opis}. Zwykła dioda 0603 w tym kolorze, ok. 2 V (decyzja Pawła 1.01.2027)')
        E(r, '2,2 kΩ 1 %' if v5 else '1,0 kΩ 1 %', 'do doboru', '0603', f'Ogranicza prąd diody {napis} do {"1,2–1,6" if v5 else "0,7–1,6"} mA ({SP} p. 5)')
    for ref, siec, napis, opis in POLA:
        E(ref, 'pole testowe Ø 1,5 mm', 'bez zakupu — miedź na płytce', 'pole od strony ekranu', f'Opis na płytce „{napis}”: {opis}')

    # ================= złącze =================
    PIN = [(n, naz, 'R') for n, _, naz, *_ in STYKI]
    P = a.ic('J801', 'M12A-08PMMP-SF8002\nzłącze główne HMI', (4, 15.5), (13, 19), PIN, odstep={'L': 2, 'R': 2.2, 'T': 2, 'B': 2})
    a.ax.text(10.5, 35.3, 'tylna ściana obudowy, wtyk z wiązki', ha='center', fontsize=8, color='#475569')
    for n, kol, naz, siec, cel, ecu in STYKI:
        x, y = P[n]
        a.ax.text(x - 1.15, y - 0.75, kol, ha='right', va='center', fontsize=6.5, color='#64748b')
        if siec == 'NC':
            a.nc('J801', n, P[n], 'wolny (środkowy)', strona='right'); continue
        a.pin('J801', n, siec, P[n])
        if siec == 'GND':
            a.kreska([(x, y), (x + 2.5, y)], 'GND'); a.masa((x + 2.5, y))
            a.ax.text(x + 3.4, y, 'masa HMI (ECU J8101 styk 21)' if ecu else 'masa przycisków', fontsize=7.5, va='center')
        else:
            a.kreska([(x, y), (x + 2.5, y)], siec); a.zewnetrzna((x + 2.5, y), siec, cel + (f' · ECU J8101 styk {ecu}' if ecu else ' · przyciski'), 'right')

    # ================= obudowa =================
    a.ax.text(47, 35.3, 'Metalowa obudowa', fontsize=9, fontweight='bold')
    xh, yh = 48.0, 31.0
    a.ax.add_patch(Circle((xh, yh), 0.75, fc='#fde68a', ec='#92400e', lw=1.2, zorder=5)); a.ax.add_patch(Circle((xh, yh), 0.38, fc='white', ec='#92400e', lw=1.0, zorder=6))
    a.ax.text(xh, yh + 1.1, 'H801\nśruba M3 do obudowy', ha='center', va='bottom', fontsize=7.5)
    a.pin('H801', '1', 'CHASSIS', (xh + 0.75, yh))
    a.kreska([(xh + 0.75, yh), (53, yh)], 'CHASSIS'); a.kropka((53, yh), 'CHASSIS'); a.kreska([(53, yh), (58, yh)], 'CHASSIS')
    a.ax.text(50.7, yh + 0.3, 'CHASSIS', ha='center', va='bottom', fontsize=7.5)
    a.dwojnik('C', 'C801', (53, yh), (53, yh - 4), 'CHASSIS', 'GND', '1 µF 50 V', strona='left'); a.masa((53, yh - 4))
    a.dwojnik('R', 'R801', (58, yh), (58, yh - 4), 'CHASSIS', 'GND', '1,0 MΩ', strona='left'); a.masa((58, yh - 4))

    # ================= diody serwisowe =================
    a.ax.text(47, 24.6, 'Diody serwisowe (dowolne LED 0603, ok. 2 V)', fontsize=9, fontweight='bold')
    yd = 22.6
    for d, r, napis, kol, nr, siec, skad, opis in DIODY:
        an = f'LED_{napis}_A'
        a.zewnetrzna((48.5, yd), siec, skad, 'left')
        a.d.add(elm.Resistor().endpoints((48.5, yd), (53, yd))); a.pin(r, '1', siec, (48.5, yd)); a.pin(r, '2', an, (53, yd))
        a.ax.text(50.75, yd + 0.4, f'{r}  {"2,2" if siec == "VDD5_CAN" else "1,0"} kΩ', ha='center', va='bottom', fontsize=7)
        a.d.add(elm.LED().endpoints((53, yd), (57, yd))); a.pin(d, 'A', an, (53, yd)); a.pin(d, 'K', 'GND', (57, yd)); a.kreska([(57, yd), (58.5, yd)], 'GND')
        a.ax.text(60, yd, f'{d} „{napis}” {kol}: {opis}', ha='left', va='center', fontsize=7)
        yd -= 2.0
    a.kreska([(58.5, 22.6 - 2.0 * i) for i in range(6)] + [(58.5, 11.9)], 'GND'); a.masa((58.5, 11.9))
    for i in range(1, 6):
        a.kropka((58.5, 22.6 - 2.0 * i), 'GND')

    # ================= pola testowe =================
    a.ax.text(10, 10.6, 'Pola testowe (od strony ekranu)', fontsize=9, fontweight='bold')
    x = 12.0
    for ref, siec, napis, _ in POLA:
        pole(a, ref, (x, 7.0), siec, napis)
        a.kreska([(x, 7.0), (x, 4.6)], siec)
        if siec == 'GND':
            a.masa((x, 4.6)); x += 5.0
        elif siec in ('VBAT_HMI', 'VDD3_15', 'VDD5_CAN'):
            a._punkt((x, 4.6), siec); a.szyny.add(siec); a.d.add(elm.Vdd().at((x, 4.6)).theta(180)); a.ax.text(x, 3.4, siec, ha='center', va='top', fontsize=8); x += 5.5
        else:
            a.zewnetrzna((x, 4.6), siec, {'PWR_EN': 'H6 INH · H1', 'DBG_TX': 'H2 PA9 (70)', 'DBG_RX': 'H2 PA10 (71)'}[siec], 'right'); x += 11.5
    return uzasadnienia(a)


def uzasadnienia(a):
    a.uwagi += [
        'Kolejność styków: obok +12 V leżą tylko masa i podświetlenie przycisków. Gdy do złącza wejdzie woda, +12 V nie ma wprost obok siebie ani CAN, ani drabinki przycisków. Styk 8 jest w środku i zostaje wolny.',
        'Po co opornik i kondensator przy obudowie: obudowa jest metalowa i dotyka jej kierowca. Bez połączenia z masą wyładowanie z palca (8 kV) przeskoczyłoby z obudowy na najbliższy element płytki. '
        f'Połączona wprost stałaby się drugim przewodem masy: 0,1 V różnicy między ramą a ECU przepchnęłoby 2 A przez cienki przewód HMI. C801 przepuszcza tylko krótki impuls, R801 prawie nic ({SP} p. 3).',
        'Obudowa: pod śrubą H801 goły metal. Warstwa anodowania i farba nie przewodzą, więc miejsce pod słupkiem i śrubą trzeba zostawić czyste; pod łeb podkładka sprężysta.',
        'Wyładowania na styki: +12 V przyjmuje C101 (H1), CAN dioda D601 (H6), drabinkę C701, podświetlenie C708 (H7). Ze styku 8 iskra przeskoczy na sąsiedni styk, a każdy sąsiad ma ochronę.',
        'Diody: widać je tylko przy otwartej obudowie. 3V15 i 5V świecą wprost z szyn, więc działają także bez programu; pozostałe zapala procesor. W uśpieniu obie szyny są wyłączone i wszystkie diody gasną. '
        'Diody na 12 V nie ma, bo świeciłaby też w uśpieniu: ok. 1 mA wobec 0,065 mA całego HMI. Można wlutować dowolną LED 0603 ok. 2 V; niebieska i biała potrzebują ok. 3 V i na 3,15 V mogą nie zaświecić.',
        'PA9 i PA10 w stanie wysokim włączają wewnątrz procesora oporniki 5,1 kΩ na PB6 i PB4, dopóki program tego nie wyłączy. W HMI oba te piny są wolne, więc nic się nie dzieje.',
        'PCB: J801 w otworze tylnej ściany, elementy obok niższe niż 5 mm, pod kołnierzem nic. C801 i R801 pod złączem M12, połączone z H801 szerokim polem miedzi, krótko do masy. Diody w jednym rzędzie na stronie od ekranu (decyzja Pawła 1.01.2027: tył zasłania ściana), z opisem i zaznaczoną katodą; na czujnik światła dają ok. 0,4 lx wobec progu 10 lx (szacunek). Pola testowe obok diod, z opisem na płytce; między VBAT_HMI a sąsiednim polem co najmniej 2 mm, żeby końcówka miernika ich nie zwarła. '
        'Żadnych pól na szybkich liniach ekranu i kwarcach — ich przebieg zmieniłby się od samego pola.',
    ]
    for n, kol, naz, siec, cel, ecu in STYKI:
        a.uzasadnij('J801', n, {'1': 'Zasilanie z ECU przez bezpiecznik F5401 (0,75 A).', '2': 'Masa HMI; wraca nią cały prąd.', '3': 'CAN, para ze stykiem 4.', '4': 'CAN, para ze stykiem 3; z drugiej strony ma masę.',
                                '5': 'Masa przycisków: osobny styk, żeby do kierownicy szły trzy przewody z jednego miejsca.', '6': 'Drabinka przycisków.', '7': 'Plus podświetlenia przycisków, 40 mA.',
                                '8': 'Wolny, żyła we wtyku zaizolowana.'}[n])
    for s, t in [('GND', 'Masa HMI.'), ('HMI_PWR', '12 V z ECU, przed diodą D101 (H1).'), ('CANH', 'Linia CAN do transceivera (H6).'), ('CANL', 'Linia CAN do transceivera (H6).'),
                 ('KEY_LADDER', 'Drabinka przycisków (H7) i budzenie (H6).'), ('KEY_LED_OUT', 'Podświetlenie przycisków (H7).'),
                 ('CHASSIS', f'Metalowa obudowa: dla krótkich impulsów połączona z masą przez C801, dla prądu stałego odcięta przez 1 MΩ ({SP} p. 3).'),
                 *[(s_, f'Dioda {n_}: stan wysoki świeci; przy starcie pin nic nie wymusza, dioda zgaszona.') for _, _, n_, _, _, s_, _, _ in DIODY if s_.startswith('LED_')],
                 *[(f'LED_{n_}_A', f'Między opornikiem {r_} a diodą {d_}.') for d_, r_, n_, *_ in DIODY],
                 ('VBAT_HMI', '12 V za diodą D101 (H1) — pomiar.'), ('VDD3_15', 'Szyna logiki (H1) — pomiar i dioda D801.'), ('VDD5_CAN', '5 V transceivera (H1) — pomiar i dioda D802.'),
                 ('PWR_EN', 'Wyjście INH transceivera (H6) włącza zasilanie (H1) — pomiar.'), ('DBG_TX', 'Komunikaty z programu: 3,15 V, przejściówka USB–UART 3,3 V.'),
                 ('DBG_RX', 'Polecenia do programu; program włącza podciąganie w pinie, żeby wejście nie wisiało.')]:
        a.uzasadnij_siec(s, t)
    return a
