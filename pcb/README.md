# Płytka ECU „Dust ONE” — projekt KiCad

`DustONE-ECU/DustONE-ECU.kicad_pro` otwiera się w KiCad 7 i nowszych (u Pawła KiCad 10). Fusion: import `.kicad_pro` / `.kicad_sch` / `.kicad_pcb`. **Projekt powstaje z netlisty i BOM repozytorium** — zmiana na arkuszu schematu wymaga ponownego uruchomienia narzędzi, nie ręcznej poprawki sieci.

**Stan 23.12.2026 — etap 1 (rozmieszczenie), układ 3 po uwagach Pawła do otworów montażowych, do przeglądu.** Względem układu 2 przestawionych 39 elementów z 536, reszta na swoich miejscach. Ścieżek jeszcze nie ma.

| Cecha | Wartość |
|---|---|
| Wymiary | 80 × 112 mm, 4 warstwy, 1,6 mm |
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
| Części B/C pod kondensatorami wersji A | Q3501 pod C3101, R3501 pod C3102 — nigdy nie są obsadzone razem; dwie zamierzone nakładki w DRC; oszczędza ok. 290 mm² (ok. 4 mm długości płytki) |

## Obsadzenie wariantów w KiCad

Czerwony X na symbolu = „Do not populate”: **element nieobsadzony w ECU A**. Pole i ścieżki na płytce zostają (jedna płytka dla A, B i C). Pole „Warianty” (symbol i footprint): `A B C`, `tylko A`, `tylko B/C`, `opcja - puste`. Źródło: `schemat/dane/bom.py`, tak jak w BOM. Stan 23.12.2026: 447 obsadzonych w A, 68 tylko B/C, 21 opcji pustych we wszystkich wariantach. Pliki montażowe (etap 3) osobno dla każdego wariantu.

## Zasady rozmieszczenia

1. Elementy na siatce 0,5 mm, bierne 0603 w rzędach co 2 mm, zgrupowane według arkusza.
2. Kondensatory odsprzęgające przy swoich pinach (kontrola: `ocena.py`).
3. Wysokie, ciężkie i diody serwisowe — na górze; na spodzie tylko niskie.
4. F1101 (PTC) i U7102 (akcelerometr) z dala od pasa ciepła.
5. Kondensatory ceramiczne możliwie daleko od śrub: Murata zaleca ok. 10 mm, na tej płytce niewykonalne przy wszystkich otworach — najbliższe (brzeg elementu od środka otworu): H1 C6206 6,1 mm, H2 C5156 5,9 mm, H3 C4105 5,2 mm, H4 C5501 4,4 mm, H5 C3103 4,8 mm. Płytkę przykręcać do równych, współpłaszczyznowych słupków.

## Otwarte przy płytce

- **O-078:** gniazdo USB4720 — karta zaleca płytkę 0,6 mm.
- J8101: siatka otworów z dwóch niezależnych bibliotek (KiCad 1-776087, rusEFI AMPSEAL 35) — przed zamówieniem płytki porównać z rysunkiem TE (O-030).

## Narzędzia (`narzedzia/`)

Kolejność: `biblioteka.py` (footprinty z kart producentów) → `schemat.py` (schemat połączeń KiCad) → `eksport.py` + `sa.cpp` (rozmieszczenie) → `buduj.py` (płytka, klasy sieci, reguły) → `sprawdz.py --drc` (netlista repozytorium = schemat = płytka, DRC). Ręczne ustawienia dużych elementów, strefy i przywiązania kondensatorów do pinów: `uklad.py`; wynik rozmieszczenia: `uklad_v2.txt`; podgląd z kolorami bloków: `rysuj.py`. **Zmiana samego rozmieszczenia w istniejącej płytce:** `przestaw.py --wypelnij` — przenosi `uklad_v2.txt` do pliku `.kicad_pcb` jako tekst (format KiCad 7 bez zmian) i przelicza wypełnienie mas; działa z KiCad 10. `sa.cpp` z czasem 0 naprawia tylko kolizje, reszty nie rusza. Wymagają KiCad 7 z modułem `pcbnew`.

Źródła wymiarów: GCT USB4720 rev. B; Molex SD-19427-020; Infineon PG-DFN-8-1, PG-DSO-20-88, PG-TO263-7-11 (rysunki footprintów, infineon.com); TI DP0028A (opcja HV); TDK SPM7054VC-D; reszta — biblioteki KiCad 7. Kondensatory przy śrubach: [Murata](https://article.murata.com/article/strain-crack-mechanism-and-preventive-measures-for-mlcc), [TDK](https://product.tdk.com/en/contact/faq/capacitors-0089.html).
