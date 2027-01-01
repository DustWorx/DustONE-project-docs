#!/usr/bin/env python3
"""rysuj_trasy.py dane.json obraz.png [F|B|FB] [x0 y0 x1 y1] [dpi] [--sieci] — rysunek poprowadzonej miedzi z pliku trasy_dane.py: pola, ścieżki, przelotki, pola miedzi i wylewka.
Strona B odbita jak przy oglądaniu od spodu; --prosto: bez odbicia (te same współrzędne co F). --sieci: nazwa sieci na każdym polu (do zbliżeń). --bez-wylewki: bez masy WYL_."""
import json,sys; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Polygon,Circle; from matplotlib.collections import PatchCollection,LineCollection
arg=[a for a in sys.argv[1:] if not a.startswith('--')]; op=set(a for a in sys.argv[1:] if a.startswith('--')); D=json.load(open(arg[0],encoding='utf-8')); wy=arg[1]; strony=arg[2] if len(arg)>2 else 'FB'
X=[p[0] for p in D['kraw']]; Y=[p[1] for p in D['kraw']]; okno=tuple(map(float,arg[3:7])) if len(arg)>6 else (min(X)-1,min(Y)-1,max(X)+1,max(Y)+1); dpi=int(arg[7]) if len(arg)>7 else 150
KOL={0:('#c62828','#f3b3ae'),3:('#1f5fbf','#b3cdf0'),2:('#2e7d32','#b9ddba'),4:('#8e24aa','#dcb9e6')}; w,h=okno[2]-okno[0],okno[3]-okno[1]; SK=min(40/w,26/h); n=len(strony); pion=n>1 and w>h
fig,ax=plt.subplots(n if pion else 1,1 if pion else n,figsize=(w*SK*(1 if pion else n)*(.6 if n>1 else .5),h*SK*(n if pion else 1)*(.6 if n>1 else .5)),squeeze=False); pt=SK*(.6 if n>1 else .5)*72   # punkty rysunku na mm
war=lambda p:{0,2,3,4} if p['drill'][0]>0 else set(p['lay'])
for s,a in zip(strony,ax.ravel()):
    l=0 if s=='F' else 3; lus=s=='B' and '--prosto' not in op; a.set_xlim((okno[2],okno[0]) if lus else (okno[0],okno[2])); a.set_ylim(okno[3],okno[1]); a.set_aspect('equal'); a.set_xticks(range(int(okno[0]),int(okno[2])+1,1 if w<30 else 5)); a.set_yticks(range(int(okno[1]),int(okno[3])+1,1 if h<30 else 5)); a.tick_params(labelsize=7); a.grid(True,color='#e4e4e4',lw=.3); a.set_axisbelow(True)
    a.add_patch(Polygon(D['kraw'],fill=False,ec='k',lw=1.2)); c,cj=KOL[l]
    for z in D['wyp']:
        if z['l']!=l or ('WYL_' in z['name'] and '--bez-wylewki' in op): continue
        a.add_patch(Polygon(z['poly'],fc='#e3e8dc' if 'WYL_' in z['name'] else cj,ec='none' if 'WYL_' in z['name'] else c,lw=.4,zorder=1 if 'WYL_' in z['name'] else 2))
    for t in D['seg']:
        if t['l']==l: a.plot(*zip(t['a'],t['b']),color=c,lw=t['w']*pt,solid_capstyle='round',zorder=3)
    for p in D['pady']:
        if p['npth']: a.add_patch(Circle((p['x'],p['y']),max(p['drill'])/2,fc='white',ec='k',lw=.8,zorder=6)); continue
        if l not in war(p): continue
        for g in p['poly']: a.add_patch(Polygon(g,fc='#8d6e1f' if p['net'] else '#bbb',ec='none',alpha=.85,zorder=4))
        if p['drill'][0]>0: a.add_patch(Circle((p['x'],p['y']),p['drill'][0]/2,fc='white',ec='none',zorder=5))
        if '--sieci' in op and okno[0]<p['x']<okno[2] and okno[1]<p['y']<okno[3] and p['net']: a.text(p['x'],p['y'],p['net'].replace('_','_\n') if min(p['w'],p['h'])>.7 else p['net'],fontsize=max(3,min(7,pt*.28)),ha='center',va='center',color='#fff' if p['net']!='GND' else '#cfe8cf',zorder=8,rotation=0 if p['poly'] and max(q[0] for q in p['poly'][0])-min(q[0] for q in p['poly'][0])>=max(q[1] for q in p['poly'][0])-min(q[1] for q in p['poly'][0]) else 90)
    for v in D['via']: a.add_patch(Circle(v['p'],v['d']/2,fc='#d4a017' if v['n']!='GND' else '#7a8f6a',ec='none',zorder=5)); a.add_patch(Circle(v['p'],v['h']/2,fc='white',ec='none',zorder=6))
    if '--sieci' in op:
        for f in D['fp']:
            if okno[0]<f['x']<okno[2] and okno[1]<f['y']<okno[3] and f['spod']==(s=='B'): a.text(f['x'],f['y'],f['ref'],fontsize=7,color='#111',ha='center',va='center',zorder=9,weight='bold')
    a.set_title('strona od ekranu (F)' if s=='F' else 'strona od tylnej ściany (B)'+('' if lus else ', bez odbicia'),fontsize=9)
fig.tight_layout(pad=.4); fig.savefig(wy,dpi=dpi); plt.close(fig)
