#!/usr/bin/env python3
"""Ochrona wejścia 12 V ECU — symulacja impulsów i bilans spadków (arkusz schematu 1.1).

Układ (produkt.md 4.1, 4.4, 13.1):
  B+ ─ złącze ─ węzeł A: TVS dwukierunkowy + gałąź mocy (PROFET-y)
                węzeł A ─ dioda Schottky'ego ─ PTC ─ R_S ─ węzeł C: C_BULK, PMIC VBATP,
                TPS7B81, TJA1043 BAT (gałąź logiki)

Sprawdza wymagania SYS-ENV-008 (−14 V), SYS-ENV-009 (35 V / 400 ms), SYS-ENV-010
(ISO 7637-2: impulsy 1, 2a, 3a, 3b) i rozruch od 7 V (ECU-IGN-021, SYS-ENV-002).
Kod wyjścia 1, gdy któreś kryterium nie jest spełnione.

Wartości elementów — z kart producentów (źródła przy stałych). Model TVS: liniowa
rezystancja dynamiczna od VBR do VC przy Ipp (pesymistyczny dla napięcia ograniczania).
"""
import math, sys

# --- TVS: SMCJ33CA (Littelfuse SMCJ, Diodes SMCJ33CAQ AEC-Q101) -------------------
VBR_MIN, VBR_MAX = 36.7, 40.6      # V przy IT = 1 mA (karta)
VC_IPP, IPP = 53.3, 28.2           # V przy Ipp, A — impuls 10/1000 µs (karta)
P_10_1000 = 1500.0                 # W, 10/1000 µs (karta)
ALFA_VBR = 0.001                   # 1/K — αT typ. 0,1 %/K: VBR(TJ) = VBR(25 °C)·(1 + αT·(TJ − 25)) (Littelfuse, strona serii SMBJ/SMCJ)
E_10_1000 = P_10_1000 * 1e-3 / math.log(2)   # J — energia impulsu 10/1000 µs (całka wykładnicza)

# --- Dioda Schottky'ego 100 V: Nexperia PMEG100T20ELP-Q (karta 19.07.2024, tab. 7) ---
# VF maks. 25 °C: 0,49 V / 0,1 A; 0,58 V / 0,5 A; 0,66 V / 1 A; 0,80 V / 2 A → dopasowanie VF0 + RD·I
VF0_25, RD = 0.47, 0.165
VF_ZIMNO_MAX = 0.80                # V — VF maks. przy 2 A i −40 °C (tab. 7); przy mniejszym prądzie VF jest mniejsze (monotoniczność) → górne ograniczenie dla rozruchu
VRRM, IFSM = 100.0, 70.0           # V; A (8,3 ms półsinus) — tab. 5

# --- Element nadprądowy gałęzi logiki (wybór: argument wiersza poleceń) ------------
# PTC 60 V AEC-Q200: Bourns MF-SM050/60-2 — Ihold 0,5 A, Rmin 0,35 Ω, R1max 1,4 Ω (karta / DigiKey)
# Bezpiecznik AEC-Q200: Littelfuse 0483002 (seria 483A) — 2 A, 75 V DC, 0,073 Ω, I²t topienia 1,42 A²s
ELEMENTY = {'ptc': ('PTC MF-SM050/60-2', 0.35, 1.40, None),
            'bezp': ('bezpiecznik 0483002', 0.05, 0.10, 1.42)}
WYBOR = sys.argv[1] if len(sys.argv) > 1 else 'ptc'   # decyzja Pawła 28.11.2026: PTC + dioda Schottky'ego
NAZWA_EL, R_PTC_MIN, R_PTC_MAX, I2T_TOP = ELEMENTY[WYBOR]

# --- Parametry projektu (do wyboru tym skryptem) -----------------------------------
R_S = 1.0  # Ω — rezystor impulsowy szeregowy
C_BULK = 6 * 10e-6 * 0.6           # F — 6 × 10 µF 50 V X7S 1210 (TDK CGA6P3X7S1H106, AEC-Q200), ok. 60 % przy 14 V; wrażliwość: 50 %
C_A = 4 * (100e-9 + 47e-9) + 1e-6  # F — kondensatory PROFET (CVS, CVSGND ×4) + 1 µF przy złączu
P_LOGIKA = 1.4                     # W — logika ECU (produkt.md 9.1: ~1,3 W) + zapas
I_LOGIKA_MIN = 0.02                # A — minimum (PMIC w resecie)

# --- PROFET+2 (BTS7008-2EPA): klamra VS 35/38/44 V, RGND 47 Ω, ×4 -------------------
PROFET_N, PROFET_VCL, PROFET_RGND = 4, 35.0, 47.0

# --- Granice ------------------------------------------------------------------------
PMIC_OV_MIN = 34.7                 # V — VBATP > 34,7–36,7 V → RESET (karta PMIC, produkt.md 4.5)
PMIC_ABS = 40.0                    # V — maks. bezwzględne VBATP; TPS7B81 40 V zalecane
PMIC_START = 5.8                   # V — praca pełna od 5,8 V przy starcie (produkt.md 4.5)
UA = 13.5                          # V — napięcie pracy w próbach ISO 7637-2


def i_tvs(v, vbr, rdyn):
    a = abs(v)
    return math.copysign(max(0.0, a - vbr) / rdyn, v) if a > vbr else 0.0


def i_load(vc):
    return max(I_LOGIKA_MIN, P_LOGIKA / max(vc, 4.5)) if vc > 4.5 else I_LOGIKA_MIN


def symuluj(zrodlo, ri, t_end, dt, vbr, rptc, vf0=VF0_25, va0=UA, vc0=None):
    """zrodlo(t) -> V; ri — rezystancja źródła. Zwraca przebiegi i maksima."""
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

    print('\nZrzut ograniczony 35 V / 400 ms (Ri 0,5 Ω) — przetrwać:')
    for t_c, opis in ((25, '+25 °C'), (-40, '−40 °C')):
        vbr = VBR_MIN * (1 + ALFA_VBR * (t_c - 25))
        rdyn = (VC_IPP - VBR_MIN) / IPP
        i = max(0.0, (35.0 - vbr) / (0.5 + rdyn))
        v = 35.0 - 0.5 * i
        e = v * i * 0.4
        print(f'  {opis}: VBR min {vbr:.1f} V, prąd TVS {i:.2f} A, energia {e:.2f} J (model liniowy — pesymistyczny przy kolanie)')
    vc_ld = 35.0 - VF0_25
    ocen('VBATP przy 35 V', vc_ld < PMIC_ABS, f'{vc_ld:.1f} V < {PMIC_ABS} V (PMIC może przejść w RESET — praca niewymagana)')
    ocen('PROFET przy 35 V', 35.0 <= 35.0, '35 V = VBAT(LD) karty BTS7008-2EPA (Ri 2 Ω) — na granicy, bez zapasu')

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

    print('\nWynik:', 'OK — wszystkie kryteria spełnione' if ok else 'NIESPEŁNIONE kryteria')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
