#!/usr/bin/env python3
"""trasy_wyjscia.py dane.json mapy/ wynik.txt [układy] — proste wyjścia nóżek układów o gęstym rastrze: każda nóżka dostaje odcinek na wprost i własną przelotkę 0,5/0,2 mm, na przemian do środka i na zewnątrz układu,
żeby program tras nie zamykał nóżek. Mapy miejsca: trasy.cpp z MAPY=mapy/. Wybór wyżarzaniem: krótkie wyjście, przelotki od siebie co najmniej 0,65 mm, chętniej 0,95 mm (przejście dla ścieżki)."""
import json,sys,math,random,re,numpy as np
from collections import defaultdict
mapa=lambda n:np.array([[c=='1' for c in l.strip()] for l in open(sys.argv[2]+n)])
D=json.load(open(sys.argv[1],encoding='utf-8')); V=mapa('przelotki.txt'); FM=mapa('f.txt')
UK={r:None for r in (sys.argv[4] if len(sys.argv)>4 else 'U2101,U5501,U5101,U5102,U5103').split(',')}
UK={r:tuple(np.mean([[p['x'],p['y']] for p in D['pady'] if p['ref']==r and p['lay']==[0]],axis=0)) for r in UK}
PL=defaultdict(list); wg=defaultdict(list)
for p in D['pady']: PL[p['ref']].append(p); wg[p['net']].append(p)
konce=[(s['n'],s['l'],q) for s in D['seg'] for q in (s['a'],s['b'])]+[(v['n'],None,v['p']) for v in D['via']]
Z=[z for z in D['wyp'] if z['name'].startswith('RM_') and not z['name'].startswith('RM_WYL')]
def ma(p): return any(n==p['net'] and (l is None or l in p['lay']) and abs(q[0]-p['x'])<p['w']/2+.2 and abs(q[1]-p['y'])<p['h']/2+.2 for n,l,q in konce)
kand={}
for r,c in UK.items():
    for p in PL[r]:
        if c is None or p['lay']!=[0] or not p['net'] or max(p['w'],p['h'])>3 or ma(p) or len(wg[p['net']])<2 or re.match(r'OUT\d',p['net']): continue
        if p['net']=='GND' and r!='U2101': continue
        poz=p['w']>p['h']; o=[]   # nóżka pozioma: wyjście w osi x
        dl=(p['w'] if poz else p['h'])/2
        sr=np.mean([[q['x'],q['y']] for q in wg[p['net']] if q is not p],axis=0) if p['net'] not in('GND','VDD3_3','VDDA') else None
        for zn in (-1,1):
            for k in range(3,32):
                d=dl+k*.1; x,y=(round(p['x']+zn*d,1),p['y']) if poz else (p['x'],round(p['y']+zn*d,1)); i,j=round(x*10),round(y*10)
                if not(0<i<800 and 0<j<1120): break
                if k>=5 and not FM[j,i]: break
                if V[j,i]:
                    na=(zn*((p['x']-c[0]) if poz else (p['y']-c[1])))>0   # na zewnątrz
                    ko=.4*k
                    if sr is not None: ko+=.05*(abs(sr[0]-x)+abs(sr[1]-y))
                    o.append((x,y,na,ko,k))
        if o: kand[r,p['num']]=(p,o)
        else: print('bez wyjścia',r,p['num'],p['net'],round(p['x'],2),round(p['y'],2))
def odl(ax,ay,bx,by,px,py):
    L=(bx-ax)**2+(by-ay)**2; t=max(0,min(1,((px-ax)*(bx-ax)+(py-ay)*(by-ay))/L)) if L else 0; return math.hypot(px-ax-t*(bx-ax),py-ay-t*(by-ay))
def przec(a,b,c,d):
    f=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]); return f(a,b,c)*f(a,b,d)<0 and f(c,d,a)*f(c,d,b)<0
szer=lambda p:.15 if p['net'] not in('GND','VDD3_3','VDDA') else .2
K=list(kand); random.seed(2)
def para(a,oa,b,ob):   # kara za parę wyjść
    pa,pb=kand[a][0],kand[b][0]; d=math.hypot(oa[0]-ob[0],oa[1]-ob[1])
    k=0
    if d<.6499: k+=1000
    elif d<.95: k+=3*(.95-d)/.3+1.5
    if odl(pa['x'],pa['y'],oa[0],oa[1],ob[0],ob[1])<.3999+szer(pa)/2: k+=1000
    if odl(pb['x'],pb['y'],ob[0],ob[1],oa[0],oa[1])<.3999+szer(pb)/2: k+=1000
    if min(odl(pa['x'],pa['y'],oa[0],oa[1],pb['x'],pb['y']),odl(pb['x'],pb['y'],ob[0],ob[1],pa['x'],pa['y']))<.3 or przec((pa['x'],pa['y']),oa,(pb['x'],pb['y']),ob): k+=1000   # wyjścia nóżek z dwóch boków układu
    return k
S={k:[q for q in K if q!=k and abs(kand[q][0]['x']-kand[k][0]['x'])<5 and abs(kand[q][0]['y']-kand[k][0]['y'])<5] for k in K}
w={k:min(kand[k][1],key=lambda o:o[3]) for k in K}
def koszt(k,o): return o[3]+sum(para(k,o,q,w[q]) for q in S[k])
T=3.
for it in range(60000):
    T=max(.02,3*(1-it/50000)); k=random.choice(K); o=random.choice(kand[k][1]); d=koszt(k,o)-koszt(k,w[k])
    if d<=0 or random.random()<math.exp(-d/T): w[k]=o
zle=[k for k in K if koszt(k,w[k])>900]; print('wyjść',len(K),'w kolizji',zle,'na zewnątrz',sum(w[k][2] for k in K),'średnia długość',round(np.mean([w[k][4]*.1 for k in K]),2))
while zle:   # usuń najgorsze
    k=max(zle,key=lambda q:koszt(q,w[q])); K.remove(k); del w[k]
    for q in S: S[q]=[u for u in S[q] if u!=k]
    zle=[q for q in K if koszt(q,w[q])>900]; print('usunięte',k,kand[k][0]['net'])
with open(sys.argv[3],'w',newline='\n') as f:
    for k in K:
        p=kand[k][0]; x,y=w[k][:2]; sz=szer(p)
        f.write(f"S {p['net']} 0 {p['x']:.4f} {p['y']:.4f} {x:.4f} {y:.4f} {sz:.3f}\nV {p['net']} {x:.4f} {y:.4f} 0.50 0.20\n")
