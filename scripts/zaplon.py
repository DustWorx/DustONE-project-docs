#!/usr/bin/env python3
"""Zapłon wariantu A: wzorcowy zapis zasady (firmware.md C.1.3–C.1.8) i jej próby na modelu płytki.

Klasa Zaplon to zasada krok po kroku — wzorzec dla firmware i dla próby na stole (proces.md 3.1). Klasa Plytka to uzwojenie wzbudzające
z blokiem AC-CDI arkusza 3.1 rew. T: D3102 w szeregu z uzwojeniem (prąd płynie tylko w jedną stronę), Q3103 zwiera, D3101 ładuje 2 × 1,2 µF, Q3102 to ogranicznik.
Dane: scripts/dane/pomiary_zaplonu.npz — uzwojenie i czujnik wału Bety 300 RR 2015 bez fabrycznego CDI (30.12.2026: kopnięcia, słabe
kopnięcia, kopnięcia z rezystorem, koło ręką w przód i w tył, rozrusznik) oraz chwile wypustu na pracującym silniku (2.12.2026).
Czujnik wału przeliczony na zdarzenia z MAX9926 (F1/R1 = początek i koniec ujemnego impulsu, F2/R2 = dodatniego) dla 6 skrajnych
egzemplarzy arkusza 4.1 rew. F: początek wypustu — próg dopasowujący się (0,33–1,24 V najmniej), koniec — stały 3,4 / 3,9 / 4,6 V na przewodzie.
Stały próg (decyzja Pawła 31.12.2026) usuwa przyczynę fałszywych końców wypustu: przy rozruszniku koło drga, czujnik daje do 2,2 V, a próg
dopasowujący się po 45–140 ms spada do 0,33–1,24 V — program nie potrzebuje już reguł 88 %, połowy czasu i 0,5 ms. Rozrusznik także z drganiami × 1,5 i × 2.

A. Zmierzone kopnięcia, rozrusznik, koło w przód i w tył. B. Rozrusznik: iskra wobec prawdziwego końca wypustu. C. Zmierzone obroty pracującego silnika.
D. Stałe obroty 700–10 500. E. Pojedyncze usterki. F. Kierunek obrotu ze znaku napięcia. Kąty: + = za wcześnie. Kod wyjścia 1 przy przekroczeniu granic. Wymaga numpy; ok. 25 s.
"""
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

DANE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dane', 'pomiary_zaplonu.npz')

# --- progi zasady (decyzje Pawła 30.12.2026)
U_UJ, U_POCZ = -8., -4.                   # V: uzwojenie ma napięcie ujemne; początek impulsu = wzrost z ujemnego powyżej U_POCZ
U_CEL, U_DOL = 250., 240.                 # V: ECU kończy ładowanie kondensatora; naładowany doładowuje dopiero poniżej U_DOL
U_PRZOD, N_NA_V = 4., 100.                 # na końcu wypustu wał kręci się do przodu, gdy uzwojenie ma napięcie ujemne większe niż 1 V na każde 100 obr/min (najmniej 4 V);
                                          # obroty z długości tego samego wypustu — wał mógł w nim mocno zwolnić albo zawrócić
X_GASN, K_KIER = 25e-3, .067              # powyżej 600 obr/min prąd uzwojenia może na końcu wypustu jeszcze płynąć i zasłaniać znak: czekać do 0,067 X (6° wału)
K_KON = .01                               # koniec wypustu uznany, gdy trwa 0,01 X (0,9° wału); prawdziwy trwa ≥ 4°
X_WOLNO = 12.5e-3                         # Y dłuższe = poniżej 1200 obr/min: iskra na końcu wypustu. Y = czas od początku ostatniego impulsu do początku wypustu (44° wału), przeliczony na 90°
X_STOI = 60e-3                            # tyle bez impulsu albo bez końca wypustu = wał stał, liczenie od nowa
T_WYP = .2                                # wypusty rzadziej = poniżej 300 obr/min, uzwojenie daje za mało: brak impulsów nie jest usterką
X_HAM = 1.15                              # Y dłuższe o ponad 15 % niż w poprzednim obrocie = hamowanie: iskra na końcu wypustu
# --- kalibracja silnika (krok 7)
KAT_F1 = 32.3                             # st. przed GMP: początek wypustu
KON_N, KON_K = (1200, 3000, 6000, 10500), (0., .5, .95, 1.55)     # koniec wypustu: im szybciej, tym wcześniej na zboczu wypada stałe 4 V
KAT_IMP = 76.                             # st. przed GMP: początek ostatniego impulsu uzwojenia (75–79° od 1300 obr/min; na bieżąco poprawia go długość wypustu / Y)
MAPA = (2000, 3000, 5000, 6000, 7200), (17, 16, 16, 14, 11)      # C.2.1
# --- czasy ładowania: stałe kąty wału liczone z X (X = 90°)
K_ZW = .30                                # zwarcie na początku impulsu: 0,30 X (27°)
# --- tor
T_OP = 20e-6                              # wyprzedzenie końca ładowania: Q3103 15 µs + średnio próbka i obsługa 5 µs
K_ZAK = .03                               # sygnał wraca wcześniej niż po 0,03 X (2,7° wału): koniec wypustu był zakłóceniem; później = zwykły koniec impulsu czujnika
T_GLUCHY = 100e-6                         # po własnej iskrze czujnik wału pomijany
I_BR, I_POD = .03, .05                    # A: prąd bramki i podtrzymania TN3050H
T_FILTR = 4.7e-6                          # filtr EXC_V_SENSE
T_ROZL = 2.                               # s: samo rozładowanie kondensatora (1,0 % w 20 ms, blok_cdi.py)
PROG_KON = 4.                             # V na przewodzie: stały próg końca wypustu (kanał 2 MAX9926, arkusz 4.1 rew. F)


def lin(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    for a, b, p, q in zip(xs, xs[1:], ys, ys[1:]):
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return ys[-1]


mapa = lambda n: lin(n, *MAPA)
kat_f2 = lambda n: lin(n, KON_N, KON_K)


def x_z_wypustu(d):
    """Czas 90° wału z długości wypustu [s]."""
    return d * 90. / (KAT_F1 - kat_f2(15. * (KAT_F1 - .5) / 90. / d))


class Plytka:
    """Uzwojenie (SEM e, L, R) i blok CDI. u = napięcie uzwojenia, V = kondensator, i = prąd uzwojenia."""

    def __init__(s, L=.09, R=13.9, C=2.4e-6, skala=1., prog=300., q3103=None, t_zal=15e-6, obs=5e-6, blad=0.):
        s.L, s.R, s.C, s.skala, s.prog, s.q3103 = L, R, C, skala, prog, q3103            # q3103: None = słucha programu, True/False = usterka
        s.i = s.V = s.q = s.uf = s.i_max = s.t_pol = 0.
        s.t_zal, s.obs, s.blad = t_zal, obs, blad                      # załączanie Q3103 po poleceniu (wyłączanie < 1 µs); opóźnienie obsługi zdarzenia w procesorze; błąd pomiaru uzwojenia [V]
        s.ogr = False

    def krok(s, e, zwarte, dt):
        e *= s.skala
        i = s.i
        s.V -= s.V * dt / T_ROZL
        s.t_pol = s.t_pol + dt if zwarte else 0.
        zwarte = s.t_pol > s.t_zal if s.q3103 is None else s.q3103
        if i <= 0 and (e < .9 if zwarte or s.ogr else e < s.V + 1.8):  # D3102 w szeregu z uzwojeniem: prąd płynie tylko w jedną stronę
            s.i, s.ogr, s.q, u = 0., False, 0., e
        elif zwarte:
            s.ogr, s.q, u = False, 0., .9 + .2 * i
            s.i = max(i + (e - s.R * i - u) / s.L * dt, 0.)
        else:
            if s.ogr:
                u = 1.9
            elif s.q < 5e-8:                                          # najpierw ładunek wyjściowy Q3103 (ok. 50 nC do 5 V)
                s.q += i * dt
                u = 2. * s.q / 5e-8 + .9
            else:
                u = s.V + 1.8
                if s.V >= s.prog and i > I_BR:
                    s.ogr, s.q = True, 0.
                else:
                    s.V += i * dt / s.C
            s.i = max(i + (e - s.R * i - u) / s.L * dt, 0.)
            if s.ogr and s.i < I_POD and e < 0:
                s.ogr = False
        s.i_max = max(s.i_max, s.i)
        s.uf += (u - s.uf) * dt / (T_FILTR + dt)
        return s.uf + s.blad

    def iskra(s):
        s.V, s.ogr = 0., s.i > .03


class Zaplon:
    """Zasada zapłonu. czuj() — zdarzenie czujnika wału, adc() — każda próbka uzwojenia i kondensatora; adc() zwraca True = iskra teraz."""

    def __init__(s, rozrusznik=False):
        s.rozr, s.puszczony = rozrusznik, False                       # przycisk START wciśnięty; właśnie puszczony
        s.zwarte, s.t_pusc, s.uj = False, None, False                 # stan Q3103; do kiedy zwarcie na początku impulsu; uzwojenie miało napięcie ujemne
        s.imp, s.n_imp, s.n_od = [], 0, 0                             # początki impulsów; ile od ostatniego wypustu; ile bez żadnego sygnału czujnika (DTC-IGN-01)
        s.X = s.XF = s.Y = s.Y_pop = None                             # odstęp dwóch ostatnich impulsów; ten sam zapamiętany na początku wypustu; Y tego i poprzedniego obrotu
        s.F1 = s.F2 = None                                            # początek i koniec bieżącego wypustu
        s.plan, s.po_mapie = None, False                              # chwila iskry z mapy; iskra z mapy już padła
        s.wyp3, s.dobry, s.cztery = [], False, False                                   # długości 3 ostatnich wypustów / Y; czy poprzedni obrót był dobry
        s.p1 = s.p2 = None                                            # poprzedni wypust: początek i sprawdzany koniec
        s.naj = 0., 0.                                                # najdłużej trwający koniec poprzedniego wypustu: (jak długo trwał, długość / Y)
        s.d1, s.d2, s.dn, s.Xw = None, None, (0., 0.), None           # to samo w sekundach, bez warunku synchronizacji: X z długości wypustu
        s.od_dobrego, s.bez_imp, s.kody = 0, 0, []                    # impulsy od ostatniego dobrego wypustu (DTC-IGN-02); wypusty od ostatniego impulsu (DTC-IGN-08); zapisane kody
        s.t_iskry, s.V_pop, s.t_pop, s.u = -1., 0., -1., 0.
        s.puste = 0                                                   # iskry z rzędu przy kondensatorze poniżej 100 V (DTC-IGN-09)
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
            if s.F1 and s.F2 and t - s.F2 < K_ZAK * s.XF:             # koniec był fałszywy
                s.F2 = None

    def _poczatek(s, t):
        if s.p1 and s.naj[1] and t - s.p1 > s.X:                      # długość poprzedniego wypustu: koniec, który trwał najdłużej
            s.wyp3 = (s.wyp3 + [s.naj[1]])[-3:] if s.dobry else []
        X = s.XF = s._x()
        Y = s.Y = (t - s.imp[-1]) * 90. / (KAT_IMP - KAT_F1)          # prędkość tuż przed wypustem
        s.F1 = s.p1 = t
        s.F2 = s.p2 = s.plan = None
        s.naj, s.po_mapie = (0., 0.), False
        cztery = s.n_imp == 4 and X == s.X
        s.cztery, s.dobry = cztery, cztery and Y <= 1.3 * X_WOLNO
        if cztery and Y <= X_WOLNO and len(s.wyp3) > 1 and Y <= X_HAM * s.Y_pop:            # iskra z mapy, odliczona od początku wypustu
            kat = mapa(15. / X)
            wyp = sorted(s.wyp3)[len(s.wyp3) // 2]
            s.plan = t + wyp * Y * (KAT_F1 - kat) / (KAT_F1 - kat_f2(15. / X)), kat
        s.Y_pop = Y

    def _koniec(s, t):
        """Koniec wypustu potwierdzony (trwa 0,9° wału)."""
        if s.plan or s.po_mapie:
            s._zapisz_koniec(t)
            return s._zamknij(t, 'mapa')
        if s.puszczony and s.Y > X_WOLNO:
            return s._zamknij(t, 'bez iskry')                         # pierwszy wypust po puszczeniu przycisku
        if s.u > s._u_przod():                                        # do przodu uzwojenie ma tu napięcie ujemne
            if s._gasnie(t):
                return
            s.dobry = False                                           # iskra z mapy tylko po obrotach z potwierdzonym kierunkiem
            return s._zamknij(t, 'tył')
        s._zapisz_koniec(t)
        s._zamknij(t, 'ISKRA')
        s.V_pop, s.t_iskry = 0., t
        return True

    def _gasnie(s, t):
        """Prąd uzwojenia może jeszcze płynąć, znak napięcia będzie za chwilę."""
        X = x_z_wypustu(s.F2 - s.F1)
        return X <= X_GASN and t < s.F2 + K_KIER * X

    def _u_przod(s):
        return -max(U_PRZOD, 15. / x_z_wypustu(s.F2 - s.F1) / N_NA_V)

    def _potw(s):
        return s.F2 + max(2e-5, K_KON * s.XF)

    def _zamknij(s, t, co):
        s.wynik.append((t, co, s.F1, (s.F2 or t) - s.F1, s.n_imp, s.XF))
        if s.n_imp == 4 and co not in ('bez końca', 'tył'):
            s.od_dobrego = 0
        s.n_imp = sum(i > s.F1 for i in s.imp[-4:]) if co == 'bez końca' else 0      # czujnik zanikł: liczyć od początku wypustu
        if co == 'bez końca':                                         # to nie był wypust: bez iskry i bez pomiaru długości
            s.plan = s.p1 = s.p2 = None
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
                s.naj = max(s.naj, (t - s.p2, (s.p2 - s.p1) / s.Y))
            if s.d2:
                s.dn, s.d2 = max(s.dn, (t - s.d2, s.d2 - s.d1)), None
                if s.dn[0] >= .1 * s.dn[1] and s.dn[1] >= 4e-4:
                    s.Xw = x_z_wypustu(s.dn[1])
            s.p2 = None

    def _zapisz_koniec(s, t):
        s.naj = max(s.naj, (t - s.F2, (s.F2 - s.F1) / s.Y))          # koniec uznany, choć czujnik po iskrze jest pomijany
        s.Xw = x_z_wypustu(s.F2 - s.F1)

    def _x(s):
        """X do czasów: nie dłuższy niż 1,1 × to, co wynika z ostatniego wypustu — zgubiony impuls nie wydłuża zwarcia."""
        X = s.X or .02
        return min(X, 1.1 * s.Xw) if s.Xw else X

    # --- uzwojenie i ładowanie
    def adc(s, t, u, V):
        dV = (V - s.V_pop) / (t - s.t_pop) if t > s.t_pop else 0.
        s.V_pop, s.t_pop, s.u = V, t, u
        if s.plan and t >= s.plan[0]:
            s.z_mapy.append(s.plan)
            s.plan, s.po_mapie, s.V_pop, s.t_iskry = None, True, 0., t
            s._napiecie(V)
            return True
        if u < U_UJ:
            s.uj = True
        elif s.uj and u > U_POCZ:
            s.uj = False
            s._impuls(t, V)
        if s.t_pusc and t >= s.t_pusc:
            s.zwarte, s.t_pusc = False, None
        elif V + max(dV, 0.) * T_OP >= U_CEL:                         # kondensator pełny
            s.zwarte, s.t_pusc = True, None
        elif s.zwarte and not s.t_pusc and u < U_UJ and V < U_DOL:    # puszczać tylko wtedy, gdy w uzwojeniu nie płynie prąd
            s.zwarte = False
        if s.F2 and t >= s._potw():
            if s._koniec(t):
                s._napiecie(V)
                return True
        return False

    def _napiecie(s, V):
        s.puste = s.puste + 1 if V < 100. else 0                      # sprawna płytka: najwyżej 2 z rzędu (koło obracane ręką)
        if s.puste == 10:
            s.kody.append('DTC-IGN-09')

    def _impuls(s, t, V):
        if s.F1:                                                      # w czasie wypustu nigdy nie zaczyna się impuls: koniec się zgubił albo to nie był wypust
            s._zamknij(t, 'bez końca')
        s.X = t - s.imp[-1] if s.imp and t - s.imp[-1] < X_STOI else None
        if s.X is None:                                               # wał stał: wszystko od nowa
            s.n_imp, s.n_od, s.wyp3, s.p1, s.cztery = 0, 0, [], None, False
        s.imp.append(t)
        s.bez_imp = 0
        s.n_imp += 1
        s.n_od += 1
        s.od_dobrego = s.od_dobrego + 1 if s.X and s.X <= X_WOLNO else 0        # DTC-IGN-02 nie poniżej 1200 obr/min: rozruch, cofnięcie, zgaśnięcie
        if s.n_od > 8:
            s.Xw = None                                               # dwa obroty bez sygnału
            if s.n_od == 9 and (s.od_dobrego or s.rozr):              # powyżej 1200 obr/min albo przy wciśniętym START
                s.kody.append('DTC-IGN-01')                           # samo kopnięcie: wał kołysze się między sprężaniami bez wypustu
        elif s.od_dobrego == 14:                                      # trzy kolejne wypusty bez ani jednego dobrego; pojedynczy fałszywy impuls to za mało
            s.kody.append('DTC-IGN-02')
        X = s._x()
        if not s.zwarte and V < U_DOL:               # rozpędzić prąd w zwartym uzwojeniu, potem puścić go do kondensatora
            s.zwarte, s.t_pusc = True, t + K_ZW * X


class Przerwania(Zaplon):
    """Ta sama zasada wykonana jak w procesorze: progi (watchdog ADC), terminy (licznik) i zbocza czujnika budzą obsługę, a ona rusza po opóźnieniu obs.
    Iskrę z mapy wyzwala sam licznik, bez opóźnienia."""

    def __init__(s, rozrusznik=False, obs=0.):
        super().__init__(rozrusznik)
        s.obs, s.kiedy, s.kolejka, s.probka, s.ile = obs, None, [], (0., 0., -1.), 0

    def czuj(s, t, z):
        s.ile += 1
        s.kolejka.append((t + s.obs, t, z))                           # chwilę zbocza zapisuje licznik — opóźnia się tylko reakcja

    def _budzi(s, t, u, V, dV):
        if s.F2 and t >= s._potw() and (u <= s._u_przod() or s.plan or s.po_mapie or not s._gasnie(t)):
            return True
        return u < U_UJ and (not s.uj or s.zwarte and V < U_DOL and not s.t_pusc) or s.uj and u > U_POCZ or s.t_pusc and t >= s.t_pusc or not (s.zwarte and not s.t_pusc) and V + max(dV, 0.) * T_OP >= U_CEL

    def adc(s, t, u, V):
        while s.kolejka and s.kolejka[0][0] <= t:
            super().czuj(*s.kolejka.pop(0)[1:])
        (_, V0, t0), s.probka = s.probka, (u, V, t)                   # dwie ostatnie próbki są zawsze w pamięci (DMA)
        s.V_pop, s.t_pop = V0, t0
        if not (s.plan and t >= s.plan[0]):
            if s.kiedy is None and s._budzi(t, u, V, (V - V0) / (t - t0)):
                s.kiedy, s.ile = t + s.obs, s.ile + 1
            if s.kiedy is None or t + 1e-9 < s.kiedy:
                return False
        else:
            s.ile += 1
        s.kiedy = None
        if super().adc(t, u, V):
            s.probka = u, 0., t
            return True
        return False


# ---------------------------------------------------------------- próby
# tor: nominalny (akumulator 12 V, obsługa 5 µs); słabe uzwojenie, C +10 %, 14,4 V, obsługa natychmiast; mocne uzwojenie, C −10 %, 9 V, obsługa 10 µs; pomiar uzwojenia ±3,2 V (pomiary_wn.py)
TORY = dict(), dict(L=.08, R=20., C=2.64e-6, skala=.95, t_zal=12e-6, obs=0., blad=3.2), dict(L=.10, C=2.16e-6, skala=1.05, t_zal=23e-6, obs=10e-6, blad=-3.2)
_d = {}


def dane():
    if not _d:
        with np.load(DANE) as z:
            _d.update({k: z[k] for k in z.files})
    return _d


def sygnaly(X, dt, prog=None, prog2=PROG_KON):
    """Z położenia wału X [st., 13,9 = GMP] robi SEM uzwojenia i zdarzenia MAX9926."""
    d = dane()
    w = np.gradient(X, dt) / 6
    e = w * np.interp(X % 90, np.arange(360) / 4 + .125, d['sem'], period=90)
    v = w * np.interp((X + 180) % 360 - 180, np.arange(720) / 8 - 45 + 1 / 16, d['vr'], left=0, right=0)
    return w, e, v, zdarzenia(v, w, dt, prog, prog2)


def zdarzenia(v, w, dt, prog=None, prog2=PROG_KON):
    E = []
    for znak, k in ((-1, '1'), (1, '2')):
        y = znak * v
        pr = np.full(len(v), prog2) if k == '2' else np.maximum(.62, .0055 * w) if prog is None else np.full(len(v), prog)      # początek: próg rośnie z sygnałem, 1/3 poprzedniego szczytu; koniec: stały
        for i in np.flatnonzero((y[1:] > pr[1:]) != (y[:-1] > pr[:-1])) + 1:
            E.append((i * dt, ('F' if y[i] > pr[i] else 'R') + k))
    return sorted(E)


def jedz(e, E, tor, dt, rozrusznik=False, puszczony=None, dodaj=None, przy_iskrze=(), pomin=range(0)):
    """Program na płytce. Zwraca (Zaplon, [(chwila iskry, napięcie kondensatora)])."""
    z, k, w, ex = Przerwania(rozrusznik, tor.obs), 0, [], []
    for j, x in enumerate(e):
        t = j * dt
        u = tor.krok(x, z.zwarte, dt)
        if dodaj and dodaj[0] <= t < dodaj[1]:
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
    """Zapis oscyloskopu × egzemplarz MAX9926 × tor × drgania rozrusznika."""
    n, ek, m, szum = a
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
    n, am, m, pomin, prog2 = a
    dt, obr = 1e-5 if n < 1200 else 5e-6, 24
    r = np.random.default_rng(n)
    N, hk = int(obr * 60 / n / dt) + 1, 1 + .01 * r.standard_normal(obr + 3)
    X, x = np.empty(N), 60.
    for k in range(N):                                                # najwolniej w GMP, losowo 1 % na obrót
        X[k] = x
        x += 6. * n * hk[int(x // 360)] * (1 - am * np.cos(np.radians(x - 13.9))) * dt
    w, e, _, E = sygnaly(X, dt, None, prog2)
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


def kierunek(a):
    """Wał kręci się stale w przód (+1) albo w tył (−1). W przód: ile stopni po końcu wypustu napięcie spada poniżej granicy; w tył: o ile woltów
    najniższe napięcie w oknie czekania jest powyżej granicy, z prądem w uzwojeniu i bez prądu; liczba iskier; ile wypustów uznanych za cofanie."""
    kier, n, m, fal = a
    dt, obr, am = 5e-6 if n > 1500 else 1e-5, 9, fal * min(1., 700 / n) ** .6
    N = int(obr * 60 / n / dt)
    X, x = np.empty(N), 60. if kier > 0 else 300.
    for k in range(N):
        X[k] = x
        x += kier * 6. * n * (1 - am * np.cos(np.radians(x - 13.9))) * dt
    w, e, v, _ = sygnaly(X, dt)
    E, tor, U = zdarzenia(v, np.abs(w), dt), Plytka(**TORY[m]), []
    org = tor.krok
    tor.krok = lambda *q: U.append(org(*q)) or U[-1]
    z, isk = jedz(e.tolist(), E, tor, dt)
    o, gr = [], -max(U_PRZOD, n / N_NA_V)
    for t in [t for t, c in E if c == 'F2'][3:-1]:
        i = p = int(t / dt)
        if kier > 0:
            while p < N - 1 and U[p] > gr:
                p += 1
            o.append(abs(X[p] - X[i]))
        else:
            k = i + 1 + int(((90 * K_KIER if n > 600 else 0) + 90 * K_KON) / (6 * n * dt))
            o.append(min(min(U[i:k]), float(min(e[i:k])) * tor.skala + tor.blad))
    return kier, n, max(o) if kier > 0 else min(o, default=99.) - gr, len(isk), sum(q[1] == 'tył' for q in z.wynik)


def main():
    ok = True
    with ProcessPoolExecutor(min(12, max(1, (os.cpu_count() or 2) - 3))) as pp:
        fa = [pp.submit(zapis, (n, k, m, '')) for n in ZAPISY for k in range(6) for m in range(3)]
        fb = [pp.submit(zapis, (n, k, 0, s)) for s in ('', 'n15', 'n20') for n in ('rozr_1', 'rozr_2') for k in range(6)]
        fc = [pp.submit(jazda, (k[2:], am)) for k in dane() if k[:2] == 'w_' for am in (0., .15, .25)]
        ST = ((700, .25), (1000, .25), (1300, .2), (1500, .17), (2000, .12), (3000, .05), (3900, .03), (4700, .02), (5500, .02), (7200, .01), (8500, .01), (9500, .01), (10500, .01))
        PROGI = 3.9, 3.4 / 1.15, 4.6 / .85                            # stały próg w skrajnościach arkusza 4.1 i czujnik mocniejszy albo słabszy o 15 %
        fd = [pp.submit(stale, (n, am, m, p, PROGI[m])) for n, am in ST for m in range(3) for p in (0, 1)]
        fe = [pp.submit(usterka, (n, u, m)) for u in range(len(USTERKI)) for n in (500, 900, 1500, 3000, 6000, 9500) for m in (0, 1)]

        KN = 250, 300, 400, 550, 650, 750, 900, 1000, 1100, 1180, 1250, 1400, 2000, 3000, 4000, 5000, 7200, 8500, 9500, 10500
        ff = [pp.submit(kierunek, (k, n, m, g)) for k in (1, -1) for n in KN if (n > 300 if k > 0 else n <= 5000) for m in range(3) for g in (.1, .25)]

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
        ok &= not sum(q[3] for q in S.values()) and sum(q[0] for q in S.values()) >= 720 and not kody_a

        print('\nB. Rozrusznik: iskra wobec prawdziwego końca wypustu (+ = za wcześnie)')
        R = defaultdict(lambda: [[], 0])
        for f in fb:
            (n, k, _, s), wyn, w, _ = f.result()
            praw = dane()['k_' + n]                                   # prawdziwe wypusty z zapisu: początek, koniec [s]
            for t, co, F1, D, li, X in wyn:
                if co == 'ISKRA':
                    p, q = praw[np.argmin(np.abs(praw[:, 0] - F1))]
                    R[s][0].append(32.7 * (q - t) / (q - p) if abs(p - F1) < 4e-3 else 99.)
                elif not (n == 'rozr_2' and F1 + float(dane()['t0_' + n]) > .75):
                    R[s][1] += 1
        for s, nz in (('', 'drgania jak zmierzone'), ('n15', 'drgania × 1,5'), ('n20', 'drgania × 2')):
            b, bez = R[s]
            print(f'   {nz:22} iskier {len(b)}: {min(b):+.1f}…{max(b):+.1f}°, > 3° za wcześnie {sum(x > 3 for x in b)}; wypustów bez iskry {bez}')
            ok &= s == 'n20' or max(b) <= 3 and len(b) >= 110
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
            ok &= not b or max(map(abs, b)) <= 1.
            ok &= min(V) >= (190 if n < 1000 else 235) and max(V) <= 265 and not any(q[5] for q in rr) and all(q[3] >= q[4] - 2 for q in rr)      # model rusza od razu z tymi obrotami

        print('\nE. Pojedyncza usterka przy 500, 900, 1500, 3000, 6000, 9500 obr/min: iskry w złym miejscu, obroty bez iskry, kody')
        KOD = {6: {'DTC-IGN-01'}, 10: {'DTC-IGN-02'}, 11: {'DTC-IGN-08'}, 12: {'DTC-IGN-02'}, 14: {'DTC-IGN-09'}, 15: {'DTC-IGN-09'}}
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
        print('\nF. Kierunek ze znaku napięcia uzwojenia, stały obrót w przód do 10 500 i w tył do 5000 obr/min (3 tory, pomiar ±3,2 V)')
        r = [f.result() for f in ff]
        for lo, hi in ((0, 600), (600, 1200), (1200, 20000)):
            p, q = [x for x in r if lo < x[1] <= hi and x[0] > 0], [x for x in r if lo < x[1] <= hi and x[0] < 0]
            print(f'   {min(x[1] for x in p):5d}–{max(x[1] for x in p):5d} obr/min: w przód granica osiągnięta ≤ {max(x[2] for x in p):.1f}° po końcu wypustu (czeka do {90 * K_KIER if lo else 0:.0f}°), uznane za cofanie {sum(x[4] for x in p)};'
                  f' w tył zapas do granicy ≥ {min(x[2] for x in q):.1f} V, iskier {sum(x[3] for x in q)}')
            ok &= max(x[2] for x in p) <= (90 * K_KIER if lo else 0) * .8 and not any(x[4] for x in p) and min(x[2] for x in q) > 0 and not any(x[3] for x in q)
    print('OK' if ok else 'PRZEKROCZENIE')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
