#!/usr/bin/env python3
"""Rozmieszczenie elementów HMI: dane dla programu sa.cpp (wspólny z ECU), kilka prób równolegle, najlepsza → uklad_hmi.txt.
Prawie wszystko stoi na B, a sa.cpp układa stronę F, więc płytka idzie do niego w odbiciu lustrzanym (x → W − x, obrót ze zmienionym znakiem).
Użycie: rozmiesc_hmi.py [sekundy] [liczba prób] [--od uklad.txt] [--tylko REF,REF: reszta stoi jak w --od]"""
from uklad_hmi import *
import subprocess, math
WY=TU+'/uklad_hmi.txt'; TYLKO=set()
def wczytaj(p): return {l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(p) if l.strip()}
def lustro(q): x,y,r,s=q; return W-x,y,(-r)%360,s
def eksport(plik,start=None):
    refs=sorted(el); idx={r:i for i,r in enumerate(refs)}; nety=sorted(set(siec.values())); nid={n:i for i,n in enumerate(nety)}; o=open(plik,'w')
    kl={f:i for i,f in enumerate(sorted({fp(r) for r in refs}))}; ark={a:i for i,a in enumerate(sorted({el[r]['arkusz'] for r in refs}))}
    print(len(refs)+len(OTWORY)+len(ZAKAZ),len(nety),W,H,file=o)
    for n in nety: print(SLABE.get(n,WAGA_SIECI.get(n,1.0)),0,file=o)
    for r in refs:
        F,B,pads=geom(fp(r))
        if r=='J801': F=[]
        l=luz(r); F=[(a-l,b-l,c+l,d+l) for a,b,c,d in F]
        st=STALE.get(r) or (start or {}).get(r) or START.get(r); fix=int(r in STALE or bool(TYLKO) and r not in TYLKO); m=lustro(st) if st else None; spod=int(bool(st) and st[3]=='F'); ob=OBSZAR.get(r); net={}
        for p in pins[r]: net[pole(r,p)]=siec[(r,p)]
        print(r,0,0,fix,int(st is not None),*(m[:3] if m else (0,0,0)),spod,len(F),len(B),len(pads),kl[fp(r)],ark[el[r]['arkusz']],*((W-ob[2],ob[1],W-ob[0],ob[3]) if ob else (-1,-1,-1,-1)),file=o)
        for q in F+B: print(*[f'{v:.3f}' for v in q],file=o)
        for q in pads: print(f'{q[1]:.3f} {q[2]:.3f} {q[3]:.3f} {q[4]:.3f}',nid.get(net.get(q[0]),-1),q[5],file=o)
    for i,(x,y,rw) in enumerate(OTWORY):
        k=[(rw*math.cos(a*math.pi/16),rw*math.sin((a+1)*math.pi/16)) for a in range(8)]
        print(f'H{i+1}',0,3,1,1,W-x,y,0,0,8,8,0,-1,-1,-1,-1,-1,-1,file=o)
        for w,h in k+k: print(f'{-w:.3f} {-h:.3f} {w:.3f} {h:.3f}',file=o)
    for i,(x0,y0,x1,y1,b) in enumerate(ZAKAZ):
        w,h=(x1-x0)/2,(y1-y0)/2; g=b=='B'; print(f'K{i+1}',0,3,1,1,W-x0-w,y0+h,0,0,int(g),int(not g),0,-1,-1,-1,-1,-1,-1,file=o); print(-w,-h,w,h,file=o)
    A=[]
    for r,l in P.items():
        for cel,w in l:
            c,q=cel.split('.'); j=[k for k,p in enumerate(geom(fp(c))[2]) if p[0]==q][0]; net=next((siec[(c,p)] for p in pins[c] if pole(c,p)==q),None)
            moj=[k for k,p in enumerate(geom(fp(r))[2]) if any(p[0]==pole(r,pp) and siec[(r,pp)]==net for pp in pins[r])]; A.append((idx[r],moj[0] if moj else -1,idx[c],j,w))
    print(len(A),file=o)
    for a in A: print(*a,file=o)
    print(0,file=o); print(1,file=o); print(0,.8,.8,W-XL-.8,H-.8,file=o); o.close()
def odleglosci(R,prog=4.5):
    # przywiązania o wadze >= 5: odległość od pola części do pinu, przy którym ma stać
    zle=[]
    for r,l in P.items():
        for cel,w in l:
            if w<5: continue
            c,q=cel.split('.'); net=next(siec[(c,p)] for p in pins[c] if pole(c,p)==q); wsp=lambda e: [(p[0],tr(p[1],p[2],*R[e][:3],R[e][3])) for p in geom(fp(e))[2]]
            a=next(v for n,v in wsp(c) if n==q); b=[v for n,v in wsp(r) if any(pole(r,pp)==n and siec[(r,pp)]==net for pp in pins[r])] or [R[r][:2]]; d=min(math.hypot(a[0]-v[0],a[1]-v[1]) for v in b)
            if d>prog: zle.append((round(d,1),r,cel))
    print('dalej niż',prog,'mm od swojego pinu:',sorted(zle,reverse=True))
def main(sek=50,prob=12,start=None):
    exe=TMP+'/sa.exe'; zr=NARZ+'/sa.cpp'
    if not os.path.exists(exe) or os.path.getmtime(exe)<os.path.getmtime(zr): subprocess.run(['g++','-O3','-march=native','-std=c++17','-static','-o',exe,zr],check=True)
    tmp=f'{TMP}/{os.path.basename(WY)[:-4]}'; os.makedirs(tmp,exist_ok=True); eksport(tmp+'/we.txt',start); pr=[]
    for s in range(prob): pr.append(subprocess.Popen([exe,tmp+'/we.txt',f'{tmp}/wy{s}.txt',str(sek),str(s+1),'6' if start else '30','6' if start else '40'],stderr=subprocess.PIPE,text=True))
    wyn=[]
    for s,p in enumerate(pr):
        e=p.communicate()[1]; k=e.strip().splitlines()[-1]; f=k.split(); d=dict(zip(f[2::1],f[3::1])); nk=int(f[f.index('nakladki')+1]); wl=float(f[f.index('dlugosc')+1]); pz=float(f[-1]); wyn.append((nk>0,wl*1+pz*120,s,nk,wl,pz,e))
    wyn.sort()
    for w in wyn: print(f'próba {w[2]+1}: nakładki {w[3]}, długość połączeń {w[4]:.0f} mm, średnie przywiązanie {w[5]:.2f} mm')
    b=wyn[0]; print('\n'.join(b[6].strip().splitlines()[:-1])); R={r:lustro(q) for r,q in wczytaj(f'{tmp}/wy{b[2]}.txt').items() if r in el}
    R={r:(x,y,k,'F' if s=='B' else 'B') for r,(x,y,k,s) in R.items()}; odleglosci(R)
    with open(WY,'w',newline='\n') as o:
        for r in sorted(R): x,y,k,s=R[r]; print(r,f'{x:g} {y:g} {k:g}',s,file=o)
if __name__=='__main__':
    a=[x for x in sys.argv[1:]]; st=None
    if '--do' in a: i=a.index('--do'); WY=a[i+1]; a=a[:i]+a[i+2:]
    for q in [x for x in a if '=' in x]: a.remove(q); r,v=q.split('='); OBSZAR[r]=tuple(map(float,v.split(',')))   # próba: element w prostokącie
    if '--tylko' in a: i=a.index('--tylko'); TYLKO=set(a[i+1].split(',')); a=a[:i]+a[i+2:]
    if '--od' in a: i=a.index('--od'); st=wczytaj(a[i+1]); a=a[:i]+a[i+2:]
    main(float(a[0]) if a else 50,int(a[1]) if len(a)>1 else 12,st)
