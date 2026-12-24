#!/usr/bin/env python3
"""trasy_stan.py — prace między kolejnymi przebiegami trasy.cpp (pcb/README.md, „Narzędzia”):
  zloz dane.json wynik.json plik...        dopisuje ścieżki i przelotki z plików tras do geometrii płytki
  zamkniete dane.json wejscie.txt stan.txt [lista]  pola, z których nie da się wyjść bez ruszania innych ścieżek (dostaną stałe wyjście)
  braki wejscie.txt stan.txt               których połączeń jeszcze brakuje i między którymi polami
  przenies stare_we nowe_we stan nowy [sieci,od,nowa]  przenosi stan po zmianie miedzi ręcznej, wyjść albo położenia elementów (odpadają tylko połączenia do przesuniętych pól i zbędne)
  scal dane.json trasy.txt wyjscia wynik [nowe_wyjscia [brakujące,sieci]]   wynik końcowy: stałe wyjścia + ścieżki programu, bez przelotek wyjść, z których nic nie korzysta
Stan (ZAPIS=) to zapis programu, wynik to lista odcinków S i przelotek V."""
import json,sys,math
G=.1   # siatka programu trasy.cpp
def zloz(dane,cel,*pliki):
    D=json.load(open(dane,encoding='utf-8')); D['wyp']=[z for z in D['wyp'] if 'WYL' not in z['name'] and z['name']!='GND_plaszczyzna']
    for f in pliki:
        for l in open(f,encoding='utf-8'):
            q=l.split()
            if q[0]=='S': D['seg'].append(dict(n=q[1],l=int(q[2]),a=[float(q[3]),float(q[4])],b=[float(q[5]),float(q[6])],w=float(q[7])))
            if q[0]=='V': D['via'].append(dict(n=q[1],p=[float(q[2]),float(q[3])],d=float(q[4]),h=float(q[5])))
    json.dump(D,open(cel,'w'))
def braki(we,stan):
    J={}; k=None
    for l in open(we,encoding='utf-8'):
        a=l.split()
        if a[0]=='JEDN': k=a[2]; J[k]=dict(sk=[],opc=a[3],tr=[])
        elif a[0]=='SKL': J[k]['sk'].append([])
        elif a[0] in('EP','ES','EV','EZ'): J[k]['sk'][-1].append((float(a[2]),float(a[3]),a[5] if a[0]=='EP' else {'ES':'ścieżka','EV':'przelotka','EZ':'pole miedzi'}[a[0]],{'1':'F','2':'In2','4':'B','8':'In3','15':'*'}.get(a[1],a[1])))
    k=None; n=0
    for l in open(stan,encoding='utf-8'):
        a=l.split()
        if a[0]=='J': k=a[1]
        elif a[0]=='T' and k in J: J[k]['tr'].append([int(v) for v in a[2:7]])
    for k,j in sorted(J.items()):
        if j['opc']=='1': continue
        m=len(j['sk'])
        if m==1:
            if not j['tr']: n+=1; p=j['sk'][0][0]; print(f"{k}: przelotka do masy {p[2]} {p[3]} ({p[0]:.1f},{p[1]:.1f})")
            continue
        r=list(range(m))
        def f(i):
            while r[i]!=i: i=r[i]
            return i
        for a,b,c,d,pl in j['tr']: r[f(a)]=f(j['tr'][c][0] if c>=0 else b)
        g={}
        for i in range(m): g.setdefault(f(i),[]).extend(j['sk'][i])
        G=list(g.values())
        while len(G)>1:
            d,i1,i2,p,s=min((math.dist(p[:2],s[:2]),i1,i2,p,s) for i1 in range(len(G)) for i2 in range(i1) for p in G[i1] for s in G[i2]); n+=1
            print(f"{k}: {p[2]} {p[3]} ({p[0]:.1f},{p[1]:.1f}) — {s[2]} {s[3]} ({s[0]:.1f},{s[1]:.1f})  {d:.1f} mm"); G[i2]+=G[i1]; G.pop(i1)
    print('brakuje',n)
def przenies(stare,nowe,stan,cel,od_nowa=''):
    # składniki kojarzone po nazwach pól; odpadają tylko połączenia między tym, co jest już złączone, dochodzące do przesuniętego pola albo oparte na usuniętym
    def skl(p):
        J={}; M={}; K={}; k=None
        for l in open(p,encoding='utf-8'):
            q=l.split()
            if q[0]=='JEDN': k=q[2]; J[k]=[]
            elif q[0]=='SKL': J[k].append(set())
            elif q[0]=='EP': J[k][-1].add(q[5]); M.setdefault((k,q[5]),q[2:4])
            elif q[0] in('ES','EV','EZ'): J[k][-1].add('#'+q[0]+' '.join(q[1:4])); K.setdefault(k,set()).update({(float(q[2]),float(q[3]))}|({(float(q[4]),float(q[5]))} if q[0]=='ES' else set()))
        return J,M,K
    (A,MA,KA),(B,MB,KB)=skl(stare),skl(nowe); wy=[]; blok={}; ks=None; utr=0
    for l in open(stan,encoding='utf-8'):
        q=l.split()
        if q[0]=='J': ks=q[1]; blok[ks]=[]
        else: blok[ks].append(q)
    for k,T in blok.items():
        wy.append(f'J {k}\n')
        if k not in A or k not in B or k in od_nowa.split(','): utr+=len(T); continue
        ru={i for i,s in enumerate(A[k]) if any(o[0]!='#' and MB.get((k,o))!=MA[k,o] for o in s)}
        m={i:next((j for j,u in enumerate(B[k]) if s&u),None) for i,s in enumerate(A[k])}; m={i:j for i,j in m.items() if j is not None}
        zle={i for i,q in enumerate(T) if int(q[2]) in ru or int(q[3]) in ru or int(q[2]) not in m or (int(q[3])>=0 and int(q[3]) not in m)}
        bezm=KA.get(k,set())-KB.get(k,set()); pola={(float(v[0]),float(v[1])) for (kk,_),v in MB.items() if kk==k}|KB.get(k,set())   # punkty miedzi, której już nie ma
        for i,q in enumerate(T):
            n=int(q[8]); P=[(int(q[10])*G,int(q[11])*G),(int(q[10+3*(n-1)])*G,int(q[11+3*(n-1)])*G)]
            if any(min((math.dist(a,b) for b in bezm),default=9)<.08 and min((math.dist(a,b) for b in pola),default=9)>.08 for a in P): zle.add(i)
        def zalezne():
            zm=True
            while zm:
                zm=False
                for i,q in enumerate(T):
                    if i not in zle and (int(q[4]) in zle or int(q[5]) in zle): zle.add(i); zm=True
        r=list(range(len(B[k])))
        def f(x):
            while r[x]!=x: x=r[x]
            return x
        zalezne()
        for i,q in enumerate(T):
            if i in zle or int(q[3])<0 or q[6]=='1': continue   # q[6]: przelotka do płaszczyzny
            a,b=f(m[int(q[2])]),f(m[int(q[3])])
            if a==b: zle.add(i)
            else: r[a]=b
        zalezne(); nr={}
        for i,q in enumerate(T):
            if i not in zle: nr[i]=len(nr)
        for i,q in enumerate(T):
            if i in zle: continue
            q=list(q); q[2]=str(m[int(q[2])]); q[3]=str(m[int(q[3])]) if int(q[3])>=0 else q[3]
            for z in(4,5): q[z]=str(nr[int(q[z])]) if int(q[z])>=0 else q[z]
            wy.append(' '.join(q)+'\n')
        if zle: print('zmieniona sieć:',k,'zostało',len(nr),'z',len(T)); utr+=len(zle)
    open(cel,'w',encoding='utf-8',newline='\n').write(''.join(wy)); print('połączeń odpadło:',utr)
def scal(dane,trasy,wyjscia,cel,nowe_wyj=None,brak=''):
    D=json.load(open(dane,encoding='utf-8')); czyt=lambda f:[l.split() for l in open(f,encoding='utf-8') if l[0] in 'SV']
    T,E=czyt(trasy),czyt(wyjscia); f4=lambda v:f'{v:.4f}'
    odc=[(q[1],int(q[2]),(float(q[3]),float(q[4])),(float(q[5]),float(q[6]))) for q in T if q[0]=='S']+[(s['n'],s['l'],s['a'],s['b']) for s in D['seg']]
    odw=odc+[(q[1],int(q[2]),(float(q[3]),float(q[4])),(float(q[5]),float(q[6]))) for q in E if q[0]=='S']   # przelotka między dwiema stałymi ścieżkami też jest potrzebna
    def od(p,a,b):
        L=(b[0]-a[0])**2+(b[1]-a[1])**2; t=max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/L)) if L else 0; return math.hypot(p[0]-a[0]-t*(b[0]-a[0]),p[1]-a[1]-t*(b[1]-a[1]))
    # wyjście = odcinki od nóżki do przelotki; kolejność w pliku dowolna, łączą się po wspólnych końcach
    r2=lambda x,y:(round(float(x),3),round(float(y),3)); gr=[]; zost=[q for q in E if q[0] in 'SV']
    while zost:
        g=[zost.pop(0)]; zm=True
        while zm:
            zm=False; P={r2(*c) for q in g for c in ((q[3:5],q[5:7]) if q[0]=='S' else (q[2:4],))}
            for q in list(zost):
                if q[1]==g[0][1] and (q[0]=='V' or not any(s[0]=='S' and s[2]!=q[2] for s in g)) and any(r2(*c) in P for c in ((q[3:5],q[5:7]) if q[0]=='S' else (q[2:4],))): g.append(q); zost.remove(q); zm=True
        S=[q for q in g if q[0]=='S']; V=[q for q in g if q[0]=='V']; k=r2(*V[0][2:4]) if V else None; o=[]   # ułożenie od przelotki do nóżki, potem odwrócone
        while S and k:
            s=next((q for q in S if k in (r2(*q[3:5]),r2(*q[5:7]))),None)
            if not s: break
            S.remove(s); s=s if r2(*s[5:7])==k else s[:3]+s[5:7]+s[3:5]+s[7:]; o.insert(0,s); k=r2(*s[3:5])
        gr.append(((o if V else S),V,S if V else []))
    o=[]; bez=[]
    for S,V,reszta in gr:
        assert not reszta,reszta
        if V: v=V[0]; n=v[1]; p=(float(v[2]),float(v[3])); lw=int(S[0][2]) if S else None
        else: v=None; n=S[0][1]; lw=int(S[0][2])   # wyjście skrócone w poprzedniej rundzie
        inna=v is not None and any(m==n and l!=lw and od(p,a,b)<.051 for m,l,a,b in odw) or v is not None and any(z['n']==n and z['l']!=lw and z['name'].startswith('RM_') and wsrodku(p,z['poly']) for z in D['wyp'])
        if v and n in('GND','GND_USB') or inna or n in brak.split(','): o+=S+V; continue
        if v: bez.append(' '.join(v[1:4]))
        kon=[q for m,l,a,b in odc if m==n and l==lw for q in (a,b)]+[(float(q[2]),float(q[3])) for q in T if q[0]=='V' and q[1]==n]; zo=[]   # przelotka zbędna: wyjście tylko do najdalszego miejsca, w którym dochodzi ścieżka
        for k,s in enumerate(S):
            a,b=(float(s[3]),float(s[4])),(float(s[5]),float(s[6])); L=math.dist(a,b)
            if L<1e-6: continue
            q=[((c[0]-a[0])*(b[0]-a[0])+(c[1]-a[1])*(b[1]-a[1]))/L for c in kon if od(c,a,b)<.051]; q=[min(L,x) for x in q if x>.05]
            if q:
                m=max(q); c=min((c for c in kon if od(c,a,b)<.051),key=lambda c:abs(((c[0]-a[0])*(b[0]-a[0])+(c[1]-a[1])*(b[1]-a[1]))/L-m)); m=((c[0]-a[0])*(b[0]-a[0])+(c[1]-a[1])*(b[1]-a[1]))/L   # koniec wyjścia dokładnie tam, gdzie zaczyna się dalsza ścieżka
                zo=[list(x) for x in S[:k]]+[s[:5]+[f4(a[0]+(b[0]-a[0])*m/L),f4(a[1]+(b[1]-a[1])*m/L)]+s[7:]]
                if od(c,a,b)>1e-4: zo.append(s[:3]+zo[-1][5:7]+[f4(c[0]),f4(c[1])]+s[7:])
        o+=zo
    K=o+T; wyr=0   # krótkie dowiązania i końce
    def dotyka(p,n,l,bez):   # czy w punkcie p warstwy l jest coś z tej samej sieci poza odcinkiem `bez`
        for q in K:
            if q is bez or q[1]!=n: continue
            if q[0]=='V':
                if math.dist(p,(float(q[2]),float(q[3])))<float(q[4])/2: return True
            elif int(q[2])==l and od(p,(float(q[3]),float(q[4])),(float(q[5]),float(q[6])))<.011: return True
        return any(s['n']==n and s['l']==l and od(p,s['a'],s['b'])<s['w']/2 for s in D['seg']) or any(s['n']==n and math.dist(p,s['p'])<s['d']/2 for s in D['via']) or any(s['net']==n and (l in s['lay'] or s['drill'][0]>0) and any(wsrodku(p,g) for g in s['poly']) for s in D['pady']) or any(z['n']==n and z['l']==l and z['name'].startswith('RM_') and 'WYL' not in z['name'] and wsrodku(p,z['poly']) for z in D['wyp'])
    zm=True
    while zm:   # odcinki, których koniec nigdzie nie dochodzi
        zm=False
        for q in list(K):
            if q[0]=='S' and any(not dotyka(e,q[1],int(q[2]),q) for e in ((float(q[3]),float(q[4])),(float(q[5]),float(q[6])))): K.remove(q); wyr+=1; zm=True
    dow=0
    for s in D['pady']:   # ścieżka masy przechodząca bokiem pola: dowiązanie do środka pola
        if s['net'] not in('GND','GND_USB') or s['drill'][0]>0 or min(s['w'],s['h'])>1.2: continue
        c=(s['x'],s['y']); l=s['lay'][0]; tu=[q for q in K if q[0]=='S' and q[1]==s['net'] and int(q[2])==l]; m=[(od(c,(float(q[3]),float(q[4])),(float(q[5]),float(q[6]))),q) for q in tu]
        if not m: continue
        d,q=min(m,key=lambda x:x[0]); a,b=(float(q[3]),float(q[4])),(float(q[5]),float(q[6]))
        if not .02<d<max(s['w'],s['h'])/2+float(q[7])/2-.02 or any(wsrodku(e,g) and math.dist(e,c)<.075 for e in(a,b) for g in s['poly']): continue
        L=math.dist(a,b)
        if L<.05 or od(c,a,b)-abs((c[0]-a[0])*(b[1]-a[1])-(c[1]-a[1])*(b[0]-a[0]))/L<-1e-6: continue
        t=((c[0]-a[0])*(b[0]-a[0])+(c[1]-a[1])*(b[1]-a[1]))/L/L
        if 0<=t<=1: K.append(['S',s['net'],str(l),f4(c[0]),f4(c[1]),f4(a[0]+t*(b[0]-a[0])),f4(a[1]+t*(b[1]-a[1])),q[7]]); dow+=1
    print('odcinków bez końca usunięto',wyr,'dowiązań do środka pola',dow)
    print('wyjść',len(gr),'przelotek zbędnych usunięto',len(bez),bez)
    open(cel,'w',encoding='utf-8',newline='\n').write(''.join(' '.join(q)+'\n' for q in K))
    if nowe_wyj: open(nowe_wyj,'w',encoding='utf-8',newline='\n').write(''.join(' '.join(q)+'\n' for q in o))
def wsrodku(p,g):
    k=False
    for (ax,ay),(bx,by) in zip(g,g[1:]+g[:1]):
        if (ay>p[1])!=(by>p[1]) and p[0]<(bx-ax)*(p[1]-ay)/(by-ay)+ax: k=not k
    return k
def zamkniete(dane,we,stan,cel=None):   # dla każdego brakującego połączenia: jak duży obszar jest dostępny z każdego końca bez ruszania innych ścieżek; pola zamknięte zapisuje do `cel`
    import io,re,contextlib,numpy as np
    from PIL import Image,ImageDraw
    from scipy import ndimage as nd
    D=json.load(open(dane,encoding='utf-8')); S=10; Wd,Hd=800,1120; LL=[0,2,3,4]
    t=io.StringIO()
    with contextlib.redirect_stdout(t): braki(we,stan)
    t=t.getvalue()
    KL=D['klasy']; ZAM=[]; k4=nd.generate_binary_structure(2,1)
    def mapa(net,r,via=False):
        out=[]
        for l in LL:
            im=Image.new('1',(Wd*2,Hd*2)); d=ImageDraw.Draw(im); q=lambda p:(p[0]*S*2,p[1]*S*2)
            def kap(a,b,R): 
                d.line([q(a),q(b)],fill=1,width=max(1,int(R*2*S*2))); 
                for p in(a,b): x,y=q(p); R_=R*S*2; d.ellipse([x-R_,y-R_,x+R_,y+R_],fill=1)
            def wiel(g,R): 
                d.polygon([q(p) for p in g],fill=1)
                for i in range(len(g)): kap(g[i-1],g[i],R)
            L2=LL if via else [l]
            for s in D['seg']:
                if s['l'] in L2 and s['n']!=net: kap(s['a'],s['b'],s['w']/2+r+{'WN':3,'WN_250V':1.5,'USB_IZO':4}.get(KL.get(s['n']),.15)-.01)
            for v in D['via']:
                if v['n']!=net: kap(v['p'],v['p'],(.3 if v['p'] and v.get('d',.6)==.6 and v.get('hand') else .25)+r+{'WN':3,'WN_250V':1.5,'USB_IZO':4}.get(KL.get(v['n']),.15)-.01)
            for p in D['pady']:
                if (set(p['lay'])&set(L2) or p['drill'][0]>0) and (p['net']!=net or p['npth'] or (via and p['drill'][0]==0)):
                    for g in p['poly']: wiel(g,r+({'WN':3,'WN_250V':1.5,'USB_IZO':4}.get(KL.get(p['net']),.15 if via else .2))-.01)
                    if p['npth']: kap((p['x'],p['y']),(p['x'],p['y']),(4 if p['ref'][0]=='H' else p['drill'][0]/2+.5)+r)
            for z in D['wyp']:
                if z['l'] in L2 and z['n']!=net: wiel(z['poly'],r+{'WN':3,'WN_250V':1.5,'USB_IZO':4}.get(KL.get(z['n']),.15)-.01)
            out.append(~np.array(im.resize((Wd,Hd),Image.NEAREST)));
            if via: break
        return out
    for w in t.split('\n'):
        if ':' not in w: continue
        net=w.split(':')[0].split('/')[0]; P=re.findall(r'(\S+) ([FB]) \(([\d.]+),([\d.]+)\)',w)
        if not P: print(w); continue
        M=mapa(net,.075); V=mapa(net,.25,True)[0]; V[:8]=V[-8:]=0; V[:,:8]=V[:,-8:]=0
        lab=[nd.label(m,k4)[0] for m in M]
        for nazwa,s,x,y in P[:2]:
            x,y=float(x),float(y); l0=0 if s=='F' else 2   # kolejność LL: F, In2, B, In3
            i0,j0=int(y*S),int(x*S); ob=[np.zeros_like(M[0]) for _ in LL]; stos=[]
            zi=lab[l0][max(0,i0-9):i0+10,max(0,j0-9):j0+10]; 
            for k in set(zi.flat)-{0}: stos.append((l0,k))
            byl=set()
            while stos:
                l,k=stos.pop()
                if (l,k) in byl: continue
                byl.add((l,k)); m=lab[l]==k; ob[l]|=m; vv=m&V
                if vv.any():
                    for l2 in range(4):
                        for q in set(np.unique(lab[l2][vv]))-{0}: stos.append((l2,q))
            a=[o.sum()/100 for o in ob]; ZAM.append((nazwa,x,y,s,net,a[1]+a[3]))
            al=ob[0]|ob[1]|ob[2]|ob[3]; ii,jj=np.nonzero(al)
            print(f"{net:14s} {nazwa:10s} {s} ({x},{y}) dostępne F {a[0]:.1f} In2 {a[1]:.1f} B {a[2]:.1f} In3 {a[3]:.1f} mm²"+(f"  x {jj.min()/10}-{jj.max()/10} y {ii.min()/10}-{ii.max()/10}" if len(ii) else ''))

    if cel:
        ma={}   # pola składników, które mają już przelotkę: nie trzeba im wyjścia
        sk=[]; 
        for l in open(we,encoding='utf-8'):
            q=l.split()
            if q[0]=='SKL': sk.append([]) 
            elif q[0] in('EP','EV','ES','EZ'): sk[-1].append(q)
        zv=[(float(e[2]),float(e[3]),e[5]) for s in sk if any(e[0]=='EV' for e in s) for e in s if e[0]=='EP']; bez=[(float(e[2]),float(e[3]),e[5]) for s in sk if not any(e[0]=='EV' for e in s) for e in s if e[0]=='EP']
        o=set()
        for nazwa,x,y,s,net,a in ZAM:
            if a>60: continue
            for X,Y,r in bez:
                if abs(X-x)<.06 and abs(Y-y)<.06 and (r==nazwa or nazwa=='ES'): o.add(r)
        open(cel,'w').write(' '.join(sorted(o))); print('zamknięte pola bez przelotki:',' '.join(sorted(o)))
if __name__=='__main__': {'zamkniete':zamkniete,'zloz':zloz,'braki':braki,'przenies':przenies,'scal':scal}[sys.argv[1]](*sys.argv[2:])
