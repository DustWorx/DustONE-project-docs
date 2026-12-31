#!/usr/bin/env python3
"""cieplo_cdi.py dane.json — opór cieplny złącze → płyta Al elementów bloku CDI, z rzeczywistych pól miedzi, przelotek i pól lutowniczych płytki (dane.json z trasy_dane.py).
Model: górna i dolna miedź 35 µm, między nimi laminat (0,35 W/mK w głąb, 0,8 W/mK w bok) i przelotki 0,3 mm z tuleją 20 µm; pole styku z płytą (uklad.py, POLE) chłodzone przez podkładkę
izolacyjną 1 mm, 3 W/mK; płyta = 0 K; reszta płytki bez chłodzenia (pesymistycznie). Dioda oddaje 2/3 ciepła przez katodę (pole z układem), 1/3 przez anodę. Miedzi wewnętrznej EXC_IN i żywicy w przelotkach model nie liczy.
Moce: scripts/blok_cdi.py przy granicy 2,2 A. Granice: schemat/PCB.md, „Ciepło”. Przekroczenie = kod 1. Model, nie pomiar — potwierdza go próba na stole (proces.md 3.1)."""
import sys,json,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
from matplotlib.path import Path
import uklad as U
D=json.load(open(sys.argv[1],encoding='utf-8')); H=.25; X1,Y0,Y1=34,12,62; NX,NY=int(X1/H),int((Y1-Y0)/H); N=NX*NY
PX=np.array([(x,y) for y in Y0+(np.arange(NY)+.5)*H for x in (np.arange(NX)+.5)*H]); SIECI=('EXC_IN','EXC_HOT','CAP_HV','GND_IGN','COIL_OUT','LIM_T1','LIM_T2','SNUB')
def maska(W): M=np.zeros(N,bool); [M.__ior__(Path(p).contains_points(PX)) for p in W]; return M
G,S=[maska([z['poly'] for z in D['wyp'] if z['l']==l and z['n'] in SIECI]) for l in (0,3)]; STYK=maska([U.POLE]); V=[v['p'] for v in D['via'] if v['n'] in SIECI and v['h']>.25 and v['p'][0]<X1-.5 and Y0+.5<v['p'][1]<Y1-.5]
def pole(r,n=None):   # największe pole elementu (albo pinu n)
    q=[g for p in D['pady'] if p['ref']==r and (n is None or p['num']==n) for g in p['poly']]; s=lambda g:(max(x for x,_ in g)-min(x for x,_ in g))*(max(y for _,y in g)-min(y for _,y in g)); m=max(map(s,q)); return [g for g in q if s(g)>.5*m]
MOC={'D3102':1.64,'D3107':1.69,'Q3103':.99,'Q3102':.60,'Q3101':.17,'D3101':.18}; GRAN={'D3102':33,'D3107':35,'Q3103':20,'Q3102':20}; RJC={'D3102':11,'D3107':13,'Q3103':1.27,'Q3102':.8,'Q3101':.8,'D3101':15}
def licz(tim,udzial):
    ZR={r:[(pole(r,'1'),RJC[r]/udzial),(pole(r,'2'),RJC[r]/(1-udzial))] if r in('D3102','D3107') else [(pole(r,'1') if r=='D3101' else pole(r),RJC[r])] for r in MOC}
    k,t,d=390.,35e-6,1.5e-3; R,C,W=[],[],[]; n=2*N+len(ZR); dia=np.zeros(n); b=np.zeros(n)
    def g(a,c,w): a,c=np.atleast_1d(a),np.atleast_1d(c); w=np.broadcast_to(w,a.shape); R.extend((a,c)); C.extend((c,a)); W.extend((-w,-w)); np.add.at(dia,a,w); np.add.at(dia,c,w)
    i=np.arange(N).reshape(NY,NX)
    for l,M in ((0,G),(1,S)):
        s=M*k*t+.8*d/2
        for a,c in ((i[:,:-1].ravel(),i[:,1:].ravel()),(i[:-1].ravel(),i[1:].ravel())): g(a+l*N,c+l*N,2*s[a]*s[c]/(s[a]+s[c]))
    a=np.arange(N); g(a,a+N,.35*(H*1e-3)**2/d); v=np.array([int((y-Y0)/H)*NX+int(x/H) for x,y in V]); g(v,v+N,k*np.pi*(.3e-3-20e-6)*20e-6/1.6e-3); dia[N:2*N]+=STYK*(tim[1]/(tim[0]*1e-3))*(H*1e-3)**2
    for j,(r,q) in enumerate(ZR.items()):
        b[2*N+j]=MOC[r]
        for p,o in q: m=np.flatnonzero(maska(p)); g(np.full(len(m),2*N+j),m,1/o/len(m))
    f=np.concatenate; T=sl.spsolve(sp.csc_matrix((f(W),(f(R),f(C))),(n,n))+sp.diags(dia+1e-12).tocsc(),b); return {r:T[2*N+j]/MOC[r] for j,r in enumerate(ZR)}
if __name__=='__main__':
    zle=0; print('przelotek cieplnych',len(V)); print('przypadek'.ljust(46),*(f'{r:>7}' for r in GRAN)); print('granica [K/W]'.ljust(46),*(f'{v:7.0f}' for v in GRAN.values()))
    for n,t,u,ocena in (('podkładka 1 mm, 2/3 ciepła diody przez katodę',(1.,3.),2/3,1),('podkładka 1 mm, 3/4 przez katodę',(1.,3.),.75,1),('podkładka 0,5 mm, 2/3',(.5,3.),2/3,1),('podkładka 1 mm, po połowie (tylko porównanie)',(1.,3.),.5,0)):
        w=licz(t,u); z=[r for r in GRAN if w[r]>GRAN[r]]; zle+=bool(z and ocena); print(n.ljust(46),*(f'{w[r]:7.1f}' for r in GRAN),'ponad granicą: '+', '.join(z) if z else '')
    sys.exit(bool(zle))
