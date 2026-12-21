# Schemat ECU — arkusze PDF do przerysowania

Paweł przerysowuje arkusze w Autodesk i projektuje PCB. Claude przygotowuje arkusze, netlistę i kontrolę (ustalenie 27.11.2026).

## Zasada: rysunek jest źródłem netlisty

Każdy arkusz to skrypt w `ecu/`. Rysując element, skrypt zapisuje, do jakiej sieci należy każdy jego pin. Dwie różne sieci w jednym punkcie rysunku zatrzymują generowanie. Z tego samego zapisu powstają:

| Plik | Do czego |
|---|---|
| `wynik/ECU-schemat.pdf` | Arkusze A3 do przerysowania (od 29.11.2026 każdy arkusz: strona rysunku z uwagami, strony elementów ze źródłami wartości, strony listy połączeń — tabele dzielone na strony): rysunek, tabela elementów ze źródłem każdej wartości, uwagi do PCB, lista decyzji ⚠. **Po każdym arkuszu strona „lista połączeń pin po pinie”**: z czym, przez co, dlaczego (źródło) i kolumna ✓ do odhaczania — sprawdzenie poprawności z kartą i zgodności przerysowania (decyzja Pawła 28.11.2026) |
| `wynik/ECU-netlista.csv` | Netlista (arkusz; sieć; element; pin) — porównanie ze schematem w Autodesk po eksporcie netlisty |

**Jeden plik PDF dla całego ECU** (decyzja Pawła 28.11.2026): strona 1 — spis arkuszy z rewizją i statusem („sprawdzony” / „do przeglądu”), potem kolejno arkusze, każdy ze stroną listy połączeń. Rewizję, datę i status ustawia każdy arkusz (`REW`, `DATA`, `STATUS`); zmiana arkusza = nowa rewizja i status „do przeglądu”.

Uruchomienie: `python3 schemat/generuj.py`. Wymaga `schemdraw` (biblioteka MIT, instalowana z repozytorium autora na GitHub) i matplotlib.

## Kontrola (`kontrola_schematu.py`, przy każdym generowaniu)

1. Każdy pin każdego układu podłączony albo jawnie NC.
2. Każdy element z tabeli narysowany i odwrotnie.
3. Sieć z jednym połączeniem musi wychodzić z arkusza albo być szyną zasilania.
4. Odwołania do pinów procesora (np. „PD1 (83)”) zgodne z tabelą `produkt.md` 3.1.
5. Elementy ⚠ i decyzje wypisane jako pozycje otwarte.
6. Łączna pojemność nominalna na VDD5, VDD3_3 (1–5 µF) i VSOUT1 (0,5–10 µF) ze wszystkich arkuszy — karta TPS65381A-Q1 4.5.
7. Oznaczenia jednoznaczne w całym schemacie i zgodne z numerem arkusza.

Test negatywny kontroli: zła para pin/numer MCU, pin bez połączenia, element-sierota, sieć z jednym połączeniem, dwie sieci w jednym punkcie — wszystkie wykryte (27.11.2026).

## Oznaczenia

- **✓** — wartość ze źródła (wymaganie, `produkt.md`, karta katalogowa).
- **⚠** — wartość jeszcze niepotwierdzona w karcie producenta albo czekająca na decyzję Pawła. **Wartości potwierdza Claude z kartami** (dokument, rewizja, tabela/rozdział w kolumnie „źródło”); Paweł sprawdza poprawność schematu, nie karty (decyzja 28.11.2026). Arkusz z ⚠ nie idzie do przeglądu.
- Etykieta sieci wychodzącej: nazwa sieci → arkusz docelowy (i pin procesora z numerem wyprowadzenia).
- Numery katalogowe elementów biernych i zabezpieczeń — w Fazie 4 (O-063); do tego czasu „do doboru” albo „np. … — numer w O-063” z kryterium doboru.
- **Wyprowadzenia elementów biegunowych** (od arkusza 1.3): diody A/K, ogniwa +/−; na liście połączeń jako np. D1301.A. Arkusze 1.1, 1.2, 6.1 — numery 1/2 (bez zmian).
- **Układ na dwóch arkuszach** (od 29.11.2026): część systemowa procesora U2101 na 2.1, część I/O na 2.2 (`a.kontynuacje`); kontrola zwalnia kontynuację z numeracji, a każdy pin I/O musi być na dokładnie jednym arkuszu (`schemat/dane/stm32g474vet_io.csv`).
- **Oznaczenia: litera + numer arkusza + dwie cyfry** (arkusz 1.1 → R1101, C1102; arkusz 6.1 → U6101) — jednoznaczne w całym schemacie; sprawdza kontrola (od 28.11.2026).

## Arkusze ECU

| Sekcja | Arkusz | Zawartość | Stan |
**Zakres przeglądu Pawła (od 3.12.2026, jego deklaracja):** połączenia i logika schematu. Wartości rezystorów i kondensatorów dobiera i potwierdza z kartami Claude; ich niezależna weryfikacja przez drugiego inżyniera — O-057, przed PCB.

|---|---|---|---|
| 1 Zasilanie | 1.1 | Wejście 12 V: TVS, dioda, PTC, filtr RC | **rew. F — sprawdzony przez Pawła 2.12.2026** (TVS SMCJ33CA → SMCJ22CA po korekcie SYS-ENV-009) (`scripts/ochrona_wejscia.py`); rew. G 8.12.2026 — tylko opis F1101 (obudowa z tworzywa z płytą Al, Z54) |
| | 1.2 | PMIC TPS65381A-Q1: VDD6, VDD5, 3,3 V, VSOUT1, nadzór, IGN | **rew. D 20.12.2026 — tylko etykieta, do przeglądu:** ENDRV → 9.1 (bufor diody serwisowej); **rew. C — sprawdzony przez Pawła 13.12.2026:** C1215 2,2 → 1,5 µF (decyzja Pawła — limit 5 µF szyny VDD3_3 po arkuszu 7.1); **rew. B — sprawdzony przez Pawła 29.11.2026** |
| | 1.3 | Domena podtrzymywana: ogniwo CR2032 w gnieździe, dioda, VBAT procesora (decyzja Pawła 29.11.2026, `scripts/podtrzymanie.py`) | **rew. A — sprawdzony przez Pawła 29.11.2026** |
| 2 Procesor | 2.1 | STM32G474VET3: zasilanie, odsprzęganie, VREF+, zegary, SWD, BOOT0, NRST | **rew. B — sprawdzony przez Pawła 6.12.2026** (rew. B: opis etykiety PMIC_NRES → 3.4) (szyna 3,3 V ≤ 5 µF, SWD Cortex 10-pin — decyzje Pawła 29.11.2026) |
| | 2.2 | STM32G474VET3: przydział pinów (etykiety sieci) | **rew. J 20.12.2026 — tylko uwagi, do przeglądu:** arkusze 8.1 i 9.1 narysowane, opis PB4 (EXC_LAD_EN), R9116 na PA9; **rew. I — sprawdzony przez Pawła 13.12.2026:** tylko opisy — pamięć S25FL128L, KP464 od MVP-A; **rew. H — sprawdzony przez Pawła 12.12.2026:** PC13 = USB_DET (decyzja Pawła); **rew. G — sprawdzony przez Pawła 8.12.2026**; **rew. F — sprawdzony przez Pawła 6.12.2026** (rew. F: role PB4, PB7, PC0, PC8 w B/C) (pomiary wewnętrzne na arkuszu 4.4); rew. G 7.12.2026 — tylko opis: PROFET_PUMP → 5.2 |
| 3 Zapłon | 3.1 | AC-CDI: ładowanie (BYG23M, S3M), kondensator 1 µF + miejsce, tyrystor TN3050H z RC, ogranicznik (TN3050H + 2 × TPSMB130A-VR), klucz kill MOSFET IPBE65R145CFD7A z zezwoleniem procesora, masa zapłonu (NT3101) | **rew. H 20.12.2026 — tylko opis J3101, sprawdzony przez Pawła 20.12.2026:** wtyk 19418-0005 i styki 19420-0010 na przewód 18–22 AWG (decyzja Pawła 20.12.2026), status gniazda i narzędzia; **rew. G 19.12.2026 — tylko opis J3101:** typ Molex MX150L 19427-0032 (600 V), ECU-IGN-027 — znamionowe ≥ 500 V, probiercze ≥ 1 kV AC; połączenia bez zmian; **rew. E — sprawdzony przez Pawła 8.12.2026**; **rew. C — sprawdzony przez Pawła 5.12.2026** (połączenia; wartości — O-057; `scripts/blok_cdi.py`); **rew. D — sprawdzony przez Pawła 6.12.2026** (opisy B/C: COIL_OUT → 3.5, EXC_LAD_EN → 3.4); **rew. E 8.12.2026 — tylko opisy, do przeglądu:** obwiednia uniwersalna (prąd uzwojenia ≤ 3,5 A — ECU-IGN-042, cewka WN ≥ 3 µH — Z55, C3102 = opcja 2 µF, płyta Al — Z54) |
| | 3.2 | Okna kill obu ścieżek (TLV1822-Q1, LM2903B-Q1), bramki AND (KILL_OK2 × ENDRV × impuls), impuls bramki tyrystora (ECU-IGN-005) | **rew. B — sprawdzony przez Pawła 3.12.2026** (połączenia; rew. B: odsprzęganie przy nóżkach, uwaga o VDD3_3; `scripts/kill_progi.py`, `scripts/bramka_tyrystora.py`); **rew. C — sprawdzony przez Pawła 6.12.2026** (etykieta EN_IGN → 3.4, opisy obsadzenia B/C) |
| | 3.3 | Pomiary WN: dzielniki 1 : 501 samoograniczające (KOA HV73V2B), filtr τ 4,7 µs → PC0 (kondensator) i PC4 (uzwojenie, kierunek obrotu) | **rew. A sprawdzony przez Pawła 4.12.2026; rew. B 5.12.2026 — tylko opisy** (wartości B/C: faza alternatora) (`scripts/pomiary_wn.py`) |
| | 3.4 | [B/C] TCI — zezwolenia i limit: bramki AHCT (EN_IGN × KILL_EN1 × polecenie; PB4 × NRES × zezwolenia), TLV1822-Q1: limit czasu ładowania 8,7–11,4 ms (RC 105 k / 100 nF C0G, zatrzaśnięty) i opóźnienie ponownego uzbrojenia silnego wyłączenia, blokada Q3401 | **rew. A — sprawdzony przez Pawła 6.12.2026** (`scripts/tci.py`) |
| | 3.5 | [B/C] TCI — stopień mocy: IGBT STGB25N40LZAG, LVC na stałe odniesione do akumulatora (MMBTA92Q, BZX84-C20-Q do VBAT_IN), sterowanie z VDD6 (BC807-40-Q, BAT54-Q), silne ściągnięcie Q3505, ograniczenie prądu BC847B-Q / 68 mΩ z ograniczeniem mocy (BZX84-C22-Q), prąd → PC0 | **rew. A — sprawdzony przez Pawła 6.12.2026** (`scripts/tci.py`) |
| 4 Wejścia | 4.1 | VR: MAX9926 (oba kanały, przeciwna polaryzacja) — A, B i C; Hall jako opcja na pinie VR+; wybór zworką lutowaną | **rew. C 20.12.2026 — sprawdzony przez Pawła 20.12.2026:** Hall na tym samym pinie co VR+ (decyzja Pawła 20.12.2026), rozdział obsadzeniem (wariant Hall: R4101 nieobsadzony), C4110 usunięty; **rew. A sprawdzony przez Pawła 3.12.2026; rew. B 4.12.2026 — tylko opisy** (Hall jako opcja, B/C z czujnikiem VR) (`scripts/wejscie_vr.py`) |
| | 4.2 | Wejścia analogowe z wiązki: NTC cieczy i powietrza, bieg (MLX90316), TPS (wszystkie warianty), ciśnienie [B/C], prąd akumulatora [opcja] — dzielniki 47 k / 10 k (O-073) | **rew. B — sprawdzony przez Pawła 8.12.2026**; **rew. B 8.12.2026 — do przeglądu:** jeden R_PU dla wszystkich motocykli (ciecz 2,2 kΩ, powietrze 5,6 kΩ), R4210/R4213/R4216 nieobsadzone; rew. A sprawdzona 5.12.2026 (`scripts/wejscia_adc.py`, `scripts/wejscia_ntc.py`) |
| | 4.4 | Pomiary wewnętrzne: akumulator (klucz BSS84AK + BSS138AK-Q, 115 k / 10 k), VDD5 (10 k / 10 k), VSOUT1 (47 k / 10 k), NTC na płytce (NTCGS163JF103FT8), rezystor kodu wariantu | **rew. A — sprawdzony przez Pawła 6.12.2026** (`scripts/pomiary_wewn.py`) |
| | 4.3 | Cyfrowe: kill switch (NO, R_pull 470 Ω, dzielnik ADC), START i koło przez przesuwniki BSS138AK-Q, faza wałka [4T] | **rew. C 20.12.2026 — tylko opisy, sprawdzony przez Pawła 20.12.2026:** powrót masy przycisków wspólny z masą HMI (pin 21, decyzja Pawła 20.12.2026; przesunięcie ≤ 0,25 V w oknie kill — `scripts/kill_okno.py`); **rew. B — sprawdzony przez Pawła 8.12.2026**; **rew. A — sprawdzony przez Pawła 3.12.2026** (połączenia; `scripts/kill_okno.py`); rew. B 8.12.2026 — wejście START z przewodu START_SW (decyzja Pawła) |
| 5 Wyjścia | 5.1 | PROFET ×4 (BTS7008-2EPA): 8 kanałów OUT1–OUT8 z funkcją wybieraną w aplikacji (OUT3 rozrusznik, OUT5 pompa — stałe), obwody IS, dioda gasząca na każdym wyjściu z powrotem przez klucz Q5101 (odcięcie przy odwrotnym akumulatorze), VS z VBAT_IN (`scripts/profet.py`) | **rew. C 21.12.2026 — tylko uwaga, do przeglądu:** „progi diagnostyki do zatwierdzenia” zastąpione odwołaniem do firmware.md C.3 (decyzja Pawła 8.12.2026); **rew. A — sprawdzony przez Pawła 8.12.2026**; dioda PNE20030EP-Q, Q5101 i D5101 zatwierdzone przez Pawła; rew. B 8.12.2026 — tylko zamknięta decyzja (progi IS w firmware.md C.3) |
| | 5.2 | Blokady sprzętowe wyjść stałych: rozrusznik (PROFET: STARTER_CMD × KILL_OK2 × ENDRV; klucz masy Q5202: START_SW × KILL_EN1 × STARTER_CMD, gaszenie cewki dioda + TVS 24 V) i pompa (PROFET_PUMP × ENDRV); przycisk START na osobnym przewodzie START_SW (`scripts/rozrusznik.py`) | **rew. A — sprawdzony przez Pawła 8.12.2026**; **rew. A — do przeglądu połączeń** (8.12.2026): U5201, U5202, Q5202, D5204 zatwierdzone przez Pawła 8.12.2026; Z53; **rew. B — sprawdzony przez Pawła 12.12.2026:** bramka 3 U5201 → EN TLE9104 [B/C], R5213; **rew. C — sprawdzony przez Pawła 12.12.2026:** tylko opisy — USB nie budzi ECU |
| | 5.3 | Wyjście PWM lampy LED i odczyt linii: BSS138AK-Q (otwarty dren), 1 kΩ szeregowo (bierna ochrona zwarciowa), PESD1IVN24-A, odczyt 47 k / 10 k na PA3 (`scripts/lampa_pwm.py`) | **rew. A — sprawdzony przez Pawła 8.12.2026**: D5301, progi DTC-OUT-07 i interfejs lampy zatwierdzone (HighBeam A1: R1 = 10 kΩ) |
| | 5.4 | Przełącznik zasilania HMI: P-MOSFET BUK6M61-60P z gałęzi VBAT_IN, domyślnie załączony (R5401 2,2 MΩ do masy, Zener 15 V), wyłączanie z PB1 przez PUMD3, PTC MF-SM050/60-2 (`scripts/hmi_zasilanie.py`) | **rew. B 20.12.2026 — tylko opis, sprawdzony przez Pawła 20.12.2026:** masa HMI wspólnym pinem z powrotem przycisków; **rew. A — sprawdzony przez Pawła 8.12.2026**: Q5401 i U5401 zatwierdzone; Z56 |
| | 5.5 | [B/C] Wtryskiwacze: TLE9104SH — EN z bramki 3 U5201 przez dzielnik 10 k / 15 k, RESN = KILL_EN1, IN1/IN2 z HRTIM ze ściąganiem 4,7 kΩ, kanały 3–4 nieużywane, 22 nF na wyjściach (`scripts/wtrysk.py`) | **rew. A — sprawdzony przez Pawła 12.12.2026**; Z57 |
| 6 Komunikacja | 6.1 | CAN TJA1043, wybudzanie, INH | **rew. G 20.12.2026 — tylko etykieta, do przeglądu:** CAN_RXD → 9.1 (wydłużenie impulsu diody CAN); **rew. F — sprawdzony przez Pawła 12.12.2026:** tylko opisy — USB nie budzi ECU, WAKE_SW tylko z przycisku START; **rew. E — sprawdzony przez Pawła 8.12.2026**; **rew. D — sprawdzony przez Pawła 28.11.2026**; rew. E 8.12.2026 — tylko opisy (przycisk START przez D5202 z arkusza 5.2) (rew. D: tylko nowe oznaczenia): wartości potwierdzone z kartami (TJA1043 Rev. 7.0, AH1014 Rev. 1.4, TPS65381A-Q1 SLVSDJ1A); numery katalogowe w O-063 |
| | 6.2 | USB z izolacją galwaniczną: gniazdo USB-C (Rd 5,1 kΩ), ESD USBLC6-2SC6Y, izolator ISOUSB211-Q1, V1OK → PC13 (USB_DET); USB nie budzi ECU (`scripts/usb.py`) | **rew. A — sprawdzony przez Pawła 12.12.2026:** decyzje Pawła 12.12.2026 (izolacja na płytce, ISOUSB211-Q1, USBLC6-2SC6Y, obecność kabla na PC13, bez budzenia z USB); 16 elementów; Z58 |
| 7 Pamięć, czujniki | 7.1 | Pamięć logów S25FL128L (SPI1), akcelerometr AIS2IH i czujnik ciśnienia KP464 (SPI2) (`scripts/pamiec_czujniki.py`) | **rew. A — sprawdzony przez Pawła 13.12.2026:** pamięć S25FL128LAGMFM010 zatwierdzona przez Pawła 13.12.2026 (zamiast W25Q128JV), KP464XTMA1; pole R7102 (0 Ω) + nieobsadzony C7105 10 µF przy AIS2IH (propozycja Pawła); 10 elementów; Z59 |
| 8 Złącze | 8.1 | Złącze wiązki J8101: TE AMPSEAL 35 (1-776163-1), styki złocone — 34 obwody + 1 zapas (decyzja Pawła 20.12.2026); zapłon J3101 na 3.1 (`scripts/zlacze_bilans.py`) | **rew. B 20.12.2026 — sprawdzony przez Pawła 20.12.2026** (rew. A z Molex MX150 unieważniona) |
| 9 Serwis | 9.1 | Diody serwisowe (12): szyny 3V3/5V/VSEN, USB, CAN (wydłużenie impulsu RXD: BSS84AK + RC 100 nF / 220 kΩ + BSS138AK-Q), bufory ENDRV, KILL1, KILL2 (BSS138AK-Q, bramka 1 MΩ), STAN/BŁĄD/ZAPŁON z procesora, WN (4 × 390 kΩ do GND_ZAP, BAS16-Q antyrównolegle) (ECU-DIA-006, `produkt.md` 3.5, `scripts/diody_serwisowe.py`) | **rew. A 21.12.2026 — do przeglądu**; diody LED ROHM SML-D15xWT86C i SMLD12BN1WT86C zatwierdzone przez Pawła 21.12.2026 |

HMI — osobny zestaw arkuszy po ECU.
