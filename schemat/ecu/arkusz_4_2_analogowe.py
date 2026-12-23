"""Arkusz 4.2 — Wejścia analogowe z wiązki: NTC cieczy i powietrza, pozycja biegu, TPS (wszystkie warianty), ciśnienie [B/C], prąd akumulatora [opcja].

Decyzje Pawła 5.12.2026: dzielnik samoograniczający 47 kΩ / 10 kΩ na każdym wejściu z wiązki (O-073); czujnik cieczy Bety
TDK B57301K0103A001; w A bez czujnika powietrza; podział dawnego 4.2 na 4.2 (wiązka) i 4.4 (pomiary wewnętrzne).
Rew. B 8.12.2026 (decyzje Pawła, uniwersalność): jeden R_PU dla wszystkich motocykli — ciecz 2,2 kΩ, powietrze 5,6 kΩ, krzywa czujnika
w aplikacji (ECU-SEN-004/005); TPS używany także w A, gdy motocykl go ma (ECU-IGN-020); R4210, R4213, R4216 nieobsadzone we wszystkich wariantach.
Obliczenia: scripts/wejscia_adc.py (napięcie na pinie przy zwarciu do 18 V), scripts/wejscia_ntc.py (R_PU, błąd ±3 °C).
Źródła: ST DS12288 Rev 6 tab. 12, 14, 15, 17 (typy pinów, VIN, IINJ); Panasonic ERA-V (ERA-3V 0603 0,125 W przy 85 °C, ERA-6V 0805
0,25 W, ±25 ppm/K, AEC-Q200, odporność ESD AEC-Q200-002 HBM klasa 1C / 2); TDK K301-A001 (B57301K0103A001: R25 9959 Ω,
R60 3000 Ω ±2 %, B25/100 3460 K ±1 %, Top,max 110 °C); Melexis MLX90316 rev 011 s. 10–11 (obciążenie wyjścia ≥ 1 kΩ, diagnostyka
przerwy VSS przy rezystorze do masy ≤ 10 kΩ, przerwy VDD przy rezystorze do masy ≥ 1 kΩ; pobór 8,5–11 mA w trybie wolnym).
Rew. C 21.12.2026 (decyzja Pawła, O-076): na pinach TT_a (PC1, PD8, PA4, PB13) dolny rezystor dzielnika = 2 × 20,0 kΩ równolegle —
rozwarcie jednego daje na pinie ≤ 1,5 V zamiast napięcia źródła (scripts/wejscia_adc.py p. 5). Numery ERA-V poprawione na
kod czterocyfrowy producenta (ERA-3VEB4702V, -1002V, -2002V, -5601V, ERA-6VEB2201V; trzycyfrowe nie istnieją w serii ERA-V).
Rew. F 23.12.2026 (decyzja Pawła, O-077): dioda TVS D4201–D4206 zamiast 4,7 nF 630 V przy złączu — przy rozwartym przewodzie cały ładunek
wyładowania szedł przez 47 kΩ na pin (8–17 V); TVS odprowadza go do masy (scripts/esd_wejscia.py p. 3).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '4.2', 'Wejścia analogowe z wiązki'
REW, DATA = 'F', '2026-12-23'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
TVS = 'Nexperia PESD1IVN24-A (AEC-Q101): SOD323, dwukierunkowa, VRWM 24 V, VBR ≥ 25,5 V, VCL ≤ 42 V przy 3,5 A (8/20 µs), ≤ 17 pF, 30 kV IEC 61000-4-2, IRM ≤ 50 nA'
SE = 'scripts/esd_wejscia.py'
ERA3V = 'Panasonic ERA-3V (0,1 %, ±25 ppm/K, AEC-Q200, anti-ESD HBM 1C, 0,125 W przy 85 °C)'
ERA3A = 'Panasonic ERA-3A (0,1 %, ±25 ppm/K, AEC-Q200, 0,1 W przy 85 °C)'
ERA6V = 'Panasonic ERA-6V (0,1 %, ±25 ppm/K, AEC-Q200, anti-ESD HBM 2, 0,25 W przy 85 °C)'
# O-076: kanały na pinach TT_a — dolny rezystor dzielnika jako dwa 20,0 kΩ równolegle (numer drugiego rezystora)
DRUGI_DOLNY = {'CLT_IN': 'R4219', 'GEAR_IN': 'R4220', 'TPS_W': 'R4221', 'IBAT_W': 'R4222'}
SA, SN = 'scripts/wejscia_adc.py', 'scripts/wejscia_ntc.py'

# (sieć węzła, sieć pinu, etykieta złącza, cel, rodzaj, R_pu/pull-down, opis R, C pinu)
KANALY = [
    ('CLT_IN', 'CLT_NTC', '8 NTC cieczy', '2.2 PC1 (16)', 'pu', '2,2 kΩ', '1 µF'),
    ('IAT_IN', 'IAT_NTC', '8 NTC powietrza [B/C]', '2.2 PE12 (43)', 'pu', '5,6 kΩ', '1 µF'),
    ('GEAR_IN', 'GEAR_POS', '8 czujnik biegu', '2.2 PD8 (55)', 'pd', '10 kΩ', '100 nF'),
    ('TPS_W', 'TPS_IN', '8 TPS', '2.2 PA4 (26)', 'pd', 'nieobs.', '100 nF'),
    ('PRESS_W', 'PRESS_IN', '8 ciśnienie', '2.2 PE8 (39)', 'pd', 'nieobs.', '100 nF'),
    ('IBAT_W', 'IBAT_SENSE', '8 prąd akum.', '2.2 PB13 (52)', 'pd', 'nieobs.', '100 nF'),
]
POZ = [(11, 31.0), (11, 19.0), (11, 7.0), (50, 31.0), (50, 19.0), (50, 7.0)]


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    for i, (wez, pin, etk, cel, rodzaj, opis_r, opis_cp) in enumerate(KANALY):
        nc, nr = 4201 + 2 * i, 4201 + 3 * i
        dt = f'D{4201 + i}'
        E(dt, 'PESD1IVN24-A', 'PESD1IVN24-AX (jak D5301) — decyzja Pawła 23.12.2026', 'SOD323',
          f'{TVS}. ESD ±8 kV przy odpiętym czujniku: pin ≤ 1 V, bez TVS 8–17 V przy 4,7 nF ({SE} p. 3). Zwarcie przewodu do 18 V: nie przewodzi; '
          'upływ × 2,2 kΩ ≤ 0,1 mV — bez wpływu na pomiar')
        if rodzaj == 'pu':
            if wez == 'CLT_IN':
                E(f'R{nr}', '2,2 kΩ 0,1 %', 'ERA-6VEB2201V — dostępność O-063', '0805',
                  f'{ERA6V}. Podciągnięcie NTC z VSOUT1, jedno dla wszystkich motocykli (decyzja Pawła 8.12.2026), krzywa czujnika w aplikacji. '
                  f'Błąd ECU: NTC 10 kΩ (TDK B57301K0103A001, Beta) ≤ ±2,3 K w 10…110 °C, ±3,1 K przy 0 °C; NTC 2,5 kΩ (KTM, Z50) ≤ ±2,9 K '
                  f'w 10…110 °C, ±3,7 K przy 120 °C — ECU-SEN-004 ({SN}). Zwarcie przewodu do 18 V: 77 mW < 0,25 W; prąd do VSOUT1 5,9 mA')
            else:
                E(f'R{nr}', '5,6 kΩ 0,1 %', 'ERA-3VEB5601V — dostępność O-063', '0603',
                  f'{ERA3V}. Podciągnięcie NTC powietrza z VSOUT1, jedno dla wszystkich motocykli; błąd ECU ≤ ±2,9 K w −20…+80 °C dla NTC 10 kΩ '
                  f'i NTC 2,5 kΩ (KTM, Z50) — ECU-SEN-005 ({SN}); 2,7 kΩ dawało ±5,3 K przy −20 °C dla NTC 10 kΩ. Zwarcie do 18 V: 30 mW. '
                  'W A obsadzony bez czujnika: wejście czyta przerwę, firmware w konfiguracji A jej nie zgłasza')
        else:
            if wez == 'GEAR_IN':
                E(f'R{nr}', '10,0 kΩ 0,1 %', 'ERA-3VEB1002V — dostępność O-063', '0603',
                  f'{ERA3V}. Rezystor do masy dla diagnostyki MLX90316: przerwa VSS → 4 % VDD przy RL ≤ 10 kΩ, przerwa VDD → 0–1 % VDD '
                  '(karta rev 011 s. 10–11); obciążenie wyjścia 10 k ∥ 57 k = 8,5 kΩ ≥ 1 kΩ. Zwarcie do 18 V: 32 mW')
            else:
                E(f'R{nr}', 'nieobsadzony', 'nie obsadzać — pole rezerwowe', '0603',
                  'Nieobsadzony we wszystkich wariantach (8.12.2026): przerwę przewodu wykrywa dzielnik 47 k + 10 k, który ściąga wejście do 0 V, '
                  'poniżej zakresu czujnika 0,5–4,5 V → usterka w firmware. Rezystor do masy pogarszałby liniowość TPS potencjometrycznego. '
                  'Pole tylko dla czujnika, którego własna diagnostyka wymaga obciążenia (np. Melexis: ≤ 10 kΩ, jak R4207)')
        E(f'R{nr + 1}', '47,0 kΩ 0,1 %', 'ERA-3VEB4702V — dostępność O-063', '0603',
          f'{ERA3V}. Dzielnik samoograniczający 47 k / 10 k (decyzja Pawła 5.12.2026, O-073): 18 V → ≤ 3,26 V na pinie '
          f'(TT: ≤ 3,30 V przy VDD 3,00 V; bez zasilania ≤ 4,0 V) — {SA}; przy 18 V 14,8 V i 4,7 mW na rezystorze')
        r2 = DRUGI_DOLNY.get(wez)
        if r2:
            for ref in (f'R{nr + 2}', r2):
                E(ref, '20,0 kΩ 0,1 %', 'ERA-3AEB203V — dostępność O-063', '0603',
                  f'{ERA3A}. Za TVS i 47 kΩ — bez udziału w ESD z wiązki. Dolny rezystor dzielnika, jeden z dwóch równoległych (2 × 20 k = 10 k, decyzja Pawła 21.12.2026, O-076): '
                  f'rozwarcie jednego → 47 k / 20 k, pin ≤ 1,5 V przy 5 V na wejściu (bez rozwarcia {SA} p. 5), odczyt × 1,70 — '
                  'wykrywalność w firmware wg czujnika (O-076). Ta sama seria co dzielnik VSOUT1 (arkusz 4.4) — pomiar stosunkowy')
        else:
            E(f'R{nr + 2}', '10,0 kΩ 0,1 %', 'ERA-3AEB103V — dostępność O-063', '0603',
              f'{ERA3A}. Za TVS i 47 kΩ — bez udziału w ESD z wiązki. Dolny rezystor dzielnika; ta sama seria co dzielnik VSOUT1 (arkusz 4.4) — pomiar stosunkowy, błędy się znoszą. '
              'Pin FT_a: rozwarcie → ≤ 5 V ≤ 5,5 V (O-076 — bez drugiego rezystora)')
        tau = '8,3 ms (fg ≈ 19 Hz)' if opis_cp == '1 µF' else '0,83 ms (fg ≈ 190 Hz)'
        E(f'C{nc + 1}', f'{opis_cp} 16 V X7R', 'do doboru (O-063)', '0603',
          f'Ładunek próbkowania ADC i filtr: τ = (47 k ∥ 10 k) × {opis_cp} = {tau} (produkt.md 5.1: NTC ~10 Hz, czujniki ~200 Hz)')

        x0, y = POZ[i]
        a.zewnetrzna((x0, y), wez, etk, 'left')
        a.kreska([(x0, y), (x0 + 8.5, y)], wez)
        a.kropka((x0 + 2.5, y), wez)
        a.dwojnik('TVS', dt, (x0 + 2.5, y), (x0 + 2.5, y - 3), wez, 'GND', 'PESD1IVN24-A', strona='right')
        a.masa((x0 + 2.5, y - 3))
        a.kropka((x0 + 6, y), wez)
        if rodzaj == 'pu':
            a.dwojnik('R', f'R{nr}', (x0 + 6, y + 4), (x0 + 6, y), 'VSOUT1', wez, opis_r, strona='right')
            a.zasilanie((x0 + 6, y + 4), 'VSOUT1')
        else:
            a.dwojnik('R', f'R{nr}', (x0 + 6, y), (x0 + 6, y - 4), wez, 'GND', opis_r, strona='left')
            a.masa((x0 + 6, y - 4))
        a.dwojnik('R', f'R{nr + 1}', (x0 + 8.5, y), (x0 + 12.0, y), wez, pin, '47,0 kΩ 0,1 %')
        a.kreska([(x0 + 12.0, y), (x0 + 20, y)], pin)
        a.kropka((x0 + 13.5, y), pin)
        a.dwojnik('R', f'R{nr + 2}', (x0 + 13.5, y), (x0 + 13.5, y - 4), pin, 'GND', '20,0 kΩ' if r2 else '10,0 kΩ', strona='right' if r2 else 'left')
        a.masa((x0 + 13.5, y - 4))
        if r2:
            a.kropka((x0 + 15.5, y), pin)
            a.dwojnik('R', r2, (x0 + 15.5, y), (x0 + 15.5, y - 4), pin, 'GND', '20,0 kΩ', strona='left')
            a.masa((x0 + 15.5, y - 4))
        a.kropka((x0 + 19.0, y), pin)
        a.dwojnik('C', f'C{nc + 1}', (x0 + 19.0, y), (x0 + 19.0, y - 3), pin, 'GND', opis_cp, strona='left')
        a.masa((x0 + 19.0, y - 3))
        a.zewnetrzna((x0 + 20, y), pin, cel, 'right')

    a.tekst((3, 38.0), 'Każde wejście z wiązki: dzielnik samoograniczający 47 k / 10 k — zwarcie przewodu do 18 V daje ≤ 3,26 V na pinie (O-073, scripts/wejscia_adc.py)',
            fontsize=6.5, color='#b45309')
    a.uwagi += [
        'Piny ADC STM32G474 nie mają diody do VDD (DS12288 tab. 15: dodatnie wstrzykiwanie niemożliwe) — rezystor szeregowy niczego nie ogranicza, '
        'napięcie pinu wyznacza dzielnik. Granice: TT_a (PC1, PD8, PA4, PB13) ≤ VDD + 0,3 = 3,30 V przy VDD 3,00 V (tab. 17); FT_a (PE12, PE8) ≤ 5,5 V; bez zasilania ≤ 4,0 V (tab. 14).',
        'Pomiar stosunkowy do VSOUT1 (ECU-SEN-011): VSOUT1 mierzony takim samym dzielnikiem 47 k / 10 k z serii ERA-3V (arkusz 4.4, PC2). '
        'Zwarcie przewodu NTC do akumulatora wpycha prąd przez R_PU w VSOUT1 (do 8,7 mA) — VSOUT1 znosi −2…18 V (karta PMIC), pomiary stosunkowe '
        'w czasie usterki niewiarygodne → wartości zastępcze (DTC-PWR-08a).',
        'R_PU jeden dla wszystkich motocykli (8.12.2026): ciecz 2,2 kΩ, powietrze 5,6 kΩ; obwiednia czujników NTC 2,5 kΩ / 20 °C … 10 kΩ / 25 °C, '
        'krzywa wybierana w aplikacji. Krzywa czujników KTM — założenie Z50; fałsz zmienia tylko tabelę w aplikacji. Czujnik Bety ma Top,max 110 °C.',
        'MLX90316: pobór 8,5–11 mA w trybie wolnym, 13,5–16 mA w szybkim — budżet VSOUT1 (Z28) przewiduje ≤ 12 mA, więc tylko tryb wolny. '
        'Zakres wyjścia czujnika programować z marginesem nad 4 % (przerwa VSS) — progi usterek w firmware per czujnik. Wykonalność mechaniczna — O-031.',
        'TPS, ciśnienie, prąd akumulatora: dzielniki obsadzone we wszystkich wariantach; R4210, R4213, R4216 nieobsadzone — wejście uniwersalne dla czujników 0–5 V.',
        'Pojedyncza usterka (O-076, decyzja Pawła 21.12.2026): na pinach TT_a dolny rezystor = 2 × 20,0 kΩ (R4203 ∥ R4219, R4209 ∥ R4220, R4212 ∥ R4221, '
        'R4218 ∥ R4222). Rozwarcie jednego: pin ≤ 1,5 V przy 5 V na wejściu (granica 4,0 V), odczyt × 1,70. Piny FT_a (PE12, PE8): jeden 10 kΩ — rozwarcie ≤ 5 V ≤ 5,5 V.',
        'PCB: D4201–D4206 (TVS) przy złączu, przed rezystorami, z najkrótszą drogą do masy; rezystory 47 kΩ przy granicy strefy złącza; R i C dzielników tuż przy pinach procesora; ścieżki z wiązki z dala od strefy WN i VR (produkt.md 4.4).',
    ]
    for s, t in [('CLT_IN', 'Przewód czujnika temperatury cieczy (NTC do masy czujników).'),
                 ('IAT_IN', 'Przewód czujnika temperatury powietrza (NTC do masy czujników) [B/C].'),
                 ('GEAR_IN', 'Wyjście czujnika biegu MLX90316 (0,5–4,5 V stosunkowo do VSOUT1).'),
                 ('TPS_W', 'Wyjście TPS (stosunkowo do VSOUT1); w A używane, gdy motocykl ma TPS (ECU-IGN-020).'), ('PRESS_W', 'Wyjście czujnika ciśnienia [B/C, rezerwa O-060].'),
                 ('IBAT_W', 'Wyjście czujnika prądu akumulatora [opcja, ECU-AUX-003].'),
                 ('CLT_NTC', 'Do ADC PC1 (TT_a).'), ('IAT_NTC', 'Do ADC PE12 (FT_a).'), ('GEAR_POS', 'Do ADC PD8 (TT_a).'),
                 ('TPS_IN', 'Do ADC PA4 (TT_a).'), ('PRESS_IN', 'Do ADC PE8 (FT_a).'), ('IBAT_SENSE', 'Do ADC PB13 (TT_a).'),
                 ('VSOUT1', 'Zasilanie czujników z PMIC — źródło podciągnięć NTC.'), ('GND', 'Masa (masa czujników — osobny pin złącza, arkusz 8.1).')]:
        a.uzasadnij_siec(s, t)
    return a
