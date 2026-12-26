"""Borsuk as a person: skin with stubble, brows and moustache hair by hair, a real sheepskin coat"""
from wear import *
import wear
def skin_real(a, b, red, stub):
    m = Mat('skin'); n1 = m.noise(1.4, 7, .62); n2 = m.noise(24, 6, .7); n3 = m.noise(6, 5, .6); pore = m.voro(75, 'F1'); vein = m.noise(3.2, 8, .72, dist=1.2)
    c = m.mix(m.rng(n1, .30, .70), a, b); c = m.mix(m.math('MULTIPLY', m.attr('red'), m.rng(n3, .25, .7, .35, .85)), c, red); c = m.mix(m.rng(vein, .60, .72, 0, .28), c, red); c = m.mix(m.rng(m.voro(16, 'F1'), .0, .10, .30, 0), c, tuple(q * .45 for q in a)); c = m.mix(m.math('MULTIPLY', m.attr('stub'), m.rng(n2, .25, .65, .30, .62)), c, stub); c = m.mix(m.math('MULTIPLY', m.attr('lips'), .55), c, (.52, .20, .165)); c = m.mix(m.attr('shade'), c, (.24, .11, .09)); ao = m.ao(.45, .25, .95); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, ao), .7), c, tuple(q * .40 for q in a)); c = m.mix(m.math('MULTIPLY', m.rng(m.noise(2.4, 9, .72), .57, .74), .30), c, (.16, .10, .07))
    h_ = m.math('ADD', m.math('ADD', m.math('MULTIPLY', pore, 1.1), m.math('MULTIPLY', n2, 1.1)), m.math('MULTIPLY', n3, .8)); return m.set(col=c, rough=m.rng(n2, .25, .75, .34, .60), sss=.16, sssc=.11, spec=.5, nrm=m.bump(h_, .30, .020))
def face_real(h, k):
    b = h.body; ids = b['ids']; V = h.V; hf0 = h.G['body']; gz = (.02, 0, -.05); eL, cL = eye(h, 'L', gz, k['iris']); eR, cR = eye(h, 'R', gz, k['iris']); O = [eL, eR]; E = (cL + cR) / 2; s = (cL - cR).length; h.E, h.s = E, s; h.top = V[np.unique(np.array(hf0))][:, 2].max(); rnd = random.Random(3); c01 = lambda x: max(0, min(1, x)); loc = lambda p: ((p[0] - E.x) / s, (p[1] - E.y) / s, (p[2] - E.z) / s); h.loc = loc; el = lambda p, c, r: max(0, 1 - sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)))
    up_ = h.J['oris05____tail']; lo_ = h.J['oris01____tail']; lz = (float(up_[2] + lo_[2]) / 2 - E.z) / s; nz_ = lz + .46; h.lz = lz
    def beard(p):  # how much beard grows here, 0..1
        u, v, w = loc(p); a = abs(u)
        if k.get('clean'): return 0
        if v > 1.25 or w > .20 or w < lz - 1.75: return 0
        lip = 1 - c01(el((u, v, w), (0, -.8, lz), (.47, .9, .17)) * 4)
        if a > .98 and v > .25: return c01((v - .30) / .42) ** 1.4 * c01((1.16 - v) / .16) * c01((.20 - w) / .22) ** .5 if w > lz + .55 else c01((1.15 - v) / .2)
        top = lz + .52 - .38 * c01((1.0 - a) / .75) if a > .45 else lz + .34
        return c01((top - w) / .16) * lip * c01((w - lz + 1.75) / .35)
    A = {q: [] for q in ('red', 'stub', 'lips', 'shade')}
    for i in ids:
        u, v, w = loc(V[i]); a = abs(u); rd = sb = lp = sh = 0
        if w > -3 and a < 2.2: rd = max(1.1 * el((a, v, w), (0, -1.0, -.72), (.38, .8, .36)), .75 * el((a, v, w), (.82, -.3, -.65), (.5, .9, .42)), 1.0 * el((a, v, w), (1.35, 1.1, -.3), (.35, .5, .8)), .22); lp = c01(el((u, v, w), (0, -.8, lz), (.46, .8, .18)) * 2.6); sb = beard(V[i]); hl = max(c01((w - 1.12 - .1 * a) / .3) * c01((v + .1) / .4), c01((w + .7) / 1.) * c01((v - 1.2 + max(0, .9 * (w - .1))) / .3)); sb = max(sb, .8 * hl); sh = .5 * c01(el((a, v, w), (.52, -.3, -.30), (.36, .6, .16)) * 1.4) + .35 * c01(el((a, v, w), (.50, -.2, .22), (.40, .6, .12)) * 1.4)
        elif w <= -3: rd = .15
        for q, x in zip(A, (rd, sb, lp, sh)): A[q].append(x)
    for q in A: b.data.attributes.new(q, 'FLOAT', 'POINT').data.foreach_set('value', A[q])
    dk, lt = k['hair']; hm = hairmat('hair', dk, lt, .34); bm = hairmat('brow', dk, tuple(q * 1.25 for q in lt), .5); hf = [f for f in hf0 if V[f[0]][2] > E.z - 3.6 * s]; N3 = lambda p, f: Vector((mn.noise(p * f), mn.noise(p * f + Vector((7, 3, 1))), mn.noise(p * f + Vector((2, 9, 5)))))
    # stubble: thousands of real short hairs
    P = [curl(p, n, lambda q, t: Vector((0, -.25, -1)), s * rnd.uniform(.025, .060), 0, .45, rnd, .22, 2) for p, n in scatter(V, hf, 150000, lambda p: beard(p) * .9, rnd)]; O.append(grow_hair('stubble', P, bm, .0019, .0010))
    # brows: soft at the start, dense in the middle, thin at the end; each hair lies along the arch
    def bl(u): return .27 + .30 * (u - .15) - .55 * max(0, u - .62) ** 1.3
    def brow(p): u, v, w = loc(p); u = abs(u); t = (u - .13) / .92; th = .092 * math.sin(math.pi * c01(t * .92 + .10)) ** .6; return (c01(t / .10) * .85 + .15) * c01(1.15 - abs(w - bl(u)) / max(th, .01) * .75) if 0 < t < 1 and abs(w - bl(u)) < th and v < .5 else 0
    P = []
    for p, n in scatter(V, hf, 170000, brow, rnd): u = abs(loc(p)[0]); sg = 1 if p.x > E.x else -1; under = 1 if loc(p)[2] < bl(u) else -1; rise = .95 * c01(1 - (u - .13) / .25); P.append(curl(p, n * .35, lambda q, t, sg=sg, u=u, r=rise, un=under: Vector((sg * (.35 + .65 * (1 - r)), .10, r + .30 * un - (.5 * max(0, u - .6)))), s * rnd.uniform(.10, .19), 0, .8, rnd, .10, 5))
    O.append(grow_hair('brows', P, bm, .0046, .0012))
    # lashes
    P = []
    for g in ('helper-l-eyelashes-1', 'helper-r-eyelashes-1'):
        for f in h.G[g]: q = sorted((Vector(V[i]) for i in f), key=lambda p: -p.y); [P.append([q[0].lerp(q[1], t), q[-1].lerp(q[-2], t)]) for t in (.1, .6)]
    O.append(grow_hair('lash', P, bm, .0030, .001))
    # moustache: starts under the nose, parts in the middle, falls over the lip and past the corners of the mouth
    def mo(p):
        if k.get('clean'): return 0
        u, v, w = loc(p); a = abs(u); hi = nz_ - .02 - .10 * a - .30 * max(0, a - .45); lo = lz + .10 - .16 * max(0, a - .35); return (.35 if a < .05 else 1) if a < .80 and v < .3 and lo < w < hi else 0
    P = []
    for p, n in scatter(V, hf, 230000, mo, rnd):
        u, v, w = loc(p); a = abs(u); sg = 1 if u > 0 else -1; cl = N3(p, 5) * .55; P.append(curl(p, n * .8, lambda q, t, sg=sg, a=a, cl=cl: Vector((sg * (.55 + .45 * a) * (1 - .35 * t), -.30 * (1 - t), -.62 - .55 * t)) + cl * .4, s * (.24 + .16 * a) * rnd.uniform(.75, 1.15), 0, .5, rnd, .07, 7))
    O.append(grow_hair('mous', P, bm, .0046, .0014))
    # hair: short faded sides, a pushed-back top that falls into strands
    def zone(p):
        u, v, w = loc(p); a = abs(u); front = 1.30 + .14 * a * a + .05 * math.sin(u * 9)
        if v < .1 and w < front or w < .15 and v < 1.75 or v < .85 and w < 1.30 - .9 * (v - .1) or w < -.85: return 0
        return 1 if (w > 1.38 and a < 1.02) or (v > 2.2 and w > 1.1 and a < .9) else 2
    P = []; Ps = []
    for p, n in scatter(V, hf, 330000, lambda p: zone(p + Vector([rnd.gauss(0, .055 * s) for _ in range(3)])) > 0, rnd):
        z = zone(p); u, v, w = loc(p); edge = c01((w - 1.38) / .22)
        if k.get('cap') and (z == 1 or w > 1.5): continue
        if z == 1:
            if rnd.random() < .45: continue
            kk = max(0, 1 - max(0, v + .1) / 2.5); cl = N3(p, 3.2) * .9; fly = rnd.random() < .015; L = s * (.42 + .78 * kk) * (.72 + .28 * edge) * rnd.uniform(.80, 1.12) * (1.25 if fly else 1); P.append(curl(p, n, lambda q, t, u=u, k=kk, cl=cl: Vector((u * .22 - .18, -.34 * k * (1 - 2.6 * t) + 1.20 * t + .55 * (1 - k), .95 - 1.25 * t)) + cl * (.25 + .5 * t), L, 0, .5, rnd, .07 if not fly else .25, 10))
        else: Ps.append(curl(p, n, lambda q, t, u=u: Vector((u * .1, .7, -.55)), s * (.03 + .13 * c01((w - .2) / 1.0) ** 1.3 + .30 * c01((w - .95) / .5)) * rnd.uniform(.7, 1.3), 0, .5, rnd, .10, 3))
    O.append(grow_hair('hair', P, hm, .0064, .0018)); O.append(grow_hair('sides', Ps, hm, .0036, .0012))
    for o in O: h.stick(o, 'head')
    return O
def suede(name, col):
    m = Mat(name); n1 = m.noise(1.0, 8, .62); n2 = m.noise(7, 6, .65); fine = m.noise(60, 3, .6); c = m.mix(m.rng(n1, .30, .70), tuple(q * .62 for q in col), tuple(min(1, q * 1.25) for q in col)); c = m.mix(m.rng(n2, .35, .7, 0, .35), c, tuple(q * .55 for q in col)); e = m.edge(.10, .02, .28); c = m.mix(m.math('MULTIPLY', e, .55), c, tuple(min(1, q * 1.6 + .04) for q in col)); a = m.ao(1.2, .15, .92); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, a), .85), c, tuple(q * .15 for q in col)); c = m.mix(m.math('MULTIPLY', m.rng(m.noise(1.8, 9, .75), .58, .72), .35), c, (.05, .035, .025)); return m.set(col=c, rough=.92, sheen=.45, spec=.2, nrm=m.bump(m.math('ADD', m.math('MULTIPLY', n2, .9), m.math('MULTIPLY', fine, .45)), .30, .035))
def edges_of(o):
    """the open edges of a garment as ordered lines"""
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.002); E_ = [e for e in b.edges if e.is_boundary]; nb = {}
    for e in E_: a, c = (tuple(v.co) for v in e.verts); nb.setdefault(a, []).append(c); nb.setdefault(c, []).append(a)
    seen = set(); L = []
    for s0 in nb:
        if s0 in seen: continue
        P = [s0]; seen.add(s0); cur = s0
        while True:
            nx = [q for q in nb[cur] if q not in seen]
            if not nx: break
            cur = nx[0]; seen.add(cur); P.append(cur)
        if len(P) > 8: L.append([Vector(q) for q in P])
    b.free(); return L
def rope(P, r, m, step=.16):
    """a soft rolled edge along a closed line"""
    Q = []; 
    for p in P:
        if not Q or (p - Q[-1]).length > step: Q.append(p)
    for _ in range(6): n = len(Q); Q = [Q[i] * .5 + (Q[i - 1] + Q[(i + 1) % n]) * .25 for i in range(n)]
    return join([tube([tuple(q) for q in Q], r, m, 5, cyc=True)], 'edge')
