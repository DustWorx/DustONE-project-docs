#!/usr/bin/env python3
"""Biblioteka footprintów DustONE.pretty: własne z kart producentów + kopie użytych footprintów z bibliotek KiCad 7.
--modele: tylko wpisanie modeli 3D (tabela MODELE) do footprintów i do istniejącej płytki. --poprawione: tylko pola z tabeli POPRAWIONE, tak samo."""
from sciezki import *
import os, shutil, re, sys, math, uuid
OUT=PROJ+'/DustONE.pretty'; LIB='/usr/share/kicad/footprints'
def pad(n,x,y,w,h,ksz='smd roundrect',lay='"F.Cu" "F.Paste" "F.Mask"',extra=''):
    rr=' (roundrect_rratio %.3f)'%min(0.25,0.25/min(w,h)) if 'roundrect' in ksz else ''
    return f'  (pad "{n}" {ksz} (at {x:.4g} {y:.4g}) (size {w:.4g} {h:.4g}) (layers {lay}){rr}{extra})'
def tht(n,x,y,d,otw,ksz='circle'): return f'  (pad "{n}" thru_hole {ksz} (at {x:.4g} {y:.4g}) (size {d} {d}) (drill {otw}) (layers *.Cu *.Mask))'
def npth(x,y,d): return f'  (pad "" np_thru_hole circle (at {x:.4g} {y:.4g}) (size {d} {d}) (drill {d}) (layers *.Cu *.Mask))'
def linie(pts,lay,w,zam=True):
    P=pts+[pts[0]] if zam else pts
    return '\n'.join(f'  (fp_line (start {a[0]:.4g} {a[1]:.4g}) (end {b[0]:.4g} {b[1]:.4g}) (stroke (width {w}) (type solid)) (layer "{lay}"))' for a,b in zip(P,P[1:]))
def pr(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def zapisz(n,opis,pady,obrys,kurt,attr='smd',silk=None,extra='',refy=None,kurtB=None,pin1=None):
    ys=[p[1] for p in kurt]; ry=min(ys)-1 if refy is None else refy
    t=[f'(footprint "{n}" (version 20221018) (generator DustONE)','  (layer "F.Cu")',f'  (descr "{opis}")',f'  (attr {attr})',
       f'  (fp_text reference "REF**" (at 0 {ry:.4g}) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))',
       f'  (fp_text value "{n}" (at 0 {max(ys)+1:.4g}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
       '  (fp_text user "${REFERENCE}" (at 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
       linie(obrys,'F.Fab',0.1), linie(kurt,'F.CrtYd',0.05)]
    for k in ([] if not kurtB else kurtB if isinstance(kurtB[0],list) else [kurtB]): t.append(linie(k,'B.CrtYd',0.05))
    for s in (silk or []): t.append(linie(s,'F.SilkS',0.12,False))
    if pin1: t.append(f'  (fp_circle (center {pin1[0]} {pin1[1]}) (end {pin1[0]+0.15} {pin1[1]}) (stroke (width 0.3) (type solid)) (fill none) (layer "F.SilkS"))')
    t+=pady+[extra,')']; open(f'{OUT}/{n}.kicad_mod','w').write('\n'.join(x for x in t if x)+'\n')

def wlasne():
    # J8101 TE 1-776163-1: siatka otworów — KiCad 1-776087 (23 styki, ten sam układ) i rusEFI AMPSEAL_35 (zgodne); krawędź PCB 9,5 mm od rzędu środkowego
    P=[]
    for i in range(12): P.append(tht(i+1,-22+4*i,-4,2.75,1.75,'rect' if i==0 else 'circle'))
    for i in range(11): P.append(tht(13+i,-20+4*i,0,2.75,1.75))
    for i in range(12): P.append(tht(24+i,-22+4*i,4,2.75,1.75))
    P+=[npth(-28.5,.5,2.85),npth(28.5,.5,2.85)]
    ob=[(-27,-6.15),(27,-6.15),(27,-1.2),(30.8,-1.2),(30.8,3.3),(38.45,3.3),(38.45,12.55),(29.7,12.55),(29.7,31.85),(-29.7,31.85),(-29.7,12.55),(-38.45,12.55),(-38.45,3.3),(-30.8,3.3),(-30.8,-1.2),(-27,-1.2)]
    ku=[(-27.4,-6.55),(27.4,-6.55),(27.4,-1.6),(31.2,-1.6),(31.2,2.9),(38.85,2.9),(38.85,12.9),(-38.85,12.9),(-38.85,2.9),(-31.2,2.9),(-31.2,-1.6),(-27.4,-1.6)]
    zapisz('TE_AMPSEAL_1-776163-1_35_Horizontal','TE AMPSEAL 35, 1-776163-1, katowe, raster 4 mm, otwory 1,75 mm, kolki 2,85 mm; krawedz PCB 9,5 mm od rzedu srodkowego',P,ob,ku,'through_hole',
        [[(-38.6,9.4),(-38.6,3.1),(-30.95,3.1),(-30.95,-1.35),(-27.15,-1.35),(-27.15,-6.3),(27.15,-6.3),(27.15,-1.35),(30.95,-1.35),(30.95,3.1),(38.6,3.1),(38.6,9.4)]],refy=-7.4,
        kurtB=pr(-23.7,-5.7,23.7,5.7))
    # J3101 Molex 19427-0032, SD-19427-020: otwory 1,52 mm w siatce 5,84 × 5,85, kołki 4,78 mm co 41,24; płaszczyzna panelu 8,62 mm od środka rzędów
    P=[tht(1,-2.92,-2.925,2.6,1.52,'rect'),tht(2,2.92,-2.925,2.6,1.52),tht(3,-2.92,2.925,2.6,1.52),tht(4,2.92,2.925,2.6,1.52),npth(-20.62,0,4.78),npth(20.62,0,4.78)]
    zapisz('Molex_MX150L_19427-0032_2x2_Horizontal','Molex MX150L 19427-0032, SD-19427-020; krawedz PCB 7,75 mm od srodka rzedow, panel 0,87 mm dalej',P,
        [(-23.5,-7.89),(23.5,-7.89),(23.5,8.62),(9,8.62),(9,31.76),(-9,31.76),(-9,8.62),(-23.5,8.62)],pr(-23.8,-8.2,23.8,8.9),'through_hole',
        [[(-23.65,7.6),(-23.65,-8.05),(23.65,-8.05),(23.65,7.6)]],kurtB=pr(-4.5,-4.5,4.5,4.5))
    # J6201 GCT USB4720 rev. B: rząd pól y=0, krawędź PCB y=5,58 (4,30+1,28); wycięcie 9,05 × 4,98 (karta 5,03 ± 0,05) rysuje płytka
    S='A1B12:-3.28:.65 A4B9:-2.43:.65 B8:-1.75:.3 A5:-1.25:.3 B7:-.75:.3 A6:-.25:.3 A7:.25:.3 B6:.75:.3 A8:1.25:.3 B5:1.75:.3 B4A9:2.43:.65 B1A12:3.28:.65'
    P=[]
    for s in S.split():
        n,x,w=s.split(':'); m=re.findall(r'[AB]\d+',n)
        for k in m: P.append(pad(k,float(x),0,float(w),.8,'smd rect'))
    for x in (-4.1,4.1): P.append(f'  (pad "S" thru_hole circle (at {x} 0) (size 0.8 0.8) (drill 0.5) (layers *.Cu *.Mask))')
    for x in (-5.65,5.65):
        for y in (.3,4.3): P.append(f'  (pad "S" thru_hole oval (at {x} {y}) (size 1 2.15) (drill oval 0.5 1.65) (layers *.Cu *.Mask))')
    zapisz('GCT_USB4720-03-A','GCT USB4720-03-A rev. B, USB-C mid-mount IP67; wyciecie PCB 9,05 x 5,03 mm; karta zaleca PCB 0,6 mm',P,
        [(-4.77,.8),(4.77,.8),(4.77,7.25),(-4.77,7.25)],pr(-6.45,-.75,6.45,7.5),'smd',None,refy=-1.6,kurtB=pr(-6.45,-1.1,6.45,7.5))
    # U7103 Infineon PG-DFN-8-1 (KP464)
    P=[pad(1,-1.2,2.26,.56,1.48)]+[pad(i+1,-1.2+.8*i,2.26,.36,1.48) for i in (1,2,3)]+[pad(5+i,1.2-.8*i,-2.26,.36,1.48) for i in range(4)]
    zapisz('Infineon_PG-DFN-8-1','Infineon PG-DFN-8-1 4,5 x 5,1 mm (KP464), footprint producenta',P,pr(-2.25,-2.15,2.25,2.15),pr(-2.5,-3.25,2.5,3.25),pin1=(-2.0,2.9))
    # U5501 Infineon PG-DSO-20-88 (TLE9104SH)
    P=[pad(i+1,-2.25+.5*i,4.775,.3,1.55) for i in range(10)]+[pad(11+i,2.25-.5*i,-4.775,.3,1.55) for i in range(10)]
    P+=[pad(21,0,0,5.1,4.23,'smd rect','"F.Cu" "F.Mask"'),pad(21,0,0,7.8,1.6,'smd rect','"F.Cu" "F.Mask"')]
    P+=[pad('',x,y,2.3,1.1,'smd rect','"F.Paste"') for x,y in ((-1.3,-1.4),(1.3,-1.4),(-2.6,0),(0,0),(2.6,0),(-1.3,1.4),(1.3,1.4))]
    zapisz('Infineon_PG-DSO-20-88','Infineon PG-DSO-20-88 (TLE9104SH), raster 0,5 mm, footprint producenta',P,pr(-3.2,-3.75,3.2,3.75),pr(-4.15,-5.8,4.15,5.8),pin1=(-2.9,5.4))
    # Q3103 Infineon PG-TO263-7-11 (IPBE65R145CFD7A)
    P=[pad(i+1,-3.81+1.27*i,8.1-2.0,.8,4.7) for i in range(7)]+[pad(8,0,-3.9,10.8,8.5,'smd rect','"F.Cu" "F.Mask"')]
    P+=[pad('',x,y,5,3.9,'smd rect','"F.Paste"') for x in (-2.7,2.7) for y in (-6.0,-1.8)]
    zapisz('Infineon_PG-TO263-7-11','Infineon PG-TO263-7-11 (IPBE65R145CFD7A), odstep tab-nozki 3,4 mm, footprint producenta',P,pr(-5,-6.35,5,2.9),pr(-5.65,-8.4,5.65,8.7),pin1=(-4.7,8.2))
    # U6202 TI DP0028A — opcja HV, odstęp 8,1 mm
    P=[pad(i+1,-4.875,-4.225+.65*i,1.65,.45) for i in range(14)]+[pad(15+i,4.875,4.225-.65*i,1.65,.45) for i in range(14)]
    zapisz('TI_DP0028A_HV','TI DP0028A SSOP-28 (ISOUSB211-Q1), pola HV: odstep 8,1 mm',P,pr(-3.75,-5.15,3.75,5.15),pr(-5.95,-5.4,5.95,5.4),pin1=(-5.4,-4.95))
    # L1201 TDK SPM7054VC-D: pola 2,85 × 3,30, odstęp 3,10
    zapisz('TDK_SPM7054VC','TDK SPM7054VC-D 7,5 x 7,0 x 5,4 mm; pola A 2,85 B 3,10 C 3,30',[pad(1,-2.975,0,2.85,3.3),pad(2,2.975,0,2.85,3.3)],pr(-3.75,-3.5,3.75,3.5),pr(-4.65,-3.95,4.65,3.95))
    # C3103 TDK CGA6M1 1210 1 kV: odstęp pól 2,4 mm (ECU-IGN-027)
    zapisz('C_1210_WN_gap2.4','TDK CGA6M1C0G3A472J200AE 1210, odstep pol 2,4 mm (IPC-2221B A6, 600 V)',[pad(1,-1.8,0,1.2,2.5),pad(2,1.8,0,1.2,2.5)],pr(-1.6,-1.25,1.6,1.25),pr(-2.65,-1.55,2.65,1.55))
    # D3101 BYG23M SMA: pola Vishay DO-214AC, odstęp 1,9 mm
    zapisz('D_SMA_WN_gap1.9','Vishay DO-214AC (BYG23M), odstep pol 1,9 mm; 1 = katoda',[pad(1,-1.8,0,1.7,1.7),pad(2,1.8,0,1.7,1.7)],pr(-2.25,-1.35,2.25,1.35),pr(-2.95,-1.65,2.95,1.65),silk=[[(-2.95,-1.3),(-2.95,1.3)]])
    # C3101…C3105 KEMET R76 26,5 × 13 × 22, raster 22,5
    zapisz('C_Film_L26.5mm_W13.0mm_P22.50mm','KEMET R76PN34705050J 26,5 x 13 x 22 mm, raster 22,5 mm',[tht(1,-11.25,0,2.4,1.1),tht(2,11.25,0,2.4,1.1)],pr(-13.25,-6.5,13.25,6.5),pr(-13.5,-6.75,13.5,6.75),'through_hole',
        [[(-13.35,-6.6),(13.35,-6.6),(13.35,6.6),(-13.35,6.6),(-13.35,-6.6)]],refy=0,kurtB=[pr(-12.8,-1.6,-9.7,1.6),pr(9.7,-1.6,12.8,1.6)])
    # NT3101 zwora GND — GND_IGN, 2 mm
    zapisz('NetTie_2.0mm','Zwora miedzi GND - GND_IGN (NT3101)',[pad(1,-1.25,0,1.5,2,'smd rect','"F.Cu"'),pad(2,1.25,0,1.5,2,'smd rect','"F.Cu"')],pr(-2,-1,2,1),pr(-2.1,-1.1,2.1,1.1),'exclude_from_pos_files exclude_from_bom',
        extra='  (net_tie_pad_groups "1, 2")\n  (fp_poly (pts (xy -1 -1) (xy 1 -1) (xy 1 1) (xy -1 1)) (stroke (width 0) (type solid)) (fill solid) (layer "F.Cu"))')
    zapisz('MountingHole_M4_4.3mm','Otwor montazowy M4, niemetalizowany; zakaz miedzi 8,5 mm',[npth(0,0,4.3)],pr(-4.25,-4.25,4.25,4.25),pr(-4.25,-4.25,4.25,4.25),'exclude_from_pos_files exclude_from_bom',kurtB=pr(-4.25,-4.25,4.25,4.25))
    for d in (10,9):   # otwór M3: obrys montażowy = strefa bez elementów po obu stronach, kółko na opisie = podkładka Ø 7 mm
        kolo=lambda r,w,lay: f'  (fp_circle (center 0 0) (end {r:.4g} 0) (stroke (width {w}) (type solid)) (fill none) (layer "{lay}"))'
        open(f'{OUT}/MountingHole_M3_wolne_{d}mm.kicad_mod','w',encoding='utf-8',newline='\n').write('\n'.join([f'(footprint "MountingHole_M3_wolne_{d}mm" (version 20221018) (generator DustONE)','  (layer "F.Cu")',
         f'  (descr "Otwor montazowy M3, niemetalizowany; bez elementow po obu stronach w kole {d} mm; podkladka 7 mm")','  (attr exclude_from_pos_files exclude_from_bom)',
         f'  (fp_text reference "REF**" (at 0 {-d/2-1:.4g}) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))',f'  (fp_text value "M3" (at 0 {d/2+1:.4g}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
         *[kolo(3.5,.12,s) for s in ('F.SilkS','B.SilkS','F.Fab','B.Fab')],*[kolo(d/2,.05,s) for s in ('F.CrtYd','B.CrtYd')],npth(0,0,3.2),')'])+'\n')
Z_KICAD={ # nazwa → biblioteka KiCad
 'R_0603_1608Metric':'Resistor_SMD','C_0603_1608Metric':'Capacitor_SMD','R_0805_2012Metric':'Resistor_SMD','C_0805_2012Metric':'Capacitor_SMD','R_1206_3216Metric':'Resistor_SMD','C_1206_3216Metric':'Capacitor_SMD',
 'C_1210_3225Metric':'Capacitor_SMD','R_2010_5025Metric':'Resistor_SMD','L_0603_1608Metric':'Inductor_SMD','LED_0603_1608Metric':'LED_SMD','R_Shunt_Vishay_WSR2_WSR3':'Resistor_SMD',
 'D_SMB':'Diode_SMD','D_SMC':'Diode_SMD','D_SOD-128':'Diode_SMD','D_SOD-323':'Diode_SMD','SOT-23':'Package_TO_SOT_SMD','SOT-23-5':'Package_TO_SOT_SMD','SOT-23-6':'Package_TO_SOT_SMD','SOT-363_SC-70-6':'Package_TO_SOT_SMD',
 'TO-263-2':'Package_TO_SOT_SMD','LFPAK33':'Package_TO_SOT_SMD','LFPAK56':'Package_TO_SOT_SMD','Infineon_PG-TDSON-8_6.15x5.15mm':'Package_SON','Infineon_PG-TSDSO-14-22':'Package_SO',
 'HTSSOP-32-1EP_6.1x11mm_P0.65mm_EP5.2x11mm_Mask4.11x4.36mm':'Package_SO','QSOP-16_3.9x4.9mm_P0.635mm':'Package_SO','TSSOP-14_4.4x5mm_P0.65mm':'Package_SO','SOIC-14_3.9x8.7mm_P1.27mm':'Package_SO','SOIC-8_3.9x4.9mm_P1.27mm':'Package_SO',
 'SOIC-8_5.23x5.23mm_P1.27mm':'Package_SO','LQFP-100_14x14mm_P0.5mm':'Package_QFP','LGA-12_2x2mm_P0.5mm':'Package_LGA','Crystal_SMD_3225-4Pin_3.2x2.5mm':'Crystal','Crystal_SMD_3215-2Pin_3.2x1.5mm':'Crystal',
 'PinHeader_2x05_P1.27mm_Vertical_SMD':'Connector_PinHeader_1.27mm','BatteryHolder_Renata_SMTU2032-LF_1x2032':'Battery','Fuse_Bourns_MF-SM_7.98x5.44mm':'Fuse'}
# footprinty KiCad z polami poprawionymi według rysunku producenta (26.12.2026): nowa nazwa → (źródło, opis, {pole: [(x, y, szer., wys.), …]}, okna maski i pasty, obrys montażowy od środka w lewo, w prawo i w górę, zamiana współrzędnych na opisie)
_l=lambda xs,ys: [(x,y) for x in xs for y in ys]
POPRAWIONE={
 'TI_DAP0032B_HTSSOP-32':('HTSSOP-32-1EP_6.1x11mm_P0.65mm_EP5.2x11mm_Mask4.11x4.36mm','TI DAP0032B HTSSOP-32 (TPS65381A-Q1), rys. 4222438/A: okno pola cieplnego 4,16 x 5,72 mm; pola 1,35 x 0,40 mm (TI 1,50 x 0,45, skrocone od zewnatrz pod przelotki)',
  {**{str(i+1):[(-3.675,-4.875+.65*i,1.35,.4)] for i in range(16)},**{str(17+i):[(3.675,4.875-.65*i,1.35,.4)] for i in range(16)}},
  [('F.Mask',0,0,4.16,5.72)]+[('F.Paste',x,y,1.15,1.15) for x,y in _l((-1.37,0,1.37),(-2.13,-.71,.71,2.13))],(4.6,4.6,5.8),{}),
 'Infineon_PG-TDSON-8-43':('Infineon_PG-TDSON-8_6.15x5.15mm','Infineon PG-TDSON-8-43 (IAUC120N06S5L015), karta Rev. 1.0 str. 10: pola zrodla i bramki do 3,77 mm od srodka, drenu do 3,55 (Infineon 3,77) - odstep od F1101',
  {**{str(i+1):[(-3.02,-1.905+1.27*i,1.5,.6)] for i in range(4)},'5':[(.6475,0,3.545,4.41)]+[(2.985,-1.905+1.27*i,1.13,.6) for i in range(4)]},
  [('F.Paste',x,y,1.5,1.95) for x,y in _l((-.2,1.5),(-1.1,1.1))],(4.02,3.8,2.85),{'-3.681827':'-3.93','-4.011827':'-4.26'}),
 'ST_LGA-12_2x2mm_AIS2IH':('LGA-12_2x2mm_P0.5mm','ST LGA-12 2 x 2 mm (AIS2IH), DS12421 rev. 4 rys. 18: pola obudowy 0,4 x 0,25 mm do krawedzi; na plytce 0,475 x 0,35, 0,05 mm poza obudowe',
  {**{str(i+1):[(-.8125,-.75+.5*i,.475,.35)] for i in range(4)},'5':[(-.25,.8125,.475,.35)],'6':[(.25,.8125,.475,.35)],**{str(7+i):[(.8125,.75-.5*i,.475,.35)] for i in range(4)},'11':[(.25,-.8125,.475,.35)],'12':[(-.25,-.8125,.475,.35)]},
  None,(1.3,1.3,1.3),{'1.1':'1.2','-1.1':'-1.2','-1.46':'-1.56'}),
 'Nexperia_SOD323':('D_SOD-323','Nexperia SOD323 (PESD1IVN24-A), Package information 9.04.2018 rys. 2: pola 0,6 x 0,6 mm w rozstawie 2,2 mm',
  {'1':[(-1.1,0,.6,.6)],'2':[(1.1,0,.6,.6)]},None,(1.65,1.65,.95),{})}
def _bloki(b,pocz):
    """kawałki tekstu (…) zaczynające się od wzoru, z dopasowaniem nawiasów: lista (od, do)"""
    o=[]
    for m in re.finditer(pocz,b):
        i=m.start(); n=0; k=i; w=False
        while True:
            c=b[k]
            if c=='"' and b[k-1]!='\\': w=not w
            elif not w: n+=(c=='(')-(c==')')
            k+=1
            if n==0: break
        o.append((i,k))
    return o
def popraw(b,nowa,kat=0.):
    """pola, okna i obrys według POPRAWIONE; b: treść footprintu biblioteki albo z płytki (kat — jego obrót), sieci i identyfikatory zostają"""
    zr,opis,pola,okna,(k0,k1,ky),sito=POPRAWIONE[nowa]; g=lambda v: f'{round(v,4):g}'
    for i,k in reversed(_bloki(b,r'\(pad ')):
        q=b[i:k]; n=q.split()[1].strip('"')
        if n in pola:
            z=sum(1 for a,e in _bloki(b[:i],r'\(pad ') if b[a:e].split()[1].strip('"')==n); x,y,w,h=pola[n][z]; a=re.search(r'\(at \S+ \S+?(?: (\S+?))?\)',q)
            q=re.sub(r'\(at [^)]*\)',f'(at {g(x)} {g(y)}{" "+a[1] if a[1] else ""})',q,count=1); q=re.sub(r'\(size [^)]*\)',f'(size {g(w)} {g(h)})',q,count=1); b=b[:i]+q+b[k:]
        elif n=='' and okna: j=b.rindex('\n',0,i); b=b[:j]+b[k:]
    if okna:
        i=_bloki(b,r'\(pad ')[0][0]; wc=b[b.rindex('\n',0,i)+1:i]
        b=b[:i]+''.join(f'(pad "" smd rect (at {g(x)} {g(y)}{" "+g(kat) if kat else ""}) (size {g(w)} {g(h)}) (layers "{l}") (tstamp {uuid.uuid5(uuid.NAMESPACE_URL,f"DustONE/{nowa}/{l}/{x}/{y}")}))\n{wc}' for l,x,y,w,h in okna)+b[i:]
    for i,k in reversed(_bloki(b,r'\(fp_(?:line|poly)\b')):
        q=b[i:k]
        if 'SilkS' in q: b=b[:i]+re.sub(r'(?<= )(-?[\d.]+)(?=[ )])',lambda m: sito.get(m[1],m[1]),q)+b[k:]
        if 'CrtYd' in q: b=b[:i]+re.sub(r'\((start|end) (\S+) (\S+?)\)',lambda m: f'({m[1]} {g(k1 if float(m[2])>0 else -k0)} {g(math.copysign(ky,float(m[3])))})',q)+b[k:]
    b='\n'.join(l if '(model ' in l else l.replace(zr,nowa) for l in b.split('\n'))   # model 3D zostaje ten z biblioteki
    return re.sub(r'\(descr (?:"[^"]*"|[^)]*)\)',f'(descr "{opis}")',b,count=1)
def poprawione():
    """pliki biblioteki i te same footprinty w istniejącej płytce"""
    for n,(zr,*_) in POPRAWIONE.items():
        if os.path.exists(f'{OUT}/{zr}.kicad_mod'): open(f'{OUT}/{n}.kicad_mod','w',encoding='utf-8',newline='\n').write(popraw(open(f'{OUT}/{zr}.kicad_mod',encoding='utf-8').read(),n)); os.remove(f'{OUT}/{zr}.kicad_mod')
    p=PROJ+'/DustONE-ECU.kicad_pcb'
    if not os.path.exists(p): return
    cz=re.split(r'(?=^  \(footprint )',open(p,encoding='utf-8',newline='').read(),flags=re.M); k=0
    for i in range(1,len(cz)):
        zr=cz[i].split('"')[1].split(':')[1]; n=next((a for a,v in POPRAWIONE.items() if v[0]==zr),None)
        if n: j=cz[i].index('\n  )\n')+1; a=re.search(r'\n    \(at \S+ \S+?(?: (\S+?))?\)',cz[i]); cz[i]=popraw(cz[i][:j],n,float(a[1] or 0))+cz[i][j:]; k+=1
    open(p,'w',encoding='utf-8',newline='').write(''.join(cz)); print('poprawione footprinty:',len(POPRAWIONE),'elementów na płytce',k)
# modele 3D dla obudów, których model wskazany w footprincie nie istnieje w bibliotece KiCad: plik, przesunięcie, skala, obrót
K3='${KICAD7_3DMODEL_DIR}/'; P3='${KIPRJMOD}/3d/'; _0,_1=(0,0,0),(1,1,1)
MODELE={
 'SOIC-8_5.23x5.23mm_P1.27mm':(K3+'Package_SO.3dshapes/SOIC-8_5.3x5.3mm_P1.27mm.step',_0,_1,_0),'Infineon_PG-TDSON-8-43':(K3+'Package_TO_SOT_SMD.3dshapes/TDSON-8-1.step',_0,_1,_0),
 'Infineon_PG-TO263-7-11':(K3+'Package_TO_SOT_SMD.3dshapes/TO-263-7_TabPin8.step',(0,1.73,0),_1,(0,0,-90)),'D_SMA_WN_gap1.9':(K3+'Diode_SMD.3dshapes/D_SMA.step',_0,_1,_0),
 'C_1210_WN_gap2.4':(K3+'Capacitor_SMD.3dshapes/C_1210_3225Metric.step',_0,(1,1,.8),_0),   # CGA6M: grubość 2,0 mm, model KiCad 2,5
 'R_Shunt_Vishay_WSR2_WSR3':(P3+'Vishay_WSR3.step',_0,_1,_0),'BatteryHolder_Renata_SMTU2032-LF_1x2032':(P3+'BatteryHolder_Renata_SMTU2032-LF.step',_0,_1,_0),'Fuse_Bourns_MF-SM_7.98x5.44mm':(P3+'Fuse_Bourns_MF-SM050.step',_0,_1,_0),
 'Infineon_PG-TSDSO-14-22':(P3+'Infineon_PG-TSDSO-14-22.step',_0,_1,_0),'TI_DP0028A_HV':(P3+'TI_DP0028A.step',_0,_1,_0),
 **{n:(P3+n+'.step',_0,_1,_0) for n in ('TE_AMPSEAL_1-776163-1_35_Horizontal','Molex_MX150L_19427-0032_2x2_Horizontal','GCT_USB4720-03-A','C_Film_L26.5mm_W13.0mm_P22.50mm','TDK_SPM7054VC','Infineon_PG-DSO-20-88','Infineon_PG-DFN-8-1')}}
def wpisz_modele():
    """wpis (model …) w footprintach biblioteki i w istniejącej płytce, jako tekst"""
    def blok(n,wc): f,o,s,r=MODELE[n]; x=lambda v:' '.join(f'{q:g}' for q in v); return ''.join(wc+l+'\n' for l in (f'(model "{f}"',f'  (offset (xyz {x(o)}))',f'  (scale (xyz {x(s)}))',f'  (rotate (xyz {x(r)}))',')'))
    def zmien(b,n,wc): return re.sub(r'^'+wc+r'\(model .*?^'+wc+r'\)\n','',b,flags=re.M|re.S)+blok(n,wc)
    for n in MODELE:
        p=f'{OUT}/{n}.kicad_mod'; t=open(p,encoding='utf-8').read().rstrip(); assert t.endswith('\n)'); open(p,'w',encoding='utf-8',newline='\n').write(zmien(t[:-1],n,'  ')+')\n')
    p=PROJ+'/DustONE-ECU.kicad_pcb'
    if not os.path.exists(p): return
    cz=re.split(r'(?=^  \(footprint )',open(p,encoding='utf-8',newline='').read(),flags=re.M); k=0
    for i in range(1,len(cz)):
        n=cz[i].split('"')[1].split(':')[1]
        if n in MODELE: j=cz[i].index('\n  )\n')+1; cz[i]=zmien(cz[i][:j],n,'    ')+cz[i][j:]; k+=1
    open(p,'w',encoding='utf-8',newline='').write(''.join(cz)); print('modele 3D: footprintów',len(MODELE),'elementów na płytce',k)
if __name__=='__main__' and '--modele' in sys.argv: wpisz_modele()
elif __name__=='__main__' and '--poprawione' in sys.argv: poprawione()
elif __name__=='__main__':
    wlasne()
    for n,l in Z_KICAD.items(): shutil.copy(f'{LIB}/{l}.pretty/{n}.kicad_mod',OUT)
    p=f'{OUT}/LED_0603_1608Metric.kicad_mod'; s=open(p,encoding='utf-8').read()   # diody serwisowe stoją co 2,4 mm: na sitodruku tylko kreska katody, żeby zmieściła się nazwa
    s=re.sub(r'\n[ \t]*\(fp_line \(start (?:-1\.485 0\.735|0\.8 -0\.735)\)[^\n]*SilkS[^\n]*','',s).replace('(fp_line (start -1.485 -0.735) (end -1.485 0.735)','(fp_line (start -1.485 -0.475) (end -1.485 0.475)'); open(p,'w',encoding='utf-8',newline='\n').write(s)
    poprawione(); wpisz_modele(); print(len(os.listdir(OUT)),'footprintów')
