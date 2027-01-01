#!/usr/bin/env python3
"""trasy_porzadek.py dane.json — porządek w trasy.txt po programie prowadzącym (dane.json: płytka z tymi ścieżkami):
1. usuwa ścieżki GND, które w całości leżą na wylewce GND (pole i przelotkę łączy wylewka; przelotki zostają) — ciąg odcinków znika tylko wtedy, gdy cały leży na jej miedzi;
2. usuwa ślepe końcówki krótsze niż 0,5 mm (reszta po przełożeniu ścieżki). Potem trasy.py --wypelnij i DRC (0 niepołączonych)."""
import json,sys,math
from collections import defaultdict
from sciezki import TRASY
D=json.load(open(sys.argv[1],encoding='utf-8')); WYL=defaultdict(list)
for z in D['wyp']:
    if z['n']=='GND' and 'WYL' in z['name']: WYL[z['l']].append([(a,b) for a,b in zip(z['poly'],z['poly'][1:]+z['poly'][:1])])
def w(boki,x,y): return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in boki)%2==1
L=open(TRASY,encoding='utf-8').read().splitlines(); S=[]
for i,l in enumerate(L):
    q=l.split()
    if len(q)>6 and q[0]=='S' and q[1]=='GND': S.append((i,int(q[2]),*map(float,q[3:8])))
oj=list(range(len(S)))
def kor(a):
    while oj[a]!=a: oj[a]=oj[oj[a]]; a=oj[a]
    return a
K=defaultdict(list)
for j,s in enumerate(S): K[s[1],round(s[2],2),round(s[3],2)].append(j); K[s[1],round(s[4],2),round(s[5],2)].append(j)
for v in K.values():
    for j in v[1:]: oj[kor(j)]=kor(v[0])
def lezy(s):
    _,l,x0,y0,x1,y1,sz=s; d=math.hypot(x1-x0,y1-y0) or 1e-9; nx,ny=(y0-y1)/d*.05,(x1-x0)/d*.05; n=max(2,int(d/.1)+1)
    return all(any(w(b,x0+(x1-x0)*k/n+c*nx,y0+(y1-y0)*k/n+c*ny) for b in WYL[l]) for k in range(n+1) for c in (-1,0,1))
zle={kor(j) for j,s in enumerate(S) if not lezy(s)}; usun={s[0] for j,s in enumerate(S) if kor(j) not in zle}
L=[l for i,l in enumerate(L) if i not in usun]; print('ścieżki GND:',len(S),'usunięte:',len(usun))
ile=0
def dpo(p,a,b):
    q=(b[0]-a[0])**2+(b[1]-a[1])**2; u=max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/q)) if q else 0; return math.hypot(p[0]-a[0]-u*(b[0]-a[0]),p[1]-a[1]-u*(b[1]-a[1]))
k4=lambda a,b:tuple(sorted((tuple(round(v,3) for v in a),tuple(round(v,3) for v in b))))
def odcinki(): return [(i,q[1],int(q[2]),(float(q[3]),float(q[4])),(float(q[5]),float(q[6]))) for i,q in enumerate(l.split() for l in L) if q and q[0]=='S']
prog={(n,l,k4(a,b)) for _,n,l,a,b in odcinki()}; RECZ=[(None,s['n'],s['l'],s['a'],s['b']) for s in D['seg'] if (s['n'],s['l'],k4(s['a'],s['b'])) not in prog]
def wolny(p,i,n,l,X):
    return not (any(r[1]==n and r[2]==l and r[0]!=i and dpo(p,r[3],r[4])<.06 for r in X) or any(v['n']==n and math.dist(v['p'],p)<v['d']/2 for v in D['via']) or any(q['net']==n and math.hypot(q['x']-p[0],q['y']-p[1])<max(q['w'],q['h']) for q in D['pady']))
while True:
    X=odcinki(); zle={i for i,n,l,a,b in X if math.dist(a,b)<.5 and (wolny(a,i,n,l,X+RECZ) or wolny(b,i,n,l,X+RECZ))}
    if not zle: break
    ile+=len(zle); L=[l for i,l in enumerate(L) if i not in zle]
open(TRASY,'w',encoding='utf-8',newline='\n').write('\n'.join(L)+'\n'); print('ślepe końcówki usunięte:',ile)
