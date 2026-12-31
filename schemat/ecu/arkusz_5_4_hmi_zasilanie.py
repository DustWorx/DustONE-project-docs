"""Arkusz 5.4 — Przełącznik zasilania HMI (ECU-PWR-011, SYS-COM-010): domyślnie załączony, ochrona zwarciowa, ≤ 5 µA w uśpieniu.

Decyzje Pawła 3.11.2026 (ECU-PWR-011: domyślnie załączony, HMI zasilane w uśpieniu, ECU może odłączyć HMI) i 4.11.2026
(SYS-COM-010: restart zawieszonego HMI). Zasilanie z gałęzi mocy VBAT_IN — zwarcie kabla HMI nie przechodzi przez D1102, F1101
i R1101 zasilania logiki (SYS-COM-008). Inteligentny klucz z ograniczeniem prądu odpada: pobiera mA w stanie załączenia, a w uśpieniu
przełącznik jest załączony (przydział 5 µA). Obliczenia: scripts/hmi_zasilanie.py. Źródła w tabeli elementów.
Rew. F (31.12.2026, decyzje Pawła): F5401 0,75 A zamiast 0,5 A (zapas na pobór HMI), Q5401 SQS415ENW zamiast BUK6M61-60P i R5401 470 kΩ zamiast
2,2 MΩ (przy zwarciu kabla dawny tranzystor przekraczał 175 °C). Połączenia, pola lutownicze i płytka bez zmian.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import schemdraw.elements as elm
from arkusz import Arkusz

NR, TYTUL = '5.4', 'Przełącznik zasilania HMI'
REW, DATA = 'F', '2026-12-31'
STATUS = 'DO PRZEGLĄDU — Q5401, F5401, R5401'
SH = 'scripts/hmi_zasilanie.py'
PUMD = ('Nexperia PUMD3 (NXP Rev. 11, AEC-Q101): SOT363, NPN (TR1) + PNP (TR2) z rezystorami R1 = 10 kΩ (7–13 kΩ) i R2/R1 0,8–1,2, '
        'VCEO 50 V, IO 100 mA, Ptot 300 mW, Tj ≤ 150 °C')
PIN_PUMD = [('2', 'B1 NPN', 'L'), ('4', 'E2 PNP', 'R'), ('3', 'C2 PNP', 'R'), ('5', 'B2 PNP', 'R'), ('6', 'C1 NPN', 'R'), ('1', 'E1 NPN', 'B')]


def dw(a, rodzaj, ref, p, q, sp, sq, opis, gdzie='R', piny=('1', '2'), fs=7.0):
    e = {'R': elm.Resistor, 'Z': elm.Zener}[rodzaj]().endpoints(p, q)
    a.d.add(e)
    a.pin(ref, piny[0], sp, p); a.pin(ref, piny[1], sq, q)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    t = f'{ref}\n{opis}'
    if gdzie == 'L':
        a.ax.text(mx - 0.5, my, t, ha='right', va='center', fontsize=fs)
    else:
        a.ax.text(mx + 0.5, my, t, ha='left', va='center', fontsize=fs)


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('Q5401', 'SQS415ENW', 'SQS415ENW-T1_GE3 — decyzja Pawła 31.12.2026', 'PowerPAK 1212-8W (pola LFPAK33)',
      'Vishay SQS415ENW (dok. 77427 Rev. C, AEC-Q101): P-MOSFET −40 V, RDS(on) ≤ 16,1 mΩ przy −10 V, ≤ 23 mΩ przy −4,5 V, VGS(th) −1,5…−2,5 V, '
      'VGS ±20 V, Ciss ≤ 4825 pF, IDM 64 A, Tj ≤ 175 °C. −40 V > 33,8 V (utrata akumulatora przy pracy); VGS −7 V przy 7 V — pełne załączenie przy '
      f'rozruchu; zwarcie kabla do zadziałania PTC: ≤ 49 A, kryształ ≤ 157 °C (Z56) ({SH} p. 1, 5). Lutować gorącym powietrzem, nie grotem')
    E('F5401', 'PTC 0,75 A 30 V', 'MF-SM075-2 — decyzja Pawła 31.12.2026', 'SMD, maks. 7,98×5,44',
      f'Bourns MF-SM075-2 (AEC-Q200): Ihold 0,75 A, Itrip 1,5 A (23 °C), Imax 80 A, Rmin 0,23 Ω, 30 V, −40…+85 °C. Ochrona zwarciowa kabla HMI '
      f'(ECU-PWR-011); trzyma 0,45 A przy 70 °C, 0,37 A przy 83 °C wobec ≤ 0,24 A HMI ({SH} p. 5, 6)')
    E('D5401', 'SZBZX84C15L', 'onsemi SZBZX84C15LT1G (AEC-Q101) — jak D3106', 'SOT23',
      f'Ogranicza VGS do −13,8…−15,6 V przy VBAT do 35,5 V (VGS ±20 V); poniżej 13,8 V nie przewodzi — w uśpieniu ≤ 0,05 µA przy 12,6 V ({SH} p. 1–2)')
    E('R5401', '470 kΩ 1 %', 'do doboru (O-063)', '0603',
      f'Bramka do masy: przełącznik załączony bez udziału procesora (ECU-PWR-011, uśpienie i reset); z Ciss τ = 2,3 ms — łagodny start pojemności HMI. '
      f'Większy: tranzystor za wolno się włącza i przegrzewa na zwartym kablu (2,2 MΩ: 231 °C); mniejszy: za duży pobór w uśpieniu (100 kΩ: 6 µA) ({SH} p. 2, 3, 5)')
    E('U5401', 'PUMD3', 'PUMD3,115 — zatwierdzony przez Pawła 8.12.2026', 'SOT363',
      f'{PUMD}. PB1 wysoki → NPN ściąga wejście PNP → PNP zwiera bramkę Q5401 do źródła → HMI odłączone (SYS-COM-010). Bez zasilania procesora '
      f'R2 trzyma NPN zatkany → HMI zasilane. Jedna obudowa zamiast tranzystorów NPN i PNP z czterema rezystorami ({SH} p. 4)')

    # ---------------- tranzystor mocy ----------------
    yv = 28.0; xs = 34.0
    e = elm.PFet(bulk=True).scale(1.8).reverse().theta(90).anchor('source').at((xs, yv))
    a.d.add(e); a.d.draw(show=False)
    Q = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, k, s_ in (('S', 'source', 'VBAT_IN'), ('D', 'drain', 'HMI_SW'), ('G', 'gate', 'HMI_G')):
        a.pin('Q5401', lit, s_, Q[k])
        a.ax.text(Q[k][0] + 0.2, Q[k][1] + 0.15, lit, fontsize=7, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    a.ax.text(Q['drain'][0] - 0.6, yv + 2.0, 'Q5401 P-MOSFET\nSQS415ENW', fontsize=7.2, ha='center', va='bottom')
    xin = 14.0
    a.zewnetrzna((xin, yv), 'VBAT_IN', '1.1 (przed D1102)', 'left')
    a.kreska([(xin, yv), Q['source']], 'VBAT_IN')
    g = Q['gate']; yg = 22.0
    a.kreska([g, (g[0], yg)], 'HMI_G')
    a.kropka((g[0], yg), 'HMI_G')
    xz = 29.0
    a.kropka((xz, yv), 'VBAT_IN')
    dw(a, 'Z', 'D5401', (xz, yg), (xz, yv), 'HMI_G', 'VBAT_IN', 'SZBZX84C15L', 'R', piny=('A', 'K'))
    a.kreska([(xz, yg), (g[0], yg)], 'HMI_G'); a.kropka((xz, yg), 'HMI_G')
    dw(a, 'R', 'R5401', (g[0], yg), (g[0], yg - 4.5), 'HMI_G', 'GND', '470 kΩ', 'R')
    a.masa((g[0], yg - 4.5))

    # ---------------- wyjście: PTC → HMI ----------------
    d = Q['drain']
    a.kreska([d, (d[0] + 2.0, yv)], 'HMI_SW')
    a.dwojnik('F', 'F5401', (d[0] + 2.0, yv), (d[0] + 6.5, yv), 'HMI_SW', 'HMI_PWR', 'PTC 0,75 A 30 V')
    xk = 62.0
    a.kreska([(d[0] + 6.5, yv), (xk, yv)], 'HMI_PWR')
    a.zewnetrzna((xk, yv), 'HMI_PWR', '8.1 zasilanie HMI (+)', 'right')

    # ---------------- sterowanie: PB1 → PUMD3 ----------------
    P = a.ic('U5401', 'PUMD3', (16.0, 13.0), (8, 7.5), PIN_PUMD, odstep={'L': 1.5, 'R': 1.5, 'T': 2.5, 'B': 2.5})
    for p_, s_ in {'2': 'HMI_PWR_OFF', '1': 'GND', '4': 'VBAT_IN', '3': 'HMI_G', '5': 'HMI_OFF_N', '6': 'HMI_OFF_N'}.items():
        a.pin('U5401', p_, s_, P[p_])
    a.zewnetrzna((P['2'][0] - 2.0, P['2'][1]), 'HMI_PWR_OFF', '2.2 PB1 (33)', 'left')
    a.kreska([(P['2'][0] - 2.0, P['2'][1]), P['2']], 'HMI_PWR_OFF')
    a.kreska([P['1'], (P['1'][0], P['1'][1] - 1.0)], 'GND'); a.masa((P['1'][0], P['1'][1] - 1.0))
    x4 = P['4'][0] + 1.2
    a.kreska([P['4'], (x4, P['4'][1]), (x4, yv)], 'VBAT_IN'); a.kropka((x4, yv), 'VBAT_IN')
    x3 = P['3'][0] + 2.6
    a.kreska([P['3'], (x3, P['3'][1]), (x3, yg), (xz, yg)], 'HMI_G')
    x56 = P['5'][0] + 0.8
    a.kreska([P['6'], (x56, P['6'][1]), (x56, P['5'][1]), P['5']], 'HMI_OFF_N')

    a.tekst((3, 38.0), 'Domyślnie załączony: bez zasilania procesora bramka Q5401 idzie do masy przez R5401 — HMI zasilane w uśpieniu i w resecie; '
            'PB1 wysoki odłącza HMI (restart, SYS-COM-010). Gałąź mocy VBAT_IN (scripts/hmi_zasilanie.py)', fontsize=6.5, color='#b45309')
    a.uwagi += [
        'Pobór w uśpieniu (załączony, procesor bez zasilania): ≤ 0,3 µA przy 12,6 V, ≤ 1,6 µA przy 14,4 V (prąd przez Zener i R5401) wobec przydziału 5 µA; bez dzielnika bramki.',
        'Zwarcie kabla HMI: prąd z gałęzi mocy (VBAT_IN) do zadziałania F5401, ≤ 49 A przez kilka ms (przy mniejszym prądzie dłużej, do 0,1 s), kryształ Q5401 ≤ 157 °C wobec 175 °C (Z56); zasilanie logiki ECU '
        '(D1102, F1101, R1101) poza obwodem — ECU pracuje dalej (SYS-COM-008). Po usunięciu zwarcia PTC wraca sam.',
        'Napięcie: Q5401 ma 40 V, F5401 30 V wobec szczytu 33,8 V na wejściu. F5401 widzi pełne napięcie tylko po zadziałaniu, czyli przy zwartym kablu i utracie akumulatora naraz.',
        'Odwrotna polaryzacja: Zener przewodzi w kierunku przewodzenia, VGS ≈ +0,7 V — Q5401 wyłączony; dioda ciała blokuje, bo wejście HMI ma własną ochronę (produkt.md H.11).',
        'F5401 i F1101 pracują do +85 °C — wnętrze obudowy z tworzywa z płytą Al do potwierdzenia w próbie cieplnej (Z54).',
        'PCB: Q5401 na polu miedzi, F5401 przy złączu; ścieżka VBAT_IN → HMI_PWR szerokości na 1 A ciągle i impuls 50 A przez kilka ms (nagrzanie ≤ 84 K).',
    ]
    U = a.uzasadnij
    U('Q5401', 'S', 'VBAT_IN — gałąź mocy przed D1102.'); U('Q5401', 'D', 'HMI_SW → F5401 → HMI.'); U('Q5401', 'G', 'HMI_G: R5401 do masy, D5401 do źródła, PNP U5401.')
    for p, t in [('2', 'Wejście NPN z PB1 (HMI_PWR_OFF); R2 wewnątrz do emitera — zatkany bez sterowania.'), ('1', 'Emiter NPN — masa.'),
                 ('6', 'Kolektor NPN → wejście PNP (HMI_OFF_N).'), ('5', 'Wejście PNP (R1 do bazy, R2 baza–emiter).'),
                 ('4', 'Emiter PNP — VBAT_IN (źródło Q5401).'), ('3', 'Kolektor PNP → bramka Q5401: wyłączenie.')]:
        U('U5401', p, t)
    for s_, t in [('VBAT_IN', 'Gałąź mocy z wejścia (1.1, przed D1102) — jak PROFET-y.'), ('HMI_G', 'Bramka Q5401.'),
                  ('HMI_SW', 'Dren Q5401 przed bezpiecznikiem.'), ('HMI_PWR', 'Plus zasilania HMI (złącze 8.1, pin 10); masa HMI pinem 21 — wspólnym z powrotem przycisków (decyzja Pawła 20.12.2026).'),
                  ('HMI_PWR_OFF', 'PB1: wysoki = HMI odłączone (SYS-COM-010); bez zasilania procesora — HMI zasilane.'),
                  ('HMI_OFF_N', 'Kolektor NPN — wejście PNP wewnątrz U5401.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(s_, t)
    return a
