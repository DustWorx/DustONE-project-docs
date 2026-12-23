"""Arkusz 3.2 — Okna kill obu ścieżek, bramka AND, impuls bramki tyrystora (ECU-IGN-005).

Decyzje Pawła 3.12.2026: ścieżka 1 — komparator TLV1822-Q1 (zamiast progu tranzystorowego, który nie mieścił górnego progu
w zatwierdzonym oknie), ścieżka 2 — LM2903B-Q1; progi 15 % i 62 % VDD5 na KILL_IN (dzielnik ×0,5 przed komparatorami);
brak zasilania samego komparatora (VDD5 obecne) = STOP w obu ścieżkach; utrata VDD5 = wyjścia ścieżek RUN (podciągnięcie
do VDD3_3), ale bramki AND i impuls bramki też bez zasilania — brak iskry (B.1.3); impuls bramki z VDD5 przez 100 Ω + zbiornik.
Obliczenia: scripts/kill_okno.py, scripts/kill_progi.py, scripts/bramka_tyrystora.py.
Źródła: TI LM2903-Q1/LM2903B-Q1 SLCS141M (wejścia −0,3…36 V, zakres wspólny do V+ − 2 V w −40…125 °C, offset B ±4 mV,
wyjście z otwartym kolektorem); TI TLV181x/182x-Q1 SNOSDC9D (zasilanie 2,4–40 V, wejścia do V+ + 0,3 V, górna klamra miękka
5 kΩ ≤ 1 mA, POR — wyjście w stanie wysokiej impedancji, VOS ±4 mV, VOL ≤ 250 mV przy 4 mA; piny 1 OUT1, 2 IN1−, 3 IN1+,
4 V−, 5 IN2+, 6 IN2−, 7 OUT2, 8 V+); TI SN74AHCT1G08-Q1 SCLS941A (VCC 4,5–5,5 V, VIH 2,0 V, ±8 mA, Δt/Δv ≤ 20 ns/V;
piny 1 A, 2 B, 3 GND, 4 Y, 5 VCC); Nexperia BC847B-Q, BC817-40-Q, BAS16-Q; Diodes BC807-40Q-7-F (AEC-Q101, ICM −1 A); ST TN3050H Rev 3 (produkt.md 3.2).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '3.2', 'Okna kill, bramka AND, impuls bramki tyrystora'
REW, DATA = 'G', '2026-12-22'
STATUS = 'SPRAWDZONY przez Pawła 23.12.2026'
KP = 'scripts/kill_progi.py'
BT = 'scripts/bramka_tyrystora.py'
LM = 'TI SLCS141M (LM2903B-Q1)'
TLV = 'TI SNOSDC9D (TLV1822-Q1)'
AHCT = 'TI SCLS941A (SN74AHCT1G08-Q1)'


def elementy_sciezki(E, p, U, czesc, karta, r0, q, opis_wy, cdec):
    """Elementy jednej ścieżki: r0 — pierwszy numer rezystora (R32x1…), q — tranzystor odwracający."""
    R = lambda n: f'R{r0 + n}'
    E(U, czesc, f'{czesc} — numer zamówieniowy w O-063', 'SOIC-8',
      f'{karta}. Ścieżka {p}: komparator dolny (IN1− = S, IN1+ = L) i górny (IN2− = S, IN2+ = H), oba odwracające; '
      'zasilanie VDD5 (ECU-SAF-016a)')
    E(R(0), '100 kΩ 0,1 %', 'cienkowarstwowy — O-063', '0603',
      f'Dzielnik wejściowy ×0,5: przerwa ≤ 4,77 V → S ≤ 2,39 V, w zakresie wspólnym LM2903B-Q1 (≤ V+ − 2 V = 2,75 V); obciążenie KILL_IN 200 kΩ ≥ 100 kΩ (4.3); '
      'przetarcie do 35 V → S = 17,5 V (LM2903B: ≤ 36 V; TLV1822: klamra miękka, prąd ≤ 0,22 mA ≤ 1 mA)')
    E(R(1), '100 kΩ 0,1 %', 'cienkowarstwowy — O-063', '0603', 'Dolny rezystor dzielnika wejściowego')
    E(R(2), '93,1 kΩ 0,1 %', 'cienkowarstwowy — O-063', '0603', f'Dzielnik progu dolnego z VDD5: L = 0,0746 × VDD5 (15 % na KILL_IN) — {KP}')
    E(R(3), '7,50 kΩ 0,1 %', 'cienkowarstwowy — O-063', '0603', f'Dolny rezystor dzielnika progu dolnego — {KP}')
    E(R(4), '69,8 kΩ 0,1 %', 'cienkowarstwowy — O-063', '0603', f'Dzielnik progu górnego z VDD5: H = 0,309 × VDD5 (62 % na KILL_IN) — {KP}')
    E(R(5), '31,2 kΩ 0,1 %', 'cienkowarstwowy — O-063', '0603', f'Dolny rezystor dzielnika progu górnego — {KP}')
    E(R(6), '1,2 MΩ 1 %', 'do doboru (O-063)', '0603', f'Histereza progu dolnego (z wyjścia komparatora dolnego): ok. 33 mV na KILL_IN — {KP}')
    E(R(7), '2,7 MΩ 1 %', 'do doboru (O-063)', '0603', f'Histereza progu górnego (z wyjścia ścieżki): ok. 48 mV na KILL_IN — {KP}')
    E(R(8), '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Podciągnięcie wyjścia komparatora dolnego do VDD5: wyjście w stanie wysokiej impedancji (poniżej progu dolnego albo brak zasilania komparatora) → tranzystor załączony → STOP')
    E(R(9), '47 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza tranzystora odwracającego: 75 µA → kolektor do 15 mA (BC847B-Q hFE ≥ 200) wobec 1,5 mA podciągnięcia; wyjście komparatora w stanie wysokim ≈ 4,25 V (dla histerezy)')
    E(R(10), '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza–emiter: tranzystor zatkany bez sterowania')
    E(q, 'BC847B-Q', 'BC847B-Q (AEC-Q101) — jak Q4110', 'SOT23',
      f'Nexperia BC847x-Q: VCEO 45 V, IC 100 mA, VBE 580–700 mV przy 2 mA. Odwraca wynik komparatora dolnego na węzeł wyjścia ścieżki ({opis_wy})')
    E(R(11), '2,2 kΩ 1 %', 'do doboru (O-063)', '0603',
      f'Podciągnięcie wyjścia ścieżki do VDD3_3: 1,5 mA; narastanie ok. 50 ns → szybkość zbocza na wejściu bramki AND ≤ 20 ns/V ({AHCT}); '
      'utrata VDD3_3 → wyjście w stanie niskim = STOP')
    E(cdec, '100 nF 16 V X7R', 'do doboru (O-063)', '0603', f'Odsprzęganie zasilania komparatora (VDD5); suma na VDD5 — kontrola schematu')


def sciezka(a, x0, y0, p, U, r0, q, s_out, etk_out, s_fb, etk_fb, cdec, kierunek_fb='right'):
    """Rysunek ścieżki p; zwraca punkt węzła wyjścia (do dalszego prowadzenia)."""
    R = lambda n: f'R{r0 + n}'
    S, L, H, A, B = f'KILL_S{p}', f'KILL_L{p}', f'KILL_H{p}', f'KILL_A{p}', f'KILL_QB{p}'
    P = a.ic(U, 'TLV1822-Q1' if p == 1 else 'LM2903B-Q1', (x0 + 14, y0 + 4), (8, 7), [
        ('2', 'IN1−', 'L'), ('6', 'IN2−', 'L'), ('1', 'OUT1', 'R'), ('7', 'OUT2', 'R'),
        ('3', 'IN1+', 'T'), ('8', 'V+', 'T'), ('5', 'IN2+', 'B'), ('4', 'V−', 'B')],
        odstep={'L': 2.0, 'R': 2.0, 'T': 3.0, 'B': 3.0})
    # wejście i dzielnik ×0,5
    a.zewnetrzna((x0 + 5, y0 + 11), 'KILL_IN', '4.3', 'left')
    a.kreska([(x0 + 5, y0 + 11), (x0 + 7, y0 + 11)], 'KILL_IN')
    a.dwojnik('R', R(0), (x0 + 7, y0 + 11), (x0 + 7, y0 + 7.5), 'KILL_IN', S, '100 kΩ', strona='left')
    a.dwojnik('R', R(1), (x0 + 7, y0 + 7.5), (x0 + 7, y0 + 4), S, 'GND', '100 kΩ', strona='left')
    a.masa((x0 + 7, y0 + 4))
    a.kropka((x0 + 7, y0 + 7.5), S)
    xs = x0 + 12
    a.kreska([(x0 + 7, y0 + 7.5), (xs, y0 + 7.5)], S)
    for pin in ('2', '6'):
        a.pin(U, pin, S, P[pin]); a.kreska([(xs, P[pin][1]), P[pin]], S); a.kropka((xs, P[pin][1]), S)
    a.kreska([(xs, P['2'][1]), (xs, y0 + 7.5), (xs, P['6'][1])], S)
    a.kropka((xs, y0 + 7.5), S)
    # dzielnik progu dolnego (u góry) → IN1+
    xl = x0 + 10
    a.zasilanie((xl, y0 + 17.2), 'VDD5')
    a.dwojnik('R', R(2), (xl, y0 + 17.2), (xl, y0 + 14.5), 'VDD5', L, '93,1 kΩ', strona='left')
    a.dwojnik('R', R(3), (xl, y0 + 14.5), (xl, y0 + 12), L, 'GND', '7,50 kΩ', strona='left')
    a.masa((xl, y0 + 12))
    a.kropka((xl, y0 + 14.5), L)
    p3 = P['3']; a.pin(U, '3', L, p3)
    a.kreska([(xl, y0 + 14.5), (p3[0], y0 + 14.5), p3], L)
    # dzielnik progu górnego (na dole) → IN2+
    a.zasilanie((xl, y0 + 6.2), 'VDD5')
    a.dwojnik('R', R(4), (xl, y0 + 6.2), (xl, y0 + 3.5), 'VDD5', H, '69,8 kΩ', strona='left')
    a.dwojnik('R', R(5), (xl, y0 + 3.5), (xl, y0 + 1.0), H, 'GND', '31,2 kΩ', strona='left')
    a.masa((xl, y0 + 1.0))
    a.kropka((xl, y0 + 3.5), H)
    p5 = P['5']; a.pin(U, '5', H, p5)
    a.kreska([(xl, y0 + 3.5), (p5[0], y0 + 3.5), p5], H)
    # zasilanie komparatora
    p8 = P['8']; a.pin(U, '8', 'VDD5', p8); a.kreska([p8, (p8[0], y0 + 15.0)], 'VDD5'); a.zasilanie((p8[0], y0 + 15.0), 'VDD5')
    p4 = P['4']; a.pin(U, '4', 'GND', p4); a.kreska([p4, (p4[0], y0 + 2.2)], 'GND'); a.masa((p4[0], y0 + 2.2))
    # odsprzęganie przy nóżce 8 (V+)
    yc = y0 + 12.6
    a.kropka((p8[0], yc), 'VDD5')
    a.dwojnik('C', cdec, (p8[0], yc), (p8[0] + 2.4, yc), 'VDD5', 'GND', '100 nF')
    a.masa((p8[0] + 2.4, yc))
    # wyjście komparatora dolnego A → tranzystor odwracający
    p1 = P['1']; a.pin(U, '1', A, p1)
    xa = x0 + 25
    a.kreska([p1, (x0 + 29, p1[1])], A)
    a.kropka((xa, p1[1]), A); a.kropka((x0 + 27, p1[1]), A)
    # histereza dolna: A → R(6) → L (górą)
    yh = y0 + 18.2
    a.kreska([(xa, p1[1]), (xa, yh)], A)
    a.dwojnik('R', R(6), (xa, yh), (xa - 4, yh), A, L, '1,2 MΩ')
    a.kreska([(xa - 4, yh), (x0 + 13, yh), (x0 + 13, y0 + 14.5)], L)
    a.kropka((x0 + 13, y0 + 14.5), L)
    # podciągnięcie A
    a.dwojnik('R', R(8), (x0 + 27, y0 + 12.8), (x0 + 27, p1[1]), 'VDD5', A, '10 kΩ', strona='right')
    a.zasilanie((x0 + 27, y0 + 12.8), 'VDD5')
    # baza tranzystora
    yb = y0 + 3.0
    a.kreska([(x0 + 29, p1[1]), (x0 + 29, yb + 1.8)], A)
    a.dwojnik('R', R(9), (x0 + 29, yb + 1.8), (x0 + 29, yb), A, B, '47 kΩ', strona='left')
    a.kreska([(x0 + 29, yb), (x0 + 30.5, yb)], B)
    a.kropka((x0 + 29, yb), B)
    a.dwojnik('R', R(10), (x0 + 29, yb), (x0 + 29, yb - 2.2), B, 'GND', '100 kΩ', strona='left')
    a.masa((x0 + 29, yb - 2.2))
    c, em = a.bjt_npn(q, (x0 + 30.5, yb), B, s_out, 'GND', 'BC847B-Q')
    a.kreska([em, (em[0], em[1] - 0.8)], 'GND'); a.masa((em[0], em[1] - 0.8))
    # węzeł wyjścia ścieżki (OUT2 komparatora górnego + kolektor)
    p7 = P['7']; a.pin(U, '7', s_out, p7)
    ye = p7[1]
    xe_end = x0 + 37
    a.kreska([p7, (xe_end, ye)], s_out)
    a.kreska([c, (c[0], ye)], s_out); a.kropka((c[0], ye), s_out)
    # histereza górna: wyjście → R(7) → H (dołem)
    a.kropka((x0 + 24, ye), s_out)
    a.kreska([(x0 + 24, ye), (x0 + 24, y0 + 0.4)], s_out)
    a.dwojnik('R', R(7), (x0 + 24, y0 + 0.4), (x0 + 20, y0 + 0.4), s_out, H, '2,7 MΩ')
    a.kreska([(x0 + 20, y0 + 0.4), (x0 + 13, y0 + 0.4), (x0 + 13, y0 + 3.5)], H)
    a.kropka((x0 + 13, y0 + 3.5), H)
    # podciągnięcie wyjścia do 3,3 V
    a.kropka((x0 + 33, ye), s_out)
    a.dwojnik('R', R(11), (x0 + 33, ye + 4.5), (x0 + 33, ye), 'VDD3_3', s_out, '2,2 kΩ', strona='right')
    a.zasilanie((x0 + 33, ye + 4.5), 'VDD3_3')
    return (xe_end, ye)


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    elementy_sciezki(E, 1, 'U3201', 'TLV1822-Q1', TLV, 3201, 'Q3201', 'KILL_EN1', 'C3202')
    elementy_sciezki(E, 2, 'U3202', 'LM2903B-Q1', LM, 3221, 'Q3221', 'KILL_OK2', 'C3222')
    # --- bramka AND i impuls bramki ---
    for u, opis in [('U3241', 'KILL_OK2 × ENDRV → EN_IGN (sygnały wolnozmienne razem — szybkie zbocze dopiero na U3242)'),
                    ('U3242', 'EN_IGN × IGN_GATE_CMD → impuls; wyjście w stanie wysokim na stałe daje najwyżej jedną iskrę (C3243)')]:
        E(u, 'SN74AHCT1G08-Q1', 'CAHCT1G08QDBVRQ1 (numer zamówieniowy SN74AHCT1G08-Q1, Mouser 595-CAHCT1G08QDBVRQ1)', 'SOT-23-5', f'{AHCT}: wejścia TTL (VIH 2,0 V) — ENDRV i sygnały 3,3 V; {opis}')
    E('C3241', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Odsprzęganie U3241')
    E('C3242', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Odsprzęganie U3242')
    E('R3241', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'ECU-SAF-016: ściągający na wejściu KILL_OK2 bramki — utrata podciągnięcia (VDD3_3) = brak zezwolenia')
    E('R3242', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'ECU-SAF-016: ściągający na ENDRV (PMIC ma podciągnięcie 4,5 kΩ do VDDIO → poziom wysoki 3,16 V)')
    E('R3243', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'ECU-SAF-016: ściągający na IGN_GATE_CMD — procesor w resecie = brak impulsu')
    E('R3244', '4,7 kΩ 1 %', 'do doboru (O-063)', '0603', f'Baza Q3242 z wyjścia U3242: ok. 0,8 mA ≤ 8 mA ({AHCT})')
    E('R3245', '47 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza–emiter Q3242')
    E('Q3242', 'BC847B-Q', 'BC847B-Q (AEC-Q101) — jak Q4110', 'SOT23', 'Steruje bazą klucza PNP; prąd kolektora ok. 9 mA')
    E('R3246', '390 Ω 1 %', 'do doboru (O-063)', '0603', f'Prąd bazy Q3241 ok. 9 mA → nasycenie przy 0,29–0,51 A ({BT})')
    E('R3247', '4,7 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza–emiter Q3241: klucz zatkany bez sterowania')
    E('Q3241', 'BC807-40Q', 'Diodes BC807-40Q-7-F (AEC-Q101) — zamiennik Nexperii 22.12.2026', 'SOT23',
      f'Nexperia BC807-Q (komplementarny do BC817-Q): VCEO −45 V, IC −500 mA, ICM −1 A (impuls), hFE 250–600 przy −100 mA. Klucz nasycony — '
      f'amplituda niezależna od VBE; prąd bramki 0,29–0,51 A (≥ 0,25 A = 2 × IGT maks. w −40 °C, Z43) — {BT}')
    E('R3248', '470 Ω 1 % 0,125 W', 'do doboru (O-063)', '0805', f'Rozładowanie C3243 między impulsami: τ = 0,47 ms wobec 6 ms przy 10 000 obr/min — {BT}')
    E('C3243', '1 µF 16 V X7R', 'do doboru (O-063)', '0805',
      f'Sprzężenie pojemnościowe bramki (ECU-IGN-005): impuls τ ≈ 10–13 µs; zawieszone wyjście w stanie wysokim — C3243 ładuje się do pełna, prąd bramki 0 → najwyżej jedna iskra — {BT}')
    E('D3241', 'BAS16-Q', 'BAS16-Q (AEC-Q101) — jak D4301', 'SOT23', 'Dioda rozładowująca: ujemny przerzut po impulsie ≤ −0,9 V wobec VRGM 5 V tyrystora')
    E('R3249', '8,2 Ω 5 % 0,25 W', 'do doboru (O-063)', '1206', f'Ogranicza prąd bramki: ≥ 0,28 A (zimno, VDD5 4,5 V, +5 %) – ≤ 0,54 A (gorąco, −5 %) przy wymaganych ≥ 0,25 A — {BT}; impuls ≤ 15 µs. 5 %: ERJ-P08 w 1 % zaczyna się od 10 Ω, a 10 Ω daje 0,24 A < 0,25 A')
    E('R3250', '100 Ω 1 % 0,125 W', 'do doboru (O-063)', '0805', f'Oddziela zbiornik od VDD5: VDD5 widzi średnio ≤ 1 mA; bez zbiornika impuls obniżyłby VDD5 o 1,5 V (pojemność szyny ≤ 5 µF) — {BT}')
    E('C3244', '22 µF 16 V X7R', 'do doboru (O-063)', '1210', f'Zbiornik VDD5_IGN; wymagane efektywnie ≥ 6,5 µF przy 5 V, przyjęte ≥ 10 µF (22 µF −10 % tol., −30 % DC-bias, −15 % temp.) — {BT}. Rew. G (22.12.2026): 22 µF 16 V X7R zamiast 47 µF 10 V X7S (Mouser 36 tyg., brak na stanie; koszt); DC-bias do potwierdzenia krzywą producenta (Z61)')
    E('C3245', '100 nF 16 V X7R', 'do doboru (O-063)', '0603', 'Lokalne odsprzęganie emitera Q3241')
    E('R3251', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Dzielnik odczytu impulsu 0,6875: 5,2 V → 3,58 V (PB7 tolerancyjny 5 V), 3,9 V → 2,68 V ≥ VIH')
    E('R3252', '22 kΩ 1 %', 'do doboru (O-063)', '0603', 'Dolny rezystor dzielnika odczytu impulsu (ECU-IGN-024)')

    # ======================= ścieżka 2 (lewa) i ścieżka 1 (prawa) =======================
    out2 = sciezka(a, 0, 20, 2, 'U3202', 3221, 'Q3221', 'KILL_OK2', '', 'KILL_CMP_FB', '', 'C3222')
    out1 = sciezka(a, 40, 20, 1, 'U3201', 3201, 'Q3201', 'KILL_EN1', '', 'THRESH_FB', '', 'C3202')
    # ścieżka 1: wyjście KILL_EN1 → etykieta (w dół) i odczyt zwrotny
    x1, y1 = out1
    a.kreska([(x1, y1), (x1, 17.0)], 'KILL_EN1')
    a.kropka((x1, 17.0), 'KILL_EN1')
    a.kreska([(x1, 17.0), (x1 - 1.5, 17.0)], 'KILL_EN1')
    a.zewnetrzna((x1 - 1.5, 17.0), 'KILL_EN1', '3.1 · 3.4 · 5.2 · 9.1', 'left')
    a.dwojnik('R', 'R3213', (x1, 17.0), (x1, 13.5), 'KILL_EN1', 'THRESH_FB', '1,0 kΩ', strona='right')
    a.kreska([(x1, 13.5), (x1 - 1.5, 13.5)], 'THRESH_FB')
    a.zewnetrzna((x1 - 1.5, 13.5), 'THRESH_FB', '2.2 PE6 (5)', 'left')
    # ścieżka 2: wyjście KILL_OK2 → w dół do bramki AND, etykieta i odczyt zwrotny
    x2, y2 = out2
    yk = 17.0
    a.kreska([(x2, y2), (x2, yk)], 'KILL_OK2')
    a.kropka((x2, yk), 'KILL_OK2')
    a.kreska([(x2, yk), (x2 - 1.5, yk)], 'KILL_OK2')
    a.zewnetrzna((x2 - 1.5, yk), 'KILL_OK2', '5.2 · 9.1', 'left')

    # ======================= bramka AND =======================
    A1 = a.ic('U3241', 'AHCT1G08', (12, 7), (5, 4), [('1', 'A', 'L'), ('2', 'B', 'L'), ('4', 'Y', 'R'), ('5', 'VCC', 'T'), ('3', 'GND', 'B')],
              odstep={'L': 2.0, 'R': 2.0, 'T': 2.0, 'B': 2.0})
    A2 = a.ic('U3242', 'AHCT1G08', (27, 7), (5, 4), [('1', 'A', 'L'), ('2', 'B', 'L'), ('4', 'Y', 'R'), ('5', 'VCC', 'T'), ('3', 'GND', 'B')],
              odstep={'L': 2.0, 'R': 2.0, 'T': 2.0, 'B': 2.0})
    for U, P, c in (('U3241', A1, 'C3241'), ('U3242', A2, 'C3242')):
        v = P['5']; a.pin(U, '5', 'VDD5', v); a.kreska([v, (v[0], v[1] + 2.4)], 'VDD5'); a.zasilanie((v[0], v[1] + 2.4), 'VDD5')
        g = P['3']; a.pin(U, '3', 'GND', g); a.kreska([g, (g[0], g[1] - 0.6)], 'GND'); a.masa((g[0], g[1] - 0.6))
        a.kropka((v[0], v[1] + 1.0), 'VDD5')
        a.dwojnik('C', c, (v[0], v[1] + 1.0), (v[0] + 2.4, v[1] + 1.0), 'VDD5', 'GND', '100 nF')
        a.masa((v[0] + 2.4, v[1] + 1.0))
    # KILL_OK2 → U3241.A z rezystorem ściągającym
    pa = A1['1']; a.pin('U3241', '1', 'KILL_OK2', pa)
    a.kreska([(x2, yk), (x2, 15.5), (7.5, 15.5), (7.5, 13.0), (7.5, pa[1]), pa], 'KILL_OK2')
    a.kropka((7.5, 13.0), 'KILL_OK2')
    a.dwojnik('R', 'R3241', (7.5, 13.0), (4.0, 13.0), 'KILL_OK2', 'GND', '100 kΩ')
    a.masa((4.0, 13.0))
    # odczyt zwrotny ścieżki 2
    a.kropka((x2, 19.5), 'KILL_OK2')
    a.dwojnik('R', 'R3233', (x2, 19.5), (x2 + 4, 19.5), 'KILL_OK2', 'KILL_CMP_FB', '1,0 kΩ')
    a.zewnetrzna((x2 + 4, 19.5), 'KILL_CMP_FB', '2.2 PD15 (62)', 'right')
    # ENDRV → U3241.B
    pb = A1['2']; a.pin('U3241', '2', 'ENDRV', pb)
    a.zewnetrzna((5.5, pb[1]), 'ENDRV', '1.2', 'left')
    a.kreska([(5.5, pb[1]), pb], 'ENDRV')
    a.kropka((6.0, pb[1]), 'ENDRV')
    a.dwojnik('R', 'R3242', (6.0, pb[1]), (6.0, pb[1] - 3.0), 'ENDRV', 'GND', '100 kΩ', strona='left')
    a.masa((6.0, pb[1] - 3.0))
    # U3241.Y → U3242.A
    py = A1['4']; a.pin('U3241', '4', 'EN_IGN', py)
    qa = A2['1']; a.pin('U3242', '1', 'EN_IGN', qa)
    a.kreska([py, (23.0, py[1]), (23.0, qa[1]), qa], 'EN_IGN')
    a.kropka((20.5, py[1]), 'EN_IGN')
    a.kreska([(20.5, py[1]), (20.5, 12.5), (21.0, 12.5)], 'EN_IGN')
    a.zewnetrzna((21.0, 12.5), 'EN_IGN', '3.4', 'right')
    # IGN_GATE_CMD → U3242.B
    qb = A2['2']; a.pin('U3242', '2', 'IGN_GATE_CMD', qb)
    a.zewnetrzna((21.0, 3.6), 'IGN_GATE_CMD', '2.2 PC8 (67)', 'left')
    a.kreska([(21.0, 3.6), (25.0, 3.6), (25.0, qb[1]), qb], 'IGN_GATE_CMD')
    a.kropka((25.0, 3.6), 'IGN_GATE_CMD')
    a.dwojnik('R', 'R3243', (25.0, 3.6), (25.0, 1.0), 'IGN_GATE_CMD', 'GND', '100 kΩ', strona='right')
    a.masa((25.0, 1.0))

    # ======================= klucz impulsu =======================
    qy = A2['4']; a.pin('U3242', '4', 'GATE_LOGIC', qy)
    a.dwojnik('R', 'R3244', qy, (37, qy[1]), 'GATE_LOGIC', 'GATE_QB', '4,7 kΩ')
    a.kreska([(37, qy[1]), (40.0, qy[1])], 'GATE_QB')
    a.kropka((38.0, qy[1]), 'GATE_QB')
    a.dwojnik('R', 'R3245', (38.0, qy[1]), (38.0, qy[1] - 3.5), 'GATE_QB', 'GND', '47 kΩ', strona='left')
    a.masa((38.0, qy[1] - 3.5))
    c2, e2 = a.bjt_npn('Q3242', (40.0, qy[1]), 'GATE_QB', 'GATE_PB', 'GND', 'BC847B-Q')
    a.kreska([e2, (e2[0], e2[1] - 1.0)], 'GND'); a.masa((e2[0], e2[1] - 1.0))
    ypb = 14.5
    a.kreska([c2, (c2[0], ypb - 3.5)], 'GATE_PB')
    a.dwojnik('R', 'R3246', (c2[0], ypb - 3.5), (c2[0], ypb), 'GATE_PB', 'GATE_PBB', '390 Ω', strona='left')
    a.kreska([(c2[0], ypb), (44.0, ypb)], 'GATE_PBB')
    eP, cP = a.bjt_pnp('Q3241', (44.0, ypb), 'GATE_PBB', 'GATE_P', 'VDD5_IGN', 'BC807-40Q')
    # zbiornik VDD5_IGN
    yz = 17.5
    a.kreska([eP, (eP[0], yz)], 'VDD5_IGN')
    a.kropka((eP[0], yz), 'VDD5_IGN')
    a.dwojnik('R', 'R3250', (38.5, yz), (eP[0], yz), 'VDD5', 'VDD5_IGN', '100 Ω')
    a.zasilanie((38.5, yz), 'VDD5')
    a.kreska([(eP[0], yz), (51.5, yz)], 'VDD5_IGN')
    for xx, ref, opis in ((48.5, 'C3244', '22 µF'), (51.5, 'C3245', '100 nF')):
        a.kropka((xx, yz), 'VDD5_IGN') if xx < 52 else None
        a.dwojnik('C', ref, (xx, yz), (xx, yz - 2.5), 'VDD5_IGN', 'GND', opis, strona='right')
        a.masa((xx, yz - 2.5))
    a.kropka((42.5, ypb), 'GATE_PBB')
    a.kreska([(42.5, ypb), (42.5, yz - 1.5)], 'GATE_PBB')
    a.dwojnik('R', 'R3247', (42.5, yz - 1.5), (eP[0], yz - 1.5), 'GATE_PBB', 'VDD5_IGN', '4,7 kΩ')
    a.kropka((eP[0], yz - 1.5), 'VDD5_IGN')
    # kolektor → C3243 → R3249 → IGN_GATE
    yg = 4.5
    a.kreska([cP, (cP[0], yg)], 'GATE_P')
    a.kropka((cP[0], yg), 'GATE_P')
    a.dwojnik('C', 'C3243', (cP[0], yg), (cP[0] + 5, yg), 'GATE_P', 'GATE_C', '1 µF')
    a.kropka((cP[0] + 7, yg), 'GATE_C')
    a.kreska([(cP[0] + 5, yg), (cP[0] + 8, yg)], 'GATE_C')
    a.dwojnik('R', 'R3249', (cP[0] + 8, yg), (cP[0] + 12, yg), 'GATE_C', 'IGN_GATE', '8,2 Ω')
    a.zewnetrzna((cP[0] + 12, yg), 'IGN_GATE', '3.1 bramka TN3050H (R_GK 150 Ω przy tyrystorze)', 'right')
    a.dwojnik('Dsi', 'D3241', (cP[0] + 7, yg - 3.0), (cP[0] + 7, yg), 'GND', 'GATE_C', 'BAS16-Q', strona='right', piny=('A', 'K'))
    a.masa((cP[0] + 7, yg - 3.0))
    a.dwojnik('R', 'R3248', (cP[0], yg), (cP[0], yg - 3.0), 'GATE_P', 'GND', '470 Ω', strona='left')
    a.masa((cP[0], yg - 3.0))
    # odczyt impulsu → IGN_FIRE_CAP
    ys = 9.5
    a.kropka((cP[0], ys), 'GATE_P')
    a.dwojnik('R', 'R3251', (cP[0], ys), (cP[0] + 4, ys), 'GATE_P', 'IGN_FIRE_CAP', '10 kΩ')
    a.kreska([(cP[0] + 4, ys), (cP[0] + 16, ys)], 'IGN_FIRE_CAP')
    a.kropka((cP[0] + 14, ys), 'IGN_FIRE_CAP')
    a.dwojnik('R', 'R3252', (cP[0] + 14, ys), (cP[0] + 14, ys - 3.0), 'IGN_FIRE_CAP', 'GND', '22 kΩ', strona='left')
    a.masa((cP[0] + 14, ys - 3.0))
    a.zewnetrzna((cP[0] + 16, ys), 'IGN_FIRE_CAP', '2.2 PB7 (94)', 'right')
    a.tekst((58, 2.0), 'Impuls bramki: 0,29–0,51 A, τ 10–13 µs (bramka_tyrystora.py)', fontsize=6.5, color='#b45309')
    a.tekst((58, 0.8), 'Wyjście AND zawieszone w stanie wysokim → najwyżej 1 iskra (ECU-IGN-005)', fontsize=6.5, color='#b45309')

    E('R3213', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603', 'Szeregowo do PE6 — odczyt zwrotny ścieżki 1 (ECU-SAF-021, -024)')
    E('R3233', '1,0 kΩ 1 %', 'do doboru (O-063)', '0603', 'Szeregowo do PD15 — odczyt zwrotny ścieżki 2 (ECU-SAF-021, -024)')

    a.uwagi += [
        'Ścieżka 1 (TLV1822-Q1) i 2 (LM2903B-Q1): każda ma własny dzielnik wejściowy, własne dzielniki progów i własny komparator — usterka jednego elementu nie zmienia drugiej ścieżki. '
        'RUN = KILL_IN między progami (15 % i 62 % VDD5, kill_okno.py / kill_progi.py). Komparator dolny w stanie wysokiej impedancji (poniżej progu, POR, brak zasilania układu) załącza tranzystor → STOP. Utrata całej szyny VDD5: wyjścia ścieżek RUN, ale bramki AND i impuls bramki bez zasilania — brak iskry (B.1.3).',
        'Przetarcie przewodu kill do akumulatora: S do 17,5 V — LM2903B-Q1 (wejścia do 36 V) daje STOP; TLV1822-Q1 poza zakresem wejść (klamra miękka ≤ 0,22 mA) — wynik nieokreślony, odcina ścieżka 2 (B.1.3).',
        'Kolejność bramek AND: najpierw sygnały wolnozmienne (KILL_OK2, ENDRV — podciągnięcia 2,2 kΩ i 4,5 kΩ PMIC), potem impuls. Zbocze ENDRV z podciągnięcia PMIC może przekraczać 20 ns/V — sprawdzić oscyloskopem na prototypie.',
        'IGN_GATE prowadzić krótko do bramki tyrystora na arkuszu 3.1; R_GK 150 Ω tuż przy tyrystorze. Masa impulsu bramki wraca do katody tyrystora — wspólny punkt masy mocy (arkusz 3.1).',
        'Wyjścia ścieżek podciągnięte do VDD3_3 (R3212, R3232), nie do VDD5: odczyt zwrotny PE6/PD15 nie przekroczy zasilania procesora (O-073), '
        'utrata VDD3_3 daje STOP, bramka AHCT przyjmuje 3,3 V (VIH 2,0 V). Komparatory (otwarty dren/kolektor) — wyjście niezależne od szyny zasilania układu.',
        'Kondensatory odsprzęgające C3202, C3222, C3241, C3242 — na płytce bezpośrednio przy nóżkach zasilania i masy swojego układu.',
        'B/C (od 6.12.2026): EN_IGN i IGN_GATE_CMD sterują stopniem TCI (arkusz 3.4); U3241, C3241, R3241–R3243 i R3252 obsadzone, '
        'U3242, C3242–C3245, Q3241, Q3242, D3241, R3244–R3251 nieobsadzone (impuls bramki tyrystora tylko w A).',
        'Zbiornik VDD5_IGN (C3244) za R3250 nie wlicza się do pojemności szyny VDD5 (≤ 5 µF, karta PMIC 4.5) — sprawdzić stabilność VDD5 na prototypie (Z44).',
    ]
    U = a.uzasadnij
    for u, nazwa in (('U3201', 'ścieżki 1'), ('U3202', 'ścieżki 2')):
        U(u, '2', f'IN1− komparatora dolnego {nazwa} ← S (KILL_IN × 0,5).')
        U(u, '3', f'IN1+ komparatora dolnego ← L (0,0746 × VDD5) z histerezą.')
        U(u, '6', 'IN2− komparatora górnego ← S.')
        U(u, '5', 'IN2+ komparatora górnego ← H (0,309 × VDD5) z histerezą.')
        U(u, '1', 'OUT1 (otwarty kolektor/dren): niskie, gdy S > L; wysoka impedancja poniżej progu → tranzystor odwracający → STOP.')
        U(u, '7', 'OUT2: niskie, gdy S > H (przerwa przewodu) — bezpośrednio na węźle wyjścia ścieżki.')
        U(u, '8', 'Zasilanie VDD5 (ECU-SAF-016a).')
        U(u, '4', 'Masa.')
    for u in ('U3241', 'U3242'):
        U(u, '5', 'VDD5.'); U(u, '3', 'Masa.')
    U('U3241', '1', 'KILL_OK2 (ścieżka 2) — zezwolenie, z rezystorem ściągającym.')
    U('U3241', '2', 'ENDRV z PMIC — zezwolenie niezależne od procesora, z rezystorem ściągającym.')
    U('U3241', '4', 'EN_IGN = KILL_OK2 × ENDRV.')
    U('U3242', '1', 'EN_IGN.')
    U('U3242', '2', 'IGN_GATE_CMD z HRTIM (PC8), z rezystorem ściągającym.')
    U('U3242', '4', 'Impuls do klucza bramki.')
    for q, t in (('Q3201', 'ścieżki 1'), ('Q3221', 'ścieżki 2')):
        U(q, 'B', f'Z wyjścia komparatora dolnego {t} przez 47 kΩ.'); U(q, 'C', 'Węzeł wyjścia ścieżki.'); U(q, 'E', 'Masa.')
    U('Q3242', 'B', 'Z wyjścia U3242 przez 4,7 kΩ.'); U('Q3242', 'C', 'Baza Q3241 przez 390 Ω.'); U('Q3242', 'E', 'Masa.')
    U('Q3241', 'B', 'Sterowanie z Q3242; 4,7 kΩ do emitera.'); U('Q3241', 'E', 'Zbiornik VDD5_IGN.'); U('Q3241', 'C', 'Impuls przez C3243 do bramki.')
    for s, t in [('KILL_IN', 'Węzeł kill switcha po filtrze (arkusz 4.3).'), ('ENDRV', 'Zezwolenie PMIC (arkusz 1.2).'),
                 ('KILL_EN1', 'Wyjście ścieżki 1: wysoki = RUN (klucz uzwojenia wzbudzającego 3.1, klucz masy rozrusznika 5.2, dioda 9.1).'),
                 ('KILL_OK2', 'Wyjście ścieżki 2: wysoki = RUN (bramka AND, PROFET rozrusznika 5.2, EN TLE9104 5.5, dioda 9.1).'),
                 ('THRESH_FB', 'Odczyt zwrotny ścieżki 1 (PE6).'), ('KILL_CMP_FB', 'Odczyt zwrotny ścieżki 2 (PD15).'),
                 ('EN_IGN', 'Zezwolenie zapłonu = KILL_OK2 × ENDRV.'), ('IGN_GATE_CMD', 'Impuls z HRTIM (PC8).'),
                 ('GATE_LOGIC', 'Wyjście U3242.'), ('GATE_QB', 'Baza Q3242.'), ('GATE_PB', 'Kolektor Q3242.'), ('GATE_PBB', 'Baza Q3241.'),
                 ('GATE_P', 'Kolektor Q3241 — impuls przed sprzężeniem.'), ('GATE_C', 'Po kondensatorze sprzęgającym.'),
                 ('IGN_GATE', 'Bramka tyrystora (arkusz 3.1).'), ('IGN_FIRE_CAP', 'Odczyt rzeczywistego impulsu (PB7, HRTIM EEV3).'),
                 ('VDD5_IGN', 'Zbiornik impulsu bramki za R3250.'), ('VDD5', 'Szyna 5 V PMIC.'), ('VDD3_3', 'Szyna 3,3 V PMIC.'), ('GND', 'Masa.')]:
        a.uzasadnij_siec(s, t)
    for p in (1, 2):
        for s, t in [(f'KILL_S{p}', 'KILL_IN × 0,5.'), (f'KILL_L{p}', 'Odniesienie progu dolnego.'), (f'KILL_H{p}', 'Odniesienie progu górnego.'),
                     (f'KILL_A{p}', 'Wyjście komparatora dolnego.'), (f'KILL_QB{p}', 'Baza tranzystora odwracającego.')]:
            a.uzasadnij_siec(s, t)
    return a
