// does the MVP go to the one who played best? node mvp.js seconds [tdm|koth] [par]
// find: one hidden player is much better, how often is he the MVP (luck: 17 %). rate: everybody equal, each merc's chance to be MVP (fair: 17 %).
// par: prints what each merc makes on average, that goes into PAR in rules.js. holes: tricks that must not pay
const fs = require('fs');
const W = Object.assign({}, JSON.parse(process.env.PTS || '{}')), noPar = process.argv[4] === 'par';
const X = new Function(fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,KIT,PTS,PAR,hit,die}')();
const { G, start, tick, CLS, KIT, PTS, PAR } = X;
Object.assign(PTS, W);
const mode = process.argv[3] || 'tdm', rnd = (n) => (Math.random() * n) | 0;
if (noPar) for (const k in PAR) PAR[k].fill(0);
const old = (p) => p.k * 2 + p.a - p.d, top = (f) => G.P.reduce((a, b) => (f(b) > f(a) ? b : a));
let t1 = 0;
function play(star) {
  t1 = G.t;
  start(rnd(6), 1, false, KIT.map((k) => k.map((o) => rnd(o.length))), mode);
  G.ready = 0; G.me.bot = true;
  G.P.forEach((p, i) => { p.cls = p.next = rnd(6); p.max = p.hp = CLS[p.cls].hp; p.sk = star < 0 ? 0.5 : i === star ? 0.85 : 0.4; });
  while (G.state === 'play') { tick(1 / 60); G.ev.length = 0; }
}
const T = +process.argv[2] * 500, F = [0, 0], M = CLS.map(() => [0, 0, 0, 0]); let n = 0, m = 0, lose = 0, len = 0, t0 = Date.now();
while (!noPar && Date.now() - t0 < T) { const s = rnd(6); play(s); n++; F[0] += top(old) === G.P[s]; F[1] += top((p) => p.pt) === G.P[s]; }
t0 = Date.now();
while (Date.now() - t0 < T * (noPar ? 2 : 1)) { play(-1); m++; len += G.t - t1; const a = top(old), b = top((p) => p.pt); M[a.cls][0]++; M[b.cls][1]++; for (const p of G.P) { M[p.cls][2]++; M[p.cls][3] += p.pt; } lose += G.score[b.team] < G.score[1 - b.team]; }
if (noPar) { const a = M.map((q) => q[3] / q[2]), c = a.reduce((x, y) => x + y) / 6; console.log(mode, 'matches', m, 'par', JSON.stringify(a.map((x) => Math.round(x - Math.min(...a)))), 'average points', Math.round(c), 'match', Math.round(len / m), 's'); }
else console.log(mode, `find old ${Math.round(F[0] / n * 100)}% new ${Math.round(F[1] / n * 100)}% (${n}) | rate old ${M.map((q) => Math.round(q[0] / q[2] * 100))} new ${M.map((q) => Math.round(q[1] / q[2] * 100))} (${m}) | MVP on the losing side ${Math.round(lose / m * 100)}%`);
