/* The third arena, "Panelki": roofs between panel blocks at sunset. Shapes and light from toxic.c, the layout is MAPS[2] in rules.js: move a platform there, move it here.
   Writes blocks.raw (the ground), city.raw (the rows of blocks behind) and core.raw, corex.raw (the core in the middle, whole and broken) */
#define TMAIN toxic_main
#include "toxic.c"
#undef main
#define DECKS {400,575,110,0},{840,575,100,0},{870,440,130,0},{1480,560,90,0}
enum{PAN=70,PAN2,WARM,GLASS,BRICK,TAR,WHITE,CLO1,CLO2,CLO3,PURP,CASE,CASED};
static mat mt4(int m,v3 p,v3 n){mat a;float g=fbm(mul(p,.045f),5),f=fbm(mul(p,.3f),3),r=ss(.52f,.70f,fbm(V(p.x*.06f,p.y*.018f,p.z*.06f),4)),w=ss(.55f,.68f,fbm(add(mul(p,.09f),V(5,5,5)),4));
 switch(m){case PAN:a=M(0x8d8578,.92f,0);a.c=mul(a.c,.55f+.7f*g);a.c=mul(a.c,.85f+.3f*f);a.c=mixv(a.c,hexc(0x4a3a2c),.55f*r);a.c=mixv(a.c,hexc(0x6f6a60),.4f*w);return a;
 case PAN2:a=M(0x7a6a5a,.92f,0);a.c=mul(a.c,.55f+.7f*g);a.c=mixv(a.c,hexc(0x3d2f26),.5f*r);return a;
 case WARM:a=M(0xffc070,.3f,0);a.em=mul(hexc(0xffa040),.75f+.7f*fbm(mul(p,.05f),3));return a;
 case GLASS:a=M(0x1a2430,.12f,.3f);a.em=mul(hexc(0xd8683a),.10f);return a;
 case BRICK:{a=M(0x9a4a32,.9f,0);float v=fmodf(p.y+9000,9),u=fmodf(p.x+9000+((int)((p.y+9000)/9)%2)*8,16);a.c=mul(a.c,.6f+.7f*g);if(v<1.3f||u<1.3f)a.c=mul(a.c,.45f);a.c=mixv(a.c,hexc(0x3a2a22),.4f*r);return a;}
 case TAR:a=M(0x4c4a4c,.95f,0);a.c=mul(a.c,.6f+.7f*g);a.c=mul(a.c,.7f+.6f*f);return a;
 case WHITE:a=M(0xc9c6bb,.5f,.05f);a.c=mul(a.c,.6f+.5f*g);a.c=mixv(a.c,hexc(0x6a4a30),.5f*r);return a;
 case CLO1:return M(0xb8c4cc,.95f,0);case CLO2:return M(0xa03a34,.95f,0);case CLO3:return M(0x3a5f86,.95f,0);
 case PURP:a=M(0xc060ff,.2f,0);a.em=mul(hexc(0xb040ff),1.5f+.8f*fbm(mul(p,.08f),3));return a;
 case CASE:a=M(0x596268,.4f,.65f);a.c=mul(a.c,.55f+.8f*g);a.c=mixv(a.c,hexc(0x5a3a24),.5f*r);return a;case CASED:a=M(0x23292d,.5f,.5f);a.c=mul(a.c,.6f+.7f*g);return a;}
 return mt2(m,p,n);}
static void win(float c,float v,int lit){B(c,v,24,29,29,4,1,WHITE);B(c,v,26.4f,24.5f,24.5f,2,.5f,lit?WARM:GLASS);B(c,v,28.4f,1.3f,24,1.2f,.4f,WHITE);if(lit&&R1()<.6f)B(c-12,v,27.8f,9,24,.8f,.3f,PAN2);B(c,v-29,29,31,2,5,1,WHITE);}
static void rail(float a,float e,float y,float z,int m){int n=mx(1,roundf((e-a)/16));for(int i=0;i<=n;i++)B(a+(e-a)*i/n,y+12,z,1.1f,12,1.1f,.4f,m);B((a+e)/2,y+25,z,(e-a)/2+1,1.7f,2,.6f,m);}
/* a panel block: grid of prefab plates with windows, balconies, air conditioners */
static void pan(float x,float y,float w,float h,int side,int pt){y=-y;CO(x,x+w,y-h,y-3,-46,24);B(x+w/2,y-3,-8,w/2+(side?0:1),3,40,1,TAR);B(x+w/2,y-2.6f,31,w/2+2,2.6f,2.6f,1,LIP);B(x+w/2,y-12,25,w/2+2,7,5,1,WHITE);B(x+w/2,y-21,24,w/2+1,1.8f,6,1,DARKM);
 for(float px=x+(side?4:8);px+40<x+w;px+=96){float pw=mn(96,x+w-px-(side?4:8));if(pw<56)break;for(float v=y-24;v>y-h;v-=100){B(px+pw/2,v-49,21,pw/2-1.4f,48,4,1.5f,R1()<.22f?PAN2:PAN);float c=px+pw/2,k=R1();if(pw<80)continue;
   if(k<.52f){win(c,v-46,R1()<.55f);if(R1()<.35f){B(c+30,v-84,30,13,9,8,1.5f,WHITE);CZ(c+30,v-84,38,1,6.5f,.4f,DARKM);}}
   else if(k<.80f){win(c-8,v-42,R1()<.6f);B(c,v-88,40,44,3,18,1,PAN2);B(c,v-74,57,44,12,1.6f,.6f,R1()<.5f?pt:PAN2);B(c,v-61,57,45,1.6f,2.4f,.6f,STEEL);if(R1()<.6f){C(c-42,v-44,56,c+42,v-44,56,.5f,BLK);for(int i=0;i<3;i++)B(c-26+i*25,v-54+R1()*3,56,8+R1()*3,10,.8f,.4f,CLO1+(int)(R1()*3));}}
   else if(k<.88f){win(c,v-46,1);C(c+32,v-22,30,c+32,v-30,40,1.3f,STEEL);CZ(c+32,v-34,42,1.6f,12,1,WHITE);C(c+32,v-34,42,c+27,v-30,54,.8f,STEEL);}}}
 if(!side)for(int k=0;k<2;k++)B(k?x+w-4:x+4,y-24-(h-24)/2,26,4.5f,(h-24)/2,4,1,k?DARKM:DARKM);}
static void mast(float x,float y,float h){y=-y;C(x,y,-34,x,y+h,-34,1.8f,DIM);for(int i=0;i<4;i++){float v=y+h-6-i*13,l=22-i*3;C(x-l,v,-34,x+l,v,-34,1.1f,DIM);}}
static void dish(float x,float y,int s){y=-y;C(x,y,-32,x,y+26,-32,2,DIM);prim*q=A(6,DIM,x-20,x+20,y+10,y+50,20);float a[]={x+s*6,y+30,-28,2.5f,17,1};memcpy(q->a,a,24);C(x,y+28,-28,x+s*18,y+38,-10,1,DIM);}
static void chim(float x,float y,float w,float h){y=-y;B(x+w/2,y-h/2-2,-4,w/2-1,h/2-3,24,1,BRICK);B(x+w/2,y-3,-4,w/2+1,3,28,1,LIP);B(x+w/2,y-10,-4,w/2,3.4f,26,1,WHITE);for(int i=0;i<2;i++)B(x+w/2,y-24-i*9,20.6f,w*.28f,2.4f,1.4f,.5f,BLK);}
/* the doors in the middle: a concrete wall with steel leaves standing open, the way through is under it */
static void doors(float x,float y,float w,float h){y=-y;B(x+w/2,y-h/2,-4,w/2,h/2,26,2,PAN);B(x+w/2,y-h+7,-2,w/2+2,7,29,1.5f,HAZ);for(int i=0;i<3;i++)B(x+w/2,y-16-i*26,23,w/2-3,1.2f,1.4f,.4f,BLK);for(int s=-1;s<2;s+=2)for(int i=0;i<3;i++)S(x+w/2+s*(w/2-6),y-14-i*30,24,2.4f,RUST);}
/* a nest: an open steel floor high over the street, on dark posts, painted rail behind */
static void nest(float x,float y,float w,float h,int pt,float to){deck2(x,y,w,1,0);y=-y;B(x+w/2,y-19,20,w/2-4,4.2f,2,1,pt);
 for(int i=0;i<2;i++){float q=i?x+w-26:x+26,a=y-h,b=-to;B(q,(a+b)/2,-38,6,(a-b)/2,5,1,DIM);B(q,b+4,-38,13,4,9,1,DIM);}for(int k=0;k<2;k++){float t=y-h-6-k*((to+y-h-26)/2),u=t-(to+y-h-26)/2;C(x+26,t,-38,x+w-26,u,-38,2.4f,DIM);C(x+w-26,t,-38,x+26,u,-38,2.4f,DIM);C(x+26,u,-38,x+w-26,u,-38,2,DIM);}
 {float a=x+8,e=x+w-8;for(int i=0;i<=8;i++)B(a+(e-a)*i/8,y+11,-38,1.1f,11,1.1f,.4f,DIM);B((a+e)/2,y+22,-38,(e-a)/2,1.5f,1.6f,.5f,DIM);}}
/* the covered stretch of the street: a low concrete roof that hangs between the legs of the nest */
static void roof(float x,float y,float w,float h,int pt){y=-y;B(x+w/2,y-h/2,-2,w/2,h/2,30,2,PAN2);B(x+w/2,y-2.4f,-2,w/2+1,2.4f,31,1,LIP);B(x+w/2,y-h/2-2,28.6f,w/2-3,h/2-4.5f,1.6f,.5f,pt);B(x+w/2,y-h/2,-37,w/2+18,5,4,1,DIM);for(int i=0;i<2;i++)B(i?x+w-8:x+8,y-h/2,-26,5,7,14,1,DIM);B(x+w/2,y-h-1.6f,8,16,1.8f,5,.8f,LAMP);}
/* a solid step: concrete that stops shots, on two dark posts */
static void step(float x,float y,float w,float h,int pt,float to){y=-y;B(x+w/2,y-h/2,-2,w/2,h/2,28,2,PAN2);B(x+w/2,y-2.6f,-2,w/2+1,2.6f,29,1,LIP);B(x+w/2,y-h/2-2,26.6f,w/2-3,h/2-6,1.6f,.5f,pt);B(x+w/2,y-h+2.6f,26.8f,w/2,2.4f,1.8f,.5f,HAZ);for(int i=0;i<2;i++){float q=i?x+w-14:x+14;B(q,(y-h-to)/2,-38,4.5f,(y-h+to)/2,4.5f,1,DIM);B(q,-to+4,-38,10,4,8,1,DIM);}B(x+w/2,y-h-2,6,12,1.8f,5,.8f,LAMP);}
static void slabs(float x,float y,float w,float h){y=-y;B(x+w/2,y-h/2,-2,w/2,h/2,27,3,PAN2);B(x+w/2,y-2.6f,-2,w/2+1,2.6f,28,1,LIP);for(int i=0;i<2;i++)B(x+w*(.3f+.4f*i),y-h/2-2,25.6f,3,h/2-6,1.4f,.5f,BLK);B(x+w/2,y-h+5,25.6f,w/2,3,1.4f,.5f,HAZ);}
int main(int c,char**v){(void)c;G=calloc(1,W*1100);KEY=nrm(V(-.52f,.62f,.58f));FILL=nrm(V(.7f,.2f,.7f));float ppu=atof(v[2]);int S_=atoi(v[3]);char n[99];pixhook=ph;sd=29;memset(PL,0,sizeof PL);
 np=0;nd=0;
 for(int i=0;i<2;i++){int pt=i?PAINTR:PAINTB;
  pan(XX(-10,80),-420,80,1600,1,pt);pan(XX(70,640),695,640,405,0,pt);pan(XX(710,1120),815,1120,285,1,pt);vessel(XX(90,270),445,270,120,pt);
  slabs(XX(1000,60),765,60,50);slabs(XX(1440,60),765,60,50);step(XX(1010,100),695,100,24,pt,815);step(XX(1590,90),690,90,24,pt,815);
  float d[][4]={DECKS};for(int j=0;j<(int)(sizeof d/sizeof*d);j++)deck2(XX(d[j][0],d[j][2]),d[j][1],d[j][2],0,0);
  mast(XX(420,0),695,120);mast(XX(566,0),455,84);dish(XX(676,0),455,i?-1:1);{float a=372,e=536;rail(i?W-e:a,i?W-a:e,-695,-42,DIM);}
  pan(XX(540,170),455,170,240,1,pt);nest(XX(1130,220),400,220,24,pt,815);roof(XX(1170,140),700,140,18,pt);
  /* on the low roof, dark and behind: vents, a lift room, washing on a line */{float x=XX(800,0);B(x,-775,-34,34,40,10,2,DIM);B(x,-733,-34,38,3,12,1,DIM);for(int j=0;j<4;j++)B(x,-752-j*10,-23,20,2.6f,1.4f,.4f,BLK);
   for(int q=0;q<2;q++){x=XX(q?1520:960,0);cyl(x,-770,-815,-34,9,DIM);cyl(x,-762,-772,-34,13,DIM);cyl(x+24,-784,-815,-34,6,DIM);cyl(x+24,-779,-786,-34,9,DIM);}
   float a=XX(1376,0),e=XX(1500,0);C(a,-815,-36,a,-752,-36,2,DIM);C(e,-815,-36,e,-752,-36,2,DIM);C(a,-754,-36,e,-754,-36,.6f,DIM);for(int j=0;j<4;j++)B(a+(e-a)*(.16f+.225f*j),-767-R1()*3,-36,10,12,1,.6f,j==1?CLO2:j==2?CLO3:PAN2);}
 }
 doors(1790,601,80,104);for(int k=0;k<2;k++){int d=k?1:-1;float x=W/2+d*62;B(x,-760,-30,21,53,3,1.5f,k?PAINTR:PAINTB);for(int j=0;j<3;j++)B(x,-724-j*36,-26.4f,18,2,1.2f,.5f,DARKM);B(x-d*15,-762,-25.5f,1.6f,9,1.6f,.6f,BRASS);B(W/2+d*41,-760,-30,2.4f,54,6,1,DARKM);}slabs(1805,535,50,40);
 {float lx[]={1738,1922};for(int k=0;k<2;k++)B(lx[k],-713,-36,5,104,5,1.2f,DIM);}deck2(W/2-114,575,228,1,1);
 printf("prims %d\n",np);sprintf(n,"%s/blocks.raw",v[1]);render(n,map,mt4,0,-1080,W,1080,ppu,-60,70,.16f,S_,46);
 /* the rows behind */np=0;sd=5;float x=-60;for(int i=0;x<2460;i++){float w=96*(3+(int)(R1()*3)),h=380+R1()*330;pan(x,-h,w,h+30,0,i%2?PAINTB:PAINTR);if(R1()<.7f){float q=x+40+R1()*(w-80);B(q,h+18,-10,26,18,16,2,PAN2);C(q+8,h+30,-10,q+8,h+86,-10,1.6f,DARKM);for(int j=0;j<3;j++)C(q-8+j*3,h+78-j*12,-10,q+24-j*3,h+78-j*12,-10,1,DARKM);}x+=w+30+R1()*130;}
 sprintf(n,"%s/city.raw",v[1]);render(n,map,mt4,0,0,2400,900,.8f,-60,70,.10f,1,60);return 0;}
