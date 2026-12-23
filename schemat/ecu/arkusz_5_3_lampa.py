"""Arkusz 5.3 — Wyjście PWM jasności przedniej lampy LED (ECU-AUX-005) i odczyt zwrotny linii.

Decyzje Pawła 26.11.2026 (ECU-AUX-005): otwarty dren bez podciągania w ECU, odporność na trwałe zwarcie linii do masy i do +B
≤ 18 V, PWM 100 Hz – 5 kHz, odczyt zwrotny w obu fazach, DTC-OUT-07. Zasada O-073: odczyt przez dzielnik samoograniczający
47 k / 10 k jak na arkuszu 4.2. Ochrona zwarciowa bierna: rezystor szeregowy 1 kΩ zamiast tranzystora z ograniczeniem prądu.
Obliczenia: scripts/lampa_pwm.py. Źródła w tabeli elementów.
Rew. B 21.12.2026 (decyzja Pawła, O-076): dolny rezystor odczytu = 2 × 20,0 kΩ (R5304 ∥ R5305) — rozwarcie jednego: PA3 (TT_a)
≤ 1,5 V przy linii 5 V zamiast napięcia linii (scripts/wejscia_adc.py p. 5). Numery ERA-V poprawione na kod czterocyfrowy.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '5.3', 'Wyjście PWM lampy LED i odczyt linii'
REW, DATA = 'D', '2026-12-23'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
SL = 'scripts/lampa_pwm.py'
R06 = 'do doboru (O-063)'
ERA3V = 'Panasonic ERA-3V (0,1 %, ±25 ppm/K, AEC-Q200, 0,125 W przy 85 °C)'
BSS = ('onsemi BVSS138LT1G (AEC-Q101): VDS 50 V, VGS ±20 V, VGSth 0,85–1,5 V, IDSS ≤ 0,5 µA przy 50 V (≤ 5 µA przy 150 °C), RDSon ≤ 3,5 Ω przy 5 V; '
       'ta sama część co Q4301, Q5201')
TVS = ('Nexperia PESD1IVN24-A (karta 16.11.2017; AEC-Q101): SOD323, dwukierunkowa, VRWM 24 V, VBR ≥ 25,5 V, VCL ≤ 42 V przy 3,5 A '
       '(8/20 µs), Cd 14 pF typ. / 17 pF maks., IEC 61000-4-2 30 kV, ISO 7637-3 a/b, IRM ≤ 50 nA przy 24 V, Tj ≤ 150 °C')


def dw(a, rodzaj, ref, p, q, sp, sq, opis, gdzie='R', piny=('1', '2'), fs=7.0):
    e = {'R': elm.Resistor, 'C': elm.Capacitor, 'TVS': elm.DiodeTVS}[rodzaj]().endpoints(p, q)
    a.d.add(e)
    a.pin(ref, piny[0], sp, p); a.pin(ref, piny[1], sq, q)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    t = f'{ref}\n{opis}'
    if gdzie == 'L':
        a.ax.text(mx - 0.5, my, t, ha='right', va='center', fontsize=fs)
    elif gdzie == 'R':
        a.ax.text(mx + 0.5, my, t, ha='left', va='center', fontsize=fs)
    else:
        a.ax.text(mx, my + 0.4, t, ha='center', va='bottom', fontsize=fs)


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('Q5301', 'BVSS138L', 'onsemi BVSS138LT1G (AEC-Q101) — zamiennik Nexperii 22.12.2026', 'SOT23',
      f'{BSS}. Otwarty dren (ECU-AUX-005). Prąd linii ≤ 0,5 mA w pracy, ≤ 18 mA przy zwarciu do 18 V (ogranicza R5302) — strata ≤ 2 mW; '
      f'bramka wprost z PA2 (ładunek bramki rzędu nC, prąd drenu ograniczony — bez rezystora bramki) ({SL})')
    E('R5301', '100 kΩ 1 %', R06, '0603',
      'Ściąganie bramki (O-017, ECU-SAF-007): reset, brak zasilania procesora i uśpienie → tranzystor wyłączony, linia zwolniona')
    E('R5302', '1,00 kΩ 1 % 0,66 W', 'Panasonic ERJ-P08F1001V (przeciwudarowy, AEC-Q200) — O-063', '1206',
      f'Bierna ochrona zwarciowa (ECU-AUX-005): zwarcie linii do 18 V przy załączonym tranzystorze → 17,9 mA, 320 mW wobec 388 mW '
      f'dopuszczalnych przy 105 °C (ERJ-P08 0,66 W przy 70 °C, liniowo do 0 przy 155 °C) — trwale, bez firmware. Poziom niski na linii '
      f'0,46 V przy podciągnięciu lampy 10 kΩ do 5 V; ogranicza prąd ESD do drenu ({SL} p. 1–3)')
    E('D5301', 'PESD1IVN24-A', 'PESD1IVN24-AX — zatwierdzona przez Pawła 8.12.2026', 'SOD323',
      f'{TVS}. ESD i impulsy na przewodzie (SYS-ENV-011); 24 V ≥ 18 V trwałego zwarcia do +B — bez przewodzenia. Kondensator 4,7 nF '
      f'jak na arkuszu 4.2 spowolniłby linię PWM (τ 47 µs przy 10 kΩ) — dlatego dioda ({SL} p. 3–4)')
    E('R5303', '47,0 kΩ 0,1 %', 'ERA-3VEB4702V — dostępność O-063', '0603',
      f'{ERA3V}. Dzielnik samoograniczający 47 k / 10 k (O-073, jak arkusz 4.2): linia 18 V → pin 3,16 V ≤ 3,30 V (TT_a przy VDD 3,0 V); '
      f'obciążenie linii 57 kΩ — przy braku lampy odczyt 0 V (przerwa)')
    for ref in ('R5304', 'R5305'):
        E(ref, '20,0 kΩ 0,1 %', 'ERA-3AEB203V — dostępność O-063', '0603',
          f'{ERA3V}. Dolny rezystor dzielnika odczytu, jeden z dwóch równoległych (2 × 20 k = 10 k, decyzja Pawła 21.12.2026, O-076): '
          'rozwarcie jednego → 47 k / 20 k: PA3 ≤ 1,5 V przy linii 5 V (TT_a ≤ 4,0 V); zwarcie linii do +B razem z rozwarciem — usterka podwójna')
    E('C5301', '470 pF 50 V C0G', R06, '0603',
      f'Filtr i ładunek próbkowania ADC: τ = 8,25 kΩ × 470 pF = 3,9 µs — ustalenie 1 % w 18 µs, pełne fazy od 36 µs (5 kHz: wypełnienie 18–82 %); '
      f'impuls ESD na pinie ≤ 0,2 V ({SL} p. 3–4)')

    # ---------------- tranzystor ----------------
    xg, yg = 22.0, 18.0
    e = elm.NFet(bulk=True).scale(1.8).reverse().anchor('gate').at((xg, yg))
    a.d.add(e); a.d.draw(show=False)
    Q = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, k, s_ in (('S', 'source', 'GND'), ('D', 'drain', 'LAMP_D'), ('G', 'gate', 'LAMP_PWM')):
        a.pin('Q5301', lit, s_, Q[k])
        a.ax.text(Q[k][0] + 0.2, Q[k][1] + 0.15, lit, fontsize=7, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    a.ax.text(Q['source'][0] + 0.8, Q['source'][1] + 0.6, 'Q5301\nBVSS138L', fontsize=7.2, ha='left', va='bottom')
    a.masa(Q['source'])
    xin = 8.0
    a.zewnetrzna((xin, yg), 'LAMP_PWM', '2.2 PA2 (22)', 'left')
    a.kreska([(xin, yg), Q['gate']], 'LAMP_PWM')
    xpd = 15.0
    a.kropka((xpd, yg), 'LAMP_PWM')
    dw(a, 'R', 'R5301', (xpd, yg), (xpd, yg - 4), 'LAMP_PWM', 'GND', '100 kΩ', 'L')
    a.masa((xpd, yg - 4))

    # ---------------- dren → R5302 → linia ----------------
    d = Q['drain']; yl = 28.0
    a.kreska([d, (d[0], yl), (d[0] + 3, yl)], 'LAMP_D')
    dw(a, 'R', 'R5302', (d[0] + 3, yl), (d[0] + 8, yl), 'LAMP_D', 'LAMP_OUT', '1,00 kΩ 0,66 W', 'T')
    xk = 66.0
    a.kreska([(d[0] + 8, yl), (xk, yl)], 'LAMP_OUT')
    a.zewnetrzna((xk, yl), 'LAMP_OUT', '8.1 lampa LED — wejście PWM', 'right')
    xt = 58.0
    a.kropka((xt, yl), 'LAMP_OUT')
    dw(a, 'TVS', 'D5301', (xt, yl - 4.5), (xt, yl), 'GND', 'LAMP_OUT', 'PESD1IVN24-A', 'R')
    a.masa((xt, yl - 4.5))

    # ---------------- odczyt zwrotny ----------------
    xr = 46.0; yf = yl - 5.0
    a.kropka((xr, yl), 'LAMP_OUT')
    dw(a, 'R', 'R5303', (xr, yl), (xr, yf), 'LAMP_OUT', 'LAMP_FB', '47,0 kΩ 0,1 %', 'R')
    a.kropka((xr, yf), 'LAMP_FB')
    dw(a, 'R', 'R5304', (xr, yf), (xr, yf - 4.5), 'LAMP_FB', 'GND', '20,0 kΩ 0,1 %', 'L')
    a.masa((xr, yf - 4.5))
    a.kreska([(xr, yf), (xr + 2.5, yf)], 'LAMP_FB')
    dw(a, 'R', 'R5305', (xr + 2.5, yf), (xr + 2.5, yf - 4.5), 'LAMP_FB', 'GND', '20,0 kΩ 0,1 %', 'R')
    a.masa((xr + 2.5, yf - 4.5))
    xc = xr - 4.0
    a.kreska([(xr, yf), (xc - 3.0, yf)], 'LAMP_FB')
    a.kropka((xc, yf), 'LAMP_FB')
    dw(a, 'C', 'C5301', (xc, yf), (xc, yf - 3.5), 'LAMP_FB', 'GND', '470 pF C0G', 'L')
    a.masa((xc, yf - 3.5))
    a.zewnetrzna((xc - 3.0, yf), 'LAMP_FB', '2.2 PA3 (25)', 'left')

    a.tekst((3, 38.0), 'Otwarty dren bez podciągania w ECU — podciągnięcie w lampie: 10–22 kΩ do 5 V albo 4,7–22 kΩ do 3,3 V '
            '(przy 5 kHz ≤ 10 kΩ); trwałe zwarcie linii do 18 V znosi R5302 bez udziału firmware (scripts/lampa_pwm.py)',
            fontsize=6.5, color='#b45309')
    a.uwagi += [
        'Zwarcie linii do +B przy załączonym tranzystorze: prąd ogranicza R5302 do 17,9 mA (320 mW) — trwale, także przy 100 % wypełnienia i bez firmware; '
        'DTC-OUT-07 dodatkowo wyłącza wyjście. Zwarcie do masy: tranzystor bez prądu. Tranzystor wyłączony przy zwarciu do +B: tylko dzielnik odczytu (0,32 mA).',
        'Poziom niski na linii = podciągnięcie lampy × 1 kΩ / (R_pu + 1 kΩ). Interfejs lampy (produkt.md rozdz. 5): 10–22 kΩ do 5 V albo 4,7–22 kΩ do 3,3 V. '
        'HighBeam A1: R1 = 10 kΩ przez D1 do VREF5 (decyzja Pawła 8.12.2026, było 1,5 kΩ) — stan niski 0,38 V wobec progu komparatora lampy 1,17 V, wysoki 3,4 V (scripts/lampa_pwm.py p. 6).',
        'Odczyt zwrotny (PA3, ADC wyzwalany timerem PA2 w środku fazy): faza wyłączenia < 1,0 V → przerwa albo zwarcie do masy, faza załączenia > 3,0 V → zwarcie do plusa '
        '(DTC-OUT-07, decyzja Pawła 8.12.2026). '
        'Lampa bez zasilania (kanał mijania wyłączony) ma linię na 0 V — diagnostyka tylko przy zasilonej lampie.',
        'Podwójna usterka poza ECU-AUX-005: zwarcie linii do +B w czasie zrzutu obciążenia (do 35,5 V za TVS wejścia) przewodzi D5301 — możliwe uszkodzenie diody '
        '(linia do masy, lampa na poziomie domyślnym).',
        'PCB: D5301 przy złączu, R5303 przy granicy strefy złącza, R5304 i C5301 przy pinie PA3; ścieżka LAMP_OUT z dala od strefy WN i VR (produkt.md 4.4).',
    ]
    U = a.uzasadnij
    U('Q5301', 'D', 'LAMP_D — przez R5302 do linii lampy.'); U('Q5301', 'S', 'Masa.'); U('Q5301', 'G', 'LAMP_PWM z PA2; R5301 do masy.')
    for s_, t in [('LAMP_PWM', 'PWM z timera (PA2, TIM5_CH3) — bramka Q5301; ściąganie R5301 (O-017).'),
                  ('LAMP_D', 'Dren Q5301 — przed rezystorem ochronnym.'),
                  ('LAMP_OUT', 'Przewód do wejścia PWM lampy (złącze 8.1); podciągnięcie w lampie.'),
                  ('LAMP_FB', 'Odczyt zwrotny linii do ADC (PA3, ADC1_IN4, TT_a).'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(s_, t)
    return a
