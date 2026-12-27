#!/usr/bin/env python3
"""Wal korbowy skladany (czop wciskany) a ogranicznik obrotow (O-079, firmware.md C.2.3): czy odcinanie iskry moze obrocic wal na czopie.

Moment w polaczeniu czopa liczony co 1 stopien walu: gaz (sprezanie, spalanie Wiebego), bezwladnosc tloka,
kolo magnesowe po jednej stronie, naped po drugiej (luz, sprezystosc, sprzeglo cierne, motocykl).
Polaczenie: polowa momentu gazu i bezwladnosci na kazda tarcze, wiec czop przenosi
  M = lam*J*alfa - T/2      (lam - udzial bezwladnosci po stronie kola magnesowego).
Wymiary czopa Bety nieznane - zalozenia Z65; wynik to porownanie przypadkow, nie nosnosc wyrobu.
Kod wyjscia 1, gdy odcinka w najgorszym zestawie zalozen zostawia mniej niz 1,3-krotny zapas do najslabszego polaczenia.
"""
import math
import sys

R, L = 0.036, 0.128                    # m, polowa skoku 72 mm, korbowod (zalozenie)
D = 0.072
AT, VS = math.pi * D * D / 4, math.pi * D * D / 4 * 2 * R
EPS, EVO = 12.0, 95.0                  # stopien sprezania geometryczny, otwarcie okna wydechu st. po GMP (zalozenia)
M_PS = 0.35                            # kg, tlok, sworzen, gorna czesc korbowodu
J, LAM = 0.008, 0.65                   # kg m2 caly wal; udzial strony kola magnesowego
T_OPOR = 8.                            # Nm
LUZ, K_NAP = math.radians(15), 60.     # luz i sztywnosc napedu sprowadzone na wal (skrzynia, lancuch, opona)
T_SPRZ = 80.                           # Nm na wale - sprzeglo zaczyna sie slizgac (ok. 2 x moment maks.)
WZM = 1.3                              # czysty wsad po pominietej iskrze - mocniejsze spalanie (zalozenie)
KROK = 360
TH = [2 * math.pi * i / KROK for i in range(KROK)]   # 0 = GMP

def wsp(th):
    s, c = math.sin(th), math.cos(th)
    q = math.sqrt(L * L - R * R * s * s)
    return R * (1 - c) + L - q, R * s + R * R * s * c / q      # x od GMP, dx/dth
X = [wsp(t) for t in TH]
DD = [(wsp(t + 1e-4)[1] - wsp(t - 1e-4)[1]) / 2e-4 for t in TH]

def cisnienie(iskra, imep, zaplon=11., czas=45.):
    """Cisnienie w cylindrze [Pa] wzgledem karteru co 1 st.; cieplo dobrane do sredniego cisnienia uzytecznego imep."""
    vc = VS / (EPS - 1)
    v = [vc + AT * x for x, _ in X]
    p0 = 1.5e5 if iskra is not None else 1.0e5
    a, b = int(EVO), 360 - int(EVO)
    def cykl(q):
        p = [1.0e5] * KROK
        pp = p0
        for i in list(range(b, 360)) + list(range(0, a)):
            k = (i + 1) % 360
            f = lambda d: 1 - math.exp(-5 * max(min((d + zaplon) / czas, 1), 0) ** 3)
            d0 = i - 360 if i > 180 else i
            dq = q * (f(d0 + 1) - f(d0))
            pp = pp * (v[i] / v[k]) ** 1.32 + 0.32 * dq / v[k]
            if k < a or k >= b:
                p[k] = pp
        return p
    if not iskra:
        return cykl(0.)
    lo, hi = 0., 3000.
    for _ in range(30):
        q = (lo + hi) / 2
        p = cykl(q)
        w = sum(p[i] * AT * X[i][1] for i in range(KROK)) * 2 * math.pi / KROK
        lo, hi = (q, hi) if w < imep * VS else (lo, q)
    return p

def moment_gazu(p):
    return [(p[i] - 1.0e5) * AT * X[i][1] for i in range(KROK)]

def nosnosc(d, szer, wcisk, mi, D_ot):
    """Moment cierny polaczenia wciskanego wokol osi czopa [Nm]; czop pelny, ta sama stal (wzor Lamego)."""
    p = wcisk / d * 2.1e11 / 2 * (1 - (d / D_ot) ** 2)
    return mi * p * math.pi * d * d * szer / 2, p

def sym(prog, v_kmh, tryb, ind, t_max=2.2, start=-250, strefa=300):
    """Zwraca: maks |M| czopa, maks moment napedu, uderzen o luz /s, odsetek pominietych iskier."""
    Tz, T0 = ind
    k = v_kmh / 3.6 / (prog * math.pi / 30)
    Jm, opor = 190 * k * k, (0.04 * 190 * 9.81 + 0.36 * (v_kmh / 3.6) ** 2) * k
    w = wm = (prog + start) * math.pi / 30
    fi, t, i = opor / K_NAP + LUZ / 2, 0., 0           # skrecenie napedu
    mx = tn = 0.
    ud = n_isk = n_obr = 0
    odc, ak, zm, t_ost, iskra, styk, wzm = False, 0., prog + start, 0., True, 1, 1.
    while t < t_max:
        if i % KROK == 180:                             # nowy obrot (DMP) - decyzja z okresu poprzedniego
            zm = 60 / (t - t_ost) if t_ost else zm
            t_ost = t
            byla = iskra
            if tryb == 'gaz':                           # kierowca zamyka i otwiera gaz 2 razy na sekunde
                iskra = (t * 2) % 1 < 0.7
            elif tryb != 'bez':
                if zm >= prog: odc = True
                elif zm < prog - (50 if tryb == 'calk50' else 200): odc = False
                iskra = not odc
                if tryb == 'stop' and iskra:
                    ak += min(max((zm - prog + strefa) / strefa, 0), 1)
                    if ak >= 1: ak, iskra = ak - 1, False
            wzm = 1. if byla else WZM                 # pierwsze spalanie po przerwie jest mocniejsze
            if t > 0.4: n_obr += 1; n_isk += iskra
        g = i % KROK
        x1, x2 = X[g][1], DD[g]
        Tb = -M_PS * w * w * x1 * x2
        T = (T0[g] + wzm * (Tz[g] - T0[g]) if iskra else T0[g]) + Tb
        s = fi - LUZ / 2 if fi > LUZ / 2 else fi + LUZ / 2 if fi < -LUZ / 2 else 0.
        Tn = max(min(K_NAP * s + 0.15 * (w - wm) * (s != 0), T_SPRZ), -T_SPRZ)
        a = (T - Tn - T_OPOR) / (J + M_PS * x1 * x1)
        M = LAM * J * a - T / 2
        dt = 2 * math.pi / KROK / w
        if t > 0.4:
            mx, tn = max(mx, abs(M)), max(tn, abs(Tn))
            if s and not styk: ud += 1
        styk = 1 if s else 0
        w += a * dt
        wm += (Tn - opor) / Jm * dt
        if abs(Tn) < T_SPRZ: fi += (w - wm) * dt         # przy poslizgu sprzegla skrecenie stoi
        t += dt; i += 1
    return mx, tn, ud / (t_max - 0.4), 1 - n_isk / max(n_obr, 1)

def na_poslizgu(ind_z, n, znak):
    """Najwiekszy moment w czopie, gdy naped ciagnie wal momentem poslizgu sprzegla (strzal ze sprzegla +, szarpniecie od kola -)."""
    w, mx = n * math.pi / 30, 0.
    for g in range(KROK):
        T = ind_z[g] - M_PS * w * w * X[g][1] * DD[g]
        mx = max(mx, abs(LAM * J * (T - znak * T_SPRZ - T_OPOR) / (J + M_PS * X[g][1] ** 2) - T / 2))
    return mx

PUNKTY = ((9500, 60, 22), (5000, 42, 34))          # prog, km/h, moment uzyteczny Nm (Z64)
RODZAJE = (('pelny gaz bez odcinki', 'bez'), ('kierowca zamyka i otwiera gaz', 'gaz'), ('odcinka calkowita, powrot -200', 'calk200'),
           ('odcinka calkowita, powrot -50', 'calk50'), ('odcinka stopniowa', 'stop'))
ROZRZUT = ((0.50, 15, 60), (0.65, 15, 60), (0.65, 30, 60), (0.65, 15, 300), (0.75, 15, 60), (0.75, 30, 300))   # udzial, luz st., sztywnosc

def main():
    global LAM, LUZ, K_NAP
    print('1. Nosnosc polaczenia czopa (Z65: srednica 22-26 mm, szerokosc 16-18 mm, wcisk 0,05-0,09 mm, tarcie 0,10-0,15, bez kleju)')
    nos = [nosnosc(*x)[0] for x in ((0.022, 0.016, 5e-5, 0.10, 0.045), (0.024, 0.017, 7e-5, 0.12, 0.050), (0.026, 0.018, 9e-5, 0.15, 0.055))]
    print('   najslabsze / srednie / mocne zalozenia: ' + ' / '.join(f'{x:.0f}' for x in nos) + ' Nm')
    naj = 0.
    for prog, v, me in PUNKTY:
        imep = (me + T_OPOR) * 2 * math.pi / VS
        pz, ps = cisnienie(True, imep, 11 if prog > 7000 else 16), cisnienie(True, 0.0)
        ind = moment_gazu(pz), moment_gazu(ps)
        w = prog * math.pi / 30
        fb = M_PS * w * w * R * (1 + R / L)
        print(f'2. {prog} obr/min, {v} km/h: cisnienie {max(pz)/1e5:.0f} bar ze spalaniem, {max(ps)/1e5:.0f} bar bez iskry; moment gazu {max(ind[0]):.0f} / {max(ind[1]):.0f} Nm')
        print(f'   rozciaganie korbowodu w GMP: {max(fb-(pz[0]-1e5)*AT,0)/1000:.1f} kN ze spalaniem, {max(fb-(ps[0]-1e5)*AT,0)/1000:.1f} kN bez iskry, {max(fb-(ps[0]/2.5-1e5)*AT,0)/1000:.1f} kN przy zamknietym gazie')
        tab = {tr: [] for _, tr in RODZAJE}
        sl = []
        for LAM, luz, K_NAP in ROZRZUT:
            LUZ = math.radians(luz)
            for _, tr in RODZAJE:
                tab[tr].append(sym(prog, v, tr, ind, t_max=1.4, start=-600 if tr == 'bez' else -250)[0])
            sl.append(max(na_poslizgu(ind[0], prog, 1), na_poslizgu(ind[0], prog, -1)))
        for naz, tr in RODZAJE:
            print(f'   {naz:34s} czop {min(tab[tr]):4.0f}-{max(tab[tr]):3.0f} Nm')
        print(f'   {"naped na granicy poslizgu sprzegla":34s} czop {min(sl):4.0f}-{max(sl):3.0f} Nm')
        naj = max(naj, *(max(tab[t]) for t in ('calk200', 'calk50', 'stop')))
    LAM, w = 0.65, 9500 * math.pi / 30
    print('3. Zatarcie z 9500 obr/min, sredni moment na zatrzymanie strony kola magnesowego: ' +
          ', '.join(f'w {st} st. {LAM*J*w*w/2/math.radians(st):.0f} Nm' for st in (360, 90, 30)))
    print(f'Najwieksze obciazenie czopa od odcinki {naj:.0f} Nm = {100*naj/nos[0]:.0f} % najslabszego i {100*naj/nos[1]:.0f} % sredniego polaczenia')
    ok = naj * 1.3 <= nos[0]
    print('OK' if ok else 'ZA MALY ZAPAS')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
