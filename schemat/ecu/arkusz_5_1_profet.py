"""Arkusz 5.1 — Wyjścia PROFET: 4 × BTS7008-2EPA (8 kanałów, 7,5 A każdy), obwody IS, wejścia, diody gaszące.

Decyzje Pawła 7.12.2026: dioda gasząca PNE20030EP-Q na KAŻDYM wyjściu („każde wyjście z PROFET musi być zabezpieczone”); ochrona diod przed
odwrotnym akumulatorem kluczem Q5101 we wspólnym powrocie diod (GND_FW) — zamiast ochrony całej gałęzi mocy; VS PROFET-ów z VBAT_IN (jak dotąd);
łączny prąd wyjść ≤ 30 A; funkcje kanałów konfigurowalne w aplikacji poza rozrusznikiem
(OUT3) i pompą (OUT5), które mają sprzętowe blokady (arkusz 5.2); bramka AND pompy × ENDRV (SN74AHCT1G08-Q1) — na arkuszu 5.2
razem z blokadą rozrusznika. Obliczenia: scripts/profet.py.
Rew. G (26.12.2026): piny 12–14 = OUT0, 8–10 = OUT1 (rys. 4 i tab. 2 karty) — wcześniej zamienione; dlatego IN1 steruje OUT3 i OUT5.
Źródła: Infineon BTS7008-2EPA Data Sheet Rev. 1.20 (2020-12-14) — rys. 4, tab. 2 (piny), tab. 3 (graniczne), tab. 7 (wejścia), tab. 20–22
(IS), tab. 24 (elementy zewnętrzne), rozdz. 9 (RSENSE); Nexperia PNE20030EP(-Q) Product data sheet (18.12.2019 / -Q 9.03.2023) —
tab. 2 (pin 1 K, pin 2 A), tab. 5 (VRRM 200 V, IFSM 75 A 8,3 ms), tab. 6 (Rth(j-a) 185 / 115 K/W), tab. 7 (VF ≤ 0,98 V przy 3 A,
IR ≤ 35 µA przy 200 V / 125 °C); Infineon IAUC120N06S5L015 Data Sheet Rev. 1.0 (2022-07-12); onsemi SZBZX84C15LT1G (AEC-Q101);
ST DS12288 Rev 6 (piny ADC: PB12 TT_a, PE13 / PD13 / PE14 FT_a).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '5.1', 'Wyjścia PROFET — 4 × BTS7008-2EPA'
REW, DATA = 'G', '2026-12-26'
STATUS = 'SPRAWDZONY przez Pawła 26.12.2026'
SP = 'scripts/profet.py'
IFX = 'Infineon BTS7008-2EPA Rev. 1.20'
PNE = ('Nexperia PNE20030EP-Q (AEC-Q101, produkcja): 200 V, 3 A, IFSM 75 A (8,3 ms), VF ≤ 0,98 V przy 3 A, IR ≤ 35 µA przy 200 V / '
       '125 °C, trr ≤ 30 ns; pin 1 K, pin 2 A')
# piny symbolu: lewa strona od góry IN0, DEN, DSEL, IN1; prawa OUT0 ×3 (12–14), n.c., n.c., OUT1 ×3 (8–10); góra VS (EP); dół IS, GND
PINY = [('2', 'IN0', 'L'), ('3', 'DEN', 'L'), ('5', 'DSEL', 'L'), ('6', 'IN1', 'L'),
        ('14', 'OUT0', 'R'), ('13', 'OUT0', 'R'), ('12', 'OUT0', 'R'), ('11', 'n.c.', 'R'), ('7', 'n.c.', 'R'),
        ('10', 'OUT1', 'R'), ('9', 'OUT1', 'R'), ('8', 'OUT1', 'R'),
        ('EP', 'VS', 'T'), ('4', 'IS', 'B'), ('1', 'GND', 'B')]
OD = {'L': 2.6, 'R': 1.0, 'T': 2.5, 'B': 2.5}

# n: (IN0 — sieć, cel, z rezystorem ściągającym tutaj), (IN1 …), DEN (sieć, cel), IS (sieć, cel), kanały (OUT0, OUT1)
UKLADY = {
    1: (('PROFET_FAN', '2.2 PD12 (59)', True), ('PROFET_POSLIGHT', '2.2 PF9 (10)', True),
        ('PROFET1_DEN', '2.2 PB11 (50)'), ('PROFET1_IS', '2.2 PE13 (44)'), ((2, 'wentylator'), (1, 'postojowe'))),
    2: (('PROFET_AUX1', '2.2 PC3 (18)', True), ('STARTER_IN', '5.2', False),
        ('PROFET2_DEN', '2.2 PB6 (93)'), ('PROFET2_IS', '2.2 PD13 (60)'), ((4, 'aux 1'), (3, 'rozrusznik (stały)'))),
    3: (('PROFET_AUX2', '2.2 PC5 (31)', True), ('PUMP_IN', '5.2', False),
        ('PROFET3_DEN', '2.2 PA0 (20)'), ('PROFET3_IS', '2.2 PE14 (45)'), ((6, 'aux 2'), (5, 'pompa (stały) / aux 3 [A]'))),
    4: (('PROFET_HIBEAM', '2.2 PA1 (21)', True), ('PROFET_LOWBEAM', '2.2 PB9 (96)', True),
        ('PROFET4_DEN', '2.2 PA10 (71)'), ('PROFET4_IS', '2.2 PB12 (51)'), ((8, 'drogowe'), (7, 'mijania'))),
}
POLOZENIE = {1: (17.8, 25.2), 2: (57.6, 25.2), 3: (17.8, 6.1), 4: (57.6, 6.1)}   # lewy dolny róg korpusu układu


def dw(a, rodzaj, ref, p, q, sp, sq, opis, gdzie='R', piny=('1', '2'), fs=7.0):
    """Element dwukońcówkowy z opisem w ustalonym miejscu: 'L', 'R' (pionowe), 'T', 'B' (poziome)."""
    e = {'R': elm.Resistor, 'C': elm.Capacitor, 'Dsi': elm.Diode, 'Z': elm.Zener}[rodzaj]().endpoints(p, q)
    a.d.add(e)
    a.pin(ref, piny[0], sp, p); a.pin(ref, piny[1], sq, q)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    t = f'{ref}\n{opis}' if opis else ref
    if gdzie == 'L':
        a.ax.text(mx - 0.5, my, t, ha='right', va='center', fontsize=fs)
    elif gdzie == 'R':
        a.ax.text(mx + 0.5, my, t, ha='left', va='center', fontsize=fs)
    elif gdzie == 'T':
        a.ax.text(mx, my + 0.4, t, ha='center', va='bottom', fontsize=fs)
    elif gdzie == 'B1':
        a.ax.text(mx, my - 0.4, f'{ref} {opis}', ha='center', va='top', fontsize=fs)
    else:
        a.ax.text(mx, my - 0.4, t, ha='center', va='top', fontsize=fs)


def elementy(E):
    R06 = 'do doboru (O-063)'
    for n, (in0, in1, den, is_, kan) in UKLADY.items():
        u = f'U510{n}'
        E(u, 'BTS7008-2EPA', 'BTS70082EPAXUMA1 — O-063', 'TSDSO-14 (EP = VS)',
          f'{IFX}: PROFET+2, 2 × 7,5 A (IL(NOM), TA 85 °C), RDS(on) ≤ 16 mΩ (150 °C), IL(OVL0) 65–99 A, AEC-Q100 Grade 1. '
          f'Kanały: OUT{kan[0][0]} ({kan[0][1]}), OUT{kan[1][0]} ({kan[1][1]})')
        E(f'R51{n}0', '4,7 kΩ 1 %', R06, '0603', f'{IFX} tab. 24 RIN: ogranicza prąd wejścia IN0 (IDI ≤ 2 mA, przy −16 V ≤ 3,5 mA); stan wysoki ≥ 2,88 V ({SP} p. 3)')
        E(f'R51{n}1', '4,7 kΩ 1 %', R06, '0603', f'{IFX} tab. 24 RIN — wejście IN1')
        E(f'R51{n}2', '4,7 kΩ 1 %', R06, '0603', f'{IFX} tab. 24 RDEN. DEN bez zewnętrznego ściągania — wewnętrzny prąd 2–25 µA do masy (tab. 7); DEN niski = IS w wysokiej impedancji, bez wpływu na wyjścia')
        E(f'R51{n}3', '4,7 kΩ 1 %', R06, '0603', f'{IFX} tab. 24 RDSEL — osobny dla każdego układu ze wspólnej linii PB0; DSEL wybiera tylko kanał pomiaru IS, nie wyłącza wyjść')
        if in0[2]:
            E(f'R51{n}4', '47 kΩ 1 %', R06, '0603', 'Ściąganie IN0 od strony procesora (produkt.md 11, O-017): pin w resecie / bez zasilania = kanał wyłączony; obciążenie wyjścia procesora 64 µA')
        if in1[2]:
            E(f'R51{n}5', '47 kΩ 1 %', R06, '0603', 'Ściąganie IN1 od strony procesora (O-017)')
        E(f'R51{n}6', '1,02 kΩ 1 %', R06, '1206',
          f'RA: IS → węzeł pomiaru. RA + RB = 1,2 kΩ = RSENSE z warunku IIS(SAT) (tab. 22; > 820 Ω rozdz. 9). Moc ≤ 0,2 W przy 14 mA tylko w przeciążeniu; ciągle ≤ 0,1 W (IIS(FAULT) ≤ 10 mA) ({SP} p. 1)')
        E(f'R51{n}7', '180 Ω 1 %', R06, '0603', f'RB: napięcie pomiaru = IIS × 180 Ω: ≤ 2,75 V przy IIS(SAT) 15 mA — poniżej 3,30 V, granicy pracy pinu TT (PB12); ten sam obwód we wszystkich układach. 7,5 A ≈ 0,25 V; usterka 0,78–1,84 V ({SP} p. 1)')
        E(f'R51{n}8', '4,7 kΩ 1 %', R06, '0603', f'{IFX} tab. 24 RADC: z C51{n}1 filtr 1 kHz (τ 155 µs; RADC × CSENSE > 1 µs); ogranicza prąd do pinu ADC')
        E(f'R51{n}9', '47 Ω 1 %', R06, '0603', f'{IFX} tab. 24 RGND: ogranicza prąd masy układu (IGND ±50 mA); podnosi masę układu ≤ 0,19 V przy IGND 4 mA ({SP} p. 3)')
        E(f'C51{n}1', '33 nF 50 V X7R', R06, '0603', f'{IFX} tab. 24 CSENSE (przy pinie ADC): ustalenie pomiaru do ½ kodu ≤ 1,81 ms po zmianie DEN / DSEL przy C +25 % (X7R: tol. + temp.) ({SP} p. 1). Rew. F (22.12.2026): X7R 0603 zamiast C0G 0805 — koszt; filtr nie wymaga stabilności C0G')
        E(f'C51{n}2', '100 nF 50 V X7R', R06, '0603', f'{IFX} tab. 24 CVS — przy pinie VS (EP) układu; VS = VBAT_IN (arkusz 1.1, przed D1102)')
        E(f'C51{n}3', '47 nF 50 V X7R [nieobsadzony]', R06, '0603', f'{IFX} tab. 24 CVSGND — miejsce (EMC, impulsy ISO 7637); obsadzenie po badaniach EMC')
    E('Q5101', 'IAUC120N06S5L015', 'IAUC120N06S5L015ATMA1 — zatwierdzony przez Pawła 7.12.2026', 'PG-TDSON-8-43 (SSO8 5×6)',
      'Infineon Rev. 1.0 (2022-07-12), AEC-Q101: N, 60 V, RDS(on) ≤ 1,50 mΩ (10 V) / ≤ 2,13 mΩ (4,5 V), VGS(th) 1,2–2,2 V, VGS ±20 V, '
      f'IDSS ≤ 1 µA, ID,pulse 810 A, TJ ≤ 175 °C. Klucz powrotu diod gaszących: dren GND, źródło GND_FW ({SP} p. 2)')
    E('R5101', '1 MΩ 1 %', 'do doboru (O-063)', '0603',
      f'Bramka Q5101 z VBAT_IN: przy 6 V VGS ≥ 5,9 V (upływ D5101 ≤ 50 nA); bez prądu w uśpieniu poza upływem Zenera ({SP} p. 2)')
    E('D5101', 'SZBZX84C15L', 'onsemi SZBZX84C15LT1G — zamiennik BZX84-C15-QR (decyzja Pawła 22.12.2026)', 'SOT23',
      'onsemi SZBZX84C15LT1G, AEC-Q101: VZ 13,8–15,6 V przy 5 mA, IR ≤ 50 nA przy 10,5 V, 250 mW. VGS Q5101 ≤ 15,6 V przy VBAT_IN do 35,5 V (20 µA); '
      'przy odwrotnym akumulatorze przewodzi w kierunku przewodzenia — VGS ≈ −0,7 V', status='✓')
    for k in range(1, 9):
        E(f'C515{k}', '10 nF 50 V X7R', R06, '0603', f'{IFX} tab. 24 COUT — odporność ESD / zaburzenia przewodzone wyjścia OUT{k}')
        E(f'R515{k}', '47 kΩ 1 %', R06, '0603',
          f'{IFX} tab. 24 RPD: wyjście OUT{k} wyłączone i odłączone = 0 V — bez fałszywego „zwarcia do VS” w diagnostyce stanu WYŁ. (IIS(OLOFF)); 7 mW przy 18 V')
        E(f'D515{k}', 'PNE20030EP-Q', 'PNE20030EP-QX — zatwierdzona przez Pawła 7.12.2026', 'CFP5 (SOD128)',
          f'{PNE}. Dioda gasząca OUT{k}: energia obciążenia indukcyjnego przy wyłączeniu w obwodzie dioda–obciążenie, nie w układzie; '
          f'anoda do GND_FW — przy odwrotnym akumulatorze odcięta przez Q5101 ({SP} p. 2, 5)')


def blok(a, n, X, Y):
    in0, in1, den, is_, kan = UKLADY[n]
    u = f'U510{n}'
    P = a.ic(u, 'BTS7008\n-2EPA', (X, Y), (6, 9.5), PINY, odstep=OD)
    loc = f'P{n}_'
    # ---------------- wejścia ----------------
    wej = [('2', in0, f'R51{n}0', f'R51{n}4', 'gora'), ('3', (den[0], den[1], False), f'R51{n}2', None, None),
           ('5', ('PROFET_DSEL', '2.2 PB0 (32)', False), f'R51{n}3', None, None), ('6', in1, f'R51{n}1', f'R51{n}5', 'dol')]
    for pin, (siec, cel, pd), rr, rpd, kier in wej:
        p = P[pin]; y = p[1]
        nazwa = loc + {'2': 'IN0', '3': 'DEN', '5': 'DSEL', '6': 'IN1'}[pin]
        a.pin(u, pin, nazwa, p)
        x_r = X - 3.8
        dw(a, 'R', rr, (x_r, y), p, siec, nazwa, '4,7 kΩ', 'T')
        x_t = X - 5.0
        a.kreska([(x_t, y), (x_r, y)], siec)
        a.zewnetrzna((x_t, y), siec, cel, 'left')
        if pd:
            xn = X - 4.4
            a.kropka((xn, y), siec)
            if kier == 'gora':
                dw(a, 'R', rpd, (xn, y), (xn, y + 2.2), siec, 'GND', '47 kΩ', 'L')
                a.masa((xn, y + 2.2), gora=True)
            else:
                dw(a, 'R', rpd, (xn, y), (xn, y - 2.2), siec, 'GND', '47 kΩ', 'L')
                a.masa((xn, y - 2.2))
    # ---------------- VS (EP) ----------------
    v = P['EP']; a.pin(u, 'EP', 'VBAT_IN', v)
    yv = v[1] + 0.6
    a.kreska([v, (v[0], yv)], 'VBAT_IN')
    a.zasilanie((v[0], yv), 'VBAT_IN')
    a.kropka((v[0], yv - 0.0), 'VBAT_IN')
    dw(a, 'C', f'C51{n}2', (v[0] + 1.8, yv), (v[0] + 4.2, yv), 'VBAT_IN', 'GND', '100 nF', 'T')
    a.kreska([(v[0], yv), (v[0] + 1.8, yv)], 'VBAT_IN')
    a.masa((v[0] + 4.2, yv))
    # ---------------- IS ----------------
    s = P['4']; a.pin(u, '4', loc + 'IS', s)
    yn = s[1] - 2.2
    dw(a, 'R', f'R51{n}6', s, (s[0], yn), loc + 'IS', loc + 'ISN', '1,02 kΩ', 'L')
    a.kropka((s[0], yn), loc + 'ISN')
    dw(a, 'R', f'R51{n}7', (s[0], yn), (s[0], yn - 2.2), loc + 'ISN', 'GND', '180 Ω', 'R')
    a.masa((s[0], yn - 2.2))
    xf = s[0] - 3.2
    dw(a, 'R', f'R51{n}8', (s[0], yn), (xf, yn), loc + 'ISN', is_[0], '4,7 kΩ', 'B')
    xc = xf - 0.7
    a.kreska([(xf, yn), (xc - 0.8, yn)], is_[0])
    a.kropka((xc, yn), is_[0])
    dw(a, 'C', f'C51{n}1', (xc, yn), (xc, yn - 2.2), is_[0], 'GND', '33 nF', 'L')
    a.masa((xc, yn - 2.2))
    a.zewnetrzna((xc - 0.8, yn), is_[0], is_[1], 'left')
    # ---------------- GND układu ----------------
    g = P['1']; a.pin(u, '1', loc + 'GND', g)
    dw(a, 'R', f'R51{n}9', g, (g[0], g[1] - 2.2), loc + 'GND', 'GND', '47 Ω', 'R')
    a.masa((g[0], g[1] - 2.2))
    xg = g[0] + 2.4
    a.kreska([g, (xg, g[1])], loc + 'GND')
    dw(a, 'C', f'C51{n}3', (xg, g[1]), (xg, g[1] - 2.2), loc + 'GND', 'VBAT_IN', 'nieobs.', 'R', fs=6.5)
    a.kreska([(xg, g[1] - 2.2), (xg + 0.6, g[1] - 2.2)], 'VBAT_IN')
    a.zewnetrzna((xg + 0.6, g[1] - 2.2), 'VBAT_IN', '1.1 (przed D1102)', 'right')
    # ---------------- wyjścia ----------------
    for grupa, (k, funkcja) in zip((('14', '13', '12'), ('10', '9', '8')), kan):
        siec = f'OUT{k}'
        xb = P[grupa[0]][0] + 0.6
        for pin in grupa:
            a.pin(u, pin, siec, P[pin])
        a.kreska([P[grupa[0]], (xb, P[grupa[0]][1]), (xb, P[grupa[2]][1]), P[grupa[2]]], siec)
        y0 = P[grupa[1]][1]
        a.kreska([P[grupa[1]], (xb, y0)], siec)
        a.kropka((xb, y0), siec)
        xe = {'C': xb + 1.1, 'R': xb + 3.7, 'D': xb + 6.3}
        x_tag = xb + 8.6
        a.kreska([(xb, y0), (x_tag, y0)], siec)
        for lit, x in xe.items():
            a.kropka((x, y0), siec)
        dw(a, 'C', f'C515{k}', (xe['C'], y0), (xe['C'], y0 - 2.2), siec, 'GND', '10 nF', 'R', fs=6.5)
        dw(a, 'R', f'R515{k}', (xe['R'], y0), (xe['R'], y0 - 2.2), siec, 'GND', '47 kΩ', 'R', fs=6.5)
        dw(a, 'Dsi', f'D515{k}', (xe['D'], y0 - 2.2), (xe['D'], y0), 'GND_FW', siec, '', 'R', piny=('A', 'K'), fs=6.5)
        for x in (xe['C'], xe['R']):
            a.masa((x, y0 - 2.2))
        a.zewnetrzna((xe['D'], y0 - 2.2), 'GND_FW', '5.1 Q5101', 'right')
        a.zewnetrzna((x_tag, y0), siec, '8.1', 'right')
        a.tekst((xb + 0.4, y0 + 0.25), f'kan. {k}: {funkcja}', fontsize=6.3, color='#1d4ed8', va='bottom')
    a.nc(u, '7', P['7'], '')
    a.nc(u, '11', P['11'], '')
    return P


def klucz_powrotu(a, xs=73.0, ys=36.8):
    """Q5101: źródło GND_FW (lewo), dren GND (prawo), bramka w dół; R5101 z VBAT_IN, Zener D5101 bramka–źródło."""
    e = elm.NFet(bulk=True).scale(1.8).anchor('source').at((xs, ys)).theta(-90)
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, k in (('S', 'source'), ('D', 'drain'), ('G', 'gate')):
        a.pin('Q5101', lit, {'S': 'GND_FW', 'D': 'GND', 'G': 'FW_G'}[lit], A[k])
        a.ax.text(A[k][0] + 0.15, A[k][1] + 0.2, lit, fontsize=7, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    a.ax.text(A['source'][0] + 1.3, ys + 0.75, 'Q5101 IAUC120N06S5L015', fontsize=7.2, ha='center', va='bottom')
    d = A['drain']
    a.kreska([d, (d[0] + 1.3, d[1])], 'GND'); a.masa((d[0] + 1.3, d[1]))
    g = A['gate']; yg = g[1] - 0.4
    a.kreska([g, (g[0], yg)], 'FW_G'); a.kropka((g[0], yg), 'FW_G')
    xz = xs - 1.0
    a.kreska([(g[0], yg), (xz, yg)], 'FW_G')
    dw(a, 'Z', 'D5101', (xz, ys), (xz, yg), 'GND_FW', 'FW_G', 'SZBZX84C15L', 'L', piny=('A', 'K'), fs=6.8)
    a.kreska([(xz, ys), A['source']], 'GND_FW'); a.kropka((xz, ys), 'GND_FW')
    a.kreska([(xz - 0.8, ys), (xz, ys)], 'GND_FW')
    a.zewnetrzna((xz - 0.8, ys), 'GND_FW', '5.1', 'left')
    xr = g[0] + 3.2
    dw(a, 'R', 'R5101', (g[0], yg), (xr, yg), 'FW_G', 'VBAT_IN', '1 MΩ', 'B1', fs=6.8)
    a.zasilanie((xr, yg), 'VBAT_IN')


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    elementy(a.element)
    for n, (X, Y) in POLOZENIE.items():
        blok(a, n, X, Y)
    klucz_powrotu(a)
    a.uwagi += [
        'Kanały OUT1–OUT8: funkcja każdego kanału wybierana w aplikacji (wymaganie z 7.12.2026); na rysunku funkcja domyślna. Stałe: OUT3 rozrusznik '
        '(IN1 U5102 z blokady sprzętowej STARTER_IN — arkusz 5.2) i OUT5 pompa [B/C] (PUMP_IN = PROFET_PUMP × ENDRV — arkusz 5.2; w A ten sam tor jako aux 3).',
        'Każde wyjście: dioda gasząca D5151–D5158 (anoda do GND_FW → Q5101 → masa), COUT 10 nF, RPD 47 kΩ. Energia obciążenia indukcyjnego przy wyłączeniu krąży w obwodzie '
        'dioda–obciążenie; zacisk układu (VDS(CLAMP) 33–44 V) nie pracuje — wyjścia bez ograniczenia indukcyjności obciążenia (scripts/profet.py p. 5).',
        'Odwrotny akumulator: masa ECU dodatnia, VBAT_IN ujemne. Bez Q5101 prąd płynąłby z masy przez diodę gaszącą i diodę podłoża PROFET do VBAT — '
        'zwarcie akumulatora. Q5101 (dren do masy, źródło do GND_FW) przy dobrej polaryzacji przewodzi (bramka z VBAT_IN przez R5101, D5101 ogranicza '
        'VGS ≤ 15,6 V), przy odwrotnej VGS ≈ −0,7 V i dioda podłoża Q5101 blokuje kierunek masa → GND_FW. PROFET-y znoszą odwrotną polaryzację same (karta: '
        'ReverseON, RGND, RSENSE > 820 Ω) — VS z VBAT_IN jak dotąd, bez strat w torze mocy (decyzja Pawła 7.12.2026).',
        'Q5101 przewodzi tylko prąd gaszenia przy wyłączaniu (suma kanałów ≤ 30 A, zanik z τ = L/R; zwarcie wiązki ≤ 99 A przez µs). Ujemny impuls ISO 7637-1 '
        '(2 ms) — bramka rozładowuje się wolno, prąd ogranicza rezystancja źródła impulsu. Uszkodzenie Q5101 rozwarciem = brak gaszenia, zostaje zacisk '
        'PROFET (EAR 25 mJ) — bez diagnostyki; zwarciem = brak ochrony diod przy odwrotnym akumulatorze (podwójna usterka).',
        'Wyjścia wyłącznie WŁ./WYŁ. (bez PWM — narastanie PROFET 0,3–0,9 V/µs). Wyłączanie obciążenia indukcyjnego: częstość × prąd × stała czasowa L/R '
        '≤ 0,23 A (dioda, standardowe pole lutownicze) — np. 7,5 A przy τ 30 ms raz na sekundę (scripts/profet.py p. 5).',
        'IS: RA (1,02 kΩ) + RB (180 Ω) = RSENSE 1,2 kΩ z karty; pomiar z węzła RA/RB przez RADC 4,7 kΩ i CSENSE 33 nF przy pinie ADC — maks. 2,75 V przy '
        'nasyceniu IS (PB12 to pin TT: ≤ 3,3 V). DSEL wspólny (PB0) — wybiera tylko kanał pomiaru w każdym układzie (niski: OUT2, OUT4, OUT6, OUT8; wysoki: OUT1, OUT3, OUT5, OUT7); oba kanały pracują niezależnie.',
        'Firmware: pomiar IS ≥ 1,5 ms po zmianie DEN / DSEL; DEN niski poza pomiarem (IS w wysokiej impedancji). Diagnostyka stanu WYŁ.: zwarcie wyjścia do '
        'VS daje IIS(OLOFF) 1,9–3,5 mA (0,34–0,64 V) przy DEN wysokim i wyłączonym kanale. Progi diagnostyki — firmware.md C.3 (decyzja Pawła 8.12.2026; rew. C 21.12.2026 — poprawiona uwaga).',
        'Masa: RGND 47 Ω osobno dla każdego układu (tab. 24); RB, CSENSE, RPD, COUT i dren Q5101 do masy mocy przy złączu; GND_FW krótko i szeroko (prąd gaszenia do 30 A). C51n2 (CVS) przy pinie EP. '
        'C51n3 (CVSGND) nieobsadzony — miejsce na wynik badań EMC.',
        'Termika (RthJA 30,9 K/W, otoczenie 85 °C): oba kanały po 7,5 A → TJ ≤ 141 °C; domyślne przypisanie ≤ 127 °C (scripts/profet.py p. 4). '
        'Pole miedzi pod EP wg karty (2s2p); płytka 6 warstw (produkt.md 4.5).',
        'Rew. G (26.12.2026): w układzie piny 12–14 to OUT0 (wejście IN0), a 8–10 to OUT1 (wejście IN1) — karta rys. 4. Do rew. F były zamienione: blokady z arkusza 5.2 działałyby na aux 1 i aux 2, '
        'a rozrusznik i pompę włączałby sam procesor. Teraz STARTER_IN i PUMP_IN idą na IN1; w U5101 i U5104 zamienione są piny procesora (PD12 ↔ PF9, PA1 ↔ PB9; decyzja Pawła 26.12.2026). Złącze J8101 i numery OUT bez zmian.',
    ]
    U = a.uzasadnij
    U('Q5101', 'D', 'Dren do masy mocy.'); U('Q5101', 'S', 'Źródło: GND_FW — anody diod gaszących.'); U('Q5101', 'G', 'Bramka FW_G z VBAT_IN.')
    for n, (in0, in1, den, is_, kan) in UKLADY.items():
        u = f'U510{n}'
        U(u, '2', f'IN0 ← {in0[0]} przez R51{n}0. Kanał OUT{kan[0][0]}.'); U(u, '6', f'IN1 ← {in1[0]} przez R51{n}1. Kanał OUT{kan[1][0]}.')
        U(u, '3', f'DEN ← {den[0]} przez R51{n}2: wysoki = pomiar IS włączony.'); U(u, '5', 'DSEL ← PROFET_DSEL: niski = kanał 0, wysoki = kanał 1 na IS.')
        U(u, '4', f'IS → RA/RB → {is_[0]}.'); U(u, '1', f'Masa układu przez RGND R51{n}9.')
        U(u, 'EP', 'VS = VBAT_IN (gałąź mocy przed D1102, bez spadku na diodzie).')
        for p in ('12', '13', '14'):
            U(u, p, f'OUT0 → OUT{kan[0][0]}.')
        for p in ('8', '9', '10'):
            U(u, p, f'OUT1 → OUT{kan[1][0]}.')
        U(u, '7', 'n.c. wg tab. 2.'); U(u, '11', 'n.c. wg tab. 2.')
        loc = f'P{n}_'
        for s, t in [('IN0', 'IN0 po RIN.'), ('IN1', 'IN1 po RIN.'), ('DEN', 'DEN po RDEN.'), ('DSEL', 'DSEL po RDSEL.'),
                     ('IS', 'Wyjście prądowe IS.'), ('ISN', 'Węzeł pomiaru RA/RB.'), ('GND', 'Masa układu za RGND.')]:
            a.uzasadnij_siec(loc + s, f'{u}: {t}')
        a.uzasadnij_siec(den[0], f'DEN układu {u} (procesor).'); a.uzasadnij_siec(is_[0], f'Pomiar prądu {u} → ADC.')
        a.uzasadnij_siec(in0[0], f'Sterowanie OUT{kan[0][0]}.'); a.uzasadnij_siec(in1[0], f'Sterowanie OUT{kan[1][0]}.')
        for k, f in kan:
            a.uzasadnij_siec(f'OUT{k}', f'Wyjście kanału {k} (domyślnie {f}) → złącze główne (8.1).')
    for siec, t in [('PROFET_DSEL', 'Wybór kanału IS, wspólny dla 4 układów (PB0).'), ('VBAT_IN', 'Akumulator za TVS, przed D1102 (arkusz 1.1).'),
                    ('GND_FW', 'Wspólny powrót diod gaszących — do masy przez Q5101.'), ('FW_G', 'Bramka Q5101: VBAT_IN przez R5101, Zener D5101.'),
                    ('GND', 'Masa mocy.')]:
        a.uzasadnij_siec(siec, t)
    return a
