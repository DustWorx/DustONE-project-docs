# Przegląd całego schematu — ECU 21.12.2026, HMI 2.01.2027

Co wykazał przegląd 24 arkuszy jako jednej całości (reguły międzyarkuszowe, napięcia, odsprzęganie, pojedyncze usterki, bilans szyn, obsadzenie wariantowe). Uzupełnia przegląd arkuszy przez Pawła (połączenia i logika każdego arkusza, 24/24) i **nie zastępuje** niezależnego przeglądu ludzkiego (O-057 — wykonany 27.12.2026 przez Pawła i kolegę po fachu, bez uwag).

## Metoda

| Narzędzie | Co sprawdza | Wynik 21.12.2026 |
|---|---|---|
| `schemat/kontrola_schematu.py` (z `generuj.py`) | reguły 0–10 w obrębie arkusza: oznaczenia, piny układów, sieroty, kreski, piny procesora, pojemność szyn PMIC, nazwy pinów | OK |
| `scripts/przeglad_schematu.py` | reguły 1–8 na netliście całego schematu (niżej); reguła 8 liczy też rozwarcie jednego z rezystorów równoległych | OK — 3 niezgodności poprawione, uwagi niżej |
| `scripts/bom.py` | każdy element z numerem producenta, zgodność arkusz ↔ BOM, ilości A/B/C | OK — 156 pozycji (po O-076) |
| `scripts/bilans_szyn.py` | prąd szyn PMIC z netlisty (każdy element na szynie ma pozycję), straty PMIC | OK wobec limitów; straty PMIC — p. 8 |
| `scripts/zlacze_bilans.py`, `wejscia_adc.py`, `pomiary_wewn.py`, `blok_cdi.py`, `diody_serwisowe.py`, `usb.py` i pozostałe | obliczenia bloków | wszystkie przechodzą |

## Wyniki

**1. Etykiety międzyarkuszowe — 3 niezgodności, poprawione.**
- Arkusz 2.2: PD11 `TLE9104_EN_REQ → 5.5` — sieć idzie na arkusz 5.2 (bramka 3 U5201, zmiana 9.12.2026 nie przeniesiona na etykietę) → `5.2 [B/C]` (rew. K).
- Arkusz 3.2: `KILL_OK2 → 5.2 · 5.5 · 9.1` — na 5.5 tej sieci nie ma (EN TLE9104 przez bramkę na 5.2) → `5.2 · 9.1` (rew. D).
- Arkusz 3.1: COIL_OUT idzie na arkusz 3.5 (kolektor IGBT w B/C), na 3.1 nie miał etykiety → dodana `COIL_OUT → 3.5 [B/C]` (rew. K).

**2. Połączenia.** 315 sieci, każda ma co najmniej 2 połączenia w całym schemacie.

**3. Odsprzęganie.** Każdy pin zasilania układu scalonego ma kondensator. Jeden przypadek świadomy: VBAT procesora (U2101.6) — kondensatory C1302, C1303 na arkuszu 1.3, C1303 tuż przy pinie 6 (wytyczne PCB). **Poprawka 1.01.2027 (pytanie Pawła):** C6103 przy VIO transceivera był podłączony do VCC 5 V zamiast do masy — zalecenie z AH1014 rozdz. 8.9 dotyczy TJA1051/3 i TJA1042/3, nie TJA1043 (rys. 32). Zmienione na masę (arkusz 6.1 rew. J); reguła uznaje teraz tylko kondensatory do masy.

**4. Napięcia znamionowe.** Kondensatory i rezystory na sieciach o znanym napięciu — bez przekroczeń. Uwagi: C3101/C3102 630 V przy napięciu projektowym 600 V (zapas 5 %; praca ≤ 261 V, pojedyncza usterka ≤ 442 V — 31.12.2026, KEMET F862 2 × 1,2 µF do +110 °C); R3103 (CRCW2010-HP, 400 V ciągłe) widzi do 600 V tylko w impulsie 0,22 µs przy załączeniu tyrystora — karta podaje napięcie impulsu rzędu kV, do sprawdzenia na krzywej „Maximum pulse voltage”.

**5. Piny procesora z dzielnikami do szyn powyżej 3,6 V** (PA3, PC2, PD14, PE15) — napięcia w normalnej pracy i przy zwarciu wiązki do 18 V policzone w `wejscia_adc.py` i `pomiary_wewn.py` (typy FT/TT z DS12288) — OK.

**6. NOWE — pojedyncza usterka: rozwarty dolny rezystor dzielnika ADC.** Piny STM32G474 nie mają diody do VDD (DS12288 tab. 15: dodatnie wstrzykiwanie niedopuszczalne), więc jedyną ochroną jest dzielnik. Gdy dolny rezystor się rozewrze, pin dostaje napięcie źródła przez górny rezystor:

| Sieć | Pin | Typ | Rozwarty | Źródło w normalnej pracy | Granica pinu |
|---|---|---|---|---|---|
| CLT_NTC | PC1 | TT_a | R4203 | 5 V (podciągnięcie NTC) | 4,0 V |
| GEAR_POS | PD8 | TT_a | R4209 | 5 V (MLX90316) | 4,0 V |
| TPS_IN [B/C] | PA4 | TT_a | R4212 | 5 V | 4,0 V |
| IBAT_SENSE [opcja] | PB13 | TT_a | R4218 | 5 V | 4,0 V |
| KILL_LADDER | PE7 | TT_a | R4304 | 5 V | 4,0 V |
| VDD5_SENSE | PD14 | TT_a | R4407 | 5,45 V | 4,0 V |
| LAMP_FB | PA3 | TT_a | R5304 | 5 V (podciągnięcie w lampie; zwarcie do +B to osobna usterka) | 4,0 V |
| VBAT_SENSE | PE15 | FT_a | R4405 | 16 V (akumulator, w czasie pomiaru) | 5,5 V |

Pomiary kondensatora i uzwojenia WN (PC0, PC4) mają dwa dolne rezystory równolegle — tam usterka jest nieszkodliwa i to jest wzór rozwiązania.

**Decyzja Pawła 21.12.2026 (O-076): drugi dolny rezystor.** Wdrożone: 2 × 20,0 kΩ na wszystkich 8 dzielnikach (4.2 rew. C, 4.3 rew. D, 4.4 rew. B, 5.3 rew. B; +8 rezystorów). Rozwarcie jednego (`wejscia_adc.py` p. 5, reguła 8 z netlisty): PC1, PD8, PA4, PB13, PE7, PA3 ≤ 1,7 V; PD14 ≤ 3,64 V (≤ 4,0 V; ponad warunki pracy 3,30 V tylko przy VDD na progu UV); PE15 ≤ 2,4 V przy 16 V. Zostaje błąd odczytu × 1,33–1,85 — wykrywalność per kanał do specyfikacji diagnostyki firmware.

**7. Obsadzenie wariantowe.** Sieci wspólne dla A/B/C z elementami tylko w części wariantów sprawdzone z `produkt.md` 3.3 — zgodne (EXC_CHG_EN: R3121 w A, R3415 w B/C; IGN_FIRE_CAP: R3251 / R3417; CAP_V_SENSE: R3305 / R3510; KILL_EN1: R3117 / U3401, U5501; EN_IGN i IGN_GATE_CMD: U3242 / U3401, U3402; COIL_OUT: kondensator CDI / IGBT). Dioda HV z łańcuchem obsadzana tylko w A (węzeł CAP_HV istnieje tylko w A).

**8. NOWE — bilans szyn PMIC z netlisty** (`scripts/bilans_szyn.py`, najgorzej: rezystory z drugim końcem na 0 V, CAN w stanie dominującym, kill w STOP):

| Szyna | A | B / C | Limit TPS65381A-Q1 |
|---|---|---|---|
| VDD3_3 | ≤ 214 mA | ≤ 215 mA | 300 mA |
| VDD5 | ≤ 119 mA | ≤ 140 mA | 300 mA |
| VSOUT1 | ≤ 19 mA | ≤ 39 mA | 100 mA; cieplnie ≤ 50 mA przy 16 V |
| VDD6 (bezpośrednio) | 0 | ≤ 21 mA | 1,3 A |
| **Straty PMIC + przetwornicy** | **≤ 1,5 W** | **≤ 1,8 W** | złącze ≤ 121 °C z płytą Al (`scripts/blok_cdi.py` p. 7) |

Limity szyn mają zapas. **23.12.2026 — maksima z kart zamiast przydziałów (Z62):** procesor 119 mA, pamięć 50 mA. Straty PMIC są 3× wyższe niż dawny szacunek, więc bilans cieplny obudowy przeliczony (`produkt.md` 9.2): ECU 4,5 W, płyta Al ≤ 7 K/W (od 31.12.2026 po zmianie bloku CDI: 5,5 W i ≤ 6 K/W), F1101 z dala od źródeł ciepła.

**9. Lista materiałowa.** Każdy element ma numer producenta (`wynik/ECU-BOM.csv`); numer na arkuszu zgodny z BOM, oznaczenia zgodne z netlistą (23.12.2026). Etap BOM zamknięty 23.12.2026 (O-063).

**10. NOWE — numery katalogowe, które nie istnieją (sprawdzone 21.12.2026 u DigiKey/RS/Mouser, przed importem).** Seria Panasonic ERA-V (ERA-3V, ERA-6V) koduje wartość zawsze czterema cyframi: ERA-3VEB473V, -103V, -562V i ERA-6VEB222V nie istnieją → **ERA-3VEB4702V, -1002V, -5601V, ERA-6VEB2201V** (arkusze 4.2, 4.4, 5.3). 31,2 kΩ (R3206, R3226 — próg H okien kill, arkusz 3.2) to wartość E192, której ERA-3A nie produkuje (ERA-3AEB3122V nie występuje) → **Vishay TNPW060331K2BEEA** — ta sama wartość, 0,1 %, 25 ppm/K, AEC-Q200; progi bez zmian.

## HMI — przegląd 1.01.2027, powtórzony 2.01.2027 z arkuszem H9

Arkusze H1–H9 sprawdzone razem tym samym skryptem (`scripts/przeglad_schematu.py hmi`): 178 elementów, 167 sieci, **bez błędów**. Skrypt przeszedł próby celowym błędem: zła etykieta, brak etykiety i za wysokie napięcie na kondensatorze są wykrywane.

- **Etykiety i sieci:** każda sieć wychodząca z arkusza ma drugą stronę; żadna nie ma jednego połączenia.
- **Zasilanie układów:** każdy pin zasilania ma kondensator do masy.
- **Napięcia:** kondensatory na 12 V mają 50 V wobec najwyżej 36 V; rezystory w granicach swoich serii.
- **Piny procesora z napięciem z szyny 5 V:** BL_FAULT_N (PD10) i V5_SENSE (PA9) — oba znoszą 5 V, także przy pękniętym dolnym rezystorze dzielnika.
- **Szyna 3,15 V:** razem 53,6 µF i od 2.01.2027 jeszcze 22 µF wzmacniacza za opornikiem 3,3 Ω. Ładuje się przy starcie prądem 0,39 A, z poborem 0,65 A wobec ograniczenia 1,3 A (`scripts/hmi_wejscie.py` p. 2). Karta MCP16331 wymaga co najmniej 20 µF i nie podaje górnej granicy — zachowanie przy skoku prądu zmierzyć na prototypie.
- **Złącze:** styki J801 zgodne z J8101 w ECU (`scripts/hmi_zlacze.py` p. 1).

## Co zostaje otwarte

| Pozycja | Co | Kto |
|---|---|---|
| O-057 | Niezależny przegląd ludzki toru energii, odcięcia i synchronizacji | Paweł i kolega po fachu — wykonany 27.12.2026 |
| O-076 | Rozwarty dolny rezystor — wdrożone (p. 6), arkusze sprawdzone 23.12.2026; diagnostyka rozwarcia w firmware | Claude → Paweł |
| Z61 | DC-bias kondensatorów — policzone 23.12.2026 (`scripts/dc_bias.py`), wymagania spełnione; zostaje pomiar C3244 i C1215 | prototyp |
| Z62 | Maksima poboru — wpisane 23.12.2026, bilans cieplny przeliczony; zostaje pomiar prądów szyn | prototyp |
| O-077 | ESD wejść z wiązki — poprawione 23.12.2026 (TVS na kole i wejściach analogowych); arkusze 4.2 F i 4.3 H sprawdzone; zostaje próba ±8 kV | prototyp |
