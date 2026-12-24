#!/usr/bin/env python3
"""trasy_dane.py wyjście.json — geometria płytki (pola, strefy, ścieżki, przelotki, wypełnienia) z DustONE-ECU.kicad_pcb dla pozostałych narzędzi tras. Python KiCad (moduł pcbnew)."""
from sciezki import *
import pcbnew,json,sys
b=pcbnew.LoadBoard(PROJ+'/DustONE-ECU.kicad_pcb'); X0,Y0=60,40; mm=lambda v:v/1e6
pro=json.load(open(PROJ+'/DustONE-ECU.kicad_pro',encoding='utf-8'))['net_settings']; kl={p['pattern']:p['netclass'] for p in pro['netclass_patterns']}
L=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu,pcbnew.In3_Cu,pcbnew.In4_Cu]; P=[]
def pts(o): return [(round(mm(o.CPoint(i).x)-X0,4),round(mm(o.CPoint(i).y)-Y0,4)) for i in range(o.PointCount())]
for f in b.GetFootprints():
    for p in f.Pads():
        q=p.GetPosition(); d=p.GetDrillSize(); th=d.x>0; lay=[i for i,l in enumerate(L) if p.IsOnLayer(l)]
        if not lay and not th: continue
        s=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s,(L[lay[0]] if lay else pcbnew.F_Cu),0,5000,pcbnew.ERROR_OUTSIDE)
        P.append(dict(ref=f.GetReference(),num=p.GetNumber(),net=p.GetNetname(),x=round(mm(q.x)-X0,4),y=round(mm(q.y)-Y0,4),lay=lay,drill=[mm(d.x),mm(d.y)],npth=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH,poly=[pts(s.Outline(i)) for i in range(s.OutlineCount())],w=mm(p.GetSize().x),h=mm(p.GetSize().y),kat=p.GetOrientationDegrees(),fun=p.GetPinFunction()))
Z=[dict(name=z.GetZoneName(),net=z.GetNetname(),lay=[i for i,l in enumerate(L) if z.IsOnLayer(l)],rule=z.GetIsRuleArea(),nt=z.GetDoNotAllowTracks(),nv=z.GetDoNotAllowVias(),nc=z.GetDoNotAllowZoneFills() if z.GetIsRuleArea() else False,nf=z.GetDoNotAllowFootprints(),poly=pts(z.Outline().Outline(0))) for z in b.Zones()]
e=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(e,False); kraw=pts(e.Outline(0))
FP=[dict(ref=f.GetReference(),fp=f.GetFPIDAsString(),x=round(mm(f.GetPosition().x)-X0,3),y=round(mm(f.GetPosition().y)-Y0,3),kat=f.GetOrientationDegrees(),spod=f.IsFlipped(),val=f.GetValue()) for f in b.GetFootprints()]
xy=lambda q:(round(mm(q.x)-X0,4),round(mm(q.y)-Y0,4))
SEG=[dict(n=t.GetNetname(),l=L.index(t.GetLayer()),a=xy(t.GetStart()),b=xy(t.GetEnd()),w=mm(t.GetWidth())) for t in b.GetTracks() if t.Type()!=pcbnew.PCB_VIA_T]
VIA=[dict(n=t.GetNetname(),p=xy(t.GetPosition()),d=mm(t.GetWidth(pcbnew.F_Cu)),h=mm(t.GetDrillValue())) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
WYP=[]
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().Seq():
        s=pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l)); s.Fracture(); WYP+=[dict(n=z.GetNetname(),l=L.index(l),name=z.GetZoneName(),poly=pts(s.Outline(i))) for i in range(s.OutlineCount())]
json.dump(dict(pady=P,strefy=Z,kraw=kraw,klasy=kl,fp=FP,seg=SEG,via=VIA,wyp=WYP),open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False); print('pól',len(P),'stref',len(Z),'krawędź pkt',len(kraw),'elementów',len(FP))
