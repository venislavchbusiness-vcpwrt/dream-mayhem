#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){v3 r={x,y,z};return r;}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}static inline v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);}static inline v3 mulv(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline float len(v3 a){return sqrtf(dot(a,a));}static inline v3 nrm(v3 a){return mul(a,1.f/(len(a)+1e-9f));}
static inline float mx(float a,float b){return a>b?a:b;}static inline float mn(float a,float b){return a<b?a:b;}static inline float cl(float v,float a,float b){return v<a?a:v>b?b:v;}
static inline float mix(float a,float b,float t){return a+(b-a)*t;}static inline v3 mixv(v3 a,v3 b,float t){return V(mix(a.x,b.x,t),mix(a.y,b.y,t),mix(a.z,b.z,t));}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float h3(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return((h^(h>>16))&0xffffff)/16777215.f;}
static float noi(v3 p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 return mix(mix(mix(h3(x,y,z),h3(x+1,y,z),a),mix(h3(x,y+1,z),h3(x+1,y+1,z),a),b),mix(mix(h3(x,y,z+1),h3(x+1,y,z+1),a),mix(h3(x,y+1,z+1),h3(x+1,y+1,z+1),a),b),c);}
static float fbm(v3 p,int o){float s=0,a=.5;while(o--){s+=a*noi(p);p=V(p.x*2.03f+7.1f,p.y*2.03f+3.7f,p.z*2.03f+1.3f);a*=.5f;}return s;}
/* shapes */
static inline float sph(v3 p,v3 c,float r){return len(sub(p,c))-r;}
static inline float ell(v3 p,v3 c,v3 r){v3 q=sub(p,c),a=V(q.x/r.x,q.y/r.y,q.z/r.z),b=V(q.x/(r.x*r.x),q.y/(r.y*r.y),q.z/(r.z*r.z));float k=len(a),g=len(b);return k*(k-1)/(g+1e-6f);}
static inline float cap(v3 p,v3 a,v3 b,float ra,float rb){v3 pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-mix(ra,rb,h);}
static inline float box(v3 p,v3 c,v3 h,float r){v3 q=V(fabsf(p.x-c.x)-h.x+r,fabsf(p.y-c.y)-h.y+r,fabsf(p.z-c.z)-h.z+r);return len(V(mx(q.x,0),mx(q.y,0),mx(q.z,0)))+mn(mx(q.x,mx(q.y,q.z)),0)-r;}
static inline float cylx(v3 p,v3 c,float h,float r,float e){float dx=fabsf(p.x-c.x)-h+e,dr=hypotf(p.y-c.y,p.z-c.z)-r+e;return mn(mx(dx,dr),0)+hypotf(mx(dx,0),mx(dr,0))-e;}
static inline float cyly(v3 p,v3 c,float h,float r,float e){float dx=fabsf(p.y-c.y)-h+e,dr=hypotf(p.x-c.x,p.z-c.z)-r+e;return mn(mx(dx,dr),0)+hypotf(mx(dx,0),mx(dr,0))-e;}
static inline float cylz(v3 p,v3 c,float h,float r,float e){float dx=fabsf(p.z-c.z)-h+e,dr=hypotf(p.x-c.x,p.y-c.y)-r+e;return mn(mx(dx,dr),0)+hypotf(mx(dx,0),mx(dr,0))-e;}
static inline float torz(v3 p,v3 c,float R,float r){float q=hypotf(p.x-c.x,p.y-c.y)-R;return hypotf(q,p.z-c.z)-r;}
static inline float smin(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static inline v3 ry(v3 p,float a){float c=cosf(a),s=sinf(a);return V(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);}static inline v3 rz(v3 p,float a){float c=cosf(a),s=sinf(a);return V(c*p.x-s*p.y,s*p.x+c*p.y,p.z);}static inline v3 rx(v3 p,float a){float c=cosf(a),s=sinf(a);return V(p.x,c*p.y-s*p.z,s*p.y+c*p.z);}
typedef struct{float d;int m;}hit;static inline void U(hit*h,float d,int m){if(d<h->d){h->d=d;h->m=m;}}
typedef struct{v3 c;float rough,metal;v3 em;}mat;static inline v3 hexc(unsigned h){v3 c=V((h>>16&255)/255.f,(h>>8&255)/255.f,(h&255)/255.f);return V(powf(c.x,2.2f),powf(c.y,2.2f),powf(c.z,2.2f));}
static inline mat M(unsigned h,float r,float m){mat a={hexc(h),r,m,{0,0,0}};return a;}
typedef hit(*mapf)(v3);typedef mat(*matf)(int,v3,v3);
typedef struct{mapf map;matf mt;float x0,y0,w,h,ppu,z0,z1,k;int W,H;unsigned char*o;int ssn;float amb,rim;float shd;}job;static job J;static int nextrow;static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static v3 KEY,FILL;static void(*rowhook)(float);static void(*pixhook)(float,float);
static v3 grad(v3 p,float e){float d=J.map(p).d;return nrm(V(J.map(V(p.x+e,p.y,p.z)).d-d,J.map(V(p.x,p.y+e,p.z)).d-d,J.map(V(p.x,p.y,p.z+e)).d-d));}
static v3 shade(v3 p,v3 rd,int m,float px){v3 n=grad(p,px*.6f);mat a=J.mt(m,p,n);v3 v=mul(rd,-1);
 float sh=1;if(J.shd>0){float t=px*4;for(int i=0;i<26&&t<J.shd;i++){float d=J.map(add(add(p,mul(n,px*2)),mul(KEY,t))).d;sh=mn(sh,9*d/t);if(sh<.02f)break;t+=cl(d,px*1.5f,J.shd*.12f);}sh=cl(sh,0,1);}
 float ao=0,w=1,st=J.shd*.035f;for(int i=1;i<=5;i++){float h=st*i*i*.35f+px;ao+=w*(h-J.map(add(p,mul(n,h))).d)/h;w*=.62f;}ao=cl(1-ao*.62f,0,1);
 float nl=mx(dot(n,KEY),0)*sh,nf=mx(dot(n,FILL),0),sky=.5f+.5f*n.y;v3 key=V(3.5f,3.15f,2.7f),fil=V(.20f,.30f,.42f);
 v3 amb=mul(mixv(V(.06f,.075f,.07f),V(.27f,.37f,.45f),sky),J.amb*ao);
 v3 L=add(add(mul(key,nl),mul(fil,nf*ao)),amb);v3 h=nrm(add(KEY,v));float g=mix(140,6,sqrtf(a.rough)),sp=powf(mx(dot(n,h),0),g)*(g+8)/28*(1-a.rough*.75f);
 float fr=powf(1-mx(dot(n,v),0),4);v3 f0=mixv(V(.045f,.045f,.045f),a.c,a.metal);v3 r=sub(rd,mul(n,2*dot(rd,n)));float env=ss(-.25f,.75f,r.y);v3 ev=mul(mixv(V(.05f,.06f,.06f),V(.75f,.92f,1.05f),env),ao);
 v3 c=mulv(mul(a.c,1-a.metal*.85f),mul(L,.42f));c=add(c,mulv(f0,mul(key,sp*nl*1.1f)));c=add(c,mulv(mixv(f0,V(1,1,1),fr*(1-a.rough)),mul(ev,.75f-.5f*a.rough)));
 float rim=powf(1-mx(dot(n,v),0),2.6f)*mx(.15f+.85f*n.y,0)*J.rim*ao;c=add(c,mul(V(.62f,.85f,1.f),rim*(.34f+.6f*len(a.c))));return add(c,a.em);}
static float tone(float x){x*=1.12f;x=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);return powf(cl(x,0,1),1/2.2f);}
static void*work(void*u){(void)u;int n=J.ssn;for(;;){pthread_mutex_lock(&mu);int y=nextrow++;pthread_mutex_unlock(&mu);if(y>=J.H)break;if(rowhook)rowhook(J.y0+J.h-(y+.5f)/J.ppu);
 for(int x=0;x<J.W;x++){if(pixhook&&x%16==0)pixhook(J.x0+x/J.ppu,J.y0+J.h-(y+.5f)/J.ppu);v3 S={0,0,0};float A=0;for(int k=0;k<n*n;k++){float X=J.x0+(x+((k%n)+.5f)/n)/J.ppu,Y=J.y0+J.h-(y+((k/n)+.5f)/n)/J.ppu;
  v3 rd=nrm(V(0,-J.k,-1)),ro=V(X,Y+J.k*J.z1,J.z1);float t=0,tm=(J.z1-J.z0)*sqrtf(1+J.k*J.k),px=1/J.ppu;int ok=0;hit h;for(int i=0;i<110&&t<tm;i++){h=J.map(add(ro,mul(rd,t)));if(h.d<px*.22f){ok=1;break;}t+=h.d*.82f;}
  if(ok){v3 c=shade(add(ro,mul(rd,t)),rd,h.m,px);S=add(S,V(tone(c.x),tone(c.y),tone(c.z)));A+=1;}}
  unsigned char*o=J.o+4*(y*J.W+x);if(A>0){o[0]=cl(S.x/A*255+.5f,0,255);o[1]=cl(S.y/A*255+.5f,0,255);o[2]=cl(S.z/A*255+.5f,0,255);}o[3]=A/(n*n)*255+.5f;}}return 0;}
static void render(const char*f,mapf m,matf q,float x0,float y0,float w,float h,float ppu,float z0,float z1,float k,int n,float shd){J=(job){m,q,x0,y0,w,h,ppu,z0,z1,k,(int)(w*ppu),(int)(h*ppu),0,n,1.f,1.f,shd};J.o=calloc(J.W*J.H,4);nextrow=0;pthread_t a,b;pthread_create(&a,0,work,0);pthread_create(&b,0,work,0);pthread_join(a,0);pthread_join(b,0);FILE*p=fopen(f,"wb");fwrite(&J.W,4,1,p);fwrite(&J.H,4,1,p);fwrite(J.o,4,J.W*J.H,p);fclose(p);free(J.o);}
