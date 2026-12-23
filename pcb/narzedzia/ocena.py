from sciezki import *
import sys; from przypisanie import *; import uklad as U; from eksport import geom; from rysuj import tr
P={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(sys.argv[1])}
def pole_xy(r,q):
    for p in geom(fp(r))[2]:
        if p[0]==q: x,y,rot,s=P[r]; return tr(p[1],p[2],x,y,rot,s)
o=[]
for r,l in U.P.items():
    for cel,w in l:
        c,q=cel.split('.'); X,Y=pole_xy(c,q); net=[siec[(c,p)] for p in pins[c] if q in pole(c,p)][0]
        k=[pole_xy(r,a) for pp in pins[r] if siec[(r,pp)]==net for a in pole(r,pp)] or [P[r][:2]]
        d=min(abs(a-X)+abs(b-Y) for a,b in k); o.append((d*w,d,r,cel,P[r][3]))
print('przywiązania > 6 mm:',' '.join(f'{r}→{c} {d:.1f}{s}' for _,d,r,c,s in sorted(o,reverse=True) if d>6))
g=[r for r in P if r[0] not in 'HK']; print('góra',sum(P[r][3]=='F' for r in g),'spód',sum(P[r][3]=='B' for r in g))
