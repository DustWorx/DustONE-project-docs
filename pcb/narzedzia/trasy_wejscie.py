#!/usr/bin/env python3
"""trasy_wejscie.py dane.json wejscie.txt [drobne] — wejście dla trasy.cpp z danych trasy_dane.py.
Bez słowa „drobne”: przebieg 1, szerokie obwody (OUT, VBAT_IN, INJ, LAMP) razem z sygnałami; ich odcinki S i przelotki V trafiają potem do trasy_moc.txt.
„drobne”: przebieg 2, szerokie obwody już wpisane, prowadzone są sygnały i cienkie odgałęzienia. Zapłon 400 V, zasilacz, kwarce, USB, CAN i VR są narysowane ręcznie w miedz.py."""
import json,sys,math
a=sys.argv; D=json.load(open(a[1],encoding='utf-8'))
SYG=(.15,.15); PRZ=(.5,.25)
KL={'WN':1,'WN_250V':2,'USB_IZO':3}
SZER={'VDD3_3':(.5,.25),'VDD5':(.5,.25),'VDD5_IGN':(.5,.25),'VSOUT1':(.5,.25),'VDDA':(.5,.25),'VDD6':(.8,.25),'VBAT_PROT':(.8,.25),'GND':(.5,.25),'GND_IGN':(.8,.25),'GND_USB':(.5,.25),'USB_VBUS':(.5,.25),'IGN_GATE':(.5,.25),'VBAT_D':(.8,.8),'VBAT_F':(.8,.8),'PMIC_SDN6':(.8,.25)}
MIEKKIE={'RM_'+x for x in 'OUT1_B OUT2_B OUT3_F OUT4_F OUT7_F OUT7_I OUT8_I VBAT_IN_F1 VBAT_IN_I VBAT_IN_B GND_FW_F HMI_SW_F HMI_PWR_F VBAT_D_F OUT2_L VDD6_F VDD6_B VBAT_PROT_F VDD3_3_B'.split()}  # przez te strefy przelotka innej sieci może przejść (KiCad wycina w miedzi otwór)
SZYJKI=[('OUT6',2,27.4,95.2,28.6,102.5),('OUT7',2,31.4,95.2,32.7,102.5),('OUT8',2,35.4,95.2,36.6,102.5),('OUT8',2,34.6,84,38.3,87.5),('OUT7',2,31,90,33.2,95.2)]
def zapisz(D,out,reczne=None,pomin=(),szer={},prio={},koszt={},tylko=None,przel={},D3=None,wyj=(),bez=lambda p:False):
    k=D['klasy']; nn=sorted({p['net'] for p in D['pady'] if p['net']}); ix={n:i for i,n in enumerate(nn)}; cm={}; L=[]
    pl=lambda g:f"{len(g)} "+' '.join(f"{x:.4f} {y:.4f}" for x,y in g)
    L.append('PLYTKA 80 112 '+pl(D['kraw']))
    for n in nn:
        c=k.get(n,'Default'); w,wm={**SZER,**szer}.get(n,{'MOC':(1.0,.3),'WN':(.8,.6),'WN_250V':(.5,.3)}.get(c,SYG)); lc,vc=koszt.get(n,((1,9,1.25,1),10))
        vd,vh=przel.get(n,(1.0,.6) if c=='MOC' else PRZ); r=n not in pomin and (tylko is None or n in tylko)
        L.append(f"SIEC {n} {w} {wm} {3.0 if c=='WN' else 1.5 if c=='WN_250V' else .15} {KL.get(c,0)} {int(r)} {prio.get(n,0)} {lc[0]} {lc[1]} {lc[2]} {lc[3]} {vc} {vd} {vh}")
    for p in D['pady']:
        if not p['poly'] : continue
        m=sum(1<<l for l in p['lay'] if l<5); tht=p['drill'][0]>0 and not p['npth']; c=cm.setdefault(p['ref'],len(cm)); a=p['w']*p['h']
        if p['ref']=='U1201': p={**p,'poly':[[(x+(.05 if x>p['x'] else -.05),y+(.05 if y>p['y'] else -.05)) for x,y in g] for g in p['poly']]}   # footprint ma własny odstęp 0,2 mm
        for g in p['poly']: L.append(f"POLE {ix.get(p['net'],-1)} {c} {m} {int(tht)} {int(a>9.5 and not tht and p['net'] in ('GND','VBAT_IN'))+2*int(bez(p))} {p['x']} {p['y']} {max(p['drill'])/2 if p['drill'][0]>0 else 0} "+pl(g))
    for z in D['strefy']:
        if z['rule'] and (z['nt'] or z['nv']): L.append(f"ZAKAZ -1 {sum(1<<l for l in z['lay'] if l<5)} {int(z['nt'])} {int(z['nv'])} "+pl(z['poly']))
        if not z['rule'] and 1 in z['lay']: L.append(f"PLASZCZ {ix[z['net']]} 1 "+pl(z['poly']))
    L.append('ZAKAZ -1 1 1 1 '+pl([(23.48,56.28),(25.72,56.28),(25.72,58.52),(23.48,58.52)]))   # NT3101: miedź zwory mas narysowana w footprincie
    for net,l,x0,y0,x1,y1 in SZYJKI:   # wąskie miejsca pól dużego prądu: bez obcych przelotek
        if net in ix: L.append(f"ZAKAZ {ix[net]} {1<<l} 1 1 "+pl([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]))
    for a,b,c in wyj: L.append(f"WYJ {ix[a]} {ix[b]} {c}")
    if D3:   # miedź ręczna z kopii płytki: wypełnione strefy jako przeszkoda i jako pole własnej sieci, odcinki, przelotki
        for i,z in enumerate(D3['wyp']):
            if not z['name'].startswith('RM_') or z['name'].startswith('RM_WYL') or z['n'] not in ix: continue
            L.append(f"ZAKAZ {ix[z['n']]} {1<<z['l']} 1 {2 if z['name'] in MIEKKIE else 1} "+pl(z['poly'])); L.append(f"POLE {ix[z['n']]} {100000+i} {1<<z['l']} 0 5 {z['poly'][0][0]} {z['poly'][0][1]} 0 "+pl(z['poly']))
        import math
        cel=lambda n:n not in pomin and (tylko is None or n in tylko)
        odc_cel=lambda n:cel(n) and n not in ('ACC_INT','NTC_PWR')   # U7102 i RT4402: dalej tylko od narysowanej przelotki
        for i,q in enumerate(D3['seg']):   # odcinki i przelotki własnej sieci także jako cele ścieżek
            if odc_cel(q['n']):
                (ax,ay),(bx,by)=q['a'],q['b']; l=math.hypot(bx-ax,by-ay) or 1; ux,uy=(bx-ax)/l*q['w']/2,(by-ay)/l*q['w']/2
                g=[(ax-ux*.7-uy*.7,ay-uy*.7+ux*.7),(ax-ux,ay-uy),(ax-ux*.7+uy*.7,ay-uy*.7-ux*.7),(bx+ux*.7+uy*.7,by+uy*.7-ux*.7),(bx+ux,by+uy),(bx+ux*.7-uy*.7,by+uy*.7+ux*.7)]
                L.append(f"POLE {ix[q['n']]} {200000+i} {1<<q['l']} 0 1 {ax} {ay} 0 "+pl(g))
        for i,q in enumerate(D3['via']):
            if cel(q['n']): (x,y),r=q['p'],q['d']/2; L.append(f"POLE {ix[q['n']]} {300000+i} 31 1 0 {x} {y} {q['h']/2} "+pl([(x+r*math.cos(t*math.pi/4),y+r*math.sin(t*math.pi/4)) for t in range(8)]))
        for q in D3['seg']: L.append(f"ODC {ix[q['n']]} {q['l']} {q['a'][0]} {q['a'][1]} {q['b'][0]} {q['b'][1]} {q['w']}")
        for q in D3['via']: L.append(f"PRZ {ix[q['n']]} {q['p'][0]} {q['p'][1]} {q['d']/2}")
    if reczne:
        for net,ls,poly in reczne.get('pola',[]): L.append(f"ZAKAZ {ix[net]} {sum(1<<l for l in ls)} 1 1 "+pl(poly))
        for net,l,w,pts in reczne.get('odc',[]):
            for a,b in zip(pts,pts[1:]): L.append(f"ODC {ix[net]} {l} {a[0]} {a[1]} {b[0]} {b[1]} {w}")
        for net,x,y,d in reczne.get('prz',[]): L.append(f"PRZ {ix[net]} {x} {y} {d/2}")
    open(out,'w',newline='\n').write('\n'.join(L)+'\n')
lan=[['EXC_HOT']+[f'EXC_V_SENSE_D{i}' for i in range(1,5)]+['EXC_V_SENSE'],['CAP_HV']+[f'CAP_V_SENSE_D{i}' for i in range(1,5)]+['CAP_V_SENSE'],['CAP_HV','RDIS_1','RDIS_2','COIL_OUT'],['CAP_HV','LED_HV_1','LED_HV_2','LED_HV_3','LED_HV_A']]
par=[(x,y,1.81) for l in lan for x,y in zip(l,l[1:])]+[('COIL_OUT','TCI_Z1',1.81),('COIL_OUT','TCI_F1',1.81),('LIM_T2','LIM_G',1.81)]
nn={p['net'] for p in D['pady']}; par=[q for q in par if q[0] in nn and q[1] in nn]
zas={n:(.4,.2) for n in 'VDD3_3 VDD5 VDD5_IGN VSOUT1 VDDA USB_VBUS'.split()}; zas.update({'VDD6':(.5,.2),'VBAT_PROT':(.5,.2),'GND':(.3,.2),'GND_USB':(.3,.2),'GND_IGN':(.5,.25),'IGN_GATE':(.4,.25),'VBAT_IN':(.3,.2),'GND_FW':(.4,.25),'LAMP_OUT':(.3,.2),'TCI_F1':(.4,.3),'TCI_Z1':(.4,.3),**{f'OUT{i}':(.25,.15) for i in range(1,9)},'USB_V1P8V1':(.3,.15),'USB_V1P8V2':(.3,.15),'USB_V3P3V1':(.3,.15)})
prz={n:(.5,.25) for n,c in D['klasy'].items() if c=='MOC'}
pomin={n for n,c in D['klasy'].items() if c=='WN'}
# szerokie obwody (jak w moc2.py) razem z sygnałami
O=['OUT1','OUT5','OUT6']; zas.update({'OUT1':(1.2,.8),'OUT5':(1.2,.8),'OUT6':(1.2,.8),'OUT3':(1.2,.8),'VBAT_IN':(1.2,.5),'VBAT_F':(1.2,.8),'INJ1_OUT':(1.2,.5),'INJ2_OUT':(1.2,.5),'LAMP_OUT':(.8,.5),'RLY_N':(.8,.5),'CLAMP_K':(.8,.5),'VBAT_PROT':(.8,.2)})
moc=set(O+['VBAT_IN','LAMP_OUT','OUT3']); prz.update({n:(1.0,.6) for n in O+['OUT3','VBAT_IN','INJ1_OUT','INJ2_OUT','LAMP_OUT']}); prz.update({n:(.8,.4) for n in ('VBAT_F','RLY_N','CLAMP_K')})
glowne=('J8101','U510','D515','D1101','D1102','F1101','Q5401','R1101','U5501','R5302','Q5202','D5203','D5204','F5401','C1101')
cienkie=lambda p:p['net'] in moc and (p['ref'].startswith(('R','C','D','Q','U')) and not p['ref'].startswith(glowne) or p['ref']=='D5101')
if 'drobne' in a:   # drugi przebieg: szerokie obwody są już w trasy_moc.txt, zostały ich cienkie odgałęzienia do R, C i bramek
    zas.update({n:(.2,.15) for n in 'OUT1 OUT2 OUT4 OUT7 OUT8 OUT3 OUT5 OUT6 VBAT_IN VBAT_F INJ1_OUT INJ2_OUT RLY_N CLAMP_K'.split()}); zas['LAMP_OUT']=(.5,.2); prz={n:(.5,.25) for n,c in D['klasy'].items() if c=='MOC'}; cienkie=lambda p:(p['ref'],p['net']) in (('U7102','ACC_INT'),('RT4402','NTC_PWR'))
zapisz(D,a[2],pomin=pomin,szer=zas,przel=prz,D3=D,wyj=par,bez=cienkie,koszt={**{n:((1,9,1.1,1),10) for n in {p['net'] for p in D['pady'] if p['net']}},'INJ1_OUT':((3,9,1,3),12),'INJ2_OUT':((3,9,1,3),12)})
