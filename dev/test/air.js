// how much of the time are they in the air, and how. node air.js seconds arena [rules file]
const fs = require('fs'), path = require('path');
const X = new Function(fs.readFileSync(process.argv[4] || path.join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,KIT}')(), { G, start, tick, KIT } = X, S = +process.argv[2] || 20, M = +process.argv[3] || 0;
let al = 0, air = 0, dbl = 0, j = 0, j2 = 0, up = 0, n = 0, lens = []; const t0 = Date.now();
while (Date.now() - t0 < S * 1000) {
  start(n % 6, 1, false, KIT.map((k) => k.map((o) => (Math.random() * o.length) | 0)), 'tdm', [], M); G.ready = 0; G.me.bot = true; G.P.forEach((p) => (p.sk = 0.5)); const st = new Map(), g0 = G.t; n++;
  while (G.state === 'play' && G.t - g0 < 420) { tick(1 / 60); G.ev.length = 0; for (const p of G.P) { if (p.dead) { st.delete(p); continue; } const o = st.get(p) || { v: 0, a: 0, g: true }; st.set(p, o); al++; if (!p.g) { air++; o.a++; if (p.fj === 2) dbl++; } else { if (o.a > 3) lens.push(o.a / 60); o.a = 0; } if (p.vy < o.v - 100 && p.vy < -300) { j++; if (!o.g) j2++; } o.v = p.vy; o.g = p.g; } }
}
lens.sort((a, b) => a - b); console.log(['plant', 'toxic', 'panelki'][M], `in the air ${((air / al) * 100).toFixed(0)}% of the time, after a second jump ${((dbl / al) * 100).toFixed(0)}%, jumps a minute ${(j / al * 3600).toFixed(0)}, second jumps ${(j2 / al * 3600).toFixed(0)}, one flight ${lens[lens.length >> 1].toFixed(2)} s, longest tenth ${lens[(lens.length * .9) | 0].toFixed(2)} s`);
