# Płytki „Dust ONE” — projekty KiCad

Najpierw płytka ECU; **płytka HMI ma osobny rozdział na końcu pliku**.

`DustONE-ECU/DustONE-ECU.kicad_pro` otwiera się w KiCad 7 i nowszych (u Pawła KiCad 10). Fusion: import `.kicad_pro` / `.kicad_sch` / `.kicad_pcb`. **Projekt powstaje z netlisty i BOM repozytorium** — zmiana na arkuszu schematu wymaga ponownego uruchomienia narzędzi, nie ręcznej poprawki sieci.

**Stan 1.01.2027 — jedna zmiana za zgodą Pawła („Tak, zmień płytkę”): kondensator C6103 przy transceiverze CAN (U6101 pin 5, VIO) idzie do masy zamiast do 5 V** (arkusz 6.1 rew. J, NXP AH1014 rys. 32). Na spodzie znika krótka ścieżka 5 V od C6103 do C6102, dochodzi jedna przelotka masy przy C6103; reszta płytki bez zmian. Pęknięty kondensator podałby dotąd 5 V na szynę 3,3 V, a procesor znosi 4,0 V. Wszystkie kontrole powtórzone (netlista 1516 pinów, DRC, normy ścieżek, prądy, kill switch, ciepło CDI, opisy, JLCPCB, Gerbery) — bez wad, **pliki w `produkcja/` są z tej wersji; starszy zip Gerber w koszyku JLCPCB trzeba podmienić**. Przegląd drugiego inżyniera z 31.12.2026 tej zmiany nie obejmuje.

**Stan 31.12.2026 — płytka ze zmianą zapłonu (O-081) przyjęta przez Pawła 31.12.2026, projekt znowu zamknięty. Drugi inżynier przejrzał zmianę 31.12.2026 bez uwag (bramka G2, O-057) — PŁYTKI MOŻNA ZAMAWIAĆ** z ustawieniami z tego pliku (miedź wewnętrzna 1 oz). Zmienione za zgodą Pawła (31.12.2026: „arkusze ok, zaczynaj zmieniać płytkę”) tylko cztery miejsca: strefa 400 V, okolica U4101 (czujnik wału), R3318 pod procesorem i dwa przewody CAN obok niego — opis w „Zmiana zapłonu na płytce” niżej. Kontrole na nowej wersji: netlista = schemat = płytka (1516 pinów, 0 różnic), DRC 0 niepołączonych i 0 błędów odstępu, `trasy_normy.py` 0 wad, prądy, kill switch, opisy, JLCPCB i Gerbery — bez wad.

**Wcześniej:** projekt płytki zamknięty 27.12.2026 (decyzja Pawła: „przejrzałem płytkę PCB i jest wszystko w porządku”); każda następna zmiana — najpierw za zgodą Pawła. Pliki produkcyjne pierwszy raz 27.12.2026, przegląd O-057 tego samego dnia bez uwag (Paweł i kolega po fachu) — **nie obejmuje zmian z 31.12.2026**. Po zamknięciu, za zgodą Pawła: 27.12.2026 wycięcie pod gniazdo USB (głębokość 5,03 → 4,98 mm, naroża R 0,5 mm); 29.12.2026 R4109 1 kΩ w miejscu C4103 (te same pola, arkusz 4.1 rew. E). Kontrole powtórzone 27.12.2026 na zamkniętej wersji: DRC, netlista, normy ścieżek, prądy, kill switch, opisy — bez wad. Etap 2 (ścieżki, 6 warstw) Paweł sprawdził 26.12.2026 („nie mam dalszych zastrzeżeń”), a po nim — w wersji sprawdzonej 27.12.2026 — zmienione zostały: 4 footprinty (12 elementów) i wejścia PROFET po poprawce arkusza 5.1 — nowe przypisanie 4 pinów procesora PF9, PD12, PA1 i PB9 (decyzja Pawła 26.12.2026; ścieżki do U5101 i U5104 bez zmian), ścieżki 4 sieci przy U5102 i U5103, miejsca R5120 ↔ R5121 i R5130 ↔ R5131, Q5101 o 0,4 mm, D4204 i D4206 o 0,06 mm. Rozmieszczenie (układ 3) Paweł sprawdził 24.12.2026; pod ścieżki zmienione są 304 z 536 elementów: 19 tylko obróconych, 100 przesuniętych do 3 mm, 122 o 3–10 mm, 63 dalej (głównie rezystory, kondensatory i diody; z większych Q3502, Q3505 i Q3506 bloku B/C). Układy scalone najwyżej o 2,5 mm, złącza i otwory bez zmian. W rogach przy J8101 na spodzie nie ma elementów. Netlista = schemat = płytka (1495 pinów, 0 różnic); DRC KiCad 10: 0 niepołączonych, 0 błędów odstępu, zostaje 10 zaakceptowanych nakładek obrysów (od 31.12.2026: 8, niżej).

| Cecha | Wartość |
|---|---|
| Wymiary | 80 × 112 mm, 6 warstw, 1,6 mm, miedź 1 oz na wszystkich warstwach: 35 µm na zewnątrz, ok. 30 µm wewnątrz (6 zamiast 4 — decyzja Pawła 24.12.2026, O-036) |
| **Otwory montażowe** | 5 × M3 (3,2 mm, bez metalizacji), od lewego górnego narożnika: H1 (76,2; 3,8), H2 (3,8; 100,4), H3 (76,2; 100,4) w rogach, H4 (10,7; 78,28), H5 (25,2; 50,6) wewnątrz. **Bez elementów po obu stronach: Ø 10 mm w rogach, Ø 9 mm wewnątrz** — obrys montażowy otworu, pilnuje go DRC; kółko na opisie = podkładka ISO 7089 Ø 7 mm. Części 400 V ≥ 3,0 mm od podkładki (reguła DRC). Ścieżki, przelotki i wylewki ≥ 4 mm od środka na F, In2, In3 i B |
| Elementy | 546 (wszystkie warianty A/B/C na jednej płytce), góra 199, spód 347; do 31.12.2026 było 536 |
| J8101 | krótszy bok, dół |
| J3101, J6201 (USB) | przeciwny krótszy bok — oba złącza zapłonu i główne na jednym boku wymagałyby 126 mm szerokości (76,9 + 47,0 mm) |
| **Pole styku z płytą Al** | na spodzie prostokąt **20,5 × 77,6 mm** przy lewej krawędzi (patrząc z góry), od 16,4 mm do 94 mm od boku z USB, a od 31.12.2026 także **języczek 3,8 × 10 mm** w jego górnym rogu od środka płytki (x 21,5–25,3; y 16,4–26,4) — pod diodą D3107; w polu leżą Q3103, Q3102, D3102, D3107, Q3101, U5501, U1201, U5101–U5104; bez elementów — reguła w płytce i ramka na opisie. Płyta albo żebro obudowy dotyka tylko tego pola; pozostałe elementy na spodzie mają do 2,2 mm wysokości. Podkładka izolacyjna ≥ 2,2 kV |
| Pole styku Q3501 (tylko B/C) | 9,8 × 10,4 mm na środku spodu, osobno; opis na płytce „HEATSINK CONTACT Q3501 (B/C) KEEP FREE”. Odprowadza ciepło tranzystora TCI przez płytkę do żebra obudowy; w ECU A Q3501 nie jest obsadzony i żebro nie jest potrzebne. Miedź COIL_OUT na spodzie przykrywa całe pole styku; do tranzystora prowadzą 42 przelotki |
| Lutowanie złączy | na spodzie 3 mm bez elementów wokół pinów J8101 i J3101 (reguła w płytce) |
| Zabezpieczenia linii | TVS i kondensatory ESD w pierwszym rzędzie za J8101, na górze, każdy przy swoim pinie; za nimi diody gaszące wyjść |
| Strefa WN | lewa i górna część (pas mocy i kondensatory); odstęp ≥ 3,0 mm w regułach DRC; warstwy wewnętrzne puste, z jednym wyjątkiem od 31.12.2026: pole EXC_IN na In2 i In3 (dodatek Claude, przyjęty przez Pawła 31.12.2026) |
| Bariera USB | pod U6202 8 mm bez miedzi na wszystkich warstwach (pola HV, 8,1 mm); strona laptopa do reszty ≥ 4 mm — reguła DRC |
| Części B/C pod kondensatorami wersji A | pod C3101: Q3501, Q3505; pod C3102: R3501, R3502, R3505, R3510, C3501, D3503 — nigdy nie są obsadzone razem; osiem zamierzonych nakładek obrysów w DRC (dwóch dawnych, D3103–D3104 i C3103–R3103, od 31.12.2026 już nie ma); oszczędza ok. 290 mm² (ok. 4 mm długości płytki) |

## Ścieżki (etap 2)

Pierwsze prowadzenie (rano 24.12.2026) Paweł odrzucił: przewężenia, ścieżki mijające środek pola, za blisko otworów i pól lutowniczych, nieregularne pola miedzi, elementy na spodzie w rogach przy J8101. **Wszystkie warstwy narysowane od nowa według reguł niżej.**

| Warstwa | Użycie |
|---|---|
| F.Cu | elementy, pola VBAT_IN, OUT3, OUT4, zapłon 400 V, krótkie sygnały, wylewka GND |
| In1.GND | ciągła masa (osobno GND_USB); bez ścieżek |
| In2.PWR | sygnały głównie **pionowo**; pola OUT2, OUT7, OUT8, korytarze wtryskiwaczy; w strefie 400 V tylko EXC_IN |
| In3.SIG | sygnały głównie **poziomo**; pola OUT5, OUT6, korytarze VBAT_IN, VBAT_F i wtryskiwaczy; w strefie 400 V tylko EXC_IN |
| In4.GND | ciągła masa (osobno GND_USB); bez ścieżek |
| B.Cu | elementy, pola VBAT_IN, OUT1, zapłon 400 V, krótkie sygnały, wylewka GND |

**Reguły.** Pilnują ich `trasy_normy.py` i DRC KiCad. Wartości z IPC-2221B odczytane z opracowań (źródła pod tabelą) — **pełnego tekstu normy Claude nie miał**.

| Reguła | Wartość | Skąd |
|---|---|---|
| Szerokość ścieżki | jedna na całym odcinku między polami, od środka pola do środka pola | uwaga Pawła |
| Ścieżki tej samej sieci | jedna, nie dwie obok siebie (odstęp < 0,15 mm) ani jedna na drugiej; DRC tego nie zgłasza | uwaga Pawła 25.12.2026 |
| Wejście w pole i przelotkę | po prostej przez ich środek (najwyżej 0,10 mm obok środka pola, 0,08 mm obok środka przelotki); ścieżka nie przechodzi po brzegu własnego pola | uwaga Pawła 26.12.2026; wartości zaakceptowane 26.12.2026 |
| Koniec ścieżki | w środku pola lutowniczego albo przelotki; w polu miedzi bez pola lutowniczego i przelotki po drodze — cały koniec ≥ 0,40 mm od brzegu pola; ścieżka wchodzi w pole miedzi przez bok, nie przez naroże | uwaga Pawła 26.12.2026; wartość 0,40 mm — dodatek Claude, podany Pawłowi 26.12.2026, bez uwag przy zamknięciu projektu 27.12.2026 |
| Rozgałęzienie | w środku pola albo przelotki, a w wolnym miejscu ≥ 0,20 mm od ich brzegu; ścieżki jednej sieci się nie krzyżują; sąsiednie piny łączy prosta | uwaga Pawła 26.12.2026; wartość zaakceptowana 26.12.2026 |
| Masa na F i B | łączy ją wylewka; ścieżka GND tylko do pola poza wylewką albo między dwiema jej częściami | uwaga Pawła 26.12.2026 |
| Kierunki | tylko 0, 45 i 90°, bez kątów ostrych | dobra praktyka |
| Sygnały | 0,15 mm, odstęp 0,15 mm; ścieżki kill switcha 0,20 mm od wszystkiego | tab. 6-1 IPC-2221B: 0,05–0,13 mm do 30 V pod maską |
| KILL_IN | 0,40 mm od każdej innej ścieżki poza GND i własnym obwodem | zwarcie z KILL_EN1 albo KILL_OK2 odbiera STOP obu ścieżkom (niżej) |
| Zasilanie VDD3_3, VDD5, VDDA | 0,3 mm; 0,15 mm tylko do opornika podciągającego albo diody | granica 300 mA na szynę (`scripts/bilans_szyn.py`); 0,3 mm wystarcza na ok. 0,5 A przy przyroście 10 K |
| Ścieżka od obcego pola lutowniczego | ≥ 0,20 mm (U7102: 0,15 mm, raster 0,5 mm) | uwaga Pawła: maska nad ścieżką poza zasięgiem grotu |
| Przelotka od obcego pola | ≥ 0,15 mm, zakryta maską | mostek maski co najmniej ok. 0,1 mm |
| Przelotka na polu lutowniczym | nigdy; wyjątek: przelotki cieplne pod układami mocy i 4 przelotki masy w dużym polu Q5101 | cyna ucieka w otwór |
| Masa elementów mocy, kondensatorów zasilania i diod ESD | opór do płaszczyzny ≤ 3–20 mΩ, prąd jednej przelotki ≤ 2,5 A, poza krótkim impulsem w D1101 (`prady.py`, tabela `MASA`) | DRC nie widzi pola masy wiszącego na jednej przelotce |
| Przelotka sygnałowa | 0,5/0,2 mm | najmniejsze pole = otwór + 2 × 0,05 + 0,2 mm (poziom C) |
| Przelotka ścieżek od 0,35 mm i pól mocy | 0,6/0,3 mm | jak wyżej |
| Otwory M3 | miedź ≥ 4,0 mm od środka na F, In2, In3 i B | podkładka Ø 7 mm + 0,5 mm |
| Kołki J8101 i J3101 | miedź ≥ 0,5 mm od otworu | tolerancja wiercenia |
| Pola miedzi | prostokąt albo korytarz stałej szerokości, załamania 45°. **Wyjątek: EXC_IN na In2 i In3** — szerokość 1,3–3,7 mm i załamania 90° („Zmiana zapłonu na płytce”) | uwaga Pawła; wyjątek przyjęty przez Pawła 31.12.2026 |
| Pole lutownicze na polu miedzi | w całości (≥ 97,5 % powierzchni) albo wcale — wtedy łączy je ścieżka; także piny przewlekane (J8101, J3101); wyjątek U7102 | uwagi Pawła 25 i 26.12.2026 |
| Miedź na spodzie pod tranzystorami 400 V (Q3101, Q3102, Q3103, Q3501) | pod całym polem cieplnym i na całym polu styku Q3501 | uwaga Pawła 25.12.2026; pod nimi nie ma płaszczyzn masy, które rozprowadziłyby ciepło |
| Odstęp 400 V | ≥ 3,0 mm od wszystkiego; **między dwoma polami tego samego elementu tyle, ile daje obudowa: 1,8–2,4 mm** (D3101, D3103, D3104, C3103, C3111, Q3101, Q3102, Q3501) — pole miedzi sięga tam do krawędzi pola lutowniczego i nie zmniejsza tego odstępu; w łańcuchach rezystorów ≥ 1,8 mm; **tak samo ≥ 1,8 mm między sąsiednimi węzłami ogranicznika (CAP_HV–LIM_T1–LIM_T2–LIM_G) i tłumika (EXC_IN–DAMP_1–DAMP_2)**, między którymi stoi jedna dioda TVS albo jeden rezystor (31.12.2026, dodatek Claude, przyjęty przez Pawła tego samego dnia) | ECU-IGN-027, osobna reguła DRC na każdy element; zaakceptowane przez Pawła 25.12.2026 |

Źródła: [pole przelotki](https://resources.pcb.cadence.com/blog/2023-pcb-minimum-annular-ring-formula-and-guidelines), [pola i ścieżki](https://resources.altium.com/p/pcb-size-and-pad-size-guidelines), [odstępy](https://www.ema-eda.com/ema-resources/blog/pcb-clearance-and-creepage-distance-table/), [mostek maski](https://www.eurocircuits.com/pcb-assembly-guidelines-solder-escape-wick/), [ścieżka przy polu](https://resources.altium.com/p/dfm-your-pcb-layout).

**Zwężenia, których nie da się uniknąć:** OUT5–OUT8 i INJ między pinami pierwszego rzędu J8101 — 0,85 mm (między otworami jest 2 mm), wyjścia OUT prowadzone tam na dwóch warstwach; połączenie kondensatora 400 V między diodą D3103 a otworem H5 — 1,7 mm (z dołu 3,0 mm od podkładki śruby) i obok R3107–D3104 — 1,85 mm na odcinku 5 mm; dolny odcinek masy zapłonu — 1,15 mm; EXC_IN w środku płytki — 1,3–1,5 mm na dwóch warstwach naraz (3,0 mm od przelotek Q3102, D3102 i masy zapłonu).

**Podział pracy.** Ręcznie w `miedz.py` (95 sieci, z tego 53 w całości): tor 400 V i masa zapłonu, bramki tyrystora i IGBT, wejście 12 V, wyjścia PROFET do złącza i ich diody gaszące, zasilanie HMI, przekaźnik rozrusznika z gaszeniem cewki, wtryskiwacze, przetwornica VDD6, kwarce, USB od gniazda do izolatora, pomiary wysokiego napięcia. Z programu `trasy.cpp`: pozostałe sygnały, także logika kill switcha, CAN i czujnik wału — po prowadzeniu sprawdzone sieć po sieci (długość, sąsiedzi, przelotki), a złe miejsca poprawione ręcznie. Wejścia tych ścieżek w pola i przelotki prostuje `srodki.cpp`.

**Wynik:** 8,8 m ścieżek (1,1 m ręcznie), z tego 6,9 m o szerokości 0,15 mm; 1395 przelotek, wszystkie na wylot. DRC: 0 niepołączonych, 0 błędów odstępu. `trasy_normy.py`: 0 wad. Obie płaszczyzny masy ciągłe; GND i GND_IGN łączą się tylko w NT3101, GND_USB z niczym. Najdłuższe sygnały: SPI2 do U5501 (tylko B/C) 138–160 mm, reset PMIC_NRES 133 mm (5 pól w różnych częściach płytki; najkrótsza możliwa sieć 116 mm), WHEEL_SW 106 mm.

**Zwarcia ścieżek kill switcha** (`kill_zwarcia.py`, z logiki arkuszy 3.2 i 4.3; analiza, bez próby na sprzęcie): z sieci leżących bliżej niż 0,6 mm sprawdzonych jest 30 par. Niebezpieczne są dwie: **KILL_IN–KILL_EN1 i KILL_IN–KILL_OK2** — przy wciśniętym STOP na KILL_IN zostaje ok. 1,0 V i nie odcina żadna ścieżka. Dlatego KILL_IN ma ≥ 0,40 mm do tych sieci, a większość drogi biegnie z dala od innych ścieżek. W każdej innej parze po zwarciu i wciśnięciu STOP odcina co najmniej jedna ścieżka. Dwie usterki naraz to osobny przypadek: przy zwarciu KILL_IN–KILL_A2 (0,17 mm przy R3230) późniejsza przerwa przewodu nie zatrzyma silnika, a samego zwarcia w czasie jazdy nie widać. Prowadzenie na płytce zmniejsza ryzyko, ale go nie usuwa — mostek cyny przy montażu wykrywa próba STOP każdej ścieżki osobno.

**Obwody dużego prądu** (`prady.py`: opór z rzeczywistego kształtu miedzi, 80 °C, od układu do złącza; warstwy wewnętrzne 30 µm — tyle zostaje w JLCPCB z miedzi 1 oz):

| Obwód | Opór | Spadek i straty przy 7,5 A |
|---|---|---|
| OUT1 | 4,2 mΩ | 31 mV, 0,23 W |
| OUT2 | 7,5 mΩ | 56 mV, 0,42 W |
| OUT3 | 2,7 mΩ | 21 mV, 0,15 W |
| OUT4 | 4,9 mΩ | 37 mV, 0,28 W |
| OUT5 | 9,8 mΩ | 73 mV, 0,55 W |
| OUT6 | 12,5 mΩ | 94 mV, 0,70 W |
| OUT7 | 8,2 mΩ | 62 mV, 0,46 W |
| OUT8 | 10,1 mΩ | 76 mV, 0,57 W |
| VBAT_IN | 0,77 mΩ | 23 mV, 0,55 W przy 30 A |

Przy 30 A łącznie (3,75 A na kanał) miedź wydziela 1,4 W i grzeje płytkę najwyżej o ok. 25 K bez płyty Al i bez ciepła samych układów — uproszczony model, do potwierdzenia pomiarem na prototypie.

**Pozostałe obwody z prądem** (`prady.py`, granice w tabeli `OB`): zasilanie HMI 49 mΩ (granica 60), powrót cewki rozrusznika 30 mΩ (40), gaszenie cewki rozrusznika 49 mΩ (80), wtryskiwacze 61 i 55 mΩ (80), diody gaszące OUT 2–26 mΩ (40), zasilanie ECU od F1101 do PMIC 27 mΩ (70), prąd cewki TCI w B/C przy 10 A: złącze – Q3501 5 mΩ (10), Q3501 – R3501 2 mΩ (5), R3501 – złącze 18 mΩ (20), uzwojenie od złącza do D3102 (EXC_IN) 9,6 mΩ (10), dalej uzwojenie, kondensator i cewka 1–13 mΩ (10–20).

**Odsprzęganie** (`trasy_przeglad.py`, droga po miedzi od pinu do kondensatora): najdłuższa przy procesorze 9,6 mm (pin 75, C2106 stoi 1,1 mm obok, ale między nimi biegnie USB), przy pamięci U7101 14,7 mm, VSOUT1 14,5 mm, przy izolatorze USB 14,3 mm, przy U5202 14,2 mm. **Słabsze niż w pierwszym prowadzeniu** — cena za ścieżki bez przewężeń; pod wszystkimi leży ciągła masa. Do oceny przy przeglądzie O-057.

**Czułe sygnały obok zakłócających:** najdłużej KILL_SW obok SPI2_MISO, 23 mm na In2 — SPI2 pracuje tylko w B/C, a KILL_SW ma filtr na wejściu. EXC_V_SENSE obok USB_DET 10 mm na In2 — USB_DET zmienia stan tylko przy wpięciu laptopa (zaakceptowane przez Pawła 26.12.2026). Pozostałe najwyżej 8 mm. Czujnik wału VR nie biegnie obok żadnego sygnału przełączanego; reset nie biegnie obok wejść z wiązki.

**Miedź wewnętrzna musi być 1 oz.** JLCPCB domyślnie daje 0,5 oz (15 µm); wtedy `prady.py --wewn 15.2` przekracza granice: zasilanie HMI 94 mΩ (60), powrót cewki rozrusznika 45 (40), wtryskiwacze 117 i 106 (80), uzwojenie wzbudzające 19 (10).

## Zmiana zapłonu na płytce (O-081, 31.12.2026)

Arkusze 3.1 rew. T, 3.3 rew. F i 4.1 rew. F. Doszło 10 elementów, przestawionych jest 15, wartość albo typ zmieniło 6 (C3101, C3102, D3102, R3104–R3106); reszta elementów stoi tam, gdzie stała. **Dodatki Claude przyjęte przez Pawła 31.12.2026** („dodatki są ok”): przewód uzwojenia na In2 i In3, języczek pola styku pod D3107, 1,8 mm między sąsiednimi węzłami ogranicznika i tłumika, przestawione elementy z tabeli niżej.

| Miejsce | Co się zmieniło |
|---|---|
| D3102 | w szereg z uzwojeniem, w tym samym miejscu. Prąd z J3101.1 idzie do niej **środkiem płytki, na In2 i In3 równolegle** (EXC_IN). Dzięki temu miedź EXC_HOT na spodzie zostaje w całości pod Q3103 i Q3102, zgodnie z uwagą Pawła z 25.12.2026 |
| D3107 | nowa, na górze między Q3103 a C3101; ciepło idzie 16 przelotkami do języczka pola styku |
| Tłumik R3122, R3123, C3111 | na spodzie przy złączu zapłonu, w jednej linii |
| Gasik C3103, R3103 | z góry na spód, żeby zrobić miejsce dla D3107 |
| Ogranicznik D3103, D3104, R3107, R3108 | w jednej linii na górze przy Q3102, R3107 i R3108 przeniesione ze spodu |
| Pomiar napięć | R3301–R3305 przesunięte o 1 mm; D3106 o 20 mm, do nowego miejsca ogranicznika; pomiar uzwojenia (R3311–R3315) bierze się teraz sprzed diody |
| R3318 | na górze pod procesorem; obok przesunięte przelotki i ścieżki CAN_EN, CAN_RXD, CAN_TXD, NTC_CDI i krótki odcinek VDD5 |
| U4101 | dzielnik progu R4114–R4116 z C4108 tuż przy pinach 3, 6 i 7, C4107 nad nimi; R4101 i R4102 na górze obok C4106, R4105 (stałe obciążenie VDD5) 5 mm dalej. **Rogi na spodzie przy J8101 zostają puste** |
| Napis „HIGH VOLTAGE 400 V” na spodzie | 1,6 mm w bok, bo wszedł pod niego R3103 |

**Zwężenie pola EXC_IN (pytanie Pawła 31.12.2026, przyjęte):** na In2 i In3 pole ma 1,5 mm na odcinku pionowym i 1,3 mm na poziomym przy D3102. Szerzej się nie da: z obu stron stoją przelotki EXC_HOT i GND_IGN, odstęp 3,00–3,06 mm. Płynie tędy tylko prąd uzwojenia, które samo go ogranicza (Beta 1,67 A, granica 2,2 A w szczycie = 1,38 A skutecznie); impuls iskry idzie inną drogą. Całe pole 9,6 mΩ (`prady.py`), strata 18 mW; przyrost 1,4 K z modelu płytki w nieruchomym powietrzu, 3,6 K według IPC-2221. Przy 2,2 A bez przerwy 3,4 K i 10,4 K.

**Ciepło bloku CDI** (`cieplo_cdi.py`: z rzeczywistych pól, przelotek i pól lutowniczych; model, nie pomiar — potwierdzi go próba cieplna prototypu, Z54). Opór złącze → płyta Al z podkładką 1 mm, 3 W/mK:

| | D3102 | D3107 | Q3103 | Q3102 |
|---|---|---|---|---|
| granica (Z54) | 33 K/W | 35 K/W | 20 K/W | 20 K/W |
| wynik (2/3 ciepła diody przez katodę) | 27 | 33 | 11 | 16 |
| podkładka 0,5 mm | 25 | 31 | 9 | 14 |

D3107 ma najmniejszy zapas. Gdyby połowa jej ciepła szła przez anodę, byłoby 37 K/W — złącze ok. 145 °C wobec granicy 155 °C.

## Wysokości elementów

Z modeli 3D wpisanych w płytkę (`modele3d.py --wysokosci`); od powierzchni płytki, na której element leży.

| Strona | Element | Wysokość [mm] | Uwagi |
|---|---|---|---|
| góra | **J3101** (Molex MX150L) | **32,1** — kołnierz; korpus za kołnierzem 21,6 | najwyższy element; oś złącza 17,07 mm nad płytką. Wysokość kołnierza odczytana ze skali rysunku, ± ok. 0,3 mm |
| góra | **J8101** (TE AMPSEAL) | **27,8** — kołnierz; osłona styków 23,4, z ząbkami klucza ok. 25,4 | **kołnierz schodzi 4,3 mm poniżej wierzchu płytki, czyli 2,7 mm pod jej spód.** Wysokości kołnierza ze skali rysunku, ± ok. 0,3 mm |
| góra | C3101, C3102 (wersja A) | 22,0 | pod nimi miejsca Q3501 (4,4) i R3501 (2,4) dla B/C |
| góra | L1201, BT1301 z ogniwem | 5,4 | przy BT1301 zostawić miejsce na wymianę ogniwa |
| góra | Q3101–Q3103, J2101 | 4,4 | J2101 bez wtyczki programatora |
| góra | F1101, F5401 | 3,2 | |
| góra | pozostałe | ≤ 2,65 | najwyższe: U6202 2,65, D3102 i D3107 2,62, U5501 2,6 (B/C), kondensatory 1210 2,5 |
| góra | J6201 (USB) | 2,2 | uszczelka schodzi 1,5 mm poniżej wierzchu płytki — mieści się w jej grubości |
| spód | U7101, C3103 | 2,2 | najwyższe elementy spodu (C3103 od 31.12.2026: 2,0 ± 0,2); pozostałe ≤ 1,75 |
| spód | wyprowadzenia J8101, J3101, C3101, C3102 | 1,4–2,4 | J8101 3,0–4,0 mm i J3101 3,3 mm od wierzchu płytki, bez przycinania; kondensatory — do przycięcia |

Modele obudów, których nie ma w bibliotece KiCad, są własne, uproszczone, z wymiarów producentów (`DustONE-ECU/3d/*.step`) — do wysokości i obudowy, nie do detali. Plików CAD producentów nie dołączamy: są ich własnością, a repozytorium jest publiczne. NT3101 to zwora z miedzi, bez części.

## Obsadzenie wariantów w KiCad

Czerwony X na symbolu = „Do not populate”: **element nieobsadzony w ECU A**. Pole i ścieżki na płytce zostają (jedna płytka dla A, B i C). Pole „Warianty” (symbol i footprint): `A B C`, `tylko A`, `tylko B/C`, `opcja - puste`. Źródło: `schemat/dane/bom.py`, tak jak w BOM. Stan 31.12.2026: 457 obsadzonych w A (z tego 67 tylko w A), 68 tylko B/C, 21 opcji pustych we wszystkich wariantach. Pliki montażowe (etap 3) osobno dla każdego wariantu.

## Zasady rozmieszczenia

1. Elementy na siatce 0,5 mm, bierne 0603 w rzędach co 2 mm, zgrupowane według arkusza.
2. Kondensatory odsprzęgające przy swoich pinach (kontrola: `ocena.py`).
3. Wysokie, ciężkie i diody serwisowe — na górze; na spodzie tylko niskie.
4. F1101 (PTC) i U7102 (akcelerometr) z dala od pasa ciepła.
5. Kondensatory ceramiczne możliwie daleko od śrub: Murata zaleca ok. 10 mm, na tej płytce niewykonalne przy wszystkich otworach — najbliższe (brzeg pola lutowniczego od środka otworu): H1 C6201 6,6 mm, H2 C5113 5,8 mm, H3 C4105 i C4111 5,6 mm, H4 C5501 i C5133 4,9 mm, H5 C3110 5,5 mm. Płytkę przykręcać do równych, współpłaszczyznowych słupków.

6. **Opisy na sitodruku:** nigdy na polach lutowniczych, liniach ani na innym opisie; bliżej własnego elementu niż obcego. Wyjątek z braku miejsca: F1101 i F5401 mają opis pod bezpiecznikiem, między polami (po wlutowaniu zasłonięty). Rezystory, kondensatory i małe tranzystory mają oznaczenia tylko na warstwie montażowej.
7. **Logo DustWorx** na sitodruku spodu, 15 × 9,6 mm, pod gniazdem USB; obok „Dust ONE ECU” i rewizja. Najcieńsza linia 0,33 mm, najmniejsza przerwa (między „s” i „t”) 0,1 mm. Bez znaku ®: przy tej wielkości miałby linie 0,07 mm.

## Pliki produkcyjne i zamówienie w JLCPCB (etap 3, 27.12.2026; od nowa 31.12.2026)

Producent: **JLCPCB (decyzja Pawła 27.12.2026)**. Pliki w `produkcja/`, tworzy je `produkcja.py`:

| Plik | Do czego |
|---|---|
| `DustONE-ECU-gerber.zip` | **ten plik wgrać do JLCPCB** — Gerber 13 warstw i dwa pliki wierceń |
| `montaz-A.csv`, `-B.csv`, `-C.csv` | elementy obsadzone w wariancie: położenie, strona, kąt, wartość, numer producenta (A 456, B i C po 457 szt.; ogniwo CR2032 osobno). **U2101 to STM32G474VET3 we wszystkich wariantach (decyzja Pawła 1.01.2027)** — na listach montażowych; w plikach KiCad ukryty opis U2101 zostaje „STM32G483VET6” (wycofany) do następnej zmiany płytki, bo piny i pola są te same, a płytka jest zamknięta. Pozostałe numery w plikach KiCad są zgodne z listami |
| `montaz-A-gora.pdf`, `-spod.pdf`, `montaz-BC-…` | rysunki montażowe 2:1 na A4; przekreślone = nieobsadzone; spód widziany od spodu |
| `DustONE-ECU.step` | model 3D płytki z elementami, do obudowy (kondensatory A i części B/C pod nimi są w nim naraz) |

**Ustawienia zamówienia** (nazwy pól mogą się na stronie nieco różnić):

| Pole | Wartość | Dlaczego |
|---|---|---|
| Layers / wymiary / grubość | 6 / 80 × 112 mm / 1,6 mm | — |
| **Inner copper weight** | **1 oz** — domyślne jest 0,5 oz | przy 0,5 oz ścieżki prądowe za cienkie (wyżej) |
| Outer copper weight | 1 oz | — |
| Kolejność warstw | F.Cu (`gtl`), In1 GND (`g1`), In2 (`g2`), In3 (`g3`), In4 GND (`g4`), B.Cu (`gbl`) | — |
| **Specify Stackup → Layer Stackup** | **Yes → JLC061611-7628** (decyzja Pawła 31.12.2026), bez kontroli impedancji | standardowy układ JLCPCB dla miedzi wewnętrznej 1 oz; F – masa In1 0,203 mm, In1 – In2 0,25 mm, In2 – In3 0,51 mm, tak samo od spodu. Do 31.12.2026 błędnie wpisany JLC06161H-3313 — jest tylko z miedzią wewnętrzną 0,5 oz |
| Materiał | **FR4 TG155** (decyzja Pawła 31.12.2026); na stronie domyślny jest TG135 — zmienić | pod D3107 laminat ma w najgorszym policzonym przypadku 115–120 °C (`scripts/blok_cdi.py` p. 7, RθJL 13 K/W); TG155 wystarcza do ok. 130 °C, TG135 tylko do ok. 110–115 °C |
| Surface finish | ENIG | równe pola pod LQFP100 i USB |
| Via covering | wypełnione żywicą i zamknięte miedzią (epoxy filled & capped) | 266 przelotek leży w polach lutowniczych — cyna by w nie wpłynęła |
| Min via hole size | 0,2 mm (u nas otwór 0,2 mm, pole 0,5 mm); domyślne jest 0,3 mm | **zostaje 0,2 mm (decyzja Pawła 31.12.2026)** mimo dopłaty 34,78 USD za 5 płytek (z testem Kelvina, który strona dolicza); otwór 0,3 mm w tym samym polu dawałby pierścień 0,10 mm zamiast 0,15 mm, mniej niż nasza reguła z IPC-2221 |
| **Board outline tolerance** | **±0,1 mm (precision)** | gniazdo USB ma 0,15 mm luzu z tyłu; zostaje mimo dopłaty 8,64 USD (decyzja Pawła 31.12.2026) |
| Solder mask / silkscreen | zielona / biały, **sitodruk dokładny (high-precision)** | linie 0,10–0,12 mm, opisy 0,7–0,8 mm |
| Electrical test | wszystkie płytki | — |
| Confirm production file | tak | obejrzeć wycięcie USB i kolejność warstw przed produkcją |
| Uwaga do zamówienia | `USB cutout on top edge: inner corner radius max 0.5 mm, please use 1.0 mm or smaller router bit. Inner copper must be 1 oz, stackup JLC061611-7628, FR4 TG155.` | większy frez zostawia w narożach materiał, w który wejdzie gniazdo |

**Sprawdzenie z możliwościami JLCPCB** (jlcpcb.com, odczyt 27.12.2026; `jlcpcb.py`, DRC): ścieżka i odstęp 0,15 mm (granica 0,09), przelotka 0,5/0,2 mm, otwór przelotki – miedź 0,30 mm (0,20), otwór pola – miedź 0,65 mm (0,28), otwór – otwór 0,275 mm (0,20), pierścień otworów pól ≥ 0,15 mm (0,15), miedź – krawędź ≥ 0,20 mm (0,20), mostek maski ≥ 0,10 mm (0,10) — 0 wad. Miedź 400 V nie leży nad obcą miedzią przez cienką izolację 0,1 mm: najbliżej 1,7 mm w bok; EXC_IN na In2 i In3 ma do miedzi zewnętrznej ok. 0,45 mm laminatu (1,3 kV/mm przy 600 V). **Poniżej zalecenia JLCPCB:** 21 opisów ma wysokość 0,7 mm (D5151–D5158, U3242, U3403, U3405 i opisy diod serwisowych), zalecane jest 0,8 mm — mogą wyjść mniej ostre, płytce to nie szkodzi.

**Układ warstw 7628 zamiast 3313 (31.12.2026):** masa jest 0,2 mm od warstw zewnętrznych, nie 0,1 mm. Szacunek (wzór na linię nad masą): najdłuższa droga do kondensatora, U7101 14,7 mm, ma 5,2 nH zamiast 3,4 nH — przy czterech wyjściach pamięci przełączanych w 2 ns to spadek ok. 0,26 V, zostaje ok. 3,0 V wobec wymaganych 2,7 V. Sygnały na In2 i In3 mają lepiej: 0,25 mm do masy zamiast 0,55 mm i 0,51 mm między sobą zamiast 0,11 mm.

**Sprawdzenie plików bez KiCad** (`gerber_spr.py` czyta zip od nowa i odtwarza miedź): 1538 pól w 321 sieciach — 0 przerw, 0 zwarć (GND i GND_IGN łączy tylko NT3101); 1453 otwory zgodne co do miejsca i średnicy; maska odsłania każde pole lutownicze; obrys zamknięty. Program sprawdzony na trzech celowo zepsutych paczkach (brak otworu, zwarcie, brak ścieżki) — wykrył każdą. Od 2.01.2027 porównuje też miedź każdego pliku z warstwą płytki, bo zamiany warstw wewnętrznych miejscami samo sprawdzenie połączeń nie widzi; paczka ECU: 100 % zgodności.

Gdyby montaż maszynowy zlecać w JLCPCB, kąty elementów trzeba obejrzeć w ich podglądzie: ich biblioteka liczy obrót niektórych obudów inaczej niż KiCad.

## Otwarte przy płytce

- **O-057:** przegląd przed zamówieniem wykonany 27.12.2026, na razie bez uwag (Paweł i kolega po fachu).
- **O-081:** schemat sprawdzony przez Pawła 31.12.2026, płytka zmieniona i sprawdzona programami; płytka i dodatki Claude przyjęte przez Pawła 31.12.2026 (wyżej w „Zmiana zapłonu na płytce”). Przegląd zmiany przez drugiego inżyniera 31.12.2026 bez uwag — można zamawiać.
- **U4101 (MAX9926) sprawdzamy dopiero w ECU** (decyzja Pawła 27.12.2026, bez płytki testowej). Piny 15 i 16 potwierdzone kartą Rev 5 (Z41): 16 = IN1+ = VR_A, 15 = IN1− = VR_B, a kanał 2 odwrotnie. Zostaje próba zakłóceń od iskry na prototypie (Z48) — jej wynik nie zmienia płytki.
- **O-078:** gniazdo USB4720 na płytce 1,6 mm zostaje (GCT nie odpowiedziało, temat na razie zamknięty 27.12.2026); próba wyrwania wtyku na prototypie.
- J8101: siatka otworów **zgodna z rysunkiem TE 776163 rev. K1, arkusz 2** (sprawdzone 23.12.2026): styki 35 × Ø 1,75 ± 0,1 co 4 mm, rzędy co 4 mm, środkowy przesunięty o 2 mm, kołki Ø 2,85 ± 0,08 co 57 mm i 0,5 mm od rzędu środkowego, krawędź płytki 9,5 mm od rzędu środkowego.

## Narzędzia (`narzedzia/`)

Kolejność: `biblioteka.py` (footprinty z kart producentów) → `schemat.py` (schemat połączeń KiCad) → `eksport.py` + `sa.cpp` (rozmieszczenie) → `buduj.py` (płytka, klasy sieci, reguły) → `sprawdz.py --drc` (netlista repozytorium = schemat = płytka, DRC; od 31.12.2026 działa także z KiCad 10). Ręczne ustawienia dużych elementów, strefy i przywiązania kondensatorów do pinów: `uklad.py`; wynik rozmieszczenia: `uklad_v2.txt`; podgląd z kolorami bloków: `rysuj.py`. **Zmiana samego rozmieszczenia w istniejącej płytce:** `przestaw.py --wypelnij` — przenosi `uklad_v2.txt` do pliku `.kicad_pcb` jako tekst (format KiCad 7 bez zmian) i przelicza wypełnienie mas; działa z KiCad 10. **Zmiana sieci, wartości albo nowe elementy z arkusza:** najpierw `schemat.py`, potem `przestaw.py --siec --wypelnij` — wpisuje do istniejącej płytki nowe sieci, elementy, wartości, numery i warianty z netlisty i BOM. **Po każdym przestawieniu elementów: `opisy.py`** — szuka miejsc dla opisów i zapisuje je w `opisy.txt` i w płytce; `opisy.py --sprawdz` tylko kontroluje. **Ścieżki:** Python KiCad = P, Python z numpy, scipy i PIL (np. z FreeCAD) = F.

1. `P trasy.py --wypelnij` wpisuje do płytki miedź ręczną (`miedz.py`) i ścieżki programu (`trasy.txt`), potem wypełnia strefy. Wolne końce ręcznych linii na warstwach wewnętrznych skraca do miejsca, w którym dołączył się program.
2. `P trasy_dane.py dane.json` odczytuje geometrię płytki (do prowadzenia od nowa: płytka z pustym `trasy.txt`).
3. `trasy_wyjscia.py` i `trasy_wejscie.py` ustalają krótkie wyjścia spod gęstych układów i zapisują zadanie dla programu; pola GND, które muszą mieć własną przelotkę, podaje zmienna `MASA`.
4. `bash trasy_runda.sh KATALOG <stan albo -> <ziarno>` uruchamia program (`trasy.cpp`): do 4 rund wypychania, aż „brakuje 0”, potem skracanie. `OBJMAX` ogranicza długość ścieżek, `OBJSIECI` i `OBJMAX2` ostrzej: reset, wejścia z wiązki i pomiary. Po zmianie miedzi ręcznej stan przenosi `trasy_stan.py przenies`.
5. `F trasy_stan.py scal …` łączy wynik z wyjściami w `trasy.txt`; `F trasy_szycie.py` dodaje przelotki łączące obie płaszczyzny masy; potem znowu krok 1.
6. `F srodki.py dane.json <srodki.exe> <rundy>` układa od nowa te ścieżki programu, które mijają środek własnego pola lub przelotki, krzyżują się same ze sobą, rozgałęziają się tuż przy polu albo mają drobne uskoki; zapisuje `trasy.txt`. Droga poza polami zostaje w miarę możliwości stara. Liczy `srodki.cpp`; polecenie kompilacji w nagłówku pliku. GND i ręcznej miedzi nie zmienia. Potem znowu krok 1 i sprawdzenie, czy ścieżka nie odcięła kawałka wylewki GND (DRC: 0 niepołączonych).
7. `F trasy_normy.py dane.json --lista 40` sprawdza reguły prowadzenia (przewężenia, wejście przez środek pola i przelotki, rozgałęzienia, krzyżowania, zbędne ścieżki GND na wylewce, kierunki, odległość od pól i otworów, ślepe końce, ścieżki podwójne, pola lutownicze nie w całości na polu miedzi).
8. `F prady.py dane.json` — opór, spadki i straty obwodów dużego prądu; błąd, gdy opór jest nad granicą z tabeli `OB` albo `MASA` (DRC nie widzi za cienkiej ścieżki zasilania ani pola masy na jednej przelotce).
   `F cieplo_cdi.py dane.json` — opór cieplny diod i tranzystorów bloku CDI do płyty Al z kształtu miedzi; błąd przy przekroczeniu granicy z Z54.
9. `F kill_zwarcia.py dane.json` — dla każdej pary sąsiednich sieci kill switcha: odstęp i skutek zwarcia policzony z układu arkuszy 3.2 i 4.3; błąd, gdy zwarcie odbiera STOP obu ścieżkom, a sieci są bliżej niż 0,4 mm.
10. `sprawdz.py --drc`, `F trasy_przeglad.py dane.json trasy.txt` (długości, sąsiedztwo czułych sygnałów, droga do kondensatorów), `P opisy.py`.
11. `F jlcpcb.py dane.json` — otwory, pierścienie, przelotki, ścieżki i pola wobec granic JLCPCB; błąd przy każdym przekroczeniu.
12. `P produkcja.py` tworzy cały katalog `produkcja/`, potem `F gerber_spr.py ../produkcja/DustONE-ECU-gerber.zip dane.json [katalog podglądu]` sprawdza paczkę niezależnie od KiCad. Dla HMI te same programy ze zmienną `PLYTA=HMI`, pliki w `produkcja/HMI/`. **Po każdej zmianie płytki oba od nowa** — `scripts/kontrola.py` zgłasza błąd, gdy pliki produkcyjne są ze starej płytki.

Logo: `logo.py <plik.svg> <szerokość mm>` tworzy footprint `Logo_DustWorx`, `logo.py --wstaw` wpisuje go na spód płytki. Modele 3D: `modele3d.py` (Python z FreeCAD) tworzy pliki STEP, `biblioteka.py --modele` wpisuje je do footprintów i płytki. `sa.cpp` z czasem 0 naprawia tylko kolizje, reszty nie rusza. Wymagają KiCad 7 z modułem `pcbnew`.

Footprinty na płytce: 33 typy (521 elementów, od 31.12.2026) to kopie z bibliotek KiCad 7 z polami bez zmian, 4 typy (12 elementów) mają pola poprawione według rysunku producenta (tabela `POPRAWIONE` w `biblioteka.py`; `biblioteka.py --poprawione` wpisuje je do biblioteki i płytki), 12 typów (13 elementów) narysowanych według kart producentów: J8101, J3101, J6201, U5501, U6202, U7103, Q3103, L1201, C3101 i C3102, C3103, D3101, NT3101; do tego otwory śrub i logo. Lista: `Z_KICAD` i `wlasne()` w `biblioteka.py`.

**Sprawdzenie footprintów (26–27.12.2026, na prośbę Pawła).** Każdy typ porównany z rysunkiem producenta dla konkretnego numeru z BOM: położenie i wielkość pól, otwory, numeracja pinów, biegunowość, obrys. Numeracja: karta producenta = arkusz = pola na płytce dla wszystkich 536 elementów, bez żadnej różnicy po poprawce arkusza 5.1.

| Footprint | Element | Rysunek producenta | Wynik |
|---|---|---|---|
| TI_DAP0032B_HTSSOP-32 | U1201 TPS65381A | TI DAP0032B, 4222438/A | **poprawione:** odsłonięte pole cieplne 4,16 × 5,72 mm (było 4,11 × 4,36), 12 okien pasty, pola pinów 1,35 mm (było 1,2; TI 1,5 — krócej z zewnątrz o 0,15 mm, miejsce na przelotki) |
| Infineon_PG-TDSON-8-43 | Q5101 IAUC120N06S5L015 | karta Rev. 1.0, str. 10 | **poprawione** według rysunku; pola drenu krótsze o 0,2 mm, żeby zostało 0,5 mm do pola F1101 |
| ST_LGA-12_2x2mm_AIS2IH | U7102 AIS2IH | DS12421 Rev 4, str. 53 | **poprawione:** pola dłuższe o 0,1 mm na zewnątrz — widać lut przy ręcznym lutowaniu |
| Nexperia_SOD323 | 9 × PESD1IVN24-A | Nexperia SOD323, 9.04.2018, rys. 2 | **poprawione:** pola 0,6 × 0,6 mm co 2,2 mm (było 0,6 × 0,45 co 2,1) |
| J8101, J3101, J6201 | AMPSEAL 35, MX150L 2 × 2, USB4720 | TE 776163; Molex SD-19427-020; GCT USB4720 rev. B | zgodne; J6201 — grubość płytki, O-078 |
| PG-TSDSO-14-22, PG-DSO-20-88, PG-TO263-7-11, PG-DFN-8-1 | U5101–U5104, U5501, Q3103, U7103 | rysunki Infineon | zgodne |
| LQFP-100, TSSOP-14, SO-14, SO-8, SOT-23-5, SOT-23-6, SOIC-8 5,23 | układy logiczne, procesor, CAN, pamięć | ST, Nexperia, TI, NXP, Infineon | zgodne |
| QSOP-16 | U4101 MAX9926UAEE/V+ | karta 19-4283 Rev 5: obudowa 21-0055 rev. J (E16-1) str. 22, piny str. 7 i 20 | zgodne (27.12.2026, karta od Pawła): raster 0,635 mm; przy skrajnych wymiarach nóżka cała na polu, zapas na lut 0,35–0,53 mm z przodu, ≥ 0,18 mm z tyłu, ≥ 0,05 mm z boków; 16 pinów zgodnych. Zalecanych pól 90-0167 karta nie zawiera; pola TI DBQ0016A różnią się o ≤ 0,05 mm, KiCad 10 o ≤ 0,025 mm |
| TI_DP0028A_HV | U6202 ISOUSB211 | TI SLLSFW6B, wersja HV | zgodne |
| TO-263-2, LFPAK33, LFPAK56, SOT-23, SOT-363, SOD-128, SMA, SMB, SMC, LED 0603 | tranzystory, tyrystory, diody | ST, Nexperia, onsemi, Vishay, Diodes, Littelfuse, ROHM | zgodne |
| LFPAK33 | Q5401 SQS415ENW (od 31.12.2026) | Vishay 64614 Rev. B (PowerPAK 1212-8W) | zgodne: te same numery i raster 0,65 mm; przy największych wymiarach i przesunięciu 0,1 mm żadna metalowa część nad miedzią innej sieci |
| D_SMC | D3102 HS3MH (od 31.12.2026) | Taiwan Semiconductor HS3AH–HS3MH, wersja A2102, str. 5 | zgodne: pola 3,3 × 2,5 mm jak w karcie, rozstaw środków 6,8 mm wobec 6,9; wyprowadzenie do 8,13 mm, z przodu ≥ 0,58 mm na lut; pin 1 = katoda (pasek) |
| BT1301, L1201, Y2101, Y2102, F1101 i F5401, R3103, R3501, C3101 i C3102, J2101 | gniazdo ogniwa, dławik, kwarce, bezpieczniki, opornik 2010, bocznik, kondensatory 400 V, SWD | Renata 10.0833.4-1; TDK; Abracon; Micro Crystal; Bourns; Vishay; KEMET; Samtec | zgodne |
| R, C, L 0603–1210 | 414 elementów (9 doszło 31.12.2026, te same typy pól) | rozmiar z numeru producenta = rozmiar pola | zgodne; pola 0603, 0805, 1206 i zwykłe 1210 identyczne z biblioteką KiCad 10 (27.12.2026); osobnych rysunków każdej serii nie otwierano — wymiary znormalizowane |

**Czego dokumenty nie potwierdzą:** czy dostarczona część odpowiada swojemu rysunkowi. Dlatego przed zamówieniem płytek warto wydrukować płytkę 1 : 1 i przyłożyć złącza J8101, J3101, J6201, kondensatory C3101 i C3102 oraz gniazdo BT1301. Producent płytki potwierdza mostki maski między polami U2101 i U7102 (0,15–0,2 mm).

Źródła wymiarów: GCT USB4720 rev. B; TE 776163 rev. K1; Molex SD-19427-020 i katalog 987650-2181 (str. 17); Renata SMTU (E = 5,4 mm); Bourns MF-SM (B ≤ 3,18 mm); Vishay WSR3 (karta 30197); Infineon PG-TSDSO-14-22 (≤ 1,15 mm), PG-DSO-20-88 (≤ 2,6 mm), PG-DFN-8-1 (1,75 ± 0,1 mm); TI SLLSFW6B (DP0028A, ≤ 2,65 mm); Infineon PG-DFN-8-1, PG-DSO-20-88, PG-TO263-7-11 (rysunki footprintów, infineon.com); TI DP0028A (opcja HV); TDK SPM7054VC-D; reszta — biblioteki KiCad 7. Kondensatory przy śrubach: [Murata](https://article.murata.com/article/strain-crack-mechanism-and-preventive-measures-for-mlcc), [TDK](https://product.tdk.com/en/contact/faq/capacitors-0089.html).

## Płytka HMI (`DustONE-HMI/`, od 1.01.2027)

**Stan 2.01.2027: etap 1 — obrys i rozmieszczenie — przyjęty przez Pawła 1.01.2027. Etap 2 — ścieżki — pierwsza wersja odrzucona przez Pawła 2.01.2027 (nieporządek, dziwne załamania); poprowadzone od nowa i przyjęte przez Pawła 2.01.2027** (brakuje 0 połączeń; DRC bez uwag; reguły prowadzenia i porządku: 0 wad). **Potem doszło wyjście na głośniczek (arkusz H9, decyzja Pawła 2.01.2027) — przyjęte przez Pawła 2.01.2027. Etap 3 — pliki produkcyjne — gotowy 2.01.2027 (niżej). Projekt zamknięty: każda następna zmiana najpierw za zgodą Pawła.** Za zgodą Pawła drobne elementy i 20 sygnałów procesora przestawione pod proste ścieżki; obrys, śruby, złącze M12, gniazdo taśmy, czujnik światła i odstępy 3 mm bez zmian. Obrys, otwory i położenie złączy z uzasadnieniem: `produkt.md` 8.6. Rysunki obu stron: `DustONE-HMI/rozmieszczenie.png` (elementy), `sciezki-F.png` i `sciezki-B.png` (miedź). Reguły prowadzenia ścieżek i opisów te same co dla ECU, a do tego zasady porządku (niżej).

| Cecha | Wartość |
|---|---|
| Wymiary | 67 × 60 mm, 1,6 mm, 4 warstwy: F i B — elementy i ścieżki, In1 — cała masa, In2 — 3,15 V (pod przetwornicami, liniami obrazu i parą CAN masa; `V3_IN2` w `uklad_hmi.py`). W programach x = 0 to lewa krawędź szkła ekranu, a płytka zaczyna się przy XL = 32,5 |
| Elementy | 178: 62 na F (strona od ekranu), 116 na B (strona od tylnej ściany); złącze M12 (J801) wychodzi na B, śruba H801 ma pola po obu stronach |
| F | procesor U201 z kwarcem i kondensatorami, J401 (taśma), J201, U701 (czujnik światła), RT701 pod panelem, diody z rezystorami przy pinach procesora, pola testowe, drabinki RN401, RN403, RN405 i RN407, dziewięć kondensatorów U301 dokładnie pod nim |
| Taśma ekranu | pod nią nie ma płytki (decyzja Pawła 1.01.2027). Od brzegu płytki do gniazda J401 zostaje wolne 6,7 mm — obszar zakazany w pliku: usztywniony koniec taśmy ma 6,0 mm i wchodzi w gniazdo poziomo |
| B | pozostałe. Linie obrazu idą prosto: U301 → drabinki (na przemian F i B) → J401. Zasilacz podświetlenia (H5) stoi za gniazdem J401, **≥ 3 mm od brzegu płytki** (uwaga Pawła 1.01.2027; pilnuje `sprawdz_hmi.py`) |
| Zasilacz a taśma | `zasilacz_tasma.py`: z masami na In1 i In2 do 15 mV na linii obrazu wobec 545 mV zapasu, bez nich 1,45 V; na linie obrazu po tej samej stronie płytki, 4,5 mm dalej, 0,3 mV. Na gotowych ścieżkach In1 i In2 są całe nad miedzią BL_SW i BL_SEC, a ta miedź jest 4,6 mm od lewego brzegu (≥ 1 mm; pilnuje `trasy_przeglad.py`) |
| Najwyższe | F: J401 2,75 mm (szczelina do panelu 4 mm), J201 5,6 mm obok panelu, gdzie jest 8,4 mm; B: J901 z wtykiem 4,35 mm, potem L501 3,6 mm (do ściany 5 mm) |
| Głośniczek (H9, 2.01.2027) | wzmacniacz U901 (54,1; 48,4) na B, złącze J901 przy lewym brzegu, wtyk wchodzi z lewej. Wejście wzmacniacza ≥ 3 mm od jego wyjść i od kluczy przetwornic (jest 4,1 mm; pilnuje `trasy_przeglad.py`). Żeby zrobić miejsce: R510 na stronie od ekranu, R504 i pole testowe 12 V przesunięte o ok. 1 mm, C209 obrócony, logo na stronie od ekranu |
| Kołnierz M12 | sześciokąt 18 mm, 3 mm nad płytką. Pod nim i **3 mm dookoła nie ma części, po obu stronach** (uwaga Pawła 1.01.2027); do podkładki Ø 7 śruby H801 też 3 mm. Pilnuje `sprawdz_hmi.py` |
| Połączenie obudowy z masą | C801 i R801 obok siebie pod złączem M12, ≥ 3 mm od brzegu (uwaga Pawła 1.01.2027: odsunąć od narożnika; pilnuje `sprawdz_hmi.py`), 12 mm od podkładki śruby H801. CHASSIS od H801 do C801 idzie polem miedzi szerszym niż 3 mm, a masa C801 sześcioma przelotkami tuż przy polu (największa bierze 6 z 30 A impulsu). W pierwszej nanosekundzie wyładowania śruba ma wtedy 222 V (przedtem ok. 190), a przerwa 0,3 mm trzyma 1,8 kV (`scripts/hmi_zlacze.py` p. 3) |
| Przetwornice | podświetlenie (H5) i 3,15 V (H1) ustawione ręcznie: krótka pętla klucz – kondensator – dioda, dzielniki przy swoich pinach |
| Pamięć U302 | 7,5 mm od U301; najdłuższa linia 30 mm, 8,9 pF z pinem wobec 15 pF z karty pamięci (szacunek 0,13 pF/mm razem z przelotkami) |

**Ścieżki HMI (2.01.2027).** Wszystkie sygnały narysowane ręcznie (`hmi/miedz_hmi.py`), w wiązkach; program `trasy_szycie.py` dokłada tylko przelotki masy. Gotowy autorouter i własny `trasy.cpp` nie są tu używane.

| | Wersja odrzucona (1.01.2027) | Przyjęta (2.01.2027) | Z głośniczkiem, przyjęta (2.01.2027) |
|---|---|---|---|
| Wady porządku (`trasy_normy.py`, tabela niżej) | 42 | 0 | 0 |
| Załamania ścieżek | 800 | 367 | 394 |
| Przelotki sygnałów i zasilania | 195 | 125 | 131 |
| Przelotki masy | 196 | 178 | 193 |
| Długość ścieżek | 2,97 m | 2,45 m | 2,56 m |

**Zasady porządku — tylko HMI, dodatkowo do tabeli reguł ECU.** Pilnują ich `trasy_normy.py` (P) i `trasy_przeglad.py` (G). Źródło tam, gdzie jest: Texas Instruments SCAA082A, „High-Speed Layout Guidelines”, rew. 08.2017. Norm IPC-2221B i IPC-2222 Claude nie miał w pełnym tekście; z opracowań wzięte są szerokości, odstępy i pierścienie przelotek (tabela i źródła wyżej).

| Zasada | Granica | Skąd |
|---|---|---|
| Zakręt ścieżki | tylko 45°, dwa po 45° zamiast jednego 90° (P) | SCAA082A rozdz. 2.5 |
| Załamania na odcinku między polami lub przelotkami | najwyżej 8; zmiana strony skrętu najwyżej 4 razy (P) | dobór Claude: tyle trzeba, żeby obejść róg układu; odrzucona wersja miała do 13 |
| Prosta między dwoma zakrętami | ≥ 0,20 mm (P) | dobór Claude: krótszej nie widać jako prostej |
| Przelotki na połączeniu dwóch pól | najwyżej 2 (P) | SCAA082A rozdz. 2.5: bez zbędnych przelotek |
| Wiązka | równe odstępy, zakręty w jednym miejscu, przelotki w rzędzie; między szybkimi liniami co najmniej 2 szerokości (0,30 mm) (G) | SCAA082A rozdz. 1.4 i 2.5 |
| Szybka linia na B | cała nad jedną płaszczyzną, nie nad granicą masy i 3,15 V (G) | SCAA082A rozdz. 1.6: prąd powrotny płynie pod ścieżką |
| Przelotka linii obrazu i łącza EVE | przelotka masy najwyżej 5 mm obok (G); najdalej 4,2, średnio 2,7 mm | SCAA082A rozdz. 2.5; wartość: dobór Claude |
| Pole masy elementu | własna przelotka tuż obok, gdzie jest miejsce; resztę łączy wylewka, najdalej 5,3 mm do przelotki | SCAA082A rozdz. 2.4 |
| Zasilanie 3,15 V | z warstwy In2 własną przelotką przy każdym odbiorniku, bez ścieżek przez płytkę | dobór Claude; w odrzuconej wersji 3,15 V szło ścieżkami: 95 załamań i 30 przelotek |

| Obwód | Wynik |
|---|---|
| 12 V od złącza do diody D101 (`prady.py`) | 6,5 mΩ (granica 10) |
| 12 V do dławika podświetlenia | 12 mΩ (15) |
| przetwornica 3,15 V | 1,0–1,3 mΩ (5) |
| 3,15 V do odbiorników, przez In2 | 5–8 mΩ (60–400) |
| podświetlenie, prąd do 3 A | ≤ 2,3 mΩ (5) |
| 1,2 V układu graficznego | 6,3 mΩ (80) |
| wzmacniacz – głośniczek, szczyt 0,4 A | ≤ 6,5 mΩ do koralików (10), ≤ 14,5 mΩ dalej (30) |
| Linie obrazu U301 – J401 | 9–22 mm, zegar PCLK 19 mm; obliczenie zakłada 40 mm |
| Łącze procesor – U301 | najwyżej 36 mm; obliczenie zakłada 50 mm |
| Kwarce | najwyżej 11 mm, bez przelotek; 1,4 pF wobec 2 pF w obliczeniu |
| Pin zasilania – kondensator | najdalej 5,3 mm ścieżki (5 mm w linii prostej), połowa ≤ 3,1 mm; 21 pinów |
| Czułe sygnały obok zakłócających | żadnej pary: CAN, pomiary, reset, kwarce, sterowanie podświetlenia |

### Pliki produkcyjne i zamówienie HMI w JLCPCB (etap 3, 2.01.2027)

Pliki w `produkcja/HMI/`, tworzy je `produkcja.py` ze zmienną `PLYTA=HMI`:

| Plik | Do czego |
|---|---|
| `DustONE-HMI-gerber.zip` | **ten plik wgrać do JLCPCB** — Gerber 11 warstw i dwa pliki wierceń |
| `montaz-HMI.csv` | 169 elementów: położenie, strona (Top = od ekranu), kąt, wartość, numer producenta |
| `montaz-HMI-ekran.pdf`, `-sciana.pdf` | rysunki montażowe 2:1 na A4; strona od ściany widziana od ściany |
| `wydruk-1do1-ekran.pdf`, `-sciana.pdf` | pola lutownicze i obrys 1:1 — wydrukować w skali 100 % (bez „dopasuj do strony”), zmierzyć szerokość 67 mm i przyłożyć ekran z taśmą, złącze M12 i resztę części przed zamówieniem |
| `DustONE-HMI.step` | model 3D płytki z elementami, do obudowy |

**Ustawienia zamówienia** (strona JLCPCB, odczyt 2.01.2027; ceny za 5 płytek bez wysyłki i podatków):

| Pole | Wartość | Dlaczego |
|---|---|---|
| Layers / wymiary / grubość | 4 / 67 × 60 mm / 1,6 mm | — |
| Kolejność warstw | F.Cu (`gtl`), In1 GND (`g1`), In2 3,15 V (`g2`), B.Cu (`gbl`) | — |
| Outer / inner copper weight | 1 oz / **0,5 oz** (domyślne) | przez warstwy wewnętrzne płynie tylko 3,15 V i masa: `prady.py --wewn 15.2` bez przekroczeń, najgorszy odcinek 3,15 V 17 mΩ wobec granicy 200. Miedź 1 oz kosztowałaby 16,71 USD i nic nie daje. **W ECU jest odwrotnie: tam musi być 1 oz** |
| Specify Stackup → Layer Stackup | Yes → **JLC04161H-7628**, bez kontroli impedancji | układ domyślny, bez dopłaty: F – masa In1 i B – In2 po 0,21 mm; obliczenia linii obrazu i podświetlenia przyjmują 0,2 mm |
| Materiał | **FR4 TG155** (domyślny jest TG135 — zmienić) | decyzja Pawła 1.01.2027; 3,41 USD |
| Surface finish | ENIG | równe pola pod U201, U301 i gniazdem taśmy (raster 0,5 mm); 17,10 USD |
| Via covering | **Plugged** (domyślne, bez dopłaty) | otwory poza polami zatkane farbą. Wypełnienie żywicą (jak w ECU) jest na 4 warstwach chwilowo niedostępne, pasta miedziana kosztuje ok. 334 USD. 35 otworów w polach cieplnych zostaje otwartych (decyzja Pawła 2.01.2027) |
| Min via hole size | 0,2 mm (domyślne jest 0,3 mm) | **zostaje 0,2 mm (decyzja Pawła 2.01.2027)**, jak w ECU: otwór 0,3 mm w polu 0,5 mm daje pierścień 0,10 mm, mniej niż nasza reguła z IPC-2221, a pole 0,6 mm nie mieści się przy 84 z 174 przelotek. Dopłata 17,04 USD i test Kelvina 16,81 USD, który strona dolicza sama |
| Via plating method, board outline tolerance | Not specified, ±0,2 mm (domyślne) | płytka HMI nie ma wycięć pasowanych do części |
| Solder mask / silkscreen | zielona / biały | najmniejsze opisy 0,7 mm (16 szt.: nazwy diod i pól testowych) — mogą wyjść mniej ostre |
| Confirm production file | tak (ok. 1 USD) | obejrzeć kolejność warstw przed produkcją |
| Uwaga do zamówienia | `4 layers, stackup JLC04161H-7628, FR4 TG155. Vias in the exposed pads of U102, U301, U501, U702 and U901 are intentionally open.` | żeby JLCPCB nie pytał o otwarte otwory |

Cena z tymi ustawieniami: ok. 63 USD za 5 płytek.

**Lutowanie pól cieplnych.** Otwory wciągają cynę, więc pod te układy trzeba dać jej więcej (otwory liczone z metalizacją 0,02 mm, pasta z szablonu 0,12 mm, połowa jej objętości to metal):

| Układ | Otwory | Zmieszczą cyny | Daje pasta |
|---|---|---|---|
| U501 (podświetlenie) | 6 × 0,3 mm | 0,49 mm³ | 0,28 mm³ |
| U702 (diody przycisków) | 6 × 0,3 mm | 0,49 mm³ | 0,59 mm³ |
| U102 (5 V) | 8 × 0,2 mm | 0,25 mm³ | 0,28 mm³ |
| U901 (głośniczek) | 6 × 0,2 mm | 0,18 mm³ | 0,17 mm³ |
| U301 (układ graficzny) | 9 × 0,2 mm | 0,28 mm³ | 1,30 mm³ |

**Sprawdzenie:** `jlcpcb.py` — 0 wad: przelotka 0,5/0,2 mm, otwór przelotki – miedź 0,30 mm (granica 0,20), otwór – otwór 0,37 mm (0,20), pierścień otworów pól 0,30 mm (0,15), ścieżka i odstęp 0,15 mm (0,09). `gerber_spr.py` — 620 pól w 166 sieciach, 0 przerw, 0 zwarć, 336 otworów zgodnych, miedź czterech warstw w 100 % zgodna z płytką, obrys zamknięty; trzy celowo zepsute paczki (brak otworu, brak ścieżki, zamienione warstwy wewnętrzne) wykryte.

### Narzędzia HMI

**Kolejność (`narzedzia/hmi/`; F = zwykły Python, P = Python z KiCad):**

1. `F modele3d_hmi.py` — modele 3D części, których nie ma w bibliotece KiCad (M12, gniazdo taśmy, dławiki, czujnik światła, wzmacniacz, układy Infineona): proste bryły z wymiarów producentów, w `DustONE-HMI/3d/`. `F biblioteka_hmi.py` — footprinty: 19 kopii sprawdzonych z ECU i 15 własnych, głównie z rysunków producentów (U901: TI DGN0008G 4225480/C, J901: JST eGH str. 2 i 3); wpisuje też modele 3D. Wysokości z modeli: `F modele3d.py --wysokosci` ze zmienną `PLYTA=HMI`.
2. `uklad_hmi.txt` — położenia wszystkich części (od 2.01.2027 ustawiane ręcznie razem ze ścieżkami); `uklad_hmi.py` — obrys, strefy, warstwa In2, przywiązania do pinów; `F rozmiesc_hmi.py [s] [prób] [--od układ]` — resztę układa `sa.cpp` (płytka w odbiciu lustrzanym), wynik `uklad_hmi.txt`; `F rysuj_hmi.py układ obraz` — rysunek obu stron.
3. `F schemat_hmi.py` — schemat połączeń KiCad z netlisty; `F buduj_hmi.py` — płytka, klasy sieci, reguły, opisy, logo.
4. Ścieżki — te same programy co dla ECU, uruchamiane ze zmienną `PLYTA=HMI`: wszystkie sygnały w `hmi/miedz_hmi.py`, przelotki masy z programu w `hmi/trasy.txt`. Pusty `trasy.txt` → `F buduj_hmi.py` → `P trasy.py --wypelnij` → `P trasy_dane.py dane.json` → `F trasy_szycie.py dane.json hmi/trasy.txt` (przelotka przy każdym polu masy, potem siatka co 5 mm) → płytka i `dane.json` od nowa. Kontrole: `F trasy_normy.py` (0 wad), `F prady.py`, `F trasy_przeglad.py dane.json hmi/trasy.txt` (długości wobec obliczeń arkuszy H3–H5). Rysunek miedzi: `F rysuj_trasy.py dane.json obraz.png F|B`.
5. `P sprawdz_hmi.py --drc` — netlista = schemat = płytka, położenie pól, obrysy, wysokości, taśma, kołnierz, śruby, odległości kondensatorów, opisy, DRC; `F zasilacz_tasma.py` — zakłócenia od zasilacza podświetlenia na taśmie ekranu.
