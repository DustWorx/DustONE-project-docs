#!/usr/bin/env python3
"""Arkusz 5.4 — przełącznik zasilania HMI (ECU-PWR-011, SYS-COM-010): domyślnie załączony, ochrona zwarciowa, ≤ 5 µA w uśpieniu.

Układ: VBAT_IN (gałąź mocy, przed D1102 — zwarcie kabla HMI nie dotyka zasilania logiki ECU) → Q5401 SQS415ENW (P-MOSFET,
źródło do VBAT_IN) → F5401 PTC MF-SM075-2 → HMI_PWR (złącze 8.1). Bramka: R5401 470 kΩ do masy (domyślnie załączony),
D5401 SZBZX84C15L bramka–źródło (VGS ≥ −15,6 V). Wyłączenie: PB1 (HMI_PWR_OFF, wysoki) → U5401 PUMD3: NPN (R1 = R2 = 10 kΩ)
ściąga wejście PNP, PNP zwiera bramkę do źródła. Bez zasilania procesora NPN zatkany (R2 baza–emiter) → HMI zasilane.
Odwrotna polaryzacja: HMI ma własną ochronę wejścia (produkt.md H.11 — architektura jak ECU).
Do 31.12.2026: Q5401 BUK6M61-60P, R5401 2,2 MΩ, F5401 MF-SM050-2 — w p. 5 policzone dla porównania (decyzje Pawła 31.12.2026).
Źródła: Vishay SQS415ENW (dok. 77427 Rev. C: −40 V, RDS(on) ≤ 16,1 mΩ przy −10 V, ≤ 23 mΩ przy −4,5 V, ≤ 27 mΩ przy 175 °C,
VGS(th) −1,5…−2,5 V, gfs 30 S, Ciss 3710 typ. / 4825 maks. pF, Crss ≤ 297 pF, IDM 64 A, RthJC ≤ 2,4 K/W, wykres Zth str. 6,
AEC-Q101); Nexperia BUK6M61-60P (2.09.2024, Zth(j-mb) rys. 4); Nexperia PUMD3 (SOT363, 50 V, 100 mA, R1 7–13 kΩ, R2/R1 0,8–1,2,
AEC-Q101; NXP Rev. 11); onsemi SZBZX84C15LT1G (13,8–15,6 V przy 5 mA, IR ≤ 50 nA przy 10,5 V); Bourns MF-SM REV. AA:
MF-SM075-2 (30 V, Imax 80 A, Ihold 0,75 A, Itrip 1,5 A przy 23 °C, Rmin 0,23 Ω, R1max 1,0 Ω, trip ≤ 0,3 s przy 8 A, AEC-Q200),
MF-SM050-2 (60 V, Imax 40 A, Rmin 0,35 Ω, R1max 1,4 Ω, trip ≤ 4,0 s przy 2,5 A). Błąd = kod 1 (ok. 20 s).
"""
import math
import sys

bledy = []


def ocen(opis, ok, tekst):
    print(f'   {"OK  " if ok else "BŁĄD"}  {opis}: {tekst}')
    if not ok:
        bledy.append(opis)


R_G, VZ = 470e3, (13.8, 15.6)
P_HMI, P_HMI_MAX = 2.47, 3.27                      # W: typowo i ciągle najwyżej (hmi_szyny.py)
TJ_MAX, V_SZCZYT = 175.0, 33.8                     # °C z kart obu tranzystorów; V — SYS-ENV-009 (ochrona_wejscia.py)
TAU = (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2)         # s — stałe czasowe modelu Zth (dopasowanie do wykresów z kart)
TRANZYSTOR = {
    'SQS415ENW': dict(vds=40, idm=64, zth=(0.0, 0.1984, 0.3969, 0.0, 1.1255, 0.7487), rtyp=0.0130, rmax=0.0161, k=27 / 16.1, ciss=4825e-12, ciss_typ=3710e-12, crss=297e-12, gfs=30.0),
    'BUK6M61-60P': dict(vds=60, idm=108, zth=(0.1927, 0.0458, 0.3101, 0.6565, 0.3164, 0.0), rtyp=0.048, rmax=0.061, k=130 / 61, ciss=1060e-12, ciss_typ=1060e-12, crss=70e-12, gfs=18.0),
}
VTH = 2.0                                          # V, typ. w obu kartach
C_POLA = 8e-3                                      # J/K — podstawa tranzystora z polem miedzi pod nią (ocena, Z56)
# PTC: Rmin, R1max, I²t do zadziałania w 23 °C [A²s]: typowo (wykres czasu zadziałania) i najwolniejszy egzemplarz (granica z tabeli), Imax, Vmax
PTC = {'MF-SM075-2': dict(rmin=0.23, rmax=1.00, i2t=5.5, i2t_max=11.0, imax=80, vmax=30),
       'MF-SM050-2': dict(rmin=0.35, rmax=1.40, i2t=4.5, i2t_max=11.25, imax=40, vmax=60)}


def zwarcie(q, r25, r_ptc, i2t23, t0, r_przew, rg, wlaczanie, u=14.4):
    """Zwarcie kabla HMI do zadziałania PTC. Zwraca: prąd szczytowy, czas, najwyższą temperaturę kryształu, energię w tranzystorze.
    wlaczanie=True: przełącznik włącza się na już zwarty kabel (bramka ładowana przez rg, tranzystor przechodzi przez obszar liniowy)."""
    granica = i2t23 * (125 - t0) / 102             # PTC przeskakuje ok. 125 °C — im cieplejszy na starcie, tym mniej I²t
    x, tmb, tj, naj, i2t, t, i_max, en = [0.0] * len(TAU), t0, t0, t0, 0.0, 0.0, 0.0, 0.0
    vgs, tau_g = (0.0 if wlaczanie else u), rg * q['ciss']
    while i2t < granica and t < 0.3:
        rds = r25 * (1 + (q['k'] - 1) * max(tj - 25, 0) / 150)
        i_on = u / (r_ptc + r_przew + rds)
        i = min(q['gfs'] * max(vgs - VTH, 0.0), i_on)
        liniowo = i < i_on
        dt = min(2e-5, tau_g / 500) if liniowo else 2e-5
        p = i * (u - i * (r_ptc + r_przew))
        if vgs < u:
            c = q['ciss'] + (q['crss'] * q['gfs'] * (r_ptc + r_przew) if liniowo and i > 0 else 0)   # pojemność Millera
            vgs = min(vgs + (u - vgs) / rg / c * dt, u)
        x = [a + (p * r - a) * (1 - math.exp(-dt / ta)) for a, r, ta in zip(x, q['zth'], TAU)]
        tmb += p * dt / C_POLA
        tj = tmb + sum(x)
        i2t += i * i * dt
        en += p * dt
        t += dt
        naj, i_max = max(naj, tj), max(i_max, i)
    return i_max, t, naj, en


def start(q, rg, c_hmi, u=14.4, l_w=2e-6, r=0.33):
    """Ładowanie wejścia HMI przez wiązkę 2 µH: prąd szczytowy i najwyższe napięcie na HMI."""
    vgs = v = i = im = vm = t = 0.0
    dt = 5e-8
    while t < 20e-3:
        i = min(max(i + (u - v - i * r) / l_w * dt, 0.0), q['gfs'] * max(vgs - VTH, 0.0))
        v += (i - (0.05 if v > 7 else 0.0)) / c_hmi * dt
        vgs += (u - vgs) / rg / q['ciss_typ'] * dt
        im, vm, t = max(im, i), max(vm, v), t + dt
        if v > 0.99 * u and i < 0.3:
            break
    return im, vm


Q, F = TRANZYSTOR['SQS415ENW'], PTC['MF-SM075-2']

print('1. Napięcia Q5401 (załączony, PNP zatkany)')
for vb in (7.0, 9.0, 12.6, 14.4, 18.0, 35.5):
    vgs = -min(vb, VZ[1])
    i_z = max(0.0, vb - VZ[0]) / R_G
    print(f'   VBAT {vb:4.1f} V: VGS {vgs:6.1f} V (≤ 20 V), prąd przez R5401 i Zener {i_z*1e6:4.1f} µA; prąd HMI typowo {P_HMI/vb*1e3:4.0f} mA')
print('   VGS(th) ≤ −2,5 V: przy 7 V nadwyżka ≥ 4,5 V — pełne załączenie także przy rozruchu')
ocen('VDS wyłączonego tranzystora', V_SZCZYT < 0.9 * Q['vds'], f'{V_SZCZYT} V (utrata akumulatora przy pracy, ≤ 3 ms) wobec {Q["vds"]} V')

print('\n2. Uśpienie (przełącznik załączony, procesor bez zasilania)')
for vb in (12.6, 14.4):
    i_z = 0.05e-6 + max(0.0, vb - VZ[0]) / R_G
    i_tot = i_z + 0.1e-6 + 0.1e-6
    ocen(f'pobór przy {vb} V', i_tot <= 5e-6, f'≤ {i_tot*1e6:.2f} µA (Zener ≤ {i_z*1e6:.2f}, IGSS ≤ 0,1, PNP ICBO ≤ 0,1) wobec przydziału 5 µA')
print(f'   dlatego nie 100 kΩ: byłoby {(0.25e-6 + (14.4 - VZ[0]) / 100e3)*1e6:.1f} µA przy 14,4 V')

print('\n3. Start HMI — R5401 razem z pojemnością bramki daje łagodne włączanie')
for n, rg in (('SQS415ENW', R_G), ('BUK6M61-60P', 2.2e6)):
    q = TRANZYSTOR[n]
    w = [start(q, rg, c) for c in (10e-6, 47e-6)]
    print(f'   {n:12s} R5401 {rg/1e3:5.0f} kΩ: stała czasowa {rg*q["ciss"]*1e3:.1f} ms; wejście HMI 10 / 47 µF: szczyt {w[0][0]:.0f} / {w[1][0]:.0f} A, '
          f'napięcie na HMI ≤ {max(a[1] for a in w):.1f} V')
print('   wyłączenie: PNP ładuje bramkę prądem mA — dziesiątki µs')

print('\n4. Sterowanie z PB1 przez PUMD3')
r1_max, r1_min = 13e3, 7e3
for vdd in (3.0, 3.3):
    voh = vdd - 0.1
    ib = (voh - 0.75) / r1_max - 0.75 / (0.8 * r1_max)
    print(f'   VDD {vdd} V: prąd bazy NPN ≥ {ib*1e3:.3f} mA (R1 maks., R2/R1 0,8) → kolektor do {ib*30*1e3:.1f} mA przy hFE ≥ 30')
for vb in (12.6, 14.4, 35.5):
    i_in = (vb - 0.75) / r1_min
    print(f'   VBAT {vb:4.1f} V: prąd wejścia PNP ≤ {i_in*1e3:.1f} mA (R1 min.); moc R1 ≤ {i_in**2*r1_min*1e3:.0f} mW (Ptot PUMD3 300 mW, '
          f'tylko przy wyłączonym HMI)')
print(f'   PNP trzyma bramkę przeciw R5401: {35.5/R_G*1e6:.0f} µA przy 35,5 V — nasyca się z dużym zapasem')
print(f'   wyłączony: VGS ≈ −VCEsat ≈ −0,1 V; zatkany PNP: VCE = VBAT − |VGS| ≤ {35.5-VZ[1]:.1f} V < 50 V')

print('\n5. Zwarcie kabla HMI przy 14,4 V — najwyższa temperatura kryształu Q5401 (granica 175 °C) do zadziałania F5401')
UKLADY = (('obecny', 'SQS415ENW', 'MF-SM075-2', R_G), ('nowy tranzystor, stary rezystor', 'SQS415ENW', 'MF-SM075-2', 2.2e6),
          ('do 31.12.2026', 'BUK6M61-60P', 'MF-SM050-2', 2.2e6))
for opis, nq, nf, rg in UKLADY:
    q, f = TRANZYSTOR[nq], PTC[nf]
    print(f'   {opis}: {nq}, {nf}, R5401 {rg/1e3:.0f} kΩ')
    for tryb, wl in (('zwarcie w czasie pracy', False), ('włączenie na zwarty kabel', True)):
        for przyp, rp, i2t, r25, rw in (('typowo', math.sqrt(f['rmin'] * f['rmax']), f['i2t'], q['rtyp'], 0.10),
                                        ('najgorzej', f['rmin'], f['i2t_max'], q['rmax'], 0.05)):
            w, t0 = max(((zwarcie(q, r25, rp, i2t, t, rw, rg, wl), t) for t in (-40, 23, 83)), key=lambda a: a[0][2])
            tekst = f'{w[2]:.0f} °C (start {t0} °C, szczyt {w[0]:.0f} A, {w[1]*1e3:.1f} ms, {w[3]:.2f} J)'
            if opis == 'obecny':
                ocen(f'{tryb}, {przyp}', w[2] <= TJ_MAX and w[0] <= min(q['idm'], f['imax']), tekst)
            else:
                print(f'         {tryb}, {przyp}: {tekst}{"  ponad granicą" if w[2] > TJ_MAX else ""}')
i2t = F['i2t_max'] * (125 + 40) / 102
for opis, mm2 in (('ścieżka HMI_PWR 1,0 mm × 35 µm', 0.035), ('pas VBAT_IN 1,2 mm × 30 µm (In2)', 0.036)):
    dt = 2.0e-8 * i2t / ((mm2 * 1e-6) ** 2 * 3.45e6)
    ocen(opis, dt < 100, f'nagrzanie ≤ {dt:.0f} K (I²t najwolniejszego PTC przy −40 °C {i2t:.0f} A²s)')
print('   zwarcie płynie z gałęzi mocy (VBAT_IN) — D1102, F1101 i zasilanie logiki ECU poza obwodem (SYS-COM-008)')
print(f'   F5401 ma {F["vmax"]} V: szczyt {V_SZCZYT} V trafia na niego tylko przy już zwartym kablu i jednoczesnej utracie akumulatora (podwójna usterka)')

print('\n6. Prąd trzymania F5401 (karta Bourns MF-SM, „Thermal Derating Chart”) wobec poboru HMI — pełna tabela w hmi_szyny.py p. 4')
i_hmi = P_HMI_MAX / 12.6
ocen('83 °C w ECU, 12,6 V', i_hmi <= 0.372, f'trzyma 372 mA, HMI ciągle ≤ {i_hmi*1e3:.0f} mA')

print('\nWynik: ' + ('OK — wszystkie kryteria spełnione' if not bledy else 'BŁĄD — ' + '; '.join(bledy)))
sys.exit(1 if bledy else 0)
