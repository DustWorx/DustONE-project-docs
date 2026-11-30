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
