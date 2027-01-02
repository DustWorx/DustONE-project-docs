"""Płytka HMI — wspólne dane: ścieżki, elementy z arkuszy H1–H9, netlista, przypisanie elementu do footprintu i pinu do pola, wysokości."""
import os, sys, csv, re, pickle, collections
TU=os.path.dirname(os.path.abspath(__file__)); NARZ=os.path.dirname(TU); REPO=os.path.dirname(os.path.dirname(NARZ))
NAZWA='DustONE-HMI'; PROJ=os.path.join(REPO,'pcb',NAZWA); LIB=PROJ+'/DustONE.pretty'; LIB_ECU=os.path.join(REPO,'pcb','DustONE-ECU','DustONE.pretty')
TMP=os.path.join(NARZ,'.robocze','hmi'); os.makedirs(TMP,exist_ok=True)
S=REPO+'/schemat'; NETLISTA=S+'/wynik/HMI-netlista.csv'; BOM=S+'/wynik/HMI-BOM.csv'; X0,Y0=60.0,40.0   # przesunięcie płytki na arkuszu KiCad
def _wczytaj():
    for p in (S,S+'/hmi',S+'/lib',S+'/dane'): sys.path.insert(0,p)
    import matplotlib; matplotlib.use('Agg'); import generuj
    el={}
    for m in generuj.ARKUSZE_HMI:
        a=m.rysuj()
        for r,e in a.elementy.items(): el[r]={'obudowa':e['obudowa'],'wartosc':e['wartosc'],'arkusz':a.nr}
    siec=collections.OrderedDict(((w['element'],w['pin']),w['siec']) for w in csv.DictReader(open(NETLISTA,encoding='utf-8'),delimiter=';'))
    bom={}
    for w in csv.DictReader(open(BOM,encoding='utf-8-sig'),delimiter=';'):
        for o in re.split(r'[ ,]+',w['Oznaczenia'].strip()): bom[o]=(w['Numer producenta'],w['Producent'])
    return el,siec,bom
_p=TMP+'/dane.pkl'
if not os.path.exists(_p) or os.path.getmtime(_p)<max(os.path.getmtime(f) for f in (NETLISTA,BOM)): pickle.dump(_wczytaj(),open(_p,'wb'))
el,siec,bom=pickle.load(open(_p,'rb')); pins=collections.defaultdict(dict)
for (r,p),s in siec.items(): pins[r][p]=s
_M={'U101':'SOT-23-6','U102':'Infineon_PG-DSO-8_EP2.65x3.0','L101':'L_Bourns_SRP4020TA','U201':'LQFP-100_14x14mm_P0.5mm','Y201':'Crystal_SMD_3225-4Pin_3.2x2.5mm','Y301':'Crystal_SMD_3225-4Pin_3.2x2.5mm',
    'J201':'PinHeader_2x05_P1.27mm_Vertical_SMD','U301':'BRT_VQFN-64_9x9mm_P0.5mm_EP6x6mm','U302':'SOIC-16W_7.5x10.3mm_P1.27mm','J401':'Hirose_FH28K-50S-0.5SH','U501':'Infineon_PG-TSDSO-14_EP2.65x3.0','L501':'L_Bourns_SRF0703HA',
    'U601':'SOIC-14_3.9x8.7mm_P1.27mm','U701':'Vishay_VEML6031X00','U702':'Infineon_PG-TSDSO-14-22','J801':'Amphenol_M12A-08PMMP-SF8002','H801':'MountingHole_M3_metalizowany_7mm',
    'U901':'TI_DGN0008G_HVSSOP-8_EP1.85x2.15','J901':'JST_SM02B-GHS-TB'}
def fp(r):
    o=el[r]['obudowa']
    if r in _M: return _M[r]
    if r.startswith('RN'): return 'R_Array_Panasonic_EXB38V'
    if r.startswith('TP'): return 'TestPad_1.5mm'
    if r.startswith('FB'): return 'L_0603_1608Metric'
    if o.startswith('CFP5'): return 'D_SOD-128'
    if o.replace('-','')=='SOD123': return 'Diodes_SOD123'
    if o.replace('-','')=='SOT23': return 'SOT-23'
    if r[0]=='D' and o=='0603': return 'LED_0603_1608Metric'
    if re.match(r'^(R|C|RT)\d',r): return f"{r[0]}_{ {'0603':'0603_1608','0805':'0805_2012','1206':'1206_3216','1210':'1210_3225'}[o] }Metric"
    raise KeyError((r,o))
def pole(r,p):
    """pin ze schematu → numer pola"""
    if r=='D601': return {'L1':'1','L2':'2','GND':'3'}[p]
    if r[0]=='D': return {'K':'1','A':'2'}[p]
    return p
# największa wysokość nad płytką [mm], z kart (1210: grubość 2,5 + 0,2)
_H={'U101':1.45,'U102':1.7,'L101':2.0,'U201':1.6,'Y201':.8,'Y301':.8,'J201':5.6,'U301':.9,'U302':2.65,'J401':2.75,'U501':1.15,'L501':3.6,'U601':1.75,'U701':.7,'U702':1.15,'U901':1.1,'J901':4.35}
def wysokosc(r):
    if r in _H: return _H[r]
    f=fp(r)
    return next(h for k,h in (('_1210',2.7),('_1206',1.8),('_0805',1.45),('_0603',.95),('LED',.8),('SOD-128',1.1),('SOD123',1.35),('SOT-23',1.12),('EXB38V',.6),('TestPad',0),('Amphenol',0),('Mounting',0)) if k in f)
# --- geometria footprintów wprost z plików .kicad_mod (bez programu KiCad)
def sexp(t):
    """tekst KiCad → zagnieżdżone listy; napisy w cudzysłowie zostają z cudzysłowem"""
    st=[[]]
    for m in re.finditer(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+',t):
        q=m[0]
        if q=='(': st.append([])
        elif q==')': a=st.pop(); st[-1].append(a)
        else: st[-1].append(q)
    return st[0][0]
def pod(l,k): return [x for x in l if isinstance(x,list) and x and x[0]==k]
_fp={}
def footprint(f):
    if f not in _fp: _fp[f]=sexp(open(f'{LIB}/{f}.kicad_mod',encoding='utf-8').read())
    return _fp[f]
_g={}
def geom(f):
    """(obrysy montażowe na górze, na spodzie, pola: nr, x, y, szer., wys., przewlekane) w układzie footprintu"""
    if f in _g: return _g[f]
    K={'F.CrtYd':[],'B.CrtYd':[]}; pady=[]
    for q in footprint(f):
        if not isinstance(q,list): continue
        if q[0] in ('fp_line','fp_circle'):
            w=pod(q,'layer')[0][1].strip('"')
            if w in K:
                if q[0]=='fp_line': K[w]+=[tuple(map(float,pod(q,k)[0][1:3])) for k in ('start','end')]
                else: c,e=(tuple(map(float,pod(q,k)[0][1:3])) for k in ('center','end')); R=((c[0]-e[0])**2+(c[1]-e[1])**2)**.5; K[w]+=[(c[0]-R,c[1]-R),(c[0]+R,c[1]+R)]
        if q[0]=='pad' and q[1]!='""':
            a=pod(q,'at')[0]; s=pod(q,'size')[0]; w,h=float(s[1]),float(s[2]); k=float(a[3]) if len(a)>3 else 0
            if round(k/90)%2: w,h=h,w
            pady.append((q[1].strip('"'),float(a[1]),float(a[2]),w,h,int(q[2]!='smd')))
    r=lambda P: [(min(x for x,_ in P),min(y for _,y in P),max(x for x,_ in P),max(y for _,y in P))] if P else []
    F,B=r(K['F.CrtYd']),r(K['B.CrtYd'])
    if f[:7] in ('R_0603_','C_0603_','L_0603_'): F=[(-1.5,-.95,1.5,.95)]   # jak w ECU: rząd co 2,0 mm
    _g[f]=(F,B,pady); return _g[f]
def tr(x,y,X,Y,rot,s):
    """punkt footprintu → płytka; widok od strony ekranu, spód odbity w osi x"""
    if s=='B': x=-x
    a,b=[(x,y),(y,-x),(-x,-y),(-y,x)][int(round(rot/90))%4]; return X+a,Y+b
def prost(q,X,Y,rot,s):
    a,b=tr(q[0],q[1],X,Y,rot,s),tr(q[2],q[3],X,Y,rot,s); return min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])
