#!/usr/bin/env python3
"""Lista materiałowa ECU (BOM) z narysowanych arkuszy — nie z pamięci.

1. Zbiera wszystkie elementy arkuszy (schemat/generuj.ARKUSZE).
2. Każdemu przypisuje numer producenta z schemat/dane/bom.py: po oznaczeniu (elementy z numerem
   na arkuszu) albo po wartości i obudowie (bierne „do doboru”). Element bez numeru = błąd.
3. Sprawdza zgodność arkusz ↔ BOM: numer z arkusza musi zawierać wzorzec z NA_ARKUSZU.
4. Liczy ilości w wariantach A, B, C (produkt.md 3.3): arkusze 3.1 → A, 3.4/3.5/5.5 → B/C,
   wyjątki po oznaczeniu, wartości zależne od wariantu (R4413, R3316/R3317).
5. Zapisuje schemat/wynik/ECU-BOM.xlsx (do zakupu: lista ECU A z zamiennikami, różnice B/C, nieobsadzone, wtyki i narzędzia)
   oraz ECU-BOM.csv (pełna lista A/B/C z kwalifikacją i statusem — źródło dla PCB i kontroli zmian w git).
   Ceny, sklepy i ilości zakupu prowadzi Paweł (decyzja 23.12.2026) — skrypt podaje ilość na 1 ECU.

Uruchomienie: python3 scripts/bom.py   (kod wyjścia 1 przy brakach lub niezgodności)
              python3 scripts/bom.py --sprawdz   (nie zapisuje; błąd, gdy pliki w wynik/ są nieaktualne — scripts/kontrola.py)
"""
import os, sys, csv, io, collections
TU = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(TU, '..', 'schemat')
sys.path[:0] = [S, os.path.join(S, 'ecu'), os.path.join(S, 'lib'), os.path.join(S, 'dane')]
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import generuj
import bom as D

WARIANTY = 'ABC'
OGOLNE = D.OGOLNE


def elementy():
    wynik = []
    for m in generuj.ARKUSZE:
        a = m.rysuj()
        for ref, e in a.elementy.items():
            wynik.append(dict(ref=ref, ark=a.nr, **e))
        plt.close('all')
    return wynik


ZGODNOSC = ('1:1', 'z warunkiem', 'inny footprint')
CZCIONKA = 'Arial'
KOLORY = {'naglowek': '1F3864', 'slaba': 'FFF2CC', '1:1': 'E2EFDA', 'z warunkiem': 'FCE4D6', 'inny footprint': 'F8CBAD'}


def zamienniki_tekst(numer):
    """Zamienniki jako jedna linia do CSV."""
    if numer not in D.ZAMIENNIKI:
        return ''
    return ' | '.join(f'{n} ({p}; {z})' for n, p, z, _ in D.ZAMIENNIKI[numer][1])


def tabele_xlsx(wiersze, dnp):
    """Zawartość arkuszy XLSX: {nazwa: (szerokości, [wiersz nagłówka, wiersze…])}. Nagłówek w pierwszym wierszu —
    plik można wczytać wprost do narzędzia BOM dystrybutora."""
    zam = ['Dostępność (22–23.12.2026)']
    for k in (1, 2):
        zam += [f'Zamiennik {k}', f'Producent zam. {k}', f'Zgodność {k}', f'Uwaga do zam. {k}']

    def zam_kol(numer):
        if numer not in D.ZAMIENNIKI:
            return [''] * 9
        dost, lista = D.ZAMIENNIKI[numer]
        w = [dost]
        for k in range(2):
            w += list(lista[k][:4]) if k < len(lista) else [''] * 4
        return w

    a = [['Lp', 'Oznaczenia', 'Ilość na 1 ECU', 'Numer producenta', 'Producent', 'Opis', 'Kwalifikacja'] + zam]
    for r in wiersze:
        if r[3]:
            a.append([len(a), ', '.join(r[12]['A']), r[3], r[1], r[0], r[2], r[8]] + zam_kol(r[1]))
    bc = [['Lp', 'Numer producenta', 'Producent', 'Opis', 'Ilość A', 'Ilość B', 'Ilość C', 'Oznaczenia B', 'Oznaczenia C',
           'Kwalifikacja']]
    for r in wiersze:
        if len({r[3], r[4], r[5]}) > 1 or r[12]['A'] != r[12]['B'] or r[12]['A'] != r[12]['C']:
            bc.append([len(bc), r[1], r[0], r[2], r[3], r[4], r[5], ', '.join(r[12]['B']), ', '.join(r[12]['C']), r[8]])
    n = [['Oznaczenie', 'Arkusz schematu', 'Wartość na schemacie', 'Numer producenta (gdyby obsadzić)']]
    n += [[ref, ark, wart, numer] for ref, ark, wart, numer in sorted(dnp, key=lambda d: klucz_sort(d[0]))]
    w = [['Grupa', 'Numer producenta', 'Producent', 'Opis', 'Ilość', 'Uwaga']] + [
        [g, num, prod, op, il, uw] for g, num, prod, op, il, uw in D.WIAZKA]
    info = [['Temat', 'Opis'],
            ['Zakres', 'ECU Dust ONE, wariant A (MVP-A, Beta 300 RR 2015). Lista generowana ze schematu (schemat/wynik/ECU-schemat.pdf) '
                       'skryptem scripts/bom.py — ilości na 1 ECU, bez zapasu.'],
            ['BOM ECU A', 'Wszystko, co lutuje się na płytkę wariantu A, oraz ogniwo CR2032 do gniazda.'],
            ['Różnice B i C', 'Pozycje, których ilość lub oznaczenia w wariantach B (TPI) i C (TBI) są inne niż w A. Do MVP-A niepotrzebne; '
                              'dostępności pozycji tylko dla B/C nie sprawdzano.'],
            ['Nieobsadzone', 'Pola rezerwowe na płytce — nie kupować.'],
            ['Wtyki i narzędzia', 'Części po stronie wiązki pasujące do złączy na płytce oraz zaciskarki.'],
            ['Kolor żółty', 'Pozycja o słabej dostępności — ma podany zamiennik.'],
            ['Zgodność 1:1', 'Ta sama obudowa i wyprowadzenia, parametry w granicach obliczeń — można kupić bez zmian w projekcie.'],
            ['Zgodność: z warunkiem', 'Pasuje na płytkę, ale ma gorszy parametr podany w uwadze — przed zakupem dać znać Claude.'],
            ['Dostępność', 'Mouser: eksport BOM z 22.12.2026. TME i LCSC: strony sklepów 23.12.2026. DigiKey, Farnell, Newark, Avnet: '
                           'z wyników wyszukiwania, data odczytu nieznana — sprawdzić przed zamówieniem.'],
            ['Poza listą', 'Płytka PCB, obudowa, płyta aluminiowa, podkładka termiczna, membrana odpowietrzająca, śruby i przewody — '
                           'dobierane w projekcie PCB i obudowy.']]
    if any(z[2] == 'inny footprint' for _, l in D.ZAMIENNIKI.values() for z in l):
        info.insert(-2, ['Zgodność: inny footprint', 'Wymaga innego pola na płytce — zdecydować przed rysowaniem PCB.'])
    return collections.OrderedDict([
        ('BOM ECU A', ([5, 34, 9, 27, 18, 40, 15, 38, 25, 16, 13, 46, 25, 16, 13, 46], a)),
        ('Różnice B i C', ([5, 27, 18, 40, 8, 8, 8, 40, 40, 15], bc)),
        ('Nieobsadzone', ([13, 16, 34, 36], n)),
        ('Wtyki i narzędzia', ([24, 20, 18, 46, 8, 58], w)),
        ('Informacje', ([26, 110], info))])


def zapisz_xlsx(tabele, sciezka):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    wb.remove(wb.active)
    linia = Side(style='thin', color='BFBFBF')
    wypeln = {k: PatternFill('solid', fgColor=v) for k, v in KOLORY.items()}
    for nazwa, (szer, wier) in tabele.items():
        ws = wb.create_sheet(nazwa)
        for i, w in enumerate(wier, 1):
            for k, v in enumerate(w, 1):
                c = ws.cell(i, k, v if v != '' else None)
                c.font = Font(name=CZCIONKA, size=9, bold=i == 1, color='FFFFFF' if i == 1 else '000000')
                c.alignment = Alignment(wrap_text=True, vertical='center' if i == 1 else 'top',
                                        horizontal='center' if i == 1 or isinstance(v, int) else 'left')
                c.border = Border(top=linia, bottom=linia, left=linia, right=linia)
                if i == 1:
                    c.fill = wypeln['naglowek']
            if nazwa == 'BOM ECU A' and i > 1:
                ws.cell(i, 4).font = Font(name=CZCIONKA, size=9, bold=True)
                if w[7]:
                    for k in (2, 3, 4, 5, 6, 7, 8):
                        ws.cell(i, k).fill = wypeln['slaba']
                    for k in (11, 15):
                        if w[k - 1]:
                            ws.cell(i, k).fill = wypeln[w[k - 1]]
                            ws.cell(i, k - 2).font = Font(name=CZCIONKA, size=9, bold=True)
            # wysokość wiersza: najdłuższa komórka po zawinięciu (LibreOffice i podgląd w telefonie nie liczą jej same)
            linii = max(-(-len(str(v)) // max(1, int(szer[k] * 1.15))) for k, v in enumerate(w)) if w else 1
            ws.row_dimensions[i].height = max(30 if i == 1 else 13, 12.5 * max(1, linii) + 2)
        for k, s_ in enumerate(szer, 1):
            ws.column_dimensions[get_column_letter(k)].width = s_
        ws.freeze_panes = 'E2' if nazwa == 'BOM ECU A' else 'A2'
        if nazwa != 'Informacje':
            ws.auto_filter.ref = f'A1:{get_column_letter(len(szer))}{len(wier)}'
        ws.page_setup.orientation, ws.page_setup.paperSize = 'landscape', 8 if nazwa == 'BOM ECU A' else 9
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = '1:1'
    wb.save(sciezka)


def czytaj_xlsx(sciezka):
    """Wartości komórek — do porównania z --sprawdz (plik XLSX ma datę zapisu, więc bajty się różnią)."""
    from openpyxl import load_workbook
    if not os.path.exists(sciezka):
        return None
    wb = load_workbook(sciezka)
    return {ws.title: [['' if v is None else v for v in w] for w in ws.iter_rows(values_only=True)] for ws in wb}


def klucz_sort(ref):
    lit = ''.join(c for c in ref if c.isalpha())
    num = ''.join(c for c in ref if c.isdigit())
    return (lit, int(num or 0))


def main():
    bledy = []
    el = elementy()
    refy = {e['ref'] for e in el}
    for zbior, nazwa in ((D.WG_OZNACZENIA, 'WG_OZNACZENIA'), (D.ELEMENT_WARIANTY, 'ELEMENT_WARIANTY'),
                         (D.WARTOSC_WARIANTU, 'WARTOSC_WARIANTU')):
        for r in zbior:
            if r not in refy:
                bledy.append(f'{nazwa}: {r} nie istnieje na arkuszach')
    uzyte_wartosci = set()
    pozycje = collections.OrderedDict()      # numer → dict
    dnp = []

    obudowa = {e['ref']: e['obudowa'] for e in el}

    def dodaj(numer, ref, ark, war, opis_ark):
        if numer not in D.CZESCI:
            bledy.append(f'{ref}: numer {numer} bez opisu w CZESCI')
            return
        p = pozycje.setdefault(numer, dict(refy=collections.defaultdict(set), ark=set(), opis_ark=opis_ark, obud=set()))
        for w in war:
            p['refy'][w].add(ref)
        p['ark'].add(ark)
        p['obud'].add(obudowa.get(ref, ''))

    for e in sorted(el, key=lambda e: klucz_sort(e['ref'])):
        ref = e['ref']
        if ref in D.BEZ_BOM:
            continue
        war = D.ELEMENT_WARIANTY.get(ref, D.ARKUSZ_WARIANTY.get(e['ark'], WARIANTY))
        if ref in D.WARTOSC_WARIANTU:
            for w, numer in D.WARTOSC_WARIANTU[ref].items():
                if w in war:
                    dodaj(numer, ref, e['ark'], w, e['wartosc'])
                if w == 'A' and not OGOLNE.search(e['numer']) and numer not in e['numer']:
                    bledy.append(f'{ref}: arkusz „{e["numer"][:60]}” nie zawiera numeru wariantu {w}: {numer}')
            continue
        if ref in D.WG_OZNACZENIA:
            numer = D.WG_OZNACZENIA[ref]
            wzor = D.NA_ARKUSZU.get(ref)
            if wzor and wzor not in e['numer'] + ' ' + e['wartosc']:
                bledy.append(f'{ref}: arkusz „{e["numer"][:60]}” nie zawiera „{wzor}” (BOM: {numer})')
            if not wzor and not OGOLNE.search(e['numer']) and numer.split(',')[0][:8] not in e['numer'].replace(' ', ''):
                bledy.append(f'{ref}: arkusz „{e["numer"][:60]}” — sprawdź zgodność z BOM {numer}')
        else:
            k = (e['wartosc'], e['obudowa'])
            numer = D.WG_WARTOSCI.get(k)
            uzyte_wartosci.add(k)
            if numer is None:
                if war:
                    bledy.append(f'{ref} ({e["ark"]}): brak numeru dla „{e["wartosc"]}”, {e["obudowa"]}')
                else:
                    dnp.append((ref, e['ark'], e['wartosc'], ''))
                continue
            if not OGOLNE.search(e['numer']):
                bledy.append(f'{ref}: numer na arkuszu „{e["numer"][:60]}” — dodaj do WG_OZNACZENIA')
        if not war:
            dnp.append((ref, e['ark'], e['wartosc'], numer))
            continue
        dodaj(numer, ref, e['ark'], war, e['wartosc'])

    for ref, numer, war, opis in D.DODATKOWE:
        dodaj(numer, ref, '—', war, opis)
    for k in D.WG_WARTOSCI:
        if k not in uzyte_wartosci:
            bledy.append(f'WG_WARTOSCI: {k} nieużywane — usuń')
    uzyte = set(pozycje) | {n for _, _, _, n in dnp if n}
    for n in D.CZESCI:
        if n not in uzyte:
            bledy.append(f'CZESCI: {n} nieużywany — usuń')

    out = os.path.join(S, 'wynik')
    wiersze = []
    for numer, p in pozycje.items():
        prod, opis, kwal = D.CZESCI[numer]
        wszystkie = sorted(set().union(*p['refy'].values()), key=klucz_sort)
        ilosci = [len(p['refy'].get(w, ())) for w in WARIANTY]
        st = D.STATUS.get(numer) or D.STATUS_ODCZYT.get(numer) or ('niesprawdzony', '', '')
        uw = '' if len(set(ilosci)) == 1 else 'wariantowe: ' + '; '.join(
            f'{w}: {",".join(sorted(p["refy"].get(w, ()), key=klucz_sort)) or "—"}' for w in WARIANTY
            if set(p['refy'].get(w, ())) != set(wszystkie))
        wiersze.append([prod, numer, opis, *ilosci, ' '.join(wszystkie), ', '.join(sorted(p['ark'])), kwal, st[0], st[1], uw,
                        {w: sorted(p['refy'].get(w, ()), key=klucz_sort) for w in WARIANTY}])
    wiersze.sort(key=lambda w: (klucz_sort(w[6].split()[0])[0], w[1]))
    pliki = {}
    with io.StringIO() as f:
        w = csv.writer(f, delimiter=';', lineterminator='\n')
        w.writerow(['Lp', 'Producent', 'Numer producenta', 'Opis', 'Ilość A', 'Ilość B', 'Ilość C', 'Oznaczenia',
                    'Arkusze', 'Kwalifikacja', 'Status', 'Źródło statusu', 'Uwagi', 'Zamienniki'])
        for i, r in enumerate(wiersze, 1):
            w.writerow([i] + r[:12] + [zamienniki_tekst(r[1])])
        w.writerow([])
        w.writerow(['', 'NIEOBSADZONE (DNP)', 'numer dla opcji', 'wartość', '', '', '', 'oznaczenie', 'arkusz'])
        for ref, ark, wart, numer in sorted(dnp, key=lambda d: klucz_sort(d[0])):
            w.writerow(['', '', numer, wart, 0, 0, 0, ref, ark])
        pliki['ECU-BOM.csv'] = f.getvalue()
    for n, (dost, lista) in D.ZAMIENNIKI.items():
        if not any(r[1] == n for r in wiersze):
            bledy.append(f'ZAMIENNIKI: {n} nie ma w BOM — usuń')
        if not dost or not 1 <= len(lista) <= 2:
            bledy.append(f'ZAMIENNIKI: {n} — brak opisu dostępności albo liczba zamienników inna niż 1–2')
        for z in lista:
            if z[2] not in ZGODNOSC or not z[3]:
                bledy.append(f'ZAMIENNIKI: {n} → {z[0]}: zgodność „{z[2]}” spoza {ZGODNOSC} albo brak uwagi')
            if z[0] == n:
                bledy.append(f'ZAMIENNIKI: {n} — zamiennik taki sam jak numer główny')
    tabele = tabele_xlsx(wiersze, dnp)
    sciezka = os.path.join(out, 'ECU-BOM.xlsx')
    if '--sprawdz' in sys.argv:
        if czytaj_xlsx(sciezka) != {k: v[1] for k, v in tabele.items()}:
            bledy.append('schemat/wynik/ECU-BOM.xlsx: nieaktualny (python3 scripts/bom.py)')
    else:
        zapisz_xlsx(tabele, sciezka)
    for nazwa, tresc in pliki.items():
        sciezka = os.path.join(out, nazwa)
        if '--sprawdz' in sys.argv:
            stara = open(sciezka, encoding='utf-8').read() if os.path.exists(sciezka) else ''
            if stara != tresc:
                bledy.append(f'schemat/wynik/{nazwa}: nieaktualny (python3 scripts/bom.py)')
        else:
            with open(sciezka, 'w', newline='', encoding='utf-8') as g:
                g.write(tresc)

    n_el = sum(1 for e in el if e['ref'] not in D.BEZ_BOM)
    szt = [sum(r[3 + i] for r in wiersze) for i in range(3)]
    print(f'Elementy arkuszy: {len(el)} (bez pozycji BOM: {len(D.BEZ_BOM)}), pozycje BOM: {len(wiersze)}, '
          f'nieobsadzone: {len(dnp)}')
    print('Sztuk na ECU: ' + ', '.join(f'{w} {s}' for w, s in zip(WARIANTY, szt)))
    niespr = [r for r in wiersze if r[9] == 'niesprawdzony']
    print(f'ECU A: {sum(1 for r in wiersze if r[3])} pozycji, z zamiennikiem {sum(1 for r in wiersze if r[3] and r[1] in D.ZAMIENNIKI)}; '
          f'status niesprawdzony: {len(niespr)} z {len(wiersze)} (w tym w A: {", ".join(r[1] for r in niespr if r[3]) or "brak"})')
    for b in bledy:
        print('  ✗ ' + b)
    print('BOM: OK' if not bledy else f'BOM: {len(bledy)} błędów')
    return 1 if bledy else 0


if __name__ == '__main__':
    sys.exit(main())
