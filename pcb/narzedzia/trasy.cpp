// trasy.cpp — prowadzenie prostych sygnałów płytki ECU: siatka 0,1 mm, 6 warstw (płaszczyzny masy In1 i In4 bez ścieżek; numery: 0 F, 1 In1, 2 In2, 3 B, 4 In3), A* z negocjacją zajętości (rip-up & reroute).
// Kompilacja: g++ -O3 -march=native -std=c++17 -static -pthread -o trasy trasy.cpp
// Użycie: trasy wejscie.txt wyjscie.txt [iteracje] [limit_s] [przyrost_historii] [wzrost_kosztu] [wątki] [koszt_najwyższy]; kolejność pracy i ustawienia: pcb/README.md
// Zmienne środowiska: START i ZAPIS (plik komórek: dalsza praca od zapisanego wyniku), PRES (koszt kolizji na starcie), PACZKA, LUZ, OKM, WH, HR, ZANIK, KIER, MIEKKA, DIAG
// Wejście przygotowuje trasy_wejscie.py (pola, zakazy, miedź ręczna, sieci); wynik: odcinki S i przelotki V, na końcu lista niepołączonych.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <queue>
#include <thread>
#include <atomic>
#include <chrono>
#include <map>
#include <set>
#include <mutex>
using namespace std;
typedef pair<double,double> P2;
static const double G=0.1; static int NX,NY; static const int NL=5;
static const double MG=0.012;               // zapas na dyskretyzację
static double VH=0.15; static float KP[5]={1,1,1,1,1},KQ[5]={1,1,1,1,1}; /* mnożnik kosztu ruchu poziomego i pionowego na warstwie */              // promień przelotki i jej otworu
struct Pad{int net,comp,lay; bool tht,viaok,strefa=false; double cx,cy,hole; vector<P2> g; double x0,y0,x1,y1;};
struct Keep{int lay; bool t; int v; vector<P2> g; double x0,y0,x1,y1; int net;};
struct Seg{int net,l; double ax,ay,bx,by,w;}; struct Via{int net; double x,y,r;};
struct Net{string name; double w,wm,cl; int kl; vector<int> pads; bool route=false; double prio=0; int plane=-1; double lc[5]={1,1,1,1,1.1}; double vc=9; int grupa=0; double vr=.3,vh=.3;};
struct Plane{int net,l; vector<P2> g;}; static map<pair<int,int>,double> wyj; // wyjątki odstępu między parami sieci (łańcuchy rezystorów)
static vector<Pad> pads; static vector<Keep> keeps; static vector<Seg> fseg; static vector<Via> fvia; static vector<Net> nets; static vector<Plane> planes; static vector<P2> edge;
static double cl(int a,int b){ if(!wyj.empty()&&a>=0&&b>=0){auto i=wyj.find({min(a,b),max(a,b)});if(i!=wyj.end())return i->second;} // wymagany odstęp sieci a i b: klasy 0 zwykła, 1 WN, 2 WN_250V, 3 USB_IZO
    int A=a<0?0:nets[a].kl,B=b<0?0:nets[b].kl; if(A==3||B==3){ if(A==B) return .15; if(b<0||a<0) return .15; return 4.0; }
    if(A==1||B==1) return 3.0; if(A==2||B==2) return 1.5; return max(a<0?0.15:nets[a].cl,b<0?0.15:nets[b].cl); }
static bool in(const vector<P2>&g,double x,double y){bool c=false;for(size_t i=0,j=g.size()-1;i<g.size();j=i++)if((g[i].second>y)!=(g[j].second>y)&&x<(g[j].first-g[i].first)*(y-g[i].second)/(g[j].second-g[i].second)+g[i].first)c=!c;return c;}
static double ds(double x,double y,double ax,double ay,double bx,double by){double dx=bx-ax,dy=by-ay,L=dx*dx+dy*dy,t=L>0?((x-ax)*dx+(y-ay)*dy)/L:0;t=t<0?0:t>1?1:t;return hypot(x-ax-t*dx,y-ay-t*dy);}
static double dp(const vector<P2>&g,double x,double y){double m=1e9;for(size_t i=0,j=g.size()-1;i<g.size();j=i++)m=min(m,ds(x,y,g[j].first,g[j].second,g[i].first,g[i].second));return in(g,x,y)?-m:m;}
static double dpp(const vector<P2>&a,const vector<P2>&b){double m=1e9;for(auto&q:a)m=min(m,dp(b,q.first,q.second));for(auto&q:b)m=min(m,dp(a,q.first,q.second));return max(m,0.0);}
struct Bit{vector<uint64_t> b; void init(size_t n){b.assign((n+63)/64,0);} inline bool g(size_t i)const{return b[i>>6]>>(i&63)&1;} inline void s(size_t i){b[i>>6]|=1ull<<(i&63);}};
static size_t NC; inline int id(int l,int x,int y){return (l*NY+y)*NX+x;} inline int id2(int x,int y){return y*NX+x;}
static vector<float> eD; static vector<int> eL;  static void krawedz(){ eD.assign(NC,9); for(int y=0;y<NY;y++)for(int x=0;x<NX;x++){ bool brz=x<14||y<14||x>NX-15||y>NY-15||(y<75&&x>565&&x<725); if(brz) { float d=-dp(edge,x*G,y*G); eD[id2(x,y)]=d; if(d<1.2)eL.push_back(id2(x,y)); } } }
struct Pc{int x,y;float d;}; static vector<vector<Pc>> pD; static vector<vector<Pc>> kD; static double PMp(const Pad&p){return p.net>=0&&nets[p.net].kl==1?3.75:p.net>=0&&nets[p.net].kl==2?2.2:.75;}
struct Stat{Bit t,tm,v,pl;}; // zablokowane: ścieżka szeroka, wąska, przelotka; pl: komórki płaszczyzny własnej (cel)
static vector<Stat> st;
template<class F> static void ram(double x0,double y0,double x1,double y1,double m,F f){int a=max(0,(int)floor((x0-m)/G)),b=min(NX-1,(int)ceil((x1+m)/G)),c=max(0,(int)floor((y0-m)/G)),d=min(NY-1,(int)ceil((y1+m)/G));for(int y=c;y<=d;y++)for(int x=a;x<=b;x++)f(x,y,x*G,y*G);}
struct Baza{double w,wm,vr;Stat s;}; static vector<Baza> bazy; static bool wspolne(const Pad&p){return p.net>=0&&(nets[p.net].kl>0);} static bool wspolny(const Keep&k){return k.net<0||nets[k.net].kl>0;} static set<int> zwyj; // sieci z wyjątkami odstępu
static void buduj(int n,int tryb=0){ // tryb 1: mapa wspólna (pola WN, zakazy, krawędź) dla zwykłych sieci o tych szerokościach
    Stat&S=st[n]; Net&N=nets[n]; const double VR_=N.vr; double h=N.w/2,hm=N.wm/2; bool baza=false; if(!tryb&&N.kl==0&&!zwyj.count(n)){ set<int> w0; for(int p:N.pads)w0.insert(pads[p].comp); bool sp=false; for(auto&p:pads)if(wspolne(p)&&w0.count(p.comp))sp=true; if(!sp)for(auto&b:bazy)if(b.w==N.w&&b.wm==N.wm&&b.vr==N.vr){S.t=b.s.t;S.tm=b.s.tm;S.v=b.s.v;baza=true;} } if(!baza){S.t.init(NC*NL);S.tm.init(NC*NL);S.v.init(NC);}
    // krawędź płytki
    if(!baza)for(int e:eL){ int x=e%NX,y=e/NX; float d=eD[e]; if(d<h+.3+MG)for(int l=0;l<NL;l++)S.t.s(id(l,x,y)); if(d<hm+.3+MG)for(int l=0;l<NL;l++)S.tm.s(id(l,x,y)); if(d<VR_+.3+MG)S.v.s(id2(x,y)); }
    set<int> wl; for(int p:N.pads)wl.insert(pads[p].comp);
    for(auto&p:pads){ if(p.strefa&&p.net!=n)continue; if(tryb?!wspolne(p):baza&&wspolne(p))continue;
        if(p.net==n&&n>=0){ if(!p.viaok&&!p.tht) ram(p.x0,p.y0,p.x1,p.y1,VR_+.12,[&](int x,int y,double X,double Y){ if(dp(p.g,X,Y)<VR_+.1)S.v.s(id2(x,y)); });
            if(p.tht) ram(p.x0,p.y0,p.x1,p.y1,VR_+.12,[&](int x,int y,double X,double Y){ if(dp(p.g,X,Y)<VR_+.05)S.v.s(id2(x,y)); }); continue; }
        double c=p.net<0?(N.kl==1?(p.lay?3.0:.25):N.kl==2?1.5:.15):cl(n,p.net); if(p.hole>0) c=max(c,p.net<0&&N.kl!=1?.3:c);
        const double cp=c; if(c>1&&wl.count(p.comp)){ for(int q:N.pads)if(pads[q].comp==p.comp)c=min(c,dpp(pads[q].g,p.g)-MG); } const double cz=c; auto wlas=[&](double X,double Y){ for(int q:N.pads)if(pads[q].comp==p.comp&&dp(pads[q].g,X,Y)<.05)return true; return false; };   // przy własnym elemencie: nie bliżej niż jego pola
        double m=cp+max(max(h,hm),VR_)+MG;
        auto fn=[&](int x,int y,double X,double Y,double d){ const double c=cz<cp&&!wlas(X,Y)?cp:cz;
            for(int l=0;l<NL;l++)if(p.lay>>l&1||p.hole>0){ if(d<c+h+MG)S.t.s(id(l,x,y)); if(d<c+hm+MG)S.tm.s(id(l,x,y)); }
            if(d<c+VR_+MG||(p.hole>0&&hypot(X-p.cx,Y-p.cy)<p.hole+.25+VH+MG))S.v.s(id2(x,y)); };
        if(m<=PMp(p)){ for(auto&q:pD[&p-&pads[0]])if(q.d<m)fn(q.x,q.y,q.x*G,q.y*G,q.d); } else ram(p.x0,p.y0,p.x1,p.y1,m,[&](int x,int y,double X,double Y){ fn(x,y,X,Y,c>=4?hypot(max(0.0,max(p.x0-X,X-p.x1)),max(0.0,max(p.y0-Y,Y-p.y1))):dp(p.g,X,Y)); });
    }
    for(auto&k:keeps){ if((baza&&wspolny(k))||(tryb&&!wspolny(k)))continue; if(k.net==n&&n>=0)continue; double c=k.net>=0?cl(n,k.net):.05; double m=c+max(max(h,hm),VR_)+MG;
        auto fk=[&](int x,int y,double d){ for(int l=0;l<NL;l++)if((k.lay>>l&1)&&k.t){ if(d<c+h+MG)S.t.s(id(l,x,y)); if(d<c+hm+MG)S.tm.s(id(l,x,y)); } if(k.v==1&&d<c+VR_+MG)S.v.s(id2(x,y)); };
        if(m<=.75||(k.net>=0&&nets[k.net].kl==1&&m<=3.75)){ for(auto&q:kD[&k-&keeps[0]])if(q.d<m)fk(q.x,q.y,q.d); } else ram(k.x0,k.y0,k.x1,k.y1,m,[&](int x,int y,double X,double Y){ fk(x,y,dp(k.g,X,Y)); }); }
    if(tryb)return;
    for(auto&s:fseg)if(s.net!=n){ double c=cl(n,s.net)+s.w/2; ram(min(s.ax,s.bx),min(s.ay,s.by),max(s.ax,s.bx),max(s.ay,s.by),c+max(max(h,hm),VR_)+MG,[&](int x,int y,double X,double Y){ double d=ds(X,Y,s.ax,s.ay,s.bx,s.by); if(d<c+h+MG)S.t.s(id(s.l,x,y)); if(d<c+hm+MG)S.tm.s(id(s.l,x,y)); if(d<c+VR_+MG)S.v.s(id2(x,y)); }); }
    for(auto&v:fvia){ if(v.net!=n){ double c=cl(n,v.net)+v.r; ram(v.x,v.y,v.x,v.y,c+max(max(h,hm),VR_)+MG,[&](int x,int y,double X,double Y){ double d=hypot(X-v.x,Y-v.y); if(d<c+h+MG)for(int l=0;l<NL;l++)S.t.s(id(l,x,y)); if(d<c+hm+MG)for(int l=0;l<NL;l++)S.tm.s(id(l,x,y)); if(d<c+VR_+MG)S.v.s(id2(x,y)); }); }
        else ram(v.x,v.y,v.x,v.y,.7,[&](int x,int y,double X,double Y){ if(hypot(X-v.x,Y-v.y)<.7)S.v.s(id2(x,y)); }); }
    S.pl.init(NC*NL); for(auto&p:planes)if(p.net==n){ double x0=1e9,y0=1e9,x1=-1e9,y1=-1e9; for(auto&q:p.g){x0=min(x0,q.first);x1=max(x1,q.first);y0=min(y0,q.second);y1=max(y1,q.second);} ram(x0,y0,x1,y1,0,[&](int x,int y,double X,double Y){ if(dp(p.g,X,Y)<-.35)S.pl.s(id(p.l,x,y)); }); }
}

// ---- połączenia: każda sieć rozłożona na odcinki pole–pole (drzewo najkrótsze) albo pole–płaszczyzna; konflikt rozbiera tylko swoje połączenie
struct Con{int net,a,b; vector<int> c; vector<uint8_t> w; vector<vector<int>> zt,zv; float zx0=0,zy0=0,zx1=-1,zy1=-1; bool brak=false; int nr=0; vector<int> kt; double x0,y0,x1,y1; double okno=6; double bx0=1e9,by0=1e9,bx1=-1e9,by1=-1e9;};
static vector<Con> con; static vector<vector<int>> nc_;
struct Typ{double w,c;}; static vector<Typ> typy; static const int MT=14; struct Kom{float h; uint16_t o[MT];}; static vector<Kom> kom; /* historia i zajętość komórki dla wszystkich szerokości razem: jeden odczyt pamięci */ static vector<vector<uint16_t>> occv; struct Tv{double c,r;}; static vector<Tv> cv; static vector<float> histv; static vector<int> tn,tnm,tnv;
static int typ(double w,double c){for(size_t i=0;i<typy.size();i++)if(fabs(typy[i].w-w)<1e-9&&fabs(typy[i].c-c)<1e-9)return i;typy.push_back({w,c});if((int)typy.size()>MT){fprintf(stderr,"za dużo rodzajów szerokości\n");exit(3);}return typy.size()-1;}
static int typv(double c,double r){for(size_t i=0;i<cv.size();i++)if(fabs(cv[i].c-c)<1e-9&&fabs(cv[i].r-r)<1e-9)return i;cv.push_back({c,r});occv.emplace_back(NC,0);return cv.size()-1;}
static map<long,vector<pair<int,int>>> dc; static const vector<pair<int,int>>& dy(double r){ if(r>.3001)r+=.006;long k=lround(r*10000);auto i=dc.find(k);if(i!=dc.end())return i->second;vector<pair<int,int>> o;int m=(int)ceil(r/G);for(int y=-m;y<=m;y++)for(int x=-m;x<=m;x++)if(hypot(x,y)*G<r-1e-9)o.push_back({x,y});return dc[k]=o;}
static vector<int> zz; static int zzid=0;
inline int LA(int i){return i/(NX*NY);} inline int YY(int i){return (i/NX)%NY;} inline int XX(int i){return i%NX;}
static vector<vector<int>> zzt; static vector<int> zzi;
static void licz(Con&C,vector<int>&zz,int&zzid){ int n=C.net; C.zt.assign(typy.size(),{}); C.zv.assign(cv.size(),{}); double cn=nets[n].cl; const double VR_=nets[n].vr; bool pl=nets[n].plane>=0; C.zx0=C.zy0=1e9;C.zx1=C.zy1=-1e9; for(int q:C.c){float x=XX(q)*G,y=YY(q)*G;C.zx0=min(C.zx0,x-1);C.zx1=max(C.zx1,x+1);C.zy0=min(C.zy0,y-1);C.zy1=max(C.zy1,y+1);}
    for(size_t t=0;t<typy.size();t++){ zzid++; double c=max(cn,typy[t].c)+typy[t].w/2; auto&dW=dy(nets[n].w/2+c); auto&dM=dy(nets[n].wm/2+c); auto&dV=dy(VR_+c); auto&zt=C.zt[t];
        auto put=[&](int l,int x,int y,const vector<pair<int,int>>&D){for(auto&q:D){int a=x+q.first,b=y+q.second;if(a<0||b<0||a>=NX||b>=NY)continue;int i=id(l,a,b);if(zz[i]!=zzid){zz[i]=zzid;zt.push_back(i);}}};
        for(size_t i=0;i<C.c.size();i++){int q=C.c[i],l=LA(q); if(i&&LA(C.c[i-1])!=l)for(int m=0;m<NL;m++)put(m,XX(q),YY(q),dV); if(pl&&l==1)continue; put(l,XX(q),YY(q),C.w[i]?dM:dW);} }
    for(size_t t=0;t<cv.size();t++){ zzid++; double c=max(cn,cv[t].c)+cv[t].r; auto&dW=dy(nets[n].w/2+c); auto&dM=dy(nets[n].wm/2+c); auto&dV=dy(max(VR_+c,2*VH+.25)); auto&zt=C.zv[t];
        auto put=[&](int x,int y,const vector<pair<int,int>>&D){for(auto&q:D){int a=x+q.first,b=y+q.second;if(a<0||b<0||a>=NX||b>=NY)continue;int i=id2(a,b);if(zz[i]!=zzid){zz[i]=zzid;zt.push_back(i);}}};
        for(size_t i=0;i<C.c.size();i++){int q=C.c[i],l=LA(q); if(i&&LA(C.c[i-1])!=l)put(XX(q),YY(q),dV); if(pl&&l==1)continue; put(XX(q),YY(q),C.w[i]?dM:dW);} } }
static void dodaj(Con&C,int z){ for(size_t t=0;t<C.zt.size();t++)for(int i:C.zt[t])kom[i].o[t]+=z; for(size_t t=0;t<C.zv.size();t++){auto&o=occv[t];for(int i:C.zv[t])o[i]+=z;} }
static vector<vector<int>> pc; // komórki wewnątrz pól
static int WZ=10000,WL=25000; struct Nd{float d;int p;int v;float c;}; struct Bd{float d;int v;}; struct Rob{ vector<Nd> nd; vector<Bd> bd; vector<int> cel,rod,zz; int vid=0,cid=0,zzid=0; vector<vector<int>> kub; vector<pair<float,int>> nad; struct Wl{int e;uint16_t w,m;}; vector<Wl> wl; vector<uint16_t> sV; vector<int> eV,rV,rO; int sid=0; long rozw=0; void init(){nd.assign(NC*NL,Nd{0,-1,0,0});bd.assign(NC*NL,Bd{0,0});cel.assign(NC*NL,0);rod.assign(NC*NL,0);zz.assign(NC*NL,0);wl.assign(NC*NL,Wl{0,0,0});sV.assign(NC,0);eV.assign(NC,0);rV.assign(NC,0);rO.assign(NC,0);kub.resize(16384);}
  void swoje(int n,double x0,double y0,double x1,double y1,const Con*bez){ sid++; int a=tn[n],b=tnm[n],v=tnv[n]; for(int k:nc_[n]){Con&D=con[k]; if(&D==bez||D.c.empty()||D.zx0>x1||D.zx1<x0||D.zy0>y1||D.zy1<y0)continue; for(int i:D.zt[a]){Wl&q=wl[i];if(q.e!=sid){q.e=sid;q.w=q.m=0;}q.w++;} if(b!=a)for(int i:D.zt[b]){Wl&q=wl[i];if(q.e!=sid){q.e=sid;q.w=q.m=0;}q.m++;} for(int i:D.zv[v]){if(eV[i]!=sid){eV[i]=sid;sV[i]=0;}sV[i]++;} } }
  inline int iW(int n,int i){return kom[i].o[tn[n]]-(wl[i].e==sid?wl[i].w:0);} inline int iM(int n,int i){return tnm[n]==tn[n]?iW(n,i):kom[i].o[tnm[n]]-(wl[i].e==sid?wl[i].m:0);} inline int iV(int n,int i){return occv[tnv[n]][i]-(eV[i]==sid?sV[i]:0);}

  bool kolizja(const Con&C){ int n=C.net; if(C.c.empty())return true; swoje(n,C.zx0,C.zy0,C.zx1,C.zy1,nullptr); bool pl=nets[n].plane>=0; for(size_t u=0;u<C.c.size();u++){int q=C.c[u],l=LA(q); if(u&&LA(C.c[u-1])!=l&&iV(n,id2(XX(q),YY(q)))>0)return true; if(pl&&l==1)continue; if((C.w[u]?iM(n,q):iW(n,q))>0)return true;} return false; }
  void trasa(Con&C,double pres,double WH,const Con*wz,mutex&mu){ int n=C.net; Net&N=nets[n]; Stat&S=st[n]; bool pl=C.b<0; bool sz=N.w>N.wm; float fm=N.w<.25?1.25f:2.5f;
    double ok=C.okno; int bx0=max(1,(int)((C.x0-ok)/G)),by0=max(1,(int)((C.y0-ok)/G)),bx1=min(NX-2,(int)((C.x1+ok)/G)),by1=min(NY-2,(int)((C.y1+ok)/G));
    unique_lock<mutex> bl(mu); swoje(n,C.x0-ok,C.y0-ok,C.x1+ok,C.y1+ok,wz); cid++; if(!pl)for(int i:pc[C.b])cel[i]=cid; for(int k:nc_[n])if(&con[k]!=wz){Con&D=con[k];for(int i:D.c)rod[i]=cid; for(size_t u=1;u<D.c.size();u++)if(LA(D.c[u])!=LA(D.c[u-1])){int q=id2(XX(D.c[u]),YY(D.c[u])); rV[q]=cid; for(auto&w:dy(.5)){int a=XX(D.c[u])+w.first,b=YY(D.c[u])+w.second; if((w.first||w.second)&&a>=0&&b>=0&&a<NX&&b<NY)rO[id2(a,b)]=cid;} }} bl.unlock();
    double hx=0,hy=0,rx=0,ry=0; if(!pl){Pad&p=pads[C.b];hx=(p.x0+p.x1)/2/G;hy=(p.y0+p.y1)/2/G;rx=(p.x1-p.x0)/2/G;ry=(p.y1-p.y0)/2/G;}
    auto H=[&](int x,int y)->float{ if(pl)return 0; double dx=max(0.0,fabs(x-hx)-rx),dy_=max(0.0,fabs(y-hy)-ry); return WH*(max(dx,dy_)+0.4142*min(dx,dy_)); };
    // szukanie wstecz od celu: gdy cel jest otoczony, daje dolne oszacowanie kosztu dojścia (B) i zatrzymuje zalewanie całej płytki
    bool wst=false; float B=0; double wx0=0,wx1=0,wy0=0,wy1=0;
    auto HH=[&](int j,int x,int y)->float{ if(!wst)return H(x,y); if(bd[j].v==2*vid+1)return bd[j].d; double dx=max(0.0,max(wx0-x,x-wx1)),dy_=max(0.0,max(wy0-y,y-wy1)); return B+WH*(max(dx,dy_)+0.4142*min(dx,dy_)); };
    vid++; for(auto&k:kub)k.clear(); nad.clear(); size_t cur=0; float baza=0; auto push=[&](float f,int i){float q=(f-baza)*4;size_t k=q<0?0:q>1e9f?1000000000u:(size_t)q;if(k<cur)k=cur;if(k>=kub.size())nad.push_back({f,i});else kub[k].push_back(i);};
    const int V1=3*vid,V2=V1+1,V3=V1+2; // V1: koszt komórki policzony, V2: otwarta, V3: zamknięta
    auto kk=[&](int j)->float{ Nd&q=nd[j]; if(q.v>=V1)return q.c; q.v=V1; float c,h=1+kom[j].h; if(!S.t.g(j)){ int o=iW(n,j); c=h*(1+pres*o); if(sz&&o&&!iM(n,j))c=min(c,fm*h); } else if(sz&&!S.tm.g(j)) c=fm*h*(1+pres*iM(n,j)); else return q.c=-1; if(rod[j]==cid)c*=.3f; return q.c=c*N.lc[LA(j)]; };
    for(int i:pc[C.a]){ if(S.tm.g(i))continue; if(nd[i].v<V1)nd[i].c=0; kk(i); nd[i].d=0;nd[i].p=-1;nd[i].v=V2;push(HH(i,XX(i),YY(i)),i); }
    long zam=0;
    static const int DX[8]={1,-1,0,0,1,1,-1,-1},DY[8]={0,0,1,-1,1,-1,1,-1}; int kon=-1;
    auto wstecz=[&](int lim){ priority_queue<pair<float,int>,vector<pair<float,int>>,greater<pair<float,int>>> pq; const int O=2*vid,Z=O+1; int n_=0; wx0=wy0=1e9;wx1=wy1=-1e9; for(int i:pc[C.b]){bd[i]={0,O};pq.push({0,i});}
        while(!pq.empty()&&n_<lim){ auto t=pq.top();pq.pop(); int i=t.second; if(bd[i].v==Z)continue; bd[i].v=Z; float d=t.first; B=d; n_++; int l=LA(i),y=YY(i),x=XX(i); wx0=min(wx0,(double)x);wx1=max(wx1,(double)x);wy0=min(wy0,(double)y);wy1=max(wy1,(double)y); float ci=kk(i);
            auto daj=[&](int j,float c){ if(bd[j].v==Z)return; float e=d+c; if(bd[j].v!=O||e<bd[j].d-1e-5f){bd[j]={e,O};pq.push({e,j});} };
            if(ci>=0||cel[i]==cid)for(int k=0;k<8;k++){ int a=x+DX[k],b=y+DY[k]; if(a<bx0||b<by0||a>bx1||b>by1)continue; int j=id(l,a,b); if(kk(j)<0)continue; daj(j,max(ci,0.f)*(k<2?KP[l]:k<4?KQ[l]:1.41421f*(KP[l]+KQ[l])*.5f)); }
            int q=id2(x,y); if(!S.v.g(q)||rV[q]==cid)for(int m=0;m<NL;m++)if(m!=l&&m!=1){ int j=id(m,x,y); bool jest=rV[q]==cid; if(!jest&&(S.v.g(q)||rO[q]==cid||S.tm.g(j)))continue; daj(j,jest?.5f:N.vc*(1+histv[q])*(1+pres*iV(n,q))); } }
        wst=true; vector<int> o; for(size_t k=cur;k<kub.size();k++){for(int i:kub[k])if(nd[i].v==V2)o.push_back(i);kub[k].clear();} for(auto&q:nad)if(nd[q.second].v==V2)o.push_back(q.second); nad.clear(); if(o.empty())return; vector<float> f(o.size()); float mn=1e30f; for(size_t k=0;k<o.size();k++){f[k]=nd[o[k]].d+HH(o[k],XX(o[k]),YY(o[k]));mn=min(mn,f[k]);} baza=mn;cur=0; for(size_t k=0;k<o.size();k++)push(f[k],o[k]); };
    while(true){ while(cur<kub.size()&&kub[cur].empty())cur++; if(cur>=kub.size()){ if(nad.empty())break; float mn=1e30;for(auto&q:nad)mn=min(mn,q.first); baza=mn;cur=0; auto t=move(nad);nad.clear(); for(auto&q:t)push(q.first,q.second); continue; } int i=kub[cur].back(); kub[cur].pop_back(); if(nd[i].v!=V2)continue; nd[i].v=V3; rozw++; if(++zam==WZ&&!pl){wstecz(WL);} int l=LA(i),y=YY(i),x=XX(i); float d=nd[i].d;
        if(pl?S.pl.g(i):cel[i]==cid){kon=i;break;}
        int pi=nd[i].p,pdx=0,pdy=0; if(pi>=0&&LA(pi)==l){pdx=x-XX(pi);pdy=y-YY(pi);}
        for(int k=0;k<8;k++){ int a=x+DX[k],b=y+DY[k]; if(a<bx0||b<by0||a>bx1||b>by1)continue; int j=id(l,a,b); if(nd[j].v==V3)continue; float c=kk(j); if(c<0)continue; c*=(k<2?KP[l]:k<4?KQ[l]:1.41421f*(KP[l]+KQ[l])*.5f); if(pdx||pdy){ if(pdx!=DX[k]||pdy!=DY[k]){ int dot=pdx*DX[k]+pdy*DY[k]; if(dot<0||(dot==0))continue; c+=.4f; } }
            float nd=d+c; if(this->nd[j].v!=V2||nd<this->nd[j].d-1e-5f){this->nd[j].d=nd;this->nd[j].p=i;this->nd[j].v=V2;push(nd+HH(j,a,b),j);} }
        int q=id2(x,y); if(!S.v.g(q)||rV[q]==cid){ for(int m=0;m<NL;m++)if(m!=l&&(m!=1||pl)){ int j=id(m,x,y); if(nd[j].v==V3)continue; bool jest=rV[q]==cid; if(!jest){ if(S.v.g(q)||rO[q]==cid)continue; if(!(pl&&m==1)&&S.tm.g(j))continue; } if(m==1&&!S.pl.g(j))continue;
                float c=jest?.5f:N.vc*(1+histv[q])*(1+pres*iV(n,q)); if(this->nd[j].v<V1)kk(j); float nd=d+c; if(this->nd[j].v!=V2||nd<this->nd[j].d-1e-5f){this->nd[j].d=nd;this->nd[j].p=i;this->nd[j].v=V2;push(nd+HH(j,x,y),j);} } } }
    C.c.clear();C.w.clear(); C.brak=kon<0; C.nr++; for(int j=kon;j>=0;j=nd[j].p){C.c.push_back(j);} reverse(C.c.begin(),C.c.end()); for(int j:C.c)C.w.push_back((!S.t.g(j)&&(!sz||!iW(n,j)||iM(n,j)))?0:1); ::licz(C,zz,zzid); }
  // prostowanie: zastępuje schodki odcinkiem prostym albo z jednym załamaniem 45°, jeśli komórki są wolne
  void prostuj(Con&C){ int n=C.net; if(C.c.size()<3)return; Net&N=nets[n]; Stat&S=st[n]; bool sz=N.w>N.wm; bool pl=N.plane>=0; swoje(n,-9,-9,999,999,&C);
    auto stan=[&](int j){ if(pl&&LA(j)==1)return 0; if(!S.t.g(j)&&iW(n,j)<=0)return 0; if(sz&&!S.tm.g(j)&&iM(n,j)<=0)return 1; return 2; };
    vector<int> o,oc=C.c; vector<uint8_t> ow; size_t i=0; o.push_back(oc[0]);
    auto linia=[&](int a,int dx,int dy_,int k,vector<int>&v){int d=dx+dy_*NX;for(int q=0;q<k;q++){a+=d;v.push_back(a);}return a;};
    vector<int> pre(oc.size()+1,0); for(size_t k=0;k<oc.size();k++)pre[k+1]=pre[k]+(C.w[k]?1:0);
    while(i+1<oc.size()){ if(LA(oc[i+1])!=LA(oc[i])){o.push_back(oc[++i]);continue;} size_t e=i;while(e+1<oc.size()&&LA(oc[e+1])==LA(oc[i]))e++;
        int px=0,py=0; if(o.size()>1&&LA(o[o.size()-2])==LA(o.back())){px=XX(o.back())-XX(o[o.size()-2]);py=YY(o.back())-YY(o[o.size()-2]);}
        bool ok=false; for(size_t j=e;j>i+1&&!ok;j--){ int dx=XX(oc[j])-XX(oc[i]),dy_=YY(oc[j])-YY(oc[i]),ax=abs(dx),ay=abs(dy_),gx=(dx>0)-(dx<0),gy=(dy_>0)-(dy_<0),di=min(ax,ay),pr_=max(ax,ay)-di; int sx=ax>ay?gx:0,sy=ay>ax?gy:0;
            int nx=0,ny=0; if(j<e){nx=XX(oc[j+1])-XX(oc[j]);ny=YY(oc[j+1])-YY(oc[j]);}
            for(int w=0;w<2&&!ok;w++){ if((di==0||pr_==0)&&w)break; vector<int> v; int a=oc[i]; int fx,fy,lx,ly; if(w==0){fx=di?gx:sx;fy=di?gy:sy;lx=pr_?sx:gx;ly=pr_?sy:gy;a=linia(a,gx,gy,di,v);a=linia(a,sx,sy,pr_,v);}else{fx=sx;fy=sy;lx=gx;ly=gy;a=linia(a,sx,sy,pr_,v);a=linia(a,gx,gy,di,v);}
                if((px||py)&&px*fx+py*fy<=0)continue; if((nx||ny)&&nx*lx+ny*ly<=0)continue; int wz=0;bool zle=false; for(int q:v){int t=stan(q);if(t==2){zle=true;break;}wz+=t;} if(zle||wz>pre[j+1]-pre[i+1])continue; for(int q:v)o.push_back(q); i=j; ok=true; } }
        if(!ok)o.push_back(oc[++i]); }
    C.c=o; C.w.clear(); for(int j:C.c)C.w.push_back(stan(j)==0?0:1); ::licz(C,zz,zzid); } };
int main(int argc,char**argv){
    if(getenv("KIER")){float q=atof(getenv("KIER"));KQ[2]=q;KP[4]=q;} FILE*f=fopen(argv[1],"r"); int it=argc>3?atoi(argv[3]):60; double lim=argc>4?atof(argv[4]):50; char s[64]; double W,H; 
    auto poly=[&](vector<P2>&g){int k;if(fscanf(f,"%d",&k)!=1)exit(2);g.resize(k);for(auto&q:g)if(fscanf(f,"%lf %lf",&q.first,&q.second)!=2)exit(2);};
    auto box=[&](auto&p){p.x0=p.y0=1e9;p.x1=p.y1=-1e9;for(auto&q:p.g){p.x0=min(p.x0,q.first);p.x1=max(p.x1,q.first);p.y0=min(p.y0,q.second);p.y1=max(p.y1,q.second);}};
    while(fscanf(f,"%63s",s)==1){ string t=s;
        if(t=="PLYTKA"){ if(fscanf(f,"%lf %lf",&W,&H)!=2)return 2; NX=(int)round(W/G)+1;NY=(int)round(H/G)+1;NC=(size_t)NX*NY; poly(edge); }
        else if(t=="SIEC"){ Net n; char b[128]; int r; if(fscanf(f,"%127s %lf %lf %lf %d %d %lf %lf %lf %lf %lf %lf %lf %lf",b,&n.w,&n.wm,&n.cl,&n.kl,&r,&n.prio,&n.lc[0],&n.lc[1],&n.lc[2],&n.lc[3],&n.vc,&n.vr,&n.vh)!=14)return 2; n.vr/=2; n.name=b;n.route=r; nets.push_back(n); }
        else if(t=="POLE"){ Pad p; int a,b; if(fscanf(f,"%d %d %d %d %d %lf %lf %lf",&p.net,&p.comp,&p.lay,&a,&b,&p.cx,&p.cy,&p.hole)!=8)return 2; if(a||p.hole>0)p.lay|=16; p.tht=a;p.viaok=b&1;p.strefa=b&4; poly(p.g); box(p); if(p.net>=0&&!(b&2))nets[p.net].pads.push_back(pads.size()); pads.push_back(p); }
        else if(t=="ZAKAZ"){ Keep k; int a,b; if(fscanf(f,"%d %d %d %d",&k.net,&k.lay,&a,&b)!=4)return 2; k.t=a;k.v=b; poly(k.g); box(k); keeps.push_back(k); }
        else if(t=="WYJ"){ int a,b; double c; if(fscanf(f,"%d %d %lf",&a,&b,&c)!=3)return 2; wyj[{min(a,b),max(a,b)}]=c; zwyj.insert(a); zwyj.insert(b); }
        else if(t=="ODC"){ Seg q; if(fscanf(f,"%d %d %lf %lf %lf %lf %lf",&q.net,&q.l,&q.ax,&q.ay,&q.bx,&q.by,&q.w)!=7)return 2; fseg.push_back(q); }
        else if(t=="PRZ"){ Via v; if(fscanf(f,"%d %lf %lf %lf",&v.net,&v.x,&v.y,&v.r)!=4)return 2; fvia.push_back(v); }
        else if(t=="PLASZCZ"){ Plane p; if(fscanf(f,"%d %d",&p.net,&p.l)!=2)return 2; poly(p.g); nets[p.net].plane=p.l; planes.push_back(p); }
        else {fprintf(stderr,"? %s\n",s);return 2;} }
    fclose(f); auto t0=chrono::steady_clock::now(); auto czas=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();}; int nt=argc>7?atoi(argv[7]):(int)max(2u,min(10u,thread::hardware_concurrency()-4)); float hi=argc>5?atof(argv[5]):.35f; double pm=argc>6?atof(argv[6]):1.3,pmax=argc>8?atof(argv[8]):40;
    auto rown=[&](int n,auto fn){ atomic<int> k(0); vector<thread> th; for(int a=0;a<nt;a++)th.emplace_back([&,a]{int i;while((i=k++)<n)fn(i,a);}); for(auto&t:th)t.join(); };
    for(auto&a:nets)for(auto&b:nets){ (void)a;(void)b; break; }
    krawedz(); kD.resize(keeps.size()); rown(keeps.size(),[&](int i,int){Keep&k=keeps[i]; double PM=k.net>=0&&nets[k.net].kl==1?3.75:.75; ram(k.x0,k.y0,k.x1,k.y1,PM,[&](int x,int y,double X,double Y){double d=dp(k.g,X,Y);if(d<PM)kD[i].push_back({x,y,(float)d});}); }); pD.resize(pads.size()); pc.resize(pads.size()); rown(pads.size(),[&](int i,int){Pad&p=pads[i]; double PM=PMp(p); ram(p.x0,p.y0,p.x1,p.y1,PM,[&](int x,int y,double X,double Y){double d=dp(p.g,X,Y);if(d<PM)pD[i].push_back({x,y,(float)d});}); 
        double mn=min(p.x1-p.x0,p.y1-p.y0),mg=min(.12,mn/2-.06); int pn=p.net>=0?nets[p.net].plane:-1; for(auto&q:pD[i])if(q.d<-mg)for(int l=0;l<NL;l++)if((p.lay>>l&1||p.tht)&&l!=1)pc[i].push_back(id(l,q.x,q.y)); (void)pn; });
    fprintf(stderr,"odległości %.1f s\n",czas()); int M=nets.size(); st.resize(M); tn.resize(M); tnm.resize(M); tnv.resize(M); nc_.resize(M); vector<int> R; for(int i=0;i<M;i++)if(nets[i].route&&(nets[i].pads.size()>1||nets[i].plane>=0))R.push_back(i);
    { vector<int> bn; for(int n:R)if(nets[n].kl==0){bool j=false;for(int b:bn)if(nets[b].w==nets[n].w&&nets[b].wm==nets[n].wm&&nets[b].vr==nets[n].vr)j=true; if(!j)bn.push_back(n);} vector<Stat> bs(bn.size()); rown(bn.size(),[&](int i,int){buduj(bn[i],1);}); for(int n:bn)bazy.push_back({nets[n].w,nets[n].wm,nets[n].vr,st[n]}); }
    rown(R.size(),[&](int i,int){buduj(R[i]);});
    for(int i:R){tn[i]=typ(nets[i].w,nets[i].cl);tnm[i]=typ(nets[i].wm,nets[i].cl);tnv[i]=typv(nets[i].cl,nets[i].vr);}
    kom.assign(NC*NL,Kom{});histv.assign(NC,0); fprintf(stderr,"zajętość %.1f s\n",czas());
    { float mk=getenv("MIEKKA")?atof(getenv("MIEKKA")):1.5f; for(size_t k=0;k<keeps.size();k++)if(keeps[k].v==2)for(auto&q:kD[k])if(q.d<.4)histv[id2(q.x,q.y)]=max(histv[id2(q.x,q.y)],mk); } // przelotka przez szeroką strefę: dozwolona, ale droższa
    for(int n:R)for(size_t t=0;t<typy.size();t++){double c=max(nets[n].cl,typy[t].c)+typy[t].w/2;dy(nets[n].w/2+c);dy(nets[n].wm/2+c);dy(nets[n].vr+c);} for(int n:R)for(auto&v:cv){double c=max(nets[n].cl,v.c)+v.r;dy(nets[n].w/2+c);dy(nets[n].wm/2+c);dy(max(nets[n].vr+c,2*VH+.25));}
    // połączenia
    for(int n:R){ Net&N=nets[n]; int K=N.pads.size(); vector<int> co(K); for(int k=0;k<K;k++)co[k]=k; auto F=[&](int a){while(co[a]!=a)a=co[a];return a;};
        auto kr=[&](Pad&p,Seg&s){return in(p.g,s.ax,s.ay)||in(p.g,s.bx,s.by);}; // miedź ręczna: wspólne składowe (strefy, odcinki, przelotki)
        { struct E{int lay;Keep*k;Seg*s;Via*v;}; vector<E> e; for(auto&k:keeps)if(k.net==n)e.push_back({k.lay,&k,0,0}); for(auto&q:fseg)if(q.net==n)e.push_back({1<<q.l,0,&q,0}); for(auto&v:fvia)if(v.net==n)e.push_back({31,0,0,&v}); int E0=K; for(size_t i=0;i<e.size();i++)co.push_back(E0+i);
          auto pt=[&](E&a,double x,double y){ if(a.k)return dp(a.k->g,x,y)<.02; if(a.s)return ds(x,y,a.s->ax,a.s->ay,a.s->bx,a.s->by)<a.s->w/2+.01; return hypot(x-a.v->x,y-a.v->y)<a.v->r; };
          auto pk=[&](E&a){vector<P2> o; if(a.k)o=a.k->g; if(a.s){o={{a.s->ax,a.s->ay},{a.s->bx,a.s->by}};} if(a.v)o={{a.v->x,a.v->y}}; return o;};
          for(size_t i=0;i<e.size();i++){ for(int k=0;k<K;k++){Pad&p=pads[N.pads[k]]; if(!((p.tht?31:p.lay)&e[i].lay))continue; bool h=pt(e[i],p.cx,p.cy); if(!h)for(auto&q:p.g)if(pt(e[i],q.first,q.second)){h=true;break;} if(!h)for(auto&q:pk(e[i]))if(in(p.g,q.first,q.second)){h=true;break;} if(h)co[F(E0+i)]=F(k);} 
            for(size_t j=0;j<i;j++)if(e[i].lay&e[j].lay){ bool h=false; for(auto&q:pk(e[i]))if(pt(e[j],q.first,q.second)){h=true;break;} if(!h)for(auto&q:pk(e[j]))if(pt(e[i],q.first,q.second)){h=true;break;} if(h)co[F(E0+i)]=F(E0+j);} }
          if(N.plane>=0){ int pln=co.size(); co.push_back(pln); for(int k=0;k<K;k++){Pad&p=pads[N.pads[k]]; if(p.tht||p.viaok){co[F(k)]=F(pln);} } for(size_t i=0;i<e.size();i++)if(e[i].v&&st[n].pl.g(id(N.plane,(int)round(e[i].v->x/G),(int)round(e[i].v->y/G))))co[F(E0+i)]=F(pln);
            for(int k=0;k<K;k++)if(F(k)!=F(pln)){ Con c; c.net=n;c.a=N.pads[k];c.b=-1; Pad&p=pads[c.a]; c.x0=p.x0;c.x1=p.x1;c.y0=p.y0;c.y1=p.y1;c.okno=4; nc_[n].push_back(con.size()); con.push_back(c); bool wl=false; for(auto&q:e)if(q.k)wl=true; if(wl){ /* pole w ręcznej strefie: wystarczy jedna przelotka strefy */ } } continue; } }
        struct Ed{double d;int a,b;}; vector<Ed> ed; for(int a=0;a<K;a++)for(int b=0;b<a;b++){Pad&p=pads[N.pads[a]],&q=pads[N.pads[b]]; double dx=max(0.0,max(p.x0-q.x1,q.x0-p.x1)),dy_=max(0.0,max(p.y0-q.y1,q.y0-p.y1)); double d=max(dx,dy_)+.41*min(dx,dy_); if(p.strefa||q.strefa) d=p.strefa&&q.strefa?dpp(p.g,q.g):p.strefa?max(0.0,dp(p.g,q.cx,q.cy)-min(q.x1-q.x0,q.y1-q.y0)/2):max(0.0,dp(q.g,p.cx,p.cy)-min(p.x1-p.x0,p.y1-p.y0)/2); if(!((p.tht?31:p.lay)&(q.tht?31:q.lay)))d+=2; ed.push_back({d,a,b});} sort(ed.begin(),ed.end(),[](const Ed&a,const Ed&b){return a.d<b.d;});
        for(auto&e:ed)if(F(e.a)!=F(e.b)){co[F(e.a)]=F(e.b); Con c; c.net=n;c.a=N.pads[e.a];c.b=N.pads[e.b]; if(pc[c.a].size()>pc[c.b].size())swap(c.a,c.b); Pad&p=pads[c.a],&q=pads[c.b]; c.x0=min(p.x0,q.x0);c.x1=max(p.x1,q.x1);c.y0=min(p.y0,q.y0);c.y1=max(p.y1,q.y1); c.okno=5+.3*max(c.x1-c.x0,c.y1-c.y0); nc_[n].push_back(con.size()); con.push_back(c);} }
    fprintf(stderr,"mapy gotowe %.1f s, sieci %zu, połączeń %zu, rodzajów sond %zu\n",czas(),R.size(),con.size(),typy.size());
    vector<Rob> rb(nt); rown(nt,[&](int,int a){ static mutex m; (void)m; (void)a; }); for(auto&r:rb)r.init();
    auto dl=[&](int k){return con[k].x1-con[k].x0+con[k].y1-con[k].y0;}; vector<int> todo(con.size()); for(size_t i=0;i<con.size();i++)todo[i]=i;
    stable_sort(todo.begin(),todo.end(),[&](int a,int b){double p=nets[con[a].net].prio,q=nets[con[b].net].prio;return p!=q?p<q:dl(a)<dl(b);});
    // start od zapisanego wyniku (START=plik): trasy, które nadal są dozwolone, zostają; resztę program prowadzi od nowa
    auto klucz=[&](const Con&C,bool odw){ char b[160]; Pad&p=pads[C.a]; double bx=-1,by=-1; if(C.b>=0){bx=pads[C.b].cx;by=pads[C.b].cy;} if(odw)snprintf(b,160,"%s %.2f %.2f %.2f %.2f",nets[C.net].name.c_str(),bx,by,p.cx,p.cy); else snprintf(b,160,"%s %.2f %.2f %.2f %.2f",nets[C.net].name.c_str(),p.cx,p.cy,bx,by); return string(b); };
    if(getenv("START")){ map<string,vector<int>> w; if(FILE*g=fopen(getenv("START"),"r")){ char a[64]; double q[4]; int n; while(fscanf(g,"%63s %lf %lf %lf %lf %d",a,q,q+1,q+2,q+3,&n)==6){ char b[160]; snprintf(b,160,"%s %.2f %.2f %.2f %.2f",a,q[0],q[1],q[2],q[3]); auto&v=w[b]; v.resize(n); for(int&x:v)if(fscanf(g,"%d",&x)!=1)return 4; } fclose(g); }
        todo.clear(); for(size_t k=0;k<con.size();k++){ Con&C=con[k]; Stat&S=st[C.net]; bool pl=C.b<0; auto i=w.find(klucz(C,false)); if(i==w.end())i=w.find(klucz(C,true)); bool ok=i!=w.end()&&i->second.size()>0; if(ok){ C.c=i->second; for(size_t u=0;u<C.c.size()&&ok;u++){ int q=C.c[u],l=LA(q); if(!(pl&&l==1)&&S.tm.g(q))ok=false; if(u&&LA(C.c[u-1])!=l&&S.v.g(id2(XX(q),YY(q)))&&!(nets[C.net].plane<0&&0))ok=false; } }
            if(!ok){C.c.clear();todo.push_back(k);continue;} for(int q:C.c)C.w.push_back(!(pl&&LA(q)==1)&&S.t.g(q)?1:0); licz(C,rb[0].zz,rb[0].zzid); dodaj(C,1); C.nr=1; }
        fprintf(stderr,"start od wyniku: do poprowadzenia %zu z %zu\n",todo.size(),con.size()); }
    float wh=getenv("WH")?atof(getenv("WH")):1.0f; int pelne=getenv("PELNE")?atoi(getenv("PELNE")):0; float okmax=getenv("OKM")?atof(getenv("OKM")):60.f; int lz=getenv("LUZ")?atoi(getenv("LUZ")):9999, pk_=getenv("PACZKA")?atoi(getenv("PACZKA")):nt; double los_=getenv("LOS")?atof(getenv("LOS")):0; int HR=getenv("HR")?atoi(getenv("HR")):2,hid=0; vector<int> hst(NC*NL,0); const int KW=NX/10+3; vector<char> wym(con.size(),0); vector<int> diagc(con.size(),0); map<pair<int,int>,int> diagt; int ndg=0; vector<int> zaj((size_t)KW*(NY/10+4),0); mutex mu; if(getenv("WZ"))WZ=atoi(getenv("WZ")); if(getenv("WL"))WL=atoi(getenv("WL")); vector<float> hv0=histv; float zanik=getenv("ZANIK")?atof(getenv("ZANIK")):1; double tz=0,ts=0,tk=0; long ile=0,npa=0; double pres=getenv("PRES")?atof(getenv("PRES")):.6; long long best=1000000000000000LL; vector<vector<int>> konf,konfv; vector<Con> naj; unsigned los=12345;
    for(int i=0;i<it&&czas()<lim;i++){
        vector<char> zr(todo.size(),0); size_t zost=todo.size(),od=0;
        // każdy wątek bierze następne połączenie, gdy tylko skończy poprzednie; zajętość zmienia się pod blokadą
        { vector<char> bieg(con.size(),0),siec(nets.size(),0); vector<int> akt; double c0=czas(); bool luz=i>=lz; int m=luz?min(nt,pk_):nt; vector<thread> th;
          for(int a=0;a<m;a++)th.emplace_back([&,a]{ while(true){ int k=-1; { lock_guard<mutex> g(mu); if(!zost)return; while(od<todo.size()&&zr[od])od++;
                for(size_t j=od;j<todo.size();j++)if(!zr[j]){ Con&C=con[todo[j]]; if(siec[C.net]&&!(luz&&nets[C.net].plane>=0))continue; bool ko=false;
                    if(luz){for(int t:C.kt)if(zaj[t]>0){ko=true;break;}} else { double mg=i<2?.8:2.0; bool e=C.c.empty(); C.bx0=min(C.x0,(double)(e?1e9:C.zx0));C.bx1=max(C.x1,(double)(e?-1e9:C.zx1));C.by0=min(C.y0,(double)(e?1e9:C.zy0));C.by1=max(C.y1,(double)(e?-1e9:C.zy1)); for(int b_:akt){Con&b=con[b_];if(C.bx0-mg<b.bx1&&b.bx0<C.bx1+mg&&C.by0-mg<b.by1&&b.by0<C.by1+mg){ko=true;break;}} }
                    if(ko)continue; k=todo[j];zr[j]=1;zost--;break; }
                if(k>=0&&luz&&!wym[k]&&!rb[a].kolizja(con[k]))continue; // kolizję usunęło już przesunięcie drugiej ścieżki
                if(k>=0){ Con&C=con[k]; akt.push_back(k);siec[C.net]++; for(int t:C.kt)for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)zaj[t+x+y*KW]++; dodaj(C,-1);C.zt.clear();C.zv.clear();C.c.clear();C.w.clear(); } }
              if(k<0){ this_thread::sleep_for(chrono::microseconds(100)); continue; }
              Con L=con[k]; rb[a].trasa(L,pres,wh,&con[k],mu);
              { lock_guard<mutex> g(mu); Con&C=con[k]; C.c=move(L.c);C.w=move(L.w);C.zt=move(L.zt);C.zv=move(L.zv);C.zx0=L.zx0;C.zx1=L.zx1;C.zy0=L.zy0;C.zy1=L.zy1;C.brak=L.brak;C.nr=L.nr; dodaj(C,1); siec[C.net]--; for(int t:C.kt)for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)zaj[t+x+y*KW]--; akt.erase(find(akt.begin(),akt.end(),k)); ile++; } } });
          for(auto&t:th)t.join(); ts+=czas()-c0; npa++; } double c3=czas();
        vector<int> kon; long kk=0,brak=0; vector<vector<int>> kz(con.size()),kv(con.size()); rown(R.size(),[&](int r,int a){ int n=R[r]; rb[a].swoje(n,-9,-9,999,999,nullptr); bool pl=nets[n].plane>=0; for(int k:nc_[n]){Con&C=con[k]; for(size_t u=0;u<C.c.size();u++){int q=C.c[u],l=LA(q); if(u&&LA(C.c[u-1])!=l){int v=id2(XX(q),YY(q)); if(rb[a].iV(n,v)>0)kv[k].push_back(v);} if(pl&&l==1)continue; if((C.w[u]?rb[a].iM(n,q):rb[a].iW(n,q))>0)kz[k].push_back(q);} } });
        tk+=czas()-c3; if(zanik<1&&i%5==4){float q=pow(zanik,5); for(auto&k:kom)k.h*=q; for(size_t v=0;v<NC;v++)histv[v]=hv0[v]+(histv[v]-hv0[v])*q;}
         for(size_t c=0;c<con.size();c++){ Con&C=con[c]; bool z=kz[c].size()||kv[c].size(); C.kt.clear(); for(auto*w:{&kz[c],&kv[c]})for(int q:*w)C.kt.push_back(XX(q)/10+1+(YY(q)/10+1)*KW); sort(C.kt.begin(),C.kt.end()); C.kt.erase(unique(C.kt.begin(),C.kt.end()),C.kt.end()); kk+=kv[c].size()+kz[c].size(); hid++; for(int v:kv[c])for(int a=-HR;a<=HR;a++)for(int b=-HR;b<=HR;b++){int x=XX(v)+a,y=YY(v)+b;if(a*a+b*b>HR*HR||x<0||y<0||x>=NX||y>=NY)continue;int w=id2(x,y);if(hst[w]!=hid){hst[w]=hid;histv[w]+=hi*2;}}
            hid++; for(int q:kz[c])for(int a=-HR;a<=HR;a++)for(int b=-HR;b<=HR;b++){int x=XX(q)+a,y=YY(q)+b;if(a*a+b*b>HR*HR||x<0||y<0||x>=NX||y>=NY)continue;int w=id(LA(q),x,y);if(hst[w]!=hid){hst[w]=hid;kom[w].h+=hi;}} if(C.brak){brak++;C.okno=min(C.okno*1.7,90.0);z=z||C.nr<6;} if(z){kon.push_back(c); if(C.nr>4)C.okno=min(C.okno*1.08,max(C.okno,(double)okmax));} }
        if(i>25){ndg++; for(size_t c=0;c<con.size();c++)if(kz[c].size()||kv[c].size()){diagc[c]++; set<pair<int,int>> t; for(auto*w:{&kz[c],&kv[c]})for(int q:*w)t.insert({w==&kv[c]?9:LA(q),(XX(q)/20)+(YY(q)/20)*1000}); for(auto&x:t)diagt[x]++;}}
        long long wsk=kk+1000LL*brak; if(wsk<best){best=wsk;naj=con;konf=kz;konfv=kv;} if(i%20==0||kon.empty())fprintf(stderr,"%2d: konflikt połączeń %zu komórek %ld brak %ld  %.1f s\n",i,kon.size(),kk,brak,czas());
        if(kon.empty())break; pres=min(pres*pm,pmax); todo=kon; fill(wym.begin(),wym.end(),0); if(los_>0){vector<char> j(con.size(),0);for(int k:kon)j[k]=1;for(size_t c=0;c<con.size();c++)if(!j[c]){los=los*1103515245+12345;if((los>>8)%1000<los_*1000){todo.push_back(c);wym[c]=1;}}} if(pelne&&i%pelne==pelne-1){todo.clear();for(size_t c=0;c<con.size();c++){todo.push_back(c);wym[c]=1;}}  for(size_t a=todo.size();a>1;a--){los=los*1103515245+12345;swap(todo[a-1],todo[(los>>8)%a]);} }
    if(getenv("DIAG")){ vector<pair<int,int>> v; for(size_t c=0;c<con.size();c++)if(diagc[c])v.push_back({-diagc[c],(int)c}); sort(v.begin(),v.end()); printf("przejść %d\n",ndg); for(size_t a=0;a<v.size()&&a<40;a++){Con&C=con[v[a].second];printf("%d %s (%.1f,%.1f)-(%.1f,%.1f) szer %.2f\n",-v[a].first,nets[C.net].name.c_str(),pads[C.a].cx,pads[C.a].cy,C.b>=0?pads[C.b].cx:0,C.b>=0?pads[C.b].cy:0,nets[C.net].w);} vector<pair<int,pair<int,int>>> t; for(auto&x:diagt)t.push_back({-x.second,x.first}); sort(t.begin(),t.end()); for(size_t a=0;a<t.size()&&a<30;a++)printf("miejsce w%d x%d y%d: %d\n",t[a].second.first,t[a].second.second%1000*2,t[a].second.second/1000*2,-t[a].first); }
    { long r=0; for(auto&q:rb)r+=q.rozw; fprintf(stderr,"zajmowanie %.1f s, szukanie %.1f s, kolizje %.1f s; tras %ld w %ld paczkach, komórek na trasę %ld\n",tz,ts,tk,ile,npa,r/max(1L,ile)); }
    con=naj; for(auto&k:kom)for(auto&o:k.o)o=0; for(auto&o:occv)fill(o.begin(),o.end(),0); for(auto&c:con)dodaj(c,1);
    for(int r=0;r<3;r++)for(size_t k=0;k<con.size();k++)if(con[k].c.size()&&konf[k].empty()&&konfv[k].empty()){ dodaj(con[k],-1); rb[0].prostuj(con[k]); if(r==0)reverse(con[k].c.begin(),con[k].c.end()),reverse(con[k].w.begin(),con[k].w.end()),licz(con[k],rb[0].zz,rb[0].zzid); dodaj(con[k],1); }
    FILE*o=fopen(argv[2],"w"); double suma=0; int nv=0,nb=0,nk=0;
    for(int n:R){ map<pair<int,int>,int> kr; set<int> prz; set<int> ks; for(int k:nc_[n]){Con&C=con[k]; if(C.brak){nb++;Pad&p=pads[C.a];fprintf(o,"B %s %d %.2f %.2f %.2f %.2f\n",nets[n].name.c_str(),C.a,p.cx,p.cy,C.b>=0?pads[C.b].cx:0,C.b>=0?pads[C.b].cy:0);} bool z=false; bool pl=nets[n].plane>=0;
            for(size_t a=0;a<C.c.size();a++){int q=C.c[a],l=LA(q); if(a){int p=C.c[a-1]; if(LA(p)!=l)prz.insert(id2(XX(q),YY(q))); else {auto e=make_pair(min(p,q),max(p,q));int w=max(C.w[a],C.w[a-1]);auto t=kr.find(e);if(t==kr.end())kr[e]=w;else t->second=min(t->second,w);}} (void)pl;(void)l;} for(int q:konf[k]){z=true;ks.insert(q);} for(int q:konfv[k]){z=true;ks.insert(q);} if(z)nk++; }
        for(int q:ks)fprintf(o,"K %s %d %.1f %.1f\n",nets[n].name.c_str(),LA(q),XX(q)*G,YY(q)*G);
        while(!kr.empty()){ auto e=kr.begin(); int a=e->first.first,b=e->first.second,w=e->second; kr.erase(e); int d=b-a; while(true){auto t=kr.find({b,b+d});if(t==kr.end()||t->second!=w)break;kr.erase(t);b+=d;} while(true){auto t=kr.find({a-d,a});if(t==kr.end()||t->second!=w)break;kr.erase(t);a-=d;} fprintf(o,"S %s %d %.1f %.1f %.1f %.1f %.3f\n",nets[n].name.c_str(),LA(a),XX(a)*G,YY(a)*G,XX(b)*G,YY(b)*G,w?nets[n].wm:nets[n].w); suma+=hypot(XX(a)-XX(b),YY(a)-YY(b))*G; }
        for(int v:prz){fprintf(o,"V %s %.1f %.1f %.2f %.2f\n",nets[n].name.c_str(),(v%NX)*G,(v/NX)*G,2*nets[n].vr,nets[n].vh);nv++;} }
    if(getenv("ZAPIS"))if(FILE*g=fopen(getenv("ZAPIS"),"w")){ for(auto&C:con)if(C.c.size()){ fprintf(g,"%s %zu",klucz(C,false).c_str(),C.c.size()); for(int q:C.c)fprintf(g," %d",q); fprintf(g,"\n"); } fclose(g); }
    fclose(o); fprintf(stderr,"koniec: długość %.0f mm, przelotek %d, brak %d, połączeń w konflikcie %d, %.1f s\n",suma,nv,nb,nk,czas()); return 0; }
