"""Photographs the menu and every ability, sentry and orb power. Contact sheets: look0.jpg ... in the shots folder."""
from common import game, phone, OUT
from PIL import Image
F = []; er = []
SET="""([c,l,d,fire])=>{const G=X.G;G.ready=0;G.time=200;G.B=[];G.F=[];for(const p of G.P){p.bot=false;p.hum=true;p.inv=0;p.dead=(p===G.me||p.i===0)?0:99;p.stun=p.slow=p.poi=p.chg=0;p.pull=null}const m=G.me,e=G.P[3];m.next=m.cls=c;m.load[c]=l;m.max=m.hp=X.CLS[c].hp;e.max=e.hp=X.CLS[e.cls].hp;Object.assign(m,{x:470,y:695,vx:0,vy:0,g:true,face:1,cd:0,wcd:0,ch:0,gh:0,haste:0,iron:0});Object.assign(e,{x:470+d,y:695,vx:0,vy:0,g:true,face:-1});X.cam.x=560;X.cam.y=640}"""
with game() as (b, U):
    g = phone(b, U, er)
    g.screenshot(path=OUT+'/menu.png');g.tap('#play');g.wait_for_timeout(900);g.screenshot(path=OUT+'/versus.png')
    n=0
    def cap(ms):
        global n
        g.wait_for_timeout(ms);f=f'{OUT}/ability{n}.png';g.screenshot(path=f);F.append(f);n+=1
    for c,j,d,ms in [(0,0,150,300),(0,1,120,700),(0,2,90,600),(0,3,80,300),(1,0,220,330),(1,1,150,900),(1,2,15,1500),(1,3,200,500),(3,0,150,400),(3,1,330,900),(3,2,230,200),(3,3,150,900)]:
        g.evaluate(SET,[c,[0,j,0,0],d,0]);g.evaluate("X.G.me.in.abil=true;X.G.me.in.abilRel=0");cap(ms)
    for j in range(5):
        g.evaluate(SET,[0,[0,0,j,0],150,0]);g.evaluate("(()=>{const q=X.SPOT.find(q=>q.x<900&&Math.abs(q.r.y-575)<130)||X.SPOT[0],m=X.G.me;X.G.S.length=0;X.SPOT.forEach(q=>q.s=null);m.x=q.x;m.y=q.r.y;m.scd=0;m.g=true;X.plant(m);m.x-=60;X.cam.x=q.x;X.cam.y=q.r.y-60})()");
        if j==3:g.evaluate("X.G.S[0]&&(X.G.S[0].t=4.8)")
        cap(700)
    for j in range(3):
        g.evaluate(SET,[0,[0,0,0,j],90,0]);g.evaluate("X.G.me.orb=X.need(X.G.me);X.G.me.in.pow=true");cap(600)
print('errors', er[:5]); ims = [Image.open(f).convert('RGB').resize((633, 292)) for f in F]
for k in range(0, len(ims), 9):
    S = Image.new('RGB', (633 * 3, 292 * 3))
    for i, im in enumerate(ims[k:k + 9]): S.paste(im, ((i % 3) * 633, (i // 3) * 292))
    S.save(f'{OUT}/look{k // 9}.jpg', quality=85); print(f'{OUT}/look{k // 9}.jpg')
