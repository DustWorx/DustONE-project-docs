#!/usr/bin/env python3
"""Zbiera z arkuszy wszystkie wskazówki dla PCB do schemat/PCB.md (sekcja między znacznikami ARKUSZE-START / ARKUSZE-KONIEC).

Źródło: uwagi arkuszy (a.uwagi) i opisy elementów (pole „źródło wartości”), które mówią o rozmieszczeniu, ścieżkach,
strefach, odstępach, przelotkach i polach miedzi. Część ogólna schemat/PCB.md (nad znacznikami) jest pisana ręcznie.
Kompletność (plik aktualny względem arkuszy) sprawdza scripts/kontrola.py.

Uruchomienie: python3 scripts/wytyczne_pcb.py   (--sprawdz: tylko porównanie, kod wyjścia 1 gdy plik nieaktualny)
"""
import os, sys, re
TU = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(TU, '..', 'schemat')
sys.path[:0] = [S, os.path.join(S, 'ecu'), os.path.join(S, 'lib'), os.path.join(S, 'dane')]
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import generuj

PLIK = os.path.join(S, 'PCB.md')
START, KONIEC = '<!-- ARKUSZE-START -->', '<!-- ARKUSZE-KONIEC -->'
KLUCZ = re.compile(r'\bPCB\b|przy pin|przy złącz|przy gnieźdz|przelotk|pol(e|em|a) miedzi|ścieżk|strefa WN|strefy WN|odstęp|'
                   r'para skręcon|jak najkrótsz|tuż przy|przy krawędzi|sitodruk|pad(zie|em)? termiczn|płyt[aęy] Al|podkładk', re.I)


def zbierz():
    wynik = []
    for m in generuj.ARKUSZE:
        a = m.rysuj(); plt.close('all')
        uw = [u for u in a.uwagi if KLUCZ.search(u)]
        el = [(r, e['zrodlo']) for r, e in sorted(a.elementy.items()) if KLUCZ.search(e['zrodlo'])]
        if uw or el:
            wynik.append((a.nr, a.tytul if hasattr(a, 'tytul') else '', uw, el))
    return wynik


def tresc(dane):
    w = [START, '', '_Sekcja generowana przez `scripts/wytyczne_pcb.py` z uwag arkuszy i opisów elementów — nie edytować ręcznie._', '']
    for nr, tytul, uw, el in dane:
        w.append(f'### Arkusz {nr}' + (f' — {tytul}' if tytul else ''))
        w.append('')
        for u in uw:
            w.append(f'- {u}')
        for r, z in el:
            w.append(f'- **{r}:** {z}')
        w.append('')
    w.append(KONIEC)
    return '\n'.join(w)


def main():
    dane = zbierz()
    stary = open(PLIK, encoding='utf-8').read() if os.path.exists(PLIK) else ''
    if START not in stary:
        print(f'{PLIK}: brak znaczników {START} / {KONIEC}'); return 1
    nowy = stary[:stary.index(START)] + tresc(dane) + stary[stary.index(KONIEC) + len(KONIEC):]
    if '--sprawdz' in sys.argv:
        if nowy != stary:
            print('✗ schemat/PCB.md: sekcja z arkuszy nieaktualna — python3 scripts/wytyczne_pcb.py'); return 1
        print('schemat/PCB.md: aktualny'); return 0
    open(PLIK, 'w', encoding='utf-8').write(nowy)
    print(f'schemat/PCB.md: {sum(len(u) + len(e) for _, _, u, e in dane)} wskazówek z {len(dane)} arkuszy')
    return 0


if __name__ == '__main__':
    sys.exit(main())
