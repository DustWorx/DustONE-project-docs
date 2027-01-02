#!/usr/bin/env python3
"""Bilans cieplny HMI na sloncu (O-034) - siec cieplna 4 wezlow, stan ustalony.

Panel od 31.12.2026: Riverdi RVT35HITNWC00-B, szklo 1 szt. klejone optycznie
do panelu, bez osobnej szyby i bez daszka (decyzje Pawla 31.12.2026).
Wezly: P - szklo LCD z polaryzatorami (tu siedzi ciekly krysztal),
       B - podswietlenie i plytka HMI za panelem, W - szklo przednie,
       E - obudowa HMI. Otoczenie = T_ot.
Wszystkie parametry geometryczne i optyczne to zalozenia (Z30) - do
zastapienia pomiarem na gotowym HMI (T-ENV-003a). Model sluzy do porownania
rozwiazan, nie do potwierdzenia temperatury.

Uzycie: python3 scripts/termika_hmi.py  -> tabela przypadkow, kod wyjscia 0.
"""
import numpy as np

SIGMA = 5.67e-8
G_SUN = 1000.0          # W/m2, naslonecznienie prostopadle do ekranu (najgorszy przypadek)
A_AKT = 74.04 * 49.56e-6   # m2, przezroczyste pole szkla (karta RVT35HITNWC00-B Rev 1.2 s. 6; szerokosc: pole aktywne 48,96 + 0,6 mm)
A_SZKLO = 93.34 * 59.56e-6 # m2, cale szklo; miedzy nim a polem przezroczystym czarny brzeg
A_E = 0.025             # m2, zewnetrzna powierzchnia obudowy oddajaca cieplo
A_ES = 0.005            # m2, naslonecznione rzutowane pole obudowy poza oknem
T_OP_MAX, T_ST_MAX = 70.0, 80.0   # karta RVT35HITNWC00-B Rev 1.2: proba pracy 70 degC, przechowywania 80 degC

# podzial widma slonca: UV ~5 %, widzialne ~45 %, podczerwien ~50 %
A_BRZEG = 0.95 * 0.94       # czarny brzeg szkla: pochlanianie po odbiciu 6 % od szkla
A_P = 0.05 + 0.45 * 0.85   # pochlanianie w panelu: UV + widzialne w polaryzatorach
A_B = 0.50 * 0.60          # podczerwien przechodzi przez polaryzatory, ~60 % pochlania tyl modulu
H_PB = 50.0                # W/m2K, szklo LCD -> podswietlenie (szczelina + folie + swiatlowod)
P_MOD_LOGIKA = 0.27        # W, BT818Q 30 mA (karta BRT_000302 tab. 6-3) i panel ok. 20 mA przy 3,3 V, pamiec flash ok. 0,1 W
P_PODSW = 14.0 * 0.080 / 0.88   # W, podswietlenie 14 V x 80 mA (80 % z 100 mA, karta s. 8), przetwornica 88 %
P_PLYTKA = 0.86            # W, STM32G474VE (liczone dla 170 MHz, w HMI 80 MHz), CAN, straty przetwornic, LED przyciskow (razem ~2,4 W, produkt.md 9.1)


def h_zewn(v):
    """Wspolczynnik wymiany ciepla na zewnatrz [W/m2K]: konwekcja + promieniowanie."""
    h_rad = 4 * 0.9 * SIGMA * (330.0 ** 3)          # ~7,3; promieniowanie do otoczenia (bez zimnego nieba)
    if v <= 0:
        h_conv = 6.0                                  # konwekcja swobodna, plyta ~7 cm, dT ~30 K
    else:
        L, nu, k = 0.08, 1.7e-5, 0.028
        re = v * L / nu
        h_conv = 0.664 * re ** 0.5 * 0.7 ** (1 / 3) * k / L   # plyta, przeplyw laminarny
    return h_conv + h_rad


def okno(rodzaj):
    """(odbicie, pochlanianie, przepuszczanie slonca, przewodnosc szczeliny panel-okno W/m2K)."""
    if rodzaj == 'PC':           # poliweglan 2 mm, szczelina powietrzna 2 mm
        gap = 0.028 / 0.002 + 7.0
        return 0.09, 0.06, 0.85, 1 / (1 / gap + 0.002 / 0.2)
    if rodzaj == 'PC+IR':        # j.w. z powloka odbijajaca podczerwien (hot mirror)
        gap = 0.028 / 0.002 + 7.0
        return 0.45, 0.07, 0.48, 1 / (1 / gap + 0.002 / 0.2)
    if rodzaj == 'szklo-klej':   # szklo 1,1 mm klejone optycznie do panelu (OCA 0,2 mm)
        return 0.06, 0.04, 0.90, 1 / (0.0002 / 0.2 + 0.0011 / 1.0)
    if rodzaj == 'szklo-klej+IR':
        return 0.45, 0.05, 0.50, 1 / (0.0002 / 0.2 + 0.0011 / 1.0)
    raise ValueError(rodzaj)


def licz(T_ot=40.0, v=0.0, okno_r='szklo-klej', obud='Al-kontakt', alfa_e=0.3, cien=0.0,
         podsw=1.0, zasilanie=True, g_be=None, brzeg=0.0):
    """Zwraca temperatury [P, B, W, E] w degC.
    brzeg: 1 = caly czarny brzeg szkla w sloncu, 0 = zasloniety ramka obudowy."""
    refl, a_w, tau, g_pw_m2 = okno(okno_r)
    A_BR = (A_SZKLO - A_AKT) * brzeg
    A_W = A_AKT + A_BR
    a_es = A_ES + (A_SZKLO - A_AKT) * (1 - brzeg)   # ramka obudowy nad brzegiem szkla
    G = G_SUN * (1 - cien)                 # daszek zaslania okno
    G_e = G_SUN * (1 - 0.5 * cien)         # i polowe obudowy
    h = h_zewn(v)
    if g_be is None:
        g_be = {'Al-kontakt': 2.0, 'Al-luzno': 0.12, 'tworzywo': 0.12}[obud]
    eta = {'Al-kontakt': 1.0, 'Al-luzno': 1.0, 'tworzywo': 0.5}[obud]   # rozplyw ciepla po obudowie
    G_PW = A_W * g_pw_m2
    G_PB = A_SZKLO * H_PB
    G_WA = A_W * h
    G_EA = A_E * h * eta
    el = 1.0 if zasilanie else 0.0
    q = np.array([
        G * A_AKT * tau * A_P,                                          # P
        G * A_AKT * tau * A_B + el * (P_MOD_LOGIKA + podsw * P_PODSW),     # B
        G * (A_AKT * a_w + A_BR * A_BRZEG),                             # W
        alfa_e * G_e * a_es + el * P_PLYTKA,                            # E
    ])
    # macierz przewodnosci (wezly P, B, W, E), otoczenie jako odniesienie
    K = np.zeros((4, 4))
    def lacz(i, j, g):
        K[i, i] += g; K[j, j] += g; K[i, j] -= g; K[j, i] -= g
    lacz(0, 2, G_PW); lacz(0, 1, G_PB); lacz(1, 3, g_be)
    K[2, 2] += G_WA; K[3, 3] += G_EA
    return T_ot + np.linalg.solve(K, q)


PRZYPADKI = [
    ('A  postoj, Al jasne + kontakt, ramka na brzegu',     dict()),
    ('B  jw., czarny brzeg szkla w sloncu',               dict(brzeg=1.0)),
    ('C  jw. A, obudowa czarna',                          dict(alfa_e=0.9)),
    ('D  jw. A, podswietlenie 30 %',                      dict(podsw=0.3)),
    ('E  jw. A, tworzywo jasne bez kontaktu',             dict(obud='tworzywo')),
    ('F  jw. A, jasne Al bez kontaktu',                   dict(obud='Al-luzno')),
    ('G  jw. A, daszek zaslania ekran (odrzucony)',       dict(cien=1.0)),
    ('H  jazda 3 m/s (11 km/h), wariant A',               dict(v=3.0)),
    ('I  postoj, zaplon wylaczony, wariant A',            dict(zasilanie=False)),
    ('J  postoj, zaplon wylaczony, tworzywo czarne',      dict(zasilanie=False, obud='tworzywo', alfa_e=0.9)),
]


def kontrast(R_lustr, tau, L_nieba=6000.0, E=80000.0, R_rozpr=0.005, L_pan=960.0, CR_pan=700.0):
    """Kontrast ekranu w sloncu: (L_wl + L_odb) / (L_wyl + L_odb).
    L_odb = odbicie lustrzane nieba + odbicie rozproszone oswietlenia E (HMI-UI-005: 80 klx)."""
    L_wl = L_pan * tau
    L_odb = R_lustr * L_nieba + R_rozpr * E / np.pi
    return (L_wl + L_odb) / (L_wl / CR_pan + L_odb)


CZYTELNOSC = [  # (opis, suma odbic lustrzanych, przepuszczanie swiatla, jasnosc panelu cd/m2)
    ('szklo klejone, 80 mA (960 cd/m2) - wybrane',            0.04, 0.92, 960.0),
    ('szklo klejone, 100 mA (1200 cd/m2)',                    0.04, 0.92, 1200.0),
    ('szklo klejone, najciemniejszy dopuszczalny egzemplarz', 0.04, 0.92, None),
    ('dla porownania: szyba ze szczelina bez powlok',         0.15, 0.85, 960.0),
]


def main():
    wynik = 0
    for T_ot in (40.0, 45.0):
        print(f'\nOtoczenie {T_ot:.0f} degC, slonce {G_SUN:.0f} W/m2 prostopadle; '
              f'granice panelu: praca {T_OP_MAX:.0f}, przechowywanie {T_ST_MAX:.0f} degC')
        print(f'{"przypadek":50s} {"panel":>6s} {"tyl":>6s} {"okno":>6s} {"obud":>6s}  ocena')
        for nazwa, kw in PRZYPADKI:
            P, B, W, E = licz(T_ot=T_ot, **kw)
            lim = T_OP_MAX if kw.get('zasilanie', True) else T_ST_MAX
            ocena = 'OK' if max(P, B) <= lim else 'PRZEKROCZONE'
            if nazwa[0] == 'A' and ocena != 'OK':
                wynik = 1
            print(f'{nazwa:50s} {P:6.1f} {B:6.1f} {W:6.1f} {E:6.1f}  {ocena}')
    # wymagana przewodnosc panel i plytka -> obudowa (aluminium), zeby panel <= 70 degC (SYS-ENV-003a)
    print('\nWymagany kontakt cieplny panel -> obudowa [W/K] dla panelu <= 70 degC (postoj, bezwietrznie):')
    for nazwa, kw in (('jasna, brzeg zasloniety', dict()), ('jasna, brzeg w sloncu', dict(brzeg=1.0)), ('czarna, brzeg zasloniety', dict(alfa_e=0.9))):
        wyn = []
        for T_ot in (40.0, 45.0):
            g = next((g for g in np.arange(0.05, 10.0, 0.05) if max(licz(T_ot=T_ot, g_be=g, **kw)[:2]) <= T_OP_MAX), None)
            wyn.append('nieosiagalne' if g is None else f'>= {g:.2f}')
        print(f'  {nazwa:26s} 40 degC: {wyn[0]:>13s}   45 degC: {wyn[1]:>13s}')
    # wrazliwosc na zalozenia optyczne (wariant A, 40 degC)
    global A_P, A_B
    print('\nWrazliwosc wariantu A (45 degC) na pochlanianie w panelu:')
    for ap, ab in ((0.35, 0.20), (0.43, 0.30), (0.50, 0.45)):
        A_P, A_B = ap, ab
        P, B, _, _ = licz(T_ot=45.0)
        print(f'  panel {ap:.2f} / tyl {ab:.2f}  ->  panel {P:5.1f}  tyl {B:5.1f} degC')
    print('\nKontrast w sloncu (niebo 6000 cd/m2 odbite lustrzanie, 80 klx rozproszone 0,5 %), wymagane >= 3:1:')
    for opis, R, tau, L in CZYTELNOSC:
        if L is None:     # najmniejsza jasnosc, przy ktorej kontrast w modelu wynosi 3:1
            L = next(x for x in range(300, 1300, 10) if kontrast(R, tau, L_pan=float(x)) >= 3.0)
            print(f'  {opis:56s} {L:4d} cd/m2 dla 3 : 1')
            continue
        k = kontrast(R, tau, L_pan=L)
        if 'wybrane' in opis and k < 3.0:
            wynik = 1
        print(f'  {opis:56s} {k:4.1f} : 1')
    print('\nJasnosc reczna (HMI-UI-020) i ograniczenie przy goracym panelu - kontrast w tym samym sloncu:')
    for p in (5, 20, 50, 84, 100):
        print(f'  {p:3d} % = {9.6*p:4.0f} cd/m2   {kontrast(0.04, 0.92, L_pan=9.6*p):4.1f} : 1')
    print('  ponizej 84 % obraz w pelnym sloncu nie spelnia 3 : 1; przy 5 % ekran wyglada na wylaczony')
    return wynik


if __name__ == '__main__':
    raise SystemExit(main())
