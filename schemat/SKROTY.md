# Skróty i nazwy na schematach ECU i HMI „Dust ONE”

Słownik do czytania arkuszy (`schemat/wynik/ECU-schemat.pdf`, `HMI-schemat.pdf`) i netlist (`ECU-netlista.csv`, `HMI-netlista.csv`).
**Zasada języka (decyzja Pawła 21.12.2026):** nazwy sieci, nazwy pinów układów i złączy oraz oznaczenia na sitodruku są po angielsku; opisy, uwagi i tabele — po polsku.
Tabele sieci (rozdz. 6 — ECU, 7 — HMI) generuje `scripts/skroty.py`; `scripts/kontrola.py` sprawdza, że obejmuje każdą sieć z netlisty.

## 1. Oznaczenia elementów

Litera typu + numer arkusza bez kropki + dwie cyfry: **R9105** = rezystor nr 05 na arkuszu 9.1. W HMI (arkusze H1–H8) tak samo, bez litery H: **R102** = rezystor nr 02 na arkuszu H1.

| Litera | Element |
|---|---|
| R | rezystor |
| RT | termistor (NTC na płytce) |
| C | kondensator |
| L | dławik |
| FB | koralik ferrytowy (ferrite bead) |
| D | dioda — prostownicza, Schottky'ego, Zenera, TVS, LED |
| Q | tranzystor — MOSFET, bipolarny, IGBT, tyrystor |
| U | układ scalony (także para tranzystorów w jednej obudowie, np. PUMD3) |
| J | złącze (J8101 wiązka, J3101 zapłon, J6201 USB, J2101 SWD) |
| Y | rezonator kwarcowy |
| F | bezpiecznik albo PTC |
| BT | ogniwo (CR2032) i jego gniazdo |
| NT | zwora sieci (net tie) — miedziane połączenie dwóch mas w jednym punkcie (NT3101: GND_IGN z GND) |

Dopiski przy wartości: **DNP** — nie obsadzać (miejsce na opcję), **[A]**, **[B/C]** — tylko w danym wariancie, **[4T]** — tylko silniki czterosuwowe, **[opcja]** — obsadzane na życzenie.

## 2. Budowa nazw sieci

Nazwa = **funkcja_szczegół**. Najczęstsze człony:

| Człon | Znaczenie |
|---|---|
| `_IN` | wejście — przewód z wiązki albo sygnał do procesora (zależnie od sieci, patrz tabela) |
| `_OUT` | wyjście do wiązki |
| `_W` | **wire** — przewód z wiązki przed filtrem i dzielnikiem (np. `TPS_W`) |
| `_SENSE` | napięcie mierzone, za dzielnikiem, do ADC |
| `_FB` | **feedback** — odczyt zwrotny stanu do procesora |
| `_CMD` | **command** — polecenie z procesora |
| `_EN`, `_EN_REQ` | **enable** — zezwolenie; **request** — żądanie zezwolenia z procesora |
| `_N` | sygnał aktywny stanem niskim (np. `CAN_STB_N`) albo minus obciążenia (`RLY_N`) |
| `_G`, `_B`, `_D`, `_A`, `_K` | bramka, baza, dren, anoda, katoda elementu w tym torze |
| `_PU` | **pull-up** — węzeł podciągnięcia |
| `_D1…_D4` | węzły dzielnika (divider) |
| `_M`, `_N` przy VR | środek pary rezystorów / węzeł przy układzie |
| `1`, `2` na końcu | numer kanału albo ścieżki (np. `KILL_EN1` — ścieżka 1 kill) |

Najważniejsze skróty funkcji:

| Skrót | Rozwinięcie | Znaczenie |
|---|---|---|
| EXC | exciter | uzwojenie wzbudzające statora (energia CDI) |
| CAP | capacitor | kondensator zapłonowy CDI |
| COIL | ignition coil | cewka zapłonowa |
| IGN | ignition | zapłon |
| HV | high voltage | wysokie napięcie (strefa WN) |
| CHG | charge | ładowanie kondensatora |
| LIM | limiter | ogranicznik napięcia kondensatora |
| KILL | kill switch | wyłącznik zapłonu na kierownicy i dwie ścieżki odcięcia |
| ENDRV | enable drive | sprzętowe zezwolenie PMIC dla stopni wykonawczych |
| VR | variable reluctance | czujnik indukcyjny położenia wału (pick-up) |
| CRANK, CAM | crankshaft, camshaft | wał korbowy, wałek rozrządu [4T] |
| TCI | transistor coil ignition | zapłon tranzystorowy [B/C] |
| LVC | (voltage) limit to battery | ograniczenie napięcia kolektora IGBT do napięcia akumulatora + Zener [B/C] |
| INJ | injector | wtryskiwacz [B/C] |
| PROFET | — | inteligentny klucz górny Infineon BTS7008-2EPA (OUT1–OUT8) |
| DEN, DSEL, IS | diagnosis enable, diagnosis select, current sense | sterowanie i wyjście diagnostyczne PROFET |
| CLT, IAT | coolant temperature, intake air temperature | temperatura cieczy, powietrza (NTC w wiązce) |
| TPS | throttle position sensor | położenie przepustnicy |
| IBAT | battery current | prąd akumulatora [opcja] |
| VSOUT1 | voltage sensor output 1 | zasilanie czujników 5 V z PMIC |
| VBAT | battery voltage | napięcie akumulatora |
| PMIC | power management IC | TPS65381A-Q1 — zasilanie, watchdog, nadzór szyn |
| HMI | human-machine interface | wyświetlacz na kierownicy |
| KEY | low-side key | klucz masy przekaźnika rozrusznika |
| FW | freewheel | dioda gasząca i jej powrót (wyjścia PROFET) |
| VG | gate voltage | zasilanie bramki klucza kill Q3103 |
| STR | stretch | wydłużenie impulsu (dioda CAN) |

## 3. Piny złączy

**J8101 — złącze wiązki (TE AMPSEAL 35)**

| Pin | Nazwa | Znaczenie |
|---|---|---|
| 1, 13 | B+ | plus akumulatora (dwa styki) |
| 2–5, 14–17 | OUT1…OUT8 | wyjścia PROFET (funkcja wybierana w aplikacji) |
| 6 | RELAY − | minus cewki przekaźnika rozrusznika (klucz masy) |
| 7, 18 | INJ1 −, INJ2 − | minus wtryskiwacza 1, 2 [B/C] |
| 8 | LAMP PWM | wyjście PWM jasności lampy LED |
| 9, 20 | CAN H, CAN L | magistrala CAN do HMI |
| 10 | +12 V HMI | zasilanie HMI |
| 11 | KILL | przycisk kill |
| 12 | VR+ / HALL | czujnik wału: VR+ albo wyjście czujnika Halla [opcja] |
| 19 | SPARE | zapas (zaślepka 770678-1) |
| 21 | GND HMI/SW | masa HMI i powrót przycisków (switches) |
| 22 | START | przycisk START |
| 23 | VR− | czujnik wału VR− |
| 24, 25 | GND PWR | masa mocy |
| 26 | WHEEL | kontaktron prędkości koła |
| 27 | CAM | czujnik fazy wałka [4T] |
| 28 | TPS | czujnik położenia przepustnicy |
| 29 | PRESS | czujnik ciśnienia [B/C] |
| 30 | IBAT | czujnik prądu akumulatora [opcja] |
| 31 | NTC CLT | NTC temperatury cieczy |
| 32 | NTC IAT | NTC temperatury powietrza [B/C] |
| 33 | GEAR | czujnik biegu |
| 34 | +5 V SENS | zasilanie czujników (VSOUT1) |
| 35 | GND SENS | masa czujników |

**J3101 — złącze zapłonu (Molex MX150L 2 × 2)**

| Pin | Nazwa | Znaczenie |
|---|---|---|
| 1 | EXC | uzwojenie wzbudzające — koniec „gorący” (czerwono-biały w Becie) |
| 2 | EXC− | uzwojenie wzbudzające — koniec do masy zapłonu (czarno-czerwony) |
| 3 | COIL | wyjście na uzwojenie pierwotne cewki |
| 4 | COIL GND | masa cewki zapłonowej |

**J6201 — USB-C:** CC1, CC2 — linie konfiguracji (Rd 5,1 kΩ), D+, D−, VBUS, GND, SHIELD — obudowa gniazda.
**J2101 — SWD (Cortex Debug 10-pin):** VTref — napięcie odniesienia debuggera, SWDIO, SWCLK, SWO, nRESET, GNDDet.

## 4. Oznaczenia diod serwisowych (sitodruk, arkusz 9.1)

| Dioda | Rozwinięcie | Świeci, gdy |
|---|---|---|
| 3V3 | 3.3 V rail | jest szyna 3,3 V |
| 5V | 5 V rail | jest szyna 5 V |
| VSEN | sensor supply | jest zasilanie czujników VSOUT1 |
| USB | USB VBUS | jest napięcie z kabla USB |
| CAN | CAN activity | jest ruch na CAN (świeci ciągle = magistrala zablokowana) |
| ENDRV | enable drive | PMIC zezwala na stopnie wykonawcze |
| KILL1, KILL2 | kill path 1, 2 | ścieżka kill 1 / 2 w stanie RUN |
| RUN | firmware running | program pracuje — wzór migania pokazuje stan (`firmware.md` E.1) |
| ERR | error | aktywna usterka K1–K4 (ciągle K4, miga K1–K3) |
| IGN | ignition | procesor wysyła impulsy bramki tyrystora |
| HV | high voltage | kondensator zapłonowy naładowany; napis „OFF ≠ NO VOLTAGE” — zgaszona nie oznacza braku napięcia |

## 5. Inne skróty w opisach arkuszy

| Skrót | Znaczenie |
|---|---|
| ADC, TT_a, FT_a | przetwornik A/C; typ pinu STM32 — tolerujący 3,3 V / 5 V z funkcją analogową |
| HRTIM | timer wysokiej rozdzielczości STM32 (zapłon, wtrysk) |
| SPI, CS, MISO, MOSI, SCK | magistrala szeregowa i jej linie |
| SWD | Serial Wire Debug — programowanie i debug |
| UCPD | kontroler USB-C w STM32 (piny PA9/PA10 — „dead battery”) |
| LSE, HSE | zegar 32,768 kHz (RTC) i główny 8 MHz |
| RTC | zegar czasu rzeczywistego |
| TVS | dioda tłumiąca przepięcia |
| PTC | bezpiecznik polimerowy samoresetujący |
| ESD | wyładowania elektrostatyczne |
| AEC-Q100/Q101/Q102/Q200 | kwalifikacja motoryzacyjna układów / dyskretnych / LED / biernych |
| NO | przycisk normalnie otwarty |
| RUN, STOP | stan kill switcha: praca / wyłączenie zapłonu |
| K0–K4 | klasy usterek (`firmware.md` B.1) |
| DTC | kod usterki |
| WN | wysokie napięcie (strefa WN na płytce) |
| O-nnn, Z-nn | pozycja rejestru otwartego, założenie (`otwarte.md`) |

## 6. Sieci

<!-- SIECI-START -->
Sieci w schemacie: **322** (tabela generowana przez `scripts/skroty.py` z arkuszy; kolumna „Znaczenie” — opis z listy połączeń arkusza albo z rozwinięć w skrypcie).

| Sieć | Rozwinięcie | Znaczenie | Arkusze |
|---|---|---|---|
| `GND` | GrouND | Masa płytki. | 1.1, 1.2, 1.3, 2.1, 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4, 5.5, 6.1, 6.2, 7.1, 8.1, 9.1 |
| `ACC_CS` | ACCelerometer Chip Select | Wybór akcelerometru AIS2IH (U7102) na SPI2, z PD7. | 2.2, 7.1 |
| `ACC_INT` | ACCelerometer INTerrupt | Przerwanie INT1 akcelerometru do PE0. | 2.2, 7.1 |
| `ACC_VDD` | ACCelerometer VDD | Zasilanie AIS2IH za R7102 (0 Ω domyślnie, opcja filtra 100 Ω + C7105) — kontrola liczy ją do VDD3_3, C7105 jako opcję. | 7.1 |
| `BKP_CELL` | BacKuP CELL | Plus ogniwa CR2032 domeny podtrzymywanej (RTC) — tylko do anody D1301. | 1.3 |
| `BKP_D` | BacKuP Diode | Węzeł między diodą D1301 a rezystorem domeny podtrzymywanej. | 1.3 |
| `CAM_D` | CAMshaft Drain | Dren przesuwnika Q4320 za rezystorem 1 kΩ [4T]. | 4.3 |
| `CAM_IN` | CAMshaft INput | Przewód czujnika fazy wałka rozrządu z wiązki [4T]. | 4.3, 8.1 |
| `CAM_PU` | CAMshaft Pull-Up | Węzeł podciągnięcia wejścia wałka [4T]. | 4.3 |
| `CAM_SIG` | CAMshaft SIGnal | Sygnał fazy wałka do PD4 [4T]. | 2.2, 4.3 |
| `CAM_SIG_G` | CAMshaft SIGnal Gate | Bramka tranzystora przesuwnika Q4320 [4T]. | 4.3 |
| `CANH` | CAN High | CAN H — para skręcona z CAN L (pin 20, sąsiedni) do HMI. | 6.1, 8.1 |
| `CANL` | CAN Low | CAN L — para skręcona z CAN H (pin 9). | 6.1, 8.1 |
| `CAN_EN` | CAN ENable | Wejście EN transceivera TJA1043 (wybór trybu) z PE2. | 2.2, 6.1 |
| `CAN_ERR_N` | CAN ERRor, Negated | Wyjście ERR_N TJA1043 (aktywne niskim: błąd albo źródło wybudzenia) do PC9. | 2.2, 6.1 |
| `CAN_INH` | CAN INHibit | Wyjście INH TJA1043 — po wybudzeniu z CAN włącza PMIC (przez R6102 → INH_IGN). | 6.1 |
| `CAN_LED_A` | CAN LED Anode | Anoda D9105. | 9.1 |
| `CAN_LED_D` | CAN LED Drain | Dren Q9102 — katoda D9105. | 9.1 |
| `CAN_LED_G` | CAN LED Gate | Bramka Q9101. | 9.1 |
| `CAN_LED_P` | CAN LED P-MOSFET drain | Dren Q9101 — przed R9106. | 9.1 |
| `CAN_RXD` | CAN Receive Data | RXD TJA1043 (arkusz 6.1) do PD0 — tylko bramka Q9101 przez 10 kΩ. | 2.2, 6.1, 9.1 |
| `CAN_STB_N` | CAN STandBy, Negated | Wejście STB_N TJA1043 (aktywne niskim — tryb czuwania) z PD3. | 2.2, 6.1 |
| `CAN_STR` | CAN STRetch | Węzeł wydłużenia impulsu (C9101, R9107, bramka Q9102). | 9.1 |
| `CAN_TERM` | CAN TERMination | Środek terminacji dzielonej 2 × 60 Ω — pin SPLIT TJA1043. | 6.1 |
| `CAN_TXD` | CAN Transmit Data | Dane nadawane z PD1 do TJA1043. | 2.2, 6.1 |
| `CAN_VBAT` | CAN VBAT | Zasilanie BAT transceivera TJA1043 z VBAT_PROT przez filtr 1 kΩ / 10 nF — czuwa także w uśpieniu. | 6.1 |
| `CAN_WAKE` | CAN WAKE | Wejście lokalnego wybudzenia WAKE TJA1043 (przycisk START). | 6.1 |
| `CAP_HV` | CAPacitor, High Voltage | Kondensator zapłonowy — wprost anoda tyrystora (bez dławika, 3.12.2026); | 3.1, 3.3, 9.1 |
| `CAP_V_SENSE` | CAPacitor Voltage SENSE | Napięcie kondensatora / 501 → PC0 (ADC1_IN6). | 2.2, 3.3, 3.5 |
| `CAP_V_SENSE_D1` | CAP Voltage SENSE, Divider node 1 | Węzeł łańcucha rezystorów WN dzielnika pomiarowego. | 3.3 |
| `CAP_V_SENSE_D2` | CAP Voltage SENSE, Divider node 2 | Węzeł łańcucha rezystorów WN dzielnika pomiarowego. | 3.3 |
| `CAP_V_SENSE_D3` | CAP Voltage SENSE, Divider node 3 | Węzeł łańcucha rezystorów WN dzielnika pomiarowego. | 3.3 |
| `CAP_V_SENSE_D4` | CAP Voltage SENSE, Divider node 4 | Węzeł łańcucha rezystorów WN dzielnika pomiarowego. | 3.3 |
| `CHG_B` | CHarGe enable — transistor Base | Baza Q3107. | 3.1 |
| `CLAMP_K` | CLAMP, Kathode (cathode) | Między D5203 a D5204. | 5.2 |
| `CLT_IN` | CooLant Temperature INput | Przewód czujnika temperatury cieczy (NTC do masy czujników). | 4.2, 8.1 |
| `CLT_NTC` | CooLant Temperature NTC | Napięcie NTC cieczy do ADC PC1. | 2.2, 4.2 |
| `COIL_OUT` | COIL OUTput | Druga okładka kondensatora → uzwojenie pierwotne cewki; | 3.1, 3.5 |
| `COUT1` | Comparator OUTput 1 | Wyjście kanału 1 MAX9926 przed zworką R4106. | 4.1 |
| `CRANK_SIG` | CRANKshaft SIGnal | Sygnał wału do PC6: kanał 1 VR albo Hall [opcja]. | 2.2, 4.1 |
| `CRANK_SIG2` | CRANKshaft SIGnal, channel 2 | Sygnał wału do PB5: kanał 2 VR. | 2.2, 4.1 |
| `DAMP_1` | DAMPer, middle of resistor pair | Tłumik: między rezystorami. | 3.1 |
| `DAMP_2` | DAMPer, resistor to capacitor | Tłumik: rezystor → C3111. | 3.1 |
| `ENDRV` | ENable DRiVe | Sprzętowe zezwolenie z PMIC (watchdog, nadzór szyn) — bramka AND zapłonu, PROFET rozrusznika, odczyt PE5, dioda ENDRV. | 1.2, 2.2, 3.2, 5.2, 9.1 |
| `ENDRV_G` | ENDRV LED buffer Gate | Bramka Q9103. | 9.1 |
| `ENDRV_LA` | ENDRV LED Anode | Anoda D9106. | 9.1 |
| `ENDRV_LD` | ENDRV LED Drain | Dren Q9103. | 9.1 |
| `EN_IGN` | ENable IGNition | Zezwolenie zapłonu = KILL_OK2 × ENDRV. | 3.2, 3.4 |
| `EXC_CHG_EN` | EXCiter CHarGe ENable | PB4: wysoki = uzwojenie puszczone, niski = procesor zwiera uzwojenie (ładowanie do 250 V, zapas ogranicznika). | 2.2, 3.1, 3.4 |
| `EXC_HOT` | EXCiter, HOT end, after series diode | Uzwojenie za diodą D3102 — ładowanie dodatnim półokresem; | 3.1 |
| `EXC_IN` | EXCiter winding INput, before series diode | Przewód uzwojenia wzbudzającego, czerwono-biały: przed diodą D3102 — tłumik i pomiar napięcia (arkusz 3.3). | 3.1, 3.3 |
| `EXC_V_SENSE` | EXCiter Voltage SENSE | VDDA/3 + napięcie uzwojenia / 751 → PC4 (ADC2_IN5). | 2.2, 3.3 |
| `EXC_V_SENSE_D1` | EXC Voltage SENSE, Divider node 1 | Węzeł łańcucha rezystorów WN dzielnika pomiarowego. | 3.3 |
| `EXC_V_SENSE_D2` | EXC Voltage SENSE, Divider node 2 | Węzeł łańcucha rezystorów WN dzielnika pomiarowego. | 3.3 |
| `EXC_V_SENSE_D3` | EXC Voltage SENSE, Divider node 3 | Węzeł łańcucha rezystorów WN dzielnika pomiarowego. | 3.3 |
| `EXC_V_SENSE_D4` | EXC Voltage SENSE, Divider node 4 | Węzeł łańcucha rezystorów WN dzielnika pomiarowego. | 3.3 |
| `FW_G` | FreeWheel switch Gate | Bramka Q5101: VBAT_IN przez R5101, Zener D5101. | 5.1 |
| `GATE_C` | thyristor GATE, after Coupling capacitor | Po kondensatorze sprzęgającym. | 3.2 |
| `GATE_LOGIC` | thyristor GATE pulse, LOGIC | Wyjście bramki AND U3242 (polecenie × zezwolenia). | 3.2 |
| `GATE_P` | thyristor GATE Pulse | Kolektor Q3241 — impuls przed sprzężeniem. | 3.2 |
| `GATE_PB` | thyristor GATE Pulse Buffer | Kolektor Q3242. | 3.2 |
| `GATE_PBB` | thyristor GATE Pulse Buffer Base | Baza Q3241. | 3.2 |
| `GATE_QB` | thyristor GATE, Q3242 Base | Baza Q3242. | 3.2 |
| `GEAR_IN` | GEAR position INput | Wyjście czujnika biegu MLX90316 (0,5–4,5 V stosunkowo do VSOUT1). | 4.2, 8.1 |
| `GEAR_POS` | GEAR POSition | Napięcie czujnika biegu do ADC PD8. | 2.2, 4.2 |
| `GND_FW` | GrouND, FreeWheel | Wspólny powrót diod gaszących — do masy przez Q5101. | 5.1 |
| `GND_IGN` | GrouND, IGNition | Masa zapłonu: czarno-czerwony, masa cewki (J3101.4), katody tyrystorów i D3107, źródło Q3103; | 3.1, 3.5, 9.1 |
| `GND_USB` | GrouND, USB (laptop side) | Masa strony laptopa — odizolowana od GND (bariera U6202). | 6.2, 9.1 |
| `HALL_B` | HALL buffer transistor Base | Baza Q4110. | 4.1 |
| `HALL_OC` | HALL Open Collector | Kolektor Q4110 przed zworką R4113. | 4.1 |
| `HALL_PU` | HALL Pull-Up | Między rezystorem a diodą podciągnięcia. | 4.1 |
| `HMI_G` | HMI power switch Gate | Bramka Q5401. | 5.4 |
| `HMI_OFF_N` | HMI OFF, Negated | Kolektor NPN — wejście PNP wewnątrz U5401. | 5.4 |
| `HMI_PWR` | HMI PoWeR | Plus zasilania HMI (złącze 8.1, pin 10); | 5.4, 8.1 |
| `HMI_PWR_OFF` | HMI PoWeR OFF | PB1: wysoki = HMI odłączone (SYS-COM-010); | 2.2, 5.4 |
| `HMI_SW` | HMI SWitched supply | Dren Q5401 przed bezpiecznikiem. | 5.4 |
| `IAT_IN` | Intake Air Temperature INput | Przewód czujnika temperatury powietrza (NTC do masy czujników) [B/C]. | 4.2, 8.1 |
| `IAT_NTC` | Intake Air Temperature NTC | Napięcie NTC powietrza do ADC PE12 [B/C]. | 2.2, 4.2 |
| `IBAT_SENSE` | I (current) BATtery SENSE | Napięcie czujnika prądu akumulatora do ADC PB13 [opcja]. | 2.2, 4.2 |
| `IBAT_W` | I (current) BATtery, Wire | Wyjście czujnika prądu akumulatora [opcja, ECU-AUX-003]. | 4.2, 8.1 |
| `IGN_FIRE_CAP` | IGNition FIRE CAPture | Odczyt rzeczywistego impulsu (PB7, TIM3). | 2.2, 3.2, 3.4 |
| `IGN_GATE` | IGNition thyristor GATE | Impuls bramki z arkusza 3.2 (sprzężenie pojemnościowe, ECU-IGN-005). | 3.1, 3.2 |
| `IGN_GATE_CMD` | IGNition GATE CoMmanD | Impuls z TIM3 (PC8). | 2.2, 3.2, 3.4 |
| `INH_IGN` | INHibit → IGN input | Wejście IGN PMIC za rezystorem R6102 — produkt.md 6.2. | 1.2, 6.1 |
| `INJ1_IN` | INJector 1 INput | Impuls wtrysku 1 z HRTIM (PC7). | 2.2, 5.5 |
| `INJ1_OUT` | INJector 1 OUTput | Minus wtryskiwacza 1 (złącze 8.1); | 5.5, 8.1 |
| `INJ2_IN` | INJector 2 INput | Impuls wtrysku 2 z HRTIM (PA8). | 2.2, 5.5 |
| `INJ2_OUT` | INJector 2 OUTput | Minus wtryskiwacza 2 (złącze 8.1). | 5.5, 8.1 |
| `KEY_DRV` | low-side KEY DRiVe | Wyjście bramki sterującej klucza masy przekaźnika rozrusznika (KEY = klucz masy, low-side switch). | 5.2 |
| `KEY_G` | low-side KEY Gate | Bramka Q5202 — klucz masy przekaźnika rozrusznika. | 5.2 |
| `KEY_N` | low-side KEY enable, Negated | Zanegowane zezwolenie klucza masy. | 5.2 |
| `KILL1_A` | KILL1 LED Anode | Anoda D9107. | 9.1 |
| `KILL1_D` | KILL1 LED buffer Drain | Dren Q9104. | 9.1 |
| `KILL1_G` | KILL1 LED buffer Gate | Bramka Q9104. | 9.1 |
| `KILL2_A` | KILL2 LED Anode | Anoda D9108. | 9.1 |
| `KILL2_D` | KILL2 LED buffer Drain | Dren Q9105. | 9.1 |
| `KILL2_G` | KILL2 LED buffer Gate | Bramka Q9105. | 9.1 |
| `KILL_A1` | KILL comparator A output, path 1 | Wyjście komparatora progu dolnego ścieżki 1. | 3.2 |
| `KILL_A2` | KILL comparator A output, path 2 | Wyjście komparatora progu dolnego ścieżki 2. | 3.2 |
| `KILL_B` | KILL switch transistor Base | Baza Q3106. | 3.1 |
| `KILL_CMP_FB` | KILL CoMParator FeedBack | Odczyt zwrotny ścieżki 2 (PD15). | 2.2, 3.2 |
| `KILL_EN1` | KILL ENable, path 1 | Wyjście ścieżki 1 kill (arkusz 3.2): wysoki = RUN. | 3.1, 3.2, 3.4, 5.2, 5.5, 9.1 |
| `KILL_G` | KILL switch Gate | Bramka Q3103: wysoka (VG_KILL) = zwarcie uzwojenia; | 3.1 |
| `KILL_H1` | KILL High threshold, path 1 | Odniesienie progu górnego. | 3.2 |
| `KILL_H2` | KILL High threshold, path 2 | Odniesienie progu górnego. | 3.2 |
| `KILL_IN` | KILL INput | Węzeł kill switcha po filtrze (arkusz 4.3). | 3.2, 4.3 |
| `KILL_L1` | KILL Low threshold, path 1 | Odniesienie progu dolnego. | 3.2 |
| `KILL_L2` | KILL Low threshold, path 2 | Odniesienie progu dolnego. | 3.2 |
| `KILL_LADDER` | KILL resistor LADDER | Dzielnik 0,175 do ADC (PE7) — rozpoznanie trzech stanów w logu i komunikacie. | 2.2, 4.3 |
| `KILL_MID` | KILL switch, MIDdle node | Między Q3106 a Q3107. | 3.1 |
| `KILL_OK2` | KILL OK, path 2 | Wyjście ścieżki 2: wysoki = RUN (bramka AND, PROFET rozrusznika 5.2, EN TLE9104 5.5, dioda 9.1). | 3.2, 5.2, 9.1 |
| `KILL_PU` | KILL Pull-Up | Między diodą blokującą a R_pull. | 4.3 |
| `KILL_QB1` | KILL inverting transistor (Q) Base, path 1 | Baza tranzystora odwracającego. | 3.2 |
| `KILL_QB2` | KILL inverting transistor (Q) Base, path 2 | Baza tranzystora odwracającego. | 3.2 |
| `KILL_S1` | KILL Scaled input, path 1 | KILL_IN × 0,5. | 3.2 |
| `KILL_S2` | KILL Scaled input, path 2 | KILL_IN × 0,5. | 3.2 |
| `KILL_SW` | KILL SWitch wire | Przewód kill switcha z wiązki: przycisk NO ∥ R_par 470 Ω do powrotu masy z ECU. | 4.3, 8.1 |
| `KP464_CS` | KP464 Chip Select | Wybór czujnika ciśnienia KP464 (U7103) na SPI2, z PF2. | 2.2, 7.1 |
| `LAMP_D` | LAMP transistor Drain | Dren Q5301 — przed rezystorem ochronnym. | 5.3 |
| `LAMP_FB` | LAMP FeedBack | Odczyt zwrotny linii do ADC (PA3, ADC1_IN4, TT_a). | 2.2, 5.3 |
| `LAMP_OUT` | LAMP OUTput | Przewód do wejścia PWM lampy (złącze 8.1); | 5.3, 8.1 |
| `LAMP_PWM` | LAMP PWM | PWM z timera (PA2, TIM5_CH3) — bramka Q5301; | 2.2, 5.3 |
| `LED_3V3_A` | LED 3V3, Anode | Anoda D9101. | 9.1 |
| `LED_5V_A` | LED 5V, Anode | Anoda D9102. | 9.1 |
| `LED_ERR` | LED ERRor | PA15 — dioda ERR (aktywna usterka K1–K4); aktywna stanem niskim. | 2.2, 9.1 |
| `LED_ERR_A` | LED ERR, Anode | Anoda D9110. | 9.1 |
| `LED_HV_1` | LED HV chain, node 1 | Węzeł łańcucha 4 × 390 kΩ diody HV. | 9.1 |
| `LED_HV_2` | LED HV chain, node 2 | Węzeł łańcucha 4 × 390 kΩ diody HV. | 9.1 |
| `LED_HV_3` | LED HV chain, node 3 | Węzeł łańcucha 4 × 390 kΩ diody HV. | 9.1 |
| `LED_HV_A` | LED HV, Anode | Anoda D9112, katoda D9113. | 9.1 |
| `LED_IGN` | LED IGNition | PB10 — dioda IGN (polecenie wyzwalania tyrystora); aktywna stanem wysokim. | 2.2, 9.1 |
| `LED_IGN_A` | LED IGN, Anode | Anoda D9111. | 9.1 |
| `LED_RUN` | LED RUN | PA9 — dioda RUN (stan programu, wzory firmware.md E.1); aktywna stanem wysokim, R9116 do masy. | 2.2, 9.1 |
| `LED_RUN_A` | LED RUN, Anode | Anoda D9109. | 9.1 |
| `LED_USB_A` | LED USB, Anode | Anoda D9104. | 9.1 |
| `LED_VSEN_A` | LED VSEN, Anode | Anoda D9103. | 9.1 |
| `LIM_G` | LIMiter thyristor Gate | Bramka tyrystora ogranicznika. | 3.1 |
| `LIM_T1` | LIMiter TVS node 1 | Między TVS. | 3.1 |
| `LIM_T2` | LIMiter TVS node 2 | TVS → R3107. | 3.1 |
| `MCU_BOOT0` | MCU BOOT0 pin | PB8-BOOT0 — R2101 do masy. | 2.1 |
| `MCU_OSC32_IN` | MCU 32 kHz OSCillator INput | Węzeł kwarcu — krótka ścieżka. | 2.1 |
| `MCU_OSC32_OUT` | MCU 32 kHz OSCillator OUTput | Węzeł kwarcu — krótka ścieżka. | 2.1 |
| `MCU_OSC_IN` | MCU OSCillator INput (HSE) | Węzeł kwarcu — krótka ścieżka. | 2.1 |
| `MCU_OSC_OUT` | MCU OSCillator OUTput (HSE) | Węzeł kwarcu — krótka ścieżka. | 2.1 |
| `MEM_CS` | MEMory Chip Select | Wybór pamięci S25FL128L (U7101), z PD5. | 2.2, 7.1 |
| `MEM_MISO` | MEMory Master In Slave Out | SPI1 — dane z pamięci do PA6. | 2.2, 7.1 |
| `MEM_MOSI` | MEMory Master Out Slave In | SPI1 — dane do pamięci z PA7. | 2.2, 7.1 |
| `MEM_SCK` | MEMory Serial ClocK | SPI1 — zegar z PA5. | 2.2, 7.1 |
| `NC` | Not Connected | Pin celowo niepodłączony. | 1.2, 2.1, 4.1, 5.1, 5.5, 6.2, 7.1, 8.1 |
| `NTC_CDI` | NTC at CDI block | Termistor na płytce przy bloku CDI (Q3102, Q3103, C3101) → ADC PE9. | 2.2, 4.4 |
| `NTC_PWR` | NTC at PoWeR section | Termistor na płytce w sekcji mocy (PROFET-y, stopień TCI [B/C]) → ADC PE11. | 2.2, 4.4 |
| `OUT1` | OUTput 1 | Wyjście kanału 1 (domyślnie postojowe) → złącze główne (8.1). | 5.1, 8.1 |
| `OUT2` | OUTput 2 | Wyjście kanału 2 (domyślnie wentylator) → złącze główne (8.1). | 5.1, 8.1 |
| `OUT3` | OUTput 3 | Wyjście kanału 3 (domyślnie rozrusznik (stały)) → złącze główne (8.1). | 5.1, 5.2, 8.1 |
| `OUT4` | OUTput 4 | Wyjście kanału 4 (domyślnie aux 1) → złącze główne (8.1). | 5.1, 8.1 |
| `OUT5` | OUTput 5 | Wyjście kanału 5 (domyślnie pompa (stały) / aux 3 [A]) → złącze główne (8.1). | 5.1, 8.1 |
| `OUT6` | OUTput 6 | Wyjście kanału 6 (domyślnie aux 2) → złącze główne (8.1). | 5.1, 8.1 |
| `OUT7` | OUTput 7 | Wyjście kanału 7 (domyślnie mijania) → złącze główne (8.1). | 5.1, 8.1 |
| `OUT8` | OUTput 8 | Wyjście kanału 8 (domyślnie drogowe) → złącze główne (8.1). | 5.1, 8.1 |
| `P1_DEN` | PROFET 1, Diagnosis ENable | U5101: DEN po RDEN. | 5.1 |
| `P1_DSEL` | PROFET 1, Diagnosis SELect | U5101: DSEL po RDSEL. | 5.1 |
| `P1_GND` | PROFET 1, GrouND of IC | U5101: Masa układu za RGND. | 5.1 |
| `P1_IN0` | PROFET 1, INput channel 0 | U5101: IN0 po RIN. | 5.1 |
| `P1_IN1` | PROFET 1, INput channel 1 | U5101: IN1 po RIN. | 5.1 |
| `P1_IS` | PROFET 1, current Sense output | U5101: Wyjście prądowe IS. | 5.1 |
| `P1_ISN` | PROFET 1, current Sense measuring Node | U5101: Węzeł pomiaru RA/RB. | 5.1 |
| `P2_DEN` | PROFET 2, Diagnosis ENable | U5102: DEN po RDEN. | 5.1 |
| `P2_DSEL` | PROFET 2, Diagnosis SELect | U5102: DSEL po RDSEL. | 5.1 |
| `P2_GND` | PROFET 2, GrouND of IC | U5102: Masa układu za RGND. | 5.1 |
| `P2_IN0` | PROFET 2, INput channel 0 | U5102: IN0 po RIN. | 5.1 |
| `P2_IN1` | PROFET 2, INput channel 1 | U5102: IN1 po RIN. | 5.1 |
| `P2_IS` | PROFET 2, current Sense output | U5102: Wyjście prądowe IS. | 5.1 |
| `P2_ISN` | PROFET 2, current Sense measuring Node | U5102: Węzeł pomiaru RA/RB. | 5.1 |
| `P3_DEN` | PROFET 3, Diagnosis ENable | U5103: DEN po RDEN. | 5.1 |
| `P3_DSEL` | PROFET 3, Diagnosis SELect | U5103: DSEL po RDSEL. | 5.1 |
| `P3_GND` | PROFET 3, GrouND of IC | U5103: Masa układu za RGND. | 5.1 |
| `P3_IN0` | PROFET 3, INput channel 0 | U5103: IN0 po RIN. | 5.1 |
| `P3_IN1` | PROFET 3, INput channel 1 | U5103: IN1 po RIN. | 5.1 |
| `P3_IS` | PROFET 3, current Sense output | U5103: Wyjście prądowe IS. | 5.1 |
| `P3_ISN` | PROFET 3, current Sense measuring Node | U5103: Węzeł pomiaru RA/RB. | 5.1 |
| `P4_DEN` | PROFET 4, Diagnosis ENable | U5104: DEN po RDEN. | 5.1 |
| `P4_DSEL` | PROFET 4, Diagnosis SELect | U5104: DSEL po RDSEL. | 5.1 |
| `P4_GND` | PROFET 4, GrouND of IC | U5104: Masa układu za RGND. | 5.1 |
| `P4_IN0` | PROFET 4, INput channel 0 | U5104: IN0 po RIN. | 5.1 |
| `P4_IN1` | PROFET 4, INput channel 1 | U5104: IN1 po RIN. | 5.1 |
| `P4_IS` | PROFET 4, current Sense output | U5104: Wyjście prądowe IS. | 5.1 |
| `P4_ISN` | PROFET 4, current Sense measuring Node | U5104: Węzeł pomiaru RA/RB. | 5.1 |
| `PMIC_CP1` | PMIC Charge Pump capacitor 1 | Kondensator pompy ładunku TPS65381A-Q1. | 1.2 |
| `PMIC_CP2` | PMIC Charge Pump capacitor 2 | Kondensator pompy ładunku TPS65381A-Q1. | 1.2 |
| `PMIC_DIAG` | PMIC DIAGnostic output | DIAG_OUT PMIC (multiplekser napięć/sygnałów diagnostycznych) do ADC PD9. | 1.2, 2.2 |
| `PMIC_NCS` | PMIC Not Chip Select | SPI PMIC — wybór układu (aktywny niskim), z PD6. | 1.2, 2.2 |
| `PMIC_NRES` | PMIC Not RESet | Reset procesora z PMIC (arkusz 2.1). | 1.2, 2.1, 3.4 |
| `PMIC_RSTEXT` | PMIC ReSeT EXTension | Kondensator przedłużenia czasu resetu PMIC. | 1.2 |
| `PMIC_SCLK` | PMIC SPI CLocK | SPI3 do PMIC — zegar z PC10. | 1.2, 2.2 |
| `PMIC_SDI` | PMIC Serial Data In | SPI3 — dane do PMIC z PC12. | 1.2, 2.2 |
| `PMIC_SDN6` | PMIC Switch Drain, VDD6 buck | Węzeł przełączający przetwornicy wstępnej VDD6 (dławik). | 1.2 |
| `PMIC_SDO` | PMIC Serial Data Out | SPI3 — dane z PMIC do PC11. | 1.2, 2.2 |
| `PMIC_VCP` | PMIC Voltage, Charge Pump | Pompa ładunku — C1204 do VBATP. | 1.2 |
| `PMIC_VDD6_ESR` | PMIC VDD6 ESR resistor node | Węzeł między R1202 a C1209…C1212 — rezystor ustala ESR wyjścia VDD6 (TPS65381A-Q1 SLVSDJ1A 4.5). | 1.2 |
| `PMIC_WDI` | PMIC WatchDog Input | Wejście ERROR/WDI PMIC (wyzwalanie watchdoga) z PE4. | 1.2, 2.2 |
| `PRESS_IN` | PRESSure INput | Napięcie czujnika ciśnienia do ADC PE8 [B/C]. | 2.2, 4.2 |
| `PRESS_W` | PRESSure, Wire | Wyjście czujnika ciśnienia [B/C, rezerwa O-060]. | 4.2, 8.1 |
| `PROFET1_DEN` | PROFET 1 Diagnosis ENable | DEN układu U5101 (procesor). | 2.2, 5.1 |
| `PROFET1_IS` | PROFET 1 current Sense | Pomiar prądu U5101 → ADC. | 2.2, 5.1 |
| `PROFET2_DEN` | PROFET 2 Diagnosis ENable | DEN układu U5102 (procesor). | 2.2, 5.1 |
| `PROFET2_IS` | PROFET 2 current Sense | Pomiar prądu U5102 → ADC. | 2.2, 5.1 |
| `PROFET3_DEN` | PROFET 3 Diagnosis ENable | DEN układu U5103 (procesor). | 2.2, 5.1 |
| `PROFET3_IS` | PROFET 3 current Sense | Pomiar prądu U5103 → ADC. | 2.2, 5.1 |
| `PROFET4_DEN` | PROFET 4 Diagnosis ENable | DEN układu U5104 (procesor). | 2.2, 5.1 |
| `PROFET4_IS` | PROFET 4 current Sense | Pomiar prądu U5104 → ADC. | 2.2, 5.1 |
| `PROFET_AUX1` | PROFET AUXiliary 1 | Sterowanie OUT4. | 2.2, 5.1 |
| `PROFET_AUX2` | PROFET AUXiliary 2 | Sterowanie OUT6. | 2.2, 5.1 |
| `PROFET_DSEL` | PROFET Diagnosis SELect | Wybór kanału IS, wspólny dla 4 układów (PB0). | 2.2, 5.1 |
| `PROFET_FAN` | PROFET FAN | Sterowanie OUT2. | 2.2, 5.1 |
| `PROFET_HIBEAM` | PROFET HIgh BEAM | Sterowanie OUT8. | 2.2, 5.1 |
| `PROFET_LOWBEAM` | PROFET LOW BEAM | Sterowanie OUT7. | 2.2, 5.1 |
| `PROFET_POSLIGHT` | PROFET POSition LIGHT | Sterowanie OUT1. | 2.2, 5.1 |
| `PROFET_PUMP` | PROFET fuel PUMP | Polecenie pompy (PE10). | 2.2, 5.2 |
| `PUMP_IN` | fuel PUMP channel INput | Sterowanie OUT5. | 5.1, 5.2 |
| `RDIS_1` | R DIScharge chain, node 1 | Łańcuch rozładowujący. | 3.1 |
| `RDIS_2` | R DIScharge chain, node 2 | Łańcuch rozładowujący. | 3.1 |
| `RLY_N` | ReLaY, Negative (coil minus) | Minus cewki przekaźnika rozrusznika. | 5.2, 8.1 |
| `SNUB` | SNUBber | Środek obwodu RC tłumiącego (snubber) na tyrystorze. | 3.1 |
| `SPI2_MISO` | SPI2 Master In Slave Out | SPI2 MISO (wspólna z 7.1); | 2.2, 5.5, 7.1 |
| `SPI2_MOSI` | SPI2 Master Out Slave In | SPI2 MOSI (wspólna z 7.1). | 2.2, 5.5, 7.1 |
| `SPI2_SCK` | SPI2 Serial ClocK | SPI2 SCK (wspólna z 7.1). | 2.2, 5.5, 7.1 |
| `STARTER_CMD` | STARTER CoMmanD | Polecenie rozrusznika z procesora (PD10) — do obu kluczy. | 2.2, 5.2 |
| `STARTER_IN` | STARTER channel INput | Sterowanie OUT3. | 5.1, 5.2 |
| `START_IN` | START button INput | Stan przycisku START do PE3 (aktywny niskim). | 2.2, 4.3 |
| `START_IN_G` | START INput level shifter Gate | Bramka Q4301. | 4.3 |
| `START_N` | START, Negated | Niski = START wciśnięty (z Q5201). | 5.2 |
| `START_PRESSED` | START PRESSED | Wysoki = START wciśnięty (wewnątrz U5202). | 5.2 |
| `START_SW` | START SWitch wire | Przewód przycisku START (arkusz 5.2; | 4.3, 5.2, 8.1 |
| `ST_GATE` | STarter GATE output | Wyjście bramki PROFET rozrusznika przed opóźnieniem. | 5.2 |
| `SWCLK` | Serial Wire CLocK | Zegar SWD (programowanie i debug), PA14. | 2.1 |
| `SWDIO` | Serial Wire Data Input/Output | Dane SWD, PA13. | 2.1 |
| `SWO` | Serial Wire Output | Wyjście śledzenia SWD, PB3. | 2.1 |
| `TCI_DRV` | TCI gate DRiVe | Węzeł przed D3503 — tu ściąga ograniczenie prądu. | 3.5 |
| `TCI_DW` | TCI DWell (charge time) RC | RC limitu czasu ładowania. | 3.4 |
| `TCI_DWD` | TCI DWell Discharge | Węzeł rozładowania C3407. | 3.4 |
| `TCI_DWOK` | TCI DWell OK | Wyjście limitu: wysoki = w limicie. | 3.4 |
| `TCI_E` | TCI IGBT Emitter | Emiter IGBT, górny koniec bocznika. | 3.5 |
| `TCI_ENS` | TCI ENable Sum | EN_IGN × KILL_EN1. | 3.4 |
| `TCI_F1` | TCI power-limit Feedback node 1 | Węzeł ograniczenia mocy (BZX84-C22 + 2 × 22 kΩ z kolektora) — między R3512 i R3513. | 3.5 |
| `TCI_F2` | TCI power-limit Feedback node 2 | Katoda D3504 — ograniczenie mocy do bazy Q3502. | 3.5 |
| `TCI_G` | TCI IGBT Gate | Bramka IGBT. | 3.5 |
| `TCI_GON` | TCI Gate ON | Sterowanie klucza bramki (arkusz 3.5). | 3.4, 3.5 |
| `TCI_H0` | TCI Hard-off enable, stage 0 | NRES × PB4. | 3.4 |
| `TCI_HARD_EN` | TCI HARD-off ENable | PB4 po R3415, ściągany R3416. | 3.4 |
| `TCI_HE` | TCI Hard-off Enable | Zezwolenie silnego wyłączenia przed limitem. | 3.4 |
| `TCI_HED1` | TCI Hard-off Enable Discharge 1 | Węzeł rozładowania C3408. | 3.4 |
| `TCI_HE_D` | TCI Hard-off Enable Delay | RC opóźnienia ponownego uzbrojenia. | 3.4 |
| `TCI_HG` | TCI Hard-off Gate | Sterowanie silnego ściągnięcia bramki (Q3505, arkusz 3.5). | 3.4, 3.5 |
| `TCI_HSEL` | TCI Hard-off SELect | Zezwolenie silnego wyłączenia (natychmiastowe). | 3.4 |
| `TCI_LB` | TCI current-Limit transistor Base | Baza Q3502; ograniczenie mocy przez D3504. | 3.5 |
| `TCI_PB` | TCI PNP gate driver Base | Baza Q3503. | 3.5 |
| `TCI_PBD` | TCI PNP driver Base Drive | Kolektor Q3504. | 3.5 |
| `TCI_PC` | TCI PNP driver Collector | Kolektor Q3503. | 3.5 |
| `TCI_QB` | TCI Q3504 Base | Baza Q3504. | 3.5 |
| `TCI_REF1` | TCI REFerence, channel 1 | Próg kanału 1 z histerezą. | 3.4 |
| `TCI_REF2` | TCI REFerence, channel 2 | Próg kanału 2. | 3.4 |
| `TCI_X` | TCI charge command (eXecute) | Polecenie ładowania po zezwoleniach. | 3.4 |
| `TCI_Z1` | TCI LVC Zener node 1 | LVC (ograniczenie napięcia kolektora do akumulatora + Zener) — między R3503 i R3504. | 3.5 |
| `TCI_Z2` | TCI LVC Zener node 2 | LVC — anoda D3502. | 3.5 |
| `TCI_ZB` | TCI LVC Zener transistor Base | Baza Q3506 — katoda D3501. | 3.5 |
| `TCI_ZE` | TCI LVC Zener transistor Emitter | Emiter Q3506. | 3.5 |
| `TCI_ZR` | TCI LVC Zener Resistor node | Anoda D3501 — R3511. | 3.5 |
| `THRESH_FB` | THRESHold (path 1) FeedBack | Odczyt zwrotny ścieżki 1 (PE6). | 2.2, 3.2 |
| `TLE9104_CS` | TLE9104 Chip Select | CS TLE9104 (PD2). | 2.2, 5.5 |
| `TLE9104_EN` | TLE9104 ENable | EN po dzielniku (≤ 3,1 V). | 5.5 |
| `TLE9104_EN5` | TLE9104 ENable, 5 V logic | [B/C] Zezwolenie TLE9104 (logika 5 V) → dzielnik 10 k / 15 k na arkuszu 5.5. | 5.2, 5.5 |
| `TLE9104_EN_REQ` | TLE9104 ENable REQuest | [B/C] Żądanie zezwolenia TLE9104 z procesora (PD11). | 2.2, 5.2 |
| `TPS_IN` | Throttle Position Sensor INput | Napięcie TPS do ADC PA4. | 2.2, 4.2 |
| `TPS_W` | Throttle Position Sensor, Wire | Wyjście TPS (stosunkowo do VSOUT1); | 4.2, 8.1 |
| `USB_CC1` | USB Configuration Channel 1 | CC1 gniazda USB-C — Rd 5,1 kΩ (tryb urządzenia). | 6.2 |
| `USB_CC2` | USB Configuration Channel 2 | CC2 gniazda USB-C — Rd 5,1 kΩ (tryb urządzenia). | 6.2 |
| `USB_DET` | USB DETect | Obecność kabla USB (V1OK izolatora) do PC13. | 2.2, 6.2 |
| `USB_DM` | USB D Minus (MCU side) | D− po stronie procesora (za izolatorem) do PA11. | 2.2, 6.2 |
| `USB_DP` | USB D Plus (MCU side) | D+ po stronie procesora (za izolatorem) do PA12. | 2.2, 6.2 |
| `USB_UDM` | USB Upstream D Minus (connector side) | D− po stronie gniazda (przed izolatorem). | 6.2 |
| `USB_UDP` | USB Upstream D Plus (connector side) | D+ po stronie gniazda (przed izolatorem). | 6.2 |
| `USB_V1P8V1` | USB isolator 1.8 V, side 1 | Wewnętrzny stabilizator 1,8 V izolatora — strona laptopa (kondensatory). | 6.2 |
| `USB_V1P8V2` | USB isolator 1.8 V, side 2 | Wewnętrzny stabilizator 1,8 V izolatora — strona ECU (kondensatory). | 6.2 |
| `USB_V3P3V1` | USB isolator 3.3 V, side 1 | Wewnętrzny stabilizator 3,3 V izolatora — strona laptopa (kondensatory). | 6.2 |
| `USB_VBUS` | USB VBUS | VBUS kabla (strona laptopa): zasila stronę 1 izolatora i diodę serwisową USB; | 6.2, 9.1 |
| `VARIANT_CODE` | VARIANT CODE | Rezystor kodu wariantu płytki (A/B/C) → ADC PB2. | 2.2, 4.4 |
| `VBAT_D` | VBAT after Diode | Za diodą Schottky'ego: ochrona odwrotnej polaryzacji gałęzi logiki, 0 µA w uśpieniu (decyzja 18.10.2026). | 1.1 |
| `VBAT_F` | VBAT after Fuse (PTC) | Za PTC: ograniczenie prądu przy zwarciu w gałęzi logiki (decyzja Pawła 28.11.2026). | 1.1 |
| `VBAT_IN` | VBAT INput | Wejście akumulatora za złączem: TVS ogranicza impulsy, gałąź mocy bez spadku na diodzie (produkt.md 4.4). | 1.1, 3.5, 4.4, 5.1, 5.4, 8.1 |
| `VBAT_MCU` | VBAT pin of MCU (backup domain) | Zasilanie domeny podtrzymywanej (RTC, LSE, rejestry): 1,55–3,6 V (ST DS12712 Rev 1 tab. | 1.3, 2.1 |
| `VBAT_PROT` | VBAT PROTected | Szyna logiki zasilana stale: R1101 z C1102–C1105 tłumi impulsy (scripts/ochrona_wejscia.py). | 1.1, 1.2, 3.1, 5.2, 6.1 |
| `VBAT_SENSE` | VBAT SENSE | Napięcie akumulatora przez dzielnik do ADC PE15. | 2.2, 4.4 |
| `VBAT_SW` | VBAT SWitched | B+ za kluczem Q4401 — tylko przy VDD3_3. | 4.4 |
| `VBAT_SW_EN` | VBAT SWitch ENable | Bramka Q4402 z VDD3_3. | 4.4 |
| `VBAT_SW_G` | VBAT SWitch Gate | Bramka Q4401. | 4.4 |
| `VBAT_SW_Q` | VBAT SWitch, Q4402 drain | Dren Q4402. | 4.4 |
| `VDD3_3` | VDD 3.3 V | Szyna 3,3 V z PMIC (VDD3/5). | 1.2, 2.1, 3.1, 3.2, 4.1, 4.3, 4.4, 5.5, 6.1, 6.2, 7.1, 9.1 |
| `VDD5` | VDD 5 V | Szyna 5 V z PMIC. | 1.2, 3.1, 3.2, 3.4, 4.1, 4.3, 4.4, 5.2, 5.5, 6.1, 9.1 |
| `VDD5_IGN` | VDD5, IGNition gate pulse reservoir | Zbiornik impulsu bramki za R3250. | 3.2 |
| `VDD5_SENSE` | VDD5 SENSE | VDD5 / 2 do ADC PD14. | 2.2, 4.4 |
| `VDD6` | VDD 6 V | Szyna 6 V przetwornicy wstępnej (5,4–6,6 V) — tylko wewnątrz arkusza: VDD5, VDD3/5, VSIN. | 1.2, 3.5 |
| `VDDA` | VDD Analog | Zasilanie analogowe i VREF+ za koralikiem; | 2.1, 3.3, 4.4 |
| `VG_B` | Gate Voltage switch Base | Baza Q3104. | 3.1 |
| `VG_EN` | Gate Voltage ENable | Baza Q3105 z VDD5. | 3.1 |
| `VG_KILL` | Gate Voltage for KILL switch | VBAT_PROT za Q3104 — tylko przy VDD5. | 3.1 |
| `VG_N` | Gate Voltage switch, NPN collector | Kolektor Q3105. | 3.1 |
| `VR_A` | Variable Reluctance sensor, wire A | Pin 12 złącza: przewód pick-upu VR+ (Beta: zielony; | 4.1, 8.1 |
| `VR_A_M` | VR A, Middle of resistor pair | Środek pary rezystorów. | 4.1 |
| `VR_A_N` | VR A, Node at IC | Węzeł przy układzie: IN1+ i IN2−. | 4.1 |
| `VR_B` | Variable Reluctance sensor, wire B | Przewód pick-upu do złącza; | 4.1, 8.1 |
| `VR_BIAS` | Variable Reluctance interface, BIAS reference | Odniesienie obu kanałów 2,45 V (dzielnik R4114–R4116). | 4.1 |
| `VR_B_M` | VR B, Middle of resistor pair | Środek pary rezystorów. | 4.1 |
| `VR_B_N` | VR B, Node at IC | Węzeł przy układzie: IN1− i IN2+. | 4.1 |
| `VR_THR` | Variable Reluctance interface, THReshold (end of tab) | Próg końca wypustu: 94 mV nad VR_BIAS. | 4.1 |
| `VSOUT1` | Voltage Sensor OUTput 1 | Zasilanie czujników w wiązce z PMIC (5 V, ochrona zwarć). | 1.2, 4.1, 4.2, 4.3, 4.4, 8.1, 9.1 |
| `VSOUT1_SENSE` | VSOUT1 SENSE | Napięcie VSOUT1 przez dzielnik do ADC PC2. | 2.2, 4.4 |
| `WAKE_SW` | WAKE SWitch | Wybudzanie TJA1043 (6.1). | 5.2, 6.1 |
| `WHEEL_D` | WHEEL Drain | Dren przesuwnika Q4310 za rezystorem 1 kΩ. | 4.3 |
| `WHEEL_PU` | WHEEL Pull-Up | Między R4310 a diodą. | 4.3 |
| `WHEEL_SPD` | WHEEL SPeeD | Impulsy koła do PE1 (aktywne niskim). | 2.2, 4.3 |
| `WHEEL_SPD_G` | WHEEL SPeeD level shifter Gate | Bramka Q4310. | 4.3 |
| `WHEEL_SW` | WHEEL (reed) SWitch wire | Przewód kontaktronu koła. | 4.3, 8.1 |
<!-- SIECI-KONIEC -->

## 7. Sieci HMI

<!-- SIECI-HMI-START -->
Sieci w schemacie: **167** (tabela generowana przez `scripts/skroty.py` z arkuszy; kolumna „Znaczenie” — opis z listy połączeń arkusza albo z rozwinięć w skrypcie).

| Sieć | Rozwinięcie | Znaczenie | Arkusze |
|---|---|---|---|
| `GND` | GrouND | Masa płytki HMI. | H1, H2, H3, H4, H5, H6, H7, H8, H9 |
| `AMP_IN_AC` | AMPlifier INput, AC coupled | Między C904 a R904: dźwięk bez stałego napięcia. | H9 |
| `AMP_IN_N` | AMPlifier INput, Negative | Wejście IN− wzmacniacza. | H9 |
| `AMP_IN_P` | AMPlifier INput, Positive | Wejście IN+ wzmacniacza. | H9 |
| `AMP_OUT_N` | AMPlifier OUTput, Negative | Wyjście VO− przed koralikiem FB902. | H9 |
| `AMP_OUT_P` | AMPlifier OUTput, Positive | Wyjście VO+ przed koralikiem FB901. | H9 |
| `AMP_REF` | AMPlifier REFerence | Między C905 a R905: drugie wejście odniesione do masy. | H9 |
| `AUDIO_EN` | AUDIO ENable | Włączanie wzmacniacza głośniczka. | H2, H9 |
| `AUDIO_F1` | AUDIO after Filter stage 1 | Dźwięk za 1. stopniem filtra. | H9 |
| `AUDIO_F2` | AUDIO after Filter stage 2 | Dźwięk za 2. stopniem filtra. | H9 |
| `AUDIO_F3` | AUDIO after Filter stage 3 | Dźwięk za 3. stopniem filtra. | H9 |
| `AUDIO_L` | AUDIO Left | Dźwięk z układu graficznego: szybkie impulsy 0 / 3,15 V, jeden kanał. | H3, H9 |
| `BL_ANODE` | BackLight ANODE | Podświetlenie panelu, plus diod (80 mA). | H4, H5 |
| `BL_COMP` | BackLight COMPensation | Regulacja prądu diod. | H5 |
| `BL_COMP_RC` | BackLight COMPensation, RC node | Między R505 i C505. | H5 |
| `BL_CS` | BackLight Current Sense | Pomiar prądu klucza na R501. | H5 |
| `BL_DRV` | BackLight gate DRiVe | Wyjście sterownika bramki, przed R506. | H5 |
| `BL_FAULT_N` | BackLight FAULT, Negated | Sterownik podświetlenia zgłasza przerwę albo przepięcie. | H2, H5 |
| `BL_FREQ` | BackLight FREQuency | Rezystor taktu 400 kHz. | H5 |
| `BL_GATE` | BackLight GATE | Bramka klucza Q501. | H5 |
| `BL_IVCC` | BackLight Internal VCC | Wewnętrzne 5 V sterownika podświetlenia. | H5 |
| `BL_OVFB` | BackLight OverVoltage FeedBack | Dzielnik ochrony przed przepięciem, próg 1,25 V. | H5 |
| `BL_POL` | BackLight POLarisation | Między D502 i R509: napięcie na start dla wejść pomiarowych. | H5 |
| `BL_PWM` | BackLight Pulse Width Modulation | Jasność ekranu. | H2, H5 |
| `BL_SEC` | BackLight SECondary | Drugie uzwojenie L501, C502 i dioda D501. | H5 |
| `BL_SET` | BackLight SET | Napięcie jasności po filtrze, 0–2,6 V. | H5 |
| `BL_ST` | BackLight STatus | Wyjście usterki sterownika, 0–5 V, przed dzielnikiem. | H5 |
| `BL_SW` | BackLight SWitch node | Węzeł klucza Q501: pierwsze uzwojenie L501 i C502. | H5 |
| `BL_VOUT` | BackLight Voltage OUTput | Wyjście przetwornicy, przed rezystorami pomiaru prądu diod. | H5 |
| `BOOT0` | BOOT mode 0 | Wybór startu; w masie przez R201 = start z pamięci programu. | H2 |
| `BUCK_BOOST` | BUCK converter BOOST capacitor | Podwyższone zasilanie klucza przetwornicy (C104). | H1 |
| `BUCK_FB` | BUCK converter FeedBack | Dzielnik napięcia 3,15 V do pinu VFB (0,8 V). | H1 |
| `BUCK_SW` | BUCK converter SWitch node | Węzeł przełączany przetwornicy 3,15 V. | H1 |
| `CANH` | CAN High | Przewód CAN, styk 3 złącza HMI. | H6, H8 |
| `CANL` | CAN Low | Przewód CAN, styk 4 złącza HMI. | H6, H8 |
| `CAN_EN` | CAN ENable | Tryb pracy transceivera. | H2, H6 |
| `CAN_ERR_N` | CAN ERRor, Negated | Transceiver zgłasza błąd i źródło wybudzenia. | H2, H6 |
| `CAN_RXD` | CAN Receive Data | Odbiór z transceivera TJA1043. | H2, H6 |
| `CAN_STB_N` | CAN STandBy, Negated | Tryb pracy transceivera. | H2, H6 |
| `CAN_TERM` | CAN TERMination | Środek zakończenia magistrali 2 × 60 Ω, pin SPLIT. | H6 |
| `CAN_TXD` | CAN Transmit Data | Nadawanie do transceivera TJA1043. | H2, H6 |
| `CAN_VBAT` | CAN VBAT | Zasilanie czuwania transceivera, za R601. | H6 |
| `CAN_WAKE` | CAN WAKE | Wejście budzenia transceivera, za R602. | H6 |
| `CHASSIS` | CHASSIS | Metalowa obudowa HMI: przez 1 µF i 1 MΩ do masy. | H8 |
| `DBG_RX` | DeBuG Receive | Pole testowe — polecenia do programu. | H2, H8 |
| `DBG_TX` | DeBuG Transmit | Pole testowe — komunikaty z programu. | H2, H8 |
| `EVE_CS_N` | EVE Chip Select, Negated | Wybór układu graficznego BT818Q (EVE = Embedded Video Engine). | H2, H3 |
| `EVE_INT_N` | EVE INTerrupt, Negated | BT818Q zgłasza zdarzenie. | H2, H3 |
| `EVE_IO0` | EVE Input/Output 0 | Dane łącza Quad-SPI. | H2, H3 |
| `EVE_IO1` | EVE Input/Output 1 | Dane łącza Quad-SPI. | H2, H3 |
| `EVE_IO2` | EVE Input/Output 2 | Dane łącza Quad-SPI. | H2, H3 |
| `EVE_IO3` | EVE Input/Output 3 | Dane łącza Quad-SPI. | H2, H3 |
| `EVE_PD_N` | EVE Power Down, Negated | Reset i uśpienie BT818Q. | H2, H3 |
| `EVE_SCK` | EVE Serial ClocK | Zegar łącza Quad-SPI do BT818Q, 20 MHz. | H2, H3 |
| `FLASH_CS_N` | FLASH Chip Select, Negated | Wybór pamięci obrazów. | H3 |
| `FLASH_IO0` | FLASH Input/Output 0 | Dane między BT818Q a pamięcią obrazów. | H3 |
| `FLASH_IO1` | FLASH Input/Output 1 | Dane między BT818Q a pamięcią obrazów. | H3 |
| `FLASH_IO2` | FLASH Input/Output 2 | Dane między BT818Q a pamięcią obrazów. | H3 |
| `FLASH_IO3` | FLASH Input/Output 3 | Dane między BT818Q a pamięcią obrazów. | H3 |
| `FLASH_RST_N` | FLASH ReSeT, Negated | Reset pamięci obrazów, osobno od układu graficznego. | H2, H3 |
| `FLASH_SCK` | FLASH Serial ClocK | Zegar pamięci obrazów, 72 MHz. | H3 |
| `HMI_PWR` | HMI PoWeR | Plus 12 V z ECU (arkusz ECU 5.4), styk 1 złącza HMI — przed diodą D101. | H1, H8 |
| `HSE_IN` | High Speed External oscillator INput | Kwarc 8 MHz. | H2 |
| `HSE_OUT` | High Speed External oscillator OUTput | Kwarc 8 MHz. | H2 |
| `I2C_SCL` | Inter-Integrated Circuit, Serial CLock | Czujnik światła — zegar. | H2, H7 |
| `I2C_SDA` | Inter-Integrated Circuit, Serial DAta | Czujnik światła — dane. | H2, H7 |
| `KEY_DIV` | KEY ladder DIVider | Środek dzielnika drabinki, przed tranzystorem Q701. | H7 |
| `KEY_LADDER` | KEY LADDER | Węzeł drabinki przycisków na poziomie akumulatora; budzi transceiver. | H6, H7, H8 |
| `KEY_LED_DRV` | KEY LED DRiVer | Wyjście źródła prądowego U702. | H7 |
| `KEY_LED_ERR_N` | KEY LED ERRor, Negated | U702 zgłasza przegrzanie; niski wyłącza wyjście. | H7 |
| `KEY_LED_OUT` | KEY LED OUTput | Podświetlenie przycisków, styk 7 złącza HMI. | H7, H8 |
| `KEY_LED_PWM` | KEY LED Pulse Width Modulation | Jasność podświetlenia przycisków. | H2, H7 |
| `KEY_LED_SET` | KEY LED current SET | Opornik R711 ustalający prąd podświetlenia przycisków. | H7 |
| `KEY_NODE` | KEY ladder NODE | Napięcie drabinki przycisków po dzielniku, do procesora. | H2, H7 |
| `LCD_B0` | LCD Blue bit 0 | Pin B0 układu graficznego: niesie kolor czerwony, bit 0 (arkusz H4). | H3, H4 |
| `LCD_B1` | LCD Blue bit 1 | Pin B1 układu graficznego: niesie kolor czerwony, bit 1 (arkusz H4). | H3, H4 |
| `LCD_B2` | LCD Blue bit 2 | Pin B2 układu graficznego: niesie kolor czerwony, bit 2 (arkusz H4). | H3, H4 |
| `LCD_B3` | LCD Blue bit 3 | Pin B3 układu graficznego: niesie kolor czerwony, bit 3 (arkusz H4). | H3, H4 |
| `LCD_B4` | LCD Blue bit 4 | Pin B4 układu graficznego: niesie kolor czerwony, bit 4 (arkusz H4). | H3, H4 |
| `LCD_B5` | LCD Blue bit 5 | Pin B5 układu graficznego: niesie kolor czerwony, bit 5 (arkusz H4). | H3, H4 |
| `LCD_B6` | LCD Blue bit 6 | Pin B6 układu graficznego: niesie kolor czerwony, bit 6 (arkusz H4). | H3, H4 |
| `LCD_B7` | LCD Blue bit 7 | Pin B7 układu graficznego: niesie kolor czerwony, bit 7 (arkusz H4). | H3, H4 |
| `LCD_CS_N` | LCD Chip Select, Negated | Wybór sterownika panelu ILI9488. | H2, H4 |
| `LCD_DCX` | LCD Data / Command select | Rozróżnia polecenie i dane dla sterownika panelu. | H2, H4 |
| `LCD_DE` | LCD Data Enable | Znacznik ważnych punktów obrazu. | H3, H4 |
| `LCD_G0` | LCD Green bit 0 | Pin G0 układu graficznego: niesie kolor zielony, bit 0 (arkusz H4). | H3, H4 |
| `LCD_G1` | LCD Green bit 1 | Pin G1 układu graficznego: niesie kolor zielony, bit 1 (arkusz H4). | H3, H4 |
| `LCD_G2` | LCD Green bit 2 | Pin G2 układu graficznego: niesie kolor zielony, bit 2 (arkusz H4). | H3, H4 |
| `LCD_G3` | LCD Green bit 3 | Pin G3 układu graficznego: niesie kolor zielony, bit 3 (arkusz H4). | H3, H4 |
| `LCD_G4` | LCD Green bit 4 | Pin G4 układu graficznego: niesie kolor zielony, bit 4 (arkusz H4). | H3, H4 |
| `LCD_G5` | LCD Green bit 5 | Pin G5 układu graficznego: niesie kolor zielony, bit 5 (arkusz H4). | H3, H4 |
| `LCD_G6` | LCD Green bit 6 | Pin G6 układu graficznego: niesie kolor zielony, bit 6 (arkusz H4). | H3, H4 |
| `LCD_G7` | LCD Green bit 7 | Pin G7 układu graficznego: niesie kolor zielony, bit 7 (arkusz H4). | H3, H4 |
| `LCD_HSYNC` | LCD Horizontal SYNChronisation | Początek linii obrazu. | H3, H4 |
| `LCD_PCLK` | LCD Pixel CLocK | Zegar punktów obrazu, 12 MHz. | H3, H4 |
| `LCD_R0` | LCD Red bit 0 | Pin R0 układu graficznego: niesie kolor niebieski, bit 0 (arkusz H4). | H3, H4 |
| `LCD_R1` | LCD Red bit 1 | Pin R1 układu graficznego: niesie kolor niebieski, bit 1 (arkusz H4). | H3, H4 |
| `LCD_R2` | LCD Red bit 2 | Pin R2 układu graficznego: niesie kolor niebieski, bit 2 (arkusz H4). | H3, H4 |
| `LCD_R3` | LCD Red bit 3 | Pin R3 układu graficznego: niesie kolor niebieski, bit 3 (arkusz H4). | H3, H4 |
| `LCD_R4` | LCD Red bit 4 | Pin R4 układu graficznego: niesie kolor niebieski, bit 4 (arkusz H4). | H3, H4 |
| `LCD_R5` | LCD Red bit 5 | Pin R5 układu graficznego: niesie kolor niebieski, bit 5 (arkusz H4). | H3, H4 |
| `LCD_R6` | LCD Red bit 6 | Pin R6 układu graficznego: niesie kolor niebieski, bit 6 (arkusz H4). | H3, H4 |
| `LCD_R7` | LCD Red bit 7 | Pin R7 układu graficznego: niesie kolor niebieski, bit 7 (arkusz H4). | H3, H4 |
| `LCD_RESET_N` | LCD RESET, Negated | Reset panelu. | H2, H4 |
| `LCD_SCK` | LCD Serial ClocK | Zegar SPI do sterownika panelu. | H2, H4 |
| `LCD_SDI` | LCD Serial Data Input | Dane z procesora do panelu. | H2, H4 |
| `LCD_SDO` | LCD Serial Data Output | Dane z panelu do procesora. | H2, H4 |
| `LCD_VSYNC` | LCD Vertical SYNChronisation | Początek obrazu. | H3, H4 |
| `LED_3V15_A` | LED 3V15, Anode | Między opornikiem R802 a diodą 3V15. | H8 |
| `LED_5V_A` | LED 5V, Anode | Między opornikiem R803 a diodą 5V. | H8 |
| `LED_CAN` | LED CAN | Dioda serwisowa: przychodzą dane z ECU. | H2, H8 |
| `LED_CAN_A` | LED CAN, Anode | Między opornikiem R806 a diodą CAN. | H8 |
| `LED_ERR` | LED ERRor | Dioda serwisowa: aktywna usterka HMI. | H2, H8 |
| `LED_ERR_A` | LED ERRor, Anode | Między opornikiem R807 a diodą ERR. | H8 |
| `LED_GFX` | LED GraFiX | Dioda serwisowa: układ graficzny i panel odpowiedziały przy starcie. | H2, H8 |
| `LED_GFX_A` | LED GraFiX, Anode | Między opornikiem R805 a diodą GFX. | H8 |
| `LED_RUN` | LED RUN | Dioda serwisowa: program HMI działa. | H2, H8 |
| `LED_RUN_A` | LED RUN, Anode | Między opornikiem R804 a diodą RUN. | H8 |
| `NC` | Not Connected | Pin celowo niepodłączony. | H1, H2, H3, H4, H7, H8, H9 |
| `NRST` | Not ReSeT | Reset procesora HMI, aktywny niskim. | H2 |
| `PNL_DB0` | PaNeL Data Bit 0 | Obraz za rezystorem 47 Ω, przy panelu: kolor niebieski, bit 0. | H4 |
| `PNL_DB1` | PaNeL Data Bit 1 | Obraz za rezystorem 47 Ω, przy panelu: kolor niebieski, bit 1. | H4 |
| `PNL_DB10` | PaNeL Data Bit 10 | Obraz za rezystorem 47 Ω, przy panelu: kolor zielony, bit 2. | H4 |
| `PNL_DB11` | PaNeL Data Bit 11 | Obraz za rezystorem 47 Ω, przy panelu: kolor zielony, bit 3. | H4 |
| `PNL_DB12` | PaNeL Data Bit 12 | Obraz za rezystorem 47 Ω, przy panelu: kolor zielony, bit 4. | H4 |
| `PNL_DB13` | PaNeL Data Bit 13 | Obraz za rezystorem 47 Ω, przy panelu: kolor zielony, bit 5. | H4 |
| `PNL_DB14` | PaNeL Data Bit 14 | Obraz za rezystorem 47 Ω, przy panelu: kolor zielony, bit 6. | H4 |
| `PNL_DB15` | PaNeL Data Bit 15 | Obraz za rezystorem 47 Ω, przy panelu: kolor zielony, bit 7. | H4 |
| `PNL_DB16` | PaNeL Data Bit 16 | Obraz za rezystorem 47 Ω, przy panelu: kolor czerwony, bit 0. | H4 |
| `PNL_DB17` | PaNeL Data Bit 17 | Obraz za rezystorem 47 Ω, przy panelu: kolor czerwony, bit 1. | H4 |
| `PNL_DB18` | PaNeL Data Bit 18 | Obraz za rezystorem 47 Ω, przy panelu: kolor czerwony, bit 2. | H4 |
| `PNL_DB19` | PaNeL Data Bit 19 | Obraz za rezystorem 47 Ω, przy panelu: kolor czerwony, bit 3. | H4 |
| `PNL_DB2` | PaNeL Data Bit 2 | Obraz za rezystorem 47 Ω, przy panelu: kolor niebieski, bit 2. | H4 |
| `PNL_DB20` | PaNeL Data Bit 20 | Obraz za rezystorem 47 Ω, przy panelu: kolor czerwony, bit 4. | H4 |
| `PNL_DB21` | PaNeL Data Bit 21 | Obraz za rezystorem 47 Ω, przy panelu: kolor czerwony, bit 5. | H4 |
| `PNL_DB22` | PaNeL Data Bit 22 | Obraz za rezystorem 47 Ω, przy panelu: kolor czerwony, bit 6. | H4 |
| `PNL_DB23` | PaNeL Data Bit 23 | Obraz za rezystorem 47 Ω, przy panelu: kolor czerwony, bit 7. | H4 |
| `PNL_DB3` | PaNeL Data Bit 3 | Obraz za rezystorem 47 Ω, przy panelu: kolor niebieski, bit 3. | H4 |
| `PNL_DB4` | PaNeL Data Bit 4 | Obraz za rezystorem 47 Ω, przy panelu: kolor niebieski, bit 4. | H4 |
| `PNL_DB5` | PaNeL Data Bit 5 | Obraz za rezystorem 47 Ω, przy panelu: kolor niebieski, bit 5. | H4 |
| `PNL_DB6` | PaNeL Data Bit 6 | Obraz za rezystorem 47 Ω, przy panelu: kolor niebieski, bit 6. | H4 |
| `PNL_DB7` | PaNeL Data Bit 7 | Obraz za rezystorem 47 Ω, przy panelu: kolor niebieski, bit 7. | H4 |
| `PNL_DB8` | PaNeL Data Bit 8 | Obraz za rezystorem 47 Ω, przy panelu: kolor zielony, bit 0. | H4 |
| `PNL_DB9` | PaNeL Data Bit 9 | Obraz za rezystorem 47 Ω, przy panelu: kolor zielony, bit 1. | H4 |
| `PNL_DE` | PaNeL Data Enable | Znacznik ważnych punktów za rezystorem 47 Ω. | H4 |
| `PNL_HSYNC` | PaNeL Horizontal SYNChronisation | Początek linii za rezystorem 47 Ω. | H4 |
| `PNL_PCLK` | PaNeL Pixel CLocK | Zegar punktów obrazu za rezystorem 47 Ω, przy panelu. | H4 |
| `PNL_VSYNC` | PaNeL Vertical SYNChronisation | Początek obrazu za rezystorem 47 Ω. | H4 |
| `PWR_EN` | PoWeR ENable | Włączanie trzech układów zasilania — wyjście INH transceivera. | H1, H5, H6, H8 |
| `SPK_N` | SPeaKer, Negative | Głośniczek, styk 2 złącza J901; nie jest masą. | H9 |
| `SPK_P` | SPeaKer, Positive | Głośniczek, styk 1 złącza J901. | H9 |
| `SWCLK` | Serial Wire debug CLocK | Programowanie procesora HMI — zegar. | H2 |
| `SWDIO` | Serial Wire Debug, data Input/Output | Programowanie procesora HMI — dane. | H2 |
| `SWO` | Serial Wire Output | Podgląd pracy programu. | H2 |
| `TEMP_PANEL` | TEMPerature of PANEL | Termistor NTC przy ekranie. | H2, H7 |
| `V5_SENSE` | Voltage 5 V SENSE | Pomiar napięcia 5 V transceivera. | H2, H7 |
| `VBAT_DIV` | VBAT DIVider | Środek dzielnika 12 V, przed tranzystorem Q702. | H7 |
| `VBAT_HMI` | Voltage BATtery, HMI | 12 V za diodą D101: przetwornica 3,15 V, stabilizator 5 V, podświetlenie, transceiver CAN. | H1, H5, H6, H7, H8 |
| `VBAT_SENSE` | Voltage BATtery SENSE | Pomiar napięcia 12 V z ECU, także odniesienie dla przycisków. | H2, H7 |
| `VDD1V2` | Voltage Drain Drain 1.2 V | Zasilanie rdzenia BT818Q z jego własnego stabilizatora. | H3 |
| `VDD3_15` | Voltage Drain Drain 3.15 V | Wspólna szyna logiki 3,15 V: procesor, BT818Q, pamięć, panel, czujniki. | H1, H2, H3, H4, H6, H7, H8, H9 |
| `VDD5_CAN` | Voltage Drain Drain 5 V, CAN | Zasilanie 5 V transceivera TJA1043. | H1, H6, H7, H8 |
| `VDDA` | Voltage Drain Drain, Analog | Zasilanie i odniesienie przetworników ADC procesora, za koralikiem FB201. | H2, H7 |
| `VDD_AMP` | Voltage Drain Drain, AMPlifier | Zasilanie wzmacniacza za R907, z zapasem ładunku C906. | H9 |
| `XTAL_DRV` | crysTAL DRiVe | Kwarc 12 MHz za rezystorem R304. | H3 |
| `XTAL_IN` | crysTAL INput | Kwarc 12 MHz układu graficznego. | H3 |
| `XTAL_OUT` | crysTAL OUTput | Kwarc 12 MHz układu graficznego. | H3 |
<!-- SIECI-HMI-KONIEC -->
