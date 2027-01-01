#!/usr/bin/env python3
"""Przegląd całego schematu ECU (24 arkusze) i HMI (H1–H8) — reguły międzyarkuszowe, których nie sprawdza kontrola pojedynczego arkusza.

Uzupełnia schemat/kontrola_schematu.py (reguły 0–10 w obrębie arkusza). Sprawdza na połączonej netliście każdego zestawu osobno:
1. Etykiety międzyarkuszowe: arkusz docelowy z etykiety zawiera tę sieć; sieć obecna na kilku arkuszach ma etykietę
   na każdym z nich (poza szynami zasilania i masami).
2. Każda sieć ma ≥ 2 połączenia w całym schemacie (poza NC).
3. Odsprzęganie: każdy pin zasilania układu scalonego (nazwa pinu VDD…, VCC…, VBAT…, VIO, VS…, VBB, V3P3…, V1P8…, VBUS…,
   VDDA, VREF+) ma kondensator na tej samej sieci do masy; kondensator do innej szyny się nie liczy (po pęknięciu łączyłby szyny);
   kondensator na innym arkuszu niż układ — uwaga (położenie przy pinie: wytyczne PCB).
4. Napięcie znamionowe kondensatorów ≥ największa różnica napięć między sieciami, do których jest podłączony
   (tabela NAPIECIA poniżej — sieci spoza tabeli pomijane, wynik wypisuje ich liczbę). Uwaga przy zapasie < 25 %.
5. Napięcie robocze rezystorów (z numeru w BOM: rodzina i obudowa) ≥ różnica napięć znanych sieci.
6. Piny procesora z podciągnięciem albo dzielnikiem do szyny > 3,6 V — lista do potwierdzenia tolerancji 5 V (FT)
   w karcie STM32G474 (DS12288, tabela wyprowadzeń).
8. Pojedyncza usterka dzielnika do ADC: rozwarty dolny rezystor — pin procesora dostaje napięcie źródła przez górny
   rezystor; wypis napięcia i prądu wobec typu pinu (FT_a ≤ 5,5 V, TT_a ≤ 3,6 V; DS12288 tab. 15: dodatnie wstrzykiwanie
   na FT i TT niedopuszczalne). Dwa dolne rezystory równolegle (CAP_V_SENSE, EXC_V_SENSE) — usterka nieszkodliwa.
7. Elementy obsadzone tylko w części wariantów (schemat/dane/bom.py), do których prowadzi sieć wspólna — wypis do
   przeglądu: w wariancie bez elementu sieć nie może zostać pływająca na wejściu.

Napięcia sieci (V, wartość bezwzględna najgorszego przypadku) — źródła w komentarzach tabeli.
Wyniki i decyzje: schemat/PRZEGLAD.md.
Uruchomienie: python3 scripts/przeglad_schematu.py [ecu|hmi]   (bez argumentu oba; kod wyjścia 1 przy błędzie z p. 1–5)
"""
import os, sys, re, collections
TU = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(TU, '..', 'schemat')
sys.path[:0] = [S, os.path.join(S, 'ecu'), os.path.join(S, 'lib'), os.path.join(S, 'dane')]
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import generuj
import bom as D
import bom_hmi as DH

MASY = {'GND', 'GND_IGN', 'GND_USB', 'GND_FW'}
SZYNY = MASY | {'VDD3_3', 'VDD5', 'VSOUT1', 'VBAT_PROT', 'VDD6', 'VDDA', 'NC'}

# Najgorszy przypadek |U| względem masy (V). Źródła: arkusz 1.1 (TVS SMCJ22CA: VC 35,5 V przy Ipp; odwrotny akumulator −14 V),
# PMIC TPS65381A-Q1 (VDD6 ≤ 7 V, VDD5 ≤ 5,5 V, VDD3 ≤ 3,6 V), VSOUT1 — zwarcie do 18 V w wiązce (produkt.md 4.5),
# CAN — zwarcie do akumulatora, wejście VR — do 200 V (arkusz 4.1), wtryskiwacze — zacisk TLE9104 ≤ 60 V (arkusz 5.5),
# blok CDI — napięcie projektowe 600 V (ECU-IGN-027).
NAPIECIA = {
    'VBAT_IN': 36, 'VBAT_F': 36, 'VBAT_PROT': 36, 'VBAT_SW': 36, 'VBAT_D': 36, 'CAN_VBAT': 36,
    'VDD6': 7, 'VDD5': 5.5, 'VDD5_IGN': 5.5, 'VDD3_3': 3.6, 'VDDA': 3.6, 'VBAT_MCU': 3.6, 'BKP_CELL': 3.6,
    'VSOUT1': 18, 'USB_VBUS': 5.5, 'USB_V3P3V1': 3.6, 'USB_V1P8V1': 2.0, 'USB_V1P8V2': 2.0,
    'CANH': 36, 'CANL': 36, 'VR_A': 200, 'VR_B': 200,
    'OUT1': 36, 'OUT2': 36, 'OUT3': 36, 'OUT4': 36, 'OUT5': 36, 'OUT6': 36, 'OUT7': 36, 'OUT8': 36,
    'INJ1_OUT': 60, 'INJ2_OUT': 60, 'LAMP_OUT': 36,
    'CAP_HV': 600, 'EXC_IN': 600, 'EXC_HOT': 600, 'DAMP_1': 600, 'DAMP_2': 600, 'COIL_OUT': 600, 'SNUB': 600,
}
for m in MASY:
    NAPIECIA[m] = 0

# Pary sieci o znanej największej różnicy napięć (zamiast sumy wartości bezwzględnych).
PARY = {frozenset(('CAP_HV', 'COIL_OUT')): 600, frozenset(('CAP_HV', 'SNUB')): 600,
        # tłumik uzwojenia: przewód skacze najdalej z +442 V (zapas firmware, blok_cdi.py p. 6) na −517 V (drgania_uzwojenia.py), C3111 trzyma napięcie — połowa skoku na rezystor
        frozenset(('EXC_IN', 'DAMP_1')): 480, frozenset(('DAMP_1', 'DAMP_2')): 480}
# Pary, na których napięcie występuje tylko w krótkim impulsie — porównanie z krzywą napięcia impulsu w karcie.
IMPULS = {frozenset(('CAP_HV', 'SNUB')): 'rozładowanie C3103 przy załączeniu tyrystora, τ = 47 Ω × 4,7 nF = 0,22 µs; '
          'Vishay CRCW-HP: napięcie impulsu do kilku kV (1,2/50 µs) — w normie, sprawdzić krzywą „Maximum pulse voltage” dla 2010'}

# Napięcie robocze rezystora wg rodziny (karty producentów) — prefiks numeru BOM → V
R_NAPIECIE = [('AC0603', 75), ('AC0805', 150), ('AC1206', 200), ('ERA-3', 75), ('ERA-6', 150), ('TNPW1206', 200),
              ('ERJ-P08', 500), ('ERJ-PA3', 150), ('ERJ-6BS', 150), ('HV73V2B', 800), ('CRCW2010', 400), ('WSR3', 30)]

# Typy pinów ADC (DS12288 Rev 6 tab. 12, LQFP100) — jak scripts/wejscia_adc.py; PA3 — TT_a (tab. 12).
PIN_TYP = {'PC0': 'FT_a', 'PC1': 'TT_a', 'PC2': 'FT_a', 'PC4': 'FT_fa', 'PA3': 'TT_a', 'PA4': 'TT_a', 'PB2': 'TT_a', 'PB12': 'TT_a',
           'PB13': 'TT_a', 'PD8': 'TT_a', 'PD9': 'TT_a', 'PD13': 'FT_a', 'PD14': 'TT_a', 'PE7': 'TT_a', 'PE8': 'FT_a',
           'PE9': 'FT_a', 'PE11': 'FT_a', 'PE12': 'FT_a', 'PE13': 'FT_a', 'PE14': 'FT_a', 'PE15': 'FT_a'}
# Najwyższe napięcie źródła dzielnika w normalnej pracy (bez drugiej usterki): czujniki z VSOUT1 ≤ 5 V, akumulator ≤ 16 V;
# linia lampy ≤ 5 V — podciągnięcie w lampie do 5 V albo 3,3 V (produkt.md rozdz. 5), zwarcie do +B jest samo usterką (ECU-AUX-005).
ZRODLO_PRACA = {'CLT_IN': 5.0, 'IAT_IN': 5.0, 'GEAR_IN': 5.0, 'TPS_W': 5.0, 'PRESS_W': 5.0, 'IBAT_W': 5.0, 'KILL_IN': 5.0,
                'LAMP_OUT': 5.0, 'VBAT_SW': 16.0, 'VSOUT1': 5.0, 'VDD5': 5.45, 'VDDA': 3.6,
                'CAP_V_SENSE_D4': 0.8, 'EXC_V_SENSE_D4': 0.8}

PROCESOR, WZOR_ARKUSZA = 'U2101', r'(?<![\d.])\d\.\d(?![\d.])'


def numer_czesci(r, e):
    return D.WG_OZNACZENIA.get(r) or D.WG_WARTOSCI.get((e['wartosc'], e['obudowa'])) or ''


# ---- HMI (od 1.01.2027) — zastępuje powyższe wartości przy zestawie HMI ----
# Źródła: 12 V najwyżej 34,5 V za diodą przy zrzucie (hmi_wejscie.py p. 6), szyna 3,15 V ≤ 3,278 V, 5 V ≤ 5,1 V, CAN — zwarcie do akumulatora,
# podświetlenie: odcięcie przepięcia ≤ 23 V, węzeł klucza ≤ wejście + wyjście (podswietlenie.py p. 5, 6), za tranzystorami Q701 i Q702 ≤ 4,4 V
# (hmi_przyciski.py p. 2), obudowa — dotknięcie przewodu +12 V (hmi_zlacze.py p. 3).
HMI = {
    'MASY': {'GND'}, 'SZYNY': {'GND', 'VBAT_HMI', 'VDD3_15', 'VDD5_CAN', 'VDD1V2', 'NC'},
    'NAPIECIA': {'GND': 0, 'HMI_PWR': 36, 'VBAT_HMI': 36, 'PWR_EN': 36, 'CAN_VBAT': 36, 'CAN_WAKE': 36, 'KEY_LADDER': 36, 'KEY_DIV': 36, 'VBAT_DIV': 36,
                 'CANH': 36, 'CANL': 36, 'CAN_TERM': 36, 'KEY_LED_DRV': 36, 'KEY_LED_OUT': 36, 'CHASSIS': 36, 'VDD3_15': 3.3, 'VDDA': 3.3, 'VDD5_CAN': 5.1, 'VDD1V2': 1.3,
                 'KEY_NODE': 4.4, 'VBAT_SENSE': 4.4, 'V5_SENSE': 2.6, 'TEMP_PANEL': 3.3, 'BUCK_SW': 36, 'BUCK_BOOST': 40, 'BUCK_FB': 0.9,
                 'BL_VOUT': 23, 'BL_ANODE': 23, 'BL_SEC': 59, 'BL_SW': 59, 'BL_IVCC': 5.5, 'BL_POL': 23, 'BL_OVFB': 1.3, 'BL_ST': 5.5, 'BL_FAULT_N': 3.3, 'BL_CS': 0.3,
                 'BL_COMP': 3, 'BL_COMP_RC': 3, 'BL_SET': 3.3, 'BL_PWM': 3.3, 'BL_FREQ': 2, 'BL_GATE': 5.5, 'BL_DRV': 5.5},
    # różnica mniejsza niż suma wartości względem masy: napięcie klucza nad węzłem, kondensator między uzwojeniami, spadki na małych opornikach
    'PARY': {frozenset(('BUCK_BOOST', 'BUCK_SW')): 3.3, frozenset(('BL_SEC', 'BL_SW')): 36, frozenset(('BL_ANODE', 'BL_VOUT')): 0.5, frozenset(('KEY_LED_DRV', 'KEY_LED_OUT')): 1,
             frozenset(('CANH', 'CAN_TERM')): 36, frozenset(('CANL', 'CAN_TERM')): 36, frozenset(('CAN_VBAT', 'VBAT_HMI')): 36, frozenset(('CAN_WAKE', 'KEY_LADDER')): 36,
             frozenset(('KEY_DIV', 'KEY_LADDER')): 36, frozenset(('KEY_LADDER', 'VBAT_HMI')): 36, frozenset(('VBAT_DIV', 'VBAT_HMI')): 36, frozenset(('BL_DRV', 'BL_GATE')): 5.5,
             frozenset(('BL_OVFB', 'BL_VOUT')): 23, frozenset(('BL_POL', 'BL_VOUT')): 23, frozenset(('BL_FAULT_N', 'BL_ST')): 5.5, frozenset(('V5_SENSE', 'VDD5_CAN')): 5.1,
             frozenset(('TEMP_PANEL', 'VDDA')): 3.3, frozenset(('BL_COMP', 'BL_COMP_RC')): 3, frozenset(('BL_PWM', 'BL_SET')): 3.3, frozenset(('BUCK_FB', 'VDD3_15')): 3.3},
    'IMPULS': {},
    # Typy pinów: DS12997 Rev 4 tab. 12 (G483, te same co w G474)
    'PIN_TYP': {'PC0': 'FT_a', 'PC2': 'FT_a', 'PA8': 'FT_a', 'PA0': 'TT_a', 'PB5': 'FT_f'},
    'ZRODLO_PRACA': {'VDD5_CAN': 5.1, 'BL_ST': 5.5},
    'PIN_ZASILANIA': re.compile(r'^(VDD|VCC|VBAT|VIO|VS(?!Y)|VREF\+|VIN|VOUT1V2|IN$|I$|Q$)'),      # także wejścia i wyjścia stabilizatorów
    'PROCESOR': 'U201', 'WZOR_ARKUSZA': r'(?<!\w)H\d(?!\w)',
    'numer_czesci': lambda r, e: DH.numer(r, e) or '',
}
R_NAPIECIE += [('ERJ-P06', 400), ('ERJ-3EKF', 75), ('ERJ-8BW', 200), ('CRCW0603', 75)]      # Panasonic ERJ-P, ERJ-3E; Vishay CRCW0603

PIN_ZASILANIA = re.compile(r'^(VDD|VCC|VBAT|VIO|VS(?!Y)|VBB|V3P3|V1P8|VBUS|VREF\+|VDDA|VDD_IO|VDDIO)')


def zbierz(moduly):
    ark = []
    for m in moduly:
        ark.append(m.rysuj())
        plt.close('all')
    return ark


def rezystancja(wartosc):
    """'20,0 kΩ 0,1 %' → 20000.0; None, gdy nie da się odczytać."""
    m = re.match(r'\s*([0-9]+(?:,[0-9]+)?)\s*([kM]?)Ω', wartosc)
    if not m:
        return None
    return float(m.group(1).replace(',', '.')) * {'': 1, 'k': 1e3, 'M': 1e6}[m.group(2)]


def napiecie_znamionowe_c(wartosc):
    m = re.search(r'(\d+(?:,\d+)?)\s*(k?)V\b', wartosc)
    if not m:
        return None
    v = float(m.group(1).replace(',', '.'))
    return v * 1000 if m.group(2) == 'k' else v


def przeglad(moduly):
    bledy, uwagi = [], []
    ark = zbierz(moduly)
    siec_ark = collections.defaultdict(set)
    piny_sieci = collections.defaultdict(list)      # sieć → [(arkusz, ref, pin)]
    sieci_el = collections.defaultdict(dict)         # ref → {pin: sieć}
    el = {}
    etykiety = collections.defaultdict(set)          # sieć → arkusze z etykietą
    for a in ark:
        for (r, p), s in a.piny.items():
            siec_ark[s].add(a.nr); piny_sieci[s].append((a.nr, r, p)); sieci_el[r][p] = s
        for r, e in a.elementy.items():
            el[r] = dict(e, ark=a.nr)
    for a in ark:
        for s, cele in getattr(a, 'zewn', {}).items():
            etykiety[s].add(a.nr)
            for c in cele:
                for t in re.findall(WZOR_ARKUSZA, c):
                    if t not in siec_ark.get(s, set()):
                        bledy.append(f'1. {a.nr}: etykieta {s} → {c} — sieci {s} nie ma na arkuszu {t}')

    # 1b. sieć na kilku arkuszach — etykieta na każdym
    for s, arks in siec_ark.items():
        if len(arks) > 1 and s not in SZYNY:
            for nr in sorted(arks - etykiety[s]):
                bledy.append(f'1. {nr}: sieć {s} jest też na {", ".join(sorted(arks - {nr}))}, a na {nr} nie ma etykiety')
    # 2. sieci z jednym połączeniem
    for s, l in piny_sieci.items():
        if len(l) < 2 and s != 'NC':
            bledy.append(f'2. sieć {s} ma jedno połączenie w całym schemacie: {l}')

    # 3. odsprzęganie
    kond = collections.defaultdict(set)              # sieć → kondensatory do masy (cały schemat)
    for r, pins in sieci_el.items():
        if r.startswith('C') and len(pins) == 2:
            s1, s2 = pins.values()
            for x, y in ((s1, s2), (s2, s1)):
                if y in MASY:
                    kond[x].add(r)
    for a in ark:
        for r, nazwy in getattr(a, 'ic_nazwy', {}).items():
            if not r.startswith('U'):
                continue
            for p, n in nazwy.items():
                s = a.piny.get((r, p))
                if not (s and PIN_ZASILANIA.match(n) and s not in MASY and s != 'NC'):
                    continue
                if not kond.get(s):
                    bledy.append(f'3. {a.nr}: {r}.{p} ({n}) na {s} bez kondensatora')
                elif not any(el[c]['ark'] == a.nr for c in kond[s]):
                    uwagi.append(f'3. {a.nr}: {r}.{p} ({n}) na {s} — kondensatory tylko na innych arkuszach ({", ".join(sorted(kond[s]))}): położenie przy pinie w wytycznych PCB')

    # 4. napięcie znamionowe kondensatorów, 5. rezystorów
    pominiete = 0
    numer = lambda r: numer_czesci(r, el[r])
    for r, piny in sieci_el.items():
        if r not in el or len(piny) != 2:
            continue
        s1, s2 = piny.values()
        if s1 not in NAPIECIA or s2 not in NAPIECIA:
            pominiete += r[0] in 'CR'
            continue
        du = PARY.get(frozenset((s1, s2))) or (NAPIECIA[s1] + NAPIECIA[s2] if NAPIECIA[s1] and NAPIECIA[s2] else max(NAPIECIA[s1], NAPIECIA[s2]))
        if r.startswith('C'):
            un = napiecie_znamionowe_c(el[r]['wartosc'])
            if un is None:
                continue
            if un < du:
                bledy.append(f'4. {el[r]["ark"]}: {r} {el[r]["wartosc"]} między {s1} i {s2} — do {du:g} V')
            elif un < 1.25 * du:
                uwagi.append(f'4. {el[r]["ark"]}: {r} {el[r]["wartosc"]} między {s1} i {s2} — do {du:g} V, zapas {un/du - 1:.0%}')
        elif r.startswith('R'):
            n = numer(r)
            un = next((v for p, v in R_NAPIECIE if n.startswith(p)), None)
            if un is None:
                continue
            if un < du and frozenset((s1, s2)) in IMPULS:
                uwagi.append(f'5. {el[r]["ark"]}: {r} ({n}, {un} V ciągle) między {s1} i {s2} — do {du:g} V tylko w impulsie: {IMPULS[frozenset((s1, s2))]}')
            elif un < du:
                bledy.append(f'5. {el[r]["ark"]}: {r} {el[r]["wartosc"]} ({n}, {un} V) między {s1} i {s2} — do {du:g} V')

    # 6. piny procesora z podciągnięciem do szyny > 3,6 V
    wysokie = {s for s, v in NAPIECIA.items() if v > 3.6}
    for (r, p), s in ((k, v) for a in ark for k, v in a.piny.items()):
        if r != PROCESOR or s in SZYNY:
            continue
        for (_, r2, p2) in piny_sieci[s]:
            if r2.startswith('R') and r2 in sieci_el:
                inne = set(sieci_el[r2].values()) - {s}
                if inne & wysokie:
                    uwagi.append(f'6. {PROCESOR} pin {p} ({s}) — {r2} do {", ".join(sorted(inne & wysokie))}: pin musi być FT (karta procesora)')

    # 8. dzielniki do ADC — rozwarty dolny rezystor (pojedyncza usterka), źródło w normalnej pracy
    nr_pin = {l.split(';')[1].strip(): l.split(';')[0] for l in open(os.path.join(S, 'dane', 'stm32g474vet_io.csv'), encoding='utf-8').read().splitlines()[1:]}
    for s, l in sorted(piny_sieci.items()):
        mcu = [p for (_, r, p) in l if r == PROCESOR]
        if not mcu or nr_pin.get(mcu[0]) not in PIN_TYP:
            continue
        port = nr_pin[mcu[0]]
        rez = [r for (_, r, _) in l if r[0] == 'R' and not r.startswith('RT') and r in sieci_el]
        dol = [r for r in rez if (set(sieci_el[r].values()) - {s}) & MASY]
        gora = [r for r in rez if r not in dol]
        if len(gora) != 1 or not dol:
            continue
        zrodlo = next(iter(set(sieci_el[gora[0]].values()) - {s}))
        u = ZRODLO_PRACA.get(zrodlo)
        typ = PIN_TYP[port]
        gr = 4.0 if typ.startswith('TT') else 5.5
        if len(dol) > 1 and u is not None:
            rg, rd = rezystancja(el[gora[0]]['wartosc']), [rezystancja(el[r]['wartosc']) for r in dol]
            if rg and all(rd):
                # rozwarty ten, po którym zostaje największa rezystancja dolna
                reszta = max(1 / sum(1 / x for j, x in enumerate(rd) if j != i) for i in range(len(rd)))
                v = u * reszta / (rg + reszta)
                uwagi.append(f'8. {s} ({port}, {typ}): dolne {" ∥ ".join(dol)} — rozwarcie jednego → {v:.2f} V przy {u:g} V '
                             f'({"≤" if v <= gr else ">"} {gr:g} V{"" if v <= gr else " — PRZEKROCZENIE"})')
                if v > gr:
                    bledy.append(f'8. {s}: rozwarcie jednego dolnego rezystora → {v:.2f} V > {gr:g} V')
                continue
        if len(dol) > 1:
            uwagi.append(f'8. {s} ({port}): dolne {", ".join(dol)} równolegle — źródło {zrodlo} bez napięcia w ZRODLO_PRACA albo wartości nieczytelne')
            continue
        if u is None:
            uwagi.append(f'8. {s} ({port}, {typ}): źródło {zrodlo} bez napięcia pracy w ZRODLO_PRACA')
        elif u > gr:
            uwagi.append(f'8. {s} ({port}, {typ}): rozwarty {dol[0]} → pin do {u:g} V przez {gora[0]} {el[gora[0]]["wartosc"]} '
                         f'> {gr:g} V (DS12288 tab. 14/17) — PRZEKROCZENIE przy pojedynczej usterce')

    # 7. elementy wariantowe na sieciach wspólnych
    def warianty(r):
        return D.ELEMENT_WARIANTY.get(r, D.ARKUSZ_WARIANTY.get(el[r]['ark'], 'ABC'))
    for s, l in piny_sieci.items():
        if s in SZYNY or s == 'NC':
            continue
        refy = {r for _, r, _ in l if r in el}
        ws = {r: warianty(r) for r in refy}
        if len(set(ws.values())) > 1 and any(w == 'ABC' for w in ws.values()):
            czesc = sorted(r for r, w in ws.items() if w != 'ABC')
            uwagi.append(f'7. {s}: wspólna z elementami tylko w części wariantów: '
                         + ', '.join(f'{r} [{ws[r] or "DNP"}]' for r in czesc))

    print(f'Sieci: {len(piny_sieci)}, elementy: {len(el)}, arkusze: {len(ark)}')
    print(f'Napięcia znamionowe: sprawdzono elementy na sieciach z tabeli NAPIECIA; pominięte (sieć spoza tabeli): {pominiete}')
    for u in uwagi:
        print('  · ' + u)
    for b in bledy:
        print('  ✗ ' + b)
    print('Przegląd schematu: OK' if not bledy else f'Przegląd schematu: {len(bledy)} błędów')
    return 1 if bledy else 0


def main():
    ktore = [x.lower() for x in sys.argv[1:]] or ['ecu', 'hmi']
    kod = 0
    for nazwa, moduly in (('ECU', generuj.ARKUSZE), ('HMI', generuj.ARKUSZE_HMI)):
        if nazwa.lower() not in ktore:
            continue
        if nazwa == 'HMI':
            globals().update(HMI)
        print(f'=== {nazwa} ===')
        kod |= przeglad(moduly)
    return kod


if __name__ == '__main__':
    sys.exit(main())
