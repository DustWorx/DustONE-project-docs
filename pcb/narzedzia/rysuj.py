"""Podgląd rozmieszczenia z kolorami bloków funkcjonalnych i polem styku z płytą Al. Użycie: rysuj.py układ.txt obraz.png [dpi]"""
import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle, Circle, Patch
from sciezki import *
from przypisanie import *; import uklad as U; from eksport import geom
BLOKI=[('Zasilanie 12 V, PMIC',('1.1','1.2','1.3'),'#f6b26b'),('Procesor, SWD, pamięć, czujniki',('2.1','2.2','7.1'),'#9fc5e8'),('Zapłon CDI i pomiary WN',('3.1','3.3'),'#e06666'),('Kill i bramka zapłonu',('3.2',),'#ffd966'),
 ('Zapłon i wtrysk B/C',('3.4','3.5','5.5'),'#d5a6bd'),('Wejścia z wiązki',('4.1','4.2','4.3','4.4'),'#93c47d'),('Wyjścia mocy, rozrusznik, lampa, HMI',('5.1','5.2','5.3','5.4'),'#b4a7d6'),('CAN i USB',('6.1','6.2'),'#76a5af'),('Diody serwisowe',('9.1',),'#eeee77'),('Złącza',('8.1',),'#cccccc')]
KOL={a:k for _,l,k in BLOKI for a in l}
WAR={'Q3501','R3501'}   # B/C pod kondensatorami wersji A
def tr(x,y,X,Y,rot,s):
    if s=='B': x=-x
    q=int(round(rot/90))%4; a,b=[(x,y),(y,-x),(-x,-y),(-y,x)][q]; return X+a,Y+b
def main(plik,wy,dpi=110,strony='FB'):
    P={l.split()[0]:(float(l.split()[1]),float(l.split()[2]),float(l.split()[3]),l.split()[4]) for l in open(plik)}
    n=len(strony); fig,ax=plt.subplots(1,n,figsize=(n*(U.W+4)/7.2,(U.H+13)/7.2),squeeze=False)
    for k,side in enumerate(strony):
        a=ax[0][k]; a.set_xlim((-2,U.W+2) if side=='F' else (U.W+2,-2)); a.set_ylim(U.H+9,-4); a.set_aspect('equal'); a.axis('off')
        a.add_patch(Rectangle((0,0),U.W,U.H,fc='#fbfbf8',ec='k',lw=1.4)); a.set_title({'F':'GÓRA','B':'SPÓD (widok od spodu)'}[side],fontsize=13)
        if side=='B':
            x0,y0,x1,y1=U.PAS; a.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='#d9d9d9',ec='#444',lw=1.2,hatch='///',alpha=.6)); a.text((x0+x1)/2,(y0+y1)/2+12,'POLE STYKU\nZ PŁYTĄ AL',rotation=90,ha='center',va='center',fontsize=15,weight='bold')
            x,y,_,_=P['Q3501']; w,h,cx,cy=U.CIEPLO['Q3501']; a.add_patch(Rectangle((x+cx-w,y+cy-h),2*w,2*h,fc='#d9d9d9',ec='#444',lw=.8,hatch='///',alpha=.6)); a.text(x+cx,y+cy,'styk Q3501\ntylko B/C',fontsize=6,ha='center',va='center')
        for r,(x,y,rot,s) in P.items():
            if r[0]=='K': continue
            if r[0]=='H':
                a.add_patch(Circle((x,y),1.6,fc='white',ec='k',lw=1)); a.add_patch(Circle((x,y),U.PODKLADKA,fill=False,ec='#888',lw=.6)); a.add_patch(Circle((x,y),U.OTWORY[int(r[1:])-1][2],fill=False,ec='#c0f',lw=.6,ls=':')); continue
            F,B,pads=geom(fp(r)); kol=KOL[el[r]['arkusz']]
            if s==side:
                for q in F:
                    p=[tr(q[0],q[1],x,y,rot,s),tr(q[2],q[3],x,y,rot,s)]; x0,x1=sorted((p[0][0],p[1][0]));y0,y1=sorted((p[0][1],p[1][1])); d=.12
                    a.add_patch(Rectangle((x0+d,y0+d),x1-x0-2*d,y1-y0-2*d,fc=kol if r not in WAR else 'none',ec='#445' if r not in WAR else '#7a1f5c',lw=.5 if r not in WAR else 1.6,ls='-' if r not in WAR else '--'))
            for q in pads:
                if s==side or q[5]:
                    X,Y=tr(q[1],q[2],x,y,rot,s); w,h=(q[3],q[4]) if int(round(rot/90))%2==0 else (q[4],q[3]); a.add_patch(Rectangle((X-w/2,Y-h/2),w,h,fc='#7a4b14' if not q[5] else '#8a1c1c',ec='none',alpha=.75))
            if s==side:
                yo={'C3101':-4.6,'C3102':-4.6,'Q3501':4.4,'R3501':4.6}.get(r,0)
                w=max(abs(F[0][2]-F[0][0]),abs(F[0][3]-F[0][1])); a.text(x,y+yo,r+(' [A]' if yo<0 else ' [B/C]' if yo else ''),fontsize=3.6 if w<4 else 5.5 if w<9 else 8,ha='center',va='center',color='#001',weight='bold' if w>=9 else None)
    fig.legend(handles=[Patch(fc=k,ec='#445',label=n) for n,_,k in BLOKI],loc='lower center',ncol=5 if n>1 else 3,fontsize=9 if n>1 else 8,frameon=False)
    fig.subplots_adjust(0.01,0.035,.99,.975,.01,0); fig.savefig(wy,dpi=dpi); plt.close(fig)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 110)
