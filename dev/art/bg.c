#include "core.h"
enum{BR=1,BAND,TOW,STE,BLD,SNO,PI,WI};typedef struct{int t,m;float a[7];float z;}pr;static pr P[4000];static int n;static __thread int L[600],nl;static __thread float cz;
static int sd=11;static float R(){sd=(sd*16807LL)%2147483647;return sd/2147483647.f;}
static void ad(int t,int m,float a,float b,float c,float d,float e,float f,float g){P[n].t=t;P[n].m=m;float q[]={a,b,c,d,e,f,g};memcpy(P[n].a,q,28);n++;}
static float ev(pr*q,v3 p){float*a=q->a;if(q->t==0)return box(p,V(a[0],a[1],a[2]),V(a[3],a[4],a[5]),a[6]);if(q->t==1)return cap(p,V(a[0],a[1],a[2]),V(a[3],a[4],a[5]),a[6],a[6]);if(q->t==2){float t=cl((p.y-a[1])/a[3],0,1);float r=mix(a[4],a[5],t);return mx(hypotf(p.x-a[0],p.z-a[2])-r,mx(a[1]-p.y,p.y-a[1]-a[3]))*.9f;}
 float t=cl((p.y-a[1])/a[3],0,1.0f);float r=a[4]*(.62f+.95f*(t-.72f)*(t-.72f));return mx(hypotf(p.x-a[0],p.z-a[2])-r,mx(a[1]-p.y,p.y-a[1]-a[3]))*.75f;}
static hit map(v3 p){hit h={90,0};for(int i=0;i<nl;i++){float d=ev(P+L[i],p);if(d<h.d){h.d=d;h.m=P[L[i]].m;}}return h;}
static mat mt(int m,v3 p,v3 nn){float g=fbm(mul(p,.03f),5),r=ss(.5f,.68f,fbm(V(p.x*.05f,p.y*.012f,p.z*.05f),4));mat a;switch(m){case BR:{a=M(0x6f6a66,.9f,0);float b=fmodf(p.y+4000,96);if(p.y>330&&b<44)a.c=hexc(0x9c4a3c);a.c=mul(a.c,.5f+.9f*g);a.c=mixv(a.c,hexc(0x3a2a20),.5f*r);break;}case TOW:a=M(0x77807e,.95f,0);a.c=mul(a.c,.5f+.9f*g);a.c=mixv(a.c,hexc(0x453a30),.5f*r);break;case STE:case PI:a=M(m==PI?0x6a5a48:0x4a5459,.7f,.3f);a.c=mul(a.c,.5f+g);a.c=mixv(a.c,hexc(0x5a3622),.6f*r);break;
 case BLD:{a=M(0x666d6c,.92f,0);a.c=mul(a.c,.5f+.9f*g);a.c=mixv(a.c,hexc(0x40352b),.45f*r);float u=fmodf(p.x+5000,17),v=fmodf(p.y+5000,20);if(nn.z>.6f&&u>4&&u<13&&v>5&&v<14){float q=h3((int)((p.x+5000)/17),(int)((p.y+5000)/20),3);a=M(0x141c20,.2f,.2f);if(q<.10f)a.em=mul(hexc(0xff9a48),1.2f);}break;}case SNO:a=M(0xe3ebef,.8f,0);break;default:a=M(0x333333,.8f,0);}return a;}
static void ph(float X,float Y){nl=0;for(int i=0;i<n&&nl<600;i++){float*a=P[i].a;float x0,x1;if(P[i].t==0){x0=a[0]-a[3];x1=a[0]+a[3];}else if(P[i].t==1){x0=mn(a[0],a[3])-a[6];x1=mx(a[0],a[3])+a[6];}else{x0=a[0]-a[4]*1.2f;x1=a[0]+a[4]*1.2f;}if(X+60>x0&&X-50<x1)L[nl++]=i;}}
static void bld(float x,float w,float h,float z){ad(0,BLD,x+w/2,h/2-60,z,w/2,h/2+60,36,2);ad(0,SNO,x+w/2,h+2,z,w/2+3,5,39,4);int k=2+R()*3;for(int i=0;i<k;i++)ad(0,STE,x+10+R()*(w-20),h+10,z+R()*20,4+R()*8,8+R()*14,8,1);if(R()<.5f){float q=x+w*R();ad(1,STE,q,h,z,q,h+50+R()*50,z,1.2f);}}
int main(int c,char**v){KEY=nrm(V(-.5f,.62f,.45f));FILL=nrm(V(.7f,.2f,.7f));pixhook=ph;float p=atof(v[2]);int S=atoi(v[3]);char f[99];
 ad(2,BR,310,-80,-40,700,40,24,0);ad(2,BR,430,-80,-90,740,40,24,0);ad(2,BR,1560,-80,-60,720,42,25,0);ad(3,TOW,770,-80,-60,470,175,0,0);ad(3,TOW,1220,-80,-20,500,190,0,0);
 for(float x=-30;x<2030;){float w=90+R()*120;bld(x,w,90+R()*190,30+R()*20);x+=w+R()*60;}
 for(float x=-20;x<2030;x+=150){ad(0,STE,x,70,70,5,170,5,1);ad(0,STE,x,236,70,30,5,10,1);ad(1,STE,x-5,60,70,x+145,230,70,2.4f);ad(1,STE,x+145,60,70,x-5,230,70,2.4f);}ad(1,PI,-60,258,64,2100,258,64,19);ad(1,PI,-60,252,96,2100,252,96,10);for(float x=20;x<2000;x+=118)ad(0,STE,x,256,68,4,23,30,2);
 for(int i=0;i<3;i++){float x=600+i*430;ad(0,STE,x,300,-10,7,330,7,1);ad(0,STE,x+90,610,-10,190,6,6,1);ad(1,STE,x,660,-10,x+270,614,-10,1.6f);ad(1,STE,x,660,-10,x-90,614,-10,1.6f);ad(0,STE,x,640,-10,5,28,5,1);ad(1,STE,x+210,606,-10,x+210,470+i*30,-10,1.2f);}
 sprintf(f,"%s/mid.raw",v[1]);render(f,map,mt,0,-40,2000,760,p,-260,150,.05f,S,120);
 n=0;for(float x=-40;x<2040;){float w=80+R()*110;bld(x,w,120+R()*230,R()*40);x+=w+R()*30;}for(int i=0;i<5;i++)ad(2,BR,200+i*400+R()*200,-80,-50,420+R()*160,20,12,0);
 sprintf(f,"%s/far.raw",v[1]);render(f,map,mt,0,-40,2000,560,p,-260,150,.03f,S,90);return 0;}
