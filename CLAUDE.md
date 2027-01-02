# CLAUDE.md — zasady pracy w projekcie ECU „Dust ONE”

Plik czytany na starcie każdej sesji Claude (Claude Code, czat, sesje w chmurze). Zawiera **zasady i mapę** — stan projektu jest w dokumentach, nie tutaj. **Aktualizowany przy każdej zmianie zasad pracy albo narzędzi**; `scripts/kontrola.py` sprawdza, czy każdy skrypt ma wiersz w tabeli narzędzi.

## Projekt

- ECU + HMI + aplikacja Windows dla motocykli enduro i adventure. **Wyłącznie motorsport**, bez homologacji drogowej. Właściciel i decydent: Paweł (DustWorx). Claude: inżynier produktu i architekt; Paweł buduje sprzęt i wykonuje pomiary.
- **MVP-A:** Beta 300 RR 2015 — gaźnik, zapłon AC-CDI z fabryczną cewką, bez czujnika przepustnicy. Warianty **B/C** (TPI/TBI, zapłon DC-TCI; motocykle odniesienia **KTM 300 EXC TPI** i **KTM 300 EXC TBI**) później, ale **jedna płytka dla A/B/C** — każda decyzja sprzętowa uwzględnia B/C.
- Repozytorium: gałąź `Actual-documentation` jest jedynym wiążącym stanem; `Old-docs` to archiwum sprzed konsolidacji (bez rozwoju).

## Dokumenty — jedno źródło prawdy

| Plik | Zawartość |
|---|---|
| `README.md` | Stan i liczniki (wpisywane z wyniku `scripts/kontrola.py`) |
| `wymagania.md` | Wymagania z wartościami i weryfikacją + tabela pokrycia (rozdz. 20) |
| `produkt.md` | Co budujemy: komponenty, piny, zasilanie, HMI, budżety (rozdz. 9), obudowy (rozdz. 10) |
| `firmware.md` | Specyfikacja firmware A–J, macierz usterek DTC (B.2) |
| `otwarte.md` | Jedyny rejestr pozycji otwartych O-nnn, założenia Z-nn, ryzyka przyjęte świadomie |
| `proces.md` | Fazy, bramki G0–G5, kryteria odbioru, plan prac, wyposażenie pomiarowe |
| `HISTORIA.md` | Jedna linia na zmianę merytoryczną, z powodem, najnowsze u góry |

Katalogi: `measurements/` (procedury pomiarowe), `diagrams/`, `audit/`, `scripts/`. **Nie dokładać nowych dokumentów** — dopisywać do istniejących.

**Start pracy:** `otwarte.md` rozdz. „Co blokuje bramkę G0” i `proces.md` rozdz. 2 i 5 — dają stan i kolejność.

## Jak pracujemy — zasady Pawła

> „Bądź profesjonalny i nie marnuj mojego czasu generowaniem zbędnego tekstu. Bądź rzeczowy i konkretny w tym, co robisz. Podpowiadaj i pytaj, jeśli zajdzie potrzeba. Nie przytakuj na każdy mój pomysł i przedstawiaj lepsze rozwiązania, jeśli takie znajdziesz.”

- **Język polski.** Raportuj wynik inżynierski albo decyzję do podjęcia — nie opis operacji na plikach.
- **Claude pilnuje procesu i kolejności** (`proces.md` rozdz. 5, `otwarte.md`) i prowadzi przez nie Pawła.
- **Decyzje podejmuje Paweł** — **wszystkie pytania** w oknie wyboru z opcjami (nie w tekście odpowiedzi), opcja zalecana oznaczona; każde pytanie zrozumiałe samo w sobie, prostymi słowami, każda sprawa jako osobne pytanie. Własne dodatki Claude wypisuje osobno do akceptacji („Moje dodatki — sprzeciw?”).
- **Tłumaczenie i nauka (prośba Pawła 31.12.2026, zastępuje „sprzętu nie objaśniać”):** Paweł chce się przy projekcie uczyć elektroniki. Przy każdej decyzji i doborze części krótko: czym jest element, co robi w układzie i co decyduje o jego wartości (napięcie, prąd, ciepło, częstotliwość, tolerancja), z liczbą z naszego projektu — kilka zdań, nie strony. Firmware, pojęcia ECU i specyfikę motorsportu objaśniać prosto, z przykładem.
- **Niepewność zaznaczać wprost**, twierdzenia sprawdzać w kartach katalogowych i normach, podawać źródło. Paweł weryfikuje.
- **Zadania w tle:** gdy polecenie zostaje uruchomione w tle, od razu napisać Pawłowi, co to jest, po co i ile mniej więcej potrwa; po zakończeniu podać wynik (uwaga Pawła 23.12.2026).
- **Progi automatycznych działań ECU** (progi, czasy, kryteria): przed zapisaniem przejść przez realne sytuacje jazdy; to propozycja do akceptacji Pawła, nigdy samodzielna decyzja; każde takie wymaganie ma test negatywny. **Próg musi wynikać z pomiaru, symulacji albo karty, z liczbami pokazanymi w pytaniu — bez „mniej więcej” (uwaga Pawła 27.12.2026).** Zwykłe zgaśnięcie silnika nigdy nie zatrzaskuje błędu — tylko usterka ECU albo sygnał, że zawiódł czujnik.
- **Budżety i bilanse liczy skrypt**, nie proza.
- **Płytka** (`pcb/`, od 23.12.2026): projektuje Claude w KiCad; 6 warstw (decyzja 24.12.2026). **Projekt zamknięty 27.12.2026, po zmianie zapłonu (O-081) ponownie 31.12.2026 (decyzje Pawła)** — każda zmiana płytki albo sprawdzonego arkusza najpierw za zgodą Pawła, także poprawka znalezionego błędu (zasada przyjęta przez Pawła 27.12.2026). **Producent: JLCPCB**; w zamówieniu miedź wewnętrzna 1 oz, układ warstw JLC061611-7628, laminat FR4 TG155 (decyzje Pawła 31.12.2026). Po każdej zmianie płytki od nowa `jlcpcb.py`, `produkcja.py` i `gerber_spr.py` (pliki w `pcb/produkcja/`). Ścieżki (decyzja 23.12.2026): obwody krytyczne Claude rysuje ręcznie w `miedz.py`, proste sygnały prowadzi własny program `trasy.cpp`, a każdą sieć Claude potem sprawdza (`trasy_przeglad.py`, `prady.py`, `kill_zwarcia.py`); gotowych autorouterów nie używać. **Reguły prowadzenia (uwagi Pawła 24.12.2026):** jedna szerokość od środka pola do środka pola, bez przewężeń i bez podwójnych ścieżek tej samej sieci; pola miedzi prostokątne albo o stałej szerokości; pole lutownicze w całości na polu miedzi, sąsiednie elementy jednego obwodu w linii (uwaga Pawła 25.12.2026); ścieżka wchodzi w pole i przelotkę prosto przez środek, nie krzyżuje się z własną siecią, a masę na F i B łączy wylewka, nie osobne ścieżki; ścieżka kończy się w środku pola albo przelotki, nie na brzegu pola miedzi (uwagi Pawła 26.12.2026); ścieżka ≥ 0,20 mm od obcego pola lutowniczego; miedź ≥ 4 mm od środka otworu M3; nic na spodzie w rogach przy J8101 — tabela w `pcb/README.md`, pilnuje `trasy_normy.py` (0 wad). Co jest ręczne, a co z programu: `pcb/README.md`. Etapy, zasady i kolejność narzędzi w `pcb/README.md`; po każdej zmianie sieci, footprintu albo ścieżek uruchomić narzędzia z `pcb/narzedzia/` i `sprawdz.py --drc`; po przestawieniu elementów także `opisy.py` (żaden opis na polu lutowniczym ani na innym opisie — uwaga Pawła 23.12.2026).
- **Schemat** (`schemat/`): Paweł przegląda arkusze PDF; sprawdza poprawność połączeń z listą pin po pinie. **Po każdej zmianie arkuszy wysyłać cały `schemat/wynik/ECU-schemat.pdf`** (dla HMI `HMI-schemat.pdf`), nie wycinki. Zmieniony arkusz: nowa rewizja i `STATUS` zaczynający się od „DO PRZEGLĄDU”, krótki (mieści się w tabliczce). **Wartości elementów potwierdza Claude z kartami producentów** (dokument, rewizja, tabela lub rozdział w kolumnie „źródło”) — Paweł nie sprawdza kart (decyzja 28.11.2026). Arkusz z wartością ⚠ nie idzie do przeglądu.
- **Normy** (AUTOSAR, ISO 26262, ISO 16750, ISO 20653, IPC-2221B, AEC) — jako dobra praktyka dostosowana do wyrobu, nie 1:1.
- **Bezpieczeństwo nie zależy od firmware** — odcięcia sprzętowe jako podstawa.
- **Przyczyna zamiast maskowania (polecenie Pawła 31.12.2026, dotyczy też przyszłych projektów):** problemu nie zakrywać programem (dodatkowe czasy, wyjątki, filtry), tylko znaleźć przyczynę i usunąć ją, w sprzęcie, jeśli to możliwe; rozwiązanie wybierać na bieżąco z symulacji i obliczeń. Przykład: drgania od rozrusznika — stały próg 4 V w arkuszu 4.1 zamiast trzech reguł w programie.
- **Zapłon (decyzje Pawła 29–30.12.2026):** opiera się na zdarzeniach, które zawsze wypadają w tym samym miejscu obrotu (impulsy uzwojenia, początek i koniec wypustu), nie na czasie ani progach procentowych; nie kopiować fabrycznego CDI; przy każdej wątpliwości brak iskry w tym obrocie, iskra wraca sama. Przed podłączeniem ECU do motocykla każdy przypadek i każda funkcja przechodzi próbę na stole (`proces.md` 3.1).
- **ECU uniwersalne** (decyzja 8.12.2026): stopnie wyjściowe i bloki projektowane na obwiednię z kart katalogowych i założonych granic z zapasem, nie na pomiar jednej części Bety; stałe są tylko kanały rozrusznika i pompy (blokady).
- **Płytka jak najmniejsza**, bez mnożenia zabezpieczeń na każdy wymyślony scenariusz — ale elementów potrzebnych albo przydatnych przy problemie nie usuwać; każdy element ma uczciwe uzasadnienie. Bierne 0603 (Paweł lutuje ręcznie).
- **Komponenty:** AEC-Q100/Q200 i status Active; NRND dyskwalifikuje; element bez kwalifikacji tylko z zatwierdzonym odstępstwem (SYS-ENV-003b). Dostawcy w kolejności TME → Mouser → DigiKey (**Farnell odpada: konto tylko dla firm, Paweł firmy nie ma — 1.01.2027**; z LCSC tylko to, czego nie ma w Europie, np. procesor); element dopuszczony, gdy Active i na stanie u co najmniej 2 z nich. **Status cyklu życia sprawdzany dla każdego pełnego numeru osobno, na stronie Mousera albo producenta** — nie z agregatorów (Octopart) i nie dla rodziny (lekcja MX150, 19.12.2026). Elementy aktywne, mocy, bezpieczeństwa i ustalające progi — dobór przy rysowaniu arkusza, za zgodą Pawła; zwykłe R i C — numery w kroku BOM po arkuszu 9.1, z dostępnością w TME (decyzja 8.12.2026). Bez decyzji Pawła Claude dobiera samodzielnie tylko elementy bierne. **Diody serwisowe: pole 0603 i kolor, a część wybiera Paweł (decyzja 1.01.2027)** — nie szukać do nich kwalifikacji ani konkretnego producenta; podobnie przy innych drobiazgach bez wpływu na działanie brać zwykłą część, której w TME są tysiące.
- **Złącza:** typ wybiera Paweł; Claude przygotowuje porównanie producentów, kwalifikację i bilans (`scripts/zlacze_bilans.py`). Stan 20.12.2026: J8101 TE AMPSEAL 35 (złoto), J3101 Molex MX150L 2 × 2. HMI (31.12.2026): złącze główne Amphenol M12A-08PMMP-SF8002 z wtykiem M12A-08BFFM-SL8D01, gniazdo taśmy ekranu Hirose FH28K-50S-0.5SH, złącze głośniczka JST SM02B-GHS-TB (2.01.2027) (`produkt.md` 8.5).
- **Poza zakresem Claude:** pieniądze i zakupy, konstrukcja obudów (wymagania funkcjonalne tak), mocowanie czujnika biegu (O-031 — robi Paweł na samym końcu projektu; czujnik biegu jest opcją włączaną w aplikacji, domyślnie wyłączoną, i niczego nie blokuje — ECU-SEN-019). Odprowadzanie ciepła ECU — etap mechaniczny. Profil wibracji — poza G0, do czasu przyrządu.
- **Produkcja:** mała seria; płytka bez testów i programowania na linii produkcyjnej. ECU bez pól testowych — miejsca pomiaru w `produkt.md` 4.4.2 (decyzja Pawła 1.01.2027); HMI ma 8 pól (arkusz H8). Jedna rewizja PCB — pierwsza ma być ostateczna (4.12.2026).
- **Pomiary na motocyklu:** prowadzone razem krok po kroku — Claude podaje co i jak mierzyć (ustawienia oscyloskopu, czas), Paweł mierzy i zapisuje.

## Po każdej zmianie — obowiązkowo

1. **Spójność:** zmiana we wszystkich dotkniętych miejscach — wymaganie ↔ wiersz pokrycia (rozdz. 20) ↔ `firmware.md` ↔ `produkt.md` ↔ `otwarte.md`; nieaktualne zapisy poprawić od razu.
2. `python3 scripts/kontrola.py` — musi zakończyć się „Spójność potwierdzona — brak rozbieżności.”; liczniki w `README.md` z jego wyniku.
3. Linia w `HISTORIA.md` na górze tabeli: Data | Zmiana | Pliki | Powód.
4. Commit i **wypchnięcie na `Actual-documentation` — Claude robi sam po każdej skończonej i sprawdzonej zmianie (decyzja Pawła 23.12.2026)**: najpierw `git fetch`; gdy na GitHubie są commity, których nie ma lokalnie — najpierw je dołączyć, a przy konflikcie zapytać; nigdy `--force`, bez innych gałęzi. Po wypchnięciu sprawdzić, że `origin` = lokalny commit. Zmian zrobionych przez program Pawła (np. `.kicad_pro` po otwarciu w KiCad 10) nie dołączać bez pytania. Gdy sesja nie ma zapisu do repozytorium: paczka zip plików zmienionych od ostatniego wypchniętego commita (`git diff --name-only --diff-filter=AM origin/Actual-documentation..HEAD`, pliki usunięte wypisane osobno); po wypchnięciu przez Pawła weryfikacja świeżym klonem.
5. Zmiana zasad pracy albo nowy skrypt → wiersz w tym pliku (kontrolę skryptów robi `kontrola.py`).
6. **Pliki stanu — przy każdej zmianie stanu prac, nie tylko liczników:** `README.md` (Stan projektu, Gdzie jesteśmy i co dalej), `proces.md` (wiersze faz, plan prac), indeks „Co blokuje G0” i wiersz rejestru w `otwarte.md`, `schemat/README.md` (rewizja i status arkusza), diagramy w `diagrams/` przy zmianie architektury, części lub nazw (źródło Mermaid + PNG: `mmdc -i X.mermaid -o X.png -b white -s 2`). Część wycofana → dopisać ją do `WYCOFANE_CZESCI` w `kontrola.py`.
7. Arkusze zmienione → `python3 schemat/generuj.py` (PDF i netlista), `python3 scripts/bom.py` (BOM), `python3 scripts/wytyczne_pcb.py`, `python3 scripts/przeglad_schematu.py` (bez błędów) i pełny PDF do Pawła.
8. Numer producenta elementu → tylko w `schemat/dane/bom.py`, dla HMI w `schemat/dane/bom_hmi.py` (arkusz może podać wartość i „do doboru”); nowy numer czynny lub zmiana obsadzenia — zatwierdza Paweł. Numer sprawdzony w karcie producenta lub u dystrybutora przed wpisaniem (seria ERA-V koduje wartość czterema cyframi). **Etap BOM zamknięty 23.12.2026 (decyzja Pawła): ceny, sklepy i ilości zakupu prowadzi Paweł — Claude nie robi wycen ani koszyków.** Zamienniki pozycji o słabej dostępności → `ZAMIENNIKI` w tym samym pliku (zgodność: 1:1 / z warunkiem / inny footprint); kolejne dobierać, gdy Paweł zapyta. Zakup zamiennika przez Pawła = zmiana numeru głównego i rewizja arkusza.

## Konwencje

- **Język:** nazwy sieci, nazwy pinów układów i złączy, oznaczenia na sitodruku — po angielsku; każdy skrót wyjaśniony w `schemat/SKROTY.md` (nowa sieć → rozwinięcie w `scripts/skroty.py`) (decyzja Pawła 21.12.2026; sieci sprawdza `kontrola.py`, piny — `schemat/kontrola_schematu.py`); opisy (uwagi, komentarze przy etykietach, tabele elementów, dokumenty) — po polsku.
- **Wymagania:** `ECU|HMI|APP|SYS-XXX-nnn[a]`; znaczniki **[A]**, **[B/C]**, **[HW]**, **[poza G0]**; `[DO USTALENIA]` = wartość nieustalona (dla MVP-A blokuje G0). Decyzje zapisywane jako „Decyzja Pawła DD.MM.RRRR (O-nnn)”.
- **Testy:** `T-XXX-nnn`; każde wymaganie ma wiersz w tabeli pokrycia.
- **Usterki:** `DTC-GGG-nn`, grupy COM, HMI, ENG, IGN, INJ, OUT, PWR, SAF, SEN, SYS; klasy K1–K4; numer nie może się powtórzyć. To numery do dokumentów; na ekranie i w aplikacji **kod UDS i polski opis** (`firmware.md` E.3.3, decyzja Pawła 30.12.2026) — nowy kod od razu dostaje tam wiersz.
- **Pozycje otwarte:** `O-nnn` ze statusami D (decyzja) / M (mechanizm) / W (dowód); założenia `Znn` z warunkiem „Fałsz:”; ryzyka przyjęte — `otwarte.md` rozdz. 9.
- **Granice zasobów** (SYS-RES-001…003): procesor ≤ 60 %, pamięć programu, RAM, pamięci zewnętrzne i CAN ≤ 50 % (CAN ≤ 80 % tylko przy aktualizacji), pamięć graficzna i lista wyświetlania EVE4 ≤ 75 %.

## Narzędzia — `scripts/`

Ogólne:

| Skrypt | Do czego |
|---|---|
| `kontrola.py` | Spójność dokumentów i liczniki; każdy kod usterki ma kod UDS i opis (`firmware.md` E.3.3), bez powtórzeń; wiersze skryptów w CLAUDE.md; wycofane części poza zapisem o zmianie; rewizja i status arkuszy w `schemat/README.md` i licznik postępu schematu w `README.md` i `proces.md`; PDF i netlista nowsze niż arkusze; pliki produkcyjne z bieżącej płytki; PNG diagramów nowsze niż źródło — po każdej zmianie |
| `skroty.py` | Generuje tabelę sieci w `schemat/SKROTY.md` (rozwinięcia skrótów, znaczenie, arkusze) — po każdej zmianie nazw sieci; kompletność sprawdza `kontrola.py` |
| `schemat/generuj.py` | Arkusze schematu ECU (`schemat/ecu/`) i HMI (`schemat/hmi/`, numery H1–H9, od 31.12.2026): PDF + netlista CSV + kontrola (`schemat/README.md`) — po każdej zmianie arkusza; dopisek `ecu` albo `hmi` = tylko ten zestaw |
| `przeglad_schematu.py` | Przegląd całego schematu ECU i HMI (`ecu` albo `hmi` = tylko jeden) na netliście: etykiety międzyarkuszowe, sieci z jednym połączeniem, odsprzęganie, napięcia znamionowe C i R, piny procesora z podciągnięciem > 3,6 V, rozwarty dolny rezystor dzielnika ADC, elementy wariantowe na sieciach wspólnych — po każdej zmianie arkusza (wyniki: `schemat/PRZEGLAD.md`) |
| `bilans_szyn.py` | Prąd szyn PMIC (VDD3_3, VDD5, VSOUT1, VDD6) z netlisty — każdy element na szynie ma pozycję (karta albo PRZYDZIAŁ, Z62); straty PMIC; po zmianie elementów na szynach |
| `wytyczne_pcb.py` | Sekcja „Wskazówki z arkuszy” w `schemat/PCB.md` z uwag arkuszy i opisów elementów; aktualność sprawdza `kontrola.py` |
| `bom.py` | Lista materiałowa HMI z `schemat/dane/bom_hmi.py` → `schemat/wynik/HMI-BOM.xlsx` (lista HMI, zakup razem z ECU A, części poza płytką) i `HMI-BOM.csv`; lista ECU z arkuszy i `schemat/dane/bom.py` → `schemat/wynik/ECU-BOM.xlsx` (do zakupu: ECU A z zamiennikami, różnice B i C, nieobsadzone, wtyki i narzędzia) i `ECU-BOM.csv` (pełna, A/B/C, kwalifikacja, status); błąd przy elemencie bez numeru i niezgodności arkusz ↔ BOM; `--sprawdz` wywołuje `kontrola.py`. Po każdej zmianie arkusza albo numeru — razem z `generuj.py` (numery „(BOM)” w PDF) |
| `budzet_wykonalnosci.py` | Budżet ECU i HMI: pamięć, RAM, procesor, CAN, S25FL128L |
| `harmonogram.py` | Podział pracy procesora ECU (`firmware.md` I.4): najgorszy czas reakcji przerwań zapłonu (≤ 10 µs), najgorszy koniec każdego zadania wobec terminu, obciążenie przy pełnych przydziałach wobec 60 %, zapas; po zmianie zadań, okresów albo przydziałów; błąd = kod 1 |
| `szkielet/build.sh` (uruchamiać przez `bash`) | Pomiar rozmiaru bibliotek ST kompilacją szkieletu (pobiera kompilator xPack i biblioteki ST) |
| `bilans_logu.py` | Czarna skrzynka i podział S25FL128L |
| `bilans_map.py` | Rozmiar profilu map i RAM na mapy (profil aktywny + „następny”) |
| `model_kata.py` | Model błędu kąta zapłonu dla obliczenia z poprzednich obrotów — od 30.12.2026 tylko materiał dla B/C (`firmware.md` C.1.2) |
| `zaplon.py` | **Wzorcowy zapis zasady zapłonu A** (`firmware.md` C.1.3–C.1.12; klasa `Zaplon` do przepisania na C) i próby na modelu płytki: zmierzone kopnięcia, rozrusznik (także z drganiami × 1,5 i × 2), koło w przód i w tył, 6 skrajnych MAX9926, stałe obroty, 17 usterek, kierunek ze znaku napięcia; dane w `scripts/dane/pomiary_zaplonu.npz`; błąd = kod 1 (ok. 25 s) |
| `zaplon_wal.py` | Ta sama zasada na modelu wału: słabe kopnięcia, puszczony rozrusznik, przegazówki, zablokowane koło, zatrzymanie wału; granice 1200 obr/min i 15 %, skutek iskry za wcześnie; błąd = kod 1 (ok. 55 s) |
| `drgania_uzwojenia.py` | (3.1) Napięcie na przewodzie uzwojenia wzbudzającego po zaniku prądu za diodą szeregową (O-081): model z pomiaru drgań 30.12.2026, wolna i szybka dioda, tłumik RC wobec 600 V; błąd = kod 1 |
| `ogranicznik_obrotow.py` | Ogranicznik obrotów (`firmware.md` C.2.2): prędkość i przyspieszenie tłoka, symulacja odcięcia całkowitego, stopniowego i płynnego (wybrane 27.12.2026) na biegach, w powietrzu i przy ograniczeniu do 5000 obr/min |
| `wal_wciskany.py` | Ogranicznik obrotów a wał z wciskanym czopem (`firmware.md` C.2.3): moment w połączeniu czopa przy odcince, zwykłej jeździe, poślizgu sprzęgła i zatarciu wobec szacowanej nośności wcisku; rozciąganie korbowodu |
| `kat_vr.py` | Pomiar krok 7: zbocze elektryczne VR i długość wypustu tarczą z wydruku i dwoma czujnikami szczelinowymi — symulacja dokładności; błąd = kod 1 |
| `kalibracja.py` | Kalibracja (`firmware.md` G): dane koła a sztuka ECU, sprawdzenie pliku koła na pracującym silniku (granica 2°), najwcześniejszy koniec wypustu (3° przed GMP), wywrotka po sześciu położeniach i zapisie „prosto” (65 ± 5°) i strome zbocza, okienka czujnika biegu, obwód koła; błąd = kod 1 (ok. 10 s) |
| `termika_hmi.py` | Termika i czytelność HMI w słońcu dla panelu RVT35HITNWC00-B, także przy jasności ręcznej; błąd = kod 1 (panel > 70 °C albo kontrast < 3:1) |
| `temperatura_procesora.py` | Temperatura krzemu STM32G474VET3 w ECU i w HMI wobec 130 °C z karty i zapasu 15 °C (SYS-ENV-003b), dla porównania zamiennik z końcówką 6; błąd = kod 1 |
| `drabinka_hmi.py`, `piny_mcu.py` | Drabinka przycisków HMI (okna rozpoznawania z błędami dzielników i ADC od 6,5 V; funkcji `odstep()` używają `hmi_can.py` i `hmi_przyciski.py`), przydział pinów procesora ECU |
| `piny_hmi.py` | Przydział pinów procesora HMI (STM32G474VET3, LQFP100) wobec tabel `schemat/dane/stm32g474vet_io.csv` (numery) i `stm32g474ret_io.csv` (funkcje portów z karty): funkcje, powtórzenia, piny z ograniczeniami, rezerwa ≥ 20 %; błąd = kod 1 |
| `ekran_eve.py` | HMI: czasy panelu, najgorsza linia ekranu wzorcowego wobec czasu linii BT818Q, pamięć graficzna, przesyłanie; błąd = kod 1 |
| `hmi_szyny.py` | HMI: szyna logiki 3,15 V (MCP16331) wobec granic BT818Q i panelu, pobór z ECU wobec bezpiecznika F5401, pobór podświetlenia (wzór z `podswietlenie.py`), uśpienie wobec przydziału 100 µA; błąd = kod 1 |
| `hmi_grafika.py` | (H3) Układ graficzny HMI: kondensatory i start kwarcu 12 MHz, moc w kwarcu, stabilizator 1,2 V, poziomy logiczne przy najniższej szynie, czasy łącza z procesorem i z pamięcią, rezystory podciągające, najdłuższy zamrożony obraz po zawieszeniu (300 ms); błąd = kod 1 |
| `hmi_linie.py` | (H4) Linie obrazu do panelu: rezystory szeregowe, zakłócenie zegara obrazu w taśmie (z warstwą masy i bez), czasy danych, łącze ustawień ILI9488, reset, prąd styków; błąd = kod 1 (ok. 10 s) |
| `hmi_can.py` | (H6) CAN i budzenie HMI: pin VBAT, węzeł przycisków przy wilgoci w złączu (porównanie trzech rezystorów), poziomy logiczne, szyna 5 V przy nadawaniu, terminacja i pojemność linii, dioda ESD, uśpienie; błąd = kod 1 |
| `hmi_przyciski.py` | (H7) Przyciski, pomiary i czujnik światła HMI: czas i pewność odczytu, dzielniki odłączane w uśpieniu, pomiar temperatury panelu i granice przerwy termistora, podświetlenie przycisków TLD1114-1EP (prąd, zwarcie, wyładowania 8 kV), łącze I²C; błąd = kod 1 |
| `hmi_zlacze.py` | (H8) Złącze główne HMI: zgodność styków z `produkt.md` 8.5, arkuszami i J8101 w ECU, prąd i sąsiedztwo styków, metalowa obudowa przez 1 µF i 1 MΩ do masy (wyładowania 8 i 15 kV, różnica mas), 6 diod serwisowych (prąd dla dowolnej LED 0603), pola testowe; błąd = kod 1 |
| `hmi_dzwiek.py` | (H9) Wyjście na głośniczek HMI: filtr impulsów z BT818Q, głośność, prąd i ruch szyny 3,15 V, włączanie bez trzasku, ciepło wzmacniacza; błąd = kod 1 |
| `hmi_wejscie.py` | (H1) Wejście i zasilanie HMI: dzielnik i dławik szyny 3,15 V, kondensatory, włączanie z INH, ciepło, zakłócenia na przewodzie z ECU, porównanie z drugą diodą TVS; błąd = kod 1 |
| `podswietlenie.py` | (H5) Podświetlenie HMI: dobór dławika (SEPIC, TLD5097EP) — symulacja takt po takcie: skakanie prądu przy 10/15/22 µH, prądy wobec nasycenia i progu, stabilność pętli, prąd diod przy włączeniu, rozruchu i zrzucie 35 V, sprawność, ochrona przed przepięciem, drgania na kluczu, jasność z procesora, temperatury; funkcji `sepic()` używa `hmi_szyny.py`; błąd = kod 1 (ok. 25 s) |
| `zlacze_bilans.py` | Bilans obwodów wiązki z etykiet arkuszy i kontrola przydziału pinów J8101 (arkusz 8.1) |
| `wejscia_adc.py` | Napięcia na pinach ADC przy zwarciu wiązki do akumulatora i bez zasilania procesora (O-073) |

Obliczenia arkuszy schematu (numer arkusza w nawiasie):

| Skrypt | Do czego |
|---|---|
| `ochrona_wejscia.py` | (1.1) Ochrona wejścia 12 V: impulsy ISO 7637-2, zrzut 35 V, −14 V, rozruch i praca od 7 V, prąd trzymania PTC F1101 wobec temperatury wnętrza |
| `bufor_vbat.py` | (1.1) Bufor VBAT_PROT: 6 × MLCC wobec kondensatora hybrydowego i 4 × MLCC — impuls 2a, SYS-ENV-009, bilans uśpienia, koszt (22.12.2026) |
| `esd_wejscia.py` | (4.2, 4.3, 5.2) O-077: wyładowanie ±8 kV (150 pF i 330 pF) na wejściach z wiązki — START_SW, koło i wałek (TVS + 1 kΩ), wejścia analogowe (TVS), kill; ładunek liczony z pojemnością malejącą pod napięciem; błąd = kod 1 |
| `dc_bias.py` | Z61: pojemność MLCC X7R/X7S pod napięciem pracy (C3244, VDD5, VDD3_3, VBUS izolatora, VBAT_PROT, VDD6) wobec wymagań; funkcji `zachowana()` używa `esd_wejscia.py`; błąd = kod 1 |
| `podtrzymanie.py` | (1.3) Domena podtrzymywana z ogniwa CR2032, bilans uśpienia |
| `blok_cdi.py` | (3.1) AC-CDI: próg ogranicznika, rozładowanie i prąd diody przy cewce D3107, kondensator 2 × 1,2 µF i energia iskry, straty (D3102 w szeregu, Q3103), granica prądu uzwojenia 2,2 A, obwiednia cieplna z płytą Al (złącza, PMIC, PTC) |
| `bramka_tyrystora.py` | (3.2) Impuls bramki tyrystora — najgorszy przypadek |
| `kill_progi.py` | (3.2) Progi okna kill obu ścieżek |
| `pomiary_wn.py` | (3.3) Dzielniki pomiarowe WN: kondensator i uzwojenie wzbudzające (ze znakiem, przesunięcie do VDDA/3), błędy i usterki rezystorów |
| `tci.py` | (3.4, 3.5) [B/C] Zapłon TCI: LVC, bramka, limit czasu ładowania, ograniczenie prądu |
| `wejscie_vr.py` | (4.1) Wejście VR MAX9926: czułość kanału 1, stały próg końca wypustu w kanale 2 (3,4–4,6 V), najwolniejszy obrót z iskrą; ścieżka Halla na pinie VR+ |
| `wejscia_ntc.py` | (4.2) Wejścia NTC: rezystor podciągający, błąd pomiaru |
| `kill_okno.py` | (4.3) Kill switch: poziomy RUN/STOP/przerwa, zapasy, przesunięcie masy od HMI |
| `pomiary_wewn.py` | (4.4) Pomiary wewnętrzne: VSOUT1, VDD5, akumulator, NTC na płytce |
| `profet.py` | (5.1) Wyjścia PROFET: IS, termika, dioda gasząca |
| `rozrusznik.py` | (5.2) Blokady rozrusznika i pompy |
| `lampa_pwm.py` | (5.3) Wyjście PWM lampy LED i odczyt linii |
| `hmi_zasilanie.py` | (5.4) Przełącznik zasilania HMI: uśpienie, łagodny start, zwarcie kabla i włączenie na zwarty kabel (temperatura kryształu Q5401 wobec 175 °C), prąd trzymania F5401; błąd = kod 1 |
| `wtrysk.py` | (5.5) [B/C] Driver wtryskiwaczy TLE9104SH |
| `usb.py` | (6.2) USB z izolacją ISOUSB211-Q1 |
| `pamiec_czujniki.py` | (7.1) Pamięć S25FL128L, AIS2IH, KP464 |
| `diody_serwisowe.py` | (9.1) Diody serwisowe: prądy diod w skrajnościach VF i szyn, bilans, pojedyncze usterki buforów KILL/ENDRV, wydłużenie impulsu CAN, łańcuch diody HV dla 500 V |

## Sprzęt i firmware

- ECU A, B, C i HMI: **STM32G474VET3** (LQFP100, do +125 °C), jeden numer wszędzie (decyzja Pawła 1.01.2027; zakup w LCSC, nr C2970837). Zapisy z 31.12.2026 o STM32G483VET6 są nieaktualne — nie wracać do nich. HMI: do tego układ graficzny BT818Q-R (EVE4) i pamięć 32 MB na własnej płytce + goły panel Riverdi RVT35HITNWC00-B (3,5", szkło klejone, podświetlenie do 80 mA) — decyzje Pawła 31.12.2026 (O-082); bez gotowego modułu, bez makiety, bez daszka. Płytka HMI (decyzje Pawła 1.01.2027, `produkt.md` 8.6): 67 × 60 mm (pod taśmą ekranu nie ma płytki, procesor na stronie od ekranu), 4 warstwy TG155 (In1 masa, In2 zasilanie 3,15 V — od 2.01.2027), złącze M12 w prawym górnym rogu patrząc od kierowcy, 4 × M3 do tylnej ściany, czujnik światła obok ekranu, J201 z diodami i polami testowymi na stronie od ekranu; reguły prowadzenia ścieżek i programy jak dla ECU (zmienna `PLYTA=HMI`), miedź ręczna i układ w `pcb/narzedzia/hmi/`. **Płytka HMI przyjęta przez Pawła i zamknięta 2.01.2027 — zmiany tylko za jego zgodą; pliki produkcyjne w `pcb/produkcja/HMI/` (te same programy, `PLYTA=HMI`), ustawienia zamówienia w `pcb/README.md`. Otwory w polach cieplnych zostają otwarte (decyzja Pawła 2.01.2027) — nie proponować ponownie.** **Ścieżki mają być w ładzie, nie tylko bezbłędne (uwaga Pawła 2.01.2027, po niej wszystko narysowane od nowa):** wiązki równoległe o równym odstępie, bez zbędnych załamań i przelotek; rozmieszczenie drobnych elementów i piny procesora dobiera się razem ze ścieżkami; przed pokazaniem płytki Pawłowi zmierzyć porządek (`trasy_normy.py`, zasady w `pcb/README.md`). Obudowę projektuje Paweł. Płytka deweloperska dla obu: Nucleo z STM32G474RE.
- **Piny procesora wyjść PROFET (decyzja Pawła 26.12.2026; arkusze 5.1 rew. G i 2.2 rew. L):** PF9 = światła postojowe (OUT1), PD12 = wentylator (OUT2), PB9 = światła mijania (OUT7), PA1 = światła drogowe (OUT8). Zapisy sprzed 26.12.2026 (PD12 postojowe, PF9 wentylator, PA1 mijania, PB9 drogowe) są nieaktualne — nie wracać do nich. W BTS7008-2EPA piny 12–14 to OUT0 (wejście IN0), a 8–10 to OUT1 (IN1). DSEL (PB0) niski = pomiar OUT2, 4, 6, 8, wysoki = OUT1, 3, 5, 7. Pełna tabela 8 kanałów: `firmware.md` C.3.
- Firmware jeszcze nie istnieje; specyfikacja w `firmware.md` — otwarte punkty C.2 dla B/C; **wygląd ekranu i menu (UI/UX) dopiero w etapie HMI (O-083, decyzja Pawła 2.01.2027) — do tego czasu niczego nie rysować**.
- Pomiary na motocyklu i makiety wykonuje Paweł wg `measurements/`.
