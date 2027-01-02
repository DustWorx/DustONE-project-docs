#!/usr/bin/env python3
"""trasy_przeglad.py dane.json [pliki tras...] — przegląd poprowadzonej płytki, czego DRC nie sprawdza:
  1. czy KiCad nie zmienił sieci ścieżkom i przelotkom względem miedz.py i plików tras (ukryte zwarcie),
  2. pola dużego prądu rozcięte przez obce przelotki,
  3. trasy dłuższe niż trzeba i czułe sygnały biegnące obok zakłócających,
  4. droga od pinów zasilania do kondensatorów i od pól masy do przelotek,
  5. HMI: długości linii obrazu, pamięci i kwarców oraz całe płaszczyzny masy nad przetwornicą — wobec założeń obliczeń; błąd = kod 1.
Numpy, scipy, PIL (Python z FreeCAD)."""
def sieci():
    import json,sys; from sciezki import reczna; miedz=reczna()
    D=json.load(open(sys.argv[1],encoding='utf-8')); W=['F.Cu','In1.Cu','In2.Cu','B.Cu','In3.Cu']; r=lambda p:(round(p[0]*20),round(p[1]*20)); S={}; V={}; S0=[]
    for t in D['seg']: S.setdefault((t['l'],*sorted((r(t['a']),r(t['b'])))),set()).add(t['n']); S0.append((t['l'],t['a'],t['b'],t['n']))
    for v in D['via']: [V.setdefault((r(v['p'])[0]+i,r(v['p'])[1]+j),set()).add(v['n']) for i in(-1,0,1) for j in(-1,0,1)]
    zle=[]
    def s(n,l,a,b):
        if r(a)!=r(b) and n not in S.get((l,*sorted((r(a),r(b)))),()) and not any(q[0]==l and q[3]==n and (max(abs(q[1][0]-a[0]),abs(q[1][1]-a[1]),abs(q[2][0]-b[0]),abs(q[2][1]-b[1]))<.03) for q in S0): zle.append((n,'ścieżka',W[l],a,b,S.get((l,*sorted((r(a),r(b)))))))
    def v(n,p):
        if n not in V.get(r(p),()): zle.append((n,'przelotka',p,V.get(r(p))))
    import trasy   # ręczne ścieżki już po skróceniu wolnych końców
    for n,l,w,p in trasy.reczne(sys.argv[2]) if len(sys.argv)>2 else miedz.ODC:
        for a,b in zip(p,p[1:]): s(n,W.index(l),a,b)
    for n,d,h,x,y in miedz.PRZ: v(n,(x,y))
    for f in sys.argv[2:]:
        for l in open(f):
            q=l.split()
            if q[0]=='S': s(q[1],int(q[2]),(float(q[3]),float(q[4])),(float(q[5]),float(q[6])))
            if q[0]=='V': v(q[1],(float(q[2]),float(q[3])))
    print('ścieżek i przelotek ze zmienioną siecią:',len(zle)); print(*zle[:12],sep='\n')
def pola():
    import json,sys,math; from collections import defaultdict
    D=json.load(open(sys.argv[1],encoding='utf-8')); W=['F','In1','In2','B','In3']; g=defaultdict(list)
    for z in D['wyp']:
        if z['name'].startswith('RM_'): g[z['name'],z['l']].append(z)
    def od(p,q):
        m=9
        for (ax,ay),(bx,by) in zip(q,q[1:]+q[:1]):
            l=(bx-ax)**2+(by-ay)**2 or 1e-9; t=max(0,min(1,((p[0]-ax)*(bx-ax)+(p[1]-ay)*(by-ay))/l)); m=min(m,math.hypot(p[0]-ax-t*(bx-ax),p[1]-ay-t*(by-ay)))
        return m
    for (n,l),v in sorted(g.items()):
        if len(v)<2: continue
        P=[(q['n'],q['p']) for q in D['via'] if q['n']!=v[0]['n'] and sum(od(q['p'],z['poly'])<q['d']/2+.25 for z in v)>1]
        print(n,W[l],'wysp',len(v),[(round(min(p[0] for p in z['poly']),1),round(min(p[1] for p in z['poly']),1),round(max(p[0] for p in z['poly']),1),round(max(p[1] for p in z['poly']),1)) for z in v],P)
def dlugosci():
    import json,sys,math,re; from collections import defaultdict
    D=json.load(open(sys.argv[1],encoding='utf-8')); W=['F','In1','In2','B','In3']; P=defaultdict(list); L=defaultdict(float); N=defaultdict(int)
    for p in D['pady']:
        if p['net']: P[p['net']].append((p['x'],p['y']))
    for s in D['seg']: L[s['n']]+=math.dist(s['a'],s['b'])
    for v in D['via']: N[v['n']]+=1
    o=lambda a,b:max(abs(a[0]-b[0]),abs(a[1]-b[1]))+.414*min(abs(a[0]-b[0]),abs(a[1]-b[1]))
    def mst(q):
        w={0};s=0
        while len(w)<len(q): d,j=min((o(q[i],q[j]),j) for i in w for j in range(len(q)) if j not in w); s+=d; w.add(j)
        return s
    strefy={z['n'] for z in D['wyp']}; T=[]
    for n,q in P.items():
        if len(q)<2 or n in strefy or len(q)>60: continue
        m=mst(q); T.append((L[n]-m,n,L[n],m,N[n],len(q)))
    T.sort(reverse=True); print('nadmiar  sieć  długość/najkrótsza  przelotki pola')
    for d,n,a,m,v,k in T[:28]: print(f'{d:6.1f}  {n:18s} {a:6.1f}/{m:6.1f}  {v:3d} {k:3d}')
    print('suma długości',round(sum(t[2] for t in T)),'najkrótsza',round(sum(t[3] for t in T)))
    CZ=re.compile(r'^(CRANK|CAM|VR_|KNOCK|CLT|IAT|TPS|MAP_|ACC_VDD|BARO|NTC|.*_SENSE$|.*_NTC$|OSC|HSE|XTAL|LSE|.*_IS$|KILL_(LADDER|CMP|SW)|GEAR_POS|FUEL|VREF|VDDA|RUN_|O2|EGT|AN_)'); SZ=re.compile(r'^(SPI|.*SCK|.*MOSI|.*MISO|.*SDI|.*SDO|SWCLK|SWDIO|SWO|USB_D|CAN_[TR]XD|LAMP_PWM|.*PWM|INJ|IGN_|TCI_(HG|DRV|PC|PB|ZB|E|F2|LB|Z1|F1)|OUT\d|STARTER|PMIC_(SW|SDN6)|MEM_)')
    from sciezki import PLYTA
    if PLYTA=='HMI': CZ=re.compile(r'^(KEY_(NODE|DIV|LADDER|LED_SET)|VBAT_(SENSE|DIV)|V5_SENSE|TEMP_PANEL|VDDA|NRST|XTAL|HSE|BUCK_FB|BL_(CS|COMP|COMP_RC|FREQ|SET|OVFB|ANODE)$|CAN[HL]$)'); SZ=re.compile(r'^(LCD_(?!RESET)|PNL_|EVE_(SCK|IO|CS)|FLASH_(SCK|IO|CS)|SWCLK|SWDIO|SWO|CAN_[TR]XD|DBG_|I2C|BL_(PWM|DRV|GATE|SW|SEC)$|BUCK_(SW|BOOST)|KEY_LED_PWM)')
    seg=[(s['n'],s['l'],*s['a'],*s['b'],s['w']) for s in D['seg']]; cz=[s for s in seg if CZ.match(s[0]) and not SZ.match(s[0])]; sz=[s for s in seg if SZ.match(s[0])]; R=defaultdict(float)
    def rown(a,b,g):
        ux,uy=a[4]-a[2],a[5]-a[3]; l=math.hypot(ux,uy); vx,vy=b[4]-b[2],b[5]-b[3]; m=math.hypot(vx,vy)
        if l<.2 or m<.2 or abs(ux*vy-uy*vx)/(l*m)>.1: return 0
        ux/=l;uy/=l; d=abs((b[2]-a[2])*uy-(b[3]-a[3])*ux)
        if d-(a[6]+b[6])/2>g: return 0
        t=sorted(((b[2]-a[2])*ux+(b[3]-a[3])*uy,(b[4]-a[2])*ux+(b[5]-a[3])*uy)); return max(0,min(l,t[1])-max(0,t[0]))
    for a in cz:
        for b in sz:
            if a[1]==b[1]: k=rown(a,b,.3); t='obok '+W[a[1]]
            elif {a[1],b[1]}=={2,4}: k=rown(a,b,0); t='pod In2/In3'
            else: continue
            if k>.3: R[a[0],b[0],t]+=k
    print('\nczuła  zakłócająca  gdzie  mm'); [print(f'{k[0]:18s} {k[1]:16s} {k[2]:12s} {v:5.1f}') for k,v in sorted(R.items(),key=lambda x:-x[1])[:40]]
def odsprzeganie():
    import json,sys,math,numpy as np; from PIL import Image,ImageDraw; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
    D=json.load(open(sys.argv[1],encoding='utf-8')); G=.1; from sciezki import ROZMIAR,PLYTA; NX,NY=ROZMIAR[0]*10+1,ROZMIAR[1]*10+1; S=3; LL=[0,2,4,3]
    SZ='VDD3_3 VDD5 VDD5_IGN VSOUT1 VDDA VDD6 VBAT_PROT USB_VBUS ACC_VDD BKP_D USB_V3P3V1 USB_V3P3V2 USB_V1P8V1 USB_V1P8V2'.split()+(['VDD3_15','VDD1V2','VDD5_CAN'] if PLYTA=='HMI' else [])
    def raster(net,L):
        im=Image.new('1',(NX*S,NY*S)); d=ImageDraw.Draw(im); T=lambda p:((p[0]/G+.5)*S,(p[1]/G+.5)*S)
        for z in D['wyp']:
            if z['n']==net and z['l']==L: d.polygon([T(p) for p in z['poly']],fill=1)
        for t in D['seg']:
            if t['n']==net and t['l']==L:
                w=max(t['w'],.2)/G*S; d.line([T(t['a']),T(t['b'])],fill=1,width=round(w)); [d.ellipse([q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2],fill=1) for q in (T(t['a']),T(t['b']))]
        for p in D['pady']:
            if p['net']==net and (L in p['lay'] or p['drill'][0]>0): [d.polygon([T(q) for q in g],fill=1) for g in p['poly']]
        return np.asarray(im,dtype=np.float32).reshape(NY,S,NX,S).mean((1,3))>=.3
    W=[]
    for net in SZ:
        pp=[p for p in D['pady'] if p['net']==net]
        if not pp: continue
        ix={};n=0
        for L in LL: m=raster(net,L); a=-np.ones((NY,NX),int); a[m]=np.arange(n,n+m.sum()); n+=m.sum(); ix[L]=a
        I=[];J=[];g=[]
        for L in LL:
            a=ix[L]
            for p,q,c in ((a[:,:-1],a[:,1:],.1),(a[:-1],a[1:],.1),(a[:-1,:-1],a[1:,1:],.1414),(a[:-1,1:],a[1:,:-1],.1414)): m=(p>=0)&(q>=0); I.append(p[m]);J.append(q[m]);g.append(np.full(m.sum(),c))
        for v in [v['p'] for v in D['via'] if v['n']==net]+[(p['x'],p['y']) for p in pp if p['drill'][0]>0]:
            c,r=round(v[0]/G),round(v[1]/G); o=[]
            for L in LL:
                q=ix[L][r-2:r+3,c-2:c+3].ravel(); q=q[q>=0]
                if len(q): o.append(q[len(q)//2])
            for a,b in zip(o,o[1:]): I.append([a]);J.append([b]);g.append([.8])
        A=coo_matrix((np.concatenate(g),(np.concatenate(I),np.concatenate(J))),shape=(n,n)).tocsr()
        kom=lambda p:ix[0 if 0 in p['lay'] else 3][round(p['y']/G),round(p['x']/G)]
        C=[p for p in pp if p['ref'][0]=='C']
        for u in [p for p in pp if p['ref'][0]=='U']:
            d=dijkstra(A,directed=False,indices=kom(u)); q=min(C,key=lambda p:d[kom(p)],default=None)
            if q: W.append((d[kom(q)],net,u['ref']+'.'+u['num'],q['ref'],math.dist((u['x'],u['y']),(q['x'],q['y']))))
    W.sort(reverse=True); print('droga  szyna  pin  kondensator  w linii prostej'); [print(f'{a:5.1f}  {b:10s} {c:10s} {d:7s} {e:5.1f}') for a,b,c,d,e in W[:26]]; print('pinów',len(W),'mediana',round(W[len(W)//2][0],1))
    gv=[v['p'] for v in D['via'] if v['n'] in('GND','GND_IGN','GND_USB')]; q=sorted(((min(math.dist(v,(p['x'],p['y'])) for v in gv),p['ref']+'.'+p['num'],p['net']) for p in D['pady'] if p['net'] in('GND','GND_IGN','GND_USB') and p['drill'][0]==0 and p['ref'][0] in 'UC'),reverse=True); print('masa: najdalsza przelotka',[(round(a,1),b,c) for a,b,c in q[:24]])
def linie_hmi():
    """Długości i miejsca na płytce wobec tego, co zakładają obliczenia arkuszy H3, H4 i H5 (tylko HMI)."""
    import json,sys,math,os,re; from collections import defaultdict; from sciezki import PLYTA
    if PLYTA!='HMI': return 0
    D=json.load(open(sys.argv[1],encoding='utf-8')); L=defaultdict(float); N=defaultdict(int); rn=defaultdict(dict); zle=[]
    for s in D['seg']: L[s['n']]+=math.dist(s['a'],s['b'])
    for v in D['via']: N[v['n']]+=1
    for p in D['pady']:
        if p['ref'].startswith('RN'): rn[p['ref']][int(p['num'])]=p['net']
    PF=.13   # pF na mm ścieżki 0,15 mm razem z przelotkami (szacunek z pcb/README.md)
    def ocen(co,ok,tekst): print('  ok  ' if ok else '  ŹLE ',co+':',tekst); ok or zle.append(co)
    X=sorted((L[r[i]]+L[r[9-i]],r[i]) for r in rn.values() for i in range(1,5) if r.get(i) and r.get(9-i)); pc=next(d for d,n in X if 'PCLK' in n)
    ocen('linie obrazu U301 – J401',len(X)==28 and X[-1][0]<=40,f'{len(X)} linii, {X[0][0]:.0f}–{X[-1][0]:.0f} mm (najdłuższa {X[-1][1]}), PCLK {pc:.0f} mm; hmi_linie.py liczy 40 mm; różnica czasu wobec PCLK do {max(abs(d-pc) for d,_ in X)*.0065:.2f} ns przy 1,9 ns zapasu na ustawienie danych')
    f={n:L[n] for n in L if re.match(r'FLASH_(IO\d|SCK|CS_N)$',n)}; m=max(f,key=f.get)
    ocen('pamięć U302, obciążenie linii',5+PF*f[m]<=15,f'najdłuższa {m} {f[m]:.0f} mm: pin 5 pF + {PF*f[m]:.1f} pF = {5+PF*f[m]:.1f} pF wobec 15 pF z karty'); d=max(f[n] for n in f if 'IO' in n)+f['FLASH_SCK']
    ocen('pamięć U302, zegar',PF*f['FLASH_SCK']<=2.1,f'FLASH_SCK {f["FLASH_SCK"]:.0f} mm = {PF*f["FLASH_SCK"]:.1f} pF (hmi_grafika.py liczy 2,1 pF); droga zegara tam i danych z powrotem {d*.0065:.2f} ns wobec 7,9 ns albo 0,9 ns (hmi_grafika.py p. 5)')
    e={n:L[n] for n in L if re.match(r'EVE_(IO\d|SCK|CS_N)$',n)}; m=max(e,key=e.get); ocen('łącze procesor – U301',e[m]<=50,f'najdłuższa {m} {e[m]:.0f} mm; hmi_grafika.py liczy 50 mm')
    k={n:L[n] for n in ('XTAL_IN','XTAL_OUT','XTAL_DRV','HSE_IN','HSE_OUT')}; m=max(k,key=k.get); ocen('kwarce',PF*k[m]<=2 and not any(N[n] for n in k),f'najdłuższa {m} {k[m]:.1f} mm = {PF*k[m]:.1f} pF wobec 2 pF w obliczeniu, bez przelotek')
    BL=[z for z in D['wyp'] if z['n'] in('BL_SW','BL_SEC')]; x=min(q[0] for z in BL for q in z['poly']); ocen('miedź BL_SW i BL_SEC od lewego brzegu',x-32.5>=1,f'{x-32.5:.1f} mm (≥ 1 mm)')
    def w(p,q,r):
        o=False; m=9
        for (ax,ay),(bx,by) in zip(q,q[1:]+q[:1]):
            if (ay>p[1])!=(by>p[1]) and p[0]<(bx-ax)*(p[1]-ay)/(by-ay)+ax: o=not o
            l=(bx-ax)**2+(by-ay)**2 or 1e-9; t=max(0,min(1,((p[0]-ax)*(bx-ax)+(p[1]-ay)*(by-ay))/l)); m=min(m,math.hypot(p[0]-ax-t*(bx-ax),p[1]-ay-t*(by-ay)))
        return o or m<r
    O=[(v['n'],v['p']) for v in D['via'] if v['n']!='GND' and any(w(v['p'],z['poly'],v['d']/2+.2) for z in BL)]; O+=[(s['n'],s['a']) for s in D['seg'] if s['l'] in(1,2,4)]
    ocen('In1 i In2 całe nad BL_SW i BL_SEC',not O,f'obcych przelotek i ścieżek w płaszczyznach: {len(O)} {O[:4] if O else ""}')
    from uklad_hmi import V3_IN2
    SZ=re.compile(r'(PNL_|LCD_[RGBDPHVS]|EVE_(IO|SCK|CS)|FLASH_(IO|SCK|CS)|XTAL|HSE|CANH|CANL|CAN_TERM|CAN_RXD|CAN_TXD|SW|DBG)'); GV=[v['p'] for v in D['via'] if v['n']=='GND']; R_=re.compile(r'PNL_|LCD_[RGBDPHV]|EVE_|LCD_SCK$')
    gr=sorted({s['n'] for s in D['seg'] if s['l']==3 and SZ.match(s['n']) and len({w(tuple(a+(b-a)*t/20 for a,b in zip(s['a'],s['b'])),V3_IN2,0) for t in range(21)})>1})
    ocen('szybkie linie na B nad jedną płaszczyzną (masa albo 3,15 V), nie nad ich granicą',not gr,f'{len({s["n"] for s in D["seg"] if s["l"]==3 and SZ.match(s["n"])})} sieci, nad granicą: {gr}')
    d=sorted(((min(math.dist(v['p'],g) for g in GV),v['n']) for v in D['via'] if R_.match(v['n'])),reverse=True); ocen('przelotka masy obok przelotki linii obrazu i łącza EVE',d[0][0]<=5,f'{len(d)} przelotek, najdalej {d[0][0]:.1f} mm ({d[0][1]}), średnio {sum(q[0] for q in d)/len(d):.1f} mm (≤ 5 mm)')
    Q=[s for s in D['seg'] if re.match(r'PNL_|LCD_[RGBDPHV]|EVE_(IO|SCK|CS)|FLASH_(IO|SCK|CS)',s['n']) and math.dist(s['a'],s['b'])>1]; ro=[]
    for i,s in enumerate(Q):
        L_=math.dist(s['a'],s['b']); ux,uy=(s['b'][0]-s['a'][0])/L_,(s['b'][1]-s['a'][1])/L_
        for t in Q[i+1:]:
            if t['l']!=s['l'] or t['n']==s['n']: continue
            c=[((p[0]-s['a'][0])*ux+(p[1]-s['a'][1])*uy,abs((p[0]-s['a'][0])*uy-(p[1]-s['a'][1])*ux)) for p in (t['a'],t['b'])]
            if abs(c[0][1]-c[1][1])>.02: continue
            w_=min(L_,max(c[0][0],c[1][0]))-max(0,min(c[0][0],c[1][0]))
            if w_>1: ro.append((c[0][1]-(s['w']+t['w'])/2,s['n'],t['n'],w_))
    ro.sort(); ocen('odstęp między równoległymi szybkimi liniami',ro[0][0]>=.3-.004,f'{len(ro)} par, najmniej {ro[0][0]:.2f} mm ({ro[0][1]} – {ro[0][2]}) wobec 2 × szerokość = 0,30 mm')
    def so(a,b):   # odległość osi dwóch odcinków (próbkowanie co 0,25 mm)
        pt=lambda s: [tuple(s['a'][i]+(s['b'][i]-s['a'][i])*t/n for i in (0,1)) for n in (max(1,int(math.dist(s['a'],s['b'])/.25)),) for t in range(n+1)]
        return min(math.dist(p,q) for p in pt(a) for q in pt(b))
    WE=[s for s in D['seg'] if re.match(r'AUDIO_F|AMP_IN|AMP_REF',s['n'])]; WY=[s for s in D['seg'] if re.match(r'AMP_OUT|SPK_|BL_SW|BL_GATE|BUCK_SW',s['n'])]
    if WE: m,a,b=min(((so(a,b)-(a['w']+b['w'])/2,a['n'],b['n']) for a in WE for b in WY if a['l']==b['l']),default=(99,'','')); ocen('wejście wzmacniacza z dala od jego wyjść i kluczy przetwornic',m>=3,f'najbliżej {m:.1f} mm ({a} – {b}), granica 3 mm; AUDIO_L {L["AUDIO_L"]:.0f} mm = {PF*L["AUDIO_L"]:.0f} pF za 1 kΩ nie ma znaczenia')
    print('Bez wad.' if not zle else 'ŹLE: '+'; '.join(zle)); return len(zle)
if __name__=='__main__':
    for f in (sieci,pola,dlugosci,odsprzeganie): print('\n== '+f.__name__); f()
    from sciezki import PLYTA
    if PLYTA=='HMI':
        print('\n== linie_hmi')
        if linie_hmi(): raise SystemExit(1)
