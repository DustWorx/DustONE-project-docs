# Pomiar uzwojenia wzbudzającego, iskry i pick-upu — Beta 300 RR 2015

**Jedna sesja, trzy odpowiedzi:**

1. Amplituda i faza uzwojenia wzbudzającego względem obrotu — kiedy kondensator jest naładowany (założenie Z14, O-001)
2. Rzeczywisty moment iskry z fabrycznego CDI — **fabryczna krzywa wyprzedzenia**
3. Zbocze pick-upu względem iskry (O-005)

Pomiar na pracującym silniku z **fabrycznym CDI**, przez wkłucia w złącza. Nic nie jest rozłączane.

**Kolejność sesji (od 30.11.2026, najmniej przepinania sond):** krok 1 → krok 3 → krok 6 → krok 4 → 5a → 5b → 5c. Krok 2 wykonany 30.11.2026.

## Sprzęt

| Element | Uwagi |
|---|---|
| Rigol DHO804 | 4 kanały |
| 3× sonda FNIRSI P4100 (100:1, 2 kV) | CH1, CH2, CH3 |
| 1× standardowa sonda Rigol (przełącznik ×10) | CH4 — **tylko pick-up i akumulator** (300 V CAT II) |
| Igły do wkłuwania w złącza od tyłu, izolowane | Albo cienkie szpilki w koszulce termokurczliwej |
| Opaski zaciskowe | Do unieruchomienia przewodów sond |
| Multimetr | Krok 2, kontakt igieł, krok 5c |
| Zapasowa świeca + przewód do masy | Krok 6b |

## Bezpieczeństwo

- **Na uzwojeniu wzbudzającym i na cewce są setki woltów.** Nie dotykać igieł, sond ani przewodów, gdy silnik pracuje. Podłączać i odłączać wyłącznie przy zgaszonym silniku.
- **Wszystkie krokodylki masy w jednym punkcie masy silnika.** Jeśli zasilacz Rigola ma bolec uziemienia, motocykl zostaje uziemiony przez ten punkt — dlatego **żadna ładowarka ani inne urządzenie z sieci nie może być podłączone do motocykla w trakcie pomiaru.**
- Oscyloskop jest uziemiony (zasilacz z bolcem + przewód uziemiający na zacisku obudowy) — **tak ma zostać**, nie odłączać uziemienia, żeby „odpłynąć” oscyloskop.
- Przed wpięciem pierwszego krokodylka: multimetr na napięcie (AC i DC) między masą silnika a zaciskiem uziemienia oscyloskopu — **ma być ~0 V**. Inny wynik oznacza, że motocykl ma jakieś połączenie z siecią; nie podłączać, najpierw znaleźć przyczynę.
- Kanały CH1–CH3 ustawione na **100X przed** podłączeniem.
- Przewody sond z dala od przewodu WN świecy i od wydechu, unieruchomione opaskami.
- Wysokie obroty: krótko, na rozgrzanym silniku, na luzie, według własnej oceny.
- **Dwusuw w zamkniętym garażu — tlenek węgla.** Brama otwarta przez cały czas pracy silnika.

---

## Krok 1 — Sprawdzenie sond (przed wyjściem do motocykla)

1. Każdą P4100 podłączyć do wyjścia kalibracyjnego Rigola, kanał na 100X, wyregulować kompensację trymerem do prostokąta bez przerostów i zaokrągleń.
2. Każdą P4100 przyłożyć do zacisków akumulatora: odczyt **12–13 V**. Inny wynik = zła nastawa 100X albo uszkodzona sonda. **Nie przechodzić dalej bez tego.**
3. Sonda CH4: przełącznik na korpusie **×10**, kanał 10X, kompensacja, akumulator 12–13 V.
4. Poziom wyzwalania da się ustawić tylko w zakresie ekranu kanału — jeśli CH3 nie pozwala na 50 V, kanał nie ma 100X albo skali 100 V/dz.

## Krok 2 — Identyfikacja przewodów (silnik zgaszony)

**Wykonany 30.11.2026** — wyniki i wnioski: [`wynik-pomiaru-wzbudzajacego.md`](wynik-pomiaru-wzbudzajacego.md).

Na złączach między silnikiem a sterownikiem zapłonu zapisz **kolory** i zmierz rezystancje (złącze rozłączone tylko na czas tego kroku):

| Para | Rezystancja | Kolory |
|---|---|---|
| Uzwojenie wzbudzające (2 przewody statora do sterownika) | …… Ω | …… |
| Pick-up (osobna wtyczka) | …… Ω | …… |
| Każdy z przewodów powyżej względem masy silnika | …… (zwarty / izolowany) | — |
| **Przycisk kill:** przewód kill względem masy — przycisk puszczony / wciśnięty (dodane 1.11.2026, O-015) | …… / …… Ω | …… |
| **Uzwojenie pierwotne cewki zapłonowej** — rezystancja; **indukcyjność miernikiem LCR, jeśli dostępny** (dodane 9.11.2026, O-003, Z22). **30.11.2026: brak LCR — indukcyjność z okresu oscylacji rozładowania na prototypie z dławikiem (Z22)** | …… Ω / …… µH | …… |
| **Cewka przekaźnika rozrusznika** — rezystancja; indukcyjność miernikiem LCR, jeśli dostępny (dodane 11.11.2026, O-029, Z25). **Korekta 30.11.2026:** pomiar „w obie strony” nie wykrywa diody równoległej — cewka kilku Ω bocznikuje ją przy prądzie stałym; diodę sprawdza krok 5c | …… Ω, …… mH | …… |
| **Przycisk start** — liczba przewodów, stan przy puszczonym i wciśniętym, czy przekaźnik jest przełączany po stronie masy (dodane 30.11.2026) | …… | …… |

Ostatni wiersz rozstrzyga, czy uzwojenie wzbudzające i pick-up są pływające, czy mają jeden koniec na masie. Potrzebne do projektu wejść ECU.

Złącza z powrotem połączyć.

## Ustawienia wspólne (wersja 30.11.2026, po pierwszej sesji)

| Ustawienie | Wartość | Dlaczego |
|---|---|---|
| Pamięć | **100 k** | CSV 4 kanałów ma kilka MB (przy 1 M ~50 MB); rozdzielczość z zapasem — przy 2 ms/dz próbka co 0,2 µs, a 1° przy 7000 obr/min to 24 µs |
| Akwizycja | **Peak Detect** przy 50 ms/dz i dłuższych (punkty `4_1`, `4_2`, `4_1b`, `6a`, `6b`); zwykła przy 10 ms/dz i krótszych | Przy 100 k i 50 ms/dz próbka co 5 µs — impuls na cewce (kilkadziesiąt µs) może zniknąć między próbkami |
| Sprzężenie wyzwalania | **DC** | Próg bezwzględny; przy zakłóceniach od iskry — **HF Reject**, nie AC |
| Ograniczenie pasma | 20 MHz na wszystkich kanałach, jeśli dostępne | Zakłócenia od iskry |
| Pomiar | częstotliwość CH3 | **Obroty = częstotliwość × 60** (dwusuw, iskra co obrót): 25 Hz = 1500, 50 Hz = 3000, 83 Hz = 5000, 117 Hz = 7000 obr/min |
| Zapis | Save Wave: źródło **pamięć** (Memory), CSV; Save Image: PNG, ta sama nazwa | Bez pendrive'a — **pamięć wewnętrzna oscyloskopu**, przeniesienie później (pendrive albo Web Control po LAN); przy braku miejsca format BIN |

**Przy wciśniętym kill fabryczne CDI zwiera do masy uzwojenie wzbudzające i pick-up (sesja 30.11.2026, CH4 na zielonym) — z wciśniętym kill nie ma czego mierzyć.** Wszystkie zapisy przy puszczonym kill.

## Krok 3 — Podłączenie (silnik zgaszony)

| Kanał | Sonda | Punkt | Skala | Sprzężenie |
|---|---|---|---|---|
| CH1 | P4100, 100X | **czerwono-biały** (wzbudzające) | 50 V/dz | DC, offset 0 |
| CH2 | P4100, 100X | **czarno-czerwony** (wzbudzające) | 50 V/dz | DC, offset 0 |
| CH3 | P4100, 100X | zacisk uzwojenia pierwotnego cewki (przewód od sterownika) | 100 V/dz | DC, offset 0 |
| CH4 | **standardowa, przełącznik ×10**, kanał 10X | **zielony** (pick-up) — patrz uwaga niżej | wg punktu | DC, offset 0 |
| MATH | — | CH1 − CH2 | 50 V/dz | — |

**CH4 nigdy na uzwojenia ani cewki** — sonda 300 V CAT II, tylko pick-up i akumulator. Pick-up VR rośnie z obrotami do kilkudziesięciu–~100 V: skala CH4 wg tabeli kroku 4; przed każdym zapisem sprawdzić, że szczyty nie są ucięte i przebieg zajmuje ≥ 2 działki.

**Kontakt igieł** (silnik zgaszony, multimetr Ω po metalu igieł): CH1 ↔ CH2 — kilka–kilkanaście Ω; CH4 ↔ drugi przewód pick-upu — ~90 Ω; CH3 ↔ masa — ułamek oma. OL = igła w uszczelce.

**Otwarte:** czy fabryczne CDI łączy któryś koniec pick-upu ze swoją masą — zapis `4_3b` na drugim przewodzie to rozstrzyga.

## Krok 4 — Punkty pomiarowe

**Wyzwalanie:** CH3, tryb Normal, poziom **+50 V**, zbocze „oba” albo narastające. **Polaryzacja impulsu na cewce nieznana** — w CDI tyrystor zwiera naładowany kondensator do masy, więc zacisk cewki zwykle najpierw spada; jeśli nic się nie łapie: zbocze opadające, **−50 V**. Szybka diagnoza: silnik na wolnych obrotach, tryb Auto, 10 ms/dz — w którą stronę idzie impuls. Punkt wyzwolenia na środku.

| Nazwa | Stan | Czas/dz | CH4 | Tryb |
|---|---|---|---|---|
| `4_1_kopniecie` | kopnięcie | 50 ms | 2 V/dz | Single, Peak Detect |
| `4_2_kopniecie` | drugie kopnięcie | 50 ms | 2 V/dz | Single, Peak Detect |
| `4_1b_rozrusznik` | rozruch przyciskiem start | 50 ms | 2 V/dz | Single, Peak Detect |
| `4_3_jalowy` | wolne obroty, rozgrzany | 10 ms | 5 V/dz | Normal → Stop |
| `4_3b_jalowy_czerwony` | zgasić, CH4 na **czerwony** przewód pick-upu, wolne obroty; potem z powrotem na zielony | 10 ms | 5 V/dz | Normal → Stop |
| `4_4_3000` | ~3000 obr/min (50 Hz) | 5 ms | 10 V/dz | Normal → Stop |
| `4_5_5000` | ~5000 obr/min (83 Hz) | 5 ms | 20 V/dz | Normal → Stop |
| `4_6_7000` | ~7000 obr/min (117 Hz), krótko | 2 ms | 20–50 V/dz | Normal → Stop |
| `4_7_max` | najwyższe bezpieczne na luzie, krótko; zapisać częstotliwość | 2 ms | 20–50 V/dz | Normal → Stop |

Podstawy czasu dobrane tak, żeby na ekranie były **co najmniej dwa pełne obroty** (pierwotne 2 ms/dz przy 5000 i 1 ms/dz przy maksymalnych dawały mniej). Kopnięcie na ciepłym silniku jest pełnowartościowe — liczy się prędkość obrotu, nie temperatura. Jeśli wysokie napięcie wychodzi poza ekran — zwiększyć V/dz i powtórzyć zapis.

## Krok 5 — Instalacja ładowania (dodane 18.10.2026, obwiednia napięciowa)

**5a. Napięcie i tętnienia na akumulatorze.** Silnik zgaszony: końcówka CH4 z pick-upu na **plus akumulatora**, krokodylek zostaje na śrubie masy. CH4: DC, 1 V/dz, offset −13 V. Wyzwalanie z CH3 jak w kroku 4. Zapisy `5a_<jalowy|3000|5000|7000>_<off|on>` (światła), Normal → Stop, 5 ms/dz — razem 8.

**5b. Napięcie jałowe uzwojenia ładującego — najgorszy przypadek awarii regulatora.** Silnik zgaszony: **odpiąć złącze regulatora od statora**. CH1 na **żółty**, CH2 na **biały** (strona statora), MATH = CH1 − CH2; odsłonięte styki zabezpieczyć. **Napięcie może przekroczyć 100 V.** Zapisy `5b_jalowy`, `5b_5000`, `5b_max`, krótko — motocykl na samym akumulatorze. Potem złącze regulatora z powrotem.

**5c. Dioda w cewce przekaźnika rozrusznika (dodane 30.11.2026, Z25).** Silnik zgaszony. Multimetr DC: z dwóch przewodów przycisku start (szaro-czarny, biało-pomarańczowy) ten, który przy puszczonym przycisku ma ~12 V względem masy, to dolny koniec cewki. CH3 na niego, 50 V/dz. Wyzwalanie: CH3, zbocze narastające, **+6 V** (z diodą napięcie nie przekroczy ~13 V), Single, 1 ms/dz. **Kill wciśnięty** (zwiera tylko obwody CDI, obwodu przekaźnika nie dotyka — rozrusznik zakręci, silnik nie odpali), krótkie naciśnięcie startu i puszczenie — zapis `5c_1`, `5c_2`. **Napięcie może przekroczyć kilkaset woltów.** Wynik: z diodą równoległą napięcie zatrzymuje się ~0,7 V ponad akumulatorem; bez diody — wysoka szpilka. Ten sam zapis daje czas puszczania przekaźnika.

## Krok 6 — Obrót wsteczny i liczba obrotów na kopnięcie (dodane 1.11.2026, O-009, ECU-IGN-019)

**Wyzwalanie:** CH4 (pick-up), DC, zbocze „oba” albo narastające, poziom 0,3 V (przy zakłóceniach 0,5–1 V albo HF Reject), tryb Single, Peak Detect. CH4 1 V/dz. Punkt wyzwolenia na 10–20 % szerokości ekranu od lewej. Jeśli CH4 nic nie łapie — sprawdzić w trybie Roll (200 ms/dz), czy pick-up jest widoczny, a w ostateczności wyzwalać z CH1 albo CH2 (zbocze „oba”, 10 V).

**6a. Cofnięcie wału.** Kill puszczony. 100 ms/dz. **Wolne, niepełne kopnięcie**: wał przechodzi przez wypust, nie pokonuje sprężania i **cofa się przez wypust**. Zapisy `6a_1` … `6a_5`. Interesuje mnie: kształt pick-upu przy cofnięciu wobec obrotu do przodu (CH4), **znak i faza napięcia wzbudzającego (MATH) w chwili każdego zbocza pick-upu — przy obrocie w przód i przy cofnięciu** (kandydat na wykrywanie kierunku, firmware C.1.12), czy uzwojenie wzbudzające ładuje wtedy kondensator (MATH) i **czy fabryczne CDI daje iskrę przy cofnięciu** (CH3). Zwykła technika kopania, buty — jak przy normalnym odpalaniu.

**6b. Obroty na kopnięcie.** **Kill nie nadaje się** — fabryczne CDI zwiera wtedy pick-up i wzbudzające (30.11.2026). Zamiast tego **zapasowa świeca**: fajka zdjęta ze świecy w silniku i założona na zapasową, korpus zapasowej świecy **pewnie połączony z masą silnika** przewodem albo krokodylkiem (bez masy wysokie napięcie szuka drogi przez izolację cewki albo CDI), świeca z dala od gaźnika i paliwa. Świeca w głowicy zostaje — sprężanie prawdziwe, silnik nie odpali. 200 ms/dz, jedno pełne, energiczne kopnięcie — zliczę przejścia wypustu. Zapisy `6b_1` … `6b_3`. Kopnięcie, przy którym silnik nie odpalił, z kroku 4 też się liczy.

## Krok 7 — Zbocze elektryczne VR z enkoderem (dodane 11.11.2026, odtworzone 25.11.2026; O-005, O-006, ECU-IGN-037) — po zbudowaniu prototypu toru VR

**Sprzęt dodatkowy:** enkoder optyczny ≥ 1000 imp/obr sprzęgnięty z wałem, indeks enkodera ustawiony w GMP czujnikiem zegarowym; prototyp toru wejściowego VR z MAX9926.

**Kanały:** CH1 — enkoder (impulsy), CH2 — indeks (GMP), CH3 — pick-up analogowo, CH4 — wyjście MAX9926. Pomiar przy obracaniu wału ręcznie (krawędzie mechaniczne), rozrusznikiem i — jeśli mocowanie enkodera pozwoli — na pracującym silniku w zakresie obrotów.

**Wynik:** kąt zbocza MAX9926 względem GMP (θ_el) i elektryczna długość wypustu, każde w funkcji obrotów. Dokładność wymagana: θ_el ±0,15°, długość ±0,1°.

## Co z tego wyliczę

| Wielkość | Z czego | Do czego |
|---|---|---|
| Amplituda wzbudzającego w funkcji obrotów, szczególnie przy kopnięciu | MATH | Napięcie kondensatora, dobór elementów bloku CDI, Z14 |
| Okno kątowe ładowania kondensatora względem pick-upu | MATH vs CH4 | Czy nasza mapa wyprzedzenia mieści się w oknie, w którym kondensator jest naładowany |
| Kąt iskry względem pick-upu w funkcji obrotów | CH3 vs CH4 | **Fabryczna krzywa wyprzedzenia** — punkt startowy naszej mapy |
| Kształt i biegunowość sygnału pick-upu | CH4 | Weryfikacja ustawień MAX9926, O-005 |
| Kształt impulsu na pierwotnym cewki | CH3 | Napięcie i czas impulsu — wymagania dla tyrystora |
| **Najwyższe napięcie kondensatora fabrycznego CDI w funkcji obrotów** | CH3, szczyt impulsu | **Próg ogranicznika ładowania** (ECU-IGN-034) |
| Ograniczenie prądu ładowania: szczyt napięcia uzwojenia / jego rezystancja | MATH + krok 2 | Narastanie napięcia na tyrystorze (Z23) |
| Indukcyjność obwodu rozładowania | Prototyp: okres oscylacji rozładowania przy znanym kondensatorze, pierwszy prototyp z dławikiem (decyzja Pawła 30.11.2026) | Narastanie prądu tyrystora (Z22); dławik albo mostek |
| Cewka przekaźnika rozrusznika | Krok 2 (rezystancja), krok 5c (dioda, czas puszczania) | Prąd kanału i klucza masy, energia wyłączenia, Zener (ECU-PWR-013, Z25) |
| Napięcie i tętnienia akumulatora | Krok 5a | Wymaganie odporności na tętnienia (×2 zmierzonych) |
| Napięcie jałowe uzwojenia ładującego | Krok 5b | Korekta wartości 35 V w SYS-ENV-009, dobór TVS |
| Pick-up przy cofnięciu wobec obrotu do przodu | Krok 6a, CH4 | Czy kierunek da się rozpoznać z sygnału (ECU-IGN-019, O-009) |
| Iskra i ładowanie kondensatora przy cofnięciu | Krok 6a, CH3 i MATH | Czy fabryczne CDI chroni się przed iskrą wsteczną fizyką uzwojenia |
| **Zbocze elektryczne VR θ_el w funkcji obrotów** | Krok 7 | α_max (ECU-IGN-015), błąd statyczny (ECU-IGN-037), O-005 |
| **Elektryczna długość wypustu** | Krok 7 | Estymata prędkości (C.1.4), ECU-IGN-037 |
| Liczba obrotów wału na kopnięcie | Krok 6b | Koszt potwierdzenia kierunku (do jednego obrotu na kopnięcie), kryterium A14 |

**Prześlij:** pliki CSV, zrzuty ekranu, tabelę z kroku 2 i zdjęcie miejsca wpięcia sond.
