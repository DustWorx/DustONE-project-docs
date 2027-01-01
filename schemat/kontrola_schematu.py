#!/usr/bin/env python3
"""Kontrola arkuszy schematu (wywoływana z schemat/generuj.py).

0. Oznaczenia elementów jednoznaczne w całym schemacie i zgodne z numerem arkusza (1.1 → R1101…).
1. Każdy pin każdego układu podłączony albo jawnie NC.
2. Każdy element z tabeli ma podłączone piny i odwrotnie — bez sierot.
3. Sieć z jednym połączeniem na arkuszu musi wychodzić z arkusza albo być szyną zasilania.
4. Odwołania do pinów MCU w etykietach („PD1 (83)”) zgodne z tabelą produkt.md 3.1.
5. Element ze statusem ⚠ wypisany jako pozycja otwarta arkusza.
6. Łączna pojemność nominalna na szynach VDD5, VDD3_3 (z VDDA za koralikiem), VSOUT1, VBAT_PROT w granicach karty PMIC i listy kontrolnej TI.
7. Żadna kreska nie kończy się w powietrzu (koniec bez wyprowadzenia, etykiety, kropki ani innej kreski).
8. Piny procesora: port zgodny z danymi ST, każdy pin I/O na dokładnie jednym arkuszu, pin z przydziałem w 3.1 nie jest NC.
   Część układu na drugim arkuszu (kontynuacja) zwolniona z numeracji i jednoznaczności oznaczeń.
9. Etykieta „sieć → PX (n)” zgodna z siecią pinu n na arkuszu procesora.
10. Nazwy pinów układów i złączy po angielsku — bez polskich znaków i polskich słów (decyzja Pawła 21.12.2026).
Zestaw HMI (arkusze H1…): te same reguły z własnymi szynami i przydziałem pinów z scripts/piny_hmi.py.
Kod wyjścia 1 przy błędach 1–4.
"""
import os, re
from collections import defaultdict

TU = os.path.dirname(os.path.abspath(__file__))
SZYNY_ECU = {'GND', 'VDD3_3', 'VDDA', 'VDD5', 'VSOUT1', 'VBAT_PROT', 'NC'}
# Łączna pojemność nominalna na szynie (wszystkie arkusze) — karta TPS65381A-Q1 SLVSDJ1A rozdz. 4.5
POJEMNOSC_ECU = {'VDD5': (1e-6, 5e-6), 'VDD3_3': (1e-6, 5e-6), 'VSOUT1': (0.5e-6, 10e-6),
                 'VBAT_PROT': (10e-6, 100e-6)}   # VBATP: zasobnik 10–100 µF — TI SLVA611A tab. 1 pin 29
# Sieci połączone z szyną stałoprądowo (koralik, filtr) — ich pojemność obciąża stabilizator szyny (decyzja Pawła 29.11.2026)
PODSIECI_ECU = {'VDDA': 'VDD3_3',
                'ACC_VDD': 'VDD3_3'}   # AIS2IH za R7102 — domyślnie 0 Ω (arkusz 7.1, Z59)
# Elementy nieobsadzone (opcja montażu) nie wliczają się do pojemności szyny — wartość z obsadzeniem drukowana osobno

# HMI: wejście razem z kondensatorem przy złączu ≤ 47 µF (łagodny start, scripts/hmi_zasilanie.py p. 3); wyjście MCP16331 ≥ 40 µF nominalnie
# (≥ 20 µF pod napięciem, scripts/hmi_wejscie.py p. 2); wyjście TLS810D1 ≥ 1 µF (karta P_5.1, u nas 2,2 µF)
SZYNY_HMI = {'GND', 'VBAT_HMI', 'VDD3_15', 'VDD5_CAN', 'VDD1V2', 'NC'}
POJEMNOSC_HMI = {'VBAT_HMI': (10e-6, 47e-6), 'VDD3_15': (40e-6, 200e-6), 'VDD5_CAN': (2e-6, 20e-6),
                 'VDD1V2': (4.7e-6, 22e-6)}      # stabilizator w BT818Q: ≥ 3,3 µF pod napięciem (scripts/hmi_grafika.py p. 2)
PODSIECI_HMI = {'HMI_PWR': 'VBAT_HMI', 'VDDA': 'VDD3_15'}


def wartosc_c(s):
    m = re.match(r'\s*([\d,\.]+)\s*(µF|uF|nF|pF)', s)
    if not m:
        return None
    return float(m.group(1).replace(',', '.')) * {'µF': 1e-6, 'uF': 1e-6, 'nF': 1e-9, 'pF': 1e-12}[m.group(2)]


def piny_mcu():
    s = open(os.path.join(TU, '..', 'produkt.md'), encoding='utf-8').read()
    a = s.index('### 3.1 Przydział pinów'); b = s.index('\n### ', a + 10)
    return {(m.group(1), m.group(2)): m.group(3) for m in
            re.finditer(r'^\| (P[A-G]\d+) \| (\d+) \| ([^|]+)\|', s[a:b], re.M)}


def piny_mcu_hmi():
    """Przydział pinów procesora HMI: (port, numer) -> sieć — z listy PRZYDZIAL w scripts/piny_hmi.py i numerów LQFP100."""
    numer = {port: nr for nr, port in piny_io().items()}
    s = open(os.path.join(TU, '..', 'scripts', 'piny_hmi.py'), encoding='utf-8').read()
    s = s[s.index('PRZYDZIAL = ['):s.index('OGRANICZENIA = {')]
    return {(port, numer[port]): siec for siec, port in re.findall(r"^    \('(\w+)', '(P[A-G]\d+)'", s, re.M)}


def piny_io():
    """Wszystkie wyprowadzenia I/O procesora z danych ST (schemat/dane/stm32g474vet_io.csv): numer -> port."""
    wynik = {}
    for linia in open(os.path.join(TU, 'dane', 'stm32g474vet_io.csv'), encoding='utf-8'):
        if linia.startswith('#') or linia.startswith('nazwa'):
            continue
        nazwa, nr = linia.strip().split(';')
        wynik[nr] = nazwa.split('-')[0]
    return wynik


def kontrola_mcu(arkusze, mcu, bledy, tabela='produkt.md 3.1'):
    """8. Piny procesora: nazwa portu zgodna z danymi ST, każdy pin I/O na dokładnie jednym arkuszu,
    pin z przydziałem w produkt.md 3.1 nie może być NC."""
    io = piny_io()
    pokrycie = defaultdict(list)
    przydzielone = {nr for (_, nr) in mcu}
    for a in arkusze:
        for ref, nazwy in a.ic_nazwy.items():
            if not a.elementy.get(ref, {}).get('wartosc', '').startswith('STM32G4'):
                continue
            for nr, nazwa in nazwy.items():
                if nr not in io:
                    continue
                port = re.split(r'[ -]', nazwa)[0]
                if port != io[nr]:
                    bledy.append(f'arkusz {a.nr}: {ref}.{nr} opisany „{nazwa}”, a wg danych ST to {io[nr]}')
                pokrycie[nr].append(a.nr)
                siec = mcu.get((port, nr)) if isinstance(mcu, dict) and tabela.endswith('piny_hmi.py') else None
                if siec and a.piny.get((ref, nr)) != siec:
                    bledy.append(f'arkusz {a.nr}: {ref}.{nr} ({port}) ma sieć {a.piny.get((ref, nr))}, a w {tabela} jest {siec}')
                if a.piny.get((ref, nr)) == 'NC' and nr in przydzielone:
                    bledy.append(f'arkusz {a.nr}: {ref}.{nr} ({io[nr]}) NC, a ma przydział w {tabela}')
    if pokrycie:
        for nr, port in sorted(io.items(), key=lambda t: int(t[0])):
            if len(pokrycie[nr]) != 1:
                bledy.append(f'procesor: pin {nr} ({port}) na arkuszach {pokrycie[nr] or "żadnym"} — wymagany dokładnie jeden')
    for (port, nr) in mcu:
        if io.get(nr) != port:
            bledy.append(f'{tabela}: {port} ({nr}) niezgodne z danymi ST ({io.get(nr)})')
    # 9. etykieta „sieć → arkusz PX (n)” na innym arkuszu: na arkuszu procesora pin n musi mieć tę samą sieć
    siec_pinu = {}
    for a in arkusze:
        for ref in a.ic_nazwy:
            if a.elementy.get(ref, {}).get('wartosc', '').startswith('STM32G4'):
                for nr in a.ic_nazwy[ref]:
                    if (ref, nr) in a.piny:
                        siec_pinu[nr] = (a.nr, a.piny[(ref, nr)])
    for a in arkusze:
        for siec, cel in getattr(a, 'etykiety', []):
            for port, nr in re.findall(r'(P[A-G]\d+) \((\d+)\)', cel):
                if nr in siec_pinu and siec_pinu[nr][1] != siec:
                    bledy.append(f'arkusz {a.nr}: etykieta {siec} → {port} ({nr}), a na arkuszu {siec_pinu[nr][0]} pin {nr} ma sieć {siec_pinu[nr][1]}')


POLSKIE = {'MASA', 'ZAPAS', 'KOLO', 'KOŁO', 'WALEK', 'WAŁEK', 'CISN', 'CIŚN', 'AKUM', 'CIECZ', 'POW', 'BIEG', 'CZ', 'WZB', 'CEWKA', 'PRZEK',
           'WTR', 'LAMPA', 'MOCY', 'PRZ', 'OBUDOWA', 'ZAS', 'ZASIL', 'WYJ', 'WEJ', 'ZAPLON', 'ZAPŁON', 'DIODA'}


def kontrola_nazw_pinow(arkusze, bledy):
    for a in arkusze:
        for ref, nazwy in a.ic_nazwy.items():
            for p, n in nazwy.items():
                slowa = {w.upper() for w in re.split(r'[^0-9A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+', n) if w}
                if re.search(r'[ĄĆĘŁŃÓŚŹŻąćęłńóśźż]', n) or slowa & POLSKIE:
                    bledy.append(f'arkusz {a.nr}: {ref}.{p} „{n}” — nazwa pinu po polsku; piny po angielsku')


def kontroluj(arkusze, zestaw='ECU'):
    bledy, otwarte = [], []
    if zestaw == 'HMI':
        mcu, tabela, SZYNY, POJEMNOSC, PODSIECI = piny_mcu_hmi(), 'scripts/piny_hmi.py', SZYNY_HMI, POJEMNOSC_HMI, PODSIECI_HMI
    else:
        mcu, tabela, SZYNY, POJEMNOSC, PODSIECI = piny_mcu(), 'produkt.md 3.1', SZYNY_ECU, POJEMNOSC_ECU, PODSIECI_ECU
    widziane = {}
    numery = {a.nr for a in arkusze}
    for a in arkusze:
        pref = a.nr.replace('.', '').lstrip('H')
        for r in a.elementy:
            kont = getattr(a, 'kontynuacje', {})
            if r in kont:                       # część układu z innego arkusza (np. U2101 na 2.1 i 2.2)
                if kont[r] not in numery or not any(b.nr == kont[r] and r in b.elementy for b in arkusze):
                    bledy.append(f'arkusz {a.nr}: {r} — kontynuacja z arkusza {kont[r]}, którego nie ma albo nie zawiera {r}')
                continue
            num = ''.join(c for c in r if c.isdigit())
            if not num.startswith(pref) or len(num) != len(pref) + 2:
                bledy.append(f'arkusz {a.nr}: {r} — oznaczenie poza numeracją arkusza ({pref}xx)')
            if r in widziane:
                bledy.append(f'{r} na arkuszach {widziane[r]} i {a.nr}')
            widziane[r] = a.nr
    for a in arkusze:
        tag = f'arkusz {a.nr}'
        for ref, piny in a.ic_piny.items():
            brak = sorted(p for p in piny if (ref, p) not in a.piny)
            if brak:
                bledy.append(f'{tag}: {ref} — piny bez połączenia i bez NC: {", ".join(brak)}')
        puste = [w[2] if w[0] == 'sieć' else w[0] for w in a._komorki_listy() if 'brak uzasadnienia' in w[4]]
        if puste:
            bledy.append(f'{tag}: brak uzasadnienia na liście połączeń: {", ".join(puste)}')
        for k in a.wiszace():
            bledy.append(f'{tag}: kreska sieci {a.punkty[k]} kończy się w powietrzu w punkcie {k}')
        uzyte = {r for r, _ in a.piny}
        for r in sorted(set(a.elementy) - uzyte):
            bledy.append(f'{tag}: {r} w tabeli, ale nie narysowany')
        for r in sorted(uzyte - set(a.elementy)):
            bledy.append(f'{tag}: {r} narysowany, ale bez wiersza w tabeli')
        polaczenia = defaultdict(list)
        for (r, p), s in a.piny.items():
            polaczenia[s].append(f'{r}.{p}')
        zewn = {s for s, _ in getattr(a, 'etykiety', [])}
        for s, lista in sorted(polaczenia.items()):
            if len(lista) == 1 and s not in SZYNY and s not in zewn:
                bledy.append(f'{tag}: sieć {s} ma jedno połączenie ({lista[0]}) i nie wychodzi z arkusza')
        for s, cel in getattr(a, 'etykiety', []):
            for port, nr in re.findall(r'(P[A-G]\d+) \((\d+)\)', cel):
                if (port, nr) not in mcu:
                    bledy.append(f'{tag}: {s} → {port} ({nr}) — brak takiej pary w {tabela}')
        for r, e in sorted(a.elementy.items()):
            if e['status'] == '⚠':
                otwarte.append(f'{tag}: {r} {e["wartosc"]} — {e["zrodlo"]}')
        for d in a.decyzje:
            otwarte.append(f'{tag}: decyzja — {d}')
    suma = defaultdict(float)
    opcje = defaultdict(float)
    for a in arkusze:
        for (r, p), s in a.piny.items():
            s = PODSIECI.get(s, s)
            if r.startswith('C') and s in POJEMNOSC:
                e = a.elementy[r]
                c = wartosc_c(e['wartosc'])
                if c and 'nieobsadz' in (e['wartosc'] + e['numer']).lower():
                    opcje[s] += c
                elif c:
                    suma[s] += c
    for s, (lo, hi) in POJEMNOSC.items():
        if s in suma and not (lo <= suma[s] <= hi):
            bledy.append(f'szyna {s}: łączna pojemność {suma[s]*1e6:.2f} µF poza {lo*1e6:g}–{hi*1e6:g} µF ({"scripts/hmi_wejscie.py" if zestaw == "HMI" else "karta PMIC 4.5 / SLVA611A"})')
    kontroluj.pojemnosci = dict(suma)
    kontroluj.opcje = dict(opcje)
    kontrola_mcu(arkusze, mcu, bledy, tabela)
    kontrola_nazw_pinow(arkusze, bledy)
    return bledy, otwarte
