from people import *
from arms import *
from pose import hand, fist, gunat, hide, RUNF
def grip(h, sd, c, F, K, palm, back, pole, a=(62, 80, 50), idx=1.):
    s = 1 if sd == 'R' else -1; F = Vector(F).normalized(); K = Vector(K); K = (K - F * K.dot(F)).normalized(); pn = K.cross(F) * s; hs = h.hs; w = Vector(c) - F * back * hs - pn * palm * hs; h.limb('upperarm01.' + sd, 'lowerarm01.' + sd, 'wrist.' + sd, w, pole); hand(h, sd, F, K, w); l1, wr = h.pb('lowerarm01.' + sd), h.pb('wrist.' + sd); d = (wr.head - l1.head).normalized(); B = h.rig.data.bones; R1 = l1.matrix.to_quaternion() @ B['lowerarm01.' + sd].matrix_local.to_quaternion().inverted(); Rw = wr.matrix.to_quaternion() @ B['wrist.' + sd].matrix_local.to_quaternion().inverted(); Q = Rw @ R1.inverted(); tw = 2 * math.atan2(Vector((Q.x, Q.y, Q.z)).dot(d), Q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi; h.turn('lowerarm02.' + sd, d, tw * .6); hand(h, sd, F, K, w); h.twist = getattr(h, 'twist', {}); h.twist[sd] = round(math.degrees(tw)); fist(h, sd, K, a, idx=idx)
    h.aim('finger1-1.' + sd, F * .55 + K * .55 + pn * .45); h.aim('finger1-2.' + sd, F * .45 + K * .15 + pn * .9); h.aim('finger1-3.' + sd, F * .1 + pn - K * .1)
def extras(h):
    """what depends on the pose: sheepskin, shaggy coats, bow string, hoses"""
    for o in getattr(h, 'live', []):
        d = o.data; t = o.type; bpy.data.objects.remove(o)
        if d.users == 0: (bpy.data.curves if t == 'CURVE' else bpy.data.hair_curves if t == 'CURVES' else bpy.data.meshes).remove(d)
    h.live = []; upd(); dg = bpy.context.evaluated_depsgraph_get()
    for i, (kind, o, mt, L0, dens) in enumerate(h.fleece):
        m = o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); n = len(m.vertices); co = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); a, b, c = co[t[:, 0]], co[t[:, 1]], co[t[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1); N /= np.maximum(A, 1e-9)[:, None]; rs = np.random.RandomState(3 + i); k = int(A.sum() / 2 * dens); q = rs.choice(len(t), k, p=A / A.sum()); u = rs.rand(k, 2); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = a[q] + (b[q] - a[q]) * u[:, :1] + (c[q] - a[q]) * u[:, 1:]; N = N[q]
        T1 = np.cross(N, rs.randn(k, 3)); T1 /= np.maximum(np.linalg.norm(T1, axis=1, keepdims=True), 1e-9); T2 = np.cross(N, T1); L = (L0 * (.6 + .6 * rs.rand(k)))[:, None]
        if kind == 'curl': S_ = np.stack([P + N * L * a_ + (T1 * math.cos(w) + T2 * math.sin(w)) * L * r_ for a_, w, r_ in ((-.1, 0, 0), (.35, .3, .22), (.75, 1.5, .34), (1., 2.9, .30), (.95, 4.2, .20))], 1); h.live.append(grow_hair('wool', S_, mt, .0088, .0045))
        else:
            G = np.array([0, 0, -1.]); G = G - N * np.maximum(0, -(N @ G))[:, None] * -1 if 0 else np.tile(G, (k, 1)); cl = np.sin(P * 3.1 + 1.7 * np.sin(P[:, [1, 2, 0]] * 2.3)) * .22 + rs.randn(k, 3) * .07; tan = G - N * (G * N).sum(1, keepdims=True); S_ = np.stack([P + L * (N * (.40 * math.sin(min(1, x * 1.1) * 1.9)) + (tan * .85 + G * .25) * x ** 1.25 + cl * x) for x in (-.03, .2, .42, .64, .84, 1.)], 1); h.live.append(grow_hair('shag', S_, mt, .021, .004))
    f = getattr(h, 'after', None)
    if f: f(h)
def tap(h, L): h.live += L
def pose(h, W, ph=None, air=None, pitch=0., spin=0., draw=1., rc=0.):
    """kind: hip, shoulder or bow. The gun looks along -Y, the camera stands on his right"""
    for p in h.rig.pose.bones: p.matrix_basis = Matrix()
    upd(); K = W['kind']; run = ph is not None; k = h.J['root____head'][2] / 10.54; bob = (-.95 + .40 * math.cos(ph * 4 * math.pi - 2.14) if run else -.62) * k; sw = math.sin(ph * 2 * math.pi) if run else 0; tw = dict(hip=.86, shoulder=.72, bow=1.40)[K]; cp, sp_ = math.cos(pitch), math.sin(pitch); f = Vector((0, -cp, sp_)); up_ = Vector((0, sp_, cp))
    h.move('root', (0, 0, bob)); h.turn('root', Z, -tw * .5 + .14 * sw); h.turn('root', X_, .12 if run else .02); h.turn('spine04', Z, -tw * .25 - .12 * sw); h.turn('spine03', Z, -tw * .25 - .06 * sw); h.turn('spine04', X_, .08 - pitch * .25); h.turn('spine02', X_, .05 - pitch * .25)
    h.turn('neck01', Z, tw * .42 + .04 * sw); h.turn('neck03', Z, tw * .42); h.turn('head', X_, .0 - .35 * pitch - (.12 if run else 0))
    if K == 'shoulder': h.turn('neck01', X_, .34); h.turn('head', X_, -.26); h.turn('neck02', Vector((0, 1, 0)), -.10); h.turn('head', Vector((0, 1, 0)), -.12); h.move('clavicle.R', (0, 0, 0)); h.turn('clavicle.R', Vector((0, 1, 0)), .10)
    if K == 'bow': h.turn('neck01', X_, .06)
    hm = h.pb('head').matrix @ h.rig.data.bones['head'].matrix_local.inverted(); eye_ = hm @ Vector((-.5 * h.s, h.E.y, h.E.z)); mouth = hm @ Vector((-.45 * h.s, h.E.y - .1 * h.s, h.E.z - 2.0 * h.s))
    ax = abs(h.J['upperleg01.R____head'][0]) / 1.18 if 'upperleg01.R____head' in h.J else 1; fz = h.rig.data.bones['foot.R'].head_local.z
    if run: feet = [(sd, (-1.05 if sd == 'R' else .85, -x * .235 * k + .1, fz + .06 + y * .235 * k), r) for sd, (x, y, r) in [(sd, RUNF((ph + q) % 1)) for sd, q in (('L', 0), ('R', .5))]]
    elif air: feet = [('R', (-1.2, -2.0 * k, 2.9 * k), -.1), ('L', (1., 2.6 * k, 1.5 * k), .9)] if air > 0 else [('R', (-1.3, 1.6 * k, 1.7 * k), .55), ('L', (1., -2.2 * k, 1.3 * k), -.1)]
    else: feet = [('R', (-1.55, 2.0 * k, fz), 0), ('L', (1.1, -2.3 * k, fz), 0)]
    e0 = math.atan2((h.rig.data.bones['foot.R'].tail_local - h.rig.data.bones['foot.R'].head_local).z, 1) * 1.15
    for sd, foot, r in feet: h.limb('upperleg01.' + sd, 'lowerleg01.' + sd, 'foot.' + sd, foot, Vector((-.38 if sd == 'R' else -.1, -1, 0))); e = e0 - r; h.aim('foot.' + sd, (-.42 * math.cos(e) if sd == 'R' else -.18 * math.cos(e), -math.cos(e), math.sin(e)))
    sh = h.pb('upperarm01.R').head.copy(); sl = h.pb('upperarm01.L').head.copy(); P = W['parts']; q = h.k
    def place(local, world): M0 = Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'Y'); s_ = W.get('scale', 1); M_ = Matrix.Translation(Vector(world) - M0 @ (Vector(local) * s_)) @ M0 @ Matrix.Scale(s_, 4); [setattr(o, 'matrix_world', M_) for o in P]; return lambda v: M_ @ Vector(v)
    if K == 'hip':
        at = place(W['grip'], sh + f * (1.3 * q - rc) + Vector((-.22, 0, -4.0 * q)) - up_ * .0); W['at'] = at
        if len(P) > 1: P[1].matrix_world = P[1].matrix_world @ Matrix.Rotation(spin, 4, 'X')
        grip(h, 'R', at(W['grip']), f - up_ * .25, up_ + f * .25, .40, .80, (-.30, 1, -.15), idx=.75); grip(h, 'L', at(W['top']), (-.95, -.10, -.25), -f, .24, .66, (.9, -.1, -.75))
    elif K == 'shoulder':
        ws = W.get('scale', 1); bz = eye_.z - (W['sight'] - W['butt'][2]) * ws; bz = min(max(bz, sh.z - .1 * q), sh.z + .78 * q); at = place(W['butt'], Vector((sh.x + .72 * q, sh.y - .95 * q + rc, bz))); W['at'] = at; t = W.get('tilt', .5); grip(h, 'R', at(W['grip']), f - up_ * t, up_ + f * t, .34, .74, (-.34, .22, -1), idx=.5); grip(h, 'L', at(W['fore']), Vector((-.90, 0, .22)) + f * .30, f + Vector((-.12, 0, 0)), .38, .50, (.35, .05, -1), a=(52, 74, 46))
    else:
        c = Vector((mouth.x - .30, sl.y, mouth.z)) + f * (6.2 * q); at = place((0, 0, .1), c); W['at'] = at; grip(h, 'L', c, f, up_, .30, .72, (.6, .3, -.75)); nk = c + f * -1 * (abs(mouth.y - .05 - c.y) * draw + 2.2 * (1 - draw)) + up_ * .1; W['nock'] = nk; grip(h, 'R', nk, f, up_ + Vector((-.30, 0, 0)), .10, 1.02, (-.55, 1, .12), a=(18, 92, 62)); W['arrow'].matrix_world = Matrix.Translation(nk) @ P[0].matrix_world.to_3x3().normalized().to_4x4()
    extras(h)
# ---------- the six ----------
def start(TT, sk, sharp=.8):
    h = Human(TT, sk); f = h.V[:, 2].max(); z1 = h.J['neck01____head'][2]
    if any('breast/' in q for q in TT):  # clothes lie over the chest, they do not cling to it
        F = h.G['body']; n = len(h.V); E_ = np.array(list({(min(p), max(p)) for f in F for p in ((f[0], f[1]), (f[1], f[2]), (f[2], f[3]), (f[3], f[0]))})); dg = np.maximum(np.bincount(E_.ravel(), minlength=n), 1)[:, None]; zc = h.J['spine01____head'][2]; m_ = ((abs(h.V[:, 0]) < 2.2) & (h.V[:, 1] < -.35) & (abs(h.V[:, 2] - zc + .3) < 1.5))[:, None]
        for _ in range(30): B_ = np.zeros_like(h.V); np.add.at(B_, E_[:, 0], h.V[E_[:, 1]]); np.add.at(B_, E_[:, 1], h.V[E_[:, 0]]); h.V = np.where(m_, h.V * .4 + .6 * B_ / dg, h.V)
        ids = list(h.body['ids']); h.body.data.vertices.foreach_set('co', h.V[ids].astype(np.float32).ravel()); h.body.data.update()
    if sharp: sharpen(h, sharp, 10, lambda v: 0 if v[2] > z1 or (sharp < .4 and v[1] < -.3 and abs(v[0]) < 2.3 and v[2] > 12) or v[2] < 1.2 or abs(v[0]) > 5.9 else 1)
    else: h.N = h.normals()
    h.hs = float(np.linalg.norm(h.J['finger3-1.R____head'] - h.J['wrist.R____head'])) / 1.27; h.k = float(np.linalg.norm(h.J['lowerarm01.R____head'] - h.J['upperarm01.R____head']) + np.linalg.norm(h.J['wrist.R____head'] - h.J['lowerarm01.R____head'])) / 6.14; return h
def finish(h):
    hide(h); mod(h.body, 'SUBSURF', levels=1, render_levels=2); stamp_rest()
def teamlook(M, team):
    M['wood2'] = cloth('wood2', (.55, .38, .20), 10); M['cyan'] = glow('cyan', (.10, .80, .95), 2.6); M['gold'] = metal('gold', (.85, .58, .18), wear=(1, .85, .5), rough=.22, metalness=1, scratch=.3); return M
def borsuk(team):
    h = start(T, skinm((.68, .43, .325), (.82, .56, .44)), .85); face(h, dict(style='quiff', mous=.10, stub=.45, scalp=.75)); M = teamlook(palette(team), team); s = Tailor(h, M); wool = cloth('wool', (.66, .55, .38), 12, var=.15, sheen=.6); hide_ = leather('hide', (.30, .155, .07)); yel = cloth('yel', (.66, .36, .03), 50); den = cloth('den', (.075, .105, .17), 60, var=.35); fm = hairmat('fleece', (.62, .52, .36), (.88, .78, .60), .8)
    s.tank(M['tank']); j = s.jacket(wool, 2.75, .20, .55, .8, puff=.10); c = s.collar(wool, 15.7, 16.75, 150, .40, .26); h.fleece += [('curl', j, fm, .105, 900), ('curl', c, fm, .15, 1100)]; s.sash(yel, .44, rounds=M['brass']); s.belt(hide_, hide_, [(-84, 1.0, 1.15, hide_)], .42); s.pants(den)
    s.pauldron('R', [(-1.05, .62, 112, .50, .17, M['team'])], M['steel'], M['white'])
    for sd in 'RL': s.shaft(sd, hide_, (.18, .42), .62, wool, None); s.knee(sd, M['black'], M['steel']); boot(h, sd, {**M, 'black': hide_}); s.bracer(sd, M['leather'], None, span=(.55, .98)); s.glove(sd, hide_, False)
    g = minigun(M); finish(h); return h, dict(kind='hip', parts=list(g), grip=(-2.75, 0, -1.72), top=(.05, 0, 1.95), muzzle=8.3)
def yastreb(team):
    TT = slim(MAN(.75, .15), .55); [TT.pop(q, 0) for q in ('nose/nose-hump-incr', 'nose/nose-scale-depth-incr', 'head/head-square', 'nose/nose-width2-incr')]; TT.update({'head/head-oval': .8, 'nose/nose-curve-convex': .7, 'nose/nose-point-down': .9, 'nose/nose-scale-horiz-decr': .3, 'chin/chin-width-incr': .35, 'expression/units/caucasian/eye-@-slit': .45, 'cheek/*-cheek-volume-decr': 1.0, 'head/head-age-incr': .55}); h = start(TT, skinm((.56, .32, .215), (.70, .43, .30)), .9); face(h, dict(style='buzz', stub=.55, scalp=.8, hair=((.05, .028, .016), (.13, .075, .045)), brow=((.02, .012, .008), (.06, .035, .02)), iris=(.30, .20, .08))); M = teamlook(palette(team), team); s = Tailor(h, M); slate = cloth('slate', (.085, .105, .13), 40, var=.3); oliv = cloth('olivep', (.20, .175, .10), 45, var=.3); s.tank(slate); s.jacket(slate, 5.0, .13, 0, .7, bottom=10.3, puff=0); s.collar(slate, 15.6, 16.55, 165, .26, .20); s.chest(M['team'], None, None, .36); s.belt(M['leather'], M['leather'], [(-100, .8, 1., M['leather'])], .26); s.pants(oliv)
    s.pauldron('R', [(-.95, .6, 98, .20, .14, M['team'])], M['steel'], M['white']); s.pauldron('L', [(-.95, .6, 98, .20, .14, M['team'])], M['steel'])
    for sd in 'RL': s.shaft(sd, M['black'], (.18, .46), .58, None, M['dark']); s.knee(sd, M['black'], M['team'] if sd == 'R' else M['steel']); (s.thigh(sd, M['leather'], None, M['leather']) if sd == 'R' else 0); boot(h, sd, {**M, 'black': M['leather']}); s.bracer(sd, M['leather'], None); s.glove(sd, M['black'], False)
    # quiver
    b0 = Vector((-.7, 1.75 * s.k + .3, s.z(12.2))); d = Vector((-.34, .10, 1)).normalized(); L = [orient(lathe([(0, .42), (.1, .52), (3.3, .60), (3.45, .66), (3.6, .60), (3.6, .48), (2.9, .46)], M['leather'], 'Z', 24, cap=False), b0, d, up=(0, -1, 0)), orient(lathe([(1.0, .57), (1.25, .57)], M['team'], 'Z', 24), b0, d, up=(0, -1, 0)), orient(lathe([(0, .001), (0, .45)], M['black'], 'Z', 20, cap=False), b0 + d * .1, d, up=(0, -1, 0))]
    for i in range(6): t = i * math.pi / 3; ar = arrow(M); e = Vector((.24 * math.cos(t), .24 * math.sin(t), 0)); o = d.cross(Vector((0, -1, 0))).normalized(); ar.matrix_world = Matrix.Translation(b0 + d * (4.75 + .16 * (i % 3)) + e) @ (-d).to_track_quat('X', 'Z').to_matrix().to_4x4(); L.append(ar)
    s.add(join(L, 'quiver'), s.st); W = bow(M, M['cyan']); W.update(kind='bow', arrow=arrow(M)); finish(h); wire = metal('wire', (.75, .75, .72), rough=.3)
    def after(h): a, b = (W['at'](q) for q in W['cams']); n = W['nock']; tap(h, [tube([a, a.lerp(n, .5), n], .035, wire, 3), tube([b, b.lerp(n, .5), n], .035, wire, 3), tube([W['at']((-1.45, .1, 4.2)), W['at']((-1.55, .1, -4.2))], .03, wire, 3)])
    h.after = after; return h, W
def kuker(team):
    h = start(T, skinm((.45, .26, .18), (.55, .34, .24)), .3); face(h, dict(style='mask', stub=1)); M = teamlook(palette(team), team); s = Tailor(h, M); hidem = cloth('furbase', (.07, .040, .020), 12); fa = hairmat('shag', (.075, .040, .018), (.34, .20, .095), .55); fb = hairmat('shagl', (.40, .29, .17), (.72, .58, .38), .55); j = s.jacket(hidem, .9, .24, 0, .3, puff=.05, top=17); p = s.pants(hidem); h.fleece += [('shag', j, fa, 1.05, 62), ('shag', j, fb, 1.0, 7), ('shag', p, fa, .95, 55), ('shag', p, fb, .9, 6)]
    # head: fur hood, carved mask, horns
    V = h.V; E, q = h.E, h.s; hood = shell(h, lambda v: v[2] > E.z - 2.9 * q and abs(v[0]) < 1.8 and not (v[1] < E.y + .75 * q and v[2] < E.z + 1.75 * q), .20, hidem, 'hood', 1, .05, 4); h.skinned(hood); h.fleece.append(('shag', hood, fa, .85, 130)); h.fleece.append(('shag', hood, fb, .8, 14)); hF = [f for f in h.G['body'] if V[f[0]][2] > E.z - 3 * q]; B = tree(h, .2, hF); C = Frame(E + Vector((0, .75 * q, -3.0 * q)), (0, 0, 1), (0, -1, 0)); wm = metal('maskw', (.80, .76, .66), wear=(.36, .22, .12), rough=.55, paint=True, scratch=1.2); rm = metal('maskr', (.50, .025, .015), wear=(.36, .22, .12), rough=.5, paint=True, scratch=1.2)
    o, at = plate(B, C, [(.45 * q, -30, 30), (1.2 * q, -58, 58), (2.6 * q, -74, 74), (3.9 * q, -68, 68), (4.9 * q, -36, 36)], .30, .15, wm, 34, 30, 12, .05, bulge=.10); am = glow('amber', (1, .45, .05), 5); fw2 = metal('maskf', (.16, .075, .03), wear=(.45, .28, .14), rough=.55, metalness=0, scratch=.8); fo, _ = plate(B, C, [(.15 * q, -40, 40), (1.0 * q, -74, 74), (2.6 * q, -92, 92), (4.1 * q, -88, 88), (5.2 * q, -46, 46)], .20, .16, fw2, 36, 30, 12, .05, bulge=.10); L = [o, fo]; L += [orient(lathe([(0, .13), (.07, .13), (.11, .07)], M['gold'], 'Z', 14), *at(u, v)) for u, v in ((.5, .95), (.30, .93), (.70, .93), (.12, .80), (.88, .80))]
    for g in (-1, 1):
        p_, n = at(.5 + g * .185, .60); L += [orient(lathe([(0, .30), (.10, .27), (.10, .17)], M['black'], 'Z', 20, cap=False), p_, n), orient(lathe([(.03, .001), (.03, .19)], am, 'Z', 16, bv=0, cap=False), p_, n)]
        for k_ in range(3): a_ = at(.5 + g * (.12 + .09 * k_), .80 - .035 * k_); L.append(orient(prism([(-.10, -.26), (.10, -.26), (.0, .30)], .09, rm, bv=.015), a_[0], a_[1]) if 0 else orient(box(.13, .52, .09, rm, bv=.02), a_[0], a_[1], spin=g * -.55))
        for k_ in range(3): a_ = at(.5 + g * (.20 + .08 * k_), .40 + .02 * k_); L.append(orient(box(.12, .50, .09, rm, bv=.02), a_[0], a_[1], spin=g * .7))
    p_, n = at(.5, .52); nose = box(.34, 1.05, .42, rm, bv=.10, seg=3, taper=.45); L.append(orient(nose, p_ + n * .16, n)); p_, n = at(.5, .23); L.append(orient(box(1.5, .62, .16, M['black'], bv=.12, seg=3), p_ + n * .02, n))
    for k_ in range(14): up2 = k_ % 2; a_ = at(.5 + ((k_ // 2) - 3) * .050, .215 + .060 * up2); t_ = prism([(-.095, .14), (.095, .14), (0, -.16)] if up2 else [(-.095, -.14), (0, .16), (.095, -.14)], .09, wm, bv=.012); L.append(orient(t_, a_[0] + a_[1] * .13, a_[1])); t_.matrix_world = t_.matrix_world @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'Z')
    s.add(join(L, 'mask'), 'head'); hornm = metal('horn', (.34, .22, .11), wear=(.75, .62, .42), rough=.5, metalness=0, scratch=.7)
    for g in (-1, 1):
        P = [Vector((g * (.62 * q + .55 * math.sin(t * 1.9)), .55 * q + E.y + .95 * t * t - .2 * t, E.z + 1.55 * q + 2.35 * math.sin(t * 1.55))) for t in np.linspace(0, 1, 26)]; Vv = []; Ff = []; sg_ = 14
        for i, p_ in enumerate(P):
            tn = (P[min(25, i + 1)] - P[max(0, i - 1)]).normalized(); x_ = tn.cross(Vector((0, 1, 0))).normalized(); y_ = tn.cross(x_); r_ = (.36 * (1 - i / 25) ** .8 + .035) * (1 + .13 * (i % 2)); Vv += [p_ + (x_ * math.cos(a) + y_ * math.sin(a)) * r_ for a in np.linspace(0, 2 * math.pi, sg_ + 1)[:-1]]
        for i in range(25):
            for k_ in range(sg_): Ff.append((i * sg_ + k_, i * sg_ + (k_ + 1) % sg_, (i + 1) * sg_ + (k_ + 1) % sg_, (i + 1) * sg_ + k_))
        o = mesh('horn', Vv, Ff + [tuple(range(25 * sg_, 26 * sg_))], hornm); fixn(o); s.add(o, 'head')
    # harness, bells, tank on the back
    s.sash(M['band'], .62, .62); s.belt(M['leather'], M['leather'], [], .62, buckle=M['brass']); L = []
    for a in (-140, -100, -60, 60, 100, 140): p_, n = s.bu(a, .2); r_ = .34 + .10 * (abs(a) % 28 > 9); c = p_ + n * .22 - Vector((0, 0, .55)); L += [lathe([(-.95, r_ * 1.25), (-.90, r_ * 1.32), (-.5, r_ * .95), (0, r_ * .72), (.12, r_ * .35), (.2, .02)], M['gold'], 'Z', 20, tuple(c)), lathe([(-1.08, .02), (-1.02, .10), (-.9, .10)], M['dark'], 'Z', 10, tuple(c), bv=0), lathe([(-.02, .06), (.02, .13)], M['steel'], 'Y', 12, tuple(c + Vector((0, 0, .24))), bv=0)]
    s.add(join(L, 'bells'), 'spine05'); L = []
    for g in (-1, 1): L += [lathe([(-1.9, .30), (-1.75, .62), (-1.5, .74), (1.4, .74), (1.65, .62), (1.8, .30), (1.95, .2)], M['steel'] if g > 0 else M['team'], 'Z', 32, (g * .82, 2.35, s.z(13.6))), lathe([(-.9, .77), (-.65, .77)], M['dark'], 'Z', 32, (g * .82, 2.35, s.z(13.6))), lathe([(.75, .77), (1.0, .77)], M['dark'], 'Z', 32, (g * .82, 2.35, s.z(13.6))), lathe([(1.9, .1), (2.15, .1), (2.15, .24), (2.28, .24)], M['brass'], 'Z', 14, (g * .82, 2.35, s.z(13.6)))]
    s.add(join(L, 'tanks'), s.st); s.band('R', M['band'], .62, .55, .42); s.band('L', M['band'], .62, .55, .42)
    for sd in 'RL': s.shaft(sd, M['leather'], (.18, .34), .50, None); boot(h, sd, {**M, 'black': M['leather']}); s.bracer(sd, M['leather'], None, None, .16, (.62, .98)); s.glove(sd, M['black'])
    W = flamer(M); W.update(kind='hip'); finish(h)
    def after(h): a = W['at'](W['hose']); m_ = h.pb('spine02').matrix @ h.rig.data.bones['spine02'].matrix_local.inverted(); b = m_ @ Vector((-.82, 2.35, s.z(11.8))); tap(h, [tube([b, b + Vector((-.5, .5, -.9)), (a + b) / 2 + Vector((-.6, .5, -1.0)), a + Vector((0, .8, -.1)), a], .13, M['rubber'], 5)])
    h.after = after; return h, W
def striped(name, base, line):
    m = Mat(name); n1 = m.noise(1.1, 7, .6); c = m.mix(m.rng(n1, .3, .7), tuple(q * .72 for q in base), tuple(min(1, q * 1.3) for q in base)); c = m.mix(m.attr('stripe'), c, line); a = m.ao(.8, .2, .85); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, a), .8), c, (.012, .012, .016)); return m.set(col=c, rough=.52, sheen=.35, spec=.45, nrm=m.bump(m.noise(20, 4, .6), .15, .02))
def panela(team):
    TT = slim(MAN(.6, .35), .75); TT['stomach/stomach-pregnant-incr'] = .22; [TT.pop(q, 0) for q in ('cheek/*-cheek-volume-decr', 'cheek/*-cheek-inner-decr', 'nose/nose-hump-incr', 'head/head-rectangular')]; TT.update({'head/head-round': .7, 'cheek/*-cheek-volume-incr': .6, 'nose/nose-volume-incr': .9, 'nose/nose-scale-horiz-incr': .9, 'neck/neck-double-incr': .6, 'head/head-fat-incr': .35, 'chin/chin-cleft-incr': 1.0}); h = start(TT, skinm((.60, .36, .255), (.76, .49, .37)), .5); face(h, dict(style='buzz', mous=.17, stub=.6, scalp=.7)); M = teamlook(palette(team), team); s = Tailor(h, M); E, q = h.E, h.s; navy = striped('navy', (.035, .055, .13), (.78, .78, .74)); s.tank(cloth('vestw', (.70, .68, .62), 30)); s.jacket(navy, .75, .17, .42, 1.1, stripes=True, puff=.10); s.collar(navy, 15.7, 16.55, 152, .24, .12); s.pants(navy, stripes=True, fold=1.1, loose=1.1); s.belt(M['leather'], M['leather'], [], .32); s.band('R', M['band'], .62, .6, .27, M['white']); s.band('L', M['band'], .62, .6, .27)
    hF = [f for f in h.G['body'] if h.V[f[0]][2] > E.z - 3 * q]; B = tree(h, 0, hF); C = Frame(E + Vector((0, 1.05 * q, 0)), (0, 0, 1), (0, -1, 0)); capm = leather('capm', (.030, .028, .028), .45); L = [plate(B, C, [(.92 * q, -180, 180), (1.32 * q, -180, 180)], .05, .16, capm, 48, 4, 4, .04, closed=True)[0]]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); o = bpy.context.object; o.data.materials.append(capm); o.scale = (1.75 * q, 2.15 * q, .62 * q); o.location = E + Vector((0, .82 * q, 1.62 * q)); o.rotation_euler = (.14, 0, 0); o.data.shade_smooth(); L.append(o); L.append(lathe([(0, .14), (.06, .12), (.09, .02)], capm, 'Z', 12, tuple(E + Vector((0, 1.05 * q, 2.26 * q)))))
    out = [(1.28 * q * math.cos(a), -.62 * q - 1.0 * q * math.sin(a)) for a in np.linspace(0, math.pi, 24)]; n_ = len(out); vz = mesh('visor', [(E.x + x, E.y + y + .30 * q, E.z + (1.02 - .22 * max(0, -y / q - .6)) * q + dz) for dz in (0, .07) for x, y in out], [tuple(range(n_)), tuple(range(2 * n_ - 1, n_ - 1, -1))] + [(i, (i + 1) % n_, (i + 1) % n_ + n_, i + n_) for i in range(n_)], capm); fixn(vz); bevel(vz, .025, 2, .8); L.append(vz); s.add(join(L, 'cap'), 'head')
    lens = Mat('lens').set(col=(.012, .010, .008), rough=.06, coat=1, spec=.9); L = []; fy = min(h.V[i][1] for f in hF for i in f if abs(h.V[i][2] - E.z) < .5 * q and .3 * q < abs(h.V[i][0]) < .7 * q)
    for g in (-1, 1):
        A = [(-.36, .20), (.30, .24), (.40, .02), (.22, -.38), (-.08, -.46), (-.34, -.22)]; A = [(x * -g * -1, z) for x, z in A] if g > 0 else [(-x, z) for x, z in A]; c = Vector((E.x + g * .52 * q, fy - .06, E.z - .02 * q)); L.append(prism([(x * q * 1.02, z * q * 1.02) for x, z in A], .05, lens, tuple(c), (.06, 0, g * .20), bv=.02)); L.append(tube([tuple(c + Vector((x * q * 1.06, -.02 + g * x * .20 * q, z * q * 1.06))) for x, z in A], .028, M['gold'], 3, cyc=True)); L.append(tube([tuple(E + Vector((g * .92 * q, fy - E.y + .05, .10 * q))), tuple(E + Vector((g * 1.22 * q, .35 * q, .12 * q))), tuple(E + Vector((g * 1.26 * q, 1.05 * q, .06 * q)))], .03, M['gold'], 3))
    L.append(tube([tuple(E + Vector((-.18 * q, fy - E.y - .05, .10 * q))), tuple(E + Vector((0, fy - E.y - .12, .15 * q))), tuple(E + Vector((.18 * q, fy - E.y - .05, .10 * q)))], .026, M['gold'], 3)); s.add(join(L, 'shades'), 'head')
    L = []; P = [(-.95, 15.55), (-.70, 15.0), (-.32, 14.45), (0, 14.2), (.32, 14.45), (.70, 15.0), (.95, 15.55)]; Q = [Vector((x * s.k, (s.T.ray_cast(Vector((x * s.k, -8, s.z(z))), Vector((0, 1, 0)))[0] or Vector((0, -1.5, 0))).y - .13, s.z(z))) for x, z in P]
    for i in range(6):
        for t in np.linspace(0, 1, 5)[:-1]: p_ = Q[i].lerp(Q[i + 1], t); d = Q[i + 1] - Q[i]; bpy.ops.mesh.primitive_torus_add(major_radius=.10, minor_radius=.035, major_segments=14, minor_segments=6, location=p_); o = bpy.context.object; o.rotation_euler = d.to_track_quat('X', 'Y' if int(t * 4) % 2 else 'Z').to_euler(); o.scale = (1.35, 1, 1); o.data.materials.append(M['gold']); o.data.shade_smooth(); L.append(o)
    L.append(orient(lathe([(0, .30), (.06, .30), (.10, .22), (.08, .18), (.10, .02)], M['gold'], 'Z', 24), Q[3] + Vector((0, -.04, -.30)), (0, -1, .15))); s.add(join(L, 'chain'), s.st)
    for sd in 'RL': s.shaft(sd, M['leather'], (.46,), .56, None); boot(h, sd, {**M, 'black': M['leather']}); s.glove(sd, M['black'], False)
    W = shotgun(M); W.update(kind='shoulder'); finish(h); return h, W
def iskra(team):
    h = start(FE, skinm((.80, .52, .41), (.92, .67, .56), red=(.80, .32, .25), lips=(.52, .07, .07)), .35); face(h, dict(fem=1, style='bob', stub=0, scalp=.0, hair=((.36, .055, .008), (.85, .22, .03)), brow=((.14, .035, .01), (.30, .09, .03)), iris=(.25, .75, .40))); M = teamlook(palette(team), team); s = Tailor(h, M); E, q = h.E, h.s; yel = cloth('yel', (.72, .40, .035), 40, var=.18); blk = cloth('blk', (.045, .045, .052), 40, var=.4)
    s.tank(M['tank']); s.jacket(yel, 1.0, .14, .55, .75, bottom=11.6, puff=.05, smooth=6); s.collar(yel, 15.6, 16.6, 140, .24, .14); s.pants(blk, loose=.55); s.belt(M['leather'], M['leather'], [(-96, .75, .95, M['leather'])], .20); s.pauldron('R', [(-.75, .45, 92, .24, .12, M['team'])], M['steel'], M['white']); 0
    hF = [f for f in h.G['body'] if h.V[f[0]][2] > E.z - 3 * q]; B = tree(h, .13, hF); C = Frame(E + Vector((0, 1.05 * q, 0)), (0, 0, 1), (0, -1, 0)); st, _ = strap(B, [(C.at(1.18 * q - .25 * q * (1 - math.cos(a))), C.dir(a)) for a in N8], .24, M['black'], .06, .05, True, 60, 4); L = [st]
    for g in (-1, 1): hit = B.ray_cast(E + Vector((g * .46 * q, -4, 1.22 * q)), Vector((0, 1, 0)))[0]; n = Vector((g * .22, -1, .34)); L += [orient(lathe([(0, .36 * q), (.10, .44 * q), (.30, .42 * q), (.34, .33 * q)], M['dark'], 'Z', 28, cap=False), hit, n), orient(lathe([(.28, .001), (.28, .34 * q)], M['cyan'], 'Z', 24, bv=0, cap=False), hit, n), orient(lathe([(.30, .345 * q), (.36, .40 * q), (.38, .34 * q)], M['brass'], 'Z', 28, cap=False), hit, n)]
    s.add(join(L, 'goggles'), 'head')
    for sd in 'RL': s.shaft(sd, M['black'], (.24, .50), .66, None); s.knee(sd, M['black'], M['team'] if sd == 'R' else M['steel']); (s.thigh(sd, M['leather'], None, M['leather']) if sd == 'R' else 0); boot(h, sd, {**M, 'black': M['leather']}); s.bracer(sd, M['black'], None, None, .14, (.60, .95)); s.glove(sd, M['black'], False)
    b = Vector((0, 1.35 * s.k + .1, s.z(13.6))); L = [box(1.7, .75, 2.2, M['dark'], tuple(b + Vector((0, .45, 0))), bv=.14, seg=3), box(1.2, .2, 1.3, M['team'], tuple(b + Vector((0, .88, .1))), bv=.06)] + [box(.10, .08, 1.5, M['cyan'], tuple(b + Vector((x, .86, 0))), bv=.02) for x in (-.72, .72)] + [box(.05, .5, .9, M['cyan'], tuple(b + Vector((-.87, .45, .2))), bv=.02)]; s.add(join(L, 'pack'), s.st)
    W = smg(M, M['cyan']); W.update(kind='shoulder', scale=.92); finish(h); return h, W
def samodiva(team):
    TT = dict(FE); TT['nose/nose-scale-horiz-decr'] = .5; TT['eyes/*-eye-corner2-up'] = .6; h = start(TT, skinm((.86, .62, .53), (.95, .76, .68), red=(.82, .42, .36), lips=(.50, .06, .09)), .35); face(h, dict(fem=1, style='long', stub=0, hair=((.55, .55, .56), (.95, .94, .92)), brow=((.30, .28, .26), (.55, .52, .48)), iris=(.55, .85, 1.0))); M = teamlook(palette(team), team); s = Tailor(h, M); E, q = h.E, h.s; wh = cloth('coat', (.72, .71, .68), 30, var=.14, dirt=(.045, .045, .055)); gr = cloth('greyp', (.42, .43, .44), 45, var=.22, dirt=(.08, .08, .08)); br = leather('br', (.13, .065, .035)); fw = hairmat('fw', (.70, .69, .67), (.96, .95, .93), .8)
    s.tank(M['tank']); s.jacket(wh, 1.0, .15, 0, .8, puff=.0, smooth=8); c = s.collar(wh, 15.55, 16.6, 158, .30, .22); h.fleece += [('shag', c, fw, .34, 700)]; s.pants(gr, loose=.55); s.belt(br, br, [(-96, .75, .9, br)], .34, buckle=M['gold'])
    # long skirt of the coat, open in front
    Vv = []; Ff = []; na, nz = 72, 16; zt = s.z(10.5); Lk = 3.7
    for j in range(nz + 1):
        t = j / nz
        for i in range(na + 1): a = math.radians(42 + 276 * i / na); r_ = (1.50 + .28 * math.sin(a * 2) ** 2) * s.k + .55 + 1.15 * t ** 1.2 + .12 * t * math.sin(a * 9) + .06 * t * math.sin(a * 17 + 1); Vv.append((math.sin(a) * r_ * 1.02, -math.cos(a) * r_ * .92 - .25, zt - Lk * t * (1 - .06 * math.sin(a * 9))))
    for j in range(nz):
        for i in range(na): k_ = j * (na + 1) + i; Ff.append((k_, k_ + 1, k_ + na + 2, k_ + na + 1))
    sk = mesh('skirt', Vv, Ff, wh); fixn(sk); mod(sk, 'SUBSURF', levels=1, render_levels=1); mod(sk, 'SOLIDIFY', thickness=.10, offset=1); bake(sk); h.weightlike(sk) if 0 else s.add(sk, 'root'); hem = [Vector(Vv[nz * (na + 1) + i]) for i in range(0, na + 1, 2)]; hm_ = tube([tuple(p) for p in hem], .13, wh, 4); hm_ = join([hm_], 'hem'); s.add(hm_, 'root'); h.fleece.append(('shag', hm_, fw, .30, 500))
    s.band('R', M['band'], .55, .55, .27, M['white']); s.band('L', M['band'], .55, .55, .27); B0, fa, fw_, sx = s.arm('R'); 
    for sd in 'RL': B0, f1, f2, sx = s.arm(sd); cu, _ = plate(B0, f2, [(f2.len * .62, -180, 180), (f2.len * .86, -180, 180)], .15, .2, wh, 36, 5, 3, .08, closed=True, far=3); s.add(cu, 'lowerarm02.' + sd); h.fleece.append(('shag', cu, fw, .28, 600)); s.shaft(sd, br, (.40,), .60, wh); boot(h, sd, {**M, 'black': br}); s.glove(sd, br)
    hF = [f for f in h.G['body'] if h.V[f[0]][2] > E.z - 3 * q]; B = tree(h, .12, hF); C = Frame(E + Vector((0, 1.05 * q, 0)), (0, 0, 1), (0, -1, 0)); st, sa = strap(B, [(C.at(1.02 * q), C.dir(a)) for a in N8], .15, M['gold'], .05, .03, True, 60, 4); hit = B.ray_cast(E + Vector((0, -4, 1.02 * q)), Vector((0, 1, 0)))[0]; gem = lathe([(0, .16), (.08, .20), (.20, .10), (.22, .01)], M['cyan'], 'Z', 6, bv=0); rm = lathe([(-.02, .26), (.08, .27), (.10, .20)], M['gold'], 'Z', 18, cap=False); s.add(join([st, orient(gem, hit + Vector((0, -.08, 0)), (0, -1, .2)), orient(rm, hit + Vector((0, -.06, 0)), (0, -1, .2))], 'crown'), 'head')
    W = sniper(M, M['cyan']); W.update(kind='shoulder', scale=.95); finish(h); return h, W
ALL = dict(borsuk=borsuk, yastreb=yastreb, kuker=kuker, panela=panela, iskra=iskra, samodiva=samodiva)
if __name__ == '__main__':
    n = sys.argv[1]; big = len(sys.argv) > 2; t = time.time(); reset(); h, W = ALL[n](0); pose(h, W); print('ready', round(time.time() - t, 1), flush=True); studio((-1, -2, 10), 1.12, az=-68)
    ang = lambda sd: round(math.degrees((h.pb('upperarm01.' + sd).head - h.pb('lowerarm01.' + sd).head).angle(h.pb('wrist.' + sd).head - h.pb('lowerarm01.' + sd).head)))
    print('ELBOWS', n, 'right', ang('R'), 'left', ang('L'), 'wrist turn', h.twist, flush=True)
    if big and sys.argv[2] == 'h': c = (h.pb('wrist.R').head + h.pb('wrist.L').head) / 2; c.z -= .3; c.y += 1.0; camera(c, -84, 3, 12.5, 620, 460); shoot(os.path.dirname(os.path.abspath(__file__)) + f'/out/{n}_h.png', 8)
    elif big and sys.argv[2] == 'r':
        os.makedirs(os.path.dirname(os.path.abspath(__file__)) + '/run', exist_ok=True); camera((-1, -1.6, 9.7), -74, 3, 24, 400, 400)
        for i in range(14): pose(h, W, ph=i / 14, spin=i * .22); shoot(os.path.dirname(os.path.abspath(__file__)) + f'/run/{n}{i:02d}.png', 6)
    elif big: camera((-1, -1.6, 10.0), -68, 4, 23.6, 900, 900); shoot(os.path.dirname(os.path.abspath(__file__)) + f'/out/{n}_big.png', 24); camera((-.8, -1.3, h.E.z - 1.4), -55, 5, 7.6, 640, 640); shoot(os.path.dirname(os.path.abspath(__file__)) + f'/out/{n}_c.png', 14)
    else: 
        camera((-1, -1.6, 9.9), -72, 4, 24, 520, 500); shoot(os.path.dirname(os.path.abspath(__file__)) + f'/out/{n}.png', 10); camera((-.8, -1.3, h.E.z - 1.9), -58, 5, 8.2, 640, 640); shoot(os.path.dirname(os.path.abspath(__file__)) + f'/out/{n}_c.png', 14)
