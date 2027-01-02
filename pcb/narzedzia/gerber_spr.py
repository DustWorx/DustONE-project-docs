#!/usr/bin/env python3
"""gerber_spr.py pliki.zip dane.json [katalog_podglądu] — sprawdza pliki produkcyjne (ECU albo PLYTA=HMI) niezależnie od KiCad: własny czytnik Gerber i Excellon odtwarza miedź, maskę i otwory (siatka 0,025 mm).
1. Połączenia: miedź wszystkich warstw + otwory metalizowane → każde pole lutownicze ma być połączone ze swoją siecią i z żadną inną (jedyny wyjątek: zwora mas NT3101 w ECU). 2. Otwory: liczba, średnica, miejsce.
3. Maska: każde pole odsłonięte, przelotki poza polami zakryte. 4. Obrys zamknięty, wymiary. Wada = kod 1. Dane: trasy_dane.py. Numpy, scipy, PIL (Python z FreeCAD)."""
import sys,zipfile,json,re,math,collections,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import label,binary_dilation
from sciezki import PLYTA,MIEDZ,ROZMIAR
K=40; X0,Y0=60.0,40.0; W,H=ROZMIAR; M=1.0; NX,NY=int((W+2*M)*K),int((H+2*M)*K)          # K pikseli na mm, margines M
Z=zipfile.ZipFile(sys.argv[1]); D=json.load(open(sys.argv[2],encoding='utf-8')); wady=[]
px=lambda x,y:((x-X0+M)*K,(-y-Y0+M)*K)                                               # Gerber: Y w górę
def czytaj(nazwa):
    n=[q for q in Z.namelist() if q.endswith(nazwa)]; assert len(n)==1,(nazwa,n); return Z.read(n[0]).decode('utf-8')
def wyr(w,p):                                                                         # wyrażenie makra apertury: $n, + - x /
    w=re.sub(r'\$(\d+)',lambda m:f'({p[int(m[1])-1] if int(m[1])<=len(p) else 0})',w).replace('x','*'); assert re.fullmatch(r'[\d.+\-*/() e]*',w),w; return eval(w,{'__builtins__':{}})
def gerber(nazwa):
    t=czytaj(nazwa); im=Image.new('1',(NX,NY)); d=ImageDraw.Draw(im); AM={}; AP={}; ap=None; x=y=0.0; pol=1; reg=False; kont=[]; tryb=1; op=2; krok=0
    def kolo(cx,cy,r,f):
        a,b=px(cx,cy); r*=K; d.ellipse([a-r,b-r,a+r,b+r],fill=f)
    def wiel(P,f): d.polygon([px(*q) for q in P],fill=f)
    def kreska(a,b,w,f):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L: nx,ny=-(b[1]-a[1])/L*w/2,(b[0]-a[0])/L*w/2; wiel([(a[0]+nx,a[1]+ny),(b[0]+nx,b[1]+ny),(b[0]-nx,b[1]-ny),(a[0]-nx,a[1]-ny)],f)
    def blysk(cx,cy):
        r,p=AP[ap]
        if r=='C': kolo(cx,cy,p[0]/2,pol)
        elif r=='R': a,b=p[0]/2,p[1]/2; wiel([(cx-a,cy-b),(cx+a,cy-b),(cx+a,cy+b),(cx-a,cy+b)],pol)
        elif r=='O':
            a,b=p[0],p[1]; w=min(a,b); l=(max(a,b)-w)/2; u=(l,0) if a>b else (0,l); P1,P2=(cx-u[0],cy-u[1]),(cx+u[0],cy+u[1]); kreska(P1,P2,w,pol); kolo(*P1,w/2,pol); kolo(*P2,w/2,pol)
        elif r in AM:
            for pr in AM[r]:
                q=pr.split(','); k=int(q[0])
                if k==0: continue
                v=[wyr(z,p) for z in q[1:]]; e=pol if v[0] else 1-pol
                ob=lambda X,Y,g:(cx+X*math.cos(g)-Y*math.sin(g),cy+X*math.sin(g)+Y*math.cos(g))
                if k==1: g=math.radians(v[4]) if len(v)>4 else 0; kolo(*ob(v[2],v[3],g),v[1]/2,e)
                elif k==4: n=int(v[1]); g=math.radians(v[2+2*(n+1)]); wiel([ob(v[2+2*i],v[3+2*i],g) for i in range(n+1)],e)
                elif k==20: g=math.radians(v[6]); kreska(ob(v[2],v[3],g),ob(v[4],v[5],g),v[1],e)
                elif k==21: g=math.radians(v[5]); a,b=v[1]/2,v[2]/2; wiel([ob(v[3]+i*a,v[4]+j*b,g) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],e)
                else: raise SystemExit(f'nieznany element makra {k}')
        else: raise SystemExit(f'nieznana apertura {r}')
    def luk(a,b,i,j):
        cx,cy=a[0]+i,a[1]+j; r=math.hypot(i,j); f0=math.atan2(a[1]-cy,a[0]-cx); f1=math.atan2(b[1]-cy,b[0]-cx)
        if tryb==2 and f1>=f0-1e-9: f1-=2*math.pi
        if tryb==3 and f1<=f0+1e-9: f1+=2*math.pi
        n=max(4,int(abs(f1-f0)*max(r,.1)*K/2)); return [(cx+r*math.cos(f0+(f1-f0)*s/n),cy+r*math.sin(f0+(f1-f0)*s/n)) for s in range(1,n)]+[b]
    for m in re.finditer(r'%([^%]*)%|([^*%]+)\*',t):
        if m[1] is not None:
            q=m[1].replace('\n','').replace('\r','')
            if q.startswith('AM'): z=q.rstrip('*').split('*'); AM[z[0][2:]]=[s for s in z[1:] if s and not s.startswith('0 ')]
            elif q.startswith('ADD'): z=re.match(r'ADD(\d+)([^,*]+),?([^*]*)\*',q); AP[int(z[1])]=(z[2],[float(s) for s in z[3].split('X')] if z[3] else [])
            elif q.startswith('LP'): pol=1 if q[2]=='D' else 0
            elif q.startswith('FS'): assert 'X46Y46' in q
            elif q.startswith('MO'): assert 'MM' in q
            continue
        c=m[2].strip()
        if not c or c.startswith('G04'): continue
        z=re.match(r'G0?([123])(?=\D|$)',c)
        if z: tryb=int(z[1]); c=c[z.end():]
        if c in('G36','G37'):
            if c=='G36': reg=True; kont=[]
            else:
                for P in kont:
                    if len(P)>2: wiel(P,pol)
                reg=False
            continue
        if not c or c.startswith('G') or c=='M02': continue
        z=re.fullmatch(r'D(\d+)',c)
        if z and int(z[1])>=10: ap=int(z[1]); continue
        z=re.fullmatch(r'(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?(?:D0?([123]))?',c); assert z,c
        nx=int(z[1])/1e6 if z[1] else x; ny=int(z[2])/1e6 if z[2] else y; op=int(z[5]) if z[5] else op; krok+=1
        if op==2:
            if reg: kont.append([(nx,ny)])
        elif op==1:
            P=[(nx,ny)] if tryb==1 else luk((x,y),(nx,ny),int(z[3] or 0)/1e6,int(z[4] or 0)/1e6)
            if reg: kont[-1]+=P
            else:
                r,p=AP[ap]; assert r=='C',r; w=p[0]; a=(x,y); kolo(*a,w/2,pol)
                for b in P: kreska(a,b,w,pol); kolo(*b,w/2,pol); a=b
        else: blysk(nx,ny)
        x,y=nx,ny
    return np.asarray(im)
def wiertla(nazwa):
    T={};o=[];n=None;x=y=0.;fr=None
    for l in czytaj(nazwa).splitlines():
        m=re.fullmatch(r'T(\d+)C([\d.]+)',l)
        if m: T[int(m[1])]=float(m[2]); continue
        m=re.fullmatch(r'T(\d+)',l)
        if m: n=int(m[1]); continue
        m=re.fullmatch(r'X([-\d.]+)Y([-\d.]+)(?:G85X([-\d.]+)Y([-\d.]+))?',l)
        if m: a=(float(m[1]),float(m[2])); b=(float(m[3]),float(m[4])) if m[3] else a; o.append((a,b,T[n]))
        elif re.match(r'[XYG]\S*[XY]',l) : raise SystemExit('nieznany zapis wiercenia: '+l)
    return o
CU=['F_Cu.gtl','In1_GND.g1','In2_PWR.g2','B_Cu.gbl','In3_SIG.g3','In4_GND.g4'][:len(MIEDZ)]          # kolejność jak w dane.json
OBR={n:gerber(n) for n in CU+['F_Mask.gts','B_Mask.gbs','F_Silkscreen.gto','B_Silkscreen.gbo','F_Paste.gtp','B_Paste.gbp','Edge_Cuts.gm1']}
PTH,NPTH=wiertla('-PTH.drl'),wiertla('-NPTH.drl')
# --- połączenia
lab=[];ile=[0]
for n in CU: a,k=label(OBR[n],np.ones((3,3))); a=a.astype(np.int64); a[a>0]+=ile[-1]; lab.append(a); ile.append(ile[-1]+k)
R=list(range(ile[-1]+1))
def zn(i):
    while R[i]!=i: R[i]=R[R[i]]; i=R[i]
    return i
def pkt(L,x,y):
    a,b=px(x,y); a,b=int(round(a)),int(round(b)); return int(lab[L][b,a]) if 0<=a<NX and 0<=b<NY else 0
for a,b,s in PTH:
    e=[]
    for q in (a,b):
        for L in range(len(CU)):
            for k in range(16): v=pkt(L,q[0]+(s/2+.05)*math.cos(k*math.pi/8),q[1]+(s/2+.05)*math.sin(k*math.pi/8)); v and e.append(v)
    if not e: wady.append(f'otwór bez miedzi @ {a[0]-X0:.2f},{-a[1]-Y0:.2f}'); continue
    for v in set(e): R[zn(v)]=zn(e[0])
S=collections.defaultdict(set); G=collections.defaultdict(set); pol=0
for p in D['pady']:
    if p['npth'] or not p['net']: continue
    w=np.array(sum(p['poly'],[])); c=(w.min(0)+w.max(0))/2; pr=0
    for L in [l for l in p['lay'] if l<len(CU)] or range(len(CU)):
        if p['drill'][0]>0: v={pkt(L,p['x']+X0+(max(p['drill'])/2+.05)*math.cos(k),-(p['y']+Y0)+(max(p['drill'])/2+.05)*math.sin(k)) for k in (0,math.pi/2,math.pi,-math.pi/2)}-{0}
        else: v={pkt(L,c[0]+X0,-(c[1]+Y0))}-{0}
        if not v: wady.append(f"pole bez miedzi {p['ref']}.{p['num']} {CU[L]}"); continue
        for u in v: S[p['net']].add(zn(u)); G[zn(u)].add(p['net'])
    pol+=1
przerwy={n:len(s) for n,s in S.items() if len(s)>1}; zwarcia=[sorted(g) for g in G.values() if len(g)>1]
print(f'połączenia: pól {pol}, sieci {len(S)}, obszarów miedzi {ile[-1]}; przerwy {przerwy or 0}; połączone różne sieci {zwarcia}')
if przerwy: wady.append(f'przerwy {przerwy}')
if zwarcia!=([['GND','GND_IGN']] if PLYTA=='ECU' else []): wady.append(f'zwarcia {zwarcia} (dozwolone tylko GND–GND_IGN w NT3101 na płytce ECU)')
# --- kolejność warstw: pola miedzi i ścieżki każdej warstwy płytki muszą być w pliku tej warstwy (zamiana plików nie zmienia połączeń, więc wyżej jej nie widać)
zg=[]
for L in range(len(CU)):
    im=Image.new('1',(NX,NY)); d=ImageDraw.Draw(im)
    for z in D['wyp']:
        if z['l']==L: d.polygon([px(x+X0,-(y+Y0)) for x,y in z['poly']],fill=1)
    for q in D['seg']:
        if q['l']==L: d.line([px(x+X0,-(y+Y0)) for x,y in (q['a'],q['b'])],fill=1)
    o=np.array(im); zg.append(OBR[CU[L]][o].mean() if o.any() else 1.)
print('warstwy: zgodność miedzi płytki z plikiem [%]',dict(zip(CU,[round(100*v,1) for v in zg])))
if min(zg)<.99: wady.append(f'plik warstwy nie zgadza się z płytką: {[CU[L] for L in range(len(CU)) if zg[L]<.99]}')
# --- otwory
wz=collections.Counter((round(v['p'][0],2),round(v['p'][1],2),round(v['h'],2)) for v in D['via'])+collections.Counter((round(p['x'],2),round(p['y'],2),round(min(p['drill']),2)) for p in D['pady'] if p['drill'][0]>0)
pl=collections.Counter((round((a[0]+b[0])/2-X0,2),round(-(a[1]+b[1])/2-Y0,2),round(s,2)) for a,b,s in PTH+NPTH)
blisko=lambda q,Z_:any(abs(q[0]-r[0])<.02 and abs(q[1]-r[1])<.02 and q[2]==r[2] for r in Z_)
r1=[q for q in wz if q not in pl and not blisko(q,pl)]; r2=[q for q in pl if q not in wz and not blisko(q,wz)]
print(f'otwory: płytka {sum(wz.values())}, pliki {len(PTH)} metalizowanych + {len(NPTH)} bez; różnice {len(r1)+len(r2)}; średnice',dict(sorted(collections.Counter(s for _,_,s in PTH+NPTH).items())))
if r1 or r2 or sum(wz.values())!=len(PTH)+len(NPTH): wady.append(f'otwory {r1[:5]} {r2[:5]}')
# --- maska
n=0
for p in D['pady']:
    w=np.array(sum(p['poly'],[])) if p['poly'] and p['ref']!='NT3101' else None      # NT3101: zwora z miedzi, celowo pod maską
    for L,m in ((0,'F_Mask.gts'),(3,'B_Mask.gbs')):
        if w is None or not (L in p['lay'] or p['drill'][0]>0): continue
        c=(w.min(0)+w.max(0))/2; a,b=px(c[0]+X0,-(c[1]+Y0)); n+=1
        if not OBR[m][int(round(b)),int(round(a))]: wady.append(f"maska zakrywa pole {p['ref']}.{p['num']} {m}")
od=0
for v in D['via']:
    a,b=px(v['p'][0]+X0,-(v['p'][1]+Y0)); od+=bool(OBR['F_Mask.gts'][int(b),int(a)]) or bool(OBR['B_Mask.gbs'][int(b),int(a)])
print(f'maska: pól odsłoniętych {n}, przelotek zakrytych {len(D["via"])-od}, w odsłoniętych polach {od}')
# --- obrys
e=OBR['Edge_Cuts.gm1']; zewn,_=label(~e); s=zewn!=zewn[0,0]; y,x=np.where(s); print(f'obrys: {(x.max()-x.min()+1)/K-.1:.2f} × {(y.max()-y.min()+1)/K-.1:.2f} mm, pole {s.sum()/K/K:.0f} mm²')
if s.sum()/K/K<(8500 if PLYTA=='ECU' else 3900): wady.append('obrys niezamknięty')
for q in CU:
    if (OBR[q]&~s).any(): wady.append(f'miedź poza obrysem {q}')
if len(sys.argv)>3:
    for str_,(c,m,o,l) in {'gora':(CU[0],'F_Mask.gts','F_Silkscreen.gto',0),'spod':(CU[3],'B_Mask.gbs','B_Silkscreen.gbo',1)}.items():
        a=np.full((NY,NX,3),255,np.uint8); a[s]=(20,95,50); a[s&OBR[c]]=(35,130,70); a[s&OBR[m]]=(215,205,170); a[s&OBR[m]&OBR[c]]=(225,180,70); a[s&OBR[o]]=(250,250,250); im=Image.fromarray(a); d=ImageDraw.Draw(im)
        for p,q,w in PTH+NPTH:
            for z in (p,q): u,v=px(*z); d.ellipse([u-w*K/2,v-w*K/2,u+w*K/2,v+w*K/2],fill=(60,60,60) if w<.4 else (255,255,255))
        (im.transpose(Image.FLIP_LEFT_RIGHT) if l else im).save(f'{sys.argv[3]}/podglad_{str_}.png')
print('\n'.join(wady[:30])); print('Pliki produkcyjne, wad:',len(wady)); sys.exit(1 if wady else 0)
