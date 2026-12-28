/* The second arena, "Toxic": an old chemical works. Shapes, light and camera come from arena.c, the layout is MAPS[1] in rules.js.
   If a platform moves there, move it here too. The liquid itself is not in the picture: the game draws it. */
#define main arena_main
#include "arena.c"
#undef main
#ifdef TMAIN
#define main TMAIN
#endif
enum{LIP=30,TOPC,HAZ,WET,GOO,DIM,SIGHT,CAGE};
static float PL[3][2]={{630,1010},{1430,2230},{W-1010,W-630}};
static float DR[200][4];static int nd;static void drip(float x,float y,float l,float w){float a[]={x,y,l,w};memcpy(DR[nd++],a,16);}
static mat mt2(int m,v3 p,v3 n){mat a;float g=fbm(mul(p,.05f),5),f=fbm(mul(p,.35f),3),w=ss(.54f,.66f,fbm(add(mul(p,.13f),V(5,5,5)),4)),r=ss(.52f,.70f,fbm(V(p.x*.07f,p.y*.022f,p.z*.07f),4));
 switch(m){
 case LIP:a=M(0xa3a99f,.75f,.05f);a.c=mul(a.c,.55f+.62f*g);a.c=mixv(a.c,hexc(0x7a4f30),.6f*r);if(n.y>.6f&&fmodf(p.x+9000,8)<2.2f)a.c=mul(a.c,.45f);break;
 case TOPC:a=M(0x989a8c,.92f,0);a.c=mul(a.c,.45f+.75f*g);a.c=mul(a.c,.7f+.6f*f);a.c=mixv(a.c,hexc(0x5f6040),.55f*w);if(fmodf(p.x+9000,92)<1.8f)a.c=mul(a.c,.3f);break;
 case HAZ:{float s=fmodf(p.x+p.y*1.0f+9000,22);a=M(s<11?0xd8a81c:0x17181a,.6f,.05f);a.c=mul(a.c,.55f+.8f*g);a.c=mixv(a.c,hexc(0x55402a),.7f*w);break;}
 case WET:a=M(0x30322f,n.y>.5f?.95f:.5f,0);a.c=mul(a.c,.35f+.9f*g);a.c=mixv(a.c,hexc(0x40261a),.75f*r);if(n.y>.5f)a.c=mul(a.c,.22f);break;
 case GOO:a=M(0x5f9a1c,.2f,0);a.em=mul(hexc(0x7cc422),.55f);break;
 case DIM:a=M(0x23292a,.8f,.1f);a.c=mul(a.c,.5f+g);a.c=mixv(a.c,hexc(0x2e1c12),.6f*r);break;
 case SIGHT:{float cy=-507,lv=p.y-cy-4-1.6f*sinf(p.x*.16f);a=M(0x0e1713,.12f,.1f);if(lv<0){a.c=hexc(0x4d7d1a);a.em=mul(hexc(0x7cc422),.34f+.5f*fbm(V(p.x*.09f,p.y*.09f,2),3)-.004f*-lv);if(lv>-2.4f)a.em=mul(hexc(0xb6e85a),.9f);}break;}
 case CAGE:{a=M(0x8d9480,.45f,0);a.c=mul(a.c,.55f+.5f*g);float k=ss(-404,-409,p.y+2*sinf(p.x*.1f));a.c=mixv(a.c,hexc(0x5d8a26),.8f*k);a.em=mul(hexc(0x6fae1e),.16f*k*(.5f+g));break;}
 default:a=mt(m,p,n);}
 /* seen this flat, tops get a pale sheen meant for snow: take most of it back */
 if(n.y>.6f&&(m==LIP||m==TOPC||m==WET))a.em=mul(V(.62f,.85f,1.f),m==WET?-.17f:-.21f);
 /* green stains under the pipes, then the light of the pools */
 if(m!=GOO&&m!=SIGHT&&m!=CAGE)for(int i=0;i<nd;i++){float*d=DR[i],v=(d[1]-p.y)/d[2];if(v<-.02f||v>1)continue;float q=fabsf(p.x-d[0]-2.2f*(noi(V(p.y*.05f,d[0],1))-.5f)*2),e=d[3]*(1-.55f*v)*(.55f+.9f*noi(V(p.x*.35f,p.y*.02f,d[0])));float k=ss(e,e*.45f,q)*(1-.6f*v);if(k>0){a.c=mixv(a.c,hexc(0x5c8f1f),.8f*k);a.rough=mix(a.rough,.25f,k);a.em=add(a.em,mul(hexc(0x5f9a1c),.10f*k));}}
 float v=0;for(int i=0;i<3;i++){float dx=mx(mx(PL[i][0]-p.x,p.x-PL[i][1]),0),dy=p.y+800;v+=expf(-dx/52)*(dy>0?.18f*expf(-dy/120)+1.7f*expf(-dy/34):1.88f*expf(dy/28));}
 v*=.55f+.9f*mx(-n.y,0)+.25f*fabsf(n.x);a.em=add(a.em,mulv(add(mul(a.c,1.9f),V(.016f,.016f,.016f)),mul(V(.42f,1.f,.10f),v)));return a;}
static void cyl(float x,float y0,float y1,float z,float r,int m){prim*q=A(9,m,x-r,x+r,mn(y0,y1),mx(y0,y1),40);float a[]={x,(y0+y1)*.5f,z,fabsf(y1-y0)*.5f,r};memcpy(q->a,a,20);}
static void chain(float x,float y){for(float v=y+6;v<20;v+=11){int k=((int)((v-y)/11))&1;B(x,v,-2,k?4.4f:1.7f,7.2f,k?1.7f:4.4f,1.6f,STEEL);}}
static void hang(float x,float y,float w){for(int i=0;i<2;i++){float q=i?x+w-15:x+15;TO(q,y+4,-2,4.5f,1.7f,DARKM);chain(q,y+4);}}
static void lid(float x,float y,float w,float z,float d){B(x+w/2,y-2.4f,z,w/2+1,2.4f,d,1,LIP);}
static void outlet(float x,float y,float z,float r,float l){CZ(x,y,z,7,r,1.5f,RUST);TO(x,y,z+7,r-1,2.2f,STEEL);CZ(x,y,z+6.5f,1.2f,r-3,.4f,BLK);drip(x,y-r*.4f,l,r*.8f);}
static void wheel(float x,float y,float z,float r,int m){TO(x,y,z,r,1.6f,m);CZ(x,y,z-3,4,2.4f,.5f,STEEL);for(int i=0;i<3;i++){float a=i*2.094f+.4f;C(x,y,z,x+cosf(a)*r,y+sinf(a)*r,z,.9f,m);}}
/* pl, pr: a pool on the left or right side of this block */
static void ground(float x,float y,float w,float h,int side,int pt,int pl,int pr){y=-y;CO(x,x+w,y-h,y-3,-46,24);
 B(x+w/2,y-3,-8,w/2+(side?0:1),3,40,1,TOPC);B(x+w/2,y-2.6f,31,w/2+2,2.6f,2.6f,1,LIP);
 B(x+w/2,y-13,22,w/2+1,8,6,1.5f,STEEL);B(x+w/2,y-22,24,w/2+2,1.8f,7,1,STEEL);
 float hl=pl?74:0,hr=pr?74:0;if(pl)B(x+37,y-13,24.5f,38,7.4f,6,1,HAZ);if(pr)B(x+w-37,y-13,24.5f,38,7.4f,6,1,HAZ);
 for(float q=x+9+hl;q<x+w-4-hr;q+=17)S(q,y-13,28.5f,1.9f,RUST);
 if(!side)for(int k=0;k<2;k++){float e=k?x+w-7:x+7;int pool=k?pr:pl;B(e,y-23-(h-23)/2,23,6,(h-23)/2,6,1,pt);if(pool)B(e,y-23-46,23.6f,6.4f,46,6.4f,1,HAZ);for(float v=y-(pool?128:34);v>y-h;v-=26)S(e,v,29.5f,2,STEEL);}
 for(float px=x+(side?6:16);px+30<x+w;px+=92){float pw=mn(92,x+w-px-(side?6:16));if(pw<40)break;for(float v=y-28;v>y-h;v-=104){B(px+pw/2,v-1,24.4f,pw/2,1.6f,1.4f,.5f,BLK);if(px>x+20)B(px-1,v-52,24.4f,1.4f,52,1.4f,.5f,BLK);float k=R1(),c=px+pw/2;
   if(k<.15f&&pw>70){int lit=R1()<.4f;CZ(c,v-46,24,4,25,1.5f,STEEL);CZ(c,v-46,27,2,20,.5f,lit?WINL:WIND);B(c,v-46,29,1.3f,20,1.2f,.4f,STEEL);B(c,v-46,29,20,1.3f,1.2f,.4f,STEEL);for(int i=0;i<8;i++)S(c+cosf(i*.785f)*22.6f,v-46+sinf(i*.785f)*22.6f,28,1.5f,RUST);}
   else if(k<.30f){for(int i=0;i<4;i++)B(c,v-30-i*9,25.5f,20,2.6f,2.4f,.6f,DARKM);B(c,v-43,24.6f,25,24,1.6f,.6f,RUST);}
   else if(k<.56f){c=px+14+R1()*(pw-34);C(c,v-3,30,c,v-101,30,5.6f,R1()<.45f?pt:COPP);C(c+14,v-3,28,c+14,v-101,28,3,STEEL);for(int i=0;i<2;i++)B(c+6,v-24-i*52,28,15,2.4f,7.5f,.8f,STEEL);if(R1()<.55f)wheel(c,v-52,39,9,pt==PAINTB?PAINTB:PAINTR);}
   else if(k<.68f&&pw>70)outlet(c,v-38,25,13,62);}}}
static void basin(float x0,float x1){float w=x1-x0,cx=(x0+x1)/2;CO(x0,x1,-1100,-843,-46,24);B(cx,-842,-8,w/2,2.6f,40,1,WET);B(cx,-846,27,w/2,5,4,1,DIM);B(cx,-854,26,w/2,2,4,1,STEEL);
 /* back wall: old sheet piles, uneven on purpose so nobody takes it for a floor */
 int i=0;for(float o=x0+9;o<x1+9;o+=18,i++){float q=mn(o,x1-9);float t=i%2?-731:-724;if(R1()<.10f)t-=7+9*R1();B(q,(t-850)/2,i%2?-52:-47,i%2?8:9.6f,(t+850)/2,3,1.4f,WET);}
 B(cx,-776,-42,w/2,4,3,1,DIM);for(float q=x0+18;q<x1;q+=36)S(q,-776,-38.5f,1.8f,STEEL);
 for(float q=x0+66;q<x1-40;q+=mx((w-132)/roundf((w-132)/150),40))outlet(q,-757+4*R1(),-42,12,74);
 /* drains out of the side walls */
 for(int s=0;s<2;s++){float e=s?x1:x0,d=s?-1:1;C(e-d*6,-742,2,e+d*13,-742,2,6.5f,COPP);C(e+d*13,-742,2,e+d*13,-756,2,6.5f,COPP);cyl(e+d*13,-752,-760,2,8.6f,STEEL);cyl(e+d*3,-732.5f,-751.5f,2,2,STEEL);C(e+d*13,-760,2,e+d*13,-806,2,1.9f,GOO);S(e+d*13,-780,2,2.9f,GOO);}
 /* front, under the basin: a fat pipe with flanges and seams that leak */
 CX_(cx,-908,27,w/2+1,13,1.5f,RUST);for(float q=x0+30;q<x1;q+=(w-60)/roundf((w-60)/110)-.01f){CX_(q,-908,27,3.2f,17,1,STEEL);}
 for(float q=x0+20+R1()*40;q<x1-20;q+=60+R1()*80)drip(q,-855,26+R1()*34,5+R1()*4);
 for(float q=x0+46;q<x1-30;q+=92)for(float v=-930;v>-1090;v-=70)B(q,v-35,24.4f,1.4f,35,1.4f,.5f,BLK);}
static void deck2(float x,float y,float w,int big,int haz){y=-y;float zf=26,zb=-26;B(x+w/2,y-2.4f,0,w/2,2.4f,26,1,LIP);B(x+w/2,y-2.6f,zf+1.5f,w/2+1.5f,2.6f,2,1,LIP);B(x+w/2,y-9.4f,zf,w/2+1,4.6f,2.4f,1,haz?HAZ:RUST);if(!haz)for(float q=x+8;q<x+w-4;q+=15)S(q,y-9.4f,zf+2.8f,1.5f,STEEL);
 float b=y-(big?32:27);C(x+13,b,zf-4,x+w-13,b,zf-4,2.1f,STEEL);C(x+13,b,zb+6,x+w-13,b,zb+6,2.1f,STEEL);int n=roundf((w-16)/24);float k=(w-16)/n;for(int i=0;i<n;i++){float q=x+8+i*k;for(int j=0;j<2;j++){float z=j?zb+6:zf-4;C(q,y-11,z,q+k/2,b,z,1.35f,RUST);C(q+k/2,b,z,q+k,y-11,z,1.35f,RUST);}}
 int sk=big?4:2;for(int i=0;i<sk;i++){float q=big?x+w*(i+.5f)/sk:(i?x+w-25:x+25);if(!big){B(q,y-17,zf-1,13,9,7,3,DARKM);CZ(q,y-17,zf+6,2.4f,7.6f,1,STEEL);CZ(q,y-17,zf+8,1.2f,5.4f,.6f,BLK);for(int j=0;j<4;j++)S(q+(j%2?9.5f:-9.5f),y-17+(j/2?6:-6),zf+6,1.4f,RUST);}else{B(q,y-19,zf,11,4,4,1.4f,DARKM);B(q,y-19.6f,zf+3.6f,8.6f,1.9f,1.4f,.6f,LAMP);}}
 for(int i=0;i<2;i++){float q=i?x+w-16:x+16;CZ(q,b-3,0,7,5.5f,1.5f,DARKM);B(q,b-7,0,5,2.2f,8,1,LAMP);}}
static void vessel(float x,float y,float w,float h,int m){y=-y;float cy=y-h/2,gx=x+w/2;prim*p=A(0,m,x,x+w,y-h,y,40);float a[]={gx,cy-2,-10,w/2,h/2-2,40,30,0};memcpy(p->a,a,32);
 for(int i=0;i<4;i++){float q=x+30+i*(w-60)/3;B(q,cy-2,-10,6.5f,h/2+1,43,32,RUST);for(int j=0;j<6;j++)S(q,y-24-j*14.5f,34.6f,2.1f,STEEL);}
 CZ(gx,-507,30,6,34,2.5f,DARKM);TO(gx,-507,36,31,3.4f,BRASS);CZ(gx,-507,34,3.4f,29,.5f,SIGHT);for(int i=0;i<8;i++)S(gx+cosf(i*.785f+.39f)*31,-507+sinf(i*.785f+.39f)*31,39.6f,1.8f,STEEL);
 for(int s=-1;s<2;s+=2){C(gx+s*70,y-h+14,30,gx+s*70,y-h-30,30,8,COPP);C(gx+s*96,y-30,33,gx+s*96,y-86,33,3.4f,COPP);C(gx+s*96,y-86,33,gx+s*118,y-86,33,3.4f,COPP);wheel(gx+s*96,y-58,39,10,HAZ);}
 for(int i=0;i<2;i++){float q=i?x+w-34:x+34;B(q,y-h-65,-6,11,65,18,2,STEEL);B(q,y-h-65,13,14,65,2.4f,1,RUST);for(float v=y-h-10;v>y-h-126;v-=24)S(q,v,16.5f,2,STEEL);}C(x+44,y-h-8,-6,x+w-44,y-h-120,-6,4,RUST);C(x+w-44,y-h-8,-6,x+44,y-h-120,-6,4,RUST);
 B(gx,y-3,-10,w/2,3,40,1.5f,TOPC);B(gx,y-2.8f,31,w/2+1,2.8f,2.6f,1,LIP);}
/* hanging or standing solids: each fills its rectangle exactly */
static void tank(float x,float y,float w,float h,int m){y=-y;float cx=x+w/2,r=w/2;cyl(cx,y-3,y-h,-4,r-1.5f,m);cyl(cx,y,y-6,-4,r+.8f,LIP);cyl(cx,y-6,y-14,-4,r,RUST);cyl(cx,y-h+10,y-h,-4,r,RUST);B(cx,y-h*.5f,24,14,h*.27f,14,2,DARKM);B(cx,y-h*.5f,37.5f,8,h*.21f,1.5f,.6f,GOO);for(int i=0;i<4;i++)B(cx,y-h*.33f-i*h*.113f,39,8,1.2f,1,.4f,DARKM);
 for(int s=-1;s<2;s+=2)for(int i=0;i<5;i++)S(cx+s*(8+i*7.f),y-9,-4+sqrtf(mx(r*r-(8+i*7.f)*(8+i*7.f),0)),1.7f,STEEL);B(cx-r*.68f,y-h/2,25,3,h/2-12,3,1,STEEL);B(cx+r*.68f,y-h/2,25,3,h/2-12,3,1,STEEL);}
static void ibc(float x,float y,float w,float h){y=-y;float cx=x+w/2;B(cx,y-h/2,-3,w/2-4,h/2-5,23,7,CAGE);lid(x,y,w,-2,28);B(cx,y-h+5,-2,w/2,5,27,1.2f,RUST);for(int i=0;i<3;i++)B(cx+(i-1)*(w/2-9),y-h+4,25,8,4,3,1,DARKM);
 for(int i=0;i<5;i++)C(x+3+i*(w-6)/4,y-4,24,x+3+i*(w-6)/4,y-h+8,24,1.7f,STEEL);for(int i=1;i<5;i++)C(x+3,y-i*h/5,25,x+w-3,y-i*h/5,25,1.7f,STEEL);}
static void housing(float x,float y,float w,float h,int m){y=-y;float cx=x+w/2;B(cx,y-h/2-1,-2,w/2-1,h/2-2,25,2,m);lid(x,y,w,-2,29);for(int i=0;i<2;i++){B(cx,i?y-h+4.5f:y-9,24.5f,w/2,4.5f,3,1,RUST);B(i?x+w-4.5f:x+4.5f,y-h/2-2,24.5f,4.5f,h/2-3,3,1,RUST);}
 CZ(cx,y-h*.52f,24,3.4f,35,1,STEEL);CZ(cx,y-h*.52f,25.5f,3,30,.6f,BLK);for(int i=0;i<6;i++){float a=i*1.0472f+.3f,c=cosf(a),s=sinf(a);C(cx+c*8,y-h*.52f+s*8,27,cx+c*23-s*7,y-h*.52f+s*23+c*7,27,4.2f,DARKM);}CZ(cx,y-h*.52f,29,3,7.5f,1.4f,BRASS);for(int i=0;i<3;i++)B(cx,y-h*.52f+(i-1)*15,31.5f,i==1?30:26,1,1,.4f,STEEL);for(int i=0;i<4;i++)S(i%2?x+w-5:x+5,i/2?y-9:y-h+5,28.5f,2.2f,STEEL);}
int main(int c,char**v){(void)c;G=calloc(1,W*1100);KEY=nrm(V(-.36f,.80f,.62f));FILL=nrm(V(.7f,.2f,.7f));float ppu=atof(v[2]);int S_=atoi(v[3]);char n[99];pixhook=ph;sd=11;
 /* the moving platform on its own, 120 wide, 10 px of air around it, 12 above */
 deck2(1770,725,120,0,1);sprintf(n,"%s/lift.raw",v[1]);render(n,map,mt2,1760,-775,140,62,ppu,-60,60,.16f,S_,46);if(c>4)return 0;np=0;nd=0;sd=11;
 for(int i=0;i<2;i++){int pt=i?PAINTR:PAINTB;
  ground(XX(-10,80),-420,80,1600,1,pt,0,0);ground(XX(70,560),695,560,405,0,pt,i,!i);ground(XX(1010,420),695,420,405,0,pt,1,1);basin(XX(630,380),XX(630,380)+380);vessel(XX(90,270),445,270,120,pt);
  float d[][4]={{470,575,120,0},{765,695,110,1},{730,455,130,0},{905,575,110,0},{1035,455,100,0},{1310,455,100,0},{1340,575,100,0},{1540,455,110,0},{1530,695,110,1},{1600,325,110,0}};for(int j=0;j<10;j++)deck2(XX(d[j][0],d[j][2]),d[j][1],d[j][2],0,d[j][3]);
  tank(XX(600,86),335,86,130,pt);hang(XX(600,86),-335,86);tank(XX(1440,86),315,86,150,pt);hang(XX(1440,86),-315,86);
  /* on the floor: a rusty tank with a ladder */{float x=XX(1170,100),y=-575,cx=x+50;cyl(cx,y-3,y-120,-6,48.5f,RUST);cyl(cx,y,y-6,-6,50.8f,LIP);cyl(cx,y-6,y-14,-6,50,STEEL);cyl(cx,y-112,y-120,-6,50,STEEL);cyl(cx,y-52,y-72,-6,49.4f,HAZ);C(cx-9,y-8,44,cx-9,y-118,44,1.8f,STEEL);C(cx+9,y-8,44,cx+9,y-118,44,1.8f,STEEL);for(int j=0;j<8;j++)C(cx-9,y-18-j*13,44,cx+9,y-18-j*13,44,1.4f,STEEL);}
  /* barrels, pipes and rails behind the fighters */float bx=XX(505,0);for(int j=0;j<4;j++){float q=bx+(j<3?j*27-27:-12);cyl(q,-694+(j==3)*36,-658+(j==3)*36,-28,12.4f,j==1?pt:j==3?RUST:DARKM);}bx=XX(1075,0);for(int j=0;j<2;j++)cyl(bx+j*28-14,-694,-658,-28,12.4f,j==i?pt:RUST);
  float rail[][3]={{372,628},{1014,1160},{1280,1426}};for(int j=0;j<3;j++){float a=rail[j][0],e=rail[j][1],y=-695,s=(e-a)/roundf((e-a)/62);for(float q=a;q<=e+1;q+=s){float X=i?W-q:q;C(X,y,-42,X,y+32,-42,1.5f,DIM);}for(int k=1;k<3;k++)C(i?W-a:a,y+16*k,-42,i?W-e:e,y+16*k,-42,k==2?1.5f:1.1f,DIM);}
  /* legs of the middle platform, dark and behind */float lx=XX(1752,0);B(lx,-740,-34,7,102,6,1.5f,DIM);for(int k=0;k<4;k++)B(lx,-668-k*34,-30,9,2,8,.8f,DIM);
 }
 C(1752,-660,-34,W-1752,-760,-34,2.6f,DIM);C(W-1752,-660,-34,1752,-760,-34,2.6f,DIM);
 /* the ceiling of the hall: beams, a pipe and long lamps. The lab behind it is lab.c */
 B(W/2,-6,-10,W/2,9,34,2,DIM);B(W/2,-17,16,W/2,4,10,1,STEEL);CX_(W/2,-30,-16,W/2,7,1,COPP);for(int i=0;i<41;i++){float x=20+i*90.5f;B(x,-16,-4,5,13,26,1.5f,STEEL);S(x,-17,27,2.2f,RUST);CX_(x,-30,-16,3.5f,9.5f,1,STEEL);}
 for(int i=0;i<12;i++){float x=160+i*303.6f;C(x-34,-14,8,x-34,-34,8,1.6f,DARKM);C(x+34,-14,8,x+34,-34,8,1.6f,DARKM);B(x,-37,8,54,5,9,2,DARKM);B(x,-42.5f,8,48,2.4f,6,1.5f,LAMP);}
 basin(1430,2230);deck2(W/2-114,610,228,1,1);printf("prims %d\n",np);sprintf(n,"%s/toxic.raw",v[1]);render(n,map,mt2,0,-1080,W,1080,ppu,-60,60,.16f,S_,46);return 0;}
