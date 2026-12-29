// who is strong where: equal bots, wins counted only when the other team does not have the same merc. node arenabalance.js seconds arena [rules file] [mode]
const fs = require('fs'), path = require('path');
const X = new Function(fs.readFileSync(process.argv[4] && process.argv[4] !== '-' ? process.argv[4] : path.join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,KIT}')(), { G, start, tick, CLS, KIT } = X, S = +process.argv[2] || 60, M = +process.argv[3] || 0;
const a = CLS.map(() => [0, 0, 0, 0]); let n = 0, over = 0; const t0 = Date.now();
while (Date.now() - t0 < S * 1000) {
  start((Math.random() * 6) | 0, 1, false, KIT.map((k) => k.map((o) => (Math.random() * o.length) | 0)), process.argv[5] || 'tdm', [], M); G.ready = 0; G.me.bot = true; G.P.forEach((p) => (p.sk = 0.5)); const g0 = G.t;
  while (G.state === 'play' && G.t - g0 < 420) { tick(1 / 60); G.ev.length = 0; } over += G.state === 'play'; n++; const v = G.score[0] > G.score[1] ? 0 : 1;
  for (const p of G.P) { const q = a[p.cls]; q[2] += p.k; q[3] += p.d; if (!G.P.some((o) => o.team !== p.team && o.cls === p.cls)) { q[0]++; q[1] += p.team === v; } }
}
console.log(['plant', 'toxic', 'panelki'][M].padEnd(8), String(n).padStart(3), 'matches', over ? over + ' NEVER ENDED' : '', a.map((q, i) => `${CLS[i].name} ${Math.round((q[1] / q[0]) * 100)}% (${(q[2] / q[3]).toFixed(2)})`).join('  '), ` +-${Math.round(50 / Math.sqrt(a[0][0]) )}`);
