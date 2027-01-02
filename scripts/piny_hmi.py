#!/usr/bin/env python3
"""Przydzial pinow procesora HMI STM32G474VET3 (LQFP100) - O-082, produkt.md H.2 (decyzja Pawla 1.01.2027).

Numery pinow: schemat/dane/stm32g474vet_io.csv (baza ST STM32_open_pin_data). Funkcje: schemat/dane/stm32g474ret_io.csv
(ST DS12288 Rev 6 tab. 12) - funkcja nalezy do portu i nie zalezy od obudowy; uzyte sa tylko porty z tej tabeli, bez HRTIM.
Sprawdza: kazda funkcja istnieje na tym porcie w karcie,
zaden pin nie jest uzyty dwa razy, piny z ograniczeniami sa wolne albo uzyte zgodnie z ograniczeniem, rezerwa >= 20 %.
Kod wyjscia 1 przy bledzie.
"""
import os, sys

DANE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'schemat', 'dane')
FUNKCJE, numer = {}, {}
for w in open(os.path.join(DANE, 'stm32g474ret_io.csv'), encoding='utf-8'):
    if not w.startswith('#'):
        _, nazwa, f = w.rstrip('\n').split(';')
        FUNKCJE[nazwa.split('-')[0]] = set(f.split())
for w in open(os.path.join(DANE, 'stm32g474vet_io.csv'), encoding='utf-8'):
    if w[0] == 'P':
        nazwa, nr = w.split(';')[:2]
        numer[nazwa.split('-')[0]] = int(nr)

# porty spoza obudowy LQFP64 (ST DS12288 Rev 6 tab. 12: PD0 - pin 82, PE15 - pin 46)
for _p, _f in (('PD0', 'FDCAN1_RX'), ('PE15', 'USART3_RX')):
    FUNKCJE.setdefault(_p, set()).add(_f)

# (siec, pin, funkcja z karty albo GPIO, opis)
PRZYDZIAL = [
    ('HSE_IN', 'PF0', 'OSC_IN', 'kwarc - dokladnosc zegara CAN'),
    ('HSE_OUT', 'PF1', 'OSC_OUT', 'kwarc'),
    ('NRST', 'PG10', 'NRST', 'reset, zlacze programowania'),
    ('SWDIO', 'PA13', 'SWDIO-JTMS', 'programowanie'),
    ('SWCLK', 'PA14', 'SWCLK-JTCK', 'programowanie'),
    ('SWO', 'PB3', 'JTDO-TRACESWO', 'podglad pracy programu, pole testowe'),
    ('BOOT0', 'PB8', 'GPIO', 'rezystor do masy - start z pamieci programu'),
    ('EVE_CS_N', 'PA2', 'QUADSPI1_BK1_NCS', 'Quad-SPI do BT818Q, 80 / 4 = 20 MHz'),
    ('EVE_SCK', 'PA3', 'QUADSPI1_CLK', 'jw.'),
    ('EVE_IO0', 'PB1', 'QUADSPI1_BK1_IO0', 'jw.'),
    ('EVE_IO1', 'PB0', 'QUADSPI1_BK1_IO1', 'jw.'),
    ('EVE_IO2', 'PA7', 'QUADSPI1_BK1_IO2', 'jw.'),
    ('EVE_IO3', 'PA6', 'QUADSPI1_BK1_IO3', 'jw.'),
    ('EVE_PD_N', 'PA4', 'GPIO', 'reset i uspienie BT818Q'),
    ('FLASH_RST_N', 'PE2', 'GPIO', 'reset pamieci obrazow, osobno od BT818Q (decyzja Pawla 31.12.2026)'),
    ('EVE_INT_N', 'PA5', 'GPIO', 'przerwanie z BT818Q'),
    ('LCD_CS_N', 'PD9', 'GPIO', 'ustawianie sterownika ILI9488 przy starcie'),
    ('LCD_SCK', 'PB13', 'SPI2_SCK', 'jw.'),
    ('LCD_SDO', 'PB14', 'SPI2_MISO', 'odczyt identyfikatora i stanu panelu'),
    ('LCD_SDI', 'PB15', 'SPI2_MOSI', 'jw.'),
    ('LCD_DCX', 'PD8', 'GPIO', 'polecenie / dana'),
    ('LCD_RESET_N', 'PB12', 'GPIO', 'reset panelu, niski od wlaczenia zasilania'),
    ('CAN_RXD', 'PD0', 'FDCAN1_RX', 'TJA1043'),
    ('CAN_TXD', 'PB9', 'FDCAN1_TX', 'TJA1043'),
    ('CAN_STB_N', 'PE1', 'GPIO', 'TJA1043'),
    ('CAN_EN', 'PD5', 'GPIO', 'TJA1043'),
    ('CAN_ERR_N', 'PE0', 'GPIO', 'TJA1043'),
    ('KEY_NODE', 'PC0', 'ADC12_IN6', 'drabinka przyciskow'),
    ('VBAT_SENSE', 'PC2', 'ADC12_IN8', 'napiecie z ECU, takze odniesienie dla drabinki przyciskow'),
    ('V5_SENSE', 'PA9', 'ADC5_IN2', 'szyna 5 V; pin znosi 5 V, gdy peknie dolny rezystor dzielnika (PC3 tylko 4 V)'),
    ('TEMP_PANEL', 'PB2', 'ADC2_IN12', 'termistor NTC przy ekranie'),
    ('BL_PWM', 'PC6', 'TIM3_CH1', 'jasnosc: przez filtr RC na SET sterownika TLD5097EP; niski = zgaszone (EN wlacza INH, prog 3,0 V za wysoki dla 3,15 V)'),
    ('BL_FAULT_N', 'PD10', 'GPIO', 'ST sterownika: przerwa albo przepiecie; wyjscie 5 V - przez dzielnik'),
    ('KEY_LED_PWM', 'PC7', 'TIM8_CH2', 'podswietlenie przyciskow 200 Hz (TIM3 pracuje 20 kHz dla ekranu)'),
    ('AUDIO_EN', 'PE11', 'GPIO', 'wlaczanie wzmacniacza glosniczka (arkusz H9)'),
    ('I2C_SCL', 'PA15', 'I2C1_SCL', 'czujnik swiatla'),
    ('I2C_SDA', 'PB7', 'I2C1_SDA', 'jw.'),
    ('LED_RUN', 'PC11', 'GPIO', 'dioda serwisowa RUN: program dziala'),
    ('LED_GFX', 'PD2', 'GPIO', 'dioda serwisowa GFX: uklad graficzny i panel odpowiedzialy'),
    ('LED_CAN', 'PD6', 'GPIO', 'dioda serwisowa CAN: przychodza dane z ECU'),
    ('LED_ERR', 'PB5', 'GPIO', 'dioda serwisowa ERR: aktywna usterka HMI'),
    ('DBG_TX', 'PB10', 'USART3_TX', 'pole testowe'),
    ('DBG_RX', 'PE15', 'USART3_RX', 'pole testowe'),
]
DOZWOLONE = {('I2C_SCL', 'PA15'): 'podciagniecie JTDI po starcie (25-55 kohm do 3,15 V) dziala w te sama strone co rezystor R709 2,2-4,7 kohm szyny I2C; programowanie i podglad ida przez SWD'}
OGRANICZENIA = {
    'PB4': 'po starcie JTRST z podciagnieciem i opornik UCPD 5,1 kohm do masy',
    'PB6': 'opornik UCPD 5,1 kohm do masy po starcie',
    'PA15': 'po starcie JTDI z podciagnieciem',
    'PC13': 'wyjscie najwyzej 3 mA', 'PC14': 'wyjscie najwyzej 3 mA', 'PC15': 'wyjscie najwyzej 3 mA',
}
bledy, zajete = [], {}
if len(numer) != 86 or len(set(numer.values())) != 86:
    bledy.append(f'tabela pinow LQFP100 ma {len(numer)} pinow I/O zamiast 86')
print('Procesor HMI STM32G474VET3, LQFP100')
for siec, pin, fun, opis in PRZYDZIAL:
    nr = numer.get(pin)
    if nr is None:
        bledy.append(f'{siec}: {pin} nie ma w LQFP100'); continue
    if pin in zajete:
        bledy.append(f'{siec}: {pin} zajety przez {zajete[pin]}')
    zajete[pin] = siec
    if fun.startswith('HRTIM') or fun != 'GPIO' and fun not in FUNKCJE.get(pin, ()):
        bledy.append(f'{siec}: {pin} nie ma funkcji {fun}')
    if pin in OGRANICZENIA and (siec, pin) not in DOZWOLONE:
        bledy.append(f'{siec}: {pin} - {OGRANICZENIA[pin]}')
    print(f'  {nr:3d}  {pin:5s} {siec:13s} {fun:18s} {opis}')
wolne = [p for p in sorted(numer, key=numer.get) if p not in zajete]
rez = 100 * len(wolne) / len(numer)
print(f'\nUzyte {len(zajete)} z {len(numer)} pinow, wolne {len(wolne)} ({rez:.0f} %): ' + ', '.join(f'{p} ({numer[p]})' for p in wolne))
for p in wolne:
    if p in OGRANICZENIA:
        print(f'  {p}: {OGRANICZENIA[p]}')
if rez < 20:
    bledy.append(f'rezerwa {rez:.0f} % < 20 %')
print('BLAD:\n  ' + '\n  '.join(bledy) if bledy else 'OK - przydzial zgodny z karta, bez powtorzen')
sys.exit(1 if bledy else 0)
