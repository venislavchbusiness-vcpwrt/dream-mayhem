"""How even the movement is on 60, 90 and 120 Hz screens, and how long the game itself thinks per picture. python3 smooth.py"""
import common
from common import game, phone
common.PEEP += """window.EVEN=(hz)=>{const m=G.me,n=(1000/hz),out=[],dm=drawMerc;let t=last;G.ready=0;G.time=200;G.B=[];G.P.forEach(p=>{p.bot=false;if(p!==m)p.dead=99});Object.assign(m,{x:400,y:695,vx:0,vy:0,g:true,cls:4,face:1});K.r=1;
const st=stage;const ff=follow;for(let i=0;i<hz*.9;i++){t+=n+(Math.random()-.5)*1.2;const r=window.requestAnimationFrame;window.requestAnimationFrame=()=>0;const s0=performance.now();loop(t);window.requestAnimationFrame=r;const a=clamp(acc*60,0,1);out.push([m.x+(m.x-m.lx)*(a<.05?0:a),performance.now()-s0])}K.r=0;
const d=[];for(let i=Math.round(hz*.35);i<out.length;i++)d.push(out[i][0]-out[i-1][0]);const want=222*(m.x>1200?1:1)/hz;const top=out.map((o,i)=>[i,Math.round(o[1])]).sort((a,b)=>b[1]-a[1]).slice(0,4).join(' ');const js=out.map(o=>o[1]).sort((a,b)=>a-b);
return {hz,step:+(d.reduce((a,b)=>a+b)/d.length).toFixed(2),smallest:+Math.min(...d).toFixed(2),biggest:+Math.max(...d).toFixed(2),think:+js[js.length>>1].toFixed(2),worst:top}};"""
er = []
with game() as (b, U):
    g = phone(b, U, er, 844, 390, 2); g.tap('#play'); g.wait_for_timeout(1500); g.evaluate("window.requestAnimationFrame=()=>0"); g.wait_for_timeout(100); bad = 0
    for hz in (60, 60, 90, 120):
        r = g.evaluate(f"EVEN({hz})"); ok = r['smallest'] > r['step'] * .7 and r['biggest'] < r['step'] * 1.3; bad += not ok; print('ok ' if ok else 'BAD', r)
print('problems', bad, 'errors', er)
