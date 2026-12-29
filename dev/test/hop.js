// do the bots look dumb: hopping on one spot, standing around, staying in a sniper's sight. node hop.js seconds arena [rules file]
const fs = require('fs'), path = require('path');
const X = new Function(fs.readFileSync(process.argv[4] || path.join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,KIT}')(), { G, start, tick, CLS, KIT } = X, S = +process.argv[2] || 30, M = +process.argv[3] || 0;
let n = 0, al = 0, hop = 0, longest = 0, epi = 0, still = 0; const t0 = Date.now();
while (Date.now() - t0 < S * 1000) {
  start(n % 6, 1, false, KIT.map((k) => k.map((o) => (Math.random() * o.length) | 0)), 'tdm', [], M); G.ready = 0; G.me.bot = true; G.P.forEach((p) => (p.sk = 0.5)); const st = new Map(), g0 = G.t;
  while (G.state === 'play' && G.t - g0 < 420) {
    tick(1 / 60); G.ev.length = 0;
    for (const p of G.P) {
      if (p.dead) { st.delete(p); continue; }
      let o = st.get(p); if (!o || Math.abs(p.x - o.x) > 60) st.set(p, (o = { x: p.x, t: G.t, j: 0, g: p.g, c: 0 }));
      if (o.g && !p.g && p.vy < -200) o.j++; if (!p.g && !o.g && p.vy < (o.v ?? 0) - 100) o.j++; o.v = p.vy; o.g = p.g; al += 1 / 60;
      const d = G.t - o.t; if (d > 3 && o.j >= 3) { hop += 1 / 60; if (!o.c) { o.c = 1; epi++; } longest = Math.max(longest, d); } else if (d > 5) still += 1 / 60;
    }
  }
  n++;
}
console.log(['plant', 'toxic', 'panelki'][M], n, 'matches: hops on one spot', ((hop / al) * 100).toFixed(1) + '% of the time,', (epi / n).toFixed(1), 'times a match, longest', longest.toFixed(0) + ' s, stays in one place', ((still / al) * 100).toFixed(1) + '%');
