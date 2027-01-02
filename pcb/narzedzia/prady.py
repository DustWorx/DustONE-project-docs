#!/usr/bin/env python3
"""prady.py dane.json : opór, spadek i straty obwodów dużego prądu z prawdziwego kształtu miedzi (siatka 0,1 mm, 80 °C; miedź 35 µm z wierzchu, 30 µm wewnątrz = JLCPCB 1 oz; „--wewn 15.2” = 0,5 oz) i przyrost temperatury płytki;
potem pozostałe obwody z prądem (HMI, cewka rozrusznika, wtryskiwacze, zasilanie ECU, diody gaszące) z granicą oporu; przekroczenie = kod 1. Numpy, scipy, PIL (Python z FreeCAD)."""
import json,sys,math,numpy as np; from sciezki import ROZMIAR; from PIL import Image,ImageDraw; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve; from scipy.ndimage import uniform_filter
D=json.load(open(sys.argv[1],encoding='utf-8')); G=.1; RHO=1.72e-8*(1+.00393*60); RS=RHO/35e-6; GW=(float(sys.argv[sys.argv.index('--wewn')+1]) if '--wewn' in sys.argv else 30)/35; Z={0:0,1:.2,2:.55,4:1.05,5:1.4,3:1.6}; NX,NY=ROZMIAR[0]*10+1,ROZMIAR[1]*10+1; S=4
def raster(net,L):
    im=Image.new('1',(NX*S,NY*S)); d=ImageDraw.Draw(im); T=lambda p:((p[0]/G+.5)*S,(p[1]/G+.5)*S)
    for z in D['wyp']:
        if z['n']==net and z['l']==L: d.polygon([T(p) for p in z['poly']],fill=1)
    for t in D['seg']:
        if t['n']==net and t['l']==L:
            w=t['w']/G*S; a,b=T(t['a']),T(t['b']); d.line([a,b],fill=1,width=max(1,round(w)))
            for q in (a,b): d.ellipse([q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2],fill=1)
    for v in D['via']:
        if v['n']==net: q=T(v['p']); r=v['d']/2/G*S; d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=1)
    for p in D['pady']:
        if p['net']==net and (L in p['lay'] or p['drill'][0]>0):
            for g in p['poly']: d.polygon([T(q) for q in g],fill=1)
    return np.asarray(im,dtype=np.float32).reshape(NY,S,NX,S).mean((1,3))>=.5
def licz(net,zrodla,masa):
    LL=[0,2,4,3]; M={L:raster(net,L) for L in LL}; ix={}; n=0
    for L in LL: a=-np.ones((NY,NX),int); k=M[L].sum(); a[M[L]]=np.arange(n,n+k); n+=k; ix[L]=a
    I=[];J=[];g=[]
    for L in LL:
        a=ix[L]
        for p,q in ((a[:,:-1],a[:,1:]),(a[:-1],a[1:])): m=(p>=0)&(q>=0); I.append(p[m]);J.append(q[m]);g.append(np.full(m.sum(),(1 if L in (0,3) else GW)/RS))
    pion=[(v['p'],v['h']) for v in D['via'] if v['n']==net]+[((p['x'],p['y']),max(p['drill'])) for p in D['pady'] if p['net']==net and p['drill'][0]>0]; nz=[]
    for (x,y),h in pion:
        c,r=round(x/G),round(y/G); K=max(1,int(h/2/G)); prs=[(c+i,r+j) for i in range(-K,K+1) for j in range(-K,K+1) if math.hypot(i,j)<=K+.1]
        for A,B in zip(LL,LL[1:]):
            q=[(ix[A][b,a],ix[B][b,a]) for a,b in prs if ix[A][b,a]>=0 and ix[B][b,a]>=0]
            if not q: # warstwa pośrednia bez miedzi: łącz dalej
                continue
            gz=math.pi*h*1e-3*25e-6/(RHO*(Z[B]-Z[A])*1e-3)
            for a,b in q: nz.append((a,b,gz/len(q)))
        obecne=[L for L in LL if ix[L][r,c]>=0]
        for A,B in zip(obecne,obecne[1:]):
            if LL.index(B)-LL.index(A)>1:
                gz=math.pi*h*1e-3*25e-6/(RHO*(Z[B]-Z[A])*1e-3); q=[(ix[A][b,a],ix[B][b,a]) for a,b in prs if ix[A][b,a]>=0 and ix[B][b,a]>=0]
                for a,b in q: nz.append((a,b,gz/len(q)))
    if nz: I.append(np.array([q[0] for q in nz]));J.append(np.array([q[1] for q in nz]));g.append(np.array([q[2] for q in nz]))
    I=np.concatenate(I);J=np.concatenate(J);g=np.concatenate(g); b=np.zeros(n); diag=np.zeros(n)
    def kom(p):
        im=Image.new('1',(NX,NY)); d=ImageDraw.Draw(im); [d.polygon([(q[0]/G,q[1]/G) for q in gg],fill=1) for gg in p['poly']]; L=0 if p['drill'][0]>0 or 0 in p['lay'] else 3; a=ix[L][np.asarray(im)]; return a[a>=0]
    for p,pr in zrodla: k=kom(p); b[k]+=pr/len(k)
    for p in masa:
        for L in LL:
            c,r=round(p['x']/G),round(p['y']/G); a=ix[L][r-4:r+5,c-4:c+5].ravel(); a=a[a>=0]; diag[a]=1e6
    A=coo_matrix((np.concatenate([-g,-g]),(np.concatenate([I,J]),np.concatenate([J,I]))),shape=(n,n)).tocsr(); d=np.zeros(n); np.add.at(d,I,g); np.add.at(d,J,g)
    from scipy.sparse import diags
    # spójność: tylko komórki połączone z masą
    from scipy.sparse.csgraph import connected_components
    _,lab=connected_components(A,directed=False); ok=np.isin(lab,np.unique(lab[diag>0])); zle=[p['ref']+'.'+p['num'] for p,_ in zrodla if not ok[kom(p)].any()]
    diag2=diag+np.where(ok,0,1.0); V=spsolve((A+diags(d+diag2)).tocsc(),b*ok)
    P=np.zeros(n); e=g*(V[I]-V[J])**2; np.add.at(P,I,e/2); np.add.at(P,J,e/2)
    moc=np.zeros((NY,NX)); gest=0; gdzie=None
    for L in LL:
        q=np.zeros((NY,NX)); q[M[L]]=P[ix[L][M[L]]]; moc+=q
        j=np.sqrt(np.maximum(uniform_filter(q,10),0)*(1 if L in (0,3) else GW)/RS)/G*1.0; j[~M[L]]=0   # A na mm szerokości, średnio w oknie 1 mm
        if j.max()>gest: gest=j.max(); r,c=np.unravel_index(j.argmax(),j.shape); gdzie=('F','','In2','B','In3')[L],round(c*G,1),round(r*G,1)
    vmax=max(V[kom(p)].mean() for p,_ in zrodla); return vmax,moc,gest,gdzie,zle
pad=lambda r,net:[p for p in D['pady'] if p['ref']==r and p['net']==net]
suma=np.zeros((NY,NX)); PR=dict(OUT1=7.5,OUT2=7.5,OUT3=7.5,OUT4=7.5,OUT5=7.5,OUT6=7.5,OUT7=7.5,OUT8=7.5)
from sciezki import PLYTA
if PLYTA=='ECU':
    WY=[]
    for i,(n,I) in enumerate(PR.items()):
        u=f'U510{i//2+1}'; q=pad(u,n); v,m,g,gd,zle=licz(n,[(p,I/len(q)) for p in q],pad('J8101',n)); WY.append((n,I,v,m.sum(),g,gd,zle)); suma+=m*(30/60)**2   # rozkład przy sumie 30 A
    q=[pad(f'U510{i}','VBAT_IN')[0] for i in range(1,5)]; v,m,g,gd,zle=licz('VBAT_IN',[(p,7.5) for p in q],pad('J8101','VBAT_IN')); WY.append(('VBAT_IN',30,v,m.sum(),g,gd,zle)); suma+=m
    print('obwód     prąd    opór     spadek   straty   największa gęstość (okno 1 mm)')
    for n,I,v,P,g,gd,zle in WY: print(f'{n:8s} {I:5.1f} A {v/I*1e3:6.2f} mΩ {v*1e3:6.1f} mV {P:6.2f} W   {g:4.1f} A/mm @ {gd}',('NIEPOŁĄCZONE '+str(zle)) if zle else '')
    # temperatura: rozchodzenie ciepła w płaszczyznach In1 i In4 (70 µm Cu) i konwekcja 10 W/m²K z obu stron, bez płyty Al
    def temp(moc):
        k=10; nx,ny=NX//k,NY//k; q=moc[:ny*k,:nx*k].reshape(ny,k,nx,k).sum((1,3)); N=nx*ny; id_=np.arange(N).reshape(ny,nx); kt=380*70e-6+.3*1.6e-3; h=20*1e-6
        I=np.concatenate([id_[:,:-1].ravel(),id_[:-1].ravel()]);J=np.concatenate([id_[:,1:].ravel(),id_[1:].ravel()]); g=np.full(len(I),kt); d=np.full(N,h); np.add.at(d,I,g);np.add.at(d,J,g)
        from scipy.sparse import diags
        A=coo_matrix((np.concatenate([-g,-g]),(np.concatenate([I,J]),np.concatenate([J,I]))),shape=(N,N))+diags(d); return spsolve(A.tocsc(),q.ravel()).reshape(ny,nx)
    t=temp(suma); r,c=np.unravel_index(t.argmax(),t.shape); print(f'przy 30 A łącznie (3,75 A na kanał): straty w miedzi {suma.sum():.2f} W, przyrost średniej temperatury płytki najwyżej {t.max():.1f} K @ x {c}, y {r} (bez płyty Al)')
# pozostałe obwody z prądem: sieć, od, do, prąd [A], granica oporu [mΩ], opis
if PLYTA=='ECU':
    OB=[('VBAT_IN','Q5401','J8101',1,60,'HMI: akumulator - Q5401 (zwarcie do 49 A przez kilka ms)'),('HMI_SW','Q5401','F5401',1,20,'HMI: Q5401 - F5401'),('HMI_PWR','F5401','J8101',1,20,'HMI: F5401 - złącze'),
    ('RLY_N','J8101','Q5202',6,40,'cewka przekaźnika rozrusznika, do 5 s'),('RLY_N','D5203','J8101',6,80,'gaszenie cewki rozrusznika, ok. 30 ms'),('CLAMP_K','D5203','D5204',6,80,'gaszenie cewki rozrusznika'),('OUT3','D5204','J8101',6,80,'gaszenie cewki rozrusznika'),
    ('INJ1_OUT','U5501','J8101',2,80,'wtryskiwacz 1 (B/C)'),('INJ2_OUT','U5501','J8101',2,80,'wtryskiwacz 2 (B/C)'),
    ('VBAT_IN','D1102','J8101',1,40,'zasilanie ECU: złącze - D1102'),('VBAT_D','D1102','F1101',1,20,'zasilanie ECU: D1102 - F1101'),('VBAT_F','F1101','R1101',1,30,'zasilanie ECU: F1101 - R1101'),('VBAT_PROT','R1101','U1201.1/29',1,40,'zasilanie ECU: R1101 - PMIC'),
    ('COIL_OUT','Q3501','J3101',10,10,'cewka TCI: złącze - Q3501 (B/C)'),('TCI_E','Q3501.3','R3501',10,5,'cewka TCI: Q3501 - bocznik (B/C)'),('GND_IGN','R3501','J3101',10,20,'cewka TCI: bocznik - złącze (B/C)'),
    ('EXC_IN','J3101','D3102',3.5,10,'uzwojenie: złącze - dioda D3102'),('EXC_HOT','D3102','Q3103',3.5,10,'uzwojenie: D3102 - Q3103 (STOP)'),('EXC_HOT','D3102','Q3102',3.5,10,'uzwojenie: D3102 - Q3102'),('EXC_HOT','D3102','D3101',3.5,10,'uzwojenie: D3102 - D3101'),('CAP_HV','D3101','C3101.1/C3102.1',3.5,20,'ładowanie kondensatora 400 V'),
    ('CAP_HV','Q3101','C3101.1',3.5,20,'rozładowanie kondensatora, prąd średni'),('COIL_OUT','C3102.2','J3101',3.5,10,'kondensator - cewka'),('GND_IGN','Q3101','J3101',3.5,20,'Q3101 - złącze'),('GND_IGN','Q3102','J3101',3.5,20,'Q3102 - złącze'),('GND_IGN','Q3103','J3101',3.5,10,'Q3103 - złącze (STOP)'),('COIL_OUT','D3107','J3101',3.5,10,'cewka: D3107 - złącze'),('GND_IGN','D3107','J3101',3.5,20,'D3107 - złącze'),
    ('PMIC_SDN6','L1201','U1201',1,20,'przetwornica VDD6'),('VDD6','L1201','U1201',1,20,'VDD6 - PMIC'),('VSOUT1','J8101','U1201',.1,300,'zasilanie czujników 5 V')]
    OB+=[(f'OUT{i}',f'D515{i}','J8101',7.5,40,f'dioda gasząca OUT{i}, impuls') for i in range(1,9)]+[('GND_FW','D5151','Q5101',7.5,20,'masa diod gaszących')]
else:   # HMI: prądy z arkuszy H1 i H5 (wejście i dioda 1 A = prąd trzymania bezpiecznika w ECU 0,75 A z zapasem, klucz podświetlenia 3 A w szczycie, diody ekranu 80 mA)
    OB=[('HMI_PWR','J801','D101',1,10,'12 V: złącze - dioda D101'),('HMI_PWR','J801','C101',1,10,'12 V: złącze - C101'),('VBAT_HMI','D101','U101',1,10,'12 V: dioda - przetwornica 3,15 V'),('VBAT_HMI','D101','L501',1,15,'12 V: dioda - dławik podświetlenia'),
    ('BUCK_SW','U101','L101',1,5,'przetwornica: U101 - dławik'),('BUCK_SW','D102','L101',1,5,'przetwornica: dioda - dławik'),('VDD3_15','L101','C105.1/C106.1/C107.1/C108.1',1,5,'3,15 V: dławik - kondensatory'),
    ('VDD3_15','L101','J401.2/3/4/5',.1,60,'3,15 V: ekran'),('VDD3_15','L101','U301',.25,80,'3,15 V: układ graficzny'),('VDD3_15','L101','U201',.1,120,'3,15 V: procesor'),('VDD3_15','L101','U302',.05,250,'3,15 V: pamięć'),('VDD3_15','L101','U601',.02,400,'3,15 V: nadajnik CAN'),
    ('BL_SW','L501','Q501',3,5,'podświetlenie: dławik - klucz'),('BL_SW','L501','C502',3,5,'podświetlenie: dławik - C502'),('BL_SEC','C502','L501',3,5,'podświetlenie: C502 - dławik'),('BL_SEC','L501','D501',3,5,'podświetlenie: dławik - dioda D501'),('BL_CS','Q501','R501',3,5,'podświetlenie: klucz - rezystor pomiarowy'),
    ('BL_VOUT','D501','C503.1/C504.1',3,5,'podświetlenie: dioda - kondensatory'),('BL_VOUT','D501','R502.1/R503.1',.1,20,'podświetlenie: dioda - R502, R503'),('BL_ANODE','R502.2/R503.2','J401',.1,40,'podświetlenie: diody ekranu'),
    ('BL_DRV','U501','R506',.5,60,'podświetlenie: sterowanie bramki'),('BL_GATE','R506','Q501',.5,20,'podświetlenie: bramka'),('BL_IVCC','U501','C506',.5,20,'podświetlenie: zasilanie bramki'),('VBAT_HMI','D101','U501',.05,300,'12 V: układ podświetlenia'),
    ('VBAT_HMI','D101','U102',.1,300,'12 V: stabilizator 5 V CAN'),('VDD5_CAN','U102','U601',.1,40,'5 V: nadajnik CAN'),('VBAT_HMI','D101','U702',.1,300,'12 V: podświetlenie przycisków'),('KEY_LED_OUT','R714','J801',.05,300,'podświetlenie przycisków'),
    ('VDD1V2','U301.2/25/57','C301.1/C302.1/C303.1/C304.1/C305.1',.15,80,'1,2 V układu graficznego (1 % napięcia przy 0,15 A)'),
    ('VDD3_15','L101','R907',.08,200,'3,15 V: wzmacniacz głośniczka'),('VDD_AMP','C906','U901',.4,10,'wzmacniacz: C906 - U901 (szczyt 3,15 V / 8 Ω)'),('AMP_OUT_P','U901','FB901',.4,10,'wzmacniacz: wyjście +'),('AMP_OUT_N','U901','FB902',.4,10,'wzmacniacz: wyjście −'),('SPK_P','FB901','J901',.4,30,'głośniczek +'),('SPK_N','FB902','J901',.4,30,'głośniczek −')]
wyb=lambda s,n:[p for p in D['pady'] if p['ref']==s.split('.')[0] and ('.' not in s or p['num'] in s.split('.')[1].split('/')) and p['net']==n]
print('\npozostałe obwody: sieć, prąd, opór / granica, spadek, największa gęstość'); zly=0
for n,z,m,I,gr,o in OB:
    a,b=wyb(z,n),wyb(m,n); v,_,g,gd,zle=licz(n,[(p,I/len(a)) for p in a],b); r=v/I*1e3; q=r>gr or bool(zle); zly+=q
    print(f'{n:10s}{I:5.1f} A {r:6.1f} / {gr:3d} mΩ {v*1e3:6.0f} mV {g:5.1f} A/mm @ {gd}  {o}','<-- ZA DUŻO' if q else '')
# masa: opór od pola elementu przez miedź tej strony i przelotki do płaszczyzny In1 / In4 i największy prąd jednej przelotki; dla ESD i kondensatorów liczy się krótka droga
def masa(r,siec='GND',R=14):
    pp=[p for p in D['pady'] if p['ref']==r and p['net']==siec and p['drill'][0]==0]; L=0 if 0 in pp[0]['lay'] else 3; M=RM[L]
    cx=sum(p['x'] for p in pp)/len(pp); cy=sum(p['y'] for p in pp)/len(pp); c0,c1=max(0,int((cx-R)/G)),min(NX,int((cx+R)/G)); r0,r1=max(0,int((cy-R)/G)),min(NY,int((cy+R)/G)); m=M[r0:r1,c0:c1]; n=int(m.sum()); ix=-np.ones(m.shape,int); ix[m]=np.arange(n)
    I=[];J=[]
    for p,q in ((ix[:,:-1],ix[:,1:]),(ix[:-1],ix[1:])): k=(p>=0)&(q>=0); I.append(p[k]);J.append(q[k])
    I=np.concatenate(I);J=np.concatenate(J);g=np.full(len(I),1/RS); d=np.zeros(n); np.add.at(d,I,g);np.add.at(d,J,g); zw=[]
    for (x,y),h in [(v['p'],v['h']) for v in D['via'] if v['n']==siec]+[((p['x'],p['y']),max(p['drill'])) for p in D['pady'] if p['net']==siec and p['drill'][0]>0]:
        c,w=round(x/G)-c0,round(y/G)-r0; K=max(1,int(h/2/G)); k=[ix[w+j,c+i] for i in range(-K,K+1) for j in range(-K,K+1) if math.hypot(i,j)<=K+.1 and 0<=w+j<m.shape[0] and 0<=c+i<m.shape[1] and ix[w+j,c+i]>=0]
        if k: gz=math.pi*h*1e-3*25e-6/(RHO*.2e-3); d[k]+=gz/len(k); zw.append((k,gz,(x,y)))
    im=Image.new('1',(m.shape[1],m.shape[0])); q=ImageDraw.Draw(im); [q.polygon([(e[0]/G-c0,e[1]/G-r0) for e in gg],fill=1) for p in pp for gg in p['poly']]; k=ix[np.asarray(im)]; k=k[k>=0]; b=np.zeros(n); b[k]=1/len(k)
    from scipy.sparse import diags; from scipy.sparse.csgraph import connected_components
    A=coo_matrix((np.concatenate([-g,-g]),(np.concatenate([I,J]),np.concatenate([J,I]))),shape=(n,n)).tocsr(); _,lab=connected_components(A,directed=False); dob=np.unique([lab[i] for z in zw for i in z[0]]); ok=np.isin(lab,dob)
    if not ok[k].any(): return float('inf'),1,0
    V=spsolve((A+diags(d+np.where(ok,0,1.0))).tocsc(),b*ok); pr=[gz*V[k].mean() for k,gz,_ in zw]; return V[k].mean()*1e3,max(pr),sum(x>.05 for x in pr)
RM={L:raster('GND',L) for L in (0,3)}
if PLYTA=='ECU':
    MASA=[('Q5101',7.5,5,'masa diod gaszących'),('Q5202',6,10,'cewka przekaźnika rozrusznika'),('D1101',30,3,'ochrona wejścia 12 V, impuls'),('NT3101',5,5,'punkt łączenia masy zapłonu'),('U5501',4,3,'wtryskiwacze'),('U1201',2,3,'PMIC')]
    MASA+=[(r,1,10,'kondensator zasilania') for r in 'C1101 C1102 C1103 C1104 C1105 C1209 C1210 C1211 C1212 C1213 C1302 C3244'.split()]+[(p['ref'],1,20,'dioda ESD') for p in D['pady'] if p['net']=='GND' and p['ref'][:3] in('D42','D43','D91','D61')]
else:
    MASA=[('D102',1,5,'dioda przetwornicy 3,15 V'),('U101',1,8,'przetwornica 3,15 V'),('R501',3,3,'klucz podświetlenia'),('L501',3,5,'dławik podświetlenia'),('D601',30,5,'dioda ESD CAN'),('C801',30,4,'masa obudowy, wyładowanie'),('U501',.5,10,'układ podświetlenia'),('U702',.1,10,'podświetlenie przycisków'),('U102',.1,10,'stabilizator 5 V')]
    MASA+=[(r,1,10,'kondensator mocy') for r in 'C101 C102 C103 C105 C106 C107 C108 C501 C503 C504'.split()]+[(f'C{k}',.3,20,'kondensator przy pinie') for k in (110,111,201,202,203,204,205,206,207,208,209,210,301,302,303,304,305,306,307,308,309,310,401,402,506,602,603,706,707)]
print('\nmasa: opór do płaszczyzny / granica, przelotki z prądem, prąd największej przelotki')
for r,I,gr,o in MASA:
    v,u,k=masa(r); q=v>gr or u*I>2.5 and I<30; zly+=q; print(f'{r:7s}{I:5.1f} A {v:6.1f} / {gr:2d} mΩ  przelotek {k:2d}, największa {u*I:5.2f} A  {o}','<-- ŹLE' if q else '')
sys.exit(1 if zly else 0)
