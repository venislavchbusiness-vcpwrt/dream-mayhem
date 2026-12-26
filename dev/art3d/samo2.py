import sys; A_ = sys.argv[1:] or ['test']; sys.argv = ['x']
from rbox import *
g1 = lambda x, s: np.exp(-(x / s) ** 2)
def shape(V, hd):
    """petite hourglass: smaller waist, rounder hips and bust, slimmer arms; smooth everywhere so nothing breaks"""
    pz = hd['Pelvis'][2]; sp = hd['Spine2'][2]; X, Y, Z_ = V[:, 0], V[:, 1], V[:, 2]; ax = abs(X); torso = 1 / (1 + np.exp((ax - 2.35) / .10))
    wz = pz + 1.75; w = .20 * g1(Z_ - wz, .95) * torso; cy = np.interp(Z_, [pz, wz, sp], [hd['Pelvis'][1], hd['Spine1'][1], hd['Spine2'][1]]) - .1
    hz = pz - .75; hp = .045 * g1(Z_ - hz, 1.0) * (ax < 2.8); V[:, 0] = X * (1 - w + hp); V[:, 1] = cy + (Y - cy) * (1 - w * .8)
    rear = np.clip((Y - hd['Pelvis'][1] + .1) / .9, 0, 1) ** 1.3; ck = np.exp(-(((ax - .80) / .85) ** 2 + ((Z_ - (pz - .30)) / .70) ** 2)); V[:, 1] += .40 * ck * rear; V[:, 2] += .16 * ck * rear
    bz = sp + .25; b = np.exp(-(((ax - .76) / .66) ** 2 + (np.where(Z_ > bz, (Z_ - bz) / .82, (Z_ - bz) / .62)) ** 2)) * np.clip((cy - .25 - Y) / .6, 0, 1); V[:, 1] -= .74 * b; V[:, 2] += .12 * b; V[:, 0] += np.sign(X) * .10 * b * np.clip((ax - .5) / .6, -1, 1)
    # a touch of the comic proportions the others have: slightly bigger eyes, nothing else moves
    for k in ('LEye', 'REye'): c = hd[k] + np.array((0, -.12, 0)); d = V - c; q = np.exp(-((d[:, 0] / .30) ** 2 + (d[:, 2] / .24) ** 2)) * (Y < hd['Head'][1]) * (abs(d[:, 1]) < .6); V[:, 0] += d[:, 0] * .22 * q; V[:, 2] += d[:, 2] * .27 * q
    # comic proportions like the others: a bigger head and bigger hands
    hj = hd['Head'] + np.array((0, 0, -.10)); q = 1 / (1 + np.exp(-(V[:, 2] - hj[2]) / .10)) * (ax < 1.7); V[:] = V + (V - hj) * (.13 * q)[:, None]
    for k in hd:
        if hd[k][2] > hj[2] + .02 and abs(hd[k][0]) < 1.6: hd[k] = hd[k] + (hd[k] - hj) * .13
    for a in 'RL':
        w0 = hd[f'{a} Hand'].copy(); d = w0 - hd[f'{a} Forearm']; d /= np.linalg.norm(d); t = (V - w0) @ d; q = np.clip((t + .18) / .36, 0, 1) * (X * w0[0] > 0) * (np.linalg.norm(V - w0, axis=1) < 3); V[:] = V + (V - w0) * (.17 * q)[:, None]
        for k in hd:
            if k.startswith(f'{a} Finger'): hd[k] = w0 + (hd[k] - w0) * 1.17
    return V, hd
def long_hair(h, dark, light, n=3000):
    """long straight hair with a middle part, falling behind the shoulders"""
    E, s = h.E, h.s * 1.0; q = h.J['head____head']; hf = [p[0] for p in h.P if p[2] in ('head', 'scalp')]; hv = h.V[np.unique([i for f in hf for i in f])]; top = hv[:, 2].max(); u = top - E.z; R_ = u
    bod = [p[0] for p in h.P if p[2] != 'opacity' and h.V[p[0][0]][2] > E.z - 9 * u]; B = BVHTree.FromPolygons([tuple(v) for v in h.V], bod); rnd = random.Random(5); back_ = hv[:, 1].max(); P = []
    def root(p):
        x, y, z = p.x / u, (p.y - E.y) / u, (p.z - E.z) / u
        if y < .55 and z < .29 - .14 * abs(x): return 0
        if y < 1.15 and z < .02 + .44 * max(0, 1.05 - y): return 0
        return 1 if z > -.55 else 0
    for p, nn in scatter(h.V, hf, n, root, rnd):
        x, y, z = p.x / u, (p.y - E.y) / u, (p.z - E.z) / u; sg = 1 if x > 0 else -1; f = max(0, min(1, (1.0 - y) / 1.1)); L = u * rnd.uniform(4.3, 5.9) - (top - p.z) * .55; jx = rnd.gauss(0, .06); ph = 1.2 * math.sin(x * 2.1 + y * 1.3) + rnd.gauss(0, .55)
        gd = drape(p, nn * .25, L, 46, lambda q, t, sg=sg, f=f, jx=jx: Vector((sg * (.80 * f * max(0, 1 - 6 * t) + .10 * max(0, 1 - 2 * t)) + jx + .24 * t * math.sin(t * 8 + ph), (.62 * f + .25) * max(.05, 1 - 2.6 * t) + .30 * (.12 < t < .42) + .30 * t * t + .10 * t * math.sin(t * 7 + ph * 1.7), (.10 + .28 * f) * max(0, 1 - 12 * t) - 1.35 * min(1, t * 6.5))), B, (.045 + .11 * rnd.random() ** 1.3) * (1 - .35 * f) + .045 * max(0, 1 - abs(z - .80) / .5), rnd, .008)
        if (gd[-1] - gd[0]).length < .60 * L or gd[-1].z > E.z - 3.2 * u or max(abs(q_.x) for q_ in gd) > 1.45 * u or gd[-1].y < .55 or gd[-1].y > 3.6 or gd[-1].z < h.J['root____head'][2] + 1.75: continue
        m_ = len(gd); T_ = [(gd[min(m_ - 1, i + 1)] - gd[max(0, i - 1)]).normalized() for i in range(m_)]
        tn = rnd.uniform(1.7, 2.5); am = u * rnd.uniform(.11, .20)
        for _ in range(21):
            fly = rnd.random() < .025; dv = rnd.gauss(0, .35)
            ox, oy = rnd.gauss(0, .046) * u, rnd.gauss(0, .046) * u; Q = []; e = int(m_ * rnd.uniform(.88, 1))
            for i in range(max(8, e)): t = i / (m_ - 1); x_ = T_[i].cross(Vector((.31, .87, .13))).normalized(); y_ = T_[i].cross(x_); w = min(1, t * 7); c = .55 + .45 * math.sin(t * 5 + ox * 30); wv = am * max(0, t - .16) ** .8 * 1.25; k_ = 1 + (1.9 * t if fly else .35 * t); Q.append(gd[i] + x_ * (ox * w * k_ + wv * math.sin(6.28 * tn * t + ph + dv * t)) + y_ * (oy * w * c * k_ + wv * .8 * math.cos(6.28 * tn * t + ph + dv * t)))
            P.append(Q)
    hm = hairmat('plat', dark, light, .30); o = grow_hair('hair', P, hm, .0056, .0022); h.stick(o, 'head'); return o
def skull(h):
    """the old bob goes: what is left of it is pulled in to a clean scalp for the new hair"""
    from samotex import FP; import cv2
    C = FP.astype(np.float32).reshape(-1, 1, 2); keep = []; hair = set(); used = set()
    for vs, uv, m in h.P:
        if m != 'head': keep.append((vs, uv, m)); used.update(vs); continue
        u, v = np.mean([q[0] for q in uv]) * 2048, (1 - np.mean([q[1] for q in uv])) * 2048; P = h.V[vs]
        if cv2.pointPolygonTest(C, (float(u), float(v)), False) >= 0 or (u < 690 and v > 1260 and not (P[:, 1].mean() > 0 and abs(P[:, 0].mean()) > .55)): keep.append((vs, uv, m)); used.update(vs)
        elif P[:, 2].mean() > h.E.z - .75 and not (abs(P[:, 0].mean()) > .55 and P[:, 2].max() < h.E.z - .2 and P[:, 1].mean() < .45) and not (P[:, 1].min() < .62 and P[:, 2].min() < h.E.z + .62 - .25 * max(0, P[:, 1].mean())): keep.append((vs, uv, 'scalp')); hair.update(vs)
    c = np.array((0, .36, h.E.z + .22)); r = np.array((.80, .80, 1.16))
    for i in hair - used: d = (h.V[i] - c) / r; q = np.linalg.norm(d); h.V[i] = c + (h.V[i] - c) * min(1, 1 / max(q, 1e-6))
    h.P = keep; h.G['body'] = [p[0] for p in keep]
def skirt(h, mat, top, hem, slit, at=-60, wide=38):
    """a long tight skirt cut from the same cloth as her top, stretched over hips and legs, with a slit over the near thigh"""
    from scipy.spatial import ConvexHull; dm = {i: max(L, key=lambda q: q[1])[0] for i, L in h.vw.items()}; ids = [i for i, b in dm.items() if b.startswith(('root', 'spine04', 'spine03', 'upperleg', 'lowerleg'))]; SI = set(ids); V = np.concatenate([np.array([h.V[f[0]] * (1 - u - v) + h.V[f[k]] * u + h.V[f[k + 1]] * v for u, v in ((0, 0), (1, 0), (0, 1), (.5, 0), (0, .5), (.5, .5), (.25, 0), (.75, 0), (0, .25), (0, .75), (.25, .75), (.75, .25), (.33, .33))]) for f in h.G['body'] if all(i in SI for i in f) for k in range(1, len(f) - 1)]); ni, nj = 200, 120; Z = np.linspace(top, hem, nj); R_ = np.zeros((nj, ni)); cy = np.zeros(nj); T_ = np.zeros((nj, ni))
    for j, z in enumerate(Z):
        P = V[np.abs(V[:, 2] - z) < (.16 if z > slit else .28)][:, :2]; cy[j] = (P[:, 1].max() + P[:, 1].min()) / 2; q = P[ConvexHull(P).vertices] - (0, cy[j]); g = np.clip((slit - z) / (slit - hem), 0, 1); hf = wide * g ** .7; t = np.radians(at + hf + (360 - 2 * hf) * np.arange(ni) / (ni - 1)); T_[j] = t; D_ = np.stack([np.sin(t), -np.cos(t)], 1); best = np.full(ni, .1)
        for k in range(len(q)):
            p0, p1 = q[k], q[(k + 1) % len(q)]; e = p1 - p0; det = -D_[:, 0] * e[1] + D_[:, 1] * e[0]; ok = abs(det) > 1e-9; r = np.where(ok, (-p0[0] * e[1] + p0[1] * e[0]) / np.where(ok, det, 1), 0); u = np.where(ok, (D_[:, 0] * p0[1] - D_[:, 1] * p0[0]) / np.where(ok, det, 1), -1); hit = ok & (r > 0) & (u >= -1e-6) & (u <= 1 + 1e-6); best = np.where(hit, np.maximum(best, r), best)
        R_[j] = best
    up = int((Z > slit).sum()); bl = np.clip((up + 2 - np.arange(nj)) / 6., 0, 1)[:, None]; wr = lambda A, sg: np.concatenate([(B_ := gaussian_filter(A[:, :-1], sg, mode=('nearest', 'wrap') + ('nearest',) * (A.ndim - 2))), B_[:, :1]], 1); R_ = wr(R_, (1.6, 4)) * bl + gaussian_filter(R_, (1.6, 4), mode='nearest') * (1 - bl); cy = gaussian_filter(cy, 4); Vv = []; UV = []
    for j, z in enumerate(Z):
        t = j / (nj - 1)
        for i in range(ni):
            a = T_[j, i]; r = R_[j, i] + .035 + .03 * t + .7 * t ** 1.3 * (.05 * math.sin(a * 8 + t * 2.5) + .03 * math.sin(a * 13 - t * 4)) + .016 * math.sin(a * 2 + t * 40 + math.sin(a * 3)) * math.exp(-((t - .30) / .16) ** 2); Vv.append((math.sin(a) * r, cy[j] - math.cos(a) * r, z)); q = (2.6 * i / (ni - 1)) % 2; UV.append((.365 + .27 * (q if q < 1 else 2 - q), .965 - .20 * (lambda w: w if w < 1 else 2 - w)((t * 2.4) % 2)))
    F = [(j * ni + i, j * ni + i + 1, (j + 1) * ni + i + 1, (j + 1) * ni + i) for j in range(nj - 1) for i in range(ni - 1)]; o = mesh('skirt', Vv, F, mat); uvl = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: uvl.data[l.index].uv = UV[l.vertex_index]
    fixn(o); h.weightlike(o); n = len(o.vertex_groups); W = np.zeros((nj * ni, n), np.float32)
    for v in o.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W = W.reshape(nj, ni, n); W = (wr(W, (3, 12, 0)) * bl[..., None] + gaussian_filter(W, (3, 12, 0), mode='nearest') * (1 - bl[..., None])).reshape(-1, n); W /= W.sum(1, keepdims=True) + 1e-9
    for g in o.vertex_groups:
        for k in np.nonzero(W[:, g.index] > .004)[0]: g.add([int(k)], float(W[k, g.index]), 'REPLACE')
    mod(o, 'WELD', merge_threshold=.004); mod(o, 'SMOOTH', factor=.5, iterations=3); mod(o, 'SOLIDIFY', thickness=.035, offset=1); return R_, cy, Z
def ring(h, sd, t, w, m, th=.04, j0='upperarm01.', j1='lowerarm01.', bone='upperarm01.'):
    a, b = (Vector(h.J[k + sd + '____head']) for k in (j0, j1)); ax = (b - a).normalized(); c = a.lerp(b, t); ids = [i for i, L in h.vw.items() if sum(q[1] for q in L if q[0] in (j0 + sd, bone + sd)) > .6]; P = [Vector(h.V[i]) - c for i in ids]; D = h.dense; D = [Vector(q) - c for q in D[(np.linalg.norm(D - np.array(c), axis=1) < 1.6 + w)]]; near = [(p.dot(ax), p - ax * p.dot(ax)) for p in D if abs(p.dot(ax)) < w + .1 and (p - ax * p.dot(ax)).length < 1.35]; ce = sum((q for _, q in near), Vector()) / len(near); rad = lambda s0, s1: float(np.percentile([(q - ce).length for z, q in near if s0 - .1 <= z <= s1 + .1] or [.5], 93)); r0, r1 = rad(-w, -w * .3), rad(w * .3, w); r = max(r0, r1)
    h.rigid(orient(lathe([(-w, r0 - .02), (-w * .92, r0 + th), (0, (r0 + r1) / 2 + th * 1.1), (w * .92, r1 + th), (w, r1 - .02)], m, 'Z', 44, cap=False), c + ce, ax), bone + sd); return c + ce, ax, r
def build(team=0):
    h = Real(shape=shape, face={'MouthSmileLeft': .42, 'MouthSmileRight': .42, 'BrowInnerUp': .18, 'EyeSquintLeft': .12, 'EyeSquintRight': .12}); skull(h); E = h.E; h.dense = np.concatenate([np.array([h.V[f[0]] * (1 - u - v) + h.V[f[k]] * u + h.V[f[k + 1]] * v for u, v in ((0, 0), (1, 0), (0, 1), (.5, 0), (0, .5), (.5, .5), (.33, .33))]) for f in h.G['body'] for k in range(1, len(f) - 1)]); M = teamlook(palette(team), team); pz = h.J['root____head'][2]
    bm = tex('body', sat=.64, val=1.17, nrm=.85, grime=True); hm = tex('head', sat=.64, val=1.20, nrm=.40); h.part('body', lambda P, n: n == 'body' and (P[:, 2].mean() > pz + 1.38 or abs(P[:, 0].mean()) > 2.3), bm, 2); h.part('pantsbody', lambda P, n: n == 'body' and not (P[:, 2].mean() > pz + 1.38 or abs(P[:, 0].mean()) > 2.3), bm, 2); h.part('head', lambda P, n: n == 'head', hm, 2); h.part('scalp', lambda P, n: n == 'scalp', hm, 1)
    h.part('lash', lambda P, n: n == 'opacity' and abs(P[:, 2].mean() - E.z) < .35 and P[:, 1].mean() < E.y + .25, tex('opacity', normal=False, alpha=True), 1)
    R_, cy, Z = skirt(h, bm, pz + 1.70, 3.15, pz - 1.55); rj, rc, rz = R_[2], cy[2], Z[2]; tt = np.linspace(0, 2 * math.pi, 240, endpoint=False); at = math.radians(-60); rr = np.interp((tt - at) % (2 * math.pi), np.linspace(0, 2 * math.pi, len(rj)), rj)
    for ph in (0, math.pi): P = [(math.sin(a) * (r + .045 + .045 * math.cos(a * 17 + ph)), rc - math.cos(a) * (r + .045 + .045 * math.cos(a * 17 + ph)), rz + .045 * math.sin(a * 17 + ph)) for a, r in zip(tt, rr)]; h.rigid(join([tube(P, .058, cloth('ropew', (.80, .79, .76), 60, var=.06, dirt=(.35, .33, .30)), 4, cyc=True)], 'rope'), 'spine04')
    for sd in 'RL': ring(h, sd, .52, .24, M['band'], .035)
    # worn leather: forearm guards, and a strap with rounds on the thigh the slit shows
    lt = leather('lt', (.125, .066, .034)); dk = leather('dk', (.045, .026, .016))
    for sd in 'RL':
        for t, w, m, o in ((.68, .36, lt, .012), (.58, .035, dk, .030), (.78, .035, dk, .030)): ring(h, sd, t, w, m, o, 'lowerarm01.', 'wrist.', 'lowerarm02.')
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split('.')[0] in ('body', 'pantsbody', 'skirt'):
            g = [max(0, .52 * (1 - v.co.z / 2.6), .50 * (1 - abs(v.co.z - 3.1) / 1.5) if o.name.startswith('skirt') else 0, .10 if v.co.z < pz + 3 else 0) for v in o.data.vertices]; o.data.attributes.new('grime', 'FLOAT', 'POINT').data.foreach_set('value', g)
    long_hair(h, (.98, .84, .58), (1.0, .98, .88)); W = sniper2(M, M['cyan']); W.update(kind='shoulder', scale=.80, drop=0, tw=1.05, bob=-.42, stance=.98, cheek=.62, idx=(8, 34, 28), fore=(1.98, 0, -.42), elbow=(-.8, .55, -.55)); h.after = lambda q: None; return h, W, M
if __name__ == '__main__':
    reset(); h, W, M = build(); pose(h, W); print(h.rep); studio((-1, -2, 10), 1.12, az=-72); camera((-1, -1.8, 9.9), -76, 3, 24.5, 1200, 1200); shoot(os.path.dirname(os.path.abspath(__file__)) + '/out/samodiva_one.png', 14); H = h.pb('head').head; camera((H.x, H.y - .3, H.z - 1.3), -66, 3, 8.6, 820, 820); shoot(os.path.dirname(os.path.abspath(__file__)) + '/r2.png', 14)
