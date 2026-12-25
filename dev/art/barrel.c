#define main arena_main
#include "arena.c"
#undef main
int main(){G=calloc(1,W*1100);KEY=nrm(V(-.36f,.80f,.62f));FILL=nrm(V(.7f,.2f,.7f));pixhook=ph;np=0;
 prim*z=A(9,PAINTR,-17,17,0,46,30);float a[]={0,23,0,23,15.5f};memcpy(z->a,a,20);SN(-12,12,45,-10,10,4);
 CZ(0,23,14,3,8.6f,.8f,BRASS);C(0,28,18,0,20.5f,18,1.5f,BLK);S(0,17.4f,18,1.5f,BLK);
 render("out/barrel.raw",map,mt,-24,-4,48,60,3,-40,40,.0f,3,30);return 0;}
