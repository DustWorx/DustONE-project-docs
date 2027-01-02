#!/usr/bin/env python3
"""jlcpcb.py dane.json — płytka (ECU albo PLYTA=HMI) z granicami JLCPCB dla płytek wielowarstwowych i miedzi zewnętrznej 1 oz (jlcpcb.com/capabilities/pcb-capabilities, odczyt 27.12.2026), liczone z geometrii, niezależnie od DRC KiCad.
Otwory: do obcej miedzi na każdej warstwie, otwór do otworu, pierścienie, wiertła, szczeliny. Przekroczenie = kod 1. Dane: trasy_dane.py; Python z numpy."""
import json,sys,math,re,numpy as np
from sciezki import *
D=json.load(open(sys.argv[1],encoding='utf-8')); NZW=MIEDZ; X0,Y0=60.0,40.0
# granica [mm], opis; źródło: tabela „Rigid PCB Capabilities”, wiersze Multilayer
GR=dict(via_otw=.20,via_pole=.45,via_miedz=.20,pth_miedz_zewn=.28,pth_miedz_wewn=.30,npth_miedz=.20,pierscien=.15,otw_otw=.20,pad_pad=.45,npth=.50,owal=.50,sciezka=.09,pole_smd=.25)
# otwory: rodzaj, sieć, odcinek osi (owal: dwa końce), promień, element
O=[('via',v['n'],np.array(v['p']),np.array(v['p']),v['h']/2,'',v['d']/2-v['h']/2) for v in D['via']]
t=open(PLIK+'.kicad_pcb',encoding='utf-8').read()
for f in re.split(r'\n\s*(?=\(footprint ")',t)[1:]:
    r=re.search(r'"Reference" "([^"]+)"|fp_text reference "([^"]+)"',f); r=r[1] or r[2]; a=re.search(r'\n\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',f); fx,fy,fk=float(a[1])-X0,float(a[2])-Y0,math.radians(float(a[3] or 0))
    for b in re.split(r'\(pad (?=")',f)[1:]:
        d=re.search(r'\(drill (oval )?([\d.]+)(?: ([\d.]+))?',b)
        if not d: continue
        q=re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',b); px,py,pk=float(q[1]),float(q[2]),math.radians(float(q[3] or 0)); s=re.search(r'\(size ([\d.]+) ([\d.]+)',b); n=re.search(r'\(net \d+ "([^"]*)"\)',b)
        c=np.array([fx+px*math.cos(fk)+py*math.sin(fk),fy-px*math.sin(fk)+py*math.cos(fk)]); dx=float(d[2]); dy=float(d[3] or d[2]); w=min(dx,dy); L=(max(dx,dy)-w)/2; os_=np.array([math.cos(pk),-math.sin(pk)]) if dx>=dy else np.array([math.sin(pk),math.cos(pk)])
        rodz='npth' if 'np_thru_hole' in b[:40] else 'pth'; O.append((rodz,n[1] if n else ('' if rodz=='npth' else '?'+r+'.'+b.split('"')[1]),c-os_*L,c+os_*L,w/2,r,min(float(s[1])-dx,float(s[2])-dy)/2))
def odl(a,b,P,Q):   # odległość odcinka a-b od odcinków P[i]-Q[i]
    def pkt(p,A,B):
        v=B-A; w=(v*v).sum(-1); u=np.clip(((p-A)*v).sum(-1)/np.where(w==0,1,w),0,1); return np.hypot(*np.moveaxis(p-A-u[...,None]*v,-1,0))
    r=np.minimum(pkt(a,P,Q),pkt(b,P,Q))
    if (a!=b).any(): r=np.minimum(r,np.minimum(pkt(P,a,b),pkt(Q,a,b)))
    return r
def wsr(p,W):       # punkt w wielokącie
    A,B=W; k=((A[:,1]>p[1])!=(B[:,1]>p[1])); x=A[:,0]+(p[1]-A[:,1])*(B[:,0]-A[:,0])/np.where(B[:,1]==A[:,1],1,B[:,1]-A[:,1]); return (k&(p[0]<x)).sum()%2==1
M=[]
for L in range(len(NZW)):
    P,Q,W,N,op,wiel=[],[],[],[],[],[]
    for s in D['seg']:
        if s['l']==L: P.append(s['a']);Q.append(s['b']);W.append(s['w']/2);N.append(s['n']);op.append('ścieżka')
    for v in D['via']: P.append(v['p']);Q.append(v['p']);W.append(v['d']/2);N.append(v['n']);op.append('przelotka')
    for z,o in [(z['poly'],(z['n'],'pole miedzi')) for z in D['wyp'] if z['l']==L]+[(g,(p['net'] or '?'+p['ref']+'.'+p['num'],p['ref']+'.'+p['num'])) for p in D['pady'] if not p['npth'] and (L in p['lay'] or p['drill'][0]>0) for g in p['poly']]:
        zz=np.array(z,float); wiel.append(((zz,np.roll(zz,-1,0)),o,zz.min(0),zz.max(0))); P+=z;Q+=z[1:]+z[:1];W+=[0]*len(z);N+=[o[0]]*len(z);op+=[o[1]]*len(z)
    P,Q,W=np.array(P,float),np.array(Q,float),np.array(W,float); M.append((P,Q,W,np.array(N),np.array(op),wiel,np.minimum(P,Q)-W[:,None],np.maximum(P,Q)+W[:,None]))
wady=[]; naj={}
def zapisz(k,d,o,gr):
    if k not in naj or d<naj[k][0]: naj[k]=(d,o,gr)
    if d<gr-1e-3: wady.append(f'{k}: {d:.3f} < {gr:.2f} mm  {o}')
for rodz,n,a,b,r,ref,pier in O:
    g=f"{ref or 'przelotka'} {n} @ {a[0]:.2f},{a[1]:.2f}"
    if rodz=='via': zapisz('przelotka: otwór',2*r,g,GR['via_otw']); zapisz('przelotka: średnica pola (bez dopłaty)',2*r+2*pier,g,GR['via_pole']); zapisz('przelotka: pierścień',pier,g,.10)
    elif rodz=='pth': zapisz('otwór elementu: pierścień',pier,g,GR['pierscien']); zapisz('otwór elementu: najmniejszy, także szczelina',2*r,g,GR['owal'])
    else: zapisz('otwór bez metalizacji: najmniejszy',2*r,g,GR['npth'])
    for L in range(len(NZW)):
        P,Q,W,N,op,wiel,lo,hi=M[L]; z0=np.minimum(a,b)-r-1; z1=np.maximum(a,b)+r+1; j=np.where((hi[:,0]>z0[0])&(lo[:,0]<z1[0])&(hi[:,1]>z0[1])&(lo[:,1]<z1[1]))[0]; j=j[N[j]!=n] if n else j   # tylko miedź do 1 mm od otworu
        d=odl(a,b,P[j],Q[j])-W[j]-r if len(j) else np.array([9.]); i=int(d.argmin()); dm=float(d[i]); i=j[i] if len(j) else 0
        if any(o[0]!=n and (u<=a).all() and (a<=v).all() and wsr(a,z) for z,o,u,v in wiel): dm=-9.
        k={'via':'przelotka: otwór do obcej miedzi','pth':'otwór elementu do obcej miedzi, '+('wewnątrz' if NZW[L].startswith('In') else 'z wierzchu'),'npth':'otwór bez metalizacji do miedzi'}[rodz]
        zapisz(k,dm,f'{g} {NZW[L]} — {op[i]} {N[i]}',GR['via_miedz'] if rodz=='via' else GR['npth_miedz'] if rodz=='npth' else GR['pth_miedz_wewn'] if NZW[L].startswith('In') else GR['pth_miedz_zewn'])
A=np.array([o[2] for o in O]);B=np.array([o[3] for o in O]);R=np.array([o[4] for o in O]); el=np.array([o[0]!='via' for o in O])
for i,o in enumerate(O[:-1]):
    d=odl(o[2],o[3],A[i+1:],B[i+1:])-R[i+1:]-o[4]
    for m,k,gr in ((~(el[i+1:]&el[i]),'otwór do otworu (przelotki)',GR['otw_otw']),(el[i+1:]&el[i],'otwór do otworu (elementy)',GR['pad_pad'])):
        if m.any(): j=int(np.where(m,d,9).argmin()); zapisz(k,float(d[j]),f"{o[5] or 'przelotka'} {o[1]} @ {o[2][0]:.2f},{o[2][1]:.2f} — {O[i+1+j][5] or 'przelotka'} {O[i+1+j][1]}",gr)
for s in D['seg']: zapisz('ścieżka: szerokość',s['w'],f"{s['n']} {NZW[s['l']]}",GR['sciezka'])
for p in D['pady']:
    if p['drill'][0]==0 and p['lay']:
        q=np.array(sum(p['poly'],[])); e=[np.ptp(q@np.array([math.cos(k),math.sin(k)])) for k in (0,math.pi/4,math.pi/2,3*math.pi/4)]; zapisz('pole SMD: najmniejszy wymiar',float(min(e)),p['ref']+'.'+p['num'],GR['pole_smd'])
print(f'otworów: przelotki {sum(o[0]=="via" for o in O)}, elementy {sum(o[0]=="pth" for o in O)}, bez metalizacji {sum(o[0]=="npth" for o in O)}')
for k,(d,o,gr) in naj.items(): print(f'{k:52s} {d:6.3f}  (granica {gr:.2f})  {o}')
print('\n'.join(sorted(set(wady))[:40])); print('JLCPCB, wad:',len(wady)); sys.exit(1 if wady else 0)
