#!/usr/bin/env python3
"""Buduje DustONE-ECU.kicad_pcb / .kicad_pro / .kicad_dru z netlisty, BOM i rozmieszczenia uklad_v2.txt."""
from sciezki import *
import pcbnew, json, sys, math
from przypisanie import *; import uklad as U; from eksport import geom; from rysuj import tr
D=PROJ; L=D+'/DustONE.pretty'; MM=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y)); X0,Y0=60.0,40.0   # przesunięcie na arkuszu
P={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(NARZ+'/uklad_v2.txt')}
b=pcbnew.BOARD(); ds=b.GetDesignSettings(); b.SetCopperLayerCount(6)
F,B,I1,I2,I3,I4=pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.In3_Cu,pcbnew.In4_Cu
b.SetLayerName(I1,'In1.GND'); b.SetLayerName(I2,'In2.PWR'); b.SetLayerName(I3,'In3.SIG'); b.SetLayerName(I4,'In4.GND'); ds.SetBoardThickness(MM(1.6)); ds.SetAuxOrigin(V(X0,Y0+U.H)); ds.SetGridOrigin(V(X0,Y0+U.H))
nety={}
for s in sorted(set(siec.values())):
    if s=='NC': continue
    n=pcbnew.NETINFO_ITEM(b,s); b.Add(n); nety[s]=n
ilA={}
for r,l in mpn.items():
    ilA[r]=l[0]
import csv
A={}
for w in csv.DictReader(open(REPO+'/schemat/wynik/ECU-BOM.csv',encoding='utf-8-sig'),delimiter=';'):
    for o in re.split(r'[ ,]+',w['Oznaczenia'].strip()):
        if o not in DBOM.WARTOSC_WARIANTU or DBOM.WARTOSC_WARIANTU[o]['A']==w['Numer producenta']: A[o]=w
import importlib.util
OPIS_LED={}
def tekst(t,x,y,h=1.0,lay=pcbnew.F_SilkS,kat=0,gr=.15,just=None):
    q=pcbnew.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(X0+x,Y0+y)); q.SetLayer(lay); q.SetTextSize(pcbnew.VECTOR2I(MM(h),MM(h))); q.SetTextThickness(MM(gr)); q.SetTextAngleDegrees(kat)
    if lay in (pcbnew.B_SilkS,pcbnew.B_Fab): q.SetMirrored(True)
    if just=='L': q.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    if just=='R': q.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    b.Add(q); return q
OP={l.split()[0]:tuple(map(float,l.split()[1:])) for l in open(NARZ+'/opisy.txt',encoding='utf-8') if l[0]!='#'} if os.path.exists(NARZ+'/opisy.txt') else {}
blad=[]; UU=pickle.load(open(TMP+'/uuid.pkl','rb'))
for r in sorted(el):
    x,y,rot,s=P[r]; f=pcbnew.FootprintLoad(L,fp(r)); f.SetFPID(pcbnew.LIB_ID('DustONE',fp(r))); f.SetReference(r); f.SetValue(re.sub(r'\s+',' ',el[r]['wartosc'])); b.Add(f)
    f.SetPosition(V(X0+x,Y0+y))
    if s=='B': f.Flip(f.GetPosition(),True); f.SetOrientationDegrees(0) if False else None
    f.Rotate(f.GetPosition(),pcbnew.EDA_ANGLE(rot,pcbnew.DEGREES_T))
    w=A.get(r); f.SetProperty('Warianty',opis_wariantu(r))
    if w: f.SetProperty('MPN',w['Numer producenta']); f.SetProperty('Producent',w['Producent'])
    m={}
    for p in pins[r]:
        for q in pole(r,p): m[q]=siec[(r,p)]
    for pd in f.Pads():
        n=m.get(pd.GetNumber())
        if n and n!='NC': pd.SetNet(nety[n])
    # kontrola: położenie pól jak w programie rozmieszczającym
    g={}
    for q in geom(fp(r))[2]: g.setdefault(q[0],[]).append(tr(q[1],q[2],x,y,rot,s))
    for pd in f.Pads():
        if pd.GetNumber() in g and pd.GetNumber():
            c=pd.GetBoundingBox().GetCenter(); cx,cy=c.x/1e6-X0,c.y/1e6-Y0
            if min(math.hypot(cx-a,cy-c2) for a,c2 in g[pd.GetNumber()])>.02: blad.append((r,pd.GetNumber(),s,rot)); break
    bb=geom(fp(r))[0][0]; duzy=(bb[2]-bb[0])*(bb[3]-bb[1])>17 and r[0] not in 'RC' or r[0] in 'JUL' 
    f.Reference().SetVisible(duzy)
    if duzy: 
        f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(.8),MM(.8))); f.Reference().SetTextThickness(MM(.12)); f.Reference().SetPosition(f.GetPosition()); f.Reference().SetTextAngleDegrees(0)
        if r in OP:   # położenia z opisy.py: nic na polach i na innych opisach
            ox,oy,ok,oh=OP[r]; f.Reference().SetPosition(V(X0+ox,Y0+oy)); f.Reference().SetTextAngleDegrees(ok); f.Reference().SetTextSize(pcbnew.VECTOR2I(MM(oh),MM(oh))); f.Reference().SetTextThickness(MM(oh*.15))
    f.Value().SetVisible(False)
    for g_ in f.GraphicalItems():      # opis na warstwie montażowej: jeden, mieszczący się w elemencie
        if isinstance(g_,pcbnew.FP_TEXT) and 'REFERENCE' in g_.GetText():
            if duzy: g_.SetVisible(False)
            else:
                h_=min(.7,max(.35,max(bb[2]-bb[0],bb[3]-bb[1])/len(r)/1.15)); g_.SetTextSize(pcbnew.VECTOR2I(MM(h_),MM(h_))); g_.SetTextThickness(MM(h_*.15)); g_.SetPosition(f.GetPosition())
    f.SetPath(pcbnew.KIID_PATH('/'+UU[r][0]+'/'+UU[r][1]))
print('niezgodne pola:',blad[:10],len(blad))
for i,(x,y,rw) in enumerate(U.OTWORY):
    fh=f'MountingHole_M3_wolne_{2*rw:g}mm'; f=pcbnew.FootprintLoad(L,fh); f.SetFPID(pcbnew.LIB_ID('DustONE',fh)); f.SetReference(f'H{i+1}'); f.SetValue('M3'); f.SetPosition(V(X0+x,Y0+y)); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f)
# --- obrys z wycięciem na USB
xu=U.STALE['J6201'][0]; R=2.0; W,H=U.W,U.H
# głębokość 4,98 mm (karta GCT 5,03 ± 0,05) i naroża R 0,5 mm zamiast podcięć R 0,25: miedź 0,20 mm od krawędzi i frez JLCPCB (decyzja Pawła 27.12.2026)
pts=[(R,0),(xu-4.95,0),(xu-4.85,.75),(xu-4.525,1.0),(xu-4.525,4.48),(xu-4.025,4.98),(xu+4.025,4.98),(xu+4.525,4.48),(xu+4.525,1.0),(xu+4.85,.75),(xu+4.95,0),(W-R,0)]
def seg(a,c):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(X0+a[0],Y0+a[1])); s.SetEnd(V(X0+c[0],Y0+c[1])); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(.1)); b.Add(s)
def luk(a,m,c):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(X0+a[0],Y0+a[1]),V(X0+m[0],Y0+m[1]),V(X0+c[0],Y0+c[1])); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(.1)); b.Add(s)
kk=.5*(1-math.sqrt(.5))
for a,c in zip(pts,pts[1:]):
    if a[0]!=c[0] and a[1]!=c[1] and max(a[1],c[1])==4.98: luk(a,(xu-4.525+kk if a[0]<xu else xu+4.525-kk,4.98-kk),c)
    else: seg(a,c)
k=R*(1-math.sqrt(.5))
luk((W-R,0),(W-k,k),(W,R)); seg((W,R),(W,H-R)); luk((W,H-R),(W-k,H-k),(W-R,H)); seg((W-R,H),(R,H)); luk((R,H),(k,H-k),(0,H-R)); seg((0,H-R),(0,R)); luk((0,R),(k,k),(R,0))
# --- strefy miedzi i obszary zakazane
def strefa_cu(net,lays,poly,name,prio=0,clr=.2,zakaz=False,wh=None):
    z=pcbnew.ZONE(b); ls=pcbnew.LSET()
    for l in lays: ls.addLayer(l)
    z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
    for x,y in poly: o.Append(MM(X0+x),MM(Y0+y))
    z.SetZoneName(name)
    if zakaz: z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else: z.SetNet(nety[net]); z.SetAssignedPriority(prio); z.SetLocalClearance(MM(clr)); z.SetMinThickness(MM(.2)); z.SetThermalReliefGap(MM(.25)); z.SetThermalReliefSpokeWidth(MM(.4)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    b.Add(z); return z
e=.4
LV=[(56.5,22.4),(W-e,22.4),(W-e,H-e),(e,H-e),(e,60.4),(23.4,60.4),(23.4,59.2),(25.8,59.2),(25.8,60.4),(27.4,60.4),(27.4,49.3),(50.8,49.3),(50.8,47.6),(56.5,47.6)]
WNO=[(0,0),(55.8,0),(55.8,47.4),(50.6,47.4),(50.6,49.1),(27.2,49.1),(27.2,60.2),(26,60.2),(26,59),(23.2,59),(23.2,60.2),(0,60.2)]   # wycięcie 23,2–26: przelotki zwory mas NT3101 sięgają płaszczyzn GND
strefa_cu('GND',[I1,I4],LV,'GND_plaszczyzna')
strefa_cu('GND_USB',[I1,I4,B],[(57.5,e),(W-e,e),(W-e,13.9),(60.7,13.9),(60.7,9.4),(57.5,7.6)],'GND_USB')
strefa_cu(None,[F,I1,I2,I3,I4,B],[(57,14.25),(W,14.25),(W,22.15),(57,22.15)],'BARIERA_USB_8mm',zakaz=True)
strefa_cu(None,[I1,I4],WNO,'STREFA_WN_bez_masy_wewnetrznej',zakaz=True).SetDoNotAllowVias(False)   # przelotka 400 V łączy górę ze spodem, bez masy pod obwodami 400 V
z=strefa_cu(None,[I2,I3],WNO,'STREFA_WN_In2_In3_tylko_EXC_IN',zakaz=True); z.SetDoNotAllowVias(False); z.SetDoNotAllowCopperPour(False)   # w środku płytki tylko pole EXC_IN (miedz.py); żadnych ścieżek
def prost(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def bez_elementow(poly,name):
    z=strefa_cu(None,[B],poly,name,zakaz=True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowCopperPour(False); z.SetDoNotAllowFootprints(True)
bez_elementow(U.POLE,'POLE_STYKU_Z_PLYTA_AL_bez_elementow')
a,c,cx,cy=U.CIEPLO['Q3501']; x,y,_,_=P['Q3501']; Q35=(x+cx-a,y+cy-c,x+cx+a,y+cy+c); bez_elementow(prost(*Q35),'POLE_STYKU_Q3501_tylko_B_C')
for r in ('J8101','J3101'):
    x,y,rot,_=P[r]
    for n,q in enumerate(geom(fp(r))[1]):
        p=[tr(q[0],q[1],x,y,rot,'F'),tr(q[2],q[3],x,y,rot,'F')]; bez_elementow(prost(min(p[0][0],p[1][0]),min(p[0][1],p[1][1]),max(p[0][0],p[1][0]),max(p[0][1],p[1][1])),f'LUTOWANIE_{r}_{n+1}_3mm')
def ramka(x0,y0,x1,y1,lay,w=.15):
    q=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_RECT); q.SetStart(V(X0+x0,Y0+y0)); q.SetEnd(V(X0+x1,Y0+y1)); q.SetLayer(lay); q.SetWidth(MM(w)); b.Add(q)
def wielobok(p,lay,w=.15):
    q=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_POLY); q.SetPolyPoints([V(X0+x,Y0+y) for x,y in p]); q.SetFilled(False); q.SetLayer(lay); q.SetWidth(MM(w)); b.Add(q)
for lay in (pcbnew.B_SilkS,pcbnew.B_Fab): wielobok(U.POLE,lay); ramka(*Q35,lay)
for i,(x,y,rw) in enumerate(U.OTWORY):   # pod łbem śruby i podkładką bez ścieżek, przelotek i wylewek
    strefa_cu(None,[F,B],[(x+4*math.cos(k*math.pi/16),y+4*math.sin(k*math.pi/16)) for k in range(32)],f'OTWOR_H{i+1}_bez_miedzi',zakaz=True)
# --- opisy
LEDN={'D9104':'USB'}
for d in U.LED+['D9112']:
    n=[s for s in pins[d].values() if s.startswith('LED')]; LEDN[d]=(n[0].replace('LED_','').replace('_A','').replace('_K','') if n else d)
LEDN.update({'D9105':'CAN','D9106':'EN','D9107':'KILL1','D9108':'KILL2'}); print(LEDN)
for d,t in LEDN.items():
    x,y,rot,s=P[d]
    if d=='D9104': tekst(t,x-1.9,y,.8,just='R',gr=.12)
    elif d!='D9112': tekst(t,x,y-1.05,.7,gr=.12)   # kolumna diod serwisowych: nazwa nad swoją diodą
tekst('HV: OFF ≠ NO VOLTAGE',47.2,48.1,.8,just='R',gr=.12)
tekst('HIGH VOLTAGE 400 V',55.1,34.0,1.1,kat=90,gr=.18)
S=pcbnew.B_SilkS
from logo import LOGO; f=pcbnew.FootprintLoad(L,'Logo_DustWorx'); f.SetFPID(pcbnew.LIB_ID('DustONE','Logo_DustWorx')); f.SetReference('LOGO1'); f.SetPosition(V(X0+LOGO[0],Y0+LOGO[1])); b.Add(f); f.Flip(f.GetPosition(),False); f.SetOrientationDegrees(180)   # odbicie góra–dół + 180° = logo czytelne od spodu
tekst('Dust ONE ECU',60.4,19.7,1.2,S,gr=.18); tekst('PCB rev. A  2026-12',60.4,21.6,.8,S,gr=.12)
tekst('HIGH VOLTAGE 400 V',42.6,33.35,1.4,S,gr=.22)
for lay in (S,pcbnew.B_Fab):
    tekst('HEATSINK CONTACT  -  KEEP FREE',11.3,46,1.0,lay,kat=90)
    for n,(q,h) in enumerate((('HEATSINK',1.2),('CONTACT',1.2),('Q3501 (B/C)',.8),('KEEP FREE',.8))): tekst(q,(Q35[0]+Q35[2])/2,Q35[1]+2.4+1.85*n,h,lay)
pcbnew.SaveBoard(D+'/DustONE-ECU.kicad_pcb',b)
b=pcbnew.LoadBoard(D+'/DustONE-ECU.kicad_pcb') if False else b
# --- klasy sieci i reguły
wnet=[s for s in nety if WN.match(s)]; wn2=[s for s in nety if s in WN2]
moc=[s for s in nety if s in ('VBAT_IN','GND_FW','HMI_PWR','HMI_SW') or re.match(r'^(OUT\d|LAMP_OUT|INJ\d_OUT)$',s)]
zas=[s for s in nety if s in ('VBAT_D','VBAT_F','VBAT_PROT','VDD6','VDD5','VDD3_3','VSOUT1','PMIC_SDN6','VDD5_IGN','VDDA','GND','GND_IGN','VDD6_ESR','IGN_GATE')]
usb=[s for s in nety if s in ('GND_USB','LED_USB_A') or s.startswith('USB_') and s not in ('USB_DM','USB_DP','USB_DET','USB_V1P8V2')]
def kl(n,c,t,vd,vh,kol): return dict(bus_width=12,clearance=c,diff_pair_gap=.2,diff_pair_via_gap=.25,diff_pair_width=.2,line_style=0,microvia_diameter=.3,microvia_drill=.1,name=n,pcb_color=kol,schematic_color='rgba(0, 0, 0, 0.000)',track_width=t,via_diameter=vd,via_drill=vh,wire_width=6)
pro={'board':{'design_settings':{'defaults':{'board_outline_line_width':.1,'copper_line_width':.2,'silk_line_width':.12,'silk_text_size_h':.8,'silk_text_size_v':.8,'silk_text_thickness':.12},
  'rules':{'min_clearance':.15,'min_track_width':.15,'min_via_diameter':.5,'min_through_hole_diameter':.25,'min_via_annular_width':.1,'min_copper_edge_clearance':.3,'min_hole_clearance':.25,'min_hole_to_hole':.25,'min_silk_clearance':0.0,'min_text_height':.7,'min_text_thickness':.1,'solder_mask_clearance':0.0,'solder_mask_min_width':0.0,'solder_mask_to_copper_clearance':0.0,'use_height_for_length_calcs':True},
  'rule_severities':{'courtyards_overlap':'error','silk_overlap':'ignore','silk_over_copper':'ignore','silk_edge_clearance':'ignore','lib_footprint_issues':'ignore','lib_footprint_mismatch':'ignore','text_thickness':'ignore','text_height':'ignore','unconnected_items':'warning','extra_footprint':'ignore','missing_footprint':'error','net_conflict':'error','footprint_type_mismatch':'ignore','npth_inside_courtyard':'ignore','pth_inside_courtyard':'ignore','starved_thermal':'warning'},
  'track_widths':[0.0,.15,.2,.3,.5,1.0,2.0,3.0],'via_dimensions':[{'diameter':0.0,'drill':0.0},{'diameter':.5,'drill':.25},{'diameter':.6,'drill':.3},{'diameter':.8,'drill':.4}]}},
 'meta':{'filename':'DustONE-ECU.kicad_pro','version':1},
 'net_settings':{'classes':[kl('Default',.15,.2,.6,.3,'rgba(0, 0, 0, 0.000)'),kl('MOC',.2,2.0,.8,.4,'rgb(194, 90, 0)'),kl('WN',3.0,.8,.8,.4,'rgb(220, 0, 0)'),kl('WN_250V',1.5,.5,.8,.4,'rgb(220, 0, 120)'),kl('ZASILANIE',.15,.5,.6,.3,'rgb(0, 120, 60)'),kl('USB_IZO',.15,.2,.6,.3,'rgb(0, 90, 160)')],
   'meta':{'version':3},'net_colors':None,'netclass_assignments':None,
   'netclass_patterns':[{'netclass':'WN','pattern':s} for s in wnet]+[{'netclass':'WN_250V','pattern':s} for s in wn2]+[{'netclass':'MOC','pattern':s} for s in moc]+[{'netclass':'ZASILANIE','pattern':s} for s in zas]+[{'netclass':'USB_IZO','pattern':s} for s in usb]},
 'libraries':{'pinned_footprint_libs':['DustONE'],'pinned_symbol_libs':['DustONE']},'pcbnew':{'last_paths':{},'page_layout_descr_file':''},'schematic':{'legacy_lib_dir':'','legacy_lib_list':[]},'sheets':[],'text_variables':{}}
json.dump(pro,open(D+'/DustONE-ECU.kicad_pro','w'),indent=1)
open(D+'/DustONE-ECU.kicad_dru','w').write('''(version 1)
# Obwody 12 V: klasa MOC ma 0,2 mm w strefach; przy polach ukladow i przelotkach w szczelinach wystarcza 0,15 mm (IPC-2221B B4, plytka lakierowana)
(rule "Obwody 12 V przy polach 0,15 mm" (condition "A.NetClass == 'MOC'") (constraint clearance (min 0.15mm)))
# ECU-IGN-027: odstęp strefy WN (600 V, IPC-2221B B2) >= 3,0 mm; pola jednego elementu wg karty obudowy, najmniej 1,8 mm (A6)
(rule "WN do wszystkiego 3,0 mm" (condition "A.NetClass == 'WN'") (constraint clearance (min 3.0mm)))
(rule "WN w obrebie jednego elementu 1,8 mm" (condition "A.NetClass == 'WN' && A.Type == 'Pad' && B.Type == 'Pad' && A.Parent == B.Parent") (constraint clearance (min 1.8mm)))
# Pole miedzi pod elementem 400 V (nazwa konczy sie oznaczeniem elementu) siega do krawedzi pola lutowniczego: od drugiego pola tego samego elementu dzieli je odstep obudowy, od wszystkiego innego 3,0 mm
(rule "WN pole pod elementem D3101" (condition "A.Type == 'Zone' && A.Name == 'RM_*_D3101' && (A.NetClass == 'WN' || B.NetClass == 'WN') && ((B.Type == 'Pad' && (B.Parent == 'D3101')) || (B.Type == 'Zone' && B.Name == 'RM_*_D3101'))") (constraint clearance (min 1.89mm)))
(rule "WN pole pod elementem C3111" (condition "A.Type == 'Zone' && A.Name == 'RM_*_C3111' && (A.NetClass == 'WN' || B.NetClass == 'WN') && ((B.Type == 'Pad' && (B.Parent == 'C3111')) || (B.Type == 'Zone' && B.Name == 'RM_*_C3111'))") (constraint clearance (min 1.79mm)))
(rule "WN pole pod elementem C3103" (condition "A.Type == 'Zone' && A.Name == 'RM_*_C3103' && (A.NetClass == 'WN' || B.NetClass == 'WN') && ((B.Type == 'Pad' && (B.Parent == 'C3103')) || (B.Type == 'Zone' && B.Name == 'RM_*_C3103'))") (constraint clearance (min 2.39mm)))
(rule "WN pole pod elementem Q3101" (condition "A.Type == 'Zone' && A.Name == 'RM_*_Q3101' && (A.NetClass == 'WN' || B.NetClass == 'WN') && ((B.Type == 'Pad' && (B.Parent == 'Q3101')) || (B.Type == 'Zone' && B.Name == 'RM_*_Q3101'))") (constraint clearance (min 2.14mm)))
(rule "WN pole pod elementem Q3102" (condition "A.Type == 'Zone' && A.Name == 'RM_*_Q3102' && (A.NetClass == 'WN' || B.NetClass == 'WN') && ((B.Type == 'Pad' && (B.Parent == 'Q3102')) || (B.Type == 'Zone' && B.Name == 'RM_*_Q3102'))") (constraint clearance (min 2.14mm)))
(rule "WN pole pod elementem Q3501" (condition "A.Type == 'Zone' && A.Name == 'RM_*_Q3501' && (A.NetClass == 'WN' || B.NetClass == 'WN') && ((B.Type == 'Pad' && (B.Parent == 'Q3501')) || (B.Type == 'Zone' && B.Name == 'RM_*_Q3501'))") (constraint clearance (min 2.14mm)))
# Ogranicznik i tlumik: miedzy sasiednimi wezlami stoi jedna dioda TVS albo jeden rezystor, wiec odstep jak miedzy polami tego elementu
(rule "WN sasiednie wezly ogranicznika i tlumika 1,8 mm" (condition "(A.NetName == 'CAP_HV' && B.NetName == 'LIM_T1') || (A.NetName == 'LIM_T1' && B.NetName == 'LIM_T2') || (A.NetName == 'LIM_T2' && B.NetName == 'LIM_G') || (A.NetName == 'EXC_IN' && B.NetName == 'DAMP_1') || (A.NetName == 'DAMP_1' && B.NetName == 'DAMP_2')") (constraint clearance (min 1.79mm)))
# R9119 to pierwszy z czterech rezystorow lancucha diody: na kazdym najwyzej 1/4 napiecia, wiec jak w lancuchach pomiarowych
(rule "WN pole CAP_HV przy R9119 1,8 mm" (condition "A.Type == 'Zone' && A.Name == 'RM_CAP_HV_F*' && B.NetName == 'LED_HV_1'") (constraint clearance (min 1.79mm)))
# Łańcuchy rezystorów: ścieżka łącząca sąsiednie rezystory ma od sąsiedniego węzła tyle, co pola rezystora 1206 (>= 1,8 mm); na jeden rezystor przypada najwyżej 1/3 napięcia
(rule "WN lancuchy rezystorow 1,8 mm" (condition "(A.Type == 'Track' || B.Type == 'Track' || A.Type == 'Via' || B.Type == 'Via') && ((A.NetName == 'EXC_IN' && B.NetName == 'EXC_V_SENSE_D1') || (A.NetName == 'EXC_V_SENSE_D1' && B.NetName == 'EXC_V_SENSE_D2') || (A.NetName == 'EXC_V_SENSE_D2' && B.NetName == 'EXC_V_SENSE_D3') || (A.NetName == 'EXC_V_SENSE_D3' && B.NetName == 'EXC_V_SENSE_D4') || (A.NetName == 'EXC_V_SENSE_D4' && B.NetName == 'EXC_V_SENSE') || (A.NetName == 'CAP_HV' && B.NetName == 'CAP_V_SENSE_D1') || (A.NetName == 'CAP_V_SENSE_D1' && B.NetName == 'CAP_V_SENSE_D2') || (A.NetName == 'CAP_V_SENSE_D2' && B.NetName == 'CAP_V_SENSE_D3') || (A.NetName == 'CAP_V_SENSE_D3' && B.NetName == 'CAP_V_SENSE_D4') || (A.NetName == 'CAP_V_SENSE_D4' && B.NetName == 'CAP_V_SENSE') || (A.NetName == 'CAP_HV' && B.NetName == 'RDIS_1') || (A.NetName == 'RDIS_1' && B.NetName == 'RDIS_2') || (A.NetName == 'RDIS_2' && B.NetName == 'COIL_OUT') || (A.NetName == 'CAP_HV' && B.NetName == 'LED_HV_1') || (A.NetName == 'LED_HV_1' && B.NetName == 'LED_HV_2') || (A.NetName == 'LED_HV_2' && B.NetName == 'LED_HV_3') || (A.NetName == 'LED_HV_3' && B.NetName == 'LED_HV_A') || (A.NetName == 'COIL_OUT' && B.NetName == 'TCI_Z1') || (A.NetName == 'COIL_OUT' && B.NetName == 'TCI_F1'))") (constraint clearance (min 1.8mm)))
(rule "WN do podkladki sruby M3 3,0 mm (podkladka 7 mm, otwor 3,2 mm)" (condition "A.NetClass == 'WN' && (B.Parent == 'H1' || B.Parent == 'H2' || B.Parent == 'H3' || B.Parent == 'H4' || B.Parent == 'H5')") (constraint physical_hole_clearance (min 4.9mm)))
(rule "TCI 200 V 1,5 mm" (condition "A.NetClass == 'WN_250V' && B.NetClass != 'WN'") (constraint clearance (min 1.5mm)))
(rule "Strona laptopa USB do reszty 4 mm (arkusz 6.2)" (condition "A.NetClass == 'USB_IZO' && B.NetClass != 'USB_IZO' && B.NetName != ''") (constraint clearance (min 4.0mm)))
(rule "Gniazdo USB: krawedz wg karty GCT" (condition "A.Parent == 'J6201' || A.insideCourtyard('J6201')") (constraint edge_clearance (min 0.2mm)))
# Wylewka GND na gorze i spodzie nie laczy sie z pinami zlacza J8101: masa pinow idzie plaszczyznami In1 i In4, a piny daja sie lutowac recznie
(rule "Piny GND J8101 tylko do plaszczyzn wewnetrznych" (condition "A.Type == 'Zone' && A.Name == 'RM_WYL_GND_*' && B.Parent == 'J8101'") (constraint zone_connection none))
# Kolki zlaczy: miedz 0,5 mm od otworu
(rule "Kolki zlaczy 0,5 mm" (condition "(A.Type == 'Zone' || A.Type == 'Track' || A.Type == 'Via') && B.Pad_Type == 'NPTH, mechanical' && (B.Parent == 'J8101' || B.Parent == 'J3101')") (constraint physical_hole_clearance (min 0.5mm)))
# Przelotki sygnalow 0,5/0,2 mm: pole zgodne z IPC-2221B 9.1.1 dla poziomu C (0,2 + 2 x 0,05 + 0,2); obwody mocy 0,6/0,3
(rule "Przelotki sygnalow 0,5/0,2" (condition "A.Type == 'Via'") (constraint hole_size (min 0.2mm)))
''')
open(D+'/fp-lib-table','w').write('(fp_lib_table\n  (version 7)\n  (lib (name "DustONE")(type "KiCad")(uri "${KIPRJMOD}/DustONE.pretty")(options "")(descr "Dust ONE — footprinty ECU"))\n)\n')
print('elementy',len(b.GetFootprints()),'sieci',b.GetNetCount(),'WN',len(wnet),'moc',moc,'usb',usb)
# --- wypełnienie płaszczyzn (projekt z klasami sieci i regułami musi już istnieć)
b2=pcbnew.LoadBoard(D+'/DustONE-ECU.kicad_pcb'); pcbnew.ZONE_FILLER(b2).Fill(b2.Zones()); pcbnew.SaveBoard(D+'/DustONE-ECU.kicad_pcb',b2)
prl=D+'/DustONE-ECU.kicad_prl'
if os.path.exists(prl): os.remove(prl)
