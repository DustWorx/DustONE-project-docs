#!/usr/bin/env python3
"""Ogranicznik obrotow w dwusuwie (ECU-IGN-006, firmware.md C.2): czy silnik go potrzebuje i jak ma odcinac.

1. Obciazenie tloka i pierscieni przy wysokich obrotach (kryteria: G. Jennings, Two-Stroke Tuner's Handbook, 1973).
2. Symulacja obrot po obrocie: odciecie calkowite z histereza, stopniowe i plynne z trzymaniem obrotow (wybrane).
Zalozenia (Z64) do sprawdzenia w Fazie 8: krzywa momentu, bezwladnosc walu, opory; skok 72 mm z danych katalogowych 2015.
Kod wyjscia 1, gdy odciecie plynne przekracza prog o wiecej niz ZAPAS_OBR w ktoryms przypadku jazdy.
"""
import math
import sys
from collections import deque

RPM = math.pi / 30
SKOK, KORB = 0.072, 0.128              # m; dlugosc korbowodu - zalozenie (0,125-0,130)
M, CDA, CRR = 190., 0.60, 0.04         # kg z kierowca, m2, opor toczenia w terenie - zalozenia
J_WAL, J_KOLO = 0.008, 0.0027          # kg m2: wal z kolem magnesowym; tylne kolo w powietrzu sprowadzone na wal
T_OPOR = 8.                            # Nm, opory silnika bez iskry
N_MOCY = 8400.                         # obr/min mocy maks. (test 300 RR Race Edition 2024; dla 2015 brak danych)
ZAPAS_OBR = 100
# odciecie plynne (decyzja Pawla 27.12.2026); wartosci startowe, strojenie w Fazie 8
ODSTEP, STREFA, NAJWCZ = 100, 300, 800   # obr/min: trzymanie pod progiem, strefa regulacji, najwczesniejszy poczatek
T_WYPRZ, T_CALK = 0.10, 0.20           # s: wyprzedzenie z szybkosci narastania obrotow, czas calkowania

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

def sym(v, prog, tryb, sufit, t_max=4.0, start=-1500, wzm=1.0):
    """v - km/h przy obrotach progu (bieg); None = kolo w powietrzu. tryb: calk200, calk50, stop, plynny.
    wzm - sila pierwszego spalania po pominietej iskrze. Zwraca liste (t, obr/min, iskra, przysp. motocykla, czas obrotu)."""
    k = v / 3.6 / (prog * RPM) if v else 0
    J = J_WAL + (M * k * k if v else J_KOLO)
    zm = zp = prog + start
    w, t, dt, odciecie, ak, wyn, dn, calka, byla = zm * RPM, 0., 60 / zm, False, 0., [], 0., 0., True
    while t < t_max:
        if tryb == 'plynny':                                  # regulator: utrzymac prog - ODSTEP, uwzgledniajac szybkosc narastania
            dn += 0.4 * ((zm - zp) / dt - dn)
            e = (prog - ODSTEP - zm - T_WYPRZ * dn) / STREFA
            if zm < prog - NAJWCZ:
                u, calka = 1., 0.
            else:
                if 0 < e + calka < 1 or (e + calka >= 1 and e < 0) or (e + calka <= 0 and e > 0):
                    calka = min(max(calka + e * dt / T_CALK, 0), 1)
                u = min(max(e + calka, 0), 1)                 # odsetek iskier do wykonania
            ak += 1 - u
            iskra = zm < prog
            if ak >= 1:
                ak -= 1
                iskra = False
        else:
            if zm >= prog:
                odciecie = True
            elif zm < prog - (50 if tryb == 'calk50' else 200):
                odciecie = False
            iskra = not odciecie
            if tryb == 'stop' and iskra:
                ak += min(max((zm - (prog - STREFA)) / STREFA, 0), 1)
                if ak >= 1:
                    ak -= 1
                    iskra = False
        opor = (CRR * M * 9.81 + 0.6 * CDA * (w * k) ** 2) * k
        mom = (moment(w / RPM, sufit) + T_OPOR) * (1 if byla else wzm) - T_OPOR if iskra else -T_OPOR
        a = (mom - opor) / J
        byla = iskra
        w2 = math.sqrt(max(w * w + 4 * math.pi * a, 1))
        dt = 4 * math.pi / (w + w2)
        zp, zm, w, t = zm, 60 / dt, w2, t + dt
        wyn.append((t, w / RPM, iskra, a * k, dt))
    return wyn

def ocena(*arg, **kw):
    """szczyt ponad prog; dojscie - najwieksza zmiana przyspieszenia (srednia 60 ms) w ciagu 0,1 s w calym przebiegu;
    trzymanie - rozrzut tej sredniej po 2 s; najdluzsza przerwa po 2 s; pierwsza pominieta iskra wzgledem progu."""
    r, prog = sym(*arg, **kw), arg[1]
    sr, s, d, j = [], 0., 0., 0
    for x in r:
        s, d = s + x[3] * x[4], d + x[4]
        while d - r[j][4] > 0.06:
            s, d, j = s - r[j][3] * r[j][4], d - r[j][4], j + 1
        if x[0] > 0.06:
            sr.append((x[0], s / d))
    okno, dojscie = deque(), 0.
    for t, a in sr:
        okno.append((t, a))
        while t - okno[0][0] > 0.1:
            okno.popleft()
        dojscie = max(dojscie, max(b for _, b in okno) - min(b for _, b in okno))
    ust, przerwa, naj = [a for t, a in sr if t > 2], 0., 0.
    for x in r:
        if x[0] > 2:
            przerwa = 0. if x[2] else przerwa + x[4]
            naj = max(naj, przerwa)
    return dict(szczyt=max(x[1] for x in r) - prog, dojscie=dojscie, trzymanie=max(ust) - min(ust), ms=naj * 1e3,
                pierwsza=min((x[1] - prog for x in r if not x[2]), default=0))

TRYBY = (('calkowite, powrot -200', 'calk200'), ('calkowite, powrot -50', 'calk50'),
         ('stopniowe, od -300', 'stop'), ('plynne z trzymaniem obrotow', 'plynny'))
JAZDA = {9500: [(s, v) for s in (9700, 10500, 11500) for v in (60, 80)], 5000: [(10500, v) for v in (32, 42, 63)]}   # sufit, km/h

def main():
    print('1. Tlok, skok 72 mm')
    for n in (N_MOCY, 9000, 9500, 10000, 10500):
        v, a = predkosc_tloka(n), przysp_tloka(n)
        print(f'  {n:6.0f} obr/min: srednia predkosc tloka {v:4.1f} m/s ({v*196.85:4.0f} ft/min), przyspieszenie w GMP {a/1000:4.1f} tys. m/s2 ({a*3.2808/1000:3.0f} tys. ft/s2)')
    print(f'  Jennings: 4000 ft/min przy {4000/196.85/2/SKOK*60:.0f} obr/min; drganie pierscieni 1,0 mm (138 tys. ft/s2) od {obroty_dla_przysp(138e3/3.2808):.0f}, 1,2 mm (106 tys.) od {obroty_dla_przysp(106e3/3.2808):.0f} obr/min')
    print('2. Odciecie, pelny gaz: najgorszy bieg i sufit obrotow 9700-11500; w nawiasie z pierwszym spalaniem po przerwie mocniejszym o 30 %')
    ok = True
    for prog, przyp in JAZDA.items():
        print(f'  prog {prog} obr/min')
        for naz, tr in TRYBY:
            r1, r2 = ([ocena(v, prog, tr, s, wzm=z) for s, v in przyp] for z in (1.0, 1.3))
            p = [ocena(None, prog, tr, s) for s in sorted({s for s, _ in przyp})]
            m = lambda r, k: max(x[k] for x in r)
            print(f"    {naz:28s} dojscie {m(r1,'dojscie'):4.1f} ({m(r2,'dojscie'):4.1f}) m/s2  trzymanie {m(r1,'trzymanie'):4.1f} ({m(r2,'trzymanie'):4.1f}) m/s2  przerwa do {m(r1,'ms'):3.0f} ms"
                  f"  szczyt {m(r1,'szczyt'):+4.0f} ({m(r2,'szczyt'):+4.0f}), kolo w powietrzu {m(p,'szczyt'):+4.0f}  pierwsza pominieta {min(x['pierwsza'] for x in r1):+5.0f}")
            if tr == 'plynny':
                ok &= max(m(r1, 'szczyt'), m(r2, 'szczyt')) <= ZAPAS_OBR
    print('OK' if ok else 'PRZEKROCZENIE PROGU')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
