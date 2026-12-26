// do hurt bots give up? counts how often one stands still for over a second near you, and whether you could see him. In plain sight must stay under 15 %
const fs=require('fs');const X=new Function(fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8')+';return{G,start,tick,CLS,cy,blocked,SK}')();const {G,start,tick,CLS,cy,blocked}=X;
for(const diff of[0,1,2]){let N=0,ex={},hit=0,t0=Date.now(),lowT=0,fz=0;const add=k=>ex[k]=(ex[k]||0)+1;
 while(Date.now()-t0<12000){start(N%6,diff,false,null,'tdm');G.ready=0;G.me.bot=true;N++;const c=G.P.map(()=>({t:0}));let t=0;
  while(G.state==='play'&&t<260){tick(1/60);t+=1/60;G.P.forEach((p,i)=>{const s=c[i],q=p.ai.q;const low=!p.dead&&p.team===1&&p.hp<p.max*.45&&q&&!q.sen&&!q.dead&&Math.hypot(q.x-p.x,q.y-p.y)<420;
    const f=p.in.fire||p.was||p.ch>0||p.th>0,m=Math.abs(p.vx)>40||!p.g;
    if(low&&!f&&!m&&p.stun<=0){s.t+=1/60;const seen=!blocked(p.x,cy(p),q.x,cy(q));if(seen)s.v=(s.v||0)+1/60;if(p.hurt<.3)s.h=1;s.a=p.ai;s.hide=p.ai.hide===1;s.path=p.ai.path.length;s.heal=p.ai.heal;s.los=p.ai.los;s.see=p.ai.see}
    else{if(s.t>1){fz++;add((s.v||0)>.5?(s.h?'in plain sight, being hit':'in plain sight, not hit'):(s.h?'behind cover but being hit':'behind cover, safe')+(s.hide?' (hiding on purpose)':' (lost you, waiting)'))}c[i]={t:0}}})}}
 console.log(['Easy','Normal','Hard'][diff],N,'matches, freezes per match',(fz/N).toFixed(1),Object.fromEntries(Object.entries(ex).map(([k,v])=>[k,Math.round(v/fz*100)+'%'])))}
