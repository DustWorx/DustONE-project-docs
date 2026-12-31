#!/usr/bin/env python3
"""Przydzial pinow procesora HMI STM32G474RET3 (LQFP64) - O-082, produkt.md H.2.

Sprawdza: kazda funkcja istnieje na tym pinie w karcie (schemat/dane/stm32g474ret_io.csv, ST DS12288 Rev 6 tab. 12),
zaden pin nie jest uzyty dwa razy, piny z ograniczeniami sa wolne albo uzyte zgodnie z ograniczeniem, rezerwa >= 20 %.
Kod wyjscia 1 przy bledzie.
"""
import os, sys

PLIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'schemat', 'dane', 'stm32g474ret_io.csv')
KARTA = {}
for w in open(PLIK, encoding='utf-8'):
    if not w.startswith('#'):
        nr, nazwa, f = w.rstrip('\n').split(';')
        KARTA[int(nr)] = (nazwa, set(f.split()))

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
    ('EVE_INT_N', 'PA5', 'GPIO', 'przerwanie z BT818Q'),
    ('LCD_CS_N', 'PB12', 'GPIO', 'ustawianie sterownika ILI9488 przy starcie'),
    ('LCD_SCK', 'PB13', 'SPI2_SCK', 'jw.'),
    ('LCD_SDO', 'PB14', 'SPI2_MISO', 'odczyt identyfikatora i stanu panelu'),
    ('LCD_SDI', 'PB15', 'SPI2_MOSI', 'jw.'),
    ('LCD_DCX', 'PB11', 'GPIO', 'polecenie / dana'),
    ('LCD_RESET_N', 'PB10', 'GPIO', 'reset panelu, niski od wlaczenia zasilania'),
    ('CAN_RXD', 'PA11', 'FDCAN1_RX', 'TJA1043'),
    ('CAN_TXD', 'PA12', 'FDCAN1_TX', 'TJA1043'),
    ('CAN_STB_N', 'PC10', 'GPIO', 'TJA1043'),
    ('CAN_EN', 'PC11', 'GPIO', 'TJA1043'),
    ('CAN_ERR_N', 'PC12', 'GPIO', 'TJA1043'),
    ('KEY_NODE', 'PC0', 'ADC12_IN6', 'drabinka przyciskow'),
    ('KEY_SUPPLY', 'PC1', 'ADC12_IN7', 'zasilanie drabinki - pomiar stosunkowy'),
    ('VBAT_SENSE', 'PC2', 'ADC12_IN8', 'napiecie z ECU'),
    ('V5_SENSE', 'PC3', 'ADC12_IN9', 'szyna 5 V'),
    ('BL_PWM', 'PC6', 'TIM3_CH1', 'jasnosc podswietlenia'),
    ('BL_EN', 'PA8', 'GPIO', 'wlaczenie przetwornicy podswietlenia'),
    ('BL_FAULT_N', 'PB5', 'GPIO', 'przerwa albo zwarcie podswietlenia'),
    ('KEY_LED_PWM', 'PC7', 'TIM3_CH2', 'podswietlenie przyciskow'),
    ('I2C_SCL', 'PC8', 'I2C3_SCL', 'czujniki temperatury i swiatla'),
    ('I2C_SDA', 'PC9', 'I2C3_SDA', 'jw.'),
    ('LED_STATUS', 'PD2', 'GPIO', 'dioda serwisowa'),
    ('DBG_TX', 'PA9', 'USART1_TX', 'pole testowe'),
    ('DBG_RX', 'PA10', 'USART1_RX', 'pole testowe'),
]
OGRANICZENIA = {
    'PB4': 'po starcie JTRST z podciagnieciem i opornik UCPD 5,1 kohm do masy',
    'PB6': 'opornik UCPD 5,1 kohm do masy po starcie',
    'PA15': 'po starcie JTDI z podciagnieciem',
    'PC13': 'wyjscie najwyzej 3 mA', 'PC14': 'wyjscie najwyzej 3 mA', 'PC15': 'wyjscie najwyzej 3 mA',
}
bledy, zajete = [], {}
numer = {n.split('-')[0]: k for k, (n, _) in KARTA.items() if n[0] == 'P'}
if sorted(KARTA) != list(range(1, 65)):
    bledy.append('tabela karty nie ma 64 pinow')
print('Procesor HMI STM32G474RET3, LQFP64')
for siec, pin, fun, opis in PRZYDZIAL:
    nr = numer.get(pin)
    if nr is None:
        bledy.append(f'{siec}: {pin} nie ma w LQFP64'); continue
    if pin in zajete:
        bledy.append(f'{siec}: {pin} zajety przez {zajete[pin]}')
    zajete[pin] = siec
    if fun != 'GPIO' and fun not in KARTA[nr][1]:
        bledy.append(f'{siec}: {pin} nie ma funkcji {fun}')
    if pin in OGRANICZENIA:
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
