/* ---------- movement: pixels and seconds ---------- */
const UN = 17.1,
  T = {
    GR: 1283,
    G1: 2565,
    F1: 0.5,
    G2: 513,
    F2: 1.5,
    VMAX: 900,
    J1: 616,
    J2: 616,
    DASH: 1050,
    DASH_K: 5,
    DASH_T: 0.3,
    RESPAWN: 8,
    GOAL: 20,
    HILL: 100,
    CAPT: 2.5,
    TIME: { tdm: 240, koth: 300 },
  };
/* t: weapon. auto: keeps firing while held; the bow and the rifle are held and let go. big: heavy body, heals alone, rams when dashing */
const CLS = [
  {
    name: 'Borsuk',
    role: 'heavy',
    t: 'gun',
    fs: 0.75,
    auto: 1,
    big: 1,
    hp: 1500,
    run: 222,
    w: 15,
    h: 78,
    stam: 2,
    sr: 6.25,
    rate: 0.05,
    dmg: 13,
    range: 299,
    spd: 855,
    sway: 0.087,
    mz: 52,
    my: 40,
    want: 150,
  },
  {
    name: 'Yastreb',
    role: 'archer',
    t: 'bow',
    fs: 0.75,
    hp: 650,
    run: 222,
    w: 12,
    h: 70,
    stam: 2.5,
    sr: 5,
    rate: 0.6,
    draw: 0.714,
    dmg: 250,
    low: 83,
    range: 760,
    spd: 1496,
    mz: 26,
    my: 46,
    want: 370,
  },
  {
    name: 'Kuker',
    role: 'flamethrower',
    t: 'flame',
    fs: 0.75,
    auto: 1,
    big: 1,
    hp: 1688,
    run: 222,
    w: 15,
    h: 80,
    stam: 2,
    sr: 6.25,
    rate: 1 / 18,
    dmg: 18,
    range: 222,
    spd: 640,
    sway: 0.09,
    mz: 54,
    my: 40,
    want: 120,
  },
  {
    name: 'Panela',
    role: 'shotgun',
    t: 'shot',
    fs: 1,
    hp: 1063,
    run: 222,
    w: 13,
    h: 73,
    stam: 3,
    sr: 4.2,
    rate: 0.6,
    draw: 0.02,
    dmg: 213,
    low: 213,
    range: 158,
    spd: 1250,
    sway: 0.3,
    mz: 40,
    my: 46,
    want: 70,
  },
  {
    name: 'Iskra',
    role: 'machine pistol',
    t: 'smg',
    fs: 1,
    auto: 1,
    hp: 1063,
    run: 222,
    w: 11,
    h: 69,
    stam: 3,
    sr: 3.7,
    rate: 0.05,
    dmg: 16,
    range: 188,
    spd: 2600,
    sway: 0.03,
    mz: 32,
    my: 45,
    want: 90,
  },
  {
    name: 'Samodiva',
    role: 'sniper',
    t: 'rifle',
    fs: 0.75,
    hp: 625,
    run: 222,
    w: 11,
    h: 70,
    stam: 2.5,
    sr: 5,
    rate: 0.6,
    draw: 1.667,
    dmg: 375,
    low: 19,
    range: 547,
    spd: 1026,
    mz: 56,
    my: 46,
    want: 400,
  },
];
/* four slots per merc, one choice in each */
const SLOT = ['Perk', 'Ability', 'Sentry', 'Power'];
const PERK = [
  ['legs', 'Agility', 'Runs 15% faster. A dash costs 1 bar'],
  ['kick', 'Kick dash', 'Your dash knocks enemies away. A dash costs 1.5 bars'],
  ['stund', 'Stun dash', 'Your dash stuns enemies. A dash costs 2 bars'],
  ['regen', 'Quick healing', 'Out of a fight you heal 12% a second. A dash costs 2 bars'],
  ['cold', 'Cold blood', 'A kill gives you your ability back at once. A dash costs 1.5 bars'],
  ['build', 'Builder', 'Your sentry never runs out. If it is destroyed, you get a new one in 3 seconds'],
];
const DCOST = { legs: 1, kick: 1.5, stund: 2, regen: 2, cold: 1.5, build: 1 };
const SENT = [
  ['heal', 'Medic post', 'Every 3 seconds it heals your team nearby by 17%'],
  ['fire', 'Fire wheel', 'A long, slow spoke of fire. Burns enemies who touch it'],
  ['dome', 'Shield wall', 'A tall wall that stops enemy fire'],
  ['stun', 'Stunner', 'Rolls out two balls that stun enemies for a second'],
  ['frost', 'Frost mist', 'Enemies in the mist run at half speed'],
];
const POW = [
  ['charge', 'Rage', '4 seconds of 60% more damage, more speed and fast healing', 30],
  ['aid', 'Healing field', '5 seconds. Heals your team 20% a second and pushes enemies out', 30],
  ['inf', 'Firestorm', '6 seconds. Fire around you burns everyone close', 35],
];
const need = (p) => POW[p.load[p.cls][3]][3];
const ABIL = {
  stim: ['Stim', 'Heals 24% and makes you faster for 4 seconds', 18],
  storm: ['Heal storm', 'Heals you and friends close by, 10% a second for 4 seconds', 22],
  burn: ['Burn aura', 'Burns everyone close to you for 4 seconds', 20],
  feed: ['Shock skin', '2 seconds. Whoever hits you gets stunned and hurt', 20],
  rocket: ['Rocket', 'Throws enemies far back', 8],
  can: ['Ice canister', 'Leaves a cold cloud for 4 seconds. Hurts and slows', 14],
  trap: ['Poison trap', 'Hidden. Lets out poison when an enemy steps close', 16],
  saw: ['Sawblade', 'Slow and strong. Goes through walls', 16],
  ghost: ['Ambush', 'Invisible for 5 seconds. Your first shots out of it hit 60% harder', 12],
  blink: ['Blink rocket', 'Sticks to a wall. Tap again to jump to it', 6],
  hook: ['Hook', 'Grabs an enemy and pulls him to you', 7],
  vort: ['Vortex', 'Pulls enemies in for 3 seconds', 10],
};
const ACD = {},
  AB = (k) => {
    ACD[k] = ABIL[k][2];
    return [k, ABIL[k][0], ABIL[k][1] + '. Every ' + ABIL[k][2] + ' seconds'];
  };
const TANK = ['stim', 'storm', 'burn', 'feed'],
  RANGED = ['rocket', 'can', 'trap', 'saw'],
  STRIKER = ['ghost', 'blink', 'hook', 'vort'];
const KIT = [TANK, RANGED, TANK, STRIKER, STRIKER, RANGED].map((q) => [PERK, q.map(AB), SENT, POW]),
  NC = CLS.length,
  SHPS = { heal: 1188, fire: 1500, dome: 2750, stun: 1625, frost: 1625 },
  SLIFE = 30;
const C = (p) => CLS[p.cls],
  kit = (p, i) => KIT[p.cls][i][p.load[p.cls][i]][0],
  stamN = (p) => CLS[p.cls].stam,
  maxHp = (p) => CLS[p.cls].hp;
/* ---------- arena ---------- */
const W = 3660,
  H = 1040,
  CX = W / 2,
  FAN = 1000;
/* Every arena is mirrored: only the blue half is written down. x,y,w,h,kind  s=solid b=boiler p=one-way platform. One level is about 120, one jump.
   mid: the platform in the middle (the hill). pick: [x, y, 0 health 1 orbs], mirrored too. pool: toxic, [x, y of the surface, w], mirrored.
   fan: the launch fan in the pit. The plant is the all-round one, every other arena is made for one way to fight */
const MAPS = [
  {
    id: 'plant',
    name: 'The plant',
    fan: true,
    mid: 610,
    half: [
      [0, -400, 70, 1500, 's'],
      [70, 695, 820, 405, 's'],
      [890, 575, 410, 525, 's'],
      [1300, 675, 350, 425, 's'],
      [90, 445, 270, 120, 'b'],
      [545, 575, 150, 24, 'p'],
      [655, 285, 86, 150, 's'],
      [882, 460, 110, 24, 'p'],
      [1096, 456, 110, 24, 'p'],
      [836, 342, 106, 24, 'p'],
      [844, 222, 106, 24, 'p'],
      [1046, 226, 92, 84, 's'],
      [1226, 222, 108, 24, 'p'],
      [1424, 560, 142, 24, 'p'],
      [1444, 338, 92, 84, 's'],
      [1478, 220, 146, 24, 'p'],
      [1650, 785, 84, 22, 'p'],
    ],
    pick: [
      [889, 342, 0],
      [1280, 222, 1],
      [620, 575, 1],
    ],
    pool: [],
  },
  {
    /* close fights: a few walls cut the long views (more of them felt scrunched up to him, nothing hangs over the middle), and the low ground is toxic, so a push, a hook or a rocket can win a fight */
    id: 'toxic',
    name: 'Toxic',
    fan: false,
    mid: 610,
    half: [
      [0, -400, 70, 1500, 's'],
      [70, 695, 560, 405, 's'],
      [630, 840, 380, 260, 's'],
      [1010, 695, 420, 405, 's'],
      [1430, 840, 400, 260, 's'],
      [90, 445, 270, 120, 'b'],
      [470, 575, 120, 24, 'p'],
      [765, 695, 110, 24, 'p'],
      [600, 335, 86, 130, 's'],
      [730, 455, 130, 24, 'p'],
      [905, 575, 110, 24, 'p'],
      [1035, 455, 100, 24, 'p'],
      [1170, 575, 100, 120, 's'],
      [1310, 455, 100, 24, 'p'],
      [1340, 575, 100, 24, 'p'],
      [1440, 315, 86, 150, 's'],
      [1540, 455, 110, 24, 'p'],
      [1530, 695, 110, 24, 'p'],
      [1600, 325, 110, 24, 'p'],
    ],
    pick: [
      [1095, 695, 0],
      [820, 695, 1],
      [1655, 325, 1],
    ],
    pool: [
      [630, 800, 380],
      [1430, 800, 400],
    ],
    /* the moving platform, low over the toxic in the middle: from x0 to x1 (its left edge), t seconds each way, orbs on it */
    lift: { x0: 1655, x1: 1885, y: 725, w: 120, t: 5 },
  },
  {
    /* the long shooters' arena, thought out like Dust 2: the street is one long line through the doors in the middle, a wall with an opening
       at the bottom. Beside the opening you are safe, in it you are not. Over it the roofs look at each other. No tricks here, only lines and cover */
    id: 'panelki',
    name: 'Panelki',
    fan: false,
    box: 40, // the cover on the middle platform is this high, the orbs float over it
    long: true, // archers and snipers keep further away here
    view: 1.2, // the camera is this much further out. More than that and a jump looks like on the moon: same time, less screen
    ahead: 200, // so it looks further ahead instead (74 elsewhere)
    sight: 1.4, // how much further the bots see
    reach: 900, // and the sniper's bullet flies this far (547 elsewhere)
    mid: 575,
    half: [
      [0, -400, 70, 1500, 's'],
      [70, 695, 640, 405, 's'],
      [710, 815, 1120, 285, 's'],
      [90, 445, 270, 120, 'b'],
      [540, 455, 170, 240, 's'],
      [1790, 601, 40, 104, 's'],
      [1805, 535, 25, 40, 's'],
      [860, 765, 60, 50, 's'],
      [1170, 700, 140, 18, 's'],
      [1440, 765, 60, 50, 's'],
      [400, 575, 110, 24, 'p'],
      [840, 575, 100, 24, 'p'],
      [870, 440, 130, 24, 'p'],
      [1010, 695, 100, 24, 's'],
      [1130, 400, 220, 24, 'p'],
      [1480, 560, 90, 24, 'p'],
      [1590, 690, 90, 24, 's'],
    ],
    pick: [
      [610, 455, 0],
      [1240, 400, 1],
      [1520, 815, 1],
    ],
    pool: [],
  },
];
const R = [],
  SOLID = [],
  PLAT = [],
  SURF = [],
  PICK = [],
  DECK = [],
  SPOT = [],
  POOL = [],
  EDGE = [],
  COVER = []; // where one can stand next to something solid: x, y, surface
/* HILL: the middle platform's number in SURF. HY: how high it is. PIT: is there a launch fan */
let PER = null,
  MAP = -1,
  HILL = -1,
  HY = 610,
  PIT = true,
  LIFT = null;
/* red barrels: shoot one and it takes everyone on the other side near it */
const BAR = [].flatMap((q) => [q, [W - q[0], q[1]]]).map(([x, y]) => ({ x, y, hp: 120, t: 0 }));
function setMap(i) {
  if (!MAPS[i]) i = 0;
  if (i === MAP) return;
  MAP = i;
  const M = MAPS[i];
  for (const l of [R, SOLID, PLAT, SURF, PICK, DECK, SPOT, POOL, EDGE, COVER]) l.length = 0;
  HY = M.mid;
  PIT = M.fan;
  PER = null;
  for (const [x, y, w, h, k] of M.half) {
    R.push({ x, y, w, h, k, t: 0 });
    R.push({ x: W - x - w, y, w, h, k, t: 1 });
  }
  R.push({ x: CX - 114, y: HY, w: 228, h: 26, k: 'p', t: 2 });
  for (const r of R) (r.k === 'p' ? PLAT : SOLID).push(r);
  for (const r of R) if (r.y > 0) SURF.push({ x1: r.x, x2: r.x + r.w, y: r.y, s: r.k !== 'p', r });
  /* a building that stands on the end of a roof: the roof ends where the building starts, or bots try to walk through it */
  for (const q of SURF)
    for (const r of SOLID)
      if (r !== q.r && r.y < q.y - 100 && Math.abs(r.y + r.h - q.y) < 3 && r.x < q.x2 && r.x + r.w > q.x1) {
        if (r.x > q.x1 + 60 && r.x + r.w >= q.x2 - 2) q.x2 = r.x;
        else if (r.x + r.w < q.x2 - 60 && r.x <= q.x1 + 2) q.x1 = r.x + r.w;
      }
  HILL = SURF.findIndex((q) => q.r.t === 2);
  for (const [x, y, k] of M.pick.flatMap((q) => [q, [W - q[0], q[1], q[2]]]).concat([[CX, HY - (M.box || 0), 2]]))
    PICK.push({ x, y: y - (k ? 30 : 24), k, t: 0 });
  LIFT = null;
  if (M.lift) {
    const q = M.lift,
      l = { x: q.x0, y: q.y, w: q.w, h: 24, k: 'p', t: 3 };
    R.push(l);
    PLAT.push(l);
    SURF.push({ x1: l.x, x2: l.x + l.w, y: l.y, s: false, r: l, mv: true });
    PICK.push({ x: l.x + l.w / 2, y: l.y - 30, k: 1, t: 0, mv: true });
    LIFT = { q, r: l, s: SURF[SURF.length - 1], p: PICK[PICK.length - 1], c: 0, v: 0 };
  }
  for (const [x, y, w] of M.pool) POOL.push({ x, y, w, t: 0 }, { x: W - x - w, y, w, t: 1 });
  for (const s of SURF) s.bad = POOL.some((q) => q.x < s.x2 && q.x + q.w > s.x1 && s.y > q.y);
  for (const r of PLAT) if (r.t < 2) DECK.push(r);
  for (const r of DECK) for (const x of [r.x + 25, r.x + r.w - 25]) SPOT.push({ x, y: r.y + 14, r, s: null });
  EDGE.push(...edges());
  SURF.forEach((s, i) => {
    if (s.bad || s.mv) return;
    for (const r of SOLID)
      if (r !== s.r && r.y < s.y - 30 && r.y + r.h > s.y - 60)
        for (const x of [r.x - 24, r.x + r.w + 24])
          if (x > s.x1 + 16 && x < s.x2 - 16 && !SOLID.some((q) => q !== s.r && x > q.x - 14 && x < q.x + q.w + 14 && q.y < s.y - 4 && q.y + q.h > s.y - 70)) COVER.push([x, s.y, i]);
  });
}
/* moves it and everybody who stands on it. Every phone does this by itself; the friend's phone follows the host's clock (LIFT.c, seconds of one round trip) */
function lift(dt) {
  if (!LIFT) return;
  const { q, r, s, p } = LIFT;
  LIFT.c = (LIFT.c + dt) % (q.t * 2);
  const x = lerp(q.x0, q.x1, (1 - Math.cos((Math.PI * LIFT.c) / q.t)) / 2),
    d = (LIFT.v = x - r.x);
  for (const o of G.P) if (!o.dead && o.g && Math.abs(o.y - r.y) < 2 && o.x > r.x - 8 && o.x < r.x + r.w + 8 && mvs(o)) o.x += d;
  r.x = s.x1 = x;
  s.x2 = x + r.w;
  p.x = x + r.w / 2;
}
/* where a bot can stand on a surface: both ends and the middle, but not inside a wall or tank that stands on it */
const stand = (s, e) =>
  s.mv ? [] : [s.x1 + e, (s.x1 + s.x2) / 2, s.x2 - e].filter((x) => !SOLID.some((r) => r !== s.r && x > r.x - 14 && x < r.x + r.w + 14 && r.y < s.y - 4 && r.y + r.h > s.y - 70));
/* is he standing in the toxic */
const inPool = (p) => POOL.some((q) => p.y > q.y + 6 && p.x > q.x && p.x < q.x + q.w);
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v),
  rnd = (a = 1, b) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a)),
  lerp = (a, b, t) => a + (b - a) * t;
const angd = (a, b) => {
  let d = (a - b) % (2 * Math.PI);
  if (d > Math.PI) d -= 2 * Math.PI;
  if (d < -Math.PI) d += 2 * Math.PI;
  return d;
};
/* bot route map: which surface can be reached from which */
const edges = () => SURF.map((A, i) => {
  const out = [];
  SURF.forEach((B, j) => {
    if (i === j) return;
    /* bots only drop onto the moving platform from the middle one, and only jump back up to it */
    if (B.mv ? i !== HILL : A.mv && j !== HILL) return;
    const up = A.y - B.y,
      gap = Math.max(0, B.x1 - A.x2, A.x1 - B.x2);
    let ok;
    if (up > 0) {
      ok = up <= 244 && gap <= (up > 190 ? 70 : up > 130 ? 150 : 230);
      if (ok && gap === 0) {
        if (B.s) ok = A.x1 < B.x1 - 24 || A.x2 > B.x2 + 24;
      }
      const mx = gap === 0 ? clamp((Math.max(A.x1, B.x1) + Math.min(A.x2, B.x2)) / 2, A.x1, A.x2) : 0;
      if (ok && gap === 0)
        for (const s of SOLID)
          if (s !== B.r && s !== A.r && mx > s.x - 14 && mx < s.x + s.w + 14 && s.y + s.h > B.y - 60 && s.y < A.y - 10)
            ok = false;
    } else ok = gap <= 260;
    if (ok && gap > 0) {
      const a = B.x1 > A.x2 ? A.x2 : B.x2,
        b = B.x1 > A.x2 ? B.x1 : A.x1,
        top = Math.min(A.y, B.y);
      for (const s of SOLID)
        if (s !== A.r && s !== B.r && s.x < b - 2 && s.x + s.w > a + 2 && s.y < top - 40 && s.y + s.h > top - 90) ok = false;
      for (const C of SURF)
        if (C !== A && C !== B && C.s && C.x1 < b - 2 && C.x2 > a + 2 && C.y < top - 150 && C.r.y + C.r.h > top) ok = false;
    }
    if (ok && !B.bad) out.push([j, Math.hypot((A.x1 + A.x2 - B.x1 - B.x2) / 2, up) + 70 + (up > 120 ? 60 : 0)]);
  });
  return out;
});
function route(a, b) {
  if (a === b) return [];
  const D = Array(SURF.length).fill(1e9),
    P = [],
    Q = new Set([a]);
  D[a] = 0;
  while (Q.size) {
    let u = -1;
    for (const q of Q) if (u < 0 || D[q] < D[u]) u = q;
    Q.delete(u);
    if (u === b) break;
    for (const [v, c] of EDGE[u])
      if (D[u] + c < D[v]) {
        D[v] = D[u] + c;
        P[v] = u;
        Q.add(v);
      }
  }
  if (D[b] > 1e8) return null;
  const o = [];
  for (let v = b; v !== a; v = P[v]) o.unshift(v);
  return o;
}
function seg(x0, y0, x1, y1, x, y, w, h) {
  const dx = x1 - x0,
    dy = y1 - y0;
  let a = 0,
    b = 1;
  for (const [p, d, l, r] of [
    [x0, dx, x, x + w],
    [y0, dy, y, y + h],
  ]) {
    if (Math.abs(d) < 1e-9) {
      if (p < l || p > r) return 2;
      continue;
    }
    let t1 = (l - p) / d,
      t2 = (r - p) / d;
    if (t1 > t2) [t1, t2] = [t2, t1];
    a = Math.max(a, t1);
    b = Math.min(b, t2);
    if (a > b) return 2;
  }
  return a;
}
const blocked = (x0, y0, x1, y1, ig) => {
  for (const r of SOLID) if (r !== ig && seg(x0, y0, x1, y1, r.x, r.y, r.w, r.h) <= 1) return true;
  return false;
};
setMap(0);
/* ---------- game state. Every fighter is driven only by its `in`, so a second phone can drive one later ---------- */
const inHill = (p) => !p.dead && Math.abs(p.x - CX) < 122 && p.y < HY + 30 && p.y > HY - 170;
const G = {
  mode: 'tdm',
  Z: { own: -1, by: -1, pr: 0, ac: 0, con: false },
  P: [],
  B: [],
  S: [],
  O: [],
  F: [],
  score: [0, 0],
  time: T.TIME.tdm,
  state: 'menu',
  diff: 1,
  first: false,
  ev: [],
  slow: 0,
  t: 0,
};
const emit = (k, o) => G.ev.push(Object.assign({ k }, o));
const newIn = () => ({
  mx: 0,
  sen: false,
  pow: false,
  jump: false,
  dash: 0,
  drop: false,
  aim: null,
  fire: false,
  abil: false,
  abilAim: null,
});
const NAMES = [
  ['Gosho', 'Pesho', 'Mitko'],
  ['Tosho', 'Vanko', 'Stamat'],
];
/* ---------- who played best ----------
   Points for the MVP, for work and not for the last bullet. One full enemy health bar of damage is 1.
   deal: damage, even if he gets away. share: split between everybody who hurt him, by damage, when he dies. last: the last hit.
   save: he had just hurt a teammate who is nearly dead. shut: he was on a streak of 3 or more. mend: healing a teammate, per full bar.
   hill: a second on the hill. wreck: a whole sentry shot down. help: stunned or pushed him for the killer, without damage. die: a death.
   PAR is what each merc makes in an average match of LONG seconds, above the lowest one (dev/test/mvp.js measures it), taken off bit by bit while he is played, so a
   great sniper beats an average shotgun, and changing the merc in the last second gains nothing. Measured on bots */
const PTS = { deal: 40, share: 40, last: 20, save: 20, shut: 20, mend: 40, hill: 0.5, wreck: 10, help: 10, die: -50 },
  PAR = { tdm: [132, 15, 131, 137, 76, 0], koth: [139, 12, 91, 65, 0, 18] },
  LONG = { tdm: 236, koth: 172 },
  STAT = ['deal', 'save', 'mend', 'hill'];
function earn(p, k, n = 1) {
  if (G.state !== 'play' || G.cl) return;
  p.pt += PTS[k] * n;
  if (k in p.did) p.did[k] += n;
}
/* who hurt him in this life. What he has healed since is taken off everybody's part, so old scratches earn nothing */
function blame(v, n, src) {
  const m = v.cr || (v.cr = new Map()),
    gone = v.max - v.hp;
  let sum = 0;
  for (const q of m.values()) sum += q.n;
  if (sum > gone) for (const q of m.values()) q.n *= gone / sum;
  if (!src || src === v || src.sen) return;
  const q = m.get(src) || { n: 0, t: 0 };
  q.n += n;
  q.t = G.t;
  m.set(src, q);
  earn(src, 'deal', n / v.max);
}
function mk(i, team, cls, bot) {
  return {
    i,
    team,
    cls,
    next: cls,
    bot,
    name: bot ? NAMES[team][i % 3] : 'You',
    ep: 0,
    net: null,
    k: 0,
    d: 0,
    a: 0,
    pt: 0,
    did: { deal: 0, save: 0, mend: 0, hill: 0 },
    in: newIn(),
    ai: { t: 0, path: [], goal: -1, stuck: 0, wob: 0, hold: 0, str: 1, jt: 0 },
    streak: 0,
    multi: 0,
    mt: 0,
    orb: 0,
    sk: 0.5,
    scd: 0,
    load: KIT.map((k) => k.map((o) => (bot ? rnd(o.length) | 0 : 0))),
  };
}
function spawn(p) {
  p.cls = p.next;
  const mh = maxHp(p);
  p.ep++;
  Object.assign(p, {
    x: p.team ? W - 150 - rnd(110) : 150 + rnd(110),
    y: 445,
    vx: 0,
    vy: 0,
    hp: mh,
    max: mh,
    face: p.team ? -1 : 1,
    ang: p.team ? Math.PI : 0,
    g: true,
    air: 1,
    coy: 0,
    jb: 0,
    st: 9,
    stun: 0,
    bub: 0,
    bubT: 0,
    chg: 0,
    iron: 0,
    poi: 0,
    amb: 0,
    pull: null,
    fj: 0,
    ft: 0,
    lau: 0,
    slow: 0,
    gh: 0,
    leap: 0,
    calm: 0,
    hot: 0,
    dt: 0,
    dd: 1,
    haste: 0,
    cd: 0,
    wcd: 0,
    ch: 0,
    spin: 0,
    dropT: 0,
    inv: 3,
    dead: 0,
    hurt: 9,
    flash: 0,
    kick: 0,
    ph: 0,
    rec: 0,
    hits: {},
    cr: null,
    land: 0,
    tick: 0,
  });
  p.ai.path = [];
  p.ai.goal = -1;
  emit('spawn', { x: p.x, y: p.y, p });
}
/* humans: [{cls,load,name,net}] fill blue first; bots take every empty place */
/* how good the bots are, 0 to 1. Normal also moves a little with your last results */
let ADAPT = 0;
const SK = () => clamp([0.14, 0.42, 0.84][G.diff] + (G.diff === 1 ? ADAPT : 0), 0.05, 1);
function start(cls, diff, demo, load, mode = 'tdm', friends = [], map = 0) {
  setMap(map);
  if (LIFT) LIFT.c = 0;
  G.map = MAP;
  G.P = [];
  G.B = [];
  G.S = [];
  G.O = [];
  G.F = [];
  for (const q of SPOT) q.s = null;
  G.score = [0, 0];
  G.time = T.TIME[mode];
  G.first = false;
  G.diff = diff;
  G.ev = [];
  G.mp = [0, 0];
  G.mode = mode;
  G.Z = { own: -1, by: -1, pr: 0, ac: 0, con: false };
  G.cl = false;
  for (let t = 0; t < 2; t++) {
    const used = friends.filter((q) => q.team === t).map((q) => q.cls);
    if (!t && !demo) used.push(cls);
    const free = CLS.map((_, i) => i)
      .filter((i) => !used.includes(i))
      .sort(() => rnd() - 0.5);
    for (let i = 0; i < 3; i++) {
      const me = !demo && t === 0 && i === 0,
        f = !demo && friends.find((q) => q.team === t && q.i === i),
        p = mk(i, t, me ? cls : f ? f.cls : free.pop(), !me && !f);
      p.hum = me || !!f;
      if (me && load) p.load = load.map((l) => l.slice());
      if (f) {
        p.name = f.name;
        p.net = f.net;
        p.load = f.load;
      }
      p.sk = demo ? 0.5 : t ? SK() : Math.max(0.5, SK());
      G.P.push(p);
      spawn(p);
    }
  }
  for (const b of BAR) {
    b.t = 0;
    b.hp = 120;
  }
  for (const k of PICK) {
    k.t = 0;
    k.off = mode === 'koth' && k.x === CX;
  }
  G.me = demo ? null : G.P[0];
  G.state = demo ? 'demo' : 'play';
  G.ready = demo ? 0 : 4;
}
const cy = (p) => (p.sen ? p.y : p.y - CLS[p.cls].h * 0.56);
function orbs(x, y, n) {
  for (let i = 0; i < n; i++) G.O.push({ x, y, vx: rnd(-150, 150), vy: rnd(-330, -120), t: 9 });
}
function hit(v, dmg, src, kx, ky, big) {
  if (G.cl) return;
  if (v.sen) return hitS(v, dmg, src);
  if (v.dead || v.inv > 0 || G.state === 'end') return;
  if (v.gh > 0) v.gh = Math.min(v.gh, 0.6);
  if (v.iron > 0 && src && src !== v && !src.dead && G.t > (src.fbT || 0)) {
    src.fbT = G.t + 1;
    src.stun = Math.max(src.stun, 1);
    hit(src, 88, v, 0, 0, true);
    emit('zap', { x: src.x, y: cy(src), r: 60 });
    /* two shock skins: the shock can bounce back and finish him in here. One death must count once */
    if (v.dead || G.state === 'end') return;
  }
  if (v.bub > 0) {
    const a = Math.min(v.bub, dmg);
    v.bub -= a;
    dmg -= a;
    emit('ping', { x: v.x, y: cy(v) });
    if (v.bub <= 0) v.bubT = 0;
    if (dmg <= 0) return;
  }
  blame(v, Math.min(dmg, v.hp), src);
  v.hp -= dmg;
  v.hurt = 0;
  v.flash = 0.09;
  if (src && src !== v) v.hits[src.team * 3 + src.i] = G.t;
  if (v.net) {
    if (Math.abs(kx) + Math.abs(ky) > 30) emit('push', { v, kx, ky });
  } else {
    v.vx += kx;
    v.vy += ky;
  }
  emit('dmg', { x: v.x, y: v.y - CLS[v.cls].h, n: dmg, v, src, big });
  if (v.hp <= 0) die(v, src);
}
function push(v, src, kx, ky, st = 0) {
  if (G.cl || v.dead || v.inv > 0) return;
  if (src) v.hits[src.team * 3 + src.i] = G.t;
  if (st) v.stun = Math.max(v.stun, st);
  if (v.net) emit('push', { v, kx, ky });
  else {
    v.vx = kx;
    v.vy = ky;
    v.g = false;
  }
}
const mvs = (v) => !v.net && (!G.cl || v === G.me);
/* areas that stay for a while: clouds, auras, the saw. The host counts the damage, every phone moves its own merc */
const FLD = {
    can: [85, 4],
    poi: [56, 2.5],
    vort: [77, 3],
    saw: [58, 4],
    burn: [120, 4],
    storm: [95, 4],
    hf: [150, 5],
    inf: [78, 6],
  },
  FK = Object.keys(FLD);
function addF(k, p, x, y, vx = 0, net) {
  if (G.cl && !net) return;
  const f = { k, p, team: p.team, x, y, vx, r: FLD[k][0], t: FLD[k][1], t0: FLD[k][1], tk: 0 };
  G.F.push(f);
  emit('field', { f, p, x, y, i: FK.indexOf(k) });
}
function fields(dt) {
  for (let i = G.F.length; i--;) {
    const f = G.F[i],
      own = f.k === 'burn' || f.k === 'storm' || f.k === 'inf';
    f.t -= dt;
    if (f.t <= 0 || (own && f.p.dead)) {
      G.F.splice(i, 1);
      continue;
    }
    if (own) {
      f.x = f.p.x;
      f.y = cy(f.p);
    }
    if (f.k === 'saw') {
      f.x += f.vx * dt;
      const s = Math.sign(f.vx);
      f.vx = s * Math.max(68, Math.abs(f.vx) - 222 * dt);
    }
    f.tk -= dt;
    const go = f.tk <= 0;
    if (go) f.tk += 0.25;
    for (const v of G.P) {
      if (v.dead) continue;
      const dx = v.x - f.x,
        dy = cy(v) - f.y,
        d = Math.hypot(dx, dy * 0.8);
      if (d > f.r + 12) continue;
      if (v.team === f.team) {
        if (go && !G.cl && (f.k === 'storm' || f.k === 'hf') && v.hp < v.max) {
          const h = Math.min(v.max * (f.k === 'hf' ? 0.05 : 0.025), v.max - v.hp);
          v.hp += h;
          if (f.p && f.p !== v) earn(f.p, 'mend', h / v.max);
          v.hAcc = (v.hAcc || 0) + h;
          if (v.hAcc > v.max * 0.05) {
            emit('mend', { x: v.x, y: v.y - 80, n: Math.round(v.hAcc), p: v });
            v.hAcc = 0;
          }
        }
        continue;
      }
      if (v.inv > 0) continue;
      if (f.k === 'can' && !G.cl) v.slow = Math.max(v.slow, 1.5);
      if (f.k === 'poi' && !G.cl) {
        v.poi = 3;
        v.poiBy = f.p;
      }
      if (f.k === 'vort' && mvs(v)) {
        const m = Math.hypot(dx, dy) || 1;
        v.vx += ((-dx / m) * Math.min(260, m * 6) - v.vx) * Math.min(1, dt * 9);
        v.vy += ((-dy / m) * Math.min(260, m * 6) - v.vy) * Math.min(1, dt * 9);
        v.g = false;
      }
      if (f.k === 'hf' && mvs(v)) {
        v.vx = Math.sign(dx || 1) * 420;
        if (v.g) v.vy = -120;
      }
      if (go) {
        const n = { can: 16, vort: 13, saw: 41, burn: 13, inf: 197 }[f.k];
        if (n) hit(v, n, f.p, 0, 0);
      }
    }
    if (go && !G.cl && (f.k === 'can' || f.k === 'saw' || f.k === 'burn' || f.k === 'inf'))
      for (const o of [...G.S])
        if (o.team !== f.team && Math.hypot(o.x - f.x, o.y - f.y) < f.r + 16)
          hitS(o, { can: 16, saw: 41, burn: 13, inf: 197 }[f.k], f.p);
  }
}
function hitS(o, dmg, src) {
  if (G.cl || o.dead || G.state === 'end') return;
  if (src?.did && src.team !== o.team) earn(src, 'wreck', Math.max(0, Math.min(dmg, o.hp)) / o.max);
  o.hp -= dmg;
  o.hurt = 0;
  emit('dmg', { x: o.x, y: o.y - 16, n: dmg, v: o, src });
  if (o.hp <= 0) {
    o.dead = true;
    o.spot.s = null;
    G.S.splice(G.S.indexOf(o), 1);
    orbs(o.x, o.y - 20, 2);
    if (src && src.load && kit(src, 0) === 'cold') src.cd = 0;
    emit('boom', { x: o.x, y: o.y, r: 46, sm: 1 });
    if (src) emit('wreck', { p: src, o });
  }
}
const spotFor = (p) => {
  if (!p.g || p.dead) return null;
  let b = null,
    bd = 80;
  for (const q of SPOT)
    if (!q.s && Math.abs(q.r.y - p.y) < 2 && p.x > q.r.x - 14 && p.x < q.r.x + q.r.w + 14) {
      const d = Math.abs(q.x - p.x);
      if (d < bd) {
        bd = d;
        b = q;
      }
    }
  return b;
};
/* the shield wall reaches up and down until it meets solid ground */
function wall(o) {
  let a = o.y - 190,
    b = o.y + 152;
  for (const r of SOLID)
    if (o.x > r.x - 6 && o.x < r.x + r.w + 6) {
      if (r.y >= o.y - 4) b = Math.min(b, r.y);
      else if (r.y + r.h <= o.y) a = Math.max(a, r.y + r.h);
    }
  o.y1 = a;
  o.y2 = b;
}
function plant(p) {
  if (G.cl) return false;
  const q = spotFor(p);
  if (!q || p.scd > 0) return false;
  const mine = G.S.filter((o) => o.own === p);
  if (mine.length > 0) {
    const o = mine[0];
    o.dead = true;
    o.spot.s = null;
    G.S.splice(G.S.indexOf(o), 1);
  }
  const k = SENT[p.load[p.cls][2]][0],
    o = {
      sen: k,
      x: q.x,
      y: q.y,
      team: p.team,
      own: p,
      spot: q,
      hp: SHPS[k],
      max: SHPS[k],
      t: 0,
      a: rnd(6),
      vx: 0,
      vy: 0,
      g: true,
      inv: 0,
      hurt: 9,
      dead: false,
      cls: 1,
      icd: {},
    };
  q.s = o;
  wall(o);
  G.S.push(o);
  p.scd = 30;
  emit('plant', { x: o.x, y: o.y, o });
  return true;
}
function sentries(dt) {
  for (const o of [...G.S]) {
    if (kit(o.own, 0) !== 'build') o.hp -= (o.max / SLIFE) * dt;
    if (o.hp <= 0) {
      o.dead = true;
      o.spot.s = null;
      G.S.splice(G.S.indexOf(o), 1);
      emit('fade', { x: o.x, y: o.y, o });
      continue;
    }
    o.t += dt;
    o.hurt += dt;
    const c = [o.x, o.y - 20];
    if (o.sen === 'heal' && o.t > 3) {
      o.t = 0;
      emit('pulse', { x: o.x, y: c[1], r: 180, o });
      for (const p of G.P)
        if (p.team === o.team && !p.dead && Math.hypot(p.x - o.x, cy(p) - c[1]) < 185 && p.hp < p.max) {
          const h = Math.min(p.max * 0.17, p.max - p.hp);
          p.hp += h;
          if (o.own !== p) earn(o.own, 'mend', h / p.max);
          emit('mend', { x: p.x, y: p.y - 80, n: Math.round(h), p });
        }
    }
    if (o.sen === 'frost')
      for (const p of G.P)
        if (p.team !== o.team && !p.dead && Math.hypot(p.x - o.x, cy(p) - o.y + 50) < 150) p.slow = Math.max(p.slow, 1);
    if (o.sen === 'stun' && o.t > 5) {
      o.t = 0;
      for (const d of [-1, 1])
        shoot({ x: o.x, y: o.y - 26, ox: o.x, oy: o.y - 26, vx: d * 137, vy: -342, p: o.own, dmg: 0, t: 10 });
    }
    if (o.sen === 'fire') {
      o.a += 0.37 * dt;
      const ax = Math.cos(o.a) * 171,
        ay = Math.sin(o.a) * 171;
      for (const p of G.P)
        if (p.team !== o.team && !p.dead) {
          const px = p.x - o.x,
            py = cy(p) - o.y,
            t = clamp((px * ax + py * ay) / (171 * 171), -1, 1),
            k = p.i + p.team * 3;
          if (Math.hypot(px - ax * t, py - ay * t) < 24 && !((o.icd[k] || 0) > G.t)) {
            o.icd[k] = G.t + 0.25;
            hit(p, 128, o.own, 0, 0, true);
            emit('burn', { x: p.x, y: cy(p) });
          }
        }
    }
  }
}
function power(p) {
  if (G.cl || p.orb < need(p)) return;
  p.orb = 0;
  const k = POW[p.load[p.cls][3]][0];
  if (k === 'charge') p.chg = 4;
  else if (k === 'aid') addF('hf', p, p.x, cy(p));
  else addF('inf', p, p.x, cy(p));
  emit('power', { x: p.x, y: p.y, p, w: k });
}
function die(v, src) {
  v.dead = T.RESPAWN;
  v.d++;
  v.hp = 0;
  v.stk = v.streak;
  v.streak = 0;
  v.pull = null;
  v.by = src && src !== v ? src : null;
  const s = v.by;
  earn(v, 'die');
  if (v.cr) {
    let sum = 0;
    for (const q of v.cr.values()) sum += q.n;
    if (sum > 0) for (const [q, w] of v.cr) earn(q, 'share', w.n / sum);
  }
  if (s && s.pt !== undefined) {
    earn(s, 'last');
    if (v.stk >= 3) earn(s, 'shut');
    if (G.P.some((q) => q !== s && q.team === s.team && !q.dead && q.hp < q.max * 0.35 && G.t - (q.cr?.get(v)?.t ?? -9) < 3)) earn(s, 'save');
  }
  if (s) for (const q of G.P) if (q !== s && q.team === s.team && !v.cr?.has(q) && G.t - (v.hits[q.team * 3 + q.i] ?? -9) < 6) earn(q, 'help');
  v.cr = null;
  emit('die', { x: v.x, y: cy(v), v, src: s });
  orbs(v.x, cy(v), Math.min(12, 3 + (v.stk || 0)));
  if (G.mode === 'tdm') G.score[1 - v.team]++;
  if (s) {
    if (kit(s, 0) === 'cold') s.cd = 0;
    s.k++;
    s.streak++;
    s.multi = G.t - s.mt < 5 ? s.multi + 1 : 1;
    s.mt = G.t;
    for (const q of G.P) if (q !== s && q.team === s.team && G.t - (v.hits[q.team * 3 + q.i] ?? -9) < 6) q.a++;
    let m = '';
    if (!G.first) {
      G.first = true;
      m = 'drew first blood!';
    } else if (s.multi === 2) m = 'double kill!';
    else if (s.multi === 3) m = 'triple kill!';
    else if (s.multi > 3) m = 'mayhem!';
    else if (s.streak === 3) m = 'is on a killing spree!';
    else if (s.streak === 5) m = 'is dominating!';
    else if (s.streak === 7) m = 'is godlike!';
    if (m) emit('say', { p: s, m });
  }
  v.hits = {};
  if (G.mode === 'tdm') checkWin(1 - v.team);
}
const goal = () => (G.mode === 'koth' ? T.HILL : T.GOAL);
function checkWin(w) {
  /* the last call: one kill to go in a deathmatch, ten points to go on the hill */
  if (G.score[w] === goal() - (G.mode === 'koth' ? 10 : 1) && !G.mp[w]) {
    G.mp[w] = 1;
    emit('mp', { team: w });
  }
  if (G.score[w] >= goal() && G.state === 'play') finish();
}
/* King of the Hill: hold the middle alone to take it, then it pays a point a second. The last point needs your feet on it */
function hill(dt) {
  const Z = G.Z,
    n = [0, 0];
  for (const p of G.P) if (inHill(p)) n[p.team]++;
  Z.con = n[0] > 0 && n[1] > 0;
  const w = n[0] && !n[1] ? 0 : n[1] && !n[0] ? 1 : -1;
  if (w >= 0 && w !== Z.own) {
    if (Z.by !== w) {
      Z.by = w;
      Z.pr = 0;
    }
    Z.pr += (dt / T.CAPT) * (1 + 0.35 * (n[w] - 1));
    if (Z.pr >= 1) {
      Z.own = w;
      Z.pr = 0;
      Z.by = -1;
      Z.ac = 0;
      emit('cap', { team: w, x: CX, y: HY - 70 });
    }
  } else if (!Z.con && w < 0) Z.pr = Math.max(0, Z.pr - dt / T.CAPT);
  else if (w === Z.own) Z.pr = 0;
  if (Z.own >= 0) {
    Z.ac += dt;
    if (Z.ac >= 1) {
      Z.ac -= 1;
      const o = Z.own;
      if (G.score[o] < T.HILL - 1 || (n[o] > 0 && !n[1 - o])) {
        G.score[o]++;
        checkWin(o);
      }
    }
  }
}
function finish() {
  G.state = 'end';
  G.slow = 1.8;
  emit('end', { win: G.score[0] === G.score[1] ? -1 : G.score[0] > G.score[1] ? 0 : 1 });
}
function barrel(b, dmg, src) {
  if (G.cl || b.t > 0) return;
  b.hp -= dmg;
  if (b.hp <= 0) {
    b.t = 25;
    b.hp = 120;
    emit('barrel', { x: b.x, y: b.y });
    boom(b.x, b.y - 24, src, 125, 400, 1.25);
  }
}
function boom(x, y, src, r, dmg, push = 1) {
  for (const b of BAR) if (b.t <= 0 && Math.hypot(b.x - x, b.y - 23 - y) < r + 14) barrel(b, dmg, src);
  for (const o of [...G.S]) if (o.team !== src.team && Math.hypot(o.x - x, o.y - y) < r + 16) hitS(o, Math.round(dmg * 0.7), src);
  emit('boom', { x, y, r });
  for (const v of G.P) {
    if (v.dead || v.team === src.team) continue;
    const dx = v.x - x,
      dy = cy(v) - y,
      d = Math.hypot(dx, dy);
    if (d < r + 22) {
      const f = 1 - 0.6 * clamp((d - 20) / r, 0, 1);
      hit(v, Math.round(dmg * f), src, Math.sign(dx || 1) * 330 * f * push, -240 * f * push, true);
    }
  }
}
const muzzle = (p) => {
  const s = C(p).mz,
    oy = p.y - C(p).my;
  return [p.x + Math.cos(p.ang) * s, oy + Math.sin(p.ang) * s];
};
const shoulder = (p) => [p.x, p.y - C(p).my];
/* angle that lands an arrow on a point */
const arrowV = (ch) => 855 * (1 + 0.75 * ch),
  AG = 1453,
  DRAG = 1453;
/* where an arrow is after t seconds */
function arrowAt(a, v, t) {
  const ca = Math.cos(a),
    sa = Math.sin(a),
    t1 = Math.max(0, (v - 342) / DRAG),
    q = Math.min(t, t1),
    d = v * q - 0.5 * DRAG * q * q + 342 * Math.max(0, t - t1);
  return [ca * d, sa * d + 0.5 * AG * t * t];
}
function lob(dx, dy, v) {
  const R = dx >= 0,
    x = Math.abs(dx);
  let b = null,
    bd = 1e9;
  const f = (a) => {
    let m = 1e9;
    for (let t = 0.04; t < 1.2; t += 0.04) {
      const p = arrowAt(a, v, t),
        d = Math.hypot(p[0] - x, p[1] - dy);
      if (d < m) m = d;
    }
    return m;
  };
  for (let a = -1.04; a <= 1.04; a += 0.08) {
    const d = f(a);
    if (d < bd) {
      bd = d;
      b = a;
    }
  }
  for (const q of [-0.04, 0.04, -0.02, 0.02]) {
    const d = f(b + q);
    if (d < bd) {
      bd = d;
      b += q;
    }
  }
  return bd > 70 ? null : R ? b : Math.PI - b;
}
/* a gun points at most 60 degrees up or down, an ability 45 */
const lim = (a, m) => {
  const R = Math.cos(a) >= 0,
    e = Math.asin(clamp(Math.sin(a), -1, 1)),
    q = clamp(e, -m, m);
  return R ? q : Math.PI - q;
};
function nearest(p, max = 700, los = true) {
  let b = null,
    bd = max;
  for (const q of G.P) {
    if (q.team === p.team || q.dead || q.inv > 0) continue;
    const d = Math.hypot(q.x - p.x, q.y - p.y);
    if (q.gh > 0 && d > 110) continue;
    if (d < bd && (!los || !blocked(p.x, cy(p), q.x, cy(q)))) {
      bd = d;
      b = q;
    }
  }
  return b;
}
function autoAim(p, ch, ab) {
  if (!p.bot) return (p.in.mx || p.face) > 0 ? 0 : Math.PI;
  const q = nearest(p);
  if (!q) return p.face > 0 ? -0.02 : Math.PI + 0.02;
  const [sx, sy] = shoulder(p),
    B = C(p).t === 'bow',
    v = B ? (ab ? 700 : arrowV(ch)) : ab ? 700 : C(p).spd,
    t = Math.hypot(q.x - p.x, q.y - p.y) / v,
    dx = q.x + q.vx * t * 0.7 - sx,
    dy = cy(q) + (q.g ? 0 : q.vy * t * 0.5) - sy;
  return B && !ab ? (lob(dx, dy, v) ?? Math.atan2(dy, dx)) : Math.atan2(dy, dx);
}
function control(p, dt) {
  const n = p.in,
    c = CLS[p.cls];
  if (p.stun > 0) {
    p.stun -= dt;
    Object.assign(n, { mx: 0, fire: false, jump: false, dash: 0, abil: false, sen: false, pow: false, drop: false });
    p.was = false;
    p.ch = 0;
  }
  const pk = kit(p, 0),
    co = DCOST[pk],
    sN = stamN(p),
    wd = (p.chg > 0 ? 1.6 : 1) * (p.amb > 0 ? 1.6 : 1),
    sp =
      c.run *
      (p.haste > 0 ? 1.35 : 1) *
      (p.chg > 0 ? 1.75 : 1) *
      (p.slow > 0 ? 0.55 : 1) *
      (n.fire && (p.ch > 0 || c.auto) ? c.fs : 1) *
      (pk === 'legs' ? 1.15 : 1);
  if (!p.net) {
    if (n.jump) {
      p.jb = 0.12;
      n.jump = false;
    }
    if (n.dash && p.st >= co && p.dt <= 0) {
      p.dn = (p.dn || 0) + 1;
      p.dt = T.DASH_T;
      p.d0 = p.dt;
      p.leap = 0;
      p.dd = n.dash;
      p.st -= co;
      p.kdone = false;
      if (pk === 'kick') p.kf = 0.34;
      p.vy = Math.min(p.vy, 0) * 0.2;
      emit('dash', { x: p.x, y: p.y, p });
    }
    n.dash = 0;
    if (n.drop) {
      p.dropT = 0.22;
      n.drop = false;
    }
    if (p.pull) {
      const q = p.pull.p,
        dx = q.x - p.x,
        dy = cy(q) - cy(p),
        d = Math.hypot(dx, dy);
      p.pull.t -= dt;
      if (d < 46 || p.pull.t <= 0 || q.dead) {
        p.pull = null;
        p.vx *= 0.2;
        p.vy = Math.min(0, p.vy * 0.2);
      } else {
        p.vx = (dx / d) * 855;
        p.vy = (dy / d) * 855;
        p.g = false;
        p.dt = 0;
      }
    } else if (p.dt > 0) {
      const e = p.d0 - p.dt;
      p.dt -= dt;
      p.vx = p.dd * Math.max(sp, T.DASH * Math.exp(-T.DASH_K * e));
      if (e < 0.14 && !p.leap) p.vy = Math.min(p.vy, 0) * 0.6;
    } else {
      const tg = n.mx * sp,
        ac = (p.g ? 3420 : 1710) * dt;
      p.vx =
        Math.abs(p.vx) > sp * 1.05 && !p.g ? p.vx * (1 - 1.6 * dt) + Math.sign(tg) * ac * 0.2 : p.vx + clamp(tg - p.vx, -ac, ac);
    }
  }
  p.st = Math.min(sN, p.st + dt / c.sr);
  p.amb = Math.max(0, p.amb - dt);
  if (pk === 'build') {
    if (!G.S.some((o) => o.own === p)) p.scd = Math.max(0, p.scd - dt * 10);
  } else p.scd = Math.max(0, p.scd - dt);
  p.chg = Math.max(0, p.chg - dt);
  p.iron = Math.max(0, p.iron - dt);
  if (p.bubT > 0) {
    p.bubT -= dt;
    if (p.bubT <= 0) p.bub = 0;
  }
  if (n.sen) {
    n.sen = false;
    plant(p);
  }
  if (n.pow) {
    n.pow = false;
    power(p);
  }
  if (!p.net && p.jb > 0) {
    p.jb -= dt;
    if (p.g || p.coy > 0) {
      p.vy = -T.J1;
      p.g = false;
      p.coy = 0;
      p.air = 1;
      p.fj = 1;
      p.ft = 0;
      p.jb = 0;
      emit('jump', { x: p.x, y: p.y, p });
    } else if (p.air > 0) {
      p.vy = -T.J2;
      p.air--;
      p.fj = 2;
      p.ft = 0;
      p.jb = 0;
      emit('jump2', { x: p.x, y: p.y, p });
    }
  }
  /* weapon */
  p.wcd -= dt;
  p.cd = Math.max(0, p.cd - dt);
  p.rec *= 1 - 10 * dt;
  if (n.aim !== null) p.ang = lim(n.aim, 1.047);
  else if (n.fire || n.rel) p.ang = lim(autoAim(p, p.ch), 1.047);
  else if (n.abilAim !== null) p.ang = lim(n.abilAim, 0.785);
  else {
    const f = n.mx || p.face;
    p.ang = f > 0 ? 0 : Math.PI;
  }
  const aiming = n.aim !== null || n.fire || n.abilAim !== null;
  p.face = aiming ? (Math.cos(p.ang) >= 0 ? 1 : -1) : n.mx || p.face;
  if (c.auto) {
    p.spin = clamp(p.spin + (n.fire ? dt / (c.t === 'gun' ? 0.05 : 0.03) : -dt / 0.5), 0, 1);
    if (n.fire && p.spin >= 1 && p.wcd <= 0) {
      p.wcd = Math.max(p.wcd, -dt) + c.rate;
      p.rec = 1;
      unhide(p);
      burst(p, wd);
    }
  } else {
    if (n.fire && p.wcd <= 0) p.ch = Math.min(1, p.ch + dt / c.draw);
    if (!n.fire && p.was) {
      if (p.wcd <= 0) {
        const a = lim(n.relAim ?? autoAim(p, p.ch), 1.047),
          B = c.t === 'bow',
          v = B ? arrowV(p.ch) : c.spd;
        const hid = p.gh > 0;
        unhide(p);
        const w2 = hid ? wd * 1.6 : wd;
        p.ang = a;
        p.face = Math.cos(a) >= 0 ? 1 : -1;
        const [mx, my] = muzzle(p);
        if (c.t === 'shot') cone(p, Math.round(c.dmg * w2));
        else
          shoot({
            x: mx,
            y: my,
            ox: shoulder(p)[0],
            oy: shoulder(p)[1],
            vx: Math.cos(a) * v,
            vy: Math.sin(a) * v,
            p,
            dmg: Math.round(lerp(c.low, c.dmg, p.ch) * w2),
            t: B ? 1 : 9,
          });
        p.wcd = c.rate;
        p.rec = 1;
        p.shotA = a;
        p.shotT = 0.22;
        p.sn = (p.sn || 0) + 1;
        p.sa = a;
        p.sc = p.ch;
        if (c.t !== 'shot') emit(B ? 'bow' : 'crack', { x: mx, y: my, p, ch: p.ch, a });
      }
      p.ch = 0;
    }
    p.was = (n.fire && p.wcd <= 0) || (n.fire && p.was);
  }
  if (p.shotT > 0) {
    p.shotT -= dt;
    p.ang = p.shotA;
    p.face = Math.cos(p.ang) >= 0 ? 1 : -1;
  }
  if (n.abil) {
    n.abil = false;
    const k = kit(p, 1),
      bc = k === 'blink' ? G.B.find((b) => b.t === 12 && b.p === p) : null;
    if (bc) {
      G.B.splice(G.B.indexOf(bc), 1);
      p.cd = ACD.blink;
      p.an = (p.an || 0) + 1;
      p.aa = null;
      jumpTo(p, bc);
    } else if (p.cd <= 0) {
      p.cd = k === 'blink' ? 0.3 : ACD[k];
      p.an = (p.an || 0) + 1;
      p.aa = n.abilRel ?? null;
      if (k !== 'ghost') p.gh = 0;
      if (G.cl && ['stim', 'storm', 'burn', 'feed', 'ghost'].includes(k)) return;
      if (k === 'stim') {
        p.haste = 4;
        p.hot = 1.45;
        p.hotT = 0;
        emit('stim', { x: p.x, y: p.y, p, n: 0 });
      } else if (k === 'ghost') {
        p.gh = 5;
        emit('ghost', { x: p.x, y: p.y, p });
      } else if (k === 'feed') {
        p.iron = 2;
        emit('bubble', { x: p.x, y: p.y, p });
      } else if (k === 'storm' || k === 'burn') addF(k, p, p.x, cy(p));
      else {
        let a = n.abilRel ?? null;
        if (a === null) {
          const q = p.bot ? nearest(p, 800) : null;
          a = q ? Math.atan2(cy(q) - shoulder(p)[1], q.x - p.x) : p.face > 0 ? 0 : Math.PI;
        }
        a = lim(a, 0.785);
        p.ang = a;
        const [mx, my] = muzzle(p),
          sh = shoulder(p),
          one = (v, up, t, d) =>
            shoot({
              x: mx,
              y: my,
              ox: sh[0],
              oy: sh[1],
              vx: Math.cos(a) * v,
              vy: Math.sin(a) * v - up,
              p,
              dmg: Math.round(d * wd),
              t,
            });
        if (k === 'rocket') one(70, 0, 4, 88);
        else if (k === 'can') one(428, 171, 7, 0);
        else if (k === 'vort') one(342, 171, 6, 0);
        else if (k === 'blink') one(600, 171, 12, 75);
        else if (k === 'hook') one(855, 0, 11, 62);
        else if (k === 'saw') addF('saw', p, mx, my, Math.cos(a) >= 0 ? 290 : -290);
        else if (k === 'trap') {
          for (let i = G.B.length; i--;) if (G.B[i].t === 8 && G.B[i].p === p) G.B.splice(i, 1);
          shoot({ x: p.x, y: p.y - 14, ox: p.x, oy: p.y - 14, vx: 0, vy: 0, p, dmg: 0, t: 8 });
        }
        p.shotA = a;
        p.shotT = 0.25;
        p.rec = 1;
        p.aa = a;
        emit(k === 'hook' ? 'hook' : k === 'rocket' || k === 'blink' ? 'rocket' : 'toss', { x: mx, y: my, p });
      }
    }
  }
}
/* the blink rocket: move to where it stuck, but never into a wall */
function jumpTo(p, b) {
  const w = C(p).w,
    h = C(p).h,
    x0 = p.x,
    y0 = p.y;
  for (const [ox, oy] of [
    [0, 30],
    [0, -1],
    [0, 4],
    [0, h + 4],
    [-22, 30],
    [22, 30],
    [-22, 4],
    [22, 4],
    [-22, h],
    [22, h],
    [-44, 30],
    [44, 30],
    [-26, -1],
    [26, -1],
  ]) {
    const X = clamp(b.x + ox, 86, W - 86),
      Y = clamp(b.y + oy, -300, FAN - 12);
    if (SOLID.some((r) => X + w > r.x && X - w < r.x + r.w && Y > r.y + 0.5 && Y - h < r.y + r.h)) continue;
    if (!p.net) {
      p.x = X;
      p.y = Y;
      p.vy = 0;
      p.vx *= 0.3;
      p.g = false;
      p.air = 1;
      p.fj = 0;
    }
    for (const v of G.P)
      if (v.team !== p.team && !v.dead && Math.hypot(v.x - X, cy(v) - (Y - 35)) < 55) hit(v, b.dmg, p, 0, -120, true);
    emit('blink', { x: x0, y: y0, x2: X, y2: Y, p });
    return;
  }
}
/* one trigger pull of the weapons that keep firing. Also used to draw other players' shots on a second phone */
function unhide(p) {
  if (p.gh > 0) {
    p.gh = 0;
    p.amb = 0.6;
  }
}
/* the shotgun: one blast in a short cone. It hits everyone inside, once, and walls stop it */
function cone(p, dmg) {
  const [x, y] = shoulder(p),
    ca = Math.cos(p.ang),
    sa = Math.sin(p.ang),
    L = C(p).range + C(p).mz * 0.6,
    ins = (px, py, r) => {
      const dx = px - x,
        dy = py - y,
        d = dx * ca + dy * sa,
        o = Math.abs(-dx * sa + dy * ca);
      return d > -12 && d < L + r && o < 6 + Math.max(0, d) * 0.34 + r && !blocked(x, y, px, py);
    };
  for (const v of G.P) if (v.team !== p.team && !v.dead && ins(v.x, cy(v), 20)) hit(v, dmg, p, ca * 60, 0, true);
  for (const o of [...G.S]) if (o.team !== p.team && ins(o.x, o.y - 4, 14)) hitS(o, dmg, p);
  burst(p, 0);
}
function burst(p, wd, quiet) {
  const c = C(p),
    [x, y] = muzzle(p),
    s = shoulder(p),
    n = c.t === 'shot' ? 7 : 1;
  let a0 = p.ang;
  for (let i = 0; i < n; i++) {
    const a = p.ang + (n > 1 ? ((i - 3) * c.sway) / 3 + rnd(-0.02, 0.02) : rnd(-c.sway, c.sway)),
      v = c.spd * (n > 1 ? rnd(0.92, 1.06) : 1);
    if (!i) a0 = a;
    shoot({
      x,
      y,
      ox: s[0],
      oy: s[1],
      vx: Math.cos(a) * v + (c.t === 'gun' ? p.vx : 0),
      vy: Math.sin(a) * v,
      g: 0,
      life: c.range / v,
      p,
      dmg: Math.round(c.dmg * (wd || 1)),
      t: c.t === 'flame' ? 5 : 0,
      l0: c.range / v,
      vis: n > 1,
    });
  }
  emit(c.t === 'gun' ? 'gun' : c.t, { x, y, a: n > 1 ? p.ang : a0, p });
}
/* how each kind of shot flies: g pulls it down, dr slows it, ac speeds it up */
const PH = {
  1: { g: AG, dr: DRAG, l: 1.2 },
  4: { ac: 684, l: 1.8 },
  6: { g: 513, l: 5 },
  7: { g: 513, l: 4 },
  8: { g: 1200, l: 12.6 },
  9: { l: 547 / 1026 },
  10: { g: 684, l: 2.4 },
  11: { l: 0.52 },
  12: { g: 513, l: 15 },
};
/* how far a weapon reaches in this arena */
const reach = (c) => (c.t === 'rifle' && MAPS[MAP].reach) || c.range;
function shoot(b) {
  const q = PH[b.t];
  if (q) {
    b.g = q.g || 0;
    b.life = b.t === 9 ? reach({ t: 'rifle', range: 547 }) / 1026 : q.l;
    const v = Math.hypot(b.vx, b.vy) || 1;
    b.dr = q.dr || 0;
    b.dx = b.vx / v;
    b.dy = b.vy / v;
    b.sp = v;
    b.ac = q.ac || 0;
  }
  G.B.push(b);
  b.px = b.ox;
  b.py = b.oy;
  if (b.t > 0 && b.t !== 5) emit('shot', { b, p: b.p });
}
function move(p, dt) {
  const c = CLS[p.cls];
  if (p.vy > 0 && !p.g) p.ft = (p.ft || 0) + dt;
  else p.ft = 0;
  p.vy = Math.min(
    T.VMAX,
    p.vy +
      (p.lau > 0
        ? 1000
        : p.vy <= 0 || !p.fj
          ? T.GR
          : p.fj === 2
            ? lerp(T.G2, T.GR, Math.min(1, p.ft / T.F2))
            : lerp(T.G1, T.GR, Math.min(1, p.ft / T.F1))) *
        dt,
  );
  p.x += p.vx * dt;
  for (const r of SOLID)
    if (p.x + c.w > r.x && p.x - c.w < r.x + r.w && p.y > r.y + 0.5 && p.y - c.h < r.y + r.h) {
      const l = p.x + c.w - r.x,
        q = r.x + r.w - (p.x - c.w);
      if (l < q) p.x -= l;
      else p.x += q;
      p.vx = 0;
    }
  const oy = p.y;
  p.y += p.vy * dt;
  const was = p.g,
    vy = p.vy;
  p.g = false;
  for (const r of SOLID)
    if (p.x + c.w > r.x && p.x - c.w < r.x + r.w) {
      if (p.vy >= 0 && oy <= r.y + 1 && p.y >= r.y) {
        p.y = r.y;
        p.vy = 0;
        p.g = true;
      } else if (p.vy < 0 && oy - c.h >= r.y + r.h - 1 && p.y - c.h < r.y + r.h) {
        p.y = r.y + r.h + c.h;
        p.vy = 0;
      }
    }
  if (p.y < -380) {
    p.y = -380;
    p.vy = Math.max(0, p.vy);
  }
  if (p.dropT > 0) p.dropT -= dt;
  else
    for (const r of PLAT)
      if (p.vy >= 0 && p.x + c.w * 0.6 > r.x && p.x - c.w * 0.6 < r.x + r.w && oy <= r.y + 1 && p.y >= r.y) {
        p.y = r.y;
        p.vy = 0;
        p.g = true;
      }
  if (p.g) {
    if (!was && vy > 250) emit('land', { x: p.x, y: p.y, p });
    p.air = 1;
    p.fj = 0;
    p.coy = 0.3;
    p.ph += ((Math.abs(p.vx) * dt) / (c.big ? 31 : 33)) * (Math.sign(p.vx) === p.face || !p.vx ? 1 : -1);
  } else p.coy -= dt;
  if (PIT && p.y > FAN - 6 && p.vy > 0 && Math.abs(p.x - CX) < 200) {
    p.y = FAN - 6;
    p.vy = -1255;
    p.air = 1;
    p.fj = 0;
    p.g = false;
    p.lau = 0.9;
    emit('fan', { x: p.x, y: FAN, p });
  }
  if (p.lau > 0) p.lau -= dt;
}
/* ---------- bots ---------- */
const perches = () => {
  if (!PER) {
    PER = [];
    const hy = SURF[HILL].y - 40;
    SURF.forEach((s, i) => {
      for (const x of stand(s, 26)) {
        const d = Math.hypot(x - CX, s.y - 40 - hy);
        if (i !== HILL && d > 190 && d < 470 && !blocked(x, s.y - 40, CX, hy)) PER.push([x, s.y, i]);
      }
    });
  }
  return PER;
};
const pile = (p, e) => {
  let k = 0;
  for (const o of G.P) if (o !== p && o.team === p.team && !o.dead && o.bot && o.ai.q === e) k++;
  return k >= 1;
};
/* the one who has him in his sights from further away than he can shoot himself */
const sniped = (p, c) => {
  let b = null,
    bd = 1e9;
  for (const e of G.P) {
    if (e.team === p.team || e.dead || e.gh > 0) continue;
    const d = Math.hypot(e.x - p.x, e.y - p.y);
    if (d > c.range + 60 && d < Math.min(reach(CLS[e.cls]), 900) + 30 && d < bd && !blocked(e.x, cy(e), p.x, cy(p))) {
      bd = d;
      b = e;
    }
  }
  return b;
};
/* bots lead and drop perfectly, people do not: bot archers and snipers get a shakier hand instead of weaker weapons */
const BE = { gun: 0.9, bow: 0.65, flame: 1.5, shot: 1.9, smg: 0.55, rifle: 0.45 },
  BP = { gun: 0, bow: 0, flame: 0.42, shot: 0.85, smg: 0, rifle: 0 };
const aimE = (p) => lerp(0.34, 0.06, p.sk),
  /* how quick they think. Easy bots shoot badly, but they are not slow in the head: nobody goes under this */
  wit = (p) => Math.max(p.sk, 0.34),
  reactE = (p) => lerp(1.15, 0.28, wit(p)),
  SEEX = 600,
  SEEY = 330;
function under(p) {
  let b = -1,
    bd = 1e9;
  SURF.forEach((s, i) => {
    if (p.x > s.x1 - (p.g ? 16 : 3) && p.x < s.x2 + (p.g ? 16 : 3) && s.y >= p.y - 3 && s.y - p.y < bd) {
      bd = s.y - p.y;
      b = i;
    }
  });
  return b;
}
function bot(p, dt) {
  const n = p.in,
    a = p.ai,
    c = CLS[p.cls];
  a.t -= dt;
  a.jt -= dt;
  a.wob += dt;
  a.br = Math.max(0, (a.br || 0) - dt * (a.los && a.dist < c.range && a.dist < 260 ? 2 : 1));
  if (a.q && a.q.dead && !a.q.sen) a.br = Math.max(a.br, rnd(1.3, 2.6));
  if (p.was || n.fire) {
    a.fa = (a.fa || 0) + dt;
    if (a.fa > (a.fl || (a.fl = rnd(1.8, 3.2)))) {
      a.fa = 0;
      a.fl = 0;
      a.br = rnd(1, 1.8) * (1.3 - 0.6 * wit(p));
    }
  } else a.fa = Math.max(0, (a.fa || 0) - dt * 0.5);
  const cur = under(p);
  let q = a.q && !a.q.dead ? a.q : null;
  if (a.t <= 0) {
    a.t = rnd(0.18, 0.34);
    let bs = 1e9;
    q = null;
    for (const e of G.P) {
      if (e.team === p.team || e.dead) continue;
      if (e.gh > 0 && Math.hypot(e.x - p.x, e.y - p.y) > 110) continue;
      let cr = 0;
      if (p.team && e.hum) for (const o of G.P) if (o !== p && o.team === p.team && !o.dead && o.bot && o.ai.q === e) cr++;
      const d =
        Math.hypot(e.x - p.x, (e.y - p.y) * 1.4) +
        (cr > (p.sk > 0.7 ? 1 : 0) ? 700 : 0) +
        (pile(p, e) ? 420 : 0) +
        (e.inv > 0 ? 500 : 0) +
        (blocked(p.x, cy(p), e.x, cy(e)) ? 260 : 0) -
        (p.by === e ? 120 : 0) -
        (a.q === e ? 90 : 0) -
        160 * (1 - e.hp / e.max);
      if (d < bs) {
        bs = d;
        q = e;
      }
    }
    if (!q || bs > 430)
      for (const o of G.S)
        if (o.team !== p.team) {
          const d = Math.hypot(o.x - p.x, o.y - p.y);
          if (d < 360 && d < bs && !blocked(p.x, cy(p), o.x, o.y - 18, o.spot.r)) {
            bs = d;
            q = o;
          }
        }
    a.q = q;
    a.los =
      q &&
      Math.abs(q.x - p.x) < SEEX * (MAPS[MAP].sight || 1) &&
      Math.abs(q.y - p.y) < SEEY * (MAPS[MAP].sight || 1) &&
      !(q.gh > 0 && Math.hypot(q.x - p.x, q.y - p.y) > 110) &&
      !blocked(p.x, cy(p), q.x, q.sen ? q.y - 18 : cy(q), q.sen ? q.spot.r : null);
    a.dist = q ? Math.hypot(q.x - p.x, q.y - p.y) : 1e9;
    const far = MAPS[MAP].long && c.want > 300,
      want = far ? 600 : c.want;
    let gx = null,
      gs = -1;
    a.heal = false;
    if (p.hp < p.max * 0.38) {
      let bd = 1e9;
      for (const k of PICK)
        if (k.t <= 0 && !k.k && !k.off) {
          const d = Math.hypot(k.x - p.x, k.y - p.y);
          if (d < bd && d < 850) {
            bd = d;
            gx = k.x;
            gs = SURF.findIndex((s) => k.x > s.x1 && k.x < s.x2 && Math.abs(s.y - k.y - 24) < 2);
            a.heal = true;
          }
        }
    } else if (p.orb < need(p) && !a.los && (a.greed ?? (a.greed = rnd())) < 0.8) {
      let bd = 900;
      for (const k of PICK)
        if (k.t <= 0 && k.k && !k.off) {
          const d = Math.hypot(k.x - p.x, k.y - p.y) - (k.k === 2 ? 250 : 0);
          if (d < bd) {
            bd = d;
            gx = k.x;
            gs = SURF.findIndex((s) => k.x > s.x1 && k.x < s.x2 && Math.abs(s.y - k.y - 30) < 2);
            a.heal = true;
          }
        }
    }
    a.perch = false;
    if (gs < 0 && q) {
      const see = (x, y) => !blocked(x, y - 40, q.x, q.sen ? q.y - 18 : cy(q));
      if (p.hp > p.max * 0.62) a.hide = 0;
      else if (p.hp < p.max * 0.4 && !a.hide) {
        a.hide = rnd() < 0.45 + p.sk * 0.45 ? 1 : 2;
        a.hx = null;
        a.ran = 0;
      }
      /* hiding, but you can see him: no use standing there. Once he runs for other cover, the next time he turns round and fights */
      if (a.hide === 1 && a.los && !q.sen && a.dist < 460 && a.hx !== null && !a.path.length) {
        a.br = 0;
        a.fa = 0;
        a.hx = null;
        if (++a.ran > 1 || a.dist < 150) a.hide = 2;
      }
      if (
        a.hide === 1 &&
        !q.sen &&
        !(G.mode === 'koth' && inHill(p) && G.P.every((o) => o === p || o.team !== p.team || !inHill(o)))
      ) {
        if (a.hx === null || rnd() < 0.12) {
          let bd = 1e9;
          a.hx = null;
          SURF.forEach((s, i) => {
            for (const x of stand(s, 24)) {
              const d = Math.hypot(x - p.x, (s.y - p.y) * 1.3),
                e = Math.hypot(x - q.x, s.y - q.y);
              if (d < 700 && e > Math.min(300, a.dist * 0.9) && !see(x, s.y) && d - e * 0.6 < bd) {
                bd = d - e * 0.6;
                a.hx = x;
                a.hs = i;
              }
            }
          });
        }
        if (a.hx !== null) {
          gs = a.hs;
          gx = a.hx;
          a.heal = true;
        }
      }
      if (gs < 0 && !a.los && p.orb < need(p)) {
        let bd = 330;
        for (const o of G.O) {
          const d = Math.hypot(o.x - p.x, o.y - p.y);
          if (d < bd && Math.abs(o.vy) < 60) {
            const i = under({ x: o.x, y: o.y, g: false });
            if (i >= 0) {
              bd = d;
              gx = o.x;
              gs = i;
              a.heal = true;
            }
          }
        }
      }
      /* somebody with a longer gun has him in sight and he cannot answer: run for the next cover on the way there, wait a moment, go on */
      if (gs < 0 && !far && G.t > (a.cw || 0) && !(G.mode === 'koth' && inHill(p))) {
        const e = sniped(p, c);
        if (e) {
          if (!a.cs || a.cs.e !== e || G.t > a.cs.t) {
            let bd = 1e9,
              b = null;
            for (const [x, y, i] of COVER) {
              const d = Math.hypot(x - p.x, (y - p.y) * 1.4),
                go = Math.hypot(e.x - p.x, e.y - p.y) - Math.hypot(e.x - x, e.y - y);
              if (d > 30 && d < 520 && go > 40 && d - go * 0.8 < bd && blocked(e.x, cy(e), x, y - c.h * 0.55)) {
                bd = d - go * 0.8;
                b = { x, i, e, t: G.t + 3.2 };
              }
            }
            a.cs = b;
          }
          if (a.cs) {
            gs = a.cs.i;
            gx = a.cs.x;
            a.heal = true;
          }
        } else if (a.cs && Math.abs(p.x - a.cs.x) < 30) {
          /* behind it: catch your breath, then the next stretch */
          a.cw = G.t + rnd(0.9, 1.8);
          a.br = Math.max(a.br, rnd(0.25, 0.7));
          a.cs = null;
        }
      }
      /* the long arena: somebody gets close, so he falls back to the next spot with a clear line, never past the enemy */
      if (gs < 0 && far && a.los && !q.sen && a.dist < 330 && !(G.mode === 'koth' && inHill(p))) {
        let bd = 1e9;
        SURF.forEach((s, i) => {
          for (const x of stand(s, 26)) {
            const e = Math.hypot(x - q.x, s.y - q.y),
              d = Math.hypot(x - p.x, (s.y - p.y) * 1.4) + ((x - p.x) * (q.x - p.x) > 0 ? 500 : 0) - Math.min(e, 520) * 0.7 + (see(x, s.y) ? 0 : 120) + (s.y > 600 ? 350 : 0);
            if (e > a.dist + 90 && e > 300 && d < bd) {
              bd = d;
              gx = x;
              gs = i;
            }
          }
        });
        if (gs >= 0) a.heal = true;
      }
      if (gs < 0 && G.mode === 'tdm' && !a.los && c.want > 300 && !q.sen) {
        let bd = 1e9;
        SURF.forEach((s, i) => {
          for (const x of stand(s, 26)) {
            const e = Math.hypot(x - q.x, s.y - q.y),
              d = Math.hypot(x - p.x, (s.y - p.y) * 1.4) + (far && s.y > 600 ? 450 : 0);
            if (e > (far ? 330 : 200) && e < (far ? 720 : 500) && d < bd && see(x, s.y)) {
              bd = d;
              gx = x;
              gs = i;
            }
          }
        });
        if (gs >= 0) a.heal = true;
      }
    }
    if (
      gs < 0 &&
      G.mode === 'koth' &&
      c.want > 300 &&
      !inHill(p) &&
      (G.P.some((o) => o !== p && o.team === p.team && inHill(o)) ||
        (G.Z.own === p.team && !G.P.some((o) => o.team !== p.team && inHill(o))))
    ) {
      let bd = 1e9;
      for (const k of perches()) {
        const d =
          Math.hypot(k[0] - p.x, (k[1] - p.y) * 1.3) +
          (G.P.some((o) => o !== p && o.team === p.team && !o.dead && Math.hypot(o.x - k[0], o.y - k[1]) < 90) ? 300 : 0) +
          (k[0] < CX !== (p.team === 0) ? 260 : 0);
        if (d < bd) {
          bd = d;
          gx = k[0];
          gs = k[2];
        }
      }
      if (gs >= 0) {
        a.heal = true;
        a.perch = true;
      }
    }
    if (
      gs < 0 &&
      G.mode === 'koth' &&
      !inHill(p) &&
      (p.i !== 1 || G.Z.own !== p.team || rnd() < 0.3) &&
      !(a.los && a.dist < 170)
    ) {
      gs = HILL;
      gx = CX + (p.i - 1) * 60;
      a.heal = true;
    }
    if (q && (a.los || a.eq !== q || G.t > a.et)) {
      a.eq = q;
      a.ex = q.x;
      a.ey = q.y;
      a.et = G.t + rnd(2.2, 4.2) * (1.35 - 0.5 * p.sk);
    }
    if (gs < 0 && q && !(G.mode === 'koth' && (inHill(p) || a.perch)) && !(a.los && a.dist < want * 1.25)) {
      gs = under({ x: a.ex, y: a.ey, g: false });
      gx = a.ex;
    }
    /* nobody follows an enemy down into the toxic */
    if (gs >= 0 && SURF[gs].bad) gs = -1;
    /* and whoever is in it takes the nearest way out */
    if (cur >= 0 && SURF[cur].bad && p.g) {
      let bd = 1e9;
      for (const [j] of EDGE[cur]) {
        const s = SURF[j],
          d = Math.max(0, s.x1 - p.x, p.x - s.x2);
        if (d < bd) {
          bd = d;
          gs = j;
          gx = clamp(p.x, s.x1 + 26, s.x2 - 26);
        }
      }
    }
    /* he has been trying to get there for a while and it does not work: forget that place for some seconds and do something else */
    if (gs < 0 || cur < 0 || cur === gs) a.want = null;
    else if (!a.want || a.want.gs !== gs) a.want = { gs, t: G.t, d: 1e9 };
    if (a.want) {
      const r = route(cur, gs),
        d = r ? r.length : 99;
      if (d < a.want.d) {
        a.want.d = d;
        a.want.t = G.t;
      }
      if (G.t - a.want.t > 4.5) {
        a.no = { gs, t: G.t + 7 };
        a.want = null;
      }
    }
    if (a.no && G.t < a.no.t && gs >= 0 && gs === a.no.gs) {
      gs = -1;
      gx = null;
      a.heal = false;
      a.path = [];
      /* the other way to the enemy: over the neighbour that is nearest to him */
      if (q && cur >= 0 && !a.los) {
        let bd = 1e9;
        for (const [j] of EDGE[cur]) {
          const s = SURF[j],
            d = Math.hypot((s.x1 + s.x2) / 2 - q.x, s.y - q.y);
          if (j !== a.no.gs && !s.bad && !s.mv && d < bd) {
            bd = d;
            gs = j;
          }
        }
        if (gs >= 0) gx = clamp(q.x, SURF[gs].x1 + 26, SURF[gs].x2 - 26);
      }
    }
    /* he wants to go somewhere but has hardly moved for a while: whatever stands in the way, take another way for a moment */
    if (!a.sp0 || Math.abs(p.x - a.sp0.x) > 60 || Math.abs(p.y - a.sp0.y) > 160 || n.fire || p.was || p.hurt < 1 || a.br > 0 || a.hide === 1 || (!a.path.length && !a.going)) a.sp0 = { x: p.x, y: p.y, t: G.t };
    else if (G.t - a.sp0.t > 2.2 && cur >= 0) {
      const o = EDGE[cur].filter(([j]) => !SURF[j].bad && !SURF[j].mv && j !== a.path[0]);
      a.sp0 = null;
      if (o.length) a.det = { gs: o[(rnd() * o.length) | 0][0], t: G.t + 2.5 };
    }
    if (a.det) {
      if (G.t > a.det.t || cur === a.det.gs || (a.los && a.dist < c.range * 0.8)) a.det = null;
      else {
        gs = a.det.gs;
        gx = (SURF[gs].x1 + SURF[gs].x2) / 2;
        a.heal = true;
      }
    }
    a.going = gs >= 0 && gx !== null && Math.abs(gx - p.x) > 40;
    a.gx = gx;
    /* in the air nobody changes his mind (the plant stays as it was) */
    if (!(MAP && !p.g && a.path.length) && (gs !== a.goal || !a.path.length || cur !== a.last)) {
      a.goal = gs;
      a.path = gs >= 0 && cur >= 0 ? route(cur, gs) || [] : [];
      a.last = cur;
    }
    a.err = rnd(-1, 1) * aimE(p);
    if (rnd() < 0.1) a.str = -a.str;
    if (!a.los && !a.heal && a.br <= 0 && rnd() < 0.06) a.br = rnd(0.9, 2);
    if (a.los) a.see = (a.see || 0) + 0.26;
    else a.see = 0;
  }
  /* moving */
  n.mx = 0;
  const S = cur >= 0 ? SURF[cur] : null;
  const deep = cur >= 0 && SURF[cur].bad;
  let nx = a.path.length ? SURF[a.path[0]] : null;
  if (nx && S === nx && p.g) {
    a.path.shift();
    a.stuck = 0;
    nx = a.path.length ? SURF[a.path[0]] : null;
  }
  if (nx) {
    a.stuck += dt;
    if (a.stuck > 3.2) {
      a.path = [];
      a.goal = -1;
      a.stuck = 0;
      n.jump = true;
      a.str = -a.str;
    }
    const tx = clamp(p.x, nx.x1 + 22, nx.x2 - 22);
    if (p.g && S) {
      const up = S.y - nx.y,
        gap = Math.max(0, nx.x1 - S.x2, S.x1 - nx.x2);
      if (up > 4) {
        if (gap === 0) {
          if (nx.s) {
            const L = (Math.abs(p.x - nx.x1) < Math.abs(p.x - nx.x2) && S.x1 < nx.x1 - 24) || !(S.x2 > nx.x2 + 24),
              sx = L ? nx.x1 - 34 : nx.x2 + 34;
            n.mx = Math.abs(sx - p.x) > 9 ? Math.sign(sx - p.x) : 0;
            if (!n.mx || (L ? p.x > nx.x1 - 75 && p.x < nx.x1 : p.x < nx.x2 + 75 && p.x > nx.x2)) {
              n.jump = a.jt <= 0;
              a.jt = 0.3;
            }
          } else {
            n.mx = Math.abs(tx - p.x) > 6 ? Math.sign(tx - p.x) : 0;
            if (p.x > nx.x1 - 10 && p.x < nx.x2 + 10 && a.jt <= 0) {
              n.jump = true;
              a.jt = 0.3;
            }
          }
        } else {
          const d = nx.x1 > S.x2 ? 1 : -1;
          n.mx = d;
          const e = d > 0 ? S.x2 - p.x : p.x - S.x1;
          if (e < 34 && a.jt <= 0) {
            n.jump = true;
            a.jt = 0.3;
          }
        }
      } else {
        if (nx.mv) {
          n.mx = Math.abs(tx - p.x) > 10 ? Math.sign(tx - p.x) : 0;
          if (p.x > nx.x1 + 26 && p.x < nx.x2 - 26) n.drop = true;
        } else if (gap === 0 && !S.s && p.x > nx.x1 && p.x < nx.x2) {
          n.drop = true;
        } else {
          const d = gap > 0 ? (nx.x1 > S.x2 ? 1 : -1) : S.x1 > nx.x1 && (p.x - S.x1 < S.x2 - p.x || S.x2 > nx.x2) ? -1 : 1;
          n.mx = d;
          const e = d > 0 ? S.x2 - p.x : p.x - S.x1;
          if (gap > 50 && e < 30 && a.jt <= 0) {
            n.jump = true;
            a.jt = 0.3;
          }
        }
      }
    } else {
      const out = nx.s && p.y > nx.y - 2;
      if (out) {
        const L = p.x < (nx.x1 + nx.x2) / 2,
          sx = L ? nx.x1 - 22 : nx.x2 + 22;
        n.mx = Math.abs(sx - p.x) > 8 ? Math.sign(sx - p.x) : 0;
      } else n.mx = Math.abs(tx - p.x) > 8 ? Math.sign(tx - p.x) : 0;
      const lands = p.y < nx.y + 1 && p.x > nx.x1 + 4 && p.x < nx.x2 - 4;
      /* and no second jump when the place is still too far away for it: he comes down and runs on */
      const near = Math.max(0, nx.x1 - p.x, p.x - nx.x2) < 230 || deep || !S;
      if (!lands && near && p.vy > -60 && p.y > nx.y - (deep ? 60 : 14) && p.air > 0 && a.jt <= 0.05) {
        n.jump = true;
        a.jt = 0.25;
      }
    }
  } else if (S && p.g) {
    a.stuck = 0;
    if (a.heal && a.gx !== null) n.mx = Math.abs(a.gx - p.x) > 8 ? Math.sign(a.gx - p.x) : 0;
    else if (q) {
      const want = (MAPS[MAP].long && c.want > 300 ? 600 : c.want) * 0.92,
        d = (a.los ? q.x : (a.ex ?? q.x)) - p.x;
      if (!a.los && Math.abs(d) < 26) {
        n.mx = 0;
        a.et = Math.min(a.et || 0, G.t + 1.2);
      } else
        n.mx = a.los
          ? Math.abs(d) < want * 0.55
            ? -Math.sign(d)
            : Math.abs(d) > want * 1.3
              ? Math.sign(d)
              : a.str
          : Math.sign(d);
      if (rnd() < dt * (0.12 + p.sk * 0.4)) n.jump = true;
    }
    if (!a.heal && a.los) {
      if (G.t < (a.mt || 0)) n.mx = a.md;
      else if (n.mx !== a.md) {
        a.md = n.mx;
        a.mt = G.t + rnd(0.3, 0.65);
      }
    }
    if ((p.x < S.x1 + 26 && n.mx < 0) || (p.x > S.x2 - 26 && n.mx > 0)) {
      if (!a.heal && a.los && S.x2 - S.x1 < 260) n.mx = 0;
      else n.mx = -n.mx;
      a.str = n.mx || -a.str;
      a.md = n.mx;
      a.mt = G.t + rnd(0.35, 0.8);
    }
  } else if (S && !p.g && !nx && a.md) {
    /* a jump goes somewhere, as long as there is ground under it */
    const x = p.x + a.md * 90;
    if (x > S.x1 + 20 && x < S.x2 - 20) n.mx = a.md;
  }
  /* nobody gives up in plain sight: hurt, seen and doing nothing for a moment, he moves and shoots back. Quicker on Hard */
  if (q && !q.sen && a.los && a.dist < 460 && p.hp < p.max * 0.45 && !n.mx && !nx && p.g && !p.was) {
    a.idle = (a.idle || 0) + dt;
    if (a.idle > lerp(0.6, 0.2, wit(p))) {
      if (a.hide === 1) a.hide = 2;
      a.br = 0;
      n.mx = a.str || 1;
      if ((p.x < S?.x1 + 26 && n.mx < 0) || (p.x > S?.x2 - 26 && n.mx > 0)) n.mx = a.str = -n.mx;
    }
  } else if (!a.los || p.hp > p.max * 0.45 || p.was) a.idle = 0;
  if (p.scd <= 0 && p.g && rnd() < dt * 0.6 && spotFor(p)) n.sen = true;
  if (p.orb >= need(p) && ((a.los && a.dist < 520) || p.hp < p.max * 0.5) && rnd() < dt * 2) n.pow = true;
  if (a.br > 0 && p.g && !a.heal && !a.los) n.mx = 0;
  /* over the pit: steer for a ledge, or ride the fan */
  const gap0 = cur < 0 ? Math.abs(p.x - CX) < 200 : SURF[cur].bad;
  if (!p.g && gap0 && (!nx || (p.y > nx.y + 30 && p.air < 1) || p.y > 735)) {
    let b = null,
      bd = 1e9;
    for (const s of SURF) {
      if (s.bad) continue;
      const d = Math.max(0, s.x1 - p.x, p.x - s.x2) + Math.max(0, p.y - (p.air ? 100 : -6) - s.y) * 30;
      if (d < bd) {
        bd = d;
        b = s;
      }
    }
    if (b) n.mx = Math.sign((b.x1 + b.x2) / 2 - p.x);
  }
  if (!p.g && p.y > (PIT ? 735 : 690) && p.vy > 0 && gap0) {
    if (p.air > 0 && a.jt <= 0) {
      n.jump = true;
      a.jt = 0.3;
    } else if (p.st >= DCOST[kit(p, 0)] && n.mx && p.y < 792 && p.y > (PIT ? 742 : 700)) n.dash = n.mx;
  }
  if (
    q &&
    !q.sen &&
    a.los &&
    p.st >= DCOST[kit(p, 0)] &&
    ['kick', 'stund'].includes(kit(p, 0)) &&
    a.br <= 0 &&
    a.dist < 150 &&
    Math.abs(q.y - p.y) < 50 &&
    rnd() < dt * (0.35 + p.sk * 1.3)
  )
    n.dash = Math.sign(q.x - p.x);
  if (q && a.los && p.st >= DCOST[kit(p, 0)] && p.g && !nx && rnd() < dt * (p.hurt < 0.4 ? 0.6 : 0.05) * (0.5 + p.sk * 1.6)) {
    const d = n.mx || a.str;
    const e = S ? (d > 0 ? S.x2 - p.x : p.x - S.x1) : 0;
    if (e > 190) n.dash = d;
  }
  if (c.want > 300 && q && !q.sen && a.los && a.dist < (MAPS[MAP].long ? 260 : 170) && p.g && S && !a.heal) {
    const d = Math.sign(p.x - q.x) || 1,
      e = d > 0 ? S.x2 - p.x : p.x - S.x1;
    if (e > 60) {
      n.mx = d;
      if (p.st >= DCOST[kit(p, 0)] && e > 190 && rnd() < dt * (1 + p.sk * 3)) n.dash = d;
    } else if (rnd() < dt * 3) {
      /* cornered: off the platform and away, if there is good ground below, otherwise a jump over him */
      const u = under({ x: p.x + d * 130, y: p.y + 4, g: false });
      n.jump = true;
      n.mx = a.hop = u >= 0 && !SURF[u].bad && p.x + d * 130 > 100 && p.x + d * 130 < W - 100 ? d : -d;
      a.jt = 0.3;
      if (n.mx !== d && !(POOL.length === 0)) n.mx = a.hop = 0;
    }
  }
  /* a sniper or archer has a full shot ready and looks at him: jump. The better he is, the more often he sees it coming */
  if (p.g && !n.jump && a.jt <= 0) {
    const e = G.P.find((o) => o.team !== p.team && !o.dead && o.ch > 0.85 && C(o).t !== 'shot' && Math.hypot(o.x - p.x, o.y - p.y) < 900 && Math.abs(angd(Math.atan2(cy(p) - cy(o), p.x - o.x), o.ang)) < 0.12);
    if (!e) a.dg = null;
    else if (a.dg !== e) {
      a.dg = e;
      if (rnd() < 0.15 + 0.5 * p.sk && !blocked(e.x, cy(e), p.x, cy(p))) {
        n.jump = true;
        a.jt = 0.3;
      }
    }
  }
  /* something as high as a jump stands in the way on the same ground: hop over it */
  if (p.g && !n.jump) a.hop = 0;
  else if (a.hop && !n.mx) n.mx = a.hop; // and keep going forward until he has landed
  if (MAP && p.g && n.mx && S && !n.jump && a.jt <= 0) {
    const x = p.x + n.mx * (c.w + 16);
    if (SOLID.some((r) => r !== S.r && x > r.x && x < r.x + r.w && r.y < p.y - 4 && r.y > p.y - 140 && r.y + r.h > p.y - 60)) {
      n.jump = true;
      a.hop = n.mx;
      a.jt = 0.3;
    }
  }
  /* never just walk or dash off a ledge into the toxic. A jump to the next place is fine */
  if (POOL.length && p.g && S && !n.jump) {
    const d = n.dash || n.mx,
      e = d > 0 ? S.x2 - p.x : p.x - S.x1;
    if (d && e < (n.dash ? 200 : 16) && SURF[under({ x: d > 0 ? S.x2 + 30 : S.x1 - 30, y: S.y + 4, g: false })]?.bad) {
      n.dash = 0;
      if (e < 16) nx ? (n.jump = a.jt <= 0) && (a.jt = 0.3) : (n.mx = a.str = -d);
    }
  }
  /* shooting */
  const [sx, sy] = shoulder(p);
  n.aim = null;
  const B = c.t === 'bow',
    RE = reactE(p),
    AE = aimE(p);
  if (
    (q && a.los && a.see > RE && a.dist < reach(c) + (c.auto ? 40 : c.t === 'shot' ? 10 : 0) && !q.inv) ||
    (!c.auto && p.was && q)
  ) {
    const v = B ? arrowV(1) : c.spd,
      t = a.dist / v,
      ld = lerp(0.1, 0.95, p.sk),
      dx = q.x + q.vx * t * ld - sx,
      dy = cy(q) + (q.g ? 0 : q.vy * t * ld * 0.6) - sy;
    let g = B ? (lob(dx, dy, v) ?? Math.atan2(dy, dx)) : Math.atan2(dy, dx);
    g += (a.err + Math.sin(a.wob * 3 + p.i) * AE * 0.5) * BE[c.t];
    n.aim = g;
    if (!c.auto) {
      if (p.wcd <= -(a.sp || 0)) {
        if (p.ch < lerp(0.7, 1, p.sk)) n.fire = true;
        else {
          n.fire = false;
          n.relAim = g;
          a.sp = BP.shot && c.t === 'shot' ? rnd(0.2, 1) * BP.shot * (1.5 - p.sk) : 0;
        }
      } else n.fire = false;
    } else n.fire = Math.sin(a.wob * 2.1 + p.i * 2) > -0.2 - p.sk * 0.9 + BP[c.t] * 1.6;
  } else n.fire = false;
  if (a.br > 0 && (c.auto || !p.was)) n.fire = false;
  if (p.cd <= 0 && rnd() < dt * (0.22 + wit(p) * 0.7)) {
    const k = kit(p, 1),
      near = q && a.dist < 145 && a.los,
      see = q && a.los && a.see > RE,
      dir = see ? Math.atan2(cy(q) + (q.g ? 0 : 20) - sy, q.x + ((q.vx * a.dist) / 900) * p.sk - sx) + a.err * 0.6 : 0;
    let go = false;
    if (k === 'rocket') go = see && a.dist > 70 && a.dist < 480;
    else if (k === 'can' || k === 'vort') go = see && a.dist > 60 && a.dist < 330;
    else if (k === 'trap') go = p.g && q && a.dist < 420;
    else if (k === 'saw') go = see && a.dist < 300 && Math.abs(q.y - p.y) < 70;
    else if (k === 'burn' || k === 'feed') go = near || (p.hurt < 0.4 && a.dist < 200);
    else if (k === 'hook') go = see && a.dist > 90 && a.dist < 400;
    else if (k === 'ghost') go = q && a.dist < 420;
    else if (k === 'blink') {
      const bc = G.B.find((b) => b.t === 12 && b.p === p);
      if (bc) {
        if (bc.stuck && bc.life < 14.4) go = true;
      } else go = see && a.dist < 460 && a.dist > 220;
    } else if (k === 'storm')
      go =
        p.hp < p.max * 0.7 ||
        G.P.some((o) => o !== p && o.team === p.team && !o.dead && o.hp < o.max * 0.5 && Math.hypot(o.x - p.x, o.y - p.y) < 90);
    else go = p.hp < p.max * 0.6 && p.hurt < 2;
    if (go) {
      n.abil = true;
      n.abilRel = see ? dir - (k === 'can' || k === 'vort' ? 0.25 * Math.cos(dir) : 0) : null;
    }
  }
}
/* ---------- one tick ---------- */
function tick(dt) {
  G.t += dt;
  if (G.state === 'play') {
    if (G.ready > 0) G.ready -= dt;
    else {
      G.time -= dt;
      if (G.mode === 'koth') hill(dt);
      /* level when the clock runs out: it stays at 0:00 and the next kill (or point) wins */
      if (G.time <= 0 && G.state === 'play') {
        G.time = 0;
        if (G.score[0] !== G.score[1]) finish();
      }
    }
  } else if (G.state === 'demo' && G.mode === 'koth') hill(dt);
  if (G.state === 'demo' && (G.score[0] > 90 || G.score[1] > 90)) G.score = [0, 0];
  if (G.state === 'play' && !(G.ready > 0) && !G.cl)
    for (const p of G.P) {
      p.pt -= (PAR[G.mode][p.cls] / LONG[G.mode]) * dt;
      if (G.mode === 'koth' && inHill(p)) earn(p, 'hill', dt);
    }
  if (!(G.ready > 0 && G.state === 'play')) lift(dt);
  for (const p of G.P) {
    if (p.dead) {
      p.dead -= dt;
      if (p.dead <= 0) {
        p.dead = 0;
        if (G.state !== 'end') spawn(p);
        else p.dead = 99;
      }
      continue;
    }
    if (p.bot) {
      if (G.ready > 0 && G.state === 'play') p.in = newIn();
      else bot(p, dt);
    } else if (G.ready > 0) {
      const n = p.in;
      n.fire = n.abil = n.jump = n.drop = n.sen = n.pow = false;
      n.mx = n.dash = 0;
    }
    p.inv = Math.max(0, p.inv - dt);
    if (p.in.fire || p.in.abil) p.inv = Math.min(p.inv, 0.05);
    p.flash -= dt;
    p.hurt += dt;
    p.haste = Math.max(0, p.haste - dt);
    p.slow = Math.max(0, p.slow - dt);
    p.gh = Math.max(0, p.gh - dt);
    p.kick -= dt;
    if (p.net) netIn(p);
    control(p, dt);
    if (p.net) netMove(p, dt);
    else move(p, dt);
    if (p.dead) continue;
    /* 3 seconds without shooting or getting hit and you heal. Tanks faster, and 12% a second with Quick healing */
    p.calm = p.in.fire || p.in.abil || p.hurt < 0.1 ? 0 : (p.calm || 0) + dt;
    if (p.calm > 3 && p.hp < p.max)
      p.hp = Math.min(p.max, p.hp + p.max * (kit(p, 0) === 'regen' ? 0.12 : C(p).big ? 0.064 : 0.045) * dt);
    if (p.chg > 0 && p.hp < p.max) p.hp = Math.min(p.max, p.hp + p.max * 0.35 * dt);
    if (p.hot > 0) {
      p.hot -= dt;
      p.hotT = (p.hotT || 0) - dt;
      if (p.hotT <= 0) {
        p.hotT = 0.5;
        const h = Math.min(p.max * 0.08, p.max - p.hp);
        if (h > 0) {
          p.hp += h;
          emit('mend', { x: p.x, y: p.y - 80, n: Math.round(h), p });
        }
      }
    }
    /* the toxic burns 25% of your full health a second (his choice, 29 December; it was 12). If it finishes you, whoever hit, hooked or pushed you in the last 5 seconds gets the kill */
    if (!G.cl && POOL.length && p.inv <= 0 && G.state !== 'end' && inPool(p)) {
      if (G.t - (p.wetT ?? -9) > 0.6) emit('tox', { x: p.x, y: p.y, p });
      p.wetT = G.t;
      p.tox = (p.tox || 0) - dt;
      if (p.tox <= 0) {
        p.tox = 0.25;
        const n = Math.round(p.max * 0.0625);
        if (p.hp > n) hit(p, n, null, 0, 0);
        else {
          const by = G.P[+Object.keys(p.hits).filter((k) => G.t - p.hits[k] < 5).sort((a, b) => p.hits[b] - p.hits[a])[0]];
          emit('dmg', { x: p.x, y: p.y - CLS[p.cls].h, n, v: p, src: null });
          die(p, by && by.team !== p.team ? by : null);
          continue;
        }
      }
    }
    if (p.poi > 0) {
      p.poi -= dt;
      p.poT = (p.poT || 0) - dt;
      if (p.poT <= 0) {
        p.poT = 0.5;
        const by = p.poiBy;
        hit(p, Math.round(p.max * 0.03), by && by !== p ? by : null, 0, 0);
        if (p.dead) continue;
      }
    }
    if (p.y <= 446 && p.g && (p.team ? p.x > W - 360 : p.x < 360) && p.hp < p.max) p.hp = Math.min(p.max, p.hp + 170 * dt);
    for (const k of PICK)
      if (
        k.t <= 0 &&
        !k.off &&
        (k.k ? p.orb < need(p) : p.hp < p.max - 1) &&
        Math.abs(k.x - p.x) < 32 &&
        Math.abs(k.y - cy(p)) < 52
      ) {
        if (k.k) {
          const q = k.k === 2 ? 10 : 3;
          k.t = k.k === 2 ? 30 : 15;
          p.orb = Math.min(need(p), p.orb + q);
          emit('orb', { x: k.x, y: k.y, p, n: q });
          continue;
        }
        k.t = 20;
        const h = Math.round(Math.min(p.max * 0.25, p.max - p.hp));
        p.hp += h;
        emit('heal', { x: p.x, y: p.y - 80, n: h, p });
      }
    if (p.dt > 0 && !p.kdone && (kit(p, 0) === 'kick' || kit(p, 0) === 'stund')) {
      const kk = kit(p, 0) === 'kick';
      for (const v of G.P)
        if (
          v.team !== p.team &&
          !v.dead &&
          v.inv <= 0 &&
          Math.abs(v.x - p.x) < 38 &&
          p.y > v.y - CLS[v.cls].h &&
          p.y - 70 < v.y
        ) {
          p.kdone = true;
          emit('kick', { x: (v.x + p.x) / 2, y: cy(v), p });
          push(v, p, p.dd * (kk ? 700 : 160), kk ? -420 : -120, kk ? 0.4 : 1);
          p.dt = 0;
          p.vx = -p.dd * (kk ? 120 : 40);
          if (kk) p.vy = -230;
          break;
        }
    }
    if (p.kf > 0) p.kf -= dt;
  }
  for (const k of PICK) if (k.t > 0) k.t -= dt;
  for (const b of BAR) if (b.t > 0) b.t -= dt;
  for (let i = G.O.length; i--;) {
    const o = G.O[i];
    o.t -= dt;
    o.vy += 700 * dt;
    let b = null,
      bd = 95;
    for (const p of G.P)
      if (!p.dead && p.orb < need(p)) {
        const d = Math.hypot(p.x - o.x, cy(p) - o.y);
        if (d < bd) {
          bd = d;
          b = p;
        }
      }
    if (b && o.t < 8.6) {
      o.vx = (b.x - o.x) * 9;
      o.vy = (cy(b) - o.y) * 9;
      if (bd < 26) {
        b.orb = Math.min(need(b), b.orb + 1);
        emit('orb', { x: o.x, y: o.y, p: b, n: 1 });
        G.O.splice(i, 1);
        continue;
      }
    }
    const y0 = o.y;
    o.x += o.vx * dt;
    o.y += o.vy * dt;
    if (!b)
      for (const r of R)
        if (o.vy > 0 && o.x > r.x && o.x < r.x + r.w && y0 <= r.y - 7 && o.y > r.y - 8) {
          o.y = r.y - 8;
          o.vy *= -0.45;
          o.vx *= 0.7;
          if (Math.abs(o.vy) < 40) o.vy = 0;
        }
    if (o.t <= 0 || o.y > H) G.O.splice(i, 1);
  }
  sentries(dt);
  fields(dt);
  stepB(dt);
}
function stepB(dt) {
  for (let i = G.B.length; i--;) {
    const b = G.B[i];
    b.life -= dt;
    const own = b.p,
      out = () => {
        const q = G.B.indexOf(b);
        if (q >= 0) G.B.splice(q, 1);
      };
    if (b.stuck) {
      if (b.life <= 0) {
        out();
        if (b.t === 12) own.cd = Math.max(own.cd, ACD.blink);
        continue;
      }
      if (b.t === 8 && b.life < 11.4)
        for (const e of G.P)
          if (e.team !== own.team && !e.dead && e.inv <= 0 && Math.hypot(e.x - b.x, e.y - 20 - b.y) < 48) {
            out();
            emit('burst', { x: b.x, y: b.y - 20 });
            addF('poi', own, b.x, b.y - 26);
            break;
          }
      continue;
    }
    if (b.dr && b.sp > 342) {
      const d = Math.min(b.dr * dt, b.sp - 342);
      b.sp -= d;
      b.vx -= b.dx * d;
      b.vy -= b.dy * d;
    }
    if (b.ac) {
      b.vx += b.dx * b.ac * dt;
      b.vy += b.dy * b.ac * dt;
    }
    b.vy += b.g * dt;
    const x0 = b.px,
      y0 = b.py,
      x1 = b.x + b.vx * dt,
      y1 = b.y + b.vy * dt;
    let t = 2,
      v = null;
    /* shots fly through the thin platforms. Only solid ground stops them. Balls and traps rest on both */
    for (const r of b.t === 8 || (b.t === 10 && b.vy > 0) ? R : SOLID) {
      if (r.t === 3) continue; // nothing thrown stays on the moving platform
      const s = seg(x0, y0, x1, y1, r.x, r.y, r.w, r.h);
      if (s < t) t = s;
    }
    if (!b.vis && b.t !== 8 && b.t !== 12) {
      for (const e of G.P) {
        if (e.team === own.team || e.dead || (b.hs && b.hs.includes(e))) continue;
        const c = CLS[e.cls],
          k = b.t === 5 ? 11 : b.t === 11 || b.t === 6 || b.t === 7 || b.t === 10 ? 12 : 3,
          s = seg(x0, y0, x1, y1, e.x - c.w - k, e.y - c.h - (k > 3 ? 4 : 0), c.w * 2 + k * 2, c.h);
        if (s <= 1 && s < t) {
          t = s;
          v = e;
        }
      }
      if (b.t !== 10)
        for (const o of G.S) {
          if (o.team === own.team) continue;
          const s = seg(x0, y0, x1, y1, o.x - 16, o.y - 20, 32, 36);
          if (s <= 1 && s <= t + 0.02 && !(b.hs && b.hs.includes(o))) {
            t = Math.min(s, t);
            v = o;
          }
        }
    }
    let dm = null;
    if (b.t !== 8 && b.t !== 10)
      for (const o of G.S)
        if (o.sen === 'dome' && o.team !== own.team) {
          const s = seg(x0, y0, x1, y1, o.x - 9, o.y1, 18, o.y2 - o.y1);
          if (s <= 1 && s < t) {
            t = s;
            dm = o;
          }
        }
    if (dm) {
      const x = lerp(x0, x1, t),
        y = lerp(y0, y1, t);
      if (!b.vis || rnd() < 0.3) emit('ping', { x, y });
      out();
      if (b.t === 4) blast(b, x, y);
      if (!b.vis && b.dmg) hitS(dm, b.dmg, own);
      continue;
    }
    if (t <= 1 && !v && (b.t === 6 || b.t === 8 || b.t === 10)) {
      const hx = SOLID.some((r) => seg(x0, y0, x1, y0, r.x, r.y, r.w, r.h) <= 1),
        x = lerp(x0, x1, Math.max(0, t - 0.05)),
        y = lerp(y0, y1, Math.max(0, t - 0.05));
      if (hx) b.vx *= b.t === 10 ? -0.9 : -0.6;
      else if (b.t === 8) {
        b.stuck = true;
        b.vx = b.vy = 0;
      } else {
        b.vy *= b.t === 10 ? -0.35 : -0.55;
        if (b.t === 6) b.vx *= 0.8;
      }
      b.x = b.px = x;
      b.y = b.py = y;
      if (b.life <= 0) {
        out();
        if (b.t === 6) addF('vort', own, x, y);
      }
      continue;
    }
    if (t <= 1 && b.t === 12) {
      b.stuck = true;
      b.x = b.px = lerp(x0, x1, Math.max(0, t - 0.04));
      b.y = b.py = lerp(y0, y1, Math.max(0, t - 0.04));
      b.vx = b.vy = 0;
      emit('stick', { x: b.x, y: b.y, a: 0 });
      continue;
    }
    if (t <= 1) {
      const x = lerp(x0, x1, t),
        y = lerp(y0, y1, t);
      if (b.t === 6) addF('vort', own, x, y);
      else if (b.t === 7) addF('can', own, x, y);
      else if (b.t === 4) blast(b, x, y);
      else if (b.t === 10) {
        if (v) {
          v.stun = Math.max(v.stun, 1);
          v.hits[own.team * 3 + own.i] = G.t;
          emit('zap', { x, y, r: 71 });
        }
      } else if (b.t === 11 && v) {
        hit(v, b.dmg, own, 0, 0, true);
        if (!v.sen && !v.dead && v.inv <= 0 && !G.cl) {
          v.stun = Math.max(v.stun, 0.8);
          const o = { p: own, t: 0.7 };
          if (v.net) emit('pull', { v, p: own });
          else {
            v.pull = o;
            emit('pull', { v, p: own });
          }
        }
      } else if (v) {
        const ar = b.t === 1 || b.t === 9;
        hit(v, b.dmg, own, Math.sign(b.vx) * (ar ? 90 : b.t === 5 ? 3 : 4), ar ? -40 : 0, ar);
        if (b.t === 5) {
          if (rnd() < 0.3) emit('singe', { x, y });
        } else emit(ar ? 'thunk' : 'ding', { x, y, a: Math.atan2(b.vy, b.vx), fl: 1 });
        if (b.t === 9) {
          (b.hs || (b.hs = [])).push(v);
          b.x = b.px = x;
          b.y = b.py = y;
          if (b.life > 0) continue;
        }
      } else if (b.t !== 5 && !b.vis) emit(b.t ? 'stick' : 'ding', { x, y, a: Math.atan2(b.vy, b.vx) });
      out();
      continue;
    }
    b.x = b.px = x1;
    b.y = b.py = y1;
    if (b.life <= 0 || b.y > H + 60 || b.x < -80 || b.x > W + 80) {
      out();
      if (b.life <= 0) {
        if (b.t === 6) addF('vort', own, b.x, b.y);
        else if (b.t === 7) addF('can', own, b.x, b.y);
        else if (b.t === 4) blast(b, b.x, b.y);
      }
      if (b.t === 12) own.cd = Math.max(own.cd, ACD.blink);
    }
  }
}
/* the rocket barely hurts but it throws you far */
function blast(b, x, y) {
  emit('boom', { x, y, r: 62 });
  for (const o of [...G.S]) if (o.team !== b.p.team && Math.hypot(o.x - x, o.y - y) < 64) hitS(o, b.dmg, b.p);
  for (const v of G.P)
    if (v.team !== b.p.team && !v.dead && Math.hypot(v.x - x, cy(v) - y) < 78) {
      hit(v, b.dmg, b.p, 0, 0, true);
      push(v, b.p, (Math.sign(b.dx) || 1) * 800, -480, 0.5);
    }
}

let netMove = (p, dt) => move(p, dt),
  netIn = (p) => {};
