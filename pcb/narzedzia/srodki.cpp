// srodki.cpp — układa od nowa odcinki, które zahaczają o własne pole lutownicze albo przelotkę i nie trafiają w ich środek (uwaga Pawła 26.12.2026).
// Zakres: grupa odcinków jednej sieci na jednej warstwie. Przelotki, elementy i ręczna miedź z miedz.py zostają. Ścieżka wchodzi w pole tylko po prostej przechodzącej przez jego środek (8 kierunków), skręca najwyżej o 45 stopni,
// a sąsiednie pola łączy ze środka do środka. Poza polami trzyma się starej drogi. Nowy układ grupy zostaje, gdy ma mniej wad i zachowuje wszystkie odstępy.
// Wejście i wynik: srodki.py. Kompilacja: g++ -O3 -march=native -std=c++17 -static -o srodki srodki.cpp
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <vector>
#include <array>
#include <string>
#include <queue>
#include <set>
#include <map>
#include <algorithm>
#include <fstream>
#include <sstream>
#include <iostream>
using namespace std; typedef double D; struct P{D x,y;}; const D S=.05, INF=1e18, TP=.101, TV=.081, BL=.35;   // prosta mija środek pola najwyżej o 0,10 mm, środek przelotki o 0,08 mm (resztę chowa pole)
D dd(P a,P b){return hypot(a.x-b.x,a.y-b.y);}
D dpo(P p,P a,P b){D dx=b.x-a.x,dy=b.y-a.y,L=dx*dx+dy*dy,t=L?max(0.,min(1.,((p.x-a.x)*dx+(p.y-a.y)*dy)/L)):0; return hypot(p.x-a.x-t*dx,p.y-a.y-t*dy);}
D cr(P p,P q,P r){return (q.x-p.x)*(r.y-p.y)-(q.y-p.y)*(r.x-p.x);}
D doo(P a,P b,P c,P d){ if(cr(a,b,c)*cr(a,b,d)<0&&cr(c,d,a)*cr(c,d,b)<0) return 0; return min(min(dpo(a,c,d),dpo(b,c,d)),min(dpo(c,a,b),dpo(d,a,b)));}
typedef vector<P> W;
bool wsr(P p,const W&g){bool w=0; for(size_t i=0,j=g.size()-1;i<g.size();j=i++) if((g[i].y>p.y)!=(g[j].y>p.y)&&p.x<(g[j].x-g[i].x)*(p.y-g[i].y)/(g[j].y-g[i].y)+g[i].x) w=!w; return w;}
D dpw(P p,const W&g){ if(wsr(p,g)) return 0; D m=INF; for(size_t i=0,j=g.size()-1;i<g.size();j=i++) m=min(m,dpo(p,g[j],g[i])); return m;}
D dow(P a,P b,const W&g){ if(wsr(a,g)||wsr(b,g)) return 0; D m=INF; for(size_t i=0,j=g.size()-1;i<g.size();j=i++) m=min(m,doo(a,b,g[j],g[i])); return m;}
struct Ob{int n,m; D c[8]; W g; P a,b; D r; D x0,y0,x1,y1;};           // obcy kształt: wielokąt albo odcinek o promieniu r
struct Sg{int n,l,src; P a,b; D w; bool zywy; int gr;};                // src 0 program, 1 ręczny
struct Oj{int n,m; P c; D r; W g; bool maly; string nz;};              // własne pole (g) albo przelotka (r)
struct Zo{int n,l; W g; D x0,y0,x1,y1;};
vector<string> NZ; vector<int> DOM; vector<D> EX; vector<array<D,8>> CTR; vector<Ob> OB; vector<Sg> SG; vector<Oj> OJ; vector<Zo> ZO;
void ram(const W&g,D&x0,D&y0,D&x1,D&y1){x0=y0=INF;x1=y1=-INF; for(auto&p:g){x0=min(x0,p.x);x1=max(x1,p.x);y0=min(y0,p.y);y1=max(y1,p.y);}}
D dob(const Oj&o,P p){return o.g.empty()?max(0.,dd(p,o.c)-o.r):dpw(p,o.g);}
bool wzo(int n,int l,P p){for(auto&z:ZO) if(z.n==n&&z.l==l&&p.x>=z.x0&&p.x<=z.x1&&p.y>=z.y0&&p.y<=z.y1&&wsr(p,z.g)) return 1; return 0;}
struct Od{P a,b; D w;};
// długość odcinków leżących na polu lub przelotce poza prostymi przez środek (ta sama miara co w trasy_normy.py)
D wada(int n,int l,const vector<Od>&T,const vector<int>&oj,int*ile=0){ D suma=0;
    for(int k:oj){ auto&o=OJ[k]; if(!o.maly) continue; vector<int> bl; for(int i=0;i<(int)T.size();i++){D d=o.g.empty()?max(0.,dpo(o.c,T[i].a,T[i].b)-o.r):dow(T[i].a,T[i].b,o.g); if(d>=T[i].w/2) continue; bl.push_back(i); if(o.g.empty()&&dpo(o.c,T[i].a,T[i].b)+o.r<=T[i].w/2+.06){bl.clear();break;}}
        vector<pair<P,D>> e; vector<char> pro(T.size(),0);
        for(int i:bl){ auto&s=T[i]; D L=dd(s.a,s.b); D d=L>1e-6?fabs(cr(s.a,s.b,o.c))/L:9; if(d<=(o.g.empty()?TV:TP)||L<.15){pro[i]=1; e.push_back({s.a,s.w}); e.push_back({s.b,s.w});}}
        for(int i:bl) if(!pro[i]){ auto&s=T[i]; D L=dd(s.a,s.b); int m=max(1,(int)(L/.04)),z=0; for(int t=0;t<=m;t++){P q{s.a.x+(s.b.x-s.a.x)*t/m,s.a.y+(s.b.y-s.a.y)*t/m}; D d=dob(o,q); if(d>=s.w/2-.03) continue; bool ok=0; if(d>0) for(auto&x:e) if(dd(q,x.first)<=x.second+.05){ok=1;break;} if(ok||wzo(n,l,q)) continue; z++;}
            D dl=z*L/m; if(dl>.1){suma+=dl; if(ile)++*ile;}}
    } 
    for(size_t i=0;i<T.size();i++) for(size_t j=i+1;j<T.size();j++){auto&a=T[i],&b=T[j]; if(cr(a.a,a.b,b.a)*cr(a.a,a.b,b.b)<0&&cr(b.a,b.b,a.a)*cr(b.a,b.b,a.b)<0&&min(min(dpo(a.a,b.a,b.b),dpo(a.b,b.a,b.b)),min(dpo(b.a,a.a,a.b),dpo(b.b,a.a,a.b)))>.03){suma+=1; if(ile)++*ile;}}
    for(size_t i=0;i<T.size();i++){ auto&s=T[i]; D L=dd(s.a,s.b); if(L<.01||L>.3) continue; int na=-1,nb=-1,ia=0,ib=0; for(size_t j=0;j<T.size();j++) if(j!=i&&dd(T[j].a,T[j].b)>.01){ if(dpo(s.a,T[j].a,T[j].b)<.015){na=j;ia++;} if(dpo(s.b,T[j].a,T[j].b)<.015){nb=j;ib++;}} if(ia!=1||ib!=1||na==nb) continue;
        auto&a=T[na],&b=T[nb]; if(fabs((a.b.x-a.a.x)*(b.b.y-b.a.y)-(a.b.y-a.a.y)*(b.b.x-b.a.x))>.05*dd(a.a,a.b)*dd(b.a,b.b)) continue; bool ukryty=0; for(int k:oj) if(dob(OJ[k],s.a)<=0&&dob(OJ[k],s.b)<=0) ukryty=1; if(!ukryty){suma+=.05; if(ile)++*ile;}}
    // rozgałęzienie w wolnym miejscu tuż przy własnym polu lub przelotce: ma być w ich środku albo co najmniej BL od nich
    vector<P> byl; for(auto&s0:T) for(P c:{s0.a,s0.b}){ bool ju=0; for(P x:byl) if(dd(x,c)<.1) ju=1; if(ju) continue; vector<P> u; for(auto&s:T) if(dpo(c,s.a,s.b)<.015) for(P e:{s.a,s.b}){ D m=dd(e,c); if(m<.1) continue; P r{(e.x-c.x)/m,(e.y-c.y)/m}; bool ma=0; for(P x:u) if(r.x*x.x+r.y*x.y>.98) ma=1; if(!ma) u.push_back(r);} if(u.size()<3||wzo(n,l,c)) continue; D m=INF; for(int k:oj) m=min(m,dob(OJ[k],c)); if(m>0&&m<BL){byl.push_back(c); suma+=.12; if(ile)++*ile;}}
    return suma;}
const int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
float STARA=getenv("STARA")?atof(getenv("STARA")):.85f;
bool DEB=getenv("DEB");
struct Siec{ // jedna grupa
    int n,l; vector<int> P0; vector<int> oj; vector<vector<int>> kl; // kl: skupiska = numery obiektów (>=0) i odcinków ręcznych (-1-i); punkty w polach miedzi
    vector<vector<P>> kpt; vector<D> kw;
};
bool blisko(const Ob&o,D x0,D y0,D x1,D y1,D m){return o.x0-m<x1&&o.x1+m>x0&&o.y0-m<y1&&o.y1+m>y0;}
bool dobry(int n,int l,const Od&s,const set<int>&pomin){ D x0=min(s.a.x,s.b.x),x1=max(s.a.x,s.b.x),y0=min(s.a.y,s.b.y),y1=max(s.a.y,s.b.y); int d=DOM[n];
    for(auto&o:OB) if(o.n!=n&&(o.m>>l&1)&&blisko(o,x0,y0,x1,y1,s.w/2+o.c[d])){ D q=o.g.empty()?doo(s.a,s.b,o.a,o.b)-o.r:dow(s.a,s.b,o.g); if(q-s.w/2<o.c[d]-.0005){if(DEB) printf("  %.3f %.3f %.3f %.3f do ksztaltu sieci %s %.3f < %.3f\n",s.a.x,s.a.y,s.b.x,s.b.y,o.n<0?"-":NZ[o.n].c_str(),q-s.w/2,o.c[d]); return 0;}}
    for(size_t i=0;i<SG.size();i++){auto&t=SG[i]; if(!t.zywy||t.n==n||t.l!=l) continue; D c=max(CTR[t.n][d],CTR[n][DOM[t.n]]); if(min(t.a.x,t.b.x)-c-1>x1||max(t.a.x,t.b.x)+c+1<x0||min(t.a.y,t.b.y)-c-1>y1||max(t.a.y,t.b.y)+c+1<y0) continue; if(doo(s.a,s.b,t.a,t.b)-(s.w+t.w)/2<c-.0005){if(DEB) printf("  %.3f %.3f %.3f %.3f do sciezki %s %.3f < %.3f\n",s.a.x,s.a.y,s.b.x,s.b.y,NZ[t.n].c_str(),doo(s.a,s.b,t.a,t.b)-(s.w+t.w)/2,c); return 0;}}
    return 1;}
struct Wyn{bool ok=0; vector<Od> t; D koszt=INF,wad=INF;};
Wyn licz(Siec&g,int pocz,D marg){
    Wyn R; int n=g.n,l=g.l,d=DOM[n]; D x0=INF,y0=INF,x1=-INF,y1=-INF; auto ro=[&](P p){x0=min(x0,p.x);x1=max(x1,p.x);y0=min(y0,p.y);y1=max(y1,p.y);};
    for(int i:g.P0){ro(SG[i].a);ro(SG[i].b);} for(auto&k:g.kpt) for(auto&p:k) ro(p);
    D m=1.6; int ix=(int)floor((x0-m)/S),iy=(int)floor((y0-m)/S),nx=(int)ceil((x1+m)/S)-ix+1,ny=(int)ceil((y1+m)/S)-iy+1; auto poz=[&](int k){return P{(ix+k%nx)*S,(iy+k/nx)*S};}; auto wez=[&](P p){int i=(int)lround(p.x/S)-ix,j=(int)lround(p.y/S)-iy; return i<0||j<0||i>=nx||j>=ny?-1:j*nx+i;};
    int N=nx*ny; map<D,vector<float>> K;
    auto obszar=[&](D a0,D b0,D a1,D b1,auto f){int i0=max(0,(int)floor(a0/S)-ix),i1=min(nx-1,(int)ceil(a1/S)-ix),j0=max(0,(int)floor(b0/S)-iy),j1=min(ny-1,(int)ceil(b1/S)-iy); for(int j=j0;j<=j1;j++) for(int i=i0;i<=i1;i++) f(j*nx+i,P{(ix+i)*S,(iy+j)*S});};
    set<int> moje(g.P0.begin(),g.P0.end()); set<int> wk; for(auto&k:g.kl) for(int i:k) if(i>=0) wk.insert(i);
    auto mapa=[&](D w)->vector<float>&{ auto it=K.find(w); if(it!=K.end()) return it->second; auto&M=K[w]; M.assign(N,1.f); 
        for(int i:g.P0){auto&s=SG[i]; obszar(min(s.a.x,s.b.x)-.05,min(s.a.y,s.b.y)-.05,max(s.a.x,s.b.x)+.05,max(s.a.y,s.b.y)+.05,[&](int k,P p){if(dpo(p,s.a,s.b)<.026) M[k]=STARA;});}
        D ex=EX[n]; auto stoi=[&](int k,D q,D c){ if(q<c+marg-1e-6) M[k]=1e9f; else if(ex>0&&q<c+ex) M[k]=max(M[k],2.f);};
        for(auto&o:OB) if(o.n!=n&&(o.m>>l&1)){ D c=o.c[d]+w/2,r=c+ex+marg; if(!blisko(o,(ix)*S,(iy)*S,(ix+nx)*S,(iy+ny)*S,r)) continue; obszar(o.x0-r,o.y0-r,o.x1+r,o.y1+r,[&](int k,P p){if(M[k]<1e8f) stoi(k,o.g.empty()?dpo(p,o.a,o.b)-o.r:dpw(p,o.g),c);});}
        for(size_t i=0;i<SG.size();i++){auto&t=SG[i]; if(!t.zywy||t.l!=l||moje.count(i)) continue; D c=t.n==n?w/2+t.w/2+.12:max(CTR[t.n][d],CTR[n][DOM[t.n]])+w/2+t.w/2,r=c+ex+marg; obszar(min(t.a.x,t.b.x)-r,min(t.a.y,t.b.y)-r,max(t.a.x,t.b.x)+r,max(t.a.y,t.b.y)+r,[&](int k,P p){ if(M[k]>1e8f) return; D q=dpo(p,t.a,t.b); if(t.n==n){if(q<c) M[k]=max(M[k],5.f);} else stoi(k,q,c);});}
        for(int i:g.oj){auto&o=OJ[i]; if(!o.maly) continue; D a,b,e,f; if(o.g.empty()){a=o.c.x-o.r;e=o.c.x+o.r;b=o.c.y-o.r;f=o.c.y+o.r;} else ram(o.g,a,b,e,f); bool moj=wk.count(i); D q=w/2-.02; obszar(a-q,b-q,e+q,f+q,[&](int k,P p){ if(M[k]>1e8f) return; D z=dob(o,p); if(z>=q) return; D u=p.x-o.c.x,v=p.y-o.c.y,pr=min(min(fabs(u),fabs(v)),fabs(fabs(u)-fabs(v))/1.41421); if(moj&&pr<(o.g.empty()?TV:TP)-.012) {M[k]*=(float)(1+4*pr); return;} if(wzo(n,l,p)) return; M[k]=max(M[k],!moj?60.f:z<=0?40.f:6.f);});}
        return M;};
    int nk=g.kl.size(); vector<char> jest(nk,0); vector<Od> T; vector<int> T_od; // drzewo
    struct Zr{P p;}; map<int,P> zr; // węzeł siatki -> dokładny punkt przyłączenia
    auto dodk=[&](int k){jest[k]=1; for(auto&p:g.kpt[k]){int i=wez(p); if(i>=0) zr[i]=p;} for(int i:g.kl[k]) if(i<0){auto&s=SG[-1-i]; D L=dd(s.a,s.b); int m=max(1,(int)(L/.05)); for(int t=0;t<=m;t++){P q{s.a.x+(s.b.x-s.a.x)*t/m,s.a.y+(s.b.y-s.a.y)*t/m}; int w=wez(q); if(w>=0&&!zr.count(w)&&dpo(poz(w),s.a,s.b)<.036) zr[w]=q;}}};
    vector<char> pier(N,2); auto przy=[&](int k){ if(pier[k]==2){ D m=INF; P p=poz(k); for(int i:g.oj) m=min(m,dob(OJ[i],p)); pier[k]=m>.03&&m<BL+.03&&!wzo(n,l,p);} return pier[k];};   // tuż przy własnym polu nie wolno się rozgałęzić
    dodk(pocz); D koszt=0; vector<float> dist; vector<int> z; int kr=0;
    while(true){ kr++; map<int,vector<pair<int,P>>> cel; int zost=0; for(int k=0;k<nk;k++) if(!jest[k]){zost++; for(auto&p:g.kpt[k]){int i=wez(p); if(i>=0) cel[i].push_back({k,p});} for(int i:g.kl[k]) if(i<0){auto&s=SG[-1-i]; for(P p:{s.a,s.b}){int w=wez(p); if(w>=0) cel[w].push_back({k,p});}}} if(!zost) break;
        // szerokość: stara szerokość przy celu; liczone osobno dla każdej szerokości, wygrywa najtańsza droga
        set<D> sz; for(int k=0;k<nk;k++) if(!jest[k]) sz.insert(g.kw[k]); D naj=INF; vector<int> dr; D nw=0; int ncel=-1; P nc{0,0};
        for(D w:sz){ auto&M=mapa(w); dist.assign((size_t)N*9,1e17f); z.assign((size_t)N*9,-1); typedef pair<float,int> Q; priority_queue<Q,vector<Q>,greater<Q>> q; for(auto&s:zr) if(M[s.first]<1e8f&&!przy(s.first)){dist[s.first*9+8]=0;q.push({0,s.first*9+8});}
            while(!q.empty()){auto [c,u]=q.top();q.pop(); if(c>dist[u]) continue; if(c>=naj) break; int k=u/9,kie=u%9; auto it=cel.find(k); if(it!=cel.end()&&kie<8){ bool tr=0; for(auto&[kk,pp]:it->second) if(g.kw[kk]==w){naj=c;nw=w;ncel=kk;nc=pp;tr=1;break;} if(tr){dr.clear(); for(int v=u;v>=0;v=z[v]) dr.push_back(v/9); reverse(dr.begin(),dr.end()); break;}}
                int i=k%nx,j=k/nx; for(int e=0;e<8;e++){ int sk=0; if(kie<8){sk=abs(e-kie); sk=min(sk,8-sk); if(sk>1) continue;} int a=i+DX[e],b=j+DY[e]; if(a<0||b<0||a>=nx||b>=ny) continue; int v=b*nx+a; if(M[v]>1e8f) continue; float nc2=c+(e&1?1.41421f:1.f)*(float)S*.5f*(M[k]+M[v])+(sk?.25f:0.f); if(nc2<dist[v*9+e]){dist[v*9+e]=nc2;z[v*9+e]=u;q.push({nc2,v*9+e});}}
            }}
        if(ncel<0){if(DEB) printf("  brak drogi, zostalo %d\n",zost); return R;} koszt+=naj;
        // dokładna geometria: proste przez dokładne końce, załamania na przecięciach; drobne uskoki (do 0,3 mm) znikają: przesunięcie wchodzi w sąsiednie załamanie albo chowa się pod polem na końcu
        P A=zr[dr[0]],B=nc; vector<int> k0; vector<P> w0; for(size_t i=0;i+1<dr.size();i++){int e=0,dx=dr[i+1]%nx-dr[i]%nx,dy=dr[i+1]/nx-dr[i]/nx; for(;e<8;e++) if(DX[e]==dx&&DY[e]==dy) break; if(k0.empty()||k0.back()!=e){k0.push_back(e);w0.push_back(poz(dr[i]));}} P kon=poz(dr.back());
        auto zloz=[&](vector<int> ki,vector<P> wl,int gdzie)->vector<P>{ int m=ki.size(); if(!m) return {A,B};
            if(m==1){ D ax=DX[ki[0]],ay=DY[ki[0]],q=ax*ax+ay*ay; D s=((B.x-A.x)*ay-(B.y-A.y)*ax)/q; if(fabs(s)*sqrt(q)<.005) return {A,B}; if(gdzie==0) return {A,P{A.x+s*ay,A.y-s*ax},B}; return {A,P{B.x-s*ay,B.y+s*ax},B}; }
            wl[0]=A; wl[m-1]=B; vector<P> pk{A}; for(int i=0;i+1<m;i++){ P p=wl[i],q=wl[i+1]; D ax=DX[ki[i]],ay=DY[ki[i]],bx=DX[ki[i+1]],by=DY[ki[i+1]],de=ax*by-ay*bx; if(fabs(de)<1e-9) return {}; D t=((q.x-p.x)*by-(q.y-p.y)*bx)/de; P r{p.x+ax*t,p.y+ay*t}; if((r.x-pk.back().x)*ax+(r.y-pk.back().y)*ay<-1e-6) return {}; pk.push_back(r);}
            D ax=DX[ki[m-1]],ay=DY[ki[m-1]]; P r=pk.back(); if((B.x-r.x)*ax+(B.y-r.y)*ay<-1e-6) return {}; pk.push_back(B); return pk;};
        vector<pair<vector<int>,vector<P>>> wer{{k0,w0}}; auto utnij=[&](vector<int>&ki,vector<P>&wl,D gr){ auto kn=[&](size_t i){return i+1<wl.size()?wl[i+1]:kon;}; while(ki.size()>1&&dd(wl[0],kn(0))<gr){ki.erase(ki.begin());wl.erase(wl.begin());} P k2=kon; while(ki.size()>1&&dd(wl.back(),k2)<gr){k2=wl.back();ki.pop_back();wl.pop_back();}};
        for(D gr:{.081,.15}) for(D us:{0.,.16,.31}) for(int lin=0;lin<2;lin++){ if(us==0&&lin) continue; auto ki=k0; auto wl=w0; for(int pow=0;pow<20;pow++){ bool zm=0; for(size_t k=1;k+1<ki.size();k++) if(ki[k-1]==ki[k+1]&&dd(wl[k],wl[k+1])<us){ if(lin) wl[k-1]=wl[k+1]; ki.erase(ki.begin()+k,ki.begin()+k+2); wl.erase(wl.begin()+k,wl.begin()+k+2); zm=1; break;} if(!zm) break;} utnij(ki,wl,gr); wer.push_back({ki,wl});}
        vector<Od> now; D nwad=INF,ndl=INF; for(auto&[ki,wl]:wer) for(int gd=0;gd<(ki.size()==1?2:1);gd++){ auto pk=zloz(ki,wl,gd); if(pk.empty()) continue; vector<Od> pr; D dl=0; for(size_t i=0;i+1<pk.size();i++) if(dd(pk[i],pk[i+1])>1e-4){pr.push_back({pk[i],pk[i+1],nw}); dl+=dd(pk[i],pk[i+1])+.05;} if(pr.empty()) pr.push_back({A,B,nw}); auto X=T; X.insert(X.end(),pr.begin(),pr.end()); D q=wada(n,l,X,g.oj); if(q>nwad+1e-9||(q>nwad-1e-9&&dl>=ndl)) continue; bool ok=1; for(auto&s:pr) if(!dobry(n,l,s,moje)){ok=0;break;} if(ok){now=pr;nwad=q;ndl=dl;}}
        if(now.empty()) return R;
        for(auto&s:now){ T.push_back(s);
            D L=dd(s.a,s.b); int m=max(1,(int)(L/.05)); for(int t=0;t<=m;t++){P q{s.a.x+(s.b.x-s.a.x)*t/m,s.a.y+(s.b.y-s.a.y)*t/m}; int w=wez(q); if(w>=0&&!zr.count(w)&&dpo(poz(w),s.a,s.b)<.036){ P u=poz(w); D tt=max(0.,min(1.,((u.x-s.a.x)*(s.b.x-s.a.x)+(u.y-s.a.y)*(s.b.y-s.a.y))/(L*L+1e-12))); zr[w]=P{s.a.x+tt*(s.b.x-s.a.x),s.a.y+tt*(s.b.y-s.a.y)};}}
            for(auto&KM:K){auto&M=KM.second; D c=s.w/2+KM.first/2+.1; obszar(min(s.a.x,s.b.x)-c,min(s.a.y,s.b.y)-c,max(s.a.x,s.b.x)+c,max(s.a.y,s.b.y)+c,[&](int k,P p){if(M[k]<4&&dpo(p,s.a,s.b)<c) M[k]=4;});} }
        dodk(ncel);
    }
    R.ok=1; R.t=T; R.koszt=koszt; return R;}
int main(int c,char**v){ ifstream f(v[1]); string L; while(getline(f,L)){istringstream s(L); string t; s>>t; auto wie=[&](W&g){int k;s>>k;g.resize(k);for(auto&p:g)s>>p.x>>p.y;};
        if(t=="SIEC"){string a;int d;D e;s>>a>>d>>e; array<D,8> q; for(D&x:q)s>>x; NZ.push_back(a);DOM.push_back(d);EX.push_back(e);CTR.push_back(q);}
        else if(t=="OW"){Ob o;s>>o.n>>o.m;for(D&x:o.c)s>>x;wie(o.g);o.r=0;ram(o.g,o.x0,o.y0,o.x1,o.y1);OB.push_back(o);}
        else if(t=="OO"){Ob o;s>>o.n>>o.m;for(D&x:o.c)s>>x;s>>o.a.x>>o.a.y>>o.b.x>>o.b.y>>o.r;o.x0=min(o.a.x,o.b.x)-o.r;o.x1=max(o.a.x,o.b.x)+o.r;o.y0=min(o.a.y,o.b.y)-o.r;o.y1=max(o.a.y,o.b.y)+o.r;OB.push_back(o);}
        else if(t=="S"){Sg o;s>>o.n>>o.l>>o.src>>o.a.x>>o.a.y>>o.b.x>>o.b.y>>o.w;o.zywy=1;o.gr=-1;SG.push_back(o);}
        else if(t=="J"){Oj o;int m;s>>o.nz>>o.n>>o.m>>o.c.x>>o.c.y>>o.r>>m;o.maly=m;wie(o.g);OJ.push_back(o);}
        else if(t=="Z"){Zo o;s>>o.n>>o.l;wie(o.g);ram(o.g,o.x0,o.y0,o.x1,o.y1);ZO.push_back(o);}}
    int wsz=getenv("WSZYSTKIE")?1:0; const char*tyl=getenv("SIEC"); int np0=SG.size(); FILE*o=fopen(v[2],"w"); int ok=0,nie=0; D sp=0,sn=0; vector<char> usun(SG.size(),0); vector<pair<int,int>> grupy;
    for(int runda=0;runda<(c>3?atoi(v[3]):2);runda++){ int zmian=0; ok=nie=0; string rap;
      for(int n=0;n<(int)NZ.size();n++) for(int l=0;l<4;l++){ if(tyl&&NZ[n]!=tyl) continue;
        vector<int> I; for(size_t i=0;i<SG.size();i++) if(SG[i].zywy&&SG[i].n==n&&SG[i].l==l) I.push_back(i); if(I.empty()) continue; bool prog=0; for(int i:I) prog|=!SG[i].src; if(!prog) continue;
        vector<int> J; for(size_t i=0;i<OJ.size();i++) if(OJ[i].n==n&&(OJ[i].m>>l&1)) J.push_back(i); vector<int> Z; for(size_t i=0;i<ZO.size();i++) if(ZO[i].n==n&&ZO[i].l==l) Z.push_back(i);
        // graf styków: 0..|I| odcinki, potem obiekty, potem pola miedzi
        int ni=I.size(),nj=J.size(),nz=Z.size(); auto zrob=[&](bool zP){ vector<int> r(ni+nj+nz); for(size_t i=0;i<r.size();i++) r[i]=i; auto fnd=[&](int a){while(r[a]!=a) a=r[a]=r[r[a]]; return a;}; 
            for(int a=0;a<ni;a++){ auto&s=SG[I[a]]; if(!zP&&!s.src) continue; for(int b=0;b<a;b++){auto&t=SG[I[b]]; if(!zP&&!t.src) continue; if(doo(s.a,s.b,t.a,t.b)<.02) r[fnd(a)]=fnd(b);} for(int b=0;b<nj;b++){auto&q=OJ[J[b]]; D d=q.g.empty()?dpo(q.c,s.a,s.b)-q.r:dow(s.a,s.b,q.g); if(d<s.w/2-.03) r[fnd(a)]=fnd(ni+b);} for(int b=0;b<nz;b++) if(wsr(s.a,ZO[Z[b]].g)||wsr(s.b,ZO[Z[b]].g)) r[fnd(a)]=fnd(ni+nj+b);}
            for(int a=0;a<nj;a++){ for(int b=0;b<a;b++){auto&p=OJ[J[a]],&q=OJ[J[b]]; if(dob(p,q.c)<=1e-9||dob(q,p.c)<=1e-9||(p.g.empty()&&q.g.empty()&&dd(p.c,q.c)<p.r+q.r-.02)) r[fnd(ni+a)]=fnd(ni+b);} for(int b=0;b<nz;b++) if(wsr(OJ[J[a]].c,ZO[Z[b]].g)) r[fnd(ni+a)]=fnd(ni+nj+b);}
            vector<int> w(r.size()); for(size_t i=0;i<r.size();i++) w[i]=fnd(i); return w;};
        auto G=zrob(1),K=zrob(0); map<int,vector<int>> gr; for(int a=0;a<ni;a++) if(!SG[I[a]].src) gr[G[a]].push_back(I[a]);
        for(auto&[id,L0]:gr){ Siec g; g.n=n;g.l=l;g.P0=L0;g.oj=J; vector<Od> st; for(int a=0;a<ni;a++) if(G[a]==id) st.push_back({SG[I[a]].a,SG[I[a]].b,SG[I[a]].w}); int w0=0; vector<int> jg; for(int b=0;b<nj;b++) if(G[ni+b]==id) jg.push_back(J[b]); D wd=wada(n,l,st,jg,&w0); if(w0==0&&!wsz) continue;
            map<int,int> num; auto kl=[&](int e)->int{auto it=num.find(K[e]); if(it!=num.end()) return it->second; int k=num.size(); num[K[e]]=k; g.kl.push_back({}); g.kpt.push_back({}); g.kw.push_back(0); return k;};
            for(int b=0;b<nj;b++) if(G[ni+b]==id){int k=kl(ni+b); g.kl[k].push_back(J[b]); auto&q=OJ[J[b]]; size_t ile=g.kpt[k].size(); if(!q.maly) for(int i:L0) for(P p:{SG[i].a,SG[i].b}) if(dob(q,p)<=0) g.kpt[k].push_back(p); if(g.kpt[k].size()==ile) g.kpt[k].push_back(q.c);}   // duże pole (> 8 mm2): stare miejsce wejścia
            for(int a=0;a<ni;a++) if(G[a]==id&&SG[I[a]].src){int k=kl(a); g.kl[k].push_back(-1-I[a]);}
            for(int b=0;b<nz;b++) if(G[ni+nj+b]==id){int k=kl(ni+nj+b); for(int i:L0) for(P p:{SG[i].a,SG[i].b}) if(wsr(p,ZO[Z[b]].g)) g.kpt[k].push_back(p);}
            // szerokość starych odcinków przy skupisku
            for(size_t k=0;k<g.kl.size();k++){ for(int i:L0){auto&s=SG[i]; for(P p:g.kpt[k]) if(dpo(p,s.a,s.b)<.4) g.kw[k]=max(g.kw[k],s.w); for(int e:g.kl[k]) if(e<0&&doo(s.a,s.b,SG[-1-e].a,SG[-1-e].b)<.02) g.kw[k]=max(g.kw[k],s.w); for(int e:g.kl[k]) if(e>=0&&!OJ[e].g.empty()&&dow(s.a,s.b,OJ[e].g)<s.w/2) g.kw[k]=max(g.kw[k],s.w);} }
            { D mx=0; for(int i:L0) mx=max(mx,SG[i].w); for(D&x:g.kw) if(x==0) x=mx; }
            int nk=g.kl.size(); if(nk<2) {char b[300]; snprintf(b,300,"pojedyncze skupisko %s w%d\n",NZ[n].c_str(),l); rap+=b; nie++; continue;}
            if(DEB){printf(" stare odcinki:\n"); for(int i:L0) dobry(n,l,{SG[i].a,SG[i].b,SG[i].w},{}); printf(" nowe:\n");} for(int i:L0) SG[i].zywy=0; Wyn naj; vector<Od> rek; for(int a=0;a<ni;a++) if(G[a]==id&&SG[I[a]].src) rek.push_back({SG[I[a]].a,SG[I[a]].b,SG[I[a]].w});
            for(D mg:{0.,.03}) for(int p=0;p<min(nk,12);p++){Wyn r=licz(g,p,mg); if(!r.ok) continue; auto T=r.t; T.insert(T.end(),rek.begin(),rek.end()); r.wad=wada(n,l,T,jg); if(r.wad<naj.wad-1e-6||(r.wad<naj.wad+1e-6&&r.koszt<naj.koszt-1e-6)) naj=r;}
            D l0=0,l1=0; for(int i:L0) l0+=dd(SG[i].a,SG[i].b); for(auto&s:naj.t) l1+=dd(s.a,s.b);
            char b[400]; if(naj.ok&&(naj.wad<wd-1e-6||(wsz&&naj.wad<=wd))){ for(auto&s:naj.t) SG.push_back({n,l,0,s.a,s.b,s.w,1,-1}); ok++; zmian++; sp+=l0; sn+=l1; if(naj.wad>0){snprintf(b,400,"zostaje %.2f z %.2f %s w%d %.1f %.1f\n",naj.wad,wd,NZ[n].c_str(),l,SG[L0[0]].a.x,SG[L0[0]].a.y); rap+=b;} if(l1>l0+1.5){snprintf(b,400,"dłuższe %.1f -> %.1f %s w%d %.1f %.1f\n",l0,l1,NZ[n].c_str(),l,SG[L0[0]].a.x,SG[L0[0]].a.y); rap+=b;} }
            else { for(int i:L0) SG[i].zywy=1; nie++; snprintf(b,400,"bez zmian: %s w%d wada %.2f nowa %.2f skupisk %d przy %.1f %.1f %s\n",NZ[n].c_str(),l,wd,naj.ok?naj.wad:-1.,nk,SG[L0[0]].a.x,SG[L0[0]].a.y,jg.empty()?"":OJ[jg[0]].nz.c_str()); rap+=b;}
        }}
      printf("runda %d: poprawione %d, bez zmian %d\n",runda,ok,nie); if(runda+1==(c>3?atoi(v[3]):2)||!zmian){printf("%s",rap.c_str()); break;} }
    for(size_t i=0;i<SG.size();i++){ if((int)i<np0&&!SG[i].src&&!SG[i].zywy) fprintf(o,"U %d\n",(int)i); if((int)i>=np0&&SG[i].zywy) fprintf(o,"N %s %d %.4f %.4f %.4f %.4f %.3f\n",NZ[SG[i].n].c_str(),SG[i].l,SG[i].a.x,SG[i].a.y,SG[i].b.x,SG[i].b.y,SG[i].w); }
    fclose(o); printf("długość zmienionych: %.0f -> %.0f mm\n",sp,sn);}
