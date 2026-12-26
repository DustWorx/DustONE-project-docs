#!/usr/bin/env python3
"""Schemat połączeń KiCad (7+) z netlisty projektu: arkusz na arkusz, symbol = element, każdy pin z etykietą globalną sieci.
Schemat czytelny (rysunek, uwagi, źródła wartości) to nadal ECU-schemat.pdf; ten służy zgodności sieci płytki i schematu."""
from sciezki import *
import uuid, os, sys
from przypisanie import *
sys.path[:0]=[REPO+'/schemat',REPO+'/schemat/ecu',REPO+'/schemat/lib',REPO+'/schemat/dane']
D=PROJ; NS=uuid.UUID('7d0f3c1e-0000-4000-8000-00000000ecu0'.replace('ecu0','ec00'))
u=lambda *a: str(uuid.uuid5(NS,'/'.join(map(str,a))))
import csv
A={}
for w in csv.DictReader(open(REPO+'/schemat/wynik/ECU-BOM.csv',encoding='utf-8-sig'),delimiter=';'):
    for o in re.split(r'[ ,]+',w['Oznaczenia'].strip()):
        if o not in DBOM.WARTOSC_WARIANTU or DBOM.WARTOSC_WARIANTU[o]['A']==w['Numer producenta']: A[o]=w
esc=lambda s: re.sub(r'\s+',' ',str(s)).replace('\\','\\\\').replace('"',"'")
G=2.54
def sym_def(r):
    """(nazwa, tekst definicji, lista pinów: (nr pola, x, y, strona, sieć))"""
    pp=[(q,p,siec[(r,p)]) for p in pins[r] for q in pole(r,p)]
    key=lambda t:(re.sub(r'\d','',t[0]),int(re.sub(r'\D','',t[0]) or 0)); pp.sort(key=key)
    typ={'R':'R','C':'C','L':'L','F':'F'}.get(r[0]) if len(pp)==2 else None
    if r.startswith(('RT','FB')): typ=r[:2]
    if typ: nazwa=typ
    else: nazwa=r
    n=len(pp); pol=(n+1)//2 if n>2 else 1; szer=G*(2 if typ or n==2 else 6 if n<=16 else 8); h=max(pol,n-pol)
    y0=(h-1)/2*G; y0=round(y0/G)*G
    t=[f'(symbol "{{L}}{nazwa}" (pin_names (offset 0.5){" hide" if typ else ""}) (in_bom yes) (on_board yes)',
       f'  (property "Reference" "{re.match("[A-Z]+",r).group()}" (at 0 {y0+G:.2f} 0) (effects (font (size 1.27 1.27))))',
       f'  (property "Value" "{nazwa}" (at 0 {-(h*G-y0):.2f} 0) (effects (font (size 1.0 1.0))))',
       '  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))','  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
       f'  (symbol "{nazwa}_0_1" (rectangle (start {-szer:.2f} {y0+G*.6:.3f}) (end {szer:.2f} {-(h-1)*G+y0-G*.6:.3f}) (stroke (width 0.2) (type default)) (fill (type background))))',
       f'  (symbol "{nazwa}_1_1"']
    piny=[]
    for i,(q,p,s) in enumerate(pp):
        lewa=i<pol; k=i if lewa else i-pol; x=-(szer+G) if lewa else szer+G; y=y0-k*G
        nm='~' if typ else esc(p if p!=q else (s if r[0] in 'UJ' else p))
        t.append(f'    (pin {"no_connect" if s=="NC" else "passive"} line (at {x:.2f} {y:.2f} {0 if lewa else 180}) (length {G}) (name "{nm}" (effects (font (size 0.9 0.9)))) (number "{q}" (effects (font (size 0.9 0.9)))))')
        piny.append((q,x,y,lewa,s))
    t.append('  )\n)'); return nazwa,'\n'.join(t),piny,h
def main():
    import generuj
    tyt={m.NR:m.TYTUL for m in generuj.ARKUSZE}
    wszystkie={}; root=u('root'); arkusze=sorted(tyt,key=lambda a:tuple(map(int,a.split('.')))); inst=[]; UU={}
    for ai,a in enumerate(arkusze):
        shu=u('sheet',a); refs=sorted((r for r in el if el[r]['arkusz']==a),key=lambda r:(-len(pins[r]),re.sub(r'\d','',r),int(re.sub(r'\D','',r))))
        lib={}; cz=[]; x,y,wys=45.72,30.48,0
        for r in refs:
            nz,d,piny,h=sym_def(r); lib[nz]=d; wszystkie[nz]=d; dl=max((len(s) for *_,s in piny),default=4)*1.0+8; sz=2*(max(abs(q[1]) for q in piny)+dl)
            if x+sz/2>400: x=45.72; y+=wys+3*G; wys=0
            cx=round((x+sz/2)/G)*G; gy=round((y+h*G/2)/G)*G; x+=sz+2; wys=max(wys,h*G+4)
            su=u('sym',r); UU[r]=(shu,su); w=A.get(r); dnp='A' not in warianty(r); wa=opis_wariantu(r)
            cz.append(f'(symbol (lib_id "DustONE:{nz}") (at {cx:.2f} {gy:.2f} 0) (unit 1) (in_bom yes) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid {su})\n'
              f'  (property "Reference" "{r}" (at {cx:.2f} {gy-(h/2+.9)*G:.2f} 0) (effects (font (size 1.27 1.27) bold)))\n  (property "Value" "{esc(el[r]["wartosc"])[:60]}" (at {cx:.2f} {gy+(h/2+.75)*G:.2f} 0) (effects (font (size 1 1))))\n'
              f'  (property "Footprint" "DustONE:{fp(r)}" (at {cx:.2f} {gy:.2f} 0) (effects (font (size 1 1)) hide))\n  (property "Datasheet" "" (at {cx:.2f} {gy:.2f} 0) (effects (font (size 1 1)) hide))\n'
              +(f'  (property "MPN" "{esc(w["Numer producenta"])}" (at {cx:.2f} {gy:.2f} 0) (effects (font (size 1 1)) hide))\n  (property "Producent" "{esc(w["Producent"])}" (at {cx:.2f} {gy:.2f} 0) (effects (font (size 1 1)) hide))\n' if w else '')
              +f'  (property "Warianty" "{wa}" (at {cx:.2f} {gy+(h/2+.75)*G+1.5:.2f} 0) (effects (font (size 0.9 0.9) italic){" hide" if wa=="A B C" else ""}))\n'
              +''.join(f'  (pin "{q[0]}" (uuid {u("pin",r,q[0])}))\n' for q in piny)+f'  (instances (project "DustONE-ECU" (path "/{root}/{shu}" (reference "{r}") (unit 1)))))')
            for q,px,py,lewa,s in piny:
                X,Y=cx+px,gy-py
                if s=='NC': cz.append(f'(no_connect (at {X:.2f} {Y:.2f}) (uuid {u("nc",r,q)}))')
                else: cz.append(f'(global_label "{s}" (shape passive) (at {X:.2f} {Y:.2f} {180 if lewa else 0}) (fields_autoplaced) (effects (font (size 1 1)) (justify {"right" if lewa else "left"})) (uuid {u("gl",r,q)}))')
        plik=f'ark_{a.replace(".","_")}.kicad_sch'
        open(f'{D}/{plik}','w',encoding='utf-8',newline='\n').write(f'(kicad_sch (version 20230121) (generator DustONE)\n(uuid {u("file",a)})\n(paper "A2")\n(title_block (title "{a} {esc(tyt[a])}") (date "2026-12-23") (rev "{next(m.REW for m in generuj.ARKUSZE if m.NR==a)}") (company "DustWorx") (comment 1 "Schemat połączeń z netlisty; rysunek, uwagi i źródła wartości: ECU-schemat.pdf"))\n(lib_symbols\n'+'\n'.join(d.replace('{L}','DustONE:') for d in lib.values())+'\n)\n'+'\n'.join(cz)+'\n)\n')
        kx,ky=25.4+(ai%4)*63.5,30.48+(ai//4)*27.94
        inst.append(f'(sheet (at {kx} {ky}) (size 55.88 17.78) (fields_autoplaced) (stroke (width 0.15) (type solid)) (fill (color 0 0 0 0.0)) (uuid {shu})\n (property "Sheetname" "{a} {esc(tyt[a])[:42]}" (at {kx} {ky-.7} 0) (effects (font (size 1.1 1.1)) (justify left bottom)))\n (property "Sheetfile" "{plik}" (at {kx} {ky+18.4} 0) (effects (font (size 1 1)) (justify left top)))\n (instances (project "DustONE-ECU" (path "/{root}" (page "{ai+2}")))))')
    open(f'{D}/DustONE-ECU.kicad_sch','w',encoding='utf-8',newline='\n').write(f'(kicad_sch (version 20230121) (generator DustONE)\n(uuid {root})\n(paper "A3")\n(title_block (title "ECU Dust ONE — schemat połączeń") (date "2026-12-23") (rev "A") (company "DustWorx"))\n(lib_symbols)\n'+'\n'.join(inst)+f'\n(sheet_instances (path "/" (page "1")))\n)\n')
    open(f'{D}/DustONE.kicad_sym','w',encoding='utf-8',newline='\n').write('(kicad_symbol_lib (version 20220914) (generator DustONE)\n'+'\n'.join(d.replace('{L}','') for d in wszystkie.values())+'\n)\n')
    open(f'{D}/sym-lib-table','w',encoding='utf-8',newline='\n').write('(sym_lib_table\n  (version 7)\n  (lib (name "DustONE")(type "KiCad")(uri "${KIPRJMOD}/DustONE.kicad_sym")(options "")(descr "Dust ONE — symbole ECU"))\n)\n')
    pickle.dump(UU,open(TMP+'/uuid.pkl','wb')); print(len(UU),'symboli',len(arkusze),'arkuszy')
if __name__=='__main__': main()
