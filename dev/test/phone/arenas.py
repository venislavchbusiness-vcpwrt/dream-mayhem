"""The arenas: picking one in the menu, how each looks, the toxic, and two phones in the same arena. python3 arenas.py"""
import subprocess
import common; common.PEEP += "Object.assign(window.X,{MAPS,POOL,PICK,IMG,LIFT:()=>LIFT});window.SPL=0;{const f=splash;splash=(...a)=>{if(isMe(a[0])||a[0].net)SPL++;f(...a)}};window.LIE=()=>{const f=NR.presence;NR.presence=(o)=>f(o.M?{...o,M:{...o.M,map:'length'}}:o)};"
from common import game, phone, OUT, HERE
er = []; bad = 0
def ok(what, v):
    global bad; bad += not v; print('ok ' if v else 'BAD', what)
# everybody stands still where we put them: [merc, x, y]
PUT = "(L)=>{const G=X.G;G.ready=0;G.time=200;G.B=[];G.F=[];G.P.forEach((p,i)=>{p.bot=false;p.hum=true;p.inv=0;const q=L[i];p.dead=q?0:99;if(q){Object.assign(p,{x:q[0],y:q[1],vx:0,vy:0,g:true,wet:false,hp:p.max})}});X.cam.x=L[0][0];X.cam.y=L[0][1]-60}"
PICS = "[...Array(10)].every((_,i)=>X.IMG['b'+i])"
ID = {'The plant': 'plant', 'Toxic': 'toxic', 'Panelki': 'panelki', 'Random': 'random'}; now = lambda g: g.evaluate("document.querySelector('#ar').dataset.a")
def arena(g, name):
    """through the arena screen, as a thumb does it"""
    g.tap('#ar'); g.wait_for_selector('#maps.on'); g.wait_for_timeout(300); g.tap('.mc[data-i="%d"]' % {'The plant': 0, 'Toxic': 1, 'Panelki': 2, 'Random': -1}[name]); g.wait_for_selector('#menu.on', timeout=3000)
    if now(g) != ID[name]: ok('the arena screen gives ' + name, False)
with game() as (b, U):
    for w, h in ((667, 375), (844, 390)):
        g = phone(b, U, er, w, h); g.wait_for_timeout(300); ok('starts with the plant', now(g) == 'plant' and g.evaluate("X.G.map") == 0)
        box = g.evaluate("[...document.querySelectorAll('#side>*,#snd')].map(e=>{const r=e.getBoundingClientRect();return [r.top,r.bottom]}).sort((a,b)=>a[0]-b[0])")
        ok(f'{w}: nothing in the menu overlaps', all(p[1] <= q[0] + .5 for p, q in zip(box, box[1:])) and box[-1][1] <= h)
        g.tap('#ar'); g.wait_for_timeout(500); g.screenshot(path=f'{OUT}/arena-choice{w}.png'); fit = g.evaluate("[...document.querySelectorAll('#maph>*,.mc')].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"); ok(f'{w}: the arena screen fits', all(q[0] >= -1 and q[1] >= -1 and q[2] <= w + 1 and q[3] <= h + 1 for q in fit) and len(fit) == 6); g.tap('#mapx'); g.wait_for_selector('#menu.on')
        arena(g, 'Toxic'); g.wait_for_timeout(1500); print('   pictures of Toxic there:', g.evaluate(PICS)); g.screenshot(path=f'{OUT}/arena-menu{w}.png')
        g.reload(); g.wait_for_selector('#menu.on'); ok('and remembers', now(g) == 'toxic'); g.close() if w == 667 else None
    wait = g.wait_for_timeout
    g.tap('#play'); wait(300); ok('Toxic starts', g.evaluate("X.G.map") == 1); wait(1200); g.screenshot(path=f'{OUT}/arena-start.png')
    g.evaluate(PUT, [[590, 695], [1060, 695], [560, 575], [820, 695], [960, 575]]); wait(500); g.screenshot(path=f'{OUT}/toxic-pool.png')
    g.evaluate(PUT, [[705, 700], [560, 695], None, [1060, 695]]); g.evaluate("SPL=0"); g.wait_for_function("SPL>0", timeout=4000); wait(90); g.screenshot(path=f'{OUT}/toxic-splash.png'); a = g.evaluate("[X.G.t,X.G.me.hp/X.G.me.max]"); wait(2000); q = g.evaluate("[X.G.t,X.G.me.hp/X.G.me.max,SPL]"); r = (a[1] - q[1]) / (q[0] - a[0]); ok(f'the toxic burns 25 % a second ({r:.3f}), with one splash', .22 < r < .28 and q[2] == 1)
    g.evaluate(PUT, [[1830, 610], [1610, 695], None, [2060, 695]]); wait(600); g.screenshot(path=f'{OUT}/toxic-middle.png')
    # the moving platform carries you, and there is an orb on it
    g.evaluate(PUT, [[X0 := g.evaluate("X.LIFT().r.x+30"), 725], None, None, [2100, 695]]); a = g.evaluate("[X.G.t,X.G.me.x-X.LIFT().r.x,X.LIFT().r.x]"); far = 0
    for i in range(6): wait(900); q = g.evaluate("[X.G.me.y,X.G.me.x-X.LIFT().r.x,X.LIFT().r.x]"); far = max(far, abs(q[2] - a[2])); g.screenshot(path=f'{OUT}/lift{i}.png') if i in (1, 4) else None
    ok(f'the moving platform carries him ({far:.0f} px)', far > 120 and abs(q[1] - a[1]) < 3 and q[0] == 725)
    g.evaluate("X.start(0,1,false,null,'koth',[],1)"); g.evaluate(PUT, [[1760, 610], None, None, [1900, 610]]); wait(600); g.screenshot(path=f'{OUT}/toxic-hill.png')
    # nobody waits for the pictures
    g.evaluate("window.KEEP={};for(let i=0;i<10;i++){KEEP[i]=X.IMG['b'+i];delete X.IMG['b'+i]}"); wait(200); g.screenshot(path=f'{OUT}/toxic-plain.png'); g.evaluate("for(let i=0;i<10;i++)if(KEEP[i])X.IMG['b'+i]=KEEP[i]")
    for _ in range(3): g.evaluate("document.querySelector('#back').onclick()"); wait(100)
    arena(g, 'Random'); seen = set()
    for _ in range(30): g.evaluate("document.querySelector('#again').onclick()"); seen.add(g.evaluate("X.G.map"))
    ok('random gives all three', seen == {0, 1, 2}); g.evaluate("document.querySelector('#back').onclick()"); arena(g, 'The plant'); g.tap('#play'); wait(300); ok('the plant starts', g.evaluate("X.G.map") == 0)
    g.evaluate(PUT, [[1500, 560], None, None, [1700, 610]]); wait(600); g.screenshot(path=f'{OUT}/plant.png'); g.close()
    # Panelki starts, with its pictures
    g = phone(b, U, er); arena(g, 'Panelki'); wait = g.wait_for_timeout; wait(2500); ok('the pictures of Panelki are there', g.evaluate("[...Array(10)].every((_,i)=>X.IMG['c'+i])&&!!X.IMG.dusk&&!!X.IMG.city")); g.tap('#play'); wait(400); ok('Panelki starts', g.evaluate('X.G.map') == 2)
    for n, L in (('mid', [[1800, 575], [1620, 695], None, [1890, 575], [2060, 695]]), ('nest', [[1240, 400], [930, 440], None, [1525, 560], [1700, 815]]), ('street', [[1240, 815], [1400, 815], None, [1080, 815], None]), ('home', [[640, 455], [450, 575], None, [890, 575], [1060, 695]])): g.evaluate(PUT, L); wait(900); g.screenshot(path=f'{OUT}/panelki-{n}.png')
    g.close()
    # two phones: the arena is the host's, also for somebody who comes back
    br = subprocess.Popen(['node', 'relay.js', '9101'], cwd=HERE + '/..', stdout=subprocess.PIPE); br.stdout.readline(); I = "window.LINKTEST={relays:['ws://127.0.0.1:9101'],ice:[],nortc:true}"
    try:
        A = phone(b, U, er, init=I); A.wait_for_timeout(1200); arena(A, 'Toxic'); A.tap('#tog'); A.wait_for_timeout(500); A.evaluate("(()=>{const e=document.querySelector('#nick');e.value='Host';e.dispatchEvent(new Event('change'))})()"); A.tap('#nlink'); A.wait_for_timeout(1500); url = A.evaluate("LINK.url()")
        def join():
            F = phone(b, url, er, init=I); F.wait_for_selector('#net.on', timeout=15000); own = F.evaluate("document.querySelector('#ar').dataset.a"); F.tap('#nopen')
            F.wait_for_function("X.G.cl&&X.G.state==='play'", timeout=15000); F.wait_for_timeout(1500); ok('friend plays in the arena of the host (his own menu says ' + own + ')', F.evaluate("X.G.map") == A.evaluate("X.G.map") == 1 and F.evaluate("X.POOL.length") == 4); return F
        F = join(); A.evaluate("X.G.ready=0;X.G.P.forEach(p=>p.inv=0);X.G.me.bot=true"); F.evaluate("X.G.me.bot=true"); F.wait_for_timeout(9000)
        d = max(abs(A.evaluate('X.LIFT().r.x') - F.evaluate('X.LIFT().r.x')) for _ in range(12)); ok(f'the moving platform is in the same place on both phones ({d:.0f} px)', d < 16)
        n = A.evaluate("JSON.stringify(LINK&&X.NET.bytes)"); ok(f'snapshot {n} letters, under 4 KB', int(n) < 4000); F.screenshot(path=f'{OUT}/toxic-friend.png')
        A.evaluate("X.G.P.forEach(p=>{p.bot=false;if(!p.net)p.inv=99});(()=>{const p=X.G.P.find(p=>p.net);p.dead=0;p.inv=0;p.hp=p.max})()"); F.evaluate("X.G.me.bot=false;SPL=0"); F.wait_for_timeout(300); F.evaluate("Object.assign(X.G.me,{dead:0,x:700,y:760,vx:0,vy:0})")
        F.wait_for_function("X.G.me.dead>0&&SPL>0", timeout=16000); F.screenshot(path=f'{OUT}/toxic-friend-in.png'); r = [F.evaluate("SPL"), A.evaluate("[X.G.P.find(p=>p.net).dead,SPL]")]; ok(f'the friend burns to death in it on both phones, one splash each {r}', r[0] == 1 and r[1][0] > 0 and r[1][1] > 0)
        F.close(); A.wait_for_timeout(1500); F = join()
        A.close(); F.wait_for_function("!X.G.cl", timeout=20000); ok('the host is gone, the match goes on in Toxic', F.evaluate("X.G.map") == 1 and F.evaluate("X.G.state") == 'play')
        A = phone(b, url, er, init=I); A.wait_for_function("LINK.up&&(document.querySelector('#tog').textContent.startsWith('Join')||document.querySelector('#net').classList.contains('on'))", timeout=15000); A.wait_for_timeout(800); A.tap('#nopen' if A.evaluate("document.querySelector('#net').classList.contains('on')") else '#tog')
        A.wait_for_function("X.G.cl", timeout=15000); A.wait_for_timeout(500); ok('and he comes back into it', A.evaluate("X.G.map") == 1)
        # nonsense from the other phone
        A.close(); F.wait_for_timeout(1500); F.evaluate("LIE()"); A = phone(b, url, er, init=I); A.wait_for_function("LINK.up&&(document.querySelector('#tog').textContent.startsWith('Join')||document.querySelector('#net').classList.contains('on'))", timeout=15000); A.wait_for_timeout(800); A.tap('#nopen' if A.evaluate("document.querySelector('#net').classList.contains('on')") else '#tog')
        A.wait_for_function("X.G.cl", timeout=15000); ok('a nonsense arena from the other phone is the plant', A.evaluate("X.G.map") == 0)
    finally: br.kill(); br.wait()
with game() as (b, U):
    # the same with a friend in Panelki: both on the same map, he takes damage, the match ends the same on both
    br = subprocess.Popen(['node', 'relay.js', '9102'], cwd=HERE + '/..', stdout=subprocess.PIPE); br.stdout.readline(); I = "window.LINKTEST={relays:['ws://127.0.0.1:9102'],ice:[],nortc:true}"
    try:
        A = phone(b, U, er, init=I); A.wait_for_timeout(1200); arena(A, 'Panelki'); A.tap('#tog'); A.wait_for_timeout(500); A.evaluate("(()=>{const e=document.querySelector('#nick');e.value='Host';e.dispatchEvent(new Event('change'))})()"); A.tap('#nlink'); A.wait_for_timeout(1500); url = A.evaluate("LINK.url()")
        F = phone(b, url, er, init=I); F.wait_for_selector('#net.on', timeout=15000); F.tap('#nopen'); F.wait_for_function("X.G.cl&&X.G.state==='play'", timeout=15000); F.wait_for_timeout(1500); ok('friend plays in Panelki too', F.evaluate("X.G.map") == A.evaluate("X.G.map") == 2)
        A.evaluate("X.G.ready=0;X.G.me.bot=true"); F.evaluate("X.G.me.bot=true"); F.wait_for_timeout(12000); d = A.evaluate("X.G.P.map(p=>[p.x,p.y,p.dead>0])"); e = F.evaluate("X.G.P.map(p=>[p.x,p.y,p.dead>0])"); off = max([abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(d, e) if not p[2] and not q[2]] or [0]); ok(f'everybody is in the same place on both phones, up to {off:.0f} px', off < 120); F.screenshot(path=f'{OUT}/panelki-friend.png')
        A.evaluate("X.G.score=[7,3];X.G.time=.1"); F.wait_for_selector('#end.on', timeout=9000); A.wait_for_selector('#end.on', timeout=9000); ok('it ends on both', True)
    finally: br.kill(); br.wait()
print('problems', bad, 'errors', er[:5], '| pictures in', OUT)
