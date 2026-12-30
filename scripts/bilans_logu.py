#!/usr/bin/env python3
"""Bilans czarnej skrzynki (O-042) i podzial S25FL128L (O-067; do 13.12.2026 W25Q128JV): strumien danych, przydzialy, RAM, zuzycie pamieci.

Kanaly i czestotliwosci to propozycja (firmware.md F.1) - po zmianie tabeli
KANALY skrypt przelicza wszystko. Kod wyjscia 1, gdy przydzialy przekraczaja
50 % pojemnosci (SYS-RES-002) albo zywotnosc pierscienia < 5000 h pracy silnika.
"""
import sys

# (nazwa, bajty na probke, Hz)
KANALY = [
    ('naglowek ramki: znacznik czasu 4 B + licznik 2 B', 6, 100),
    ('obroty, wyprzedzenie zadane, kat iskry przechwycony', 6, 100),
    ('napiecie kondensatora, szczyt wzbudzajacego', 4, 100),
    ('stany: maszyna stanow, synchronizacja, kill, START, flagi DTC', 6, 100),
    ('akcelerometr 3 osie x 16 bit', 6, 200),
    ('temperatury cieczy i powietrza, akumulator, VDD5, VSOUT1', 10, 10),
    ('bieg, predkosc kola, cisnienie, temperatura ECU', 8, 10),
]
SEKTOR = 4096                 # B, sektor kasowania S25FL128L (Infineon 002-00124)
STRONA = 256                  # B, programowanie
PRZED, PO = 10.0, 5.0         # s, ECU-LOG-006
ZDARZENIA = 16                # slotow na zdarzenia
PIERSCIEN_S = 8 * 60          # s, dlugosc pierscienia ciaglego
CYKLE = 100_000               # kasowan na sektor (karta S25FL128L, minimum)
PAMIEC = 16 * 1024 * 1024     # 128 Mbit = 16 MB (O-067; S25FL128L od 13.12.2026)
GRANICA = 0.50                # SYS-RES-002
DZIENNIK = 256 * 1024         # B, dziennik usterek i zdarzen (F.4)
REKORD = 64                   # B, rekord dziennika z ramka danych (F.4)
PELNE = 3                     # pelne rekordy wystapien kodu w jednej pracy silnika (E.2.6, ECU-DIA-007)
KODY, KODY_MAX, WPIS = 112, 128, 16   # kody UDS (E.3.3), miejsca w tabeli kodow, B na kod (E.2.6)
OBRAZ = 448 * 1024            # obszar obrazu aplikacji ECU (firmware.md H.1)

def strumien():
    return sum(b * hz for _, b, hz in KANALY)

def podzial():
    bps = strumien()
    zd = bps * (PRZED + PO)
    zd_sekt = -(-int(zd) // SEKTOR) * SEKTOR
    pier = -(-int(bps * PIERSCIEN_S) // SEKTOR) * SEKTOR
    return pier, zd_sekt, [
        ('pierscien ciagly (ostatnie %d min pracy)' % (PIERSCIEN_S // 60), pier),
        ('zdarzenia: %d x %.0f s (%d kB po zaokragleniu do sektorow)' % (ZDARZENIA, PRZED + PO, zd_sekt // 1024), ZDARZENIA * zd_sekt),
        ('dziennik usterek i zdarzen (rekordy %d B, F.4)' % REKORD, DZIENNIK),
        ('mapy: 3 profile x 2 kopie x 16 kB', 3 * 2 * 16 * 1024),
        ('profil granic, konfiguracja, rekord transakcji: po 2 kopie', 6 * SEKTOR),
        ('liczniki (dziennik z wyrownywaniem zuzycia)', 64 * 1024),
        ('histogram ECU-LOG-009', 2 * SEKTOR),
        ('tabela kodow usterek: %d x %d B, 2 kopie (E.2.6)' % (KODY_MAX, WPIS), 2 * SEKTOR),
        ('obraz aplikacji ECU: nowy (H.1)', OBRAZ),
        ('obraz aplikacji ECU: poprzedni (H.1)', OBRAZ),
    ]

def main():
    bps = strumien()
    print(f'Strumien: {bps} B/s = {bps/1024:.2f} kB/s')
    for n, b, hz in KANALY:
        print(f'  {n:58s} {b:3d} B x {hz:4d} Hz = {b*hz:5d} B/s')
    pier, zd_sekt, podz = podzial()
    uzyte = sum(v for _, v in podz)
    print(f'\nPodzial S25FL128L ({PAMIEC // 1024 // 1024} MB):')
    for n, v in podz:
        print(f'  {n:62s} {v/1024:8.0f} kB')
    print(f'  {"razem":62s} {uzyte/1024:8.0f} kB  ({100*uzyte/PAMIEC:.0f} %), granica {GRANICA:.0%}, rezerwa {(PAMIEC-uzyte)/1024/1024:.1f} MB')
    zycie_h = CYKLE * pier / bps / 3600
    print(f'\nZuzycie pierscienia: kazdy sektor kasowany co {pier/bps/60:.1f} min pracy silnika;'
          f' {CYKLE} cykli = {zycie_h:,.0f} h pracy silnika')
    rek = DZIENNIK // REKORD
    na_kod = 2 * PELNE + 1    # wystapienie i ustapienie + jeden rekord z suma przy zatrzymaniu silnika
    print(f'Dziennik: {rek} rekordow; migajacy kod daje najwyzej {na_kod} rekordow na prace silnika -> miejsca na {rek // na_kod} prac;'
          f' wszystkie {KODY} kodow naraz: {KODY * na_kod} rekordow = {100 * KODY * na_kod / rek:.0f} % dziennika')
    bez = rek / (3600 / 4)    # bez ograniczenia: blad co 4 s (0,5 s potwierdzenia + 2 s ustapienia + przerwa), 2 rekordy
    print(f'  bez ograniczenia blad wracajacy co 4 s zapelnilby dziennik w {bez / 2:.1f} h jazdy')
    tabela = KODY_MAX * WPIS
    print(f'Tabela kodow: {tabela} B w RAM; kopia miesci sie w sektorze: {tabela <= SEKTOR}')
    ram = 2 * STRONA * 4
    print(f'RAM: bufor stron {ram} B (podwojny, 4 strony) - przed zanikiem zasilania traci sie najwyzej '
          f'{4*STRONA/bps*1000:.0f} ms danych')
    ok = uzyte <= GRANICA * PAMIEC and zycie_h >= 5000 and tabela <= SEKTOR and KODY <= KODY_MAX and rek // na_kod >= 100
    print('\nOK' if ok else '\nPRZEKROCZENIE')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
