# trasy_runda.sh KATALOG stan|- ziarno [sekundy_wypychania=90] [sekundy_skracania=240] — prowadzenie tras do kompletu, potem skracanie (bash, z katalogu narzedzia)
# W KATALOGU: we (wejście z trasy_wejscie.py), dane.json i wyj.txt (stałe wyjścia S/V); stan: wynik poprzedniej rundy albo przeniesiony przez `trasy_stan.py przenies`; „-” = od zera.
# Wynik: r1..r4 (stany rund), braki1..4, a gdy nic nie brakuje: stan i trasy (do `trasy_stan.py scal`). F = python z numpy i scipy; TRASY = skompilowany trasy.cpp; WAT = liczba wątków.
# MASA = plik z polami GND, które muszą mieć własną przelotkę (lista z trasy_szycie.py). OBJSIECI: wejścia z wiązki, reset i pomiary mają krótszą granicę długości OBJMAX2 niż reszta (OBJMAX).
G=$1; s=$2; F=${F:-python}; T=${TRASY:-./trasy}; export OPCW=.6 OBJMAX=${OBJMAX:-2.9} OBJMAX2=${OBJMAX2:-1.9} CZESC=1 PRZELOTKA=.5 OTWOR=.2 HIST=4 HSZ=1 WZR=1.1 WAGA=1.1 PMAX=200 PRES=10 PRES2=800 VIA=150 POPRZEK=2 RMIN=.8
[ "$PLYTA" = HMI ] && export OBJSIECI=NRST,BL_CS,VBAT_SENSE,V5_SENSE,KEY_NODE,TEMP_PANEL,EVE_SCK,EVE_IO0,EVE_IO1,EVE_IO2,EVE_IO3,EVE_CS_N,FLASH_SCK,FLASH_IO0,FLASH_IO1,FLASH_IO2,FLASH_IO3,FLASH_CS_N,KEY_LADDER || export OBJSIECI=PMIC_NRES,WHEEL_SW,CAM_IN,ENDRV,VBAT_PROT,VSOUT1,CRANK_SIG,CRANK_SIG2,TPS_W,PRESS_W,CLT_IN,IAT_IN,IBAT_W,GEAR_IN,KILL_SW,START_SW,CAP_V_SENSE,EXC_V_SENSE,VDD6; [ -n "$MASA" ] && export MASAW="$(tr '\n' ' ' < "$MASA")"
[ "$s" = - ] || export START=$G/$s; ok=0
for i in 1 2 3 4; do
  WATKI=${WAT:-11} TDL=2 SKROT=.2 SRODEK=.65 DWAGI=.4 OKOLICA=.5 RMAX=3.5 DLUG=44 SZER=13 LOSP=.8 LIM2=${4:-90} ZAPIS=$G/r$i "$T" $G/we $G/w$i $((i+$3)) 0 0 > $G/log$i
  "$F" trasy_stan.py braki $G/we $G/r$i > $G/braki$i; tail -4 $G/braki$i; export START=$G/r$i; grep -q "brakuje 0" $G/braki$i && { ok=1; break; }
done
[ $ok = 1 ] || exit 1
WATKI=${WAT:-10} TEMP=0 TDL=1.5 PVIA=4 SKRACAJ=1 DWAGI=.2 OKOLICA=.3 RMAX=2 DLUG=30 SZER=8 LOSP=.5 LIM2=${5:-240} ZAPIS=$G/stan "$T" $G/we $G/trasy $3 0 3 | tail -1
