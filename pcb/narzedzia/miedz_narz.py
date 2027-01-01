"""Funkcje do rysowania miedzi ręcznej, wspólne dla miedz.py (ECU) i hmi/miedz_hmi.py: ścieżka od(), przelotki pr() i prs(), pole(), korytarz kor(), wielokąt st().
Wyniki: STREFY, ODC (ścieżki), PRZ (przelotki); POLA: środki pól lutowniczych z pliku płytki. Zasady opisane na początku miedz.py."""
from sciezki import *
import re, math
F,I2,I3,B='F.Cu','In2.Cu','In3.Cu','B.Cu'; PEL,TH='yes','thru_hole_only'   # połączenie pól: pełne / termiczne tylko w otworach
STREFY=[]; ODC=[]; PRZ=[]; POLA={}
def _pola():
    t=open(PLIK+'.kicad_pcb',encoding='utf-8').read()
    for b in re.split(r'(?=^  \(footprint )',t,flags=re.M)[1:]:
        r=re.search(r'fp_text reference "([^"]+)"',b)[1]; m=re.search(r'\n    \(at (\S+) (\S+?)(?: (\S+?))?\)',b); x,y,a=float(m[1])-60,float(m[2])-40,math.radians(float(m[3] or 0))
        for p in re.finditer(r'^    \(pad "?([^" ]*)"? \S+ \S+ \(at (\S+) (\S+?)(?: \S+?)?\)(.*?)(?=^    \(pad |\Z)',b,re.M|re.S):
            n=re.search(r'\(net \d+ "([^"]*)"\)',p[4]); u,v=float(p[2]),float(p[3]); POLA.setdefault(f'{r}.{p[1]}',(round(x+u*math.cos(a)+v*math.sin(a),4),round(y-u*math.sin(a)+v*math.cos(a),4),n[1] if n else ''))
_pola()
def pkt(p,net):
    if isinstance(p,str): x,y,n=POLA[p]; assert n==net,(p,n,net); return x,y
    return p
def lam(net,p):
    o=[]; skos=False
    for q in p:
        if q=='/': skos=True; continue
        x,y=pkt(q,net)
        if o:
            a,b=o[-1]; dx,dy=x-a,y-b; d=min(abs(dx),abs(dy)); sx,sy=math.copysign(d,dx),math.copysign(d,dy)
            if d>1e-6 and abs(abs(dx)-abs(dy))>1e-6: o.append((round(a+sx,4),round(b+sy,4)) if skos else (round(x-sx,4),round(y-sy,4)))
        o.append((x,y)); skos=False
    return o
def od(net,l,w,*p): ODC.append((net,l,w,lam(net,p)))
LUZNE=set()
def wyj(net,l,w,*p): LUZNE.add(len(ODC)); od(net,l,w,*p)   # wyjście, do którego dołącza się program; trasy.py skraca jego wolny koniec
def pr(net,*p): PRZ.extend((net,.6,.3)+pkt(q,net) for q in p)
def prs(net,*p): PRZ.extend((net,.5,.2)+pkt(q,net) for q in p)   # przelotka sygnałowa
def siatka(xs,ys): return [(x,y) for x in xs for y in ys]
def rz(a,k,n): return [round(a+k*i,3) for i in range(n)]
def st(n,net,l,pio,p,c=.2,pol=PEL): STREFY.append((n,net,l,pio,c,pol,p))
def pole(n,net,l,x0,y0,x1,y1,pio=30,c=.2): st(n,net,l,pio,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c)
def kor(n,net,l,w,*p,pio=30,c=.2):
    """korytarz stałej szerokości w wzdłuż łamanej"""
    q=lam(net,p); u=[]
    for (a,b),(e,f) in zip(q,q[1:]): d=math.hypot(e-a,f-b); u.append(((e-a)/d,(f-b)/d))
    L,R=[],[]
    for i,(x,y) in enumerate(q):
        a=u[max(i-1,0)]; b=u[min(i,len(u)-1)]; k=1+a[0]*b[0]+a[1]*b[1]; mx,my=-(a[1]+b[1])/k*w/2,(a[0]+b[0])/k*w/2
        L.append((round(x+mx,3),round(y+my,3))); R.append((round(x-mx,3),round(y-my,3)))
    st(n,net,l,pio,L+R[::-1],c)
def lancuch(net,l,w):
    p=sorted(k for k,v in POLA.items() if v[2]==net); assert len(p)==2,(net,p); od(net,l,w,*p)
