"""Calling off a special with the thumb: aim and let go fires, aim and come back does not, a tap fires, except the hook: that one only goes when let go outside its button. python3 cancel.py"""
import common; common.PEEP += "window.BT=()=>btn();window.SC=()=>[LW,LH,U];window.KT=kit;window.AB=ABIL;"
from common import game, phone, OUT
er = []; bad = 0; n = 0
GO = """([path,up])=>{const c=document.querySelector('canvas'),f=(t,x,y)=>{const o={pointerId:7,pointerType:'touch',clientX:x,clientY:y,bubbles:true,cancelable:true};(t==='pointerdown'?c:window).dispatchEvent(new PointerEvent(t,o))};
path.forEach((q,i)=>f(i||window.HELD?'pointermove':'pointerdown',q[0],q[1]));window.HELD=!up;if(up)f('pointerup',...path[path.length-1])}"""
RESET = "([c,a])=>{const G=X.G,m=G.me;G.ready=0;G.time=200;G.B=[];G.F=[];G.P.forEach(p=>{p.bot=false;p.inv=9;if(p!==m)p.dead=99});m.dead=0;m.cls=m.next=c;m.load[c]=[0,a,0,0];m.hp=m.max=X.CLS[c].hp;m.cd=0;m.stun=0;m.in.abil=false}"
CD = "[X.G.me.cd>0,X.G.B.length+X.G.F.length]"
with game() as (b, U):
    for w, h in ((844, 390), (568, 320), (932, 430)):
        g = phone(b, U, er, w, h); g.tap('#play'); g.wait_for_timeout(300)
        for c in range(6):
            for a in range(4):
                g.evaluate(RESET, [c, a]); k = g.evaluate("KT(X.G.me,1)"); hook = k == 'hook'; aimed = k not in ('stim', 'storm', 'burn', 'feed', 'ghost', 'trap')
                x, y = g.evaluate("BT().S")[:2]; u = g.evaluate("SC()[2]") * w / g.evaluate("SC()[0]")
                for name, path, fires in (('back', [(x, y), (x - 60 * u, y + 5 * u), (x - 5 * u, y + 4 * u)], not aimed), ('aim', [(x, y), (x - 60 * u, y)], True), ('tap', [(x, y)], not hook), ('tap slip', [(x, y), (x - 9 * u, y)], not hook), ('short aim', [(x, y), (x - 20 * u, y)], not hook), ('back and out again', [(x, y), (x - 60 * u, y), (x, y), (x - 50 * u, y)], True)):
                    s = u and [[p[0], p[1]] for p in path]; g.evaluate(RESET, [c, a]); g.evaluate(GO, [s, False]); g.wait_for_timeout(35)
                    if (w, c, a, name) == (844, 3, 2, 'back'): g.wait_for_timeout(200); g.screenshot(path=OUT + '/cancel1.png')
                    if (w, c, a, name) == (844, 3, 2, 'aim'): g.wait_for_timeout(200); g.screenshot(path=OUT + '/cancel0.png')
                    g.evaluate(GO, [[s[-1]], True]); g.wait_for_timeout(50); r = g.evaluate(CD); n += 1
                    if r[0] != fires: bad += 1; print('BAD', w, k, name, r)
        g.close()
print('checked', n, 'problems', bad, 'errors', er)
