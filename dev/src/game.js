/* the fallen: thrown back, turning, gone in under a second */
let BODY = [];
function bodies(c, dt, t) {
  for (let i = BODY.length; i--;) {
    const b = BODY[i];
    b.t += dt;
    if (b.t > 0.95) {
      BODY.splice(i, 1);
      continue;
    }
    b.vy += 1120 * dt;
    b.x += b.vx * dt;
    const y0 = b.y;
    b.y += b.vy * dt;
    for (const r of R)
      if (b.vy > 0 && b.x > r.x && b.x < r.x + r.w && y0 <= r.y + 1 && b.y >= r.y) {
        b.y = r.y;
        b.vy *= -0.18;
        b.vx *= 0.45;
        b.sp *= 0.3;
        b.rt += (b.sg * 1.5 - b.rt) * 0.5;
      }
    b.rt += b.sp * dt;
    c.save();
    c.globalAlpha = Math.min(1, (0.95 - b.t) * 2.6);
    c.translate(b.x, b.y - 14);
    c.rotate(b.rt);
    c.translate(0, 14);
    drawMerc(c, b.p, LOOK(b.p), t);
    c.restore();
    c.globalAlpha = 1;
  }
}
function fall(v, s) {
  const d = s ? Math.sign(v.x - s.x || 1) : -v.face;
  BODY.push({
    p: Object.assign({}, v, {
      A: v.A ? Object.assign({}, v.A, { flip: 0, run: 0, air: 1 }) : null,
      g: false,
      stun: 0,
      ch: 0,
      rec: 0,
      kf: 0,
    }),
    x: v.x,
    y: v.y,
    vx: d * rnd(150, 260) + v.vx * 0.3,
    vy: -rnd(230, 360),
    rt: 0,
    sp: d * rnd(3, 5.5),
    sg: d,
    t: 0,
  });
  if (BODY.length > 8) BODY.shift();
}
function zone(c, t) {
  const Z = G.Z,
    k = Z.own < 0 ? 'w' : Z.own ? 'r' : 'b',
    col = Z.own < 0 ? '#cfe0e4' : TC[Z.own],
    y = HY - 98,
    r = 62;
  c.globalCompositeOperation = 'lighter';
  GS(c, k, CX, y, 130, 0.3 + 0.08 * Math.sin(t * 3));
  for (const q of [-108, -40, 40, 108]) GS(c, k, CX + q, HY + 16, 26, 0.95);
  c.save();
  c.translate(CX, HY + 4);
  c.scale(1, 0.12);
  GS(c, k, 0, 0, 180, 0.8);
  c.restore();
  c.globalCompositeOperation = 'source-over';
  c.globalAlpha = 1;
  for (const [w, al] of [
    [12, 0.18],
    [6, 0.55],
    [2.4, 1],
  ]) {
    c.globalAlpha = al;
    c.strokeStyle = Z.con && Math.sin(t * 14) > 0 ? '#ffd23c' : col;
    c.lineWidth = w;
    c.beginPath();
    c.arc(CX, y, r, 0, 7);
    c.stroke();
  }
  if (Z.pr > 0 && Z.by >= 0) {
    c.globalAlpha = 1;
    c.strokeStyle = TC[Z.by];
    c.lineWidth = 5;
    c.beginPath();
    c.arc(CX, y, r - 11, -1.571, -1.571 + 6.283 * Z.pr);
    c.stroke();
  }
  if (Z.own >= 0 && G.state === 'play') {
    const u = (t * 1) % 1;
    c.globalAlpha = (1 - u) * 0.8;
    c.strokeStyle = col;
    c.lineWidth = 2;
    c.beginPath();
    c.arc(CX, y, r + u * 26, 0, 7);
    c.stroke();
    c.globalAlpha = 1 - u;
    txt(c, '+1', CX, y + 8 - u * 16, 22, TL[Z.own], 'center', F1, 2);
  }
  c.globalAlpha = 1;
}
/* ---------- arenas: the pictures of the second one come after the menu is up, and the toxic is drawn here ---------- */
const TUBE = [
    [0.104, 0.73, 0.33, 0.034],
    [0.2875, 0.71, 0.38, 0.026],
    [0.5, 0.74, 0.28, 0.046],
    [0.7125, 0.71, 0.38, 0.026],
    [0.896, 0.73, 0.33, 0.034],
  ],
  TILES = ['a', 'b', 'c'],
  /* what else an arena needs besides its ten ground pictures */
  MORE = [[], ['lab0.jpg', 'lab1.webp', 'lift.webp'], ['dusk.jpg', 'city.webp']],
  ready = (m) => Array.from({ length: 10 }, (_, i) => IMG[TILES[m] + i]).every(Boolean);
const fetching = [];
async function loadB(m) {
  if (!m || fetching[m] || ready(m)) return;
  fetching[m] = true;
  await Promise.all(
    [...MORE[m], ...Array.from({ length: 10 }, (_, i) => TILES[m] + i + '.webp')].map(async (f) => {
      const k = f.split('.')[0];
      if (IMG[k]) return;
      try {
        const q = new Image();
        await new Promise((ok, no) => {
          q.onload = ok;
          q.onerror = no;
          q.src = 'img/' + f;
        });
        let g = q;
        if (self.createImageBitmap)
          try {
            g = await createImageBitmap(q);
          } catch (e) {}
        IMG[k] = g;
        TOGPU.push(k);
      } catch (e) {}
    }),
  );
  fetching[m] = false;
  if (G.state === 'demo' && AR === m && MAP !== m && ready(m)) demo();
}
/* no pictures yet: plain steel, so nobody has to wait */
function plain(c) {
  for (const r of R) {
    c.fillStyle = r.k === 'b' ? '#4b4038' : r.k === 'p' ? '#4d5f66' : '#2b383e';
    c.fillRect(r.x, r.y, r.w, r.h);
    c.fillStyle = r.k === 'b' ? '#86705f' : '#8aa0a7';
    c.fillRect(r.x, r.y, r.w, 4);
  }
}
/* the toxic: a sick yellow-green, so nobody takes it for the green health */
GL.t = glow('#d2f01e');
const frac = (v) => v - Math.floor(v),
  hsh = (v) => frac(Math.sin(v * 12.9898) * 43758.5453);
let RUN = [],
  RUNM = -1;
/* pools side by side are one pool in the picture */
function runs() {
  if (RUNM === MAP) return RUN;
  RUNM = MAP;
  RUN = [];
  for (const q of [...POOL].sort((a, b) => a.x - b.x)) {
    const l = RUN[RUN.length - 1];
    if (l && l.y === q.y && q.x <= l.b + 1) l.b = q.x + q.w;
    else RUN.push({ a: q.x, b: q.x + q.w, y: q.y, g: lg(X, 0, q.y - 4, 0, q.y + 42, '#e4fb3cf0', '#a9cf10c8', '#7d9f0ac0', '#4a6206e0') });
  }
  return RUN;
}
const wave = (x, t) => Math.sin(x * 0.021 + t * 1.5) * 2.6 + Math.sin(x * 0.047 - t * 2.1) * 1.5;
function toxic(c, t, ox) {
  for (const q of runs()) {
    const a = Math.max(q.a, ox - 6),
      b = Math.min(q.b, ox + VW + 6),
      y = q.y;
    if (a >= b) continue;
    c.globalCompositeOperation = 'lighter';
    c.globalAlpha = 0.5 + 0.07 * Math.sin(t * 1.7);
    c.drawImage(
      stamp('toxg', 4, 96, (c) => {
        c.fillStyle = lg(c, 0, 0, 0, 96, '#b4d81400', '#b4d8141c', '#c8ec2070');
        c.fillRect(0, 0, 4, 96);
      }),
      a,
      y - 92,
      b - a,
      96,
    );
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    /* one line for the surface, used twice: filled and as the bright edge */
    const top = () => {
      c.beginPath();
      c.moveTo(a, y + wave(a, t));
      for (let x = Math.ceil((a + 1) / 20) * 20; x < b; x += 20) c.lineTo(x, y + wave(x, t));
      c.lineTo(b, y + wave(b, t));
    };
    top();
    c.lineTo(b, y + 42);
    c.lineTo(a, y + 42);
    c.closePath();
    c.fillStyle = q.g;
    c.fill();
    c.globalCompositeOperation = 'lighter';
    for (let i = Math.floor(a / 120); i * 120 < b; i++) {
      const x = i * 120 + 60 + Math.sin(t * 0.35 + i * 1.9) * 34,
        w = Math.min(46, x - q.a, q.b - x);
      if (w < 8) continue;
      c.globalAlpha = 0.3 + 0.12 * Math.sin(t * 0.9 + i * 2.3);
      c.drawImage(GL.t, x - w, y + 12 + 5 * Math.sin(i * 4.1), w * 2, 18);
    }
    c.globalCompositeOperation = 'source-over';
    top();
    c.globalAlpha = 1;
    c.strokeStyle = '#f6ff9c';
    c.lineWidth = 2.6;
    c.stroke();
    /* skulls in the brew and fumes over it: one look is enough to know it hurts */
    const sk = stamp('toxs', 30, 30, (c) => {
      c.translate(15, 15);
      skull(c, 0, 0, 12);
    });
    for (let i = Math.floor(a / 133); i * 133 < b; i++) {
      const x = i * 133 + 66 + Math.sin(t * 0.5 + i * 2) * 8,
        k = Math.sin(t * 1.3 + i * 1.7);
      if (x < q.a + 20 || x > q.b - 20) continue;
      c.globalAlpha = 0.72 + 0.2 * k;
      c.drawImage(sk, x - 14, y + 7 + k * 2, 28, 28);
    }
    c.globalCompositeOperation = 'lighter';
    for (let i = Math.floor(a / 62); i * 62 < b; i++) {
      const u = frac(t * 0.28 + hsh(i + 3)),
        x = i * 62 + 31 + Math.sin(t * 0.8 + i * 2.7) * 12,
        w = Math.min(20 + u * 22, x - q.a, q.b - x);
      if (w < 6) continue;
      c.globalAlpha = 0.34 * Math.sin(u * 3.14);
      c.drawImage(GL.t, x - w, y - 24 - u * 72, w * 2, 58);
    }
    c.globalCompositeOperation = 'source-over';
    /* bubbles come up, swell on the surface and pop */
    const bub = stamp('toxb', 20, 20, (c) => {
      const g = c.createRadialGradient(7, 6, 1, 10, 10, 9.5);
      g.addColorStop(0, '#ffffe0');
      g.addColorStop(0.35, '#e6fb52d0');
      g.addColorStop(1, '#7f9f0ae8');
      c.fillStyle = g;
      c.beginPath();
      c.arc(10, 10, 9, 0, 7);
      c.fill();
    });
    c.strokeStyle = '#f3ff8a';
    c.lineWidth = 1.8;
    for (let i = Math.floor(a / 52); i * 52 < b; i++) {
      const s = t * (0.3 + 0.25 * hsh(i)) + hsh(i + 7) * 9,
        u = frac(s),
        n = Math.floor(s),
        x = i * 52 + hsh(i * 3.1 + n * 1.7) * 50,
        z = 3.5 + 6 * hsh(i * 5.3 + n);
      if (x < q.a + 10 || x > q.b - 10) continue;
      const y1 = y + wave(x, t);
      if (u < 0.85) {
        const k = u < 0.5 ? u * 2 : 1,
          r = z * (0.45 + 0.55 * u);
        c.globalAlpha = Math.min(1, u * 5) * 0.95;
        c.drawImage(bub, x - r, y1 + 32 * (1 - k) - r * (0.4 + 0.5 * k), r * 2, r * 2);
      } else {
        const k = (u - 0.85) / 0.15;
        c.globalAlpha = 1 - k;
        c.beginPath();
        c.ellipse(x, y1 - 3 - 5 * k, z * (1 + k), z * (0.7 + 0.4 * k), 0, 3.3, 6.12);
        c.stroke();
      }
    }
    c.globalAlpha = 1;
  }
}
/* somebody falls in: one big splash and a hiss */
function splash(p, x) {
  const y = (POOL.find((q) => x > q.x && x < q.x + q.w) || { y: p.y }).y;
  for (const d of [-1, 0, 1]) spark(x + d * 12, y, -1.57 + d * 0.35, 9, d ? '#eaff5e' : '#c4e619', 620, 4);
  for (const d of [-14, 14]) fx({ k: 'g', x: x + d, y: y - 6, vy: -70, l: 0.7, r: 95, c: 't' });
  fx({ k: 'r', x, y, l: 0.35, r: 70, c: '#eaff5e' });
  puff(x, y - 8, 6, 1.4, 90);
  snd('land', isMe(p) ? 0.8 : 0.45, x, 0.55);
  snd('burnup', isMe(p) ? 0.5 : 0.3, x, 1.3);
}
/* everything you throw */
function thrown(c, b, t) {
  const a = Math.atan2(b.vy, b.vx),
    tm = b.p.team ? 'r' : 'b',
    foe = G.me && b.p.team !== G.me.team;
  c.save();
  if (b.t === 8) {
    if (foe && b.stuck) c.globalAlpha = 0.5;
    const y = b.y + 13 * (b.stuck ? 1 : 0);
    poly(
      c,
      [
        [b.x - 12, y],
        [b.x - 8, y - 8],
        [b.x + 8, y - 8],
        [b.x + 12, y],
      ],
      '#26332a',
    );
    c.fillStyle = '#7da35a';
    c.fillRect(b.x - 7, y - 9, 14, 2.4);
    c.globalCompositeOperation = 'lighter';
    GS(c, foe ? 'r' : 'g', b.x, y - 9, 10 + 6 * Math.sin(t * 5), 0.9);
  } else if (b.t === 6 || b.t === 7) {
    c.translate(b.x, b.y);
    c.globalCompositeOperation = 'lighter';
    GS(c, b.t === 6 ? 'p' : 'i', 0, 0, 30, 0.8);
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    c.rotate(b.x * 0.05);
    if (b.t === 6) {
      c.fillStyle = '#2b1840';
      c.beginPath();
      c.arc(0, 0, 8, 0, 7);
      c.fill();
      c.strokeStyle = '#d99cff';
      c.lineWidth = 2;
      for (const q of [0, 2.09, 4.19]) {
        c.beginPath();
        c.arc(0, 0, 5, q + t * 9, q + t * 9 + 1.3);
        c.stroke();
      }
    } else {
      c.fillStyle = '#dfeef2';
      c.fillRect(-6, -9, 12, 18);
      c.fillStyle = '#3a9cc4';
      c.fillRect(-6, -4, 12, 7);
      c.fillStyle = '#56666c';
      c.fillRect(-4, -12, 8, 3);
    }
  } else if (b.t === 10) {
    c.translate(b.x, b.y);
    c.globalCompositeOperation = 'lighter';
    GS(c, 'p', 0, 0, 30, 0.95);
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    c.fillStyle = '#4b2a78';
    c.beginPath();
    c.arc(0, 0, 9, 0, 7);
    c.fill();
    c.strokeStyle = '#f0d2ff';
    c.lineWidth = 1.6;
    for (let i = 0; i < 3; i++) {
      const q = i * 2.09 + t * 7;
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(Math.cos(q) * 13 + rnd(-3, 3), Math.sin(q) * 13 + rnd(-3, 3));
      c.stroke();
    }
  } else if (b.t === 11) {
    const [x, y] = shoulder(b.p);
    c.strokeStyle = '#0b1417b0';
    c.lineWidth = 5;
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(b.x, b.y);
    c.stroke();
    c.strokeStyle = '#c7d0d4';
    c.lineWidth = 2.4;
    c.setLineDash([5, 3]);
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(b.x, b.y);
    c.stroke();
    c.setLineDash([]);
    c.translate(b.x, b.y);
    c.rotate(a);
    c.strokeStyle = '#eef4f6';
    c.lineWidth = 4;
    c.lineCap = 'round';
    for (const s of [-1, 1]) {
      c.beginPath();
      c.moveTo(-4, 0);
      c.quadraticCurveTo(12, s * 3, 8, s * 11);
      c.stroke();
    }
  } else if (b.t === 12) {
    const mine = b.p === G.me;
    c.translate(b.x, b.y);
    c.globalCompositeOperation = 'lighter';
    GS(c, 'b', 0, 0, b.stuck ? 34 + 6 * Math.sin(t * 8) : 24, 0.95);
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    if (!b.stuck) c.rotate(a);
    poly(
      c,
      [
        [11, 0],
        [0, -6],
        [-11, 0],
        [0, 6],
      ],
      '#dff8ff',
    );
    poly(
      c,
      [
        [5, 0],
        [0, -3],
        [-5, 0],
        [0, 3],
      ],
      '#1f86b4',
    );
    if (b.stuck && mine) {
      c.globalAlpha = 0.7;
      c.strokeStyle = '#9fe8ff';
      c.lineWidth = 2;
      const u = (t * 1.4) % 1;
      c.beginPath();
      c.arc(0, 0, 12 + u * 26, 0, 7);
      c.stroke();
    }
  }
  c.restore();
  c.globalAlpha = 1;
}
/* clouds, auras and the saw */
function areas(c, t) {
  for (const f of G.F) {
    const a = Math.min(1, f.t * 2.5) * Math.min(1, (f.t0 - f.t) * 6 + 0.25),
      x = f.x,
      y = f.y,
      r = f.r,
      foe = G.me && f.team !== G.me.team,
      rim = (col, w = 2) => {
        c.globalAlpha = 0.75 * a;
        c.strokeStyle = foe ? '#ff7a6a' : col;
        c.lineWidth = w;
        c.beginPath();
        c.arc(x, y, r, 0, 7);
        c.stroke();
      },
      cloud = (g, n, al) => {
        for (let i = 0; i < n; i++) {
          const u = i * 2.4 + t * 0.5,
            d = r * (0.25 + 0.5 * ((i * 0.37) % 1)),
            X = x + Math.cos(u) * d,
            Y = y + Math.sin(u * 1.3) * d * 0.8,
            q = r * 0.62;
          c.globalAlpha = al * a;
          c.drawImage(IMG.fx, (i % 4) * 160, 0, 160, 160, X - q, Y - q, q * 2, q * 2);
          c.globalCompositeOperation = 'lighter';
          GS(c, g, X, Y, q, al * a);
          c.globalCompositeOperation = 'source-over';
        }
      };
    if (f.k === 'can') {
      cloud('i', 7, 0.3);
      rim('#c8f2ff');
    } else if (f.k === 'poi') {
      cloud('g', 7, 0.38);
      rim('#b6f06a');
    } else if (f.k === 'vort') {
      c.globalCompositeOperation = 'lighter';
      GS(c, 'p', x, y, r * 1.2, 0.8 * a);
      c.globalCompositeOperation = 'source-over';
      c.lineCap = 'round';
      for (let i = 0; i < 9; i++) {
        const q = i * 0.698 - t * 6;
        c.globalAlpha = 0.75 * a;
        c.strokeStyle = i % 3 ? '#d99cff' : '#fff';
        c.lineWidth = 2.4;
        c.beginPath();
        for (let j = 0; j < 8; j++) {
          const e = q + j * 0.22,
            d = r * (1 - j / 8);
          c.lineTo(x + Math.cos(e) * d, y + Math.sin(e) * d);
        }
        c.stroke();
      }
      c.globalAlpha = a;
      c.fillStyle = '#160822';
      c.beginPath();
      c.arc(x, y, 12, 0, 7);
      c.fill();
    } else if (f.k === 'saw') {
      c.save();
      c.translate(x, y);
      c.globalCompositeOperation = 'lighter';
      GS(c, 'o', 0, 0, r * 1.2, 0.5 * a);
      c.globalCompositeOperation = 'source-over';
      c.globalAlpha = Math.min(1, a + 0.2);
      c.rotate(t * 22 * (f.vx < 0 ? -1 : 1));
      c.beginPath();
      for (let i = 0; i < 16; i++) {
        const q = i * 0.3927;
        c.lineTo(Math.cos(q) * r * 0.98, Math.sin(q) * r * 0.98);
        c.lineTo(Math.cos(q + 0.3) * r * 0.74, Math.sin(q + 0.3) * r * 0.74);
      }
      c.closePath();
      c.fillStyle = '#aab6bb';
      c.fill();
      c.strokeStyle = '#1a2226';
      c.lineWidth = 2.5;
      c.stroke();
      c.fillStyle = '#5d6a70';
      c.beginPath();
      c.arc(0, 0, r * 0.45, 0, 7);
      c.fill();
      c.fillStyle = TC[f.team];
      c.beginPath();
      c.arc(0, 0, r * 0.2, 0, 7);
      c.fill();
      c.restore();
      if (rnd() < 0.5) spark(x, y + r * 0.6, -1.57, 2, '#ffd98a', 260);
    } else if (f.k === 'burn' || f.k === 'inf') {
      const n = f.k === 'inf' ? 16 : 12;
      c.globalCompositeOperation = 'lighter';
      GS(c, 'o', x, y, r * 1.15, 0.45 * a);
      c.globalCompositeOperation = 'source-over';
      for (let i = 0; i < n; i++) {
        const q = (i / n) * 6.283 + t * (f.k === 'inf' ? 5 : 1.6),
          d = r * (f.k === 'inf' ? 0.45 + 0.4 * ((i * 0.61) % 1) : 0.86),
          w = (f.k === 'inf' ? 30 : 22) * (1 + 0.25 * Math.sin(t * 15 + i * 2)),
          X = x + Math.cos(q) * d,
          Y = y + Math.sin(q) * d;
        c.globalAlpha = 0.85 * a;
        c.drawImage(IMG.fx, ((i + ((t * 12) | 0)) % 4) * 160, 160, 160, 160, X - w, Y - w, w * 2, w * 2);
      }
      rim('#ffb35c', 1.4);
    } else {
      const u = (t * 0.9) % 1;
      c.globalCompositeOperation = 'lighter';
      GS(c, 'g', x, y, r * 1.1, 0.34 * a);
      c.globalCompositeOperation = 'source-over';
      rim('#a5ff7a');
      c.globalAlpha = (1 - u) * 0.8 * a;
      c.strokeStyle = foe ? '#ff9d8c' : '#c9ffb0';
      c.lineWidth = 2.4;
      c.beginPath();
      c.arc(x, y, r * u, 0, 7);
      c.stroke();
      if (rnd() < 0.35) fx({ k: '+', x: x + rnd(-r, r) * 0.7, y: y + rnd(-r, r) * 0.7, vy: -50, l: 0.6 });
    }
    c.globalAlpha = 1;
  }
}
/* the newer shots: flame, grenade, frost bolt, mine, rifle round */
function bolt(c, b, t) {
  const a = Math.atan2(b.vy, b.vx);
  if (b.t === 5) {
    const u = 1 - b.life / b.l0,
      r = 8 + u * 26;
    c.save();
    c.translate(b.x, b.y);
    c.rotate(b.x * 0.05);
    c.globalCompositeOperation = 'lighter';
    c.globalAlpha = Math.min(1, (1 - u) * 1.6) * 0.9;
    c.drawImage(IMG.fx, (((b.x * 7) | 0) & 3) * 160, 160, 160, 160, -r, -r, r * 2, r * 2);
    GS(c, 'o', 0, 0, r * 1.2, 0.35 * (1 - u));
    c.restore();
    c.globalAlpha = 1;
    return;
  }
  if (b.t === 9) {
    c.save();
    c.translate(b.x, b.y);
    c.rotate(a);
    c.globalCompositeOperation = 'lighter';
    c.fillStyle = '#7fe6ff60';
    c.fillRect(-190, -3, 190, 6);
    c.fillStyle = '#fff';
    c.fillRect(-120, -1.2, 122, 2.4);
    GS(c, 'i', 0, 0, 24, 0.9);
    c.restore();
    c.globalAlpha = 1;
    return;
  }
  if (b.t === 7) {
    c.globalCompositeOperation = 'lighter';
    GS(c, 'i', b.x, b.y, 34, 0.95);
    GS(c, 'b', b.x, b.y, 50, 0.6);
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    c.save();
    c.translate(b.x, b.y);
    c.rotate(a);
    poly(
      c,
      [
        [14, 0],
        [-4, -5],
        [-12, 0],
        [-4, 5],
      ],
      '#e9fbff',
    );
    c.restore();
    if (rnd() < 0.8) fx({ k: 'g', x: b.x, y: b.y, l: 0.3, r: 16, c: 'i' });
    return;
  }
  const hot = TC[b.p.team];
  if (b.t === 6) {
    c.save();
    c.translate(b.x, b.y);
    c.rotate(b.x * 0.04);
    c.fillStyle = '#2c3a2c';
    c.beginPath();
    c.arc(0, 0, 7, 0, 7);
    c.fill();
    c.fillStyle = '#6d8a55';
    c.beginPath();
    c.arc(-1.5, -1.5, 4.6, 0, 7);
    c.fill();
    c.fillStyle = '#b8c0c2';
    c.fillRect(-2.4, -11, 4.8, 5);
    c.restore();
    c.globalCompositeOperation = 'lighter';
    GS(c, b.p.team ? 'r' : 'b', b.x, b.y, Math.sin(t * (b.life < 0.5 ? 50 : 22)) > 0 ? 22 : 10, 0.9);
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    return;
  }
  const on = b.stuck && Math.sin(t * 9) > 0,
    mine = G.me && b.p.team !== G.me.team;
  c.globalAlpha = mine && b.stuck ? 0.8 : 1;
  c.fillStyle = '#1b2226';
  poly(
    c,
    [
      [b.x - 13, b.y],
      [b.x - 8, b.y - 7],
      [b.x + 8, b.y - 7],
      [b.x + 13, b.y],
    ],
    '#2a3338',
  );
  c.fillStyle = '#77858b';
  c.fillRect(b.x - 8, b.y - 8, 16, 2.4);
  c.globalCompositeOperation = 'lighter';
  GS(c, b.p.team ? 'r' : 'b', b.x, b.y - 9, on ? 20 : 9, 1);
  c.globalCompositeOperation = 'source-over';
  c.globalAlpha = 1;
}
/* the ring that fills while a team takes the middle; used in the world and under the clock */
function zoneMark(c, x, y, r, t) {
  const Z = G.Z,
    own = Z.own;
  c.fillStyle = '#0b1417d8';
  c.beginPath();
  c.arc(x, y, r, 0, 7);
  c.fill();
  c.lineWidth = r * 0.24;
  c.strokeStyle = own < 0 ? '#ffffff70' : TC[own];
  c.beginPath();
  c.arc(x, y, r, 0, 7);
  c.stroke();
  if (Z.pr > 0 && Z.by >= 0) {
    c.strokeStyle = TL[Z.by];
    c.lineWidth = r * 0.34;
    c.beginPath();
    c.arc(x, y, r, -1.571, -1.571 + 6.283 * Z.pr);
    c.stroke();
  }
  const f = Z.con && Math.sin(t * 14) > 0 ? '#ffd23c' : own < 0 ? '#fff' : TL[own];
  c.fillStyle = f;
  c.fillRect(x - r * 0.36, y - r * 0.55, r * 0.14, r * 1.1);
  poly(
    c,
    [
      [x - r * 0.22, y - r * 0.55],
      [x + r * 0.52, y - r * 0.24],
      [x - r * 0.22, y + r * 0.08],
    ],
    f,
  );
}
/* ---------- sound, all synthesised ---------- */
let AC = null,
  out,
  mus,
  sndOn = true,
  cam = { x: CX, y: 600, sh: 0 },
  BUF = {},
  cur = null,
  want = 'menu',
  lastS = {};
const OFF = /*SOUNDS*/ {},
  LEN = { fight: 46.027, menu: 13.151 };
function audio() {
  if (AC) {
    if (AC.state !== 'running') AC.resume?.();
    return;
  }
  try {
    AC = new (window.AudioContext || window.webkitAudioContext)();
    out = AC.createGain();
    mus = AC.createGain();
    mus.gain.value = 0.34;
    const k = AC.createDynamicsCompressor();
    k.threshold.value = -14;
    k.ratio.value = 5;
    out.gain.value = 0.8;
    mus.connect(k);
    out.connect(k);
    k.connect(AC.destination);
    AC.resume?.();
    for (const n of ['fx', 'menu', 'fight'])
      fetch('snd/' + n + '.mp3')
        .then((r) => r.arrayBuffer())
        .then((b) => new Promise((y, n2) => AC.decodeAudioData(b, y, n2)))
        .then((b) => {
          BUF[n] = b;
          if (n === want) music(want, true);
        })
        .catch(() => {});
  } catch (e) {
    AC = null;
  }
}
function music(n, force) {
  want = n;
  if (!AC || !BUF[n] || (!force && cur && cur.n === n)) return;
  if (cur) {
    const o = cur;
    o.g.gain.setTargetAtTime(0, AC.currentTime, 0.25);
    o.s.stop(AC.currentTime + 1.2);
  }
  const s = AC.createBufferSource(),
    g = AC.createGain();
  s.buffer = BUF[n];
  s.loop = true;
  s.loopStart = 0.1;
  s.loopEnd = 0.1 + LEN[n];
  g.gain.setValueAtTime(0.001, AC.currentTime);
  g.gain.exponentialRampToValueAtTime(1, AC.currentTime + 0.4);
  s.connect(g);
  g.connect(mus);
  s.start(0, 0.1);
  cur = { n, s, g };
}
const vol = (x) => (x === undefined ? 1 : clamp(1.2 - Math.abs(x - cam.x) / (850 * (MAPS[MAP]?.view || 1)), 0, 1));
function snd(k, v = 1, x, rate = 1, gap = 0) {
  if (!AC || !sndOn || !BUF.fx || AC.state !== 'running') return;
  v *= vol(x);
  if (v < 0.03) return;
  const t = AC.currentTime;
  if (gap && t - (lastS[k] || -9) < gap) return;
  lastS[k] = t;
  const [o, l] = OFF[k],
    s = AC.createBufferSource(),
    g = AC.createGain();
  s.buffer = BUF.fx;
  s.playbackRate.value = rate * rnd(0.96, 1.04);
  g.gain.value = v;
  s.connect(g);
  let d = g;
  if (x !== undefined && AC.createStereoPanner) {
    const p = AC.createStereoPanner();
    p.pan.value = clamp((x - cam.x) / 700, -0.8, 0.8);
    g.connect(p);
    d = p;
  }
  d.connect(out);
  s.start(t, o, l);
}
/* ---------- effects ---------- */
let FX = [],
  NUM = [],
  SAY = [],
  FEED = [],
  SHELL = [],
  T0 = 0,
  hurtV = 0,
  flashV = 0;
const fx = (o) => {
  if (FX.length < 280) FX.push(Object.assign({ t: 0, vx: 0, vy: 0, g: 0 }, o));
};
const puff = (x, y, n, s = 1, v = 60) => {
  for (let i = 0; i < n; i++)
    fx({
      k: 's',
      x: x + rnd(-8, 8),
      y: y + rnd(-4, 2),
      vx: rnd(-v, v),
      vy: rnd(-v * 0.6, 0),
      l: rnd(0.35, 0.7),
      r: rnd(12, 24) * s,
      v: (Math.random() * 4) | 0,
    });
};
const spark = (x, y, a, n, col, v = 300, w = 1.8) => {
  for (let i = 0; i < n; i++) {
    const b = a + rnd(-0.9, 0.9),
      s = rnd(v * 0.3, v);
    fx({ k: 'l', x, y, vx: Math.cos(b) * s, vy: Math.sin(b) * s, g: 500, l: rnd(0.12, 0.3), c: col, w });
  }
};
const isMe = (p) => p && p === G.me;
/* where the end of the gun is in the picture. The rules shoot from a slightly different spot, so the flash is put on the gun and a
   shot starts there and flies dead straight to where it really goes. What it hits does not change */
const tipOf = (p) => (p && p.tip && !p.dead ? [p.x + p.tip[0], p.y + p.tip[1]] : null);
const STRAIGHT = 560;
function ease(b) {
  if (!b.o0) {
    const q = tipOf(b.p),
      [mx, my] = b.p ? muzzle(b.p) : [0, 0],
      near = q && Math.hypot(b.x - mx, b.y - my) < 240;
    b.o0 = near ? [q[0] - mx, q[1] - my, b.x, b.y] : [0, 0, b.x, b.y];
  }
  const u = Math.max(0, 1 - Math.hypot(b.x - b.o0[2], b.y - b.o0[3]) / STRAIGHT);
  return [b.o0[0] * u, b.o0[1] * u];
}
function events() {
  for (const e of G.ev) {
    if ((e.k === 'smg' || e.k === 'shot' || e.k === 'crack') && !e.b && e.p?.tip) [e.x, e.y] = tipOf(e.p) || [e.x, e.y];
    const mine = isMe(e.p),
      x = e.x;
    switch (e.k) {
      case 'smg':
        snd('smg', mine ? 0.5 : 0.28, x, 1, 0.04);
        fx({ k: 'f', x, y: e.y, a: e.a, l: 0.05, r: rnd(26, 38), v: (Math.random() * 2) | 0 });
        if (SHELL.length < 40)
          SHELL.push({
            x: x - Math.cos(e.a) * 30,
            y: e.y - Math.sin(e.a) * 30 + 4,
            vx: -Math.cos(e.a) * rnd(60, 140),
            vy: rnd(-230, -120),
            t: 0,
            a: rnd(6),
            y0: e.p.y,
          });
        if (mine) cam.sh = Math.max(cam.sh, 1.6);
        break;
      case 'shot':
        if (e.b) break;
        snd('shot', mine ? 0.85 : 0.55, x);
        setTimeout(() => snd('pump', mine ? 0.5 : 0.2, x), 300);
        fx({ k: 'f', x, y: e.y, a: e.a, l: 0.09, r: 86, v: 0 });
        fx({ k: 'g', x, y: e.y, l: 0.09, r: 70, c: 'w' });
        puff(x + Math.cos(e.a) * 20, e.y, 2, 0.8, 50);
        if (mine) cam.sh = Math.max(cam.sh, 7);
        break;
      case 'flame':
        snd('flame', mine ? 0.55 : 0.34, x, 1, 0.17);
        if (mine) cam.sh = Math.max(cam.sh, 1.2);
        break;
      case 'singe':
        fx({ k: 'e', x, y: e.y, vy: -60, l: 0.3, r: 18, v: (Math.random() * 4) | 0, a: rnd(6) });
        break;
      case 'crack':
        snd('crack', mine ? 0.9 : 0.65, x);
        fx({ k: 'f', x, y: e.y, a: e.a ?? e.p.ang, l: 0.08, r: 74, v: 1 });
        fx({ k: 'g', x, y: e.y, l: 0.1, r: 60, c: 'i' });
        if (mine) cam.sh = Math.max(cam.sh, 8);
        break;
      case 'toss':
        e.p.th = 0.36;
        e.p.tk = 0;
        snd('throw', 0.7, x);
        break;
      case 'hook':
        e.p.th = 0.4;
        e.p.tk = 2;
        snd('hookf', 0.7, x);
        break;
      case 'field': {
        const k = e.f.k,
          big = (r, c1, c2) => {
            fx({ k: 'r', x, y: e.y, l: 0.4, r, c: c1, sl: 1 });
            fx({ k: 'g', x, y: e.y, l: 0.35, r: r * 1.3, c: c2 });
          };
        if (k === 'can') {
          snd('ice', 0.8, x);
          big(90, '#c8f2ff', 'i');
        } else if (k === 'poi') {
          snd('gas', 0.85, x);
          big(62, '#b6f06a', 'g');
        } else if (k === 'vort') {
          snd('vort', 0.9, x);
          big(84, '#d9a2ff', 'p');
        } else if (k === 'saw') {
          snd('saw', 0.6, x);
          big(60, '#fff3d0', 'o');
        } else if (k === 'burn') {
          snd('burnup', 0.9, x);
          big(125, '#ffb35c', 'o');
        } else if (k === 'storm') {
          snd('storm', 0.7, x);
          big(100, '#a5ff7a', 'g');
        }
        if ((k === 'burn' || k === 'storm') && e.p) {
          e.p.th = 0.42;
          e.p.tk = 1;
        }
        break;
      }
      case 'pull':
        snd('hookp', 0.8, x);
        e.v.trail = 0.3;
        break;
      case 'burst':
        snd('gas', 0.5, x, 1.2);
        puff(x, e.y, 6, 1.2, 70);
        break;
      case 'roar':
        snd('roar', 0.95, x);
        for (let i = 0; i < 3; i++) fx({ k: 'r', x, y: e.y - 40, l: 0.35 + i * 0.12, r: 170 + i * 18, c: '#ffd98a', sl: 1 });
        fx({ k: 'g', x, y: e.y - 40, l: 0.3, r: 200, c: 'o' });
        puff(x, e.y, 10, 1.4, 160);
        cam.sh = Math.max(cam.sh, 9 * vol(x));
        break;
      case 'whirl':
        snd('whirl', 0.95, x);
        for (let i = 0; i < 22; i++) {
          const a = rnd(6.3);
          fx({
            k: 's',
            x: x + Math.cos(a) * rnd(20, 130),
            y: e.y - rnd(0, 40),
            vx: -Math.sin(a) * 120,
            vy: -rnd(260, 620),
            l: rnd(0.4, 0.8),
            r: rnd(20, 40),
            v: (Math.random() * 4) | 0,
          });
        }
        for (let i = 0; i < 3; i++) fx({ k: 'h', x, y: e.y - i * 30, l: 0.4 + i * 0.1, r: 120 });
        fx({ k: 'g', x, y: e.y - 50, l: 0.35, r: 180, c: 'i' });
        break;
      case 'blink':
        snd('blink', 0.7, x);
        for (const [X, Y] of [
          [x, e.y],
          [e.x2, e.y2],
        ]) {
          fx({ k: 'g', x: X, y: Y - 35, l: 0.3, r: 90, c: 'b' });
          fx({ k: 'r', x: X, y: Y - 35, l: 0.28, r: 60, c: '#9fe8ff' });
        }
        for (let i = 1; i < 7; i++)
          fx({ k: 'g', x: lerp(x, e.x2, i / 7), y: lerp(e.y, e.y2, i / 7) - 35, l: 0.18 + i * 0.03, r: 26, c: 'i' });
        break;
      case 'leap':
        snd('dash', 0.6, x, 0.85);
        puff(x, e.y, 8, 1.2, 120);
        e.p.trail = 0.36;
        break;
      case 'ghost':
        snd('ghost', mine ? 0.6 : 0.3, x);
        puff(x, e.y - 30, 9, 1.3, 70);
        fx({ k: 'g', x, y: e.y - 40, l: 0.4, r: 110, c: 'i' });
        break;
      case 'frost':
        snd('frost', 0.75, x);
        fx({ k: 'r', x, y: e.y, l: 0.4, r: e.r + 10, c: '#c8f2ff' });
        fx({ k: 'g', x, y: e.y, l: 0.4, r: e.r * 1.6, c: 'i' });
        spark(x, e.y, -1.57, 14, '#e9fbff', 360, 2);
        break;
      case 'fade':
        snd('land', 0.3, x);
        puff(x, e.y - 6, 4, 0.8, 30);
        fx({ k: 'g', x, y: e.y, l: 0.4, r: 46, c: 'w' });
        break;
      case 'gun':
        snd('g' + ((Math.random() * 3) | 0), mine ? 0.42 : 0.26, x, 1, 0.03);
        fx({ k: 'f', x, y: e.y, a: e.a, l: 0.055, r: rnd(40, 62), v: (Math.random() * 2) | 0 });
        if (SHELL.length < 40)
          SHELL.push({
            x: x - Math.cos(e.a) * 34,
            y: e.y - Math.sin(e.a) * 34 - 4,
            vx: -Math.cos(e.a) * rnd(60, 140),
            vy: rnd(-230, -120),
            t: 0,
            a: rnd(6),
            y0: e.p.y,
          });
        if (mine) cam.sh = Math.max(cam.sh, 2.4);
        break;
      case 'bow':
        snd('bow', 0.6, x);
        break;
      case 'rocket':
        snd('rocket', 0.6, x);
        puff(x, e.y, 3, 1, 60);
        if (mine) cam.sh = Math.max(cam.sh, 4);
        break;
      case 'ding':
        spark(x, e.y, e.a + Math.PI, 3, '#ffd98a', 260);
        fx({ k: 'g', x, y: e.y, l: 0.07, r: 15, c: 'w' });
        if (Math.random() < 0.3) snd('metal', 0.16, x, 1, 0.05);
        break;
      case 'ping':
        fx({ k: 'r', x, y: e.y, l: 0.22, r: 22, c: '#bfeaff' });
        snd('metal', 0.2, x, 1.5, 0.06);
        break;
      case 'thunk':
        snd('thunk', 0.6, x);
        spark(x, e.y, e.a + Math.PI, 9, '#fff1c4', 380, 2.2);
        fx({ k: 'g', x, y: e.y, l: 0.12, r: 40, c: 'w' });
        break;
      case 'stick':
        snd('land', 0.25, x);
        puff(x, e.y, 2, 0.6, 40);
        spark(x, e.y, e.a + Math.PI, 4, '#fff', 200);
        break;
      case 'boom': {
        const s = e.sm ? 0.55 : 1;
        snd('boom', 0.95 * s, x);
        fx({ k: 'g', x, y: e.y, l: 0.14, r: 170 * s, c: 'w' });
        fx({ k: 'g', x, y: e.y, l: 0.5, r: 190 * s, c: 'o' });
        fx({ k: 'r', x, y: e.y, l: 0.3, r: e.r + 30, c: '#fff3d0' });
        for (let i = 0; i < (e.sm ? 7 : 15); i++) {
          const a = rnd(6.3),
            d = rnd(20, 170) * s;
          fx({
            k: 'e',
            x: x + Math.cos(a) * 16 * s,
            y: e.y + Math.sin(a) * 16 * s,
            vx: Math.cos(a) * d,
            vy: Math.sin(a) * d - 50,
            l: rnd(0.4, 0.95),
            r: rnd(26, 54) * s,
            v: (Math.random() * 4) | 0,
            a: rnd(6),
          });
        }
        spark(x, e.y, -1.57, e.sm ? 9 : 22, '#ffbf5c', 680, 2.6);
        cam.sh = Math.max(cam.sh, 13 * s * vol(x));
        break;
      }
      case 'jump':
        puff(x, e.y, 3, 0.8);
        snd('jump', mine ? 0.4 : 0.14, x);
        break;
      case 'jump2':
        fx({ k: 'h', x, y: e.y, l: 0.26, r: 30 });
        snd('jump2', mine ? 0.45 : 0.15, x);
        break;
      case 'land':
        puff(x, e.y, 4, 0.9);
        snd('land', mine ? 0.45 : 0.16, x);
        e.p.land = 0.08;
        break;
      case 'dash':
        puff(x - e.p.dd * 10, e.y - 6, 7, 1.3, 90);
        snd('dash', mine ? 0.6 : 0.3, x);
        e.p.trail = 0.26;
        break;
      case 'stim':
        e.p.th = 0.42;
        e.p.tk = 1;
        snd('stim', 0.6, x);
        fx({ k: 'r', x, y: e.y - 30, l: 0.4, r: 70, c: '#a5ff7a' });
        fx({ k: 'g', x, y: e.y - 30, l: 0.4, r: 120, c: 'g' });
        plus(x, e.y, 14);
        if (e.n > 1) num(x, e.y - 90, '+' + Math.round(e.n), '#8dff6b', 26);
        break;
      case 'bubble':
        e.p.th = 0.42;
        e.p.tk = 1;
        snd('shock', 0.6, x);
        fx({ k: 'r', x, y: e.y - 40, l: 0.35, r: 80, c: '#d9a2ff' });
        break;
      case 'heal':
        snd('heal', 0.55, x);
        num(x, e.y, '+' + e.n, '#8dff6b', 26);
        plus(x, e.y + 80, 10);
        break;
      case 'mend':
        num(x, e.y, '+' + e.n, '#8dff6b', 19);
        plus(x, e.y + 80, 5);
        snd('heal', mine ? 0.35 : 0.12, x, 1.15, 0.15);
        break;
      case 'pulse':
        fx({ k: 'r', x, y: e.y, l: 0.7, r: e.r, c: e.o.team ? '#ff9d8c' : '#9dff86', sl: 1 });
        break;
      case 'orb':
        snd('orb', mine ? 0.5 : 0.12, x, mine ? 1 + (e.p.orb / 10) * 0.35 : 1);
        fx({ k: 'g', x, y: e.y, l: 0.2, r: 38, c: 'p' });
        if (mine && e.p.orb >= need(e.p)) snd('power', 0.3, undefined, 1.6);
        break;
      case 'power':
        snd('power', 0.8, x);
        fx({ k: 'g', x, y: e.y - 40, l: 0.6, r: 170, c: 'p' });
        fx({ k: 'r', x, y: e.y - 40, l: 0.5, r: 130, c: '#e2a8ff' });
        if (e.p === G.me) cam.sh = Math.max(cam.sh, 5);
        SAY.length < 2 &&
          mine &&
          SAY.push({ a: 'Orb power', m: POW.find((q) => q[0] === e.w)[1].toLowerCase() + '!', c: '#e2a8ff', t: 0 });
        break;
      case 'plant':
        snd('plant', 0.7, x);
        fx({ k: 'g', x, y: e.y, l: 0.35, r: 80, c: e.o.team ? 'r' : 'b' });
        puff(x, e.y - 14, 4, 0.8);
        break;
      case 'zap':
        snd('zap', 0.55, x);
        fx({ k: 'r', x, y: e.y, l: 0.35, r: e.r, c: '#d9a2ff' });
        fx({ k: 'g', x, y: e.y, l: 0.3, r: e.r * 1.3, c: 'p' });
        for (let i = 0; i < 7; i++) fx({ k: 'z', x, y: e.y, a: i * 0.9 + rnd(0.5), r: e.r, l: 0.22 });
        break;
      case 'burn':
        for (let i = 0; i < 4; i++)
          fx({
            k: 'e',
            x: x + rnd(-10, 10),
            y: e.y + rnd(-16, 16),
            vy: -70,
            l: rnd(0.25, 0.5),
            r: rnd(14, 26),
            v: (Math.random() * 4) | 0,
            a: rnd(6),
          });
        snd('rocket', 0.25, x, 1.5, 0.1);
        break;
      case 'wreck':
        FEED.unshift({ s: e.p, o: 1, t: 0 });
        FEED.length = Math.min(4, FEED.length);
        break;
      case 'kick':
        snd('kick', 0.8, x);
        fx({ k: 'r', x, y: e.y, l: 0.2, r: 52, c: '#fff' });
        fx({ k: 'g', x, y: e.y, l: 0.14, r: 80, c: 'w' });
        cam.sh = Math.max(cam.sh, 8 * vol(x));
        break;
      case 'dmg': {
        const o = isMe(e.src) || isMe(e.v) || !G.me;
        if (isMe(e.v)) {
          hurtV = Math.min(1, hurtV + (e.big ? 0.6 : 0.07));
          if (e.big) {
            cam.sh = Math.max(cam.sh, 7);
            navigator.vibrate?.(30);
          }
        }
        if (isMe(e.src)) snd('hit', e.big ? 0.5 : 0.2, undefined, e.big ? 0.8 : 1.2, 0.045);
        if (!o) break;
        const l = NUM.find((n) => n.v === e.v && !n.big && !e.big && n.t < 0.24);
        if (l) {
          l.n += e.n;
          l.s = l.n;
          break;
        }
        num(x + rnd(-10, 10), e.y - 14, e.n, '#ff3b2e', e.big ? 27 : 17, e.v, e.big);
        NUM[NUM.length - 1].n = e.n;
        break;
      }
      case 'tox':
        splash(e.p, x);
        break;
      case 'die':
        fall(e.v, e.src);
        /* in the toxic he goes under instead of flying off */
        if (inPool(e.v)) Object.assign(BODY[BODY.length - 1], { vx: 0, vy: -60, sp: 0.8 });
        snd('die', 0.8, x);
        for (let i = 0; i < 8; i++)
          fx({
            k: 'e',
            x: x + rnd(-12, 12),
            y: e.y + rnd(-24, 24),
            vx: rnd(-90, 90),
            vy: rnd(-120, 10),
            l: rnd(0.35, 0.7),
            r: rnd(18, 34),
            v: (Math.random() * 4) | 0,
            a: rnd(6),
          });
        spark(x, e.y, -1.57, 16, TL[e.v.team], 420, 3);
        fx({ k: 'r', x, y: e.y, l: 0.35, r: 80, c: TC[e.v.team] });
        FEED.unshift({ s: e.src, v: e.v, t: 0 });
        FEED.length = Math.min(4, FEED.length);
        if (isMe(e.src)) {
          flashV = 0.08;
          snd('kill', 0.7);
          navigator.vibrate?.(20);
        }
        break;
      case 'fan':
        snd('fan', 0.7, x);
        for (let i = 0; i < 8; i++)
          fx({
            k: 's',
            x: x + rnd(-40, 40),
            y: e.y - rnd(0, 30),
            vy: -rnd(300, 700),
            vx: rnd(-30, 30),
            l: rnd(0.4, 0.8),
            r: rnd(24, 46),
            v: (Math.random() * 4) | 0,
          });
        break;
      case 'spawn':
        fx({ k: 'c', x, y: e.y, l: 0.6, c: e.p.team });
        if (mine) snd('go', 0.35);
        break;
      case 'say':
        if (G.state !== 'demo') {
          SAY.push({ a: e.p.name, m: isMe(e.p) ? e.m.replace(/^is /, 'are ') : e.m, c: TL[e.p.team], t: 0 });
          if (SAY.length > 2) SAY.shift();
          snd('say', 0.6);
        }
        break;
      case 'cap':
        snd('power', 0.7, undefined, 1.1);
        SAY.push({ a: e.team ? 'Red team' : 'Blue team', m: 'took the middle', c: TL[e.team], t: 0 });
        if (SAY.length > 2) SAY.shift();
        fx({ k: 'r', x: CX, y: HY - 10, l: 0.7, r: 260, c: TC[e.team] });
        fx({ k: 'g', x: CX, y: HY - 50, l: 0.6, r: 260, c: e.team ? 'r' : 'b' });
        break;
      case 'mp':
        if (G.state !== 'demo') {
          const who = e.team ? 'Red team' : 'Blue team';
          SAY.push(Object.assign({ c: TL[e.team], t: 0 }, G.mode === 'koth' ? { a: who, m: '10 points left' } : { a: 'Match point', m: who.toLowerCase() }));
          snd('say', 0.7, undefined, 1.2);
        }
        break;
      case 'end': {
        const w = G.cl || e.win < 0 ? e.win : e.win === (G.me?.team || 0) ? 0 : 1;
        music('menu');
        snd(w === 0 ? 'win' : 'lose', 0.9);
        break;
      }
    }
  }
  G.ev.length = 0;
}
function plus(x, y, n) {
  for (let i = 0; i < n; i++) fx({ k: '+', x: x + rnd(-24, 24), y: y - rnd(0, 60), vy: -rnd(40, 110), l: rnd(0.4, 0.9) });
}
function num(x, y, s, c, z, v, big) {
  NUM.push({ x, y, s, c, z, t: 0, v, big, dx: rnd(-24, 24) });
  if (NUM.length > 26) NUM.shift();
}
/* ---------- screen, turned on its side when the phone is upright ---------- */
let LW = 800,
  LH = 400,
  U = 1,
  rot = false,
  DPR = 1,
  cap = 2;
const stage = $('stage'),
  coarse = matchMedia('(pointer:coarse)').matches;
function size(first) {
  const w = innerWidth,
    h = innerHeight;
  rot = h > w && (coarse || w < 560);
  LW = rot ? h : w;
  LH = rot ? w : h;
  stage.style.width = LW + 'px';
  stage.style.height = LH + 'px';
  stage.style.transform = rot ? `translate(${w}px,0) rotate(90deg)` : 'none';
  DPR = Math.min(devicePixelRatio || 1, cap);
  SQ = Math.min(3, devicePixelRatio || 1);
  TX.clear();
  STAMP.clear();
  cv.width = LW * DPR;
  cv.height = LH * DPR;
  const z = Math.min(LH / 549, LW / 900);
  BW = LW / z;
  BH = LH / z;
  VW = BW * ZM;
  VH = BH * ZM;
  const nS = z * DPR;
  U = clamp(Math.min(LH / 390, LW / 740), 0.72, 1.5);
  S = nS;
  $('menu').style.zoom = $('net').style.zoom = $('end').style.zoom = $('pause').style.zoom = $('maps').style.zoom = clamp(Math.min(LH / 375, LW / 760), 0.6, 1.6);
}
const pt = (e) => (rot ? [e.clientY, innerWidth - e.clientX] : [e.clientX, e.clientY]);
/* ---------- controls ---------- */
const btn = () => ({
  L: [56 * U + 8, LH - 62 * U, 43 * U],
  R: [162 * U + 8, LH - 54 * U, 43 * U],
  A: [LW - 178 * U, LH - 66 * U, 52 * U],
  J: [LW - 56 * U, LH - 60 * U, 45 * U],
  S: [LW - 56 * U, LH - 172 * U, 41 * U],
  P: [LW - 154 * U, LH - 192 * U, 31 * U],
  T: [58 * U + 8, LH - 174 * U, 35 * U],
});
const TT = {},
  K = {};
let lastTap = { d: 0, t: -9 },
  mouse = null,
  merc = 0,
  diff = 1;
try {
  merc = +localStorage.idm_m || 0;
  diff = +(localStorage.idm_d ?? 1);
} catch (e) {}
const me = () => (G.state === 'play' && G.me && !G.me.dead ? G.me : null);
/* the merc choices sit where the buttons were, so for the first second after dying they are neither shown nor pressed */
let deadAt = 0;
const justDied = () => !deadAt || performance.now() - deadAt < 1000;
/* the small button in the corner that asks before leaving */
const QB = () => [LW - 24 * U, 21 * U, 14 * U];
/* a special pressed up to 0.4 s too early waits and goes off the moment it is ready */
let abQ = null;
function special(m, a) {
  const bc = kit(m, 1) === 'blink' && G.B.some((b) => b.t === 12 && b.p === m);
  abQ = null;
  if (m.cd > 0 && m.cd <= 0.4 && !bc) abQ = { m, a, t: performance.now() + 600 };
  else {
    m.in.abil = true;
    m.in.abilRel = a;
  }
}
function tapDir(d) {
  const n = performance.now() / 1000;
  if (lastTap.d === d && n - lastTap.t < 0.3) {
    const m = me();
    if (m) m.in.dash = d;
    lastTap.t = -9;
  } else lastTap = { d, t: n };
}
cv.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  audio();
  if (G.state !== 'play') return;
  const [x, y] = pt(e);
  if (Math.hypot(x - QB()[0], y - QB()[1]) < 25 * U) return askLeave();
  if (G.me.dead) {
    const b = btn();
    for (const [k, d] of [
      ['L', -1],
      ['R', 1],
    ])
      if (e.pointerType !== 'mouse' && Math.hypot(x - b[k][0], y - b[k][1]) < b[k][2] * 1.25) {
        TT[e.pointerId] = { x0: x, y0: y, x, y, t: performance.now(), k: 'mv', d };
        return;
      }
    if (justDied()) return;
    for (let c = 0; c < NC; c++)
      if (Math.hypot(x - swp(c)[0], y - swp(c)[1]) < 30 * U) {
        G.me.next = c;
        snd('ui', 0.5);
      }
    for (let i = 0; i < 4; i++)
      if (Math.hypot(x - slotX(i), y - (LH - 40 * U)) < 30 * U) {
        const l = G.me.load[G.me.next],
          o = KIT[G.me.next][i];
        l[i] = (l[i] + 1) % o.length;
        saveKit();
        snd('ui', 0.5);
      }
    return;
  }
  if (e.pointerType === 'mouse') {
    mouse = [x, y];
    if (e.button === 2) {
      K.ab = true;
    } else K.fire = true;
    G.me.touch = false;
    return;
  }
  G.me.touch = true;
  const b = btn(),
    t = { x0: x, y0: y, x, y, t: performance.now() };
  const nr = (k) => Math.hypot(x - b[k][0], y - b[k][1]) < b[k][2] * 1.35;
  if (nr('T')) {
    const m = me();
    if (m) m.in.sen = true;
    t.k = 'T';
  } else if (nr('P')) {
    const m = me();
    if (m) m.in.pow = true;
    t.k = 'P';
  } else if (x < LW * 0.42) {
    t.k = 'mv';
    t.d = x < 109 * U + 8 ? -1 : 1;
    tapDir(t.d);
  } else {
    let k = 'A',
      bd = 1e9;
    for (const q of ['A', 'J', 'S']) {
      const d = Math.hypot(x - b[q][0], y - b[q][1]) - b[q][2] - (q === 'J' ? 9 * U : 0);
      if (d < bd) {
        bd = d;
        k = q;
      }
    }
    if (bd > 15 * U) return;
    t.k = k;
    if (k === 'J') {
      const m = me();
      if (m) m.in.jump = true;
    }
  }
  TT[e.pointerId] = t;
});
addEventListener('pointermove', (e) => {
  const [x, y] = pt(e);
  if (e.pointerType === 'mouse') {
    mouse = [x, y];
    return;
  }
  const t = TT[e.pointerId];
  if (!t) return;
  t.x = x;
  t.y = y;
  if (t.k === 'S' || t.k === 'A') backOut(t);
  if (t.k === 'mv') {
    const d = x < 109 * U + 8 ? -1 : 1;
    if (d !== t.d && Math.abs(x - 109 * U - 8) > 8 * U) t.d = d;
    if (y - t.y0 > 30 * U && !t.dr) {
      t.dr = true;
      const m = me();
      if (m) m.in.drop = true;
    }
    if (t.dr && y - t.y0 < 12 * U) t.dr = false;
  }
});
function up(e) {
  if (e.pointerType === 'mouse') {
    if (e.button === 2 && K.ab) {
      K.ab = false;
      const m = me();
      if (m) special(m, mAim(m));
    } else K.fire = false;
    return;
  }
  const t = TT[e.pointerId];
  if (!t) return;
  delete TT[e.pointerId];
  const m = me();
  if (m && t.k === 'S') {
    if (offable(m) && backOut(t)) return;
    const dx = t.x - t.x0,
      dy = t.y - t.y0;
    special(m, Math.hypot(dx, dy) > 12 * U ? Math.atan2(dy, dx) : null);
  }
  if (m && t.k === 'A' && backOut(t)) unload(m);
}
/* bow, rifle and shotgun fire when you let go. This lets go without firing */
function unload(m) {
  if (C(m).auto) return;
  m.was = false;
  m.ch = 0;
}
addEventListener('pointerup', up);
addEventListener('pointercancel', (e) => {
  const m = me();
  if (m && TT[e.pointerId]?.k === 'A') unload(m);
  delete TT[e.pointerId];
});
addEventListener('contextmenu', (e) => e.preventDefault());
const KEY = { KeyA: 'l', ArrowLeft: 'l', KeyD: 'r', ArrowRight: 'r' };
addEventListener('keydown', (e) => {
  if (e.repeat) return;
  const m = me();
  const k = KEY[e.code];
  if (k) {
    K[k] = 1;
    tapDir(k === 'l' ? -1 : 1);
  }
  if (!m) return;
  if (['KeyW', 'Space', 'ArrowUp'].includes(e.code)) {
    m.in.jump = true;
    e.preventDefault();
  }
  if (['KeyS', 'ArrowDown'].includes(e.code)) m.in.drop = true;
  if (e.code.startsWith('Shift')) m.in.dash = K.l ? -1 : K.r ? 1 : m.face;
  if (e.code === 'KeyQ') m.in.sen = true;
  if (e.code === 'KeyR') m.in.pow = true;
  if (e.code === 'KeyE') special(m, mouse ? mAim(m) : null);
});
addEventListener('keyup', (e) => {
  const k = KEY[e.code];
  if (k) K[k] = 0;
});
addEventListener('blur', () => {
  for (const k in K) K[k] = 0;
  for (const k in TT) delete TT[k];
});
const swp = (i) => [LW - (42 + (1 - (i % 2)) * 60) * U, LH * 0.48 + ((i / 2) | 0) * 58 * U],
  slotX = (i) => LW / 2 + (i * 66 - 66) * U,
  saveKit = () => {
    try {
      localStorage.idm_l3 = JSON.stringify(LOADS);
    } catch (e) {}
    if (NET.role === 'guest') guestHello();
  };
function mAim(m) {
  const [sx, sy] = shoulder(m),
    wx = cam.x - VW / 2 + (mouse[0] / LW) * VW,
    wy = cam.y - VH / 2 + (mouse[1] / LH) * VH;
  if (C(m).t === 'bow') {
    return lob(wx - sx, wy - sy, arrowV(Math.max(m.ch, 0.6)), AG) ?? Math.atan2(wy - sy, wx - sx);
  }
  return Math.atan2(wy - sy, wx - sx);
}
let aimA = null;
/* changed your mind: pull the thumb back inside the button's circle and let go. Nothing is fired, nothing is spent. The aim line
   is gone while you are inside, that is the only sign (he did not want a cross). Works for the special and for the weapons that fire
   when you let go. A thumb that never left the circle still fires: a tap, or a short pull */
const NOAIM = ['stim', 'storm', 'burn', 'feed', 'ghost', 'trap'],
  aimed = (m) => !NOAIM.includes(kit(m, 1)),
  /* every aimed special can be called off, only the hook always flies: he tried two ways of cancelling it and wanted it as it first was */
  offable = (m) => aimed(m) && kit(m, 1) !== 'hook';
function backOut(t) {
  const b = btn()[t.k],
    d = Math.hypot(t.x - b[0], t.y - b[1]);
  if (d > b[2] + 3 * U && Math.hypot(t.x - t.x0, t.y - t.y0) > 20 * U) t.out = true;
  return !!t.out && d < b[2] - 1 * U;
}
function readInput() {
  const m = me();
  if (!m) {
    aimA = abQ = null;
    if (G.state === 'play' && G.me?.dead) deadAt = deadAt || performance.now();
    return;
  }
  deadAt = 0;
  const n = m.in;
  if (abQ && (abQ.m !== m || performance.now() > abQ.t)) abQ = null;
  if (abQ && m.cd <= 0) special(m, abQ.a);
  n.off = false;
  n.mx = (K.r ? 1 : 0) - (K.l ? 1 : 0);
  n.aim = null;
  n.fire = false;
  n.abilAim = null;
  for (const i in TT) {
    const t = TT[i],
      dx = t.x - t.x0,
      dy = t.y - t.y0,
      far = Math.hypot(dx, dy) > 11 * U;
    if (t.k === 'mv') n.mx = t.d;
    if (t.k === 'A') {
      n.off = !C(m).auto && backOut(t);
      if (far && !n.off) aimA = Math.atan2(dy, dx);
      n.fire = true;
      n.aim = far || n.off ? aimA : null;
      t.far = far;
      n.relAim = far ? aimA : null;
    }
    if (t.k === 'S' && aimed(m) && !(offable(m) && backOut(t)) && far)
      n.abilAim = Math.atan2(dy, dx);
  }
  if (mouse && !m.touch) {
    n.aim = mAim(m);
    if (K.fire) {
      n.fire = true;
      n.relAim = n.aim;
    }
    if (K.ab) n.abilAim = mAim(m);
  }
}
/* ---------- drawing a frame ---------- */
const flakes = Array.from({ length: 110 }, () => [rnd(), rnd(), rnd(0.35, 1), rnd(6)]),
  F1 = '"Russo One",Impact,sans-serif',
  F2 = '"Saira Condensed","Arial Narrow",sans-serif';
const TX = new Map();
/* words that stay the same are painted once */
function txt(c, s, x, y, z, col, al = 'center', f = F1, o = 3) {
  if (c !== X) return txt0(c, s, x, y, z, col, al, f, o);
  const k = s + '|' + ((z * 10) | 0) + col + al[0] + (f === F1 ? 1 : 2) + o;
  let e = TX.get(k);
  if (!e) {
    if (TX.size > 420) for (const [q, v] of TX) if (T0 - v.t > 1.5) TX.delete(q);
    e = { n: 0, k: null, t: T0 };
    TX.set(k, e);
  }
  e.t = T0;
  if (!e.k) {
    if (++e.n < 10) return txt0(c, s, x, y, z, col, al, f, o);
    const q = c.getTransform().a;
    c.font = z + 'px ' + f;
    const w = c.measureText(s).width + o * 2 + 4,
      h = z * 1.5 + o * 2;
    e.w = w;
    e.h = h;
    e.a = al === 'center' ? w / 2 : al === 'right' ? w - o - 2 : o + 2;
    e.b = z * 1.08 + o;
    const [b, g] = mkc(w * q, h * q);
    g.scale(q, q);
    txt0(g, s, e.a, e.b, z, col, al, f, o);
    e.k = b;
  }
  c.drawImage(e.k, x - e.a, y - e.b, e.w, e.h);
}
function txt0(c, s, x, y, z, col, al = 'center', f = F1, o = 3) {
  c.font = z + 'px ' + f;
  c.textAlign = al;
  if (o) {
    c.lineJoin = 'round';
    c.lineWidth = o;
    c.strokeStyle = '#0b1417d0';
    c.strokeText(s, x, y);
  }
  c.fillStyle = col;
  c.fillText(s, x, y);
}
let ZM = 1,
  BW = 900,
  BH = 549,
  goT = 0,
  wasReady = 0;
function mending(dt) {
  for (const p of G.P) {
    const d = p.hp - (p.h0 ?? p.hp);
    p.h0 = p.hp;
    if (p.dead || p.gh > 0 || d <= 0 || d > p.max * 0.05) {
      p.hA = Math.max(0, (p.hA || 0) - dt * 0.2);
      continue;
    }
    p.hA = (p.hA || 0) + dt;
    if (p.hA > 0.22) {
      p.hA = 0;
      fx({ k: '+', x: p.x + rnd(-14, 14), y: p.y - rnd(24, 60), vy: -46, l: 0.7 });
    }
  }
}
/* the long arena: the camera looks ahead to the side he faces and does not move because he aims. It turns only when he really has turned, not for every glance back */
let camD = 1,
  camT = 0,
  camL = 0;
function follow(dt) {
  mending(dt);
  const m = G.me,
    V = MAPS[MAP].view || 1;
  {
    const q =
      G.state === 'demo' || !m
        ? 1.22
        : G.ready > 0
          ? lerp(V, 1.92, Math.pow(clamp((G.ready - 0.15) / 2.6, 0, 1), 1.4))
          : m.dead && V === 1
            ? 1.12
            : V;
    ZM = G.ready > 0 && G.state === 'play' ? q : lerp(ZM, q, 1 - Math.exp(-dt * 4));
    if (Math.abs(ZM - q) < 0.002) ZM = q;
    VW = BW * ZM;
    VH = BH * ZM;
    if (wasReady > 0 && G.ready <= 0 && G.state === 'play') goT = 0.75;
    wasReady = G.ready;
    goT -= dt;
  }
  let x, y;
  if (G.state === 'demo' || !m) {
    x = CX + Math.sin(T0 * 0.11) * 560;
    y = 600 + Math.sin(T0 * 0.17) * 70;
  } else if (m.dead) {
    const k = m.by && !m.by.dead ? m.by : null;
    const home = m.dead < T.RESPAWN - 2.8;
    x = home ? (m.team ? W - 420 : 420) : k ? k.x : m.x;
    y = home ? 440 : k ? k.y - 70 : Math.min(m.y, 760);
  } else {
    const a = m.in.aim,
      L = MAPS[MAP].ahead;
    if (L) {
      const d = a !== null ? (Math.cos(a) < 0 ? -1 : 1) : m.face;
      if (G.ready > 0) camL = (camD = d) * L;
      camT = d === camD ? 0 : camT + dt;
      if (camT > 0.45) camD = d;
      camL = lerp(camL, camD * L, 1 - Math.exp(-dt * 2.2));
      x = m.x + camL;
      /* nest and street both stay in the picture, not half a screen of sky */
      y = lerp(m.y - 42, 630, 0.5);
    } else {
      x = m.x + (a !== null ? Math.cos(a) * (C(m).t === 'rifle' ? 210 : 78) : m.face * 74);
      y = m.y - 42 + (a !== null ? Math.sin(a) * 34 : 0);
    }
  }
  const s = 1 - Math.exp(-dt * (m?.dead ? 3 : G.ready > 0 ? 8 : 3.9)),
    sy = 1 - Math.exp(-dt * (m?.dead ? 3 : 11));
  cam.x = lerp(cam.x, x, s);
  cam.y = lerp(cam.y, y, sy);
  cam.x = clamp(cam.x, VW / 2, W - VW / 2);
  cam.y = clamp(cam.y, Math.min(VH / 2 - 40, H / 2), H + 10 - VH / 2);
  cam.sh *= Math.exp(-dt * 9);
}
const onFoe = (m, x, y) => {
  for (const q of G.P)
    if (q.team !== m.team && !q.dead && !(q.gh > 0) && Math.abs(x - q.x) < C(q).w + 7 && y > q.y - C(q).h - 5 && y < q.y + 5)
      return true;
  for (const o of G.S) if (o.team !== m.team && Math.abs(x - o.x) < 22 && y > o.y - 40 && y < o.y + 4) return true;
  return false;
};
function arc(c, m, a, ab) {
  const k = ab ? kit(m, 1) : 0;
  if (ab && NOAIM.includes(k)) return;
  a = lim(a, ab ? 0.785 : 1.047);
  const s0 = m.ang;
  m.ang = a;
  const [sx, sy] = muzzle(m);
  m.ang = s0;
  const ca = Math.cos(a),
    sa = Math.sin(a);
  if (!ab && C(m).t === 'shot') {
    const [x, y] = shoulder(m),
      L = C(m).range + C(m).mz * 0.6,
      h = 0.34;
    let hit = false;
    for (const q of G.P)
      if (q.team !== m.team && !q.dead && !(q.gh > 0)) {
        const dx = q.x - x,
          dy = cy(q) - y,
          d = dx * ca + dy * sa,
          o = Math.abs(-dx * sa + dy * ca);
        if (d > -12 && d < L + 20 && o < 26 + Math.max(0, d) * h && !blocked(x, y, q.x, cy(q))) hit = true;
      }
    const g = Math.atan(h);
    c.fillStyle = hit ? '#ff4a38' : '#cfeef0';
    c.globalAlpha = hit ? 0.3 : 0.16;
    c.beginPath();
    c.moveTo(x, y);
    c.arc(x, y, L, a - g, a + g);
    c.closePath();
    c.fill();
    c.globalAlpha = 0.8;
    c.lineWidth = 1.8;
    c.strokeStyle = hit ? '#ff4a38' : '#dff6ff';
    c.beginPath();
    c.arc(x, y, L, a - g, a + g);
    c.stroke();
    c.globalAlpha = 1;
    return;
  }
  const line = (L, full) => {
    let t = 1;
    const x2 = sx + ca * L,
      y2 = sy + sa * L;
    for (const r of SOLID) {
      const s = seg(sx, sy, x2, y2, r.x, r.y, r.w, r.h);
      if (s < t) t = s;
    }
    const tp = (k !== 'hook' && tipOf(m)) || [sx, sy];
    let hit = false;
    for (let q = 0; q < t && !hit; q += 0.02) if (onFoe(m, lerp(sx, x2, q), lerp(sy, y2, q))) hit = true;
    const col = hit ? '#ff4a38' : full ? '#fff' : ab ? '#ffb35c' : '#7fe6ff',
      ex = lerp(sx, x2, t),
      ey = lerp(sy, y2, t);
    for (const [w, s, al] of [
      [4.4, '#0b1417', 0.45],
      [1.6, col, hit ? 1 : 0.8],
    ]) {
      c.globalAlpha = al;
      c.strokeStyle = s;
      c.lineWidth = w;
      c.beginPath();
      c.moveTo(tp[0], tp[1]);
      c.lineTo(ex, ey);
      c.stroke();
    }
    c.globalAlpha = 1;
    GS(c, full ? 'w' : hit ? 'r' : 'b', ex, ey, 14, 0.8);
    c.globalAlpha = 1;
  };
  if (!ab && C(m).t === 'rifle') return line(reach(C(m)), m.ch >= 1);
  if (k === 'rocket') return line(700);
  if (k === 'hook') return line(445);
  if (k === 'saw') {
    const d = ca >= 0 ? 1 : -1;
    c.globalAlpha = 0.8;
    c.strokeStyle = '#ffb35c';
    c.lineWidth = 2;
    c.setLineDash([8, 8]);
    c.beginPath();
    c.moveTo(sx, sy);
    c.lineTo(sx + d * 430, sy);
    c.stroke();
    c.setLineDash([]);
    c.globalAlpha = 1;
    return;
  }
  /* thrown things and arrows: the same flight as the real shot */
  const P = ab ? { can: [428, 171, 7], vort: [342, 171, 6], blink: [600, 171, 12] }[k] : [arrowV(m.ch), 0, 1];
  if (!P) return;
  const F = PH[P[2]];
  let x = sx,
    y = sy,
    vx = ca * P[0],
    vy = sa * P[0] - P[1],
    sp = Math.hypot(vx, vy);
  const dx = vx / sp,
    dy = vy / sp,
    dots = [];
  let hit = false;
  for (let i = 0; i < 48 && i * 0.025 < F.l; i++) {
    const ox = x,
      oy = y,
      h = 0.025;
    if (F.dr && sp > 342) {
      const d = Math.min(F.dr * h, sp - 342);
      sp -= d;
      vx -= dx * d;
      vy -= dy * d;
    }
    vy += (F.g || 0) * h;
    x += vx * h;
    y += vy * h;
    let s = false;
    for (const r of SOLID) if (seg(ox, oy, x, y, r.x, r.y, r.w, r.h) <= 1) s = true;
    if (s) break;
    for (const u of [0, 0.33, 0.66]) if (onFoe(m, lerp(ox, x, u), lerp(oy, y, u))) hit = true;
    dots.push([x, y]);
    if (hit) break;
  }
  const col = hit ? '#ff4a38' : ab ? '#ffb35c' : m.ch >= 1 ? '#fff' : '#9fe8ff',
    N = dots.length;
  if (!N) return;
  /* starts at the end of the gun and eases onto the true path, like the shot itself (see ease) */
  const tp = tipOf(m) || [sx, sy];
  for (const d of dots) {
    const u = Math.max(0, 1 - Math.hypot(d[0] - sx, d[1] - sy) / STRAIGHT);
    d[0] += (tp[0] - sx) * u;
    d[1] += (tp[1] - sy) * u;
  }
  c.lineCap = 'round';
  for (const [w, s, al] of [
    [4.6, '#0b1417', 0.5],
    [1.7, col, 1],
  ]) {
    c.lineWidth = w;
    c.strokeStyle = s;
    for (let i = 0; i < N; i++) {
      const p = i ? dots[i - 1] : tp;
      c.globalAlpha = al * (hit ? 1 : 1 - (0.75 * i) / 48);
      c.beginPath();
      c.moveTo(p[0], p[1]);
      c.lineTo(dots[i][0], dots[i][1]);
      c.stroke();
    }
  }
  c.fillStyle = col;
  for (let i = 1; i < N; i += 2) {
    c.globalAlpha = hit ? 1 : 1 - (0.75 * i) / 48;
    c.beginPath();
    c.arc(dots[i][0], dots[i][1], 2.7, 0, 7);
    c.fill();
  }
  if (hit) {
    const e = dots[N - 1];
    c.globalAlpha = 1;
    c.lineWidth = 2;
    c.strokeStyle = col;
    c.beginPath();
    c.arc(e[0], e[1], 9, 0, 7);
    c.stroke();
  }
  c.globalAlpha = 1;
}
const TILE = (c, v, k) => c.drawImage(IMG.fx, v * 160, k * 160, 160, 160, -1, -1, 2, 2);
let BGC = null,
  BGX = null;
function frame(dt) {
  const c = X,
    t = T0;
  c.setTransform(DPR, 0, 0, DPR, 0, 0);
  c.globalAlpha = 1;
  c.imageSmoothingQuality = 'medium';
  const Q = cam.sh * 0.6,
    sx = Q ? rnd(-Q, Q) : 0,
    sy = Q ? rnd(-Q, Q) : 0,
    ox = cam.x - VW / 2 + sx,
    oy = cam.y - VH / 2 + sy,
    z = LW / VW;
  c.save();
  c.scale(z, z);
  const px = clamp(ox / (W - VW || 1), 0, 1),
    py = clamp((oy + 60) / (H + 90 - VH || 1), 0, 1);
  {
    const bw = Math.ceil(LW * DPR * 0.5),
      bh = Math.ceil(LH * DPR * 0.5);
    if (!BGC || BGC.width !== bw || BGC.height !== bh) {
      BGC = mkc(bw, bh)[0];
      BGX = BGC.getContext('2d', { alpha: false });
    }
    const c = BGX;
    c.setTransform(bw / VW, 0, 0, bw / VW, 0, 0);
    c.globalAlpha = 1;
    if (MAP === 1) {
      /* Toxic is indoors: the wall of the laboratory, and nearer to us the glass tubes and pillars */
      c.fillStyle = '#0f1a14';
      c.fillRect(0, 0, VW, VH + 2);
      if (IMG.lab0) {
        const w = Math.max(VW * 1.45, VH * 3.4);
        c.drawImage(IMG.lab0, -px * (w - VW), -py * (w / 2.4 - VH), w, w / 2.4);
      }
      if (IMG.lab1) {
        const w = Math.max(VW * 1.85, VH * 4),
          h = w / 2.4,
          x = -px * (w - VW),
          y = -py * (h - VH);
        c.drawImage(IMG.lab1, x, y, w, h);
        /* slow bubbles rise in the tubes: middle, bottom, top and half width of each, as parts of the picture */
        c.fillStyle = '#e4ff9a';
        TUBE.forEach(([a, b, d, e], i) => {
          for (let k = 0; k < 5; k++) {
            const u = (t * (0.05 + 0.02 * ((k * 7 + i) % 4)) + k * 0.23 + i * 0.37) % 1;
            c.globalAlpha = 0.34 * Math.sin(u * 3.14);
            c.beginPath();
            c.arc(x + (a + e * 0.7 * Math.sin(k * 2.4 + i) + 0.003 * Math.sin(t * 1.3 + k)) * w, y + lerp(b, d, u) * h, 1.6 + ((k * 5 + i) % 3), 0, 7);
            c.fill();
          }
        });
        c.globalAlpha = 1;
      }
    } else if (MAP === 2) {
      /* Panelki: sunset with Vitosha and far blocks, and one row of blocks nearer to us */
      c.fillStyle = '#c0685a';
      c.fillRect(0, 0, VW, VH + 2);
      if (IMG.dusk) {
        const w = Math.max(VW * 1.3, VH * 2.9);
        c.drawImage(IMG.dusk, -px * (w - VW), -py * (w / 2.4 - VH), w, w / 2.4);
      }
      if (IMG.city) {
        const w = Math.max(VW * 1.75, VH * 3.7),
          h = w * 0.375;
        c.drawImage(IMG.city, -px * (w - VW), VH * 0.42 - py * h * 0.55, w, h);
      }
    } else {
    {
      const w = Math.max(VW * 1.12, VH * 2.3),
        h = w * 0.45;
      c.drawImage(IMG.sky, -px * (w - VW), -py * Math.max(0, h - VH) * 0.6, w, h);
      if (h < VH) c.drawImage(IMG.sky, 0, 700, 1600, 20, 0, h - 2, VW, VH - h + 2);
    }
    {
      const w = Math.max(1700, VW * 1.3),
        q = w / 2000;
      c.drawImage(IMG.far, -px * (w - VW), VH * 0.2 - py * 120, w, 560 * q);
    }
    c.globalAlpha = 0.8;
    for (let i = 0; i < 3; i++) c.drawImage(fogS, ((i * 520 + t * 9) % (VW + 900)) - 600, VH * 0.5 - py * 110 + i * 16, 900, 190);
    c.globalAlpha = 1;
    {
      const w = Math.max(2050, VW * 1.6),
        q = w / 2000,
        x = -px * (w - VW),
        y = VH * 0.02 - py * 250;
      for (const [a, h] of [
        [310, 60],
        [430, 20],
        [1560, 40],
      ])
        for (let k = 0; k < 6; k++) {
          const u = (t * 0.07 + k / 6) % 1,
            r = 26 + u * 120;
          c.globalAlpha = 0.5 * (1 - u) * Math.min(1, u * 8);
          c.drawImage(IMG.fx, (k % 4) * 160, 0, 160, 160, x + a * q + u * 150 - r, y + h * q - u * 110 - r, r * 2, r * 2);
        }
      c.globalAlpha = 1;
      c.drawImage(IMG.mid, x, y, w, 760 * q);
    }
    c.globalAlpha = 0.9;
    for (let i = 0; i < 4; i++)
      c.drawImage(fogS, VW - ((i * 420 + t * 17 + px * 320) % (VW + 1000)), VH * 0.66 - py * 150 + i * 26, 1000, 230);
    c.globalAlpha = 1;
    }
  }
  c.drawImage(BGC, 0, 0, VW, VH * (BGC.height / BGC.width) * (LW / LH));
  c.save();
  c.translate(-ox, -oy);
  /* furnace over the pit, only in the plant */
  if (!MAP) {
    c.save();
    c.translate(CX, -38);
    c.rotate(Math.sin(t * 0.7) * 0.009);
    c.globalCompositeOperation = 'lighter';
    GS(c, 'o', 0, 248, 330, 0.42 + 0.07 * Math.sin(t * 7) + 0.04 * Math.sin(t * 17));
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    c.drawImage(IMG.furn, -205, -2, 410, 440);
    c.save();
    c.translate(0, 248);
    c.rotate(t * 1.7);
    c.globalAlpha = 0.96;
    c.filter = 'none';
    c.drawImage(IMG.rotor, -106, -106, 212, 212);
    c.restore();
    c.globalCompositeOperation = 'lighter';
    GS(c, 'o', 0, 248, 120, 0.34 + 0.08 * Math.sin(t * 9));
    c.restore();
    c.globalAlpha = 1;
    c.globalCompositeOperation = 'source-over';
  }
  /* pit: green steam and the launch fan */
  if (PIT) {
    c.globalCompositeOperation = 'lighter';
    GS(c, 'g', CX, 1030, 360, 0.42 + 0.06 * Math.sin(t * 2));
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    c.fillStyle = '#0c1512';
    c.beginPath();
    c.ellipse(CX, FAN + 6, 146, 24, 0, 0, 7);
    c.fill();
    c.save();
    c.translate(CX, FAN + 6);
    c.scale(1.32, 0.215);
    c.rotate(t * 15);
    c.globalAlpha = 0.9;
    c.drawImage(IMG.rotor, -108, -108, 216, 216);
    c.rotate(0.45);
    c.globalAlpha = 0.4;
    c.drawImage(IMG.rotor, -108, -108, 216, 216);
    c.restore();
    c.globalAlpha = 1;
    c.drawImage(IMG.ring, CX - 170, FAN - 38, 340, 128);
    for (let i = 0; i < 9; i++) {
      const u = (t * 0.85 + i / 9) % 1,
        r = 24 + u * 52;
      c.globalAlpha = 0.42 * (1 - u) * Math.min(1, u * 7);
      c.drawImage(IMG.fx, (i % 4) * 160, 0, 160, 160, CX - 110 + ((i * 83) % 220) - r, FAN - u * 330 - r, r * 2, r * 2);
  }
  c.globalAlpha = 1;
  }
  if (MAP && !ready(MAP)) plain(c);
  for (let i = 0; i < 10; i++) {
    const x = i * 366,
      q = IMG[TILES[MAP] + i];
    if (q && x < ox + VW + 4 && x + 366 > ox - 4) c.drawImage(q, x, 0, 366.6, 1080);
  }
  for (const b of BAR) if (b.t <= 0) c.drawImage(IMG.barrel, b.x - 24, b.y - 56, 48, 60);
  if (G.mode === 'koth') zone(c, t);
  c.fillStyle = '#141c1f';
  if (oy < 0) {
    c.fillRect(0, oy - 9, 70, -oy + 10);
    c.fillRect(W - 70, oy - 9, 70, -oy + 10);
  }
  if (oy < 0 && MAP === 1) c.fillRect(0, oy - 9, W, -oy + 10);
  if (oy + VH > 1079) c.fillRect(0, 1079, W, 60);
  /* pickups: health and orb hubs */
  for (const k of PICK) {
    if (k.off) continue;
    const y = k.y + Math.sin(t * 3 + (k.mv ? 0 : k.x)) * 4,
      on = k.t <= 0;
    c.globalAlpha = 1;
    if (on) {
      c.globalCompositeOperation = 'lighter';
      GS(c, k.k ? 'p' : 'g', k.x, y, k.k ? 52 : 44, 0.75);
      GS(c, k.k ? 'p' : 'g', k.x, k.y + 24, 70, 0.3);
      c.globalCompositeOperation = 'source-over';
      c.globalAlpha = 1;
    }
    c.globalAlpha = on ? 1 : 0.55;
    c.drawImage(
      stamp('p' + (k.k ? 1 : 0) + (on ? 1 : 0), 34, 34, (c) => {
        const x = 17,
          y = 17,
          g = c.createRadialGradient(x - 5, y - 6, 1, x, y, 16),
          q = k.k
            ? on
              ? ['#fbe6ff', '#c25cf5', '#4a1180']
              : ['#d7dde0', '#8d989d', '#3f484c']
            : on
              ? ['#e6ffd0', '#5fbf35', '#1c5310']
              : ['#d7dde0', '#8d989d', '#3f484c'];
        g.addColorStop(0, q[0]);
        g.addColorStop(0.42, q[1]);
        g.addColorStop(1, q[2]);
        c.fillStyle = g;
        c.beginPath();
        c.arc(x, y, 15, 0, 7);
        c.fill();
        if (!k.k) {
          c.fillStyle = '#fff';
          c.fillRect(x - 2.4, y - 8, 4.8, 16);
          c.fillRect(x - 8, y - 2.4, 16, 4.8);
        }
      }),
      k.x - 17,
      y - 17,
      34,
      34,
    );
    if (k.k) {
      if (k.k === 2 && on) txt(c, '+10', k.x, y - 24, 13, '#f0d2ff', 'center', F1, 2.4);
      c.strokeStyle = '#ffffff90';
      c.lineWidth = 1.6;
      c.beginPath();
      c.arc(k.x, y, 9, t * 3, t * 3 + 2.2);
      c.moveTo(k.x + Math.cos(t * 3 + 3.1) * 6, y + Math.sin(t * 3 + 3.1) * 6);
      c.arc(k.x, y, 6, t * 3 + 3.1, t * 3 + 5);
      c.stroke();
    }
    if (!on) {
      c.globalAlpha = 0.8;
      c.strokeStyle = '#fff';
      c.lineWidth = 2.4;
      c.beginPath();
      c.arc(k.x, y, 18, -1.57, -1.57 + (1 - k.t / (k.k ? (k.k === 2 ? 30 : 15) : 20)) * 6.28);
      c.stroke();
    }
  }
  c.globalAlpha = 1;
  /* sentries */
  for (const o of G.S) {
    const col = o.team ? 'r' : 'b',
      hx = TC[o.team];
    c.globalCompositeOperation = 'lighter';
    GS(
      c,
      o.sen === 'heal' ? 'g' : o.sen === 'fire' ? 'o' : o.sen === 'stun' ? 'p' : o.sen === 'frost' ? 'i' : col,
      o.x,
      o.y,
      34,
      0.95,
    );
    GS(c, 'w', o.x, o.y, 11, 1);
    if (o.sen === 'dome') {
      const a = o.y1 ?? o.y - 190,
        b = o.y2 ?? o.y + 152,
        h = clamp(1 - o.hurt * 3, 0, 1),
        q = o.team ? '#ff9d92' : '#a8e8ff';
      c.globalAlpha = 0.3 + 0.35 * h;
      c.fillStyle = lg(c, o.x - 13, 0, o.x + 13, 0, hx + '00', q, hx + '00');
      c.fillRect(o.x - 13, a, 26, b - a);
      for (const [w, al] of [
        [7, 0.3],
        [2.4, 0.95],
      ]) {
        c.globalAlpha = al * (0.8 + 0.2 * Math.sin(t * 6));
        c.strokeStyle = q;
        c.lineWidth = w;
        c.beginPath();
        c.moveTo(o.x, a);
        c.lineTo(o.x, b);
        c.stroke();
      }
      c.globalAlpha = 0.8;
      for (let i = 0; i < 4; i++) {
        const y = a + ((t * 70 + (i * (b - a)) / 4) % (b - a));
        c.fillStyle = '#fff';
        c.fillRect(o.x - 7, y, 14, 1.8);
      }
    }
    if (o.sen === 'fire') {
      c.save();
      c.translate(o.x, o.y);
      c.rotate(o.a);
      for (const d of [1, -1])
        for (let i = 0; i < 13; i++) {
          const q = 14 + i * 12.6,
            r = (17 - i * 0.4) * (1 + 0.25 * Math.sin(t * 22 + i * 2));
          c.globalAlpha = 0.95 - i * 0.03;
          c.drawImage(
            IMG.fx,
            ((i + ((t * 14) | 0)) % 4) * 160,
            160,
            160,
            160,
            d * q - r,
            -r + Math.sin(t * 18 + i) * 2,
            r * 2,
            r * 2,
          );
        }
      c.globalAlpha = 0.9;
      c.fillStyle = '#fff2c0';
      c.fillRect(-166, -1.8, 332, 3.6);
      c.restore();
    }
    if (o.sen === 'frost') {
      for (let i = 0; i < 9; i++) {
        const u = (t * 0.22 + i / 9) % 1,
          x = o.x + Math.sin(i * 2.4 + t * 0.5) * 150,
          y = o.y + 70 - u * 120,
          r = 34 + u * 34;
        c.globalAlpha = 0.3 * Math.sin(u * 3.14);
        c.drawImage(GL.i, x - r, y - r * 0.7, r * 2, r * 1.4);
        c.drawImage(IMG.fx, (i % 4) * 160, 0, 160, 160, x - r, y - r * 0.6, r * 2, r * 1.2);
      }
      c.globalAlpha = 0.5;
      c.strokeStyle = '#c8f2ff';
      c.lineWidth = 1.4;
      for (let i = 0; i < 7; i++) {
        const a = i * 0.9 + t * 0.7,
          x = o.x + Math.cos(a) * (60 + i * 13),
          y = o.y - 10 + Math.sin(a * 1.7) * 52;
        c.beginPath();
        for (let j = 0; j < 3; j++) {
          const b = j * 1.047 + t;
          c.moveTo(x - Math.cos(b) * 4, y - Math.sin(b) * 4);
          c.lineTo(x + Math.cos(b) * 4, y + Math.sin(b) * 4);
        }
        c.stroke();
      }
    }
    if (o.sen === 'heal') {
      c.globalAlpha = 0.2 + (0.25 * o.t) / 3;
      c.fillStyle = lg(c, 0, o.y - 120, 0, o.y - 14, '#9dff8600', '#9dff86');
      c.fillRect(o.x - 15, o.y - 120, 30, 106);
    }
    if (o.sen === 'stun') {
      c.strokeStyle = '#e3b6ff';
      c.lineWidth = 1.6;
      c.globalAlpha = o.t > 4.4 ? 0.9 : 0.35;
      for (let i = 0; i < 3; i++) {
        let q = o.x,
          w = o.y - 14;
        c.beginPath();
        c.moveTo(q, w);
        for (let j = 0; j < 5; j++) {
          q += rnd(-9, 9);
          w -= rnd(5, 11);
          c.lineTo(q, w);
        }
        c.stroke();
      }
    }
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    c.fillStyle = '#0b1417d8';
    c.fillRect(o.x - 20, o.y + 15, 40, 5);
    c.fillStyle = hx;
    c.fillRect(o.x - 19, o.y + 16, (38 * o.hp) / o.max, 3);
  }
  for (const o of G.O) {
    c.globalCompositeOperation = 'lighter';
    GS(c, 'p', o.x, o.y, 17, Math.min(1, o.t) * 0.95);
    GS(c, 'w', o.x, o.y, 5, Math.min(1, o.t));
  }
  c.globalCompositeOperation = 'source-over';
  c.globalAlpha = 1;
  /* fighters */
  const L = G.P.filter((p) => !p.dead).sort((a, b) => (a === G.me) - (b === G.me));
  areas(c, t);
  bodies(c, dt, t);
  for (const p of L) {
    anim(p, dt);
    if (p.hp > (p.lhp ?? p.hp) && rnd() < dt * 7)
      fx({ k: '+', x: p.x + rnd(-20, 20), y: p.y - rnd(4, 60), vy: -rnd(40, 80), l: 0.6 });
    p.lhp = p.hp;
    p.br = (p.br || 0) + p.spin * dt * 34;
    p.land -= dt;
    const col = p.team ? 'r' : 'b';
    if (p.gh > 0 && G.me && p.team !== G.me.team);
    else if (p.g) {
      c.globalAlpha = 0.42;
      c.fillStyle = '#0a1216';
      c.beginPath();
      c.ellipse(p.x, p.y + 1, 27, 4.6, 0, 0, 7);
      c.fill();
    }
    c.globalCompositeOperation = 'lighter';
    c.save();
    c.translate(p.x, p.y);
    c.scale(1, 0.2);
    GS(c, p === G.me ? 'g' : col, 0, 0, 40, p.gh > 0 && p !== G.me ? 0 : p.g ? 0.7 : 0.12);
    c.restore();
    if (p.haste > 0) GS(c, 'o', p.x, p.y - 20, 54, 0.45 + 0.15 * Math.sin(t * 20));
    if (p.chg > 0) GS(c, 'p', p.x, p.y - 42, 66, 0.55 + 0.2 * Math.sin(t * 16));
    if (p.inv > 0) GS(c, 'i', p.x, p.y - 40, 62, 0.8);
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
    const lk = LOOK(p),
      gh = p.gh > 0 ? (G.me && p.team !== G.me.team ? 0.05 : 0.38) : 1;
    if (p.trail > 0 && gh === 1) {
      p.trail -= dt;
      for (const k of [2, 1]) {
        c.save();
        c.globalAlpha = 0.18 * k;
        c.translate(p.x - p.dd * (48 - k * 17), p.y);
        drawMerc(c, p, lk, t);
        c.restore();
      }
    }
    c.save();
    c.translate(p.x, p.y);
    c.globalAlpha = gh * (p.inv > 0 ? 0.55 + 0.3 * Math.sin(t * 24) : 1);
    drawMerc(c, p, lk, t);
    c.restore();
    c.globalAlpha = 1;
    c.globalCompositeOperation = 'lighter';
    if (p.flash > 0) GS(c, 'r', p.x, cy(p), 50, 0.6);
    if (p.iron > 0) {
      GS(c, 'p', p.x, cy(p), 62, 0.5);
      c.globalAlpha = 0.8;
      c.strokeStyle = '#e2a8ff';
      c.lineWidth = 2;
      for (let k = 0; k < 2; k++) {
        c.beginPath();
        for (let i = 0; i <= 12; i++) {
          const a = i * 0.5236 + t * (k ? 3 : -2),
            r = 44 + rnd(-6, 6);
          c.lineTo(p.x + Math.cos(a) * r, cy(p) + Math.sin(a) * r);
        }
        c.stroke();
      }
    }
    if (p.poi > 0) GS(c, 'g', p.x, cy(p), 50, 0.55);
    if (p.bub > 0) {
      c.globalAlpha = 0.18;
      c.fillStyle = '#9be4ff';
      c.beginPath();
      c.arc(p.x, cy(p), 50, 0, 7);
      c.fill();
      c.globalAlpha = 0.85;
      c.strokeStyle = '#c8f2ff';
      c.lineWidth = 2.4;
      c.stroke();
    }
    if (p.stun > 0) {
      c.strokeStyle = '#e8c2ff';
      c.lineWidth = 1.8;
      c.globalAlpha = 0.95;
      for (let i = 0; i < 4; i++) {
        let q = p.x + rnd(-20, 20),
          w = p.y - rnd(10, 74);
        c.beginPath();
        c.moveTo(q, w);
        for (let j = 0; j < 4; j++) {
          q += rnd(-12, 12);
          w += rnd(-10, 10);
          c.lineTo(q, w);
        }
        c.stroke();
      }
    }
    if (!C(p).auto && p.ch > 0.15) {
      const [mx, my] = tipOf(p) || muzzle(p);
      GS(c, p.ch >= 1 ? 'w' : 'o', mx, my, 12 + p.ch * 20, 0.9);
    }
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
  }
  if (LIFT) {
    /* the moving platform, with two small lamps so it is seen against the wall */
    const { x, y, w } = LIFT.r,
      u = x + LX;
    if (IMG.lift) c.drawImage(IMG.lift, u - 10, y - 12, w + 20, 62);
    else {
      c.fillStyle = '#8aa0a7';
      c.fillRect(u, y, w, 14);
    }
    c.globalCompositeOperation = 'lighter';
    for (const q of [14, w - 14]) GS(c, 'o', u + q, y + 30, 26, 0.4 + 0.2 * Math.sin(t * 4 + q));
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
  }
  if (POOL.length) toxic(c, t, ox);
  const m = me();
  if (m) {
    if (!C(m).auto && m.ch > 0 && !m.in.off) arc(c, m, m.ang);
    if (m.in.abilAim !== null && m.cd <= 0) arc(c, m, m.in.abilAim, true);
  }
  /* shots */
  for (const b of G.B) {
    const off = b.t === 11 ? [0, 0] : ease(b);
    if (b.t > 4) {
      c.save();
      c.translate(off[0], off[1]);
      (b.t > 5 && b.t !== 9 ? thrown : bolt)(c, b, t);
      c.restore();
      continue;
    }
    const a = Math.atan2(b.vy, b.vx),
      bg = b.t === 2 || b.t === 4,
      pu = b.t === 3;
    c.save();
    c.translate(b.x + off[0], b.y + off[1]);
    c.rotate(a);
    c.globalCompositeOperation = 'lighter';
    if (b.t === 0) {
      const hot = b.p.chg > 0;
      c.fillStyle = hot ? '#c45cffb0' : '#ffa53a90';
      c.fillRect(-40, -2.8, 42, 5.6);
      c.fillStyle = '#fff6d6';
      c.fillRect(-24, -1.2, 26, 2.4);
    } else {
      GS(c, bg ? 'o' : pu ? 'p' : 'w', 0, 0, bg || pu ? 38 : 18, 0.9);
      c.globalAlpha = 0.5;
      c.fillStyle = bg ? '#ff9a3c' : pu ? '#c87bff' : '#dff6ff';
      c.fillRect(-56, -1.4, 50, 2.8);
      c.globalCompositeOperation = 'source-over';
      c.globalAlpha = 1;
      if (b.t === 4) {
        c.fillStyle = lg(c, 0, -5, 0, 5, '#c9d1d4', '#5b666b', '#20272a');
        c.fillRect(-16, -4.4, 24, 8.8);
        poly(
          c,
          [
            [17, 0],
            [8, -4.4],
            [8, 4.4],
          ],
          '#c43b26',
        );
        poly(
          c,
          [
            [-16, -4],
            [-22, -9],
            [-9, -4],
          ],
          '#7a2c22',
        );
        poly(
          c,
          [
            [-16, 4],
            [-22, 9],
            [-9, 4],
          ],
          '#7a2c22',
        );
      } else {
        c.fillStyle = '#8a6d45';
        c.fillRect(-26, -1.1, 28, 2.2);
        poly(
          c,
          [
            [10, 0],
            [0, -3.6],
            [2, 0],
            [0, 3.6],
          ],
          bg ? '#ff6a2a' : '#d5dee2',
        );
        poly(
          c,
          [
            [-27, -4.4],
            [-17, 0],
            [-27, 4.4],
            [-24, 0],
          ],
          TL[b.p.team],
        );
        if (bg || pu) {
          c.fillStyle = pu ? '#7a2fc0' : '#b0381f';
          c.fillRect(-8, -3.8, 10, 7.6);
          c.fillStyle = '#ffd9a0';
          c.fillRect(-4, -3.8, 2, 7.6);
        }
      }
    }
    c.restore();
    if ((bg || pu) && rnd() < 0.8)
      fx({
        k: bg ? 'e' : 'g',
        x: b.x - Math.cos(a) * 14,
        y: b.y - Math.sin(a) * 14,
        l: 0.32,
        r: bg ? 12 : 18,
        c: 'p',
        v: (Math.random() * 4) | 0,
        a: rnd(6),
      });
  }
  for (let i = SHELL.length; i--;) {
    const s = SHELL[i];
    s.t += dt;
    s.vy += 900 * dt;
    s.x += s.vx * dt;
    s.y += s.vy * dt;
    if (s.y > s.y0 - 2 && s.vy > 0) {
      s.vy *= -0.35;
      s.vx *= 0.5;
      s.y = s.y0 - 2;
    }
    if (s.t > 1) {
      SHELL.splice(i, 1);
      continue;
    }
    c.save();
    c.translate(s.x, s.y);
    c.rotate(s.a + s.t * 14);
    c.fillStyle = '#6f4a16';
    c.fillRect(-4, -1.5, 8, 3);
    c.fillStyle = '#f0c45c';
    c.fillRect(-4, -1.5, 8, 1.3);
    c.restore();
  }
  for (let i = FX.length; i--;) {
    const f = FX[i];
    f.t += dt;
    if (f.t >= f.l) {
      FX.splice(i, 1);
      continue;
    }
    const u = f.t / f.l,
      q = 1 - u;
    f.vy += f.g * dt;
    f.x += f.vx * dt;
    f.y += f.vy * dt;
    switch (f.k) {
      case 's': {
        const r = f.r * (0.7 + u * 1.1);
        c.globalAlpha = q * 0.6;
        c.drawImage(IMG.fx, (f.v | 0) * 160, 0, 160, 160, f.x - r, f.y - r, r * 2, r * 2);
        break;
      }
      case 'l':
        c.globalAlpha = q;
        c.strokeStyle = f.c;
        c.lineWidth = f.w;
        c.beginPath();
        c.moveTo(f.x, f.y);
        c.lineTo(f.x - f.vx * 0.035, f.y - f.vy * 0.035);
        c.stroke();
        break;
      case 'g':
        c.globalCompositeOperation = 'lighter';
        GS(c, f.c, f.x, f.y, f.r * (0.7 + u * 0.5), q);
        c.globalCompositeOperation = 'source-over';
        break;
      case 'r':
        c.globalAlpha = q * (f.sl ? 0.75 : 1);
        c.strokeStyle = f.c;
        c.lineWidth = f.sl ? 1.5 + 3 * q : 1 + 7 * q;
        c.beginPath();
        c.arc(f.x, f.y, f.sl ? f.r * u : f.r * (1 - q * q), 0, 7);
        c.stroke();
        break;
      case 'h':
        c.globalAlpha = q;
        c.strokeStyle = '#fff';
        c.lineWidth = 3 * q + 0.5;
        c.beginPath();
        c.ellipse(f.x, f.y + 4, f.r * (0.4 + u * 0.7), f.r * 0.24 * (0.4 + u * 0.7), 0, 0, 7);
        c.stroke();
        break;
      case 'e': {
        const r = f.r * (0.75 + u * 0.9);
        c.save();
        c.translate(f.x, f.y);
        c.rotate((f.a || 0) + u);
        if (u > 0.3) {
          c.globalAlpha = Math.min(1, (u - 0.3) * 4) * q * 0.85;
          c.drawImage(IMG.fx, (f.v | 0) * 160, 0, 160, 160, -r, -r, r * 2, r * 2);
        }
        if (u < 0.62) {
          c.globalAlpha = 1 - Math.max(0, u - 0.25) / 0.37;
          c.drawImage(IMG.fx, (f.v | 0) * 160, 160, 160, 160, -r, -r, r * 2, r * 2);
        }
        c.restore();
        break;
      }
      case 'f':
        c.save();
        c.translate(f.x, f.y);
        c.rotate(f.a);
        c.globalCompositeOperation = 'lighter';
        GS(c, 'o', 10, 0, f.r * 1.25, 0.85);
        c.globalAlpha = 1;
        c.drawImage(IMG.fx, (f.v | 0) * 320, 320, 320, 160, -6, -f.r * 0.5, f.r * 2, f.r);
        c.restore();
        break;
      case 'z': {
        c.globalCompositeOperation = 'lighter';
        c.globalAlpha = q;
        c.strokeStyle = '#ecc9ff';
        c.lineWidth = 2.2 * q + 0.6;
        c.beginPath();
        c.moveTo(f.x, f.y);
        for (let j = 1; j < 6; j++) {
          const d = (f.r * j) / 5;
          c.lineTo(f.x + Math.cos(f.a) * d + rnd(-9, 9), f.y + Math.sin(f.a) * d + rnd(-9, 9));
        }
        c.stroke();
        c.globalCompositeOperation = 'source-over';
        break;
      }
      case '+':
        c.globalAlpha = q;
        c.fillStyle = '#a5ff7a';
        c.fillRect(f.x - 1.5, f.y - 5, 3, 10);
        c.fillRect(f.x - 5, f.y - 1.5, 10, 3);
        break;
      case 'c':
        c.globalCompositeOperation = 'lighter';
        c.globalAlpha = q;
        c.fillStyle = TC[f.c];
        c.fillRect(f.x - 24 * q, f.y - 300, 48 * q, 300);
        c.fillStyle = '#fff';
        c.fillRect(f.x - 7 * q, f.y - 300, 14 * q, 300);
        c.globalCompositeOperation = 'source-over';
        break;
    }
    c.globalAlpha = 1;
  }
  /* bars. Where the camera is further out, they and the damage numbers keep their size on the screen */
  const big = MAPS[MAP].view ? clamp(ZM, 1, 1.6) : 1;
  for (const p of L) {
    if (p.gh > 0 && G.me && p.team !== G.me.team) continue;
    c.save();
    c.translate(p.x, p.y - CLS[p.cls].h - 13);
    c.scale(big, big);
    const x = 0,
      y = -12,
      w = 56,
      own = p === G.me,
      col = own ? '#7be04f' : TC[p.team];
    c.fillStyle = '#0b1417d8';
    c.fillRect(x - w / 2 - 1.5, y - 1.5, w + 3, 12);
    c.fillStyle = col;
    c.fillRect(x - w / 2, y, (w * p.hp) / p.max, 5.5);
    c.fillStyle = '#ffffff48';
    c.fillRect(x - w / 2, y, (w * p.hp) / p.max, 1.8);
    {
      const n = stamN(p),
        s = w / n;
      for (let i = 0; i < n; i++) {
        const z = s * Math.min(1, n - i) - 1.6;
        c.fillStyle = '#ffffff30';
        c.fillRect(x - w / 2 + i * s, y + 7, z, 2.4);
        c.fillStyle = p.st >= DCOST[kit(p, 0)] ? '#fff' : '#ffb35c';
        c.fillRect(x - w / 2 + i * s, y + 7, Math.min(z, (s - 1.6) * clamp(p.st - i, 0, 1)), 2.4);
      }
    }
    const st =
      p.stun > 0
        ? ['Stunned', '#e2a8ff']
        : p.chg > 0
          ? ['Rage', '#e2a8ff']
          : p.iron > 0
            ? ['Shock skin', '#e2a8ff']
            : p.poi > 0
              ? ['Poisoned', '#b6f06a']
              : p.slow > 0
                ? ['Slowed', '#9fe8ff']
                : p.haste > 0
                  ? ['Haste', '#ffb35c']
                  : [p.name, own ? '#c9ffb0' : TL[p.team]];
    txt(c, st[0], x, y - 5, 13, st[1], 'center', F2, 2.6);
    c.restore();
  }
  for (let i = NUM.length; i--;) {
    const n = NUM[i];
    n.t += dt;
    if (n.t > 0.85) {
      NUM.splice(i, 1);
      continue;
    }
    const u = n.t / 0.85,
      k = n.t < 0.09 ? 1.5 - n.t * 5.5 : 1;
    c.globalAlpha = u > 0.6 ? (1 - u) / 0.4 : 1;
    txt(c, n.s, n.x + n.dx * u, n.y - 46 * Math.sqrt(u), n.z * k * big, n.c, 'center', F1, 3.4);
    c.globalAlpha = 1;
  }
  c.restore();
  /* fog, snow and a darkened edge */
  c.globalAlpha = 0.5;
  for (let i = 0; i < 2; i++)
    c.drawImage(
      fogS,
      ((((i * 860 + t * 30 - ox * 1.15) % (VW + 1000)) + VW + 1000) % (VW + 1000)) - 900,
      VH - 125 + i * 16,
      1000,
      190,
    );
  c.fillStyle = '#fff';
  for (let b = 0; b < 3; b++) {
    c.globalAlpha = 0.38 + b * 0.17;
    c.beginPath();
    for (let i = MAP ? 999 : b; i < flakes.length; i += 3) {
      const f = flakes[i],
        d = 0.35 + b * 0.22 + f[2] * 0.2,
        x = (((f[0] * VW + t * -46 * d - ox * d * 1.1 + Math.sin(t + f[3]) * 14) % VW) + VW) % VW,
        y = (((f[1] * VH + t * 70 * d - oy * d * 1.1) % VH) + VH) % VH,
        s = d * 2.5;
      c.rect(x, y, s, s);
    }
    c.fill();
  }
  c.globalAlpha = 1;
  if (!frame.v) {
    const [k, x] = mkc(256, 128),
      g = x.createRadialGradient(128, 58, 40, 128, 64, 150);
    g.addColorStop(0, '#04101800');
    g.addColorStop(1, '#041018b8');
    x.fillStyle = g;
    x.fillRect(0, 0, 256, 128);
    frame.v = k;
  }
  c.drawImage(frame.v, 0, 0, VW, VH);
  c.restore();
  if (G.state === 'play' || G.state === 'end') hud(c, dt);
}

let vg;
/* the end of a match: a call at one minute, a tick for each of the last ten seconds, and "next kill wins" when it is level at 0:00.
   Every phone works it out from the clock and the score it already has */
const lastWin = () => G.state === 'play' && G.time <= 0 && G.score[0] === G.score[1];
let clkWas = 0;
function clock() {
  const a = clkWas,
    b = G.time,
    s = Math.ceil(b);
  clkWas = b;
  if (G.state !== 'play' || G.ready > 0 || a - b > 3 || a <= b) return;
  const call = (o) => {
    SAY.push(Object.assign({ t: 0 }, o));
    if (SAY.length > 2) SAY.shift();
  };
  if (a > 60 && b <= 60) {
    const d = G.score[G.me.team] - G.score[1 - G.me.team];
    call({ a: '1 minute left', m: d > 0 ? 'Ahead by ' + d : d < 0 ? 'Behind by ' + -d : 'Dead level', c: '#ffb35c' });
    snd('go', 0.45);
  }
  if (s > 0 && s <= 10 && s < Math.ceil(a)) snd('tick', s > 3 ? 0.4 : 0.6, undefined, s > 3 ? 1 : 1.35);
  if (a > 0 && lastWin()) snd('go', 0.6);
}
function hud(c, dt) {
  clock();
  const m = G.me,
    t = T0;
  hurtV = Math.max(0, hurtV - dt * 1.7);
  flashV = Math.max(0, flashV - dt);
  const low = m.dead ? 0 : clamp(1 - m.hp / m.max / 0.35, 0, 1) * (0.55 + 0.25 * Math.sin(t * 6)),
    red = m.dead ? 0.5 : Math.max(hurtV * 0.8, low);
  if (red > 0.01) {
    if (!vg) {
      const [k, x] = mkc(128, 64),
        g = x.createRadialGradient(64, 32, 16, 64, 32, 68);
      g.addColorStop(0, '#c8201800');
      g.addColorStop(1, '#c82018');
      x.fillStyle = g;
      x.fillRect(0, 0, 128, 64);
      vg = k;
    }
    c.globalAlpha = red;
    c.drawImage(vg, 0, 0, LW, LH);
    c.globalAlpha = 1;
  }
  if (flashV > 0) {
    c.globalAlpha = flashV;
    c.fillStyle = '#fff';
    c.fillRect(0, 0, LW, LH);
    c.globalAlpha = 1;
  }
  /* score */
  const mx = LW / 2,
    h = 38 * U;
  c.fillStyle = '#0b1417d8';
  poly(c, [
    [mx - 46 * U, 0],
    [mx + 46 * U, 0],
    [mx + 38 * U, h],
    [mx - 38 * U, h],
  ]);
  c.fill();
  const s = Math.ceil(G.time);
  txt(
    c,
    ((s / 60) | 0) + ':' + String(s % 60).padStart(2, '0'),
    mx,
    25 * U,
    20 * U,
    s <= 30 ? '#ffb35c' : '#fff',
    'center',
    F1,
    0,
  );
  for (const q of [0, 1]) {
    const d = q ? 1 : -1;
    c.fillStyle = q ? '#a52c20' : '#1c7d98';
    poly(c, [
      [mx + d * 48 * U, 0],
      [mx + d * 100 * U, 0],
      [mx + d * 92 * U, h],
      [mx + d * 40 * U, h],
    ]);
    c.fill();
    txt(
      c,
      G.score[q],
      mx + d * 70 * U,
      (G.score[q] > 99 ? 26 : 28) * U,
      (G.score[q] > 99 ? 20 : 25) * U,
      '#fff',
      'center',
      F1,
      0,
    );
    G.P.filter((p) => p.team === q).forEach((p, i) => {
      const x = mx + d * (120 + i * 38) * U,
        y = 20 * U,
        r = 16 * U,
        b = 36 * U,
        fk = stamp('f' + LOOK(p) + q + (p.dead ? 1 : 0) + (p === m ? 1 : 0) + ((U * 50) | 0), b, b, (c) => {
          const x = b / 2,
            y = b / 2;
          c.fillStyle = p.dead ? '#20282b' : q ? '#6d2019' : '#17556a';
          c.beginPath();
          c.arc(x, y, r, 0, 7);
          c.fill();
          c.save();
          c.beginPath();
          c.arc(x, y, r, 0, 7);
          c.clip();
          c.globalAlpha = p.dead ? 0.25 : 1;
          c.translate(x - 1 * U, y + 3 * U);
          c.scale(d < 0 ? U : -U, U);
          face(c, LOOK(p), 0, -3, 38);
          c.restore();
          c.strokeStyle = p === m ? '#7be04f' : TC[q];
          c.lineWidth = 2 * U;
          c.beginPath();
          c.arc(x, y, r, 0, 7);
          c.stroke();
        });
      c.drawImage(fk, x - b / 2, y - b / 2, b, b);
      if (p.dead) {
        skull(c, x, y - 3 * U, 9 * U);
        txt(c, Math.ceil(p.dead), x, y + 17 * U, 13 * U, '#fff');
      } else {
        c.fillStyle = '#0b1417d8';
        c.fillRect(x - 15 * U, y + 18 * U, 30 * U, 5 * U);
        c.fillStyle = p === m ? '#7be04f' : TC[q];
        c.fillRect(x - 14 * U, y + 19 * U, 28 * U * clamp(p.hp / p.max, 0, 1), 3 * U);
      }
    });
  }
  if (G.mode === 'koth' && G.ready <= 1.05) {
    const x = mx,
      y = 58 * U;
    zoneMark(c, x, y, 13 * U, t);
    const o = ((CX - cam.x) / VW) * LW + mx;
    if (!m.dead && G.ready <= 0 && (o < 20 || o > LW - 20)) {
      const s = o < mx ? -1 : 1,
        ax = s < 0 ? 26 * U : LW - 26 * U;
      c.globalAlpha = 0.8;
      zoneMark(c, ax - s * 4 * U, LH * 0.32, 11 * U, t);
      chev(c, ax + s * 13 * U, LH * 0.32, s < 0 ? Math.PI : 0, 14 * U, '#fff');
      c.globalAlpha = 1;
    }
  }
  /* minimap */
  const k = 0.034 * U,
    ix = 14,
    iy = 10;
  if (G.ready > 1.1) c.globalAlpha = 0;
  {
    const w = W * k,
      h = (H - 120) * k;
    c.drawImage(
      stamp('map' + MAP + '_' + ((U * 50) | 0), w, h, (c) => {
        c.fillStyle = '#0b1417a8';
        c.fillRect(0, 0, w, h);
        c.fillStyle = '#7f979d';
        for (const r of R) {
          if (r.t === 3) continue;
          const y = Math.max(0, r.y - 120);
          c.fillRect(r.x * k, y * k, r.w * k, Math.max(1.4, Math.min(r.y + r.h, H) * k - 120 * k - y * k));
        }
        c.fillStyle = '#cdee1c';
        for (const q of POOL) c.fillRect(q.x * k, (q.y - 120) * k, q.w * k, 42 * k);
      }),
      ix,
      iy,
      w,
      h,
    );
  }
  if (LIFT) {
    c.fillStyle = '#7f979d';
    c.fillRect(ix + (LIFT.r.x + LX) * k, iy + (LIFT.r.y - 120) * k, LIFT.r.w * k, 1.6);
  }
  for (const p of G.P)
    if (!p.dead && !(p.gh > 0 && p.team !== m.team)) {
      c.fillStyle = p === m ? '#a5ff7a' : TC[p.team];
      c.beginPath();
      c.arc(ix + p.x * k, iy + (p.y - 150) * k, 2.6 * U, 0, 7);
      c.fill();
    }
  if (G.mode === 'koth') {
    c.strokeStyle = G.Z.own < 0 ? '#fff' : TC[G.Z.own];
    c.lineWidth = 1.5 * U;
    c.strokeRect(ix + (CX - 120) * k, iy + (HY - 280) * k, 240 * k, 170 * k);
  }
  c.globalAlpha = 1;
  FEED.forEach((f, i) => {
    f.t += dt;
    if (f.t > 5) return;
    c.globalAlpha = clamp(5 - f.t, 0, 1);
    const y = (66 + i * 19) * U,
      x = LW - 16 * U;
    const vn = f.o ? 'a sentry' : f.v.name;
    c.font = 15 * U + 'px ' + F2;
    const w = c.measureText(vn).width;
    txt(c, vn, x, y, 15 * U, f.o ? '#fff' : TL[f.v.team], 'right', F2);
    const a = f.o ? ' wrecked ' : ' killed ';
    if (f.s) {
      const w2 = ((c.font = 15 * U + 'px ' + F2), c.measureText(a).width);
      txt(c, a, x - w, y, 15 * U, '#fff', 'right', F2);
      txt(c, f.s.name, x - w - w2, y, 15 * U, TL[f.s.team], 'right', F2);
    } else {
      c.fillStyle = '#fff';
    }
    c.globalAlpha = 1;
  });
  for (let i = SAY.length; i--;) {
    const q = SAY[i];
    q.t += dt;
    if (q.t > 2.2) {
      SAY.splice(i, 1);
      continue;
    }
    const z = q.t < 0.14 ? 1.8 - q.t * 5.7 : 1;
    c.save();
    c.globalAlpha = q.t > 1.8 ? (2.2 - q.t) / 0.4 : 1;
    c.font = 30 * U + 'px ' + F1;
    const sw = c.measureText(q.m).width + 24 * U,
      rt = m && m.dead && m.by ? LW - 308 * U : LW - 20 * U,
      ft = Math.min(1, (rt - 20 * U) / sw);
    c.translate(Math.min(mx, rt - (sw * ft) / 2), (84 + i * 56 + (G.state === 'play' && G.time <= 10 ? (G.mode === 'koth' ? 74 : 50) : 0)) * U);
    c.scale(ft, ft);
    c.transform(1, 0, -0.12, 1, 0, 0);
    c.scale(z, z);
    txt(c, q.a, 0, 0, 19 * U, q.c);
    txt(c, q.m, 0, 28 * U, 30 * U, '#fff', 'center', F1, 5);
    c.restore();
  }
  if (G.state === 'play') {
    if (G.ready > 1.05) versus(c, mx);
    if (G.ready > 0 && G.ready <= 3) {
      const n = Math.ceil(G.ready),
        u = n - G.ready;
      txt(c, n, mx, LH * 0.52, (96 - 26 * Math.min(1, u * 5)) * U, '#fff', 'center', F1, 9);
    } else if (goT > 0) {
      c.globalAlpha = Math.min(1, goT * 3);
      txt(c, 'Fight!', mx, LH * 0.44, (64 + Math.max(0, goT - 0.6) * 260) * U, '#ffb35c', 'center', F1, 9);
      c.globalAlpha = 1;
    }
    if (G.ready <= 0 && G.time > 0 && G.time <= 10) {
      const n = Math.ceil(G.time),
        u = n - G.time;
      txt(c, n, mx, (G.mode === 'koth' ? 116 : 92) * U, (46 + 16 * Math.max(0, 1 - u * 5)) * U, n > 3 ? '#fff' : '#ffb35c', 'center', F1, 7);
    } else if (lastWin())
      txt(
        c,
        G.mode === 'koth' ? 'Next point wins' : 'Next kill wins',
        mx,
        (G.mode === 'koth' ? 98 : 86) * U,
        (25 + 1.5 * Math.sin(t * 5)) * U,
        '#ffb35c',
        'center',
        F1,
        6,
      );
    if (G.cl && performance.now() - NET.rx > 2000) txt(c, 'Waiting for ' + NET.hostName + '…', mx, LH * 0.36, 24 * U, '#fff');
    if (G.ready <= 0 && !m.dead) hint(c, m, mx);
  }
  if (G.state === 'play') {
    const [x, y, z] = QB();
    c.fillStyle = '#0b1417b0';
    c.beginPath();
    c.arc(x, y, z, 0, 7);
    c.fill();
    c.fillStyle = '#dff0f0';
    c.fillRect(x - 5.5 * U, y - 6 * U, 4 * U, 12 * U);
    c.fillRect(x + 1.5 * U, y - 6 * U, 4 * U, 12 * U);
  }
  if (m.dead && G.state === 'play') {
    txt(c, 'Respawn in ' + Math.ceil(m.dead), mx, LH - 86 * U, 22 * U, '#fff');
    if (m.by) {
      const w = 196 * U,
        x = LW - w - 104 * U,
        y = 74 * U;
      c.fillStyle = '#7d1c14ec';
      c.fillRect(x, y, w, 64 * U);
      c.save();
      c.beginPath();
      c.rect(x, y, w, 64 * U);
      c.clip();
      c.translate(x + w - 24 * U, y + 38 * U);
      c.scale(-U, U);
      face(c, LOOK(m.by), 0, -6, 64);
      c.restore();
      txt(c, 'Killed by ' + m.by.name, x + 12 * U, y + 22 * U, 17 * U, '#fff', 'left', F1, 0);
      for (let i = 0; i < 4; i++) icon(c, KIT[m.by.cls][i][m.by.load[m.by.cls][i]][0], x + (26 + i * 38) * U, y + 44 * U, 14 * U);
    }
    const pickNow = !justDied();
    if (pickNow) {
      c.fillStyle = '#0b1417c8';
      c.fillRect(mx - 104 * U, LH - 76 * U, 272 * U, 72 * U);
    }
    for (let i = 0; pickNow && i < 4; i++) {
      const o = KIT[m.next][i][m.load[m.next][i]];
      icon(c, o[0], slotX(i), LH - 44 * U, 23 * U);
      txt(c, o[1], slotX(i), LH - 9 * U, 12 * U, '#d5e6e6', 'center', F2, 0);
    }
    if (pickNow) txt(c, CLS[m.next].name + ', ' + CLS[m.next].role, LW - 16 * U, swp(0)[1] - 34 * U, 16 * U, '#fff', 'right');
    for (let q = 0; pickNow && q < NC; q++) {
      const [x, y] = swp(q),
        r = 25 * U;
      c.fillStyle = m.next === q ? '#2b6577' : '#20383f';
      c.beginPath();
      c.arc(x, y, r, 0, 7);
      c.fill();
      c.save();
      c.beginPath();
      c.arc(x, y, r, 0, 7);
      c.clip();
      c.translate(x, y);
      c.scale(U, U);
      face(c, q * 2 + m.team, 0, 0, 58);
      c.restore();
      c.lineWidth = (m.next === q ? 4 : 1.5) * U;
      c.strokeStyle = m.next === q ? '#fff' : '#ffffff60';
      c.beginPath();
      c.arc(x, y, r, 0, 7);
      c.stroke();
    }
  } else if (G.state === 'play' && G.ready <= 1.05) {
    if ((m.touch !== false && coarse) || m.touch) pads(c, m);
    else slots(c, m);
  }
}
function skull(c, x, y, r) {
  c.fillStyle = '#fff';
  c.beginPath();
  c.arc(x, y - r * 0.12, r * 0.78, 0, 7);
  c.fill();
  c.fillRect(x - r * 0.42, y + r * 0.3, r * 0.84, r * 0.62);
  c.fillStyle = '#20282b';
  for (const s of [-1, 1]) {
    c.beginPath();
    c.arc(x + s * r * 0.33, y - r * 0.02, r * 0.23, 0, 7);
    c.fill();
    c.fillRect(x + s * r * 0.15 - r * 0.05, y + r * 0.62, r * 0.1, r * 0.3);
  }
}
/* one line before the fight. The second part says when it applies: nobody needs a tip about a merc he is not playing */
const TIP = [
  'A stunned merc cannot move, dash or shoot.',
  'Most shots fly through the thin platforms. Only solid ground stops them.',
  'Every kill drops purple orbs. Fill the ring for your orb power.',
  'Kick dash knocks enemies away. Stun dash freezes them.',
  'Standing in your own corner heals you.',
  'A sentry lasts 30 seconds. After that you can put up a new one.',
  ['You hit hardest when fully drawn. Take your time.', (m) => ['bow', 'rifle'].includes(C(m).t)],
  'Do not shoot or get hit for 3 seconds, and you start to heal.',
  ['You shoot when you let go of the button.', (m) => !C(m).auto],
  ['Changed your mind while aiming? Let go inside the button and nothing is fired.', (m) => !C(m).auto],
  ['The green burns a quarter of your health every second. Get out fast.', () => MAP === 1],
  ['Hook, push or blast somebody into the green. If it kills him, the kill is yours.', () => MAP === 1],
  ['The moving platform carries orbs. It goes low, right over the green.', () => MAP === 1],
  ['Snipers and archers: from the high nest you see the whole street.', (m) => MAP === 2 && ['bow', 'rifle'].includes(C(m).t)],
  ['Someone shooting from far away? Run from cover to cover, he needs time between shots.', (m) => MAP === 2 && !['bow', 'rifle'].includes(C(m).t)],
  ['Short guns do not reach the high nests from the street. Shooters, get up there.', () => MAP === 2],
];
/* who is fighting whom, with everybody's four picks */
function versus(c, mx) {
  const A = clamp((G.ready - 1.05) / 0.3, 0, 1),
    sl = (1 - Math.min(1, (4 - G.ready) * 4)) ** 2;
  c.save();
  c.globalAlpha = A;
  for (const q of [0, 1]) {
    const d = q ? 1 : -1,
      off = d * sl * LW * 0.5,
      Y = LH * 0.5;
    G.P.filter((p) => p.team === q).forEach((p, i) => {
      const h = 66 * U,
        y = Y + (i - 1) * 74 * U - h / 2 + 8 * U,
        x1 = mx + d * (92 + i * 7) * U + off,
        x2 = mx + d * (LW * 0.5 + 20) + off,
        k = d * 12 * U;
      c.fillStyle = q ? '#74211ae6' : '#14566de6';
      poly(c, [
        [x1, y],
        [x2, y],
        [x2, y + h],
        [x1 - k, y + h],
      ]);
      c.fill();
      if (p === G.me) {
        c.fillStyle = '#7be04f';
        poly(c, [
          [x1, y],
          [x1 + d * 5 * U, y],
          [x1 + d * 5 * U - k, y + h],
          [x1 - k, y + h],
        ]);
        c.fill();
      }
      const px = x1 + d * 38 * U,
        py = y + h / 2;
      c.save();
      c.beginPath();
      c.arc(px, py, 26 * U, 0, 7);
      c.fillStyle = '#0b1417a0';
      c.fill();
      c.clip();
      c.translate(px, py + 2 * U);
      c.scale(d < 0 ? U : -U, U);
      face(c, LOOK(p), 0, -2, 56);
      c.restore();
      const al = d < 0 ? 'right' : 'left',
        tx = px + d * 36 * U;
      txt(c, p.name, tx, y + 24 * U, 18 * U, '#fff', al, F1, 0);
      for (let j = 0; j < 4; j++) icon(c, kit(p, j), tx + d * (12 + j * 27) * U, y + 45 * U, 11.5 * U);
    });
  }
  txt(c, G.mode === 'koth' ? 'King of the hill' : 'Team deathmatch', mx, 62 * U, 24 * U, '#fff');
  txt(
    c,
    MAPS[MAP].name + '. ' + (G.mode === 'koth' ? 'Hold the middle, first to 100 points' : 'First to 20 kills'),
    mx,
    80 * U,
    15 * U,
    '#d5e6e6',
    'center',
    F2,
  );
  const tips = TIP.filter((q) => typeof q === 'string' || q[1](G.me)),
    tip = tips[versus.n % tips.length];
  txt(c, typeof tip === 'string' ? tip : tip[0], mx, LH - 16 * U, 16 * U, '#d5e6e6', 'center', F2);
  c.restore();
}
versus.n = (Math.random() * 9) | 0;
/* the first time you play, one short line at a time, only when it applies. Doing the thing clears it */
let HD = 0;
try {
  HD = +localStorage.idm_h || 0;
} catch (e) {}
const HINT = [
  [(m) => 1, (m) => Math.abs(m.vx) > 150, 'Hold an arrow to run', 'A and D to run', 'R'],
  [(m) => 1, (m) => m.vy < -200, 'Jump. Tap again in the air to jump twice', 'W to jump, twice in the air', 'J'],
  [(m) => 1, (m) => m.in.fire, 'Drag the big button to aim and shoot', 'Hold the left mouse button to shoot', 'A'],
  [(m) => 1, (m) => m.dn > 0, 'Tap an arrow twice to dash', 'Shift to dash', 'R'],
  [(m) => m.cd <= 0, (m) => m.an > 0, 'Your ability. Drag it to aim', 'E for your ability', 'S'],
  [(m) => spotFor(m) && m.scd <= 0, (m) => m.scd > 0, 'You can put a sentry here', 'Q to put a sentry here', 'T'],
  [(m) => m.orb >= need(m), (m) => m.chg > 0 || (hint.f && m.orb < need(m)), 'Orb power is ready', 'R for your orb power', 'P'],
];
function hint(c, m, mx) {
  if (HD >= 127) return;
  const tch = m.touch || (coarse && m.touch !== false);
  let s = -1;
  HINT.forEach((h, i) => {
    if ((HD >> i) & 1) return;
    if (h[1](m)) {
      HD |= 1 << i;
      try {
        localStorage.idm_h = HD;
      } catch (e) {}
      return;
    }
    if (s < 0 && h[0](m)) s = i;
  });
  hint.f = m.orb >= need(m);
  if (s < 0) return;
  const h = HINT[s],
    q = h[tch ? 2 : 3];
  c.font = 18 * U + 'px ' + F2;
  const w = c.measureText(q).width + 28 * U,
    y = LH - 34 * U;
  c.fillStyle = '#0b1417d8';
  c.fillRect(mx - w / 2, y - 17 * U, w, 28 * U);
  c.fillStyle = '#ff8a2b';
  c.fillRect(mx - w / 2, y - 17 * U, 4 * U, 28 * U);
  txt(c, q, mx + 2 * U, y + 3 * U, 18 * U, '#fff', 'center', F2, 0);
  if (tch) {
    const b = btn()[h[4]];
    c.strokeStyle = '#ffb35c';
    c.lineWidth = 3 * U;
    c.globalAlpha = 0.55 + 0.45 * Math.sin(T0 * 6);
    c.beginPath();
    c.arc(b[0], b[1], b[2] + 7 * U + 3 * U * Math.sin(T0 * 6), 0, 7);
    c.stroke();
    c.globalAlpha = 1;
  }
}
function ring(c, b, on) {
  c.globalAlpha = on ? 0.85 : 0.55;
  c.fillStyle = '#0c1a1e';
  c.beginPath();
  c.arc(b[0], b[1], b[2], 0, 7);
  c.fill();
  c.globalAlpha = on ? 1 : 0.75;
  c.lineWidth = 2.6 * U;
  c.strokeStyle = on ? '#fff' : '#9fc6c9';
  c.stroke();
}
function chev(c, x, y, a, r, col) {
  c.save();
  c.translate(x, y);
  c.rotate(a);
  c.strokeStyle = col;
  c.lineWidth = r * 0.24;
  c.lineCap = 'butt';
  c.lineJoin = 'miter';
  c.beginPath();
  c.moveTo(-r * 0.22, -r * 0.42);
  c.lineTo(r * 0.24, 0);
  c.lineTo(-r * 0.22, r * 0.42);
  c.stroke();
  c.restore();
}
function cool(c, b, f, n) {
  if (f <= 0) return;
  c.globalAlpha = 0.68;
  c.fillStyle = '#0b1417';
  c.beginPath();
  c.moveTo(b[0], b[1]);
  c.arc(b[0], b[1], b[2], -1.57, -1.57 + 6.283 * f);
  c.fill();
  c.globalAlpha = 1;
  if (n) txt(c, Math.ceil(n), b[0], b[1] + b[2] * 0.24, b[2] * 0.66, '#fff');
}
function slots(c, m) {
  const b = btn(),
    k = kit(m, 1);
  const bc = k === 'blink' && G.B.some((q) => q.t === 12 && q.p === m);
  if (bc) {
    c.globalCompositeOperation = 'lighter';
    GS(c, 'b', b.S[0], b.S[1], b.S[2] * (1.7 + 0.15 * Math.sin(T0 * 8)), 0.9);
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
  }
  icon(c, k, ...b.S, m.cd > 0 && !bc);
  if (!bc) cool(c, b.S, m.cd / ACD[k], m.cd);
  const pf = m.orb / need(m),
    full = pf >= 1,
    P = b.P;
  c.globalAlpha = full ? 1 : 0.8;
  if (full) {
    c.globalCompositeOperation = 'lighter';
    GS(c, 'p', P[0], P[1], P[2] * (1.9 + 0.2 * Math.sin(T0 * 7)), 0.9);
    c.globalCompositeOperation = 'source-over';
    c.globalAlpha = 1;
  }
  icon(c, kit(m, 3), ...P, !full);
  c.globalAlpha = 1;
  c.lineWidth = 5 * U;
  c.strokeStyle = '#0b1417b0';
  c.beginPath();
  c.arc(P[0], P[1], P[2] + 5 * U, 0, 7);
  c.stroke();
  c.strokeStyle = '#d07cff';
  c.lineWidth = 4 * U;
  c.beginPath();
  c.arc(P[0], P[1], P[2] + 5 * U, -1.57, -1.57 + 6.283 * pf);
  c.stroke();
  const s = spotFor(m),
    ok = s && m.scd <= 0;
  if (ok) {
    c.globalCompositeOperation = 'lighter';
    GS(c, 'g', b.T[0], b.T[1], b.T[2] * 1.7, 0.75);
    c.globalCompositeOperation = 'source-over';
  }
  c.globalAlpha = ok ? 1 : 0.55;
  icon(c, kit(m, 2), ...b.T, !ok);
  c.globalAlpha = 1;
  cool(c, b.T, m.scd / 30, m.scd);
  if (!coarse && m.touch === false)
    for (const [q, w] of [
      ['S', 'E'],
      ['P', 'R'],
      ['T', 'Q'],
    ])
      txt(c, w, b[q][0] + b[q][2] * 0.75, b[q][1] + b[q][2] * 0.95, 14 * U, '#fff');
}
function pads(c, m) {
  const b = btn(),
    on = {};
  let at = null;
  for (const i in TT) {
    const t = TT[i];
    on[t.k === 'mv' ? (t.d < 0 ? 'L' : 'R') : t.k] = t;
    if (t.k === 'A') at = t;
  }
  ring(c, b.L, on.L);
  chev(c, b.L[0], b.L[1], Math.PI, b.L[2], '#cfeef0');
  ring(c, b.R, on.R);
  chev(c, b.R[0], b.R[1], 0, b.R[2], '#cfeef0');
  ring(c, b.J, on.J);
  chev(c, b.J[0], b.J[1], -Math.PI / 2, b.J[2], '#cfeef0');
  ring(c, b.A, at);
  let kx = b.A[0],
    ky = b.A[1];
  if (at) {
    const dx = at.x - at.x0,
      dy = at.y - at.y0,
      d = Math.hypot(dx, dy) || 1,
      k = Math.min(d, b.A[2] * 0.75) / d;
    kx += dx * k;
    ky += dy * k;
  }
  if ((!C(m).auto || C(m).t === 'shot') && (m.wcd > 0 || m.ch > 0)) {
    c.globalAlpha = 0.75;
    c.fillStyle = m.ch > 0 ? '#ff8a2b' : '#b52a1e';
    c.beginPath();
    c.moveTo(b.A[0], b.A[1]);
    c.arc(b.A[0], b.A[1], b.A[2] - 2 * U, -1.57, -1.57 + 6.283 * (m.ch > 0 ? m.ch : clamp(m.wcd / C(m).rate, 0, 1)));
    c.fill();
  }
  c.globalAlpha = 1;
  c.strokeStyle = at ? '#fff' : '#cfeef0';
  c.lineWidth = 2.6 * U;
  c.beginPath();
  c.arc(kx, ky, 15 * U, 0, 7);
  for (let i = 0; i < 4; i++) {
    const a = (i * Math.PI) / 2;
    c.moveTo(kx + Math.cos(a) * 9 * U, ky + Math.sin(a) * 9 * U);
    c.lineTo(kx + Math.cos(a) * 23 * U, ky + Math.sin(a) * 23 * U);
  }
  c.stroke();
  slots(c, m);
}
/* ---------- menus ---------- */
const cards = CLS.map((_, i) => $('c' + i)),
  DF = [$('d0'), $('d1'), $('d2')];
let LOADS = KIT.map((_, i) => [0, 0, i % 5, 0]),
  slot = 1;
try {
  const q = JSON.parse(localStorage.idm_l3 || '0');
  if (q && q.length === NC) LOADS = q.map((l, c) => l.slice(0, 4).map((v, i) => clamp(v | 0, 0, KIT[c][i].length - 1)));
} catch (e) {}
function show(s) {
  halt = s === 'pause' && !NET.role;
  for (const k of ['menu', 'end', 'net', 'pause', 'maps']) $(k).classList.toggle('on', s === k);
  netUI();
  if (s === 'end') {
    const g = NET.role === 'guest';
    $('again').hidden = $('earena').hidden = g;
    $('ewait').hidden = !g;
    $('ewait').textContent = 'Waiting for ' + NET.hostName + ' to start the next one…';
  }
  if (s === 'net') netUI();
  $('snd').style.display = s === 'play' || s === 'maps' ? 'none' : 'block';
}
function kitUI() {
  const w = $('kit');
  w.textContent = '';
  KIT[merc].forEach((o, i) => {
    const row = document.createElement('div');
    row.className = 'row';
    const h = document.createElement('span');
    h.textContent = SLOT[i];
    row.append(h);
    o.forEach((q, j) => {
      const b = document.createElement('button');
      b.id = 'k' + i + j;
      b.setAttribute('aria-pressed', LOADS[merc][i] === j);
      b.setAttribute('aria-label', q[1]);
      const k = document.createElement('canvas');
      k.width = k.height = 108;
      icon(k.getContext('2d'), q[0], 54, 54, 48, false);
      b.append(k);
      b.onclick = () => {
        audio();
        snd('ui', 0.5);
        LOADS[merc][i] = j;
        slot = i;
        saveKit();
        kitUI();
      };
      row.append(b);
    });
    w.append(row);
  });
  const q = KIT[merc][slot][LOADS[merc][slot]];
  $('kn').textContent = q[1];
  $('kd').textContent = q[2];
}
function pick(i) {
  merc = i;
  cards.forEach((b, k) => b.setAttribute('aria-pressed', k === i));
  $('mn').textContent = CLS[i].name + ', ' + CLS[i].role;
  $('md').textContent = [
    'Minigun. Tough. Strongest up close, his bullets do not reach far.',
    'Hold to draw, let go to shoot. A full draw hits three times harder.',
    'Burns everything close to him. The toughest of all.',
    'Hold to aim, let go to shoot. One blast hits everyone in front of him.',
    'Very fast, exact shots at short range.',
    'Hold to charge, let go to shoot. Goes through everyone in the line. A short charge hardly hurts.',
  ][i];
  kitUI();
  try {
    localStorage.idm_m = i;
  } catch (e) {}
  if (NET.role === 'guest') guestHello();
}
let mode = 'tdm';
try {
  mode = localStorage.idm_g === 'koth' ? 'koth' : 'tdm';
} catch (e) {}
function setM(k) {
  mode = k;
  $('g0').setAttribute('aria-pressed', k === 'tdm');
  $('g1').setAttribute('aria-pressed', k === 'koth');
  $('gt').textContent = k === 'koth' ? 'Hold the middle. First to 100 points.' : 'First to 20 kills, or 4 minutes.';
  try {
    localStorage.idm_g = k;
  } catch (e) {}
}
$('g0').onclick = () => {
  audio();
  snd('ui', 0.5);
  setM('tdm');
};
$('g1').onclick = () => {
  audio();
  snd('ui', 0.5);
  setM('koth');
};
/* the arena: a number in MAPS, or -1 for a new one by chance every match. Kept by name, so more arenas can be added later */
let AR = 0;
try {
  AR = localStorage.idm_p === 'random' ? -1 : Math.max(0, MAPS.findIndex((q) => q.id === localStorage.idm_p));
} catch (e) {}
const arName = (i) => (i < 0 ? 'Random' : MAPS[i].name),
  arPick = () => (AR < 0 ? (Math.random() * MAPS.length) | 0 : AR);
/* the fight behind the menu shows the arena you chose, as soon as its pictures are there */
function demo() {
  const i = arPick();
  start(0, 1, true, undefined, 'tdm', [], ready(i) ? i : 0);
}
function setA(i) {
  AR = i;
  $('ar').querySelector('b').textContent = arName(i);
  $('ar').dataset.a = i < 0 ? 'random' : MAPS[i].id;
  $('ar').firstElementChild.style.backgroundImage = i < 0 ? 'url(img/t1.webp)' : `url(img/t${i}.webp)`;
  try {
    localStorage.idm_p = i < 0 ? 'random' : MAPS[i].id;
  } catch (e) {}
  if (i < 0) MAPS.forEach((_, k) => loadB(k));
  else loadB(i);
  if (NET.role === 'host') NR?.presence({ A: i });
}
/* the arena screen: a big picture of each, the chosen one is wider and lit. Who is strong there comes from bot matches (arenas.js) */
const ABOUT = { plant: ['Room for everyone', []], toxic: ['Close fights. The green stuff burns', [2, 3, 0]], panelki: ['Long shots. Cross when it is safe', [1, 5]] };
let picked = 0,
  from = 'menu';
function arenas(s) {
  from = s;
  const w = $('mapc');
  if (!w.firstChild)
    for (const i of [...MAPS.keys(), -1]) {
      const b = document.createElement('button'),
        [say, who] = i < 0 ? ['A different one every match', []] : ABOUT[MAPS[i].id];
      b.className = 'mc';
      b.dataset.i = i;
      for (const k of i < 0 ? [0, 1] : [i]) b.appendChild(document.createElement('i')).style.backgroundImage = `url(img/t${k}.webp)`;
      if (i < 0) b.appendChild(document.createElement('u')).textContent = '?';
      const t = b.appendChild(document.createElement('span'));
      t.appendChild(document.createElement('b')).textContent = arName(i);
      t.appendChild(document.createElement('em')).textContent = say;
      if (who.length) {
        const s = t.appendChild(document.createElement('small'));
        s.append('Strong here');
        for (const m of who) {
          const k = s.appendChild(document.createElement('canvas'));
          k.width = k.height = 96;
          k.setAttribute('aria-label', CLS[m].name);
          if (IMG.heads) face(k.getContext('2d'), m * 2, 48, 48, 96);
        }
      }
      b.onclick = () => {
        /* changed his mind: the last tap counts */
        clearTimeout(picked);
        for (const q of w.children) q.classList.remove('hit');
        audio();
        snd('ui', 0.6);
        setA(i);
        lit();
        b.classList.add('hit');
        /* a moment to see it light up, then back to the menu */
        picked = setTimeout(() => {
          b.classList.remove('hit');
          if ($('maps').classList.contains('on')) show(from);
          if (G.state === 'demo' && (AR < 0 || AR !== MAP)) demo();
        }, 520);
      };
      w.append(b);
    }
  const lit = () => [...w.children].forEach((b) => b.setAttribute('aria-pressed', +b.dataset.i === AR));
  lit();
  show('maps');
}
$('ar').onclick = () => {
  audio();
  snd('ui', 0.5);
  arenas('menu');
};
/* from the result screen too: another arena, then Rematch */
$('earena').onclick = () => {
  snd('ui', 0.5);
  arenas('end');
};
$('mapx').onclick = () => {
  clearTimeout(picked);
  snd('ui', 0.4);
  show(from);
};
function setD(i) {
  diff = i;
  DF.forEach((b, k) => b.setAttribute('aria-pressed', k === i));
  try {
    localStorage.idm_d = i;
  } catch (e) {}
}
cards.forEach(
  (b, i) =>
    (b.onclick = () => {
      audio();
      snd('ui', 0.5);
      pick(i);
    }),
);
DF.forEach(
  (b, i) =>
    (b.onclick = () => {
      audio();
      snd('ui', 0.5);
      setD(i);
    }),
);
function go() {
  audio();
  if (NET.role === 'guest') {
    show('net');
    return;
  }
  if (coarse) document.documentElement.requestFullscreen?.().catch(() => {});
  NET.took = 0;
  FX = [];
  NUM = [];
  BODY = [];
  SAY = [];
  FEED = [];
  SHELL = [];
  const fr = NET.role === 'host' ? hostFriends() : [];
  start(merc, diff, false, LOADS, mode, fr, arPick());
  loadB(MAP);
  LOADS = G.me.load;
  if (NET.role === 'host') hostBegin();
  versus.n++;
  cam.x = G.me.x;
  cam.y = G.me.y - 60;
  show('play');
  music('fight');
  snd('go', 0.6);
}
/* alone the match stands still while you decide, with a friend it goes on */
let halt = false;
function askLeave() {
  for (const k in TT) delete TT[k];
  for (const k in K) K[k] = 0;
  if (G.me && !C(G.me).auto) unload(G.me);
  snd('ui', 0.5);
  show('pause');
  $('ptitle').textContent = halt ? 'Paused' : 'Leave the match?';
  $('ptext').textContent = halt ? 'If you leave, this match is lost.' : 'The match goes on while you decide. If you leave, a bot takes your place.';
}
$('stay').onclick = () => {
  snd('ui', 0.5);
  show('play');
};
$('leave').onclick = () => {
  if (NET.role) netLeave();
  $('back').onclick();
};
$('play').onclick = $('again').onclick = go;
$('back').onclick = () => {
  snd('ui', 0.5);
  G.cl = false;
  demo();
  pick(merc);
  music('menu');
  show('menu');
};
/* the best player of the match, whoever won it: the most points (PTS in rules.js). Level: more kills, fewer deaths. Both phones must
   pick the same one, so only what the host sends is used */
const pts = (p) => Math.max(0, Math.round(p.pt));
function mvp() {
  const v = (p) => Math.round(p.pt) * 1e4 + p.k * 100 - p.d;
  return [...G.P].sort((x, y) => v(y) - v(x))[0];
}
/* what he was best at, two things at most */
function why(b) {
  const f10 = (x) => Math.round(x * 10),
    top = (f, min) => f10(f(b)) >= min * 10 && G.P.every((p) => p === b || f10(f(p)) < f10(f(b))),
    n = Math.round(b.did.save);
  return [
    top((p) => p.did.deal, 1) && 'most damage',
    top((p) => p.k, 1) && 'most kills',
    n > 1 && n + ' saves',
    G.mode === 'koth' && top((p) => p.did.hill, 10) && 'longest on the hill',
    top((p) => p.did.mend, 0.8) && 'healed the team',
    top((p) => -p.d, -99) && 'fewest deaths',
  ]
    .filter(Boolean)
    .slice(0, 2)
    .join(', ');
}
/* wins, losses and MVPs are kept for each friend, or for each merc when you play alone: [wins, losses, your MVPs, his MVPs] */
function tally(a, b, best) {
  const m = G.me,
    f = G.P.filter((p) => p.hum && p !== m),
    v = f.find((p) => p.team !== m.team),
    q = v || f[0],
    k = q ? (v ? 'v' : 't') + q.name.replace(/ \(bot\)$/, '') : 'm' + m.cls;
  let R = {};
  try {
    R = JSON.parse(localStorage.idm_r || '{}') || {};
  } catch (e) {}
  const r = Array.isArray(R[k]) ? R[k] : [0, 0];
  if (a !== b) r[a > b ? 0 : 1]++;
  r[2] = (r[2] || 0) + (best === m ? 1 : 0);
  r[3] = (r[3] || 0) + (q && best === q ? 1 : 0);
  R[k] = r;
  try {
    localStorage.idm_r = JSON.stringify(R);
  } catch (e) {}
  const n = (x, w) => x + ' ' + w + (x === 1 ? '' : w === 'win' ? 's' : 'es'),
    s = n(r[0], 'win') + ', ' + n(r[1], 'loss') + ', ' + r[2] + (r[2] === 1 ? ' MVP' : ' MVPs');
  return v ? `Wins: you ${r[0]} : ${r[1]} ${k.slice(1)}. MVPs: ${r[2]} : ${r[3]}` : q ? `You and ${k.slice(1)}: ${s}` : `${CLS[m.cls].name}: ${s}`;
}
function ended() {
  if (diff === 1 && !NET.role && G.me) {
    const w = G.score[0] > G.score[1],
      kd = G.me.k - G.me.d;
    ADAPT = clamp(ADAPT + (w && kd > 0 ? 0.07 : !w && kd < 0 ? -0.09 : w ? 0.03 : -0.03), -0.3, 0.4);
    try {
      localStorage.idm_a = ADAPT;
    } catch (e) {}
  }
  const mt = G.me.team,
    a = G.score[mt],
    b = G.score[1 - mt];
  $('res').textContent = a === b ? 'Draw' : a > b ? 'Victory' : 'Defeat';
  $('res').style.color = a === b ? '#fff' : a > b ? '#8dff6b' : TL[1];
  const best = mvp(),
    r = $('rows');
  $('tally').textContent = tally(a, b, best);
  const w = why(best);
  $('mvp').className = best === G.me ? 'me' : '';
  $('mvp').textContent = (best === G.me ? "You're the MVP" : best.name + ' is the MVP') + (w ? ': ' + w : '');
  r.textContent = '';
  const row = (q, cl, p) => {
    const d = document.createElement('div');
    d.className = cl;
    for (const v of q) {
      const s = document.createElement('span');
      s.textContent = v;
      d.append(s);
    }
    if (p && IMG.heads) {
      const k = document.createElement('canvas');
      k.width = k.height = 84;
      face(k.getContext('2d'), LOOK(p), 42, 42, 84);
      d.firstChild.prepend(k);
    }
    r.append(d);
  };
  row(['Blue ' + G.score[0], 'K', 'A', 'D', 'Score'], 'h');
  row(['Red ' + G.score[1], 'K', 'A', 'D', 'Score'], 'h');
  const s = (t) => G.P.filter((p) => p.team === t).sort((x, y) => y.pt - x.pt),
    A = s(0),
    B = s(1);
  for (let i = 0; i < 3; i++)
    for (const p of [A[i], B[i]])
      row([p.name, p.k, p.a, p.d, pts(p)], (p.team ? 'r' : '') + (p === G.me ? ' me' : '') + (p === best ? ' mvp' : ''), p);
  show('end');
}
const demoM = CLS.map((_, i) => ({
  cls: i,
  face: 1,
  vx: 0,
  vy: 0,
  g: true,
  ph: 0,
  ang: i === 1 ? -0.14 : 0.05,
  rec: 0,
  ch: 0,
  wcd: 0,
  dt: 0,
  dd: 1,
  team: 0,
  land: 0,
  stun: 0,
  i,
  br: 0,
}));
function big(k, i) {
  const w = k.clientWidth,
    h = k.clientHeight;
  if (!w) return;
  const d = Math.min(3, (devicePixelRatio || 1) * ($('menu').style.zoom || 1) * 1.05);
  if (k.width !== ((w * d) | 0) || k.height !== ((h * d) | 0)) {
    k.width = w * d;
    k.height = h * d;
  }
  const c = k.getContext('2d');
  c.setTransform(d, 0, 0, d, 0, 0);
  c.clearRect(0, 0, w, h);
  /* the big picture of the chosen merc, standing and breathing */
  const H = IMG['h' + i],
    q = AT['h' + i],
    z = Math.min((h - 74) / (-q[1] + 2), (w - 6) / q[2]),
    X = (w - q[2] * z) / 2 - q[0] * z,
    br = 1 + 0.004 * Math.sin(T0 * 2.1);
  c.globalAlpha = 0.55;
  c.fillStyle = '#04090c';
  c.beginPath();
  c.ellipse(X, h - 7, 26 * z, 4 * z, 0, 0, 7);
  c.fill();
  c.globalAlpha = 1;
  c.imageSmoothingQuality = 'high';
  c.drawImage(H, X + q[0] * z, h - 7 + q[1] * z * br, q[2] * z, q[3] * z * br);
}
function drawCards() {
  big($('hero'), merc);
  cards.forEach((b, i) => {
    const k = b.firstElementChild;
    if (k.done || !IMG.heads) return;
    k.width = k.height = 160;
    const c = k.getContext('2d');
    face(c, i * 2, 80, 80, 160);
    k.done = 1;
  });
}
$('snd').onclick = () => {
  audio();
  sndOn = !sndOn;
  if (mus) mus.gain.value = sndOn ? 0.34 : 0;
  $('snd').textContent = sndOn ? 'Sound on' : 'Sound off';
};
/* ---------- loop ---------- */
/*DEV*/
let last = 0,
  acc = 0,
  avg = 16.7,
  QN = 0,
  QT = 0,
  QS = [];
const CAPS = [2, 1.6, 1.3, 1.05];
let QI = 0;
try {
  QI = clamp(+localStorage.idm_q || 0, 0, 2);
} catch (e) {}
cap = CAPS[QI];
function sharp(raw) {
  if (raw > 90 || G.state !== 'play' || G.ready > 0 || performance.now() < QT) return;
  avg = avg * 0.96 + raw * 0.04;
  if (++QN < 70) return;
  if (avg > 20.5 && QI < 3) {
    QS.push(avg);
    QI++;
    cap = CAPS[QI];
    size();
    QN = 0;
    avg = 16.7;
    QT = performance.now() + 700;
    /* a phone in low power mode draws 30 a second whatever we do: then sharp is better */
    if (QS.length > 1 && QS.every((v) => v > 31 && v < 36)) {
      QI = 0;
      cap = 2;
      size();
      QT = 1e15;
    }
    try {
      localStorage.idm_q = QI;
    } catch (e) {}
  } else if (QN > 3600 && avg < 17.4 && QI > 0 && !sharp.up) {
    sharp.up = 1;
    QI--;
    cap = CAPS[QI];
    size();
    QN = 0;
    avg = 16.7;
  }
}
/* the rules run 60 steps a second, but many phones draw 90 or 120 pictures a second. Between two steps everybody and every shot is drawn a
   little further along its way, so fast screens get real in-between pictures. Only for the drawing: the true places are put back at once.
   On a 60 Hz screen there is nothing in between and nothing changes */
const LEAD = [];
function mark() {
  for (const p of G.P) ((p.lx = p.x), (p.ly = p.y));
  for (const b of G.B) ((b.lx = b.x), (b.ly = b.y));
}
/* how far the moving platform is between two steps, only for the picture */
let LX = 0;
function lead(k) {
  LEAD.length = 0;
  LX = 0;
  if (k < 0.05) return;
  for (const [L, far] of [
    [G.P, 28],
    [G.B, 110],
  ])
    for (const o of L) {
      const dx = (o.x - o.lx) * k;
      let dy = (o.y - o.ly) * k;
      if (o.dead || !(Math.abs(dx) + Math.abs(dy) < far)) continue;
      if (L === G.P && dy > 0) for (const q of R) if (o.x > q.x && o.x < q.x + q.w && q.y >= o.y && q.y < o.y + dy) dy = q.y - o.y;
      LEAD.push(o, o.x, o.y);
      o.x += dx;
      o.y += dy;
    }
  if (LIFT) {
    LX = LIFT.v * k;
    LEAD.push(LIFT.p, LIFT.p.x, LIFT.p.y);
    LIFT.p.x += LX;
  }
}
function unlead() {
  for (let i = 0; i < LEAD.length; i += 3) {
    LEAD[i].x = LEAD[i + 1];
    LEAD[i].y = LEAD[i + 2];
  }
}
/* the screen's own rhythm, so a tiny wobble in the clock never shows as a jerk */
let fa = 16.667,
  BEAT = 16.667;
function beat(raw) {
  if (raw < 40) fa += (raw - fa) * 0.03;
  BEAT = 16.667;
  for (const q of [6.944, 8.333, 11.111]) if (Math.abs(fa - q) < q * 0.09) BEAT = q;
  const st = Math.max(1, Math.round(raw / BEAT));
  return Math.abs(raw - st * BEAT) < BEAT * 0.21 ? st * BEAT : raw;
}
/* every merc sheet is handed to the graphics chip in the menu, one at a time, so the first fight does not stutter */
const TOGPU = [];
function warmUp() {
  const k = TOGPU.pop();
  if (!k || !IMG[k]) return;
  X.globalAlpha = 0.01;
  X.drawImage(IMG[k], 0, 0, 2, 2);
  X.globalAlpha = 1;
}
function loop(now) {
  requestAnimationFrame(loop);
  let raw = Math.min(120, now - last);
  last = now;
  if (document.hidden) return;
  sharp(raw);
  raw = beat(raw);
  const dt = raw / 1000;
  T0 += dt;
  readInput();
  let sp = dt;
  if (G.state === 'end') {
    if (G.slow > 0) {
      G.slow -= dt;
      sp = dt * 0.3;
      if (G.slow <= 0) ended();
    } else sp = dt * 0.3;
  }
  if (halt && !NET.role) sp = 0;
  acc += sp;
  let n = 0;
  while (acc >= 1 / 60 - 1e-4 && n++ < 8) {
    mark();
    if (G.cl) guestTick(1 / 60);
    else tick(1 / 60);
    acc -= 1 / 60;
  }
  if (NET.role === 'host' && NR && (G.state === 'play' || G.state === 'end')) {
    hostNotes();
    hostSend();
  }
  events();
  lead(clamp(acc * 60, 0, 1));
  follow(dt);
  frame(dt);
  unlead();
  if (TOGPU.length) warmUp();
  if ($('menu').classList.contains('on')) drawCards();
}
addEventListener(
  'pointerdown',
  () => {
    if (AC && AC.state !== 'running' && !document.hidden) AC.resume?.();
  },
  { capture: true, passive: true },
);
document.addEventListener('visibilitychange', () => {
  if (AC) document.hidden ? AC.suspend() : AC.resume();
});
let rz;
addEventListener('resize', () => {
  clearTimeout(rz);
  rz = setTimeout(() => size(), 120);
});
/* ---------- playing together. One phone (the host) runs the match and sends a snapshot ~22 times a second.
   Every other phone moves its own merc instantly and tells the host where it is; damage, kills and score are the host's word ---------- */
let RM = null,
  NR = null,
  LOB = [],
  TEAM = [];
const NET = {
  role: null,
  code: '',
  host: null,
  hostName: '',
  g: 0,
  seen: -1,
  ring: [],
  id: 0,
  last: 0,
  agg: new Map(),
  aggT: 0,
  buf: [],
  off: null,
  rx: 0,
  done: 0,
  queue: [],
  c: { dn: 0, an: 0, sn: 0, se: 0, pw: 0 },
  cdLock: 0,
  side: 'same',
  seq: 0,
  bytes: 0,
};
const nick = () => ($('nick').value.trim() || 'Player').slice(0, 12),
  pi = (p) => (p ? (p.sen ? 20 + SPOT.indexOf(p.spot) : p.team * 3 + p.i) : -1),
  r0 = (v) => Math.round(v),
  num2 = (v, a, b) => (Number.isFinite(v) ? clamp(v, a, b) : 0);
async function netInit() {
  let u = null;
  try {
    u = await window.claude?.use?.('room');
  } catch (e) {}
  if (!u) {
    $('tog').hidden = true;
    return;
  }
  RM = u;
  $('tog').hidden = false;
  const gone = () => {
    RM = null;
    $('tog').hidden = true;
    if (NET.role === 'guest' && G.cl && G.state === 'play') takeOver('Connection lost');
    else if (NET.role) netLeave('The connection closed.');
  };
  RM.onPeers((c) => {
    LOB = c.peers;
    lobby();
    if (LK && LK.byLink && !metAt && open().length && $('menu').classList.contains('on') && !NET.role) {
      metAt = 1;
      show('net');
    }
  }, gone);
  if (LK) RM.onConnection(() => netUI());
  tell();
}
async function openRoom(code, host) {
  try {
    NR = await RM.join('dm-' + code);
  } catch (e) {
    NR = null;
    $('nmsg').textContent = 'That did not connect. Try again in a moment.';
    return false;
  }
  NET.code = code;
  NET.ring = [];
  NET.buf = [];
  NET.queue = [];
  NET.off = null;
  NET.done = 0;
  NET.g = 0;
  NET.seen = -1;
  NR.onPeers(
    (c) => {
      TEAM = c.peers.filter((p) => !p.sameTab && p.kind === 'viewer');
      if (NET.role === 'host') {
        hostHears();
        if (NET.auto && NET.code && TEAM.some((q) => q.presence.L)) {
          NET.auto = 2;
          clearTimeout(NET.tm);
          NET.tm = setTimeout(() => {
            if (NET.role === 'host' && TEAM.length) {
              NET.auto = false;
              go();
            }
          }, 900);
        }
      } else guestHears();
      if (c.left.length && NET.role === 'guest' && c.left.some((p) => p.peer === NET.host)) {
        if (G.cl && G.state === 'play') takeOver();
        else netLeave((NET.hostName || 'The host') + ' left.');
      }
      netUI();
    },
    () => {
      if (NET.role === 'guest' && G.cl && G.state === 'play') takeOver('Connection lost');
      else if (NR) netLeave('The connection closed.');
    },
  );
  return true;
}
async function hostRoom() {
  if (!RM) return;
  NET.role = 'host';
  if (!(await openRoom(Math.random().toString(36).slice(2, 8), true))) {
    NET.role = null;
    return netUI();
  }
  NR.presence({ r: 'h', n: nick(), A: AR });
  RM.presence({ room: { c: NET.code, n: nick(), t: NET.took | 0 } });
  netUI();
}
async function joinRoom(p) {
  NET.role = 'guest';
  NET.took = 0;
  NET.ht = clamp(p.presence.room?.t | 0, 0, 99);
  NET.host = p.peer;
  NET.hostName = String(p.presence.room?.n || 'Host').slice(0, 12);
  if (!(await openRoom(String(p.presence.room.c), false))) {
    NET.role = null;
    return netUI();
  }
  guestHello();
  netUI();
}
const loadS = (l) => l.map((q) => q.join('')).join(''),
  clsOf = (v) => clamp(v | 0, 0, NC - 1),
  loadP = (s) => KIT.map((_, c) => [0, 1, 2, 3].map((i) => clamp(+String(s || '')[c * 4 + i] || 0, 0, KIT[c][i].length - 1)));
const guestHello = () => NR && NR.presence({ r: 'c', n: nick(), c: merc, L: loadS(LOADS) });
function netLeave(why) {
  const was = NET.role;
  NET.role = null;
  NET.auto = false;
  NET.took = 0;
  try {
    NR?.leave();
  } catch (e) {}
  NR = null;
  TEAM = [];
  RM?.presence({ room: null }).catch(() => {});
  if (G.cl || was === 'guest') {
    G.cl = false;
    FX = [];
    NUM = [];
    BODY = [];
    demo();
    music('menu');
    show('net');
  } else
    for (const p of G.P)
      if (p.net) {
        p.net = null;
        p.bot = true;
      }
  if (why) $('nmsg').textContent = why;
  netUI();
}
/* host: seats and the start */
const SEATS = {
  same: [
    [0, 1],
    [0, 2],
    [1, 0],
    [1, 1],
    [1, 2],
  ],
  versus: [
    [1, 0],
    [0, 1],
    [1, 1],
    [0, 2],
    [1, 2],
  ],
};
function hostFriends() {
  return TEAM.slice(0, 5).map((p, k) => {
    const q = p.presence,
      [team, i] = SEATS[NET.side][k];
    return {
      team,
      i,
      cls: clsOf(q.c),
      load: loadP(q.L),
      name: String(q.n || 'Friend').slice(0, 12),
      net: { peer: p.peer, I: null, at: 0, c: null },
    };
  });
}
/* the phone that ran the match is gone: this one carries on with the same score, and he can come back into it */
function takeOver(why) {
  const L = NET.buf[NET.buf.length - 1],
    nm = NET.hostName || 'Your friend',
    m = G.me;
  G.cl = false;
  G.B = [];
  G.P.forEach((p, i) => {
    const a = L && L.S.P[i];
    if (a) p.ep = a[19];
    if (p === m) {
      p.bot = false;
      p.hum = true;
      return;
    }
    if (p.hum) p.name = p.name.replace(/ \(bot\)$/, '') + ' (bot)';
    p.bot = true;
    p.hum = false;
    p.net = null;
    p.in = newIn();
    p.next = p.cls;
    p.pull = null;
    p.sk = Number.isFinite(p.sk) ? p.sk : 0.5;
  });
  m.pull = null;
  m.ch = 0;
  NET.queue = [];
  NET.role = null;
  NET.auto = false;
  NET.quiet = 0;
  try {
    NR?.leave();
  } catch (e) {}
  NR = null;
  TEAM = [];
  SAY.push({ a: why || nm + ' left', m: 'bots play on', c: '#fff', t: 0 });
  if (RM) {
    NET.took = (NET.ht || 0) + 1;
    hostRoom().then(() => {
      if (NET.role === 'host' && G.state === 'play') hostBegin();
    });
  }
  netUI();
}
function hostBegin() {
  NET.g++;
  NET.ring = [];
  NET.agg.clear();
  hostTell();
}
function hostTell() {
  const who = G.P.filter((p) => p.net).map((p) => [p.net.peer, pi(p)]);
  NET.mb = 80 + JSON.stringify(who).length + G.P.length * 66;
  NR.presence({
    r: 'h',
    n: nick(),
    M: { g: NET.g, mode: G.mode, map: MAP, P: G.P.map((p) => [p.hum && !p.net ? nick() : p.name, p.hum ? 1 : 0, loadS(p.load)]), who },
  });
}
function hostAdopt() {
  let any = false;
  if (G.state !== 'play') return;
  for (const q of TEAM.slice(0, 5)) {
    if (G.P.some((p) => p.net && p.net.peer === q.peer) || !q.presence.L) continue;
    const seat = G.P.filter((p) => p.bot && p.name === String(q.presence.n || 'Friend').slice(0, 12) + ' (bot)')
      .map((p) => [p.team, p.i])
      .concat(G.me !== G.P[0] ? [[0, 0]] : [], SEATS[NET.side])
      .find(([t, i]) => G.P[t * 3 + i] !== G.me && (!G.P[t * 3 + i].hum || G.P[t * 3 + i].bot));
    if (!seat) continue;
    const p = G.P[seat[0] * 3 + seat[1]];
    /* somebody new does not get what the bot in his seat has done. Somebody who comes back keeps his own */
    if (p.name !== String(q.presence.n || 'Friend').slice(0, 12) + ' (bot)') {
      p.k = p.a = p.d = p.pt = 0;
      for (const k of STAT) p.did[k] = 0;
    }
    p.bot = false;
    p.hum = true;
    p.name = String(q.presence.n || 'Friend').slice(0, 12);
    p.net = { peer: q.peer, I: null, at: 0, c: null };
    p.in = newIn();
    p.load = loadP(q.presence.L);
    p.next = clsOf(q.presence.c);
    any = true;
  }
  if (any) hostTell();
}
function hostHears() {
  hostAdopt();
  for (const q of TEAM) {
    const p = G.P.find((p) => p.net && p.net.peer === q.peer);
    if (!p || !Array.isArray(q.presence.I)) continue;
    const I = q.presence.I;
    if (p.net.I && p.net.I[0] === I[0]) continue;
    p.net.I = I;
    p.net.at = performance.now();
    if (p.dead && q.presence.L) p.load = loadP(q.presence.L);
  }
  for (const p of G.P)
    if (p.net && !TEAM.some((q) => q.peer === p.net.peer)) {
      p.net = null;
      p.bot = true;
      p.name += ' (bot)';
    }
}
netIn = (p) => {
  const I = p.net.I,
    n = p.in;
  n.mx = 0;
  if (!I || I[17] !== p.ep) {
    n.fire = false;
    return;
  }
  const c = p.net.c || (p.net.c = { dn: I[7], an: I[9], sn: I[11], se: I[14], pw: I[15] }),
    f = I[5];
  p.next = clsOf(I[16]);
  const a = num2(I[6], -1e4, 1e4) / 100;
  if (C(p).auto) {
    n.fire = !!(f & 4);
    n.aim = n.fire || f & 8 ? a : null;
  } else {
    n.aim = f & 12 ? a : null;
    n.fire = !!(f & 4);
    n.relAim = null;
    if (I[11] !== c.sn) {
      c.sn = I[11];
      p.wcd = 0;
      p.was = true;
      p.ch = num2(I[13], 0, 100) / 100;
      n.fire = false;
      n.relAim = num2(I[12], -1e4, 1e4) / 100;
    } else if (!n.fire) {
      /* he let go without shooting */
      p.was = false;
      p.ch = 0;
    }
  }
  if (I[9] !== c.an) {
    c.an = I[9];
    if (p.cd < 0.5) p.cd = 0;
    n.abil = true;
    n.abilRel = I[10] === null ? null : num2(I[10], -1e4, 1e4) / 100;
  }
  if (I[14] !== c.se) {
    c.se = I[14];
    n.sen = true;
  }
  if (I[15] !== c.pw) {
    c.pw = I[15];
    n.pow = true;
  }
};
netMove = (p, dt) => {
  const I = p.net.I;
  if (p.dt > 0) p.dt -= dt;
  if (!I || I[17] !== p.ep) {
    move(p, dt);
    return;
  }
  const age = Math.min(0.22, (performance.now() - p.net.at) / 1000),
    vx = num2(I[3], -1500, 1500),
    vy = num2(I[4], -1500, 900),
    f = I[5];
  const tx = clamp(num2(I[1], 0, W) + vx * age, 72, W - 72),
    ty = clamp(num2(I[2], -500, H) + (f & 2 ? 0 : vy * age), -420, FAN),
    k = Math.hypot(tx - p.x, ty - p.y) > 190 ? 1 : 1 - Math.exp(-26 * dt);
  p.x += (tx - p.x) * k;
  p.y += (ty - p.y) * k;
  p.vx = vx;
  p.vy = vy;
  p.g = !!(f & 2);
  p.face = f & 1 ? 1 : -1;
  if (p.g) p.ph += ((Math.abs(vx) * dt) / (C(p).big ? 31 : 33)) * (Math.sign(vx) === p.face || !vx ? 1 : -1);
  p.st = num2(I[18], 0, 50) / 10;
  const c = p.net.c;
  if (c && I[7] !== c.dn) {
    c.dn = I[7];
    p.dt = p.d0 = T.DASH_T;
    p.dd = I[8] < 0 ? -1 : 1;
    p.kdone = false;
    p.trail = 0.26;
    p.leap = 0;
    if (!C(p).big) p.kf = 0.34;
    emit('dash', { x: p.x, y: p.y, p });
  }
};
/* host: what happened, kept for 0.7 s in every snapshot so one lost message loses nothing */
function note(...a) {
  NET.ring.push([++NET.id, r0(G.t * 100), ...a]);
}
function hostNotes() {
  const far = (p) => p && p.net;
  for (const e of G.ev) {
    switch (e.k) {
      case 'dmg':
        if (far(e.v) || far(e.src)) {
          const k = pi(e.v) + '_' + pi(e.src),
            q = NET.agg.get(k);
          if (q) q[2] += e.n;
          else NET.agg.set(k, [pi(e.v), pi(e.src), e.n, e.big ? 1 : 0]);
          if (e.big) NET.aggT = 0;
        }
        break;
      case 'tox':
        note('T', pi(e.p), r0(e.x));
        break;
      case 'die':
        note('k', pi(e.v), pi(e.src));
        break;
      case 'say':
        note('y', pi(e.p), e.m);
        break;
      case 'mp':
        note('m', e.team);
        break;
      case 'end':
        note('e', e.win);
        break;
      case 'cap':
        note('C', e.team);
        break;
      case 'spawn':
        note('p', pi(e.p));
        break;
      case 'heal':
      case 'mend':
        note('h', pi(e.p), e.n, e.k === 'heal' ? 1 : 0);
        break;
      case 'orb':
        if (far(e.p)) note('o', pi(e.p));
        break;
      case 'power':
        note('w', pi(e.p), e.w);
        break;
      case 'plant':
        note('l', pi(e.o), e.o.team);
        break;
      case 'pulse':
        note('u', pi(e.o));
        break;
      case 'field':
        note('f', e.i, pi(e.p), r0(e.x), r0(e.y), r0(e.f.vx));
        break;
      case 'pull':
        note('P', pi(e.v), pi(e.p));
        break;
      case 'zap':
        if (e.r !== 70) note('z', r0(e.x), r0(e.y), e.r);
        break;
      case 'burn':
        note('b', r0(e.x), r0(e.y));
        break;
      case 'wreck':
        note('r', pi(e.p));
        break;
      case 'kick':
        note('c', r0(e.x), r0(e.y), pi(e.p));
        break;
      case 'stim':
        note('t', pi(e.p), r0(e.n));
        break;
      case 'bubble':
        note('g', pi(e.p));
        break;
      case 'dash':
        note('a', pi(e.p), e.p.dd);
        break;
      case 'roar':
        note('R', pi(e.p));
        break;
      case 'whirl':
        note('W', pi(e.p));
        break;
      case 'ghost':
        note('G', pi(e.p));
        break;
      case 'leap':
        note('L', pi(e.p));
        break;
      case 'blink':
        note('B', pi(e.p), r0(e.x), r0(e.y), r0(e.x2), r0(e.y2));
        break;
      case 'fade':
        note('F', r0(e.x), r0(e.y));
        break;
      case 'push':
        note('q', pi(e.v), r0(e.kx), r0(e.ky));
        break;
      case 'boom':
        if (e.sm) note('x', r0(e.x), r0(e.y));
        break;
      case 'barrel':
        note('X', r0(e.x), r0(e.y));
        break;
      case 'shot': {
        const b = e.b;
        if (!b) {
          note('V', pi(e.p), r0(e.a * 100));
          break;
        }
        note('s', pi(b.p), b.t, r0(b.x), r0(b.y), r0(b.vx), r0(b.vy), r0(b.ox), r0(b.oy));
        break;
      }
    }
  }
  const n = performance.now();
  if (NET.agg.size && n - NET.aggT > 110) {
    NET.aggT = n;
    for (const q of NET.agg.values()) note('d', ...q);
    NET.agg.clear();
  }
}
const flg = (p) =>
  (p.face > 0 ? 1 : 0) |
  (p.g ? 2 : 0) |
  (C(p).auto ? (p.in.fire && p.spin >= 1 ? 4 : 0) : p.ch > 0 ? 4 : 0) |
  (p.inv > 0 ? 8 : 0) |
  (p.haste > 0 ? 16 : 0) |
  (p.chg > 0 ? 32 : 0) |
  (p.iron > 0 ? 64 : 0) |
  (p.bub > 0 ? 128 : 0) |
  (p.stun > 0 ? 256 : 0) |
  (p.kf > 0 ? 512 : 0) |
  (p.gh > 0 ? 1024 : 0) |
  (p.slow > 0 ? 2048 : 0) |
  (p.poi > 0 ? 4096 : 0);
function hostSend() {
  const n = performance.now();
  if (!NR || n - NET.last < 44) return;
  NET.last = n;
  const t = r0(G.t * 100);
  while (NET.ring.length && t - NET.ring[0][1] > 70) NET.ring.shift();
  const S = {
    q: ++NET.seq,
    g: NET.g,
    t,
    s: G.state === 'end' ? 2 : 1,
    c: G.score,
    m: r0(G.time * 10),
    r: r0(Math.max(0, G.ready) * 100),
    Z: [G.Z.own, G.Z.by, r0(G.Z.pr * 100), G.Z.con ? 1 : 0],
    P: G.P.map((p) => [
      r0(p.x),
      r0(p.y),
      r0(p.vx),
      r0(p.vy),
      r0(p.hp),
      flg(p),
      r0(p.ang * 100),
      r0(p.ch * 100),
      Math.ceil(p.dead * 10),
      p.orb,
      r0(p.cd * 10),
      r0(p.scd * 10),
      p.max,
      p.cls,
      p.next,
      p.k,
      p.d,
      p.a,
      r0(p.st * 10),
      p.ep,
      p.by ? pi(p.by) : -1,
      r0(p.pt),
      STAT.map((k) => r0(p.did[k] * 10)),
    ]),
    S: G.S.map((o) => [
      SPOT.indexOf(o.spot),
      SENT.findIndex((q) => q[0] === o.sen),
      o.team,
      pi(o.own),
      r0(o.hp),
      r0((o.a % 6.283) * 100),
      r0(o.t * 10),
    ]),
    O: G.O.flatMap((o) => [r0(o.x), r0(o.y)]),
    K: PICK.map((k) => Math.max(0, Math.ceil(k.t))),
    B: BAR.map((k) => Math.max(0, Math.ceil(k.t))),
  };
  if (LIFT) S.l = r0(LIFT.c * 100);
  let ev = NET.ring;
  S.E = ev;
  let j = JSON.stringify(S);
  const top = 3950 - NET.mb;
  while (j.length > top && ev.length) {
    ev = ev.slice(Math.ceil(ev.length / 4));
    S.E = ev;
    j = JSON.stringify(S);
  }
  if (j.length > top) S.O = [];
  NET.bytes = Math.max(NET.bytes, j.length);
  NR.presence({ S }).catch(() => {});
}
/* guest: the points as the host counts them */
function points(p, r) {
  p.pt = clamp(+r[21] || 0, -9999, 9999);
  STAT.forEach((k, i) => (p.did[k] = clamp(+(r[22] || [])[i] || 0, 0, 9999) / 10));
}
/* guest: hears snapshots */
function guestHears() {
  const h = TEAM.find((p) => p.peer === NET.host);
  if (!h) return;
  const { M, S } = h.presence;
  const mine = Array.isArray(M?.who) ? M.who.find((q) => q[0] === myPeer()) : null;
  if (mine && M.g !== NET.seen && S && S.g === M.g) guestBegin(M, S, clamp(mine[1] | 0, 0, 5));
  if (!S || !G.cl || S.g !== NET.seen || (NET.buf.length && S.q <= NET.buf[NET.buf.length - 1].S.q)) return;
  const n = performance.now(),
    t = S.t * 10;
  NET.rx = n;
  NET.quiet = 0;
  const o = n - t;
  NET.off = NET.off === null ? o : Math.min(NET.off + 0.6, o);
  NET.buf.push({ t, S });
  if (NET.buf.length > 14) NET.buf.shift();
  G.score = [S.c[0] | 0, S.c[1] | 0];
  G.time = S.m / 10;
  G.ready = S.r / 100;
  const Z = G.Z;
  Z.own = S.Z[0];
  Z.by = S.Z[1];
  Z.pr = S.Z[2] / 100;
  Z.con = !!S.Z[3];
  S.K.forEach((v, i) => {
    if (PICK[i]) PICK[i].t = v;
  });
  (S.B || []).forEach((v, i) => {
    if (BAR[i]) BAR[i].t = v;
  });
  if (LIFT) {
    /* the host's clock for the moving platform: a small difference is made up slowly, so nobody sees a jerk */
    const T = LIFT.q.t * 2,
      d = ((num2(S.l, 0, T * 100) / 100 - LIFT.c + 0.04 + T * 1.5) % T) - T / 2;
    LIFT.c = (LIFT.c + (Math.abs(d) > 0.4 ? d : d * 0.08) + T) % T;
  }
  G.O = [];
  for (let i = 0; i < S.O.length; i += 2) G.O.push({ x: S.O[i], y: S.O[i + 1], t: 3, vx: 0, vy: 0 });
  const keep = new Set();
  for (const q of S.S) {
    const sp = SPOT[q[0]];
    if (!sp) continue;
    keep.add(sp);
    let s = sp.s;
    if (!s || s.team !== q[2]) {
      s = {
        sen: SENT[q[1]][0],
        x: sp.x,
        y: sp.y,
        team: q[2],
        own: G.P[q[3]],
        spot: sp,
        max: SHPS[SENT[q[1]][0]],
        vx: 0,
        vy: 0,
        g: true,
        inv: 0,
        hurt: 9,
        dead: false,
        cls: 1,
        icd: {},
        a: q[5] / 100,
      };
      sp.s = s;
      wall(s);
      G.S.push(s);
    }
    if (q[4] < s.hp) s.hurt = 0;
    s.hp = q[4];
    s.t = q[6] / 10;
    const d = angd(q[5] / 100, s.a);
    s.a += Math.abs(d) > 0.5 ? d : d * 0.25;
  }
  for (let i = G.S.length; i--;)
    if (!keep.has(G.S[i].spot)) {
      G.S[i].dead = true;
      G.S[i].spot.s = null;
      G.S.splice(i, 1);
    }
  const m = G.me,
    r = S.P[pi(m)];
  if (r) {
    m.next2 = r[14];
    m.k = r[15];
    m.d = r[16];
    m.a = r[17];
    points(m, r);
    if (r[19] !== m.ep) {
      const nx = m.next;
      m.cls = r[13];
      m.next = r[13];
      spawn(m);
      G.ev.pop();
      m.ep = r[19];
      m.x = r[0];
      m.y = r[1];
      m.next = nx;
    }
    m.max = r[12];
    if (r[4] < m.hp) m.hurt = 0;
    m.hp = r[4];
    m.orb = r[9];
    m.dead = r[8] / 10;
    m.by = G.P[r[20]] || null;
    if (n > NET.cdLock) m.cd = r[10] / 10;
    m.scd = r[11] / 10;
    const f = r[5];
    m.inv = f & 8 ? 0.3 : 0;
    m.haste = f & 16 ? 0.3 : 0;
    m.chg = f & 32 ? 0.3 : 0;
    m.iron = f & 64 ? 0.3 : 0;
    m.bub = f & 128 ? 100 : 0;
    m.stun = f & 256 ? 0.12 : 0;
    m.gh = f & 1024 ? 0.3 : 0;
    m.slow = f & 2048 ? 0.3 : 0;
    m.poi = f & 4096 ? 0.3 : 0;
  }
  for (const e of S.E)
    if (e[0] > NET.done) {
      NET.done = e[0];
      const mine = e.slice(3).includes(pi(m)) && 'dqkhotwgcRWGPT'.includes(e[2]);
      if (mine || e[2] === 'e') hear(e);
      else NET.queue.push(e);
    }
  if (S.s === 2 && G.state === 'play') {
    G.state = 'end';
    G.slow = 1.8;
  }
}
const myPeer = () => NR?.peers().find((p) => p.sameTab)?.peer;
function guestBegin(M, S, seat) {
  NET.seen = M.g;
  NET.buf = [];
  NET.off = null;
  NET.queue = [];
  NET.done = S.E.length ? S.E[S.E.length - 1][0] : 0;
  FX = [];
  NUM = [];
  BODY = [];
  SAY = [];
  FEED = [];
  SHELL = [];
  start(0, 1, false, null, M.mode === 'koth' ? 'koth' : 'tdm', [], Number.isInteger(M.map) && MAPS[M.map] ? M.map : 0);
  loadB(MAP);
  G.cl = true;
  G.ev = [];
  G.P.forEach((p, i) => {
    const q = M.P[i] || ['?', 0, ''];
    p.name = String(q[0]).slice(0, 14);
    p.hum = !!q[1];
    p.bot = false;
    p.load = loadP(q[2]);
    p.cls = p.next = S.P[i][13];
  });
  G.me = G.P[seat];
  G.me.load = LOADS;
  G.me.ep = -1;
  NET.c = { dn: 0, an: 0, sn: 0, se: 0, pw: 0 };
  G.state = 'play';
  G.me.touch = coarse ? true : G.me.touch;
  show('play');
  music('fight');
  snd('go', 0.6);
}
function hear(e) {
  const k = e[2],
    P = (i) => G.P[i],
    a = e.slice(3),
    me = G.me,
    q = (k, o) => emit(k, o),
    at = (p) => ({ x: p.x, y: p.y });
  switch (k) {
    case 'd': {
      const v = a[0] >= 20 ? SPOT[a[0] - 20]?.s : P(a[0]);
      if (v) q('dmg', { x: v.x, y: v.sen ? v.y - 16 : v.y - CLS[v.cls].h, n: a[2], v, src: P(a[1]), big: !!a[3] });
      break;
    }
    case 'k': {
      const v = P(a[0]);
      v.by = P(a[1]) || null;
      q('die', { x: v.x, y: cy(v), v, src: P(a[1]) });
      break;
    }
    case 'y':
      q('say', { p: P(a[0]), m: String(a[1]).slice(0, 40) });
      break;
    case 'm':
      q('mp', { team: a[0] ? 1 : 0 });
      break;
    case 'e':
      q('end', { win: a[0] < 0 ? -1 : a[0] === me.team ? 0 : 1 });
      break;
    case 'C':
      q('cap', { team: a[0] ? 1 : 0, x: CX, y: HY - 70 });
      break;
    case 'p':
      q('spawn', { ...at(P(a[0])), p: P(a[0]) });
      break;
    case 'h':
      q(a[2] ? 'heal' : 'mend', { x: P(a[0]).x, y: P(a[0]).y - 80, n: a[1] | 0, p: P(a[0]) });
      break;
    case 'o':
      q('orb', { x: P(a[0]).x, y: cy(P(a[0])), p: P(a[0]), n: 1 });
      break;
    case 'w':
      q('power', { ...at(P(a[0])), p: P(a[0]), w: POW.some((z) => z[0] === a[1]) ? a[1] : 'charge' });
      break;
    case 'l': {
      const s = SPOT[a[0] - 20];
      if (s) q('plant', { x: s.x, y: s.y, o: { team: a[1] } });
      break;
    }
    case 'u': {
      const s = SPOT[a[0] - 20];
      if (s?.s) q('pulse', { x: s.x, y: s.y - 20, r: 180, o: s.s });
      break;
    }
    case 'z':
      q('zap', { x: a[0], y: a[1], r: clamp(a[2], 10, 200) });
      break;
    case 'b':
      q('burn', { x: a[0], y: a[1] });
      break;
    case 'r':
      q('wreck', { p: P(a[0]) });
      break;
    case 'X':
      q('boom', { x: a[0], y: a[1] - 24, r: 125 });
      break;
    case 'x':
      q('boom', { x: a[0], y: a[1], r: 46, sm: 1 });
      break;
    case 'c':
      q('kick', { x: a[0], y: a[1], p: P(a[2]) });
      if (P(a[2]) === me) {
        me.dt = 0;
        if (!C(me).big) {
          me.vx = -me.dd * 120;
          me.vy = -230;
        } else me.vx *= 0.4;
      }
      break;
    case 't':
      q('stim', { ...at(P(a[0])), p: P(a[0]), n: a[1] });
      break;
    case 'R':
      q('roar', { ...at(P(a[0])), p: P(a[0]) });
      break;
    case 'W':
      q('whirl', { ...at(P(a[0])), p: P(a[0]) });
      break;
    case 'G':
      q('ghost', { ...at(P(a[0])), p: P(a[0]) });
      break;
    case 'L':
      if (P(a[0]) !== me) q('leap', { ...at(P(a[0])), p: P(a[0]) });
      break;
    case 'B':
      for (let i = G.B.length; i--;) if (G.B[i].t === 12 && G.B[i].p === P(a[0]) && P(a[0]) !== me) G.B.splice(i, 1);
      if (P(a[0]) !== me) q('blink', { x: a[1], y: a[2], x2: a[3], y2: a[4], p: P(a[0]) });
      break;
    case 'T':
      if (P(a[0])) q('tox', { x: num2(a[1], 0, W), y: P(a[0]).y, p: P(a[0]) });
      break;
    case 'F':
      q('fade', { x: a[0], y: a[1] });
      break;
    case 'g':
      q('bubble', { ...at(P(a[0])), p: P(a[0]) });
      break;
    case 'a': {
      const p = P(a[0]);
      if (p !== me) {
        p.dd = a[1] < 0 ? -1 : 1;
        p.trail = 0.26;
        p.kf = C(p).big ? 0 : 0.34;
        q('dash', { ...at(p), p });
      }
      break;
    }
    case 'f': {
      const k = FK[a[0]],
        p = P(a[1]);
      if (k && p) addF(k, p, num2(a[2], -200, W + 200), num2(a[3], -600, H), num2(a[4], -400, 400), true);
      break;
    }
    case 'P': {
      const v = P(a[0]),
        p = P(a[1]);
      if (v && p) {
        if (v === me) me.pull = { p, t: 0.7 };
        q('pull', { ...at(v), v, p });
      }
      break;
    }
    case 'V': {
      const p = P(a[0]);
      if (p && p !== me && C(p).t === 'shot') {
        p.ang = a[1] / 100;
        p.rec = 1;
        burst(p, 0);
      }
      break;
    }
    case 'q':
      if (P(a[0]) === me) {
        me.vx += num2(a[1], -900, 900);
        me.vy += num2(a[2], -900, 900);
        me.g = false;
        me.y -= 1;
      }
      break;
    case 's': {
      const p = P(a[0]),
        t = clamp(a[1] | 0, 1, 12);
      if (p && (p !== me || t === 10)) {
        const v = a.slice(2).map((z) => num2(z, -3000, 6000));
        if (t !== 10) p.rec = 1;
        shoot({ x: v[0], y: v[1], vx: v[2], vy: v[3], ox: v[4], oy: v[5], p, dmg: 0, t });
        G.ev.pop();
        if (t !== 10)
          q(t === 1 ? 'bow' : t === 9 ? 'crack' : t === 11 ? 'hook' : t === 4 || t === 12 ? 'rocket' : 'toss', {
            x: v[0],
            y: v[1],
            p,
            a: p.ang,
          });
      }
    }
  }
}
/* guest: one tick. Own merc runs on the same code as at home, everyone else is drawn 110 ms in the past, smoothly */
function guestTick(dt) {
  G.t += dt;
  if (!(G.ready > 0)) lift(dt);
  if ((NET.quiet = (NET.quiet || 0) + dt) > 10 && G.state === 'play') {
    takeOver();
    return;
  }
  const m = G.me,
    n = performance.now(),
    rt = NET.off === null ? 0 : n - NET.off - 110;
  while (NET.queue.length && NET.queue[0][1] * 10 <= rt + 20) hear(NET.queue.shift());
  let A = null,
    B = null;
  for (const b of NET.buf) {
    if (b.t <= rt) A = b;
    else {
      B = b;
      break;
    }
  }
  if (!A) A = NET.buf[0];
  if (A)
    G.P.forEach((p, i) => {
      if (p === m) return;
      const a = A.S.P[i],
        b = (B || A).S.P[i];
      if (!a || !b) return;
      const u = B ? clamp((rt - A.t) / (B.t - A.t || 1), 0, 1) : 0,
        same = a[19] === b[19] && Math.hypot(a[0] - b[0], a[1] - b[1]) < 330,
        ex = B ? 0 : clamp((rt - A.t) / 1000, 0, 0.12);
      p.cls = a[13];
      p.x = (same ? lerp(a[0], b[0], u) : a[0]) + a[2] * ex;
      p.y = (same ? lerp(a[1], b[1], u) : a[1]) + (a[5] & 2 ? 0 : a[3] * ex);
      p.vx = a[2];
      p.vy = a[3];
      p.hp = a[4];
      p.max = a[12];
      p.dead = a[8] / 10;
      p.orb = a[9];
      p.k = b[15];
      p.d = b[16];
      p.a = b[17];
      points(p, b);
      p.st = a[18] / 10;
      const f = a[5];
      p.face = f & 1 ? 1 : -1;
      p.g = !!(f & 2);
      p.ang = a[6] / 100 + (same ? angd(b[6] / 100, a[6] / 100) * u : 0);
      p.ch = a[7] / 100;
      p.inv = f & 8 ? 0.2 : 0;
      p.haste = f & 16 ? 0.2 : 0;
      p.chg = f & 32 ? 0.2 : 0;
      p.iron = f & 64 ? 0.2 : 0;
      p.bub = f & 128 ? 100 : 0;
      p.stun = f & 256 ? 0.2 : 0;
      p.kf = f & 512 ? 0.2 : 0;
      p.gh = f & 1024 ? 0.2 : 0;
      p.slow = f & 2048 ? 0.2 : 0;
      p.poi = f & 4096 ? 0.2 : 0;
      p.rec *= 1 - 10 * dt;
      p.flash -= dt;
      if (p.g) p.ph += ((Math.abs(p.vx) * dt) / 33) * (Math.sign(p.vx) === p.face || !p.vx ? 1 : -1);
      p.wcd -= dt;
      const fire = C(p).auto && f & 4 && !p.dead;
      p.spin = clamp(p.spin + (fire ? dt / 0.12 : -dt / 0.5), 0, 1);
      if (fire && p.wcd <= 0) {
        p.wcd = C(p).rate;
        p.rec = 1;
        burst(p, 0);
      }
    });
  if (!m.dead && G.state === 'play') {
    const I = m.in,
      C = NET.c;
    if (I.sen) {
      C.se++;
      I.sen = false;
    }
    if (I.pow) {
      C.pw++;
      I.pow = false;
    }
    if (G.ready > 0) {
      I.fire = I.abil = I.jump = I.drop = false;
      I.mx = I.dash = 0;
    }
    m.flash -= dt;
    m.hurt += dt;
    m.inv = Math.max(0, m.inv - dt);
    m.kf = Math.max(0, (m.kf || 0) - dt);
    const an = m.an || 0;
    control(m, dt);
    if ((m.an || 0) !== an) NET.cdLock = n + 700;
    move(m, dt);
  }
  for (const o of G.S) {
    o.t += dt;
    o.hurt += dt;
    if (o.sen === 'fire') o.a += 0.37 * dt;
  }
  fields(dt);
  stepB(dt);
  guestSend(n);
}
function guestSend(n) {
  if (!NR || n - NET.last < 40) return;
  NET.last = n;
  const m = G.me,
    I = m.in,
    f = (m.face > 0 ? 1 : 0) | (m.g ? 2 : 0) | (I.fire ? 4 : 0) | (I.aim !== null || I.abilAim !== null ? 8 : 0);
  NR.presence({
    I: [
      ++NET.seq,
      r0(m.x),
      r0(m.y),
      r0(m.vx),
      r0(m.vy),
      f,
      r0(m.ang * 100),
      m.dn || 0,
      m.dd || 1,
      m.an || 0,
      m.aa === null || m.aa === undefined ? null : r0(m.aa * 100),
      m.sn || 0,
      r0((m.sa || 0) * 100),
      r0((m.sc || 0) * 100),
      NET.c.se,
      NET.c.pw,
      m.next,
      m.ep,
      r0(m.st * 10),
    ],
  }).catch(() => {});
}
/* screens. No rooms to think about: whoever has the game open is on the list, one tap calls him, one tap answers */
const others = () => LOB.filter((p) => !p.sameTab && p.kind === 'viewer'),
  open = () => others().filter((p) => p.presence.room && typeof p.presence.room.c === 'string'),
  fname = (p) => String(p.presence.nk || p.presence.room?.n || 'your friend').slice(0, 12);
const LK = window.LINK || null;
let metAt = 0;
function tell() {
  RM?.presence({ nk: $('nick').value.trim().slice(0, 12) || null }).catch(() => {});
}
function sendLink() {
  audio();
  snd('ui', 0.5);
  tell();
  const p = LK.share();
  if (!NET.role) {
    NET.auto = true;
    show('net');
    hostRoom();
  }
  p.then((r) => {
    $('nmsg').textContent = r === 'copied' ? 'Link copied. Paste it in your chat with him.' : r === 'show' ? LK.url() : '';
  });
}
async function callFriend() {
  const o = open();
  if (o.length) return answer(o[0]);
  NET.auto = true;
  show('net');
  await hostRoom();
}
async function answer(p) {
  if (G.state === 'play' || G.state === 'end') {
    demo();
    music('menu');
  }
  show('net');
  await joinRoom(p);
}
function lobby() {
  const o = open();
  if (NET.role === 'host' && !TEAM.length && o.length) {
    const me = RM.peers().find((p) => p.sameTab);
    const t = o[0].presence.room.t | 0,
      mt = NET.took | 0;
    if (me && (t > mt || (t === mt && o[0].peer < me.peer))) {
      netLeave('');
      answer(o[0]);
      return;
    }
  }
  netUI();
}
function setT(id, t) {
  if ($(id).textContent !== t) $(id).textContent = t;
}
/* guest: the arena the host has chosen */
const hostArena = () => {
  const a = TEAM.find((p) => p.peer === NET.host)?.presence.A;
  return Number.isInteger(a) && (a === -1 || MAPS[a]) ? ' Arena: ' + arName(a) + '.' : '';
};
function netUI() {
  const o = open(),
    f = others(),
    on = $('net').classList.contains('on'),
    r = NET.role;
  setT(
    'tog',
    r === 'host' && TEAM.length
      ? `Together (${TEAM.length + 1})`
      : o.length
        ? 'Join ' + fname(o[0])
        : f.length
          ? 'Play with ' + fname(f[0])
          : 'Play with a friend',
  );
  $('tog').classList.toggle('hot', !r && f.length > 0);
  $('call').hidden = !!r || !o.length || on || $('menu').classList.contains('on');
  if (o.length) setT('call', fname(o[0]) + ' wants to play. Join');
  if (!on) return;
  $('n0').hidden = !!r;
  $('nleave').hidden = !r;
  $('n1').hidden = !r;
  setT('nleave', r === 'host' && !TEAM.length ? 'Stop calling' : 'Leave');
  if (!r) {
    $('nopen').hidden = !f.length;
    if (f.length) setT('nb', (o.length ? 'Join ' : 'Play with ') + fname(o[0] || f[0]));
    setT(
      'nhow',
      f.length
        ? f.length > 1
          ? f.map(fname).join(', ') + ' are here.'
          : o.length
            ? fname(o[0]) + ' is waiting for you.'
            : 'Online now. One tap and he gets the call.'
        : LK
          ? !LK.up
            ? 'Connecting…'
            : LK.byLink
              ? 'Your friend is not here yet. Keep this open and he will show up. Or send him the link.'
              : 'Send your friend the link. He taps it, and you two meet here.'
          : 'Nobody else has the game open yet. Invite your friend once with Share and his email. From then on, when you both have the game open, his name shows up here.',
    );
  }
  if (LK) {
    $('nlink').hidden = f.length > 0 || r === 'guest' || (r === 'host' && TEAM.length > 0);
    $('nlink').classList.toggle('go', !r);
    $('nlink').classList.toggle('alt', !!r);
    setT('nlb', r ? 'Send the link again' : 'Send the link');
  }
  if (r) {
    const nm = [
      r === 'host' ? nick() : NET.hostName,
      ...(r === 'host'
        ? TEAM.map((p) => String(p.presence.n || 'Friend').slice(0, 12))
        : [nick(), ...TEAM.filter((p) => p.peer !== NET.host).map((p) => String(p.presence.n || 'Friend').slice(0, 12))]),
    ];
    setT('who2', nm.join(' + '));
    $('hostbox').hidden = r !== 'host';
    $('nfight').hidden = !TEAM.length || NET.auto;
    setT(
      'nwait',
      r === 'host'
        ? TEAM.length
          ? NET.auto
            ? 'Here we go…'
            : 'Bots fill the empty places.'
          : LK && !f.length
            ? LK.up
              ? 'Waiting for your friend to open the link. Keep this open.'
              : 'Connecting…'
            : 'Calling ' + (f.length ? fname(f[0]) : 'your friend') + '…'
        : 'Waiting for ' + NET.hostName + ' to start…' + hostArena(),
    );
  }
}

try {
  $('nick').value = (localStorage.idm_n || '').slice(0, 12);
} catch (e) {}
$('nick').onchange = () => {
  tell();
  try {
    localStorage.idm_n = nick();
  } catch (e) {}
  if (NET.role === 'guest') guestHello();
  if (NET.role === 'host') {
    NR.presence({ n: nick() });
    RM.presence({ room: { c: NET.code, n: nick() } });
  }
  netUI();
};
const setSide = (k) => {
  NET.side = k;
  $('same').setAttribute('aria-pressed', k === 'same');
  $('vers').setAttribute('aria-pressed', k === 'versus');
};
$('same').onclick = () => {
  snd('ui', 0.5);
  setSide('same');
};
$('vers').onclick = () => {
  snd('ui', 0.5);
  setSide('versus');
};
setSide('same');
$('tog').onclick = () => {
  audio();
  snd('ui', 0.5);
  $('nmsg').textContent = '';
  if (NET.role || !others().length || !$('nick').value.trim()) show('net');
  else callFriend();
};
$('call').onclick = () => {
  audio();
  snd('ui', 0.5);
  answer(open()[0]);
};
$('nback').onclick = () => {
  snd('ui', 0.5);
  show('menu');
};
if (LK) $('nlink').onclick = sendLink;
$('nopen').onclick = () => {
  audio();
  snd('ui', 0.5);
  tell();
  callFriend();
};
$('nleave').onclick = () => {
  snd('ui', 0.5);
  netLeave('');
};
$('nfight').onclick = go;
try {
  ADAPT = clamp(+localStorage.idm_a || 0, -0.3, 0.4);
} catch (e) {}
async function boot0() {
  await prep();
  TOGPU.push('heads', ...Array.from({ length: 12 }, (_, i) => 'm' + i));
  setM(mode);
  setA(AR);
  netInit();
  /* the other arenas come after the menu is up, one after the other */
  setTimeout(async () => {
    for (let k = 1; k < MAPS.length; k++) await loadB(k);
  }, 2500);
  /* the pictures of the arena screen, so nothing pops in when it opens */
  setTimeout(() => MAPS.forEach((_, i) => (new Image().src = `img/t${i}.webp`)), 900);
  merc = clamp(merc | 0, 0, NC - 1);
  setD(clamp(diff, 0, 2) || 0);
  size();
  pick(merc);
  demo();
  show('menu');
  $('load').remove();
  last = performance.now();
  requestAnimationFrame(loop);
}
const fonts = document.fonts
  ? Promise.race([
      Promise.all([document.fonts.load('20px "Russo One"', 'Fight'), document.fonts.load('700 16px "Saira Condensed"')]).catch(
        () => {},
      ),
      new Promise((r) => setTimeout(r, 2500)),
    ])
  : 0;
size();
Promise.all([loadAll(), fonts])
  .then(boot0)
  .catch((e) => {
    console.error(e);
    $('lt').textContent = 'Could not load the artwork. Check your connection and reopen the game.';
  });
