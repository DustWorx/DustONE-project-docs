#!/usr/bin/env python3
"""Kontrola projektu KiCad: netlista repozytorium = schemat KiCad = płytka; DRC. Działa w KiCad 7 i 10; kicad-cli szukany obok Pythona KiCad albo w PATH. Błąd = kod 1."""
from sciezki import *
import re,sys,os,json,collections,pcbnew,subprocess,shutil
from przypisanie import *
D=PROJ+'/DustONE-ECU'
wz={(r,q):s for (r,p),s in siec.items() for q in pole(r,p) if s!='NC'}
CLI=shutil.which('kicad-cli',path=os.path.dirname(sys.executable)) or 'kicad-cli'
subprocess.run([CLI,'sch','export','netlist','--format','kicadsexpr','-o',TMP+'/n.net',D+'.kicad_sch'],capture_output=True,check=True)
t=open(TMP+'/n.net').read(); k={}
for m in re.finditer(r'\(net\s+\(code "\d+"\)\s+\(name "([^"]+)"\)(.*?)(?=\(net\s+\(code|\Z)',t,re.S):
    for a in re.finditer(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',m[2]):
        if not m[1].startswith('unconnected-'): k[(a[1],a[2])]=m[1].lstrip('/')
b=pcbnew.LoadBoard(D+'.kicad_pcb'); p={}
for f in b.GetFootprints():
    for q in f.Pads():
        if q.GetNumber() and q.GetNetname(): p[(f.GetReference(),q.GetNumber())]=q.GetNetname()
roz=lambda a,b: sorted({x for x in set(a)|set(b) if a.get(x)!=b.get(x)})
print('piny: repozytorium',len(wz),'schemat',len(k),'płytka',len(p)); print('różnice repo–schemat:',roz(wz,k)[:8],len(roz(wz,k)),'| repo–płytka:',roz(wz,p)[:8],len(roz(wz,p)))
if '--drc' in sys.argv:
    subprocess.run([CLI,'pcb','drc','--format','json','--severity-all','-o',TMP+'/drc.json',D+'.kicad_pcb'],capture_output=True,check=True)
    r=json.load(open(TMP+'/drc.json',encoding='utf-8')); c=collections.Counter(q['type'] for q in r['violations']); n=len(r['unconnected_items']); print('DRC:',dict(c),'niepołączone:',n)
    if n or any('clearance' in q or 'short' in q or 'crossing' in q for q in c): sys.exit(1)
if not k or roz(wz,k) or roz(wz,p): sys.exit(1)
