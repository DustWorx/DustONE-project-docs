#!/usr/bin/env python3
"""Podział pracy procesora ECU (firmware.md I.4): czy każde zadanie zdąży w swoim czasie przy 10 500 obr/min.

1. Przerwania: najgorszy czas reakcji zapłonu wobec 10 µs (ECU-IGN-038) i strażnika 380 V wobec 2 µs (ECU-IGN-041).
2. Zadania: najgorszy czas zakończenia (analiza czasu odpowiedzi, stałe priorytety z wywłaszczaniem) wobec terminu.
3. Obciążenie procesora wobec 60 % (SYS-RES-001).
4. Kontrola samego sprawdzenia: przydziały powiększone, aż coś przestanie zdążyć — ile jest zapasu.

Czasy to PRZYDZIAŁ — górna granica, której program nie może przekroczyć, a nie szacunek (szacunek: budzet_wykonalnosci.py). Sprawdzenie na
płytce: T-RES-001. Zdarzenia zapłonu: model zaplon.py daje najwyżej 16 na obrót; przydział 24. Bez numpy; błąd = kod 1.
"""
import sys
from math import ceil

OBR = 10_500
G_CPU, T_REAKCJI, T_STRAZNIK = .60, 10., 2.
# --- zapłon: jeden wspólny poziom, zdarzenia nie przerywają się nawzajem; przydział [µs] z wejściem i wyjściem
ZAPLON = [('próg napięcia uzwojenia albo kondensatora, upływ czasu', 3.5), ('początek wypustu', 5.), ('koniec wypustu', 4.)]
STRAZNIK = 1.                             # µs: zwarcie uzwojenia powyżej 380 V; przerywa także zapłon
NA_OBROT, W_1MS = 24, 12                  # zdarzeń zapłonu na obrót i najwyżej w 1 ms
# --- przerwania systemowe (niższe od zapłonu): (nazwa, najkrótszy odstęp µs, µs)
PRZERWANIA = [
    ('takt systemu 1 ms', 1000, 2),
    ('CAN: ramka odebrana albo wysłana', 250, 5),                     # 500 kbit/s, ramka co najmniej 0,22 ms
    ('USB: ramka co 1 ms i dane', 500, 8),
    ('SPI/DMA: koniec przesyłu', 500, 3),
]
PRZEL, SEKCJA = 5., 10.                   # µs: przełączenie zadania z ochroną pamięci; najdłuższe wstrzymanie przerwań systemowych przez system
# --- zadania od najważniejszego: (nazwa, okres µs, przydział µs, termin µs)
ZADANIA = [
    ('1 Bezpieczeństwo: stany, kill, blokady, ogranicznik obrotów', 1000, 80, 1000),
    ('2 Nadzór: punkty kontrolne, odpowiedź dla PMIC', 5000, 60, 5000),
    ('3 Czujniki: AIS2IH 200 Hz, KP464, wywrotka', 5000, 100, 5000),
    ('4 Wyjścia i diagnostyka: PROFET, wentylator, światła, kody', 10000, 500, 10000),
    ('5 Ekran: ramki CAN do i z HMI', 10000, 300, 10000),
    ('6 Logi: rekord 100 Hz, zapis stron do S25FL128L', 10000, 500, 100000),
    ('7 Laptop: podgląd na żywo, strojenie', 10000, 1000, 50000),
]


def licz(k=1., pisz=False):
    """k = mnożnik przydziałów zadań. Zwraca (czy wszystko zdąży, obciążenie)."""
    n1 = lambda R: ceil(R / 1000) * W_1MS                             # zdarzeń zapłonu w oknie R µs, z góry
    c_zap = max(c for _, c in ZAPLON) + STRAZNIK
    u0 = U = OBR / 60 * NA_OBROT * c_zap * 1e-6
    hp, ok = [(P, C) for _, P, C in PRZERWANIA], True
    u1 = U = U + sum(C / P for P, C in hp)
    for nz, P, C, D in ZADANIA:
        c = C * k + 2 * PRZEL
        R = c
        while True:
            N = c + SEKCJA + n1(R) * c_zap + sum(ceil(R / p) * q for p, q in hp)
            if N == R or N > 10 * D:
                R = N
                break
            R = N
        ok &= R <= D
        U += c / P
        hp.append((P, c))
        if pisz:
            print(f'   {nz:62} co {P / 1000:3.0f} ms  {C:5.0f} µs  {R / 1000:6.2f} ms  termin {D / 1000:4.0f} ms  zapas {D / R:5.1f}×  {"OK" if R <= D else "NIE ZDĄŻY"}')
    if pisz:
        print(f'\n3. Obciążenie: zapłon {100 * u0:.1f} %, przerwania systemowe {100 * (u1 - u0):.1f} %, zadania {100 * (U - u1):.1f} %, razem {100 * U:.1f} % '
              f'(granica {100 * G_CPU:.0f} %)  {"OK" if U <= G_CPU else "ZA DUŻO"}')
    return ok, U


def main():
    print('1. Reakcja przerwań')
    ok = STRAZNIK <= T_STRAZNIK
    print(f'   strażnik 380 V: {STRAZNIK:.1f} µs, najwyższy poziom, na nic nie czeka (granica {T_STRAZNIK:.0f} µs)')
    B = max(c for _, c in ZAPLON)                                     # w toku najdłuższa obsługa, której zapłon nie przerywa
    for nz, C in ZAPLON:
        R = B + C                                                     # strażnik działa tylko przy usterce — doliczony osobno
        ok &= R <= T_REAKCJI
        print(f'   {nz:55} czeka najwyżej {B:.1f} + własna {C:.1f} = {R:.1f} µs  (granica {T_REAKCJI:.0f} µs)  {"OK" if R <= T_REAKCJI else "ZA WOLNO"}')
    print(f'\n2. Zadania przy {OBR} obr/min: okres, przydział, najgorszy czas zakończenia')
    z, U = licz(pisz=True)
    ok &= z and U <= G_CPU
    k = 1.
    while licz(k)[0] and k < 20:
        k += .01
    print(f'\n4. Zapas: któreś zadanie przestaje zdążać dopiero przy przydziałach zadań {k:.2f}× większych (obciążenie {100 * licz(k)[1]:.0f} %)')
    ok &= 1 < k < 20
    print('OK' if ok else 'PRZEKROCZENIE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
