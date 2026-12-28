/* The hall behind the Toxic arena: a laboratory, no sky. lab0 is the far wall, lab1 stands in front of it: glass tubes, pillars, pipes, desks.
   Shapes and light come from toxic.c. What is inside the tubes is painted by bake_lab.py. Picture size 2400 x 1000, y up */
#define TMAIN toxic_main
#include "toxic.c"
#undef main
enum{PANEL=60,PANELD,SCR,COLD,WINB,RUB,CAPS};
static mat mt3(int m,v3 p,v3 n){mat a;float g=fbm(mul(p,.03f),5),f=fbm(mul(p,.3f),3),r=ss(.52f,.70f,fbm(V(p.x*.05f,p.y*.014f,p.z*.05f),4)),w=ss(.55f,.68f,fbm(add(mul(p,.05f),V(5,5,5)),4));
 switch(m){case PANEL:a=M(0xa9b3a8,.55f,.05f);a.c=mul(a.c,.55f+.6f*g);a.c=mixv(a.c,hexc(0x55603f),.55f*r);a.c=mixv(a.c,hexc(0x4a2f1e),.35f*w);return a;
 case PANELD:a=M(0x5a655f,.6f,.2f);a.c=mul(a.c,.5f+.8f*g);a.c=mixv(a.c,hexc(0x3a3320),.5f*r);return a;
 case SCR:{a=M(0x061008,.2f,0);float u=fmodf(p.x*1.0f+9000,9),v=fmodf(p.y+9000,7);float k=h3((int)((p.x+9000)/9),(int)((p.y+9000)/7),4);a.em=mul(hexc(0x9be63a),(v<3&&u<7&&k>.45f)?1.5f:.16f);return a;}
 case COLD:a=M(0xe8ffe0,.4f,0);a.em=mul(hexc(0xd8ffc0),2.6f);return a;
 case WINB:{a=M(0x10201a,.15f,.1f);float k=ss(0,1,fbm(V(p.x*.012f,p.y*.02f,3),3));a.em=mul(hexc(0xb9e88a),.35f+.75f*k);return a;}
 case RUB:a=M(0x14181a,.7f,.1f);return a;
 case CAPS:a=M(0x7d8684,.38f,.7f);a.c=mul(a.c,.5f+.8f*g);a.c=mixv(a.c,hexc(0x4c3a22),.45f*r);return a;}
 (void)f;return mt2(m,p,n);}
static void scr(float x,float y,float w,float h,float z){B(x,y,z,w/2+7,h/2+7,7,3,DARKM);B(x,y,z+5,w/2,h/2,3,1,SCR);}
static void tube(float x,float y0,float y1,float r){/* caps, rings and ribs, the glass itself is painted */
 cyl(x,y0,y0-64,0,r+20,CAPS);cyl(x,y0+6,y0-8,0,r+9,DARKM);cyl(x,y0-26,y0-34,0,r+24,STEEL);cyl(x,y0-64,y0-190,0,r+8,DARKM);
 cyl(x,y1,y1+52,0,r+18,CAPS);cyl(x,y1-6,y1+8,0,r+9,DARKM);cyl(x,y1+52,y1+92,0,r*.62f,STEEL);cyl(x,y1+22,y1+30,0,r+22,STEEL);
 for(int i=0;i<9;i++){float a=.2f+i*.342f;S(x-cosf(a)*(r+21),y0-14,sinf(a)*(r+21),3.4f,BRASS);S(x-cosf(a)*(r+19),y1+40,sinf(a)*(r+19),3.4f,BRASS);}
 B(x,y0-46,r+18,30,12,6,2,DARKM);B(x,y0-46,r+23,24,7,3,1,SCR);for(int s=-1;s<2;s+=2){C(x+s*r*.45f,y1+70,20,x+s*r*.8f,1100,10,9,COPP);C(x+s*(r+6),y0-10,24,x+s*(r+34),y0-60,20,6,RUB);C(x+s*(r+34),y0-60,20,x+s*(r+40),-40,14,6,RUB);}
 C(x,y1+90,0,x,1100,0,16,STEEL);}
static void pillar(float x){B(x,500,10,30,560,26,4,PANELD);B(x,500,36,12,560,5,2,STEEL);for(float y=40;y<1000;y+=120){B(x,y,16,40,11,30,3,STEEL);for(int s=-1;s<2;s+=2)S(x+s*30,y,47,4,RUST);B(x,y+60,41,5,26,3,2,y>500&&y<900?COLD:DARKM);}}
int main(int c,char**v){float ppu=atof(v[2]);int S_=atoi(v[3]);char n[99];(void)c;G=calloc(1,W*1100);KEY=nrm(V(-.25f,.85f,.55f));FILL=nrm(V(.6f,-.1f,.8f));pixhook=ph;sd=23;np=0;nd=0;
 /* far wall: ceramic plates, windows into other rooms, air ducts, screens, cable trays */
 B(1200,500,-60,1260,560,20,1,RUB);
 for(int j=0;j<8;j++)for(int i=0;i<17;i++){float x=i*150,y=30+j*132;int col=(i%4==2);int win=(j==4||j==5)&&(i%4==0);if(win&&j==5)continue;if(win){B(x,y+66,-38,72,126,8,5,PANELD);B(x,y+66,-32,60,112,6,4,WINB);B(x,y+66,-26,3,112,5,1,STEEL);for(int k=-1;k<2;k++)B(x,y+66+k*56,-26,60,2.6f,5,1,STEEL);/* somebody's shelves behind the glass */for(int k=0;k<5;k++)B(x-44+k*22,y+20+R1()*8,-24,5+R1()*4,12+R1()*14,2,2,RUB);continue;}
   B(x,y,-38-R1()*3,72.5f,63.5f,8,4,col?PANELD:PANEL);for(int k=0;k<4;k++)S(x+(k%2?64:-64),y+(k/2?55:-55),-29,2.6f,STEEL);
   float k=R1();if(k<.10f){for(int q=0;q<6;q++)B(x,y-30+q*12,-28,44,3.2f,4,1,DARKM);B(x,y,-30,50,42,3,2,STEEL);}else if(k<.20f)scr(x,y+6,78,48,-26);else if(k<.27f){CZ(x,y,-28,6,46,2,STEEL);CZ(x,y,-24,4,38,1,BLK);for(int q=0;q<5;q++){float a=q*1.2566f;C(x+cosf(a)*8,y+sinf(a)*8,-20,x+cosf(a+.4f)*34,y+sinf(a+.4f)*34,-20,5,DARKM);}CZ(x,y,-18,4,9,2,BRASS);}}
 for(int j=0;j<3;j++){float y=168+j*330;CX_(1200,y,-14,1260,j==1?15:21,2,j==1?COPP:PANELD);for(float x=40;x<2400;x+=170)CX_(x,y,-14,5,j==1?20:27,2,STEEL);}
 for(float x=75;x<2400;x+=600){B(x+75,500,-22,13,560,12,2,STEEL);for(float y=20;y<1000;y+=44)S(x+75,y,-9,3.4f,RUST);}
 B(1200,955,-20,1260,14,16,2,HAZ);for(float x=150;x<2400;x+=300){B(x,905,-16,70,9,14,3,DARKM);B(x,897,-10,62,4,12,2,COLD);}
 printf("far %d\n",np);sprintf(n,"%s/lab0.raw",v[1]);render(n,map,mt3,0,0,2400,1000,ppu,-120,80,.10f,S_,90);
 np=0;nd=0;
 float T[5][4]={{250,250,690,92},{690,270,640,70},{1200,240,740,122},{1710,270,640,70},{2150,250,690,92}};for(int i=0;i<5;i++)tube(T[i][0],T[i][1],T[i][2],T[i][3]);
 pillar(470);pillar(930);pillar(1470);pillar(1930);
 for(int j=0;j<2;j++){CX_(1200,830+j*52,-40,1260,j?13:20,2,j?RUST:STEEL);for(float x=60;x<2400;x+=210)CX_(x,830+j*52,-40,6,j?18:26,2,DARKM);}
 for(int i=0;i<2;i++){/* desks with screens and flasks between the tubes */for(int j=0;j<2;j++){float x=i?(j?1590:2000-160):(j?810:560);x=i?(j?1590:1830):(j?810:570);B(x,150,10,74,8,34,2,STEEL);B(x,80,0,66,64,26,3,PANELD);B(x,96,30,58,16,3,2,DARKM);scr(x-26,206,66,44,6);cyl(x+38,158,190,22,11,PANEL);cyl(x+58,158,180,18,7,CAPS);C(x+38,190,22,x+38,206,22,4,PANEL);}}
 B(1200,14,0,1260,20,50,2,DARKM);
 printf("near %d\n",np);sprintf(n,"%s/lab1.raw",v[1]);render(n,map,mt3,0,0,2400,1000,ppu,-120,160,.10f,S_,90);return 0;}
