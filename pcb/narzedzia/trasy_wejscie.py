#!/usr/bin/env python3
"""trasy_wejscie.py dane.json wejscie.txt — wejście programu trasy.cpp z geometrii płytki (trasy_dane.py; w płytce jest już miedź ręczna z miedz.py, bez trasy.txt).
Tu są szerokości, odstępy, koszty warstw i podział sieci na składniki do połączenia. Obwody 400 V, wyjścia mocy, zasilacz, kwarce i para USB przy gnieździe są w miedz.py."""
import re,json,sys,math,os
from collections import defaultdict
from sciezki import PLYTA,ROZMIAR
D=json.load(open(sys.argv[1],encoding='utf-8')); KL=D['klasy']; L=[]; W4={0:0,2:1,3:2,4:3}   # numer warstwy z trasy_dane.py → numer w programie (In1 i In4 to płaszczyzny masy)
SZER={**{n:float(os.environ.get('SZAS','.4')) for n in ('VDD3_3','VDD5','VDDA')},**{n:.4 for n in 'VDD5_IGN GND_IGN USB_VBUS VBAT_F VBAT_D VBAT_IN GND_FW IGN_GATE RLY_N CLAMP_K'.split()},**{n:.3 for n in 'GND GND_USB VSOUT1 VDD6 HMI_PWR HMI_SW USB_V1P8V1 USB_V1P8V2 USB_V3P3V1 CANH CANL INJ1_OUT INJ2_OUT'.split()},**{f'OUT{i}':.3 for i in range(1,9)},'VBAT_PROT':.2}   # VBAT_PROT: tylko odgałęzienia do układu CAN, wybudzania i bramkowania (miliampery); droga do przetwornicy jest w miedz.py
SZERP={('VBAT_IN','Q5401'):.8,('VBAT_IN','Q4401'):.2,**{(n,'U5501'):.2 for n in ('GND','VDD3_3','VDD5')},('VDD5','U4101'):.3}                       # szerokość do wskazanego elementu
KEX=float(os.environ.get('KEX','.15')); DODATEK={**{n:KEX for n in {p['net'] for p in D['pady']} if n.startswith('KILL') and KEX},'CAP_V_SENSE':.15,'VR_A':.15,'VR_B':.15,'VR_A_N':.15,'VR_B_N':.15,'VR_A_M':.15,'VR_B_M':.15,'IGN_GATE_CMD':.15,'KILL_IN':.25}   # odstęp 0,30 mm zamiast 0,15: czułe pomiary; KILL_IN 0,40 mm: jego zwarcie z KILL_EN1 albo KILL_OK2 odbiera STOP obu ścieżkom (kill_zwarcia.py)
DOM={**{n:1 for n in ('TCI_F1','TCI_Z1')},**{n:2 for n,c in KL.items() if c=='USB_IZO'},'EXC_V_SENSE':3,'CAP_V_SENSE':4,'LED_HV_A':5,'LIM_G':6,'KILL_IN':7}
OSTATNI={'EXC_V_SENSE_D4':3,'CAP_V_SENSE_D4':4,'LED_HV_3':5,'LIM_T2':6}            # sąsiedni węzeł łańcucha 400 V: 1,8 mm (reguła w .kicad_dru)
PLAN={'GND','GND_USB'}                                                     # każde pole osobną przelotką do płaszczyzn
BEZ={n for n,c in KL.items() if c=='WN'}|{n for n,c in KL.items() if c=='USB_IZO' and n!='GND_USB'}   # narysowane w całości w miedz.py
KOSZTW={}; PRIO={'USB_DP':9,'USB_DM':9,'CANH':8,'CANL':8,'VR_A':8,'VR_B':8}; CZULE={}; HMI=PLYTA=='HMI'
if HMI:   # ścieżki tylko na F i B, In1 i In2 to masa; linie obrazu na B (nad In2), F tylko do przeskoku
    W4={0:0,3:2}; S={p['net'] for p in D['pady'] if p['net']}; SZERP={('VDD3_15','U201'):.25,('VDD3_15','U301'):.25,('VDD1V2','U301'):.25}; OSTATNI={}; DOM={}; PLAN={'GND'}; BEZ=set()
    SZER={**{n:.4 for n in ('VDD3_15','VBAT_HMI','VDD5_CAN')},**{n:.3 for n in ('VDDA','VDD1V2','GND','BL_VOUT','KEY_LED_OUT','KEY_LED_DRV','CANH','CANL','HMI_PWR','CHASSIS')},**{n:.2 for n in ('BL_CS','BL_ANODE','CAN_TERM','CAN_VBAT')}}
    DODATEK={n:.15 for n in ('BL_CS','NRST','KEY_NODE','VBAT_SENSE','V5_SENSE','TEMP_PANEL')}; CZULE={n:.25 for n in S if n.startswith(('XTAL_','HSE_'))}   # odstęp 0,30 mm od czułych pomiarów, 0,25 mm od kwarców
    KOSZTW={n:(6,1,1,1) for n in S if n.startswith(('LCD_R','LCD_G','LCD_B','LCD_D','LCD_P','LCD_H','LCD_V','PNL_')) and n not in('LCD_RESET_N','LCD_DCX')}; PRIO={**{n:9 for n in KOSZTW},**{n:7 for n in S if n.startswith(('FLASH_','EVE_'))}}
nn=sorted({p['net'] for p in D['pady'] if p['net']}); ix={n:i for i,n in enumerate(nn)}; pl=lambda g:f"{len(g)} "+' '.join(f"{x:.4f} {y:.4f}" for x,y in g); mk=lambda l:sum(1<<W4[i] for i in l if i in W4)
def cl(net,baza,d):   # odstęp wymagany przez kształt sieci `net` od ścieżek domeny d
    k=KL.get(net,'')
    if HMI: return max(baza,CZULE.get(net,0),.2 if k=='MOC' else 0)
    if d==2: return baza if k=='USB_IZO' or not net else 4.0
    if k=='USB_IZO': return 4.0
    if k=='WN': return 1.81 if OSTATNI.get(net)==d or (d==1 and net=='COIL_OUT') else 3.0
    if k=='WN_250V' or d==1: return 1.5
    if d==7 and net in('KILL_EN1','KILL_OK2'): return .4
    return baza
cc=lambda net,b:' '.join(f'{cl(net,b,d):.3f}' for d in range(8))
def wsr(p,g):
    w=False
    for i in range(len(g)):
        (x1,y1),(x2,y2)=g[i],g[i-1]
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: w=not w
    return w
def dpo(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; q=dx*dx+dy*dy; t=0 if q==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/q)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
L.append(f'PLYTKA {ROZMIAR[0]} {ROZMIAR[1]} '+pl(D['kraw'])); L+=['BRZEG 57 72 7 .2'] if not HMI else ['K -1 10 8 '+'.03 '*8+pl([(0,0),(ROZMIAR[0],0),(ROZMIAR[0],ROZMIAR[1]),(0,ROZMIAR[1])])]; SYG=float(os.environ.get('SYG','.2')); VPAD=float(os.environ.get('VPAD','.2')); CIENKIE=os.environ.get('CIENKIE')=='1'; FILTR=re.compile(r'C4[1-4]\d\d$|C51\d\d$');   # kondensatory wolnych filtrów wejść i wyjść: masa jak przy opornikach, przez wylewkę albo własną przelotkę, gdy jest miejsce
MASA=set(os.environ.get('MASA','').split()); WYJSCIA=float(os.environ.get('WYJSCIA','0'));   # WYJSCIA=mm: tylko krótkie wyjścia, każde pole dostaje przelotkę; pola tej samej sieci bliżej niż tyle mm na tej samej warstwie mają jedną wspólną
w_net=lambda n:SZER.get(n,SYG); kls=set()
for n in nn:
    tryb=0 if n in BEZ else 2 if n in PLAN or WYJSCIA else 1; ex=DODATEK.get(n,0)
    lc=KOSZTW.get(n,(1,1,1,1) if HMI else (1.15,1.0,1.15,1.0)); prio=PRIO.get(n,0)
    L.append(f"SIEC {n} {w_net(n)} {ex} {DOM.get(n,0)} {tryb} {prio} {lc[0]} {lc[1]} {lc[2]} {lc[3]} 1")
    if tryb: kls|={(SYG,ex)}; kls|={(w,ex) for w in {.2,w_net(n)}|({.15} if w_net(n)<.25 else {.2,.3} if w_net(n)>=.3 else set())}
if WYJSCIA: L+=[f'PLASZCZ {ix[n]} '+pl([(0,0),(ROZMIAR[0],0),ROZMIAR,(0,ROZMIAR[1])]) for n in nn if n not in BEZ and n not in PLAN]
for (n,r),w in SZERP.items(): kls.add((w,DODATEK.get(n,0)))
for w,e in sorted(kls): L.append(f'KLASA {w} {e}')
for p in D['pady']:
    th=p['drill'][0]>0
    if p['npth']:
        r=max(p['drill'])/2; L.append(f"O -1 15 0 "+('0 0 0 0 0 0 0 0' if p['ref'][0]=='H' else '.5 .5 .5 .5 .5 .5 .5 .5')+f" {p['x']} {p['y']} {p['x']} {p['y']} {4.0 if p['ref'][0]=='H' else r}"); continue
    b=.15 if p['ref']=='U7102' else .2   # LGA 0,5 mm: między polami jest 0,15 mm; U1201 ma własny odstęp 0,2 mm w footprincie
    m=15 if th else mk(p['lay'])
    if not m: continue
    if th: L.append(f"O {ix.get(p['net'],-1)} 15 32 0 0 0 0 0 0 0 0 {p['x']} {p['y']} {p['x']} {p['y']} {max(p['drill'])/2+.1}")
    for g in p['poly']:
        if VPAD<b and not th and p['ref']!='U1201': L.append(f"K {ix.get(p['net'],-1)} {m} 8 {cc(p['net'],b)} "+pl(g)); L.append(f"K {ix.get(p['net'],-1)} {m} 17 {cc(p['net'],VPAD)} "+pl(g))
        else: L.append(f"K {ix.get(p['net'],-1)} {m} {0 if th else 1} {cc(p['net'],b)} "+pl(g))
if not HMI: L.append('K -1 1 0 .2 .2 .2 .2 .2 .2 .2 .2 '+pl([(23.48,56.28),(25.72,56.28),(25.72,58.52),(23.48,58.52)]))   # NT3101: miedź zwory mas narysowana w footprincie
for z in D['strefy']:
    if z['rule'] and z['nt']: L.append(f"K -1 {mk(z['lay'])} {8 if not z['nv'] else 0} .03 .03 .03 .03 .03 .03 .03 .03 "+pl(z['poly']))   # 0,03: ukos między punktami siatki przy narożniku strefy
    if not z['rule'] and not z['name'].startswith('RM_') and 1 in z['lay']: L.append(f"PLASZCZ {ix[z['net']]} "+pl(z['poly']))
    if z['net']=='GND_USB': L.append(f"K {ix['GND_USB']} 15 0 4 4 -9 4 4 4 4 4 "+pl(z['poly']))
wyp=[z for z in D['wyp'] if z['name'].startswith('RM_') and not z['name'].startswith('RM_WYL')]
for z in wyp: L.append(f"K {ix[z['n']]} {1<<W4[z['l']]} 0 {cc(z['n'],.2)} "+pl(z['poly']))
for s in D['seg']: L.append(f"O {ix[s['n']]} {1<<W4[s['l']]} 0 {cc(s['n'],.15)} {s['a'][0]} {s['a'][1]} {s['b'][0]} {s['b'][1]} {s['w']/2}")
for v in D['via']: L.append(f"O {ix[v['n']]} 15 0 {cc(v['n'],.15)} {v['p'][0]} {v['p'][1]} {v['p'][0]} {v['p'][1]} {v['d']/2}"); L.append(f"O {ix[v['n']]} 15 32 0 0 0 0 0 0 0 0 {v['p'][0]} {v['p'][1]} {v['p'][0]} {v['p'][1]} {v['h']/2+.1}")
# składniki: pola, odcinki, przelotki i strefy już połączone miedzią ręczną
el=defaultdict(list)
for p in D['pady']:
    if p['net'] and p['net'] not in BEZ and not p['npth']: el[p['net']].append(('P',list(W4) if p['drill'][0]>0 else [l for l in p['lay'] if l in W4],p))
for s in D['seg']: el[s['n']].append(('S',[s['l']],s))
for v in D['via']: el[v['n']].append(('V',list(W4),v))
for z in wyp: el[z['n']].append(('Z',[z['l']],z))
def styk(a,b):
    if not set(a[1])&set(b[1]): return False
    if 'PSVZ'.index(a[0])>'PSVZ'.index(b[0]): a,b=b,a
    A,B=a[2],b[2]; k=a[0]+b[0]
    if k=='PS': return any(wsr(q,g) for q in (B['a'],B['b']) for g in A['poly'])
    if k=='PV': return any(wsr(B['p'],g) for g in A['poly'])
    if k=='PZ': return wsr((A['x'],A['y']),B['poly']) or any(wsr(q,B['poly']) for g in A['poly'] for q in g)
    if k=='PP': return any(wsr(q,g) for h in A['poly'] for q in h for g in B['poly'])
    if k=='SS': return min(dpo(A['a'],B['a'],B['b']),dpo(A['b'],B['a'],B['b']),dpo(B['a'],A['a'],A['b']),dpo(B['b'],A['a'],A['b']))<.02
    if k=='SV': return dpo(B['p'],A['a'],A['b'])<.02
    if k=='SZ': return wsr(A['a'],B['poly']) or wsr(A['b'],B['poly'])
    if k=='VV': return math.dist(A['p'],B['p'])<.02
    if k=='VZ': return wsr(A['p'],B['poly'])
    if k=='ZZ': return False
def skladniki(E):
    r=list(range(len(E)))
    def f(i):
        while r[i]!=i: r[i]=r[r[i]]; i=r[i]
        return i
    for i in range(len(E)):
        for j in range(i): 
            if f(i)!=f(j) and styk(E[i],E[j]): r[f(i)]=f(j)
    g=defaultdict(list)
    for i in range(len(E)): g[f(i)].append(E[i])
    return list(g.values())
ile=0; podp=0
for n in nn:
    if n in BEZ: continue
    sk=skladniki(el[n]); sk.sort(key=lambda s:-sum(10 if e[0]=='Z' else 1 for e in s))
    def wpis(s):
        L.append('SKL')
        for t,l,o in s:
            m=mk(l)
            if t=='P': L.append(f"EP {m} {o['x']} {o['y']} {min(o['w'],o['h'],SZERP.get((n,o['ref']),SYG if CIENKIE and o['ref'][0] in 'RD' and n in ('VDD3_3','VDD5','VDDA','VDD5_IGN','VBAT_PROT') else 9)):.3f} {o['ref']}.{o['num']}")
            if t=='S': L.append(f"ES {m} {o['a'][0]} {o['a'][1]} {o['b'][0]} {o['b'][1]} {o['w']}")
            if t=='V': L.append(f"EV {m} {o['p'][0]} {o['p'][1]} {o['d']}")
            if t=='Z' and not HMI: L.append(   # HMI: program kończy w polu, przelotce albo na ręcznej linii w środku pola miedzi, nigdy na brzegu pola
                f"EZ {m} {o['poly'][0][0]} {o['poly'][0][1]} "+pl(o['poly']))
    if n in PLAN:
        for s in sk:
            if any(t=='V' or (t=='P' and o['drill'][0]>0) for t,l,o in s): continue
            p=[o for t,l,o in s if t=='P']
            if not p: continue
            if HMI and any(v['n']==n and min(dpo(v['p'],a,b) for o in p for g in o['poly'] for a,b in zip(g,g[1:]+g[:1]))<1.0 for v in D['via']): continue   # ręczna przelotka w wylewce tuż obok
            opc=not HMI and not any(o['ref'][0] in 'UCJ' and (HMI or not FILTR.match(o['ref'])) for o in p) and n=='GND' or n=='GND_USB' and all(o['lay']==[3] for o in p)   # pola na wylewce GND_USB spodu; rezystory: przelotka, gdy jest miejsce, inaczej wylewka GND
            if opc and any(o['ref']+'.'+o['num'] in MASA for o in p): opc=False   # MASA: pola, do których nie dochodzi wylewka (lista z trasy_szycie.py), dostają przelotkę obowiązkowo
            if WYJSCIA and (opc or os.environ.get('TYLKO') and not any(re.fullmatch(os.environ['TYLKO'],o['ref']+'.'+o['num']) for o in p)): continue
            L.append(f"JEDN {ix[n]} {n}/{p[0]['ref']}.{p[0]['num']} {int(opc)}"); wpis(s); ile+=1
    elif WYJSCIA:
        if len(sk)<2: continue
        ma=[]   # pola, które już mają przelotkę albo pole przewlekane w pobliżu na tej samej warstwie
        for s in sk:
            P=[o for t,l,o in s if t=='P']
            if any(t=='V' or (t=='P' and o['drill'][0]>0) for t,l,o in s): ma+=P
        for s in sorted(sk,key=lambda s:-len(s)):
            P=[o for t,l,o in s if t=='P']
            if not P or (os.environ.get('TYLKO') and not any(re.fullmatch(os.environ['TYLKO'],o['ref']+'.'+o['num']) for o in P)) or any(o in ma for o in P) or any(o['lay']==q['lay'] and math.dist((o['x'],o['y']),(q['x'],q['y']))<WYJSCIA for o in P for q in ma): continue
            ma+=P; L.append(f"JEDN {ix[n]} {n}/{P[0]['ref']}.{P[0]['num']} 0"); wpis(s); ile+=1
    elif len(sk)>1: L.append(f"JEDN {ix[n]} {n} 0"); [wpis(s) for s in sk]; ile+=1; podp+=len(sk)-1
open(sys.argv[2],'w',newline='\n').write('\n'.join(L)+'\n'); print('jednostek',ile,'połączeń',podp,'klas',len(kls))
