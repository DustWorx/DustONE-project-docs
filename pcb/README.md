# Płytka ECU „Dust ONE” — projekt KiCad

`DustONE-ECU/DustONE-ECU.kicad_pro` otwiera się w KiCad 7 i nowszych (u Pawła KiCad 10). Fusion: import `.kicad_pro` / `.kicad_sch` / `.kicad_pcb`. **Projekt powstaje z netlisty i BOM repozytorium** — zmiana na arkuszu schematu wymaga ponownego uruchomienia narzędzi, nie ręcznej poprawki sieci.

**Stan 24.12.2026 — etap 2 (ścieżki) poprowadzony na 6 warstwach, do przeglądu Pawła.** Rozmieszczenie (układ 3) sprawdzone przez Pawła 24.12.2026; pod ścieżki przestawionych 264 z 536 elementów, z tego 192 to rezystory, głównie zamiany miejsc między sztukami tej samej obudowy. Netlista = schemat = płytka (1495 pinów, 0 różnic); DRC KiCad 10: 0 niepołączonych, 0 błędów odstępu, zostaje 8 zamierzonych nakładek (niżej).

| Cecha | Wartość |
|---|---|
| Wymiary | 80 × 112 mm, 6 warstw, 1,6 mm, miedź 35 µm (6 zamiast 4 — decyzja Pawła 24.12.2026, O-036) |
| **Otwory montażowe** | 5 × M3 (3,2 mm, bez metalizacji), od lewego górnego narożnika: H1 (76,2; 3,8), H2 (3,8; 100,4), H3 (76,2; 100,4) w rogach, H4 (10,7; 78,28), H5 (25,2; 50,6) wewnątrz. **Bez elementów po obu stronach: Ø 10 mm w rogach, Ø 9 mm wewnątrz** — obrys montażowy otworu, pilnuje go DRC; kółko na opisie = podkładka ISO 7089 Ø 7 mm. Części 400 V ≥ 3,0 mm od podkładki (reguła DRC). Ścieżki, przelotki i wylewki na warstwach zewnętrznych ≥ 4 mm od środka |
| Elementy | 536 (wszystkie warianty A/B/C na jednej płytce), góra 180, spód 356 |
| J8101 | krótszy bok, dół |
| J3101, J6201 (USB) | przeciwny krótszy bok — oba złącza zapłonu i główne na jednym boku wymagałyby 126 mm szerokości (76,9 + 47,0 mm) |
| **Pole styku z płytą Al** | jeden prostokąt na spodzie, **20,5 × 77,6 mm**, przy lewej krawędzi (patrząc z góry), od 16,4 mm do 94 mm od boku z USB; w nim leżą Q3103, Q3102, D3102, Q3101, U5501, U1201, U5101–U5104; bez elementów — reguła w płytce i ramka na opisie. Płyta albo żebro obudowy dotyka tylko tego pola; pozostałe elementy na spodzie mają do 2,2 mm wysokości. Podkładka izolacyjna ≥ 2,2 kV |
| Pole styku Q3501 (tylko B/C) | 9,8 × 10,4 mm na środku spodu, osobno; opis na płytce „HEATSINK CONTACT Q3501 (B/C) KEEP FREE”. Odprowadza ciepło tranzystora TCI przez płytkę do żebra obudowy; w ECU A Q3501 nie jest obsadzony i żebro nie jest potrzebne |
| Lutowanie złączy | na spodzie 3 mm bez elementów wokół pinów J8101 i J3101 (reguła w płytce) |
| Zabezpieczenia linii | TVS i kondensatory ESD w pierwszym rzędzie za J8101, na górze, każdy przy swoim pinie; za nimi diody gaszące wyjść |
| Strefa WN | lewa i górna część (pas mocy i kondensatory); odstęp ≥ 3,0 mm w regułach DRC; warstwy wewnętrzne wycięte |
| Bariera USB | pod U6202 8 mm bez miedzi na wszystkich warstwach (pola HV, 8,1 mm); strona laptopa do reszty ≥ 4 mm — reguła DRC |
| Części B/C pod kondensatorami wersji A | pod C3101: Q3501, Q3505; pod C3102: R3501, R3502, R3505, R3510, C3501, D3503 — nigdy nie są obsadzone razem; osiem zamierzonych nakładek obrysów w DRC; oszczędza ok. 290 mm² (ok. 4 mm długości płytki) |

## Ścieżki (etap 2)

| Warstwa | Użycie |
|---|---|
| F.Cu | elementy, sygnały, pola OUT3, OUT4, OUT7, zapłon, wylewka GND |
| In1.GND | ciągła masa (osobno GND_USB); bez ścieżek |
| In2.PWR | pola VBAT_IN, OUT5–OUT8, sygnały głównie poziomo |
| In3.SIG | sygnały głównie pionowo, zasilanie HMI, bezpiecznik, lampa |
| In4.GND | ciągła masa (osobno GND_USB); bez ścieżek |
| B.Cu | elementy, sygnały, pola VBAT_IN, OUT1, OUT2, OUT6, zapłon, wylewka GND |

**Do oceny Pawła:** logika kill switcha i szerokie odgałęzienia miały być rysowane ręcznie jako obwody krytyczne, a poprowadził je program. Sprawdzone: zgodność z netlistą, odstępy i sąsiedztwo z innymi sygnałami (najdłużej INH_IGN obok SPI2_MISO, 18,7 mm na In2).

**Odstęp między ścieżką 1 i 2 kill switcha:** najmniej 0,17 mm między ścieżkami i przelotkami (pól lutowniczych nie mierzono), cztery miejsca poniżej 0,9 mm. Skutek zwarcia, z logiki arkusza 3.2 (analiza, bez próby na sprzęcie):

| Zwarcie | Skutek |
|---|---|
| KILL_EN1–KILL_OK2 | oba wyjścia z otwartym drenem/kolektorem — STOP z dowolnej ścieżki ściąga oba; w czasie jazdy zwarcia nie widać |
| KILL_EN1–KILL_QB2 | przy RUN Q3221 przewodzi, obie ścieżki w stanie STOP |
| KILL_S1–KILL_QB2 | przy RUN ścieżka 1 w stanie STOP; przy STOP blokuje ścieżka 2 |
| KILL_A1–KILL_OK2 | przy RUN ścieżka 2 w stanie STOP; przy STOP blokuje ścieżka 2 |

**Dlaczego 6 warstw:** na 4 warstwach zostawało 212 kolizji na 958 połączeń, a zamiany miejsc rezystorów i pinów procesora niewiele zmieniały; z jedną warstwą sygnałową więcej program schodzi do zera.

**Ręcznie narysowane** (`miedz.py`, 75 sieci): tor 400 V i masa zapłonu, bramka tyrystora i IGBT, wejście 12 V i pola PROFET-ów do złącza, PMIC z przetwornicą, kwarce, czujnik wału VR, CANH/CANL, USB od gniazda do izolatora. **Z programu** (`trasy.cpp`): pozostałe sygnały, w tym logika kill switcha i USB między izolatorem a procesorem (40,2 i 40,8 mm), a także szerokie odcinki do diod gaszących, wtryskiwaczy, lampy i przełącznika HMI (1,2 mm; lista w `trasy_moc.txt`).

**Wymiary:** ścieżka i odstęp najmniej 0,15 mm, przelotka najmniej 0,5/0,25 mm. Sygnały 0,2 mm tam, gdzie jest miejsce (3,3 m z 7,1 m ścieżek programu ma 0,15 mm). 1280 przelotek, wszystkie na wylot. Masa GND i GND_IGN łączą się tylko w NT3101; GND_USB z niczym.

**Obwody dużego prądu** (`prady.py`: opór z rzeczywistego kształtu miedzi, 80 °C, od układu do złącza):

| Obwód | Opór | Spadek i straty przy 7,5 A |
|---|---|---|
| OUT1 | 4,1 mΩ | 31 mV, 0,23 W |
| OUT2 | 5,4 mΩ | 41 mV, 0,30 W |
| OUT3 | 3,6 mΩ | 27 mV, 0,19 W |
| OUT4 | 5,1 mΩ | 38 mV, 0,28 W |
| OUT5 | 9,4 mΩ | 71 mV, 0,53 W |
| OUT6 | 14,7 mΩ | 110 mV, 0,83 W |
| OUT7 | 7,8 mΩ | 59 mV, 0,44 W |
| OUT8 | 11,2 mΩ | 84 mV, 0,63 W |
| VBAT_IN | 0,97 mΩ | 29 mV, 0,64 W przy 30 A |

Przy 30 A łącznie (3,75 A na kanał) miedź wydziela 1,5 W i grzeje płytkę najwyżej o ok. 27 K bez płyty Al i bez ciepła samych układów — wartość z uproszczonego modelu, do potwierdzenia pomiarem na prototypie. Najwęższe miejsca: szyjki 0,9–1,2 mm między pinami J8101 na In2 (OUT5–OUT8). Odgałęzienia do diod gaszących niosą tylko prąd wyłączania.

**Odsprzęganie** (`trasy_przeglad.py`, droga po miedzi od pinu do kondensatora): mediana 3,3 mm; najdłuższa przy procesorze 6,2 mm (pin 49). Przy izolatorze USB: VBUS1 7,3 mm do 100 nF.

**Czułe sygnały obok zakłócających:** pomiar napięcia kondensatora biegnie 15 mm obok sterowania TCI — te obwody nie pracują nigdy w jednym ECU (A albo B/C); poza tym najwyżej 4,3 mm.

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
| góra | pozostałe | ≤ 2,65 | najwyższe: U6202 2,65, U5501 2,6 (B/C), kondensatory 1210 2,5 |
| góra | J6201 (USB) | 2,2 | uszczelka schodzi 1,5 mm poniżej wierzchu płytki — mieści się w jej grubości |
| spód | U7101 | 2,2 | najwyższy element spodu; pozostałe ≤ 1,75 |
| spód | wyprowadzenia J8101, J3101, C3101, C3102 | 1,4–2,4 | J8101 3,0–4,0 mm i J3101 3,3 mm od wierzchu płytki, bez przycinania; kondensatory — do przycięcia |

Modele obudów, których nie ma w bibliotece KiCad, są własne, uproszczone, z wymiarów producentów (`DustONE-ECU/3d/*.step`) — do wysokości i obudowy, nie do detali. Plików CAD producentów nie dołączamy: są ich własnością, a repozytorium jest publiczne. NT3101 to zwora z miedzi, bez części.

## Obsadzenie wariantów w KiCad

Czerwony X na symbolu = „Do not populate”: **element nieobsadzony w ECU A**. Pole i ścieżki na płytce zostają (jedna płytka dla A, B i C). Pole „Warianty” (symbol i footprint): `A B C`, `tylko A`, `tylko B/C`, `opcja - puste`. Źródło: `schemat/dane/bom.py`, tak jak w BOM. Stan 23.12.2026: 447 obsadzonych w A, 68 tylko B/C, 21 opcji pustych we wszystkich wariantach. Pliki montażowe (etap 3) osobno dla każdego wariantu.

## Zasady rozmieszczenia

1. Elementy na siatce 0,5 mm, bierne 0603 w rzędach co 2 mm, zgrupowane według arkusza.
2. Kondensatory odsprzęgające przy swoich pinach (kontrola: `ocena.py`).
3. Wysokie, ciężkie i diody serwisowe — na górze; na spodzie tylko niskie.
4. F1101 (PTC) i U7102 (akcelerometr) z dala od pasa ciepła.
5. Kondensatory ceramiczne możliwie daleko od śrub: Murata zaleca ok. 10 mm, na tej płytce niewykonalne przy wszystkich otworach — najbliższe (brzeg elementu od środka otworu): H1 C6201 6,8 mm, H2 C5113 5,3 mm, H3 C4111 5,8 mm, H4 C5501 i C5133 5,2 mm, H5 C3110 5,9 mm. Płytkę przykręcać do równych, współpłaszczyznowych słupków.

6. **Opisy na sitodruku:** nigdy na polach lutowniczych, liniach ani na innym opisie; bliżej własnego elementu niż obcego. Wyjątek z braku miejsca: F1101 i F5401 mają opis pod bezpiecznikiem, między polami (po wlutowaniu zasłonięty). Rezystory, kondensatory i małe tranzystory mają oznaczenia tylko na warstwie montażowej.
7. **Logo DustWorx** na sitodruku spodu, 15 × 9,6 mm, pod gniazdem USB; obok „Dust ONE ECU” i rewizja. Najcieńsza linia 0,33 mm, najmniejsza przerwa (między „s” i „t”) 0,1 mm. Bez znaku ®: przy tej wielkości miałby linie 0,07 mm.

## Otwarte przy płytce

- Układ warstw (grubości izolacji) i dopuszczalne 0,15/0,15 mm oraz przelotkę 0,5/0,25 mm potwierdzić u producenta płytki w etapie 3.
- Uwaga arkusza 5.1 wspomina 4 warstwy — poprawić przy najbliższej rewizji arkusza (wartości się nie zmieniają).
- **O-078:** gniazdo USB4720 — karta zaleca płytkę 0,6 mm.
- J8101: siatka otworów **zgodna z rysunkiem TE 776163 rev. K1, arkusz 2** (sprawdzone 23.12.2026): styki 35 × Ø 1,75 ± 0,1 co 4 mm, rzędy co 4 mm, środkowy przesunięty o 2 mm, kołki Ø 2,85 ± 0,08 co 57 mm i 0,5 mm od rzędu środkowego, krawędź płytki 9,5 mm od rzędu środkowego.

## Narzędzia (`narzedzia/`)

Kolejność: `biblioteka.py` (footprinty z kart producentów) → `schemat.py` (schemat połączeń KiCad) → `eksport.py` + `sa.cpp` (rozmieszczenie) → `buduj.py` (płytka, klasy sieci, reguły) → `sprawdz.py --drc` (netlista repozytorium = schemat = płytka, DRC). Ręczne ustawienia dużych elementów, strefy i przywiązania kondensatorów do pinów: `uklad.py`; wynik rozmieszczenia: `uklad_v2.txt`; podgląd z kolorami bloków: `rysuj.py`. **Zmiana samego rozmieszczenia w istniejącej płytce:** `przestaw.py --wypelnij` — przenosi `uklad_v2.txt` do pliku `.kicad_pcb` jako tekst (format KiCad 7 bez zmian) i przelicza wypełnienie mas; działa z KiCad 10. **Po każdym przestawieniu elementów: `opisy.py`** — szuka miejsc dla opisów i zapisuje je w `opisy.txt` i w płytce; `opisy.py --sprawdz` tylko kontroluje. **Ścieżki:** Python KiCad = P, Python z numpy, scipy i PIL (np. z FreeCAD) = F.

1. `P trasy.py --wypelnij` wpisuje do płytki miedź ręczną (`miedz.py`), szerokie obwody (`trasy_moc.txt`) i ścieżki programu (`trasy.txt`), potem wypełnia strefy.
2. `P trasy_dane.py dane.json` odczytuje geometrię płytki (do prowadzenia od nowa: płytka z pustym `trasy.txt`).
3. `F trasy_wejscie.py dane.json wejscie.txt drobne` i `trasy wejscie.txt wynik.txt 3000 95 .3 1.12 12 8` (zmienne `OKM=40 LUZ=4 WH=1.1 HR=3 KIER=1.5 PACZKA=4 ZANIK=.99 MIEKKA=3`; ok. 1,5–3 min). Mała zmiana: `START=plik ZAPIS=plik PRES=8 LUZ=0` prowadzi od nowa tylko to, czego zmiana dotyczy.
4. `F trasy_porzadek.py dane.json wynik.txt trasy.txt drc.json` usuwa zbędne kawałki, poszerza ścieżki i dodaje przelotki masy; potem znowu krok 1.
5. `sprawdz.py --drc`, `F trasy_przeglad.py dane.json trasy_moc.txt trasy.txt`, `F prady.py dane.json`, `P opisy.py`.

Logo: `logo.py <plik.svg> <szerokość mm>` tworzy footprint `Logo_DustWorx`, `logo.py --wstaw` wpisuje go na spód płytki. Modele 3D: `modele3d.py` (Python z FreeCAD) tworzy pliki STEP, `biblioteka.py --modele` wpisuje je do footprintów i płytki. `sa.cpp` z czasem 0 naprawia tylko kolizje, reszty nie rusza. Wymagają KiCad 7 z modułem `pcbnew`.

Źródła wymiarów: GCT USB4720 rev. B; TE 776163 rev. K1; Molex SD-19427-020 i katalog 987650-2181 (str. 17); Renata SMTU (E = 5,4 mm); Bourns MF-SM (B ≤ 3,18 mm); Vishay WSR3 (karta 30197); Infineon PG-TSDSO-14-22 (≤ 1,15 mm), PG-DSO-20-88 (≤ 2,6 mm), PG-DFN-8-1 (1,75 ± 0,1 mm); TI SLLSFW6B (DP0028A, ≤ 2,65 mm); Infineon PG-DFN-8-1, PG-DSO-20-88, PG-TO263-7-11 (rysunki footprintów, infineon.com); TI DP0028A (opcja HV); TDK SPM7054VC-D; reszta — biblioteki KiCad 7. Kondensatory przy śrubach: [Murata](https://article.murata.com/article/strain-crack-mechanism-and-preventive-measures-for-mlcc), [TDK](https://product.tdk.com/en/contact/faq/capacitors-0089.html).
