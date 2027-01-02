#!/usr/bin/env python3
"""Modele 3D obudów, których nie ma w bibliotece KiCad: proste bryły STEP według wymiarów z rysunków producentów (do wysokości i obudowy, nie do detali).
  modele3d.py             tworzy pliki DustONE-ECU/3d/*.step
  modele3d.py --wysokosci tabela wysokości elementów płytki (czyta modele wpisane w plik płytki; PLYTA=HMI = płytka HMI)
Uruchamiać w Pythonie FreeCAD (moduł Part). Układ modelu jak w KiCad: x w prawo, y w górę (przeciwnie niż y footprintu), z = 0 na powierzchni płytki."""
from sciezki import *
import FreeCAD, Part, re, sys, glob, math
V=FreeCAD.Vector; OUT=PROJ+'/3d'
CZARNY,SZARY,METAL,ZLOTO,NIEB,BIALY=(.10,.10,.11),(.30,.30,.32),(.60,.60,.62),(.85,.68,.25),(.12,.25,.55),(.62,.60,.52)
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def walec(x,y,d,z0,z1): return Part.makeCylinder(d/2,z1-z0,V(x,y,z0))
def prostokat_r(w,h,r,cz,y0,y1):
    """bryła o przekroju zaokrąglonego prostokąta w × h (w płaszczyźnie x–z, środek na wysokości cz), od y0 do y1"""
    b=Part.makeBox(w,y1-y0,h,V(-w/2,y0,cz-h/2)); return b.makeFillet(min(r,min(w,h)/2-.01),[e for e in b.Edges if abs(e.Vertexes[0].X-e.Vertexes[1].X)<1e-6 and abs(e.Vertexes[0].Z-e.Vertexes[1].Z)<1e-6])
def wielokat(pts,osx,a,b):
    """pts w płaszczyźnie prostopadłej do osi: 'x' → (y,z), 'y' → (x,z)"""
    P=[V(a,p,q) if osx=='x' else V(p,a,q) for p,q in pts]; return Part.Face(Part.makePolygon(P+P[:1])).extrude(V(b-a,0,0) if osx=='x' else V(0,b-a,0))
def nozka(x0,x1,yk,yt,z,gr=.2):
    """wyprowadzenie w kształcie Z wzdłuż +y: od korpusu (yk, wysokość z) do stopki kończącej się w yt"""
    s=yk+(yt-yk)*.35; return wielokat([(yk-.1,z),(yk-.1,z+gr),(s+gr,z+gr),(s+gr,gr),(yt,gr),(yt,0),(s,0),(s,z)],'x',x0,x1)
def obrot(b,kat): c=b.copy(); c.rotate(V(0,0,0),V(0,0,1),kat); return c
def uklad(n,raster,szer,korp,konc,z,bok):
    """n nóżek na każdym z dwóch boków; bok 'y' — nóżki w stronę ±y, 'x' — w stronę ±x"""
    o=[]
    for i in range(n):
        x=(i-(n-1)/2)*raster; a=nozka(x-szer/2,x+szer/2,korp,konc,z)
        for k in ((0,180) if bok=='y' else (90,270)): o.append(obrot(a,k))
    return o

def modele():
    M={}
    # J8101 — rysunek TE 776163 rev. K1: kołnierz 76,9 × 32,1; osłona 59,4 × 23,4; 19,3 przed i 18,6 za płaszczyzną uszczelki; końce styków 3,0–4,0 pod powierzchnią płytki
    # wysokości względem płytki odczytane ze skali przekroju A-A: dół osłony = powierzchnia płytki, kołnierz od −4,3 do +27,8 mm
    y=lambda v:-v   # y footprintu → y modelu
    kol=prostokat_r(76.9,32.1,5.0,11.75,y(12.55),y(9.8)); osl=prostokat_r(59.4,23.4,6.0,11.7,y(31.85),y(12.4)).cut(prostokat_r(55.4,19.4,4.5,11.7,y(32),y(13.5)))
    tyl=wielokat([(y(9.9),0.3),(y(9.9),18.8),(y(5.0),18.8),(y(-4.6),14.6),(y(-6.05),12.0),(y(-6.05),5.6),(y(3.2),5.6),(y(3.2),.3)],'x',-27,27)
    boki=[box(s*27 if s>0 else -30.8,30.8 if s>0 else -27,y(9.9),y(-1.2),0,8) for s in (1,-1)]; tuleje=[]
    for x,zz in ((-31.7,22.7),(31.7,22.7),(-33.2,4.6),(33.2,4.6)): tuleje.append(Part.makeCylinder(3.0,6.7,V(x,y(9.9),zz),V(0,1,0)))
    kol_=[walec(s*28.5,y(.5),2.6,-3,0) for s in (1,-1)]; zab=[box(-4.8,-3.0,y(31.8),y(12.5),23,25.4),box(3.0,4.8,y(31.8),y(12.5),23,25.4)]
    pin=[]
    for rz,n,x0,zz in ((-4,12,-22,15.7),(0,11,-20,11.7),(4,12,-22,7.7)):
        for i in range(n): x=x0+4*i; pin+=[box(x-.6,x+.6,y(rz+.6),y(rz-.6),-3.5,zz),box(x-.6,x+.6,y(20.3),y(13.4),zz-.6,zz+.6)]
    M['TE_AMPSEAL_1-776163-1_35_Horizontal']=[(CZARNY,[kol,osl,tyl]+boki+tuleje+kol_+zab),(ZLOTO,pin)]
    # J3101 — katalog Molex 987650-2181, seria 19427 dwurzędowa kątowa bez kołnierza PCB: oś 17,07 nad płytką, 46,99 szerokości, 39,66 głębokości, końce styków 3,30; wysokość kołnierza (30,1) odczytana ze skali rysunku
    cz=17.07; h=15.05; kol=wielokat([(-16.3,cz+h),(16.3,cz+h),(23.5,cz+3),(23.5,cz-3),(16.3,cz-h),(-16.3,cz-h),(-23.5,cz-3),(-23.5,cz+3)],'y',y(10.1),y(6.8))
    osl=prostokat_r(18,20.2,3.5,16.3,y(31.76),y(10)).cut(prostokat_r(16.1,18.2,3,16.3,y(32),y(11.5))); klucz=box(-1.5,1.5,y(31),y(10),26.3,28.0); obw=prostokat_r(22,23.4,4.8,cz,y(12.0),y(10))
    for x in (-19.05,19.05): kol=kol.cut(Part.makeCylinder(1.95,8,V(x,y(11),cz),V(0,1,0)))
    tyl=[box(-10.5,10.5,y(6.9),y(-7.88),12.8,21.6),box(-10.5,10.5,y(6.9),y(-4.6),.6,12.8)]+[box(min(s*17,s*23.5),max(s*17,s*23.5),y(6.9),y(-3.5),0,20) for s in (1,-1)]
    pin=[]
    for x in (-2.92,2.92):
        for rz,zz in ((-2.925,20.0),(2.925,14.1)): pin+=[box(x-.4,x+.4,y(rz+.4),y(rz-.4),-3.3,.7),box(x-.4,x+.4,y(26),y(11.4),zz-.4,zz+.4)]
    M['Molex_MX150L_19427-0032_2x2_Horizontal']=[(CZARNY,[kol,osl,klucz,obw]+tyl+[walec(s*20.62,0,4.6,-2.4,.1) for s in (1,-1)]),(METAL,pin)]
    # J6201 — rysunek GCT USB4720 (26.10.2023): uszczelka 9,54 × 3,75; korpus 3,26, z tego 1,13 pod powierzchnią płytki; oś 0,35 nad płytką
    f=lambda s:y(7.25-s); usz=prostokat_r(9.54,3.75,1.85,.35,f(.8),f(2.15)); kor=prostokat_r(8.9,3.26,1.6,.5,f(2.1),f(6.5)); otw=prostokat_r(8.34,2.56,1.27,.35,f(.7),f(5.9))
    nogi=[]
    for s in (1,-1):
        for yy in (.3,4.3): a=sorted((s*4.3,s*5.8)); nogi+=[box(a[0],a[1],y(yy)-.65,y(yy)+.65,.15,.45),box(min(s*5.5,s*5.8),max(s*5.5,s*5.8),y(yy)-.6,y(yy)+.6,-.75,.3)]
    M['GCT_USB4720-03-A']=[(METAL,[kor.cut(otw)]+nogi),(CZARNY,[usz.cut(otw),box(-3.35,3.35,f(0),f(6.2),0,.7)]),(ZLOTO,[box(x-.13,x+.13,y(.35),y(-.35),0,.15) for x in (-1.75,-1.25,-.75,-.25,.25,.75,1.25,1.75)]+[box(x-.3,x+.3,y(.35),y(-.35),0,.15) for x in (-3.28,-2.43,2.43,3.28)])]
    # C3101, C3102 — KEMET F862DU125K310ZLH0J: 26,0 × 13 × 22, raster 22,5 (model i obrys zostają 26,5 mm, z dawnego R76 — zapas 0,25 mm z każdej strony)
    M['C_Film_L26.5mm_W13.0mm_P22.50mm']=[(NIEB,[box(-13.25,13.25,-6.5,6.5,0,22)]),(METAL,[walec(x,0,.8,-3,.1) for x in (-11.25,11.25)])]
    # L1201 — TDK SPM7054VC-D: 7,5 × 7,0 × 5,4
    M['TDK_SPM7054VC']=[(SZARY,[box(-3.5,3.5,-3.5,3.5,.05,5.4)]),(METAL,[box(-3.75,-1.8,-1.5,1.5,0,.3),box(1.8,3.75,-1.5,1.5,0,.3)])]
    # R3501 — Vishay WSR3 (karta 30197): 11,56 × 6,98 × 2,41
    M['Vishay_WSR3']=[(CZARNY,[box(-5.3,5.3,-3.49,3.49,.1,2.41)]),(METAL,[box(-5.78,-3.24,-2.5,2.5,0,.3),box(3.24,5.78,-2.5,2.5,0,.3),box(-5.78,-5.3,-2.5,2.5,0,1.6),box(5.3,5.78,-2.5,2.5,0,1.6)])]
    # BT1301 — Renata SMTU2032-LF: A 32,0; B 28,5; C 20,0; D 16,1; E 5,4; w środku ogniwo CR2032 (20 × 3,2)
    pod=walec(0,0,20,0,1.5).common(box(-11,11,-8.05,8.05,0,2)); st=[box(s*9.2 if s>0 else -14.25,14.25 if s>0 else -9.2,-3.5,3.5,0,5.4) for s in (1,-1)]; og=walec(0,0,20,1.6,4.8)
    ram=walec(0,0,22.4,0,4.6).cut(walec(0,0,20.4,-1,6)).common(box(-11.2,11.2,-8.05,8.05,0,5).cut(box(-7,7,-9,9,-1,6)))
    M['BatteryHolder_Renata_SMTU2032-LF']=[(BIALY,[pod,ram]+[q.cut(walec(0,0,20.2,1.5,6)) for q in st]),(METAL,[og]+[box(s*13 if s>0 else -16,16 if s>0 else -13,-1.75,1.75,0,.15) for s in (1,-1)])]
    # F1101, F5401 — Bourns MF-SM050: A do 7,98; B do 3,18; C do 5,44; wyprowadzenia 2,3
    M['Fuse_Bourns_MF-SM050']=[(METAL,[box(-3.7,3.7,-2.72,2.72,2.6,3.18),box(-1.9,3.7,-2.72,2.72,1.1,1.65),box(-3.7,-3.05,-1.15,1.15,0,2.7),box(3.05,3.7,-1.15,1.15,0,1.3)]),(CZARNY,[box(-1.9,3.65,-2.72,2.72,1.65,2.6)])]
    # U5101…U5104 — Infineon PG-TSDSO-14-22: korpus 3,9 × 4,9, całość 6,0, wysokość do 1,15
    M['Infineon_PG-TSDSO-14-22']=[(CZARNY,[box(-1.95,1.95,-2.45,2.45,.05,1.15).cut(walec(-1.3,1.7,.7,1.08,2))]),(METAL,uklad(7,.65,.25,1.95,3.0,.45,'x'))]
    # U5501 — Infineon PG-DSO-20-88: korpus 6,4 × 7,5, boczne wypusty radiatora 7,8, całość 10,3, wysokość do 2,6
    M['Infineon_PG-DSO-20-88']=[(CZARNY,[box(-3.2,3.2,-3.75,3.75,.15,2.6).cut(walec(-2.2,-2.8,.8,2.5,3))]),(METAL,[box(-3.9,3.9,-.8,.8,0,.8),box(-2.65,2.65,-2.2,2.2,0,.2)]+uklad(10,.5,.25,3.75,5.15,.7,'y'))]
    # U7103 — Infineon PG-DFN-8-1 (KP464): korpus 4,5 × 4,3, z nóżkami 5,1, wysokość 1,75 ± 0,1
    M['Infineon_PG-DFN-8-1']=[(CZARNY,[box(-2.15,2.15,-2.13,2.13,.05,1.65),box(-1.97,1.97,-1.97,1.97,1.6,1.85).cut(walec(-.65,.65,.4,1.6,2)).cut(walec(.65,.65,.4,1.6,2)).cut(walec(-.65,-.65,.4,1.6,2)).cut(walec(.65,-.65,.4,1.6,2)).cut(walec(0,0,.4,1.6,2))]),(METAL,[box(-1.2+.8*i-.15,-1.2+.8*i+.15,s*1.55 if s>0 else -2.55,2.55 if s>0 else -1.55,0,.25) for i in range(4) for s in (1,-1)])]
    # U6202 — TI DP0028A: korpus 7,5 × 10,3, całość 10,3, wysokość do 2,65
    M['TI_DP0028A']=[(CZARNY,[box(-3.75,3.75,-5.15,5.15,.15,2.65).cut(walec(-2.9,4.3,.9,2.55,3))]),(METAL,uklad(14,.65,.3,3.75,5.15,1.1,'x'))]
    return M

def zapisz_step(plik,czesci):
    """STEP AP214 z kolorem każdej bryły: FreeCAD bez okna zapisuje bez kolorów, więc styl dopisujemy do pliku"""
    kol,br=[],[]
    for k,L in czesci:
        for b in L:
            for s in (b.Solids or [b]): br.append(s); kol.append(k)
    Part.makeCompound(br).exportStep(plik); t=open(plik,encoding='latin-1').read(); t=re.sub(r"FILE_NAME\(.*?\);",f"FILE_NAME('{os.path.basename(plik)}','2026-12-23T00:00:00',('DustWorx'),('DustWorx'),'modele3d.py','FreeCAD','');",t,flags=re.S)
    id_=[int(x) for x in re.findall(r'#(\d+) = MANIFOLD_SOLID_BREP',t)]; assert len(id_)==len(br),(plik,len(id_),len(br)); kon=re.search(r'#(\d+) = \( GEOMETRIC_REPRESENTATION_CONTEXT',t)[1]
    n=max(int(x) for x in re.findall(r'^#(\d+) =',t,flags=re.M))+1; o,st,mapa=[],[],{}
    for k in dict.fromkeys(kol):
        o+=[f"#{n} = COLOUR_RGB('',{k[0]:.3f},{k[1]:.3f},{k[2]:.3f});",f"#{n+1} = FILL_AREA_STYLE_COLOUR('',#{n});",f"#{n+2} = FILL_AREA_STYLE('',(#{n+1}));",f"#{n+3} = SURFACE_STYLE_FILL_AREA(#{n+2});",f"#{n+4} = SURFACE_SIDE_STYLE('',(#{n+3}));",f"#{n+5} = SURFACE_STYLE_USAGE(.BOTH.,#{n+4});",f"#{n+6} = PRESENTATION_STYLE_ASSIGNMENT((#{n+5}));"]; mapa[k]=n+6; n+=7
    for i,k in zip(id_,kol): o.append(f"#{n} = STYLED_ITEM('color',(#{mapa[k]}),#{i});"); st.append(f'#{n}'); n+=1
    o.append(f"#{n} = MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(st)}),#{kon});"); i=t.rindex('ENDSEC;'); open(plik,'w',encoding='latin-1',newline='\n').write(t[:i]+'\n'.join(o)+'\n'+t[i:])

def wysokosci():
    t=open(PLIK+'.kicad_pcb',encoding='utf-8').read(); kat=[d for d in (os.environ.get('KICAD_3D',''),*sorted(glob.glob('C:/Program Files/KiCad/*/share/kicad/3dmodels'),reverse=True),'/usr/share/kicad/3dmodels') if os.path.isdir(d)][0]; W={}; Z={}
    for b in re.split(r'^  \(footprint ',t,flags=re.M)[1:]:
        r=re.search(r'fp_text reference "([^"]+)"',b)[1]; s='spód' if '(layer "B.Cu")' in b.split('\n')[0] else 'góra'
        for m in re.finditer(r'\(model "([^"]+)"( hide)?\s*\(offset \(xyz (\S+) (\S+) (\S+?)\)\)\s*\(scale \(xyz (\S+) (\S+) (\S+?)\)\)',b):
            p=re.sub(r'\$\{KICAD\d*_3DMODEL_DIR\}',lambda _:kat,m[1]).replace('${KIPRJMOD}',PROJ); p=os.path.splitext(p)[0]+'.step'
            if not os.path.exists(p): print('BRAK MODELU',r,m[1]); continue
            if p not in Z: q=Part.read(p).BoundBox; Z[p]=(q.ZMin,q.ZMax)
            W.setdefault((s,round(Z[p][1]*float(m[8])+float(m[5]),2),round(Z[p][0]*float(m[8])+float(m[5]),2),b.split('"')[1].split(':')[1]),[]).append(r)
    for (s,g,d,n),r in sorted(W.items(),key=lambda k:(k[0][0],-k[0][1])): print(f'{s} {g:6.2f} mm  (najniżej {d:5.2f})  {n}: {", ".join(sorted(r)[:12])}{f" … razem {len(r)}" if len(r)>12 else ""}')
if __name__=='__main__':
    if '--wysokosci' in sys.argv: wysokosci()
    else:
        os.makedirs(OUT,exist_ok=True)
        for n,c in modele().items():
            zapisz_step(f'{OUT}/{n}.step',c); b=Part.read(f'{OUT}/{n}.step').BoundBox; print(f'{n}: x {b.XMin:.2f}…{b.XMax:.2f}, y {b.YMin:.2f}…{b.YMax:.2f}, z {b.ZMin:.2f}…{b.ZMax:.2f}, {os.path.getsize(f"{OUT}/{n}.step")//1024} kB')
