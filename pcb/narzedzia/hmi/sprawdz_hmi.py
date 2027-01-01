#!/usr/bin/env python3
"""Kontrola płytki HMI. Python z KiCad. Netlista repozytorium = schemat KiCad = płytka; położenie każdego pola = program rozmieszczający; obrysy, wysokości (ekran, tylna ściana, taśma, kołnierz M12, śruby);
odległości kondensatorów od pinów; DRC (--drc). Błąd = kod 1."""
import sys, math, json, subprocess, shutil, collections
from uklad_hmi import *
import pcbnew
D=f'{PROJ}/{NAZWA}'; P={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(TU+'/uklad_hmi.txt') if l.strip()}; zle=[]
def wynik(ok,t): print('  ok  ' if ok else ' BŁĄD ',t); zle.append(t) if not ok else None
def obrys(r,strona='F'):
    F,B,_=geom(fp(r)); q=(F if strona=='F' else B) if P[r][3]=='F' else (F if strona=='B' else B); return prost(q[0],*P[r]) if q else None
zach=lambda a,b: min(a[2],b[2])-max(a[0],b[0])>1e-6 and min(a[3],b[3])-max(a[1],b[1])>1e-6
def main():
    wz={(r,pole(r,p)):s for (r,p),s in siec.items() if s!='NC'}; CLI=shutil.which('kicad-cli',path=os.path.dirname(sys.executable)) or 'kicad-cli'; drc=None
    q1=subprocess.Popen([CLI,'sch','export','netlist','--format','kicadsexpr','-o',TMP+'/n.net',D+'.kicad_sch'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if '--drc' in sys.argv: drc=subprocess.Popen([CLI,'pcb','drc','--format','json','--severity-all','-o',TMP+'/drc.json',D+'.kicad_pcb'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    b=pcbnew.LoadBoard(D+'.kicad_pcb'); p={}; prz=0; bez=[]
    for f in b.GetFootprints():
        r=f.GetReference()
        if r not in el: continue
        g=collections.defaultdict(list); [g[n].append(tr(x,y,*P[r])) for n,x,y,*_ in geom(fp(r))[2]]; wynik(f.IsFlipped()==(P[r][3]=='B'),f'{r} na złej stronie') if f.IsFlipped()!=(P[r][3]=='B') else None
        for q in f.Pads():
            n=q.GetNumber()
            if not n: continue
            if q.GetNetname(): p[(r,n)]=q.GetNetname()
            elif (r,n) not in {(a,pole(a,c)) for (a,c) in siec}: bez.append((r,n))
            c=q.GetPosition(); d=min(math.hypot(c.x/1e6-X0-x,c.y/1e6-Y0-y) for x,y in g[n]); prz=max(prz,d)
    wynik(prz<.01,f'położenie pól w pliku KiCad = program rozmieszczający (największa różnica {prz:.3f} mm)'); wynik(set(el)=={f.GetReference() for f in b.GetFootprints()}-{'H1','H2','H3','LOGO1'},f'na płytce wszystkie {len(el)} elementów z arkuszy')
    wynik(not bez,f'każde pole ma pin na arkuszu: {bez[:8]}'); q1.wait(); t=open(TMP+'/n.net',encoding='utf-8').read(); k={}
    for m in re.finditer(r'\(net\s+\(code "\d+"\)\s+\(name "([^"]+)"\)(.*?)(?=\(net\s+\(code|\Z)',t,re.S):
        for a in re.finditer(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',m[2]):
            if not m[1].startswith('unconnected-'): k[(a[1],a[2])]=m[1].lstrip('/')
    roz=lambda a,c: sorted({x for x in set(a)|set(c) if a.get(x)!=c.get(x)}); wynik(not roz(wz,k) and not roz(wz,p),f'netlista = schemat KiCad = płytka: {len(wz)} / {len(k)} / {len(p)} pinów, różnice {roz(wz,k)[:5]} {roz(wz,p)[:5]}')
    # obrysy po obu stronach, brzeg, otwory
    for s in 'FB':
        O={r:obrys(r,s) for r in el}; O={r:o for r,o in O.items() if o}; n=sorted(O); par=[(a,c) for i,a in enumerate(n) for c in n[i+1:] if {a,c}!={'J801','H801'} and zach(O[a],O[c]) and 'J801' not in (a,c)]
        wynik(not par,f'strona {"ekranu" if s=="F" else "ściany"}: {len(O)} elementów bez nakładania {par[:5]}'); poza=[r for r,o in O.items() if r!='H801' and (o[0]<.3 or o[1]<.3 or o[2]>W-.3 or o[3]>H-.3)]; wynik(not poza,f'  najbliżej brzegu ≥ 0,3 mm {poza}')
        sr=[(r,i+1) for r,o in O.items() if r!='H801' for i,(x,y,rw) in enumerate(OTWORY+[(*P['H801'][:2],4.3)]) if math.hypot(max(o[0]-x,0,x-o[2]),max(o[1]-y,0,y-o[3]))<(rw if i<3 else 4.3) and r!='J801']; wynik(not sr,f'  nic pod łbami i podkładkami śrub {sr}')
    # kołnierz M12: sześciokąt, pod nim nic; 3,0 mm nad płytką (5,5 − 2,5, rysunek Amphenol rev. J)
    def w6(x,y): x,y=abs(x-M12[0]),abs(y-M12[1]); return y<9.27 and x<10.7-y*5.35/9.27
    kol=[r for r in el if r not in('J801','H801') and P[r][3]=='B' and any(w6(a,c) for o in [obrys(r,'B')] for a in (o[0],(o[0]+o[2])/2,o[2]) for c in (o[1],(o[1]+o[3])/2,o[3]))]; wynik(not kol,f'pod kołnierzem złącza M12 nie ma części {kol}')
    hm=math.dist(M12,P['H801'][:2]); wynik(hm-10.3-PODKLADKA>-.7,f'śruba H801 – środek złącza M12 {hm:.2f} mm; podkładka Ø 7 od kołnierza w kierunku śruby: {min(math.dist(P["H801"][:2],(M12[0]+a,M12[1]+c)) for a in [x/10 for x in range(-107,108)] for c in [y/10 for y in range(-93,94)] if w6(M12[0]+a,M12[1]+c))-PODKLADKA:.2f} mm')
    # wysokości
    hF=sorted(((wysokosc(r),r) for r in el if P[r][3]=='F'),reverse=True); hB=sorted(((wysokosc(r),r) for r in el if P[r][3]=='B'),reverse=True); za=[x for x in hF if x[0]>SZCZELINA_F-.8 and x[1]!='J201']; wynik(not za,f'strona ekranu: szczelina {SZCZELINA_F} mm, najwyższe {hF[:3]}'); wynik(hB[0][0]<SZCZELINA_B-.8,f'strona ściany: szczelina {SZCZELINA_B} mm, najwyższe {hB[:3]}')
    x0=P['J201'][0]-1.75; x1=P['J201'][0]+1.75; wynik(x0>TFT[2]+1 and wysokosc('J201')<SZCZELINA_F+4,f'J201 ({wysokosc("J201")} mm) stoi za szkłem obok panelu: {x0-TFT[2]:.2f} mm od obudowy panelu'); wynik(.9<SZCZELINA_F-1,'końcówki M12 wystają po stronie ekranu 2,5 − 1,6 = 0,9 mm')
    # taśma ekranu: pas przed gniazdem wolny, dalej niskie części; zapas do układów na taśmie przy najgrubszym panelu
    wp=[r for r in el if P[r][3]=='F' and r!='J401' and zach(obrys(r,'F'),PAS)]; g=obrys('J401','F')[0]; wynik(not wp and g-PAS[0]>=USZTYWNIENIE+.9,f'pas {g-PAS[0]:.1f} mm przed gniazdem taśmy wolny (usztywnienie {USZTYWNIENIE} mm) {wp}')
    ta=sorted(((wysokosc(r),r) for r in el if P[r][3]=='F' and r!='J401' and any(zach(obrys(r,'F'),q) for q in TASMA)),reverse=True); za=SZCZELINA_F-PANEL_TOL-TASMA_GRUBA-(ta[0][0] if ta else 0); wynik(not ta or ta[0][0]<=POD_TASMA,f'pod taśmą {len(ta)} części, najwyższa {ta[:1]} (≤ {POD_TASMA}); do układów na taśmie zostaje {za:.2f} mm')
    l,h=g-PAS[0]-(USZTYWNIENIE-4.95),SZCZELINA_F-.85; wynik((l*l+h*h)/(4*h)>=3,f'taśma podnosi się z gniazda do panelu na {l:.1f} mm, promień gięcia {(l*l+h*h)/(4*h):.1f} mm'); o=obrys('U701','F'); wynik(o[0]>SZKLO[2]+.5,f'czujnik światła {o[0]-SZKLO[2]:.2f} mm poza szkłem')
    # odległości z arkuszy
    d=[]
    for r,l in P0.items():
        for cel,w in l:
            if w<10: continue
            c,q=cel.split('.'); net=next(siec[(c,x)] for x in pins[c] if pole(c,x)==q); a=next(tr(x[1],x[2],*P[c]) for x in geom(fp(c))[2] if x[0]==q); z=[tr(x[1],x[2],*P[r]) for x in geom(fp(r))[2] if any(pole(r,y)==x[0] and siec[(r,y)]==net for y in pins[r])] or [P[r][:2]]; d.append((min(math.dist(a,v) for v in z),r,cel))
    dal=sorted(x for x in d if x[0]>5.0 and not x[1].startswith(('R','Y')) and x[1] not in('C801','C211')); wynik(not dal,f'kondensatory przy swoich pinach ≤ 5 mm: {[(round(a,1),b_,c) for a,b_,c in dal]}; sprawdzone {sum(x[1][0]==chr(67) for x in d)}'); pp=lambda r,q: next(tr(x[1],x[2],*P[r]) for x in geom(fp(r))[2] if x[0]==q)
    # linie pamięci graficznej: droga po kratce, 0,13 pF na mm ścieżki 0,15 mm nad masą, pin BT818Q 5 pF; pamięć gwarantuje dane w 6 ns przy ≤ 15 pF, zegar ma w obliczeniach H3 2 pF ścieżki
    dl={siec[(r,a)]:sum(abs(u-v) for u,v in zip(pp(r,a),pp('U302',b_))) for (r,a) in siec if r=='U301' and siec[(r,a)].startswith('FLASH') for (e,b_) in siec if e=='U302' and siec[(e,b_)]==siec[(r,a)]}; n_=max(dl,key=dl.get); o1,o2=obrys('U301','B'),obrys('U302','B')
    wynik(o2[0]-o1[2]<=15 and dl[n_]*.13+5<=15 and dl['FLASH_SCK']*.13<=2,f'pamięć graficzna {o2[0]-o1[2]:.1f} mm od układu graficznego; najdłuższa linia {n_} {dl[n_]:.0f} mm = {dl[n_]*.13+5:.1f} pF z pinem (≤ 15), zegar {dl["FLASH_SCK"]:.0f} mm = {dl["FLASH_SCK"]*.13:.1f} pF (≤ 2)')
    dr={siec[(e,a)]:min(math.dist(pp(e,a),pp(r,b_)) for (r,b_) in siec if r.startswith('RN') and siec[(r,b_)]==siec[(e,a)]) for (e,a) in siec if e=='J401' and siec[(e,a)].startswith('PNL_')}; wynik(len(dr)==28 and max(dr.values())<8,f'{len(dr)} linii obrazu: od drabinki do gniazda taśmy najwyżej {max(dr.values()):.1f} mm')
    kw={c:min(math.dist(pp(c,'1'),pp(u_,q)) for q in qq) for c,u_,qq in (('Y201','U201',('12','13')),('R304','U301',('22',)))}; kw['Y301']=math.dist(pp('Y301','1'),pp('U301','21')); print('       kwarce do pinów w linii prostej:',{k_:round(v,1) for k_,v in kw.items()})
    # opisy na sitodruku: żaden na polu lutowniczym (0,1 mm) ani na innym opisie
    R=lambda q: (q.GetLeft()/1e6,q.GetTop()/1e6,q.GetRight()/1e6,q.GetBottom()/1e6); wid=lambda q: q.IsVisible() if hasattr(q,'IsVisible') else True
    for s,sl,cu in (('ekranu',pcbnew.F_SilkS,pcbnew.F_Cu),('ściany',pcbnew.B_SilkS,pcbnew.B_Cu)):
        op=[(f.GetReference(),R(f.Reference().GetBoundingBox())) for f in b.GetFootprints() if f.Reference().IsVisible() and f.Reference().GetLayer()==sl]+[(q.GetText(),R(q.GetBoundingBox())) for q in b.GetDrawings() if q.GetLayer()==sl and hasattr(q,'GetText')]; pl=[(f.GetReference()+'.'+q.GetNumber(),R(q.GetBoundingBox())) for f in b.GetFootprints() for q in f.Pads() if q.IsOnLayer(cu)]
        kz=[(a,c) for a,x in op for c,y in pl if zach(x,y)]+[(a,c) for i,(a,x) in enumerate(op) for c,y in op[i+1:] if zach(x,y)]; wynik(not kz,f'strona {s}: {len(op)} opisów, żaden na polu ani na innym opisie {kz[:6]}')
    if drc:
        drc.wait(); r=json.load(open(TMP+'/drc.json',encoding='utf-8')); c=collections.Counter(q['type'] for q in r['violations']); print('DRC:',dict(c),'| połączenia do poprowadzenia:',len(r['unconnected_items']))
        for q in r['violations']:
            if q['type'] in('courtyards_overlap','clearance','shorting_items','copper_edge_clearance','hole_clearance','items_not_allowed','invalid_outline','malformed_courtyard'): print('   ',q['type'],[i['description'][:70] for i in q['items']]); zle.append(q['type'])
    print('Bez wad.' if not zle else f'BŁĘDY: {len(zle)}'); sys.exit(bool(zle))
P0=globals()['P_'] if 'P_' in globals() else None
if __name__=='__main__': main()
