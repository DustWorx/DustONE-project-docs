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
Kod wyjścia 1 przy błędach 1–4.
"""
import os, re
from collections import defaultdict

TU = os.path.dirname(os.path.abspath(__file__))
SZYNY = {'GND', 'VDD3_3', 'VDD5', 'VBAT_PROT', 'NC'}
# Łączna pojemność nominalna na szynie (wszystkie arkusze) — karta TPS65381A-Q1 SLVSDJ1A rozdz. 4.5
POJEMNOSC = {'VDD5': (1e-6, 5e-6), 'VDD3_3': (1e-6, 5e-6), 'VSOUT1': (0.5e-6, 10e-6),
             'VBAT_PROT': (10e-6, 100e-6)}   # VBATP: zasobnik 10–100 µF — TI SLVA611A tab. 1 pin 29
# Sieci połączone z szyną stałoprądowo (koralik, filtr) — ich pojemność obciąża stabilizator szyny (decyzja Pawła 29.11.2026)
PODSIECI = {'VDDA': 'VDD3_3'}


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


def kontroluj(arkusze):
    bledy, otwarte = [], []
    mcu = piny_mcu()
    widziane = {}
    for a in arkusze:
        pref = a.nr.replace('.', '')
        for r in a.elementy:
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
                    bledy.append(f'{tag}: {s} → {port} ({nr}) — brak takiej pary w produkt.md 3.1')
        for r, e in sorted(a.elementy.items()):
            if e['status'] == '⚠':
                otwarte.append(f'{tag}: {r} {e["wartosc"]} — {e["zrodlo"]}')
        for d in a.decyzje:
            otwarte.append(f'{tag}: decyzja — {d}')
    suma = defaultdict(float)
    for a in arkusze:
        for (r, p), s in a.piny.items():
            s = PODSIECI.get(s, s)
            if r.startswith('C') and s in POJEMNOSC:
                c = wartosc_c(a.elementy[r]['wartosc'])
                if c:
                    suma[s] += c
    for s, (lo, hi) in POJEMNOSC.items():
        if s in suma and not (lo <= suma[s] <= hi):
            bledy.append(f'szyna {s}: łączna pojemność {suma[s]*1e6:.2f} µF poza {lo*1e6:g}–{hi*1e6:g} µF (karta PMIC 4.5 / SLVA611A)')
    kontroluj.pojemnosci = dict(suma)
    return bledy, otwarte
