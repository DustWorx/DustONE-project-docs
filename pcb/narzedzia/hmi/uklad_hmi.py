"""Płytka HMI: obrys, strefy, warstwa In2, przywiązania do pinów; położenia części w uklad_hmi.txt. Widok od strony ekranu (kierowcy), początek w lewym górnym rogu szkła ekranu, mm, oś y w dół.
Ekran Riverdi RVT35HITNWC00-B: szkło 93,34 × 59,56 od x = 0, taśma wychodzi z lewej i zawraca pod ekran; czujnik światła na pasku z prawej (decyzje Pawła 1.01.2027). Płytka zaczyna się przy x = XL: pod taśmą ekranu jej nie ma (decyzja Pawła 1.01.2027).
F = strona od ekranu (szczelina 4 mm do tyłu panelu), B = strona od tylnej ściany (5 mm)."""
from dane_hmi import *
W,H=99.5,60.0; XL=32.5; SZKLO=(0,.22,93.34,59.78); TFT=(2.65,2.77,85.59,57.23); TASMA=[(0,5.27,23,51.9),(23,17.25,44.9,42.75)]   # szeroka część taśmy i końcówka po zawinięciu
SZCZELINA_F,SZCZELINA_B=4.0,5.0
PAS=(XL,15.0,39.2,45.0)   # od brzegu płytki do gniazda taśmy: nic nie stoi; usztywniony koniec taśmy ma ok. 6,0 mm i wchodzi w gniazdo poziomo, 0,7 mm nad płytką
V3_IN2=[(47.2,17.6),(80.2,17.6),(86.9,24.3),(86.9,27),(85.4,28.5),(85.4,36.6),(94.6,36.6),(94.6,24.2),(W-.4,24.2),(W-.4,51.9),(91.4,51.9),(91.4,H-.4),(47.2,H-.4),(47.2,49.6),(41.7,49.6),(41.7,48.2),(47.2,48.2),(47.2,39.9),(64.3,39.9),(64.3,32.3),(56.9,32.3),(56.9,24.4),(62.95,24.4),(62.95,19.2),(55.5,19.2),(55.5,24.4),(47.2,24.4)]
# zasilanie 3,15 V na warstwie In2; masą In2 jest pod przetwornicami, pod liniami obrazu i łącza EVE na B (x 47–64 mm) oraz pod parą CAN na B (x 85–94 mm), żeby żadna szybka linia nie przechodziła nad granicą obu pól
PODKLADKA=3.5; OTWORY=[(XL+3.8,3.8,5.0),(XL+3.8,H-3.8,5.0),(W-3.8,H-3.8,5.0)]   # czwarta śruba to H801 (metalizowana) przy złączu M12
M12=(82.0,11.6); ODSTEP_M12=3.0; ODSTEP_BRZEG=3.0   # M12: od kołnierza złącza do części i do podkładki śruby H801, po obu stronach (uwaga Pawła 1.01.2027)
# Od 2.01.2027 każda część jest ustawiona ręcznie razem ze ścieżkami, a jej położenie stoi w uklad_hmi.txt (oznaczenie x y obrót strona); stąd bierze je program rozmieszczający, więc niczego już nie przesuwa
STALE={q[0]:(float(q[1]),float(q[2]),float(q[3]),q[4]) for q in (l.split() for l in open(os.path.join(TU,'uklad_hmi.txt'),encoding='utf-8')) if q}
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
pw('C702','U201.15',4);pw('C703','U201.17',4);pw('C704','U201.70',4);pw('C705','U201.34',4);pw('Q701','U201.15',2);pw('Q702','U201.17',2);pw('C706','U701.6',6)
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
