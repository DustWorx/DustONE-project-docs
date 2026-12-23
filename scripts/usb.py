#!/usr/bin/env python3
"""Arkusz 6.2 — USB z izolacją galwaniczną (decyzje Pawła 12.12.2026): izolator TI ISOUSB211-Q1, ochrona ESD ST USBLC6-2SC6Y,
obecność kabla z wyjścia V1OK izolatora na PC13 (USB_DET), USB nie budzi ECU.

Układ: gniazdo USB-C (tryb urządzenia, Rd 5,1 kΩ na CC1/CC2) → USBLC6-2SC6Y (D+, D−, VBUS) → strona 1 ISOUSB211-Q1 zasilana z VBUS
(wewnętrzne LDO 3,3 V i 1,8 V) | bariera | strona 2 zasilana z VDD3_3 (VBUS2 = V3P3V2 = VCC2) → DD+/DD− wprost na PA12/PA11,
V1OK → PC13. Masa strony 1 = GND_USB (masa laptopa), odizolowana od masy ECU.
Źródła: TI ISOUSB211-Q1 SLLSFW6B (lipiec 2026): zalecane warunki pracy (VBUS 4,25–5,5 V; V3P3V 3,0–3,6 V; VCC 2,4–5,5 V;
TA −40…+125 °C), pobory (VBUS/V3P3V: FS odbiór 12/15,3 mA, nadawanie 9,5/13 mA, bezczynność 7,4/11 mA, bez podłączenia
6,2/8,5 mA strona górna i 6,2/8,9 mA strona dolna; VCC/V1P8V ≤ 0,55 mA w FS), V1OK: VOH ≥ V3P3V − 0,2 V przy −3 mA, VOL ≤ 0,2 V
przy 3 mA; kondensatory rozdz. 8.5 (V3P3V 0,1 µF; VBUS 1 µF; V1P8V 2 µF + 0,1 µF + 10 nF; peryferium: VBUS łącznie ≥ 5 µF
i < 10 µF, 100 nF przy gnieździe); izolacja DP-28: VIOTM 8000 VPK, VIOSM 12800 VPK, CIO 1,2 pF, IEC 61000-4-2 ±8 kV kontakt
przez barierę; zakończenie linii wewnętrzne (FS 28–44 Ω). ST USBLC6-2SC6Y (Doc ID 023201 Rev 2): VBR ≥ 6 V, upływ ≤ 150 nA,
pojemność 2,5 pF typ., ISO 10605 15 kV kontakt / 25 kV powietrze, AEC-Q101. STM32G474 (DS12288): VIH ≥ 0,7·VDD,
VIL ≤ 0,3·VDD (wejścia FT/TT). USB Type-C: Rd 5,1 kΩ ±10 %. USB 2.0 rozdz. 7.2.4.1: pojemność VBUS urządzenia ≤ 10 µF.
"""

I_LED_USB = (5.25 - 2.55) / 2200        # dioda USB na arkuszu 9.1: VBUS maks., VF min. przy 1 mA, R9104 2,2 kΩ (scripts/diody_serwisowe.py p. 1)
print('1. Napięcie VBUS na stronie 1 izolatora')
VBUS_MIN_ISO = 4.25
for v_port, opis in ((4.75, 'port USB-C, dolna granica 5 V −5 %'), (4.40, 'port USB 2.0 przez hub (najgorszy przypadek)')):
    i = 0.0153 + 0.00055 + I_LED_USB      # izolator + VCC1 + dioda serwisowa USB (arkusz 9.1)
    spadek = i * 0.25                       # kabel 2 × 0,125 Ω (USB 2.0: ≤ 0,25 V przy 500 mA)
    v = v_port - spadek
    print(f'   {opis}: {v_port:.2f} V − spadek kabla {spadek*1e3:.0f} mV = {v:.2f} V '
          f'{"≥" if v >= VBUS_MIN_ISO else "<"} 4,25 V (minimum izolatora)')
print('   Porty starsze niż USB-C mogą dać 4,40 V — z zapasem 0,14 V. Poniżej 4,25 V izolator nie wystartuje: brak połączenia, bez uszkodzenia.')

print('\n2. Pobór z VBUS (strona laptopa)')
i_max = 0.0153 + 0.00055 + I_LED_USB + 0.15e-6
print(f'   ISOUSB211-Q1 strona 1 ≤ 15,3 mA + VCC1 ≤ 0,55 mA + dioda USB (9.1) ≤ {I_LED_USB*1e3:.2f} mA + upływ USBLC6 ≤ 0,15 µA = {i_max*1e3:.1f} mA')
print(f'   Limit urządzenia nieskonfigurowanego USB 2.0: 100 mA — zapas {100 - i_max*1e3:.0f} mA')

print('\n3. Pojemność na VBUS')
c_vbus = 2.2e-6 + 4.7e-6 + 0.1e-6
TOL, DCB = 0.10, 0.10      # tolerancja ±10 %; DC-bias przy 5,25 V dla X7R 50 V ≤ 10 % (Z61 — do potwierdzenia krzywą producenta)
c_min, c_max = c_vbus * (1 - TOL) * (1 - DCB), c_vbus * (1 + TOL)
print(f'   C6203 2,2 µF 50 V 1206 (przy pinie VBUS1) + C6202 4,7 µF 50 V 1210 + C6201 100 nF (przy gnieździe) = {c_vbus*1e6:.1f} µF nominalnie')
print(f'   skrajnie: {c_min*1e6:.2f} µF (−{TOL:.0%} tolerancja, −{DCB:.0%} DC-bias, Z61) … {c_max*1e6:.2f} µF (+{TOL:.0%}, bez napięcia)')
print(f'   TI: ≥ 5 µF łącznie, USB 2.0: ≤ 10 µF → {"OK" if 5e-6 <= c_min and c_max < 10e-6 else "POZA ZAKRESEM"}')
assert 5e-6 <= c_min and c_max < 10e-6
print('   Rew. C arkusza 6.2 (21.12.2026): 50 V zamiast 16 V — X7R 16 V w 0805 tracił przy 5 V ok. 35 % pojemności')

print('\n4. Obciążenie szyny VDD3_3 (strona 2, tylko gdy ECU nie śpi)')
for stan, i_v3, i_vcc in (('bez kabla', 0.0089, 0.00055), ('bezczynność', 0.011, 0.00055), ('odbiór FS', 0.0153, 0.00055)):
    i = i_v3 + i_vcc
    print(f'   {stan:12s}: ≤ {i*1e3:4.1f} mA, moc w izolatorze ≤ {i*3.6*1e3:3.0f} mW; w PMIC (LDO z 6 V) ≤ {i*(6.0-3.3)*1e3:3.0f} mW')
print('   W uśpieniu VDD3_3 wyłączona — izolator nie pobiera nic z akumulatora (bilans uśpienia bez zmian)')
print('   Dodatkowa pojemność na VDD3_3: tylko C6208 100 nF (VBUS2, V3P3V2 i VCC2 w jednym węźle przy pinach 24, 27, 28);'
      ' 1 µF z rozdz. 8.5 dotyczy wejścia LDO przy 5 V — w trybie 3,3 V LDO jest zwarte')

print('\n5. Sygnał obecności kabla V1OK → PC13 (USB_DET)')
for vdd in (3.0, 3.3, 3.6):
    voh, vol = vdd - 0.2, 0.2
    vih, vil = 0.7 * vdd, 0.3 * vdd
    print(f'   VDD3_3 {vdd:.1f} V: V1OK wysoki ≥ {voh:.2f} V wobec VIH {vih:.2f} V (zapas {voh-vih:.2f} V); '
          f'niski ≤ {vol:.2f} V wobec VIL {vil:.2f} V (zapas {vil-vol:.2f} V)')
print('   Izolator i procesor zasilane z tej samej szyny — V1OK nie przekroczy VDD procesora, brak wstrzykiwania prądu w uśpieniu')
print('   Stan po starcie strony 2: ważny po czasie startu izolatora ≤ 8 ms (TPWRUP) — firmware czyta USB_DET najwcześniej po 10 ms')
print('   PC13 (errata ES0430 rev. 9 pkt 2.2.9, w dokumentach projektu cytowana jako 2.2.8: zbocza na PC13 mogą zgubić kilka taktów LSE): zbocze przy włożeniu/wyjęciu kabla i przy starcie ECU')
lse = 32768
print(f'   — kilka taktów po {1/lse*1e6:.1f} µs = ok. 0,1 ms na zbocze, przy ~4 zboczach na sesję: < 1 ms dziennie wobec 20 ppm kwarcu (1,7 s/dobę)')

print('\n6. Linie CC (Rd, tryb urządzenia)')
for r in (5.1e3 * 0.99, 5.1e3 * 1.01):
    print(f'   Rd {r/1e3:.3f} kΩ w granicy Type-C 4,59–5,61 kΩ (5,1 kΩ ±10 %)')
print('   Rd przez cały czas na GND_USB — źródło USB-C włącza VBUS tylko po wykryciu Rd; bez Rd laptop z gniazdem USB-C nie poda VBUS')

print('\n7. Wyładowania (ESD) i bariera')
print('   Gniazdo: USBLC6-2SC6Y na D+, D−, VBUS (15 kV kontakt, ISO 10605) — między gniazdem a izolatorem, przy gnieździe')
print('   Bariera: ISOUSB211-Q1 ±8 kV kontakt (IEC 61000-4-2) przez barierę, VIOTM 8000 VPK — bez kondensatora mostkującego masy')
c_gun, c_wysp = 150e-12, 10e-12
v = 8000 * c_gun / (c_gun + c_wysp + 1.2e-12)
print(f'   Wyładowanie 8 kV w nieobciążone gniazdo: wyspa GND_USB (~10 pF) dochodzi do ~{v/1e3:.1f} kV względem masy ECU — w granicy VIOTM;')
print('   PCB: odstęp miedzi wyspy od reszty płytki ≥ 4 mm na wszystkich warstwach (przebicie powietrza ~3 kV/mm), bez miedzi pod izolatorem')

print('\n8. Straty cieplne w obudowie ECU')
p2 = (0.0089 + 0.00055) * 3.3
p1 = (0.0153 + 0.00055) * 5.0
print(f'   Bez kabla (jazda): strona 2 ≤ {p2*1e3:.0f} mW. Z kablem i transmisją: + strona 1 ≤ {p1*1e3:.0f} mW z zasilania laptopa')
print(f'   RθJA 44 °C/W (DP-28): przyrost ≤ {(p1+0.0153*3.3)*44:.1f} K — pomijalny wobec TA ≤ +125 °C')
