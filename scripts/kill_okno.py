#!/usr/bin/env python3
"""Kill switch NO z oknem (B.2.5.1, ECU-SAF-002/-025) — poziomy RUN/STOP/przerwa, progi okna, zapasy w najgorszym przypadku.

Obwód (arkusz 4.3): VDD5 → dioda blokująca D (BAS16-Q) → R_pull → pin złącza P → przewód → przycisk: styk NO ∥ R_par
→ przewód powrotny → masa ECU. P → R_f → węzeł S (wejścia okien ścieżki 1 i 2 na arkuszu 3.2, dzielnik ADC).
Progi okna liczone od VDD5 (dzielnik) — ścieżka 2 (komparator); ścieżka 1 (tranzystorowa) musi zmieścić się w
przedziałach WYMAGANYCH podanych na końcu (wynik dla arkusza 3.2).
Źródła: PMIC — próg przepięcia VDD5 5,20–5,45 V (produkt.md 5.1, karta tab. 5-4) i ograniczenie górne VDD5 ≤ 5,20 V;
dolna granica 4,75 V przyjęta zachowawczo (Z42). BAS16-Q (Nexperia, AEC-Q101): VF ≤ 715 mV przy 1 mA, ≤ 855 mV przy 10 mA (25 °C),
VR 100 V; współczynnik −2 mV/K; VF minimalne karta nie podaje — przyjęte 0,2 V poniżej maksimum (Z42).
"""
import math

VDD5 = (4.75, 5.20)
T = (-40.0, 125.0)
R_PULL, R_PAR, TOL = 470.0, 470.0, 0.01
R_F = 1e3                      # filtr P → S
R_OBC = 1 / (1 / 57e3 + 1 / 200e3 + 1 / 200e3)   # obciążenie S: dzielnik ADC 47 k + 10 k (arkusz 4.3) + dzielniki wejściowe ścieżek 1 i 2 (arkusz 3.2, 200 kΩ każdy)
R_WIAZKA = (0.05, 0.5)         # przewód sygnałowy + powrotny + złącza
R_STYK = (0.0, 1.0)            # styk zamknięty (zużyty)
WODA = (1e3, 300.0)            # mostek wodny/błotny równolegle do styku
K_LOW, K_HIGH = 0.15, 0.62     # progi ścieżki 2 jako ułamek VDD5
OFFSET_HIST = 0.06             # niedokładność komparatora + połowa histerezy [V]


def vf(i, t, gorny):
    """VF BAS16 przy prądzie i [A], temperaturze t: interpolacja log między 1 mA i 10 mA, −2 mV/K."""
    i = max(i, 1e-5)
    v25 = 0.715 + (0.855 - 0.715) * math.log10(i / 1e-3)
    if not gorny:
        v25 -= 0.20
    return v25 - 0.002 * (t - 25.0)


def poziom(r_dol, vdd, t, gorny, r_pull=R_PULL):
    """Napięcie w S przy rezystancji przycisku r_dol (None = przerwa). Iteracja po VF(I)."""
    i = 2e-3
    for _ in range(30):
        vs = vdd - vf(i, t, gorny)
        if r_dol is None:
            r_zast = R_OBC + R_F
            i = vs / (r_pull + r_zast)
            vp = vs * r_zast / (r_pull + r_zast)
        else:
            r_zast = 1 / (1 / r_dol + 1 / (R_OBC + R_F))
            i = vs / (r_pull + r_zast)
            vp = vs * r_zast / (r_pull + r_zast)
    return vp * R_OBC / (R_OBC + R_F)


wyniki = {}
for nazwa, przyp in [('STOP', [r + w for r in R_STYK for w in R_WIAZKA]),
                     ('RUN', [R_PAR * (1 + s * TOL) + w for s in (-1, 1) for w in R_WIAZKA]),
                     ('RUN z mostkiem 1 kΩ', [1 / (1 / (R_PAR * (1 + s * TOL)) + 1 / WODA[0]) + w for s in (-1, 1) for w in R_WIAZKA]),
                     ('RUN z mostkiem 300 Ω', [1 / (1 / (R_PAR * (1 + s * TOL)) + 1 / WODA[1]) + w for s in (-1, 1) for w in R_WIAZKA]),
                     ('PRZERWA', [None])]:
    v = []
    for r in przyp:
        for vdd in VDD5:
            for t in T:
                for g in (True, False):
                    for sp in (-1, 1):
                        v.append(poziom(r, vdd, t, g, R_PULL * (1 + sp * TOL)))
    wyniki[nazwa] = (min(v), max(v))
    print(f'{nazwa:22s}: {min(v):5.2f} … {max(v):5.2f} V')

lo = (K_LOW * VDD5[0] - OFFSET_HIST, K_LOW * VDD5[1] + OFFSET_HIST)
hi = (K_HIGH * VDD5[0] - OFFSET_HIST, K_HIGH * VDD5[1] + OFFSET_HIST)
print(f'\nŚcieżka 2 (komparator, progi z VDD5): dolny {lo[0]:.2f}–{lo[1]:.2f} V, górny {hi[0]:.2f}–{hi[1]:.2f} V')
z = {
    'STOP → odcięcie (zapas do dolnego progu)': lo[0] - wyniki['STOP'][1],
    'RUN bez odcięcia — od dołu': wyniki['RUN'][0] - lo[1],
    'RUN z mostkiem 1 kΩ — od dołu': wyniki['RUN z mostkiem 1 kΩ'][0] - lo[1],
    'RUN z mostkiem 300 Ω — od dołu': wyniki['RUN z mostkiem 300 Ω'][0] - lo[1],
    'RUN bez odcięcia — od góry': hi[0] - wyniki['RUN'][1],
    'PRZERWA → odcięcie (zapas do górnego progu)': wyniki['PRZERWA'][0] - hi[1],
}
for k, v in z.items():
    print(f'  {k:46s}: {v:+.2f} V {"OK" if v > 0.2 else "ZA MAŁO"}')

# Przedziały, w których MUSZĄ leżeć progi ścieżki 1 (tranzystorowej) — z zapasem 0,2 V do poziomów
print('\nWymaganie dla ścieżki 1 (arkusz 3.2, z zapasem 0,2 V):')
print(f'  dolny próg w całym zakresie temperatur i tolerancji: {wyniki["STOP"][1] + 0.2:.2f} … {wyniki["RUN z mostkiem 1 kΩ"][0] - 0.2:.2f} V')
print(f'  górny próg: {wyniki["RUN"][1] + 0.2:.2f} … {wyniki["PRZERWA"][0] - 0.2:.2f} V')

# Prądy i moce
for nazwa, r in [('RUN', R_PAR), ('STOP', 0.0)]:
    i = (VDD5[1] - 0.45) / (R_PULL * 0.99 + r)
    print(f'{nazwa}: prąd pętli ≤ {i*1e3:.1f} mA, moc R_pull ≤ {i*i*R_PULL*1e3:.0f} mW, R_par ≤ {i*i*r*1e3:.0f} mW')
# Zwarcie przewodu do akumulatora
for vb in (18.0, 35.0):
    print(f'Zwarcie do {vb:.0f} V: dioda zaporowo {vb - VDD5[0]:.0f} V (BAS16 100 V); prąd do VDD5 0; S = {vb:.0f} V → górny próg przekroczony')

# Mostek, przy którym RUN spada do dolnego progu (najgorszy przypadek: najniższe źródło, najwyższy próg)
vs_min = VDD5[0] - vf(5e-3, T[1], True) - 0.0
vs_min = min(VDD5[0] - vf(5e-3, t, True) for t in T)
k = lo[1] / vs_min
r_eq = k * R_PULL * 1.01 / (1 - k)
r_w = 1 / (1 / r_eq - 1 / (R_PAR * 0.99))
print(f'Fałszywe odcięcie (kierunek bezpieczny) dopiero przy mostku równoległym do styku < {r_w:.0f} Ω')

# Dzielnik ADC (arkusz 4.3): 47 k / 10 k — sam ogranicza napięcie pinu (STM32G4: brak dodatniego wstrzykiwania na FT/TT, O-073)
K_ADC = 10e3 / 57e3
print(f'Dzielnik ADC {K_ADC:.3f}: 5,2 V → {5.2*K_ADC:.2f} V, 18 V → {18*K_ADC:.2f} V (≤ 3,3 V bez klamry), 35 V → {35*K_ADC:.2f} V (dwie usterki — poza analizą)')

# ---- Wspólny powrót masy przycisków i masy HMI (decyzja Pawła 20.12.2026 — jeden pin złącza AMPSEAL 35, arkusz 8.1) ----
# Prąd HMI wraca tym samym przewodem co powrót kill/START/koła → masa przycisku podniesiona o I_HMI × R_POWROT względem masy ECU.
# Zachowawczo całe przesunięcie dodane do poziomu w S (w RUN realnie ok. połowa — dzielnik R_pull / R_par).
I_HMI = 1.0           # A — przydział HMI_PWR w bilansie złącza (scripts/zlacze_bilans.py), ograniczony bezpiecznikiem arkusza 5.4
R_POWROT = 0.25       # Ω — przewód powrotny i styki: połowa R_WIAZKA maks. (0,5 Ω na przewód tam i z powrotem)
V_OFF = I_HMI * R_POWROT
print(f'\nWspólny powrót z masą HMI: przesunięcie masy przycisku ≤ {V_OFF:.2f} V ({I_HMI:.1f} A × {R_POWROT:.2f} Ω)')
z_off = {
    'STOP → odcięcie (zapas do dolnego progu)': lo[0] - (wyniki['STOP'][1] + V_OFF),
    'RUN bez odcięcia — od góry': hi[0] - (wyniki['RUN'][1] + V_OFF),
    'RUN bez odcięcia — od dołu (przesunięcie pomaga)': wyniki['RUN'][0] - lo[1],
}
for k, v in z_off.items():
    print(f'  {k:46s}: {v:+.2f} V {"OK" if v > 0.2 else "ZA MAŁO"}')
print(f'  Wymaganie ścieżki 1 z przesunięciem: dolny próg ≥ {wyniki["STOP"][1] + V_OFF + 0.2:.2f} V, górny ≥ {wyniki["RUN"][1] + V_OFF + 0.2:.2f} V')
