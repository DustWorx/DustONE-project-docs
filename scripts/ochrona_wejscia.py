#!/usr/bin/env python3
"""Ochrona wejścia 12 V ECU — symulacja impulsów i bilans spadków (arkusz schematu 1.1).

Układ (produkt.md 4.1, 4.4, 13.1):
  B+ ─ złącze ─ węzeł A: TVS dwukierunkowy + gałąź mocy (PROFET-y)
                węzeł A ─ dioda Schottky'ego ─ PTC ─ R_S ─ węzeł C: C_BULK, PMIC VBATP,
                TJA1043 BAT (gałąź logiki)

Sprawdza wymagania SYS-ENV-008 (−14 V), SYS-ENV-009 (≤ 50 V przez ≤ 2 półokresy uzwojenia
ładującego — pomiar i decyzja Pawła 2.12.2026), SYS-ENV-002 (18 V ciągle bez przewodzenia TVS), SYS-ENV-010
(ISO 7637-2: impulsy 1, 2a, 3a, 3b) i rozruch od 7 V (ECU-IGN-021, SYS-ENV-002).
Kod wyjścia 1, gdy któreś kryterium nie jest spełnione.

Wartości elementów — z kart producentów (źródła przy stałych). Model TVS: liniowa
rezystancja dynamiczna od VBR do VC przy Ipp (pesymistyczny dla napięcia ograniczania).
"""
import math, sys

# --- TVS: SMCJ22CA (AEC-Q101: Diodes SMCJ22CAQ-13-F) — od rew. F, decyzja Pawła 2.12.2026 ---------
# Poprzednio SMCJ33CA (VBR 36,7–40,6 V, VC 53,3 V / 28,2 A): przy źródle 45–49 V trzymał wejście
# na 41–49 V — ponad 40 V VBATP PMIC i ponad 35 V przepięcia ograniczonego PROFET-ów. Rozważony
# SMCJ24CA (VBR 26,7–29,5 V, VC 38,9 V / 38,6 A): wejście 36,4 V w przypadku projektowym — ponad 35 V.
VBR_MIN, VBR_MAX = 24.4, 27.0      # V przy IT = 1 mA (Diodes SMCJ22CAQ: VRWM 22 V, VBR 24,4–27,0 V)
VC_IPP, IPP = 35.5, 42.2           # V przy Ipp, A — impuls 10/1000 µs (Diodes SMCJ22CAQ-13-F, DigiKey: 35,5 V / 42,2 A)
P_10_1000 = 1500.0                 # W, 10/1000 µs (karta)
ALFA_VBR = 0.001                   # 1/K — αT typ. 0,1 %/K: VBR(TJ) = VBR(25 °C)·(1 + αT·(TJ − 25)) (Littelfuse, strona serii SMBJ/SMCJ)
E_10_1000 = P_10_1000 * 1e-3 / math.log(2)   # J — energia impulsu 10/1000 µs (całka wykładnicza)

# --- Dioda Schottky'ego 100 V: Nexperia PMEG100T20ELP-Q (karta 19.07.2024, tab. 7) ---
# VF maks. 25 °C: 0,49 V / 0,1 A; 0,58 V / 0,5 A; 0,66 V / 1 A; 0,80 V / 2 A → dopasowanie VF0 + RD·I
VF0_25, RD = 0.47, 0.165
VF_ZIMNO_MAX = 0.80                # V — VF maks. przy 2 A i −40 °C (tab. 7); przy mniejszym prądzie VF jest mniejsze (monotoniczność) → górne ograniczenie dla rozruchu
VRRM, IFSM = 100.0, 70.0           # V; A (8,3 ms półsinus) — tab. 5

# --- Element nadprądowy gałęzi logiki (wybór: argument wiersza poleceń) ------------
# PTC 60 V AEC-Q200: Bourns MF-SM050-2 (do 23.12.2026 MF-SM050/60-2, te same parametry) — Ihold 0,5 A, Rmin 0,35 Ω, R1max 1,4 Ω (karta / DigiKey)
# Bezpiecznik AEC-Q200: Littelfuse 0483002 (seria 483A) — 2 A, 75 V DC, 0,073 Ω, I²t topienia 1,42 A²s
ELEMENTY = {'ptc': ('PTC MF-SM050-2', 0.35, 1.40, None),
            'bezp': ('bezpiecznik 0483002', 0.05, 0.10, 1.42)}
WYBOR = sys.argv[1] if len(sys.argv) > 1 else 'ptc'   # decyzja Pawła 28.11.2026: PTC + dioda Schottky'ego
NAZWA_EL, R_PTC_MIN, R_PTC_MAX, I2T_TOP = ELEMENTY[WYBOR]

# --- Parametry projektu (do wyboru tym skryptem) -----------------------------------
R_S = 1.0  # Ω — rezystor impulsowy szeregowy
C_BULK = 4 * 10e-6 * 0.6           # F — 4 × 10 µF 50 V X7S 1210 (Murata GCJ32EC71H106KA01L, AEC-Q200, od 23.12.2026; 4 szt. od 22.12.2026, wcześniej 6), ok. 60 % przy 14 V; wrażliwość: 50 %
C_A = 4 * (100e-9 + 47e-9) + 1e-6  # F — kondensatory PROFET (CVS, CVSGND ×4) + 1 µF przy złączu
P_LOGIKA = 1.4                     # W — logika ECU (produkt.md 9.1: ~1,3 W) + zapas
I_LOGIKA_MIN = 0.02                # A — minimum (PMIC w resecie)

# --- PROFET+2 (BTS7008-2EPA): klamra VS 35/38/44 V, RGND 47 Ω, ×4 -------------------
PROFET_N, PROFET_VCL, PROFET_RGND = 4, 35.0, 47.0

# --- Granice ------------------------------------------------------------------------
PMIC_OV_MIN = 34.7                 # V — VBATP > 34,7–36,7 V → RESET (karta PMIC, produkt.md 4.5)
PMIC_ABS = 40.0                    # V — maks. bezwzględne VBATP; TPS7B81 40 V zalecane
PMIC_START = 5.8                   # V — praca pełna od 5,8 V przy starcie (produkt.md 4.5)
PMIC_PRACA = 4.5                   # V — po starcie 3,3 V w regulacji do VBATP 4,5 V (karta R1.3)
# Pobór najgorszy z bilans_szyn.py (23.12.2026, wszystkie maksima naraz) + 5 mA bramka Q3103 i dzielniki: przy 14 / 12 V i poniżej 7 V [A]
I_MAKS = {'A': (0.208, 0.240, 0.357), 'B/C': (0.252, 0.287, 0.418)}
# Prąd trzymania MF-SM050 [A] w funkcji temperatury otoczenia elementu — karta Bourns MF-SM, „Thermal Derating Chart”
IHOLD = [(23, 0.50), (40, 0.42), (50, 0.38), (60, 0.33), (70, 0.29), (85, 0.23)]
UA = 13.5                          # V — napięcie pracy w próbach ISO 7637-2


def i_tvs(v, vbr, rdyn):
    a = abs(v)
    return math.copysign(max(0.0, a - vbr) / rdyn, v) if a > vbr else 0.0


def i_load(vc):
    return max(I_LOGIKA_MIN, P_LOGIKA / max(vc, 4.5)) if vc > 4.5 else I_LOGIKA_MIN


def symuluj(zrodlo, ri, t_end, dt, vbr, rptc, vf0=VF0_25, va0=UA, vc0=None, prostownik=False):
    """zrodlo(t) -> V; ri — rezystancja źródła; prostownik — prąd źródła tylko dodatni
    (uzwojenie ładujące przez mostek regulatora). Zwraca przebiegi i maksima."""
    rdyn = (VC_IPP - vbr) / IPP
    rser = rptc + R_S + RD
    va = va0
    vc = vc0 if vc0 is not None else va0 - vf0 - rser * i_load(va0)
    w = dict(va_max=va, va_min=va, vc_max=vc, vc_min=vc, e_tvs=0.0, i_tvs_max=0.0,
             i_d_max=0.0, vr_d_max=0.0, e_rs=0.0, i2t=0.0)
    t = 0.0
    while t < t_end:
        vs = zrodlo(t)
        i_s = (vs - va) / ri
        if prostownik:
            i_s = max(0.0, i_s)
        it = i_tvs(va, vbr, rdyn)
        ip = PROFET_N * max(0.0, va - PROFET_VCL) / PROFET_RGND
        idd = max(0.0, (va - vc - vf0) / rser)
        il = i_load(vc)
        va += dt * (i_s - it - ip - idd) / C_A
        vc += dt * (idd - il) / C_BULK
        w['e_tvs'] += abs(it * va) * dt
        w['e_rs'] += idd * idd * R_S * dt
        w['i2t'] += idd * idd * dt
        w['i_tvs_max'] = max(w['i_tvs_max'], abs(it))
        w['i_d_max'] = max(w['i_d_max'], idd)
        w['vr_d_max'] = max(w['vr_d_max'], vc - va)
        for k, v in (('va', va), ('vc', vc)):
            w[k + '_max'] = max(w[k + '_max'], v); w[k + '_min'] = min(w[k + '_min'], v)
        t += dt
    return w


def impuls(us, td, tr, ua=0.0):
    tau = td / math.log(10)            # td — czas opadania do 10 % (ISO 7637-2)
    return lambda t: ua + us * (min(t / tr, 1.0) if t < tr else math.exp(-(t - tr) / tau))


def e_dop(tau):
    """Dopuszczalna energia TVS dla impulsu wykładniczego o stałej tau (skalowanie √t, Wunsch–Bell)."""
    return E_10_1000 * math.sqrt(tau / (1e-3 / math.log(2)))


def main():
    global C_BULK
    ok = True
    def ocen(nazwa, war, opis):
        nonlocal ok
        ok &= war
        print(f'  {"OK " if war else "BŁĄD"} {nazwa}: {opis}')

    print(f'Gałąź logiki: Schottky + {NAZWA_EL} {R_PTC_MIN}–{R_PTC_MAX} Ω + R_S {R_S} Ω, '
          f'C_BULK {C_BULK*1e6:.0f} µF efektywnie; TVS VBR {VBR_MIN}–{VBR_MAX} V')

    print('\nImpuls 2a (+112 V, 2 Ω, 50 µs) — praca bez zakłóceń:')
    naj = None
    c_nom = C_BULK
    for vbr, rptc, c in ((VBR_MAX, R_PTC_MIN, c_nom), (VBR_MIN, R_PTC_MIN, c_nom), (VBR_MAX, R_PTC_MIN, c_nom * 0.5 / 0.6)):
        C_BULK = c
        w = symuluj(impuls(112, 50e-6, 1e-6, UA), 2.0, 400e-6, 5e-9, vbr, rptc)
        naj = w if naj is None else {k: max(naj[k], w[k]) for k in w}
        tau = 50e-6 / math.log(10)
        print(f'  [VBR {vbr} V, {rptc} Ω, C {c*1e6:.0f} µF] A maks. {w["va_max"]:.1f} V, C maks. {w["vc_max"]:.1f} V, '
              f'TVS {w["i_tvs_max"]:.1f} A / {w["e_tvs"]*1e3:.0f} mJ (dop. ~{e_dop(tau)*1e3:.0f} mJ), '
              f'dioda {w["i_d_max"]:.1f} A (IFSM {IFSM:.0f} A), R_S {w["e_rs"]*1e3:.1f} mJ')
    C_BULK = c_nom
    w = naj
    ocen('VBATP < próg przepięcia PMIC', w['vc_max'] < PMIC_OV_MIN - 2.0,
         f'{w["vc_max"]:.1f} V wobec {PMIC_OV_MIN} V (zapas ≥ 2 V)')
    ocen('energia TVS', w['e_tvs'] < 0.5 * e_dop(tau), f'{w["e_tvs"]*1e3:.0f} mJ < 50 % dopuszczalnej')
    ocen('dioda — prąd szczytowy', w['i_d_max'] < IFSM, f'{w["i_d_max"]:.1f} A < IFSM {IFSM:.0f} A (8,3 ms; impuls ~50 µs)')
    if I2T_TOP:
        ocen('bezpiecznik — I²t impulsu', w['i2t'] < 0.2 * I2T_TOP,
             f'{w["i2t"]:.3f} A²s < 20 % I²t topienia ({I2T_TOP} A²s) — zapas na impulsy powtarzalne')
        i0 = UA / (R_S + R_PTC_MIN)
        i2t_wl = i0 * i0 * (R_S + R_PTC_MIN) * C_BULK / 2
        ocen('bezpiecznik — włączenie akumulatora', i2t_wl < 0.2 * I2T_TOP, f'ładowanie C_BULK: {i2t_wl:.4f} A²s')

    print('\nImpuls 3b (+150 V, 50 Ω, 150 ns) i 3a (−220 V):')
    for us in (150, -220):
        w = symuluj(impuls(us, 150e-9, 5e-9, UA), 50.0, 5e-6, 0.2e-9, VBR_MAX, R_PTC_MIN)
        print(f'  {us:+d} V: A {w["va_min"]:.1f}…{w["va_max"]:.1f} V, C maks. {w["vc_max"]:.2f} V, TVS {w["i_tvs_max"]:.1f} A')
        ocen(f'3{"b" if us > 0 else "a"} — VBATP', w['vc_max'] < PMIC_OV_MIN - 2.0, f'{w["vc_max"]:.2f} V')

    print('\nImpuls 1 (−150 V, 10 Ω, 2 ms, akumulator odłączony) — dopuszczalny reset:')
    w = symuluj(impuls(-150, 2e-3, 1e-6), 10.0, 6e-3, 20e-9, VBR_MIN, R_PTC_MAX)
    tau = 2e-3 / math.log(10)
    print(f'  A min. {w["va_min"]:.1f} V, C min. {w["vc_min"]:.1f} V, TVS {w["i_tvs_max"]:.1f} A / {w["e_tvs"]*1e3:.0f} mJ '
          f'(dop. ~{e_dop(tau)*1e3:.0f} mJ), napięcie wsteczne diody {w["vr_d_max"]:.1f} V')
    ocen('energia TVS', w['e_tvs'] < 0.5 * e_dop(tau), f'{w["e_tvs"]*1e3:.0f} mJ < 50 % dopuszczalnej')
    ocen('dioda — napięcie wsteczne', w['vr_d_max'] < 0.8 * VRRM, f'{w["vr_d_max"]:.1f} V < 80 % z {VRRM:.0f} V')

    print('\nSYS-ENV-009: utrata akumulatora przy pracy (poluzowany zacisk), sprawny regulator — przetrwać:')
    print('  Źródło: uzwojenie ładujące przez prostownik pełnookresowy, 2 półokresy sinusoidy, bez akumulatora.')
    print('  Amplitudy z pomiaru 2.12.2026 (5b): 28,3 V / 5290, 37,1 V / 7315 obr/min; 50 V — górna granica przy 9600.')
    print('  4 okresy na obrót. Przypadek projektowy: Ri 0,5 Ω (Z39 — prąd zwarcia źródła ≤ 100 A szczytowo);')
    print('  Ri 0,25 Ω — tylko informacyjnie (prąd zwarcia 200 A, nierealny dla statora ~100 W).')
    przypadki = [(28.3, 5290), (37.1, 7315), (50.0, 9600)]
    naj = dict(va_max=0.0, vc_max=0.0, i_tvs_max=0.0, ep=0.0)
    for ri in (0.5, 0.25):
        projekt = ri == 0.5
        for amp, obr in przypadki:
            f = 4 * obr / 60.0
            th = 0.5 / f                                  # czas półokresu
            zr = (lambda A, F: (lambda t: abs(A * math.sin(2 * math.pi * F * t)) if t < 1.0 / F else 0.0))(amp, f)
            for opis_t, vbr in (('VBR maks. +70 °C', VBR_MAX * (1 + ALFA_VBR * 45)), ('VBR min. −40 °C', VBR_MIN * (1 + ALFA_VBR * -65))):
                w = symuluj(zr, ri, 1.5 / f, 20e-9, vbr, R_PTC_MIN, prostownik=True)
                tau = th / 2                              # zastępcza stała dla półsinusa (skalowanie Wunsch–Bell)
                print(f'  {"" if projekt else "[info] "}{amp:4.1f} V, {obr} obr/min (półokres {th*1e3:.2f} ms), Ri {ri} Ω, {opis_t}: '
                      f'A maks. {w["va_max"]:.1f} V, VBATP maks. {w["vc_max"]:.1f} V, TVS {w["i_tvs_max"]:.1f} A / '
                      f'{w["e_tvs"]*1e3:.0f} mJ na 2 półokresy (dop. ~{e_dop(tau)*1e3:.0f} mJ na półokres)')
                if projekt:
                    naj['va_max'] = max(naj['va_max'], w['va_max']); naj['vc_max'] = max(naj['vc_max'], w['vc_max'])
                    naj['i_tvs_max'] = max(naj['i_tvs_max'], w['i_tvs_max'])
                    naj['ep'] = max(naj['ep'], (w['e_tvs'] / 2) / e_dop(tau))
    ocen('VBATP przy zdarzeniu (Ri 0,5 Ω)', naj['vc_max'] < PMIC_ABS, f'{naj["vc_max"]:.1f} V < {PMIC_ABS} V (PMIC może przejść w RESET — praca niewymagana)')
    ocen('PROFET — napięcie VS (Ri 0,5 Ω)', naj['va_max'] <= 35.0, f'{naj["va_max"]:.1f} V ≤ VBAT(LD) 35 V karty BTS7008-2EPA')
    ocen('energia TVS na półokres (Ri 0,5 Ω)', naj['ep'] < 0.5, f'{naj["ep"]*100:.0f} % dopuszczalnej (< 50 %)')
    ocen('prąd TVS (Ri 0,5 Ω)', naj['i_tvs_max'] < IPP, f'{naj["i_tvs_max"]:.1f} A < Ipp {IPP} A')

    print('\nSYS-ENV-002: 18 V ciągle — TVS nie może przewodzić:')
    vbr_zimno = VBR_MIN * (1 + ALFA_VBR * (-65))
    ocen('TVS przy 18 V', 18.0 < vbr_zimno - 2.0, f'VBR min. przy −40 °C {vbr_zimno:.1f} V > 18 V + 2 V zapasu')

    print('\nOdwrotna polaryzacja −14 V / 60 s:')
    ocen('TVS nie przewodzi', 14.0 < VBR_MIN * (1 + ALFA_VBR * (-65)), '14 V < VBR przy −40 °C')
    ocen('dioda blokuje', UA + 14.0 < 0.8 * VRRM, f'{UA + 14.0:.1f} V wstecznie')

    print(f'\nRozruch od 7 V na złączu (ECU-IGN-021), {NAZWA_EL} R maks. {R_PTC_MAX} Ω:')
    def rozruch(vf_fun):
        vc = 7.0
        for _ in range(60):
            i = i_load(vc)
            vc = 7.0 - vf_fun(i) - i * (R_PTC_MAX + R_S)
        return vc, i
    vc25, i25 = rozruch(lambda i: VF0_25 + RD * i)
    vc40, i40 = rozruch(lambda i: VF_ZIMNO_MAX)
    print(f'  +25 °C (VF maks. z tab. 7): prąd {i25*1e3:.0f} mA, VBATP {vc25:.2f} V')
    print(f'  −40 °C (VF ≤ 0,80 V — górne ograniczenie z tab. 7): prąd {i40*1e3:.0f} mA, VBATP {vc40:.2f} V — informacyjnie')
    ocen('VBATP ≥ próg startu PMIC przy +25 °C (ECU-IGN-021, decyzja Pawła 28.11.2026)', vc25 >= PMIC_START,
         f'{vc25:.2f} V ≥ {PMIC_START} V')
    if vc40 < PMIC_START:
        print(f'  RYZYKO PRZYJĘTE: przy niskiej temperaturze rozruch przy 7 V niegwarantowany ({vc40:.2f} V przy −40 °C)')

    vc_p = 7.0 - (VF0_25 + RD * I_MAKS['A'][2]) - I_MAKS['A'][2] * (R_PTC_MAX + R_S)
    vdd5 = vc_p - 0.46 * I_MAKS['A'][2] - 0.3
    ocen('praca przy 7 V po starcie, najgorszy pobór', vc_p >= PMIC_PRACA and vdd5 >= 4.85,
         f'{I_MAKS["A"][2]*1e3:.0f} mA → VBATP {vc_p:.2f} V ≥ {PMIC_PRACA} V, VDD5 bez spadku do {min(vdd5, 5.0):.2f} V (próg UV ≤ 4,85 V)')

    if WYBOR == 'ptc':
        print('\nPrąd trzymania PTC F1101 wobec temperatury wnętrza (zadziałanie = zgaśnięcie silnika):')
        def ihold(t):
            for (t0, i0), (t1, i1) in zip(IHOLD, IHOLD[1:]):
                if t <= t1:
                    return i0 + (t - t0) * (i1 - i0) / (t1 - t0)
            return 0.0
        def t_maks(i):
            return max(t / 10 for t in range(230, 851) if ihold(t / 10) >= i)
        for w, (i14, i12, _) in I_MAKS.items():
            print(f'  {w}: najgorszy pobór {i14*1e3:.0f} mA przy 14 V, {i12*1e3:.0f} mA przy 12 V → wnętrze ≤ {t_maks(i14):.0f} °C / ≤ {t_maks(i12):.0f} °C')
        # wnętrze z blok_cdi.py p. 7: 50 °C + 6 K/W × straty (5,5 W przy 2,2 A, 4,7 W w Becie)
        # straty przy 2,2 A powstają tylko przy 10 000 obr/min, gdy regulator ładuje akumulator (≥ 13,5 V): tam pobór jak przy 14 V
        for opis, t, k in (('Beta 1,7 A, akumulator 12 V', 50 + 6 * 4.70, 1), ('granica 2,2 A, regulator ładuje (14 V)', 50 + 6 * 5.45, 0)):
            ocen(f'MVP-A, {opis}', ihold(t) >= I_MAKS['A'][k], f'wnętrze {t:.0f} °C → trzyma {ihold(t)*1e3:.0f} mA ≥ {I_MAKS["A"][k]*1e3:.0f} mA (wszystkie maksima naraz)')
        t = 50 + 6 * 5.45
        print(f'  Podwójny przypadek — granica 2,2 A i regulator nie ładuje (12 V): trzyma {ihold(t)*1e3:.0f} mA wobec {I_MAKS["A"][1]*1e3:.0f} mA — bez zapasu')

    print('\nWynik:', 'OK — wszystkie kryteria spełnione' if ok else 'NIESPEŁNIONE kryteria')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
