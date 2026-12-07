#!/usr/bin/env python3
"""Krok 7 pomiaru (measurements/pomiar-wzbudzajacego.md) — zbocze elektryczne VR θ_el i długość wypustu enkoderem.

Metoda przebudowana 7.12.2026 (zgoda Pawła): GMP z dwóch odczytów czujnika zegarowego (połowa kąta między
położeniami tłoka 3 mm poniżej GMP przed i po GMP), pomiar przy obracaniu tylnym kołem (świeca wykręcona),
powtórzenie z enkoderem obróconym o 180° względem wału (średnia usuwa nieparzyste harmoniczne błędu tarczy,
w tym mimośród), zależność od obrotów na stanowisku z silnikiem.

Źródła: Beta 300 RR 2T 2015 — średnica × skok 72 × 72 mm (dane producenta w zestawieniach 1000ps.com,
motorcycle.com); długość korbowodu NIEZNANA — liczone dla 120 i 130 mm (wpływ na wynik < 2 %).
Wymagania: ECU-IGN-037 — θ_el ±0,15°, długość wypustu ±0,1°.
"""
import math

R = 72.0 / 2                 # promień wykorbienia [mm]
L_KORB = (120.0, 130.0)      # długość korbowodu [mm] — nieznana, przedział
DZIALKA = 0.01               # czujnik zegarowy [mm]
SPADEK = 3.0                 # punkt pomiaru: tłok 3 mm poniżej GMP


def spadek(theta_deg, l):
    """Przemieszczenie tłoka od GMP [mm] przy kącie wału theta od GMP."""
    t = math.radians(theta_deg)
    return R * (1 - math.cos(t)) + l - math.sqrt(l * l - (R * math.sin(t)) ** 2)


def czulosc(theta_deg, l):
    """dx/dθ [mm/°]."""
    t = math.radians(theta_deg)
    s = R * math.sin(t) + R * R * math.sin(t) * math.cos(t) / math.sqrt(l * l - (R * math.sin(t)) ** 2)
    return s * math.pi / 180


def kat_dla_spadku(x, l):
    lo, hi = 0.0, 90.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if spadek(mid, l) < x:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


print("1. Czułość czujnika zegarowego (skok 72 mm)")
for l in L_KORB:
    print(f"   korbowód {l:.0f} mm: 1° od GMP → {spadek(1.0, l) * 1000:.1f} µm (działka {DZIALKA * 1000:.0f} µm)")
    th = kat_dla_spadku(SPADEK, l)
    c = czulosc(th, l)
    print(f"   punkt {SPADEK:.1f} mm poniżej GMP: {th:.1f}° od GMP, {c:.3f} mm/° → działka = {DZIALKA / c:.3f}°")
th3 = min(kat_dla_spadku(SPADEK, l) for l in L_KORB)
c3 = min(czulosc(th3, l) for l in L_KORB)
u_odczyt = (DZIALKA / 2) / c3                      # pół działki na odczyt
u_kwant = 0.09 / 2                                # licznik ×4 przy 1000 imp/obr: krok 0,09°, pół kroku
u_gmp_jeden = math.sqrt(2 * u_odczyt ** 2 + 2 * u_kwant ** 2) / 2   # średnia dwóch punktów
u_gmp = u_gmp_jeden / math.sqrt(3)                # 3 powtórzenia
print(f"   GMP z bisekcji: jedno wyznaczenie ±{u_gmp_jeden:.3f}°, średnia z 3: ±{u_gmp:.3f}°")
assert spadek(1.0, L_KORB[0]) < DZIALKA, "przy samym GMP czujnik byłby czuły — zmienić opis"

print("2. Częstotliwość wyjściowa enkodera 1000 imp/obr")
for n in (600, 6000, 8000, 10000):
    print(f"   {n:5d} obr/min → {1000 * n / 60 / 1e3:6.1f} kHz")

print("3. Budżet błędu θ_el (sumowanie geometryczne)")
budzet = {
    "enkoder po uśrednieniu dwóch położeń (180°)": 0.05,   # założenie; SICK DBS36E: granice ±54°/imp → ±0,054° bez uśredniania
    "GMP (punkt 1)": u_gmp,
    "interpolacja czasu między zboczami A, próbkowanie": 0.01,
    "sprzęgło mieszkowe i adapter (po uśrednieniu)": 0.02,
}
for k, v in budzet.items():
    print(f"   {k}: ±{v:.3f}°")
suma = math.sqrt(sum(v * v for v in budzet.values()))
print(f"   razem ±{suma:.3f}° wobec wymaganych ±0,15° (ECU-IGN-037)")
assert suma <= 0.15
