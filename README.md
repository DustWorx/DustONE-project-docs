# ECU „Dust ONE"

Samodzielna, programowalna jednostka sterująca silnika do motocykli enduro i adventure, razem z modułem wyświetlacza na kierownicę i aplikacją desktop do strojenia i diagnostyki.

**Przeznaczenie: motorsport i entuzjaści offroadu. Urządzenie nie jest i nie będzie homologowane drogowo.**

---

## Stan projektu

| | |
|---|---|
| Faza | **2-FW — specyfikacja firmware w toku** |
| Bramka | **G0 zablokowana** |
| Ostatni audyt | AUD-ECU-002, 11.10.2026 — werdykt **NO-GO** |
| Wykonane testy | **zero** |
| Zbudowany sprzęt | **brak** |

Zero wykonanych testów jest stanem oczekiwanym — nie zbudowano jeszcze żadnej płytki. 100 identyfikatorów testów to **miejsca na dowód, nie wykonane próby**. Żadne wymaganie nie jest zamknięte dowodem.

### Liczby

Wpisywane z wyniku `scripts/kontrola.py`; od 25.11.2026 skrypt sprawdza, że ta tabela zgadza się z dokumentami.

| Pozycja | Stan |
|---|---|
| Wymagania z identyfikatorem | 220 |
| Pokrycie w tabeli traceability | 220 / 220 |
| Wymagania bez ustalonej wartości — **blokują G0** | **1** |
| Wymagania bez ustalonej wartości — wariant B/C, poza G0 | 8 |
| Wymagania bez ustalonej wartości — MVP-A, poza G0 (decyzja) | 1 |
| Kody usterek w macierzy | 76 |
| Identyfikatory testów | 222 |
| Pozycje otwarte | 70 |
| Założenia (3 obalone, 8 potwierdzonych, 27 niepotwierdzonych) | 38 |

---

## Pozycja o najwyższym priorytecie

**Tor zapłonu MVP-A: AC-CDI** (decyzja 18.10.2026). Beta 300 RR 2015 ma osobne uzwojenie wzbudzające w statorze; zachowujemy fabryczną cewkę, a energię iskry bierzemy z tego uzwojenia. Driver VBG08H-E wypadł z projektu.

Pomiary na fabrycznym motocyklu wykonane 30.11–2.12.2026 (zostaje krok 7 z enkoderem na prototypie). Następny krok: **decyzje wynikające z pomiarów** — ładowanie (O-071), obwiednia napięciowa (SYS-ENV-009), typ przycisku kill (O-015), blok CDI (O-001) — potem dalsze arkusze schematu. Szczegóły: `otwarte.md` O-001, [`measurements/wynik-triazu-zaplonu.md`](measurements/wynik-triazu-zaplonu.md), [`measurements/wynik-pomiaru-wzbudzajacego.md`](measurements/wynik-pomiaru-wzbudzajacego.md).

---

## Dokumentacja

Pięć plików. Każdy odpowiada na jedno pytanie.

| Plik | Odpowiada na pytanie |
|---|---|
| [`produkt.md`](produkt.md) | **Co budujemy i jak to jest zbudowane?** Zakres, warianty, decyzje sprzętowe z uzasadnieniami i odrzuconymi alternatywami, komponenty, zasilanie, złącze, uśpienie, HMI, budżety, obudowy, obwiednia środowiskowa |
| [`wymagania.md`](wymagania.md) | **Co musi być spełnione i czym to udowodnimy?** Wymagania (liczba w tabeli stanu wyżej) z wartościami i metodą weryfikacji + tabela pokrycia od wymagania do dowodu |
| [`firmware.md`](firmware.md) | **Jak firmware ma się zachowywać?** Maszyna stanów, bezpieczeństwo i macierz usterek, trigger i synchronizacja, punkty C.2–J otwarte |
| [`otwarte.md`](otwarte.md) | **Czego jeszcze nie wiemy i co może być fałszywe?** Jedyny rejestr pozycji otwartych, założenia, ryzyka zaakceptowane świadomie |
| [`proces.md`](proces.md) | **W jakiej kolejności i kiedy można przejść dalej?** Fazy, bramki, kryteria odbioru wyrobu, plan prac |
| [`HISTORIA.md`](HISTORIA.md) | **Co się zmieniło i dlaczego?** Jedna linia na zmianę merytoryczną, najnowsze u góry |
| [`CLAUDE.md`](CLAUDE.md) | **Jak Claude ma pracować w tym projekcie?** Zasady Pawła, obowiązki po każdej zmianie, konwencje i narzędzia — czytany na starcie każdej sesji Claude |

| Katalog | Zawartość |
|---|---|
| `diagrams/` | Architektura systemu, łańcuch odcięcia zapłonu, zatrzask K4 — źródło Mermaid i render PNG |
| `measurements/` | Procedury pomiarowe do wykonania na sprzęcie i ich wyniki |
| `audit/` | Otrzymane raporty audytowe w formie dostarczonej |
| `scripts/` | Kontrola spójności i liczniki; modele: kąt zapłonu (`model_kata.py`), termika i czytelność HMI (`termika_hmi.py`), czarna skrzynka i podział W25Q128 (`bilans_logu.py`), **budżet wykonalności (`budzet_wykonalnosci.py`) ze szkieletem pomiarowym sterowników (`szkielet/`) i rozmiarem profili map (`bilans_map.py`)**, drabinka przycisków HMI, przydział pinów |


**Od czego zacząć:** `otwarte.md` rozdz. „Co blokuje bramkę G0" i `proces.md` rozdz. 5. Dają aktualny obraz stanu na dwóch stronach.

---

## Zakres produktu

| Wariant | Motocykl odniesienia / układ paliwowy | Zakres sterowania |
|---|---|---|
| **MVP-A** — gaźnik | **Beta 300 RR 2015**, 1-cyl. 2T, **bez TPS** | Zapłon (mapa jednowymiarowa), ogranicznik obrotów, wskaźnik biegu, prędkość i przebieg, motogodziny, wyjścia mocy, diagnostyka |
| B — TPI | Wtrysk do kanałów przepłukujących (2 wtryskiwacze) | Dodatkowo wtrysk paliwa |
| C — TBI | Wtrysk w gardzieli przepustnicy (1 wtryskiwacz) | Dodatkowo wtrysk paliwa |

**Projektowany jest wyłącznie MVP-A.** Warianty B i C mają zarezerwowane zdolności sprzętowe, ale nie mają własnych specyfikacji.

Świadomie usunięte z produktu: **quickshifter i czujnik sprzęgła**, blokada rozrusznika na biegu, automatyczne ograniczenie mocy przy przegrzaniu, regulacja napięcia szyn przez mikrokontroler. Uzasadnienia w `produkt.md` rozdz. 1.1.

---

## Kontrola spójności

```bash
python3 scripts/kontrola.py
```

Sprawdza pokrycie wymagań, generuje liczniki, weryfikuje odwołania do pozycji otwartych i wykrywa osierocone identyfikatory. Kod wyjścia 1 oznacza znalezione rozbieżności.

Istnieje dlatego, że liczniki wpisywane ręcznie rozjechały się z rejestrami — dokumenty podawały 51 kodów usterek i 107 testów przy rzeczywistych 47 i 100.

---

## Dokumentacja przed konsolidacją

Stan dokumentacji sprzed 13.10.2026 — dawny dokument główny, odpowiedzi na oba audyty, przegląd komponentów i nieaktualna specyfikacja Fazy 3 — został na gałęzi **[`Old-docs`](https://github.com/DustWorx/DustONE-project-docs/tree/Old-docs)**, z tagiem `baseline-2026-10-13`. Ta gałąź jest kopią bezpieczeństwa: **nie jest rozwijana i nie należy jej traktować jako źródła aktualnego stanu.**

Aktualna dokumentacja żyje na gałęzi **`Actual-documentation`** i to ona jest jedynym źródłem obowiązującego stanu projektu.

---

## Ograniczenia, o których trzeba wiedzieć przy czytaniu

- **Nie było niezależnego przeglądu ludzkiego.** Oba audyty i cała dokumentacja powstały jako analiza wspierana modelem językowym. Przed uruchomieniem toru energii, odcięcia i synchronizacji potrzebny jest punktowy przegląd przez drugiego inżyniera — pozycja O-057.
- **Dwadzieścia siedem założeń nie jest potwierdzonych pomiarem.** `otwarte.md` rozdz. 8 wymienia je wraz z tym, co się zawali, jeśli są fałszywe. Trzy już się zawaliły.
- Dokumenty opisują stan projektowy, nie zweryfikowany sprzętowo.
