# Wynik pomiaru uzwojenia wzbudzającego — Beta 300 RR 2015

Procedura: [`pomiar-wzbudzajacego.md`](pomiar-wzbudzajacego.md). Wyniki dopisywane krokami.

## Krok 2 — identyfikacja przewodów (Paweł, 30.11.2026)

Silnik zimny, minus akumulatora odłączony. **Temperatura otoczenia 2 °C.** Multimetr: zwarte sondy 0,0 Ω, odczyty bez korekty. Pomiary po stronie silnika (stator, pick-up) i po stronie przycisków (wtyczki rozpięte).

| Pozycja | Przewody | Wynik | Względem masy |
|---|---|---|---|
| Punkt masy | zacisk minus ↔ skrzynia korbowa; zacisk minus ↔ niemalowana rama | 0,1 Ω; 0,1 Ω | — |
| **Uzwojenie wzbudzające** (do sterownika zapłonu) | czerwono-biały, czarno-czerwony | **13,7 Ω** | **oba izolowane — pływające** |
| Uzwojenie ładujące (do regulatora) | żółty, biały | 0,1 Ω (granica rozdzielczości) | oba izolowane — pływające |
| Pary krzyżowe wzbudzające ↔ ładujące (4 pary) | — | OL | — |
| **Pick-up** | zielony, czerwony | **90,5 Ω** | **oba izolowane — pływający** |
| **Przycisk kill** | czarny, czarno-biały | **zwierny (NO)**: naciśnięcie zwiera czarno-biały z czarnym | czarny — masa w wiązce; **po stronie przycisku izolowany od kierownicy** |
| **Przycisk start** | szaro-czarny, biało-pomarańczowy | zwierny: naciśnięcie zwiera oba przewody; oba idą do przekaźnika | przekaźnik sterowany po stronie masy; wyłącznika sprzęgła nie zgłoszono |
| **Cewka przekaźnika rozrusznika** | — | **4,0 Ω** | — |
| Inne przełączniki na kierownicy | — | brak (bez przełącznika map) | — |

**Nie wykonano:** indukcyjność uzwojenia pierwotnego cewki zapłonowej — brak miernika LCR; zastąpione pomiarem na prototypie (decyzja Pawła 30.11.2026, Z22). Dioda w przekaźniku — pomiar rezystancji jej nie wykryje (cewka 4 Ω bocznikuje diodę równoległą przy prądzie stałym); sprawdzenie oscyloskopem, krok 5c.

## Wnioski z kroku 2

| Wniosek | Skutek |
|---|---|
| Uzwojenie wzbudzające pływające, niezależne od ładującego | Arkusz 3.1: swoboda odniesienia — masa jednego końca w ECU albo mostek; wybór po kroku 4 (który półokres niesie energię przy kopnięciu). Od tego zależy układ zwarcia uzwojenia przy kill i dzielnik do ADC (ECU-SAF-021) |
| Rezystancja wzbudzającego 13,7 Ω przy 2 °C (11,4 Ω przy −40 °C, α = 0,00393/K) | Z23 — górne ograniczenie prądu ładowania; ocena po kroku 4 (napięcie szczytowe) |
| Pick-up pływający, 90,5 Ω | Arkusz 4.1: jeden wariant wejścia różnicowego, bez łączenia czujnika z masą |
| Przycisk kill zwierny (NO), dwuprzewodowy, izolowany od kierownicy | Obwód dwuprzewodowy z O-015 wykonalny z fabrycznym przyciskiem. **Niezgodność z B.2.5.1**, która zakłada styk rozwierny (zwarty = RUN) — do rozstrzygnięcia przed arkuszami 3.2 i 4.3 (O-015) |
| Przycisk start zwierny, dwuprzewodowy, pływający | Zgodny z założeniem „przełącznik do masy” dla WAKE i START_IN |
| Cewka przekaźnika 4,0 Ω przy 2 °C | Z25 potwierdzone co do rezystancji: ~2,9 A przy 12,6 V i 20 °C; **najgorszy przypadek 5,4 A** (18 V, −40 °C, 3,34 Ω). Kanał rozrusznika, klucz masy i styki projektowane na ≤ 5,4 A (decyzja Pawła 30.11.2026, ECU-PWR-013) |
| Brak przełącznika map na kierownicy | Nic do przeniesienia z fabrycznego CDI |

## Sesja z oscyloskopem (Paweł, 30.11.2026 wieczorem) — częściowa

| Obserwacja | Skutek |
|---|---|
| **Przy wciśniętym kill fabryczne CDI zwiera do masy uzwojenie wzbudzające i pick-up** — na CH1, CH2 i CH4 (zielony przewód pick-upu) brak sygnału; prawidłowe przebiegi dopiero przy puszczonym kill. Czerwony przewód pick-upu przy wciśniętym kill nie sprawdzony | Fabryczny sposób gaszenia: zwarcie uzwojenia wzbudzającego — ten sam co pierwsza ścieżka odcięcia ECU (ECU-SAF-001). **Krok 6b nie da się wykonać z wciśniętym kill** — procedura zmieniona na zapasową świecę z masą |
| Zapisane jedno pełne kopnięcie, 4 kanały, CSV + PNG, CH4 na zielonym przewodzie pick-upu | Pliki w pamięci wewnętrznej oscyloskopu (brak pendrive'a) — **do przeniesienia i analizy**; numer punktu i to, czy silnik odpalił, do potwierdzenia przy przekazaniu |

**Wnioski z ustawień** (wpisane do procedury, wersja 30.11.2026): poziom wyzwalania mieści się tylko w zakresie ekranu kanału (CH3 musi mieć 100X i 100 V/dz); pamięć 100 k i zapis do pamięci wewnętrznej; Peak Detect przy podstawach ≥ 50 ms/dz; sprzężenie wyzwalania DC; skala CH4 rosnąca z obrotami (VR do ~100 V); polaryzacja impulsu na cewce do ustalenia; podstawy czasu przy 5000 i maksymalnych obrotach wydłużone, żeby objąć dwa obroty.

**Zostaje:** przeniesienie pliku kopnięcia; kroki 4 (pozostałe punkty), 5a, 5b, 5c, 6a, 6b; czy CDI łączy któryś koniec pick-upu z masą (`4_3b`).

## Sesja z oscyloskopem 1.12.2026 (Paweł, prowadzona krok po kroku)

| Krok | Wynik |
|---|---|
| Ustawienia wspólne | wykonane wg planu (pamięć 100 k, DC, pasmo 20 MHz, pomiar częstotliwości CH3); zapis do pamięci wewnętrznej, przeniesienie na pendrive na końcu |
| Sprawdzenie sond | kompensacja wykonana; akumulator **12,8 V na każdej sondzie** (CH1–CH4) |
| Przesunięcie zera | **CH1–CH3 ok. 2 V przy 50 V/dz; CH4 65 mV przy 1 V/dz** (sondy wiszące ok. 100 mV przy małej skali) — mieści się w ułamku działki, w analizie zero brane z przebiegu przed zdarzeniem |
| Masa | ciągłość akumulator ↔ punkt masy sond potwierdzona |
| Przerwanie | Sesja przerwana — problem z odpaleniem silnika (usunięty przez Pawła po sesji); zapisane **2 pliki CSV z dwóch prób odpalania i 1 PNG** — do przekazania i analizy; pełny zestaw pomiarów do powtórzenia |

### Analiza zapisów prób odpalania 1.12.2026

Pliki: `Proba_opalenia0.csv` (100 k próbek, 8 µs/próbkę, 0,8 s, 4 kanały), `Proba_opalenia_20.csv` (**pusty** — oscyloskop był w trybie ROLL, w którym zapis z pamięci nie działa), `Proba_opalenia_20.png` (zrzut tej samej próby). Plików źródłowych nie ma w repozytorium. Akwizycja zwykła — szczyty impulsu na cewce mogą być niedoszacowane. Iskra na świecy sprawdzana przy każdej próbie (Paweł). Skrypty analizy poza repozytorium; wyniki:

| Wielkość | Wynik | Skutek |
|---|---|---|
| Prędkość rozruchu | 490 → 550 → 600 obr/min w kolejnych obrotach (zdjęcie: 9,17 Hz = 550 obr/min) | — |
| **Impulsy ładujące** | **4 dodatnie impulsy na obrót na czerwono-białym**; kondensator ładuje się schodkowo: w obrocie 129 → 174 → 204 → 218 V, nasycenie ok. **218–231 V** przy ~600 obr/min; w pierwszym obrocie tylko 76 → 105 V | **Pierwsza iskra po rozpoczęciu kręcenia ma ~1/4 energii** (iskra −84 V wobec −220 V) — wkład do O-009 (rozruch) |
| **Odniesienie uzwojenia w fabrycznym CDI** | czarno-czerwony przy dodatnim półokresie 0–1 V (praktycznie masa); przy drugim półokresie rośnie do **11–14 V** i jest tam obcinany | Fabryczne CDI ładuje kondensator **tylko dodatnim półokresem czerwono-białego**; drugi półokres obcięty ~13 V (prawdopodobnie zasila elektronikę CDI). Arkusz 3.1: półokres jak w fabryce, z czarno-czerwonym do masy, albo mostek — amplituda drugiego półokresu bez obciążenia nieznana |
| **Impuls na cewce** | **ujemny**: −84, −159, −207, −220 V (≈ napięcie kondensatora), czas ~20 µs; dodatnio najwyżej +5 V; zdjęcie: do ok. −270 V | Wyzwalanie: zbocze **opadające, −50 V** |
| **Pick-up na zielonym** | **brak sygnału** — mediana 0,1 V, tylko szpilki zakłóceń 15–19 V dokładnie w chwili iskry | **Zielony jest masą pick-upu w fabrycznym CDI**; sygnał na czerwonym — CH4 na czerwony |
| **Narastanie napięcia kondensatora (= na tyrystorze)** | **0,2–0,3 V/µs** przy rozruchu | Z23 (≤ 50 V/µs) przy rozruchu spełnione z zapasem ~170×; wysokie obroty do sprawdzenia |
| Zbocze napięcia na zaciskach uzwojenia | do **25 V/µs** przy rozruchu (impulsy 2–4 w obrocie, przed przewodzeniem diody) | **Element zwierający uzwojenie przy kill (arkusz 3.2) musi znieść to narastanie** — rosnące z obrotami; odporność dv/dt do sprawdzenia przy doborze |
| Położenie iskry wobec impulsów ładujących | iskra ~20 ms po 4. impulsie i ~18 ms przed następnym (600 obr/min) — w przerwie, gdy kondensator jest pełny | Kąt względem GMP — po zapisie z pick-upem na czerwonym |

**Wnioski do procedury:** wyłączyć automatyczny ROLL przed zapisami przy 50 ms/dz; Peak Detect przy 50 ms/dz; CH4 na czerwony przewód; wyzwalanie z CH3 zboczem opadającym na −50 V.

### Pick-up względem masy przez fabryczne CDI (Paweł, 2.12.2026)

Akumulator odpięty, CDI i pick-up podłączone: **zielony ↔ masa 0,1 Ω, czerwony ↔ masa 87,9 Ω**. **Fabryczne CDI łączy zielony przewód pick-upu z masą; sygnał jest na czerwonym** — potwierdza analizę zapisów z 1.12.2026 (impulsy na zielonym to zakłócenia od wyładowania). Dla ECU bez zmian: wejście różnicowe, pick-up pływający (arkusz 4.1).

## Sesja z oscyloskopem 2.12.2026 (Paweł, prowadzona krok po kroku) — odczyty z ekranu

Ustawienia: Auto ROLL wyłączony, CH4 na **czerwonym** przewodzie pick-upu, wyzwalanie CH3 zboczem opadającym −50 V. Pliki CSV/PNG na oscyloskopie — **do przekazania i analizy**; poniżej wartości odczytane na ekranie.

| Zapis | Warunki | Odczyt |
|---|---|---|
| `4_3_jalowy` | 31 Hz ≈ 1860 obr/min | CH3 ok. −230 V; na CH4 fala pick-upu przed iskrą |
| `4_4_3000` | 50,44 Hz ≈ 3030 obr/min; CH1 200 V/dz | CH3 ok. −230 V; CH1 ma tę samą wartość co CH3, odwrotny znak |
| `4_5_5000` | 85,51 Hz ≈ 5130 obr/min | CH3 −249 V |
| `4_6_7000` | 120,29 Hz ≈ 7220 obr/min | CH3 −251 V |
| `4_7_max` | 160 Hz ≈ 9600 obr/min | CH3 −250 V; **iskry równo — brak ogranicznika obrotów w fabrycznym CDI do 9600 obr/min** |
| `4_1_kopniecie`, `4_2_kopniecie` | kopnięcie, silnik ciepły; odpalił za każdym razem | **CH4 przy kopnięciu przekracza ±8 V** (ustawione 5 V/dz) |
| `4_1b_rozrusznik` | rozrusznik; odpalił od razu | — |
| `6b_1` … `6b_3` | zapasowa świeca z masą, kill puszczony, pełne kopnięcie | iskra na zapasowej świecy przy każdej próbie |
| — | próba cofnięcia wału kopnięciem | **kompresja nie cofa wału przez wypust** — 6a kopnięciem niewykonalne |
| `6a_przod_1/2`, `6a_tyl_1/2` | świeca wykręcona, zapasowa w fajce z masą, 5. bieg, tylne koło kręcone ręką | **przód: iskra przy każdej próbie; tył: ani jednej iskry** — fabryczne CDI nie daje iskry przy obrocie wstecznym |
| `5a_jalowy_on`, `5a_5000_off`, `5a_7000_off` | światła postojowe przy wszystkich; **akumulator mocno rozładowany** (rozrusznik nie kręcił, odpalanie kopnięciem) | 7000: Avg 12,82 V, **Vpp 423 mV**; pozostałe z plików. Średnie zaniżone przez rozładowany akumulator |
| `5b_jalowy`, `5b_5000`, `5b_7000` | regulator odpięty, CH1/CH2 na żółtym/białym (strona statora) | **Vpp MATH: 24,8 V / 60,6 V / 78,6 V** — szczyt ok. 12 / 30 / 39 V; ekstrapolacja do 9600 obr/min ok. 50 V |
| `5c_1`, `5c_2` | dolny koniec cewki przekaźnika, kill wciśnięty, start ~0,5 s | po puszczeniu szpilka **Vmax 29,5 V, Vmin −23,5 V** i powrót do 12 V — z diodą napięcie zatrzymałoby się na ~13 V bez wahnięć: **przekaźnik bez wbudowanej diody** (do potwierdzenia z CSV) |

**Informacje od Pawła o instalacji fabrycznej (2.12.2026):** przednie światła — żarówki zasilane **prosto z AC** regulatora; tylne LED — prawdopodobnie DC. Akumulator przy pracującym silniku: **12,5 V na wolnych obrotach, 13–13,5 V w jeździe, do 12 V ze światłami mijania i wentylatorem**.

**Wnioski do decyzji (po analizie plików i karty regulatora):**
1. **Z33 zagrożone:** w projekcie wszystkie światła idą z DC przez PROFET-y; przednia lampa (LED, cel 35 W) przechodzi z wyjścia AC regulatora na stronę DC, która już dziś na wolnych obrotach nie ładuje. Opcje do oceny: regulator pełnookresowy DC, mniejsza lampa, przednie światło na AC poza ECU.
2. **SYS-ENV-009 (35 V wstępnie):** napięcie jałowe uzwojenia ładującego ok. 39 V przy 7000 i ~50 V przy 9600 obr/min — dotyczy podwójnego uszkodzenia (regulator przestaje bocznikować i akumulator odłączony). Skutki dla arkusza 1.1 (TVS, elementy ≥ 40 V) do policzenia.
3. **Napięcie kondensatora fabrycznego CDI ograniczone do ~250 V** od 5000 obr/min — punkt odniesienia dla progu ogranicznika (ECU-IGN-034).

### Analiza plików z 2.12.2026 (`Pomiary_02_12_2026.zip`, 23 zapisy CSV + PNG)

Zapisy po 1 M próbek na kanał (0,03–2 µs/próbkę). Pick-up na czerwonym przewodzie. Kąty liczone od **ujemnego szczytu pick-upu** w danym obrocie; przeliczenie na stopnie przed GMP przy założeniu, że ujemny szczyt ≈ krawędź natarcia wypustu = 30° przed GMP (firmware C.1.1) — **dokładność ograniczona przesunięciem elektrycznym θ_el (O-005)**. Kąty przy rozruchu zniekształcone zmianą prędkości w obrębie obrotu (sprężanie). Skrypty analizy poza repozytorium.

**Pick-up (czerwony, obciążony fabrycznym CDI).** W każdym obrocie **najpierw impuls ujemny (krawędź natarcia), po ok. 31–36° dodatni (krawędź spływu)**.

| Obroty | Ujemny szczyt | Dodatni szczyt |
|---|---|---|
| obrót kołem ręką, 200–260 obr/min | −2,7 … −3,1 V | +1,8 … +1,9 V |
| koniec kopnięcia ~560 obr/min | −6,0 V | +2,6 V |
| pierwszy obrót rozrusznika ~765 obr/min | −6,5 V | +1,8 V |
| wolne obroty 1500–1800 | −13 … −15 V | +5,5 … +7,5 V |
| 3000–3200 | −22 V | +9 V |
| 5100–5200 | −28,8 V | +11,8 V |
| 7200 | −34,8 V | +13,8 V |
| 9500–9600 | −38,9 V | +15,9 V |

**Fabryczna krzywa wyprzedzenia** (iskra względem ujemnego szczytu pick-upu):

| Obroty | Iskra po ujemnym szczycie | ≈ przed GMP | Zwłoka od szczytu |
|---|---|---|---|
| rozruch (kopnięcie, rozrusznik) | na impulsie dodatnim (krawędź spływu) | ≈ 0° (GMP) | — |
| wolne obroty 1500–1800 (niestabilne) | 19,6 … 36,3° | ≈ −6 … +10° | — |
| 3000–3200 | 13,0 … 15,1° | ≈ 15–17° | ~720 µs |
| 5100–5200 | 13,6 … 15,0° | ≈ 15–16° | ~470 µs |
| 7200 | 18,1 … 19,4° | ≈ 11–12° | ~430 µs |
| 9500 | 11,4 … 12,7° | ≈ 17–19° | ~210 µs |

**Analiza obrót po obrocie (27–29.12.2026).** Z zapisów wyciągnięto 62 pełne obroty, 555–9587 obr/min.

- **Uzwojenie wzbudzające: zawsze 4 impulsy między kolejnymi wypustami**, ostatni 10–48° przed krawędzią natarcia. Odstęp dwóch ostatnich wyznacza prędkość w tym samym obrocie. Od 30.12.2026 iskra liczona z niego wprost (`firmware.md` C.1.4, `scripts/zaplon.py`).
- **Fabryczne CDI** po rozruchu daje iskrę w każdym obrocie i bierze zwłokę z poprzedniego obrotu (ok. 0,42 × poprzedni czas wypustu). Po mocnym pierwszym zapłonie obrót skraca się o 25–44 % (np. 765 → 1377 obr/min) i iskra spóźnia się, raz o ok. 8° za GMP. Nie gasi silnika.
- **Wolne obroty:** prędkość zmienia się o 5–8 % na obrót. Bez spalania kolejny obrót jest dłuższy o 5–8 %.
- **Brak w zapisach:** szybkich przegazówek.

Fabryczne CDI przy rozruchu odpala dopiero od impulsu dodatniego o amplitudzie ok. ≥ 3 V (6b: przejścia wypustu z +2,2 … +3,1 V bez iskry).

**Kondensator fabrycznego CDI.** Rozrusznik ~500–600 obr/min: pierwszy obrót 76–105 V, potem nasycenie **218–231 V**; kopnięcie: pierwsza iskra 182–249 V; od wolnych obrotów do 9600 obr/min **246–251 V** (na CH1 szczyty 251–259 V) — **CDI ogranicza napięcie kondensatora do ~250 V**, obrotów nie ogranicza (iskry równo do 9600 obr/min). Pierwsza iskra przy rozruchu rozrusznikiem: −87 V (1.12: −84 V) — **~12 % energii**; przy kopnięciu −182 V (~53 %) albo pełna.

**Ładowanie i okno (Z14).** 4 impulsy ładujące na obrót (dodatni półokres czerwono-białego). Ostatni impuls przed iskrą: 330° (3000–5000), 340° (7200), 357° (9500) po poprzednim ujemnym szczycie pick-upu — tj. **~60° … ~33° przed GMP**; następny 84–99° po ujemnym szczycie (~55–70° po GMP). Kondensator jest pełny w oknie od ~33–60° przed GMP do ~55–70° po GMP; przy wysokich obrotach ostatni impuls przesuwa się później (przy 9500 obr/min kondensator pełny dopiero od ~33° przed GMP).

**Narastanie napięcia.** Kondensator (pierwszy impuls po iskrze, ładowanie od zera): **0,8–2,3 V/µs** w całym zakresie obrotów (rozruch 0,2–0,3 V/µs) — **Z23 potwierdzone, zapas ~20×** wobec 50 V/µs. **Zaciski uzwojenia** (zbocze, zanim dioda zacznie przewodzić): **do ~230 V/µs** przy rozruchu, 140–160 V/µs w pracy (poprawka wartości 25 V/µs z 1.12 — tamto przy próbkowaniu 8 µs) — **wymaganie odporności dv/dt dla elementu zwierającego uzwojenie przy kill (arkusz 3.2)**.

**Napięcie jałowe uzwojenia wzbudzającego (oszacowanie — ❌ obalone pomiarem 30.12.2026: ok. 0,046 V na obr/min, patrz niżej).** Nasycenie ładowania przy rozruchu (~220–231 V przy 550–600 obr/min) wyznacza szczyt bez obciążenia ≈ **0,37–0,4 V na obr/min**; już przy 1500 obr/min przekracza 250 V (fabryczne CDI ogranicza). Przy proporcjonalności do obrotów — **rzędu 3,5 kV przy 9600 obr/min bez obciążenia** (Z37).

**Obroty na kopnięcie (6b, ze sprężaniem, zapasowa świeca).** Ok. **3–3,5 obrotu wału**, 3 przejścia wypustu; pierwszy pełny obrót **740–880 obr/min**, trzeci 560–700 obr/min; fabryczne CDI daje **2 iskry na kopnięcie** (przejścia 1 i 2; trzecie poniżej progu ~3 V) — Z3 potwierdzone.

**Obrót wsteczny (6a, tylne koło, 5. bieg, bez sprężania, 200–600 obr/min).** Kolejność impulsów pick-upu **taka sama w obu kierunkach** (najpierw ujemny, potem dodatni) — **sam pick-up nie rozróżnia kierunku**. Rozróżnia go **położenie impulsów ładujących uzwojenia wzbudzającego względem ujemnego impulsu pick-upu**: w przód duży impuls ładujący (145–207 V) **15–30° przed** ujemnym impulsem i następny ~65° po nim; w tył **brak impulsu w 30° przed**, za to impuls 0–15° po ujemnym i ~80° przed nim. Fabryczne CDI w tył **nie daje iskry ani razu** (4 iskry w przód, 0 w tył). Kandydat na rozpoznanie kierunku już w pierwszym przejściu wypustu (O-009, firmware C.1.12).

**Akumulator (5a, światła postojowe, akumulator rozładowany).** Średnia 12,17 V (1200 obr/min), 12,55 V (5100), 12,82 V (7300); tętnienia **0,30–0,47 V międzyszczytowo** ze szpilkami, 0,12–0,21 V bez szpilek; częstotliwość tętnień = 4 × obroty (uzwojenie ładujące ma 4 okresy na obrót).

**Uzwojenie ładujące bez regulatora (5b).** Szczyt CH1 − CH2: **±11,5 V (1840 obr/min), ±28,3 V (5290), ±37,1 V (7315)**; częstotliwość 4 × obroty; rośnie wolniej niż proporcjonalnie — ekstrapolacja do 9600 obr/min **~45 V**. Każdy przewód względem masy waha się do ±165 V wspólnie (pływające uzwojenie sprzęga się pojemnościowo) — bez znaczenia, gdy uzwojenie jest połączone z prostownikiem.

**Przekaźnik rozrusznika (5c).** Przy naciśnięciu węzeł spada do 3,6–5,5 V (spadek na masie przy pracy rozrusznika i słabym akumulatorze), naciśnięcie ~130 ms; przy puszczeniu **+25 … +29,5 V i −19 … −23,5 V w ciągu 1 ms**, potem powrót do ~11 V. Z diodą równoległą napięcie nie przekroczyłoby ~12 V i nie zeszłoby poniżej zera — **przekaźnik nie ma diody (Z25 potwierdzone)**; szpilkę ogranicza iskrzenie na styku przycisku — klucz w ECU (bez iskrzenia) wymaga diody z Zenerem (ECU-PWR-013).

## Sesja z oscyloskopem 30.12.2026 — uzwojenie bez fabrycznego CDI (Paweł, prowadzona krok po kroku)

**Cel:** co uzwojenie wzbudzające daje samo z siebie i czym różni się obrót w przód od cofania. **Układ:** CDI odpięte, czarno-czerwony i zielony na masie silnika, CH1 — czerwono-biały, CH4 — czujnik wału. 16 zapisów CSV i PNG (nazwy na oscyloskopie z dopisanym zerem, np. `uzw_kop_10` = pierwsze kopnięcie); przeliczone dane w `scripts/dane/pomiary_zaplonu.npz`.

| Zapisy | Co | Szczyt uzwojenia | Obroty między wypustami | Wał |
|---|---|---|---|---|
| `uzw_kop` 1–3 | mocne kopnięcie, świeca wkręcona | 45 / 48 / 51 V | 660–920 | 2–3 przejścia wypustu; na końcu odbicie |
| `uzw_rez` 1–3 | jw. z rezystorem 16,3 Ω na uzwojeniu | 13,3 V na rezystorze | 460–890 | 3–4 przejścia |
| `uzw_slabe` 1–4 | słabe kopnięcie | 19–31 V | — | nie przechodzi GMP, w 3 z 4 wał cofa się przez wypust |
| `uzw_przod` 1–2 | tylne koło ręką w przód, bez świecy | 31–33 V | 320–660 | 5–6 przejść |
| `uzw_tyl` 1–2 | tylne koło ręką w tył, bez świecy | 26–29 V | 310–580 | 5–6 przejść wstecz |
| `uzw_rozrusznik` 1–2 | rozrusznik, świeca wkręcona | 40–43 V | 410–800 | 9 i 15 przejść |

- **Napięcie bez obciążenia: ok. 0,046 V na obr/min w szczycie** — przeliczone na 9500 obr/min ok. 440 V, nie 3,5 kV (**Z37 obalone**). Przy kopnięciu uzwojenie samo nie naładuje kondensatora do 250 V; fabryczne CDI podbija napięcie, zwierając i puszczając uzwojenie. Nasze ECU robi to samo (`firmware.md` C.1.5).
- **Uzwojenie jako źródło:** 13,9 Ω i ok. 0,09 H (z pary zapisów bez rezystora i z rezystorem 16,3 Ω; razem z uzwojeniem multimetr pokazał 7,5 Ω).
- **Kierunek:** w przód napięcie w wypuście jest ujemne, przy cofaniu dodatnie. Kolejność impulsów czujnika jest w obu kierunkach ta sama — jak 2.12.2026.
- **Rozrusznik zakłóca czujnik wału:** drgania dają fałszywe końce wypustu; rozwiązane 31.12.2026 w sprzęcie — stały próg ok. 4 V dla końca wypustu (arkusz 4.1 rew. F).
- **Geometria z sygnału, dla MAX9926 z R4109 1 kΩ:** początek wypustu 32,3° przed GMP, koniec 0,4° po GMP — do potwierdzenia tarczą (krok 7).

## Pojemność kondensatora fabrycznego CDI (30.12.2026, O-081)

**Próba na stole — bez wyniku.** Akumulator przez 9,66 kΩ, plus na czerwono-biały + czarno-czerwony + czarny, minus na niebiesko-biały: 12,8 V, a potem 25 V (z kondensatorem 470 µF w szeregu). Napięcie skacze od razu do pełnej wartości, bez łuku; styk sprawdzony. Powód widać w zapisach z 2.12.2026: gdy CDI ładuje kondensator, na niebiesko-białym nie ma śladu tego prądu (średnia z 38 i 11 impulsów, zmiana < 1 V) — prąd ładowania wraca wewnątrz CDI, nie przez przewód cewki.

**Obliczenie z zapisów z 2.12.2026: ok. 2,5 µF, granice 2,1–2,8 µF.** Prąd uzwojenia policzony ze zmierzonego napięcia i napięcia bez obciążenia (pomiar z 30.12.2026; 13,9 Ω, 0,08–0,11 H), pojemność = ładunek / przyrost napięcia w pierwszym impulsie po iskrze. Zapisy przy stałych obrotach: 3000 obr/min 2,3–2,8 µF, 7000 obr/min 2,1–2,7 µF. Rozruch i kopnięcie dają mediany 2,3–3,1 µF, ale z dużym rozrzutem (nierówny ruch wału) — tylko potwierdzenie rzędu wielkości. Wcześniejszy szacunek 1,0–2,4 µF był błędny: zakładał stałe napięcie uzwojenia podczas ładowania.

**Wniosek:** przy 250 V fabryczne CDI ma ok. 78 mJ (66–88 mJ), a dotychczasowe 0,94 µF ECU — 29 mJ. Od 31.12.2026 ECU ma 2,4 µF, czyli 75 mJ (decyzja Pawła 30.12.2026).

**Cewka zapłonowa (poprawka 30.12.2026):** z kształtu impulsu na cewce (7000 obr/min, dopasowanie z błędem 0,3 V) iloczyn L·C = 1,52·10⁻¹⁰ s². Przy 2,5 µF daje to **ok. 61 µH i 1,3 Ω** (54–72 µH dla 2,8–2,1 µF), a nie 170 µH — tamta wartość zakładała 0,94 µF w fabrycznym CDI. Stan z palącym się łukiem na świecy.

## Drgania własne uzwojenia wzbudzającego (30.12.2026, krok 9, O-081, Z70)

**Układ:** stator na stole, bez koła magnesowego; akumulator 12,83 V przez rezystor na czerwono-biały, minus na czarno-czerwony; przewód z rezystorem odrywany ręką; CH1 sonda P4100. W `uzw_drg_5` równolegle druga sonda Rigol na 1X jako dodatkowa pojemność. Szczyty po odjęciu poziomu zera:

| Zapis | Rezystor | Szczyty | Drugi do pierwszego | Pół okresu |
|---|---|---|---|---|
| `uzw_drg_1` | 9,66 kΩ | −23,6 / +6,1 / −4,0 V | 26 % | 5,8 µs |
| `uzw_drg_2` | 9,66 kΩ | −21,8 / +5,6 / −3,8 V | 26 % | 5,5 µs |
| `uzw_drg_3` | 9,66 kΩ | −19,1 / +4,5 / −3,3 V | 24 %, iskrzenie styku na zboczu | 5,8 µs |
| `uzw_drg_4` | 1 kΩ | −142 / +31 / −22 V | 22 %, iskrzenie styku przed szczytem (−189 V) | 6,2 µs |
| `uzw_drg_5` | 9,66 kΩ, z sondą 1X | −17,6 / +5,5 / −3,2 V | **31 %** | 8,5 µs |

- **Uzwojenie:** ok. 87 pF razem z sondą P4100 i 0,07 H przy tych częstotliwościach; sonda 1X dodała ok. 81 pF. Model odtwarza zapisy z błędem 0,08–0,09 V (`scripts/drgania_uzwojenia.py`).
- **Więcej pojemności = słabsze tłumienie.** Przewody i dioda na płytce dodadzą jej jeszcze trochę, więc granica 30 % nie jest dotrzymana.
- **Ważniejsza jest szybkość diody.** S3M (trr 2,5 µs) przewodzi chwilę wstecz i przewód dochodzi do −870 V przy 10 000 obr/min, gorąca jeszcze dalej. Szybka dioda (75 ns): do −593 V bez tłumika, do −517 V z tłumikiem 15 kΩ + 1 nF; granica 600 V (ECU-IGN-027).
