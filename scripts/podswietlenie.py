"""Podswietlenie HMI: dobor dlawika i elementow regulacji przetwornicy SEPIC z TLD5097EP; symulacja takt po takcie.

Zrodla: TLD5097EP rev. 1.00 (P_5.2.6 prog pradu, P_5.2.7 wypelnienie, P_5.2.9 lagodny start, P_6.2.1 zegar +-17 %);
nota Infineon "TLD5095/TLD5098 Dimensioning and Stability Guideline" V1.3: wzor 57 (gm 600 uA/V), 56 (0,2 z COMP na czujnik
pradu), 70 (kompensacja nachylenia 50 mV na takt); Bourns SRF0703HA REV. 10/26 (s. 1: indukcyjnosc +-20 %, Isat, opor
uzwojen; s. 3: wykres L przy 125 st.C); Riverdi RVT35HITNWC00-B Rev 1.2 (diody 13,5-17 V, 100 mA typowo).
Zalozenia: sprzezenie uzwojen 0,98; opor dynamiczny diod 8-40 om; wzmocnienie gm +-50 % (nota podaje tylko wartosc typowa);
liczby z noty dotycza ukladow TLD5095/TLD5098, karta TLD5097EP ich nie podaje (Z72).
Sprawdzenie 31.12.2026: petla zmierzona w symulacji (krok 10 ns, 2-10 kHz) i model sredni z p. 3 roznia sie o <= 8 % i 5 st.;
krok 20 ns zamiast 60 ns zmienia prad diod w p. 4 o <= 6 mA, w dol.
Kod wyjscia 1, gdy ktorys warunek nie jest spelniony. Ok. 30 s.
"""
import itertools
import sys

import numpy as np

GM, K_COMP, V_SL = 600e-6, 0.2, 0.050
I_LED, R_FB, VD = 0.080, 3.74, 0.5
F_TYP, F_MIN, F_MAX = 400e3, 333e3, 467e3
R_DS = 0.25 * 1.7                                  # DMN10H220LQ przy 4,5 V i 125 st.C
DLAWIKI = {10: (10e-6, 2.10, 0.165), 15: (15e-6, 2.05, 0.238), 22: (22e-6, 1.67, 0.300)}  # H, A, om na uzwojenie
# Isat = suma pradow uzwojen przy spadku L o 30 %: 10 uH z wykresu dla 125 st.C (25 st.C: 2,47 A), 15 i 22 uH z tabeli dla 25 st.C
L_UH, R_CS, C_S, C_O, R_COMP, C_COMP = 10, 0.082, 1.5e-6, 5e-6, 4.7e3, 220e-9             # wybrane; C_S i C_O pod napieciem
L_LED, _, R_L = DLAWIKI[L_UH]


def takt(lx, f, vin, vf, i, spr=0.88):
    """Szczyt pradu klucza [A], czas wlaczenia i czas opadania pradu w ulamku taktu (suma < 1: prad spada do zera)."""
    vo = vf + i * R_FB + VD
    amp_s = np.sqrt(2 * vo * i / spr / f * lx)
    return amp_s / lx, amp_s / vin * f, amp_s / vo * f


def sepic(vin, vf, i=I_LED):
    """Punkt pracy: wypelnienie, szczyt pradu klucza [A], napiecie klucza [V], pobor z wejscia [W]."""
    vo, p = vf + i * R_FB + VD, (vf + i * R_FB) * i / 0.85
    for _ in range(20):
        ipk = np.sqrt(2 * p / L_LED / F_TYP)
        d1, d2 = ipk * L_LED * F_TYP / vin, ipk * L_LED * F_TYP / vo
        if d1 + d2 > 1:                            # prad ciagly
            d1 = vo / (vo + vin)
            d2 = 1 - d1
            ipk = p / vin / d1 + vin * d1 / F_TYP / L_LED / 2
        i2sw, i2d = ipk ** 2 * d1 / 3, ipk ** 2 * d2 / 3
        strata = (i2sw * (R_DS + R_CS) + VD * i + (i2sw + i2d) / 2 * R_L + 0.5 * vin * ipk * 24e-9 * F_TYP
                  + 0.5 * 60e-12 * (vin + vo) ** 2 * F_TYP + 0.03                     # rdzen: PRZYDZIAL 30 mW
                  + vin * (0.007 + 4.1e-9 * F_TYP))                                    # sterownik <= 7 mA i ladunek bramki
        p = (vf + i * R_FB) * i + strata
    return d1, ipk, vin + vo, p


def symulacja(p, czas, vin_f, i_f, dt, zapis):
    """Wszystkie przypadki naraz; zwraca przebieg pradu diod, szczyty pradu klucza z konca i najwyzszy prad klucza."""
    n, tt = len(p['L']), 1 / p['f']
    s, d, vo, vcc, vc, ph = (np.zeros(n) for _ in range(6))
    vcs, on, najw = vin_f(0.0) * np.ones(n), np.ones(n, bool), np.zeros(n)
    wyj, szczyty, kroki = [], [], int(czas / dt)
    for m in range(kroki):
        t = m * dt
        vin = vin_f(t)
        ph = ph + dt
        ph = np.where(ph >= tt, ph - tt, ph)
        on = on | (ph < dt)
        vs = s * p['Rcs']
        u = K_COMP * np.maximum(vc - 0.7, 0)
        wyl = (vs + V_SL * ph / tt >= u) | (vs >= 0.150 * min(1.0, (t + 2e-5) / 1e-3)) | (ph >= 0.93 * tt)
        if m > kroki - int(3e-4 / dt):
            szczyty.append(np.where(on & wyl, s, np.nan))
        on = on & ~wyl
        lm = p['L'] / (1 + 0.43 * (s / p['Isat']) ** 4)      # 30 % spadku przy Isat
        i1, i2, dio = (s + d) / 2, (s - d) / 2, ~on & (s > 0)
        von = s * (R_DS + p['Rcs'])
        v1 = np.where(on, vin - von, vin - vo - VD - vcs) - p['R'] * i1
        v2 = np.where(on, vcs - von, -vo - VD) - p['R'] * i2
        plynie = on | dio
        s = np.where(plynie, np.maximum(s + (v1 + v2) / (1.98 * lm) * dt, 0), 0)
        d = d + np.where(plynie, v1 - v2, vin - vcs - p['R'] * d) / (0.02 * lm) * dt
        vcs = vcs + np.where(on, -i2, i1) / p['Cs'] * dt
        il = np.maximum(0, (vo - p['Vth']) / (p['rd'] + R_FB))
        vo = vo + (np.where(dio, s, 0) - il) / p['Co'] * dt
        ea = p['gm'] * R_FB * (i_f(t) - il)
        vcc = np.clip(vcc + ea / p['Cc'] * dt, 0, 5)
        vc = np.clip(vcc + ea * p['Rc'], 0, 5)
        najw = np.maximum(najw, s)
        if m % zapis == 0:
            wyj.append((t, il))
    return np.array([w[0] for w in wyj]), np.array([w[1] for w in wyj]), np.array(szczyty), najw


def przypadki(l_uh, rcs, rcomp, ccomp, kl=(0.8, 1.2), f=(F_MIN, F_MAX), vf=(14.0, 17.0), rd=(8.0, 40.0), gm=(1.0,)):
    l0, isat, r = DLAWIKI[l_uh]
    a = np.array(list(itertools.product(kl, f, vf, rd, gm))).T
    j = np.ones(a.shape[1])
    return dict(L=l0 * a[0], f=a[1], Vth=a[2] - I_LED * a[3], rd=a[3], gm=GM * a[4], Isat=isat * j, R=r * j, Rcs=rcs * j,
                Co=C_O * j, Cs=C_S * j, Rc=rcomp * j, Cc=ccomp * j)


def zloz(lista):
    return {k: np.concatenate([x[k] for x in lista]) for k in lista[0]}


def zapas_petli(l, f, vin, vf, i, rd, gm, co):
    """Zapas fazy [st.], zapas wzmocnienia [dB], czestotliwosc graniczna [Hz] - model sredni, prad spadajacy do zera."""
    w = 2 * np.pi * np.logspace(1, 5.3, 900)
    s, vo, rl = 1j * w, vf + i * R_FB + VD, rd + R_FB
    ipk = takt(l, f, vin, vf, i)[0]
    t = (gm * (R_COMP + 1 / (s * C_COMP)) * K_COMP * 2 * i / ipk / (R_CS + V_SL * f * l / vin)
         / (1 / rl + i / vo + s * co) * R_FB / rl * np.exp(-0.75 * s / f))
    m, faza = np.abs(t), np.degrees(np.unwrap(np.angle(t)))
    c = np.where((m[:-1] >= 1) & (m[1:] < 1))[0][-1]
    g = np.where(faza < -180)[0]
    return 180 + faza[c], -20 * np.log10(m[g[0]]) if len(g) else 99.0, w[c] / 2 / np.pi


def main():
    bledy = []

    def ocen(ok, co):
        if not ok:
            bledy.append(co)
        return 'OK' if ok else 'BLAD'

    print('1. Skakanie pradu co drugi takt (dlawik +-20 %, zegar 333-467 kHz, diody 14-17 V)')
    lista, opis = [], []
    for l_uh, rcs in ((22, 0.15), (15, 0.10), (10, R_CS)):
        lista.append(przypadki(l_uh, rcs, R_COMP, C_COMP))
        opis.append((l_uh, len(lista[-1]['L'])))
    p0 = zloz(lista)
    n0 = len(p0['L'])
    wej = np.concatenate([np.full(n0, 6.6), np.full(n0, 11.6)])
    _, _, sz, _ = symulacja(zloz([p0, p0]), 4.5e-3, lambda t: wej, lambda t: I_LED, 40e-9, 100)
    for k, v in enumerate((7, 12)):
        c = k * n0
        for l_uh, n in opis:
            skacze = 0
            for j in range(c, c + n):
                x = sz[:, j][~np.isnan(sz[:, j])]
                skacze += abs(np.mean(x[::2]) - np.mean(x[1::2])) > 0.08 * np.mean(x) or np.ptp(x) > 0.15 * np.mean(x)
            c += n
            suma = sum(takt(1.2 * DLAWIKI[l_uh][0], F_MAX, v - 0.4, 17, 0.084)[1:])
            print(f'  {l_uh:2d} uH, {v:2d} V: prad zajmuje najwyzej {suma*100:3.0f} % taktu, skacze {skacze} z {n}'
                  + (f'  {ocen(skacze == 0 and suma < 1, "skakanie pradu")}' if l_uh == L_UH else ''))

    print(f'\n2. Prady przy wybranym dlawiku {L_UH} uH, R_CS {R_CS*1e3:.0f} mohm')
    ipk, d1, _ = takt(0.8 * L_LED, F_MIN, 6.6, 17, 0.084)
    lim_min, lim_max, isat = (0.130 - V_SL * d1) / R_CS, 0.170 / R_CS, DLAWIKI[L_UH][1]
    print(f'  najwyzszy szczyt w pracy {ipk:.2f} A wobec najnizszego progu {lim_min:.2f} A (prog 130 mV pomniejszony o kompensacje)  '
          f'{ocen(ipk < lim_min, "prog pradu")}')
    print(f'  najwyzszy prog przy usterce {lim_max:.2f} A wobec nasycenia dlawika {isat:.2f} A przy 125 st.C  {ocen(lim_max < isat, "nasycenie")}')
    skut = max(np.sqrt(takt(0.8 * L_LED, F_MIN, v, 17, 0.084)[0] ** 2 * sum(takt(0.8 * L_LED, F_MIN, v, 17, 0.084)[1:]) / 3) for v in (6.6, 12, 18))
    print(f'  prad skuteczny (suma uzwojen) {skut:.2f} A wobec 2,08 A z karty; straty w miedzi {(skut**2)/2*R_L*1e3:.0f} mW')

    print(f'\n3. Stabilnosc: R_COMP {R_COMP/1e3:.1f} kohm, C_COMP {C_COMP*1e9:.0f} nF, 8-35 V, jasnosc 2,5-100 %, gm +-50 %, C_O 4-8 uF')
    z = np.array([zapas_petli(L_LED * a, f, vin, vf, i, rd, GM * g, co) for a, f, vin, vf, (i, rd), g, co in itertools.product(
        (0.8, 1.2), (F_MIN, F_MAX), (8, 14, 35), (14, 17), ((0.080, 8), (0.080, 40), (0.008, 60), (0.002, 200)), (0.5, 1.5), (4e-6, 8e-6))])
    print(f'  {len(z)} przypadkow: zapas fazy >= {z[:,0].min():.0f} st. (Infineon: > 60), zapas wzmocnienia >= {z[:,1].min():.0f} dB  '
          f'{ocen(z[:,0].min() > 60 and z[:,1].min() > 10, "stabilnosc")}')

    print('\n4. Prad diod w stanach przejsciowych (granica przyjeta 100 mA = prad typowy z karty panelu)')
    zdarzenia = [
        ('wlaczenie i skok jasnosci 10 -> 100 %', lambda t: 13.6, lambda t: 0.008 if 6e-3 < t < 9e-3 else I_LED),
        ('rozruch silnika 12 -> 7 -> 12 V w 1 ms', lambda t: np.interp(t, (6e-3, 7e-3, 9e-3, 10e-3), (11.6, 6.6, 6.6, 11.6)), lambda t: I_LED),
        ('zrzut obciazenia 14 -> 35 V w 5 ms', lambda t: np.interp(t, (6e-3, 11e-3), (13.6, 34.6)), lambda t: I_LED)]
    baza = przypadki(L_UH, R_CS, R_COMP, C_COMP, gm=(0.5, 1.5))
    nb = len(baza['L'])
    j = np.ones(nb)
    t, il, _, najw = symulacja(zloz([baza] * 3), 12e-3, lambda t: np.concatenate([z_[1](t) * j for z_ in zdarzenia]),
                               lambda t: np.concatenate([z_[2](t) * j for z_ in zdarzenia]), 60e-9, 20)
    for k, (nazwa, _, _) in enumerate(zdarzenia):
        x = il[:, k * nb:(k + 1) * nb] * 1e3
        pocz, po = x[t < 6e-3].max(), x[t > 6e-3]
        gora = max(pocz, po.max()) if k == 0 else po.max()
        dol = '' if k == 0 else f', najmniej {po.min():.0f} mA'
        print(f'  {nazwa:40s} najwyzej {gora:4.0f} mA{dol}, klucz {najw[k*nb:(k+1)*nb].max():.2f} A  {ocen(gora <= 100, nazwa)}')

    print('\n5. Pobor podswietlenia 80 mA')
    for vin in (6.6, 8.6, 11.6, 14.0, 17.6, 35.0):
        d, ip, vds, p = sepic(vin, 17.0)
        print(f'  wejscie {vin:4.1f} V: wypelnienie {d*100:2.0f} %, szczyt {ip:.2f} A, na kluczu {vds:4.1f} V wobec 100 V, '
              f'sprawnosc {14*I_LED/sepic(vin, 14.0)[3]*100:.0f} % (14 V) / {17*I_LED/p*100:.0f} % (17 V)  {ocen(vds < 80, "napiecie klucza")}')

    print('\nBLAD: ' + '; '.join(dict.fromkeys(bledy)) if bledy else f'\nOK - dlawik {L_UH} uH spelnia wszystkie warunki')
    return 1 if bledy else 0


if __name__ == '__main__':
    sys.exit(main())
