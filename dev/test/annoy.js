// where the player gets annoyed: deaths right after spawning, hits from off screen, crowding, retreats that fail
const fs = require('fs');
const X = new Function(
  fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') +
    ';return{G,start,tick,CLS,cy,hill:typeof hill!=="undefined"?hill:null,CX}',
)();
const { G, start, tick, CLS, cy } = X;
for (const mode of ['tdm', 'koth']) {
  let D = 0,
    sp = 0,
    off = 0,
    hits = 0,
    offd = 0,
    pile = 0,
    fr = 0,
    T = 0,
    N = 0,
    ret = 0,
    retOk = 0,
    ttk = [],
    two = 0,
    draws = 0,
    lead = 0,
    streakMax = 0,
    close = 0;
  const t0 = Date.now();
  while (Date.now() - t0 < +process.argv[2] * 1000) {
    start(N % 6, 1, false, null, mode);
    G.ready = 0;
    G.me.bot = true;
    N++;
    const st = G.P.map(() => ({ born: 0, low: 0, first: 0, last: 0, by: {} }));
    let n = 0,
      t = 0;
    while (G.state === 'play' && t < 400) {
      tick(1 / 60);
      t += 1 / 60;
      n++;
      for (const e of G.ev) {
        if (e.k === 'spawn' && e.p) st[G.P.indexOf(e.p)].born = t;
        if (e.k === 'dmg' && !e.v.sen && e.src) {
          const v = e.v,
            s = st[G.P.indexOf(v)];
          if (t - s.last > 3) {
            s.first = t;
            s.by = {};
          }
          s.last = t;
          s.by[G.P.indexOf(e.src)] = 1;
          const o = Math.abs(e.src.x - v.x) > 560 || Math.abs(e.src.y - v.y) > 265;
          hits += e.n;
          if (o) {
            off += e.n;
          }
        }
        if (e.k === 'die') {
          D++;
          const s = st[G.P.indexOf(e.v)];
          if (t - s.born < 7) sp++;
          ttk.push(t - s.first);
          if (Object.keys(s.by).length > 1) two++;
          if (s.low) ret++;
          s.low = 0;
        }
      }
      G.ev.length = 0;
      for (const [i, p] of G.P.entries()) {
        const s = st[i];
        if (p.dead) continue;
        if (!s.low && p.hp < p.max * 0.35) s.low = 1;
        else if (s.low && p.hp > p.max * 0.6) {
          s.low = 0;
          ret++;
          retOk++;
        }
      }
      if (n % 30 === 0) {
        fr++;
        const L = G.P.filter((p) => !p.dead);
        let m = 0;
        for (const p of L) m = Math.max(m, L.filter((q) => Math.hypot(q.x - p.x, q.y - p.y) < 170).length);
        if (m >= 4) pile++;
      }
    }
    T += t;
    const d = Math.abs(G.score[0] - G.score[1]);
    if (d <= (mode === 'tdm' ? 2 : 20)) close++;
  }
  ttk.sort((a, b) => a - b);
  console.log(
    mode,
    'games',
    N,
    'len',
    (T / N) | 0,
    '| died <7s after spawn',
    ((100 * sp) / D).toFixed(1) + '%',
    '| damage from off screen',
    ((100 * off) / hits).toFixed(1) + '%',
    '| 4+ in one spot',
    ((100 * pile) / fr).toFixed(0) + '% of time',
    '| hurt then recovered',
    ((100 * retOk) / ret).toFixed(0) + '%',
    '| time from first hit to death median',
    ttk[(ttk.length / 2) | 0].toFixed(1) + 's',
    '10%',
    ttk[(ttk.length / 10) | 0].toFixed(1) + 's',
    '| ganged',
    ((100 * two) / D).toFixed(0) + '%',
    '| close games',
    ((100 * close) / N).toFixed(0) + '%',
  );
}
