// is every arena sound? node arenas.js [seconds]: can bots reach everything, how open is it, bot matches on each, who wins with which merc
const fs = require('fs');
const X = new Function(fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,CLS,KIT,MAPS,SURF,EDGE,SOLID,POOL,HILL:()=>HILL,setMap,route,seg,inPool,T,blocked}')();
const { G, start, tick, CLS, KIT, MAPS, SURF, setMap, route, inPool, blocked } = X;
const secs = +process.argv[2] || 20, rnd = (n) => (Math.random() * n) | 0;
let bad = 0;
MAPS.forEach((M, m) => {
  if (process.argv[3] && +process.argv[3] !== m) return;
  setMap(m);
  const hs = SURF.map((s, i) => i).filter((i) => !SURF[i].bad && SURF[i].y < 1000 && SURF[i].r.x > 0 && SURF[i].r.x + SURF[i].r.w < 3660);
  const no = [];
  for (const a of hs) for (const b of hs) if (a !== b && !route(a, b)) no.push([a, b].map((i) => SURF[i].x1 + ',' + SURF[i].y).join('->'));
  if (no.length) { bad++; console.log(M.id, 'NO WAY', no.length, no.slice(0, 8)); }
  /* how far you can see from where people stand, up to 600 */
  const pts = hs.filter((i) => !SURF[i].bad).flatMap((i) => { const o = []; for (let x = SURF[i].x1 + 20; x < SURF[i].x2 - 10; x += 60) o.push([x, SURF[i].y - 42]); return o; });
  let see = 0, all = 0, far = 0;
  for (const a of pts) for (const b of pts) { const d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (d > 30 && d < 600) { all++; if (!blocked(...a, ...b)) { see++; if (d > 350) far++; } } }
  for (const mode of ['tdm', 'koth']) {
    const w = CLS.map(() => [0, 0, 0, 0]), t0 = Date.now(); let n = 0, tox = 0, toxD = 0, len = 0, dist = 0, k = 0, stuck = 0, own = 0, time = 0, dead = 0;
    while (Date.now() - t0 < secs * 500) {
      start(rnd(6), 1, false, KIT.map((k) => k.map((o) => rnd(o.length))), mode, [], m); G.ready = 0; G.me.bot = true;
      for (const p of G.P) p.sk = 0.5;
      const a = G.t; let f = 0;
      while (G.state === 'play') {
        tick(1 / 60);
        for (const e of G.ev) if (e.k === 'die') { dead++; if (e.src) { k++; dist += Math.hypot(e.src.x - e.v.x, e.src.y - e.v.y); } if (inPool(e.v)) { toxD++; if (!e.src) own++; } }
        G.ev.length = 0;
        if (f++ % 30 === 0) for (const p of G.P) if (!p.dead) { time++; if (inPool(p)) tox++; if (!(p.y < 1040 && p.x > 0 && p.x < 3660)) { bad++; console.log('out of the world', p.x, p.y); } }
        if (f > 60 * 900) { bad++; console.log(M.id, mode, 'never ends'); break; }
      }
      n++; len += G.t - a;
      const win = G.score[0] > G.score[1] ? 0 : 1;
      for (const p of G.P) { w[p.cls][0]++; w[p.cls][1] += p.team === win; w[p.cls][2] += p.k; w[p.cls][3] += p.d; }
    }
    console.log(`${M.id} ${mode} | matches ${n}, ${Math.round(len / n)} s, kills ${Math.round(dead / n)}, from ${Math.round(dist / k)} px | sees ${Math.round(see / all * 100)}%, long views ${Math.round(far / all * 100)}% | in the toxic ${(tox / time * 100).toFixed(1)}% of the time, deaths there ${Math.round(toxD / dead * 100)}% (own fault ${Math.round(own / dead * 100)}%)`);
    console.log('  wins % ' + CLS.map((c, i) => c.name + ' ' + Math.round(w[i][1] / w[i][0] * 100) + ' (k/d ' + (w[i][2] / w[i][3]).toFixed(2) + ')').join(', '));
  }
});
console.log('problems', bad);
