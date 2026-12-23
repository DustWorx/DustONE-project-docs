#!/usr/bin/env python3
"""Kontrola projektu KiCad: netlista repozytorium = schemat KiCad = płytka; DRC."""
from sciezki import *
import re,sys,collections,pcbnew,subprocess
from przypisanie import *
D=PROJ+'/DustONE-ECU'
wz={(r,q):s for (r,p),s in siec.items() for q in pole(r,p) if s!='NC'}
subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadsexpr','-o',TMP+'/n.net',D+'.kicad_sch'],capture_output=True)
t=open(TMP+'/n.net').read(); k={}
for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]+)"\)(.*?)(?=\n\s*\(net \(code|\Z)',t,re.S):
    for a in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)',m[2]):
        if not m[1].startswith('unconnected-'): k[(a[1],a[2])]=m[1].lstrip('/')
b=pcbnew.LoadBoard(D+'.kicad_pcb'); p={}
for f in b.GetFootprints():
    for q in f.Pads():
        if q.GetNumber() and q.GetNetname(): p[(f.GetReference(),q.GetNumber())]=q.GetNetname()
roz=lambda a,b: sorted({x for x in set(a)|set(b) if a.get(x)!=b.get(x)})
print('piny: repozytorium',len(wz),'schemat',len(k),'płytka',len(p)); print('różnice repo–schemat:',roz(wz,k)[:8],len(roz(wz,k)),'| repo–płytka:',roz(wz,p)[:8],len(roz(wz,p)))
if '--drc' in sys.argv:
    pcbnew.WriteDRCReport(b,TMP+'/drc.txt',pcbnew.EDA_UNITS_MILLIMETRES,True)
    r=open(TMP+'/drc.txt').read(); c=collections.Counter(re.findall(r'^\[(\w+)\]',r,re.M)); print('DRC:',dict(c))
