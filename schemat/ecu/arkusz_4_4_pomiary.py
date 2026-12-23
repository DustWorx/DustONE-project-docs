"""Arkusz 4.4 — Pomiary wewnętrzne: akumulator (klucz BSS84AK), VDD5, VSOUT1, NTC na płytce, rezystor kodu wariantu.

Decyzje Pawła 5.12.2026: podział dawnego 4.2 na 4.2 (wiązka) i 4.4 (pomiary wewnętrzne); klucz pomiaru akumulatora
BSS84AK sterowany przez BVSS138L z szyny 3,3 V. Obliczenia: scripts/pomiary_wewn.py.
Źródła: ST DS12288 Rev 6 tab. 12, 14, 15, 17; Nexperia BSS84AK (VDS −50 V, VGS ±20 V, VGSth −1,1…−2,1 V, IDSS ≤ 1 µA przy
−50 V / 25 °C, ≤ 2 µA przy 150 °C, RDSon ≤ 8,5 Ω przy −5 V; AEC-Q101); onsemi BVSS138LT1G (arkusz 4.3); TDK NTCGS163JF103FT8
(10 kΩ ±1 %, B25/100 3453 K ±1 %, −55…+150 °C, 125 mW, AEC-Q200); Panasonic ERA-3A (0,1 %, ±25 ppm/K, 0,1 W przy 85 °C, 75 V,
AEC-Q200), ERA-3V (arkusz 4.2).
Rew. B 21.12.2026 (decyzja Pawła, O-076): dolne rezystory dzielników akumulatora i VDD5 = 2 × 20,0 kΩ równolegle (R4405 ∥ R4414,
R4407 ∥ R4415) — rozwarcie jednego: PE15 ≤ 2,4 V przy 16 V, PD14 ≤ 3,64 V przy 5,45 V (TT_a ≤ 4,0 V) zamiast napięcia źródła
(scripts/wejscia_adc.py p. 5). Numery ERA-V dzielnika VSOUT1 poprawione na kod czterocyfrowy (ERA-3VEB4702V); R4409 od 23.12.2026 ERA-3AEB103V (za 47 kΩ — jak dolne rezystory arkusza 4.2).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '4.4', 'Pomiary wewnętrzne'
REW, DATA = 'D', '2026-12-23'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
SP = 'scripts/pomiary_wewn.py'
ERA3A = 'Panasonic ERA-3A (0,1 %, ±25 ppm/K, AEC-Q200)'


def fet(a, ref, rodzaj, kotwica, xy, theta, siec, opis):
    """FET schemdraw: rodzaj 'P' / 'N'; siec = {'source':…, 'drain':…, 'gate':…}. Zwraca anchory."""
    import schemdraw.elements as elm
    e = (elm.PFet if rodzaj == 'P' else elm.NFet)(bulk=True).scale(1.8).anchor(kotwica).at(xy).theta(theta)
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for k, lit in (('drain', 'D'), ('source', 'S'), ('gate', 'G')):
        a.pin(ref, lit, siec[k], A[k])
        px, py = A[k]
        a.ax.text(px + 0.15, py + 0.25, lit, fontsize=7, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    return A, opis


def dzielnik(a, x, y, siec_zr, zr_opis, r_g, opis_g, r_d, opis_d, c, opis_c, siec_pin, cel, ntc=False, r_d2=None):
    """Szyna (symbol u góry) — R_g w dół — węzeł — R_d (albo NTC) do masy [∥ R_d2] — C do masy — etykieta do pinu."""
    a.zasilanie((x, y + 3.5), siec_zr)
    a.dwojnik('R', r_g, (x, y + 3.5), (x, y), siec_zr, siec_pin, opis_g, strona='right')
    a.kreska([(x, y), (x + 10, y)], siec_pin)
    a.kropka((x + 3, y), siec_pin)
    a.dwojnik('R', r_d, (x + 3, y), (x + 3, y - 4), siec_pin, 'GND', opis_d, strona='right' if r_d2 else 'left')
    a.masa((x + 3, y - 4))
    xc = x + 6.5
    if r_d2:
        a.kropka((x + 5, y), siec_pin)
        a.dwojnik('R', r_d2, (x + 5, y), (x + 5, y - 4), siec_pin, 'GND', opis_d, strona='left')
        a.masa((x + 5, y - 4))
        xc = x + 8.5
    a.kropka((xc, y), siec_pin)
    a.dwojnik('C', c, (xc, y), (xc, y - 3), siec_pin, 'GND', opis_c, strona='left')
    a.masa((xc, y - 3))
    a.zewnetrzna((x + 10, y), siec_pin, cel, 'right')
    if zr_opis:
        a.tekst((x - 1, y + 5.3), zr_opis, fontsize=7, color='#374151', ha='right')


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element

    # ---------------- 1. Akumulator przez klucz
    E('Q4401', 'BSS84AK', 'Nexperia BSS84AK,215 — dostępność O-063', 'SOT23',
      'P-MOSFET −50 V, VGS ±20 V, AEC-Q101 (decyzja Pawła 5.12.2026). Klucz dzielnika akumulatora: w uśpieniu (VDD3_3 = 0) VGS = 0 — dzielnik '
      'bez prądu, pin 0 V (produkt.md 6.1); upływ ≤ 1 µA (25 °C), ≤ 2 µA (150 °C). Przy −14 V dioda podłożowa: pin ≈ −0,5 V, wstrzykiwanie 0,06 mA (≤ 5 mA)')
    E('Q4402', 'BVSS138L', 'onsemi BVSS138LT1G — jak arkusz 4.3', 'SOT23',
      'N-MOSFET 50 V, VGSth 0,85–1,5 V, AEC-Q101: włącza Q4401, gdy jest VDD3_3; zatkany: dren do VBAT (≤ 36 V < 50 V)')
    E('R4401', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'Bramka–źródło Q4401: zatyka klucz bez sterowania; z R4402 VGS = −VBAT/2 (36 V → −18 V ≤ 20 V)')
    E('R4402', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'Bramka Q4401 — dren Q4402: dzielnik VGS = −VBAT/2; 7 V → −3,5 V > |VGSth maks.| 2,1 V')
    E('R4403', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Bramka Q4402 z VDD3_3 — jak arkusz 4.3')
    E('R4404', '115 kΩ 0,1 %', 'Panasonic ERA-3AEB1153V — dostępność O-063', '0603',
      f'{ERA3A}. Dzielnik akumulatora 115 k / 10 k = 0,08: 40 V → 3,2 V (produkt.md 5.1); ECU-SEN-006 ±0,2 V przy 16 V — budżet 1,1 % = ±0,18 V ({SP}); 36 V: 9,5 mW')
    for ref in ('R4405', 'R4414'):
        E(ref, '20,0 kΩ 0,1 %', 'Panasonic ERA-3AEB203V — dostępność O-063', '0603',
          f'{ERA3A}. Dolny rezystor dzielnika akumulatora, jeden z dwóch równoległych (2 × 20 k = 10 k, decyzja Pawła 21.12.2026, O-076): '
          f'rozwarcie jednego → 115 k / 20 k: PE15 ≤ 2,4 V przy 16 V, ≤ 5,4 V przy 36 V (FT_a ≤ 5,5 V), odczyt × 1,85 — 12,6 V widziane jako 23 V')
    E('C4401', '1 µF 16 V X7R', 'do doboru (O-063)', '0603', 'Ładunek próbkowania i filtr: τ = (115 k ∥ 10 k) × 1 µF = 9,2 ms (produkt.md 5.1: fg ≈ 10 Hz)')
    y1 = 26.0
    a.zewnetrzna((10, y1), 'VBAT_IN', '1.1 (przed D1102)', 'left')
    a.kreska([(10, y1), (14, y1)], 'VBAT_IN')
    A1, _ = fet(a, 'Q4401', 'P', 'source', (14, y1), 90, {'source': 'VBAT_IN', 'drain': 'VBAT_SW', 'gate': 'VBAT_SW_G'}, '')
    a.ax.text(A1['source'][0], y1 - 1.0, 'Q4401 P-MOSFET\nBSS84AK', fontsize=7.5, va='top')
    g = A1['gate']
    a.kreska([g, (g[0], 30.5)], 'VBAT_SW_G')
    a.kropka((g[0], 30.5), 'VBAT_SW_G')
    a.kropka((11.5, y1), 'VBAT_IN')
    a.kreska([(11.5, y1), (11.5, 30.5)], 'VBAT_IN')
    a.dwojnik('R', 'R4401', (11.5, 30.5), (g[0], 30.5), 'VBAT_IN', 'VBAT_SW_G', '100 kΩ', strona='left')
    a.dwojnik('R', 'R4402', (g[0], 30.5), (g[0], 33.5), 'VBAT_SW_G', 'VBAT_SW_Q', '100 kΩ', strona='left')
    A2, _ = fet(a, 'Q4402', 'N', 'drain', (g[0], 33.5), 180, {'source': 'GND', 'drain': 'VBAT_SW_Q', 'gate': 'VBAT_SW_EN'}, '')
    a.masa(A2['source'], gora=True)
    a.ax.text(A2['drain'][0] + 1.0, 35.2, 'Q4402 N-MOSFET\nBVSS138L', fontsize=7.5, va='center')
    g2 = A2['gate']
    a.dwojnik('R', 'R4403', (g2[0] - 5, g2[1]), g2, 'VDD3_3', 'VBAT_SW_EN', '10 kΩ', strona='left')
    a.zasilanie((g2[0] - 5, g2[1]), 'VDD3_3')
    d = A1['drain']
    a.kreska([d, (21, y1)], 'VBAT_SW')
    a.dwojnik('R', 'R4404', (21, y1), (25, y1), 'VBAT_SW', 'VBAT_SENSE', '115 kΩ 0,1 %')
    a.kreska([(25, y1), (34, y1)], 'VBAT_SENSE')
    a.kropka((27.5, y1), 'VBAT_SENSE')
    a.dwojnik('R', 'R4405', (27.0, y1), (27.0, y1 - 4), 'VBAT_SENSE', 'GND', '20,0 kΩ', strona='right')
    a.masa((27.0, y1 - 4))
    a.kropka((29.0, y1), 'VBAT_SENSE')
    a.dwojnik('R', 'R4414', (29.0, y1), (29.0, y1 - 4), 'VBAT_SENSE', 'GND', '20,0 kΩ', strona='left')
    a.masa((29.0, y1 - 4))
    a.kropka((32.2, y1), 'VBAT_SENSE')
    a.dwojnik('C', 'C4401', (32.2, y1), (32.2, y1 - 3), 'VBAT_SENSE', 'GND', '1 µF', strona='left')
    a.masa((32.2, y1 - 3))
    a.zewnetrzna((34, y1), 'VBAT_SENSE', '2.2 PE15 (46)', 'right')

    # ---------------- 2. VDD5 i VSOUT1
    E('R4406', '10,0 kΩ 0,1 %', 'Panasonic ERA-3AEB103V — dostępność O-063', '0603', f'{ERA3A}. VDD5/2: 5,45 V → 2,73 V; awaria 6,0 V → 3,00 V ≤ 3,30 V (PD14 TT_a)')
    for ref in ('R4407', 'R4415'):
        E(ref, '20,0 kΩ 0,1 %', 'Panasonic ERA-3AEB203V — dostępność O-063', '0603',
          f'{ERA3A}. Dolny rezystor VDD5/2, jeden z dwóch równoległych (decyzja Pawła 21.12.2026, O-076); progi DTC-PWR-08b 4,55 V (firmware.md). '
          'Rozwarcie jednego → 10 k / 20 k: PD14 ≤ 3,64 V przy 5,45 V (TT_a ≤ 4,0 V; ponad warunki pracy 3,30 V tylko przy VDD na progu UV), '
          'odczyt × 1,33 — VDD5 widziane jako ≥ 6,6 V')
    E('C4402', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'τ = 5 k × 100 nF = 0,5 ms (produkt.md 5.1: fg ≈ 100 Hz)')
    E('R4408', '47,0 kΩ 0,1 %', 'Panasonic ERA-3VEB4702V — jak arkusz 4.2', '0603',
      'Ta sama seria i wartości co dzielniki wejść z wiązki (arkusz 4.2) — mianownik pomiarów stosunkowych, błędy dzielników się znoszą; '
      'VSOUT1 zwarte w wiązce do 18 V → 3,16 V (PC2 FT_a)')
    E('R4409', '10,0 kΩ 0,1 %', 'Panasonic ERA-3AEB103V — jak arkusz 4.2', '0603', 'Dolny rezystor dzielnika VSOUT1')
    E('C4403', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'τ = 8,25 k × 100 nF = 0,83 ms — jak wejścia czujników na arkuszu 4.2')
    dzielnik(a, 14, 15.5, 'VDD5', '', 'R4406', '10,0 kΩ 0,1 %', 'R4407', '20,0 kΩ', 'C4402', '100 nF', 'VDD5_SENSE', '2.2 PD14 (61)', r_d2='R4415')
    dzielnik(a, 14, 5.5, 'VSOUT1', '', 'R4408', '47,0 kΩ 0,1 %', 'R4409', '10,0 kΩ', 'C4403', '100 nF', 'VSOUT1_SENSE', '2.2 PC2 (17)')

    # ---------------- 3. NTC na płytce i kod wariantu
    for ref_r, ref_t, ref_c, siec, cel, gdzie in (('R4410', 'RT4401', 'C4404', 'NTC_CDI', '2.2 PE9 (40)', 'przy bloku CDI (arkusz 3.1): Q3102, Q3103, C3101'),
                                                  ('R4411', 'RT4402', 'C4405', 'NTC_PWR', '2.2 PE11 (42)', 'w sekcji mocy: PROFET-y, stopień TCI [B/C]')):
        E(ref_r, '4,7 kΩ 0,1 %', 'Panasonic ERA-3AEB472V — dostępność O-063', '0603',
          f'{ERA3A}. Podciągnięcie NTC z VDDA — pomiar stosunkowy do VREF+ (produkt.md 5.1); błąd ECU ±0,5 K przy 120 °C, czujnik ±1,7 K ({SP})')
        E(ref_t, 'NTC 10 kΩ ±1 %', 'TDK NTCGS163JF103FT8 — dostępność O-063', '0603',
          f'B25/100 3453 K ±1 %, −55…+150 °C, AEC-Q200. ECU-SAF-020 (progi 95 / 105 / 120 °C). Położenie: {gdzie}. Samonagrzewanie ≤ 0,5 mW')
        E(ref_c, '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Ładunek próbkowania; τ = (4,7 k ∥ R_NTC) × 100 nF ≤ 0,32 ms')
    dzielnik(a, 52, 26.0, 'VDDA', '', 'R4410', '4,7 kΩ 0,1 %', 'RT4401', 'NTC 10 kΩ', 'C4404', '100 nF', 'NTC_CDI', '2.2 PE9 (40)')
    dzielnik(a, 52, 15.5, 'VDDA', '', 'R4411', '4,7 kΩ 0,1 %', 'RT4402', 'NTC 10 kΩ', 'C4405', '100 nF', 'NTC_PWR', '2.2 PE11 (42)')
    E('R4412', '10,0 kΩ 1 %', 'do doboru (O-063)', '0603', 'Górny rezystor kodu wariantu (ECU-SAF-033), wspólny dla A/B/C')
    E('R4413', '3,32 kΩ [A] / 10,0 kΩ [B] / 30,1 kΩ [C], 1 %', 'do doboru (O-063); obsadzany razem ze stopniem zapłonu', '0603',
      f'Kod wariantu: 0,249 / 0,500 / 0,751 VDDA; najgorszy przypadek (1 % + 100 ppm/K × 100 K, TUE ±4) 987–1056 / 2003–2093 / 3040–3109 kodów; '
      f'okna firmware 850–1250 / 1850–2250 / 2900–3300; 0 i 4095 (brak rezystora) poza oknami → blokada startu ({SP})')
    E('C4406', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Ładunek próbkowania; τ ≤ 0,75 ms')
    dzielnik(a, 52, 5.5, 'VDDA', '', 'R4412', '10,0 kΩ 1 %', 'R4413', '3,32 k [A] / 10,0 k [B] / 30,1 k [C]', 'C4406', '100 nF', 'VARIANT_CODE', '2.2 PB2 (34)')

    a.tekst((24, 38.5), 'Akumulator — klucz od strony plusa: w uśpieniu dzielnik bez prądu i pin bez napięcia', fontsize=6.5, color='#b45309', ha='left')
    a.uwagi += [
        'Pomiar akumulatora z VBAT_IN (przed diodą D1102 i PTC — bez spadku na diodzie). Klucz Q4401 przewodzi tylko przy obecnym VDD3_3; '
        'w uśpieniu dzielnik nie pobiera prądu (produkt.md 6.1) — pozostaje upływ Q4401 ≤ 1 µA w bilansie uśpienia.',
        'VDD5 i VSOUT1: pomiar 1 z dwóch niezależnych (drugi — multiplekser PMIC, produkt.md 5.1). Dzielnik VSOUT1 z tej samej serii ERA-3V co dzielniki '
        'wejść z wiązki (arkusz 4.2) — pomiary stosunkowe znoszą błędy dzielników.',
        'Pojedyncza usterka (O-076): dolne rezystory akumulatora i VDD5 po 2 × 20,0 kΩ (R4405 ∥ R4414, R4407 ∥ R4415) — rozwarcie jednego nie wyprowadza pinu '
        'poza wartości graniczne (PE15 ≤ 2,4 V, PD14 ≤ 3,64 V); odczyt rośnie × 1,85 / × 1,33. Dzielnik VSOUT1 (FT_a, ≤ 5 V) — jeden rezystor.',
        'NTC na płytce: podciągnięcie z VDDA — pomiar stosunkowy do VREF+, odporny na błąd odniesienia. RT4401 przy bloku CDI (arkusz 3.1), '
        'RT4402 w sekcji mocy; ECU-SAF-020 T3 wymaga zgodności NTC na płytce i czujnika temperatury procesora.',
        'Kod wariantu: R4413 obsadzany razem ze stopniem zapłonu wariantu (produkt.md 3.3). Wartość poza oknami albo niezgodna z konfiguracją → blokada startu, DTC-SYS-18.',
        'PCB: RT4401 i RT4402 przy elementach, których temperaturę mierzą, z polem miedzi do nich; dzielniki tuż przy pinach procesora; Q4401 i R4404 przy wejściu zasilania.',
    ]
    for s, t in [('VBAT_IN', 'B+ za TVS, przed diodą D1102 (arkusz 1.1).'), ('VBAT_SW', 'B+ za kluczem Q4401 — tylko przy VDD3_3.'),
                 ('VBAT_SW_G', 'Bramka Q4401.'), ('VBAT_SW_Q', 'Dren Q4402.'), ('VBAT_SW_EN', 'Bramka Q4402 z VDD3_3.'),
                 ('VBAT_SENSE', 'Do ADC PE15 (FT_a).'), ('VDD5_SENSE', 'Do ADC PD14 (TT_a).'), ('VSOUT1_SENSE', 'Do ADC PC2 (FT_a).'),
                 ('NTC_CDI', 'Do ADC PE9 (FT_a).'), ('NTC_PWR', 'Do ADC PE11 (FT_a).'), ('VARIANT_CODE', 'Do ADC PB2 (TT_a).'),
                 ('VDD5', 'Szyna 5 V PMIC.'), ('VSOUT1', 'Zasilanie czujników z PMIC.'), ('VDDA', 'Zasilanie analogowe procesora = VREF+ (arkusz 2.1).'),
                 ('VDD3_3', 'Szyna 3,3 V.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(s, t)
    return a
