#!/usr/bin/env python3
"""Wpisuje miedź do DustONE-ECU.kicad_pcb (PLYTA=HMI: DustONE-HMI.kicad_pcb) jako tekst (format KiCad 7): ręczną z miedz.py i ścieżki sygnałowe z trasy.txt (wynik trasy.cpp).
Poprzednie ścieżki, przelotki i strefy z miedz.py są zastępowane; wypełnienie stref liczy potem przestaw.py (funkcja wypelnij)."""
from sciezki import *
import re, sys, os, uuid, math
PCB=PLIK+'.kicad_pcb'; X0,Y0=60.0,40.0; W=('F.Cu','In1.Cu','In2.Cu','B.Cu','In3.Cu')   # numery warstw w wyniku trasy.cpp
def liczba(v): s=f'{v:.6f}'.rstrip('0').rstrip('.'); return '0' if s in('-0','') else s
def ident(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'dustone/'+s))
def polacz(S):
    """nachodzące na siebie pola jednej sieci na jednej warstwie → jeden wielokąt (KiCad zgłasza przecinające się strefy)"""
    import pcbnew; g={}; o=[]
    for n,net,l,pr,c,pol,p in S: g.setdefault((net,l,pr,c,pol),[]).append((n,p))
    for (net,l,pr,c,pol),q in g.items():
        s=pcbnew.SHAPE_POLY_SET()
        for n,p in q:
            a=pcbnew.SHAPE_POLY_SET(); a.NewOutline()
            for x,y in p: a.Append(round(x*1e6),round(y*1e6))
            s.BooleanAdd(a)
        for i in range(s.OutlineCount()):
            assert s.HoleCount(i)==0,(net,l,'otwór w polu'); u=s.Outline(i); w=[(u.CPoint(k).x/1e6,u.CPoint(k).y/1e6) for k in range(u.PointCount())]
            w=[b for a,b,d in zip([w[-1]]+w,w,w[1:]+w[:1]) if abs((b[0]-a[0])*(d[1]-b[1])-(b[1]-a[1])*(d[0]-b[0]))>1e-7]   # bez punktów na prostej
            x0=[n for n,p in q if any(u.PointInside(pcbnew.VECTOR2I(round(sum(t[0] for t in p[:3])/3*1e6),round(sum(t[1] for t in p[:3])/3*1e6))) for _ in (0,))]
            o.append(((x0 or [f'{q[0][0]}_{i}'])[0],net,l,pr,c,pol,w))
    assert len({z[0] for z in o})==len(o),[z[0] for z in o]; return o
def przytnij(odc,prz,sciezki,przel,luzne=()):
    """wolne końce ręcznych ścieżek sygnałowych (do 0,2 mm) na warstwach wewnętrznych skrócone do miejsca, w którym dołącza się program (bez ślepych odcinków)"""
    def rzut(c,a,b):
        L=(b[0]-a[0])**2+(b[1]-a[1])**2; u=max(0,min(1,((c[0]-a[0])*(b[0]-a[0])+(c[1]-a[1])*(b[1]-a[1]))/L)); q=(a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1])); return math.dist(c,q),q
    o=[]; ile=0
    for i,(net,l,w,p) in enumerate(odc):
        if (i in luzne or l in('In2.Cu','In3.Cu') and w<=.2) and len(p)>1:
            s=[c for n,m,A,B in sciezki if n==net and m==l for c in (A,B)]+[(x,y) for n,d,h,x,y in list(prz)+list(przel) if n==net]
            r=[(a,b) for j,(n,m,_,q) in enumerate(odc) if j!=i and n==net and m==l for a,b in zip(q,q[1:])]+[(A,B) for n,m,A,B in sciezki if n==net and m==l]
            s+=[q[k] for j,(n,m,_,q) in enumerate(odc) if j!=i and n==net and m==l for k in (0,-1)]
            for kon in (0,1):
                p=p[::-1]
                if kon==0 and i in luzne: continue
                if any(math.dist(p[-1],c)<.08 for c in s) or any(rzut(p[-1],a,b)[0]<.08 for a,b in r if a!=b): continue
                ile+=1; q=list(p)
                while len(q)>1:
                    k=[(math.dist(q[-2],e),e) for d,e in (rzut(c,q[-2],q[-1]) for c in s) if d<.08]
                    if k: d,e=max(k); q=q[:-1]+([(round(e[0],4),round(e[1],4))] if d>1e-3 else []); break
                    q.pop()
                p=q
        if len(p)>1: o.append((net,l,w,p))
    if ile: print('skrócone wolne końce ręcznych ścieżek:',ile)
    return o
def reczne(plik):
    """ręczne ścieżki w postaci, w jakiej są na płytce, oraz ścieżki i przelotki programu z pliku tras"""
    miedz=reczna(); sciezki,przel=[],[]
    for q in (l.split() for l in open(plik,encoding='utf-8')) if os.path.exists(plik) else ():
        if q and q[0]=='S': sciezki.append((q[1],W[int(q[2])],(float(q[3]),float(q[4])),(float(q[5]),float(q[6]))))
        if q and q[0]=='V': przel.append((q[1],float(q[4]),float(q[5]),float(q[2]),float(q[3])))
    return przytnij(miedz.ODC,miedz.PRZ,sciezki,przel,miedz.LUZNE) if sciezki else miedz.ODC
def wpisz(plik=TRASY):
    miedz=reczna()
    t=open(PCB,encoding='utf-8',newline='').read(); nr={m[2]:m[1] for m in re.finditer(r'^  \(net (\d+) "([^"]*)"\)',t,re.M)}; o=[]
    t=re.sub(r'^  \((?:segment|via|arc) .*\n','',t,flags=re.M)
    nazwy=[s[0] for s in miedz.STREFY]; assert len(set(nazwy))==len(nazwy)
    t=re.sub(r'^  \(zone [^\n]*\(name "(?:RM_[^"]*)"\).*?^  \)\n','',t,flags=re.M|re.S)
    t=re.sub(r'^    \(filled_polygon\n.*?^    \)\n','',t,flags=re.M|re.S)   # stare wypełnienia: KiCad przypisałby nowym przelotkom sieć starej płaszczyzny
    xy=lambda p:f'{liczba(X0+p[0])} {liczba(Y0+p[1])}'
    def odcinek(net,l,w,a,b):
        if a!=b: k=f'(segment (start {xy(a)}) (end {xy(b)}) (width {liczba(w)}) (layer "{l}") (net {nr[net]}) (tstamp '; o.append('  '+k+ident(k)+'))\n')
    def przelotka(net,d,h,x,y): k=f'(via (at {xy((x,y))}) (size {liczba(d)}) (drill {liczba(h)}) (layers "F.Cu" "B.Cu") (net {nr[net]}) (tstamp '; o.append('  '+k+ident(k)+'))\n')
    for net,l,w,p in reczne(plik):
        for a,b in zip(p,p[1:]): odcinek(net,l,w,a,b)
    for q in miedz.PRZ: przelotka(*q)
    for zrodlo in (plik,):
        if not os.path.exists(zrodlo): continue
        for l in open(zrodlo,encoding='utf-8'):
            q=l.split()
            if q and q[0]=='S': odcinek(q[1],W[int(q[2])],float(q[7]),(float(q[3]),float(q[4])),(float(q[5]),float(q[6])))
            if q and q[0]=='V': przelotka(q[1],float(q[4]),float(q[5]),float(q[2]),float(q[3]))
    z=[]
    for n,net,l,pr,c,pol,p in polacz(miedz.STREFY):
        z.append(f'  (zone (net {nr[net]}) (net_name "{net}") (layer "{l}") (tstamp {ident("strefa "+n)}) (name "RM_{n}") (hatch edge 0.5)\n    (priority {pr})\n    (connect_pads {pol+" " if pol else ""}(clearance {liczba(c)}))\n    (min_thickness 0.25) (filled_areas_thickness no)\n    (fill yes (thermal_gap 0.3) (thermal_bridge_width '+('0.3' if n.startswith('WYL') else '0.8')+'))\n    (polygon\n      (pts\n'+''.join(f'        (xy {xy(q)})\n' for q in p)+'      )\n    )\n  )\n')
    i=t.index('\n  (zone ')+1; t=t[:i]+''.join(o)+''.join(z)+t[i:]
    open(PCB,'w',encoding='utf-8',newline='').write(t); print('odcinków',sum(x.startswith('  (segment') for x in o),'przelotek',sum(x.startswith('  (via') for x in o),'stref',len(z))
if __name__=='__main__':
    wpisz(*[a for a in sys.argv[1:] if not a.startswith('--')])
    if '--wypelnij' in sys.argv: from przestaw import wypelnij; wypelnij()
