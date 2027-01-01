#!/usr/bin/env python3
"""Zasilacz podświetlenia (H5, strona ściany) stoi naprzeciw wejścia taśmy ekranu: ile zakłóceń przechodzi na linie obrazu.
Pole elektryczne: przekrój płytki przy brzegu, równanie Laplace'a metodą różnic skończonych (masy In1 i In2 kończą się 0,4 mm od brzegu, taśma 0,7 mm nad F, potem wznosi się do panelu).
Ta sama warstwa B: miedź BL_SW i BL_SEC obok linii obrazu idących od drabinek RN401–RN407 do przelotek gniazda, odstęp z położeń w uklad_hmi.txt.
Pole magnetyczne dławika L501: szacunek z góry, bez jego ekranu i bez mas płytki. Błąd = kod 1."""
import sys, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
E0=8.854                                              # fF/mm
U,ZBOCZE=85.0,14e-9                                   # V, s: szczyt na kluczu i najszybsze zbocze (scripts/podswietlenie.py)
R_LINII=160+47                                        # om: najsłabsze wyjście BT818Q (0,4 V / 2,5 mA) i drabinka 47 om
ZAPAS=0.3*3.15-0.4                                    # V: próg stanu niskiego ILI9488 minus najwyższy stan niski BT818Q
DLUGOSC=30.0                                          # mm: miedź BL_SW wzdłuż brzegu, z zapasem (L501–Q501 to 15 mm)
def pojemnosc(x_sw,masy=True,h=.1):
    """fF na mm długości między miedzią BL_SW (od x_sw mm od brzegu) a całą taśmą; druga liczba: pojemność BL_SW do wszystkiego"""
    X=np.arange(-10,12+h/2,h); Z=np.arange(-5,6+h/2,h); n,m=len(X),len(Z); xc,zc=(X[1:]+X[:-1])/2,(Z[1:]+Z[:-1])/2   # z: 0 = B, 0,2 = In2, 1,3 = In1, 1,5 = F
    e=np.ones((n-1,m-1)); e[np.ix_(xc>0,(zc>0)&(zc<1.5))]=4.4; e=np.pad(e,1,mode='edge'); V=np.full((n,m),np.nan); gx,gz=np.meshgrid(X,Z,indexing='ij')
    V[(0,-1),:]=0; V[:,(0,-1)]=0
    if masy:
        for z in (.2,1.3): V[(np.abs(gz-z)<h/2)&(gx>=.4-1e-6)]=0
    zt=np.where(gx>6.9,np.nan,np.where(gx>0,2.2+(6.9-gx)/6.9*2.9,5.1)); ta=np.abs(gz-zt)<=h/2+1e-9; V[ta]=0; sw=(np.abs(gz)<h/2)&(gx>=x_sw-1e-6)&(gx<=8.5); V[sw]=1
    i=np.arange(n*m).reshape(n,m); r,c,d=[],[],[]
    for a,b,g in ((i[:-1,:],i[1:,:],(e[1:-1,:-1]+e[1:-1,1:])/2),(i[:,:-1],i[:,1:],(e[:-1,1:-1]+e[1:,1:-1])/2)):
        a,b,g=a.ravel(),b.ravel(),g.ravel(); r+=[a,b,a,b]; c+=[a,b,b,a]; d+=[g,g,-g,-g]
    A=sp.csr_matrix((np.concatenate(d),(np.concatenate(r),np.concatenate(c))),shape=(n*m,)*2); v=V.ravel(); k=~np.isnan(v); u=np.where(k,v,0.)
    u[~k]=sl.spsolve(A[~k][:,~k].tocsc(),-A[~k][:,k]@v[k]); q=A@u*E0; return -q[ta.ravel()].sum(),q[sw.ravel()].sum()
def obok(d,w=.2,h=.05):
    """fF na mm długości między miedzią BL_SW a linią o szerokości w na tej samej warstwie, d mm dalej; masa In2 0,2 mm nad nimi"""
    X=np.arange(-2,d+w+2+h/2,h); Z=np.arange(-3,.2+h/2,h); n,m=len(X),len(Z); zc=(Z[1:]+Z[:-1])/2; e=np.ones((n-1,m-1)); e[:,zc>0]=4.4; e=np.pad(e,1,mode='edge')
    V=np.full((n,m),np.nan); gx,gz=np.meshgrid(X,Z,indexing='ij'); V[(0,-1),:]=0; V[:,(0,-1)]=0; pow_=np.abs(gz)<h/2; V[pow_&(gx<=1e-6)]=1; li=pow_&(gx>=d-1e-6)&(gx<=d+w+1e-6); V[li]=0
    i=np.arange(n*m).reshape(n,m); r,c,g_=[],[],[]
    for a,b,g in ((i[:-1,:],i[1:,:],(e[1:-1,:-1]+e[1:-1,1:])/2),(i[:,:-1],i[:,1:],(e[:-1,1:-1]+e[1:,1:-1])/2)):
        a,b,g=a.ravel(),b.ravel(),g.ravel(); r+=[a,b,a,b]; c+=[a,b,b,a]; g_+=[g,g,-g,-g]
    A=sp.csr_matrix((np.concatenate(g_),(np.concatenate(r),np.concatenate(c))),shape=(n*m,)*2); v=V.ravel(); k=~np.isnan(v); u=np.where(k,v,0.)
    u[~k]=sl.spsolve(A[~k][:,~k].tocsc(),-A[~k][:,k]@v[k]); return -(A@u*E0)[li.ravel()].sum()
def odstep_linii():
    """mm od najbliższego pola BL_SW albo BL_SEC do pasa linii obrazu po stronie B"""
    from uklad_hmi import ZAKAZ,siec,geom,fp,tr,os,TU
    P={l.split()[0]:(*map(float,l.split()[1:4]),l.split()[4]) for l in open(os.path.join(TU,'uklad_hmi.txt')) if l.strip()}
    pas=next(z for z in ZAKAZ if z[4]=='B' and z[1]==19.5); m=max((tr(q[1],q[2],*P[r])[0]+max(q[3],q[4])/2,r) for r in {r for (r,_),s in siec.items() if s in('BL_SW','BL_SEC')} for q in geom(fp(r))[2] if siec.get((r,q[0])) in('BL_SW','BL_SEC')); return pas[0]-m[0],m[1]
def main():
    c,cc=pojemnosc(1.0); c2,_=pojemnosc(1.0,h=.05); b,_=pojemnosc(1.0,False); wzor=E0*4.4*7.5/.2
    u=max(c,c2)*DLUGOSC*1e-15*U/ZBOCZE*R_LINII
    print(f'pojemność BL_SW – taśma {c:.2f} fF/mm (siatka 2 × gęstsza {c2:.2f}); bez mas w środku {b:.1f} fF/mm; sprawdzian: BL_SW do masy {cc:.0f} wobec {wzor:.0f} fF/mm ze wzoru płaskiego')
    print(f'pole elektryczne: cały prąd z taśmy w jednej linii {u*1e3:.1f} mV wobec {ZAPAS*1e3:.0f} mV zapasu; bez mas byłoby {b*DLUGOSC*1e-15*U/ZBOCZE*R_LINII*1e3:.0f} mV')
    n,t=10,1/400e3/2; fi=14*t/n; mom=fi*3.6e-3/(4e-7*np.pi); r=6e-3; B=2e-7*mom/r**3; um=B*(.3e-3*25e-3)/t   # założenie: 10 zwojów, cały strumień wychodzi na zewnątrz jak z otwartej cewki; oczko taśmy 0,3 × 25 mm w odległości 6 mm
    print(f'pole magnetyczne L501, gdyby był bez ekranu i bez mas pod spodem: {um*1e3:.0f} mV wobec {ZAPAS*1e3:.0f} mV')
    d,kto=odstep_linii(); cb,cb2=obok(d),obok(d,h=.1); ub=max(cb,cb2)*25*1e-15*U/ZBOCZE*R_LINII   # 25 mm: cała wysokość pasa linii
    print(f'ta sama warstwa: od {kto} do linii obrazu {d:.1f} mm, {cb:.3f} fF/mm (siatka 2 × rzadsza {cb2:.3f}), {ub*1e3:.1f} mV')
    ok=ub<ZAPAS/10 and d>0 and u<ZAPAS/10 and um<ZAPAS/5 and abs(cc/wzor-1)<.3 and abs(c-c2)<.5*max(c,c2); print('Bez wad.' if ok else 'BŁĄD'); return 0 if ok else 1
if __name__=='__main__': sys.exit(main())
