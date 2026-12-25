const fs = require('fs');
const X = new Function(
  fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') +
    ';return{G,start,tick,CLS,KIT,SPOT,plant,need,cy,SURF,R,SOLID,W,CX,maxHp,DCOST}',
)();
const { G, start, tick, CLS, KIT, SPOT, plant, cy, SURF } = X;
const F = SURF.map((s, i) => [s.x2 - s.x1, i]).sort((a, b) => b[0] - a[0]);
const s = SURF[F[0][1]];
const Y = s.y,
  X0 = s.x1 + 80;
console.log('test floor', s.x1, s.x2, s.y);
function set(cls, foe, d = 150, load = [0, 0, 0, 0], foeCls = 2) {
  start(cls, 1, false, null, 'tdm');
  G.ready = 0;
  for (const p of G.P) {
    p.bot = false;
    p.hum = true;
    p.inv = 0;
    p.dead = (p.team && !p.i && foe) || p === G.P[0] ? 0 : 99;
  }
  const m = G.P[0],
    e = G.P[3];
  m.load[cls] = load.slice();
  e.next = e.cls = foeCls;
  e.load = e.load.map((l) => [0, 0, 0, 0]);
  e.max = e.hp = CLS[foeCls].hp;
  for (const [p, x] of [
    [m, X0],
    [e, X0 + d],
  ])
    Object.assign(p, { x, y: Y, vx: 0, vy: 0, g: true, face: 1, inv: 0 });
  return [m, e];
}
const run = (t, f) => {
  for (let i = 0; i < t * 60; i++) {
    f && f(i / 60);
    tick(1 / 60);
    G.ev.length = 0;
  }
};
const abil = (c, j, d, t, foe = 2) => {
  const [m, e] = set(c, 1, d, [0, j, 0, 0], foe);
  const x0 = e.x,
    h = e.hp,
    mh = (m.hp = m.max * 0.5);
  m.in.abil = true;
  m.in.abilRel = 0;
  let st = 0,
    sl = 0;
  run(t, () => {
    st += e.stun > 0;
    sl += e.slow > 0;
  });
  console.log(
    KIT[c][1][j][0].padEnd(7),
    'foe hp -' + Math.round(h - e.hp),
    'moved',
    Math.round(e.x - x0),
    'stun',
    (st / 60).toFixed(1),
    'slow',
    (sl / 60).toFixed(1),
    '| me hp',
    Math.round(m.hp - mh),
    'cd',
    m.cd.toFixed(1),
  );
};
abil(0, 0, 150, 2.5);
abil(0, 1, 150, 2.5);
abil(0, 2, 80, 4.5);
{
  const [m, e] = set(0, 1, 60, [0, 3, 0, 0], 0);
  m.in.abil = true;
  run(0.1);
  const h = e.hp;
  run(1.5, () => {
    e.in.fire = true;
    e.in.aim = Math.PI;
  });
  console.log('feed foe -', Math.round(h - e.hp), 'me -', Math.round(m.max - m.hp));
}
abil(1, 0, 200, 2);
abil(1, 1, 170, 5);
abil(1, 2, 10, 4);
abil(1, 3, 150, 4.5);
{
  const [m, e] = set(3, 1, 80, [0, 0, 0, 0]);
  m.in.abil = true;
  run(0.3);
  const h = e.hp;
  m.in.fire = true;
  m.in.aim = 0;
  run(0.1);
  m.in.fire = false;
  m.in.relAim = 0;
  run(0.1);
  console.log('ambush blast', h - e.hp, 'visible again', m.gh <= 0);
}
{
  const [m, e] = set(3, 1, 400, [0, 1, 0, 0]);
  const x0 = m.x;
  m.in.abil = true;
  m.in.abilRel = 0;
  run(1.2);
  const b = G.B.find((b) => b.t === 12);
  const bx = b && [(b.x - x0) | 0, b.y | 0];
  m.in.abil = true;
  run(0.1);
  console.log('blink beacon', bx, 'moved', Math.round(m.x - x0), 'stuck', !!b?.stuck, 'cd', m.cd.toFixed(1));
}
abil(3, 2, 250, 1);
abil(3, 3, 140, 4);
for (let c of [1, 5, 3]) {
  const [m, e] = set(c, 1, 140);
  const h = e.hp;
  m.in.aim = 0;
  m.in.fire = true;
  run(2);
  m.in.fire = false;
  m.in.relAim = 0;
  run(0.5);
  console.log(CLS[c].name, 'full shot', h - e.hp);
}
for (let c of [0, 2, 4]) {
  const [m, e] = set(c, 1, 120);
  const h = e.hp;
  run(1.05, () => {
    m.in.fire = true;
    m.in.aim = 0;
  });
  console.log(CLS[c].name, 'one second at 120:', h - e.hp);
}
{
  let out = [];
  for (const d of [200, 350, 500, 650]) {
    let hit = 0;
    for (let a = -0.9; a < 0.5; a += 0.02) {
      const [m, e] = set(1, 1, d);
      const h = e.hp;
      m.in.aim = a;
      m.in.fire = true;
      run(0.8);
      m.in.fire = false;
      m.in.relAim = a;
      run(1.3);
      if (e.hp < h) hit++;
    }
    out.push(d + 'px: ' + hit);
  }
  console.log('arrow: angles that hit', out.join(', '));
}
for (let j = 0; j < 5; j++) {
  const [m, e] = set(0, 1, 60, [0, 0, j, 0]);
  const q = SPOT[0];
  m.x = q.x;
  m.y = q.r.y;
  m.g = true;
  run(0.1);
  e.x = q.x + 70;
  e.y = q.r.y;
  m.hp = 500;
  m.scd = 0;
  const ok = plant(m);
  const h = e.hp;
  let st = 0,
    sl = 0;
  const o = G.S[0];
  run(12, () => {
    e.x = q.x + 60;
    e.y = q.r.y;
    e.vy = 0;
    st += e.stun > 0;
    sl += e.slow > 0;
  });
  console.log(
    'sentry',
    KIT[0][2][j][0],
    ok,
    'foe -' + Math.round(h - e.hp),
    'stun',
    (st / 60).toFixed(1),
    'slow',
    (sl / 60).toFixed(1),
    'me +' + Math.round(m.hp - 500),
    'left hp',
    o && Math.round(o.hp),
  );
}
for (let j = 0; j < 3; j++) {
  const [m, e] = set(0, 1, 60, [0, 0, 0, j]);
  m.orb = X.need(m);
  m.hp = 300;
  const h = e.hp;
  m.in.pow = true;
  run(2.9);
  console.log(
    'power',
    KIT[0][3][j][0],
    'me +' + Math.round(m.hp - 300),
    'foe -' + Math.round(h - e.hp),
    'foe moved',
    Math.round(e.x - X0 - 60),
  );
}
for (let j = 0; j < 6; j++) {
  const [m, e] = set(0, 1, 70, [j, 0, 0, 0]);
  const h = e.x;
  m.st = 2;
  m.in.dash = 1;
  let st = 0;
  run(0.7, () => (st += e.stun > 0));
  console.log(
    'perk',
    KIT[0][0][j][0],
    'cost',
    X.DCOST[KIT[0][0][j][0]],
    'I moved',
    Math.round(m.x - X0),
    'foe moved',
    Math.round(e.x - h),
    'stun',
    (st / 60).toFixed(1),
  );
}
{
  const [m] = set(0, 0);
  let bx = 600;
  m.x = bx;
  run(0.1);
  const y0 = m.y;
  m.in.jump = true;
  let top = 0;
  run(2, () => {
    top = Math.max(top, y0 - m.y);
  });
  console.log('jump height', Math.round(top));
}
{
  const [m] = set(4, 0);
  m.hp = 100;
  run(5);
  console.log('healing after 5 s out of a fight +', Math.round(m.hp - 100));
}
