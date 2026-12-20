#!/usr/bin/env python3
"""Bilans obwodów wiązki ECU (arkusz 8.1) — z etykiet narysowanych arkuszy, nie z pamięci.

1. Zbiera z arkuszy 1.1–7.1 wszystkie etykiety kierowane do złącza (cel zaczyna się od '8')
   oraz piny złącza zapłonu J3101 (arkusz 3.1).
2. Każdą sieć z etykiety przypisuje do pozycji bilansu (prąd, klasa styku); sieć bez pozycji = błąd.
3. Dokłada obwody bez etykiety (masy: mocy, czujników; VSOUT1 do wiązki) — jawnie, z uzasadnieniem.
4. Sprawdza, czy obwody bez zapłonu mieszczą się w TE AMPSEAL 35 przy stykach złoconych (17 A) i cynowanych (8 A).
5. Sprawdza przydział pinów arkusza 8.1 (J8101 — AMPSEAL 35, decyzja Pawła 20.12.2026): każda etykieta „→ 8” ma pin i odwrotnie.

Uruchomienie: python3 scripts/zlacze_bilans.py   (kod wyjścia 1 przy niezgodności)
"""
import os, sys, math
TU = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(TU, '..', 'schemat')
sys.path[:0] = [S, os.path.join(S, 'ecu'), os.path.join(S, 'lib')]
import matplotlib; matplotlib.use('Agg')
import generuj

# ---- pozycje bilansu: sieć → (grupa, prąd ciągły/szczytowy [A], liczba styków, klasa, uwaga) ----
# klasa: S = sygnał (≤ 2,5 A), M = średni (≤ 7,5 A na styk), P = zasilanie/masa mocy, Z = zapłon (WN lub masa zapłonu)
B_PLUS_A = 17.2          # szczyt B+ (produkt.md 5, przeliczone 30.11.2026) + aux
STYK_A = {'złoto': 17.0, 'cyna': 8.0}   # TE AMPSEAL 1,3 mm: do 17 A złocone (16 AWG), do 8 A cynowane (katalog 1-1773979-2)
POKRYCIE = 'złoto'       # decyzja Pawła 20.12.2026 — jedno AMPSEAL 35 wymaga złota
n_bplus = max(2, math.ceil(B_PLUS_A / STYK_A[POKRYCIE]))   # min. 2: równoległe styki na B+ i masie mocy (podział prądu, uszkodzenie styku)
POZ = {
    'VBAT_IN':   ('zasilanie', B_PLUS_A, n_bplus, 'P', f'B+ ≈ {B_PLUS_A} A szczyt'),
    'VR_A':      ('czujnik wału', 0.01, 1, 'S', 'VR+ albo Hall [opcja] — wspólny pin (20.12.2026)'),
    'VR_B':      ('czujnik wału', 0.01, 1, 'S', 'VR−'),
    'CLT_IN':    ('analogowe', 0.002, 1, 'S', 'temp. cieczy'),
    'IAT_IN':    ('analogowe', 0.001, 1, 'S', 'temp. powietrza'),
    'GEAR_IN':   ('analogowe', 0.001, 1, 'S', 'bieg'),
    'TPS_W':     ('analogowe', 0.001, 1, 'S', 'TPS [B/C]'),
    'PRESS_W':   ('analogowe', 0.001, 1, 'S', 'ciśnienie [B/C, O-060]'),
    'IBAT_W':    ('analogowe', 0.001, 1, 'S', 'prąd akumulatora [opcja]'),
    'KILL_SW':   ('przyciski', 0.01, 1, 'S', 'kill'),
    'START_SW':  ('przyciski', 0.01, 1, 'S', 'start'),
    'WHEEL_SW':  ('cyfrowe', 0.005, 1, 'S', 'prędkość koła'),
    'CAM_IN':    ('cyfrowe', 0.005, 1, 'S', 'wałek [4T]'),
    'CANH':      ('CAN', 0.06, 1, 'S', ''),
    'CANL':      ('CAN', 0.06, 1, 'S', ''),
    'LAMP_OUT':  ('lampa PWM', 0.02, 1, 'S', ''),
    'INJ1_OUT':  ('wtrysk', 1.0, 1, 'S', 'wtryskiwacz 1 (−) [B/C]'),
    'INJ2_OUT':  ('wtrysk', 1.0, 1, 'S', 'wtryskiwacz 2 (−) [B/C]'),
    'HMI_PWR':   ('HMI', 1.0, 1, 'S', '+12 V HMI'),
    'RLY_N':     ('rozrusznik', 5.4, 1, 'M', 'klucz masy przekaźnika'),
    **{f'OUT{k}': ('PROFET', 6.0, 1, 'M', 'wyjście konfigurowalne, do 6 A') for k in range(1, 9)},
    # złącze zapłonu J3101 (arkusz 3.1)
    'EXC_HOT':   ('zapłon', 3.5, 1, 'Z', 'WN: uzwojenie wzbudzające (B/C: faza alternatora)'),
    'COIL_OUT':  ('zapłon', 8.0, 1, 'Z', 'WN: cewka (A: impuls CDI, B/C: kolektor IGBT)'),
    'GND_ZAP':   ('zapłon', 8.0, 2, 'Z', 'masa zapłonu: powrót uzwojenia + masa cewki (para z COIL_OUT)'),
}
# obwody bez etykiety „→ 8” na arkuszach — dokładane jawnie
BEZ_ETYKIETY = {
    'GND_MOC':  ('zasilanie', B_PLUS_A, n_bplus, 'P', 'masa mocy — tyle styków co B+ (produkt.md 4.4.1)'),
    'GND_CZUJ': ('analogowe', 0.1, 1, 'S', 'masa czujników — osobny pin (4.4.1, arkusz 4.2)'),
    'VSOUT1':   ('analogowe', 0.1, 1, 'S', '+5 V czujników do wiązki (arkusz 1.2/4.2)'),
}
# GND z etykietą „→ 8.1 (21)” na arkuszu 4.3 = wspólny pin powrotu przycisków i masy HMI (decyzja Pawła 20.12.2026)
POZ['GND_PRZYC'] = ('przyciski+HMI', 1.0, 1, 'S', 'wspólny powrót kill, START, koła i masa HMI (20.12.2026)')


def etykiety_do_zlacza():
    sieci = {}
    for m in generuj.ARKUSZE:
        a = m.rysuj()
        for siec, cel in getattr(a, 'etykiety', []):
            if str(cel).startswith('8'):
                if siec == 'GND':
                    siec = 'GND_PRZYC'
                sieci.setdefault(siec, set()).add(a.nr)
        import matplotlib.pyplot as plt; plt.close('all')
    return sieci


def main():
    bledy = []
    sieci = etykiety_do_zlacza()
    for s in ('EXC_HOT', 'COIL_OUT', 'GND_ZAP'):   # J3101 — piny elementu, nie etykiety
        sieci.setdefault(s, set()).add('3.1 J3101')
    # PROFET: etykieta OUT{k} → 8.1
    for s in sorted(sieci):
        if s not in POZ:
            bledy.append(f'sieć {s} (arkusz {",".join(sorted(sieci[s]))}) nie ma pozycji w bilansie')
    for s in POZ:
        if s not in sieci:
            bledy.append(f'pozycja {s} bez etykiety na żadnym arkuszu')
    wszystko = {**{k: v for k, v in POZ.items() if k in sieci}, **BEZ_ETYKIETY}

    print('1. Obwody wiązki ECU (z etykiet arkuszy + jawnie dołożone masy/VSOUT1)')
    sumy = {}
    for k, (g, i, n, kl, u) in sorted(wszystko.items(), key=lambda kv: ('PMSZ'.index(kv[1][3]), kv[1][0], kv[0])):
        sumy[kl] = sumy.get(kl, 0) + n
        print(f'   {kl}  {k:10s} {n} styk  {i:5.2f} A  {g:13s} {u}')
    nazwy = {'S': 'sygnałowe (≤ 2,5 A)', 'M': 'średnie (≤ 6 A)', 'P': 'B+ i masa mocy', 'Z': 'zapłon (2 WN + 2 masy)'}
    razem = sum(sumy.values())
    print('\n2. Suma styków:', ', '.join(f'{nazwy[k]} {sumy[k]}' for k in 'SMPZ'), f'→ razem {razem}')
    print(f'   B+ i masa mocy: po {n_bplus} styki AMPSEAL ({POKRYCIE}, {STYK_A[POKRYCIE]:.0f} A) — {B_PLUS_A} A / {STYK_A[POKRYCIE]:.0f} A = '
          f'{B_PLUS_A/STYK_A[POKRYCIE]:.2f} → {n_bplus}')

    # ---- 3. czy obwody bez zapłonu mieszczą się w AMPSEAL 35 ----
    bez_zap = razem - sumy['Z']
    print('\n3. TE AMPSEAL 35 (bez zapłonu — ECU-IGN-027: 250 VAC):')
    for pok, ia in STYK_A.items():
        n = max(2, math.ceil(B_PLUS_A / ia))
        obw = bez_zap - 2 * n_bplus + 2 * n
        print(f'   styki {pok:5s} {ia:4.1f} A: B+ i masa po {n} → {obw} obwodów, zapas {35 - obw:+d}')
    if bez_zap > 35:
        bledy.append(f'{bez_zap} obwodów bez zapłonu > 35 gniazd AMPSEAL')
    # ---- 4. przydział pinów arkusza 8.1 (AMPSEAL 35, decyzja Pawła 20.12.2026) ----
    import arkusz_8_1_zlacze as z
    a81 = z.rysuj()
    import matplotlib.pyplot as plt; plt.close('all')
    piny = {}
    for (ref, pin), siec in a81.piny.items():
        if ref == 'J8101':
            piny.setdefault(siec, []).append(f'{ref}.{pin}')
    print('\n4. Arkusz 8.1 (J8101 — TE AMPSEAL 35):')
    for s_ in sorted(sieci):
        if s_ in ('EXC_HOT', 'COIL_OUT', 'GND_ZAP'):
            continue                                     # zapłon — J3101 na arkuszu 3.1
        siec = 'GND' if s_ == 'GND_PRZYC' else s_
        if siec not in piny:
            bledy.append(f'etykieta {s_} → 8 bez pinu na arkuszu 8.1')
    for siec, lista in sorted(piny.items()):
        if siec in ('GND', 'NC', 'VSOUT1'):
            continue
        if siec not in sieci:
            bledy.append(f'pin {",".join(lista)} ({siec}) — brak etykiety „→ 8” na arkuszu źródłowym')
    n_gnd = len(piny.get('GND', [])); n_b = len(piny.get('VBAT_IN', [])); n_nc = len(piny.get('NC', []))
    zajete = sum(len(v) for k, v in piny.items() if k != 'NC')
    print(f'   zajęte {zajete} z 35, zapas {n_nc}; B+ {n_b} styki, masy {n_gnd} piny (mocy {n_bplus}, czujników 1, przycisków i HMI 1)')
    oczek = razem - sumy['Z']
    if zajete != oczek:
        bledy.append(f'arkusz 8.1: zajęte {zajete}, bilans (bez zapłonu) {oczek}')
    if zajete + n_nc != 35:
        bledy.append(f'arkusz 8.1: {zajete + n_nc} pinów zamiast 35')
    if n_b != n_bplus or n_gnd != n_bplus + 2:
        bledy.append(f'arkusz 8.1: B+ {n_b} (ma być {n_bplus}), masy {n_gnd} (ma być {n_bplus + 2})')
    if bledy:
        print('\n✗ ' + '\n✗ '.join(bledy)); return 1
    print('\nBilans zgodny z etykietami arkuszy.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
