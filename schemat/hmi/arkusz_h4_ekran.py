"""Arkusz H4 (HMI) — Ekran: gniazdo taśmy panelu RVT35HITNWC00-B, rezystory linii obrazu, łącze ustawień sterownika ILI9488.

Decyzje Pawła 31.12.2026: panel (produkt.md H.3), gniazdo FH28K-50S-0.5SH (8.5); 1.01.2027: drabinki EXB38V470JV, zamiana grup R i B, pin 50 wprost do masy (rew. B). Wartości: scripts/hmi_linie.py.
Źródła: Riverdi RVT35HITNWC00-B V1.0A (rysunek s. 6, rozdz. 5, 6, 9, 10); ILI9488 V090 (rozdz. 3.3, 4.8.3, 13.4, 17.4.3, 17.4.4);
Bridgetek BRT_000302 v1.2 (rozdz. 4.5, tab. 4-13, 6-4, 6-11) i BRT_000325 v1.0 (płytka producenta ME817EV); Hirose FH28 (s. 2, 3, 6); Panasonic EXB (AOC0000C14).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = 'H4', 'Ekran — gniazdo taśmy, linie obrazu, ustawianie panelu'
REW, DATA = 'C', '2027-01-02'
STATUS = 'DO PRZEGLĄDU — kolejność w 4 drabinkach, piny'
RV, IL, BT = 'RVT35HITNWC00-B', 'ILI9488', 'BRT_000302'
PL = {'R': 'czerwony', 'G': 'zielony', 'B': 'niebieski'}


def _linie():
    """(pin gniazda, nazwa w karcie panelu, sieć przy panelu, sieć z BT818Q, opis). Grupy R i B zamienione: REG_SWIZZLE = 2 (BRT_000302 tab. 4-13)."""
    w = [('7', 'VSYNC', 'Początek obrazu.'), ('8', 'HSYNC', 'Początek linii obrazu.'), ('9', 'PCLK', 'Zegar obrazu, 12 MHz (karta: 10–20 MHz).'), ('10', 'DE', 'Znacznik ważnych punktów obrazu.')]
    w = [(p, n, f'PNL_{n}', f'LCD_{n}', o) for p, n, o in w]
    for db in range(23, -1, -1):
        kol, bit = 'BGR'[db // 8], db % 8
        z = {'R': 'B', 'B': 'R'}.get(kol, kol)
        w.append((str(34 - db), f'DB{db}', f'PNL_DB{db}', f'LCD_{z}{bit}', f'Kolor {PL[kol]}, bit {bit} ({IL} rozdz. 4.8.3).'))
    return w


LINIE = _linie()
OD_EKRANU = ('RN401', 'RN403', 'RN405', 'RN407')   # drabinki po stronie ekranu: widziane z tej strony mają odwrotną kolejność pól, więc linie idą przez nie prosto


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('J401', 'gniazdo taśmy 50 × 0,5 mm', 'FH28K-50S-0.5SH — decyzja Pawła 31.12.2026', 'SMD, styki od spodu',
      'produkt.md 8.5. Dane FH28K (DigiKey): 0,5 A na styk, 50 V, −40…+125 °C, taśma 0,30 mm — taśma panelu ma 0,30 mm. U nas najwyżej 80 mA')
    for i in range(1, 8):
        E(f'RN40{i}', '4 × 47 Ω 5 %', 'EXB38V470JV — decyzja Pawła 1.01.2027', '1206, 8 pól',
          'jw.' if i > 1 else 'Bez nich zegar obrazu cofa się o 0,31 V, z nimi o najwyżej 0,11 V; ustawienie danych 16,9 ns wobec 15 ns (hmi_linie.py p. 2 i 3). Producent daje w tym miejscu 33 Ω (ME817EV). AEC-Q200, −55…+125 °C')
    E('C401', '1 µF 16 V X7R', 'do doboru', '0603', 'Zapas prądu przy panelu; zostaje ≥ 0,63 µF, zapad 32 mV przy 40 mA (hmi_linie.py p. 5)')
    E('C402', '100 nF 16 V X7R', 'do doboru', '0603', 'Szybkie impulsy prądu panelu; tuż przy pinie 2')
    E('R401', '10 kΩ 1 % 0,1 W', 'do doboru', '0603', f'Trzyma panel w resecie, dopóki procesor nie ruszy: upływ 2 µA daje 0,02 V wobec granicy 0,91 V ({IL} rozdz. 13.4)')

    # ---------------- linie obrazu: 7 drabinek po 4 ----------------
    KROK, YG = 1.28, 36.2                      # rząd 0 u góry
    y = lambda i: round(YG - i * KROK, 3)
    lewe = [(p, n, 'L') for p, n, *_ in LINIE]
    prawe = [('1', 'GND'), ('2', 'VCI'), ('3', 'IM0'), ('4', 'IM1'), ('5', 'IM2'), ('6', 'RESET'), ('35', 'TE'), ('36', 'SDO'), ('37', 'SDA'), ('38', 'RD'), ('39', 'WR/SCL'), ('40', 'DCX'),
             ('41', 'CS'), ('42', 'GND'), ('43', 'TP_RESET'), ('44', 'TP_INT'), ('45', 'TP_SDA'), ('46', 'TP_SCL'), ('47', 'TP_VDD'), ('48', 'GND'), ('49', 'LEDA'), ('50', 'LEDK'), ('MP1', 'MP1'), ('MP2', 'MP2')]
    wys = 28 * KROK
    J = a.ic('J401', 'gniazdo taśmy\nekranu 50 pin', (38, y(27) - KROK / 2), (12, wys), lewe + [(p, n, 'R') for p, n in prawe], odstep={'L': KROK, 'R': 1.45, 'T': 2, 'B': 2})
    for k in range(7):
        ref, cztery = f'RN40{k + 1}', LINIE[4 * k:4 * k + 4]
        srodek = (y(4 * k) + y(4 * k + 3)) / 2
        kol = range(3, -1, -1) if ref in OD_EKRANU else range(4)
        Q = a.ic(ref, '4 × 47 Ω', (17, srodek - 2.4), (5, 4.8), [(str(8 - i), f'R{i + 1}', 'L') for i in kol] + [(str(i + 1), f'R{i + 1}', 'R') for i in kol],
                 odstep={'L': KROK, 'R': KROK, 'T': 2, 'B': 2})
        for i, (p, n, sp, sl, op) in enumerate(cztery):
            j = 3 - i if ref in OD_EKRANU else i      # numer rezystora w drabince
            wej, wyj = Q[str(8 - j)], Q[str(j + 1)]
            a.pin(ref, str(8 - j), sl, wej); a.zewnetrzna(wej, sl, 'H3')
            a.pin(ref, str(j + 1), sp, wyj); a.pin('J401', p, sp, J[p]); a.kreska([wyj, J[p]], sp)
            a.tekst((27.0, J[p][1] + 0.18), sp, fontsize=6.5)
            a.uzasadnij(ref, str(8 - j), f'{op} Z układu graficznego (arkusz H3).'); a.uzasadnij(ref, str(j + 1), f'Do panelu, pin {p} taśmy.')
            a.uzasadnij('J401', p, op)

    # ---------------- prawa strona gniazda ----------------
    X1 = 57.0
    def gnd(p):
        a.pin('J401', p, 'GND', J[p]); a.kreska([J[p], (J[p][0] + 1.2, J[p][1])], 'GND'); a.masa((J[p][0] + 1.2, J[p][1]))
    for p in ('42', '48', '50'):
        gnd(p)
    # pin 1: masa u góry, obok niej pin 2 z zasilaniem i pinami trybu
    a.pin('J401', '1', 'GND', J['1']); a.kreska([J['1'], (J['1'][0] + 1.2, J['1'][1])], 'GND'); a.masa((J['1'][0] + 1.2, J['1'][1]), gora=True)
    for p in ('2', '3', '4', '5'):
        a.pin('J401', p, 'VDD3_15', J[p]); a.kreska([J[p], (X1, J[p][1])], 'VDD3_15')
        if p != '5':
            a.kropka((X1, J[p][1]), 'VDD3_15')
    a.kreska([(X1, J['2'][1]), (X1, J['3'][1])], 'VDD3_15'); a.kreska([(X1, J['3'][1]), (X1, J['4'][1])], 'VDD3_15'); a.kreska([(X1, J['4'][1]), (X1, J['5'][1])], 'VDD3_15')
    y2 = J['2'][1]
    a.kreska([(X1, y2), (62.0, y2)], 'VDD3_15'); a.kropka((62.0, y2), 'VDD3_15'); a.kreska([(62.0, y2), (65.6, y2)], 'VDD3_15'); a.kropka((65.6, y2), 'VDD3_15')
    a.kreska([(65.6, y2), (68.0, y2)], 'VDD3_15'); a.zewnetrzna((68.0, y2), 'VDD3_15', 'H1', 'right')
    for ref, x, o in (('C402', 62.0, '100 nF'), ('C401', 65.6, '1 µF')):
        a.dwojnik('C', ref, (x, y2), (x, y2 - 3), 'VDD3_15', 'GND', o, strona='left'); a.masa((x, y2 - 3))
    yr = J['6'][1]
    a.pin('J401', '6', 'LCD_RESET_N', J['6']); a.kreska([J['6'], (56.0, yr)], 'LCD_RESET_N'); a.kropka((56.0, yr), 'LCD_RESET_N'); a.kreska([(56.0, yr), (68.0, yr)], 'LCD_RESET_N')
    a.zewnetrzna((68.0, yr), 'LCD_RESET_N', 'H2', 'right')
    a.dwojnik('R', 'R401', (56.0, yr), (56.0, yr - 1.8), 'LCD_RESET_N', 'GND', '10 kΩ', strona='left'); a.masa((56.0, yr - 1.8))
    a.nc('J401', '35', J['35'], '')
    for p, s in (('36', 'LCD_SDO'), ('37', 'LCD_SDI'), ('39', 'LCD_SCK'), ('40', 'LCD_DCX'), ('41', 'LCD_CS_N')):
        a.pin('J401', p, s, J[p]); a.kreska([J[p], (68.0, J[p][1])], s); a.zewnetrzna((68.0, J[p][1]), s, 'H2', 'right')
    y38 = J['38'][1]
    a.pin('J401', '38', 'VDD3_15', J['38']); a.kreska([J['38'], (68.0, y38)], 'VDD3_15'); a.zewnetrzna((68.0, y38), 'VDD3_15', 'H1', 'right')
    for p in ('43', '44', '45', '46', '47'):
        a.nc('J401', p, J[p], '')
    for p, s in (('49', 'BL_ANODE'),):
        a.pin('J401', p, s, J[p]); a.kreska([J[p], (68.0, J[p][1])], s); a.zewnetrzna((68.0, J[p][1]), s, 'H5', 'right')
    xm = 53.6
    for p in ('MP1', 'MP2'):
        a.pin('J401', p, 'GND', J[p]); a.kreska([J[p], (xm, J[p][1])], 'GND')
    a.kropka((xm, J['MP2'][1]), 'GND'); a.kreska([(xm, J['MP1'][1]), (xm, J['MP2'][1])], 'GND'); a.masa((xm, J['MP2'][1]))
    return uzasadnienia(a)


def uzasadnienia(a):
    a.uwagi += [
        'Numer pinu gniazda = numer żyły taśmy panelu. PCB: gniazdo stoi po stronie ekranu, stykami od spodu; patrząc na nie z góry, z taśmą od dołu, pin 1 jest po PRAWEJ, a znak △ na gnieździe wypada przy pinie 50. '
        'Zgodność sprawdzić na wydruku 1:1 z panelem w ręku, przed zamówieniem płytki.',
        'Grupy czerwona i niebieska są zamienione między układem graficznym a panelem (BT818Q po drugiej stronie płytki niż gniazdo): ścieżki idą równolegle, bez krzyżowania 16 linii. '
        f'Układ ma do tego gotowe ustawienie REG_SWIZZLE = 2 ({BT} tab. 4-13). Kolejność bitów jest zwykła. Decyzja Pawła 1.01.2027.',
        'PCB: drabinki RN401–RN407 między U301 a gniazdem, na przemian po obu stronach płytki; linie nad jednolitą masą, C402 i C401 przy pinie 2. RN401, RN403, RN405 i RN407 są po stronie ekranu, a U301 po drugiej, dlatego ich rezystory idą w odwrotnej kolejności (R4 u góry) i żadna linia się nie krzyżuje.',
        'Program: REG_PCLK_POL = 0 (dane zmieniają się na opadającym zboczu zegara, panel czyta na narastającym), REG_CSPREAD = 1 (kolory przełączają się po kolei, nie wszystkie naraz), wyjścia obrazu 2,5 mA (ustawienie fabryczne). SPI panelu 5 MHz.',
        'Na gotowej płytce zmierzyć zegar obrazu na pinie 9 gniazda (Z73). Gdy cofa się o więcej niż 0,2 V, zmienić wartość drabinek — pola zostają te same.',
    ]
    U = a.uzasadnij
    for p, t in [
        ('1', 'Masa.'), ('2', f'Zasilanie panelu 3,02–3,28 V (karta {RV}: 2,5–3,3 V); C401 i C402.'),
        ('3', 'Wybór łącza: IM2, IM1, IM0 = 111, czyli SPI z czterema liniami (karta rozdz. 9.1, uwaga 2).'), ('4', 'jw. — stan wysoki.'), ('5', 'jw. — stan wysoki.'),
        ('6', 'Reset z procesora (PB12), aktywny niskim; R401 trzyma go do startu programu.'), ('35', f'Wyjście nieużywane — zostaje wolne ({IL} rozdz. 3.3).'),
        ('36', 'Odczyt identyfikatora i stanu panelu (PB14).'), ('37', 'Dane ustawień z procesora (PB15).'), ('38', f'Nieużywany w SPI — na stałe wysoki ({IL} rozdz. 3.3).'),
        ('39', 'Zegar SPI, 5 MHz (PB13).'), ('40', 'Polecenie / dana (PD8).'), ('41', 'Wybór panelu na SPI (PD9).'), ('42', 'Masa.'), ('48', 'Masa.'),
        ('49', 'Podświetlenie, plus (arkusz H5); 80 mA.'), ('50', 'Podświetlenie, minus — wprost do masy, bo prąd diod mierzony jest po stronie plusa (H5). Decyzja Pawła 1.01.2027.'), ('MP1', 'Blaszka mocująca gniazda — masa.'), ('MP2', 'Blaszka mocująca gniazda — masa.')]:
        U('J401', p, t)
    for p in ('43', '44', '45', '46', '47'):
        U('J401', p, 'Dotyk nieużywany (obsługa przyciskami) — bez zasilania i bez połączenia.')
    return a
