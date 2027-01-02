# Firmware — specyfikacja funkcjonalna

Specyfikacja zachowania firmware ECU. Punkt A (maszyna stanów) i B (bezpieczeństwo, macierz usterek) zamknięte; C.1 (trigger) zamknięty i **wymaga ponownego przeglądu** po rozstrzygnięciu pozycji O-001 i O-005. C.2 dla wariantu A i diagnostyka (E) gotowe 27.12.2026, podział pracy procesora (I) 30.12.2026, kalibracja (G) i HMI (J) 2.01.2027; otwarte C.2 dla B/C, a wygląd i menu ekranu jako O-083; K (znaczenie komend USB i CAN) rozpisany 27.11.2026.

Wymagania w `wymagania.md`, sprzęt w `produkt.md`, pozycje nierozstrzygnięte w `otwarte.md`.

---

## A. Maszyna stanów ECU

Firmware w każdej chwili znajduje się w dokładnie jednym zdefiniowanym stanie. Stan określa, które wyjścia są aktywne, jakie zadania są wykonywane i jakie zdarzenia mogą go zmienić.

### A.1 Stany

| Stan | Opis | Wyjścia mocy | Pobór |
|---|---|---|---|
| **UŚPIENIE** | **Zmienione 18.10.2026 — architektura INH** (`produkt.md` rozdz. 6). PMIC w STANDBY — IGN niski z INH TJA1043 (od 1.11.2026); procesor, pamięć i czujniki **bez zasilania**. Czuwa tylko TJA1043 w trybie Sleep, zasilany z akumulatora: wzorzec wybudzenia na magistrali i zbocze na pinie WAKE | Wszystkie wyłączone poza zasilaniem HMI (przełącznik domyślnie załączony, ECU-PWR-011) | ≤ 133 µA (bilans `produkt.md` 6.1) |
| **WYBUDZANIE** | Stan przejściowy. **Pełny start firmware** (RAM nie przetrwał uśpienia): uruchomienie watchdoga, odczyt flag Pwon i źródła wybudzenia z ERR_N, zapis przyczyny wybudzenia do logu, odtworzenie stanu z pamięci nieulotnej, wybudzenie HMI, **obsługa PMIC (stan DIAGNOSTIC ≤ 512 ms), załączenie zasilania czujników VSOUT1**, odczekanie na start czujników i ustalenie się progu adaptacyjnego MAX9926 (~1–2 ms), wczytanie konfiguracji i map. Szczegóły: A.4 | Wszystkie wyłączone | — |
| **GOTOWOŚĆ** | Silnik nie pracuje, system czuwa. HMI aktywne. Prime pompy paliwa. Oczekiwanie na obroty lub przycisk startu | Pompa (prime), światła wg ustawień | ~320 mA |
| **ROZRUCH** | Wał się kręci, obroty poniżej progu pracy samodzielnej. Osobna strategia: wzbogacenie, inne wyprzedzenie zapłonu. **Rozrusznik pracuje równolegle z tym stanem** (jeśli rozruch elektryczny), nie przed nim — ECU generuje iskrę w trakcie kręcenia | Zapłon, wtrysk (mapa rozruchowa), pompa, rozrusznik (warunkowo) | — |
| **PRACA** | Silnik pracuje samodzielnie. Pełna funkcjonalność: mapy, korekty, rev limiter, wentylator, logowanie | Wszystkie wg logiki | — |
| **ZATRZYMYWANIE** | Kontrolowane wyłączenie: odcięcie zapłonu i wtrysku, wyłączenie pompy, dokończenie zapisu logów | Wygaszane sekwencyjnie | — |
| **AWARIA** | Wykryto błąd krytyczny. Zachowanie zależne od rodzaju błędu (patrz punkt B) | Wg strategii awaryjnej | — |

### A.2 Decyzje (2026-08-31)

| # | Decyzja | Ustalenie |
|---|---|---|
| A.1 | **Timeout uśpienia ECU** | 30 minut bez pracy silnika i bez interakcji użytkownika |
| A.2 | **Timeout wyświetlacza HMI** | 3 minuty bez interakcji i bez pracy silnika — podświetlenie gaszone, HMI w trybie niskiego poboru. Wciśnięcie przycisku natychmiast przywraca ekran bez restartu systemu. Powód: bez podświetlenia HMI bierze 90 zamiast 208 mA, więc na 30 min czuwania zużywa 51 zamiast 104 mAh (`scripts/hmi_szyny.py`; akumulator enduro ma 2-4 Ah) |
| A.3 | **Prime pompy paliwa** | 2 s przy przejściu w stan GOTOWOŚĆ (po wybudzeniu). Bezwarunkowy — zgodnie z praktyką fabryczną. Dotyczy wyłącznie konfiguracji TPI/TBI |
| A.4 | **Czujnik ciśnienia paliwa** | **Odrzucony.** Fabryczne systemy TPI/TBI go nie mają (regulator mechaniczny, założenie stałego ciśnienia). Dawałby przewagę diagnostyczną (zużyta pompa, zapchany filtr, wykrycie zubożenia mieszanki), ale kosztem ostatniego wolnego pinu złącza i ~150-350 PLN. Do ewentualnego powrotu w przyszłej wersji |
| A.5 | **Wejście w stan AWARIA** | Tylko usterki krytyczne. Pozostałe → praca kontynuowana z ostrzeżeniem na HMI i wpisem do logu diagnostycznego. Klasyfikacja usterek — B.1 i B.2 |
| A.6 | **Próg ROZRUCH → PRACA** | 600-800 obr/min (wartość robocza, do korekty podczas testów na finalnym motocyklu — Faza 8) |
| A.7 | **Zachowanie po resecie watchdoga** | **ZMIENIONE 12.09.2026 po audycie (F-005).** Pełny reset ECU, wyjścia w stan bezpieczny, a następnie **ZATRZASK** — wyjścia pozostają zablokowane do zatrzymania wału **i świadomego odblokowania przez kierowcę**. Wcześniejszy zapis dopuszczał samoczynne złapanie silnika z rozpędu, co audyt słusznie zakwestionował. Zatrzask obejmuje też brown-out i wykrycie wywrotki. Szczegóły: `documentation/plan-naprawczy-audyt.md` rozdz. 9.2 na gałęzi `Old-docs` |
| A.8 | **Zabezpieczenie przed pętlą resetów** | Licznik resetów watchdoga w pamięci nieulotnej. **3 resety w krótkim czasie → stan AWARIA z komunikatem na HMI, koniec prób startu.** Zapobiega cyklowi reset→start→zawieszenie→reset przy trwałej przyczynie awarii. Okno czasowe i sposób kasowania licznika — do doprecyzowania przy rozpisywaniu punktu B |

### A.3 Tabela przejść między stanami

| Ze stanu | Zdarzenie | Do stanu |
|---|---|---|
| UŚPIENIE | Trigger / przycisk startu / aktywność CAN (od 12.12.2026 bez podłączenia USB — port izolowany) | WYBUDZANIE |
| WYBUDZANIE | Inicjalizacja zakończona pomyślnie | GOTOWOŚĆ |
| WYBUDZANIE | Licznik resetów ≥ 3 lub błąd krytyczny przy starcie | AWARIA |
| GOTOWOŚĆ | **Naciśnięcie przycisku startu** → ECU załącza przekaźnik rozrusznika (kanał PROFET) | ROZRUCH (rozrusznik aktywny) |
| GOTOWOŚĆ | **Wykryto obroty bez naciśniętego przycisku** (kopnięcie) | ROZRUCH (bez rozrusznika) |
| GOTOWOŚĆ | 30 min bez pracy silnika i bez interakcji | UŚPIENIE |
| GOTOWOŚĆ | 3 min bez interakcji (tylko HMI — ECU pozostaje w GOTOWOŚĆ) | *wygaszenie ekranu* |
| ROZRUCH | Obroty > próg (600-800 obr/min) i stabilne → **ECU automatycznie wyłącza rozrusznik**. Iskra z mapy od 1200 obr/min i po dobrym poprzednim obrocie (ECU-IGN-036) — do tego czasu na końcu wypustu (GMP) | PRACA |
| ROZRUCH | Zwolnienie przycisku startu | Rozrusznik wyłączony; jeśli wał się zatrzyma → GOTOWOŚĆ |
| ROZRUCH | **Przekroczenie 5 s ciągłego kręcenia** | Rozrusznik wyłączony, komunikat na HMI |
| ROZRUCH | Zanik obrotów | GOTOWOŚĆ |
| ROZRUCH / PRACA | Kill switch / wykrycie wywrotki (akcelerometr) / zatrzymanie wału (zwykłe zgaśnięcie — bez kodu i bez zatrzasku, C.1.6) | ZATRZYMYWANIE |
| ROZRUCH / PRACA | Usterka krytyczna | AWARIA |
| ZATRZYMYWANIE | Zapis logów zakończony, wyjścia wygaszone | GOTOWOŚĆ |
| AWARIA | **Zatrzask** (decyzja 1.2 planu naprawczego): wyjście wymaga zatrzymania wału **i świadomego odblokowania przez kierowcę**. Nie ma automatycznego powrotu | GOTOWOŚĆ (po odblokowaniu) |

### A.3b Sterowanie rozrusznikiem (poprawka 12.09.2026, audyt F-006)

**Wykryty błąd:** pierwotna maszyna stanów przechodziła z GOTOWOŚCI do ROZRUCHU „po wykryciu obrotów wału", ale żadne zdarzenie nie załączało rozrusznika. W tej postaci silnik nie mógł zostać uruchomiony elektrycznie.

**Sprzęt (arkusz 5.2, 8.12.2026):** STARTER_CMD (PD10) idzie do **obu** kluczy — PROFET OUT3 (× KILL_OK2 × ENDRV) i klucz masy Q5202 (× KILL_EN1 × przycisk START czytany sprzętowo z przewodu START_SW). Każde zatrzymanie rozrusznika przez firmware = STARTER_CMD niski; klucz masy otwiera się pierwszy (opóźnienie R5208/C5203 na wejściu PROFET), cewka gaśnie w diodzie + TVS 24 V. Wejście START_IN (PE3) czyta START_SW, nie WAKE_SW — podłączone USB nie wygląda jak wciśnięty przycisk (decyzja Pawła 8.12.2026).

**Dwie drogi do stanu ROZRUCH:**

| Droga | Przebieg |
|---|---|
| **Rozrusznik elektryczny** | Przycisk startu → ECU załącza przekaźnik (kanał PROFET) → wał się kręci → wykrycie triggera → iskra i wtrysk **przy pracującym rozruszniku** → obroty > próg → ECU wyłącza rozrusznik → PRACA |
| **Kopnięcie** | Wykrycie triggera bez naciśniętego przycisku → ROZRUCH bez rozrusznika → PRACA |

**Blokady i limity:**

| Warunek | Zachowanie | Decyzja |
|---|---|---|
| Silnik już pracuje (obroty > 0) | Rozrusznik nie załącza się | Ochrona zębatki i bendiksa |
| Ciągłe kręcenie > **5 s** | Rozrusznik wyłączony, komunikat na HMI | Ochrona termiczna rozrusznika |
| Przerwa między próbami | **Brak wymuszonej przerwy** | Decyzja 12.09.2026: odpowiedzialność kierowcy |
| Stan AWARIA / zatrzask | Rozrusznik zablokowany | Decyzja 1.2 |
| Zwolnienie przycisku | Natychmiastowe wyłączenie rozrusznika | Kontrola kierowcy |
| Kill switch rozwarty | Blokada sprzętowa (pin EN drivera) | Rozdz. 9.1 planu naprawczego |
| Obroty > próg (600-800 obr/min) | **Automatyczne wyłączenie rozrusznika** | Decyzja 12.09.2026 |
| **Reset w trakcie** | Reset nieplanowany = K4 = rozrusznik zablokowany. Po każdym resecie rozrusznik wymaga **puszczenia i ponownego naciśnięcia START** — wyjątek: wybudzenie z uśpienia (ECU-SAF-018) | ECU-SAF-031, 11.11.2026 |
| **Rozrusznik kręci bez polecenia** (sklejone styki przekaźnika) | Blokada zapłonu + komunikat „ROZRUSZNIK PRACUJE BEZ POLECENIA — ODŁĄCZ AKUMULATOR” (DTC-OUT-05) | ECU-SAF-030, decyzje Pawła 11.11.2026 |

**Sklejony przekaźnik rozrusznika (O-029, decyzje Pawła 11.11.2026).** Prąd rozrusznika (~100 A, przy starcie kilkaset A) płynie z akumulatora wprost przez styki przekaźnika — **ECU ani kill switch go nie przerwą**. Drugi przekaźnik w szeregu rozważony i odrzucony; zostaje wykrycie i blokada zapłonu, żeby silnik nie odpalił.
- **Kryterium:** obroty **100–800 obr/min przez > 3 s bez polecenia rozrusznika** i napięcie akumulatora **niższe o > 1,5 V od ostatniego napięcia spoczynkowego** (zapamiętanego przy zatrzymanym wale). Rozrusznik pobiera 60–100 A i wyraźnie obniża napięcie; toczenie na biegu nie.
- **Zadziałanie bez usterki:** odpalanie na pych przy rozładowanym akumulatorze — dlatego kryterium względne, nie próg bezwzględny (ten blokowałby zapłon w jedynej sytuacji ratunkowej). **Test negatywny:** pych przy akumulatorze 10 V i 12,6 V — bez zadziałania.
- **To blokada startu, nie zatrzymanie pracującego silnika** — przy pracy silnika ładowanie podnosi napięcie, kryterium nie jest spełnione. Lista zamknięta B.1.1 bez zmian.
- Ryzyko resztkowe: na biegu przy puszczonym sprzęgle rozrusznik pcha motocykl (rozdz. 9 `otwarte.md`).

⚠️ **Udokumentowane ryzyko resztkowe:** limit 5 s bez wymuszonej przerwy chroni przed jednorazowym zablokowaniem przycisku, ale nie przed uporczywym odpalaniem — po zwolnieniu i ponownym naciśnięciu licznik startuje od zera. Przyjęte świadomie.

### A.4 Uśpienie i wybudzanie (architektura z 18.10.2026)

**Architektura: szyny 3,3 V i 5 V wyłączane przez INH transceivera TJA1043** (`produkt.md` rozdz. 6). W uśpieniu procesor jest **bez zasilania** — nie ma trybu Stop, RAM nie przetrwa, każde wybudzenie to pełny start firmware.

| # | Źródło | Mechanizm | Uwagi dla FW |
|---|---|---|---|
| 1 | **Ramka CAN z HMI** | TJA1043 w Sleep wykrywa wzorzec wybudzenia na magistrali → INH → szyny → start MCU | Każda zwykła ramka spełnia wzorzec |
| 2 | **Przycisk startu** | Pin WAKE TJA1043 → INH → szyny → start MCU | Przycisk jest nadal wciśnięty, gdy firmware wystartuje — zachowanie rozrusznika: O-024 |
| 3 | **Przyciski na kierownicy** | Pin WAKE TJA1043 w HMI → HMI nadaje → źródło 1 | — |
| ~~4~~ | ~~Podłączenie USB~~ | **Usunięte 12.12.2026** (decyzja Pawła): port USB izolowany galwanicznie, strona ECU izolatora bez zasilania w uśpieniu (produkt.md 6.5) | Aplikacja przy braku połączenia podpowiada: „wybudź ECU przyciskiem na kierownicy” |

**Wybudzanie sygnałem obrotów wału — świadomie odrzucone** (`produkt.md` rozdz. 6.3). **Konsekwencja:** jeśli ECU śpi, kopnięcie samo go nie obudzi — najpierw przycisk.

**Wymagania FW przy starcie (każdy start jest startem od zera):**

**Pierwsza czynność (od 2.12.2026):** UCPD1_DBDIS = 1 (PWR_CR3) przed konfiguracją GPIO — wyłącza wewnętrzne 5,1 kΩ do masy na PB4 i PB6, włączane stanem wysokim PA10 i PA9 (funkcja dead battery UCPD, uwaga w karcie DS12288); potem test diod serwisowych 0,5 s (E.1). **PB4 (EXC_CHG_EN, od 3.12.2026):** w resecie wejście NJTRST z podciąganiem + 10 kΩ na płytce = ładowanie kondensatora dozwolone; firmware przełącza PB4 na wyjście w stanie wysokim bez przejścia przez stan niski (najpierw ODR = 1, potem MODER) — kopnięcie nie traci impulsów ładujących. Od 30.12.2026 tym pinem ECU steruje ładowaniem (C.1.5), od pierwszego impulsu uzwojenia.

1. Transceiver w **Listen-only** → odczyt **Pwon** z ERR_N (zasilanie BAT zanikło — akumulator był odłączony; zegar i dane nie są ciągłe). Odczekanie ok. 8 µs po każdej zmianie trybu (jednostka do potwierdzenia w oryginale karty)
2. Transceiver w **Normal** → odczyt **źródła wybudzenia** z ERR_N przed czwartym zboczem nadawania (lokalne: przycisk START — od 12.12.2026 USB nie budzi; brak: magistrala). Flaga jest też ustawiana przy pierwszym zasileniu — interpretacja razem z Pwon
3. Zapis przyczyny wybudzenia do logu — diagnoza rozładowań akumulatora
4. Rozpoznanie resetu i odtworzenie zatrzasku K4 z domeny podtrzymywanej (tabela w B.4), potem ustawienie znacznika „ECU pracuje”; motogodziny, przebieg i usterki z S25FL128L
5. **Wybudzenie HMI** — gdy ECU nie śpi, HMI też nie śpi
6. **PMIC (od 1.11.2026):** odczekanie końca autotestu BIST (~21 ms — w tym czasie PMIC nie odpowiada po SPI); konfiguracja watchdoga i nadzoru; wyczyszczenie flag WD_FAIL i ERROR_PIN_FAIL; **wyjście ze stanu DIAGNOSTIC w ≤ 512 ms**, inaczej PMIC przechodzi w SAFE (ENDRV niski); w ACTIVE pierwsze dobre zdarzenie watchdoga, potem ustawienie ENABLE_DRV
7. Załączenie zasilania czujników VSOUT1 (bit w PMIC), odczekanie na start czujników (~1–2 ms). MAX9926 pracuje od włączenia VDD5

**Wymagania FW przy usypianiu** (sekwencja: `produkt.md` rozdz. 6.4):
1. Żądanie uśpienia do HMI; potwierdzenie **i** cisza na magistrali dłuższa niż timeout ramki HMI
2. Zapis stanu do pamięci nieulotnej i zakończenie zapisów w toku; **ostatnia czynność przed rozkazem uśpienia: skasowanie znacznika „ECU pracuje”** (B.4)
3. Wyłączenie zasilania czujników VSOUT1
4. Transceiver w **Go-to-Sleep** (STB_N niski, EN wysoki)
5. **Jeśli zasilanie nie zanikło w określonym czasie po rozkazie** — wybudzenie przyszło równocześnie i rozkaz został zignorowany (AH1014, rozdz. 6.2.5). Firmware wraca do pracy, ustawia ponownie znacznik „ECU pracuje” i traktuje to jak wybudzenie

**Usunięte z poprzedniej wersji:** wprowadzanie IMU i pamięci flash w tryby niskiego poboru, przerwania EXTI w trybie Stop — w uśpieniu te układy są bez zasilania.

### A.5 Pozostaje do doprecyzowania (przy punkcie I)

- Czasy i warunki przejść: ustępowanie usterek — E.2.2; pozostałe wynikają z tabeli A.3 i okresu zadania bezpieczeństwa 1 ms (I.4).
- **ZATRZYMYWANIE nie czeka na zapis logów (decyzja Pawła 30.12.2026).** Kończy się, gdy wyjścia są wygaszone (jeden przebieg zadania wyjść, ≤ 10 ms); logi dopisuje zadanie w tle już w GOTOWOŚCI. Powód: po zgaśnięciu na podjeździe kierowca kopie od razu, a zapis stron do pamięci trwałby setki milisekund. Test negatywny: kopnięcie 100 ms po zgaśnięciu, w trakcie zapisu zdarzenia — iskra jak zwykle, zdarzenie zapisane w całości.

---

## B. Bezpieczeństwo i tryby awaryjne

*Opracowywane od 2026-09-20. Domyka pozycje audytu F-023 (macierz usterek) i część F-011.*

**Wymaganie wiążące (z decyzji L1):** reakcja watchdoga rzędu ~100 ms — od 1.11.2026 watchdog PMIC TPS65381A-Q1: sekwencja ~20 ms, ENDRV opada po 5 złych sekwencjach. **Od 4.11.2026 tryb pytanie–odpowiedź z sygnaturą punktów kontrolnych funkcji bezpieczeństwa** (I.2, ECU-SAF-026). Kill switch jest równolegle wejściem GPIO i sygnałem bramkującym drivery sprzętowo (rozdz. 9.1 planu naprawczego), więc jego działanie nie zależy od stanu firmware.

---

### B.1 Klasyfikacja usterek (decyzja 2026-09-20)

Klasa usterki określa **reakcję bazową** firmware. Macierz usterek (B.2) przypisuje każdej usterce dokładnie jedną klasę.

| Klasa | Nazwa | Reakcja | Ustępuje samoczynnie |
|---|---|---|---|
| **K0** | informacyjna | Zapis do logu. Bez sygnalizacji dla kierowcy | tak |
| **K1** | ostrzegawcza | Log + ostrzeżenie na HMI. Praca silnika bez zmian | tak, wg E.2.2 |
| **K2** | zastępcza | Log + ostrzeżenie + **wartość zastępcza** podstawiana za uszkodzony czujnik | tak, wg E.2.2 |
| **K3** | ograniczająca | Log + ostrzeżenie + **ograniczenie obrotów lub zubożenie mapy** | tak, wg E.2.2 |
| **K4** | odcinająca | Log + ostrzeżenie + **odcięcie zapłonu i wtrysku + zatrzask** | **nie** |

**Reguła rozdzielająca:** klasy K0–K3 ustępują samoczynnie, gdy warunek zniknie (czasy i trzymanie przeciw migotaniu — E.2.2; DTC-IGN-06 dopiero po zatrzymaniu wału). Klasa K4 nie ustępuje nigdy — wymaga zatrzymania wału i świadomego odblokowania przez kierowcę (B.4). Dzięki tej regule nie trzeba przy każdej usterce z osobna rozstrzygać, czy wolno jej się „odkleić".

#### B.1.1 Uprawnienie ECU do zatrzymania silnika (decyzja 2026-09-20)

**Decyzja: ECU gasi pracujący silnik wyłącznie w przypadkach z zamkniętej listy poniżej.** Każda inna usterka skutkuje najwyżej ograniczeniem (K3) i ostrzeżeniem — decyzję o zatrzymaniu motocykla podejmuje kierowca, który ma kill switch pod kciukiem i widzi sytuację, której ECU nie widzi.

Uzasadnienie: w enduro silnik pełni również funkcję hamulca silnikowego i stabilizacji. Zgaszenie go w brodzie, na stromym podjeździe lub w koleinie kończy się przewróceniem. ECU gaszące silnik „na wszelki wypadek" jest w terenie groźniejsze niż ECU, które ogranicza moc i wyraźnie ostrzega.

**Lista zamknięta — zdarzenia powodujące odcięcie:**

| # | Zdarzenie | Podstawa | Uzasadnienie |
|---|---|---|---|
| 1 | Rozwarcie kill switcha | Funkcja podstawowa, ECU-SAF-001 | Świadoma decyzja kierowcy; realizowane także sprzętowo, niezależnie od firmware |
| 2 | Potwierdzona wywrotka (akcelerometr) | ECU-SAF-005 | Motocykl leży — silnik nie powinien pracować |
| 3 | Reset watchdoga | ECU-SAF-003 | Przyczyna nieznana, stan sterowania nieokreślony |
| 4 | Zapaść napięcia (brown-out) | ECU-SAF-004 | Stan rejestrów i przebieg przerwanej operacji nieokreślone |
| 5 | Przekroczenie progu ogranicznika obrotów | ECU-IGN-006 | Odcięcie **chwilowe, bez zatrzasku** — funkcja normalna, nie usterka |
| ~~6~~ | ~~Utrata wiarygodnego sygnału obrotów przy pracującym silniku~~ | **Wycofane 30.12.2026** (decyzja Pawła) | Bez zgodnego sygnału czujnika i uzwojenia nie ma iskry w danym obrocie — wynika to z samej zasady zapłonu (C.1.3), bez zatrzasku. Iskra wraca sama, gdy sygnał jest dobry; kody DTC-IGN-01 i -02 tylko do odczytu (C.1.6). Dawny zatrzask K4 niczego nie chronił, a blokował rozruch po ustąpieniu usterki |
| 7 | **Wtryskiwacz zablokowany otwarty** | K4, decyzja 2026-09-20 | Zwarcie kanału zgłoszone przez TLE9104SH. Zalanie cylindra: uderzenie hydrauliczne w 4T, spłukanie filmu olejowego z gładzi w 2T |
| ~~8~~ | ~~Driver zapłonu zablokowany w stanie załączonym~~ | **Wycofane 2026-09-20** | Po lekturze karty katalogowej VBG08H-E: **firmware nie ma czym tego wykryć**. Wyjście diagnostyczne C.F. odnosi się wyłącznie do stanu wejścia sterującego, więc zwarty tranzystor wyjściowy nie daje sygnału zwrotnego. Zapisanie reakcji na niewykrywalną usterkę byłoby ochroną pozorną. Zagrożenie pokrywają: ograniczenie prądu i miękkie wyłączenie w samym układzie, sprzętowy sufit czasu ładowania (B.2.3) oraz okno watchdoga — analiza w B.2.3 |
| 9 | **Przegrzanie elektroniki ECU — próg T3** *(dopisane 25.10.2026, decyzja Pawła)* | ECU-SAF-020, DTC-SYS-15 | **Ochrona sprzętu, nie bezpieczeństwo kierowcy.** Próg 120 °C wewnątrz obudowy przy projektowanej wartości ≤ 83 °C (`produkt.md` 9.2) — występuje tylko przy usterce (obudowa przy wydechu, uszkodzony blok CDI, utrata kontaktu termicznego). Warunki: zgodność dwóch niezależnych czujników przez 10 s; niewiarygodny czujnik wyłącza tę pozycję zamiast ją wyzwalać |

**Lista jest zamknięta.** Dopisanie do niej kolejnej pozycji wymaga osobnej decyzji zapisanej w tym dokumencie, z uzasadnieniem — inaczej lista rozrośnie się przez drobne kroki do wariantu, który odrzuciliśmy. Pozycja 8 została **wycofana tego samego dnia**, gdy okazało się, że nie da się jej wykryć — to samo kryterium, którym odrzuciliśmy zablokowany rozrusznik (B.2.2).

**Rozstrzygnięcie odrzucone — przegrzanie cieczy chłodzącej:** rozważane jako kandydat do K4. **Od 16.11.2026 (decyzja Pawła, O-055) wyłącznie ostrzeżenie K1 — DTC-ENG-01, ECU-DIA-005**, zgodnie z `produkt.md` 1.1; wcześniejszy zapis „pozostaje w K3 (ograniczenie obrotów + ostrzeżenie)” był sprzeczny z zakresem produktu. Trzy powody: (a) czujnik temperatury cieczy jest jednym z najczęściej zawodzących elementów, a przerwa w przewodzie daje odczyt skrajny — fałszywe zgaszenie na podjeździe jest groźniejsze niż zagrożenie, przed którym miało chronić; (b) zgaszenie silnika zatrzymuje pompę cieczy i **pogarsza** przegrzanie lokalnie; (c) podtrzymuje wcześniejszą decyzję L5. Zmiana tej decyzji wymaga wpisu w historii zmian dokumentu.

---

#### B.1.2 Analiza zagrożeń zamkniętej listy zatrzymań — MVP-A (25.10.2026, O-016)

**Zatrzymania** (nr 7 — wtryskiwacz — dotyczy wyłącznie B/C; nr 8 wycofany)

| # | Zatrzymanie | Zagrożenie | Mechanizm | Maks. czas | Fałszywe zadziałanie i ograniczenie |
|---|---|---|---|---|---|
| 1 | Kill switch | Brak możliwości zgaszenia (zablokowany gaz, upadek) | Sprzętowo: zwarcie uzwojenia wzbudzającego + blokada wyzwalania tyrystora; równolegle FW | ≤ 10 ms (ECU-SAF-001) | Przerwa w wiązce gasi silnik — celowo fail-safe; kodowanie rezystorami rozróżnia przerwę (DTC-SAF-01) |
| 2 | Wywrotka | Silnik pracuje przy leżącym motocyklu: koło na biegu, wyciek paliwa | Akcelerometr, kąt ważny przy 0,8–1,2 g | 3 s (ECU-SAF-005) | Hopy i lądowania — bramka ważności zeruje licznik; trawers < 65° |
| 3 | Reset watchdoga | Nieokreślony stan sterowania zapłonem | watchdog PMIC (ENDRV, NRES) | okno watchdoga — **nie jest ochroną pojedynczej iskry** (O-012); tę zapewniają ECU-IGN-023 i ECU-IGN-019 | Reset od zakłóceń w jeździe — EMC (O-039), log przyczyny |
| 4 | Zapaść napięcia | Przerwana operacja, nieokreślone rejestry | BOR MCU | sprzętowo | Z akumulatorem kwasowym i regulatorem nie występuje w jeździe (rozdz. 13.1 `produkt.md`) |
| 5 | Ogranicznik obrotów | Przekręcenie silnika | FW, chwilowe | jeden obrót | Błędny próg — zakres 3000–12 000 walidowany w ECU (ECU-IGN-006) |
| ~~6~~ | ~~Utrata sygnału obrotów~~ | wycofane 30.12.2026 | Brak iskry w obrotach bez zgodnego sygnału (C.1.6) — nie jest zatrzymaniem z zatrzaskiem | — | Przegazówka, zgaśnięcie, zablokowane koło, słabe kopnięcie: policzone — bez kodu (`scripts/zaplon.py`, `scripts/zaplon_wal.py`) |
| 9 | Przegrzanie ECU (T3) | Ochrona sprzętu, nie kierowcy | 2 niezależne czujniki | 10 s (ECU-SAF-020) | Usterka czujnika wyłącza T3 zamiast go wyzwalać |

**Uszkodzenia elementów wykonawczych**

| Element | Uszkodzenie | Skutek | Ocena / środek |
|---|---|---|---|
| Tyrystor CDI | zwarcie lub przerwa | Brak iskry, silnik gaśnie | Bezpieczne — kod usterki |
| Prostownik / kondensator CDI | zwarcie | Brak iskry | Bezpieczne |
| Dioda ładująca D3101 | przerwa | Brak iskry; prąd uzwojenia przy każdym puszczeniu Q3103 kończy się na samym tranzystorze i może go uszkodzić | Bezpieczne dla silnika — kod DTC-IGN-09 |
| Dioda szeregowa D3102 | przerwa | Kondensator się nie ładuje, brak iskry; impulsy uzwojenia widać dalej | Bezpieczne — kod DTC-IGN-09 |
| Dioda szeregowa D3102 | zwarcie | Ujemne napięcie uzwojenia ginie w diodzie Q3103 — ECU nie widzi impulsów, brak iskry | Bezpieczne — kod DTC-IGN-08 |
| Dioda przy cewce D3107 | zwarcie | Kondensator rozładowuje się obok cewki — brak iskry, może się uszkodzić tyrystor Q3101 | Bezpieczne dla silnika; bez kodu |
| Element zwierający uzwojenie wzbudzające | zwarcie | Silnik nie odpali | Bezpieczne |
| **Element zwierający uzwojenie wzbudzające** | **przerwa** | Kill działa tylko przez blokadę tyrystora | **Uszkodzenie ukryte → test przy każdym zgaszeniu (ECU-SAF-021)** |
| **Blokada wyzwalania tyrystora** | **nie blokuje** | Kill działa tylko przez zwarcie wzbudzającego | **Uszkodzenie ukryte → ECU-SAF-021** |
| **PROFET rozrusznika** | **zwarcie wyjścia** | Bez drugiego klucza rozrusznik kręci bez przerwy, bramkowanie wejścia nie pomaga | **Klucz masy cewki przekaźnika sterowany przyciskiem START (ECU-SAF-022, poprawka 1.11.2026)** — rozrusznik tylko przy wciśniętym przycisku, jak fabrycznie |
| **Przekaźnik rozrusznika** (fabryczny) | **sklejone styki** | Rozrusznik kręci bez polecenia; ECU i kill go nie zatrzymają; na biegu przy puszczonym sprzęgle pcha motocykl | Wykrycie i blokada zapłonu (DTC-OUT-05, ECU-SAF-030); **ryzyko zaakceptowane — decyzja Pawła 11.11.2026** (drugi przekaźnik w szeregu odrzucony) |
| **Klucz masy rozrusznika** | **zwarcie** | Rozrusznik tylko na polecenie firmware przy RUN | Bezpieczne — drugi klucz (PROFET) zostaje |
| **Komparator ścieżki 2 kill switcha** | **utknięty w RUN** | Bramka AND i PROFET rozrusznika bez blokady STOP | Komparator ścieżki 1 nadal zwiera wzbudzające i blokuje klucz masy rozrusznika; wykrywa test przy STOP (ECU-SAF-021) |
| **Komparator ścieżki 1 kill switcha** | **utknięty w RUN** | Zwarcie wzbudzającego i blokada klucza masy nieaktywne | Komparator ścieżki 2 nadal blokuje bramkę AND i PROFET; wykrywa ECU-SAF-021 |
| PROFET wentylatora / świateł | zwarcie | Odbiornik działa stale, rozładowanie na postoju | Kod usterki, akceptowalne |

**Decyzje Pawła 25.10.2026:** test obu ścieżek kill switcha przy każdym zgaszeniu, ze startem dozwolonym przy jednej sprawnej ścieżce; drugi klucz rozrusznika. **1.11.2026:** klucz masy rozrusznika sterowany przyciskiem START (poprzednia wersja, sterowana kill switchem, była zamknięta przez całą jazdę); dwa osobne układy progowe kill switcha (B.1.3). **Analiza wymaga niezależnego przeglądu ludzkiego (O-057)** — jest wynikiem pracy wspieranej modelem.

#### B.1.3 Niezależność mechanizmów „sprzętowych” — wspólne przyczyny (1.11.2026, O-018)

Dla każdego mechanizmu opisanego jako działający bez firmware: co pokrywa, czego jawnie nie pokrywa, od jakiego zasobu zależy. Mechanizm zależny od tego samego zasobu co chroniona funkcja nie jest niezależny.

**Architektura kill switcha i rozrusznika po decyzjach 1.11.2026:**

| Układ progowy | Steruje | Bez zasilania |
|---|---|---|
| **Komparator** | bramka AND toru zapłonu, blokada wejścia PROFET rozrusznika, (B/C) EN TLE9104 | wszystkie zezwolenia nieaktywne → iskra i rozrusznik zablokowane |
| **Komparator ścieżki 1** | klucz zwierający uzwojenie wzbudzające (MOSFET Q3103, osobny od ogranicznika — 3.12.2026), blokada klucza masy rozrusznika, (B/C) RESN TLE9104 | zwarcie wzbudzającego rozwarte (pokrywa bramka AND), klucz masy rozwarty |

Rozrusznik = **(polecenie procesora × komparator ścieżki 2 RUN)** po stronie plusa **i (przycisk START wciśnięty × komparator ścieżki 1 RUN)** po stronie masy.

**Od 2.12.2026 (wariant NO, B.2.5.1)** każdy z dwóch układów — komparator ścieżki 2 i komparator ścieżki 1 — jest **oknem**: „RUN” oznacza napięcie między dolnym a górnym progiem; poniżej (STOP, zwarcie do masy) i powyżej (przerwa) — odcięcie.

**ENDRV z PMIC** (1.11.2026) jest dodatkowym, niezależnym od procesora warunkiem dla: bramki AND zapłonu, PROFET rozrusznika, (B/C) EN TLE9104 i PROFET pompy.

**Konfiguracja TLE9104SH [B/C] (arkusz 5.5, 9.12.2026):** po każdym zwolnieniu RESN (kill → RUN) i po starcie — zapis rejestrów przez SPI: IOC kanałów 1–2 = 3 A (domyślne 2 A za blisko 1,65 A wtryskiwacza 10 Ω na zimno), kanały 1–2 sterowane z IN1/IN2, kanały 3–4 wyłączone z diagnostyką wyłączoną (niepodłączone), OUT_EN; watchdog SPI 50 ms obsługiwany w pętli. Niezgodność odczytanych rejestrów → DTC-INJ-04.

| # | Mechanizm | Pokrywa | Jawnie nie pokrywa | Zasób współdzielony | Ocena |
|---|---|---|---|---|---|
| 1 | Ścieżka 1 kill: zwarcie wzbudzającego (komparator ścieżki 1, TLV1822-Q1; klucz Q3103 osobny od ogranicznika od 3.12.2026) | STOP i przerwę przewodu przy dowolnym stanie firmware; odcina energię kolejnych iskier | już naładowany kondensator (jeszcze jedna iskra — pokrywa ścieżka 2); utrata VDD5 (wyjście RUN przez podciągnięcie do VDD3_3 — pokrywa ścieżka 2: bramka AND i impuls bramki też z VDD5); przetarcie przewodu kill do akumulatora (wejścia TLV1822 poza zakresem — pokrywa ścieżka 2) | przewód i przycisk kill (O-015); VDD5 (okno ratiometryczne z podciągnięciem kill — wspólne z ścieżką 2 z konieczności) | niezależna od firmware i od komparatora ścieżki 2 |
| 2 | Ścieżka 2 kill: bramka AND (komparator ścieżki 2, LM2903B-Q1) | STOP, przerwę przewodu, brak zasilania komparatora ścieżki 2 lub bramki | uszkodzenie bramki przepuszczające impuls mimo braku zezwolenia; komparator ścieżki 2 utknięty w RUN (pokrywa ścieżka 1) | przewód i przycisk kill | niezależna od firmware i od komparatora ścieżki 1 |
| 3 | Rozrusznik: dwa klucze z różnych źródeł polecenia | pojedyncze zwarcie dowolnego klucza; polecenie firmware bez przycisku; usterkę jednego progu | zwarcie obu kluczy; przycisk START zwarty (np. woda) **i** jednocześnie polecenie firmware | przekaźnik; przycisk START (także budzenie) | niezależne parami |
| 4 | Bramka impulsowa tyrystora (ECU-IGN-005) | wyjście licznika zapłonu zawieszone w stanie wysokim lub niskim, zamrożony zegar — najwyżej 1 iskra | wyjście, które się przełącza: każde zbocze = iskra (błędny kod, programowe wymuszenie, zakłócenie na linii) | brak — elementy bierne | niezależna, **tylko dla stanów zawieszonych** |
| 5 | Start timera początkiem wypustu (ECU-IGN-023) | błąd obliczenia przy poprawnym firmware | **błędne firmware:** licznik ma programowe wymuszenie wyjścia (TIM3: tryb „force active” w rejestrze CCMR2; w B/C HRTIM: bit SST w SETxR); źródło zdarzenia i opóźnienie zapisuje firmware | procesor, firmware, konfiguracja licznika | **nie jest niezależny od firmware** — brzmienie poprawione 1.11.2026; **MPU** (ECU-SAF-023): zapis tylko z modułu zapłonu; sprzętowe okno kątowe do oceny z O-009 |
| 6 | Watchdog (dawniej TPS3430-Q1) | zawieszenie, kod poza oknem czasowym, awarię zegara procesora | pojedynczą błędną iskrę (O-012, dopuszczalny czas 0); procesor zatrzaśnięty (latch-up) — reset go nie przywraca; pętlę, która poprawnie obsługuje watchdog (O-012) | szyna 3,3 V z procesorem; **skutek wyłącznie przez reakcję procesora na reset** | **rozwiązane 1.11.2026:** watchdog PMIC opuszcza ENDRV → bramka AND i rozrusznik zablokowane bez udziału procesora |
| 7 | BOR w STM32G474 | spadek 3,3 V poniżej progu | próg ustawiony za nisko (bajty opcji); uszkodzenie procesora | struktura chronionego procesora | **rozwiązane 1.11.2026:** niezależny nadzór UV/OV w PMIC (reset, ENDRV); BOR zostaje jako druga warstwa |
| 8 | Power Good przetwornic (do 1.11.2026) | wykrycie szyny poza tolerancją | reakcję — sygnał trafia tylko do firmware | firmware | przetwornice zastąpione PMIC — nadzór z reakcją sprzętową |
| 9 | Rezystory ściągające (ECU-SAF-007, -016) | piny zwolnione: reset, brak zasilania sterownika | pin aktywnie wysterowany (błąd firmware, latch-up); przerwa rezystora (ukryta, dopóki pin jest sterowany) | zwolnienie pinów przez procesor w resecie | niezależne od firmware, zależne od procesora |
| 10 | Przełącznik obciążenia 5 V | izolację zwarcia w wiązce czujników od reszty płytki | — | **zasila też kondycjoner wału i komparator: zwarcie w wiązce czujnika gasi silnik** | **rozwiązane 1.11.2026:** czujniki na VSOUT1 PMIC (ochrona zwarć), kondycjoner i komparator na VDD5 |
| 11 | Rezystor rozładowujący (ECU-IGN-026) | rozładowanie po zatrzymaniu | — | brak | **rozwiązane 1.11.2026:** osobny łańcuch pomiarowy; przerwa łańcucha rozładowującego wykrywana po zatrzymaniu (ECU-IGN-029), pomiarowego — w pracy (DTC-IGN-09) |
| 12 | Ochrony wewnętrzne PROFET | przeciążenie i przegrzanie kanału | zwarty klucz | zasilanie z akumulatora | niezależne |

**Wspólna przyczyna, która zostaje:** przewód i przycisk kill switcha — oba progi czytają ten sam przewód. Pełna analiza uszkodzeń przewodu w O-015.

**Analiza wspierana modelem — wymaga niezależnego przeglądu ludzkiego.** Przegląd O-057 z 27.12.2026 objął schemat i płytkę, nie tę analizę; jej przegląd zostaje w O-016 i O-018.

### B.2 Macierz usterek

*Wszystkie cztery grupy zamknięte: 1 i 2 — 2026-09-20, 3 — 2026-09-20, 4 — 2026-09-22. **Macierz usterek jest kompletna** — 80 kodów DTC (stan 30.12.2026). Domyka pozycję audytu F-023.*

**Schemat kodu usterki:** `DTC-[OBSZAR]-[NUMER]`, obszary jak w `wymagania.md` (SEN, IGN, INJ, PWR, COM, SAF, SYS). To numer własny, używany w dokumentach. **Użytkownik widzi kod UDS i opis z tabeli E.3** (decyzja Pawła 30.12.2026).

**Zasada wykrywania dla wejść analogowych:** czujnik temperatury pracuje z rezystorem podciągającym do szyny 5 V: przerwa w przewodzie wypycha napięcie do górnej granicy, zwarcie do masy ściąga do zera. Wejścia biegu i przepustnicy mają dzielnik do masy (arkusz 4.2): tam przerwa daje zero, a zwarcie do plusa górną granicę. Każda z tych awarii daje odczyt poza fizycznie możliwym zakresem. Progi: **< 3% i > 97% zakresu przetwornika**, liczone względem rzeczywistego napięcia szyny 5 V (kompensacja ratiometryczna, ECU-SEN-011). Margines 3% pokrywa tolerancję czujnika i spadki na złączach, a żaden realny odczyt tam nie sięga. **Domyka wartości `[DO USTALENIA]` w ECU-SEN-007.**

#### B.2.1 Grupa 1 — czujniki (decyzja 2026-09-20)

| DTC | Usterka | Wykrycie | Czas potwierdzenia | Klasa | Reakcja firmware | Wskazanie na HMI |
|---|---|---|---|---|---|---|
| DTC-SEN-01 | Temperatura cieczy — przerwa | napięcie > 97% zakresu | 500 ms | **K2** | Wartość zastępcza (niżej) + **wentylator załączony na stałe** | Kreski `---` + komunikat „CZUJNIK TEMP. — AWARIA" |
| DTC-SEN-02 | Temperatura cieczy — zwarcie do masy | napięcie < 3% zakresu | 500 ms | **K2** | jw. | jw. |
| DTC-SEN-03 | Temperatura powietrza — przerwa lub zwarcie | jw. | 500 ms | **K2** | Wartość zastępcza 20 °C | Kreski + komunikat |
| DTC-SEN-04 **[B/C]** | Położenie przepustnicy — **kod nie został usunięty, obowiązuje wyłącznie w wariantach B/C**, w których czujnik przepustnicy istnieje; w MVP-A nie ma go czym wywołać. Pierwotnie opisany jako usunięty — to była nieścisłość zapisu *(MVP-A nie ma TPS — założenie Z1 obalone 11.10.2026)* | napięcie < 3% lub > 97% | **100 ms** | **K3** | **Mapa awaryjna liczona na pełne obciążenie** (bogata w całym zakresie) + ograniczenie do **3500 obr/min**. Szczegóły i uzasadnienie: B.3.2 | Poziom P2 — komunikat musi wyjaśniać, że silnik pracuje na bogato celowo |
| DTC-SEN-05 | Napięcie akumulatora — odczyt niemożliwy | poza 5–20 V (uszkodzenie dzielnika lub ADC) | 1000 ms | **K1** | Korekty napięciowe na wartościach nominalnych | Kreski + komunikat |
| DTC-SEN-06 | Prędkość koła — brak sygnału | brak impulsów przy obrotach silnika > 2000 obr/min **i biegu innym niż N** (od 25.11.2026); przy usterce czujnika biegu (DTC-SEN-07) i przy czujniku wyłączonym w aplikacji (ECU-SEN-019) kod nieaktywny | **15 s** (od 25.11.2026 — wleczenie się na sprzęgle ~1 km/h daje jeden impuls na ~8 s) | **K1** | Bez wpływu na sterowanie silnikiem | Wskazanie wygaszone + komunikat |
| DTC-SEN-07 | Pozycja biegu — odczyt poza zakresem; **tylko gdy czujnik włączony w aplikacji (ECU-SEN-019)** | napięcie < 3 % lub > 97 % zakresu albo kąt poza okienkami skrajnych biegów (G.4) | 200 ms | **K1** | Bez wpływu na sterowanie silnikiem | Wskazanie biegu wygaszone |
| DTC-SEN-08 | Ciśnienie barometryczne — brak komunikacji lub błąd diagnostyki KP464 | 3 kolejne nieudane odczyty SPI albo kod diagnostyczny czujnika (tor sygnału, komórka, EEPROM) | 3 próby | **K1 w MVP-A, K2 w B/C** | **MVP-A:** tylko kod usterki i brak wartości w logu — ciśnienie nie wpływa na sterowanie. **B/C:** wartość zastępcza 1013 hPa (poziom morza — mieszanka bogatsza, kierunek bezpieczny) | Komunikat |
| DTC-SEN-09 | Akcelerometr — brak komunikacji **albo brak zapisu „prosto”** (od 2.01.2027, ECU-SAF-036) | 3 kolejne nieudane odczyty SPI; w profilu granic nie ma zera czujnika albo położenia „prosto” tej sztuki ECU | 3 próby; brak zapisu — przy starcie i po każdym zapisie | **K1** | Wykrywanie wywrotki nieczynne | Komunikat „WYKRYWANIE WYWROTKI NIECZYNNE" |
| **DTC-ENG-01** | **Przegrzanie silnika** (od 16.11.2026, O-055) | temperatura cieczy > 100 °C; ustąpienie < 95 °C | 5 s | **K1** | Ostrzeżenie „PRZEGRZANIE SILNIKA”, **bez ograniczania obrotów** (ECU-DIA-005); log z maksymalną temperaturą |



**Czasy potwierdzenia są celowo różne.** Czujniki wolnozmienne (temperatury, ciśnienie) mogą czekać pół sekundy — tyle i tak zajmuje im zmiana o cokolwiek istotnego, a dłuższy filtr odsiewa zakłócenia od instalacji zapłonowej. Przepustnica dostaje 100 ms, bo jest sygnałem szybkozmiennym i sterującym: czekanie pół sekundy oznaczałoby pół sekundy jazdy na błędnym odczycie.

##### Wartość zastępcza temperatury cieczy (decyzja 2026-09-20)

**Rozdzielenie wartości wyświetlanej i wartości używanej przez sterowanie — rozstrzygnięcie zasadnicze dla całej grupy K2.**

| Przeznaczenie | Wartość |
|---|---|
| Mapy wtrysku i zapłonu, logika wentylatora | **Model narastający: 20 °C na starcie, liniowo do 90 °C w ciągu 120 s pracy silnika.** Wentylator załączony na stałe |
| Wskazanie na wyświetlaczu | Kreski `---` + komunikat awarii. **Żadna liczba się nie pojawia** |

Uzasadnienie modelu narastającego: stała wartość jest zawsze błędna w jednym z dwóch momentów — podstawienie ciepłego silnika utrudnia rozruch na zimno, podstawienie zimnego wzbogaca mieszankę na ciepłym silniku i zanieczyszcza świecę. Model odwzorowuje to, co silnik realnie robi.

**Odrzucone: podstawianie wartości skrajnej (−40 °C) do sterowania.** Rozważane, ponieważ skrajne wskazanie jest dla kierowcy jednoznaczne. Odrzucone, bo myli dwa różne zadania: −40 °C podane do map oznacza dla ECU zamarznięty silnik, czyli maksymalne wzbogacenie — zalewanie, zanieczyszczenie świecy, spadek mocy w 2T — a logika wentylatora przy takiej wartości nigdy by go nie załączyła. Czytelność wskazania osiągamy po stronie wyświetlacza, nie przez psucie sterowania.

**Zasada ogólna wynikająca z tego rozstrzygnięcia:** dla każdej usterki klasy K2 macierz podaje osobno **wartość dla sterowania** (kierunek bezpieczny dla silnika) i **sposób wskazania dla kierowcy** (jednoznaczny, nigdy mylący się z pomiarem). Te dwie rzeczy nie muszą i zwykle nie powinny być tym samym.

---

#### B.2.2 Grupa 2 — sygnał obrotów, drivery, wyjścia mocy (decyzja 2026-09-20)

| DTC | Usterka | Wykrycie | Potwierdzenie | Klasa | Reakcja |
|---|---|---|---|---|---|
| DTC-IGN-01 | **Brak sygnału czujnika wału przy obracającym się wale** — przerwa, zwarcie, wypięta wtyczka (zmiana 30.12.2026) | uzwojenie wzbudzające daje impulsy, a czujnik nie daje żadnego sygnału: **dziewiąty impuls z rzędu** (dwa pełne obroty), powyżej 1200 obr/min albo przy wciśniętym START | 2 obroty | **K1** | Brak iskry, dopóki nie ma sygnału; komunikat „BRAK SYGNAŁU CZUJNIKA WAŁU”. Bez zatrzasku — po naprawie rozruch od razu. **Zatrzymanie wału (brak impulsów i sygnału) — bez kodu** |
| DTC-IGN-02 | **Sygnał obrotów niewiarygodny** — czujnik wału i uzwojenie wzbudzające nie zgadzają się ze sobą, np. jedno z nich podłączone odwrotnie (zmiana 30.12.2026) | **czternasty impuls od ostatniego dobrego wypustu** (trzy kolejne wypusty bez dobrego; jeden fałszywy impuls to za mało; przyjęte przez Pawła 31.12.2026), powyżej 1200 obr/min (C.1.6) | 3 obroty | **K1** | Brak iskry w złych obrotach, wraca sama w pierwszym dobrym. Bez zatrzasku (dawniej K4) — decyzja Pawła 30.12.2026 |
| DTC-IGN-03 | **Pominięty początek wypustu** | sygnał czujnika bez 2 impulsów uzwojenia przed nim albo później niż X po ostatnim (C.1.3, zasada 2) | — | **K0** | **Pominięty**, następna iskra bez zmian. Wyłącznie licznik |
| DTC-IGN-03a | **Podwyższona liczba odrzuceń** — jakość sygnału | > 5 odrzuceń na 100 obrotów | 100 obrotów | **K1** | Ostrzeżenie o jakości sygnału; wskazuje na zakłócenia lub luźny czujnik |
| **DTC-IGN-08** | **Brak napięcia uzwojenia wzbudzającego przy obracającym się wale** | dzielnik wzbudzającego → ADC: **ani jednego impulsu między wypustami** odległymi o ≤ 0,2 s, poza kill i zdjętym ENDRV | 3 obroty | **K1** | Kod usterki „ZAPŁON — BRAK ZASILANIA CDI”; **bez impulsów nie ma iskry — silnik gaśnie, bez zatrzasku (decyzja Pawła 29.12.2026)**, także przy uszkodzonym samym pomiarze; ponowny rozruch niemożliwy do naprawy (brak synchronizacji, C.1.3). Obejmuje przerwę w uzwojeniu i wiązce; klucz Q3103 stale zwarty daje od 31.12.2026 DTC-IGN-09, bo uzwojenie jest mierzone przed diodą D3102 (dawne DTC-IGN-04 i -05 dla cewki indukcyjnej wycofane 25.10.2026) |
| **DTC-IGN-09** | **Brak odczytu napięcia kondensatora przy pracującym silniku** | łańcuch pomiarowy (ECU-IGN-028): odczyt **< 100 V** w chwili zaplanowanej iskry — z mapy albo na końcu wypustu (przyjęte przez Pawła 31.12.2026; dawniej tylko z mapy, więc kod nie pojawiał się, gdy silnik nie odpalił). Sprawny układ ma w pracy 239–261 V; przy kopnięciach i obracaniu ręką najwyżej 2 iskry z rzędu są poniżej 100 V (C.1.5) | 10 kolejnych zaplanowanych iskier | **K1** | Kod usterki „POMIAR CDI”; silnik pracuje dalej, jeśli iskra jest. Przerwa łańcucha pomiarowego albo usterka ładowania: Q3103 stale zwarty albo niezwierający, przerwa D3101 lub D3102 (wtedy silnik gaśnie albo nie odpala) |
| **DTC-IGN-10** | **Kondensator CDI nie rozładowuje się** | po zatrzymaniu wału, przy stojącym wale: > 60 V po 5 s (ECU-IGN-029) | — | **K1** | Ostrzeżenie „CDI — RYZYKO PORAŻENIA PRZY SERWISIE”; na silnik bez wpływu. Sprawdzenie przerywane przy ruchu wału |
| **DTC-IGN-11** | **Cofnięcie wału wykryte na końcu wypustu** (zmiana 31.12.2026) | napięcie uzwojenia na końcu wypustu nie jest dość ujemne (C.1.12) | — | **K0** | Bez iskry w tym przejściu; licznik w logu. Następne kopnięcie bez ograniczeń |
| **DTC-IGN-12** | **Napięcie kondensatora powyżej 380 V — ogranicznik ładowania niesprawny** (od 3.12.2026, ECU-IGN-041) | watchdog analogowy ADC na CAP_V_SENSE; firmware zwiera uzwojenie (EXC_CHG_EN niski) do spadku napięcia poniżej 250 V (iskra albo samo rozładowanie) | natychmiast | **K1** | Ostrzeżenie „ogranicznik zapłonu”, zapis w logu; praca dalej z ograniczaniem przez firmware; test przy zgaszeniu nie dotyczy |
| **DTC-IGN-13** | **Uzwojenie wzbudzające za mocne dla bloku CDI** (od 8.12.2026, ECU-IGN-042) | prąd uzwojenia z narastania napięcia kondensatora **> 2,2 A** (decyzja Pawła 30.12.2026; dawniej 3,5 A) | 10 kolejnych obrotów | **K1** | Ostrzeżenie „uzwojenie zapłonu za mocne — ryzyko przegrzania ECU”, wartość w aplikacji i w logu; na silnik bez wpływu |
| **DTC-IGN-14** | **Iskra nie wyszła na cewkę** — spalony tyrystor albo odpięta cewka (od 30.12.2026, ECU-IGN-046) | napięcie kondensatora: (a) najniższa próbka w 100 µs po impulsie bramki **> 100 V** — tyrystor nie zadziałał; (b) **podczas ładowania**, później niż 200 µs po iskrze, wzrost **> 100 V między próbkami co 5 µs** — brak cewki (sprawny układ ≤ 6 V przy 2,2 A) | 10 kolejnych iskier | **K1** | Kod „ZAPŁON — BRAK ROZŁADOWANIA PRZEZ CEWKĘ”; nic nie blokuje (decyzja Pawła 29.12.2026) |
| **DTC-IGN-06** | **Wyzwolenie tyrystora niezgodne ze zleceniem** — usterka wykonania (firmware, timer, zakłócenie) | przechwycony moment wyzwolenia różni się od zleconego (z mapy albo z końca wypustu) o więcej niż odpowiednik **1°** wału | **1 zdarzenie** | **K3** | Tryb zastępczy: iskra na końcu wypustu (GMP) + limit **5000 obr/min**; ostrzeżenie (ECU-IGN-024). Trwa do zatrzymania wału (E.2.3) |
| **DTC-IGN-07** | **Iskra za wczesna** przy wyzwoleniu zgodnym ze zleceniem — błąd obliczenia prędkości wału | kąt rzeczywisty, wyliczony wstecz z końca tego samego wypustu, wcześniejszy od zadanego o **> 2°** (decyzja Pawła 29.12.2026) | **3 w 100 obrotach** | **K3** | Jak DTC-IGN-06, ale powrót po **5 s bez przekroczenia** (E.2.3). Iskra spóźniona — tylko licznik. Sprawny silnik: najwyżej 1 na 100 obrotów, przy zablokowanym kole (C.1.4). Pojedyncze przekroczenia liczone i zapisywane jako K0 (E.2.6) |
| DTC-INJ-01 | Wtryskiwacz zablokowany otwarty | diagnostyka SPI TLE9104SH — zwarcie do masy | natychmiast | **K4** | Odcięcie + zatrzask |
| DTC-INJ-02 | Wtryskiwacz — przerwa obciążenia | diagnostyka SPI | 3 kolejne wtryski | **K3** | Ograniczenie obrotów — w wariancie dwuwtryskiwaczowym praca na jednym daje ubogą mieszankę |
| DTC-INJ-03 | Driver wtrysku — przegrzanie | diagnostyka SPI | natychmiast | **K3** | Ograniczenie obrotów |
| DTC-INJ-04 | Driver wtrysku zgłasza utratę konfiguracji | rejestr stanu SPI TLE9104SH | 3 próby ponownej konfiguracji | **K3** | Po wyczerpaniu prób ograniczenie obrotów |
| DTC-OUT-01 | Kanał pompy paliwa — zwarcie lub przeciążenie | diagnostyka BTS7008-2EPA — progi C.3 (U_IS > 0,70 V ≥ 500 ms albo > 8 A ≥ 2 s) | 3 próby ponownego załączenia | **K3** | Ograniczenie; silnik i tak zgaśnie z braku paliwa |
| DTC-OUT-02 | Kanał wentylatora — zwarcie lub przeciążenie | jw. | 3 próby | **K1** | Kanał wyłączony; ostrzeżenie „WENTYLATOR — AWARIA, KONTROLUJ TEMPERATURĘ” (od 16.11.2026 bez ograniczania obrotów — ECU-DIA-005) |
| DTC-OUT-03 | Kanał świateł — zwarcie lub przeciążenie, **osobno dla postojowych, mijania i drogowych** (od 25.11.2026, ECU-AUX-004) | jw. | 3 próby | **K1** | Wyłączony tylko uszkodzony kanał; pozostałe światła pracują. Komunikat wskazuje kanał |
| DTC-OUT-04 | Kanał rozrusznika zablokowany załączony | napięcie na wyjściu mimo wyłączonego sterowania — IIS(OLOFF) przy DEN wysokim: U_IS > 0,20 V, pomiar ≥ 100 ms po wyłączeniu (arkusz 5.1, C.3; próg — decyzja Pawła 8.12.2026) | 200 ms | **K1** | Komunikat „ODŁĄCZ AKUMULATOR" |
| **DTC-OUT-05** | **Rozrusznik pracuje bez polecenia — sklejone styki przekaźnika** (od 11.11.2026, O-029) | obroty 100–800 obr/min > 3 s bez polecenia rozrusznika **i** napięcie akumulatora niższe o > 1,5 V od ostatniego spoczynkowego | 3 s | — | **Blokada startu (zapłon zablokowany)** + komunikat „ROZRUSZNIK PRACUJE BEZ POLECENIA — ODŁĄCZ AKUMULATOR”; ustępuje po zatrzymaniu wału |
| **DTC-OUT-06** | **Kanał aux — zwarcie lub przeciążenie, osobno dla aux 1, aux 2 i — w wariancie A — aux 3 (OUT5)** (od 25.11.2026; aux 3 od 30.12.2026) | diagnostyka BTS7008-2EPA | 3 próby | **K1** | Wyłączony tylko uszkodzony kanał; komunikat wskazuje kanał |
| **DTC-OUT-07** | **Wyjście PWM jasności lampy LED — przerwa linii, zwarcie do masy albo do plusa** (od 26.11.2026, ECU-AUX-005) | odczyt zwrotny poziomu linii (PA3) niezgodny ze stanem tranzystora: **faza wyłączenia — linia < 1,0 V** (przerwa albo zwarcie do masy; norma ≥ 2,4 V), **faza załączenia — linia > 3,0 V** (zwarcie do plusa; norma ≤ 0,5 V); między 1,0 a 1,6 V w fazie wyłączenia — bez decyzji. **Tylko gdy kanał mijania zasila lampę ≥ 100 ms, poza rozruchem i przy VBAT ≥ 9 V** (lampa bez zasilania ma linię na 0 V). Progi i warunki — decyzja Pawła 8.12.2026 (`scripts/lampa_pwm.py` p. 5) | 200 ms | **K1** | Komunikat „ŚWIATŁA — STEROWANIE JASNOŚCIĄ NIESPRAWNE”; przy zwarciu do plusa wyjście wyłączone; lampa dalej zasilana — jasność według jej ustawienia domyślnego |
| **DTC-OUT-08** | **Przerwa obciążenia kanału PROFET** (od 8.12.2026, C.3) — np. spalona żarówka, odłączony odbiornik | prąd w stanie WŁ. poniżej progu kanału z konfiguracji (domyślnie 0,1 A; 0 = wyłączone) | 500 ms | **K1** | Komunikat wskazuje funkcję i numer kanału; kanał sterowany dalej |

**Przebudowa DTC-IGN-02 i 03 — korekta 2026-10-11 po pomiarach koła impulsowego.** Dotychczasowe brzmienie mówiło o wzorze zębów i zgubionym zębie, czyli opisywało detekcję właściwą dla koła 60-2. **Beta 300 RR ma jeden wypust na obrót**, więc nie ma wzoru zębów ani zgubionego zęba — oba zapisy opisywały mechanizm, którego nie da się zrealizować.

W dwusuwie nie występuje też **utrata synchronizacji** w sensie czterosuwowym: silnik pali co obrót, jeden wypust to jedna iskra, nie ma dwuznaczności suwu do rozstrzygnięcia. Realnym zagrożeniem nie jest utrata fazy, tylko **fałszywy sygnał od instalacji zapłonowej**, który przesunąłby iskrę w przypadkowy kąt.

**Dlaczego DTC-IGN-03 jest klasy K0:** sygnał w miejscu, w którym wypustu być nie może, jest pomijany, a iskra pada od prawdziwego wypustu. Podwyższona liczba pominięć przechodzi w DTC-IGN-03a jako ostrzeżenie o jakości instalacji, a dwa obroty bez dobrego wypustu w DTC-IGN-02. Mechanizm — C.1.6.

**Dlaczego zablokowany rozrusznik nie trafia do K4**, mimo że niszczy mechanikę: odcięcie zapłonu nic tu nie daje. Zwarty kanał wysokiego napięcia pozostaje zwarty niezależnie od tego, czy silnik pracuje, a zgaszenie silnika nie przerywa pracy rozrusznika. Jedyne skuteczne działanie jest po stronie kierowcy — odłączenie zasilania. Wpisanie tego do K4 dawałoby złudzenie ochrony.

---

#### B.2.3 Blok AC-CDI: sterowanie i diagnostyka (przebudowa 25.10.2026, O-001)

**Zastępuje rozdział o VBG08H-E** (driver usunięty 15.10.2026, zapłon nie jest indukcyjny; poprzednia treść w historii repozytorium).

| Element | Rola | Wymaganie |
|---|---|---|
| Uzwojenie wzbudzające → dioda → kondensator zapłonowy | **Ładowanie sterowane przez ECU** (od 30.12.2026): Q3103 zwiera uzwojenie, żeby narósł prąd, i puszcza je na kondensator; koniec przy 250 V (C.1.5). Od 31.12.2026 dioda D3102 stoi w szeregu z uzwojeniem, więc prąd płynie tylko w jedną stronę (O-081). Samo uzwojenie daje przy kopnięciu tylko 19–51 V | ECU-IGN-025, Z14 |
| Tyrystor | Rozładowanie kondensatora przez uzwojenie pierwotne = iskra. Wyłącza się sam po spadku prądu poniżej prądu podtrzymania | — |
| **Bramka tyrystora sprzężona pojemnościowo** (kondensator szeregowy + dioda rozładowująca + rezystor bramka–katoda) | Zbocze z licznika zapłonu (TIM3) daje jeden krótki impuls prądu bramki; **zawieszone wyjście w stanie wysokim daje najwyżej jedną iskrę** | **ECU-IGN-005** |
| **Bramka AND w torze impulsu:** impuls z licznika zapłonu × zezwolenie z komparatora kill switcha, rezystory ściągające na obu wejściach | Druga ścieżka odcięcia (obok zwarcia uzwojenia wzbudzającego). **Komparator jest zezwoleniem, nie wetem:** zanik jego zasilania blokuje iskrę sprzętowo. Zastępuje tranzystor zwierający bramkę do katody (decyzja Pawła 1.11.2026) | ECU-SAF-001, -016 |
| **Klucz kill zwierający uzwojenie wzbudzające — MOSFET Q3103** (arkusz 3.1), sterowany **komparatorem ścieżki 1** (KILL_EN1) **i zezwoleniem procesora EXC_CHG_EN (PB4)**: tranzystory ściągające bramkę połączone szeregowo — STOP albo zdjęte zezwolenie zwiera uzwojenie; procesor nie może znieść zwarcia od kill. Bramka z VBAT_PROT tylko przy VDD5 (decyzje Pawła 3.12.2026, O-072) | Pierwsza ścieżka odcięcia: odcina energię kolejnych iskier. **Od 30.12.2026 tym samym kluczem ECU ładuje kondensator (C.1.5).** Bez zasilania rozwiera się — zanik zasilania pokrywa bramka AND | ECU-SAF-001 |
| **Klucz ogranicznika ładowania — tyrystor Q3102** (arkusz 3.1), osobny od klucza kill od 3.12.2026; odporność na narastanie napięcia **≥ 500 V/µs** (TN3050H: 1000 V/µs; 2× zmierzonych 230 V/µs) | Patrz „Ogranicznik ładowania” niżej | ECU-IGN-034 |
| **Ogranicznik ładowania kondensatora** (próg WN zasilany z obwodu WN → klucz zwierający uzwojenie wzbudzające) | **Zabezpieczenie** — zatrzymuje ładowanie, gdy napięcie kondensatora przekroczy próg; **bez firmware i bez zasilania ECU**. Szczegóły niżej | **ECU-IGN-034** |
| **Obwód tłumiący RC na tyrystorze + rezystor bramka–katoda** | Odporność na zakłócenia z przewodu cewki | **ECU-IGN-035** |
| Dzielnik napięcia uzwojenia wzbudzającego → ADC | Test obu ścieżek kill switcha przy zgaszeniu; diagnostyka utraty wzbudzającego; **moment iskry i kontrola sygnału wału (C.1.4, C.1.6)** | ECU-SAF-021, DTC-IGN-08, ECU-IGN-014 |
| Przechwytywanie wyzwolenia (wejście timera) | Porównanie rzeczywistego wyzwolenia ze zleconym | ECU-IGN-024 |
| Rozładowanie kondensatora po zatrzymaniu | Bezpieczeństwo serwisu | ECU-IGN-026 |

**Wymaganie dla firmware (bramka AND):** przez cały czas, gdy kill switch jest w STOP, wyjście licznika zapłonu (PC8) musi być w stanie niskim, a zapłon może wrócić dopiero po ponownej synchronizacji. Inaczej zwolnienie przycisku w chwili wysokiego stanu wyjścia przepuści zbocze i da jedną iskrę w przypadkowym kącie (`produkt.md` rozdz. 7, scenariusze negatywne).

**Czego impulsowa bramka nie robi:** nie chroni przed procesorem generującym fałszywe zbocza — każde zbocze to impuls. Przed tym chronią ECU-IGN-024 (reakcja od pierwszego zdarzenia), watchdog i obie ścieżki kill switcha.

**Pomiar napięcia kondensatora (od 1.11.2026, ECU-IGN-028):** ADC1 mierzy kondensator bez przerwy, co ≤ 5 µs; zapisana zostaje ostatnia próbka przed impulsem bramki — kondensator jest wtedy naładowany, a napięcie stoi. Po zatrzymaniu wału firmware śledzi rozładowanie (ECU-IGN-029).

**MPU (od 1.11.2026, ECU-SAF-023):** rejestry licznika zapłonu (TIM3 w A, HRTIM w B/C) w obszarze dostępnym tylko dla modułu zapłonu w trybie uprzywilejowanym. Wymaga systemu czasu rzeczywistego z obsługą MPU (np. FreeRTOS-MPU) i podziału zadań na uprzywilejowane i zwykłe.

**Pominięta iskra (O-003, poprawione 30.12.2026).** Uzwojenie bez obciążenia daje ok. 0,046 V na obr/min (pomiar), czyli ok. 440 V przy 9500 obr/min, a nie kilka kV. Gdy ładuje ECU, po naładowaniu do 250 V uzwojenie jest zwierane, więc pominięcie iskry nie podnosi napięcia (12 pominiętych z rzędu: do 258 V, `scripts/zaplon.py` D). Bez sterowania — uśpione ECU, zawieszony procesor, zdjęty ENDRV — kondensator ładuje się biernie, najwyżej do napięcia uzwojenia; powyżej progu zatrzymuje go ogranicznik.

**Ogranicznik ładowania (ECU-IGN-034, decyzja Pawła 9.11.2026):** próg wysokonapięciowy na kondensatorze (od 3.12.2026 łańcuch TVS 2 × TPSMB130A-VR, arkusz 3.1) załącza **własny klucz — tyrystor Q3102**. Do 3.12.2026 był to klucz wspólny z kill; rozdzielony po O-072 (decyzja Pawła). Prąd sterujący pobiera z obwodu WN, więc **działa bez firmware i bez zasilania ECU**. Klucz w stanie zwarcia prawie nie grzeje. Odrzucony sam ogranicznik przepięć (TVS/warystor): przy długim odcięciu musiałby stale rozpraszać moc uzwojenia.
- **Pokrywa:** wszystkie przyczyny pominiętej iskry wymienione wyżej. **Nie pokrywa:** rozwarcia własnego klucza Q3102 albo łańcucha TVS — od 3.12.2026 ścieżka 1 kill zostaje sprawna (osobny klucz Q3103), a zapasem dla napięcia jest zwarcie uzwojenia przez procesor (EXC_CHG_EN przy napięciu kondensatora > 380 V, ECU-IGN-041 — decyzja Pawła 3.12.2026); zakłóceń szybszych niż reakcja klucza — zostaje ochrona przepięciowa na kondensatorze.
- **Próg: 300 V ±10 % (270–330 V) — decyzja Pawła 2.12.2026** po pomiarze: kondensator fabrycznego CDI 246–251 V od wolnych obrotów do 9600 obr/min (szczyty 259 V), kopnięcie do 249 V; **≤ 60 % VDRM tyrystora (720 V)** i poniżej napięcia znamionowego kondensatora. Reakcja w obrębie półokresu.
- **Rola od 30.12.2026: tylko zabezpieczenie.** Ładowanie kończy ECU przy 250 V, poniżej najniższego progu ogranicznika 270 V. Dawny zapis „od 1500 obr/min ogranicznik działa w każdym obrocie jako regulator” opierał się na błędnym Z37. Ogranicznik przejmuje pracę, gdy Q3103 nie zwiera albo program źle steruje ładowaniem.
- **Zasób współdzielony:** od 3.12.2026 żaden z kill (osobny klucz). Zależy tylko od kondensatora, uzwojenia i własnego tyrystora; nie zależy od zasilania ECU, zegara ani procesora.
- **Zadziałanie bez usterki:** brak — ładowanie kończy się najwyżej przy 261 V, a najniższy próg to 270 V (−40 °C). **Test negatywny:** kopnięcie, rozruch rozrusznikiem i praca do 10 000 obr/min w temperaturze pokojowej — ogranicznik nie działa ani razu.

**Zapas przy niesprawnym ograniczniku (ECU-IGN-041, decyzja Pawła 3.12.2026).** Niezależnie od zwykłego sterowania ładowaniem watchdog analogowy ADC1 na CAP_V_SENSE (PC0, okres ≤ 5 µs, próbkowanie ≥ 92,5 cykla; arkusz 3.3) zwiera uzwojenie przy napięciu kondensatora **> 380 V** — przerwanie o najwyższym priorytecie po przerwaniu wału (≤ 2 µs) → DTC-IGN-12; szczyt ≤ 422 V przy VBAT 12 V i ≤ 442 V przy VBAT 7 V (kondensator 2,4 µF − 10 %, prąd uzwojenia 2,2 A) — w napięciu projektowym 600 V (ECU-IGN-027; `scripts/blok_cdi.py` p. 6). **Koniec zwarcia:** napięcie poniżej 250 V — po iskrze albo po samym rozładowaniu, także bez synchronizacji. Firmware nie może znieść zwarcia od kill — tranzystory ściągające bramkę są szeregowe. **Test negatywny (T-IGN-041):** w normalnej pracy i przy kopnięciu watchdog 380 V nie działa ani razu.

**Ogranicznik obrotów (C.2.2)** nie wymaga już zwierania uzwojenia na cały obrót: kondensator zostaje naładowany do 250 V i czeka na następną dozwoloną iskrę, a impulsy uzwojenia są liczone dalej.

**Pomiar prądu uzwojenia wzbudzającego (ECU-IGN-042, decyzja Pawła 8.12.2026).** Te same próbki CAP_V_SENSE co watchdog (ADC1, okres ≤ 5 µs): w pierwszym impulsie ładującym po iskrze nachylenie na odcinku 50–200 V, I = C · dU/dt (C z konfiguracji: 2,4 µF — C3101 ‖ C3102). Wynik = maksimum z obrotu, pokazywany w aplikacji i zapisywany w logu. Od 30.12.2026 ładowanie zaczyna się od prądu zwarcia, więc wynik jest bliżej szczytu. Pomijane: rozładowanie przy iskrze (nachylenie ujemne), ładowanie po odcięciu przez ECU-IGN-041 i ładowanie zaczęte powyżej 50 V. Przy niskich obrotach siła elektromotoryczna uzwojenia nie jest dużo większa od napięcia kondensatora, więc wynik jest zaniżony — bez znaczenia, bo ciepło liczy się przy wysokich. > 2,2 A w 10 kolejnych obrotach → DTC-IGN-13. Dokładność: błąd wzmocnienia łańcucha ≤ 3,8 % (przesunięcie się odejmuje) + tolerancja kondensatora ±10 % → ±14 % w teście T-IGN-042.

**Samoczynne załączenie tyrystora przy przełączaniu odcięć — wykluczone (O-003).** Napięcie anody rośnie najwyżej z szybkością prąd uzwojenia / pojemność kondensatora, a prąd ogranicza od góry szczyt napięcia / rezystancja uzwojenia (pomiar, kroki 2 i 4; Z23). Szacunkowo pojedyncze V/µs wobec ≥ 1000 V/µs tyrystora. Realne zagrożenie to **zakłócenie z wiązki na przewodzie cewki**, które kondensator sprzęga wprost na anodę — stąd obwód RC i rezystor bramka–katoda (ECU-IGN-035). Pojedyncza iskra w złym kącie może dać odbicie kopniaka, więc chroni zapobieganie, nie wykrywanie.

**Wartości elementów bramki** — tyrystor ST TN3050H-12GY-TR (`produkt.md` 3.2): impuls ≥ 2 × IGT maks. w −40 °C, narastanie ≤ 100 ns, tranzystor wzmacniający z VDD5 przed kondensatorem sprzęgającym, rezystor bramka–katoda 100–220 Ω. Indukcyjność uzwojenia pierwotnego cewki — pomiar (Z22).

**Rozładowanie przez cewkę (decyzja Pawła 30.12.2026, O-081).** Impuls na cewce to ćwiartka okresu drgań; cewka Bety ma ok. 61 µH. Dioda **D3107 między wyjściem cewki a masą**, jak w fabrycznym CDI: gdy kondensator się rozładuje, prąd cewki krąży przez nią. Iskra trwa dłużej, kondensator nie ładuje się na minus, a tyrystor i D3101 nie niosą prądu powrotnego. Szczyt 44–51 A przy cewce Bety, 96 A przy najmniejszej dopuszczalnej cewce 30 µH i napięciu progu ogranicznika, wobec 100 A z karty (`scripts/blok_cdi.py` p. 5). Dłuższy ogon iskry nie zmienia kąta zapłonu: mieszankę zapala jej początek.

##### Decyzja architektoniczna: impuls zapłonu generuje peryferium, nie program

**Decyzja 2026-09-20.** Impuls sterujący driverem zapłonu powstaje w liczniku mikrokontrolera, a nie przez zapis do rejestru portu z poziomu zadania. **W wariancie A jest to TIM3 (decyzja Pawła 30.12.2026)**, w B/C HRTIM. Powód: HRTIM liczy najdłużej 1,54 ms, a przy 1200 obr/min potrzeba 2,1 ms, więc zwłokę trzeba by składać z części. TIM3 ma te same cztery piny (PC6, PB5, PC8, PB7), przy 10 MHz liczy do 6,5 ms z krokiem 0,1 µs (0,006° przy 10 500 obr/min) i też startuje sprzętowo od czujnika.

Uzasadnienie liczbowe: przy 6000 obr/min jeden stopień obrotu wału trwa 27,8 µs, przy 10 000 obr/min — 16,7 µs. Wymaganie ECU-IGN-002 dopuszcza błąd ≤ 1,0° w 99,9 percentylu. Wyjście przełączane z poziomu zadania podlega opóźnieniom obsługi przerwań i szeregowania rzędu dziesiątek mikrosekund, czyli rzędu całego budżetu błędu — **wymaganie byłoby niespełnialne niezależnie od jakości kodu**. Układ porównania w timerze wystawia zbocze z jitterem rzędu nanosekund.

To jest standard branżowy, nie rozwiązanie autorskie: NXP eTPU to osobny procesor z własnym rdzeniem i pamięcią, z gotowymi funkcjami *Spark and Dwell Time*, sterowania wtryskiem i trybem kątowym; Infineon AURIX ma GTM, Renesas RH850 ma ATU. Decyzja porządkuje też wybór STM32G474 — układ wybrano za HRTIM, potrzebny w B/C do zapłonu TCI i dwóch wtryskiwaczy. Wariant A ma ten sam procesor, ale HRTIM nie używa (I.3).

##### Impulsowa bramka tyrystora — domknięcie ECU-IGN-005 (25.10.2026)

Dawne domknięcie (rejestr okresu HRTIM jako sufit czasu ładowania cewki) **przestało dotyczyć** — w CDI nie ma czasu ładowania sterowanego przez firmware, a pozycja O-004 wskazała, że rejestr okresu dzieli zegar z funkcją, którą miał chronić. Nowe zabezpieczenie jest **niezależne od zegara i firmware**: kondensator w torze bramki przenosi tylko zbocze, więc żaden stan wyjścia — także zamarznięty licznik — nie da ciągłego wyzwalania. Weryfikacja: T-IGN-005.

---

#### B.2.3a Stopień TCI [B/C]: sterowanie i diagnostyka (arkusze 3.4, 3.5; 6.12.2026)

Sprzęt (`produkt.md` 3.4): ładowanie cewki = IGN_GATE_CMD (PC8, HRTIM) × EN_IGN × KILL_EN1 × sprzętowy limit 8,7–11,4 ms; zamierzona iskra = silne ściągnięcie bramki, zezwalane przez PB4. Każde inne zdjęcie sterowania wygasza cewkę przez LVC, bez iskry.

- **PB4 (TCI_HARD_EN):** niski od resetu do końca inicjalizacji i synchronizacji; potem wysoki na stałe w PRACY i ROZRUCHU. Niski = każde zakończenie ładowania bez iskry — tak firmware wyłącza zapłon bez iskry „resztkowej”. W resecie PB4 = NJTRST z podciąganiem ~40 kΩ, R3416 4,7 kΩ trzyma 0,35 V (R3121 w B/C nieobsadzony).
- **Pierwsze ładowanie ≥ 12 ms** po ustawieniu PB4 i po każdym powrocie zezwolenia (kill, ENDRV) — sprzętowe opóźnienie ponownego uzbrojenia 8,7–11,4 ms (zatwierdzone 6.12.2026); wcześniejsze zakończenie ładowania wygasi cewkę bez iskry. Przy rozruchu bez znaczenia (obrót 100–200 ms).
- **Dwell ≤ 8,0 ms** w każdym punkcie kalibracji (limit sprzętowy od 8,7 ms); **cel prądu ≤ 6 A** (ograniczenie sprzętowe od 7,1 A przy 85 °C — praca w ograniczeniu = ~100 W w IGBT).
- **Prąd cewki na PC0** (61,8 mV/A, 13 mA/LSB): próbka z HRTIM na końcu ładowania (prąd przed iskrą — log, adaptacja dwell od napięcia); ciągła konwersja z watchdogiem analogowym.
- **Odczyt TCI_GON na PB7** (HRTIM EEV3, R3417 — zatwierdzone 6.12.2026): zbocze opadające TCI_GON bez zbocza HRTIM = zadziałał limit, kill albo ENDRV — rozróżnienie po stanie KILL_EN1 / ENDRV.
- **Kompensacja opóźnienia iskry:** od zbocza HRTIM do przerwania prądu ~1 µs (Q3401, Q3505, czas magazynowania Q3503) + td(off) IGBT 4,6 µs — stała w budżecie kąta (C.1.9).
- **DTC — propozycje, progi i reakcje do zatwierdzenia przy etapie B/C:** (1) prąd > 5 A w ≤ 0,3 ms od początku ładowania — zwarcie COIL_OUT do plusa albo zwarcie uzwojenia; bez reakcji firmware każde ładowanie to ~120 W w IGBT; (2) prąd < 1 A na końcu ładowania — przerwa cewki, IGBT albo bocznika; (3) zbocze TCI_GON od limitu — błąd HRTIM / zegara. Każdy wymaga testu negatywnego (rozruch przy 7 V, pełne obroty) przed zapisaniem progu.

#### B.2.4 Grupa 3 — komunikacja i zasilanie (decyzja 2026-09-20)

| DTC | Usterka | Wykrycie | Potwierdzenie | Klasa | Reakcja |
|---|---|---|---|---|---|
| DTC-COM-01 | Zanik komunikacji z HMI | brak poprawnej ramki od HMI | 1000 ms (ECU-DIA-003) | **K1** | Log + praca silnika bez zmian |
| DTC-COM-02 | Ramka odrzucona — suma kontrolna lub licznik sekwencyjny | pojedyncze odrzucenie | — | **K0** | Tylko licznik odrzuceń |
| DTC-COM-02a | Seria odrzuceń — pogorszona jakość magistrali | > 10 odrzuceń w 1 s | — | **K1** | Komunikat „ZAKŁÓCENIA MAGISTRALI" |
| DTC-COM-03 | Kontroler CAN w stanie bus-off | flaga peryferium FDCAN | — | **K1** | Automatyczne odzyskiwanie; 3 wystąpienia w 10 s → komunikat |
| DTC-COM-04 | Niezgodność wersji protokołu ECU↔HMI | wymiana numerów wersji przy nawiązaniu połączenia (SYS-COM-005) | natychmiast | **K1** | **HMI wygasza wszystkie dane i wyświetla wyłącznie komunikat o niezgodności** — patrz decyzja niżej |
| **DTC-COM-05** | **HMI nie odpowiada mimo restartów zasilania** | 3 kolejne restarty zasilania HMI (SYS-COM-010) bez odzyskania ramek | — | **K1** | Log; dalej jedna próba restartu co 60 s; praca silnika bez zmian |
| **DTC-HMI-01** | **Przyciski HMI — stan nieprawidłowy lub zwarcie kabla** (od 9.11.2026, O-035) | zgłoszenie z HMI: odczyt drabinki poza oknami albo r < 0,016 przez > 1 s | 1 s | **K1** | Log; przyciski nieaktywne do ustąpienia; odblokowanie K4 kill switchem |
| **DTC-HMI-02** | **Przycisk HMI zablokowany** (od 9.11.2026, O-035) | zgłoszenie z HMI: przycisk trzymany > 30 s | 30 s | **K1** | Log; przycisk ignorowany do zwolnienia |
| **DTC-HMI-03** | **Panel HMI powyżej granicy pracy** (od 11.11.2026, O-034) | zgłoszenie z HMI: temperatura panelu > 70 °C | — | **K0** | Log z maksymalną temperaturą i czasem trwania; HMI ogranicza podświetlenie do 50 % (HMI-UI-004) |
| **DTC-HMI-04** | **Błędny układ ekranu HMI** (od 25.11.2026, O-055) | zgłoszenie z HMI: suma kontrolna albo wersja układu niezgodna przy starcie | — | **K1** | HMI pokazuje układ domyślny z firmware; ostrzeżenie „UKŁAD EKRANU USZKODZONY — WGRAJ PONOWNIE”; silnik bez zmian (HMI-UI-013) |
| **DTC-HMI-05** | **Czujnik światła HMI — usterka** (od 25.11.2026, O-055) | zgłoszenie z HMI: brak odpowiedzi albo wartość poza zakresem | 2 s | **K0** | Jasność 100 % (z ograniczeniem HMI-UI-004); log (HMI-UI-014) |
| **DTC-HMI-06** | **Termistor przy ekranie — przerwa albo zwarcie** (od 2.01.2027) | zgłoszenie z HMI: odczyt < 5 % albo > 97 % napięcia odniesienia (−40…+100 °C to 8,3–96,6 %) | 2 s | **K0** | Jasność bez ograniczenia temperaturowego (decyzja Pawła 2.01.2027); log |
| **DTC-HMI-07** | **Pamięć obrazów HMI nie działa** (od 2.01.2027) | zgłoszenie z HMI: 3 próby bez odpowiedzi albo obie kopie zasobów systemowych z błędną sumą, przy starcie | — | **K1** | Ekran awaryjny z czcionek wbudowanych (HMI-SYS-003); silnik bez zmian |
| **DTC-HMI-08** | **Układ graficzny HMI nie działa** (od 2.01.2027) | zgłoszenie z HMI: 3 nieudane uruchomienia układu po zatrzymaniu licznika klatek | — | **K1** | Ekran ciemny, próba co 60 s; silnik bez zmian |
| **DTC-HMI-09** | **Podświetlenie ekranu nie działa** (od 2.01.2027) | zgłoszenie z HMI: BL_FAULT_N niski w ponad połowie odczytów (warunki: J.3) | 2 s | **K1** | Log; sterownik sam ponawia; silnik bez zmian |
| DTC-PWR-05 | Napięcie akumulatora niskie przy pracującym silniku | < 11,0 V **przy obrotach > 2000 obr/min**; ustąpienie ≥ 11,5 V | 5 s | **K1** | Ostrzeżenie „ŁADOWANIE — AWARIA" |
| DTC-PWR-06 | Napięcie krytycznie niskie | < 9,0 V, **nie przy pracującym rozruszniku i 2 s po nim** (E.2.4); ustąpienie ≥ 9,5 V | 2 s | **K1** | Ostrzeżenie krytyczne; poniżej 9,0 V wychodzimy poza SYS-ENV-001 |
| DTC-PWR-07 | Przepięcie | > 16,5 V | 200 ms | **K1** | Ostrzeżenie + **załączenie wentylatora jako obciążenia**; wyłączenie po spadku poniżej 15,5 V |
| DTC-PWR-08a | **Zasilanie czujników VSOUT1 poza zakresem** (od 1.11.2026) | ADC poza 4,50–5,50 V albo flaga UV/OV/ograniczenia prądu z PMIC | 100 ms | **K2 w MVP-A, K3 w B/C** | **MVP-A:** wszystkie czujniki z wiązki na wartościach zastępczych (B.2.1), bez limitu obrotów. **B/C:** grupa G3 — strategia jak przy utracie TPS (B.3.1) |
| DTC-PWR-08b | **Szyna VDD5 poniżej zakresu pracy MAX9926 albo przepięcie VDD5** (od 1.11.2026; próg i rozruch od 25.11.2026, O-044) | ADC VDD5 **< 4,55 V** (4,50 V z karty MAX9926 + zapas na błąd pomiaru ±1 %) albo flaga przepięcia VDD5 z PMIC (ENDRV już niski sprzętowo) | 100 ms | **K4 w PRACY; w ROZRUCHU i GOTOWOŚCI — bez zatrzasku** | **PRACA:** silnik gaśnie, **przyczyna źródłowa dla zatrzasku** — patrz decyzja niżej. **ROZRUCH, GOTOWOŚĆ:** iskra zablokowana, synchronizacja → BRAK (C.1.12), zapis w logu; po powrocie VDD5 rozruch można ponowić |
| DTC-PWR-09 | Szyna 3,3 V poza zakresem | ADC poza 3,15–3,45 V | 100 ms | **K1** | Ostrzeżenie + wymuszony zapis logu; przy dalszym spadku sprawę przejmuje brown-out (DTC-SAF, grupa 4) |
| DTC-PWR-10 | Zasilanie czujników VSOUT1 (PMIC) nie załączyło się | brak napięcia na szynie czujników po 5 ms od załączenia | 3 próby | **K3** | Blokada wyjścia ze stanu GOTOWOŚĆ — bez tej szyny nie ma odczytów czujników |

**Warunek obrotów przy DTC-PWR-05 jest konieczny.** Przy rozruchu zapad napięcia do 9 V jest normalny — rozrusznik pobiera kilkadziesiąt amperów. Bez warunku `obroty > 2000` ECU zgłaszałoby awarię ładowania przy każdym odpaleniu i kierowca przestałby zwracać uwagę na ten komunikat, co jest gorsze niż jego brak.

**Rozdzielenie DTC-PWR-08 — korekta wprowadzona 2026-09-22 po uwadze Pawła.** Pierwotnie awaria szyny 5 V miała jedną klasę K3 z ograniczeniem obrotów. To było niepełne: **MAX9926 jest zasilany z tej szyny**, więc przy jej zaniku nie ma czego ograniczać — silnik gaśnie z braku sygnału obrotów. Ograniczenie ma sens wyłącznie w paśmie, w którym szyna jest poza tolerancją, a układ dalej pracuje (4,50–5,50 V wg karty katalogowej MAX9926, przy progu wykrycia 4,75–5,25 V). Stąd dwie pozycje zamiast jednej.

Klasa K4 dla DTC-PWR-08b nie narusza zamkniętej listy zdarzeń odcinających z B.1.1 — odcięcie następuje przez zdarzenie 6 (utrata sygnału synchronizacji), które na tej liście jest. DTC-PWR-08b wskazuje przyczynę źródłową, nie tworzy nowego zdarzenia odcinającego.

##### Domeny zasilania — co pracuje w warunkach karty (25.11.2026, O-044)

**Przypadek „szyna 5 V = utrata sygnału obciążenia” nie występuje od 1.11.2026:** VDD5 (wewnętrzna) i VSOUT1 (czujniki w wiązce) to osobne szyny PMIC z osobnymi reakcjami (ECU-PWR-008a). Poniżej — dla każdego zakresu, które elementy pracują w gwarantowanych warunkach.

| Szyna i zakres | W warunkach karty | Wykrycie | Reakcja |
|---|---|---|---|
| **Akumulator 9,0–16,0 V** | wszystko (SYS-ENV-001) | ADC PE15 | — |
| **Akumulator 7,0–9,0 V** | PMIC i wszystkie szyny w regulacji; zapłon A z uzwojenia wzbudzającego (kopnięcie przy 7 V — A14) | ADC | DTC-PWR-06 — ostrzeżenie |
| **Akumulator ~5,2–7 V** (szacunek: spadek na diodzie polaryzacji i przetwornicy VDD6) | 3,3 V w regulacji (karta PMIC R1.3: działa do 4,5 V na VBATP); VDD6 w dropoucie; VDD5 zaczyna spadać | flaga VDD5_UV PMIC, ADC VDD5 | wg wiersza VDD5 |
| **VBATP < 4,5 V** | PMIC wyłączony | sprzętowo | NRES i ENDRV niskie — brak iskry niezależnie od firmware |
| **VDD5 4,55–5,20 V** | MAX9926 (4,5–5,5 V), TJA1043 VCC, bramka AND, komparator kill (dobór: praca od 4,5 V), sterowanie bramki tyrystora (wymiarowane przy 4,5 V) | ADC PD14 | — |
| **VDD5 4,50–4,55 V** | w karcie, ale w niepewności pomiaru | ADC PD14 | DTC-PWR-08b może zadziałać — po stronie bezpiecznej |
| **VDD5 < 4,50 V** | **MAX9926 i TJA1043 poza kartą**; komparator kill — nieokreślony; PMIC tylko ustawia flagę (tab. 5-2: NRES, ENDRV bez zmian) | ADC PD14 < 4,55 V | **DTC-PWR-08b:** w PRACY K4; w ROZRUCHU i GOTOWOŚCI blokada iskry bez zatrzasku. Ochrona wyłącznie programowa — firmware działa, bo 3,3 V jest w regulacji |
| **VDD5 5,20–5,45 V** (przepięcie) | — | PMIC sprzętowo | ENDRV niski — zapłon odcięty; DTC-PWR-08b |
| **3,3 V 3,17–3,43 V** | procesor, S25FL128L, AIS2IH, KP464 | ADC (DTC-PWR-09 poza 3,15–3,45 V) | — |
| **3,3 V < 3,00–3,17 V** | — | PMIC sprzętowo | RESET: NRES i ENDRV niskie |
| **3,3 V > 3,43–3,60 V** | — | PMIC sprzętowo | ENDRV niski |
| **VSOUT1 4,50–5,50 V** | czujniki w wiązce, odczyt stosunkowy | ADC PC2 + flagi PMIC | — |
| **VSOUT1 poza 4,50–5,50 V** | — | jw. | DTC-PWR-08a: MVP-A — wartości zastępcze bez limitu obrotów; B/C — K3 |

**Wnioski dla schematu:**
- **Sterowanie bramki tyrystora wymiarowane przy VDD5 = 4,50 V**, nie 5,0 V — impuls ≥ 2 × IGT maks. w −40 °C musi być spełniony przy dolnej granicy pracy (`produkt.md` 3.2).
- **Komparator kill switcha:** w arkuszu kwalifikacji (pole 7) — praca od 4,5 V i stan wyjścia przy zasilaniu poniżej minimum. Między 4,5 V a jego minimum zezwolenie bramki AND nie jest gwarantowane — ochrona przez DTC-PWR-08b i drugą ścieżkę kill.
- **Komparator ścieżki 1 kill switcha** (zwarcie uzwojenia wzbudzającego): TLV1822-Q1 pracuje od 2,4 V, poniżej — POR (wyjścia w stanie wysokiej impedancji → STOP, arkusz 3.2); najniższe napięcie, przy którym sam klucz jeszcze zwiera — arkusz 3.1.
- **Szacunek ~5,2 V** na akumulatorze dla progu VDD5 — do potwierdzenia pomiarem na prototypie (T-PWR-008a, przemiatanie napięcia akumulatora).

##### Nadzór odniesienia ADC (O-025, decyzje Pawła 9.11.2026)

Sprzęt: `produkt.md` 5.1. VREF+ = VDDA (VDD3/5 przez filtr LC).

- **Korekcja:** VREFINT w każdej sekwencji skanowania: VREF+ = 3,0 V × VREFINT_CAL / VREFINT_DATA; tym VREF+ przeliczane są wszystkie pomiary bezwzględne. Pomiary stosunkowe (czujniki na VSOUT1, NTC na płytce) korekcji nie potrzebują.
- **Kontrola krzyżowa co 100 ms:** VMON_BG PMIC (2,5 V ±2 %, multiplekser PMIC A.8, pin PD9) daje VREF+ drugą drogą. **Rozbieżność > 5 % przez 1 s → DTC-SYS-17** (decyzja Pawła 9.11.2026). Najgorszy przypadek tolerancji: VMON_BG ±2 % + VREFINT ±0,6 % (Z24) + offset ADC i ustalanie ±0,3 % ≈ 2,9 %; błąd wzmocnienia ADC się znosi, bo oba odniesienia mierzy ten sam przetwornik.
- **Druga droga pomiaru szyn** (VDD5/2, VSOUT1/4, VBATP/10 z multipleksera PMIC) służy do rozstrzygnięcia, czy przy DTC-PWR-08a/08b uszkodzona jest szyna, czy dzielnik — bez własnego progu.
- **Multiplekser PMIC:** przełączanie od wysokich napięć do niskich (karta 5.4.9.1), czas ustalania przed próbką, czas próbkowania ADC dopasowany do rezystancji wyjścia (3–15 kΩ dla VMON_BG, do 200 kΩ dla VBATP). Pin DIAG_OUT wspólny z multiplekserem cyfrowym — podział czasowy.
- **Próbki poza chwilą wyładowania CDI** — chwila iskry jest znana z licznika zapłonu.
- **Zadziałanie bez usterki:** skrajne temperatury, stan przejściowy po przełączeniu multipleksera, za krótki czas próbkowania, zakłócenie od iskry. Przeciwdziała filtr 1 s, czas ustalania i próbkowanie poza iskrą. **Test negatywny:** −40…+85 °C i praca do 10 000 obr/min — brak DTC-SYS-17.

##### Decyzja — niezgodność wersji protokołu (2026-09-20)

**Przyjęte: każda niezgodność wersji wygasza dane na HMI.** Wyświetlacz pokazuje wyłącznie komunikat o niezgodności wraz z obiema wersjami; żadna wartość pomiarowa się nie pojawia.

Rozważany był podział na niezgodność `major` (dane wygaszone) i `minor` (dane pokazywane z ostrzeżeniem). **Odrzucony na rzecz jednej reguły.** Uzasadnienie wyboru: jedna ścieżka w kodzie i jeden przypadek testowy zamiast dwóch, brak klasy błędów polegających na złej ocenie, które pole jeszcze wolno zinterpretować. Przy wskazaniach, od których zależy prowadzenie motocykla, brak wskazania jest jednoznaczny, a wskazanie możliwie fałszywe — nie.

**Koszt tej decyzji i jak go usuwamy.** Skutkiem ubocznym jest to, że aktualizacja samego ECU zostawia kierowcę bez wskazań do czasu aktualizacji HMI. **Rozwiązanie przenoszone do punktu H (bootloader): pakiet aktualizacyjny zawiera obrazy firmware ECU i HMI razem, a aktualizacja jest jedną transakcją** — ECU jest nadrzędne na magistrali i potrafi przeprogramować HMI (SYS-COM-001a), więc rozdzielenie tych dwóch aktualizacji nie jest nikomu potrzebne. Przy takim pakiecie niezgodność wersji przestaje występować w normalnej eksploatacji i zostaje wyłącznie jako zabezpieczenie na wypadek podmiany jednego z modułów.

##### Decyzja — kolejność diagnozowania przy awarii szyny 5 V (2026-09-20)

**Przyjęte: przy jednoczesnym wystąpieniu DTC-PWR-08 i DTC-IGN-01 firmware zapisuje obie usterki, ale jako przyczynę podaje awarię zasilania.** (DTC-IGN-01 od 30.12.2026 bez zatrzasku.)

Powód wynika z topologii, nie z preferencji: MAX9926 pracuje na szynie 5 V, więc jej awaria zabiera sygnał obrotów i silnik gaśnie z DTC-IGN-01. Bez reguły pierwszeństwa w logu zostałby „brak sygnału obrotów", co poprowadziłoby diagnostykę do cewki VR i okablowania czujnika — czyli w miejsce, gdzie nic nie jest uszkodzone.

**Zasada ogólna:** gdy jedna usterka jest fizyczną przyczyną drugiej, macierz wskazuje przyczynę źródłową jako powód przejścia w stan awarii. Pozostałe zapisywane są jako towarzyszące. Druga para tego rodzaju to DTC-PWR-10 i usterki odczytu czujników.

##### Odrzucone — MAX9926 poza przełącznikiem obciążenia (2026-09-20) — *nieaktualne od 1.11.2026: przełącznik zastąpiony PMIC, MAX9926 na VDD5, które w uśpieniu jest wyłączone razem z PMIC*

**Propozycja postawiona i wycofana tego samego dnia, po sprawdzeniu karty katalogowej.**

Propozycja brzmiała: zasilić MAX9926 bezpośrednio z przetwornicy 5 V i usypiać go własnym wejściem SHDN, żeby usunąć jeden z dwóch szeregowych punktów awarii w torze sygnału obrotów (dziś są to przetwornica **i** przełącznik obciążenia).

**Powód wycofania — karta katalogowa MAX9926:**

| Parametr | Wartość |
|---|---|
| Wejście shutdown lub standby | **nie istnieje** — układ ma tryby pracy A1, A2, B, C, żaden nie redukuje poboru |
| Prąd zasilania ICC | **4,7 mA typowo, 10 mA maksymalnie** |

Propozycja opierała się na założeniu, że układ ma wejście SHDN. Nie ma. Nawet gdyby miało to być odcięcie samym EN przetwornicy, 4,7 mA to ponad trzydziestokrotność całego budżetu uśpienia ECU (150 µA, ECU-PWR-001) i około 3400 mAh miesięcznie — więcej niż pojemność akumulatora. **Odcięcie zasilania jest jedyną drogą, a przełącznik obciążenia jest do tego właściwym miejscem.**

Zapis ten zostaje w dokumencie jako ostrzeżenie: rozdz. 6.4 dokumentu procesu **już zawierał** ten wniosek przy odrzucaniu wybudzania sygnałem obrotów, a propozycja i tak powstała. Przy okazji poprawiono tam oszacowanie poboru z „2 mA" na rzeczywiste 4,7 mA.

**Zagrożenie, które propozycja miała usunąć, pozostaje realne i jest adresowane inaczej:** awaria przełącznika obciążenia oznacza brak sygnału obrotów przy sprawnej reszcie toru. Odpowiedzią jest **ECU-PWR-010 i DTC-PWR-10** — wykrycie braku napięcia na szynie czujników po 5 ms od załączenia i zablokowanie wyjścia ze stanu GOTOWOŚĆ z jawnym komunikatem. Cicha awaria staje się awarią zdiagnozowaną, zanim kierowca zacznie kopać.

---

#### B.2.5 Grupa 4 — bezpieczeństwo, autotest i pamięć (decyzja 2026-09-22)

| DTC | Usterka | Wykrycie | Potwierdzenie | Klasa | Reakcja |
|---|---|---|---|---|---|
| DTC-SAF-01 | **Przerwa w przewodzie kill switcha lub rozłączona wtyczka** | napięcie na wejściu powyżej górnego progu (powyżej poziomu RUN; wariant NO od 2.12.2026) | 50 ms | **K4** | Odcięcie sprzętowe (komparator) + zatrzask + komunikat „PRZERWA W PRZEWODZIE KILL SWITCHA" |
| *zdarzenie, nie kod usterki* | Kill switch naciśnięty | napięcie w oknie środkowym | 50 ms | — | Normalne gaszenie silnika, **bez zatrzasku**, wpis w logu jako zdarzenie (dawny DTC-SAF-01a, zmiana 25.11.2026) |
| DTC-SAF-02 | Reset watchdoga | rejestr przyczyny resetu w procesorze (IWDG, WWDG) **albo reset z PMIC przy ostatnim zapisanym WD_FAIL_CNT ≥ 5** (B.4) | natychmiast | **K4** | Zatrzask + zapis migawki (B.2.5.3) + inkrementacja licznika |
| DTC-SAF-03 | Trzeci reset watchdoga | licznik ≥ 3, zerowany po 60 s bezawaryjnej pracy silnika (ECU-SAF-006) | — | **K4** | Stan AWARIA trwały, koniec prób startu, kasowanie wyłącznie aplikacją desktop |
| DTC-SAF-04 | Zapaść napięcia (brown-out) | **reset nieplanowany:** zasilenie lub NRES z PMIC przy ustawionym znaczniku „ECU pracuje” (B.4). **Sama flaga BOR nie wystarcza** — ustawia się przy każdym włączeniu zasilania (poprawka 4.11.2026) | natychmiast | **K4** | Zatrzask + zapis migawki |
| DTC-SAF-05 | **Potwierdzona wywrotka** | kąt przechyłu **> 65°** z AIS2IH, **ważny tylko przy 0,8–1,2 g** (ECU-SAF-005) | **3 s nieprzerwanie; kąt nieważny zeruje licznik** | **K4** | Odcięcie + zatrzask |
| **DTC-SAF-06** | **Jedna ścieżka odcięcia kill switcha nie zadziałała** | przy przejściu w STOP: **dodatnie** napięcie uzwojenia wzbudzającego nie spadło poniżej **10 V** (zwarte ≤ 5,2 V z błędem pomiaru, niezwarte ≥ 19 V od 400 obr/min; ujemne widać zawsze, bo pomiar jest przed diodą D3102) **albo** linia wyzwalania tyrystora nie jest zablokowana (odczyt zwrotny) | 1 zdarzenie | **K1** | Ostrzeżenie „KILL SWITCH — USTERKA JEDNEJ ŚCIEŻKI”; kolejny start dozwolony — druga ścieżka działa (ECU-SAF-021) |
| **DTC-SAF-07** | **Kill aktywny przy próbie rozruchu** (od 2.12.2026, wariant NO — zastępuje „poziom poniżej RUN, bez odcięcia” z 1.11.2026) | ADC poniżej dolnego progu w chwili naciśnięcia START — wciśnięty kill albo zwarcie przewodu do masy, przerwa R_pull, zwarcie R_par | 50 ms | **K1** | Odcięcie już działa sprzętowo (dolny próg). Komunikat „KILL AKTYWNY — PUŚĆ PRZYCISK. JEŚLI NIE WCIŚNIĘTY: ZWARCIE PRZEWODU” na HMI; zapis w logu |
| **DTC-SAF-08** | **Kill switch: niezgodność odczytu ADC z wyjściami układów progowych** | stan z ADC inny niż stan komparatora ścieżki 2 albo komparatora ścieżki 1 (odczyt zwrotny) | 50 ms | **K1** | Ostrzeżenie i zapis w logu; ścieżki sprzętowe działają niezależnie |
| DTC-SYS-02 | Błędna suma kontrolna firmware | autotest pełny przy starcie | — | — | **Brak startu**, komunikat, wejście w tryb bootloadera |
| DTC-SYS-03a | **Błędna suma kontrolna map sterowania** (zapłon, wtrysk, korekty, progi wentylatora, próg ogranicznika) | autotest pełny przy starcie | — | — | **Blokada startu silnika** + komunikat „MAPY USZKODZONE — WGRAJ PONOWNIE" |
| DTC-SYS-03b | **Błędna suma kontrolna konfiguracji użytkownika** (obwód koła, jednostki, akumulator, profil map; wygląd HMI — DTC-HMI-04) | autotest pełny przy starcie | — | **K1** | Podstawienie wartości domyślnych + ostrzeżenie. **Silnik pracuje normalnie** |
| **DTC-SYS-03c** | **Błędna suma kontrolna profilu granic** (od 25.11.2026, O-021) | autotest pełny przy starcie | — | — | **Blokada startu silnika** + komunikat „KALIBRACJA USZKODZONA — WGRAJ PONOWNIE” (D.1) |
| DTC-SYS-04 | Błąd testu RAM | autotest pełny przy starcie | — | — | Brak startu, komunikat |
| DTC-SYS-05 | Brak komunikacji z pamięcią S25FL128L | 3 nieudane odczyty SPI | 3 próby | **K1** | Logowanie i czarna skrzynka nieczynne, silnik pracuje |
| DTC-SYS-06 | Błąd zapisu do pamięci | weryfikacja odczytem po zapisie | 3 próby na różnych sektorach | **K1** | Po wyczerpaniu prób jak DTC-SYS-05 |
| DTC-SYS-07 | Brak wolnych sektorów lub zużycie pamięci | licznik cykli kasowania sektora | — | **K0** | Nadpisywanie najstarszych wpisów, zapis zdarzenia |
| DTC-SYS-08 | Zegar utracił czas | domena podtrzymywana nieważna przy starcie (od 29.11.2026: wyczerpane lub wyjęte ogniwo CR2032 — odłączenie akumulatora domeny nie kasuje) | — | **K0** | Znaczniki czasu względne od startu, **oznaczone w logu jako niepewne**; czas ustawia aplikacja desktop |
| DTC-SYS-10 | Niespójny licznik motogodzin | suma kontrolna rekordu | — | **K1** | Odtworzenie z ostatniego spójnego zapisu, zdarzenie w logu |
| **DTC-SYS-11** | **Naruszenie ochrony pamięci (MPU)** | wyjątek MemManage — zapis do chronionego obszaru, np. rejestrów licznika zapłonu spoza modułu zapłonu (ECU-SAF-023) | natychmiast | **K4** | Reset z zapisem migawki i przyczyny, jak DTC-SAF-02; wlicza się do licznika resetów (ECU-SAF-006) |
| **DTC-SYS-12** | **Utrata domeny podtrzymywanej** (od 4.11.2026; od 29.11.2026 niezależnie od Pwon) | domena nieważna przy starcie (B.4) | — | **K1** | Log, ostrzeżenie; czas niepewny jak DTC-SYS-08. Wskazuje wyczerpane lub wyjęte ogniwo CR2032, usterkę gniazda albo diody (arkusz 1.3) |
| **DTC-SYS-13** | Temperatura wnętrza ECU — próg T1 | **> 85 °C** (cieplejszy z dwóch NTC); ustąpienie < 80 °C | 5 s | **K1** | Ostrzeżenie na HMI (ECU-SAF-020) |
| **DTC-SYS-14** | Temperatura wnętrza ECU — próg T2 | **> 95 °C** (jw.); ustąpienie < 90 °C | 5 s | **K1** | Wyłączenie świateł i wyjść aux; wentylator chłodnicy i rozrusznik pozostają (ECU-SAF-020) |
| **DTC-SYS-15** | Temperatura wnętrza ECU — próg T3 | **> 120 °C na dwóch niezależnych czujnikach naraz** (NTC i czujnik MCU) | 10 s | **K4** | Zgaszenie silnika, zatrzask; odblokowanie po ostygnięciu poniżej 95 °C (ECU-SAF-020, zatrzymanie nr 9 z listy B.1.1) |
| **DTC-SYS-16** | Czujnik temperatury ECU niewiarygodny | odczyt poza zakresem fizycznym (przerwa/zwarcie NTC) albo rozbieżność NTC–MCU > 20 °C (odczyt MCU po odjęciu nagrzewania własnego) | 1 s | **K1** | Kod usterki; **czujnik nie może uczestniczyć w T3** — zgaszenie termiczne nieczynne do usunięcia usterki |
| **DTC-SYS-17** | **Niezgodność odniesień ADC** (od 9.11.2026, O-025) | VREF+ z VREFINT różni się od VREF+ z VMON_BG PMIC o **> 5 %** | 1 s | **K1** | Ostrzeżenie; wstrzymane diagnostyki oparte na wartościach bezwzględnych (pomiar kondensatora ECU-IGN-028/029, spójność drabinki kill B.2.5.1); wartości bezwzględne w logu oznaczone jako niepewne; pomiary stosunkowe bez zmian; **na silnik bez wpływu** |
| **DTC-SYS-18** | **Konfiguracja sprzętowa niezgodna z płytką** (od 25.11.2026, O-021) | kod wariantu z rezystora (PB2) różny od wariantu w profilu granic albo poza oknami | przy starcie | — | **Blokada startu silnika** + komunikat z oboma wariantami (D.1) |
| **DTC-SYS-19** | **Słabe ogniwo domeny podtrzymywanej** (od 29.11.2026, ECU-PWR-014) | odczyt VBAT/3 (kompensowany temperaturowo) < 85 % odniesienia albo < 1,9 V | 3 kolejne wybudzenia | **K1** | Log, komunikat na HMI „Wymień ogniwo zegara CR2032 (−40 °C)”; silnik bez zmian. Ustępuje po 3 wybudzeniach z odczytem ≥ 90 % odniesienia |

**Zakres autotestu pełnego:** DTC-SYS-02, 03a, 03b, 04. Wykonywany po podłączeniu akumulatora i po aktualizacji firmware.

**Zakres autotestu skróconego przy zwykłym wybudzeniu — domyka ECU-PWR-003a:** suma kontrolna map sterowania (DTC-SYS-03a) **oraz** odczyt identyfikatora pamięci S25FL128L (DTC-SYS-05). Pominięte: suma kontrolna firmware i test RAM. Uzasadnienie: firmware i RAM nie zmieniają się między uśpieniem a wybudzeniem — od ostatniego pełnego testu nikt ich nie dotykał. Mapy natomiast mogły zostać nadpisane przez aplikację desktop tuż przed uśpieniem, a to jedyna rzecz w tym zestawie, która potrafi się zmienić bez restartu. Suma kontrolna map to pojedyncze przejście przez kilkadziesiąt kilobajtów — mieści się w budżecie 200 ms (ECU-PWR-003) z zapasem.

---

##### B.2.5.1 Kill switch — rozpoznanie trzech stanów (decyzja 2026-09-22; **wariant zwierny NO od 2.12.2026**)

**Zmiana 2.12.2026 (decyzja Pawła, O-015): obwód dla fabrycznego przycisku zwiernego (NO).** Pomiar 30.11.2026: przycisk Bety po naciśnięciu zwiera sygnał do masy, jest dwuprzewodowy i odizolowany od kierownicy — typowy dla platformy enduro. Poprzedni wariant (styk rozwierny: zwarty = RUN, jeden próg na ścieżkę, R_ser i R_par w module) zastąpiony; jego analiza uszkodzeń z 1.11.2026 — `HISTORIA.md` i repozytorium.

Problem (bez zmian): ECU-SAF-002 wymaga odróżnienia przerwy w przewodzie od naciśnięcia przycisku.

**Rozwiązanie:**

```
        5 V
         │
        R_pull (w ECU)
         │
         ├──────────────► wejście ADC mikrokontrolera (rozpoznanie 3 stanów)
         │
         ├──────────────► okno: dolny i górny próg ──► bramkowanie EN (niezależne od FW),
         │                 w każdej z dwóch ścieżek odcięcia (B.1.3)
         │
      ─ ─┼─ ─ ─ ─ ─ ─ ─ ─ ─ złącze ─ ─ ─ ─ ─ ─ ─ ─ ─
         │  przewód sygnałowy
         ├── styk kill switcha (NO) ──┐   (zwarty = STOP)
         │                            │
        R_par (zalany przy przycisku) │
         │                            │
         └────────────────────────────┴──► przewód powrotny ──► masa ECU (pin złącza)
```

**Bez rezystora szeregowego ze stykiem** — jego przerwa sprawiłaby, że naciśnięcie niczego nie zmienia, a tego nie da się wykryć. **Obwód dwuprzewodowy z masą z ECU** (decyzja 1.11.2026) bez zmian.

| Stan | Droga do masy | Napięcie na wejściu | Bramkowanie |
|---|---|---|---|
| **RUN** — styk rozwarty | R_par | **środkowe** | przepuszcza |
| **STOP** — styk zwarty | styk | **~0 V** | odcina (dolny próg) |
| **Przerwa lub rozłączona wtyczka** | brak | **górne (pełne podciągnięcie)** | odcina (górny próg) |
| **Zwarcie przewodu sygnałowego do masy** | zwarcie | **0 V** | **odcina — nieodróżnialne od STOP** |

**Bramkowanie sprzętowe: okno w każdej ścieżce.** Odcięcie poniżej dolnego progu (między 0 V a poziomem RUN) **albo** powyżej górnego (między RUN a pełnym podciągnięciem). Obie niezależne ścieżki z B.1.3 (komparator ścieżki 1 TLV1822-Q1 i komparator ścieżki 2 LM2903B-Q1) realizują okno — dwa progi na ścieżkę. Mikrokontroler czyta ten sam punkt przetwornikiem wyłącznie na potrzeby logu i komunikatu. **Funkcja bezpieczeństwa nie zależy od tego odczytu.**

**Unieruchomienie przy przetarciu przewodu — decyzja Pawła 2.12.2026.** Przy styku zwiernym zwarcie przewodu sygnałowego do masy daje to samo 0 V co wciśnięty kill, więc musi odciąć. Przetarty przewód dotykający ramy gasi silnik i nie pozwala go uruchomić do naprawy. **Zastępuje decyzję z 1.11.2026** (ostrzeżenie bez odcięcia). Naprawa w terenie: izolacja przewodu albo wtyczka zastępcza z samym R_par — silnik pracuje bez kill switcha, świadomie. Komunikat przy próbie rozruchu pozwala odróżnić zwarcie od trzymanego przycisku (DTC-SAF-07, ECU-SAF-025).

**Bilans pinów bez zmian.** Wejście kill switcha wymaga pinu z dostępem do przetwornika ADC. Wyjścia progów prowadzą do wejść EN driverów po stronie płytki i nie zajmują pinów złącza.

**Zachowanie przy fabrycznym przycisku bez R_par** (ktoś pominie rezystor): styk rozwarty daje pełne podciągnięcie, czyli jak przerwa — **odcięcie, silnik nie pracuje**, DTC-SAF-01. Degradacja bezpieczna; R_par przy przycisku jest wymogiem instalacyjnym (`produkt.md` rozdz. 11).

**Analiza pojedynczych uszkodzeń (wariant NO, 2.12.2026):**

| Element | Uszkodzenie | Skutek dla odcięcia | Wykrycie | Ocena |
|---|---|---|---|---|
| Przewód / wtyczka | przerwa | odcięcie (górny próg) | DTC-SAF-01 | bezpieczne |
| Przewód | zwarcie do +12 V | odcięcie (górny próg) | ADC poza zakresem | bezpieczne; wejście z rezystorem szeregowym i ograniczeniem napięcia |
| **Przewód sygnałowy** | **zwarcie do masy** | **odcięcie (dolny próg), jak STOP** | DTC-SAF-07 przy próbie rozruchu | **bezpieczne; dostępność — unieruchomienie do naprawy (decyzja Pawła 2.12.2026)** |
| **R_pull (w ECU)** | **przerwa** | 0 V przez R_par — **odcięcie** | DTC-SAF-07 | bezpieczne; dostępność |
| R_pull | zwarcie | odcięcie (górny próg) | ADC | bezpieczne |
| R_par | przerwa | RUN czytany jak przerwa — odcięcie | DTC-SAF-01 | bezpieczne; dostępność; zalany rezystor |
| R_par | zwarcie | RUN = 0 V — odcięcie | DTC-SAF-07 | bezpieczne; dostępność; zalany rezystor |
| **Styk / przewody przy przycisku** | **mostek z wody lub błota** | przesunięcie **w stronę STOP** — najwyżej fałszywe odcięcie | — | **reguła projektowa:** R_par niskoomowy (setki Ω), dolny próg nisko względem RUN — mostek wodny (kΩ) równolegle do R_par go nie przekracza |
| **Styk** | **zablokowany rozwarty** | **kill nie działa** | elektrycznie niewykrywalne | **ryzyko zaakceptowane** — analogicznie do decyzji 1.11.2026 dla styku zablokowanego w wariancie NC: bez stacyjki kill jest naciskany przy każdym gaszeniu, więc kierowca zauważy przy najbliższym postoju |
| Styk | zablokowany zwarty | silnik nie pracuje | widoczne (DTC-SAF-07 przy rozruchu) | bezpieczne |
| Masa ramy | przesunięcie przy kręceniu rozrusznikiem | — | — | **usunięte obwodem dwuprzewodowym** |
| Próg (komparator albo tranzystorowy, dolny albo górny) | utknięcie w stanie „przepuszcza” | druga ścieżka działa | ECU-SAF-021, ECU-SAF-024 | bezpieczne (B.1.3) |
| Wejście ADC procesora | uszkodzenie | tylko diagnostyka; ścieżki sprzętowe działają | ECU-SAF-024 (niezgodność z wyjściami progów) | bezpieczne |
| Szyna VDD5 | zanik | progi bez zasilania → bramka AND odcina | DTC-PWR-08b | bezpieczne |

**Wspólna przyczyna, która zostaje:** przewód i przycisk z R_par — oba progi obu ścieżek i ADC czytają ten sam punkt.

**Reguły dla schematu (O-015):** filtr RC na wejściu ze stałą czasową ≤ 1 ms (budżet 10 ms z ECU-SAF-001); histereza obu progów; dolny próg nisko względem poziomu RUN, górny między RUN a pełnym podciągnięciem, oba z zapasem na tolerancje; dzielnik do wejścia ADC (5 V → zakres 3,3 V); rezystor szeregowy i ograniczenie napięcia na wejściu na wypadek zwarcia do +12 V; podciągnięcie z VDD5, nigdy z VSOUT1; R_par zalany przy przycisku.

**Wartości zatwierdzone przez Pawła 3.12.2026** (`scripts/kill_okno.py`, arkusz 4.3): R_pull 470 Ω z VDD5 przez diodę blokującą BAS16-Q (przetarcie do akumulatora nie zasila wstecznie VDD5), R_par 470 Ω 1 %; filtr 1 kΩ / 100 nF (0,1 ms); dzielnik ADC 0,175 (sam ogranicza, O-073); okno: **dolny próg 15 % VDD5, górny 62 % VDD5**. Poziomy w najgorszym przypadku (VDD5 4,75–5,20 V, −40…+125 °C, tolerancje, styk ≤ 1 Ω, wiązka ≤ 0,5 Ω; **przeliczone 3.12.2026 z rzeczywistym obciążeniem KILL_IN z arkusza 3.2** — dzielniki ścieżek 200 kΩ zamiast założonych 100 kΩ, progi bez zmian): STOP ≤ 0,01 V, RUN 1,83–2,34 V, RUN z mostkiem 1 kΩ ≥ 1,48 V, przerwa ≥ 3,88 V; zapasy ≥ 0,55 V; fałszywe odcięcie dopiero przy mostku < 189 Ω. **Realizacja na arkuszu 3.2 (3.12.2026, `scripts/kill_progi.py`):** obie ścieżki — dzielnik wejściowy ×0,5 i osobne dzielniki progów z VDD5 (0,1 %), histereza ok. 46/48 mV; progi z histerezą, tolerancjami i VOS: dolny 0,70–0,83 V, górny 2,90–3,26 V na KILL_IN — w wymaganych przedziałach 0,21–1,28 V i 2,54–3,68 V. Ścieżka 1 — **TLV1822-Q1** (decyzja Pawła 3.12.2026; próg tranzystorowy nie mieścił górnego progu), ścieżka 2 — **LM2903B-Q1** (wejścia do 36 V niezależnie od zasilania).

**Pierwotnie do domknięcia w Fazie 4:** wartości R_pull i R_par oraz obu progów wraz z analizą najgorszego przypadku (tolerancje rezystorów, rezystancja przejścia styku, mostek wodny, spadki na złączach i wiązce) oraz dobór komparatorów okna obu ścieżek (**wykonane 3.12.2026 — arkusz 3.2**). **Progi odcięcia są propozycją do zatwierdzenia przez Pawła** razem z testami negatywnymi (woda na styku, przesunięcie mas przy rozruchu — brak odcięcia przy RUN). **Komparatorów świadomie nie wskazuję teraz** — zgodnie z zasadą przyjętą 20.09.2026 propozycja komponentu powstaje dopiero po sprawdzeniu karty katalogowej i dostępności.

**Rozważone i odrzucone: wykorzystanie komparatora wbudowanego w STM32G474.** Układ ma sprzętowe komparatory z bezpośrednim połączeniem do HRTIM, więc kusi, żeby nie dokładać elementu. Odrzucone, bo komparator wewnętrzny jest konfigurowany przez firmware, a błąd firmware może go przekonfigurować lub wyłączyć — to dokładnie ta zależność, którą audyt zakwestionował w pozycji F-004. Zewnętrzny komparator działa od chwili podania zasilania i firmware nie ma do niego dostępu.

---

##### B.2.5.2 Uszkodzone mapy — blokada startu, z rozdzieleniem na dwa zakresy (decyzja 2026-09-22)

**Przyjęte: uszkodzenie map sterowania blokuje start silnika.** Odrzucone warianty: start na mapach awaryjnych zaszytych w firmware oraz start na drugiej kopii map. Uzasadnienie wyboru: praca silnika na czymkolwiek niezweryfikowanym to ryzyko po stronie silnika, a nie po stronie wygody.

**Doprecyzowanie wprowadzone przy zapisie decyzji — rozdzielenie DTC-SYS-03 na dwie pozycje.** Pierwotny zapis obejmował jedną sumą kontrolną „mapy lub konfigurację", co oznaczałoby, że uszkodzony bajt w ustawieniu jednostek prędkości albo w wyglądzie ekranu HMI unieruchamia motocykl. To nie jest to, co decyzja miała osiągnąć.

| Zakres | Zawartość | Reakcja na uszkodzenie |
|---|---|---|
| **Mapy sterowania** (DTC-SYS-03a) | **3 profile** mapy zapłonu (ECU-IGN-039), mapa wtrysku, korekty (temperatura, ciśnienie, napięcie), progi wentylatora, próg ogranicznika obrotów i odstęp trzymania | **Blokada startu** |
| **Konfiguracja użytkownika** (DTC-SYS-03b) | Obwód koła (domyślnie 2180 mm — 90/90-21), jednostki, **typ i pojemność akumulatora, wybrany profil map** (od 16.11.2026), **czujnik biegu — domyślnie wyłączony** (ECU-SEN-019), (wygląd ekranów i krzywa jasności — od 25.11.2026 w pamięci HMI, HMI-UI-013) | **Wartości domyślne + ostrzeżenie, silnik pracuje** |

Kryterium podziału: **czy wartość wpływa na to, co ECU robi z silnikiem.** Progi wentylatora i ogranicznika są po stronie map mimo że wyglądają na ustawienia użytkownika, bo ich uszkodzenie może doprowadzić do przegrzania lub przekroczenia obrotów.

**Ryzyko przyjęte świadomie:** uszkodzenie map unieruchamia motocykl tam, gdzie nie ma laptopa. Ograniczają je dwie rzeczy już obecne w projekcie — zapis transakcyjny map (APP-COM-006), który eliminuje przerwaną aktualizację jako przyczynę, oraz weryfikacja odczytem po zapisie (DTC-SYS-06). Pozostaje awaria samej pamięci, a przy uszkodzonej pamięci jazda na zawartości tej pamięci nie jest bezpieczniejsza od postoju.

---

##### B.2.5.3 Migawka stanu przy resecie watchdoga (decyzja 2026-09-22)

**Przyjęte: licznik resetów w pamięci nieulotnej, a wraz z nim zapis kontekstu — co się działo w chwili, gdy watchdog musiał zadziałać.** Sam licznik mówi, że coś zawiodło; nie mówi co, a to jest informacja o największej wartości diagnostycznej w całym systemie.

**Mechanizm dwustopniowy — rozwiązuje problem zużycia pamięci Flash:**

| Etap | Gdzie | Kiedy zapis |
|---|---|---|
| **Ślad bieżący** | rejestry domeny podtrzymywanej w STM32 (ogniwo CR2032 — od 29.11.2026) | **w trakcie pracy**, przy każdym punkcie kontrolnym — zero zapisów do Flash |
| **Migawka** | S25FL128L | **raz, po resecie**, w trakcie startu — ślad bieżący przepisywany do pamięci trwałej razem z licznikiem |

Zużycie Flash jest z definicji ograniczone: zapis następuje wyłącznie po resecie watchdoga, a trzeci reset przenosi ECU w trwały stan awarii i kończy dalsze próby. **Scenariusz pętli resetów, który licznik ma wykrywać, daje najwyżej trzy zapisy.**

**Zawartość migawki:**

| Pole | Po co |
|---|---|
| Przyczyna resetu z rejestru MCU | Rozróżnienie: watchdog niezależny, watchdog okienkowy, brown-out, reset programowy, reset pinem |
| **Ostatni osiągnięty punkt kontrolny** | Wskazuje miejsce w przebiegu programu, w którym wykonanie się zatrzymało — bez tego licznik jest bezużyteczny diagnostycznie |
| Stan maszyny stanów | GOTOWOŚĆ, ROZRUCH, PRACA, ZATRZYMYWANIE |
| Obroty silnika | Czy awaria wiąże się z zakresem obrotów |
| Napięcie akumulatora i obu szyn | Odróżnienie awarii firmware od zapadu zasilania |
| Temperatura mikrokontrolera | Odróżnienie awarii od przegrzania |
| Czas od startu i licznik motogodzin | Czy awaria występuje cyklicznie |
| Wersja firmware i suma kontrolna map | Powiązanie awarii z konkretną wersją |
| Aktywne kody usterek | Kontekst — co było już zgłoszone przed resetem |

**Punkt kontrolny jest kluczem.** Żeby po resecie wiedzieć, gdzie wykonanie utknęło, firmware musi zostawić ślad **zanim** się zawiesi. Realizacja: każde zadanie czasu rzeczywistego przy wejściu zapisuje swój identyfikator do rejestru podtrzymywanego. Zapis to jedna instrukcja, więc narzut jest pomijalny, a po resecie rejestr trzyma identyfikator zadania, które nie zdążyło się zakończyć. **Lista identyfikatorów powstaje w punkcie I (architektura zadań czasu rzeczywistego)** i musi pokrywać wszystkie zadania — zadanie bez identyfikatora jest luką w diagnostyce.

**Odczyt migawek:** aplikacja desktop, zakładka diagnostyki. Przechowywane są **trzy ostatnie migawki**, nie tylko najnowsza — przy usterce występującej cyklicznie porównanie kolejnych wystąpień jest tym, co pokazuje wzorzec.

---

##### B.2.5.4 Wywrotka — próg i czas potwierdzenia (decyzja 2026-09-22)

**Przyjęte: kąt przechyłu powyżej 65° utrzymany nieprzerwanie przez 3 s.** Jeden warunek, jeden próg, bez sprzężenia z innymi czujnikami.

Odrzucono wariant z dodatkowym warunkiem prędkości koła poniżej 5 km/h. Powód jest konkretny: po wywrotce koło często kręci się dalej napędzane silnikiem, więc warunek prędkości potrafi **zablokować** wykrycie dokładnie w sytuacji, do której został pomyślany. Odrzucono też próg 80° przy 1 s — wywrotka zatrzymana na drzewie, skale lub w koleinie zatrzymuje się pod mniejszym kątem, a to w terenie przypadek częsty.

**Wartości są wstępne.** Do skorygowania pomiarem w Fazie 8: rejestracja kąta przechyłu podczas normalnej jazdy w terenie i sprawdzenie, jak blisko 65° dochodzi jazda, która wywrotką nie jest. Kryterium korekty: **zero fałszywych zadziałań podczas sesji testowej**, przy zachowaniu wykrycia rzeczywistego przewrócenia.

**Od czego liczony jest przechył:** od zapisanego położenia „motocykl prosto”, po odjęciu błędu czujnika — G.3 (ECU-SAF-036, decyzja Pawła 2.01.2027). Bez tego zapisu wykrywanie jest nieczynne, a ekran o tym mówi.

**Warunek uzupełniający:** wykrywanie działa wyłącznie w stanie PRACA. W stanie GOTOWOŚĆ motocykl stojący na podpórce bocznej ma przechył rzędu 25–30° i nie ma czego odcinać.

---

### B.3 Tryb pracy zastępczej (limp-home)

*Opracowany 2026-09-22. Domyka lukę L4 i ryzyko związane z pracą przy niepełnych danych.*

**Tryb zastępczy nie jest osobnym stanem maszyny stanów.** Stan AWARIA obsługuje klasę K4. Klasa K3 pozostaje w stanie PRACA z nałożonymi ograniczeniami — bo silnik ma dalej jechać.

#### B.3.1 Podział deratingu według tego, czego ECU nie wie (decyzja 2026-09-22)

Kryterium ograniczenia nie jest „jak poważna wydaje się usterka", tylko **jakiej informacji ECU zostało pozbawione i czy da się ją czymś zastąpić**.

| Grupa | Czego ECU nie wie | Reakcja | Usterki |
|---|---|---|---|
| **G1 — wartość zastępcza wystarcza** | Temperatura powietrza, ciśnienie atmosferyczne. Wpływ na dawkę rzędu kilku procent | **Bez ograniczeń, pełny zakres obrotów.** Wartość zastępcza + ostrzeżenie | DTC-SEN-03, DTC-SEN-08 (klasa K2) |
| **G2 — ochrona termiczna lub elektryczna** | Nic — dane są poprawne, problem jest po stronie sprzętu | **Limit obrotów 5000 obr/min, mapy bez zmian.** Cel: zdjęcie obciążenia z przegrzanego lub uszkodzonego elementu | DTC-INJ-03, DTC-OUT-01, DTC-INJ-04 (DTC-OUT-02 od 16.11.2026 tylko ostrzeżenie — ECU-DIA-005). *(DTC-SYS-01 — przegrzanie ECU — wycofany 25.10.2026, zastąpiony przez DTC-SYS-13…15, ECU-SAF-020)* |
| **G3 — utrata sygnału obciążenia** | Położenie przepustnicy albo zasilanie czujników VSOUT1 — **tylko warianty B/C**. **W MVP-A od 1.11.2026 G3 nie występuje:** VSOUT1 poza zakresem obsługują wartości zastępcze czujników (ECU-PWR-008a) | **Osobna strategia (B.3.2)** — mapa awaryjna + limit 3500 obr/min | DTC-SEN-04, DTC-PWR-08a (B/C) |
| **G4 — iskra nie w zadanym kącie** (27.12.2026) | Czy kąt z mapy zostanie wykonany | **Iskra na końcu wypustu (GMP) + limit 5000 obr/min** (E.2.3) | DTC-IGN-06, DTC-IGN-07 |

Grupa G1 nie ogranicza niczego celowo. Podstawienie 20 °C za temperaturę powietrza albo 1013 hPa za ciśnienie zmienia dawkę o kilka procent — to mniej niż różnica między porankiem a popołudniem tego samego dnia. Ograniczanie obrotów z tego powodu byłoby karą bez przyczyny.

**Łączenie wielu jednoczesnych usterek: nie sumują się.** Obowiązuje najniższy limit obrotów i największe cofnięcie zapłonu spośród aktywnych. Sumowanie dałoby przy dwóch drobnych usterkach ograniczenie ostrzejsze niż przy jednej poważnej.

**Wyjście z trybu:** gdy wszystkie usterki ustąpią (E.2.2: 5 s bez usterki, DTC-IGN-06 po zatrzymaniu wału), limit wraca narastająco — tym samym mechanizmem co zjazd (B.3.3), w drugą stronę.

#### B.3.2 Utrata sygnału przepustnicy — mapa awaryjna liczona na pełne obciążenie (decyzja 2026-09-22)

**Problem postawiony przez Pawła:** bez sygnału przepustnicy ECU nie wie, ile paliwa podać. Jeżeli utrzyma dawkę z biegu jałowego, to po otwarciu przepustnicy mieszanka stanie się skrajnie uboga.

**Doprecyzowanie skutku:** silnik wtedy nie zgaśnie, tylko **się zatrze**. Zgaśnięcie z ubogiej mieszanki to wariant szczęśliwy. W dwusuwie uboga mieszanka pod obciążeniem oznacza przegrzany tłok, a przy dużym otwarciu przepustnicy obciążenie jest realne niezależnie od tego, czy ECU o nim wie.

**Rozwiązanie odwraca intuicję: mapa awaryjna jest liczona na pełne obciążenie, nie na bieg jałowy.** Bogata w całym zakresie obrotów.

| Warunek pracy | Skutek mapy bogatej |
|---|---|
| Bieg jałowy i małe otwarcie | Przelewanie, nierówna praca, możliwe zalanie świecy. Kierowca podtrzymuje gazem |
| Duże otwarcie, realne obciążenie | **Bezpiecznie** — chłodniej, bez detonacji, bez zatarcia |

Kosztem jest kiepska jazda, zyskiem silnik, który dojedzie o własnych siłach. Razem z limitem 3500 obr/min daje to strategię wyjścia z terenu, a nie strategię jazdy.

**Zależność od wariantu — istotna:**

| Wariant | Skutek utraty TPS | Reakcja |
|---|---|---|
| **[A] gaźnik** | **Bez TPS w konfiguracji (np. Beta 300 RR 2015, Z1 obalone 11.10.2026): nie dotyczy** — mapa 2D z definicji. **Z TPS (opcja od 8.12.2026, ECU-IGN-020):** utrata sygnału mapy 3D | Zejście na mapę 2D (kąt z samych obrotów) — dokładnie to, co robiły zapłony CDI. Limit 5000 obr/min, bez mapy bogatej |
| **[B/C] TPI, TBI** | Utrata jedynego sygnału obciążenia | Mapa awaryjna na pełne obciążenie + limit 3500 obr/min |

**Pozycja otwarta dla wariantów B/C — niezależny sygnał obciążenia.** Fabryczny system KTM TPI ma **czujnik ciśnienia w skrzyni korbowej**; w modelach 2018–2019 służył jednocześnie za odniesienie ciśnienia otoczenia, i właśnie dlatego od 2020 dołożono osobny czujnik barometryczny — sygnał ze skrzyni okazał się niewiarygodny jako odniesienie przy pewnych obrotach i obciążeniach. Wniosek pośredni, ale mocny: skoro zmienia się z obciążeniem na tyle, że psuł pomiar ciśnienia otoczenia, to **niesie informację o obciążeniu** i mógłby zastąpić TPS.

Świadomie **nie wprowadzany teraz**: kosztowałby ostatni wolny pin złącza — ten sam, o który rozbiła się decyzja A.4 o czujniku ciśnienia paliwa — i dotyczy wariantów, których jeszcze nie projektujemy. Do rozstrzygnięcia przy wariancie TPI/TBI, razem z ponownym bilansem pinów. Zapisane jako luka **L33**.

*Źródła ustalenia o czujniku KTM: Transmoto, „Explainer: The TPI System's New Ambient Air Pressure Sensor"; katalog Slavens Racing, pozycja Crankcase Pressure Sensor dla modeli TPI/TBI. Sprawdzone 2026-09-22.*

#### B.3.3 Wejście w ograniczenie — zjazd w 3 s (decyzja 2026-09-22)

Limit obrotów schodzi z wartości bieżącej do docelowej **liniowo przez 3 s**, zamiast obowiązywać skokowo.

Powód: nagłe odcięcie z 8000 do 3500 obr/min w trakcie pokonywania przeszkody albo na pochyłym trawersie to szarpnięcie, które samo w sobie może doprowadzić do wywrotki. Trzy sekundy wystarczą, żeby kierowca poczuł spadek mocy i zdążył zareagować — dokończyć manewr, zjechać z linii, wyjść z zakrętu.

Przyjęte ryzyko: przez te 3 s silnik pracuje powyżej limitu mimo potwierdzonej usterki. Przy usterkach grupy G2 (ochrona termiczna) trzy sekundy nie zmieniają niczego — element grzeje się w skali dziesiątek sekund. Przy grupie G3 mieszanka jest już wtedy bogata, czyli w kierunku bezpiecznym.

#### B.3.4 Prezentacja usterek kierowcy (decyzja 2026-09-22)

**Luka wykryta przy opracowywaniu B.3:** macierz definiuje kody usterek (wtedy 40), ale do tej pory żadna reguła nie mówiła, **jak** trafiają one na wyświetlacz. Bez tego mapa awaryjna z B.3.2 jest wręcz niebezpieczna — motocykl jeździ tak źle, że kierowca bez wyjaśnienia uzna silnik za zepsuty i będzie go dalej męczył, zamiast dojechać i wyłączyć.

Cztery poziomy prezentacji, przypisane wprost do klas usterek:

| Poziom | Klasa | Co widzi kierowca | Czy da się schować |
|---|---|---|---|
| **P0 — zapis** | K0 | Nic. Wyłącznie wpis do logu | — |
| **P1 — ostrzeżenie** | K1, K2 | Symbol usterki + krótki komunikat. Uszkodzony odczyt zastąpiony kreskami `---`, **nigdy liczbą** | Komunikat po potwierdzeniu przyciskiem; **symbol zostaje** do ustąpienia usterki; po nim mała ikona wykrzyknika (E.2.5) |
| **P2 — ograniczenie** | K3 | Symbol + **trwały pas z informacją o ograniczeniu mocy i jego przyczyną** | **Nie.** Pas jest widoczny przez cały czas obowiązywania ograniczenia |
| **P3 — awaria** | K4 | Pełnoekranowy komunikat: przyczyna zatrzasku + instrukcja odblokowania | Tylko przez odblokowanie zatrzasku |

**Treść komunikatu poziomu P2 musi zawierać trzy elementy:** co wysiadło, że moc jest ograniczona **celowo**, oraz co robić. Przykład dla DTC-SEN-04 w wariancie z wtryskiem: *czujnik przepustnicy — awaria; moc ograniczona; silnik pracuje na bogato, dojedź do serwisu*. Sam komunikat „awaria czujnika przepustnicy" nie spełnia tego wymagania, bo nie tłumaczy, dlaczego motocykl zachowuje się nienormalnie.

**Pierwszeństwo przy wielu jednoczesnych usterkach:** ekran zajmuje usterka o najwyższej klasie. Pozostałe dostępne z listy pod przyciskiem, z licznikiem aktywnych usterek przy symbolu.

**Zachowanie przy zaniku komunikacji z HMI** (DTC-COM-01): ograniczenia obowiązują dalej — są po stronie ECU. Kierowca traci informację o przyczynie, nie ochronę. Jest to argument za tym, żeby ograniczenie było wyczuwalne także bez wyświetlacza, co limit obrotów z definicji jest.

Realizacja graficzna — punkt J i O-083. Reguły pierwszeństwa i trwałości należą do punktu B, bo wynikają z klasyfikacji usterek, nie z wyglądu ekranu.

---

### B.4 Zatrzask i odblokowanie

**Warunki wejścia w zatrzask:** zdarzenia **2, 3, 4 i 7** z listy B.1.1 — potwierdzona wywrotka, reset watchdoga, zapaść napięcia, wtryskiwacz zablokowany otwarty. Dodatkowo **przerwa w przewodzie kill switcha** (DTC-SAF-01, grupa 4).

Poza zatrzaskiem pozostają: zdarzenie 1 — naciśnięcie kill switcha, bo jest normalnym sposobem gaszenia silnika; zdarzenie 5 — ogranicznik obrotów, który odcina chwilowo. *(Zdarzenie 8 wycofane 2026-09-20 jako niewykrywalne, zdarzenie 6 — utrata sygnału obrotów — 30.12.2026; patrz B.1.1.)*

**Odblokowanie (decyzja 2026-09-20): dwie równoważne drogi.**

| Droga | Warunek | Uwaga |
|---|---|---|
| Kill switch STOP → RUN | Przełączenie w pozycję stop i z powrotem | Pod kciukiem, działa przy uszkodzonym lub odłączonym HMI |
| Potwierdzenie na HMI | Przytrzymanie przycisku potwierdzenia **≥ 1 s**, rozpoczęte po wyświetleniu komunikatu o przyczynie; ramka niesie identyfikator wyświetlonego komunikatu (J, HMI-UI-010, 9.11.2026) | Czytelna informacja o powodzie zatrzasku; przypadkowe naciśnięcie albo potwierdzenie starego ekranu nie odblokowuje |

**Warunek wspólny, wymagany dla obu dróg (ECU-SAF-029, decyzja Pawła 4.11.2026):** wał zatrzymany = **≥ 2 s bez zbocza z czujnika wału**, spełnione w chwili przełączenia STOP→RUN albo potwierdzenia na HMI. Dotyczy A i B/C, niezależnie od typu czujnika (VR albo Hall, ECU-SEN-002). **Bez drugiego, niezależnego kanału** — ryzyko w rozdz. 9 `otwarte.md`.

**Uzbrojenie nie opiera się na domniemanym zerze.** Brak zboczy nie dowodzi, że wał stoi (uszkodzony czujnik; bardzo wolny obrót, przy którym VR nie daje sygnału). Dlatego po odblokowaniu zapłon i wtrysk wracają **dopiero po pełnej, świeżej synchronizacji — jak przy zimnym starcie** (C.1, ECU-IGN-019). Przy martwym czujniku po odblokowaniu iskry po prostu nie ma.

**Odblokowanie nie sprawdza, czy przyczyna ustąpiła.** Jeśli trwa, jej detektor zatrzaśnie K4 ponownie. Inaczej uszkodzony detektor (np. akcelerometr) unieruchomiłby motocykl na stałe. Wyjątki: DTC-SYS-15 — odblokowanie dopiero po ostygnięciu poniżej 95 °C (ECU-SAF-020); DTC-SAF-03 — kasowanie wyłącznie aplikacją desktop (ECU-SAF-006).

**Trwałość zatrzasku (ECU-SAF-028, decyzja Pawła 4.11.2026):**
- Zapis zatrzasku (flaga, przyczyna, suma kontrolna) w **rejestrach domeny podtrzymywanej**, natychmiast przy wejściu w K4 — bez Flash. Zerowany przy odblokowaniu. **Przeżywa każdy reset procesora.**
- **Zapis nieczytelny (zła suma kontrolna) = zatrzask aktywny.**
- Zapisu przed uśpieniem nie trzeba: ECU w AWARII nie usypia (rozdz. 9 `otwarte.md`).
- **Odłączenie akumulatora kończy zatrzask:** flaga Pwon z TJA1043 przy starcie kasuje go celowo, z wpisem do logu. Bez tego ogniwo CR2032 (od 29.11.2026) trzymałoby zatrzask bez końca — odłączenie akumulatora nie kasuje domeny. Przyczyna zostaje w logu usterek (S25FL128L).

**Rozpoznanie resetu przy starcie — poprawka 4.11.2026.** Flaga BOR procesora **ustawia się przy każdym włączeniu zasilania** (STM32G4: zaniku zasilania i zapaści nie da się rozróżnić flagami — potwierdzenie ST). PMIC wyłącza 3,3 V w uśpieniu, więc wykrywanie zapaści samą flagą BOR (dawne DTC-SAF-04) dawałoby K4 po każdym wybudzeniu. Rozróżnienie daje znacznik **„ECU pracuje”** w domenie podtrzymywanej: ustawiany po starcie, kasowany jako ostatnia czynność przed rozkazem uśpienia i przed planowym resetem programowym.

| Warunek przy starcie (w tej kolejności) | Interpretacja | Reakcja |
|---|---|---|
| Pwon z TJA1043, znacznik „ECU pracuje” ustawiony, w śladzie bieżącym stan ROZRUCH lub PRACA | Zasilanie zniknęło całkowicie przy pracującym silniku (wtyczka, bezpiecznik, klema); domenę utrzymało ogniwo | DTC-SAF-04, migawka ze śladu bieżącego, K4 |
| Pwon w pozostałych przypadkach | Akumulator odłączony, także w AWARII | Zatrzask skasowany, start normalny; przy domenie nieważnej DTC-SYS-08 i DTC-SYS-12 (ogniwo) |
| Flaga IWDG lub WWDG | Reset watchdoga procesora | DTC-SAF-02, K4 |
| Reset programowy, w domenie zapisana przyczyna MPU | Naruszenie ochrony pamięci | DTC-SYS-11, K4 |
| Zasilenie lub NRES z PMIC, **znacznik „ECU pracuje” ustawiony** | ECU było obudzone i straciło zasilanie albo PMIC wymusił reset | Ostatni zapisany licznik WD_FAIL_CNT PMIC ≥ 5 → reset watchdoga PMIC (DTC-SAF-02); inaczej zapaść napięcia (DTC-SAF-04). K4 |
| Znacznik skasowany | Wybudzenie z uśpienia albo planowy reset | Start normalny |
| Domena nieważna bez Pwon | Wyczerpane lub wyjęte ogniwo, usterka gniazda lub diody albo uszkodzenie domeny (errata 2.2.5) | Start normalny, DTC-SYS-12, DTC-SYS-08 |

Uszkodzenie domeny po spadku napięcia bez resetu (errata 2.2.5, I.1) wykrywa suma kontrolna; w trakcie pracy zapis nieczytelny oznacza zatrzask aktywny.

**Ogniwo domeny — reguły (od 29.11.2026, ECU-PWR-012):** ładowanie VBAT (PWR_CR4.VBE) **nigdy nie jest włączane** — ogniwo CR2032 jest pierwotne; kontrola rejestru przy starcie i w autotestach. Pomiar VBAT/3 do ostrzeżenia o słabym ogniwie — DTC-SYS-19 (ECU-PWR-014, decyzja Pawła 29.11.2026):
- **Kiedy:** raz na wybudzenie, po ustaleniu VDD i przed rozruchem (nie w trakcie kręcenia rozrusznikiem — spadek VDDA). Mostek VBAT/3 (39 kΩ, ST DS12712 tab. 77) włączany tylko na pomiar, czas próbkowania ≥ 12 µs, mediana 8 próbek, potem mostek wyłączony — inaczej pobiera z ogniwa do 77 µA.
- **Kompensacja temperatury:** odczyt + 2 mV/K × (T_MCU − 25 °C) — spadek na diodzie D1301 rośnie na mrozie; bez kompensacji świeże ogniwo w −40 °C dawałoby iloraz 0,854, tuż nad progiem (`scripts/podtrzymanie.py`).
- **Odniesienie:** pierwszy ważny pomiar po włożeniu ogniwa (domena nieważna przy starcie = nowe ogniwo albo ogniwo wyjęte), zapis w S25FL128L. Iloraz znosi błąd mostka ±10 %.
- **Zadziałanie:** iloraz < 0,85 albo odczyt < 1,9 V na 3 kolejnych wybudzeniach; **ustąpienie:** iloraz ≥ 0,90 na 3 kolejnych wybudzeniach.
- **Zadziałanie bez usterki:** mróz (spadek na diodzie, niższe napięcie ogniwa), odniesienie wzięte przy wysokim napięciu świeżego ogniwa, pomiar w trakcie rozruchu, wstrzykiwanie z VDD tuż po starcie (podnosi odczyt — maskuje, nie fałszuje). Przeciwdziałają: kompensacja temperatury, pomiar przed rozruchem i po ustaleniu VDD, potwierdzenie na 3 wybudzeniach. Najgorszy iloraz świeżego ogniwa: 0,887. **Test negatywny:** T-PWR-014.
- Ostrzeżenie zapala się przy ogniwie ok. 2,56–2,81 V; domena ginie przy ok. 1,9–2,15 V (Z36).

**Konsekwencja testowa:** wymaganie ECU-SAF-003 weryfikuje się **dwoma wariantami testu** — T-SAF-003a (odblokowanie kill switchem) i T-SAF-003b (odblokowanie z HMI). To dwie różne ścieżki w kodzie i obie muszą przechodzić przez ten sam warunek zatrzymania wału.

**Zachowanie licznika resetów — doprecyzowane 2026-09-22:** licznik i migawka stanu w pamięci nieulotnej S25FL128L, mechanizm dwustopniowy opisany w B.2.5.3. Licznik zerowany po 60 s bezawaryjnej pracy silnika (ECU-SAF-006); po trzecim resecie stan AWARIA trwały, kasowany wyłącznie aplikacją desktop.

*Do doprecyzowania: treść komunikatów (O-083).*

---

### B.5 Interlocki live tuningu

*Opracowane 2026-09-22. Domyka ECU-SAF-011 i ryzyko R1.*

**Zasada nadrzędna: ECU weryfikuje każdą zmianę ponownie po odebraniu.** Aplikacja desktop odrzuca wartości niedozwolone przed wysłaniem, ale aplikacja może mieć błąd, a protokół jest otwarty na tyle, że ktoś napisze własne narzędzie. Ta sama zasada obowiązuje już przy nastawie ogranicznika (ECU-IGN-006a).

#### B.5.1 Zakres dozwolonych zmian przy pracującym silniku

| Dozwolone | Zabronione zawsze przy pracującym silniku |
|---|---|
| Komórki mapy zapłonu | Konfiguracja sprzętowa: typ czujnika obrotów, liczba cylindrów, wariant silnika, obwód koła |
| Komórki mapy wtrysku | Progi bezpieczeństwa: blokada i wyłączenie rozrusznika (stałe w firmware — ECU-SAF-008, ECU-SAF-010) |
| Globalne przesunięcie paliwa | Parametry rozruchu i mapa rozruchowa |
| Globalne przesunięcie zapłonu | Próg ogranicznika obrotów i odstęp trzymania (ECU-IGN-006a) |
| Progi wentylatora | — |

Kryterium podziału: **czy błędna wartość ujawni się natychmiast, czy dopiero przy następnym zdarzeniu.** Zmiana komórki mapy zapłonu daje skutek od razu i kierowca go usłyszy. Zmiana progu blokady rozrusznika nie zrobi nic, dopóki ktoś nie użyje rozrusznika przy pracującym silniku — i dopiero wtedy urwie bendiks. Parametry drugiego rodzaju zmienia się przy zgaszonym silniku, świadomie.

#### B.5.2 Blokada w obszarze wysokiego obciążenia (decyzja 2026-09-22)

**Zmiany map zablokowane, gdy jednocześnie: obroty > 5000 obr/min oraz otwarcie przepustnicy > 60%** — w wariantach wyposażonych w TPS.

> **Rozstrzygnięte 12.10.2026 (O-020, ECU-SAF-011):** w MVP-A bez czujnika przepustnicy zmiany przy pracującym silniku trafiają tylko do bufora; aktywacja przy rozbrojonym silniku albo w trybie stanowiskowym. Fizyczne zezwolenie trybu stanowiskowego — D.2 (25.11.2026). Blokada 5000 obr/min + 60 % dotyczy wariantów z TPS.

To obszar najwyższego obciążenia cieplnego, w którym zubożenie mieszanki albo przestawienie zapłonu grozi detonacją. Poza nim strojenie pozostaje możliwe — w tym na niskich obrotach i przy częściowym otwarciu, czyli tam, gdzie stroi się najczęściej.

**Warunek jest koniunkcją, nie alternatywą.** Sam próg obrotów blokowałby strojenie na wysokich obrotach przy zamkniętej przepustnicy, gdzie nic nie grozi, a jednocześnie przepuszczał zmiany przy pełnym otwarciu na 4500 obr/min — czyli w warunkach realnie groźnych dla dwusuwu.

Próba zapisu w obszarze zablokowanym: **zmiana odrzucona**, aplikacja dostaje odpowiedź z przyczyną odmowy, zdarzenie zapisane do logu. Bez kolejkowania — zapis odłożony w czasie wykonałby się w momencie, którego strojący już nie kontroluje.

#### B.5.3 Limity szybkości zmiany

| Parametr | Limit pojedynczego zapisu | Odstęp między zapisami tej samej komórki |
|---|---|---|
| Kąt wyprzedzenia zapłonu | **2°** | **500 ms** |
| Dawka paliwa | **5%** | **500 ms** |
| Przesunięcie globalne zapłonu | 2° | 500 ms |
| Przesunięcie globalne paliwa | 5% | 500 ms |

Limity dotyczą **skoku wartości**, nie wartości bezwzględnej. Przestawienie komórki o 10° jest możliwe — pięcioma zapisami w ciągu 2,5 s, z których każdy kierowca lub strojący usłyszy. Chodzi o to, żeby nie dało się przestawić mapy jedną pomyłką w oknie aplikacji.

#### B.5.4 Automatyczne przerwanie sesji strojenia

Sesja live tuningu kończy się natychmiast, a mapy wracają do wartości zapisanych trwale, gdy wystąpi którekolwiek z:

| Zdarzenie | Powód |
|---|---|
| Usterka klasy K3 lub K4 | Silnik przestał pracować w warunkach, w których strojenie ma sens |
| Zanik komunikacji USB | Nie wiadomo, czy strojący widzi, co się dzieje |
| Przekroczenie progu temperatury cieczy | Strojenie na przegrzewającym się silniku to strojenie do stanu przejściowego |
| Przejście w stan inny niż PRACA | Zatrzymanie, rozruch i awaria mają własne strategie |

**Zmiany niezatwierdzone przepadają.** Zapis trwały wymaga osobnego, świadomego polecenia i odbywa się transakcyjnie (APP-COM-006). Sesja strojenia operuje na kopii roboczej w pamięci RAM — przerwanie sesji nie może zostawić w pamięci nieulotnej mapy w stanie pośrednim.

---

### B.6 Quickshifter — USUNIĘTY Z ZAKRESU (29.09.2026)

**Funkcja usunięta z produktu decyzją Pawła 29.09.2026.** Specyfikacja była opracowana w całości (podpunkty B.6.1–B.6.8) i została usunięta wraz z wymaganiami ECU-SEN-012/013/014/015, ECU-IGN-009/010/011, ECU-SAF-015 i HMI-UI-009 oraz kodami DTC-SEN-11/12/13.

**Powody decyzji:**

| Powód | Szczegół |
|---|---|
| Najgorszy stosunek złożoności do wartości | 9 wymagań, 3 kody usterek, 2 komponenty do doboru, 2 piny złącza, sprzężenia z TPS, czujnikiem bębna, przepustnicą i trybem zastępczym |
| Jedyna funkcja wnioskująca o **intencji kierowcy** | Wszystkie pozostałe funkcje ECU reagują na mierzalny stan fizyczny. Stąd trzy kolejne błędy specyfikacji, każdy przechodzący testy pozytywne i zawodzący w normalnej jazdzie: cięcie przy użyciu sprzęgła, wskazanie biegu bez warunku sprzęgła, dwa błędne kryteria wykrycia zwartego czujnika |
| Niska wartość w zastosowaniu docelowym | W technicznym terenie kierowca używa sprzęgła nieustannie — do kontroli trakcji, dozowania mocy, pokonywania przeszkód. Warunek „gaz powyżej 20% i obroty powyżej 3000" spełniałby się rzadziej, niż wyglądało na papierze |
| Najgroźniejszy tryb awarii w ECU | Odcięcie zapłonu w niewłaściwym momencie |

**Konsekwencje:** zwolnione **dwa piny złącza** — luka L33 (niezależny sygnał obciążenia dla wariantów TPI/TBI) dostaje miejsce, jeden pin zostaje w zapasie. Luka L3 (czujnik sprzęgła) wraca do stanu zamkniętego jako niepotrzebna. Wbudowany wzmacniacz operacyjny STM32G474 pozostaje wolny. Decyzja 2.6 z Fazy 2-ECU przestaje obowiązywać.

**Zapis pozostaje w dokumencie zgodnie z zasadą procesu #4** (zmiana zakresu jest świadomą decyzją w rejestrze, nie cichym usunięciem) — tak samo jak przy zawężeniu zakresu logowania (F-027). Pełna treść usuniętej specyfikacji jest dostępna w historii wersji dokumentu (wersje 0.9–1.3).

---

### B.7 Pozostały zakres punktu B

**Zamknięte 2026-09-22:** tryb pracy zastępczej (B.3, luka L4), interlocki live tuningu (B.5, ECU-SAF-011 i ryzyko R1), reakcja na niskie napięcie (DTC-PWR-05 i 06, decyzja L12), zakres skróconego autotestu (ECU-PWR-003a), progi i czas potwierdzenia wywrotki (ECU-SAF-005), prezentacja usterek kierowcy (B.3.4).

**Zmiana zakresu 2026-09-29:** quickshifter i czujnik sprzęgła **usunięte z produktu** (B.6). Pozycja P0 quickshiftera z rozdz. 14.11 przestała istnieć wraz z funkcją — nie wymaga już wymagań.

**Zamknięte 2026-09-29:** **diagram bezpieczeństwa** — dwa arkusze: `diagram-bezpieczenstwa.mermaid` (DOC-008, łańcuch odcięcia z podziałem na ścieżki sprzętowe i programowe) oraz `diagram-zatrzask.mermaid` (DOC-009, cykl zatrzasku, odblokowania i licznika resetów). Jeden arkusz byłby nieczytelny — pierwszy odpowiada na pytanie *co odcina i czy działa bez firmware*, drugi na *jak się z tego wychodzi*.

> ## PUNKT B ZAMKNIĘTY (2026-09-29)
>
> Wszystkie pozycje punktu B są domknięte. Pozycja audytu **F-023 zamknięta** (macierz usterek), pozycja **F-031 częściowo** — diagram bezpieczeństwa gotowy, pozostają funkcjonalny i elektryczny.

**Wartości do wystrojenia w Fazie 8, nieblokujące bramki G0** (mają zapisaną wartość wstępną, metodę i kryterium): próg i czas potwierdzenia wywrotki, próg ROZRUCH → PRACA.

**Decyzje podtrzymane:** brak blokady rozrusznika na biegu (L2) — ostrzeżenie w instrukcji użytkownika zamiast blokady (instrukcja — Faza 11, `proces.md`).

---

## C. Strategie sterowania silnikiem

### C.1 Trigger i synchronizacja

*Opracowany 2026-10-11 na podstawie pomiarów wykonanych przez Pawła na Becie 300 RR 2015. Domyka pozycję audytu **F-013**.*

#### C.1.1 Zmierzona geometria koła impulsowego

| Parametr | Wartość | Źródło |
|---|---|---|
| Liczba wypustów na kole magnesowym | **1** | pomiar, potwierdzony pełnym obrotem wału |
| Długość kątowa wypustu | **30° wału** | pomiar tarczą kątową |
| Krawędź natarcia / spływu | **30° przed GMP / dokładnie w GMP** | pomiar |
| **Początek wypustu, jaki widzi ECU** | **32,3° przed GMP** | sygnał z 30.12.2026 przeliczony na MAX9926 z R4109 1 kΩ (arkusz 4.1); **do potwierdzenia tarczą — krok 7** |
| **Koniec wypustu, jaki widzi ECU** | **0–1,6° przed GMP**, zależnie od obrotów (C.1.4) | sygnał z 30.12.2026 i stały próg 4 V (arkusz 4.1 rew. F); krok 7 |
| Rezystancja pick-upu | **95,7 Ω** | pomiar; mieści się w fabrycznej specyfikacji 100 Ω ±20% |
| Szczelina czujnik–wypust | **0,18 mm** | pomiar |

**Początek wypustu** to zadziałanie kanału 1 MAX9926 na impulsie ujemnym czujnika, **koniec wypustu** — kanału 2 na impulsie dodatnim (C.1.12). To przekroczenia progu, a nie przejścia przez zero. Próg początku rośnie razem z sygnałem, więc jego kąt prawie nie zależy od obrotów. Próg końca jest stały (ok. 4 V, decyzja Pawła 31.12.2026), więc im szybciej, tym wcześniej na zboczu wypada — ECU zna tę zależność.

**Konsekwencja nadrzędna: punkt zapłonu leży wewnątrz wypustu.** Dwusuw tej klasy pali w zakresie od okolic GMP przy rozruchu do ok. 25° przed GMP w pracy, a cały ten zakres mieści się między krawędziami. Początek wypustu jest punktem odniesienia **tuż przed** iskrą, a nie na przeciwnym końcu obrotu.

**Dwusuw nie wymaga rozpoznania fazy.** Silnik pali co obrót, więc jeden wypust na obrót to jedna iskra na obrót. Nie ma dwuznaczności suwu, nie ma czujnika wałka rozrządu i **nie istnieje pojęcie utraty synchronizacji** w sensie, w jakim występuje w silnikach czterosuwowych.

#### C.1.2 Dwa źródła na jednym wale: czujnik i uzwojenie wzbudzające (przebudowa 30.12.2026)

| Źródło | Co daje | Do czego służy |
|---|---|---|
| **Czujnik wału** | początek i koniec wypustu | kąt iskry |
| **Uzwojenie wzbudzające** | **4 okresy na obrót, co 90°**; początek ostatniego impulsu ok. 76° przed GMP, czyli 44° przed wypustem | synchronizacja, prędkość tuż przed iskrą, kierunek obrotu, ładowanie kondensatora |

**Pomiar uzwojenia bez fabrycznego CDI (Paweł, 30.12.2026):** kopnięcia, słabe kopnięcia, rozrusznik, koło ręką w przód i w tył (`measurements/wynik-pomiaru-wzbudzajacego.md`).
- Uzwojenie daje tylko **ok. 0,046 V na obr/min**: 19–51 V przy kopnięciu, ok. 440 V przy 9500 obr/min. Fabryczne 100–250 V bierze się ze zwierania i puszczania uzwojenia, nie z samego obrotu — dawne Z37 (kilka kV) było błędne.
- **W przód napięcie na końcu wypustu jest ujemne, przy cofaniu nie** — to rozróżnia kierunek (uwaga Pawła 30.12.2026).

**Prędkość — dwa pomiary z tego samego obrotu:**
- **X** = czas między początkami dwóch ostatnich impulsów = 90° wału; do czasów ładowania i wyboru kąta z mapy. Obroty = 15 / X (X w sekundach).
- **Y** = czas od początku ostatniego impulsu do początku wypustu (44° wału), przeliczony na 90°. To prędkość **tuż przed wypustem**: z niej ECU odlicza iskrę i sprawdza próg 1200 obr/min oraz hamowanie (zmiana 31.12.2026, przyjęta przez Pawła 31.12.2026; odliczanie z X dawało przy zablokowanym kole do +4,8° za wcześnie, z Y +1,5°).

*Wycofane 30.12.2026 dla wariantu A:* prognoza z czasu poprzedniego obrotu i jej model błędu (O-008, `scripts/model_kata.py`), „późniejsze z dwóch obliczeń”, współczynniki a i C oraz granica 4000 obr/min. Model zostaje jako materiał dla B/C (koło wielozębne).

#### C.1.3 Zasada zapłonu krok po kroku (decyzje Pawła 30.12.2026) — wzorzec: `scripts/zaplon.py`

**Klasa `Zaplon` w skrypcie jest wzorcem dla firmware** — ta sama kolejność i te same progi. Ma być przepisana do C bez zmian zasady, a obie wersje porównane na tych samych zapisach (T-IGN-014).

| # | Zasada |
|---|---|
| 1 | **Impuls uzwojenia** zaczyna się, gdy napięcie wraca z ujemnego (**< −8 V**) powyżej **−4 V**. Przez **60 ms** bez impulsu — wał stał: wszystko od nowa |
| 2 | **Synchronizacja:** początek wypustu jest przyjęty tylko po **co najmniej 2 impulsach** od poprzedniego wypustu i nie później niż **jedno X** od ostatniego impulsu |
| 3 | **Iskra z mapy**, gdy od poprzedniego wypustu były **dokładnie 4 impulsy**, Y ≤ **12,5 ms** (≥ 1200 obr/min), Y najwyżej **15 %** dłuższe niż w poprzednim obrocie i poprzedni wypust był dobry, z obrotem w przód. Chwila iskry odliczona od początku wypustu (C.1.4) |
| 4 | **W każdym innym przypadku iskra na końcu wypustu**, gdy uzwojenie ma tam napięcie ujemne, czyli wał kręci się w przód (C.1.12). Bez tego — bez iskry |
| 5 | **Koniec wypustu** jest uznany, gdy sygnał trwa **0,9° wału**. Prawdziwy trwa co najmniej 4° |
| 6 | **Po puszczeniu START** pierwszy wypust poniżej 1200 obr/min zawsze bez iskry — wał może się wtedy cofnąć |
| 7 | **Wypust bez końca** (zaczął się następny impuls uzwojenia): bez iskry, liczenie impulsów od początku tego wypustu |
| 8 | **100 µs po własnej iskrze** czujnik wału jest pomijany |

Jeden impuls bramki na wypust. Iskry nie ma, dopóki zasada 3 albo 4 jej nie dopuści — każda wątpliwość oznacza brak iskry w tym obrocie, a następny jest oceniany od nowa.

**Drgania od rozrusznika usunięte w sprzęcie (decyzja Pawła 31.12.2026).** Przy rozruszniku koło drga i czujnik daje do 2,2 V, a MAX9926 po 45–140 ms zapomina próg i spada do 0,33–1,24 V, stąd fałszywe końce wypustu. Kanał 2 ma teraz stały próg ok. 4 V (arkusz 4.1), więc drgań nie widzi. Reguły programowe „88 % poprzedniego wypustu” i „0,5 ms” są skasowane.

**Skąd wartości:**

| Wartość | Powód |
|---|---|
| **−8 V / −4 V** | zakłócenia uzwojenia przy pracującym silniku ≤ 5,8 V; z błędem pomiaru −4 V to od −7 do −1 V (`scripts/pomiary_wn.py`), najsłabsze kopnięcie daje ok. 20 V |
| **60 ms** | wolniej niż 250 obr/min — wał praktycznie stoi |
| **1200 obr/min** | w najgorszym przypadku, z napędem hamującym 10 Nm, wał z iskrą 17° przed GMP przechodzi GMP od 1040 obr/min (`scripts/zaplon_wal.py` E) |
| **15 %** | przy zablokowanym kole najgorsza iskra 1,5° za wcześnie zamiast 11,8° (`scripts/zaplon_wal.py` C); decyzja Pawła: jedyna granica procentowa w jeździe |
| **stały próg 4 V** | drgania zmierzone ≤ 2,2 V, próg w skrajnościach 3,4–4,6 V, prawdziwy koniec przy rozruszniku 8–13 V. Zapisy rozrusznika: 124 iskry, żadna za wcześnie, także przy drganiach 1,5 raza większych; przy 2 razy większych 12 ze 116 za wcześnie |
| **0,9° wału** | pojedyncze zakłócenie 100 µs na końcu wypustu nie daje iskry |

**Czego nie zakłada:** kopii fabrycznego CDI ani stałej prędkości wału między obrotami.

**Wykonanie:** ADC2 mierzy uzwojenie ze znakiem (PC4, zero w VDDA/3 odczytane przy stojącym wale), ADC1 kondensator (PC0), oba w ciągłej konwersji z okresem **≤ 5 µs**. **Licznik zapłonu to TIM3** (decyzja Pawła 30.12.2026; 10 MHz, najwyżej 6,5 ms, tryb jednokrotny): początek wypustu (PC6, CH1) zeruje go i startuje sprzętowo, iskra wychodzi z porównania na PC8 (CH3), koniec wypustu (PB5, CH2) i odczyt rzeczywistego impulsu (PB7, CH4) są przechwytywane w tej samej skali czasu. Od końca wypustu odmierza też 0,9° i czas czekania na znak napięcia; próg uzwojenia sprawdza watchdog analogowy. Przepełnienie licznika nie może dać iskry (T-IGN-023). Zlecona iskra jest kasowana, gdy uzwojenie zwiera kill albo ENDRV jest zdjęty. **Ustawienie TIM3 do sprawdzenia na płytce Nucleo.**

#### C.1.4 Moment iskry z mapy (przebudowa 30.12.2026, ECU-IGN-014)

**Zwłoka od początku wypustu = r · Y · (32,3° − wyprzedzenie) / długość wypustu**

- **Y** — prędkość tuż przed wypustem, z **tego samego obrotu** (C.1.2), więc hamowanie i przyspieszanie z poprzednich obrotów nie wchodzą do wyniku.
- **r** — ile Y trwa wypust: środkowa wartość z 3 ostatnich dobrych wypustów. Uwzględnia zwalnianie wału przy sprężaniu, więc osobna korekta nie jest potrzebna. Przy kilku końcach wypustu liczy się ten, który trwał najdłużej.
- **Długość wypustu** = 32,3° − koniec wypustu. Koniec wypada na stałych 4 V, więc zależy od obrotów: **0° przed GMP do 1200 obr/min, 0,5° przy 3000, 0,95° przy 6000, 1,55° przy 10 500** (między punktami liniowo; obliczenie z zapisu 30.12.2026, do potwierdzenia w kroku 7). Wszystko to kalibracja (C.1.10).

**Błąd kąta** (plus = za wcześnie; `scripts/zaplon.py`, `scripts/zaplon_wal.py`):

| Sytuacja | Błąd | > 2° za wcześnie |
|---|---|---|
| Stałe obroty 1500–10 500, 3 skrajne tory | −0,9…+0,5° | 0 |
| Zmierzone obroty Bety, od 3000 obr/min | −0,5…+0,1° | 0 |
| Zmierzone obroty Bety, wolne obroty i pierwsze obroty po rozruchu | −1,7…+0,9° | 0 |
| Model: wolne obroty i przegazówki, silnik mocniejszy i słabszy | −3,2…+0,3° | 0 |
| Model: koło zablokowane 80 / 160 / 300 Nm | do +0,9 / +1,4 / +1,5° | 0 |
| jw. **bez granicy 15 %** | do +11,8° | 2–4 na 100 obrotów |

Najpóźniejsza iskra z mapy w modelu: 10,7° przed GMP — **zawsze przed końcem wypustu (ECU-IGN-045)**. Dlatego koniec wypustu nie wymusza już iskry: chwilowe zakłócenie na końcu wypustu dałoby iskrę za wcześnie, a pożytku nie ma.

**Wał gwałtownie zatrzymywany z zewnątrz** (model, 18 900 przypadków: 1000–5000 obr/min, 10–80 Nm od każdego miejsca obrotu): iskra cofnęła wał, który bez niej przeszedłby GMP, 1 raz; przy odliczaniu z poprzedniego obrotu jak w fabrycznym CDI — 54 razy.

**Przegazówek i blokowania koła nie ma w pomiarach** — są tylko z modelu; próba na silniku w T-IGN-022.

**[B/C]:** brak uzwojenia wzbudzającego; koło wielozębne — sposób obliczenia przy etapie B/C (C.2).

#### C.1.5 Ładowanie kondensatora przez ECU (decyzje Pawła 30.12.2026, ECU-IGN-025)

**Bierny prostownik nie wystarcza:** uzwojenie daje przy kopnięciu 19–51 V, a iskra potrzebuje ok. 250 V. ECU robi więc to samo, co fabryczne CDI: **zwiera uzwojenie kluczem Q3103, żeby narósł w nim prąd, i puszcza je — prąd ładuje kondensator.** Od 31.12.2026 dioda D3102 stoi w szeregu z uzwojeniem (arkusz 3.1 rew. T, O-081): w ujemnej połówce prąd nie płynie, więc nie trzeba go najpierw wygaszać i 250 V jest w całym zakresie obrotów. Na poprzedniej płytce było tylko do ok. 4500 obr/min.

| Krok | Wartość |
|---|---|
| Od początku impulsu uzwojenie zwarte | **0,30 X** (27° wału) |
| Puszczenie — ładowanie kondensatora | do **250 V**; ECU uwzględnia 20 µs na zadziałanie Q3103 |
| Po naładowaniu uzwojenie zwarte | aż prąd zaniknie: puszczenie dopiero przy napięciu uzwojenia **< −8 V** i kondensatorze **< 240 V** |

Podane kąty wyznaczają tylko czas ładowania. Nie decydują o tym, czy i kiedy pada iskra. X do tych czasów jest ograniczone do 1,1 × tego, co wynika z długości ostatniego wypustu, żeby zgubiony impuls nie wydłużył zwarcia.

**Napięcie i energia (decyzje Pawła 30.12.2026):** 250 V, jak w fabrycznym CDI (246–251 V); z błędem pomiaru 239–261 V, poniżej najniższego progu ogranicznika 270 V. Kondensator **2 × 1,2 µF = 2,4 µF**: **75 mJ** (62–90 mJ w skrajnościach); fabryczne CDI ok. 2,5 µF i 78 mJ (`scripts/blok_cdi.py`).

**Wynik w modelu** (`scripts/zaplon.py` A, D):

| Sytuacja | Napięcie przy iskrze |
|---|---|
| 1000–10 500 obr/min, 3 skrajne tory | 239–256 V |
| 700 obr/min | 194–248 V |
| Kopnięcie, pierwsza iskra | typowo 203–251 V; najsłabsze uzwojenie i kondensator +10 %: 111–230 V |
| Rozrusznik, pierwsza iskra | typowo 191 i 208 V; najsłabszy tor 59 i 161 V, następne 162–188 V (fabryczne CDI: pierwsza 87 V) |
| Prąd uzwojenia | najwyżej 1,74 A (granica 2,2 A) |

**Sprawdzić na płytce:** czas wyłączania Q3103, napięcie na nim przy puszczaniu, napięcie na przewodzie uzwojenia przy najwyższych obrotach (`proces.md` rozdz. 3.1).

#### C.1.6 Kontrola sygnału wału (przebudowa 30.12.2026)

**Nie ma okien w stopniach ani oceny długości wypustu.** Kontrolą jest sama kolejność: impulsy uzwojenia, zaraz po nich początek wypustu, potem koniec, a na końcu znak napięcia uzwojenia.

| Zdarzenie | Reakcja |
|---|---|
| Początek wypustu bez 2 impulsów przed nim albo później niż X po ostatnim | pominięty, licznik DTC-IGN-03 |
| Wypust po innej liczbie impulsów niż 4 | iskra na końcu wypustu, przy ujemnym napięciu uzwojenia |
| Na końcu wypustu brak dość ujemnego napięcia | wał się cofa — bez iskry, licznik DTC-IGN-11 |
| **Dwa pełne obroty bez żadnego sygnału czujnika** — dziewiąty impuls; powyżej 1200 obr/min albo przy wciśniętym START | **DTC-IGN-01** |
| **Trzy kolejne wypusty bez ani jednego dobrego** — czternasty impuls od ostatniego dobrego; powyżej 1200 obr/min | **DTC-IGN-02** |
| **Trzy obroty bez ani jednego impulsu**, wypusty co najwyżej 0,2 s | **DTC-IGN-08** |
| **Ani impulsów, ani wypustów** | wał stoi: **zwykłe zgaśnięcie, bez kodu** |

**Dobry wypust** — 4 impulsy przed nim, z końcem i bez cofania wału.

**Iskry nie ma wtedy, gdy sygnał się nie zgadza, i wraca sama w pierwszym dobrym obrocie (decyzja Pawła 30.12.2026).** Kody są do odczytu; żaden nie blokuje zapłonu ani rozruchu. Zapis wymaga co najmniej 2 obrotów, więc pojedyncze zakłócenie go nie wywoła.

**Dlaczego nie poniżej 1200 obr/min bez rozrusznika:** po słabym kopnięciu wał kołysze się między sprężaniami i daje impulsy bez wypustu. W modelu dawało to fałszywe kody, po tym warunku — ani jednego w 560 kopnięciach i 560 próbach rozrusznika.

**Reakcja na pojedynczą usterkę** (`scripts/zaplon.py` E; 500–9500 obr/min):

| Usterka | Iskra w złym miejscu | Skutek |
|---|---|---|
| Brak jednego albo dwóch impulsów, fałszywy impuls 20 µs | nie | bez wpływu |
| Fałszywy impuls 300 µs | nie | najwyżej 1 obrót bez iskry |
| Fałszywy początek albo koniec wypustu, zanik czujnika w wypuście | nie | najwyżej 1 obrót bez iskry |
| Zakłócenie czujnika po każdej iskrze | nie | bez wpływu |
| Wał staje w ciągu jednego obrotu | nie | bez kodu |
| Czujnik martwy | nie | silnik gaśnie, DTC-IGN-01 |
| Czujnik albo uzwojenie podłączone odwrotnie | nie | brak iskry, DTC-IGN-02 |
| Uzwojenie odłączone | nie | brak iskry, DTC-IGN-08 |
| Q3103 stale zwarty | nie | kondensator pusty, brak iskry na świecy, DTC-IGN-09 |
| Q3103 nie zwiera | nie | na szybkich obrotach iskry są (ładowanie do progu ogranicznika, 300 V); na wolnych kondensator się nie ładuje, DTC-IGN-09. Kill ścieżki 1 nie działa — wykrywa to test przy STOP (ECU-SAF-021) |
| Ogranicznik Q3102 nie działa | nie | bez wpływu, ładowanie kończy ECU |

**Czego kontrola nie obejmuje:** kilku usterek naraz i zakłóceń dłuższych niż w próbach — próba na stole (`proces.md` rozdz. 3.1) i stanowisko zakłóceń (O-039, SYS-ENV-011).

#### C.1.7 Kody sygnału wału

| Kod | Zdarzenie | Klasa | Reakcja |
|---|---|---|---|
| **DTC-IGN-01** | Brak sygnału czujnika przy obracającym się wale | **K1** | Brak iskry, dopóki nie ma sygnału; komunikat „BRAK SYGNAŁU CZUJNIKA WAŁU” |
| **DTC-IGN-02** | Czujnik i uzwojenie nie zgadzają się przez 3 kolejne wypusty | **K1** | Brak iskry w złych obrotach, wraca sama |
| **DTC-IGN-03** | Pominięty początek wypustu | **K0** | Wyłącznie licznik |
| **DTC-IGN-03a** | Podwyższona liczba pominięć — **> 5 na 100 obrotów** | **K1** | Ostrzeżenie o jakości sygnału; zakłócenia lub luźny czujnik |
| **DTC-IGN-08** | Brak napięcia uzwojenia wzbudzającego | **K1** | Brak iskry, dopóki nie ma impulsów |
| **DTC-IGN-11** | Wykryte cofnięcie wału | **K0** | Wyłącznie licznik |

**Od 30.12.2026 DTC-IGN-01 i -02 nie są zatrzaskiem (dawniej K4):** brak sygnału sam zabiera iskrę, więc zatrzask niczego nie chronił, a blokowałby rozruch po ustąpieniu usterki.

**Historia:** do 11.10.2026 kody opisywały koło 60-2; do 29.12.2026 okna kątowe i stosunek okresów; 29.12.2026 liczba impulsów z zatrzaskiem K4.

#### C.1.8 Rozruch i bardzo wolny wał

**Pierwsza iskra przy pierwszym przejściu wypustu** (co najmniej 2 impulsy przed nim), na końcu wypustu, gdy uzwojenie potwierdza obrót w przód. To samo obowiązuje zawsze poniżej 1200 obr/min, także w czasie jazdy (C.2.4).

| Próba | Wynik |
|---|---|
| Zmierzone kopnięcia, koło ręką w przód, rozrusznik × 6 egzemplarzy MAX9926 × 3 tory | 726 iskier, żadna za wcześnie |
| Zmierzone słabe kopnięcia i koło ręką w tył | **0 iskier** |
| Model: 560 słabych kopnięć | 803 wypusty do przodu — iskra w 668; wał zawrócił w wypuście 224 razy — **0 iskier** |
| Model: 560 prób rozrusznika, puszczanego w losowej chwili | 4914 do przodu — iskra w 4444; zawrócił 167 razy — **0 iskier** |

**Koszt:** 17 % wypustów przy bardzo słabym kopnięciu i 10 % przy rozruszniku zostaje bez iskry — wał jest za wolny (poniżej ok. 190–260 obr/min nie widać końca wypustu) albo START był właśnie puszczony. Żaden nie z powodu błędnie rozpoznanego kierunku.

**Skutek iskry za wcześnie przy rozruchu:** o 9° cofnęłaby wał w 2 % przypadków przy 500–650 obr/min i w 8,5 % przy 300–500 obr/min, a o 16° — w 8 i 22 % (`scripts/zaplon_wal.py` B). Dlatego drgania od rozrusznika usuwa stały próg czujnika (C.1.3).

**Restart w ruchu** (silnik zgasł, koło napędza wał): te same zasady. Iskra z mapy od drugiego obrotu z 4 impulsami, wcześniej na końcu wypustu.

#### C.1.9 Limity wyprzedzenia i budżet od początku wypustu do iskry (11.11.2026, O-006; liczby 30.12.2026)

| Ogniwo | Wartość | Uwagi |
|---|---|---|
| **Początek wypustu z MAX9926, θ_el** | **32,3°** przed GMP | przekroczenie progu na impulsie ujemnym, nie przejście przez zero (C.1.1); potwierdza krok 7 (O-005) |
| Obliczenie i zapis zwłoki do rejestru | **≤ 10 µs** (ECU-IGN-038) | timer jednokrotny: zapis spóźniony = iskra pominięta i zliczona, nigdy iskra w przypadkowej chwili |
| Minimalna zwłoka δ_min | **2°** od początku wypustu (ECU-IGN-023) | iskra nigdy przed początkiem wypustu |
| Od zbocza do iskry łącznie, t_op | **~5–15 µs** (Z27) | tor wejściowy, impuls bramki, załączenie tyrystora, przebicie — pomiar na stanowisku |

**Największe osiągalne wyprzedzenie: α_max = θ_el − δ_min − ω·t_op, nie więcej niż 28°** (ECU-IGN-015, decyzja Pawła 11.11.2026). Przy θ_el 32,3° wychodzi 30,2° (1000 obr/min) i 29,4° (10 000 obr/min), więc obowiązuje 28°. Gdyby krok 7 dał θ_el poniżej ok. 31°, limit maleje sam. Wyższa wartość z mapy jest obcinana i zapisywana jako zdarzenie.

**Limit termodynamiczny** — bez zmian: niższy, z mapy, ustalany w Fazie 8 z obserwacją detonacji. **Limit geometryczny nie chroni silnika** przed detonacją, tylko przed błędem mapy.

**Budżet za wczesnej iskry (ECU-IGN-022):** statyczny 0,3° (krok 7, ECU-IGN-037) + obliczenie (C.1.4). W zwykłej jeździe do +0,5°, w pierwszych obrotach po kopnięciu do +0,9°, przy gwałtownym zablokowaniu koła do +1,5°.

**Co oznacza iskra za wcześnie** (3000 obr/min, 16°, pełny gaz; uproszczony model spalania, tylko do porównań — `scripts/zaplon_wal.py` F): o 2° — ciśnienie szczytowe +6 %, skłonność do spalania stukowego jak przy powietrzu cieplejszym o 16 °C; o 5° — +16 % i 42 °C.

**Reguła przerwania (ECU-IGN-038):** obsługa początku wypustu ma najwyższy priorytet w systemie; zapis rejestru ≤ 10 µs w najgorszym przypadku przy jednoczesnej pracy logowania, CAN i USB.

#### C.1.9a Bezwzględne granice błędu kąta (O-007; decyzje Pawła 25.10, 27–30.12.2026)

Za wczesna iskra jest groźniejsza od spóźnionej: spalanie stukowe w pracy, **odbicie kopniaka przy rozruchu**.

| Środek | Rodzaj | Wymaganie |
|---|---|---|
| Poniżej 1200 obr/min iskra na końcu wypustu (GMP), tylko przy obrocie w przód | **zapobieganie** — bez obliczania czasu | ECU-IGN-019, -043 |
| Prędkość z tego samego obrotu; przy nagłym hamowaniu (> 15 %) iskra na końcu wypustu | **zapobieganie** | ECU-IGN-014 |
| Timer startowany sprzętowo początkiem wypustu, minimalne opóźnienie 2° | **zapobieganie** — iskra przed wypustem niemożliwa **przy błędzie obliczenia**; nie przy błędnym firmware (B.1.3, poz. 6) | ECU-IGN-023 |
| Iskra z mapy zawsze przed końcem wypustu | wynika z obliczenia, sprawdzane próbą | ECU-IGN-045 |
| Granica 2° za wcześnie, najwyżej 2 przekroczenia na 100 obrotów | wymaganie wobec obliczenia | ECU-IGN-022 |
| Odczyt rzeczywistego wyzwolenia tyrystora | **wykrywanie** — nie cofa pojedynczej złej iskry, zapobiega powtórzeniom | ECU-IGN-024, DTC-IGN-06, -07 |
| Sprawdzenie, że kondensator się rozładował | **wykrywanie** — spalony tyrystor, odpięta cewka | ECU-IGN-046, DTC-IGN-14 |

**Dwa rodzaje przekroczeń, dwie reakcje:** usterka wykonania jest dowodem defektu — tryb zastępczy od pierwszego zdarzenia; za wczesna iskra przy prawidłowym wyzwoleniu to błąd obliczenia (gwałtowne szarpnięcie wału, zakłócenie) — reakcja dopiero przy 3 na 100. Sprawny silnik nie ma w modelu ani jednej takiej iskry. **Iskra spóźniona nie liczy się nigdy** (decyzja Pawła 27.12.2026).

**Tryb zastępczy jest z natury bezpieczny:** iskra na końcu wypustu nie zależy od obliczenia, a koniec wypustu wypada najwyżej 1,6° przed GMP.

**Ograniczenie samokontroli:** rzeczywisty kąt liczony jest od końca wypustu z tego samego czujnika, więc wspólnego przesunięcia obu zboczy ECU nie zauważy. Chroni przed tym kalibracja (krok 7) i próba każdej sztuki (ECU-SEN-020).

#### C.1.10 Wymagania kalibracyjne (kroki i sprawdzenie: G.2)

| Parametr | Pochodzenie | Uwaga |
|---|---|---|
| **Początek wypustu θ_el** względem GMP | krok 7, **±0,15°**; do tego czasu 32,3° | Offset całej mapy i α_max (ECU-IGN-015, -037) |
| **Koniec wypustu** względem GMP | krok 7, **±0,15°**; do tego czasu tabela z C.1.4 | Miejsce iskry przy rozruchu i długość wypustu (ECU-IGN-037); stały próg 4 V, więc tabela po obrotach |
| **t_op** — od zbocza elektrycznego do iskry | pomiar na stanowisku (Z27) | Wchodzi do α_max (C.1.9) |
| Liczba impulsów uzwojenia na obrót | pomiar: **4**, co 90° | C.1.2; inny stator = inna wartość |
| Początek ostatniego impulsu uzwojenia względem GMP | zapisy 30.12.2026: **76° przed GMP** (75–79° od 1300 obr/min) | Prędkość tuż przed wypustem Y (C.1.2); stałą różnicę wyrównuje r |
| Pojemność kondensatora | 2,4 µF | ECU-IGN-042 |

**Kalibracja musi być przechowywana jako dane, nie jako stałe w kodzie** — platforma ma obsługiwać różne silniki, a każdy ma inną geometrię koła. Progi z C.1.3 są stałymi zasady, nie nastawami użytkownika.

#### C.1.12 Synchronizacja i kierunek obrotu (przebudowa 30.12.2026, O-009)

Synchronizacja jest **niezależna od stanu silnika** (A.1) i decyduje, czy iskra w ogóle może zostać zlecona.

| Stan | Wejście | Iskra |
|---|---|---|
| **BRAK** | start firmware; 60 ms bez impulsu uzwojenia; wypust bez końca; kill albo ENDRV zdjęty; VDD5 < 4,55 V (DTC-PWR-08b) | **zablokowana** |
| **SYNCHRONIZACJA** | początek wypustu zaraz po co najmniej 2 impulsach uzwojenia (C.1.3, zasada 2) | z mapy albo na końcu wypustu (C.1.3, zasady 3 i 4) |

*Stan POMIAR (25.11.2026) wycofany — kierunek jest sprawdzany w tym samym przejściu wypustu, tuż przed iskrą. Od 31.12.2026 impulsy uzwojenia widać także przy zwartym Q3103 (pomiar przed diodą D3102); iskrę przy kill i tak blokuje bramka AND i stan BRAK.*

- **Iskra wyłącznie w stanie SYNCHRONIZACJA** (ECU-IGN-040): **0 iskier poza SYNCHRONIZACJĄ** w teście T-IGN-019.
- **Zatrzymanie wału w wypuście:** po ruszeniu pierwszy sygnał to koniec bez początku — pomijany.
- **Odbicie wału przy kopnięciu:** wykryte na końcu wypustu, bez iskry i bez zatrzasku; następne kopnięcie od razu działa.

**Kierunek obrotu (ECU-IGN-019; metoda — decyzja Pawła 30.12.2026, wartości progu przyjęte 31.12.2026).** Czujnik wału daje w obu kierunkach tę samą kolejność impulsów, więc sam nie wystarcza. Rozstrzyga **znak napięcia uzwojenia na końcu wypustu**: w przód jest ujemne, przy cofaniu bliskie zera.

| | W przód | Cofanie |
|---|---|---|
| Napięcie uzwojenia na końcu wypustu | −3,4 V na każde 100 obr/min | ok. 0 V, najwyżej −0,4 V na każde 100 obr/min |
| Granica | **ujemne, większe niż 1 V na każde 100 obr/min, najmniej 4 V** | mniej — bez iskry |

- **Obroty do tej granicy** liczą się z długości właśnie zakończonego wypustu, bo wał mógł w nim mocno zwolnić albo zawrócić.
- **Powyżej 600 obr/min** prąd ładowania może na końcu wypustu jeszcze płynąć i zasłaniać znak. ECU czeka wtedy na niego najwyżej **6° wału**. W próbach znak był najpóźniej 4° po końcu wypustu, a poniżej 1200 obr/min od razu, więc iskra nie jest spóźniona.
- **Powyżej 1200 obr/min** kierunek jest potwierdzany w każdym obrocie po iskrze z mapy; bez potwierdzenia następna iskra z mapy nie pada.

**Wynik** (`scripts/zaplon.py` F, `scripts/zaplon_wal.py` A): stały obrót w przód 400–10 500 obr/min i w tył 250–5000 obr/min, 3 skrajne tory, błąd pomiaru ±3,2 V — 0 pomyłek; 5717 przejść w przód w modelu rozruchu — 0 uznanych za cofanie; 391 zawróceń wału w wypuście — 0 iskier. *Poprzednia propozycja, stałe −4 V bez czekania, brała obrót w przód za cofanie w 9 % przejść przy rozruszniku, najczęściej przy ok. 950 obr/min — znalezione w próbie i poprawione 31.12.2026.*

**Scenariusze, w których iskry nie ma mimo obrotu w przód (przyjęte):** wciśnięty kill; bardzo wolny wał, poniżej ok. 190–260 obr/min (koniec wypustu poniżej progu 4 V); pierwszy wypust po puszczeniu START.

**Warianty B/C (decyzja Pawła 5.12.2026, O-074):** brak uzwojenia wzbudzającego (zapłon DC-TCI). Kierunek z **znaku napięcia fazy alternatora w chwili zbocza z czujnika wału** — wirnik alternatora i koło wyzwalające są na jednym wale, więc przy tym samym kącie odwrócenie obrotu odwraca znak SEM (SEM = dΦ/dθ × ω). Ten sam tor: pin uzwojenia wzbudzającego w złączu zapłonu → dzielnik arkusza 3.3 w wartościach B/C (1 : 67,7) → PC4. Progi, kąt próbkowania względem zęba i kryterium „brak napięcia → brak iskry” — przy etapie B/C, po pomiarze na KTM 300 EXC TPI/TBI (kąt biegunów alternatora względem zęba nieznany). Jeśli wzór koła okaże się niesymetryczny względem odwrócenia, kierunek można brać także z samego czujnika.

**Rejestr pierwszych iskier (T-IGN-019):** ≥ 200 rozruchów z 36 położeń wału co 10°, w tym ≥ 50 z cofnięciem wału; kopnięcia normalne, słabe i z odbiciem, rozrusznik. Zapis: położenie startu, liczba przejść wypustu do pierwszej iskry, kąt pierwszej iskry.

#### C.1.12 Tor sprzętowy krawędzi wypustu (arkusz 4.1, decyzje Pawła 2.12 i 31.12.2026)

**Jeden kanał MAX9926 widzi tylko płat dodatni** (Z40): przełącza się, gdy sygnał przekroczy próg, i wraca przy przejściu przez zero w dół (karta Rev 5 s. 13–14). Pick-up Bety daje na wypust płat ujemny na krawędzi natarcia (−15…−39 V) i dodatni na krawędzi spływu (+6…+18 V, 36–40° później; pomiar 2.12.2026, przy obciążeniu fabrycznym CDI). Jeden kanał dałby więc jedną krawędź.

| Kanał | Wejścia | Płat | Próg na przewodzie | Sieć → pin | Zdarzenie licznika: A (TIM3) / B, C (HRTIM) |
|---|---|---|---|---|---|
| 1 | IN1+ = VR_A, IN1− = VR_B | krawędź natarcia | tryb A1: 1/3 poprzedniego szczytu, najmniej 0,33–1,24 V | CRANK_SIG → PC6 | CH1 / EEV10 (filtr cyfrowy) — start timera iskry (ECU-IGN-023) |
| 2 | IN2+ = VR_B, IN2− = VR_A | krawędź spływu | **tryb B: stały 3,9 V (3,4–4,6 V)** | CRANK_SIG2 → PB5 | CH2 / EEV6 (filtr cyfrowy) — koniec pomiaru wypustu, odniesienie rozruchu |

- **Obie krawędzie w jednej bazie czasu** — jeden licznik przechwytuje oba zdarzenia (A: TIM3 CH1 i CH2; B/C: HRTIM, rejestry capture wyzwalane dowolnym EEV).
- **Rola kanałów jest parametrem kalibracji** (ECU-IGN-012): odwrotnie podłączony pick-up zamienia kanały — firmware wybiera, które zdarzenie startuje timer iskry. Błąd polaryzacji w wiązce nie wymaga zmiany sprzętu; ECU rozpoznaje go kodem DTC-IGN-02 i nie daje iskry.
- **Odniesieniem jest zadziałanie progu** (30.12.2026), nie przejście przez zero. Kanał 1: próg to 1/3 poprzedniego szczytu, więc kąt prawie nie zależy od obrotów. Kanał 2: próg stały, kąt z tabeli w C.1.4.
- **Dlaczego stały próg na końcu wypustu (decyzja Pawła 31.12.2026):** próg adaptacyjny wraca po 45–140 ms do minimum, a obrót na rozruszniku trwa ok. 110 ms, więc drgania koła (do 2,2 V) dawały fałszywe końce. Dzielnik R4114 / R4115 / R4116 (4,7 kΩ / 180 Ω / 4,7 kΩ z VDD5) daje 94 mV między EXT2 a BIAS2, czyli 3,9 V na przewodzie (`scripts/wejscie_vr.py`). Cena: poniżej ok. 190–260 obr/min koniec wypustu jest niewidoczny i nie ma iskry. Przejście przez zero między płatami przesuwa się z obrotami (2–11° po szczycie, pomiar 2.12.2026). Położenie obu krawędzi względem GMP — krok 7 (O-005).
- **R4109 1 kΩ między wejściami układu** (decyzja Pawła 29.12.2026, dawniej C4103 100 pF): najmniejszy sygnał na czujniku, na który reaguje kanał 1, to 0,17–1,24 V zależnie od egzemplarza. Każda sztuka sprawdzana na stole: kanał 1 **0,33–1,24 V**, kanał 2 **3,4–4,6 V** (ECU-SEN-020).
- Ścieżka Halla [B/C] daje obie krawędzie jednym sygnałem na CRANK_SIG; CRANK_SIG2 nieużywany.

#### C.1.11 Pozycja otwarta — amplituda sygnału VR

Szczelina 0,18 mm jest wyraźnie mniejsza niż typowe 0,3–1,0 mm, co daje mocny sygnał przy rozruchu, ale **przy 10 000 obr/min amplituda może przekroczyć 100 V**, czyli górną granicę przyjętą w ECU-SEN-001.

Do zweryfikowania oscyloskopem na pracującym silniku i do uwzględnienia przy projektowaniu obwodu wejściowego MAX9926 w Fazie 4 — rezystor szeregowy ograniczający prąd wejściowy i klamra. Nie blokuje C.1, bo nie zmienia algorytmu. **Rozwiązane na arkuszu 4.1 (2.12.2026):** 2 × 10 kΩ na przewód, diody ESD układu jako klamra (karta Rev 5 s. 14), wejście przeżywa 200 V; prąd wstrzykiwany do VDD5 ≤ 4,9 mA przy 200 V pochłania stałe obciążenie VDD5 1 kΩ (5 mA) — bez niego szyna mogłaby dojść do progu przepięcia PMIC i zdjąć ENDRV (`scripts/wejscie_vr.py`).

---
### C.2 Mapy, korekty, ogranicznik obrotów

*Rozpoczęte 27.12.2026.* **Dla wariantu A komplet:** mapa startowa Bety (C.2.1), ogranicznik obrotów (C.2.2, C.2.3), iskra przy bardzo wolnym wale (C.2.4), korekty od temperatury (C.2.5). Zostaje dla wariantów B/C: mapa rozruchowa, wzbogacenie przy rozgrzewaniu, mapy wtrysku, korekty (ciśnienie, napięcie akumulatora), odcięcie paliwa przy zamkniętej przepustnicy i mapa awaryjna przy utracie TPS (B.3.2).

#### C.2.1 Mapa startowa Bety 300 RR 2015 (decyzje Pawła 27.12 i 29.12.2026)

| Obroty | 1200–2000 | 3000–5000 | 6000 | ≥ 7200 |
|---|---|---|---|---|
| **Wyprzedzenie przed GMP** | **17°** (stałe) | **16°** | **14°** | **11°** (stałe) |
| Fabryczne CDI (pomiar 2.12.2026) | −6…+10°, niestabilne | 15–17° | — | 11–12° przy 7200, 17–19° przy 9500 |

Między punktami liniowo; poniżej 1200 obr/min iskra na końcu wypustu (C.2.4). Mapa startowa, nie docelowa — strojenie w Fazie 8 (ECU-IGN-016). Cała leży ≥ 11° poniżej limitu 28° (C.1.9). Kąty fabryczne zakładają, że ujemny szczyt pick-upu = 30° przed GMP — do poprawienia po kroku 7 (O-005).

- **Dół — stały kąt 17° (decyzja Pawła 29.12.2026, dawniej 8°).** Gdy kąt rośnie z obrotami, wolne obroty falują: silnik zwalnia, dostaje późniejszą iskrę, słabnie i zwalnia dalej. Przy 17° wał przechodzi GMP od 1040 obr/min w najgorszym przypadku — stąd próg 1200 (C.1.3).
- **Góra — 11° zamiast fabrycznego wzrostu do 18°.** Późniejsza iskra daje gorętsze spaliny, fala w wydechu biegnie szybciej i silnik chętniej się wykręca; wczesna iskra odbiera mu tę chęć (F. Overmars, „Ignition curves”, opensimspark.org). **Uzasadnienie poprawione 27.12.2026:** ryzyko spalania stukowego jest największe między obrotami największego momentu a mocy (ok. 6000–8400), a powyżej mocy maksymalnej — małe (to samo źródło). W strojeniu tam uwaga; powyżej 8400 do sprawdzenia także 8–10°.

#### C.2.2 Ogranicznik obrotów — czy dwusuw go potrzebuje (analiza na pytanie Pawła, 27.12.2026)

**Fabryczne CDI Bety nie ogranicza do 9600 obr/min** (pomiar 2.12.2026, gaz nie w pełni otwarty). W jeździe nie ma twardej odcinki — silnik wyżej po prostu nie chce się wkręcać (Paweł 27.12.2026). Powody:

| Powód | Wniosek |
|---|---|
| Brak zaworów — nie ma czego chronić przed odrywaniem się od krzywek i uderzeniem w tłok, a to główny powód odcinki w czterosuwie | wynika z konstrukcji |
| Moc spada sama: fala z wydechu wraca za późno, a okna są otwarte za krótko (Overmars) — pod obciążeniem silnik hamuje się sam | wynika z konstrukcji |
| Fabryczny skok do 18° przy 9500 może być łagodnym hamulcem — wczesna iskra odbiera chęć do obrotów | **wniosek Claude, niepotwierdzony** |

**Brak odcinki nie znaczy, że silnik znosi każde obroty** (`scripts/ogranicznik_obrotow.py` p. 1, skok 72 mm):

| Obroty | Średnia prędkość tłoka | Przyspieszenie tłoka w GMP |
|---|---|---|
| 8400 | 20,2 m/s | 117 tys. ft/s² |
| 9500 | 22,8 m/s | 150 tys. ft/s² |
| 10 000 | 24,0 m/s | 166 tys. ft/s² |

G. Jennings (*Two-Stroke Tuner's Handbook*, 1973): granica bezpieczna ok. 4000 ft/min = 20,3 m/s; pierścienie 1,0 mm zaczynają drgać od 138 tys. ft/s² (u nas ok. 9100 obr/min), potem utrata smarowania i zatarcie. Kryteria sprzed 50 lat i grubość pierścieni Bety nieznana, więc to rząd wielkości, nie granica. Dwusuw bez obciążenia rozkręca się do obrotów, które go zużywają i niszczą — dlatego piły łańcuchowe mają ogranicznik (patent US 9 080 545, Husqvarna AB).

**Jak ograniczać w dwusuwie:**

| Sposób | Ocena |
|---|---|
| Opóźnianie iskry | **odrzucone** — bardzo gorące spaliny i możliwy samozapłon od żaru (ten sam patent) |
| Pomijanie iskier | spaliny się ochładzają, mieszanka z olejem dalej smaruje; wada — niespalone paliwo w wydechu (strzały) i nierówna praca |
| Odcięcie paliwa [B/C] | przy etapie B/C — osobna ocena smarowania i zubożenia |

**Sytuacje w jeździe:**

| Sytuacja | Ogranicznik |
|---|---|
| Pełny gaz na biegu | rzadko dochodzi do progu — moc spada od ok. 8400 |
| Koło w powietrzu, utrata przyczepności, przegazówka | **główne zastosowanie** przy 9500 |
| **Ograniczenie do 5000 obr/min przy usterce (B.3.1, grupa G2)** | **silnik ma tam pełną siłę** — tu sposób odcięcia czuć najmocniej |
| Zjazd na niskim biegu, zbyt wczesna redukcja | **nie pomaga** — wał napędza koło |

**Symulacja obrót po obrocie** (`scripts/ogranicznik_obrotow.py` p. 2; założenia Z64), pełny gaz, 190 kg z kierowcą, najgorszy bieg. Liczby to zmiana przyspieszenia motocykla; w nawiasie, gdy pierwsze spalanie po przerwie jest o 30 % mocniejsze:

| Sposób odcięcia | 9500: dojście do progu | 9500: trzymanie | 5000: dojście do progu | 5000: trzymanie |
|---|---|---|---|---|
| Całkowite, powrót 200 niżej | 9,0 m/s² | 8,7 (9,0) | 11,4 m/s² | 11,4 (9,9) |
| Całkowite, powrót 50 niżej | 7,4 | 4,4 (4,0) | 11,4 | 6,4 (6,8) |
| Stopniowe, zawsze od 300 przed progiem | 6,0 (5,9) | 1,2 (1,1) | 9,0 (8,3) | 4,6 (5,9) |
| **Płynne z trzymaniem obrotów** | **4,3 (4,5)** | **1,5 (2,3)** | **4,3 (5,9)** | **2,3 (4,8)** |

Ogranicznik dwustopniowy (najpierw 2 z 3 iskier pominięte, potem wszystkie) ma np. CDI Ignitech DCCDIP (instrukcja v109), a trzystopniowy — Zeeltronic PCDIS-A01T.

**Decyzje Pawła 27.12.2026:** próg domyślny Bety **9500 obr/min**, najwyższy w profilu granic **10 000 obr/min** (do tylu gwarantowana dokładność kąta, ECU-IGN-022); **odcięcie płynne z trzymaniem obrotów** (O-079) — to samo dla progu 9500 i ograniczeń przy usterkach (B.3.1).

**Działanie (ECU-IGN-006):**
- **Raz na obrót, na końcu wypustu (GMP), ECU decyduje o następnym obrocie:** iskra albo pominięcie. Przy pominięciu kondensator zostaje naładowany do 250 V, a ECU dalej liczy impulsy i mierzy prędkość — następna iskra ma pełne napięcie i właściwą chwilę (`scripts/zaplon.py` D: 12 pominięć z rzędu, kondensator do 258 V). Zmiana 30.12.2026; dawniej uzwojenie zwarte przez cały obrót.
- Odsetek wykonywanych iskier = e / 300 + całka z e (0,20 s), w granicach 0–100 %; e = próg − 100 − obroty − 0,10 s × szybkość narastania obrotów. Pominięcia rozłożone równo, nie w grupach.
- Trzyma **100 obr/min poniżej progu** (ECU-IGN-006a). Najwcześniejsze pominięcie **800 obr/min przed progiem** — tylko gdy obroty rosną szybko (niski bieg, koło w powietrzu). Na progu i powyżej — żadnej iskry.
- Wartości 300, 0,10 s, 0,20 s i 800 są startowe — strojenie w Fazie 8.

**Granice rozwiązania:** szarpnięć nie da się usunąć całkowicie, bo jeden cylinder w danym obrocie daje całe spalanie albo żadne. Słabsze spalanie przez mocne opóźnienie iskry odrzucone — gorące spaliny (wyżej). Koło w powietrzu przy ograniczeniu do 5000 obr/min: chwilowe przekroczenie do ok. 300 obr/min (całkowite: ok. 470). Bez obciążenia nierówna praca silnika może wywołać pojedyncze pominięcia już od 800 obr/min przed progiem — bez skutku dla jazdy; na biegu nie (sprawdzone dla spalań różniących się o ±60 %).

#### C.2.3 Czy odcinka może obrócić wał na wciskanym czopie (pytanie Pawła, 27.12.2026)

**Wniosek: przy progu 9500 nie obciąża czopa bardziej niż zwykła jazda. Przy ograniczeniu do 5000 obr/min może obciążyć go podobnie jak ostre puszczenie sprzęgła albo nieco mocniej, dalej z zapasem do obrócenia.** Najgroźniejsze dla wału jest zatarcie, nie brak iskry.

**Dlaczego:** odcinka niczego nie hamuje — zabiera spalanie, więc wał dostaje mniejsze siły (sprężanie 83 Nm zamiast 284 Nm od spalania przy 9500), a zwalnia go opór motocykla przez sprzęgło, które przy szarpnięciu się ślizga.

Największy moment w połączeniu czopa z tarczą (`scripts/wal_wciskany.py`, 6 zestawów założeń Z65, pełny gaz):

| Sytuacja | 9500 obr/min | 5000 obr/min |
|---|---|---|
| Pełny gaz, bez odcinki | 21–114 Nm | 24–72 Nm |
| Kierowca zamyka i otwiera gaz | 34–120 Nm | 43–88 Nm |
| Napęd na granicy poślizgu sprzęgła (ostre puszczenie, lądowanie na gazie) | 47–112 Nm | 46–123 Nm |
| Odcinka całkowita, powrót 200 niżej | 17–87 Nm | 31–132 Nm |
| Odcinka całkowita, powrót 50 niżej | 13–80 Nm | 24–142 Nm |
| Odcinka stopniowa | 15–82 Nm | 26–129 Nm |
| **Zatarcie z 9500 — zatrzymanie w ¼ obrotu** | **ok. 1600 Nm** | — |
| Czop zaczyna się obracać (szacunek z wcisku) | **221 Nm** najsłabsze, **435 Nm** średnie założenia | jw. |

- Liczone jest, że cały moment skręca czop; w rzeczywistości część przejmują łożyska główne. Pierwsze spalanie po przerwie przyjęte o 30 % mocniejsze. Wymiary i wcisk czopa Bety nieznane — wynik służy do porównania sytuacji, nie jest nośnością wału.
- **Sposób odcięcia nie zmienia obciążenia czopa** — stopniowa i płynna są łagodniejsze dla kierowcy i napędu, nie dla wału. Wybrana odcinka płynna pomija iskry pojedynczo, jak stopniowa.
- Korbowód: brak spalania zwiększa rozciąganie w GMP z 5,8 do 7,3 kN przy 9500; zamknięcie gazu przy tych samych obrotach daje 12,7 kN. O korbowodzie i tłoku decydują same obroty — ogranicznik tu chroni.
- Praktyka: silnik 125 MAX DD2 (dwusuw, wciskany czop) ma fabryczny elektroniczny ogranicznik obrotów (instrukcja obsługi 01/2006, p. 2.4), a wał chroni osobne sprzęgło przeciążeniowe — przed uderzeniami od napędu, np. zablokowaniem osi (instrukcja 2024). Czop wciska się tam z klejem LOCTITE 648 (instrukcja napraw 2018, rozdz. 5). Nie znaleziono źródła, które wskazuje odcinkę zapłonu jako przyczynę skręcenia wału.

**Co z mechaniki dwusuwu zależy od ECU:**

| Zagrożenie | Ochrona |
|---|---|
| Iskra za wcześnie przy rozruchu — odbicie wsteczne | iskra w GMP, tylko przy obrocie w przód (ECU-IGN-019) |
| Iskra za wcześnie przez zakłócenie albo błąd mapy | limit α_max ≤ 28° (ECU-IGN-015), tylko w stanie SYNCHRONIZACJA (ECU-IGN-040), odczyt rzeczywistej iskry (ECU-IGN-024) |
| Spalanie stukowe przy 6000–8400 obr/min — tłok, łożysko korbowodu, zatarcie | mapa startowa nie wcześniejsza niż fabryczna w zmierzonym punkcie 7200 obr/min; strojenie w Fazie 8 (ECU-IGN-016). **Brak czujnika stuku — ECU go nie wykryje** |
| Zatarcie z przegrzania | tylko ostrzeżenie > 100 °C, bez ograniczania obrotów i mocy (ECU-DIA-005, decyzja Pawła 16.11.2026) |
| Zbyt wysokie obroty bez obciążenia | ogranicznik (C.2.2) |
| Uboga mieszanka, za mało oleju, zimny silnik pod pełnym gazem, zjazd z zamkniętym gazem na wysokich obrotach | **poza ECU w wariancie A** (gaźnik) |

#### C.2.4 Iskra przy bardzo wolnym wale (decyzje Pawła 27.12, 29.12 i 30.12.2026, ECU-IGN-043)

**Zawsze przy Y > 12,5 ms (poniżej 1200 obr/min tuż przed wypustem) iskra pada na końcu wypustu (GMP), tylko przy obrocie w przód (C.1.12)** — w ROZRUCHU i w PRACY tak samo, bez obliczania czasu (C.1.3). Powrót do mapy w pierwszym obrocie z 4 impulsami i Y ≤ 12,5 ms po dobrym poprzednim wypuście. Dotyczy też restartu w ruchu (C.1.8).

- **Powód:** wolny wał mocno zwalnia przy sprężaniu i może stanąć albo się cofnąć — wtedy iskra 17° przed GMP by go odbiła. ECU czeka więc na fizyczny koniec wypustu, a nie na upływ czasu (uwaga Pawła 29.12.2026).
- **Skąd 1200:** najgorszy przypadek przechodzi GMP od 1040 obr/min (`scripts/zaplon_wal.py` E). Y mierzy prędkość tuż przed wypustem, w tym samym obrocie. Równomierne wolne obroty Bety 1500–1800 to Y = 8–10 ms — iskra z mapy.
- **Koszt:** tuż przed zgaśnięciem silnik jest nieco słabszy niż przy 17°.
- **Jak robią inni:** fabryczne CDI Bety przy rozruchu daje iskrę na krawędzi spływu, ok. 0° (pomiar 2.12.2026; pracy 600–1500 obr/min nie zmierzono). Ignitech DCCDIP (instrukcja v109) i Zeeltronic PCDIS-A01T (instrukcja 20.02.2024): poniżej pierwszego punktu krzywej zapłon na końcu wypustu; Ignitech zaleca ten punkt powyżej wolnych obrotów. Kokusan, producent modułu Bety: iskra od tylnej krawędzi do zadanych obrotów, powyżej liczona (patent US 6 854 450).

#### C.2.5 Korekty od temperatury (decyzja Pawła 27.12.2026, ECU-IGN-044)

Każdy profil map ma dwie tabele korekty kąta: od temperatury cieczy i od temperatury powietrza. **W mapie startowej Bety wszędzie 0°** — kąt zależy tylko od obrotów, jak w fabrycznym CDI. **Korekta może iskrę tylko opóźnić**; wartość przyspieszająca jest odrzucana, więc limit z ECU-IGN-016 zostaje zachowany. Przy usterce czujnika tabela dostaje wartość zastępczą (B.2.1). Przegrzanie silnika — nadal tylko ostrzeżenie (ECU-DIA-005).

*(Dawne wymaganie skracania czasu ładowania cewki przy wysokich obrotach usunięte 25.10.2026 — dotyczyło zapłonu indukcyjnego.)*

### C.3 Wentylator, światła, profile map, liczniki i zegar (O-055, decyzje Pawła 11.11 i 16.11.2026)

**Kanały PROFET (arkusz 5.1, 7.12.2026):**

**Piny procesora (decyzja Pawła 26.12.2026; arkusze 5.1 rew. G i 2.2 rew. L).** PF9 ↔ PD12 i PA1 ↔ PB9 są zamienione względem zapisów sprzed tej daty, bo w BTS7008-2EPA piny 12–14 to OUT0, a 8–10 to OUT1 (karta Rev. 1.20, rys. 4).

| Kanał | Funkcja domyślna | Pin sterujący | Układ, wejście | DSEL (PB0) do pomiaru | DEN | IS (ADC) |
|---|---|---|---|---|---|---|
| OUT1 | światła postojowe | **PF9** | U5101 IN1 | wysoki | PB11 | PE13 |
| OUT2 | wentylator | **PD12** | U5101 IN0 | niski | PB11 | PE13 |
| OUT3 | rozrusznik (stały) | PD10 przez bramkę blokady (arkusz 5.2) | U5102 IN1 | wysoki | PB6 | PD13 |
| OUT4 | aux 1 | PC3 | U5102 IN0 | niski | PB6 | PD13 |
| OUT5 | pompa (stały) / aux 3 [A] | PE10 przez bramkę blokady (arkusz 5.2) | U5103 IN1 | wysoki | PA0 | PE14 |
| OUT6 | aux 2 | PC5 | U5103 IN0 | niski | PA0 | PE14 |
| OUT7 | światła mijania | **PB9** | U5104 IN1 | wysoki | PA10 | PB12 |
| OUT8 | światła drogowe | **PA1** | U5104 IN0 | niski | PA10 | PB12 |

- **Przypisanie funkcji (ECU-AUX-006):** funkcja każdego kanału OUT1–OUT8 z konfiguracji użytkownika; OUT3 (rozrusznik) i OUT5 (pompa [B/C]) stałe — firmware odrzuca rekord przypisujący do nich inną funkcję albo przenoszący rozrusznik / pompę na inny kanał. **Funkcje:** nieużywany, postojowe, mijania, drogowe, wentylator, aux 1–3. Reguły zmiany i zachowanie przy niespójnym rekordzie — **do ustalenia**. Kody DTC-OUT-02/03/06 odnoszą się do funkcji, komunikat podaje funkcję i numer kanału.
- **Sterowanie wyłącznie WŁ./WYŁ.** (ECU-AUX-007) — bez PWM na kanałach PROFET.
- **Aux 1–3 z ekranu (ECU-AUX-008, decyzje Pawła 2.01.2027):** tylko kanały udostępnione w aplikacji. Wyjście = stan wybrany przez kierowcę × silnik w stanie PRACA × brak T2 (DTC-SYS-14) × kanał bez usterki. Stan wybrany trzymany w RAM: wraca po ponownym uruchomieniu silnika, a znika z uśpieniem. Żądanie przy zatrzymanym silniku — odmowa „uruchom silnik”. Test wyjścia z aplikacji (E.2.8) działa niezależnie.
- **Pomiar IS:** DSEL wspólny dla 4 układów (PB0): niski = kanał 0 (OUT2, OUT4, OUT6, OUT8), wysoki = kanał 1 (OUT1, OUT3, OUT5, OUT7) — arkusz 5.1 rew. G; DEN osobno; odczyt ADC **≥ 1,5 ms po każdej zmianie DEN albo DSEL** (filtr RF × CF, `scripts/profet.py` p. 1); DEN niski poza pomiarem. Prąd obciążenia = U_ADC / 180 Ω × kILIS (5400–5450, rozrzut ±35 % przy 20 mA … ±4 % przy ≥ 5,5 A).
- **Diagnostyka stanu WYŁ. (wykonalność DTC-OUT-04):** przy wyłączonym kanale i DEN wysokim napięcie wyjścia bliskie VS (zwarcie do plusa, sklejony klucz) daje IIS(OLOFF) 1,9–3,5 mA → 0,34–0,64 V; odłączone wyjście = 0 V dzięki RPD 47 kΩ. **Progi i czasy diagnostyki IS — decyzja Pawła 8.12.2026** (każdy z 8 kanałów; wyjścia uniwersalne, więc bez założeń o konkretnym odbiorniku; cykl pomiaru 8 kanałów ≈ 12 ms):

| Diagnostyka | Warunek | Czas | Reakcja |
|---|---|---|---|
| Zwarcie — zadziałała ochrona PROFET (stan WŁ.) | U_IS > 0,70 V (7,5 A daje ≤ 0,26 V; IIS(FAULT) 0,72–1,84 V) | ≥ 500 ms bez przerwy | kanał WYŁ., ponowne załączenie po 1 s; po 3 próbach kod kanału (DTC-OUT-01/02/03/06), kanał wyłączony do następnego włączenia |
| Przeciążenie ponad prąd kanału (stan WŁ.) | prąd > 8,0 A | ≥ 2 s | jak wyżej |
| Przerwa obciążenia (stan WŁ.) | prąd < progu kanału z konfiguracji użytkownika (domyślnie 0,1 A; 0 = diagnostyka wyłączona, np. odbiorniki LED) | ≥ 500 ms | DTC-OUT-08, tylko komunikat — kanał sterowany dalej |
| Napięcie na wyłączonym wyjściu (zwarcie do plusa, sklejony klucz) | kanał WYŁ., DEN wysoki: U_IS > 0,20 V (normalnie 0 V dzięki RPD 47 kΩ; usterka 0,34–0,64 V); pomiar ≥ 100 ms po wyłączeniu | ≥ 200 ms | rozrusznik (OUT3): DTC-OUT-04 „ODŁĄCZ AKUMULATOR”; pozostałe: kod kanału |

**Zadziałanie bez usterki** (500 ms i 2 s dobrane pod nie): prąd rozruchowy silnika wentylatora i zimnej żarówki — przy 30 A pomiar IS wygląda jak usterka, rozruch silnika trwa do kilkuset ms; ładowanie pojemności lampy ≤ 50 µF; spadek napięcia przy rozruchu (VS do 6 V). **Testy negatywne (T-AUX-007):** włączanie zimnych halogenów 55/60 W, start wentylatora, lampa 50 µF, rozruch silnika z włączonymi kanałami, odbiornik LED z wyłączoną diagnostyką przerwy — brak kodu.

**Wentylator przy pracy (ECU-AUX-001):** załączenie ≥ 88 °C, wyłączenie ≤ 84 °C. Usterka czujnika cieczy → załączony na stałe (DTC-SEN-01/02). Zwarcie kanału → DTC-OUT-02, tylko ostrzeżenie.

**Praca po zgaszeniu (ECU-AUX-002)** — w czasie czuwania przed uśpieniem (30 min, ECU-PWR-004), te same progi. Kończy się trwale przy pierwszym z warunków:

| Warunek | Wartość | Po co |
|---|---|---|
| Brak postępu | temperatura nie spadła o 2 K poniżej szczytu po zgaszeniu w ciągu 3 min od szczytu | **Pompa cieczy stoi** — wentylator chłodzi tylko chłodnicę; bez tego warunku kręciłby się do limitu akumulatora bez efektu |
| Ładunek | całka prądu IS wentylatora ≥ 10 % pojemności akumulatora (konfiguracja) | **Działa dla każdej chemii** — LiFePO4 trzyma ~13 V prawie do rozładowania, więc samo napięcie go nie chroni |
| Napięcie | < 12,0 V (ołowiowy/AGM) albo < 12,8 V (LiFePO4) przy pracującym wentylatorze, przez 10 s | Słaby akumulator kończy wcześniej |
| Czas | 15 min od zatrzymania silnika | Zabezpieczenie przy błędnej konfiguracji lub pomiarze |

Nie startuje po zgaszeniu przez wywrotkę (ECU-SAF-005). Kierowca jej nie przerywa (decyzja Pawła, ryzyko zaakceptowane). Przyczyna zakończenia — zdarzenie w logu.

**Konfiguracja akumulatora** (konfiguracja użytkownika, DTC-SYS-03b): typ (ołowiowy/AGM albo LiFePO4) i pojemność. **Wartość domyślna: ołowiowy, 4 Ah** — zachowawczo, do zmiany na dane akumulatora Bety.

**Profile map (ECU-IGN-039):** 3 profile, wybór z HMI w dowolnej chwili. Przejście: każda wartość wyjściowa (wyprzedzenie po korektach) liczona z obu profili i mieszana liniowo przez 0,5 s; ograniczenie ECU-IGN-015 po zmieszaniu. **Ponowny wybór w trakcie przejścia jest zapamiętywany (obowiązuje ostatni) i wykonywany po zakończeniu bieżącego przejścia** — w RAM są dwa miejsca na mapy (D.3), trzeci profil nie zmieści się w trakcie mieszania (zmiana 27.11.2026; wcześniej: nowe przejście od bieżącej wartości). Zmiana profilu przy otwartej sesji strojenia lub transakcji zapisu map — **odrzucona z komunikatem na HMI** (K.6); przy usterce S25FL128L — odrzucona, aktywny profil działa dalej. Wybrany profil w konfiguracji; numer stale na ekranie głównym HMI.

**Światła (ECU-AUX-004, decyzje Pawła 16.11.2026):**

| Zdarzenie | Postojowe | Mijania / drogowe |
|---|---|---|
| Uruchomienie silnika po uśpieniu | włączone | wyłączone do wyboru w HMI |
| Wybór w HMI | — | wyłączone / mijania / drogowe |
| Zgaśnięcie silnika z dowolnej przyczyny | włączone | wyłączone, stan zapamiętany |
| Ponowne uruchomienie bez uśpienia | włączone | stan sprzed zgaśnięcia |
| Uśpienie ECU albo 30 min po zgaśnięciu w stanie AWARIA | wyłączone | wyłączone, stan zapomniany |
| Utrata HMI | bez zmian | bez zmian |

Pobór postojowych po zgaśnięciu (do 30 min czuwania): LED ~0,2–0,4 A → ≤ 0,2 Ah.

**Tryb *LED z PWM* (ECU-AUX-005, decyzje Pawła 26.11.2026):** te same zdarzenia, ale stany są poziomami jasności jednej przedniej lampy. Kanał mijania zasila ją zawsze, gdy świeci przód; pozycyjne 15 %, mijania 60 %, drogowe 100 % (ustawiane w aplikacji), przejście 0,3 s. Tył na kanale postojowych, kanał drogowych wolny. PWM z timera (PA2); odczyt zwrotny (PA3) przez ADC wyzwalany tym samym timerem w środku fazy włączenia i wyłączenia — faza krótsza od czasu ustalenia sygnału (36 µs — filtr 3,9 µs na PA3, arkusz 5.3) jest pomijana, więc przy 0 % i 100 % diagnozowana jest tylko faza, która występuje. Progi i warunki diagnostyki — DTC-OUT-07 (decyzja Pawła 8.12.2026). Po uśpieniu i przy resecie tranzystor wyłączony, a lampa bez zasilania (kanał mijania wyłączony).

**Liczniki (ECU-LOG-010, ECU-LOG-008):** przebieg 0,1 km z impulsów koła i obwodu koła; motogodziny 0,1 h w stanie PRACA. Część poniżej kroku zapisu trzymana w rejestrach domeny podtrzymywanej, pełny krok zapisywany do S25FL128L w strukturze dziennika z wyrównywaniem zużycia. Bez kasowania.

**Zegar (ECU-LOG-011):** RTC ustawiany z aplikacji (USB) i z HMI. Flaga resetu domeny podtrzymywanej przy starcie = czas nieważny → znaczniki w logu oznaczone, HMI pokazuje kreski zamiast godziny do ponownego ustawienia.

---

## D. Struktura danych i map

*Do opracowania — poniżej rozstrzygnięte 25.11.2026 (O-021).*

### D.1 Warstwy danych i ich ochrona (O-021)

**Zasada: granica, która chroni przed błędną mapą, nie może być zmieniana tą samą drogą co mapa.**

| Warstwa | Zawartość | Zmiana | Błąd sumy kontrolnej |
|---|---|---|---|
| **Firmware** | Twarde ograniczenie 28°, δ_min 2°, progi rozrusznika (ECU-SAF-008, -010) | tylko aktualizacja firmware | blokada startu (DTC-SYS-02) |
| **Profil granic** (ECU-SAF-032) | **kalibracja koła: θ_el, długość wypustu, t_op** (z nich α_max, ECU-IGN-015); **najwyższe obroty ogranicznika**; **konfiguracja sprzętowa**: typ czujnika wału, wariant A/B/C; **od 2.01.2027 część „ta sztuka ECU”**: numer seryjny, zero i czułość czujnika przechyłu, położenie „prosto” (G.3) | **tylko w trybie kalibracji** (D.2) | **blokada startu** (DTC-SYS-03c); brak samego zapisu „prosto” — tylko ostrzeżenie (DTC-SEN-09) |
| **Mapy** — 3 profile (ECU-IGN-039) | zapłon, korekty, ogranicznik (nie wyżej niż granica), progi wentylatora | aplikacja — strojenie; aktywacja wg ECU-SAF-011 | blokada startu (DTC-SYS-03a) |
| **Konfiguracja użytkownika** | koło, jednostki, akumulator, wybrany profil, czujnik biegu i położenia biegów (G.4) | aplikacja, HMI | wartości domyślne (DTC-SYS-03b) |

**Mapy sprawdzane względem granic dwa razy:** przy zapisie (odrzucenie z przyczyną) i przy użyciu (obcięcie + zdarzenie). **Obwiednia wyprzedzenia od obrotów — odrzucona** (decyzja Pawła 25.11.2026): pomyłka w mapie mieszcząca się poniżej α_max nie jest wykrywana — ryzyko zaakceptowane (`otwarte.md` rozdz. 9).

**Wariant obsadzenia czytany z płytki (ECU-SAF-033):** rezystor kodujący wariant A/B/C, obsadzany razem ze stopniem zapłonu, czytany przez ADC (PB2) przy każdym starcie. **Okna (arkusz 4.4, `scripts/pomiary_wewn.py`):** A 850–1250, B 1850–2250, C 2900–3300 kodów (12 bitów, stosunek do VREF+); najgorszy przypadek wartości: A 987–1056, B 2003–2093, C 3040–3109; każda inna wartość — w tym 0 i 4095 (brak rezystora) — blokada startu. Konfiguracja sprzętowa z profilu granic niezgodna z płytką → **blokada startu** (DTC-SYS-18). Powód: wariant B/C ustawiony na płytce A wysłałby do sterowania bramki tyrystora przebieg ładowania cewki TCI — tyrystor odpaliłby na jego początku, czyli w za wczesnym kącie.

### D.2 Tryb kalibracji i tryb stanowiskowy — fizyczne zezwolenie (O-021)

**Wejście:** wał nieruchomy, **kill switch i START wciśnięte jednocześnie przez 3 s**, potem **potwierdzenie w aplikacji w ciągu 30 s** (decyzja Pawła 27.11.2026, K.3); później gest jest nieważny. Rozrusznik przy wciśniętym kill switchu i tak jest zablokowany (ECU-SAF-019), więc gest jest bezpieczny i wymaga obecności przy motocyklu. Tryb trwa do uśpienia ECU albo wyjścia z aplikacji; **na HMI stały napis „TRYB KALIBRACJI”**.

W trybie dozwolone: zmiana profilu granic, w tym nauka położenia „prosto” (G.3) — tylko przy nieruchomym wale — oraz **aktywacja map przy pracującym silniku na hamowni** — „tryb stanowiskowy” z ECU-SAF-011, z limitami szybkości zmian z B.5.3. **Testy negatywne:** sam kill switch 3 s — brak wejścia; gest przy obracającym się wale — brak wejścia; zmiana θ_el zwykłą drogą strojenia — odrzucona.

### D.3 Atomowa aktywacja zestawu map (ECU-SAF-034)

- **Dwa bufory:** aktywny i roboczy. Aktywacja = sprawdzenie kompletnego zestawu (suma kontrolna, zgodność z profilem granic) i **jedna atomowa zamiana wskaźnika**.
- **Jeden właściciel wersji na zdarzenie zapłonu:** przerwanie początku wypustu odczytuje wskaźnik zestawu (i przy przejściu między profilami — oba wskaźniki ze współczynnikiem mieszania) **raz, na początku**, i liczy z tej kopii całe zdarzenie, łącznie z ograniczeniami. Zamiana w trakcie nie zmienia już liczonej iskry.
- **B/C (TCI):** wskaźnik pobierany przy decyzji o początku ładowania cewki; koniec ładowania i iskra z tej samej wersji — zmiana mapy nie rozdzieli decyzji o początku i końcu ładowania.
- MVP-A: aktywacja przy rozbrojonym silniku (ECU-SAF-011) albo w trybie stanowiskowym (D.2).

**Granica z budżetu wykonalności (O-067, decyzja Pawła 26.11.2026):** **profil map ≤ 8 KB** — MVP-A 0,34 KB, B/C ~6,3 KB przy siatkach 32 × 20 (`scripts/bilans_map.py`). **W RAM dwa miejsca na mapy: profil aktywny i „następny”** (2 × 8 KB = 16 KB w bilansie RAM, SYS-RES-001; decyzja Pawła 27.11.2026). „Następny” jest wspólny dla dwóch zastosowań, które nigdy nie występują jednocześnie: **zmiana profilu z HMI** — profil wczytywany z S25FL128L (~2 ms przy 8 KB i SPI 42,5 MHz, sprawdzenie CRC), potem przejście 0,5 s (ECU-IGN-039) z obu miejsc i zamiana ról; **zapis z aplikacji** — strojenie i transakcje (K.5), aktywacja zamianą wskaźnika. Konsekwencje — C.3: zmiana profilu w trakcie strojenia lub zapisu odrzucana, ponowny wybór w trakcie przejścia wykonywany po jego końcu. **Powód zmiany:** do 27.11.2026 w RAM były 3 profile i bufor zapisu (32 KB); po dopisaniu buforów XCP (O-043) i poprawieniu błędnej pozycji stosów systemu czasu rzeczywistego (FreeRTOS-MPU wymagany przez ECU-SAF-023: 5–9 KB, w budżecie było 0–4 KB) RAM wynosił 59–72 KB przy granicy 64 KB. Teraz 43–56 KB (`scripts/budzet_wykonalnosci.py`). Przydział 16 kB na kopię profilu w S25FL128L zostaje.

Zakres pozostały w D: wymiarowość map, interpolacja, organizacja pamięci flash z uwzględnieniem zużycia komórek.

Zakres: wymiarowość map, interpolacja, parametry konfiguracyjne, profile per model motocykla (L10), organizacja pamięci flash z uwzględnieniem zużycia komórek.

---

### D.4 Tryb deweloperski — pełny dostęp (ECU-SAF-035, APP-DEV-001, 27.11.2026)

**Zakres (decyzja Pawła):** odczyt i zapis dowolnych zmiennych, flag i rejestrów procesora ECU, a przez ECU (CAN) także HMI; surowe sygnały i ślad zdarzeń z wysoką częstotliwością; monitor i nadawanie ramek CAN przez USB; testy wyjść; wstrzykiwanie usterek; pełna konfiguracja.

**Warunki (ECU-SAF-035, decyzje Pawła 27.11.2026):** hasło dewelopera wpisywane w aplikacji i sprawdzane przez ECU metodą wyzwanie–odpowiedź (ECU trzyma tylko skrót hasła; hasło nie płynie jawnie, odpowiedź z innej sesji nie działa); **czerwona ramka dookoła ekranu HMI z napisem „DEV MODE”** rysowana przez HMI nad każdym ekranem przez cały czas trwania trybu; wyjście z trybu przy uśpieniu, a każda nowa sesja USB odblokowuje tryb ponownie wyzwaniem–odpowiedzią (K.2); zapisy nie są rejestrowane w czarnej skrzynce. Obsługa zapisów działa w trybie uprzywilejowanym, z pominięciem ochrony MPU rejestrów zapłonu, ale **blokady sprzętowe zostają**: iskra wymaga kill switcha w RUN (bramka AND, komparator, ENDRV), rozrusznik — wciśniętego START (klucz masy sterowany przyciskiem).

**Koszt:** wyzwanie–odpowiedź (funkcja skrótu) i obsługa trybu ~4–10 KB pamięci programu — w budżecie (`scripts/budzet_wykonalnosci.py`); przekazywanie CAN przez USB do ~3700 ramek/s mieści się w łączu USB i w obciążeniu procesora.

## E. Diagnostyka

### E.1 Diody serwisowe sterowane przez procesor (ECU-DIA-006, 2.12.2026)

**HMI** (arkusz H8, `produkt.md` 8.5): procesor steruje czterema diodami, stan wysoki świeci; wszystkie świecą 0,5 s po starcie. Wzory przyjęte przez Pawła 1.01.2027:

| Dioda HMI | Wzór | Znaczenie |
|---|---|---|
| RUN (PC11) | 5 Hz / 1 Hz / zgaszona | bootloader / program działa / program nie działa albo HMI śpi |
| GFX (PD2) | świeci / 1 Hz / zgaszona | układ graficzny i panel odpowiedziały / odpowiedział tylko układ graficzny / układ graficzny nie odpowiada |
| CAN (PD6) | 5 Hz / zgaszona | zmienia stan co 100 ms, jeśli w tym czasie przyszła ramka z ECU / cisza na CAN |
| ERR (PB5) | świeci / zgaszona | aktywna usterka HMI (DTC-HMI-xx) / brak usterek HMI |

**ECU:**

Diody sprzętowe i rozmieszczenie — `produkt.md` 3.5. **Każdy wzór zmienia stan co ≤ 1 s** — dioda RUN zamrożona (ciągle świecąca albo ciągle zgaszona przy świecącej 3V3) dłużej niż 2 s oznacza zawieszony program; watchdog PMIC w tym czasie gasi ENDRV i resetuje procesor.

| Dioda | Wzór | Znaczenie |
|---|---|---|
| RUN, ERR, IGN | wszystkie świecą 0,5 s po starcie | test diod (A.4), bez wstrzymywania startu |
| RUN (PA9) | zgaszona | procesor nie pracuje: brak 3,3 V, reset, program nie wystartował |
| | 5 Hz | bootloader: aktualizacja albo brak poprawnego programu (DTC-SYS-02) |
| | 1 Hz, wypełnienie 50 % | GOTOWOŚĆ, ZATRZYMYWANIE — silnik stoi |
| | świeci, gaśnie na 100 ms co 1 s | ROZRUCH, PRACA |
| | 2 krótkie mignięcia co 1 s | AWARIA |
| ERR (PA15) | zgaszona | brak aktywnych usterek K1–K4; usterki historyczne pokazuje HMI (ikona i menu, E.2.5) i aplikacja |
| | 1 Hz | aktywna co najmniej jedna usterka K1–K3 |
| | świeci | aktywna K4 (zatrzask) — pierwszeństwo przed K1–K3 |
| IGN (PB10) | zgaszona | brak zboczy z czujnika wału (wał stoi albo przerwa toru VR) |
| | 4 Hz | zbocza są, impulsy bramki wstrzymane: brak synchronizacji, obroty wsteczne, kill odczytany z drabinki, zatrzask K4 |
| | świeci | synchronizacja i impulsy bramki wysyłane; pojedyncze iskry pominięte przez ogranicznik obrotów nie zmieniają wzoru |

**IGN pokazuje polecenie procesora, nie iskrę** — iskrę blokują jeszcze sprzętowo ENDRV, KILL1 i KILL2 (diody sprzętowe).

### E.2 Kod usterki od wykrycia do skasowania (decyzje Pawła 27.12.2026, ECU-DIA-007…009, HMI-UI-017)

Lista kodów i klas — B.2 i B.1; wygląd na HMI — B.3.4; zatrzask K4 — B.4; zapis z ramką danych — F.4; nadzór HMI — I.2 (DTC-COM-01, DTC-COM-05). Tu: kiedy kod się pojawia, kiedy ustępuje i co po nim zostaje.

#### E.2.1 Stany kodu

| Stan | Kiedy | Kierowca widzi | Bajt stanu UDS |
|---|---|---|---|
| **Aktywny** | warunek z B.2 trwał przez czas potwierdzenia | poziom P1–P3 (B.3.4) | bity 0, 3, 7 = 1 |
| **Trzymany** | trzecie wystąpienie w jednej pracy silnika (E.2.2) | jak aktywny | jak aktywny, gdy usterka trwa; po jej ustąpieniu bit 0 = 0, bity 3 i 7 = 1 |
| **Historyczny** | usterka ustąpiła | **mała ikona wykrzyknika**, szczegóły w menu (E.2.5) | bit 3 = 1, bity 0 i 7 = 0 |
| **Skasowany** | polecenie z aplikacji przy zatrzymanym wale (K.4) | nic | 0x50 (bity 4 i 6 = 1: jeszcze niesprawdzony) |

**Bajt stanu ma 8 bitów jak w ISO 14229-1** (od 30.12.2026, ECU-DIA-010): 0 — usterka teraz trwa, 1 — wystąpiła w tym cyklu, 2 — wystąpiła w tym albo poprzednim cyklu, 3 — potwierdzona, zapisana, 4 — niesprawdzona od skasowania, 5 — wystąpiła od skasowania, 6 — niesprawdzona w tym cyklu, 7 — kierowca widzi ostrzeżenie. Cykl = od wybudzenia ECU do uśpienia. Kod K0 nie ustawia bitów 3 i 7, bo jest tylko licznikiem.

Kod historyczny nie znika sam — zostaje do skasowania w aplikacji. **Praca silnika** = od wejścia w PRACĘ do zatrzymania wału (≥ 2 s bez zbocza, ECU-SAF-029).

#### E.2.2 Kiedy usterka ustępuje

| Klasa | Ustąpienie | Gdy usterka wraca |
|---|---|---|
| **K0** | od razu | tylko licznik |
| **K1, K2** | **2 s bez przerwy poprawnego odczytu** | **trzecie wystąpienie tego samego kodu w jednej pracy silnika → trzymany do zatrzymania wału**: ostrzeżenie i wartość zastępcza zostają |
| **K3** | **5 s bez przerwy bez usterki**; limit obrotów wraca narastająco przez 3 s (B.3.3). **DTC-IGN-06 — dopiero po zatrzymaniu wału** | ograniczenie wraca, bez trzymania |
| **K4** | odblokowanie wg B.4 | — |

**Po co trzymanie:** luźna wtyczka na wybojach daje błąd kilka razy na minutę. Bez trzymania temperatura cieczy przeskakiwałaby między pomiarem a wartością zastępczą, a wentylator włączałby się i wyłączał. Pojedyncze zakłócenie nie psuje jazdy: po 2 s wszystko wraca.

**Trzymanie nie wyłącza funkcji.** Funkcja wyłączona przez usterkę K1 wraca razem z poprawnym odczytem — wykrywanie wywrotki (DTC-SEN-09), przyciski HMI (DTC-HMI-01, -02) — zostaje tylko ostrzeżenie. Wyjątek: niewiarygodny czujnik temperatury ECU (DTC-SYS-16) przez cały czas trzymania nie bierze udziału w gaszeniu silnika (ECU-SAF-020).

**Własny warunek ustąpienia, bez trzymania** — kody, które opisują stan, a nie złe połączenie:

| Kod | Ustąpienie | Dlaczego nie trzymać |
|---|---|---|
| DTC-ENG-01 przegrzanie silnika | < 95 °C (ECU-DIA-005) | temperatura w wolnym terenie kilka razy przechodzi przez próg; trzymane ostrzeżenie kłamałoby przy ostudzonym silniku |
| DTC-PWR-05 brak ładowania | ≥ 11,5 V przez 2 s przy > 2000 obr/min | jw. — napięcie |
| DTC-PWR-06 napięcie krytyczne | ≥ 9,5 V przez 2 s | jw. |
| DTC-PWR-07 przepięcie | < 15,5 V (B.2.4) | jw.; wentylator jako obciążenie ma się wyłączyć |
| DTC-SYS-13, DTC-SYS-14 temperatura ECU | < 80 °C, < 90 °C przez 5 s | światła i aux mają wrócić po ostygnięciu |
| DTC-SEN-06 prędkość koła | impulsy przez 2 s | koło stoi także przy buksowaniu w miejscu — prędkość ma wrócić po ruszeniu |
| DTC-SAF-07 kill przy rozruchu | puszczenie przycisku | zwykła pomyłka kierowcy |
| DTC-SEN-09, gdy brakuje zapisu „prosto” | zapisanie kroków 1 i 2 z G.3 | to brak danych, nie złe połączenie |
| DTC-OUT-01…03, -06 zwarcie wyjścia | wg C.3, przy następnym włączeniu kanału | kanał i tak jest wyłączony |
| Sprawdzane przy zdarzeniu: DTC-IGN-10, DTC-SAF-06, DTC-SYS-03b, -10, -12, DTC-HMI-04, -07, DTC-COM-04 | następne poprawne sprawdzenie | — |
| DTC-SYS-19 ogniwo podtrzymania | po 3 wybudzeniach z napięciem ≥ 90 % odniesienia (B.4, ECU-PWR-014) | jedno dobre sprawdzenie nie dowodzi sprawnego ogniwa |

#### E.2.3 Tryb zastępczy zapłonu (DTC-IGN-06, DTC-IGN-07, ECU-IGN-024)

Iskra na końcu wypustu (GMP) od razu, limit **5000 obr/min** osiągany w 3 s (B.3.3). **Włącza go tylko iskra za wczesna albo inna niż zlecona** — spóźnione są liczone, bez reakcji. Próg 2°: C.1.9. Powrót zależy od przyczyny:

| Przyczyna | Powrót |
|---|---|
| **DTC-IGN-07** — 3 iskry w 100 obrotach wcześniejsze o > 2° | **5 s bez przekroczenia**. ECU dalej liczy iskrę z mapy i porównuje ją z rzeczywistym ruchem wału, choć jej nie używa. Potem kąt wraca do mapy przez 0,5 s (jak zmiana profilu, C.3; decyzja Pawła 29.12.2026), a limit narasta 3 s |
| **DTC-IGN-06** — iskra inna niż zlecona: dowód usterki ECU | **dopiero po zatrzymaniu wału**; po rozruchu praca normalna, a pierwsze kolejne zdarzenie włącza tryb od nowa |

#### E.2.4 Usterki skutkowe i chwile bez diagnostyki (ECU-DIA-008)

**Zapisywane są wszystkie kody, także skutkowe (decyzja Pawła 27.12.2026)**, w kolejności wystąpienia. Przykład: brak zasilania czujników daje DTC-PWR-08a i kody każdego czujnika z wiązki — widać od razu, że najpierw sprawdza się zasilanie. Gdy usterka gasi silnik, komunikat wskazuje przyczynę źródłową (B.2, DTC-PWR-08b przed DTC-IGN-01).

**Wyjątek — pomiar bez wartości:** przy DTC-SYS-17 (niezgodność odniesień ADC) DTC-IGN-09, -10 i DTC-SAF-08 są wstrzymane, bo wynik pomiaru nic nie znaczy (decyzja z 9.11.2026, bez zmian).

**Diagnostyka wstrzymana:** czujniki — do wejścia w GOTOWOŚĆ (A.4); **DTC-PWR-06 — przy pracującym rozruszniku i 2 s po nim**, bo zapad poniżej 9 V przy zimnym rozruchu jest normalny, a rozrusznik może kręcić 5 s; DTC-COM-01 i -05 — podczas aktualizacji HMI (I.2); DTC-IGN-01, -02, -08 i -09 — gdy kill jest w STOP albo ENDRV zdjęty (C.1.6): iskra jest wtedy i tak zablokowana, a kondensator pusty; DTC-OUT-07 — wg B.2.2; DTC-HMI-09 — przy pracującym rozruszniku i 2 s po nim oraz poniżej 7,0 V na HMI (J.3).

#### E.2.5 Co widzi kierowca (HMI-UI-017)

- **Ikona wykrzyknika (decyzja Pawła):** gdy usterka K1–K3 wystąpiła i sama ustąpiła, na ekranie zostaje mała ikona. Jest inna niż symbol usterki, która trwa. Widać ją także po wyłączeniu i włączeniu ECU.
- **Ikona gaśnie** po otwarciu historii w menu albo po skasowaniu kodów w aplikacji; nowe zdarzenie zapala ją znowu.
- **Bez ikony:** K0 (tylko dziennik), K4 (kierowca potwierdził przyczynę przy odblokowaniu), DTC-SAF-07.
- **Menu → historia usterek:** kod UDS i opis po polsku (E.3.3), liczba wystąpień, data i godzina ostatniego („czas niepewny” po utracie zegara) i dane zamrożone z chwili wykrycia: obroty, temperatury, napięcie, prędkość (F.4). Najnowsze u góry, także kody K4.
- Kasowanie — tylko w aplikacji.
- Ikona i symbol usterki mają **stałe miejsce**, nad układem użytkownika — nie da się ich zasłonić ani usunąć (decyzja Pawła 29.12.2026, HMI-UI-012).

#### E.2.6 Zapis (ECU-DIA-001, ECU-LOG-013)

**Tabela kodów** — 16 B na kod UDS: kod (3 B), bajt stanu, znacznik „obejrzany”, licznik wystąpień, czas pierwszego i ostatniego, numer ostatniego rekordu dziennika (dane zamrożone). 117 kodów, miejsce na 128. W RAM ok. 2 KB; w S25FL128L dwie kopie (H.3), zapis przy zatrzymaniu silnika i po skasowaniu. Po nagłej utracie zasilania odtwarzana przy starcie z rekordów dziennika.

**Ochrona dziennika przed zalaniem:** pełny rekord dla **pierwszych 3 wystąpień** kodu w jednej pracy silnika i dla jego ustąpień, dalej tylko licznik; przy zatrzymaniu silnika jeden rekord z sumą. Najwyżej 7 rekordów na kod, więc migający błąd wypełniłby dziennik dopiero po ok. 580 jazdach (`scripts/bilans_logu.py`). Zdarzenia, które nie są usterkami (kill switch, wywrotka, wybudzenie) — zawsze pełny rekord.

#### E.2.7 Aplikacja (APP-DIA-001)

Przy każdym kodzie UDS (E.3): opis po polsku, w szczegółach angielska nazwa z normy, co oznacza, jak wpływa na silnik, **co sprawdzić po kolei**, liczba wystąpień i dane zamrożone. Przykład dla P0115-15 (DTC-SEN-01): *wtyczka czujnika na głowicy → przewód → czujnik (rezystancja wg tabeli)*. Raport do pliku: kody, dane zamrożone, wersje firmware, przebieg i motogodziny.

#### E.2.8 Test wyjść (decyzja Pawła, ECU-DIA-009)

Zwykły użytkownik włącza z aplikacji **wentylator, światła i aux** i sprawdza odbiornik oraz wiązkę. Rozrusznik, zapłon, pompa paliwa i wtrysk — tylko tryb deweloperski (D.4).

| | |
|---|---|
| Warunki | GOTOWOŚĆ i wał zatrzymany (≥ 2 s bez zbocza); jeden kanał naraz |
| Czas | **najwyżej 10 s na jedno polecenie**, odmierza ECU |
| Koniec wcześniej | „stop” w aplikacji, wyjęcie kabla USB, naciśnięcie START, pierwsze zbocze z czujnika wału |
| Potem | kanał wraca do zwykłego sterowania; test tylko włącza, nie wyłącza tego, co już pracuje |
| Wynik | zmierzony prąd i ocena wg progów C.3: działa / przerwa / zwarcie |
| Wentylator | przed włączeniem ostrzeżenie „Wentylator ruszy. Odsuń ręce.” z potwierdzeniem |

### E.3 Kody usterek według UDS (decyzja Pawła 30.12.2026, ECU-DIA-010)

**Decyzja Pawła:** na ekranie i w aplikacji widać **kod UDS i polski opis**, np. „P0335-31 Czujnik wału: brak sygnału”. Angielska nazwa z normy — tylko w aplikacji, w szczegółach kodu. **Protokołu UDS w projekcie nie ma:** kody czyta ekran i nasza aplikacja (K.1); można go dodać później samym firmware.

#### E.3.1 Z czego składa się kod

- **3 bajty** (ISO 14229-1): numer części albo obwodu i **typ usterki** (Failure Type Byte). P0335-31 = 0x033531. Litera: P — silnik i ECU, C — podwozie, B — nadwozie i ekran, U — komunikacja.
- **Numer z normy** (SAE J2012: P0, P2, U0) tylko wtedy, gdy jego nazwa odpowiada usterce. Pozostałe mają **numer producenta** (P1, B1, C1): P12 wtrysk, P13 zapłon i kill switch, P16 ECU i aux, B10 ekran, B11 światła, C10 przechył.
- **Numer własny DTC-…** zostaje w dokumentach. To on ma klasę, progi i reakcję (B.2). Jeden numer własny może mieć kilka kodów UDS, bo UDS rozdziela np. przerwę i zwarcie.
- **Trzecie wystąpienie w jednej pracy silnika** (E.2.2) liczy się dla numeru własnego: luźna wtyczka może dawać na przemian przerwę i zwarcie.
- **Bajt stanu** — jak w UDS, tabela w E.2.1.

#### E.3.2 Typy usterek

| Typ | Nazwa w normie | Opis po polsku |
|---|---|---|
| **11** | Circuit Short To Ground | zwarcie do masy |
| **12** | Circuit Short To Battery | zwarcie do plusa |
| **13** | Circuit Open | przerwa w obwodzie |
| **14** | Circuit Short To Ground or Open | zwarcie do masy albo przerwa |
| **15** | Circuit Short To Battery or Open | zwarcie do plusa albo przerwa |
| **16** | Circuit Voltage Below Threshold | napięcie za niskie |
| **17** | Circuit Voltage Above Threshold | napięcie za wysokie |
| **19** | Circuit Current Above Threshold | prąd za duży |
| **1C** | Circuit Voltage Out of Range | napięcie poza zakresem |
| **1F** | Circuit Intermittent | chwilowy zanik |
| **29** | Signal Invalid | sygnał nieprawidłowy |
| **2A** | Signal Stuck In Range | sygnał się nie zmienia |
| **2F** | Signal Erratic | sygnał niestabilny |
| **31** | No Signal | brak sygnału |
| **41** | General Checksum Failure | błędna suma kontrolna |
| **42** | General Memory Failure | błąd pamięci |
| **44** | Data Memory Failure | błąd pamięci danych |
| **45** | Program Memory Failure | błąd pamięci programu |
| **47** | Watchdog / Safety µC Failure | reset watchdoga |
| **48** | Supervision Software Failure | błąd programu |
| **4B** | Over Temperature | przegrzanie |
| **55** | Not Configured | brak konfiguracji |
| **56** | Invalid / Incompatible Configuration | konfiguracja niezgodna |
| **57** | Invalid / Incompatible Software Component | wersja programu niezgodna |
| **61** | Signal Calculation Failure | błąd obliczenia |
| **62** | Signal Compare Failure | sygnały się nie zgadzają |
| **64** | Signal Plausibility Failure | sygnał niewiarygodny |
| **68** | Event Information | — (opis zdarzenia) |
| **73** | Actuator Stuck Closed | zablokowany w stanie załączonym |
| **78** | Alignment or Adjustment Incorrect | złe ustawienie |
| **82** | Alive / Sequence Counter Incorrect / Not Updated | zły licznik ramek |
| **83** | Value of Signal Protection Calculation Incorrect | zła suma kontrolna ramki |
| **87** | Missing Message | brak komunikatów |
| **88** | Bus Off | magistrala wyłączona |
| **8F** | Erratic | powtarzające się błędy |
| **92** | Performance or Incorrect Operation | nie działa prawidłowo |
| **93** | No Operation | nie działa |
| **94** | Unexpected Operation | działa niezgodnie z poleceniem |
| **96** | Component Internal Failure | uszkodzony element |
| **98** | Component or System Over Temperature | temperatura za wysoka |

**Czujnik temperatury i czujnik na dzielniku zachowują się odwrotnie:** przerwa przewodu NTC wypycha napięcie do góry (typ 15), a przerwa przewodu czujnika biegu albo przepustnicy ściąga je do zera przez dzielnik 47 k / 10 k (typ 14, arkusz 4.2). ECU nie odróżni przerwy od zwarcia, jeśli obie dają ten sam odczyt — dlatego typ mówi „albo”.

#### E.3.3 Tabela kodów

| Numer własny | Kod UDS | Opis na ekranie i w aplikacji | Nazwa w normie SAE J2012 |
|---|---|---|---|
| **Czujniki i silnik** | | | |
| DTC-SEN-01 | **P0115-15** | Czujnik temperatury cieczy: zwarcie do plusa albo przerwa | Engine Coolant Temperature Circuit |
| DTC-SEN-02 | **P0115-11** | Czujnik temperatury cieczy: zwarcie do masy | Engine Coolant Temperature Circuit |
| DTC-SEN-03 | **P0110-15** | Czujnik temperatury powietrza: zwarcie do plusa albo przerwa | Intake Air Temperature Sensor 1 Circuit |
| DTC-SEN-03 | **P0110-11** | Czujnik temperatury powietrza: zwarcie do masy | Intake Air Temperature Sensor 1 Circuit |
| DTC-SEN-04 [B/C] | **P0120-14** | Czujnik przepustnicy: zwarcie do masy albo przerwa | Throttle/Pedal Position Sensor/Switch "A" Circuit |
| DTC-SEN-04 [B/C] | **P0120-12** | Czujnik przepustnicy: zwarcie do plusa | Throttle/Pedal Position Sensor/Switch "A" Circuit |
| DTC-SEN-05 | **P0560-1C** | Pomiar napięcia akumulatora: napięcie poza zakresem | System Voltage |
| DTC-SEN-06 | **P0500-31** | Czujnik prędkości koła: brak sygnału | Vehicle Speed Sensor "A" |
| DTC-SEN-07 | **P0914-14** | Czujnik biegu: zwarcie do masy albo przerwa | Gear Shift Position Circuit |
| DTC-SEN-07 | **P0914-12** | Czujnik biegu: zwarcie do plusa | Gear Shift Position Circuit |
| DTC-SEN-07 | **P0914-78** | Czujnik biegu: złe ustawienie | Gear Shift Position Circuit |
| DTC-SEN-08 | **P2226-31** | Czujnik ciśnienia powietrza: brak sygnału | Barometric Pressure Circuit |
| DTC-SEN-08 | **P2226-96** | Czujnik ciśnienia powietrza: uszkodzony element | Barometric Pressure Circuit |
| DTC-SEN-09 | **C1001-31** | Czujnik przechyłu: brak sygnału | numer producenta |
| DTC-SEN-09 | **C1001-55** | Czujnik przechyłu: brak konfiguracji | numer producenta |
| DTC-ENG-01 | **P0217-98** | Ciecz chłodząca: temperatura za wysoka | Engine Coolant Over Temperature Condition |
| **Zapłon** | | | |
| DTC-IGN-01 | **P0335-31** | Czujnik wału: brak sygnału | Crankshaft Position Sensor "A" Circuit |
| DTC-IGN-02 | **P0335-62** | Czujnik wału i uzwojenie: sygnały się nie zgadzają | Crankshaft Position Sensor "A" Circuit |
| DTC-IGN-03 | **P0335-64** | Czujnik wału: sygnał niewiarygodny | Crankshaft Position Sensor "A" Circuit |
| DTC-IGN-03a | **P0335-2F** | Czujnik wału: sygnał niestabilny | Crankshaft Position Sensor "A" Circuit |
| DTC-IGN-06 | **P1305-94** | Wyzwolenie iskry: działa niezgodnie z poleceniem | numer producenta |
| DTC-IGN-07 | **P1305-61** | Moment iskry: błąd obliczenia | numer producenta |
| DTC-IGN-08 | **P1301-31** | Uzwojenie wzbudzające: brak sygnału | numer producenta |
| DTC-IGN-09 | **P1302-16** | Pomiar kondensatora zapłonowego: napięcie za niskie | numer producenta |
| DTC-IGN-10 | **P1302-17** | Kondensator zapłonowy po zgaszeniu: napięcie za wysokie | numer producenta |
| DTC-IGN-11 | **P1306-68** | Wał cofnął się przy rozruchu | numer producenta |
| DTC-IGN-12 | **P1303-17** | Ogranicznik ładowania zapłonu: napięcie za wysokie | numer producenta |
| DTC-IGN-13 | **P1301-19** | Uzwojenie wzbudzające: prąd za duży | numer producenta |
| DTC-IGN-14 | **P1304-93** | Tyrystor zapłonowy: nie działa | numer producenta |
| DTC-IGN-14 | **P0351-13** | Cewka zapłonowa: przerwa w obwodzie | Ignition Coil "A" Primary/Secondary Circuit |
| **Wtrysk [B/C]** | | | |
| DTC-INJ-01 [B/C] | **P0201-11** | Wtryskiwacz 1: zwarcie do masy | Injector Circuit/Open - Cylinder 1 |
| DTC-INJ-01 [B/C] | **P1201-11** | Wtryskiwacz 2: zwarcie do masy | numer producenta |
| DTC-INJ-02 [B/C] | **P0201-13** | Wtryskiwacz 1: przerwa w obwodzie | Injector Circuit/Open - Cylinder 1 |
| DTC-INJ-02 [B/C] | **P1201-13** | Wtryskiwacz 2: przerwa w obwodzie | numer producenta |
| DTC-INJ-03 [B/C] | **P062D-4B** | Sterownik wtryskiwaczy: przegrzanie | Fuel Injector Driver Circuit Performance ² |
| DTC-INJ-04 [B/C] | **P062D-55** | Sterownik wtryskiwaczy: brak konfiguracji | Fuel Injector Driver Circuit Performance ² |
| **Wyjścia mocy** | | | |
| DTC-OUT-01 [B/C] | **P0230-19** | Pompa paliwa: prąd za duży | Fuel Pump Primary Circuit |
| DTC-OUT-01 [B/C] | **P0230-12** | Pompa paliwa: zwarcie do plusa | Fuel Pump Primary Circuit |
| DTC-OUT-02 | **P0480-19** | Wentylator: prąd za duży | Fan 1 Control Circuit |
| DTC-OUT-02 | **P0480-12** | Wentylator: zwarcie do plusa | Fan 1 Control Circuit |
| DTC-OUT-03 | **B1101-19** | Światła postojowe: prąd za duży | numer producenta |
| DTC-OUT-03 | **B1101-12** | Światła postojowe: zwarcie do plusa | numer producenta |
| DTC-OUT-03 | **B1102-19** | Światła mijania: prąd za duży | numer producenta |
| DTC-OUT-03 | **B1102-12** | Światła mijania: zwarcie do plusa | numer producenta |
| DTC-OUT-03 | **B1103-19** | Światła drogowe: prąd za duży | numer producenta |
| DTC-OUT-03 | **B1103-12** | Światła drogowe: zwarcie do plusa | numer producenta |
| DTC-OUT-04 | **P0615-12** | Obwód rozrusznika: zwarcie do plusa | Starter Relay Circuit ² |
| DTC-OUT-05 | **P0615-73** | Przekaźnik rozrusznika: zablokowany w stanie załączonym | Starter Relay Circuit ² |
| DTC-OUT-06 | **P1611-19** | Wyjście aux 1: prąd za duży | numer producenta |
| DTC-OUT-06 | **P1611-12** | Wyjście aux 1: zwarcie do plusa | numer producenta |
| DTC-OUT-06 | **P1612-19** | Wyjście aux 2: prąd za duży | numer producenta |
| DTC-OUT-06 | **P1612-12** | Wyjście aux 2: zwarcie do plusa | numer producenta |
| DTC-OUT-06 | **P1613-19** | Wyjście aux 3: prąd za duży | numer producenta |
| DTC-OUT-06 | **P1613-12** | Wyjście aux 3: zwarcie do plusa | numer producenta |
| DTC-OUT-07 | **B1104-14** | Linia jasności lampy LED: zwarcie do masy albo przerwa | numer producenta |
| DTC-OUT-07 | **B1104-12** | Linia jasności lampy LED: zwarcie do plusa | numer producenta |
| DTC-OUT-08 [B/C] | **P0230-13** | Pompa paliwa: przerwa w obwodzie | Fuel Pump Primary Circuit |
| DTC-OUT-08 | **P0480-13** | Wentylator: przerwa w obwodzie | Fan 1 Control Circuit |
| DTC-OUT-08 | **P0615-13** | Obwód rozrusznika: przerwa w obwodzie | Starter Relay Circuit ² |
| DTC-OUT-08 | **B1101-13** | Światła postojowe: przerwa w obwodzie | numer producenta |
| DTC-OUT-08 | **B1102-13** | Światła mijania: przerwa w obwodzie | numer producenta |
| DTC-OUT-08 | **B1103-13** | Światła drogowe: przerwa w obwodzie | numer producenta |
| DTC-OUT-08 | **P1611-13** | Wyjście aux 1: przerwa w obwodzie | numer producenta |
| DTC-OUT-08 | **P1612-13** | Wyjście aux 2: przerwa w obwodzie | numer producenta |
| DTC-OUT-08 | **P1613-13** | Wyjście aux 3: przerwa w obwodzie | numer producenta |
| **Ekran i komunikacja** | | | |
| DTC-COM-01 | **U0155-87** | Ekran: brak komunikatów | Lost Communication With Instrument Panel Cluster (IPC) Control Module |
| DTC-COM-02 | **U0423-82** | Ramka z ekranu: zły licznik ramek | Invalid Data Received From Instrument Panel Control Module |
| DTC-COM-02 | **U0423-83** | Ramka z ekranu: zła suma kontrolna ramki | Invalid Data Received From Instrument Panel Control Module |
| DTC-COM-02a | **U0423-8F** | Komunikacja z ekranem: powtarzające się błędy | Invalid Data Received From Instrument Panel Control Module |
| DTC-COM-03 | **U0073-88** | Sieć CAN: magistrala wyłączona | Control Module Communication Bus Off |
| DTC-COM-04 | **U0323-57** | Ekran: wersja programu niezgodna | Software Incompatibility with Instrument Panel Control Module ³ |
| DTC-COM-05 | **U0155-93** | Ekran mimo restartów: nie działa | Lost Communication With Instrument Panel Cluster (IPC) Control Module |
| DTC-HMI-01 | **B1001-1C** | Przyciski na kierownicy: napięcie poza zakresem | numer producenta |
| DTC-HMI-02 | **B1001-2A** | Przycisk na kierownicy: sygnał się nie zmienia | numer producenta |
| DTC-HMI-03 | **B1002-98** | Panel ekranu: temperatura za wysoka | numer producenta |
| DTC-HMI-04 | **B1003-56** | Układ ekranu: konfiguracja niezgodna | numer producenta |
| DTC-HMI-05 | **B1004-29** | Czujnik światła ekranu: sygnał nieprawidłowy | numer producenta |
| DTC-HMI-06 | **B1005-29** | Czujnik temperatury ekranu: sygnał nieprawidłowy | numer producenta |
| DTC-HMI-07 | **B1006-42** | Pamięć obrazów ekranu: błąd pamięci | numer producenta |
| DTC-HMI-08 | **B1007-93** | Układ graficzny ekranu: nie działa | numer producenta |
| DTC-HMI-09 | **B1008-93** | Podświetlenie ekranu: nie działa | numer producenta |
| **Zasilanie** | | | |
| DTC-PWR-05 | **P2503-16** | Ładowanie akumulatora: napięcie za niskie | Charging System Voltage Low ² |
| DTC-PWR-06 | **P0562-16** | Akumulator: napięcie za niskie | System Voltage Low |
| DTC-PWR-07 | **P0563-17** | Akumulator: napięcie za wysokie | System Voltage High |
| DTC-PWR-08a | **P0641-1C** | Zasilanie czujników 5 V: napięcie poza zakresem | Sensor Reference Voltage "A" Circuit/Open ² |
| DTC-PWR-08b | **P1601-1C** | Zasilanie ECU 5 V: napięcie poza zakresem | numer producenta |
| DTC-PWR-09 | **P1602-1C** | Zasilanie ECU 3,3 V: napięcie poza zakresem | numer producenta |
| DTC-PWR-10 | **P0641-93** | Zasilanie czujników 5 V: nie działa | Sensor Reference Voltage "A" Circuit/Open ² |
| **Bezpieczeństwo** | | | |
| DTC-SAF-01 | **P1310-15** | Kill switch: zwarcie do plusa albo przerwa | numer producenta |
| DTC-SAF-02 | **P0606-47** | Procesor ECU: reset watchdoga | ECM/PCM Processor |
| DTC-SAF-03 | **P0607-47** | Procesor ECU, trzeci raz: reset watchdoga | Control Module Performance |
| DTC-SAF-04 | **P0561-1F** | Zasilanie ECU: chwilowy zanik | System Voltage Unstable ² |
| DTC-SAF-05 | **C1001-68** | Wywrotka motocykla | numer producenta |
| DTC-SAF-06 | **P1311-93** | Odcięcie zapłonu, ścieżka 1: nie działa | numer producenta |
| DTC-SAF-06 | **P1312-93** | Odcięcie zapłonu, ścieżka 2: nie działa | numer producenta |
| DTC-SAF-07 | **P1310-11** | Kill switch: wciśnięty albo zwarcie do masy | numer producenta |
| DTC-SAF-08 | **P1310-62** | Kill switch: sygnały się nie zgadzają | numer producenta |
| **ECU** | | | |
| DTC-SYS-02 | **P0605-45** | Program ECU: błąd pamięci programu | Internal Control Module Read Only Memory (ROM) Error ² |
| DTC-SYS-03a | **P1621-41** | Mapy zapłonu i sterowania: błędna suma kontrolna | numer producenta |
| DTC-SYS-03b | **P1622-41** | Ustawienia użytkownika: błędna suma kontrolna | numer producenta |
| DTC-SYS-03c | **P1623-41** | Kalibracja i granice: błędna suma kontrolna | numer producenta |
| DTC-SYS-04 | **P0604-44** | Pamięć RAM ECU: błąd pamięci danych | Internal Control Module Random Access Memory (RAM) Error ² |
| DTC-SYS-05 | **P062F-93** | Pamięć zapisu ECU: nie działa | Internal Control Module EEPROM Error ² |
| DTC-SYS-06 | **P062F-42** | Pamięć zapisu ECU: błąd pamięci | Internal Control Module EEPROM Error ² |
| DTC-SYS-07 | **P062F-92** | Pamięć zapisu ECU zużyta: nie działa prawidłowo | Internal Control Module EEPROM Error ² |
| DTC-SYS-08 | **P1631-29** | Zegar ECU: sygnał nieprawidłowy | numer producenta |
| DTC-SYS-10 | **P1633-41** | Licznik motogodzin: błędna suma kontrolna | numer producenta |
| DTC-SYS-11 | **P060C-48** | Procesor ECU: błąd programu | Internal Control Module Main Processor Performance ² |
| DTC-SYS-12 | **P0603-44** | Pamięć podtrzymywana ECU: błąd pamięci danych | Internal Control Module Keep Alive Memory (KAM) Error ² |
| DTC-SYS-13 | **P1634-98** | Wnętrze ECU, próg 1: temperatura za wysoka | numer producenta |
| DTC-SYS-14 | **P1635-98** | Wnętrze ECU, próg 2: temperatura za wysoka | numer producenta |
| DTC-SYS-15 | **P0634-98** | Wnętrze ECU, próg 3: temperatura za wysoka | PCM/ECM/TCM Internal Temperature Too High ² |
| DTC-SYS-16 | **P0666-1C** | Czujnik temperatury ECU: napięcie poza zakresem | PCM/ECM/TCM Internal Temperature Sensor Circuit ² |
| DTC-SYS-16 | **P0666-62** | Czujnik temperatury ECU: sygnały się nie zgadzają | PCM/ECM/TCM Internal Temperature Sensor Circuit ² |
| DTC-SYS-17 | **P060B-62** | Pomiar napięć w ECU: sygnały się nie zgadzają | Internal Control Module A/D Processing Performance ² |
| DTC-SYS-18 | **P0610-56** | Wariant sprzętu ECU: konfiguracja niezgodna | Control Module Vehicle Options Error ² |
| DTC-SYS-19 | **P1632-16** | Bateria CR2032 w ECU: napięcie za niskie | numer producenta |

Bez znaku — nazwa z publicznej wersji SAE J2012:2002. **²** — nazwa z publicznych list kodów, wersji 2002 nie potwierdzono. **³** — nazwa z J2012:2002, numer do sprawdzenia. Bieżące wydanie J2012-DA jest płatne; sprawdzenie przed pierwszym wydaniem firmware (Z69).

**Wyjścia:** typ 19 — zwarcie albo przeciążenie, 12 — napięcie na wyłączonym wyjściu, 13 — przerwa obciążenia (progi C.3). Kod idzie za funkcją, nie za numerem kanału; numer kanału jest w danych zamrożonych.

---

## F. Czarna skrzynka

*Rozstrzygnięte 25.11.2026 (O-042, decyzje Pawła); bilans: `scripts/bilans_logu.py`.*

### F.1 Strumień danych

| Kanały | Bajty × Hz | B/s |
|---|---|---|
| Nagłówek ramki: znacznik czasu, licznik | 6 × 100 | 600 |
| Obroty, wyprzedzenie zadane, kąt iskry przechwycony | 6 × 100 | 600 |
| Napięcie kondensatora, szczyt wzbudzającego | 4 × 100 | 400 |
| Stany: maszyna stanów, synchronizacja, kill, START, flagi usterek | 6 × 100 | 600 |
| Akcelerometr 3 osie | 6 × 200 | 1200 |
| Temperatury cieczy i powietrza, akumulator, VDD5, VSOUT1 | 10 × 10 | 100 |
| Bieg, prędkość koła, ciśnienie, temperatura ECU | 8 × 10 | 80 |
| **Razem** | | **~3,5 kB/s** |

Kanały i częstotliwości — propozycja; po zmianie skrypt przelicza bilans.

### F.2 Pierścień ciągły (ECU-LOG-012)

Strumień zapisywany na bieżąco do pierścienia w S25FL128L — **ostatnie 8 min pracy silnika** (1,7 MB). Okno „przed zdarzeniem” jest więc w pamięci, zanim zdarzenie nastąpi; odcięcie akumulatora zabiera najwyżej dane z bufora stron w RAM (≤ 0,3 s), a przy wykryciu zaniku zasilania bufor jest dopisywany (ECU-LOG-007). Każdy sektor kasowany co ~8 min pracy — 100 000 cykli to ~13 000 h pracy silnika.

### F.3 Zdarzenia z oknem danych (ECU-LOG-006)

**16 slotów po 15 s (10 s przed, 5 s po); zawsze nadpisywane najstarsze** (decyzja Pawła).

| Wyzwalacz | Uwagi |
|---|---|
| **Przeciążenie > 8 g przez ≥ 10 ms** (wypadkowa z AIS2IH) | wartość wstępna — korekta po pomiarze drgań (SYS-ENV-006) |
| **Usterka K3 albo K4** | **oprócz wywrotki (DTC-SAF-05)** — wywrotka w terenie jest częsta, tylko gasi silnik (ECU-SAF-005) i trafia do dziennika (F.4). **Kod K3 — tylko przy pierwszym wystąpieniu w jednej pracy silnika** (decyzja Pawła 29.12.2026): wracająca usterka skasowałaby starsze nagrania; kolejne wystąpienia w dzienniku. K4 — zawsze |
| **Nieplanowana utrata zasilania albo reset w PRACY** | wykrywana przy następnym starcie znacznikiem „ECU pracuje” (B.4); okno = ostatnie 15 s pierścienia |

**Znacznik zdarzenia** zapisywany atomowo w chwili wyzwolenia (dwie kopie, numer kolejny, suma); po 5 s okno kopiowane z pierścienia do slotu. Przerwane kopiowanie dokańczane przy następnym starcie, dopóki pierścień nie nadpisał danych (8 min pracy). **Okno „po” nie powstaje, gdy zdarzenie odcina zasilanie** — ryzyko zaakceptowane (`otwarte.md` rozdz. 9); okno „przed” jest pełne do ≤ 0,3 s przed zanikiem.

### F.4 Dziennik usterek z ramką danych (ECU-LOG-013, decyzja Pawła)

**Każdy kod usterki i każde zdarzenie** (w tym wywrotka i kill switch) — rekord: czas z RTC z flagą ważności (ECU-LOG-011), kod, stan maszyny stanów, **wartość, która przekroczyła próg, i ten próg**, oraz ramka danych z chwili wykrycia: obroty, wyprzedzenie, temperatury, napięcia, bieg, prędkość, przyspieszenie. Rekord ~64 B; dziennik 256 kB (~4000 rekordów), **nadpisywane najstarsze**. Ograniczenie liczby rekordów migającego kodu i tabela kodów — E.2.6.

### F.5 Podział S25FL128L (16 MB; do 26.11.2026 W25Q64, 8 MB)

**Układ (decyzja Pawła 13.12.2026, arkusz 7.1):** Infineon S25FL128LAGMFM010 (AEC-Q100 Grade 1) zamiast W25Q128JV — wersja motoryzacyjna W25Q niedostępna. Ta sama pojemność (128 Mbit = 16 MB), sektor 4 kB, 100 000 cykli, podstawowe komendy 03h/0Bh/02h/20h/D8h/05h/06h/9Fh. Sterownik rozpoznaje układ po ID (01h 60h 18h); inne ID przy starcie = usterka pamięci (DTC-SYS-05). SPI1 jednobitowe, odczyt 03h przy 42,5 MHz (≤ 50 MHz); bit QUAD (CR1NV[1]) zostaje 0, RESET# na pinie 7 wyłączony (CR2NV[7] = 0, stan fabryczny) — firmware nie zmienia tych bitów. Ochrona zapisu programowa (WP# na stałe wysoko). **SPI2 wspólna** (AIS2IH, KP464, TLE9104 [B/C]): tryb i dzielnik przed każdą transakcją — AIS2IH tryb 3 ≤ 10 MHz, KP464 ≤ 5 MHz z próbkowaniem SDI na zboczu opadającym; pierwsza komunikacja z czujnikami ≥ 10 ms po starcie szyny 3,3 V (`scripts/pamiec_czujniki.py`).

| Obszar | kB |
|---|---|
| Pierścień ciągły, 8 min | 1680 |
| Zdarzenia: 16 × 15 s | 896 |
| Dziennik usterek | 256 |
| Mapy: 3 profile × 2 kopie | 96 |
| Profil granic, konfiguracja, rekord transakcji — po 2 kopie | 24 |
| Liczniki | 64 |
| Histogram ECU-LOG-009 | 8 |
| Tabela kodów usterek, 2 kopie (E.2.6, od 27.12.2026) | 8 |
| **Obraz aplikacji ECU *nowy* (H.1, od 26.11.2026)** | 448 |
| **Obraz aplikacji ECU *poprzedni* (H.1)** | 448 |
| **Razem** | **3928 (24 %)**, granica 50 % (SYS-RES-002), rezerwa ~12 MB |

**Rozkład zmian prędkości wału (ECU-LOG-009, decyzja Pawła 11.11.2026):** histogram zmiany prędkości na obrót, osobno hamowanie, przyspieszanie i odwrócenie przyspieszenia, oraz licznik obrotów poza warunkiem ECU-IGN-022 (< 4 %, odwrócenie ≤ 2,5 %). Dane do Fazy 8 — czy warunek obejmuje rzeczywistą jazdę (Z26).


---

## G. Kalibracja

*Opracowane 2.01.2027. Cztery decyzje Pawła z tego dnia: dwa kroki nauki położenia „prosto”, praca silnika bez tego zapisu, sprawdzenie danych koła przy kalibracji, kreska między biegami. Wszystkie liczby: `scripts/kalibracja.py`.*

Kalibracja to dane, których ECU nie może znać z góry, bo zależą od motocykla, od montażu albo od danej sztuki części. Aplikacja prowadzi przez każdy krok (APP-UI-007). Każdy zapis trafia do dziennika ECU: data, wartość przed i po.

### G.1 Co się kalibruje

| Co | Skąd wartość | Gdzie zapisana | Kiedy powtórzyć |
|---|---|---|---|
| **Dane koła:** początek i koniec wypustu (tabela po obrotach), t_op, liczba i położenie impulsów uzwojenia (C.1.10) | pomiar tarczą (krok 7) i zapisy z 30.12.2026 | profil granic, część „motocykl” | po wymianie koła magnesowego, stojana albo czujnika wału |
| **Zero i czułość czujnika przechyłu** | sześć położeń ECU na stole (G.3, krok 1) | profil granic, część „ta sztuka ECU” | po wymianie albo ponownym lutowaniu AIS2IH; gdy aplikacja o to poprosi (G.3) |
| **Położenie „motocykl prosto”** | motocykl trzymany prosto (G.3, krok 2) | profil granic, część „ta sztuka ECU” | po każdym innym przykręceniu ECU |
| **Obwód koła** | pięć obrotów i miarka (G.5) | konfiguracja użytkownika | po zmianie opony |
| **Położenia biegów** — opcja (ECU-SEN-019) | kolejne biegi przy zgaszonym silniku (G.4) | konfiguracja użytkownika | po każdym ruszeniu czujnika albo magnesu |
| **Przepustnica** [B/C] | gaz zamknięty i otwarty (G.6) | razem z C.2 dla B/C | po wymianie czujnika |

**Kolejność dla nowego ECU:** sześć położeń na stole → próba na stole (`proces.md` 3.1) → montaż → wgranie danych koła → „prosto” → pierwsze uruchomienie → sprawdzenie danych koła → obwód koła → biegi, gdy jest czujnik.

### G.2 Dane koła

- **Plik, nie przepisywanie.** Wynik kroku 7 jest plikiem z sumą kontrolną. Aplikacja wgrywa go w trybie kalibracji (D.2) i pokazuje wartości przed zapisem.
- **ECU odrzuca plik**, w którym koniec wypustu wypada wcześniej niż **3° przed GMP**. W tym miejscu pada iskra przy rozruchu: do 3° model wału nie cofnął się ani razu, przy 4° cofnął się w 0,9 % kopnięć. Za wczesną iskrę z mapy odcina α_max (ECU-IGN-015).
- **Sprawdzenie na pracującym silniku** (decyzja Pawła 2.01.2027) — po wgraniu pliku i na żądanie. Aplikacja prosi o 3000–6000 obr/min, zbiera 100 obrotów i liczy długość wypustu z odstępu impulsów uzwojenia (90°), które są tuż przed wypustem i tuż za nim. **Różnica ponad 2° wobec pliku → komunikat „DANE KOŁA NIE PASUJĄ”.** To komunikat w aplikacji; ECU niczego samo nie wyłącza i nie zapisuje kodu.

| Dobry plik | Różnica |
|---|---|
| model, 3000–6000 obr/min, wał zwalnia i przyspiesza w obrocie | +0,28…+1,26° |
| jw., najgorsza sztuka MAX9926 i sygnał czujnika ±20 % | −0,19…+1,73° |
| **granica** | **±2°** |

- **Co to wykrywa:** wypust w pliku za krótki o 1,7° albo za długi o 3,3° i więcej, czyli iskrę przesuniętą o 0,8–1,6°. **Czego nie wykrywa:** całego koła przekręconego względem wału (ścięty klin) i pliku z innego motocykla z takim samym wypustem — wtedy długość się zgadza, a kąt nie. To pokaże tylko krok 7.
- **Wymiana samego ECU:** inna sztuka MAX9926 przesuwa iskrę najwyżej o 0,21° (Z75). Razem z dokładnością kroku 7 (0,15°) daje to w najgorszym przypadku 0,36° wobec 0,3° z ECU-IGN-037. Kroku 7 nie trzeba powtarzać; przekroczenie dotyczy tylko drugiego ECU i jednego skrajnego zestawu tolerancji przy 10 000 obr/min.
- **Drugi motocykl tego samego modelu** ma dostać własny plik, dopóki nie wiadomo, jak bardzo motocykle różnią się między sobą (Z77).

### G.3 Położenie „prosto” dla wykrywania wywrotki (ECU-SAF-036)

Czujnik przechyłu mierzy, z której strony działa grawitacja. Musi więc wiedzieć dwie rzeczy: jaki ma własny błąd i jak ECU jest przykręcone.

**Krok 1, stół, raz dla sztuki ECU.** ECU leży kolejno na każdym z sześciu boków, po 2 s. Nie musi leżeć równo: do 30° krzywo wynik jest ten sam. Aplikacja sama rozpoznaje położenie i pokazuje, których brakuje. Z sześciu pomiarów wychodzi zero i czułość każdej z trzech osi, z dokładnością 3,2 mg i 0,35 %. Zero ponad 0,3 g albo czułość poza 0,85–1,15 to wartości spoza karty (DS12421 rev. 4, tab. 3): aplikacja pokazuje „CZUJNIK PRZECHYŁU USZKODZONY” i nie zapisuje.

**Krok 2, motocykl, po zamontowaniu.** Kliknięcie „Zapisz”, 5 s na ustawienie motocykla prosto, potem średnia z 2 s. Ruch ponad 0,05 g w tym czasie — pomiar od nowa. Przyspieszenie musi wynosić 1 g ± 0,05 g; inaczej zero czujnika się przesunęło i aplikacja prosi o krok 1. Po zapisie aplikacja pokazuje przechył na żywo: motocykl na podpórce bocznej ma dać wyraźnie więcej niż 0°.

**Liczenie:** pomiar minus zero, podzielony przez czułość; przechył = kąt między tym kierunkiem a zapisanym „prosto”, w każdą stronę, więc także przez kierownicę i do góry kołami. Próg, czas i warunek 0,8–1,2 g bez zmian (ECU-SAF-005).

| Sposób | ECU gasi od (próg 65°) |
|---|---|
| bez kalibracji, ECU równo, zero z karty 0,3 g | 38–92° |
| bez kalibracji, ECU przykręcone krzywo o 15° | 48–82° |
| tylko krok 2, zero 0,3 g / 20 mg | 42–101° / 59–71° |
| **krok 1 i 2, trzymane prosto ±3°** | **61–70°** |
| jw., zero przesunięte później o 50 mg (Z76) | 58–72° |

**Strome zbocze nie jest wywrotką:** przy najniższym progu 61° ECU zaczyna liczyć 3 s na zboczu od 61° przy stałej prędkości i od 55° przy przyspieszaniu 0,2 g. Przy 0,3 g pomiar jest nieważny i licznik się zeruje.

**Wgranie danych koła innego motocykla kasuje „prosto”** (zero czujnika zostaje). Samego poluzowania albo innego przykręcenia ECU na tym samym motocyklu program nie wykryje — wtedy krok 2 trzeba powtórzyć samemu.

**Bez zapisu** (nowe ECU, ECU przełożone do innego motocykla, brak kroku 1 albo 2) **silnik pracuje**, wykrywanie wywrotki jest nieczynne, a na ekranie stoi „WYKRYWANIE WYWROTKI NIECZYNNE” (DTC-SEN-09, C1001-55) — tak samo jak przy uszkodzonym czujniku. Decyzja Pawła 2.01.2027.

**Kopia na inne ECU** (APP-UI-006) nie przenosi tych dwóch zapisów: zero należy do tej sztuki czujnika, a „prosto” do tego montażu. Rozpoznanie po numerze seryjnym.

### G.4 Czujnik biegu (opcja, ECU-SEN-021)

- **Czujnik musi być w wersji MLX90316…-200:** fabrycznie ustawione wyjście 0,5–4,5 V na 360° (karta rev. 011). Wersja -000 bez programatora Melexis nie reaguje na obrót.
- **Kroki:** silnik zgaszony, aplikacja prosi kolejno o N, 1, 2 … 6; przy każdym położeniu średnia z 2 s i zapis.
- **Sprawdzenie:** sąsiednie położenia nie bliżej niż **20°**, żeby okienka na siebie nie zachodziły. Przeskok czujnika 360° → 0° musi leżeć poza zakresem od pierwszego do ostatniego biegu z zapasem 14°; inaczej aplikacja mówi, o ile obrócić magnes. Biegi 1…6 co 60° zajmują z zapasem 328° z 360° (kąty bębna Bety do sprawdzenia, O-031).
- **Okienko ±10° wokół każdego położenia.** Suma błędów czujnika i ECU to 3,9°, więc na luz bębna zostaje ok. 6°.

| Kąt | Ekran |
|---|---|
| w okienku biegu | numer biegu od razu |
| w okienku N | „N” po 80 ms (ECU-SEN-009) |
| między okienkami | **„–” po 80 ms** — bieg nie wszedł albo fałszywy luz (decyzja Pawła 2.01.2027) |
| poza okienkami skrajnych biegów przez 200 ms | pole puste, DTC-SEN-07 (P0914-78) |

Zwykła zmiana biegu trwa 30–60 ms, więc kreska wtedy nie mignie. Kreska nie jest usterką i nie zostawia kodu. Praca silnika od biegu nie zależy.

### G.5 Obwód koła (ECU-SEN-010)

Kreda na oponie i na ziemi, pięć obrotów koła, z kierowcą na motocyklu. Do aplikacji wpisuje się zmierzoną drogę, a ona dzieli przez pięć. Błąd miarki i znaków 15 mm to 0,14 %; z jednego obrotu byłoby 0,7 %. Granica wymagania: 2 %. Bez pomiaru obowiązuje 2180 mm.

### G.6 Przepustnica [B/C]

Dwa zapisy przy zgaszonym silniku: gaz zamknięty i gaz w pełni otwarty. Najmniejsza różnica, dokładność i miejsce zapisu — razem z ECU-SEN-003 i C.2 dla B/C.

### G.7 Czego się nie kalibruje

| Co | Dlaczego |
|---|---|
| napięcia, temperatury | rezystory 0,1 % i wzorzec napięcia w procesorze (`produkt.md` 5.1) |
| zero pomiaru uzwojenia wzbudzającego | ECU odczytuje je samo przy stojącym wale (C.1.2) |
| rodzaj czujnika temperatury | wybór z listy, nie pomiar (ECU-SEN-004) |
| progi wejścia czujnika wału | wynikają z elementów; każda sztuka jest sprawdzana, nie nastawiana (ECU-SEN-020) |
| progi kill switcha | rezystory i układy progowe (arkusz 4.3) |
| temperatura ekranu HMI | jedna poprawka dla wszystkich sztuk, z próby T-UI-004, w programie HMI |

---

## H. Bootloader i aktualizacja

**Wymagania: ECU-BTL-001…006 (decyzje Pawła 25.10.2026).** Rozpisanie procedury — po podziale pamięci (punkt D).

| Element | Ustalenie |
|---|---|
| Warunki dopuszczenia | Kill switch STOP + wał stoi (≥ 2 s bez VR **i** STOP) + VBAT ≥ 12,0 V; sprawdzane przez ECU, utrata warunku przerywa zapis |
| Rozbrojenie | Sprzętowe przez kill switch: zapłon (ECU-SAF-001) i rozrusznik (ECU-SAF-019) — niezależne od GPIO w trakcie kasowania Flash |
| Pamięć | Dwa banki; nowy obraz do banku nieaktywnego; przerwanie na dowolnym etapie = praca na poprzedniej wersji |
| Weryfikacja | CRC-32 (sprzętowy CRC) + zgodność wersji ECU/HMI/protokołu; **bez podpisu cyfrowego** (ryzyko zaakceptowane) |
| Potwierdzenie | Dojście do GOTOWOŚCI z poprawnym autotestem; 3 nieudane starty → powrót do poprzedniego banku |
| Bootloader | Zabezpieczony przed zapisem, zmiana tylko przez SWD |
| HMI | Przez ECU jako pośrednika po CAN (SYS-COM-001a), pakiet ECU+HMI jako jedna transakcja (SYS-COM-005b) |

### H.1 Instalacja i wybór obrazu przez bootloader (zmiana 26.11.2026 — decyzja Pawła, O-067; wcześniej dwa sloty, 25.11.2026, O-041; ECU-BTL-007)

**Podział Flash procesora ECU (STM32G474VE, 512 KB):** bootloader **≤ 64 KB** na początku, chroniony przed zapisem (ECU-BTL-006); **rekord startowy** — 2 strony po 2 KB na końcu Flash, poza ochroną; **jeden slot aplikacji 444 KB** między nimi — z niego zawsze wykonuje się program. **Obrazy w S25FL128L (F.5):** obszar *nowy* i obszar *poprzedni*, po 448 KB. Pakiet zawiera jeden obraz zlinkowany pod adres slotu.

**Powód zmiany (O-067):** przy dwóch slotach po 224 KB granica 50 % (SYS-RES-001) dawała 112 KB na aplikację przy szacunku 88–127 KB, a 32 KB bootloadera — 16 KB przy zmierzonych 15,9 KB samej warstwy USB i sterowników.

| Krok | Przerwanie zasilania w tym kroku → stan po ponownym starcie |
|---|---|
| 1. Aplikacja zapisuje obraz do obszaru *nowy*, sprawdza CRC (ECU-BTL-004) | stary program w slocie, obszar *nowy* nieważny |
| 2. Aplikacja zapisuje rekord startowy *do instalacji* (wersja, CRC obrazu) i restartuje | jw. albo bootloader widzi rekord i przechodzi do kroku 3 |
| 3. Bootloader kopiuje bieżący obraz ze slotu do obszaru *poprzedni* (pomijane, gdy CRC już się zgadza) | rekord bez zmian — bootloader powtarza kopiowanie od początku |
| 4. Bootloader kopiuje obraz *nowy* do slotu, sprawdza CRC w slocie, zapisuje rekord *próbny* z licznikiem startów | źródło w S25FL128L nienaruszone — kopiowanie od początku; slot bez poprawnego CRC **nigdy nie jest uruchamiany** |
| 5. Start próbny i zatwierdzenie (H.2) | jak w H.2 |
| 3 nieudane starty próbne | bootloader kopiuje obszar *poprzedni* do slotu, rekord *przywrócony* |

**HMI (STM32G474VE, 512 KB, dwa banki po 256 KB):** bootloader ≤ 32 KB na początku banku 1, chroniony przed zapisem; slot A — reszta banku 1 (224 KB), slot B — bank 2; rekord startowy w dwóch kopiach (2 × 2 KB na końcu banku 2); obraz ≤ 224 KB, granica SYS-RES-001 — 112 KB. Zapis zawsze do banku, z którego nie wykonuje się kod (H.2) — HMI zostaje przy dwóch slotach, bo nie ma własnej pamięci zewnętrznej na obrazy.

**Kolejność gwarantuje kompletną kopię *poprzedni*, zanim slot zostanie nadpisany.** Rekord startowy w dwóch kopiach (numer sekwencji, CRC) w Flash procesora — bootloader nie zależy od S25FL128L przy zwykłym starcie: przy niedostępnej S25FL128L uruchamia slot z poprawnym CRC (aplikacja zgłasza DTC-SYS-05). **Option bytes nie są zapisywane** w ścieżce aktualizacji — ich przerwany zapis zostawia procesor w stanie zależnym od mechanizmu ładowania, czego nie da się zabezpieczyć kopią.

**Koszt:** powrót do poprzedniej wersji to kopiowanie (sekundy) zamiast przełączenia; bootloader obsługuje S25FL128L i kopiowanie; przy uszkodzonej S25FL128L nie ma powrotu do wersji poprzedniej, ale odzyskiwanie przez USB zostaje (H.4).

### H.2 Transakcja pakietu ECU + HMI (O-041, ECU-BTL-009)

| Krok | Przerwanie zasilania lub połączenia w tym kroku → stan po ponownym starcie |
|---|---|
| 1. Sprawdzenie warunków (ECU-BTL-001) | bez zmian |
| 2. Zapis obrazu HMI do nieaktywnego banku HMI po CAN, sprawdzenie CRC przez HMI | ECU i HMI na starych wersjach; niedokończony obraz HMI nieważny |
| 3. Zapis obrazu ECU do obszaru *nowy* w S25FL128L, sprawdzenie CRC (H.1, kroki 1–2) | jw. |
| 4. ECU zapisuje rekord startowy *próbny* + znacznik transakcji z oczekiwaną wersją HMI; polecenie dla HMI: rekord *próbny* | po starcie ECU widzi znacznik transakcji: jeśli HMI nie przyjęło rekordu — ECU ponawia polecenie (obraz HMI jest już sprawdzony) |
| 5. Instalacja obrazu ECU przez bootloader (H.1, kroki 3–4), start próbny obu urządzeń | ECU sprawdza: autotest, **mapy i profil granic czytelne dla nowej wersji**, para wersji ECU/HMI zgodna (ECU-BTL-005) |
| 6. Zatwierdzenie: ECU, potem polecenie zatwierdzenia dla HMI | znacznik transakcji usuwany dopiero po potwierdzeniu z HMI; przy przerwie — ECU dokańcza po następnym starcie |
| Niepowodzenie startu próbnego 3 razy | bootloader przywraca obraz *poprzedni* (H.1); ECU poleca HMI powrót do poprzedniego banku |

**Zasada: ECU jest właścicielem transakcji** — po każdym starcie dokańcza albo wycofuje parę, zanim przejdzie do GOTOWOŚCI. Niezgodna para bez znacznika transakcji (np. podmieniony moduł) — DTC-COM-04, jak dotąd.

### H.3 Atomowe rekordy danych (O-041, ECU-BTL-010)

Mapy (3 profile), profil granic, konfiguracja użytkownika i liczniki zapisywane w S25FL128L jako **dwie kopie** (numer sekwencji, CRC, wersja formatu). Zapis: kasowanie sektora starszej kopii → zapis → odczyt kontrolny; nowa kopia obowiązuje dopiero, gdy jest poprawna. Zanik zasilania w dowolnej chwili zostawia poprzednią poprawną kopię. **Firmware wybiera najnowszą kopię w formacie, który rozumie** — po powrocie do starszej wersji firmware wraca też do kopii w starym formacie. Ten sam schemat w pamięci zasobów HMI (HMI-UI-013).

### H.4 Tryb odzyskiwania przez USB (decyzja Pawła 25.11.2026, ECU-BTL-008)

Brak poprawnego obrazu w slocie i w obszarze *poprzedni* → bootloader zostaje w **trybie odzyskiwania** i przyjmuje obraz z aplikacji desktop przez USB — bez działającej aplikacji ECU. Te same kontrole (CRC, zgodność, warunki ECU-BTL-001); zapłon i rozrusznik zablokowane sprzętowo (ECU-BTL-002). Obraz z USB trafia do obszaru *nowy* i jest instalowany jak w H.1; przy niedostępnej S25FL128L — wprost do slotu. Koszt: stos USB w bootloaderze — warstwa sterowników zmierzona szkieletem: 15,9 KB (`scripts/szkielet`, O-067). HMI: bootloader HMI chroniony przed zapisem przyjmuje obraz po CAN od ECU (SYS-COM-001a), więc HMI odzyskuje się przez ECU.

Sekwencja komend USB — K.4 (podzbiór PGM z XCP). Pozostaje do rozpisania w punkcie H: format pakietu.

---

## I. Architektura zadań czasu rzeczywistego

Podział pracy procesora — I.4; kolejność odpuszczania przy przeciążeniu — I.5; odzyskiwanie CAN, USB i logów — I.6.

### I.2 Nadzór funkcji — watchdog i odzyskiwanie (O-012, decyzje Pawła 4.11.2026)

**Dwa poziomy watchdoga:**

| Poziom | Gdzie | Co wykrywa | Reakcja |
|---|---|---|---|
| 1 | Watchdog wewnętrzny procesora (własny oscylator) | Całkowite zawieszenie procesora | Reset |
| 2 | **Watchdog PMIC TPS65381A-Q1** (zewnętrzny; zastąpił TPS3430-Q1) | **Brak postępu funkcji bezpieczeństwa**, zły czas lub kolejność, usterka zgłoszona przez procesor | ENDRV niski — sprzętowa blokada zapłonu, rozrusznika, wtrysku i pompy; po 8 złych zdarzeniach reset |

Watchdog PMIC jest zaprojektowany do nadzoru procesora (karta PMIC rozdz. 5.4.10: *„monitors the correct operation of the MCU”*); **innych układów, np. HMI, nie nadzoruje.**

**Tryb pytanie–odpowiedź z sygnaturą (ECU-SAF-026).** Każda nadzorowana funkcja przy każdym przebiegu zapisuje punkt kontrolny. Zadanie nadzorcze sprawdza w każdej sekwencji, czy wszystkie funkcje odmeldowały się w swoim czasie i we właściwej kolejności. **Odpowiedź dla PMIC liczona jest z pytania i sygnatury punktów kontrolnych** i wysyłana po SPI3 — samo przerwanie timera nie wygeneruje poprawnej odpowiedzi. Sekwencja ~20 ms, więc ENDRV opada w ≤ 100 ms od zawieszenia funkcji. Wykrytą usterkę wewnętrzną (np. wyjątek MPU) procesor zgłasza impulsem niskim na pinie ERROR/WDI (monitor błędów PMIC w trybie impulsu niskiego, aktywny tylko w trybie pytanie–odpowiedź) — PMIC przechodzi w stan SAFE i od razu opuszcza ENDRV (karta 5.4.16, 5.4.24). Licznik błędów PMIC: ENDRV niski od 5 złych zdarzeń, reset przy kolejnym po 7 (karta 5.4.11).

**Nadzorowane funkcje bezpieczeństwa:**

| Funkcja | Punkt kontrolny | Uwagi |
|---|---|---|
| Tor zapłonu: synchronizacja, model kąta, planowanie iskry | każde zbocze wału | **tylko przy ważnej synchronizacji** — przy kopnięciu wał obraca się raz na ~200 ms |
| Zadanie bezpieczeństwa: kill switch, zatrzaski, ogranicznik obrotów | stały okres | — |
| Pomiary ADC: kill, uzwojenie wzbudzające, temperatury | stały okres | — |
| Wykrywanie wywrotki (AIS2IH) | stały okres | — |
| Wtrysk **[B/C]** | każdy cykl wtrysku | tylko przy ważnej synchronizacji |

**Poza watchdogiem — z własnym odzyskiwaniem (ECU-SAF-027):** CAN i HMI, USB, logi. Ich awaria nie gasi silnika (SYS-COM-008). Jeśli zablokuje procesor, funkcje bezpieczeństwa przestaną się odmeldowywać i watchdog zadziała pośrednio.

**Drabinka odzyskiwania (zasada, decyzja Pawła):** ponowienie → sprzętowy reset układu (kontroler CAN i transceiver przez STB_N/EN, stos USB, pamięć logów) → kod usterki i praca ograniczona, **z limitem prób**. Wartości dla każdej funkcji — I.6.

**Odzyskiwanie HMI (SYS-COM-010):** (1) watchdog wewnętrzny procesora HMI (HMI-SYS-001); (2) brak ramek z HMI przez **5 s** przy obudzonym ECU → ECU odcina zasilanie HMI na **0,5 s** (ECU-PWR-011); (3) najwyżej **3 próby pod rząd**, potem DTC-COM-05 i **jedna próba co 60 s**. Nadzór wstrzymany podczas aktualizacji firmware HMI.

**Reguły przeciw fałszywemu odcięciu w jeździe:**
- kasowanie wewnętrznej pamięci Flash (wstrzymuje procesor) — tylko przy stojącym silniku;
- autotest logiczny PMIC w stanie ACTIVE opuszcza ENDRV na 21 ms — wyłącznie w stanie DIAGNOSTIC przy starcie;
- zadania wyzwalane zboczem wału nadzorowane tylko przy ważnej synchronizacji;
- priorytety przerwań tak, by CAN, USB i logi nie mogły zagłodzić funkcji bezpieczeństwa (I.4).

### I.1 Errata STM32G474 (ES0430) — obejścia obowiązkowe (O-028, 3.11.2026)

Rewizje krzemu: Z, Y, X. Lista obowiązujących pozycji do potwierdzenia dla rewizji kupionej partii.

| Pozycja errata | Dotyczy nas, bo | Obejście |
|---|---|---|
| 2.2.2 Pamięć podręczna danych może się uszkodzić przy zapisie Flash w trakcie odczytu z drugiego banku | Bootloader: nowy obraz do banku nieaktywnego (ECU-BTL-003) | Wyłączenie pamięci podręcznej danych na czas programowania (wg errata) |
| 2.2.3 FLASH_ECCR uszkodzony po resecie lub zaniku zasilania w trakcie programowania | Przerwana aktualizacja (ECU-BTL-003) | Wg errata — obsługa przy starcie po przerwanym zapisie |
| 2.2.5 Domena podtrzymywana uszkodzona po spadku napięcia bez resetu zasilania | Migawka przy resecie watchdoga w domenie podtrzymywanej (ECU-SAF-006a), ogniwo CR2032 | Wg errata; dane w domenie podtrzymywanej zawsze z sumą kontrolną |
| 2.2.4 Niestabilny LSI przy taktowaniu RTC | RTC | **RTC z kwarcu LSE** (decyzja Pawła 3.11.2026) |
| 2.2.8 Kwarc LSE zaburzany przez przełączanie PC13 (bez obejścia) | LSE | PC13 nieużywany, statyczny |
| 2.2.1 Pełny JTAG niedostępny przy PB4 jako GPIO | PB4 = GPIO | Debug wyłącznie przez SWD |
| 2.11.1 Fałszywa aktualizacja rejestrów HRTIM w trybie liczenia góra–dół | HRTIM [B/C] | Tryb góra–dół nieużywany |
| 2.11.3 Błędny stan wyjścia HRTIM w trybie PWM z porównaniem „większe niż” | HRTIM [B/C] | Konfiguracja bez tego trybu albo obejście wg errata |
| 2.12.1 Licznik w trybie jednokrotnym „zerowanie + start” gubi wyzwolenie, gdy bit MSM = 1 (ES0430 rew. 10) | TIM3 — zapłon A | MSM = 0 |
| 2.19.1 Rozsynchronizowanie FDCAN przy włączonym filtrowaniu zbocza | CAN | Filtrowanie zbocza wyłączone |
| 2.19.2 Odwrócona kolejność ramek w Tx FIFO przy określonym użyciu buforów | CAN | Wg errata |
| 2.7.x ADC: kolejki kontekstów wstrzykiwanych, wpływ jednej instancji ADC na dokładność innej (2.7.11) | ADC — 17 kanałów na kilku instancjach; ADC1 i ADC2 w ciągłej konwersji | Wg errata; próba dokładności przy jednoczesnej pracy instancji |
| 2.20.2 Błędna suma CRC16 w buforze USB (bez obejścia) | USB — aktualizacja i logi | **Integralność na poziomie aplikacji** — suma kontrolna każdego pakietu i CRC-32 obrazu (ECU-BTL-004) |
| 2.18.1 Bit BSY SPI może zostać ustawiony po wyłączeniu SPI | SPI1–3 | Wg errata |

### I.3 Konfiguracja procesora wynikająca ze schematu (arkusz 2.1, 29.11.2026)

- **Jeden numer procesora: STM32G474VET3 w ECU A, B, C i w HMI (decyzja Pawła 1.01.2027).** **Program wariantu A nie włącza i nie ustawia HRTIM**; zapłon A pracuje na TIM3 (C.1.3). Dzięki temu w razie braku można w A i w HMI wlutować zamiennik STM32G483VET6 (te same piny, bez HRTIM) bez zmiany programu.
- **LSE:** napęd **LSEDRV = 10** (średnio-wysoki) ustawiony **przed** LSEON — po włączeniu napędu nie można zwiększyć (ST AN5093 4.3). Kwarc CM7V-T1A 7 pF: gm_crit 0,80 µA/V; napęd średnio-niski (0,75 µA/V) za słaby.
- **Wyjścia PROFET:** piny sterujące, DEN, DSEL i IS — tabela w C.3 (przypisanie z 26.12.2026).
- **HSE:** kwarc 8 MHz → PLL (rdzeń 170 MHz, FDCAN, USB). Czas startu HSE do 2 ms typowo (DS12712 tab. 44) — uwzględniony w czasie od wybudzenia (A.4).
- **Bajty opcji (produkcja, przez SWD):** nSWBOOT0 = 0, nBOOT0 = 1 — start z Flash niezależnie od pinu PB8-BOOT0 (ściągniętego R2101); próg BOR wg B.1 (pozycja 7). Bootloader zabezpieczony przed zapisem (ECU-BTL-006).
- **SWO (PB3):** wyjście śledzenia SWV dla diagnostyki deweloperskiej; w eksploatacji nieużywane (pin w stanie po resecie).
- **VBAT:** ładowanie VBAT wyłączone (VBE = 0), mostek VBAT/3 tylko na pomiar (B.4, ECU-PWR-014).

### I.4 Podział pracy procesora (30.12.2026)

**Zasada:** iskra nie czeka na nic. Zapłon działa w przerwaniach, których system operacyjny (FreeRTOS z ochroną pamięci, ECU-SAF-023) nie wstrzymuje. Reszta to siedem zadań o stałej ważności: ważniejsze zawsze przerywa mniej ważne.

**Przerwania, od najważniejszego:**

| Poziom | Przerwanie | Co robi | Najdłużej |
|---|---|---|---|
| 0 | ADC1 i ADC2 (wspólny wektor) | Tylko strażnik: kondensator > 380 V → PB4 niski, uzwojenie zwarte (ECU-IGN-041). Próg uzwojenia i 250 V przekazuje na poziom 1 | 1 µs (granica 2 µs) |
| 1 | Zapłon: TIM3 i progi z poziomu 0 | Cała zasada C.1.3. Zdarzenia nie przerywają się nawzajem i nie wywołują systemu. Przed puszczeniem uzwojenia sprawdza, czy strażnik go nie zwarł | 5 µs; reakcja z czekaniem ≤ 10 µs |
| 5 | CAN, USB, SPI/DMA, takt 1 ms | Tylko przepisanie danych do kolejki i obudzenie zadania | 8 µs |
| 15 | Przełączanie zadań | — | 5 µs |

System wstrzymuje najwyżej poziomy 5–15 (`configMAX_SYSCALL_INTERRUPT_PRIORITY` = 5), więc nie opóźnia zapłonu ani strażnika.

**Zadania, od najważniejszego** (przydział = górna granica, której program nie może przekroczyć; najgorszy koniec = razem ze wszystkim, co może je przerwać, przy 10 500 obr/min):

| # | Zadanie | Co ile | Przydział | Najgorszy koniec | Termin |
|---|---|---|---|---|---|
| 1 | Bezpieczeństwo: stany (A.3), kill switch, blokady rozrusznika i pompy, ogranicznik obrotów | 1 ms | 80 µs | 0,19 ms | 1 ms |
| 2 | Nadzór: punkty kontrolne i odpowiedź dla PMIC (I.2), watchdog wewnętrzny | 5 ms | 60 µs | 0,27 ms | 5 ms |
| 3 | Czujniki: AIS2IH (wywrotka), KP464 | 5 ms | 100 µs | 0,38 ms | 5 ms |
| 4 | Wyjścia i diagnostyka: PROFET, wentylator, światła, kody usterek | 10 ms | 500 µs | 0,91 ms | 10 ms |
| 5 | Ekran: ramki CAN do i z HMI | 10 ms | 300 µs | 1,40 ms | 10 ms |
| 6 | Logi: rekord 100 Hz, zapis stron do S25FL128L | 10 ms | 500 µs | 1,93 ms | 100 ms |
| 7 | Laptop: podgląd na żywo, strojenie | 10 ms | 1000 µs | 3,33 ms | 50 ms |

**Obciążenie przy pełnych przydziałach: 43 %** (zapłon 2,5 %, przerwania systemowe 4,4 %, zadania 36 %) wobec granicy 60 % (SYS-RES-001). Pierwsze zadanie przestaje zdążać dopiero przy przydziałach 3,3 × większych. Szacunek rzeczywistego obciążenia jest dużo niższy (`produkt.md` rozdz. 9). Obliczenie: `scripts/harmonogram.py`; dowód na płytce: T-RES-001 i T-IGN-038.

- **Uprzywilejowane** (dostęp do licznika zapłonu i PB4): zapłon, zadania 1 i 2. Pozostałe zadania zwykłe — próba zapisu daje DTC-SYS-11.
- Zapis i kasowanie S25FL128L wykonuje sama pamięć; zadanie 6 tylko sprawdza, czy skończyła, i nie czeka w pętli.
- W B/C dochodzi wtrysk na poziomie zapłonu — przeliczyć przy O-065.

**Watchdog wewnętrzny: 300 ms (decyzja Pawła 30.12.2026).** Najpierw ma zadziałać PMIC: ENDRV niski w ≤ 100 ms, reset po 8 złych odpowiedziach co ok. 20 ms, czyli po ok. 160 ms. Watchdog wewnętrzny jest rezerwą na wypadek, gdyby PMIC nie zadziałał. Kasuje go tylko zadanie 2, po komplecie punktów kontrolnych. Najdłuższa przerwa zadania 2 w sprawnym ECU: 5 ms + 0,3 ms. Test negatywny: pełne obciążenie CAN i USB z zapisem logów przy 10 000 obr/min przez godzinę — zero resetów.

### I.5 Co ECU odpuszcza, gdy nie nadąża (decyzja Pawła 30.12.2026)

**Kolejność: laptop → logi → ekran.** Zapłon, kill switch, blokady rozrusznika i nadzór — nigdy. Nie ma do tego osobnego mechanizmu: wynika z kolejności zadań w I.4, bo brakujący czas zabiera zawsze najmniej ważnemu zadaniu.

- Laptop: podgląd odświeża się rzadziej. Logi: rekordy, które się nie zmieściły, są pomijane i liczone. Ekran: wskazania rzadsze; po 1 s bez ramek DTC-COM-01.
- Liczba spóźnień każdego zadania i największe obciążenie widoczne w aplikacji i w logu, bez wpływu na pracę silnika (decyzja Pawła 30.12.2026).
- Gdy nie nadąża zadanie 1–3, brakuje punktów kontrolnych i działa nadzór PMIC (I.2).

### I.6 Odzyskiwanie CAN, USB i logów (ECU-SAF-027)

Silnik pracuje przez cały czas odzyskiwania.

| Funkcja | Ponowienie | Reset układu | Koniec prób |
|---|---|---|---|
| CAN | Kontroler wraca sam po bus-off (DTC-COM-03) | 3 bus-off w 10 s → reset kontrolera i transceivera (STB_N, EN) | HMI: 3 odcięcia zasilania, potem DTC-COM-05 i próba co 60 s (SYS-COM-010) |
| Logi (S25FL128L) | 3 odczyty albo zapisy, zapis na innym sektorze (DTC-SYS-05, -06) | Programowy reset pamięci po 3. nieudanej próbie, jedna próba od nowa | Logowanie wyłączone do następnego włączenia ECU, kod zostaje |
| USB | Laptop ponawia pakiet (K.2) | Brak postępu przez 2 s przy podłączonym laptopie → reset stosu USB, najwyżej 3 razy (decyzja Pawła 30.12.2026) | USB wyłączone do wyjęcia i włożenia wtyczki; wpis w logu, bez kodu na ekranie |

## J. Firmware HMI

### J.1 Wygląd, pamięć zasobów i profile (O-067, decyzje Pawła 26.11.2026)

**Wymaganie jakości (HMI-UI-015):** wygląd na wysokim poziomie — przezroczystości, gradienty, cienie i poświaty, obracane wskazówki, animowane symbole i przejścia, wygładzane czcionki. Realizacja: układ graficzny BT818Q (EVE4, na płytce HMI) rysuje i miesza warstwy sam; **cienie i poświaty jako gotowe obrazy z kanałem przezroczystości** (EVE nie liczy rozmycia na żywo); animowane symbole jako sekwencje klatek z pamięci zasobów, odtwarzane przez koprocesor; procesor HMI (STM32G474VE, FPU) liczy co klatkę pozycje, krzywe animacji i formatowanie, buduje listę poleceń i wysyła ją przez Quad-SPI z DMA. **Ekran wzorcowy** przed projektem płytki HMI obliczony i odtworzony w emulatorze, sprawdzany na gotowej płytce (T-UI-015, decyzja Pawła 31.12.2026). **Obrazy w kierunku panelu (31.12.2026, `scripts/ekran_eve.py`):** panel ma fizycznie 320×480, a ekran jest poziomy, więc obrazy, czcionki i film startowy są obrócone o 90° już w plikach (robi to aplikacja), a BT818Q rysuje bez obracania. Wtedy obowiązują szybkości z karty: najgorsza linia ekranu wzorcowego zajmuje 2156 z 2358 taktów, przy przejściu między ekranami 2180 (lista do 1178 poleceń). Dla obracania przez sam układ karta nie podaje szybkości — tylko jako opcja, po pomiarze licznika niezdążonych linii (REG_UNDERRUN) na gotowej płytce. Teksty procesor układa znak po znaku.

**Start panelu RVT35HITNWC00-B (sterownik ILI9488, karta V090):** reset niski od włączenia zasilania i jeszcze ≥ 10 µs po ustaleniu szyny → ustawienia przez 4-przewodowe SPI (piny IM = 111): 3Ah = 24 bity na punkt, B0h = polaryzacje, B6h = tryb RGB z sygnałem DE (RM = 1, DM = 1, RCM = 0) → 11h (wyjście z uśpienia), 120 ms → sygnały RGB z BT818Q (12 MHz, 393 × 508, 60,1 Hz) → 29h → podświetlenie. Przed odcięciem zasilania: podświetlenie wyłączone, 10h, 120 ms; nagły zanik zasilania nie uszkadza panelu (karta rozdz. 11.3). **Jasność (arkusz H5):** wyjście BL_PWM 20 kHz, wypełnienie = (0,1 V + 1,5 V × jasność) / 2,58 V, czyli 5 % jasności = 6,8 %, 50 % = 32,9 %; pełna jasność = stale wysoki. Stan niski gasi ekran w ok. 7 ms. BL_FAULT_N niski = usterka podświetlenia (odpięta taśma, przegrzanie, za niskie 12 V); tuż po włączeniu zasilania jest niski także bez usterki. Sterownik sam przerywa i wznawia pracę; program tylko zgłasza usterkę (J.3). **Znana wada BT818Q (BRT_TN_005):** polecenie zaraz za końcem listy może się częściowo wykonać — każda lista kończy się dwoma poleceniami DISPLAY, jak podaje producent.

**Start układu graficznego (arkusz H3, `scripts/hmi_grafika.py`, karta BRT_000302):** EVE_PD_N i FLASH_RST_N niskie co najmniej 5 ms (po restarcie procesora ściągają je do masy rezystory, więc oba układy startują od zera) → zwolnić najpierw pamięć, potem BT818Q → polecenia pojedynczą linią: PINDRIVE 14h = 10 mA (zegar pamięci; przy domyślnych 5 mA zbocze 0,95 V/ns wobec wymaganych 1,5 V/ns), CLKSEL = 72 MHz, ACTIVE → do 300 ms czytać tylko REG_ID i REG_CPURESET → łącze na cztery linie, 20 MHz → pamięć na pełną prędkość (CMD_FLASHFAST). Na liniach EVE_IO0…3 podciąganie wewnętrzne procesora: przy zmianie kierunku nikt nimi nie steruje. GPIO2 i GPIO3 układu jako wyjścia, dotyk wyłączony.

**Głośniczek (arkusz H9, `scripts/hmi_dzwiek.py`, nota BRT_AN_033 rozdz. 2.10; 2.01.2027):** AUDIO_EN (PE11) niski po starcie. Przed pierwszym dźwiękiem: polecenie „unmute”, 10 ms przerwy na ustalenie napięć w filtrze, dopiero wtedy AUDIO_EN wysoki; wzmacniacz rusza w 9 ms. Po dźwięku AUDIO_EN niski. Przed uśpieniem i przed resetem BT818Q najpierw AUDIO_EN niski, potem „mute” — bez trzasków. Dźwięk jest dodatkiem: każde ostrzeżenie ma też znak na ekranie, bo w jeździe głośniczka nie słychać. Kiedy gra i jak się go wyłącza: J.5.

**Linie obrazu (arkusz H4, `scripts/hmi_linie.py`):** REG_PCLK_POL = 0 — dane zmieniają się na opadającym zboczu zegara, a panel czyta je na narastającym (B0h: DPL = 0). REG_CSPREAD = 1 — kolory przełączają się jeden po drugim, nie wszystkie naraz (mniejsze zakłócenie zegara). REG_SWIZZLE = 2 — grupy czerwona i niebieska są zamienione na płytce, żeby ścieżki się nie krzyżowały (decyzja Pawła 1.01.2027). Wyjścia obrazu zostają na 2,5 mA. Łącze ustawień panelu: SPI 5 MHz, najwolniejsze zbocza pinów procesora, na LCD_SDO ściąganie do masy w procesorze. **Pierwszy obraz na gotowej płytce:** plansza z polem czerwonym, zielonym i niebieskim — sprawdza zamianę grup.

**Animacja startowa:** pełnoekranowe logo odtwarzane przy włączeniu jako wideo MJPEG z pamięci zasobów (BT818Q odtwarza je samodzielnie); w zestawie wyglądu użytkownika, z domyślną w zasobach systemowych.

**Wygląd na profil (HMI-UI-016):** każdy z 3 profili map (ECU-IGN-039) ma **własny układ ekranu i własny dobór danych**. Układy korzystają ze **wspólnej biblioteki obrazów użytkownika** — ten sam obraz użyty w kilku profilach zajmuje miejsce raz. Zmiana profilu przełącza układ w ≤ 0,5 s z animowanym przejściem (razem z przejściem map). Elementy stałe HMI-UI-012 (pas usterek, numer profilu) — w każdym układzie.

**Podział pamięci zasobów na płytce HMI (32 MB, granica 50 % — SYS-RES-002):**

| Obszar | Rozmiar |
|---|---|
| Sterownik pamięci flash koprocesora (wymagany przez BT818Q) | 4 KB |
| Zasoby systemowe: czcionki, ikony, animacje, przejścia, układy domyślne — **2 kopie × 4 MB** (para z wersją firmware HMI) | 8 MB |
| Zestaw wyglądu użytkownika: 3 układy + biblioteka obrazów — **2 kopie × 3 MB** | 6 MB |
| Ustawienia HMI (krzywa jasności, jasność ręczna, motyw, dźwięk — J.5) — rekordy H.3 | 64 KB |
| **Razem** | **~14,1 MB (44 %)** |

**Przebieg zmiany wyglądu:** aplikacja (edytor) zamienia obrazy na format EVE (ASTC z przezroczystością, obrócone o 90° do kierunku panelu) i sprawdza limity HMI-UI-013 → pakiet USB → ECU → CAN do HMI (~20 kB/s, 3 MB ≈ 2,5 min) → zapis do nieaktywnej kopii przez koprocesor, sprawdzenie CRC → przełączenie rekordu. Przerwane wgrywanie zostawia poprzedni zestaw. Zmiana samych układów bez obrazów — HMI przepisuje bibliotekę z aktywnej kopii lokalnie, bez przesyłania po CAN. Zasoby systemowe zmieniają się tylko z firmware HMI (transakcja H.2) — powrót do starszego firmware wraca do pary zasobów.

**W pracy:** przy starcie i zmianie profilu HMI czyta do RAM tylko opis układu (kilka KB); **wszystko rysowane z pamięci graficznej** 1 MB (ekran wzorcowy z następnym ekranem: 648 KB, granica 768 KB — 75 %, decyzja Pawła); obrazy nowego ekranu i kolejne klatki ikon są wcześniej kopiowane z pamięci zasobów. Nie rysować wprost z pamięci zasobów: w czasie jednej linii oddaje ona 1,2 KB, a karta nie podaje, ile z tego układ zapamiętuje.

### J.2 Stany ekranu (HMI-SYS-002, 2.01.2027)

HMI niczego nie rozstrzyga o silniku: pokazuje stan z ramek ECU. Naraz obowiązuje jeden stan — pierwszy od góry, którego warunek jest spełniony:

| Stan | Warunek | Co na ekranie | Koniec |
|---|---|---|---|
| **USYPIANIE** | polecenie ECU albo 30 s bez żadnej ramki z ECU | nic; podświetlenie gaśnie, panel 10h i 120 ms, potem Go-to-Sleep (`produkt.md` 6.4) | odcięcie szyn; przycisk w trakcie przerywa |
| **AKTUALIZACJA** | ECU zapowiedziało aktualizację HMI albo zasobów (H.2, J.1) | postęp i „NIE ODŁĄCZAJ ZASILANIA”; w samym bootloaderze ekran jest ciemny | koniec albo wycofanie transakcji |
| **NIEZGODNA WERSJA** | inna wersja protokołu w ramce ECU (DTC-COM-04) | tylko komunikat i obie wersje (SYS-COM-005a) | zgodna wersja |
| **BRAK ŁĄCZNOŚCI** | 300 ms bez poprawnej ramki (HMI-UI-003); zaraz po starcie 500 ms, bo ECU wstaje do 200 ms (ECU-PWR-003) | tylko „BRAK ŁĄCZNOŚCI Z ECU”, żadnych danych | 3 kolejne poprawne ramki stanu — pojedyncze ramki przy złym styku nie przełączają ekranu tam i z powrotem |
| **AWARIA** | ECU zgłasza zatrzask K4 | komunikat P3 na całym ekranie (B.3.4) i odblokowanie (niżej, J.7) | stan ECU bez zatrzasku |
| **NORMALNY** | poprawne ramki, żaden z powyższych | ekran główny profilu albo menu; elementy stałe zawsze na wierzchu | — |

**Ekran wygaszony (HMI-PWR-005)** nie jest osobnym stanem: po 3 min bez przycisku i bez pracy silnika gaśnie samo podświetlenie, HMI dalej odbiera ramki. Dotyczy też AWARII, bo w niej ECU nie usypia i świecący ekran rozładowałby akumulator (`scripts/hmi_szyny.py`: 90 zamiast 208 mA). Zapala go przycisk, rozruch albo praca silnika, nowy komunikat P3 i „ODŁĄCZ AKUMULATOR” (DTC-OUT-04). Naciśnięcie, które zapala ekran, niczego nie wybiera — także nie odblokowuje K4.

**Znaki dokładane do każdego stanu z danymi:** „TRYB KALIBRACJI” (D.2), czerwona ramka trybu deweloperskiego (D.4), kreska zamiast biegu między położeniami (G.4).

**Kolejność startu:** watchdog i CAN → pierwsza ramka życia ≤ 0,5 s od włączenia zasilania → układ graficzny i panel (J.1) → animacja startowa. Animacja gra tylko wtedy, gdy ECU jest w GOTOWOŚCI i nie ma komunikatu P2 ani P3; przerywa ją przycisk, rozruch i każde ostrzeżenie. Po restarcie HMI w jeździe animacji nie ma.

### J.3 Nadzór i usterki samego ekranu (HMI-SYS-001, HMI-SYS-003, 2.01.2027)

Zasada: **ciemny ekran jest lepszy niż zamrożony**, bo zamrożone obroty wyglądają jak prawdziwe. Zamrożony obraz znika w ≤ 300 ms (`scripts/hmi_grafika.py` p. 8). ECU i silnik pracują bez zmian.

| Co się psuje | Po czym HMI to poznaje | Co robi | Kod |
|---|---|---|---|
| **Program zawieszony** | watchdog 250 ms (235–271 ms); odświeżany, gdy odmeldowały się odbiór CAN, rysowanie i przyciski | reset; rezystory ściągają resety układu graficznego i pamięci, obraz znika; przyczyna resetu w ramce identyfikacji i w logu ECU | — |
| **Układ graficzny stoi** | licznik klatek bez zmiany w 2 kolejnych odczytach co 50 ms (normalnie przybywają 3) albo zgłoszony błąd koprocesora | od razu gasi podświetlenie i uruchamia układ od nowa (J.1); po 3 nieudanych próbach ekran zostaje ciemny, próba co 60 s (jak SYS-COM-010) | DTC-HMI-08 po 3. próbie |
| **Pamięć obrazów** | przy starcie 3 próby bez odpowiedzi albo obie kopie zasobów systemowych z błędną sumą | **ekran awaryjny**: obroty, temperatura, bieg, numer profilu i teksty ostrzeżeń czcionką wbudowaną w układ graficzny (bez polskich znaków; tylko tu obraz obraca sam układ) | DTC-HMI-07 |
| **Podświetlenie** | BL_FAULT_N niski w ponad połowie odczytów co 10 ms przez 2 s; sprawdzane, gdy ekran ma świecić, zasilanie HMI ≥ 7,0 V, nie pracuje rozrusznik i minęły 2 s po nim oraz 0,5 s od włączenia | nic nie przełącza — sterownik sam przerywa i wraca (J.1) | DTC-HMI-09 |
| **Termistor przy ekranie** | odczyt < 5 % albo > 97 % napięcia odniesienia przez 2 s; −40…+100 °C to 8,3–96,6 % (`scripts/hmi_przyciski.py` p. 3) | jasność bez ograniczenia (decyzja Pawła 2.01.2027) | DTC-HMI-06 |
| **Czujnik światła** | brak odpowiedzi albo wartość poza zakresem przez 2 s | jasność automatyczna 100 %; ręczna bez zmian | DTC-HMI-05 |
| **Układ ekranu użytkownika** | suma kontrolna, wersja (J.6) | układ fabryczny | DTC-HMI-04 |

**Zasilanie HMI:** napięcie 12 V i 5 V na płytce HMI, temperatura panelu i natężenie światła idą do ECU w ramce wolnozmiennej — do logu i aplikacji, bez własnych kodów. Poniżej 6,5 V na HMI przyciski nie są odczytywane (okna policzone od 6,5 V, HMI-UI-009), bez kodu.

**Czego HMI nie wykryje:** przepalonej pojedynczej diody w ekranie, odłączonego głośniczka, brudnego okienka czujnika światła, powolnej zmiany termistora w granicach zakresu.

### J.4 Co da się zrobić z ekranu (HMI-UI-019, decyzje Pawła 2.01.2027)

Wszystko także przy pracującym silniku. Tu jest zakres; układ menu, kolejność i wygląd to osobny punkt etapu HMI (O-083).

| Funkcja | Gdzie pamiętane | Po uśpieniu | Warunek sprawdzany przez ECU |
|---|---|---|---|
| Profil map 1–3 (ECU-IGN-039) | ECU | zostaje | nie w trakcie strojenia ani zapisu map |
| Światła: wyłączone, mijania, drogowe (ECU-AUX-004) | ECU | wyłączone, świecą postojowe | — |
| **Aux 1–3: włącz, wyłącz (ECU-AUX-008)** — widoczne tylko udostępnione w aplikacji | ECU | wyłączone | silnik pracuje |
| Jednostki: km/h albo mph, °C albo °F | ECU (konfiguracja użytkownika) | zostają | — |
| Data i godzina (ECU-LOG-011) | ECU (zegar) | idzie dalej | — |
| Jasność automatyczna albo ręczna, motyw, dźwięk (J.5) | HMI | zostają | — |
| Lista trwających usterek (HMI-UI-008) | — | — | — |
| Historia usterek (E.2.5) | ECU | zostaje | tylko odczyt; kasowanie w aplikacji |
| Odblokowanie K4 (HMI-UI-010) — poza menu, z komunikatu P3 | — | — | wał zatrzymany ≥ 2 s (ECU-SAF-029) |

**Tylko w aplikacji:** obwód koła, akumulator, rodzaj lampy, czujnik biegu, przypisanie i udostępnienie wyjść, odstęp ogranicznika, układ ekranu i krzywa jasności, kasowanie kodów, kalibracja.

**Zasady:** HMI wysyła stan docelowy i pokazuje stan z ramki ECU (K.6); odmowa = krótki komunikat z przyczyną. Komunikaty P2 i P3 pojawiają się nad otwartym menu, a przy pracującym silniku obroty zostają widoczne także w menu. Wybór i potwierdzenie nigdy na P4 (HMI-UI-009).

### J.5 Jasność, motyw i dźwięk (HMI-UI-014, -018, -020, decyzje Pawła 2.01.2027)

**Jasność:** poziom = min(automat albo ręczna, ograniczenie temperaturowe).
- **Automatyczna (fabrycznie):** < 10 lx → 5 %, 10–1000 lx → rampa logarytmiczna, > 1000 lx → 100 %; średnia z 2 s, zmiana przy różnicy ≥ 5 %. Krzywa edytowalna w aplikacji.
- **Ręczna:** 5–100 %, pamiętana na stałe, czujnik światła jej nie zmienia. W pełnym słońcu 5 % daje kontrast 1,1 : 1, a 3 : 1 dopiero ok. 84 % (`scripts/termika_hmi.py`) — ryzyko zaakceptowane (`otwarte.md` rozdz. 9).

**Motyw jasny albo ciemny:** menu, komunikaty i trzy fabryczne ekrany główne. Ekran z edytora zostaje w kolorach użytkownika, elementy stałe — w stylu stałym (HMI-UI-012).

**Dźwięk:** tylko cztery zdarzenia — komunikat P3, pas P2, DTC-ENG-01 i DTC-OUT-04. Raz, gdy zdarzenie się zaczyna, także przy wygaszonym ekranie; ≤ 100 ms od ramki ECU, z czego 19 ms zajmuje włączenie wzmacniacza (J.1). Dwa zdarzenia naraz — jeden dźwięk. Po restarcie HMI trwające zdarzenie gra raz od nowa. Melodia i długość — O-083.

**Zapis:** jasność, motyw i dźwięk w pamięci zasobów HMI (64 KB, rekordy H.3) — nowy rekord dopisywany w wolnym miejscu, więc zapis w jeździe niczego nie kasuje; sektor kasowany tylko przy starcie HMI albo po zgaszeniu silnika. Uszkodzony zapis → automat, motyw fabryczny, dźwięk włączony.

### J.6 Plik układu ekranu (HMI-UI-012, -013, -016, 2.01.2027)

Jeden plik = zestaw: 3 układy (po jednym na profil) i wspólna biblioteka obrazów, najwyżej 3 MB.

| Część | Zawartość |
|---|---|
| Nagłówek | znacznik pliku, wersja formatu (główna.poboczna), rozdzielczość 480 × 320, liczba układów i obrazów, długość, CRC-32 całości |
| Układ × 3 | najwyżej **64 elementy po 32 bajty** (2 KB na układ; ekran wzorcowy ma ok. 25): rodzaj (wartość, pasek, wskaźnik, etykieta, obraz), numer wielkości, położenie, rozmiar, kolory, czcionka, zakres, obraz |
| Tabela obrazów | numer, format ASTC, wymiary, miejsce w pliku, długość, CRC-32 |
| Obrazy | obrócone o 90° do kierunku panelu (J.1) |

- **Numery wielkości** z tego samego źródła co ramki CAN (K.2); raz nadany numer nie zmienia znaczenia. Wielkość nieznana w tej wersji firmware → kreski `---` w tym polu, reszta układu działa.
- **HMI odrzuca cały zestaw** (układ fabryczny + DTC-HMI-04), gdy nie zgadza się CRC, wersja główna albo rozdzielczość, element wychodzi poza ekran albo wskazuje brakujący obraz. Wyższa wersja poboczna jest przyjmowana, nieznany rodzaj elementu pomijany.
- **Aplikacja sprawdza to samo przed wysłaniem**, a do tego listę wyświetlania ≤ 1536 poleceń i pamięć graficzną ≤ 768 KB razem z elementami stałymi i menu (HMI-UI-015).

### J.7 Pozostałe ustalenia

- Przy utracie komunikacji z ECU — komunikat o błędzie i **wygaszenie danych** (decyzja L11). Żadna wartość nie jest wyświetlana, żeby nie wprowadzać w błąd zamrożonym odczytem
- Po resecie MCU wymagana poprawna **reinicjalizacja koprocesora EVE4** (decyzja L22) — układ i pamięć startują od zera (J.1)
- **Uśpienie na polecenie ECU po CAN** (sekwencja: `produkt.md` rozdz. 6.4). ECU dyryguje; HMI potwierdza **po fizycznym wysłaniu ramki** i dopiero wtedy przechodzi w Go-to-Sleep; naciśnięcie przycisku w trakcie przerywa usypianie. **Własny timeout awaryjny 30 s** bez ramek z ECU. Obsługa zignorowanego Go-to-Sleep jak w ECU (A.4)
- **Wybudzanie przyciskiem (od 18.10.2026):** drabinka przycisków jest węzłem WAKE transceivera HMI, ten sam rezystor 2,2 kΩ w pracy i w uśpieniu (1.01.2027); naciśnięcie włącza szyny HMI, firmware startuje od zera i dopiero wtedy ADC określa, który przycisk. **Nacisk budzący tylko budzi.** Przy starcie ta sama sekwencja odczytu ERR_N co w ECU (A.4)
- **Jasność wg temperatury (HMI-UI-004, decyzja Pawła 11.11.2026):** pełna jasność do 70 °C panelu; powyżej ograniczenie do 50 % i zgłoszenie DTC-HMI-03 do ECU; powrót poniżej 67 °C. Temperatura panelu = czujnik + przesunięcie z T-UI-004. Ściemnianie w zakresie pracy odrzucone — podświetlenie to ~10 % ciepła na słońcu (`produkt.md` 8.2)
- Przy zasypianiu: zakończenie zapisów, potwierdzenie do ECU, TJA1043 w Go-to-Sleep — szyny HMI gasną przez INH

**Przyciski (O-035, decyzje Pawła 9.11.2026; sprzęt: `produkt.md` 8.3):**
- Odczyt r co 5 ms; stan przyjęty po **4 kolejnych próbkach w tym samym oknie** (20 ms) — mieści się w HMI-UI-001.
- Stan **nieprawidłowy** (kombinacja bez P4, wartość poza oknami) — brak komendy. Trwa **> 1 s → DTC-HMI-01**.
- **Zwarcie kabla** (r < 0,016) **> 1 s → DTC-HMI-01**.
- Przycisk trzymany **> 30 s** — uznany za zablokowany, ignorowany do zwolnienia, **DTC-HMI-02**.
- Przycisk trzymany w chwili wybudzenia — ignorowany do zwolnienia (nacisk budzący tylko budzi).
- Zgłoszenia DTC idą po CAN do logu ECU.

**Potwierdzenie odblokowania K4 (HMI-UI-010)** — jedyna komenda z HMI wpływająca na silnik (start i kill idą wprost do ECU):
- naciśnięcie P1 **rozpoczęte po wyświetleniu komunikatu**, trzymane **≥ 1 s**, bez stanu nieprawidłowego w trakcie;
- ramka potwierdzenia niesie **identyfikator komunikatu, który był wyświetlony**, i licznik; ECU przyjmuje ją tylko dla komunikatu aktywnego w tej chwili — potwierdzenie starego ekranu nie działa na nowy;
- warunek zatrzymanego wału i pozostałe zasady odblokowania — B.4.

**Dane nieaktualne (HMI-UI-011):** każda wartość ma znacznik świeżości z licznika ramki, z której pochodzi. Wartość z ramki starszej niż **3 okresy nadawania** — kreski `---` w miejscu tej wartości, niezależnie od pozostałych. Utrata całej komunikacji — HMI-UI-003 (300 ms).

**Wygląd ekranu (HMI-UI-012, -013, decyzje Pawła 25.11.2026):** układ z pełnego edytora w aplikacji — widgety, czcionki z zestawu, własne obrazy; bez reguł czytelności. Firmware rysuje układ użytkownika, a **nad nim** elementy stałe: pas usterek P2/P3, symbol usterki P1, ikona wykrzyknika (E.2.5) i numer profilu map, w stałym stylu na własnym nieprzezroczystym tle. Ekrany P3 (K4) i potwierdzenie odblokowania zasłaniają układ w całości. Przy starcie kontrola sumy i wersji układu (J.6); błąd → układ domyślny z firmware + DTC-HMI-04.

**Zostaje:** wygląd ekranów, układ i nawigacja menu, ikony, treść i grafika komunikatów, melodie — punkt UI/UX etapu HMI, przed kodem ekranu (O-083, decyzja Pawła 2.01.2027).

---

## K. Protokoły USB i CAN — znaczenie komend (O-043, decyzje Pawła 27.11.2026)

**Zasada nadrzędna: ECU sprawdza każdą komendę samo** — rolę, stan, zakres wartości — niezależnie od nadawcy. Aplikacja desktop, pyXCP, CANape i własny skrypt mają przy tej samej roli te same uprawnienia. **Każdy skutek ma w firmware jedną funkcję wykonawczą z kontrolą warunków** (aktywacja map, zapis profilu granic, kasowanie, zapis pamięci). Wszystkie komendy prowadzące do tego skutku przechodzą przez nią, np. aktywacja zestawu map komendą własną i standardowym `SET_CAL_PAGE`. Bez tego druga droga do tego samego skutku omija blokadę.

### K.1 Wybór protokołów

| Łącze | Protokół | Powód |
|---|---|---|
| USB (aplikacja, narzędzia) | **XCP** (ASAM MCD-1 XCP), transport szeregowy SxI przez **USB CDC**; opis zmiennych i map w pliku **A2L** generowanym przy budowaniu z pliku ELF | Standard pomiaru i kalibracji ECU — dane na żywo (DAQ), kalibracja stronami, programowanie (PGM), dostęp do pamięci, ochrona zasobów wyzwaniem–odpowiedzią. Działa z gotowymi narzędziami: **pyXCP** (LGPLv3+) do testów, CANape i INCA opcjonalnie. USB CDC — bez sterowników (APP-PLT-001) |
| CAN ECU ↔ HMI | **Ramki cykliczne** opisane w pliku **DBC**, z licznikiem i sumą kontrolną; **ISO-TP** (ISO 15765-2) do dużych transferów | Klasyczny CAN 500 kbit/s (SYS-COM-001). DBC czytają analizatory, ISO-TP to standardowa segmentacja przy ramkach 8 B |

**Podzbiór, nie całość:** z XCP używamy komend wymienionych w K.4; komendy własne (transakcje, kasowanie, tryby) idą przez `USER_CMD`. **Protokołu UDS nie ma** — według UDS są tylko numery, opisy i bajt stanu kodów usterek (decyzja Pawła 30.12.2026, E.3). Bootloader (H.4) obsługuje tylko połączenie, identyfikację i PGM.


**Sprzęt USB (arkusz 6.2, decyzje Pawła 12.12.2026, SYS-COM-016):** port izolowany galwanicznie (ISOUSB211-Q1). **USB_DET (PC13)** = obecność kabla (strona laptopa izolatora zasilona z VBUS). Reguły: (1) USB_DET czytany najwcześniej **10 ms** po starcie (start izolatora ≤ 8 ms); (2) podciąganie D+ procesora (DPPU) włączane **tylko przy USB_DET wysokim** — izolator odbija je na stronę laptopa, więc procesor decyduje, kiedy ECU zgłasza się laptopowi (aplikacja i bootloader w trybie odzyskiwania, H.4, dopiero gdy stos USB gotowy); (3) **opadnięcie USB_DET = utrata USB** (K.2 „Własność sesji”, ECU-SAF-011a): wycofanie transakcji i koniec sesji bez czekania na timeout; (4) USB_DET wysoki bez enumeracji (ładowarka USB-C bez linii danych) — stan normalny, bez usterki; (5) USB nie budzi ECU — uśpione ECU nie widzi kabla, po wybudzeniu przyciskiem USB_DET jest aktualny. PC13: wejście bez przerwania w trybach niskiego poboru — zbocza tylko przy włożeniu/wyjęciu kabla (errata LSE, produkt.md 3.1).
### K.2 Zasady wspólne

| Temat | Zasada |
|---|---|
| **Kolejność bajtów** | Little-endian na USB i CAN; XCP zgłasza ją w `CONNECT` |
| **Jednostki i skalowanie** | Wartości całkowite ze skalą i przesunięciem. **Jedno źródło definicji sygnałów w repozytorium**, z którego generowane są nagłówki C, A2L i DBC — ręczna edycja A2L lub DBC jest niedozwolona |
| **Zgodność opisu z firmware** | Identyfikator wersji (EPK) w pamięci ECU i w A2L; aplikacja porównuje je przy połączeniu i z niezgodnym A2L nie pracuje. Wersja protokołu `major.minor.patch` — SYS-COM-005, APP-COM-001 |
| **Świeżość** | CAN: licznik w ramce i timeout 3 okresy (SYS-COM-004, HMI-UI-011). USB: pakiety DAQ ze znacznikiem czasu ECU; aplikacja oznacza wartość jako nieaktualną po 3 okresach listy DAQ — ta sama reguła |
| **Własność sesji** | Jedno połączenie USB naraz (jeden master XCP). `CONNECT` przy otwartej transakcji z poprzedniej sesji wycofuje ją. Utrata USB (odłączenie lub brak VBUS — USB_DET niski, od 12.12.2026; zawieszenie hosta — brak ramek SOF) kończy sesję: wycofanie transakcji, koniec sesji strojenia (ECU-SAF-011a), koniec trybu kalibracji (D.2). Tryb deweloperski trwa do uśpienia (D.4), ale **każda nowa sesja USB odblokowuje go ponownie** wyzwaniem–odpowiedzią — aplikacja robi to sama hasłem zapamiętanym na czas działania programu |
| **Powtórzenia — USB** | XCP to pytanie–odpowiedź, jedna komenda naraz. Nagłówek SxI z licznikiem pakietów i sumą kontrolną: pakiet z błędną sumą lub powtórzonym licznikiem ECU odrzuca. **Zapisy danych niosą adres** — po błędzie aplikacja ustawia adres na nowo (`SET_MTA`) i ponawia zapis, który daje ten sam stan. **Komendy o skutku jednorazowym** (zatwierdzenie transakcji, aktywacja, wejście w kalibrację, reset) niosą numer; ECU pamięta ostatni wykonany numer i na powtórzenie odpowiada wynikiem pierwszego wykonania, bez ponownego wykonania |
| **Powtórzenia — CAN** | Licznik i suma kontrolna (SYS-COM-002, -003). **Żądania z HMI niosą stan docelowy, nie przełączenie** („ustaw mijania”, nie „przełącz światła”) — powtórzona ramka nie zmienia wyniku |
| **Odmowa** | Kod błędu XCP (`ERR_ACCESS_DENIED`, `ERR_ACCESS_LOCKED`, `ERR_OUT_OF_RANGE`, `ERR_SEQUENCE`, `ERR_WRITE_PROTECTED`, `ERR_CMD_BUSY`) **i kod przyczyny Dust ONE** (np. wał się obraca, silnik uzbrojony, brak trybu kalibracji, poza profilem granic, VBAT < 12,0 V, kill switch w RUN). Odmowa nie zmienia stanu ECU; aplikacja pokazuje przyczynę (APP-UI-003) |
| **Czas odpowiedzi** | Limit odpowiedzi na komendę (T1 w A2L) — ustalany w implementacji z pomiaru najdłuższej zwykłej komendy. Operacje dłuższe (kasowanie sektorów, kopiowanie) ECU zgłasza zdarzeniem „trwa” (`EV_CMD_PENDING`), więc aplikacja nie uznaje ich za zerwanie |
| **Bezczynność transakcji** | **5 s** bez komendy dotyczącej otwartej transakcji → ECU ją wycofuje (stan sprzed zapisu, APP-COM-006). Czas operacji zgłoszonej jako „trwa” się nie wlicza. Decyzja Pawła 27.11.2026 |

### K.3 Role

| Rola | Wejście | Dostęp | Koniec |
|---|---|---|---|
| **Użytkownik** | `CONNECT` | DAQ i odczyt **wyłącznie zmiennych i obszarów opisanych w A2L** (mapy, konfiguracja, kody usterek, liczniki, czarna skrzynka); zapis map i konfiguracji użytkownika w transakcji; aktywacja map (ECU-SAF-011); kasowanie kodów i AWARII; **test wentylatora, świateł i aux** (E.2.8); aktualizacja (ECU-BTL-001); zasoby HMI | rozłączenie, utrata USB, uśpienie |
| **Kalibracja** | Użytkownik + gest kill switch i START razem 3 s przy nieruchomym wale + potwierdzenie w aplikacji **w ciągu 30 s** (D.2, decyzja Pawła 27.11.2026) | Dodatkowo: profil granic i konfiguracja sprzętowa (wał nieruchomy), tryb stanowiskowy (ECU-SAF-011) | rozłączenie, utrata USB, uśpienie |
| **Deweloper** | Wyzwanie–odpowiedź z hasłem (`GET_SEED` / `UNLOCK`, ECU-SAF-035) | Wszystko powyżej oraz odczyt i zapis dowolnego adresu, `MODIFY_BITS` na rejestrach, DAQ dowolnych adresów, monitor i nadawanie CAN, testy wszystkich wyjść, wstrzykiwanie usterek, pamięć HMI przez ISO-TP (D.4) | uśpienie (D.4) |

**Dlaczego użytkownik czyta tylko obszary z A2L:** odczyt niektórych rejestrów peryferiów kasuje flagi (dane odbiornika, flagi statusu). Przypadkowy odczyt z narzędzia pomiarowego mógłby zaburzyć pracę ECU. Deweloper wie, co czyta, a blokady sprzętowe — kill switch, bramka AND zapłonu, ENDRV, klucz masy rozrusznika — działają w każdej roli.

### K.4 Katalog operacji USB

| Operacja | Komendy XCP | Rola | Warunki sprawdzane przez ECU | Powtórzenie, przerwanie |
|---|---|---|---|---|
| Połączenie, identyfikacja | `CONNECT`, `GET_STATUS`, `GET_ID`, odczyt EPK i wersji | — | — | Bez skutku |
| Dane na żywo | `FREE_DAQ`, `ALLOC_*`, `WRITE_DAQ`, `SET_DAQ_LIST_MODE`, `START_STOP_*` | U: z A2L; D: dowolne | Konfiguracja ponad przepustowość USB lub budżet procesora — odmowa (`ERR_DAQ_CONFIG`) | Konfiguracja nadpisywana |
| Odczyt map, konfiguracji, kodów, liczników, czarnej skrzynki | `SET_MTA` + `UPLOAD`, `BUILD_CHECKSUM` | U | Obszar z A2L | Bez skutku |
| Strojenie — zapis komórek | `SET_MTA` + `DOWNLOAD` do kopii roboczej w RAM | U | Zakres zmian (B.5.1), limity skoku (B.5.3), blokada obszaru (B.5.2), profil granic (D.1) — przy każdym zapisie | Zapis z adresem — ten sam stan |
| Aktywacja zestawu map | `USER_CMD` „aktywuj” albo `SET_CAL_PAGE` w trybie ECU | U (stanowiskowo: K) | ECU-SAF-011, D.3: komplet, suma, zgodność z granicami; MVP-A — rozbrojony silnik | Numer żądania |
| Zapis trwały map, konfiguracji użytkownika | Transakcja K.5 | U | Zapis atomowy (H.3) | Transakcja |
| Profil granic, konfiguracja sprzętowa | Transakcja K.5 | K | Wał nieruchomy, tryb kalibracji (D.2) | Transakcja |
| **Nauka położenia: czujnik przechyłu** (G.3) | `USER_CMD` — krok i położenie, ECU uśrednia 2 s; zapis transakcją K.5 | K | Wał nieruchomy; ruch ≤ 0,05 g; wynik w granicach z G.3 | Ponowny pomiar nadpisuje poprzedni |
| **Nauka położeń biegów** (G.4) | `USER_CMD` — bieg, ECU uśrednia 2 s; zapis transakcją K.5 | U | Wał nieruchomy; czujnik włączony; odstępy i przeskok wg G.4 | jw. |
| Potwierdzenie trybu kalibracji | `USER_CMD` | U | Gest w ostatnich 30 s, wał nieruchomy | Numer żądania |
| **Kasowanie kodów usterek** | `USER_CMD` | U | **Wał zatrzymany: ≥ 2 s bez zbocza z czujnika wału** (jak ECU-SAF-029). Jeden krok (decyzja Pawła 27.11.2026) | Powtórzenie nieszkodliwe. Przyczyna trwająca — kod wraca |
| **Kasowanie stanu AWARIA** (DTC-SAF-03) | `USER_CMD` | U | Jw. Kasowanie **zeruje licznik resetów watchdoga** (ECU-SAF-006) i jest **zapisywane w dzienniku**; migawki zostają | Powtórzenie nieszkodliwe |
| **Test wyjścia: wentylator, światła, aux** (E.2.8) | `USER_CMD` — kanał, włącz / stop | U | GOTOWOŚĆ, wał zatrzymany ≥ 2 s; kanał z funkcją wentylator, światła albo aux; ≤ 10 s, odmierza ECU (ECU-DIA-009) | Numer żądania; utrata USB, START albo zbocze wału kończy test |
| Zegar | `USER_CMD` — czas docelowy | U | — | Wartość docelowa |
| Aktualizacja ECU + HMI | `PROGRAM_START`, `PROGRAM_CLEAR`, `PROGRAM`, `PROGRAM_VERIFY`, `PROGRAM_RESET` | U | ECU-BTL-001 przed rozpoczęciem i w trakcie; transakcja pakietu H.2 | Bezczynność 5 s → obraz *nowy* nieważny, praca na dotychczasowym |
| Zasoby wyglądu HMI | Transakcja K.5, ECU przekazuje do HMI przez ISO-TP | U | Warunki trybu aktualizacji (SYS-COM-001a); HMI sprawdza zasoby (HMI-UI-013) | Transakcja |
| Wejście w tryb deweloperski | `GET_SEED`, `UNLOCK` | U → D | ECU-SAF-035; wyzwanie jednorazowe | Odpowiedź z innej sesji nie działa |
| Pamięć, rejestry ECU | `SET_MTA` + `UPLOAD` / `DOWNLOAD`, `SHORT_*`, `MODIFY_BITS` | D | Rejestry zapłonu przez obsługę uprzywilejowaną (D.4); blokady sprzętowe zostają | `MODIFY_BITS` nie jest idempotentne — aplikacja nie ponawia go sama |
| Monitor i nadawanie CAN, testy wszystkich wyjść, wstrzykiwanie usterek, pamięć HMI | `USER_CMD`; HMI przez ISO-TP | D | Blokady sprzętowe zostają | Numer żądania |

### K.5 Transakcje (APP-COM-006)

`BEGIN` (numer transakcji, obiekt, rozmiar, wersja formatu) → zapis danych → `VERIFY` (CRC-32 całości) → `COMMIT` albo `ABORT`.

- **Jedna otwarta transakcja naraz** — korzysta z miejsca „następny” z D.3, wspólnego ze zmianą profilu z HMI. `BEGIN` przy otwartej transakcji: odmowa (`ERR_CMD_BUSY`). Duże obiekty (obraz firmware, zasoby HMI) idą strumieniowo do S25FL128L albo do HMI, blokami nie większymi niż bufor.
- **Numer transakcji** (32 bity, losowany przez aplikację). `COMMIT` powtórzony z tym samym numerem: odpowiedź „zatwierdzono”, bez drugiego zapisu. `COMMIT` lub dane z innym numerem: odmowa (`ERR_SEQUENCE`).
- **Wycofanie:** `ABORT`; bezczynność 5 s; `CONNECT` nowej sesji; utrata USB; utrata warunku (np. kill switch w RUN podczas aktualizacji — ECU-BTL-001). Po wycofaniu obowiązuje stan sprzed `BEGIN`.
- **Po `COMMIT`** zapis atomowy (H.3) — zanik zasilania zostawia poprzednią poprawną kopię.

### K.6 CAN: ECU ↔ HMI

**Ramki cykliczne:** licznik 4-bitowy i CRC-8 (SAE J1850) liczone razem z identyfikatorem ramki — na wzór zabezpieczeń AUTOSAR E2E dla klasycznego CAN. Odbiór: zła suma — ramka odrzucona; licznik bez zmiany — powtórzenie, odrzucona; skok licznika o więcej niż 1 — ramka przyjęta, zgubione zliczone; brak ramki przez 3 okresy — timeout (SYS-COM-004).

**Priorytety (niższy identyfikator wygrywa arbitraż):**
1. Stan ECU: maszyna stanów, zatrzask, komunikat K4.
2. Żądania i życie HMI, odpowiedzi ECU na żądania.
3. Dane szybkozmienne (SYS-COM-002a).
4. Dane wolnozmienne (SYS-COM-002b).
5. ISO-TP: aktualizacja, zasoby, dostęp deweloperski. Ramki cykliczne zawsze wygrywają (SYS-COM-001a).

**Żądania HMI → ECU:** ECU jest właścicielem stanu. Żądanie niesie stan docelowy i numer. ECU sprawdza warunki, odpowiada numerem żądania i wynikiem (przyjęte albo odmowa z przyczyną). **HMI pokazuje stan z ramki stanu ECU, nie z własnego żądania.** Żądania: światła (ECU-AUX-004), aux 1–3 (ECU-AUX-008), profil map (ECU-IGN-039), jednostki, data i godzina (J.4), potwierdzenie K4 z identyfikatorem komunikatu (B.4, HMI-UI-010), zgłoszenia DTC z HMI.

**Ramki własne HMI:** ramka życia **co 50 ms** (stan z J.2, numer wyświetlanego komunikatu, naciśnięcia przycisków jako oznaka obecności kierowcy, trwające DTC-HMI) — 20 zgubionych pod rząd daje DTC-COM-01; ramka wolnozmienna (napięcia 12 V i 5 V na HMI, temperatura panelu, światło); identyfikacja przy starcie (SYS-COM-009) z przyczyną ostatniego resetu. Obciążenie policzone w `scripts/budzet_wykonalnosci.py`.

**ISO-TP:** aktualizacja HMI (H.2), zasoby wyglądu (HMI-UI-013), historia usterek z danymi zamrożonymi dla menu (E.2.5), dostęp deweloperski do pamięci HMI (D.4). Zasady transakcji jak w K.5, z tym samym progiem bezczynności 5 s. Parametry przepływu ISO-TP (rozmiar bloku, odstęp ramek) dobrane tak, by obciążenie wynosiło ≤ 80 % w trybie aktualizacji i ≤ 50 % poza nim (SYS-RES-003).

**Poza zakresem projektu (decyzja 2.10, 29.11.2026):** magistrala pozwala w przyszłości dołączyć zewnętrzne moduły (zawór wydechowy, silnik krokowy biegu jałowego) jako osobne węzły z własnym zakresem identyfikatorów w DBC — osobny projekt, bez prac w tym.

### K.7 Zostaje

- Lista ramek z identyfikatorami i okresami (DBC) oraz lista zmiennych A2L — z jednego źródła definicji, przy implementacji (Faza 5).
- Format pakietu aktualizacji (H.4).
- Wartość T1 — z pomiaru.
