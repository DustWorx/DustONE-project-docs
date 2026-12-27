#!/usr/bin/env python3
"""Ogranicznik obrotow w dwusuwie (ECU-IGN-006, firmware.md C.2): czy silnik go potrzebuje i jak ma odcinac.

1. Obciazenie tloka i pierscieni przy wysokich obrotach (kryteria: G. Jennings, Two-Stroke Tuner's Handbook, 1973).
2. Symulacja obrot po obrocie: odciecie calkowite z histereza a stopniowe (pomijanie pojedynczych iskier).
Zalozenia (Z64) do sprawdzenia w Fazie 8: krzywa momentu, bezwladnosc walu, opory; skok 72 mm z danych katalogowych 2015.
Kod wyjscia 1, gdy odciecie stopniowe przekracza prog o wiecej niz ZAPAS_OBR w ktoryms przypadku jazdy.
"""
import math
import sys

RPM = math.pi / 30
SKOK, KORB = 0.072, 0.128              # m; dlugosc korbowodu - zalozenie (0,125-0,130)
M, CDA, CRR = 190., 0.60, 0.04         # kg z kierowca, m2, opor toczenia w terenie - zalozenia
J_WAL, J_KOLO = 0.008, 0.0027          # kg m2: wal z kolem magnesowym; tylne kolo w powietrzu sprowadzone na wal
T_OPOR = 8.                            # Nm, opory silnika bez iskry
N_MOCY = 8400.                         # obr/min mocy maks. (test 300 RR Race Edition 2024; dla 2015 brak danych)
ZAPAS_OBR = 100

def predkosc_tloka(n):
    return 2 * SKOK * n / 60                                  # m/s, srednia

def przysp_tloka(n):
    return SKOK / 2 * (n * RPM) ** 2 * (1 + SKOK / 2 / KORB)  # m/s2 w GMP

def obroty_dla_przysp(a):
    return math.sqrt(a / (SKOK / 2 * (1 + SKOK / 2 / KORB))) / RPM

def moment(n, sufit):
    """Moment uzyteczny przy pelnym gazie; po mocy maks. spada liniowo do zera przy obrotach 'sufit' (bez obciazenia)."""
    if n <= 6700:
        return 28 + 12 * min(max((n - 3000) / 3700, 0), 1)
    if n <= N_MOCY:
        return 40 - 5 * (n - 6700) / (N_MOCY - 6700)
    return max(35 * (sufit - n) / (sufit - N_MOCY), -T_OPOR)

def sym(v, prog, stopniowy, hist, strefa, sufit, t_max=4.0):
    """v - km/h przy obrotach progu (bieg); None = kolo w powietrzu. Zwraca liste (t, obr/min, iskra, przysp. katowe)."""
    k = v / 3.6 / (prog * RPM) if v else 0
    J = J_WAL + (M * k * k if v else J_KOLO)
    w, t, odciecie, ak, wyn = (prog - 800) * RPM, 0., False, 0., []
    zm = prog - 800
    while t < t_max:
        if zm >= prog:
            odciecie = True
        elif zm < prog - hist:
            odciecie = False
        iskra = not odciecie
        if stopniowy and iskra:
            ak += min(max((zm - (prog - strefa)) / strefa, 0), 1)
            if ak >= 1:
                ak -= 1
                iskra = False
        opor = (CRR * M * 9.81 + 0.6 * CDA * (w * k) ** 2) * k
        a = ((moment(w / RPM, sufit) if iskra else -T_OPOR) - opor) / J
        w2 = math.sqrt(max(w * w + 4 * math.pi * a, 1))
        dt = 4 * math.pi / (w + w2)
        zm, w, t = 60 / dt, w2, t + dt
        wyn.append((t, w / RPM, iskra, a, k))
    return wyn

def ocena(*arg):
    r = sym(*arg)
    u = [x for x in r if x[0] > 2.0]
    przerwa = naj = szarp = 0
    for x in u:
        przerwa = 0 if x[2] else przerwa + 1
        naj, szarp = max(naj, przerwa), szarp + (przerwa == 3)
    sr, j, s = [], 0, 0.
    for i, x in enumerate(u):                                 # przyspieszenie usrednione w 60 ms
        s += x[3] * x[4]
        while x[0] - u[j][0] > 0.06:
            s -= u[j][3] * u[j][4]
            j += 1
        if x[0] - u[0][0] > 0.06:
            sr.append(s / (i - j + 1))
    n = arg[1]
    return dict(szczyt=max(x[1] for x in r), naj=naj, ms=naj * 60e3 / n, hz=szarp / (u[-1][0] - u[0][0]),
                zmiana=max(sr) - min(sr), pom=1 - sum(x[2] for x in u) / len(u))

def main():
    print('1. Tlok, skok 72 mm')
    for n in (N_MOCY, 9000, 9500, 10000, 10500):
        v, a = predkosc_tloka(n), przysp_tloka(n)
        print(f'  {n:6.0f} obr/min: srednia predkosc tloka {v:4.1f} m/s ({v*196.85:4.0f} ft/min), przyspieszenie w GMP {a/1000:4.1f} tys. m/s2 ({a*3.2808/1000:3.0f} tys. ft/s2)')
    print(f'  Jennings: 4000 ft/min przy {4000/196.85/2/SKOK*60:.0f} obr/min; drganie pierscieni 1,0 mm (138 tys. ft/s2) od {obroty_dla_przysp(138e3/3.2808):.0f}, 1,2 mm (106 tys.) od {obroty_dla_przysp(106e3/3.2808):.0f} obr/min')
    print('2. Odciecie: przekroczenie progu, najdluzsza przerwa, szarpniecia (przerwa >= 3 iskry), zmiana przyspieszenia motocykla w 60 ms')
    ok = True
    for prog, sufit, przyp in ((9500, 9700, (60, 80, None)), (9500, 10500, (60, 80, None)), (9500, 11500, (60, 80, None)), (5000, 10500, (32, 42, 63, None))):
        print(f'  prog {prog}, silnik bez obciazenia dochodzi sam do {sufit} obr/min')
        for v in przyp:
            opis = f'{v} km/h przy progu' if v else 'kolo w powietrzu'
            for naz, st, h in (('calkowite, powrot -200', False, 200), ('calkowite, powrot -50', False, 50), ('stopniowe 300, na progu calkowite', True, 200)):
                o = ocena(v, prog, st, h, 300, sufit)
                zm = f"{o['zmiana']:4.1f} m/s2" if v else '   -'
                print(f"    {opis:22s} {naz:34s} szczyt {o['szczyt']-prog:+5.0f}  przerwa {o['naj']:2d} iskier = {o['ms']:3.0f} ms  {o['hz']:4.1f}/s  {zm}  pominiete {o['pom']*100:3.0f} %")
                if st and v:
                    ok &= o['szczyt'] - prog <= ZAPAS_OBR
    print('OK' if ok else 'PRZEKROCZENIE PROGU')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
