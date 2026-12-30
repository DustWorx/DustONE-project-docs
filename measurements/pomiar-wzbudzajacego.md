# Pomiar uzwojenia wzbudzającego, iskry, pick-upu i instalacji ładowania — Beta 300 RR 2015

**Plan sesji z oscyloskopem — wersja 30.11.2026, na sesję 1.12.2026.** Kolejność etapów ustawiona tak, żeby sondy przepinać jak najmniej razy. Krok 2 (multimetr) wykonany 30.11.2026 — wyniki: [`wynik-pomiaru-wzbudzajacego.md`](wynik-pomiaru-wzbudzajacego.md). Numery kroków (4, 5a, 5b, 5c, 6a, 6b) są tymi, do których odwołują się `otwarte.md` i `wymagania.md`.

Pomiar na pracującym silniku z **fabrycznym CDI**, przez wkłucia w spięte złącza.

## Co zamyka ta sesja

| Temat | Etap | Co odblokowuje |
|---|---|---|
| Amplituda i okno ładowania uzwojenia wzbudzającego (O-001, Z14); który półokres niesie energię — masa jednego końca czy mostek | 3, 4 | Arkusz 3.1 |
| Najwyższe napięcie kondensatora fabrycznego CDI w funkcji obrotów → próg ogranicznika ładowania (ECU-IGN-034, O-003) | 4 | Arkusz 3.1 |
| Kształt i polaryzacja impulsu na cewce; narastanie napięcia na tyrystorze (Z23) | 3, 4 | Arkusz 3.2 |
| Fabryczna krzywa wyprzedzenia (Z4) | 4 | Mapa startowa |
| Amplituda pick-upu w funkcji obrotów, odniesienie pick-upu w CDI | 3, 4 | Arkusz 4.1 |
| Cofnięcie wału, iskra wsteczna (O-009, ECU-IGN-019); obroty na kopnięcie (Z3) | 5 | Firmware C.1.12 |
| Tętnienia akumulatora; bilans ładowania z oświetleniem (O-022, Z33) | 6 | Wymaganie odporności na tętnienia, budżet mocy |
| Napięcie jałowe uzwojenia ładującego (O-022, SYS-ENV-009 — korekta 35 V) | 7 | Arkusz 1.1 (TVS) |
| Dioda w cewce przekaźnika rozrusznika, czas puszczania (Z25, O-029) | 8 | Kanał rozrusznika |

## Czego ta sesja nie zamknie

Nie blokują rysowania schematów — każda ma rozwiązanie zapasowe zapisane w dokumentacji:

- **Zbocze elektryczne VR względem GMP** (O-005, Z13) — krok 7 z tarczą z wydruku, na prototypie ECU.
- **Indukcyjność obwodu rozładowania** (Z22) — na prototypie, oscyloskopem z okresu drgań przy znanym kondensatorze; płytka bez dławika (decyzja Pawła 3.12.2026).
- **Czas od zbocza do iskry, przerzut kondensatora, energia iskry** (Z27, Z31, O-011) — na prototypie.
- **Drgania i udary** (O-047) — zestaw STEVAL i jazda, osobny dokument [`pomiar-drgan.md`](pomiar-drgan.md).
- **Temperatura w miejscu montażu** (Z20) — rejestrator latem.

---

## Przygotowanie

| Element | Uwagi |
|---|---|
| Rigol DHO804 | 4 kanały |
| 3× sonda FNIRSI P4100 (100:1, 2 kV) | CH1, CH2, CH3 |
| 1× sonda Rigol z zestawu (przełącznik ×1/×10) | CH4 — **tylko pick-up i akumulator** (300 V CAT II przy ×10) |
| Igły do wkłuwania w złącza od tyłu, izolowane | Albo cienkie szpilki w koszulce termokurczliwej |
| Opaski zaciskowe, taśma izolacyjna | Przewody sond; odsłonięte styki regulatora w etapie 7 |
| Multimetr | Kontakt igieł, etap 8 |
| **Pendrive FAT32** | Zapisy prosto na pendrive; przeniesienie kopnięcia z 30.11.2026 z pamięci wewnętrznej |
| **Zapasowa świeca + przewód z krokodylkami** | Etap 5, krok 6b |
| Kartka na notatki | Karta na końcu dokumentu |

## Bezpieczeństwo

- **Dwusuw w zamkniętym garażu — tlenek węgla.** Brama otwarta przez cały czas pracy silnika.
- **Na uzwojeniu wzbudzającym, na cewce, na uzwojeniu ładującym bez regulatora i na cewce przekaźnika przy puszczeniu są dziesiątki do setek woltów.** Nie dotykać igieł, sond ani przewodów, gdy silnik pracuje. Podłączać i przepinać wyłącznie przy zgaszonym silniku.
- **Wszystkie krokodylki masy na jednej śrubie skrzyni korbowej** (ta sama co w kroku 2). Oscyloskop uziemiony przez zasilacz z bolcem — tak ma zostać, nie „odpływać” oscyloskopu. **Żadna ładowarka ani inne urządzenie z sieci podłączone do motocykla.**
- Przed pierwszym krokodylkiem: multimetr AC i DC między masą silnika a zaciskiem uziemienia oscyloskopu — **~0 V**. Inny wynik — nie podłączać, najpierw znaleźć przyczynę.
- **CH4 (sonda Rigol) nigdy na uzwojenia ani cewki.** Przełącznik na korpusie zawsze ×10.
- Przewody sond z dala od przewodu świecy i wydechu, przypięte opaskami.
- Wysokie obroty: krótko, na rozgrzanym silniku, na luzie, według własnej oceny.
- **Wciśnięty kill: fabryczne CDI zwiera do masy uzwojenie wzbudzające i pick-up** (30.11.2026) — przy nim nie ma czego mierzyć. Kill wciskasz tylko do gaszenia i w etapie 8.

---

## Etap 0 — Ustawienia wspólne (raz, przy stole)

| Ustawienie | Wartość | Dlaczego |
|---|---|---|
| Pamięć | **100 k** | CSV 4 kanałów ma kilka MB; rozdzielczość z zapasem (przy 2 ms/dz próbka co 0,2 µs, a 1° przy 7000 obr/min to 24 µs) |
| Tryb poziomy | **automatyczny ROLL wyłączony** (menu poziome) | W trybie ROLL zapis z pamięci daje pusty plik (1.12.2026) |
| Akwizycja | **zwykła (Normal)**; **Peak Detect** tam, gdzie tabela tak mówi (podstawy ≥ 50 ms/dz) | Przy 50 ms/dz próbka co 5 µs — impuls na cewce (kilkadziesiąt µs) mógłby zniknąć między próbkami |
| Ograniczenie pasma | 20 MHz na wszystkich kanałach | Zakłócenia od iskry |
| Sprzężenie wyzwalania | **DC** zawsze | Próg bezwzględny. Przy zakłóceniach — **HF Reject**, nie AC |
| Pomiary na ekranie | **Częstotliwość CH3** | **Obroty = częstotliwość × 60** (iskra co obrót): 25 Hz = 1500, 50 Hz = 3000, 83 Hz = 5000, 117 Hz = 7000, 150 Hz = 9000 obr/min |
| Zapis przebiegu | Save Wave: źródło **pamięć (Memory)**, format **CSV**, na pendrive | Bez pendrive'a — pamięć wewnętrzna; przy braku miejsca format BIN |
| Zapis obrazu | Save Image: PNG, **ta sama nazwa** co CSV | — |

**Każdy zapis:** obraz zatrzymany (Single kończy sam; w trybie Normal — Stop) → sprawdzić, że żaden kanał nie jest ucięty u góry ani u dołu (jeśli jest — zwiększyć V/dz i powtórzyć) → Save Wave → Save Image → wpis na karcie notatek (nazwa, częstotliwość CH3, uwagi).

**Poziom wyzwalania da się ustawić tylko w zakresie ekranu wybranego kanału** — jeśli nie da się ustawić żądanej wartości, kanał ma złą nastawę sondy albo za małą skalę.

## Etap 1 — Krok 1: sprawdzenie sond (przy stole)

| Kanał | Sonda | Nastawa | Sprawdzenie |
|---|---|---|---|
| CH1, CH2, CH3 | P4100 | menu kanału: sonda **100X** | Wyjście kalibracyjne Rigola → kompensacja trymerem do prostokąta bez przerostów i zaokrągleń; potem zaciski akumulatora: **12–13 V** |
| CH4 | Rigol | przełącznik na sondzie **×10**, menu kanału: **10X** | Jw. |

Inny odczyt niż 12–13 V — zła nastawa albo uszkodzona sonda. **Nie przechodzić dalej bez tego.**

## Etap 2 — Krok 3: podłączenie (silnik zgaszony)

| Kanał | Sonda | Punkt | Skala | Sprzężenie, offset |
|---|---|---|---|---|
| CH1 | P4100, 100X | **czerwono-biały** — uzwojenie wzbudzające | 50 V/dz | DC, 0 |
| CH2 | P4100, 100X | **czarno-czerwony** — uzwojenie wzbudzające | 50 V/dz | DC, 0 |
| CH3 | P4100, 100X | zacisk uzwojenia pierwotnego cewki (przewód od sterownika) | 100 V/dz | DC, 0 |
| CH4 | Rigol, ×10 | **czerwony** — pick-up (zielony jest masą pick-upu w fabrycznym CDI — 1.12.2026) | 5 V/dz | DC, 0 |
| MATH | — | **CH1 − CH2** (napięcie na uzwojeniu wzbudzającym) | 50 V/dz | — |

Igły wkłuwane od tyłu w **spięte** złącza. Krokodylki wszystkich czterech sond na śrubie masy.

**Kontakt igieł** (silnik zgaszony, multimetr Ω, po metalu igieł):

| Pomiar | Ma wyjść |
|---|---|
| igła CH1 ↔ igła CH2 | kilka–kilkanaście Ω (przez uzwojenie wzbudzające) |
| igła CH4 ↔ zielony przewód pick-upu | ~90 Ω |
| igła CH3 ↔ masa | ułamek oma (przez uzwojenie pierwotne cewki) |

OL — igła siedzi w uszczelce, nie na styku; wkłuć głębiej.

## Etap 3 — Rozpoznanie (silnik na wolnych obrotach, ok. 2 minuty)

Cel: ustalić polaryzację impulsu na cewce (od niej zależy wyzwalanie w etapie 4) i sprawdzić, czy wszystko widać.

| Ustawienie | Wartość |
|---|---|
| Kanały | jak w etapie 2 |
| Wyzwalanie | **Auto**, źródło CH3, DC, zbocze narastające, +50 V |
| Podstawa czasu | 10 ms/dz, punkt wyzwolenia na środku |
| Akwizycja | zwykła |

1. Odpalić (kopnięcie albo rozrusznik), wolne obroty.
2. Odczytać i zapisać na karcie:
   - **CH3:** impuls idzie najpierw **w górę czy w dół**, ile woltów szczytu;
   - **CH1 i CH2:** czy wychylają się oba, czy jeden stoi przy zerze (to mówi, jak fabryczne CDI łączy uzwojenie z masą);
   - **CH4:** amplituda pick-upu.
3. Stop → zapis **`3_rozpoznanie`**.
4. **Ustawić wyzwalanie na etap 4:** impuls w górę → zbocze narastające, **+50 V**; impuls w dół → zbocze opadające, **−50 V**. **Próby odpalania 1.12.2026: impuls ujemny** — spodziewane zbocze opadające, −50 V.
5. Zgasić killem.

## Etap 4 — Krok 4: iskra, uzwojenie wzbudzające, pick-up

**Kanały jak w etapie 2**, poza skalą CH4 z tabeli. **Wyzwalanie: źródło CH3, DC, zbocze i poziom z etapu 3.** Punkt wyzwolenia na środku. Od 5000 obr/min sprawdzać, czy CH1, CH2 i MATH nie są ucięte — wtedy 100 V/dz.

| Nazwa | Stan | Czas/dz | CH4 | Akwizycja | Tryb |
|---|---|---|---|---|---|
| `4_1_kopniecie` | silnik zgaszony; uzbroić, kopnąć | 50 ms | 2 V/dz | **Peak Detect** | **Single** |
| `4_2_kopniecie` | jw., drugie podejście (jeśli odpalił — zgasić killem) | 50 ms | 2 V/dz | Peak Detect | Single |
| `4_1b_rozrusznik` | silnik zgaszony; uzbroić, rozruch przyciskiem start | 50 ms | 2 V/dz | Peak Detect | Single |
| `4_3_jalowy` | wolne obroty, rozgrzany | 10 ms | 5 V/dz | zwykła | Normal → Stop |
| `4_3b_jalowy_zielony` | zgasić, CH4 na **zielony** przewód pick-upu, odpalić, wolne obroty; po zapisie zgasić i CH4 z powrotem na czerwony | 10 ms | 5 V/dz | zwykła | Normal → Stop |
| `4_4_3000` | ~3000 obr/min (50 Hz) | 5 ms | 10 V/dz | zwykła | Normal → Stop |
| `4_5_5000` | ~5000 obr/min (83 Hz) | 5 ms | 20 V/dz | zwykła | Normal → Stop |
| `4_6_7000` | ~7000 obr/min (117 Hz), krótko | 2 ms | 20–50 V/dz | zwykła | Normal → Stop |
| `4_7_max` | najwyższe bezpieczne na luzie, krótko; **zapisać częstotliwość** | 2 ms | 20–50 V/dz | zwykła | Normal → Stop |

Podstawy czasu obejmują **co najmniej dwa pełne obroty**. Kopnięcie na ciepłym silniku jest pełnowartościowe — liczy się prędkość obrotu, nie temperatura. Pick-up VR rośnie z obrotami do kilkudziesięciu–~100 V; skala CH4 ma utrzymać przebieg w ekranie i na co najmniej 2 działkach.

## Etap 5 — Krok 6: cofnięcie wału i obroty na kopnięcie

**Kanały jak w etapie 2, CH4 na czerwonym, 1 V/dz.**

| Ustawienie | Wartość |
|---|---|
| Wyzwalanie | źródło **CH4**, DC, zbocze „oba” (Either) albo narastające, **0,3 V** (przy zakłóceniach 0,5–1 V albo HF Reject) |
| Tryb | **Single** |
| Akwizycja | **Peak Detect** |
| Punkt wyzwolenia | 10–20 % szerokości ekranu od lewej |

Jeśli CH4 nic nie łapie: tryb Roll (200 ms/dz), sprawdzić, czy pick-up w ogóle widać; w ostateczności wyzwalać z CH1 albo CH2 (zbocze „oba”, 10 V).

| Nazwa | Co robisz | Czas/dz |
|---|---|---|
| `6a_1` … `6a_5` | **Kill puszczony.** Wolne, niepełne kopnięcie: wał przechodzi przez wypust, nie pokonuje sprężania i **cofa się przez wypust**. Zwykła technika i buty | 100 ms |
| `6b_1` … `6b_3` | **Zapasowa świeca:** fajka zdjęta ze świecy w silniku i założona na zapasową; korpus zapasowej świecy **pewnie połączony z masą silnika** przewodem z krokodylkami (bez masy wysokie napięcie szuka drogi przez izolację cewki albo CDI); świeca z dala od gaźnika i paliwa. Świeca w głowicy zostaje — sprężanie prawdziwe, silnik nie odpali. Jedno pełne, energiczne kopnięcie na zapis | 200 ms |

Po `6b`: **fajka z powrotem na świecę w silniku.**

## Etap 6 — Krok 5a: akumulator i bilans ładowania

Silnik zgaszony: **końcówka CH4 z pick-upu na plus akumulatora**, krokodylek zostaje na śrubie masy.

| Kanał | Punkt | Skala | Sprzężenie, offset |
|---|---|---|---|
| CH1, CH2, CH3, MATH | bez zmian (wzbudzające, cewka) | jak w etapie 4 | — |
| CH4 | **plus akumulatora** | **1 V/dz** | DC, **offset −13 V** (przebieg na środku ekranu). Jeśli offset −13 V nie wchodzi: sprzężenie AC, 200 mV/dz (tętnienia), a średnie napięcie odczytać multimetrem na akumulatorze i wpisać na kartę |

Wyzwalanie: CH3 jak w etapie 4. Tryb Normal → Stop. Akwizycja zwykła. Podstawa czasu **5 ms/dz**. Dodatkowe pomiary na ekranie: **średnia CH4** i **wartość międzyszczytowa CH4** — zapisać na karcie przy każdym punkcie.

| Nazwa | Obroty | Światła |
|---|---|---|
| `5a_jalowy_off`, `5a_jalowy_on` | wolne | wył. / mijania |
| `5a_3000_off`, `5a_3000_on` | ~3000 (50 Hz) | wył. / mijania |
| `5a_5000_off`, `5a_5000_on` | ~5000 (83 Hz) | wył. / mijania |
| `5a_7000_off`, `5a_7000_on` | ~7000 (117 Hz) | wył. / mijania |

Jeśli są długie światła — jeden dodatkowy zapis `5a_5000_drogowe`.

## Etap 7 — Krok 5b: uzwojenie ładujące bez regulatora

Silnik zgaszony: **rozpiąć złącze regulatora od statora.** CH1 i CH2 przełożyć z uzwojenia wzbudzającego na uzwojenie ładujące, **po stronie statora**. Odsłonięte styki zabezpieczyć taśmą — **napięcie może przekroczyć 100 V.**

| Kanał | Punkt | Skala | Sprzężenie, offset |
|---|---|---|---|
| CH1 | **żółty** — uzwojenie ładujące | 50 V/dz | DC, 0 |
| CH2 | **biały** — uzwojenie ładujące | 50 V/dz | DC, 0 |
| CH3 | bez zmian (cewka — obroty) | jak w etapie 4 | — |
| CH4 | bez zmian (akumulator) | 1 V/dz | DC, −13 V |
| MATH | CH1 − CH2 | 50 V/dz | — |

Wyzwalanie: CH3 jak w etapie 4. Tryb Normal → Stop. Akwizycja zwykła. **Krótko — motocykl pracuje na samym akumulatorze.**

| Nazwa | Obroty | Czas/dz |
|---|---|---|
| `5b_jalowy` | wolne | 10 ms |
| `5b_5000` | ~5000 (83 Hz) | 5 ms |
| `5b_max` | najwyższe bezpieczne, krótko | 2 ms |

Zgasić. **Złącze regulatora z powrotem.**

## Etap 8 — Krok 5c: dioda w cewce przekaźnika rozrusznika

Silnik zgaszony.

1. Multimetr na napięcie DC: z dwóch przewodów przycisku start (**szaro-czarny, biało-pomarańczowy**) ten, który przy puszczonym przycisku ma **~12 V** względem masy, to dolny koniec cewki przekaźnika.
2. Sondę CH3 przełożyć z cewki zapłonowej na ten przewód.

| Ustawienie | Wartość |
|---|---|
| CH3 | **50 V/dz**, DC, offset 0 |
| Wyzwalanie | źródło CH3, DC, zbocze **narastające**, **+6 V** (z diodą napięcie nie przekroczy ~13 V, więc wyższy próg by go nie złapał) |
| Tryb | **Single** |
| Podstawa czasu | **1 ms/dz**, punkt wyzwolenia na 20 % od lewej |
| Akwizycja | zwykła |

3. **Kill wciśnięty** — zwiera tylko obwody CDI, obwodu przekaźnika nie dotyka; rozrusznik zakręci, silnik nie odpali.
4. Uzbroić Single, nacisnąć start na ~0,5 s i puścić. Zapis **`5c_1`**, powtórzyć **`5c_2`**. **Przy puszczeniu napięcie może przekroczyć kilkaset woltów.**

Z diodą równoległą napięcie zatrzymuje się ~0,7 V ponad akumulatorem; bez diody — wysoka szpilka. Ten sam zapis daje czas puszczania przekaźnika.

## Etap 9 — Koniec

1. Silnik zgaszony, sondy zdjęte, igły wyjęte.
2. Sprawdzić: złącze statora, pick-upu i regulatora spięte; fajka na świecy w silniku; przewód cewki na miejscu.
3. Pendrive: wszystkie CSV i PNG z tej sesji **oraz kopnięcie z 30.11.2026 z pamięci wewnętrznej**. Spakować w jeden zip i przesłać razem ze zdjęciem karty notatek i zdjęciem miejsc wpięcia sond.

## Karta notatek

| Zapis | Częstotliwość CH3 [Hz] | Uwagi (polaryzacja, ucięcie, odpalił / nie, średnia i międzyszczytowa CH4 w 5a) |
|---|---|---|
| `3_rozpoznanie` | | CH3 w górę / w dół, … V; CH1 / CH2 — który się wychyla; CH4 … V |
| `4_1` … `4_7` | | |
| `6a_1` … `6a_5` | — | iskra przy cofnięciu: tak / nie |
| `6b_1` … `6b_3` | — | |
| `5a_…` | | średnia … V, międzyszczytowa … V |
| `5b_…` | | |
| `5c_1`, `5c_2` | — | |
| Kopnięcie z 30.11.2026 | — | nazwa pliku; odpalił / nie |

---

## Krok 2 — Identyfikacja przewodów (silnik zgaszony)

**Wykonany 30.11.2026** — wyniki i wnioski: [`wynik-pomiaru-wzbudzajacego.md`](wynik-pomiaru-wzbudzajacego.md).

Na złączach między silnikiem a sterownikiem zapłonu zapisz **kolory** i zmierz rezystancje (złącze rozłączone tylko na czas tego kroku):

| Para | Rezystancja | Kolory |
|---|---|---|
| Uzwojenie wzbudzające (2 przewody statora do sterownika) | …… Ω | …… |
| Pick-up (osobna wtyczka) | …… Ω | …… |
| Każdy z przewodów powyżej względem masy silnika | …… (zwarty / izolowany) | — |
| **Przycisk kill:** przewód kill względem masy — przycisk puszczony / wciśnięty (dodane 1.11.2026, O-015) | …… / …… Ω | …… |
| **Uzwojenie pierwotne cewki zapłonowej** — rezystancja; **indukcyjność miernikiem LCR, jeśli dostępny** (dodane 9.11.2026, O-003, Z22). **30.11.2026: brak LCR — indukcyjność z okresu oscylacji rozładowania na prototypie (Z22; od 3.12.2026 płytka bez dławika)** | …… Ω / …… µH | …… |
| **Cewka przekaźnika rozrusznika** — rezystancja; indukcyjność miernikiem LCR, jeśli dostępny (dodane 11.11.2026, O-029, Z25). **Korekta 30.11.2026:** pomiar „w obie strony” nie wykrywa diody równoległej — cewka kilku Ω bocznikuje ją przy prądzie stałym; diodę sprawdza krok 5c | …… Ω, …… mH | …… |
| **Przycisk start** — liczba przewodów, stan przy puszczonym i wciśniętym, czy przekaźnik jest przełączany po stronie masy (dodane 30.11.2026) | …… | …… |

Ostatni wiersz rozstrzyga, czy uzwojenie wzbudzające i pick-up są pływające, czy mają jeden koniec na masie. Potrzebne do projektu wejść ECU.

Złącza z powrotem połączyć.

## Krok 7 — Zbocze elektryczne VR z tarczą z wydruku (decyzja Pawła 27.12.2026 — zamiast enkodera; O-005, O-006, ECU-IGN-037) — na prototypie ECU

**Cel:** kąt początku (θ_el) i końca wypustu, jakie widzi ECU, względem GMP z dokładnością **±0,15°**, **w całym zakresie obrotów** (Z13; decyzja Pawła 29.12.2026). Z sygnału z 30.12.2026: 32,3° przed i 0,4° po GMP. Obliczenia: `scripts/kat_vr.py`.

**Zasada.** Tarcza z kreskami obraca się z wałem, a dwa czujniki szczelinowe naprzeciw siebie zamieniają kreski na impulsy. Oscyloskop zapisuje je razem z COUT1 i COUT2, a skrypt liczy kąt zbocza z czasu między sąsiednimi kreskami. Tarcza przyklejona krzywo zawyża kąt na jednym czujniku i zaniża na drugim — średnia usuwa ten błąd. Z jednym czujnikiem błąd wyszedłby ok. ±0,24°, więc potrzebne są dwa.

**Sprzęt dodatkowy:**

| Element | Wymagania |
|---|---|
| Tarcza | Wydruk 1:1 na folii, 180 kresek i 180 przerw (kreska 0,96 mm na promieniu 55 mm), pasek kresek wysoki na 8 mm; jedna przerwa zaczerniona jako znacznik, ok. 90° od GMP. Drukarka **laserowa** — czarny tusz atramentowy bywa przezroczysty dla podczerwieni. Plik do druku przygotuje Claude, gdy Paweł zmierzy średnicę koła magnesowego |
| Krążek nośny | Sztywny (plexi albo sklejka 2–3 mm), z otworem na nakrętkę koła, promień mniejszy od promienia kresek o ok. 8 mm: w szczelinę czujnika wchodzi sama folia. Przyklejony do czoła koła magnesowego, wycentrowany do 0,5 mm |
| 2 × czujnik szczelinowy | Przysłona 0,5 mm, np. Vishay TCST2202 (karta 81147 rev. 1.0: szczelina 3,1 mm, 950 nm, ton/toff typ. 10/8 µs przy 2 mA i 100 Ω) |
| Układ czujników | Dioda 20 mA, emiter fototranzystora przez 100 Ω do masy, komparator (np. LM393) z progiem w połowie wahnięcia; większy rezystor spowalnia czujnik |
| Wspornik czujników | Na śrubach pokrywy, czujniki naprzeciw siebie (180° ± 2°) |
| Czujnik zegarowy 0,01 mm z adapterem do otworu świecy | Wyznaczenie GMP, zakres ≥ 5 mm |
| Prototyp ECU | Zasilany z 12 V, kill switch w pozycji STOP; COUT1 — pin 4, COUT2 — pin 5 układu U4101 (decyzja Pawła 27.12.2026, zamiast płytki testowej MAX9926) |

**Sprawdzenie na stole, przed montażem.** (1) Suwmiarką średnica wydruku w dwóch kierunkach prostopadłych: różnica **≤ 0,1 mm** na 110 mm — większa oznacza, że drukarka rozciąga obraz. (2) Kreska zasłania czujnik całkowicie, przerwa odsłania — pełne wahnięcie na oscyloskopie. (3) Opóźnienie każdego czujnika: dioda czujnika z generatora, oscyloskopem czas od włączenia i wyłączenia diody do zbocza komparatora; dokładność ±3 µs, skrypt je odejmuje.

**Przygotowanie.** W Becie stojan jest w lewej pokrywie, a pick-up zostaje na silniku (informacja Pawła 7.12.2026). Po zdjęciu pokrywy zapłon nie działa — w tym kroku iskra nie jest potrzebna. Świeca wykręcona: bez sprężania wał obraca się równo.

**7a — Pick-up z pokrywą i bez (Z51).** Przed zdjęciem pokrywy: 5. bieg, tylne koło kręcone ręką, zapis pick-upu (sonda 10×). To samo po zdjęciu pokrywy przy podobnych obrotach. Porównanie kształtu i położenia przejścia przez zero względem szczytów, w odniesieniu do okresu.

**7b — GMP.** Czujnik zegarowy w otworze świecy. Przy samym GMP tłok prawie stoi (1° obrotu to ok. 7 µm), więc GMP wyznacza się z boków. Obracać wał powoli w kierunku pracy silnika, **bez cofania**, i zapisać odczyt czujnika zegarowego przy każdym przełączeniu czujnika A i B — od ok. 5 mm przed GMP do ok. 5 mm po GMP. Z odczytów 1,5–5 mm po obu stronach skrypt liczy środek, osobno dla każdego czujnika. Trzy powtórzenia; rozrzut > 0,1° — sprawdzić mocowanie czujnika zegarowego.

**7c — Zbocza MAX9926.** 5. bieg, tylne koło kręcone ręką w kierunku jazdy (200–600 obr/min, jak 6a), co najmniej 10 przejść wypustu na zapis.
- Zapis główny: CH1 — czujnik A, CH2 — czujnik B, CH3 — COUT1 (płat natarcia), CH4 — COUT2 (płat spływu)
- Zapis pomocniczy: CH1 — A, CH2 — B, CH3 — pick-up analogowo (sonda 10×), CH4 — COUT1

Kreski liczone od znacznika. Długość wypustu = różnica kątów zboczy COUT1 i COUT2.

**7d — Kontrola tarczy.** Po 7c powtórzyć 7b: GMP przesunięty o > 0,1° oznacza, że tarcza się ruszyła — powtórzyć całość. Różnica θ_el między czujnikami > 0,5° oznacza mimośród ponad 0,5 mm — wycentrować tarczę lepiej.

**7e — Zależność od obrotów (stanowisko z silnikiem, decyzja Pawła 6.12.2026).** Koło magnesowe, pokrywa ze stojanem i pick-up w uchwycie odtwarzającym położenie i szczelinę z silnika; ta sama tarcza i czujniki. θ_el i długość wypustu przy kilku prędkościach do ok. 3000 obr/min; odniesienie do GMP — przez kąt między znacznikiem a zboczem przy najniższej prędkości stanowiska, porównany z 7c. Wyżej błąd od opóźnienia czujnika rośnie (±0,11° przy 6000, ±0,18° przy 10 000 obr/min) — sposób pomiaru do decyzji przy budowie stanowiska.

**Wynik:** θ_el i długość wypustu w funkcji obrotów, rozrzut ≤ ±0,15° i ±0,1° (T-IGN-037); wartości do profilu granic (C.1.10). **Dokładność z symulacji** (`scripts/kat_vr.py`, 95 % prób, przy powyższych kryteriach): θ_el ±0,04°, długość wypustu ±0,06°. Symulacja nie obejmuje luzu łożysk wału i wpływu zdjętej pokrywy (Z51).

## Krok 8 — Pojemność kondensatora w fabrycznym CDI (na motocyklu, O-081)

**Po co:** od niej zależy, jaką energię ma fabryczna iskra i czy nasz kondensator 0,94 µF zostaje.

**Próba na stole 30.12.2026 — metoda odrzucona.** Ładowanie z akumulatora przez 9,66 kΩ (12,8 V, potem 25 V z kondensatorem 470 µF w szeregu), węzeł czerwono-biały + czarno-czerwony + czarny na plusie: napięcie skacze od razu do pełnej wartości, bez łuku (`cdi_poj_1…3`). Styk sprawdzony (1,8 MΩ na końcówce sondy). Przy tak niskim napięciu CDI nie przepuszcza prądu do kondensatora — budowa wewnętrzna inna, niż założono. **Szacunek z zapisów z 2.12.2026** (kształt narastania napięcia przy ładowaniu, L uzwojenia 0,095 H): 1,0–2,4 µF — za szeroko na decyzję.

**Zasada:** CDI ładuje kondensator samo przy kopnięciu i rozładowuje go przez tyrystor, ale zamiast w cewkę zapłonową — w znany rezystor. Pojemność = stała czasowa opadania / rezystancja.

**Zestaw zamiast cewki:** 1 kΩ + 330 Ω szeregowo, a równolegle do nich dioda 1N4007 (albo inna ≥ 400 V, 1 A): **anoda do przewodu CDI, pasek do masy**. Dioda przepuszcza prąd ładowania; bez niej kondensator się nie naładuje. Wpięta odwrotnie zwiera kondensator przez tyrystor — kierunek sprawdzić multimetrem przed podłączeniem. Rezystancję zmierzyć przed próbami i po nich.

| Co | Podłączenie |
|---|---|
| CDI | na miejscu, wszystkie wtyczki spięte poza przewodem niebiesko-białym do cewki; cewka odłączona, silnik nie odpali |
| Zestaw | między niebiesko-białym od strony CDI a śrubą masy |
| CH1 — P4100, 100X | niebiesko-biały; krokodylek na śrubę masy |

**Ustawienia:** CH1 DC, 50 V/dz, zero 1 działka od góry; 2 ms/dz; wyzwalanie CH1, zbocze opadające, −50 V, Single; chwila wyzwolenia 1 działka od lewej. Przycisk kill puszczony. Na niebiesko-białym jest do 250 V — nie dotykać przy kopaniu.

**Pomiar:** trzy zwykłe kopnięcia, zapisy `cdi_roz_1…3` (CSV i PNG). **Odczyt na oko:** czas od szczytu do 37 % szczytu ≈ 1,3 ms przy 1 µF, 2,7 ms przy 2 µF, 4 ms przy 3 µF.

## Krok 9 — Drgania własne uzwojenia wzbudzającego (silnik stoi, O-081, Z70)

**Po co:** po przełączeniu D3102 w szereg napięcie uzwojenia po zaniku prądu przeskakuje poza wartość ustaloną; tu widać o ile. **Zasada:** przerwać mały prąd w uzwojeniu i zapisać drgania.

**Wtyczka CDI wypięta, silnik nie obraca się.** **Zasilanie:** bateria 9 V albo akumulator 12 V. Akumulator wyjęty z motocykla albo z odpiętymi obiema klemami, bez ładowarki (krokodylek oscyloskopu jest połączony z uziemieniem gniazdka); rezystor przypiąć od razu przy klemie. Plus przez rezystor na czerwono-biały, minus na czarno-czerwony (strona stojana). **CH1 sondą P4100 (w menu kanału 100X)** na czerwono-biały, krokodylek na czarno-czerwony. Sonda Rigol ×10 nie nadaje się do prób z 1 kΩ — ma granicę 300 V.

| Próba | Rezystor | CH1 (100X, DC) | Podstawa czasu | Wyzwalanie CH1, opadające, Single |
|---|---|---|---|---|
| `uzw_drg_1…3` | 10 kΩ | 10 V/dz | 50 µs/dz | −2 V |
| `uzw_drg_4…6` | 1 kΩ | 100 V/dz | 50 µs/dz | −20 V |

**Pomiar:** podłączyć zasilanie na ok. 1 s, włączyć Single, szybko oderwać przewód z rezystorem od czerwono-białego (nie od klemy akumulatora). Oscyloskop zapisze drgania. Przy 1 kΩ pojawia się na ułamek milisekundy do ok. 400 V (energia znikoma, 8 µJ) — nie trzymać gołych końcówek palcami. CSV i PNG każdej próby.

**Wynik:** stosunek drugiego szczytu do pierwszego ≤ 30 % — D3102 w szereg bez dodatków; więcej — obwód tłumiący na wejściu uzwojenia.

## Co z tego wyliczę

| Wielkość | Z czego | Do czego |
|---|---|---|
| Amplituda wzbudzającego w funkcji obrotów, szczególnie przy kopnięciu | MATH | Napięcie kondensatora, dobór elementów bloku CDI, Z14 |
| Okno kątowe ładowania kondensatora względem pick-upu | MATH vs CH4 | Czy nasza mapa wyprzedzenia mieści się w oknie, w którym kondensator jest naładowany |
| Kąt iskry względem pick-upu w funkcji obrotów | CH3 vs CH4 | **Fabryczna krzywa wyprzedzenia** — punkt startowy naszej mapy |
| Kształt, biegunowość i **amplituda pick-upu w funkcji obrotów**; czy CDI łączy któryś koniec z masą | CH4, `4_3` wobec `4_3b` | Sieć wejściowa MAX9926 na arkuszu 4.1 (zakres i ochrona), O-005 |
| Odniesienie uzwojenia wzbudzającego w fabrycznym CDI | CH1 i CH2 osobno | Który półokres ładuje kondensator — masa jednego końca czy mostek na arkuszu 3.1 |
| Kształt impulsu na pierwotnym cewki | CH3 | Napięcie i czas impulsu — wymagania dla tyrystora |
| **Najwyższe napięcie kondensatora fabrycznego CDI w funkcji obrotów** | CH3, szczyt impulsu | **Próg ogranicznika ładowania** (ECU-IGN-034) |
| Ograniczenie prądu ładowania: szczyt napięcia uzwojenia / jego rezystancja | MATH + krok 2 | Narastanie napięcia na tyrystorze (Z23) |
| Indukcyjność obwodu rozładowania | Prototyp: okres oscylacji rozładowania przy znanym kondensatorze (płytka bez dławika — decyzja Pawła 3.12.2026) | Narastanie prądu tyrystora (Z22): wymagane ≥ 1,8 µH przy 355 V; prąd powrotny diody D3101 (Z55): ≥ 90 µH |
| Cewka przekaźnika rozrusznika | Krok 2 (rezystancja), krok 5c (dioda, czas puszczania) | Prąd kanału i klucza masy, energia wyłączenia, Zener (ECU-PWR-013, Z25) |
| Napięcie i tętnienia akumulatora | Krok 5a | Wymaganie odporności na tętnienia (×2 zmierzonych) |
| Bilans ładowania z oświetleniem | Krok 5a, średnia CH4 przy światłach | Z33 — średnia wyraźnie powyżej napięcia spoczynkowego akumulatora przy obrotach jazdy oznacza dodatni bilans; **prądu nie mierzymy** (brak cęgów DC), więc mocy uzwojenia nie wyznaczę — tylko wystarczalność dla obecnego obciążenia |
| Napięcie jałowe uzwojenia ładującego | Krok 5b | Korekta wartości 35 V w SYS-ENV-009, dobór TVS |
| Pick-up przy cofnięciu wobec obrotu do przodu | Krok 6a, CH4 | Czy kierunek da się rozpoznać z sygnału (ECU-IGN-019, O-009) |
| Iskra i ładowanie kondensatora przy cofnięciu | Krok 6a, CH3 i MATH | Czy fabryczne CDI chroni się przed iskrą wsteczną fizyką uzwojenia |
| **Zbocze elektryczne VR θ_el w funkcji obrotów** | Krok 7 | α_max (ECU-IGN-015), błąd statyczny (ECU-IGN-037), O-005 |
| **Początek i koniec wypustu, jakie widzi ECU** | Krok 7 | Kąt iskry z mapy (C.1.4) i miejsce iskry przy rozruchu, ECU-IGN-037 |
| Liczba obrotów wału na kopnięcie | Krok 6b | Koszt potwierdzenia kierunku (do jednego obrotu na kopnięcie), kryterium A14 |

**Prześlij:** zip z plikami CSV i PNG, zdjęcie karty notatek i zdjęcie miejsc wpięcia sond.
