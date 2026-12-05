#!/usr/bin/env python3
"""Progi okna kill na arkuszu 3.2 — realizacja obu ścieżek, najgorszy przypadek (decyzje Pawła 3.12.2026).

Każda ścieżka: dzielnik wejściowy KILL_IN 100 k / 100 k (0,1 %) → S; osobne dzielniki z VDD5 (0,1 %): L = 93,1 k / 7,50 k, H = 69,8 k / 31,2 k;
komparator dolny: IN− = S, IN+ = L, histereza R_hL z jego wyjścia (podciągnięcie 10 k do VDD5, obciążenie 47 k do bazy tranzystora);
komparator górny: IN− = S, IN+ = H, histereza R_hH z węzła wyjściowego ścieżki (podciągnięcie 2,2 k do VDD3_3).
Ścieżka 1: TLV1822-Q1 (offset ±4 mV w −40…125 °C, karta SNOSDC9D); ścieżka 2: LM2903B-Q1 (±4 mV w −40…125 °C, karta SLCS141M).
Wymagane przedziały progów na KILL_IN — scripts/kill_okno.py: dolny 0,21–1,26 V, górny 2,51–3,61 V (z zapasem 0,2 V do poziomów).
"""
import itertools

VDD5 = (4.75, 5.20)
VDD33 = (3.20, 3.40)
RL1, RL2, RH1, RH2 = 93.1e3, 7.50e3, 69.8e3, 31.2e3
RD1, RD2 = 100e3, 100e3
TOL = 0.001
R_HL, R_HH = 1.2e6, 2.7e6
VOS = 0.004


def wezly(vdd, v_a, v_en, rl1, rl2, rh1, rh2):
    """L i H — osobne dzielniki z VDD5, każdy z własnym sprzężeniem histerezy."""
    l = (vdd / rl1 + v_a / R_HL) / (1 / rl1 + 1 / rl2 + 1 / R_HL)
    h = (vdd / rh1 + v_en / R_HH) / (1 / rh1 + 1 / rh2 + 1 / R_HH)
    return l, h


wyn = {'dolny_w_gore': [], 'dolny_w_dol': [], 'gorny_w_gore': [], 'gorny_w_dol': []}
I_OBC = (0.0, 0.25e-3)   # obciążenie wyjścia ścieżki (KILL_EN1: baza Q3106 przez 22 kΩ, bufor diody 9.1, klucz 5.2) na podciągnięciu 2,2 kΩ
for vdd, v33_0, i_obc in itertools.product(VDD5, VDD33, I_OBC):
    v33 = v33_0 - i_obc * 2.2e3
    for sa, sb, sc, sd, s1, s2 in itertools.product((-1, 1), repeat=6):
        rr = (RL1 * (1 + sa * TOL), RL2 * (1 + sb * TOL), RH1 * (1 + sc * TOL), RH2 * (1 + sd * TOL))
        k = (RD2 * (1 + s2 * TOL)) / (RD1 * (1 + s1 * TOL) + RD2 * (1 + s2 * TOL))   # S = k × KILL_IN
        v_a_hi = 0.7 + (vdd - 0.7) * 47e3 / 57e3      # wyjście komparatora dolnego w stanie wysokim (STOP-dół)
        for vos in (-VOS, VOS):
            # dolny próg: przejście STOP→RUN (A wysokie, EN niskie) i RUN→STOP (A niskie, EN wysokie)
            l_stop, _ = wezly(vdd, v_a_hi, 0.0, *rr)
            l_run, _ = wezly(vdd, 0.25, v33, *rr)
            wyn['dolny_w_gore'].append((l_stop + vos) / k)
            wyn['dolny_w_dol'].append((l_run + vos) / k)
            # górny próg: RUN→STOP (EN wysokie, A niskie) i STOP→RUN (EN niskie, A niskie)
            _, h_run = wezly(vdd, 0.25, v33, *rr)
            _, h_stop = wezly(vdd, 0.25, 0.25, *rr)
            wyn['gorny_w_gore'].append((h_run + vos) / k)
            wyn['gorny_w_dol'].append((h_stop + vos) / k)

for n, v in wyn.items():
    print(f'{n:14s}: {min(v):.3f} … {max(v):.3f} V na KILL_IN')
lo = (min(wyn['dolny_w_dol']), max(wyn['dolny_w_gore']))
hi = (min(wyn['gorny_w_dol']), max(wyn['gorny_w_gore']))
print(f'Dolny próg (z histerezą): {lo[0]:.3f}–{lo[1]:.3f} V; wymagane 0,21–1,26 V → {"OK" if lo[0] >= 0.21 and lo[1] <= 1.26 else "NIE"}')
print(f'Górny próg (z histerezą): {hi[0]:.3f}–{hi[1]:.3f} V; wymagane 2,51–3,61 V → {"OK" if hi[0] >= 2.51 and hi[1] <= 3.61 else "NIE"}')
print(f'W granicach przyjętych w kill_okno.py (15 %/62 % VDD5 ± 0,06 V): dolny 0,65–0,84, górny 2,88–3,28 → '
      f'{"OK" if lo[0] >= 0.65 and lo[1] <= 0.84 and hi[0] >= 2.88 and hi[1] <= 3.28 else "NIE"}')
print(f'Histereza dolna ≈ {(sum(wyn["dolny_w_gore"])-sum(wyn["dolny_w_dol"]))/len(wyn["dolny_w_dol"])*1e3:.0f} mV, '
      f'górna ≈ {(sum(wyn["gorny_w_gore"])-sum(wyn["gorny_w_dol"]))/len(wyn["gorny_w_dol"])*1e3:.0f} mV (na KILL_IN)')
print(f'Wspólny zakres wejściowy LM2903B-Q1 do VCC − 2 V = {VDD5[0]-2:.2f} V; S maks. = 4,77 V × 0,5 = {4.77*0.5005:.2f} V')
