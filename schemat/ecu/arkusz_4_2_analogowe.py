"""Arkusz 4.2 — Wejścia analogowe z wiązki: NTC cieczy i powietrza, pozycja biegu, TPS [B/C], ciśnienie [B/C], prąd akumulatora [opcja].

Decyzje Pawła 5.12.2026: dzielnik samoograniczający 47 kΩ / 10 kΩ na każdym wejściu z wiązki (O-073); czujnik cieczy Bety
TDK B57301K0103A001; w A bez czujnika powietrza; podział dawnego 4.2 na 4.2 (wiązka) i 4.4 (pomiary wewnętrzne).
Obliczenia: scripts/wejscia_adc.py (napięcie na pinie przy zwarciu do 18 V), scripts/wejscia_ntc.py (R_PU, błąd ±3 °C).
Źródła: ST DS12288 Rev 6 tab. 12, 14, 15, 17 (typy pinów, VIN, IINJ); Panasonic ERA-V (ERA-3V 0603 0,125 W przy 85 °C, ERA-6V 0805
0,25 W, ±25 ppm/K, AEC-Q200, odporność ESD AEC-Q200-002 HBM klasa 1C / 2); TDK K301-A001 (B57301K0103A001: R25 9959 Ω,
R60 3000 Ω ±2 %, B25/100 3460 K ±1 %, Top,max 110 °C); Melexis MLX90316 rev 011 s. 10–11 (obciążenie wyjścia ≥ 1 kΩ, diagnostyka
przerwy VSS przy rezystorze do masy ≤ 10 kΩ, przerwy VDD przy rezystorze do masy ≥ 1 kΩ; pobór 8,5–11 mA w trybie wolnym).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '4.2', 'Wejścia analogowe z wiązki'
REW, DATA = 'A', '2026-12-05'
STATUS = 'SPRAWDZONY przez Pawła 5.12.2026 (połączenia; wartości — O-057)'
ERA3V = 'Panasonic ERA-3V (0,1 %, ±25 ppm/K, AEC-Q200, anti-ESD HBM 1C, 0,125 W przy 85 °C)'
ERA6V = 'Panasonic ERA-6V (0,1 %, ±25 ppm/K, AEC-Q200, anti-ESD HBM 2, 0,25 W przy 85 °C)'
SA, SN = 'scripts/wejscia_adc.py', 'scripts/wejscia_ntc.py'

# (sieć węzła, sieć pinu, etykieta złącza, cel, rodzaj, R_pu/pull-down, opis R, C pinu)
KANALY = [
    ('CLT_IN', 'CLT_NTC', '8 NTC cieczy', '2.2 PC1 (16)', 'pu', '4,7 kΩ [A] / 1,5 kΩ [B/C]', '1 µF'),
    ('IAT_IN', 'IAT_NTC', '8 NTC powietrza [B/C]', '2.2 PE12 (43)', 'pu', '2,7 kΩ', '1 µF'),
    ('GEAR_IN', 'GEAR_POS', '8 czujnik biegu', '2.2 PD8 (55)', 'pd', '10 kΩ', '100 nF'),
    ('TPS_W', 'TPS_IN', '8 TPS [B/C]', '2.2 PA4 (26)', 'pd', 'nieobs.', '100 nF'),
    ('PRESS_W', 'PRESS_IN', '8 ciśnienie', '2.2 PE8 (39)', 'pd', 'nieobs.', '100 nF'),
    ('IBAT_W', 'IBAT_SENSE', '8 prąd akum.', '2.2 PB13 (52)', 'pd', 'nieobs.', '100 nF'),
]
POZ = [(11, 31.0), (11, 19.0), (11, 7.0), (50, 31.0), (50, 19.0), (50, 7.0)]


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    for i, (wez, pin, etk, cel, rodzaj, opis_r, opis_cp) in enumerate(KANALY):
        nc, nr = 4201 + 2 * i, 4201 + 3 * i
        E(f'C{nc}', '4,7 nF 630 V C0G', 'do doboru (O-063)', '1206',
          'ESD na przewodzie (IEC 61000-4-2, 8 kV, 150 pF): 8 kV × 150 pF / 4,7 nF = 255 V — jak C4101 i C4301 (jeden typ dla wejść z wiązki)')
        if rodzaj == 'pu':
            if wez == 'CLT_IN':
                E(f'R{nr}', '4,7 kΩ 0,1 % [A] / 1,5 kΩ 0,1 % [B/C]', 'ERA-6VEB472V [A] / ERA-6VEB152V [B/C] — dostępność O-063', '0805',
                  f'{ERA6V}. Podciągnięcie NTC z VSOUT1 (produkt.md 5.1). A: TDK B57301K0103A001 — błąd ECU ±1,9 K w 0…120 °C; '
                  f'B/C: czujnik KTM (Z50) — ±2,7 K ({SN}). Zwarcie przewodu do 18 V: 1,5 kΩ → 113 mW < 0,25 W; prąd do VSOUT1 8,7 mA')
            else:
                E(f'R{nr}', '2,7 kΩ 0,1 %', 'ERA-6VEB272V — dostępność O-063', '0805',
                  f'{ERA6V}. Podciągnięcie NTC powietrza z VSOUT1; czujnik KTM (Z50) — błąd ECU ±1,6 K w −20…+80 °C ({SN}). '
                  'W A obsadzony bez czujnika: wejście czyta przerwę, firmware w konfiguracji A jej nie zgłasza')
        else:
            if wez == 'GEAR_IN':
                E(f'R{nr}', '10,0 kΩ 0,1 %', 'ERA-3VEB103V — dostępność O-063', '0603',
                  f'{ERA3V}. Rezystor do masy dla diagnostyki MLX90316: przerwa VSS → 4 % VDD przy RL ≤ 10 kΩ, przerwa VDD → 0–1 % VDD '
                  '(karta rev 011 s. 10–11); obciążenie wyjścia 10 k ∥ 57 k = 8,5 kΩ ≥ 1 kΩ. Zwarcie do 18 V: 32 mW')
            else:
                E(f'R{nr}', 'nieobsadzony', 'wartość wg karty czujnika przy etapie B/C', '0603',
                  'Pole na rezystor do masy wymagany przez diagnostykę przerwy przewodu czujnika; bez niego wejście bez czujnika '
                  'ściąga do masy dolny rezystor dzielnika (jak R4207 na wejściu biegu)')
        E(f'R{nr + 1}', '47,0 kΩ 0,1 %', 'ERA-3VEB473V — dostępność O-063', '0603',
          f'{ERA3V}. Dzielnik samoograniczający 47 k / 10 k (decyzja Pawła 5.12.2026, O-073): 18 V → ≤ 3,26 V na pinie '
          f'(TT: ≤ 3,30 V przy VDD 3,00 V; bez zasilania ≤ 4,0 V) — {SA}; przy 18 V 14,8 V i 4,7 mW na rezystorze')
        E(f'R{nr + 2}', '10,0 kΩ 0,1 %', 'ERA-3VEB103V — dostępność O-063', '0603',
          f'{ERA3V}. Dolny rezystor dzielnika; ta sama seria co dzielnik VSOUT1 (arkusz 4.4) — pomiar stosunkowy, błędy się znoszą')
        tau = '8,3 ms (fg ≈ 19 Hz)' if opis_cp == '1 µF' else '0,83 ms (fg ≈ 190 Hz)'
        E(f'C{nc + 1}', f'{opis_cp} 16 V X7R', 'do doboru (O-063)', '0603',
          f'Ładunek próbkowania ADC i filtr: τ = (47 k ∥ 10 k) × {opis_cp} = {tau} (produkt.md 5.1: NTC ~10 Hz, czujniki ~200 Hz)')

        x0, y = POZ[i]
        a.zewnetrzna((x0, y), wez, etk, 'left')
        a.kreska([(x0, y), (x0 + 8.5, y)], wez)
        a.kropka((x0 + 2.5, y), wez)
        a.dwojnik('C', f'C{nc}', (x0 + 2.5, y), (x0 + 2.5, y - 3), wez, 'GND', '4,7 nF', strona='right')
        a.masa((x0 + 2.5, y - 3))
        a.kropka((x0 + 6, y), wez)
        if rodzaj == 'pu':
            a.dwojnik('R', f'R{nr}', (x0 + 6, y + 4), (x0 + 6, y), 'VSOUT1', wez, opis_r, strona='right')
            a.zasilanie((x0 + 6, y + 4), 'VSOUT1')
        else:
            a.dwojnik('R', f'R{nr}', (x0 + 6, y), (x0 + 6, y - 4), wez, 'GND', opis_r, strona='left')
            a.masa((x0 + 6, y - 4))
        a.dwojnik('R', f'R{nr + 1}', (x0 + 8.5, y), (x0 + 12.5, y), wez, pin, '47,0 kΩ 0,1 %')
        a.kreska([(x0 + 12.5, y), (x0 + 20, y)], pin)
        a.kropka((x0 + 14.5, y), pin)
        a.dwojnik('R', f'R{nr + 2}', (x0 + 14.5, y), (x0 + 14.5, y - 4), pin, 'GND', '10,0 kΩ', strona='left')
        a.masa((x0 + 14.5, y - 4))
        a.kropka((x0 + 18, y), pin)
        a.dwojnik('C', f'C{nc + 1}', (x0 + 18, y), (x0 + 18, y - 3), pin, 'GND', opis_cp, strona='left')
        a.masa((x0 + 18, y - 3))
        a.zewnetrzna((x0 + 20, y), pin, cel, 'right')

    a.tekst((3, 38.0), 'Każde wejście z wiązki: dzielnik samoograniczający 47 k / 10 k — zwarcie przewodu do 18 V daje ≤ 3,26 V na pinie (O-073, scripts/wejscia_adc.py)',
            fontsize=6.5, color='#b45309')
    a.uwagi += [
        'Piny ADC STM32G474 nie mają diody do VDD (DS12288 tab. 15: dodatnie wstrzykiwanie niemożliwe) — rezystor szeregowy niczego nie ogranicza, '
        'napięcie pinu wyznacza dzielnik. Granice: TT_a (PC1, PD8, PA4, PB13) ≤ VDD + 0,3 = 3,30 V przy VDD 3,00 V (tab. 17); FT_a (PE12, PE8) ≤ 5,5 V; bez zasilania ≤ 4,0 V (tab. 14).',
        'Pomiar stosunkowy do VSOUT1 (ECU-SEN-011): VSOUT1 mierzony takim samym dzielnikiem 47 k / 10 k z serii ERA-3V (arkusz 4.4, PC2). '
        'Zwarcie przewodu NTC do akumulatora wpycha prąd przez R_PU w VSOUT1 (do 8,7 mA) — VSOUT1 znosi −2…18 V (karta PMIC), pomiary stosunkowe '
        'w czasie usterki niewiarygodne → wartości zastępcze (DTC-PWR-08a).',
        'R_PU wariantowo (produkt.md 3.3): ciecz A 4,7 kΩ (B57301K0103A001), B/C 1,5 kΩ; powietrze 2,7 kΩ we wszystkich wariantach (w A bez czujnika). '
        'Krzywa czujników KTM — założenie Z50; fałsz zmienia tylko wartość R_PU. Czujnik Bety ma Top,max 110 °C — ECU-SEN-004 sięga 120 °C.',
        'MLX90316: pobór 8,5–11 mA w trybie wolnym, 13,5–16 mA w szybkim — budżet VSOUT1 (Z28) przewiduje ≤ 12 mA, więc tylko tryb wolny. '
        'Zakres wyjścia czujnika programować z marginesem nad 4 % (przerwa VSS) — progi usterek w firmware per czujnik. Wykonalność mechaniczna — O-031.',
        'TPS, ciśnienie, prąd akumulatora: dzielniki obsadzone we wszystkich wariantach; rezystor do masy (R4210, R4213, R4216) dobierany do karty czujnika przy etapie B/C.',
        'PCB: C4201, C4203, C4205, C4207, C4209, C4211 przy złączu; rezystory 47 kΩ przy granicy strefy złącza; R i C dzielników tuż przy pinach procesora; ścieżki z wiązki z dala od strefy WN i VR (produkt.md 4.4).',
    ]
    for s, t in [('CLT_IN', 'Przewód czujnika temperatury cieczy (NTC do masy czujników).'),
                 ('IAT_IN', 'Przewód czujnika temperatury powietrza (NTC do masy czujników) [B/C].'),
                 ('GEAR_IN', 'Wyjście czujnika biegu MLX90316 (0,5–4,5 V stosunkowo do VSOUT1).'),
                 ('TPS_W', 'Wyjście TPS [B/C] (stosunkowo do VSOUT1).'), ('PRESS_W', 'Wyjście czujnika ciśnienia [B/C, rezerwa O-060].'),
                 ('IBAT_W', 'Wyjście czujnika prądu akumulatora [opcja, ECU-AUX-003].'),
                 ('CLT_NTC', 'Do ADC PC1 (TT_a).'), ('IAT_NTC', 'Do ADC PE12 (FT_a).'), ('GEAR_POS', 'Do ADC PD8 (TT_a).'),
                 ('TPS_IN', 'Do ADC PA4 (TT_a).'), ('PRESS_IN', 'Do ADC PE8 (FT_a).'), ('IBAT_SENSE', 'Do ADC PB13 (TT_a).'),
                 ('VSOUT1', 'Zasilanie czujników z PMIC — źródło podciągnięć NTC.'), ('GND', 'Masa (masa czujników — osobny pin złącza, arkusz 8.1).')]:
        a.uzasadnij_siec(s, t)
    return a
