#!/usr/bin/env python3
"""Rysunek rozmieszczenia HMI z obu stron, z ekranem, taśmą i kołnierzem złącza M12. Użycie: rysuj_hmi.py układ.txt obraz.png [dpi]"""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle, Circle, Patch, Polygon
from uklad_hmi import *
BLOKI=[('Zasilanie 12 V i 3,15 V','H1','#f6b26b'),('Procesor i złącze programowania','H2','#9fc5e8'),('Układ graficzny i jego pamięć','H3','#93c47d'),('Gniazdo taśmy i drabinki','H4','#76a5af'),('Podświetlenie ekranu','H5','#e06666'),('CAN','H6','#b4a7d6'),('Przyciski, pomiary, czujnik światła','H7','#ffd966'),('Złącze M12, diody, pola testowe','H8','#cccccc')]
KOL={a:k for _,a,k in BLOKI}
def wczytaj(p): return {l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(p) if l.strip()}
def main(plik,wy,dpi=130,siatka=False):
    U=wczytaj(plik); fig,ax=plt.subplots(2,1,figsize=(17,22.6))
    for a,side in zip(ax,'FB'):
        a.set_xlim((-3,W+3) if side=='F' else (W+3,-3)); a.set_ylim(H+2.5,-3); a.set_aspect('equal'); a.axis('off')
        a.add_patch(Rectangle((XL,0),W-XL,H,fc='#f3f6ee',ec='k',lw=2)); a.set_title('STRONA OD EKRANU (patrzy na nią kierowca, ekran zdjęty)' if side=='F' else 'STRONA OD TYLNEJ ŚCIANY (widok od tyłu)',fontsize=17)
        if side=='F':
            a.add_patch(Rectangle(SZKLO[:2],SZKLO[2]-SZKLO[0],SZKLO[3]-SZKLO[1],fill=False,ec='#2266cc',lw=1.4,ls='--')); a.add_patch(Rectangle(TFT[:2],TFT[2]-TFT[0],TFT[3]-TFT[1],fill=False,ec='#2266cc',lw=.9,ls=':'))
            for q in TASMA: a.add_patch(Rectangle(q[:2],q[2]-q[0],q[3]-q[1],fill=False,ec='#a06a10',lw=1.1,ls='-.'))
            a.add_patch(Rectangle(PAS[:2],PAS[2]-PAS[0],PAS[3]-PAS[1],fc='none',ec='#b03030',lw=1.2,hatch='//',alpha=.55)); a.text((PAS[0]+PAS[2])/2,30,'wolne na taśmę',rotation=90,fontsize=11,ha='center',va='center',color='#b03030',bbox=dict(fc='white',ec='none',pad=2)); a.text(11,29,'taśma ekranu\n(tu nie ma płytki)',fontsize=12,ha='center',color='#7a4b14'); a.text(1,59.2,'szkło ekranu',fontsize=10,color='#2266cc')
        a.add_patch(Polygon([(M12[0]+x/1.04,M12[1]+y/1.04) for x,y in SZESC],fill=side=='B',fc='#dddddd',ec='#555',lw=1.2,ls='-' if side=='B' else ':'))
        for i,(x,y,rw) in enumerate(OTWORY): a.add_patch(Circle((x,y),rw,fill=False,ec='#c0f',lw=.7,ls=':')); a.add_patch(Circle((x,y),PODKLADKA,fill=False,ec='#888',lw=.7)); a.add_patch(Circle((x,y),1.6,fc='white',ec='k',lw=1)); a.text(x,y+.1,f'H{i+1}',ha='center',va='center',fontsize=7)
        for r,(x,y,rot,s) in U.items():
            F,B,pads=geom(fp(r)); kol=KOL[el[r]['arkusz']]
            if s==side and r not in('J801','H801'):
                x0,y0,x1,y1=prost(F[0],x,y,rot,s); d=.1; a.add_patch(Rectangle((x0+d,y0+d),x1-x0-2*d,y1-y0-2*d,fc=kol,ec='#445',lw=.6))
            for q in pads:
                if s==side or q[5]:
                    X,Y=tr(q[1],q[2],x,y,rot,s); w,h=(q[3],q[4]) if round(rot/90)%2==0 else (q[4],q[3])
                    if q[5] or r.startswith('TP'): a.add_patch(Circle((X,Y),w/2,fc='#c9a227',ec='none')); (a.add_patch(Circle((X,Y),.5 if r!='H801' else 1.6,fc='white',ec='none')) if q[5] else None)
                    else: a.add_patch(Rectangle((X-w/2,Y-h/2),w,h,fc='#7a4b14',ec='none',alpha=.75))
                    if r=='J801': a.text(X,Y+.05,q[0],fontsize=6.5,ha='center',va='center')
            if s==side:
                w=max(abs(F[0][2]-F[0][0]),abs(F[0][3]-F[0][1])); xx,yy=(x,y)
                if r=='J401': xx-=3.3
                if r=='J801': yy+=6
                a.text(xx,yy,r,fontsize=5.5 if w<3.5 else 7 if w<7 else 11,ha='center',va='center',color='#001',weight='bold' if w>=7 else None,rotation=90 if r=='J401' else 0)
        if side=='F':
            for i,t in enumerate(('3V15','5V','RUN','GFX','CAN','ERR')): x,y,_,_=U[f'D80{i+1}']; a.text(x,y-1.15,t,fontsize=8,ha='center',color='#333')
            for i,t in enumerate(('12V','3V15','5V','PWR_EN','TX','RX','GND','GND')): x,y,_,_=U[f'TP80{i+1}']; a.text(x,y-1.5,t,fontsize=8,ha='center',color='#333')
        if siatka:
            for v in range(0,100,10): a.axvline(v,color='#bbb',lw=.4); a.text(v,-.6,v,fontsize=7); 
            for v in range(0,61,10): a.axhline(v,color='#bbb',lw=.4); a.text(-1 if side=='F' else 101,v,v,fontsize=7)
    fig.legend(handles=[Patch(fc=k,ec='#445',label=n) for n,_,k in BLOKI],loc='lower center',ncol=4,fontsize=12,frameon=False); fig.subplots_adjust(.01,.045,.99,.975,0,.045); fig.savefig(wy,dpi=dpi); plt.close(fig)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 130,'--siatka' in sys.argv)
