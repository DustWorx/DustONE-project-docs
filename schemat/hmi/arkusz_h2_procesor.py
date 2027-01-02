"""Arkusz H2 (HMI) — Procesor STM32G474VET3: zasilanie, zegar, reset, programowanie i przydział pinów.

Decyzja Pawła 1.01.2027: ten sam procesor co w ECU (produkt.md H.2). Przydział pinów: scripts/piny_hmi.py (lista PRZYDZIAL) —
sieci na tym arkuszu powstają z tej listy, kontrola porównuje je pin po pinie. Numery pinów: schemat/dane/stm32g474vet_io.csv.
Źródła: ST DS12288 Rev 6 (karta STM32G474xE); ST AN5093 Rev 2 (rozdz. 2.1, 4, 5, 6.4, 7.4, tab. 10, rys. 8); Abracon ABM8AIG (06-13-19) — jak arkusz ECU 2.1.
"""
import sys, os, re
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = 'H2', 'Procesor HMI — zasilanie, zegar, programowanie, piny'
REW, DATA = 'H', '2027-01-02'
STATUS = 'DO PRZEGLĄDU: nowy sygnał AUDIO_EN na PE11'
DS = 'ST DS12288 Rev 6'
AN = 'ST AN5093 Rev 2'
SYSTEMOWE = {'14': 'PG10-NRST', '95': 'PB8-BOOT0', '76': 'PA13 SWDIO', '77': 'PA14 SWCLK', '90': 'PB3 SWO', '12': 'PF0 OSC_IN', '13': 'PF1 OSC_OUT'}
# arkusz docelowy według początku nazwy sieci
CEL = [('EVE_', 'H3'), ('FLASH_', 'H3'), ('LCD_', 'H4'), ('BL_', 'H5'), ('CAN_', 'H6'), ('KEY_', 'H7'), ('VBAT_', 'H7'), ('V5_', 'H7'), ('TEMP_', 'H7'), ('I2C_', 'H7'),
       ('LED_', 'H8'), ('DBG_', 'H8'), ('AUDIO_', 'H9')]
EVE, LCD, CAN = 'szybkie łącze (Quad-SPI, 20 MHz) do układu graficznego BT818Q', 'ustawianie sterownika panelu ILI9488 przy starcie', 'transceiver CAN TJA1043'
OPIS = {
    'EVE_CS_N': f'{EVE} — wybór układu', 'EVE_SCK': f'{EVE} — zegar', 'EVE_IO0': f'{EVE} — dane', 'EVE_IO1': f'{EVE} — dane', 'EVE_IO2': f'{EVE} — dane',
    'EVE_IO3': f'{EVE} — dane', 'EVE_PD_N': 'reset i uśpienie BT818Q', 'FLASH_RST_N': 'reset pamięci obrazów, osobno od BT818Q (decyzja Pawła 31.12.2026)', 'EVE_INT_N': 'BT818Q zgłasza zdarzenie, np. koniec obrazu',
    'LCD_CS_N': f'{LCD} — wybór układu', 'LCD_SCK': f'{LCD} — zegar', 'LCD_SDO': 'odczyt identyfikatora i stanu panelu', 'LCD_SDI': f'{LCD} — dane',
    'LCD_DCX': f'{LCD} — rozróżnia polecenie i dane', 'LCD_RESET_N': 'reset panelu, niski od włączenia zasilania',
    'CAN_RXD': f'{CAN} — odbiór', 'CAN_TXD': f'{CAN} — nadawanie', 'CAN_STB_N': f'{CAN} — tryb pracy', 'CAN_EN': f'{CAN} — tryb pracy', 'CAN_ERR_N': f'{CAN} — zgłoszenie błędu i źródła wybudzenia',
    'KEY_NODE': 'napięcie drabinki przycisków — przycisk rozpoznaje się po stosunku do VBAT_SENSE',
    'VBAT_SENSE': 'napięcie 12 V z ECU, także odniesienie dla przycisków (decyzja Pawła 1.01.2027)', 'V5_SENSE': 'napięcie 5 V transceivera; pin znosi 5 V, gdy pęknie dolny rezystor dzielnika', 'TEMP_PANEL': 'termistor NTC przy ekranie',
    'BL_PWM': 'jasność ekranu: przez filtr RC na wejście SET sterownika TLD5097EP; stan niski gasi ekran', 'BL_FAULT_N': 'sterownik podświetlenia zgłasza przerwę albo przepięcie',
    'AUDIO_EN': 'włączanie wzmacniacza głośniczka; R906 trzyma niski do startu programu',
    'KEY_LED_PWM': 'podświetlenie przycisków, 200 Hz', 'I2C_SCL': 'czujnik światła — zegar', 'I2C_SDA': 'czujnik światła — dane',
    'LED_RUN': 'dioda serwisowa: program działa', 'LED_GFX': 'dioda serwisowa: układ graficzny i panel odpowiedziały', 'LED_CAN': 'dioda serwisowa: przychodzą dane z ECU',
    'LED_ERR': 'dioda serwisowa: aktywna usterka HMI', 'DBG_TX': 'pole testowe — komunikaty z programu', 'DBG_RX': 'pole testowe — polecenia do programu',
}


def przydzial():
    """port -> (sieć, funkcja, opis) z listy PRZYDZIAL w scripts/piny_hmi.py oraz numer pinu -> port z danych ST."""
    s = open(os.path.join(TU, '..', '..', 'scripts', 'piny_hmi.py'), encoding='utf-8').read()
    s = s[s.index('PRZYDZIAL = ['):s.index('OGRANICZENIA = {')]
    porty = {p: (n, f, o) for n, p, f, o in re.findall(r"^    \('(\w+)', '(P[A-G]\d+)', '([\w-]+)', '(.*)'\),$", s, re.M)}
    numery = {}
    for w in open(os.path.join(TU, '..', 'dane', 'stm32g474vet_io.csv'), encoding='utf-8'):
        if w[0] == 'P':
            nazwa, nr = w.strip().split(';')[:2]
            numery[nr] = nazwa.split('-')[0]
    return porty, numery


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('U201', 'STM32G474VET3', 'STM32G474VET3 — decyzja Pawła 1.01.2027', 'LQFP-100',
      'produkt.md H.2: ten sam numer co w ECU; w HMI 80 MHz; krzem 78 °C ze 130 °C przy 70 °C za panelem (scripts/temperatura_procesora.py)')
    vdd = ['24', '49', '64', '75', '100']
    for i, p in enumerate(vdd, 1):
        E(f'C20{i}', '100 nF 16 V X7R', 'do doboru', '0603', f'{AN} 7.4 i rys. 8: 100 nF przy każdym pinie VDD; pin {p}' if i == 1 else f'jw.; pin {p}')
    E('C206', '100 nF 16 V X7R', 'do doboru', '0603', f'{AN} 2.1.3: VBAT połączony z VDD (bez baterii) i 100 nF; pin 6')
    E('C207', '10 µF 10 V X7R', 'do doboru', '0805', f'{AN} 7.4: jeden zasobnik ok. 10 µF na układ. W ECU było 1 µF, bo ograniczała PMIC — tutaj tego ograniczenia nie ma')
    E('FB201', 'koralik 600 Ω / 100 MHz, 1 A, ≤ 0,15 Ω', 'BLM18KG601SH1D — jak FB2101 w ECU', '0603',
      f'{AN} 2.1.1 i tab. 10: VDDA z VDD przez filtr. Zatrzymuje szum 24 linii obrazu, zanim dojdzie do pomiarów; spadek ≤ 3 mV przy 20 mA')
    E('C208', '1 µF 16 V X7R', 'do doboru', '0603', f'{AN} 7.4: ok. 1 µF na VDDA i VREF+ (piny 36 i 37 są obok siebie, jeden wspólny)')
    E('C209', '100 nF 16 V X7R', 'do doboru', '0603', f'{AN} 7.4: 100 nF przy VDDA (pin 37), do VSSA')
    E('C210', '100 nF 16 V X7R', 'do doboru', '0603', f'{AN} 7.4: 100 nF przy VREF+ (pin 36), do VSSA')
    E('C211', '100 nF 16 V X7R', 'do doboru', '0603', f'{AN} tab. 10 i 2.2.3: 100 nF na NRST; {DS} rys. 27. Podciąganie w procesorze 25–55 kΩ (tab. 58)')
    E('R201', '10 kΩ 1 % 0,1 W', 'do doboru', '0603', f'{AN} rozdz. 5, rys. 8: 10 kΩ — BOOT0 w masie, start z pamięci programu')
    E('Y201', 'kwarc 8 MHz, CL 8 pF', 'ABM8AIG-8.000MHZ-8-V1R-T — jak Y2101 w ECU', 'SMD 3,2×2,5 (4 pady)',
      f'Dokładny zegar dla CAN; wewnętrzny oscylator ma −2…+1,5 % ({DS} tab. 43), za mało. Kwarc: ESR ≤ 500 Ω, C0 2 pF, ±10 ppm; '
      f'gm_crit 0,51 mA/V ≤ 1,5 mA/V (tab. 41). Pady 2 i 4 = pokrywa → GND')
    for r in ('C212', 'C213'):
        E(r, '10 pF 50 V C0G', 'do doboru', '0603', 'jw.' if r == 'C213' else f'CL = C/2 + C_płytki: 2 · (8 − 3) = 10 pF ({AN} tab. 4: 2–7 pF; {DS}: 5–20 pF)')
    E('J201', 'złącze Cortex Debug 10-pin 1,27 mm', 'FTSH-105-01-L-DV-007-K — jak J2101 w ECU, decyzja Pawła 31.12.2026', '2×5, raster 1,27 mm',
      f'Ten sam kabel programatora co do ECU. Samtec FTSH-1XX-DV rev. FZ: korpus 2,51 mm + styki 3,05 mm = ok. 5,6 mm ponad płytkę — po stronie ekranu, obok panelu, gdzie pod szkłem jest 8,4 mm (uwaga 5). {AN} 6.4.2: bez zewnętrznych rezystorów')

    # ---------------- część systemowa ----------------
    lewe = [(p, 'VDD', 'L') for p in vdd] + [('6', 'VBAT', 'L'), ('37', 'VDDA', 'L'), ('36', 'VREF+', 'L')]
    prawe = [(p, n, 'R') for p, n in SYSTEMOWE.items()]
    dol = [(p, 'VSS', 'B') for p in ('23', '48', '63', '74', '99')] + [('35', 'VSSA', 'B')]
    P = a.ic('U201', 'STM32G474\nVET3', (22, 4.5), (13, 25), lewe + prawe + dol, odstep={'L': 2.6, 'R': 3.2, 'T': 2, 'B': 1.6})
    y = lambda p: P[p][1]
    XB, YT = 19.8, 34.5
    for p in vdd + ['6']:
        a.pin('U201', p, 'VDD3_15', P[p]); a.kreska([P[p], (XB, y(p))], 'VDD3_15')
        if p != '6':
            a.kropka((XB, y(p)), 'VDD3_15')
    a.kreska([(XB, YT)] + [(XB, y(p)) for p in vdd + ['6']], 'VDD3_15')
    a.kreska([(2.5, YT), (XB, YT)], 'VDD3_15')
    a.kreska([(XB, YT), (XB + 5.5, YT)], 'VDD3_15'); a.kropka((XB, YT), 'VDD3_15')
    a.zewnetrzna((XB + 5.5, YT), 'VDD3_15', 'H1', 'right')
    for (ref, opis), x in zip([('C207', '10 µF'), ('C206', '100 nF'), ('C205', '100 nF'), ('C204', '100 nF'), ('C203', '100 nF'), ('C202', '100 nF'), ('C201', '100 nF')],
                              [XB + 2.2, 4.5, 7.1, 9.7, 12.3, 14.9, 17.4]):
        a.kropka((x, YT), 'VDD3_15')
        a.dwojnik('C', ref, (x, YT), (x, YT - 3), 'VDD3_15', 'GND', opis, strona='left'); a.masa((x, YT - 3))
    ya = y('37')
    a.dwojnik('FB', 'FB201', (2.5, YT), (2.5, 20), 'VDD3_15', 'VDDA', '600 Ω\n100 MHz', strona='left')
    a.kreska([(2.5, 20), (2.5, ya), (18.5, ya)], 'VDDA'); a.kreska([(18.5, ya), P['37']], 'VDDA'); a.kropka((18.5, ya), 'VDDA')
    a.kreska([P['36'], (18.5, y('36')), (18.5, ya)], 'VDDA')
    a.kropka((2.5, 20), 'VDDA'); a.kreska([(2.5, 20), (4.0, 20)], 'VDDA'); a.zewnetrzna((4.0, 20), 'VDDA', 'H7 R708', 'right')
    a.pin('U201', '37', 'VDDA', P['37']); a.pin('U201', '36', 'VDDA', P['36'])
    for x, ref, opis in [(6, 'C208', '1 µF'), (10, 'C209', '100 nF'), (14, 'C210', '100 nF')]:
        a.kropka((x, ya), 'VDDA')
        a.dwojnik('C', ref, (x, ya), (x, ya - 3), 'VDDA', 'GND', opis, strona='left'); a.masa((x, ya - 3))
    yb = P['23'][1] - 0.8
    for p, _, _ in dol:
        a.pin('U201', p, 'GND', P[p]); a.kreska([P[p], (P[p][0], yb)], 'GND')
        if p not in ('23', '35'):
            a.kropka((P[p][0], yb), 'GND')
    a.kreska([(P[p][0], yb) for p, _, _ in dol], 'GND')
    a.kreska([(P['35'][0], yb), (P['35'][0] + 1.5, yb)], 'GND'); a.masa((P['35'][0] + 1.5, yb))

    # reset, BOOT0
    XN, yn = 41.9, y('14')
    a.pin('U201', '14', 'NRST', P['14']); a.kreska([P['14'], (38, yn)], 'NRST'); a.kropka((38, yn), 'NRST'); a.kreska([(38, yn), (XN, yn)], 'NRST')
    a.dwojnik('C', 'C211', (38, yn), (38, yn + 3), 'NRST', 'GND', '100 nF', strona='right')
    a.kreska([(38, yn + 3), (40.5, yn + 3)], 'GND'); a.masa((40.5, yn + 3))
    a.pin('U201', '95', 'BOOT0', P['95'])
    a.dwojnik('R', 'R201', P['95'], (P['95'][0] + 4, y('95')), 'BOOT0', 'GND', '10 kΩ', strona='left')
    a.kreska([(P['95'][0] + 4, y('95')), (P['95'][0] + 4, y('95') - 0.4)], 'GND'); a.masa((P['95'][0] + 4, y('95') - 0.4))
    # złącze programowania
    J = a.ic('J201', 'SWD 10-pin', (44, 13.5), (7, 9), [
        ('2', 'SWDIO', 'L'), ('4', 'SWCLK', 'L'), ('6', 'SWO', 'L'), ('8', 'NC', 'L'), ('10', 'nRESET', 'L'),
        ('1', 'VTref', 'R'), ('3', 'GND', 'R'), ('5', 'GND', 'R'), ('7', 'KEY', 'R'), ('9', 'GNDDet', 'R')], odstep={'L': 1.6, 'R': 1.6, 'T': 2, 'B': 2})
    a.pin('J201', '10', 'NRST', J['10']); a.kreska([(XN, yn), (XN, J['10'][1]), J['10']], 'NRST')
    for pj, pm, siec, xj in [('2', '76', 'SWDIO', 38.4), ('4', '77', 'SWCLK', 39.5), ('6', '90', 'SWO', 40.6)]:
        a.pin('U201', pm, siec, P[pm]); a.pin('J201', pj, siec, J[pj])
        a.kreska([P[pm], (xj, y(pm)), (xj, J[pj][1]), J[pj]], siec)
    a.nc('J201', '8', J['8'], '', strona='left')
    xg = J['3'][0] + 1.0
    a.pin('J201', '1', 'VDD3_15', J['1']); a.kreska([J['1'], (xg, J['1'][1])], 'VDD3_15'); a.zasilanie((xg, J['1'][1]), 'VDD3_15')
    for pj in ('3', '5', '9'):
        a.pin('J201', pj, 'GND', J[pj]); a.kreska([J[pj], (xg, J[pj][1])], 'GND')
    a.kreska([(xg, J['3'][1]), (xg, J['5'][1]), (xg, J['9'][1]), (xg, J['9'][1] - 1.0)], 'GND')
    a.kropka((xg, J['5'][1]), 'GND'); a.kropka((xg, J['9'][1]), 'GND'); a.masa((xg, J['9'][1] - 1.0))
    a.nc('J201', '7', J['7'], '', strona='right')
    # kwarc
    yi, yo, xk = y('12'), y('13'), 41.0
    for p, s_, c, yy in (('12', 'HSE_IN', 'C212', yi), ('13', 'HSE_OUT', 'C213', yo)):
        a.pin('U201', p, s_, P[p]); a.kreska([P[p], (xk, yy)], s_); a.kropka((xk, yy), s_); a.kreska([(xk, yy), (xk + 3, yy)], s_)
        a.dwojnik('C', c, (xk + 3, yy), (xk + 6, yy), s_, 'GND', '10 pF', strona='left'); a.masa((xk + 6, yy))
    a.dwojnik('Y', 'Y201', (xk, yi), (xk, yo), 'HSE_IN', 'HSE_OUT', '8 MHz', strona='left', piny=('1', '3'))
    gx, gy = xk - 1.6, (yi + yo) / 2
    a.pin('Y201', '2', 'GND', (gx, gy)); a.pin('Y201', '4', 'GND'); a.masa((gx, gy))
    a.tekst((gx - 3.4, gy + 0.3), 'Y201 pady 2, 4', fontsize=6.5)

    # ---------------- piny sygnałów ----------------
    porty, numery = przydzial()
    piny_1, nazwy_1 = a.ic_piny['U201'], a.ic_nazwy['U201']
    reszta = {nr: port for nr, port in numery.items() if nr not in SYSTEMOWE}
    uzyte = [(nr, port) + porty[port] for nr, port in reszta.items() if port in porty]
    wolne = sorted((nr for nr, port in reszta.items() if port not in porty), key=int)
    kol = {pr: i for i, (pr, _) in enumerate(CEL)}
    ktory = lambda siec: next(pr for pr, _ in CEL if siec.startswith(pr))
    kolejno = {n: i for i, (n, _, _) in enumerate(porty.values())}
    uzyte.sort(key=lambda t: (kol[ktory(t[2])], kolejno[t[2]]))
    L = [t[0] for t in uzyte if ktory(t[2]) in ('EVE_', 'FLASH_', 'LCD_', 'CAN_')]
    Pr = [t[0] for t in uzyte if t[0] not in L]
    ile_l = (len(reszta) + 1) // 2
    L, Pr = L + wolne[:ile_l - len(L)], Pr + wolne[ile_l - len(L):]
    Q = a.ic('U201', 'sygnały', (63.8, 1.0), (6.6, 36.0), [(n, reszta[n], 'L') for n in L] + [(n, reszta[n], 'R') for n in Pr], odstep={'L': 0.875, 'R': 0.875, 'T': 2, 'B': 2})
    a.ic_piny['U201'] = piny_1 | set(reszta)
    a.ic_nazwy['U201'] = {**nazwy_1, **reszta}
    U = a.uzasadnij
    dane = {t[0]: t for t in uzyte}
    for n in L + Pr:
        str_ = 'left' if n in L else 'right'
        if n not in dane:
            a.nc('U201', n, Q[n], '', strona=str_)
            U('U201', n, f'{reszta[n]}: wolny; program ustawia wejście analogowe (najmniejszy pobór).')
            continue
        _, port, siec, fun, _ = dane[n]
        a.pin('U201', n, siec, Q[n])
        a.zewnetrzna(Q[n], siec, dict(CEL)[ktory(siec)], str_)
        U('U201', n, f'{port} ({"zwykły pin" if fun == "GPIO" else fun}): {OPIS[siec]}.')
    return uzasadnienia(a, vdd)


def uzasadnienia(a, vdd):
    a.uwagi += [
        f'C201–C205 każdy przy swoim pinie VDD (24, 49, 64, 75, 100), C206 przy pinie 6, C207 przy procesorze; C209 przy pinie 37, C210 przy 36, masa do pinu 35 ({AN} 7.4).',
        'Sieci sygnałów powstają z listy w scripts/piny_hmi.py; kontrola sprawdza zgodność pin po pinie. Wolne są 43 z 86 pinów (50 %, wymagane ≥ 20 %).',
        'Bez kwarcu zegarkowego i baterii: godzinę podaje ECU po CAN. Nadzór: watchdog w procesorze i odcięcie zasilania przez ECU (produkt.md H.14).',
        'PCB: kwarc Y201 z C212 i C213 tuż przy pinach 12 i 13, pod nim masa bez innych sygnałów; C211 przy pinie 14.',
        'J201 — takie samo jak w ECU (decyzja Pawła 31.12.2026), na stronie płytki od ekranu (decyzja Pawła 1.01.2027). Wystaje ok. 5,6 mm i stoi obok panelu, gdzie do szkła jest 8,4 mm; '
        'wgłębienie w tylnej ścianie niepotrzebne. Dostępne po zdjęciu przodu obudowy i odchyleniu ekranu na taśmie; aktualizacje w eksploatacji idą po CAN.',
        'Piny dobrane razem ze ścieżkami (zgoda Pawła 2.01.2027): sygnały jednej wiązki leżą obok siebie, po stronie, w którą idą. BL_FAULT_N (PD10) i V5_SENSE (PA9) wymagają pinów znoszących 5 V — oba takie są (DS12288 Rev 6 tab. 12: FT). '
        'PA9 z napięciem 2,5 V włącza w procesorze opornik 5,1 kΩ na PB6, dopóki program tego nie wyłączy; PB6 jest wolny. PA15 ma po starcie podciąganie, zgodne z rezystorem R709 na I2C_SCL.',
    ]
    U = a.uzasadnij
    for p in vdd:
        U('U201', p, f'Zasilanie 3,15 V; 100 nF przy pinie ({AN} 7.4). Procesor pracuje od 1,71 do 3,6 V ({DS} tab. 17).')
    for p in ('23', '48', '63', '74', '99'):
        U('U201', p, 'Masa — płaszczyzna, przelotka przy padzie.')
    for p, t in [('35', 'Masa analogowa — do płaszczyzny przy C209 i C210.'), ('37', f'VDDA z 3,15 V przez koralik FB201 ({AN} 2.1.1, 7.4).'),
                 ('36', f'VREF+ = VDDA ({AN} 2.1: od 2 V do VDDA).'), ('6', f'Bez baterii: VBAT połączony z VDD ({AN} 2.1.3).'),
                 ('14', 'Reset: C211 i przycisk reset programatora; podciąganie w procesorze. Przy włączeniu zasilania procesor resetuje się sam.'),
                 ('95', 'BOOT0 w masie przez R201 — start z pamięci programu.'), ('76', 'SWDIO → J201 pin 2; podciąganie wewnętrzne.'),
                 ('77', 'SWCLK → J201 pin 4; ściąganie wewnętrzne.'), ('90', 'SWO → J201 pin 6: podgląd pracy programu.'), ('12', 'Kwarc 8 MHz: Y201 i C212.'), ('13', 'Kwarc 8 MHz: Y201 i C213.')]:
        U('U201', p, t)
    for p, t in [('1', 'VTref — programator odczytuje stąd napięcie logiki (3,15 V).'), ('2', 'SWDIO.'), ('3', 'GND.'), ('4', 'SWCLK.'), ('5', 'GND.'), ('6', 'SWO.'),
                 ('7', 'KEY — brak pinu, klucz wtyku.'), ('8', 'Nieużywany (tylko SWD).'), ('9', 'GNDDetect → GND.'), ('10', 'nRESET → NRST procesora.')]:
        U('J201', p, t)
    return a
