#!/usr/bin/env python3
"""Biblioteka footprintów płytki HMI (pcb/DustONE-HMI/DustONE.pretty): własne z rysunków producentów + sprawdzone footprinty z biblioteki ECU."""
from dane_hmi import *
import math, shutil
from math import cos,sin,radians
def pad(n,x,y,w,h,ksz='smd roundrect',lay='"F.Cu" "F.Paste" "F.Mask"'):
    rr=' (roundrect_rratio %.3f)'%min(0.25,0.25/min(w,h)) if 'roundrect' in ksz else ''
    return f'  (pad "{n}" {ksz} (at {x:.5g} {y:.5g}) (size {w:.5g} {h:.5g}) (layers {lay}){rr})'
def tht(n,x,y,d,otw,ksz='circle'): return f'  (pad "{n}" thru_hole {ksz} (at {x:.5g} {y:.5g}) (size {d} {d}) (drill {otw}) (layers *.Cu *.Mask))'
def linie(pts,lay,w,zam=True):
    P=pts+[pts[0]] if zam else pts
    return [f'  (fp_line (start {a[0]:.5g} {a[1]:.5g}) (end {b[0]:.5g} {b[1]:.5g}) (stroke (width {w}) (type solid)) (layer "{lay}"))' for a,b in zip(P,P[1:])]
def kolo(r,w,lay,x=0,y=0): return f'  (fp_circle (center {x:.5g} {y:.5g}) (end {x+r:.5g} {y:.5g}) (stroke (width {w}) (type solid)) (fill none) (layer "{lay}"))'
def pr(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def kropka(x,y): return f'  (fp_circle (center {x} {y}) (end {x+.15} {y}) (stroke (width 0.3) (type solid)) (fill none) (layer "F.SilkS"))'
def zapisz(n,opis,pady,obrys,kurt,attr='smd',silk=(),extra=(),kurtB=None):
    t=[f'(footprint "{n}" (version 20221018) (generator DustONE)','  (layer "F.Cu")',f'  (descr "{opis}")',f'  (attr {attr})',
       f'  (fp_text reference "REF**" (at 0 {min(p[1] for p in kurt)-1:.5g}) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))',
       f'  (fp_text value "{n}" (at 0 {max(p[1] for p in kurt)+1:.5g}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
       '  (fp_text user "${REFERENCE}" (at 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',*linie(obrys,'F.Fab',.1),*linie(kurt,'F.CrtYd',.05)]
    if kurtB: t+=linie(kurtB,'B.CrtYd',.05)
    for s in silk: t+=linie(s,'F.SilkS',.12,False)
    open(f'{LIB}/{n}.kicad_mod','w',encoding='utf-8',newline='\n').write('\n'.join(t+list(extra)+pady+[')'])+'\n')
def rogi(a,b,d,l):
    """narożniki na opisie: prostokąt ±a, ±b odsunięty o d, kreski długości l"""
    a+=d;b+=d; return [[(sx*(a-l),sy*b),(sx*a,sy*b),(sx*a,sy*(b-l))] for sx,sy in ((1,-1),(1,1),(-1,1))]
Z_ECU='SOT-23-6 SOT-23 LQFP-100_14x14mm_P0.5mm Crystal_SMD_3225-4Pin_3.2x2.5mm PinHeader_2x05_P1.27mm_Vertical_SMD SOIC-14_3.9x8.7mm_P1.27mm Infineon_PG-TSDSO-14-22 D_SOD-128 LED_0603_1608Metric L_0603_1608Metric MountingHole_M3_wolne_10mm Logo_DustWorx C_0603_1608Metric R_0603_1608Metric C_0805_2012Metric R_0805_2012Metric C_1206_3216Metric R_1206_3216Metric C_1210_3225Metric'.split()
def wlasne():
    # J401 Hirose FH28K-50S-0.5SH, rys. EDC-380099-00-00 rew. 3. Taśma wchodzi od +y. Numer pola = numer żyły taśmy panelu; styk 1 Hirose (△) to pole 50, z lewej
    P=[pad(n,-12.25+.5*(50-n),0,.3,1.3,'smd rect','"F.Cu" "F.Mask"') for n in range(1,51)]+[pad('',-12.25+.5*(50-n),0,.25,1.3,'smd rect','"F.Paste"') for n in range(1,51)]
    P+=[pad(m,x,.65+3.9+1.1,1.8,2.2,'smd rect') for m,x in (('MP1',-14.4),('MP2',14.4))]
    t=lambda s,x: f'  (fp_text user "{s}" (at {x} -1.5) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))'
    zapisz('Hirose_FH28K-50S-0.5SH','Hirose FH28K-50S-0.5SH, EDC-380099-00-00 rew. 3: pola 0,30 x 1,30 co 0,5, mocujace 1,8 x 2,2; numer pola = zyla tasmy panelu, znak trojkata Hirose przy polu 50',P,
        pr(-14.95,.55,14.95,7.05),pr(-15.55,-.95,15.55,7.3),silk=[[(-13,-.1),(-15.1,-.1),(-15.1,4.2)],[(13,-.1),(15.1,-.1),(15.1,4.2)],[(-15.1,7.05),(15.1,7.05)]],extra=[t('50',-12.25),t('1',12.25)])
    # J801 Amphenol LTW M12A-08PMMP-SF8002, rys. rew. J: 7 otworów na okręgu 5,50 co 49°, przerwa 66° między 1 i 2, pin 8 w środku, otwory 1,00. Widok od strony złącza (front view): klucz 45°, piny odwrotnie do zegara
    K={1:12,2:78,3:127,4:176,5:225,6:274,7:323}; P=[tht(n,2.75*cos(radians(a)),-2.75*sin(radians(a)),1.6,1.0,'rect' if n==1 else 'circle') for n,a in K.items()]+[tht(8,0,0,1.6,1.0)]
    szesc=[(10.3*sin(radians(60*k)),-10.3*cos(radians(60*k))) for k in range(6)]
    zapisz('Amphenol_M12A-08PMMP-SF8002','Amphenol LTW M12A-08PMMP-SF8002 rew. J, M12 kod A, 8 stykow meskich, prosto; otwory 1,00 na okregu 5,50; kolnierz 18 x 20,6 na wysokosci 3-5 mm, sciana 5 mm od plytki',P,
        szesc,[(x*1.04,y*1.04) for x,y in szesc],'through_hole',[szesc+[szesc[0]]],[kolo(3.75,.1,'F.Fab'),kolo(8.05,.1,'F.Fab')],kurtB=pr(-6.55,-6.55,6.55,6.55))
    import math; K16=[(round(3.75*math.cos(math.pi*k/8),3),round(3.75*math.sin(math.pi*k/8),3)) for k in range(16)]
    # H801 otwór metalizowany M3 z polem 7 mm po obu stronach (styk z obudową)
    zapisz('MountingHole_M3_metalizowany_7mm','Otwor M3 metalizowany, pole 7 mm po obu stronach: polaczenie z metalowa obudowa; obrys = podkladka 7 mm + 0,25 mm',[tht(1,0,0,7.0,3.2)],pr(-3.5,-3.5,3.5,3.5),K16,'through_hole',kurtB=K16)
    # U301 BT818Q-R, BRT_000302 rozdz. obudowa: VQFN-64 9 x 9, wyprowadzenia 0,25 x 0,40, pole 6,0 x 6,0
    P=[]
    for i in range(16):
        q=-3.75+.5*i; P+=[pad(1+i,-4.44,q,.88,.25),pad(17+i,q,4.44,.25,.88),pad(33+i,4.44,-q,.88,.25),pad(49+i,-q,-4.44,.25,.88)]
    P+=[pad(65,0,0,6,6,'smd rect','"F.Cu" "F.Mask"')]+[pad('',x,y,1.55,1.55,'smd rect','"F.Paste"') for x in (-1.95,0,1.95) for y in (-1.95,0,1.95)]
    zapisz('BRT_VQFN-64_9x9mm_P0.5mm_EP6x6mm','Bridgetek BT818Q-R VQFN-64 9 x 9 mm, raster 0,5, pole cieplne 6 x 6 mm (pasta 60 %)',P,[(-3.5,-4.5),(4.5,-4.5),(4.5,4.5),(-4.5,4.5),(-4.5,-3.5)],pr(-5.15,-5.15,5.15,5.15),silk=rogi(4.5,4.5,.15,.5),extra=[kropka(-4.6,-4.6)])
    # U302 S25FL256LAGMFM000, 002-15547: SO3016 300 mil, 10,3 x 7,5, rozstaw z nóżkami 10,3
    P=[pad(1+i,-4.65,-4.445+1.27*i,2.05,.6) for i in range(8)]+[pad(9+i,4.65,4.445-1.27*i,2.05,.6) for i in range(8)]
    zapisz('SOIC-16W_7.5x10.3mm_P1.27mm','SO-16 300 mil (Infineon SO3016, 002-15547)',P,pr(-3.75,-5.15,3.75,5.15),pr(-5.95,-5.4,5.95,5.4),silk=[[(-3.6,-5.27),(3.6,-5.27)],[(-3.6,5.27),(3.6,5.27)]],extra=[kropka(-5.3,-5.15)])
    # U701 Vishay VEML6031X00, dok. 80007 rew. 1.4 str. 12
    P=[pad(n,x,y,.79,.85,'smd rect') for n,x,y in ((5,-1.145,-.6),(6,-1.145,.6),(3,1.145,-.6),(2,1.145,.6))]+[pad(n,0,y,.85,.79,'smd rect') for n,y in ((4,-1.035),(1,1.035))]
    zapisz('Vishay_VEML6031X00','Vishay VEML6031X00, 80007 rew. 1.4: pola producenta; okienko czujnika w srodku',P,pr(-1.335,-1.225,1.335,1.225),pr(-1.8,-1.7,1.8,1.7),silk=[[(-1.1,1.65),(1.1,1.65)]],extra=[kolo(.45,.1,'F.Fab')])
    # U102 TLS810D1EJV50 PG-DSO-8 z polem 2,65 x 3,0
    P=[pad(1+i,-2.7,-1.905+1.27*i,1.6,.6) for i in range(4)]+[pad(5+i,2.7,1.905-1.27*i,1.6,.6) for i in range(4)]+[pad(9,0,0,2.65,3.0,'smd rect','"F.Cu" "F.Mask"')]+[pad('',x,y,1.0,1.15,'smd rect','"F.Paste"') for x in (-.65,.65) for y in (-.72,.72)]
    zapisz('Infineon_PG-DSO-8_EP2.65x3.0','Infineon PG-DSO-8 z polem 2,65 x 3,0 (TLS810D1EJV50), raster 1,27',P,pr(-1.95,-2.45,1.95,2.45),pr(-3.75,-2.7,3.75,2.7),silk=[[(-1.9,-2.6),(1.9,-2.6)],[(-1.9,2.6),(1.9,2.6)]],extra=[kropka(-3.2,-2.65)])
    # U501 TLD5097EP: jak PG-TSDSO-14-22 z ECU, pole cieplne 2,65 x 3,0 zamiast 4,0
    P=[pad(1+i,-2.85,-1.95+.65*i,1.31,.45,'smd rect') for i in range(7)]+[pad(8+i,2.85,1.95-.65*i,1.31,.45,'smd rect') for i in range(7)]+[pad(15,0,0,2.65,3.0,'smd rect','"F.Cu" "F.Mask"')]+[pad('',x,y,1.0,1.15,'smd rect','"F.Paste"') for x in (-.65,.65) for y in (-.72,.72)]
    zapisz('Infineon_PG-TSDSO-14_EP2.65x3.0','Infineon PG-TSDSO-14 z polem 2,65 x 3,0 (TLD5097EP), raster 0,65',P,pr(-1.95,-2.45,1.95,2.45),pr(-3.75,-2.7,3.75,2.7),silk=[[(-1.9,-2.6),(1.9,-2.6)],[(-1.9,2.6),(1.9,2.6)]],extra=[kropka(-3.2,-2.55)])
    # D103, D502 BAT46WQ: Diodes SOD123, pola producenta 0,90 x 0,95, X1 = 4,05; 1 = katoda
    zapisz('Diodes_SOD123','Diodes Inc. SOD123 (BAT46WQ), DS38295: pola 0,90 x 0,95, X1 4,05; 1 = katoda',[pad(1,-1.575,0,.9,.95),pad(2,1.575,0,.9,.95)],pr(-1.33,-.78,1.33,.78),pr(-2.3,-1.05,2.3,1.05),silk=[[(1.3,-.95),(-2.25,-.95),(-2.25,.95),(1.3,.95)]])
    # L501 Bourns SRF0703HA-100M, tryb dwóch uzwojeń: 1 lewe górne, 2 prawe górne, 3 prawe dolne, 4 lewe dolne
    zapisz('L_Bourns_SRF0703HA','Bourns SRF0703HA, dwa uzwojenia 1-3 i 2-4: pola 1,40 x 3,00, przerwa 0,40, razem 7,90',[pad(1,-.9,-2.45,1.4,3),pad(2,.9,-2.45,1.4,3),pad(3,.9,2.45,1.4,3),pad(4,-.9,2.45,1.4,3)],pr(-3.8,-3.8,3.8,3.8),pr(-4.05,-4.2,4.05,4.2),
        silk=[[(-1.9,-3.92),(-3.92,-3.92),(-3.92,3.92),(-1.9,3.92)],[(1.9,-3.92),(3.92,-3.92),(3.92,3.92),(1.9,3.92)]],extra=[kropka(-2.0,-3.2)])
    # L101 Bourns SRP4020TA: pola razem 5,2, przerwa 2,2, wysokość 2,4
    zapisz('L_Bourns_SRP4020TA','Bourns SRP4020TA: pola 1,50 x 2,40, przerwa 2,20',[pad(1,-1.85,0,1.5,2.4),pad(2,1.85,0,1.5,2.4)],pr(-2.35,-2.155,2.35,2.155),pr(-2.85,-2.4,2.85,2.4),silk=[[(-2.3,-2.27),(2.3,-2.27)],[(-2.3,2.27),(2.3,2.27)]])
    # RN401–RN407 Panasonic EXB38V (AOC0000C14): 3,2 x 1,6, raster 0,8, końcówki 0,45/0,65 x 0,35
    P=[pad(1+i,-.85,-1.2+.8*i,.9,.45 if i in (1,2) else .5,'smd rect') for i in range(4)]+[pad(5+i,.85,1.2-.8*i,.9,.45 if i in (1,2) else .5,'smd rect') for i in range(4)]
    zapisz('R_Array_Panasonic_EXB38V','Panasonic EXB38V, 4 rezystory 3,2 x 1,6, raster 0,8; pola z wymiarow obudowy, 0,5 mm na lut przy krawedzi',P,pr(-.8,-1.6,.8,1.6),pr(-1.55,-1.8,1.55,1.8),silk=[[(-.7,-1.75),(.7,-1.75)],[(-.7,1.75),(.7,1.75)]],extra=[kropka(-1.55,-1.75)])
    # U901 TPA2005D1DGN, rys. TI DGN0008G (4225480/C): nóżki 1,40 x 0,45 co 0,65, rozstaw 4,40; miedź pola 2,0 x 2,94, odsłonięte 1,85 x 2,15, pasta 80 %
    P=[pad(1+i,-2.2,-.975+.65*i,1.4,.45,'smd rect') for i in range(4)]+[pad(5+i,2.2,.975-.65*i,1.4,.45,'smd rect') for i in range(4)]+[pad(9,0,0,2.0,2.94,'smd rect','"F.Cu"'),pad('',0,0,1.85,2.15,'smd rect','"F.Mask"')]+[pad('',x,y,.75,.95,'smd rect','"F.Paste"') for x in (-.43,.43) for y in (-.53,.53)]
    zapisz('TI_DGN0008G_HVSSOP-8_EP1.85x2.15','Texas Instruments DGN0008G HVSSOP-8 z polem (TPA2005D1DGN), rys. 4225480/C',P,pr(-1.5,-1.5,1.5,1.5),pr(-3.15,-1.75,3.15,1.75),silk=[[(-1.4,-1.62),(1.4,-1.62)],[(-1.4,1.62),(1.4,1.62)]],extra=[kropka(-2.2,-1.5)])
    # J901 JST SM02B-GHS-TB, eGH.pdf str. 2 i 3: pola 0,60 x 1,70 co 1,25, mocujące 1,00 x 2,70; obudowa 5,75 x 4,05 x 4,25, wtyk wchodzi od +y
    P=[pad(1,-.625,-1.85,.6,1.7),pad(2,.625,-1.85,.6,1.7),pad('MP1',-2.475,1.35,1.0,2.7),pad('MP2',2.475,1.35,1.0,2.7)]
    zapisz('JST_SM02B-GHS-TB','JST GH SM02B-GHS-TB, 2 styki, boczne (eGH.pdf): pola 0,60 x 1,70, mocujace 1,00 x 2,70; wtyk od dolu rysunku',P,pr(-2.875,-1.6,2.875,2.45),
        [(-3.125,-1.85),(-1.2,-1.85),(-1.2,-2.95),(1.2,-2.95),(1.2,-1.85),(3.125,-1.85),(3.125,-.25),(3.225,-.25),(3.225,2.95),(-3.225,2.95),(-3.225,-.25),(-3.125,-.25)],silk=[[(-1.1,-1.72),(-2.99,-1.72),(-2.99,-.3)],[(1.1,-1.72),(2.99,-1.72),(2.99,-.3)],[(-1.8,2.57),(1.8,2.57)]],extra=[kropka(-1.3,-2.3)])
    zapisz('TestPad_1.5mm','Pole testowe 1,5 mm',['  (pad "1" smd circle (at 0 0) (size 1.5 1.5) (layers "F.Cu" "F.Mask"))'],pr(-.75,-.75,.75,.75),pr(-1,-1,1,1),'exclude_from_pos_files exclude_from_bom')
# modele 3D: plik KiCad (K3) albo własny z modele3d_hmi.py (P3)
K3='${KICAD7_3DMODEL_DIR}/'; P3='${KIPRJMOD}/3d/'
MODELE={'BRT_VQFN-64_9x9mm_P0.5mm_EP6x6mm':K3+'Package_DFN_QFN.3dshapes/QFN-64-1EP_9x9mm_P0.5mm_EP6x6mm','SOIC-16W_7.5x10.3mm_P1.27mm':K3+'Package_SO.3dshapes/SOIC-16W_7.5x10.3mm_P1.27mm',
 'Infineon_PG-DSO-8_EP2.65x3.0':K3+'Package_SO.3dshapes/SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm','Diodes_SOD123':K3+'Diode_SMD.3dshapes/D_SOD-123','R_Array_Panasonic_EXB38V':K3+'Resistor_SMD.3dshapes/R_Array_Convex_4x0603',
 'JST_SM02B-GHS-TB':K3+'Connector_JST.3dshapes/JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal','Infineon_PG-TSDSO-14_EP2.65x3.0':P3+'Infineon_PG-TSDSO-14-22','TI_DGN0008G_HVSSOP-8_EP1.85x2.15':P3+'TI_DGN0008G_HVSSOP-8',
 **{n:P3+n for n in ('Amphenol_M12A-08PMMP-SF8002','Hirose_FH28K-50S-0.5SH','L_Bourns_SRF0703HA','L_Bourns_SRP4020TA','Vishay_VEML6031X00')}}
def modele():
    for n,m in MODELE.items():
        p=f'{LIB}/{n}.kicad_mod'; t=open(p,encoding='utf-8').read().rstrip(); assert t.endswith(')') and '(model' not in t,n
        open(p,'w',encoding='utf-8',newline='\n').write(t[:-1].rstrip()+f'\n  (model "{m}.step"\n    (offset (xyz 0 0 0))\n    (scale (xyz 1 1 1))\n    (rotate (xyz 0 0 0))\n  )\n)\n')
if __name__=='__main__':
    os.makedirs(LIB,exist_ok=True)
    for f in Z_ECU: shutil.copyfile(f'{LIB_ECU}/{f}.kicad_mod',f'{LIB}/{f}.kicad_mod')
    wlasne(); modele(); uz={fp(r) for r in el}; ma={f[:-10] for f in os.listdir(LIB)}
    print('footprintów',len(ma),'| brak:',sorted(uz-ma),'| nieużyte:',sorted(ma-uz))
