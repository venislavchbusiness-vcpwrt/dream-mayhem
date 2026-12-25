/* why each merc wins or loses. node why.js seconds skill [seed file] */
const fs = require('fs');
let src = fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8');
const X = new Function(src + ';return{G,start,tick,CLS,KIT,cy}')();
const { G, start, tick, CLS, KIT } = X;
const z = () => ({
  g: 0,
  w: 0,
  k: 0,
  d: 0,
  dmg: 0,
  taken: 0,
  alive: 0,
  fire: 0,
  los: 0,
  dist: 0,
  nd: 0,
  shots: 0,
  hits: 0,
  far: 0,
  heal: 0,
  abil: 0,
  sen: 0,
  pow: 0,
  killd: 0,
  hpS: 0,
});
const S = CLS.map(z),
  Kp = CLS.map((_, c) => KIT[c].map((k) => k.map(() => [0, 0, 0, 0]))),
  by = {};
let T = 0,
  N = 0;
const t0 = Date.now(),
  sk = +process.argv[3] || 0.5;
while (Date.now() - t0 < +process.argv[2] * 1000) {
  start(0, 1, true, null, 'tdm');
  G.P.forEach((p) => (p.sk = sk));
  G.state = 'play';
  G.ready = 0;
  N++;
  let n = 0;
  while (G.state === 'play') {
    tick(1 / 60);
    T += 1 / 60;
    n++;
    for (const e of G.ev) {
      if (e.k === 'dmg' && !e.v.sen && e.src) {
        S[e.src.cls].dmg += e.n;
        S[e.v.cls].taken += e.n;
        if (e.big && ['bow', 'rifle', 'shot'].includes(CLS[e.src.cls].t)) S[e.src.cls].hits++;
      }
      if (e.k === 'die' && e.src) {
        const a = S[e.src.cls];
        a.killd += Math.hypot(e.src.x - e.v.x, e.src.y - e.v.y);
      }
      if ((e.k === 'bow' || e.k === 'crack' || (e.k === 'shot' && !e.b)) && e.p) S[e.p.cls].shots++;
      if (e.k === 'plant') S[e.o.own.cls].sen++;
      if (e.k === 'power') S[e.p.cls].pow++;
    }
    G.ev.length = 0;
    if (n % 6 === 0)
      for (const p of G.P) {
        if (p.dead) continue;
        const s = S[p.cls];
        s.alive++;
        s.hpS += p.hp / p.max;
        if (p.in.fire || p.ch > 0) s.fire++;
        const a = p.ai;
        if (a.los) {
          s.los++;
          s.dist += a.dist;
          s.nd++;
          if (a.dist > CLS[p.cls].range) s.far++;
        }
      }
  }
  const w = G.score[0] === G.score[1] ? -1 : +(G.score[1] > G.score[0]);
  for (const p of G.P) {
    const s = S[p.cls],
      W = w === p.team ? 1 : w < 0 ? 0.5 : 0;
    s.g++;
    s.w += W;
    s.k += p.k;
    s.d += p.d;
    s.abil += p.an || 0;
    p.load[p.cls].forEach((o, i) => {
      const q = Kp[p.cls][i][o];
      q[0]++;
      q[1] += W;
      q[2] += p.k;
      q[3] += p.d;
    });
  }
}
console.log('matches', N, 'avg length', (T / N).toFixed(0));
S.forEach((s, c) => {
  const al = s.alive / 10 / 60;
  console.log(
    CLS[c].name.padEnd(9),
    'win',
    (((s.w / s.g) * 100) | 0) + '%',
    'K/D',
    (s.k / s.d).toFixed(2),
    '| dmg/min',
    (s.dmg / al) | 0,
    'taken/min',
    (s.taken / al) | 0,
    'life',
    ((al * 60) / s.d).toFixed(0) + 's',
    '| sees enemy',
    (((s.los / s.alive) * 100) | 0) + '%',
    'shooting',
    (((s.fire / s.alive) * 100) | 0) + '%',
    'avg dist',
    (s.dist / s.nd) | 0,
    'too far',
    (((s.far / s.nd) * 100) | 0) + '%',
    'kill dist',
    (s.killd / s.k) | 0,
    s.shots ? '| hits ' + (((s.hits / s.shots) * 100) | 0) + '%' : '',
    '| abil/min',
    (s.abil / al).toFixed(1),
    'sentry/min',
    (s.sen / al).toFixed(2),
    'power/min',
    (s.pow / al).toFixed(2),
  );
});
const SL = ['perk', 'ability', 'sentry', 'power'];
for (let i = 0; i < 4; i++) {
  console.log('--', SL[i]);
  for (let c = 0; c < 6; c++)
    console.log(
      '  ' + CLS[c].name.padEnd(9),
      KIT[c][i]
        .map((o, j) => {
          const q = Kp[c][i][j];
          return o[0] + ' ' + (((q[1] / q[0]) * 100) | 0) + '%/' + (q[2] / q[3]).toFixed(2);
        })
        .join('  '),
    );
}
