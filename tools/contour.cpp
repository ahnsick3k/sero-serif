#include <cmath>
#include <algorithm>
#include <vector>
using namespace std;
struct V {
 double x,y;
 V operator+(V q)const{return{x+q.x,y+q.y};}
 V operator-(V q)const{return{x-q.x,y-q.y};}
 V operator*(double v)const{return{x*v,y*v};}
 double dot(V q)const{return x*q.x+y*q.y;}
 V unit()const{return (*this)*(1/sqrt(max(.001,dot(*this))));}
 V perp()const{return {-y,x};}
};
struct Sample{V p,n;int contour;};
struct Point{V p,normal;int contour;double inside=160,outside=200;};
// Estimate local clearance on both sides of the outline. Keep identical
// point order and quadratic flags in every master.
extern "C" void shape(int count,int* ends,int* xy,unsigned char* on,int kind,int* output){
 int n=ends[count-1]+1;
 vector<Point> pts(n);
 vector<Sample> edges;
 for(int i=0;i<n;i++) pts[i].p={(double)xy[2*i],(double)xy[2*i+1]};
 for(int c=0,start=0;c<count;start=ends[c++]+1){
  int last=ends[c];
  for(int i=start;i<=last;i++){
   int a=i==start?last:i-1,b=i==last?start:i+1;
   V p=pts[i].p,u=pts[a].p,v=pts[b].p;
   pts[i].contour=c; V l=(p-u).unit(),r=(v-p).unit();
   if(l.dot(l)<.1) l=r;
   if(r.dot(r)<.1) r=l;
   V nm=(l+r).perp();
   pts[i].normal=nm*(1/max(.79,1+l.dot(r)));
   if(on[i]&1){
    if(on[b]&1){
     V d=v-p; int k=1+sqrt(d.dot(d))/14;
     for(int j=0;j<k;j++)edges.push_back({p+d*(double(j)/k),r.perp(),c});
    }
   }else{
    if(!(on[a]&1)) u=(u+p)*.5;
    if(!(on[b]&1)) v=(v+p)*.5;
    V d=v-u;
    int k=2+sqrt(d.dot(d))/12;
    for(int j=0;j<k;j++){
     double t=double(j)/k,s=1-t;
     edges.push_back({u*(s*s)+p*(2*s*t)+v*(t*t),((p-u)*s+(v-p)*t).unit().perp(),c});
    }
   }
  }
 }
 vector<double> left(count,180),right(count,180);
 for(auto &q:pts){
  V normal=q.normal.unit();
  for(auto &e:edges){
   V d=e.p-q.p;
   if(q.contour!=e.contour && abs(d.y)<34 && abs(d.x)<125 && normal.x*d.x>0 && abs(normal.x)>.38){
      auto &cap=(d.x>0?right:left)[q.contour];
      cap=min(cap,abs(d.x)+1.3*abs(d.y));
   }
   if(abs(d.x)>155||abs(d.y)>155||normal.dot(e.n)>-.48)continue;
   double cross=d.dot(normal),dd=d.dot(d);
   if(dd<1||cross*cross<dd*.54)continue;
   double diam=dd/abs(cross);
   if(cross>0)q.outside=min(q.outside,diam);
   else q.inside=min(q.inside,diam);
  }
 }
 for(int j=0;j<6;j++){
  bool narrow=j>=3;
  int w=j%3; // regular, thin, black
  double sx=kind==1?(narrow?.58:.725):(kind==2?(narrow?.90:1):1);
  double sy=kind==1?.922:1;
  double stem=kind==1?(narrow?11.5:9.5):(kind==2?0:0);
  double hair=kind==1?-9:(kind==2?0:0);
  if(w==1){stem=kind==1?(narrow?-8.5:-11.7):-20;hair=kind==1?-14.0:-7;}
  if(w==2){stem=kind==1?(narrow?24:30):24;hair=kind==1?3.5:10;}
  for(int i=0;i<n;i++){
   auto &q=pts[i];V norm=q.normal;
   double capX=(norm.x>0?right:left)[q.contour];
   double dx=clamp(stem,-q.inside*.34*sx,min(q.outside*.32,capX*.36+2)*sx);
   if(kind==2) dx=clamp(stem,-q.inside*.38*sx,q.outside*.32*sx);
   double dy=clamp(hair,-q.inside*.32*sy,q.outside*.30*sy);
   if(w==1 && kind==2)dy=clamp(hair-5*abs(norm.x),-q.inside*.375*sy,q.outside*.30*sy);
   int k=2*(i+j*n);
   output[k]=round(q.p.x*sx+dx*norm.x);
   output[k+1]=round((q.p.y-390)*sy+375+dy*norm.y+(kind==1?0:15));
  }
 }
}
// Measure the shortest horizontal clearance to the redrawn medial.
// Include both point and inter-point positions and allow a little vertical air.
extern "C" int fit(int count,int* ends,int* xy,int stem,int parts,int target){
 const int bands=600;
 int left[bands],right[bands];
 fill_n(left,bands,3000); fill_n(right,bands,-3000);
 int base=3000;
 int begin=stem?ends[stem-1]+1:0,stop=ends[stem+parts-1];
 for(int i=begin;i<=stop;i++)base=min(base,xy[i*2+1]);
 for(int c=0,start=0;c<count;start=ends[c++]+1){
  bool medial=c>=stem && c<stem+parts;
  int top=-3000;
  for(int i=start;i<=ends[c];i++)top=max(top,xy[i*2+1]);
  if(!medial && top<base+38) continue;
  for(int i=start;i<=ends[c];i++){
   int next=(i==ends[c]?start:i+1);
   int u=xy[i*2],v=xy[i*2+1],du=xy[next*2]-u,dv=xy[next*2+1]-v;
   int n=1+abs(dv)/3;
   for(int j=0;j<n;j++){
    int x=u+du*j/n,y=(v+dv*j/n+400)/3;
    if(y<2||y>=bands-2)continue;
    if(medial)left[y]=min(left[y],x);
    else for(int z=-2;z<=2;z++)right[y+z]=max(right[y+z],x-abs(z));
   }
  }
 }
 int move=0;
 for(int i=0;i<bands;i++)move=max(move,target+right[i]-left[i]);
 return min(42,move);
}
