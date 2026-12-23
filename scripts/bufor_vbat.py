#!/usr/bin/env python3
"""Bufor VBAT_PROT (arkusz 1.1): 6 × 10 µF MLCC wobec kondensatora hybrydowego polimerowego — przeliczenie na prośbę Pawła 22.12.2026.
Decyzja Pawła 22.12.2026: 4 × 10 µF MLCC (arkusz 1.1 rew. H); ochrona_wejscia.py liczy już z 4 szt.

Te same modele i przypadki co scripts/ochrona_wejscia.py (impuls 2a ISO 7637-2, SYS-ENV-009 — utrata akumulatora przy pracy),
plus bilans uśpienia (produkt.md 6.1, ECU-PWR-001 ≤ 150 µA) i koszt przy zakupie na 1 ECU.
Źródła kondensatora hybrydowego: Panasonic EEH-ZA (seria AEC-Q200, wersja V — odporna na drgania): 47 µF 50 V, ±20 %,
ESR 30 mΩ, 8 × 10,5 mm, 10 000 h przy 105 °C, upływ maks. 0,01·C·U albo 3 µA (karta serii / DigiKey, RS: 23,5 µA dla 47 µF 50 V).
Pojemność hybrydowego nie spada pod napięciem stałym; przyjęte −20 % tolerancji i −10 % w −40 °C. ESR na zimno przyjęte 0,1 Ω (×3).
"""
import ochrona_wejscia as ow

MLCC_EF = 10e-6 * 0.6            # jak ochrona_wejscia.py: 10 µF 50 V X7S 1210 przy 14 V
UPLYW_MLCC = 0.3                 # µA na sztukę (karta TDK: IR ≥ 50 MΩ → 0,26 µA przy 13 V)
BILANS, LIMIT, PRZYDZ_MLCC = 134.0, 150.0, 2.0   # produkt.md 6.1: razem ≤ 134,0 µA, w tym 6 × MLCC ≤ 2 µA
CENA_MLCC = 5.28                 # zł/szt. — import Mouser 21.12.2026 (11 szt.)
ESR_ZIMNO = 0.1

WARIANTY = [  # nazwa, C efektywne [F], upływ maks. [µA], liczba MLCC, ESR gałęzi hybrydowej, cena hybrydowego [zł]
    ('6 × 10 µF MLCC (do 22.12.2026)', 6 * MLCC_EF, 6 * UPLYW_MLCC, 6, 0.0, 0.0),
    ('4 × 10 µF MLCC (decyzja Pawła 22.12.2026)', 4 * MLCC_EF, 4 * UPLYW_MLCC, 4, 0.0, 0.0),
    ('1 × MLCC + hybrydowy 47 µF 50 V', MLCC_EF + 47e-6 * 0.8 * 0.9, UPLYW_MLCC + max(3, 0.01 * 47 * 50), 1, ESR_ZIMNO, 5.0),
    ('1 × MLCC + hybrydowy 22 µF 50 V (numer do sprawdzenia)', MLCC_EF + 22e-6 * 0.8 * 0.9, UPLYW_MLCC + max(3, 0.01 * 22 * 50), 1, ESR_ZIMNO, 4.0),
]

print('Bufor VBAT_PROT — porównanie wariantów (najgorsze przypadki z ochrona_wejscia.py)\n')
for nazwa, c, uplyw, n_mlcc, esr, cena_h in WARIANTY:
    ow.C_BULK = c
    w2a = max((ow.symuluj(ow.impuls(112, 50e-6, 1e-6, ow.UA), 2.0, 400e-6, 5e-9, vbr, ow.R_PTC_MIN)
               for vbr in (ow.VBR_MAX, ow.VBR_MIN)), key=lambda w: w['vc_max'])
    v2a = w2a['vc_max'] + w2a['i_d_max'] * esr      # górne ograniczenie skoku na ESR gałęzi hybrydowej
    f = 4 * 9600 / 60.0
    zr = lambda t: abs(50.0 * ow.math.sin(2 * ow.math.pi * f * t)) if t < 1.0 / f else 0.0
    w9 = ow.symuluj(zr, 0.5, 1.5 / f, 20e-9, ow.VBR_MAX * (1 + ow.ALFA_VBR * 45), ow.R_PTC_MIN, prostownik=True)
    bilans = BILANS - PRZYDZ_MLCC + uplyw
    koszt = n_mlcc * CENA_MLCC + cena_h
    print(f'{nazwa}: C ef. {c*1e6:.0f} µF')
    print(f'   impuls 2a: VBATP maks. {v2a:.1f} V (próg przepięcia PMIC 34,7 V, kryterium < 32,7 V) — {"OK" if v2a < 32.7 else "BŁĄD"}')
    print(f'   SYS-ENV-009 (50 V, 9600 obr/min, Ri 0,5 Ω): VBATP maks. {w9["vc_max"]:.1f} V (< 40 V) — {"OK" if w9["vc_max"] < 40 else "BŁĄD"}')
    print(f'   uśpienie: upływ bufora ≤ {uplyw:.1f} µA → bilans ≤ {bilans:.1f} µA wobec {LIMIT:.0f} µA — '
          f'{"OK, zapas " + format(LIMIT - bilans, ".1f") + " µA" if bilans <= LIMIT else "PRZEKROCZONY o " + format(bilans - LIMIT, ".1f") + " µA"}')
    print(f'   koszt na 1 ECU (ceny jednostkowe przy małej ilości): ok. {koszt:.0f} zł\n')
ow.C_BULK = 6 * MLCC_EF
print('Wniosek: hybrydowy 47 µF łamie bilans uśpienia według maksimum z karty (0,01·C·U); 22 µF mieści się, ale zjada większość zapasu.')
print('Zysk: ok. 22 zł na prototyp przy cenach jednostkowych z importu Mouser; przy większych ilościach różnica maleje.')
print('Wariant bez nowego typu elementu: 4 × MLCC zamiast 6 — C ef. 24 µF, impuls 2a i SYS-ENV-009 z zapasem (niżej), '
      'zapas uśpienia rośnie o 0,6 µA, oszczędność ok. 11 zł na prototyp.')
ow.C_BULK = 4 * MLCC_EF
w = max((ow.symuluj(ow.impuls(112, 50e-6, 1e-6, ow.UA), 2.0, 400e-6, 5e-9, vbr, ow.R_PTC_MIN) for vbr in (ow.VBR_MAX, ow.VBR_MIN)), key=lambda w: w['vc_max'])
print(f'   sprawdzenie 4 × MLCC: impuls 2a VBATP maks. {w["vc_max"]:.1f} V')
ow.C_BULK = 6 * MLCC_EF
