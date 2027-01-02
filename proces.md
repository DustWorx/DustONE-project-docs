# Proces — ECU „Dust ONE"

Fazy, bramki i kryteria odbioru wyrobu. Nic więcej.

**Zasady dyscypliny projektowej nie są już dokumentem.** Arkusz kwalifikacji komponentu, trzy pytania o mechanizm ochronny, analiza scenariuszy rzeczywistej jazdy, rejestracja założeń i wniosków oraz status trójstanowy stanowią instrukcję roboczą stosowaną automatycznie przy każdej propozycji. Paweł widzi **wynik** — wypełniony arkusz przy propozycji komponentu — a nie regułę do utrzymywania.

---

## 1. Podział ról

| Rola | Kto |
|---|---|
| Decyzje produktowe i techniczne, zatwierdzanie komponentów, pomiary na sprzęcie, zatwierdzanie i zamawianie PCB, projekt obudów | **Paweł** |
| Analiza, specyfikacja, dokumentacja, schematy i netlisty, projekt PCB (decyzja 23.12.2026), kod, przygotowanie decyzji do zatwierdzenia | **Claude** |
| Niezależny przegląd funkcji krytycznych | Paweł i kolega po fachu — schemat i płytka przejrzane 27.12.2026 bez uwag (O-057) |

Analiza wspierana modelem językowym nie jest niezależnym przeglądem ludzkim. Dotyczy to także obu dotychczasowych audytów.

**Zasady pierwotne przywrócone 29.11.2026** (zasady procesu nr 3 i 6 z 2026-08-31, utracone przy konsolidacji 15.10.2026; pozostałe 15 zasad jest w `CLAUDE.md` i w tym dokumencie):
- **ECU jest komponentem wiodącym** — HMI i aplikację desktop projektuje się względem interfejsów ECU (protokoły, dane, stany), nie odwrotnie.
- **Nic nie trafia do implementacji bez zatwierdzonej specyfikacji** — kod firmware i aplikacji powstaje dopiero na podstawie specyfikacji zatwierdzonej przez Pawła.

---

## 2. Fazy

| Faza | Zakres | Status |
|---|---|---|
| 0 | Wymagania (ECU + HMI + aplikacja) | ⬜ **otwarta** — **od 4.12.2026 brak wymagań bez wartości blokujących G0** (ECU-IGN-019 ustalone — mechanizm kierunku, decyzja Pawła). **G0 pozostaje otwarta — reguła nadrzędna stosowana dosłownie (decyzja Pawła 4.12.2026):** zamknie się dopiero po zamknięciu wszystkich pozycji P0 i bezpieczeństwa z listy „Co blokuje bramkę G0” (`otwarte.md`), także ich mechanizmu i dowodu; obwiednia środowiskowa (O-046) i budżet wykonalności (O-067) zamknięte 26.11.2026 |
| 1 | Architektura systemu | ⚠️ warunkowo — brak diagramu elektrycznego |
| 2-ECU | Projekt szczegółowy sprzętu ECU | 🔶 **w toku** (stan 31.12.2026) — schemat: arkusze narysowane: 24 (sprawdzone przez Pawła: 24, do przeglądu: 0); do narysowania: brak (`schemat/README.md`; licznik sprawdza `scripts/kontrola.py`); złącza wybrane (J8101 AMPSEAL 35, J3101 MX150L — O-030); **lista materiałowa — etap zamknięty 23.12.2026 (decyzja Pawła):** `schemat/wynik/ECU-BOM.xlsx` z `scripts/bom.py`, zamienniki dla pozycji o słabej dostępności, koszty i zakup prowadzi Paweł; **schemat — etap zamknięty 23.12.2026:** wszystkie 24 arkusze sprawdzone przez Pawła, także poprawka ESD (O-077); projekt płytki ECU zamknięty 27.12.2026 (decyzja Pawła), wiersz 4; **przegląd całego schematu 21.12.2026** (`schemat/PRZEGLAD.md`: 3 etykiety poprawione, nowe O-076 i Z62) i **wytyczne PCB** (`schemat/PCB.md`); niezależny przegląd (O-057) — wykonany 27.12.2026 przez Pawła i kolegę po fachu, na razie bez uwag; **31.12.2026: zmiana zapłonu (O-081) — arkusze 3.1, 3.3 i 4.1 zmienione, a 2.2, 3.2 i 9.1 z nowymi opisami — wszystkie sprawdzone przez Pawła; przegląd zmiany przez drugiego inżyniera bez uwag; 1.01.2027: procesor we wszystkich wariantach STM32G474VET3 z LCSC (decyzja Pawła, płytka bez zmian) — arkusze 2.1 i 2.2 z nowym opisem sprawdzone; przełącznik zasilania HMI: bezpiecznik 0,75 A, nowy tranzystor i rezystor bramki na tych samych polach — arkusz 5.4 rew. F sprawdzony; 1.01.2027: kondensator C6103 przy transceiverze CAN do masy (decyzja Pawła) — arkusz 6.1 rew. J sprawdzony, płytka i pliki produkcyjne od nowa** |
| 2-HMI | Projekt szczegółowy sprzętu HMI | ⚠️ warunkowo — drzewo zasilania, drabinka przycisków. **Od 31.12.2026 w toku, przed resztą firmware (decyzja Pawła)** — płytki ECU i HMI idą w jednym zamówieniu. Własna płytka z układem graficznym BT818Q-R, pamięcią 32 MB i gołym panelem RVT35HITNWC00-B zamiast gotowego modułu (O-082). **Obliczenia wykonane 31.12.2026** (rysowanie i pamięć graficzna, start panelu, zasilanie, piny — O-082). Procesor STM32G474VET3 (decyzja Pawła 1.01.2027). **Układy zasilania, podświetlenia, pamięć i czujniki wybrane 31.12.2026** (`produkt.md` 8.4). **Złącza wybrane 31.12.2026** (`produkt.md` 8.5). **Dławik podświetlenia dobrany, pętla zasymulowana 31.12.2026** (`scripts/podswietlenie.py`). **Schemat: arkusze HMI narysowane: 9 (sprawdzone przez Pawła: 9, do przeglądu: 0); do narysowania: brak** (`schemat/README.md`, `schemat/wynik/HMI-schemat.pdf`). **Lista materiałowa HMI gotowa 1.01.2027** (`schemat/wynik/HMI-BOM.xlsx`, 69 pozycji). **Płytka: etap 1 (obrys 67 × 60 mm, 4 warstwy, rozmieszczenie) przyjęty przez Pawła 1.01.2027; etap 2 (ścieżki) poprowadzony od nowa 2.01.2027 po uwadze Pawła, przyjęty tego samego dnia** (`pcb/README.md`, rozdz. „Płytka HMI”). **Wyjście na głośniczek dodane 2.01.2027 (decyzja Pawła):** arkusze H9, H2 i H3 oraz płytka przyjęte przez Pawła 2.01.2027. **Pliki produkcyjne gotowe 2.01.2027** (`pcb/produkcja/HMI/`). **Dalej: wydruk 1:1 z ekranem i złączami w ręku, zamówienie i obudowa (Paweł).** **Do zrobienia w tym etapie: UI/UX ekranu — wygląd, menu, ikony, treść komunikatów, dźwięki (O-083, decyzja Pawła 2.01.2027), przed kodem ekranu.** Bez makiety z kupionym modułem |
| **2-FW** | **Specyfikacja funkcjonalna firmware** | 🔶 **w toku** (wznowione 27.12.2026) — zapisane: A, B, C.1 (przebudowa 25.11.2026), C.3, D.1–D.4, E.1 (diody serwisowe, 2.12.2026), **E.2 (diagnostyka, 29.12.2026)**, **E.3 (kody usterek według UDS, 30.12.2026)**, F, H, I (I.3 — konfiguracja procesora ze schematu; I.4–I.6 — podział pracy procesora, przeciążenie, odzyskiwanie, 30.12.2026), J (HMI: stany, nadzór, funkcje, ustawienia, plik układu — 2.01.2027), K (27.11.2026). C.2 dla wariantu A gotowe 27.12.2026 (mapa startowa Bety, ogranicznik obrotów, wolne obroty, korekty od temperatury). **Zasada zapłonu napisana od nowa 30.12.2026** (C.1.2–C.1.12, decyzje Pawła): synchronizacja impulsami uzwojenia, ładowanie przez ECU, iskra na końcu wypustu przy każdej wątpliwości; wzorzec w `scripts/zaplon.py`; dostosowana 31.12.2026 do zmienionych arkuszy 3.1, 3.3 i 4.1 (O-081). **G (kalibracja) gotowe 2.01.2027.** Otwarte: C.2 dla B/C; wygląd ekranu i menu — O-083, wiersz 2-HMI |
| 2-Desktop | Aplikacja desktop i protokoły komunikacji | 🔶 **w toku** (stan 27.11.2026) — przypadki użycia i wymagania aplikacji (O-052), znaczenie komend USB i CAN (O-043, `firmware.md` K). Zostaje: lista ramek DBC i zmiennych A2L, format pakietu aktualizacji, projekt aplikacji |
| 3 | Prototyp funkcjonalny — **wyłącznie płytki dev, sygnały symulowane** | ⬜ |
| 4 | Projekt PCB i wytyczne EMI | 🔶 **w toku** (27.12.2026) — **projekt płytki ECU zamknięty 27.12.2026 (decyzja Pawła)**; Claude w KiCad (`pcb/README.md`); etap 1 (footprinty, sieci, reguły, rozmieszczenie 80 × 112 mm, opisy, modele 3D) sprawdzony przez Pawła 24.12.2026; **etap 2 (ścieżki, 6 warstw) sprawdzony przez Pawła 26.12.2026; footprinty porównane z rysunkami producentów 26–27.12.2026**; **etap 3 (pliki produkcyjne, STEP) wykonany 27.12.2026** — `pcb/produkcja/`, producent JLCPCB (decyzja Pawła), możliwości sprawdzone; **przegląd O-057 wykonany 27.12.2026, na razie bez uwag**; **zamówienie wstrzymane 30.12.2026 — zmiana płytki przy uzwojeniu wzbudzającym (O-081); pomiary i decyzje Pawła zapadły 30–31.12.2026, schemat sprawdzony przez Pawła; płytka zmieniona 31.12.2026 i sprawdzona programami, pliki produkcyjne od nowa; płytka przyjęta przez Pawła 31.12.2026; przegląd zmiany przez drugiego inżyniera wykonany 31.12.2026 bez uwag (bramka G2, O-057), płytki można zamawiać; zamówienie czeka na płytkę HMI — jedna wysyłka (decyzja Pawła 31.12.2026)**; **płytka HMI: rozmieszczenie przyjęte 1.01.2027, ścieżki od nowa 2.01.2027, przyjęte przez Pawła; z głośniczkiem przyjęta 2.01.2027, pliki produkcyjne HMI gotowe 2.01.2027** |
| 5 | Firmware produkcyjny | ⬜ |
| 6 | Montaż na docelowym PCB, bring-up, testy elektryczne | ⬜ |
| 7 | Aplikacja desktop — implementacja finalna | ⬜ |
| 8 | Integracja i pierwsze testy na motocyklu | ⬜ |
| 9 | Walidacja terenowa | ⬜ |
| 11 | **Dokumentacja i instrukcja użytkownika** — na samym końcu, po walidacji (decyzja Pawła 4.12.2026); m.in. ostrzeżenie o braku blokady rozrusznika na biegu (`firmware.md` L2) | ⬜ |

**Jedna rewizja płytek (decyzja Pawła 4.12.2026; Fazy 10, 12 i 13 usunięte z procesu, Faza 11 — tylko dokumentacja i instrukcja).** Numer 10 pozostaje dla rewizji B poza planem. Wszystkie płytki projektujemy tak, żeby pierwsza rewizja była ostateczna — stąd pełny przegląd przed zamówieniem (O-051) i niezależny przegląd na bramce G2 (O-057). **Rewizja B tylko jako ostateczność**, gdy w Fazie 6, 8 albo 9 wyjdzie błąd płytki — wtedy poprawka błędów, nie nowa faza rozwoju.

**Rozgraniczenie Fazy 3 i 5:** Faza 3 dowodzi, że **logika sterowania jest poprawna** — to można zrobić na płytce dev. Faza 5 dokłada wszystko, czego na płytce dev sprawdzić się nie da: drivery mocy, zarządzanie zasilaniem, bootloader. Kod z Fazy 3 nie jest wyrzucany, jest rozszerzany.

**Zasada kolejności:** pełny dobór sprzętu i projekt aplikacji **przed** prototypowaniem. Płytki deweloperskie nie mają zabezpieczeń przepięciowych, więc podłączenie do pracującego silnika grozi uszkodzeniem.

⚠️ **Korekta po drugim audycie:** zasada późnej integracji **nie zabrania pasywnej charakterystyki fabrycznego motocykla**. Pomiary na motocyklu sterowanym fabrycznym układem są dopuszczone od razu; były pozycją o najwyższym priorytecie (O-001) i zostały wykonane 30.11–2.12.2026 (zostaje krok 7 — kąt zbocza VR) — poprzedni plan odkładał dane wejściowe za decyzje, które od nich zależą.

---

## 3. Bramki jakości

Nadrzędne wobec bramek poszczególnych faz.

> **Reguła nadrzędna: jedna otwarta pozycja P0 albo jedna otwarta pozycja bezpieczeństwa oznacza NO-GO.**
>
> **Stosowana dosłownie (decyzja Pawła 4.12.2026):** pozycja jest otwarta, dopóki nie ma wszystkich trzech statusów (decyzja, mechanizm, dowód) — także wtedy, gdy jej mechanizm i dowód powstają w późniejszych fazach. Warunki bramek G1–G5 nie wymagają zamkniętej G0, więc prace kolejnych faz idą dalej.

| Bramka | Warunek GO |
|---|---|
| **G0 — Wymagania** | Zakres MVP zamrożony, wymagania z identyfikatorami, wartościami i metodą weryfikacji, zatwierdzone kryteria odbioru wyrobu, obwiednia środowiskowa i elektryczna, budżet wykonalności |
| **G1 — Architektura** | Zasilanie, bezpieczeństwo, wejścia i wyjścia, protokoły i warianty spójne. Stan bezpieczny zdefiniowany per wyjście, analiza niezależności mechanizmów ochronnych wykonana |
| **G2 — Projekt szczegółowy** | Schemat, macierz pinów i DMA, BOM z pełnymi numerami i arkuszami kwalifikacji, analiza najgorszego przypadku, wiązka, FMEA. **Przed wydaniem PCB: niezależny przegląd ludzki toru energii, odcięcia i synchronizacji** |
| **G3 — Implementacja firmware** | Punkty A–J kompletne w zakresie MVP, interfejsy zamrożone, testy zdefiniowane i wykonane na stanowisku, standard kodowania i analiza statyczna wdrożone, build odtwarzalny |
| **G4 — Wydanie PCB i integracja z silnikiem** | Kontrola elektryczna, przegląd projektu, testowalność, termika, lista kontrolna EMC, **zaliczona próba na stole (3.1)**. Aktywna integracja nowego ECU dopuszczona dopiero tutaj |
| **G5 — Walidacja w pojazdzie** | Testy wstrzykiwania usterek i stanu bezpiecznego zaliczone, środowisko i czytelność potwierdzone w rzeczywistym enduro |

**Żadna bramka nie służy do pierwszego ustalania podstawowych parametrów bezpieczeństwa.** Próby terenowe potwierdzają wymagania, nie ustalają ich.

---

### 3.1 Próba na stole przed podłączeniem do motocykla (decyzja Pawła 29.12.2026)

**ECU nie jest podłączane do motocykla, dopóki każdy punkt nie jest zaliczony i zapisany.** Dotyczy wszystkich funkcji ECU, najpierw zapłonu.

| # | Próba | Zaliczone, gdy |
|---|---|---|
| 1 | **Elementy toru zapłonu:** czas wyłączania Q3103, napięcie na przewodzie uzwojenia (≤ 600 V), znak napięcia na końcu wypustu (Z67), prąd D3107 i tyrystora z cewką RC01 IG5128, prąd bramki, zapas 380 V przy 7 i 12 V (O-080) | w granicach kart i `scripts/blok_cdi.py` |
| 2 | **Program w C i wzorzec `scripts/zaplon.py`** na tych samych zapisach | ta sama decyzja w każdym obrocie, chwila iskry w ±5 µs |
| 3 | **Nagrane sygnały Bety z generatora:** kopnięcia, słabe kopnięcia, rozrusznik, koło ręką w przód i w tył, 1500–9600 obr/min | iskry jak w `firmware.md` C.1.4 i C.1.8; przy cofaniu 0 iskier |
| 4 | **Obroty 0–10 500 i z powrotem, przegazówki, zablokowane koło** z modelu wału | granice ECU-IGN-022, 0 fałszywych kodów |
| 5 | **Usterki** z tabeli `firmware.md` C.1.6, pojedyncze i trwałe, każda przy kilku obrotach | żadnej iskry w złym miejscu, iskra wraca sama |
| 6 | **Przerwania pracy:** kill, reset, zanik zasilania, 7 V, aktualizacja | 0 nieplanowanych iskier (A13) |
| 7 | **Najmniejszy sygnał czujnika wału** każdej sztuki | początek wypustu 0,33–1,24 V, koniec 3,4–4,6 V; przy 2,2 V koniec milczy (ECU-SEN-020) |
| 7a | **Czujnik przechyłu** każdej sztuki: sześć położeń (`firmware.md` G.3, krok 1) | zero ≤ 0,3 g, czułość 0,85–1,15, zapis w ECU (ECU-SAF-036) |
| 8 | **Pozostałe funkcje ECU:** rozrusznik, pompa i ich blokady, światła, wentylator, czujniki, CAN i HMI, USB, uśpienie, usterki K1–K4 | testy T-xxx z fazą 6 w `wymagania.md` rozdz. 20 |

Generator musi oddać oba sygnały naraz: czujnik wału i uzwojenie wzbudzające, które ECU zwiera (źródło z rezystancją i indukcyjnością uzwojenia).

---

## 4. Kryteria odbioru wyrobu MVP-A

**Status: zatwierdzone przez Pawła 25.10.2026, kryterium po kryterium (O-050).** Bramki opisują fazy, a te kryteria opisują wyrób. A4 uzupełnione o granicę bezwzględną 25.10.2026 (O-007).

Wyrób uznaje się za gotowy, gdy **wszystkie** poniższe są spełnione i udokumentowane:

| # | Kryterium | Wartość | Dowód |
|---|---|---|---|
| A1 | Rozruch kickstarterem na zimnym silniku | ≤ 3 kopnięcia, 10 prób z rzędu | Protokół z Fazy 8 |
| A2 | Rozruch kickstarterem na rozgrzanym silniku | ≤ 2 kopnięcia, 10 prób | jw. |
| A3 | Praca ciągła w całym zakresie obrotów bez przerw w zapłonie | 800–10 000 obr/min | Rejestracja przerw |
| A4 | Dokładność momentu zapłonu | wg ECU-IGN-002 (≤ 1,0° w 99,9 %) **oraz za wcześnie ≤ 2°, przekroczenia najwyżej 2 na 100 obrotów (ECU-IGN-022), najpóźniej w GMP (ECU-IGN-045)**; w rozruchu iskra w GMP (ECU-IGN-019) | T-IGN-002, T-IGN-019, T-IGN-022, T-IGN-045 |
| A5 | Każdy mechanizm klasy K4 zweryfikowany wstrzykiwaniem usterki | 100% pozycji | Protokoły T-SAF-* |
| A6 | Pobór prądu w uśpieniu | ECU ≤ 150 µA, zestaw ≤ 250 µA (bilans: ≤ 134,0 / ≤ 199,0 µA — `produkt.md` 6.1 i 8.1, 1.01.2027) | T-PWR-001, T-PWR-002 |
| A7 | Przejazd terenowy bez usterki krytycznej i bez fałszywego odcięcia | **10 godzin** pracy silnika w terenie | Log czarnej skrzynki |
| A8 | Temperatura wewnątrz obudów w granicach klas komponentów z marginesem SYS-ENV-003b | **Komora klimatyczna +50 °C otoczenia** (SYS-ENV-003, zmiana 1.11.2026) oraz **dane z czujników temperatury ECU z przejazdu A7**; w miejscu akcelerometru **≤ 100 °C** (Z17); żadne zadziałanie progu T3 (ECU-SAF-020) | Protokół z komory + log |
| A9 | Czytelność wyświetlacza w pełnym słońcu | wg HMI-UI-005 | T-UI-005 |
| A10 | Pełny cykl: strojenie mapy, zapis, aktualizacja firmware ECU i HMI, powrót do pracy, **w tym przerwanie aktualizacji w losowym momencie** | bez utraty spójności danych; ECU zawsze startuje | T-COM-005b, T-COM-006, T-BTL-003 |
| A11 | Pozycje P0 otwarte | **zero** | `otwarte.md` |
| A12 | Ryzyka o wpływie wysokim | zamknięte dowodem albo **świadomie zaakceptowane na piśmie** | `otwarte.md` |
| **A14** | **Rozruch kopnięciem przy bardzo słabym akumulatorze** — zasilacz 7 V na złączu ECU zamiast akumulatora (ECU-IGN-021) | **≤ 5 kopnięć**, 10 prób | Protokół z Fazy 8 |
| **A15** | **Zero fałszywych wywrotek, w tym na hopach** (ECU-SAF-005) | przejazd A7 zawiera hopy; zero zadziałań | Log kąta i przyspieszenia z czarnej skrzynki |
| **A13** | **Brak nieplanowanej iskry** w żadnym scenariuszu: reset, zanik zasilania, kill switch, utrata synchronizacji, aktualizacja firmware, ruch wsteczny wału | zero zdarzeń | Protokoły T-AUD-03, T-AUD-05, T-AUD-10 |

**A7 jest kryterium najtrudniejszym i celowo takim pozostaje.** Dziesięć godzin realnej jazdy wyłapie to, czego nie wyłapie żadne stanowisko: zakłócenia, wibracje, błoto, temperaturę, zachowanie kierowcy. Jeśli któregokolwiek z pozostałych kryteriów nie da się zmierzyć przed A7, znaczy to, że A7 przyszło za wcześnie.

**A13 dopisane po drugim audycie.** Nieplanowana iskra pod przypadkowym kątem jest skutkiem kilku niezależnych mechanizmów awarii i żadne z pozostałych kryteriów jej nie obejmuje.

---

## 5. Plan prac

Kolejność wynika z jednej reguły: **dane wejściowe przed decyzjami, które od nich zależą.**

| Etap | Zakres | Co rozstrzyga |
|---|---|---|
| **0** | Repozytorium i baseline, uczciwe statusy, korekta potwierdzonych błędów zapisu | Utrwalenie stanu — **wykonane 13.10.2026** |
| **1** | **Triaż zapłonu i oględziny na motocyklu** (`measurements/triaz-zaplonu.md`) | Czy driver zapłonu i cała architektura ładowania cewki zostają w projekcie — **wykonane 15.10.2026: zapłon nie jest indukcyjny, przyjęte AC-CDI** |
| **2** | Pełna sesja pomiarowa i naprawa założeń fizycznych | Topologia zapłonu, kąt odniesienia, budżet latencji, przebieg uzwojenia wzbudzającego względem GMP (AC-CDI) — **wykonane 30.11–2.12.2026 (decyzje 2.12.2026); zostaje krok 7 na prototypie, z tarczą z wydruku** |
| **3** | Zamknięcie G0 | Obwiednia środowiskowa, granica błędu kąta, polityka live tuningu, wymagania bootloadera i wybudzania, budżet wykonalności, zamiennik IMU (**wybrany 25.10.2026: AIS2IH**, warunek Z17) — **w toku: brak wymagań bez wartości blokujących G0 (4.12.2026); G0 otwarta do zamknięcia pozycji P0 i bezpieczeństwa (rozdz. 2)** |
| **4** | Architektura, schemat, G1 i G2 | Tor energii AC-CDI, logika odcięcia, niezależne ograniczenie wyzwalania tyrystora (ECU-IGN-005), wiązka, EMC, termika. **Niezależny przegląd ludzki przed PCB** — **schemat ECU zamknięty 23.12.2026, projekt płytki ECU zamknięty 27.12.2026 (decyzja Pawła) (wiersz 4 w rozdz. 2), pliki produkcyjne gotowe 27.12.2026, przegląd O-057 wykonany 27.12.2026 bez uwag (Paweł i kolega po fachu); zmiana zapłonu (O-081) przyjęta przez Pawła 31.12.2026, przegląd drugiego inżyniera tego samego dnia bez uwag** |
| **5** | Dokończenie punktu C, punkt D, punkt H, protokoły | Rozruch i synchronizacja, struktura map, bootloader, komunikacja — **dla wariantu A wykonane 2.01.2027**; zostaje C.2 dla B/C i UI/UX ekranu (O-083) |
| **6** | Stanowisko i G3 | Wstrzykiwanie usterek, standard kodowania, odtwarzalny build |

---

### 5.1 Wyposażenie pomiarowe i założenia budżetowe (O-051, decyzje Pawła 25.10.2026)

**Budżet i zakupy prowadzi Paweł.** Ten rozdział zapisuje tylko skutki techniczne.

| Przyrząd | Do czego | Stan |
|---|---|---|
| Rigol DHO804 (4 kanały, 70 MHz) | Oscylogramy zapłonu, VR, zasilania | jest |
| 3× sonda P4100 100:1 / 2 kV | Uzwojenie wzbudzające, pierwotne cewki, uzwojenie ładujące | do kupienia |
| Multimetr, miernik µA | Rezystancje, pobór w uśpieniu (T-PWR-001/002) | jest |
| ST-LINK na płytce Nucleo | Programowanie i debugowanie przez SWD | jest |
| Zasilacz laboratoryjny 0–30 V / 5 A | 7 V (A14), 18 V, −14 V (zamiana przewodów), zapady | do kupienia |
| **Symulator VR na Nucleo z DAC**, od 30.12.2026 także z sygnałem uzwojenia wzbudzającego | Próba na stole (3.1): obroty, hamowanie wału, zakłócenia, nagrane sygnały Bety, **wyjście cyfrowe „prawdziwego kąta” jako niezależne odniesienie** | do zbudowania |
| **Stanowisko zakłóceń** (O-039, 11.11.2026): fabryczna cewka RC01 IG5128 z iskrownikiem, makieta wiązki wg `produkt.md` 4.4.1, przekaźniki jako obciążenia indukcyjne, symulator VR z wyjściem analogowym do 100 V szczytowo | SYS-ENV-011: 0 fałszywych i 0 zgubionych zboczy na 10 mln, zero resetów | do zbudowania |
| **Generator ESD własny** (O-039, 11.11.2026): moduł WN do ~10 kV, rezystor ładujący ~100 MΩ, kondensator WN 150 pF, 330 Ω z kilku rezystorów szeregowo, końcówka kulista; sonda WN 1000:1; **zapalarka piezoelektryczna** do prób przesiewowych | SYS-ENV-012 | do zbudowania |
| **Tarcza z wydruku (180 kresek) i 2 czujniki szczelinowe z komparatorem** (zamiast enkodera — decyzja Pawła 27.12.2026) | Początek i koniec wypustu, jakie widzi ECU, w całym zakresie obrotów (ECU-IGN-037, `measurements/pomiar-wzbudzajacego.md` krok 7) | do zrobienia (Paweł; plik do druku Claude) |
| **Miernik nasłonecznienia (W/m²), luksomierz do ≥ 100 klx, termopara K** (O-034, 11.11.2026) | Gotowe HMI w słońcu: temperatura szkła panelu (SYS-ENV-003a), jasność i czytelność przy 80 klx (HMI-UI-005) | do kupienia (Paweł) |
| Adapter USB-CAN (typu CANable) | Podgląd i wstrzykiwanie ramek — **niezależny od ECU** | do kupienia |
| STEVAL-MKI218V1 + STEVAL-MKI109D | Drgania w miejscu montażu (O-047) | do kupienia |
| Własna komora grzewcza **do +85 °C, z nawilżaniem** (od 26.11.2026) | A8, SYS-ENV-003 strona gorąca (+50 °C), progi ECU-SAF-020; cykle +85/+80 °C (SYS-ENV-014), nagrzewanie przed zanurzeniem (SYS-ENV-015), +55 °C / 93 % (SYS-ENV-016) | do zbudowania |
| Zamrażarka ≤ −18 °C | Strona zimna cykli SYS-ENV-014 (poniżej −18 °C bez próby — ryzyko przyjęte 26.11.2026) | do zapewnienia (Paweł) |
| Rejestrator temperatury i wilgotności do 100 % RH, wiadro wody z lodem z termometrem | SYS-ENV-015, SYS-ENV-016 | do kupienia (Paweł) |
| Myjka ciśnieniowa z podgrzewaniem ≥ 8 MPa / 80 °C (wypożyczenie) albo laboratorium | IPX9K HMI (SYS-ENV-005) | do zapewnienia (Paweł) |
| Termopary z rejestratorem, luksomierz | A8, A9 | do kupienia |

**Pomiar kąta zapłonu (wymóg O-051):** na stanowisku odniesieniem jest **wyjście kąta z symulatora VR**, które nie przechodzi przez kondycjoner ECU. Przy 10 000 obr/min 1° to 16,7 µs, a oscyloskop i timery dają rozdzielczość w nanosekundach, więc niepewność toru jest o rzędy wielkości mniejsza od granicy ECU-IGN-022. **Na silniku** niezależne odniesienie to lampa stroboskopowa z tarczą kątową (niepewność rzędu 0,5–1°). Wystarcza do porównania z fabrycznym CDI, **nie** do dowodu granicy 1°. Granicę dowodzi stanowisko.

**Świadomie przyjęte luki w dowodach:**
- **−40 °C (SYS-ENV-003) bez pomiaru.** Zamrażarka daje ok. −20…−30 °C. Dolna granica wykazywana analizą klas temperaturowych elementów (SYS-ENV-003b)
- **EMC bez laboratorium akredytowanego** (decyzja 18.10.2026, SYS-ENV-010)
- **ESD generatorem własnym, bez kalibracji** (decyzja Pawła 11.11.2026, SYS-ENV-012) — kształt impulsu odbiega od normy przez pasożyty; wyłącznie wyładowania przez powietrze
- **Jedna iteracja PCB.** Warunek: pełny przegląd schematu i płytki przed zamówieniem, w tym niezależny przegląd ludzki toru zapłonu i odcięcia (O-057)

## 6. Dokumenty

| Plik | Zawartość |
|---|---|
| `produkt.md` | Co budujemy i jak: zakres, warianty, decyzje sprzętowe z uzasadnieniami, komponenty, zasilanie, złącze, uśpienie, HMI, budżety, obudowy, obwiednia |
| `wymagania.md` | Wymagania z wartościami i metodą weryfikacji + tabela pokrycia od wymagania do dowodu |
| `firmware.md` | Specyfikacja funkcjonalna firmware, punkty A–K |
| `otwarte.md` | **Jedyny rejestr pozycji otwartych** — jedna przestrzeń identyfikatorów, trzy statusy, założenia, ryzyka zaakceptowane świadomie |
| `proces.md` | Ten plik |
| `HISTORIA.md` | Jedna linia na zmianę merytoryczną, najnowsze u góry |
| `CLAUDE.md` | Zasady pracy Claude i tabela narzędzi |
| `schemat/` | Schemat ECU jako kod (arkusze, generator, PDF i netlista) — tabela arkuszy w `schemat/README.md`, słownik skrótów w `schemat/SKROTY.md` |
| `diagrams/` | Architektura systemu, łańcuch odcięcia, zatrzask K4 |
| `measurements/` | Procedury pomiarowe i wyniki |
| `audit/` | Otrzymane raporty audytowe w formie dostarczonej |
| `scripts/` | Kontrola spójności (`kontrola.py`), liczniki i modele obliczeniowe — lista w `CLAUDE.md` |
| — | Dokumentacja przed konsolidacją (odpowiedzi na oba audyty, dawny dokument główny, nieaktualna specyfikacja Fazy 3) została na gałęzi `Old-docs` tego repozytorium i nie jest rozwijana |

**Historii zmian nie prowadzimy w treści dokumentów — nosi ją repozytorium.** Baseline przy bramce jest znacznikiem w repozytorium, nie wpisem w tabeli.
