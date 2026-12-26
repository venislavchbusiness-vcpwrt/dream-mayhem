from borsuk_gear import *
from gun_mini import minigun
Z = Vector((0, 0, 1))
def hand(h, sd, fwd, knuck, wrist):
    """hand frame: fwd from wrist to knuckles, knuck from little finger to index"""
    upd(); g = lambda b: h.pb(b + '.' + sd).head; f = (g('finger3-1') - g('wrist')).normalized(); k = g('finger2-1') - g('finger5-1'); k = (k - f * k.dot(f)).normalized(); A = Matrix((f, k, f.cross(k))).transposed(); F = Vector(fwd).normalized(); K = Vector(knuck); K = (K - F * K.dot(F)).normalized(); Bm = Matrix((F, K, F.cross(K))).transposed(); p = h.pb('wrist.' + sd); Mx = p.matrix.copy(); w = Mx.translation.copy(); Rr = (Bm @ A.inverted()).to_4x4(); N = Matrix.Translation(w) @ Rr @ Matrix.Translation(-w) @ Mx; p.matrix = N; upd()
def fist(h, sd, knuck, a=(62, 80, 50), idx=1.):
    s = 1 if sd == 'R' else -1; K = Vector(knuck).normalized()
    for f in (2, 3, 4, 5):
        for j in (1, 2, 3): h.turn(f'finger{f}-{j}.{sd}', K, s * math.radians(a[j - 1]) * (idx if f == 2 else 1))
def grip(h, sd, c, fwd, knuck, palm=.42, back=1.0, pole=(0, 0, -1), **k):
    """put the hand round a bar at c"""
    s = 1 if sd == 'R' else -1; F = Vector(fwd).normalized(); K = Vector(knuck).normalized(); pn = K.cross(F) * s; w = Vector(c) - F * back - pn * palm
    for _ in range(2): h.limb('upperarm01.' + sd, 'lowerarm01.' + sd, 'wrist.' + sd, w, pole); hand(h, sd, F, K, w)
    fist(h, sd, K, **k); h.aim('finger1-1.' + sd, F * .55 + K * .55 + pn * .45); h.aim('finger1-2.' + sd, F * .45 + K * .15 + pn * .9); h.aim('finger1-3.' + sd, F * .1 + pn - K * .1)
def gunat(o, pos, pitch=0, yaw=0):
    M_ = Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'Y')
    for q in o: q.matrix_world = M_
    return lambda x, y, z: M_ @ Vector((x, y, z)), M_
def hide(h):
    """skin that no one sees under boots and trousers goes away"""
    import bmesh; b = bmesh.new(); b.from_mesh(h.body.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < getattr(h, 'bare', 9.6) and abs(v.co.x) < 3.6], context='VERTS'); b.to_mesh(h.body.data); b.free()
def build(team=0):
    reset(); h = Human(T, skin()); sharpen(h, .85, 10, lambda v: 0 if v[2] > 16.9 or v[2] < 1.2 or abs(v[0]) > 5.9 else 1); head(h); hide(h); mod(h.body, 'SUBSURF', levels=1, render_levels=2); M = palette(team); dress(h, M); return h, M
RUNF = lambda u: ((20 - 42 * u / .34, 0, -.25 * (1 - u / .06) if u < .06 else .75 * max(0, (u / .34 - .6) / .4)) if u < .34 else (lambda q: (-22 + 42 * q * q * (3 - 2 * q), math.sin(math.pi * q ** .72) * 15, 1.05 + (-.30 - 1.05) * q ** .8))((u - .34) / .66))
def fleece(h):
    """grow the sheepskin on the jacket as it is posed right now"""
    for o in getattr(h, 'wool', []): c = o.data; bpy.data.objects.remove(o); bpy.data.hair_curves.remove(c)
    h.wool = []; upd(); dg = bpy.context.evaluated_depsgraph_get()
    for i, (_, o, mt) in enumerate(getattr(h, 'fleece', [])):
        m = o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); n = len(m.vertices); co = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); a, b, c = co[t[:, 0]], co[t[:, 1]], co[t[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1); N /= np.maximum(A, 1e-9)[:, None]
        rs = np.random.RandomState(3 + i); k = int(A.sum() / 2 * 420); q = rs.choice(len(t), k, p=A / A.sum()); u = rs.rand(k, 2); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = a[q] + (b[q] - a[q]) * u[:, :1] + (c[q] - a[q]) * u[:, 1:]; N = N[q]; T1 = np.cross(N, rs.randn(k, 3)); T1 /= np.maximum(np.linalg.norm(T1, axis=1, keepdims=True), 1e-9); T2 = np.cross(N, T1); L = (.13 + .10 * rs.rand(k))[:, None]
        S_ = np.stack([P + N * L * h_ + (T1 * math.cos(w) + T2 * math.sin(w)) * L * r_ for h_, w, r_ in ((-.1, 0, 0), (.35, .3, .22), (.75, 1.5, .34), (1., 2.9, .30), (.95, 4.2, .20))], 1); h.wool.append(grow_hair('wool', S_, mt, .022, .012))
def stand(h, M, g=None, ph=None, pitch=.03, spin=0, air=None, rc=0):
    """gun along -Y, the camera on his right. ph: where in the running step (0..1). air: 1 going up, -1 coming down"""
    for p in h.rig.pose.bones: p.matrix_basis = Matrix()
    upd(); X_ = Vector((1, 0, 0)); run = ph is not None; bob = -.95 + .40 * math.cos(ph * 4 * math.pi - 2.14) if run else -.75; sw = math.sin(ph * 2 * math.pi) if run else 0
    h.move('root', (0, 0, bob)); h.turn('root', Z, -.50 + .16 * sw); h.turn('root', X_, .10 if run else 0); h.turn('spine04', Z, -.22 - .14 * sw); h.turn('spine03', Z, -.18 - .08 * sw); h.turn('spine04', X_, .10); h.turn('spine02', X_, .05 + pitch * -.25)
    h.turn('neck01', Z, .30 + .04 * sw); h.turn('neck03', Z, .32); h.turn('head', X_, .02 - .3 * pitch - (.12 if run else 0))
    if run: L = [(sd, RUNF((ph + q) % 1)) for sd, q in (('L', 0), ('R', .5))]; feet = [(sd, (-1.25 if sd == 'R' else 1.0, -x * .235 + .1, .90 + y * .235), r) for sd, (x, y, r) in L]
    elif air: feet = [('R', (-1.4, -2.0, 2.9), -.1), ('L', (1.1, 2.6, 1.5), .9)] if air > 0 else [('R', (-1.5, 1.6, 1.7), .55), ('L', (1.1, -2.2, 1.3), -.1)]
    else: feet = [('R', (-1.75, 2.1, .84), 0), ('L', (1.25, -2.6, .84), 0)]
    for sd, foot, r in feet:
        pole = Vector((-.35 if sd == 'R' else -.1, -1, 0)); h.limb('upperleg01.' + sd, 'lowerleg01.' + sd, 'foot.' + sd, foot, pole); e = -.40 - r; h.aim('foot.' + sd, (-.45 * math.cos(e) if sd == 'R' else -.2 * math.cos(e), -math.cos(e), math.sin(e)))
    g = g or minigun(M); at, m = gunat(g, (-2.35, -3.1 + rc, 11.55 + (bob + .75) * .7), pitch, -.02); g[1].matrix_world = m @ Matrix.Rotation(spin, 4, 'X'); f = m.to_3x3() @ X_; up_ = m.to_3x3() @ Z
    grip(h, 'R', at(-2.75, 0, -1.70), f, up_, pole=(-.8, .9, .1), palm=.40, back=.85, idx=.8); grip(h, 'L', at(.05, 0, 1.95), (-.9, -.15, -.5), f, pole=(.9, -.3, -.8), palm=.35, back=.75)
    fleece(h)
    return g
if __name__ == '__main__':
    t0 = time.time(); h, M = build(0); stand(h, M); print('ready', round(time.time() - t0, 1)); studio((-1, -2, 10), 1., az=-78); k = sys.argv[1] if len(sys.argv) > 1 else 'a'
    if 'a' in k: camera((-1, -2.3, 9.3), -78, 3, 23, 1000, 860); shoot(os.path.dirname(os.path.abspath(__file__)) + '/out/p1.png', 24)
    if 'z' in k: camera((-1, -1.8, 15.2), -66, 5, 8.4, 900, 760); shoot(os.path.dirname(os.path.abspath(__file__)) + '/out/p2.png', 20)
