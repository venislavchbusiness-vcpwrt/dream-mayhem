"""Presses everything at random for 45 seconds, turns the phone, and looks for text that spills over."""
import random, time
from common import game, phone, OUT
random.seed(4); er = []
with game() as (b, U):
    g = phone(b, U, er)
    D="(q)=>{const cv=document.getElementById('cv');for(const[t,i,x,y]of q)cv.dispatchEvent(new PointerEvent(t,{pointerId:i,pointerType:'touch',clientX:x,clientY:y,bubbles:true}))}"
    t0=time.time();rounds=0;sizes=[(844,390),(390,844),(667,375),(932,430),(360,640),(1180,820)]
    while time.time()-t0<45:
        g.evaluate("(r)=>{const B=[...document.querySelectorAll('.scr.on button:not([hidden])')].filter(b=>!['play','again','back','tog','snd'].includes(b.id));for(let i=0;i<8;i++)B[Math.random()*B.length|0]?.click();document.querySelector('.scr.on #play,.scr.on #again')?.click()}",0)
        if g.evaluate("X.scr()"):g.evaluate("document.getElementById('nback')?.click();document.getElementById('play').click()")
        for k in range(10):
            w,hh=g.viewport_size['width'],g.viewport_size['height'];g.evaluate(D,[[random.choice(['pointerdown','pointermove','pointerup','pointercancel']),random.randint(1,4),random.random()*w,random.random()*hh] for _ in range(60)]);g.wait_for_timeout(120)
        g.evaluate("()=>{if(Math.random()<.5&&X.G.me){X.G.me.hp=1;X.G.me.inv=0}}")
        g.set_viewport_size(dict(zip(('width','height'),random.choice(sizes))));g.wait_for_timeout(350)
        g.evaluate("X.scr()==='pause'&&document.getElementById('stay').click()");g.evaluate("X.scr()==='menu'&&document.getElementById('play').click()")
        bad=g.evaluate("()=>{const r=[];if(X.G.P.some(p=>!Number.isFinite(p.x+p.y+p.hp+p.ang)))r.push('nan');const s=document.getElementById('stage').getBoundingClientRect();if(Math.abs(s.width-innerWidth)>2||Math.abs(s.height-innerHeight)>2)r.push('size '+[s.width,s.height,innerWidth,innerHeight]);return r}")
        if bad:er.append(str(bad))
        g.evaluate("X.G.time=.01;X.G.score=[3,2];X.G.ready=0");g.wait_for_selector('#end.on',timeout=15000);rounds+=1
        if rounds%4==0:g.evaluate("document.getElementById('back').click()");g.wait_for_timeout(200)
    print('rounds',rounds,'leftovers',g.evaluate("X.n()"),'errors',er[:6])
    g.set_viewport_size({'width':667,'height':375});g.evaluate("document.getElementById('back').click()");g.wait_for_timeout(500);g.screenshot(path=OUT+'/small.jpg',type='jpeg')
    # does any menu text spill on small phones?
    for w,hh in((568,320),(667,375),(740,360),(932,430)):
        g.set_viewport_size({'width':w,'height':hh});g.wait_for_timeout(400);print(w,hh,'spill',g.evaluate("()=>{const o=[];for(let m=0;m<6;m++){document.getElementById('c'+m).click();const R=document.getElementById('stage').getBoundingClientRect();for(const e of document.querySelectorAll('#menu *')){const r=e.getBoundingClientRect();if(r.width&&(r.bottom>R.bottom+1||r.right>R.right+1||r.top<R.top-1))o.push((e.id||e.className||e.tagName)+' '+Math.round(r.bottom-R.bottom))}}return[...new Set(o)].slice(0,6)}"))
