"""Arkusz 3.3 — Pomiary WN: napięcie kondensatora zapłonowego (PC0) i uzwojenia wzbudzającego (PC4).

Dzielniki samoograniczające (O-073 — bez dodatniego wstrzykiwania do pinów): 1500 V daje ≤ 3,15 V < VDDA min.
CAP_V_SENSE 1 : 501: ECU-IGN-028 (próbka przed iskrą), ECU-IGN-029 (60 V po 5 s), ECU-IGN-041 (watchdog analogowy 380 V).
EXC_V_SENSE 1 : 751 z zerem w VDDA/3: ECU-IGN-019 (impulsy uzwojenia i kierunek ze znaku napięcia), ECU-SAF-021 (zanik napięcia w STOP).
Rew. F 31.12.2026 (decyzja Pawła 30.12.2026, O-081): uzwojenie mierzone przed diodą D3102 (sieć EXC_IN), więc widać też napięcie ujemne;
R3318 do VDDA przesuwa zero do VDDA/3 — zakres od −800 V. Dotąd D3102 obcinała ujemny półokres i kierunku nie dało się poznać ze znaku.
Obliczenia: scripts/pomiary_wn.py.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '3.3', 'Pomiary WN: kondensator i uzwojenie wzbudzające'
REW, DATA = 'F', '2026-12-31'
STATUS = 'DO PRZEGLĄDU — napięcie uzwojenia ze znakiem'
PW = 'scripts/pomiary_wn.py'
KOA = 'KOA HV73V2BTTD1004D (HV73V2B, AEC-Q200, 800 V, ±100 ppm/K) — dostępność O-063'
PAN = 'Panasonic ERA-3AEB203V (0,1 %, ±25 ppm/K, AEC-Q200) — dostępność O-063'


def lancuch(a, nr0, y, siec_hv, cel_hv, siec_adc, cel_adc, opis_hv):
    """Pięć rezystorów WN w szeregu, dwa dolne równolegle, kondensator filtra, etykieta do pinu ADC."""
    x0 = 9.0
    a.zewnetrzna((x0 - 1.5, y), siec_hv, cel_hv, 'left')
    a.kreska([(x0 - 1.5, y), (x0, y)], siec_hv)
    sieci = [siec_hv] + [f'{siec_adc}_D{i}' for i in range(1, 5)] + [siec_adc]
    for i in range(5):
        ref = f'R{nr0 + i}'
        a.dwojnik('R', ref, (x0 + 4.0 * i, y), (x0 + 4.0 * (i + 1), y), sieci[i], sieci[i + 1], '1,00 MΩ')
    xw = x0 + 20.0
    for dx, ref in ((0.0, f'R{nr0 + 5}'), (2.6, f'R{nr0 + 6}')):
        a.kropka((xw + dx, y), siec_adc)
        a.dwojnik('R', ref, (xw + dx, y), (xw + dx, y - 3.5), siec_adc, 'GND', '20,0 kΩ', strona='left')
        a.masa((xw + dx, y - 3.5))
    ref_c = f'C{nr0}'
    a.kropka((xw + 5.2, y), siec_adc)
    a.dwojnik('C', ref_c, (xw + 5.2, y), (xw + 5.2, y - 3.5), siec_adc, 'GND', '470 pF', strona='left')
    a.masa((xw + 5.2, y - 3.5))
    a.kreska([(xw, y), (xw + 9.0, y)], siec_adc)
    if siec_adc == 'EXC_V_SENSE':              # przesunięcie zera do VDDA/3
        a.kropka((xw + 7.4, y), siec_adc)
        a.dwojnik('R', 'R3318', (xw + 7.4, y), (xw + 7.4, y + 3.5), siec_adc, 'VDDA', '20,0 kΩ', strona='right')
        a.zasilanie((xw + 7.4, y + 3.5), 'VDDA')
    a.zewnetrzna((xw + 9.0, y), siec_adc, cel_adc, 'right')
    # granica stref
    xg = x0 + 19.6
    a.ax.plot([xg, xg], [y - 4.6, y + 2.6], ls='--', lw=0.8, color='#b45309')
    a.ax.text(xg - 0.3, y + 2.2, '← strefa WN', fontsize=6.5, ha='right', color='#b45309')
    a.ax.text(xg + 0.3, y + 2.2, 'logika →', fontsize=6.5, ha='left', color='#b45309')
    a.ax.text(x0, y + 2.2, opis_hv, fontsize=7.5, fontweight='bold')
    return xw


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    for nr0, nazwa in ((3301, 'kondensatora (CAP_HV)'), (3311, 'uzwojenia wzbudzającego (EXC_IN)')):
        for i in range(5):
            E(f'R{nr0 + i}', '1,00 MΩ 0,5 % 0,33 W', KOA, '1206',
              f'Łańcuch WN napięcia {nazwa}: 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; '
              f'długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW ({PW})')
        for i in (5, 6):
            E(f'R{nr0 + i}', '20,0 kΩ 0,1 % 0,1 W', PAN, '0603',
              f'Dolny rezystor dzielnika {"1 : 501" if nr0 == 3301 else "1 : 751 (z R3318)"}, dwa równolegle: rozwarcie jednego powiększa odczyt {"2" if nr0 == 3301 else "1,5"} raza, ale pin zostaje ≤ VDDA do 750 V '
              f'(lawina Q3103) — usterka widoczna w odczycie, bez wstrzykiwania do procesora ({PW})')
        E(f'C{nr0}', '470 pF 50 V C0G', 'do doboru (O-063)', '0603',
          f'Filtr i zasobnik dla próbkowania ADC: τ = {"4,7 µs (opóźnienie 12 V przy 2,5 V/µs, wliczone w ECU-IGN-041)" if nr0 == 3301 else "3,1 µs"}; '
          f'ładunek C_ADC przy próbkowaniu ≥ 92,5 cykla ≤ 0,7 % ({PW})')

    E('R3318', '20,0 kΩ 0,1 % 0,1 W', PAN, '0603',
      f'Przesuwa zero pomiaru uzwojenia do VDDA/3 (ok. 1,10 V): widać napięcie od −800 do +1600 V, a kierunek obrotu poznaje się ze znaku (ECU-IGN-019). '
      f'Ta sama szyna co odniesienie ADC, więc zmiany VDDA się skracają; ten sam rezystor co dolne — wspólny dryf. Rozwarcie albo zwarcie widać od razu przy stojącym silniku: odczyt inny niż VDDA/3 ({PW})')

    y1, y2 = 29.0, 16.0
    lancuch(a, 3301, y1, 'CAP_HV', '3.1', 'CAP_V_SENSE', '2.2 PC0 (15)', 'Napięcie kondensatora zapłonowego — 1 : 501')
    lancuch(a, 3311, y2, 'EXC_IN', '3.1', 'EXC_V_SENSE', '2.2 PC4 (30)', 'Napięcie uzwojenia ze znakiem — 1 : 751')

    a.tekst((51.0, 31.0), 'CAP_V_SENSE (ADC1, ciągle, watchdog analogowy):', fontsize=7.5, fontweight='bold')
    a.tekst((51.0, 29.6), '• 380 V → zwarcie uzwojenia przez PB4 (ECU-IGN-041), DTC-IGN-12', fontsize=7)
    a.tekst((51.0, 28.5), '• próbka przed iskrą, z TIM3 (ECU-IGN-028), 60 V po 5 s (ECU-IGN-029)', fontsize=7)
    a.tekst((51.0, 27.4), '• 0,40 V/kod; błąd ≤ 3,8 % + 1,6 V; 1500 V → 3,05 V na pinie', fontsize=7)
    a.tekst((51.0, 18.0), 'EXC_V_SENSE (ADC2, ciągle, okres ≤ 5 µs):', fontsize=7.5, fontweight='bold')
    a.tekst((51.0, 16.6), '• 0 V na uzwojeniu = VDDA/3 na pinie; zakres −800…+1600 V; 0,61 V/kod', fontsize=7)
    a.tekst((51.0, 15.5), '• impuls uzwojenia zaczyna się, gdy napięcie wraca z < −8 V powyżej −4 V (firmware.md C.1.3)', fontsize=7)
    a.tekst((51.0, 14.4), '• koniec wypustu: napięcie ujemne, > 1 V na 100 obr/min (min. 4 V) = obrót w przód (ECU-IGN-019)', fontsize=7)
    a.tekst((51.0, 13.3), '• STOP: dodatnia połówka < 10 V = ścieżka 1 kill działa (ECU-SAF-021)', fontsize=7)

    a.uwagi += [
        'Dzielniki samoograniczające (O-073): przy 1500 V na pinie ≤ 3,05 V (kondensator) i ≤ 3,12 V (uzwojenie) < VDDA min. 3,23 V — bez diod ograniczających i bez dodatniego wstrzykiwania. '
        'Rozwarcie jednego rezystora dolnego: pin ≤ VDDA do 750 V (lawina Q3103); obu naraz — podwójna usterka.',
        'Masa dolnych rezystorów i C3301/C3311 — masa płytki przy procesorze (VSSA), nie GND_IGN. Łańcuchy WN przekraczają granicę stref; '
        'pięć rezystorów 1206 w szeregu daje odstęp ≥ 3,0 mm po powierzchni (ECU-IGN-027, napięcie projektowe 600 V; produkt.md 4.4.1).',
        'Firmware: PC0 w ciągłej konwersji ADC1 z watchdogiem analogowym, okres ≤ 5 µs, próbkowanie ≥ 92,5 cykla; PC4 w ciągłej konwersji ADC2, '
        'okres ≤ 5 µs; zero (VDDA/3) firmware odczytuje przy stojącym silniku i odejmuje (pomiary_wn.py, blok_cdi.py).',
        'Łańcuch kondensatora (5 MΩ) rozładowuje go dodatkowo; wymaganie ECU-IGN-026 spełnia sam łańcuch R3104–R3106 (arkusz 3.1).',
        'Warianty B/C (decyzja Pawła 5.12.2026, O-074): na EXC_IN faza alternatora — kierunek obrotu; R3316/R3317 = 150 kΩ ERA-3AEB154V (1 : 67,7), '
        'R3318 nieobsadzony, D3102 i tłumik (arkusz 3.1) też; pozostałe elementy bez zmian (pomiary_wn.py pkt 5, produkt.md 3.3).',
    ]
    for siec, t in [('CAP_HV', 'Kondensator zapłonowy (arkusz 3.1).'), ('EXC_IN', 'Przewód uzwojenia wzbudzającego przed diodą D3102 (arkusz 3.1).'),
                    ('CAP_V_SENSE', 'Napięcie kondensatora / 501 → PC0 (ADC1_IN6).'), ('EXC_V_SENSE', 'VDDA/3 + napięcie uzwojenia / 751 → PC4 (ADC2_IN5).'), ('VDDA', 'Zasilanie analogowe procesora (arkusz 2.1) — odniesienie ADC.'),
                    ('GND', 'Masa płytki (VSSA).')]:
        a.uzasadnij_siec(siec, t)
    for i in range(1, 5):
        a.uzasadnij_siec(f'CAP_V_SENSE_D{i}', 'Węzeł łańcucha WN.'); a.uzasadnij_siec(f'EXC_V_SENSE_D{i}', 'Węzeł łańcucha WN.')
    return a
