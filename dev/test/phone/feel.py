"""Does it still move like the version he loved? Films one merc doing the same things (run, two jumps, land, turn, shoot, throw) and writes film_TAG_CLS.json.
git worktree add /tmp/old cfc1ab8 ; python3 feel.py /tmp/old old 3 ; python3 feel.py ../../.. new 3 ; python3 feel.py compare 3      (3 = merc)"""
import sys,json,os
if sys.argv[1]=='compare':
    import numpy as np
    A,B=(np.array(json.load(open(f'/tmp/film_{t}{sys.argv[2]}.json'))[0]) for t in('old','new'));print('where he is, difference:',np.abs(A[:,1:3]-B[:,1:3]).max())
    for n,(a,b) in dict(run=(.5,.8),jump=(.8,1.7),land_turn=(1.7,2.6),shoot=(3,3.7)).items():
        q=(A[:,0]>a)&(A[:,0]<b);u,v=A[q,3],B[q,3];print(f'{n:10s} head travels old {np.ptp(u):.1f} new {np.ptp(v):.1f} px, same rhythm {np.corrcoef(u,v)[0,1]:.2f} (over .85 is good)')
    sys.exit()
ROOT,TAG,CLS=sys.argv[1:4];sys.path.insert(0,os.path.abspath(ROOT)+'/dev/test/phone')
import common
common.PEEP+="""window.FILM=(cls)=>{const m=G.me;G.ready=0;G.time=200;G.B=[];G.F=[];G.P.forEach(p=>{p.bot=false;if(p!==m)p.dead=99});m.cls=m.next=cls;Object.assign(m,{x:430,y:695,vx:0,vy:0,g:true,face:1,ang:0,A:null,ph:0,max:CLS[cls].hp,hp:CLS[cls].hp,st:CLS[cls].stam,wcd:0,rec:0,ch:0});K.l=K.r=0;last=0;acc=0;let t=0;const raf=window.requestAnimationFrame;window.requestAnimationFrame=()=>0;const out=[],pics=[];const [k,c]=mkc(300,300);const J={};loop(.001);
const once=(n,s,f)=>{if(!J[n]&&t/1000>s){J[n]=1;f()}};
for(let i=0;i<60*4.4;i++){t+=1000/60;const s=t/1000;K.r=s>.3&&s<1.7?1:0;K.l=s>1.9&&s<2.4?1:0;once('a',.8,()=>m.in.jump=true);once('b',1.12,()=>m.in.jump=true);
mouse=null;TT={}.x;loopAim(m,s);loop(t+.001);
c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,300,300);c.setTransform(2,0,0,2,130,240);drawMerc(c,m,cls*2,t/1000);const d=c.getImageData(0,0,300,300).data;let y0=300,x1=0,x0=300;for(let y=0;y<300;y+=1)for(let x=60;x<200;x+=2)if(d[(y*300+x)*4+3]>120){if(y<y0)y0=y;}
out.push([+s.toFixed(3),m.x,m.y,(240-y0)/2,m.A.ln,m.A.rc]);if(i%6===0)pics.push(k.toDataURL())}
window.requestAnimationFrame=raf;return [out,pics]};
window.loopAim=(m,s)=>{if(s>3&&s<3.35){TT[5]={k:'A',x0:0,y0:0,x:60*U,y:0,d:1}}else delete TT[5];if(s>3.95&&!m.zz){m.zz=1;m.th=.36;m.tk=0}};""".replace("mouse=null;TT={}.x;","mouse=null;")
from common import game,phone
er=[]
with game() as (b,U):
    g=phone(b,U,er,844,390,1);g.tap('#play');g.wait_for_timeout(1300);g.evaluate("window.requestAnimationFrame=()=>0");g.wait_for_timeout(120);R=g.evaluate(f"FILM({CLS})")
print(TAG,CLS,er[:2]);json.dump(R,open(f'/tmp/film_{TAG}{CLS}.json','w'))
