#!/usr/bin/env python3
"""HMI: czy BT818Q-R zdazy narysowac ekran wzorcowy (HMI-UI-015) na panelu RVT35HITNWC00-B (O-082).

EVE nie ma pamieci calego obrazu: kazda linie sklada od nowa, w czasie jednej linii panelu.
Linia, ktora nie zdazy, to widoczne zaklocenie obrazu. Panel ma fizycznie 320 x 480, wiec jedna linia
panelu to jedna KOLUMNA obrazu poziomego 480 x 320.

Zrodla:
  [PG] Bridgetek BRT_AN_033 wersja 2.8 (20.02.2026), 2.11.7 tabela 6 i 6.1 (uklad ASTC, kafelki 2 x 2 bloki)
  [DS] Bridgetek BT817/8 karta BRT_000302 wersja 1.2, 4.2, 4.4, 4.5 (zegar 72 MHz, flash 288 Mbit/s, PCLK = zegar / REG_PCLK)
  [ER] Bridgetek BRT_TN_005 wersja 1.0 (jedyna znana wada: polecenie po DISPLAY; obejscie: drugie DISPLAY)
  [RV] Riverdi RVT35HITNWC00-B Rev 1.2, tabela czasow RGB (zegar 10-20 MHz)
  [IL] ILITEK ILI9488 V090, 4.5.1 (tryb RGB, 60-70 Hz)
Kod wyjscia 1, gdy ktorakolwiek granica jest przekroczona.
"""
import sys

F_SYS = 72e6                       # [DS] CLKSEL = 72 MHz z kwarcu 12 MHz
REG_PCLK = 6                       # PCLK = 12 MHz
HSW, HBP, HACT, HFP = 10, 20, 320, 43   # [RV] typowe 10/20/320/40; HFP + 3 dla 60 Hz
VSW, VBP, VACT, VFP = 2, 8, 480, 18     # [RV] typowe
NEAREST, BILINEAR = 16, 2          # punktow na takt [PG tabela 6], obrazy ASTC, bez obrotu ekranu
DL_LIMIT = 1536                    # 75 % z 2048 polecen (SYS-RES-003, HMI-UI-015)
DL_EKRAN = 1000                    # gorna granica szacunku dla ekranu wzorcowego
RAM_G_LIMIT = 768                  # KB, 75 % z 1 MB
FLASH = 288e6 / 8                  # B/s [DS 4.4]
QSPI = 20e6 * 4 / 8                # B/s, zalozone 20 MHz (karta: do 30 MHz)
bledy = []


def sprawdz(opis, wartosc, granica, jedn, minimum=False):
    ok = wartosc >= granica if minimum else wartosc <= granica
    print(f'  {opis:66s}{wartosc:9.1f} {jedn:6s} {">=" if minimum else "<="} {granica:8.1f}   {"OK" if ok else "BLAD"}')
    if not ok:
        bledy.append(opis)


# (nazwa, punktow w linii w jednym ekranie, filtr, czy podwojone przy animowanym przejsciu ekranow)
# Najgorsza linia: kazda warstwa zajmuje cala wysokosc obrazu (320 punktow), choc naprawde tak nie bedzie.
WARSTWY = [
    ('czyszczenie', 320, NEAREST, False),
    ('tlo pelnoekranowe', 320, NEAREST, True),
    ('tarcze wskaznikow', 320, NEAREST, True),
    ('pola liczbowe z cieniem (2 warstwy)', 640, NEAREST, True),
    ('nakladki polprzezroczyste (2 warstwy)', 640, NEAREST, False),
    ('wskazowki obracane', 320, BILINEAR, True),
    ('poswiaty wskazowek', 320, BILINEAR, True),
    ('ikony animowane, skalowane', 320, BILINEAR, True),
]


def takty(przejscie):
    return sum(p * (2 if przejscie and x2 else 1) / f for _, p, f, x2 in WARSTWY)


print('1. Czasy panelu')
h, v = HSW + HBP + HACT + HFP, VSW + VBP + VACT + VFP
pclk = F_SYS / REG_PCLK
hz = pclk / h / v
linia = h * REG_PCLK
print(f'  linia {h} x {v}, zegar {pclk/1e6:.0f} MHz, linia {h/pclk*1e6:.2f} us = {linia} taktow ukladu')
sprawdz('zegar panelu - dol', pclk / 1e6, 10, 'MHz', True)
sprawdz('zegar panelu - gora', pclk / 1e6, 20, 'MHz')
sprawdz('odswiezanie - dol', hz, 60, 'Hz', True)
sprawdz('odswiezanie - gora', hz, 70, 'Hz')
sprawdz('takty na linie (uklad i tak bierze co najmniej 2048)', linia, 2048, 'takt', True)

print('2. Rysowanie najgorszej linii, obrazy przygotowane w kierunku panelu (REG_ROTATE = 0)')
ekran, przej = takty(False), takty(True)
sprawdz(f'zwykly ekran: {ekran:.0f} taktow obrazu + pelna lista {DL_LIMIT} polecen', ekran + DL_LIMIT, linia, 'takt')
sprawdz(f'przejscie ekranow: {przej:.0f} taktow obrazu + {DL_EKRAN} polecen', przej + DL_EKRAN, linia, 'takt')
print(f'  zapas przy przejsciu: {100 * (1 - (przej + DL_EKRAN) / linia):.0f} %; '
      f'najdluzsza lista w czasie przejscia: {int(linia - przej)} polecen')

print('3. Gdyby ekran obracal sam uklad (REG_ROTATE = 2) - predkosci karta nie podaje')
for opis, t in (('zwykly ekran', ekran), ('przejscie ekranow', przej)):
    print(f'  {opis}: zdazy, gdy rysowanie nie jest wolniejsze niz {(linia - DL_EKRAN) / t:.2f} x')
print('  -> obrazy, czcionki i film obrocone juz w plikach; obrot w ukladzie tylko jako opcja po pomiarze REG_UNDERRUN')

print('4. Pamiec graficzna RAM_G - wszystko rysowane z niej, nic wprost z pamieci flash')


def astc(w, h_, blok):
    bw, bh = -(-w // blok), -(-h_ // blok)
    return bw * bh * 16


def l4(n, w, h_):
    return n * w * h_ / 2


POZYCJE = [
    ('tla, 2 ekrany (biezacy i nastepny), ASTC 5 x 5', 2 * astc(320, 480, 5)),
    ('tarcze 3 x 160 x 160, 2 ekrany, ASTC 4 x 4', 2 * 3 * astc(160, 160, 4)),
    ('wskazowki 24 x 96, 2 ekrany, ASTC 4 x 4', 2 * 3 * astc(24, 96, 4)),
    ('poswiaty 160 x 160, 2 ekrany, ASTC 8 x 8', 2 * 3 * astc(160, 160, 8)),
    ('czcionka cyfr 56 x 96 i 32 x 56, po 14 znakow', l4(14, 56, 96) + l4(14, 32, 56)),
    ('czcionki pelne 22 x 36 i 14 x 22, po 130 znakow', l4(130, 22, 36) + l4(130, 14, 22)),
    ('8 ikon animowanych 64 x 64, 2 klatki, ASTC 4 x 4', 8 * 2 * astc(64, 64, 4)),
    ('32 ikony stale 48 x 48, ASTC 4 x 4', 32 * astc(48, 48, 4)),
]
for n, b in POZYCJE:
    print(f'  {n:66s}{b/1024:9.1f} KB')
ram = sum(b for _, b in POZYCJE) / 1024
sprawdz('razem w pracy', ram, RAM_G_LIMIT, 'KB')
film = 320 * 480 * 2 / 1024
sprawdz('animacja startowa: klatka RGB565 + czcionki', film + (POZYCJE[4][1] + POZYCJE[5][1]) / 1024, RAM_G_LIMIT, 'KB')

print('5. Przesylanie')
ikony = 8 * astc(64, 64, 4) * 30
sprawdz('klatki ikon z flash do RAM_G, 30 klatek/s (udzial lacza)', 100 * ikony / FLASH, 50, '%')
nowy = sum(b for n, b in POZYCJE if '2 ekrany' in n) / 2
print(f'  obrazy nowego ekranu przy zmianie profilu: {nowy/1024:.0f} KB = {nowy/FLASH*1e3:.1f} ms przy pelnej predkosci flash (HMI-UI-016: 500 ms)')
sprawdz('lista polecen 60 razy na sekunde przez Quad-SPI (udzial lacza)', 100 * DL_LIMIT * 4 * 60 / QSPI, 50, '%')
bezp = FLASH * h / pclk
print(f'  dlaczego nie wprost z flash: w czasie linii flash daje {bezp:.0f} B, a jedno tlo ASTC 4 x 4 to {astc(320,16,4)} B na kafelki')

print()
print('BLAD: ' + '; '.join(bledy) if bledy else 'OK - ekran wzorcowy miesci sie w czasie linii i w pamieci')
sys.exit(1 if bledy else 0)
