#!/usr/bin/env python3
"""srodki.py dane.json [srodki.exe] [rundy] — układa od nowa ścieżki programu, które zahaczają o własne pole lutownicze albo przelotkę i nie trafiają w ich środek; zapisuje trasy.txt.
Dane z trasy_dane.py (płytka z wpisaną miedzią), odstępy z trasy_wejscie.py, układanie w srodki.cpp. Potem trasy.py --wypelnij, DRC i trasy_normy.py. SIEC=nazwa: tylko jedna sieć, WSZYSTKIE=1: także grupy bez wad."""
import json,sys,os,runpy,subprocess,re
from sciezki import NARZ,TMP,TRASY,PLYTA
dane=sys.argv[1]; exe=sys.argv[2] if len(sys.argv)>2 else NARZ+'/srodki'; rundy=sys.argv[3] if len(sys.argv)>3 else '3'; D=json.load(open(dane,encoding='utf-8')); TR=TRASY
arg=sys.argv; sys.argv=['trasy_wejscie.py',dane,TMP+'/we.txt']; os.environ['KEX']='0'; w=runpy.run_path(NARZ+'/trasy_wejscie.py'); sys.argv=arg; nn,ix,cl,DOM,EX,W4,mk,pl=(w[k] for k in ('nn','ix','cl','DOM','DODATEK','W4','mk','pl'))
baz=lambda n,b:max(b,(.4 if n=='KILL_IN' and b<.2 else .2) if n and n.startswith('KILL') else 0)   # kill switch: 0,20 mm, KILL_IN 0,40 mm od innych ścieżek
cc=lambda n,b:' '.join(f'{cl(n,baz(n,b),d):.3f}' for d in range(8)); NR={v:k for k,v in W4.items()}; RECZNE={'GND','GND_USB'}
L=[f"SIEC {n} {DOM.get(n,0)} {EX.get(n,0)} {cc(n,.15)}" for n in nn]
wiersze=open(TR,encoding='utf-8').read().split('\n'); kl=lambda n,l,a,b:(n,l,*sorted([(round(float(a[0]),3),round(float(a[1]),3)),(round(float(b[0]),3),round(float(b[1]),3))])); prog={}
for i,q in enumerate(x.split() for x in wiersze):
    if q and q[0]=='S': prog.setdefault(kl(q[1],int(q[2]),q[3:5],q[5:7]),[]).append(i)
wier=[]
for s in D['seg']:
    if s['l'] not in W4: continue
    k=prog.get(kl(s['n'],s['l'],s['a'],s['b'])); wier.append(k if k and s['n'] not in RECZNE else None)
    L.append(f"S {ix[s['n']]} {W4[s['l']]} {0 if wier[-1] else 1} {s['a'][0]} {s['a'][1]} {s['b'][0]} {s['b'][1]} {s['w']}")
for p in D['pady']:
    th=p['drill'][0]>0; m=15 if th else mk(p['lay'])
    if p['npth']:
        r=max(p['drill'])/2; L.append("OO -1 15 "+('0 '*8 if p['ref'][0]=='H' else '.5 '*8)+f"{p['x']} {p['y']} {p['x']} {p['y']} {4.0 if p['ref'][0]=='H' else r}"); continue
    if not m: continue
    for g in p['poly']: L.append(f"OW {ix.get(p['net'],-1)} {m} {cc(p['net'],.15 if p['ref']=='U7102' else .2)} "+pl(g))
    if p['net'] and p['poly']: L.append(f"J {p['ref']}.{p['num']} {ix[p['net']]} {m} {p['x']} {p['y']} 0 {int(p['w']*p['h']<8)} "+pl(p['poly'][0]))
for v in D['via']:
    x,y=v['p']; n=v['n']; k=.4 if n=='KILL_IN' else .165 if n.startswith('KILL') else 0; o=' '.join(f'{max(cl(n,.15,d),k):.3f}' for d in range(8)); L+=[f"OO {ix[n]} 15 {o} {x} {y} {x} {y} {v['d']/2}",f"J przelotka {ix[n]} 15 {x} {y} {v['d']/2} 1 0"]
for z in D['strefy']:
    if z['rule'] and z['nt'] and mk(z['lay']): L.append(f"OW -1 {mk(z['lay'])} "+'.03 '*8+pl(z['poly']))
    if z['net']=='GND_USB': L.append(f"OW {ix['GND_USB']} 15 4 4 -9 4 4 4 4 4 "+pl(z['poly']))
if PLYTA=='ECU': L.append('OW -1 1 '+'.2 '*8+pl([(23.48,56.28),(25.72,56.28),(25.72,58.52),(23.48,58.52)]))   # NT3101
for z in D['wyp']:
    if z['name'].startswith('RM_') and not z['name'].startswith('RM_WYL') and z['l'] in W4: L+=[f"OW {ix[z['n']]} {1<<W4[z['l']]} {cc(z['n'],.2)} "+pl(z['poly']),f"Z {ix[z['n']]} {W4[z['l']]} "+pl(z['poly'])]
for a,b in zip(D['kraw'],D['kraw'][1:]+D['kraw'][:1]): L.append('OO -1 15 '+'.3 '*8+f"{a[0]} {a[1]} {b[0]} {b[1]} 0")
we,wy=TMP+'/srodki_we.txt',TMP+'/srodki_wy.txt'; open(we,'w',encoding='utf-8',newline='\n').write('\n'.join(L)+'\n'); print(subprocess.run([exe,we,wy,rundy],capture_output=True,text=True,encoding='utf-8').stdout,end='')
us=set(); no=[]
for q in (x.split() for x in open(wy,encoding='utf-8')):
    if q[0]=='U': us.update(wier[int(q[1])])
    else: no.append(f"S {q[1]} {NR[int(q[2])]} {' '.join(q[3:])}")
if no: open(TR,'w',encoding='utf-8',newline='\n').write('\n'.join([x for i,x in enumerate(wiersze) if i not in us and x]+no)+'\n')
print('odcinków usuniętych',len(us),'nowych',len(no))
