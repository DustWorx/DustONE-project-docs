"""Ręczne ustawienie dużych elementów, strefy płytki i przywiązania elementów do pinów. Początek: lewy górny róg, mm; oś y w dół.
Układ 2 (23.12.2026, po uwagach Pawła do spodu): gorące układy w jednym pasie wzdłuż lewej krawędzi, spód pod pasem pusty (styk z płytą Al);
3 mm bez elementów wokół lutowanych pinów na spodzie; zabezpieczenia linii w pierwszym rzędzie za złączem, na górze; elementy na siatce 0,5 mm."""
from przypisanie import OCHRONA, GASZACE, pins
W,H=80.0,112.0
PAS=(1.0,16.4,21.5,94.0)     # pole styku z płytą Al (spód): bez elementów
JEZYK=(21.5,16.4,25.3,26.4)  # poszerzenie pola styku pod D3107 (31.12.2026)
POLE=[(PAS[0],PAS[1]),(JEZYK[2],PAS[1]),(JEZYK[2],JEZYK[3]),(PAS[2],JEZYK[3]),(PAS[2],PAS[3]),(PAS[0],PAS[3])]
XW,YW0,YW1=22.2,16.0,47.4    # strefa WN: pas x<XW do y=60,2 oraz obszar kondensatorów do YW1
YP=60.2                      # koniec części WN w pasie
STALE={
 'J8101':(40,H-9.5,0,'F'),'J3101':(24.4,7.75,180,'F'),'J6201':(64.5,5.58,180,'F'),
 # strefa WN: pady EXC_HOT i CAP_HV przy lewej krawędzi, bramki i masa zapłonu do środka
 'Q3103':(10.15,22.2,90,'F'),'Q3102':(8.2,33.9,180,'F'),'D3102':(6.6,43.95,180,'F'),'D3101':(15.5,43.9,90,'F'),'Q3101':(8.2,54.0,180,'F'),
 'C3101':(40.8,23.0,0,'F'),'C3102':(40.8,36.6,0,'F'),'Q3501':(44.0,23.0,0,'F'),'R3501':(40.8,36.6,0,'F'),
 'D3107':(23.4,20.85,90,'F'),'D3104':(24.95,32.3,90,'F'),'D3103':(24.95,40,90,'F'),'R3102':(19.55,50.5,90,'F'),'C3103':(23.65,29.1,90,'B'),'R3103':(28.4,32.17,180,'B'),'NT3101':(24.6,57.4,270,'F'),
 # pas ciepła, część niskonapięciowa: PMIC, TLE9104 [B/C], 4 × PROFET
 'U1201':(17.0,68.0,0,'F'),'U5501':(6.0,68.0,180,'F'),'U5103':(5.7,85.35,0,'F'),'U5104':(15.6,85.35,0,'F'),
 'C5112':(5.0,88.85,180,'F'),'C5132':(8.0,88.85,0,'F'),'RT4402':(15.5,88.85,180,'F'),'C1203':(15.5,61.2,0,'F'),
 'C5501':(5.5,75.0,180,'F'),'C5502':(2.5,75.0,180,'F'),'U5101':(5.7,92.4,0,'F'),'U5102':(15.6,92.4,0,'F'),
 # przetwornica: pętla U1201.28 – D1201 – L1201 – C1209…C1212, zbiornik wejściowy C1102…C1105
 'L1201':(27.4,67.3,0,'F'),'D1201':(26.4,61.8,0,'F'),'C1209':(34.0,64.6,90,'F'),'C1210':(34.0,69.4,90,'F'),'C1211':(37.4,64.6,90,'F'),'C1212':(37.4,69.4,90,'F'),
 'C1102':(24.2,74.0,90,'F'),'C1103':(27.6,74.0,90,'F'),'C1104':(31.0,74.0,90,'F'),'C1105':(34.4,74.0,90,'F'),
 'U6202':(66.0,18.2,270,'F'),'BT1301':(67.6,40.8,90,'F'),'U2101':(53.0,66.5,0,'F'),'J2101':(74.8,86.6,0,'F'),
}
# otwory M3: x, y, promień strefy bez elementów po obu stronach (podkładka Ø 7 mm + 1,5 mm w rogach, + 1 mm wewnątrz)
PODKLADKA=3.5; OTWORY=[(76.2,3.8,5.0),(3.8,H-11.6,5.0),(W-3.8,H-11.6,5.0),(10.7,78.28,4.5),(25.2,50.6,4.5)]
CIEPLO={'Q3501':(4.9,5.2,1.5,0)}   # poza pasem: pole styku tylko dla B/C
POD_KOND={('Q3501','C3101'),('R3501','C3102')}   # warianty wykluczające się: B/C pod kondensatorami wersji A
LED=['D9101','D9102','D9103','D9105','D9106','D9107','D9108','D9109','D9110','D9111']
for i,d in enumerate(LED): STALE[d]=(77.9,58.5+2.4*i,180,'F')
# pierwszy rząd za złączem: zabezpieczenia przy swoich pinach (x pinu J8101), dalej diody gaszące w kolejności wyjść OUT1, 5, 2, 6, 3, 7, 4, 8
for r,x,k in (('D4311',26,90),('D4321',30,90),('D4204',34,90),('D4205',38,90),('D4206',42,90),('D4201',44.5,90),('D5301',47,90),('D6101',50,90),('D4202',53,90),('D4203',55,90),('C5204',57.2,90),('C4301',59.5,90),('C4102',61.8,90),('C4101',64.3,90)):
    STALE[r]=(x,H-(18.45 if r in ('C4101','C4102','C5204') else 18.05 if r=='D6101' else 17.8),k,'F')
for i,r in enumerate(('D5151','D5155','D5152','D5156','D5153','D5157','D5154','D5158')): STALE[r]=(30.8+3.05*i,H-23.7,90,'F')
STALE.update({'D1101':(25.7,H-25.0,90,'F'),'F5401':(59.1,H-23.75,0,'F'),'F1101':(44.4,H-30.3,0,'F'),'D5204':(34.0,H-31.3,0,'F'),'Q5101':(53.7,H-30.3,180,'F')})
# łańcuchy rezystorów WN — proste rzędy na spodzie, między nimi ≥ 3 mm; koniec niskonapięciowy od strony procesora
for refs,x0,y,s in (('R3104 R3105 R3106',36.3,16.5,'B'),('R3301 R3302 R3303 R3304 R3305',33.9,30.78,'B'),('R3311 R3312 R3313 R3314 R3315',34.06,11.9,'B'),('R9119 R9120 R9121 R9122',32.3,45.6,'F')):
    for i,r in enumerate(refs.split()): STALE[r]=(x0+4.6*i,y,180 if s=='B' else 0,s)
STALE['D9112']=(50.0,45.6,180,'F')
STALE['D9104']=(77.9,11.5,180,'F')
# przywiązania: element → (element.pole, waga)
P={}
def pw(l,cel,w=3.0):
    for r in l.split(): P.setdefault(r,[]).append((cel,w))
pw('C1201 C1202','U1201.29',6);pw('C1203','U1201.1',8);pw('C1204','U1201.2',6);pw('C1206 C1207','U1201.27',7);pw('C1208','U1201.16',5);pw('C1213','U1201.17',4);pw('C1214','U1201.20',5);pw('C1215','U1201.21',5);pw('C1216','U1201.22',5)
pw('C1209 C1210 C1211 C1212 R1202','L1201.2',3);pw('D1201 L1201','U1201.28',6);pw('C1102 C1103 C1104 C1105','U1201.29',2.5);pw('R1101','C1102.1',3);pw('F1101','J8101.1',4);pw('D1102','F1101.1',2)
for c,p in (('C2101',24),('C2102',49),('C2103',64),('C2104',75),('C2105',100),('C2106',75),('C2107',37),('C2108',37),('C2109',36)): pw(c,f'U2101.{p}',7)
pw('Y2101','U2101.12',6);pw('Y2101','U2101.13',6);pw('Y2102','U2101.8',6);pw('Y2102','U2101.9',6);pw('FB2101','U2101.37',3)
pw('C3202','U3201.8',5);pw('C3222','U3202.8',5);pw('C3241','U3241.5',5);pw('C3242','U3242.5',5);pw('C3245 C3244','Q3241.2',4)
for i in range(1,6): pw(f'C340{i}',f'U340{i}.5',6)
pw('C3406','U3406.8',7);pw('C3502','Q3503.2',5);pw('C4104 C4105 C4106','U4101.14',5)
for i in range(1,5): pw(f'C51{i}2',f'U510{i}.15',4); 
pw('C5201','U5201.14',5);pw('C5202','U5202.14',5);pw('C5501','U5501.16',8);pw('C5502','U5501.15',8);pw('C6102','U6101.3',5);pw('C6103','U6101.5',5)
pw('C6201','J6201.A4',4);pw('C6202','J6201.B4',2);pw('C6208','U6202.24',4);pw('C7101','U7101.8',5);pw('C7104','U7103.5',5);pw('C7102 C7103','U7102.9',5)
pw('D1101','J8101.1',4);pw('C1101','J8101.13',3);pw('U5101 U5102','J8101.3',1.5);pw('U5103 U5104','J8101.15',1.5);pw('F5401','J8101.10',2);pw('Q5401','F5401.1',2)
pw('U4101','J8101.12',2.5);pw('D6101','J8101.9',5);pw('D5301','J8101.8',5);pw('C4301','J8101.11',4);pw('C5204','J8101.22',4)
for d,p in (('D4201',0),('D4202',0),('D4203',0),('D4204',0),('D4205',0),('D4206',0),('D4311',0),('D4321',0)): pass
pw('U7103','U2101.29',.5);pw('R9122 D9113','D9112.2',2);pw('U7101','U2101.27',1.5);pw('RT4401','Q3102.1',2.5);pw('RT4402','U5102.15',4)
WAGA_SIECI={'RLY_N':3,'GND_FW':3,'HMI_PWR':2,'HMI_SW':3,'VBAT_D':3,'VBAT_F':3,'PMIC_SDN6':8,'MCU_OSC_IN':8,'MCU_OSC_OUT':8,'MCU_OSC32_IN':8,'MCU_OSC32_OUT':8,'USB_DM':3,'USB_DP':3,'USB_UDP':4,'USB_UDM':4,'VR_A':4,'VR_B':4,'VR_A_N':5,'VR_B_N':5,'CAP_V_SENSE':2,'EXC_V_SENSE':2,'TCI_G':3,'TCI_E':3,'CRANK_SIG':2,'SNUB':4,'IGN_GATE':3,'LIM_G':3,'CANH':3,'CANL':3}
SLABE={'GND':0,'GND_IGN':0,'GND_USB':0,'VDD3_3':0.05,'VDD5':0.08,'VBAT_IN':0.35,'VSOUT1':0.15,'VDD6':0.4,'VBAT_PROT':0.4,'NC':0}

# zabezpieczenia i diody gaszące do swojego pinu złącza
for r in list(OCHRONA)+GASZACE:
    for p,s in pins['J8101'].items():
        if s in pins[r].values() and s not in ('GND','VBAT_IN'): pw(r,f'J8101.{p}',1.2 if r in GASZACE else 2.5)
START={'Q5401':(57.0,88.0,0,'F'),'Q5202':(62.0,81.0,0,'F'),
 'U7103':(66.0,62.0,0,'F'),'U7102':(67.0,72.0,0,'F'),'Y2101':(41.0,70.0,90,'F'),'Y2102':(41.0,64.0,90,'F')}
# pola zakazane na górze (opisy LED): x0,y0,x1,y1,strona
ZAKAZ=[(70.6,57.0,76.2,81.3,'F'),(71.5,10.4,76.2,12.6,'F'),(30.0,46.9,47.5,49.4,'F'),(*PAS,'B'),(*JEZYK,'B')]
# F1101 (PTC) z dala od pasa ciepła; akcelerometr z dala od źródeł ciepła i krawędzi
OBSZAR={'RT4401':(22.2,33,28,47.4),'F1101':(36,76,79,H-16.2),'U7102':(58,58,73,82),'U7103':(58,48,79,82),'D1101':(22,82,40,H-16.2)}
