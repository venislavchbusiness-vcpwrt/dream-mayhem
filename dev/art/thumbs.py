"""The pictures on the arena screen, img/t0.webp and so on: a fight in the middle of each arena, taken from the running game.
A new arena needs a line in S (merc, x, y, side it looks to, does it shoot) and one in ABOUT in game.js. python3 thumbs.py"""
import os, sys, cv2
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'test', 'phone'))
import common; common.PEEP += "Object.assign(window.X,{IMG,LIFT:()=>LIFT});window.NOHUD=()=>{hud=()=>{};pads=()=>{};slots=()=>{}};"
from common import game, phone
er=[]
PUT="""([m,L])=>{X.start(L[0][0],1,false,null,'tdm',[],m);const G=X.G;G.ready=0;G.time=200;G.P.forEach((p,i)=>{p.bot=false;p.hum=true;p.inv=0;p.name='';const q=L[i];p.dead=q?0:99;if(q){p.cls=p.next=q[0];p.max=p.hp=1e5;Object.assign(p,{x:q[1],y:q[2],vx:0,vy:0,g:true,face:q[3],ang:q[3]<0?Math.PI:0});p.in.fire=!!q[4];p.in.aim=q[3]<0?Math.PI:0;}});X.cam.x=1830;X.cam.y=L[0][2]-60}"""
S={0:[[0,1770,610,1],[2,1500,560,1],[3,1355,675,1],[4,1900,610,-1],[5,2150,560,-1],[1,2300,675,-1]],
   1:[[2,1775,610,1],[0,1590,695,1],[4,1400,695,1],[3,1890,610,-1,1],[5,2075,695,-1],[1,2010,325,-1]],
   2:[[5,1772,575,1],[2,1625,695,1],[0,1470,775,1],[1,1895,575,-1],[4,2035,695,-1],[3,2190,775,-1]]}
with game() as (b,U):
    g=phone(b,U,er,900,549,1.6);g.wait_for_timeout(3000);g.evaluate("NOHUD()");g.add_style_tag(content='.scr,#snd,#call{display:none!important}')
    for m in S:
        g.evaluate(PUT,[m,S[m]])
        g.wait_for_timeout(1800); f = f'/tmp/thumb{m}.png'; g.screenshot(path=f); s = cv2.imread(f); h, w = s.shape[:2]; k = int(h * .94); x0 = int(w * .482) - k // 2
        cv2.imwrite(f'{D}/../../img/t{m}.webp', cv2.resize(s[int(h * .03):int(h * .03) + k, x0:x0 + k], (640, 640), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80])
print('errors', er[:3])
