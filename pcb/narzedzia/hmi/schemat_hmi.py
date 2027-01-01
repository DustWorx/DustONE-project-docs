#!/usr/bin/env python3
"""Schemat połączeń KiCad płytki HMI z netlisty: arkusz na arkusz, każdy pin z etykietą sieci (jak schemat.py dla ECU, z niego kształt symboli).
Schemat czytelny to HMI-schemat.pdf; ten służy zgodności sieci płytki i schematu. Identyfikatory elementów → uuid.pkl dla buduj_hmi.py."""
from dane_hmi import *
import uuid
sys.path.insert(0,NARZ); import schemat as W_   # wspólny wzór symbolu; dane podmienione na HMI
W_.el,W_.pins,W_.siec,W_.pole=el,pins,siec,lambda r,p:[pole(r,p)]
G,esc,sym_def=W_.G,W_.esc,W_.sym_def; NS=uuid.UUID('7d0f3c1e-0000-4000-8000-0000000000a1'); u=lambda *a: str(uuid.uuid5(NS,'/'.join(map(str,a))))
def main():
    import generuj
    A={m.NR:m for m in generuj.ARKUSZE_HMI}; ark=sorted(A); wsz={}; root=u('root'); inst=[]; UU={}; os.makedirs(PROJ,exist_ok=True)
    for ai,a in enumerate(ark):
        shu=u('sheet',a); refs=sorted((r for r in el if el[r]['arkusz']==a),key=lambda r:(-len(pins[r]),re.sub(r'\d','',r),int(re.sub(r'\D','',r)))); lib={}; cz=[]; x,y,wys=45.72,30.48,0
        for r in refs:
            nz,d,piny,h=sym_def(r); lib[nz]=d; wsz[nz]=d; dl=max((len(s) for *_,s in piny),default=4)+8; sz=2*(max(abs(q[1]) for q in piny)+dl)
            if x+sz/2>400: x=45.72; y+=wys+3*G; wys=0
            cx=round((x+sz/2)/G)*G; gy=round((y+h*G/2)/G)*G; x+=sz+2; wys=max(wys,h*G+4); su=u('sym',r); UU[r]=(shu,su); w=bom.get(r)
            ukryte=lambda n,v: f'  (property "{n}" "{esc(v)}" (at {cx:.2f} {gy:.2f} 0) (effects (font (size 1 1)) hide))\n'
            cz.append(f'(symbol (lib_id "DustONE:{nz}") (at {cx:.2f} {gy:.2f} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {su})\n  (property "Reference" "{r}" (at {cx:.2f} {gy-(h/2+.9)*G:.2f} 0) (effects (font (size 1.27 1.27) bold)))\n'
              f'  (property "Value" "{esc(el[r]["wartosc"])[:60]}" (at {cx:.2f} {gy+(h/2+.75)*G:.2f} 0) (effects (font (size 1 1))))\n'+ukryte('Footprint','DustONE:'+fp(r))+ukryte('Datasheet','')+(ukryte('MPN',w[0])+ukryte('Producent',w[1]) if w else '')
              +''.join(f'  (pin "{q[0]}" (uuid {u("pin",r,q[0])}))\n' for q in piny)+f'  (instances (project "{NAZWA}" (path "/{root}/{shu}" (reference "{r}") (unit 1)))))')
            for q,px,py,lewa,s in piny:
                X,Y=cx+px,gy-py
                if s=='NC': cz.append(f'(no_connect (at {X:.2f} {Y:.2f}) (uuid {u("nc",r,q)}))')
                else: cz.append(f'(global_label "{s}" (shape passive) (at {X:.2f} {Y:.2f} {180 if lewa else 0}) (fields_autoplaced) (effects (font (size 1 1)) (justify {"right" if lewa else "left"})) (uuid {u("gl",r,q)}))')
        plik=f'ark_{a}.kicad_sch'; t=esc(A[a].TYTUL)
        open(f'{PROJ}/{plik}','w',encoding='utf-8',newline='\n').write(f'(kicad_sch (version 20230121) (generator DustONE)\n(uuid {u("file",a)})\n(paper "A2")\n(title_block (title "{a} {t}") (date "2027-01-01") (rev "{A[a].REW}") (company "DustWorx") (comment 1 "Schemat połączeń z netlisty; rysunek, uwagi i źródła wartości: HMI-schemat.pdf"))\n(lib_symbols\n'+'\n'.join(d.replace('{L}','DustONE:') for d in lib.values())+'\n)\n'+'\n'.join(cz)+'\n)\n')
        kx,ky=25.4+(ai%4)*63.5,30.48+(ai//4)*27.94
        inst.append(f'(sheet (at {kx} {ky}) (size 55.88 17.78) (fields_autoplaced) (stroke (width 0.15) (type solid)) (fill (color 0 0 0 0.0)) (uuid {shu})\n (property "Sheetname" "{a} {t[:42]}" (at {kx} {ky-.7} 0) (effects (font (size 1.1 1.1)) (justify left bottom)))\n (property "Sheetfile" "{plik}" (at {kx} {ky+18.4} 0) (effects (font (size 1 1)) (justify left top)))\n (instances (project "{NAZWA}" (path "/{root}" (page "{ai+2}")))))')
    open(f'{PROJ}/{NAZWA}.kicad_sch','w',encoding='utf-8',newline='\n').write(f'(kicad_sch (version 20230121) (generator DustONE)\n(uuid {root})\n(paper "A3")\n(title_block (title "HMI Dust ONE — schemat połączeń") (date "2027-01-01") (rev "A") (company "DustWorx"))\n(lib_symbols)\n'+'\n'.join(inst)+'\n(sheet_instances (path "/" (page "1")))\n)\n')
    open(f'{PROJ}/DustONE.kicad_sym','w',encoding='utf-8',newline='\n').write('(kicad_symbol_lib (version 20220914) (generator DustONE)\n'+'\n'.join(d.replace('{L}','') for d in wsz.values())+'\n)\n')
    for n,k,e in (('sym','kicad_sym','symbole'),('fp','pretty','footprinty')): open(f'{PROJ}/{n}-lib-table','w',encoding='utf-8',newline='\n').write(f'({n}_lib_table\n  (version 7)\n  (lib (name "DustONE")(type "KiCad")(uri "${{KIPRJMOD}}/DustONE.{k}")(options "")(descr "Dust ONE — {e} HMI"))\n)\n')
    pickle.dump(UU,open(TMP+'/uuid.pkl','wb')); print(len(UU),'symboli',len(ark),'arkuszy')
if __name__=='__main__':
    for p in (S,S+'/hmi',S+'/lib',S+'/dane'): sys.path.insert(0,p)
    main()
