// can a player get through: he holds an arrow and jumps when something stops him, from one side to the other, in every arena. Solid things may never leave a gap that is too low
const fs = require('fs'), path = require('path');
const X = new Function(fs.readFileSync(process.argv[2] || path.join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,SOLID,MAPS,SURF,W}')(), { G, start, tick, CLS, SOLID, MAPS, SURF, W } = X; let bad = 0;
for (let m = 0; m < MAPS.length; m++) {
  start(0, 1, false, null, 'tdm', [], m);
  for (const a of SOLID) for (const b of SOLID) { const gap = a.y - (b.y + b.h), over = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x); if (a !== b && gap > 0 && gap < 82 && over > -34 && a.y < 1080 && !SURF.some((s) => !s.s && s.y > b.y && s.y < a.y && s.x1 < b.x + b.w && s.x2 > b.x)) { bad++; console.log('BAD', MAPS[m].name, 'gap of', gap, 'between', a.x, a.y, 'and', b.x, b.y); } }
  if (MAPS[m].pool.length || MAPS[m].fan) continue;
  for (const c of [0, 1, 2]) for (const d of [1, -1]) {
    start(c, 1, false, null, 'tdm', [], m); G.ready = 0; G.P.forEach((p, i) => { p.bot = false; if (i) p.dead = 999; }); const p = G.me; Object.assign(p, { x: d > 0 ? 800 : W - 800, y: 815, inv: 99 }); let t = 0, lx = p.x, lt = 0;
    while (t < 60 && (d > 0 ? p.x < W - 800 : p.x > 800)) { for (let i = 1; i < 6; i++) G.P[i].dead = 999; p.in.mx = d; if (Math.abs(p.x - lx) > 4) { lx = p.x; lt = t; } if (t - lt > 0.05 && p.g) p.in.jump = true; tick(1 / 60); G.ev.length = 0; t += 1 / 60; }
    if (t > 25) bad++; console.log(t > 25 ? 'BAD' : 'ok ', MAPS[m].name, CLS[c].name, d > 0 ? 'to the right' : 'to the left', t.toFixed(1) + ' s');
  }
}
console.log('problems', bad);
