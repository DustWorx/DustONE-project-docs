#!/usr/bin/env python3
"""Generuje schemat/SKROTY.md — słownik nazw sieci, pinów złączy, oznaczeń diod i skrótów ze schematów ECU i HMI (prośba Pawła 21.12.2026).

Źródła: arkusze schemat/ecu i schemat/hmi (sieci, arkusze, opisy sieci z list połączeń) + rozwinięcia skrótów niżej (ROZW, ROZW_HMI).
Każda sieć z netlisty musi mieć rozwinięcie — brak = błąd skryptu; kontrola.py sprawdza, że plik obejmuje wszystkie sieci.
Uruchomienie po każdej zmianie nazw sieci: python3 scripts/skroty.py
"""
import os, re, sys, io

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(TU, '..')
sys.path[:0] = [os.path.join(REPO, 'schemat'), os.path.join(REPO, 'schemat', 'ecu'), os.path.join(REPO, 'schemat', 'lib')]

# sieć: (rozwinięcie po angielsku, znaczenie po polsku — puste = opis sieci z arkusza)
ROZW = {
    'ACC_CS': ('ACCelerometer Chip Select', 'Wybór akcelerometru AIS2IH (U7102) na SPI2, z PD7.'),
    'ACC_INT': ('ACCelerometer INTerrupt', 'Przerwanie INT1 akcelerometru do PE0.'),
    'ACC_VDD': ('ACCelerometer VDD', ''),
    'BKP_CELL': ('BacKuP CELL', 'Plus ogniwa CR2032 domeny podtrzymywanej (RTC) — tylko do anody D1301.'),
    'BKP_D': ('BacKuP Diode', 'Węzeł między diodą D1301 a rezystorem domeny podtrzymywanej.'),
    'CAM_IN': ('CAMshaft INput', 'Przewód czujnika fazy wałka rozrządu z wiązki [4T].'),
    'CAM_PU': ('CAMshaft Pull-Up', 'Węzeł podciągnięcia wejścia wałka [4T].'),
    'CAM_SIG': ('CAMshaft SIGnal', 'Sygnał fazy wałka do PD4 [4T].'),
    'CAM_D': ('CAMshaft Drain', 'Dren przesuwnika Q4320 za rezystorem 1 kΩ [4T].'),
    'WHEEL_D': ('WHEEL Drain', 'Dren przesuwnika Q4310 za rezystorem 1 kΩ.'),
    'CAM_SIG_G': ('CAMshaft SIGnal Gate', 'Bramka tranzystora przesuwnika Q4320 [4T].'),
    'CANH': ('CAN High', ''), 'CANL': ('CAN Low', ''),
    'CAN_EN': ('CAN ENable', 'Wejście EN transceivera TJA1043 (wybór trybu) z PE2.'),
    'CAN_ERR_N': ('CAN ERRor, Negated', 'Wyjście ERR_N TJA1043 (aktywne niskim: błąd albo źródło wybudzenia) do PC9.'),
    'CAN_INH': ('CAN INHibit', 'Wyjście INH TJA1043 — po wybudzeniu z CAN włącza PMIC (przez R6102 → INH_IGN).'),
    'CAN_LED_A': ('CAN LED Anode', ''), 'CAN_LED_D': ('CAN LED Drain', ''), 'CAN_LED_G': ('CAN LED Gate', ''),
    'CAN_LED_P': ('CAN LED P-MOSFET drain', ''),
    'CAN_RXD': ('CAN Receive Data', ''),
    'CAN_STB_N': ('CAN STandBy, Negated', 'Wejście STB_N TJA1043 (aktywne niskim — tryb czuwania) z PD3.'),
    'CAN_STR': ('CAN STRetch', ''),
    'CAN_TERM': ('CAN TERMination', 'Środek terminacji dzielonej 2 × 60 Ω — pin SPLIT TJA1043.'),
    'CAN_TXD': ('CAN Transmit Data', 'Dane nadawane z PD1 do TJA1043.'),
    'CAN_VBAT': ('CAN VBAT', 'Zasilanie BAT transceivera TJA1043 z VBAT_PROT przez filtr 1 kΩ / 10 nF — czuwa także w uśpieniu.'),
    'CAN_WAKE': ('CAN WAKE', 'Wejście lokalnego wybudzenia WAKE TJA1043 (przycisk START).'),
    'CAP_HV': ('CAPacitor, High Voltage', ''),
    'CAP_V_SENSE': ('CAPacitor Voltage SENSE', ''),
    'CHG_B': ('CHarGe enable — transistor Base', ''),
    'CLAMP_K': ('CLAMP, Kathode (cathode)', ''),
    'CLT_IN': ('CooLant Temperature INput', ''), 'CLT_NTC': ('CooLant Temperature NTC', 'Napięcie NTC cieczy do ADC PC1.'),
    'COIL_OUT': ('COIL OUTput', ''),
    'COUT1': ('Comparator OUTput 1', 'Wyjście kanału 1 MAX9926 przed zworką R4106.'),
    'CRANK_SIG': ('CRANKshaft SIGnal', ''), 'CRANK_SIG2': ('CRANKshaft SIGnal, channel 2', ''),
    'ENDRV': ('ENable DRiVe', 'Sprzętowe zezwolenie z PMIC (watchdog, nadzór szyn) — bramka AND zapłonu, PROFET rozrusznika, odczyt PE5, dioda ENDRV.'),
    'ENDRV_G': ('ENDRV LED buffer Gate', ''), 'ENDRV_LA': ('ENDRV LED Anode', ''), 'ENDRV_LD': ('ENDRV LED Drain', ''),
    'EN_IGN': ('ENable IGNition', ''),
    'EXC_CHG_EN': ('EXCiter CHarGe ENable', ''),
    'DAMP_1': ('DAMPer, middle of resistor pair', ''), 'DAMP_2': ('DAMPer, resistor to capacitor', ''),
    'EXC_IN': ('EXCiter winding INput, before series diode', ''),
    'EXC_HOT': ('EXCiter, HOT end, after series diode', ''),
    'EXC_V_SENSE': ('EXCiter Voltage SENSE', ''),
    'FW_G': ('FreeWheel switch Gate', ''),
    'GATE_C': ('thyristor GATE, after Coupling capacitor', ''),
    'GATE_LOGIC': ('thyristor GATE pulse, LOGIC', 'Wyjście bramki AND U3242 (polecenie × zezwolenia).'),
    'GATE_P': ('thyristor GATE Pulse', ''), 'GATE_PB': ('thyristor GATE Pulse Buffer', ''),
    'GATE_PBB': ('thyristor GATE Pulse Buffer Base', ''), 'GATE_QB': ('thyristor GATE, Q3242 Base', ''),
    'GEAR_IN': ('GEAR position INput', ''), 'GEAR_POS': ('GEAR POSition', 'Napięcie czujnika biegu do ADC PD8.'),
    'GND': ('GrouND', 'Masa płytki.'), 'GND_FW': ('GrouND, FreeWheel', ''), 'GND_IGN': ('GrouND, IGNition', ''),
    'GND_USB': ('GrouND, USB (laptop side)', ''),
    'HALL_B': ('HALL buffer transistor Base', ''), 'HALL_OC': ('HALL Open Collector', ''), 'HALL_PU': ('HALL Pull-Up', ''),
    'HMI_G': ('HMI power switch Gate', ''), 'HMI_OFF_N': ('HMI OFF, Negated', ''), 'HMI_PWR': ('HMI PoWeR', ''),
    'HMI_PWR_OFF': ('HMI PoWeR OFF', ''), 'HMI_SW': ('HMI SWitched supply', ''),
    'IAT_IN': ('Intake Air Temperature INput', ''), 'IAT_NTC': ('Intake Air Temperature NTC', 'Napięcie NTC powietrza do ADC PE12 [B/C].'),
    'IBAT_SENSE': ('I (current) BATtery SENSE', 'Napięcie czujnika prądu akumulatora do ADC PB13 [opcja].'),
    'IBAT_W': ('I (current) BATtery, Wire', ''),
    'IGN_FIRE_CAP': ('IGNition FIRE CAPture', ''), 'IGN_GATE': ('IGNition thyristor GATE', ''),
    'IGN_GATE_CMD': ('IGNition GATE CoMmanD', ''),
    'INH_IGN': ('INHibit → IGN input', ''),
    'INJ1_IN': ('INJector 1 INput', ''), 'INJ1_OUT': ('INJector 1 OUTput', ''),
    'INJ2_IN': ('INJector 2 INput', ''), 'INJ2_OUT': ('INJector 2 OUTput', ''),
    'KEY_DRV': ('low-side KEY DRiVe', 'Wyjście bramki sterującej klucza masy przekaźnika rozrusznika (KEY = klucz masy, low-side switch).'),
    'KEY_G': ('low-side KEY Gate', 'Bramka Q5202 — klucz masy przekaźnika rozrusznika.'),
    'KEY_N': ('low-side KEY enable, Negated', ''),
    'KILL_A1': ('KILL comparator A output, path 1', 'Wyjście komparatora progu dolnego ścieżki 1.'),
    'KILL_A2': ('KILL comparator A output, path 2', 'Wyjście komparatora progu dolnego ścieżki 2.'),
    'KILL_B': ('KILL switch transistor Base', ''), 'KILL_CMP_FB': ('KILL CoMParator FeedBack', ''),
    'KILL_EN1': ('KILL ENable, path 1', ''), 'KILL_G': ('KILL switch Gate', ''),
    'KILL_H1': ('KILL High threshold, path 1', ''), 'KILL_H2': ('KILL High threshold, path 2', ''),
    'KILL_IN': ('KILL INput', ''), 'KILL_L1': ('KILL Low threshold, path 1', ''), 'KILL_L2': ('KILL Low threshold, path 2', ''),
    'KILL_LADDER': ('KILL resistor LADDER', ''), 'KILL_MID': ('KILL switch, MIDdle node', ''),
    'KILL_OK2': ('KILL OK, path 2', ''), 'KILL_PU': ('KILL Pull-Up', ''),
    'KILL_QB1': ('KILL inverting transistor (Q) Base, path 1', ''), 'KILL_QB2': ('KILL inverting transistor (Q) Base, path 2', ''),
    'KILL_S1': ('KILL Scaled input, path 1', ''), 'KILL_S2': ('KILL Scaled input, path 2', ''),
    'KILL_SW': ('KILL SWitch wire', ''),
    'KP464_CS': ('KP464 Chip Select', 'Wybór czujnika ciśnienia KP464 (U7103) na SPI2, z PF2.'),
    'LAMP_D': ('LAMP transistor Drain', ''), 'LAMP_FB': ('LAMP FeedBack', ''), 'LAMP_OUT': ('LAMP OUTput', ''),
    'LAMP_PWM': ('LAMP PWM', ''),
    'LED_ERR': ('LED ERRor', 'PA15 — dioda ERR (aktywna usterka K1–K4); aktywna stanem niskim.'),
    'LED_IGN': ('LED IGNition', 'PB10 — dioda IGN (polecenie wyzwalania tyrystora); aktywna stanem wysokim.'),
    'LED_RUN': ('LED RUN', 'PA9 — dioda RUN (stan programu, wzory firmware.md E.1); aktywna stanem wysokim, R9116 do masy.'),
    'LIM_G': ('LIMiter thyristor Gate', ''), 'LIM_T1': ('LIMiter TVS node 1', ''), 'LIM_T2': ('LIMiter TVS node 2', ''),
    'MCU_BOOT0': ('MCU BOOT0 pin', ''), 'MCU_OSC32_IN': ('MCU 32 kHz OSCillator INput', ''),
    'MCU_OSC32_OUT': ('MCU 32 kHz OSCillator OUTput', ''), 'MCU_OSC_IN': ('MCU OSCillator INput (HSE)', ''),
    'MCU_OSC_OUT': ('MCU OSCillator OUTput (HSE)', ''),
    'MEM_CS': ('MEMory Chip Select', 'Wybór pamięci S25FL128L (U7101), z PD5.'), 'MEM_MISO': ('MEMory Master In Slave Out', 'SPI1 — dane z pamięci do PA6.'),
    'MEM_MOSI': ('MEMory Master Out Slave In', 'SPI1 — dane do pamięci z PA7.'), 'MEM_SCK': ('MEMory Serial ClocK', 'SPI1 — zegar z PA5.'),
    'NC': ('Not Connected', 'Pin celowo niepodłączony.'),
    'NTC_CDI': ('NTC at CDI block', 'Termistor na płytce przy bloku CDI (Q3102, Q3103, C3101) → ADC PE9.'),
    'NTC_PWR': ('NTC at PoWeR section', 'Termistor na płytce w sekcji mocy (PROFET-y, stopień TCI [B/C]) → ADC PE11.'),
    'PMIC_CP1': ('PMIC Charge Pump capacitor 1', 'Kondensator pompy ładunku TPS65381A-Q1.'),
    'PMIC_CP2': ('PMIC Charge Pump capacitor 2', 'Kondensator pompy ładunku TPS65381A-Q1.'),
    'PMIC_DIAG': ('PMIC DIAGnostic output', 'DIAG_OUT PMIC (multiplekser napięć/sygnałów diagnostycznych) do ADC PD9.'),
    'PMIC_NCS': ('PMIC Not Chip Select', 'SPI PMIC — wybór układu (aktywny niskim), z PD6.'),
    'PMIC_NRES': ('PMIC Not RESet', ''),
    'PMIC_RSTEXT': ('PMIC ReSeT EXTension', 'Kondensator przedłużenia czasu resetu PMIC.'),
    'PMIC_SCLK': ('PMIC SPI CLocK', 'SPI3 do PMIC — zegar z PC10.'), 'PMIC_SDI': ('PMIC Serial Data In', 'SPI3 — dane do PMIC z PC12.'),
    'PMIC_SDO': ('PMIC Serial Data Out', 'SPI3 — dane z PMIC do PC11.'),
    'PMIC_SDN6': ('PMIC Switch Drain, VDD6 buck', 'Węzeł przełączający przetwornicy wstępnej VDD6 (dławik).'),
    'PMIC_VCP': ('PMIC Voltage, Charge Pump', ''), 'PMIC_VDD6_ESR': ('PMIC VDD6 ESR resistor node', ''),
    'PMIC_WDI': ('PMIC WatchDog Input', 'Wejście ERROR/WDI PMIC (wyzwalanie watchdoga) z PE4.'),
    'PRESS_IN': ('PRESSure INput', 'Napięcie czujnika ciśnienia do ADC PE8 [B/C].'), 'PRESS_W': ('PRESSure, Wire', ''),
    'PROFET_AUX1': ('PROFET AUXiliary 1', ''), 'PROFET_AUX2': ('PROFET AUXiliary 2', ''),
    'PROFET_DSEL': ('PROFET Diagnosis SELect', ''), 'PROFET_FAN': ('PROFET FAN', ''), 'PROFET_HIBEAM': ('PROFET HIgh BEAM', ''),
    'PROFET_LOWBEAM': ('PROFET LOW BEAM', ''), 'PROFET_POSLIGHT': ('PROFET POSition LIGHT', ''), 'PROFET_PUMP': ('PROFET fuel PUMP', ''),
    'PUMP_IN': ('fuel PUMP channel INput', ''),
    'RDIS_1': ('R DIScharge chain, node 1', ''), 'RDIS_2': ('R DIScharge chain, node 2', ''),
    'RLY_N': ('ReLaY, Negative (coil minus)', ''), 'SNUB': ('SNUBber', 'Środek obwodu RC tłumiącego (snubber) na tyrystorze.'),
    'SPI2_MISO': ('SPI2 Master In Slave Out', ''), 'SPI2_MOSI': ('SPI2 Master Out Slave In', ''), 'SPI2_SCK': ('SPI2 Serial ClocK', ''),
    'STARTER_CMD': ('STARTER CoMmanD', ''), 'STARTER_IN': ('STARTER channel INput', ''),
    'START_IN': ('START button INput', ''), 'START_IN_G': ('START INput level shifter Gate', ''),
    'START_N': ('START, Negated', ''), 'START_PRESSED': ('START PRESSED', ''), 'START_SW': ('START SWitch wire', ''),
    'ST_GATE': ('STarter GATE output', ''),
    'SWCLK': ('Serial Wire CLocK', 'Zegar SWD (programowanie i debug), PA14.'), 'SWDIO': ('Serial Wire Data Input/Output', 'Dane SWD, PA13.'),
    'SWO': ('Serial Wire Output', 'Wyjście śledzenia SWD, PB3.'),
    'TCI_DRV': ('TCI gate DRiVe', ''), 'TCI_DW': ('TCI DWell (charge time) RC', ''), 'TCI_DWD': ('TCI DWell Discharge', ''),
    'TCI_DWOK': ('TCI DWell OK', ''), 'TCI_E': ('TCI IGBT Emitter', ''), 'TCI_ENS': ('TCI ENable Sum', ''),
    'TCI_F1': ('TCI power-limit Feedback node 1', 'Węzeł ograniczenia mocy (BZX84-C22 + 2 × 22 kΩ z kolektora) — między R3512 i R3513.'),
    'TCI_F2': ('TCI power-limit Feedback node 2', 'Katoda D3504 — ograniczenie mocy do bazy Q3502.'),
    'TCI_G': ('TCI IGBT Gate', ''), 'TCI_GON': ('TCI Gate ON', ''), 'TCI_H0': ('TCI Hard-off enable, stage 0', ''),
    'TCI_HARD_EN': ('TCI HARD-off ENable', ''), 'TCI_HE': ('TCI Hard-off Enable', ''), 'TCI_HED1': ('TCI Hard-off Enable Discharge 1', ''),
    'TCI_HE_D': ('TCI Hard-off Enable Delay', ''), 'TCI_HG': ('TCI Hard-off Gate', ''), 'TCI_HSEL': ('TCI Hard-off SELect', ''),
    'TCI_LB': ('TCI current-Limit transistor Base', ''), 'TCI_PB': ('TCI PNP gate driver Base', ''),
    'TCI_PBD': ('TCI PNP driver Base Drive', ''), 'TCI_PC': ('TCI PNP driver Collector', ''), 'TCI_QB': ('TCI Q3504 Base', ''),
    'TCI_REF1': ('TCI REFerence, channel 1', ''), 'TCI_REF2': ('TCI REFerence, channel 2', ''), 'TCI_X': ('TCI charge command (eXecute)', ''),
    'TCI_Z1': ('TCI LVC Zener node 1', 'LVC (ograniczenie napięcia kolektora do akumulatora + Zener) — między R3503 i R3504.'),
    'TCI_Z2': ('TCI LVC Zener node 2', 'LVC — anoda D3502.'), 'TCI_ZB': ('TCI LVC Zener transistor Base', ''),
    'TCI_ZE': ('TCI LVC Zener transistor Emitter', ''), 'TCI_ZR': ('TCI LVC Zener Resistor node', ''),
    'THRESH_FB': ('THRESHold (path 1) FeedBack', ''),
    'TLE9104_CS': ('TLE9104 Chip Select', ''), 'TLE9104_EN': ('TLE9104 ENable', ''), 'TLE9104_EN5': ('TLE9104 ENable, 5 V logic', ''),
    'TLE9104_EN_REQ': ('TLE9104 ENable REQuest', ''),
    'TPS_IN': ('Throttle Position Sensor INput', 'Napięcie TPS do ADC PA4.'), 'TPS_W': ('Throttle Position Sensor, Wire', ''),
    'USB_CC1': ('USB Configuration Channel 1', 'CC1 gniazda USB-C — Rd 5,1 kΩ (tryb urządzenia).'),
    'USB_CC2': ('USB Configuration Channel 2', 'CC2 gniazda USB-C — Rd 5,1 kΩ (tryb urządzenia).'),
    'USB_DET': ('USB DETect', ''), 'USB_DM': ('USB D Minus (MCU side)', 'D− po stronie procesora (za izolatorem) do PA11.'),
    'USB_DP': ('USB D Plus (MCU side)', 'D+ po stronie procesora (za izolatorem) do PA12.'),
    'USB_UDM': ('USB Upstream D Minus (connector side)', 'D− po stronie gniazda (przed izolatorem).'),
    'USB_UDP': ('USB Upstream D Plus (connector side)', 'D+ po stronie gniazda (przed izolatorem).'),
    'USB_V1P8V1': ('USB isolator 1.8 V, side 1', 'Wewnętrzny stabilizator 1,8 V izolatora — strona laptopa (kondensatory).'),
    'USB_V1P8V2': ('USB isolator 1.8 V, side 2', 'Wewnętrzny stabilizator 1,8 V izolatora — strona ECU (kondensatory).'),
    'USB_V3P3V1': ('USB isolator 3.3 V, side 1', 'Wewnętrzny stabilizator 3,3 V izolatora — strona laptopa (kondensatory).'),
    'USB_VBUS': ('USB VBUS', ''),
    'VARIANT_CODE': ('VARIANT CODE', 'Rezystor kodu wariantu płytki (A/B/C) → ADC PB2.'),
    'VBAT_D': ('VBAT after Diode', ''), 'VBAT_F': ('VBAT after Fuse (PTC)', ''), 'VBAT_IN': ('VBAT INput', ''),
    'VBAT_MCU': ('VBAT pin of MCU (backup domain)', ''), 'VBAT_PROT': ('VBAT PROTected', ''),
    'VBAT_SENSE': ('VBAT SENSE', 'Napięcie akumulatora przez dzielnik do ADC PE15.'),
    'VBAT_SW': ('VBAT SWitched', ''), 'VBAT_SW_EN': ('VBAT SWitch ENable', ''), 'VBAT_SW_G': ('VBAT SWitch Gate', ''),
    'VBAT_SW_Q': ('VBAT SWitch, Q4402 drain', ''),
    'VDD3_3': ('VDD 3.3 V', 'Szyna 3,3 V z PMIC (VDD3/5).'), 'VDD5': ('VDD 5 V', 'Szyna 5 V z PMIC.'),
    'VDD5_IGN': ('VDD5, IGNition gate pulse reservoir', ''), 'VDD5_SENSE': ('VDD5 SENSE', 'VDD5 / 2 do ADC PD14.'),
    'VDD6': ('VDD 6 V', ''), 'VDDA': ('VDD Analog', ''),
    'VG_B': ('Gate Voltage switch Base', ''), 'VG_EN': ('Gate Voltage ENable', ''), 'VG_KILL': ('Gate Voltage for KILL switch', ''),
    'VG_N': ('Gate Voltage switch, NPN collector', ''),
    'VR_A': ('Variable Reluctance sensor, wire A', ''), 'VR_A_M': ('VR A, Middle of resistor pair', ''),
    'VR_BIAS': ('Variable Reluctance interface, BIAS reference', ''), 'VR_THR': ('Variable Reluctance interface, THReshold (end of tab)', ''),
    'VR_A_N': ('VR A, Node at IC', ''), 'VR_B': ('Variable Reluctance sensor, wire B', ''),
    'VR_B_M': ('VR B, Middle of resistor pair', ''), 'VR_B_N': ('VR B, Node at IC', ''),
    'VSOUT1': ('Voltage Sensor OUTput 1', 'Zasilanie czujników w wiązce z PMIC (5 V, ochrona zwarć).'),
    'VSOUT1_SENSE': ('VSOUT1 SENSE', 'Napięcie VSOUT1 przez dzielnik do ADC PC2.'),
    'WAKE_SW': ('WAKE SWitch', ''), 'WHEEL_PU': ('WHEEL Pull-Up', ''), 'WHEEL_SPD': ('WHEEL SPeeD', ''),
    'WHEEL_SPD_G': ('WHEEL SPeeD level shifter Gate', ''), 'WHEEL_SW': ('WHEEL (reed) SWitch wire', ''),
}
# Sieci HMI (arkusze H1…H9, od 31.12.2026)
ROZW_HMI = {
    'GND': ('GrouND', 'Masa płytki HMI.'),
    'NC': ('Not Connected', 'Pin celowo niepodłączony.'),
    'HMI_PWR': ('HMI PoWeR', 'Plus 12 V z ECU (arkusz ECU 5.4), styk 1 złącza HMI — przed diodą D101.'),
    'VBAT_HMI': ('Voltage BATtery, HMI', '12 V za diodą D101: przetwornica 3,15 V, stabilizator 5 V, podświetlenie, transceiver CAN.'),
    'VDD3_15': ('Voltage Drain Drain 3.15 V', 'Wspólna szyna logiki 3,15 V: procesor, BT818Q, pamięć, panel, czujniki.'),
    'VDD5_CAN': ('Voltage Drain Drain 5 V, CAN', 'Zasilanie 5 V transceivera TJA1043.'),
    'PWR_EN': ('PoWeR ENable', 'Włączanie trzech układów zasilania — wyjście INH transceivera.'),
    'BUCK_SW': ('BUCK converter SWitch node', 'Węzeł przełączany przetwornicy 3,15 V.'),
    'BUCK_BOOST': ('BUCK converter BOOST capacitor', 'Podwyższone zasilanie klucza przetwornicy (C104).'),
    'BUCK_FB': ('BUCK converter FeedBack', 'Dzielnik napięcia 3,15 V do pinu VFB (0,8 V).'),
    'VDDA': ('Voltage Drain Drain, Analog', 'Zasilanie i odniesienie przetworników ADC procesora, za koralikiem FB201.'),
    'NRST': ('Not ReSeT', 'Reset procesora HMI, aktywny niskim.'),
    'BOOT0': ('BOOT mode 0', 'Wybór startu; w masie przez R201 = start z pamięci programu.'),
    'HSE_IN': ('High Speed External oscillator INput', 'Kwarc 8 MHz.'),
    'HSE_OUT': ('High Speed External oscillator OUTput', 'Kwarc 8 MHz.'),
    'SWDIO': ('Serial Wire Debug, data Input/Output', 'Programowanie procesora HMI — dane.'),
    'SWCLK': ('Serial Wire debug CLocK', 'Programowanie procesora HMI — zegar.'),
    'SWO': ('Serial Wire Output', 'Podgląd pracy programu.'),
    'EVE_CS_N': ('EVE Chip Select, Negated', 'Wybór układu graficznego BT818Q (EVE = Embedded Video Engine).'),
    'EVE_SCK': ('EVE Serial ClocK', 'Zegar łącza Quad-SPI do BT818Q, 20 MHz.'),
    'EVE_IO0': ('EVE Input/Output 0', 'Dane łącza Quad-SPI.'), 'EVE_IO1': ('EVE Input/Output 1', 'Dane łącza Quad-SPI.'),
    'EVE_IO2': ('EVE Input/Output 2', 'Dane łącza Quad-SPI.'), 'EVE_IO3': ('EVE Input/Output 3', 'Dane łącza Quad-SPI.'),
    'EVE_PD_N': ('EVE Power Down, Negated', 'Reset i uśpienie BT818Q.'),
    'EVE_INT_N': ('EVE INTerrupt, Negated', 'BT818Q zgłasza zdarzenie.'),
    'LCD_CS_N': ('LCD Chip Select, Negated', 'Wybór sterownika panelu ILI9488.'),
    'LCD_SCK': ('LCD Serial ClocK', 'Zegar SPI do sterownika panelu.'),
    'LCD_SDO': ('LCD Serial Data Output', 'Dane z panelu do procesora.'), 'LCD_SDI': ('LCD Serial Data Input', 'Dane z procesora do panelu.'),
    'LCD_DCX': ('LCD Data / Command select', 'Rozróżnia polecenie i dane dla sterownika panelu.'),
    'LCD_RESET_N': ('LCD RESET, Negated', 'Reset panelu.'),
    'CAN_RXD': ('CAN Receive Data', 'Odbiór z transceivera TJA1043.'), 'CAN_TXD': ('CAN Transmit Data', 'Nadawanie do transceivera TJA1043.'),
    'CAN_STB_N': ('CAN STandBy, Negated', 'Tryb pracy transceivera.'), 'CAN_EN': ('CAN ENable', 'Tryb pracy transceivera.'),
    'CAN_ERR_N': ('CAN ERRor, Negated', 'Transceiver zgłasza błąd i źródło wybudzenia.'),
    'CANH': ('CAN High', 'Przewód CAN, styk 3 złącza HMI.'), 'CANL': ('CAN Low', 'Przewód CAN, styk 4 złącza HMI.'),
    'CAN_VBAT': ('CAN VBAT', 'Zasilanie czuwania transceivera, za R601.'), 'CAN_WAKE': ('CAN WAKE', 'Wejście budzenia transceivera, za R602.'),
    'CAN_TERM': ('CAN TERMination', 'Środek zakończenia magistrali 2 × 60 Ω, pin SPLIT.'),
    'KEY_LADDER': ('KEY LADDER', 'Węzeł drabinki przycisków na poziomie akumulatora; budzi transceiver.'),
    'KEY_NODE': ('KEY ladder NODE', 'Napięcie drabinki przycisków po dzielniku, do procesora.'),
    'KEY_DIV': ('KEY ladder DIVider', 'Środek dzielnika drabinki, przed tranzystorem Q701.'), 'VBAT_DIV': ('VBAT DIVider', 'Środek dzielnika 12 V, przed tranzystorem Q702.'),
    'KEY_LED_SET': ('KEY LED current SET', 'Opornik R711 ustalający prąd podświetlenia przycisków.'), 'KEY_LED_DRV': ('KEY LED DRiVer', 'Wyjście źródła prądowego U702.'),
    'KEY_LED_OUT': ('KEY LED OUTput', 'Podświetlenie przycisków, styk 7 złącza HMI.'), 'KEY_LED_ERR_N': ('KEY LED ERRor, Negated', 'U702 zgłasza przegrzanie; niski wyłącza wyjście.'),
    'KEY_LED_PWM': ('KEY LED Pulse Width Modulation', 'Jasność podświetlenia przycisków.'),
    'VBAT_SENSE': ('Voltage BATtery SENSE', 'Pomiar napięcia 12 V z ECU, także odniesienie dla przycisków.'), 'V5_SENSE': ('Voltage 5 V SENSE', 'Pomiar napięcia 5 V transceivera.'),
    'TEMP_PANEL': ('TEMPerature of PANEL', 'Termistor NTC przy ekranie.'),
    'BL_PWM': ('BackLight Pulse Width Modulation', 'Jasność ekranu.'), 'BL_FAULT_N': ('BackLight FAULT, Negated', 'Sterownik podświetlenia zgłasza przerwę albo przepięcie.'),
    'I2C_SCL': ('Inter-Integrated Circuit, Serial CLock', 'Czujnik światła — zegar.'), 'I2C_SDA': ('Inter-Integrated Circuit, Serial DAta', 'Czujnik światła — dane.'),
    'LED_RUN': ('LED RUN', 'Dioda serwisowa: program HMI działa.'), 'LED_RUN_A': ('LED RUN, Anode', 'Między opornikiem R804 a diodą RUN.'),
    'LED_GFX': ('LED GraFiX', 'Dioda serwisowa: układ graficzny i panel odpowiedziały przy starcie.'), 'LED_GFX_A': ('LED GraFiX, Anode', 'Między opornikiem R805 a diodą GFX.'),
    'LED_CAN': ('LED CAN', 'Dioda serwisowa: przychodzą dane z ECU.'), 'LED_CAN_A': ('LED CAN, Anode', 'Między opornikiem R806 a diodą CAN.'),
    'LED_ERR': ('LED ERRor', 'Dioda serwisowa: aktywna usterka HMI.'), 'LED_ERR_A': ('LED ERRor, Anode', 'Między opornikiem R807 a diodą ERR.'),
    'LED_3V15_A': ('LED 3V15, Anode', 'Między opornikiem R802 a diodą 3V15.'), 'LED_5V_A': ('LED 5V, Anode', 'Między opornikiem R803 a diodą 5V.'),
    'CHASSIS': ('CHASSIS', 'Metalowa obudowa HMI: przez 1 µF i 1 MΩ do masy.'),
    'AUDIO_L': ('AUDIO Left', 'Dźwięk z układu graficznego: szybkie impulsy 0 / 3,15 V, jeden kanał.'), 'AUDIO_EN': ('AUDIO ENable', 'Włączanie wzmacniacza głośniczka.'),
    **{f'AUDIO_F{i}': (f'AUDIO after Filter stage {i}', f'Dźwięk za {i}. stopniem filtra.') for i in (1, 2, 3)},
    'AMP_IN_AC': ('AMPlifier INput, AC coupled', 'Między C904 a R904: dźwięk bez stałego napięcia.'), 'AMP_IN_N': ('AMPlifier INput, Negative', 'Wejście IN− wzmacniacza.'),
    'AMP_REF': ('AMPlifier REFerence', 'Między C905 a R905: drugie wejście odniesione do masy.'), 'AMP_IN_P': ('AMPlifier INput, Positive', 'Wejście IN+ wzmacniacza.'),
    'VDD_AMP': ('Voltage Drain Drain, AMPlifier', 'Zasilanie wzmacniacza za R907, z zapasem ładunku C906.'),
    'AMP_OUT_P': ('AMPlifier OUTput, Positive', 'Wyjście VO+ przed koralikiem FB901.'), 'AMP_OUT_N': ('AMPlifier OUTput, Negative', 'Wyjście VO− przed koralikiem FB902.'),
    'SPK_P': ('SPeaKer, Positive', 'Głośniczek, styk 1 złącza J901.'), 'SPK_N': ('SPeaKer, Negative', 'Głośniczek, styk 2 złącza J901; nie jest masą.'),
    'DBG_TX': ('DeBuG Transmit', 'Pole testowe — komunikaty z programu.'), 'DBG_RX': ('DeBuG Receive', 'Pole testowe — polecenia do programu.'),
    'VDD1V2': ('Voltage Drain Drain 1.2 V', 'Zasilanie rdzenia BT818Q z jego własnego stabilizatora.'),
    'FLASH_RST_N': ('FLASH ReSeT, Negated', 'Reset pamięci obrazów, osobno od układu graficznego.'),
    'FLASH_CS_N': ('FLASH Chip Select, Negated', 'Wybór pamięci obrazów.'), 'FLASH_SCK': ('FLASH Serial ClocK', 'Zegar pamięci obrazów, 72 MHz.'),
    **{f'FLASH_IO{i}': (f'FLASH Input/Output {i}', 'Dane między BT818Q a pamięcią obrazów.') for i in range(4)},
    'XTAL_IN': ('crysTAL INput', 'Kwarc 12 MHz układu graficznego.'), 'XTAL_OUT': ('crysTAL OUTput', 'Kwarc 12 MHz układu graficznego.'),
    'XTAL_DRV': ('crysTAL DRiVe', 'Kwarc 12 MHz za rezystorem R304.'),
    # grupy R i B zamienione na płytce, prostuje je REG_SWIZZLE = 2 (arkusz H4)
    **{f'LCD_{k}{i}': (f'LCD {e} bit {i}', f'Pin {k}{i} układu graficznego: niesie kolor {p}, bit {i} (arkusz H4).') for k, e, p in (('R', 'Red', 'niebieski'), ('G', 'Green', 'zielony'), ('B', 'Blue', 'czerwony')) for i in range(8)},
    **{f'PNL_DB{i}': (f'PaNeL Data Bit {i}', f'Obraz za rezystorem 47 Ω, przy panelu: kolor {("niebieski", "zielony", "czerwony")[i // 8]}, bit {i % 8}.') for i in range(24)},
    'PNL_PCLK': ('PaNeL Pixel CLocK', 'Zegar punktów obrazu za rezystorem 47 Ω, przy panelu.'), 'PNL_DE': ('PaNeL Data Enable', 'Znacznik ważnych punktów za rezystorem 47 Ω.'),
    'PNL_HSYNC': ('PaNeL Horizontal SYNChronisation', 'Początek linii za rezystorem 47 Ω.'), 'PNL_VSYNC': ('PaNeL Vertical SYNChronisation', 'Początek obrazu za rezystorem 47 Ω.'),
    'BL_ANODE': ('BackLight ANODE', 'Podświetlenie panelu, plus diod (80 mA).'),
    'BL_SW': ('BackLight SWitch node', 'Węzeł klucza Q501: pierwsze uzwojenie L501 i C502.'), 'BL_SEC': ('BackLight SECondary', 'Drugie uzwojenie L501, C502 i dioda D501.'),
    'BL_VOUT': ('BackLight Voltage OUTput', 'Wyjście przetwornicy, przed rezystorami pomiaru prądu diod.'), 'BL_OVFB': ('BackLight OverVoltage FeedBack', 'Dzielnik ochrony przed przepięciem, próg 1,25 V.'),
    'BL_DRV': ('BackLight gate DRiVe', 'Wyjście sterownika bramki, przed R506.'), 'BL_GATE': ('BackLight GATE', 'Bramka klucza Q501.'), 'BL_CS': ('BackLight Current Sense', 'Pomiar prądu klucza na R501.'),
    'BL_IVCC': ('BackLight Internal VCC', 'Wewnętrzne 5 V sterownika podświetlenia.'), 'BL_POL': ('BackLight POLarisation', 'Między D502 i R509: napięcie na start dla wejść pomiarowych.'),
    'BL_COMP': ('BackLight COMPensation', 'Regulacja prądu diod.'), 'BL_COMP_RC': ('BackLight COMPensation, RC node', 'Między R505 i C505.'), 'BL_FREQ': ('BackLight FREQuency', 'Rezystor taktu 400 kHz.'),
    'BL_SET': ('BackLight SET', 'Napięcie jasności po filtrze, 0–2,6 V.'), 'BL_ST': ('BackLight STatus', 'Wyjście usterki sterownika, 0–5 V, przed dzielnikiem.'),
    'LCD_PCLK': ('LCD Pixel CLocK', 'Zegar punktów obrazu, 12 MHz.'), 'LCD_DE': ('LCD Data Enable', 'Znacznik ważnych punktów obrazu.'),
    'LCD_HSYNC': ('LCD Horizontal SYNChronisation', 'Początek linii obrazu.'), 'LCD_VSYNC': ('LCD Vertical SYNChronisation', 'Początek obrazu.'),
}
# Nazwy budowane wzorem
WZORY = [
    (r'^(CAP|EXC)_V_SENSE_D(\d)$', lambda m: (f'{m.group(1)} Voltage SENSE, Divider node {m.group(2)}', 'Węzeł łańcucha rezystorów WN dzielnika pomiarowego.')),
    (r'^P(\d)_(DEN|DSEL|GND|IN0|IN1|IS|ISN)$', lambda m: (f'PROFET {m.group(1)}, ' + {'DEN': 'Diagnosis ENable', 'DSEL': 'Diagnosis SELect',
        'GND': 'GrouND of IC', 'IN0': 'INput channel 0', 'IN1': 'INput channel 1', 'IS': 'current Sense output', 'ISN': 'current Sense measuring Node'}[m.group(2)], '')),
    (r'^PROFET(\d)_(DEN|IS)$', lambda m: (f'PROFET {m.group(1)} ' + {'DEN': 'Diagnosis ENable', 'IS': 'current Sense'}[m.group(2)], '')),
    (r'^OUT(\d)$', lambda m: (f'OUTput {m.group(1)}', '')),
    (r'^KILL([12])_([ADG])$', lambda m: (f'KILL{m.group(1)} LED ' + {'A': 'Anode', 'D': 'buffer Drain', 'G': 'buffer Gate'}[m.group(2)], '')),
    (r'^LED_(3V3|5V|VSEN|USB|ERR|IGN|RUN)_A$', lambda m: (f'LED {m.group(1)}, Anode', '')),
    (r'^LED_HV_(\d)$', lambda m: (f'LED HV chain, node {m.group(1)}', 'Węzeł łańcucha 4 × 390 kΩ diody HV.')),
    (r'^LED_HV_A$', lambda m: ('LED HV, Anode', '')),
]


def rozwin(s):
    if s in ROZW:
        return ROZW[s]
    for wz, f in WZORY:
        m = re.match(wz, s)
        if m:
            return f(m)
    return None


def pierwsze_zdanie(t):
    t = t.strip()
    m = re.match(r'(.+?[.;])(\s|$)', t)
    t = m.group(1) if m and len(m.group(1)) >= 25 else t
    return t if len(t) <= 220 else t[:217].rstrip() + '…'


def zbierz(zestaw='ARKUSZE'):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import generuj
    d = {}
    for mod in getattr(generuj, zestaw):
        a = mod.rysuj()
        for (r, p), s in a.piny.items():
            d.setdefault(s, {'ark': set(), 'opis': []})['ark'].add(a.nr)
        for s, t in a.uzas_siec.items():
            if s in d and t and not t.startswith('⚠'):
                d[s]['opis'].append(t)
        plt.close('all')
    return d


def tabela_sieci(zestaw, slownik, rozwin, znacznik):
    """Tabela sieci jednego zestawu arkuszy między znacznikami w SKROTY.md; 1 = brak albo nadmiar rozwinięć."""
    d = zbierz(zestaw)
    brak = [s for s in sorted(d) if rozwin(s) is None]
    if brak:
        print('Brak rozwinięcia dla sieci: ' + ', '.join(brak))
        return 1
    zbedne = sorted(set(slownik) - set(d))
    if zbedne:
        print('Rozwinięcia sieci, których nie ma w schemacie (usuń ze słownika): ' + ', '.join(zbedne))
        return 1
    w = []
    for s in sorted(d, key=lambda x: (x != 'GND', x)):
        r, z = rozwin(s)
        if not z:
            z = pierwsze_zdanie(d[s]['opis'][0]) if d[s]['opis'] else '—'
        w.append(f'| `{s}` | {r} | {z.replace("|", "/")} | {", ".join(sorted(d[s]["ark"], key=lambda n: [int(x) for x in n.lstrip("H").split(".")]))} |')
    sciezka = os.path.join(REPO, 'schemat', 'SKROTY.md')
    tekst = io.open(sciezka, encoding='utf-8').read()
    a = tekst.index(f'<!-- {znacznik}-START -->'); b = tekst.index(f'<!-- {znacznik}-KONIEC -->')
    tabela = (f'<!-- {znacznik}-START -->\n'
              f'Sieci w schemacie: **{len(d)}** (tabela generowana przez `scripts/skroty.py` z arkuszy; kolumna „Znaczenie” — '
              'opis z listy połączeń arkusza albo z rozwinięć w skrypcie).\n\n'
              '| Sieć | Rozwinięcie | Znaczenie | Arkusze |\n|---|---|---|---|\n' + '\n'.join(w) + '\n')
    tekst = tekst[:a] + tabela + tekst[b:]
    io.open(sciezka, 'w', encoding='utf-8').write(tekst)
    print(f'schemat/SKROTY.md, {znacznik}: {len(d)} sieci')
    return 0


def main():
    return max(tabela_sieci('ARKUSZE', ROZW, rozwin, 'SIECI'), tabela_sieci('ARKUSZE_HMI', ROZW_HMI, ROZW_HMI.get, 'SIECI-HMI'))


if __name__ == '__main__':
    sys.exit(main())
