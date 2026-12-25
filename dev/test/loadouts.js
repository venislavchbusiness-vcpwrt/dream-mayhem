const fs = require('fs');
const F = () =>
  new Function(
    fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') +
      ';return{G,start,tick,CLS,KIT,newIn,W,H,R,SOLID,PLAT,T,spawn}',
  )();
const { G, start, tick, CLS, KIT, W, H, SOLID, T, newIn } = F();
const dt = 1 / 60,
  R = Math.random;
let bad = [],
  maxB = 0,
  maxO = 0,
  maxS = 0,
  t0 = Date.now(),
  ticks = 0,
  kinds = {},
  wins = [0, 0, 0];
const chk = (tag) => {
  for (const p of G.P) {
    for (const k of ['x', 'y', 'vx', 'vy', 'hp', 'st', 'cd', 'orb', 'ang'])
      if (!Number.isFinite(p[k])) {
        bad.push(tag + ' NaN ' + k);
        return;
      }
    if (p.dead) continue;
    const c = CLS[p.cls];
    if (p.x < 70 || p.x > W - 70) bad.push(tag + ' out x ' + p.x.toFixed(0));
    if (p.y > 1015 || p.y < -420) bad.push(tag + ' out y ' + p.y.toFixed(0));
    if (p.hp > p.max + 1) bad.push(tag + ' overheal');
    if (p.orb > 35 || p.orb < 0) bad.push(tag + ' orb ' + p.orb);
    for (const r of SOLID)
      if (p.x + c.w - 3 > r.x && p.x - c.w + 3 < r.x + r.w && p.y - 3 > r.y && p.y - c.h + 3 < r.y + r.h)
        bad.push(tag + ' in wall ' + [p.x | 0, p.y | 0, r.x, r.y]);
  }
  maxB = Math.max(maxB, G.B.length);
  maxO = Math.max(maxO, G.O.length);
  maxS = Math.max(maxS, G.S.length);
};
// 1) a button masher in every loadout of both mercs
let combos = 0;
for (const cls of [0, 1, 2, 3, 4, 5])
  for (let a = 0; a < KIT[cls][0].length; a++)
    for (let b = 0; b < KIT[cls][1].length; b++)
      for (let c = 0; c < 5; c++)
        for (let d = 0; d < 3; d++) {
          combos++;
          const L = KIT.map(() => [0, 0, 0, 0]);
          L[cls] = [a, b, c, d];
          start(cls, combos % 3, false, L, combos % 2 ? 'koth' : 'tdm');
          G.ready = 0;
          let n = 0;
          while (G.state === 'play' && n < 60 * 12) {
            const p = G.me,
              i = p.in;
            if (R() < 0.1) i.mx = [-1, 0, 1][(R() * 3) | 0];
            if (R() < 0.08) i.jump = true;
            if (R() < 0.04) i.dash = R() < 0.5 ? -1 : 1;
            if (R() < 0.03) i.drop = true;
            if (R() < 0.05) i.fire = !i.fire;
            i.aim = R() < 0.02 ? null : (i.aim ?? R() * 6.3);
            if (R() < 0.1) i.aim = R() * 6.3 - 3.15;
            i.relAim = i.aim;
            if (R() < 0.03) {
              i.abil = true;
              i.abilRel = R() < 0.5 ? null : R() * 6.3;
            }
            if (R() < 0.05) i.sen = true;
            if (R() < 0.05) i.pow = true;
            if (R() < 0.01) {
              p.next = (R() * 6) | 0;
              p.load[p.next][(R() * 4) | 0] = 0;
            }
            tick(dt);
            n++;
            ticks++;
            if (n % 7 === 0) chk('masher');
            for (const e of G.ev) kinds[e.k] = (kinds[e.k] || 0) + 1;
            G.ev.length = 0;
            if (bad.length > 12) break;
          }
          if (bad.length > 12) break;
        }
console.log('masher combos', combos, 'problems', bad.length, bad.slice(0, 6));
bad = [];
// 2) full bot matches: length, balance, stuck fighters
const len = [[], [], []],
  stuck = [0, 0, 0];
let total = 0;
for (let g = 0; g < 60; g++) {
  const d = g % 3;
  start(0, d, true, null, g % 2 ? 'koth' : 'tdm');
  G.state = 'play';
  G.ready = 0;
  G.me = null;
  G.P.forEach((p) => (p.load = [0, 1, 2, 3, 4, 5].map((c) => KIT[c].map((o) => (R() * o.length) | 0))));
  const last = G.P.map((p) => [p.x, p.y, 0]);
  let n = 0;
  while (G.state === 'play' && n < 60 * 302) {
    tick(dt);
    n++;
    ticks++;
    if (n % 15 === 0) {
      chk('bots');
      G.P.forEach((p, i) => {
        const l = last[i];
        if (p.dead || Math.hypot(p.x - l[0], p.y - l[1]) > 40) {
          l[0] = p.x;
          l[1] = p.y;
          l[2] = 0;
        } else if (++l[2] === 48) {
          stuck[d]++;
        }
      });
    }
    for (const e of G.ev) kinds[e.k] = (kinds[e.k] || 0) + 1;
    G.ev.length = 0;
  }
  len[d].push(300 - G.time);
  total++;
  wins[G.score[0] === G.score[1] ? 2 : G.score[0] > G.score[1] ? 0 : 1]++;
}
console.log(
  'bot matches',
  total,
  'problems',
  bad.length,
  bad.slice(0, 4),
  'avg length s',
  len.map((l) => (l.reduce((a, b) => a + b) / l.length) | 0),
  'blue/red/draw',
  wins,
  '12s+ in one place',
  stuck,
);
console.log(
  'peaks: shots',
  maxB,
  'orbs',
  maxO,
  'sentries',
  maxS,
  '| cost per tick us',
  (((Date.now() - t0) * 1000) / ticks).toFixed(0),
);
console.log(JSON.stringify(kinds));
// 3) movement against the reference numbers
start(
  0,
  1,
  false,
  KIT.map(() => [1, 0, 0, 0]),
);
G.ready = 0;
for (const q of G.P.slice(1)) q.dead = 1e9;
const p = G.me;
const put = (cls, x, y) => {
  p.cls = p.next = cls;
  p.load = KIT.map(() => [1, 0, 0, 0]);
  Object.assign(p, { x, y, vx: 0, vy: 0, inv: 0, st: 9, cd: 0, stun: 0 });
  p.in = newIn();
  for (let i = 0; i < 20; i++) tick(dt);
};
const run = (c) => {
  put(c, 100, 695);
  p.in.mx = 1;
  for (let i = 0; i < 20; i++) tick(dt);
  const x = p.x;
  for (let i = 0; i < 45; i++) tick(dt);
  return (p.x - x) / 0.75;
};
console.log('run heavy', run(0).toFixed(0), '(aim ~250)  archer', run(1).toFixed(0), '(aim ~350)');
put(0, 400, 695);
let y = p.y,
  m = y,
  a = 0;
p.in.jump = true;
while (p.vy <= 0 && a < 2) {
  tick(dt);
  a += dt;
  m = Math.min(m, p.y);
}
console.log('jump', (y - m).toFixed(0), 'px in', a.toFixed(2), 's (aim ~130 in 0.4)');
put(0, 400, 695);
y = p.y;
p.in.jump = true;
let k = 0,
  mm = y;
for (let i = 0; i < 100; i++) {
  if (i === 33) p.in.jump = true;
  tick(dt);
  mm = Math.min(mm, p.y);
}
console.log('double jump', (y - mm).toFixed(0), 'px (aim ~210)');
put(0, 120, 695);
const x0 = p.x;
p.in.dash = 1;
for (let i = 0; i < 18; i++) tick(dt);
console.log('dash', (p.x - x0).toFixed(0), 'px in 0.3 s (aim ~180)');
put(0, 1830, 950);
let top = 9e9;
for (let i = 0; i < 150; i++) {
  tick(dt);
  top = Math.min(top, p.y);
}
console.log('fan throws to y', top.toFixed(0), '(top platforms at 320)');
