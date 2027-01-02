"""Arkusz H5 (HMI) — Podświetlenie ekranu: sterownik TLD5097EP w układzie SEPIC, dławik sprzężony, pomiar prądu diod, ochrona przed przepięciem.

Decyzje Pawła 31.12.2026: TLD5097EPXUMA1, DMN10H220LQ-7, SRF0703HA-100M (produkt.md 8.4); 1.01.2027: diody jak na H1, odcięcie przy ok. 21 V,
minus diod (pin 50 taśmy) wprost do masy na H4. Wartości: scripts/podswietlenie.py.
Źródła: Infineon TLD5097EP Rev. 1.00 (rys. 12, 16, 21; tab. 6, 9, 11); Bourns SRF0703HA REV. 10/26; Diodes DMN10H220LQ DS39122 Rev. 2-2; Riverdi RVT35HITNWC00-B Rev 1.2.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from arkusz import Arkusz
import schemdraw.elements as elm

NR, TYTUL = 'H5', 'Podświetlenie ekranu — przetwornica 80 mA'
REW, DATA = 'C', '2027-01-02'
STATUS = 'SPRAWDZONY przez Pawła 2.01.2027'
SP = 'podswietlenie.py'
TL = 'Infineon TLD5097EP Rev. 1.00'
PIN_U = [('14', 'IN', 'L'), ('13', 'EN/PWMI', 'L'), ('5', 'ST', 'L'), ('10', 'SET', 'L'), ('8', 'COMP', 'L'), ('11', 'FREQ/SYNC', 'L'),
         ('2', 'SWO', 'R'), ('4', 'SWCS', 'R'), ('3', 'SGND', 'R'), ('9', 'OVFB', 'R'), ('6', 'FBH', 'R'), ('7', 'FBL', 'R'), ('1', 'IVCC', 'R'),
         ('12', 'GND', 'B'), ('15', 'EP', 'B')]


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


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('U501', 'TLD5097EP', 'TLD5097EPXUMA1 — decyzja Pawła 31.12.2026', 'TSDSO-14 z polem',
      f'{TL} (AEC-Q100): wejście 4,5–45 V, wyłączony ≤ 10 µA. Steruje kluczem Q501 tak, żeby prąd diod był stały; produkt.md 8.4')
    E('Q501', 'MOSFET N 100 V 0,25 Ω', 'DMN10H220LQ-7 — decyzja Pawła 31.12.2026', 'SOT-23',
      f'Klucz: 400 tys. razy na sekundę ładuje dławik. Widzi ≤ 53 V, przy usterce z drganiami ≤ 85 V; kryształ ≤ 97 °C ({SP} p. 5 i 6). AEC-Q101')
    E('L501', '2 × 10 µH', 'SRF0703HA-100M — decyzja Pawła 31.12.2026', '7,6×7,6 mm',
      f'Dwa uzwojenia na jednym rdzeniu: 1–3 i 2–4, początki 1 i 2 (karta s. 1). Szczyt w pracy ≤ 1,13 A, przy usterce 2,07 A, nasycenie 2,10 A na gorąco ({SP} p. 2)')
    E('D501', 'Schottky 100 V 2 A', 'PMEG100T20ELP-QX — jak D101, decyzja Pawła 1.01.2027', 'CFP5',
      f'Przepuszcza energię dławika na wyjście i nie pozwala jej wrócić. Wstecznie ≤ 59 V, średnio 80 mA ({SP} p. 6)')
    E('D502', 'Schottky 100 V 0,15 A', 'BAT46WQ-7-F — jak D103, decyzja Pawła 1.01.2027', 'SOD-123',
      f'Z R509 podaje na wejścia pomiarowe ok. 3,4 V, zanim przetwornica ruszy (karta: ≥ 3 V; rys. 21: DPOL, RPOL). W pracy zatkana')
    E('C501', '10 µF 50 V X7S', 'do doboru', '1210', 'Zapas prądu na wejściu, przy U501 i L501. Jak C102 i C103 na H1; razem na 12 V 31 µF ≤ 47 µF')
    E('C502', '4,7 µF 50 V X7R', 'do doboru', '1210',
      f'Przenosi energię z pierwszego uzwojenia na drugie i oddziela wyjście od wejścia: zwarcie na wyjściu nie dostaje prądu wprost z 12 V. Zostaje ≥ 2,1 µF przy 18 V, ≥ 1,06 µF przy 35 V — tak liczona symulacja ({SP} p. 4)')
    for r in ('C503', 'C504'):
        E(r, '4,7 µF 50 V X7R', 'do doboru', '1210', 'jw.' if r == 'C504' else
          f'Wygładza prąd diod między taktami. Razem 4,2–9,0 µF pod napięciem; dla obu krańców pętla stabilna, zapas fazy ≥ 74° ({SP} p. 3)')
    E('R501', '82 mΩ 1 %', 'ERJ-8BWFR082V', '1206', f'Pomiar prądu klucza: sterownik wyłącza go przy 130–170 mV, czyli 1,31–2,07 A — ponad szczyt w pracy, pod nasyceniem L501 ({TL} P_5.2.6). Straty 22 mW')
    for r in ('R502', 'R503'):
        E(r, '7,5 Ω 1 %', 'CRCW06037R50FKEA', '0603', 'jw.' if r == 'R503' else
          'Pomiar prądu diod: razem 3,75 Ω, a sterownik trzyma na nich 0,300 V, więc prąd 80 mA (± 3 %; P_5.2.1). Dwa równolegle, bo pojedynczego 3,74 Ω nie ma na stanie; przerwa w jednym daje połowę jasności zamiast ciemnego ekranu. Ciepło 12 mW w każdym wobec 100 mW (Vishay 20035, 14-Apr-2026, s. 1–2)')
    E('R504', '14,3 kΩ 1 %', 'ERJ-3EKF1432V', '0603', 'Takt 400 kHz (wzór 6.1); z odchyłką układu 333–467 kHz')
    E('R505', '4,7 kΩ 1 %', 'do doboru', '0603', f'Z C505 ustala, jak szybko układ poprawia prąd: zapas fazy ≥ 74° przy zalecanych 60° ({SP} p. 3)')
    E('C505', '220 nF 16 V X7R', 'C0603C224K4RACAUTO', '0603', 'Z R505 ustala szybkość regulacji prądu diod')
    E('R506', '10 Ω 1 %', 'AC0603FR-0710RL', '0603', f'Spowalnia bramkę: zbocza 14–27 ns zamiast kilku, mniej zakłóceń; strat nie przybywa ponad założone ({SP} p. 6)')
    E('R507', '100 kΩ 1 %', 'do doboru', '0603', f'Z R508 odcina przetwornicę przy 20,2–22,6 V na wyjściu (próg 1,21–1,29 V, P_9.2.5); diody potrzebują ≤ 18,3 V w −40 °C. Decyzja Pawła 1.01.2027 ({SP} p. 6)')
    E('R508', '6,2 kΩ 1 %', 'AC0603FR-076K2L', '0603', 'jw.')
    E('R509', '10 kΩ 1 %', 'do doboru', '0603', 'Z D502 podaje napięcie na start; wartość z karty (RPOL, rys. 21 i 22)')
    E('C506', '1 µF 16 V X7R', 'do doboru', '0603', 'Zasilanie bramki 5 V: karta 0,47–100 µF (P_8.1.4), zostaje ≥ 0,57 µF. Tuż przy pinie 1')
    E('R510', '2,2 kΩ 1 %', 'do doboru', '0603', f'Z C507 zamienia impulsy 20 kHz z procesora w stałe napięcie jasności; tętnienie ≤ 19 mV, gaśnie w 7 ms ({SP} p. 6)')
    E('C507', '1 µF 16 V X7R', 'do doboru', '0603', 'Z R510 wygładza impulsy jasności z procesora')
    E('R511', '10 kΩ 1 %', 'do doboru', '0603', 'Ekran ciemny, dopóki program nie ruszy: SET nie może wisieć, a poniżej 50 mV gasi diody (rozdz. 10.2); upływ 1 µA daje 10 mV')
    E('R512', '10 kΩ 1 %', 'do doboru', '0603', f'Z R513 obniża 5 V ze sterownika do poziomu procesora: wysoki 2,64–3,12 V wobec ≥ 2,29 V, niski ≤ 0,24 V ({SP} p. 6)')
    E('R513', '15 kΩ 1 %', 'do doboru', '0603', 'jw.')

    Y = 35.5                                                   # tor mocy
    # ---------------- sterownik ----------------
    P = a.ic('U501', 'TLD5097EP\nsterownik\npodświetlenia', (24.0, 4.0), (10, 22), PIN_U, odstep={'L': 3.4, 'R': 2.6, 'T': 2.5, 'B': 3.0})
    sieci = {'14': 'VBAT_HMI', '13': 'PWR_EN', '5': 'BL_ST', '10': 'BL_SET', '8': 'BL_COMP', '11': 'BL_FREQ', '2': 'BL_DRV', '4': 'BL_CS', '3': 'GND',
             '9': 'BL_OVFB', '6': 'BL_VOUT', '7': 'BL_ANODE', '1': 'BL_IVCC', '12': 'GND', '15': 'GND'}
    for p, s in sieci.items():
        a.pin('U501', p, s, P[p])
    y = {p: P[p][1] for p in P}
    xl, xr = P['14'][0], P['2'][0]
    for p in ('12', '15'):
        a.masa(P[p])
    # ---------------- wejście i pierwsze uzwojenie ----------------
    a.zewnetrzna((11.0, Y), 'VBAT_HMI', 'H1', 'left')
    a.kreska([(11.0, Y), (15.0, Y)], 'VBAT_HMI'); a.kropka((15.0, Y), 'VBAT_HMI')
    a.dwojnik('C', 'C501', (15.0, Y), (15.0, Y - 4), 'VBAT_HMI', 'GND', '10 µF', strona='left'); a.masa((15.0, Y - 4))
    a.kreska([(15.0, Y), (21.0, Y)], 'VBAT_HMI'); a.kropka((21.0, Y), 'VBAT_HMI')
    a.kreska([(21.0, Y), (21.0, y['14']), P['14']], 'VBAT_HMI')
    a.kreska([(21.0, Y), (29.0, Y)], 'VBAT_HMI')
    xs = 41.0
    a.ic_piny['L501'], a.ic_nazwy['L501'] = set('1234'), {'1': 'N1 start', '3': 'N1 end', '2': 'N2 start', '4': 'N2 end'}
    a.dwojnik('L', 'L501', (29.0, Y), (34.0, Y), 'VBAT_HMI', 'BL_SW', '10 µH', piny=('1', '3'))
    a.kreska([(34.0, Y), (xs, Y)], 'BL_SW'); a.kropka((xs, Y), 'BL_SW')
    # ---------------- klucz ----------------
    yd = Y - 1.5
    a.kreska([(xs, Y), (xs, yd)], 'BL_SW')
    zr, br = mosfet(a, 'Q501', (xs, yd), 'BL_SW', 'BL_CS', 'BL_GATE', 'DMN10H220\nLQ-7')
    ycs = zr[1] - 1.0
    a.kreska([zr, (xs, ycs)], 'BL_CS'); a.kropka((xs, ycs), 'BL_CS')
    a.dwojnik('R', 'R501', (xs, ycs), (xs, ycs - 3.2), 'BL_CS', 'GND', '82 mΩ'); a.masa((xs, ycs - 3.2))
    xg, xc = xr + 1.3, xr + 3.3
    a.kreska([P['2'], (xg, y['2'])], 'BL_DRV')
    a.dwojnik('R', 'R506', (xg, y['2']), (xg, y['2'] + 3.2), 'BL_DRV', 'BL_GATE', '10 Ω', strona='left')
    a.kreska([(xg, y['2'] + 3.2), (xg, br[1]), br], 'BL_GATE')
    a.kreska([P['4'], (xc, y['4']), (xc, ycs), (xs, ycs)], 'BL_CS')
    a.kreska([P['3'], (xr + 1.2, y['3'])], 'GND'); a.masa((xr + 1.2, y['3']))
    # ---------------- drugie uzwojenie, dioda, wyjście ----------------
    x2 = 48.0
    a.dwojnik('C', 'C502', (43.0, Y), (46.5, Y), 'BL_SW', 'BL_SEC', '4,7 µF'); a.kreska([(xs, Y), (43.0, Y)], 'BL_SW')
    a.kreska([(46.5, Y), (x2, Y)], 'BL_SEC'); a.kropka((x2, Y), 'BL_SEC')
    a.dwojnik('L', 'L501', (x2, Y - 5), (x2, Y), 'GND', 'BL_SEC', '10 µH', strona='left', piny=('2', '4')); a.masa((x2, Y - 5))
    for px, py, t, tx, ty in ((30.7, Y - 0.5, '1', 29.3, Y + 0.25), (x2 - 0.55, Y - 3.3, '2', x2 - 0.7, Y - 4.8)):   # kropki: początki uzwojeń
        a.ax.plot([px], [py], 'ko', ms=4)
        a.tekst((tx, ty), t, fontsize=7, color='#1d4ed8')
    a.tekst((33.5, Y + 0.25), '3', fontsize=7, color='#1d4ed8'); a.tekst((x2 - 0.7, Y - 0.9), '4', fontsize=7, color='#1d4ed8')
    xo = 53.5
    a.kreska([(x2, Y), (49.5, Y)], 'BL_SEC')
    a.dwojnik('D', 'D501', (49.5, Y), (xo, Y), 'BL_SEC', 'BL_VOUT', 'PMEG100T20\nELP-QX', piny=('A', 'K'))
    x3, x4, x5, xh, xa = 54.5, 57.5, 61.0, 63.0, 68.5
    a.kreska([(xo, Y), (x3, Y)], 'BL_VOUT')
    for p, q in ((x3, x4), (x4, x5), (x5, xh)):
        a.kropka((p, Y), 'BL_VOUT'); a.kreska([(p, Y), (q, Y)], 'BL_VOUT')
    a.kropka((xh, Y), 'BL_VOUT')
    for r, x in (('C503', x3), ('C504', x4)):
        a.dwojnik('C', r, (x, Y), (x, Y - 4), 'BL_VOUT', 'GND', '4,7 µF', strona='left'); a.masa((x, Y - 4))
    yo = Y - 6.5
    a.dwojnik('R', 'R507', (x5, Y), (x5, yo), 'BL_VOUT', 'BL_OVFB', '100 kΩ', strona='right'); a.kropka((x5, yo), 'BL_OVFB')
    a.dwojnik('R', 'R508', (x5, yo), (x5, yo - 4), 'BL_OVFB', 'GND', '6,2 kΩ', strona='right'); a.masa((x5, yo - 4))
    a.kreska([P['9'], (56.0, y['9']), (56.0, yo), (x5, yo)], 'BL_OVFB')
    # pomiar prądu diod
    a.kreska([(xh, Y), (xh + 1, Y)], 'BL_VOUT'); a.dwojnik('R', 'R502', (xh + 1, Y), (xa - 1, Y), 'BL_VOUT', 'BL_ANODE', '7,5 Ω'); a.kreska([(xa - 1, Y), (xa, Y)], 'BL_ANODE')
    yb = Y - 3.5
    a.kreska([(xh, Y), (xh, yb)], 'BL_VOUT'); a.kropka((xh, yb), 'BL_VOUT'); a.kreska([(xh, yb), (xh + 1, yb)], 'BL_VOUT')
    a.dwojnik('R', 'R503', (xh + 1, yb), (xa - 1, yb), 'BL_VOUT', 'BL_ANODE', '7,5 Ω'); a.kreska([(xa - 1, yb), (xa, yb)], 'BL_ANODE')
    a.kropka((xa, Y), 'BL_ANODE'); a.kreska([(xa, Y), (xa, yb)], 'BL_ANODE'); a.kropka((xa, yb), 'BL_ANODE')
    a.kreska([(xa, Y), (xa + 1.2, Y)], 'BL_ANODE'); a.zewnetrzna((xa + 1.2, Y), 'BL_ANODE', 'H4', 'right')
    xj = 54.0
    a.kreska([P['6'], (xj, y['6'])], 'BL_VOUT'); a.kropka((xj, y['6']), 'BL_VOUT'); a.kreska([(xj, y['6']), (xh, y['6']), (xh, yb)], 'BL_VOUT')
    a.kreska([P['7'], (xa, y['7']), (xa, yb)], 'BL_ANODE')
    # IVCC i napięcie na start
    yi = y['1']
    a.kreska([P['1'], (38.5, yi)], 'BL_IVCC'); a.kropka((38.5, yi), 'BL_IVCC')
    a.dwojnik('C', 'C506', (38.5, yi), (38.5, yi - 3), 'BL_IVCC', 'GND', '1 µF'); a.masa((38.5, yi - 3))
    a.kreska([(38.5, yi), (42.0, yi)], 'BL_IVCC')
    a.dwojnik('D', 'D502', (42.0, yi), (46.0, yi), 'BL_IVCC', 'BL_POL', 'BAT46WQ', strona='left', piny=('A', 'K'))
    a.dwojnik('R', 'R509', (46.0, yi), (50.0, yi), 'BL_POL', 'BL_VOUT', '10 kΩ', strona='left')
    a.kreska([(50.0, yi), (xj, yi), (xj, y['6'])], 'BL_VOUT')

    # ---------------- lewa strona ----------------
    a.kreska([(11.0, y['13']), P['13']], 'PWR_EN'); a.zewnetrzna((11.0, y['13']), 'PWR_EN', 'H1 · H6', 'left')
    # ST: dzielnik do procesora
    yt = y['5']
    a.dwojnik('R', 'R512', (xl, yt), (xl - 4, yt), 'BL_ST', 'BL_FAULT_N', '10 kΩ', strona='left')
    a.kreska([(xl - 4, yt), (16.5, yt)], 'BL_FAULT_N'); a.kropka((16.5, yt), 'BL_FAULT_N'); a.kreska([(16.5, yt), (11.0, yt)], 'BL_FAULT_N')
    a.dwojnik('R', 'R513', (16.5, yt), (16.5, yt - 2.2), 'BL_FAULT_N', 'GND', '15 kΩ', strona='left'); a.masa((16.5, yt - 2.2))
    a.zewnetrzna((11.0, yt), 'BL_FAULT_N', 'H2', 'left')
    # SET: filtr
    ys = y['10']
    a.zewnetrzna((8.0, ys), 'BL_PWM', 'H2', 'left')
    a.dwojnik('R', 'R510', (8.0, ys), (11.5, ys), 'BL_PWM', 'BL_SET', '2,2 kΩ')
    a.kreska([(11.5, ys), (13.0, ys)], 'BL_SET'); a.kropka((13.0, ys), 'BL_SET'); a.kreska([(13.0, ys), (16.5, ys)], 'BL_SET'); a.kropka((16.5, ys), 'BL_SET')
    a.kreska([(16.5, ys), P['10']], 'BL_SET')
    a.dwojnik('R', 'R511', (13.0, ys), (13.0, ys - 3.2), 'BL_SET', 'GND', '10 kΩ', strona='left'); a.masa((13.0, ys - 3.2))
    a.dwojnik('C', 'C507', (16.5, ys), (16.5, ys - 3.2), 'BL_SET', 'GND', '1 µF', strona='left'); a.masa((16.5, ys - 3.2))
    # COMP i FREQ
    yc, yf = y['8'], y['11']
    a.kreska([P['8'], (18.0, yc)], 'BL_COMP')
    a.dwojnik('R', 'R505', (18.0, yc), (18.0, yc - 3), 'BL_COMP', 'BL_COMP_RC', '4,7 kΩ', strona='right')
    a.dwojnik('C', 'C505', (18.0, yc - 3), (18.0, yc - 6), 'BL_COMP_RC', 'GND', '220 nF', strona='right'); a.masa((18.0, yc - 6))
    a.kreska([P['11'], (21.0, yf)], 'BL_FREQ')
    a.dwojnik('R', 'R504', (21.0, yf), (21.0, yf - 3.2), 'BL_FREQ', 'GND', '14,3 kΩ', strona='left'); a.masa((21.0, yf - 3.2))
    return uzasadnienia(a)


def uzasadnienia(a):
    a.uwagi += [
        'Jak to działa: w każdym takcie (2,5 µs) Q501 przez ok. 1/4 czasu zwiera dławik do masy i prąd w nim rośnie do 0,9 A. Potem klucz się wyłącza, a dławik oddaje energię przez D501 do diod ekranu. '
        'Sterownik mierzy prąd diod na R502 i R503 i tak dobiera czas włączenia, żeby było zawsze 80 mA — przy akumulatorze 7 V i przy 18 V.',
        'Kto steruje: U501 włącza PWR_EN (wyjście INH transceivera, H6); EN wymaga ≥ 3,0 V, więc procesor (3,15 V) nie mógłby go pewnie włączyć. Jasność ustawia procesor sygnałem BL_PWM; stan niski albo brak programu = ekran ciemny.',
        'Program: BL_PWM 20 kHz. Wypełnienie = (0,1 V + 1,5 V × jasność) / 2,58 V: 5 % jasności to 6,8 %, 50 % to 32,9 %; pełna jasność = stale wysoki (wtedy prąd ustala sam układ, ± 3 %, a nie szyna 3,15 V). '
        'Przy 5 % jasności prąd 4 mA ma odchyłkę ± 35 % (SET i wejście pomiarowe).',
        'BL_FAULT_N niski = odpięta taśma (napięcie doszło do 20,2–22,6 V), przerwa w pomiarze prądu, przegrzanie albo za niskie 12 V. Sterownik sam przerywa pracę i sam wraca. Nie wykrywa przepalonej pojedynczej diody w ekranie.',
        'PCB: pętla Q501 – C502 – D501 – C503 – masa R501 jak najmniejsza (strome prądy 400 kHz), na jednej warstwie, nad jednolitą masą; miedź BL_SW i BL_SEC mała, z dala od czujnika światła, a od taśmy ekranu oddzielona dwiema pełnymi warstwami masy (pcb/narzedzia/hmi/zasilacz_tasma.py). '
        'R501 tuż przy Q501, pin 3 (SGND) osobną ścieżką do jego masy. R502 i R503 przy sobie; ścieżki do pinów 6 i 7 razem, wprost z ich pól.',
        'PCB: R504, R505, C505, R508 i C507 przy swoich pinach, masa przy pinie 12. Pole EP do masy z przelotkami. Najwyższy element: L501 3,6 mm, mieści się w 5 mm od tylnej ściany.',
    ]
    U = a.uzasadnij
    for p, t in [
        ('14', 'Zasilanie 12 V za D101: praca 4,5–45 V; C501.'), ('13', 'Włączanie z INH: ≥ 3,0 V włącza, ≤ 0,8 V wyłącza, wewnętrznie do masy; rezystor R101 na H1 (rozdz. 7).'),
        ('5', 'Zgłoszenie usterki, niski = usterka; 5 V, dlatego dzielnik (P_9.2.1, P_9.2.2; do 1 mA, u nas 0,2 mA).'), ('10', 'Jasność: 0,1–1,6 V, powyżej pełny prąd, ≤ 50 mV gasi (rozdz. 10.2). Nie może wisieć.'),
        ('8', 'Szybkość regulacji: R505 i C505 do masy.'), ('11', 'Takt: R504 do masy (wzór 6.1).'),
        ('2', 'Sterowanie bramką Q501, 0–5 V, przez R506.'), ('4', 'Pomiar prądu klucza na R501.'), ('3', 'Masa pomiaru prądu klucza — do masy R501.'),
        ('9', 'Ochrona przed przepięciem: R507 / R508, próg 1,25 V (P_9.2.5).'), ('6', 'Pomiar prądu diod, strona wyjścia (zakres 3–60 V).'), ('7', 'Pomiar prądu diod, strona ekranu (zakres 3–60 V).'),
        ('1', 'Wewnętrzne 5 V dla bramki; C506. Nie może wisieć.'), ('12', 'Masa.'), ('15', 'Pole lutownicze pod układem — do masy, chłodzenie.')]:
        U('U501', p, t)
    for p, t in [('1', 'Bramka, z U501 przez R506.'), ('2', 'Źródło: do masy przez R501 (pomiar prądu).'), ('3', 'Dren: węzeł przełączany.')]:
        U('Q501', p, t)
    for p, t in [('1', 'Początek pierwszego uzwojenia — 12 V.'), ('3', 'Koniec pierwszego uzwojenia — klucz Q501.'),
                 ('2', 'Początek drugiego uzwojenia — masa. Zamiana 2 z 4 odwróciłaby napięcie i przetwornica by nie działała.'), ('4', 'Koniec drugiego uzwojenia — C502 i D501.')]:
        U('L501', p, t)
    S = a.uzasadnij_siec
    for s, t in [('BL_SW', 'Węzeł przełączany: dławik, klucz i C502; skacze między 0 V a sumą wejścia i wyjścia.'), ('BL_SEC', 'Druga strona C502: drugie uzwojenie i dioda D501.'),
                 ('BL_GATE', 'Bramka klucza za R506.'), ('BL_COMP_RC', 'Środek R505 i C505 (regulacja prądu diod).'), ('BL_POL', 'Między D502 i R509 (napięcie na start).'),
                 ('VBAT_HMI', '12 V za diodą D101 (H1): 7–18 V w pracy, do 35 V chwilowo.'), ('GND', 'Masa HMI; tu wraca też prąd diod ekranu (pin 50 taśmy, H4).'), ('PWR_EN', 'Włączanie zasilania z INH transceivera (H6), R101 do masy na H1.'),
                 ('BL_PWM', 'Jasność z procesora (PC6), 20 kHz, 0–3,15 V.'), ('BL_FAULT_N', 'Do procesora (PD10), niski = usterka.'), ('BL_ANODE', 'Plus diod ekranu (pin 49 taśmy, H4), 13,5–18 V, 80 mA.')]:
        S(s, t)
    return a
