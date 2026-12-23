from sciezki import *
import pcbnew, sys, math
from przypisanie import *
import uklad as U
L=PROJ+'/DustONE.pretty'; cache={}
def geom(f):
    if f in cache: return cache[f]
    m=pcbnew.FootprintLoad(L,f); xs=[];ys=[]
    for g in m.GraphicalItems():
        if g.GetLayer()==pcbnew.F_CrtYd: 
            for q in (g.GetStart(),g.GetEnd()): xs.append(q.x/1e6);ys.append(q.y/1e6)
    bb=(min(xs),min(ys),max(xs),max(ys)); pads=[]
    for p in m.Pads():
        if not p.IsOnLayer(pcbnew.F_Cu) or p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: 
            if p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH: continue
        b=p.GetBoundingBox(); c=b.GetCenter()
        pads.append((p.GetNumber(),c.x/1e6,c.y/1e6,b.GetWidth()/1e6,b.GetHeight()/1e6,int(p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD)))
    F=[bb];B=[]
    if f.startswith('BatteryHolder'): F=[(-16.55,-4.05,16.55,4.05)]+[(-w,-h,w,h) for h,w in ((5.5,10.95),(7,10.25),(8.5,9.3),(10,8.0),(11,6.0),(11.75,3.8))]
    if f.startswith('TE_AMPSEAL'): F=[(-27.4,-6.6,27.4,12),(-31.2,-1.6,31.2,12),(-38.9,2.9,38.9,12)];B=[(-26.4,-8.4,26.4,8.4),(-30.2,-1.2,-26.8,2.2),(26.8,-1.2,30.2,2.2)]   # 3 mm wokół lutowanych pinów
    if f.startswith('Molex'): B=[(-7.3,-7.3,7.3,7.3),(-23.3,-2.7,-17.9,2.7),(17.9,-2.7,23.3,2.7)]
    if f.startswith('C_Film'): B=[(-15.5,-4.2,-7.0,4.2),(7.0,-4.2,15.5,4.2)]
    if f.startswith('GCT'): F=[(-6.45,-.75,6.45,6)];B=[(-6.45,-1.1,6.45,6)]
    if f[:7] in ('R_0603_','C_0603_','L_0603_'): F=[(-1.5,-.95,1.5,.95)]   # rząd co 2,0 mm: miejsce na lutowanie i przelotki
    cache[f]=(F,B,pads); return cache[f]
def main(wy,start=None):
    refs=sorted(el); idx={r:i for i,r in enumerate(refs)}; nety=sorted(set(siec.values())); nid={n:i for i,n in enumerate(nety)}
    klasy={f:i for i,f in enumerate(sorted({fp(r) for r in refs}))}; ark={a:i for i,a in enumerate(sorted({el[r]['arkusz'] for r in refs}))}
    o=open(wy,'w'); print(len(refs)+len(U.OTWORY)+len(U.ZAKAZ),len(nety),U.W,U.H,file=o)
    for n in nety:
        w=U.SLABE.get(n,U.WAGA_SIECI.get(n,1.0))
        print(w,int(bool(WN.match(n)) or 0)+2*(n in WN2),file=o)
    for r in refs:
        F,B,pads=geom(fp(r)); 
        if r in U.CIEPLO: a,b,cx,cy=U.CIEPLO[r]; B=B+[(cx-a,cy-b,cx+a,cy+b)]
        m={}
        for p in pins[r]:
            for q in pole(r,p): m[q]=siec[(r,p)]
        st=U.STALE.get(r) or (start or {}).get(r) or U.START.get(r); fix=int(r in U.STALE)
        bok=0 if tylko_gora(r) else 1
        z=strefa(r)
        if r=='U6202': z=3
        print(r,bok,z,fix,int(st is not None),*(st[:3] if st else (0,0,0)),int(bool(st) and st[3]=='B'),len(F),len(B),len(pads),klasy[fp(r)],ark[el[r]['arkusz']],*(U.OBSZAR.get(r) or (-1,-1,-1,-1)),file=o)
        for q in F+B: print(*[f'{v:.3f}' for v in q],file=o)
        for q in pads: print(f'{q[1]:.3f} {q[2]:.3f} {q[3]:.3f} {q[4]:.3f}',nid.get(m.get(q[0]),-1),q[5],file=o)
    for i,(x,y,rw) in enumerate(U.OTWORY):   # koło jako 8 prostokątów; pole = podkładka śruby (odstęp WN liczony od niej)
        k=[(rw*math.cos(a*math.pi/16),rw*math.sin((a+1)*math.pi/16)) for a in range(8)]
        print(f'H{i+1}',0,3,1,1,x,y,0,0,8,8,1,-1,-1,-1,-1,-1,-1,file=o)
        for w,h in k+k: print(f'{-w:.3f} {-h:.3f} {w:.3f} {h:.3f}',file=o)
        print(0,0,2*U.PODKLADKA,2*U.PODKLADKA,-1,1,file=o)
    for i,(x0,y0,x1,y1,b) in enumerate(U.ZAKAZ):
        w,h=(x1-x0)/2,(y1-y0)/2; f=b=='F'
        print(f'K{i+1}',0,3,1,1,x0+w,y0+h,0,0,int(f),int(not f),0,-1,-1,-1,-1,-1,-1,file=o); print(-w,-h,w,h,file=o)
    A=[]
    for r,l in U.P.items():
        for cel,w in l:
            c,q=cel.split('.'); pads=geom(fp(c))[2]; j=[k for k,p in enumerate(pads) if p[0]==q][0]
            net=[siec[(c,p)] for p in pins[c] if q in pole(c,p)]; net=net[0] if net else None
            mój=[k for k,p in enumerate(geom(fp(r))[2]) if any(p[0] in pole(r,pp) and siec[(r,pp)]==net for pp in pins[r])]
            A.append((idx[r],mój[0] if mój else -1,idx[c],j,w))
    print(len(A),file=o)
    for a in A: print(*a,file=o)
    zw=[(refs.index(a),refs.index(b)) for a,b in U.POD_KOND]; print(len(zw),file=o)
    for a in zw: print(*a,file=o)
    S=[(0,56.3,22.6,U.W-.8,47.6),(0,28,47.6,U.W-.8,U.YP),(0,.8,U.YP,U.W-.8,U.H-.8),(1,.8,U.YW0,28,U.YP),(1,28,U.YW0,55.3,U.YW1),(1,.8,.8,53,U.YW0),(2,57,.8,U.W-.8,13.9)]
    print(len(S),file=o)
    for a in S: print(*a,file=o)
    o.close()
if __name__=='__main__':
    st=None
    if len(sys.argv)>2: st={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(sys.argv[2])}
    main(sys.argv[1],st)
