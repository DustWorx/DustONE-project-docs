"""Arkusz 8.1 — Złącze wiązki J8101: TE AMPSEAL 35, styki złocone.

Decyzje Pawła 20.12.2026: jedno złącze główne TE AMPSEAL 35 ze złoconymi stykami (17 A) zamiast dwóch Molex MX150 2 × 10
(wariant A z 19.12.2026 unieważniony — gniazda MX150 34830-2002/-2003 wycofywane, Mouser EOL); Hall [opcja] na pinie VR+
(arkusz 4.1); wspólny pin powrotu przycisków i masy HMI (arkusz 4.3). Zapłon osobno — Molex MX150L 19427-0032 (J3101, arkusz 3.1,
ECU-IGN-027: AMPSEAL ma 250 VAC). Bilans obwodów i kontrola przydziału pinów: scripts/zlacze_bilans.py. Źródła w tabeli elementów.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '8.1', 'Złącze wiązki J8101 — TE AMPSEAL 35 (styki złocone)'
REW, DATA = 'B', '2026-12-20'
STATUS = 'SPRAWDZONY przez Pawła 20.12.2026 (rew. B: AMPSEAL 35)'
AMP = 'TE AMPSEAL — katalog 1-1773979-2 (ICT), PS 108-1329, AS 114-16016'
ZB = 'scripts/zlacze_bilans.py'

# (pin, nazwa na symbolu, sieć, cel etykiety; 'GND' = masa, None = zapas)
# Rzędy (do potwierdzenia z rysunkiem TE przy footprincie): A 1–12, B 13–23 (między pinami A), C 24–35 (pod pinami A).
LEWA = [('1', 'B+', 'VBAT_IN', '1.1 B+ (razem z pinem 13)'), ('2', 'OUT1', 'OUT1', '5.1 PROFET'), ('3', 'OUT2', 'OUT2', '5.1 PROFET'),
        ('4', 'OUT3', 'OUT3', '5.1 PROFET'), ('5', 'OUT4', 'OUT4', '5.1 PROFET'), ('6', 'PRZEK. −', 'RLY_N', '5.2 klucz masy przekaźnika'),
        ('7', 'WTR 1 −', 'INJ1_OUT', '5.5 wtryskiwacz 1 [B/C]'), ('8', 'LAMPA PWM', 'LAMP_OUT', '5.3 lampa LED'),
        ('9', 'CAN H', 'CANH', '6.1 CAN'), ('10', '+12 V HMI', 'HMI_PWR', '5.4 zasilanie HMI'), ('11', 'KILL', 'KILL_SW', '4.3 kill'),
        ('12', 'VR+ / HALL', 'VR_A', '4.1 czujnik wału'), ('13', 'B+', 'VBAT_IN', '1.1 B+ (razem z pinem 1)'), ('14', 'OUT5', 'OUT5', '5.1 PROFET'),
        ('15', 'OUT6', 'OUT6', '5.1 PROFET'), ('16', 'OUT7', 'OUT7', '5.1 PROFET'), ('17', 'OUT8', 'OUT8', '5.1 PROFET')]
PRAWA = [('18', 'WTR 2 −', 'INJ2_OUT', '5.5 wtryskiwacz 2 [B/C]'), ('19', 'zapas', None, None), ('20', 'CAN L', 'CANL', '6.1 CAN'),
         ('21', 'MASA HMI/PRZ.', 'GND', 'GND'), ('22', 'START', 'START_SW', '5.2 · 4.3 start'), ('23', 'VR−', 'VR_B', '4.1 czujnik wału VR'),
         ('24', 'MASA MOCY', 'GND', 'GND'), ('25', 'MASA MOCY', 'GND', 'GND'), ('26', 'KOŁO', 'WHEEL_SW', '4.3 kontaktron koła'),
         ('27', 'WAŁEK', 'CAM_IN', '4.3 wałek [4T]'), ('28', 'TPS', 'TPS_W', '4.2 TPS'), ('29', 'CIŚN.', 'PRESS_W', '4.2 ciśnienie [B/C]'),
         ('30', 'I AKUM.', 'IBAT_W', '4.2 prąd akum. [opcja]'), ('31', 'NTC CIECZ', 'CLT_IN', '4.2 NTC cieczy'),
         ('32', 'NTC POW.', 'IAT_IN', '4.2 NTC powietrza'), ('33', 'BIEG', 'GEAR_IN', '4.2 czujnik biegu'),
         ('34', '+5 V CZ.', 'VSOUT1', '1.2 PMIC · 4.2'), ('35', 'MASA CZ.', 'GND', 'GND')]

STYK = 'styk 770854-3 (złocony, 17 A), przewód 0,5–1,25 mm²'
UZAS = {
    'VR_A': 'VR+ czujnika wału — para skręcona z VR− (pin 23, sąsiedni); wejście różnicowe MAX9926 (4.1). Wariant Hall [opcja]: wyjście czujnika Halla na tym pinie, '
            'zasilanie +5 V (34), masa czujników (35) — decyzja Pawła 20.12.2026.',
    'VR_B': 'VR− czujnika wału — para skręcona z VR+ (pin 12); w wariancie Hall bez połączenia.',
    'CAM_IN': 'Czujnik wałka [4T] — rząd C przy kontaktronie koła.',
    'VSOUT1': '+5 V czujników z PMIC (VSOUT1, zabezpieczone przed zwarciem do akumulatora −2…18 V) — TPS, czujnik biegu, ciśnienie, Hall [opcja].',
    'TPS_W': 'TPS (0,5–4,5 V stosunkowo do VSOUT1).', 'GEAR_IN': 'Czujnik biegu MLX90316 (stosunkowo do VSOUT1).',
    'CLT_IN': 'NTC cieczy — drugi koniec czujnika do masy czujników (pin 35), nie do ramy.',
    'IAT_IN': 'NTC powietrza [B/C; w A pin bez czujnika] — drugi koniec do masy czujników (pin 35).',
    'PRESS_W': 'Czujnik ciśnienia [B/C, O-060].', 'IBAT_W': 'Czujnik prądu akumulatora [opcja, ECU-AUX-003].',
    'WHEEL_SW': 'Kontaktron koła — powrót pinem 21 (wspólny z przyciskami i HMI).',
    'KILL_SW': 'Kill (NO, R_par 470 Ω w przycisku) — powrót pinem 21; przesunięcie masy od prądu HMI ≤ 0,25 V mieści się w oknie (4.3, scripts/kill_okno.py).',
    'START_SW': 'Start — powrót pinem 21 (wspólny powrót przycisków 3.11.2026, wspólny z masą HMI 20.12.2026).',
    'CANH': 'CAN H — para skręcona z CAN L (pin 20, sąsiedni) do HMI.', 'CANL': 'CAN L — para skręcona z CAN H (pin 9).',
    'HMI_PWR': '+12 V HMI przez przełącznik domyślnie załączony (5.4); masa HMI pinem 21 obok — przewody HMI w jednej wiązce z CAN.',
    'VBAT_IN': f'B+ z akumulatora — dwa styki równolegle (piny 1 i 13, sąsiednie): szczyt 17,2 A + aux, po 8,6 A na styk wobec 17 A; {STYK}, '
               'oba przewody 1,25 mm² do wspólnego punktu w wiązce.',
    'RLY_N': f'Minus cewki przekaźnika rozrusznika — klucz masy (5.2), 5,4 A; plus cewki z OUT3 (pin 4); {STYK}.',
    'LAMP_OUT': 'Wejście PWM jasności lampy LED (5.3), ≤ 20 mA.', 'INJ1_OUT': 'Minus wtryskiwacza 1 [B/C], ~1 A.', 'INJ2_OUT': 'Minus wtryskiwacza 2 [B/C], ~1 A.',
}
for k in range(1, 9):
    UZAS[f'OUT{k}'] = f'Wyjście PROFET OUT{k} (5.1), funkcja wybierana w aplikacji, do 6 A — {STYK}.'
UZAS['OUT3'] = f'OUT3 — plus cewki przekaźnika rozrusznika (funkcja stała, blokady 5.2), do 6 A — {STYK}.'
UZAS['OUT5'] = f'OUT5 — pompa paliwa (funkcja stała, 5.2), do 6 A — {STYK}.'
MASY = {'21': 'Wspólny powrót kill, START, kontaktronu koła i masa HMI (decyzja Pawła 20.12.2026; wcześniej dwa piny — 3.11.2026). '
              'Prąd HMI ≤ 1 A; przesunięcie masy przycisków ≤ 0,25 V — okno kill bez zmian (4.3).',
        '24': 'Masa mocy — główny punkt masy (minus akumulatora / rama przy akumulatorze); prądy PROFET i zasilanie płytki; przewód 1,25 mm².',
        '25': 'Masa mocy — drugi styk równolegle do pinu 24 (sąsiedni).',
        '35': 'Masa czujników — powroty czujników w wiązce, nie rama (produkt.md 4.4.1); na płytce po stronie analogowej, do punktu połączenia mas przy złączu.'}


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('J8101', 'złącze wiązki, 35 styków (1 zapas)', '1-776163-1 (TE AMPSEAL 35, kątowe, piny złocone, klucz 1, z uszczelką) — decyzja Pawła 20.12.2026',
      'THT, kątowe, raster 4 mm, 3 rzędy; 76,9 mm',
      f'{AMP}: styki złocone do 17 A (16 AWG), −40…+125 °C; IP67 / IP6K9K po złożeniu; 250 VAC — bez pinów WN (ECU-IGN-027); 10 cykli łączenia. '
      'Wtyk 776164-1 (klucz 1), styki 770854-3 luzem / 770520-3 taśma (złocone, 0,5–1,25 mm², izolacja 1,7–2,7 mm), zaślepka 770678-1 (pin 19), '
      'zaciskarka 58529-1 z matrycą 58529-2. Otwory pinów Ø1,75 ±0,10 (zmiana rysunku TE z Ø1,38). Status Active, Mouser i TME (20.12.2026). '
      'Numeracja rzędów do potwierdzenia z rysunkiem TE przy footprincie')

    P = a.ic('J8101', 'AMPSEAL 35\npiny złocone\nklucz 1', (31.0, 4.6), (16.0, 27.5),
             [(p, f'{p} {n}', 'L') for p, n, _, _ in LEWA] + [(p, f'{n} {p}', 'R') for p, n, _, _ in PRAWA],
             odstep={'L': 1.5, 'R': 1.5, 'T': 2, 'B': 2})
    XL, XR = 22.0, 52.0
    for strona, lista, xt, kier in (('L', LEWA, XL, 'left'), ('R', PRAWA, XR, 'right')):
        for p, n, siec, cel in lista:
            x, y = P[p]
            if siec is None:
                a.nc('J8101', p, (x, y), 'zapas — zaślepka 770678-1 we wtyku', strona='right' if kier == 'right' else 'left')
            elif siec == 'GND':
                a.pin('J8101', p, 'GND', (x, y))
                xg = x + 2.0 if kier == 'right' else x - 2.0
                a.kreska([(x, y), (xg, y)], 'GND'); a.masa((xg, y))
            else:
                a.pin('J8101', p, siec, (x, y))
                a.kreska([(x, y), (xt, y)], siec)
                a.zewnetrzna((xt, y), siec, cel, kier)

    a.tekst((0.6, 37.3), 'Symbol: numer pinu i funkcja; etykieta — arkusz, z którego przychodzi sieć. Rzędy: A 1–12, B 13–23, C 24–35 (rysunek TE do potwierdzenia).', fontsize=7)
    a.tekst((52.0, 1.0), 'Złącze zapłonu J3101 (Molex MX150L 19427-0032, 600 V) — arkusz 3.1', fontsize=7.5, color='#b45309')

    a.uwagi += [
        'Jedno złącze główne (decyzja Pawła 20.12.2026): TE AMPSEAL 35 ze złoconymi stykami — B+ i masa mocy po 2 styki 17 A. Cynowane (8 A) wymagałyby po 3 styki '
        'i 36 obwodów — nie mieszczą się. Zapłon osobno: J3101 Molex MX150L 2 × 2, 600 V (arkusz 3.1) — AMPSEAL ma 250 VAC (ECU-IGN-027); '
        'J3101 na innej krawędzi płytki, przy strefie WN.',
        '34 obwody + 1 zapas (pin 19). Zmiany, które to umożliwiły (decyzje Pawła 20.12.2026): Hall [opcja] na pinie VR+ (arkusz 4.1, rozdział obsadzeniem) '
        'i wspólny pin powrotu przycisków i masy HMI (arkusz 4.3, przesunięcie ≤ 0,25 V w oknie kill).',
        'Przydział: moc i wyjścia na lewym końcu (B+ 1/13, masa mocy 24/25, OUT1–4 rząd A, OUT5–8 rząd B), czujniki analogowe w rzędzie C po prawej, '
        'pary skręcone na sąsiednich pinach (VR 12/23, CAN 9/20); kill, START i HMI przy wspólnym powrocie 21.',
        'Masy (produkt.md 4.4.1): masa mocy (24, 25), masa czujników (35), wspólna masa HMI i przycisków (21) — osobne przewody; na płytce łączą się w jednym '
        'punkcie przy złączu, masa czujników prowadzona po stronie analogowej bez prądów mocy. Masa zapłonu tylko przez J3101 i NT3101.',
        'Prąd: styk złocony 17 A; B+ 17,2 A szczytu na dwóch stykach (po 8,6 A); wyjścia do 6 A. Przewody 0,5–1,25 mm² (AMPSEAL), izolacja 1,7–2,7 mm — '
        'zakres uszczelki; pusta komora uszczelniona membraną, zaślepka 770678-1 gdy przebita.',
        'AMPSEAL ma 10 cykli łączenia — na stanowisku pracować przez przedłużacz wiązki, nie wypinać wtyku z gniazda ECU przy każdej próbie.',
        f'PCB: J8101 przy krawędzi, lewy koniec przy PROFET-ach, prawy przy strefie analogowej i VR; filtry i TVS każdej linii przy pinach (arkusze 4.x, 5.x). '
        f'Kontrola przydziału (każda etykieta „→ 8” ma pin, każdy pin ma sieć): {ZB}.',
    ]
    for p, n, siec, _ in LEWA + PRAWA:
        if siec is None:
            a.uzasadnij('J8101', p, 'Zapas — komora zaślepiona we wtyku (770678-1); między wtryskiem 1 a lampą.')
        elif siec == 'GND':
            a.uzasadnij('J8101', p, MASY[p])
        else:
            a.uzasadnij('J8101', p, UZAS[siec])
    for s, t in UZAS.items():
        a.uzasadnij_siec(s, t)
    a.uzasadnij_siec('GND', 'Masa ECU — na tym arkuszu piny: masa mocy (24, 25), wspólna masa HMI i przycisków (21), masa czujników (35).')
    return a
