#!/usr/bin/env python3
"""trasy_szycie.py dane.json trasy.txt [co_ile_mm] — przelotki masy po poprowadzeniu ścieżek (dane.json: płytka z trasy.txt i wypełnionymi polami).
1. Każda wyspa wylewki GND albo GND_USB i każde pole masy bez połączenia z płaszczyznami In1 i In4 dostaje własną przelotkę 0,5/0,2 mm: w wyspie albo krótką ścieżką z pola; gdy nie ma na nią miejsca, ścieżkę do 5 mm do sąsiedniej masy.
2. Wylewka jest zszywana z płaszczyznami przelotkami 0,6/0,3 mm co ok. 6 mm, tylko tam, gdzie jest na nie miejsce. Wynik dopisuje do trasy.txt; czego nie da się dołączyć, wypisuje."""
import json,sys,math,numpy as np
from sciezki import PLYTA,ROZMIAR,PLASZCZYZNY
D=json.load(open(sys.argv[1],encoding='utf-8')); CO=float(sys.argv[3]) if len(sys.argv)>3 else 6.
KL=D['klasy']; ODST={'WN':3.0,'WN_250V':1.5,'USB_IZO':4.0}; P=D['pady']; WAR=(0,2,3,4) if PLYTA=='ECU' else (0,3); MASY=('GND','GND_USB') if PLYTA=='ECU' else ('GND',)
TAB={}
def tab(g):   # wielokąt jako tablice (boki), zapamiętane
    k=id(g)
    if k not in TAB: a=np.array(g,float); TAB[k]=(a,np.roll(a,1,axis=0),g)
    return TAB[k]
def wsr(p,g):
    a,b,_=tab(g); y=(a[:,1]>p[1])!=(b[:,1]>p[1])
    if not y.any(): return False
    a,b=a[y],b[y]; return bool(np.count_nonzero(p[0]<(b[:,0]-a[:,0])*(p[1]-a[:,1])/(b[:,1]-a[:,1])+a[:,0])%2)
def wierzch(e,q):   # wierzchołki wielokąta e w prostokącie q
    a=tab(e)[0]; return a[(a[:,0]>=q[0])&(a[:,0]<=q[2])&(a[:,1]>=q[1])&(a[:,1]<=q[3])]
def odl(a,B):   # odległość odcinka a od tablicy odcinków B
    ax,ay,bx,by=a; cx,cy,dx,dy=B[:,0],B[:,1],B[:,2],B[:,3]
    def p(px,py,x0,y0,x1,y1): ux,uy=x1-x0,y1-y0; t=np.clip(((px-x0)*ux+(py-y0)*uy)/np.maximum(ux*ux+uy*uy,1e-12),0,1); return np.hypot(px-x0-t*ux,py-y0-t*uy)
    m=np.minimum(np.minimum(p(cx,cy,ax,ay,bx,by),p(dx,dy,ax,ay,bx,by)),np.minimum(p(ax,ay,cx,cy,dx,dy),p(bx,by,cx,cy,dx,dy)))
    f=lambda ox,oy,px,py,qx,qy:(px-ox)*(qy-oy)-(py-oy)*(qx-ox)
    return np.where((f(ax,ay,bx,by,cx,cy)*f(ax,ay,bx,by,dx,dy)<0)&(f(cx,cy,dx,dy,ax,ay)*f(cx,cy,dx,dy,bx,by)<0),0,m)
boki=lambda g:[(*a,*b) for a,b in zip(g,g[1:]+g[:1])]
def zbuduj(net):   # przeszkody dla miedzi sieci `net`: odcinki z połową szerokości i wymaganym odstępem (osobno od przelotki i od ścieżki)
    A={}; o=lambda n,b:max(b,ODST.get(KL.get(net),0),ODST.get(KL.get(n),0))
    for l in WAR:
        L=[]
        for p in P:
            if p['npth']: r=max(p['drill'])/2; L.append((p['x'],p['y'],p['x'],p['y'],0,*((4.,4.) if p['ref'][0]=='H' else (r+.5,r+.5)))); continue
            if p['net']!=net and (l in p['lay'] or p['drill'][0]>0):
                for g in p['poly']: L+=[(*q,0,o(p['net'],.2 if p['ref']=='U1201' else .15),o(p['net'],.2)) for q in boki(g)]
        L+=[(*t['a'],*t['b'],t['w']/2,*[o(t['n'],.05+.15 if t['n'].startswith('KILL') else .15)]*2) for t in D['seg'] if t['l']==l and t['n']!=net]
        L+=[(*v['p'],*v['p'],v['d']/2,*[o(v['n'],.15)]*2) for v in D['via'] if v['n']!=net]
        for z in D['wyp']:
            if z['l']==l and z['n']!=net: L+=[(*q,0,*[o(z['n'],.2)]*2) for q in boki(z['poly'])]
        L+=[(*q,0,.5,.5) for q in boki(D['kraw'])]
        for z in D['strefy']:
            if z['rule'] and (z['nt'] or z['nv']) and l in z['lay']: L+=[(*q,0,.03 if z['nv'] else -9,.03 if z['nt'] else -9) for q in boki(z['poly'])]
        A[l]=np.array(L)
    return A
OTW=[(p['x'],p['y'],max(p['drill'])/2) for p in P if p['drill'][0]>0]+[(*v['p'],v['h']/2) for v in D['via']]
GX,GY=np.meshgrid(np.arange(ROZMIAR[0]*10+1)*.1,np.arange(ROZMIAR[1]*10+1)*.1)   # mapa miejsca na przelotkę, siatka 0,1 mm
def okno(x0,y0,x1,y1): return slice(max(0,int(y0*10)),max(0,int(y1*10)+2)),slice(max(0,int(x0*10)),max(0,int(x1*10)+2))
def wypelnij(M,g,v):   # punkty siatki wewnątrz wielokąta, bok po boku tylko w wierszach, które bok przecina
    w=okno(min(c[0] for c in g),min(c[1] for c in g),max(c[0] for c in g),max(c[1] for c in g)); X,Y=GX[w],GY[w]; q=np.zeros(X.shape,bool)
    if not q.size: return
    y=Y[:,0]; x=X[0]
    for a,b in zip(g,g[1:]+g[:1]):
        if a[1]==b[1]: continue
        i,j=np.searchsorted(y,[min(a[1],b[1]),max(a[1],b[1])],side='left')
        if i<j: q[i:j]^=x[None,:]<((b[0]-a[0])*(y[i:j]-a[1])/(b[1]-a[1])+a[0])[:,None]
    M[w]=np.where(q,v,M[w])
def odsun(Z,a,r):   # Z: zapas w mm wokół środka przelotki; r: połowa szerokości przeszkody i wymagany odstęp
    if r<-1: return
    R=r+.31; w=okno(min(a[0],a[2])-R,min(a[1],a[3])-R,max(a[0],a[2])+R,max(a[1],a[3])+R); X,Y=GX[w],GY[w]; ux,uy=a[2]-a[0],a[3]-a[1]; k=np.clip(((X-a[0])*ux+(Y-a[1])*uy)/max(ux*ux+uy*uy,1e-12),0,1); np.minimum(Z[w],np.hypot(X-a[0]-k*ux,Y-a[1]-k*uy)-r,out=Z[w])
def zapas(net,A):   # zapas miedzi i zapas otworu, wspólne dla obu wielkości przelotek
    M=np.full(GX.shape,-1.); O=np.full(GX.shape,9.)
    for z in PLANY[net]: wypelnij(M,z['poly'],9.)
    for q in {tuple(np.round(q[:6],4)) for l in WAR for q in A[l]}: odsun(M,q[:4],q[4]+q[5])
    for x,y,r in OTW: odsun(O,(x,y,x,y),r+.25)
    for z in D['strefy']:
        if z['rule'] and z['nv']: wypelnij(M,z['poly'],-1.)
    for p in P:   # nie na polu i nie w masce tuż przy polu
        for g in p['poly']:
            if p['net']==net or p['npth']:
                for q in boki(g): odsun(M,q,.1)
            wypelnij(M,g,-1.)
    for z in D['wyp']:
        if z['n']!=net and z['l'] in WAR: wypelnij(M,z['poly'],-1.)
    return M,O
ZP={}; MP={}
def moze(net,A,x,y,d,h):   # przelotka d/h w punkcie (x,y)
    if net not in ZP: ZP[net]=zapas(net,A)
    if (net,d) not in MP: MP[net,d]=(ZP[net][0]>=d/2-1e-4)&(ZP[net][1]>=h/2-1e-4)
    return 0<x<ROZMIAR[0] and 0<y<ROZMIAR[1] and bool(MP[net,d][round(y*10),round(x*10)])
def otwor(x,y,h):
    OTW.append((x,y,h/2))
    for M,O in ZP.values(): odsun(O,(x,y,x,y),h/2+.25)
    for n,d in MP: MP[n,d]=(ZP[n][0]>=d/2-1e-4)&(ZP[n][1]>=(.15 if d>.55 else .1)-1e-4)
LOK={}
def sciezka(net,A,l,a,b,w):   # tylko przeszkody z kratki 5 mm wokół początku i końca
    k=(net,l,int(a[0]/5),int(a[1]/5))
    if k not in LOK:
        x0,y0=k[2]*5-8,k[3]*5-8; T=A[l]; LOK[k]=T[(np.maximum(T[:,0],T[:,2])>=x0)&(np.minimum(T[:,0],T[:,2])<=x0+21)&(np.maximum(T[:,1],T[:,3])>=y0)&(np.minimum(T[:,1],T[:,3])<=y0+21)]
    T=LOK[k]; return (odl((*a,*b),T)-T[:,4]-T[:,6]).min()>=w/2-1e-4
nowe=[]; brak=[]
def przy_polach(net,A):
    """HMI: każde pole masy elementu ma własną przelotkę tuż obok, w osi pola (krótka droga do płaszczyzny, IPC-2221B i noty producentów układów); najpierw 0,6/0,3, w ciasnych miejscach 0,5/0,2 mm"""
    moze(net,A,1,1,.5,.2); M,O=ZP[net]; gv=[(*v['p'],v['d']/2) for v in D['via'] if v['n']==net]+[(p['x'],p['y'],1) for p in P if p['net']==net and p['drill'][0]>0]; ile=0; bez=[]
    sr={r:(sum(p['x'] for p in q)/len(q),sum(p['y'] for p in q)/len(q),len(q)) for r in {p['ref'] for p in P} for q in [[p for p in P if p['ref']==r]]}
    for p in sorted((p for p in P if p['net']==net and p['drill'][0]==0 and p['poly'] and p['w']*p['h']<6),key=lambda p:(p['ref'],p['num'])):
        X=[c[0] for g in p['poly'] for c in g]; Y=[c[1] for g in p['poly'] for c in g]; x0,x1,y0,y1=min(X),max(X),min(Y),max(Y); l=p['lay'][0]; cx,cy,n=sr[p['ref']]
        if any(math.hypot(max(x0-a,0,a-x1),max(y0-b,0,b-y1))<r+.6 and sciezka(net,A,l,(p['x'],p['y']),(a,b),.2) for a,b,r in gv): continue
        dx,dy=p['x']-cx,p['y']-cy; u=((1 if dx>0 else -1),0) if abs(dx)>abs(dy) else (0,(1 if dy>0 else -1)); kier=[u,(u[1],u[0]),(-u[1],-u[0]),(-u[0],-u[1])] if n<=6 else [(-u[0],-u[1]),u]
        kand=[]
        for i,(a,b) in enumerate(kier):
            pol=(x1-x0)/2 if a else (y1-y0)/2
            for d,h,kara in ((.6,.3,0),(.5,.2,.35)):
                for k in range(16):
                    for s in range(-8,9):
                        e=pol+d/2+.1+.05*k; kand.append((i*.5+kara+.05*k+.08*abs(s),round(p['x']+a*e+(s*.05 if b else 0),3),round(p['y']+b*e+(s*.05 if a else 0),3),d,h))
        for _,x,y,d,h in sorted(kand):
            i,j=round(y*10),round(x*10)
            if not(0<i<M.shape[0] and 0<j<M.shape[1]): continue
            e=math.hypot(x-j*.1,y-i*.1)
            if M[i,j]<d/2+e-1e-4 or O[i,j]<h/2+e-1e-4 or not sciezka(net,A,l,(p['x'],p['y']),(x,y),.25): continue
            nowe.append(('V',net,x,y,d,h)); otwor(x,y,h); gv.append((x,y,d/2)); ile+=1; break
        else: bez.append(f"{p['ref']}.{p['num']}")
    print('przelotki przy polach masy',ile,'bez własnej:',*bez)
    for q in nowe: D['via'].append({'n':q[1],'p':[q[2],q[3]],'d':q[4],'h':q[5]})
    return len(nowe)
PLANY={n:[z for z in D['wyp'] if z['n']==n and z['l'] in PLASZCZYZNY] for n in MASY}
for net in MASY:
    A=zbuduj(net)
    wlasne=przy_polach(net,A) if PLYTA!='ECU' else 0
    W=[z for z in D['wyp'] if z['n']==net and z['l'] in WAR]; el=[('w',z) for z in W]+[('p',p) for p in P if p['net']==net]+[('s',s) for s in D['seg'] if s['n']==net]+[('v',v) for v in D['via'] if v['n']==net]
    R=list(range(len(el)+1)); K=len(el)   # K = płaszczyzny
    def zn(i):
        while R[i]!=i: R[i]=R[R[i]]; i=R[i]
        return i
    def lacz(i,j): R[zn(i)]=zn(j)
    pud=[]
    for t,e in el:
        q=e['poly'] if t=='w' else [c for g in e['poly'] for c in g] if t=='p' else [e['a'],e['b']] if t=='s' else [e['p']]; m=e['w']/2 if t=='s' else e['d']/2 if t=='v' else 0
        pud.append((min(c[0] for c in q)-m,min(c[1] for c in q)-m,max(c[0] for c in q)+m,max(c[1] for c in q)+m))
    war=lambda t,e:set(WAR) if t=='v' or t=='p' and e['drill'][0]>0 else set(e['lay']) if t=='p' else {e['l']}
    def styk(a,b):
        (t,e),(u,f)=a,b
        if t=='v' and u!='v' or t=='s' and u in 'wp' or t=='p' and u=='w': return styk(b,a)
        if t=='w':
            if u=='w': return False
            if u=='p': return not(f['ref']=='J8101' and 'WYL' in e['name']) and (PLYTA!='ECU' and wsr((f['x'],f['y']),e['poly']) or any(wsr(c,e['poly']) for g in f['poly'] for c in g) or any(wsr(c,g) for g in f['poly'] for c in wierzch(e['poly'],(f['x']-9,f['y']-9,f['x']+9,f['y']+9))))
            return any(wsr(c,e['poly']) for c in ((f['a'],f['b']) if u=='s' else (f['p'],)))
        if t=='p': return False if u=='p' else any(wsr(c,g) for c in ((f['a'],f['b']) if u=='s' else (f['p'],)) for g in e['poly'])
        if t=='s': return odl((*e['a'],*e['b']),np.array([(*f['a'],*f['b']) if u=='s' else (*f['p'],*f['p'])]))[0]<(f['w'] if u=='s' else f['d'])/2
        return False
    for i,(t,e) in enumerate(el):
        if t=='v' or t=='p' and e['drill'][0]>0: lacz(i,K)
        for j in range(i):
            if pud[i][0]<=pud[j][2] and pud[j][0]<=pud[i][2] and pud[i][1]<=pud[j][3] and pud[j][1]<=pud[i][3] and zn(i)!=zn(j) and war(t,e)&war(*el[j]) and styk((t,e),el[j]): lacz(i,j)
    gr={}
    for i in range(K):
        if zn(i)!=zn(K): gr.setdefault(zn(i),[]).append(i)
    n0=len(nowe); pol=0; ZAS=5.; cele=[((e['x'],e['y']),None if e['drill'][0]>0 else e['lay'][0]) if t=='p' else (tuple(e['p']),None) for i,(t,e) in enumerate(el) if t in 'pv' and zn(i)==zn(K)]
    for g in gr.values():
        pola=[el[i][1] for i in g if el[i][0]=='p']; ok=False
        if not pola: continue
        for d,h in ((.6,.3),(.5,.2)):   # w wyspie, najbliżej pola
            kand=[]
            for i in g:
                if el[i][0]!='w': continue
                x0,y0,x1,y1=pud[i]; po=el[i][1]['poly']
                moze(net,A,1,1,d,h); w=okno(x0,y0,x1,y1); X,Y=GX[w][MP[net,d][w]],GY[w][MP[net,d][w]]
                if len(X):
                    c=np.min([np.hypot(X-p['x'],Y-p['y']) for p in pola],axis=0); kand+=[(float(c[k]),round(float(X[k]),1),round(float(Y[k]),1),po) for k in np.argsort(c)[:4000] if c[k]<8]
            for c,x,y,po in sorted(kand,key=lambda k:k[0]):
                if wsr((x,y),po) and moze(net,A,x,y,d,h): nowe.append(('V',net,x,y,d,h)); otwor(x,y,h); ok=True; break
            if ok: break
        if not ok:   # krótka ścieżka z pola: prosta albo z jednym załamaniem 45°
            kand=[]
            for p in pola:
                if p['drill'][0]>0: continue
                c=(p['x'],p['y'])
                for a in range(8):
                    ux,uy=round(math.cos(a*math.pi/4)),round(math.sin(a*math.pi/4))
                    for i in range(0,101):
                        m=(round(c[0]+ux*i*.025,4),round(c[1]+uy*i*.025,4))
                        for s in (-1,0,1):
                            vx,vy=round(math.cos((a+s)*math.pi/4)),round(math.sin((a+s)*math.pi/4))
                            for k in range(1,26 if s else 2):
                                e=(round(m[0]+vx*k*.1,4),round(m[1]+vy*k*.1,4))
                                if max(abs(e[0]*10-round(e[0]*10)),abs(e[1]*10-round(e[1]*10)))>.01: continue
                                kand.append((math.dist(c,m)+math.dist(m,e),c,m,e,p['lay'][0]))
            wid=set()
            for dl,c,m,e,l in sorted(kand):
                if dl>3.5: break
                if (e,'v') in wid: continue
                if not moze(net,A,*e,.5,.2): wid.add((e,'v')); continue
                w=next((w for w in (.3,.2,.15) if all(a==b or sciezka(net,A,l,a,b,w) for a,b in ((c,m),(m,e)))),None)
                if w: nowe+=[('S',net,l,*a,*b,w) for a,b in ((c,m),(m,e)) if a!=b]+[('V',net,*e,.5,.2)]; otwor(*e,.2); ok=True; break
        if not ok:   # krótka ścieżka do sąsiedniej przelotki albo pola, które już mają masę
            kand=[]
            for p in pola:
                if p['drill'][0]>0: continue
                c=(p['x'],p['y']); l=p['lay'][0]
                for q in cele:
                    if q[1] is not None and q[1]!=l: continue
                    dx,dy=q[0][0]-c[0],q[0][1]-c[1]; ax,ay=abs(dx),abs(dy); sx,sy=(1 if dx>0 else -1),(1 if dy>0 else -1); s=min(ax,ay); pr=max(ax,ay)-s
                    if max(ax,ay)>ZAS: continue
                    for k in range(int(max(pr,.001)/.1)+2):   # prosto, skos, prosto
                        u=min(pr,k*.1); m1=(c[0]+(sx*u if ax>ay else 0),c[1]+(0 if ax>ay else sy*u)); m2=(m1[0]+sx*s,m1[1]+sy*s); kand.append((pr+1.414*s+.01*(0<u<pr),l,[c,m1,m2,q[0]]))
                    for k in range(1,int(s/.1)+1):   # skos, prosto, skos
                        u=min(s,k*.1); m1=(c[0]+sx*u,c[1]+sy*u); m2=(m1[0]+(sx*pr if ax>ay else 0),m1[1]+(0 if ax>ay else sy*pr)); kand.append((pr+1.414*s+.02,l,[c,m1,m2,q[0]]))
            for dl,l,g4 in sorted(kand,key=lambda k:k[0]):
                od=[(a,b) for a,b in zip(g4,g4[1:]) if math.dist(a,b)>1e-3]
                w=next((w for w in (.3,.2,.15) if all(sciezka(net,A,l,a,b,w) for a,b in od)),None)
                if w: nowe+=[('S',net,l,*a,*b,w) for a,b in od]; ok=True; pol+=1; break
        if ok: cele+=[((p['x'],p['y']),p['lay'][0]) for p in pola if p['drill'][0]==0]+[(q[2:4],None) for q in nowe[-1:] if q[0]=='V']
        if not ok: brak.append((net,[f"{p['ref']}.{p['num']}" for p in pola],pola[0]['x'],pola[0]['y'],pola[0]['lay']))
    print(net,'bez połączenia z płaszczyzną było',len(gr),'dołączono przelotką',sum(q[0]=='V' for q in nowe[n0:]),'ścieżką do sąsiedniej masy',pol)
    if net!='GND': continue
    gv=[(p['x'],p['y']) for p in P if p['net']==net and p['drill'][0]>0]+[tuple(v['p']) for v in D['via'] if v['n']==net]+[q[2:4] for q in nowe if q[0]=='V']; zs=0
    WY=[z['poly'] for z in W if 'WYL' in z['name']]
    moze(net,A,1,1,.6,.3); T=np.zeros(GX.shape,bool); G6=np.array(gv)
    for g in WY: wypelnij(T,g,True)
    if PLYTA!='ECU':   # najpierw regularna siatka co 5 mm, potem uzupełnienie luk
        for i in range(14):
            for j in range(12):
                x,y=round(33.5+5*i,1),round(1.5+5.2*j,1)
                if moze(net,A,x,y,.6,.3) and T[round(y*10),round(x*10)] and np.hypot(G6[:,0]-x,G6[:,1]-y).min()>=3: nowe.append(('V',net,x,y,.6,.3)); otwor(x,y,.3); G6=np.vstack([G6,(x,y)]); zs+=1
    for a in np.argwhere(MP[net,.6]&T):
        if a[0]%4 or a[1]%4: continue
        x,y=round(float(a[1]*.1),1),round(float(a[0]*.1),1)
        if not moze(net,A,x,y,.6,.3) or np.hypot(G6[:,0]-x,G6[:,1]-y).min()<CO: continue
        nowe.append(('V',net,x,y,.6,.3)); otwor(x,y,.3); G6=np.vstack([G6,(x,y)]); zs+=1
    print('przelotki zszywające wylewkę',zs)
for b in brak: print('BEZ MASY',*b)
with open(sys.argv[2],'a',encoding='utf-8',newline='\n') as f:
    for q in nowe: f.write(' '.join(str(round(c,4)) if isinstance(c,float) else str(c) for c in q)+'\n')
