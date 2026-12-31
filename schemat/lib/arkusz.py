"""Arkusz schematu A3: rysunek (schemdraw na matplotlib), tabliczka, tabela elementów, uwagi.

Zasada: RYSUNEK JEST ŹRÓDŁEM NETLISTY. Każdy element i każdy punkt połączenia
rejestruje nazwę sieci. Dwie różne sieci w jednym punkcie rysunku = błąd (zatrzymanie).
Netlista z rysunku trafia do kontroli (schemat/kontrola_schematu.py) i do CSV,
z którym Paweł porównuje swój schemat w Autodesk.
"""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import schemdraw
import schemdraw.elements as elm

MM = 1 / 25.4
A3 = (420 * MM, 297 * MM)
U = 5.0          # mm na jednostkę rysunku
PROJEKT = 'ECU „Dust ONE”'
# Dwa zestawy arkuszy: ECU (numery 1.1…9.1) i HMI (numery H1…H8, od 31.12.2026) — różnią się tylko napisami i plikami wyników.
ZESTAWY = {
    'ECU': dict(tytul=PROJEKT + ' — schemat ECU', kat='schemat/ecu', bom='schemat/dane/bom.py, ECU-BOM.csv', netlista='schemat/wynik/ECU-netlista.csv'),
    'HMI': dict(tytul='HMI „Dust ONE” — schemat HMI', kat='schemat/hmi', bom='schemat/dane/bom_hmi.py', netlista='schemat/wynik/HMI-netlista.csv'),
}



# Numer z listy materiałowej dla elementów bez numeru na arkuszu — ustawia generuj.py (schemat/dane/bom.py).
NUMER_BOM = None

class BladSieci(Exception):
    pass


class Arkusz:
    def __init__(self, nr, tytul, rewizja, data, status='PROJEKT — do przeglądu'):
        self.nr, self.tytul, self.rewizja, self.data, self.status = nr, tytul, rewizja, data, status
        self.zestaw = ZESTAWY['HMI' if nr.startswith('H') else 'ECU']
        self.elementy = {}       # ref -> dict
        self.ic_piny = {}        # ref -> zbiór numerów pinów układu
        self.ic_nazwy = {}       # ref -> {pin: nazwa}
        self.uzas_pin, self.uzas_siec = {}, {}
        self.szyny = set()
        self.piny = {}           # (ref, pin) -> sieć
        self.punkty = {}         # (x, y) zaokrąglone -> sieć
        self.uzycia = {}         # (x, y) -> liczba dołączeń (końce kresek, wyprowadzenia, etykiety, kropki)
        self.konce = set()       # końce kresek
        self.zewn = {}           # sieć -> lista arkuszy docelowych
        self.uwagi, self.decyzje = [], []
        self.fig = plt.figure(figsize=A3)
        # obszar rysunku: 10 mm marginesu, nad tabelą i tabliczką
        x0, y0, w, h = 10, 95, 400, 192
        self.ax = self.fig.add_axes([x0 / 420, y0 / 297, w / 420, h / 297])
        self.ax.set_xlim(0, w / U); self.ax.set_ylim(0, h / U)
        self.ax.set_aspect('equal'); self.ax.axis('off')
        self.d = schemdraw.Drawing(canvas=self.ax, show=False)
        self.d.config(fontsize=8, unit=2.5, lw=0.9)

    # --- rejestracja -------------------------------------------------------
    def element(self, ref, wartosc, numer, obudowa, zrodlo, status='✓'):
        if ref in self.elementy:
            raise BladSieci(f'{ref} zdefiniowany dwa razy')
        self.elementy[ref] = dict(wartosc=wartosc, numer=numer, obudowa=obudowa,
                                  zrodlo=zrodlo, status=status)

    def _punkt(self, xy, siec, uzycie=True):
        k = (round(xy[0], 2), round(xy[1], 2))
        if uzycie:
            self.uzycia[k] = self.uzycia.get(k, 0) + 1
        if k in self.punkty and self.punkty[k] != siec:
            raise BladSieci(f'{self.punkty[k]} i {siec} w jednym punkcie {k}')
        self.punkty[k] = siec

    def pin(self, ref, pin, siec, xy=None):
        if (ref, pin) in self.piny and self.piny[(ref, pin)] != siec:
            raise BladSieci(f'{ref}.{pin}: {self.piny[(ref, pin)]} i {siec}')
        self.piny[(ref, pin)] = siec
        if xy is not None:
            self._punkt(xy, siec)

    # --- rysowanie ---------------------------------------------------------
    def ic(self, ref, nazwa, xy, rozmiar, piny, odstep=None):
        """piny: lista (numer, nazwa, strona 'L'/'R'/'T'/'B') — na każdej stronie
        w kolejności od góry (L, R) albo od lewej (T, B). Zwraca słownik pin -> (x, y)."""
        odstep = odstep or {'L': 1.5, 'R': 1.5, 'T': 2.5, 'B': 2.5}
        po_stronach = {s: [q for q in piny if q[2] == s] for s in 'LRTB'}
        self.ic_piny[ref] = {q[0] for q in piny}
        self.ic_nazwy[ref] = {q[0]: q[1] for q in piny}
        kolejnosc = po_stronach['L'][::-1] + po_stronach['R'][::-1] + po_stronach['T'] + po_stronach['B']
        e = elm.Ic(size=rozmiar, pins=[elm.IcPin(name=n, pin=p, side=s, anchorname=f'p{p}') for p, n, s in kolejnosc])
        for s in 'LRTB':
            e.side(s, spacing=odstep[s], pad=1.0, leadlen=1.0, label_size=8, pinlabel_size=7)
        e = e.at(xy).theta(0).label(f'{ref}\n{nazwa}', loc='center', fontsize=9)   # kierunek niezależny od poprzednich elementów
        self.d.add(e)
        self.d.draw(show=False)
        numery = {q[0] for q in piny}
        return {k[1:]: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items()
                if k.startswith('p') and k[1:] in numery}

    def kreska(self, punkty, siec):
        for a, b in zip(punkty, punkty[1:]):
            self.d.add(elm.Line().endpoints(a, b))
        for i, p in enumerate(punkty):
            koniec = i in (0, len(punkty) - 1)
            self._punkt(p, siec, uzycie=koniec)
            if koniec:
                self.konce.add((round(p[0], 2), round(p[1], 2)))

    def wiszace(self):
        """Końce kresek, do których nic nie jest dołączone (kreska kończy się w powietrzu)."""
        return sorted(k for k in self.konce if self.uzycia.get(k, 0) < 2)

    def kropka(self, xy, siec):
        self.d.add(elm.Dot().at(xy))
        self._punkt(xy, siec)

    def dwojnik(self, rodzaj, ref, a, b, siec_a, siec_b, opis, strona='right', piny=('1', '2')):
        """Element dwukońcówkowy od a do b. 'Dsi' — dioda krzemowa (anoda w a), 'BAT' — ogniwo (+ w a).
        piny: nazwy wyprowadzeń w a i b (od arkusza 1.3: diody A/K, ogniwa +/−)."""
        e = {'R': elm.Resistor, 'C': elm.Capacitor, 'TVS': elm.DiodeTVS, 'D': elm.Schottky, 'Dsi': elm.Diode,
             'BAT': elm.BatteryCell, 'F': elm.Fuse, 'L': elm.Inductor2, 'Y': elm.Crystal, 'FB': elm.Inductor2}[rodzaj]()
        e = e.endpoints(a, b).label(f'{ref}\n{opis}', loc='top' if strona == 'right' else 'bottom', fontsize=7.5)
        self.d.add(e)
        if rodzaj == 'BAT':
            sx = 0.9 if strona == 'right' else -0.9
            self.ax.text(a[0] + (b[0] - a[0]) * 0.38 + sx * 0.6, a[1] + (b[1] - a[1]) * 0.38, '+', fontsize=9, ha='center', va='center')
        self.pin(ref, piny[0], siec_a, a); self.pin(ref, piny[1], siec_b, b)
        return e

    def bjt_npn(self, ref, baza, siec_b, siec_c, siec_e, opis):
        """Tranzystor NPN z bazą w punkcie `baza`; kolektor u góry, emiter na dole (od arkusza 4.1).
        Wyprowadzenia funkcyjne B, C, E (numery obudowy w tabeli elementów). Zwraca (xy_c, xy_e)."""
        e = elm.BjtNpn(circle=True).anchor('base').at(baza).right()
        self.d.add(e)
        self.d.draw(show=False)
        c = (round(e.absanchors['collector'].x, 3), round(e.absanchors['collector'].y, 3))
        em = (round(e.absanchors['emitter'].x, 3), round(e.absanchors['emitter'].y, 3))
        self.ax.text(c[0] + 0.6, (c[1] + em[1]) / 2, f'{ref}\n{opis}', va='center', fontsize=7.5)
        self.pin(ref, 'B', siec_b, baza); self.pin(ref, 'C', siec_c, c); self.pin(ref, 'E', siec_e, em)
        return c, em

    def bjt_pnp(self, ref, baza, siec_b, siec_c, siec_e, opis):
        """Tranzystor PNP z bazą w punkcie `baza`; emiter u góry, kolektor na dole (od arkusza 3.2). Zwraca (xy_e, xy_c)."""
        e = elm.BjtPnp(circle=True).anchor('base').at(baza).right()
        self.d.add(e)
        self.d.draw(show=False)
        c = (round(e.absanchors['collector'].x, 3), round(e.absanchors['collector'].y, 3))
        em = (round(e.absanchors['emitter'].x, 3), round(e.absanchors['emitter'].y, 3))
        self.ax.text(em[0] + 0.6, (c[1] + em[1]) / 2, f'{ref}\n{opis}', va='center', fontsize=7.5)
        self.pin(ref, 'B', siec_b, baza); self.pin(ref, 'C', siec_c, c); self.pin(ref, 'E', siec_e, em)
        return em, c

    def tvs_podwojny(self, ref, a1, b1, a2, b2, siec1, siec2, opis):
        """Dwukanałowy TVS: dwa symbole, piny funkcyjne L1, L2, GND (numery wg wybranej części)."""
        for a, b, s, p in ((a1, b1, siec1, 'L1'), (a2, b2, siec2, 'L2')):
            self.d.add(elm.DiodeTVS().endpoints(a, b))
            self.pin(ref, 'GND', 'GND', a); self._punkt(a, 'GND')
            self.pin(ref, p, s, b)
        self.ax.text(b1[0] + 0.7, (a1[1] + b1[1]) / 2, f'{ref}\n{opis}', va='center', fontsize=7.5)
        self.ax.text(b2[0] + 0.7, (a2[1] + b2[1]) / 2, f'{ref}', va='center', fontsize=7.5)

    def masa(self, xy, gora=False):
        self.d.add(elm.Ground().at(xy).theta(180 if gora else 0))
        self._punkt(xy, 'GND')

    def zasilanie(self, xy, siec):
        self.d.add(elm.Vdd().at(xy).label(siec, fontsize=8))
        self._punkt(xy, siec)
        self.szyny.add(siec)

    def zewnetrzna(self, xy, siec, cel, kierunek='left'):
        """Etykieta sieci wychodzącej z arkusza: nazwa + arkusze docelowe."""
        self.d.add(elm.Tag().at(xy).left() if kierunek == 'left' else elm.Tag().at(xy).right())
        tx = -0.3 if kierunek == 'left' else 0.3
        ha = 'right' if kierunek == 'left' else 'left'
        x = xy[0] + (-2.2 if kierunek == 'left' else 2.2)
        self.ax.text(x + tx, xy[1], f'{siec}  → {cel}', ha=ha, va='center', fontsize=7.5)
        self.etykiety = getattr(self, 'etykiety', []) + [(siec, cel)]
        self._punkt(xy, siec)
        self.zewn.setdefault(siec, set()).add(cel)

    def nc(self, ref, pin, xy, opis, strona='right'):
        self.ax.plot([xy[0] - .25, xy[0] + .25], [xy[1] - .25, xy[1] + .25], 'k', lw=0.9)
        self.ax.plot([xy[0] - .25, xy[0] + .25], [xy[1] + .25, xy[1] - .25], 'k', lw=0.9)
        dx, ha = (0.5, 'left') if strona == 'right' else (-0.5, 'right')
        self.ax.text(xy[0] + dx, xy[1], opis, va='center', ha=ha, fontsize=7, color='#b45309')
        self.pin(ref, pin, 'NC')

    def uzasadnij(self, ref, pin, tekst):
        self.uzas_pin[(ref, pin)] = tekst

    def uzasadnij_siec(self, siec, tekst):
        self.uzas_siec[siec] = tekst

    def tekst(self, xy, s, **kw):
        self.ax.text(xy[0], xy[1], s, **{'fontsize': 7.5, **kw})

    # --- strona ------------------------------------------------------------
    def _ramka_i_tabliczka(self):
        f = self.fig
        f.add_artist(plt.Rectangle((5 / 420, 5 / 297), 410 / 420, 287 / 297, fill=False, lw=1.2, transform=f.transFigure))
        x0, y0, w, h = 240, 5, 175, 40
        ax = f.add_axes([x0 / 420, y0 / 297, w / 420, h / 297]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis('off')
        ax.add_patch(plt.Rectangle((0, 0), w, h, fill=False, lw=1.2))
        for y in (10, 20, 30):
            ax.plot([0, w], [y, y], 'k', lw=0.6)
        ax.plot([120, 120], [0, 30], 'k', lw=0.6)
        ax.text(3, 35, self.zestaw['tytul'], fontsize=11, va='center', weight='bold')
        t_tytul, t_status = f'Arkusz {self.nr}: {self.tytul}', f'Status: {self.status}'
        # pole ma 117 mm — przy długim tekście mniejsza czcionka, żeby nie wchodził na rewizję i datę
        ax.text(3, 25, t_tytul, fontsize=min(10, 10 * 58 / len(t_tytul)), va='center')
        ax.text(3, 15, t_status, fontsize=min(8, 8 * 66 / len(t_status)), va='center',
                color='#15803d' if self.status.startswith('SPRAWDZONY') else '#b45309')
        ax.text(3, 5, f'Źródło: {self.zestaw["kat"]} (rysunek = netlista), kontrola: schemat/kontrola_schematu.py', fontsize=6.5, va='center')
        ax.text(123, 25, f'Rewizja: {self.rewizja}', fontsize=8, va='center')
        ax.text(123, 15, f'Data: {self.data}', fontsize=8, va='center')
        ax.text(123, 5, 'DustWorx', fontsize=8, va='center')

    # --- tabele na osobnych stronach, z podziałem na strony -------------------------------
    LINIA_MM, ZAPAS_MM, WYS_MM = 3.3, 1.6, 250.0

    def _podziel(self, cell):
        strony, biez, wys = [], [], 0.0
        for w in cell:
            h = max(str(c).count('\n') + 1 for c in w) * self.LINIA_MM + self.ZAPAS_MM
            if biez and wys + h > self.WYS_MM:
                strony.append(biez); biez, wys = [], 0.0
            biez.append(w); wys += h
        if biez:
            strony.append(biez)
        return strony

    def _strony_tabeli(self, pdf, tytul, opis, naglowek, cell, szer, kolor=None):
        strony = self._podziel(cell)
        for i, czesc in enumerate(strony, 1):
            fig = plt.figure(figsize=A3)
            fig.add_artist(plt.Rectangle((5 / 420, 5 / 297), 410 / 420, 287 / 297, fill=False, lw=1.2, transform=fig.transFigure))
            ciag = f' ({i}/{len(strony)})' if len(strony) > 1 else ''
            fig.text(10 / 420, 286 / 297, f'Arkusz {self.nr}: {self.tytul} — {tytul}{ciag}', fontsize=12, weight='bold', va='top')
            if opis:
                fig.text(10 / 420, 279.5 / 297, opis, fontsize=7.5, va='top')
            ax = fig.add_axes([10 / 420, 8 / 297, 394 / 420, 266 / 297]); ax.axis('off')
            ax.set_xlim(0, 1); ax.set_ylim(0, 266)
            t = ax.table(cellText=czesc, colLabels=naglowek, colWidths=szer, loc='upper left', cellLoc='left')
            t.auto_set_font_size(False); t.set_fontsize(7)
            for (r, c), ce in t.get_celld().items():
                ce.set_linewidth(0.4)
                n = max(str(x).count('\n') for x in czesc[r - 1]) + 1 if r else 1
                ce.set_height((n * self.LINIA_MM + self.ZAPAS_MM) / 266)
                if r == 0:
                    ce.set_text_props(weight='bold')
                elif kolor and kolor(czesc[r - 1], c):
                    ce.set_text_props(color='#b45309', weight='bold')
            pdf.savefig(fig); plt.close(fig)
        return len(strony)

    def _komorki_elementow(self):
        import textwrap
        znaki = [8, 24, 34, 11, 150, 3]
        klucz = lambda kv: (kv[0][0], int(''.join(c for c in kv[0] if c.isdigit()) or 0))
        nb = lambda r, e: (NUMER_BOM(r, e) if NUMER_BOM else None) or e['numer']
        wiersze = [[r, e['wartosc'], nb(r, e), e['obudowa'], e['zrodlo'], e['status']]
                   for r, e in sorted(self.elementy.items(), key=klucz)]
        return [['\n'.join(textwrap.wrap(str(v), n)) or str(v) for v, n in zip(w, znaki)] for w in wiersze]

    def _strona_elementow(self, pdf):
        return self._strony_tabeli(pdf, 'elementy i źródła wartości',
                                   f'Wartości potwierdzone z kartami producentów (Claude); „(BOM)” = numer z listy materiałowej ({self.zestaw["bom"]}). ⚠ = niepotwierdzone, arkusz nie idzie do przeglądu.',
                                   ['Ozn.', 'Wartość', 'Numer katalogowy', 'Obud.', 'Źródło wartości', 'St.'],
                                   self._komorki_elementow(), [0.05, 0.12, 0.17, 0.06, 0.57, 0.03],
                                   kolor=lambda w, c: c == 5 and w[5] == '⚠')

    def _uwagi(self):
        f = self.fig
        ax = f.add_axes([10 / 420, 8 / 297, 225 / 420, 84 / 297]); ax.axis('off')
        import textwrap
        z = lambda t, w: '\n   '.join(textwrap.wrap(t, w))
        s = 'UWAGI\n' + '\n'.join(f'{i}. ' + z(u, 150) for i, u in enumerate(self.uwagi, 1))
        if self.decyzje:
            s += '\n\n⚠ DO DECYZJI / POTWIERDZENIA\n' + '\n'.join('• ' + z(u, 150) for u in self.decyzje)
        s += '\n\nElementy i źródła wartości — następna strona; lista połączeń pin po pinie — po niej.'
        ax.text(0, 1, s, va='top', fontsize=6.8, linespacing=1.2)

    def zapisz(self, pdf):
        self.d.draw(show=False)
        self.ax.set_xlim(0, 400 / U); self.ax.set_ylim(0, 192 / U)
        self._ramka_i_tabliczka(); self._uwagi()
        pdf.savefig(self.fig); plt.close(self.fig)
        return 1 + self._strona_elementow(pdf) + self._strona_listy(pdf)

    def liczba_stron(self):
        return 1 + len(self._podziel(self._komorki_elementow())) + len(self._podziel(self._komorki_listy()))

    # --- lista połączeń pin po pinie ----------------------------------------
    def _czlonkowie(self, siec):
        return sorted((r, p) for (r, p), s in self.piny.items() if s == siec)

    def _druga_strona(self, ref, pin):
        inne = [(p, s) for (r, p), s in self.piny.items() if r == ref and p != pin]
        if ref in self.ic_piny or not inne:
            return None
        if len(inne) == 1:
            return inne[0][1]
        gnd = [s for p, s in inne if s == 'GND']
        return 'GND' if gnd else None

    def polaczenia(self, siec, pomin):
        if siec in ('GND', 'GND_USB'):
            opis = 'masa' if siec == 'GND' else 'masa strony laptopa GND_USB'
            dalej = f'; → arkusz ' + '; '.join(sorted(self.zewn[siec])) if siec in self.zewn else ''
            return f'{opis} ({len(self._czlonkowie(siec))} połączeń na arkuszu){dalej}'
        out = []
        for r, p in self._czlonkowie(siec):
            if (r, p) == pomin:
                continue
            if r in self.ic_piny:
                out.append(f'{r}.{p} {self.ic_nazwy[r][p]}')
            else:
                dalej = self._druga_strona(r, p)
                nazwa = f'{r}.{p}' if p in ('A', 'K', '+', '−') else r   # biegunowe: pokaż wyprowadzenie
                out.append(f'{nazwa} ({self.elementy[r]["wartosc"]})' + (f' → {dalej}' if dalej else ''))
        if siec in self.zewn:
            out.append('→ arkusz ' + '; '.join(sorted(self.zewn[siec])))
        if siec in self.szyny:
            out.append(f'szyna {siec}')
        return '; '.join(out) if out else '—'

    def _komorki_listy(self):
        import textwrap
        wiersze = []
        for ref in sorted(self.ic_piny):
            for pin in sorted(self.ic_piny[ref], key=lambda x: int(x) if x.isdigit() else 999):
                s = self.piny.get((ref, pin), '—')
                wiersze.append([f'{ref}.{pin}', self.ic_nazwy[ref][pin], s,
                                self.polaczenia(s, (ref, pin)) if s != 'NC' else 'niepodłączony',
                                self.uzas_pin.get((ref, pin), '⚠ brak uzasadnienia'), ''])
        bez_ic = sorted({s for (r, p), s in self.piny.items()} -
                        {s for (r, p), s in self.piny.items() if r in self.ic_piny} - {'NC'})
        for s in bez_ic:
            wiersze.append(['sieć', '', s, self.polaczenia(s, None), self.uzas_siec.get(s, '⚠ brak uzasadnienia'), ''])
        zaw = lambda t, n: '\n'.join(textwrap.wrap(t, n)) or t
        return [[w[0], w[1], w[2], zaw(w[3], 75), zaw(w[4], 110), w[5]] for w in wiersze]

    def _strona_listy(self, pdf):
        return self._strony_tabeli(pdf, 'lista połączeń pin po pinie',
                                   'Kolumna „Połączony z”: element (wartość) → sieć po jego drugiej stronie. '
                                   'Kolumnę „✓” wypełnia sprawdzający: poprawność względem karty i wymagań, a przy przerysowaniu — zgodność rysunku.',
                                   ['Pin', 'Nazwa', 'Sieć', 'Połączony z', 'Dlaczego (źródło)', '✓'],
                                   self._komorki_listy(), [0.06, 0.07, 0.09, 0.30, 0.45, 0.03],
                                   kolor=lambda w, c: '⚠' in str(w[c]))

    def netlista(self):
        """Wiersze (sieć, element, pin) posortowane."""
        return sorted((s, r, p) for (r, p), s in self.piny.items())

    def zapisz_csv(self, sciezka):
        with open(sciezka, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter=';')
            w.writerow(['arkusz', 'siec', 'element', 'pin'])
            for s, r, p in self.netlista():
                w.writerow([self.nr, s, r, p])


def strona_spisu(pdf, arkusze, data):
    """Pierwsza strona: spis arkuszy z rewizją, statusem i numerami stron."""
    fig = plt.figure(figsize=A3)
    fig.add_artist(plt.Rectangle((5 / 420, 5 / 297), 410 / 420, 287 / 297, fill=False, lw=1.2, transform=fig.transFigure))
    fig.text(12 / 420, 280 / 297, arkusze[0].zestaw['tytul'], fontsize=18, weight='bold', va='top')
    fig.text(12 / 420, 268 / 297, f'Spis arkuszy · wydanie {data} · arkusz = strona schematu + elementy i źródła wartości + lista połączeń pin po pinie', fontsize=10, va='top')
    wiersze, strona = [], 2
    for a in arkusze:
        n = a.liczba_stron()
        wiersze.append([a.nr, a.tytul, a.rewizja, a.data, a.status, f'{strona}–{strona + n - 1}'])
        strona += n
    ax = fig.add_axes([12 / 420, 40 / 297, 386 / 420, 220 / 297]); ax.axis('off')
    t = ax.table(cellText=wiersze, colLabels=['Arkusz', 'Tytuł', 'Rew.', 'Data', 'Status', 'Strony'],
                 colWidths=[0.05, 0.36, 0.04, 0.07, 0.42, 0.06], loc='upper left', cellLoc='left')
    t.auto_set_font_size(False); t.set_fontsize(9); t.scale(1, 1.6)
    for (r, c), ce in t.get_celld().items():
        ce.set_linewidth(0.5); ce.PAD = 0.02
        if r == 0:
            ce.set_text_props(weight='bold')
        elif c == 4:
            ce.set_text_props(color='#15803d' if wiersze[r - 1][4].startswith('SPRAWDZONY') else '#b45309', weight='bold')
    fig.text(12 / 420, 30 / 297, 'Status „do przeglądu” — arkusz nowy albo zmieniony od ostatniego sprawdzenia. '
             'Obowiązuje tylko najnowszy plik; poprzednie wydania są nieaktualne.', fontsize=9)
    fig.text(12 / 420, 22 / 297, 'Źródło: repozytorium DustONE-project-docs, schemat/ (rysunek = netlista), '
             f'kontrola: schemat/kontrola_schematu.py, netlista: {arkusze[0].zestaw["netlista"]}', fontsize=8)
    pdf.savefig(fig); plt.close(fig)
