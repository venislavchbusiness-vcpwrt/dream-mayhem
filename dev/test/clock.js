// what happens when the clock runs out: the leader wins at once, level goes on until somebody scores. node clock.js
const fs = require('fs');
const X = new Function(fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,KIT}')();
const { G, start, tick, KIT } = X;
const load = () => KIT.map((k) => k.map((o) => (Math.random() * o.length) | 0));
let bad = 0;
for (const mode of ['tdm', 'koth']) {
  const L = [];
  for (let g = 0; g < 60; g++) {
    start(g % 6, 1, false, load(), mode);
    G.me.bot = true;
    G.ready = 0;
    for (let i = 0; i < 1200; i++) tick(1 / 60);
    if (G.state !== 'play') continue;
    G.score = [9, 9];
    G.time = 0.01;
    const lead = g % 3 === 0;
    if (lead) G.score[g % 2] = 11;
    let n = 0;
    do {
      tick(1 / 60);
      G.ev.length = 0;
      n++;
    } while (G.state === 'play' && n < 60 * 240);
    const s = G.score.join('-');
    if (G.state !== 'end' || G.score[0] === G.score[1] || (lead && n > 2)) {
      bad++;
      console.log('BAD', mode, s, n);
    }
    for (let i = 0; i < 300; i++) tick(1 / 60);
    if (G.score.join('-') !== s) {
      bad++;
      console.log('BAD score moved after the end', mode, s, G.score.join('-'));
    }
    if (!lead) L.push(n / 60);
  }
  L.sort((a, b) => a - b);
  console.log(mode, 'extra time in seconds, usual', L[L.length >> 1].toFixed(0), 'longest', L[L.length - 1].toFixed(0));
}
console.log('problems', bad);
