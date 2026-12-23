#!/usr/bin/env python3
"""Domena podtrzymywana ECU — ogniwo CR2032 w gnieździe (arkusz schematu 1.3).

Układ (decyzja Pawła 29.11.2026, zastępuje stabilizator TPS7B8133 + superkondensator z O-066):
  ogniwo CR2032 (−40…+85 °C lub szerzej) w gnieździe ─ dioda SBAS116L ─ R 1 kΩ ─┬─ VBAT procesora (pin 6)
                                                                               ├─ 10 µF (podtrzymanie przy drganiach styku)
                                                                               └─ 100 nF przy pinie
Ogniwo NIE jest ładowane: dioda blokuje prąd do ogniwa (wstrzykiwanie z VDD przy starcie — ST AN5093 2.1.3),
rezystor ogranicza prąd przy zwartej diodzie, firmware nigdy nie włącza ładowania VBAT (PWR_CR4.VBE = 0).

Liczy: czas pracy ogniwa (typowo i najgorzej), napięcie na pinie VBAT na początku i na końcu pracy ogniwa,
czas podtrzymania przez kondensator przy przerwie styku gniazda, prąd przy włożeniu ogniwa, zmianę bilansu
uśpienia 12 V. Punkt odniesienia: +25 °C (ECU-PWR-001). Kod wyjścia 1, gdy któreś kryterium nie jest spełnione.
"""
import sys

ROK_H = 8766.0

# --- Ogniwo: Murata CR2032W (XII 2019) / Panasonic CR2032A (2024, stan II 2026) -------------------
POJ_MAH = 210.0                 # mAh — do 2,0 V, 20 °C (obie karty)
SAMOROZL = 0.01                 # 1/rok — < 1 % pojemności rocznie w temperaturze pokojowej (Murata, strona serii CR)
UZYTECZNE = 0.80                # ZAŁOŻENIE: część pojemności powyżej napięcia końcowego ogniwa 2,45 V
                                # (dioda zabiera do 0,9 V) — płaska charakterystyka Li-MnO2; do potwierdzenia pomiarem
V_OGN_NOM, V_OGN_KON = 3.0, 2.45   # V — nominalne (karty); końcowe wynikające z VBAT min + VF maks.

# --- Dioda onsemi SBAS116LT1G (BAS116LT1/D: VF ≤ 0,9 V przy 1 mA; IR ≤ 5 nA przy 75 V, ≤ 80 nA przy 150 °C) ---
VF_MAX = 0.90                   # V przy 1 mA, 25 °C — górne ograniczenie także dla prądów µA
VF_TYP = 0.35                   # V — szacunek przy µA (25 °C); tylko do wartości typowych

# --- STM32G474: domena VBAT (ST DS12712 Rev 1 — STM32G473, ta sama struktura; tab. 17, 37) ---------
VBAT_MIN, VBAT_MAX = 1.55, 3.6
I_VBAT_TYP = 0.525e-6           # A — RTC + LSE kwarc, 3 V, 25 °C (typ.; maks. karta nie podaje)
I_VBAT_PRZYDZIAL = 3.0e-6       # A — przydział (produkt.md 6.1)

# --- Elementy węzła -------------------------------------------------------------------------------
R_SZER = 1000.0                 # Ω
C_PODTRZ, TOL_C = 10e-6, 0.20   # F — Murata GCJ32EC71H106KA01L (jak C1102; karta: IR ≥ 500 Ω·F = 50 MΩ), 50 V: przy 3 V spadek od napięcia pomijalny
IR_C = 50e6                     # Ω — Murata GCJ32EC71H106KA01-02B: IR ≥ 500 Ω·F → 50 MΩ przy 10 µF
VDD = 3.3

# --- Bilans uśpienia 12 V (produkt.md 6.1) ----------------------------------------------------------
BILANS_PRZED = 143.5            # µA
ZNIKA = [('stabilizator TPS7B8133', 4.5), ('domena VBAT z akumulatora', 3.0), ('upływ superkondensatora', 5.0)]
LIMIT_USP = 150.0

# --- Kryteria ---------------------------------------------------------------------------------------
ZYCIE_MIN_LAT = 5.0             # lata, najgorszy przypadek (propozycja do ECU-PWR-012)
PRZERWA_MIN_S = 1.0             # s — przerwa styku gniazda pokryta kondensatorem (z dużym zapasem wobec drgań µs–ms)


# --- Ostrzeżenie o słabym ogniwie (decyzja Pawła 29.11.2026: względne 85 %, K1; ECU-PWR-014, DTC-SYS-19) ----------
# Pomiar: ADC, kanał wewnętrzny VBAT/3; mostek 39 kΩ włączany tylko na pomiar; błąd ilorazu ±10 % (ST DS12712 tab. 77).
# Przy obecnym VDD domena jest na VDD, więc przez D1301 płynie tylko upływ rzędu nA (C1302, C1303) — odczyt = ogniwo − VF(nA).
# Mostek pobiera ≤ 3 V / 39 kΩ = 77 µA przez ≥ 12 µs; C1302 10 µF obniża węzeł o ok. 0,1 mV na próbkę — pomijalne.
PROG_WZGL, PROG_KAS, PROG_BEZWZGL = 0.85, 0.90, 1.9   # decyzja Pawła; podłoga bezwzględna 1,9 V odczytu
ER = 0.10
VF_NA = (0.10, 0.30)            # ZAŁOŻENIE Z36: VF diody przy prądzie nA, 25 °C (karta podaje tylko 1 mA)
TK_VF, TK_VF_BLAD = -0.002, 0.0005  # V/K — ZAŁOŻENIE Z36; firmware kompensuje −2 mV/K czujnikiem temperatury MCU
V_OGN_SWIEZE = (3.00, 3.25)     # ZAŁOŻENIE Z36: napięcie świeżego ogniwa przy µA (plateau … pierwsze tygodnie)
V_OGN_ZIMNO = 0.05              # ZAŁOŻENIE Z36: obniżenie napięcia ogniwa przy −40 °C i µA
T_MIN, T_MAX, T_REF = -40.0, 68.0, 25.0
VF_UTRATA_ZIMNO = 0.60          # V — VF przy µA w −40 °C (uśpienie): utrata domeny przy ogniwie VBAT_MIN + VF


def ostrzezenie():
    ok = True
    print('\n  ostrzeżenie o słabym ogniwie (odczyt VBAT/3 skompensowany temperaturowo, odniesienie = pierwszy pomiar po włożeniu):')
    # 1. fałszywe ostrzeżenie: odniesienie ze świeżego ogniwa (najwyższe), później plateau na mrozie, najgorszy błąd kompensacji
    dT = T_REF - T_MIN
    najgorszy = min((V_OGN_SWIEZE[0] - V_OGN_ZIMNO - vf - TK_VF_BLAD * dT) / (V_OGN_SWIEZE[1] - vf) for vf in VF_NA)
    print(f'    świeże ogniwo, odniesienie przy {V_OGN_SWIEZE[1]} V, pomiar w {T_MIN:.0f} °C przy {V_OGN_SWIEZE[0]} V: '
          f'iloraz ≥ {najgorszy:.3f} (próg {PROG_WZGL})')
    if najgorszy <= PROG_WZGL:
        print('    ✗ ryzyko fałszywego ostrzeżenia'); ok = False
    bez_komp = min((V_OGN_SWIEZE[0] - V_OGN_ZIMNO - vf - abs(TK_VF) * dT) / (V_OGN_SWIEZE[1] - vf) for vf in VF_NA)
    print(f'    (bez kompensacji temperatury iloraz spadłby do {bez_komp:.3f} — dlatego kompensacja jest obowiązkowa)')
    odczyt_min = (1 - ER) * (V_OGN_SWIEZE[0] - V_OGN_ZIMNO - VF_NA[1] - abs(TK_VF) * dT)
    print(f'    podłoga bezwzględna {PROG_BEZWZGL} V: najniższy odczyt świeżego ogniwa {odczyt_min:.2f} V')
    if odczyt_min <= PROG_BEZWZGL:
        print('    ✗ podłoga bezwzględna daje fałszywe ostrzeżenie'); ok = False
    # 2. przy jakim napięciu ogniwa zapala się ostrzeżenie (25 °C)
    zap = [PROG_WZGL * (vr - vf) + vf for vr in V_OGN_SWIEZE for vf in VF_NA]
    utrata = VBAT_MIN + VF_UTRATA_ZIMNO
    print(f'    ostrzeżenie zapala się przy ogniwie {min(zap):.2f}…{max(zap):.2f} V; '
          f'utrata domeny w uśpieniu przy ogniwie ok. {VBAT_MIN + VF_TYP:.2f} V (25 °C) … {utrata:.2f} V (−40 °C)')
    if min(zap) <= utrata:
        print('    ✗ ostrzeżenie nie wyprzedza utraty domeny'); ok = False
    return ok


def zycie_lat(i_a):
    zuzycie = i_a * 1e3 * ROK_H + SAMOROZL * POJ_MAH        # mAh/rok
    return POJ_MAH * UZYTECZNE / zuzycie


def main():
    ok = True
    i_c = V_OGN_NOM / IR_C
    i_typ, i_zle = I_VBAT_TYP + i_c, I_VBAT_PRZYDZIAL + i_c
    print('Domena podtrzymywana — ogniwo CR2032 (arkusz 1.3, +25 °C)')

    z_typ, z_zle = zycie_lat(i_typ), zycie_lat(i_zle)
    print(f'  czas pracy ogniwa: typowo {z_typ:.0f} lat (obliczenie; trwałości kalendarzowej karty nie podają), '
          f'najgorzej {z_zle:.1f} roku przy przydziale {I_VBAT_PRZYDZIAL*1e6:.0f} µA')
    if z_zle < ZYCIE_MIN_LAT:
        print(f'  ✗ najgorzej {z_zle:.1f} roku < {ZYCIE_MIN_LAT} lat'); ok = False
    else:
        print(f'  ✓ najgorzej ≥ {ZYCIE_MIN_LAT:.0f} lat')

    v_start_zle, v_start_typ = V_OGN_NOM - VF_MAX, V_OGN_NOM - VF_TYP
    v_kon = V_OGN_KON - VF_MAX
    print(f'  VBAT przy ogniwie 3,0 V: {v_start_zle:.2f} V (VF maks.) … {v_start_typ:.2f} V (typ.); '
          f'przy ogniwie {V_OGN_KON} V: ≥ {v_kon:.2f} V')
    if v_kon < VBAT_MIN or v_start_typ > VBAT_MAX:
        print('  ✗ VBAT poza 1,55…3,6 V'); ok = False
    else:
        print(f'  ✓ VBAT w zakresie {VBAT_MIN}…{VBAT_MAX} V (DS12712 tab. 17)')

    c_min = C_PODTRZ * (1 - TOL_C)
    t_zle = c_min * (v_start_zle - VBAT_MIN) / i_zle
    t_typ = C_PODTRZ * (v_start_typ - VBAT_MIN) / i_typ
    print(f'  przerwa styku gniazda pokryta kondensatorem: najgorzej {t_zle:.1f} s, typowo {t_typ:.0f} s')
    if t_zle < PRZERWA_MIN_S:
        print(f'  ✗ < {PRZERWA_MIN_S} s'); ok = False

    print(f'  włożenie ogniwa: prąd ładowania kondensatora ≤ {3.3/R_SZER*1e3:.1f} mA (ogranicza R)')
    print(f'  zwarta dioda + wstrzykiwanie z VDD: prąd do ogniwa ≤ {(VDD - (V_OGN_NOM - 0.1))/R_SZER*1e3:.1f} mA '
          '(chwilowo przy starcie; dioda sprawna — zero)')
    print(f'  upływ kondensatora 10 µF: {i_c*1e9:.0f} nA')

    ok = ostrzezenie() and ok

    po = BILANS_PRZED - sum(v for _, v in ZNIKA)
    print(f'\n  bilans uśpienia 12 V: {BILANS_PRZED} − ' + ' − '.join(f'{v} ({n})' for n, v in ZNIKA) +
          f' = {po:.1f} µA, zapas {LIMIT_USP - po:.1f} µA')
    print('\nWynik:', 'spełnione' if ok else 'NIESPEŁNIONE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
