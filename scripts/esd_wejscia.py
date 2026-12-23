#!/usr/bin/env python3
"""O-077 — wyładowanie ESD na przewodach wejść cyfrowych z przesuwnikiem N-MOSFET (START_SW, WHEEL_SW, CAM_IN).

Dren przesuwnika (onsemi BVSS138L, VDS 50 V, bez diod ESD bramki — arkusze 4.3, 5.2) leży bezpośrednio na przewodzie;
jedyną ochroną jest kondensator przy złączu. Ładunek wyładowania Q = U × C_ESD przechodzi na kondensator
(stała 330 Ω × 330 pF ≈ 0,1 µs — prawie cały ładunek trafia do kondensatora), napięcie resztkowe ≈ Q / C_ef.

Wymaganie: SYS-ENV-012 — ±8 kV (poziom ISO 10605). Modele: IEC 61000-4-2 / ISO 10605 150 pF i ISO 10605 330 pF (gorszy).
Kryterium (decyzja Pawła 22.12.2026: rozwiązanie zajmujące najmniej miejsca): napięcie stałe linii + napięcie resztkowe
< VDS 50 V z zapasem ≥ 10 V — dren nie wchodzi w przebicie; bez dodatkowych elementów (zmiana wartości kondensatora).

Założenie DC-bias (Z61): MLCC X7R 50 V zachowuje ≥ 80 % pojemności przy 5 V i ≥ 50 % przy 14,4 V (1206) — zachowawczo.
Źródła: KEMET C1206C105K5RACAUTO (1 µF 50 V X7R 1206), Yageo AC0603KRX7R9BB104 (100 nF 50 V X7R 0603) — obie AEC-Q200;
onsemi BSS138LT1/D (BVSS138LT1G: VDS 50 V).
"""
U_ESD = 8000.0
MODELE = {'150 pF (IEC 61000-4-2)': 150e-12, '330 pF (ISO 10605)': 330e-12}
VDS = 50.0
ZAPAS = 10.0

# (linia, kondensator, stara wartość, nowa wartość [F], współczynnik DC-bias, napięcie stałe linii, R ładowania, opis czasu)
LINIE = [
    ('START_SW', 'C5204', 10e-9, 1e-6, 0.5, 14.4, 20e3, 'R5201 do VBAT_PROT; przycisk'),
    ('WHEEL_SW', 'C4310', 4.7e-9, 100e-9, 0.8, 5.0, 2.2e3, 'R4310 + D4310 z VSOUT1; kontaktron koła'),
    ('CAM_IN', 'C4320', 4.7e-9, 100e-9, 0.8, 5.0, 2.2e3, 'R4320 + D4320 z VSOUT1; czujnik wałka [4T], open collector'),
]

print('1. Napięcie resztkowe na drenie przesuwnika po wyładowaniu ±8 kV')
for linia, ref, stara, nowa, kdc, udc, r, opis in LINIE:
    for nazwa, c_esd in MODELE.items():
        u_old = U_ESD * c_esd / (stara + c_esd)
        u_new = U_ESD * c_esd / (nowa * kdc + c_esd)
        print(f'   {linia:8s} {ref} {nazwa:22s}: dawniej {stara*1e9:5.1f} nF → {u_old:5.0f} V; teraz {nowa*1e9:6.0f} nF '
              f'(ef. ≥ {nowa*kdc*1e9:4.0f} nF) → {u_new:5.1f} V + {udc:4.1f} V = {u_new+udc:5.1f} V (VDS {VDS:.0f} V)')
        assert u_new + udc <= VDS - ZAPAS, f'{linia}: za mało zapasu względem VDS'
print('   Wszystkie linie: dren poniżej VDS z zapasem ≥ 10 V w obu modelach — bez przebicia lawinowego, bez dodatkowych elementów')

print('\n2. Stałe czasowe (wpływ na sygnał)')
for linia, ref, stara, nowa, kdc, udc, r, opis in LINIE:
    tau = r * nowa
    print(f'   {linia:8s}: τ = {r/1e3:.1f} kΩ × {nowa*1e9:.0f} nF = {tau*1e3:5.2f} ms ({opis})')
# koło: 250 km/h, obwód 1,9 m, 1 magnes → 36,5 Hz; zamknięcie kontaktronu ~5 % obrotu → ≥ 1,4 ms
f_kolo = 250 / 3.6 / 1.9
t_imp = 0.05 / f_kolo
tau_kolo = 2.2e3 * 100e-9
print(f'   koło przy 250 km/h: {f_kolo:.1f} Hz, impuls ≥ {t_imp*1e3:.1f} ms > 3τ = {3*tau_kolo*1e3:.2f} ms → OK')
assert t_imp > 3 * tau_kolo
f_walek = 12000 / 60 / 2
print(f'   wałek [4T] przy 12 000 obr/min: {f_walek:.0f} Hz, okres {1e3/f_walek:.0f} ms > 3τ → OK')
tau_start = 20e3 * 1e-6
t_prog = tau_start * __import__('math').log(14.4 / (14.4 - 4.0))
print(f'   START: po podłączeniu akumulatora linia przekracza próg przesuwnika (~4 V) po ≤ {t_prog*1e3:.1f} ms (firmware filtruje drgania styku); '
      f'przez ten czas wejście WAKE widzi stan niski (możliwe jedno wybudzenie TJA1043 po podłączeniu akumulatora — bez skutków)')
print('   Przy wciśnięciu przycisku kondensator 1 µF rozładowuje się przez styk (≤ 14 µC) — dodatkowy prąd zwilżania styku')
