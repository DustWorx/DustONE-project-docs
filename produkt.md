# Produkt — ECU „Dust ONE"

Co budujemy, jak to jest zbudowane i dlaczego tak. Pozycje nierozstrzygnięte są w `otwarte.md`, wymagania w `wymagania.md`, firmware w `firmware.md`.

**Uzasadnienia są częścią treści.** Przy każdej decyzji zapisane jest, co odrzucono i dlaczego — bez tego decyzja wraca co kilka tygodni jako „a może inaczej".

---

## 1. Zakres

Samodzielna, programowalna jednostka sterująca silnika do motocykli enduro i adventure, moduł wyświetlacza na kierownicę oraz aplikacja desktop do strojenia i diagnostyki. **Motorsport i entuzjaści offroadu; urządzenie nie jest i nie będzie homologowane drogowo.**

**Zakres docelowy: wyłącznie silniki 1-cylindrowe (2T i 4T) motocykli enduro** — platforma KTM / Husqvarna / GasGas oraz Beta. Warianty rozróżnia **układ paliwowy**, nie model motocykla.

| Wariant | Układ paliwowy | Zakres sterowania |
|---|---|---|
| **MVP-A** — gaźnik | Gaźnik, bez sterowania mieszanką. Motocykl rozwojowy: **Beta 300 RR 2015**, 1-cyl. 2T, **bez TPS** | Zapłon (mapa 2D obroty → kąt; mapa 3D z przepustnicą, gdy motocykl ma TPS), ogranicznik obrotów, wskaźnik biegu (opcja), prędkość i przebieg, motogodziny, wyjścia mocy, diagnostyka |
| B — TPI | **Transfer Port Injection** — 2 wtryskiwacze do kanałów przepłukujących. Motocykl odniesienia: **KTM 300 EXC TPI** (decyzja Pawła, 4.12.2026) | Dodatkowo wtrysk paliwa |
| C — TBI | **Throttle Body Injection** — **2 wtryskiwacze w korpusie przepustnicy Keihin 39 mm, jeden przed, drugi za przepustnicą** (korekta 5.12.2026; wcześniej błędnie „1 wtryskiwacz” — sprzęt ma 2 kanały, ECU-INJ-001, bez zmian). Motocykl odniesienia: **KTM 300 EXC TBI** (decyzja Pawła, 4.12.2026) | Dodatkowo wtrysk paliwa |

⚠️ **Korekta 15.10.2026.** Wcześniejsze wydania tego dokumentu oraz dossier przekazane do audytu zewnętrznego podawały dla wariantów B i C konkretne motocykle odniesienia, w tym **KTM 890 Adventure dla wariantu C, z przepustnicą sterowaną elektronicznie**. Było to nieprawdziwe: motocykli odniesienia dla B i C nigdy nie ustalono, a KTM 890 Adventure występuje w dokumencie źródłowym **wyłącznie jako przykład konstrukcji odrzuconej** (decyzja 0.2 — silniki 2-cylindrowe i ride-by-wire poza zakresem). Audyt AUD-ECU-002 pracował na tym błędnym opisie zakresu.

**Motocykle odniesienia B i C — ustalone przez Pawła 4.12.2026:** KTM 300 EXC TPI (B) i KTM 300 EXC TBI (C), oba 1-cylindrowe 2T, zgodne z decyzją 0.2. Wcześniejsze zapisy o KTM TPI/TBI (Z6, Z19, Z21, O-060) dotyczyły tych konstrukcji, ale nie były przypisane jako odniesienie. Odniesieniem jest **system** TPI i TBI, nie konkretny rocznik (decyzja Pawła 4.12.2026). Czujnik wału w B i C — **indukcyjny (VR)** (decyzja Pawła 4.12.2026, Z21). Dane potrzebne przed wydaniem PCB — O-074.

**Projektowany jest wyłącznie MVP-A.** Warianty B i C mają zarezerwowane zdolności sprzętowe (wymagania `[HW]` i `[B/C]`) i motocykle odniesienia, ale nie mają jeszcze własnych specyfikacji.

### 1.1 Czego produkt nie robi

| Funkcja | Powód |
|---|---|
| **Quickshifter i czujnik sprzęgła** | Usunięte. Najgorszy stosunek złożoności do wartości: 9 wymagań, 3 kody usterek, 2 komponenty, 2 piny. **Jedyna funkcja wymagająca wnioskowania o intencji kierowcy** zamiast o mierzalnym stanie — stąd trzy kolejne błędy specyfikacji. W technicznym terenie sprzęgło jest w ciągłym użyciu, więc realna wartość jest niska. Zwolnione dwa piny przechodzą do bilansu |
| **Blokada rozrusznika na biegu** | Odpowiedzialność po stronie kierowcy, jak w części motocykli sportowych. Czujnik sprzęgła jako warunek rozruchu mógłby przy awarii przełącznika w klamce unieruchomić motocykl w terenie. Wymaga ostrzeżenia w instrukcji |
| **Automatyczne ograniczenie mocy przy przegrzaniu silnika** | Tylko ostrzeżenie na HMI (> 100 °C, ECU-DIA-005; potwierdzone 16.11.2026). W zawodach automatyczna redukcja mocy może być groźniejsza od przegrzania — decyzja o zatrzymaniu należy do kierowcy, który widzi sytuację |
| **Regulacja napięcia szyn przez mikrokontroler** | Patrz rozdz. 4.2 — błąd firmware mógłby zniszczyć czujniki i sam procesor |
| Pełne logowanie sesji jazdy | Zawężone do czarnej skrzynki (zdarzenia krytyczne). Ograniczenie w firmware, nie w sprzęcie — 16 MB daje zapas |
| Sygnalizacja stanu na samym ECU | Brak diody. Diagnostyka wyłącznie przez HMI i aplikację |
| **Silniki 2-cylindrowe i ride-by-wire** (np. KTM 890 Adventure) | Decyzja 0.2 Fazy 0. Ride-by-wire to osobna kategoria inżynierska — redundantne czujniki i failsafe. **Żaden wariant produktu ich nie obejmuje** |
| Closed-loop lambda, EGT, czujnik spalania stukowego | Poza MVP |
| Sterowanie pompką olejową | Pompka usuwana, przejście na premiks (potwierdzone przez Pawła 9.12.2026 — kanały 3 i 4 TLE9104 nieużywane) |
| Launch control, kontrola trakcji | Poza MVP. Sprzętowo możliwe do dodania później — wymagają tylko istniejących wejść |
| **Elektroniczny zawór wydechowy i silnik krokowy biegu jałowego** | Poza zakresem projektu (decyzja 2.10, 29.11.2026). Możliwa przyszła realizacja jako osobny projekt: moduły zewnętrzne zasilane z kanałów aux i sterowane po CAN |
| **Łączność bezprzewodowa (Bluetooth, Wi-Fi)** | Połączenie z aplikacją desktop wyłącznie przez USB — stabilność, bez parowania i problemów z zasięgiem. Decyzja 0.7 Fazy 0 (13.10.2026), przywrócona 29.11.2026 po utracie przy konsolidacji dokumentacji |
| **Karta microSD na logi** | Logi wyłącznie w przylutowanej pamięci SPI NOR (S25FL128L, od 13.12.2026; wcześniej W25Q128) — gniazdo karty to punkt awarii (błoto, drgania). Decyzja 1.5 Fazy 1 (13.10.2026), przywrócona 29.11.2026 po utracie przy konsolidacji |

---

## 2. Decyzje architektoniczne

| # | Decyzja | Wybór | Uzasadnienie |
|---|---|---|---|
| 2.1 | Zasilanie | Logika ECU wyłącznie z akumulatora 12 V; **energia zapłonu w MVP-A z uzwojenia wzbudzającego statora** (decyzja 2.9) | Pierwotnie decyzja wykluczała obsługę napięcia przemiennego ze statora. Zmieniona 18.10.2026: ECU nadal nie zasila się ze statora, ale prowadzi i prostuje napięcie uzwojenia wzbudzającego do kondensatora zapłonowego |
| 2.2 | Standalone | Bez fabrycznej wiązki sygnałowej | Uniwersalność między markami |
| 2.3 | Architektura PCB | Jedna uniwersalna płytka, tryb pracy wybierany programowo | Jeden BOM, jedna płytka zamiast wariantów |
| 2.4 | Wejście triggera | **Dwie ścieżki wybierane zworką lutowaną / rezystorem 0 Ω** (decyzja Pawła 2.12.2026 — odporność na wibracje; obsadzenie wariantowe 3.3). **VR: oba kanały MAX9926 z przeciwną polaryzacją** — kanał 1 widzi płat krawędzi natarcia, kanał 2 płat krawędzi spływu (decyzja Pawła 2.12.2026, arkusz 4.1: jeden kanał reaguje tylko na płat dodatni). **Ścieżki:** (a) VR → MAX9926 → MCU, (b) Hall → ochrona + konfigurowalny rezystor podciągający → wejście cyfrowe MCU. **Od 4.12.2026 wszystkie trzy motocykle odniesienia mają czujnik VR** (decyzja Pawła) — ścieżka Halla zostaje jako opcja nieobsadzona (ECU-SEN-002). **Od 20.12.2026 Hall na tym samym pinie złącza co VR+** (decyzja Pawła — jedno złącze AMPSEAL 35): ścieżki rozdzielone obsadzeniem (wariant VR: ścieżka Halla nieobsadzona; wariant Hall: R4101 nieobsadzony), arkusz 4.1 | MAX9926 obsługuje wyłącznie czujniki VR; Hall daje gotowy sygnał cyfrowy i nie wymaga kondycjonowania. Zworka ustawiana raz przy instalacji, wewnątrz obudowy — tej samej, która musi być otwieralna dla złącza SWD. Zasilanie czujnika Halla z linii +5 V ref, bez dodatkowych pinów |
| 2.5 | Synchronizacja fazy (4T) | Domyślnie batch, tylko z wału korbowego; opcjonalne wejście czujnika fazy | Nie wszystkie jednocylindrowe 4T mają dostępny czujnik fazy |
| 2.7 | Motocykl referencyjny | Beta 300 RR (2015), 1-cyl. 2T, gaźnik, **bez TPS** | Dostępny fizycznie. Motocykl nie ma czujnika przepustnicy i nie będzie on dokładany |
| 2.8 | Narzędzie PCB | **Zmiana 23.12.2026 (decyzja Pawła):** Claude projektuje płytkę w KiCad (`pcb/`), ścieżki prowadzi bez autoroutera; Paweł przegląda w KiCad 10 i Fusion, obudowę projektuje pod gotową płytkę. Wcześniej: Paweł przerysowuje w Fusion 360 Electronics | Projekt powstaje z netlisty i BOM repozytorium |
| 2.9 | Tor energii zapłonu MVP-A | **AC-CDI** z fabryczną cewką | Energia iskry sprawdzona fabrycznie na tym silniku w całym zakresie obrotów, także przy kopnięciu. Akumulator zasila tylko logikę, więc rozruch kopnięciem przy słabym akumulatorze ma największy zapas (ECU-IGN-021). Bez zakupu cewki, przeróbek mechanicznych i dodatkowego obciążenia ładowania. Odrzucone alternatywy i otwarte punkty: O-001 |
| 2.10 | **Elektroniczny zawór wydechowy i regulacja biegu jałowego (silnik krokowy)** | **Poza zakresem projektu** (decyzja Pawła 29.11.2026). Ewentualna realizacja w przyszłości — **osobny projekt**: zewnętrzne moduły zasilane z kanałów PROFET aux 1 / aux 2 i sterowane po CAN; płytka ECU nie potrzebuje do tego zmian | W MVP-A oba tematy nie występują: Beta 300 RR ma zawór wydechowy mechaniczny, odśrodkowy (regulacja sprężyną), a obroty jałowe ustawia śruba gaźnika Keihin. Zapis informacyjny, bez prac w tym projekcie. **Przywraca decyzję 0.6 Fazy 0 z 13.10.2026** („power valve: nie w MVP, zarezerwowany kanał aux”), utraconą przy konsolidacji dokumentacji 15.10.2026, i rozszerza ją na bieg jałowy |

---

## 3. Komponenty ECU

Kolumna **Kwalifikacja** jest polem arkusza kwalifikacji komponentu. Pozycje bez potwierdzonej kwalifikacji i pełnego numeru są otwarte (O-027, O-063).

**Polityka zaopatrzenia (decyzja Pawła 25.11.2026, O-033):** element dopuszczony, gdy ma status **Active** i jest **na stanie u co najmniej dwóch autoryzowanych dystrybutorów z listy TME, Mouser, Farnell, DigiKey** (kolejność preferencji jak na liście). Kraj producenta, fabryki i montażu nie jest kryterium. Element jednego producenta jest dopuszczony na tych samych warunkach; brak zamiennika — w rejestrze ryzyk. Pole 11 arkusza kwalifikacji ocenia się wobec tej polityki.

| Element (arkusz) | Stan pola 11 wobec polityki (25.11.2026) |
|---|---|
| MAX9926UAEE/V+ | ✅ Active; Mouser, Farnell, DigiKey — na stanie; czas dostawy ~10 tygodni. Jeden producent, **bez zamiennika** (decyzja Pawła) |
| ~~TPS7B8133QDRVRQ1 (4.6)~~ | odrzucony 29.11.2026 — domena z ogniwa (4.7) |
| Ogniwo CR2032 −40…+85 °C lub szerzej, gniazdo (4.7) | gniazdo Renata SMTU2032-C: ✅ Mouser 4809, TME 264 szt. (29.11.2026); ⚠️ ogniwo: DigiKey CR2032W 3500 szt. (ostatnia partia u DigiKey), pozostałe typy do sprawdzenia przy zakupie — ogniwo jest wymienne, wymaganie spełnia kilka typów (O-068) |
| TN3050H-12GY-TR (3.2) | ⚠️ Farnell w ofercie, DigiKey — stan nie sprawdzony; do potwierdzenia przy zakupie |
| STGB25N40LZAG (3.4, B/C) | ⚠️ Farnell i DigiKey w ofercie, stan nie sprawdzony |
| TPS65381A-Q1 (4.5) | ⚠️ DigiKey — stan nie sprawdzony; reszta nie potwierdzona |

| Funkcja | Układ | Pełny numer | Kwalifikacja / zakres | Uwagi |
|---|---|---|---|---|
| Mikrokontroler | **STM32G474VET3** | STM32G474VET3 | do +125 °C otoczenia, krzem +130 °C; bez AEC-Q — **odstępstwo, decyzja Pawła 1.01.2027** (`otwarte.md` rozdz. 9) | **Jeden numer dla A, B, C i HMI (decyzja Pawła 1.01.2027)**, zakup w LCSC (nr C2970837), bo TME i Mouser mają stan 0. Wybrany za HRTIM, potrzebny w B/C. **Tylko sufiks T3, nie T6:** T6 to krzem do 105 °C. Temperatura: `scripts/temperatura_procesora.py` — najgorszy przypadek 95,4 °C na krzemie, zapas 34,6 °C. **LQFP100, nie LQFP64** — bilans wykazał 55 potrzebnych sygnałów wobec ~50 użytkowych w LQFP64; LQFP100 daje ~82 piny, zapas ~27. 512 KB Flash, 128 KB RAM, 170 MHz, HRTIM, FDCAN, USB |
| Tor zapłonu | **AC-CDI — blok dyskretny** | tyrystor **ST TN3050H-12GY-TR** (arkusz 3.2, 9.11.2026); pozostałe do doboru | tyrystor AEC-Q101; reszta ⚠️ do kwalifikacji | Prostownik WN, kondensator zapłonowy, tyrystor, rezystor rozładowujący, ochrona przepięciowa; **sprzętowy ogranicznik ładowania kondensatora** — próg WN zasilany z obwodu WN załącza klucz zwierający uzwojenie wzbudzające, działa bez firmware i bez zasilania ECU (ECU-IGN-034, decyzja Pawła 9.11.2026); **obwód tłumiący RC na tyrystorze i rezystor bramka–katoda** (ECU-IGN-035); **bramka tyrystora sprzężona pojemnościowo** (ECU-IGN-005), **bramka AND w torze impulsu**: impuls z licznika zapłonu × zezwolenie z komparatora kill switcha, rezystory ściągające na obu wejściach (ECU-SAF-001, -016; decyzja Pawła 1.11.2026 — zastępuje tranzystor zwierający bramkę do katody), **dzielnik napięcia uzwojenia wzbudzającego** do ADC (ECU-SAF-021); **dwa łańcuchy rezystorów na kondensatorze**: rozładowujący (ECU-IGN-026) i pomiarowy do ADC, próbkowany sprzętowo przed iskrą (ECU-IGN-028, -029; decyzja Pawła 1.11.2026). **Ładowanie kondensatora półokresem, jak fabrycznie: jeden koniec uzwojenia wzbudzającego do masy ECU, jedna dioda WN** (decyzja Pawła 2.12.2026 — działa też z uzwojeniem uziemionym w statorze; konfigurację uzwojenia każdego modelu sprawdzić pomiarem jak krok 2). **Ogranicznik ładowania 300 V ±10 %** (ECU-IGN-034) — zabezpieczenie; **od 30.12.2026 ładowanie prowadzi ECU kluczem Q3103 do 250 V** (ECU-IGN-025, `firmware.md` C.1.5), bo samo uzwojenie daje przy kopnięciu 19–51 V. **Arkusz 3.1 (3.12.2026, decyzje Pawła po O-072):** dwa osobne klucze na uzwojeniu — tyrystor ogranicznika Q3102 (TN3050H, wyzwalany łańcuchem 2 × TPSMB130A-VR z kondensatora) i MOSFET kill Q3103 (IPBE65R145CFD7A); dioda ładująca BYG23M; **od 31.12.2026 (rew. T, decyzje Pawła 30.12.2026, O-081):** szybka dioda HS3MH w szeregu z uzwojeniem (D3102) i tłumik 15 kΩ + 1 nF przed nią, kondensator 2 × 1,2 µF 630 V PP (C3101 ‖ C3102), dioda S3M przy wyjściu na cewkę (D3107), łańcuch rozładowujący 3 × 330 kΩ równolegle do kondensatora, R_GK 150 Ω, RC 47 Ω / 4,7 nF 1 kV; masa zapłonu GND_IGN z jednym punktem połączenia (NT3101). Elementy — rozdz. 3.2a. **Bez dławika i bez miejsca na niego w obwodzie rozładowania** (decyzja Pawła 3.12.2026, zastępuje decyzję z 30.11.2026): narastanie prądu tyrystora ogranicza uzwojenie pierwotne cewki, jak w fabrycznym CDI — pomiar oscyloskopem na prototypie (Z22). Dobór i arkusze kwalifikacji w O-001 — elementy istotne dla bezpieczeństwa. **VBG08H-E usunięty 15.10.2026** |
| Tor zapłonu **[B/C]** | **DC-TCI — IGBT zapłonowy + zabezpieczenia dyskretne** | **ST STGB25N40LZAG** (D²PAK); zamienniki w tym samym footprincie: onsemi FGB3040G2-F085, ISL9V3040S3ST | AEC-Q101 (ST) | **Decyzja Pawła 11.11.2026 (O-065).** Miękkie wyłączenie, ograniczenie prądu i sprzętowy limit czasu ładowania na płytce — arkusz i zasady w rozdz. 3.4. Obsadzany tylko w B/C (rozdz. 3.3) |
| Driver wtryskiwaczy | **TLE9104SH** | TLE9104SHXUMA1 | ✅ Aktywny, AEC-Q100/101 | Historia doboru: L9960 (błąd — mostek H do silników DC) → TLE8104E (funkcjonalnie dobry, **status NRND**) → TLE9104SH. Dane wtryskiwaczy KTM TPI/TBI: 11,7 Ω nom., prąd ~1,23 A przy 14,4 V = wysokoimpedancyjne, **peak-and-hold niepotrzebne, wystarcza tryb nasycony**. 4 kanały low-side (2 na wtryskiwacze, 2 zapas), 3 A/kanał, SPI z diagnostyką. Pin EN jest punktem sprzętowego bramkowania od kill switcha. **Od 9.12.2026 (arkusz 5.5):** wtryskiwacze ≥ 10 Ω (ECU-INJ-002); kanały 3 i 4 nieużywane; EN z wolnej bramki 3 U5201 przez dzielnik 10 k / 15 k, RESN = KILL_EN1; pad do płyty Al — przy 10 000 obr/min ~3 W (`scripts/wtrysk.py`, Z54, Z57) |
| Transceiver CAN ×2 | **TJA1043** | **TJA1043T/1J** (SO14, 21.12.2026) | ✅ Aktywny, AEC-Q100 (strona NXP; DigiKey 21.12.2026: ograniczona podaż) | TJA1051T/3 odrzucony — nie ma wybudzania przez magistralę. **Od 18.10.2026 steruje zasilaniem: wyjście INH włącza obie przetwornice, w uśpieniu (Sleep) czuwa sam z pinu BAT, 18 µA typ. / 30 µA maks.** Reguły schematu: rozdz. 6.2. Ten sam układ w ECU i HMI. **NXP wskazuje TJA1443A jako następcę** — zgodność do sprawdzenia przy doborze pełnego numeru (Faza 4) |
| Akcelerometr (dawniej IMU) | **ST AIS2IH** | AIS2IHTR | ✅ **AEC-Q100** (karta DS12421 rev. 4, str. 1); **−40…+115 °C** — warunkowo wobec SYS-ENV-003b (założenie Z17); aktywny, dostępność deklarowana przez ST do 01/2033 | **Decyzja Pawła 25.10.2026: sam akcelerometr, bez żyroskopu** — żyroskopy MEMS są wrażliwe na drgania (przesunięcie zera → dryf kąta), a wywrotka to kąt grawitacji w spoczynku. Zakres **±16 g** (czarna skrzynka), odporność na udar 10 000 g (0,2 ms, bez zasilania), filtr pasma ODR/2…ODR/20 jako antyaliasing, samotest, dryf zera ±0,2 mg/°C, SPI, LGA-12 2×2 mm. Zasilany z szyny 3,3 V — w uśpieniu bez zasilania. **Czego nie robi:** nie liczy kąta (robi to MCU); nie mierzy powyżej ±16 g (wypadek ponad zakres = nasycenie); nie jest elementem bezpieczeństwa funkcjonalnego (ST: zastosowania motoryzacyjne bez funkcji bezpieczeństwa). **Zapasowy:** Murata SCA3300-D01-1 (−40…+125 °C, ±6 g, bez deklaracji AEC-Q). Odrzucone: BMI090L, IAM-20381HT (Grade 2, 105 °C), ADXL317 (I²S, 5 mA), SMA130 (85 °C), AIS3624DQ (wycofany), FXLS8964/67 (105 °C) |
| Pamięć logów i obrazów | **Infineon S25FL128L** (128 Mbit = 16 MB, SPI NOR) — **zamiast W25Q128JV od 13.12.2026** (decyzja Pawła; wcześniej W25Q64 → W25Q128JV 26.11.2026, O-067) | S25FL128LAGMFM010 (SOIC-8 208 mil) — ✅ zatwierdzony przez Pawła 13.12.2026 | ✅ **AEC-Q100 Grade 1, −40…+125 °C** (karta 002-00124 rev. *M/*N); produkowany; TME w ofercie, Mouser, DigiKey na stanie (13.12.2026) | Czarna skrzynka, rekordy, obrazy aplikacji *nowy* i *poprzedni* (`firmware.md` H.1, F.5); przydziały ~24 % (SYS-RES-002). Powód zmiany: wersja motoryzacyjna W25Q128JV (W25Q128JVSAQ, Grade 2) bez stanów u dystrybutorów, Grade 1 w SOIC-8 nie istnieje. Ta sama obudowa i podstawowe komendy, sektor 4 kB, 100 000 cykli; ID 01h 60h 18h. Odrzucone: ISSI IS25LP128F-JBLA3 (brak w TME), Micron MT25QL128ABB1ESE-0AUT (brak w TME, drogi). **Czego nie robi:** nie ma sprzętowej ochrony zapisu w tym projekcie (WP# na stałe wysoko — ochrona programowa); nie korzysta z trybu Quad (SPI1 jednobitowe); nie podtrzymuje zapisu przy zaniku 3,3 V w trakcie programowania strony (dziennik z sumami kontrolnymi w firmware). Arkusz 7.1 |
| Wyjścia pomocnicze | BTS7008-2EPA **×4** (od 16.11.2026, O-055) | BTS70082EPAXUMA1 (TSDSO-14, EP = VS) | ✅ Active, AEC-Q100 Grade 1 (Data Sheet Rev. 1.20) | PROFET+2, **8 kanałów** (arkusz 5.1, 7.12.2026), diagnostyka IS, ochrona zwarciowa. **7,5 A/kanał = IL(NOM) przy otoczeniu 85 °C**; TJ ≤ 141 °C przy obu kanałach po 7,5 A (`scripts/profet.py`). Specyfikacja wyjść: ECU-AUX-007. Funkcje kanałów konfigurowalne (ECU-AUX-006). Dostępność: Farnell, DigiKey; TME — niepotwierdzone |
| **Diody gaszące wyjść PROFET** | Nexperia PNE20030EP-Q **×8** (arkusz 5.1, 7.12.2026) | PNE20030EP-QX (CFP5 / SOD128) | ✅ **zatwierdzona przez Pawła 7.12.2026** — AEC-Q101, produkcja (nexperia.com) | 200 V, 3 A, IFSM 75 A, IR ≤ 35 µA przy 125 °C, trr ≤ 30 ns. Dioda PN zamiast Schottky’ego: upływ Schottky’ego rośnie wykładniczo z temperaturą (NRVTS1060PF: IR przy 125 °C ponad dwa rzędy wielkości wyższy niż przy 25 °C, przy 14,5 V karta nie podaje) — przy kanale stale włączonym grozi niestabilnością cieplną. Anody do wspólnego powrotu GND_FW, odcinanego przy odwrotnym akumulatorze kluczem Q5101 (O-075). Dostępność: Farnell 4227182, DigiKey; TME — niepotwierdzone |
| **Klucz powrotu diod gaszących** | Infineon IAUC120N06S5L015 + Zener onsemi SZBZX84C15LT1G (od 22.12.2026 zamiast Nexperia BZX84-C15-QR — termin 101 tyg.) + 1 MΩ (arkusz 5.1, 7.12.2026) | IAUC120N06S5L015ATMA1 (PG-TDSON-8-43); SZBZX84C15LT1G (SOT23) | ✅ **zatwierdzone przez Pawła 7.12.2026**, Zener zamieniony 22.12.2026 — AEC-Q101 (karta Infineon Rev. 1.0; onsemi BZX84C2V4LT1/D) | N, 60 V, RDS(on) ≤ 2,13 mΩ przy 4,5 V, VGS ±20 V; bramka z VBAT_IN, Zener ogranicza VGS ≤ 15,6 V. Przy odwrotnym akumulatorze wyłączony — dioda podłoża blokuje prąd masa → diody gaszące. Przewodzi tylko prąd gaszenia; uśpienie: upływ Zenera. **Zastępuje centralną ochronę gałęzi mocy** (LM74700-Q1 + MOSFET 30 A: do 2,7 W strat i ryzyko przegrzania przy kanale zablokowanym w uśpieniu). Dostępność: Farnell, DigiKey; TME — niepotwierdzone |
| Kondycjoner VR/Hall | **MAX9926** | MAX9926UAEE/V+ | ✅ Production, −40…+125 °C, automotive | **Od 2.12.2026 oba kanały na jeden pick-up z przeciwną polaryzacją** (początek i koniec wypustu, arkusz 4.1); wejścia 2 × 10 kΩ na przewód, stałe obciążenie VDD5 1 kΩ pochłania prąd diod ESD (`scripts/wejscie_vr.py`). **Od 31.12.2026 (decyzja Pawła, rew. F): kanał 2 (koniec wypustu) ma stały próg ok. 4 V na przewodzie (3,4–4,6 V)** z dzielnika R4114–R4116 — drgania koła przy rozruszniku (≤ 2,2 V) nie dają już fałszywego końca; kanał 1 (początek) zostaje z progiem adaptacyjnym. Próg adaptacyjny: 1/3 szczytu poprzedniego cyklu, detekcja przejścia przez zero, odporność na wyłamany ząb i niecentryczne koło (karta Rev 5 s. 13). **Gdy przez 45/85/140 ms (min./typ./maks.) nic nie przekroczy progu, próg wraca do minimum 4/15/30 mV** (s. 3, 13): przy jednym płacie na obrót (Beta) poniżej ok. 430–1330 obr/min — przy kopnięciu próg jest minimalny i odporność na zakłócenia najniższa w chwili iskry; sprawdzenie na prototypie ECU (Z48, `scripts/wejscie_vr.py`). **Od 29.12.2026 rezystor R4109 1 kΩ między wejściami (dawniej kondensator C4103):** kanał 1 reaguje od 0,33–1,24 V na czujniku; każda sztuka sprawdzana (ECU-SEN-020). **Pobór 4,7 mA typ./10 mA max, brak trybu shutdown** — w uśpieniu odcinany razem z VDD5 PMIC (od 1.11.2026; wcześniej przełącznikiem obciążenia). Wersja dwukanałowa; jednokanałowy MAX9924 jest mniejszy i tańszy. Dostępność wg polityki zaopatrzenia — spełniona (Mouser, Farnell, DigiKey; 25.11.2026); TME nie potwierdzone. Zamienniki odrzucone: TI LM1815 (bez kwalifikacji automotive), onsemi NCV1124 (bez progu adaptacyjnego i przełączania w zerze — inna kalibracja zbocza, słabsza odporność na zakłócenia) — O-033 |
| Ciśnienie atmosferyczne | **Infineon KP464** | **KP464XTMA2** (arkusz 7.1; decyzja Pawła 23.12.2026 — aktualny numer Infineon, wcześniej KP464XTMA1; KP464E = wersja z rozszerzonym zakresem pomiaru temperatury −40…+160 °C — niepotrzebna) | ✅ **AEC-Q103-002** (karta rev. 1.20, str. 1) — standard AEC dla czujników MEMS; **−40…+125 °C** | **Montowany od początku na PCB MVP-A** (decyzja Pawła 25.10.2026). W MVP-A tylko logowanie ciśnienia i wysokości; korekta dawki w B/C. Zakres 40–115 kPa, ±1,0 kPa (0…85 °C), ±1,5 kPa na krańcach; SPI 16-bit; zasilanie 3,0–5,25 V, 3,5 mA aktywnie, 10 µA w power-down; start 5–10 ms; diagnostyka toru sygnału, komórki i EEPROM. **Uwagi z karty:** czuły na światło > 1 lx (obudowa nieprzezroczysta, membrana nieprzepuszczająca światła); pin VPROG wyłącznie do programowania EEPROM — podłączenie wg angielskiej karty. **Wymaga otworu ciśnieniowego z membraną IP67 w obudowie.** Dostępność (23.12.2026): DigiKey ok. 2,9 tys. szt.; Infineon: aktywny, planowany do 2039. BMP390 odrzucony (bez kwalifikacji, 85 °C) |
| Pozycja biegu | MLX90316, **wersja -200** (wyjście 0,5–4,5 V na 360° ustawione fabrycznie; wersja -000 wymaga programatora Melexis) | ⚠️ do ustalenia | ⚠️ do potwierdzenia | Triaxis, bezstykowy, kąt magnesu 0–360°, wyjście analogowe. **Opcja włączana w aplikacji, domyślnie wyłączona (ECU-SEN-019)**; mocowanie robi Paweł na końcu projektu (O-031). Karta rev 011 (s. 10–11): pobór 8,5–11 mA w trybie wolnym, 13,5–16 mA w szybkim — przy budżecie VSOUT1 ≤ 12 mA (Z28) **tylko tryb wolny**; diagnostyka przerwy VSS wymaga rezystora do masy ≤ 10 kΩ na wejściu ECU (R4207, arkusz 4.2); karta nie podaje kwalifikacji AEC-Q100 ani statusu cyklu życia — do sprawdzenia przy doborze czujnika |
| **PMIC — zasilanie, nadzór szyn, watchdog** | **TI TPS65381A-Q1** | TPS65381AQDAPRQ1 | ✅ ACTIVE, AEC-Q100 Grade 1, TA −40…+125 °C | **Decyzja Pawła 1.11.2026 (O-018)**, arkusz w rozdz. 4.5. Przetwornica wstępna 6 V → **VDD5** 5,0 V ±2 % (TJA1043 VCC, MAX9926, komparatory kill obu ścieżek, bramki AND), **VDD3/5** 3,3 V (procesor, pamięć, AIS2IH, TJA1043 VIO, podciągnięcia wyjść ścieżek kill), **VSOUT1** 5 V ±3 % dla czujników w wiązce (ochrona przed zwarciem do masy i akumulatora, domyślnie wyłączone). Nadzór UV/OV wszystkich szyn z osobnym źródłem odniesienia, watchdog, **ENDRV** → bramka AND zapłonu, blokada PROFET rozrusznika, **(B/C) EN TLE9104 i PROFET pompy**, **NRES** → reset procesora. **Wejście IGN z INH TJA1043** przez ≥ 10 kΩ. STANDBY ≤ 75 µA. Zastępuje: przetwornice 5,0 V i 3,3 V, TPS3430-Q1, przełącznik obciążenia 5 V |
| **Czujniki temperatury wnętrza ECU** | 2× termistor NTC, AEC-Q200 | do doboru (Faza 4) | AEC-Q200 | Przy bloku CDI i w sekcji mocy (PROFET-y, PMIC). Razem z czujnikiem w MCU realizują ochronę termiczną ECU-SAF-020 (T1/T2/T3) i dane do logu z jazdy (A8, Z17). Dzielnik z szyny wyłączanej w uśpieniu — 0 µA w bilansie 6.1 (decyzja Pawła 25.10.2026) |
| **Komparator ścieżki 2 kill switcha** | **TI LM2903B-Q1** (arkusz 3.2, 3.12.2026) | LM2903BQDRQ1 (SOIC-8) | ✅ ACTIVE (ti.com, 3.12.2026), AEC-Q100 Grade 1, TA −40…+125 °C (SLCS141M) | Okno kill ścieżki 2: dwa komparatory (progi 15 % i 62 % VDD5 z osobnych dzielników 0,1 %, histereza zewnętrzna) → **KILL_OK2**: zezwolenie bramki AND impulsu tyrystora (od 1.11.2026), EN driverów, **wejście PROFET kanału rozrusznika** (ECU-SAF-019); odczyt zwrotny PD15. Wejścia −0,3…36 V niezależnie od zasilania — przetarcie przewodu kill do akumulatora (S ≤ 17,5 V) daje STOP; zakres wspólny do V+ − 2 V (S ≤ 2,39 V); VOS ±4 mV; wyjście z otwartym kolektorem; 0,2 mA/komparator. Zasilany z **VDD5 PMIC** — w uśpieniu wyłączony razem z PMIC. **Czego nie robi:** brak POR — poniżej 2 V zasilania stan wyjść nieokreślony (pokrywa ENDRV niski do końca sekwencji PMIC, AND); brak wewnętrznej histerezy; nie pracuje w uśpieniu. **Komparator wewnętrzny procesora świadomie odrzucony**: jest konfigurowany przez firmware, a to dokładnie ta zależność, którą zakwestionował audyt. Dostępność — O-063 |
| **Komparator ścieżki 1 kill switcha** | **TI TLV1822-Q1** (decyzja Pawła 3.12.2026, zamiast progu tranzystorowego) | TLV1822QDRQ1 (SOIC-8) | ✅ ACTIVE (ti.com, 3.12.2026), AEC-Q100 Grade 1, TA −40…+125 °C (SNOSDC9D) | **Drugi, niezależny od ścieżki 2 układ czytający przewód kill switcha** (decyzja Pawła 1.11.2026): własny dzielnik wejściowy, własne dzielniki progów, układ innej technologii (CMOS, wejścia rail-to-rail) niż LM2903B (bipolarny). Wyjście **KILL_EN1** steruje kluczem zwierającym uzwojenie wzbudzające (**ten sam klucz załącza też ogranicznik ładowania — suma logiczna**, 9.11.2026), blokadą klucza masy rozrusznika i **(B/C) wejściem RESN TLE9104**; odczyt zwrotny PE6 (ECU-SAF-021). Utknięcie jednej ścieżki w RUN nie znosi wszystkich blokad. Zasilanie 2,4–40 V, 5 µA/kanał; **POR — poniżej minimum zasilania wyjścia w stanie wysokiej impedancji → tranzystor komparatora dolnego załącza STOP**; VOS ±4 mV; wyjście z otwartym drenem. Zasilany z **VDD5** jak ścieżka 2: okno musi być ratiometryczne względem podciągnięcia przewodu kill z VDD5 (wcześniejsza propozycja VDD3/5 dawałaby progi nieratiometryczne). **Czego nie robi:** wejścia nie znoszą napięcia ponad V+ + 0,3 V bez prądu klamry — przetarcie do akumulatora: prąd ≤ 0,22 mA (≤ 1 mA z karty), wynik nieokreślony, odcina ścieżka 2 (B.1.3); brak wewnętrznej histerezy; nie pracuje w uśpieniu. **Próg tranzystorowy odrzucony 3.12.2026:** rozrzut VBE w −40…+125 °C nie mieścił górnego progu w wymaganym przedziale (`scripts/kill_okno.py`). Dostępność — O-063 |
| **Podciągnięcie drabinki kill switcha** | rezystor | — | — | **Z VDD5 (szyna wewnętrzna), nigdy z VSOUT1** (reguła 1.11.2026): kill switch nie może zależeć od zasilania czujników w wiązce. Wariant Hall czujnika wału (zworka, rozdz. 2.4) potrzebuje zasilania — źródło do rozstrzygnięcia przy wariancie Hall: VSOUT1 (zwarcie w wiązce innego czujnika gasi silnik) albo VDD5 (brak ochrony przed zwarciem do akumulatora) |
| **Klucz masy cewki przekaźnika rozrusznika** | Nexperia **BUK9Y15-100E** (Q5202, ✅ zatwierdzony przez Pawła 8.12.2026) + bramka TI SN74ACT10-Q1 (U5202; 74HCT10-Q100 zatwierdzona przez Pawła 8.12.2026, zamieniona 22.12.2026 — termin 24 tyg.) + TVS SMCJ24AQ (D5204, ✅ 8.12.2026) + przesuwnik onsemi BVSS138L (Q5201), arkusz 5.2 | BUK9Y15-100E,115 (LFPAK56); SN74ACT10QPWRG4Q1 | AEC-Q101 / automotive -Q1, produkcja | 100 V, ≤ 15 mΩ przy 5 V; ≤ 1,3 W przez 5 s przy 6 A; VDS przy otwarciu ≤ 67 V (`scripts/rozrusznik.py`). Zamknięty tylko przy **fizycznie wciśniętym przycisku START** (osobny przewód START_SW, 8.12.2026) i RUN z komparatora ścieżki 1 **i poleceniu procesora** (ECU-SAF-022, poprawki 1.11.2026 i 8.12.2026). Sygnał przycisku idzie w trzy miejsca: wejście WAKE transceivera, wejście procesora, ten klucz **Obciążenie (O-029, 11.11.2026): cewka fabrycznego przekaźnika rozrusznika, 2–5 A przez ≤ 5 s** (typowo 3–6 Ω; Beta do pomiaru, Z25) — nie ~0,3 A, jak zakładano. **Gaszenie: dioda + Zener ~24 V na płytce między dwoma pinami cewki** (decyzja Pawła; wykonanie 8.12.2026: PNE20030EP-Q + TVS SMCJ24AQ — do zatwierdzenia; dobrane na granicę wyjścia ≤ 6 A, ≤ 200 mH, bez pomiaru cewki — Z53) — chroni oba klucze niezależnie od tego, który otworzy się pierwszy, i skraca czas puszczania przekaźnika (styki ~100 A, mniejsze ryzyko sklejenia) |
| **Kwarc LSE** | 32,768 kHz | **Micro Crystal CM7V-T1A-32.768kHz-7pF-20PPM-TB-QA** (arkusz 2.1, 29.11.2026; napęd LSEDRV = 10) | AEC-Q200 | Zegar RTC — znaczniki czasu w logach, motogodziny (decyzja Pawła 3.11.2026). LSI ma rozrzut rzędu procent, a errata ES0430 (2.2.4) opisuje jego niestabilność przy taktowaniu RTC. Piny PC14/PC15; PC13 tylko jako wejście wolnozmienne — USB_DET od 12.12.2026 (errata ES0430 rev. 9 pkt 2.2.9) |
| Rezonator HSE | 8 MHz | **Abracon ABM8AIG-8.000MHZ-8-V1R-T** (CL 8 pF, gm_crit 0,51 mA/V ≤ 1,5; arkusz 2.1, 29.11.2026) | AEC-Q200, −40…+125 °C | Przy 10 000 obr/min błąd kwarcu ±50 ppm to ~0,3 µs ≈ **0,002° kąta wału** — kilkaset razy mniej niż tolerancje mechaniczne koła (0,5–1°). TCXO niepotrzebny |
| ~~Watchdog zewnętrzny TPS3430-Q1~~ | — | — | — | **Usunięty 1.11.2026** razem z przetwornicami i przełącznikiem obciążenia — watchdog i nadzór szyn w PMIC. TPS3430 nie nadzorował napięcia i odcinał wyjścia tylko przez reset procesora (`firmware.md` B.1.3) |
| **Domena podtrzymywana procesora (RTC, rejestry)** | Ogniwo CR2032 Li-MnO2 w gnieździe, **nieładowane** | ogniwo −40…+85 °C lub szerzej (Murata CR2032W, Panasonic CR2032A, Murata CR2032X); gniazdo **Renata SMTU2032-C** (decyzja Pawła 29.11.2026) | czas pracy najgorzej ≥ 5 lat przy 3 µA (ECU-PWR-012) | **Decyzja Pawła 29.11.2026 (zmienia O-066).** Ogniwo zasila domenę w uśpieniu i po całkowitym zaniku zasilania; przy pracy procesor przełącza domenę na VDD. Zachowuje RTC i rejestry: ślad bieżący (B.2.5.3), zatrzask K4, znacznik „ECU pracuje” (`firmware.md` B.4) — także po zimie z odłączonym akumulatorem. **Nie zasila procesora ani pamięci — nie daje czasu na żaden zapis**; migawka zapisywana przy następnym starcie. Dioda blokująca + rezystor (ładowanie ogniwa zabronione), firmware VBE = 0. Zastępuje superkondensator i stały stabilizator TPS7B8133 (bilans uśpienia −12,5 µA). Arkusz: rozdz. 4.7, schemat 1.3 |
| ~~Stały stabilizator domeny podtrzymywanej~~ — **odrzucony 29.11.2026** (domena z ogniwa, wiersz wyżej) | TI TPS7B81-Q1, 3,3 V | **TPS7B8133QDRVRQ1** (WSON-6 2×2) | AEC-Q100 Grade 1; TJ −40…150 °C | **Decyzja Pawła 4.11.2026.** PMIC w uśpieniu wyłącza 3,3 V, a stanu „3,3 V przy małym poborze” nie ma (STANDBY: wszystko wyłączone; ACTIVE: przetwornica, monitory i watchdog pracują). Stabilizator zasila z akumulatora wyłącznie pin VBAT procesora: RTC ciągły, póki akumulator jest podłączony. Pobór ≤ 4,5 µA. Arkusz: rozdz. 4.6 |
| Złącze główne | **J8101: TE AMPSEAL 35, piny złocone** — gniazdo kątowe 1-776163-1 (klucz 1, z uszczelką), wtyk 776164-1, styki 770854-3 / 770520-3 (**decyzja Pawła 20.12.2026**; arkusz 8.1) | TE: IP67 / IP6K9K po złożeniu, PS 108-1329 | −40…+125 °C (złoto), 17 A na styk, 250 VAC | **Bilans z etykiet arkuszy (`scripts/zlacze_bilans.py`): 38 obwodów, bez zapłonu 34** — B+ × 2, masa mocy × 2 (17 A na styk), **1 gniazdo zapasu**. Zmieszczenie w jednym złączu (decyzje Pawła 20.12.2026): Hall [opcja] na pinie VR+ (arkusz 4.1) i wspólny pin powrotu przycisków i masy HMI (arkusz 4.3); styki cynowane (8 A, B+ i masa po 3) nie mieszczą się. Wariant A z 19.12.2026 (Molex MX150 2 × 10 ×2) unieważniony — gniazda 34830-2002/-2003 wycofywane (Mouser: End of Life, PDN 12.03.2026). Odrzucone: Deutsch DRC i Amphenol ARC (za duże: 95 × 50 mm), AMPSEAL 35 + 8 (trzy złącza — za duże ECU), Superseal 1.0 / Amphenol ATS (7,5 A, przewód do 0,5 mm², wtyk TE 4-1437290-0 EOL), Molex CMC (za mało grubych styków), Deutsch Autosport (cena), Molex MX150 (wycofywane). Kwalifikacja — rozdz. 5 |
| **Złącze zapłonu** | **J3101: Molex MX150L 19427-0032** (2 × 2, cyna), wtyk 19418-0005 z CPA i styki 19420-0010 na przewód 18–22 AWG (**decyzje Pawła 19.12 i 20.12.2026**; arkusz 3.1) | UL 1977; bez prób USCAR-2 (Molex) — próba wibracyjna na prototypie | IP67, −40…+125 °C, **600 V**, próba izolacji 2200 V AC | **Decyzja Pawła 3.11.2026:** wysokie napięcie i impulsy prądu zapłonu fizycznie oddzielone od sygnałów. Wyjście na cewkę (CDI w A, TCI w B/C), uzwojenie wzbudzające, 2 × masa zapłonu. **ECU-IGN-027 (od 19.12.2026): napięcie znamionowe ≥ 500 V, probiercze ≥ 1 kV AC, na PCB ≥ 3,0 mm od pól spoza strefy WN (od 21.12.2026, napięcie projektowe 600 V)** — spełnione bez odstępstwa. Na innej krawędzi płytki niż J8101, przy strefie WN |
| **Przełącznik zasilania HMI** | P-MOSFET **Vishay SQS415ENW** (Q5401) + para NPN/PNP **PUMD3** (U5401) + PTC **MF-SM075-2** 0,75 A (F5401), arkusz 5.4 — ✅ decyzje Pawła 8.12.2026 (U5401) i 31.12.2026 (Q5401, F5401; do tego dnia BUK6M61-60P i MF-SM050-2; arkusz kwalifikacji: 3.2b) | SQS415ENW-T1_GE3 (PowerPAK 1212-8W); PUMD3,115 (SOT363) | AEC-Q101 (oba), produkcja | **Domyślnie załączony** (decyzja Pawła 3.11.2026, ECU-PWR-011): HMI zasilane także w uśpieniu, więc jego przyciski budzą system; pracujące ECU może odłączyć HMI (restart, zwarcie w kablu). **Od 8.12.2026:** gałąź mocy VBAT_IN (zwarcie kabla HMI poza zasilaniem logiki — SYS-COM-008); bramka do masy przez 470 kΩ (do 31.12.2026 2,2 MΩ), Zener 15 V bramka–źródło; PB1 wysoki → PUMD3 zwiera bramkę do źródła. Ochrona zwarciowa: PTC (zwarcie ≤ 49 A przez kilka ms, kryształ Q5401 ≤ 157 °C, Z56). Pobór w uśpieniu ≤ 0,3 µA przy 12,6 V i ≤ 1,6 µA przy 14,4 V wobec przydziału 5 µA (`scripts/hmi_zasilanie.py`). Inteligentny klucz odpada — pobiera mA w stanie załączenia |
| Złącze USB | USB-C 2.0, 16 styków | **GCT USB4720-03-A** (decyzja Pawła 21.12.2026), mid-mount SMT, uszczelka fabryczna | IP67 także bez wtyku; −30…+85 °C — **odstępstwo od SYS-ENV-004 (−40 °C) przyjęte przez Pawła 21.12.2026**; MSL 6 (wygrzewanie przed lutowaniem) | Bez zaślepki. Zamiennik −40…+85 °C: Same Sky UJ20-C-G-MSMT-TR-68 (IP68). Rezystory 5,1 kΩ na CC1 i CC2 (tryb urządzenia) — arkusz 6.2 |
| **Izolator USB** | **TI ISOUSB211-Q1** (U6202, arkusz 6.2) — ✅ zatwierdzony przez Pawła 12.12.2026 | ISOUSB211DPRQ1 (SSOP-28) | ✅ Active, motoryzacyjny, TA −40…+125 °C (SLLSFW6B 07.2026); dostępność -Q1 u 2 dystrybutorów — krok BOM (wersja przemysłowa ISOUSB211DPR: DigiKey, Mouser na stanie) | Izolacja galwaniczna USB (decyzja Pawła 12.12.2026, SYS-COM-016); V1OK → PC13 = obecność kabla. Arkusz kwalifikacji: rozdz. 6.5 |
| **Ochrona ESD USB** | **ST USBLC6-2SC6Y** (U6201, arkusz 6.2) — ✅ zatwierdzony przez Pawła 12.12.2026 | USBLC6-2SC6Y (SOT23-6L) | ✅ Active, AEC-Q101, Tj −40…+150 °C; TME na stanie | D+, D−, VBUS po stronie laptopa; 2,5 pF; ISO 10605 15 kV kontakt. Arkusz kwalifikacji: rozdz. 6.5 |
| **Diody serwisowe LED** (12, arkusz 9.1) | **ROHM SML-D15xW (C)** — żółtozielona M, żółta Y, pomarańczowa D, czerwona V; niebieska **SMLD12BN1W (C)** — ✅ zatwierdzone przez Pawła 21.12.2026 | SML-D15MWT86C, SML-D15YWT86C, SML-D15DWT86C, SML-D15VWT86C, SMLD12BN1WT86C (1608) | AEC-Q102 (ROHM), −40…+100 °C | ROHM: M i Y „Recommended” (program 20 lat), niebieska „Active”; Mouser 20.12.2026: D i V — „fabryka nie przyjmuje zamówień”, zapas 7820 i 753 szt., 53 tyg. — zakup sprawdzić w kroku BOM (O-063). Prąd 0,7–1,2 mA (`scripts/diody_serwisowe.py`) |
| Ochrona wejścia | TVS SMCJ22CA (od rew. F 2.12.2026; wcześniej SMCJ33CA), dioda Schottky'ego 100 V, PTC 0,5 A 60 V, rezystor 1 Ω + 4 × 10 µF (od 22.12.2026, decyzja Pawła; wcześniej 6) | dobrane 28.11.2026 (arkusz schematu 1.1); numery w O-063 | — | Patrz rozdz. 4.4 |

**8 kanałów PROFET** (od 16.11.2026, O-055 — światła na trzech kanałach): wentylator, przekaźnik rozrusznika, światła postojowe, światła mijania, światła drogowe, pompa paliwa, aux ×2 (aux 1 / aux 2 mogłyby w przyszłości zasilać moduły zewnętrzne na CAN — decyzja 2.10, poza zakresem projektu). W trybie świateł *LED z PWM* (ECU-AUX-005, 26.11.2026) kanał mijania zasila przednią lampę LED, a jasność ustawia osobne wyjście PWM; kanał drogowych jest wtedy wolny. **Od 7.12.2026 funkcje kanałów wybiera aplikacja (ECU-AUX-006)** — powyższe to przypisanie domyślne (OUT1 postojowe, OUT2 wentylator, OUT3 rozrusznik, OUT4 aux 1, OUT5 pompa [B/C] / aux 3 [A], OUT6 aux 2, OUT7 mijania, OUT8 drogowe; piny procesora wszystkich kanałów: `firmware.md` C.3); **OUT3 i OUT5 stałe** ze względu na blokady sprzętowe (arkusz 5.2).

### 3.1 Przydział pinów procesora STM32G474VET3 (O-028, 3.11.2026)

**Metoda:** wszystkie sygnały z dokumentacji (warianty A, B i C) przydzielone programem `scripts/piny_mcu.py` na danych pinów producenta (ST, `STM32_open_pin_data`, baza CubeMX). Wynik: **70 sygnałów na 84 użyteczne piny I/O, 14 wolnych**; **16.11.2026 dopisane ręcznie na wolne piny** (bez zmiany przydziału): czwarty PROFET (IN ×2, DEN, IS) i rezerwa czujnika prądu akumulatora — **75 sygnałów, 9 wolnych**; 25.11.2026 kod wariantu obsadzenia (PB2) — **76 sygnałów, 8 wolnych**; wszystkie peryferia mieszczą się jednocześnie.

**Ograniczenia przyjęte w przydziale:**
- USB zajmuje PA11/PA12, więc **FDCAN1 na PD0/PD1** (trzecia opcja, PB8/PB9, koliduje z BOOT0);
- **zapłon w wariancie A na TIM3** (decyzja Pawła 30.12.2026, te same piny); w B/C **zapłon i oba wtryskiwacze na różnych jednostkach czasowych HRTIM** (E, F, A) — niezależny licznik i okres dla każdej funkcji;
- sygnał wału z filtrem cyfrowym: kanał 1 MAX9926 → PC6 (A: TIM3_CH1; B/C: HRTIM EEV10), kanał 2 → PB5 (A: TIM3_CH2; B/C: EEV6, od 2.12.2026) — obie krawędzie wypustu w jednej bazie czasu;
- **PMIC na osobnej SPI3** (decyzja Pawła 3.11.2026) — usterka magistrali czujników nie zablokuje obsługi watchdoga;
- **PB8-BOOT0 i NRST nieużywane jako GPIO; PC13 tylko jako wejście wolnozmienne** (errata ES0430 rev. 9 pkt 2.2.9, w starszych zapisach 2.2.8 — zbocza na PC13 gubią kilka taktów kwarcu LSE; od 12.12.2026 USB_DET, kilka zboczy na sesję USB); PB4 (NJTRST) użyty jako GPIO — debug wyłącznie przez SWD (errata 2.2.1);
- piny BTS7008-2EPA (IN, DEN, DSEL, IS, OUT) **sprawdzone z kartą Rev. 1.20 (rys. 4) 26.12.2026** — wyjścia były zamienione, poprawione w arkuszu 5.1 rew. G; nowe piny procesora 4 kanałów — decyzja Pawła 26.12.2026.

| Pin | Nr | Funkcja | Peryferium |
|---|---|---|---|
| PF0-OSC_IN | 12 | Kwarc 8 MHz | RCC_OSC_IN |
| PF1-OSC_OUT | 13 | Kwarc 8 MHz | RCC_OSC_OUT |
| PC14-OSC32_IN | 8 | Kwarc 32,768 kHz — RTC (decyzja 3.11.2026) | RCC_OSC32_IN |
| PC15-OSC32_OUT | 9 | Kwarc 32,768 kHz | RCC_OSC32_OUT |
| PA14 | 77 | SWD | SYS_JTCK-SWCLK |
| PB3 | 90 | SWO — śledzenie SWV, złącze SWD (arkusz 2.1, 29.11.2026) | SYS_JTDO-SWO |
| PA13 | 76 | SWD — programowanie bootloadera (ECU-BTL-006) | SYS_JTMS-SWDIO |
| PA11 | 72 | USB-C | USB_DM |
| PA12 | 73 | USB-C | USB_DP |
| PC6 | 65 | Sygnał wału — kanał 1 MAX9926 (płat krawędzi natarcia) albo Hall — start timera zapłonu (ECU-IGN-023); EEV z filtrem cyfrowym | A: TIM3_CH1; B/C: HRTIM1_EEV10 |
| PB5 | 92 | Sygnał wału — kanał 2 MAX9926 (płat krawędzi spływu, odwrócona polaryzacja; decyzja Pawła 2.12.2026, arkusz 4.1); EEV z filtrem cyfrowym | A: TIM3_CH2; B/C: HRTIM1_EEV6 |
| PC8 | 67 | Impuls bramki tyrystora (A) / sterowanie drivera TCI (B/C) — przez bramkę AND; timer E | A: TIM3_CH3; B/C: HRTIM1_CHE1 |
| PB7 | 94 | Przechwycenie rzeczywistego wyzwolenia (ECU-IGN-024); B/C: rzeczywiste sterowanie bramki TCI (TCI_GON przez R3417, zatwierdzone 6.12.2026, arkusz 3.4) | A: TIM3_CH4; B/C: HRTIM1_EEV3 |
| PC7 | 66 | TLE9104 IN1 — wtryskiwacz 1 (B/C); timer F | HRTIM1_CHF2 |
| PA8 | 69 | TLE9104 IN2 — wtryskiwacz 2 (B/C); timer A | HRTIM1_CHA1 |
| PD4 | 86 | Faza wałka — rezerwa 4T | TIM2_CH2 |
| PD0 | 82 | TJA1043 RXD (FDCAN1; PA11/PA12 zajęte przez USB) | FDCAN1_RX |
| PD1 | 83 | TJA1043 TXD | FDCAN1_TX |
| PA6 | 28 | Pamięć S25FL128L | SPI1_MISO |
| PA7 | 29 | Pamięć S25FL128L | SPI1_MOSI |
| PA5 | 27 | Pamięć S25FL128L (pamięć logów) | SPI1_SCK |
| PB14 | 53 | jw. | SPI2_MISO |
| PB15 | 54 | jw. | SPI2_MOSI |
| PF10 | 11 | AIS2IH, KP464, TLE9104 (B/C) | SPI2_SCK |
| PE1 | 98 | Prędkość koła — przechwytywanie timera | TIM17_CH1 |
| PC11 | 80 | PMIC | SPI3_MISO |
| PC12 | 81 | PMIC | SPI3_MOSI |
| PC10 | 79 | PMIC — osobna magistrala (decyzja 3.11.2026) | SPI3_SCK |
| PE12 | 43 | Temperatura powietrza | ADC3_IN16, ADC4_IN16 |
| PC0 | 15 | A: napięcie kondensatora zapłonowego, ciągła konwersja (ECU-IGN-028); B/C: prąd cewki z bocznika R3501 (arkusz 3.5, decyzja Pawła 6.12.2026) | ADC1_IN6, ADC2_IN6 |
| PC1 | 16 | Temperatura cieczy | ADC1_IN7, ADC2_IN7 |
| PC4 | 30 | Napięcie uzwojenia wzbudzającego (ECU-SAF-021); synchronizacja, prędkość wału i kierunek obrotu (ECU-IGN-013, -014, -019) | ADC2_IN5 |
| PD8 | 55 | Pozycja biegu MLX90316 | ADC4_IN12, ADC5_IN12 |
| PE13 | 44 | PROFET 1 — prąd (IS) | ADC3_IN3 |
| PD13 | 60 | PROFET 2 — prąd (IS) | ADC3_IN10, ADC4_IN10 |
| PE14 | 45 | PROFET 3 — prąd (IS) | ADC4_IN1 |
| PB12 | 51 | PROFET 4 — prąd (IS) (16.11.2026) | ADC1_IN11, ADC4_IN3 |
| PB13 | 52 | Prąd akumulatora — rezerwa, opcja (ECU-AUX-003) | ADC3_IN5 |
| PB2 | 34 | Kod wariantu obsadzenia A/B/C (ECU-SAF-033, 25.11.2026) | ADC2_IN12 |
| PE7 | 38 | Drabinka kill switcha (B.2.5.1) | ADC3_IN4 |
| PE9 | 40 | NTC przy bloku CDI (ECU-SAF-020) | ADC3_IN2 |
| PE11 | 42 | NTC w sekcji mocy | ADC3_IN15, ADC4_IN15 |
| PE8 | 39 | Rezerwa B/C — czujnik ciśnienia (O-060) | ADC3_IN6, ADC4_IN6 |
| PD9 | 56 | PMIC DIAG_OUT — m.in. niezależne odniesienie VMON_BG 2,5 V i drugie drogi pomiaru szyn (O-025) | ADC4_IN13, ADC5_IN13 |
| PA4 | 26 | TPS (B/C) | ADC2_IN17 |
| PE15 | 46 | Napięcie akumulatora | ADC4_IN2 |
| PD14 | 61 | Szyna VDD5 (ECU-PWR-008a) | ADC3_IN11, ADC4_IN11 |
| PC2 | 17 | Zasilanie czujników VSOUT1 (ECU-PWR-008b) | ADC1_IN8, ADC2_IN8 |
| PE0 | 97 | AIS2IH — przerwanie danych | GPIO |
| PD15 | 62 | Odczyt zwrotny ścieżki 2 kill (KILL_CMP_FB, ECU-SAF-021/024) | GPIO |
| PD7 | 89 | CS AIS2IH | GPIO |
| PD5 | 87 | CS pamięci S25FL128L | GPIO |
| PF2 | 19 | CS KP464 | GPIO |
| PD6 | 88 | CS PMIC | GPIO |
| PD2 | 84 | CS TLE9104 (B/C) | GPIO |
| PB1 | 33 | Odłączenie zasilania HMI (ECU-PWR-011) | GPIO |
| PE5 | 4 | Odczyt zwrotny ENDRV | GPIO |
| PE4 | 3 | PMIC ERROR/WDI — sygnał usterki procesora (watchdog w trybie pytanie–odpowiedź po SPI3, O-012) | GPIO |
| PB11 | 50 | PROFET 1 — DEN | GPIO |
| PB6 | 93 | PROFET 2 — DEN | GPIO |
| PA0 | 20 | PROFET 3 — DEN | GPIO |
| PA10 | 71 | PROFET 4 — DEN (16.11.2026) | GPIO |
| PB0 | 32 | PROFET — DSEL (wspólny) | GPIO |
| PF9 | 10 | PROFET — światła postojowe, OUT1 (zamiana z PD12, decyzja Pawła 26.12.2026) | GPIO |
| PD10 | 57 | PROFET — przekaźnik rozrusznika (× komparator ścieżki 2 × ENDRV) | GPIO |
| PD12 | 59 | PROFET — wentylator, OUT2 (zamiana z PF9, decyzja Pawła 26.12.2026) | GPIO |
| PE10 | 41 | PROFET — pompa (B/C, × ENDRV) | GPIO |
| PC3 | 18 | PROFET — aux 1 | GPIO |
| PC5 | 31 | PROFET — aux 2 | GPIO |
| PA1 | 21 | PROFET — światła drogowe, OUT8 (zamiana z PB9, decyzja Pawła 26.12.2026) | GPIO |
| PA9 | 70 | Dioda serwisowa RUN, aktywna stanem wysokim (2.12.2026, rozdz. 3.5) | GPIO |
| PA15 | 78 | Dioda serwisowa ERR, aktywna stanem niskim (2.12.2026, rozdz. 3.5) | GPIO |
| PB10 | 47 | Dioda serwisowa IGN, aktywna stanem wysokim (2.12.2026, rozdz. 3.5) | GPIO |
| PB4 | 91 | **A:** sterowanie ładowaniem kondensatora CDI (EXC_CHG_EN): stan niski = zwarcie uzwojenia wzbudzającego kluczem Q3103 (decyzja Pawła 3.12.2026, arkusz 3.1); od 30.12.2026 przełączany w każdym obrocie — ładowanie do 250 V (`firmware.md` C.1.5); w resecie podciągnięcie (NJTRST + 10 kΩ) = ładowanie dozwolone. **B/C:** zezwolenie silnego wyłączenia (zamierzonej iskry) TCI przez R3415 0 Ω, ściągnięcie 4,7 kΩ (arkusz 3.4, decyzja Pawła 6.12.2026); R3121 nieobsadzony | GPIO |
| PB9 | 96 | PROFET — światła mijania, OUT7 (zamiana z PA1, decyzja Pawła 26.12.2026) | GPIO |
| PA2 | 22 | Wyjście PWM jasności lampy LED (26.11.2026, ECU-AUX-005) | TIM5_CH3 / TIM15_CH1 |
| PA3 | 25 | Odczyt zwrotny linii PWM lampy (26.11.2026) | ADC1_IN4 |
| PE3 | 2 | Przycisk START | GPIO |
| PE6 | 5 | Odczyt zwrotny ścieżki 1 kill (THRESH_FB) | GPIO |
| PE2 | 1 | TJA1043 EN | GPIO |
| PC9 | 68 | TJA1043 ERR_N (pull-up wewn.) | GPIO |
| PC13 | 7 | Obecność kabla USB (USB_DET) — V1OK izolatora ISOUSB211-Q1, stan wysoki = kabel włożony (decyzja Pawła 12.12.2026, arkusz 6.2) | GPIO |
| PD3 | 85 | TJA1043 STB_N (bez rezystora — Z16) | GPIO |
| PD11 | 58 | TLE9104 EN — żądanie MCU (× komparator ścieżki 2 × ENDRV) | GPIO |

**Wolne: brak (od 12.12.2026).** PC13 przydzielony do USB_DET (decyzja Pawła 12.12.2026) — wejście wolnozmienne: zbocze tylko przy włożeniu/wyjęciu kabla i starcie ECU, więc errata LSE daje < 1 ms błędu zegara na dobę (`scripts/usb.py` p. 5). Wcześniej (3.12.2026) PC13 był jedynym wolnym pinem (PB3 zajęty przez SWO — arkusz 2.1). PB4 zwolniony 3.12.2026 (podciągnięcie kontaktronu stałe) i tego samego dnia przydzielony do EXC_CHG_EN (arkusz 3.1). Zmiany ręczne 2.12.2026 (arkusz 2.2 rew. B), poza wynikiem `scripts/piny_mcu.py`: PA9, PA15, PB10 — diody serwisowe (rozdz. 3.5); PB5 — kanał 2 MAX9926 (krawędź spływu, arkusz 4.1); PROFET świateł mijania z PB5 na PA1. **Nazwy sieci pinów — arkusz schematu 2.2** (29.11.2026); kontrola schematu porównuje porty i numery z danymi ST. Numery wyprowadzeń z bazy CubeMX (`STM32_open_pin_data`).


**Do zrobienia przy schemacie:** odtworzenie przydziału w projekcie CubeMX (konfiguracja zegarów, DMA, wyzwalaczy ADC z HRTIM) i potwierdzenie rewizji krzemu (Z, Y albo X) przy zakupie — od niej zależy lista obowiązujących obejść (`firmware.md` I).

---

### 3.2 Tyrystor AC-CDI ST TN3050H-12GY-TR — arkusz kwalifikacji (9.11.2026, O-003)

**Status: arkusz kompletny z karty ST (Rev 3, wrzesień 2019). Przyjęty — decyzja Pawła 9.11.2026.** Odrzucony: Vishay VS-12TTS08SLHM3 (AEC-Q101, ale 800 V, 150 V/µs, 100 A/µs, złącze do 125 °C).

| # | Pole | Wartość | Źródło |
|---|---|---|---|
| 1 | Numer zamówieniowy | **TN3050H-12GY-TR** — D²PAK, taśma 1000 szt. | karta s. 9 |
| 2 | Cykl życia | **Active** („in volume production”), sprawdzone 9.11.2026 | strona produktu ST; OEMsecrets |
| 3 | Kwalifikacja | **AEC-Q101** | karta s. 1; strona ST („Automotive Grade”) |
| 4 | Temperatura | Tj −40…+150 °C — obejmuje SYS-ENV-003 i wnętrze obudowy | karta s. 2 |
| 5 | Zasilanie i pobór | Brak zasilania. Upływ ≤ 5 mA przy VDRM i Tj 150 °C — przy realnej temperaturze i napięciu pomijalny wobec łańcucha rozładowującego; w uśpieniu kondensator rozładowany, upływ 0 | karta s. 2 |
| 6 | Pin sterujący i stan bez sterowania | Bramka bez wewnętrznego rezystora. **IGT 10–50 mA, VGT ≤ 1,3 V** (25 °C, VD 12 V, RL 33 Ω). **VGD ≥ 0,2 V** przy Tj 150 °C, 2/3 VDRM. **VRGM 5 V** — ujemny przerzut z kondensatora sprzęgającego ogranicza dioda rozładowująca. Bez sterowania wyłączony, o ile narastanie napięcia < 1000 V/µs i napięcie < VDRM; zewnętrzny rezystor bramka–katoda | karta s. 2 |
| 7 | Zanik szyn | Nie zależy od zasilania ECU. Raz załączony przewodzi, dopóki prąd anody > IH (≤ 100 mA) | karta s. 2 |
| 8 | Limity ochron | **Narastanie napięcia ≥ 1000 V/µs** (VD = 2/3 VDRM, bramka rozwarta, Tj 150 °C). **Narastanie prądu 200 A/µs** (IG = 2 × IGT, tr ≤ 100 ns, f = 50 Hz, Tj 150 °C) — **przy 167 Hz (10 000 obr/min) karta nie podaje**. ITSM 300 A (10 ms), I²t 450 A²s, IGM 8 A, PG(AV) 1 W, tq 150 µs typ. | karta s. 2 |
| 9 | Zakresy wobec wymagań | VDRM 1200 V wobec progu ogranicznika ładowania ≤ 720 V (60 % VDRM, ECU-IGN-034). Narastanie prądu = napięcie kondensatora / indukcyjność obwodu rozładowania — przy 600 V wymaga ≥ 3 µH (Z22); dla diody D3107 cewka ≥ 30 µH (Z55). Impuls rozładowania rzędu µs — I²t o rzędy wielkości poniżej limitu. **IH ≤ 100 mA:** gdy prąd uzwojenia wzbudzającego przekracza IH, tyrystor przewodzi do końca półokresu, jak w fabrycznym CDI — ładowanie wraca w następnym półokresie (Z14) | karta s. 2 |
| 10 | **Czego NIE robi** | (1) **Nie wyłącza się bramką** — przewodzi, aż prąd spadnie poniżej IH. (2) **Nie ogranicza napięcia kondensatora** — przy pominiętych iskrach chroni go wyłącznie ogranicznik ładowania (ECU-IGN-034). (3) **IGT przy −40 °C karta podaje tylko krzywą względną** (rys. 10) — impuls bramki liczony z odczytu krzywej. (4) Nie jest odporny na szybsze zakłócenia niż 1000 V/µs — przewód cewki sprzęga je przez kondensator wprost na anodę; obwód RC i test ESD (ECU-IGN-035) | karta s. 2, 5 |
| 11 | Dostępność | TME, Mouser — nie potwierdzone; **Farnell — w ofercie**; DigiKey — pozycje 6677807/6677808, stan nie sprawdzony | OEMsecrets, wyszukiwanie 9.11.2026 |

**Sterowanie bramką (wynika z karty):** impuls **≥ 2 × IGT maks. w −40 °C** (odczyt z rys. 10), narastanie **≤ 100 ns** — warunek, przy którym obowiązuje 200 A/µs. Z bramki AND (logika 5 V) wymaga to **tranzystora wzmacniającego zasilanego z VDD5** z lokalnym kondensatorem magazynującym. **Kondensator sprzęgający zostaje za tranzystorem** — ECU-IGN-005 (zawieszone wyjście = najwyżej jedna iskra) bez zmian. Zanik VDD5 = brak impulsu = brak iskry. **Wymiarowanie przy VDD5 = 4,50 V** — dolna granica pracy (O-044, `firmware.md` B.2.4).

**Rezystor bramka–katoda:** rzędu 100–220 Ω — zakłócenie musiałoby wymusić ~1–2 mA, żeby przekroczyć VGD 0,2 V; strata impulsu bramki ≤ 13 mA. Wartość przy schemacie.

### 3.2a Blok AC-CDI — elementy arkusza 3.1 (3.12.2026)

Pola arkusza kwalifikacji (zasada #18) dla elementów istotnych dla bezpieczeństwa albo ustalających próg; dostępność u ≥ 2 dostawców — O-063. Obliczenia: `scripts/blok_cdi.py`.

| Element | Numer, kwalifikacja | Parametry wobec projektu (karta) | Stan bez sterowania, zanik szyn | Czego NIE robi |
|---|---|---|---|---|
| **Q3103 — klucz kill** | Infineon **IPBE65R145CFD7A**, D²PAK-7, AEC-Q101 (karta Rev 2.1), Tj −40…+150 °C | 650 V > 380 V (zapas procesora) i > 355 V (ogranicznik); RDS(on) ≤ 145 mΩ przy VGS 10 V; VGS(th) 3,5–4,5 V; VGS ±20 V; IDSS ≤ 30 µA przy 650 V; dv/dt 120 V/ns; EAS 85 mJ; dioda ciała VSD 1,1 V typ. przy 8,5 A; strata w pracy ≤ 0,99 W, w STOP ≤ 0,62 W przy 2,2 A (uzwojenie daje prąd tylko w jedną stronę — D3102 w szeregu); pad na płytę Al (Z54) | bramka: 100 kΩ + 10 nF do źródła → wyłączony; zasilanie bramki z VBAT_PROT tylko przy VDD5 → uśpienie i zanik VDD5 = rozwarty; zanik VDD3_3 = KILL_EN1 niski = zwarty | (1) nie pracuje bez VDD5 i VBAT — zanik zasilania pokrywa bramka AND; (2) przy VBAT 7 V VGS 6,9 V — przewodzenie 2,5 A tylko z wykresów 7 i 9 karty (do potwierdzenia, O-063); (3) nie ogranicza napięcia kondensatora sam z siebie — robi to procesor (ECU-IGN-041, próg 380 V) |
| **Q3102 — klucz ogranicznika** | ST **TN3050H-12GY-TR** (rozdz. 3.2) | 1000 V/µs ≥ 2 × 230 V/µs; IH ≤ 100 mA — przewodzi do końca półokresu; strata 0,46 W przy 1,7 A, 0,60 W przy 2,2 A (gdy ogranicznik działa w każdym obrocie — tylko przy usterce) | zasilanie bramki z kondensatora przez TVS — bez ECU | nie wyłącza się bramką; nie chroni przed rozwarciem własnej bramki (zapas — procesor przez Q3103, ECU-IGN-041) |
| **D3103, D3104 — próg ogranicznika** | Bourns **SMBJ130A-Q**, SMB, AEC-Q101 (od 22.12.2026 zamiast Littelfuse TPSMB130A-VR — tylko szpule; dane VBR/VC te same) | VBR 144–159 V przy 1 mA (każdy), αT przyjęte 0,108 %/K (Z63), VC 209 V przy 2,9 A → próg 289–323 V w 25 °C, **270–355 V w −40…+125 °C** | bierne | nie trzymają ±10 % w całym zakresie temperatur — okno 270–355 V w temperaturze przyjęte (decyzja Pawła 3.12.2026) |
| **D3101 — dioda ładująca** | Vishay **BYG23MHM3_A/H**, SMA, AEC-Q101 | 1000 V, 1,5 A, IFSM 30 A, trr 75 ns, lawinowa ER 20 mJ; strata ≤ 0,18 W | bierna | nie ogranicza prądu ładowania (robi to uzwojenie); prąd powrotny po iskrze przejmuje D3107 |
| **D3102 — dioda w szeregu z uzwojeniem** (od 31.12.2026, O-081; wcześniej S3M do masy) | Taiwan Semiconductor **HS3MH**, SMC, AEC-Q101 (karta A2102) | 1000 V, 3 A, trr 75 ns, VF ≤ 1,7 V przy 3 A, Tj ≤ 150 °C; strata 1,22 W przy 1,7 A, 1,64 W przy 2,2 A → złącze ≤ 137 °C wobec przyjętych 140 °C (Z54) | bierna; przerwa = brak ładowania i brak iskry; zwarcie = ładowanie tylko do ok. 4500 obr/min | najgorętszy element bloku; **wolna dioda (S3M) się nie nadaje** — na przewodzie do −870 V (`scripts/drgania_uzwojenia.py`) |
| **R3122, R3123, C3111 — tłumik na wejściu uzwojenia** (31.12.2026) | 2 × 7,5 kΩ Panasonic ERJ-P08F7501V (1206) + 1 nF 1 kV KEMET C1206X102JDGACAUTO | przewód uzwojenia ≤ 517 V wobec 600 V przy 10 000 obr/min (bez tłumika 593 V); strata 0,13 W | bierny | — |
| **D3107 — dioda przy cewce** (31.12.2026, jak w fabrycznym CDI) | Vishay **S3MHE3_A/I**, SMC, AEC-Q101 | 1000 V, IFSM 100 A; po iskrze przejmuje prąd cewki: 44–51 A przy cewce Bety, 70 A przy 30 µH, 96 A przy 355 V (usterka); strata ≤ 1,7 W z cewką Bety, złącze ≤ 142 °C | bierna; przerwa = prąd wraca przez D3101 | — |
| **C3101 ‖ C3102 — kondensator zapłonowy** | **2 × 1,2 µF = 2,4 µF ±10 %**, KEMET **F862DU125K310ZLH0J** (X2 310 V AC / 630 V DC, polipropylen, AEC-Q200, raster 22,5 mm, 26 × 13 × 22 mm; karta F3092) — decyzja Pawła 30.12.2026; wcześniej 2 × 0,47 µF R76 | 630 V > szczyt pojedynczej usterki 442 V (ECU-IGN-041); dU/dt ≤ 44 V/µs wobec 200 V/µs z karty, także z cewką 30 µH przy 355 V; prąd 1,0 A skutecznie i 19 mW na sztukę (tan δ ≤ 0,2 %); −40…+110 °C; energia 75 mJ (62–90 mJ), jak fabryczne CDI (ok. 78 mJ) | rozładowanie przez R3104–R3106 (4,7 s do 60 V z progu ogranicznika, także przy rozpiętym złączu cewki) | te same otwory co R76; stojąco, klejone (drgania). Największe elementy płytki. Dopuszczony zamiennik: TDK B32653A4105J 1 µF 400 V (energia 62 mJ, oba naraz) |
| **Rezystory WN** — R3104–R3106 (rozładowanie), R3301–R3305, R3311–R3315 (pomiary) | KOA **HV73V2B** (1206, AEC-Q200): HV73V2BTTD3303F (330 kΩ 1 %, rozładowanie), HV73V2BTTD1004D (1,00 MΩ 0,5 %) | 800 V roboczo, 1200 V przeciążenie; ±100 ppm/K (100 k–1 M); 0,33 W; przy 1500 V w łańcuchu pomiarowym 300 V na rezystor | bierne | współczynnik napięciowy nie podany w karcie — Z47; powyżej 1 MΩ tolerancja tylko 1 % i TCR na zimno ±200 ppm/K — dlatego 1,00 MΩ |
| **D3106 — ograniczenie VGS** | onsemi **SZBZX84C15LT1G** (AEC-Q101; od 22.12.2026 zamiast Nexperia BZX84-C15-Q) | 13,8–15,6 V przy 5 mA; ≤ 2 mA przy VBAT 35 V | bierna | — |

**Okna i stany:** RUN — Q3103 wyłączony (KILL_EN1 wysoki i EXC_CHG_EN wysoki), uzwojenie ładuje kondensator przez D3102 i D3101, Q3102 zwiera nadwyżkę ponad próg. **W pracy procesor przełącza Q3103 w każdym obrocie:** krótkie zwarcie na początku impulsu, puszczenie — ładowanie do 250 V, potem znów zwarcie (`firmware.md` C.1.5). Kierunek obrotu widać z napięcia na przewodzie, przed D3102, bez zwierania. STOP albo zdjęte zezwolenie — Q3103 zwiera uzwojenie w ≤ 0,1 ms. **Bez dławika** — decyzja Pawła 3.12.2026; indukcyjność cewki mierzona oscyloskopem na prototypie (Z22).

### 3.2b Przełącznik zasilania HMI — Q5401, F5401 i R5401 (31.12.2026, decyzje Pawła)

Trzy wartości zmienione razem, na tych samych polach lutowniczych: płytka, Gerber i połączenia bez zmian. Obliczenia: `scripts/hmi_zasilanie.py` p. 5.

**Powód.** Bezpiecznik 0,5 A trzymał na gorąco 236 mA, a HMI brał do 236 mA (od 2.01.2027 do 291 mA przy 12,6 V). Większy bezpiecznik przepuszcza przy zwarciu większy prąd, a dawny tranzystor nie wytrzymywał nawet obecnego: przy najgorszych egzemplarzach kryształ przekraczał 175 °C. Stąd tranzystor o prawie czterokrotnie mniejszym oporze i mniejszy rezystor bramki.

| Zwarcie kabla HMI przy 14,4 V, najgorszy egzemplarz i temperatura | Zwarcie w czasie pracy | Włączenie na zwarty kabel |
|---|---|---|
| **SQS415ENW, 0,75 A, 470 kΩ (obecnie)** | **138 °C** | **157 °C** |
| SQS415ENW, 0,75 A, 2,2 MΩ | 138 °C | 231 °C ❌ |
| BUK6M61-60P, 0,5 A, 2,2 MΩ (do 31.12.2026) | 465 °C ❌ | 489 °C ❌ |

**Dlaczego 470 kΩ:** rezystor i pojemność bramki wyznaczają czas włączania. Nowy tranzystor ma bramkę 4,5 raza większą, więc przy 470 kΩ czas zostaje ten sam co dotąd (2,3 ms) — łagodny start HMI bez zmian. Dolną granicę wyznacza uśpienie: przy 100 kΩ pobór wynosiłby 6,2 µA wobec przydziału 5 µA.

| Pole | Q5401 — tranzystor | F5401 — bezpiecznik samoczynny (PTC) |
|---|---|---|
| 1. Numer | Vishay **SQS415ENW-T1_GE3** (PowerPAK 1212-8W) | Bourns **MF-SM075-2** |
| 2. Status 31.12.2026 | „Active” (DigiKey); strona Vishay statusu nie podaje ⚠️ | „Active” (DigiKey) |
| 3. Kwalifikacja | „AEC-Q101 qualified” z przypisem „Parametric verification ongoing” (karta 77427 Rev. C, s. 1) ⚠️ | „Compliant with AEC-Q200 Rev-D” (REV. AA, s. 1) |
| 4. Temperatura | złącze −55…+175 °C (s. 1) | −40…+85 °C (s. 1) |
| 5. Prąd i opór | ≤ 16,1 mΩ przy −10 V, ≤ 23 mΩ przy −4,5 V, ≤ 27 mΩ przy 175 °C (s. 1, 2); upływ ≤ 1 µA, ≤ 50 µA przy 125 °C | trzyma 0,75 A, działa przy 1,5 A (23 °C); 0,23–1,0 Ω (s. 1) |
| 6. Stan bez sterowania | bramka przez R5401 do masy: **załączony** | nie dotyczy |
| 7. Zanik zasilania | wyłączony, gdy napięcie akumulatora spadnie poniżej progu bramki (1,5–2,5 V) | wraca sam po ostygnięciu |
| 8. Granice | −40 V, bramka ±20 V, 64 A przez ≤ 300 µs, 2,4 K/W do pola (s. 1); wykres Zth (s. 6) | 30 V, 80 A (s. 1); prąd trzymania w temperaturze (s. 4) |
| 9. U nas | ≤ 33,8 V w szczycie; zwarcie ≤ 49 A przez kilka ms | 372 mA przy 83 °C wobec ≤ 291 mA HMI (od 2.01.2027 z głośniczkiem) |
| 10. Czego nie robi | nie ogranicza prądu zwarcia; nie zgłasza zwarcia; **nie nadaje się do lutowania grotem** (s. 1, przypis f) — gorące powietrze albo płyta grzejna | nie działa natychmiast; nie odcina całkiem (zostaje mały prąd, aż zwarcie zniknie); po zadziałaniu nie wytrzyma trwale ponad 30 V |
| 11. Dostępność 31.12.2026 | Mouser 3300 (sprawdził Paweł), DigiKey 14 854; TME 0 | TME 4335, DigiKey 21 635 |

**R5401:** Panasonic ERJ-3EKF4703V (470 kΩ 1 %, 0603, AEC-Q200) — TME 2957; odpowiednik Yageo ma w TME stan 0.

**Pasowanie obudowy (Vishay 64614 Rev. B wobec pól LFPAK33 na płytce):** te same numery wyprowadzeń i raster 0,65 mm. Przy największych wymiarach i przesunięciu 0,1 mm żadna metalowa część nie leży nad miedzią innej sieci.

**Do potwierdzenia na stole:** zwarcie kabla HMI (T-PWR-011, Z56). Wykres bezpiecznej pracy na s. 5 karty Vishay jest ostrożniejszy niż wykres cieplny na s. 6, z którego liczone są temperatury.

### 3.3 Obsadzenie wariantowe wspólnej PCB (11.11.2026, odtworzone 25.11.2026, O-064)

Jedna płytka dla A/B/C (rozdz. 1); różnią się obsadzeniem i obudową.

| Blok | A (gaźnik, AC-CDI) | B (TPI) | C (TBI) | Uwagi |
|---|---|---|---|---|
| Blok AC-CDI: tyrystor TN3050H, kondensator, ogranicznik ładowania (własny tyrystor), klucz kill MOSFET (arkusz 3.1, 3.12.2026) | ✔ | — | — | rozdz. 3.2 |
| **Stopień TCI:** IGBT STGB25N40LZAG (D²PAK) + miękkie wyłączenie, ograniczenie prądu, sprzętowy limit czasu ładowania — **arkusze 3.4, 3.5** (wszystkie elementy) | — | ✔ | ✔ | rozdz. 3.4 (O-065); miejsce pod kontakt termiczny z obudową B/C |
| Współdzielone piny i węzły zapłonu (6.12.2026): **R3415** 0 Ω PB4 → TCI; **R3121** podciągnięcie EXC_CHG_EN (3.1); **R3510** bocznik → PC0; **R3301–R3305** łańcuch WN PC0 (3.3); **R3417** TCI_GON → PB7; **R3251** impuls tyrystora → PB7 (3.2); U3242, C3242–C3245, Q3241, Q3242, D3241, R3244–R3250 — impuls bramki tyrystora (3.2) | R3121, R3301–R3305, R3251 i impuls tyrystora ✔; R3415, R3510, R3417 — | R3415, R3510, R3417 ✔; R3121, R3301–R3305, R3251 i impuls tyrystora — | jak B | R3306/R3307, C3301 (3.3), R3252 (3.2), U3241 z R3241–R3243 i C3241 (3.2) obsadzone we wszystkich wariantach |
| Kanał HRTIM zapłonu i piny złącza zapłonu | ✔ | ✔ | ✔ | wspólne, obsadzenie stopnia wariantowe (O-065 pkt 7) |
| Rezystor kodujący wariant (PB2, ECU-SAF-033) — R4413 | 3,32 kΩ | 10,0 kΩ | 30,1 kΩ | obsadzany razem ze stopniem zapłonu; okna rozłączne w najgorszym przypadku (`scripts/pomiary_wewn.py`, arkusz 4.4) |
| Wejście wału (zworka lutowana, 2.4; arkusz 4.1) | VR → MAX9926, oba kanały; R4106 obsadzony, ścieżka Halla nieobsadzona | jak A — czujnik indukcyjny (decyzja Pawła 4.12.2026, Z21) | jak A | ścieżka Halla (R4110–R4113, Q4110, D4110/D4111, C4111; R4106 i R4101 nieobsadzone, R4110 i D4110 tylko dla otwartego kolektora; Hall na pinie VR+ od 20.12.2026) — opcja dla motocykli spoza odniesienia, ECU-SEN-002 |
| Pomiar PC4 (arkusz 3.3) — wejście: pin uzwojenia wzbudzającego w złączu zapłonu | uzwojenie wzbudzające; R3316/R3317 i R3318 20,0 kΩ (1 : 751 ze znakiem, zero w VDDA/3); D3102, D3107 i tłumik obsadzone (arkusz 3.1) | **faza alternatora** — kierunek obrotu (O-074); R3316/R3317 **150 kΩ ERA-3AEB154V** (1 : 67,7); **D3102, D3107, tłumik R3122/R3123/C3111 i R3318 nieobsadzone** | jak B | te same pola lutownicze; R3311–R3315 (5 × 1,00 MΩ) i C3311 bez zmian; `scripts/pomiary_wn.py` pkt 5 (decyzja Pawła 5.12.2026) |
| Wejścia NTC z wiązki (arkusz 4.2) — R_PU | **jednakowo we wszystkich wariantach (8.12.2026):** PC1 ciecz 2,2 kΩ, PE12 powietrze 5,6 kΩ; w A czujnika powietrza brak | jak A | jak A | 0,1 %; krzywa czujnika wybierana w aplikacji; `scripts/wejscia_ntc.py` |
| Driver wtrysku TLE9104SH | — | ✔ | ✔ | EN = komparator ścieżki 2 × ENDRV, RESN = komparator ścieżki 1 (decyzja Pawła 1.11.2026) |
| Kanał PROFET pompy paliwa (× ENDRV) | aux | ✔ | ✔ | — |
| TPS (PA4) | dzielnik obsadzony, bez czujnika | ✔ | ✔ | ECU-SEN-003; bez rezystora do masy przy złączu (puste pole R4210 usunięte 23.12.2026): przerwę przewodu wykrywa dzielnik 47 k + 10 k; czujnik wymagający obciążenia ≤ 10 kΩ — tylko wejście biegu (R4207) |
| Ciśnienie (PE8) | — | rezerwa | rezerwa | O-060 |
| Dioda serwisowa HV z łańcuchem (arkusz 9.1: D9112, D9113, R9119–R9122) | ✔ | — | — | węzeł CAP_HV tylko w A (21.12.2026, krok BOM) |
| Pozostałe: PMIC, procesor, CAN, USB, PROFET-y, czujniki wspólne, HMI | ✔ | ✔ | ✔ | — |

**Budżet zasilania czujników VSOUT1 (Z18, Z28).** VSOUT1 PMIC ma 100 mA, ale jest zasilane z akumulatora: przy 16 V strata (16 − 5) V × I ≤ 0,6 W daje **≤ 50 mA**.

| Odbiornik | mA (przydział) | A | B/C |
|---|---|---|---|
| NTC cieczy i powietrza — podciągnięcia | 2 × 2,5 | ✔ | ✔ |
| Czujnik biegu MLX90316 | ≤ 12 | ✔ | ✔ |
| Podciągnięcie czujnika koła (stałe, 3.12.2026: R4310, D4310) | 2 | ✔ | ✔ |
| TPS | ≤ 10 | — | ✔ |
| Ciśnienie (rezerwa O-060) | ≤ 10 | — | ✔ |
| Czujnik Halla wału — opcja (motocykle odniesienia mają czujnik VR, 4.12.2026) | ≤ 8 | — | — |
| **Razem** | | **≤ 19 mA** | **≤ 39 mA** (≤ 47 mA z opcją Halla) |

W B/C zapas 11 mA (3 mA z opcją Halla) — każdy dodatkowy odbiornik na VSOUT1 w B/C wymaga osobnego zasilania albo rezygnacji z innego. Wartości przydziałów do potwierdzenia kartami czujników B/C.

### 3.4 Stopień zapłonu TCI [B/C] — IGBT ST STGB25N40LZAG, arkusz kwalifikacji i zasady zabezpieczeń (11.11.2026, odtworzone 25.11.2026, O-065)

**Decyzja Pawła 11.11.2026:** IGBT zapłonowy D²PAK z drugim źródłem w tym samym footprincie + zabezpieczenia dyskretne. **Odrzucone po przeszukaniu rynku:** ST VBG08H-E (aktywny, ale tylko rolki po 2500 szt., brak na stanie, ST zapowiada możliwe NRND; karta nie podaje AEC-Q100; brak limitu czasu ładowania; opadnięcie wejścia w trakcie miękkiego wyłączenia daje iskrę), onsemi FGBS3040E1-F085 (wycofany), ST VB525SP-E (wycofany), NXP MC33810 (koniec produkcji, ostatnie zamówienia 04/2027), onsemi FAD1100/1101A/1110 (po limicie czasu twarde wyłączenie = iskra), układy systemowe ST L9779WD, L9177A, Infineon TLE8888 (L9177A bez drivera zapłonu; pozostałe zastąpiłyby PMIC, MAX9926, TLE9104 i CAN — inna architektura). Referencyjny zestaw ST dla małych silników steruje cewkę zwykłym IGBT STGB25N40LZ.

| # | Pole | Wartość | Źródło |
|---|---|---|---|
| 1 | Numer zamówieniowy | **STGB25N40LZAG** — D²PAK, taśma. Zamienniki w tym samym footprincie: onsemi FGB3040G2-F085, ISL9V3040S3ST — **równoważność do sprawdzenia przy schemacie** | karta ST DocID030975 Rev 2 (09.2017) s. 1 |
| 2 | Cykl życia | **Active**, dostępność deklarowana do 07/2030, sprawdzone 11.11.2026 | strona produktu ST |
| 3 | Kwalifikacja | **AEC-Q101** | karta s. 1 |
| 4 | Temperatura | warunki tabel −40…175 °C, przechowywanie −55…175 °C | karta s. 3–4 |
| 5 | Zasilanie i pobór | Brak zasilania. Upływ ICES ≤ 20 µA (VCE 15 V, Tj 175 °C) | karta s. 4 |
| 6 | Pin sterujący i stan bez sterowania | Bramka „logic level”: VGE(th) **1,3–2,1 V** (1,05 V przy 175 °C); wewnętrzny RG 120 Ω, **RGE 11–22 kΩ — bramka niesterowana ściągnięta do emitera, IGBT wyłączony**; zabezpieczenie bramki 12–16 V | karta s. 4 |
| 7 | Zanik szyn | **Zanik sterowania w trakcie ładowania = szybkie wyłączenie przez RGE = iskra w przypadkowej chwili** — stąd zasada domyślnie uzbrojonego ograniczenia napięcia kolektora (niżej) | karta s. 4 (RGE) |
| 8 | Limity ochron | Ograniczenie VCE **375–435 V** (2 mA, −40…175 °C); **ESCIS 320 mJ (25 °C) / 180 mJ (150 °C)** przy L 3 mH; IC 25 A, ICP 50 A; td(off) 4,6 µs, tf 8,4 µs (300 V, 1 mH, 10 A) | karta s. 3–5 |
| 9 | Zakresy wobec wymagań | Prąd cewki TPI/TBI `[DO USTALENIA]`, szacunek 6–8 A (Z29) — daleko poniżej 25 A; VCE(sat) 1,1 V przy 6 A; td(off) 4,6 µs wchodzi w budżet kąta B/C jak opóźnienia w C.1.9 | karta s. 4–5 |
| 10 | **Czego NIE robi** | (1) **Nie ma miękkiego wyłączenia.** (2) **Nie ogranicza prądu** i nie ma pomiaru prądu. (3) **Nie ma limitu czasu ładowania.** (4) Nie daje diagnostyki. Wszystkie cztery — na płytce | karta |
| 11 | Dostępność | Farnell i DigiKey — pozycje w ofercie, stan nie sprawdzony; TME, Mouser — nie sprawdzone | wyszukiwanie 11.11.2026 |

**Zasady zabezpieczeń stopnia TCI (do schematu, przegląd ludzki O-057):**
- **Ograniczenie napięcia kolektora (LVC) uzbrojone domyślnie** — dioda Zenera kolektor → bramka ogranicza napięcie kolektora, więc wyłączenie przy uzbrojonym LVC rozładowuje cewkę powoli, bez iskry. **Kryterium progu:** (U_LVC − U_akum) × przekładnia cewki < napięcie przebicia świecy przy ciśnieniu atmosferycznym (silnik stoi — najniższe przebicie) z zapasem; przy przekładni ~100 i przebiciu ~3 kV daje to U_LVC − U_akum rzędu 15–20 V. Wartość z pomiaru przekładni (Z29). **Rozbrajane wyłącznie na czas zamierzonej iskry**, aktywnym sygnałem; brak zasilania, reset, zanik VDD5 = LVC uzbrojone (ECU-IGN-031).
- **Miękkie wyłączenie wyzwalają sprzętowo:** kill switch (oba układy progowe), ENDRV, NRES, sprzętowy limit czasu ładowania, zanik zasilania logiki.
- **Sprzętowy limit czasu ładowania** — układ czasowy niezależny od zegara procesora, startowany narastającym zboczem sterowania bramki; po przekroczeniu — miękkie wyłączenie (ECU-IGN-032). Wartość z charakterystyki cewki przy etapie B/C.
- **Ograniczenie prądu** — rezystor pomiarowy w emiterze i pętla na bramce; prąd także do diagnostyki przez ADC.
- **Energia w IGBT przy miękkim wyłączeniu** = ½·L·I² · U_LVC / (U_LVC − U_akum) — akumulator dokłada energię przez cały czas rozładowania. Dla L 2–5 mH, I 6–8 A, U_LVC − U_akum 15–20 V: **60–310 mJ w 0,6–2,7 ms, średnio 90–140 W**. Górny kraniec przekracza ESCIS 180 mJ (150 °C); ESCIS dotyczy jednak krótkiego impulsu przy ~400 V, więc właściwe sprawdzenie to **przejściowa impedancja termiczna z karty przy schemacie**, z L i I z pomiaru (Z29). Jeśli nie przejdzie — niższy prąd ładowania albo krótszy limit czasu.

**Wykonanie na schemacie (6.12.2026, arkusze 3.4 i 3.5, `scripts/tci.py`; sprawdzone przez Pawła 6.12.2026 — połączenia; wartości O-057).** Decyzje Pawła 6.12.2026: LVC na stałe; PB4 = zezwolenie silnego wyłączenia, PC0 = prąd cewki; limit czasu RC + TLV1822-Q1 10 ms (8,4–11,6 ms); ograniczenie prądu 7–11 A tranzystorem BC847B-Q na 68 mΩ; opóźnienie ponownego uzbrojenia 8,7–11,4 ms; sterowanie bramki z VDD6; odczyt TCI_GON na PB7; **LVC odniesione do akumulatora z ograniczeniem mocy** (zastępuje Zener 27 V do masy — ten przy zrzucie obciążenia sam załączał IGBT i prąd cewki rósł wbrew ograniczeniu; wartości niżej zatwierdzone 6.12.2026). Zamiast „rozbrajania LVC” (zasada wyżej) bramkę przy zamierzonej iskrze ściąga silny klucz Q3505 — prąd LVC (≤ 92 mA przy 435 V) nie podnosi jej ponad 0,4 V; przy usterce bramkę trzyma tylko RGE IGBT i LVC.

| Stan | Sterowanie klucza bramki TCI_GON | Silne ściągnięcie TCI_HG | Bramka | Wynik |
|---|---|---|---|---|
| Ładowanie | EN_IGN × KILL_EN1 × IGN_GATE_CMD × limit | niski (Q3401) | VDD6 → BC807-40Q → 220 Ω → BAT54-Q: VGE ≥ 4,4 V przy 7 A i VDD6 5,4 V | prąd rośnie; powyżej 7,1–10,7 A (85…−40 °C) ogranicza Q3502; przy VCE > 19–26 V (przepięcie instalacji) próg spada — ograniczenie mocy |
| Zamierzona iskra | spada (HRTIM) | wysoki: PB4 × NRES × EN_IGN × KILL_EN1 × limit × upływ opóźnienia | Q3505 ≤ 0,4 V | iskra; opóźnienie ~1 µs + td(off) 4,6 µs — stała w firmware |
| Usterka w trakcie ładowania: kill, ENDRV, reset, PB4, limit, zanik VDD5 | spada | niski natychmiast (U3403–U3405) i przez 8,7–11,4 ms po ostatniej usterce (kanał 2 U3406) | RGE + LVC: kolektor ≤ U_akum + 17–26 V | wygaszenie bez iskry, ≤ 3,2 ms (L ≤ 5 mH, Z29) |
| Zrzut obciążenia (SYS-ENV-009, ≤ 50 V) | dowolny | dowolny | granica LVC rośnie z instalacją — LVC nie załącza IGBT | między iskrami IGBT wyłączony; w trakcie ładowania ograniczenie mocy ≤ ~210 W (przy 45 V ≤ 120 W) |

Nowe elementy (arkusze kwalifikacji niżej): MMBTA92Q, BZX84-C20-Q, BZX84-C22-Q, BAT54-Q, bocznik WSR3R0680FEA, ERJ-P08 2,2 kΩ i 22 kΩ, RC 105 kΩ 0,1 % / 100 nF C0G. Pozostałe jak w arkuszach 3.2 i 4.3 (SN74AHCT1G08-Q1, TLV1822-Q1, BC847B-Q, BC807-40-Q, BSS138AK-Q, BAS16-Q). LVC: COIL_OUT → 2 × 2,2 kΩ → BAS16-Q → emiter MMBTA92Q; baza → BZX84-C20-Q → 1 kΩ → VBAT_IN; kolektor → bramka. Ograniczenie mocy: COIL_OUT → 2 × 22 kΩ → BZX84-C22-Q → baza Q3502.

| # | Pole | MMBTA92Q (Q3506) | BZX84-C20-Q / -C22-Q (D3501 / D3504) | BAT54-Q (D3503) |
|---|---|---|---|---|
| 1 | Numer | Diodes MMBTA92Q-7-F (SOT23); alternatywa onsemi SMMBTA92LT1G | Nexperia BZX84-C20-Q, BZX84-C22-Q (SOT23) | Nexperia BAT54-QR (SOT23) |
| 2 | Cykl życia | w produkcji (karta DS30060); status pozycji do potwierdzenia (O-063) | seria BZX84-Q w produkcji (karta BZX84-Q_SER); status pozycji do potwierdzenia (O-063) | Active (nexperia.com, 6.12.2026) |
| 3 | Kwalifikacja | AEC-Q101 (karta: wersja Q — automotive, PPAP) | AEC-Q101 (strona serii Nexperia) | AEC-Q101 (strona produktu) |
| 4 | Temperatura | Tj −55…150 °C | Tj do 150 °C; SZ ~16 / ~18 mV/K | karta — do odczytu przy zakupie (O-063) |
| 5 | Pobór | ICBO ≤ 250 nA przy 200 V (25 °C); w uśpieniu bez drogi prądu (D3502 i złącze C–B zatkane) | upływ ≤ 50 nA (25 °C) | IR ≤ 2 µA przy 25 V (25 °C) |
| 6 | Sterowanie / stan bez sterowania | sterowany napięciem kolektora IGBT względem VBAT_IN — działa bez zasilania ECU; VBAT_IN = 0 → granica ~21 V względem masy | dwójnik | dwójnik |
| 7 | Zanik szyn | VBAT_IN zanika razem z zasilaniem ECU — wtedy brak sterowania i brak ładowania | nie dotyczy | nie dotyczy |
| 8 | Limity | VCEO −300 V, VEBO −5 V (stąd D3502 w emiterze), IC −500 mA, hFE ≥ 25 przy 1 i 30 mA, Ptot 300 mW — przy iskrze ≤ 92 mA × ≤ 40 V przez µs | VZ 18,8–21,2 / 20,8–23,3 V przy 5 mA; PZSM 40 W; prąd przy iskrze ≤ 3,7 / 9,4 mA | VR 30 V (po stronie bramki ≤ 6,6 V); IF 200 mA; VF ≤ 400 mV przy 10 mA |
| 9 | Wobec wymagań | kolektor IGBT ≤ U_akum + 17–26 V → ≤ 2,6 kV wtórnego przy N ~100 (Z29) przy każdym U_akum | start ograniczenia mocy przy VCE 19–26 V > 14,4 V (VCE w ograniczeniu przy 18 V) | VGE ≥ 4,4 V przy 7 A (`scripts/tci.py` pkt 2) |
| 10 | **Czego NIE robi** | (1) nie odróżnia linii zasilania cewki od wejścia ECU — przy dużym spadku na wiązce między nimi granica przesuwa się o ten spadek; (2) przy ujemnych impulsach ISO 7637 na VBAT_IN granica spada poniżej masy — IGBT może przewodzić na czas impulsu, gdy Q3505 nie trzyma bramki (sprawdzić na prototypie); (3) nie ogranicza energii wygaszania — tę liczy pkt 5 skryptu | (1) karta nie gwarantuje VZ poniżej 5 mA — w LVC płynie ~10 µA (przyjęte −2 V); (2) brak kompensacji temperatury; (3) nie chronią same przed przepięciem — tylko wyznaczają próg | (1) upływ rośnie z temperaturą — pomijalny przy ≤ 3 V wstecznie wobec RGE 11 kΩ; (2) nie chroni bramki przed przepięciem (ograniczenie 12–16 V w IGBT); (3) nie rozładowuje bramki — robi to RGE albo Q3505 |
| 11 | Dostępność | nie sprawdzona (O-063) | nie sprawdzona (O-063) | nie sprawdzona (O-063) |

Elementy bierne ustalające próg lub okno (pola 4, 6, 11): **WSR3R0680FEA** — 68 mΩ ±1 %, ±75 ppm/K, 3 W przy 70 °C (karta Vishay WSR), straty 0,56 W przy 7 A i wypełnieniu 50 %; próg ograniczenia wyznacza VBE BC847B-Q (−2 mV/K), nie bocznik. **GCM31C5C1H104JA16** — 100 nF C0G ±5 %, −55…125 °C, AEC-Q200; bez zależności od napięcia (X7R dawałby ±15 % od temperatury). **ERA-3AEB1053V / 103V / 1742V** — 0,1 %, ±25 ppm/K, AEC-Q200. **ERJ-P08** 2,2 kΩ i 22 kΩ — 500 V, 0,66 W, przeciwudarowe, AEC-Q200. Stan bez sterowania: RC rozładowane = limit pełny, opóźnienie pełne. Dostępność — O-063.

**Mechanizmy ochronne — trzy pytania:**
- **LVC odniesione do akumulatora.** *Pokrywa:* każde zdjęcie sterowania bez zezwolenia na silne ściągnięcie — kill, ENDRV, reset, PB4 niski, limit czasu, zanik VDD5 lub VDD6 — także w trakcie zrzutu obciążenia (granica rośnie z instalacją, cewka się wygasza). *Nie pokrywa:* przekładni cewki > ~115 albo przebicia świecy w atmosferze < 2,6 kV (Z29); różnicy napięć między linią cewki a wejściem ECU większej niż kilka V (spadek na wiązce przy prądzie TVS wejścia); ujemnych impulsów ISO 7637 na VBAT_IN (test na prototypie). *Zakres:* kolektor ≤ U_akum + 17–26 V, wtórne ≤ 2,6 kV przy N 100. *Zasób wspólny:* VBAT_IN — jego zanik obniża granicę do ~21 V względem masy (kierunek bezpieczny); poza tym fizyka — MMBTA92Q, Zener i RGE, bez zasilania ECU. Czas od usterki do zagrożenia = zero (jedna iskra) → mechanizm zapobiega, nie wykrywa.
- **Limit czasu ładowania.** *Pokrywa:* polecenie zawieszone w stanie wysokim (HRTIM, zamrożony zegar, błąd firmware) i zablokowane wyjście U3402 (kanał 1 ściąga TCI_GON przez D3402). Zatrzaśnięty do zdjęcia polecenia — jedno ładowanie, potem cisza. *Nie pokrywa:* powtarzanych ładowań krótszych od limitu (np. firmware cykluje 8 ms) — termika: ECU-IGN-033, prąd z PC0, NTC_PWR; usterki U3406 przy obecnym VDD5. *Zakres:* 8,7–11,4 ms; w najgorszym przypadku IGBT w ograniczeniu prądu ~100 W przez ≤ 8 ms (~0,8 J) + wygaszenie — sprawdzenie Zth po pomiarze L (Z29). *Zasób:* VDD5, wspólny z logiką — zanik VDD5 zdejmuje też sterowanie (kierunek bezpieczny).
- **Ograniczenie prądu i mocy.** *Pokrywa:* zbyt długie ładowanie, wysokie napięcie akumulatora, przepięcie instalacji w trakcie ładowania (zrzut obciążenia: przy 35 V ≤ ~210 W, przy 45 V ≤ ~120 W zamiast 300–450 W). *Nie pokrywa:* zwarcia COIL_OUT do plusa — przy każdym ładowaniu IGBT w ograniczeniu ~14 V × 9 A ≈ 120 W; ochrona tylko przez firmware (DTC z PC0, `firmware.md` B.2.3a) i limit czasu. *Zakres:* 10,7 / 8,8 / 7,1 / 5,9 A przy −40 / 25 / 85 / 125 °C (temperatura Q3502) — firmware celuje ≤ 6 A; ograniczenie mocy od VCE 19–26 V, przy 18 V (awaria regulatora) bez wpływu. *Zasób:* VDD6 — jego brak zdejmuje też sterowanie.
- **Opóźnienie ponownego uzbrojenia.** *Pokrywa:* powrót zezwolenia w trakcie wygaszania (drganie kill, krótki spadek ENDRV, zdjęcie polecenia po zadziałaniu limitu) — bez niego silne ściągnięcie przerwałoby LVC = iskra. *Nie pokrywa:* wygaszania dłuższego niż 8,7 ms (L ≫ 5 mH, Z29 — dziś ≤ 3,2 ms); usterki kanału 2 (wyjście stale w wysokiej impedancji — utajona, wykrywa tylko test T-IGN-031). *Zasób:* VDD5.

**Ryzyka zostające (decyzja Pawła 6.12.2026):** (1) utajone: U3405 zablokowany w stanie wysokim albo kanał 2 bez działania → kill w trakcie ładowania daje iskrę; wykrywa test końcowy T-IGN-031. (2) Zwarcie COIL_OUT do plusa — tylko firmware. Trzymanie bramki w spoczynku (rozważane 6.12.2026) niepotrzebne — przepięcie przy zdjętym silnym ściągnięciu obsługuje teraz LVC odniesione do akumulatora. **Przed uruchomieniem na motocyklu B/C: punktowy przegląd stopnia TCI przez drugiego inżyniera (O-057)** — ta analiza go nie zastępuje.

### 3.5 Diody serwisowe na płytce ECU (ECU-DIA-006, decyzja Pawła 2.12.2026; test diod, polaryzacje pinów i zasilanie niebieskich z 5 V zatwierdzone 3.12.2026; oznaczenia po angielsku 21.12.2026 — RUN, ERR, IGN, HV, wcześniej STAN, BŁĄD, ZAPŁON, WN)

Diody widać tylko przy otwartej obudowie — służą do uruchamiania, testów na stanowisku i serwisu, **nie są sygnalizacją dla kierowcy**. Rozmieszczenie: 11 diod w jednym rzędzie przy krawędzi płytki obok złącza SWD J2101, opis na sitodruku; dioda HV w strefie WN przy kondensatorze zapłonowym (odstępy ECU-IGN-027), na sitodruku „OFF ≠ NO VOLTAGE”. Schemat — arkusz 9.1 (rew. A 20.12.2026); obliczenia — `scripts/diody_serwisowe.py`; diody LED **ROHM SML-D15MWT86C (żółtozielona 571 nm), SML-D15YWT86C (żółta 590 nm), SML-D15DWT86C (pomarańczowa 605 nm), SML-D15VWT86C (czerwona 630 nm), SMLD12BN1WT86C (niebieska 470 nm)** — AEC-Q102, −40…+100 °C, 1608 (decyzja Pawła 21.12.2026); ryzyko zakupu: Mouser 20.12.2026 dla D i V — „fabryka nie przyjmuje zamówień” (zapas 7820 i 753 szt.), sprawdzić w kroku BOM (O-063); rezystory — krok BOM.

| Dioda | Kolor | Co pokazuje | Świeci | Zgaszona | Sterowanie |
|---|---|---|---|---|---|
| 3V3 | zielona | szyna VDD3/5 3,3 V (procesor, pamięć, czujniki na płytce) | ECU włączone | uśpienie; PMIC nie wystartował (brak 12 V, brak wybudzenia, usterka PMIC) | z szyny |
| 5V | zielona | szyna VDD5 (TJA1043, MAX9926, komparator kill, bramka AND) | ECU włączone | uśpienie; VDD5 wyłączona przez PMIC — przy świecącej 3V3 brak sygnału wału i zezwolenia ścieżki 2, silnik nie odpali | z szyny |
| VSEN | zielona | zasilanie czujników w wiązce VSOUT1 | po załączeniu przez firmware (`firmware.md` A.4 krok 7) | przed załączeniem; zwarcie w wiązce czujników (ograniczenie prądu PMIC). Wał i kill od VSOUT1 nie zależą | z szyny |
| USB | niebieska | napięcie VBUS z kabla | kabel w gnieździe i zasilany port — także przy uśpionym ECU | kabel, port, gniazdo albo zabezpieczenie VBUS. **Nie pokazuje**, że aplikacja się połączyła | z VBUS, **po stronie laptopa izolatora** (USB_VBUS → GND_USB, od 12.12.2026 — arkusz 6.2) |
| CAN | niebieska | ruch na magistrali (RXD TJA1043, wydłużony impuls) | mignięcie na każdą ramkę, także nadaną przez ECU; przy pracy z HMI migocze stale | cisza na magistrali. **Świeci ciągle** dłużej niż chwilę po włączeniu: magistrala zablokowana w stanie dominującym albo TJA1043 poza trybem Normal | bufor |
| ENDRV | żółta | PMIC zezwala na zapłon, rozrusznik, (B/C) wtrysk i pompę | po starcie firmware: wyjście z DIAGNOSTIC (≤ 512 ms), bit ENABLE_DRV, poprawna obsługa watchdoga | od resetu do końca startu; zła obsługa watchdoga (WD_FAIL_CNT > 4); przepięcie szyn — zapłon i rozrusznik zablokowane sprzętowo | bufor |
| KILL1 | żółta | ścieżka 1 kill (TLV1822-Q1) w oknie RUN | kill puszczony, przewód sprawny | kill wciśnięty; przewód zwarty do masy (pod oknem); przerwa przewodu albo brak rezystora przy przycisku (nad oknem). Zgaszona = uzwojenie wzbudzające zwarte i rozrusznik zablokowany. **Pokazuje decyzję ścieżki 1, nie stan klucza** — klucz Q3103 zwiera też procesor (EXC_CHG_EN); ogranicznik ma od 3.12.2026 własny klucz | bufor |
| KILL2 | żółta | ścieżka 2 kill (komparator → bramka AND, PROFET rozrusznika) w oknie RUN | jw. | jw.; zgaszona = impuls bramki tyrystora i rozrusznik zablokowane. **KILL1 i KILL2 zmieniają się razem** — rozbieżność = usterka jednej ścieżki | bufor |
| RUN | zielona | stan firmware — wzory w `firmware.md` E.1 | wg wzoru | procesor nie pracuje | PA9 |
| ERR | czerwona | aktywna usterka K1–K4 | ciągle: K4; mruga: K1–K3 | brak aktywnych usterek z sygnalizacją | PA15 |
| IGN | pomarańczowa | polecenie wyzwalania tyrystora z procesora | ciągle: synchronizacja i wyzwalanie; mruga: sygnał wału jest, iskry wstrzymane | brak sygnału z czujnika wału | PB10 |
| HV | czerwona | napięcie kondensatora zapłonowego | wał się kręci; jasność rośnie z napięciem, słabo widoczna poniżej ~50–100 V | **nie oznacza braku napięcia**. Świeci > 5 s po zatrzymaniu wału = nie działa łańcuch rozładowujący (wykrywa też ECU-IGN-029). Gaśnie przy kręcącym się wale i wciśniętym kill — świeci dalej = nie działa ścieżka 1 albo klucz | z kondensatora |

**Jak czytać razem:** iskra jest możliwa tylko wtedy, gdy jednocześnie świecą IGN, ENDRV, KILL1, KILL2 i HV. IGN pokazuje polecenie procesora, nie iskrę.

**Reguły projektowe:**
- **Uśpienie:** diody zasilane z szyn PMIC (wyłączonych w uśpieniu), z VBUS albo z kondensatora zapłonowego — bilans uśpienia (rozdz. 6.1) bez zmian.
- **Bufory na sygnałach bezpieczeństwa (KILL1, KILL2, ENDRV):** N-MOSFET onsemi BVSS138L, bramka przez **1 MΩ** (arkusz 9.1). Pojedyncza usterka tranzystora (zwarcie bramka–źródło albo bramka–dren) obciąża sygnał ≤ 3,4 µA — zmiana poziomu ≤ 7,5 mV na podciągnięciu 2,2 kΩ (ENDRV ≤ 20 mV na 3–6 kΩ wewnętrznych PMIC) wobec 250 µA obciążenia dopuszczonego w `scripts/kill_progi.py`; progi okna kill bez zmian. Zwarcie dren–źródło: dioda świeci stale, sygnał bez zmian. Dioda ani bufor nie leżą w torze sygnału.
- **CAN — wydłużenie impulsu RXD (arkusz 9.1):** stan dominujący otwiera P-MOSFET BSS84AK (bramka przez 10 kΩ — pojemność odizolowana od RXD), który ładuje 100 nF z VDD3_3 przez 330 Ω; rozładowanie 220 kΩ (τ 22 ms); N-MOSFET BVSS138L zasila niebieską diodę z 5 V. Najkrótsza ramka przy 500 kbit/s — błysk 9–22 ms, ramka 8 B — 16–30 ms; magistrala zablokowana w stanie dominującym — świeci ciągle. Upływ BSS84AK ≤ 2 µA (150 °C) daje ≤ 0,44 V na węźle < VGSth min BVSS138L (0,85 V).
- **Dioda HV wyłącznie informacyjna:** nie jest dowodem rozładowania; nie wchodzi w łańcuch rozładowujący (ECU-IGN-026) ani pomiarowy (ECU-IGN-028). Łańcuch **4 × 390 kΩ** (KOA HV73V2B 800 V) z CAP_HV do GND_IGN — cały w strefie WN: 0,19 mA przy 300 V; przy napięciu projektowym 600 V (ECU-IGN-027) 150 V i 58 mW na rezystor (≤ 50 % z 330 mW), 0,23 W łącznie; BAS16-Q antyrównolegle na diodzie LED (przerzut ujemny po iskrze).
- **Części (decyzja Pawła 1.01.2027):** pola 0603 zostają, diody mogą być **dowolne w danym kolorze — wybiera Paweł**. Zielone, żółte, pomarańczowa i czerwone: zwykłe, ok. 2 V; niebieskie tylko na D9104 i D9105. Przykłady dostępne w TME są w `ECU-BOM.xlsx`.
- **Kolory:** zielone, żółte, pomarańczowa, czerwone — AlInGaP (~2,0 V przy 1 mA); niebieskie (~2,8 V) tylko z 5 V. Prąd ~1 mA, diody o wysokiej sprawności.
- **Piny procesora:** PA9 i PB10 aktywne stanem wysokim, PA15 stanem niskim — po resecie wszystkie zgaszone (PA15 = JTDI z podciągnięciem). PA9 z rezystorem do masy: stan wysoki PA9 (UCPD1_DBCC1) w resecie włącza wewnętrzne 5,1 kΩ do masy na PB6 (PROFET2_DEN), a PA10 (DBCC2) na PB4 (WHEEL_PU_SW) — uwaga w karcie DS12288; firmware ustawia UCPD1_DBDIS jako pierwszą czynność (`firmware.md` A.4).
- **Bilans (najgorzej, wszystkie świecą):** 10,6 mA z szyn PMIC (VDD3/5 4,4 mA, VDD5 5,2 mA, VSOUT1 1,0 mA) → 6,3 mA i 75 mW po stronie 12 V (przetwornica wstępna 85 %); mieści się w pozycji „ECU — logika i czujniki” rozdz. 9.1. Dioda USB zasilana z kabla. Prąd każdej diody 0,7–1,2 mA w skrajnościach VF i szyn (`scripts/diody_serwisowe.py`).

## 4. Zasilanie

### 4.1 Topologia (od 1.11.2026 — PMIC TPS65381A-Q1)

```
12 V B+ ─► ochrona wejścia (TVS) ─► dioda Schottky'ego (gałąź logiki) ─► PTC + 1 Ω + 4×10 µF ─┬─► 1 kΩ + 10 nF ─► TJA1043 BAT
                                                                                │       (czuwa zawsze, ~18 µA w Sleep)
                                                                                │              │ INH ─► ≥ 10 kΩ ─┐
                                                                                │                                ▼ IGN
                                                                                │
                                                                                │   ogniwo CR2032 (w gnieździe, nieładowane) ─► dioda ─► R ─► VBAT MCU (RTC, rejestry podtrzymywane) — od 29.11.2026, osobno od 12 V
                                                                                └─► TPS65381A-Q1: przetwornica wstępna 6 V
                                                                                      ├─► VDD5 5,0 V ─► TJA1043 VCC, MAX9926, komparatory kill obu ścieżek, bramki AND
                                                                                      ├─► VDD3/5 3,3 V ─► MCU, pamięć, AIS2IH, TJA1043 VIO, podciągnięcia wyjść ścieżek kill
                                                                                      │                    └─► filtr LC ─► VDDA/VREF+
                                                                                      ├─► VSOUT1 5 V ─► czujniki w wiązce (ochrona zwarć, domyślnie wyłączone)
                                                                                      ├─► ENDRV ─► bramka AND zapłonu, blokada PROFET rozrusznika
                                                                                      └─► NRES ─► reset MCU

W uśpieniu: INH niesterowane → IGN niski → PMIC w STANDBY, wszystkie szyny wyłączone (rozdz. 6). Czuwa TJA1043; domenę podtrzymywaną zasila ogniwo CR2032 (od 29.11.2026; wcześniej stały stabilizator z akumulatora, 4.11.2026)
```

**PMIC zamiast dwóch przetwornic, watchdoga i przełącznika obciążenia (decyzja Pawła 1.11.2026, O-018).** Powód: w poprzedniej topologii watchdog odcinał wyjścia tylko przez reakcję procesora na reset, nic niezależnego nie nadzorowało szyny 3,3 V, a przełącznik obciążenia był wspólny dla czujników w wiązce i kondycjonera wału (`firmware.md` B.1.3). PMIC daje sprzętowe ENDRV, nadzór wszystkich szyn i osobne, chronione zasilanie czujników. Arkusz kwalifikacji: rozdz. 4.5.

**Koszt tej decyzji:** regulatory liniowe pracują z 6 V — straty układu w rozdz. 9.2; zapas bilansu uśpienia spada do 22 µA, a po dodaniu zasilania domeny podtrzymywanej (4.11.2026) do 9,5 µA (rozdz. 6.1); firmware obsługuje PMIC przez SPI i musi przejść stan DIAGNOSTIC w 512 ms przy każdym wybudzeniu (`firmware.md` A.4). Tętnienia przetwornicy wstępnej filtrują regulatory liniowe; filtr LC dla części analogowej procesora zostaje.

**Zastąpiona topologia (18.10–1.11.2026):** dwie przetwornice z wejściami EN sterowanymi z INH, TPS3430-Q1, przełącznik obciążenia 5 V.

**Odrzucona konsolidacja w układ SBC** (transceiver + regulator + watchdog + zarządzanie uśpieniem w jednej obudowie, np. UJA1169A): regulator w SBC jest liniowy i pracuje bezpośrednio z 12 V, co przywraca problem termiczny rozwiązany architekturą dwustopniową. Dodatkowo warianty z regulatorem 3,3 V nie mają wyjścia 5 V dla czujników zewnętrznych, a warianty z tym wyjściem mają regulator 5 V — nie da się mieć obu naraz. **PMIC TPS65381A-Q1 tego problemu nie ma:** regulatory liniowe pracują z przetwornicy wstępnej 6 V, nie z 12 V, a szyny 5 V i 3,3 V są osobne.

### 4.2 Mikrokontroler monitoruje, nie reguluje

**Nastawy szyn są stałe (dzielniki rezystorowe).** Regulacja napięcia szyn przez procesor została rozważona i odrzucona:

- Procesor zasila się z tych samych szyn — błąd firmware mógłby zniszczyć czujniki, transceiver, pamięć i sam procesor
- Możliwa pętla samopodtrzymująca: obniżenie własnego zasilania → brown-out → reset → wartość domyślna → powtórka
- Zawieszenie procesora zostawia szynę w nieokreślonym stanie
- **Regulacja niczego nie naprawia** — spadek napięcia oznacza zwarcie, przeciążenie albo słaby akumulator; podniesienie nastawy pogłębia problem

**Mechanizmy nadzoru, które realizują cel, dla którego rozważano regulację:**

| Mechanizm | Działanie |
|---|---|
| Pomiar obu szyn przez ADC | Wykrywanie spadków i dryftu, kompensacja pomiarów ratiometrycznych |
| Nadzór szyn w PMIC (od 1.11.2026) | Podnapięcie i przepięcie każdej szyny, z osobnym źródłem odniesienia. **Reakcja sprzętowa**: ENDRV albo reset procesora, bez udziału firmware; stan dostępny dla firmware w rejestrach statusu |
| Włączanie zasilania czujników VSOUT1 | Bit w PMIC, domyślnie wyłączone; ograniczenie prądu i ochrona przed zwarciem do akumulatora w PMIC. Bezpieczny kierunek sterowania |

Reakcja na wykryty problem: wpis do diagnostyki, ostrzeżenie na HMI, ewentualne przejście w tryb awaryjny — **nigdy zmiana nastawy**.

**Dokładność pomiarów: filtr LC, bez zewnętrznego źródła odniesienia.** Pomiary ratiometryczne kompensują się same — mierząc tym samym przetwornikiem sygnał czujnika i szynę 5 V, błąd napięcia odniesienia skraca się w stosunku tych wartości. Jedyny pomiar bezwzględny (napięcie akumulatora) korygowany fabrycznie skalibrowanym wewnętrznym źródłem odniesienia procesora.

⚠️ **Ograniczenie tego rozumowania (O-025):** kompensacja ratiometryczna działa przy wspólnej referencji proporcjonalnej, a użycie uszkodzonej szyny jako odniesienia do badania jej samej może ukryć awarię. Nadzór krytycznej szyny wymaga niezależnego odniesienia.

### 4.3 Terminacja CAN

Magistrala wymaga dokładnie **dwóch** rezystorów 120 Ω — na fizycznych końcach, nie przy każdym module.

- **ECU:** 120 Ω na stałe (jako gateway zawsze pozostaje jednym końcem)
- **HMI i każdy przyszły moduł:** terminacja na płytce, do odłączenia. Dziś HMI jest drugim końcem; po dołożeniu modułu za HMI wylutowuje się R603 i R604 (arkusz H6, od 1.01.2027 zamiast zworki) i terminacja przechodzi na nowy ostatni moduł
- **Terminacja dzielona:** 2×60 Ω szeregowo z kondensatorem ~4,7 nF ze środka do masy zamiast pojedynczego 120 Ω — tłumi zakłócenia wspólne, standard automotive, koszt marginalny. Zgodne z rys. 30 noty NXP AH1014, która dodaje **ok. 100 pF z CANH i z CANL do masy** (w ECU **68 pF** — suma z TVS < 100 pF przy 500 kbit/s, AH1014 rozdz. 8.2; rozdz. 6.2, 28.11.2026)

### 4.4 Ochrona przed przepięciami, ESD i EMI

**Warstwa 1 — zasilanie:** **TVS dwukierunkowy** na wejściu B+ (zmiana 18.10.2026 — jednokierunkowy nie przetrwa odwrotnej polaryzacji; dobór wg rozdz. 13.1); ochrona odwrotnej polaryzacji **diodą Schottky'ego na gałęzi logiki** (decyzja 18.10.2026: ~120 mA × ~0,4 V ≈ 50 mW strat, **0 µA w uśpieniu**; sterownik diody idealnej odrzucony — pobiera prąd spoczynkowy albo wymaga wyłączania przez INH; zapas napięcia dla przetwornicy 5 V przy 7 V na złączu do potwierdzenia przy jej doborze); filtr LC blokujący szum w obu kierunkach; **PTC 500 mA–1 A tylko na gałęzi logiki, nie na całym B+** — gałąź mocy ciągnie kilka amperów, a PTC o takim prądzie ma zauważalną rezystancję szeregową i wolną reakcję, a te obwody są już chronione indywidualnie przez PROFET-y.

**Wykonanie warstwy 1 (28.11.2026, arkusz schematu 1.1, `scripts/ochrona_wejscia.py`):** TVS dwukierunkowy **33 V / 1500 W** (SMCJ33CA, VBR 36,7–40,6 V — nie przewodzi przy 35 V; Infineon w aplikacji BTS7008-2EPA też stosuje TVS 33 V); dioda Schottky'ego **100 V** (impuls 1 daje na niej wstecznie 56 V); **PTC 0,5 A / 60 V** (Bourns MF-SM050-2, od 23.12.2026, te same parametry co MF-SM050/60-2; PTC zamiast bezpiecznika — decyzja Pawła 28.11.2026); **zamiast filtra LC rezystor 1,0 Ω + 6 × 10 µF ceramiczne** — filtr LC z kondensatorami ceramicznymi dzwoni przy impulsach. Wyniki: impuls 2a → VBATP ≤ 27 V (próg resetu PMIC 34,7 V), 35 V / 400 ms → VBATP 34,5 V, rozruch od 7 V przy +25 °C → VBATP 5,92 V ≥ 5,8 V. **Ryzyka przyjęte:** rozruch przy 7 V w niskiej temperaturze niegwarantowany (−40 °C: 5,60 V); przy 35 V PROFET-y na granicy karty (`otwarte.md` 9, O-022). **Rew. F (2.12.2026, decyzja Pawła):** po pomiarze uzwojenia ładującego (45–49 V przy 9600 obr/min) TVS **SMCJ22CA** (Diodes SMCJ22CAQ, AEC-Q101: VBR 24,4–27,0 V, VC 35,5 V / 42,2 A) — SYS-ENV-009 (50 V przez 2 półokresy, Ri 0,5 Ω — Z39): wejście ≤ 33,8 V, VBATP ≤ 33,0 V, TVS 34 A / 33 % energii; impuls 2a → VBATP ≤ 23 V; impuls 1 → wstecznie na diodzie 40 V. Granica PROFET-ów 35 V zachowana z zapasem 1,2 V.

**Warstwa 2 — linie wychodzące z obudowy:** czujniki — TVS niskopojemnościowy + filtr RC na każdej linii; CAN — dedykowany dwukanałowy TVS; USB — TVS o bardzo niskiej pojemności, żeby nie zniekształcić pary różnicowej; **trigger — TVS + filtr, linia najbardziej narażona, biegnie przy cewce zapłonowej**.

**Warstwa 3 — wyjścia mocy:** **dioda gasząca na każdym wyjściu PROFET, na płytce ECU** (decyzja Pawła 7.12.2026 — wyjścia konfigurowalne, ECU nie może zależeć od tego, jaki odbiornik zostanie podłączony; ECU-AUX-007); anody diod do wspólnego powrotu GND_FW przez **klucz Q5101**, wyłączany samoczynnie przy odwrotnym akumulatorze (decyzja Pawła 7.12.2026, O-075) — bez niego dioda gasząca i dioda podłoża PROFET zwierają odwrotnie podłączony akumulator; zasilanie PROFET-ów bez zmian (VBAT_IN); **tor AC-CDI: obwód tłumiący na tyrystorze, rezystor bramka–katoda przeciw samoczynnemu załączeniu, odstępy izolacyjne dla napięć setek woltów (ECU-IGN-027), sekcja WN odseparowana na PCB** (zmiana 25.10.2026).

**Warstwa 4 — konstrukcja PCB:** ciągła płaszczyzna masy rozdzielona na sekcję analogową i mocy z jednym punktem połączenia; fizyczne oddzielenie sekcji zapłonu i PROFET od analogowej; kondensatory odsprzęgające przy każdym układzie; sygnały analogowe z dala od ścieżek przełączających duże prądy; do rozważenia ekran metalowy nad sekcją analogową.

#### 4.4.1 Masy, strefy płytki i wiązka (O-039, 11.11.2026)

**Obieg prądu wyładowania CDI** (impuls rzędu dziesiątek amperów): kondensator → przewód na cewkę → uzwojenie pierwotne → masa cewki → **przewód masy zapłonu** → tyrystor. **Przewód na cewkę i przewód masy zapłonu idą parą skręconą, a masa zapłonu kończy się w punkcie mocowania cewki.** Prąd wielkiej częstotliwości wraca drogą najmniejszej indukcyjności, czyli parą — nie ramą i nie masą płytki. Masa zapłonu zakończona w innym miejscu ramy niż cewka włącza ramę w pętlę, a część impulsu wraca przez masę płytki — to mechanizm fałszywych zboczy na VR.

| Masa | Złącze | Koniec w pojeździe | Co nią płynie |
|---|---|---|---|
| **Masa zapłonu** | złącze zapłonu | punkt mocowania cewki, para skręcona z wyjściem na cewkę | impuls wyładowania CDI (A); prąd cewki TCI (B/C) |
| **Masa mocy** | złącze główne, kilka pinów | główny punkt masy (minus akumulatora / rama przy akumulatorze) | prądy PROFET-ów, zasilanie płytki |
| **Masa czujników** | złącze główne, osobne piny | powroty czujników w wiązce — **nie rama** | prądy czujników (mA) |
| **Masa HMI i powrót przycisków** | złącze główne, **jeden wspólny pin** (decyzja Pawła 20.12.2026; wcześniej osobne piny 3.11.2026) | HMI; kill, START, kontaktron koła | zasilanie HMI (≤ 1 A) — przesunięcie masy przycisków ≤ 0,25 V, okno kill bez zmian (`scripts/kill_okno.py`) |

**Na płytce** masy łączą się **w jednym punkcie przy złączach**. Masa czujników i odniesienie ADC (`produkt.md` 5.1) po stronie analogowej, bez prądów mocy.

**Strefy płytki:**
- **Strefa WN przy złączu zapłonu:** uzwojenie wzbudzające, prostownik, kondensator, tyrystor, ogranicznik ładowania, wyjście na cewkę — własna wyspa masy, odstępy wg ECU-IGN-027; **pod nią żadnych ścieżek logiki**; sterowanie bramki przekracza granicę w jednym miejscu, przy punkcie połączenia mas.
- **Strefa mocy:** PROFET-y i ich masa mocy, przy złączu głównym.
- **Strefa analogowa i VR — po przeciwnej stronie płytki niż strefa WN**, przy złączu głównym: MAX9926 z filtrem i TVS tuż przy pinach, wejścia ADC.
- Filtry i TVS każdej linii **przy złączu**, zanim sygnał wejdzie głębiej w płytkę (warstwa 2).

**Metalowa obudowa HMI** połączona z masą płytki **przez kondensator 1 µF i rezystor 1 MΩ** przy śrubie H801 (arkusz H8, rozdz. 8.5): wyładowanie ma drogę do masy, a prąd stały z ramy nie. **ECU nie ma takiego połączenia:** od 8.12.2026 obudowa jest z tworzywa, a płyta Al pod spodem dotyka płytki tylko przez izolujące podkładki. Połączenie płyty Al z ramą ustalić przy obudowie (O-026). **Pady termiczne izolujące** — PROFET ma na padzie zasilanie, tyrystor anodę z setkami woltów.

**Wiązka sygnałowa (własna — fabryczna jest usuwana, rozdz. 11; decyzja Pawła 11.11.2026):**
- **pary skręcone:** VR (oba końce do ECU, wejście różnicowe; **pick-up Bety pływający, 90,5 Ω przy 2 °C — pomiar 30.11.2026**), wyjście na cewkę + masa zapłonu, uzwojenie wzbudzające (**pływające, 13,7 Ω — pomiar 30.11.2026**);
- wiązka czujników **≥ 10 cm od przewodu WN świecy i od cewki**, krzyżowanie pod kątem prostym, nigdy we wspólnej wiązce z parą zapłonu;
- **bez ekranu**; ekran VR (po stronie ECU) tylko jeśli próby na stanowisku wykażą potrzebę (SYS-ENV-011).

**Czujniki jednoprzewodowe z masą na korpusie:** przesunięcie masy silnika względem masy czujników wchodzi w błąd pomiaru — preferowane czujniki dwuprzewodowe.

**Dowód przed G4** (`proces.md` rozdz. 5): stanowisko zakłóceń (SYS-ENV-011) i próby ESD (SYS-ENV-012).

#### 4.4.2 Konstrukcja płytki: warstwy, powłoka, pola testowe (26.11.2026, O-036…038, decyzje Pawła)

**Warstwy (O-036):** **6 warstw, 1,6 mm, miedź 1 oz** na wszystkich warstwach (35 µm na zewnątrz, ok. 30 µm wewnątrz; producent JLCPCB — decyzja Pawła 27.12.2026, ustawienia zamówienia w `pcb/README.md`) — sygnał / masa / zasilanie i sygnały / sygnały / masa / sygnał (decyzja Pawła 24.12.2026; do 24.12.2026 były 4 warstwy — na 4 warstwach ścieżki nie mieszczą się w 80 × 112 mm: 212 kolizji na 958 połączeń, `pcb/README.md`). Dwie ciągłe płaszczyzny masy pod procesorem i torem VR (podział mas wg 4.4.1). **Pod strefą WN AC-CDI warstwy wewnętrzne wycięte** — odstępy liczone tylko po powierzchni; wyjątek od 31.12.2026: przewód uzwojenia EXC_IN na In2 i In3, ≥ 3,0 mm od obcej miedzi na tych warstwach (dodatek Claude, przyjęty przez Pawła 31.12.2026). Miedź 35 µm zamiast 70 µm, bo grubsza utrudnia raster 0,5 mm LQFP100; prądy kanałów PROFET (do 6 A) i zasilania prowadzone szerokimi polami na warstwach zewnętrznych, In2 i In3 z przelotkami równoległymi — opór, spadki i straty policzone z kształtu miedzi (`pcb/narzedzia/prady.py`, wyniki w `pcb/README.md`).

**Powłoka (O-037):** **lakier akrylowy** po montażu i teście — naprawialny rozpuszczalnikiem, nakładany ręcznie; złącza, footprint SWD, zworka triggera i elementy regulowane maskowane. **Odstępy izolacyjne WN (ECU-IGN-027) liczone jak dla płytki niepokrytej** — IPC-2221B kategoria B2 (przewodniki zewnętrzne bez powłoki, do 3050 m n.p.m.); lakier jest zapasem na kondensację i zabrudzenie, nie warunkiem bezpieczeństwa.

**Pola testowe i znakowanie (O-038):** produkcja małoseryjna — **bez nastawienia na łoże igłowe i programowanie na linii**. **ECU nie ma osobnych pól testowych** (decyzja Pawła 1.01.2027, zamiast pól ≥ 1 mm z 26.11.2026, których przy projektowaniu płytki nie dodano): mierzy się na końcówkach elementów z tabeli niżej; po lakierowaniu ostrą sondą. HMI ma 8 pól (arkusz H8, rozdz. 8.5). SWD jako footprint bez gniazda (ECU-BTL-006). **Numer seryjny, rewizja płytki i wariant zapisywane w obszarze OTP procesora przy pierwszym programowaniu** — firmware i aplikacja odczytują je do diagnostyki i kontroli zgodności (wariant porównywany z rezystorem kodującym, ECU-SAF-033); numer i rewizja także na sitodruku.

**Gdzie mierzyć na płytce ECU** (z netlisty i pliku płytki 1.01.2027). Sondy przyłożyć **do obu końcówek tego samego elementu** — druga końcówka to masa, więc nie trzeba jej szukać. Wyjątki opisane w tabeli.

| Co | Sieć | Element | Strona |
|---|---|---|---|
| 12 V za ochroną wejścia | VBAT_PROT | C1102 (duży, 1210) albo C1201 | góra, spód |
| 6 V | VDD6 | C1206 | spód |
| 5 V | VDD5 | C1214 | spód |
| 3,3 V | VDD3_3 | C1215 | spód |
| zasilanie i odniesienie pomiarów procesora | VDDA | C2107 | spód |
| zasilanie czujników w wiązce | VSOUT1 | C1213 | góra |
| reset z PMIC | PMIC_NRES | C2114 | spód |
| zezwolenie PMIC | ENDRV | R3242 | spód |
| kill, ścieżka 1 | KILL_EN1 | R5207 | spód |
| kill, ścieżka 2 | KILL_OK2 | R3241 | spód |
| polecenie zapłonu z procesora | IGN_GATE_CMD | R3243 | spód |
| bramka tyrystora | IGN_GATE | R3102; masa to **GND_IGN**. Obok jest ponad 300 V — sondę przypiąć przy rozładowanym kondensatorze | góra |
| CAN H, CAN L | CANH, CANL | C6105, C6106 | spód |
| wyjścia MAX9926 | COUT1, CRANK_SIG2 | piny 4 i 5 układu U4101, masa z C1214 | — |

### 4.5 Kandydat: PMIC TI TPS65381A-Q1 — arkusz kwalifikacji (1.11.2026, O-018 punkty 2–4)

**Status: arkusz kompletny z pełnej karty SLVSDJ1A (rev. A, maj 2017; strony wg numeracji PDF) i instrukcji bezpieczeństwa SLVA528D. Przyjęty — decyzja Pawła 1.11.2026 (O-018).**

| # | Pole | Wartość | Źródło |
|---|---|---|---|
| 1 | Numer zamówieniowy | **TPS65381AQDAPRQ1** (taśma), TPS65381AQDAPTQ1 (mała taśma); HTSSOP-32 PowerPAD | karta SLVSDJ1A; strona produktu TI |
| 2 | Cykl życia | **ACTIVE**, sprawdzone 1.11.2026 | strona produktu TI |
| 3 | Kwalifikacja | **AEC-Q100, Grade 1** | strona produktu TI; karta rozdz. 1 |
| 4 | Temperatura | TA −40…+125 °C, TJ ≤ 150 °C — obejmuje SYS-ENV-003 (−40…+50 °C) z dużym zapasem. RθJA 26,3 K/W (płytka JEDEC high-K) | karta, warunki zalecane i dane cieplne |
| 5 | Zasilanie i pobór | Z akumulatora: VBATP, VBAT_SAFING, VSIN. **STANDBY ≤ 75 µA maks.** (R1.5: IGN = CANWU = 0 V, 5,8–20 V, TJ < 85 °C; wartości typowej karta nie podaje). Pobór własny w ACTIVE — **karta nie podaje** (pobór = obciążenia szyn przez przetwornicę 6 V). Praca pełna od 5,8 V przy starcie; po starcie do 4,5 V (VDD3/5 w wersji 3,3 V działa dalej) | karta s. 8 |
| 6 | Piny sterujące i stan bez sterowania | **IGN:** budzenie stanem wysokim, filtr 7,5–22 ms, opcjonalne podtrzymanie (bit IGN_PWRL). **CANWU:** impuls ≥ 350 µs, zatrzaskiwany. **NRES:** otwarty dren, aktywny niski, pull-up wewn. 3–6 kΩ. **ENDRV:** otwarty dren, pull-up wewn. 4,5 kΩ do VDDIO; wysoki tylko przy WD_FAIL_CNT ≤ 4, ustawionym bicie ENABLE_DRV i braku przepięcia szyn — **wraca sam**, gdy warunki ustąpią. **RSTEXT rozwarty = układ stale w RESET** (bezpieczny kierunek) | karta s. 8, 15, 22–23, 38–39, 62; forum TI E2E |
| 7 | Zanik szyn | VDD3/5 poza UV/OV → ENDRV niski (VDD3/5 5 V: UV → RESET). VBATP < 4,2–4,5 V → wyłączenie. VBATP > 34,7–36,7 V → domyślnie RESET (maskowalne bitem MASK_VBATP_OV) | karta s. 8, 12, 26–28 |
| 8 | Limity ochron | UV/OV VDD3/5 3,3 V: 3,00–3,17 / 3,43–3,60 V; VDD5: 4,50–4,85 / 5,20–5,45 V. **VSOUT1:** ograniczenie 120–500 mA, zwarcie do −2…18 V bez uszkodzenia, wyłączenie termiczne 175–210 °C, strata ≤ 0,6 W. Maks. bezwzględne VBATP 40 V, zalecane ≤ 34 V. **Spadki napięcia:** VDD6 ≤ 0,6 V (przy 1,3 A; poniżej 7 V wypełnienie 100 %), VDD5 ≤ 0,3 V, VSOUT1 ≤ 0,75 V (przy 100 mA); VDD6 5,4–6,6 V. **Przy 7 V na złączu** (ECU-IGN-021): 7 − 0,5 (dioda) − 0,6 = 5,9 V na VDD6 w najgorszym przypadku → VDD5 5,0 V ✅, VSOUT1 5,0 V ✅ z zapasem 0,15 V. ⚠️ **VSOUT1 nastawione na 5 V nie ma gwarancji pełnego napięcia przy VDD6 = 5,4 V i obciążeniu 100 mA** (5,4 − 0,75 = 4,65 V) — przy naszym obciążeniu rzędu kilkudziesięciu mA zapas jest większy, ale pomiary ratiometryczne muszą odnosić się do zmierzonego VSOUT1 (O-025) | karta s. 7, 10, 12, 19–20 |
| 9 | Timery wobec wymagań | WD_FAIL_CNT startuje od 5; dobre zdarzenie −1, złe +1; ENDRV możliwy przy < 5, czyli po pierwszym dobrym zdarzeniu; reset przy 8. **Okna watchdoga:** okno 1 do 127 × 0,55 ms ≈ 70 ms, okno 2 do 32 × 0,55 ms ≈ 17,6 ms (krok 0,55 ms ±5 %). **ENDRV opada dopiero po 5 złych zdarzeniach netto** — przy sekwencji 20 ms to ~100 ms, czyli tyle co okno dawnego TPS3430-Q1. Reset przy 8. zdarzeniu (WD_RST_EN). **Stan DIAGNOSTIC: 512 ms (typ.) na wyjście**, inaczej SAFE (ENDRV niski, procesor zasilony). Start z uśpienia: filtr IGN 7,5–22 ms + BIST 21 ms + przedłużenie resetu 1,4–4,5 ms + konfiguracja + jedno dobre zdarzenie watchdoga ≈ **45–65 ms do zezwolenia ENDRV** — mieści się w ≤ 200 ms (ECU-SAF-018) | karta s. 15, 22–23, 38–40, 66–68; SLVA528D rozdz. 5.3.1.2 |
| 10 | **Czego NIE robi** | (1) **Nie czyta kill switcha** — dwa układy progowe zostają. (2) **Nie ma transceivera CAN** — TJA1043 zostaje, INH → IGN. (3) **Nie chroni przed odwrotną polaryzacją i nie pracuje powyżej 34 V** — dioda i TVS zostają; praca w czasie zrzutu nie jest wymagana (SYS-ENV-009). (4) **ENDRV może utknąć w stanie wysokim** — instrukcja bezpieczeństwa TI sama zaleca drugą, niezależną ścieżkę odcięcia (mamy dwie). (5) Nadzór sygnału błędu MCU tylko w trybie Q&A watchdoga — więcej pracy w firmware. (6) **Nie reaguje natychmiast na zawieszenie procesora** — ENDRV opada po 5 złych sekwencjach watchdoga. (7) Każde wybudzenie wymaga obsługi stanu DIAGNOSTIC w 512 ms, inaczej SAFE | SLVA528D tab. 7-1, rozdz. 5.3.1.1; karta s. 66 |
| 11 | Dostępność | TME, Mouser, Farnell — nie potwierdzone w wyszukiwaniu 1.11.2026; DigiKey — pozycja 7244182, stan nie sprawdzony | wyszukiwanie 1.11.2026 |

**Wykonanie na schemacie (29.11.2026, arkusz 1.2; karta SLVSDJ1A i lista kontrolna TI SLVA611A):** przetwornica VDD6 — dławik 33 µH (od 23.12.2026 TDK SPM7054VC-330M-D, decyzja Pawła: Isat 3,8 A przy −20 % L ≥ limit SDN6 2,5 A, L ≥ 22,9 µH przy 2,5 A, DCR ≤ 116 mΩ, 7,5 × 7,0 × 5,4 mm; wcześniej Coilcraft XGL6060 i MSS1246T), dioda Schottky'ego 100 V **3 A** (przy zwarciu VDD6 niesie do 2,5 A średnio), wyjście **4 × 10 µF 50 V przez rezystor 0,15 Ω** (karta wymaga ESR 100–300 mΩ); VSIN z VDD6, **VSOUT1 w trybie śledzenia VDD5** (VTRACK1 = VDD5, VSFB1 jako wtórnik); RSTEXT 22 kΩ (reset 4,05–4,95 ms); VDDIO = 3,3 V; CANWU i VDD1 nieużywane. **Ograniczenia dla innych arkuszy:** (1) **łączna pojemność na VDD5 i VDD3_3 1–5 µF** razem z odsprzęganiem procesora i peryferiów (karta 4.5) — sumuje kontrola schematu; (2) **ENDRV ma poziom 3,3 V** — bramka AND zapłonu zasilana z VDD5 musi mieć wejścia o progu TTL (arkusz 3.2); (3) linia VSOUT1 do wiązki wymaga ochrony i filtra (arkusz 4.2).

**Zastępuje:** obie przetwornice, TPS3430-Q1 i przełącznik obciążenia 5 V. Rdzeń STM32G474 ma własny regulator — wyjście VDD1 niewykorzystane (karta: VDD1_G i VDD1_SENSE rozwarte, nadzór VDD1 domyślnie wyłączony).

**Co rozwiązuje w O-018:**
- **Punkt 2:** ENDRV jako trzecie wejście bramki AND i blokada rozrusznika — usterka watchdoga albo szyny odcina zapłon bez udziału procesora.
- **Punkt 3:** niezależny nadzór podnapięcia i przepięcia wszystkich szyn.
- **Punkt 4:** MAX9926, komparatory kill i bramki AND na VDD5; czujniki w wiązce na VSOUT1, z ochroną przed zwarciem do masy i do akumulatora.

**Bilans uśpienia po zamianie (rozdz. 6.1):** 58 − 10 (dwie przetwornice) + 75 = **≤ 123 µA**; z przełącznikiem zasilania HMI (3.11.2026) **≤ 128 µA**. *Poprawka 4.11.2026: suma bazowa wynosiła 58, nie 63 — błąd dodawania z 18.10.2026, sprawdzony skryptem.* Z zasilaniem domeny podtrzymywanej (4.11.2026) **≤ 140,5 µA**, zapas 9,5 µA. *29.11.2026: domena z ogniwa CR2032 — bez stabilizatora, domeny i superkondensatora w bilansie 12 V: ≤ 131,0 µA (rozdz. 6.1).*

**Termika:** straty układu najgorzej 1,5 W (A) / 1,8 W (B/C), złącze ≤ 121 °C z płytą Al (rozdz. 9.2, 23.12.2026).

**Alternatywy:**
- **Infineon TLF35584** — przetwornica wstępna 3–40 V (lepsza przy 7 V), ale projektowany dla większych układów (LDO 600 mA, VQFN-48); poboru w uśpieniu przegląd produktu nie podaje. Odrzucony wstępnie.
- **Rozwiązanie dyskretne** — obecne przetwornice i TPS3430-Q1 z trzema poprawkami: wyjście watchdoga do bramki AND, Power Good 3,3 V do resetu procesora, kondycjoner i komparator przed przełącznikiem. Mniej pracy w firmware; nadzór szyn zależny od doboru przetwornic (Power Good zwykle tylko podnapięcie), ochrona zasilania czujników przed zwarciem do akumulatora zależna od doboru przełącznika, zwykły watchdog okienkowy.

**Do sprawdzenia przy zakupie:** dostępność TME → Mouser → Farnell (wyszukiwanie nie potwierdziło). **Do rozważenia przy schemacie:** zabezpieczenie przed odwrotną polaryzacją tranzystorem NMOS sterowanym pompą ładunku układu (karta s. 2, 19) zamiast diody Schottky'ego — mniejszy spadek przy niskim napięciu akumulatora.

---

### 4.6 Stały stabilizator domeny podtrzymywanej TI TPS7B81-Q1 — arkusz kwalifikacji (4.11.2026), odrzucony 29.11.2026

**Status: ODRZUCONY 29.11.2026 — decyzja Pawła: domenę zasila ogniwo CR2032 w gnieździe (rozdz. 4.7).** Arkusz zostaje jako zapis decyzji z 4.11.2026 (O-066). Arkusz był kompletny z karty SBVS370F (rev. F, wrzesień 2025); strona TI 29.11.2026: Active, TI wskazuje nowszą wersję pin do pinu.

| # | Pole | Wartość | Źródło |
|---|---|---|---|
| 1 | Numer zamówieniowy | **TPS7B8133QDRVRQ1** — 3,3 V, WSON-6 2×2. Wariant z bocznymi padami zwilżalnymi do kontroli optycznej: TPS7B8133QWDRVRQ1. Obudowa HVSSOP-8 (DGN) odrzucona — wyższy pobór przy obciążeniu | karta, dodatek o opcjach zamówieniowych s. 21 |
| 2 | Cykl życia | **Active**, sprawdzone 4.11.2026 (strona TI niedostępna z sesji) | Findchips |
| 3 | Kwalifikacja | **AEC-Q100, Grade 1** (TA −40…+125 °C) | karta s. 1 |
| 4 | Temperatura | TJ −40…+150 °C — obejmuje SYS-ENV-003 (−40…+50 °C) i wnętrze obudowy z dużym zapasem | karta s. 4 |
| 5 | Zasilanie i pobór | VIN 3–40 V zalecane, **45 V maks. bezwzględne przez 200 ms** — spełnia regułę „wszystko na wejściu ≥ 40 V” (rozdz. 13.1). **IQ: 1,9 typ. / 3,5 µA maks. przy IOUT = 0; 2,7 / 4,5 µA maks. przy IOUT = 0,2 mA** (DRV), VIN 6–40 V, TJ −40…150 °C. Wyłączony (EN = 0): 0,3 / 1 µA | karta s. 4–5 |
| 6 | Piny sterujące i stan bez sterowania | Jedyny pin sterujący EN: VIL ≤ 0,7 V, VIH ≥ 2 V, prąd 10 nA, znosi napięcie VIN. **Stanu przy braku sterowania karta nie podaje** — EN łączony na stałe z VIN (dozwolone: VEN 0…VIN) | karta s. 4–5, 11 |
| 7 | Zanik szyn | Jedyna szyna to VIN z akumulatora. Przy zaniku wyjście opada, domenę przejmuje superkondensator. **Zachowania przy napięciu na wyjściu wyższym niż na wejściu karta nie podaje** — dioda blokująca przed superkondensatorem | karta (brak danych) |
| 8 | Limity ochron | Ograniczenie prądu 180–690 mA (VOUT = 90 % wartości), wyłączenie termiczne 175 °C typ. z histerezą 20 °C; **tabela 6-1 podaje 160 °C — niespójność karty, bez znaczenia przy obciążeniu rzędu µA**. Dokładność ±1,5 % — **gwarantowana dopiero od IOUT = 1 mA**; przy µA niegwarantowana, za diodą i tak poniżej 3,6 V (maks. VBAT) | karta s. 5–6, 11–12 |
| 9 | Zakresy wobec wymagań | Brak rejestrów i timerów. **Kondensator wyjściowy 1–200 µF efektywnie, ESR 1 mΩ–5 Ω** — superkondensator wolno dołączyć wyłącznie za rezystorem i diodą. Spadek napięcia nieistotny: wejście ≥ 6 V przy pracy, przy rozruchu domenę trzyma superkondensator | karta s. 4, 18 |
| 10 | **Czego NIE robi** | (1) **Nie blokuje prądu wstecznego** (karta nie podaje) — dioda blokująca obowiązkowa. (2) **Nie znosi odwrotnej polaryzacji** (VIN ≥ −0,3 V) — zasilany za diodą Schottky'ego gałęzi logiki. (3) **Nie jest stabilny z superkondensatorem bezpośrednio na wyjściu** (≤ 200 µF). (4) Nie sygnalizuje stanu wyjścia — utratę domeny wykrywa procesor (DTC-SYS-12) | jw. |
| 11 | Dostępność | TME — nie znaleziono; **Mouser 8047 szt.**; Farnell — nie znaleziono; **DigiKey 3783 szt.**, termin 12 tygodni | Findchips, 4.11.2026 |

**Węzeł zasilania:** za diodą Schottky'ego i filtrem LC, równolegle do gałęzi TJA1043 BAT. W pracy domenę podtrzymywaną zasila VDD procesora (przełącznik wewnętrzny STM32), więc pin VBAT pobiera wtedy prąd pomijalny.

**Odrzucone:** utrzymywanie 3,3 V przez PMIC w uśpieniu — karta nie przewiduje stanu z włączonym 3,3 V i małym poborem (STANDBY 5.4.20, ACTIVE 5.4.23); poboru w ACTIVE karta nie podaje, przy pracującej przetwornicy to rząd mA (szacunek), a watchdog wymaga odpowiedzi co ~20 ms.

### 4.7 Ogniwo domeny podtrzymywanej CR2032 w gnieździe — arkusz kwalifikacji (29.11.2026)

**Status: przyjęte — decyzja Pawła 29.11.2026: ogniwo żaroodporne, wymienne w gnieździe (zmienia O-066). Schemat: arkusz 1.3. Obliczenia: `scripts/podtrzymanie.py`.** Pytanie Pawła o ładowaną CR2032: CR2032 to ogniwo pierwotne — ładowanie zabronione (Maxell: gaz, zwarcie wewnętrzne); ładowalne odpowiedniki odrzucone niżej.

| # | Pole | Wartość | Źródło |
|---|---|---|---|
| 1 | Numer zamówieniowy | **Ogniwo jest elementem wymiennym — wymaganie zamiast numeru:** CR2032 Li-MnO2, 3 V, zakres pracy **co najmniej −40…+85 °C**, wersja bez blaszek. Spełniają: Murata **CR2032W** (−40…+125 °C), Panasonic **CR2032A** (−40…+125 °C), Maxell CR2032HR (−40…+125 °C), Murata CR2032X (−40…+85 °C). **Gniazdo:** SMD z zatrzaskiem ogniwa, **Renata SMTU2032-C** (zatrzask ogniwa) — decyzja Pawła 29.11.2026 | Murata CR2032W (XII 2019); Panasonic CR2032A (2024, stan II 2026); Maxell i Murata — strony serii |
| 2 | Cykl życia | CR2032W: DigiKey 29.11.2026 — „po wyczerpaniu zapasu nie będzie sprzedawany przez DigiKey” (sygnał do obserwacji, nie NRND producenta); CR2032A: karta aktualna (II 2026). Gniazdo SMTU2032-C: Active (Future Electronics) | DigiKey, Future, Panasonic |
| 3 | Kwalifikacja | Ogniwa: **bez AEC** (Panasonic: przeznaczenie m.in. motoryzacja, TPMS — bez deklaracji kwalifikacji); UL1642. Gniazdo: bez AEC; UL E218732 | karty; Farnell (opis Renata SMTU 2032) |
| 4 | Temperatura | Ogniwa −40…+125 °C (CR2032W, CR2032A), gniazdo −40…+100 °C — obejmują SYS-ENV-003 (−40…+50 °C) i wnętrze obudowy ≤ 83 °C (rozdz. 9.2). **Zwykłe CR2032: Maxell −20…+85 °C, Panasonic −30…+85 °C — nie spełniają −40 °C** | karty Maxell CR2032, Panasonic CR-2032; Renata (strona serii SMTU) |
| 5 | Zasilanie i pobór | 3 V, **210 mAh** do 2,0 V, 20 °C; samorozładowanie < 1 %/rok w temperaturze pokojowej. Pobór domeny STM32 (RTC + LSE): typ. 0,525 µA (3 V, 25 °C), 0,91 µA (85 °C); **maksimum karta nie podaje → przydział 3 µA**. Czas pracy ogniwa: **najgorzej 5,8 roku, typowo ponad 20 lat** (założenie: 80 % pojemności powyżej 2,45 V) | Murata, Panasonic; ST DS12712 Rev 1 tab. 37; `scripts/podtrzymanie.py` |
| 6 | Piny sterujące i stan bez sterowania | Brak. Biegunowość: ogniwo włożone odwrotnie blokuje D1301 | arkusz 1.3 |
| 7 | Zanik szyn | Ogniwo zasila domenę zawsze, gdy nie ma VDD (uśpienie, odłączony akumulator); przy VDD procesor przełącza domenę na VDD. Przerwa styku gniazda lub wymiana ogniwa bez VDD: C1302 10 µF podtrzymuje **najgorzej 1,4 s, typowo 19 s**, potem domena ginie (DTC-SYS-12, DTC-SYS-08) | `scripts/podtrzymanie.py` |
| 8 | Limity ochron | Ogniwo bez ochron. Obwód: **D1301 onsemi SBAS116L** (do 22.12.2026 Nexperia BAS416-Q; IR ≤ 5 nA przy 75 V) blokuje prąd do ogniwa — ST AN5093 2.1.3: przy starcie, gdy VDD > VBAT + 0,6 V, prąd może wpływać do źródła VBAT; **R1301 1 kΩ** ogranicza go do ≤ 0,4 mA przy zwartej diodzie; **firmware: VBE = 0** (ładowanie VBAT nigdy nie włączane) | onsemi BAS116LT1/D (SBAS116LT1G, AEC-Q101); ST AN5093 Rev 2 |
| 9 | Zakresy wobec wymagań | VBAT 1,55–3,6 V: **2,10–2,65 V przy ogniwie 3,0 V**; ≥ 1,55 V do ogniwa 2,45 V (VF diody ≤ 0,9 V — wartość przy 1 mA jako ograniczenie górne) | ST DS12712 Rev 1 tab. 17; `scripts/podtrzymanie.py` |
| 10 | **Czego NIE robi** | (1) **Nie znosi ładowania** — VBAT_MCU zasilane z innego źródła wyłącznie przez D1301. (2) **Zwykłe CR2032 nie pracują w −40 °C** — wymiana tylko na typ z wiersza 1 (napis na sitodruku). (3) **Styk gniazda pod drganiami nie jest gwarantowany** — C1302 pokrywa przerwy do ~1,4 s; profil drgań SYS-ENV-006 otwarty. (4) **Nie sygnalizuje wyczerpania** — ostrzeżenie DTC-SYS-19 z pomiaru VBAT/3 (ECU-PWR-014): zapala się przy ogniwie ok. 2,56–2,81 V, przed utratą domeny (1,9–2,15 V) | jw. |
| 11 | Dostępność | Gniazdo SMTU2032-C: **✅ Mouser 4809 szt. (SMTU2032-C.TR), TME 264 szt. (SMTU 2032-C)** — 29.11.2026. Ogniwo: DigiKey CR2032W 3500 szt.; pozostałe typy — do sprawdzenia przy zakupie (O-068) | DigiKey, Mouser |

**Odrzucone (29.11.2026):** ładowanie CR2032 — zabronione (ogniwo pierwotne); **ML2032** (Maxell, ładowalne Li-Mn) — zakres pracy −20…+60 °C i napięcie ładowania ≤ 3,3 V, a gałąź ładowania dawała do 3,35 V; **LIR2032** (Li-ion) — ładowanie do 4,2 V, powyżej VBAT maks. 3,6 V; **superkondensator** (KEMET FCS0H224ZFTBR24 policzony) — podtrzymanie najgorzej ~8 h, typowo ~2,4 doby, zegar ginie po zimie z odłączonym akumulatorem; **stały stabilizator TPS7B8133** — niepotrzebny przy ogniwie, −4,5 µA; ogniwo lutowane (z blaszkami) — decyzja Pawła: wymienne w gnieździe.

## 5. Złącze i sygnały

**Bilans obwodów — przeliczony 20.12.2026 z etykiet wszystkich arkuszy (`scripts/zlacze_bilans.py`; skrypt zgłasza etykietę „→ 8” bez pozycji w bilansie i sprawdza przydział pinów arkusza 8.1).** Dwa złącza (decyzja Pawła 3.11.2026): **złącze zapłonu** J3101 oddziela wysokie napięcie i impulsy prądu od sygnałów; **złącze główne** J8101 — **TE AMPSEAL 35, styki złocone** (decyzja Pawła 20.12.2026).

| Grupa | Obwody | Styki |
|---|---|---|
| Zasilanie ECU | B+ (szczyt 17,2 A + aux), masa mocy | **2 + 2** — styki AMPSEAL złocone 17 A, po 8,6 A na styk |
| Zasilanie HMI (ECU-PWR-011) | +12 V przez przełącznik domyślnie załączony; masa HMI — wspólny pin z powrotem przycisków (20.12.2026, wiersz „Wejścia cyfrowe”) | 1 |
| Czujnik wału | VR+ (wspólny z Hallem *[opcja]* — 20.12.2026), VR− | 2 |
| Czujniki analogowe | temp. cieczy, temp. powietrza, bieg, TPS *(B/C)*, ciśnienie *(B/C, O-060)*, prąd akumulatora *(opcja, ECU-AUX-003)* | 6 |
| Wspólne czujników | +5 V (VSOUT1), masa czujników | 2 |
| Wejścia cyfrowe | kill, start, **wspólny powrót masy przycisków i masa HMI** (3.11.2026; z masą HMI od 20.12.2026), prędkość koła, wałek *(4T)* | 5 |
| Wtrysk *(B/C)* | wtryskiwacz 1, 2 (~1 A) | 2 |
| CAN | H, L | 2 |
| Lampa LED | wyjście PWM jasności (ECU-AUX-005) | 1 |
| Wyjścia PROFET | OUT1–OUT8, konfigurowalne w aplikacji, do 6 A (w tym plus cewki przekaźnika rozrusznika ≤ 5,4 A) | 8 |
| Rozrusznik | klucz masy przekaźnika (ECU-SAF-022), 5,4 A | 1 |
| Zapłon (J3101) | uzwojenie wzbudzające (WN), wyjście na cewkę (WN), 2 × masa zapłonu | 4 |
| **Razem** | **38 obwodów** | **38** (21 sygnałowych, 9 średnich, 4 zasilania, 4 zapłonowe) — **J8101 AMPSEAL 35: 34 + 1 zapasu; J3101: 4** |

**Kwalifikacja złączy (20.12.2026; wariant A z 19.12.2026 — Molex MX150 — unieważniony, gniazda wycofywane):**

| Pole | J8101 — TE AMPSEAL 35 (złoto) | J3101 — Molex MX150L 2 × 2 |
|---|---|---|
| 1. Numery | gniazdo PCB 1-776163-1 (kątowe, piny złocone, klucz 1, z uszczelką); wtyk 776164-1 (klucz 1); styki 770854-3 luzem / 770520-3 taśma (złocone, 0,5–1,25 mm²); zaślepka 770678-1; zaciskarka 58529-1 + matryca 58529-2 (zamiennik 2217748-1); wyjmak — do ustalenia w kroku BOM | gniazdo PCB 19427-0032 (2 × 2, cyna, bez kołnierza); wtyk 19418-0005 (CPA, uszczelka czerwona, 18–22 AWG); styki 19420-0010 luzem / 19420-0002 taśma (cyna, 18–22 AWG); zaciskarka 63811-4400; wyjmak 63813-1500 |
| 2. Status | 1-776163-1, 776164-1, 776286-1, 770854-3, 770678-1 — Active (TE, Mouser, DigiKey; 20.12.2026). Gniazdo cynowane 776163-1: Mouser 0 szt., strona TE „niedostępny” — tylko złoto | 19418-0005, 19420-0010, 63811-4400, 63813-1500 — Active (Molex). **19427-0032: Molex nie podaje statusu** (część poza katalogiem online), Mouser bez oznaczenia wycofania, 960 szt. zamówionych na 04.2027 — potwierdzić u Molex |
| 3. Kwalifikacja | IP67 / IP6K9K po złożeniu (TE); PS 108-1329, AS 114-16016; brak kwalifikacji AEC (element bierny) | UL 1977, IP67; Molex: **nie do zastosowań z wymaganiami USCAR-2, USCAR-25** — próba wibracyjna złącza na prototypie (SYS-ENV) |
| 4. Temperatura | złoto −40…+125 °C (cyna −40…+105 °C) wobec obwiedni ECU | −40…+125 °C (styki −55…+125 °C) |
| 5.–7. Zasilanie, piny sterujące, zanik szyn | nie dotyczy (element bierny; klucz 1 — mechaniczny) | nie dotyczy |
| 8. Limity | styk 17 A (złoto, 16 AWG); **250 VAC** — bez pinów WN (ECU-IGN-027); IP67 / IP6K9K | 18 A; **600 V**; próba izolacji 2200 V AC; IP67 |
| 9. Zakresy | 35 gniazd (34 zajęte + 1 zapas); **10 cykli łączenia**; przewód 0,5–1,25 mm², izolacja 1,7–2,7 mm | 4 obwody; 25 cykli (cyna); przewód 0,35–0,8 mm², izolacja 2,36–2,74 mm |
| 10. Czego NIE robi | nie przenosi WN (250 VAC); nie znosi częstego wypinania (10 cykli — na stanowisku przedłużacz wiązki); nie przyjmie przewodu > 1,25 mm² ani izolacji < 1,7 mm (uszczelka) | brak prób motoryzacyjnych (wibracje — do sprawdzenia); nie uszczelni cienkościennego przewodu samochodowego (izolacja < 2,36 mm); bez ekranu |
| 11. Dostępność | TME: 776164-1 320 szt. + magazyn zewnętrzny, 770854-3 na stanie, 1-776163-1 w ofercie (stan do sprawdzenia); Mouser: 1-776163-1 2 696 szt., 776164-1 ok. 12 300 szt., 776286-1 7 146 szt., 770854-3 58 730 szt.; DigiKey 770678-1 Active (20.12.2026) | Mouser: 19427-0032 51 szt. (26 tyg.), 19420-0010 3 679 szt.; 19418-0005 — stan w kroku BOM |

**Jedno złącze z zapłonem — odrzucone:** Deutsch DRC 60 za duże (19.12.2026); AMPSEAL 250 VAC nie spełnia ECU-IGN-027; zasilanie przeniesione do złącza zapłonu wymaga pustych gniazd wokół pinów WN (MX150L 2 × 5 lub 2 × 6) — bez zysku wymiaru (20.12.2026).

**Złącze zapłonu (4 piny albo piny w złączu głównym; odstępy i napięcie probiercze wg ECU-IGN-027):** wyjście na cewkę — wspólny pin, obsadzenie zależne od wariantu (impuls CDI w A, dolny klucz TCI ~6–8 A w B/C); uzwojenie wzbudzające (A; 1 pin, jeśli ma koniec na masie, 2 — jeśli pływające; pomiar krok 2) — **w B/C ten pin dostaje fazę alternatora do rozpoznania kierunku obrotu i nie może mieć innego przydziału** (decyzja Pawła 5.12.2026, O-074); **masa mocy zapłonu** — wyładowanie CDI to impuls rzędu dziesiątek amperów (typowo, do potwierdzenia pomiarem), w B/C wraca nią prąd cewki; nie może iść przez masę logiki.

**Identyfikacja wariantu HMI — po CAN, bez pinu** (decyzja Pawła 3.11.2026, SYS-COM-009).

**Interfejs ECU – przednia lampa LED z wejściem PWM (ECU-AUX-005, decyzje Pawła 26.11.2026)** — wytyczne do projektu lampy:

| Strona | Wymaganie |
|---|---|
| ECU | N-MOSFET onsemi BVSS138L, otwarty dren do masy ECU, **bez podciągania** (arkusz 5.3, `scripts/lampa_pwm.py`); ochrona sprzętowa przed trwałym zwarciem do masy i do +B do 18 V — **bierna: 1 kΩ szeregowo** (ERJ-P08, 18 mA i 320 mW przy 18 V, bez firmware); dioda ESD PESD1IVN24-A (zatwierdzona przez Pawła 8.12.2026); odczyt zwrotny poziomu linii (PA3) przez dzielnik ze słabym ściąganiem do masy — przerwa czytana jako stan niski; PWM z timera (PA2) 100 Hz – 5 kHz, domyślnie 1 kHz |
| Lampa | **Podciągnięcie linii PWM do napięcia logiki drivera: 10–22 kΩ do 5 V albo 4,7–22 kΩ do 3,3 V (przy 5 kHz ≤ 10 kΩ)** — bez niego ECU zgłasza przerwę; mocniejsze podciągnięcie z rezystorem ochronnym ECU 1 kΩ podnosi stan niski ponad próg lampy (arkusz 5.3, `scripts/lampa_pwm.py` p. 6). **HighBeam A1 (arkusz 04 lampy): R1 = 10 kΩ przez D1 do VREF5** — decyzja Pawła 8.12.2026, było 1,5 kΩ: stan niski 1,7 V wobec progu komparatora 1,17 V, lampa zawsze na pełnej jasności; z 10 kΩ 0,38 V niski, 3,4 V wysoki; filtr RC przed wejściem DIM (kilka kΩ, kilkaset pF); próg stanu niskiego wejścia ~1 V lub wyżej — różnica mas ECU–lampa 0,1–0,3 V przy prądzie lampy 2–3 A; zasilanie 12 V z kanału mijania ECU |
| Polaryzacja | Ustawiana w aplikacji — ECU dopasowuje wypełnienie do tego, czy driver świeci przy stanie wysokim, czy niskim |
| Zalecenie (projekt lampy) | Przy braku zmian na linii dłużej niż ~50 ms lampa przechodzi na własny poziom domyślny — np. jasność mijania |
| Moc lampy | **Cel: 35 W** (decyzja Pawła 26.11.2026) — jak fabryczny halogen, więc mieści się w ładowaniu motocykla (Z33), a LED daje kilka razy więcej światła; ~3 A przy 12 V (driver stałej mocy pobiera więcej przy niskim napięciu). **Granica kanału PROFET: 7,5 A** (prąd nominalny BTS7008-2EPA) |
| Pojemność wejściowa lampy | **≤ 50 µF** — PROFET włącza się z narastaniem do 0,9 V/µs, więc prąd ładowania ≈ C × 0,9 V/µs ≈ 45 A przy progu przeciążenia 65–85 A (150 °C); większa pojemność wymaga łagodnego startu w lampie |

⚠️ **Bilans dotyczy obwodów, nie przekrojów** — przekroje, zabezpieczenia i obciążalność styków z deratingiem przy 50 °C (SYS-ENV-003) w O-030.

**Przyciski start i kill switch idą bezpośrednio z kierownicy do ECU** przez główne złącze, niezależnie od kabla przycisków HMI. Podział: 4 przyciski HMI = obsługa systemu; start i kill = sterowanie silnikiem.

Rozważona i odrzucona obsługa kill switcha przez HMI i CAN:

- **Kill switch to funkcja bezpieczeństwa.** Awaria oznacza „nie mogę zatrzymać pracującego silnika" — scenariusze to zablokowana przepustnica, upadek z przygniecionym motocyklem, silnik w rozbiegu. Przepuszczenie przez trzy dodatkowe punkty awarii (firmware HMI, magistrala, firmware ECU) tworzy sytuację, w której zawieszenie oprogramowania wyświetlacza odbiera możliwość zgaszenia silnika. **Standardowe rozwiązanie motocyklowe działa fail-safe: obwód normalnie zamknięty, przerwanie przewodu gasi silnik. Przez CAN tej właściwości nie da się odtworzyć.**
- **Przycisk startu — opóźnienie.** Przy uśpionym ECU łańcuch to naciśnięcie → wybudzenie HMI → ramka CAN → wybudzenie ECU → rozrusznik. Setki milisekund zwłoki przy funkcji, która ma reagować natychmiast.

**Czujnik fazy wałka rozrządu (4T):** nie znaleziono potwierdzenia, że jednocylindrowe enduro 4T go mają — dokumentacja diagnostyczna wymienia tylko czujnik wału korbowego, co jest zgodne z praktyką dla jednocylindrowców. **Pin zarezerwowany mimo to** — koszt jednego pinu wobec przeprojektowania płytki, gdyby okazał się potrzebny.

**Czujnik prędkości koła — potwierdzone 25.11.2026 (Paweł, O-032):** fabryczny **kontaktron**, 2 przewody; fabryczny licznik podciąga linię do 3,3 V, przejście magnesu zwiera ją do 0 V. Dodatkowy pin niepotrzebny. **Czujnik podłączony wyłącznie do ECU** (decyzja Pawła) — fabryczny licznik odłączony od czujnika, prędkość i przebieg pokazuje HMI; równoległe połączenie wprowadziłoby 5 V z ECU na wejście 3,3 V licznika. Podciągnięcie z VSOUT1 **stałe** (decyzja Pawła 3.12.2026 — przełączanie przez PB4 nic nie dawało, VSOUT1 i tak jest wyłączone w uśpieniu; arkusz 4.3: 2,2 kΩ + dioda blokująca), ~2 mA — w budżecie VSOUT1 (3.3) i wystarczające jako prąd styku kontaktronu. **Koło przednie 21" (Paweł):** opona 90/90-21 — średnica ~695 mm, **obwód ~2180 mm** — wartość domyślna w konfiguracji, do kalibracji pomiarem toczenia. Jeden magnes = jeden impuls na obrót: przy 1 km/h obrót koła trwa ~8 s. **Drgania styku:** filtr RC na wejściu, stała ~100 µs, i blokada 5 ms po przyjętym zboczu — przy 200 km/h impulsy co ~39 ms, więc blokada nie gubi impulsów.

---

### 5.1 Wejścia analogowe — odniesienie, dzielniki, ochrona (O-025, 9.11.2026)

**Odniesienie (decyzja Pawła 9.11.2026):** VREF+ = VDDA, czyli VDD3/5 przez filtr LC. Bez wewnętrznego bufora VREFBUF i bez zewnętrznego źródła. Pomiary bezwzględne korygowane w każdym cyklu przez **VREFINT** procesora; VREF+ sprawdzane względem **VMON_BG PMIC 2,5 V ±2 %** (karta PMIC tab. 5-4) — `firmware.md` B.2.4, DTC-SYS-17.

**Każda szyna krytyczna ma dwie niezależne drogi pomiaru i sprzętowy nadzór PMIC:**

| Szyna | Nadzór sprzętowy PMIC (bez procesora) | Pomiar 1 (dzielnik ECU) | Pomiar 2 (multiplekser PMIC) |
|---|---|---|---|
| VDD3/5 → VDDA/VREF+ | UV → RESET, OV → ENDRV niski | VREFINT procesora | VMON_BG 2,5 V ±2 % (A.8) |
| VDD5 | OV → ENDRV niski; UV — flaga | PD14 | VDD5/2, −2,25…+0,75 % (A.1) |
| VSOUT1 | UV/OV — flagi; ograniczenie prądu | PC2 | VSOUT1/4, −0,5…+1,2 % (A.4) |
| B+ | VBATP UV/OV | PE15 | VBATP/10, −5…+5,5 % (A.6) |
| Pin VBAT procesora (domena podtrzymywana) | — | wewnętrzny kanał VBAT/3 | — |

**Reguły dla wszystkich wejść:**
- **Czujniki stosunkowe** (zasilane z VSOUT1) liczone jako stosunek do VSOUT1 zmierzonego w tym samym cyklu ADC (ECU-SEN-011) — błąd odniesienia się znosi.
- **NTC w wiązce:** rezystor podciągający z **VSOUT1**, nie z VDDA — VSOUT1 znosi zwarcie przewodu do akumulatora (−2…18 V), VDDA nie (stabilizator nie odbiera prądu, zasilanie wsteczne podniosłoby VREF+ wszystkim kanałom). Utrata VSOUT1 = wartości zastępcze, zgodnie z DTC-PWR-08a.
- **NTC na płytce:** rezystor podciągający z VDDA — pomiar stosunkowy do VREF+, odporny na błąd odniesienia.
- **Wejścia z wiązki (ECU-SEN-018) — reguła poprawiona 5.12.2026 (O-073, decyzja Pawła):** **dzielnik samoograniczający 47 kΩ / 10 kΩ (k = 0,175)**, rezystory 1 %, ≤ 100 ppm/K. Piny ADC procesora nie mają diody do VDD — „dodatnie wstrzykiwanie nie jest możliwe” (DS12288 Rev 6 tab. 15), więc rezystor szeregowy niczego nie ogranicza, napięcie na pinie wyznacza sam dzielnik. Kryteria przy zwarciu przewodu do 18 V: (1) procesor pracuje przy VDD = 3,00 V (próg UV PMIC) — piny TT ≤ VDD + 0,3 = 3,30 V (warunki pracy, tab. 17 — gwarancja braku wpływu na inne kanały), FT ≤ 5,5 V; (2) procesor bez zasilania (uśpienie) — ≤ 4,0 V dla FT i TT (wartości graniczne, tab. 14). 47 k / 10 k daje w najgorszym przypadku 3,26 V; czujniki 0,5–4,5 V mają 871 kodów zakresu (`scripts/wejscia_adc.py`). Kondensator przy pinie dostarcza ładunek próbkowania. Poprzednia reguła (dzielnik ≤ 0,6 + rezystor szeregowy ≥ 7,5 kΩ, „prąd wstrzykiwany ≤ 1 mA”) dawała 10,8 V na pinie — błędna. Zwarcie do B+ w trakcie zrzutu obciążenia (35 V) to dwie usterki naraz — poza analizą. **Pojedyncza usterka dzielnika (O-076, decyzja Pawła 21.12.2026):** na pinach TT_a (PC1, PD8, PA4, PB13, PE7, PD14, PA3) i na PE15 dolny rezystor = **2 × 20,0 kΩ równolegle** (jak w pomiarach WN na PC0/PC4) — rozwarcie jednego daje ≤ 1,7 V (wejścia ≤ 5 V), ≤ 3,64 V (VDD5) i ≤ 2,4 V (akumulator 16 V) zamiast napięcia źródła; odczyt rośnie × 1,70 / × 1,33 / × 1,85 — wykrywalność per kanał w specyfikacji diagnostyki firmware (`scripts/wejscia_adc.py` p. 5). Piny FT_a z jednym rezystorem (PE12, PE8, PC2): rozwarcie → ≤ 5,0 V ≤ 5,5 V.
- **Dzielniki pomiarów bezwzględnych:** rezystory cienkowarstwowe ≤ 1 %, TCR ≤ 100 ppm/K; **akumulator 0,1 %, TCR ≤ 25 ppm/K** — inaczej ECU-SEN-006 (±0,2 V przy 16 V) nie mieści się w budżecie: VREFINT ±0,6 % (Z24) + dzielnik 0,2 % + ADC 0,3 % ≈ 1,1 % = 0,18 V.

| Pin | Sygnał | Źródło | Odniesienie | Dzielnik / zakres | Tolerancja | Filtr | Ochrona |
|---|---|---|---|---|---|---|---|
| PC0 | Napięcie kondensatora zapłonowego (A); **prąd cewki (B/C)** — R3510 1,00 kΩ z bocznika 68 mΩ na ten sam dolny rezystor: 61,8 mV/A, 10,7 A → 0,66 V, 13 mA/LSB; R3301–R3305 w B/C nieobsadzone (`scripts/tci.py` pkt 7) | obwód WN | bezwzględne, VREFINT | **1 : 501** (5 × 1,00 MΩ HV73V2B / 2 × 20,0 kΩ 0,1 %) — 1500 V → ≤ 3,05 V (arkusz 3.3, 4.12.2026) | 0,5 % / 0,1 %; błąd ≤ 3,8 % + 1,6 V (`scripts/pomiary_wn.py`) | 470 pF, τ = 4,7 µs; ciągła konwersja ADC1 z watchdogiem 380 V (ECU-IGN-041) ; ostatnia próbka przed iskrą (ECU-IGN-028) | **dzielnik samoograniczający** — bez diod i bez wstrzykiwania (O-073); dwa rezystory dolne równolegle |
| PC4 | Napięcie uzwojenia wzbudzającego (A); **faza alternatora (B/C) — kierunek obrotu, O-074** | obwód WN, przewód uzwojenia przed D3102, **ze znakiem** (od 31.12.2026) | bezwzględne, VREFINT | **1 : 751, zero w VDDA/3 = 1,10 V** (R3316 ‖ R3317 do masy, R3318 do VDDA), zakres ok. −800…+1600 V; **B/C: 1 : 67,7** bez przesunięcia (R3316/R3317 150 kΩ, R3318 nieobsadzony, samoograniczenie do 215 V, Z49) | jw. | 470 pF, τ = 3,1 µs; ciągła konwersja ADC2, **okres ≤ 5 µs**; progi −8 V / −4 V — impulsy, napięcie ujemne na końcu wypustu — obrót w przód (C.1.12, ECU-IGN-019), brak dodatniego > 10 V — STOP (ECU-SAF-021) | jw. |
| PE7 | Drabinka kill switcha | VDD5 | stosunek do VDD5 (PD14, ten sam cykl) | **0,175** (47 k / 10 k; 18 V → 3,16 V) | 1 % | RC 82 µs + filtr 0,1 ms przed oknami | dzielnik sam ogranicza (O-073), arkusz 4.3 |
| PD14 | Szyna VDD5 | VDD5 | bezwzględne, VREFINT | 0,5 — 10 k / 10 k (5,45 V → 2,73 V) | 0,1 % | RC, fg ≈ 100 Hz | płytka |
| PC2 | VSOUT1 | VSOUT1 | bezwzględne, VREFINT; mianownik pomiarów stosunkowych | **47 k / 10 k, 0,1 %** — ten sam dzielnik co wejścia z wiązki, błędy dzielników znoszą się w pomiarach stosunkowych (5.12.2026) | 0,1 % | RC, fg ≈ 100 Hz | dzielnik sam ogranicza |
| PE15 | Akumulator | VBAT_IN (przed diodą D1102) przez klucz BSS84AK sterowany z VDD3_3 — bez poboru w uśpieniu (rozdz. 6.1, arkusz 4.4) | bezwzględne, VREFINT | **115 k / 10 k = 0,08** (40 V → 3,2 V) | **0,1 %, ≤ 25 ppm/K** | RC, fg ≈ 10 Hz | TVS wejścia (rozdz. 4.4) |
| PD9 | PMIC DIAG_OUT | PMIC | bezwzględne; dostarcza VMON_BG | bez dzielnika (PMIC ogranicza do VDDIO) | karta PMIC tab. 5-4 | bez filtra; **długi czas próbkowania** — rezystancja wyjścia 3–200 kΩ | płytka |
| PE13, PD13, PE14, PB12 | PROFET 1–4, prąd IS | wyjście prądowe PROFET | bezwzględne, VREFINT | rezystor IS: napięcie przy prądzie usterki ≤ 3,3 V | rezystor 1 %; rozrzut współczynnika IS z karty BTS7008 | RC, fg ≈ 1 kHz | płytka |
| PE9, PE11 | NTC przy bloku CDI, NTC w sekcji mocy | VDDA | **stosunek do VREF+** | TDK NTCGS163JF103FT8 (10 kΩ ±1 %, B 3453 K ±1 %, −55…+150 °C, AEC-Q200) + 4,7 kΩ 0,1 % z VDDA | błąd ECU ±0,5 K, czujnik ±1,7 K przy 120 °C (`scripts/pomiary_wewn.py`) | RC 100 nF | płytka, arkusz 4.4 |
| PC1, PE12 | NTC cieczy, NTC powietrza | **VSOUT1** | stosunek do VSOUT1 | podciągnięcie 0,1 % + dzielnik **47 k / 10 k 0,1 %**; **R_PU jeden dla wszystkich motocykli (8.12.2026): PC1 ciecz 2,2 kΩ, PE12 powietrze 5,6 kΩ; krzywa czujnika w aplikacji** | czujniki NTC 2,5–10 kΩ: ciecz ≤ ±3 K w 10…110 °C, ≤ ±3,7 K w 0…120 °C; powietrze ≤ ±2,9 K w −20…+80 °C — `scripts/wejscia_ntc.py` | RC, fg ≈ 10 Hz | wiązka; PC1 TT_a, PE12 FT_a |
| PD8 | Bieg MLX90316 | VSOUT1 | stosunek do VSOUT1 | **47 k / 10 k** | 1 % | RC, fg ≈ 200 Hz | wiązka; TT_a |
| PA4 | TPS (B/C) | VSOUT1 | stosunek do VSOUT1 | **47 k / 10 k** | 0,5 % (ECU-SEN-003, kalibracja) | RC, fg ≈ 200 Hz | wiązka; TT_a |
| PE8 | Ciśnienie (B/C, rezerwa O-060) | VSOUT1 | stosunek do VSOUT1 | **47 k / 10 k** | 0,5 % | RC, fg ≈ 200 Hz | wiązka; FT_a |
| PB13 | Prąd akumulatora (opcja, ECU-AUX-003) | VSOUT1 | stosunek do VSOUT1 (2,5 V = 0 A) | **47 k / 10 k** | 1 % | RC, fg ≈ 100 Hz | wiązka; TT_a |
| PB2 | Kod wariantu A/B/C | VDDA | dzielnik 10 k / R_DÓŁ: A 3,32 k, B 10,0 k, C 30,1 k; okna 850–1250 / 1850–2250 / 2900–3300 kodów (`scripts/pomiary_wewn.py`) | — | rezystory 1 % | RC | płytka |
| wewn. | VREFINT | procesor | — | — | kalibracja fabryczna (Z24) | — | — |
| wewn. | Czujnik temperatury procesora (T1–T3) | procesor | bezwzględne, VREFINT, kalibracja TS_CAL | — | — | — | — |
| wewn. | VBAT/3 — zasilanie domeny podtrzymywanej | ogniwo CR2032 przez diodę (od 29.11.2026) | bezwzględne, VREFINT | 1/3 | — | — | — |

Wartości fg i rezystorów — kierunkowe, do przeliczenia przy schemacie z czasem próbkowania ADC.

### 5.2 Wiązka — przewody i zabezpieczenia (PROPOZYCJA 21.12.2026, do zatwierdzenia przez Pawła — O-030)

Z bilansu obwodów (`scripts/zlacze_bilans.py`) i kart złączy (rozdz. 5, kwalifikacja J8101 i J3101). Ograniczenia złączy: **AMPSEAL — przewód 0,5–1,25 mm², izolacja Ø 1,7–2,7 mm** (uszczelka); **MX150L — 18–22 AWG, izolacja Ø 2,36–2,74 mm**. Cienkościenny przewód samochodowy ISO 6722 FLRY-B ma Ø maks. 1,6 mm przy 0,5 mm², 1,9 mm przy 0,75 mm², 2,1 mm przy 1,0 mm² — **0,5 mm² nie uszczelni się w AMPSEAL**, więc najmniejszy przekrój w J8101 to 0,75 mm². Klasa temperaturowa przewodów: **≥ 105 °C** (ISO 6722 klasa C 125 °C przy przebiegu obok silnika).

| Obwody | Prąd (bilans) | Przewód | Zabezpieczenie |
|---|---|---|---|
| B+ (VBAT_IN, 2 styki J8101) | ≤ 17,2 A szczyt łącznie | 2 × 1,0 mm² FLRY-B od bezpiecznika do 2 styków | **bezpiecznik 20 A przy akumulatorze** (ISO 8820-3 mini) — jedyny bezpiecznik ECU; dalej PTC na płytce (F1101 logika, F5401 HMI) i ograniczenia PROFET |
| Masa mocy (2 styki) | ≤ 17,2 A | 2 × 1,0 mm² do głównego punktu masy (minus akumulatora) | — |
| OUT1–OUT8 (PROFET), RLY_N | ≤ 6 A / 5,4 A | 0,75 mm² FLRY-B | ograniczenie prądu i wyłączenie cieplne PROFET (BTS7008-2EPA); RLY_N (klucz masy Q5202) — w szereg z PROFET OUT3 (ECU-SAF-022), prąd ogranicza PROFET |
| HMI_PWR, GND_PRZYC (masa HMI i powrót przycisków) | ≤ 1 A | 0,75 mm² | F5401 PTC 0,75 A na płytce |
| CANH, CANL | 60 mA | 0,75 mm², **para skręcona** (~30 skrętów/m), do HMI razem z HMI_PWR i masą | TVS D6101 przy złączu |
| VR_A, VR_B | mA | 0,75 mm², **para skręcona**, ≥ 10 cm od przewodu WN | MAX9926 z filtrem (arkusz 4.1) |
| Czujniki (CLT_IN, IAT_IN, GEAR_IN, TPS_W, PRESS_W, IBAT_W), VSOUT1, masa czujników, wejścia cyfrowe (WHEEL_SW, CAM_IN, KILL_SW, START_SW), LAMP_OUT, INJ1/2_OUT | ≤ 1 A | 0,75 mm² | dzielniki samoograniczające i TVS przy złączu (rozdz. 5.1, O-073); VSOUT1 — ograniczenie PMIC 120–500 mA |
| **J3101: COIL_OUT + GND_IGN** | impuls CDI (dziesiątki A przez µs), TCI ≤ 8 A | **przewód ≥ 600 V**, 18–22 AWG, izolacja Ø 2,36–2,74 mm (np. UL1015 20 AWG — średnicę potwierdzić kartą przewodu), **para skręcona do punktu mocowania cewki** | brak (obwód zapłonu); ogranicznik napięcia i kill na płytce |
| **J3101: EXC_IN + GND_IGN** | ≤ 2,2 A szczyt | jw., ≥ 600 V, para skręcona do statora | brak |

**Czego ta propozycja nie rozstrzyga:** długości i trasy wiązki (zależą od motocykla), rodzaju koszulek i mocowań, przekrojów po stronie odbiorników (żarówki, pompa — dobór przy konfiguracji wyjść), wtyków po stronie czujników.

## 6. Uśpienie i wybudzanie

**Motocykle enduro nie mają stacyjki** — ECU jest stale podłączone do akumulatora.

**Wybrana architektura (decyzja Pawła 18.10.2026): w uśpieniu szyny 3,3 V i 5 V są wyłączone przez wyjście INH transceivera TJA1043.** Procesor, watchdog i cała logika są bez zasilania; czuwa wyłącznie TJA1043 zasilany z pinu BAT. To docelowe zastosowanie układu według producenta: karta TJA1043 opisuje INH jako *„inhibit output for switching external voltage regulators”*, a nota NXP AH1014 (rozdz. 6.3, rys. 30) pokazuje obie przetwornice — w tym zasilającą mikrokontroler — sterowane z INH.

**Zastąpiona architektura:** procesor w trybie Stop przy włączonych obu przetwornicach. Odrzucona z dwóch powodów: bilans uśpienia ~117–187 µA przy limicie 150 µA (O-023) oraz sprzeczność watchdoga z uśpieniem (O-013) — zasilony watchdog resetowałby śpiący procesor, a jego programowe wyłączanie tworzyłoby stan „silnik pracuje, nadzór wyłączony”. Wcześniejsze uzasadnienie odrzucenia INH („rozwiązanie samochodowe, w motocyklu niepotrzebne”) nie wytrzymało bilansu.

| Element | Praca | Uśpienie |
|---|---|---|
| TJA1043 | Normal | **Sleep** — zasilany z BAT, nasłuch wzorca wybudzenia na magistrali i zbocza na pinie WAKE, INH niesterowane |
| PMIC TPS65381A-Q1 (od 1.11.2026) | ACTIVE, IGN wysoki z INH | **STANDBY** — IGN niski (INH niesterowane), wszystkie szyny wyłączone |
| Procesor, pamięć, AIS2IH, czujniki | zasilane | **bez zasilania** |
| PROFET-y, driver wtrysku, blok CDI | wg stanu silnika | wyłączone |

**Skutek dla nadzoru (O-013):** watchdog jest zasilany zawsze wtedy, gdy zasilany jest procesor — nie istnieje stan „procesor pracuje, nadzór wyłączony” i nie istnieje programowy wyłącznik nadzoru (ECU-SAF-017).

**Skutek dla danych:** uśpione ECU nie ma RAM. Motogodziny, przebieg i stan usterek muszą być w pamięci nieulotnej przed zaśnięciem. Zatrzask K4 tego nie wymaga — ECU w AWARII nie usypia, a resety przeżywa w domenie podtrzymywanej (`firmware.md` B.4, O-014).

### 6.1 Bilans uśpienia ECU

Punkt odniesienia: **zaciski akumulatora, 12,0 V, +25 °C** (ECU-PWR-001). Dla elementów jeszcze niewybranych wartość jest **przydziałem**, który staje się kryterium doboru.

| Element zasilany z akumulatora w uśpieniu | µA maks. | Źródło |
|---|---|---|
| TJA1043, Sleep, pin BAT | 30 | karta (18 typ.) |
| Pin WAKE, prąd wejściowy | 10 | karta |
| PMIC TPS65381A-Q1, STANDBY (od 1.11.2026) | 75 | karta R1.5, maks. przy TJ < 85 °C (typowej karta nie podaje) |
| Zabezpieczenie przed odwrotną polaryzacją — dioda Schottky'ego | 0 | konstrukcja (rozdz. 4.4) |
| TVS na wejściu, upływ przy 12 V | ≤ 5 | przydział |
| 4× PROFET, wyłączone (od 16.11.2026) | ≤ 4 | przydział |
| Dzielnik pomiaru akumulatora, podciągnięcia kill switcha i czujników | 0 | **reguła: zasilane wyłącznie z szyn wyłączanych** |
| Przesuwnik przycisku START Q5201 BVSS138L (arkusz 5.2), zatkany — upływ (od 8.12.2026) | ≤ 1 | karta onsemi BSS138LT1/D: IDSS ≤ 0,1 µA przy 25 V, ≤ 0,5 µA przy 50 V (jak Q4301) |
| Klucz powrotu diod gaszących Q5101 (arkusz 5.1): upływ Zenera D5101 przez R5101 1 MΩ (od 7.12.2026) | ≤ 1 | przydział — karta Nexperia: IR ≤ 50 nA przy 10,5 V; przy 12,6–13 V (blisko VZ min 13,8 V) karta nie podaje |
| Klucz pomiaru akumulatora BSS84AK (arkusz 4.4), zatkany — upływ | ≤ 1 | karta Nexperia: IDSS ≤ 1 µA przy −50 V, 25 °C (≤ 2 µA przy 150 °C) — od 6.12.2026 |
| Przełącznik zasilania HMI, domyślnie załączony (od 3.11.2026) | ≤ 5 | przydział; obliczone ≤ 0,3 µA przy 12,6 V, ≤ 1,6 µA przy 14,4 V (arkusz 5.4, `scripts/hmi_zasilanie.py`, 31.12.2026) |
| Domena podtrzymywana procesora (RTC, LSE, rejestry) | 0 | **od 29.11.2026 zasilana z ogniwa CR2032, nie z akumulatora** (rozdz. 4.7); w ogniwie przydział 3 µA (typ. 0,525 µA — ST DS12712 tab. 37). Wcześniej: stabilizator 4,5 + domena 3 + superkondensator 5 µA |
| Kondensatory ceramiczne na VBAT_PROT (4 × 10 µF od 22.12.2026; wcześniej 6) | ≤ 2 | karta Murata (GCJ32EC71H106KA01L, od 23.12.2026): IR ≥ 500 Ω·F = 50 MΩ → ≤ 0,26 µA na sztukę przy 13 V |
| **Razem** | **≤ 134,0** | wobec limitu 150 µA, zapas 16,0 µA (8.12.2026: +1 µA dioda wykrycia START; 7.12.2026: +1 µA klucz powrotu diod gaszących; 6.12.2026: +1 µA klucz pomiaru akumulatora; 29.11.2026: −12,5 µA, domena z ogniwa; 28.11.2026: +2 µA kondensatory wejściowe; 16.11.2026: +1 µA czwarty PROFET). *Poprawka 4.11.2026: poprzednia suma 133 była zawyżona o 5 µA przez błąd dodawania (rzeczywiście 128); suma sprawdzana skryptem* |

Do potwierdzenia pomiarem T-PWR-001 na prototypie.

### 6.2 Reguły schematu dla TJA1043 (ECU i HMI)

Z karty TJA1043 (rys. 9) i noty AH1014 (rys. 30, rozdz. 6.3–6.4), sprawdzone na schematach graficznych 18.10.2026:

| Pin / obwód | Reguła |
|---|---|
| BAT | Za diodą zabezpieczającą; **ok. 1 kΩ szeregowo + ok. 10 nF** przy pinie |
| INH → wejście IGN PMIC (od 1.11.2026) | Przez rezystor szeregowy **≥ 10 kΩ** (zalecenie karty PMIC; spełnia też obciążenie INH ≥ 10 kΩ wg AH1014). IGN: próg 2–3 V, wewnętrzne ściąganie, odporność −7…40 V, upływ ≤ 50 µA, filtr 7,5–22 ms. **Bit podtrzymania IGN_PWRL nieużywany** — opadnięcie INH wyłącza PMIC |
| WAKE | Przełącznik do masy (przycisk startu; w HMI drabinka przycisków), **Rexbias ≤ 150 kΩ** do BAT za diodą, **RS ≥ 2,7 kΩ** szeregowo (maks. 15 mA pinu przy utracie masy, U do 40 V). **ECU: RS 3,3 kΩ, Rexbias 20 kΩ** — AH1014 rozdz. 6.4 (3 kΩ przy VBAT ≤ 40 V; Rexbias typowo 20 kΩ — prąd styku ok. 0,7 mA tylko przy wciśnięciu), sprawdzone z kartą TJA1043 Rev. 7.0 tab. 7 i 9 (28.11.2026). **HMI: RS 3,3 kΩ, Rexbias 2,2 kΩ** (decyzja Pawła 1.01.2027, rozdz. 8.3) |
| Linia przycisku startu do MCU | **Osobny przewód START_SW** (od 8.12.2026, decyzja Pawła): podciągnięcie 20 kΩ do VBAT_PROT, z WAKE_SW przez diodę (przycisk budzi ECU, USB nie udaje przycisku); w uśpieniu niesie napięcie akumulatora — przesuwnik Q4301 (4.3) |
| USB | **Nie budzi ECU** (decyzja Pawła 12.12.2026): port USB izolowany galwanicznie (rozdz. 6.5, arkusz 6.2), strona ECU izolatora bez zasilania w uśpieniu. Wcześniej (8.12.2026) tranzystor na WAKE_SW — usunięty |
| STB_N, EN | Wprost do portów procesora, **bez zewnętrznych rezystorów** — jak w schematach NXP (decyzja Pawła 18.10.2026). Stan przy niesterowanych pinach: założenie Z16 |
| ERR_N | Do wejścia procesora z włączonym wewnętrznym podciąganiem. Diagnostyka: Pwon, źródło wybudzenia, usterka magistrali, usterka lokalna |
| VCC / VIO | Z szyny 5 V / z szyny 3,3 V procesora (HMI 3,15 V). **VCC: 100 nF przy pinie** (AH1014 rozdz. 7.1.1: 47–100 nF), w HMI dodatkowo 10 µF (C607, `scripts/hmi_can.py`); **VIO: 100 nF do masy przy pinie 5** (AH1014 rys. 32, schemat dla TJA1043) — decyzja Pawła 1.01.2027, w ECU C6103, w HMI C603. Wcześniej (28.11.2026) do VCC: to zalecenie z rozdz. 8.9 dotyczy tylko TJA1051/3 i TJA1042/3, a pęknięty kondensator podałby 5 V na szynę 3,3 V (procesor znosi 4,0 V) |
| CANH, CANL | Terminacja dzielona (rozdz. 4.3) + **68 pF C0G** z każdej linii do masy — suma pojemności linii z TVS < 100 pF przy 500 kbit/s (AH1014 rozdz. 8.2; zmiana z ok. 100 pF 28.11.2026); TVS ≤ 20 pF — **TI ESD2CANFD24-Q1** (2,5 pF, ±24 V, 36 V przy 16 A, AEC-Q101; w ECU i HMI, decyzja Pawła 1.01.2027 — zamiast ESD2CAN24-Q1, której nie ma na stanie do kwietnia 2027; te same piny i pole; PESD2CAN z AH1014 rozdz. 8.3 ma u Nexperii status „Not for Design In”). Rezystory terminacji **1206, 0,25 W** — podwójne zwarcie w wiązce (CANH do +16 V i CANL do masy, ~1,1 W na rezystor) przerywa je; ryzyko przyjęte (decyzja Pawła 28.11.2026, `otwarte.md` 9) |
| SPLIT | **Do środka terminacji dzielonej** — wyjście 0,5·VCC stabilizuje poziom recesywny przy wyłączonym HMI (decyzja Pawła 28.11.2026; NXP TR1135). Przy zamienniku bez SPLIT (TCAN1043) pin 11 nieużywany |

### 6.3 Źródła wybudzenia

**Każda droga wybudzenia kończy się na transceiverze zasilanym z BAT, nigdy na procesorze.**

| Źródło | Droga |
|---|---|
| Przycisk startu | Pin WAKE TJA1043 w ECU — przez diodę D5202 z przewodu START_SW (arkusz 5.2) |
| ~~Podłączenie USB~~ | **Usunięte 12.12.2026** (decyzja Pawła): port USB izolowany, nie budzi ECU. Przed podłączeniem laptopa ECU budzi się przyciskiem na kierownicy albo krótkim START — aplikacja to podpowiada |
| Przyciski na kierownicy | Pin WAKE TJA1043 w HMI → HMI wstaje i nadaje → TJA1043 w ECU wybudza się z magistrali |
| Ramka CAN | Filtrowany wzorzec wybudzenia (dominujący–recesywny–dominujący); **każda zwykła ramka go spełnia** |

**Gdy ECU nie śpi, HMI też nie śpi** — ECU po wybudzeniu zawsze budzi HMI. Trwały stan „jeden węzeł pracuje, drugi śpi” jest do uniknięcia ze względu na różne podparcie napięciowe magistrali (AH1014, rozdz. 6.2.4).

**Świadomie odrzucone: wybudzanie sygnałem obrotów wału.** Trzy warianty i powody odrzucenia:

| Wariant | Powód odrzucenia |
|---|---|
| Dedykowany komparator nanomocowy na równoległej ścieżce VR | Dublowanie ścieżki sygnału — dwa układy, dwie drogi na PCB, możliwa rozbieżność wskazań. Dodatkowo **marginalna czułość przy kopnięciu**: sygnał VR przy obrotach rozruchowych ma 50–300 mV międzyszczytowo, a komparator ze stałym progiem i napięciem niezrównoważenia rzędu miliwoltów działałby na granicy. MAX9926 radzi sobie dzięki adaptacyjnemu progowi i czułości od 20 mV |
| Utrzymanie MAX9926 pod napięciem | Precyzyjny front-end analogowy pobiera miliampery, nie nanoampery: **4,7 mA typowo, 10 mA maksymalnie, brak jakiegokolwiek trybu shutdown**. To ~3400 mAh miesięcznie — więcej niż cały akumulator 3 Ah |
| Okresowe próbkowanie (RTC budzi procesor, kondycjoner włączany na krótko) | Przy krótkim oknie łatwo przegapić kopnięcie — zawodne dokładnie w scenariuszu, dla którego się to robi. W nowej architekturze dodatkowo niemożliwe bez zasilonego procesora |

**Scenariusze startu (O-024, decyzje Pawła 18.10.2026):**

| Scenariusz | Zachowanie |
|---|---|
| Start przyciskiem, ECU śpi | Nacisk budzi; **przycisk trzymany do gotowości (≤ 200 ms, ECU-PWR-003) uruchamia rozrusznik** przy kill switchu w RUN. Puszczony wcześniej — tylko budzi (ECU-SAF-018) |
| Kopnięcie, ECU śpi | **Najpierw przycisk** (start albo dowolny na kierownicy). Przy słabym akumulatorze — przycisk na kierownicy, żeby nie kręcić rozrusznikiem |
| Start z rozpędu (popych), ECU śpi | **Najpierw przycisk** — świadome ograniczenie. Po wybudzeniu popych działa normalnie |
| Praca bez HMI | **Pełna** — start, praca i usypianie bez HMI (SYS-COM-008), kod usterki DTC-COM-01 |
| Silnik zgasł w ruchu | ECU nie śpi (30 min od ostatniej pracy silnika) — restart z mapy natychmiast (ECU-IGN-019) |

Kopnięcie i popych przy uśpionym ECU wymagają przycisku — **do zapisania w instrukcji**.

**Po podłączeniu akumulatora** ECU albo wstaje samo, albo czeka na przycisk — karta tego nie rozstrzyga (założenie Z15). Oba zachowania są bezpieczne.

⚠️ **Pełna ścieżka startu nie jest zdefiniowana (O-024):** czy nacisk budzący uruchamia rozrusznik, start z rozpędu, praca bez HMI, sekwencja wobec czasu startu zasilania i dopuszczenia iskry.

### 6.4 Sekwencja usypiania

1. ECU decyduje: **30 min bez pracy silnika i bez interakcji** (naciśnięcia przycisków HMI są zgłaszane do ECU po CAN). Ekran gaśnie wcześniej, po 3 min — to robi HMI samo, bez usypiania
2. ECU wysyła żądanie uśpienia do HMI
3. HMI kończy zapisy w toku; **naciśnięcie przycisku w tym momencie przerywa usypianie** (HMI odpowiada „zajęte”, ECU liczy 30 min od nowa)
4. HMI wysyła potwierdzenie i **czeka na zgłoszenie kontrolera CAN, że ramka wyszła na magistralę**
5. HMI ustawia transceiver w Go-to-Sleep → Sleep → INH niesterowane → szyny HMI gasną
6. ECU po potwierdzeniu czeka na **ciszę na magistrali** dłuższą niż timeout ramki HMI (SYS-COM-004) — drugie, niezależne potwierdzenie
7. ECU zapisuje stan do pamięci nieulotnej i przechodzi w Sleep tą samą drogą

**Kolejność „HMI milknie pierwsze” jest wymuszona:** każda ramka z HMI obudziłaby uśpione ECU.

| Scenariusz negatywny | Zachowanie |
|---|---|
| Potwierdzenie zginęło, HMI zasnęło | Cisza na magistrali wystarcza, ECU zasypia |
| HMI nie zasnęło | ECU ponawia kilka razy, potem zapisuje usterkę i zasypia; HMI zaśnie na swoim timeoucie |
| **Go-to-Sleep zignorowany przez równoczesne wybudzenie** (AH1014, rozdz. 6.2.5) — INH zostaje aktywne | Jeśli zasilanie nie zanikło w określonym czasie po rozkazie, firmware wraca do pracy i traktuje to jak wybudzenie |
| HMI bez ramek od ECU przez **30 s** | HMI usypia się samo (kroki 3 i 5 bez potwierdzenia) |
| Nacisk budzący HMI | **Tylko budzi**, nie wykonuje akcji w menu |
| Szyna 5 V poniżej ~3,5 V przez > 100 ms | Transceiver wymusza Sleep (karta). Wymaga akumulatora poniżej ~4 V — poza zakresem ECU-IGN-021 |

**Warunki zaśnięcia:** 30 min bez pracy silnika i bez interakcji; wyświetlacz gaszony po 3 min.

**Dzielnik pomiaru napięcia akumulatora** musi być zasilany za szyną wyłączaną albo odłączany tranzystorem — typowy dzielnik 100 kΩ/10 kΩ pobiera z 12 V ~110 µA, czyli prawie cały limit.

### 6.5 Port USB z izolacją galwaniczną (arkusz 6.2, decyzje Pawła 12.12.2026)

**Decyzje:** (1) izolacja galwaniczna USB na płytce ECU — masa laptopa nie łączy się z masą motocykla (prąd z uziemionej ładowarki laptopa nie płynie kablem USB, skoki masy przy zapłonie przenosi bariera); (2) izolator **TI ISOUSB211-Q1**; (3) ECU wie, że kabel jest włożony — wyjście V1OK izolatora na PC13 (USB_DET); (4) **USB nie budzi uśpionego ECU** — wybudzenie przyciskiem przed podłączeniem, aplikacja to podpowiada; (5) ochrona ESD **ST USBLC6-2SC6Y** po stronie laptopa. Wymaganie SYS-COM-016, test T-COM-016, obliczenia `scripts/usb.py`.

**Rozważone i odrzucone:** port bez izolacji z izolatorem w kablu (rekomendacja z 12.12.2026 — Paweł wybrał izolację na płytce); ADuM3160WBRWZ (AEC-Q100, ale bez sygnału obecności kabla — wymagałby drugiego izolatora, a połączenie z laptopem zależałoby od pinu PIN bez wolnego portu; CMTI 25 kV/µs); ISOUSB111 (te same funkcje, mniejszy, ale bez kwalifikacji motoryzacyjnej); budzenie przez transoptor (stały pobór 0,7 mA z akumulatora przy włożonym kablu; Paweł: szukać innego — fizycznie innej biernej drogi przez barierę nie ma, więc budzenie z USB usunięte).

| Pole | ISOUSB211-Q1 (U6202) | USBLC6-2SC6Y (U6201) |
|---|---|---|
| 1. Numer | ISOUSB211DPRQ1, SSOP-28 (DP), 10,3 × 7,5 mm, raster 0,65 mm | USBLC6-2SC6Y, SOT23-6L |
| 2. Status | Active (ti.com, 12.12.2026) | Active (st.com, 12.12.2026) |
| 3. Kwalifikacja | wersja motoryzacyjna -Q1 (SLLSFW6B 07.2026; ESD wg AEC-Q100-002); klasy AEC karta wprost nie podaje — do potwierdzenia przy zakupie | AEC-Q101 (karta Doc ID 023201) |
| 4. Temperatura | TA −40…+125 °C | Tj −40…+150 °C |
| 5. Zasilanie i pobór | strona 1 z VBUS 4,25–5,5 V: ≤ 15,3 mA + VCC ≤ 0,55 mA; strona 2 z VDD3_3 (tryb 3,3 V, 3,0–3,6 V): bez podłączenia ≤ 8,9 mA, transmisja FS ≤ 15,3 mA + VCC ≤ 0,55 mA; w uśpieniu ECU 0 (szyna wyłączona) | upływ ≤ 150 nA |
| 6. Piny sterujące | EQxx — próbkowane przy starcie, na masę (bez korekcji, tylko HS); CDPENZx aktywne niskim, na stałe wysoko (CDP wyłączone); V1OK, V2OK — wyjścia przeciwsobne | — |
| 7. Zanik szyny | strona niezasilona: linie w wysokiej impedancji, strona zasilona widzi 15 kΩ do masy; V1OK wysoki = strona 1 zasilona (stan przy niezasilonej stronie 1 — założenie Z58) | — |
| 8. Ochrony | ±8 kV kontakt przez barierę (IEC 61000-4-2); VIOTM 8000 VPK, VIOSM 12800 VPK, CIO 1,2 pF; HBM ±1,5 kV na liniach danych (dlatego U6201 przy gnieździe); CMTI ≥ 100 kV/µs | ISO 10605 15 kV kontakt / 25 kV powietrze; VBR ≥ 6 V |
| 9. Zakresy | LS/FS/HS; ECU pracuje w FS (12 Mb/s, STM32G4) | 2 linie + VBUS |
| 10. Czego NIE robi | nie budzi ECU (strona 2 bez zasilania w uśpieniu); nie zasila strony ECU przez barierę; nie chroni linii danych przed ESD z gniazda (HBM tylko ±1,5 kV) | nie przeżyje stałego VBUS > 6 V z zasilacza niezgodnego z USB; nie filtruje zakłóceń; nie izoluje |
| 11. Dostępność | -Q1: do sprawdzenia w kroku BOM (polityka: ≥ 2 dystrybutorów); wersja przemysłowa ISOUSB211DPR na stanie DigiKey i Mouser (12.12.2026) | TME na stanie (12.12.2026) |

**Reguły firmware (`firmware.md` K.1):** USB_DET czytany najwcześniej 10 ms po starcie (start izolatora ≤ 8 ms); podciąganie D+ procesora włączane tylko przy USB_DET wysokim (izolator odbija je na stronę laptopa — procesor decyduje, kiedy ECU zgłasza się laptopowi, także bootloader w trybie odzyskiwania); opadnięcie USB_DET kończy sesję XCP jak utrata USB (ECU-SAF-011a). **PCB:** wyspa GND_USB oddzielona ≥ 4 mm na wszystkich warstwach, bez kondensatora mostkującego masy (izolator ma ±8 kV przez barierę).

---

## 7. Nadzór i stan bezpieczny

**Trzy poziomy:**

1. **Watchdog wewnętrzny procesora** — taktowany własnym oscylatorem, niezależnym od zegara głównego. Wykrywa zawieszenie oprogramowania.
2. **Watchdog PMIC TPS65381A-Q1** (od 1.11.2026, zastępuje TPS3430-Q1) — własny zegar, okienkowy albo pytanie–odpowiedź. Złe sekwencje opuszczają **ENDRV**: bramka AND zapłonu i PROFET rozrusznika zablokowane **sprzętowo, bez udziału procesora**; ósme złe zdarzenie resetuje procesor. Konfiguracja sekwencji tak, by ENDRV opadało w **≤ 100 ms** od zawieszenia — tyle co dotychczasowe okno.
3. **Stan bezpieczny przy resecie** — sam reset nie wystarczy, jeśli wyjścia zostaną w przypadkowym stanie. Przy resecie i podczas startu wszystkie wyjścia mocy muszą być domyślnie wyłączone, inaczej reset przy pracującym silniku mógłby wyzwolić tyrystor w przypadkowej chwili albo (B/C) zostawić wtryskiwacz otwarty. W AC-CDI zawieszone wyjście daje najwyżej jedną iskrę (ECU-IGN-005).

**Stan bezpieczny per wyjście (O-017, 1.11.2026).** Zasada: **zanik zasilania = stan niski = wyłączone.** Każda linia sterująca wyjściem ma rezystor ściągający, więc brak zasilania komparatora, PMIC albo procesora daje ten sam skutek co świadome wyłączenie. **Od 1.11.2026 ENDRV z PMIC jest trzecim wejściem bramki AND i blokadą PROFET rozrusznika.**

| Wyjście | Stan bezpieczny | Wymuszenie sprzętowe | Uśpienie / brak zasilania logiki | Reset procesora przy pracującym silniku | Wymaganie |
|---|---|---|---|---|---|
| **Wyzwalanie tyrystora** (zapłon) | brak iskry | bramka AND: impuls z licznika zapłonu × zezwolenie z **komparatora ścieżki 2** × **ENDRV (PMIC)**, rezystory ściągające na obu wejściach; sprzężenie pojemnościowe (najwyżej 1 iskra); rezystor bramka–katoda | brak impulsu. Kondensator naładowany kopnięciem rozładowuje się do ≤ 60 V w ≤ 5 s | wyjście licznika niesterowane (rezystor ściągający na wejściu impulsu) → brak impulsów → silnik gaśnie; przy resecie z watchdoga dodatkowo ENDRV niski — blokada niezależna od procesora; ponowne uruchomienie w ruchu po starcie procesora | ECU-IGN-005, -026, ECU-SAF-001, -007, -016 |
| **Zwarcie uzwojenia wzbudzającego** (ścieżka 1 kill switcha) | zwarte w STOP | klucz **MOSFET Q3103** (arkusz 3.1, osobny od ogranicznika od 3.12.2026) sterowany **komparatorem ścieżki 1** i zezwoleniem procesora (EXC_CHG_EN — procesor może tylko zewrzeć) | **rozwarte** — bramka zasilana z VBAT tylko przy VDD5. Zanik zasilania pokrywa ścieżka 2 (bramka AND) | komparator zasilany dalej — działa według kill switcha | ECU-SAF-001, -021 |
| **Rozrusznik** | wyłączony | PROFET: procesor × komparator ścieżki 2 × ENDRV; klucz masy: **przycisk START (START_SW) × komparator ścieżki 1 × procesor** (1.11.2026, 8.12.2026); oba z rezystorami ściągającymi | wyłączony | wyłączony | ECU-SAF-007, -019, -022 |
| **Wentylator** | wyłączony | rezystor ściągający na wejściu PROFET | wyłączony | wyłączony; silnik gaśnie, więc nie ma źródła ciepła. Strategie programowe — stałe załączenie przy usterce czujnika (DTC-SEN-01), obciążenie przy przepięciu (ECU-PWR-009) — działają tylko przy sprawnym firmware | ECU-SAF-007 |
| **Światła** (postojowe, mijania, drogowe) | wyłączone | rezystor ściągający na każdym wejściu | wyłączone | **wyłączone** — ryzyko zaakceptowane (`otwarte.md` rozdz. 9, decyzja Pawła 1.11.2026) | ECU-SAF-007 |
| **Aux** (w A trzy, w B/C dwa) | wyłączone | rezystor ściągający | wyłączone | wyłączone | ECU-SAF-007, ECU-AUX-008 |
| **Wyjście PWM jasności lampy LED** | tranzystor wyłączony | rezystor ściągający na bramce | wyłączone; lampa bez zasilania (kanał mijania wyłączony) | wyłączone; lampa gaśnie razem z kanałem mijania | ECU-AUX-005 |
| **Zasilanie czujników VSOUT1** (PMIC) | wyłączone | domyślnie wyłączone (bit VSOUT1_EN) | wyłączone | bez zmian; kondycjoner wału i komparatory kill są na VDD5 i od niego nie zależą | ECU-PWR-010 |
| Pompa paliwa **[B/C]** | wyłączona | rezystor ściągający; wejście PROFET × **ENDRV** (1.11.2026) | wyłączona | wyłączona | ECU-SAF-007, ECU-INJ-006 |
| Wtryskiwacze **[B/C]** | zamknięte | **EN TLE9104: komparator ścieżki 2 × ENDRV; RESN: komparator ścieżki 1** (1.11.2026); rezystory ściągające | wyłączone | wyłączone | ECU-SAF-016 |

**Scenariusze negatywne bramki AND:**

| Zdarzenie | Skutek | Zabezpieczenie |
|---|---|---|
| Kill switch zwolniony (STOP → RUN) w chwili, gdy wyjście licznika zapłonu jest w stanie wysokim | Bramka AND przepuszcza zbocze → **jedna iskra w przypadkowym kącie** | Firmware trzyma to wyjście w stanie niskim przez cały czas STOP i zezwala na zapłon dopiero po synchronizacji (spec. FW B.2.3). Impuls bramki trwa mikrosekundy, więc poza błędem firmware okno nie występuje |
| Wejście impulsu bramki AND pływa podczas resetu procesora | Zakłócenia mogłyby dać zbocza przy zezwoleniu w RUN | Rezystor ściągający na wejściu impulsu; dodatkowo przy resecie z watchdoga ENDRV blokuje bramkę |
| Bramka AND traci zasilanie | Wyjście niskie → brak impulsu | Bezpieczne z natury |
| Komparator ścieżki 2 albo komparator ścieżki 1 zawieszony w stanie RUN | Połowa blokad nieaktywna | Drugi układ progowy nadal odcina zapłon i rozrusznik (1.11.2026); test przy każdym STOP wykrywa usterkę (ECU-SAF-021, DTC-SAF-06) |

⚠️ **Watchdog nie jest ochroną toru zapłonu (O-012).** Przy oknie 100 ms i 10 000 obr/min to 16,7 obrotu wału. Dla błędu kąta pojedynczego impulsu dopuszczalny czas reakcji wynosi zero — chroni wyłącznie zapobieganie i ograniczenie tego, co stopień wyjściowy jest w stanie zrobić.

**Wiązka kill switcha — wymóg szczególny:** przycisk podłączony wiązką **dwuprzewodową z masą prowadzoną z ECU** (przycisk odizolowany od ramy — 1.11.2026), z **dwoma rezystorami zalanymi w module przycisku**, o niskiej rezystancji (setki Ω) — szeregowym i równoległym do styku. Dają trzy rozróżnialne poziomy napięcia, dzięki czemu ECU odróżnia naciśnięcie od przerwania przewodu i potrafi to wskazać kierowcy. Podłączenie zwykłego przycisku bez rezystorów **nie jest niebezpieczne**, ale dla przycisku normalnie otwartego (typowy fabryczny) silnik nie będzie pracował bez wciśniętego przycisku (`firmware.md` B.2.5.1). Wiązka z rezystorami wchodzi w zakres dostawy.

---

## 8. HMI

| # | Decyzja | Wybór | Uzasadnienie |
|---|---|---|---|
| H.1 | Własny procesor | Tak | Obsługa CAN, przycisków, wyświetlacza, lokalnej konfiguracji |
| H.2 | Procesor | **STM32G474VET3** — ten sam numer co w ECU, LQFP-100 (**decyzja Pawła 1.01.2027**; dawniej STM32G474RET3 w LQFP-64, niedostępny: dostawa 52–54 tyg.): Cortex-M4 z FPU, do 170 MHz, **w HMI 80 MHz** (ekran wzorcowy zajmuje do 9 %, a pobór z ECU spada o ok. 13 mA — `scripts/hmi_szyny.py`), przydział 43 z 86 pinów: `scripts/piny_hmi.py`, CORDIC, Quad-SPI do EVE4, FDCAN, 512 KB Flash w dwóch bankach, 128 KB RAM; do +125 °C, krzem do +130 °C: przy 70 °C za panelem 78 °C, zapas 52 °C (`scripts/temperatura_procesora.py`); bez AEC-Q — odstępstwo zatwierdzone. Obudowa 16 × 16 mm z nóżkami zamiast 12 × 12 mm. **Zmiana 26.11.2026 (decyzja Pawła 26.11.2026)** — wcześniej STM32G0B1 (64 MHz, bez FPU) | Wymaganie wysokiej jakości wyglądu (HMI-UI-015): animacje, przezroczystości, poświaty — zapas mocy na obliczenia co klatkę; wspólny kompilator, biblioteki, płytka deweloperska i część kodu z ECU. |
| H.3 | Wyświetlacz | **Goły panel Riverdi RVT35HITNWC00-B** — 3,5", IPS, 480×320 w układzie poziomym (panel ma fizycznie 320×480, obraz obraca EVE), szkło przednie klejone optycznie, 1200 cd/m² przy 100 mA, złącze RGB i SPI (sterownik ILI9488 na szkle), szkło 93,34 × 59,56 mm, grubość 5,66 mm; dotyk nieużywany. **Podświetlenie do 80 mA** (960 cd/m²), żeby zmieścić się w prądzie z ECU. **Decyzja Pawła 31.12.2026** — zamiast gotowego modułu RVT35HHBFWN00 (karta: Rev 1.2) | Własna płytka i tak jest potrzebna; panel ze szkłem jest tańszy od modułu bez szkła, jaśniejszy i ma dwa razy więcej punktów. Kontrast w słońcu 3,4:1 (rozdz. 8.2) |
| H.3a | Układ graficzny | **Bridgetek BT818Q-R (EVE4) na płytce HMI**, wyjście 24-bit RGB do panelu, Quad-SPI do procesora, kwarc 12 MHz, zasilanie 3,15 V. −40…+85 °C, **bez AEC-Q — odstępstwo zatwierdzone przez Pawła 31.12.2026** (`otwarte.md` rozdz. 9) | Te same możliwości co BT817Q z modułu; animacje i przezroczystości bez obciążania procesora. BT818 różni się od BT817 tylko wejściami dotyku, których nie używamy |
| H.4 | Przyciski | 4 szt. (góra, dół, wybór, wstecz), IP6K7 + IP6K9K (SYS-ENV-005), automotive-grade, 1 M cykli, złocone styki | — |
| H.5 | Lokalizacja | **Na kierownicy**, nie w obudowie | Ergonomia obsługi w jeździe |
| H.6 | Okablowanie przycisków | Drabinka rezystorowa — 4 przyciski na jednym wejściu analogowym, **masa drabinki wraca kablem przycisków do masy HMI** | Ogranicza liczbę żył. **Analiza najgorszego przypadku: rozdz. 8.3 (O-035, 9.11.2026)** |
| H.7 | Podświetlenie przycisków | ECU wysyła stan świateł po CAN, HMI włącza podświetlenie | Bez dodatkowego okablowania |
| H.8 | Złącze główne | **Amphenol LTW M12A-08PMMP-SF8002** (M12, kod A, 8 styków, lutowane w płytkę, proste przez tylną ścianę obudowy); wtyk w wiązce **M12A-08BFFM-SL8D01** (**decyzje Pawła 31.12.2026**, rozdz. 8.5; dawniej Deutsch DTM04-4P). Jedno złącze na 7 obwodów: CAN H, CAN L, +12 V **z ECU** (przełącznik domyślnie załączony — 3.11.2026, ECU-PWR-011), GND **do pinu masy HMI w ECU** (wspólny z powrotem przycisków — 20.12.2026) i 3 przewody przycisków | Jeden otwór w obudowie zamiast dwóch; IP69K z wtykiem; najmniejsze ze sprawdzonych; oba numery w TME |
| H.9 | Złącze przycisków | Osobne, Deutsch DTM04-3P — **w odgałęzieniu wiązki, nie w obudowie HMI** (od 31.12.2026 przewody przycisków idą przez złącze główne) | Serwisowalność — kierownice wymieniane po upadkach bez ruszania wiązki głównej |
| H.10 | Transceiver | TJA1043, ten sam co w ECU | Jeden numer katalogowy na oba urządzenia; wybudzanie przez magistralę potrzebne także w HMI |
| H.11 | Zasilanie | **Decyzje Pawła 31.12.2026 (`scripts/hmi_szyny.py`, arkusze w rozdz. 8.4):** (1) przetwornica **MCP16331** z 12 V na **jedną szynę logiki 3,15 V** dla procesora, BT818Q, pamięci, panelu i czujników — w środku między dolną granicą BT818Q (3,0 V) a górną panelu (3,3 V); dzielnik 47 kΩ / 16 kΩ 0,1 %, przy wszystkich odchyłkach naraz 3,022–3,278 V, zapas 22 mV w obie strony; (2) stabilizator liniowy **TLS810D1EJV50 5 V** tylko dla TJA1043; (3) **podświetlenie wprost z 12 V: TLD5097EP z kluczem DMN10H220LQ w układzie SEPIC**, dławik 2 × 10 µH SRF0703HA-100M, stały prąd 80 mA przy 13,5–17 V, praca przy napięciu akumulatora niższym i wyższym od napięcia diod, jasność z procesora przez filtr RC na wejście SET. Pobór całego HMI typowo 208 mA, ciągle najwyżej 302 mA przy 12 V (od 2.01.2027 z głośniczkiem grającym bez przerwy). **Wszystkie trzy włączane wyjściem INH transceivera HMI; w uśpieniu wyłączone** (zmiana 18.10.2026) | Wspólna szyna usuwa różnicę poziomów między BT818Q a panelem (wejście panelu nie może być wyżej niż jego zasilanie + 0,3 V) i zbędne czwarte napięcie. Podświetlenie z 5 V dawałoby 260 mA. TJA1043 HMI zasilany z +12 V stałego ze złącza głównego |
| H.12 | Pamięć zasobów | **Pamięć NOR flash 256 Mbit (32 MB) na płytce HMI**, podłączona do BT818Q osobnym Quad-SPI — dostęp przez polecenia koprocesora; **Infineon S25FL256LAGMFM000**, SO-16 (decyzja Pawła 31.12.2026, rozdz. 8.4; dawniej w module wyświetlacza). Reset z osobnego pinu procesora (PE2, decyzja Pawła 31.12.2026); rezystory do masy na obu liniach resetu sprawiają, że po restarcie procesora pamięć i układ graficzny startują od zera (arkusz H3) | Obrazy, czcionki, animacje, układy ekranu i obrazy użytkownika — podział i przebieg w `firmware.md` J.1; przydziały ≤ 50 % (SYS-RES-002). |
| H.13 | Czujnik temperatury | **Termistor NTC TDK NTCGS163JF103FT8, ten sam co w ECU**, na PCB blisko wyświetlacza, czytany przez ADC procesora (decyzja Pawła 31.12.2026; dawniej cyfrowy) | Ograniczenie jasności dopiero powyżej 70 °C i zapis przekroczeń (HMI-UI-004, 11.11.2026); przesunięcie czujnik–panel wyznaczane w T-UI-004 |
| H.14 | Nadzór | **Watchdog wewnętrzny procesora HMI** (HMI-SYS-001) + **restart zasilania przez ECU** po 5 s ciszy, 3 próby, potem co 60 s (SYS-COM-010) — decyzja Pawła 4.11.2026 | Zawieszone HMI wraca bez udziału kierowcy; ECU pracuje dalej bez HMI (SYS-COM-008) |
| H.15 | Czujnik światła (od 25.11.2026, O-055) | **Vishay VEML6031X00**, cyfrowy, I²C, AEC-Q100 (wybór Pawła 31.12.2026, rozdz. 8.4); wymagane: rozdzielczość ≤ 1 lx w dolnym zakresie, nasycenie powyżej ~1000 lx dopuszczalne. Zasilany z szyn HMI — w uśpieniu wyłączony | Automatyczna jasność (HMI-UI-014). **Za okienkiem w ramce obudowy** (decyzja Pawła 31.12.2026) — szkło panelu ma czarny brzeg bez okienka |
| H.16 | Głośniczek (2.01.2027) | **Wyjście na głośniczek 8 Ω: wzmacniacz TPA2005D1DGN i złącze JST GH SM02B-GHS-TB** (decyzje Pawła 2.01.2027, rozdz. 8.4 i 8.5, arkusz H9). Dźwięk robi BT818Q (pin 26): gotowe sygnały albo krótkie nagrania z pamięci | Pomysł Pawła: ostrzeżenia i inne funkcje. Ok. 67 dB z 0,7 m — **słychać na postoju i przy bardzo wolnej jeździe; w jeździe pod kaskiem jest 78–109 dB(A)**, więc dźwięk jest tylko dodatkiem do znaku na ekranie; gra przy czterech poważnych zdarzeniach (HMI-UI-018). Głośny alarm w jeździe: brzęczyk 12 V na wyjściu dodatkowym ECU, bez zmiany płytek. Części arkusza H9 można nie lutować |

### 8.1 Uśpienie HMI

**O zaśnięciu decyduje ECU** poleceniem po CAN — zna stan silnika i czas bezczynności. Wyświetlacz gaszony po 3 min, pełne uśpienie przy zasypianiu ECU po 30 min.

**Zabezpieczenie przed utratą polecenia:** gdyby ramka zaginęła, HMI zostałoby wybudzone na stałe i rozładowało akumulator. Dlatego **HMI ma własny timeout awaryjny** — brak jakiejkolwiek ramki z ECU przez **30 s** skutkuje samodzielnym zaśnięciem.

W uśpieniu (od 18.10.2026): **wszystkie szyny HMI wyłączone przez INH transceivera**; czuwa tylko TJA1043 zasilany z +12 V stałego. Bilans uśpienia HMI na zaciskach akumulatora: transceiver 30 µA maks., pin WAKE 10, wyłączone układy z kart 23 (MCP16331 10, TLD5097EP 10, TLD1114 2, TLS810D1 1), tranzystory dzielników 1, kondensatory wejściowe ≤ 1, dioda polaryzacji 0 (bez TVS w HMI — decyzja Pawła 31.12.2026) — **razem ≤ 65 µA wobec przydziału HMI 100 µA** (podniesiony z 60 µA decyzją Pawła 31.12.2026; ECU ≤ 150 + HMI ≤ 100 = 250 µA). System ECU + HMI **≤ 199,0 µA** (ECU ≤ 134,0 — rozdz. 6.1) wobec SYS-PWR-002 (250 µA). Bez dodatkowego wyłącznika zasilania: transceiver i przyciski muszą zostać pod napięciem, bo budzą HMI i ECU. *Poprawka 9.11.2026: dawna suma 123 µA nie uwzględniała PMIC i domeny podtrzymywanej.*

**Wybudzenie przyciskiem:** drabinka przycisków jest węzłem WAKE transceivera HMI, podciągniętym do akumulatora przez Rexbias. Naciśnięcie dowolnego przycisku ściąga węzeł w dół, transceiver włącza szyny, procesor startuje, dopiero potem ADC określa, **który** przycisk. Linia do ADC wymaga separacji od napięcia akumulatora — dzielniki odcinane w uśpieniu (rozdz. 8.3). **Warunek budzenia: najwyższa rezystancja drabinki < 1,33 × Rexbias** — przy 7 V węzeł musi zejść poniżej VBAT − 3 V; z Rexbias 2,2 kΩ i drabinką ≤ 2,3 kΩ spełniony: przycisk P1 daje 3,38 V wobec progu 3,47 V (`scripts/hmi_can.py`). Nacisk budzący tylko budzi.

**Sekwencja usypiania:** rozdz. 6.4.

**Kolejność zasypiania:** ECU wysyła polecenie, czeka na potwierdzenie, dopiero potem zasypia samo — inaczej HMI mogłoby zostać wybudzone.

### 8.3 Drabinka przycisków — analiza najgorszego przypadku (O-035, decyzje Pawła 9.11.2026)

**Dawne układy nie przechodziły.** (1) Drabinka na samym Rexbias 150 kΩ — prąd styku < 0,1 mA (styki się nie samooczyszczają), a upływ 50 kΩ z wody lub błota przesuwa poziomy o dziesiątki procent. Ta sama sytuacja co przy kill switchu (reguła drabinki niskoomowej, `firmware.md` B.2.5.1). (2) Układ z 9.11.2026: 2,2 kΩ tylko w pracy i 150 kΩ w uśpieniu — znalezione 1.01.2027: przy tym samym upływie napięcie węzła spada zaraz po zaśnięciu z 12,1 do 3,1 V, TJA1043 bierze to za przycisk, HMI budzi się w kółko razem z ECU. Bez samoczynnego budzenia dopiero przy upływie ≥ 960 kΩ (`scripts/hmi_can.py` p. 2).

**Układ:**
- **Jeden rezystor Rb 2,2 kΩ na stałe** od VBAT_HMI (akumulator przez diodę), w pracy i w uśpieniu (decyzja Pawła 1.01.2027). Zaśnięcie nie zmienia napięcia węzła, więc wilgoć nie budzi HMI przy upływie ≥ 14 kΩ; upływ poniżej 24 kΩ HMI zgłasza jako DTC-HMI-01, zanim zaśnie. Prąd styku 3–6 mA. Moc Rb przy zwarciu kabla: 0,15 W przy 18 V, 0,54 W przez 0,4 s przy zrzucie 35 V — Panasonic ERJ-P06F2201V, 0805, 0,5 W, na impulsy (R701). Przy złączu 1 µF 50 V (C701): wyładowanie 8 kV podnosi napięcie najwyżej o 5,3 V.
- **Przyciski P1–P4 zwierają do masy równolegle 2,26 kΩ / 1,50 kΩ / 499 Ω / 118 Ω** (1 %, E96).
- **Pomiar stosunkowy:** r = KEY_NODE / VBAT_SENSE, czyli U węzła / U zasilania drabinki (VBAT_HMI), przez **dwa jednakowe dzielniki 100 kΩ / 20 kΩ 0,1 % odcinane w uśpieniu** tranzystorami BVSS138L z bramką na 5 V (arkusz H7). Napięcie akumulatora i spadek na diodzie się znoszą; w uśpieniu 1 µA zamiast 240 µA. Tranzystor nie przepuszcza na pin procesora więcej niż 4,4 V, także przy zrzucie 35 V. Osobnego pomiaru zasilania drabinki nie ma — VBAT_SENSE służy do obu celów (decyzja Pawła 1.01.2027).
- **Masa drabinki wraca kablem przycisków** (złącze DTM04-3P w wiązce, potem styk 5 złącza głównego) do masy HMI, nie przez ramę.

**Najgorszy przypadek** (program `scripts/drabinka_hmi.py`, kod wyjścia 1 przy nakładaniu): rezystory 1 % + dryf 100 ppm/K, dzielniki 0,1 % + 25 ppm/K, obciążenie węzła dzielnikiem (120 kΩ), ADC ±8 LSB i upływ pinu 150 nA, styk 0–10 Ω, upływ do masy ≥ 50 kΩ albo do B+ ≥ 100 kΩ. **Po odjęciu wszystkich tych błędów naraz zostaje odstęp okien 3,7 % przy 6,5 V, 4,8 % przy 12 V i 5,2 % przy 18 V** (1.01.2027, z prawdziwymi częściami z arkusza H7; dawne 5,7 % nie liczyło błędu ADC przy niskim napięciu). Tętnienie akumulatora 1 V przy 100 Hz zmienia odczyt o 0,8 % (`scripts/hmi_przyciski.py`). Kryterium: **żadna kombinacja nie może wyglądać jak przycisk nienaciśnięty.** Tabela dla 6,5 V (najgorzej):

| Stan | r (najgorszy przypadek) | Okno dekodowania | Znaczenie |
|---|---|---|---|
| Brak naciśnięcia | 0,917–1,007 | ≥ 0,900 | — |
| P1 | 0,468–0,532 | 0,450–0,560 | wybór / **potwierdzenie** |
| P2 | 0,374–0,431 | 0,344–0,450 | wstecz |
| P1+P2 | 0,267–0,314 | — | **nieprawidłowy** |
| P3 | 0,168–0,206 | 0,165–0,240 | góra |
| P1+P3, P2+P3, P1+P2+P3 | 0,113–0,176 | — | **nieprawidłowy**; P1+P3 w skrajnym przypadku czyta się jak P3 |
| P4 i **każda kombinacja z P4** | 0,028–0,067 | 0,016–0,090 | dół — kombinacja z P4 czyta się jako P4 |
| Zwarcie kabla do masy | ≈ 0 | < 0,016 | usterka |
| Wartości poza oknami | — | — | **nieprawidłowy** |

**Przydział przycisków (reguła):** potwierdzenie i każda komenda istotna **nie mogą leżeć na P4** — kombinacje z P4 nie dają się od niego odróżnić. Proponowany przydział: P1 wybór/potwierdzenie, P2 wstecz, P3 góra, P4 dół.

**Czego układ nie wykrywa:** przerwy w kablu przycisków — wygląda jak brak naciśnięcia. Kierowca widzi brak reakcji; odblokowanie K4 zostaje dostępne kill switchem. **Zablokowany przycisk lub zwarcie kabla w uśpieniu:** 2,8–5,7 mA przez Rb do usunięcia usterki — akumulator 4 Ah starcza na 28–55 dni (przyjęte przez Pawła 1.01.2027, `otwarte.md` rozdz. 9).

### 8.2 Termika i czytelność HMI (przebudowa 11.11.2026, przeliczona na nowy panel 31.12.2026, O-034, decyzje Pawła)

**Punkt projektowy (SYS-ENV-003a):** powietrze **+45 °C**, słońce **1000 W/m²** prostopadle do ekranu, postój bez wiatru — **panel ≤ 70 °C** (granica z karty; decyzja Pawła 31.12.2026: bez daszka, dawniej 65 °C z zapasem 5 K).

**Model:** `scripts/termika_hmi.py` — sieć cieplna 4 węzłów (szkło LCD, podświetlenie z płytką, szkło przednie, obudowa), stan ustalony. Geometria i optyka to założenie Z30; model porównuje warianty, temperaturę potwierdza T-ENV-003a. **Karta panelu** (RVT35HITNWC00-B Rev 1.2): próba pracy −20 i +70 °C, przechowywania −30 i +80 °C, podświetlenie 14 V × 100 mA. Przyjęte 80 mA: **1,27 W** z przetwornicą.

| Wykonanie (postój, bez wiatru) | Panel przy 40 °C | Panel przy 45 °C |
|---|---|---|
| **Aluminium jasne, kontakt cieplny 2 W/K, ramka obudowy zasłania czarny brzeg szkła** (wybrane) | 61,5 °C | **66,5 °C ✅** |
| jw., czarny brzeg szkła odkryty | 65,6 °C | 70,6 °C ❌ |
| jw., podświetlenie 30 % | 59,2 °C | 64,2 °C ✅ |
| Aluminium czarne, kontakt | 70,8 °C | 75,8 °C ❌ |
| Aluminium jasne **bez kontaktu cieplnego** | 75,6 °C | 80,6 °C ❌ |
| Tworzywo jasne bez kontaktu | 84,3 °C | 89,3 °C ❌ |
| Daszek zasłaniający ekran (odrzucony 31.12.2026) | 48,3 °C | 53,3 °C |
| Wykonanie wybrane, jazda 11 km/h | 50,4 °C | 55,4 °C ✅ |
| Zapłon wyłączony: wykonanie wybrane / tworzywo czarne | 55,6 / 82,9 °C | 60,6 / **87,9 °C ❌ > 80 °C przechowywania** |

**Wnioski:**
1. **Bez daszka zapas do granicy karty to 3,5 °C** (rozrzut pochłaniania słońca daje 64–69 °C). Warunki, bez których się nie mieści: jasna obudowa z aluminium, kontakt cieplny i zasłonięty czarny brzeg szkła.
2. **Kontakt cieplny panelu i płytki z obudową jest konieczny** — bez niego 81–89 °C.
3. **Ściemnianie daje ok. 2 K** i zabiera jasność w pełnym słońcu. Do 70 °C jasność pełna (HMI-UI-004).
4. **Tworzywo bez kontaktu cieplnego wykluczone** — po zgaszeniu silnika na słońcu przekracza granicę przechowywania panelu (80 °C): trwałe uszkodzenie, na które firmware nie ma wpływu.

**Wymagania funkcjonalne dla obudowy HMI** (konstrukcja — Paweł; każdy wariant sprawdzany skryptem):
- panel ≤ 70 °C w punkcie projektowym;
- **kolor jasny, aluminium** — czarna obudowa nie przechodzi przy żadnym kontakcie cieplnym;
- **ramka obudowy zasłania czarny brzeg szkła** (szkło 93,34 × 59,56 mm, pole przezroczyste ok. 74 × 49,6 mm);
- **kontakt cieplny panelu i płytki z obudową ≥ 0,5 W/K** (z odkrytym brzegiem byłoby ≥ 3,9 W/K);
- bez dodatkowej szyby przed panelem — odbicia z drugiej szczeliny powietrznej psują kontrast;
- **przezroczyste okienko nad czujnikiem światła** w ramce obok ekranu (decyzja Pawła 31.12.2026).

**Czytelność (decyzje Pawła 11.11.2026 i 31.12.2026):** o czytelności w słońcu decyduje odbicie jasnego nieba od szkła. Model: niebo 6000 cd/m² odbite lustrzanie, 80 klx rozproszone (HMI-UI-005), kontrast panelu 700:1 (karta).

| Ekran | Suma odbić | Kontrast w słońcu |
|---|---|---|
| **Szkło klejone optycznie, 80 mA, 960 cd/m²** (wybrane) | ~4 % | **3,4:1 ✅** |
| Szkło klejone, 100 mA, 1200 cd/m² | ~4 % | 4,0:1 ✅ |
| Dla porównania: szyba ze szczeliną powietrzną, bez powłok | ~15 % | 1,8:1 ❌ |

**Kryterium projektowe: suma odbić ≤ 5 %, kontrast w modelu ≥ 3:1**; potwierdzenie testem HMI-UI-005. Kontrast 3:1 wymaga ≥ 810 cd/m² przy 80 mA; karta podaje tylko jasność typową, bez najmniejszej (O-082).

**Przy najwyższym ciągłym poborze HMI** (2,94 W zamiast 2,4 W w modelu) panel ma 67,7 °C. Podświetlenie przycisków 40 mA tego nie zmienia: z 3,27 W poboru ok. 0,3 W grzeje obudowę przycisków, nie HMI (1.01.2027).

**Ograniczenia modelu:** pochłanianie słońca w panelu (wrażliwość ±2,5 K), postój bez wiatru jako najgorszy przypadek (pominięte chłodzenie przez zimne niebo), kontakt cieplny jako jedna liczba, odbicia z typowych współczynników — do zweryfikowania na gotowym HMI (Z30).

### 8.4 Wybrane układy HMI — arkusze kwalifikacji (31.12.2026, decyzje Pawła)

Obliczenia: `scripts/hmi_szyny.py`, elementy wejścia i zasilania: `scripts/hmi_wejscie.py` (arkusz H1), podświetlenie: `scripts/podswietlenie.py`. Czujnik temperatury to termistor z ECU (TDK NTCGS163JF103FT8, AEC-Q200, `scripts/pomiary_wewn.py` p. 3) z rezystorem 10 kΩ 1 % (od 1.01.2027, arkusz H7; 4,7 kΩ 0,1 % jest nie do kupienia); przy 70 °C błąd łączny ≤ 1,9 K (`scripts/hmi_przyciski.py` p. 3).

| Pole | Podświetlenie | Szyna 3,15 V | 5 V dla CAN | Pamięć 32 MB | Czujnik światła |
|---|---|---|---|---|---|
| 1. Numer | Infineon **TLD5097EPXUMA1** (TSDSO-14 z polem) + klucz Diodes **DMN10H220LQ-7** (SOT-23) | Microchip **MCP16331T-E/CH** (SOT-23-6) | Infineon **TLS810D1EJV50XUMA1** (SO-8 z polem) | Infineon **S25FL256LAGMFM000** (SO-16, 300 mil) | Vishay **VEML6031X00** (2,67 × 2,45 × 0,6 mm) |
| 2. Status | „Active”, klucz też (DigiKey, 1.01.2027) | „Active” (DigiKey, 1.01.2027) | „Active” (DigiKey, 1.01.2027) | „Active” (DigiKey, 1.01.2027) | „Active” (DigiKey, 1.01.2027); karta rev. 1.4 z 18.12.2025 |
| 3. Kwalifikacja | „Product validation according to AEC-Q100/101” (rev. 1.00); klucz AEC-Q101 (DS39122, s. 1) | AEC-Q100 Rev. G Grade 1 (DS20005308C, s. 1) | „AEC Qualified” (rev. 1.1, s. 2) | AEC-Q100 Grade 1 (002-00124 Rev. *L, s. 2 i 169) | AEC-Q100 (s. 1) |
| 4. Temperatura | krzem −40…+150 °C (P_4.2.4) | otoczenie −40…+125 °C (s. 4) | krzem −40…+150 °C | otoczenie −40…+125 °C (s. 154) | −40…+110 °C (s. 2) |
| 5. Zasilanie, pobór | 4,5–45 V (P_4.2.1); praca ≤ 7 mA, wyłączony ≤ 10 µA (P_7.1.8) | 4,4–50 V; 1,7 mA, wyłączony ≤ 10 µA (s. 3) | 2,75–42 V; wyłączony ≤ 1 µA (P_5.3.1) | odczyt 25 mA typ., 35 mA najwyżej, spoczynek ≤ 80 µA (s. 154) | 2,5–3,6 V; wyłączony 0,5 µA typ. (s. 1) |
| 6. Piny sterujące | EN: ≥ 3,0 V włącza, ≤ 0,8 V wyłącza, wewnętrznie do masy; SET ≤ 50 mV gasi diody, **nie może wisieć** | EN: ≥ 1,9 V włącza, ≤ 0,4 V wyłącza, **wewnętrznie podciągnięte — wymaga rezystora do masy** | EN: ≥ 2 V włącza, ≤ 0,8 V wyłącza, wewnętrznie do masy 1,25–3,5 MΩ (s. 18) | RESET# i IO3 podciągnięte wewnętrznie (s. 7); CS# — rezystor do 3,15 V | po włączeniu zasilania czuwa, włącza go zapis rejestru (s. 7) |
| 7. Zanik zasilania | klucz zamknięty, diody gasną | poniżej 3,0–3,6 V stop, start przy ≤ 4,4 V (s. 3) | wyjście opada za wejściem | przerwany zapis psuje kasowany blok — układ ekranu ma kopię i sumę kontrolną (HMI-UI-013) | wymaga ponownego ustawienia |
| 8. Ochrony | prąd klucza 130–170 mV na rezystorze (P_5.2.6), przepięcie wyjścia 1,25 V na OVFB, przerwa diod, przegrzanie | prąd klucza 1,3 A typ. (s. 3), przegrzanie 160 °C typ. (s. 4) | prąd 110–260 mA (P_5.1.3), przegrzanie ≥ 151 °C (P_5.1.8) | blokada zapisu bloków; 100 tys. kasowań, 20 lat (s. 1) | brak |
| 9. Zakresy | 100–500 kHz; wypełnienie ≤ 91 %, u nas ≤ 66 % | 500 kHz; wyjście 2–24 V | do 100 mA, u nas ≤ 65 mA | 133 MHz; rodzina wymieniona w karcie BT818Q (s. 24) | 0–172 klx, krok od 0,0026 lx; I²C 0x29 (s. 1) |
| 10. Czego nie robi | nie wytrzyma odwrotnego akumulatora na IN (≥ −0,3 V); nie zgłasza zwarcia pojedynczej diody (ST pokazuje przepięcie, przerwę i przegrzanie układu); nie gasi diod przy przegrzaniu panelu — robi to procesor | jw. odwrotna polaryzacja; nie ściąga wyjścia przy przepięciu; nie daje sygnału „napięcie dobre” | jw. odwrotna polaryzacja (s. 27); nie daje sygnału „napięcie dobre”; nie chłodzi się bez miedzi pod polem (karta: ≥ 600 mm², s. 27) | nie chroni danych przy zaniku w trakcie zapisu; nie liczy sumy kontrolnej obrazów; nie działa z BT818Q bez pliku startowego 4 KB w pierwszym bloku | nie widzi światła przez czarny brzeg szkła (stąd okienko); ±10 % — to nie luksomierz; nie zgłosi zabrudzonego okienka |
| 11. Dostępność 31.12.2026 | Mouser 2700 (sprawdził Paweł), Farnell 2852, TME 0. Klucz: TME 5894 | TME 608, Farnell 104 997, RS | 7000 szt. (sprawdził Paweł), Farnell 1539, RS; TME 0 | Mouser 931, Farnell 263 (na szpuli …003: Mouser 2576) | 6000 szt. (sprawdził Paweł), RS; TME brak |

**Dlaczego tak:** podświetlenie w układzie SEPIC, bo napięcie diod (13,5–17 V) leży w środku zakresu akumulatora (7–18 V) — przetwornica musi umieć podnieść i obniżyć napięcie. Odrzucone: TPS61193 (w SEPIC 53 V na kluczu wobec granicy 50 V, bez AEC-Q100), BD9P105EFV (większy zapas napięcia, 66 mV zamiast 20 mV, ale tylko Farnell), TMP112-Q1 (brak w TME), stabilizatory TPS7B82-Q1 (TME 0).

#### Podświetlenie przycisków — źródło prądowe (1.01.2027, decyzja Pawła; arkusz H7)

Trzyma 40 mA niezależnie od napięcia akumulatora, więc przyciski świecą jednakowo przy 11 i 14,4 V. Obliczenia: `scripts/hmi_przyciski.py` p. 4.

| Pole | TLD1114-1EP (karta Infineon Rev. 1.20) |
|---|---|
| 1. Numer | Infineon **TLD11141EPXUMA1** (TSDSO-14 z polem) |
| 2. Status | „Active” (DigiKey, 1.01.2027) |
| 3. Kwalifikacja | „Qualified for Automotive Applications. Product Validation according to AEC-Q100/101” (s. 1) |
| 4. Temperatura | krzem −40…+150 °C (s. 7, 8) |
| 5. Zasilanie, pobór | 5,5–40 V; w uśpieniu ≤ 2 µA (s. 11), w pracy ≤ 3 mA |
| 6. Piny sterujące | EN: próg 1,4–1,8 V (s. 11), niski = uśpienie; rezystor 100 kΩ do masy trzyma go nisko bez programu. PWMI do masy — jego próg do 3,0 V (s. 26) jest za blisko szyny 3,02 V. ERRN podciągnięty 10 kΩ, niski wyłącza wyjście (s. 28) |
| 7. Zanik zasilania | wyjście gaśnie; wraca samo |
| 8. Ochrony | przegrzanie — wyłącza i wraca sam (s. 16); odwrotny akumulator do −18 V (s. 7, 16) |
| 9. U nas | 40 mA (36–45 mA) z R711 27,4 kΩ; zwarcie przewodu do masy: 0,86 W przy 18 V, krzem ≤ 138 °C przy 85 °C wokół |
| 10. Czego nie robi | **nie zgłasza przerwy ani zwarcia przewodu** — widać to tylko po ciemnych przyciskach; nie ogranicza prądu poszczególnych gałęzi diod (przerwa w jednej daje całe 40 mA drugiej); nie znosi na wyjściu napięcia poniżej −1 V — dlatego R714 22 Ω i C708 4,7 µF przy złączu |
| 11. Dostępność 1.01.2027 | DigiKey 5925; **TME 0 na półce** (tylko szpula 3000); Mousera nie sprawdzono ⚠️ |

Diody w obudowie przycisków (propozycja, przy jej projektowaniu): dwie gałęzie po dwie białe diody z rezystorem 47 Ω, po 20 mA.

#### Wzmacniacz głośniczka (2.01.2027, decyzja Pawła; arkusz H9)

Wyjście dźwięku BT818Q daje tylko 5 mA i szybkie impulsy 0 / 3,15 V. Filtr robi z nich dźwięk, a wzmacniacz daje prąd dla głośniczka. Obliczenia: `scripts/hmi_dzwiek.py`.

| Pole | TPA2005D1 (karta TI SLOS369G) |
|---|---|
| 1. Numer | Texas Instruments **TPA2005D1DGN** (HVSSOP-8 z polem) |
| 2. Status | „Active” (ti.com, 2.01.2027) |
| 3. Kwalifikacja | **bez AEC-Q — odstępstwo** (`otwarte.md` rozdz. 9); wersja samochodowa na to samo miejsce: TPA2005D1TDGNRQ1, AEC-Q100 grade 2 |
| 4. Temperatura | otoczenie −40…+85 °C; u nas ≤ 65 °C za panelem, krzem 88 °C nawet przy 85 °C wokół |
| 5. Zasilanie, pobór | 2,5–5,5 V, u nas 2,77–3,28 V; wyłączony ≤ 2 µA; ton 2 kHz 36 mA, najgorszy przypadek 76 mA |
| 6. Piny sterujące | SHUTDOWN: ≥ 2 V gra, ≤ 0,8 V wyłączony; **bez własnego rezystora w środku** — trzyma go R906 100 kΩ do masy, więc bez programu głośniczek milczy |
| 7. Zanik zasilania | milknie; po powrocie milczy, dopóki program nie włączy AUDIO_EN |
| 8. Ochrony | zwarcie wyjść (przy zasilaniu do 5 V) i przegrzanie powyżej 150 °C — wyłącza wyjścia. Karta nie podaje, czy wraca sam; program i tak wyłącza go po każdym dźwięku |
| 9. U nas | wzmocnienie 0,77; 83 mW na 8 Ω przy 2 kHz, głośniczek ma 1 W; głośniczek co najmniej 6,8 Ω (Z74), **4 Ω nie podłączać** |
| 10. Czego nie robi | nie wykrywa odłączonego głośniczka; nie zgłasza procesorowi zwarcia ani przegrzania; nie chroni wyjść przed wyładowaniem powyżej 3 kV — głośniczek i przewód zostają w obudowie |
| 11. Dostępność 2.01.2027 | TME 578; zamienniki samochodowe: DigiKey 268 (…TDGNRQ1) i 2054 (TPA2005D1DGNRQ1, grade 3), TME 0 |

| Element | Wartość | Skąd |
|---|---|---|
| Filtr R901–R903, C901–C903 | 3 × (1 kΩ + 4,7 nF) | gasi szybkie impulsy o 53 dB, dźwięk do 4 kHz osłabia o najwyżej 1,4 dB |
| R904, R905 | 390 kΩ 1 % | ustalają głośność; mniejsze = głośniej, ale większy prąd z szyny |
| C904, C905 | 4,7 nF | przepuszczają dźwięk, zatrzymują stałe napięcie |
| R907 + C906 | 3,3 Ω + 22 µF | osobny zapas ładunku: głośny dźwięk rusza szyną 3,15 V o 5,5 mV zamiast 13 mV (wolno 7 mV) |
| FB901, FB902, C908, C909 | koraliki 600 Ω i 1 nF | nie wypuszczają zakłóceń na przewód głośniczka |

#### Dławik podświetlenia i elementy regulacji (31.12.2026)

Obliczenia i symulacja takt po takcie: `scripts/podswietlenie.py`. Dławik magazynuje energię: przez część każdego taktu (2,5 µs) prąd w nim rośnie, potem oddaje ją diodom.

| Pole | Dławik |
|---|---|
| 1. Numer | Bourns **SRF0703HA-100M** — dwa uzwojenia po 10 µH na jednym rdzeniu |
| 2. Status | „Active” (DigiKey, 31.12.2026); seria wprowadzona 9.01.2024 (Bourns IC24154) |
| 3. Kwalifikacja | „AEC-Q200 compliant” (karta REV. 10/26, s. 1) |
| 4. Temperatura | −55…+150 °C razem z własnym nagrzewaniem (s. 1) |
| 5. Prąd i opór | suma prądów uzwojeń: 2,08 A na nagrzewanie o 40 °C, u nas 0,52 A; opór uzwojenia ≤ 0,171 Ω (s. 1), straty w miedzi 22 mW |
| 6. Nasycenie | 2,47 A przy 25 °C (s. 1), ok. 2,1 A przy 125 °C (wykres, s. 3); u nas w pracy ≤ 1,13 A, przy usterce ≤ 2,07 A |
| 7. Wyprowadzenia | uzwojenia **po przekątnej: 1–3 i 2–4**, początki 1 i 2 (s. 1); pola 1,40 × 3,00 mm (s. 2) |
| 8. Wymiary | 7,6 × 7,6 mm, wysokość 3,4 ± 0,2 mm (s. 2) — mieści się w 5 mm od strony tylnej ściany |
| 9. Tolerancja | ±20 % (s. 1), uwzględniona w symulacji |
| 10. Czego nie robi | nie ogranicza prądu sam — robi to TLD5097EP; po nasyceniu przestaje hamować wzrost prądu; nie jest izolacją bezpieczeństwa (500 V AC między uzwojeniami tylko w próbie 1 s) |
| 11. Dostępność 31.12.2026 | Mouser 1200 (sprawdził Paweł), DigiKey 1336; TME brak. **Zapas:** Eaton **DRQ73-100-R** — TME 1593, te same wymiary i prądy, ale −40…+125 °C i bez AEC-Q200 (wymaga odstępstwa); układ wyprowadzeń do porównania z kartą przed użyciem ⚠️ |

**Dlaczego 10 µH, a nie 22 µH z przykładu w karcie:** przy 22 µH i 7 V prąd nie zdąży opaść do zera przed końcem taktu i w 4 z 16 przypadków zaczyna skakać co drugi takt. Przy 10 µH zajmuje najwyżej 91 % taktu, więc każdy takt zaczyna się od zera i skakanie nie ma skąd się wziąć. Ceną jest większy szczyt prądu (0,91 A typowo) i o 5 mA większy pobór z 12 V.

| Element | Wartość | Skąd |
|---|---|---|
| R prądu klucza | 82 mΩ 1 % | próg 130–170 mV (P_5.2.6) → 1,31–2,07 A: powyżej szczytu w pracy, poniżej nasycenia na gorąco |
| R prądu diod | 2 × 7,5 Ω równolegle (3,75 Ω) | 300 mV → 80 mA ± 3 %; pojedynczego 3,74 Ω nie ma na stanie, a przerwa w jednym z dwóch daje połowę jasności zamiast ciemnego ekranu |
| R częstotliwości | 14,3 kΩ | 400 kHz (karta, wzór 6.1) |
| R i C na COMP | 4,7 kΩ + 220 nF | zapas fazy ≥ 74°, wzmocnienia ≥ 14 dB w 384 przypadkach (Infineon zaleca > 60°) |
| C między uzwojeniami | 4,7 µF 50 V X7R 1210 | pod napięciem zostaje ≥ 2,1 µF przy 18 V i ≥ 1,06 µF przy 35 V — z tym liczona symulacja |
| C na wyjściu | 2 × 4,7 µF 50 V X7R 1210 | pod napięciem 4,2–9,0 µF; symulacja dla obu krańców |
| Ochrona przed przepięciem | 100 kΩ / 6,2 kΩ 1 % | odcięcie przy 20,2–22,6 V; diody w −40 °C potrzebują ≤ 18,3 V. Po odpięciu taśmy wyjście dojdzie do 23,6 V, a części mają 50 i 100 V. Decyzja Pawła 1.01.2027 |
| Dioda przetwornicy i dioda startu | PMEG100T20ELP-QX i BAT46WQ-7-F | te same co na H1; decyzja Pawła 1.01.2027 |
| R bramki | 10 Ω | zbocza 14–27 ns; drgania na kluczu przy usterce ≤ 85 V wobec 100 V |
| Jasność | 2,2 kΩ + 1 µF, 10 kΩ do masy | impulsy 20 kHz z procesora → napięcie stałe, tętnienie ≤ 19 mV; bez programu ekran ciemny |
| Zgłoszenie usterki | dzielnik 10 kΩ / 15 kΩ | 5 V sterownika → 2,64–3,12 V dla procesora |
| Minus diod (pin 50 taśmy) | wprost do masy | prąd mierzony po stronie plusa; decyzja Pawła 1.01.2027 |

Prąd diod w symulacji: włączenie i skok jasności ≤ 82 mA, rozruch 12 → 7 → 12 V 69–88 mA, zrzut obciążenia 35 V ≤ 91 mA — poniżej 100 mA z karty panelu.

Dostępność 1.01.2027: ERJ-8BWFR082V (82 mΩ) TME 244, DigiKey ok. 31 000; CRCW06037R50FKEA (7,5 Ω, Vishay, AEC-Q200; zamiast ERJ-3BQF7R5V, którego Paweł nie znalazł w sklepach) DigiKey 32 650, TME z magazynu zewnętrznego od 13.01.2027; ERJ-3EKF1432V TME 177, DigiKey 3935; reszta w TME po kilka tysięcy szt.

**Wejście i zasilanie HMI (arkusz H1; decyzje Pawła 31.12.2026):**

| Element | Wybór | Co decyduje | Dostępność 31.12.2026 |
|---|---|---|---|
| Dioda na wejściu D101 i dioda przetwornicy D102 | Nexperia PMEG100T20ELP-QX, 100 V, 2 A, AEC-Q101 | ten sam numer co D1102 w ECU; D101 chroni przed odwrotnie podłączonym akumulatorem (klucz w ECU go nie zatrzyma), D102 widzi całe napięcie wejścia | jak w ECU |
| Dławik L101 | Bourns SRP4020TA-150M, 15 µH, nasycenie 1,9 A, 2,0 mm, AEC-Q200 | karta MCP16331: 15 µH dla 3,3 V; szczyt prądu ≤ 0,49 A | DigiKey ok. 2000, Farnell ok. 2700, RS; TME tylko w paczce 841 szt. |
| Dioda D103 (zasila klucz przetwornicy) | Diodes BAT46WQ-7-F, 100 V, ≤ 0,45 V przy 10 mA, AEC-Q101 | mały spadek, bo szyna ma tylko 3,15 V; wstecznie widzi 35 V, więc BAT54 (30 V) odpada | TME 2921 |
| Kondensatory wyjścia 3,15 V | 4 × 10 µF 10 V X7R 0805 (jak w ECU) | karta: ≥ 20 µF; pod napięciem najmniej 22 µF | jak w ECU |
| Dzielnik R102 / R103 | 47 kΩ / 16 kΩ 0,1 % | okno 3,0–3,3 V; zwykłe 1 % się nie mieści | 47 kΩ jak w ECU; ERA-3AEB163V: RS, TME 7 szt. i 5000 szt. 26.02.2027 |
| Dioda TVS na wejściu | **bez niej** | TVS w ECU trzyma ten sam przewód: układy HMI widzą ≤ 34,5 V, pracują do 42 V. Druga dioda przejęłaby część udaru: do 13 A przez styk 2 A. Wyładowanie elektrostatyczne przyjmuje C101 1 µF (do 21 V przy 15 kV) | — |

Zakłócenia policzone w `scripts/hmi_wejscie.py` p. 6: włożenie wtyku przy 14,4 i 18 V, impulsy 1 i 2a, utrata akumulatora, skok do 33,8 V, wyładowania 8 i 15 kV.

### 8.5 Złącza HMI (31.12.2026, decyzje Pawła)

| Pole | Gniazdo taśmy ekranu | Złącze główne w HMI | Wtyk z przewodem w wiązce |
|---|---|---|---|
| 1. Numer | Hirose **FH28K-50S-0.5SH** | Amphenol LTW **M12A-08PMMP-SF8002** | Amphenol LTW **M12A-08BFFM-SL8D01** (przewód 1 m, PVC czarny) |
| 2. Status | „Active” (DigiKey, 1.01.2027) | „Active” (DigiKey) | w sprzedaży 31.12.2026; na stronie producenta nie sprawdzono ⚠️ |
| 3. Kwalifikacja | przemysłowa, bez AEC-Q200 | przemysłowa, wymiary M12 kod A; karta nie podaje wibracji | jw.; karta nie podaje wibracji |
| 4. Temperatura | −40…+125 °C (DigiKey) | −40…+105 °C (DigiKey) | **−25…+85 °C** (rysunek rev. C, s. 1) — odstępstwo od SYS-ENV-004, decyzja Pawła 31.12.2026 |
| 5. Prąd i napięcie | 0,5 A na styk, 50 V (DigiKey) | 2 A, 30 V | 2 A, 30 V (s. 1) |
| 6. Budowa | 50 styków co 0,5 mm, **styki od spodu**, złocone (≥ 0,03 µm); klapka zatrzasku otwiera się do 116°; wysokość 2,55 ± 0,2 mm, z otwartą klapką do 5,6 mm (rysunek EDC-380099-00-00 rev. 3) | 8 styków męskich lutowanych w płytkę, proste, nakrętka od zewnątrz | 8 styków żeńskich, złocone, zalane razem z przewodem 24 AWG Ø 5,5 mm (s. 1 i 2) |
| 7. Szczelność | — (wewnątrz obudowy) | IP68 bez wtyku (1 m, 24 h), IP69K z wtykiem (rysunek rev. J, s. 1) | IP68, IP69K (s. 1) |
| 8. Trwałość | rysunek FH28K nie podaje; siostrzana seria FH28: 20 połączeń, drgania 10–55 Hz (katalog FH28, s. 2) | karta nie podaje | karta nie podaje |
| 9. U nas | taśma 0,30 mm wobec 0,3 ± 0,05 mm; szerokość 25,50 ± 0,10 mm wobec otworu 25,57 mm; odsłonięte żyły 3,5 mm, tyle co najmniejsze wymagane | HMI bierze ≤ 0,31 A przy 12 V; po zwarciu bezpiecznik F5401 (zadziałanie 1,5 A przy 23 °C, poniżej 2 A styku) | jw. |
| 10. Czego nie robi | nie trzyma mocno taśmy bez wycięć — **taśmę dociska pianka w obudowie**; nie przyjmie taśmy stykami do góry; nie jest do częstego rozłączania | nie chroni lutów, gdy nakrętkę dokręci się dopiero po lutowaniu; nie ma potwierdzonej odporności na wibracje; nie chroni przed wyładowaniem — na płytce HMI: +12 V kondensator C101 (arkusz H1), CAN i przyciski na swoich arkuszach | nie da się go naprawić, wymienia się cały z przewodem; nie ma pary skręconej dla CAN; nie nadaje się do ruchu poniżej −25 °C |
| 11. Dostępność 31.12.2026 | TME 1989, DigiKey 4345 | TME 20 | TME 16 (symbol TME `12-08AFFM-SL7A01`), 50 szt. 5.03.2027 |

**Rysunek gniazda (Hirose EDC-380099-00-00 rev. 3, dostarczył Paweł 1.01.2027; FH28K-50S-0.5SH = CL586-1875-0-00) — dane do płytki:**
- Pola: 50 × 0,30 × 1,30 mm co 0,5 mm (skrajne 24,5 mm od siebie) i dwa pola mocujące 1,8 × 2,2 mm, krawędzie 27,0 i 30,6 mm; przerwa między rzędem pól styków a polami mocującymi 3,9 mm. Szablon pasty 0,15 mm, okienka 0,25 × 1,30 mm.
- Obrys: szerokość 29,9 ± 0,2 mm, głębokość 7,2 mm z końcówkami. Patrząc z góry, z taśmą od dołu, styk nr 1 Hirose i znak △ są **po lewej**, czyli przy naszym pinie 50 — zgodnie z arkuszem H4.
- Taśma panelu jest prosta, bez bocznych wypustek; Hirose na to pozwala, ale taśmę trzeba wkładać i wyjmować poziomo i przytrzymać (u nas pianka w obudowie), bez naciągu i bez zginania przy samym gnieździe. Najszersza taśma (25,60 mm) jest o 0,03 mm szersza od najwęższego otworu — może wchodzić ciasno.
- Zakazy: żadnych elementów pod usztywnieniem taśmy i w miejscu, gdzie otwiera się klapka. Lutowanie ręczne: mało cyny i topnika, żeby nie wciekły do styków. Ugięcie płytki ≤ 0,5 mm na 100 mm.

**Położenie gniazda taśmy:** styki taśmy są po stronie szkła, a po zagięciu taśmy za panel patrzą na płytkę; lewa i prawa strona się przy tym nie zamieniają. Gniazdo ma styki od spodu, więc stoi **na stronie płytki zwróconej do ekranu**. Numer pinu = numer żyły taśmy: patrząc na gniazdo z góry, z taśmą od dołu, pin 1 jest po prawej, a znak △ na gnieździe wypada przy pinie 50 (arkusz H4). Usztywnienie i drobne elementy na taśmie (do 1,3 mm) po zagięciu patrzą na płytkę — pod zagięciem zostawić wolne miejsce. Przed zamówieniem płytki sprawdzić na wydruku 1:1 z panelem w ręku.

**Rezystory linii obrazu (arkusz H4, decyzja Pawła 1.01.2027):** 7 drabinek Panasonic EXB38V470JV (4 × 47 Ω ±5 %, 1206, AEC-Q200, −55…+125 °C) przy układzie graficznym — tłumią odbicia i przesłuchy w taśmie (`scripts/hmi_linie.py`, Z73). Dostępność 1.01.2027: TME 15 000, DigiKey ok. 36 900 szt.

**Złącze głośniczka J901 (arkusz H9, decyzja Pawła 2.01.2027):** JST **SM02B-GHS-TB** — 2 styki co 1,25 mm, wtyk z zatrzaskiem wchodzi z boku. Karta JST eGH: 1 A (u nas ≤ 0,4 A), 50 V, **−40…+105 °C**; bez AEC-Q, jak pozostałe złącza HMI. Wysokość z wtykiem 4,35 mm, do tylnej ściany zostaje 0,65 mm. Wtyk GHR-02V-S ze stykami SSHL-002T-P0.2 albo gotowy przewód. TME 6443, DigiKey 21 718 szt. (2.01.2027). **Głośniczek:** 8 Ω, ≥ 1 W, np. Visaton K 28 WP 8 Ω (Ø 28 × 5,4 mm, −40…+70 °C; TME 10 szt.), przewód skręcony do 100 mm. Sam głośniczek jest szczelny tylko od przodu (IP65), a HMI ma wytrzymać myjkę ciśnieniową: otwór w obudowie wymaga membrany — albo bez otworu, wtedy ciszej.

**Miejsce na złącze główne (rysunek rev. J):** otwór w tylnej ścianie 16,1 × 13,6 mm, ściana ≤ 4,5 mm, kołnierz sześciokątny 18 mm od środka z uszczelką. **Od płytki do ściany 5 mm — elementy po tej stronie płytki niższe niż 5 mm.** Złącze programowania J201 (Samtec FTSH-105-01-L-DV-007-K, jak w ECU, ok. 5,6 mm), diody serwisowe i pola testowe są na stronie od ekranu (decyzja Pawła 1.01.2027), więc wgłębienie w ścianie nie jest potrzebne. Montaż: przykręcić płytkę, dokręcić nakrętkę, dopiero potem przylutować styki. Napięcie 30 V dotyczy pracy ciągłej; krótkie przepięcia w instalacji (do 35 V) są daleko od przebicia: takie same złącza innego producenta mają w karcie 800 V udarowo (Binder 99 0486 12 08).

**Przydział styków — decyzja Pawła 31.12.2026.** Kolory żył z karty wtyku (s. 3). Styki 1–7 leżą na okręgu, 8 w środku.

| Styk | Kolor | Obwód | Dokąd |
|---|---|---|---|
| 1 | biały | +12 V HMI | J8101 pin 10 |
| 2 | brązowy | masa HMI | J8101 pin 21 |
| 3 | zielony | CAN H | J8101 pin 9 |
| 4 | żółty | CAN L | J8101 pin 20, para z CAN H |
| 5 | szary | masa przycisków | złącze przycisków |
| 6 | różowy | drabinka przycisków | złącze przycisków |
| 7 | niebieski | podświetlenie przycisków | złącze przycisków |
| 8 | czerwony | wolny, zaizolowany | — |

Powód kolejności: +12 V sąsiaduje z masą (zwarcie wyłącza bezpiecznik F5401) i z podświetleniem, a nie z CAN ani z drabinką; wolny styk w środku oddala od siebie pozostałe.

**Obudowa, diody serwisowe i pola testowe (arkusz H8, 1.01.2027, `scripts/hmi_zlacze.py`; sprawdzony przez Pawła 1.01.2027):**
- **Obudowa:** otwór H801 z polem miedzi łączy śrubą metalową obudowę z siecią CHASSIS, a ta idzie do masy przez C801 1 µF 50 V i R801 1 MΩ. Wyładowanie 8 kV podnosi obudowę o 4 V, a 15 kV o 7 V. Bez połączenia obudowa miałaby 6,9 kV i iskra skoczyłaby na płytkę (1 mm powietrza trzyma najwyżej 4,3 kV). Połączenie wprost zrobiłoby z ramy drugi przewód masy: już 0,1 V różnicy przepycha 2 A, czyli granicę styku złącza. **Pod śrubą i słupkiem goły metal** — anodowanie i farba izolują. Pozostałe otwory bez metalizacji.
- **Sześć diod serwisowych** (decyzja Pawła 1.01.2027), widocznych przy otwartej obudowie, jedna pod drugą na stronie od ekranu, obok procesora: **3V15** i **5V** (zielone, wprost z szyn, bez udziału programu), **RUN** (zielona, PC11), **GFX** (zielona, PD2 — układ graficzny i panel odpowiedziały), **CAN** (pomarańczowa, PD6 — przychodzą dane z ECU), **ERR** (czerwona, PB5 — aktywna usterka HMI). Wzory: `firmware.md` E.1. Oporniki 1,0 kΩ, a przy 5 V 2,2 kΩ: 0,7–1,6 mA na diodę, razem najwyżej 4 mA z 12 V, w uśpieniu 0. Diody na 12 V nie ma, bo świeciłaby w uśpieniu (ok. 1 mA wobec 0,065 mA całego HMI). **Diody dowolne 0603, ok. 2 V — wybiera Paweł**; niebieska i biała (ok. 3 V) mogą nie zaświecić z 3,15 V.
  **Ciemny ekran — co mówią diody:** nic nie świeci = brak 12 V albo HMI śpi; 3V15 świeci, a RUN zgaszona = program nie działa; RUN miga, a GFX zgaszona = układ graficzny nie odpowiada; GFX miga = panel albo taśma; GFX świeci = podświetlenie.
- **Pola testowe Ø 1,5 mm** od strony tylnej ściany: 12V, 3V15, 5V, PWR_EN, TX, RX i dwa GND. Żadnych pól na liniach ekranu i kwarcach. TX i RX: port szeregowy do uruchamiania programu, przejściówka 3,3 V.

**Wiązka (decyzja Pawła 31.12.2026):** J8101 przyjmuje przewód 0,5–1,25 mm², a wtyk M12 ma żyły 24 AWG (ok. 0,2 mm²). Przewód wtyku uciąć do ok. 30 cm i połączyć ze zwykłą wiązką w uszczelnionym miejscu; tam też odchodzą trzy przewody do złącza przycisków DTM04-3P. Żyły CAN na tych 30 cm nie są skręcone — przy 500 kbit/s bez znaczenia. Spadek napięcia: 0,3 m × 2 × 84 mΩ/m × 0,29 A = 15 mV.

**Do sprawdzenia na prototypie:** drgania (luzowanie nakrętki, luty styków) i szczelność z połączonym wtykiem (T-ENV-005).

**Odrzucone 31.12.2026:** Deutsch DTM04-4P (cztery obwody, osobny przepust na przyciski), Molex Mini50 34792-8080 (nieszczelny, wtyk 34791-0080 NRND), Binder 99 0486 12 08 (−40 °C, ale tylko IP67 i zaciski śrubowe).

### 8.6 Płytka HMI — obrys i położenie (1.01.2027, decyzje Pawła)

Wymiary w mm, patrząc od strony kierowcy: x od lewej krawędzi szkła ekranu, y od górnej krawędzi płytki. Projekt i kontrole: `pcb/README.md`, rozdz. „Płytka HMI”.

| Co | Wartość | Dlaczego |
|---|---|---|
| Obrys | **67 × 60** (x od 32,5 do 99,5), naroża R 2 | decyzja Pawła 1.01.2027, było 99,5 × 60. Po przeniesieniu procesora na stronę ekranu wszystko mieści się na prawo od taśmy, a połączenia są krótsze o 12 % (2857 zamiast 3247 mm). Z prawej płytka wystaje 6 mm poza szkło (93,34) — tam jest czujnik światła |
| Warstwy | 4, laminat TG155 | F i B — elementy i ścieżki; In1 — cała masa; In2 — zasilanie 3,15 V, a pod przetwornicami, liniami obrazu i parą CAN masa (2.01.2027). W In1 i In2 nie ma żadnej ścieżki, więc 6 warstw nie trzeba |
| Ekran | szkło od x = 0; taśma z lewej, zawinięta pod ekran do gniazda J401 (46,5; 30) | rysunek Riverdi s. 6; kierunek taśmy z rysunku gniazda Hirose |
| Pod taśmą ekranu | nie ma płytki; między jej brzegiem a gniazdem J401 wolne 6,7 mm | usztywniony koniec taśmy (ok. 6,0 mm) wchodzi w gniazdo poziomo; układy na taśmie wypadają poza płytką |
| Procesor U201 | (76,5; 47,3), strona od ekranu; układ graficzny U301 (60,8; 28,5) i pamięć U302 (79,5; 29,3) od strony ściany | U301 stoi między gniazdem taśmy, procesorem i pamięcią, więc trzy wiązki linii rozchodzą się z niego bez krzyżowania (2.01.2027) |
| Zasilacz podświetlenia | za gniazdem J401, strona od ściany (x 35,5–49), ≥ 3 mm od brzegu płytki (uwaga Pawła 1.01.2027) | krótka droga do pinu 49 taśmy. Dwie warstwy masy oddzielają go od taśmy: zakłócenie linii obrazu ≤ 15 mV wobec 545 mV zapasu, bez nich 1,45 V (`pcb/narzedzia/hmi/zasilacz_tasma.py`) |
| Śruby | 4 × M3: (36,3; 3,8), (36,3; 56,2), (95,7; 56,2) i metalizowana H801 (95,7; 3,8) | rogi płytki, przykręcone do tylnej ściany; lewe dwie wypadają za ekranem, 36 mm od jego lewej krawędzi |
| Złącze M12 (J801) | środek (82,0; 11,6), prawy górny róg; **3 mm wolnego od kołnierza dookoła, po obu stronach płytki**, także do podkładki śruby H801 | wybór Pawła; w środku płytki przecinałoby linie obrazu. Odstęp 3 mm: uwaga Pawła 1.01.2027, tyle co przy złączach ECU — miejsce na lutownicę, wymianę części i słupek obudowy. Kołnierz wisi 3 mm nad płytką; końcówki wystają po stronie ekranu 0,9 mm |
| Czujnik światła | (96,4; 30), obok ekranu | pod szkłem by nie działał |
| J201 | (89,5; 27,7), za szkłem obok panelu | tam do szkła jest 8,4 mm, nad resztą płytki 4 mm |
| Złącze głośniczka J901 | (35,7; 48,0), lewy brzeg, strona od ściany; wtyk wchodzi z lewej i wystaje 3,1 mm poza płytkę | przy pustym miejscu pod szkłem na lewo od płytki, gdzie zmieści się głośniczek |
| Diody serwisowe, pola testowe | diody: x = 86–92, y = 41–51, obok procesora; pola testowe: dwa rzędy y = 50,4 i 53,9, x = 51–62, a 12 V osobno (36,5; 49,1); między polami co najmniej 2 mm | przy swoich pinach ścieżki są krótkie i się nie krzyżują (2.01.2027); widać je po odchyleniu ekranu na taśmie, HMI przy tym działa |

Odstęp płytka – tył panelu 4 mm i płytka – ściana 5 mm to założenia do projektu obudowy. Najwyższe części: 2,75 mm od strony ekranu (J401), 4,35 mm od strony ściany (J901 z wtykiem, zostaje 0,65 mm), dalej L501 3,6 mm.

---

## 9. Budżety

Szacunki z wartości typowych z kart katalogowych. **Do weryfikacji pomiarem.**

### 9.1 Pobór prądu, strona 12 V

| Pozycja | Prąd | Moc |
|---|---|---|
| ECU — logika i czujniki (w tym diody serwisowe ≤ 6,3 mA, rozdz. 3.5; od 12.12.2026 strona ECU izolatora USB ≤ 9,5 mA z 3,3 V bez kabla, ≤ 15,9 mA w transmisji — `scripts/usb.py` p. 4) | ~120 mA | ~1,3 W |
| HMI — procesor, układ graficzny, panel, podświetlenie 80 mA, LED przycisków | ~208 mA, ciągle ≤ 302 mA | ~2,5 W, ciągle ≤ 3,6 W (`scripts/hmi_szyny.py`, 2.01.2027 — podświetlenie przycisków 40 mA, 6 diod serwisowych, głośniczek). Bezpiecznik F5401 (0,75 A od 31.12.2026): przy 83 °C w ECU trzyma 372 mA, HMI bierze wtedy ≤ 291 mA (akumulator ≥ 12,6 V; wszystkie skrajności naraz); na postoju (63 °C) 478 mA wobec ≤ 322 mA |
| **System sterujący razem** | **~325 mA** | **~3,8 W** |
| Wentylator chłodnicy | ~6 A | 72 W |
| Pompa paliwa (B/C) | ~4 A | 48 W |
| Oświetlenie: przód 35 W (halogen fabryczny albo lampa LED — ECU-AUX-005, cel Pawła 26.11.2026), tył ~5 W | ~3,3 A | ~40 W |
| Przekaźnik rozrusznika (cewka, ≤ 5 s) | **≤ 3,6 A** przy 12 V (4,0 Ω przy 2 °C → 3,34 Ω przy −40 °C; pomiar 30.11.2026). Kanał projektowany na 5,4 A przy 18 V (ECU-PWR-013) | **≤ 43 W** |
| **Szczyt** | **~17,2 A** | **~207 W** |
| Typowa jazda (bez wentylatora) | ~3,6 A | ~44 W |

**Stan 2.12.2026 (O-071):** fabrycznie przednia lampa jest zasilana z wyjścia AC regulatora, a strona DC na wolnych obrotach nie ładuje (12,5 V, z wentylatorem 12 V). Decyzja Pawła: regulator pełnookresowy DC, lampa z DC przez PROFET — bilans poniżej obowiązuje po wymianie regulatora i wymaga danych przewiniętego statora.

**Moc uzwojenia ładującego — niezmierzona (Z33, korekta 26.11.2026).** Dawny zapis „typowo 150–200 W” nie miał źródła. Fabryczny reflektor Beta 2T to halogen 35 W, a wzmocnione statory do Beta 300 RR 2015 deklarują 100 W DC jako wyraźny wzrost względem fabrycznego — fabryczny daje więc prawdopodobnie < 100 W. Typowa jazda (~44 W) powinna się mieścić; **wentylator (~72 W) razem ze światłami prawdopodobnie przekracza moc ładowania** — różnicę pokrywa akumulator, a niskie napięcie wykrywają DTC-PWR-05/06. Samo ECU z HMI to najgorzej ok. 5,2 W z akumulatora (ECU A 2,9 W + HMI 2,3 W; wszystkie maksima naraz).

**Przewinięcie statora (Paweł 27.12.2026, O-071).** Specjalista przewija uzwojenie ładujące na mocniejsze. Pomiaru fabrycznego statora nie będzie. Warunki dla wykonawcy:

| Uzwojenie | Warunek | Powód |
|---|---|---|
| **Wzbudzające** (czerwono-biały, czarno-czerwony) | **Bez zmian:** zwoje, drut, kierunek, miejsce na rdzeniu, kolory przewodów. Rezystancja 13,7 Ω przy 2 °C, czyli ok. 14,7 Ω przy 20 °C | Z niego jest energia iskry; mocniejsze grzeje blok CDI (granica 2,2 A, ECU-IGN-042), a zamienione końce psują rozpoznanie kierunku obrotu (ECU-IGN-019) |
| **Ładujące** (żółty, biały) | Oba końce wyprowadzone, żaden na masie rdzenia; brak połączenia ze wzbudzającym | Regulator pełnookresowy wymaga uzwojenia pływającego |
| Ładujące — napięcie bez obciążenia | ≤ 50 V szczytowo przy 9600 obr/min (fabryczne ok. 45–50 V) — więcej zwojów tylko po uzgodnieniu | Ochrona wejścia ECU (SYS-ENV-009, `scripts/ochrona_wejscia.py`) |
| Ładujące — prąd zwarcia | ≤ 24 A skutecznie | Prąd TVS na wejściu ECU przy utracie akumulatora (Z39) |

**Dane do uzyskania od wykonawcy:** liczba zwojów i średnica drutu, rezystancja, prąd albo moc przy kilku obrotach, prąd zwarcia. Z nich dobór regulatora i przeliczenie bilansu.

### 9.2 Straty cieplne w obudowie ECU (przebudowa 25.10.2026, MVP-A)

| Źródło | Straty |
|---|---|
| **Blok AC-CDI** (dioda w szeregu, klucz ładujący, tyrystor, diody, tłumik, rezystory) | **≤ 3,59 W w pracy przy granicy 2,2 A** (Beta 1,7 A: 2,84 W); najwięcej w D3102 i Q3103; w STOP D3102 1,64 W i Q3103 0,62 W — `scripts/blok_cdi.py` p. 3 (ECU-IGN-042, Z46; 31.12.2026) |
| PROFET ×4 (16.11.2026) | 0,36 W — szacunek ×4/3 |
| PMIC TPS65381A-Q1 (przetwornica 6 V + regulatory liniowe, od 1.11.2026) | **najgorzej 1,5 W (A) / 1,8 W (B/C)** — bilans szyn z netlisty z maksimami z kart (`scripts/bilans_szyn.py`, 23.12.2026, Z62); wcześniejsze ~0,5 W było szacunkiem |
| Logika (MCU, czujniki, CAN) | w PMIC |
| *Drivery wtryskiwaczy* | *0 W w MVP-A (B/C: ~0,16 W)* |
| **Razem MVP-A** | **≤ 5,5 W przy 2,2 A** (Beta ≤ 4,7 W) — wszystkie maksima naraz |

Dawna pozycja 4,8 W (driver cewki indukcyjnej VBG08H-E) wypadła razem z zapłonem indukcyjnym.

| Wykonanie obudowy (50 °C otoczenia, SYS-ENV-003; przeliczone 31.12.2026) | Wnętrze: Beta 4,7 W | Wnętrze: 2,2 A, 5,5 W |
|---|---|---|
| **Tworzywo + płyta Al pod ECU, ≤ 6 K/W** (wybrane, Z54) | **≤ 78 °C** ✅ | **≤ 83 °C** ✅ (PTC i gniazdo USB do +85 °C) |
| Tworzywo + płyta Al, 5 K/W (typowo) | ~73 °C ✅ | ~77 °C ✅ |
| Aluminium z kontaktem termicznym, 3 K/W | ~64 °C ✅ | ~67 °C ✅ |
| Samo tworzywo, 20 K/W | ~144 °C ❌ | ~160 °C ❌ |

**Decyzja Pawła 8.12.2026: obudowa z tworzywa, jak fabryczne CDI, z płytą aluminiową pod ECU połączoną z PCB przez podkładki.** Ciepło bloku CDI idzie z Q3102, Q3103 i D3102 przez przelotki i izolacyjną podkładkę (strefa WN — napięcie probiercze ≥ 2,2 kV = 2 × 600 V + 1 kV) do płyty. **Granica prądu uzwojenia 2,2 A (decyzja Pawła 30.12.2026)** — wyznacza ją D3102: 137 °C wobec 140 °C przy otoczeniu 50 °C (`scripts/blok_cdi.py` p. 7, Z54); bez płyty za gorąco nawet dla Bety. **Wymiar płyty:** ≤ 6 K/W to ok. 170 cm² powierzchni przy stojącym motocyklu (10 W/m²K) albo ok. 70 cm² w ruchu powietrza (25 W/m²K); pełny prąd uzwojenia występuje tylko na wysokich obrotach.

**Granice temperatury elementów i laminatu (karty producentów, 27.12.2026) — podstawa progów T1 i T2 (ECU-SAF-020):**

| Element | Granica pracy | Skutek w ECU |
|---|---|---|
| Bezpieczniki PTC F1101, F5401 (Bourns MF-SM) | **+85 °C** | F1101 (MF-SM050-2) niesie zasilanie ECU: 0,23 A przy 85 °C; F5401 (MF-SM075-2) zasila HMI: 0,36 A przy 85 °C |
| Gniazdo USB J6201 (GCT USB4720) | **+85 °C** | używane tylko na postoju |
| Diody LED (ROHM SML-D15, SMLD12), gniazdo CR2032 (Renata SMTU2032) | +100 °C | — |
| Kondensatory zapłonowe F862 (KEMET), 630 V DC | +110 °C (kategoria 40/110/56) | napięcie w pracy ≤ 261 V, próg ogranicznika ≤ 355 V |
| Akcelerometr AIS2IH | +115 °C | — |
| Procesor STM32G474VET3 | krzem +130 °C, czyli wnętrze 117 °C w A i 110 °C przy wszystkich blokach włączonych (`scripts/temperatura_procesora.py`) | do 150 °C na krzemie bez uszkodzenia, ale producent nie gwarantuje działania |
| Układy AEC-Q100 Grade 1, czujnik ciśnienia KP464, J8101, J3101 | +125 °C | — |
| Laminat FR-4 TG155 | ok. 130 °C pracy ciągłej — **szacunek z wyrobów pokrewnych** ([Nan Ya NP-155FTL](https://www.pcbdirectory.com/equipment/products/pcb-laminate/nan-ya-plastics-corp/49-465-np-155ftl): 130 °C u dystrybutora; [zalecany zapas](https://www.elecrow.com/blog/high-tg-pcb-vs-standard-fr4.html.html) 20–25 °C poniżej Tg 155 °C); JLCPCB nie podaje wartości | nie ogranicza |

**T1 = 85 °C** (granica PTC i USB), **T2 = 95 °C** (decyzja Pawła 27.12.2026; wcześniej 95 i 105 °C). Zapas T1 do najgorszego policzonego wnętrza (83 °C) to tylko 2 °C, a czujniki leżą przy źródłach ciepła — do sprawdzenia w Fazie 6 (T-SAF-020).

**Wniosek (31.12.2026):** wybrana obudowa — tworzywo z płytą Al — mieści się przy płycie ≤ 6 K/W; samo tworzywo jest wykluczone. Najbliżej granicy jest bezpiecznik PTC F1101 (`scripts/ochrona_wejscia.py`): z uzwojeniem Bety trzyma 0,257 A wobec najgorszego poboru 0,240 A przy 12 V, z uzwojeniem 2,2 A 0,239 A wobec 0,208 A przy 14 V. Tylko oba najgorsze przypadki naraz (2,2 A i akumulator bez ładowania) są bez zapasu: 0,239 A wobec 0,240 A. F1101 na PCB z dala od bloku CDI i PMIC.

⚠️ **Ograniczenia bilansu:** uproszczona rezystancja cieplna obudowy (wymagany pełny łańcuch złącze→pad→interfejs→obudowa→otoczenie); straty bloku CDI to szacunek do pomiaru.


### 9.3 Budżet wykonalności (O-067, 26.11.2026)

Granice SYS-RES-001…003 (decyzje Pawła). Sterowniki HAL + USB **zmierzone** kompilacją szkieletu (`scripts/szkielet`), reszta — szacunek (min–max). Przeliczenie: `python3 scripts/budzet_wykonalnosci.py`.

| Zasób ECU | Zużycie | Granica | Wynik |
|---|---|---|---|
| Pamięć programu aplikacji (slot 444 KB) | 37,7 KB sterowniki + 55–101 KB logika = **93–139 KB** | 222 KB | ✅ |
| Bootloader (obszar 64 KB) | 15,9 KB sterowniki + 7–10 KB logika = **23–26 KB** | 32 KB | ✅ |
| RAM (128 KB) | **45–58 KB** — w tym mapy: profil aktywny + „następny” po 8 KB (`scripts/bilans_map.py`; rzeczywiście MVP-A 0,7 KB, B/C ~13 KB), FreeRTOS-MPU 5–9 KB, XCP i ISO-TP 2,5–4,5 KB (zmiana 27.11.2026, decyzja Pawła; wcześniej 3 profile + bufor zapisu i błędnie 0–4 KB stosów) | 64 KB | ✅ |
| Procesor przy 10 000 obr/min | **5–13 %** — szacunek, dominuje pętla 1 kHz; przy pełnych przydziałach czasu zadań 43 % (`scripts/harmonogram.py`, `firmware.md` I.4) | 60 % | ✅ |
| CAN w pracy | **~5 %** (szacunek z SYS-COM-002a/b; lista ramek — O-043) | 50 % | ✅ |
| CAN przy aktualizacji | ~20,7 kB/s przy 80 %: firmware HMI ~13 s, zasoby do ~6 MB w 5 min | 80 % | ✅ |
| S25FL128L (16 MB) | **3928 kB (24 %)** z obrazami *nowy* i *poprzedni* | 50 % | ✅ |
| **HMI (STM32G474VE)** — pamięć programu (slot 224 KB) | 14,8 KB sterowniki + 42–85 KB logika = **57–100 KB** | 112 KB | ✅ |
| **HMI** — bootloader (32 KB) | 6,2 KB sterowniki + 3–5 KB logika = **9–11 KB** | 16 KB | ✅ |
| **HMI** — RAM (128 KB) | **32–59 KB** | 64 KB | ✅ |
| **HMI** — procesor przy ekranie wzorcowym 60 Hz | **~2–4 %** | 60 % | ✅ |
| **HMI** — pamięć zasobów (32 MB, H.12) | **~14,1 MB (44 %)** — `firmware.md` J.1 | 16 MB | ✅ |
| **HMI** — pamięć graficzna EVE4 (1 MB) | **648 KB w ekranie wzorcowym** (`scripts/ekran_eve.py`), dowód na gotowej płytce (HMI-UI-015) | 768 KB (75 %, decyzja Pawła) | ✅ |
| **HMI** — lista wyświetlania EVE4 (2048 poleceń) | **600–1000** przy ekranie wzorcowym — szacunek, dowód na gotowej płytce | 1536 (75 %) | ✅ |

**Zmiany wymuszone budżetem (decyzje Pawła 26.11.2026):** HMI na **STM32G474RE** — ten sam procesor co ECU, od 31.12.2026 w większej obudowie, STM32G474VE (najpierw STM32G0B1xE z budżetu pamięci, potem zmiana ze względu na wymaganie wyglądu HMI-UI-015); osobna pamięć W25Q na płytce HMI usunięta — zasoby w 32 MB modułu wyświetlacza (31.12.2026: moduł zastąpiony własną płytką, pamięć 32 MB wraca na płytkę HMI); jeden slot aplikacji ECU i obrazy w pamięci zewnętrznej zamiast dwóch slotów (`firmware.md` H.1); W25Q128 zamiast W25Q64; CAN do 80 % tylko w trybie aktualizacji. Przy dwóch slotach aplikacja (112 KB granicy) i bootloader (16 KB) przekraczały granice.

⚠️ **Ograniczenia:** logika aplikacji i czasy obsługi to szacunki inżynierskie — dlatego granica 50/60 %; dowód w G3 z raportu kompilacji i pomiaru obciążenia (T-RES-001).

---

## 10. Obudowy

**Decyzja Pawła 1.11.2026: jedna PCB dla wariantów A, B i C; osobna obudowa dla wariantu A i osobna dla B/C.** Ten rozdział opisuje obudowę wariantu A. Obudowa i termika B/C — przy etapie B/C (O-065). Na wspólnej PCB zostaje miejsce pod kontakt termiczny drivera zapłonu TCI z przyszłą obudową B/C.

### ECU — obudowa wariantu A

| Parametr | Wymaganie |
|---|---|
| Szczelność | **IP6K7** (ISO 20653) — zanurzenie, przeprawy wodne. **Miejsce osłonięte: bez myjki ciśnieniowej i bez bezpośredniej strugi wody** (IP6K5 nie wymagane), zakaz w instrukcji (SYS-ENV-005, Z32, decyzja Pawła 26.11.2026) |
| Próby środowiskowe | 30 cykli −40…+85 °C (próba od −18 °C), zanurzenie nagrzanej obudowy w wodzie lodowej (10 cykli), wilgotne gorąco z kondensacją przez membranę (SYS-ENV-014…016) |
| Wyrównanie ciśnienia | **Membrana odpowietrzająca obowiązkowa** — czujnik ciśnienia atmosferycznego (KP464) w hermetycznej obudowie byłby bezużyteczny. Zapobiega też kondensacji przy zmianach temperatury. **Membrana i obudowa nieprzepuszczające światła** — KP464 jest czuły na światło powyżej 1 lx |
| Odprowadzanie ciepła | Obudowa z tworzywa z płytą Al pod ECU (decyzja Pawła 8.12.2026), płyta → otoczenie ≤ 6 K/W; pady z bloku AC-CDI, PROFET-ów i PMIC do płyty — rozdz. 9.2 |
| Przepusty | J8101 (TE AMPSEAL 35, kątowe, z uszczelką kołnierza) przy jednej krawędzi płytki i J3101 (Molex MX150L 2 × 2) na innej krawędzi, przy strefie WN; uszczelnienie gniazd w ściance obudowy — w projekcie obudowy (20.12.2026); headery wlutowane + USB-C uszczelnione lub z zaślepką, IP67 |
| Wibracje | Mocowanie PCB w kilku punktach, nie tylko na złączu; silikonowe tuleje w punktach montażu do ramy |
| Temperatura | **−40…+50 °C otoczenia w miejscu montażu** (SYS-ENV-003, zmiana 1.11.2026 — decyzja Pawła; Z20), przechowywanie −40…+85 °C (SYS-ENV-004, zmiana 26.11.2026). Wnętrze ≤ 83 °C (tworzywo z płytą Al ≤ 6 K/W, najgorszy przypadek), Beta ≤ 78 °C — rozdz. 9.2. Ochrona termiczna: ECU-SAF-020 |
| Dostęp serwisowy | Otwarcie bez niszczenia uszczelnienia (uszczelka wymienna, nie klejona) — dostęp do złącza SWD i zworki triggera |
| Montaż | Odporny na uderzenia; z dala od strumienia błota i gorąca wydechu |

### HMI

| Parametr | Wymaganie |
|---|---|
| Szczelność | **IP6K7 + IP6K9K** (ISO 20653) — zanurzenie i myjka ciśnieniowa (woda 80 °C, 8–10 MPa). Dotyczy też panelu przycisków i złączy — **złącze główne M12 z wtykiem: IP68 i IP69K w kartach** (rozdz. 8.5); DTM04-3P przycisków: potwierdzić w karcie. SYS-ENV-005, decyzja Pawła 26.11.2026 |
| Próby środowiskowe | 30 cykli −30…+80 °C (próba od −18 °C), zanurzenie w wodzie lodowej po nagrzaniu do +70 °C (10 cykli), wilgotne gorąco (SYS-ENV-014…016) |
| Szkło | Panel ma własne szkło klejone optycznie — **bez osobnej szyby**; obudowa uszczelnia się na szkle, jasna ramka zasłania jego czarny brzeg (rozdz. 8.2) |
| Odblaski | **Suma odbić lustrzanych osłony ≤ 5 %** (kontrast w słońcu ≥ 3:1) — spełnia je szkło klejone optycznie do panelu: 3,4:1; dodatkowa szyba ze szczeliną daje 1,8:1 (rozdz. 8.2, decyzje Pawła 11.11 i 31.12.2026) |
| Przepusty | **Jeden: złącze główne M12** w tylnej ścianie — otwór 16,1 × 13,6 mm, ściana ≤ 4,5 mm, 5 mm od płytki do ściany, nakrętka od zewnątrz (rozdz. 8.5). Głośniczek (opcja): otwór tylko z membraną, która trzyma wodę z myjki, albo bez otworu (rozdz. 8.5). Pianka dociskająca taśmę ekranu do gniazda — w pasie 6,7 mm przed gniazdem; dalej taśma przyklejona cienką taśmą dwustronną do tyłu panelu, żeby nie drgała |
| Miejsce na płytkę | Płytka 67 × 60 mm przykręcona 4 × M3 **do tylnej ściany**, zanim założy się ekran; słupek przy złączu M12 z gołym metalem (śruba H801 łączy obudowę z masą). Od ściany: 5 mm, płytka 1,6 mm, 4 mm, panel 5,7 mm. Nad czujnikiem światła okienko z przezroczystym pręcikiem sięgającym tuż nad czujnik. Położenie otworów: rozdz. 8.6 |
| Wibracje | Mocowanie do kierownicy przez elementy tłumiące — panel LCD jest wrażliwy na wibracje |
| Temperatura | **Powietrze −20…+45 °C, przy +45 °C słońce 1000 W/m² na postoju — panel ≤ 70 °C, bez daszka** (SYS-ENV-003a, decyzja Pawła 31.12.2026). Warunki: **jasne aluminium, kontakt cieplny ≥ 0,5 W/K, ramka na czarnym brzegu szkła**; czarna obudowa nie przechodzi, tworzywo bez kontaktu wykluczone — rozdz. 8.2. Przechowywanie −30…+80 °C (SYS-ENV-004) |
| Widoczność nocna | Regulowana jasność podświetlenia |

---

## 11. Wymagania instalacyjne

Elementy fabrycznej instalacji, które **muszą pozostać**, mimo że ECU jest standalone:

| Element | Dlaczego |
|---|---|
| **Stator** | Uzwojenie ładujące — jedyne źródło energii ładującej akumulator. **Uzwojenie wzbudzające — źródło energii zapłonu (AC-CDI)**, prowadzone do ECU |
| **Regulator napięcia i prostownik** | Bez niego napięcie rośnie z obrotami i zniszczy akumulator oraz odbiorniki. **Musi być pełnookresowy DC** — cała moc uzwojenia ładującego po stronie DC, bo przednia lampa jest zasilana z ECU przez PROFET. Motocykle z fabryczną instalacją AC (np. Beta 300 RR 2015: przód z wyjścia AC regulatora AKM6000/SH721AA) wymagają wymiany regulatora — decyzja Pawła 2.12.2026, dobór w O-071 |
| **Akumulator** | ECU zasilane wyłącznie z akumulatora; dodatkowo bufor wygładzający tętnienia |
| **Czujnik prędkości koła** | Wykorzystywany przez ECU |
| **Cewka zapłonowa** | **Fabryczna RC01 IG5128 (cewka CDI), zachowana.** Uzwojenie pierwotne dostaje impuls z kondensatora w ECU |
| **Przycisk kill switcha** | **Fabryczny, zwierny (NO), dwuprzewodowy, odizolowany od kierownicy** — z **rezystorem R_par 470 Ω 1 % ≥ 0,25 W zalanym przy przycisku** (równolegle do styku; wartość — decyzja Pawła 3.12.2026). Bez R_par ECU czyta stan jak przerwę i nie pozwala uruchomić silnika (`firmware.md` B.2.5.1, decyzja Pawła 2.12.2026) |

**Elementy usuwane:** fabryczny sterownik zapłonu, fabryczna wiązka sygnałowa, licznik, pompka olejowa w silnikach TPI/TBI (przejście na premiks).

**Kondensator buforowy na wejściu zasilania ECU** jest wymagany, żeby ECU pracowało stabilnie przy tętniącym napięciu z prostownika przy uszkodzonym lub odłączonym akumulatorze. Granica działania to ~7 V na złączu; akumulator przy 7 V jest już zniszczony, nie tylko rozładowany. W AC-CDI energia iskry pochodzi z uzwojenia wzbudzającego, nie z akumulatora — przy 7 V akumulator zasila wyłącznie logikę ECU i kondycjoner VR (ECU-IGN-021).

---

## 12. Kwestia regulacyjna

Homologacja pojazdu nie dotyczy — produkt offroad i motorsport, nie do ruchu drogowego. Sprzedaż urządzenia elektronicznego w UE może jednak wiązać się z obowiązkami niezależnymi od homologacji (CE/EMC, RoHS, WEEE). **Do sprawdzenia z kimś kompetentnym przed produkcją i sprzedażą** — nie blokuje obecnych prac. Claude nie jest prawnikiem ani rzeczoznawcą.

---

## 13. Obwiednia środowiskowa i elektryczna

**Część ustalona 13.10.2026 — temperatura (SYS-ENV-003, 003a, 003b, 004). Obwiednia napięciowa ustalona 18.10.2026 (rozdz. 13.1, O-022). Otwarte: profil wibracji — O-047.** Przyjęte podejście: bierzemy **strukturę listy prób** z norm automotive i **wartości wyprowadzamy z naszego układu**, nie z norm.

| Źródło | Co z niego bierzemy |
|---|---|
| **AEC-Q100 / AEC-Q200** | Siatkę klas temperaturowych jako język doboru: Grade 1 to −40…+125 °C, Grade 2 to −40…+105 °C, Grade 3 to −40…+85 °C. Wymaganie SYS-ENV-003b odwołuje się do tych klas zamiast do luźnych wartości z kart |
| **ISO 16750-2** | Lista prób elektrycznych: przepięcie, nakładający się przebieg AC, powolny i gwałtowny spadek napięcia, zachowanie przy resecie, profil rozruchu, zrzut obciążenia, odwrotna polaryzacja, przesunięcie masy, rozwarcie, zwarcie |
| **ISO 16750-3** | Struktura profili wibracji i udarów |
| **ISO 16750-4** | Struktura wymagań temperaturowych, cykli termicznych, wilgotności i szczelności — przyjęte próby 5.3, 5.4.3 (zanurzenie), 5.6 (SYS-ENV-014…016, O-046) |
| **ISO 20653** | Kody szczelności pojazdowe: IP6K7 (zanurzenie), IP6K9K (myjka ciśnieniowa, woda 80 °C) — SYS-ENV-005 |
| **ISO 7637-2** | Zestaw impulsów testowych na linii zasilania |

**Dlaczego wartości nie pochodzą z norm.** Normy są pisane dla samochodów, a **zrzut obciążenia skaluje się z wydajnością alternatora**: stator 150–200 W daje zaburzenie o rząd wielkości mniejsze niż alternator samochodowy 1–2 kW. Przyjęcie wartości samochodowych oznaczałoby przepłacenie za ochronę wejścia zaprojektowaną pod zjawisko, które w tym motocyklu nie wystąpi.

### 13.1 Obwiednia napięciowa (decyzje Pawła 18.10.2026)

**Instalacja odniesienia:** fabrycznie regulator **Arrowhead AKM6000** = zamiennik **Shindengen SH721AA** (Beta 2728101000, KTM/Husqvarna 80011034000) — **jednofazowy, tyrystorowy, bocznikowy**, ten sam na całej platformie docelowej. Akumulator **kwasowy / AGM / żelowy, zawsze podłączony**. Rozruch awaryjny **wyłącznie kopniakiem**. **MVP-A od 2.12.2026: regulator pełnookresowy DC zamiast fabrycznego** (przednia lampa fabrycznie z wyjścia AC — O-071); obwiednia poniżej do przeglądu po doborze regulatora.

**Dlaczego samochodowy zrzut obciążenia 101 V tu nie występuje:** powstaje w alternatorze z uzwojeniem wzbudzenia, którego pole wygasa setki milisekund. Stator z magnesami trwałymi z regulatorem bocznikowym jest zwierany co półokres — mechanizm długiego impulsu nie istnieje. Realne zagrożenia: **awaria regulatora** i **poluzowany zacisk akumulatora**.

Wartości normowe za: Analog Devices, LT Journal v26n4 (ISO 16750-2, ISO 7637-2, instalacja 12 V).

| Zdarzenie | Norma | Nasza wartość | Wymagane zachowanie | Wymaganie |
|---|---|---|---|---|
| Zakres pracy | 6–16 V | 9–16 V pełna funkcja, 7–18 V sterowanie silnikiem, rozruch od 7 V | Bez zmian | SYS-ENV-001, -002, ECU-IGN-021 |
| Awaria regulatora — przepięcie | 18 V / 60 min | **18 V ciągle** | Praca; ostrzeżenie od 17 V i wentylator jako obciążenie | SYS-ENV-002, ECU-PWR-009 |
| Odwrotna polaryzacja | −14 V / 60 s | **−14 V / 60 s** | Przetrwać bez uszkodzenia i bez przepalenia bezpiecznika | SYS-ENV-008 |
| Zrzut obciążenia ograniczony (poluzowany zacisk) | 35 V / 400 ms | **≤ 50 V szczytowo przez ≤ 2 półokresy** (pomiar 2.12.2026: ±37,1 V przy 7315 obr/min, 45–49 V przy 9600; decyzja Pawła 2.12.2026). Podwójne uszkodzenie (regulator nie ogranicza + brak akumulatora) poza zakresem | Przetrwać; praca nie wymagana | SYS-ENV-009 |
| Impulsy przewodzone | 1: −150 V/10 Ω/2 ms; 2a: +112 V/2 Ω/50 µs; 3a/3b: −220/+150 V/50 Ω/150 ns | Te same poziomy | 1, 3a, 3b: przetrwać, dopuszczalny reset; 2a: praca bez zakłóceń | SYS-ENV-010 |
| Tętnienia nałożone | 1–4 Vpp, 50 Hz–25 kHz | **Z pomiaru tętnień na akumulatorze ×2** | Praca bez zakłóceń | Pomiar w sesji |
| Zapad | 4,5 V / 100 ms | **Akceptowane ograniczenie** | ECU może zasnąć (TJA1043: VCC < ~3,5 V przez > 100 ms); ponowne naciśnięcie przycisku je budzi. Rozrusznik i tak by się zatrzymał | Instrukcja |
| Rozruch z kabli 24 V | 24 V / 60 s | **Poza zakresem** | Instrukcja: nie używać źródeł 24 V | — |

**Konsekwencje dla ochrony wejścia (rozdz. 4.4):**
- **TVS dwukierunkowy** — jednokierunkowy przy odwróconym akumulatorze przewodzi jak dioda i ginie albo przepala bezpiecznik
- Napięcie pracy TVS powyżej 18 V ciągłej pracy; napięcie ograniczania i energia dobrane pod zrzut ≤ 50 V / ≤ 2 półokresy oraz impulsy 1 i 2a — obliczenie energii jako dowód (SYS-ENV-010). **Od 2.12.2026 SMCJ22CA zamiast SMCJ33CA** (decyzja Pawła; wcześniej rozważany SMCJ24CA dawał wejście 36,4 V) — przy źródle 45–49 V SMCJ33CA trzyma wejście na 41–49 V, ponad 40 V VBATP PMIC i ponad 35 V przepięcia ograniczonego PROFET-ów (arkusz 1.1 rew. F)
- **Wszystko na wejściu, przed TVS i za nim, ≥ 40 V**: PMIC (VBATP maks. bezwzględne 40 V, IGN −7…40 V), dioda, kondensatory wejściowe. TJA1043 ma 58 V
- Odrzucony duży kondensator podtrzymujący na zapad 4,5 V: 7–23 mF, upływ elektrolitu do ~1 mA przy limicie uśpienia 150 µA, prąd udarowy, starzenie w +85 °C — przy zysku jednego naciśnięcia przycisku

**Do sesji pomiarowej** (`measurements/pomiar-wzbudzajacego.md`): napięcie i tętnienia na akumulatorze przy kilku obrotach; napięcie przemienne jałowe uzwojenia ładującego z odpiętym regulatorem — najgorszy przypadek awarii regulatora i podstawa korekty 35 V.
