#!/usr/bin/env python3
"""trasy_porzadek.py dane.json trasy_we.txt trasy_wy.txt [drc.json] — porządkowanie wyniku trasy.cpp:
usuwa ślepe końce i zbędne przelotki, skraca przeskoki między bliskimi przelotkami tej samej sieci, poszerza ścieżki tam, gdzie zostaje odstęp 0,15 mm."""
import json,sys,math,numpy as np
from collections import defaultdict
D=json.load(open(sys.argv[1],encoding='utf-8')); S=[]; V=[]
for l in open(sys.argv[2],encoding='utf-8'):
    q=l.split()
    if q and q[0]=='S': S.append([q[1],int(q[2]),float(q[3]),float(q[4]),float(q[5]),float(q[6]),float(q[7])])
    if q and q[0]=='V': V.append([q[1],float(q[2]),float(q[3]),float(q[4]),float(q[5])])
KL=D['klasy']; ODST={'WN':3.0,'WN_250V':1.5,'USB_IZO':4.0}
r=lambda x:round(x,2)
moje={(s[0],s[1],*sorted(((r(s[2]),r(s[3])),(r(s[4]),r(s[5]))))) for s in S}; mojev={(v[0],r(v[1]),r(v[2])) for v in V}
reka=[t for t in D['seg'] if (t['n'],t['l'],*sorted(((r(t['a'][0]),r(t['a'][1])),(r(t['b'][0]),r(t['b'][1]))))) not in moje]; rekav=[v for v in D['via'] if (v['n'],r(v['p'][0]),r(v['p'][1])) not in mojev]
print('ścieżek programu',len(S),'ręcznych',len(reka),'| przelotek programu',len(V),'ręcznych',len(rekav))
def odl(a,B):   # odległość odcinka a=(ax,ay,bx,by) od tablicy odcinków B[:,4]
    ax,ay,bx,by=a; cx,cy,dx,dy=B.T
    def p(px,py,x0,y0,x1,y1): ux,uy=x1-x0,y1-y0; t=np.clip(((px-x0)*ux+(py-y0)*uy)/np.maximum(ux*ux+uy*uy,1e-12),0,1); return np.hypot(px-x0-t*ux,py-y0-t*uy)
    m=np.minimum(np.minimum(p(cx,cy,ax,ay,bx,by),p(dx,dy,ax,ay,bx,by)),np.minimum(p(ax,ay,cx,cy,dx,dy),p(bx,by,cx,cy,dx,dy)))
    f=lambda ox,oy,px,py,qx,qy:(px-ox)*(qy-oy)-(py-oy)*(qx-ox)
    x=(f(ax,ay,bx,by,cx,cy)*f(ax,ay,bx,by,dx,dy)<0)&(f(cx,cy,dx,dy,ax,ay)*f(cx,cy,dx,dy,bx,by)<0); return np.where(x,0,m)
nety={n:i for i,n in enumerate(sorted({p['net'] for p in D['pady']}|{s[0] for s in S}|{t['n'] for t in D['seg']}|{z['net'] for z in D['strefy']}))}; NAZ=list(nety)
def zbuduj():
    global A
    A={}
    for l in range(5):
        L=[]
        for p in D['pady']:
            if l in p['lay'] or p['drill'][0]>0:
                for g in p['poly']: L+=[(*a,*b,.1 if p['ref']=='U1201' else 0,nety[p['net']],0) for a,b in zip(g,g[1:]+g[:1])]   # U1201: odstęp z footprintu 0,2 mm
                if p['npth']: L.append((p['x'],p['y'],p['x'],p['y'],max(p['drill'])+.3,-2,0))
        for t in reka:
            if t['l']==l: L.append((*t['a'],*t['b'],t['w'],nety[t['n']],0))
        for v in rekav: L.append((*v['p'],*v['p'],v['d'],nety[v['n']],0))
        for v in V: L.append((v[1],v[2],v[1],v[2],v[3],nety[v[0]],0))
        for i,s in enumerate(S):
            if s[1]==l: L.append((*s[2:6],s[6],nety[s[0]],i+1))
        k=D['kraw']; L+=[(*a,*b,.3,-3,0) for a,b in zip(k,k[1:]+k[:1])]
        for z in D['strefy']:
            if z['rule'] and z['nt'] and l in z['lay']: L+=[(*a,*b,-.3,-4,0) for a,b in zip(z['poly'],z['poly'][1:]+z['poly'][:1])]   # zakaz ścieżek: odstęp 0
        A[l]=np.array(L)
def luz(net,l,a):   # najmniejszy zapas: największa szerokość, przy której zostają wymagane odstępy
    T=A[l]; m=T[:,5]!=nety[net]; T=T[m]; d=odl(a,T[:,:4])-T[:,4]/2; kl=ODST.get(KL.get(net),.15)
    w=np.array([max(kl,ODST.get(KL.get(NAZ[int(n)]),.15)) if n>=0 else max(.15,0) for n in T[:,5]]); return 2*(d-w).min()
# 1. przeskok między bliskimi przelotkami tej samej sieci
zbuduj(); zm=1; skrot=0
while zm:
    zm=0
    for i,a in enumerate(V):
        for b in V[i+1:]:
            if a[0]!=b[0] or math.hypot(a[1]-b[1],a[2]-b[2])>=(a[4]+b[4])/2+.25: continue
            nar=lambda s:s[0]==a[0] and all(min(math.hypot(x-c[1],y-c[2]) for c in (a,b))<.02 for x,y in ((s[2],s[3]),(s[4],s[5])))
            S[:]=[s for s in S if not nar(s)]   # odcinki prosto między nimi przestają być potrzebne
            KA={s[1] for s in S if s[0]==a[0] and any(math.hypot(x-a[1],y-a[2])<.02 for x,y in ((s[2],s[3]),(s[4],s[5])))}; KB={s[1] for s in S if s[0]==a[0] and any(math.hypot(x-b[1],y-b[2])<.02 for x,y in ((s[2],s[3]),(s[4],s[5])))}
            print('  bliskie przelotki',a[:3],b[:3],KA,KB)
            for zost,usu,K in ((a,b,KB),(b,a,KA)):   # drugą przelotkę zastępują odcinki do pierwszej na wszystkich jej warstwach
                if all(luz(a[0],l,(zost[1],zost[2],usu[1],usu[2]))>=.15 for l in K):
                    V.remove(usu); [S.append([a[0],l,zost[1],zost[2],usu[1],usu[2],.15]) for l in K]; skrot+=1; zm=1; zbuduj(); break
            if zm: break
        if zm: break
# 2. ślepe końce
def w_wielokacie(p,g):
    x,y=p; c=False
    for (ax,ay),(bx,by) in zip(g,g[1:]+g[:1]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: c=not c
    return c
pol=defaultdict(list)
for p in D['pady']:
    for l in range(5):
        if l in p['lay'] or p['drill'][0]>0: pol[p['net'],l]+=p['poly']
for z in D['wyp']:
    if not z['name'].startswith('RM_WYL'): pol[z['n'],z['l']].append(z['poly'])
usun=0
while True:
    zle=[]; per=defaultdict(list)
    for s in S: per[s[0],s[1]].append(s)
    for t in reka: per[t['n'],t['l']].append([t['n'],t['l'],*t['a'],*t['b'],t['w']])
    vn=defaultdict(list)
    for v in V: vn[v[0]].append((v[1],v[2],v[3]/2))
    for v in rekav: vn[v['n']].append((*v['p'],v['d']/2))
    for s in S:
        for x,y in ((s[2],s[3]),(s[4],s[5])):
            if any(math.hypot(x-a,y-b)<=q+.001 for a,b,q in vn[s[0]]): continue
            q=[u for u in per[s[0],s[1]] if u is not s]
            if q:
                B=np.array([u[2:6] for u in q]); W=np.array([u[6] for u in q])
                if (odl((x,y,x,y),B)<=W/2+.001).any(): continue
            if any(w_wielokacie((x,y),g) or odl((x,y,x,y),np.array([(*a,*b) for a,b in zip(g,g[1:]+g[:1])])).min()<=s[6]/2 for g in pol[s[0],s[1]]): continue
            zle.append(s); break
    if not zle: break
    for s in zle: print('  ślepy koniec',s); S.remove(s); usun+=1
# krótkie odcinki leżące w całości na jednej szerszej ścieżce (KiCad widzi w nich ślepy koniec): zastąpione łącznikiem do końca tej ścieżki
def prostuj_zakladki():
    n=0; zgl=[]
    for v in (json.load(open(sys.argv[4],encoding='utf-8'))['violations'] if len(sys.argv)>4 else []):
        if v['type']=='track_dangling': q=v['items'][0]; zgl.append((q['description'].split('[')[1].split(']')[0],q['pos']['x']-60,q['pos']['y']-40))
    for s in list(S):
        if math.hypot(s[2]-s[4],s[3]-s[5])>.8 or not any(g[0]==s[0] and min(math.hypot(g[1]-s[2],g[2]-s[3]),math.hypot(g[1]-s[4],g[2]-s[5]))<.02 for g in zgl): continue
        in_=[u for u in S if u is not s and u[0]==s[0] and u[1]==s[1]]+[[t['n'],t['l'],*t['a'],*t['b'],t['w']] for t in reka if t['n']==s[0] and t['l']==s[1]]; e=[(s[2],s[3]),(s[4],s[5])]
        H=[[k for k,u in enumerate(in_) if odl((*q,*q),np.array([u[2:6]]))[0]<=(u[6]+s[6])/2] for q in e]
        pv=[any(v[0]==s[0] and math.hypot(v[1]-q[0],v[2]-q[1])<=v[3]/2 for v in V) or any(v['n']==s[0] and math.dist(v['p'],q)<=v['d']/2 for v in rekav) or any(w_wielokacie(q,g) for g in pol[s[0],s[1]]) for q in e]
        for i in (0,1):
            w=[k for k in H[i] if k in H[1-i]]
            if pv[i] or not w or any(k not in w for k in H[i]): continue
            u=max((in_[k] for k in w),key=lambda u:math.hypot(u[2]-u[4],u[3]-u[5])); q=e[1-i]; k=min(((u[2],u[3]),(u[4],u[5])),key=lambda c:math.dist(c,q)); d=math.dist(k,q); S.remove(s); n+=1; print('  zakładka',s,'->',k if d>.01 else 'usunięta')
            if d>.01: S.append([s[0],s[1],*q,*k,s[6]])
            break
    return n
zak=prostuj_zakladki()
# przelotki, które łączą mniej niż dwie warstwy
def warstwy(v):
    k=set()
    for l in range(5):
        if any(u[1]==l and odl((v[1],v[2],v[1],v[2]),np.array([u[2:6]]))[0]<=v[3]/2+u[6]/2-.02 for u in S if u[0]==v[0]) or any(t['l']==l and t['n']==v[0] and odl((v[1],v[2],v[1],v[2]),np.array([[*t['a'],*t['b']]]))[0]<=v[3]/2+t['w']/2-.02 for t in reka) or any(w_wielokacie((v[1],v[2]),g) for g in pol[v[0],l]): k.add(l)
    return k
zb=[v for v in V if len(warstwy(v))<2]
for v in zb: print('  zbędna przelotka',v); V.remove(v)
# 3. poszerzanie
zbuduj(); CEL=defaultdict(lambda:.2); CEL.update({n:.5 for n in 'VDD3_3 VDD5 VDD5_IGN VSOUT1 VDDA USB_VBUS VDD6 VBAT_PROT GND_USB IGN_GATE GND_FW TCI_F1 TCI_Z1 VBAT_IN VBAT_F'.split()}); CEL.update({'GND':.4,'GND_IGN':.6,**{f'OUT{i}':.3 for i in range(1,9)},'INJ1_OUT':.3,'INJ2_OUT':.3,'RLY_N':.3,'CLAMP_K':.3,'LAMP_OUT':.8})
prz=sum(math.hypot(s[2]-s[4],s[3]-s[5]) for s in S if s[6]<.2); szer=0
for i in sorted(range(len(S)),key=lambda i:-math.hypot(S[i][2]-S[i][4],S[i][3]-S[i][5])):
    s=S[i]; c=max(CEL[s[0]],s[6])
    if s[6]>=c: continue
    m=luz(s[0],s[1],tuple(s[2:6]))-.004
    for w in (.8,.6,.5,.4,.3,.25,.2):
        if w<=c and w>s[6] and w<=m: s[6]=w; T=A[s[1]]; T[T[:,6]==i+1,4]=w; szer+=1; break
po=sum(math.hypot(s[2]-s[4],s[3]-s[5]) for s in S if s[6]<.2); cal=sum(math.hypot(s[2]-s[4],s[3]-s[5]) for s in S)
print(f'skróty {skrot}, usunięte ślepe końce {usun}, zbędne przelotki {len(zb)}, poszerzone odcinki {szer}; ścieżek 0,15 mm: było {prz:.0f} mm, jest {po:.0f} mm z {cal:.0f} mm')
# 4. przelotki zszywające wylewkę GND z płaszczyznami In1 i In4: co ok. 6 mm, tylko tam, gdzie nie zabierają miejsca niczemu
import miedz
W=miedz.WYL; gv=[(v[1],v[2]) for v in V if v[0]=='GND']+[tuple(v['p']) for v in rekav if v['n']=='GND']+[(p['x'],p['y']) for p in D['pady'] if p['net']=='GND' and p['drill'][0]>0]; RZ=defaultdict(list); zs=0
for z in D['wyp']:
    if z['name'].startswith('RM_') and z['n']!='GND': RZ[z['l']].append((z['poly'],np.array([(*a,*b) for a,b in zip(z['poly'],z['poly'][1:]+z['poly'][:1])])))
zbuduj(); OTW=np.array([(p['x'],p['y'],max(p['drill'])/2) for p in D['pady'] if p['drill'][0]>0]+[(*v['p'],v['h']/2) for v in rekav]+[(v[1],v[2],v[4]/2) for v in V]); ZV=[z['poly'] for z in D['strefy'] if z['rule'] and z['nv']]; PADY=np.array([(*a,*b) for p in D['pady'] for g in p['poly'] for a,b in zip(g,g[1:]+g[:1])])
for yy in np.arange(1.2,111,.4):
    for xx in np.arange(1.2,79,.4):
        x,y=float(round(xx,2)),float(round(yy,2)); q=(x,y,x,y)
        if not w_wielokacie((x,y),W) or min(math.hypot(x-a,y-b) for a,b in gv)<6: continue
        if (np.hypot(OTW[:,0]-x,OTW[:,1]-y)-OTW[:,2]).min()<.15+.3 or any(w_wielokacie((x,y),g) or odl(q,np.array([(*a,*b) for a,b in zip(g,g[1:]+g[:1])])).min()<.3 for g in ZV): continue
        if odl(q,PADY).min()<.45 or any(w_wielokacie((x,y),g) for p in D['pady'] if abs(p['x']-x)<8 and abs(p['y']-y)<8 for g in p['poly']): continue
        if any(luz('GND',l,q)<.64 for l in range(5)) or any(w_wielokacie((x,y),g) or odl(q,e).min()<.5 for l in range(5) for g,e in RZ[l]): continue
        V.append(['GND',x,y,.6,.3]); gv.append((x,y)); zs+=1
print('przelotki zszywające GND',zs)
with open(sys.argv[3],'w',encoding='utf-8',newline='\n') as f:
    for s in S: f.write('S %s %d %.3f %.3f %.3f %.3f %.3f\n'%tuple(s))
    for v in V: f.write('V %s %.3f %.3f %.2f %.2f\n'%tuple(v))
