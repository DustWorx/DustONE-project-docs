#!/usr/bin/env python3
"""Wpisuje miedź do DustONE-ECU.kicad_pcb jako tekst (format KiCad 7): ręczną z miedz.py i ścieżki sygnałowe z trasy.txt (wynik trasy.cpp).
Poprzednie ścieżki, przelotki i strefy z miedz.py są zastępowane; wypełnienie stref liczy potem przestaw.py (funkcja wypelnij)."""
from sciezki import *
import re, sys, os, uuid
PCB=PROJ+'/DustONE-ECU.kicad_pcb'; X0,Y0=60.0,40.0; W=('F.Cu','In1.Cu','In2.Cu','B.Cu','In3.Cu')   # numery warstw w wyniku trasy.cpp
def liczba(v): s=f'{v:.6f}'.rstrip('0').rstrip('.'); return '0' if s in('-0','') else s
def ident(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'dustone/'+s))
def wpisz(plik=NARZ+'/trasy.txt'):
    import miedz
    t=open(PCB,encoding='utf-8',newline='').read(); nr={m[2]:m[1] for m in re.finditer(r'^  \(net (\d+) "([^"]*)"\)',t,re.M)}; o=[]
    t=re.sub(r'^  \((?:segment|via|arc) .*\n','',t,flags=re.M)
    nazwy=[s[0] for s in miedz.STREFY]; assert len(set(nazwy))==len(nazwy)
    t=re.sub(r'^  \(zone [^\n]*\(name "(?:RM_[^"]*)"\).*?^  \)\n','',t,flags=re.M|re.S)
    t=re.sub(r'^    \(filled_polygon\n.*?^    \)\n','',t,flags=re.M|re.S)   # stare wypełnienia: KiCad przypisałby nowym przelotkom sieć starej płaszczyzny
    xy=lambda p:f'{liczba(X0+p[0])} {liczba(Y0+p[1])}'
    def odcinek(net,l,w,a,b):
        if a!=b: k=f'(segment (start {xy(a)}) (end {xy(b)}) (width {liczba(w)}) (layer "{l}") (net {nr[net]}) (tstamp '; o.append('  '+k+ident(k)+'))\n')
    def przelotka(net,d,h,x,y): k=f'(via (at {xy((x,y))}) (size {liczba(d)}) (drill {liczba(h)}) (layers "F.Cu" "B.Cu") (net {nr[net]}) (tstamp '; o.append('  '+k+ident(k)+'))\n')
    for net,l,w,p in miedz.ODC:
        for a,b in zip(p,p[1:]): odcinek(net,l,w,a,b)
    for q in miedz.PRZ: przelotka(*q)
    for zrodlo in (NARZ+'/trasy_moc.txt',plik):   # trasy_moc.txt: sieci dużego prądu ustalone po przeglądzie; trasy.txt: pozostałe sygnały
        if not os.path.exists(zrodlo): continue
        for l in open(zrodlo,encoding='utf-8'):
            q=l.split()
            if q and q[0]=='S': odcinek(q[1],W[int(q[2])],float(q[7]),(float(q[3]),float(q[4])),(float(q[5]),float(q[6])))
            if q and q[0]=='V': przelotka(q[1],float(q[4]),float(q[5]),float(q[2]),float(q[3]))
    z=[]
    for n,net,l,pr,c,pol,p in miedz.STREFY:
        z.append(f'  (zone (net {nr[net]}) (net_name "{net}") (layer "{l}") (tstamp {ident("strefa "+n)}) (name "RM_{n}") (hatch edge 0.5)\n    (priority {pr})\n    (connect_pads {pol+" " if pol else ""}(clearance {liczba(c)}))\n    (min_thickness 0.25) (filled_areas_thickness no)\n    (fill yes (thermal_gap 0.3) (thermal_bridge_width '+('0.3' if n.startswith('WYL') else '0.8')+'))\n    (polygon\n      (pts\n'+''.join(f'        (xy {xy(q)})\n' for q in p)+'      )\n    )\n  )\n')
    i=t.index('\n  (zone ')+1; t=t[:i]+''.join(o)+''.join(z)+t[i:]
    open(PCB,'w',encoding='utf-8',newline='').write(t); print('odcinków',sum(x.startswith('  (segment') for x in o),'przelotek',sum(x.startswith('  (via') for x in o),'stref',len(z))
if __name__=='__main__':
    wpisz(*[a for a in sys.argv[1:] if not a.startswith('--')])
    if '--wypelnij' in sys.argv: from przestaw import wypelnij; wypelnij()
