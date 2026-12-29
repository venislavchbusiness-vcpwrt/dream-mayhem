"""How far you see in Panelki: from the street, from the nest, and while a sniper aims. python3 view.py"""
import common; common.PEEP += "Object.assign(window.X,{MAPS,Z:()=>[VW,VH,ZM]});"
from common import game, phone, OUT
er = []
PUT = """([me,L])=>{const G=X.G;G.ready=0;G.time=200;[me,...L].forEach((q,i)=>{const p=G.P[i];p.bot=false;p.inv=0;p.dead=0;p.cls=p.next=q[0];p.max=p.hp=X.CLS[q[0]].hp;Object.assign(p,{x:q[1],y:q[2],vx:0,vy:0,g:true,face:q[1]>1800?-1:1})})}"""
bad = 0
with game() as (b, U):
    for w, h in ((844, 390), (568, 320)):
        g = phone(b, U, er, w, h, 2); g.tap('#ar'); g.wait_for_selector('#maps.on'); g.wait_for_timeout(300); g.tap('.mc[data-i="2"]'); g.wait_for_selector('#menu.on'); g.tap('#play'); g.wait_for_timeout(5500)
        foes = [[1, 930, 440], [2, 1060, 815], [2, 1880, 575], [0, 1960, 815], [5, 2310, 400]]; cdp = g.context.new_cdp_session(g); U_ = max(.72, min(1.5, min(h / 390, w / 740))); ax, ay = w - 178 * U_, h - 66 * U_
        for n, me, drag in (('street', [5, 1520, 815], None), ('nest', [5, 1330, 400], None), ('scope', [5, 1330, 400], (60, 14))):
            g.evaluate(PUT, [me, foes]); g.wait_for_timeout(1500)
            wide = g.evaluate('[...X.Z(),X.cam.x]')
            if drag:
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': ax, 'y': ay}]})
                for k in range(1, 6): cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': ax + drag[0] * k / 5, 'y': ay + drag[1] * k / 5}]}); g.wait_for_timeout(30)
                g.wait_for_timeout(2300)
            g.screenshot(path=f'{OUT}/view-{n}{w}.png'); v = g.evaluate('[...X.Z(),X.cam.x,X.G.me.x]'); see = v[3] + v[0] / 2 - v[4]; print(w, n, f'the picture is {v[0]:.0f} px wide, you see {see:.0f} px ahead')
            if drag: bad += see < 700 or abs(v[0] - wide[0]) > 2 or abs(v[3] - wide[3]) > 6 or v[4] < v[3] - v[0] / 2 + 60; cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
print('problems', bad, 'errors', er)
