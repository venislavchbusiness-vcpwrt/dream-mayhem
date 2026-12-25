const fs = require('fs');
const { G, start, tick, CLS, R, KIT } = new Function(
  fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,R,KIT}',
)();
let bad = 0;
CLS.forEach((c, i) => {
  for (const mode of ['drag', 'tap', 'ability'])
    for (let ab = 0; ab < (mode === 'ability' ? KIT[i][1].length : 1); ab++) {
      start(0, 1, false, null, 'tdm');
      G.ready = 0;
      const m = G.me,
        r = R.filter((r) => r.w > 300 && r.y > 600 && r.y < 900).sort((a, b) => b.w - a.w)[0];
      G.P.forEach((p) => {
        if (p !== m) {
          p.bot = false;
          p.dead = 99;
        }
      });
      const e = G.P.find((p) => p.team !== m.team);
      e.dead = 0;
      e.inv = 0;
      m.bot = false;
      m.touch = true;
      m.cls = m.next = i;
      m.load[i] = [0, ab, 0, 0];
      m.x = r.x + 60;
      m.y = r.y;
      m.face = 1;
      m.cd = 0;
      m.wcd = 0;
      let worst = 0,
        n = 0;
      for (let f = 0; f < 90; f++) {
        e.x = m.x + 230;
        e.y = m.y - 45;
        e.vx = e.vy = 0;
        e.hp = 9999;
        const n_ = m.in;
        const want = mode === 'drag' ? -0.05 : 0;
        if (mode === 'ability') {
          if (f === 5) {
            n_.abil = true;
            n_.abilRel = null;
          }
        } else {
          n_.fire = f < 60;
          n_.aim = mode === 'drag' && f < 60 ? want : null;
          n_.relAim = mode === 'drag' ? want : null;
        }
        tick(1 / 60);
        for (const x of G.ev)
          if ((x.k === 'gun' || x.k === 'smg' || (x.k === 'shot' && !x.b)) && x.a !== undefined) {
            n++;
          }
        G.ev.length = 0;
        if ((f > 5 && f < 58) || m.shotT > 0) {
          if (mode !== 'ability' || m.shotT > 0)
            worst = Math.max(worst, Math.abs((m.shotT > 0 && m.shotA !== undefined ? m.shotA : m.ang) - want));
        }
      }
      if (worst > 0.02 && !(mode === 'ability')) {
        bad++;
      }
      console.log(
        c.name.padEnd(9),
        mode.padEnd(8),
        mode === 'ability' ? KIT[i][1][ab][0].padEnd(8) : ''.padEnd(8),
        'off by',
        (worst * 57.3).toFixed(1),
        'degrees',
      );
    }
});
console.log(bad ? 'STILL AIMS' : 'clean');
