#include "core.h"
#define W 3660
enum{CONC=1,STEEL,RUST,SNOW,ICE,PAINTB,PAINTR,GAUGE,WINL,WIND,LAMP,CRATE,BRASS,HOT,DARKM,CABLE,BLK,COPP};
typedef struct{int t;float a[8];int m;float bx0,bx1,by0,by1;}prim;static prim P[16000];static int np;static __thread int LST[900],nl;static unsigned char*G;
static prim*A(int t,int m,float x0,float x1,float y0,float y1,float pad){prim*p=P+np++;p->t=t;p->m=m;p->bx0=x0-pad;p->bx1=x1+pad;p->by0=y0-pad;p->by1=y1+pad;return p;}
static int sd=7;static float R1(){sd=(sd*16807LL)%2147483647;return sd/2147483647.f;}
static void B(float x,float y,float z,float hx,float hy,float hz,float r,int m){prim*p=A(0,m,x-hx,x+hx,y-hy,y+hy,40);float a[]={x,y,z,hx,hy,hz,r,0};memcpy(p->a,a,32);}
static void C(float x,float y,float z,float x2,float y2,float z2,float r,int m){prim*p=A(1,m,mn(x,x2)-r,mx(x,x2)+r,mn(y,y2)-r,mx(y,y2)+r,40);float a[]={x,y,z,x2,y2,z2,r,r};memcpy(p->a,a,32);}
static void S(float x,float y,float z,float r,int m){prim*p=A(2,m,x-r,x+r,y-r,y+r,14);float a[]={x,y,z,r};memcpy(p->a,a,16);}
static void SN(float x0,float x1,float y,float z0,float z1,float t){prim*p=A(3,SNOW,x0,x1,y-14,y+t+6,30);float a[]={x0,x1,y,z0,z1,t};memcpy(p->a,a,24);}
static void IC(float x,float y,float z,float l,float r){prim*p=A(4,ICE,x-r,x+r,y-l,y,16);float a[]={x,y,z,l,r};memcpy(p->a,a,20);}
static void TO(float x,float y,float z,float Rr,float r,int m){prim*p=A(5,m,x-Rr-r,x+Rr+r,y-Rr-r,y+Rr+r,30);float a[]={x,y,z,Rr,r};memcpy(p->a,a,20);}
static void CZ(float x,float y,float z,float h,float r,float e,int m){prim*p=A(6,m,x-r,x+r,y-r,y+r,30);float a[]={x,y,z,h,r,e};memcpy(p->a,a,24);}
static void CX_(float x,float y,float z,float h,float r,float e,int m){prim*p=A(7,m,x-h,x+h,y-r,y+r,40);float a[]={x,y,z,h,r,e};memcpy(p->a,a,24);}
static void CO(float x0,float x1,float y0,float y1,float z0,float z1){prim*p=A(8,CONC,x0,x1,y0,y1,40);float a[]={x0,x1,y0,y1,z0,z1};memcpy(p->a,a,24);}
static hit map(v3 p){hit h={60,0};for(int i=0;i<nl;i++){prim*q=P+LST[i];float*a=q->a;float ox=mx(mx(q->bx0-p.x,p.x-q->bx1),0),oy=mx(mx(q->by0-p.y,p.y-q->by1),0);if(ox+oy>h.d)continue;float d;switch(q->t){
 case 0:d=box(p,V(a[0],a[1],a[2]),V(a[3],a[4],a[5]),a[6]);break;case 1:d=cap(p,V(a[0],a[1],a[2]),V(a[3],a[4],a[5]),a[6],a[7]);break;case 2:d=sph(p,V(a[0],a[1],a[2]),a[3]);break;
 case 3:{float n=noi(V(p.x*.045f,1.5f,p.z*.05f)),n2=noi(V(p.x*.16f,4.5f,p.z*.16f));float t=a[5]*(.55f+.75f*n)+1.6f*n2,sag=6.5f*noi(V(p.x*.075f,9.5f,p.z*.02f))*ss(a[4]-9,a[4]+3,p.z);float yc=a[2]+t*.5f-1.5f-sag*.5f;d=box(p,V((a[0]+a[1])*.5f,yc,(a[3]+a[4])*.5f+1),V((a[1]-a[0])*.5f+2.5f,t*.5f+2+sag*.5f,(a[4]-a[3])*.5f+2.5f),4.2f)*.8f;break;}
 case 4:{float k=cl((a[1]-p.y)/a[3],0,1);float r=a[4]*powf(1-k,.8f)*(1+.22f*sinf(p.y*.9f+a[0]));d=hypotf(p.x-a[0]-.8f*sinf(p.y*.2f+a[0]),p.z-a[2])-r;d=mx(d,mx(a[1]-a[3]-p.y,p.y-a[1]))*.7f;break;}
 case 9:{d=cyly(p,V(a[0],a[1],a[2]),a[3],a[4],1.6f);float q=fabsf(fabsf(p.y-a[1])-a[3]*.36f);d-=1.3f*ss(2.4f,.4f,q);break;}
 case 5:d=torz(p,V(a[0],a[1],a[2]),a[3],a[4]);break;case 6:d=cylz(p,V(a[0],a[1],a[2]),a[3],a[4],a[5]);break;case 7:d=cylx(p,V(a[0],a[1],a[2]),a[3],a[4],a[5]);break;
 default:{d=box(p,V((a[0]+a[1])*.5f,(a[2]+a[3])*.5f,(a[4]+a[5])*.5f),V((a[1]-a[0])*.5f,(a[3]-a[2])*.5f,(a[5]-a[4])*.5f),2.f);float fz=fabsf(p.z-a[5]);if(d<4&&fz<9){d-=1.1f*fbm(V(p.x*.045f,p.y*.045f,1),3);float ch=ss(.63f,.72f,fbm(V(p.x*.03f+5,p.y*.03f,2),4));d+=ch*2.6f;float cr=fabsf(fbm(V(p.x*.018f+2,p.y*.018f,7),4)-.5f);d+=ss(.012f,.0f,cr)*1.8f;}break;}}
 if(d<h.d){h.d=d;h.m=q->m;}}return h;}
static mat mt(int m,v3 p,v3 n){float g=fbm(mul(p,.05f),5),f=fbm(mul(p,.35f),3),r=ss(.50f,.68f,fbm(V(p.x*.07f,p.y*.022f,p.z*.07f),4)),w=ss(.56f,.66f,fbm(add(mul(p,.13f),V(5,5,5)),4));mat a;
 switch(m){case CONC:{a=M(0x6a6d68,.92f,0);a.c=mul(a.c,.42f+.95f*g);a.c=mul(a.c,.82f+.4f*f);a.c=mixv(a.c,hexc(0x4c3020),.65f*r);int X=p.x,Y=-p.y;if(X>=0&&X<W&&Y>=0&&Y<1100){float s=G[Y*W+X]/255.f*ss(.30f,.46f,fbm(mul(p,.16f),4));a.c=mixv(a.c,X<700?hexc(0xd07c2c):X>W-700?hexc(0x3fa894):hexc(0xb9bdb6),.85f*s);}float dp=ss(-770,-1060,p.y);a.c=mul(a.c,1-.55f*dp);a.c=mixv(a.c,hexc(0x1f3a2a),.35f*dp);break;}
 case STEEL:a=M(0x50585c,.5f,.6f);a.c=mul(a.c,.5f+g);a.c=mixv(a.c,hexc(0x5a3420),.75f*r);a.rough=mix(.42f,.85f,r);break;
 case RUST:a=M(0x5c3520,.85f,.15f);a.c=mul(a.c,.45f+1.1f*g);a.c=mixv(a.c,hexc(0x8d5a2f),.4f*w);break;
 case SNOW:a=M(0xe6eef3,.8f,0);a.c=mul(a.c,.86f+.22f*f);break;case ICE:a=M(0xa9cbdd,.16f,0);a.em=V(.05f,.085f,.11f);break;
 case PAINTB:case PAINTR:a=M(m==PAINTB?0x24627c:0x842b20,.42f,.25f);a.c=mul(a.c,.5f+.95f*g);a.c=mixv(a.c,hexc(0x7d868a),.7f*w);a.c=mixv(a.c,hexc(0x3f2415),.7f*r);break;
 case GAUGE:{a=M(0xd8d6c4,.3f,0);float cx=p.x<W/2?225:W-225,dx=p.x-cx,dy=p.y+556,R=hypotf(dx,dy),an=atan2f(dy,dx);if(R>19&&R<25&&fabsf(fmodf(an+6.28318f+.18f,.3927f)-.18f)<.05f)a.c=hexc(0x15181a);if(R>21&&R<27&&(p.x<W/2?an<.7f&&an>-.7f:an>2.4f||an<-2.4f))a.c=hexc(p.x<W/2?0x2392b5:0xc23a2a);float na=p.x<W/2?.45f:2.7f;if(R<22&&fabsf(sinf(an-na))*R<1.5f&&cosf(an-na)>-.2f)a.c=hexc(0x8f1f16);break;}
 case WINL:a=M(0xd8873a,.3f,0);a.em=mul(hexc(0xff7d22),.30f+1.0f*fbm(mul(p,.09f),3));break;case WIND:a=M(0x10181c,.12f,.2f);break;
 case LAMP:a=M(0xffc37a,.4f,0);a.em=mul(hexc(0xffab4d),3.2f);break;case CRATE:a=M(0x7d5a30,.8f,0);a.c=mul(a.c,.45f+g+.28f*sinf(p.y*1.3f+3*f));break;
 case BRASS:case COPP:a=M(m==BRASS?0xa67a3a:0x8a5230,.38f,.85f);a.c=mul(a.c,.4f+1.1f*g);a.c=mixv(a.c,hexc(0x2f6455),.35f*w);a.c=mixv(a.c,hexc(0x2a170c),.5f*r);break;
 case HOT:{float R=hypotf(p.x-W/2,p.y+210);a=M(0x2a0d04,.9f,0);float k=fbm(V(p.x*.05f,p.y*.05f,3),4);a.em=mul(mixv(hexc(0xff5a12),hexc(0xffe08a),ss(115,10,R)*k*1.5f),(1.5f+2.6f*k)*ss(122,60,R)+.25f);break;}
 case DARKM:a=M(0x1b2022,.6f,.4f);a.c=mul(a.c,.6f+g);break;case CABLE:a=M(0x15181a,.7f,.1f);break;default:a=M(0x101214,.8f,0);}(void)n;return a;}
static void ph(float X,float Y){nl=0;for(int i=0;i<np&&nl<900;i++){prim*q=P+i;if(X+9>q->bx0&&X-1<q->bx1&&Y+8>q->by0&&Y-8<q->by1)LST[nl++]=i;}}
static void ices(float x0,float x1,float y,float z){for(float q=x0+3;q<x1-2;q+=4+R1()*9){float l=6+R1()*R1()*34;IC(q,y-3,z+1-R1()*3,l,1.6f+l*.075f);}}
static void block(float x,float y,float w,float h,int side){y=-y;CO(x,x+w,y-h,y,-46,24);
 /* steel cap beam, posts, rivets */B(x+w/2,y-9,22,w/2+1,8,6,1.5f,STEEL);B(x+w/2,y-1.6f,24,w/2+3,2.2f,8,1,STEEL);B(x+w/2,y-17,24,w/2+3,1.8f,7,1,STEEL);for(float q=x+9;q<x+w-4;q+=17)S(q,y-9,28.5f,1.9f,RUST);
 if(!side){for(int k=0;k<2;k++){float e=k?x+w-7:x+7;B(e,y-h/2,23,6,h/2,6,1,RUST);for(float v=y-30;v>y-h;v-=26)S(e,v,29.5f,2,STEEL);for(float v=y-24;v>y-h;v-=52){C(e-(k?26:-26)*0,v,28,e,v-52,28,.6f,RUST);}}}
 for(float px=x+(side?6:16);px+30<x+w;px+=92){float pw=mn(92,x+w-px-(side?6:16));if(pw<40)break;for(float v=y-26;v>y-h;v-=104){B(px+pw/2,v-1,24.4f,pw/2,1.6f,1.4f,.5f,BLK);if(px>x+20)B(px-1,v-52,24.4f,1.4f,52,1.4f,.5f,BLK);float k=R1();{float gx=px+pw/2,gy=v-44;if(gy<-835&&gy>-945&&((gx>255&&gx<515)||(gx>W-515&&gx<W-255)||(gx>990&&gx<1200)||(gx>W-1200&&gx<W-990)))k=1;}
   if(k<.30f&&pw>70){int lit=R1()<.42f;B(px+pw/2,v-44,24,27,24,4,1,STEEL);B(px+pw/2,v-44,26.6f,22,19,2,.5f,lit?WINL:WIND);B(px+pw/2,v-44,28.5f,1.4f,19,1.4f,.4f,STEEL);B(px+pw/2,v-44,28.5f,22,1.2f,1.4f,.4f,STEEL);SN(px+pw/2-29,px+pw/2+29,v-69,20,32,3.6f);if(lit)for(int i=0;i<2;i++)IC(px+pw/2-18+i*30+R1()*8,v-70,30,8+R1()*12,1.8f);}
   else if(k<.46f){float c=px+pw/2;for(int i=0;i<4;i++)B(c,v-30-i*9,25.5f,20,2.6f,2.4f,.6f,DARKM);B(c,v-43,24.6f,25,24,1.6f,.6f,RUST);}
   else if(k<.62f){float c=px+12+R1()*(pw-24);C(c,v-4,29,c,v-100,29,4.2f,COPP);C(c+11,v-4,28,c+11,v-100,28,2.6f,STEEL);for(int i=0;i<2;i++)B(c+4,v-24-i*52,28,13,2.4f,6,.8f,STEEL);if(R1()<.6f){TO(c,v-52,37,8.5f,1.5f,PAINTR);CZ(c,v-52,34,4,2,.5f,STEEL);for(int i=0;i<3;i++){float a=i*2.094f;C(c,v-52,37,c+cosf(a)*8,v-52+sinf(a)*8,37,.8f,PAINTR);}}}}}}
static void deck(float x,float y,float w,int big){y=-y;float zf=26,zb=-26;B(x+w/2,y-4,0,w/2,3.6f,26,1.2f,STEEL);B(x+w/2,y-5,zf,w/2+1.5f,5.4f,2.4f,1,RUST);for(float q=x+8;q<x+w-4;q+=15)S(q,y-5,zf+2.8f,1.5f,STEEL);
 float b=y-(big?30:25);C(x+13,b,zf-4,x+w-13,b,zf-4,2.1f,STEEL);C(x+13,b,zb+6,x+w-13,b,zb+6,2.1f,STEEL);int n=roundf((w-16)/24);float k=(w-16)/n;for(int i=0;i<n;i++){float q=x+8+i*k;C(q,y-8,zf-4,q+k/2,b,zf-4,1.35f,RUST);C(q+k/2,b,zf-4,q+k,y-8,zf-4,1.35f,RUST);C(q,y-8,zb+6,q+k/2,b,zb+6,1.35f,RUST);C(q+k/2,b,zb+6,q+k,y-8,zb+6,1.35f,RUST);}
 int sk=big?4:2;for(int i=0;i<sk;i++){float q=big?x+w*(i+.5f)/sk:(i?x+w-25:x+25);if(!big){B(q,y-14,zf-1,13,10,7,3,DARKM);CZ(q,y-14,zf+6,2.4f,7.6f,1,STEEL);CZ(q,y-14,zf+8,1.2f,5.4f,.6f,BLK);for(int j=0;j<4;j++)S(q+(j%2?9.5f:-9.5f),y-14+(j/2?6.5f:-6.5f),zf+6,1.4f,RUST);}else{B(q,y-13,zf,11,4,4,1.4f,DARKM);B(q,y-13.6f,zf+3.6f,8.6f,1.9f,1.4f,.6f,LAMP);}}
 for(int i=0;i<2;i++){float q=i?x+w-16:x+16;CZ(q,b-3,0,7,5.5f,1.5f,DARKM);B(q,b-7,0,5,2.2f,8,1,LAMP);}
 SN(x-1,x+w+1,y,zb,zf+1,8);ices(x+2,x+w-2,y-9,zf+3);}
static void boiler(float x,float y,float w,float h,int red){y=-y;int m=red?PAINTR:PAINTB;float cy=y-h/2;prim*p=A(0,m,x,x+w,y-h,y,40);float a[]={x+w/2,cy,-10,w/2,h/2,40,30,0};memcpy(p->a,a,32);
 for(int i=0;i<4;i++){float q=x+30+i*(w-60)/3;B(q,cy,-10,6.5f,h/2+3,43,32,RUST);for(int j=0;j<6;j++)S(q,y-24-j*14.5f,34.6f,2.1f,STEEL);}
 float gx=x+w/2;CZ(gx,y-76,32,6,34,2.5f,DARKM);TO(gx,y-76,38,31,3.4f,BRASS);CZ(gx,y-76,36,3.4f,29,.5f,GAUGE);
 for(int s=-1;s<2;s+=2){C(gx+s*70,y-h+14,30,gx+s*70,y-h-30,30,8,COPP);C(gx+s*96,y-30,33,gx+s*96,y-86,33,3.4f,COPP);C(gx+s*96,y-86,33,gx+s*118,y-86,33,3.4f,COPP);TO(gx+s*96,y-58,38,10,1.7f,red?PAINTB:PAINTR);CZ(gx+s*96,y-58,35,4,2.6f,.5f,STEEL);}
 for(int i=0;i<2;i++){float q=i?x+w-34:x+34;B(q,y-h-80,-6,11,82,18,2,STEEL);B(q,y-h-80,13,14,82,2.4f,1,RUST);for(float v=y-h-10;v>y-h-160;v-=24)S(q,v,16.5f,2,STEEL);}C(x+44,y-h-8,-6,x+w-44,y-h-150,-6,4,RUST);C(x+w-44,y-h-8,-6,x+44,y-h-150,-6,4,RUST);
 B(gx,y-1,-10,w/2-14,3,34,1,STEEL);SN(x+8,x+w-8,y,-42,24,7);ices(x+16,x+w-16,y-6,29);
 for(int i=0;i<7;i++){float q=x+18+i*(w-36)/6;B(q,y+2,25,5,1.4f,1.4f,.5f,LAMP);}}
static void crate(float x,float y,float w,float h){y=-y;B(x+w/2,y-h/2,-2,w/2,h/2,26,2,CRATE);for(int i=0;i<2;i++){B(x+w/2,i?y-h+5:y-5,24.5f,w/2+1,5,3,1,RUST);B(i?x+w-5:x+5,y-h/2,24.5f,5,h/2,3,1,RUST);}C(x+8,y-8,25,x+w-8,y-h+8,25,3,RUST);C(x+w-8,y-8,25,x+8,y-h+8,25,3,RUST);for(int i=0;i<4;i++)S(i%2?x+w-5:x+5,i/2?y-5:y-h+5,28.5f,2.2f,STEEL);
 for(float v=y+8;v<y+440;v+=11){int k=((int)((v-y)/11))&1;B(x+w/2,v,-2,k?4.4f:1.7f,7.2f,k?1.7f:4.4f,1.6f,STEEL);}SN(x-1,x+w+1,y,-28,26,8);ices(x+2,x+w-2,y-3,28);}
int main(int c,char**v){(void)c;G=malloc(W*1100);FILE*f=fopen("graf.raw","rb");fread(G,1,W*1100,f);fclose(f);KEY=nrm(V(-.36f,.80f,.62f));FILL=nrm(V(.7f,.2f,.7f));float ppu=atof(v[2]);int S_=atoi(v[3]);char n[99];pixhook=ph;
 for(int i=0;i<2;i++){float s=i;
  #define XX(x,w) (i?W-(x)-(w):(x))
  block(XX(-10,80),-420,80,1600,1);block(XX(70,820),695,820,405,0);block(XX(890,410),575,410,525,0);block(XX(1300,350),675,350,425,0);boiler(XX(90,270),445,270,120,i);
  float d[][3]={{545,575,150},{882,460,110},{1096,456,110},{836,342,106},{844,222,106},{1226,222,108},{1424,560,142},{1478,220,146},{1650,785,84}};for(int j=0;j<9;j++)deck(XX(d[j][0],d[j][2]),d[j][1],d[j][2],0);crate(XX(655,86),285,86,150);crate(XX(1046,92),226,92,84);crate(XX(1444,92),338,92,84);
  float top[][3]={{70,820,695},{890,410,575},{1300,350,675}};for(int j=0;j<3;j++){float a=XX(top[j][0],top[j][1]),e=a+top[j][1],y=-top[j][2];SN(a-(j%2),e+(j%2),y,-46,25,9);ices(a,e,y-4,30);}
  /* set dressing on the ground, behind the fighters */float bx=XX(800,0);for(int j=0;j<4;j++){float q=bx+(j<3?j*27-27:-12),yy=-687+(j==3)*36;int m=j==1?PAINTR:j==3?PAINTB:RUST;prim*z=A(9,m,q-13,q+13,yy,yy+36,20);float a[]={q,yy+18,-28,18,12.4f};memcpy(z->a,a,20);SN(q-10,q+10,yy+35,-38,-19,3.5f);}
  float rail[][3]={{80,880,695},{902,1290,575},{1312,1640,675}};for(int j=0;j<3;j++){float a=rail[j][0],e=rail[j][1],y=-rail[j][2];for(float q=a;q<=e;q+=(e-a)/roundf((e-a)/66)){float X=i?W-q:q;C(X,y,-42,X,y+32,-42,1.5f,RUST);}C(i?W-a:a,y+32,-42,i?W-e:e,y+32,-42,1.5f,RUST);C(i?W-a:a,y+16,-42,i?W-e:e,y+16,-42,1.1f,RUST);}
 }
 deck(W/2-114,610,228,1);printf("prims %d\n",np);sprintf(n,"%s/arena.raw",v[1]);render(n,map,mt,0,-1080,W,1080,ppu,-60,60,.16f,S_,46);
 /* furnace, on its own so it can sway */np=0;float X=W/2,Y=-210;for(int k=0;k<2;k++){int s=k?1:-1;C(X+s*150,Y+230,-20,X+s*150,Y+60,-20,15,COPP);C(X+s*150,Y+60,-20,X+s*96,Y+10,-20,15,COPP);TO(X+s*150,Y+120,-20,3,14,BRASS);B(X+s*150,Y+130,-20,19,6,19,2,STEEL);B(X+s*60,Y+190,-20,10,60,10,2,RUST);C(X+s*118,Y-70,-6,X+s*70,Y-122,-6,9,COPP);C(X+s*70,Y-122,-6,X+s*70,Y-150,-6,9,COPP);}
 B(X,Y+212,-20,190,16,30,3,STEEL);for(int i=0;i<16;i++)S(X-176+i*23.5f,Y+212,11,3,RUST);CZ(X,Y,-24,30,146,8,COPP);TO(X,Y,4,132,13,BRASS);TO(X,Y,8,113,6,DARKM);CZ(X,Y,5,3,110,1,HOT);for(int i=0;i<24;i++){float a=i*.2618f;S(X+cosf(a)*132,Y+sinf(a)*132,17,4.4f,STEEL);}for(int i=0;i<8;i++){float a=i*.7854f+.39f;B(X+cosf(a)*150,Y+sinf(a)*150,-14,9,9,16,3,STEEL);}
 SN(X-74,X+74,Y+128,-40,6,12);SN(X-190,X+190,Y+228,-50,10,9);ices(X-186,X+186,Y+198,11);ices(X-60,X+60,Y-146,8);sprintf(n,"%s/furn.raw",v[1]);render(n,map,mt,X-205,Y-190,410,440,ppu,-60,60,.12f,S_,46);
 /* fan rotor seen face on */np=0;for(int i=0;i<7;i++){float a=i*.8976f;for(int j=0;j<9;j++){float r=22+j*10,b=a+j*.045f;float w=8+j*1.5f;prim*q=A(2,DARKM,-130,130,-130,130,10);float t[]={cosf(b)*r,sinf(b)*r,-(j*.5f),w};memcpy(q->a,t,16);q->t=2;}}np=0;
 for(int i=0;i<7;i++){float a=i*.8976f;for(int j=0;j<26;j++){float r=16+j*3.5f,b=a+j*.05f;C(cosf(b)*r,sinf(b)*r,-6+j*.2f,cosf(b+.42f)*r,sinf(b+.42f)*r,5,3.f,j>23?RUST:STEEL);}}CZ(0,0,4,12,24,5,BRASS);CZ(0,0,14,5,11,3,STEEL);for(int i=0;i<6;i++)S(cosf(i*1.047f)*17,sinf(i*1.047f)*17,16.5f,2.4f,RUST);sprintf(n,"%s/rotor.raw",v[1]);render(n,map,mt,-108,-108,216,216,ppu,-30,40,.0f,S_,30);
 /* pit fan housing: a ring seen from low above */np=0;for(int i=0;i<48;i++){float a=i*.1309f,b=a+.1309f;C(cosf(a)*150,sinf(a)*26,0,cosf(b)*150,sinf(b)*26,0,11,i%4?STEEL:RUST);}for(int i=0;i<24;i++){float a=i*.2618f;S(cosf(a)*150,sinf(a)*26+8,9,2.6f,RUST);}for(int i=0;i<30;i++){float x=-150+i*10.3f;C(x,-26*sqrtf(mx(1-x*x/22500,0))-6,4,x,-90,4,6,STEEL);}sprintf(n,"%s/ring.raw",v[1]);render(n,map,mt,-170,-84,340,128,ppu,-40,40,.0f,S_,30);
 return 0;}
