"""Płytka HMI: obrys, elementy ustawione ręcznie, przywiązania do pinów. Widok od strony ekranu (kierowcy), początek w lewym górnym rogu szkła ekranu, mm, oś y w dół.
Ekran Riverdi RVT35HITNWC00-B: szkło 93,34 × 59,56 od x = 0, taśma wychodzi z lewej i zawraca pod ekran; czujnik światła na pasku z prawej (decyzje Pawła 1.01.2027). Płytka zaczyna się przy x = XL: pod taśmą ekranu jej nie ma (decyzja Pawła 1.01.2027).
F = strona od ekranu (szczelina 4 mm do tyłu panelu), B = strona od tylnej ściany (5 mm)."""
from dane_hmi import *
W,H=99.5,60.0; XL=32.5; SZKLO=(0,.22,93.34,59.78); TFT=(2.65,2.77,85.59,57.23); TASMA=[(0,5.27,23,51.9),(23,17.25,44.9,42.75)]   # szeroka część taśmy i końcówka po zawinięciu
SZCZELINA_F,SZCZELINA_B=4.0,5.0
PAS=(XL,15.0,39.2,45.0)   # od brzegu płytki do gniazda taśmy: nic nie stoi; usztywniony koniec taśmy ma ok. 6,0 mm i wchodzi w gniazdo poziomo, 0,7 mm nad płytką
PODKLADKA=3.5; OTWORY=[(XL+3.8,3.8,5.0),(XL+3.8,H-3.8,5.0),(W-3.8,H-3.8,5.0)]   # czwarta śruba to H801 (metalizowana) przy złączu M12
M12=(82.0,11.6); ODSTEP_M12=3.0; ODSTEP_BRZEG=3.0   # M12: od kołnierza złącza do części i do podkładki śruby H801, po obu stronach (uwaga Pawła 1.01.2027)
STALE={
 # strona od ekranu: gniazdo taśmy, czujnik światła, złącze programowania za szkłem obok panelu, diody i pola testowe
 'J401':(46.5,30.0,270,'F'),'U701':(96.4,30.0,0,'F'),'J201':(89.45,27.7,0,'F'),'C305':(58.5,28.25,0,'F'),'RT701':(50.5,55.6,0,'F'),
 # pojemności przy pinach 24, 25, 27 i 28 układu U301: po drugiej stronie płytki, bo z prawej stoi kwarc
 'C308':(68.8,27.5,0,'F'),'C302':(68.8,29.5,0,'F'),'C309':(68.8,31.5,0,'F'),
 # procesor po stronie ekranu (uwaga Pawła 1.01.2027), za nim układ graficzny; kwarc przy pinach 12 i 13, kondensatory przy swoich pinach
 'U201':(68.0,47.3,270,'F'),'Y201':(68.8,35.9,90,'F'),'C213':(66.0,35.6,270,'F'),'C212':(72.0,36.4,90,'F'),'C206':(73.9,36.4,90,'F'),'C207':(76.2,36.4,90,'F'),'C201':(62.2,36.4,90,'F'),'C705':(64.1,36.4,90,'F'),'C702':(64.1,33.2,90,'F'),'C703':(62.2,33.2,90,'F'),
 'C210':(57.4,45.4,180,'F'),'C209':(57.4,47.3,180,'F'),'C208':(57.4,49.2,180,'F'),'C202':(57.4,52.8,180,'F'),'FB201':(54.0,47.3,0,'F'),'R708':(54.0,49.2,180,'F'),
 'C205':(78.6,41.0,0,'F'),'R201':(78.6,43.4,0,'F'),'C203':(67.7,57.6,180,'F'),'C704':(71.0,57.6,0,'F'),'C204':(74.8,57.6,0,'F'),'R707':(78.2,56.6,270,'F'),'R706':(80.1,56.6,90,'F'),'C211':(67.5,43.0,90,'B'),
 # pomiar przycisków i 12 V w dwóch kolumnach, sygnał z góry na dół do pinów 15 i 17 procesora
 'R702':(69.4,17.5,270,'F'),'Q701':(69.4,21,90,'F'),'R703':(70.35,24.8,270,'F'),'R704':(65,17.5,270,'F'),'Q702':(65,21,90,'F'),'R705':(65.95,24.8,270,'F'),
 'R301':(61.8,20.7,90,'F'),'R302':(59.8,20.7,90,'F'),
 # złącze główne, śruba z masą obudowy, układ graficzny z drabinkami
 'J801':(*M12,270,'B'),'H801':(W-3.8,3.8,0,'B'),'U301':(60.8,28.5,90,'B'),'U302':(77.5,29.3,0,'B'),'D601':(87.7,26.3,270,'B'),'U601':(88,38.8,270,'B'),
 # przetwornica podświetlenia (H5) za gniazdem taśmy: pętla Q501 – C502 – D501 – C503 – R501 w pionie, potem sterownik U501 i jego części; cała grupa ≥ 3 mm od brzegu płytki (uwaga Pawła 1.01.2027)
 'C501':(46.4,10.6,180,'B'),'C502':(40,18.8,180,'B'),'C503':(42.4,29.1,90,'B'),'C504':(45.6,29.1,90,'B'),'C505':(43.3,47.2,90,'B'),'C506':(38.5,30.5,180,'B'),'C507':(39.3,43.7,90,'B'),'D501':(42,23.6,270,'B'),
 'D502':(39.5,33,0,'B'),'L501':(40,13,0,'B'),'Q501':(37.6,22.4,270,'B'),'R501':(36.65,26.8,90,'B'),'R502':(45.5,25.5,180,'B'),'R503':(45.5,23.5,180,'B'),'R504':(37.3,43.7,90,'B'),'R505':(43.3,43.7,90,'B'),
 'R506':(39.2,26,270,'B'),'R507':(41.3,47.2,270,'B'),'R508':(41.3,43.7,90,'B'),'R509':(44,33,180,'B'),'R510':(37.3,47.2,270,'B'),'R511':(39.3,47.2,90,'B'),'R512':(44,34.95,180,'B'),'R513':(44,36.95,0,'B'),
 'U501':(39.5,38,90,'B'),
 # wejście 12 V i przetwornica 3,15 V (H1): pętla C102 – U101 – D102
 'C101':(69.9,3.2,90,'B'),'D101':(65.2,3,180,'B'),'C103':(58.8,3.1,0,'B'),'U101':(59.3,8,180,'B'),'C102':(64,6.7,180,'B'),'D102':(64.6,10,180,'B'),'L101':(60.1,14,0,'B'),'C104':(59.2,10.65,180,'B'),'D103':(56.1,10.5,90,'B'),
 'R103':(54.9,7,0,'B'),'R102':(54.9,5.05,180,'B'),'C109':(54.9,3.1,180,'B'),
 # przewód przycisków tuż przy złączu, masa obudowy przy śrubie, kwarce przy swoich pinach
 'C708':(65.6,13.3,0,'B'),'C701':(65.6,16.6,0,'B'),'R701':(69.7,18.4,90,'B'),'C801':(95.3,20.65,90,'B'),'R801':(93.15,20,90,'B'),
 'Y301':(69.3,26.5,180,'B'),'R304':(69.0,29.5,180,'B'),
 'C311':(68.7,23.6,180,'B'),'C312':(69.5,31.5,0,'B'),
 'C310':(84.6,26.2,90,'B'),'R305':(84.6,29.4,90,'B'),   # pamięć graficzna: zasilanie (pin 2) i reset (pin 3)
 # CAN: kondensator zasilania przy pinie 10; panel: reset i zasilanie przy pinach 6 i 2 gniazda
 'C601':(86.7,32.8,270,'B'),'R401':(45.85,39.0,0,'B'),'C402':(45.85,41.5,0,'B'),'C401':(45.85,44.0,0,'B'),
}
for i,y in enumerate((43.6,39.9,36.2,32.5,28.8,25.1,21.4)): STALE[f'RN40{i+1}']=(51.5,y,180,'B')
for i in range(6): STALE[f'D80{i+1}']=(43.5+4.6*i,5.0,0,'F'); STALE[f'R80{i+2}']=(43.5+4.6*i,7.4,0,'F')   # rezystor pod swoją diodą
for i in range(8): STALE[f'TP80{i+1}']=(42.8+3.5*i,11.3,0,'F')   # 2 mm między polami: arkusz H8
SZESC=[(-10.7,0),(-5.35,-9.27),(5.35,-9.27),(10.7,0),(5.35,9.27),(-5.35,9.27)]   # kołnierz M12 po obrocie, 0,4 mm zapasu
def od_kolnierza(o):
    """odległość prostokąta (x0, y0, x1, y1) od sześciokąta kołnierza M12 [mm]; 0 = pod kołnierzem"""
    S=[(M12[0]+a,M12[1]+b) for a,b in SZESC]; R=[(o[0],o[1]),(o[2],o[1]),(o[2],o[3]),(o[0],o[3])]; boki=lambda w: list(zip(w,w[1:]+w[:1]))
    def pk(p,a,b): dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy or 1))); return ((p[0]-a[0]-t*dx)**2+(p[1]-a[1]-t*dy)**2)**.5
    wew=lambda p,w: len({(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])>0 for a,b in boki(w)})==1
    return 0 if any(wew(p,S) for p in R) or any(wew(p,R) for p in S) else min([pk(p,a,b) for p in R for a,b in boki(S)]+[pk(p,a,b) for p in S for a,b in boki(R)])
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
# miejsca zakazane: x0, y0, x1, y1, strona. Kołnierz M12 z odstępem 3 mm, pas linii od U301 do drabinek, pole wokół śrub, góra pod taśmą
ZAKAZ=[(M12[0]-a-ODSTEP_M12,M12[1]-c-ODSTEP_M12,M12[0]+a+ODSTEP_M12,M12[1]+c+ODSTEP_M12,s) for s in 'BF' for a,c in ((10.7,2.6),(9.2,5.2),(7.7,9.27))]+[(47.35,19.5,49.95,45.4,'B'),(53.05,19.5,55.65,45.4,'B'),(55.65,33.6,61.5,45.4,'B')]
ZAKAZ+=[(*PAS,'F'),(47.45,15.5,53,44.5,'F')]   # pas przed gniazdem; wyjście linii obrazu z gniazda
OBSZAR={'U702':(62,30,98.7,59.2),'U102':(66,30,98.7,59.2)}   # element → prostokąt, w którym ma stać
# luz na ścieżki dookoła części, którą program sam ustawia [mm]; części ustawione ręcznie mają swój obrys
def luz(r):
    if r in ('U301','U201'): return 1.0
    if r in ('U302','U601','U702','U102','Y201','Y301','J201'): return .5
    return 0 if r in STALE else .25 if '0603' in fp(r) else .2
P_=P   # przywiązania pod drugą nazwą: inne programy używają P jako położeń
