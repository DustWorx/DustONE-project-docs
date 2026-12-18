#!/usr/bin/env python3
"""Bilans obwodów wiązki ECU (arkusz 8.1) — z etykiet narysowanych arkuszy, nie z pamięci.

1. Zbiera z arkuszy 1.1–7.1 wszystkie etykiety kierowane do złącza (cel zaczyna się od '8')
   oraz piny złącza zapłonu J3101 (arkusz 3.1).
2. Każdą sieć z etykiety przypisuje do pozycji bilansu (prąd, klasa styku); sieć bez pozycji = błąd.
3. Dokłada obwody bez etykiety (masy: mocy, czujników, HMI; VSOUT1 do wiązki) — jawnie, z uzasadnieniem.
4. Liczy gniazda dla jednego złącza z rastrem 4,42 mm (Deutsch DRC) z pustymi gniazdami wokół WN.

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
STYK_DRC20_A = 7.5       # Deutsch DRC/DTM rozmiar 20 — TE: 7,5 A na styk (bez deratingu przy pełnym obsadzeniu — do karty)
n_bplus = math.ceil(B_PLUS_A / STYK_DRC20_A) + 1   # +1: zapas na derating pełnego obsadzenia i 50 °C (do potwierdzenia w karcie)
POZ = {
    'VBAT_IN':   ('zasilanie', B_PLUS_A, n_bplus, 'P', f'B+ ≈ {B_PLUS_A} A szczyt'),
    'VR_A':      ('czujnik wału', 0.01, 1, 'S', 'VR+'),
    'VR_B':      ('czujnik wału', 0.01, 1, 'S', 'VR−'),
    'HALL_IN':   ('czujnik wału', 0.01, 1, 'S', 'Hall [opcja] — pin zostaje (uniwersalność)'),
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
    'GND_HMI':  ('HMI', 1.0, 1, 'S', 'masa HMI — osobny pin (3.11.2026)'),
    'VSOUT1':   ('analogowe', 0.1, 1, 'S', '+5 V czujników do wiązki (arkusz 1.2/4.2)'),
}
# GND z etykietą „8 złącze — powrót masy kill i START” = osobny pin powrotu przycisków
POZ['GND_PRZYC'] = ('przyciski', 0.02, 1, 'S', 'wspólny powrót kill i START (3.11.2026)')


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
    print(f'   B+ i masa mocy: po {n_bplus} styki rozmiaru 20 ({STYK_DRC20_A} A) — {B_PLUS_A} A / {STYK_DRC20_A} A = '
          f'{B_PLUS_A/STYK_DRC20_A:.2f} → {math.ceil(B_PLUS_A/STYK_DRC20_A)} + 1 zapasu na derating')

    # ---- jedno złącze z rastrem 4,42 mm: puste gniazda wokół pinów WN ----
    raster = 4.42; pad = 2.0; odstep_wn = 4.5   # ECU-IGN-027: ≥ 4,5 mm po powierzchni
    g_orto = raster - pad; g_diag = raster * math.sqrt(2) - pad; g_2 = 2 * raster - pad
    print(f'\n3. Raster 4,42 mm, pole Ø{pad} mm: odstęp pól sąsiednich {g_orto:.2f} mm, po skosie {g_diag:.2f} mm, '
          f'co drugie gniazdo {g_2:.2f} mm (wymóg {odstep_wn} mm)')
    if g_diag >= odstep_wn:
        bledy.append('założenie rozmieszczenia nieaktualne — skos spełnia odstęp')
    # piny WN w dwóch narożnikach krótszego boku: po 3 sąsiadów (orto + skos) puste
    puste = 3 + 3
    zap = sumy['Z'] + puste
    potrzeba = razem + puste
    print(f'   EXC_HOT i COIL_OUT w narożnikach jednej krawędzi, GND_ZAP 2 gniazda dalej: puste gniazda {puste} '
          f'→ zapłon zajmuje {zap} gniazd')
    print(f'   Potrzeba w jednym złączu: {potrzeba} gniazd (bez zapasu)')
    for n in (50, 60):
        print(f'   DRC {n}: zapas {n - potrzeba}')
    if bledy:
        print('\n✗ ' + '\n✗ '.join(bledy)); return 1
    print('\nBilans zgodny z etykietami arkuszy.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
