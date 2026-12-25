"""The end of a match on a phone screen, and on two phones by link. Pictures: end0.jpg in the shots folder. python3 ending.py"""
import subprocess
import common; common.PEEP += "window.LS=()=>lastS;window.SY=()=>SAY.map(q=>q.a+' / '+q.m);"
from common import game, phone, OUT
from PIL import Image
er = []; F = []
def pic(g, n): f = f'{OUT}/end-{n}.png'; g.screenshot(path=f); F.append(f)
with game() as (b, U):
    for w, h, mode in ((844, 390, 0), (568, 320, 1)):
        g = phone(b, U, er, w, h); pic(g, f'menu{w}'); g.tap(f'#g{mode}'); g.tap('#play'); g.wait_for_timeout(400)
        g.evaluate("X.G.ready=0;X.G.me.inv=99;X.G.score=[7,9];X.G.time=60.4"); g.wait_for_timeout(900); print(g.evaluate("SY()")); pic(g, f'minute{w}')
        g.evaluate("X.G.time=10.5"); g.wait_for_timeout(1000); print('tick heard', g.evaluate("!!LS().tick")); g.wait_for_timeout(1500); pic(g, f'ten{w}')
        g.evaluate("X.G.P.forEach(p=>{p.inv=99});X.G.time=2.6"); g.wait_for_timeout(800); pic(g, f'three{w}')
        g.evaluate("X.G.P.forEach(p=>{p.inv=99});X.G.Z.own=-1;X.G.score=[9,9];X.G.time=.1"); g.wait_for_timeout(700); pic(g, f'level{w}'); print('still on', g.evaluate("[X.G.state,X.G.time,X.G.score.join('-')]"))
        g.evaluate("X.G.score[0]++"); g.wait_for_selector('#end.on', timeout=9000); print(g.inner_text('#res')); g.close()
    # two phones by link: the friend must see the same ending
    br = subprocess.Popen(['node', 'relay.js', '9101'], cwd=common.HERE + '/..', stdout=subprocess.PIPE); br.stdout.readline()
    I = "window.LINKTEST={relays:['ws://127.0.0.1:9101'],ice:[],nortc:true}"
    try:
        A = phone(b, U, er, init=I); A.wait_for_timeout(1200); A.tap('#tog'); A.wait_for_timeout(500); A.tap('#nlink'); A.wait_for_timeout(1500)
        B = phone(b, A.evaluate("LINK.url()"), er, init=I); B.wait_for_selector('#net.on', timeout=15000); B.tap('#nopen'); B.wait_for_function("X.G.cl&&X.G.state==='play'", timeout=12000)
        calm = "X.G.P.forEach(p=>{p.inv=99});"
        A.evaluate(calm + "X.G.ready=0;X.G.score=[4,6];X.G.time=60.6"); A.wait_for_timeout(1300); print('host', A.evaluate("SY()"), 'friend', B.evaluate("SY()"))
        A.evaluate(calm + "X.G.score=[6,6];X.G.time=4.5"); A.wait_for_timeout(1000); print('friend counts', B.evaluate("[!!LS().tick,X.G.time]")); A.wait_for_timeout(4500)
        print('level at 0:00, host', A.evaluate("[X.G.state,X.G.time]"), 'friend', B.evaluate("[X.G.state,X.G.time,X.G.score.join('-')]")); B.screenshot(path=OUT + '/end-friend.png')
        A.evaluate("X.G.P.forEach(p=>p.inv=0);X.G.score[1]++")
        for n, q in (('host', A), ('friend', B)): q.wait_for_selector('#end.on', timeout=9000); print(n, q.inner_text('#res'), q.evaluate("X.G.score.join('-')"))
    finally: br.kill()
    print('errors', er)
S = Image.new('RGB', (844 * 2, 390 * 5))
for i, f in enumerate(F): S.paste(Image.open(f).convert('RGB').resize((844, 390 if i < 5 else 475)).crop((0, 0, 844, 390)), ((i // 5) * 844, (i % 5) * 390))
S.save(OUT + '/end0.jpg', quality=88); print(OUT + '/end0.jpg')
