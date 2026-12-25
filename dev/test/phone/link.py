"""Two phones meet by a link. python3 link.py [rtc|relay|one] [away]
rtc: straight from phone to phone. relay: only through the backup relays. one: only one relay alive. away: with app switching.
Uses a small local relay: run "npm install" in dev/test once."""
import subprocess, sys, time
from common import game, phone as open_phone, OUT, HERE
MODE = sys.argv[1] if len(sys.argv) > 1 else 'rtc'; AWAY = 'away' in sys.argv
I="()=>({cl:!!X.G.cl,role:X.NET.role,st:X.G.state,s:X.G.score.join('-'),t:Math.round(X.G.time),me:X.G.P.indexOf(X.G.me),P:X.G.P.map(p=>p.name+(p.net?'*':'')+(p.bot?'b':'')).join(),direct:LINK.direct,relays:LINK.relays,kB:Math.round(LINK.bytes/1000)})"
er = []
def kill(p): p.kill(); p.wait()
br = subprocess.Popen(['node', 'relay.js'] + (['9102'] if MODE == 'one' else ['9101', '9102']), cwd=HERE + '/..', stdout=subprocess.PIPE); br.stdout.readline()
INIT = "window.LINKTEST={relays:['ws://127.0.0.1:9101','ws://127.0.0.1:9102'],ice:[],nortc:%s}" % ('false' if MODE == 'rtc' else 'true')
try:
  with game() as (b, U):
    def phone(n, url): return open_phone(b, url, er, *((440, 840) if n == 'A' else (844, 390)), init=INIT)
    A=phone('A',U);A.wait_for_timeout(1200);A.tap('#tog');A.wait_for_timeout(500);A.screenshot(path=OUT+'/link0.png')
    A.evaluate("(()=>{const e=document.querySelector('#nick');e.value='Veni';e.dispatchEvent(new Event('change'))})()")
    A.tap('#nlink');A.wait_for_timeout(1500);A.screenshot(path=OUT+'/link1.png');url=A.evaluate("LINK.url()");print('link',url,'| Veni sees:',A.inner_text('#nwait'),'|',A.inner_text('#nmsg'))
    if not AWAY:
      t=time.time();B=phone('B',url);B.wait_for_selector('#net.on',timeout=15000);print('friend is greeted after',round(time.time()-t,1),'s:',B.inner_text('#nb'));B.screenshot(path=OUT+'/link2.png')
      B.tap('#nopen');t=time.time();B.wait_for_timeout(5000)
      if not B.evaluate("X.G.cl"):
          for n,q in(('A',A),('B',B)):print(n,q.evaluate("[X.NET.role,X.NET.code,X.NET.auto,JSON.stringify(X.TEAM),X.G.state,document.querySelector('#nmsg').textContent,document.querySelector('#nwait').textContent,LINK.direct,LINK.relays,LINK.sent,document.hidden]"))
          print(er)
      B.wait_for_function("X.G.cl&&X.G.state==='play'",timeout=3000);print('in the match after',round(time.time()-t,1),'s');B.wait_for_timeout(3500);A.evaluate("X.G.ready=0");print('A',A.evaluate(I));print('B',B.evaluate(I))
      A.evaluate("X.G.me.bot=true;X.G.P.forEach(p=>p.inv=0)");B.evaluate("X.G.me.bot=true")
      B.evaluate("window.GAP=[];window.L_=0;setInterval(()=>{const n=X.NET.rx;if(n!==L_){if(L_)GAP.push(n-L_);L_=n}},4)");A.wait_for_timeout(9000);print('snapshots ms median/95%',B.evaluate("(()=>{const g=GAP.sort((a,b)=>a-b);return [g.length/9|0,g[g.length>>1]|0,g[g.length*.95|0]|0]})()"),'positions apart',end=' ')
      pa=A.evaluate("X.G.P.map(p=>[p.x,p.y,p.dead?1:0])");pb=B.evaluate("X.G.P.map(p=>[p.x,p.y,p.dead?1:0])");print([round(((u[0]-v[0])**2+(u[1]-v[1])**2)**.5) if not(u[2] or v[2]) else 'dead' for u,v in zip(pa,pb)]);A.screenshot(path=OUT+'/link3.png');print('A',A.evaluate(I));print('B',B.evaluate(I),flush=True)
      A.close();t=time.time();B.wait_for_function("!X.G.cl",timeout=20000);print('host closed, match goes on after',round(time.time()-t,1),'s',B.evaluate(I))
      A=phone('A',url);A.evaluate("(()=>{const e=document.querySelector('#nick');e.value='Veni';e.dispatchEvent(new Event('change'))})()");A.wait_for_function("LINK.up&&document.querySelector('#tog').textContent.startsWith('Join')||document.querySelector('#net.on')",timeout=15000);A.wait_for_timeout(800)
      if A.evaluate("document.querySelector('#net').classList.contains('on')"):A.tap('#nopen')
      else:A.tap('#tog')
      A.wait_for_function("X.G.cl",timeout=15000);A.wait_for_timeout(2000);print('back in',A.evaluate(I))
      if MODE!='one':
          kill(br);time.sleep(4);print('relays dead for 4 s: A',A.evaluate("[LINK.relays,LINK.direct,X.G.cl,X.NET.role]"),'B',B.evaluate("[LINK.relays,LINK.direct,X.NET.role]"));A.wait_for_timeout(4000);print('  after 8 s: A',A.evaluate(I),'B',B.evaluate(I))
    else:
      HIDE="(v)=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>v});document.dispatchEvent(new Event('visibilitychange'))}"
      A.evaluate(HIDE,True);A.wait_for_timeout(1000);B=phone('B',url);B.wait_for_timeout(6000);print('the host is in Viber; friend sees:',B.evaluate("document.querySelector('.scr.on').id+' / '+document.querySelector('#tog').textContent"));
      A.evaluate(HIDE,False);t=time.time();B.wait_for_function("document.querySelector('#net').classList.contains('on')&&document.querySelector('#nb').textContent.startsWith('Join')",timeout=20000);print('the host is back: friend greeted after',round(time.time()-t,1),'s',B.inner_text('#nhow'));B.tap('#nopen');B.wait_for_function("X.G.cl&&X.G.state==='play'",timeout=15000);B.wait_for_timeout(5000);print('A',A.evaluate(I));print('B',B.evaluate(I))
      # mid match the friend gets a call: 5 seconds away, then back
      B.evaluate(HIDE,True);B.wait_for_timeout(5000);print('friend away 5 s: ',A.evaluate(I));B.evaluate(HIDE,False);B.wait_for_timeout(5000);print('friend back A',A.evaluate(I));print('            B',B.evaluate(I),B.evaluate("document.querySelector('.scr.on')?.id"))
      B.evaluate(HIDE,True);B.wait_for_timeout(12000);B.evaluate(HIDE,False);B.wait_for_timeout(6000);print('away 12 s A',A.evaluate(I));print('          B',B.evaluate(I),B.evaluate("document.querySelector('.scr.on')?.id"))
      A.evaluate(HIDE,True);B.wait_for_timeout(14000);print('Veni away 14 s: B',B.evaluate(I));A.evaluate(HIDE,False);A.wait_for_timeout(7000);print('Veni back A',A.evaluate(I));print('          B',B.evaluate(I))
    print('errors', er)
finally:
  if br.poll() is None: kill(br)
