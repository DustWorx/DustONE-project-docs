#!/usr/bin/env python3
"""trasy_normy.py dane.json [--lista N] — kontrola jakości ścieżek ponad DRC (reguły wg IPC-2221B, opis w pcb/README.md). Kod 1, gdy jest wada."""
import json,math,sys
from collections import defaultdict
from sciezki import PLASZCZYZNY,PLYTA
D=json.load(open(sys.argv[1],encoding='utf-8')); ILE=int(sys.argv[sys.argv.index('--lista')+1]) if '--lista' in sys.argv else 3
NZW=('F','In1','In2','B','In3','In4'); e3=1e-3
R_SRUBA=4.0        # środek otworu M3 do miedzi innej niż płaszczyzna masy (podkładka 3,5 mm + 0,5 mm)
R_KOLEK=0.5        # krawędź otworu bez metalizacji do miedzi
ODST_POLE=0.20     # ścieżka do obcego pola lutowniczego (lutowanie ręczne: maska nad ścieżką nie leży pod grotem)
ODST_PRZEL=0.15    # przelotka zakryta maską do obcego pola: mostek maski co najmniej 0,1 mm przy odsłonięciu pola o 0,05 mm
MOC_W=0.31         # przelotka 0,5/0,2 mm tylko przy ścieżkach do tej szerokości; szersze mają 0,6/0,3 mm
ODST=0.15          # ścieżka do ścieżki
CIEPLO=('Q3101','Q3102','Q3103','Q3501') if PLYTA=='ECU' else ()   # tranzystory 400 V: ciepło idzie przelotkami na spód (pod nimi nie ma płaszczyzn), więc miedź tej samej sieci leży tam pod całym polem cieplnym
ROZWID=0.20       # rozgałęzienie ścieżki w środku własnego pola lub przelotki albo co najmniej tyle od ich brzegu
GLEB=0.40         # koniec ścieżki w polu miedzi: cały zaokrąglony koniec co najmniej tyle od brzegu pola (albo w środku pola lutowniczego lub przelotki)
MIJA=(0.10,0.08)   # o tyle najwyżej prosta ścieżki mija środek własnego pola i własnej przelotki
LGA={'U7102'}      # raster 0,5 mm z polami pod układem: lutowany gorącym powietrzem, ścieżka do pola co najmniej 0,15 mm (pilnuje DRC)
def dpo(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def przec(a,b,c,d):
    f=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]); return f(a,b,c)*f(a,b,d)<0 and f(c,d,a)*f(c,d,b)<0
def doo(a,b,c,d): return 0 if przec(a,b,c,d) else min(dpo(a,c,d),dpo(b,c,d),dpo(c,a,b),dpo(d,a,b))
def wsr(p,g):
    w=False; n=len(g)
    for i in range(n):
        (x1,y1),(x2,y2)=g[i],g[i-1]
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: w=not w
    return w
def dpw(p,g): return min(dpo(p,g[i-1],g[i]) for i in range(len(g)))
def dow(a,b,g): return 0 if wsr(a,g) or wsr(b,g) else min(doo(a,b,g[i-1],g[i]) for i in range(len(g)))
class Kosz:
    def __init__(s,k=2.0): s.k=k; s.d=defaultdict(list)
    def dodaj(s,x0,y0,x1,y1,o):
        for i in range(int(x0//s.k),int(x1//s.k)+1):
            for j in range(int(y0//s.k),int(y1//s.k)+1): s.d[i,j].append(o)
    def blisko(s,x0,y0,x1,y1):
        w=set()
        for i in range(int(x0//s.k),int(x1//s.k)+1):
            for j in range(int(y0//s.k),int(y1//s.k)+1): w.update(s.d.get((i,j),()))
        return w
P=D['pady']; S=D['seg']; V=D['via']; KP=Kosz(); KS=Kosz(); KV=Kosz()
for i,p in enumerate(P):
    X=[q[0] for g in p['poly'] for q in g]; Y=[q[1] for g in p['poly'] for q in g]; p['th']=p['drill'][0]>0
    if not X: X=[p['x']]; Y=[p['y']]
    p['wm']=min(p['w'],p['h']); KP.dodaj(min(X),min(Y),max(X),max(Y),i)
for i,s in enumerate(S): KS.dodaj(min(s['a'][0],s['b'][0]),min(s['a'][1],s['b'][1]),max(s['a'][0],s['b'][0]),max(s['a'][1],s['b'][1]),i)
for i,v in enumerate(V): KV.dodaj(*v['p'],*v['p'],i)
W=defaultdict(list); wez=defaultdict(list)
for i,s in enumerate(S):
    for k in 'ab': wez[s['n'],s['l'],round(s[k][0],3),round(s[k][1],3)].append((i,k))
via_w={(v['n'],round(v['p'][0],3),round(v['p'][1],3)) for v in V}
wyp=defaultdict(list)
for z in D['wyp']: X=[q[0] for q in z['poly']]; Y=[q[1] for q in z['poly']]; wyp[z['n'],z['l']].append((min(X),min(Y),max(X),max(Y),z['poly']))
def w_strefie(n,l,p): return any(x0<=p[0]<=x1 and y0<=p[1]<=y1 and wsr(p,g) for x0,y0,x1,y1,g in wyp.get((n,l),()))
napad=lambda p,l:l in p['lay'] or p['th']
styk=defaultdict(list)
for (n,l,x,y),L in wez.items():
    w=max(S[i]['w'] for i,_ in L); pole=None
    for i in KP.blisko(x-w,y-w,x+w,y+w):
        p=P[i]
        if p['net']!=n or not napad(p,l): continue
        for g in p['poly']:
            wn=wsr((x,y),g); d=dpw((x,y),g)
            if wn or d<w/2-e3: styk[i,l].append((wn and (d>=min(w,p['wm'])/2-0.011 or math.hypot(x-p['x'],y-p['y'])<.011),x,y,w)); pole=pole or (wn and i+1)
    # zmiana szerokości albo kąt ostry na złączu dwóch odcinków
    if len(L)==2 and not pole and (n,x,y) not in via_w:
        a,b=S[L[0][0]],S[L[1][0]]
        if abs(a['w']-b['w'])>e3 and not w_strefie(n,l,(x,y)): W['zmiana szerokości w środku ścieżki'].append((n,NZW[l],x,y,f"{a['w']:.2f}->{b['w']:.2f}"))
        u=[]
        for i,k in L: s=S[i]; q=s['b' if k=='a' else 'a']; m=math.hypot(q[0]-x,q[1]-y) or 1; u.append(((q[0]-x)/m,(q[1]-y)/m))
        if min(math.dist(S[i]['a'],S[i]['b']) for i,_ in L)<.075: continue   # odcinek do środka pola albo przelotki, ukryty pod nimi
        if u[0][0]*u[1][0]+u[0][1]*u[1][1]>.05: W['kąt ostry'].append((n,NZW[l],x,y,''))
    if len(L)==1 and not pole and (n,x,y) not in via_w and not w_strefie(n,l,(x,y)):
        i,k=L[0]; w1=S[i]['w']; sr=False
        for j in KS.blisko(x-.1,y-.1,x+.1,y+.1):
            t=S[j]
            if j!=i and t['n']==n and t['l']==l and dpo((x,y),t['a'],t['b'])<.011: sr=True
        if any(V[j]['n']==n and math.dist(V[j]['p'],(x,y))<w1/2 for j in KV.blisko(x-w1,y-w1,x+w1,y+w1)): sr=True   # szeroka ścieżka kończy się między przelotkami
        if not sr: W['koniec obok środka pola, przelotki lub ścieżki'].append((n,NZW[l],x,y,''))
for (i,l),L in styk.items():
    if not any(q[0] for q in L) and not (P[i]['th'] and any(w_strefie(P[i]['net'],l,(P[i]['x']+dx,P[i]['y']+dy)) for dx in(-.9,.9) for dy in(-.9,.9))): p=P[i]; W['ścieżka nie wchodzi w pole całą szerokością'].append((p['net'],NZW[l],p['x'],p['y'],p['ref']+'.'+p['num']))
for s in S:
    dx,dy=abs(s['a'][0]-s['b'][0]),abs(s['a'][1]-s['b'][1])
    if min(dx,dy)>.006 and abs(dx-dy)>.006 and math.hypot(dx,dy)>.075: W['kierunek inny niż 0/45/90°'].append((s['n'],NZW[s['l']],*s['a'],f'{math.hypot(dx,dy):.2f} mm'))
OTW=[(p['x'],p['y'],p['drill'][0]/2,p['ref']) for p in P if p['npth']]
for x,y,r,ref in OTW:
    gr=R_SRUBA if ref[0]=='H' else r+R_KOLEK
    for s in S:
        if dpo((x,y),s['a'],s['b'])-s['w']/2<gr-e3: W['ścieżka za blisko otworu '+('śruby' if ref[0]=='H' else 'pod kołek')].append((s['n'],NZW[s['l']],*s['a'],f"{ref} {dpo((x,y),s['a'],s['b'])-s['w']/2-r:.2f} mm od krawędzi"))
    for v in V:
        d=math.hypot(x-v['p'][0],y-v['p'][1])-v['d']/2
        if d<gr-e3: W['przelotka za blisko otworu '+('śruby' if ref[0]=='H' else 'pod kołek')].append((v['n'],'',*v['p'],f'{ref} {d-r:.2f} mm od krawędzi'))
    for z in D['wyp']:
        if ref[0]=='H' and z['n'] in('GND','GND_USB') and z['l'] in PLASZCZYZNY: continue
        d=0 if wsr((x,y),z['poly']) and False else dpw((x,y),z['poly'])
        if d<gr-.02: W['pole miedzi za blisko otworu '+('śruby' if ref[0]=='H' else 'pod kołek')].append((z['n'],NZW[z['l']],x,y,f'{ref} {z["name"]} {d-r:.2f} mm od krawędzi'))
for s in S:
    x0,x1=sorted((s['a'][0],s['b'][0])); y0,y1=sorted((s['a'][1],s['b'][1])); m=s['w']/2+ODST_POLE
    for i in KP.blisko(x0-m,y0-m,x1+m,y1+m):
        p=P[i]
        if p['net']==s['n'] or not napad(p,s['l']) or p['npth']: continue
        d=min((dow(s['a'],s['b'],g) for g in p['poly']),default=9)-s['w']/2
        if d<ODST_POLE-.006 and p['ref'] not in LGA: W['ścieżka bliżej niż 0,20 mm od obcego pola'].append((s['n'],NZW[s['l']],*s['a'],f"{p['ref']}.{p['num']} {d:.2f}"))
for v in V:
    r=v['d']/2; x,y=v['p']
    if v['d']-v['h']<.299 or v['h']<.199: W['przelotka mniejsza niż 0,5/0,2'].append((v['n'],'',x,y,f"{v['d']}/{v['h']}"))
    if v['h']<.299 and len({S[j]['l'] for j in KS.blisko(x-r,y-r,x+r,y+r) if S[j]['n']==v['n'] and S[j]['w']>MOC_W and dpo((x,y),S[j]['a'],S[j]['b'])<r})>1: W['przelotka 0,5/0,2 na szerokiej ścieżce'].append((v['n'],'',x,y,''))
   # szeroka ścieżka po obu stronach przelotki
    for i in KP.blisko(x-r-.3,y-r-.3,x+r+.3,y+r+.3):
        p=P[i]
        if p['npth']: continue
        d=min((0 if wsr((x,y),g) else dpw((x,y),g) for g in p['poly']),default=9)-r
        if p['net']!=v['n'] and d<ODST_PRZEL-.006: W['przelotka bliżej niż 0,15 mm od obcego pola'].append((v['n'],'',x,y,f"{p['ref']}.{p['num']} {d:.2f}"))
        if p['net']==v['n'] and not p['th'] and p['ref'] not in('Q5101','U901') and d<.05 and p['w']*p['h']<6 and p['ref'][:2]!='NT': W['przelotka na polu lutowniczym (odsysa cynę)'].append((v['n'],'',x,y,f"{p['ref']}.{p['num']}"))
# koniec ścieżki w polu miedzi: w środku pola lutowniczego lub przelotki albo głęboko w polu, nie na jego brzegu; w pole wchodzi przez bok, nie przez naroże
for (n,l,x,y),L in wez.items():
    if len(L)!=1 or not w_strefie(n,l,(x,y)): continue
    i,_=L[0]; w=S[i]['w']
    if any(V[j]['n']==n and math.dist(V[j]['p'],(x,y))<=MIJA[1] for j in KV.blisko(x-.1,y-.1,x+.1,y+.1)) or any(P[j]['net']==n and napad(P[j],l) and any(wsr((x,y),g) for g in P[j]['poly']) for j in KP.blisko(x-.1,y-.1,x+.1,y+.1)): continue
    if any(j!=i and S[j]['n']==n and S[j]['l']==l and dpo((x,y),S[j]['a'],S[j]['b'])<.011 for j in KS.blisko(x-.1,y-.1,x+.1,y+.1)): continue
    d=max(dpw((x,y),g) for x0,y0,x1,y1,g in wyp[n,l] if x0<=x<=x1 and y0<=y<=y1 and wsr((x,y),g))-w/2
    if d<GLEB: W['koniec ścieżki na brzegu pola miedzi'].append((n,NZW[l],x,y,f'{d:.2f} mm od brzegu'))
for z in D['strefy']:
    if z['rule'] or not z['net'] or 'WYL_' in z['name']: continue
    g=z['poly']; X=[q[0] for q in g]; Y=[q[1] for q in g]
    for i in KS.blisko(min(X),min(Y),max(X),max(Y)):
        s=S[i]
        if s['n']!=z['net'] or s['l'] not in z['lay']: continue
        for c,d in zip(g,g[1:]+g[:1]):
            if przec(s['a'],s['b'],c,d) and min(dpo(c,s['a'],s['b']),dpo(d,s['a'],s['b']))<s['w']/2-.01: W['ścieżka wchodzi w pole miedzi przez naroże'].append((s['n'],NZW[s['l']],*s['a'],z['name']))
for i,s in enumerate(S):
    x0,x1=sorted((s['a'][0],s['b'][0])); y0,y1=sorted((s['a'][1],s['b'][1])); m=s['w']/2+ODST+.6
    for j in KS.blisko(x0-m,y0-m,x1+m,y1+m):
        t=S[j]
        if j>i and t['l']==s['l'] and t['n']!=s['n'] and doo(s['a'],s['b'],t['a'],t['b'])-(s['w']+t['w'])/2<ODST-.004: W['ścieżka do ścieżki poniżej 0,15 mm'].append((s['n'],NZW[s['l']],*s['a'],t['n']))
# zygzak: odcinek bez rozgałęzień na jednej warstwie, który co najmniej 3 razy zawraca w poprzek kierunku jazdy (do obejrzenia: omijanie przelotek też tak wygląda)
ZYG=[]; byly=set()
for i0 in range(len(S)):
    if i0 in byly: continue
    lan=[]; byly.add(i0)
    for pk in 'ab':
        i,k=i0,pk; pt=[]
        while True:
            q=S[i][k]; pt.append(q); L=wez[S[i]['n'],S[i]['l'],round(q[0],3),round(q[1],3)]
            if len(L)!=2 or (S[i]['n'],round(q[0],3),round(q[1],3)) in via_w: break
            i,k=[x for x in L if x[0]!=i][0] if L[0][0]!=L[1][0] else L[0]
            if i in byly: break
            byly.add(i); k='b' if k=='a' else 'a'
        lan=pt[::-1] if pk=='a' else lan+pt
    dl=sum(math.dist(a,b) for a,b in zip(lan,lan[1:])); dx,dy=abs(lan[0][0]-lan[-1][0]),abs(lan[0][1]-lan[-1][1])
    for o in(0,1):
        zn=[1 if b[o]>a[o] else -1 for a,b in zip(lan,lan[1:]) if abs(b[o]-a[o])>.35]; zw=sum(a!=b for a,b in zip(zn,zn[1:]))
        if zw>=3: ZYG.append((zw,S[i0]['n'],NZW[S[i0]['l']],*lan[0],f'{dl:.0f} mm, prosto {max(dx,dy)+.414*min(dx,dy):.0f} mm'))
# ścieżka podwójna: dwa równoległe odcinki tej samej sieci obok siebie albo jeden na drugim (DRC tego nie zgłasza, bo to jedna sieć); poza polem miedzi i własnym polem lutowniczym; w wylewce masy (WYL_) też jest wadą
for i,s in enumerate(S):
    la=math.dist(s['a'],s['b'])
    if la<.05: continue
    ux,uy=(s['b'][0]-s['a'][0])/la,(s['b'][1]-s['a'][1])/la
    for j in KS.blisko(min(s['a'][0],s['b'][0])-.5,min(s['a'][1],s['b'][1])-.5,max(s['a'][0],s['b'][0])+.5,max(s['a'][1],s['b'][1])+.5):
        q=S[j]; lb=math.dist(q['a'],q['b'])
        if j<=i or q['n']!=s['n'] or q['l']!=s['l'] or lb<.05 or abs(ux*(q['b'][1]-q['a'][1])-uy*(q['b'][0]-q['a'][0]))>.02*lb: continue
        cx,cy=q['a'][0]-s['a'][0],q['a'][1]-s['a'][1]
        if abs(ux*cy-uy*cx)-(s['w']+q['w'])/2>=ODST-.004: continue
        t0,t1=sorted((cx*ux+cy*uy,(q['b'][0]-s['a'][0])*ux+(q['b'][1]-s['a'][1])*uy)); t0,t1=max(0,t0),min(la,t1); k=int((t1-t0)/.05)
        if k<6: continue
        pt=[(s['a'][0]+ux*(t0+(e+.5)*(t1-t0)/k),s['a'][1]+uy*(t0+(e+.5)*(t1-t0)/k)) for e in range(k)]
        WL=[g for p in D['pady'] if p['net']==s['n'] and s['l'] in p['lay'] and abs(p['x']-s['a'][0])<la+9 and abs(p['y']-s['a'][1])<la+9 for g in p['poly']]+[z['poly'] for z in D['wyp'] if z['n']==s['n'] and z['l']==s['l'] and 'WYL_' not in z['name']]
        pt=[m for m in pt if not any(wsr(m,g) for g in WL)]; dl=len(pt)*(t1-t0)/k   # długość wspólna poza polami
        if dl>.3: W['ścieżka podwójna'].append((s['n'],NZW[s['l']],round(pt[len(pt)//2][0],1),round(pt[len(pt)//2][1],1),f'{dl:.1f} mm'))
# ścieżka wchodzi we własne pole i własną przelotkę prosto przez środek; nie przechodzi po ich brzegu, nie leży na wylewce swojej sieci i nie krzyżuje się sama ze sobą
def mija(nz,n,l,c,gg,r,R):
    m=R+1.6; dm=(lambda p:max(0,math.dist(p,c)-r)) if gg is None else (lambda p:0 if any(wsr(p,g) for g in gg) else min(dpw(p,g) for g in gg))
    I=[i for i in KS.blisko(c[0]-m,c[1]-m,c[0]+m,c[1]+m) if S[i]['n']==n and S[i]['l']==l and dpo(c,S[i]['a'],S[i]['b'])<R+S[i]['w']/2]
    if gg is None and any(dpo(c,S[i]['a'],S[i]['b'])+r<=S[i]['w']/2+.06 for i in I): return   # przelotka w całości pod szeroką ścieżką
    zla=[]; kon=[]
    for i in I:
        s=S[i]; L=math.dist(s['a'],s['b']); d=abs((s['b'][0]-s['a'][0])*(c[1]-s['a'][1])-(s['b'][1]-s['a'][1])*(c[0]-s['a'][0]))/L if L>1e-6 else 9
        if d<=MIJA[gg is None]+1e-3 or L<.15: kon+=[(s[k],s['w']) for k in 'ab']   # prosta przez środek albo krótki odcinek schowany pod polem
        else: zla.append((s,L))
    for s,L in zla:
        k=max(1,int(L/.04)); dl=0
        for t in range(k+1):
            q=(s['a'][0]+(s['b'][0]-s['a'][0])*t/k,s['a'][1]+(s['b'][1]-s['a'][1])*t/k); d=dm(q)
            if d<s['w']/2-.03 and not (d>0 and any(math.dist(q,x)<=w+.05 for x,w in kon)) and not w_strefie(n,l,q): dl+=L/k
        if dl>.1: W['ścieżka mija środek własnego pola albo przelotki'].append((nz,n,NZW[l],round(c[0],2),round(c[1],2),f'{dl:.2f} mm')); return
for p in P:
    if p['net'] and p['poly'] and p['w']*p['h']<8:
        for l in range(6) if p['th'] else p['lay']: mija(p['ref']+'.'+p['num'],p['net'],l,(p['x'],p['y']),p['poly'],0,max(p['w'],p['h'])/1.41+.1)
for v in V:
    for l in range(6): mija('przelotka',v['n'],l,tuple(v['p']),None,v['d']/2,v['d']/2)
for (n,l,x,y),L in wez.items():
    if w_strefie(n,l,(x,y)): continue
    kier=[]
    for i in KS.blisko(x-.02,y-.02,x+.02,y+.02):
        s=S[i]
        if s['n']!=n or s['l']!=l or dpo((x,y),s['a'],s['b'])>.012: continue
        for k in 'ab':
            m=math.dist(s[k],(x,y)); u=((s[k][0]-x)/m,(s[k][1]-y)/m) if m>.1 else None
            if u and not any(u[0]*v[0]+u[1]*v[1]>.98 for v in kier): kier.append(u)
    if len(kier)<3: continue
    m=min([max(0,math.dist(V[i]['p'],(x,y))-V[i]['d']/2) for i in KV.blisko(x-1,y-1,x+1,y+1) if V[i]['n']==n]+[0 if wsr((x,y),g) else dpw((x,y),g) for i in KP.blisko(x-1,y-1,x+1,y+1) if P[i]['net']==n and napad(P[i],l) for g in P[i]['poly']]+[9])
    if .005<m<ROZWID: W['rozgałęzienie tuż przy własnym polu albo przelotce'].append((n,NZW[l],x,y,f'{m:.2f} mm'))
wylewka=defaultdict(list)
for q in D['wyp']:
    if 'WYL_' in q['name']: wylewka[q['n'],q['l']].append(q['poly'])
def nawyl(s): return all(any(wsr((s['a'][0]+(s['b'][0]-s['a'][0])*k/8,s['a'][1]+(s['b'][1]-s['a'][1])*k/8),q) for q in wylewka.get((s['n'],s['l']),())) for k in range(9))
mostek=lambda i:any(not nawyl(S[j]) for k in 'ab' for j,_ in wez[S[i]['n'],S[i]['l'],round(S[i][k][0],3),round(S[i][k][1],3)] if j!=i)   # dalszy ciąg wychodzi poza wylewkę: łączy dwie jej części
def doep(s):   # pin masy połączony wprost z polem pod własnym układem
    R=[{P[i]['ref'] for i in KP.blisko(x-.01,y-.01,x+.01,y+.01) if P[i]['net']==s['n'] and any(wsr((x,y),g) for g in P[i]['poly'])} for x,y in (s['a'],s['b'])]; return bool(R[0]&R[1])
for i,s in enumerate(S):
    L=math.dist(s['a'],s['b'])
    if (s['n'],s['l']) in wylewka and L>.3 and nawyl(s) and not mostek(i) and not doep(s): W['ścieżka w całości na wylewce swojej sieci'].append((s['n'],NZW[s['l']],*s['a'],f'{L:.1f} mm'))
    for j in KS.blisko(min(s['a'][0],s['b'][0]),min(s['a'][1],s['b'][1]),max(s['a'][0],s['b'][0]),max(s['a'][1],s['b'][1])):
        q=S[j]
        if j>i and q['n']==s['n'] and q['l']==s['l'] and przec(s['a'],s['b'],q['a'],q['b']) and min(dpo(s['a'],q['a'],q['b']),dpo(s['b'],q['a'],q['b']),dpo(q['a'],s['a'],s['b']),dpo(q['b'],s['a'],s['b']))>.075: W['ścieżka krzyżuje się z inną ścieżką swojej sieci'].append((s['n'],NZW[s['l']],*s['a']))
# pole lutownicze elementu SMD stoi na polu miedzi swojej sieci w całości albo wcale (wtedy łączy je ścieżka); 24 x 24 próbki, tolerancja 2,5 % (ok. 0,02 mm z jednej strony pola 0603)
pola_obw=defaultdict(list)
for z in D['wyp']:
    if z['name'].startswith('RM_') and 'WYL' not in z['name']: X=[q[0] for q in z['poly']]; Y=[q[1] for q in z['poly']]; pola_obw[z['n'],z['l']].append((min(X),min(Y),max(X),max(Y),z['poly']))
def rzad(g,y,x):   # które z punktów (x[i], y) leżą w wielokącie g
    c=[(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(g,g[1:]+g[:1]) if (a[1]>y)!=(b[1]>y)]; return [sum(q<v for v in c)%2==1 for q in x]
for p in P:
    if not p['net'] or not p['poly'] or p['ref'] in LGA or p['ref'][0]=='H': continue   # LGA: pola co 0,5 mm w wylewce, przycina je odstęp od sąsiednich pól
    X=[q[0] for g in p['poly'] for q in g]; Y=[q[1] for g in p['poly'] for q in g]; x0,y0,x1,y1=min(X),min(Y),max(X),max(Y); xs=[x0+(x1-x0)*(i+.5)/24 for i in range(24)]
    for l in range(6) if p['th'] else p['lay']:   # pin przewlekany: tylko pola narysowane dla obwodu, nie wylewka masy (tam łączy go mostek cieplny)
        Z=[g for a,b,c,d,g in (pola_obw if p['th'] else wyp).get((p['net'],l),()) if a<x1 and c>x0 and b<y1 and d>y0]; n=m=0
        for y in (y0+(y1-y0)*(j+.5)/24 for j in range(24)) if Z else ():
            w=[any(q) for q in zip(*(rzad(g,y,xs) for g in p['poly']))]; z=[any(q) for q in zip(*(rzad(g,y,xs) for g in Z))]; n+=sum(w); m+=sum(a and b for a,b in zip(w,z))
        if n and .02<m/n<.975: W['pole lutownicze nie w całości na polu miedzi'].append((p['ref']+'.'+p['num'],p['net'],NZW[l],round(p['x'],2),round(p['y'],2),f'{100*m/n:.0f} %'))
# miedź na spodzie pod polem cieplnym tranzystorów 400 V i na całym polu styku Q3501 z żebrem obudowy
def spod(net,x0,y0,x1,y1):
    xs=[x0+(x1-x0)*(i+.5)/24 for i in range(24)]; return sum(sum(any(q) for q in zip(*(rzad(g[4],y0+(y1-y0)*(j+.5)/24,xs) for g in wyp.get((net,3),())))) for j in range(24))/576
for r in CIEPLO:
    a,p,b=max(((max(q[0] for g in p['poly'] for q in g)-min(q[0] for g in p['poly'] for q in g))*(max(q[1] for g in p['poly'] for q in g)-min(q[1] for g in p['poly'] for q in g)),p['net'],[f(q[k] for g in p['poly'] for q in g) for f,k in ((min,0),(min,1),(max,0),(max,1))]) for p in P if p['ref']==r and p['poly'] and p['net'])
    for nz,n,w in [(r,p,b)]+[(z['name'],p,[f(q[k] for q in z['poly']) for f,k in ((min,0),(min,1),(max,0),(max,1))]) for z in D['strefy'] if z['name'].startswith('POLE_STYKU_'+r+'_')]:
        c=spod(n,*w)
        if c<.975: W['spód pod tranzystorem 400 V bez pełnej miedzi'].append((nz,n,'B',f'{100*c:.0f} %'))
def porzadek():
    """Porządek ścieżek HMI (uwaga Pawła 2.01.2027): odcinek = ścieżka od pola, przelotki albo rozgałęzienia do następnego, na jednej warstwie"""
    T=[i for i in range(len(S)) if S[i]['n'] not in MASY]; r=lambda p:(round(p[0],3),round(p[1],3)); byly=set(); O=[]
    def wezel(n,l,p):
        if len(wez[n,l,p[0],p[1]])!=2 or (n,p[0],p[1]) in via_w: return True
        if any(P[i]['net']==n and napad(P[i],l) and any(wsr(p,g) for g in P[i]['poly']) for i in KP.blisko(*p,*p)): return True
        return any(S[j]['n']==n and S[j]['l']==l and p not in (r(S[j]['a']),r(S[j]['b'])) and dpo(p,S[j]['a'],S[j]['b'])<.011 for j in KS.blisko(*p,*p))
    for i in T:
        if i in byly: continue
        byly.add(i); n,l=S[i]['n'],S[i]['l']; L=[r(S[i]['a']),r(S[i]['b'])]
        for k in(0,-1):
            j=i
            while not wezel(n,l,L[k]):
                j=next(q for q,_ in wez[n,l,L[k][0],L[k][1]] if q!=j)
                if j in byly: break
                byly.add(j); a,b=r(S[j]['a']),r(S[j]['b']); q=b if a==L[k] else a; L=[q]+L if k==0 else L+[q]
        M=[L[0]]
        for q in L[1:]:   # odcinki poniżej 0,05 mm to zaokrąglenia środków pól
            if math.dist(q,M[-1])>=.05: M.append(q)
        if len(M)>1: O.append((n,l,M))
    zal=0; naj=0
    for n,l,L in O:
        kat=[round((math.atan2(c[1]-b[1],c[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]))/math.pi*180)%360 for a,b,c in zip(L,L[1:],L[2:])]; sk=[q if q<=180 else q-360 for q in kat]; zn=[q>0 for q in sk if abs(q)>2]; zal+=len(zn); naj=max(naj,len(zn)); zm=sum(a!=b for a,b in zip(zn,zn[1:]))
        for q,p in zip(sk,L[1:]):
            if abs(q)>50: W['zakręt ostrzejszy niż 45°'].append((n,NZW[l],*p,f'{abs(q)}°'))
        if len(zn)>MAX_ZAL: W['za dużo załamań między polami'].append((n,NZW[l],*L[0],len(zn)))
        if zm>MAX_ZYG: W['ścieżka zmienia stronę skrętu za często'].append((n,NZW[l],*L[0],zm))
        for a,b in zip(L[1:-1],L[2:-1]):
            if math.dist(a,b)<MIN_ODC: W['odcinek między załamaniami za krótki'].append((n,NZW[l],*a,f'{math.dist(a,b):.2f} mm'))
    ile=defaultdict(int); pol=defaultdict(int)
    for v in V: ile[v['n']]+=1
    for p in P: pol[p['net']]+=1
    for n in {q[0] for q in O}:
        if pol[n]==2 and ile[n]>2: W['ponad 2 przelotki na połączeniu dwóch pól'].append((n,ile[n]))
    syg=sum(v['n'] not in MASY for v in V); print(f'porządek: {len(O)} odcinków, {zal} załamań 45° (najwięcej {naj} na odcinku), prostych bez załamania {sum(len(q[2])==2 for q in O)}, przelotek sygnałów i zasilania {syg}, masy {len(V)-syg}')
MAX_ZAL=8; MAX_ZYG=4; MIN_ODC=.2; MASY=('GND',)   # HMI: załamania na odcinku, zmiany strony skrętu, najkrótsza prosta między zakrętami
if PLYTA=='HMI': porzadek()
waski=sum(math.dist(s['a'],s['b']) for s in S if s['w']<.199); calk=sum(math.dist(s['a'],s['b']) for s in S)
print(f'ścieżki {calk:.0f} mm (węższe niż 0,2 mm: {waski:.0f} mm), odcinków {len(S)}, przelotek {len(V)}')
for k in sorted(W,key=lambda k:-len(W[k])):
    print(f'{len(W[k]):5d}  {k}'); 
    for q in W[k][:ILE]: print('        ',*q)
print('zygzaki do obejrzenia:',len(ZYG)); [print('        ',*z) for z in sorted(ZYG,reverse=True)[:ILE]]
print('Razem wad:',sum(map(len,W.values()))); sys.exit(1 if W else 0)
