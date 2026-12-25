"""One whole match with each merc in real time, about 2 minutes each. python3 full.py [merc 0-5]"""
import sys, time
from common import game, phone
er = []
with game() as (b, U):
    for c in ([int(sys.argv[1])] if len(sys.argv) > 1 else range(6)):
        g=phone(b,U,er,568,320);g.tap(f'#c{c}');g.tap('#play');g.wait_for_timeout(300);g.evaluate("X.G.me.bot=true;window.N=0;window.T0_=performance.now();(function f(){N++;requestAnimationFrame(f)})()");t=time.time();g.wait_for_selector('#end.on',timeout=330000);print(c,round(time.time()-t),'s',g.inner_text('#res'),g.evaluate("[X.G.score.join('-'),Math.round(N*1000/(performance.now()-T0_))+' fps']"),flush=True);g.close()
    print('errors', er)
