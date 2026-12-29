// where do bots get stuck: 5 s or more inside 70 px without shooting or being shot at. node stuck.js seconds arena [rules file]
const fs = require('fs'), path = require('path');
const X = new Function(fs.readFileSync(process.argv[4] || path.join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,KIT,SURF,under}')(), { G, start, tick, CLS, KIT, SURF, under } = X, S = +process.argv[2] || 20, M = +process.argv[3] || 0;
let n = 0, al = 0, bad = 0, epi = 0, longest = 0; const R = {}, t0 = Date.now(), nm = (i) => (SURF[i] ? (SURF[i].x1 | 0) + '@' + SURF[i].y : 'none');
while (Date.now() - t0 < S * 1000) {
  start((Math.random() * 6) | 0, 1, false, KIT.map((k) => k.map((o) => (Math.random() * o.length) | 0)), process.argv[5] || 'tdm', [], M); G.ready = 0; G.me.bot = true; G.P.forEach((p) => (p.sk = 0.5)); const st = new Map(), g0 = G.t; n++;
  while (G.state === 'play' && G.t - g0 < 420) {
    tick(1 / 60); G.ev.length = 0;
    for (const p of G.P) {
      if (p.dead) { st.delete(p); continue; } al += 1 / 60;
      let o = st.get(p); const busy = p.in.fire || p.was || p.shotT > 0 || p.hurt < 1 || (p.hp < p.max * 0.62 && p.ai.hide === 1);
      if (!o || Math.abs(p.x - o.x) > 70 || Math.abs(p.y - o.y) > 170 || busy) { st.set(p, { x: p.x, y: p.y, t: G.t, c: 0 }); continue; }
      const d = G.t - o.t; if (d > 5) { bad += 1 / 60; if (d > 11 && !o.z) { o.z = 1; const a = p.ai; console.log('    long:', CLS[p.cls].name, p.x | 0, p.y | 0, 'hide', a.hide, 'br', (+a.br).toFixed(1), 'mx', p.in.mx, 'path', a.path.map(nm).join('>'), 'goal', nm(a.goal), 'gx', a.gx | 0, 'det', !!a.det, 'q', a.q ? (a.q.x | 0) + ',' + (a.q.y | 0) : '-'); } longest = Math.max(longest, d); if (!o.c) { o.c = 1; epi++; const a = p.ai, k = `${nm(under(p))} x${(p.x / 20 | 0) * 20} -> ${nm(a.path[0])} (goal ${nm(a.goal)})${a.los ? ' sees' : ''}${a.heal ? ' errand' : ''}${a.br > 0 ? ' pause' : ''}${a.q ? '' : ' nobody'}${p.in.mx ? ' walking' : ''}${p.g ? '' : ' air'}`; R[k] = (R[k] || 0) + 1; } }
    }
  }
}
console.log(['plant', 'toxic', 'panelki'][M], n, 'matches: stuck', ((bad / al) * 100).toFixed(2) + '% of the time,', (epi / n).toFixed(1), 'a match, longest', longest.toFixed(0) + ' s'); if (!process.env.Q) console.log(Object.entries(R).sort((a, b) => b[1] - a[1]).slice(0, 14).map((q) => '  ' + q[1] + 'x ' + q[0]).join('\n'));
