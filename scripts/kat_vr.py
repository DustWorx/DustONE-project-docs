#!/usr/bin/env python3
"""Krok 7 pomiaru (measurements/pomiar-wzbudzajacego.md) — zbocze elektryczne VR θ_el i długość wypustu
z tarczą z wydruku i dwoma czujnikami szczelinowymi. Zastępuje enkoder optyczny (decyzja Pawła 27.12.2026).

Metoda: tarcza ze 180 kreskami na kole magnesowym, czujniki naprzeciw siebie. Na postoju: odczyt czujnika
zegarowego przy każdym przełączeniu po obu stronach GMP — GMP leży w środku między równymi wysokościami tłoka.
W ruchu: kąt zbocza COUT z czasu między sąsiednimi kreskami. Średnia z obu czujników usuwa mimośród tarczy.

Symulacja losowa (stałe ziarno) daje błąd, w którym mieści się 95 % pomiarów. Wymagania ECU-IGN-037:
θ_el ±0,15°, długość wypustu ±0,1°. Kod 1, gdy przy dopuszczonych niedokładnościach wymaganie nie jest spełnione.

Źródła: Beta 300 RR 2T 2015 — średnica × skok 72 × 72 mm (dane producenta w zestawieniach 1000ps.com,
motorcycle.com); długość korbowodu NIEZNANA — w symulacji rzeczywista 120–136 mm, a przeliczanie zawsze dla 128 mm.
Czujnik: Vishay TCST2202, karta 81147 rev. 1.0 — szczelina 3,1 mm, przysłona 0,5 mm, 950 nm, ton/toff typ. 10/8 µs
(IC 2 mA, 100 Ω).
"""
import math
import random
import sys

R = 72.0 / 2                 # promień wykorbienia [mm]
L_OBL = 128.0                # długość korbowodu przyjęta do przeliczeń [mm]
L_RZECZ = (120.0, 136.0)     # rzeczywista — nieznana, przedział
DZIALKA = 0.01               # czujnik zegarowy [mm]
N = 180                      # kreski na obrót
R_T = 55.0                   # promień środka kresek [mm]
OKNO = (15.0, 27.0)          # kąty od GMP, przy których czytany jest czujnik zegarowy [°]
TH_EL, DL = 26.0, 33.0       # przykładowe zbocze i długość wypustu [°]
PRZEJSCIA = 10               # przejść wypustu na zapis
PROBY = 400

# Dopuszczone niedokładności — te same liczby są kryteriami w kroku 7
MIMOSROD = 0.5               # mm
ELIPSA = 0.001               # różnica skali wydruku w dwóch kierunkach (0,1 mm na 110 mm)
KRAWEDZ = 0.05               # mm, 2 sigma — poszarpanie krawędzi kreski
OPOZN = 3e-6                 # s — niepewność opóźnienia czujnika po zmierzeniu na stole
DRZENIE = 1e-6               # s — rozrzut zbocza
OBR = 600.0                  # obr/min — górna granica kręcenia kołem
FALOWANIE = 0.05             # zmiana prędkości w obrocie


def spadek(kat, l):
    """Odległość tłoka od GMP [mm] przy kącie wału od GMP [°]."""
    t = math.radians(kat)
    return R * (1 - math.cos(t)) + l - math.sqrt(l * l - (R * math.sin(t)) ** 2)


def kat_dla_spadku(h, l):
    a, b = 0.0, 90.0
    for _ in range(50):
        m = (a + b) / 2
        a, b = (m, b) if spadek(m, l) < h else (a, m)
    return a


def pomiar(rnd, mimosrod=MIMOSROD, elipsa=ELIPSA, opozn=OPOZN, obr=OBR, falowanie=FALOWANIE, czujniki=2, kreski=N):
    """Jeden pełny pomiar; zwraca błąd θ_el i błąd długości wypustu [°]."""
    f1, f2, f3 = (rnd.uniform(0, 2 * math.pi) for _ in range(3))
    brzeg = [rnd.gauss(0, KRAWEDZ / 2 / R_T) for _ in range(kreski)]
    l_rzecz = rnd.uniform(*L_RZECZ)
    przes = rnd.uniform(0, 360 / kreski)
    opozn_s = [rnd.uniform(-opozn, opozn) for _ in range(czujniki)]
    w = obr * 6.0                                                         # °/s

    def poz(i, s):                                                        # rzeczywisty kąt wału przy kresce i [°]
        j = i % kreski
        nom = 360 * j / kreski
        r = math.radians(nom)
        blad = mimosrod / R_T * math.sin(r + f1 + math.pi * s) + elipsa / 2 * math.sin(2 * r + f2)
        return nom + math.degrees(blad + brzeg[(j + kreski // 2 * s) % kreski]) + 360 * (i // kreski) - przes

    def czas(kat):
        return kat / w - falowanie / w * math.degrees(1) * (math.cos(math.radians(kat) + f3) - math.cos(f3))

    zakres = range(-60 * kreski // 360, 50 * kreski // 360)
    th, dl = [], []
    for s in range(czujniki):
        przed, po = [], []
        for i in zakres:
            p = poz(i, s)
            if OKNO[0] < abs(p) < OKNO[1]:
                h = round((spadek(abs(p), l_rzecz) + rnd.gauss(0, 0.004)) / DZIALKA) * DZIALKA
                kat = kat_dla_spadku(h, L_OBL)
                (przed if p < 0 else po).append(360 * i / kreski + (kat if p < 0 else -kat))
        gmp = (sum(przed) / len(przed) + sum(po) / len(po)) / 2

        def zbocze(kat):
            t = czas(kat)
            wyn = []
            for _ in range(PRZEJSCIA):
                k = [(czas(poz(i, s)) + opozn_s[s] + rnd.gauss(0, DRZENIE), 360 * i / kreski) for i in zakres]
                wyn += [a + (b - a) * (t - t1) / (t2 - t1) for (t1, a), (t2, b) in zip(k, k[1:]) if t1 <= t < t2]
            return sum(wyn) / len(wyn)
        z1, z2 = zbocze(-TH_EL), zbocze(-TH_EL + DL)
        th.append(gmp - z1 - TH_EL)
        dl.append(z2 - z1 - DL)
    return sum(th) / czujniki, sum(dl) / czujniki, th


def blad95(**k):
    rnd = random.Random(7)
    w = [pomiar(rnd, **k) for _ in range(PROBY)]
    def g(v):
        return sorted(abs(x) for x in v)[int(0.95 * len(w))]
    roznica = g([a[2][0] - a[2][-1] for a in w])
    return g([a[0] for a in w]), g([a[1] for a in w]), roznica


print('1. Tarcza i czujnik zegarowy')
print(f'   {N} kresek, promień {R_T:.0f} mm: kreska i przerwa po {math.pi * R_T / N:.2f} mm')
for l in L_RZECZ:
    print(f'   korbowód {l:.0f} mm: 1° od GMP → {spadek(1.0, l) * 1000:.0f} µm; {OKNO[0]:.0f}–{OKNO[1]:.0f}° od GMP → '
          f'{spadek(OKNO[0], l):.1f}–{spadek(OKNO[1], l):.1f} mm poniżej GMP')
for obr in (400, 600, 3000):
    print(f'   opóźnienie 10 µs przy {obr} obr/min = {obr * 6 * 10e-6:.3f}°; {obr * N / 60 / 1000:.1f} tys. kresek/s')

print('2. Błąd pomiaru (mieści się w nim 95 % prób); wymagane θ_el ±0,15°, długość wypustu ±0,1°')
podst = blad95()
wiersze = [('dopuszczone niedokładności (kryteria kroku 7)', podst),
           ('wydruk 0,2 % szerszy w jedną stronę', blad95(elipsa=0.002)),
           ('opóźnienie czujnika nieodjęte (±10 µs)', blad95(opozn=10e-6)),
           ('tylko jeden czujnik', blad95(czujniki=1)),
           ('90 kresek zamiast 180', blad95(kreski=90))]
for opis, (a, b, r) in wiersze:
    print(f'   {opis:46s} θ_el ±{a:.3f}°  długość ±{b:.3f}°')
print(f'   różnica θ_el między czujnikami przy mimośrodzie {MIMOSROD} mm: do {podst[2]:.2f}°')

print('3. Zależność od obrotów (stanowisko): błąd od opóźnienia ±3 µs')
for obr in (3000, 6000, 10000):
    print(f'   {obr:5d} obr/min: ±{obr * 6 * OPOZN:.3f}°')

ok = podst[0] <= 0.15 and podst[1] <= 0.10
print('OK — metoda spełnia ECU-IGN-037' if ok else 'BŁĄD — metoda nie spełnia ECU-IGN-037')
sys.exit(0 if ok else 1)
