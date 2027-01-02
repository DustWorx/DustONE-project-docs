#!/usr/bin/env python3
"""Modele 3D części HMI, których nie ma w bibliotece KiCad: proste bryły STEP według wymiarów z rysunków producentów (obudowa i wysokość, bez detali) → pcb/DustONE-HMI/3d/.
Funkcje i zapis z ../modele3d.py. Uruchamiać w Pythonie FreeCAD: modele3d_hmi.py tworzy pliki, PLYTA=HMI ../modele3d.py --wysokosci podaje wysokości elementów płytki.
Modele wpisuje w footprinty biblioteka_hmi.py (tabela MODELE)."""
import os,sys,math,shutil
os.environ['PLYTA']='HMI'; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from modele3d import *
def graniasto(n,r,z0,z1,kat=0): return Part.Face(Part.makePolygon([V(r*math.cos(math.radians(kat+360*k/n)),r*math.sin(math.radians(kat+360*k/n)),z0) for k in range(n+1)])).extrude(V(0,0,z1-z0))
def modele_hmi():
    M={}
    # J801 — Amphenol LTW M12A-08PMMP-SF8002 rew. J: kołnierz sześciokątny 18 mm (20,6 po rogach) 3–5 mm nad płytką, gwint M16 × 1,5 ścięty do 13,6, koniec 23 mm od spodu kołnierza, styki 2,5 mm pod płytkę
    gwint=walec(0,0,16,5,26).common(box(-6.8,6.8,-9,9,5,26)).cut(walec(0,0,10.6,16,27)); K={1:12,2:78,3:127,4:176,5:225,6:274,7:323}
    st=[(2.75*math.cos(math.radians(a)),2.75*math.sin(math.radians(a))) for a in K.values()]+[(0,0)]
    M['Amphenol_M12A-08PMMP-SF8002']=[(METAL,[graniasto(6,10.3,3,5,90),gwint]),(CZARNY,[walec(0,0,10.5,1.0,3.1)]),(ZLOTO,[walec(x,y,.8,-2.5,1.1) for x,y in st]+[walec(x,y,.8,16,23.5) for x,y in st])]
    # J401 — Hirose FH28K-50S-0.5SH, EDC-380099-00-00 rew. 3: 29,9 x 6,5, wysokość 2,55; taśma wchodzi od −y (model)
    M['Hirose_FH28K-50S-0.5SH']=[(BIALY,[box(-14.95,14.95,-5.0,-.55,.05,2.55).cut(box(-12.9,12.9,-5.1,-2.0,.45,1.0))]),(CZARNY,[box(-14.2,14.2,-7.05,-5.0,1.2,2.5)]),(METAL,[box(-12.25+.5*i-.1,-12.25+.5*i+.1,-.6,.45,0,.15) for i in range(50)]+[box(s*14.4-.6,s*14.4+.6,-6.5,-4.8,0,.3) for s in (1,-1)])]
    # L501 — Bourns SRF0703HA: 7,6 x 7,6, wysokość 3,4 ± 0,2
    M['L_Bourns_SRF0703HA']=[(SZARY,[box(-3.8,3.8,-3.8,3.8,.3,3.6).common(graniasto(8,4.55,0,4,22.5)).cut(walec(0,0,5.6,3.4,4))]),(CZARNY,[walec(0,0,5.4,3.3,3.55)]),(METAL,[box(x-.5,x+.5,y-.9,y+.9,0,.32) for x in (-.9,.9) for y in (-2.9,2.9)])]
    # L101 — Bourns SRP4020TA: 4,45 x 4,06 (z odchyłką 4,7 x 4,31), wysokość 2,0
    M['L_Bourns_SRP4020TA']=[(SZARY,[box(-2.15,2.15,-2.05,2.05,.1,2.0)]),(METAL,[box(-2.3,-1.2,-1.0,1.0,0,.12),box(1.2,2.3,-1.0,1.0,0,.12)])]
    # U701 — Vishay VEML6031X00, 80007 rew. 1.4: 2,67 x 2,45, wysokość 0,6, okienko w środku
    M['Vishay_VEML6031X00']=[(CZARNY,[box(-1.3,1.3,-1.2,1.2,0,.6).cut(walec(0,0,.9,.5,1))]),(ZLOTO,[walec(0,0,.9,.48,.52)])]
    # U901 — TI DGN0008G: korpus 3,1 x 3,1 najwięcej, z nóżkami 5,05, wysokość do 1,1
    M['TI_DGN0008G_HVSSOP-8']=[(CZARNY,[box(-1.5,1.5,-1.5,1.5,.08,1.1).cut(walec(-.95,.95,.5,1.02,2))]),(METAL,[box(-.92,.92,-1.07,1.07,0,.1)]+uklad(4,.65,.3,1.5,2.5,.45,'x'))]
    return M
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); shutil.copyfile(REPO+'/pcb/DustONE-ECU/3d/Infineon_PG-TSDSO-14-22.step',OUT+'/Infineon_PG-TSDSO-14-22.step')
    for n,c in modele_hmi().items():
        zapisz_step(f'{OUT}/{n}.step',c); b=Part.read(f'{OUT}/{n}.step').BoundBox; print(f'{n}: x {b.XMin:.2f}…{b.XMax:.2f}, y {b.YMin:.2f}…{b.YMax:.2f}, z {b.ZMin:.2f}…{b.ZMax:.2f}, {os.path.getsize(f"{OUT}/{n}.step")//1024} kB')
