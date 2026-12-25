/* ---------- drawing: every sprite here is our own 3D sculpt, rendered to images ---------- */
const $ = (i) => document.getElementById(i),
  cv = $('cv'),
  X = cv.getContext('2d', { alpha: false });
const TC = ['#35c5ea', '#f0453a'],
  TL = ['#a7ecff', '#ffb0a4'];
function mkc(w, h) {
  const c = document.createElement('canvas');
  c.width = Math.ceil(w);
  c.height = Math.ceil(h);
  return [c, c.getContext('2d')];
}
function poly(c, p, f) {
  c.beginPath();
  p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  c.closePath();
  if (f) {
    c.fillStyle = f;
    c.fill();
  }
}
function lg(c, x0, y0, x1, y1, ...s) {
  const g = c.createLinearGradient(x0, y0, x1, y1);
  s.forEach((k, i) => g.addColorStop(i / (s.length - 1), k));
  return g;
}
function glow(col, r = 64) {
  const [c, x] = mkc(r * 2, r * 2),
    g = x.createRadialGradient(r, r, 0, r, r, r);
  g.addColorStop(0, col + 'ff');
  g.addColorStop(0.25, col + '90');
  g.addColorStop(0.6, col + '28');
  g.addColorStop(1, col + '00');
  x.fillStyle = g;
  x.fillRect(0, 0, r * 2, r * 2);
  return c;
}
const GL = {
  w: glow('#fff3c9'),
  o: glow('#ff8a2c'),
  b: glow('#35c5ea'),
  r: glow('#f0453a'),
  g: glow('#7dff5a'),
  i: glow('#dff6ff'),
  p: glow('#c05cff'),
};
const GS = (c, k, x, y, r, a = 1) => {
  c.globalAlpha = a;
  c.drawImage(GL[k], x - r, y - r, r * 2, r * 2);
};
const fogS = (() => {
  const [c, x] = mkc(512, 128);
  for (let i = 0; i < 34; i++) {
    const a = 60 + Math.random() * 392,
      b = 44 + Math.random() * 40,
      r = 30 + Math.random() * 44,
      g = x.createRadialGradient(a, b, 0, a, b, r);
    g.addColorStop(0, '#d5e2e21c');
    g.addColorStop(1, '#d5e2e200');
    x.fillStyle = g;
    x.fillRect(0, 0, 512, 128);
  }
  return c;
})();
const IMG = {},
  SRC = [
    'sky.jpg',
    'far',
    'mid',
    'furn',
    'rotor',
    'ring',
    'fx',
    'barrel',
    ...Array.from({ length: 12 }, (_, i) => 'm' + i),
    ...[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => 'a' + i),
  ];
let nLoad = 0;
const loadAll = () =>
  Promise.all(
    SRC.map(
      (n) =>
        new Promise((ok, no) => {
          const i = new Image(),
            k = n.replace('.jpg', '');
          i.onload = () => {
            IMG[k] = i;
            nLoad++;
            const b = $('bar');
            if (b) b.style.width = (nLoad / SRC.length) * 100 + '%';
            ok();
          };
          i.onerror = () => no(Error('image ' + n));
          i.src = 'img/' + (n.includes('.') ? n : n + '.webp');
        }),
    ),
  );
const AT = /*ATLAS*/ {};
const K9 = 9,
  ORG = {
    head: [14, 19],
    torso: [20, 40],
    uarm: [9, 9],
    farm: [9, 8],
    thigh: [9, 8],
    shin: [9, 7],
    w: [22, 14],
    bow: [13, 29],
    g0: [20, 14],
    g1: [20, 14],
    g2: [20, 14],
    g3: [20, 14],
  },
  FAR = {};
const HALF = {},
  HFAR = {},
  shade = (x) => {
    x.globalCompositeOperation = 'source-atop';
    x.fillStyle = '#0a151ca0';
    x.fillRect(0, 0, x.canvas.width, x.canvas.height);
  };
function mkFar(i) {
  const m = IMG['m' + i],
    [c, x] = mkc(m.width, m.height);
  x.drawImage(m, 0, 0);
  shade(x);
  return (FAR[i] = c);
}
function mkHalf(i) {
  const m = IMG['m' + i];
  for (const [T, f] of [
    [HALF, 0],
    [HFAR, 1],
  ]) {
    const [c, x] = mkc(m.width / 2, m.height / 2);
    x.imageSmoothingQuality = 'high';
    x.drawImage(m, 0, 0, m.width / 2, m.height / 2);
    if (f) shade(x);
    T[i] = c;
  }
}
const warm = () => {
  let d = 0;
  for (const p of G.P) {
    const L = p.cls * 2 + p.team;
    if (!HALF[L])
      setTimeout(
        () => {
          if (!HALF[L]) mkHalf(L);
        },
        60 + 140 * d++,
      );
  }
};
async function prep() {
  if (!self.createImageBitmap) return;
  for (const k in IMG)
    if (k[0] !== 'm' || k === 'mid')
      try {
        IMG[k] = await createImageBitmap(IMG[k]);
      } catch (e) {}
}
/* part p of character L, joint at a, pointing at b (limbs hang down in the sprite) */
function sp(c, L, p, x, y, r, far, s = 1) {
  const a = AT[(p === 'bow' ? 'w' : p) + '_' + L],
    o = ORG[p];
  c.save();
  c.translate(x, y);
  c.rotate(r);
  if (c === X) {
    if (!HALF[L]) mkHalf(L);
    c.drawImage(
      (far ? HFAR : HALF)[L],
      a[0] / 2,
      a[1] / 2,
      a[2] / 2,
      a[3] / 2,
      -o[0] * s,
      -o[1] * s,
      (a[2] / K9) * s,
      (a[3] / K9) * s,
    );
  } else
    c.drawImage(
      far ? FAR[L] || mkFar(L) : IMG['m' + L],
      a[0],
      a[1],
      a[2],
      a[3],
      -o[0] * s,
      -o[1] * s,
      (a[2] / K9) * s,
      (a[3] / K9) * s,
    );
  c.restore();
}
const dir = (a, b) => Math.atan2(b[1] - a[1], b[0] - a[0]) - Math.PI / 2;
function ik(ax, ay, bx, by, l1, l2, s) {
  let dx = bx - ax,
    dy = by - ay,
    d = Math.hypot(dx, dy) || 0.01;
  d = Math.min(d, l1 + l2 - 0.05);
  const a = Math.atan2(dy, dx),
    q = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)) * s;
  return [ax + Math.cos(a + q) * l1, ay + Math.sin(a + q) * l1];
}
const LOOK = (p) => p.cls * 2 + p.team;
function leg(c, L, h, f, far) {
  const k = ik(h[0], h[1], f[0], f[1], 17.2, 19.4, -1);
  sp(c, L, 'shin', k[0], k[1], dir(k, f) + f[2], far);
  sp(c, L, 'thigh', h[0], h[1], dir(h, k), far);
}
function arm(c, L, s, h, far, b = 1) {
  const e = ik(s[0], s[1], h[0], h[1], 12.4, 12.8, b);
  sp(c, L, 'uarm', s[0], s[1], dir(s, e), far);
  sp(c, L, 'farm', e[0], e[1], dir(e, h), far);
}
/* ---------- how the body moves. Only drawing: nothing here changes where a fighter is or what he hits ---------- */
const spr = (A, k, to, st, da, dt) => {
  A[k + 'v'] += (st * (to - A[k]) - da * A[k + 'v']) * dt;
  A[k] += A[k + 'v'] * dt;
};
function anim(p, dt) {
  dt = Math.min(dt, 0.033);
  let A = p.A;
  if (!A || A.ep !== p.ep)
    A = p.A = {
      ep: p.ep,
      g: p.g,
      vy: 0,
      vx: p.vx,
      ln: 0,
      lnv: 0,
      cr: 0,
      crv: 0,
      fl: 0,
      flv: 0,
      rc: 0,
      rcv: 0,
      hd: 0,
      hdv: 0,
      run: 0,
      air: p.g ? 0 : 1,
      flip: 0,
      fd: 1,
      al: null,
      kk: 0,
      hit: 0,
      st: 0,
      ph: 0,
    };
  const f = p.face,
    run = p.g && Math.abs(p.vx) > 30,
    ac = clamp((p.vx - A.vx) / dt, -4000, 4000);
  A.vx = p.vx;
  spr(
    A,
    'ln',
    clamp((p.vx * f) / (C(p).big ? 1150 : 1400) + (ac * f) / 42000, -0.2, 0.25) + (p.dt > 0 ? 0.2 * Math.sign(p.dd * f) : 0),
    190,
    17,
    dt,
  );
  if (p.g && !A.g) A.crv += clamp(A.vy / 5.2, 12, 118);
  if (!p.g && A.g && p.vy < -200) A.crv -= 30;
  if (
    !p.g &&
    !A.g &&
    p.vy < -380 &&
    A.vy > -330 &&
    !(p.dt > 0) &&
    !(p.lau > 0) &&
    !C(p).big &&
    A.flip <= 0 &&
    p.rec < 0.2 &&
    !(p.ch > 0)
  ) {
    A.flip = 1;
    A.fd = Math.abs(p.vx) > 40 ? Math.sign(p.vx * f) : 1;
  }
  spr(A, 'cr', 0, 260, 19, dt);
  A.g = p.g;
  A.vy = p.vy;
  if (A.flip > 0) A.flip = p.g ? 0 : Math.max(0, A.flip - dt / 0.3);
  A.run += ((run ? 1 : 0) - A.run) * Math.min(1, dt * 13);
  A.st = (A.st || 0) + ((p.rec > 0.05 && p.g && !run ? 1 : 0) - (A.st || 0)) * Math.min(1, dt * (p.rec > 0.05 ? 16 : 5));
  A.kk += ((p.kf > 0 ? 1 : 0) - A.kk) * Math.min(1, dt * 28);
  A.air += ((p.g ? 0 : 1) - A.air) * Math.min(1, dt * (p.g ? 20 : 12));
  if (p.flash > 0 && !A.hit) {
    A.flv += (rnd() < 0.5 ? -1 : 1) * rnd(13, 22);
    A.crv += 30;
  }
  A.hit = p.flash > 0;
  spr(A, 'fl', 0, 240, 16, dt);
  const t = C(p).t;
  if (p.rec > (A.pr || 0) + 0.3)
    A.rcv += t === 'shot' ? 135 : t === 'rifle' ? 150 : t === 'gun' ? 9 : t === 'bow' ? 40 : t === 'smg' ? 9 : 3;
  A.pr = p.rec;
  spr(A, 'rc', 0, 330, 22, dt);
  const al = Math.atan2(Math.sin(p.ang), Math.cos(p.ang) * f);
  A.al = al;
  spr(A, 'hd', clamp(al * 0.46, -0.55, 0.55), 150, 17, dt);
  if (p.th > 0) p.th -= dt;
}
/* one running step: a third of the time on the ground, then the leg kicks up behind, swings through and reaches out. A full cycle lasts about .83 s */
const RUN = (a) => {
  const u = (((a / 6.2832) % 1) + 1) % 1,
    S = 0.34;
  if (u < S) {
    const s = u / S;
    return [20 - 42 * s, -0.4, s < 0.18 ? -0.3 * (1 - s / 0.18) : s > 0.6 ? (0.8 * (s - 0.6)) / 0.4 : 0];
  }
  const s = (u - S) / (1 - S),
    e = s * s * (3 - 2 * s);
  return [
    -22 + 42 * e + 4 * Math.sin(Math.PI * s) * (s - 0.5),
    -0.4 - Math.sin(Math.PI * Math.pow(s, 0.72)) * 15,
    lerp(1.05, -0.3, Math.pow(s, 0.8)),
  ];
};
function drawMerc(c, p, L, t) {
  const M = C(p),
    W3 = M.t,
    hv = M.big,
    sg = W3 === 'shot' || W3 === 'smg' || W3 === 'rifle',
    f = p.face,
    z = hv ? 1.02 : 0.93,
    A = p.A || (anim(p, 0.016), p.A),
    i = (p.i || 0) * 1.7,
    ph = p.ph;
  c.save();
  c.scale(f * z, z);
  const sw = Math.sin(ph),
    br = Math.sin(t * 2.3 + i),
    idle = 1 - Math.max(A.run, A.air),
    tuck = A.flip > 0 ? Math.sin(Math.PI * (1 - A.flip)) : 0;
  const stun = p.stun > 0 ? Math.sin(t * 42) * 0.06 : 0,
    lean = A.ln - A.kk * 0.2 + A.fl * 0.17 + stun + idle * 0.012 * br - A.rc * 0.012 + A.run * 0.02 * Math.sin(ph * 2 + 0.6),
    cr = clamp(A.cr, -5, 13);
  const hy = -34.2 + cr + A.run * (1.2 + 2.4 * Math.cos(ph * 2 - 2.14)) + idle * (0.5 + 0.45 * br + 3.2 * (A.st || 0)) + tuck * 3,
    hx = idle * Math.sin(t * 0.9 + i) * 0.8 - A.fl * 1.2;
  const F = [];
  for (const q of [0, 1]) {
    const a = ph + q * Math.PI,
      R0 = RUN(a),
      w = A.st || 0,
      id = q ? [10.5 + 5 * w, -0.4, -0.03] : [-9.5 - 6 * w, -0.4, 0.08 + 0.1 * w],
      v = clamp(-p.vy / 520, -1, 1),
      air =
        v > 0
          ? q
            ? [11 + v * 4, -9 - v * 9, -0.18]
            : [-12 - v * 2, -3 - v * 1, 0.62]
          : q
            ? [9, -3 - v * 1, -0.22]
            : [-10 + v * 2, -5 + v * -3, 0.34];
    let x = lerp(id[0], R0[0], A.run),
      y = lerp(id[1], R0[1], A.run),
      r = lerp(id[2], R0[2], A.run);
    x = lerp(x, air[0], A.air);
    y = lerp(y, air[1], A.air);
    r = lerp(r, air[2], A.air);
    if (tuck) {
      x = lerp(x, q ? 13 : 3, tuck);
      y = lerp(y, q ? -22 : -17, tuck);
      r = lerp(r, 0.3, tuck);
    }
    if (A.kk > 0.02) {
      x = lerp(x, q ? 27 : -11, A.kk);
      y = lerp(y, q ? -24 : p.g ? -0.4 : -14, A.kk);
      r = lerp(r, q ? -1.05 : p.g ? 0.2 : 1, A.kk);
    }
    F.push([x, y, r]);
  }
  leg(c, L, [hx + 3 - sw * 1.7 * A.run, hy + sw * 0.7 * A.run], F[0], true);
  const al = A.al ?? 0,
    ca = Math.cos(al),
    sa = Math.sin(al),
    nx = Math.sin(lean),
    ny = Math.cos(lean),
    up = (u, v) => [hx + nx * v + u * ny, hy - ny * v + u * nx],
    rc = A.rc * (hv ? 1 : 1.15);
  const by = cr * 0.6 + A.run * (0.4 + 0.9 * Math.cos(ph * 2 - 2.14)) + idle * (0.25 * br + 2.2 * (A.st || 0)) + tuck * 1.5,
    bx = hx + nx * 22 + A.run * Math.sin(ph) * 0.7,
    piv = hv ? [4 + bx * 0.8, -41.5 + by] : [2 + bx, -50 + by],
    ar = al - rc * (W3 === 'shot' || W3 === 'rifle' ? 0.055 : W3 === 'bow' ? 0.03 : 0.012),
    cr2 = Math.cos(ar),
    sr = Math.sin(ar),
    at = (u, v) => [piv[0] + cr2 * (u - rc) - sr * v, piv[1] + sr * (u - rc) + cr2 * v];
  const sN = up(-5.4, hv ? 21.8 : 21),
    sF = up(5.6, hv ? 21.6 : 20.6);
  let hN,
    hF,
    pull = 0;
  if (W3 === 'gun') {
    hN = at(-3, 8.5);
    hF = at(16, -9);
  } else if (W3 === 'flame') {
    hN = at(-2, 6);
    hF = at(9, -9);
  } else if (sg) {
    const q = W3 === 'shot' ? [8, 17, 1.2] : W3 === 'smg' ? [9, 8.6, 4.4] : [7, 15, 1.4],
      w = W3 === 'shot' ? M.rate - p.wcd : 9,
      pm = w > 0.26 && w < 0.62 ? Math.sin((Math.PI * (w - 0.26)) / 0.36) : 0,
      bolt = W3 === 'rifle' && p.wcd > 0.25 && p.wcd < 0.75 ? Math.sin((Math.PI * (p.wcd - 0.25)) / 0.5) : 0;
    pull = q[0];
    hN = at(q[0] - 1.5 - bolt * 5, 3.6 - bolt * 4);
    hF = at(q[0] + q[1] - pm * 7, q[2]);
  } else {
    pull = p.ch > 0 ? p.ch * 13.5 : p.wcd > 0.35 ? 0 : 3;
    hF = at(19, 1.6);
    hN = p.ch > 0 || p.wcd <= 0.35 ? at(13.4 - pull * 1.15, -0.6) : at(-6, 9 - 10 * clamp((0.75 - p.wcd) / 0.4, 0, 1));
  }
  if (p.th > 0) {
    const k = p.tk || 0,
      D = k === 0 ? 0.36 : k === 1 ? 0.42 : 0.4,
      u = clamp(1 - p.th / D, 0, 1),
      e = u * u * (3 - 2 * u),
      w = Math.min(1, Math.sin(Math.PI * Math.pow(u, 0.8)) * 1.7),
      g = k === 0 ? lerp(-2.7, 0.35, e) : k === 1 ? lerp(0.6, -0.62, Math.min(1, u * 3)) : al,
      r = k === 0 ? 23 : k === 1 ? 24.6 : lerp(14, 24.5, Math.min(1, u * 5));
    hN = [lerp(hN[0], sN[0] + Math.cos(g) * r, w), lerp(hN[1], sN[1] + Math.sin(g) * r, w)];
  }
  arm(c, L, sF, hF, true);
  const tq = up(0, 0);
  sp(c, L, 'torso', tq[0], tq[1], lean);
  leg(c, L, [hx - 2.6 + sw * 1.7 * A.run, hy - sw * 0.7 * A.run], F[1], false);
  const hp = up(1.4, hv ? 34.6 : 33.4);
  sp(c, L, 'head', hp[0] + Math.max(0, sa) * 1.2, hp[1] + br * 0.25, A.hd + lean * 0.25 - A.fl * 0.1, false, hv ? 1 : 1.04);
  if (hv) {
    const g = at(9, 0),
      fr = (((p.br || 0) * 1.6) | 0) % 4;
    sp(c, L, W3 === 'gun' ? 'g' + fr : 'w', g[0], g[1], ar);
  } else if (sg) {
    const g = at(pull, 0);
    sp(c, L, 'w', g[0], g[1], ar);
  } else {
    c.save();
    const g = at(18, 0);
    c.translate(g[0], g[1]);
    c.rotate(ar);
    c.strokeStyle = '#dfe9ea';
    c.lineWidth = 0.7;
    const sx = -6 - pull * 1.05 + (p.wcd > 0.6 ? Math.sin(p.wcd * 160) * 1.6 * (p.wcd - 0.6) * 6 : 0);
    c.beginPath();
    c.moveTo(-6.2, -24.6);
    c.lineTo(sx, 0);
    c.lineTo(-6.2, 24.6);
    c.stroke();
    if (p.wcd < 0.35) {
      c.strokeStyle = '#b99a6a';
      c.lineWidth = 1.1;
      c.beginPath();
      c.moveTo(sx, 0);
      c.lineTo(sx + 25, 0);
      c.stroke();
      poly(
        c,
        [
          [sx + 31, 0],
          [sx + 24, -2.2],
          [sx + 24, 2.2],
        ],
        '#cfd8dc',
      );
    }
    c.restore();
    sp(c, L, 'bow', g[0], g[1], ar);
  }
  arm(c, L, sN, hN, false);
  c.restore();
}
let S = 1,
  VW = 900,
  VH = 549;
/* ---------- painted icons for the slots ---------- */
const ICO = {
  stund: ['#a45cf0', '#260b4a'],
  regen: ['#3fae4a', '#0d3514'],
  cold: ['#4f7fc4', '#0d1c3a'],
  build: ['#c98a35', '#3f2408'],
  storm: ['#6cc23a', '#123510'],
  burn: ['#e2541d', '#4a1006'],
  feed: ['#9b5bea', '#230b45'],
  can: ['#5cc4ec', '#0c3450'],
  trap: ['#7fae35', '#1f3008'],
  saw: ['#8e9aa3', '#1e262c'],
  hook: ['#c9a24a', '#3a2708'],
  vort: ['#8a45d8', '#1c0838'],
  inf: ['#ff6a1e', '#5a0f04'],
  roar: ['#d9a02c', '#4a2606'],
  nade: ['#7d9a4a', '#1f2c10'],
  leap: ['#e2741d', '#4a1606'],
  blink: ['#35b6e2', '#08283c'],
  mine: ['#c4432c', '#350c08'],
  ghost: ['#8fa3b8', '#1b2632'],
  frostb: ['#6fcdf0', '#0c3450'],
  whirl: ['#9fc4d8', '#1c3848'],
  frost: ['#6fcdf0', '#0c3450'],
  legs: ['#e2741d', '#4a1606'],
  heart: ['#3fae4a', '#0d3514'],
  wind: ['#e0a02c', '#4a2c06'],
  sprint: ['#e2741d', '#4a1606'],
  ram: ['#d13b26', '#3f0d08'],
  kick: ['#e2741d', '#4a1606'],
  long: ['#e0a02c', '#4a2c06'],
  rocket: ['#d94a26', '#350c08'],
  stim: ['#56b53c', '#0f3310'],
  bubble: ['#3e9fd0', '#0b2a40'],
  blast: ['#e8742c', '#40130a'],
  shock: ['#9b5bea', '#230b45'],
  triple: ['#c9b27a', '#38290f'],
  heal: ['#6cc23a', '#123510'],
  fire: ['#f07a22', '#4a1006'],
  dome: ['#4db4e6', '#0c2c48'],
  stun: ['#a45cf0', '#260b4a'],
  charge: ['#b04df0', '#2a0a4c'],
  iron: ['#8e9aa3', '#1e262c'],
  aid: ['#5cc79a', '#0d3527'],
};
const STAMP = new Map();
let SQ = 2;
function stamp(key, w, h, draw) {
  let e = STAMP.get(key);
  if (!e) {
    if (STAMP.size > 260) STAMP.clear();
    const [k, x] = mkc(w * SQ, h * SQ);
    x.scale(SQ, SQ);
    draw(x);
    e = k;
    STAMP.set(key, e);
  }
  return e;
}
function icon(c, id, x, y, r, dim) {
  if (c !== X) return icon0(c, id, x, y, r, dim);
  const q = r * 2.12,
    k = stamp('i' + id + ((r * 8) | 0) + (dim ? 1 : 0), q, q, (z) => icon0(z, id, q / 2, q / 2, r, dim));
  c.drawImage(k, x - q / 2, y - q / 2, q, q);
}
function icon0(c, id, x, y, r, dim) {
  const [a, b] = ICO[id];
  c.save();
  c.translate(x, y);
  c.scale(r / 20, r / 20);
  c.beginPath();
  c.arc(0, 0, 20, 0, 7);
  c.clip();
  const g = c.createRadialGradient(-5, -8, 2, 0, 2, 24);
  g.addColorStop(0, dim ? '#5d6a70' : a);
  g.addColorStop(1, dim ? '#161d20' : b);
  c.fillStyle = g;
  c.fillRect(-20, -20, 40, 40);
  c.lineJoin = c.lineCap = 'round';
  const W1 = '#fff8e6',
    st = (w, p, cl = W1) => {
      c.strokeStyle = '#0008';
      c.lineWidth = w + 2;
      c.beginPath();
      p();
      c.stroke();
      c.strokeStyle = cl;
      c.lineWidth = w;
      c.beginPath();
      p();
      c.stroke();
    },
    runner = (q = 0) => {
      c.save();
      c.translate(q, 0);
      st(3.4, () => {
        c.moveTo(2, -5);
        c.lineTo(-2, 3);
        c.lineTo(5, 6);
        c.lineTo(3, 13);
        c.moveTo(-2, 3);
        c.lineTo(-7, 9);
        c.lineTo(-13, 8);
        c.moveTo(1, -4);
        c.lineTo(8, -1);
        c.moveTo(1, -4);
        c.lineTo(-6, -3);
      });
      c.fillStyle = W1;
      c.beginPath();
      c.arc(5, -10, 3.4, 0, 7);
      c.fill();
      c.restore();
    };
  switch (id) {
    case 'stund':
      runner(5);
      poly(
        c,
        [
          [-9, -15],
          [-15, -3],
          [-10, -3],
          [-13, 7],
          [-4, -7],
          [-9, -7],
        ],
        '#f0d2ff',
      );
      break;
    case 'dome':
      st(5, () => {
        c.moveTo(3, -15);
        c.lineTo(3, 15);
      });
      st(
        2,
        () => {
          for (const q of [-8, 0, 8]) {
            c.moveTo(-15, q);
            c.lineTo(-5, q);
          }
        },
        '#ffd98a',
      );
      break;
    case 'regen':
      poly(
        c,
        [
          [0, 13],
          [-13, -1],
          [-12, -9],
          [-5, -12],
          [0, -7],
          [5, -12],
          [12, -9],
          [13, -1],
        ],
        W1,
      );
      c.fillStyle = '#3fae4a';
      c.fillRect(-2, -7, 4, 13);
      c.fillRect(-6.5, -2.5, 13, 4);
      break;
    case 'cold':
      poly(
        c,
        [
          [0, -15],
          [9, 1],
          [7, 9],
          [0, 13],
          [-7, 9],
          [-9, 1],
        ],
        W1,
      );
      st(
        2,
        () => {
          for (let i = 0; i < 3; i++) {
            const a = i * 1.047;
            c.moveTo(-Math.cos(a) * 5, 3 - Math.sin(a) * 5);
            c.lineTo(Math.cos(a) * 5, 3 + Math.sin(a) * 5);
          }
        },
        '#4f7fc4',
      );
      break;
    case 'build':
      c.save();
      c.rotate(-0.75);
      c.fillStyle = W1;
      c.fillRect(-2.4, -5, 4.8, 19);
      c.fillRect(-9, -12, 16, 8);
      c.fillStyle = '#ffd9a0';
      c.fillRect(7, -10, 4, 4);
      c.restore();
      break;
    case 'storm':
      st(
        2.4,
        () => {
          for (const q of [7, 12, 16.5]) {
            c.moveTo(Math.cos(-2.6) * q, Math.sin(-2.6) * q);
            c.arc(0, 0, q, -2.6, -0.6);
            c.moveTo(Math.cos(0.5) * q, Math.sin(0.5) * q);
            c.arc(0, 0, q, 0.5, 2.6);
          }
        },
        '#d6ffb8',
      );
      c.fillStyle = W1;
      c.fillRect(-1.8, -5.5, 3.6, 11);
      c.fillRect(-5.5, -1.8, 11, 3.6);
      break;
    case 'burn':
    case 'inf': {
      const f = (s, cl) => {
        c.save();
        c.translate(0, 3);
        c.scale(s, s);
        poly(
          c,
          [
            [0, -17],
            [5, -8],
            [10, -10],
            [12, 2],
            [8, 10],
            [0, 13],
            [-8, 10],
            [-12, 2],
            [-9, -6],
            [-4, -4],
          ],
          cl,
        );
        c.restore();
      };
      f(1, W1);
      f(0.62, '#ffb13c');
      if (id === 'inf') {
        f(0.34, '#d5320e');
        st(
          1.8,
          () => {
            c.arc(0, 0, 17, 0.4, 2.74);
            c.moveTo(Math.cos(3.5) * 17, Math.sin(3.5) * 17);
            c.arc(0, 0, 17, 3.5, 5.9);
          },
          '#ffd23c',
        );
      }
      break;
    }
    case 'feed':
      poly(
        c,
        [
          [0, -14],
          [12, -9],
          [11, 4],
          [0, 15],
          [-11, 4],
          [-12, -9],
        ],
        W1,
      );
      poly(
        c,
        [
          [2, -9],
          [-6, 2],
          [-1, 2],
          [-3, 10],
          [6, -2],
          [1, -2],
        ],
        '#8a45d8',
      );
      break;
    case 'can':
      c.save();
      c.rotate(0.35);
      c.fillStyle = W1;
      c.fillRect(-7, -8, 14, 20);
      c.fillRect(-4, -13, 8, 4);
      c.fillStyle = '#2f94bf';
      c.fillRect(-7, -2, 14, 8);
      c.restore();
      st(
        1.8,
        () => {
          for (const q of [-1, 1]) {
            c.moveTo(q * 11, -12);
            c.lineTo(q * 16, -16);
            c.moveTo(q * 13, -4);
            c.lineTo(q * 18, -4);
          }
        },
        '#dff8ff',
      );
      break;
    case 'trap':
      poly(
        c,
        [
          [-14, 11],
          [-9, 3],
          [9, 3],
          [14, 11],
        ],
        W1,
      );
      c.fillStyle = '#dff5a0';
      for (const [q, w, r] of [
        [-6, -4, 4],
        [5, -3, 3.4],
        [0, -11, 4.6],
        [9, -11, 2.4],
      ]) {
        c.beginPath();
        c.arc(q, w, r, 0, 7);
        c.fill();
      }
      break;
    case 'saw':
      c.beginPath();
      for (let i = 0; i < 10; i++) {
        const a = i * 0.6283;
        c.lineTo(Math.cos(a) * 16, Math.sin(a) * 16);
        c.lineTo(Math.cos(a + 0.45) * 10.5, Math.sin(a + 0.45) * 10.5);
      }
      c.closePath();
      c.fillStyle = W1;
      c.fill();
      c.fillStyle = '#4a565c';
      c.beginPath();
      c.arc(0, 0, 4.4, 0, 7);
      c.fill();
      break;
    case 'hook':
      st(3.4, () => {
        c.moveTo(5, -15);
        c.lineTo(5, 3);
        c.arc(-2, 3, 7, 0, 3.14);
      });
      poly(
        c,
        [
          [-13, 4],
          [-9, -5],
          [-5, 4],
        ],
        W1,
      );
      c.fillStyle = W1;
      c.beginPath();
      c.arc(5, -13, 3.6, 0, 7);
      c.fill();
      break;
    case 'vort':
      st(
        2.8,
        () => {
          for (let k = 0; k < 3; k++)
            for (let i = 0; i < 9; i++) {
              const a = k * 2.094 + i * 0.27,
                q = 16 - i * 1.7;
              i ? c.lineTo(Math.cos(a) * q, Math.sin(a) * q) : c.moveTo(Math.cos(a) * q, Math.sin(a) * q);
            }
        },
        '#ecd0ff',
      );
      break;
    case 'roar':
      poly(
        c,
        [
          [0, -13],
          [7, -6],
          [9, 8],
          [-9, 8],
          [-7, -6],
        ],
        W1,
      );
      c.fillStyle = '#ffd23c';
      c.beginPath();
      c.arc(0, 11, 3, 0, 7);
      c.fill();
      st(
        1.8,
        () => {
          for (const s of [-1, 1]) {
            c.moveTo(s * 12, -6);
            c.quadraticCurveTo(s * 16, 1, s * 12, 8);
          }
        },
        '#ffe9b0',
      );
      break;
    case 'nade':
      c.fillStyle = W1;
      c.beginPath();
      c.arc(-1, 4, 9.5, 0, 7);
      c.fill();
      c.fillRect(-4, -11, 7, 6);
      st(2.2, () => {
        c.moveTo(3, -9);
        c.quadraticCurveTo(13, -9, 11, 2);
      });
      c.fillStyle = '#ff5a34';
      c.beginPath();
      c.arc(-1, 4, 3.4, 0, 7);
      c.fill();
      break;
    case 'leap':
      st(3.2, () => {
        c.moveTo(-14, 10);
        c.quadraticCurveTo(-3, -18, 10, 2);
      });
      poly(
        c,
        [
          [13, 9],
          [3, 3],
          [14, -4],
        ],
        W1,
      );
      break;
    case 'blink':
      for (const [q, al] of [
        [-9, 0.35],
        [-1, 0.6],
        [8, 1],
      ]) {
        c.globalAlpha = al;
        c.fillStyle = W1;
        c.beginPath();
        c.arc(q, -8, 3.4, 0, 7);
        c.fill();
        c.fillRect(q - 3, -4, 6, 9);
        c.fillRect(q - 3, 5, 2.4, 7);
        c.fillRect(q + 0.6, 5, 2.4, 7);
      }
      c.globalAlpha = 1;
      break;
    case 'mine':
      poly(
        c,
        [
          [-14, 9],
          [-8, 0],
          [8, 0],
          [14, 9],
        ],
        W1,
      );
      c.fillStyle = '#ff5a34';
      c.beginPath();
      c.arc(0, -4, 4, 0, 7);
      c.fill();
      st(
        1.8,
        () => {
          for (const q of [-0.8, 0, 0.8]) {
            c.moveTo(Math.sin(q) * 8, -4 - Math.cos(q) * 8);
            c.lineTo(Math.sin(q) * 13, -4 - Math.cos(q) * 13);
          }
        },
        '#ffd23c',
      );
      break;
    case 'ghost':
      c.setLineDash([3, 3]);
      st(2.4, () => {
        c.moveTo(-9, 13);
        c.lineTo(-9, -3);
        c.arc(0, -3, 9, Math.PI, 0);
        c.lineTo(9, 13);
      });
      c.setLineDash([]);
      c.fillStyle = W1;
      for (const q of [-3.5, 3.5]) {
        c.beginPath();
        c.arc(q, -3, 2, 0, 7);
        c.fill();
      }
      break;
    case 'frostb':
    case 'frost':
      st(2.4, () => {
        for (let i = 0; i < 6; i++) {
          const a = i * 1.047,
            x = Math.cos(a),
            y = Math.sin(a);
          c.moveTo(0, 0);
          c.lineTo(x * 13, y * 13);
          for (const s of [-1, 1]) {
            c.moveTo(x * 7.5, y * 7.5);
            c.lineTo(x * 7.5 + Math.cos(a + s * 0.9) * 5, y * 7.5 + Math.sin(a + s * 0.9) * 5);
          }
        }
      });
      if (id === 'frost') ((c.fillStyle = '#fff'), c.fillRect(-9, 14, 18, 3));
      break;
    case 'whirl':
      st(2.8, () => {
        for (const [y, w] of [
          [-10, 12],
          [-3, 9],
          [4, 6],
          [10, 3],
        ]) {
          c.moveTo(-w, y);
          c.quadraticCurveTo(0, y + 6, w, y);
        }
      });
      break;
    case 'legs':
      runner(3);
      st(
        1.6,
        () => {
          for (const q of [-6, 0, 6]) {
            c.moveTo(-17, q);
            c.lineTo(-10, q);
          }
        },
        '#ffd9a0',
      );
      break;
    case 'heart':
      c.fillStyle = '#0005';
      c.beginPath();
      c.arc(1, 2, 13, 0, 7);
      c.fill();
      c.fillStyle = W1;
      c.beginPath();
      c.moveTo(0, 12);
      c.bezierCurveTo(-20, -2, -11, -16, 0, -6);
      c.bezierCurveTo(11, -16, 20, -2, 0, 12);
      c.fill();
      c.fillStyle = '#3fae4a';
      c.fillRect(-1.6, -5, 3.2, 10);
      c.fillRect(-5, -1.6, 10, 3.2);
      break;
    case 'wind':
      for (const q of [-7, 3]) {
        st(4, () => {
          c.moveTo(q - 4, -9);
          c.lineTo(q + 5, 0);
          c.lineTo(q - 4, 9);
        });
      }
      st(
        1.6,
        () => {
          for (const q of [-5, 0, 5]) {
            c.moveTo(-18, q);
            c.lineTo(-14, q);
          }
        },
        '#fff0b8',
      );
      break;
    case 'sprint':
      runner(3);
      st(
        1.6,
        () => {
          for (const q of [-6, 0, 6]) {
            c.moveTo(-17, q);
            c.lineTo(-10, q);
          }
        },
        '#ffd9a0',
      );
      break;
    case 'long':
      runner(6);
      st(
        1.6,
        () => {
          for (const q of [-9, -3, 3, 9]) {
            c.moveTo(-19, q);
            c.lineTo(-6 + Math.abs(q) * -0.4, q);
          }
        },
        '#fff0b8',
      );
      break;
    case 'ram':
      st(5, () => {
        c.moveTo(-13, 6);
        c.lineTo(4, 6);
      });
      poly(
        c,
        [
          [3, -3],
          [15, 6],
          [3, 15],
        ],
        W1,
      );
      st(
        2.4,
        () => {
          c.moveTo(8, -6);
          c.lineTo(11, -14);
          c.moveTo(1, -6);
          c.lineTo(0, -14);
          c.moveTo(14, -1);
          c.lineTo(18, -7);
        },
        '#ffd23c',
      );
      break;
    case 'kick':
      st(4, () => {
        c.moveTo(-9, -6);
        c.lineTo(-2, 0);
        c.lineTo(12, -3);
        c.moveTo(-2, 0);
        c.lineTo(-6, 9);
        c.lineTo(-12, 11);
      });
      c.fillStyle = W1;
      c.beginPath();
      c.arc(-11, -11, 3.6, 0, 7);
      c.fill();
      st(
        2,
        () => {
          c.moveTo(14, -10);
          c.lineTo(17, -14);
          c.moveTo(16, -3);
          c.lineTo(20, -3);
          c.moveTo(14, 4);
          c.lineTo(17, 8);
        },
        '#ffd23c',
      );
      break;
    case 'rocket':
      c.rotate(-0.7);
      poly(
        c,
        [
          [-14, 0],
          [-22, -5],
          [-18, 0],
          [-22, 5],
        ],
        '#ffd23c',
      );
      poly(
        c,
        [
          [-13, -4],
          [5, -4],
          [14, 0],
          [5, 4],
          [-13, 4],
        ],
        W1,
      );
      poly(
        c,
        [
          [-13, -4],
          [-9, -10],
          [-5, -4],
        ],
        '#ff5a34',
      );
      poly(
        c,
        [
          [-13, 4],
          [-9, 10],
          [-5, 4],
        ],
        '#ff5a34',
      );
      break;
    case 'stim':
    case 'aid':
    case 'heal':
      if (id === 'heal') {
        c.strokeStyle = '#eaffd8';
        c.lineWidth = 2;
        for (const q of [13, 17]) {
          c.globalAlpha = q < 15 ? 0.9 : 0.5;
          c.beginPath();
          c.arc(0, 0, q, 0, 7);
          c.stroke();
        }
        c.globalAlpha = 1;
      }
      c.fillStyle = '#0005';
      c.fillRect(-4, -9, 10, 21);
      c.fillStyle = W1;
      c.fillRect(-4, -11, 8, 22);
      c.fillRect(-11, -4, 22, 8);
      if (id === 'stim')
        st(
          2,
          () => {
            for (const q of [-9, 9]) {
              c.moveTo(q, 14);
              c.lineTo(q, 8);
              c.moveTo(q - 3, 11);
              c.lineTo(q, 8);
              c.lineTo(q + 3, 11);
            }
          },
          '#ffe08a',
        );
      if (id === 'aid') {
        c.fillStyle = '#d6fff0';
        for (const [q, w] of [
          [-13, -11],
          [13, -11],
          [-13, 12],
          [13, 12],
        ]) {
          c.beginPath();
          c.arc(q, w, 2.6, 0, 7);
          c.fill();
        }
      }
      break;
    case 'bubble':
    case 'dome':
      c.strokeStyle = W1;
      c.lineWidth = 2.6;
      c.beginPath();
      if (id === 'dome') {
        c.arc(0, 7, 13, Math.PI, 0);
        c.lineTo(-13, 7);
      } else c.arc(0, 0, 13, 0, 7);
      c.stroke();
      c.globalAlpha = 0.3;
      c.fillStyle = '#cfeeff';
      c.fill();
      c.globalAlpha = 1;
      st(1.8, () => c.arc(id === 'dome' ? 0 : -1, id === 'dome' ? 6 : -1, 8.4, -2.7, -1.8));
      if (id === 'dome') {
        c.fillStyle = W1;
        c.fillRect(-4, 7, 8, 6);
      }
      break;
    case 'blast':
    case 'shock':
    case 'triple':
      for (const q of id === 'triple' ? [-0.42, 0, 0.42] : [0]) {
        c.save();
        c.rotate(-0.7 + q);
        st(2, () => {
          c.moveTo(-14, 0);
          c.lineTo(8, 0);
        });
        poly(
          c,
          [
            [15, 0],
            [7, -4],
            [7, 4],
          ],
          W1,
        );
        poly(
          c,
          [
            [-17, -4],
            [-10, 0],
            [-17, 4],
            [-14, 0],
          ],
          '#ffd9a0',
        );
        c.restore();
      }
      if (id === 'blast') {
        c.fillStyle = '#ffd23c';
        for (let i = 0; i < 8; i++) {
          c.save();
          c.translate(9, -8);
          c.rotate(i * 0.785);
          poly(
            c,
            [
              [3, -1.4],
              [9, 0],
              [3, 1.4],
            ],
            '#ffd23c',
          );
          c.restore();
        }
      }
      if (id === 'shock')
        st(
          1.9,
          () => {
            c.moveTo(2, -15);
            c.lineTo(8, -9);
            c.lineTo(5, -6);
            c.lineTo(14, 0);
          },
          '#f3d6ff',
        );
      break;
    case 'fire':
      st(
        4.6,
        () => {
          c.moveTo(-14, 10);
          c.lineTo(14, -10);
        },
        '#ffd23c',
      );
      st(
        2,
        () => {
          c.moveTo(-14, 10);
          c.lineTo(14, -10);
        },
        '#fff',
      );
      c.fillStyle = '#2b120a';
      c.beginPath();
      c.arc(0, 0, 5.4, 0, 7);
      c.fill();
      c.fillStyle = W1;
      c.beginPath();
      c.arc(0, 0, 2.6, 0, 7);
      c.fill();
      st(
        1.6,
        () => {
          c.arc(0, 0, 15, -2.4, -1.5);
          c.moveTo(-2, -18);
          c.lineTo(1, -15);
          c.lineTo(-2, -12);
        },
        '#ffd9a0',
      );
      break;
    case 'stun':
    case 'charge':
      if (id === 'stun')
        poly(
          c,
          [
            [3, -16],
            [-9, 2],
            [-1, 2],
            [-4, 16],
            [10, -4],
            [2, -4],
          ],
          W1,
        );
      else
        for (const [q, w, k] of [
          [-8, 4, 0.8],
          [1, 0, 1.15],
          [9, 6, 0.75],
        ]) {
          c.save();
          c.translate(q, w);
          c.scale(k, k);
          poly(
            c,
            [
              [0, -12],
              [6, -4],
              [2.4, -4],
              [2.4, 9],
              [-2.4, 9],
              [-2.4, -4],
              [-6, -4],
            ],
            W1,
          );
          c.restore();
        }
      break;
    case 'iron':
      poly(
        c,
        [
          [0, -14],
          [12, -9],
          [11, 4],
          [0, 15],
          [-11, 4],
          [-12, -9],
        ],
        W1,
      );
      poly(
        c,
        [
          [0, -10],
          [8.4, -6.6],
          [7.6, 2.6],
          [0, 10.4],
        ],
        '#8e9aa3',
      );
      break;
  }
  c.restore();
  c.strokeStyle = dim ? '#66757c' : '#f2f6f4';
  c.lineWidth = r * 0.09;
  c.beginPath();
  c.arc(x, y, r, 0, 7);
  c.stroke();
}
