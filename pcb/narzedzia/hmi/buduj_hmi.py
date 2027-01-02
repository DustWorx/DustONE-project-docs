#!/usr/bin/env python3
"""Buduje DustONE-HMI.kicad_pcb / .kicad_pro / .kicad_dru z netlisty, listy części i rozmieszczenia uklad_hmi.txt.
Plik powstaje jako tekst w formacie KiCad 7 (bez programu KiCad), więc otwiera się w KiCad 7–10. Najpierw schemat_hmi.py (identyfikatory elementów)."""
from uklad_hmi import *
import uuid, json, math
U=lambda *a: str(uuid.uuid5(uuid.UUID('7d0f3c1e-0000-4000-8000-0000000000b1'),'/'.join(map(str,a)))); P={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(TU+'/uklad_hmi.txt') if l.strip()}
UU=pickle.load(open(TMP+'/uuid.pkl','rb')); sieci=sorted(set(siec.values())-{'NC'}); NR={s:i+1 for i,s in enumerate(sieci)}; f_=lambda v: f'{round(v,6):g}' if abs(v)<1000 else str(v)
DOL={'F.Cu':'B.Cu','F.Mask':'B.Mask','F.Paste':'B.Paste','F.SilkS':'B.SilkS','F.Fab':'B.Fab','F.CrtYd':'B.CrtYd'}; DOL.update({b:a for a,b in list(DOL.items())})
def pisz(l,w=0): return l if isinstance(l,str) else '('+' '.join(pisz(x) for x in l)+')'
def odbij(l):
    """element footprintu na spód: y → −y, warstwy góra ↔ dół"""
    if isinstance(l,str): q=l.strip('"'); return f'"{DOL[q]}"' if q in DOL else l
    if l[0] in('at','start','end','center','mid','xy','offset'): return [l[0],l[1],f_(-float(l[2]))]+([f_((-float(l[3]))%360)] if len(l)>3 else [])
    return [odbij(x) if isinstance(x,list) or x.strip('"') in DOL else x for x in l]
def duzy(r): return r[0] in 'JULYQ' or r=='H801'
LEDY=(('3V15',41.3),('5V',43.35),('ERR',45.3),('CAN',47.3),('GFX',49.3),('RUN',51.3)); LOGO=(61.5,13.2)   # środek logo, strona od ekranu (od 2.01.2027: miejsce na spodzie zajął głośniczek)
POLA=(('12V',36.5,50.7),('PWR_EN',55,49),('5V',58.5,49),('RX',63.7,50.4),('GND',51.5,55.3),('3V15',55,55.3),('GND',58.5,55.3),('TX',63.7,53.9))   # nad górnym rzędem pól, pod dolnym
TEKSTY=[(t,93.4,y,.7) for t,y in LEDY]+[(t,x,y,.7) for t,x,y in POLA]+[('Dust ONE HMI',54.5,1.9,1.2),('PCB rev. A  2027-01',54.5,3.6,.8),('LIGHT',96.4,26.2,.7),('SWD',89.45,22.6,.7)]
TEKSTY_B=[('SPEAKER 8R 1W',45.5,54.9,.8)]   # strona od tylnej ściany
def ramka(t,x,y,h,k=0): w=len(t)*h*.95; w,h=(w,h*1.25) if k%180==0 else (h*1.25,w); return x-w/2,y-h/2,x+w/2,y+h/2
def opisy():
    """miejsce opisu każdego dużego elementu: środek obudowy albo tuż obok, nigdy na polu lutowniczym, na innym opisie ani pod innym elementem"""
    zach=lambda a,b,l=0: min(a[2],b[2])-max(a[0],b[0])>-l and min(a[3],b[3])-max(a[1],b[1])>-l; wyn={}
    for s in 'FB':
        pola=[]; ob={}
        for r in el:
            F_,B_,pd=geom(fp(r)); q=F_ if P[r][3]==s else B_; ob.update({r:prost(q[0],*P[r])}) if q else None
            pola+=[prost((a[1]-a[3]/2,a[2]-a[4]/2,a[1]+a[3]/2,a[2]+a[4]/2),*P[r]) for a in pd if P[r][3]==s or a[5]]
        zaj=[ramka(*q[:4]) for q in TEKSTY]+[(LOGO[0]-7.6,LOGO[1]-4.9,LOGO[0]+7.6,LOGO[1]+4.9)] if s=='F' else [ramka(*q[:4]) for q in TEKSTY_B]
        for r in sorted((r for r in el if P[r][3]==s and duzy(r)),key=lambda r:-(ob[r][2]-ob[r][0])*(ob[r][3]-ob[r][1])):
            o=ob[r]; cx,cy=(o[0]+o[2])/2,(o[1]+o[3])/2
            if r=='J801': cy=M12[1]-6.6
            def szukaj():
                for h in (1.0,.8,.7,.6):
                    for k in (0,90):
                        dw=ramka(r,0,0,h,k); a,c=dw[2],dw[3]
                        for dx,dy in [(0,0),(0,o[1]-cy-c),(0,o[3]-cy+c),(o[0]-cx-a,0),(o[2]-cx+a,0)]+[(v,w) for v in (o[0]-cx+a,o[2]-cx-a) for w in (o[1]-cy-c,o[3]-cy+c)]:
                            b=ramka(r,cx+dx,cy+dy,h,k)
                            if b[0]<XL+.5 or b[1]<.5 or b[2]>W-.5 or b[3]>H-.5 or any(zach(b,q,.12) for q in pola) or any(zach(b,q,.1) for q in zaj) or any(zach(b,q) for e,q in ob.items() if e!=r) or any(math.dist((cx+dx,cy+dy),(X,Y))<5 for X,Y,_ in OTWORY): continue
                            return cx+dx,cy+dy,h,k,b
            w=szukaj()
            if w: wyn[r]=w[:4]; zaj.append(w[4])
            else: print('bez miejsca na opis:',r)
    return wyn
OPIS=opisy()
def element(r):
    x,y,rot,s=P[r]; n=fp(r); K=(rot+(180 if s=='B' else 0))%360; Kp=K if K<=180 else K-360; src=footprint(n); sil='B.SilkS' if s=='B' else 'F.SilkS'; fab=sil[0]+'.Fab'; ef=lambda h,uk='': f'(effects (font (size {h} {h}) (thickness {round(h*.15,3)})){" (justify mirror)" if s=="B" else ""}{uk})'
    w=bom.get(r); o=[f'  (footprint "DustONE:{n}" (layer "{s}.Cu")',f'    (tstamp {U("fp",r)})',f'    (at {f_(X0+x)} {f_(Y0+y)}{" "+f_(Kp) if Kp else ""})']
    o+=['    '+pisz(q) for q in src if isinstance(q,list) and q[0] in('descr','tags')]; o+=[f'    (property "MPN" "{w[0]}")',f'    (property "Producent" "{w[1]}")'] if w else []; o.append(f'    (path "/{UU[r][0]}/{UU[r][1]}")'); o+=['    '+pisz(q) for q in src if isinstance(q,list) and q[0] in('attr','solder_mask_margin','solder_paste_margin','solder_paste_ratio','clearance','zone_connect')]
    wid=r in OPIS; ox,oy,h,kt=OPIS.get(r,(x,y,.6,0)); a=math.radians(Kp); dx,dy=ox-x,oy-y; lx,ly=dx*math.cos(a)-dy*math.sin(a),dx*math.sin(a)+dy*math.cos(a)   # przesunięcie na płytce → układ elementu
    o.append(f'    (fp_text reference "{r}" (at {f_(lx)} {f_(ly)}{" "+f_(kt) if kt else ""}) (layer "{sil}"){"" if wid else " hide"} {ef(h)} (tstamp {U("ref",r)}))'); v=re.sub(r'\s+',' ',el[r]['wartosc']).replace('"',"'")
    o.append(f'    (fp_text value "{v}" (at 0 0) (layer "{fab}") hide {ef(.6)} (tstamp {U("val",r)}))'); bb=geom(n)[0][0]; hf=min(.7,max(.35,max(bb[2]-bb[0],bb[3]-bb[1])/len(r)/1.15)); o.append(f'    (fp_text user "${{REFERENCE}}" (at 0 0) (layer "{fab}") {ef(round(hf,2))} (tstamp {U("fab",r)}))')
    m={pole(r,p):siec[(r,p)] for p in pins[r]}; i=0
    for q in src:
        if not isinstance(q,list) or not (q[0].startswith('fp_') or q[0] in('pad','zone','model')) or q[0]=='fp_text': continue
        i+=1; z=odbij(q) if s=='B' and q[0]!='model' else q   # model 3D KiCad odbija sam
        if q[0]=='pad':
            a=next(t for t in z if isinstance(t,list) and t[0]=='at'); ang=((float(a[3]) if len(a)>3 else 0)+K)%360; z=[(['at',a[1],a[2]]+([f_(ang)] if ang else [])) if t is a else t for t in z]; net=m.get(q[1].strip('"'))
            if net and net!='NC': z=z+[['net',str(NR[net]),f'"{net}"']]
        if q[0]!='model': z=[t for t in z if not(isinstance(t,list) and t[0]=='tstamp')]+[['tstamp',U('g',r,i)]]
        o.append('    '+pisz(z))
    o.append('  )'); return '\n'.join(o)
def otwor(i,x,y):
    n='MountingHole_M3_wolne_10mm'; o=[f'  (footprint "DustONE:{n}" (layer "F.Cu")',f'    (tstamp {U("fp","H",i)})',f'    (at {f_(X0+x)} {f_(Y0+y)})','    (attr exclude_from_pos_files exclude_from_bom)',f'    (fp_text reference "H{i}" (at 0 0) (layer "F.SilkS") hide (effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp {U("ref","H",i)}))',f'    (fp_text value "M3" (at 0 0) (layer "F.Fab") hide (effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp {U("val","H",i)}))']
    for k,q in enumerate(footprint(n)):
        if isinstance(q,list) and (q[0].startswith('fp_') and q[0]!='fp_text' or q[0]=='pad'): o.append('    '+pisz([t for t in q if not(isinstance(t,list) and t[0]=='tstamp')]+[['tstamp',U('g','H',i,k)]]))
    return '\n'.join(o+['  )'])
xy=lambda p: ' '.join(f'(xy {f_(X0+x)} {f_(Y0+y)})' for x,y in p); pr=lambda a,b,c,d: [(a,b),(c,b),(c,d),(a,d)]; kolo=lambda x,y,r,n=32: [(x+r*math.cos(2*k*math.pi/n),y+r*math.sin(2*k*math.pi/n)) for k in range(n)]
def zakaz(nazwa,warstwy,poly,sciezki=True,wylewka=True,elementy=False):
    d=lambda v: 'allowed' if v else 'not_allowed'
    return f'  (zone (net 0) (net_name "") (layers {" ".join(chr(34)+w+chr(34) for w in warstwy)}) (tstamp {U("z",nazwa)}) (name "{nazwa}") (hatch edge 0.5)\n    (connect_pads (clearance 0))\n    (min_thickness 0.25) (filled_areas_thickness no)\n    (keepout (tracks {d(sciezki)}) (vias {d(sciezki)}) (pads allowed) (copperpour {d(wylewka)}) (footprints {d(elementy)}))\n    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))\n    (polygon (pts {xy(poly)}))\n  )'
def plaszczyzna(nazwa,net,warstwy,poly): return f'  (zone (net {NR[net]}) (net_name "{net}") (layers {" ".join(chr(34)+w+chr(34) for w in warstwy)}) (tstamp {U("z",nazwa)}) (name "{nazwa}") (hatch edge 0.5)\n    (connect_pads (clearance 0.2))\n    (min_thickness 0.2) (filled_areas_thickness no)\n    (fill yes (thermal_gap 0.25) (thermal_bridge_width 0.4))\n    (polygon (pts {xy(poly)}))\n  )'
def tekst(t,x,y,h,lay='F.SilkS',kat=0): return f'  (gr_text "{t}" (at {f_(X0+x)} {f_(Y0+y)}{" "+f_(kat) if kat else ""}) (layer "{lay}") (tstamp {U("t",t,x,y)}) (effects (font (size {h} {h}) (thickness {round(h*.15,3)})){" (justify mirror)" if lay[0]=="B" else ""}))'
def linie(p,lay,w=.1,zamk=True): return [f'  (gr_line (start {f_(X0+a[0])} {f_(Y0+a[1])}) (end {f_(X0+b[0])} {f_(Y0+b[1])}) (stroke (width {w}) (type solid)) (layer "{lay}") (tstamp {U("l",lay,a,b)}))' for a,b in zip(p,p[1:]+(p[:1] if zamk else []))]
def luk(a,m,c): return f'  (gr_arc (start {f_(X0+a[0])} {f_(Y0+a[1])}) (mid {f_(X0+m[0])} {f_(Y0+m[1])}) (end {f_(X0+c[0])} {f_(Y0+c[1])}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp {U("arc",a,c)}))'
def logo():
    o=['  (footprint "DustONE:Logo_DustWorx" (layer "F.Cu")',f'    (tstamp {U("fp","LOGO")})',f'    (at {f_(X0+LOGO[0])} {f_(Y0+LOGO[1])})','    (attr board_only exclude_from_pos_files exclude_from_bom)',f'    (fp_text reference "LOGO1" (at 0 0) (layer "F.SilkS") hide (effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp {U("ref","LOGO")}))']
    return '\n'.join(o+['    '+pisz([t for t in q if not(isinstance(t,list) and t[0]=='tstamp')]+[['tstamp',U('g','LOGO',k)]]) for k,q in enumerate(footprint('Logo_DustWorx')) if isinstance(q,list) and q[0]=='fp_poly']+['  )'])
def main():
    wz=open(NARZ+'/../DustONE-ECU/DustONE-ECU.kicad_pcb',encoding='utf-8').read(); g=wz[:wz.index('  (net 0 "")')]
    for a in ('    (1 "In1.Cu" signal "In1.GND")\n    (2 "In2.Cu" signal "In2.PWR")\n    (3 "In3.Cu" signal "In3.SIG")\n    (4 "In4.Cu" signal "In4.GND")\n','(aux_axis_origin 60 152)','(grid_origin 60 152)'): assert a in g,a
    g=g.replace('    (1 "In1.Cu" signal "In1.GND")\n    (2 "In2.Cu" signal "In2.PWR")\n    (3 "In3.Cu" signal "In3.SIG")\n    (4 "In4.Cu" signal "In4.GND")\n','    (1 "In1.Cu" signal "In1.GND")\n    (2 "In2.Cu" signal "In2.PWR")\n').replace('(aux_axis_origin 60 152)',f'(aux_axis_origin 60 {f_(Y0+H)})').replace('(grid_origin 60 152)',f'(grid_origin 60 {f_(Y0+H)})')
    o=[g+'  (net 0 "")']+[f'  (net {i} "{s}")' for s,i in NR.items()]+[element(r) for r in sorted(el)]+[otwor(i+1,x,y) for i,(x,y,_) in enumerate(OTWORY)]
    R=2.0; k=R*(1-math.sqrt(.5)); rg=[((XL+R,0),(W-R,0)),((W,R),(W,H-R)),((W-R,H),(XL+R,H)),((XL,H-R),(XL,R))]
    for a,b in rg: o+=linie([a,b],'Edge.Cuts',.1,False)
    o+=[luk((W-R,0),(W-k,k),(W,R)),luk((W,H-R),(W-k,H-k),(W-R,H)),luk((XL+R,H),(XL+k,H-k),(XL,H-R)),luk((XL,R),(XL+k,k),(XL+R,0))]
    # rysunek pomocniczy: szkło, obudowa panelu, taśma (strona ekranu), kołnierz M12 (tylna ściana)
    o+=linie(pr(*SZKLO),'Dwgs.User')+linie(pr(*TFT),'Dwgs.User')+linie([(0,5.27),(23,5.27),(23,17.25),(44.9,17.25),(44.9,42.75),(23,42.75),(23,51.9),(0,51.9)],'Cmts.User')
    o+=[tekst(*q) for q in TEKSTY]+[tekst(*q,'B.SilkS') for q in TEKSTY_B]+[logo()]
    o.append(plaszczyzna('GND_plaszczyzna','GND',['In1.Cu','In2.Cu'],pr(XL+.4,.4,W-.4,H-.4)))
    o.append(plaszczyzna('V3_plaszczyzna','VDD3_15',['In2.Cu'],V3_IN2).replace('(hatch edge 0.5)','(hatch edge 0.5)\n    (priority 1)',1))   # reszta In2 to masa
    for i,(x,y,_) in enumerate(OTWORY): o.append(zakaz(f'OTWOR_H{i+1}_bez_miedzi',['F.Cu','B.Cu'],kolo(x,y,4),False,False,True))
    hx,hy=P['H801'][:2]; o.append(zakaz('OTWOR_H801_tylko_CHASSIS',['In1.Cu','In2.Cu'],kolo(hx,hy,4),False,False,True))
    o.append(zakaz('PAS_PRZED_GNIAZDEM_TASMY_bez_elementow',['F.Cu'],pr(*PAS)))
    open(f'{PROJ}/{NAZWA}.kicad_pcb','w',encoding='utf-8',newline='\n').write('\n'.join(o)+'\n)\n')
    zas=[s for s in sieci if s in('VDD3_15','VDD5_CAN','VDD1_2','GND','CHASSIS','VDDA')]; moc=[s for s in sieci if s in('HMI_PWR','VBAT_HMI','VBAT_BUCK','BUCK_SW','BL_SW','BL_SEC','BL_ANODE','BL_CS_P') or s.startswith('BL_VOUT')]
    kl=lambda n,c,t,vd,vh,kol: dict(bus_width=12,clearance=c,diff_pair_gap=.2,diff_pair_via_gap=.25,diff_pair_width=.2,line_style=0,microvia_diameter=.3,microvia_drill=.1,name=n,pcb_color=kol,schematic_color='rgba(0, 0, 0, 0.000)',track_width=t,via_diameter=vd,via_drill=vh,wire_width=6)
    pro=json.load(open(NARZ+'/../DustONE-ECU/DustONE-ECU.kicad_pro',encoding='utf-8')); ds=pro['board']['design_settings']
    wyn={'board':{'design_settings':{k:ds[k] for k in('defaults','rules','rule_severities','track_widths','via_dimensions') if k in ds}},'meta':{'filename':NAZWA+'.kicad_pro','version':1},'net_settings':{'classes':[kl('Default',.15,.15,.5,.2,'rgba(0, 0, 0, 0.000)'),kl('MOC',.2,.8,.6,.3,'rgb(194, 90, 0)'),kl('ZASILANIE',.15,.3,.6,.3,'rgb(0, 120, 60)')],'meta':{'version':3},'net_colors':None,'netclass_assignments':None,'netclass_patterns':[{'netclass':'MOC','pattern':s} for s in moc]+[{'netclass':'ZASILANIE','pattern':s} for s in zas]},
      'libraries':{'pinned_footprint_libs':['DustONE'],'pinned_symbol_libs':['DustONE']},'pcbnew':{'last_paths':{},'page_layout_descr_file':''},'schematic':{'legacy_lib_dir':'','legacy_lib_list':[]},'sheets':[],'text_variables':{}}
    json.dump(wyn,open(f'{PROJ}/{NAZWA}.kicad_pro','w',encoding='utf-8',newline='\n'),indent=1)
    open(f'{PROJ}/{NAZWA}.kicad_dru','w',encoding='utf-8',newline='\n').write('(version 1)\n(rule "Przelotki sygnalow 0,5/0,2" (condition "A.Type == \'Via\'") (constraint hole_size (min 0.2mm)))\n(rule "Obwody 12 V przy polach 0,15 mm" (condition "A.NetClass == \'MOC\'") (constraint clearance (min 0.15mm)))\n')
    print('elementy',len(el),'sieci',len(sieci),'moc',moc,'zasilanie',zas)
if __name__=='__main__': main()
