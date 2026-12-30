#!/usr/bin/env python3
"""Zapłon wariantu A: wzorcowy zapis zasady (firmware.md C.1.3–C.1.8) i jej próby na modelu płytki.

Klasa Zaplon to zasada krok po kroku — wzorzec dla firmware i dla próby na stole (proces.md 3.1). Klasa Plytka to uzwojenie wzbudzające
i arkusz 3.1: Q3103 zwiera uzwojenie, D3101 ładuje kondensator, Q3102 to ogranicznik, dioda w Q3103 przewodzi prąd ujemny.
Dane: scripts/dane/pomiary_zaplonu.npz — uzwojenie i czujnik wału Bety 300 RR 2015 bez fabrycznego CDI (30.12.2026: kopnięcia, słabe
kopnięcia, kopnięcia z rezystorem, koło ręką w przód i w tył, rozrusznik) oraz chwile wypustu na pracującym silniku (2.12.2026).
Czujnik wału przeliczony na zdarzenia z MAX9926 (F1/R1 = początek i koniec ujemnego impulsu, F2/R2 = dodatniego) dla 6 skrajnych
egzemplarzy, z R4109 1 kΩ (arkusz 4.1 rew. E); rozrusznik także z drganiami × 1,5 i × 2.

A. Zmierzone kopnięcia, rozrusznik, koło w przód i w tył. B. Filtr rozrusznika. C. Zmierzone obroty pracującego silnika.
D. Stałe obroty 700–10 500. E. Pojedyncze usterki. Kąty: + = za wcześnie. Kod wyjścia 1 przy przekroczeniu granic. Wymaga numpy; ok. 20 s.
"""
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

DANE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dane', 'pomiary_zaplonu.npz')

# --- progi zasady (decyzje Pawła 30.12.2026)
U_POCZ, U_KON = 8., 4.                    # V: początek i koniec impulsu uzwojenia
U_CEL = 250.                              # V: ECU kończy ładowanie kondensatora
U_SKOK, T_TEST = 5., 50e-6                # test kierunku: skok napięcia po puszczeniu uzwojenia, czas obserwacji
X_WOLNO = 12.5e-3                         # X dłuższy = poniżej 1200 obr/min: iskra na końcu wypustu
X_STOI = 60e-3                            # tyle bez impulsu albo bez końca wypustu = wał stał, liczenie od nowa
T_WYP = .2                                # wypusty rzadziej = poniżej 300 obr/min, uzwojenie daje za mało: brak impulsów nie jest usterką
X_HAM = 1.15                              # X dłuższy o ponad 15 % niż w poprzednim obrocie = hamowanie: iskra na końcu wypustu
ROZ_WYP, ROZ_1, ROZ_T = .88, .25, 5e-4    # tylko przy rozruszniku: najkrótszy wypust wobec poprzedniego; pierwszy wobec X; koniec musi trwać [s]
# --- kalibracja silnika (krok 7)
KAT_F1, KAT_F2 = 32.3, -.4                # st. przed GMP: początek i koniec wypustu
MAPA = (2000, 3000, 5000, 6000, 7200), (17, 16, 16, 14, 11)      # C.2.1
# --- czasy ładowania: stałe kąty wału liczone z X (X = 90°)
T_ZW, K_ZW = 4e-3, .16                    # zwarcie na początku impulsu: 0,16 X (14°), najwyżej 4 ms
X_BEZ_ZW = 3e-3                           # X krótszy (powyżej 5000 obr/min): ładowanie bez wcześniejszego zwarcia
K_TRZ = .42, .55                          # zwarcie po naładowaniu do 0,42 X (38°) od początku impulsu; powyżej 1200 obr/min 0,55 X (50°)
K_PON = .1                                # prąd jeszcze płynie: trzymać dalej 0,1 X (9°)
T_SPR = 100e-6                            # tyle bez skoku = prąd wygasł, czekać na następny impuls
# --- tor
T_OP = 20e-6                              # próbka 5 µs + Q3103 15 µs
T_GLUCHY = 100e-6                         # po własnej iskrze czujnik wału pomijany
I_BR, I_POD = .03, .05                    # A: prąd bramki i podtrzymania TN3050H
T_FILTR = 4.7e-6                          # filtr EXC_V_SENSE


def lin(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    for a, b, p, q in zip(xs, xs[1:], ys, ys[1:]):
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return ys[-1]


mapa = lambda n: lin(n, *MAPA)


class Plytka:
    """Uzwojenie (SEM e, L, R) i blok CDI. u = napięcie uzwojenia, V = kondensator, i = prąd uzwojenia."""

    def __init__(s, L=.09, R=13.9, C=.94e-6, skala=1., prog=300., q3103=None):
        s.L, s.R, s.C, s.skala, s.prog, s.q3103 = L, R, C, skala, prog, q3103            # q3103: None = słucha programu, True/False = usterka
        s.i = s.V = s.q = s.uf = s.i_max = 0.
        s.ogr = False

    def krok(s, e, zwarte, dt):
        e *= s.skala
        i = s.i
        zwarte = zwarte if s.q3103 is None else s.q3103
        if zwarte:
            s.ogr, s.q, s.i, u = False, 0., i + (e - (s.R + .2) * i) / s.L * dt, 0.
        elif i > 0 or e > s.V + .9 or s.ogr and e > 1.:
            if s.ogr:
                u = 1.
            elif s.q < 5e-8 and i > 0:                                # najpierw ładunek wyjściowy Q3103 (ok. 50 nC do 5 V)
                s.q += i * dt
                u = 2. * s.q / 5e-8
            else:
                u = s.V + .9
                s.V += max(i, 0.) * dt / s.C
                if s.V >= s.prog and i > I_BR:
                    s.ogr, s.q = True, 0.
            i += (e - s.R * i - u) / s.L * dt
            if s.ogr and i < I_POD and e < 0:
                s.ogr = False
            if i <= 0:
                i, s.ogr = 0., False
            s.i = i
        elif i < 0 or e < -.9:
            u, s.i, s.ogr = -.9, min(i + (e - s.R * i + .9) / s.L * dt, 0.), False
        else:
            s.i, u, s.ogr, s.q = 0., e, False, 0.
        s.i_max = max(s.i_max, abs(s.i))
        s.uf += (max(u, 0.) - s.uf) * dt / (T_FILTR + dt)
        return s.uf

    def iskra(s):
        s.V, s.ogr = 0., s.i > .03


class Zaplon:
    """Zasada zapłonu. czuj() — zdarzenie czujnika wału, adc() — każda próbka uzwojenia i kondensatora; adc() zwraca True = iskra teraz."""

    def __init__(s, rozrusznik=False):
        s.rozr, s.puszczony = rozrusznik, False                       # przycisk START wciśnięty; właśnie puszczony
        s.faza, s.zwarte = 'czeka', False                             # faza ładowania; stan Q3103
        s.imp, s.n_imp, s.n_od = [], 0, 0                             # początki impulsów; ile od ostatniego wypustu; ile bez żadnego sygnału czujnika (DTC-IGN-01)
        s.X = s.XF = s.X_pop = None                                   # odstęp dwóch ostatnich impulsów; ten sam zapamiętany na początku wypustu; z poprzedniego obrotu
        s.F1 = s.F2 = None                                            # początek i koniec bieżącego wypustu
        s.plan, s.po_mapie = None, False                              # chwila iskry z mapy; iskra z mapy już padła
        s.wyp3, s.dobry = [], False                                   # długości 3 ostatnich wypustów / X; czy poprzedni obrót był dobry
        s.wyp_pop = 0.                                                # długość poprzedniego wypustu / X (filtr rozrusznika)
        s.p1 = s.p2 = None                                            # poprzedni wypust: początek i sprawdzany koniec
        s.naj = 0., 0.                                                # najdłużej trwający koniec poprzedniego wypustu: (jak długo trwał, długość / X)
        s.d1, s.d2, s.dn, s.Xw = None, None, (0., 0.), None           # to samo w sekundach, bez warunku synchronizacji: X z długości wypustu
        s.od_dobrego, s.bez_imp, s.kody = 0, 0, []                    # impulsy od ostatniego dobrego wypustu (DTC-IGN-02); wypusty od ostatniego impulsu (DTC-IGN-08); zapisane kody
        s.t_kon = s.t_zero = s.t_nast = s.t_zw = s.t_test = 0.
        s.t_iskry, s.V_pop, s.t_pop = -1., 0., -1.
        s.wynik, s.z_mapy = [], []                                    # do prób: (chwila, decyzja, F1, długość, impulsy, X); (chwila, kąt z mapy)

    # --- wypust
    def czuj(s, t, z):
        if t < s.t_iskry + T_GLUCHY:
            return
        s._mierz_wypust(t, z)
        if z == 'F1':
            if s.F1 is None and s.X and s.n_imp > 1 and t - s.imp[-1] < s.X:      # synchronizacja: wypust zaraz po impulsie
                s._poczatek(t)
        elif z == 'F2' and s.F1:
            s.F2 = t
        elif z == 'R2':
            s.F2 = None                                               # koniec był fałszywy
            if s.faza == 'test':
                s.zwarte, s.faza, s.t_nast = True, 'trzyma', 0.

    def _poczatek(s, t):
        if s.p1 and s.naj[1] and t - s.p1 > s.X:                      # długość poprzedniego wypustu: koniec, który trwał najdłużej
            s.wyp_pop = s.naj[1]
            s.wyp3 = (s.wyp3 + [s.wyp_pop])[-3:] if s.dobry else []
        X = s.XF = s._x()
        s.F1 = s.p1 = t
        s.F2 = s.p2 = s.plan = None
        s.naj, s.po_mapie = (0., 0.), False
        cztery = s.n_imp == 4 and X == s.X
        s.dobry = cztery and X <= 1.3 * X_WOLNO
        if cztery and X <= X_WOLNO and s.wyp3 and X <= X_HAM * s.X_pop:            # iskra z mapy, odliczona od początku wypustu
            kat = mapa(15. / X)
            wyp = sorted(s.wyp3)[len(s.wyp3) // 2]
            s.plan = t + wyp * X * (KAT_F1 - kat) / (KAT_F1 - KAT_F2), kat
        s.X_pop = X

    def _koniec(s, t):
        """Koniec wypustu potwierdzony (trwa ≥ 20 µs)."""
        if s.plan or s.po_mapie:
            s._zapisz_koniec(t)
            return s._zamknij(t, 'mapa')
        if s.rozr or s.puszczony and s.XF > X_WOLNO:
            if s.XF > X_WOLNO and s.F2 - s.F1 < s.XF * (ROZ_WYP * s.wyp_pop or ROZ_1):
                s.F2 = None                                           # drgania rozrusznika: za wcześnie na koniec wypustu
                return
        if s.puszczony and s.XF > X_WOLNO:
            return s._zamknij(t, 'bez iskry')                         # pierwszy wypust po puszczeniu przycisku
        s.zwarte, s.faza, s.t_test = False, 'test', t                 # puścić uzwojenie i patrzeć, w którą stronę płynie prąd

    def _zamknij(s, t, co):
        s.wynik.append((t, co, s.F1, (s.F2 or t) - s.F1, s.n_imp, s.XF))
        if s.n_imp == 4 and co not in ('bez końca', 'tył'):
            s.od_dobrego = 0
        s.n_imp = sum(i > s.F1 for i in s.imp[-4:]) if co == 'bez końca' else 0      # czujnik zanikł: liczyć od początku wypustu
        s.F1 = s.F2 = None
        s.puszczony = False

    def _mierz_wypust(s, t, z):
        if z == 'F1':
            s.n_od = 0                                                # czujnik daje sygnał, choćby odrzucony
        if z == 'F1' and (not s.d1 or t - s.d1 > 2. * max(s.dn[1], 1e-3)):
            s.bez_imp = s.bez_imp + 1 if s.d1 and t - s.d1 < T_WYP else 0
            if s.bez_imp == 4:                                        # trzy obroty bez ani jednego impulsu
                s.kody.append('DTC-IGN-08')
            s.d1, s.d2, s.dn = t, None, (0., 0.)
        if z == 'F2':
            s.p2 = t
            s.d2 = s.d2 or s.d1 and t
        elif z == 'R2':
            if s.p2 and s.p1:
                s.naj = max(s.naj, (t - s.p2, (s.p2 - s.p1) / s.XF))
            if s.d2:
                s.dn, s.d2 = max(s.dn, (t - s.d2, s.d2 - s.d1)), None
                if s.dn[0] >= .1 * s.dn[1] and s.dn[1] >= 4e-4:
                    s.Xw = s.dn[1] * 90. / (KAT_F1 - KAT_F2)
            s.p2 = None

    def _zapisz_koniec(s, t):
        s.naj = max(s.naj, (t - s.F2, (s.F2 - s.F1) / s.XF))          # koniec uznany, choć czujnik po iskrze jest pomijany
        s.Xw = (s.F2 - s.F1) * 90. / (KAT_F1 - KAT_F2)

    def _x(s):
        """X do czasów: nie dłuższy niż 1,3 × to, co wynika z ostatniego wypustu — zgubiony impuls nie wydłuża zwarcia."""
        X = s.X or .02
        return min(X, 1.3 * s.Xw) if s.Xw else X

    # --- ładowanie i test kierunku
    def adc(s, t, u, V):
        dV = (V - s.V_pop) / (t - s.t_pop) if t > s.t_pop else 0.
        s.V_pop, s.t_pop = V, t
        X, f = s._x(), s.faza
        w_wypuscie = s.F1 is not None and not s.plan and not s.po_mapie            # wypust bez iskry z mapy: uzwojenie zwarte do końca
        if s.plan and t >= s.plan[0]:
            s.z_mapy.append(s.plan)
            s.plan, s.po_mapie, s.V_pop, s.t_iskry = None, True, 0., t
            return True
        if f == 'test':
            if u > U_SKOK:                                            # prąd płynie do kondensatora: wał się cofa
                s._zamknij(t, 'tył')
                s._trzymaj(t)
            elif t - s.t_test >= T_TEST and t - s.F2 >= ROZ_T * s.rozr:
                s._zapisz_koniec(t)
                s._zamknij(t, 'ISKRA')
                s._pusc()
                s.V_pop, s.t_iskry = 0., t
                return True
            return False
        if f == 'czeka':
            if w_wypuscie:
                s._zewrzyj()
            elif u > U_POCZ:
                s._impuls(t, V)
        elif f == 'zwiera':
            if w_wypuscie:
                s._zewrzyj()
            elif t >= s.t_kon:
                s.zwarte, s.faza, s.t_kon, s.t_zw = False, 'ładuje', t, 0.
        elif f == 'ładuje':
            if s.t_zw:
                if t >= s.t_zw:
                    s._trzymaj(t)
            elif V + max(dV, 0.) * T_OP >= U_CEL or w_wypuscie and t - s.t_kon > 5e-5:
                s.t_zw = t + T_OP
            elif t - s.t_kon > 5e-5 and u < U_KON:
                s._pusc()
        elif f == 'trzyma':
            if not w_wypuscie and t >= s.t_nast:
                s.zwarte, s.faza, s.t_kon = False, 'sprawdza', t
        elif f == 'sprawdza':
            if w_wypuscie or u > U_SKOK:
                s.zwarte, s.faza, s.t_nast = True, 'trzyma', t + K_PON * X
            elif t - s.t_kon >= T_SPR:
                s.faza = 'czeka'
        elif f == 'po':
            if w_wypuscie and s.XF > X_WOLNO:
                s._zewrzyj()
            elif u >= U_KON:
                s.t_zero = 0.
            elif not s.t_zero:
                s.t_zero = t
            elif t - s.t_zero >= max(3e-5, .02 * X):
                s.faza = 'czeka'
        if s.F1 and t > s.F1 + (X_STOI if s.XF > X_WOLNO else s.XF):
            s._zamknij(t, 'bez końca')
        elif s.F2 and s.faza != 'test' and (w_wypuscie or t >= s.F2 + max(2e-5, .005 * s.XF)):
            s._koniec(t)
        return False

    def _impuls(s, t, V):
        s.X = t - s.imp[-1] if s.imp and t - s.imp[-1] < X_STOI else None
        if s.X is None:                                               # wał stał: wszystko od nowa
            s.n_imp, s.n_od, s.wyp3, s.wyp_pop, s.p1 = 0, 0, [], 0., None
        s.imp.append(t)
        s.bez_imp = 0
        s.n_imp += 1
        s.n_od += 1
        s.od_dobrego = s.od_dobrego + 1 if s.X and s.X <= X_WOLNO else 0        # DTC-IGN-02 nie poniżej 1200 obr/min: rozruch, cofnięcie, zgaśnięcie
        if s.n_od > 8:
            s.Xw = None                                               # dwa obroty bez sygnału
            if s.n_od == 9 and (s.od_dobrego or s.rozr):              # powyżej 1200 obr/min albo przy wciśniętym START
                s.kody.append('DTC-IGN-01')                           # samo kopnięcie: wał kołysze się między sprężaniami bez wypustu
        elif s.od_dobrego == 13:                                      # dwa pełne obroty bez ani jednego dobrego wypustu
            s.kody.append('DTC-IGN-02')
        X = s._x()
        if V >= U_CEL - 5:
            s._trzymaj(t)
        elif X > X_BEZ_ZW:
            s.zwarte, s.faza, s.t_kon = True, 'zwiera', t + min(T_ZW, K_ZW * X)
        else:
            s.faza, s.t_kon, s.t_zw = 'ładuje', t, 0.

    def _zewrzyj(s):
        s.zwarte, s.faza, s.t_nast = True, 'trzyma', 0.

    def _trzymaj(s, t):
        s.zwarte, s.faza = True, 'trzyma'
        s.t_nast = s.imp[-1] + K_TRZ[s._x() <= X_WOLNO] * s._x()

    def _pusc(s):
        s.zwarte, s.faza, s.t_zero = False, 'po', 0.


# ---------------------------------------------------------------- próby
TORY = dict(), dict(L=.08, R=20., C=.99e-6, skala=.95), dict(L=.10, C=.89e-6, skala=1.05)
_d = {}


def dane():
    if not _d:
        with np.load(DANE) as z:
            _d.update({k: z[k] for k in z.files})
    return _d


def sygnaly(X, dt, prog=None):
    """Z położenia wału X [st., 13,9 = GMP] robi SEM uzwojenia i zdarzenia MAX9926."""
    d = dane()
    w = np.gradient(X, dt) / 6
    e = w * np.interp(X % 90, np.arange(360) / 4 + .125, d['sem'], period=90)
    v = w * np.interp((X + 180) % 360 - 180, np.arange(720) / 8 - 45 + 1 / 16, d['vr'], left=0, right=0)
    return w, e, v, zdarzenia(v, w, dt, prog)


def zdarzenia(v, w, dt, prog=None):
    E = []
    for znak, k in ((-1, '1'), (1, '2')):
        y = znak * v
        pr = np.maximum(.62, .0055 * w) if prog is None else np.full(len(v), prog)      # próg rośnie z sygnałem: 1/3 poprzedniego szczytu
        for i in np.flatnonzero((y[1:] > pr[1:]) != (y[:-1] > pr[:-1])) + 1:
            E.append((i * dt, ('F' if y[i] > pr[i] else 'R') + k))
    return sorted(E)


def jedz(e, E, tor, dt, rozrusznik=False, puszczony=None, dodaj=None, przy_iskrze=(), pomin=range(0)):
    """Program na płytce. Zwraca (Zaplon, [(chwila iskry, napięcie kondensatora)])."""
    z, k, w, ex = Zaplon(rozrusznik), 0, [], []
    for j, x in enumerate(e):
        t = j * dt
        u = tor.krok(x, z.zwarte, dt)
        if dodaj and dodaj[0] <= t < dodaj[1] and not z.zwarte:
            u = max(u, 60.)
        if puszczony is not None and t >= puszczony:
            z.puszczony, z.rozr, puszczony = True, False, None
        while k < len(E) and E[k][0] <= t:
            z.czuj(*E[k])
            k += 1
        while ex and ex[0][0] <= t:
            z.czuj(*ex.pop(0))
        if z.adc(t, u, tor.V):
            w.append((t, tor.V))
            if len(w) not in pomin:                                   # ogranicznik obrotów: chwila iskry liczona, iskry nie ma
                tor.iskra()
            ex = [(t + q, c) for q, c in przy_iskrze]
    return z, w


ZAPISY = ('kop_1', 'kop_2', 'kop_3', 'slabe_1', 'slabe_2', 'slabe_3', 'slabe_4', 'rez_1', 'rez_2', 'rez_3', 'przod_1', 'przod_2',
          'rozr_1', 'rozr_2', 'tyl_1', 'tyl_2')
COFA = 'slabe_1', 'slabe_2', 'slabe_3', 'tyl_1', 'tyl_2'                # wał ani razu nie przechodzi wypustu do przodu z iskrą
OP = {'kop': 'kopnięcie', 'slabe': 'słabe kopnięcie', 'rez': 'kopnięcie, rezystor 16,3 Ω', 'przod': 'koło ręką w przód', 'rozr': 'rozrusznik', 'tyl': 'koło ręką w tył'}


def zapis(a):
    """Zapis oscyloskopu × egzemplarz MAX9926 × tor; filtr = (granica wypustu, czas końca) rozrusznika."""
    n, ek, m, szum, filtr = a
    global ROZ_WYP, ROZ_1, ROZ_T
    ROZ_WYP, ROZ_1, ROZ_T = filtr or (.88, .25, 5e-4)
    d = dane()
    e = np.cumsum(d['e_' + n].astype(np.int32)) * .05
    e = np.interp(np.arange(len(e) * 2) / 2, np.arange(len(e)), e).tolist()
    E = [(float(t), 'F1 R1 F2 R2'.split()[z]) for t, z in zip(d[f't_{n}{szum}_{ek}'], d[f'z_{n}{szum}_{ek}'])]
    pus = .75 - float(d['t0_' + n]) if n == 'rozr_2' else None
    z, w = jedz(e, E, Plytka(**TORY[m]), 1e-5, n[:4] == 'rozr', pus)
    return a, z.wynik, w, z.kody


def jazda(a):
    """Zmierzone chwile wypustu pracującego silnika -> ruch wału z falowaniem w obrocie -> błąd kąta iskier z mapy."""
    n, am0 = a
    tk, dt = dane()['w_' + n], 5e-6
    tk = np.concatenate([tk[0] - (tk[1] - tk[0]) * np.arange(4, 0, -1), tk, tk[-1] + (tk[-1] - tk[-2]) * np.arange(1, 3)])
    X = pchip(tk, 360 * np.arange(len(tk)) - 16.1, np.arange(tk[0], tk[-1], dt))
    am = am0 * np.minimum(1., 700 / (np.gradient(X, dt) / 6)) ** .6
    X = X - np.degrees(am * np.sin(np.radians(X - 13.9))) - np.degrees(am * .5)
    w, e, _, E = sygnaly(X, dt)
    return n, bledy(*jedz(e.tolist(), E, Plytka(), dt), X, dt, w)


def pchip(x, y, xi):
    h, s = np.diff(x), np.diff(y) / np.diff(x)
    d = np.empty(len(x))
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    d[1:-1], d[0], d[-1] = (w1 + w2) / (w1 / s[:-1] + w2 / s[1:]), s[0], s[-1]
    i = np.clip(np.searchsorted(x, xi) - 1, 0, len(h) - 1)
    t = xi - x[i]
    return y[i] + t * (d[i] + t * ((3 * s[i] - 2 * d[i] - d[i + 1]) / h[i] + t * (d[i] + d[i + 1] - 2 * s[i]) / h[i] ** 2))


def bledy(z, w, X, dt, wn):
    """(iskry z mapy: błąd kąta, obroty; iskry na końcu wypustu: kąt; napięcia)."""
    kat = lambda t: 13.9 - ((np.interp(t / dt, np.arange(len(X)), X) + 180) % 360 - 180)
    b = [(kat(t) - k, wn[int(t / dt)]) for t, k in z.z_mapy]          # chwila zlecona timerowi, bez kroku symulacji
    k = [kat(t) for t, _ in w if not any(t - dt <= q <= t for q, _ in z.z_mapy)]
    return b, k, [v for _, v in w], z.kody


def stale(a):
    n, am, m, pomin = a
    dt, obr = 1e-5 if n < 1200 else 5e-6, 24
    r = np.random.default_rng(n)
    N, hk = int(obr * 60 / n / dt) + 1, 1 + .01 * r.standard_normal(obr + 3)
    X, x = np.empty(N), 60.
    for k in range(N):                                                # najwolniej w GMP, losowo 1 % na obrót
        X[k] = x
        x += 6. * n * hk[int(x // 360)] * (1 - am * np.cos(np.radians(x - 13.9))) * dt
    w, e, _, E = sygnaly(X, dt)
    tor = Plytka(**TORY[m])
    z, isk = jedz(e.tolist(), E, tor, dt, pomin=range(6, 18) if pomin else range(0))
    b, k, V, kody = bledy(z, isk, X, dt, w)
    return n, b[2:], V[4:], len(isk), sum(c == 'F1' for _, c in E), kody, tor.i_max, pomin


USTERKI = ('bez usterki', 'brak 1 impulsu', 'brak 2 impulsów', 'fałszywy impuls 20 µs', 'fałszywy impuls 300 µs', 'czujnik zanika w wypuście', 'czujnik martwy od połowy',
           'fałszywy początek wypustu', 'fałszywy koniec wypustu', 'zakłócenie czujnika po każdej iskrze', 'czujnik podłączony odwrotnie', 'uzwojenie odłączone',
           'uzwojenie podłączone odwrotnie', 'wał staje w 1 obrót', 'Q3103 nie zwiera', 'Q3103 stale zwarty (jak kill)', 'ogranicznik Q3102 nie działa')


def usterka(a):
    n, us, m = a
    dt, obr = 1e-5 if n < 3000 else 5e-6, 12
    r, am = np.random.default_rng(n + us), .25 * min(1., 700 / n) ** .6
    N, X, x = int(obr * 60 / n / dt), [], 60.
    for _ in range(N):
        X.append(x)
        om = 6. * n * (1 - am * np.cos(np.radians(x - 13.9)))
        x += om * dt * (max(0., 1 - (x - 2160) / 330) if us == 13 and x > 2160 else 1.)
    X = np.array(X)
    w, e, v, _ = sygnaly(X, dt)
    fl, ob, ph = (X + 180) % 360 - 180, (X + 180) // 360, X % 360
    if us in (1, 2):
        e = np.where((ob == 6) & (ph > 200) & (ph < (290 if us == 1 else 360)), np.minimum(e, 0), e)
    e = e * 0 if us == 11 else -e if us == 12 else e
    v = -v if us == 10 else np.where((ob == 6) & (fl > -14), 0, v) if us == 5 else np.where(ob >= 6, 0, v) if us == 6 else v
    E, T = zdarzenia(v, w, dt), np.arange(N) * dt
    kiedy = lambda g: float(np.interp(g, X, T))
    if us == 7:
        E.append((kiedy(2160 + r.uniform(60, 300)), 'F1'))
    if us == 8:
        g = kiedy(2160 - r.uniform(-8, 12))
        E += [(g, 'F2'), (g + 1e-4, 'R2')]
    g0 = kiedy(2160 + r.uniform(30, 330))
    tor = Plytka(**{**TORY[m], **({'prog': 1e9} if us == 16 else {'q3103': us == 15} if us in (14, 15) else {})})
    z, isk = jedz(e.tolist(), sorted(E), tor, dt, dodaj=(g0, g0 + (2e-5 if us == 3 else 3e-4)) if us in (3, 4) else None,
                  przy_iskrze=((2e-5, 'F1'), (4e-5, 'F2'), (6e-5, 'R2')) if us == 9 else ())
    k = [(13.9 - ((x + 180) % 360 - 180), int((x + 180) // 360)) for x in (X[min(round(t / dt), N - 1)] for t, _ in isk)]
    zle = [round(q, 1) for q, _ in k if q > (mapa(n) + 2 if n > 1200 else 14) or q < -6]
    jest = {o for _, o in k}
    return n, us, m, zle, [o for o in range(3, int((X[-1] + 180) // 360)) if o not in jest], z.kody, max([V for _, V in isk] or [0.])


def main():
    ok = True
    with ProcessPoolExecutor(min(12, max(1, (os.cpu_count() or 2) - 3))) as pp:
        fa = [pp.submit(zapis, (n, k, m, '', None)) for n in ZAPISY for k in range(6) for m in range(3)]
        FILTRY = (0., 0., 5e-5), (0., .25, 5e-4), (.88, .25, 5e-4)
        fb = [pp.submit(zapis, (n, k, 0, s, f)) for f in FILTRY for s in ('', 'n15', 'n20') for n in ('rozr_1', 'rozr_2') for k in range(6)]
        fc = [pp.submit(jazda, (k[2:], am)) for k in dane() if k[:2] == 'w_' for am in (0., .15, .25)]
        ST = ((700, .25), (1000, .25), (1300, .2), (1500, .17), (2000, .12), (3000, .05), (3900, .03), (4700, .02), (5500, .02), (7200, .01), (8500, .01), (9500, .01), (10500, .01))
        fd = [pp.submit(stale, (n, am, m, p)) for n, am in ST for m in range(3) for p in (0, 1)]
        fe = [pp.submit(usterka, (n, u, m)) for u in range(len(USTERKI)) for n in (500, 900, 1500, 3000, 6000, 9500) for m in (0, 1)]

        print('A. Pomiary 30.12.2026 × 6 egzemplarzy MAX9926 × 3 tory — kod programu na modelu płytki')
        S, kody_a = defaultdict(lambda: [0, 0, [], 0]), []
        for f in fa:
            (n, *_), wyn, w, kody = f.result()
            kody_a += kody
            q = S[n.rsplit('_', 1)[0]]
            q[0] += len(w)
            q[1] += sum(c[1] == 'tył' for c in wyn)
            q[2] += [v for _, v in w]
            if n in COFA:
                q[3] += len(w)
        for k, (il, tyl, V, zle) in S.items():
            print(f'   {OP[k]:28} iskier {il:4d}' + (f' (kondensator {min(V):.0f}–{max(V):.0f} V)' if V else '') + f'; odrzucone jako cofanie {tyl}; iskier przy cofaniu {zle}')
        print(f'   kody błędów: {len(kody_a) or "brak"}')
        ok &= not sum(q[3] for q in S.values()) and sum(q[0] for q in S.values()) >= 740 and not kody_a

        print('\nB. Rozrusznik: ile iskier za wczesnych o > 3° (najgorsza) / ile wypustów bez iskry — drgania jak zmierzone, × 1,5, × 2')
        R, wz = defaultdict(list), defaultdict(list)
        for f in fb:
            (n, k, _, s, flt), wyn, w, _ = f.result()
            t0 = float(dane()['t0_' + n])
            for t, co, F1, D, li, X in wyn:
                if co == 'ISKRA':
                    q = n, k, round((F1 + t0) * 1e3 / 12)
                    R[flt, s].append((q, D, t - F1))
                    if flt == FILTRY[2] and not s:
                        wz[q].append(D)
                elif not (n == 'rozr_2' and F1 + t0 > .75):
                    R[flt, s].append(None)
        for flt, nz in zip(FILTRY, ('bez filtra', 'koniec trwa 0,5 ms', '+ 88 % poprzedniego wypustu')):
            o = []
            for s in ('', 'n15', 'n20'):
                r = [q for q in R[flt, s] if q]
                b = [32.7 * (1 - c / np.median(wz[q])) for q, _, c in r if wz[q]]
                o.append(f'{sum(x > 3 for x in b)} z {len(b)} (do {max(b):.0f}°) / {len(R[flt, s]) - len(r)}')
                if flt == FILTRY[2] and not s:
                    ok &= max(b) <= 3
            print(f'   {nz:30} ' + ' | '.join(o))

        print('\nC. Pracujący silnik, zmierzone obroty 2.12.2026: błąd kąta iskier z mapy')
        S = defaultdict(lambda: ([], [], [], []))
        for f in fc:
            n, q = f.result()
            for a, b in zip(S[n], q):
                a.extend(b)
        for n, (b, k, V, kody) in S.items():
            e = np.array([x[0] for x in b] or [0.])
            print(f'   {n:18} z mapy {len(b):3d}: {e.min():+.1f}…{e.max():+.1f}°, > 2° za wcześnie {(e > 2).sum() / 3:.0f} na przejazd | na końcu wypustu {len(k)} | kody {kody or "brak"}')
            ok &= e.max() <= 2.5 and not kody

        print('\nD. Stałe obroty (24 obroty × 3 tory): błąd kąta, kondensator przy iskrze (i gdy ogranicznik pomija 12 iskier z rzędu), iskry / wypusty, prąd uzwojenia')
        S = defaultdict(list)
        for f in fd:
            r = f.result()
            S[r[0]].append(r)
        for n, rr in S.items():
            r, pm = [q for q in rr if not q[7]], [q for q in rr if q[7]]
            b, V = [x[0] for q in r for x in q[1]], [v for q in r for v in q[2]]
            print(f'   {n:5d} obr/min  ' + (f'{min(b):+.2f}…{max(b):+.2f}°' if b else 'na końcu wypustu') + f'  {min(V):.0f}–{max(V):.0f} V (do {max(v for q in pm for v in q[2]):.0f} V)  {sum(q[3] for q in r)} / {sum(q[4] for q in r)}  {max(q[6] for q in rr):.2f} A')
            ok &= not b or max(map(abs, b)) <= .5
            ok &= min(V) >= 240 and not any(q[5] for q in rr) and all(q[3] >= q[4] - 1 for q in rr)

        print('\nE. Pojedyncza usterka przy 500, 900, 1500, 3000, 6000, 9500 obr/min: iskry w złym miejscu, obroty bez iskry, kody')
        KOD = {6: {'DTC-IGN-01'}, 10: {'DTC-IGN-02'}, 11: {'DTC-IGN-08'}, 12: {'DTC-IGN-02'}, 14: {'DTC-IGN-02'}, 15: {'DTC-IGN-08'}}
        S = defaultdict(list)
        for f in fe:
            r = f.result()
            S[r[1]].append(r)
        for u, r in S.items():
            zle = [q[3] for q in r if q[3]]
            br = [len(q[4]) for q in r]
            kody = sorted({c for q in r for c in q[5]})
            print(f'   {USTERKI[u]:38} zła iskra {zle or "brak"}; bez iskry {min(br)}–{max(br)} z 9; kondensator do {max(q[6] for q in r):.0f} V; kod {", ".join(kody) or "brak"}')
            ok &= not zle and set(kody) <= KOD.get(u, set()) and (u not in KOD or bool(kody))
    print('OK' if ok else 'PRZEKROCZENIE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
