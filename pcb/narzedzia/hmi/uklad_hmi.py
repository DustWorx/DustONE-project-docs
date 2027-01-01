"""Płytka HMI: obrys, elementy ustawione ręcznie, przywiązania do pinów. Widok od strony ekranu (kierowcy), początek w lewym górnym rogu, mm, oś y w dół.
Ekran Riverdi RVT35HITNWC00-B: szkło 93,34 × 59,56 od x = 0, taśma wychodzi z lewej i zawraca pod ekran; czujnik światła na pasku z prawej (decyzje Pawła 1.01.2027).
F = strona od ekranu (szczelina 4 mm do tyłu panelu), B = strona od tylnej ściany (5 mm)."""
from dane_hmi import *
W,H=99.5,60.0; SZKLO=(0,.22,93.34,59.78); TFT=(2.65,2.77,85.59,57.23); TASMA=[(0,5.27,23,51.9),(23,17.25,44.9,42.75)]   # szeroka część taśmy i końcówka po zawinięciu
SZCZELINA_F,SZCZELINA_B=4.0,5.0
# Pod taśmą stoją niskie części (uwaga Pawła 1.01.2027); wolny tylko pas przed gniazdem: usztywniony koniec taśmy ma ok. 6,0 mm (rysunek Riverdi s. 6, odczyt ze skali) i wchodzi w gniazdo poziomo, 0,7 mm nad płytką
PAS=(32.2,15.0,39.2,45.0)
USZTYWNIENIE,TASMA_GRUBA,PANEL_TOL,POD_TASMA=6.0,1.5,0.3,1.2   # taśma z układami po stronie płytki (MAX 1,50), tolerancja grubości panelu, najwyższa część pod taśmą
PODKLADKA=3.5; OTWORY=[(3.8,3.8,5.0),(3.8,H-3.8,5.0),(W-3.8,H-3.8,5.0)]   # czwarta śruba to H801 (metalizowana) przy złączu M12
M12=(84.0,9.8)
STALE={
 # strona od ekranu: gniazdo taśmy, czujnik światła, złącze programowania za szkłem obok panelu, diody i pola testowe
 'J401':(46.5,30.0,270,'F'),'U701':(96.4,30.0,0,'F'),'J201':(89.45,27.0,0,'F'),'C305':(58.5,28.25,0,'F'),'RT701':(50.0,52.0,0,'F'),
 # pojemności przy pinach 24, 25, 27 i 28 układu U301: po drugiej stronie płytki, bo z prawej stoi kwarc
 'C308':(68.8,27.5,0,'F'),'C302':(68.8,29.5,0,'F'),'C309':(68.8,31.5,0,'F'),
 # pod taśmą ekranu (uwaga Pawła 1.01.2027): pomiar przycisków i 12 V w dwóch kolumnach, sygnał z góry na dół do pinów 15 i 17 procesora; pomiar 5 V przy pinie 69
 'R702':(29.5,12.0,270,'F'),'Q701':(29.5,15.5,90,'F'),'C702':(30.45,19.3,270,'F'),'R703':(28.45,19.3,270,'F'),
 'R704':(25.0,12.0,270,'F'),'Q702':(25.0,15.5,90,'F'),'C703':(25.95,19.3,270,'F'),'R705':(23.95,19.3,270,'F'),
 'R706':(26.0,43.0,90,'F'),'R707':(28.0,43.0,270,'F'),'C704':(30.0,43.0,270,'F'),
 'R301':(62.6,21.0,90,'F'),'R302':(60.6,21.0,90,'F'),'C705':(36.3,15.8,270,'B'),'R708':(38.3,15.8,90,'B'),
 # złącze główne, śruba z masą obudowy, układ graficzny z drabinkami
 'J801':(*M12,270,'B'),'H801':(W-3.8,3.8,0,'B'),'U301':(60.8,28.5,90,'B'),'U302':(77.5,24.5,0,'B'),'U201':(33.0,31.0,90,'B'),'D601':(87.7,21.5,270,'B'),'U601':(88.0,34.0,270,'B'),
 # przetwornica podświetlenia (H5): pętla Q501 – C502 – D501 – C503 – R501
 'L501':(49,6.0,270,'B'),'C502':(43.2,6.0,90,'B'),'Q501':(39.6,3.6,180,'B'),'D501':(38.4,8.0,180,'B'),'R501':(35.2,2.65,0,'B'),'R506':(36,5.2,180,'B'),'C503':(32.9,8.4,0,'B'),'C504':(32.9,11.6,0,'B'),
 'U501':(24.0,5.5,0,'B'),'R502':(36.5,11.5,90,'B'),'R503':(38.5,11.5,90,'B'),'C501':(55,6.0,270,'B'),
 # wejście 12 V i przetwornica 3,15 V (H1): pętla C102 – U101 – D102
 'C101':(74.6,3.2,90,'B'),'D101':(69.9,3.0,180,'B'),'C103':(63.5,3.1,0,'B'),'U101':(64.0,8.0,180,'B'),'C102':(68.7,6.7,180,'B'),'D102':(69.3,10.0,180,'B'),'L101':(64.8,14.0,0,'B'),'C104':(63.9,10.65,180,'B'),'D103':(60.8,10.5,90,'B'),
 'R103':(59.6,7.0,0,'B'),'R102':(59.6,5.05,180,'B'),'C109':(59.6,3.1,180,'B'),
 # przewód przycisków tuż przy złączu, masa obudowy przy śrubie, kwarce przy swoich pinach
 'C708':(71.0,13.3,0,'B'),'C701':(71.0,16.6,0,'B'),'R701':(75.2,16.6,90,'B'),'C801':(96.6,11.4,90,'B'),'R801':(96.6,15.4,90,'B'),
 'Y301':(69.3,26.5,180,'B'),'R304':(69.0,29.5,180,'B'),'Y201':(32.75,18.9,180,'B'),'C212':(29.5,18.5,90,'B'),'C213':(36.0,18.9,270,'B'),
 'C311':(68.7,23.6,180,'B'),'C312':(69.5,31.5,0,'B'),'C211':(38.3,19.4,270,'B'),'C201':(40.5,19.9,270,'B'),'C206':(27.3,20.0,270,'B'),
 'C310':(84.6,21.4,90,'B'),'R305':(84.6,24.6,90,'B'),   # pamięć graficzna: zasilanie (pin 2) i reset (pin 3)
 # CAN: kondensator zasilania przy pinie 10; sterownik podświetlenia: rząd części na wprost pinów 11, 10, 9, 8
 'C601':(86.7,28.0,270,'B'),'R504':(18.3,3.3,0,'B'),'C507':(18.3,5.3,0,'B'),'R508':(18.3,7.3,0,'B'),'R505':(18.3,9.3,0,'B'),'R510':(14.8,3.3,180,'B'),'R511':(14.8,5.3,0,'B'),'R507':(14.8,7.3,180,'B'),'C505':(14.8,9.3,0,'B'),
}
for i,y in enumerate((43.6,39.9,36.2,32.5,28.8,25.1,21.4)): STALE[f'RN40{i+1}']=(51.5,y,180,'B')
for i in range(6): STALE[f'D80{i+1}']=(57.0+4.6*i,55.0,0,'F'); STALE[f'R80{i+2}']=(57.0+4.6*i,52.6,0,'F')   # rezystor nad swoją diodą
for i in range(8): STALE[f'TP80{i+1}']=(57.0+4.6*i,50.0,0,'F')
SZESC=[(-10.7,0),(-5.35,-9.27),(5.35,-9.27),(10.7,0),(5.35,9.27),(-5.35,9.27)]   # kołnierz M12 po obrocie, 0,4 mm zapasu
# przywiązania: element → (element.pole, waga)
P={}; 
def pw(l,cel,w=3.0):
    for r in l.split(): P.setdefault(r,[]).append((cel,2*w if w>=5 else w))
pw('C110','U102.1',6);pw('C111','U102.8',6);pw('R102 R103','U101.3',6);pw('C109','U101.3',5);pw('C105 C106 C107 C108','L101.2',4);pw('R101','U101.4',1.5)
for c,p in (('C201',24),('C202',49),('C203',64),('C204',75),('C205',100),('C206',6),('C207',100),('C209',37),('C208',37),('C210',36)): pw(c,f'U201.{p}',3 if c in('C207','C208') else 7)
pw('C211','U201.14',5);pw('R201','U201.95',3);pw('FB201','U201.37',3);pw('Y201','U201.12',6);pw('Y201','U201.13',6)
for c,p in (('C303',2),('C304',2),('C306',9),('C307',17),('C301',25)): pw(c,f'U301.{p}',4 if c=='C301' else 7)
pw('Y301','U301.21',7);pw('Y301','U301.22',7);pw('R304','U301.22',6);pw('C311','Y301.1',5);pw('C312','Y301.3',5);pw('R303','U301.15',2);pw('R301','U301.12',1);pw('R302','U301.11',1)
pw('U302','U301.16',3);pw('U302','U301.19',3);pw('C310','U302.2',7);pw('R305','U302.3',2)
pw('C402','J401.2',5);pw('C401','J401.2',3);pw('R401','J401.6',2)
pw('C506','U501.1',7);pw('D502','U501.1',4);pw('R509','D502.1',2);pw('R504','U501.11',5);pw('R505','U501.8',6);pw('C505','U501.8',4);pw('R508 R507','U501.9',5);pw('C507','U501.10',6);pw('R511 R510','U501.10',3);pw('R512 R513','U501.5',1)
pw('D601','J801.3',4);pw('D601','J801.4',4);pw('C605','D601.1',3);pw('C606','D601.2',3);pw('R603 R604 C604','D601.3',2.5);pw('C601','U601.10',6);pw('R601','U601.10',3);pw('C602','U601.3',7);pw('C607','U601.3',4);pw('C603','U601.5',7);pw('R602','U601.9',3)
pw('C701','J801.6',4);pw('C708','J801.7',4);pw('R714','U702.13',3);pw('R711','U702.4',6);pw('C707','U702.9',6);pw('R712','U702.14',2);pw('R713','U702.8',2)
pw('C702','U201.15',4);pw('C703','U201.17',4);pw('C704','U201.69',4);pw('C705','U201.20',4);pw('Q701','U201.15',2);pw('Q702','U201.17',2);pw('C706','U701.6',6)
pw('C801 R801','H801.1',6)
pw('U102','U601.3',1.5);pw('U702','J801.7',1.2);pw('R714','J801.7',1);pw('R701','J801.6',1.5);pw('R702 R703','Q701.3',2);pw('R704 R705','Q702.3',2);pw('R709 R710','U701.5',.5)
for i in range(6): pw(f'R80{i+2}',f'D80{i+1}.2',3)
SLABE={'GND':0,'NC':0,'VDD3_15':.05,'VBAT_HMI':.35,'VDD5_CAN':.25,'PWR_EN':.4,'CHASSIS':1}
WAGA_SIECI={'FLASH_SCK':4,'FLASH_IO0':3,'FLASH_IO1':3,'FLASH_IO2':3,'FLASH_IO3':3,'FLASH_CS_N':3,'XTAL_IN':8,'XTAL_OUT':8,'XTAL_DRV':8,'HSE_IN':8,'HSE_OUT':8,'CANH':3,'CANL':3,'EVE_SCK':2,'BUCK_FB':6,'BL_COMP':4,'BL_IVCC':4,'BL_SET':3,'BL_OVFB':3}
START={}
# miejsca zakazane: x0, y0, x1, y1, strona. Kołnierz M12 (nic pod nim: każdą część da się wylutować), pas linii od U301 do drabinek, pole wokół śrub, góra pod taśmą
ZAKAZ=[(M12[0]-10.7,M12[1]-2.6,M12[0]+10.7,M12[1]+2.6,'B'),(M12[0]-9.2,M12[1]-5.2,M12[0]+9.2,M12[1]+5.2,'B'),(M12[0]-7.7,M12[1]-9.27,M12[0]+7.7,M12[1]+9.27,'B'),(47.3,19.5,49.95,45.4,'B'),(53.05,19.5,55.65,45.4,'B'),(55.65,33.6,61.5,45.4,'B')]
ZAKAZ+=[(*PAS,'F'),(47.45,15.5,53,44.5,'F'),(42.5,12.5,53.5,19.3,'B')]   # pas przed gniazdem; wyjście linii obrazu z gniazda; przejście linii procesor – układ graficzny
OBSZAR={'U702':(62,30,98.7,59.2),'U102':(66,30,98.7,59.2)}   # element → prostokąt, w którym ma stać
# luz na ścieżki dookoła części, którą program sam ustawia [mm]; części ustawione ręcznie mają swój obrys
def luz(r):
    if r in ('U301','U201'): return 1.0
    if r in ('U302','U601','U702','U102','Y201','Y301','J201'): return .5
    return 0 if r in STALE else .25 if '0603' in fp(r) else .2
P_=P   # przywiązania pod drugą nazwą: inne programy używają P jako położeń
