#!/usr/bin/env python3
"""Logo DustWorx (SVG) → footprint sitodruku DustONE.pretty/Logo_DustWorx.kicad_mod. Python z KiCad.
Użycie: logo.py <plik.svg> <szerokość mm> — nowy footprint; logo.py --wstaw — wpisuje go na spód istniejącej płytki (miejsce: LOGO). Znak ® pominięty: przy tej wielkości jego linie są cieńsze niż drukuje producent płytek."""
import re,sys,math,uuid
from sciezki import *
LOGO=(71.8,18.6)   # środek logo na spodzie, mm od lewego górnego rogu płytki (widok od góry)
def kontury(svg,krok=6):
    """kontury z atrybutów d (m l h v c q z, względne i bezwzględne) jako listy punktów; elementy <path> osobno"""
    wyn=[]
    for d in re.findall(r'<path[^>]*\sd="([^"]+)"',open(svg,encoding='utf-8').read()):
        T=re.findall(r'[a-zA-Z]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?',d); i=0; x=y=sx=sy=0.; K=[]; k=[]; c=''
        def n():
            nonlocal i; i+=1; return float(T[i-1])
        while i<len(T):
            if T[i].isalpha(): c=T[i]; i+=1
            r=c.islower(); C=c.upper(); ox,oy=(x,y) if r else (0.,0.)
            if C=='Z': K.append(k); k=[]; x,y=sx,sy; continue
            if C=='M':
                if k: K.append(k)
                x,y=ox+n(),oy+n(); sx,sy=x,y; k=[(x,y)]; c='l' if r else 'L'; continue
            if not k: k=[(x,y)]
            if C=='L': x,y=ox+n(),oy+n(); k.append((x,y))
            elif C=='H': x=ox+n(); k.append((x,y))
            elif C=='V': y=oy+n(); k.append((x,y))
            elif C in 'CQ':
                p=[(ox+n(),oy+n()) for _ in range(3 if C=='C' else 2)]
                if C=='Q': q,e=p; p=[(x+2/3*(q[0]-x),y+2/3*(q[1]-y)),(e[0]+2/3*(q[0]-e[0]),e[1]+2/3*(q[1]-e[1])),e]
                a=(x,y); N=max(3,min(24,int(math.dist(a,p[0])+math.dist(p[0],p[1])+math.dist(p[1],p[2]))//krok))
                for j in range(1,N+1):
                    t=j/N; u=1-t; k.append(tuple(u**3*a[m]+3*u*u*t*p[0][m]+3*u*t*t*p[1][m]+t**3*p[2][m] for m in (0,1)))
                x,y=p[2]
            else: raise ValueError('nieobsługiwane polecenie SVG: '+c)
        if k: K.append(k)
        wyn.append(K)
    return wyn
def wielokaty(K,skala):
    """kontury → wielokąty bez dziur (dziury dołączone szczeliną), środek obrysu w (0,0), wymiary w mm"""
    import pcbnew
    xs=[p[0] for k in K for p in k]; ys=[p[1] for k in K for p in k]; cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
    L=[[((x-cx)*skala,(y-cy)*skala) for x,y in k] for k in K]
    def wew(p,k):
        w=False
        for (a,b),(c,d) in zip(k,k[1:]+k[:1]):
            if (b>p[1])!=(d>p[1]) and p[0]<(c-a)*(p[1]-b)/(d-b)+a: w=not w
        return w
    def zb(k):
        s=pcbnew.SHAPE_POLY_SET(); s.NewOutline()
        for x,y in k: s.Append(pcbnew.FromMM(x),pcbnew.FromMM(y))
        return s
    S=pcbnew.SHAPE_POLY_SET(); gl=[sum(wew(k[0],m) for m in L if m is not k) for k in L]
    for g in sorted(set(gl)):
        for k,h in zip(L,gl):
            if h==g: (S.BooleanSubtract if g%2 else S.BooleanAdd)(zb(k))
    S.Fracture(); W=[[(pcbnew.ToMM(o.CPoint(i).x),pcbnew.ToMM(o.CPoint(i).y)) for i in range(o.PointCount())] for o in (S.Outline(j) for j in range(S.OutlineCount()))]
    return [w for w in W if abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(w,w[1:]+w[:1])))>.01]   # bez zerowych skrawków po zaokrągleniu
def zapisz(svg,szer):
    K=kontury(svg)[0]; xs=[p[0] for k in K for p in k]; W=wielokaty(K,szer/(max(xs)-min(xs))); f=lambda v:f'{v:.4f}'.rstrip('0').rstrip('.')
    t=['(footprint "Logo_DustWorx" (version 20221018) (generator DustONE)','  (layer "F.Cu")',f'  (descr "Logo DustWorx na sitodruku, szerokosc {szer:g} mm; bez znaku (R)")','  (attr board_only exclude_from_pos_files exclude_from_bom)',
       '  (fp_text reference "REF**" (at 0 0) (layer "F.SilkS") hide (effects (font (size 0.8 0.8) (thickness 0.12))))','  (fp_text value "Logo_DustWorx" (at 0 0) (layer "F.Fab") hide (effects (font (size 0.8 0.8) (thickness 0.12))))']
    for w in W: t+=['  (fp_poly (pts']+['    '+' '.join(f'(xy {f(x)} {f(y)})' for x,y in w[i:i+6]) for i in range(0,len(w),6)]+['    ) (stroke (width 0) (type solid)) (fill solid) (layer "F.SilkS"))']
    open(PROJ+'/DustONE.pretty/Logo_DustWorx.kicad_mod','w',encoding='utf-8',newline='\n').write('\n'.join(t)+'\n)\n'); return W
def wstaw():
    """logo na spodzie płytki, jako tekst: odbicie jak w KiCad (y → −y, obrót 180°)"""
    p=PROJ+'/DustONE-ECU.kicad_pcb'; t=open(p,encoding='utf-8',newline='').read(); l=open(PROJ+'/DustONE.pretty/Logo_DustWorx.kicad_mod',encoding='utf-8').read()
    t=re.sub(r'^  \(footprint "DustONE:Logo_DustWorx".*?^  \)\n\n?','',t,flags=re.M|re.S); u=lambda:f'(tstamp {uuid.uuid4()})'
    b=[f'  (footprint "DustONE:Logo_DustWorx" (layer "B.Cu")',f'    {u()}',f'    (at {60+LOGO[0]:g} {40+LOGO[1]:g} 180)']+['  '+re.search(r'^  \('+n+r'.*$',l,re.M)[0] for n in ('descr','attr')]
    for a,v,w in (('reference','LOGO1','SilkS'),('value','Logo_DustWorx','Fab')): b+=[f'    (fp_text {a} "{v}" (at 0 0 180) (layer "B.{w}") hide',f'        (effects (font (size 0.8 0.8) (thickness 0.12)) (justify mirror))',f'      {u()}','    )']
    for w in re.findall(r'\(fp_poly \(pts(.*?)^    \) \(stroke',l,re.M|re.S):
        q=[(float(x),-float(y)+0.) for x,y in re.findall(r'\(xy (\S+) ([^)]+)\)',w)]
        b+=['    (fp_poly','      (pts']+['        '+' '.join(f'(xy {x:g} {y:g})' for x,y in q[i:i+6]) for i in range(0,len(q),6)]+['      )',f'      (stroke (width 0) (type solid)) (fill solid) (layer "B.SilkS") {u()})']
    i=re.search(r'^  \(gr_',t,re.M).start(); open(p,'w',encoding='utf-8',newline='').write(t[:i]+'\n'.join(b+['  )'])+'\n\n'+t[i:])
if __name__=='__main__' and '--wstaw' in sys.argv: wstaw(); print('logo na spodzie:',LOGO)
elif __name__=='__main__':
    W=zapisz(sys.argv[1],float(sys.argv[2])); print('wielokątów',len(W),'punktów',sum(map(len,W)))
