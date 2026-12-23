"""Wspólne dane: elementy z arkuszy (obudowa, wartość), numer z BOM, netlista."""
from sciezki import *
import os, sys, csv, collections, re
R=REPO; S=R+'/schemat'
for p in (S, S+'/ecu', S+'/lib', S+'/dane'): sys.path.insert(0,p)
def wczytaj():
    import generuj, arkusz, bom as B
    try: arkusz.NUMER_BOM = B.numer_na_arkusz
    except Exception: pass
    el={}
    for m in generuj.ARKUSZE:
        a=m.rysuj()
        for r,e in a.elementy.items(): el[r]=dict(e, arkusz=a.nr)
    siec=collections.OrderedDict()
    for r in csv.DictReader(open(S+'/wynik/ECU-netlista.csv',encoding='utf-8'),delimiter=';'):
        siec[(r['element'],r['pin'])]=r['siec']
    mpn={}
    for r in csv.DictReader(open(S+'/wynik/ECU-BOM.csv',encoding='utf-8-sig'),delimiter=';'):
        for o in re.split(r'[ ,]+',r['Oznaczenia'].strip()):
            if o: mpn.setdefault(o,[]).append((r['Numer producenta'],r['Opis'],r['Ilość A'],r['Lp']))
    return el,siec,mpn
if __name__=='__main__':
    el,siec,mpn=wczytaj()
    g=collections.defaultdict(list)
    for r,e in el.items():
        g[(e['obudowa'], mpn.get(r,[('?','','',''  )])[0][0] if not re.match(r'^[RC]\d',r) else '')].append(r)
    for (o,m),rr in sorted(g.items(), key=lambda x:(x[0][0],x[0][1])):
        n=len({p for (q,p) in siec if q==rr[0]})
        print(f'{o[:60]:60s} | {m[:26]:26s} | {len(rr):3d} | pinów {n:3d} | {" ".join(rr[:14])}')
