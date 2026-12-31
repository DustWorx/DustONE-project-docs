#!/usr/bin/env python3
"""Położenie widocznych oznaczeń elementów (sitodruk): obok własnego elementu, nigdy na polach lutowniczych, innych opisach ani liniach, wyraźnie bliżej niż przy obcym elemencie.
Gdy obok nie ma na to miejsca: w obrysie własnego elementu, między polami (po wlutowaniu zasłonięte, lista na końcu).
  opisy.py            szuka położeń i zapisuje je w opisy.txt oraz w DustONE-ECU.kicad_pcb (tekst pliku, format KiCad 7 bez zmian)
  opisy.py --sprawdz  tylko kontrola istniejącej płytki; błąd = kod 1
Uruchamiać w Pythonie KiCad (moduł pcbnew). Kolejność: po przestaw.py albo buduj.py (buduj.py czyta opisy.txt)."""
from sciezki import *
import pcbnew as E, numpy as N, re, sys, math, random
PCB=PROJ+'/DustONE-ECU.kicad_pcb'; TXT=NARZ+'/opisy.txt'; X0,Y0=60.0,40.0; W,H=80.0,112.0
ODST_POLE,ODST_LINIA,ODST_OPIS,ODST_KRAW,ODST_KORPUS=.12,.10,.30,.30,.05; ZASIEG=4.0      # mm: opis od odsłoniętego pola, od linii, od innego opisu, od krawędzi płytki, od korpusu
# ustawione ręcznie: x, y środka, kąt, wysokość. Rząd diod co 3,05 mm jest ciaśniejszy niż napisy; F1101 obok nie ma miejsca bliżej niż przy D1102
RECZNE={'D5151':(46.5,92.15,0,.7),'D5155':(50.32,84.97,0,.7),'D5152':(39.5,92.15,0,.7),'D5154':(30.9,84.8,0,.7),'D5156':(53.9,92.1,0,.7),'D5153':(43.0,92.15,0,.7),'D5157':(34.35,84.8,0,.7),'D5158':(37.8,84.8,0,.7),'F1101':(44.4,81.7,0,.8),'J8101':(69.8,99.5,0,.8),'U3405':(76.97,41.7,90,.7),'U3403':(76.97,45.8,90,.7)}
STRONY={'F':(E.F_SilkS,E.F_Mask,E.F_Fab,E.F_CrtYd,E.F_Cu),'B':(E.B_SilkS,E.B_Mask,E.B_Fab,E.B_CrtYd,E.B_Cu)}
def obrys(it,l,c=0.0):
    s=E.SHAPE_POLY_SET(); it.TransformShapeToPolygon(s,l,int(c*1e6),5000,E.ERROR_OUTSIDE); return s
def ramka(s): b=s.BBox(); return (b.GetLeft()/1e6-X0,b.GetTop()/1e6-Y0,b.GetRight()/1e6-X0,b.GetBottom()/1e6-Y0)
def wsp(a,b): return min(a[2],b[2])-max(a[0],b[0]),min(a[3],b[3])-max(a[1],b[1])
def nach(a,b,o=0.0): x,y=wsp(a,b); return x>-o and y>-o
def pole(a,b,o=0.0): x,y=wsp(a,b); return max(0,x+o)*max(0,y+o)
def razem_nigdy(a,b): x,y=wsp(a,b); return x>1 and y>1   # element B/C w obrysie elementu wersji A (Q3501/C3101, R3501/C3102): zasłania opis tylko tam, gdzie go nie potrzeba
def tekst_wid(t,l): return isinstance(t,E.PCB_TEXT) and t.GetLayer()==l and t.IsVisible()
def przeszkody(b,s):
    """prostokąty na stronie s: pola (z odsłonięciem maski), otwory, linie, stałe opisy, korpusy; ruchome opisy osobno"""
    S,M,FAB,CY,CU=STRONY[s]; pola,linie,stale,korp,ruch=[],[],[],[],{}
    for f in b.GetFootprints():
        r=f.GetReference(); kb=[]
        for p in f.Pads():
            if p.IsOnLayer(M) or p.GetDrillSize().x: pola.append((r,ramka(obrys(p,M if p.IsOnLayer(M) else CU,p.GetSolderMaskExpansion(M)/1e6 if p.IsOnLayer(M) else 0))))
        for g in f.GraphicalItems():
            if isinstance(g,E.PCB_TEXT):
                if tekst_wid(g,S): stale.append((r,ramka(obrys(g,S))))
            elif g.GetLayer()==S:
                if g.GetShape()==E.SHAPE_T_CIRCLE and r[0]=='H': c=g.GetRadius()/1e6+.06; q=g.GetCenter(); linie.append((r,(q.x/1e6-X0-c,q.y/1e6-Y0-c,q.x/1e6-X0+c,q.y/1e6-Y0+c)))
                elif g.GetShape()==E.SHAPE_T_SEGMENT: linie+=odcinki(r,g)
                else: linie.append((r,ramka(obrys(g,S))))
            elif g.GetLayer()==FAB and g.GetShape()!=E.SHAPE_T_CIRCLE: kb.append(ramka(obrys(g,FAB)))
        if kb: korp.append((r,(min(q[0] for q in kb),min(q[1] for q in kb),max(q[2] for q in kb),max(q[3] for q in kb))))
        t=f.Reference()
        if tekst_wid(t,S): ruch[r]=(f,t)
        if tekst_wid(f.Value(),S): stale.append((r,ramka(obrys(f.Value(),S))))
    for g in b.GetDrawings():
        if g.GetLayer()!=S: continue
        if isinstance(g,E.PCB_TEXT): stale.append(('płytka',ramka(obrys(g,S))))
        elif g.GetShape()==E.SHAPE_T_RECT:
            x0,y0,x1,y1=ramka(obrys(g,S)); w=g.GetWidth()/1e6
            linie+=[('ramka',q) for q in ((x0,y0,x1,y0+w),(x0,y1-w,x1,y1),(x0,y0,x0+w,y1),(x1-w,y0,x1,y1))]
        elif g.GetShape()==E.SHAPE_T_POLY:   # ramka wielokątna: każdy bok osobno
            c=g.GetPolyShape().Outline(0); w=g.GetWidth()/2e6; k=[(c.CPoint(i).x/1e6-X0,c.CPoint(i).y/1e6-Y0) for i in range(c.PointCount())]
            linie+=[('ramka',(min(a[0],d[0])-w,min(a[1],d[1])-w,max(a[0],d[0])+w,max(a[1],d[1])+w)) for a,d in zip(k,k[1:]+k[:1])]
        else: linie.append(('płytka',ramka(obrys(g,S))))
    return pola,linie,stale,korp,ruch
def odcinki(r,g):   # linia ukośna jako krótkie kawałki, żeby nie zajmowała całego prostokąta
    a,c=g.GetStart(),g.GetEnd(); w=g.GetWidth()/2e6; ax,ay,cx,cy=a.x/1e6-X0,a.y/1e6-Y0,c.x/1e6-X0,c.y/1e6-Y0
    n=1 if abs(ax-cx)<.01 or abs(ay-cy)<.01 else max(1,int(math.hypot(cx-ax,cy-ay)/.3)); o=[]
    for i in range(n):
        p,q=(ax+(cx-ax)*i/n,ay+(cy-ay)*i/n),(ax+(cx-ax)*(i+1)/n,ay+(cy-ay)*(i+1)/n); o.append((r,(min(p[0],q[0])-w,min(p[1],q[1])-w,max(p[0],q[0])+w,max(p[1],q[1])+w)))
    return o
def krawedz(b):
    o=[]
    for g in b.GetDrawings():
        if g.GetLayer()==E.Edge_Cuts: o.append(ramka(obrys(g,E.Edge_Cuts)))
    return o
def wyciecie(kr):   # wycięcie pod USB: prostokąt przy górnym boku
    p=[k for k in kr if k[1]>.3 and k[3]<8 and 3<k[0]<W-3]; return (min(k[0] for k in p),0,max(k[2] for k in p),max(k[3] for k in p)) if p else None
def szukaj(b,s,kr):
    pola,linie,stale,korp,ruch=przeszkody(b,s); K=dict(korp); WYC=wyciecie(kr)
    def wymiar(t,kat,h):
        t.SetTextSize(E.VECTOR2I(int(h*1e6),int(h*1e6))); t.SetTextAngleDegrees(kat); t.SetPosition(E.VECTOR2I(0,0)); q=ramka(obrys(t,STRONY[s][0])); return (q[0]+X0,q[1]+Y0,q[2]+X0,q[3]+Y0)
    tab=lambda L,o: N.array([(p[0]-o,p[1]-o,p[2]+o,p[3]+o) for _,p in L]).reshape(-1,4)
    PRZ=N.vstack([tab(pola,ODST_POLE),tab(linie,ODST_LINIA),tab(stale,ODST_OPIS)]); KO=tab(korp,0); KN=N.array([r for r,_ in korp]); Z_OPISEM=N.array([r in ruch for r,_ in korp])
    def odl(q,k): return N.hypot(N.maximum(N.maximum(k[...,0]-q[...,2],q[...,0]-k[...,2]),0),N.maximum(N.maximum(k[...,1]-q[...,3],q[...,1]-k[...,3]),0))
    kand={}
    for r,(f,t) in ruch.items():
        obce=N.array([n!=r and not(r in K and razem_nigdy(q,K[r])) for n,q in korp]); PR=N.vstack([PRZ,KO[obce]+N.array([-1,-1,1,1])*ODST_KORPUS])
        fb=[p for q,p in pola if q==r]+([K[r]] if r in K else []); k=N.array((min(p[0] for p in fb),min(p[1] for p in fb),max(p[2] for p in fb),max(p[3] for p in fb))); mx,my=(k[0]+k[2])/2,(k[1]+k[3])/2; L=[]
        for h in (.8,.7):
            for kat in (0,90):
                m=wymiar(t,kat,h); w2,h2=(m[2]-m[0])/2,(m[3]-m[1])/2; ox,oy=(m[0]+m[2])/2,(m[1]+m[3])/2
                x,y=N.meshgrid(N.arange(k[0]-w2-ZASIEG,k[2]+w2+ZASIEG,.15),N.arange(k[1]-h2-ZASIEG,k[3]+h2+ZASIEG,.15)); x,y=x.ravel(),y.ravel(); q=N.stack((x-w2,y-h2,x+w2,y+h2),1)
                d=odl(q,k); ok=(d<=ZASIEG)&(q[:,0]>=ODST_KRAW)&(q[:,1]>=ODST_KRAW)&(q[:,2]<=W-ODST_KRAW)&(q[:,3]<=H-ODST_KRAW)
                if WYC: ok&=~((q[:,2]>WYC[0]-ODST_KRAW)&(q[:,0]<WYC[2]+ODST_KRAW)&(q[:,1]<WYC[3]+ODST_KRAW))
                q,d,x,y=q[ok],d[ok],x[ok],y[ok]
                if not len(q): continue
                a=(q[:,0].min(),q[:,1].min(),q[:,2].max(),q[:,3].max()); P=PR[(PR[:,2]>a[0])&(PR[:,0]<a[2])&(PR[:,3]>a[1])&(PR[:,1]<a[3])]; w=K.get(r)
                ok=~((q[:,None,2]>P[None,:,0])&(q[:,None,0]<P[None,:,2])&(q[:,None,3]>P[None,:,1])&(q[:,None,1]<P[None,:,3])).any(1); wsr=N.zeros(len(q),bool)
                if w:
                    wsr=(q[:,0]>=w[0])&(q[:,1]>=w[1])&(q[:,2]<=w[2])&(q[:,3]<=w[3]); ok&=wsr|~((q[:,2]>w[0]-ODST_KORPUS)&(q[:,0]<w[2]+ODST_KORPUS)&(q[:,3]>w[1]-ODST_KORPUS)&(q[:,1]<w[3]+ODST_KORPUS))
                q,d,x,y,wsr=q[ok],d[ok],x[ok],y[ok],wsr[ok]
                if not len(q): continue
                o=odl(q[:,None,:],KO[None,:,:]); o1=N.where(obce&Z_OPISEM,o,9).min(1); o2=N.where(obce&~Z_OPISEM,o,9).min(1)   # sąsiad z opisem i sąsiad bez opisu (R, C, SOT-23)
                c=N.stack((x,y,x,y),1); dc=odl(c,k); oc=N.where(obce&Z_OPISEM,odl(c[:,None,:],KO[None,:,:]),9).min(1)   # środek opisu: przy swoim, nie przy sąsiedzie w rzędzie
                koszt=2*d+8*N.maximum(0,dc-oc+.3)*~wsr+N.where(wsr,3.5,5*N.maximum(0,d-o1+.5)+1.5*N.maximum(0,d-o2+.2))+(.6 if kat else 0)+(1.2 if h<.8 else 0)+N.minimum(abs(x-mx)/(k[2]-k[0]),abs(y-my)/(k[3]-k[1]))+.05*N.hypot(x-mx,y-my)
                L+=[(float(koszt[n]),h,kat,round(float(x[n]-ox),3),round(float(y[n]-oy),3),tuple(map(float,q[n]))) for n in N.argsort(koszt)[:300]]
        kand[r]=sorted(L)[:500]
        if r in RECZNE: x,y,kat,h=RECZNE[r]; m=wymiar(t,kat,h); kand[r]=[(0.,h,kat,x,y,(m[0]+x,m[1]+y,m[2]+x,m[3]+y))]
    # układanie: nowe miejsce dla jednego opisu, wyrzucone przez niego opisy szukają następnego; zostaje układ tańszy
    BRAK=100.0; R=random.Random(1); naz=sorted(kand,key=lambda r:len(kand[r])); kol=lambda a,b:nach(a[5],b[5],ODST_OPIS)
    def wstaw(w,r):
        for q in kand[r]:
            if not any(kol(q,p) for p in w.values()): w[r]=q; return
    cena=lambda w:sum(q[0] for q in w.values())+BRAK*(len(naz)-len(w)); w={}
    for r in naz:
        if r in RECZNE: w[r]=kand[r][0]
    for r in naz:
        if r not in w: wstaw(w,r)
    naz2=[r for r in naz if r not in RECZNE]
    best=cena(w)
    for n in range(3000):
        r=R.choice([x for x in naz2 if x not in w] or naz2) if n%3 else R.choice(naz2)
        if not kand[r]: continue
        q=kand[r][min(int(R.expovariate(.05)),len(kand[r])-1)]; v={a:p for a,p in w.items() if a!=r and not kol(q,p)}; v[r]=q
        if any(a in w and a not in v for a in RECZNE): continue
        wyrz=[a for a in naz if a not in v]; R.shuffle(wyrz)
        for a in wyrz: wstaw(v,a)
        c=cena(v)
        if c<=best: best,w=c,v
    print('koszt',round(best,1),'najdroższe:',', '.join(f'{r} {w[r][0]:.1f}' for r in sorted(w,key=lambda r:-w[r][0])[:8]))
    return w,[r for r in naz if r not in w]
def sprawdz(b,kr):
    zle=[]; pod=[]; WYC=wyciecie(kr)
    for s in 'FB':
        pola,linie,stale,korp,ruch=przeszkody(b,s); T=[(r,ramka(obrys(t,STRONY[s][0]))) for r,(f,t) in ruch.items()]+[(n+' (stały)',q) for n,q in stale]
        for i,(r,q) in enumerate(T):
            p=[n for n,x in pola if nach(q,x)]; o=[n for n,x in T[i+1:] if nach(q,x)]; l=[n for n,x in linie if nach(q,x)]; w=dict(korp).get(r); k=[n for n,x in korp if nach(q,x) and '(stały)' not in r and n!=r and not(w and razem_nigdy(x,w))]
            if w and nach(q,w): (pod if q[0]>=w[0]-.01 and q[1]>=w[1]-.01 and q[2]<=w[2]+.01 and q[3]<=w[3]+.01 else k).append(r)
            if p or o or l or k or WYC and nach(q,WYC) or q[0]<0 or q[1]<0 or q[2]>W or q[3]>H: zle.append((s,r,'pola:',sorted(set(p)),'opisy:',o,'linie:',sorted(set(l)),'pod elementem:',k))
        print('góra' if s=='F' else 'spód','opisów:',len(T),'w tym oznaczeń elementów:',len(ruch))
    print('w obrysie własnego elementu, między polami:',' '.join(pod) or 'brak'); return zle
def wpisz(wyn):
    """położenia do tekstu płytki; w pliku pozycja opisu jest względem footprintu, w jego obróconym układzie"""
    t=open(PCB,encoding='utf-8',newline='').read(); cz=re.split(r'(?=^  \(footprint )',t,flags=re.M)
    for i,bl in enumerate(cz):
        m=re.search(r'\(fp_text reference "([^"]+)" \(at [^)]*\) \(layer "([FB])\.SilkS"\)( hide)?\n        \(effects \(font \(size [^)]+\) \(thickness [^)]+\)\)',bl)
        if not m or m[1] not in wyn: continue
        r=m[1]; x,y,kat,h=wyn[r]; a=re.search(r'\n    \(at (\S+) (\S+?)(?: (\S+?))?\)',bl); dx,dy=X0+x-float(a[1]),Y0+y-float(a[2]); fi=math.radians(float(a[3] or 0))
        lx,ly=dx*math.cos(fi)-dy*math.sin(fi),dx*math.sin(fi)+dy*math.cos(fi); n=lambda v:'0' if abs(v)<5e-7 else f'{v:.4f}'.rstrip('0').rstrip('.')
        cz[i]=bl[:m.start()]+f'(fp_text reference "{r}" (at {n(lx)} {n(ly)}{" "+n(kat) if kat else ""}) (layer "{m[2]}.SilkS"){m[3] or ""}\n        (effects (font (size {h:g} {h:g}) (thickness {h*.15:g}))'+bl[m.end():]
    open(PCB,'w',encoding='utf-8',newline='').write(''.join(cz))
if __name__=='__main__':
    b=E.LoadBoard(PCB); kr=krawedz(b)
    if '--sprawdz' not in sys.argv:
        wyn={}
        for s in 'FB':
            w,brak=szukaj(b,s,kr); print('góra' if s=='F' else 'spód','rozmieszczone:',len(w),'bez miejsca:',brak)
            for r,q in w.items(): wyn[r]=(q[3],q[4],q[2],q[1])
        open(TXT,'w',encoding='utf-8',newline='\n').write('# oznaczenie x y kąt wysokość [mm] — środek opisu względem lewego górnego narożnika płytki; plik tworzy opisy.py\n'+''.join(f'{r} {x:g} {y:g} {k:g} {h:g}\n' for r,(x,y,k,h) in sorted(wyn.items())))
        wpisz(wyn); b=E.LoadBoard(PCB)
        for f in b.GetFootprints():   # odczyt z pliku musi dać to samo miejsce
            r=f.GetReference()
            if r in wyn:
                c=f.Reference().GetPosition(); x,y,k,h=wyn[r]; assert abs(c.x/1e6-X0-x)<.002 and abs(c.y/1e6-Y0-y)<.002,(r,c.x/1e6-X0,c.y/1e6-Y0,x,y)
    zle=sprawdz(b,kr)
    for z in zle: print('  BŁĄD',*z)
    print('Opisy: bez kolizji.' if not zle else f'Opisy z kolizją: {len(zle)}'); sys.exit(bool(zle))
