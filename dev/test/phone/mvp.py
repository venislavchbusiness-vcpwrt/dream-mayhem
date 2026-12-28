"""The MVP on the result screen: also when you lose, counted next to the wins, the same one on two phones. python3 mvp.py"""
import subprocess
import common
from common import game, phone, OUT
er = []; bad = 0
def ok(n, v, want):
    global bad
    good = v == want; bad += not good; print('ok ' if good else 'BAD', n, v if good else f'{v} wanted {want}')
END = "([s,k])=>{const G=X.G;G.ready=0;G.time=99;G.P.forEach((p,i)=>{p.bot=false;p.inv=99;[p.k,p.a,p.d]=k[i];p.pt=p.k*60+p.a*20-p.d*50;p.did={deal:p.k,save:i?0:3,mend:0,hill:0}});G.score=s;G.time=.01}"
SEE = "()=>[document.querySelector('#res').textContent,document.querySelector('#mvp').className==='me',document.querySelector('#tally').textContent,[...document.querySelectorAll('#rows .mvp')].map(d=>d.firstChild.textContent).join()]"
LO = [[9, 2, 3], [1, 1, 5], [1, 0, 6], [5, 2, 3], [4, 2, 4], [4, 1, 4]]; HI = [[2, 2, 5], [3, 1, 2], [9, 0, 1], [1, 2, 6], [1, 2, 5], [1, 1, 5]]
with game() as (b, U):
    for w, h in ((844, 390), (568, 320)):
        g = phone(b, U, er, w, h); g.evaluate("localStorage.removeItem('idm_r')"); g.tap('#c3'); g.tap('#play'); g.wait_for_timeout(500)
        for n, s, k, want in (('lost, still MVP', [11, 13], LO, ['Defeat', True, 'Panela: 0 wins, 1 loss, 1 MVP', 'You']), ('won, a teammate is MVP', [14, 3], HI, ['Victory', False, 'Panela: 1 win, 1 loss, 1 MVP', None]), ('won and MVP', [15, 4], LO, ['Victory', True, 'Panela: 2 wins, 1 loss, 2 MVPs', 'You'])):
            g.evaluate(END, [s, k]); g.wait_for_selector('#end.on', timeout=9000); g.wait_for_timeout(400); v = g.evaluate(SEE)
            if want[3] is None: ok(n + ', not you', v[3] not in ('', 'You'), True); want[3] = v[3]
            ok(n, v, want); g.screenshot(path=f'{OUT}/mvp-{w}-{n[:4]}{int(v[1])}.png')
            o = g.evaluate("()=>{const e=document.querySelector('#end'),r=[...e.querySelectorAll('h2,p:not([hidden]),#rows,button')].map(q=>q.getBoundingClientRect());return [Math.min(...r.map(q=>Math.min(q.top,q.left)))>=-1,Math.max(...r.map(q=>q.bottom))<=innerHeight+1]}"); ok(f'fits {w}', o, [True, True])
            g.tap('#again'); g.wait_for_timeout(600)
        g.close()
    br = subprocess.Popen(['node', 'relay.js', '9101'], cwd=common.HERE + '/..', stdout=subprocess.PIPE); br.stdout.readline()
    I = "window.LINKTEST={relays:['ws://127.0.0.1:9101'],ice:[],nortc:true}"
    try:
        A = phone(b, U, er, init=I); A.wait_for_timeout(1200); A.tap('#tog'); A.wait_for_timeout(500); A.tap('#nlink'); A.wait_for_timeout(1500)
        B = phone(b, A.evaluate("LINK.url()"), er, init=I); B.wait_for_selector('#net.on', timeout=15000); B.tap('#nopen'); B.wait_for_function("X.G.cl&&X.G.state==='play'", timeout=12000); B.wait_for_timeout(600)
        i = B.evaluate("X.G.P.indexOf(X.G.me)"); K = [[1, 1, 4]] * 6; K = [list(q) for q in K]; K[i] = [8, 3, 2]
        A.evaluate("([s,k])=>{const G=X.G;G.ready=0;G.P.forEach((p,i)=>{p.inv=99;[p.k,p.a,p.d]=k[i];p.pt=p.k*60+p.a*20-p.d*50;p.did={deal:p.k,save:0,mend:0,hill:0}});G.score=s;G.time=1.2}", [[4, 9], K])
        for q in (A, B): q.wait_for_selector('#end.on', timeout=12000)
        a, c = A.evaluate(SEE), B.evaluate(SEE); print('host  ', a); print('friend', c)
        ok('friend is MVP on his phone', c[1], True); ok('and the host sees somebody else is', a[1], False); W = "document.querySelector('#mvp').textContent"; print(A.evaluate(W), '|', B.evaluate(W)); ok('points and reasons travel', [A.evaluate(f'X.G.P.map(p=>Math.round(p.pt))'), A.evaluate(W).split(': ')[1]], [B.evaluate(f'X.G.P.map(p=>Math.round(p.pt))'), B.evaluate(W).split(': ')[1]]); ok('same player', A.evaluate("X.G.P.findIndex(p=>p.k===8)"), i)
        A.screenshot(path=OUT + '/mvp-host.png')
    finally: br.kill()
print('problems', bad, 'errors', er)
