#!/usr/bin/env python3
"""kill_zwarcia.py dane.json [granica_mm] — kill switch: co się dzieje, gdy zewrą się dwie sąsiednie sieci.
1. Najmniejszy odstęp między sieciami kill switcha na płytce (ścieżki, przelotki i pola lutownicze, wszystkie warstwy).
2. Dla każdej pary bliższej niż granica (domyślnie 0,6 mm): obliczenie układu z arkuszy 3.2 i 4.3 (rezystory, okna komparatorów, tranzystory)
   dla pracy, wciśniętego przycisku i przerwy przewodu, od stanu RUN i od stanu STOP.
Wynik „ŻADNA” = po wciśnięciu przycisku nie odcina ani ścieżka 1, ani 2. Para „ŻADNA” bliżej niż KRYT mm = kod 1. Numpy."""
import json,sys,math,itertools,numpy as np
GR=float(sys.argv[2]) if len(sys.argv)>2 else .6; KRYT=.4
WSP=['KILL_SW','KILL_PU','KILL_IN','KILL_LADDER']; S1=['KILL_S1','KILL_L1','KILL_H1','KILL_A1','KILL_QB1','KILL_EN1']; S2=['KILL_S2','KILL_L2','KILL_H2','KILL_A2','KILL_QB2','KILL_OK2']; W=WSP+S1+S2+['IGN_GATE_CMD']; IX={n:i for i,n in enumerate(W)}
def uklad(zwarcie,przycisk,stan,cmd=0.):
    """napięcia węzłów; stan = [dolny1, górny1, dolny2, górny2]: 1 = wyjście komparatora ściąga do masy; zwraca (napięcia, stan, odcięcie ścieżki 1 i 2); gdy układ oscyluje, ścieżka odcina tylko wtedy, gdy jej wyjście jest niskie w całym cyklu"""
    H=[]
    for it in range(60):
        n=len(W); G=np.zeros((n,n)); I=np.zeros(n)
        def r(a,b,o):   # b: nazwa węzła albo napięcie źródła
            i=IX[a]; g=1/o; G[i,i]+=g
            if isinstance(b,str): j=IX[b]; G[j,j]+=g; G[i,j]-=g; G[j,i]-=g
            else: I[i]+=g*b
        r('KILL_PU',4.35,10); r('KILL_PU','KILL_SW',470); r('KILL_SW','KILL_IN',1e3); r('KILL_IN','KILL_LADDER',47e3); r('KILL_LADDER',0.,10e3)
        if przycisk=='praca': r('KILL_SW',0.,470.5)
        if przycisk=='wciśnięty': r('KILL_SW',0.,1.5)
        for p,(s,l,h,a,q,e) in enumerate((S1,S2)):
            r('KILL_IN',s,100e3); r(s,0.,100e3); r(l,5.,93.1e3); r(l,0.,7.5e3); r(l,a,1.2e6); r(h,5.,69.8e3); r(h,0.,31.2e3); r(h,e,2.7e6); r(a,5.,10e3); r(a,q,47e3); r(q,0.,100e3); r(e,3.3,2.2e3); r(e,0.,100e3)
            if p==0: r(e,.7,22e3)
            if stan[2*p]: r(a,.1,60)
            if stan[2*p+1]: r(e,.1,60)
            if stan[4+p]: r(q,.65,200); r(e,.1,20)
        r('IGN_GATE_CMD',cmd,60)
        if zwarcie: r(*zwarcie,.1)
        V=np.linalg.solve(G,I); v=lambda x:V[IX[x]]; nowy=[]
        for s,l,h,a,q,e in (S1,S2): nowy+=[int(v(s)>v(l)),int(v(s)>v(h))]
        for p,(s,l,h,a,q,e) in enumerate((S1,S2)): nowy.append(int(v(q)>(.65 if stan[4+p] else .6)))
        H.append(odcina(V))
        if nowy==stan: return V,stan,H[-1]
        stan=nowy
    return V,stan,tuple(all(q[i] for q in H[20:]) for i in (0,1))
RUN=[1,0,1,0,0,0]; STOP=[0,0,0,0,1,1]
def odcina(V): return V[IX['KILL_EN1']]<.5,V[IX['KILL_OK2']]<.5
def skutek(z):
    o={}
    for cmd in ((0.,3.3) if z and 'IGN_GATE_CMD' in z else (0.,)):
        for s0 in (RUN,STOP):
            V,s,u=uklad(z,'praca',list(s0),cmd); o.setdefault('praca',[]).append(u)
            for k in ('wciśnięty','przerwa'): V2,_,u2=uklad(z,k,list(s),cmd); o.setdefault(k,[]).append(u2); o.setdefault('U '+k,[]).append(round(float(V2[IX['KILL_IN']]),2))
    return o
def slownie(L):
    a=all(q[0] for q in L); b=all(q[1] for q in L); return 'obie' if a and b else 'ścieżka 1' if a else 'ścieżka 2' if b else 'zawsze jedna z dwóch' if all(q[0] or q[1] for q in L) else 'ŻADNA'
z0=skutek(None); assert not any(any(q) for q in z0['praca']) and slownie(z0['wciśnięty'])=='obie' and slownie(z0['przerwa'])=='obie',z0   # układ sprawny: praca bez odcięcia, STOP i przerwa z obu ścieżek
if __name__=='__main__':
    D=json.load(open(sys.argv[1],encoding='utf-8'))
    def dpo(p,a,b): dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
    f=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    def doo(a,b,c,d): return 0 if f(a,b,c)*f(a,b,d)<0 and f(c,d,a)*f(c,d,b)<0 else min(dpo(a,c,d),dpo(b,c,d),dpo(c,a,b),dpo(d,a,b))
    WAR=(0,2,3,4); O={n:[] for n in W}
    for s in D['seg']:
        if s['n'] in O: O[s['n']].append(((s['l'],),s['a'],s['b'],s['w']/2,'ścieżka'))
    for v in D['via']:
        if v['n'] in O: O[v['n']].append((WAR,v['p'],v['p'],v['d']/2,'przelotka'))
    for p in D['pady']:
        if p['net'] in O:
            for g in p['poly']: O[p['net']]+=[(WAR if p['drill'][0]>0 else tuple(p['lay']),a,b,0,p['ref']+'.'+p['num']) for a,b in zip(g,g[1:]+g[:1])]
    zle=0; print('odstęp  sieci  gdzie  | po wciśnięciu odcina | przy przerwie przewodu odcina | w czasie pracy'); T=[]
    for a,b in itertools.combinations(W,2):
        m=min(((doo(p[1],p[2],q[1],q[2])-p[3]-q[3],set(p[0])&set(q[0]),p,q) for p in O[a] for q in O[b] if set(p[0])&set(q[0])),default=None,key=lambda x:x[0])
        if m and m[0]<GR: T.append((m[0],a,b,m))
    for d,a,b,m in sorted(T,key=lambda t:t[0]):
        s=skutek((a,b)); w=slownie(s['wciśnięty']); pr=s['praca']; n=[q[0] or q[1] for q in pr]; q=w=='ŻADNA'; zle+=q and d<KRYT
        L=sorted(m[1]); print(f"{d:5.2f}  {a}–{b}  {('F','In1','In2','B','In3')[L[0]] if len(L)==1 else 'przelotki'} ({m[2][1][0]:.1f}; {m[2][1][1]:.1f}) {m[2][4]}/{m[3][4]} | {w}{' KILL_IN '+str(max(s['U wciśnięty']))+' V' if q else ''} | {slownie(s['przerwa'])} | {'silnik nie pracuje' if all(n) else 'utajone' if not any(n) else 'zależnie od kolejności'}",'  <-- ZA BLISKO' if q and d<KRYT else '')
    print('par bliżej niż',GR,'mm:',len(T),'| niebezpieczne bliżej niż',KRYT,'mm:',zle)
    print('wszystkie pary niebezpieczne (niezależnie od odległości):',[a+'–'+b for a,b in itertools.combinations(W,2) if slownie(skutek((a,b))['wciśnięty'])=='ŻADNA'])
    sys.exit(1 if zle else 0)
