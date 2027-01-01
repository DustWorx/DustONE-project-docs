// trasy.cpp — prowadzenie prostych sygnałów płytki ECU i HMI. Siatka 0,1 mm, warstwy 0 F, 1 In2, 2 B, 3 In3 (płaszczyzny masy In1 i In4 bez ścieżek); w HMI tylko 0 i 2, resztę zamyka trasy_wejscie.py.
// Metoda, trzy etapy: (1) A* z negocjacją zajętości: ścieżki mogą na siebie wchodzić za rosnącą karę; (2) wypychanie bez kolizji: brakujące połączenie idzie najtańszą trasą, połączenia, na które weszło, szukają nowej drogi
// (część prób zdejmuje wszystko w małej okolicy końca albo miejsca sporu), próba zostaje, gdy braków nie przybyło; (3) wygładzanie: każda sieć jeszcze raz przy zakazie kolizji, skręt najwyżej o 45 stopni.
// Każde połączenie ma jedną szerokość od środka pola do środka pola; kierunki 0/45/90 stopni; przelotka nigdy na polu lutowniczym: 0,5/0,2 mm (PRZELOTKA, OTWOR), a dla ścieżek od 0,35 mm szerokości 0,6/0,3 mm.
// Warstwa In2 prowadzi pionowo, In3 poziomo; jazda w poprzek kosztuje POPRZEK razy więcej.
// Kompilacja: g++ -O3 -march=native -std=c++17 -static -o trasy trasy.cpp
// Użycie: trasy wejscie.txt wyjscie.txt [ziarno] [limit_s etapu 1] [rundy wygładzania]; cały przebieg z nastawami: trasy_runda.sh. START i ZAPIS: stan na siatce, CZESC=1: stan niepełny, LIM2: czas etapu 2,
// SPORY=1: tylko wypisuje, które połączenia stoją na drodze brakującym, DOSTEP: pola bez miejsca na przelotkę, MAPY: mapy miejsca na pustej płytce
#include <set>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cmath>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <random>
#include <chrono>
#include <map>
#include <fstream>
#include <sstream>
#include <iostream>
#include <thread>
#include <atomic>
#include <mutex>
#include <deque>
using namespace std; typedef pair<double,double> P2; typedef long long ll;
const double G=0.1; double POPRZEK=getenv("POPRZEK")?atof(getenv("POPRZEK")):1.5; /* koszt jazdy w poprzek kierunku warstwy (In2 pionowo, In3 poziomo) */ const int NL=4; int NX,NY,NC; const int INF=1<<30;
const double DV=getenv("PRZELOTKA")?atof(getenv("PRZELOTKA")):.6,DO=getenv("OTWOR")?atof(getenv("OTWOR")):.3,RV=DV/2,CL=.15,WEB=.15,VMAX=.6; const int ND=8; const double DV2=.6,DO2=.3,RV2=DV2/2; /* przelotka ścieżek od 0,35 mm szerokości */
int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
struct St{int16_t v1,n1,v2,n2;}; vector<St> stat_[ND]; vector<St> vst[ND]; vector<int16_t> vown;
struct Klasa{double r,ex;}; vector<Klasa> K; struct Mapa{vector<vector<uint16_t>> occ,occM; vector<uint16_t> occV,occVx,occVm,occVd; /* occVd: zajętość dla przelotki 0,6 mm */ void start(size_t k,size_t LC,size_t NC,const vector<char>&uzM){occ.assign(k,vector<uint16_t>(LC,0));occM.assign(k,{});for(size_t q=0;q<k;q++)if(uzM[q])occM[q].assign(LC,0);occV.assign(NC,0);occVx=occVm=occVd=occV;}};
struct Swiat{Mapa GL,PO;vector<float> H,HV;}; Swiat S0; thread_local Swiat*SW=&S0;   // GL zajętość, PO pomocnicza (jedno połączenie), H i HV historia; każdy wątek etapu 2 ma własny stan
/* occM, occVm: część zajętości od połączeń masy (masa z masą nie koliduje, tylko przelotka z przelotką) */  vector<float> HST,HSV; /* koszt zabrania cudzego miejsca na przelotkę: przez ścieżkę i przez przelotkę */
struct Item{char t; int lay; double x,y,x2,y2,w; vector<P2> g; string op;};   // P pole, S odcinek, V przelotka, Z strefa
inline bool duza(double w){return w>=.35;} inline double rvs(double w){return duza(w)?RV2:RV;} /* przelotka zależy od szerokości ścieżki, nie od sieci */
struct Net{string name; double w,ex; int dom,tryb; double prio,kl[4],kv; bool masa()const{return name=="GND"||name=="GND_USB";}}; vector<Net> N;
struct Wezel{int l,x,y;};
struct Pol{vector<Wezel> p; double w; int kl; int s=-1,e=-1; char se=0,ee=0; bool plan=false; double koszt=0; int a=0,b=0,c=-1,d=-1;};   // a: składnik początku, b/c: składnik albo połączenie, do którego dochodzi, d: połączenie, z którego wychodzi; połączenie na siatce: s,e = numer elementu (skladniki), se/ee rodzaj końca
struct Jedn{int net; vector<vector<Item>> sk; vector<Pol> tr; bool ok=true; double koszt=0; int kol=0,opc=0; string klucz;}; vector<Jedn> J;
map<int,vector<P2>> plan; map<int,vector<uint8_t>> planB; vector<P2> kraw; double WYC[4]={1,0,0,.5}; /* BRZEG x0 x1 y odstęp: inny odstęp od krawędzi przy wycięciu (gniazdo USB w ECU) */
double dpo(double px,double py,double ax,double ay,double bx,double by){double dx=bx-ax,dy=by-ay,L=dx*dx+dy*dy,t=L>0?((px-ax)*dx+(py-ay)*dy)/L:0;t=t<0?0:t>1?1:t;return hypot(px-ax-t*dx,py-ay-t*dy);}
bool wsr(double x,double y,const vector<P2>&g){bool w=false;for(size_t i=0,j=g.size()-1;i<g.size();j=i++)if((g[i].second>y)!=(g[j].second>y)&&x<(g[j].first-g[i].first)*(y-g[i].second)/(g[j].second-g[i].second)+g[i].first)w=!w;return w;}
double dpw(double x,double y,const vector<P2>&g){double d=1e9;for(size_t i=0,j=g.size()-1;i<g.size();j=i++)d=min(d,dpo(x,y,g[j].first,g[j].second,g[i].first,g[i].second));return d;}
struct Kszt{int net,mask,typ; double cl[ND]; bool kap; double ax,ay,bx,by,r; vector<P2> g; double x0,y0,x1,y1;
  double d(double x,double y)const{return kap?dpo(x,y,ax,ay,bx,by)-r:(wsr(x,y,g)?-dpw(x,y,g):dpw(x,y,g));}}; vector<Kszt> KS;
void wst(St&s,int v,int n){ if(s.n1==n){if(v<s.v1)s.v1=v;return;} if(v<s.v1){s.v2=s.v1;s.n2=s.n1;s.v1=v;s.n1=n;}else if(s.n2==n||v<s.v2){if(v<s.v2){s.v2=v;s.n2=n;}}}
inline int obcy(const St&s,int n){return s.n1==n?s.v2:s.v1;}   // najmniejszy zapas (0,01 mm) do obcych kształtów
inline int C(int x,int y){return (y>>3)<<13|(x>>3)<<6|(y&7)<<3|(x&7);} inline int CX(int c){return (c>>6&127)<<3|(c&7);} inline int CY(int c){return c>>13<<3|(c>>3&7);}   // kafelki 8 x 8: sąsiednie punkty leżą blisko w pamięci
void buduj(){
  St z{(int16_t)lround(VMAX*100),-2,(int16_t)lround(VMAX*100),-3};
  for(int d=0;d<ND;d++){stat_[d].assign((size_t)NL*NC,z);vst[d].assign(NC,z);} vown.assign(NC,(int16_t)lround(VMAX*100));
  for(int y=0;y<NY;y++){double dal=0; for(int x=0;x<NX;x++){double X=x*G,Y=y*G; if(dal>0){dal-=G;continue;} double q=-1; if(wsr(X,Y,kraw)){q=dpw(X,Y,kraw);dal=q-VMAX-.5-G;q-=X>WYC[0]&&X<WYC[1]&&Y<WYC[2]?WYC[3]:.5;} /* 0,5 mm od krawędzi; dal: tyle mm w prawo krawędź na pewno nie przeszkadza */ if(q<VMAX)for(int d=0;d<ND;d++){for(int l=0;l<NL;l++)wst(stat_[d][l*NC+C(x,y)],lround(q*100),-1);wst(vst[d][C(x,y)],lround(q*100),-1);}}}
  for(auto&k:KS){double m=0;for(int d=0;d<ND;d++)m=max(m,k.cl[d]); m+=VMAX+.05;
    int xa=max(0,(int)floor((k.x0-m)/G)),xb=min(NX-1,(int)ceil((k.x1+m)/G)),ya=max(0,(int)floor((k.y0-m)/G)),yb=min(NY-1,(int)ceil((k.y1+m)/G));
    for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){double q=k.d(x*G,y*G)-.0049; if(q>m)continue;
      for(int d=0;d<ND;d++){int v=(int)floor((q-k.cl[d])*100+.5); if(v>=VMAX*100)continue; if(v<-300)v=-300;
        if(!(k.typ&48))for(int l=0;l<NL;l++)if(k.mask>>l&1)wst(stat_[d][l*NC+C(x,y)],v,k.net);
        if(!(k.typ&40))wst(vst[d][C(x,y)],v,k.net);}
      if(k.typ&32){int v=(int)floor((q-.25)*100+.5)+(int)lround(RV*100);if(v<vown[C(x,y)])vown[C(x,y)]=max(v,-300);} /* otwór: także własna przelotka co najmniej 0,25 mm od niego */
      if(k.typ&1){int v=(int)floor((q-WEB)*100+.5); static const bool WP=getenv("WPOLU"); if(WP&&q<=-RV+.012)v=(int)lround(VMAX*100); /* WPOLU: przelotka w całości w polu, tylko dla przelotek wypełnianych i zakrywanych miedzią */ if(v<vown[C(x,y)])vown[C(x,y)]=max(v,-300);}}}
  for(auto&p:plan){auto&b=planB[p.first];b.assign(NC,0);for(int y=0;y<NY;y++)for(int x=0;x<NX;x++)if(wsr(x*G,y*G,p.second)&&dpw(x*G,y*G,p.second)>.5)b[C(x,y)]=1;}
}
// stemplowanie kapsuły: +-1 w każdej komórce bliżej niż R od odcinka
template<class F> void kapsula(double ax,double ay,double bx,double by,double R,F f){
  double L=hypot(bx-ax,by-ay),ux=L>0?(bx-ax)/L:1,uy=L>0?(by-ay)/L:0; int ya=max(0,(int)ceil((min(ay,by)-R)/G)),yb=min(NY-1,(int)floor((max(ay,by)+R)/G));
  for(int j=ya;j<=yb;j++){double y=j*G,lo=1e9,hi=-1e9; for(int k=0;k<2;k++){double cx=k?bx:ax,cy=k?by:ay,h=R*R-(y-cy)*(y-cy);if(h>=0){h=sqrt(h);lo=min(lo,cx-h);hi=max(hi,cx+h);}}
    if(L>0){double a=-1e9,b=1e9; auto w=[&](double c,double d0,double mn,double mx){if(fabs(c)<1e-9){if(d0<mn||d0>mx){a=1;b=0;}return;}double p=(mn-d0)/c,q=(mx-d0)/c;if(p>q)swap(p,q);a=max(a,p);b=min(b,q);};
      w(ux,(y-ay)*uy-ax*ux,0,L); w(-uy,(y-ay)*ux+ax*uy,-R,R); if(a<=b){lo=min(lo,a);hi=max(hi,b);}}
    if(lo>hi)continue; int xa=max(0,(int)ceil(lo/G-1e-9)),xb=min(NX-1,(int)floor(hi/G+1e-9)); for(int x=xa;x<=xb;x++)f(C(x,j));}}
void stempel(Mapa&A,const Pol&p,double ex,int zn,bool masa){ auto&occ=A.occ;auto&occM=A.occM;auto&occV=A.occV;auto&occVx=A.occVx;auto&occVm=A.occVm;
  auto seg=[&](int l,double ax,double ay,double bx,double by,double r,bool via){
    for(size_t k=0;k<K.size();k++){double R=K[k].r+r+CL+max(K[k].ex,ex)-.0001; kapsula(ax,ay,bx,by,R,[&](int c){if(via)for(int q=0;q<NL;q++)occ[k][q*NC+c]+=zn;else occ[k][l*NC+c]+=zn;}); if(masa&&occM[k].size())kapsula(ax,ay,bx,by,R,[&](int c){if(via)for(int q=0;q<NL;q++)occM[k][q*NC+c]+=zn;else occM[k][l*NC+c]+=zn;});} if(masa&&!via)kapsula(ax,ay,bx,by,RV+r+CL+ex-.0001,[&](int c){occVm[c]+=zn;});
    kapsula(ax,ay,bx,by,RV+r+CL+ex-.0001,[&](int c){occV[c]+=zn;}); kapsula(ax,ay,bx,by,RV+r+CL+max(ex,.15)-.0001,[&](int c){occVx[c]+=zn;}); kapsula(ax,ay,bx,by,RV2+r+CL+ex-.0001,[&](int c){A.occVd[c]+=zn;});}; const double rvw=rvs(p.w);
  for(size_t i=0;i+1<p.p.size();i++){auto&a=p.p[i],&b=p.p[i+1]; if(a.l==b.l)seg(a.l,a.x*G,a.y*G,b.x*G,b.y*G,p.w/2,false); else seg(0,a.x*G,a.y*G,a.x*G,a.y*G,rvw,true);}
  if(p.plan){auto&a=p.p.back();seg(0,a.x*G,a.y*G,a.x*G,a.y*G,rvw,true);}}
void zdejmij(Jedn&j,int zn,Mapa*M=nullptr){Mapa&A=M?*M:SW->GL;for(auto&p:j.tr)stempel(A,p,N[j.net].ex,zn,N[j.net].masa());}
// ---- A* ----
int warstwa1(int mask){for(int l=0;l<NL;l++)if(mask>>l&1)return l;return 0;}
struct Stan{int g; uint16_t ep,par;};   // par: bity 0-3 kierunek poprzedni, 4-5 warstwa poprzednia, 6 przelotka, 7 początek, 8-11 własny kierunek (tryb szybki)
int HX,HY; const int HK=4; double PRES=5; thread_local double MP=1; /* mnożnik kary za cudzą ścieżkę, losowany dla każdej próby */ bool TWARDO=false,KIER=false; /* KIER: stan z kierunkiem (wygładzanie); bez niego jeden stan na punkt, szybciej */ double WAGA=getenv("WAGA")?atof(getenv("WAGA")):1.35; int HSZ=getenv("HSZ")?atoi(getenv("HSZ")):0; int TURN=25,VIA=getenv("VIA")?atoi(getenv("VIA")):260,BLISKO=6; /* WAGA: mnożnik oszacowania drogi, przy wygładzaniu 1 */
struct Szuk{ vector<Stan> bb; vector<vector<int>> kb; vector<size_t> cele; vector<Stan> gg; uint16_t ep=0; vector<int> cel; vector<uint16_t> cels; vector<int8_t> celd; vector<int> hc; vector<vector<int>> kub; ll EKSP=0; size_t kmax=0;
void start(bool kier){size_t LC=(size_t)NL*NC;gg.assign(kier?LC*9:LC,{INF,0,0});cel.assign(LC,0);cels.assign(LC,0);bb.assign(LC,{INF,0,0});kb.assign(4000,{});celd.assign(LC,-1);hc.assign(HX*HY,0);kub.resize(200000);}
void nowy(){if(++ep==0){for(auto&s:gg)s.ep=0;for(auto&s:bb)s.ep=0;fill(cels.begin(),cels.end(),0);ep=1;}}
void znacz(const vector<Item>&T,int baza,double w,int net,int dom){   // komórki docelowe
  cele.clear(); int nr=baza; auto z=[&](int l,int x,int y,int d){if(x<0||y<0||x>=NX||y>=NY)return;size_t c=(size_t)l*NC+C(x,y);if(cels[c]!=ep){cels[c]=ep;cele.push_back(c);cel[c]=nr;celd[c]=d;int h=(y/HK)*HX+x/HK;hc[h]=0;}};
  for(auto&t:T){ if(t.t=='P'||t.t=='V'){for(int l=0;l<NL;l++)if(t.lay>>l&1)z(l,lround(t.x/G),lround(t.y/G),-1);}
    else if(t.t=='S'){int l=warstwa1(t.lay);double L=hypot(t.x2-t.x,t.y2-t.y);int n=max(1,(int)lround(max(fabs(t.x2-t.x),fabs(t.y2-t.y))/G));int d=-1;if(L>.05){double a=atan2(t.y2-t.y,t.x2-t.x);d=((int)lround(a/.7853981634)+8)%4;}
      for(int i=0;i<=n;i++){double x=t.x+(t.x2-t.x)*i/n,y=t.y+(t.y2-t.y)*i/n;z(l,lround(x/G),lround(y/G),(i==0||i==n)?-1:d);}}
    else if(t.t=='Z'){int l=warstwa1(t.lay);double x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(auto&q:t.g){x0=min(x0,q.first);x1=max(x1,q.first);y0=min(y0,q.second);y1=max(y1,q.second);}
      for(int y=ceil(y0/G);y<=y1/G;y++)for(int x=ceil(x0/G);x<=x1/G;x++)if(wsr(x*G,y*G,t.g)&&dpw(x*G,y*G,t.g)>=w/2+.05)z(l,x,y,-1);}
    nr++;}}
void dt(){ // zgrubna odległość do celu (dolne ograniczenie)
  for(int y=0;y<HY;y++)for(int x=0;x<HX;x++){int&c=hc[y*HX+x];if(x)c=min(c,hc[y*HX+x-1]+10*HK);if(y){c=min(c,hc[(y-1)*HX+x]+10*HK);if(x)c=min(c,hc[(y-1)*HX+x-1]+14*HK);if(x+1<HX)c=min(c,hc[(y-1)*HX+x+1]+14*HK);}}
  for(int y=HY-1;y>=0;y--)for(int x=HX-1;x>=0;x--){int&c=hc[y*HX+x];if(x+1<HX)c=min(c,hc[y*HX+x+1]+10*HK);if(y+1<HY){c=min(c,hc[(y+1)*HX+x]+10*HK);if(x)c=min(c,hc[(y+1)*HX+x-1]+14*HK);if(x+1<HX)c=min(c,hc[(y+1)*HX+x+1]+14*HK);}}}
bool szukaj(int net,int kl,double w,const vector<Item>&S,const vector<Item>*T,bool pln,Pol&o){
  auto&occ=SW->GL.occ;auto&occM=SW->GL.occM;auto&occV=SW->GL.occV;auto&occVx=SW->GL.occVx;auto&occVm=SW->GL.occVm;auto&H=SW->H;auto&HV=SW->HV;
  auto&n=N[net]; int dom=n.dom; nowy(); fill(hc.begin(),hc.end(),INF/4); if(T){znacz(*T,0,w,net,dom);dt();} auto*B=pln?&planB[net]:nullptr;
  int rr=lround(w*50),rv=lround(rvs(w)*100),bl=rr+15; auto&oc=occ[kl]; auto&om=occM[kl]; auto&oV=duza(w)?SW->GL.occVd:n.ex>.1?occVx:occV; auto&sd=stat_[dom]; auto&vd=vst[dom]; size_t cur=0; for(size_t i=0;i<=min(kmax,kub.size()-1);i++)kub[i].clear(); kmax=0; ll ile=0; const int KU=4; const bool gm=n.masa(); static const int SI=getenv("SIATKA")?atoi(getenv("SIATKA")):0,SK=getenv("SKOSZT")?atoi(getenv("SKOSZT")):20;   // wyjścia: przelotki chętniej na siatce SI x 0,1 mm, żeby między nimi zostały równe przejścia
  int kstep[4][8]; for(int l=0;l<4;l++)for(int d=0;d<8;d++)kstep[l][d]=lround((d&1?14.1:10)*n.kl[l]*((l==1&&(d==0||d==4))||(l==3&&(d==2||d==6))?POPRZEK:(l==1||l==3)&&(d&1)?1.12:1));
  double kmin=1e9;for(int l=0;l<4;l++)kmin=min(kmin,n.kl[l]);
  // okolica celu: krótkie szukanie wstecz (do NKULA punktów) podaje dokładny koszt dojścia; poza okolicą trzeba zapłacić co najmniej koszt jej brzegu, np. odsunięcie ścieżek, które zamknęły pole
  static const int NKULA=getenv("NKULA")?atoi(getenv("NKULA")):30000; int bC=0,bR=0; auto grub=[&](int c){return (int)(hc[(CY(c)/HK)*HX+CX(c)/HK]*kmin);};
  if(T&&NKULA){ size_t cu=0,bm=0; for(auto&q:kb)if(q.size())q.clear(); auto pb=[&](size_t lc,int g){auto&q=bb[lc];if(q.ep==ep&&q.g<=g)return;q={g,ep,0};size_t f=g/KU;if(f>=kb.size()){if(f>400000)return;kb.resize(f+4000);}kb[f].push_back((int)lc);if(f>bm)bm=f;};
    for(size_t c:cele)pb(c,0); int nb=0; while(true){while(cu<=bm&&kb[cu].empty())cu++; if(cu>bm){bC=INF/4;break;} size_t lc=kb[cu].back();kb[cu].pop_back(); auto&q0=bb[lc]; int g=q0.g; if(q0.par||(size_t)g/KU<cu)continue; q0.par=1; if(++nb>NKULA){bC=g;break;}
      int l=lc/NC,c=lc%NC,x=CX(c),y=CY(c); bR=max(bR,grub(c)); int v=obcy(sd[lc],net),o1=oc[lc]-(gm?om[lc]:0); bool wol=v>=rr&&!(TWARDO&&o1); int wej=(v<bl?BLISKO:0)+(int)(H[lc]+HST[c]+o1*PRES*MP);
      if(wol)for(int e=0;e<8;e++){int X=x-DX[e],Y=y-DY[e];if(X<0||Y<0||X>=NX||Y>=NY)continue;size_t c2=(size_t)l*NC+C(X,Y);if(obcy(sd[c2],net)<rr)continue;pb(c2,g+kstep[l][e]+wej);}
      int o2=oV[c]-(gm?occVm[c]:0); if(wol&&obcy(vd[c],net)>=rv&&vown[c]>=rv&&!(TWARDO&&o2)){int kv=(int)(VIA*n.kv)+(int)(HV[c]+HSV[c]+o2*PRES*MP*10);for(int q=0;q<NL;q++)if(q!=l&&obcy(sd[(size_t)q*NC+c],net)>=rr)pb((size_t)q*NC+c,g+kv);}}}
  auto hh=[&](size_t lc){if(!T)return 0;int c=lc%NC,h=grub(c); if(NKULA){if(h<=bR){auto&q=bb[lc];if(q.ep==ep&&q.par)return q.g;return bC;}return bC+(int)((h-bR)*WAGA);} h-=14*HK;return h>0?(int)(h*WAGA):0;};
  const bool KR=KIER; auto st=[&](size_t lc,int e){return KR?lc*9+e:lc;}; auto push=[&](size_t lc,int e,int g,uint16_t par){size_t s=st(lc,e);par|=e<<8;auto&q=gg[s];if(q.ep==ep&&q.g<=g)return;q={g,ep,par};size_t f=(g+hh(lc))/KU;if(f>=kub.size()){if(f>2000000)return;kub.resize(f+20000);}kub[f].push_back((int)s);if(f>kmax)kmax=f;if(f<cur)cur=f;};
  vector<pair<size_t,int>> zr; {int nr=0;for(auto&t:S){auto z=[&](int l,int x,int y){zr.push_back({(size_t)l*NC+C(x,y),nr});}; 
      if(t.t=='P'||t.t=='V'){for(int l=0;l<NL;l++)if(t.lay>>l&1)z(l,lround(t.x/G),lround(t.y/G));}
      else if(t.t=='S'){int l=warstwa1(t.lay),m=max(1,(int)lround(max(fabs(t.x2-t.x),fabs(t.y2-t.y))/G));for(int i=0;i<=m;i++)z(l,lround((t.x+(t.x2-t.x)*i/m)/G),lround((t.y+(t.y2-t.y)*i/m)/G));}
      else if(t.t=='Z'){int l=warstwa1(t.lay);double x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(auto&q:t.g){x0=min(x0,q.first);x1=max(x1,q.first);y0=min(y0,q.second);y1=max(y1,q.second);}for(int y=ceil(y0/G);y<=y1/G;y+=2)for(int x=ceil(x0/G);x<=x1/G;x+=2)if(wsr(x*G,y*G,t.g)&&dpw(x*G,y*G,t.g)>=w/2+.05)z(l,x,y);} nr++;}}
  for(auto&z:zr)push(z.first,8,0,128);
  size_t kon=0; int kk=INF;   // najlepsze znalezione zakończenie: koszt i stan
  while(true){while(cur<kub.size()&&kub[cur].empty())cur++; if(cur>=kub.size()||cur*KU>=(size_t)kk)break; int s=kub[cur].back();kub[cur].pop_back(); size_t lc=KR?s/9:s; int d=KR?s%9:gg[s].par>>8&15; int l=lc/NC,c=lc%NC,g=gg[s].g; if((size_t)(g+hh(lc))/KU<cur)continue; if(++ile>40000000)break;
    if(T&&cels[lc]==ep){int td=celd[lc],dop=0;if(td>=0&&d<8){int q=abs(d%4-td);q=min(q,4-q);dop=q==2?0:q==1?35:10;} if(g+dop<kk){kk=g+dop;kon=s;} continue;}   // dojście do własnej ścieżki pod kątem 45 stopni kosztuje
    int x=CX(c),y=CY(c); bool moznaV=obcy(vd[c],net)>=rv&&vown[c]>=rv; int o2=oV[c]-(gm?occVm[c]:0); if(TWARDO&&o2)moznaV=false; int kv=(int)(HV[c]+HSV[c]+o2*PRES*MP*10); if(pln&&SI)kv+=(x%SI?SK:0)+(y%SI?SK:0);
    if(pln&&moznaV&&(*B)[c]&&g+60+kv<kk){kk=g+60+kv;kon=s;}
    for(int e=0;e<8;e++){ int sk=0; if(d<8){int q=abs(e-d);q=min(q,8-q);if(q>(KR?1:2))continue;sk=q*TURN;}
      int X=x+DX[e],Y=y+DY[e]; if(X<0||Y<0||X>=NX||Y>=NY)continue; size_t c2=(size_t)l*NC+C(X,Y); int v=obcy(sd[c2],net); if(v<rr)continue; int o1=oc[c2]-(gm?om[c2]:0); if(TWARDO&&o1)continue;
      push(c2,e,g+kstep[l][e]+sk+(v<bl?BLISKO:0)+(int)(H[c2]+HST[C(X,Y)]+o1*PRES*MP),(uint16_t)(d|l<<4));}
    if(moznaV&&!(gg[s].par&64))for(int q=0;q<NL;q++)if(q!=l){size_t c2=(size_t)q*NC+c; if(obcy(sd[c2],net)<rr)continue; int o1=oc[c2]-(gm?om[c2]:0); if(TWARDO&&o1)continue; push(c2,8,g+(int)(VIA*n.kv)+kv,(uint16_t)(d|l<<4|64));}}
  EKSP+=ile; if(kk==INF)return false;
  vector<Wezel> r; size_t s=kon; while(true){size_t lc=KR?s/9:s;int l=lc/NC,c=lc%NC,d=KR?s%9:gg[s].par>>8&15;r.push_back({l,CX(c),CY(c)}); int q=gg[s].par; if(q&128)break; int pd=q&15,pl=q>>4&3;
    s=st(q&64?(size_t)pl*NC+c:(size_t)pl*NC+C(CX(c)-DX[d],CY(c)-DY[d]),pd); if(r.size()>30000)return false;}
  reverse(r.begin(),r.end()); o=Pol(); o.w=w;o.kl=kl;o.koszt=kk;o.plan=pln;
  {size_t lc=(size_t)r[0].l*NC+C(r[0].x,r[0].y);for(auto&z:zr)if(z.first==lc){o.s=z.second;break;}} if(T){size_t lc=(size_t)r.back().l*NC+C(r.back().x,r.back().y);o.e=cel[lc];}
  for(auto&q:r){size_t m=o.p.size(); if(m>=2&&o.p[m-1].l==o.p[m-2].l&&q.l==o.p[m-1].l){int ax=o.p[m-1].x-o.p[m-2].x,ay=o.p[m-1].y-o.p[m-2].y,bx=q.x-o.p[m-1].x,by=q.y-o.p[m-1].y; auto sg=[](int v){return (v>0)-(v<0);}; if(sg(ax)==sg(bx)&&sg(ay)==sg(by)){o.p[m-1]=q;continue;}} o.p.push_back(q);}
  return true;}
};
int klasa(double w,double ex){for(size_t k=0;k<K.size();k++)if(fabs(K[k].r-w/2)<1e-6&&fabs(K[k].ex-ex)<1e-6)return k; fprintf(stderr,"brak klasy %.2f %.2f\n",w,ex);exit(2);}
void jakoElementy(const Pol&p,vector<Item>&T){for(size_t i=0;i+1<p.p.size();i++){auto&a=p.p[i],&b=p.p[i+1];Item t;t.w=p.w;t.x=a.x*G;t.y=a.y*G;t.x2=b.x*G;t.y2=b.y*G;if(a.l==b.l){t.t='S';t.lay=1<<a.l;}else{t.t='V';t.lay=15;}T.push_back(t);} if(p.plan){Item t;t.t='V';t.lay=15;t.x=p.p.back().x*G;t.y=p.p.back().y*G;t.w=DV;T.push_back(t);}}
double szer(const vector<Item>&S,double w){double m=0;for(auto&t:S){if(t.t=='Z'||t.t=='V'||t.t=='S')return w;m=max(m,t.w);}return min(m,w);}   // pole węższe niż ścieżka: cała ścieżka w szerokości pola
double zaokr(double w){double b=.15;for(auto&k:K)if(2*k.r<=w+.005&&2*k.r>b)b=2*k.r;return b;}
bool prowadz(Jedn&j,Szuk&Z,bool calosc=true,mt19937*los=nullptr){ // los: jedno połączenie, składnik wybrany losowo // drzewo: od największego składnika, kolejno najbliższe; calosc=false: zostają połączenia bez kolizji
  auto&n=N[j.net]; if(calosc)j.tr.clear(); j.ok=true; if(n.tryb==2){j.tr.clear();Pol p;double w=zaokr(szer(j.sk[0],n.w));if(!Z.szukaj(j.net,klasa(w,n.ex),w,j.sk[0],nullptr,true,p)){j.ok=false;return false;}j.tr.push_back(p);j.koszt=p.koszt;return true;}
  int m=j.sk.size(); vector<int> r(m);for(int i=0;i<m;i++)r[i]=i; auto fi=[&](int i){while(r[i]!=i)i=r[i]=r[r[i]];return i;}; vector<int> wl(j.tr.size()); for(size_t i=0;i<j.tr.size();i++){auto&p=j.tr[i];r[fi(p.a)]=fi(p.c>=0?j.tr[p.c].a:p.b);}
  auto odl=[&](const vector<Item>&A,const vector<Item>&B){double d=1e9;for(auto&a:A)for(auto&b:B)d=min(d,b.t=='S'?dpo(a.x,a.y,b.x,b.y,b.x2,b.y2):hypot(a.x-b.x,a.y-b.y));return d;};
  while(true){ // T: część z największym składnikiem (0); szukamy najbliższej innej części
    vector<Item> T; vector<pair<int,int>> ow; auto daj=[&](int kor,vector<Item>&T,vector<pair<int,int>>&ow){for(int i=0;i<m;i++)if(fi(i)==kor)for(auto&t:j.sk[i]){T.push_back(t);ow.push_back({i,-1});} for(size_t i=0;i<j.tr.size();i++)if(fi(j.tr[i].a)==kor){size_t k=T.size();jakoElementy(j.tr[i],T);for(;k<T.size();k++)ow.push_back({j.tr[i].a,(int)i});}};
    int k0=fi(0),bi=-1;double bd=1e18; if(los){ // losowy składnik, cel: wszystkie pozostałe części sieci
      vector<int> R;for(int i=0;i<m;i++)if(fi(i)==i)R.push_back(i); if(R.size()<2)break; bi=R[(*los)()%R.size()]; for(int q:R)if(q!=bi)daj(q,T,ow); } else {daj(k0,T,ow); for(int i=0;i<m;i++)if(fi(i)==i&&i!=k0){vector<Item> A;vector<pair<int,int>> oa;daj(i,A,oa);double d=odl(A,T);if(d<bd){bd=d;bi=i;}} if(bi<0)break;}
    vector<Item> A;vector<pair<int,int>> oa;daj(bi,A,oa); Pol p; double w=zaokr(szer(A,n.w)); if(m==2)w=min(w,zaokr(szer(j.sk[0],n.w)));
    if(!Z.szukaj(j.net,klasa(w,n.ex),w,A,&T,false,p)){j.ok=false;return false;} // początek na własnej ścieżce: zapisany jako koniec odwrotny
    if(oa[p.s].second>=0&&ow[p.e].second<0){reverse(p.p.begin(),p.p.end());swap(p.s,p.e);p.a=ow[p.s].first;p.b=oa[p.e].first;p.c=oa[p.e].second;} else {p.a=oa[p.s].first;p.b=ow[p.e].first;p.c=ow[p.e].second; p.d=oa[p.s].second;}
    r[bi]=k0; j.tr.push_back(p); if(los)break;}
  j.koszt=0;for(auto&p:j.tr)j.koszt+=p.koszt; return true;}
void usunKolizyjne(Jedn&j,const vector<char>&zle){ // razem z połączeniami, które się na nich opierają
  vector<char> u(zle); bool zm=true; while(zm){zm=false;for(size_t i=0;i<j.tr.size();i++)if(!u[i]&&((j.tr[i].c>=0&&u[j.tr[i].c])||(j.tr[i].d>=0&&u[j.tr[i].d]))){u[i]=1;zm=true;}} vector<int> nr(j.tr.size(),-1);vector<Pol> o;for(size_t i=0;i<j.tr.size();i++)if(!u[i]){nr[i]=o.size();o.push_back(j.tr[i]);} for(auto&p:o){if(p.c>=0)p.c=nr[p.c];if(p.d>=0)p.d=nr[p.d];} j.tr=o;}
FILE*KOLF=nullptr;   // zapis miejsc kolizji: warstwa x y sieć
int kolizje(Jedn&j,bool hist,double hi,vector<char>*zle=nullptr,Mapa*Mp=nullptr){ Mapa&A=Mp?*Mp:SW->GL; auto&H=SW->H;auto&HV=SW->HV; // zakłada, że jednostka jest zdjęta ze stempli
  auto&occ=A.occ;auto&occM=A.occM;auto&occV=A.occV;auto&occVx=A.occVx;auto&occVm=A.occVm;
  int k=0,nr=0; if(zle)zle->assign(j.tr.size(),0); auto&oV0=N[j.net].ex>.1?occVx:occV; const bool M=N[j.net].masa(); for(auto&p:j.tr){int k0=k;auto&oV=duza(p.w)?A.occVd:oV0;auto via=[&](int x,int y){int c=C(x,y);if(oV[c]-(M?occVm[c]:0)){k++;if(KOLF)fprintf(KOLF,"4 %d %d %s\n",x,y,N[j.net].name.c_str());if(hist)for(int q=-HSZ;q<=HSZ;q++)for(int s=-HSZ;s<=HSZ;s++)if(x+q>=0&&x+q<NX&&y+s>=0&&y+s<NY)HV[C(x+q,y+s)]+=hi*8;}};
    for(size_t i=0;i+1<p.p.size();i++){auto a=p.p[i],b=p.p[i+1];if(a.l!=b.l){via(a.x,a.y);continue;}int m=max(abs(b.x-a.x),abs(b.y-a.y)),sx=(b.x>a.x)-(b.x<a.x),sy=(b.y>a.y)-(b.y<a.y);for(int q=0;q<=m;q++){size_t c=(size_t)a.l*NC+C(a.x+sx*q,a.y+sy*q);if(occ[p.kl][c]-(M?occM[p.kl][c]:0)){k++;if(KOLF)fprintf(KOLF,"%d %d %d %s\n",a.l,a.x+sx*q,a.y+sy*q,N[j.net].name.c_str());if(hist){int cx=a.x+sx*q,cy=a.y+sy*q;for(int u=-HSZ;u<=HSZ;u++)for(int s=-HSZ;s<=HSZ;s++)if(cx+u>=0&&cx+u<NX&&cy+s>=0&&cy+s<NY)H[(size_t)a.l*NC+C(cx+u,cy+s)]+=hi;}}}}
    if(p.plan)via(p.p.back().x,p.p.back().y); if(zle&&k>k0)(*zle)[nr]=1; nr++;}
  return k;}
// ---- dokładna geometria ----
struct Seg{int net,l;P2 a,b;double w;}; /* koniec ścieżki */ struct Via{int net;P2 p;double w;};
P2 przetnij(P2 a,P2 u,P2 b,P2 v,bool&ok){double d=u.first*v.second-u.second*v.first;ok=fabs(d)>1e-6;if(!ok)return a;double t=((b.first-a.first)*v.second-(b.second-a.second)*v.first)/d;return {a.first+t*u.first,a.second+t*u.second};}
void oktal(vector<P2>&o,P2 b){P2 a=o.back();double dx=b.first-a.first,dy=b.second-a.second,m=min(fabs(dx),fabs(dy));if(m>1e-6&&fabs(fabs(dx)-fabs(dy))>1e-6){double sx=copysign(m,dx),sy=copysign(m,dy);o.push_back({a.first+sx,a.second+sy});}o.push_back(b);}
void dokladnie(Jedn&j,vector<Seg>&S,vector<Via>&V){ vector<Seg> wl; for(auto&s:j.sk)for(auto&t:s)if(t.t=='S')wl.push_back({j.net,warstwa1(t.lay),{t.x,t.y},{t.x2,t.y2},t.w});
  bool wPolu=false; auto pkt=[&](const Wezel&w,P2 kier)->P2{ wPolu=false; // dokładny punkt końca: środek pola/przelotki albo punkt na własnej ścieżce
    double x=w.x*G,y=w.y*G; for(auto&s:j.sk)for(auto&t:s)if((t.t=='P'||t.t=='V')&&(t.lay>>w.l&1)&&fabs(t.x-x)<.0501&&fabs(t.y-y)<.0501){wPolu=true;return {t.x,t.y};}
    double bd=.12;P2 r{x,y};for(auto&s:wl)if(s.l==w.l){double d=dpo(x,y,s.a.first,s.a.second,s.b.first,s.b.second);if(d<bd){P2 u{s.b.first-s.a.first,s.b.second-s.a.second};bool ok;P2 q=przetnij({x,y},kier,s.a,u,ok);if(ok&&hypot(q.first-x,q.second-y)<.15&&dpo(q.first,q.second,s.a.first,s.a.second,s.b.first,s.b.second)<1e-4){bd=d;r=q;} else {double L=u.first*u.first+u.second*u.second,t=L>0?((x-s.a.first)*u.first+(y-s.a.second)*u.second)/L:0;t=t<0?0:t>1?1:t;bd=d;r={s.a.first+t*u.first,s.a.second+t*u.second};}}} return r;};
  for(auto&p:j.tr){size_t i=0;while(i<p.p.size()){size_t k=i;while(k+1<p.p.size()&&p.p[k+1].l==p.p[i].l)k++; // odcinek łamanej na jednej warstwie
      vector<P2> q;for(size_t a=i;a<=k;a++)q.push_back({p.p[a].x*G,p.p[a].y*G}); if(k>i){
        auto kon=[&](bool pocz){int m=q.size();P2 a=pocz?q[0]:q[m-1],b=pocz?q[1]:q[m-2];P2 u{b.first-a.first,b.second-a.second};P2 e=pkt(p.p[pocz?i:k],u);double ox=e.first-a.first,oy=e.second-a.second;if(hypot(ox,oy)<1e-6)return; if(wPolu){if(pocz)q.insert(q.begin(),e);else q.push_back(e);return;} /* odcinek do 0,07 mm w całości w polu; ścieżka zostaje na siatce, więc odstępy się nie zmieniają */
          if(m>=3){P2 c=pocz?q[2]:q[m-3];P2 v{c.first-b.first,c.second-b.second};bool ok;P2 r=przetnij(e,u,b,v,ok);double t=(r.first-b.first)*v.first+(r.second-b.second)*v.second,L=v.first*v.first+v.second*v.second,f=(r.first-e.first)*u.first+(r.second-e.second)*u.second;if(ok&&t<L*.9&&f>0){if(pocz){q[0]=e;q[1]=r;}else{q[m-1]=e;q[m-2]=r;}return;}}
          vector<P2> z{e};oktal(z,a); if(pocz){vector<P2> n(z);n.insert(n.end(),q.begin()+1,q.end());q=n;}else{reverse(z.begin(),z.end());vector<P2> n(q.begin(),q.end()-1);n.insert(n.end(),z.begin(),z.end());q=n;}};
        if(i==0)kon(true); if(k+1==p.p.size()&&!p.plan)kon(false);
        for(size_t a=0;a+1<q.size();a++)if(hypot(q[a].first-q[a+1].first,q[a].second-q[a+1].second)>1e-6){Seg s{j.net,p.p[i].l,q[a],q[a+1],p.w};S.push_back(s);wl.push_back(s);}}
      if(k+1<p.p.size())V.push_back({j.net,{p.p[k].x*G,p.p[k].y*G},p.w}); i=k+1;}
    if(p.plan)V.push_back({j.net,{p.p.back().x*G,p.p.back().y*G},p.w});}}
// ---- dostęp: czy każde pole ma w zasięgu 2,5 mm własne miejsce na przelotkę (przy samej miedzi ręcznej i polach, bez ścieżek) ----
void mapy(const string&k){ // MAPY=katalog/: gdzie na pustej płytce mieści się przelotka (przelotki.txt) i środek ścieżki 0,15 mm na F i B (f.txt, b.txt); wejście dla trasy_wyjscia.py
  for(int q=0;q<3;q++){FILE*m=fopen((k+(q==0?"przelotki.txt":q==1?"f.txt":"b.txt")).c_str(),"w");for(int y=0;y<NY;y++){for(int x=0;x<NX;x++)fputc((q==0?(obcy(vst[0][C(x,y)],-1)>=lround(RV*100)&&vown[C(x,y)]>=lround(RV*100)):obcy(stat_[0][(size_t)(q==1?0:2)*NC+C(x,y)],-1)>=8)?'1':'0',m);fputc(10,m);}fclose(m);}}
void dostep(FILE*g,double beta=0){ struct Pole{int j,s;string op;double x,y;int l;vector<int> c;bool ma=false;int naj=0;}; vector<Pole> Q; const int R=25; vector<int> pop(NC,0);
  for(size_t a=0;a<J.size();a++)for(size_t s=0;s<J[a].sk.size();s++){auto&S=J[a].sk[s]; bool v=false;for(auto&t:S)if(t.t=='V'||(t.t=='P'&&t.lay==15))v=true; if(v)continue; Pole q;q.j=a;q.s=s;int net=J[a].net,dom=N[net].dom,rv=lround(rvs(N[net].w)*100); vector<char> byl(NC,0); 
      for(auto&t:S)if(t.t=='P'||t.t=='Z'){int l=warstwa1(t.lay);double w=t.t=='P'?min(N[net].w,t.w):N[net].w;int rr=lround(max(.075,w/2)*100); if(t.t=='P'&&q.op.empty()){q.op=t.op;q.x=t.x;q.y=t.y;q.l=l;} int x0=lround(t.x/G),y0=lround(t.y/G); vector<int> st{C(x0,y0)}; vector<char> b2(NC,0); b2[st[0]]=1;
          while(st.size()){int c=st.back();st.pop_back();int x=CX(c),y=CY(c); if(!byl[c]&&obcy(vst[dom][c],net)>=rv&&vown[c]>=rv){byl[c]=1;q.c.push_back(c);} for(int e=0;e<8;e++){int X=x+DX[e],Y=y+DY[e];if(X<0||Y<0||X>=NX||Y>=NY||abs(X-x0)>R||abs(Y-y0)>R)continue;int c2=C(X,Y);if(b2[c2]||obcy(stat_[dom][(size_t)l*NC+c2],net)<rr)continue;b2[c2]=1;st.push_back(c2);}}}
      if(q.op.empty())continue; q.naj=q.c.size(); for(int c:q.c)pop[c]++; Q.push_back(q);}
  if(beta>0){ vector<float> s(NC,0); for(auto&q:Q)if(q.c.size())for(int c:q.c)s[c]+=beta/max<size_t>(q.c.size(),12); double RT=RV+.075+CL; // pole z k miejscami: każde warte 1/k
    for(int c=0;c<NC;c++)if(s[c]>0){int x=CX(c),y=CY(c);float v=s[c];kapsula(x*G,y*G,x*G,y*G,RV*2+CL,[&](int d){HSV[d]+=v;});kapsula(x*G,y*G,x*G,y*G,RT,[&](int d){HST[d]+=v/8;});} return; }
  // przydział: najpierw pole z najmniejszą liczbą miejsc; miejsce, które zabiera najmniej innym
  vector<char> zaj(NC,0); int bez=0; const double RR=DV+CL-.001; vector<char> zr(Q.size(),0);
  for(size_t k=0;k<Q.size();k++){int bi=-1,bn=1<<30;for(size_t i=0;i<Q.size();i++)if(!zr[i]){int n=0;for(int c:Q[i].c)n+=!zaj[c];if(n<bn){bn=n;bi=i;}} auto&q=Q[bi];zr[bi]=1; int bc=-1;double bk=1e18;for(int c:q.c)if(!zaj[c]){double s=0;kapsula(CX(c)*G,CY(c)*G,CX(c)*G,CY(c)*G,RR,[&](int d){if(!zaj[d])s+=pop[d];}); s+=.5*hypot(CX(c)*G-q.x,CY(c)*G-q.y); if(s<bk){bk=s;bc=c;}}
    if(bc<0){bez++;fprintf(g,"%s %s %d %.2f %.2f miejsc na pustej %d\n",N[J[q.j].net].name.c_str(),q.op.c_str(),q.l,q.x,q.y,q.naj);} else {kapsula(CX(bc)*G,CY(bc)*G,CX(bc)*G,CY(bc)*G,RR,[&](int d){zaj[d]=1;});q.ma=true;} for(int c:q.c)pop[c]--; }
  printf("dostęp: pól %zu, bez miejsca na przelotkę %d\n",Q.size(),bez);}
int main(int ac,char**av){ auto t0=chrono::steady_clock::now(); auto czas=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
  ifstream f(av[1]); string ln; int seed=ac>3?atoi(av[3]):1; double lim=ac>4?atof(av[4]):60; int RUND=ac>5?atoi(av[5]):3; mt19937 rn(seed); vector<double> szw; double BW=80,BH=112;
  while(getline(f,ln)){istringstream i(ln);string t;i>>t; auto pun=[&](vector<P2>&g){int n;i>>n;g.resize(n);for(auto&p:g)i>>p.first>>p.second;};
    if(t=="PLYTKA"){i>>BW>>BH;pun(kraw);} else if(t=="BRZEG"){for(double&c:WYC)i>>c;} else if(t=="SIEC"){Net n;i>>n.name>>n.w>>n.ex>>n.dom>>n.tryb>>n.prio>>n.kl[0]>>n.kl[1]>>n.kl[2]>>n.kl[3]>>n.kv;N.push_back(n);}
    else if(t=="KLASA"){double w,e;i>>w>>e;K.push_back({w/2,e});} else if(t=="PLASZCZ"){int n;i>>n;pun(plan[n]);}
    else if(t=="K"||t=="O"){Kszt k;i>>k.net>>k.mask>>k.typ;for(double&c:k.cl)i>>c;k.kap=t=="O";if(k.kap){i>>k.ax>>k.ay>>k.bx>>k.by>>k.r;k.x0=min(k.ax,k.bx)-k.r;k.x1=max(k.ax,k.bx)+k.r;k.y0=min(k.ay,k.by)-k.r;k.y1=max(k.ay,k.by)+k.r;}else{pun(k.g);k.x0=k.y0=1e9;k.x1=k.y1=-1e9;for(auto&p:k.g){k.x0=min(k.x0,p.first);k.x1=max(k.x1,p.first);k.y0=min(k.y0,p.second);k.y1=max(k.y1,p.second);}}KS.push_back(k);}
    else if(t=="JEDN"){Jedn j;i>>j.net>>j.klucz>>j.opc;J.push_back(j);} else if(t=="SKL")J.back().sk.push_back({});
    else if(t.size()==2&&t[0]=='E'){Item q;q.t=t[1];i>>q.lay>>q.x>>q.y;if(q.t=='P')i>>q.w>>q.op;else if(q.t=='S')i>>q.x2>>q.y2>>q.w;else if(q.t=='V')i>>q.w;else{q.w=0;pun(q.g);}J.back().sk.back().push_back(q);}}
  NX=lround(BW/G)+1;NY=lround(BH/G)+1;NC=((NY+7)/8)<<13; buduj(); size_t LC=(size_t)NL*NC; vector<char> uzM(K.size(),0); for(auto&n:N)if(n.masa())for(size_t k=0;k<K.size();k++)if(fabs(K[k].ex-n.ex)<1e-6&&2*K[k].r<=n.w+.001)uzM[k]=1; auto&H=S0.H;auto&HV=S0.HV; S0.GL.start(K.size(),LC,NC,uzM);H.assign(LC,0);HV.assign(NC,0);HX=NX/HK+1;HY=NY/HK+1;int WAT=getenv("WATKI")?atoi(getenv("WATKI")):10; vector<Szuk> SZ(WAT); {vector<thread> w;for(auto&s:SZ)w.emplace_back([&]{s.start(&s==&SZ[0]);});for(auto&x:w)x.join();}
  auto zapisz=[&](const vector<vector<Pol>>*kop){ if(!getenv("ZAPIS"))return; FILE*g=fopen(getenv("ZAPIS"),"w");for(size_t iz=0;iz<J.size();iz++){auto&j=J[iz];const vector<Pol>&TR=kop?(*kop)[iz]:j.tr;fprintf(g,"J %s\n",j.klucz.c_str());for(auto&p:TR){fprintf(g,"T %.3f %d %d %d %d %d %d %zu",p.w,p.a,p.b,p.c,p.d,(int)p.plan,p.kl,p.p.size());for(auto&q:p.p)fprintf(g," %d %d %d",q.l,q.x,q.y);fprintf(g,"\n");}}fclose(g); };
  auto rowno=[&](vector<int>&Q,auto f){atomic<size_t> nn{0};vector<thread> w;for(int k=0;k<min<int>(WAT,Q.size());k++)w.emplace_back([&,k]{while(true){size_t i=nn++;if(i>=Q.size())break;f(Q[i],SZ[k]);}});for(auto&x:w)x.join();};
  for(auto&j:J)for(auto&s:j.sk)for(auto&t:s)if(t.t=='P'){int c=C(lround(t.x/G),lround(t.y/G));bool ok=false;double w=zaokr(min(N[j.net].w,t.w));for(int l=0;l<NL;l++)if((t.lay>>l&1)&&obcy(stat_[N[j.net].dom][l*NC+c],j.net)>=lround(w*50))ok=true;if(!ok&&j.sk.size()+(N[j.net].tryb==2)>1)printf("pole bez wyjścia %s %s %.2f %.2f zapas %d\n",N[j.net].name.c_str(),t.op.c_str(),t.x,t.y,obcy(stat_[N[j.net].dom][(size_t)warstwa1(t.lay)*NC+c],j.net));}
  printf("jednostek %zu kształtów %zu klas %zu, przygotowanie %.1f s\n",J.size(),KS.size(),K.size(),czas());fflush(stdout);
  if(getenv("MAPY")){mapy(getenv("MAPY"));return 0;} if(getenv("DOSTEP")){FILE*g=fopen(getenv("DOSTEP"),"w");dostep(g);fclose(g);return 0;}
  HST.assign(NC,0);HSV.assign(NC,0); if(getenv("BETA"))dostep(nullptr,atof(getenv("BETA")));
  map<string,int> kl; for(size_t i=0;i<J.size();i++)kl[J[i].klucz]=i; vector<char> gotowe(J.size(),0);
  if(getenv("START")){ifstream g(getenv("START"));int a=-1;while(getline(g,ln)){istringstream i(ln);string t;i>>t;if(t=="J"){string k;i>>k;a=kl.count(k)?kl[k]:-1;if(a>=0){J[a].tr.clear();gotowe[a]=1;}}else if(t=="T"&&a>=0){Pol p;int n,pl;i>>p.w>>p.a>>p.b>>p.c>>p.d>>pl>>p.kl>>n;p.plan=pl;p.kl=klasa(p.w,N[J[a].net].ex);p.p.resize(n);for(auto&q:p.p)i>>q.l>>q.x>>q.y;J[a].tr.push_back(p);}}
    for(size_t a=0;a<J.size();a++)if(gotowe[a]){int pot=N[J[a].net].tryb==2?1:(int)J[a].sk.size()-1;if((int)J[a].tr.size()!=pot&&!getenv("CZESC")){gotowe[a]=0;J[a].tr.clear();}else {auto&j=J[a];auto&n=N[j.net];vector<char> q(j.tr.size(),0);bool c=false;for(size_t b=0;b<j.tr.size();b++){auto&P=j.tr[b];int rr=lround(P.w*50),rv=lround(RV*100);for(size_t k=0;k<P.p.size()&&!q[b];k++){auto A=P.p[k];if(k+1<P.p.size()&&P.p[k+1].l==A.l){auto B=P.p[k+1];int m=max(abs(B.x-A.x),abs(B.y-A.y)),sx=(B.x>A.x)-(B.x<A.x),sy=(B.y>A.y)-(B.y<A.y);for(int s=0;s<=m;s++)if(obcy(stat_[n.dom][(size_t)A.l*NC+C(A.x+sx*s,A.y+sy*s)],j.net)<rr)q[b]=1;}else if((k+1<P.p.size()||P.plan)&&(obcy(vst[n.dom][C(A.x,A.y)],j.net)<rv||vown[C(A.x,A.y)]<rv))q[b]=1;}c|=q[b];}if(c){usunKolizyjne(j,q);printf("nowa przeszkoda: %s\n",j.klucz.c_str());}zdejmij(j,1);}}}
  vector<int> kol(J.size());for(size_t i=0;i<J.size();i++)kol[i]=i; vector<double> wag(J.size());for(size_t i=0;i<J.size();i++){double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(auto&s:J[i].sk)for(auto&t:s){x0=min(x0,t.x);x1=max(x1,t.x);y0=min(y0,t.y);y1=max(y1,t.y);}wag[i]=-1000*N[J[i].net].prio+(x1-x0+y1-y0)*(.7+.6*(rn()%1000)/1000.)+(N[J[i].net].tryb==2?0:3);}
  vector<int> opc; {vector<int> k2;for(int i:kol)(J[i].opc?opc:k2).push_back(i);kol=k2;}   // opcjonalne pola masy: na końcu, tylko w wolne miejsca
  sort(kol.begin(),kol.end(),[&](int a,int b){return wag[a]<wag[b];});
  PRES=getenv("START")?40:4; auto stan=[&]{return make_pair(0,0);}; int it=0; bool czysto=false; int PACZKA=getenv("PACZKA")?atoi(getenv("PACZKA")):WAT*2; ll EKSP=0; vector<int> wadl; auto en=[](const char*n,double d){return getenv(n)?atof(getenv(n)):d;}; double wzr=en("WZR",1.08),PMAX=en("PMAX",100),HI=en("HIST",4); PRES=en("PRES",getenv("START")?20:5);
  for(it=0;it<400&&czas()<lim;it++){ int zl=0,sum=0,bez=0; wadl.clear();
    if(it){shuffle(kol.begin(),kol.end(),rn);}
    // paczki: zdjęte razem i prowadzone równolegle; zatwierdzane po kolei, a trasa, która weszła na zatwierdzoną przed chwilą, wraca do kolejki
    vector<pair<int,int>> Z0; for(int i:kol)Z0.push_back({i,0}); size_t poz=0; mutex mu; int czynne=0;
    auto robota=[&](Szuk&Z){ unique_lock<mutex> L(mu); while(true){ if(poz>=Z0.size()){ if(!czynne)return; L.unlock(); this_thread::sleep_for(chrono::microseconds(200)); L.lock(); continue; }
        int i=Z0[poz].first,raz=Z0[poz].second; poz++; auto&j=J[i];
        if(gotowe[i]){ zdejmij(j,-1); vector<char> zle; int k=kolizje(j,!raz,HI,&zle); if(k==0&&j.ok){zdejmij(j,1);continue;} if(it%12==11)j.tr.clear(); else usunKolizyjne(j,zle); gotowe[i]=0; }
        czynne++; L.unlock(); prowadz(j,Z,false); L.lock(); czynne--;
        // zatwierdzenie: gdy w czasie szukania ktoś zajął to miejsce, połączenie wraca do kolejki
        double k1=0; for(auto&p:j.tr)k1+=p.koszt; int k=kolizje(j,false,0); gotowe[i]=1; zdejmij(j,1); if(!j.ok)bez++; else if(k&&raz<2)Z0.push_back({i,raz+1}); } };
    {vector<thread> w;for(int k=0;k<WAT;k++)w.emplace_back([&,k]{robota(SZ[k]);});for(auto&x:w)x.join();}
    for(size_t i=0;i<J.size();i++){auto&j=J[i];zdejmij(j,-1);int k=kolizje(j,false,0);zdejmij(j,1);j.kol=k;if(k){zl++;sum+=k;wadl.push_back(i);}}
    EKSP=0;for(auto&s:SZ)EKSP+=s.EKSP; if(it%5==0||!zl){printf("%3d: jednostek z kolizją %d (komórek %d), bez drogi %d, PRES %.0f, %.0f s, %.0f mln\n",it,zl,sum,bez,PRES,czas(),EKSP/1e6);fflush(stdout);}
    if(!zl){czysto=true;break;} PRES=min(PRES*wzr,PMAX);}
  // etap 2: wypychanie z cofaniem. Stan bez kolizji; próba = ciąg przestawień: połączenie bez drogi idzie najtańszą trasą, połączenia, na które weszło, szukają nowej drogi itd.
  // Próba zostaje, gdy połączeń bez drogi nie przybyło; inaczej wraca stan sprzed próby. Wątki pracują na własnych kopiach i wymieniają się dziennikiem zmian.
  if(!czysto){ double lim2=en("LIM2",60),t1=czas(); const double H2=en("HIST2",20); const int DL=en("DLUG",12),SZER_=en("SZER",3); const double TEMP=en("TEMP",.03); PRES=en("PRES2",300); fill(H.begin(),H.end(),0);fill(HV.begin(),HV.end(),0);
    auto brak=[&](const Jedn&j){return N[j.net].tryb==2?j.tr.empty():j.tr.size()+1<j.sk.size();}; vector<int> por(kol); vector<double> dlj(J.size(),0); for(size_t i=0;i<J.size();i++)for(auto&p:J[i].tr)for(size_t a=0;a+1<p.p.size();a++)dlj[i]+=hypot(p.p[a].x-p.p[a+1].x,p.p[a].y-p.p[a+1].y)/max<size_t>(1,J[i].tr.size()); sort(por.begin(),por.end(),[&](int a,int b){return dlj[a]<dlj[b];});   // najpierw zdejmowane krótkie: długie linie zostają
    for(int i:por){auto&j=J[i];zdejmij(j,-1);vector<char> zle;if(kolizje(j,false,0,&zle))usunKolizyjne(j,zle);zdejmij(j,1);}
    struct Wpis{int i;vector<Pol> tr;}; vector<Wpis> D; vector<short> zajete(J.size(),0); mutex mu; int proby=0,przyj=0,naj=1<<30; double tp=czas(),tk=tp; vector<vector<Pol>> kopia(J.size());
    // MASAW="R1.2 C3.1": pola masy, do których nie dochodzi wylewka; brak ich przelotki kosztuje OPCW braku sygnału: sygnał ma pierwszeństwo, ale przelotki nie giną po cichu
    vector<float> ow(J.size(),0); if(getenv("MASAW")){istringstream i(getenv("MASAW"));string s;while(i>>s)for(size_t a=0;a<J.size();a++)if(J[a].opc){auto&k=J[a].klucz;if(k.size()>s.size()&&k.compare(k.size()-s.size(),s.size(),s)==0&&k[k.size()-s.size()-1]=='/')ow[a]=en("OPCW",.4);}}
    auto ilem=[&](const vector<Jedn>&W){int n=0;for(size_t i=0;i<W.size();i++)n+=ow[i]>0&&W[i].tr.empty();return n;};
    auto ile=[&](const vector<Jedn>&W){int n=0;for(auto&j:W)if(!j.opc)n+=N[j.net].tryb==2?j.tr.empty():(int)j.sk.size()-1-(int)j.tr.size();return n;};
    // waga połączenia rośnie z każdą nieudaną próbą: trudne połączenie może wejść kosztem dwóch łatwych, które potem łatwiej znajdują drogę
    const double LOSP=en("LOSP",.8),DWAGI=en("DWAGI",.15),OKOLICA=en("OKOLICA",.5),RMIN=en("RMIN",1),RMAX=en("RMAX",3.5),SRODEK=en("SRODEK",.6); vector<float> wg(J.size(),1); auto ilew=[&](const vector<Jedn>&W,const vector<float>&g){double s=0;for(size_t i=0;i<W.size();i++){auto&j=W[i];if(ow[i]>0&&j.tr.empty())s+=g[i]*ow[i];if(!j.opc)s+=g[i]*(N[j.net].tryb==2?j.tr.empty():(int)j.sk.size()-1-(int)j.tr.size());}return s;};
    set<int> krotkie; if(getenv("OBJSIECI")){istringstream i(getenv("OBJSIECI"));string s;while(getline(i,s,','))for(size_t a=0;a<N.size();a++)if(N[a].name==s)krotkie.insert(a);} const double OBJMAX2=en("OBJMAX2",1.4); // OBJSIECI: sieci z ostrzejszą granicą OBJMAX2 × droga w prostej + 10 mm (reset, wejścia z wiązki)
    if(en("OBJMAX",0)>0){for(auto&j:J)if(j.tr.size()){const bool kr=krotkie.count(j.net);const double om=kr?OBJMAX2:en("OBJMAX",0);vector<char> q(j.tr.size(),0);bool dl=false;for(size_t a=0;a<j.tr.size();a++){auto&P=j.tr[a];double s=0;for(size_t b=0;b+1<P.p.size();b++)s+=hypot(P.p[b].x-P.p[b+1].x,P.p[b].y-P.p[b+1].y);double dx=abs(P.p.front().x-P.p.back().x),dy=abs(P.p.front().y-P.p.back().y);if(s*G>om*(max(dx,dy)+.414*min(dx,dy))*G+(kr?10:12)){q[a]=dl=true;printf("za długa: %s %.0f mm\n",j.klucz.c_str(),s*G);}}if(dl){zdejmij(j,-1);usunKolizyjne(j,q);zdejmij(j,1);}}}
    {int n=ile(J);naj=n*1000+ilem(J);for(size_t i=0;i<J.size();i++)kopia[i]=J[i].tr;printf("wypychanie: na początku brakuje %d połączeń\n",n);fflush(stdout);}
    // długość miejsca zajętego przez połączenie: przelotka liczy się jak PVIA mm ścieżki; przy równej liczbie braków zostaje chętniej układ krótszy
    const double PVIA=en("PVIA",3),TDL=en("TDL",6),SKROT=en("SKROT",.25); const int OBJAZD=(int)en("OBJAZD",6); const bool SKRACAJ=getenv("SKRACAJ"); /* SKRACAJ=1: gdy nic nie brakuje, do końca czasu skraca objazdy */ auto miejsce=[&](const vector<Pol>&tr){double s=0;for(auto&p:tr)for(size_t a=0;a+1<p.p.size();a++){auto&A=p.p[a],&B=p.p[a+1];s+=A.l!=B.l?PVIA:hypot(A.x-B.x,A.y-B.y)*G*((A.l==1&&A.y==B.y)||(A.l==3&&A.x==B.x)?1+(POPRZEK-1.5):1);}return s;};
    const double OBJMAX=en("OBJMAX",0); auto zadluga=[&](const Pol&P,int siec){const bool kr=krotkie.count(siec);double s=0;for(size_t a=0;a+1<P.p.size();a++)s+=hypot(P.p[a].x-P.p[a+1].x,P.p[a].y-P.p[a+1].y);auto&A=P.p.front(),&B=P.p.back();double dx=abs(A.x-B.x),dy=abs(A.y-B.y);return s*G>(kr?OBJMAX2:OBJMAX)*(max(dx,dy)+.414*min(dx,dy))*G+(kr?10:12);}; // OBJMAX: najdłuższa dozwolona trasa = OBJMAX × droga w prostej + 12 mm
    vector<Swiat> SWI(WAT); auto praca=[&](int w){ SW=&SWI[w]; SW->GL=S0.GL; SW->PO.start(K.size(),LC,NC,uzM); SW->H.assign(LC,0);SW->HV.assign(NC,0); vector<Jedn> W=J; size_t poz=0; mt19937 r(seed*1000+w); int np=0; vector<float> wl;
      auto dogon=[&](const vector<char>*moje,bool&kon){ for(;poz<D.size();poz++){auto&e=D[poz]; if(moje&&(*moje)[e.i]){kon=true;continue;} zdejmij(W[e.i],-1);W[e.i].tr=e.tr;zdejmij(W[e.i],1);} };
      if(getenv("SPORY")){ // SPORY=1: tylko wypisuje, przez które połączenia i w którym miejscu przechodzi najtańsza trasa każdego brakującego połączenia (różne wagi kary za cudzą ścieżkę)
        if(w)return; for(size_t i=0;i<W.size();i++)if(!W[i].opc&&brak(W[i]))for(double m:{.03,.1,.3,1.,5.}){ auto&j=W[i]; auto st0=j.tr; MP=m; zdejmij(j,-1); prowadz(j,SZ[w],false,&r); zdejmij(j,1,&SW->PO); double dl=0; for(size_t n1=st0.size();n1<j.tr.size();n1++){auto&O=j.tr[n1].p;for(size_t c=0;c+1<O.size();c++)dl+=hypot(O[c].x-O[c+1].x,O[c].y-O[c+1].y)*G;} printf("%s kara x%.2f, %.1f mm:",j.klucz.c_str(),m,dl);
          for(size_t v=0;v<W.size();v++)if(v!=i&&W[v].tr.size()){vector<char> q;if(!kolizje(W[v],false,0,&q,&SW->PO))continue;printf(" %s",W[v].klucz.c_str());for(size_t a=0;a<W[v].tr.size();a++)if(q[a]){auto&P=W[v].tr[a].p;
            for(size_t n1=st0.size();n1<j.tr.size();n1++){auto&O=j.tr[n1].p;double db=1e9,bx=0,by=0;int bl=0;for(size_t c=0;c+1<O.size();c++){int m=max(1,max(abs(O[c+1].x-O[c].x),abs(O[c+1].y-O[c].y))/4);for(int u=0;u<=m;u++){double X=(O[c].x+(O[c+1].x-O[c].x)*(double)u/m)*G,Y=(O[c].y+(O[c+1].y-O[c].y)*(double)u/m)*G;
              for(size_t b=0;b+1<P.size();b++)if(P[b].l!=P[b+1].l||O[c].l!=O[c+1].l||P[b].l==O[c].l){double d=dpo(X,Y,P[b].x*G,P[b].y*G,P[b+1].x*G,P[b+1].y*G);if(d<db){db=d;bx=X;by=Y;bl=O[c].l!=O[c+1].l?9:P[b].l!=P[b+1].l?8:O[c].l;}}}}if(db<.6)printf("(%.1f,%.1f w%d)",bx,by,bl);}}}
          printf("\n"); zdejmij(j,-1,&SW->PO); j.tr=st0; zdejmij(j,1); } fflush(stdout); return; }
      while(true){ int i0,kt=-1; {lock_guard<mutex> L(mu); wl=wg; if(czas()-t1>lim2)return; bool q=false; dogon(nullptr,q); vector<int> O; for(size_t i=0;i<W.size();i++)if(!W[i].opc&&brak(W[i])&&!zajete[i])O.push_back(i); if(O.empty())for(size_t i=0;i<W.size();i++)if(!W[i].opc&&brak(W[i]))O.push_back(i); /* mniej braków niż wątków: kilka wątków szuka różnych dróg dla tego samego połączenia */ if(O.empty()||r()%4==0){vector<int> M;for(size_t i=0;i<W.size();i++)if(ow[i]>0&&W[i].tr.empty()&&!zajete[i])M.push_back(i);if(M.size())O=M;} if(O.empty()){int n=ilem(W);for(auto&j:W)n+=!j.opc&&brak(j);if(!n&&!SKRACAJ)return;i0=-1;}else i0=O[r()%O.size()]; if((i0<0&&SKRACAJ)||(i0>=0&&(r()%1000)<SKROT*1000)){double bn=-1;for(int q=0,ok=0;q<200&&ok<OBJAZD;q++){int v=r()%W.size();if(W[v].opc||zajete[v]||W[v].tr.empty()||brak(W[v]))continue;ok++; // z kilku losowych połączeń to z największym objazdem ponad drogę w prostej
            int a=r()%W[v].tr.size();auto&T=W[v].tr[a];auto&A=T.p.front(),&B=T.p.back();double dx=abs(A.x-B.x)*G,dy=abs(A.y-B.y)*G,n=miejsce({T})-(max(dx,dy)+.414*min(dx,dy))*(r()%1000)/1000.;if(n>bn){bn=n;i0=v;kt=a;}}} if(i0>=0)zajete[i0]++;}
        if(i0<0){this_thread::sleep_for(chrono::milliseconds(5));continue;}
        if(++np%25==0){for(auto&h:SW->H)h*=.5f;for(auto&h:SW->HV)h*=.5f;}
        vector<char> zm(W.size(),0); vector<pair<int,vector<Pol>>> st; auto zapam=[&](int v){if(!zm[v]){zm[v]=1;st.push_back({v,W[v].tr});}}; const double b0=ilew(W,wl); const bool brak0=brak(W[i0]); vector<int> Q{i0}; map<int,int> strata; int krok=0; bool zla=false; MP=pow(10.,-LOSP+1.5*LOSP*(r()%1000)/1000.); int DLx=DL,SZx=SZER_;
        if(brak0&&(int)(r()%1000)<OKOLICA*1000){ // próba z okolicą: wokół losowego końca brakującego połączenia zdejmowane jest wszystko, najpierw idzie ono, potem reszta w losowej kolejności
          auto&sk=W[i0].sk[r()%W[i0].sk.size()]; auto&t0=sk[r()%sk.size()]; double R=RMIN+(RMAX-RMIN)*(r()%1000)/1000.,cx=t0.x,cy=t0.y;
          if((int)(r()%1000)<SRODEK*1000){ // środek okolicy nie przy końcu, tylko w miejscu sporu na najtańszej trasie brakującego połączenia
            auto&j0=W[i0]; auto st0=j0.tr; zdejmij(j0,-1); prowadz(j0,SZ[w],false,&r); zdejmij(j0,1,&SW->PO); vector<pair<double,double>> sp;
            for(size_t v=0;v<W.size();v++)if((int)v!=i0&&W[v].tr.size()){vector<char> q;if(!kolizje(W[v],false,0,&q,&SW->PO))continue;for(size_t a=0;a<W[v].tr.size();a++)if(q[a]){auto&P=W[v].tr[a].p;
              for(size_t n1=st0.size();n1<j0.tr.size();n1++){auto&O=j0.tr[n1].p;double db=1e9,bx=0,by=0;for(size_t c=0;c+1<O.size();c++){int m=max(1,max(abs(O[c+1].x-O[c].x),abs(O[c+1].y-O[c].y))/4);for(int u=0;u<=m;u++){double X=(O[c].x+(O[c+1].x-O[c].x)*(double)u/m)*G,Y=(O[c].y+(O[c+1].y-O[c].y)*(double)u/m)*G;
                for(size_t b=0;b+1<P.size();b++)if(P[b].l!=P[b+1].l||O[c].l!=O[c+1].l||P[b].l==O[c].l){double d=dpo(X,Y,P[b].x*G,P[b].y*G,P[b+1].x*G,P[b+1].y*G);if(d<db){db=d;bx=X;by=Y;}}}}if(db<.6)sp.push_back({bx,by});}}}
            zdejmij(j0,-1,&SW->PO); j0.tr=st0; zdejmij(j0,1); if(sp.size()){auto&s=sp[r()%sp.size()];cx=s.first;cy=s.second;} }
          for(size_t v=0;v<W.size();v++)if((int)v!=i0&&!zajete[v]&&W[v].tr.size()){auto&j=W[v];vector<char> q(j.tr.size(),0);bool c=false;for(size_t a=0;a<j.tr.size();a++){auto&P=j.tr[a].p;for(size_t b=0;b+1<P.size()&&!q[a];b++)if(dpo(cx,cy,P[b].x*G,P[b].y*G,P[b+1].x*G,P[b+1].y*G)<R)q[a]=1;c|=q[a];}
            if(c){zapam(v);size_t n0=j.tr.size();zdejmij(j,-1);usunKolizyjne(j,q);zdejmij(j,1);strata[v]+=n0-j.tr.size();if(!j.opc||ow[v]>0)Q.push_back(v);}}
          shuffle(Q.begin()+1,Q.end(),r); DLx=DL+2*Q.size(); SZx=SZER_+Q.size(); }
        while(Q.size()&&krok<DLx&&(int)Q.size()<=SZx&&czas()-t1<lim2){ krok++; int i=Q.front();Q.erase(Q.begin()); auto&j=W[i]; zapam(i); zdejmij(j,-1); if(krok==1&&!brak(j)){vector<char> q(j.tr.size(),0);q[kt>=0&&i==i0?kt:(int)(r()%q.size())]=1;usunKolizyjne(j,q);} const double mp0=MP; if(krok==1&&kt>=0)MP=pow(10.,-2.6+1.8*(r()%1000)/1000.); /* skracanie: pierwszy krok ma prawo wejść na cudze ścieżki tanio, inaczej wracałby ten sam objazd */ bool br=!prowadz(j,SZ[w],false,&r); for(int pr=0;!br&&OBJMAX>0;pr++){ // za długa trasa: szukana od nowa prościej, z tańszym wchodzeniem na cudze ścieżki
            vector<char> q(j.tr.size(),0);bool dl=false;for(size_t a=0;a<j.tr.size();a++)if(zadluga(j.tr[a],j.net))q[a]=dl=true; if(!dl)break; if(pr==3){br=true;break;} usunKolizyjne(j,q); MP*=.25; br=!prowadz(j,SZ[w],false,&r); } MP=mp0;
          zdejmij(j,1,&SW->PO); for(size_t v=0;v<W.size();v++)if((int)v!=i&&W[v].tr.size()){vector<char> q;if(kolizje(W[v],false,0,&q,&SW->PO)){zapam(v);size_t n0=W[v].tr.size();zdejmij(W[v],-1);usunKolizyjne(W[v],q);zdejmij(W[v],1);strata[v]+=n0-W[v].tr.size();if((!W[v].opc||ow[v]>0)&&find(Q.begin(),Q.end(),(int)v)==Q.end())Q.push_back(v);}} zdejmij(j,-1,&SW->PO);
          {auto&oV=SW->GL.occV;(void)oV;} // historia: miejsca, o które był spór
          for(auto&p:j.tr)for(size_t a=0;a+1<p.p.size();a++){auto&A=p.p[a],&B=p.p[a+1];if(A.l!=B.l){SW->HV[C(A.x,A.y)]+=H2*4;continue;}int m=max(abs(B.x-A.x),abs(B.y-A.y)),sx=(B.x>A.x)-(B.x<A.x),sy=(B.y>A.y)-(B.y<A.y);for(int q=0;q<=m;q++)SW->H[(size_t)A.l*NC+C(A.x+sx*q,A.y+sy*q)]+=H2/8;}
          zdejmij(j,1); if(br){if(j.opc&&krok>1)continue;zla=true;break;} if(krok>1&&strata.count(i)&&--strata[i]>0&&brak(j))Q.push_back(i); }
        const double b1=ilew(W,wl); double dm=0; for(auto&s:st)dm+=miejsce(W[s.first].tr)-miejsce(s.second); bool ok=!zla&&(b1<b0-1e-4||(fabs(b1-b0)<1e-4&&(r()%10000)<10000*min(1.,exp(-dm/TDL)))||(r()%10000)<TEMP*10000*pow(.3,max(0.,b1-b0-1)));
        lock_guard<mutex> L(mu); proby++; zajete[i0]--; if(!ok&&brak0)wg[i0]=min(wg[i0]+(float)DWAGI,4.f); bool kon=false; if(ok){dogon(&zm,kon); if(!kon)for(auto&s:st){auto&j=W[s.first];zdejmij(j,-1);if(kolizje(j,false,0))kon=true;zdejmij(j,1);if(kon)break;} if(kon)ok=false;}
        if(!ok){ for(auto&s:st)zdejmij(W[s.first],-1); for(auto&s:st)W[s.first].tr=s.second; for(auto&s:st)zdejmij(W[s.first],1); if(kon)for(size_t q=0;q<D.size();q++)if(zm[D[q].i]){auto&j=W[D[q].i];zdejmij(j,-1);j.tr=D[q].tr;zdejmij(j,1);} }
        else { for(auto&s:st){D.push_back({s.first,W[s.first].tr});} poz=D.size(); przyj++; int n=ile(W)*1000+ilem(W); if(n<naj||(n==naj&&czas()-tk>1)){ /* także przy tej samej liczbie: inaczej przepadałaby cała przebudowa */ bool lep=n<naj; naj=n;for(size_t i=0;i<W.size();i++)kopia[i]=W[i].tr; if(naj<40000&&(lep||czas()-tk>5))zapisz(&kopia); tk=czas();} }
        if(czas()-tp>10){tp=czas();double sm=0;for(auto&j:W)sm+=miejsce(j.tr);printf("  %.0f s: brakuje %d, najmniej %d, prób %d, przyjętych %d, miejsce %.0f, masa bez przelotki %d (najmniej %d)\n",czas()-t1,ile(W),naj/1000,proby,przyj,sm,ilem(W),naj%1000);fflush(stdout);} }};
    {vector<thread> w;for(int k=0;k<WAT;k++)w.emplace_back([&,k]{praca(k);});for(auto&x:w)x.join();} SWI.clear();
    S0.GL.start(K.size(),LC,NC,uzM); wadl.clear(); int nb=0; printf("bez drogi:"); for(size_t i=0;i<J.size();i++){auto&j=J[i];j.tr=kopia[i];j.ok=!brak(j);if(!j.opc&&!j.ok){nb++;printf(" %s",j.klucz.c_str());}zdejmij(j,1);gotowe[i]=1;} int kk=0;for(auto&j:J){zdejmij(j,-1);kk+=kolizje(j,false,0);zdejmij(j,1);} printf("\n"); czysto=nb==0&&kk==0; printf("wypychanie: jednostek bez drogi %d, brakuje %d połączeń i %d przelotek masy, kolizji %d, prób %d, %.0f s\n",nb,naj/1000,naj%1000,kk,proby,czas()); }
  if(getenv("KOLIZJE")){KOLF=fopen(getenv("KOLIZJE"),"w");for(auto&j:J){zdejmij(j,-1);kolizje(j,false,0);zdejmij(j,1);}fclose(KOLF);KOLF=nullptr;}
  if(!czysto){printf("kolizje:");for(int i:wadl)printf(" %s:%d",J[i].klucz.c_str(),J[i].kol);printf("\n");}
  if(getenv("HISTORIA")){FILE*g=fopen(getenv("HISTORIA"),"w");for(size_t i=0;i<LC;i++)if(H[i]>60)fprintf(g,"%zu %zu %zu %.0f\n",i/NC,CX(i%NC),CY(i%NC),H[i]);for(int i=0;i<NC;i++)if(HV[i]>300)fprintf(g,"4 %d %d %.0f\n",CX(i),CY(i),HV[i]/8);fclose(g);}
  // wygładzanie: bez kosztów historii, kolizje zakazane
  fill(H.begin(),H.end(),0);fill(HV.begin(),HV.end(),0);fill(HST.begin(),HST.end(),0);fill(HSV.begin(),HSV.end(),0); if(czysto){TWARDO=true;KIER=true;WAGA=.999;TURN=40;VIA=300;BLISKO=8;POPRZEK=min(POPRZEK,1.2); /* w poprzek taniej niż skosem: bez zygzaków */ int wm=0;for(int i:opc){auto&j=J[i];if(gotowe[i]&&j.tr.size())zdejmij(j,-1);j.tr.clear();if(prowadz(j,SZ[0])){zdejmij(j,1);wm++;kol.push_back(i);}else{j.tr.clear();j.ok=true;}gotowe[i]=1;} printf("masa rezystorów, diod i tranzystorów: własna przelotka %d z %zu, reszta wylewką\n",wm,opc.size()); double suma0=0; for(int r=0;r<RUND;r++){shuffle(kol.begin(),kol.end(),rn);int zm=0;double suma=0;for(int i:kol){auto&j=J[i];zdejmij(j,-1);auto st=j.tr;double k0=j.koszt;bool o0=j.ok;bool w=prowadz(j,SZ[0]);if(!w||(r&&j.koszt>k0)){j.tr=st;j.koszt=k0;j.ok=o0;}else zm++;zdejmij(j,1);suma+=j.koszt;}printf("wygładzanie %d: przyjętych %d, koszt %.0f, %.0f s\n",r+1,zm,suma,czas());fflush(stdout);}}
  zapisz(nullptr);
  const int WN_[4]={0,2,3,4}; FILE*g=fopen(av[2],"w"); vector<Seg> S;vector<Via> V;for(auto&j:J){if(!j.ok)fprintf(g,"B %s %s\n",N[j.net].name.c_str(),j.klucz.c_str());dokladnie(j,S,V);} double dl=0;
  for(auto&s:S){dl+=hypot(s.a.first-s.b.first,s.a.second-s.b.second);fprintf(g,"S %s %d %.4f %.4f %.4f %.4f %.3f\n",N[s.net].name.c_str(),WN_[s.l],s.a.first,s.a.second,s.b.first,s.b.second,s.w);} for(auto&v:V)fprintf(g,"V %s %.4f %.4f %.2f %.2f\n",N[v.net].name.c_str(),v.p.first,v.p.second,duza(v.w)?DV2:DV,duza(v.w)?DO2:DO); fclose(g);
  int bez=0;for(auto&j:J)bez+=!j.ok; printf("koniec: kolizje %zu, bez drogi %d, ścieżki %.0f mm, odcinków %zu, przelotek %zu, %.0f s\n",wadl.size(),bez,dl,S.size(),V.size(),czas()); return czysto&&!bez?0:1;}
