"""Arkusz 4.3 — Wejścia cyfrowe: kill switch (NO, okno), START, prędkość koła, faza wałka [rezerwa 4T].

Decyzje Pawła: kill NO z R_par przy przycisku, okno w obu ścieżkach (2.12.2026); R_pull = R_par = 470 Ω, progi 15 % i 62 % VDD5
(3.12.2026, scripts/kill_okno.py); podciągnięcie kontaktronu stałe, PB4 zwolniony (3.12.2026).
Źródła: Nexperia BAS16-Q (AEC-Q101): VR 100 V, VF ≤ 715 mV przy 1 mA, ≤ 855 mV przy 10 mA; onsemi BVSS138LT1G (AEC-Q101, BSS138LT1/D):
VDS 50 V, VGS ±20 V, VGSth 0,85–1,5 V (1 mA), IDSS ≤ 0,1 µA przy 25 V, ≤ 0,5 µA przy 50 V, ≤ 5 µA przy 150 °C, RDSon ≤ 3,5 Ω przy 5 V;
ST AN4899 i karty STM32G4: na wyprowadzeniach FT/TT dodatnie wstrzykiwanie niedozwolone (brak diody do VDD) — O-073.
Rew. D 21.12.2026 (decyzja Pawła, O-076): dolny rezystor dzielnika KILL_LADDER = 2 × 20 kΩ (R4304 ∥ R4307) — rozwarcie jednego
daje na PE7 (TT_a) ≤ 1,7 V zamiast VDD5 (scripts/wejscia_adc.py p. 5).
Rew. H 23.12.2026 (decyzja Pawła, O-077): koło i wałek — TVS D4311 / D4321 zamiast 100 nF i 1 kΩ (R4313 / R4323) przed drenem; 100 nF 50 V 0603 traci pojemność
z napięciem (dren do 57 V), a ujemne wyładowanie szło przez diodę podłoża Q4310 prosto do pinu procesora (scripts/esd_wejscia.py).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '4.3', 'Wejścia cyfrowe — kill, START, koło, wałek'
REW, DATA = 'H', '2026-12-23'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
TVS = 'Nexperia PESD1IVN24-A (AEC-Q101): SOD323, dwukierunkowa, VRWM 24 V, VBR ≥ 25,5 V, VCL ≤ 42 V przy 3,5 A (8/20 µs), ≤ 17 pF, 30 kV IEC 61000-4-2, IRM ≤ 50 nA'
SE = 'scripts/esd_wejscia.py'
SK = 'scripts/kill_okno.py'
BAS = 'Nexperia BAS16-Q (AEC-Q101): VR 100 V, VF ≤ 715 mV przy 1 mA, ≤ 855 mV przy 10 mA; SOT23: 1 A, 3 K'
BSS = ('onsemi BVSS138LT1G (AEC-Q101): VDS 50 V, VGSth 0,85–1,5 V, IDSS ≤ 0,5 µA przy 50 V (≤ 5 µA przy 150 °C), RDSon ≤ 3,5 Ω przy 5 V; '
       'przesuwnik poziomu: bramka na 3,3 V, źródło do pinu z podciągnięciem do 3,3 V — pin nie widzi napięcia wiązki')


def przesuwnik(a, ref_q, ref_rg, ref_rpu, ref_c, x_d, y, siec_d, siec_s, cel, opis_c):
    """N-MOSFET jako przesuwnik poziomu: dren od wiązki (z lewej), źródło do pinu (w prawo), bramka u góry przez R z VDD3_3."""
    import schemdraw.elements as elm
    e = elm.NFet(bulk=True).scale(1.8).anchor('drain').at((x_d, y)).theta(90)
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    a.ax.text(A['drain'][0] + 0.2, A['drain'][1] - 1.1, f'{ref_q} N-MOSFET\nBVSS138L', fontsize=7.5, va='top')
    for lit, (px, py), dx, dy in (('D', A['drain'], 0.15, 0.25), ('S', A['source'], -0.15, 0.25), ('G', A['gate'], -0.25, -0.6)):
        a.ax.text(px + dx, py + dy, lit, fontsize=7, color='#1d4ed8', fontweight='bold',
                  ha='left' if lit == 'D' else 'right', va='bottom')
    a.pin(ref_q, 'D', siec_d, A['drain']); a.pin(ref_q, 'S', siec_s, A['source']); a.pin(ref_q, 'G', siec_s + '_G', A['gate'])
    g = A['gate']
    a.dwojnik('R', ref_rg, (g[0], g[1] + 3.5), g, 'VDD3_3', siec_s + '_G', '10 kΩ', strona='left')
    a.zasilanie((g[0], g[1] + 3.5), 'VDD3_3')
    s = A['source']
    xs = s[0] + 2.5
    a.kreska([s, (xs + 6.5, s[1])], siec_s)
    a.kropka((xs, s[1]), siec_s); a.kropka((xs + 3.8, s[1]), siec_s)
    a.dwojnik('R', ref_rpu, (xs, s[1] + 3.5), (xs, s[1]), 'VDD3_3', siec_s, '10 kΩ', strona='left')
    a.zasilanie((xs, s[1] + 3.5), 'VDD3_3')
    a.dwojnik('C', ref_c, (xs + 3.8, s[1]), (xs + 3.8, s[1] - 2.5), siec_s, 'GND', opis_c, strona='right')
    a.masa((xs + 3.8, s[1] - 2.5))
    a.zewnetrzna((xs + 6.5, s[1]), siec_s, cel, 'right')
    return A


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    # ---------------- kill switch ----------------
    E('C4301', '100 nF 50 V X7R', 'do doboru (O-063)', '0603',
      'ESD na przewodzie (22.12.2026: 100 nF 50 V 0603 zamiast 4,7 nF 630 V 1206): ±8 kV / 150 pF → ≤ 26 V; 330 pF → ≤ 58 V z tolerancją i mrozem (impuls < 50 µs, próba kondensatora 2,5 × 50 V); '
      f'za nim D4301 (100 V) i R4302 1 kΩ — okna i ADC w granicach ({SE} p. 4); '
      'linia przełącznika ma niską impedancję (R_pull 470 Ω) — τ ≤ 47 µs wobec 0,1 ms filtra okien i 10 ms ECU-SAF-001')
    E('D4301', 'BAS16-Q', 'BAS16-Q (AEC-Q101) — numer w O-063', 'SOT23',
      f'{BAS}. Blokuje wpływ prądu z przewodu do VDD5 przy przetarciu do akumulatora (18 V: zaporowo 13 V; bez diody ok. 30 mA do VDD5 i '
      f'przepięcie szyny); VF w budżecie poziomów ({SK})')
    E('R4301', '470 Ω 1 % 0,25 W', 'do doboru (O-063)', '1206',
      f'R_pull — decyzja Pawła 3.12.2026: R_pull = R_par → RUN w połowie źródła; STOP 10,2 mA, 49 mW; prąd styku 5–10 mA ({SK})')
    E('R4302', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603',
      f'Filtr wejścia okien: τ = 1 kΩ × 100 nF = 0,1 ms ≤ 1 ms (B.2.5.1, budżet 10 ms ECU-SAF-001); spadek od obciążenia S w budżecie ({SK})')
    E('C4302', '100 nF 50 V X7R', 'do doboru (O-063)', '0603', 'Filtr wejścia okien; przy przetarciu do 35 V napięcie < 50 V')
    E('R4303', '47 kΩ 1 %', 'do doboru (O-063)', '0603',
      'Dzielnik ADC 47 k / 10 k = 0,175: 5,2 V → 0,91 V; 18 V → 3,16 V — sam ogranicza napięcie pinu, bez klamry '
      '(STM32G4: brak dodatniego wstrzykiwania na FT/TT, O-073); jak VSOUT1 na PC2')
    for ref in ('R4304', 'R4307'):
        E(ref, '20 kΩ 1 %', 'do doboru (O-063)', '0603',
          'Dolny rezystor dzielnika ADC, jeden z dwóch równoległych (2 × 20 k = 10 k, decyzja Pawła 21.12.2026, O-076): rozwarcie jednego → '
          'PE7 ≤ 1,7 V przy 5,45 V zamiast napięcia źródła (TT_a ≤ 4,0 V). Odczyt stosunkowy do VDD5 (PD14, ten sam cykl) — tylko diagnostyka')
    E('C4303', '10 nF 50 V X7R', 'do doboru (O-063)', '0603', 'Ładunek próbkowania ADC; τ = (47 k ∥ 10 k) × 10 nF = 82 µs')
    # ---------------- START ----------------
    E('Q4301', 'BVSS138L', 'onsemi BVSS138LT1G (AEC-Q101) — zamiennik Nexperii 22.12.2026', 'SOT23',
      f'{BSS}. START_SW w uśpieniu ma napięcie akumulatora (R5201, arkusz 5.2): bramka bez zasilania → tranzystor zatkany, pobór = IDSS (≤ 0,1 µA przy 25 V, ≤ 0,5 µA przy 50 V, 25 °C); '
      'dzielnik zamiast tranzystora pobierałby z akumulatora 10–180 µA (zapas bilansu uśpienia 19 µA)')
    E('R4305', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Bramka Q4301 z 3,3 V; ogranicza prąd do szyny 3,3 V przy przebiciu dren–bramka (18 V → ≤ 1,5 mA)')
    E('R4306', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Podciągnięcie START_IN do 3,3 V: przycisk puszczony = 1, wciśnięty = 0')
    E('C4304', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Filtr START_IN: τ = 10 kΩ × 100 nF = 1 ms; drgania styku dalej w firmware')
    # ---------------- koło ----------------
    E('D4311', 'PESD1IVN24-A', 'PESD1IVN24-AX (jak D5301) — decyzja Pawła 23.12.2026', 'SOD323',
      f'{TVS}. ESD ±8 kV na przewodzie kontaktronu (O-077). Zamiast C4310 100 nF: nie zależy od pojemności pod napięciem i nie rozładowuje się przez styk (100 nF dawało impuls ok. 1,3 A przy każdym zwarciu)')
    E('R4313', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603',
      f'Między przewodem a drenem Q4310: przy ESD ogranicza prąd drenu ≤ 51 mA i prąd do pinu procesora przez diodę podłoża ≤ 100 mA przez < 0,3 µs ({SE} p. 2); '
      'poziom niski WHEEL_SPD ≤ 0,55 V (z przesunięciem masy 0,25 V) < VIL 0,90 V')
    E('R4310', '2,2 kΩ 1 % 0,125 W', 'do doboru (O-063)', '0805',
      'Stałe podciągnięcie kontaktronu z VSOUT1 (decyzja Pawła 3.12.2026, PB4 zwolniony): (5 − 0,7) V / 2,2 kΩ ≈ 2 mA prądu styku (produkt.md 5); '
      'VSOUT1 wyłączone w uśpieniu → bez poboru')
    E('D4310', 'BAS16-Q', 'BAS16-Q (AEC-Q101) — numer w O-063', 'SOT23', f'{BAS}. Blokuje wpływ prądu z przewodu do VSOUT1 przy zwarciu do akumulatora')
    E('Q4310', 'BVSS138L', 'onsemi BVSS138LT1G (AEC-Q101) — zamiennik Nexperii 22.12.2026', 'SOT23', f'{BSS}. Przewód kontaktronu do 24 V — pin PE1 najwyżej 3,3 V')
    E('R4311', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Bramka Q4310 z 3,3 V')
    E('R4312', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Podciągnięcie WHEEL_SPD do 3,3 V')
    E('C4311', '10 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Filtr drgań styku: τ = 10 kΩ × 10 nF = 0,1 ms (produkt.md 5: ~100 µs + blokada 5 ms w firmware)')
    # ---------------- wałek [rezerwa 4T] ----------------
    E('D4321', 'PESD1IVN24-A', 'PESD1IVN24-AX — jak D4311', 'SOD323', '[rezerwa 4T, nieobsadzony] jak D4311')
    E('R4323', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603', '[rezerwa 4T, nieobsadzony] jak R4313')
    E('R4320', '2,2 kΩ 1 % 0,125 W', 'do doboru (O-063)', '0805', '[rezerwa 4T, nieobsadzony; dla czujnika z otwartym kolektorem] jak R4310')
    E('D4320', 'BAS16-Q', 'BAS16-Q (AEC-Q101) — numer w O-063', 'SOT23', '[rezerwa 4T, nieobsadzony] jak D4310')
    E('Q4320', 'BVSS138L', 'onsemi BVSS138LT1G (AEC-Q101) — zamiennik Nexperii 22.12.2026', 'SOT23', '[rezerwa 4T, nieobsadzony] jak Q4310')
    E('R4321', '10 kΩ 1 %', 'do doboru (O-063)', '0603', '[rezerwa 4T, nieobsadzony] bramka Q4320')
    E('R4322', '10 kΩ 1 %', 'do doboru (O-063)', '0603', '[rezerwa 4T, nieobsadzony] podciągnięcie CAM_SIG')
    E('C4321', '1 nF 16 V X7R', 'do doboru (O-063)', '0603', '[rezerwa 4T, nieobsadzony] filtr: τ = 10 µs (sygnał Halla, nie styk)')

    # ======================= KILL =======================
    YK = 29.0
    a.zewnetrzna((18, YK), 'KILL_SW', '8 złącze — kill (NO, R_par 470 Ω)', 'left')
    a.kreska([(18, YK), (24, YK)], 'KILL_SW')
    a.kropka((20, YK), 'KILL_SW')
    a.dwojnik('C', 'C4301', (20, YK), (20, YK - 2.5), 'KILL_SW', 'GND', '100 nF', strona='left')
    a.masa((20, YK - 2.5))
    a.kropka((24, YK), 'KILL_SW')
    a.dwojnik('R', 'R4301', (24, YK + 3.5), (24, YK), 'KILL_PU', 'KILL_SW', '470 Ω (R_pull)', strona='right')
    a.dwojnik('Dsi', 'D4301', (24, YK + 7), (24, YK + 3.5), 'VDD5', 'KILL_PU', 'BAS16-Q', strona='right', piny=('A', 'K'))
    a.zasilanie((24, YK + 7), 'VDD5')
    a.dwojnik('R', 'R4302', (24, YK), (29, YK), 'KILL_SW', 'KILL_IN', '1,0 kΩ')
    a.kreska([(29, YK), (40, YK)], 'KILL_IN')
    a.kropka((31, YK), 'KILL_IN')
    a.dwojnik('C', 'C4302', (31, YK), (31, YK - 2.5), 'KILL_IN', 'GND', '100 nF', strona='right')
    a.masa((31, YK - 2.5))
    a.kropka((35, YK), 'KILL_IN')
    a.dwojnik('R', 'R4303', (35, YK), (35, YK - 4), 'KILL_IN', 'KILL_LADDER', '47 kΩ', strona='right')
    a.dwojnik('R', 'R4304', (35, YK - 4), (35, YK - 8), 'KILL_LADDER', 'GND', '20 kΩ', strona='left')
    a.kreska([(32.5, YK - 4), (35, YK - 4)], 'KILL_LADDER')
    a.dwojnik('R', 'R4307', (32.5, YK - 4), (32.5, YK - 8), 'KILL_LADDER', 'GND', '20 kΩ', strona='right')
    a.masa((32.5, YK - 8))
    a.masa((35, YK - 8))
    a.kropka((35, YK - 4), 'KILL_LADDER')
    a.kreska([(35, YK - 4), (41, YK - 4)], 'KILL_LADDER')
    a.kropka((38.5, YK - 4), 'KILL_LADDER')
    a.dwojnik('C', 'C4303', (38.5, YK - 4), (38.5, YK - 6.5), 'KILL_LADDER', 'GND', '10 nF', strona='left')
    a.masa((38.5, YK - 6.5))
    a.zewnetrzna((41, YK - 4), 'KILL_LADDER', '2.2 PE7 (38)', 'right')
    a.zewnetrzna((40, YK), 'KILL_IN', '3.2 okna ścieżek 1 i 2', 'right')
    a.tekst((29, 37.0), 'Kill: RUN 1,81–2,31 V · STOP ≤ 0,01 V · przerwa ≥ 3,81 V; progi 15 % i 62 % VDD5 (scripts/kill_okno.py)', fontsize=6.5, color='#b45309')

    # powrót masy przycisków
    a.zewnetrzna((18, 19), 'GND', '8.1 (21) powrót przycisków i masa HMI', 'left')
    a.kreska([(18, 19), (20, 19), (20, 18)], 'GND'); a.masa((20, 18))

    # ======================= START =======================
    YS = 11.0
    a.zewnetrzna((18, YS), 'START_SW', '5.2 · 8.1', 'left')
    a.kreska([(18, YS), (22, YS)], 'START_SW')
    przesuwnik(a, 'Q4301', 'R4305', 'R4306', 'C4304', 22, YS, 'START_SW', 'START_IN', '2.2 PE3 (2)', '100 nF')

    # ======================= KOŁO =======================
    for (yy, ref_t, ref_rs, sdr, ref_d, ref_r, ref_q, ref_rg, ref_rpu, ref_cf, sz, spu, sout, etk, cel, cf, dop) in [
            (20.5, 'D4311', 'R4313', 'WHEEL_D', 'D4310', 'R4310', 'Q4310', 'R4311', 'R4312', 'C4311', 'WHEEL_SW', 'WHEEL_PU', 'WHEEL_SPD',
             '8 złącze — kontaktron koła', '2.2 PE1 (98)', '10 nF', ''),
            (7.5, 'D4321', 'R4323', 'CAM_D', 'D4320', 'R4320', 'Q4320', 'R4321', 'R4322', 'C4321', 'CAM_IN', 'CAM_PU', 'CAM_SIG',
             '8 złącze — wałek [4T]', '2.2 PD4 (86)', '1 nF', ' [4T]')]:
        XW = 49.5
        a.zewnetrzna((XW, yy), sz, etk, 'left')
        a.kreska([(XW, yy), (XW + 3.5, yy)], sz)
        a.kropka((XW + 1.5, yy), sz)
        a.dwojnik('TVS', ref_t, (XW + 1.5, yy), (XW + 1.5, yy - 2.5), sz, 'GND', 'PESD1IVN24-A' + dop, strona='left')
        a.masa((XW + 1.5, yy - 2.5))
        a.kropka((XW + 3.5, yy), sz)
        a.dwojnik('Dsi', ref_d, (XW + 3.5, yy + 3.5), (XW + 3.5, yy), spu, sz, 'BAS16-Q' + dop, strona='right', piny=('A', 'K'))
        a.dwojnik('R', ref_r, (XW + 3.5, yy + 7), (XW + 3.5, yy + 3.5), 'VSOUT1', spu, '2,2 kΩ' + dop, strona='left')
        a.zasilanie((XW + 3.5, yy + 7), 'VSOUT1')
        a.dwojnik('R', ref_rs, (XW + 3.5, yy), (XW + 8.0, yy), sz, sdr, '1,0 kΩ' + dop)
        przesuwnik(a, ref_q, ref_rg, ref_rpu, ref_cf, XW + 8.0, yy, sdr, sout, cel, cf)

    a.uwagi += [
        'Kill: progi okna (15 % i 62 % VDD5) realizują obie ścieżki na arkuszu 3.2 (TLV1822-Q1 i LM2903B-Q1, decyzja Pawła 3.12.2026): 0,70–0,83 V i 2,90–3,26 V '
        'z histerezą w całym zakresie temperatur (kill_progi.py); obciążenie KILL_IN — dzielniki ścieżek po 200 kΩ.',
        'R_par 470 Ω 1 % ≥ 0,25 W zalany przy przycisku — wymóg instalacyjny (produkt.md 11). Bez R_par ECU czyta przerwę i nie pozwala uruchomić silnika (DTC-SAF-01).',
        'Test negatywny (T-SAF-025): mostek 1 kΩ równolegle do styku przy VDD5 = 4,75 V — brak odcięcia (RUN ≥ 1,48 V przy progu ≤ 0,83 V; przeliczone 3.12.2026 z obciążeniem z arkusza 3.2). Fałszywe odcięcie dopiero przy mostku < 189 Ω.',
        'KILL_LADDER (O-076): dolny rezystor 2 × 20 kΩ (R4304 ∥ R4307) — rozwarcie jednego: PE7 ≤ 1,7 V (granica TT_a 4,0 V), odczyt × 1,70; okna sprzętowe na 3.2 bez zmian.',
        'START, koło, wałek: tranzystor BVSS138L odcina pin procesora od napięcia wiązki; w uśpieniu (3,3 V wyłączone) zatkany — wejście START nie pobiera prądu z akumulatora.',
        'Wałek [rezerwa 4T]: wszystkie elementy nieobsadzone w A, B, C; pola lutownicze na wypadek czujnika fazy w odmianie 4T. Drugi przewód kontaktronu i czujnika wałka do masy ECU (pin — arkusz 8.1).',
        'PCB: D4311 (i D4321) przy złączu, przed R4313, z najkrótszą drogą do masy — ładunek ESD ma iść do masy, nie w stronę tranzystora (O-077).',
        'Powrót masy kill, START i koła wspólny z masą HMI — pin 21 złącza (decyzja Pawła 20.12.2026, jedno złącze AMPSEAL 35). Prąd HMI ≤ 1 A na przewodzie i stykach ≤ 0,25 Ω '
        'podnosi masę przycisków o ≤ 0,25 V: zapas STOP do dolnego progu 0,39 V, RUN do górnego 0,30 V; progi ścieżki 1 (0,70–0,83 / 2,90–3,26 V) mieszczą się '
        'w wymaganiu z przesunięciem (≥ 0,46 / ≥ 2,79 V) — scripts/kill_okno.py, kill_progi.py. Poziom niski na pinie: START ≤ 0,25 V, koło ≤ 0,55 V (z R4313) wobec VIL 0,90 V.',
    ]
    U = a.uzasadnij
    for q, d, s in [('Q4301', 'START_SW', 'START_IN'), ('Q4310', 'WHEEL_D', 'WHEEL_SPD'), ('Q4320', 'CAM_D', 'CAM_SIG')]:
        U(q, 'D', f'Dren od strony wiązki ({d}) — VDS 50 V.')
        U(q, 'S', f'Źródło do pinu procesora ({s}) z podciągnięciem do 3,3 V.')
        U(q, 'G', 'Bramka z 3,3 V przez 10 kΩ — tranzystor przewodzi, gdy dren spada poniżej ok. 2 V.')
    for s, t in [('KILL_SW', 'Przewód kill switcha z wiązki: przycisk NO ∥ R_par 470 Ω do powrotu masy z ECU.'),
                 ('KILL_PU', 'Między diodą blokującą a R_pull.'), ('KILL_IN', 'Węzeł po filtrze — wejście okien obu ścieżek (arkusz 3.2).'),
                 ('KILL_LADDER', 'Dzielnik 0,175 do ADC (PE7) — rozpoznanie trzech stanów w logu i komunikacie.'),
                 ('START_SW', 'Przewód przycisku START (arkusz 5.2; osobno od WAKE_SW — USB nie udaje przycisku, decyzja Pawła 8.12.2026).'), ('START_IN', 'Stan przycisku START do PE3 (aktywny niskim).'),
                 ('START_IN_G', 'Bramka Q4301.'), ('WHEEL_SW', 'Przewód kontaktronu koła.'), ('WHEEL_PU', 'Między R4310 a diodą.'), ('WHEEL_D', 'Dren Q4310 za R4313.'),
                 ('WHEEL_SPD', 'Impulsy koła do PE1 (aktywne niskim).'), ('WHEEL_SPD_G', 'Bramka Q4310.'),
                 ('CAM_IN', 'Przewód czujnika fazy wałka [4T].'), ('CAM_PU', 'Między R4320 a diodą [4T].'), ('CAM_D', 'Dren Q4320 za R4323 [4T].'),
                 ('CAM_SIG', 'Sygnał fazy wałka do PD4 [4T].'), ('CAM_SIG_G', 'Bramka Q4320 [4T].'),
                 ('VDD5', 'Szyna 5 V PMIC — podciągnięcie kill (nigdy z VSOUT1, B.2.5.1).'), ('VDD3_3', 'Szyna 3,3 V PMIC.'),
                 ('VSOUT1', 'Zasilanie czujników z PMIC.'), ('GND', 'Masa; pin 21 złącza — wspólny powrót kill, START, kontaktronu koła i masa HMI (decyzja Pawła 20.12.2026).')]:
        a.uzasadnij_siec(s, t)
    return a
