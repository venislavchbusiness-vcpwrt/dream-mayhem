"""Small things that used to annoy: dying while tapping, a held arrow, an early special, calling off a shot, leaving. Alone and with a friend. python3 controls.py"""
import subprocess
import common; common.PEEP += "window.BT=()=>btn();window.QQ=()=>QB();window.SWP=swp;window.SLX=slotX;window.UU=()=>[LW,LH,U];"
from common import game, phone, OUT, HERE
er = []; bad = 0
D = """([id,t,x,y])=>{const c=document.querySelector('canvas'),o={pointerId:id,pointerType:'touch',clientX:x,clientY:y,bubbles:true,cancelable:true};(t==='down'?c:window).dispatchEvent(new PointerEvent('pointer'+t,o))}"""
R = "([c,a])=>{const G=X.G,m=G.me;G.ready=0;G.time=200;G.B=[];G.F=[];G.P.forEach(p=>{p.bot=false;p.inv=9;if(p!==m)p.dead=99});m.dead=0;m.cls=m.next=c;m.load[c]=[0,a,0,0];m.hp=m.max=X.CLS[c].hp;m.cd=0;m.wcd=0;m.ch=0;m.was=false;m.in.abil=false}"
def ok(what, v):
    global bad; bad += not v; print('ok ' if v else 'BAD', what)
with game() as (b, U):
    for w, h in ((844, 390), (568, 320)):
        g = phone(b, U, er, w, h); g.tap('#play'); g.wait_for_timeout(300); B = g.evaluate("BT()"); u = g.evaluate("UU()[2]")
        t = lambda *a: g.evaluate(D, list(a)); wait = g.wait_for_timeout
        g.evaluate(R, [0, 0]); wait(50); g.evaluate("X.G.me.dead=7.9"); wait(60); s = g.evaluate("SWP(5)"); t(1, 'down', *s); t(1, 'up', *s); ok('tap right after dying changes nothing', g.evaluate("X.G.me.next") == 0); g.screenshot(path=f'{OUT}/died{w}.png')
        wait(1100); t(1, 'down', *s); t(1, 'up', *s); ok('a second later you can choose', g.evaluate("X.G.me.next") == 5); g.screenshot(path=f'{OUT}/choose{w}.png')
        l = "JSON.stringify(X.G.me.load[5])"; q = g.evaluate(l); t(1, 'down', g.evaluate("SLX(0)"), h - 40 * u); t(1, 'up', 0, 0); ok('and your picks', g.evaluate(l) != q)
        g.evaluate(R, [0, 0]); wait(50); g.evaluate("X.G.me.dead=.5;X.G.P[0].dead=.5"); wait(60); t(1, 'down', *B['R'][:2]); wait(700); x = g.evaluate("X.G.me.x"); wait(500); ok('arrow held while dead runs after respawn', g.evaluate("X.G.me.x") - x > 60); t(1, 'up', *B['R'][:2])
        for cd, want in ((.25, True), (1.2, False)):
            g.evaluate(R, [3, 1]); g.evaluate(f"X.G.me.cd={cd}"); t(3, 'down', *B['S'][:2]); t(3, 'up', *B['S'][:2]); wait(60); n0 = g.evaluate("X.G.me.an|0"); wait(1500 if not want else 350); ok(f'special {cd} s early ' + ('waits and fires' if want else 'does nothing'), (g.evaluate("X.G.me.an|0") > n0) == want)
        x, y = B['A'][:2]
        for c, name in ((1, 'bow'), (5, 'rifle'), (3, 'shotgun'), (0, 'minigun')):
            sh = "[X.G.me.sn|0,X.G.me.ch]"
            for path, fires in (([(x - 60 * u, y)], True), ([(x - 60 * u, y), (x - 5 * u, y)], False), ([(x - 60 * u, y), (x, y), (x - 62 * u, y)], True), ([(x - 75 * u, y), (x - 40 * u, y + 5 * u)], False), ([], True), ([(x - 25 * u, y), (x - 9 * u, y)], True)):
                if c == 0: continue
                g.evaluate(R, [c, 0]); wait(40); n0 = g.evaluate(sh)[0]; t(4, 'down', x, y); wait(60)
                for p in path: t(4, 'move', *p); wait(60)
                if c == 1 and not fires: wait(500); g.screenshot(path=f'{OUT}/bow{w}.png')
                t(4, 'up', *(path[-1] if path else (x, y))); wait(90); r = g.evaluate(sh); ok(f'{name} {len(path)} moves, ' + ('fires' if fires else 'called off'), (r[0] > n0) == fires and r[1] == 0)
        # leave
        g.evaluate(R, [0, 0]); wait(60); t(6, 'down', *g.evaluate("QQ()")[:2]); wait(200); ok('pause opens', g.evaluate("X.scr()") == 'pause'); g.screenshot(path=f'{OUT}/pause{w}.png'); a = g.evaluate("X.G.time"); wait(500); ok('alone the clock stands still', g.evaluate("X.G.time") == a)
        g.tap('#stay'); wait(400); ok('and goes on', g.evaluate("X.G.time") < a and g.evaluate("X.G.state") == 'play'); t(6, 'down', *g.evaluate("QQ()")[:2]); wait(150); g.tap('#leave'); wait(300); ok('leaving goes to the menu', g.evaluate("X.scr()") == 'menu'); g.tap('#play'); wait(300); ok('a new match starts', g.evaluate("X.G.state==='play'&&X.G.time>200&&!X.scr()")); g.close()
    br = subprocess.Popen(['node', 'relay.js', '9101'], cwd=HERE + '/..', stdout=subprocess.PIPE); br.stdout.readline(); I = "window.LINKTEST={relays:['ws://127.0.0.1:9101'],ice:[],nortc:true}"
    try:
        for who in ('friend leaves', 'host leaves'):
            A = phone(b, U, er, init=I); A.wait_for_timeout(1200); A.tap('#tog'); A.wait_for_timeout(500); A.tap('#nlink'); A.wait_for_timeout(1500)
            F = phone(b, A.evaluate("LINK.url()"), er, init=I); F.wait_for_selector('#net.on', timeout=15000); F.tap('#nopen'); F.wait_for_function("X.G.cl&&X.G.state==='play'", timeout=12000)
            A.evaluate("X.G.ready=0;X.G.P.forEach(p=>{p.inv=60;p.bot=false});window.SH=0;setInterval(()=>{X.G.B.forEach(q=>{if(q.p.net&&!q.zz){q.zz=1;SH++}})},8)"); F.wait_for_timeout(600)
            if who == 'friend leaves':
                A.evaluate("(()=>{const p=X.G.P.find(p=>p.net);p.cls=p.next=1})()"); F.evaluate("X.G.me.cls=X.G.me.next=1"); x, y = F.evaluate("BT().A")[:2]
                for back in (True, False):
                    A.evaluate("SH=0"); F.evaluate(D, [4, 'down', x, y])
                    for q in [(x + 60, y)] + ([(x, y)] if back else []): F.wait_for_timeout(300); F.evaluate(D, [4, 'move', *q])
                    F.wait_for_timeout(300); F.evaluate(D, [4, 'up', x if back else x + 60, y]); F.wait_for_timeout(700); n = A.evaluate("SH"); ok(f"online bow {'called off' if back else 'fired'}: host saw {n}", (n == 0) == back)
            P, Q = (F, A) if who == 'friend leaves' else (A, F)
            P.evaluate(D, [6, 'down', *P.evaluate("QQ()")[:2]]); P.wait_for_timeout(200); a = P.evaluate("X.G.time"); P.wait_for_timeout(700); ok(who + ': online the clock keeps going', P.evaluate("X.G.time") < a); P.screenshot(path=OUT + '/leave-online.png')
            P.tap('#leave'); P.wait_for_timeout(500); ok(who + ': he is in the menu', P.evaluate("X.scr()") == 'menu'); Q.wait_for_timeout(3500); a = Q.evaluate("X.G.time"); Q.wait_for_timeout(500); ok(who + ': the other plays on', Q.evaluate("X.G.state==='play'&&!X.G.cl") and Q.evaluate("X.G.time") < a); print(Q.evaluate("X.G.P.map(p=>p.name+(p.bot?' b':'')).join()")); A.close(); F.close()
    finally: br.kill()
print('problems', bad, 'errors', er)
