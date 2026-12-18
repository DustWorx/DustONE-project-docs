#!/usr/bin/env python3
"""Arkusz 7.1 — pamięć logów S25FL128L (SPI1), akcelerometr AIS2IH i czujnik ciśnienia KP464 (SPI2) na szynie VDD3_3.

Decyzje Pawła 13.12.2026: pamięć Infineon S25FL128LAGMFM010 (zamiast W25Q128JV), C1215 2,2 → 1,5 µF (arkusz 1.2 rew. C).
Źródła: Infineon S25FL128L 002-00124 (2,7–3,6 V; 03h ≤ 50 MHz, 0Bh ≤ 133 MHz; czuwanie 20 µA, uśpienie głębokie 2 µA; program/kasowanie
40 mA; tPU ≤ 300 µs; VCC odsprzęganie ~0,1 µF); ST AIS2IH DS12421 Rev 4 (Vdd 1,62–3,6 V, 140/180 µA wysoka wydajność, SPI ≤ 10 MHz,
100 nF + 10 µF przy VDD jako typowa praktyka, 100 nF przy Vdd_IO); Infineon KP464 Rev. 1.20 (3,0–5,25 V, ≤ 3,5 mA, SPI ≤ 5 MHz,
VIH ≥ 1,8 V, VIL ≤ 0,8 V, VOH ≥ VDD − 0,4 V przy 2 mA, start ≤ 10 ms, C ≥ 30 nF typ. 100 nF); STM32G474 DS12288 (VIH ≥ 0,7·VDD,
VIL ≤ 0,3·VDD, VOH ≥ VDD − 0,4 V przy 8 mA); TPS65381A-Q1 SLVSDJ1A 4.5 (VDD3/5: 1–5 µF łącznie).
"""

print('1. Pobór z VDD3_3 (tylko gdy ECU nie śpi)')
odb = [('S25FL128L — program/kasowanie (szczyt)', 40.0), ('S25FL128L — odczyt 42,5 MHz (typ.)', 15.0),
       ('AIS2IH — wysoka wydajność', 0.18), ('KP464 — pomiar', 3.5), ('R7101 przy CS# niskim', 3.3 / 10e3 * 1e3)]
for n, i in odb:
    print(f'   {n:42s} ≤ {i:6.2f} mA')
szczyt = 40.0 + 0.18 + 3.5 + 0.33
print(f'   Szczyt arkusza (zapis do pamięci + oba czujniki): {szczyt:.1f} mA; moc w LDO PMIC (6 V → 3,3 V): {szczyt*2.7:.0f} mW chwilowo')

print('\n2. Pojemność szyny VDD3_3 (limit 1–5 µF)')
przed = 4.72
c1215 = -(2.2 - 1.5)
nowe = 4 * 0.1
po = przed + c1215 + nowe
print(f'   przed 7.1: {przed:.2f} µF; C1215 2,2 → 1,5 µF: {c1215:+.2f} µF; C7101–C7104 4 × 100 nF: +{nowe:.2f} µF → {po:.2f} µF '
      f'({"OK" if 1.0 <= po <= 5.0 else "POZA"}, zapas {5.0-po:.2f} µF)')
print('   10 µF przy AIS2IH (typowa praktyka ST): pole C7105 nieobsadzone za R7102 (0 Ω) — po obsadzeniu przy 0 Ω szyna 14,42 µF (próba na stole);')
print('   opcja filtra R7102 = 100 Ω + C7105: spadek 180 µA × 100 Ω = 18 mV, stała czasowa ~1 ms, szyna bez zmian (Z44, Z59)')
print('   C1215 przy 3,3 V po spadku z DC-bias musi mieć ≥ 1 µF (karta PMIC, pin 21) — numer z krzywą w kroku BOM')

print('\n3. Zegary SPI (PCLK = 170 MHz, dzielnik 2^n)')
f = 170.0
for nazwa, fmax in (('SPI1 S25FL128L, 03h', 50.0), ('SPI2 AIS2IH', 10.0), ('SPI2 KP464', 5.0)):
    for n in range(1, 9):
        fs = f / 2 ** n
        if fs <= fmax:
            print(f'   {nazwa:22s} ≤ {fmax:5.1f} MHz → dzielnik {2**n:3d}: {fs:6.2f} MHz')
            break
print('   SPI2 wspólna z TLE9104 [B/C] — tryb i dzielnik ustawiane przed każdą transakcją (AIS2IH: tryb 3; KP464: SDI na zboczu opadającym)')

print('\n4. Poziomy logiczne przy VDD3_3 3,0–3,6 V')
for vdd in (3.0, 3.3, 3.6):
    mcu_voh, mcu_vol = vdd - 0.4, 0.4
    mcu_vih, mcu_vil = 0.7 * vdd, 0.3 * vdd
    kp_voh = vdd - 0.4
    print(f'   VDD {vdd:.1f} V: MCU → KP464: wysoki {mcu_voh:.2f} V ≥ 1,8 V, niski {mcu_vol:.2f} V ≤ 0,8 V; '
          f'KP464 SDO → MCU: wysoki {kp_voh:.2f} V ≥ {mcu_vih:.2f} V')
print('   S25FL128L i AIS2IH zasilane z tej samej szyny co procesor — poziomy CMOS jednej rodziny napięć')

print('\n5. Czasy startu po załączeniu VDD3_3')
for n, t in (('S25FL128L (tPU)', 0.3), ('KP464 (z autodiagnostyką)', 10.0)):
    print(f'   {n:28s} ≤ {t:5.1f} ms')
print('   AIS2IH: karta nie podaje czasu rozruchu — firmware czyta WHO_AM_I po ≥ 10 ms i powtarza; brak odpowiedzi — obsługa usterki czujnika wg firmware.md')
print('   Pierwsza komunikacja SPI po starcie: ≥ 10 ms (KP464 najwolniejszy)')

print('\n6. Pojemność pamięci (bez zmian względem W25Q128JV)')
print(f'   128 Mbit = {128 // 8} MB; sektor 4 kB, 100 000 cykli — stałe w scripts/bilans_logu.py aktualne')
