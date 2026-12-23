"""Arkusz 1.1 — Zasilanie: wejście 12 V, ochrona przed przepięciami i odwrotną polaryzacją.

Dobór wartości: scripts/ochrona_wejscia.py (impulsy ISO 7637-2, SYS-ENV-009 ≤ 50 V przez
≤ 2 półokresy — rew. F 2.12.2026, 18 V ciągle, −14 V, rozruch od 7 V). Decyzja Pawła 28.11.2026: PTC + dioda Schottky'ego.
Źródła: Diodes SMCJ22CAQ-13-F (TVS, AEC-Q101; DigiKey 9738877), Littelfuse SMCJ-HR, Nexperia PMEG100T20ELP-Q
(19.07.2024), Bourns MF-SM, Panasonic ERJ-P (09.06.2015), Murata GCJ32EC71H106KA01L (od 23.12.2026; koszt),
Infineon BTS7008-2EPA Rev. 1.20 (2020-12-14), TI TPS65381A-Q1 SLVSDJ1A.
Rew. H 22.12.2026 (decyzja Pawła): bufor VBAT_PROT 4 × 10 µF zamiast 6 — impuls 2a ≤ 24,6 V, SYS-ENV-009 33,2 V, 
zasobnik VBATP 40 µF nominalnie (10–100 µF); wariant z kondensatorem hybrydowym odrzucony (upływ — bilans uśpienia), scripts/bufor_vbat.py.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '1.1', 'Zasilanie — wejście 12 V i ochrona'
SAM = 'Murata GCJ32EC71H106KA01L (X7S, miękkie wyprowadzenia, AEC-Q200; karta: IR ≥ 500 Ω·F → ≥ 50 MΩ)'
SKRYPT = 'scripts/ochrona_wejscia.py'


REW, DATA = 'L', '2026-12-23'
STATUS = 'DO PRZEGLĄDU — rew. L: tylko nazwy pinów D1102 (A/K zamiast 1/2)'


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    a.element('D1101', 'TVS dwukier. 22 V 1500 W', 'SMCJ22CA (AEC-Q101: Diodes SMCJ22CAQ-13-F) — dostępność w O-063', 'SMC',
              f'Diodes SMCJ22CAQ: VRWM 22 V, VBR 24,4–27,0 V, VC 35,5 V / 42,2 A, AEC-Q101; nie przewodzi przy 18 V (VBR ≥ 22,8 V przy −40 °C, αT 0,1 %/K); '
              f'{SKRYPT}: SYS-ENV-009 (50 V, Ri 0,5 Ω) — wejście ≤ 33,8 V (PROFET VBAT(LD) 35 V), 34 A, 33 % energii; impuls 2a 31 A / 14 mJ, impuls 1 179 mJ; '
              f'niżej niż TVS 33 V z aplikacji BTS7008-2EPA — decyzja Pawła 2.12.2026 (SMCJ33CA trzymałby 41–49 V)')
    a.element('C1101', '1 µF 50 V X7R', 'do doboru (O-063)', '1206',
              f'BTS7008-2EPA Rev. 1.20 tab. 24: kondensator przy złączu (CVS2); {SKRYPT}: z kondensatorami PROFET tłumi impulsy 3a/3b')
    a.element('D1102', 'Schottky 100 V 2 A', 'PMEG100T20ELP-Q — numer w O-063', 'CFP5',
              f'Nexperia PMEG100T20ELP-Q tab. 5, 7: VR 100 V, VF ≤ 0,80 V / 2 A (−40…25 °C), IFSM 70 A; {SKRYPT}: wstecznie 40 V (impuls 1), szczyt 13 A (impuls 2a)')
    a.element('F1101', 'PTC 0,5 A 60 V', 'Bourns MF-SM050-2 — decyzja Pawła 23.12.2026 (MF-SM050/60-2 wycofywany)', 'SMD, maks. 7,98×5,44',
              'Bourns MF-SM (karta serii, AEC-Q200): 60 V, Imax 40 A, Ihold 0,5 A, Rmin 0,35 Ω, R1max 1,4 Ω, −40…+85 °C; PTC zamiast bezpiecznika — decyzja Pawła 28.11.2026')
    a.element('R1101', '1,0 Ω 5 % 0,66 W', 'ERJ-P08 (antyprzepięciowy) — numer w O-063', '1206',
              f'{SKRYPT}: z C1102–C1105 tłumi impuls 2a (VBATP ≤ 25 V); energia impulsu ok. 2,4 mJ — kryterium doboru; Panasonic ERJ-P08: 0,66 W, AEC-Q200, 1 Ω tylko ±5 %')
    for i in range(2, 6):
        a.element(f'C110{i}', '10 µF 50 V X7S', 'GCJ32EC71H106KA01L (miękkie wyprowadzenia)' if i == 2 else 'jw.', '1210',
                  f'{SAM}: upływ ≤ 0,26 µA przy 13 V; {SKRYPT}: 4 szt. (od 22.12.2026, decyzja Pawła; wcześniej 6), ok. 60 % pojemności przy 14 V' if i == 2 else 'jw.')

    Y = 20.0
    # złącze → węzeł VBAT_IN
    a.zewnetrzna((22, Y), 'VBAT_IN', '8 złącze: B+', 'left')
    a.kreska([(22, Y), (39, Y)], 'VBAT_IN')
    # TVS i kondensator przy złączu
    for x, ref, rodzaj, opis, st in [(26, 'D1101', 'TVS', 'SMCJ22CA', 'left'), (31, 'C1101', 'C', '1 µF', 'right')]:
        a.kropka((x, Y), 'VBAT_IN')
        a.dwojnik(rodzaj, ref, (x, Y - 4), (x, Y), 'GND', 'VBAT_IN', opis, strona=st)
        a.masa((x, Y - 4))
    # gałąź mocy
    a.kropka((35, Y), 'VBAT_IN')
    a.kreska([(35, Y), (35, Y + 6)], 'VBAT_IN')
    a.zewnetrzna((35, Y + 6), 'VBAT_IN', '5.1 PROFET-y (gałąź mocy, przed diodą)', 'left')
    # gałąź logiki: dioda → PTC → R
    a.dwojnik('D', 'D1102', (39, Y), (43, Y), 'VBAT_IN', 'VBAT_D', 'PMEG100T20ELP-Q', piny=('A', 'K'))
    a.dwojnik('F', 'F1101', (43, Y), (47, Y), 'VBAT_D', 'VBAT_F', 'PTC 0,5 A')
    a.dwojnik('R', 'R1101', (47, Y), (51, Y), 'VBAT_F', 'VBAT_PROT', '1,0 Ω')
    a.kreska([(51, Y), (74, Y)], 'VBAT_PROT')
    # kondensatory 4 × 10 µF
    for i, x in enumerate([54, 57, 60, 63], start=2):
        a.kropka((x, Y), 'VBAT_PROT')
        a.dwojnik('C', f'C110{i}', (x, Y), (x, Y - 4), 'VBAT_PROT', 'GND', '', strona='left')
        a.masa((x, Y - 4))
    a.tekst((54, Y - 6.5), 'C1102…C1105: 4 × 10 µF 50 V X7S 1210', fontsize=7)
    # wyjście VBAT_PROT
    a.kreska([(74, Y), (74, Y + 6)], 'VBAT_PROT')
    a.zewnetrzna((74, Y + 6), 'VBAT_PROT', '1.2 PMIC · 6.1 TJA1043', 'left')

    a.uwagi += [
        'D1101 i C1101 do pinów masy mocy przy złączu, w punkcie połączenia mas (produkt.md 4.4.1). Ścieżka VBAT_IN–D1101–masa możliwie krótka.',
        'Gałąź mocy (PROFET-y) zasilana z VBAT_IN przed diodą; gałąź logiki za D1102, F1101 i R1101 (VBAT_PROT).',
        'C1102…C1105: kondensatory z miękkimi wyprowadzeniami; pęknięcie zwiera VBAT_PROT — F1101 ogranicza skutki.',
        'F1101 pracuje do +85 °C: obudowa z tworzywa z płytą Al pod ECU (decyzja Pawła 8.12.2026) — temperatura wnętrza do potwierdzenia w próbie cieplnej (Z54).',
        f'Wyniki ({SKRYPT}): impuls 2a → VBATP ≤ 23 V (próg resetu PMIC 34,7 V); impuls 1 → wstecznie na D1102 40 V; '
        'SYS-ENV-009 (50 V przez 2 półokresy, Ri 0,5 Ω) → wejście ≤ 33,8 V, VBATP ≤ 33,0 V (PMIC może się zresetować — praca niewymagana); '
        'rozruch od 7 V przy +25 °C → VBATP 5,92 V ≥ 5,8 V.',
        'Ryzyko przyjęte (Paweł 28.11.2026): przy niskiej temperaturze rozruch kopniakiem przy 7 V niegwarantowany (−40 °C: 5,60 V).',
        'Rew. F (2.12.2026): TVS SMCJ33CA → SMCJ22CA po pomiarze uzwojenia ładującego (45–49 V przy 9600 obr/min). Rezystancja źródła 0,5 Ω — założenie Z39, do potwierdzenia pomiarem mocy statora (O-071).',
    ]
    U = a.uzasadnij_siec
    U('VBAT_IN', 'Wejście akumulatora za złączem: TVS ogranicza impulsy, gałąź mocy bez spadku na diodzie (produkt.md 4.4).')
    U('VBAT_D', 'Za diodą Schottky\'ego: ochrona odwrotnej polaryzacji gałęzi logiki, 0 µA w uśpieniu (decyzja 18.10.2026).')
    U('VBAT_F', 'Za PTC: ograniczenie prądu przy zwarciu w gałęzi logiki (decyzja Pawła 28.11.2026).')
    U('VBAT_PROT', 'Szyna logiki zasilana stale: R1101 z C1102–C1105 tłumi impulsy (scripts/ochrona_wejscia.py).')
    U('GND', 'Masa — TVS i C1101 do masy mocy przy złączu.')
    return a
