// tricks that must not make anybody MVP, and cases that must pay the right one. node cheat.js
const fs = require('fs');
const X = new Function(fs.readFileSync(require('path').join(__dirname, '../src/rules.js'), 'utf8') + ';return{G,start,tick,hit,hitS}')();
const { G, start, tick, hit, hitS } = X; let bad = 0;
const ok = (n, v, good) => { bad += !good; console.log(good ? 'ok ' : 'BAD', n, v); };
const fresh = () => { start(3, 1, false, null, 'tdm'); G.ready = 0; G.P.forEach((p) => { p.bot = false; p.inv = 0; p.pt = 0; p.hp = p.max = 1000; }); return G.P; };
let P = fresh(); hit(P[3], 900, P[0], 0, 0); hit(P[3], 100, P[1], 0, 0); ok('stolen kill: worker, thief', [P[0].pt, P[1].pt], P[0].pt > 2 * P[1].pt && P[1].k === 1);
P = fresh(); hit(P[3], 500, P[0], 0, 0); P[3].hp = 1000; hit(P[3], 1000, P[1], 0, 0); ok('a healed scratch gets no share of the kill', P[0].pt, P[0].pt === 20);
P = fresh(); hit(P[0], 9999, P[0], 0, 0); ok('killing yourself', P[0].pt, P[0].pt === -50);
P = fresh(); hit(P[3], 5000, P[0], 0, 0); ok('overkill counts once', P[0].pt, P[0].pt === 100);
P = fresh(); P[1].hp = 200; P[1].cr = new Map([[P[3], { n: 800, t: G.t }]]); hit(P[3], 1000, P[0], 0, 0); ok('saving a teammate', [P[0].pt, P[0].did.save], P[0].pt === 120 && P[0].did.save === 1);
P = fresh(); P[3].hits[P[1].team * 3 + P[1].i] = G.t; hit(P[3], 1000, P[0], 0, 0); ok('stun for a teammate, no damage', P[1].pt, P[1].pt === 10 && P[1].a === 1);
P = fresh(); G.t += 9; P[3].hp = 80; P[3].iron = P[0].iron = 5; hit(P[3], 13, P[0], 0, 0); ok('two shock skins: deaths, score', [P[3].d, G.score.join(':')], P[3].d === 1 && G.score[0] === 1);
P = fresh(); const o = { x: 0, y: 0, hp: 1000, max: 1000, team: 1, own: P[3], spot: {}, sen: 'dome' }; G.S.push(o); hitS(o, 950, P[0]); hitS(o, 500, P[1]); ok('sentry shared by damage', [P[0].pt, P[1].pt], Math.abs(P[0].pt - 9.5) < 0.01 && Math.abs(P[1].pt - 0.5) < 0.01);
P = fresh(); for (let i = 0; i < 60 * 230 && G.state === 'play'; i++) { tick(1 / 60); G.ev.length = 0; } ok('standing idle all match', P.map((p) => Math.round(p.pt)).join(), P.every((p) => p.pt <= 0.01));
ok('no broken numbers', '', G.P.every((p) => Number.isFinite(p.pt) && Object.values(p.did).every(Number.isFinite)));
console.log('problems', bad);
