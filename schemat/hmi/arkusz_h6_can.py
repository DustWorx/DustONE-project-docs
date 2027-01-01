"""Arkusz H6 (HMI) — CAN i wybudzanie: transceiver TJA1043, wyjście INH włączające zasilanie HMI, budzenie przyciskami, terminacja magistrali.

Ten sam układ co w ECU (arkusz 6.1); różnice: INH steruje PWR_EN (H1, H5), wejście WAKE idzie do drabinki przycisków (H7), przy VCC dodatkowe 10 µF.
Obliczenia: scripts/hmi_can.py. Źródła: NXP TJA1043 Rev. 7.0 (29.09.2026), NXP AH1014 Rev. 1.4, TI ESD2CANFD24-Q1 SLVSFW5D; produkt.md 4.3, 6.2, 8.3.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = 'H6', 'CAN i wybudzanie — TJA1043'
REW, DATA = 'B', '2027-01-01'
STATUS = 'DO PRZEGLĄDU — rew. B, C603 do masy'
SP = 'scripts/hmi_can.py'
K = 'NXP TJA1043 Rev. 7.0'
N = 'NXP AH1014 Rev. 1.4'
PIN_U = [('1', 'TXD', 'L'), ('4', 'RXD', 'L'), ('6', 'EN', 'L'), ('14', 'STB_N', 'L'), ('8', 'ERR_N', 'L'),
         ('13', 'CANH', 'R'), ('11', 'SPLIT', 'R'), ('12', 'CANL', 'R'),
         ('5', 'VIO', 'T'), ('3', 'VCC', 'T'), ('10', 'VBAT', 'T'),
         ('2', 'GND', 'B'), ('7', 'INH', 'B'), ('9', 'WAKE', 'B')]


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    E('U601', 'TJA1043T', 'TJA1043T/1J — ten sam co U6101 w ECU', 'SO14',
      f'{K} (AEC-Q100): zasilanie czuwania 4,5–40 V (do 58 V bez uszkodzenia), w uśpieniu ≤ 30 µA, budzi się z magistrali i z pinu WAKE. U nas na pinie VBAT 6,1–34,5 V ({SP} p. 1)')
    E('R601', '1,0 kΩ 1 %', 'do doboru', '0603', f'{N} rozdz. 6.3: z C601 zatrzymuje szybkie zakłócenia z przewodu 12 V. Spadek ≤ 0,7 V, bo tędy płynie też prąd wyjścia INH ({SP} p. 1)')
    E('C601', '10 nF 50 V X7R', 'do doboru', '0603', f'{N} rozdz. 6.3: ok. 10 nF przy pinie VBAT')
    E('C602', '100 nF 16 V X7R', 'do doboru', '0603', f'{N} rozdz. 7.1.1: 47–100 nF tuż przy pinie VCC')
    E('C607', '10 µF 10 V X7R', 'do doboru', '0805',
      f'Zapas prądu na czas nadawania: pobór skacze z 3 do 65 mA. Z samym C111 2,2 µF (H1) stabilizator miałby 9 µs na reakcję, a jego karta tego czasu nie podaje; z C607 ma 37 µs i VCC nie spada poniżej 4,5 V ({SP} p. 4)')
    E('C603', '100 nF 16 V X7R', 'do doboru', '0603', f'{N} rys. 32 (TJA1043): kondensator z VIO do masy, przy pinie 5. Pęknięty (zwarty) wyłącza tylko 3,15 V; podłączony do VCC podałby 5 V na procesor')
    E('R602', '3,3 kΩ 1 %', 'do doboru', '0603', f'{N} rozdz. 6.4: chroni pin WAKE — przy 40 V płynie 12 mA wobec 15 mA z karty ({K} tab. 7)')
    E('R603', '60,4 Ω 1 % 0,25 W', 'do doboru', '1206', f'Zakończenie magistrali 2 × 60 Ω — HMI jest jej drugim końcem ({N} rozdz. 6.3). W pracy 37 mW. Gdy za HMI dojdzie następny moduł: wylutować R603 i R604')
    E('R604', '60,4 Ω 1 % 0,25 W', 'do doboru', '1206', 'jw.')
    E('C604', '4,7 nF 50 V X7R', 'do doboru', '0603', f'{N} rys. 32, {K} tab. 9 (CSPLIT): środek terminacji do masy — zbiera zakłócenia wspólne dla obu przewodów')
    for r in ('C605', 'C606'):
        E(r, '68 pF 50 V C0G', 'do doboru', '0603', 'jw.' if r == 'C606' else
          f'{N} rozdz. 8.2: linia do masy < 100 pF przy 500 kbit/s; z diodą i pinem 96 pF ({SP} p. 5). Ten sam kondensator co w ECU, wersja 100 V')
    E('D601', 'TVS CAN 2-kan., ±24 V, 2,5 pF', 'ESD2CANFD24DBZRQ1', 'SOT-23',
      f'TI SLVSFW5D tab. 5.3, 5.7 (AEC-Q101): nie przewodzi do 24 V, przy 16 A trzyma 36 V, znosi 25 kV; piny układu U601 wytrzymują 58 V. Piny 1 i 2 linie, 3 masa. Przy złączu ({SP} p. 6)')

    P = a.ic('U601', 'TJA1043T', (27, 12), (12, 10), PIN_U, odstep={'L': 1.5, 'R': 1.5, 'T': 4, 'B': 4})

    # --- procesor ---
    for pin, siec, cel in [('1', 'CAN_TXD', 'H2 PA12 (73)'), ('4', 'CAN_RXD', 'H2 PA11 (72)'), ('6', 'CAN_EN', 'H2 PC11 (80)'),
                           ('14', 'CAN_STB_N', 'H2 PC10 (79)'), ('8', 'CAN_ERR_N', 'H2 PC12 (81)')]:
        x, y = P[pin]
        a.pin('U601', pin, siec, (x, y))
        a.kreska([(x, y), (17, y)], siec)
        a.zewnetrzna((17, y), siec, cel, 'left')

    # --- zasilanie ---
    for pin, siec in [('5', 'VDD3_15'), ('3', 'VDD5_CAN')]:
        x, y = P[pin]
        a.pin('U601', pin, siec, (x, y))
    (xi, yt), (xc, _) = P['5'], P['3']
    a.kreska([(xi, yt), (xi, 25.2)], 'VDD3_15'); a.kreska([(xi, 25.2), (xi, 31)], 'VDD3_15'); a.zasilanie((xi, 31), 'VDD3_15')
    a.kreska([(xc, yt), (xc, 25.2)], 'VDD5_CAN'); a.kreska([(xc, 25.2), (xc, 31)], 'VDD5_CAN')
    a.zasilanie((xc, 31), 'VDD5_CAN')
    a.kropka((xi, 25.2), 'VDD3_15'); a.kropka((xc, 25.2), 'VDD5_CAN')
    a.kreska([(xi, 25.2), (xi - 1.3, 25.2)], 'VDD3_15')
    a.dwojnik('C', 'C603', (xi - 1.3, 25.2), (xi - 1.3, 23.0), 'VDD3_15', 'GND', '100 nF', strona='right'); a.masa((xi - 1.3, 23.0))
    a.kreska([(xc, 25.2), (xc + 1.3, 25.2)], 'VDD5_CAN')
    a.dwojnik('C', 'C602', (xc + 1.3, 25.2), (xc + 1.3, 23.0), 'VDD5_CAN', 'GND', '100 nF', strona='left'); a.masa((xc + 1.3, 23.0))
    # C607 przy tej samej szynie, obok
    xz = 62.0
    a.zasilanie((xz, 33.5), 'VDD5_CAN')
    a.dwojnik('C', 'C607', (xz, 33.5), (xz, 30.5), 'VDD5_CAN', 'GND', '10 µF, przy pinie 3', strona='left'); a.masa((xz, 30.5))

    x, y = P['10']
    a.pin('U601', '10', 'CAN_VBAT', (x, y))
    a.kreska([(x, y), (x, 26)], 'CAN_VBAT'); a.kropka((x, 26), 'CAN_VBAT')
    a.kreska([(x, 26), (x + 4.5, 26)], 'CAN_VBAT')
    a.dwojnik('C', 'C601', (x + 4.5, 26), (x + 4.5, 23.8), 'CAN_VBAT', 'GND', '10 nF', strona='left'); a.masa((x + 4.5, 23.8))
    a.dwojnik('R', 'R601', (x, 26), (x, 31), 'CAN_VBAT', 'VBAT_HMI', '1,0 kΩ')
    a.zasilanie((x, 31), 'VBAT_HMI')
    a.tekst((x - 1.4, 32.6), 'zawsze pod napięciem (H1, za D101)', fontsize=6.5)

    # --- masa, INH, WAKE ---
    x, y = P['2']
    a.pin('U601', '2', 'GND', (x, y)); a.kreska([(x, y), (x, y - 1.5)], 'GND'); a.masa((x, y - 1.5))
    x, y = P['7']
    a.pin('U601', '7', 'PWR_EN', (x, y))
    a.kreska([(x, y), (x, 5.5), (17, 5.5)], 'PWR_EN')
    a.zewnetrzna((17, 5.5), 'PWR_EN', 'H1 EN, R101 · H5 EN', 'left')
    x, y = P['9']
    a.pin('U601', '9', 'CAN_WAKE', (x, y))
    a.dwojnik('R', 'R602', (x, y), (x, y - 4), 'CAN_WAKE', 'KEY_LADDER', '3,3 kΩ', strona='left')
    a.kreska([(x, y - 4), (x, 4.5), (46, 4.5)], 'KEY_LADDER')
    a.zewnetrzna((46, 4.5), 'KEY_LADDER', 'H7 drabinka przycisków', 'right')

    # --- magistrala ---
    xh, yh = P['13']; xl, yl = P['12']
    a.pin('U601', '13', 'CANH', (xh, yh)); a.pin('U601', '12', 'CANL', (xl, yl))
    XT, YH, YL = xh + 5, 23.5, 10.5
    X1, X2, X3, XZ = XT + 3, XT + 8, XT + 12, XT + 17
    for s_, yp, yy in (('CANH', yh, YH), ('CANL', yl, YL)):
        a.kreska([(xh, yp), (XT, yp), (XT, yy), (X1, yy)], s_); a.kreska([(X1, yy), (X2, yy)], s_); a.kreska([(X2, yy), (X3, yy)], s_); a.kreska([(X3, yy), (XZ, yy)], s_)
        for xx in (X1, X2, X3):
            a.kropka((xx, yy), s_)
    a.zewnetrzna((XZ, YH), 'CANH', 'H8 styk 3', 'right'); a.zewnetrzna((XZ, YL), 'CANL', 'H8 styk 4', 'right')
    ym = P['11'][1]
    a.dwojnik('R', 'R603', (X1, YH), (X1, ym), 'CANH', 'CAN_TERM', '60,4 Ω', strona='left')
    a.kropka((X1, ym), 'CAN_TERM')
    a.dwojnik('R', 'R604', (X1, ym), (X1, YL), 'CAN_TERM', 'CANL', '60,4 Ω', strona='left')
    a.dwojnik('C', 'C604', (X1, ym), (X1 + 3, ym), 'CAN_TERM', 'GND', '4,7 nF'); a.masa((X1 + 3, ym))
    for ref, yy, s_ in [('C605', YH, 'CANH'), ('C606', YL, 'CANL')]:
        a.dwojnik('C', ref, (X2, yy), (X2, yy - 2.4), s_, 'GND', '68 pF', strona='left'); a.masa((X2, yy - 2.4))
    a.tvs_podwojny('D601', (X3, YH - 2.4), (X3, YH), (X3, YL - 2.4), (X3, YL), 'CANH', 'CANL', 'ESD2CANFD24')
    a.masa((X3, YH - 2.4)); a.masa((X3, YL - 2.4))
    x, y = P['11']
    a.pin('U601', '11', 'CAN_TERM', (x, y)); a.kreska([(x, y), (X1, y)], 'CAN_TERM')
    a.tekst((X1 + 0.4, YL - 4.6), 'R603 i R604: wylutować, gdy za HMI dojdzie kolejny moduł', fontsize=6.5)
    return uzasadnienia(a)


def uzasadnienia(a):
    a.uwagi += [
        'Jak to działa: U601 zamienia sygnały procesora na dwa przewody CAN i z powrotem. Jako jedyny w HMI jest zawsze pod napięciem i pilnuje, kiedy obudzić resztę. '
        'Budzi go ramka z ECU albo naciśnięcie przycisku. Wtedy jego wyjście INH podnosi PWR_EN i startują 3,15 V, 5 V i podświetlenie.',
        'Kto steruje: o uśpieniu decyduje procesor pinami STB_N i EN, na polecenie ECU. Bez programu oba piny są niskie (układ sam ściąga je do masy) — HMI wtedy nic nie nadaje.',
        'WAKE reaguje na każde przejście przez próg 2–3 V poniżej napięcia akumulatora, w dół i w górę. Dlatego drabinkę w pracy i w uśpieniu trzyma ten sam rezystor 2,2 kΩ (na H7, decyzja Pawła 1.01.2027): zaśnięcie nie zmienia napięcia, a wilgoć budzi dopiero poniżej 14 kΩ.',
        'ERR_N: podciąganie wewnątrz procesora. Karta Rev. 7.0 podaje prąd stanu niskiego 0,1–2 µA, a Rev. 6 z 2017 r. 0,1–2 mA; przyjęte mA (stan niski 0,45 V, próg 0,91 V). Sprawdzić na gotowej płytce.',
        'PCB: R603, R604, C604–C606 i D601 przy złączu J801; D601 pierwsza od złącza. CANH i CANL obok siebie, tej samej długości, nad masą. C601 przy pinie 10, C602 i C607 przy pinie 3, C603 przy pinie 5.',
        'Ryzyko przyjęte 28.11.2026, jak w ECU: zwarcie w wiązce CANH do 16 V i jednocześnie CANL do masy daje 1,1 W na R603 i R604 — przerwą się; ECU i silnik pracują dalej bez HMI.',
    ]
    for p, t in [
        ('1', 'Nadawanie z procesora (PA12); układ sam podciąga pin, więc bez programu milczy.'), ('4', 'Odbiór do procesora (PA11); po wybudzeniu niski.'),
        ('6', 'Tryb pracy z PC11, bez rezystora — jak w ECU (decyzja Pawła 18.10.2026, Z16).'), ('14', 'Tryb pracy z PC10, bez rezystora — jak w ECU; niski = czuwanie.'),
        ('8', 'Błąd magistrali i źródło wybudzenia (tab. 6), do PC12.'), ('13', 'Przewód CANH do złącza.'), ('12', 'Przewód CANL do złącza.'),
        ('11', 'Wyjście 0,5 VCC do środka terminacji: trzyma magistralę w połowie napięcia, gdy nikt nie nadaje.'), ('5', 'Poziom logiki 3,15 V, ten sam co w procesorze (2,8–5,5 V).'),
        ('3', 'Zasilanie nadajnika 5 V ze stabilizatora U102 (H1), 4,5–5,5 V.'), ('10', 'Zasilanie czuwania z VBAT_HMI przez R601.'), ('2', 'Masa.'),
        ('7', 'Włącza zasilanie HMI (H1, H5); w uśpieniu odłączone, R101 na H1 ściąga PWR_EN do masy.'), ('9', 'Budzenie przyciskami, przez R602 z węzła drabinki (H7). Nie może wisieć.')]:
        a.uzasadnij('U601', p, t)
    for s, t in [('GND', 'Masa HMI.'), ('VBAT_HMI', '12 V za diodą D101 (H1): 6,5–18 V w pracy, do 34,5 V chwilowo.'), ('KEY_LADDER', 'Węzeł drabinki przycisków (H7): poziom akumulatora, wciśnięty przycisk ściąga w dół.')]:
        a.uzasadnij_siec(s, t)
    return a
