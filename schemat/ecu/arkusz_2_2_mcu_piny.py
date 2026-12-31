"""Arkusz 2.2 — Procesor STM32G483VET6 [A] / STM32G474VET3 [B/C]: przydział pinów I/O (etykiety sieci do arkuszy funkcji).

Druga część układu U2101 (część systemowa — arkusz 2.1). Przydział z produkt.md 3.1 (scripts/piny_mcu.py,
dane ST STM32_open_pin_data); numery pinów — schemat/dane/stm32g474vet_io.csv. Nazwy sieci wprowadzone
tutaj obowiązują na arkuszach docelowych; arkusz docelowy podany przy etykiecie. Kontrola sprawdza, że każdy
pin I/O jest na dokładnie jednym arkuszu (2.1 albo 2.2), a port zgadza się z danymi ST.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
from arkusz import Arkusz

NR, TYTUL = '2.2', 'Procesor — przydział pinów I/O'
REW, DATA = 'N', '2026-12-31'
STATUS = 'DO PRZEGLĄDU — tylko opis procesora'

# pin -> (port, sieć, arkusz docelowy, opis z produkt.md 3.1). Sieć None = wolny (NC).
PINY = {
    # --- port A ---
    '20': ('PA0', 'PROFET3_DEN', '5.1', 'PROFET 3 — DEN'),
    '21': ('PA1', 'PROFET_HIBEAM', '5.1', 'PROFET — światła drogowe (rew. L)'),
    '22': ('PA2', 'LAMP_PWM', '5.3', 'PWM jasności lampy LED (TIM5_CH3)'),
    '25': ('PA3', 'LAMP_FB', '5.3', 'odczyt linii PWM lampy (ADC1_IN4)'),
    '26': ('PA4', 'TPS_IN', '4.2 [B/C]', 'TPS (ADC2_IN17)'),
    '27': ('PA5', 'MEM_SCK', '7.1', 'pamięć S25FL128L SPI1_SCK'),
    '28': ('PA6', 'MEM_MISO', '7.1', 'pamięć S25FL128L SPI1_MISO'),
    '29': ('PA7', 'MEM_MOSI', '7.1', 'pamięć S25FL128L SPI1_MOSI'),
    '69': ('PA8', 'INJ2_IN', '5.5 [B/C]', 'TLE9104 IN2 — wtryskiwacz 2 (HRTIM1_CHA1)'),
    '70': ('PA9', 'LED_RUN', '9.1', 'dioda serwisowa STAN, aktywna stanem wysokim (rew. B)'),
    '71': ('PA10', 'PROFET4_DEN', '5.1', 'PROFET 4 — DEN'),
    '72': ('PA11', 'USB_DM', '6.2', 'USB D−'),
    '73': ('PA12', 'USB_DP', '6.2', 'USB D+'),
    '78': ('PA15', 'LED_ERR', '9.1', 'dioda serwisowa BŁĄD, aktywna stanem niskim — po resecie JTDI z podciągnięciem = zgaszona (rew. B)'),
    # --- port B ---
    '32': ('PB0', 'PROFET_DSEL', '5.1', 'PROFET — DSEL wspólny'),
    '33': ('PB1', 'HMI_PWR_OFF', '5.4', 'odłączenie zasilania HMI (ECU-PWR-011)'),
    '34': ('PB2', 'VARIANT_CODE', '4.4', 'kod wariantu A/B/C (ADC2_IN12)'),
    '91': ('PB4', 'EXC_CHG_EN', '3.1 · 3.4', 'A: zezwolenie ładowania kondensatora CDI, niski = zwarcie uzwojenia; B/C: zezwolenie silnego wyłączenia (iskry) TCI'),
    '92': ('PB5', 'CRANK_SIG2', '4.1', 'sygnał wału — kanał 2 MAX9926, płat krawędzi spływu (A: TIM3_CH2, B/C: HRTIM1_EEV6)'),
    '93': ('PB6', 'PROFET2_DEN', '5.1', 'PROFET 2 — DEN'),
    '94': ('PB7', 'IGN_FIRE_CAP', '3.2 · 3.4', 'przechwycenie rzeczywistego wyzwolenia (A: TIM3_CH4, B/C: HRTIM1_EEV3); B/C: rzeczywiste sterowanie bramki TCI'),
    '96': ('PB9', 'PROFET_LOWBEAM', '5.1', 'PROFET — światła mijania (rew. L)'),
    '47': ('PB10', 'LED_IGN', '9.1', 'dioda serwisowa ZAPŁON, aktywna stanem wysokim (rew. B)'),
    '50': ('PB11', 'PROFET1_DEN', '5.1', 'PROFET 1 — DEN'),
    '51': ('PB12', 'PROFET4_IS', '5.1', 'PROFET 4 — prąd IS (ADC1_IN11)'),
    '52': ('PB13', 'IBAT_SENSE', '4.2', 'prąd akumulatora — rezerwa (ADC3_IN5)'),
    '53': ('PB14', 'SPI2_MISO', '7.1 · 5.5', 'SPI2_MISO: AIS2IH, KP464, TLE9104'),
    '54': ('PB15', 'SPI2_MOSI', '7.1 · 5.5', 'SPI2_MOSI'),
    # --- port C ---
    '15': ('PC0', 'CAP_V_SENSE', '3.3 · 3.5', 'A: napięcie kondensatora zapłonowego; B/C: prąd cewki (ADC1_IN6)'),
    '16': ('PC1', 'CLT_NTC', '4.2', 'temperatura cieczy (ADC1_IN7)'),
    '17': ('PC2', 'VSOUT1_SENSE', '4.4', 'VSOUT1 (ADC1_IN8)'),
    '18': ('PC3', 'PROFET_AUX1', '5.1', 'PROFET — aux 1'),
    '30': ('PC4', 'EXC_V_SENSE', '3.3', 'napięcie uzwojenia wzbudzającego (ADC2_IN5)'),
    '31': ('PC5', 'PROFET_AUX2', '5.1', 'PROFET — aux 2'),
    '65': ('PC6', 'CRANK_SIG', '4.1', 'sygnał wału — kanał 1 MAX9926 (płat krawędzi natarcia) albo Hall (A: TIM3_CH1, B/C: HRTIM1_EEV10)'),
    '66': ('PC7', 'INJ1_IN', '5.5 [B/C]', 'TLE9104 IN1 — wtryskiwacz 1 (HRTIM1_CHF2)'),
    '67': ('PC8', 'IGN_GATE_CMD', '3.2 · 3.4', 'A: impuls bramki przez bramkę AND; B/C: ładowanie cewki TCI (A: TIM3_CH3, B/C: HRTIM1_CHE1)'),
    '68': ('PC9', 'CAN_ERR_N', '6.1', 'TJA1043 ERR_N (podciąganie wewn.)'),
    '79': ('PC10', 'PMIC_SCLK', '1.2', 'SPI3_SCK'),
    '80': ('PC11', 'PMIC_SDO', '1.2', 'SPI3_MISO'),
    '81': ('PC12', 'PMIC_SDI', '1.2', 'SPI3_MOSI'),
    '7': ('PC13', 'USB_DET', '6.2', 'obecność kabla USB — V1OK izolatora ISOUSB211-Q1, wejście wolnozmienne (errata LSE: zbocze tylko przy włożeniu/wyjęciu kabla i starcie ECU)'),
    # --- port D ---
    '82': ('PD0', 'CAN_RXD', '6.1', 'FDCAN1_RX'),
    '83': ('PD1', 'CAN_TXD', '6.1', 'FDCAN1_TX'),
    '84': ('PD2', 'TLE9104_CS', '5.5 [B/C]', 'CS TLE9104'),
    '85': ('PD3', 'CAN_STB_N', '6.1', 'TJA1043 STB_N'),
    '86': ('PD4', 'CAM_SIG', '4.3', 'faza wałka — rezerwa 4T (TIM2_CH2)'),
    '87': ('PD5', 'MEM_CS', '7.1', 'CS pamięci S25FL128L'),
    '88': ('PD6', 'PMIC_NCS', '1.2', 'CS PMIC'),
    '89': ('PD7', 'ACC_CS', '7.1', 'CS AIS2IH'),
    '55': ('PD8', 'GEAR_POS', '4.2', 'pozycja biegu MLX90316 (ADC4_IN12)'),
    '56': ('PD9', 'PMIC_DIAG', '1.2', 'DIAG_OUT PMIC (ADC4_IN13)'),
    '57': ('PD10', 'STARTER_CMD', '5.2', 'PROFET przekaźnika rozrusznika (× komparator × ENDRV)'),
    '58': ('PD11', 'TLE9104_EN_REQ', '5.2 [B/C]', 'TLE9104 EN — żądanie MCU (bramka 3 U5201)'),
    '59': ('PD12', 'PROFET_FAN', '5.1', 'PROFET — wentylator (rew. L)'),
    '60': ('PD13', 'PROFET2_IS', '5.1', 'PROFET 2 — prąd IS (ADC3_IN10)'),
    '61': ('PD14', 'VDD5_SENSE', '4.4', 'szyna VDD5 (ADC3_IN11)'),
    '62': ('PD15', 'KILL_CMP_FB', '3.2', 'odczyt zwrotny komparatora kill'),
    # --- port E ---
    '97': ('PE0', 'ACC_INT', '7.1', 'AIS2IH — przerwanie'),
    '98': ('PE1', 'WHEEL_SPD', '4.3', 'prędkość koła (TIM17_CH1)'),
    '1': ('PE2', 'CAN_EN', '6.1', 'TJA1043 EN'),
    '2': ('PE3', 'START_IN', '4.3', 'przycisk START (z WAKE_SW przez 4.3)'),
    '3': ('PE4', 'PMIC_WDI', '1.2', 'ERROR/WDI PMIC'),
    '4': ('PE5', 'ENDRV', '1.2 · 3.2 · 5.2', 'odczyt zwrotny ENDRV'),
    '5': ('PE6', 'THRESH_FB', '3.2', 'odczyt zwrotny ścieżki 1 kill (TLV1822-Q1)'),
    '38': ('PE7', 'KILL_LADDER', '4.3', 'drabinka kill switcha (ADC3_IN4)'),
    '39': ('PE8', 'PRESS_IN', '4.2 [B/C]', 'czujnik ciśnienia — rezerwa (ADC3_IN6)'),
    '40': ('PE9', 'NTC_CDI', '4.4', 'NTC przy bloku CDI (ADC3_IN2)'),
    '41': ('PE10', 'PROFET_PUMP', '5.2 [B/C]', 'PROFET — pompa: bramka × ENDRV na 5.2 → PUMP_IN → U5103 (rew. G)'),
    '42': ('PE11', 'NTC_PWR', '4.4', 'NTC w sekcji mocy (ADC3_IN15)'),
    '43': ('PE12', 'IAT_NTC', '4.2', 'temperatura powietrza (ADC3_IN16)'),
    '44': ('PE13', 'PROFET1_IS', '5.1', 'PROFET 1 — prąd IS (ADC3_IN3)'),
    '45': ('PE14', 'PROFET3_IS', '5.1', 'PROFET 3 — prąd IS (ADC4_IN1)'),
    '46': ('PE15', 'VBAT_SENSE', '4.4', 'napięcie akumulatora (ADC4_IN2)'),
    # --- port F ---
    '19': ('PF2', 'KP464_CS', '7.1', 'CS KP464 (montowany od MVP-A)'),
    '10': ('PF9', 'PROFET_POSLIGHT', '5.1', 'PROFET — światła postojowe (rew. L)'),
    '11': ('PF10', 'SPI2_SCK', '7.1 · 5.5', 'SPI2_SCK'),
}

BLOK_1 = (['20', '21', '22', '25', '26', '27', '28', '29', '69', '70', '71', '72', '73', '78',
           '32', '33', '34', '91', '92', '93', '94'],
          ['96', '47', '50', '51', '52', '53', '54',
           '15', '16', '17', '18', '30', '31', '65', '66', '67', '68', '79', '80', '81', '7'])
BLOK_2 = (['82', '83', '84', '85', '86', '87', '88', '89', '55', '56', '57', '58', '59', '60', '61', '62', '19'],
          ['97', '98', '1', '2', '3', '4', '5', '38', '39', '40', '41', '42', '43', '44', '45', '46', '10', '11'])


def rysuj():
    a = Arkusz(NR, TYTUL, REW, DATA, STATUS)
    a.kontynuacje = {'U2101': '2.1'}
    a.element('U2101', 'STM32G4 (część I/O)', 'STM32G483VET6 [A] / STM32G474VET3 [B/C] — część systemowa na arkuszu 2.1', 'LQFP-100',
              'produkt.md 3.1 (przydział, scripts/piny_mcu.py); numery: schemat/dane/stm32g474vet_io.csv (ST STM32_open_pin_data)')
    for (lewa, prawa), xy, nazwa in [(BLOK_1, (16, 2.5), 'porty A, B, C'), (BLOK_2, (57, 2.5), 'porty D, E, F')]:
        piny = [(n, PINY[n][0], 'L') for n in lewa] + [(n, PINY[n][0], 'R') for n in prawa]
        P = a.ic('U2101', nazwa, xy, (9, 33), piny, odstep={'L': 1.5, 'R': 1.5, 'T': 2, 'B': 2})
        for n in lewa + prawa:
            port, siec, cel, opis = PINY[n]
            strona = 'L' if n in lewa else 'R'
            if siec is None:
                a.nc('U2101', n, P[n], 'wolny', strona='left' if strona == 'L' else 'right')
                a.uzasadnij('U2101', n, f'{port}: {opis} (produkt.md 3.1). Bez połączenia.')
                continue
            x, yy = P[n]
            xe = x - 1.5 if strona == 'L' else x + 1.5
            a.pin('U2101', n, siec, P[n]); a.kreska([P[n], (xe, yy)], siec)
            a.zewnetrzna((xe, yy), siec, cel, 'left' if strona == 'L' else 'right')
            a.uzasadnij('U2101', n, f'{port}: {opis}.')
    # ic() dla drugiego bloku nadpisuje słownik pinów — zapis obu bloków
    a.ic_piny['U2101'] = set(PINY)
    a.ic_nazwy['U2101'] = {n: PINY[n][0] for n in PINY}

    a.uwagi += [
        'Nazwy sieci z tego arkusza obowiązują na arkuszach docelowych (podanych przy etykiecie); zmiana nazwy wymaga zmiany na obu arkuszach.',
        'Rew. H (12.12.2026, decyzja Pawła): PC13 = USB_DET (V1OK izolatora USB, arkusz 6.2) — wejście, zbocze tylko przy włożeniu/wyjęciu kabla i starcie ECU, więc errata LSE (ES0430 rev. 9 pkt 2.2.9, wcześniej cytowana jako 2.2.8: zbocza na PC13 gubią kilka taktów LSE) daje < 1 ms błędu zegara na dobę (scripts/usb.py p. 5); brak wolnych pinów. PB4 = NJTRST z podciągnięciem po resecie, debug tylko SWD (errata 2.2.1). Rew. C (3.12.2026): PB4 zwolniony — podciągnięcie kontaktronu stałe z VSOUT1. Rew. B (2.12.2026): PA9, PA15, PB10 — diody serwisowe (ECU-DIA-006, produkt.md 3.5); PB5 — CRANK_SIG2 (kanał 2 MAX9926, decyzja Pawła 2.12.2026); PROFET_LOWBEAM z PB5 na PA1.',
        'PA9 = UCPD1_DBCC1, PA10 = UCPD1_DBCC2: stan wysoki w resecie włącza wewnętrzne 5,1 kΩ do masy na PB6 (PROFET2_DEN) i PB4 (EXC_CHG_EN — niski zwiera uzwojenie, kierunek bezpieczny) — uwaga w karcie DS12288. PA9 z rezystorem do masy R9116 100 kΩ (arkusz 9.1); firmware ustawia UCPD1_DBDIS jako pierwszą czynność (firmware.md A.4).',
        'Etykiety „sieć → PX (n)” na innych arkuszach kontrola porównuje z tym arkuszem (kontrola 9). Rew. J (20.12.2026): tylko uwagi — arkusze 8.1 i 9.1 narysowane, opis PB4.',
        'Rew. L (26.12.2026): zamienione PD12 ↔ PF9 i PA1 ↔ PB9 (zwykłe wyjścia) — skutek poprawki pinów OUT0 / OUT1 układów BTS7008-2EPA na arkuszu 5.1; decyzja Pawła 26.12.2026.',
        '[B/C] — sygnał wariantów B/C; w wariancie A pin pozostaje skonfigurowany jako wejście analogowe, obsadzenie elementów wg produkt.md 3.3.',
        'Część systemowa U2101 (zasilanie, zegary, reset, BOOT0, SWD, VBAT) — arkusz 2.1.',
    ]
    return a
