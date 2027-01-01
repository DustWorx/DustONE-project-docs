# Wytyczne PCB — ECU „Dust ONE”

Jak przenieść schemat na płytkę: zasady ogólne (ta część — pisana ręcznie, 21.12.2026) i wskazówki z każdego arkusza (część niżej — generowana z arkuszy przez `scripts/wytyczne_pcb.py`). Źródła zasad: `produkt.md` 4.4 (masy, strefy, warstwy), ECU-IGN-027 (odstępy WN), `produkt.md` 9.2 i `scripts/bilans_szyn.py` (ciepło), `schemat/wynik/ECU-BOM.csv` (obudowy). Schemat w PDF jest źródłem połączeń; netlista `wynik/ECU-netlista.csv` służy do porównania po narysowaniu w Autodesk.

## 1. Płytka i warstwy

- **6 warstw, 1,6 mm, miedź 1 oz** (35 µm na zewnątrz, ok. 30 µm wewnątrz; O-036, decyzja Pawła 24.12.2026, `produkt.md` 4.4): sygnał / masa / zasilanie i sygnały / sygnały / masa / sygnał. Dwie ciągłe płaszczyzny masy pod procesorem i torem VR.
- Prądy PROFET (do 6 A na kanał) i zasilania — szerokie pola na warstwach zewnętrznych, In2 i In3 z przelotkami równoległymi; opór, spadki i nagrzewanie liczy `pcb/narzedzia/prady.py` z rzeczywistego kształtu miedzi.
- **Otwory montażowe M3:** wokół każdego strefa bez elementów po obu stronach — Ø 10 mm w rogach, Ø 9 mm wewnątrz płytki (podkładka ISO 7089 Ø 7 mm); części pod wysokim napięciem ≥ 3,0 mm od podkładki; bez ścieżek i wylewek na warstwach zewnętrznych w Ø 8 mm. Kondensatory ceramiczne możliwie daleko od śrub (pękają przy zginaniu płytki). Reguły w projekcie KiCad (`pcb/README.md`).
- Elementy bierne 0603 (lutowanie ręczne prototypów); większe tam, gdzie wymaga tego napięcie, moc albo DC-bias (lista w BOM). **0402 rozważone i odrzucone 21.12.2026 (decyzja Pawła):** ok. 220 z 320 pól R/C dałoby się przenieść, zysk ok. 5–6 cm² pól (7–10 % pola elementów) kosztem trudniejszego lutowania ręcznego, niższego napięcia pracy i mocy oraz gorszego DC-bias MLCC; do ponownej oceny tylko, gdy płytka nie zmieści się w obudowie.

## 2. Masy i strefy (`produkt.md` 4.4.1)

- Masy: **GND** (logika i moc), **GND_IGN** (zapłon), **GND_USB** (strona laptopa izolatora USB), masa czujników i powrót przycisków — osobne piny złącza, łączone **w jednym punkcie przy złączach**. GND_IGN z GND tylko przez **NT3101** (zwora miedzi, arkusz 3.1). GND_USB nie łączy się z GND — bariera ISOUSB211 (arkusz 6.2) musi zostać nieprzerwana: pod izolatorem i między stronami brak miedzi wewnętrznych warstw (odstęp wg karty ISOUSB211-Q1).
- **Strefa WN** (blok CDI 3.1, pomiary 3.3, dioda HV 9.1, łańcuch R3104–R3106): odstęp **≥ 3,0 mm** po powierzchni (IPC-2221B B2 dla 600 V, ECU-IGN-027), warstwy wewnętrzne wycięte pod strefą (wyjątek: EXC_IN na In2 i In3, ≥ 3,0 mm od obcej miedzi, 31.12.2026), pod nią żadnych ścieżek logiki; sygnały KILL_EN1, EXC_CHG_EN, IGN_GATE przekraczają granicę w jednym miejscu, przy NT3101. W B/C ta sama strefa obejmuje kolektor IGBT Q3501 (COIL_OUT).
- **Strefa mocy** — PROFET-y i masa mocy przy złączu głównym. **Strefa analogowa i VR** — po przeciwnej stronie płytki niż strefa WN.
- Filtry i TVS każdej linii z wiązki **przy złączu**, zanim sygnał wejdzie głębiej w płytkę: pierwszy rząd za J8101, na górze. **Na spodzie 3 mm bez elementów wokół lutowanych pinów J8101 i J3101** (lutowanie ręczne i selektywne).

## 3. Ciepło

- **Blok CDI** (Q3101, Q3102, Q3103, D3102, D3107): przez przelotki i izolacyjną podkładkę do płyty aluminiowej pod ECU (decyzja Pawła 8.12.2026, Z54); napięcie probiercze podkładki ≥ 2,2 kV (ECU-IGN-027). Straty do 3,59 W przy 2,2 A, najgorętsza D3102 (`scripts/blok_cdi.py` p. 7). **Pole styku z płytą Al (23.12.2026): jeden prostokąt 20,5 × 77,6 mm na spodzie, bez elementów; od 31.12.2026 z języczkiem 3,8 × 10 mm pod D3107** — wspólny dla bloku CDI, PMIC, PROFET-ów i TLE9104 (`pcb/README.md`).
- **Płyta Al → otoczenie ≤ 6 K/W** (decyzja Pawła 30.12.2026, Z54): straty całego ECU 5,5 W, wnętrze ≤ 83 °C (`produkt.md` 9.2).
- **PMIC TPS65381A-Q1:** najgorzej **1,5 W (A) – 1,8 W (B/C)** strat w PMIC i przetwornicy (`scripts/bilans_szyn.py`, maksima z kart). Pad termiczny HTSSOP-32 z pełną siecią przelotek do płaszczyzny masy i kontakt z płytą Al przez podkładkę jak blok CDI (złącze ~104 °C; bez podkładki 121 °C).
- **F1101 (PTC logiki)** — jak najdalej od bloku CDI i PMIC, bez pola miedzi do nich: prąd trzymania maleje z 0,50 A (23 °C) do 0,24 A (82 °C), tyle co najgorszy pobór ECU A przy 12 V; zadziałanie gasi silnik (`scripts/ochrona_wejscia.py`).
- **PROFET-y** — pad zasilania (VS) to nie masa: izolujące pady termiczne. Q5101, Q5202, Q5401 na polach miedzi wg uwag arkuszy 5.1–5.4.
- Termistory RT4401 (przy bloku CDI) i RT4402 (przy PROFET-ach) z polem miedzi do elementu, którego temperaturę mierzą.

## 4. Złącza i elementy przy krawędzi

| Oznaczenie | Element | Zasada |
|---|---|---|
| J8101 | TE AMPSEAL 35 1-776163-1 (kątowe, złocone, klucz 1) | numeracja 3 rzędów **z rysunku TE** przy footprincie (O-030); uszczelka kołnierza — przepust w ściance obudowy; bez pinów WN (250 VAC) |
| J3101 | Molex MX150L 19427-0032 (2 × 2) | inna krawędź niż J8101, przy strefie WN; numeracja z rysunku Molex; J3101.3 i J3101.4 — para skręcona do punktu mocowania cewki |
| J6201 | GCT USB4720-03-A (IP67, mid-mount) | wycięcie w płytce wg rysunku GCT; strona laptopa izolatora (GND_USB) przy gnieździe; **MSL 6 — wygrzewanie przed lutowaniem**; karta −30 °C (odstępstwo od SYS-ENV-004, decyzja Pawła 21.12.2026) |
| J2101 | Samtec FTSH-105-01-L-DV-007-K | przy krawędzi, obok rzędu 11 diod serwisowych (arkusz 9.1) |
| BT1301 | Renata SMTU2032-C + CR2032A | dostępne po zdjęciu pokrywy; ogniwo wymienne |
| D9101–D9112 | diody serwisowe | jeden rząd przy krawędzi obok J2101, oznaczenia na sitodruku (3V3, 5V, VSEN, USB, CAN, ENDRV, KILL1, KILL2, RUN, ERR, IGN), dioda HV w strefie WN przy C3101 z napisem **„OFF ≠ NO VOLTAGE”** |

## 5. Elementy wymagające uwagi przy montażu

- **C3101 ‖ C3102** (2 × KEMET F862 1,2 µF 630 V, raster 22,5 mm, 26 × 13 × 22 mm) — stojąco, **klejone** (drgania). Strefa WN wokół obu.
- Obsadzenie wariantowe (A / B / C) — wyłącznie wg `schemat/wynik/ECU-BOM.csv` (kolumny ilości); kod wariantu R4413 obsadzany razem ze stopniem zapłonu.
- Kondensatory zależne od DC-bias (C1215, C3244, C6202, C6203, C6205, C6209) — tylko numery z BOM, bez zamienników o niższym napięciu znamionowym albo mniejszej obudowie (`scripts/dc_bias.py`, Z61). Drugi kondensator przy C3244 nie jest potrzebny.
- Punkty pomiarowe (propozycja do decyzji przy PCB): VBAT_PROT, VDD6, VDD5, VDD3_3, VSOUT1, GND, GND_IGN — pady Ø 1 mm poza strefą WN; CAP_HV tylko przez dzielnik pomiarowy (arkusz 3.3), bez pada.

## 6. Kontrola po narysowaniu

1. `pcb/narzedzia/sprawdz.py --drc`: netlista `wynik/ECU-netlista.csv` = schemat KiCad = płytka (każdy pin) i DRC.
2. Odstępy WN ≥ 3,0 mm — reguła DRC dla klasy sieci CAP_HV, EXC_IN, EXC_HOT, DAMP_1, DAMP_2, COIL_OUT, SNUB, RDIS_1, RDIS_2, LIM_*, CAP_V_SENSE_D1…D4, EXC_V_SENSE_D1…D4, LED_HV_1…3. TCI_Z1 i TCI_F1 (B/C, ok. 200 V): ≥ 1,5 mm (od 23.12.2026). LIM_G jest na potencjale bramki — bez wymogu 3 mm. Wyjątek (ECU-IGN-027 „wg karty obudowy”): pola jednego elementu WN — wg karty obudowy, najmniej 1,8 mm przy 600 V (IPC-2221B A6); C3103 (1210): 2,4 mm; C3111 (1206): 1,79 mm. Sąsiednie węzły ogranicznika i tłumika, między którymi stoi jeden element: ≥ 1,8 mm (31.12.2026).
3. Lista elementów z PCB → porównanie z `wynik/ECU-BOM.csv` (oznaczenia, obudowy, obsadzenie A/B/C).

## 7. Wskazówki z arkuszy

<!-- ARKUSZE-START -->

_Sekcja generowana przez `scripts/wytyczne_pcb.py` z uwag arkuszy i opisów elementów — nie edytować ręcznie._

### Arkusz 1.1 — Zasilanie — wejście 12 V i ochrona

- D1101 i C1101 do pinów masy mocy przy złączu, w punkcie połączenia mas (produkt.md 4.4.1). Ścieżka VBAT_IN–D1101–masa możliwie krótka.
- **C1101:** BTS7008-2EPA Rev. 1.20 tab. 24: kondensator przy złączu (CVS2); scripts/ochrona_wejscia.py: z kondensatorami PROFET tłumi impulsy 3a/3b

### Arkusz 1.2 — Zasilanie — PMIC TPS65381A-Q1

- PGND (5, 25), GND (19, 23) i pad termiczny łączone pod układem; przelotki termiczne do płaszczyzny masy (TI SLVA611A tab. 1).
- Pętla przetwornicy SDN6–L1201–D1201–C1209…C1212 jak najkrótsza; C1206, C1207 przy pinie 27, C1208 przy pinie 16 (VSIN), C1216 przy pinie 22 (VDDIO).
- R6102 (arkusz 6.1) umieścić przy pinie 30 (IGN).
- C1102…C1105 (arkusz 1.1) umieścić między R1101 a pinem 29 — zasobnik VBATP blisko układu; C1201…C1203 tuż przy pinach 29 i 1 (odsprzęganie wysokiej częstotliwości). Łącznie na VBAT_PROT 40,3 µF nominalnie — w granicach 10–100 µF (TI SLVA611A pin 29), sumuje kontrola.

### Arkusz 1.3 — Zasilanie — domena podtrzymywana (VBAT)

- C1303 tuż przy pinie 6 (VBAT) procesora; C1302 przy C1303. BT1301, D1301, R1301 mogą stać dalej — ścieżka prowadzona z dala od przetwornicy VDD6 i wyjść mocy.
- Gniazdo dostępne do wymiany ogniwa po otwarciu obudowy; na sitodruku przy gnieździe: „CR2032 −40 °C" i biegunowość. Zwykłe CR2032 nie spełniają −40 °C (SYS-ENV-003).
- **C1303:** Odsprzęganie wysokiej częstotliwości tuż przy pinie 6. ST AN5093 Rev 2 rozdz. 2.1.3 podaje 100 nF ceramiczny tylko dla VBAT połączonego z VDD; dla zasilania z ogniwa wartości nie podaje — 100 nF przyjęte jak przy VDD. IR ≥ 500 MΩ·µF (upływ pomijalny)

### Arkusz 2.1 — Procesor — zasilanie, zegary, reset, SWD

- Szyna 3,3 V: łącznie ≤ 5 µF (TPS65381A-Q1 SLVSDJ1A, CVDD3/5; decyzja Pawła 29.11.2026) — sumuje kontrola schematu razem z VDDA za koralikiem. PMIC (arkusz 1.2) na PCB w odległości 2–3 cm od procesora, połączenie szeroką ścieżką lub płaszczyzną — C1215 jest zasobnikiem procesora.
- C2101…C2105 każdy przy swoim pinie VDD/VSS, przelotka do masy przy padzie; C2108 przy pinie 37, C2109 przy pinie 36, do VSSA (35).
- Kwarce: krótkie ścieżki, bez przelotek w pętli kwarc–kondensatory, pod spodem masa bez innych sygnałów; PC13 statyczny (errata 2.2.8 — LSE).
- C2114 tuż przy pinie 14 (NRST). NRST wspólny: PMIC NRES (otwarty dren), reset procesora, złącze SWD pin 10.
- **C2114:** Kondensator NRST: ST AN5093 Rev 2 tab. 10 (C5 100 nF przy przycisku resetu), ST AN5093 Rev 2 2.2.3 (100 nF, można zmniejszyć do 10 nF); ST DS12712 Rev 1 rys. 26: tuż przy pinie. Podciąganie: wewn. 25–55 kΩ (ST DS12712 Rev 1 tab. 61) i 3–6 kΩ NRES PMIC

### Arkusz 3.1 — Blok AC-CDI: ładowanie, kondensator, tyrystor, ogranicznik, klucz kill

- Dwa klucze na uzwojeniu wzbudzającym (decyzja Pawła 3.12.2026, O-072): Q3102 — ogranicznik ładowania, zasilany z kondensatora przez D3103/D3104 (działa bez firmware i bez zasilania ECU, ECU-IGN-034); Q3103 — ścieżka 1 kill i ładowanie kondensatora przez procesor. Usterka jednego klucza zostawia kill (ścieżka 2 + drugi klucz) i ograniczenie napięcia.
- Ciepło (31.12.2026): przy granicy 2,2 A blok traci 3,59 W w pracy, D3102 1,64 W (Beta 1,7 A: 2,84 W i 1,22 W; scripts/blok_cdi.py p. 3 i 7). D3102, Q3102, Q3103 i D3107 oddają ciepło przez przelotki i izolacyjną podkładkę do płyty Al pod ECU (obudowa z tworzywa — decyzja Pawła 8.12.2026, Z54). Płyta → otoczenie ≤ 6 K/W (decyzja Pawła 30.12.2026; straty całego ECU 5,5 W).
- Strefa WN (produkt.md 4.4.1): wszystko na GND_IGN, odstępy ≥ 3,0 mm (ECU-IGN-027, napięcie projektowe 600 V), pod strefą brak ścieżek logiki; sygnały KILL_EN1, EXC_CHG_EN, IGN_GATE przekraczają granicę przy NT3101. J3101.3 i J3101.4 — para skręcona do punktu mocowania cewki.
- C3103 (1210) stoi między SNUB a GND_IGN: odstęp między polami 2,4 mm — górna granica z karty TDK; pod elementem żadnych ścieżek ani przelotek (IPC-2221B A6 dla 600 V: ≥ 1,8 mm).
- **D3102:** Dioda w szeregu z uzwojeniem (od rew. T; dotąd S3M równolegle do niego): ujemny półokres nie zostawia w uzwojeniu prądu, który trzeba najpierw wygasić — bez niej 250 V było tylko do ok. 4500 obr/min. 1000 V, 3 A, IFSM 150 A, trr ≤ 75 ns (karta s. 1–2): zwykła S3M (2,5 µs) dawałaby przy zaniku prądu większy skok napięcia. VF ≤ 1,7 V przy 3 A; strata 1,22 W (Beta, 1,7 A szczytu), 1,64 W przy granicy 2,2 A → złącze ≤ 137 °C (granica 140 °C, karta 150 °C); pad na płytę Al (Z54) (scripts/blok_cdi.py, scripts/drgania_uzwojenia.py)
- **D3107:** Prąd powrotny cewki (decyzja Pawła 30.12.2026): gdy kondensator się rozładuje, prąd cewki krąży przez nią, a nie przez Q3101 i D3101 — dłuższa iskra, kondensator nie ładuje się na minus. 1000 V, 3 A, IFSM 100 A wobec 44–51 A (Beta, cewka 61 µH) i 96 A (najmniejsza dopuszczalna cewka 30 µH przy progu ogranicznika 355 V); prąd narasta wolno, więc nie musi być szybka. Strata 0,47 W, najgorzej 1,69 W; pad na płytę Al (Z54) (scripts/blok_cdi.py)
- **J3101:** Osobne złącze zapłonu (3.11.2026; wariant A 19.12.2026). Molex MX150L: 600 V, próba izolacji 2200 V AC, 18 A, IP67, −40…+125 °C — spełnia ECU-IGN-027 (znamionowe ≥ 500 V, probiercze ≥ 1 kV AC). Molex: złącze przemysłowe, bez prób USCAR-2 — próba wibracyjna na prototypie. Wtyk 19418-0005 (z CPA, uszczelka czerwona, 18–22 AWG — decyzja Pawła 20.12.2026; było 19418-0004 na 14–16 AWG), styki 19420-0010 luzem / 19420-0002 taśma (cyna, 18–22 AWG); przewód 0,35–0,8 mm² o średnicy izolacji 2,36–2,74 mm (np. przewód 600 V) — cienkościenny samochodowy jest za cienki dla uszczelki. Zaciskarka 63811-4400, wyjmak 63813-1500. Status gniazda 19427-0032: Molex nie publikuje (część poza katalogiem online), Mouser bez oznaczenia wycofania, 960 szt. zamówionych (20.12.2026) — potwierdzić u Molex w kroku BOM. Piny WN (1, 3) po przekątnej obudowy 2 × 2 — numerację sprawdzić z rysunkiem Molex przy footprincie, w razie potrzeby zamiana 3↔4. 1 — uzwojenie wzbudzające, czerwono-biały; 2 — czarno-czerwony, do masy zapłonu (decyzja 2.12.2026); 3 — cewka; 4 — masa zapłonu przy punkcie mocowania cewki, para skręcona z 3 (produkt.md 4.4.1)
- **NT3101:** Jedyny punkt połączenia masy zapłonu (GND_IGN) z masą płytki — przy złączach (produkt.md 4.4.1)
- **Q3102:** Klucz ogranicznika ładowania (decyzja Pawła 3.12.2026 — osobny od kill, O-072): zwiera uzwojenie do końca półokresu, gdy kondensator przekroczy próg; zasilanie bramki z kondensatora — bez firmware i bez zasilania ECU (ECU-IGN-034). 1000 V/µs ≥ 2 × 230 V/µs zmierzonych na uzwojeniu; strata ≤ 0,60 W przy 2,2 A (gdy działa w każdym obrocie — tylko przy usterce); pad na płytę Al (Z54); ta sama część co Q3101
- **Q3103:** Klucz ścieżki 1 kill (decyzja Pawła 3.12.2026, O-072), a w pracy ładowanie kondensatora do 250 V (decyzja Pawła 30.12.2026): 650 V > 380 V (zapas firmware) i > 355 V (ogranicznik); RDS(on) ≤ 145 mΩ przy VGS 10 V; VGS(th) 3,5–4,5 V; dv/dt 120 V/ns; IDSS ≤ 30 µA przy 650 V. Od rew. T prąd płynie przez niego tylko od drenu do źródła (D3102 w szeregu). Strata w STOP 0,62 W przy 2,2 A, w pracy ≤ 0,99 W razem z przełączaniem; pad na płytę Al (Z54). VGS przy VBAT 7 V = 6,9 V — przewodzenie 2,2 A do potwierdzenia z wykresów 7 i 9 karty (O-063)
- **Q3106:** Ściąganie bramki — ścieżka 1 kill: przewodzi przy KILL_EN1 = RUN. Szeregowo z Q3107 — oba muszą przewodzić, żeby uzwojenie mogło ładować kondensator

### Arkusz 3.2 — Okna kill, bramka AND, impuls bramki tyrystora

- Ścieżka 1 (TLV1822-Q1) i 2 (LM2903B-Q1): każda ma własny dzielnik wejściowy, własne dzielniki progów i własny komparator — usterka jednego elementu nie zmienia drugiej ścieżki. RUN = KILL_IN między progami (15 % i 62 % VDD5, kill_okno.py / kill_progi.py). Komparator dolny w stanie wysokiej impedancji (poniżej progu, POR, brak zasilania układu) załącza tranzystor → STOP. Utrata całej szyny VDD5: wyjścia ścieżek RUN, ale bramki AND i impuls bramki bez zasilania — brak iskry (B.1.3).
- Przetarcie przewodu kill do akumulatora: S do 17,5 V — LM2903B-Q1 (wejścia do 36 V) daje STOP; TLV1822-Q1 poza zakresem wejść (klamra miękka ≤ 0,22 mA) — wynik nieokreślony, odcina ścieżka 2 (B.1.3).
- IGN_GATE prowadzić krótko do bramki tyrystora na arkuszu 3.1; R_GK 150 Ω tuż przy tyrystorze. Masa impulsu bramki wraca do katody tyrystora — wspólny punkt masy mocy (arkusz 3.1).
- **Q3201:** Nexperia BC847x-Q: VCEO 45 V, IC 100 mA, VBE 580–700 mV przy 2 mA. Odwraca wynik komparatora dolnego na węzeł wyjścia ścieżki (KILL_EN1)
- **Q3221:** Nexperia BC847x-Q: VCEO 45 V, IC 100 mA, VBE 580–700 mV przy 2 mA. Odwraca wynik komparatora dolnego na węzeł wyjścia ścieżki (KILL_OK2)
- **R3208:** Histereza progu górnego (z wyjścia ścieżki): ok. 48 mV na KILL_IN — scripts/kill_progi.py
- **R3212:** Podciągnięcie wyjścia ścieżki do VDD3_3: 1,5 mA; narastanie ok. 50 ns → szybkość zbocza na wejściu bramki AND ≤ 20 ns/V (TI SCLS941A (SN74AHCT1G08-Q1)); utrata VDD3_3 → wyjście w stanie niskim = STOP
- **R3213:** Szeregowo do PE6 — odczyt zwrotny ścieżki 1 (ECU-SAF-021, -024)
- **R3228:** Histereza progu górnego (z wyjścia ścieżki): ok. 48 mV na KILL_IN — scripts/kill_progi.py
- **R3232:** Podciągnięcie wyjścia ścieżki do VDD3_3: 1,5 mA; narastanie ok. 50 ns → szybkość zbocza na wejściu bramki AND ≤ 20 ns/V (TI SCLS941A (SN74AHCT1G08-Q1)); utrata VDD3_3 → wyjście w stanie niskim = STOP
- **R3233:** Szeregowo do PD15 — odczyt zwrotny ścieżki 2 (ECU-SAF-021, -024)
- **U3201:** TI SNOSDC9D (TLV1822-Q1). Ścieżka 1: komparator dolny (IN1− = S, IN1+ = L) i górny (IN2− = S, IN2+ = H), oba odwracające; zasilanie VDD5 (ECU-SAF-016a)
- **U3202:** TI SLCS141M (LM2903B-Q1). Ścieżka 2: komparator dolny (IN1− = S, IN1+ = L) i górny (IN2− = S, IN2+ = H), oba odwracające; zasilanie VDD5 (ECU-SAF-016a)

### Arkusz 3.3 — Pomiary WN: kondensator i uzwojenie wzbudzające

- Masa dolnych rezystorów i C3301/C3311 — masa płytki przy procesorze (VSSA), nie GND_IGN. Łańcuchy WN przekraczają granicę stref; pięć rezystorów 1206 w szeregu daje odstęp ≥ 3,0 mm po powierzchni (ECU-IGN-027, napięcie projektowe 600 V; produkt.md 4.4.1).
- **R3301:** Łańcuch WN napięcia kondensatora (CAP_HV): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3302:** Łańcuch WN napięcia kondensatora (CAP_HV): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3303:** Łańcuch WN napięcia kondensatora (CAP_HV): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3304:** Łańcuch WN napięcia kondensatora (CAP_HV): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3305:** Łańcuch WN napięcia kondensatora (CAP_HV): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3311:** Łańcuch WN napięcia uzwojenia wzbudzającego (EXC_IN): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3312:** Łańcuch WN napięcia uzwojenia wzbudzającego (EXC_IN): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3313:** Łańcuch WN napięcia uzwojenia wzbudzającego (EXC_IN): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3314:** Łańcuch WN napięcia uzwojenia wzbudzającego (EXC_IN): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)
- **R3315:** Łańcuch WN napięcia uzwojenia wzbudzającego (EXC_IN): 5 w szeregu — przy 1500 V 300 V na rezystor (800 V roboczo), przy 600 V (napięcie projektowe ECU-IGN-027) 120 V; długość łańcucha daje odstęp WN–logika ≥ 3,0 mm po powierzchni; przy 355 V 5 mW (scripts/pomiary_wn.py)

### Arkusz 3.5 — TCI [B/C] — stopień mocy

- Q3505 — źródło do GND_IGN przy emiterze IGBT; R3501, Q3502, C3501 — masa przy dolnym końcu R3501; NT3101 (arkusz 3.1) przy dolnym końcu R3501. Ścieżka prądu cewki: J3101.3 → Q3501 → R3501 → J3101.2/4 (para skręcona do punktu masy cewki).
- R3503, R3504, D3502, Q3506, R3512, R3513, D3504 w strefie wysokiego napięcia kolektora (do 435 V): odstępy jak ECU-IGN-027. Etykieta TCI_LB → 3.5 — połączenie w obrębie arkusza.
- **R3503:** Panasonic ERJ-P08 (przeciwudarowy, 500 V, AEC-Q200). Emiter Q3506 z kolektora IGBT (dwa — napięcie i odstęp): przy iskrze (kolektor do 435 V) prąd ≤ 92 mA, ≤ 210 V na rezystor przez czas zbocza (µs); przy LVC spadek ≤ 1,4 V (scripts/tci.py)
- **R3504:** Panasonic ERJ-P08 (przeciwudarowy, 500 V, AEC-Q200). Emiter Q3506 z kolektora IGBT (dwa — napięcie i odstęp): przy iskrze (kolektor do 435 V) prąd ≤ 92 mA, ≤ 210 V na rezystor przez czas zbocza (µs); przy LVC spadek ≤ 1,4 V (scripts/tci.py)

### Arkusz 4.1 — Wejście wału — VR (MAX9926) i Hall [opcja]

- Warianty A, B i C (czujnik VR — decyzja Pawła 4.12.2026): obsadzone U4101, R4101–R4109, R4114–R4116, C4101, C4102, C4104–C4108; ścieżka Halla nieobsadzona. Opcja Hall (motocykle spoza odniesienia): R4110–R4113, C4111, D4110, D4111, Q4110; R4106 i R4101 nieobsadzone; R4110 i D4110 tylko dla czujnika z otwartym kolektorem. Obsadzenie — produkt.md 3.3.
- PCB: R4101–R4104, R4109, C4101 i C4102 symetrycznie, przewody VR jako para; C4104 tuż przy pinach 14 i 11; R4115 i C4108 tuż przy pinach 3, 6 i 7; strefa VR po przeciwnej stronie płytki niż strefa WN (produkt.md 4.4).
- **R4111:** [opcja] Dzielnik bazy 22 k / 10 k: próg 1,28–2,83 V w −40…+125 °C, w oknie ECU-SEN-002 (niski ≤ 1,0 V, wysoki ≥ 3,5 V) — scripts/wejscie_vr.py; przy ±35 V na przewodzie 1,55 mA, 56 mW. Wejście z linii VR_A — w wariancie VR nieobsadzony (linia VR do 200 V nie trafia na ścieżkę Halla)

### Arkusz 4.2 — Wejścia analogowe z wiązki

- TPS, ciśnienie, prąd akumulatora: dzielniki obsadzone we wszystkich wariantach — wejście uniwersalne dla czujników 0–5 V. Bez rezystora do masy przy złączu: przerwę przewodu wykrywa dzielnik 47 k + 10 k (wejście 0 V, poniżej zakresu 0,5–4,5 V → usterka w firmware). Czujnik wymagający obciążenia ≤ 10 kΩ — tylko wejście biegu (R4207).
- PCB: D4201–D4206 (TVS) przy złączu, przed rezystorami, z najkrótszą drogą do masy; rezystory 47 kΩ przy granicy strefy złącza; R i C dzielników tuż przy pinach procesora; ścieżki z wiązki z dala od strefy WN i VR (produkt.md 4.4).

### Arkusz 4.3 — Wejścia cyfrowe — kill, START, koło, wałek

- Kill: progi okna (15 % i 62 % VDD5) realizują obie ścieżki na arkuszu 3.2 (TLV1822-Q1 i LM2903B-Q1, decyzja Pawła 3.12.2026): 0,70–0,83 V i 2,90–3,26 V z histerezą w całym zakresie temperatur (kill_progi.py); obciążenie KILL_IN — dzielniki ścieżek po 200 kΩ.
- PCB: D4311 (i D4321) przy złączu, przed R4313, z najkrótszą drogą do masy — ładunek ESD ma iść do masy, nie w stronę tranzystora (O-077).
- Powrót masy kill, START i koła wspólny z masą HMI — pin 21 złącza (decyzja Pawła 20.12.2026, jedno złącze AMPSEAL 35). Prąd HMI ≤ 1 A na przewodzie i stykach ≤ 0,25 Ω podnosi masę przycisków o ≤ 0,25 V: zapas STOP do dolnego progu 0,39 V, RUN do górnego 0,30 V; progi ścieżki 1 (0,70–0,83 / 2,90–3,26 V) mieszczą się w wymaganiu z przesunięciem (≥ 0,46 / ≥ 2,79 V) — scripts/kill_okno.py, kill_progi.py. Poziom niski na pinie: START ≤ 0,25 V, koło ≤ 0,55 V (z R4313) wobec VIL 0,90 V.

### Arkusz 4.4 — Pomiary wewnętrzne

- PCB: RT4401 i RT4402 przy elementach, których temperaturę mierzą, z polem miedzi do nich; dzielniki tuż przy pinach procesora; Q4401 i R4404 przy wejściu zasilania.

### Arkusz 5.1 — Wyjścia PROFET — 4 × BTS7008-2EPA

- IS: RA (1,02 kΩ) + RB (180 Ω) = RSENSE 1,2 kΩ z karty; pomiar z węzła RA/RB przez RADC 4,7 kΩ i CSENSE 33 nF przy pinie ADC — maks. 2,75 V przy nasyceniu IS (PB12 to pin TT: ≤ 3,3 V). DSEL wspólny (PB0) — wybiera tylko kanał pomiaru w każdym układzie (niski: OUT2, OUT4, OUT6, OUT8; wysoki: OUT1, OUT3, OUT5, OUT7); oba kanały pracują niezależnie.
- Masa: RGND 47 Ω osobno dla każdego układu (tab. 24); RB, CSENSE, RPD, COUT i dren Q5101 do masy mocy przy złączu; GND_FW krótko i szeroko (prąd gaszenia do 30 A). C51n2 (CVS) przy pinie EP. C51n3 (CVSGND) nieobsadzony — miejsce na wynik badań EMC.
- Termika (RthJA 30,9 K/W, otoczenie 85 °C): oba kanały po 7,5 A → TJ ≤ 141 °C; domyślne przypisanie ≤ 127 °C (scripts/profet.py p. 4). Pole miedzi pod EP wg karty (2s2p); płytka 6 warstw (produkt.md 4.5).
- **C5111:** Infineon BTS7008-2EPA Rev. 1.20 tab. 24 CSENSE (przy pinie ADC): ustalenie pomiaru do ½ kodu ≤ 1,81 ms po zmianie DEN / DSEL przy C +25 % (X7R: tol. + temp.) (scripts/profet.py p. 1). Rew. F (22.12.2026): X7R 0603 zamiast C0G 0805 — koszt; filtr nie wymaga stabilności C0G
- **C5112:** Infineon BTS7008-2EPA Rev. 1.20 tab. 24 CVS — przy pinie VS (EP) układu; VS = VBAT_IN (arkusz 1.1, przed D1102)
- **C5121:** Infineon BTS7008-2EPA Rev. 1.20 tab. 24 CSENSE (przy pinie ADC): ustalenie pomiaru do ½ kodu ≤ 1,81 ms po zmianie DEN / DSEL przy C +25 % (X7R: tol. + temp.) (scripts/profet.py p. 1). Rew. F (22.12.2026): X7R 0603 zamiast C0G 0805 — koszt; filtr nie wymaga stabilności C0G
- **C5122:** Infineon BTS7008-2EPA Rev. 1.20 tab. 24 CVS — przy pinie VS (EP) układu; VS = VBAT_IN (arkusz 1.1, przed D1102)
- **C5131:** Infineon BTS7008-2EPA Rev. 1.20 tab. 24 CSENSE (przy pinie ADC): ustalenie pomiaru do ½ kodu ≤ 1,81 ms po zmianie DEN / DSEL przy C +25 % (X7R: tol. + temp.) (scripts/profet.py p. 1). Rew. F (22.12.2026): X7R 0603 zamiast C0G 0805 — koszt; filtr nie wymaga stabilności C0G
- **C5132:** Infineon BTS7008-2EPA Rev. 1.20 tab. 24 CVS — przy pinie VS (EP) układu; VS = VBAT_IN (arkusz 1.1, przed D1102)
- **C5141:** Infineon BTS7008-2EPA Rev. 1.20 tab. 24 CSENSE (przy pinie ADC): ustalenie pomiaru do ½ kodu ≤ 1,81 ms po zmianie DEN / DSEL przy C +25 % (X7R: tol. + temp.) (scripts/profet.py p. 1). Rew. F (22.12.2026): X7R 0603 zamiast C0G 0805 — koszt; filtr nie wymaga stabilności C0G
- **C5142:** Infineon BTS7008-2EPA Rev. 1.20 tab. 24 CVS — przy pinie VS (EP) układu; VS = VBAT_IN (arkusz 1.1, przed D1102)

### Arkusz 5.2 — Rozrusznik i pompa — blokady, klucz masy

- **C5204:** START_SW przy złączu (O-077, 22.12.2026: 1 µF zamiast 10 nF): ESD 8 kV / 330 pF → ≤ 5,3 V + 14,4 V < 50 V (VDS Q4301, Q5201) — dren bez przebicia; τ z R5201 20 ms; po podłączeniu akumulatora linia przekracza próg po ≤ 6,5 ms (scripts/esd_wejscia.py)
- **R5207:** Ściąganie KILL_EN1 na wejściu U5202 (ECU-SAF-016): +33 µA wobec budżetu ścieżki 1 ≤ 0,25 mA (scripts/rozrusznik.py p. 3)

### Arkusz 5.3 — Wyjście PWM lampy LED i odczyt linii

- PCB: D5301 przy złączu, R5303 przy granicy strefy złącza, R5304 i C5301 przy pinie PA3; ścieżka LAMP_OUT z dala od strefy WN i VR (produkt.md 4.4).

### Arkusz 5.4 — Przełącznik zasilania HMI

- PCB: Q5401 na polu miedzi, F5401 przy złączu; ścieżka VBAT_IN → HMI_PWR szerokości na 1 A ciągle i impuls 50 A przez kilka ms (nagrzanie ≤ 84 K).

### Arkusz 5.5 — [B/C] Wtryskiwacze — TLE9104SH

- Ciepło przy 10 000 obr/min (2T, 2 kanały): ~3,0 W (zacisk 1,8 W + przewodzenie 1,2 W) — pad przez przelotki i izolacyjną podkładkę do płyty Al pod ECU (obudowa z tworzywa, Z54): złącze ≈ 100 °C typowo, ≈ 132 °C ostrożnie; bez płyty za gorąco.
- PCB: C5501, C5502 przy pinach; pad i piny GND do pola masy z przelotkami pod pad; C5503, C5504 przy złączu; prowadzenie OUT z dala od strefy WN i od wejść VR (produkt.md 4.4).
- **C5503:** OUT1 przy złączu (karta, rys. 8-1): ESD i zaburzenia z wiązki; 8 kV × 150 pF / 22 nF ≈ 55 V — w zakresie zacisku
- **C5504:** OUT2 przy złączu — jak C5503
- **U5501:** Infineon TLE9104SH Rev. 1.31 (AEC-Q100/101, aktywny): 4 kanały low-side, VDD 4,5–5,5 V, VIO 3,0–5,5 V, wejścia ≤ VIO + 0,3 V, OUT ≤ 50 V, VDS(AZ) 50–60 V, RDS(on) ≤ 350 mΩ przy 150 °C, 3 A ciągle, IOC 1–4 A, ISCB 4,5–5,6 A, EAR 14 mJ (10⁹ cykli), EN: ściąganie 30–100 µA, RESN i IN: podciąganie 30–100 µA, IDD ≤ 10 mA, watchdog SPI 50 ms → wyjścia wyłączone, RthJC ≤ 1,25 K/W. Kanały 1 i 2 — wtryskiwacze ≥ 10 Ω (≤ 1,65 A na zimno przy 14,4 V; IOC przez SPI 3 A); kanały 3 i 4 nieużywane. Przy 10 000 obr/min 3,0 W przy L 4 mH — pad przez przelotki i podkładkę do płyty Al (Z54, Z57) (scripts/wtrysk.py p. 1–3)

### Arkusz 6.1 — Komunikacja — CAN, wybudzanie, INH

- PCB: C6101 przy pinie 10, C6102 przy pinie 3, C6103 przy pinie 5, z własną przelotką do masy; terminacja, C6105, C6106 i D6101 przy złączu; CANH/CANL jako para.
- **C6101:** NXP AH1014 Rev. 1.4 rozdz. 6.3: ok. 10 nF przy pinie BAT (filtr z R6101); 50 V ≥ 40 V (produkt.md 13.1)
- **C6103:** NXP AH1014 Rev. 1.4 rys. 32 (TJA1043): kondensator z VIO do masy, np. 47 nF; przy pinie 5. Pęknięty (zwarty) wyłącza tylko 3,3 V
- **D6101:** TI SLVSFW5D: 2 kanały, ±24 V, 2,5 pF typ. (≤ 4,2), ±25 kV, 36 V przy 16 A, piny 1 IO1, 2 IO2, 3 GND; zamiast ESD2CAN24-Q1 (stan 0 do 04.2027) — ta sama karta, piny i pole. Przy złączu; z 68 pF C0G suma < 100 pF

### Arkusz 6.2 — Komunikacja — USB z izolacją galwaniczną

- PCB: wyspa GND_USB (gniazdo, U6201, C6201–C6207) oddzielona od reszty miedzi ≥ 4 mm na wszystkich warstwach, nic pod izolatorem w poprzek bariery; U6201 przy gnieździe; D+/D− jako para 90 Ω różnicowo; kondensatory przy pinach, najmniejszy najbliżej. Obudowa gniazda do GND_USB.
- **C6203:** TI ISOUSB211-Q1 SLLSFW6B (07.2026) 8.5: ≥ 1 µF przy pinie VBUS1. Rew. C: 2,2 µF 50 V 1206 zamiast 1 µF 16 V 0603 — suma VBUS ≥ 5 µF także przy tolerancji −10 % i DC-bias (scripts/usb.py p. 3, Z61)
- **C6207:** jw. (karta zaleca 0402 — 0603 przy montażu ręcznym, tuż przy pinie)
- **J6201:** Numeracja styków wg USB Type-C Rel. 2.x (A1–A12, B1–B12; wersja 16-stykowa bez linii SuperSpeed). produkt.md 2: złącze USB-C uszczelnione albo z zaślepką IP67. Wybrane gniazdo IP67 (decyzja Pawła 21.12.2026) — obudowa bez zaślepki. Karta GCT: −30…+85 °C — ODSTĘPSTWO od SYS-ENV-004 (−40 °C) przyjęte przez Pawła 21.12.2026 (gniazdo serwisowe; zamiennik −40 °C: Same Sky UJ20-C-G-MSMT-TR-68). MSL 6 (PCN GCT): przed lutowaniem rozpływowym wygrzewanie wg karty; dwie blaszki masy na płytce środkowej

### Arkusz 7.1 — Pamięć logów i czujniki — S25FL128L, AIS2IH, KP464

- PCB: AIS2IH z dala od CDI, TLE9104 i PMIC (Z17: ≤ 100 °C w miejscu czujnika), z dala od krawędzi i otworów montażowych (naprężenia płytki); KP464 pod membraną odpowietrzającą, osłonięty od światła (> 1 lx zaburza pomiar — produkt.md 9); kondensatory przy pinach (C7104 < 10 mm).
- **C7101:** Infineon S25FL128L 002-00124 Rev. *M/*N: ok. 0,1 µF przy pinie VCC
- **C7105:** ST AIS2IH DS12421 Rev 4 rozdz. 4: 100 nF + 10 µF przy pinie 9 jako „typowa praktyka”. Opcja A (R7102 0 Ω): szyna VDD3_3 14,42 µF — ponad 1–5 µF z karty PMIC, tylko jako próba na stole (T-PWR-015 i start). Opcja B (R7102 100 Ω): filtr RC, pojemność za rezystorem jak w Z44

### Arkusz 8.1 — Złącze wiązki J8101 — TE AMPSEAL 35 (styki złocone)

- Masy (produkt.md 4.4.1): masa mocy (24, 25), masa czujników (35), wspólna masa HMI i przycisków (21) — osobne przewody; na płytce łączą się w jednym punkcie przy złączu, masa czujników prowadzona po stronie analogowej bez prądów mocy. Masa zapłonu tylko przez J3101 i NT3101.
- PCB: J8101 przy krawędzi, lewy koniec przy PROFET-ach, prawy przy strefie analogowej i VR; filtry i TVS każdej linii przy pinach (arkusze 4.x, 5.x). Kontrola przydziału (każda etykieta „→ 8” ma pin, każdy pin ma sieć): scripts/zlacze_bilans.py.

### Arkusz 9.1 — Diody serwisowe

- Znaczenie i stany diod — produkt.md 3.5; wzory RUN, ERR, IGN — firmware.md E.1 (test diod 0,5 s po starcie). Iskra możliwa tylko, gdy świecą jednocześnie IGN, ENDRV, KILL1, KILL2 i HV; IGN pokazuje polecenie procesora, nie iskrę. KILL1 i KILL2 zmieniają się razem — rozbieżność = usterka ścieżki.
- **Q9104:** onsemi BVSS138LT1G (AEC-Q101): VDS 50 V, VGS ±20 V, VGSth 0,85–1,5 V, IDSS ≤ 0,5 µA, RDSon ≤ 3,5 Ω przy 5 V; ta sama część co Q4301, Q5301. bufor KILL_EN1 (ścieżka 1); sygnał wysoki 3,2–3,4 V ≥ 2× VGSth maks.; dren ≤ 5,1 V
- **Q9105:** onsemi BVSS138LT1G (AEC-Q101): VDS 50 V, VGS ±20 V, VGSth 0,85–1,5 V, IDSS ≤ 0,5 µA, RDSon ≤ 3,5 Ω przy 5 V; ta sama część co Q4301, Q5301. bufor KILL_OK2 (ścieżka 2); sygnał wysoki 3,2–3,4 V ≥ 2× VGSth maks.; dren ≤ 5,1 V

<!-- ARKUSZE-KONIEC -->
