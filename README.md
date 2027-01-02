# ECU „Dust ONE"

Samodzielna, programowalna jednostka sterująca silnika do motocykli enduro i adventure, razem z modułem wyświetlacza na kierownicę i aplikacją desktop do strojenia i diagnostyki.

**Przeznaczenie: motorsport i entuzjaści offroadu. Urządzenie nie jest i nie będzie homologowane drogowo.**

---

## Stan projektu

| | |
|---|---|
| Faza | **2 i 4 — schemat ECU i lista materiałowa zamknięte 23.12.2026; projekt płytki ECU zamknięty i pliki produkcyjne dla JLCPCB gotowe 27.12.2026; przegląd O-057 wykonany bez uwag 27.12.2026 (Paweł i kolega po fachu); zamówienie płytek wstrzymane 30.12.2026 — zmiana zapłonu (O-081): arkusze 3.1, 3.3 i 4.1 sprawdzone przez Pawła, płytka zmieniona, sprawdzona programami i przyjęta przez Pawła 31.12.2026; przegląd zmiany przez drugiego inżyniera wykonany 31.12.2026 bez uwag (bramka G2, O-057), płytki można zamawiać; w toku specyfikacja firmware (2-FW): C.2 dla wariantu A (27.12.2026), diagnostyka E.2 (29.12.2026), zasada zapłonu napisana od nowa i opisy kodów usterek według UDS (30.12.2026) i podział pracy procesora I (30.12.2026) gotowe; **od 31.12.2026 najpierw projekt płytki HMI** (własna płytka z BT818Q-R i panelem RVT35HITNWC00-B, O-082) — przyjęta przez Pawła i pliki produkcyjne gotowe 2.01.2027, płytki ECU i HMI w jednym zamówieniu; kalibracja (G) i wymagania ekranu (J) gotowe 2.01.2027; wygląd ekranu i menu później, w etapie HMI (O-083); następne: program na płytkach Nucleo, najpierw zapłon** |
| Bramka | **G0 zablokowana** |
| Ostatni audyt | AUD-ECU-002, 11.10.2026 — werdykt **NO-GO** |
| Wykonane testy | **zero** |
| Zbudowany sprzęt | **brak** |

Zero wykonanych testów jest stanem oczekiwanym — nie zbudowano jeszcze żadnej płytki. Identyfikatory testów (liczba w tabeli niżej) to **miejsca na dowód, nie wykonane próby**. Żadne wymaganie nie jest zamknięte dowodem.

### Liczby

Wpisywane z wyniku `scripts/kontrola.py`; od 25.11.2026 skrypt sprawdza, że ta tabela zgadza się z dokumentami.

| Pozycja | Stan |
|---|---|
| Wymagania z identyfikatorem | 246 |
| Pokrycie w tabeli traceability | 246 / 246 |
| Wymagania bez ustalonej wartości — **blokują G0** | **0** |
| Wymagania bez ustalonej wartości — wariant B/C, poza G0 | 6 |
| Wymagania bez ustalonej wartości — MVP-A, poza G0 (decyzja) | 1 |
| Kody usterek w macierzy | 84 |
| Kody UDS pokazywane użytkownikowi | 117 |
| Identyfikatory testów | 248 |
| Pozycje otwarte | 82 |
| Założenia (6 obalone, 2 wycofane, 11 potwierdzonych, 58 niepotwierdzonych) | 77 |

---

## Gdzie jesteśmy i co dalej

**Schemat ECU — arkusze narysowane: 24 (sprawdzone przez Pawła: 24, do przeglądu: 0); do narysowania: brak** (tabela arkuszy: `schemat/README.md`, słownik skrótów i nazw sieci: `schemat/SKROTY.md`); arkusz 9.1 (diody serwisowe) narysowany 20.12.2026. Złącza wybrane 20.12.2026: J8101 TE AMPSEAL 35 (złocone) — całe ECU poza wysokim napięciem, J3101 Molex MX150L 2×2 — wyjście CDI.

**Schemat HMI (od 31.12.2026) — arkusze HMI narysowane: 9 (sprawdzone przez Pawła: 9, do przeglądu: 0); do narysowania: brak** (`schemat/wynik/HMI-schemat.pdf`, O-082). H1 — wejście 12 V i zasilanie 3,15 V i 5 V; H2 — procesor; H3 — układ graficzny z pamięcią i kwarcem; H4 — ekran; H5 — podświetlenie; H6 — CAN i budzenie; H7 — przyciski, pomiary i czujnik światła; H8 — złącze główne, obudowa, 6 diod serwisowych i pola testowe; H9 — wyjście na głośniczek. Arkusze H1–H8 sprawdzone przez Pawła 1.01.2027; potem zmienione tylko opisy na H2 (rew. F: procesor STM32G474VET3), H5 (rew. B) i H8 (rew. D) — też sprawdzone 1.01.2027. **2.01.2027 nowe rewizje H2–H8, sprawdzone przez Pawła tego samego dnia:** 20 prostych sygnałów na innych pinach procesora (H2) i kolejność rezystorów w czterech drabinkach (H4), żeby ścieżki szły prosto; na pozostałych tylko opisy pinów. **Wyjście na głośniczek (decyzja Pawła 2.01.2027):** nowy arkusz H9 rew. A oraz H2 rew. H i H3 rew. D po jednym nowym sygnale — sprawdzone przez Pawła 2.01.2027. Przegląd wszystkich arkuszy HMI razem wykonany 1.01.2027 bez błędów (`schemat/PRZEGLAD.md`). **Lista materiałowa HMI gotowa 1.01.2027:** `schemat/wynik/HMI-BOM.xlsx` — 69 pozycji, 169 szt. na HMI, osobna karta z zakupem razem z ECU A. **Płytka HMI (od 1.01.2027, `pcb/DustONE-HMI/`):** etap 1 — obrys 67 × 60 mm, 4 warstwy, rozmieszczenie — przyjęty przez Pawła 1.01.2027; etap 2 — ścieżki — pierwsza wersja odrzucona przez Pawła 2.01.2027 (nieporządek), **poprowadzone od nowa ręcznie 2.01.2027, z nowym rozmieszczeniem drobnych elementów i warstwą 3,15 V; przyjęte przez Pawła 2.01.2027**; potem doszło 20 elementów głośniczka (razem 178), też przyjęte 2.01.2027. **Pliki produkcyjne HMI gotowe 2.01.2027** (`pcb/produkcja/HMI/`, ustawienia zamówienia w `pcb/README.md`). **Dalej:** wydruk 1:1 z ekranem i złączami w ręku, zamówienie obu płytek razem i obudowa (Paweł); `firmware.md` G i J (Claude).

**Lista materiałowa — etap zamknięty 23.12.2026 (decyzja Pawła):** `schemat/wynik/ECU-BOM.xlsx` (do zakupu: 137 pozycji, 457 szt. na ECU A, zamienniki dla 24 pozycji o słabej dostępności) i `ECU-BOM.csv` (pełna, A/B/C) — generuje `scripts/bom.py` z arkuszy i `schemat/dane/bom.py`. Koszty i zakup prowadzi Paweł; kolejne zamienniki na jego pytanie. **Przegląd całego schematu** (`schemat/PRZEGLAD.md`) i **wytyczne PCB** (`schemat/PCB.md`) — 21.12.2026. **Schemat — etap zamknięty 23.12.2026:** wszystkie 24 arkusze sprawdzone przez Pawła, także poprawka ESD (O-077); po tym dniu zmienione: 4.1 rew. E (R4109 1 kΩ, sprawdzony 30.12.2026) i 3.1 rew. S (tylko opisy, sprawdzony 30.12.2026); 3.1 rew. T, 3.3 rew. F i 4.1 rew. F (zmiana zapłonu, sprawdzone 31.12.2026); 2.2 rew. M, 3.2 rew. H i 9.1 rew. E (tylko opisy, sprawdzone 31.12.2026); 2.1 rew. F i 2.2 rew. O (tylko opis: procesor STM32G474VET3, sprawdzone 1.01.2027); 5.4 rew. F (bezpiecznik HMI 0,75 A, tranzystor SQS415ENW, rezystor 470 kΩ, sprawdzony 31.12.2026); 6.1 rew. J (kondensator C6103 do masy, sprawdzony 1.01.2027); bieżące rewizje w `schemat/README.md`. Kolejność dalej: **projekt płytki ECU zamknięty 27.12.2026 (decyzja Pawła)** — 80 × 112 mm, 6 warstw, footprinty wszystkich elementów porównane (`pcb/README.md`, wytyczne `schemat/PCB.md`); **pliki produkcyjne gotowe 27.12.2026** (`pcb/produkcja/`, producent JLCPCB, ustawienia zamówienia w `pcb/README.md`); przegląd O-057 przed zamówieniem płytki wykonany 27.12.2026, na razie bez uwag (Paweł i kolega po fachu). **Płytka zmieniona 31.12.2026 przy uzwojeniu wzbudzającym, cewce i czujniku wału (O-081), pliki produkcyjne od nowa; płytka przyjęta przez Pawła 31.12.2026; przegląd zmiany przez drugiego inżyniera wykonany 31.12.2026 bez uwag (bramka G2, O-057).** **Jedna zmiana po przeglądzie, 1.01.2027 (decyzja Pawła):** kondensator C6103 przy transceiverze CAN do masy; sprawdzona programami, Gerbery od nowa. **Teraz HMI (decyzja Pawła 31.12.2026):** własna płytka z układem graficznym BT818Q-R i gołym panelem 3,5" RVT35HITNWC00-B, bez makiety. Obliczenia wykonane 31.12.2026 (szybkość rysowania, pamięć, start panelu, zasilanie, piny), układy czynne wybrane 31.12.2026 (`produkt.md` 8.4), złącza też (8.5), dławik podświetlenia dobrany i pętla zasymulowana; dalej arkusze, BOM, PCB (O-082). Płytki ECU czekają i idą w jednym zamówieniu z HMI. **Procesor ECU i HMI: STM32G474VET3, zakup w LCSC (decyzja Pawła 1.01.2027)**; płytka ECU bez zmian. Pomiary na fabrycznym motocyklu wykonane 30.11–2.12.2026; zostaje krok 7 (kąt zbocza VR) na prototypie, z tarczą z wydruku zamiast enkodera. Tor zapłonu MVP-A: AC-CDI z fabryczną cewką i energią z uzwojenia wzbudzającego (decyzja 18.10.2026); **zasada zapłonu od nowa 30.12.2026** (`firmware.md` C.1.2–C.1.12, wzorzec `scripts/zaplon.py`): ECU samo ładuje kondensator do 250 V i daje iskrę tylko wtedy, gdy czujnik wału zgadza się z uzwojeniem. **Przed podłączeniem do motocykla — próba na stole** (`proces.md` 3.1).

---

## Dokumentacja

Każdy plik odpowiada na jedno pytanie.

| Plik | Odpowiada na pytanie |
|---|---|
| [`produkt.md`](produkt.md) | **Co budujemy i jak to jest zbudowane?** Zakres, warianty, decyzje sprzętowe z uzasadnieniami i odrzuconymi alternatywami, komponenty, zasilanie, złącze, uśpienie, HMI, budżety, obudowy, obwiednia środowiskowa |
| [`wymagania.md`](wymagania.md) | **Co musi być spełnione i czym to udowodnimy?** Wymagania (liczba w tabeli stanu wyżej) z wartościami i metodą weryfikacji + tabela pokrycia od wymagania do dowodu |
| [`firmware.md`](firmware.md) | **Jak firmware ma się zachowywać?** Maszyna stanów, bezpieczeństwo i macierz usterek, trigger i synchronizacja, czarna skrzynka, bootloader, protokoły; kalibracja; otwarte C.2 dla B/C (stan w `proces.md`, wiersz 2-FW) |
| [`otwarte.md`](otwarte.md) | **Czego jeszcze nie wiemy i co może być fałszywe?** Jedyny rejestr pozycji otwartych, założenia, ryzyka zaakceptowane świadomie |
| [`proces.md`](proces.md) | **W jakiej kolejności i kiedy można przejść dalej?** Fazy, bramki, kryteria odbioru wyrobu, plan prac |
| [`HISTORIA.md`](HISTORIA.md) | **Co się zmieniło i dlaczego?** Jedna linia na zmianę merytoryczną, najnowsze u góry |
| [`CLAUDE.md`](CLAUDE.md) | **Jak Claude ma pracować w tym projekcie?** Zasady Pawła, obowiązki po każdej zmianie, konwencje i narzędzia — czytany na starcie każdej sesji Claude |

| Katalog | Zawartość |
|---|---|
| [`pcb/`](pcb/README.md) | Projekt KiCad płytki ECU (footprinty, schemat połączeń, płytka, reguły) i narzędzia, z których powstaje |
| `diagrams/` | Architektura systemu, łańcuch odcięcia zapłonu, zatrzask K4 — źródło Mermaid i render PNG |
| `measurements/` | Procedury pomiarowe do wykonania na sprzęcie i ich wyniki |
| `audit/` | Otrzymane raporty audytowe w formie dostarczonej |
| `scripts/` | Pełna lista z opisem — tabela narzędzi w `CLAUDE.md` (sprawdzana przez `kontrola.py`). Kontrola spójności i liczniki; modele: kąt zapłonu (`model_kata.py`), termika i czytelność HMI (`termika_hmi.py`), czarna skrzynka i podział S25FL128L (`bilans_logu.py`), **budżet wykonalności (`budzet_wykonalnosci.py`) ze szkieletem pomiarowym sterowników (`szkielet/`) i rozmiarem profili map (`bilans_map.py`)**, drabinka przycisków HMI, przydział pinów |


**Od czego zacząć:** `otwarte.md` rozdz. „Co blokuje bramkę G0" i `proces.md` rozdz. 5. Dają aktualny obraz stanu na dwóch stronach.

---

## Zakres produktu

| Wariant | Motocykl odniesienia / układ paliwowy | Zakres sterowania |
|---|---|---|
| **MVP-A** — gaźnik | **Beta 300 RR 2015**, 1-cyl. 2T, **bez TPS** | Zapłon (mapa 2D; 3D, gdy motocykl ma TPS), ogranicznik obrotów, wskaźnik biegu (opcja), prędkość i przebieg, motogodziny, wyjścia mocy, diagnostyka |
| B — TPI | Wtrysk do kanałów przepłukujących (2 wtryskiwacze) | Dodatkowo wtrysk paliwa |
| C — TBI | Wtrysk w korpusie przepustnicy (2 wtryskiwacze: przed i za przepustnicą) | Dodatkowo wtrysk paliwa |

**Projektowany jest wyłącznie MVP-A.** Warianty B i C mają zarezerwowane zdolności sprzętowe, ale nie mają własnych specyfikacji.

Świadomie usunięte z produktu: **quickshifter i czujnik sprzęgła**, blokada rozrusznika na biegu, automatyczne ograniczenie mocy przy przegrzaniu, regulacja napięcia szyn przez mikrokontroler. Uzasadnienia w `produkt.md` rozdz. 1.1.

---

## Kontrola spójności

```bash
python3 scripts/kontrola.py
```

Sprawdza pokrycie wymagań, generuje liczniki, weryfikuje odwołania do pozycji otwartych i wykrywa osierocone identyfikatory. Od 20.12.2026 także: każdy skrypt ma wiersz w `CLAUDE.md`; wycofane części i sieci (np. W25Q64, STM32G0B1, MX150 34830) nie występują poza zapisem o zmianie; rewizja i status każdego arkusza zgadzają się z `schemat/README.md`, a licznik postępu schematu — z tym plikiem i `proces.md`; PDF i netlista schematu wygenerowane po ostatniej zmianie arkuszy; PNG diagramów odświeżone po zmianie źródła Mermaid. Kod wyjścia 1 oznacza znalezione rozbieżności.

Istnieje dlatego, że liczniki wpisywane ręcznie rozjechały się z rejestrami — dokumenty podawały 51 kodów usterek i 107 testów przy rzeczywistych 47 i 100.

---

## Dokumentacja przed konsolidacją

Stan dokumentacji sprzed 13.10.2026 — dawny dokument główny, odpowiedzi na oba audyty, przegląd komponentów i nieaktualna specyfikacja Fazy 3 — został na gałęzi **[`Old-docs`](https://github.com/DustWorx/DustONE-project-docs/tree/Old-docs)** (ostatni commit `eee0249`). Ta gałąź jest kopią bezpieczeństwa: **nie jest rozwijana i nie należy jej traktować jako źródła aktualnego stanu.**

Aktualna dokumentacja żyje na gałęzi **`Actual-documentation`** i to ona jest jedynym źródłem obowiązującego stanu projektu.

---

## Ograniczenia, o których trzeba wiedzieć przy czytaniu

- **Przegląd ludzki objął schemat i płytkę** (Paweł i kolega po fachu, 27.12.2026, O-057); zmiana zapłonu z 31.12.2026 (O-081): schemat i płytkę sprawdzili Paweł i drugi inżynier, bez uwag. Oba audyty, analizy bezpieczeństwa (O-016, O-018) i wartości elementów powstały jako analiza wspierana modelem językowym i nie mają przeglądu drugiego inżyniera; dla wartości R i C ryzyko przyjęte (`otwarte.md` rozdz. 9).
- **Większość założeń nie jest potwierdzona pomiarem** (liczby w tabeli „Liczby”). `otwarte.md` rozdz. 8 wymienia je wraz z tym, co się zawali, jeśli są fałszywe; część już się zawaliła.
- Dokumenty opisują stan projektowy, nie zweryfikowany sprzętowo.
