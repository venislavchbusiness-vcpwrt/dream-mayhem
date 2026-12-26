"""Our six. Faces, hair, clothes. Each one is himself, only made properly"""
from borsuk_gear import *
X_ = Vector((1, 0, 0)); Z = Vector((0, 0, 1)); N8 = np.linspace(0, 2 * math.pi, 9)[:-1]
MA = 'macrodetails/'; FE = {MA + 'caucasian-female-young': 1, MA + 'universal-female-young-averagemuscle-averageweight': .55, MA + 'universal-female-young-maxmuscle-averageweight': .5, MA + 'proportions/female-young-averagemuscle-averageweight-idealproportions': .9, MA + 'height/female-young-averagemuscle-averageweight-maxheight': .35, 'breast/female-young-averagemuscle-averageweight-averagecup-maxfirmness': .7,
      'armslegs/*-hand-scale-incr': .35, 'armslegs/*-foot-scale-incr': .5, 'head/head-scale-horiz-incr': .3, 'head/head-scale-depth-incr': .3, 'head/head-scale-vert-incr': .3, 'eyes/*-eye-scale-incr': .55, 'mouth/mouth-lowerlip-volume-incr': .8, 'mouth/mouth-upperlip-volume-incr': .7, 'cheek/*-cheek-bones-incr': .8, 'cheek/*-cheek-inner-decr': .5, 'chin/chin-triangle': .5, 'nose/nose-scale-horiz-decr': .3, 'expression/units/caucasian/eyebrows-@-down': .45, 'armslegs/*-upperleg-muscle-incr': .5}
def MAN(mus, fat, **k):
    d = {q: v for q, v in T.items() if not q.startswith(MA)}; d.update({MA + 'caucasian-male-young': 1, MA + 'universal-male-young-maxmuscle-averageweight': mus, MA + 'universal-male-young-maxmuscle-maxweight': fat, MA + 'proportions/male-young-maxmuscle-averageweight-idealproportions': .7, MA + 'height/male-young-maxmuscle-averageweight-maxheight': .2}); return d
def slim(d, k):
    for q in d:
        if q.startswith(('torso/', 'armslegs/', 'neck/')) and 'foot' not in q: d[q] *= k
    return d
def skinm(a, b, red=(.72, .25, .19), stub=(.30, .22, .20), lips=(.55, .16, .14)):
    m = Mat('skin'); n1 = m.noise(1.3, 6, .6); n2 = m.noise(22, 5, .65); pore = m.voro(60, 'F1'); c = m.mix(m.rng(n1, .3, .7), a, b); c = m.mix(m.math('MULTIPLY', m.attr('red'), .5), c, red); c = m.mix(m.math('MULTIPLY', m.attr('stub'), m.rng(n2, .3, .6, .45, .85)), c, stub); c = m.mix(m.attr('lips'), c, lips); c = m.mix(m.attr('shade'), c, (.10, .06, .06)); ao = m.ao(.5, .3, .95); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, ao), .6), c, tuple(q * .45 for q in a)); c = m.mix(m.math('MULTIPLY', m.rng(m.noise(2.6, 8, .7), .58, .74), .22), c, tuple(q * .3 for q in a))
    return m.set(col=c, rough=m.rng(n2, .3, .7, .36, .52), sss=.12, sssc=.12, spec=.5, nrm=m.bump(m.math('ADD', m.math('MULTIPLY', pore, .7), n2), .22, .02))
def drape(P0, n, L, seg, d, B, gap, rnd, wild):
    """a long hair that lies on whatever is under it"""
    P = [P0 - n * .02]; q = P0 + n * .05; v = (n * .6 + d(q, 0)).normalized(); st = L / seg; P.append(q.copy())
    for i in range(seg):
        v = (v * .45 + d(q, (i + 1) / seg) * .55 + Vector((rnd.gauss(0, wild), rnd.gauss(0, wild), rnd.gauss(0, wild)))).normalized(); q = q + v * st; h, hn, _, ds = B.find_nearest(q)
        if h is not None and (q - h).dot(hn) < gap: q = h + hn * gap
        P.append(q.copy())
    return P
def face(h, k):
    """k: style of hair, brows, moustache, colours"""
    b = h.body; ids = b['ids']; V = h.V; hf0 = h.G['body']; ir = k.get('iris', (.20, .30, .34)); gz = (.02, 0, -.06); eL, cL = eye(h, 'L', gz, ir); eR, cR = eye(h, 'R', gz, ir); O = [eL, eR]; E = (cL + cR) / 2; s = (cL - cR).length; h.E, h.s = E, s; h.top = V[np.unique(np.array(hf0))][:, 2].max(); fem = k.get('fem'); rnd = random.Random(3)
    loc = lambda p: ((p[0] - E.x) / s, (p[1] - E.y) / s, (p[2] - E.z) / s); h.loc = loc; el = lambda p, c, r: max(0, 1 - sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3))); A = {q: [] for q in ('red', 'stub', 'lips', 'shade')}; c01 = lambda x: max(0, min(1, x)); st = k.get('stub', .3); sc = k.get('scalp', 0); lz = (float(h.J['oris01____tail'][2] + h.J['oris05____tail'][2]) / 2 - E.z) / s; print('lips', round(lz, 2))
    for i in ids:
        u, v, w = loc(V[i]); a = abs(u); rd = sb = lp = sh = 0
        if w > -3 and a < 2.2:
            rd = max(el((a, v, w), (0, -.9, -.75), (.45, .8, .4)), .75 * el((a, v, w), (.85, -.3, -.75), (.5, .9, .5)), .9 * el((a, v, w), (1.35, 1.1, -.3), (.35, .5, .8)), .3); lp = c01(el((u, v, w), (0, -.8, lz), (.46, .8, .19)) * 2.6)
            jaw = c01((-w - 1.05) / .35) * c01((1.15 - v) / .5) * c01((w + 2.9) / .5); mo = el((u, v, w), (0, -.7, -1.18), (.75, .8, .22)); sb = max(jaw, min(1, mo * 2)) * (1 - lp) * st; hl = max(c01((w - 1.15 - .1 * a) / .3) * c01((v + .1) / .4), c01((w + .9) / 1.) * c01((v - 1.15 + max(0, .9 * (w - .1))) / .3)); sb = max(sb, hl * sc)
            if fem: sh = k.get('lid', .10) * c01(el((a, v, w), (.56, -.3, .14), (.44, .6, .19)) * 1.6); rd *= .8
        elif w <= -3: rd = .12
        for q, x in zip(('red', 'stub', 'lips', 'shade'), (rd, sb, lp * (1 if fem else .35), sh)): A[q].append(x)
    for q in A: b.data.attributes.new(q, 'FLOAT', 'POINT').data.foreach_set('value', A[q])
    hc = k.get('hair', ((.014, .010, .009), (.06, .040, .028))); hm = hairmat('hair', *hc, .32); bm = hairmat('brow', *k.get('brow', ((.014, .010, .009), (.05, .034, .024))), .5); hf = [f for f in hf0 if V[f[0]][2] > E.z - 3.2 * s]
    if k.get('style') == 'mask': [h.stick(o, 'head') for o in O]; return O
    th = k.get('th', .085 if fem else .125)
    def brow(p): u, v, w = loc(p); u = abs(u); m = (k.get('bz', .30) if fem else .235) + k.get('bt', .26) * (u - .12) - (.42 if 'bt' not in k else .30) * max(0, u - .66); return 1 if .12 < u < 1.0 and abs(w - m) < th - .6 * th * max(0, u - .3) and v < .45 else 0
    P = [curl(p, n, lambda q, t, sg=(1 if p.x > E.x else -1): Vector((sg * .95, .12, .25 - .3 * t)), .17 * s * rnd.uniform(.7, 1.2), 0, .7, rnd, .08, 5) for p, n in scatter(V, hf, 170000, brow, rnd)]; O.append(grow_hair('brows', P, bm, .0065, .002))
    if fem:
        P = []
        for g in ('helper-l-eyelashes-1', 'helper-r-eyelashes-1'):
            for f in h.G[g]:
                q = sorted((Vector(V[i]) for i in f), key=lambda p: -p.y)
                for t in np.linspace(0, 1, 3): a, c_ = q[0].lerp(q[1], t), q[-1].lerp(q[-2], t); c_ = c_ if c_.z > E.z else a.lerp(c_, .4); (c_.z > E.z or t == 0) and P.append([a, a.lerp(c_, .5) , c_ + Vector((0, -.03, .02 if c_.z > E.z else -.01))])
        O.append(grow_hair('lash', P, hairmat('lash', (.004, .004, .004), (.01, .008, .008)), .0028, .001))
    if k.get('mous'):
        z_ = k['mous']
        def mo(p): u, v, w = loc(p); a = abs(u); return 1 if a < .72 and v < .2 and -1.36 + .08 * a - .30 * max(0, a - .35) < w < -1.08 - .20 * a else 0
        P = [curl(p, n, lambda q, t, sg=math.copysign(1, p.x - E.x), u=abs(loc(p)[0]): Vector((sg * (.5 + .4 * u), -.35, -.6 - .3 * t)), s * z_ * rnd.uniform(.7, 1.2), 0, .5, rnd, .08, 6) for p, n in scatter(V, hf, 150000, mo, rnd)]; O.append(grow_hair('mous', P, bm, .007, .002))
    def zone(p):
        u, v, w = loc(p); a = abs(u); front = (1.18 if fem else 1.32) + .12 * a * a
        if v < .1 and w < front or w < .15 and v < 1.75 or v < .85 and w < (1.18 if fem else 1.32) - .9 * (v - .1) or w < (-.95 if not fem else -.6): return 0
        return 1 if (w > 1.35 and a < 1.0) or (v > 2.2 and w > 1.1 and a < .9) else 2
    style = k.get('style'); P = []; Ps = []
    if style in ('quiff', 'buzz'):
        for p, n in scatter(V, hf, 260000, lambda p: zone(p) > 0, rnd):
            z = zone(p); u, v, w = loc(p)
            if style == 'quiff' and z == 1:
                if rnd.random() < .5: continue
                kk = max(0, 1 - max(0, v) / 2.4); P.append(curl(p, n, lambda q, t, u=u, k=kk: Vector((u * .16 - .08, -.50 * k * (1 - 2.0 * t) + 1.0 * t + .40 * (1 - k), 1.25 - 1.15 * t)), s * (.60 + 1.05 * kk) * rnd.uniform(.7, 1.15), 0, .55, rnd, .06, 10))
            elif rnd.random() < (.35 + .65 * c01((w - .1) / 1.1) if style == 'quiff' else .8): Ps.append(curl(p, n, lambda q, t: Vector((u * .1, .5, -.3)), s * ((.035 + .13 * c01((w - .3) / 1.2)) if style == 'quiff' else .06) * rnd.uniform(.7, 1.3), 0, .5, rnd, .1, 3))
        if P: O.append(grow_hair('hair', P, hm, .0085, .003))
        O.append(grow_hair('sides', Ps, hm, .0045, .0015))
    if style in ('curls', 'waves'):  # a big head of red curls: every lock is a spiral around its own path, swept off the face
        bod = [f for f in hf0 if V[f[0]][2] > E.z - (9 if style == 'curls' else 17) * s]; wv = style == 'waves'; sk = k.get('sleek'); B = BVHTree.FromPolygons([tuple(v) for v in V], bod); lk = [(p, n) for p, n in scatter(V, hf, 5200, lambda p: zone(p) > 0, rnd)][:k.get('locks', 800) * (2 if sk else 1)]
        for p, n in lk:
            u, v, w = loc(p); sg = 1 if u > (.0 if sk else -.30) else -1; f = c01((1.3 - v) / 1.4) * c01((w - .5) / .6); L = s * rnd.uniform(4.0, 5.8) * (.80 + .35 * c01((v - .4) / 1.4)); jx, jy = rnd.gauss(0, .20), rnd.gauss(0, .20)
            if wv: L = s * rnd.uniform(8.2, 11.5); jx *= .12 if sk else .55; jy *= .12 if sk else .5
            gd = drape(p, n * (.12 if sk else 1), L, 48, lambda q, t, sg=sg, f=f, jx=jx, jy=jy: Vector((sg * (1.0 * f * max(0, 1 - 5 * t) + .16 * max(0, 1 - 1.2 * t)) + jx + .10 * (0 if sk else math.sin(t * 7 + jx * 9)), ((.42 if sk else .95) * f + .30) * max(.10, 1 - 2.2 * t) + jy + (.34 * (.12 < t < .55) if sk else .22 * t * t), .12 * max(0, 1 - 14 * t) - 1.3 * min(1, t * 6))), B, .025 + .09 * rnd.random() if sk else .05 + .26 * rnd.random() ** 1.5, rnd, .012) if wv else drape(p, n, L, 34, lambda q, t, sg=sg, f=f, jx=jx, jy=jy: Vector((sg * (1.0 * f * max(0, 1 - 1.6 * t) + .30 * max(0, 1 - 1.4 * t)) + jx, (.80 * f + .40) * max(.15, 1 - 1.4 * t) + jy, .45 * max(0, 1 - 5 * t) - 1.25 * min(1, t * 2.6))), B, .10 + .50 * rnd.random(), rnd, .02)
            if any(lc[1] < .35 and abs(lc[0]) < 1.2 and -2.2 < lc[2] < .95 for lc in map(loc, gd)): continue
            if wv and ((gd[-1] - gd[0]).length < .62 * L or sk and (gd[-1].z > E.z - 5.2 * s or max(abs(q.x - E.x) for q in gd) > 2.7 * s)): continue
            m_ = len(gd); T_ = [(gd[min(m_ - 1, i + 1)] - gd[max(0, i - 1)]).normalized() for i in range(m_)]; r0 = s * (.02 if sk else rnd.uniform(.10, .19) if wv else rnd.uniform(.085, .15)); turns = L / s * (rnd.uniform(.26, .40) if wv else rnd.uniform(1.15, 1.7)); ph = rnd.uniform(0, 6.28); hd = rnd.choice((-1, 1))
            for _ in range(46 if wv else 24):
                ox, oy, oz = rnd.gauss(0, .095 if wv else .030) * s, rnd.gauss(0, .095 if wv else .030) * s, rnd.gauss(0, .16 if wv else .10); rr = r0 * rnd.uniform(.80, 1.20); Q = []; end = int(m_ * rnd.uniform(.86, 1))
                for i in range(max(6, end)):
                    t = i / (m_ - 1); x_ = T_[i].cross(Vector((.31, .87, .13))).normalized(); y_ = T_[i].cross(x_); a_ = ph + hd * turns * 6.283 * t + oz; g_ = rr * min(1, t * 5) * (1 - .35 * t); Q.append(gd[i] + x_ * (math.cos(a_) * g_ + ox * min(1, t * 6)) + y_ * (math.sin(a_) * g_ + oy * min(1, t * 6)))
                P.append(Q)
        O.append(grow_hair('hair', P, hm, *((.0052, .002) if wv else (.0105, .005))))
    if style in ('bob', 'long'):
        bod = [f for f in hf0 if V[f[0]][2] > E.z - (4.5 if style == 'bob' else 13) * s]; B = BVHTree.FromPolygons([tuple(v) for v in V], bod); par = -.35; clumps = [(rnd.gauss(0, .16), rnd.gauss(0, .16), rnd.uniform(.86, 1.08)) for _ in range(90)]; lng = style == 'long'
        for p, n in scatter(V, hf, 42000 if lng else 40000, lambda p: zone(p) > 0, rnd):
            u, v, w = loc(p); sg = 1 if u > par else -1; frt = c01((.9 - v) / 1.2) * c01((w - .6) / .6); ci = int((u * 3.1 + v * 2.3 + w * 1.7 + 40) * 5) % 90; cx, cy, cl = clumps[ci]
            if lng: L = s * (5.2 if v > .9 else 4.6) * cl * rnd.uniform(.88, 1.05); d = lambda q, t, sg=sg, f=frt, cx=cx, cy=cy, u=u, v=v: Vector((sg * (.75 * f * (1 - t) + .22) + cx, (.35 if t < .25 else .10) + cy + .10 * math.sin(t * 9 + cx * 20), .30 * f * (1 - 4 * t) - 1.0 * min(1, t * 3 + .25)))
            else: end = (-1.75 - .25 * c01(1.2 - v)) * s + E.z; L = max(.5 * s, (p.z - end) * 1.12 + .55 * s * (w > 1)) * cl * rnd.uniform(.92, 1.06); d = lambda q, t, sg=sg, f=frt, cx=cx, cy=cy, u=u: Vector((sg * (.95 * f * (1 - t) + .20 - .55 * max(0, t - .72) * 3) + cx * .7, .22 * (1 - t) + cy * .7 - .25 * max(0, t - .7), .32 * f * (1 - 4 * t) - 1.0 * min(1, t * 2.6 + .2)))
            P.append(drape(p, n, L, 15, d, B, (.10 + .16 * rnd.random()) * (1.5 if not lng else 1), rnd, .035))
        O.append(grow_hair('hair', P, hm, .0105, .0035))
    for o in O: h.stick(o, 'head')
    return O
# ---------- clothes ----------
class Tailor:
    def __init__(s, h, M): s.h, s.M = h, M; s.T = tree(h, 0, pick(h, TORSO)); s.fr = Frame((0, 0, 0), (0, 0, 1), (0, -1, 0)); s.J = lambda b: Vector(h.rig.data.bones[b].head_local); s.k = (s.J('neck01').z - s.J('root').z) / 6.13; s.z0 = s.J('root').z; h.fleece = []; s.st = 'spine02'; s.w = {}
    def z(s, v): return s.z0 + (v - 10.54) * s.k  # heights measured on Borsuk, moved to this body
    def add(s, o, b): s.h.rigid(o, b); return o
    def arm(s, sd): 
        h = s.h; sx = -1 if sd == 'R' else 1; F = [f for f in pick(h, ('upperarm', 'lowerarm', 'shoulder01', 'clavicle', 'wrist')) if h.V[f[0]][0] * sx > 0]; sh, el, wr = (s.J(b + sd) for b in ('upperarm01.', 'lowerarm01.', 'wrist.')); return tree(h, 0, F), Frame(sh, el - sh, (sx * .55, 0, 1)), Frame(el, wr - el, (sx * .5, .3, 1)), sx
    def leg(s, sd):
        h = s.h; sx = -1 if sd == 'R' else 1; F = [f for f in pick(h, ('lowerleg', 'upperleg', 'foot')) if h.V[f[0]][0] * sx > 0]; return tree(h, .1, F), s.J('upperleg02.' + sd), s.J('lowerleg01.' + sd), s.J('foot.' + sd), sx
    def tank(s, m): h = s.h; z = s.z; return h.skinned(shell(h, lambda v: z(10.2) < v[2] < z(16.3) and abs(v[0]) < 2.3 and not (v[2] > z(15.8) and abs(v[0]) < .9), .05, m, 'tank', 1, .05, 2))
    def jacket(s, m, sleeve=.9, off=.2, openw=.5, fold=1., bottom=10.0, top=16.35, stripes=None, puff=0, th=.09, sub=2, smooth=5):
        """sleeve: how far from the wrist it ends, in dm (big = short sleeves). openw 0 = closed"""
        h = s.h; V = h.V; z = s.z; wr = [s.J('wrist.R'), s.J('wrist.L')]; el = [s.J('lowerarm01.R'), s.J('lowerarm01.L')]; far_ = lambda v: min((Vector(v) - q).length for q in wr); arm = ('upperarm', 'lowerarm', 'shoulder01', 'clavicle'); jb = TORSO + arm
        opn = lambda v: openw and v[1] < -.2 and abs(v[0]) < openw + .16 * max(0, v[2] - z(13.2)) and v[2] < z(16.2)
        ok = {i: V[i][2] > z(bottom) and far_(V[i]) > sleeve and not opn(V[i]) and not (V[i][2] > z(top) and abs(V[i][0]) < 1.5 * s.k) and V[i][2] < z(17) and dom(h, i).startswith(jb) for i in h.vw}; keep = [f for f in h.G['body'] if all(ok.get(i) for i in f)]
        bust = lambda v: .12 if v[1] < -.6 else 0
        O = np.array([off + puff * math.exp(-((far_(v) - sleeve - .5) / .6) ** 2) * (abs(v[0]) > 2.6 * s.k) + puff * .7 * math.exp(-((v[2] - z(bottom + .6)) / .5) ** 2) * (abs(v[0]) < 2.4) for v in V])[:, None]; o = h.sub('jacket', keep, V + h.N * O, m, rig=False); mod(o, 'SMOOTH', factor=.5, iterations=smooth); mod(o, 'SUBSURF', levels=sub, render_levels=sub); bake(o); me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); d = np.zeros(n)
        for i, (x, y, zz) in enumerate(co.tolist()):
            p = Vector((x, y, zz)); de = min((p - q).length for q in el); w = .25 + 1.0 * math.exp(-(de / .9) ** 2) + .7 * math.exp(-((zz - z(11.3)) / .9) ** 2) * (abs(x) < 2.3); q = mn.noise((x * .8, y * .8, (zz + .5 * abs(x)) * 1.9)); d[i] = fold * w * (.12 * max(-.4, 1 - abs(q) * 2.6) + .04 * mn.noise((x * 1.6, y * 1.6, zz * 3.2)))
        co += no * d[:, None].astype(np.float32); me.vertices.foreach_set('co', co.ravel()); me.update()
        if stripes:
            at = me.attributes.new('stripe', 'FLOAT', 'POINT'); L = []; B = [(s.arm(sd)[1], s.arm(sd)[2]) for sd in 'RL']
            for x, y, zz in co.tolist():
                p = Vector((x, y, zz)); best = 0
                fa, fw = B[0 if x < 0 else 1]
                if abs(x) > 1.35 * s.k:
                    f = fa if (p - fa.o).dot(fa.z) < fa.len else fw; q = p - f.at((p - f.o).dot(f.z)); a = math.atan2(q.dot(f.y), q.dot(f.x)) * q.length; a -= 0; best = 1 if min(abs(a - .17), abs(a + .17)) < .075 else 0
                L.append(best)
            at.data.foreach_set('value', L)
        mod(o, 'SOLIDIFY', thickness=th, offset=1); return h.skinned(o)
    def collar(s, m, z0=15.75, z1=16.7, w=150, off=.36, th=.2): q, _ = plate(s.T, s.fr, [(s.z(z0), -w, w), (s.z(z1), -w + 6, w - 6)], off, th, m, 50, 8, 5, .08, bulge=.08); return s.add(q, 'spine01')
    def belt(s, m, pm, items, off=.30, z0=10.2, buckle=None):
        q, at = plate(s.T, s.fr, [(s.z(z0), -180, 180), (s.z(z0) + .6, -180, 180)], off, .13, m, 60, 5, 6, .03, closed=True); bu = lambda a, v=.5: at((a + 180) / 360, v); L = [q, orient(box(.95, .72, .16, buckle or s.M['steel'], bv=.06), *bu(0))]; s.bu = bu
        for a, w, hh, m_ in items: p, nn = bu(a, .4); L.append(orient(pouch(w, hh, .42, m_, m, s.M['steel']), p - Vector((0, 0, hh * .17)), nn))
        return s.add(join(L, 'belt'), 'spine05')
    def pants(s, m, stripes=False, fold=1., loose=1.):
        h = s.h; V = h.V; kz = s.J('lowerleg01.R').z; hz = s.z(10.75); az = s.J('foot.R').z; q_ = kz / 5.71
        def off(v): z = v[2] / q_; return loose * (.13 + .09 * math.exp(-((z - 9) / 1.6) ** 2) + .13 * math.exp(-((z - 6.6) / 1.0) ** 2) + .24 * math.exp(-((z - 4.1) / .55) ** 2)) - .06 * max(0, min(1, (3.2 - z) / .4)) - .05 * max(0, z - 10)
        o = shell(h, lambda v: 2.5 * q_ < v[2] < hz and abs(v[0]) < 3.4, off, m, 'pants', sub=0, th=0); mod(o, 'SMOOTH', factor=.5, iterations=3); mod(o, 'SUBSURF', levels=3, render_levels=3); bake(o); me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); d = np.zeros(n); lx = abs(s.J('lowerleg01.R').x); stp = []
        for i, (x, y, z) in enumerate(co.tolist()):
            z /= q_; g = 1 if x > 0 else -1; back = max(0, min(1, (y + .2) / .8 + .3)); w = .22 + .9 * math.exp(-((z - 5.4) / 1.1) ** 2) * (.35 + .65 * back) + 1.0 * math.exp(-((z - 4.1) / .6) ** 2) + .75 * math.exp(-((z - 9.4) / .8) ** 2) * math.exp(-(x / 1.7) ** 2); tilt = .55 * (x - g * 1.7) + .35 * y; q = mn.noise((x * .55 + g * 7, y * .55, (z + tilt) * 1.9)); d[i] = fold * (w * (.17 * max(-.4, 1 - abs(q) * 2.6) + .06 * mn.noise((x * 1.3 + 9, y * 1.3, (z - tilt) * 3.6))) + .03 * mn.noise((x * .8, y * .8, z * .35)))
            if stripes: cy = -.33 + .30 * max(0, (z - 5.7) / 4.8); stp.append(1 if x * g > lx * .9 and min(abs(y - cy - .19), abs(y - cy + .19)) < .085 else 0)
        co += no * d[:, None].astype(np.float32); me.vertices.foreach_set('co', co.ravel()); me.update()
        if stripes: me.attributes.new('stripe', 'FLOAT', 'POINT').data.foreach_set('value', stp)
        mod(o, 'SOLIDIFY', thickness=.07, offset=0); bake(o); return h.weightlike(o)
    def shaft(s, sd, m, straps, top=.62, cuff=None, guard=None):
        B, hip, kn, an, sx = s.leg(sd); fs = Frame(an, kn - an, (0, -1, 0)); l = fs.len; o, _ = plate(B, fs, [(.35, -180, 180), (l * .30, -180, 180), (l * top, -180, 180)], .09, .14, m, 44, 14, 4, .05, closed=True, far=4); L = [o]
        if cuff: q, _ = plate(B, fs, [(l * (top - .07), -180, 180), (l * (top + .05), -180, 180)], .17, .18, cuff, 44, 4, 4, .07, closed=True, far=4); L.append(q)
        for t in straps: q, sa = strap(B, [(fs.at(l * t), fs.dir(a)) for a in N8], .24, s.M['leather'], .08, .23, True, 40, 4); L += [q, orient(box(.3, .32, .09, s.M['steel'], bv=.03), *sa(.80 if sd == 'R' else .3))]
        if guard: o, at = plate(B, fs, [(l * .10, -36, 36), (l * .4, -52, 52), (l * (top + .1), -50, 50)], .29, .12, guard, 16, 12, 6, .05, bulge=.07, far=4); o2, _ = plate(B, fs, [(l * .18, -8, 8), (l * (top + .04), -10, 10)], .43, .08, s.M['dark'], 5, 10, 6, .03, bulge=.05, far=4); L += [o, o2] + rivets(at, [(.08, .12), (.92, .12), (.06, .85), (.94, .85)], .06, s.M['steel'])
        s.add(join(L, 'shaft'), 'lowerleg01.' + sd)
    def knee(s, sd, m, m2):
        B, hip, kn, an, sx = s.leg(sd); q = s.k; fk = Frame(kn - Vector((0, 0, .75 * q)), (0, 0, 1), (0, -1, 0)); o, at = plate(B, fk, [(.05, -34, 34), (.5 * q, -56, 56), (1.0 * q, -56, 56), (1.5 * q, -36, 36)], .26, .14, m, 16, 12, 6, .06, bulge=.15); o2, a2 = plate(B, fk, [(.3 * q, -26, 26), (.75 * q, -40, 40), (1.2 * q, -28, 28)], .42, .09, m2, 12, 10, 6, .04, bulge=.15); L = [o, o2] + rivets(a2, [(.12, .5), (.88, .5)], .055, s.M['steel'])
        for z in (.35 * q, 1.2 * q): L.append(strap(B, [(fk.at(z), fk.dir(a)) for a in N8], .22, s.M['web'], .06, .21, True, 40, 4)[0])
        s.add(join(L, 'knee'), 'lowerleg01.' + sd)
    def thigh(s, sd, sm, flap=None, pm=None, plt=None):
        B, hip, kn, an, sx = s.leg(sd); ft = Frame(kn, hip - kn, (sx, -.35, 0)); l = ft.len; L = [strap(B, [(ft.at(l * t), ft.dir(a)) for a in N8], .26, sm, .07, .20, True, 44, 4)[0] for t in (.50, .74)]; m = flap or plt or s.M['web']; q, at = plate(B, ft, [(l * .36, -34, 34), (l * .86, -38, 38)], .25, .05 if not plt else .11, m, 10, 10, 4, .02)
        if flap or plt: L.append(q)
        else: bpy.data.objects.remove(q)
        if pm: L.append(orient(pouch(1.05 * s.k, 1.25 * s.k, .4, pm, sm, s.M['steel']), *at(.5, .5)))
        s.add(join(L, 'thigh'), 'upperleg02.' + sd)
    def pauldron(s, sd, lam, m, stripe=None, k=1.):
        """lam: [(from, to, half angle, off, thick, material)] along the upper arm"""
        B, fa, fw, sx = s.arm(sd); q = s.k
        for i, (t0, t1, a, of, th, mm) in enumerate(lam):
            t0 *= q; t1 *= q; rows = [(t0, -a * .55, a * .55), (t0 * .5 + t1 * .5, -a, a), (t1, -a * .94, a * .94)]; o, at = plate(B, fa, rows, of, th, mm, 30, 14 if not i else 7, 10, .06, bulge=.12 if not i else .03, far=6); L = [o] + rivets(at, [(.05, .8), (.95, .8), (.28, .9), (.72, .9), (.5, .9)] if not i else [(.05, .6), (.95, .6)], .07, s.M['steel'])
            if not i: L.append(plate(B, fa, [(t1 - .16, -a * .95, a * .95), (t1 + .05, -a * .95, a * .95)], of + .03, th + .07, m, 30, 3, 10, .04, far=6)[0])
            if not i and stripe: L.append(plate(B, fa, [(t0 + .1, -10, 10), (t1 - .16, -17, 17)], of + th + .02, .05, stripe, 8, 14, 10, .015, bulge=.10, far=6)[0])
            s.add(join(L, 'pauldron'), 'upperarm01.' + sd)
    def band(s, sd, m, t=.66, w=.5, off=.12, mark=None):
        B, fa, fw, sx = s.arm(sd); q, sa = strap(B, [(fa.at(fa.len * t), fa.dir(a)) for a in N8], w, m, .07, off, True, 44, 4); L = [q]
        if mark: p, nn = sa(.0); L.append(orient(box(.14, w * 1.1, .05, mark, bv=.01), p, nn, up=fa.z, spin=.3))
        s.add(join(L, 'band'), 'upperarm02.' + sd)
    def bracer(s, sd, m, pl, pl2=None, off=.06, span=(.40, .97)):
        B, fa, fw, sx = s.arm(sd); l = fw.len; a, b = span; o, _ = plate(B, fw, [(l * a, -180, 180), (l * b, -180, 180)], off, .09, m, 40, 12, 3, .03, closed=True, far=3); L = [o]
        if pl: o, at = plate(B, fw, [(l * (a - .05), -58, 58), (l * (a + b) / 2, -72, 72), (l * (b - .03), -58, 58)], off + .11, .12, pl, 18, 12, 5, .05, far=3); L += [o] + rivets(at, [(.1, .1), (.9, .1), (.1, .9), (.9, .9)], .055, s.M['steel'])
        if pl2: L.append(plate(B, fw, [(l * (a + .06), -20, 20), (l * (b - .08), -24, 24)], off + .24, .06, pl2, 8, 10, 5, .03, far=3)[0])
        for t in (a + .1, b - .1): L.append(strap(B, [(fw.at(l * t), fw.dir(q)) for q in N8], .2, s.M['black'], .06, off + .10, True, 40, 3)[0])
        s.add(join(L, 'bracer'), 'lowerarm02.' + sd)
    def glove(s, sd, m, full=True):
        h = s.h; V = h.V; sx = -1 if sd == 'R' else 1; wn = ('wrist.' + sd, 'finger', 'metacarpal'); wr = s.J('wrist.' + sd); hF = [f for f in h.G['body'] if V[f[0]][0] * sx > 0 and all(dom(h, i).startswith(wn) or dom(h, i) == 'lowerarm02.' + sd and (Vector(V[i]) - wr).length < .5 for i in f) and (full or not any(('finger%d-%d' % (k, j)) in dom(h, i) for i in f for k in range(1, 6) for j in (2, 3)))]
        g = h.sub('glove', hF, V + h.N * .055, m, rig=False); mod(g, 'SUBSURF', levels=1, render_levels=1); mod(g, 'SOLIDIFY', thickness=.045, offset=1); h.skinned(g)
    def chest(s, m, m2, trim=None, off=.30, z=(12.95, 13.5, 14.5, 15.2, 15.6), rear=True):
        T, fr = s.T, s.fr
        for g in (-1, 1):
            A = [(z[0], 4, 44), (z[1], 4, 58), (z[2], 4, 60), (z[3], 4, 48), (z[4], 8, 34)]; rows = [(s.z(t), *sorted((a * g, b * g))) for t, a, b in A]; o, at = plate(T, fr, rows, off, .14, m, 20, 16, 9, .05, bulge=.08); L = [o] + rivets(at, [(.07, .08), (.93, .12), (.95, .55), (.07, .93), (.9, .93)], .06, s.M['steel']); m2 = m2 or 0
            if m2: o2, a2 = plate(T, fr, [(s.z(13.75), *sorted((14 * g, 52 * g))), (s.z(14.9), *sorted((14 * g, 46 * g)))], off + .16, .07, m2, 14, 10, 9, .03, bulge=.08); L.append(o2)
            if trim and g < 0: L += [orient(box(.12, .6, .06, trim, bv=.02), *a2(.30 + .16 * k, .52), spin=.35) for k in range(3)]
            s.h.weightlike(join(L, 'chest'))
            if rear: A = [(12.6, 124, 172), (13.6, 114, 174), (14.8, 114, 174), (15.5, 138, 174)]; o, at = plate(T, fr, [(s.z(t), *sorted((a * g, b * g))) for t, a, b in A], off, .14, m, 16, 14, 8, .05); s.add(o, s.st)
            for z_, w in ((13.5, .36), (12.5, .32)): o, sa = strap(T, [((0, 0, s.z(z_)), (math.sin(math.radians(a * g)), -math.cos(math.radians(a * g)), 0)) for a in (44, 70, 95, 120, 140)], w, s.M['web'], .08, off - .06); s.add(join([o, orient(box(w * 1.2, .3, .1, s.M['dark'], bv=.03), *sa(.42))], 'cs'), s.st)
    def sash(s, m, off=.5, w=.74, rounds=None, ml=1):
        z = s.z; g = -ml; q, sa = strap(s.T, [((0, 0, z(15.6)), (.75 * g, -.35, .55)), ((0, 0, z(14.9)), (.45 * g, -1, 0)), ((0, 0, z(13.6)), (-.12 * g, -1, 0)), ((0, 0, z(12.2)), (-.62 * g, -1, 0)), ((0, 0, z(11.4)), (-g, -.35, 0)), ((0, 0, z(11.6)), (-g, .4, 0)), ((0, 0, z(12.6)), (-.5 * g, 1, 0)), ((0, 0, z(14.4)), (.35 * g, 1, 0)), ((0, 0, z(15.6)), (.7 * g, .5, .55))], w, m, .1, off, True, 90); L = [q]
        for k in range(9 if rounds else 0): p, nn = sa(.10 + .045 * k); L.append(orient(lathe([(-.40, .10), (.20, .10), (.26, .08), (.42, .05), (.50, .012)], rounds, 'Y', 12, bv=0), p + nn * .06, nn, up=(-.3 * g, 0, 1)))
        s.add(join(L, 'sash'), s.st)
