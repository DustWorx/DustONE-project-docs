#!/usr/bin/env python3
"""prady.py dane.json : opór, spadek i straty obwodów dużego prądu z prawdziwego kształtu miedzi (siatka 0,1 mm, 35 µm, 80 °C) i przyrost temperatury płytki. Numpy, scipy, PIL (Python z FreeCAD)."""
import json,sys,math,numpy as np; from PIL import Image,ImageDraw; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve; from scipy.ndimage import uniform_filter
D=json.load(open(sys.argv[1],encoding='utf-8')); G=.1; RHO=1.72e-8*(1+.00393*60); RS=RHO/35e-6; Z={0:0,1:.2,2:.55,4:1.05,5:1.4,3:1.6}; NX,NY=801,1121; S=4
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
        for p,q in ((a[:,:-1],a[:,1:]),(a[:-1],a[1:])): m=(p>=0)&(q>=0); I.append(p[m]);J.append(q[m]);g.append(np.full(m.sum(),1/RS))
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
        j=np.sqrt(np.maximum(uniform_filter(q,10),0)/RS)/G*1.0; j[~M[L]]=0   # A na mm szerokości, średnio w oknie 1 mm
        if j.max()>gest: gest=j.max(); r,c=np.unravel_index(j.argmax(),j.shape); gdzie=('F','','In2','B','In3')[L],round(c*G,1),round(r*G,1)
    vmax=max(V[kom(p)].mean() for p,_ in zrodla); return vmax,moc,gest,gdzie,zle
pad=lambda r,net:[p for p in D['pady'] if p['ref']==r and p['net']==net]
suma=np.zeros((NY,NX)); PR=dict(OUT1=7.5,OUT2=7.5,OUT3=7.5,OUT4=7.5,OUT5=7.5,OUT6=7.5,OUT7=7.5,OUT8=7.5)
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
