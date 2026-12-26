"""Clothes and armour made to measure: everything is laid over the real body"""
from lib import *
import lib, bmesh
def sharpen(h, k=.7, it=14, pred=lambda v: 1):
    """deeper muscles: push the body away from its own smoothed copy"""
    F = h.G['body']; n = len(h.V); A = np.zeros((n, 3)); E = set()
    for f in F:
        for i in range(4): a, b = f[i], f[(i + 1) % 4]; E.add((min(a, b), max(a, b)))
    E = np.array(list(E)); deg = np.bincount(E.ravel(), minlength=n).astype(float)[:, None]; W = h.V.copy()
    for _ in range(it):
        B = np.zeros_like(W); np.add.at(B, E[:, 0], W[E[:, 1]]); np.add.at(B, E[:, 1], W[E[:, 0]]); W = np.where(deg > 0, .4 * W + .6 * B / np.maximum(deg, 1), W)
    w = np.array([pred(v) for v in h.V])[:, None]; h.V = h.V + (h.V - W) * k * w; ids = list(h.body['ids']); h.body.data.vertices.foreach_set('co', h.V[ids].astype(np.float32).ravel()); h.body.data.update(); h.N = h.normals()
def tree(h, off=0, F=None): 
    V = h.V + h.N * off; return BVHTree.FromPolygons([tuple(v) for v in V], F or h.G['body'])
class Frame:
    """cylinder coordinates round an axis: t along it, angle a (0 = towards 'ref')"""
    def __init__(s, o, axis, ref): s.o = Vector(o); s.z = Vector(axis); s.len = s.z.length; s.z.normalize(); r = Vector(ref); s.x = (r - s.z * r.dot(s.z)).normalized(); s.y = s.z.cross(s.x)
    def dir(s, a): return s.x * math.cos(a) + s.y * math.sin(a)
    def at(s, t): return s.o + s.z * t
def lerpk(K, t):
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t <= b[0]: u = (t - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * u for x, y in zip(a[1:], b[1:]))
    return K[-1][1:]
def plate(bvh, fr, rows, off, th, mat, nu=22, nv=16, smooth=6, bv=.05, name='plate', far=8, bulge=0, closed=False, trim=None):
    """rows: [(t, angle from, angle to)] in degrees. A shell that follows the body, off from it, th thick. Returns the object and at(u,v) -> point, normal"""
    P = np.zeros((nv + 1, nu + 1, 3)); t0, t1 = rows[0][0], rows[-1][0]
    for j in range(nv + 1):
        t = t0 + (t1 - t0) * j / nv; a0, a1 = lerpk(rows, t)
        for i in range(nu + 1):
            a = math.radians(a0 + (a1 - a0) * i / nu); d = fr.dir(a); c = fr.at(t); hit = bvh.ray_cast(c + d * far, -d, far)[0]; P[j, i] = hit if hit else c + d * .5
    for _ in range(smooth):
        Q = P.copy()
        if closed: L = np.concatenate([P[:, -2:-1], P[:, :-1], P[:, :1], ], 1); hor = np.concatenate([(P[:, -2:-1] + P[:, 1:2]) / 2, (P[:, :-2] + P[:, 2:]) / 2, (P[:, -2:-1] + P[:, 1:2]) / 2], 1)
        else: hor = P.copy(); hor[:, 1:-1] = (P[:, :-2] + P[:, 2:]) / 2
        ver = P.copy(); ver[1:-1] = (P[:-2] + P[2:]) / 2; P = .3 * P + .35 * hor + .35 * ver
    du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); C = np.array([[fr.at(t0 + (t1 - t0) * j / nv)] * (nu + 1) for j in range(nv + 1)]); sg = np.sign(((P - C) * N).sum(2)).mean(); N *= 1 if sg >= 0 else -1
    if bulge: u = np.linspace(-1, 1, nu + 1)[None, :, None]; v = np.linspace(-1, 1, nv + 1)[:, None, None]; P = P + N * bulge * (1 - u ** 2) * (1 - v ** 2)
    P = P + N * off; W = nu + 1; V = P.reshape(-1, 3); T = (P + N * th).reshape(-1, 3); k = len(V); F = []
    for j in range(nv):
        for i in range(nu): a = j * W + i; q = (a, a + 1, a + W + 1, a + W); F.append(tuple(x + k for x in q)); F.append(tuple(reversed(q)))
    for j in range(nv):
        if not closed: F.append((j * W, (j + 1) * W, (j + 1) * W + k, j * W + k)); F.append((j * W + nu, j * W + nu + k, (j + 1) * W + nu + k, (j + 1) * W + nu))
    for i in range(nu): F.append((i, i + k, i + 1 + k, i + 1)); F.append((nv * W + i, nv * W + i + 1, nv * W + i + 1 + k, nv * W + i + k))
    o = mesh(name, np.concatenate([V, T]), F, mat); fixn(o)
    if bv: bevel(o, bv, 2, .7)
    def at(u, v, o=0):
        x, y = u * nu, v * nv; i, j = min(nu - 1, int(x)), min(nv - 1, int(y)); fx, fy = x - i, y - j; g = lambda A: (A[j, i] * (1 - fx) + A[j, i + 1] * fx) * (1 - fy) + (A[j + 1, i] * (1 - fx) + A[j + 1, i + 1] * fx) * fy; n = Vector(g(N)).normalized(); return Vector(g(P)) + n * (th + o), n
    return o, at
def orient(o, p, n, up=(0, 0, 1), spin=0):
    """put an object on a surface: its own +Z looks out along n, +Y towards up"""
    z = Vector(n).normalized(); u = Vector(up); y = (u - z * u.dot(z)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(spin, 4, 'Z'); M.translation = p; o.matrix_world = M; return o
def rivet(p, n, r, mat): return orient(lathe([(0, r), (r * .45, r * .95), (r * .75, r * .55), (r * .8, .001)], mat, 'Z', 12, bv=0), p, n)
def bolt(p, n, r, mat):
    o = lathe([(0, r * 1.5), (r * .3, r * 1.5), (r * .3, r), (r * 1., r * .95), (r * 1., .001)], mat, 'Z', 6, bv=r * .12); return orient(o, p, n, spin=.4)
def rivets(at, L, r, mat): return [rivet(*at(u, v), r, mat) for u, v in L]
def strap(bvh, P, w, mat, th=.09, off=.05, cyc=False, n=60, far=7):
    """a band over the body through guide points [(centre, direction)]: rays come in from outside"""
    m = len(P); Q = []; 
    for k in range(n + (0 if cyc else 1)):
        t = k / n * (m if cyc else m - 1); i = int(t) if (cyc or t < m - 1) else m - 2; f = t - i; q = [P[(i + a) % m] if cyc else P[max(0, min(m - 1, i + a))] for a in (-1, 0, 1, 2)]
        cr = lambda a, b, c, d: .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
        c = cr(*[Vector(x[0]) for x in q]); d = cr(*[Vector(x[1]) for x in q]).normalized(); h = bvh.ray_cast(c + d * far, -d, far)[0] or c + d; Q.append((h, d))
    pts = [q[0] for q in Q]; L = len(pts)
    for _ in range(4): pts = [pts[k] if not cyc and k in (0, L - 1) else pts[k] * .5 + (pts[(k - 1) % L] + pts[(k + 1) % L]) * .25 for k in range(L)]
    V = []; F = []
    for k in range(L):
        a = pts[(k + 1) % L] if cyc or k < L - 1 else pts[k]; b = pts[k - 1] if cyc or k > 0 else pts[k]; tn = (a - b).normalized(); s = tn.cross(Q[k][1]).normalized(); nn = s.cross(tn).normalized(); c = pts[k] + nn * off
        V += [c - s * w / 2, c + s * w / 2, c + s * w / 2 + nn * th, c - s * w / 2 + nn * th]
    for k in range(L if cyc else L - 1):
        for i in range(4): F.append((k * 4 + i, k * 4 + (i + 1) % 4, ((k + 1) % L) * 4 + (i + 1) % 4, ((k + 1) % L) * 4 + i))
    if not cyc: F += [(0, 1, 2, 3), (L * 4 - 4, L * 4 - 3, L * 4 - 2, L * 4 - 1)]
    o = mesh('strap', V, F, mat); fixn(o); bevel(o, .025, 2, .7); return o, lambda t: (pts[int(t * (L - 1))] + Q[int(t * (L - 1))][1] * (off + th), Q[int(t * (L - 1))][1])
def shell(h, pred, off, mat, name='cloth', sub=1, th=.06, smooth=0):
    """a layer of clothing cut out of the skin. off may be a number or a function of the point"""
    V = h.V; F = [f for f in h.G['body'] if all(pred(V[i]) for i in f)]; O = np.array([off(v) if callable(off) else off for v in V])[:, None]; o = h.sub(name, F, V + h.N * O, mat, rig=False)
    if smooth: mod(o, 'SMOOTH', factor=.5, iterations=smooth)
    if sub: mod(o, 'SUBSURF', levels=sub, render_levels=sub)
    if th: mod(o, 'SOLIDIFY', thickness=th, offset=1)
    return o
def pouch(w, hgt, d, mat, strapm, metalm):
    L = [box(w, hgt, d, mat, (0, 0, d / 2), bv=.12, seg=3, taper=.94), box(w * 1.04, hgt * .42, .12, mat, (0, hgt * .32, d + .03), bv=.05), box(w * .22, hgt * .6, .07, strapm, (0, .02, d + .11), bv=.02), box(w * .3, .16, .08, metalm, (0, -hgt * .12, d + .15), bv=.03)]; return join(L, 'pouch')
