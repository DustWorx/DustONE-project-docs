#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kontrola spójności dokumentacji ECU "Dust ONE".

Uruchomienie z katalogu głównego repozytorium:
    python3 scripts/kontrola.py

Sprawdza:
  1. Pokrycie wymagań — każde wymaganie ma wiersz w tabeli traceability i odwrotnie
  2. Liczniki — wartości do wstawiania do dokumentów, zamiast zliczania ręcznego
  3. Odwołania do pozycji otwartych — każde O-nnn użyte w dokumentach istnieje w otwarte.md
  4. Osierocone odwołania do identyfikatorów wycofanych

Kod wyjścia: 0 = spójne, 1 = znalezione rozbieżności.

Powód istnienia: liczniki wpisywane ręcznie rozjechały się z rejestrami
(dokumenty podawały 51 kodów usterek i 107 testów przy rzeczywistych 49 i 99).
"""

import io
import os
import re
import sys

WYMAGANIA = 'wymagania.md'
FIRMWARE = 'firmware.md'
OTWARTE = 'otwarte.md'
PRODUKT = 'produkt.md'
PROCES = 'proces.md'

KATALOGI = ('.', 'diagrams', 'measurements')
ROZSZERZENIA = ('.md', '.mermaid')

# Identyfikator wymagania na początku wiersza tabeli, z opcjonalnym pogrubieniem
RE_WYMAGANIE = r'^\|\s*\*{0,2}((?:ECU|HMI|APP|SYS)-[A-Z]{2,3}-\d{3}[a-z]?)\*{0,2}'

# Pozycja otwarta w wierszu rejestru. Rejestr ma 8 kolumn, więc wymagamy
# co najmniej 5 kresek — inaczej wpis z dwukolumnowego indeksu "Co blokuje
# bramkę G0" na początku pliku zostałby policzony jako druga definicja.
RE_POZYCJA = r'^\|\s*\*{0,2}(O-\d{3})\*{0,2}\s*\|(?:[^|\n]*\|){5,}'

# Identyfikatory wycofane — nie mogą występować poza zapisem o ich usunięciu.
# DTC-SEN-04 NIE jest wycofany: został przeniesiony do wariantów B/C, bo
# czujnik przepustnicy w nich istnieje. Nie wpisywać go tutaj.
WYCOFANE = ['ECU-IGN-008', 'ECU-IGN-003', 'ECU-IGN-004',
            # 25.10.2026: kody zapłonu indukcyjnego i przegrzania zastąpione (AC-CDI, ECU-SAF-020)
            'DTC-IGN-04', 'DTC-IGN-05', 'DTC-SYS-01']
KONTEKST_USUNIECIA = ('usunięt', 'Usunięt', 'wycofan', 'Wycofan', 'OBALONE', 'nieaktualn')

bledy = []


def czytaj(sciezka):
    if not os.path.exists(sciezka):
        bledy.append('BRAK PLIKU: %s' % sciezka)
        return ''
    return io.open(sciezka, encoding='utf-8').read()


def pliki_tekstowe():
    for katalog in KATALOGI:
        if not os.path.isdir(katalog):
            continue
        for nazwa in sorted(os.listdir(katalog)):
            if nazwa.endswith(ROZSZERZENIA):
                yield os.path.join(katalog, nazwa) if katalog != '.' else nazwa


def unikalne(wzorzec, tekst, flagi=re.M):
    return set(re.findall(wzorzec, tekst, flagi))


# --------------------------------------------------------------- 1. pokrycie
def pokrycie(wymagania):
    if '## 20.' not in wymagania:
        bledy.append('Nie znaleziono rozdziału 20 (tabela pokrycia) w %s' % WYMAGANIA)
        return set(), set()

    i = wymagania.index('## 20.')
    zdefiniowane = unikalne(RE_WYMAGANIE, wymagania[:i])
    pokryte = unikalne(RE_WYMAGANIE, wymagania[i:])

    bez_pokrycia = sorted(zdefiniowane - pokryte)
    nadmiarowe = sorted(pokryte - zdefiniowane)

    if bez_pokrycia:
        bledy.append('Wymagania bez wiersza pokrycia: %s' % ', '.join(bez_pokrycia))
    if nadmiarowe:
        bledy.append('Wiersze pokrycia bez wymagania: %s' % ', '.join(nadmiarowe))

    return zdefiniowane, pokryte


# --------------------------------------------------------------- 2. liczniki
def liczniki(wymagania, firmware, otwarte):
    i = wymagania.index('## 20.') if '## 20.' in wymagania else len(wymagania)
    czesc_wymagan = wymagania[:i]

    # Wymagania [B/C] z DO USTALENIA nie blokują G0 MVP-A — blokują bramkę
    # wariantu B/C, realizowanego jako osobna wariacja po MVP-A.
    # Wymagania oznaczone [poza G0] — decyzja Pawła, że wartość ustala się
    # później (np. przed testem prototypu); liczone osobno, nie blokują G0.
    otwarte_wymagania, otwarte_bc, otwarte_pozniej = set(), set(), set()
    for linia in czesc_wymagan.split('\n'):
        if 'DO USTALENIA' in linia:
            m = re.match(RE_WYMAGANIE, linia)
            if m:
                komorka = linia.split('|')[1]
                if '[B/C]' in komorka:
                    cel = otwarte_bc
                elif '[poza G0]' in komorka:
                    cel = otwarte_pozniej
                else:
                    cel = otwarte_wymagania
                cel.add(m.group(1))

    pozycje = unikalne(RE_POZYCJA, otwarte)
    zalozenia = unikalne(r'\|\s*\*{0,2}(Z\d{1,3})\*{0,2}\s*\|', otwarte)

    return {
        'wymagania': len(unikalne(RE_WYMAGANIE, czesc_wymagan)),
        'wymagania otwarte MVP-A (blokują G0)': len(otwarte_wymagania),
        'wymagania otwarte B/C (poza G0)': len(otwarte_bc),
        'wymagania otwarte MVP-A poza G0': len(otwarte_pozniej),
        'kody usterek DTC': len(set(re.findall(r'^\|\s*\*{0,2}(DTC-[A-Z]{3}-\d{2}[a-z]?)\*{0,2}[^|]*\|', firmware, re.M)) - set(WYCOFANE)),  # wiersze macierzy
        'identyfikatory testów': len(unikalne(r'\bT-[A-Z]{2,4}-\d{3}[a-z]?\b', wymagania, 0)),
        'pozycje otwarte': len(pozycje),
        'założenia': len(zalozenia),
    }, sorted(otwarte_wymagania), pozycje, sorted(otwarte_bc), sorted(otwarte_pozniej)


# ------------------------------------------- 3. odwołania do pozycji otwartych
def odwolania(pozycje):
    uzyte = set()
    for sciezka in pliki_tekstowe():
        if os.path.basename(sciezka) == OTWARTE:
            continue
        tekst = io.open(sciezka, encoding='utf-8').read()
        for ident in re.findall(r'\bO-\d{3}\b', tekst):
            uzyte.add(ident)

    wiszace = sorted(uzyte - pozycje)
    if wiszace:
        bledy.append('Odwołania do pozycji, których nie ma w %s: %s'
                     % (OTWARTE, ', '.join(wiszace)))

    tekst_otwarte = io.open(OTWARTE, encoding='utf-8').read()
    duplikaty = [p for p in sorted(pozycje)
                 if len(re.findall(RE_POZYCJA.replace('(O-\\d{3})', p),
                                   tekst_otwarte, re.M)) > 1]
    if duplikaty:
        bledy.append('Identyfikatory użyte więcej niż raz: %s' % ', '.join(duplikaty))

    return uzyte


# ------------------------------------------ 5. kody usterek użyte dwukrotnie
# Wiersz macierzy kodów ma co najmniej 6 kolumn (kod, nazwa, wykrycie, czas,
# klasa, reakcja); krótsze tabele (np. C.1.7) tylko przywołują kody.
RE_WIERSZ_DTC = r'^\|\s*\*{0,2}(DTC-[A-Z]{3}-\d{2}[a-z]?)\*{0,2}\s*\|(?:[^|\n]*\|){5,}'


def kody_dwukrotnie(firmware):
    kody = re.findall(RE_WIERSZ_DTC, firmware, re.M)
    podwojne = sorted({k for k in kody if kody.count(k) > 1})
    if podwojne:
        bledy.append('Kod usterki zdefiniowany w macierzy więcej niż raz: %s' % ', '.join(podwojne))


# ------------------------------------------ 5a. kody UDS (firmware.md E.3)
def kody_uds(firmware):
    """Każdy kod macierzy ma kod UDS i opis; numery z normy i producenta w swoich zakresach; bez powtórzeń."""
    typy = dict(re.findall(r'^\| \*\*([0-9A-F]{2})\*\* \| [^|]+ \| ([^|]+?) \|$', firmware, re.M))
    wiersze = re.findall(r'^\| (DTC-[A-Z]{3}-\d{2}[a-z]?)(?: \[B/C\])? \| \*\*([PCBU])([0-3])([0-9A-F]{3})-([0-9A-F]{2})\*\* \| ([^|]+?) \| ([^|]+?) \|$', firmware, re.M)
    macierz = set(re.findall(r'^\|\s*\*{0,2}(DTC-[A-Z]{3}-\d{2}[a-z]?)\*{0,2}[^|]*\|(?:[^|\n]*\|){5,}', firmware, re.M))
    for kod in sorted(macierz - {w[0] for w in wiersze}):
        bledy.append('firmware.md E.3.3: %s nie ma kodu UDS' % kod)
    for kod in sorted({w[0] for w in wiersze} - macierz):
        bledy.append('firmware.md E.3.3: %s nie występuje w macierzy B.2' % kod)
    widziane, opisy = {}, {}
    for dtc, litera, cyfra, reszta, typ, opis, norma in wiersze:
        uds = '%s%s%s-%s' % (litera, cyfra, reszta, typ)
        if uds in widziane:
            bledy.append('firmware.md E.3.3: kod %s użyty dwa razy (%s, %s)' % (uds, widziane[uds], dtc))
        widziane[uds] = dtc
        if opis in opisy:
            bledy.append('firmware.md E.3.3: ten sam opis „%s” przy %s i %s' % (opis, opisy[opis], uds))
        opisy[opis] = uds
        if (cyfra == '1') != (norma == 'numer producenta'):
            bledy.append('firmware.md E.3.3: %s — zakres numeru nie zgadza się z kolumną normy' % uds)
        if typ not in typy:
            bledy.append('firmware.md E.3.3: %s — typu %s nie ma w E.3.2' % (uds, typ))
        elif typ != '68' and not opis.endswith(typy[typ]):
            bledy.append('firmware.md E.3.3: %s — opis „%s” nie kończy się na „%s”' % (uds, opis, typy[typ]))
        if len(opis) > 64:
            bledy.append('firmware.md E.3.3: %s — opis dłuższy niż 64 znaki' % uds)
    for typ in sorted(set(typy) - {w[4] for w in wiersze}):
        bledy.append('firmware.md E.3.2: typ %s nieużywany' % typ)
    m = re.search(r'(\d+) kodów, miejsce na (\d+)', firmware)
    if not m or int(m[1]) != len(wiersze) or len(wiersze) > int(m[2]):
        bledy.append('firmware.md E.2.6: liczba kodów UDS inna niż w tabeli E.3.3 (%d)' % len(wiersze))
    return len(wiersze)


# ------------------------------------------------- 6. liczniki w README
def readme(licz, pokryte, zdefiniowane):
    if not os.path.exists('README.md'):
        return
    tekst = io.open('README.md', encoding='utf-8').read()
    oczekiwane = {
        'Wymagania z identyfikatorem': str(licz['wymagania']),
        'Pokrycie w tabeli traceability': '%d / %d' % (len(pokryte), len(zdefiniowane)),
        'Kody usterek w macierzy': str(licz['kody usterek DTC']),
        'Kody UDS pokazywane użytkownikowi': str(licz['kody UDS (E.3.3)']),
        'Identyfikatory testów': str(licz['identyfikatory testów']),
        'Pozycje otwarte': str(licz['pozycje otwarte']),
        'Wymagania bez ustalonej wartości — **blokują G0**': str(licz['wymagania otwarte MVP-A (blokują G0)']),
        'Wymagania bez ustalonej wartości — wariant B/C, poza G0': str(licz['wymagania otwarte B/C (poza G0)']),
        'Wymagania bez ustalonej wartości — MVP-A, poza G0 (decyzja)': str(licz['wymagania otwarte MVP-A poza G0']),
    }
    for etykieta, wartosc in oczekiwane.items():
        m = re.search(r'^\|\s*%s\s*\|\s*([^|]+?)\s*\|' % re.escape(etykieta), tekst, re.M)
        if m and m.group(1).strip('* ') != wartosc:
            bledy.append('README: „%s” = %s, wyliczone %s' % (etykieta, m.group(1).strip(), wartosc))
    m = re.search(r'^\|\s*Założenia \([^)]*\)\s*\|\s*(\d+)\s*\|', tekst, re.M)
    if m and int(m.group(1)) != licz['założenia']:
        bledy.append('README: założenia = %s, wyliczone %d' % (m.group(1), licz['założenia']))


# ------------------------------------------------- 4. osierocone odwołania
def osierocone():
    for sciezka in pliki_tekstowe():
        for nr, linia in enumerate(io.open(sciezka, encoding='utf-8'), 1):
            for ident in WYCOFANE:
                if ident in linia and not any(k in linia for k in KONTEKST_USUNIECIA):
                    bledy.append('%s:%d — odwołanie do wycofanego %s' % (sciezka, nr, ident))


# ---- Wycofane części i sieci (20.12.2026) — poza zapisem o zmianie nie mogą występować w dokumentach, diagramach i arkuszach ----
WYCOFANE_CZESCI = ['R76PN34705050J', 'W25Q64', 'W25Q128', 'STM32G0B1', 'TPS3430', 'TPS7B8133', 'BMI088', 'BMI090', 'BMP390', 'L9960', 'TLE8104',
                   'TLE4276', 'VBG08H', '34830-', 'J8102', 'HALL_IN', 'GND_HMI', 'C4110', 'superkondensator',
                   'Molex CMC', 'GND_ZAP', 'EXC_LAD_EN', 'BKP_OGN', 'LED_STAN', 'LED_BLAD', 'LED_ZAP', 'LED_WN', 'ZGASZONA ≠',
                   'STM32G483',   # procesor ECU A i HMI tylko 31.12.2026, wrócił STM32G474VET3 (1.01.2027)
                   'RVT35HHB',   # gotowy moduł HMI, zastąpiony własną płytką 31.12.2026
                   'BUK6M61',    # Q5401, zastąpiony SQS415ENW 31.12.2026
                   'ESD2CAN24', 'GCM1885C1H680', 'GCM1885C1H8R2',   # D6101 (stan 0) i MLCC 68 i 8,2 pF (NRND), zastąpione 1.01.2027
                   'DTM04-4P',   # złącze główne HMI, zastąpione M12 31.12.2026
                   '1,5 kV AC',   # wymóg złącza WN z 18.12.2026, zastąpiony 19.12.2026
                   'projektowe 900 V', 'projektowym 900 V', 'projektowego 900 V', '≥ 4,5 mm', '2,8 kV']   # ECU-IGN-027 sprzed 21.12.2026
KONTEKST_ZMIANY = re.compile(r'zamiast|odrzuc|Odrzuc|zastąp|zastap|wcześniej|wczesniej|dawniej|było|bylo|wycof|Wycof|usunię|Usunię|usuni|'
                             r'unieważ|historia|Historia|~~|poprzedn|odpad|wypadł|NRND|błąd|EOL|ODRZUCONY|nie W25|bez zmian względem|'
                             r'do \d{1,2}\.\d{1,2}\.\d{4}|→|zamian|nie jest|zastępuje|z pominięciem|zmienia|dawn|alternatyw|\bbez\b|\bnie\b',
                             re.IGNORECASE)
# Rozdział, którego nagłówek mówi o odrzuceniu albo historii, jest zapisem decyzji — nazwy wycofanych części dozwolone.
NAGLOWEK_ZAPISU = re.compile(r'odrzuc|zastąpion|histori|kandydat|wycofan', re.IGNORECASE)
# Zapisy wykonanych kroków pomiarowych — dokumenty zamknięte, nie aktualizowane.
ARCHIWALNE = (os.path.join('measurements', 'triaz-zaplonu.md'), os.path.join('measurements', 'wynik-triazu-zaplonu.md'))
PLIKI_CZESCI = ('.', 'diagrams', 'measurements', 'schemat', os.path.join('schemat', 'ecu'), os.path.join('schemat', 'hmi'))


def wycofane_czesci():
    for katalog in PLIKI_CZESCI:
        if not os.path.isdir(katalog):
            continue
        for nazwa in sorted(os.listdir(katalog)):
            if nazwa == 'HISTORIA.md' or not nazwa.endswith(('.md', '.mermaid', '.py')):
                continue
            sciezka = os.path.join(katalog, nazwa) if katalog != '.' else nazwa
            if sciezka.endswith('kontrola.py') or sciezka in ARCHIWALNE:
                continue
            zapis = False
            for nr, linia in enumerate(io.open(sciezka, encoding='utf-8'), 1):
                if linia.startswith('#') and sciezka.endswith('.md'):
                    zapis = bool(NAGLOWEK_ZAPISU.search(linia))
                if zapis:
                    continue
                for czesc in WYCOFANE_CZESCI:
                    if czesc in linia and not KONTEKST_ZMIANY.search(linia):
                        bledy.append('%s:%d — wycofane „%s” bez zapisu o zmianie' % (sciezka, nr, czesc))


# ---- Arkusze schematu: rewizja i status w schemat/README.md, licznik postępu w proces.md i README.md (20.12.2026) ----
RE_POSTEP = re.compile(r'arkusze narysowane: (\d+) \(sprawdzone przez Pawła: (\d+), do przeglądu: (\d+)\); do narysowania: ([0-9., ]+|brak)')
RE_POSTEP_HMI = re.compile(r'arkusze HMI narysowane: (\d+) \(sprawdzone przez Pawła: (\d+), do przeglądu: (\d+)\); do narysowania: ([H0-9, ]+|brak)')


def arkusze_schematu(zestaw='ecu', wzor_wiersza=r'^\|[^|]*\|\s*(\d\.\d)\s*\|', wzor_postepu=RE_POSTEP):
    katalog = os.path.join('schemat', zestaw)
    if not os.path.isdir(katalog):
        return
    ark, t_ark = {}, {}
    for nazwa in sorted(os.listdir(katalog)):
        if not (nazwa.startswith('arkusz_') and nazwa.endswith('.py')):
            continue
        t = czytaj(os.path.join(katalog, nazwa))
        nr = re.search(r"^NR, TYTUL = '(H?[\d.]+)'", t, re.M)
        rew = re.search(r"^REW, DATA = '([A-Z]+)'", t, re.M)
        st = re.search(r"^STATUS = '(.*)'$", t, re.M)
        if not (nr and rew and st):
            bledy.append('%s: brak NR / REW / STATUS w nagłówku' % nazwa)
            continue
        ark[nr.group(1)] = (rew.group(1), st.group(1))
        t_ark[nr.group(1)] = t
    readme_s = czytaj(os.path.join('schemat', 'README.md'))
    wiersze = {}
    for linia in readme_s.splitlines():
        m = re.match(wzor_wiersza, linia)
        if m:
            wiersze[m.group(1)] = linia
    for nr, (rew, st) in sorted(ark.items()):
        w = wiersze.get(nr)
        if w is None:
            bledy.append('schemat/README.md: brak wiersza arkusza %s' % nr)
            continue
        if not re.search(r'rew\. %s\b' % rew, w):
            bledy.append('schemat/README.md: arkusz %s — brak bieżącej rewizji %s' % (nr, rew))
        if st.startswith('DO PRZEGLĄDU') and not re.search(r'rew\. %s\b[^;]*?do przeglądu' % rew, w):
            bledy.append('schemat/README.md: arkusz %s rew. %s ma status „do przeglądu”, wiersz tego nie mówi' % (nr, rew))
        if st.startswith('SPRAWDZONY') and re.search(r'do zatwierdzenia|DO ZATWIERDZENIA', t_ark[nr]):
            bledy.append('arkusz %s: status SPRAWDZONY, a w treści zostało „do zatwierdzenia” — decyzja zapadła, opis nieaktualny' % nr)
        if not st.startswith(('DO PRZEGLĄDU', 'SPRAWDZONY')):
            bledy.append('arkusz %s: STATUS musi zaczynać się od „DO PRZEGLĄDU” albo „SPRAWDZONY”' % nr)
    planowane = sorted(nr for nr, w in wiersze.items() if nr not in ark)
    for nr in planowane:
        if not re.search(r'\|\s*—\s*\|\s*$', wiersze[nr]):
            bledy.append('schemat/README.md: arkusz %s bez pliku, a status nie jest „—”' % nr)
    narys = len(ark)
    spr = sum(1 for _, st in ark.values() if st.startswith('SPRAWDZONY'))
    oczek = (narys, spr, narys - spr, ', '.join(planowane) if planowane else 'brak')
    for plik in (PROCES, 'README.md'):
        m = wzor_postepu.search(czytaj(plik))
        if not m:
            bledy.append('%s: brak licznika „arkusze%s narysowane: … do narysowania: …”' % (plik, ' HMI' if zestaw == 'hmi' else ''))
            continue
        jest = (int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4).strip())
        if jest != oczek:
            bledy.append('%s: postęp schematu %s %s, wyliczone %s' % (plik, zestaw.upper(), jest, oczek))
    arkusze_schematu.wynik = oczek


# ---- Pliki generowane: PDF i netlista po zmianie arkuszy, PNG po zmianie diagramu (20.12.2026) ----
def _git(*arg):
    import subprocess
    try:
        r = subprocess.run(['git'] + list(arg), capture_output=True, text=True, timeout=30)
    except Exception:
        return None
    return r.stdout if r.returncode == 0 else None


def generowane():
    if _git('rev-parse', '--is-inside-work-tree') is None:
        return
    zmienione = set((_git('status', '--porcelain') or '').replace('\r', '').split('\n'))
    zmienione = {os.path.normpath(l[3:].strip()) for l in zmienione if len(l) > 3}   # git podaje „/”, Windows „\\”

    def czas(p):
        t = _git('log', '-1', '--format=%ct', '--', p)
        return int(t) if t and t.strip() else 0

    wspolne = [os.path.join('schemat', 'lib', 'arkusz.py'), os.path.join('schemat', 'generuj.py'), os.path.join('schemat', 'kontrola_schematu.py'),
               os.path.join('schemat', 'dane', 'bom.py')]   # numery „(BOM)” w tabelach elementów
    # Tylko PDF: zawiera datę utworzenia, więc zmienia się przy każdym uruchomieniu generuj.py. Netlista powstaje w tym samym
    # uruchomieniu, ale jest deterministyczna — przy zmianie samych opisów nie zmienia treści i git nie widzi jej jako zmienionej.
    for zestaw, dodatkowe in (('ecu', []), ('hmi', [os.path.join('schemat', 'dane', 'bom_hmi.py')])):
        w = os.path.join('schemat', 'wynik', zestaw.upper() + '-schemat.pdf')
        kat = os.path.join('schemat', zestaw)
        zrodla = [os.path.join(kat, n) for n in os.listdir(kat) if n.endswith('.py')] + wspolne + dodatkowe
        if w in zmienione:
            continue   # wygenerowany ponownie, jeszcze nie zapisany w repozytorium
        if any(z in zmienione for z in zrodla):
            bledy.append('%s: arkusze zmienione, plik nie wygenerowany ponownie (python3 schemat/generuj.py)' % w)
        elif max(czas(z) for z in zrodla) > czas(w):
            bledy.append('%s: w repozytorium starszy niż ostatnia zmiana arkuszy' % w)
    # Pliki produkcyjne płytek (ECU 27.12.2026, HMI 2.01.2027): zrodlo.txt niesie skrót pliku .kicad_pcb, z którego powstały.
    for plyta, katalog in (('ECU', os.path.join('pcb', 'produkcja')), ('HMI', os.path.join('pcb', 'produkcja', 'HMI'))):
        plytka, zrodlo = os.path.join('pcb', 'DustONE-' + plyta, 'DustONE-%s.kicad_pcb' % plyta), os.path.join(katalog, 'zrodlo.txt')
        if not os.path.exists(zrodlo):
            bledy.append('%s: brak plików produkcyjnych płytki %s' % (katalog, plyta))
            continue
        import hashlib
        skrot = hashlib.sha256(open(plytka, 'rb').read().replace(b'\r\n', b'\n')).hexdigest()
        if skrot not in open(zrodlo, encoding='utf-8').read():
            bledy.append('%s: pliki produkcyjne z innej wersji płytki %s (pcb/narzedzia/produkcja.py, potem gerber_spr.py)' % (katalog, plyta))
    for nazwa in sorted(os.listdir('diagrams')):
        if not nazwa.endswith('.mermaid'):
            continue
        zr = os.path.join('diagrams', nazwa)
        png = zr[:-len('.mermaid')] + '.png'
        if not os.path.exists(png):
            bledy.append('%s: brak renderu PNG' % zr)
        elif (zr in zmienione and png not in zmienione) or czas(zr) > czas(png):
            bledy.append('%s: diagram zmieniony, PNG nieodświeżony (mmdc)' % png)


# ---- Nazwy sieci po angielsku (decyzja Pawła 21.12.2026) — słowa polskie jako człon nazwy sieci w netliście ----
POLSKIE_CZLONY = {'ZAP', 'ZAPLON', 'LAD', 'LADOW', 'OGN', 'OGNIWO', 'BLAD', 'STAN', 'WN', 'MASA', 'ZAS', 'ZASIL', 'ROZR', 'KLUCZ',
                  'PRZYC', 'NAP', 'NAPIECIE', 'POMPA', 'WENT', 'SWIATLA', 'BIEG', 'KOLO', 'WALEK', 'WAL', 'CZUJ', 'WYJ', 'WEJ', 'DIODA'}


def sieci_netlisty(zestaw):
    sciezka = os.path.join('schemat', 'wynik', zestaw + '-netlista.csv')
    if not os.path.exists(sciezka):
        return set()
    return {l.split(';')[1] for l in io.open(sciezka, encoding='utf-8').read().splitlines()[1:] if l.count(';') >= 3}


def nazwy_sieci():
    sieci = sieci_netlisty('ECU') | sieci_netlisty('HMI')
    for s in sorted(sieci):
        if not re.fullmatch(r'[A-Z0-9_]+', s):
            bledy.append('netlista: sieć %s — dozwolone tylko A–Z, 0–9, _' % s)
        elif set(s.split('_')) & POLSKIE_CZLONY:
            bledy.append('netlista: sieć %s — człon po polsku (%s); nazwy sieci po angielsku' % (s, ', '.join(sorted(set(s.split('_')) & POLSKIE_CZLONY))))


# ---- Słownik sieci schemat/SKROTY.md (21.12.2026) — każda sieć z netlisty ma wiersz, bez wierszy nieistniejących sieci ----
def skroty():
    sl = czytaj(os.path.join('schemat', 'SKROTY.md'))
    if not sl:
        bledy.append('schemat/SKROTY.md: brak pliku — python3 scripts/skroty.py')
        return
    for zestaw, znacznik in (('ECU', 'SIECI'), ('HMI', 'SIECI-HMI')):
        sieci = sieci_netlisty(zestaw)
        i, j = sl.find('<!-- %s-START -->' % znacznik), sl.find('<!-- %s-KONIEC -->' % znacznik)
        wpisy = set(re.findall(r'^\| `([A-Z0-9_]+)` \|', sl[i:j], re.M)) if 0 <= i < j else set()
        for s in sorted(sieci - wpisy):
            bledy.append('schemat/SKROTY.md: brak sieci %s (%s) — python3 scripts/skroty.py' % (s, zestaw))
        for s in sorted(wpisy - sieci):
            bledy.append('schemat/SKROTY.md: sieć %s nie istnieje w netliście %s — python3 scripts/skroty.py' % (s, zestaw))


def claude_md():
    """Każdy skrypt w scripts/ i schemat/generuj.py ma wiersz w tabeli narzędzi CLAUDE.md (20.12.2026 — plik nie może się rozjeżdżać)."""
    tekst = czytaj('CLAUDE.md')
    if not tekst:
        return
    for nazwa in sorted(os.listdir('scripts')):
        if nazwa.endswith('.py') and ('`%s`' % nazwa) not in tekst:
            bledy.append('CLAUDE.md: brak skryptu `%s` w tabeli narzędzi' % nazwa)


def lista_materialowa():
    """BOM (21.12.2026): każdy element arkusza ma numer producenta, arkusz zgodny z BOM, pliki w wynik/ aktualne."""
    import subprocess
    if not os.path.exists(os.path.join('scripts', 'bom.py')):
        return
    r = subprocess.run([sys.executable, os.path.join('scripts', 'bom.py'), '--sprawdz'], capture_output=True, text=True)
    if r.returncode != 0:
        for l in r.stdout.splitlines():
            if l.strip().startswith('✗'):
                bledy.append('scripts/bom.py: ' + l.strip()[2:])
        if not any(l.strip().startswith('✗') for l in r.stdout.splitlines()):
            bledy.append('scripts/bom.py --sprawdz: kod %d — %s' % (r.returncode, (r.stderr or r.stdout)[-300:]))


def wytyczne_pcb():
    """schemat/PCB.md: sekcja ze wskazówkami arkuszy aktualna (21.12.2026)."""
    import subprocess
    if not os.path.exists(os.path.join('scripts', 'wytyczne_pcb.py')):
        return
    r = subprocess.run([sys.executable, os.path.join('scripts', 'wytyczne_pcb.py'), '--sprawdz'], capture_output=True, text=True)
    if r.returncode != 0:
        bledy.append((r.stdout.strip().replace('✗ ', '') or r.stderr[-300:]))


def main():
    if not os.path.exists(WYMAGANIA):
        print('Uruchom z katalogu głównego repozytorium (nie znaleziono %s).' % WYMAGANIA)
        return 1

    wymagania = czytaj(WYMAGANIA)
    firmware = czytaj(FIRMWARE)
    otwarte = czytaj(OTWARTE)

    zdefiniowane, pokryte = pokrycie(wymagania)
    licz, otwarte_wym, pozycje, otwarte_bc, otwarte_pozniej = liczniki(wymagania, firmware, otwarte)
    uzyte = odwolania(pozycje)
    osierocone()
    kody_dwukrotnie(firmware)
    licz['kody UDS (E.3.3)'] = kody_uds(firmware)
    readme(licz, pokryte, zdefiniowane)
    claude_md()
    skroty()
    nazwy_sieci()
    wycofane_czesci()
    arkusze_schematu()
    arkusze_schematu('hmi', r'^\|\s*(H\d)\s*\|', RE_POSTEP_HMI)
    generowane()
    lista_materialowa()
    wytyczne_pcb()

    print('LICZNIKI — wartości do wstawienia do dokumentów')
    for k, v in licz.items():
        print('  %-36s %d' % (k, v))
    print('  %-36s %d / %d' % ('pokrycie traceability', len(pokryte), len(zdefiniowane)))
    print('  %-36s %d' % ('pozycje otwarte przywołane w tekście', len(uzyte)))

    print('\nWYMAGANIA OTWARTE (blokują bramkę G0)')
    print('  ' + (', '.join(otwarte_wym) if otwarte_wym else 'brak'))
    print('\nWYMAGANIA OTWARTE B/C (blokują bramkę wariantu B/C, nie G0)')
    print('  ' + (', '.join(otwarte_bc) if otwarte_bc else 'brak'))
    print('\nWYMAGANIA OTWARTE MVP-A POZA G0 (decyzja — wartość ustalana później)')
    print('  ' + (', '.join(otwarte_pozniej) if otwarte_pozniej else 'brak'))

    if bledy:
        print('\nROZBIEŻNOŚCI — %d' % len(bledy))
        for b in bledy:
            print('  ✗ %s' % b)
        return 1

    print('\nSpójność potwierdzona — brak rozbieżności.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
