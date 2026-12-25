// you on Normal with each merc: node me6.js seconds skill
const fs = require('fs');
const X = new Function(
  fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,KIT}',
)();
const { G, start, tick, CLS, KIT } = X;
const S = CLS.map(() => [0, 0, 0, 0, 0]);
const t0 = Date.now();
let g = 0;
while (Date.now() - t0 < +process.argv[2] * 1000) {
  const c = g++ % 6;
  start(
    c,
    +(process.argv[4] || 1),
    false,
    KIT.map((k) => k.map((o) => (Math.random() * o.length) | 0)),
    process.argv[5] || 'tdm',
  );
  G.ready = 0;
  const m = G.me;
  m.bot = true;
  m.sk = +process.argv[3];
  while (G.state === 'play') {
    tick(1 / 60);
    G.ev.length = 0;
  }
  const s = S[c];
  s[0]++;
  s[1] += m.k;
  s[2] += m.d;
  s[3] += G.score[0] > G.score[1];
  s[4] += m.a;
}
S.forEach((s, i) =>
  console.log(
    CLS[i].name.padEnd(9),
    'games',
    s[0],
    'kills',
    (s[1] / s[0]).toFixed(1),
    'deaths',
    (s[2] / s[0]).toFixed(1),
    'assists',
    (s[4] / s[0]).toFixed(1),
    'win',
    (((100 * s[3]) / s[0]) | 0) + '%',
  ),
);
