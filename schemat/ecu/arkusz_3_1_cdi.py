"""Arkusz 3.1 — Blok AC-CDI: uzwojenie wzbudzające, ładowanie, kondensator, tyrystor TN3050H, ogranicznik, klucz kill.

Decyzje Pawła 3.12.2026 (O-072): dwa osobne klucze na uzwojeniu wzbudzającym — tyrystor ogranicznika (TN3050H wyzwalany
łańcuchem TVS z kondensatora, bez firmware i bez zasilania ECU) i MOSFET ścieżki 1 kill (bramka z VBAT tylko przy włączonym
PMIC; procesor może tylko dodatkowo zwierać); kondensator 1 µF + miejsce na drugi; dioda na ujemny półokres i osobna masa
cewki — dodatki przyjęte. Rew. E 8.12.2026 (decyzje Pawła, uniwersalność — tylko opisy): obwiednia zamiast Bety — prąd uzwojenia
≤ 3,5 A (ECU mierzy i ostrzega, ECU-IGN-042), cewka WN ≥ 3 µH (Z55), C3102 = opcja 2 µF (od rew. K: C3101 ‖ C3102 = 0,94 µF; opcja C3104 + C3105 usunięta w rew. R); obudowa z tworzywa + płyta Al (Z54).
Rew. F/G 18–19.12.2026: tylko opis J3101 — ECU-IGN-027 zmienione decyzją Pawła (od 19.12: znamionowe ≥ 500 V, probiercze ≥ 1 kV AC).
Rew. H 20.12.2026: tylko opis J3101 — wtyk i styki na przewód 18–22 AWG (decyzja Pawła 20.12.2026), status gniazda, narzędzia.
Rew. K 21.12.2026 (decyzja Pawła, krok BOM): kondensator 2 × 0,47 µF R76 raster 22,5 mm (AEC-Q200) zamiast 1 × 1 µF 27,5 mm
(bez AEC-Q200) — C3101 + C3102 = 0,94 µF; opcja 1,88 µF usunięta (rew. R, decyzja Pawła 23.12.2026: mniejsza płytka).
Ładowanie półokresem jak fabrycznie: czarno-czerwony do masy zapłonu, jedna dioda WN (decyzja 2.12.2026).
Rew. S 30.12.2026 (zgoda Pawła): tylko opisy po pomiarze uzwojenia i decyzji o ładowaniu przez ECU — połączenia i wartości bez zmian.
Rew. T 31.12.2026 (decyzje Pawła 30.12.2026, O-081): D3102 w szereg z uzwojeniem (szybka HS3MH) — prąd uzwojenia płynie tylko w jedną stronę,
więc 250 V jest w całym zakresie obrotów, nie tylko do ok. 4500; tłumik R3122 + R3123 + C3111 na przewodzie uzwojenia (nowa sieć EXC_IN);
D3107 przy wyjściu cewki — prąd powrotny cewki omija D3101; kondensator 2 × 1,2 µF (energia jak w fabrycznym CDI); R3104–R3106 330 kΩ;
granica prądu uzwojenia 2,2 A i płyta ≤ 6 K/W zamiast 3,5 A i 7 K/W.
Obliczenia: scripts/blok_cdi.py, scripts/zaplon.py, scripts/drgania_uzwojenia.py. Źródła w tabeli elementów.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz
import schemdraw.elements as elm

NR, TYTUL = '3.1', 'Blok AC-CDI: ładowanie, kondensator, tyrystor, ogranicznik, klucz kill'
REW, DATA = 'T', '2026-12-31'
STATUS = 'DO PRZEGLĄDU — dioda w szeregu, tłumik, 2 × 1,2 µF'
BC = 'scripts/blok_cdi.py'
DU = 'scripts/drgania_uzwojenia.py'
TN = 'ST TN3050H Rev 3 (produkt.md 3.2)'
NX = 'Nexperia BC847B-Q / Diodes BC807-40Q-7-F (AEC-Q101)'


def masa_zap(a, xy):
    """Masa zapłonu (wyspa WN) — osobna sieć GND_IGN, łączona z GND jednym punktem (NT3101)."""
    a.d.add(elm.Ground().at(xy))
    a.ax.text(xy[0] + 0.5, xy[1] - 0.5, 'GND_IGN', fontsize=6, color='#b45309')
    a._punkt(xy, 'GND_IGN')


def masa_plytki(a, xy):
    """Masa płytki (GND) — na tym arkuszu podpisana, żeby odróżnić ją od GND_IGN."""
    a.masa(xy)
    a.ax.text(xy[0] + 0.5, xy[1] - 0.5, 'GND', fontsize=6)


def tyrystor(a, ref, anoda, siec_a, siec_k, siec_g, opis, brama_w_prawo=True, opis_xy=None):
    e = elm.SCR().down().scale(1.5).at(anoda)
    e = e.flip() if brama_w_prawo else e
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('start', 'end', 'gate')}
    ox, oy = opis_xy if opis_xy else (-0.7, -1.4)
    a.ax.text(anoda[0] + ox, anoda[1] + oy, f'{ref}\n{opis}', fontsize=7.5, ha='right' if ox < 0 else 'left', va='center')
    a.pin(ref, 'A', siec_a, A['start']); a.pin(ref, 'K', siec_k, A['end']); a.pin(ref, 'G', siec_g, A['gate'])
    return A['start'], A['end'], A['gate']


def mosfet(a, ref, dren, siec_d, siec_s, siec_g, opis):
    """N-MOSFET pionowo: dren u góry, źródło na dole, bramka z lewej (D²PAK-7: 1 G, 2 źródło sterujące, 3–7 źródło, tab D)."""
    e = elm.NFet(bulk=True).scale(1.8).anchor('drain').at(dren).theta(0).reverse()
    a.d.add(e); a.d.draw(show=False)
    A = {k: (round(v.x, 3), round(v.y, 3)) for k, v in e.absanchors.items() if k in ('drain', 'source', 'gate')}
    for lit, (px, py), dx, dy in (('D', A['drain'], 0.2, -0.35), ('S', A['source'], 0.2, 0.05), ('G', A['gate'], 0.1, 0.25)):
        a.ax.text(px + dx, py + dy, lit, fontsize=7, color='#1d4ed8', fontweight='bold', ha='left', va='bottom')
    a.ax.text(A['drain'][0] + 0.9, (A['drain'][1] + A['source'][1]) / 2, f'{ref}\n{opis}', fontsize=7.5, va='center')
    a.pin(ref, 'D', siec_d, A['drain']); a.pin(ref, 'S', siec_s, A['source']); a.pin(ref, 'KS', siec_s)
    a.pin(ref, 'G', siec_g, A['gate'])
    return A['drain'], A['source'], A['gate']


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    E = a.element
    # ---------------- tabela elementów ----------------
    E('J3101', 'złącze zapłonu, 4 styki', 'Molex 19427-0032 (MX150L 2 × 2, cyna) — zatwierdzony przez Pawła 19.12.2026', 'THT, kątowe, raster 5,84 mm',
      'Osobne złącze zapłonu (3.11.2026; wariant A 19.12.2026). Molex MX150L: 600 V, próba izolacji 2200 V AC, 18 A, IP67, −40…+125 °C — spełnia ECU-IGN-027 '
      '(znamionowe ≥ 500 V, probiercze ≥ 1 kV AC). Molex: złącze przemysłowe, bez prób USCAR-2 — próba wibracyjna na prototypie. '
      'Wtyk 19418-0005 (z CPA, uszczelka czerwona, 18–22 AWG — decyzja Pawła 20.12.2026; było 19418-0004 na 14–16 AWG), styki 19420-0010 luzem / 19420-0002 taśma '
      '(cyna, 18–22 AWG); przewód 0,35–0,8 mm² o średnicy izolacji 2,36–2,74 mm (np. przewód 600 V) — cienkościenny samochodowy jest za cienki dla uszczelki. '
      'Zaciskarka 63811-4400, wyjmak 63813-1500. Status gniazda 19427-0032: Molex nie publikuje (część poza katalogiem online), Mouser bez oznaczenia wycofania, '
      '960 szt. zamówionych (20.12.2026) — potwierdzić u Molex w kroku BOM. '
      'Piny WN (1, 3) po przekątnej obudowy 2 × 2 — numerację sprawdzić z rysunkiem Molex przy footprincie, w razie potrzeby zamiana 3↔4. '
      '1 — uzwojenie wzbudzające, czerwono-biały; 2 — czarno-czerwony, do masy zapłonu (decyzja 2.12.2026); 3 — cewka; '
      '4 — masa zapłonu przy punkcie mocowania cewki, para skręcona z 3 (produkt.md 4.4.1)')
    E('D3101', 'BYG23MHM3_A/H', 'Vishay BYG23M (AEC-Q101) — dostępność O-063', 'SMA',
      'Dioda ładująca: 1000 V ≥ napięcie projektowe 600 V (ECU-IGN-027); 1,5 A średnio, IFSM 30 A wobec ≤ 2,2 A szczytu i ≤ 0,12 A średnio (ECU-IGN-042); trr 75 ns — '
      'przy zwarciu uzwojenia kluczem blokuje szybko, bez rozładowania kondensatora; strata ≤ 0,18 W. Prądu powrotnego cewki już nie niesie — od rew. T robi to D3107 (' + BC + ')')
    E('D3102', 'HS3MH', 'Taiwan Semiconductor HS3MH (karta A2102, AEC-Q101) — decyzja Pawła 30.12.2026', 'SMC',
      'Dioda w szeregu z uzwojeniem (od rew. T; dotąd S3M równolegle do niego): ujemny półokres nie zostawia w uzwojeniu prądu, który trzeba najpierw wygasić — bez niej 250 V było tylko do ok. 4500 obr/min. '
      '1000 V, 3 A, IFSM 150 A, trr ≤ 75 ns (karta s. 1–2): zwykła S3M (2,5 µs) dawałaby przy zaniku prądu większy skok napięcia. VF ≤ 1,7 V przy 3 A; strata 1,22 W (Beta, 1,7 A szczytu), '
      '1,64 W przy granicy 2,2 A → złącze ≤ 137 °C (granica 140 °C, karta 150 °C); pad na płytę Al (Z54) (' + BC + ', ' + DU + ')')
    for r in ('R3122', 'R3123'):
        E(r, '7,5 kΩ 1 % 0,66 W', 'Panasonic ERJ-P08F7501V (przeciwudarowy, AEC-Q200)', '1206',
          'Tłumik drgań uzwojenia: 2 × 7,5 kΩ w szeregu z C3111. Gdy prąd w D3102 zanika, przewód uzwojenia skacze do ujemnego napięcia uzwojenia z przerzutem: '
          'z tłumikiem do −517 V, bez niego −593 V przy granicy 600 V (10 000 obr/min, najgorszy przypadek). Dwa w szeregu — ≤ 300 V na rezystor; razem ok. 0,13 W (' + DU + ')')
    E('C3111', '1 nF 1 kV C0G', 'KEMET C1206X102JDGACAUTO (AEC-Q200, miękkie wyprowadzenia)', '1206',
      'Tłumik drgań uzwojenia — z R3122 i R3123; 1 kV ≥ napięcie projektowe 600 V; C0G — bez spadku pojemności z napięciem')
    E('D3107', 'S3MHE3_A/I', 'Vishay S3M (AEC-Q101) — dostępność O-063', 'SMC',
      'Prąd powrotny cewki (decyzja Pawła 30.12.2026): gdy kondensator się rozładuje, prąd cewki krąży przez nią, a nie przez Q3101 i D3101 — dłuższa iskra, kondensator nie ładuje się na minus. '
      '1000 V, 3 A, IFSM 100 A wobec 44–51 A (Beta, cewka 61 µH) i 96 A (najmniejsza dopuszczalna cewka 30 µH przy progu ogranicznika 355 V); prąd narasta wolno, więc nie musi być szybka. '
      'Strata 0,47 W, najgorzej 1,69 W; pad na płytę Al (Z54) (' + BC + ')')
    F862 = 'KEMET F862DU125K310ZLH0J (F862, AEC-Q200, raster 22,5 mm) — decyzja Pawła 30.12.2026'
    E('C3101', '1,2 µF 630 V PP', F862, 'THT',
      'Kondensator zapłonowy = C3101 ‖ C3102, 2,4 µF ±10 % (decyzja Pawła 30.12.2026: energia jak w fabrycznym CDI, ok. 2,5 µF). Energia iskry 75 mJ przy 250 V, 62–90 mJ w skrajnościach (ECU-IGN-025); fabryczne ok. 78 mJ. '
      'Karta KEMET F3092 (F862 X2, 310 V AC / 630 V DC): polipropylen, −40…+110 °C, dU/dt ≤ 200 V/µs, tan δ ≤ 0,2 % przy 1 kHz, 26 × 13 × 22 mm — te same otwory co dotychczasowy R76. '
      '630 V > 442 V (szczyt przy zapasie firmware); narastanie przy rozładowaniu ≤ 44 V/µs nawet z cewką 30 µH przy 355 V; prąd 1,0 A skutecznie i 19 mW na sztukę przy 10 000 obr/min; stojąco, klejony (drgania) (' + BC + ')')
    E('C3102', '1,2 µF 630 V PP', F862, 'THT', 'Druga połowa kondensatora zapłonowego (C3101 ‖ C3102 = 2,4 µF) — jak C3101')
    for r in ('R3104', 'R3105', 'R3106'):
        E(r, '330 kΩ 1 % 0,33 W, 800 V', 'KOA HV73V2BTTD3303F (HV73V2B, AEC-Q200, 800 V) — dostępność O-063', '1206',
          'Łańcuch rozładowujący równolegle do kondensatora (ECU-IGN-026): 355 V → 60 V w ≤ 4,7 s przy 2,4 µF + 10 % (wymagane ≤ 5 s; z 390 kΩ byłoby za długo); 118 V i 42 mW na rezystor; '
          'rozładowuje kondensator także przy rozpiętym złączu cewki (' + BC + ')')
    E('Q3101', 'TN3050H-12GY-TR', TN, 'D²PAK',
      'Tyrystor zapłonowy: VDRM 1200 V, odporność 1000 V/µs, 200 A/µs; impuls bramki z arkusza 3.2 (IGN_GATE)')
    E('R3102', '150 Ω 1 % 0,25 W', 'do doboru (O-063)', '1206',
      'R_GK przy tyrystorze (ECU-IGN-035; produkt.md 3.2: 100–220 Ω): zakłócenie musi wymusić ≥ 1,3 mA, żeby przekroczyć VGD 0,2 V; '
      'prąd przy VGT w budżecie impulsu (scripts/bramka_tyrystora.py)')
    E('R3103', '47 Ω 0,5 W, impulsowy', 'do doboru (O-063)', '2010',
      'Obwód RC na tyrystorze (ECU-IGN-035): ogranicza narastanie zakłóceń z przewodu cewki; strata ≈ 0,1 W przy 10 000 obr/min')
    E('C3103', '4,7 nF 1 kV C0G', 'TDK CGA6M1C0G3A472J200AE — decyzja Pawła 23.12.2026', '1210',
      'Obwód RC na tyrystorze (ECU-IGN-035); 1 kV ≥ napięcie projektowe 600 V; C0G (±30 ppm/K) — bez spadku pojemności z napięciem; miękkie wyprowadzenia, AEC-Q200 (TDK). '
      'Przerwa między polami 2,4 mm (karta TDK: 2,0–2,4 mm) ≥ 1,8 mm wg IPC-2221B A6 dla 600 V')
    E('Q3102', 'TN3050H-12GY-TR', TN, 'D²PAK',
      'Klucz ogranicznika ładowania (decyzja Pawła 3.12.2026 — osobny od kill, O-072): zwiera uzwojenie do końca półokresu, gdy kondensator '
      'przekroczy próg; zasilanie bramki z kondensatora — bez firmware i bez zasilania ECU (ECU-IGN-034). 1000 V/µs ≥ 2 × 230 V/µs zmierzonych '
      'na uzwojeniu; strata ≤ 0,60 W przy 2,2 A (gdy działa w każdym obrocie — tylko przy usterce); pad na płytę Al (Z54); ta sama część co Q3101')
    for r in ('D3103', 'D3104'):
        E(r, 'SMBJ130A-Q', 'Bourns SMBJ130A-Q (AEC-Q101) — zamiast Littelfuse TPSMB130A-VR (tylko szpule), decyzja Pawła 22.12.2026', 'SMB',
          'Próg ogranicznika (ECU-IGN-034): 2 × VBR 144–159 V przy 1 mA, VC 209 V przy 2,9 A (Bourns SMBJ-Q, jak TPSMB130A-VR); αT przyjęte 0,108 %/K (Bourns podaje typowo 0,1 %/K — Z63) → próg 289–323 V w 25 °C, '
          '270–355 V w −40…+125 °C (' + BC + '; okno przyjęte przez Pawła 3.12.2026)')
    E('R3107', '22 Ω 1 % 0,25 W', 'do doboru (O-063)', '1206',
      'Ogranicza szczyt prądu bramki z łańcucha TVS; I × R ≤ 3 V wliczone w próg (' + BC + ')')
    E('R3108', '150 Ω 1 % 0,25 W', 'do doboru (O-063)', '1206',
      'R_GK tyrystora ogranicznika: odporność na zakłócenia; prąd VGT / R_GK (4–11 mA) wliczony w próg')
    E('D3105', 'BAS16-Q', 'Nexperia BAS16-Q (AEC-Q101)', 'SOT23',
      'Ogranicza ujemne napięcie bramki Q3102 (VRGM 5 V) przy szybkim spadku napięcia kondensatora (iskra) przez pojemność TVS')
    E('Q3103', 'IPBE65R145CFD7A', 'Infineon CoolMOS CFD7A Rev 2.1 (AEC-Q101) — dostępność O-063', 'D²PAK-7',
      'Klucz ścieżki 1 kill (decyzja Pawła 3.12.2026, O-072), a w pracy ładowanie kondensatora do 250 V (decyzja Pawła 30.12.2026): 650 V > 380 V (zapas firmware) i > 355 V (ogranicznik); RDS(on) ≤ 145 mΩ przy VGS 10 V; '
      'VGS(th) 3,5–4,5 V; dv/dt 120 V/ns; IDSS ≤ 30 µA przy 650 V. Od rew. T prąd płynie przez niego tylko od drenu do źródła (D3102 w szeregu). Strata w STOP 0,62 W przy 2,2 A, w pracy ≤ 0,99 W razem z przełączaniem; pad na płytę Al (Z54). '
      'VGS przy VBAT 7 V = 6,9 V — przewodzenie 2,2 A do potwierdzenia z wykresów 7 i 9 karty (O-063)')
    E('R3111', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'Bramka–źródło: MOSFET wyłączony bez sterowania (uśpienie, brak VDD5)')
    E('C3110', '4,7 nF 25 V X7R', 'do doboru (O-063)', '0603',
      'Bramka–źródło: ładunek Millera ~12 nC przy zboczu uzwojenia (230 V/µs) podnosi bramkę o ≤ 1,9 V < VGS(th) min. 3,5 V niezależnie od tranzystora; '
      'rew. C: 4,7 nF zamiast 10 nF — szybsze załączenie dla zapasu firmware ECU-IGN-041 (' + BC + ')')
    E('D3106', 'SZBZX84C15L', 'onsemi SZBZX84C15LT1G (AEC-Q101) — zamiennik Nexperii 22.12.2026', 'SOT23',
      'Ograniczenie VGS do 15,6 V (VZ 13,8–15,6 V przy 5 mA; VGS maks. 20 V) przy VBAT do 35 V; ≤ 5,8 mA i ≤ 91 mW przez R3112')
    E('R3112', '3,3 kΩ 1 % 0,25 W', 'do doboru (O-063)', '0603',
      'Podciągnięcie bramki do VG_KILL (rew. C: 3,3 kΩ zamiast 10 kΩ): VGS 5 V po 15 µs przy VBAT 12 V — szczyt napięcia kondensatora w trybie zapasu firmware ≤ 422 V (442 V przy VBAT 7 V) '
      '(ECU-IGN-041); w RUN 2,0–10,5 mA przez tranzystory ściągające, 43 mW przy 12 V (' + BC + ')')
    E('Q3104', 'BC807-40Q', NX, 'SOT23',
      'Zasilanie bramki z VBAT_PROT tylko przy obecnym VDD5 (PMIC włączony): w uśpieniu zero poboru, MOSFET wyłączony — ogranicznik pracuje sam. VCEO 45 V')
    E('R3113', '10 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza–emiter Q3104: wyłączony bez sterowania')
    E('R3114', '22 kΩ 1 %', 'do doboru (O-063)', '0603', 'Prąd bazy Q3104 0,5 mA przy 12 V (≤ 1,6 mA i 54 mW przy 35 V)')
    E('Q3105', 'BC847B-Q', NX, 'SOT23', 'Załącza Q3104, gdy jest VDD5')
    E('R3115', '47 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza Q3105 z VDD5: 90 µA')
    E('R3116', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza–emiter Q3105')
    E('Q3106', 'BC847B-Q', NX, 'SOT23',
      'Ściąganie bramki — ścieżka 1 kill: przewodzi przy KILL_EN1 = RUN. Szeregowo z Q3107 — oba muszą przewodzić, żeby uzwojenie mogło ładować kondensator')
    E('R3117', '22 kΩ 1 %', 'do doboru (O-063)', '0603',
      'Baza Q3106 z KILL_EN1 (≥ 2,68 V): 79 µA → kolektor do 15,7 mA wobec ≤ 10,5 mA; obciążenie KILL_EN1 ≈ 86 µA (kill_progi.py do 0,25 mA, ' + BC + ')')
    E('R3118', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza–emiter Q3106')
    E('Q3107', 'BC847B-Q', NX, 'SOT23',
      'Ściąganie bramki — zezwolenie procesora (EXC_CHG_EN): procesor może tylko zewrzeć uzwojenie, nigdy znieść zwarcia z kill (decyzja Pawła 3.12.2026)')
    E('R3119', '22 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza Q3107 z PB4: ≥ 100 µA → kolektor do 20 mA')
    E('R3120', '100 kΩ 1 %', 'do doboru (O-063)', '0603', 'Baza–emiter Q3107')
    E('R3121', '10 kΩ 1 %', 'do doboru (O-063)', '0603',
      'Podciągnięcie EXC_CHG_EN: w resecie procesora (PB4 = NJTRST z podciąganiem) ładowanie dozwolone — kopnięcie nie czeka na start firmware')
    E('NT3101', 'zwora sieci', '—', 'miedź',
      'Jedyny punkt połączenia masy zapłonu (GND_IGN) z masą płytki — przy złączach (produkt.md 4.4.1)')

    # ---------------- tor mocy ----------------
    J = a.ic('J3101', 'Ignition\nconnector', (73.5, 18.0), (4, 20), [
        ('1', 'EXC', 'L'), ('3', 'COIL', 'L'), ('4', 'COIL GND', 'L'), ('2', 'EXC−', 'L')], odstep={'L': 5, 'R': 2, 'T': 2, 'B': 2})
    a.pin('J3101', '1', 'EXC_IN', J['1']); a.pin('J3101', '3', 'COIL_OUT', J['3'])
    a.pin('J3101', '4', 'GND_IGN', J['4']); a.pin('J3101', '2', 'GND_IGN', J['2'])
    YH, YC, Y4, YG = J['1'][1], J['3'][1], J['4'][1], J['2'][1]
    # dioda w szeregu z uzwojeniem, tłumik drgań na przewodzie uzwojenia, pomiar przed diodą
    xk, xa, xt1, yt = 48.5, 52.5, 71.0, YH + 1.9
    a.kreska([(16.0, YH), (xk, YH)], 'EXC_HOT')
    a.dwojnik('Dsi', 'D3102', (xa, YH), (xk, YH), 'EXC_IN', 'EXC_HOT', 'HS3MH 1000 V 3 A', piny=('A', 'K'))
    a.kreska([(xa, YH), J['1']], 'EXC_IN')
    a.kropka((55.5, YH), 'EXC_IN')
    a.kreska([(55.5, YH), (55.5, yt)], 'EXC_IN')
    a.zewnetrzna((55.5, yt), 'EXC_IN', '3.3', 'left')
    a.kropka((xt1, YH), 'EXC_IN')
    a.kreska([(xt1, YH), (xt1, yt)], 'EXC_IN')
    a.dwojnik('R', 'R3122', (xt1, yt), (xt1 - 3.6, yt), 'EXC_IN', 'DAMP_1', '7,5 kΩ')
    a.dwojnik('R', 'R3123', (xt1 - 3.6, yt), (xt1 - 7.2, yt), 'DAMP_1', 'DAMP_2', '7,5 kΩ')
    a.dwojnik('C', 'C3111', (xt1 - 7.2, yt), (xt1 - 10.6, yt), 'DAMP_2', 'GND_IGN', '1 nF 1 kV'); a.kreska([(xt1 - 10.6, yt), (xt1 - 12.2, yt)], 'GND_IGN')
    masa_zap(a, (xt1 - 12.2, yt))
    a.kreska([(16.0, YG), J['2']], 'GND_IGN')
    a.kreska([J['4'], (70.5, Y4), (70.5, YG)], 'GND_IGN'); a.kropka((70.5, YG), 'GND_IGN')
    # klucz kill — MOSFET
    xm = 16.0
    a.kropka((xm, YH), 'EXC_HOT')
    d, s_, g = mosfet(a, 'Q3103', (xm, YH - 4.5), 'EXC_HOT', 'GND_IGN', 'KILL_G', 'IPBE65R145CFD7A\n650 V, kill ścieżki 1')
    a.kreska([(xm, YH), d], 'EXC_HOT'); a.kreska([s_, (xm, YG)], 'GND_IGN')
    # tyrystor ogranicznika
    xl = 28.5
    a.kropka((xl, YH), 'EXC_HOT'); a.kropka((xl, YG), 'GND_IGN')
    an, ka, ga = tyrystor(a, 'Q3102', (xl, YC - 0.5), 'EXC_HOT', 'GND_IGN', 'LIM_G', 'TN3050H\nogranicznik', brama_w_prawo=True)
    a.kreska([(xl, YH), an], 'EXC_HOT'); a.kreska([ka, (xl, YG)], 'GND_IGN')
    yg = ga[1]
    # dioda ładująca
    xc = 38.0
    a.kropka((xc, YH), 'EXC_HOT')
    a.dwojnik('Dsi', 'D3101', (xc, YH), (xc, YC), 'EXC_HOT', 'CAP_HV', 'BYG23M\n1000 V', strona='left', piny=('A', 'K'))
    # łańcuch TVS → bramka ogranicznika
    xt = 45.0
    a.kreska([(xc, YC), (60.0, YC)], 'CAP_HV')
    a.kropka((xt, YC), 'CAP_HV')
    a.kreska([(xt, YC), (xt, yg)], 'CAP_HV')
    a.dwojnik('TVS', 'D3103', (xt - 3.5, yg), (xt, yg), 'LIM_T1', 'CAP_HV', 'SMBJ130A-Q', strona='left', piny=('A', 'K'))
    a.dwojnik('TVS', 'D3104', (xt - 7.0, yg), (xt - 3.5, yg), 'LIM_T2', 'LIM_T1', 'SMBJ130A-Q', strona='left', piny=('A', 'K'))
    a.dwojnik('R', 'R3107', (xt - 7.0, yg), (xt - 10.0, yg), 'LIM_T2', 'LIM_G', '22 Ω')
    a.kreska([(xt - 10.0, yg), ga], 'LIM_G')
    xr, xb = 33.0, 31.0
    a.kropka((xr, yg), 'LIM_G'); a.kropka((xb, yg), 'LIM_G')
    a.dwojnik('R', 'R3108', (xr, yg), (xr, YG), 'LIM_G', 'GND_IGN', '150 Ω', strona='left')
    a.dwojnik('Dsi', 'D3105', (xb, YG), (xb, yg), 'GND_IGN', 'LIM_G', 'BAS16', piny=('A', 'K'))
    a.kropka((xr, YG), 'GND_IGN'); a.kropka((xb, YG), 'GND_IGN')
    # tyrystor zapłonowy z RC (bez dławika — decyzja Pawła 3.12.2026, Z22)
    xs, ya = 52.0, YC - 3.0
    a.kropka((xs, YC), 'CAP_HV')
    a.kreska([(xs, YC), (xs, ya)], 'CAP_HV')
    an1, ka1, ga1 = tyrystor(a, 'Q3101', (xs, ya), 'CAP_HV', 'GND_IGN', 'IGN_GATE', 'TN3050H\nzapłon', brama_w_prawo=True, opis_xy=(-0.7, -3.6))
    a.kreska([ka1, (xs, YG)], 'GND_IGN'); a.kropka((xs, YG), 'GND_IGN')
    xrc = 47.5
    a.kropka((xs, ya), 'CAP_HV')
    a.kreska([(xs, ya), (xrc, ya)], 'CAP_HV')
    a.dwojnik('R', 'R3103', (xrc, ya), (xrc, ya - 3.2), 'CAP_HV', 'SNUB', '47 Ω')
    a.dwojnik('C', 'C3103', (xrc, ya - 3.2), (xrc, YG), 'SNUB', 'GND_IGN', '4,7 nF 1 kV')
    a.kropka((xrc, YG), 'GND_IGN')
    xgk = 55.0
    a.kreska([ga1, (xgk + 2.8, ga1[1]), (xgk + 2.8, YG + 1.8)], 'IGN_GATE'); a.kropka((xgk, ga1[1]), 'IGN_GATE')
    a.dwojnik('R', 'R3102', (xgk, ga1[1]), (xgk, YG), 'IGN_GATE', 'GND_IGN', '150 Ω', strona='left')
    a.kropka((xgk, YG), 'GND_IGN')
    a.zewnetrzna((xgk + 2.8, YG + 1.8), 'IGN_GATE', '3.2', 'right')
    # kondensator, łańcuch rozładowujący
    x1, x2 = 60.0, 64.0
    a.dwojnik('C', 'C3101', (x1, YC), (x2, YC), 'CAP_HV', 'COIL_OUT', '1,2 µF 630 V')
    a.kreska([(x2, YC), J['3']], 'COIL_OUT')
    a.kropka((58.0, YC), 'CAP_HV'); a.kropka((59.0, YC), 'CAP_HV')
    # C3102 równolegle do C3101
    yhv, yco, xr = YC - 1.9, YC - 4.9, 69.2
    a.kreska([(59.0, YC), (59.0, yhv), (60.0, yhv)], 'CAP_HV')
    a.kreska([(60.0, yco), (xr, yco), (xr, YC)], 'COIL_OUT'); a.kropka((xr, YC), 'COIL_OUT')
    a.kreska([(xr, yco), (xr, yco - 2.0)], 'COIL_OUT'); a.kropka((xr, yco), 'COIL_OUT')
    a.zewnetrzna((xr, yco - 2.0), 'COIL_OUT', '3.5 [B/C]', 'left')
    # prąd powrotny cewki
    a.dwojnik('Dsi', 'D3107', (xr, yco - 2.0), (xr, YG), 'COIL_OUT', 'GND_IGN', 'S3M', piny=('A', 'K'))
    a.kropka((xr, yco - 2.0), 'COIL_OUT'); a.kropka((xr, YG), 'GND_IGN')
    a.dwojnik('C', 'C3102', (60.0, yhv), (60.0, yco), 'CAP_HV', 'COIL_OUT', '1,2 µF', strona='right')
    yr = YC + 2.5
    a.kreska([(58.0, YC), (58.0, yr)], 'CAP_HV')
    a.dwojnik('R', 'R3104', (58.0, yr), (61.3, yr), 'CAP_HV', 'RDIS_1', '330 kΩ')
    a.dwojnik('R', 'R3105', (61.3, yr), (64.6, yr), 'RDIS_1', 'RDIS_2', '330 kΩ')
    a.dwojnik('R', 'R3106', (64.6, yr), (68.0, yr), 'RDIS_2', 'COIL_OUT', '330 kΩ')
    a.kreska([(68.0, yr), (68.0, YC)], 'COIL_OUT'); a.kropka((68.0, YC), 'COIL_OUT')
    a.kreska([(58.0, yr), (55.5, yr)], 'CAP_HV'); a.kropka((58.0, yr), 'CAP_HV')
    a.zewnetrzna((55.5, yr), 'CAP_HV', '3.3 · 9.1', 'left')
    # punkt połączenia mas
    xn = 66.0
    from matplotlib.patches import Rectangle, Circle
    y1, y2 = YG - 2.4, YG - 4.0
    a.kropka((xn, YG), 'GND_IGN')
    a.kreska([(xn, YG), (xn, y1)], 'GND_IGN')
    a.ax.plot([xn, xn], [y1, y2], color='k', lw=4.5, solid_capstyle='butt')
    for yy in (y1, y2):
        a.ax.add_patch(Circle((xn, yy), 0.28, color='k'))
    a.pin('NT3101', '1', 'GND_IGN', (xn, y1)); a.pin('NT3101', '2', 'GND', (xn, y2))
    a.kreska([(xn, y2), (xn, y2 - 1.2)], 'GND')
    a.masa((xn, y2 - 1.2))
    a.ax.text(xn - 0.5, y1 + 0.9, 'GND_IGN', fontsize=7, ha='right', color='#b45309', fontweight='bold')
    a.ax.text(xn - 0.5, y2 - 0.9, 'GND', fontsize=7, ha='right', fontweight='bold')
    a.ax.text(xn - 0.6, (y1 + y2) / 2, 'NT3101', fontsize=7.5, ha='right', va='center', fontweight='bold')
    a.ax.add_patch(Rectangle((xn - 5.4, y2 - 2.6), 12.0, 5.8, fill=False, ls='--', lw=0.9, ec='#b45309'))
    a.ax.text(xn + 0.7, (y1 + y2) / 2, 'JEDYNE połączenie\nGND_IGN z GND —\nzwora miedzi\nprzy złączach\n(produkt.md 4.4.1)',
              fontsize=6.5, va='center', color='#b45309')

    # ---------------- sterowanie bramki MOSFET-u kill ----------------
    # VDD5 → Q3105 → Q3104: VG_KILL = VBAT_PROT tylko przy włączonym PMIC
    a.zasilanie((13.5, 15.8), 'VDD5')
    a.dwojnik('R', 'R3115', (13.5, 15.8), (17.5, 15.8), 'VDD5', 'VG_EN', '47 kΩ')
    a.kropka((17.5, 15.8), 'VG_EN')
    a.dwojnik('R', 'R3116', (17.5, 15.8), (17.5, 13.3), 'VG_EN', 'GND', '100 kΩ', strona='left')
    masa_plytki(a, (17.5, 13.3))
    c5, e5 = a.bjt_npn('Q3105', (19.25, 15.8), 'VG_EN', 'VG_N', 'GND', 'BC847B-Q')
    a.kreska([(17.5, 15.8), (19.25, 15.8)], 'VG_EN')
    a.kreska([e5, (e5[0], e5[1] - 0.8)], 'GND'); masa_plytki(a, (e5[0], e5[1] - 0.8))
    xbn = c5[0] + 5.6
    a.kreska([c5, (c5[0] + 2.8, c5[1])], 'VG_N')
    a.dwojnik('R', 'R3114', (c5[0] + 2.8, c5[1]), (xbn, c5[1]), 'VG_N', 'VG_B', '22 kΩ')
    a.kropka((xbn, c5[1]), 'VG_B')
    yv = 18.6
    a.zasilanie((xbn, yv), 'VBAT_PROT')
    a.dwojnik('R', 'R3113', (xbn, yv), (xbn, c5[1]), 'VBAT_PROT', 'VG_B', '10 kΩ', strona='left')
    bq = (xbn + 1.75, c5[1])
    em, col = a.bjt_pnp('Q3104', bq, 'VG_B', 'VG_KILL', 'VBAT_PROT', 'BC807-40Q')
    a.kreska([(xbn, c5[1]), bq], 'VG_B')
    a.kreska([em, (em[0], yv), (xbn, yv)], 'VBAT_PROT'); a.kropka((xbn, yv), 'VBAT_PROT')
    yk = 12.3
    a.dwojnik('R', 'R3112', col, (col[0], yk), 'VG_KILL', 'KILL_G', '3,3 kΩ')
    # ściąganie bramki: Q3106 (KILL_EN1) szeregowo z Q3107 (EXC_CHG_EN)
    xq = col[0] - 3.0
    c6, e6 = a.bjt_npn('Q3106', (xq - 0.75, yk - 0.7), 'KILL_B', 'KILL_G', 'KILL_MID', 'BC847B-Q')
    c7, e7 = a.bjt_npn('Q3107', (xq - 0.75, 7.3), 'CHG_B', 'KILL_MID', 'GND_IGN', 'BC847B-Q')
    a.kreska([e6, c7], 'KILL_MID')
    a.kreska([e7, (e7[0], e7[1] - 1.0)], 'GND_IGN'); masa_zap(a, (e7[0], e7[1] - 1.0))
    xr8 = xq - 2.5
    a.kreska([(xr8, yk - 0.7), (xq - 0.75, yk - 0.7)], 'KILL_B'); a.kropka((xr8, yk - 0.7), 'KILL_B')
    a.dwojnik('R', 'R3117', (xr8 - 3.0, yk - 0.7), (xr8, yk - 0.7), 'KILL_EN1', 'KILL_B', '22 kΩ')
    a.zewnetrzna((xr8 - 4.5, yk - 0.7), 'KILL_EN1', '3.2', 'left')
    a.kreska([(xr8 - 4.5, yk - 0.7), (xr8 - 3.0, yk - 0.7)], 'KILL_EN1')
    a.dwojnik('R', 'R3118', (xr8, yk - 0.7), (xr8, 9.6), 'KILL_B', 'KILL_MID', '100 kΩ', strona='left')
    a.kreska([(xr8, 9.6), (e6[0], 9.6)], 'KILL_MID'); a.kropka((e6[0], 9.6), 'KILL_MID')
    a.kreska([(xr8, 7.3), (xq - 0.75, 7.3)], 'CHG_B'); a.kropka((xr8, 7.3), 'CHG_B')
    a.dwojnik('R', 'R3119', (xr8 - 3.0, 7.3), (xr8, 7.3), 'EXC_CHG_EN', 'CHG_B', '22 kΩ')
    a.dwojnik('R', 'R3120', (xr8, 7.3), (xr8, 4.5), 'CHG_B', 'GND_IGN', '100 kΩ', strona='left')
    masa_zap(a, (xr8, 4.5))
    xpu = xr8 - 4.6
    a.kreska([(xr8 - 6.2, 7.3), (xr8 - 3.0, 7.3)], 'EXC_CHG_EN'); a.kropka((xpu, 7.3), 'EXC_CHG_EN')
    a.zewnetrzna((xr8 - 6.2, 7.3), 'EXC_CHG_EN', '2.2 PB4 (91) · 3.4', 'left')
    a.dwojnik('R', 'R3121', (xpu, 7.3), (xpu, 9.6), 'EXC_CHG_EN', 'VDD3_3', '10 kΩ', strona='left')
    a.zasilanie((xpu, 9.6), 'VDD3_3')
    # węzeł bramki: R3111, C3110, D3106 do źródła (masa zapłonu)
    a.kreska([c6, (col[0], yk)], 'KILL_G')
    a.kropka((col[0], yk), 'KILL_G')
    xz = [col[0] + 2.5, col[0] + 5.0, col[0] + 7.5]
    a.kreska([(col[0], yk), (xz[2] + 2.5, yk)], 'KILL_G')
    for x, ref, rodz, opis in ((xz[0], 'R3111', 'R', '100 kΩ'), (xz[1], 'C3110', 'C', '4,7 nF'), (xz[2], 'D3106', 'Z', '15 V')):
        a.kropka((x, yk), 'KILL_G')
        if rodz == 'Z':
            a.d.add(elm.Zener().endpoints((x, yk - 3.0), (x, yk)).label(f'{ref}\n{opis}', loc='bottom', fontsize=7.5))
            a.pin(ref, 'A', 'GND_IGN', (x, yk - 3.0)); a.pin(ref, 'K', 'KILL_G', (x, yk))
        else:
            a.dwojnik(rodz, ref, (x, yk), (x, yk - 3.0), 'KILL_G', 'GND_IGN', opis, strona='left')
    a.kreska([(xz[0], yk - 3.0), (xz[1], yk - 3.0), (xz[2], yk - 3.0)], 'GND_IGN')
    a.kropka((xz[1], yk - 3.0), 'GND_IGN')
    masa_zap(a, (xz[1], yk - 3.0))
    # połączenie węzła z bramką MOSFET-u (dołem i lewą krawędzią — omija szynę GND_IGN)
    xe = xz[2] + 2.5
    a.kreska([(xe, yk), (xe, 2.0), (1.5, 2.0), (1.5, g[1]), g], 'KILL_G')
    a.tekst((xe - 13.0, 2.35), 'KILL_G — do bramki Q3103 (omija szynę GND_IGN)', fontsize=6.5, color='#1d4ed8')

    a.uwagi += [
        'B/C (od 6.12.2026): blok AC-CDI nieobsadzony, także D3102, D3107 i tłumik; EXC_IN (J3101.1) = faza alternatora, tylko pomiar (arkusz 3.3); COIL_OUT (J3101.3) = kolektor IGBT Q3501 (arkusz 3.5); EXC_CHG_EN (PB4) = zezwolenie silnego '
        'wyłączenia TCI (arkusz 3.4, przez R3415) — R3121 w B/C nieobsadzony.',
        'Dwa klucze na uzwojeniu wzbudzającym (decyzja Pawła 3.12.2026, O-072): Q3102 — ogranicznik ładowania, zasilany z kondensatora przez D3103/D3104 '
        '(działa bez firmware i bez zasilania ECU, ECU-IGN-034); Q3103 — ścieżka 1 kill i ładowanie kondensatora przez procesor. Usterka jednego klucza zostawia kill (ścieżka 2 + drugi klucz) i ograniczenie napięcia.',
        'Q3103 zwiera uzwojenie, gdy KILL_EN1 = STOP albo procesor zdejmie EXC_CHG_EN (szeregowe Q3106 i Q3107 — każdy z osobna wyłącza ściąganie bramki). '
        'Procesor nie może znieść zwarcia od kill. Bramka zasilana z VBAT_PROT tylko przy VDD5 (PMIC włączony): uśpienie i brak VDD5 → klucz rozwarty, kondensator chroni ogranicznik.',
        'Ciepło (31.12.2026): przy granicy 2,2 A blok traci 3,59 W w pracy, D3102 1,64 W (Beta 1,7 A: 2,84 W i 1,22 W; scripts/blok_cdi.py p. 3 i 7). D3102, Q3102, Q3103 i D3107 oddają ciepło przez przelotki i izolacyjną '
        'podkładkę do płyty Al pod ECU (obudowa z tworzywa — decyzja Pawła 8.12.2026, Z54). Płyta → otoczenie ≤ 6 K/W (decyzja Pawła 30.12.2026; straty całego ECU 5,5 W).',
        'Strefa WN (produkt.md 4.4.1): wszystko na GND_IGN, odstępy ≥ 3,0 mm (ECU-IGN-027, napięcie projektowe 600 V), pod strefą brak ścieżek logiki; sygnały KILL_EN1, EXC_CHG_EN, IGN_GATE '
        'przekraczają granicę przy NT3101. J3101.3 i J3101.4 — para skręcona do punktu mocowania cewki.',
        'C3103 (1210) stoi między SNUB a GND_IGN: odstęp między polami 2,4 mm — górna granica z karty TDK; pod elementem żadnych ścieżek ani przelotek (IPC-2221B A6 dla 600 V: ≥ 1,8 mm).',
        'Bez dławika i bez miejsca na niego (decyzja Pawła 3.12.2026): narastanie prądu tyrystora ogranicza uzwojenie pierwotne cewki, jak w fabrycznym CDI — '
        'dla dowolnej cewki wymagane ≥ 30 µH (prąd D3107, Z55; Beta 61 µH z pomiaru 30.12.2026). Procesor przełącza Q3103 (EXC_CHG_EN) w każdym obrocie: zwarcie uzwojenia, puszczenie — ładowanie do 250 V (ECU-IGN-025); zwiera też przy napięciu kondensatora > 380 V (ECU-IGN-041).',
        'Uzwojenie odłączone od bloku diodą D3102 ma w ujemnym półokresie pełne napięcie ujemne (do −517 V z przerzutem) — widzi je J3101.1, tłumik i łańcuch pomiarowy R3311–R3315 (arkusz 3.3). Z niego ECU poznaje kierunek obrotu (ECU-IGN-019).',
    ]
    for siec, t in [('EXC_IN', 'Przewód uzwojenia wzbudzającego, czerwono-biały: przed diodą D3102 — tłumik i pomiar napięcia (arkusz 3.3).'),
                    ('EXC_HOT', 'Uzwojenie za diodą D3102 — ładowanie dodatnim półokresem; klucze Q3102 i Q3103, dioda ładująca D3101.'),
                    ('DAMP_1', 'Tłumik: między rezystorami.'), ('DAMP_2', 'Tłumik: rezystor → C3111.'),
                    ('GND_IGN', 'Masa zapłonu: czarno-czerwony, masa cewki (J3101.4), katody tyrystorów i D3107, źródło Q3103; z GND tylko przez NT3101.'),
                    ('CAP_HV', 'Kondensator zapłonowy — wprost anoda tyrystora (bez dławika, 3.12.2026); pomiar (3.3) i dioda serwisowa HV (9.1).'),
                    ('COIL_OUT', 'Druga okładka kondensatora → uzwojenie pierwotne cewki; przy iskrze −U kondensatora, potem prąd cewki przez D3107.'),
                    ('SNUB', 'Środek obwodu RC.'),
                    ('LIM_T1', 'Między TVS.'), ('LIM_T2', 'TVS → R3107.'), ('LIM_G', 'Bramka tyrystora ogranicznika.'),
                    ('IGN_GATE', 'Impuls bramki z arkusza 3.2 (sprzężenie pojemnościowe, ECU-IGN-005).'),
                    ('KILL_G', 'Bramka Q3103: wysoka (VG_KILL) = zwarcie uzwojenia; ściągana do GND_IGN tylko przy RUN i zezwoleniu procesora.'),
                    ('VG_KILL', 'VBAT_PROT za Q3104 — tylko przy VDD5.'), ('VG_B', 'Baza Q3104.'), ('VG_N', 'Kolektor Q3105.'),
                    ('VG_EN', 'Baza Q3105 z VDD5.'), ('KILL_B', 'Baza Q3106.'), ('KILL_MID', 'Między Q3106 a Q3107.'), ('CHG_B', 'Baza Q3107.'),
                    ('KILL_EN1', 'Wyjście ścieżki 1 kill (arkusz 3.2): wysoki = RUN.'),
                    ('EXC_CHG_EN', 'PB4: wysoki = uzwojenie puszczone, niski = procesor zwiera uzwojenie (ładowanie do 250 V, zapas ogranicznika).'),
                    ('RDIS_1', 'Łańcuch rozładowujący.'), ('RDIS_2', 'Łańcuch rozładowujący.'),
                    ('VBAT_PROT', 'Akumulator za ochroną wejścia (arkusz 1.1).'), ('VDD5', 'Szyna 5 V PMIC.'), ('VDD3_3', 'Szyna 3,3 V PMIC.'),
                    ('GND', 'Masa płytki.')]:
        a.uzasadnij_siec(siec, t)
    for pin, t in [('1', 'Uzwojenie wzbudzające, czerwono-biały (produkt.md 4.4.1).'),
                   ('2', 'Uzwojenie wzbudzające, czarno-czerwony — do masy zapłonu (decyzja 2.12.2026).'),
                   ('3', 'Uzwojenie pierwotne cewki.'),
                   ('4', 'Masa zapłonu przy punkcie mocowania cewki — para skręcona z pinem 3.')]:
        a.uzasadnij('J3101', pin, t)
    return a
