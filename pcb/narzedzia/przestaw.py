#!/usr/bin/env python3
"""Przenosi rozmieszczenie z uklad_v2.txt do istniejącego DustONE-ECU.kicad_pcb jako tekst: format pliku (KiCad 7) i reszta zawartości bez zmian.
Strefy bez miedzi pod śrubami idą za otworami; wycięcie płytki pod USB (przy zmianie J6201) — nie.
Z --siec najpierw netlista i lista materiałowa do płytki: sieci pól, wartości i numery części, nowe elementy (kopia elementu tego samego typu).
Potem --wypelnij: płaszczyzny miedzi liczone w zainstalowanym KiCad (moduł pcbnew, 7 lub nowszy), wynik wpisywany do tego samego pliku."""
from sciezki import *
import re, sys, math, shutil, tempfile
PCB=PROJ+'/DustONE-ECU.kicad_pcb'; X0,Y0=60.0,40.0
g=lambda v: f'{round(v,6):g}' if abs(v)<1e5 else str(v)
def norm(a): a=a%360; return a-360 if a>180 else a
def liczba(v): s=f'{v:.6f}'.rstrip('0').rstrip('.'); return '0' if s=='-0' else s
def naglowek(b): return re.search(r'\n    \(at (\S+) (\S+?)(?: (\S+?))?\)',b)
def oznaczenie(b): return re.search(r'fp_text reference "([^"]+)"',b)[1]
def strona(b): return 'B' if '(layer "B.Cu")' in b.split('\n')[0] else 'F'
def ustaw(b,x,y,kat):
    """nowe położenie i obrót tej samej strony; kąty pól i opisów w pliku są bezwzględne"""
    m=naglowek(b); d=kat-float(m[3] or 0); b=b[:m.start()]+f'\n    (at {liczba(X0+x)} {liczba(Y0+y)}{" "+liczba(norm(kat)) if norm(kat) else ""})'+b[m.end():]
    if d%360==0: return b
    def obr(m,tekst):
        a=(float(m[4] or 0)+d)%360
        if tekst: a=norm(a); a=a-180 if a>90 else a+180 if a<=-90 else a
        return f'{m[1]}(at {m[2]} {m[3]}{" "+liczba(a) if a else ""})'
    b=re.sub(r'(\(pad "[^"]*" \S+ \S+ )\(at (\S+) (\S+?)(?: (\S+?))?\)',lambda m:obr(m,False),b)
    def opis(m): return m[0] if m[0].startswith('(fp_text reference') and not re.match(r'[^\n]* hide\n',b[m.start():]) else obr(m,True)   # widoczne oznaczenie zostaje poziomo
    return re.sub(r'(\(fp_text \w+ "(?:[^"\\\\]|\\\\.)*" )\(at (\S+) (\S+?)(?: (\S+?))?\)',opis,b)
def na_druga(b,wzor):
    """zmiana strony: geometria z footprintu tego samego typu stojącego po drugiej stronie, tożsamość (nazwy, sieci, identyfikatory) z b"""
    n=re.sub(r'\(tstamp [^)]*\)','(tstamp %)',wzor); ts=re.findall(r'\(tstamp [^)]*\)',b); assert n.count('(tstamp %)')==len(ts),oznaczenie(b)
    w1=re.search(r'\n    \(property .*?(?=\n    \(attr )',b,re.S)[0]; w2=re.search(r'\n    \(property .*?(?=\n    \(attr )',n,re.S)[0]; n=n.replace(w2,w1,1)
    for k in ('reference','value'):
        q=r'(?<=\(fp_text %s )"(?:[^"\\\\]|\\\\.)*"'%k; s=re.search(q,b)[0]; n=re.sub(q,lambda m:s,n,count=1)
    q=r'\(font \(size [^)]*\) \(thickness [^)]*\)\)'; u=r'fp_text user "\$\{REFERENCE\}".*?'; s=re.search(u+q,b,re.S); f=re.search(q,s[0])[0]; m=re.search(u+q,n,re.S); n=n[:m.start()]+re.sub(q,lambda _:f,m[0])+n[m.end():]
    pole=r'    \(pad "([^"]*)".*?\(tstamp [^)]*\)\)\n'; siec=r'\s*\(net \d+ "[^"]*"\)'; sieci={}
    for m in re.finditer(pole,b,re.S): q=re.search(siec,m[0]); sieci[m[1]]=q[0].strip() if q else ''   # pole bez sieci (NC) zostaje bez sieci
    def podlacz(m): q=re.sub(siec,'',m[0]); return q.replace(' (tstamp %)','\n      '+sieci[m[1]]+' (tstamp %)') if sieci[m[1]] else q
    n=re.sub(pole,podlacz,n,flags=re.S)
    it=iter(ts); return re.sub(r'\(tstamp %\)',lambda _:next(it),n)
def odbij(b):
    """zmiana strony, gdy po drugiej stronie nie ma wzoru: lustro w osi x (tylko obudowy prostokątne: kreski i prostokątne pola)"""
    assert not re.search(r'\(fp_(arc|poly|circle|rect|text_box)|drill',b) and len({q for q in re.findall(r'\(pad "[^"]*" \S+ \S+ \(at \S+ \S+?( \S+?)?\)',b)})==1,oznaczenie(b)
    g='B' if strona(b)=='F' else 'F'; o=lambda v: liczba(-float(v))
    b=re.sub(r'"[FB]\.(Cu|Paste|Mask|SilkS|CrtYd|Fab)"',lambda m:f'"{g}.{m[1]}"',b)
    b=re.sub(r'\((start|end) (\S+) (\S+)\)',lambda m:f'({m[1]} {m[2]} {o(m[3])})',b)
    b=re.sub(r'(\((?:pad "[^"]*" \S+ \S+|fp_text \w+ "(?:[^"\\\\]|\\\\.)*") \(at \S+ )(\S+?)(?=[ )])',lambda m:m[1]+o(m[2]),b)
    b=b.replace(' (justify mirror)',''); return re.sub(r'(\(effects \(font \(size [^)]*\) \(thickness [^)]*\)\))(?=\))',r'\1 (justify mirror)',b) if g=='B' else b
def rozetnij(t):
    cz=re.split(r'(?=^  \(footprint )',t,flags=re.M); k=cz[-1].index('\n  )\n')+5; return cz[0],cz[1:-1]+[cz[-1][:k]],cz[-1][k:]
def siec(uklad=NARZ+'/uklad_v2.txt'):
    """netlista i BOM → płytka: sieci, sieci pól, wartości, numery, warianty; elementów spoza netlisty nie rusza, brakujące dokłada"""
    import pickle, uuid; import przypisanie as Z, schemat as S
    UU=pickle.load(open(TMP+'/uuid.pkl','rb')); strony={l.split()[0]:l.split()[4] for l in open(uklad)}
    glowa,bl,ogon=rozetnij(open(PCB,encoding='utf-8',newline='').read()); nety={m[2]:int(m[1]) for m in re.finditer(r'^  \(net (\d+) "([^"]*)"\)$',glowa,re.M)}
    nowe=sorted({s for s in Z.siec.values() if s!='NC' and s not in nety})
    for s in nowe:
        n=max(nety.values())+1; i=glowa.index(f'  (net {n-1} "'); i=glowa.index('\n',i)+1; glowa=glowa[:i]+f'  (net {n} "{s}")\n'+glowa[i:]; nety[s]=n
    B={oznaczenie(b):b for b in bl}; wz={}; zm=[]; dod=[]
    for b in bl: wz.setdefault((b.split('"')[1],strona(b)),b)
    for r in sorted(Z.el):
        f='DustONE:'+Z.fp(r)
        if r not in B:
            b=wz.get((f,strony[r])) or wz[(f,'F' if strony[r]=='B' else 'B')]; k=iter(range(10**6)); b=re.sub(r'\(tstamp [^)]*\)',lambda _:f'(tstamp {uuid.uuid5(S.NS,f"fp/{r}/{next(k)}")})',b)
            b=re.sub(r'(?<=\(fp_text reference )"[^"]*"',f'"{r}"',b,count=1); B[r]=b; bl.append(b); dod.append(r)
        b=B[r]; assert b.split('"')[1]==f,(r,f)
        w=S.A.get(r); wl=[('MPN',w['Numer producenta']),('Producent',w['Producent'])] if w else []; wl.append(('Warianty',Z.opis_wariantu(r)))
        n=re.sub(r'(\n    \(property "[^\n]*)+',lambda _:''.join(f'\n    (property "{a}" "{c}")' for a,c in wl),b,count=1); n=re.sub(r'(?<=\n    \(path )"[^"]*"',f'"/{UU[r][0]}/{UU[r][1]}"',n,count=1)
        v=re.sub(r'\s+',' ',Z.el[r]['wartosc']).replace('"','\\"'); n=re.sub(r'(?<=\(fp_text value )"(?:[^"\\\\]|\\\\.)*"',lambda _:f'"{v}"',n,count=1)
        m={q:s for p,s in Z.pins[r].items() for q in Z.pole(r,p)}
        def pole(x):
            s=m.get(x[1]); w=r'\s*\(net \d+ "[^"]*"\)'
            if not s or s=='NC': return re.sub(w,'',x[0])
            if re.search(w,x[0]): return re.sub(r'\(net \d+ "[^"]*"\)',f'(net {nety[s]} "{s}")',x[0],count=1)
            return re.sub(r'\s*\(tstamp',f'\n      (net {nety[s]} "{s}") (tstamp',x[0],count=1)
        n=re.sub(r'    \(pad "([^"]*)".*?\(tstamp [^)]*\)\)\n',pole,n,flags=re.S)
        if n!=b: bl[bl.index(b)]=n; B[r]=n; zm.append(r)
    k0=[oznaczenie(b) for b in bl if oznaczenie(b) not in dod]
    for r in dod:   # nowe na swoje miejsce w kolejności oznaczeń
        i=max((i for i,q in enumerate(k0) if q<r and q in Z.el),default=-1); k0.insert(i+1,r)
    B={oznaczenie(b):b for b in bl}; bl=[B[r] for r in k0]
    open(PCB,'w',encoding='utf-8',newline='').write(glowa+''.join(bl)+ogon); print('nowe sieci:',*nowe,'| nowe elementy:',*dod,'| zmienione:',*[r for r in zm if r not in dod])
def przestaw(uklad=NARZ+'/uklad_v2.txt'):
    P={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(uklad)}
    t=open(PCB,encoding='utf-8',newline='').read(); glowa,bl,ogon=rozetnij(t)
    for r,(x,y,*_) in P.items():
        if r[0]=='H':
            i=ogon.index(f'(name "OTWOR_{r}_bez_miedzi")'); i=ogon.index('(pts\n',i)+5; j=ogon.index('      )\n',i); ogon=ogon[:i]+''.join(f'        (xy {X0+x+4*math.cos(k*math.pi/16):.6f} {Y0+y+4*math.sin(k*math.pi/16):.6f})\n' for k in range(32))+ogon[j:]
    wz={}; zm=[]
    for b in bl: wz.setdefault((b.split('"')[1],strona(b)),b)
    for i,b in enumerate(bl):
        r=oznaczenie(b)
        if r.startswith('LOGO'): continue   # rysunek na sitodruku, położenie ustawia logo.py
        x,y,rot,s=P.pop(r); m=naglowek(b); kat=rot+180 if s=='B' else rot
        if s==strona(b) and abs(float(m[1])-X0-x)<1e-4 and abs(float(m[2])-Y0-y)<1e-4 and (float(m[3] or 0)-kat)%360==0: continue
        if s!=strona(b): q=wz.get((b.split('"')[1],s)); b=na_druga(b,q) if q else odbij(b)
        bl[i]=ustaw(b,x,y,kat); zm.append(r)
    assert not P,P
    open(PCB,'w',encoding='utf-8',newline='').write(glowa+''.join(bl)+ogon); print('przestawione',len(zm),' '.join(sorted(zm)))
def wypelnij():
    import pcbnew
    d=tempfile.mkdtemp(); shutil.copytree(PROJ,d+'/p'); b=pcbnew.LoadBoard(d+'/p/DustONE-ECU.kicad_pcb'); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); t=open(PCB,encoding='utf-8',newline='').read()
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        o=[]
        for l in z.GetLayerSet().Seq():
            s=pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l)); s.Fracture()
            for i in range(s.OutlineCount()):
                c=s.Outline(i); o.append(f'    (filled_polygon\n      (layer "{pcbnew.BOARD.GetStandardLayerName(l)}")\n      (pts\n'+''.join(f'        (xy {liczba(c.CPoint(k).x/1e6)} {liczba(c.CPoint(k).y/1e6)})\n' for k in range(c.PointCount()))+'      )\n    )\n')
        i=t.index(f'(name "{z.GetZoneName()}")'); i=t.rindex('\n  (zone ',0,i)+1; j=t.index('\n  )\n',i)+1; q=t[i:j]; k=q.find('    (filled_polygon\n'); q=(q if k<0 else q[:k])+''.join(o); t=t[:i]+q+t[j:]; print(z.GetZoneName(),'wypełnienie:',len(o),'obszarów',round(z.GetFilledArea()/1e12),'mm²')
    open(PCB,'w',encoding='utf-8',newline='').write(t); shutil.rmtree(d,ignore_errors=True)
if __name__=='__main__':
    if '--siec' in sys.argv: siec()
    przestaw()
    if '--wypelnij' in sys.argv: wypelnij()
