from wear import *
from real import *
def curlf(h, sd, K, G):
    """each finger on its own: G = {finger: (knuckle, middle, tip)} in degrees"""
    s = 1 if sd == 'R' else -1; K = Vector(K).normalized()
    for f in range(1, 6):
        for j in (1, 2, 3): h.pb(f'finger{f}-{j}.{sd}').matrix_basis = Matrix()
    upd()
    for f, a in G.items():
        for j in (1, 2, 3): h.turn(f'finger{f}-{j}.{sd}', K, s * math.radians(a[j - 1]))
FIST = {2: (62, 80, 50), 3: (64, 82, 52), 4: (66, 84, 54), 5: (70, 86, 56)}
def hold(h, sd, c, F, K, palm, back, pole, G=FIST, thumb=((.55, .55, .45), (.45, .15, .9), (.1, -.1, 1))):
    """hand on a bar at c: F from wrist to knuckles, K from little finger to index. The forearm takes its share of the turn"""
    s = 1 if sd == 'R' else -1; F = Vector(F).normalized(); K = Vector(K); K = (K - F * K.dot(F)).normalized(); pn = K.cross(F) * s; hs = h.hs; w = Vector(c) - F * back * hs - pn * palm * hs; h.limb('upperarm01.' + sd, 'lowerarm01.' + sd, 'wrist.' + sd, w, pole); hand(h, sd, F, K, w); l1, wr = h.pb('lowerarm01.' + sd), h.pb('wrist.' + sd); d = (wr.head - l1.head).normalized(); B = h.rig.data.bones; R1 = l1.matrix.to_quaternion() @ B['lowerarm01.' + sd].matrix_local.to_quaternion().inverted(); Rw = wr.matrix.to_quaternion() @ B['wrist.' + sd].matrix_local.to_quaternion().inverted(); Q = Rw @ R1.inverted(); tw = 2 * math.atan2(Vector((Q.x, Q.y, Q.z)).dot(d), Q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi; h.turn('lowerarm02.' + sd, d, tw * .6); hand(h, sd, F, K, w); curlf(h, sd, K, G)
    for j, t in enumerate(thumb): h.aim(f'finger1-{j + 1}.{sd}', F * t[0] + K * t[1] + pn * t[2])
    a, b, c_ = h.pb('upperarm01.' + sd).head, h.pb('lowerarm01.' + sd).head, h.pb('wrist.' + sd).head; h.rep = getattr(h, 'rep', {}); h.rep[sd] = (round(math.degrees((a - b).angle(c_ - b))), round(math.degrees(d.angle(F))), round(math.degrees(tw)))
def ankle(h, sd, r, e0, ground):
    """turns the foot, but never further than a real ankle goes: the angle between shin and sole stays natural. r: toes down"""
    kn, an = h.pb('lowerleg01.' + sd).head, h.pb('foot.' + sd).head; sa = math.atan2(an.z - kn.z, kn.y - an.y); sa -= 2 * math.pi if sa > .3 else 0; A = math.degrees(-r - sa)
    A = min(max(A, 70), 135) if ground else min(max(.45 * A + .55 * 108, 88), 128); r = -(sa + math.radians(A)); e = e0 - r; h.aim('foot.' + sd, (-.42 * math.cos(e) if sd == 'R' else -.18 * math.cos(e), -math.cos(e), math.sin(e)))
def pose(h, W, ph=None, air=None, pitch=0., spin=0., draw=1., rc=0., act={}):
    for p in h.rig.pose.bones: p.matrix_basis = Matrix()
    upd(); K = W['kind']; run = ph is not None; k = h.J['root____head'][2] / 10.54; bob = (W.get('bob', -.55) - (.26 + .51 * math.cos(ph * 4 * math.pi - 2.14) if run else 0)) * k; sw = math.sin(ph * 2 * math.pi) if run else 0; tw = W.get('tw', dict(hip=.86, shoulder=.80, bow=1.40)[K]); cp, sp_ = math.cos(pitch), math.sin(pitch); f = Vector((0, -cp, sp_)); up_ = Vector((0, sp_, cp)); turn = h.turn
    h.move('root', (0, 0, bob)); turn('root', Z, -tw * .5 + .14 * sw); turn('root', X_, .12 if run else .02); turn('spine04', Z, -tw * .25 - .12 * sw); turn('spine03', Z, -tw * .25 - .06 * sw); turn('spine04', X_, .06 - pitch * .25); turn('spine02', X_, .04 - pitch * .25); turn('neck01', Z, tw * .42 + .04 * sw); turn('neck03', Z, tw * .42); turn('head', X_, -.35 * pitch - (.12 if run else 0))
    if K == 'shoulder': turn('neck01', X_, .16); turn('head', X_, -.08); turn('head', Vector((0, 1, 0)), -.10)
    hm = h.pb('head').matrix @ h.rig.data.bones['head'].matrix_local.inverted(); eye_ = hm @ Vector((-.5 * h.s, h.E.y, h.E.z)); jaw = hm @ Vector((-.62 * h.s, h.E.y + .30 * h.s, h.E.z - 2.05 * h.s)); fz = h.rig.data.bones['foot.R'].head_local.z
    if run: feet = [(sd, (-1.05 if sd == 'R' else .85, -x * .235 * k + .1, fz + .06 + y * .235 * k), r) for sd, (x, y, r) in [(sd, RUNF((ph + q) % 1)) for sd, q in (('L', 0), ('R', .5))]]
    elif air: feet = [('R', (-1.2, -2.0 * k, 2.9 * k), -.1), ('L', (1., 2.6 * k, 1.5 * k), .9)] if air > 0 else [('R', (-1.3, 1.6 * k, 1.7 * k), .55), ('L', (1., -2.2 * k, 1.3 * k), -.1)]
    else: sc = W.get('stance', 1); feet = [('R', (-1.5 * sc, 1.9 * k * sc, fz), 0), ('L', (1.05 * sc, -2.2 * k * sc, fz), 0)]
    B = h.rig.data.bones['foot.R']; e0 = math.atan2((B.tail_local - B.head_local).z, (B.tail_local - B.head_local).xy.length)
    for sd, foot, r in feet: h.limb('upperleg01.' + sd, 'lowerleg01.' + sd, 'foot.' + sd, foot, Vector((-.38 if sd == 'R' else -.1, -1, 0))); ankle(h, sd, r, e0, not air and (not run or foot[2] < fz + .08))
    sh = h.pb('upperarm01.R').head.copy(); sl = h.pb('upperarm01.L').head.copy(); P = W['parts']; q = h.k; s_ = W.get('scale', 1); R0 = Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'Y')
    def place(local, world):
        M_ = Matrix.Translation(Vector(world) - R0 @ (Vector(local) * s_)) @ R0 @ Matrix.Scale(s_, 4)
        for o in P: o.matrix_world = M_
        W['at'] = lambda v: M_ @ Vector(v); return W['at']
    if K == 'hip':
        at = place(W['grip'], sh + f * (1.3 * q - rc) + Vector((-.22 - W.get('out', 0) - .25 * max(0, sp_), -1.55 * max(0, sp_) * q, (-4.0 - .75 * max(0, sp_)) * q)))
        if len(P) > 1: P[1].matrix_world = P[1].matrix_world @ Matrix.Rotation(spin, 4, 'X')
        hold(h, 'R', at(W['grip']), f - up_ * .25, up_ + f * .25, .40, .80, (-.30, 1, -.15), {**FIST, 2: (30, 50, 30)})
        if 'post' in W: hold(h, 'L', at(W['post']), f + Vector((-.45, 0, .12)), up_ + f * .06, .34, .78, (.7, .1, -1))
        else: hold(h, 'L', at(W['top']), (-.95, .10, -.12), -f, .27, .70, (1, -.40, -.38))
    elif K == 'shoulder':
        bz = eye_.z - W.get('drop', 0) - (W['sight'] - W['butt'][2]) * s_; bz = min(max(bz, sh.z - .15 * q), sh.z + .75 * q); at = place(W['butt'], Vector((min(sh.x + .72 * q, eye_.x - W['cheek'] * h.s) if 'cheek' in W else sh.x + .72 * q, sh.y - 1.0 * q + rc, bz))); t = W.get('tilt', .5); hold(h, 'R', at(W['grip']), f - up_ * t, up_ + f * t, .34, .74, W.get('elbow', (-.42, .30, -1)), {**FIST, 2: W.get('idx', (30, 48, 30))})
        if W.get('fgrip') == 'post': hold(h, 'L', at(W['fore']), f + Vector((-.25, 0, .10)), up_ + f * .10, .36, .78, (.45, .15, -1))
        else: hold(h, 'L', at(W['fore']) - f * act.get('pump', 0) * q, Vector((-.90, 0, .22)) + f * .30, f + Vector((-.12, 0, 0)), .38, .50, (.35, .05, -1), {2: (50, 70, 44), 3: (52, 74, 46), 4: (54, 76, 46), 5: (58, 78, 48)}, thumb=((.2, .8, .5), (.0, .9, .45), (-.1, .95, .3)))
    else:
        # bow arm nearly straight, pushing the bow from behind; loose fingers, thumb forward along the riser
        line = Vector((jaw.x - .12, sl.y, jaw.z)) + f * (7.15 * q); c = line - up_ * W['shelf']; at = place((0, 0, 0), c)
        Fl = ((c - h.pb('upperarm01.L').head).normalized() + f * .8).normalized()
        hold(h, 'L', c, Fl, up_, .30, .66, (.6, .3, -.75), {2: (38, 52, 30), 3: (46, 58, 34), 4: (52, 62, 38), 5: (58, 64, 40)}, thumb=((.40, .25, 1), (.9, .15, .40), (1, .05, -.10)))
        full = abs(jaw.y - line.y); nk = line - f * (full * draw + W['brace'] * (1 - draw)); W['nock'] = nk
        # three fingers hook the string at the last joint, one above the arrow and two below; back of the hand flat, forearm behind the arrow
        F = f
        for _ in range(3):
            hold(h, 'R', nk - up_ * .16, F, up_, .30, W.get('hook', 1.72), W.get('pole', (-.35, 1, .12)), {2: (-12, 18, 62), 3: (-4, 30, 62), 4: (-14, 18, 64), 5: (34, 62, 50)}, thumb=((.55, -.1, .8), (.5, -.5, .7), (.3, -.7, .6)))
            F = ((h.pb('wrist.R').head - h.pb('lowerarm01.R').head).normalized() + f).normalized()
        if os.environ.get('DBG'): print('SHOT', [tuple(round(v, 1) for v in h.pb(b + '.R').head) for b in ('upperarm01', 'lowerarm01', 'wrist', 'finger3-1')], tuple(round(v, 1) for v in nk), tuple(round(v,1) for v in h.pb('upperarm01.L').head), tuple(round(v,1) for v in c), q)
        W['arrow'].matrix_world = Matrix.Translation(nk - f * .04) @ R0 @ Matrix.Diagonal(((abs(jaw.y - line.y) + 1.9) / 6.35, 1, 1, 1))
    extras(h)
# ---------- weapons that had to change ----------
def smg2(M, cyan):
    L = []; a = L.append
    a(prism([(-1.9, -.40), (-1.9, .38), (-1.6, .50), (1.7, .50), (2.0, .34), (2.0, -.34), (1.85, -.44)], .62, M['dark'], bv=.07)); a(prism([(-.7, .02), (-.7, .24), (1.0, .24), (1.0, .02)], .66, M['team'], bv=.03)); a(box(2.7, .30, .12, M['steel'], (-.1, 0, .56), bv=.03)); a(lathe([(-.62, .20), (-.55, .25), (-.2, .25), (-.12, .20), (.45, .20), (.52, .27), (.85, .27)], M['dark'], 'X', 24, (-.1, 0, .95))); a(lathe([(.86, .001), (.86, .22)], cyan, 'X', 24, (-.1, 0, .95), bv=0, cap=False)); [a(box(.3, .24, .24, M['steel'], (x, 0, .70), bv=.03)) for x in (-.40, .28)]
    a(lathe([(1.9, .20), (3.7, .20)], M['steel'], 'X', 24, (0, 0, .05))); [a(lathe([(x - .10, .24), (x - .06, .36), (x + .06, .36), (x + .10, .24)], cyan, 'X', 28, (0, 0, .05), bv=0)) for x in (2.25, 2.55, 2.85)]; a(lathe([(3.1, .24), (3.15, .33), (4.15, .33), (4.22, .26), (4.22, .13), (3.9, .13)], M['dark'], 'X', 28, (0, 0, .05), cap=False))
    a(prism([(1.02, -.38), (1.72, -.38), (1.78, -.72), (1.04, -.72)], .44, M['team'], bv=.04)); a(prism([(1.10, -.68), (1.64, -.68), (1.76, -2.05), (1.24, -2.12)], .34, M['steel'], bv=.05)); a(prism([(-1.05, -.38), (-.50, -.38), (-.75, -1.62), (-1.32, -1.52)], .38, M['rubber'], bv=.10, seg=3)); a(tube([(-.45, 0, -.42), (-.40, 0, -.92), (.15, 0, -.95), (.30, 0, -.42)], .05, M['steel'])); a(tube([(-.12, 0, -.40), (-.06, 0, -.58), (-.14, 0, -.74)], .045, M['brass']))
    a(lathe([(-4.4, .085), (-1.8, .085)], M['steel'], 'X', 14, (0, 0, .20), bv=0)); a(tube([(-1.85, 0, -.25), (-3.0, 0, -.52), (-4.4, 0, -1.25)], .085, M['steel'])); a(box(.24, .42, 1.75, M['rubber'], (-4.45, 0, -.58), bv=.08)); return dict(parts=[join(L, 'smg')], grip=(-.92, 0, -.95), fore=(1.44, 0, -1.35), butt=(-4.55, 0, -.75), tilt=.18, sight=.95, muzzle=4.2, fgrip='post')
def bow2(M):
    L = []; a = L.append; sf = .74
    a(prism([(-.20, -1.55), (-.02, -.62), (-.10, -.50), (-.10, .46), (.02, .58), (.02, .80), (-.14, .92), (-.26, 1.95), (.10, 2.0), (.34, 1.1), (.20, .60), (.14, .40), (.14, -.42), (.30, -.72), (.10, -1.60)], .34, M['dark'], bv=.06)); a(lathe([(-.46, .15), (-.40, .19), (.38, .19), (.44, .15)], M['rubber'], 'Z', 18, (.02, 0, 0))); a(lathe([(.2, .09), (1.5, .07), (1.55, .16), (1.95, .16), (2.0, .08)], M['steel'], 'X', 16, (0, 0, -.95)))
    for g in (-1, 1):
        c = sf if g > 0 else sf; P = [(-.14, sf + g * 1.15 if g > 0 else -1.45), (-.40, sf + g * 2.4), (-1.05, sf + g * 3.35), (-1.80, sf + g * 4.05)]
        for y in (-.12, .12): a(tube([(x, y, z) for x, z in P], .095, M['team']))
        a(lathe([(-.08, .40), (-.04, .46), (.04, .46), (.08, .40)], M['steel'], 'Y', 28, (-1.85, 0, sf + g * 4.1)))
    return dict(parts=[join(L, 'bow')], shelf=sf, brace=2.3, cams=[(-2.2, 0, sf + 4.25), (-2.2, 0, sf - 4.25)], muzzle=.4)
# ---------- the people, each one idea ----------
def armband(s, sd, m, off, t=.60, w=.62): s.band(sd, m, t, w, off)
def borsuk(team):
    TT = dict(T); TT.update({'nose/nose-scale-depth-incr': .55, 'nose/nose-point-down': .25, 'nose/nose-scale-horiz-incr': .6, 'nose/nose-hump-incr': .8, 'chin/chin-height-incr': .75, 'chin/chin-width-incr': 1.0, 'chin/chin-prominent-incr': .8, 'mouth/mouth-lowerlip-volume-incr': .5, 'mouth/mouth-scale-horiz-incr': .4, 'cheek/*-cheek-inner-decr': .35, 'head/head-age-incr': .5, 'eyebrows/eyebrows-trans-down': .35, 'expression/units/caucasian/eyebrows-@-down': .5})
    h = start(TT, skin_real((.60, .355, .255), (.74, .475, .355), (.68, .23, .17), (.15, .115, .10)), .85); face_real(h, dict(iris=(.22, .33, .40), hair=((.016, .010, .008), (.085, .050, .032)))); M = teamlook(palette(team), team); s = Wear(h, M)
    coat = suede('coat', (.36, .235, .125)); wool = cloth('wool', (.62, .53, .39), 12, var=.12, sheen=.5); fm = hairmat('fleece', (.58, .49, .35), (.88, .80, .64), .75); br = leather('hide', (.16, .078, .036)); gl = leather('gl', (.075, .042, .024), .5); den = cloth('den', (.050, .066, .10), 60, var=.35); yel = cloth('yel', (.50, .29, .045), 50, var=.25)
    s.shirt(cloth('sweat', (.10, .105, .115), 26, var=.2), 10.2, .9, .05, 0, 16.0, .3, sleeves=.25, th=.05)
    def trim(o): return [rope(P, .15 if max(p.z for p in P) - min(p.z for p in P) > 3 else .13, wool) for P in edges_of(o)]
    j = s.shirt(coat, 9.75, 2.75, .23, (.55, 1.15), 15.9, 1.15, th=.10, smooth=6, trim=trim)
    for e in s.edges: h.weightlike(e); h.fleece.append(('curl', e, fm, .095, 2100))
    # turned-down collar: suede stand, wool side showing
    c = s.collar(wool, 15.35, 16.35, 138, .30, .22); h.fleece.append(('curl', c, fm, .105, 2000))
    for sd in 'RL':
        q = s.cuff(sd, wool, .06, .19, .24, .20, .09); h.fleece.append(('curl', q, fm, .10, 2000)); s.band(sd, M['band'], .55, .72, .40); s.handwear(sd, gl, gl)
    s.sash(yel, .52, .62); s.belt(br, br, [(-88, .95, 1.05, br)], .36, buckle=M['brass']); s.legs(den, fold=1.1); s.feet('work', M, m=br, top=wool, wide=1.06, size=1.03); g = minigun(M); finish(h); return h, dict(kind='hip', parts=list(g), grip=(-2.75, 0, -1.72), top=(.05, 0, 1.95), muzzle=8.3)
def under(s, m, lo, hi):
    """the ribs and back muscles wear the shirt's cloth themselves: the straight cut at the sleeve leaves a gap in the armpit"""
    o = bpy.data.objects['body']; me = o.data; G = {g.index: g.name for g in o.vertex_groups}; arm = ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal', 'hand'); me.materials.append(m); k = len(me.materials) - 1; w = []
    for v in me.vertices: t = sum(g.weight for g in v.groups) or 1; w.append(sum(g.weight for g in v.groups if G[g.group].startswith(arm)) / t)
    for f in me.polygons:
        z = sum(me.vertices[i].co.z for i in f.vertices) / len(f.vertices)
        if s.z(lo) < z < s.z(hi) and sum(w[i] for i in f.vertices) / len(f.vertices) < .55: f.material_index = k
    me.update()
def yastreb(team):
    TT = slim(MAN(.75, .15), .55); [TT.pop(q, 0) for q in ('nose/nose-hump-incr', 'nose/nose-scale-depth-incr', 'head/head-square', 'nose/nose-width2-incr')]; TT.update({'head/head-oval': .8, 'nose/nose-curve-convex': .7, 'nose/nose-point-down': .9, 'nose/nose-scale-horiz-decr': .3, 'chin/chin-width-incr': .35, 'expression/units/caucasian/eye-@-slit': .35, 'cheek/*-cheek-volume-decr': 1.0, 'head/head-age-incr': .55})
    h = start(TT, skinm((.56, .32, .215), (.70, .43, .30)), .9); face(h, dict(style='buzz', stub=.55, scalp=.8, hair=((.05, .028, .016), (.13, .075, .045)), brow=((.02, .012, .008), (.06, .035, .02)), iris=(.30, .20, .08))); M = teamlook(palette(team), team); s = Wear(h, M); sl = cloth('slate', (.075, .092, .112), 40, var=.25); ol = cloth('olivep', (.175, .155, .095), 45, var=.25); lt = leather('lt', (.10, .055, .03)); pl = metal('plate', (.085, .098, .110), rough=.5, scratch=.8)
    s.shirt(sl, 10.2, .9, .10, 0, 16.0, .6, sleeves=.30, th=.07); s.collar(sl, 15.45, 16.35, 172, .20, .18)
    for sd in 'RL': s.pauldron(sd, [(-.95, .55, 96, .18, .13, M['team'])], pl); s.bracer(sd, lt, None, span=(.42, .92)); s.handwear(sd, lt, None, bare=('finger1-3', 'finger2-2', 'finger2-3', 'finger3-2', 'finger3-3', 'finger4-2', 'finger4-3', 'finger5-2', 'finger5-3'))
    s.sash(lt, .46, .42, ml=-1); s.belt(lt, lt, [(-96, .85, 1.0, lt)], .24); s.legs(ol); s.feet('field', M, m=cloth('suede', (.060, .058, .055), 20, var=.3), lace=cloth('lace', (.30, .27, .20), 10), top=lt, wide=.95, size=.98)
    b0 = Vector((-1.75, 1.55 * s.k, s.z(8.6))); d = Vector((-.30, .30, 1)).normalized(); L = [orient(lathe([(0, .40), (.1, .50), (3.2, .58), (3.45, .62), (3.5, .58), (3.4, .48), (2.9, .46)], lt, 'Z', 28, cap=False), b0, d, up=(0, -1, 0)), orient(lathe([(0, .001), (0, .44)], M['black'], 'Z', 20, cap=False), b0 + d * .1, d, up=(0, -1, 0))]
    for i in range(5): t = i * 2 * math.pi / 5; ar = arrow(M); ar.matrix_world = Matrix.Translation(b0 + d * (4.6 + .14 * (i % 3)) + Vector((.22 * math.cos(t), .22 * math.sin(t), 0))) @ (-d).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((.68, 1, 1, 1)); L.append(ar)
    s.add(join(L, 'quiver'), s.st); W = bow2(M); W.update(kind='bow', arrow=arrow(M)); finish(h); under(s, sl, 10.2, 15.2); wire = metal('wire', (.80, .80, .77), rough=.3)
    def after(h): a, b = (W['at'](q) for q in W['cams']); n = W['nock']; tap(h, [tube([a, a.lerp(n, .5), n], .032, wire, 3), tube([b, b.lerp(n, .5), n], .032, wire, 3)])
    h.after = after; return h, W
def maskmat():
    m = Mat('mask'); g = m.n('SeparateXYZ'); m.put(g.inputs[0], m.coord()); X, Y, Zc = g.outputs; wv = m.math('MULTIPLY', m.math('SINE', m.math('MULTIPLY', m.math('ABSOLUTE', X), 5.2)), .17); v = m.math('ADD', m.math('ADD', Zc, wv), m.math('MULTIPLY', m.math('ABSOLUTE', X), -.75)); st = m.math('SINE', m.math('MULTIPLY', v, 10.2)); n = m.noise(6, 6, .7); ed = m.rng(st, -.06, .06); c = m.mix(ed, (.78, .73, .62), (.52, .030, .018)); grain = m.noise(4, 6, .6, m.map((6, 6, .8))); c = m.mix(m.rng(grain, .3, .75, 0, .35), c, (.20, .10, .05)); chip = m.rng(m.math('ADD', m.math('MULTIPLY', m.edge(.06, .015, .16), 1.1), m.math('SUBTRACT', n, .64)), .34, .46); c = m.mix(chip, c, (.30, .17, .085)); a = m.ao(.7, .2, .9); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, a), .85), c, (.06, .025, .015)); return m.set(col=c, rough=.48, coat=.25, coatr=.3, nrm=m.bump(grain, .12, .02))
def kuker(team):
    h = start(T, skinm((.045, .026, .015), (.055, .032, .018)), .3); face(h, dict(style='mask', stub=1)); M = teamlook(palette(team), team); s = Wear(h, M); base = cloth('furbase', (.055, .030, .016), 12); fa = hairmat('shag', (.085, .042, .018), (.30, .165, .075), .6); fb = hairmat('shagl', (.38, .27, .15), (.62, .48, .30), .6); lt = leather('lt', (.12, .06, .03)); V = h.V; E, q = h.E, h.s
    j = s.shirt(base, 9.8, 1.5, .24, 0, 16.6, .3); p = s.legs(base, 3.3); h.fleece += [('shag', j, fa, 1.0, 64), ('shag', j, fb, .95, 5), ('shag', p, fa, .85, 60), ('shag', p, fb, .8, 5)]
    # the mane covers everything but the face
    hood = shell(h, lambda v: v[2] > E.z - 3.1 * q and abs(v[0]) < 1.9 and not (v[1] < E.y + .95 * q and v[2] < E.z + 1.75 * q), .20, base, 'hood', 1, .05, 4); h.skinned(hood); h.fleece += [('shag', hood, fa, .95, 190), ('shag', hood, fb, .9, 14)]
    # the mask
    from kmask import carve
    o, brows, beard, crest = carve(h, M, fb, base); s.add(o, 'head')
    for b in brows: s.add(b, 'head'); h.fleece += [('shag', b, fb, .42, 420), ('shag', b, fa, .36, 160)]
    s.add(crest, 'head'); h.fleece += [('shag', crest, fa, .85, 520), ('shag', crest, fb, .8, 40)]; goat = hairmat('goat', (.50, .42, .30), (.86, .78, .62), .6); s.add(beard, 'head'); h.fleece += [('shag', beard, goat, 2.6, 560)]
    hm = metal('horn', (.095, .062, .040), wear=(.42, .32, .20), rough=.42, metalness=0, scratch=.7)
    for g in (-1, 1):
        N_ = 70; P = []; 
        for i in range(N_): t = i / (N_ - 1); a = 1.05 + 2.1 * t; P.append(Vector((g * (.95 * q + .95 * math.sin(t * 2.2) * (1 - .35 * t)), E.y + 1.25 * q + .95 * math.sin(t * 3.0) - 1.0 * t * t, E.z + 1.35 * q + 2.7 * t - .25 * t * t)))
        Vv = []; Ff = []; sg_ = 20
        for i, p_ in enumerate(P):
            t = i / (N_ - 1); tn = (P[min(N_ - 1, i + 1)] - P[max(0, i - 1)]).normalized(); x_ = tn.cross(Vector((0, 1, 0))).normalized(); y_ = tn.cross(x_); r0 = .54 * (1 - t) ** .72 + .035
            for k_ in range(sg_): a = 2 * math.pi * k_ / sg_; r_ = r0 * (1 + .20 * (1 - .6 * t) * (abs(math.sin(t * 26 + g * a * .5)) - .5)); Vv.append(p_ + (x_ * math.cos(a) + y_ * math.sin(a)) * r_)
        for i in range(N_ - 1):
            for k_ in range(sg_): Ff.append((i * sg_ + k_, i * sg_ + (k_ + 1) % sg_, (i + 1) * sg_ + (k_ + 1) % sg_, (i + 1) * sg_ + k_))
        o = mesh('horn', Vv, Ff + [tuple(range((N_ - 1) * sg_, N_ * sg_))], hm); fixn(o); d = (P[10] - P[6]).normalized(); bd = orient(lathe([(-.16, .50), (-.12, .55), (.12, .54), (.16, .48)], M['gold'], 'Z', 28), P[8], d, up=(0, 1, 0)); s.add(join([o, bd], 'horn'), 'head')
    s.sash(M['band'], .72, .60); s.belt(lt, lt, [], .66, z0=10.0, buckle=M['gold']); L = []
    for a in (-150, -124, -98, -72, -46, 46, 72, 98, 124, 150): p_, n = s.bu(a, .2); r_ = .30 + .12 * (round(abs(a) / 26) % 2); c = p_ + n * .20 - Vector((0, 0, .30)); L += [lathe([(-1.02, r_ * 1.28), (-.96, r_ * 1.34), (-.55, r_ * .96), (-.10, r_ * .74), (.04, r_ * .36), (.12, .02)], M['gold'], 'Z', 24, tuple(c)), lathe([(-1.14, .02), (-1.08, .10), (-.9, .10)], M['dark'], 'Z', 10, tuple(c), bv=0)]
    s.add(join(L, 'bells'), 'spine05'); L = []
    for g in (-1, 1): c = (g * .80, 2.35, s.z(13.6)); L += [lathe([(-1.9, .30), (-1.75, .62), (-1.5, .74), (1.4, .74), (1.65, .62), (1.8, .30), (1.95, .2)], M['team'], 'Z', 36, c), lathe([(-.75, .77), (-.50, .77)], M['dark'], 'Z', 36, c), lathe([(.65, .77), (.90, .77)], M['dark'], 'Z', 36, c), lathe([(1.9, .1), (2.15, .1), (2.15, .24), (2.28, .24)], M['brass'], 'Z', 14, c)]
    s.add(join(L, 'tanks'), s.st)
    for sd in 'RL': s.bracer(sd, M['black'], None, None, .12, (.62, .95)); s.handwear(sd, M['black'], None)
    s.feet('tsarvul', M, m=lt, wool=cloth('navoi', (.62, .58, .48), 26, var=.12), cord=cloth('cord', (.05, .035, .025), 10)); W = flamer(M); W.update(kind='hip', out=.55); finish(h)
    def after(h): a = W['at'](W['hose']); m_ = h.pb('spine02').matrix @ h.rig.data.bones['spine02'].matrix_local.inverted(); b = m_ @ Vector((-.80, 2.35, s.z(11.8))); tap(h, [tube([b, b + Vector((-.5, .5, -.9)), (a + b) / 2 + Vector((-.6, .5, -1.0)), a + Vector((0, .8, -.1)), a], .13, M['rubber'], 5)])
    h.after = after; return h, W
def cap_shades_chain(h, s, M):
    E, q = h.E, h.s; hF = [f for f in h.G['body'] if h.V[f[0]][2] > E.z - 3 * q]; B = tree(h, 0, hF); C = Frame(E + Vector((0, 1.05 * q, 0)), (0, 0, 1), (0, -1, 0)); cm = leather('capm', (.035, .032, .031), .45); L = [plate(B, C, [(.92 * q, -180, 180), (1.32 * q, -180, 180)], .05, .16, cm, 48, 4, 4, .04, closed=True)[0]]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); o = bpy.context.object; o.data.materials.append(cm); o.scale = (1.72 * q, 2.05 * q, .60 * q); o.location = E + Vector((0, .82 * q, 1.62 * q)); o.rotation_euler = (.14, 0, 0); o.data.shade_smooth(); L += [o, lathe([(0, .14), (.06, .12), (.09, .02)], cm, 'Z', 12, tuple(E + Vector((0, 1.05 * q, 2.22 * q))))]
    out = [(1.28 * q * math.cos(a), -.62 * q - 1.0 * q * math.sin(a)) for a in np.linspace(0, math.pi, 24)]; n_ = len(out); vz = mesh('visor', [(E.x + x, E.y + y + .30 * q, E.z + (1.02 - .22 * max(0, -y / q - .6)) * q + dz) for dz in (0, .07) for x, y in out], [tuple(range(n_)), tuple(range(2 * n_ - 1, n_ - 1, -1))] + [(i, (i + 1) % n_, (i + 1) % n_ + n_, i + n_) for i in range(n_)], cm); fixn(vz); bevel(vz, .025, 2, .8); L.append(vz); s.add(join(L, 'cap'), 'head')
    lens = Mat('lens').set(col=(.012, .010, .008), rough=.06, coat=1, spec=.9); L = []; fy = min(h.V[i][1] for f in hF for i in f if abs(h.V[i][2] - E.z) < .5 * q and .3 * q < abs(h.V[i][0]) < .7 * q)
    for g in (-1, 1):
        A = [(-.36, .20), (.30, .24), (.40, .02), (.22, -.38), (-.08, -.46), (-.34, -.22)]; A = [(x, z) if g > 0 else (-x, z) for x, z in A]; c = Vector((E.x + g * .52 * q, fy - .06, E.z - .02 * q)); L += [prism([(x * q * 1.02, z * q * 1.02) for x, z in A], .05, lens, tuple(c), (.06, 0, g * .20), bv=.02), tube([tuple(c + Vector((x * q * 1.06, -.02 + g * x * .20 * q, z * q * 1.06))) for x, z in A], .028, M['gold'], 3, cyc=True), tube([tuple(E + Vector((g * .92 * q, fy - E.y + .05, .10 * q))), tuple(E + Vector((g * 1.22 * q, .35 * q, .12 * q))), tuple(E + Vector((g * 1.26 * q, 1.05 * q, .06 * q)))], .03, M['gold'], 3)]
    L.append(tube([tuple(E + Vector((-.18 * q, fy - E.y - .05, .10 * q))), tuple(E + Vector((0, fy - E.y - .12, .15 * q))), tuple(E + Vector((.18 * q, fy - E.y - .05, .10 * q)))], .026, M['gold'], 3)); s.add(join(L, 'shades'), 'head')
    L = []; P = [(-.95, 15.55), (-.70, 15.0), (-.32, 14.45), (0, 14.2), (.32, 14.45), (.70, 15.0), (.95, 15.55)]; Q = [Vector((x * s.k, (s.T.ray_cast(Vector((x * s.k, -8, s.z(z))), Vector((0, 1, 0)))[0] or Vector((0, -1.5, 0))).y - .16, s.z(z))) for x, z in P]
    for i in range(6):
        for t in np.linspace(0, 1, 5)[:-1]: p_ = Q[i].lerp(Q[i + 1], t); d = Q[i + 1] - Q[i]; bpy.ops.mesh.primitive_torus_add(major_radius=.10, minor_radius=.035, major_segments=14, minor_segments=6, location=p_); o = bpy.context.object; o.rotation_euler = d.to_track_quat('X', 'Y' if int(t * 4) % 2 else 'Z').to_euler(); o.scale = (1.35, 1, 1); o.data.materials.append(M['gold']); o.data.shade_smooth(); L.append(o)
    L.append(orient(lathe([(0, .28), (.06, .28), (.10, .20), (.08, .16), (.10, .02)], M['gold'], 'Z', 24), Q[3] + Vector((0, -.04, -.28)), (0, -1, .15))); s.add(join(L, 'chain'), s.st)
def panela(team):
    TT = slim(MAN(.55, .30), .28); TT['stomach/stomach-pregnant-incr'] = .22; [TT.pop(q, 0) for q in ('cheek/*-cheek-volume-decr', 'cheek/*-cheek-inner-decr', 'nose/nose-hump-incr', 'head/head-rectangular')]; TT.update({'head/head-round': .7, 'cheek/*-cheek-volume-incr': .6, 'nose/nose-volume-incr': .9, 'nose/nose-scale-horiz-incr': .9, 'neck/neck-double-incr': .6, 'head/head-fat-incr': .35, 'chin/chin-cleft-incr': 1.0})
    TT.update({'head/head-age-incr': 0, 'head/head-age-decr': .75, 'eyes/*-eye-bag-incr': 0, 'neck/neck-double-incr': .1, 'head/head-fat-incr': .08, 'cheek/*-cheek-volume-incr': .25, 'nose/nose-volume-incr': .35, 'nose/nose-scale-horiz-incr': .45, 'nose/nose-width2-incr': .2, 'ears/*-ear-scale-incr': .25, 'eyebrows/eyebrows-trans-down': .4, 'mouth/mouth-angles-down': .2})
    h = start(TT, skin_real((.56, .325, .225), (.70, .44, .32), (.66, .23, .17), (.15, .115, .10)), .4); face_real(h, dict(iris=(.20, .13, .07), hair=((.014, .010, .008), (.07, .045, .03)), cap=True, clean=True)); M = teamlook(palette(team), team); s = Wear(h, M); navy = linestripe('navy', (.030, .046, .105), (.76, .76, .72)); rib = cloth('rib', (.024, .036, .085), 60, var=.15); wh = cloth('tee', (.62, .60, .55), 30, var=.1)
    s.shirt(wh, 10.3, .9, .05, 0, 16.0, .3, sleeves=.2, th=.04); s.shirt(navy, 10.35, .75, .15, (.30, .95), 16.1, .9, stripes=True, puff=.05); s.collar(rib, 15.55, 16.35, 150, .20, .12); s.hem(rib, 10.05, 10.45, .22, .12); s.legs(navy, 1.15, 1.05, 1., stripes=True); s.feet('chunky', M, m=cloth('mesh', (.62, .61, .57), 34, var=.12), grey=leather('grl', (.30, .31, .33), .5), sole=cloth('snks', (.78, .77, .73), 8, var=.05), dark=M['black'], accent=M['band'], lace=cloth('snkl', (.75, .74, .70), 10), line=rib)
    for sd in 'RL': s.cuff(sd, rib, .74, .86, .20, .09, .03)
    armband(s, 'R', M['band'], .27, .56, .62); armband(s, 'L', M['band'], .27, .56, .62); cap_shades_chain(h, s, M); W = shotgun(M); W.update(kind='shoulder', drop=.52, cheek=.66, tw=1.12, fore=(2.65, 0, -.40), elbow=(-.80, .55, -.70), idx=(8, 34, 28)); finish(h); return h, W
def iskra(team):
    # a petite grown woman: small frame, tiny waist, full hips and chest, a cute face
    FI = dict(FE); MD = 'macrodetails/'; FI.update({MD + 'universal-female-young-averagemuscle-averageweight': .15, MD + 'universal-female-young-averagemuscle-minweight': .85, MD + 'height/female-young-averagemuscle-averageweight-minheight': .10, MD + 'universal-female-young-maxmuscle-averageweight': 0, MD + 'height/female-young-averagemuscle-averageweight-maxheight': 0, 'armslegs/upperlegs-height-incr': .55, 'armslegs/lowerlegs-height-incr': .55,
        'breast/female-young-averagemuscle-averageweight-averagecup-maxfirmness': .15, 'breast/female-young-averagemuscle-averageweight-maxcup-maxfirmness': .85, 'torso/torso-scale-horiz-decr': .7, 'torso/torso-scale-depth-decr': .25, 'torso/torso-vshape-decr': .3, 'measure/measure-waist-circ-decr': 1.0, 'stomach/stomach-tone-incr': .3, 'hip/hip-scale-horiz-incr': .40, 'hip/hip-scale-depth-incr': .30, 'buttocks/buttocks-volume-incr': 1.45, 'armslegs/*-upperleg-fat-incr': 0, 'armslegs/*-upperleg-muscle-incr': .1, 'armslegs/*-upperarm-fat-decr': .5, 'armslegs/*-lowerarm-fat-decr': .4, 'armslegs/*-foot-scale-incr': 0, 'armslegs/*-hand-scale-incr': .15,
        'head/head-round': .3, 'head/head-scale-horiz-incr': 0, 'head/head-scale-depth-incr': 0, 'head/head-scale-vert-incr': 0, 'head/head-oval': .3, 'eyes/*-eye-scale-incr': 1.55, 'eyes/*-eye-bag-decr': .8, 'eyes/*-eye-height2-incr': .8, 'nose/nose-scale-horiz-decr': .6, 'nose/nose-scale-depth-decr': .5, 'nose/nose-scale-vert-decr': .35, 'nose/nose-point-up': .5, 'mouth/mouth-lowerlip-volume-incr': 1.2, 'mouth/mouth-upperlip-volume-incr': 1.1, 'mouth/mouth-angles-up': .7, 'cheek/*-cheek-volume-incr': .55, 'cheek/*-cheek-inner-decr': 0, 'cheek/*-cheek-bones-incr': .55, 'chin/chin-triangle': .7, 'expression/units/caucasian/eyebrows-@-down': .10})
    h = start(FI, skinm((.84, .53, .40), (.95, .68, .55), red=(.90, .30, .24), lips=(.52, .07, .07)), .35); face(h, dict(fem=1, th=.055, style='curls', stub=0, scalp=.9, hair=((.36, .055, .008), (.85, .22, .03)), brow=((.14, .035, .01), (.30, .09, .03)), iris=(.20, .85, .42))); M = teamlook(palette(team), team); s = Wear(h, M); E, q = h.E, h.s; yel = cloth('yel', (.66, .37, .035), 40, var=.14); rib = cloth('rib', (.035, .034, .036), 60, var=.2); blk = cloth('blk', (.050, .050, .058), 40, var=.3)
    wht = cloth('wtop', (.78, .76, .72), 50, var=.08); jean = cloth('jean', (.215, .335, .50), 70, var=.30); cream = leather('cream', (.80, .78, .73), .4)
    s.shirt(wht, 11.75, .9, .05, 0, 15.2, .3, sleeves=.2, th=.04); s.shirt(yel, 12.45, 1.15, .10, (.70, 1.05), 15.45, .6, puff=.03); s.collar(yel, 15.05, 16.15, 142, .22, .14); s.hem(yel, 12.35, 12.70, .18, .11); s.legs(jean, .92, .30, .30, top=11.95, flare=.50)
    s.feet('sneaker', M, m=cream, sole=cloth('snks', (.86, .85, .81), 8, var=.05), lace=yel, line=yel, size=.9, wide=.9)
    for sd in 'RL': s.cuff(sd, yel, .60, .70, .14, .10, .04)
    armband(s, 'R', M['band'], .25, .54, .60); armband(s, 'L', M['band'], .25, .54, .60)
    hF = [f for f in h.G['body'] if h.V[f[0]][2] > E.z - 3 * q]; B = tree(h, .13, hF); C = Frame(E + Vector((0, 1.05 * q, 0)), (0, 0, 1), (0, -1, 0)); st, _ = strap(B, [(C.at(1.18 * q - .25 * q * (1 - math.cos(a))), C.dir(a)) for a in N8], .24, M['black'], .06, .05, True, 60, 4); L = [st]
    for g in (-1, 1): hit = B.ray_cast(E + Vector((g * .46 * q, -4, 1.22 * q)), Vector((0, 1, 0)))[0]; n = Vector((g * .22, -1, .34)); L += [orient(lathe([(0, .36 * q), (.10, .44 * q), (.30, .42 * q), (.34, .33 * q)], M['dark'], 'Z', 28, cap=False), hit, n), orient(lathe([(.28, .001), (.28, .34 * q)], M['cyan'], 'Z', 24, bv=0, cap=False), hit, n), orient(lathe([(.30, .345 * q), (.36, .40 * q), (.38, .34 * q)], M['brass'], 'Z', 28, cap=False), hit, n)]
    s.add(join(L, 'goggles'), 'head'); W = smg2({**M, 'dark': metal('gcream', (.74, .71, .64), wear=(.45, .43, .40), rough=.35, paint=True, scratch=.5)}, M['cyan']); W.update(kind='shoulder', scale=.78, drop=.34, tw=.62, cheek=.50, idx=(8, 36, 30)); finish(h); return h, W
def slim_skirt(h, s, m, top=12.0, hem=3.0, slit=8.7, at=-62):
    """a long knit skirt: wraps hips and legs like stretched cloth, with one slit over the thigh. It follows both legs"""
    from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter
    ids = sorted({i for f in pick(h, ('upperleg', 'lowerleg', 'pelvis', 'root', 'spine05', 'spine04')) for i in f}); V = h.V[ids]; ni, nj = 180, 96; Z = np.linspace(s.z(top), s.z(hem), nj); A = np.zeros((nj, ni, 3)); R_ = np.zeros((nj, ni)); cy = np.zeros(nj); T_ = np.zeros((nj, ni))
    for j, z in enumerate(Z):
        P = V[np.abs(V[:, 2] - z) < (.13 if z > s.z(9.8) else .26)][:, :2]; cy[j] = (P[:, 1].max() + P[:, 1].min()) / 2
        q = P[ConvexHull(P).vertices] - (0, cy[j]); g = np.clip((s.z(slit) - z) / (s.z(slit) - s.z(hem)), 0, 1); hf = 40 * g ** .7
        for i in range(ni):
            t = math.radians(at + hf + (360 - 2 * hf) * i / (ni - 1)); T_[j, i] = t; d = np.array((math.sin(t), -math.cos(t))); best = .1
            for k in range(len(q)):
                p0, p1 = q[k], q[(k + 1) % len(q)]; e = p1 - p0; det = d[0] * -e[1] + d[1] * e[0]
                if abs(det) > 1e-9:
                    r = (p0[0] * -e[1] + p0[1] * e[0]) / det; u = (d[0] * p0[1] - d[1] * p0[0]) / det
                    if r > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, r)
            R_[j, i] = best
    up = int(np.sum(Z > s.z(slit))); Rw = gaussian_filter(R_[:, :-1], (1.6, 4), mode=('nearest', 'wrap')); Rw = np.concatenate([Rw, Rw[:, :1]], 1); bl = np.clip((up + 2 - np.arange(nj)) / 6., 0, 1)[:, None]; R_ = Rw * bl + gaussian_filter(R_, (1.6, 4), mode='nearest') * (1 - bl); cy = gaussian_filter(cy, 4); Vv = []
    for j, z in enumerate(Z):
        t = j / (nj - 1)
        for i in range(ni):
            a = T_[j, i]; r = R_[j, i] + .035 + .05 * t ** 2 + .7 * t * (.045 * math.sin(a * 9 + t * 2.5) + .03 * math.sin(a * 15 - t * 4)) + .025 * math.sin(a * 3 + t * 16) * math.exp(-((t - .18) / .16) ** 2); Vv.append((math.sin(a) * r, cy[j] - math.cos(a) * r, z))
    o = mesh('skirt', Vv, [(j * ni + i, j * ni + i + 1, (j + 1) * ni + i + 1, (j + 1) * ni + i) for j in range(nj - 1) for i in range(ni - 1)], m); fixn(o); h.weightlike(o)
    n = len(o.vertex_groups); W = np.zeros((nj * ni, n), np.float32)
    for v in o.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W = W.reshape(nj, ni, n); up = int(np.sum(Z > s.z(slit))); Ww = gaussian_filter(W[:, :-1], (3, 13, 0), mode=('nearest', 'wrap', 'nearest')); Ww = np.concatenate([Ww, Ww[:, :1]], 1); W = gaussian_filter(W, (3, 13, 0), mode='nearest'); bl = np.clip((up - np.arange(nj)) / 8., 0, 1)[:, None, None]; W = (Ww * bl + W * (1 - bl)).reshape(-1, n); W /= W.sum(1, keepdims=True) + 1e-9
    for g in o.vertex_groups:
        for k in np.nonzero(W[:, g.index] > .004)[0]: g.add([int(k)], float(W[k, g.index]), 'REPLACE')
    mod(o, 'WELD', merge_threshold=.006); mod(o, 'SMOOTH', factor=.5, iterations=18); mod(o, 'SOLIDIFY', thickness=.06, offset=1); mod(o, 'BEVEL', width=.02, segments=2, limit_method='ANGLE', angle_limit=.9); return o
def fitted_top(h, s, m, lo=12.74, hi=14.60, A=.86, th0=31, sa=23, zm=13.70, up=.68, dn=.43):
    """a fitted knit top, sculpted as one clean form over the ribs, with a soft rope twist along its lower edge"""
    from scipy.ndimage import gaussian_filter
    ids = sorted({i for f in pick(h, TORSO) for i in f if abs(h.V[i][0]) < 1.6 * s.k}); V = h.V[ids]; ni, nj = 220, 90
    def ring(z): P = V[np.abs(V[:, 2] - s.z(z)) < .16]; return np.abs(P[:, 0]).max(), P[:, 1].min(), P[:, 1].max()
    zs = np.linspace(lo, hi, 9); Rg = [ring(z) for z in zs]; fy0 = Rg[0][1]; rx = np.array([q[0] for q in Rg]); rb = np.array([q[2] for q in Rg]); rf = np.linspace(-Rg[0][1], -ring(hi + .15)[1] , 9)
    def R(t, z):
        a = np.interp(z, zs, np.minimum(rx, rx[0] * 1.13)); f = np.interp(z, zs, np.minimum(rf, rf[0] * 1.15)); b = np.interp(z, zs, rb); y = f if math.cos(t) > 0 else b; r = 1 / (abs(math.sin(t) / a) ** 2.3 + abs(math.cos(t) / y) ** 2.3) ** (1 / 2.3); d = math.degrees((t + math.pi) % (2 * math.pi) - math.pi)
        dz = z - zm; pz = math.exp(-(dz / (up if dz > 0 else dn)) ** 2); return r + A * s.k * pz * sum(math.exp(-(abs(d - g * th0) / sa) ** 2.2) for g in (-1, 1))
    Vv = []
    for j in range(nj):
        for i in range(ni):
            t = 2 * math.pi * i / ni; c = math.cos(t); d = math.degrees((t + math.pi) % (2 * math.pi) - math.pi); edge = hi - (.30 if c < 0 else .30 * (1 - max(0, c)) ) - .24 * math.exp(-(d / 15) ** 2) + .05 * math.exp(-((abs(d) - 34) / 12) ** 2); z = lo + (edge - lo) * j / (nj - 1); r = R(t, z) + .05; Vv.append((math.sin(t) * r, -math.cos(t) * r, s.z(z)))
    o = mesh('top', Vv, [(j * ni + i, j * ni + (i + 1) % ni, (j + 1) * ni + (i + 1) % ni, (j + 1) * ni + i) for j in range(nj - 1) for i in range(ni)], m); fixn(o); mod(o, 'SOLIDIFY', thickness=.05, offset=1); mod(o, 'BEVEL', width=.02, segments=2, limit_method='ANGLE', angle_limit=.9); s.add(o, s.st)
    for ph in (0, math.pi):
        P = []
        for k in range(260): t = 2 * math.pi * k / 260; r = R(t, lo) + .11 + .075 * math.cos(t * 15 + ph); P.append((math.sin(t) * r, -math.cos(t) * r, s.z(lo) + .075 * math.sin(t * 15 + ph)))
        s.add(join([tube(P, .098, m, 3, cyc=True)], 'twist'), s.st)
    for g in (-1, 1):  # thin straps up to the neck
        i0 = int(((g * 34) % 360) / 360 * ni); p0 = Vector(Vv[(nj - 2) * ni + i0]); P = [tuple(p0 + Vector((0, -.02, 0)))]
        for q_ in np.linspace(.12, 1, 12): x = p0.x * (1 - q_) + g * .60 * s.k * q_; z = p0.z * (1 - q_) + s.z(15.62) * q_; hit = s.T.ray_cast(Vector((x, -8, z)), Vector((0, 1, 0)))[0]; P.append((x, (hit.y if hit else p0.y) - .05, z))
        s.add(join([tube(P, .060, m, 4)], 'strapn'), s.st)
    return o
def samodiva(team):
    # a small, slender, pale woman in white: fitted short coat, light leggings, soft fur-topped boots, long loose moonlight hair
    MD = 'macrodetails/'; TT = dict(FE); TT.update({MD + 'universal-female-young-averagemuscle-averageweight': .35, MD + 'universal-female-young-averagemuscle-minweight': .55, MD + 'universal-female-young-maxmuscle-averageweight': .10, MD + 'height/female-young-averagemuscle-averageweight-maxheight': 0,
        'breast/female-young-averagemuscle-averageweight-averagecup-maxfirmness': 0, 'breast/female-young-averagemuscle-averageweight-maxcup-maxfirmness': .05, 'breast/breast-dist-decr': 1.0, 'breast/breast-point-decr': .5, 'breast/breast-trans-up': .5, 'breast/breast-volume-vert-up': .4, 'torso/torso-scale-horiz-decr': .6, 'torso/torso-scale-depth-decr': .2, 'measure/measure-waist-circ-decr': .6, 'stomach/stomach-tone-incr': .5, 'hip/hip-scale-horiz-incr': .12, 'hip/hip-scale-depth-incr': .10, 'buttocks/buttocks-volume-incr': 1.15, 'armslegs/upperlegs-height-incr': .45, 'armslegs/lowerlegs-height-incr': .50, 'armslegs/*-upperleg-muscle-incr': .15, 'armslegs/*-foot-scale-incr': 0, 'armslegs/*-hand-scale-incr': .1, 'armslegs/*-upperarm-fat-decr': .4, 'neck/neck-scale-vert-incr': .35,
        'head/head-oval': .8, 'head/head-scale-horiz-incr': 0, 'head/head-scale-depth-incr': 0, 'head/head-scale-vert-incr': 0, 'eyes/*-eye-scale-incr': 1.45, 'eyes/*-eye-corner2-up': .35, 'eyes/*-eye-height2-incr': .6, 'eyes/*-eye-bag-decr': .8, 'nose/nose-scale-horiz-decr': .7, 'nose/nose-scale-depth-decr': .35, 'nose/nose-point-up': .25, 'mouth/mouth-lowerlip-volume-incr': 1.1, 'mouth/mouth-upperlip-volume-incr': 1.0, 'mouth/mouth-angles-up': .8, 'cheek/*-cheek-bones-incr': .6, 'cheek/*-cheek-inner-decr': .1, 'cheek/*-cheek-volume-incr': .3, 'chin/chin-triangle': .8, 'expression/units/caucasian/eyebrows-@-down': 0})
    h = start(TT, skinm((.93, .68, .565), (.99, .80, .69), red=(.98, .36, .31), lips=(.80, .24, .24)), .35); face(h, dict(fem=1, th=.040, bt=.10, bz=.37, style='waves', sleek=1, lid=.04, locks=1100, stub=0, scalp=.0, hair=((1.0, .92, .76), (1.0, .99, .92)), brow=((.36, .26, .16), (.56, .43, .29)), iris=(.30, .72, 1.0))); M = teamlook(palette(team), team); s = Wear(h, M); E, q = h.E, h.s
    wh = cloth('knit', (.86, .84, .81), 60, var=.04, dirt=(.42, .40, .38)); lg = cloth('ink', (.030, .040, .066), 80, var=.06, dirt=(.03, .04, .066)); cr = leather('cr', (.78, .75, .69), .4); gold = M['gold']
    h.bare = 1.15; slim_skirt(h, s, wh); fitted_top(h, s, wh)
    clean = cloth('cleanw', (.86, .84, .80), 90, var=.03, dirt=(.40, .38, .35)); s.feet('sleek', M, m=clean, sole=clean, gold=gold, size=.80)
    for sd in 'RL': s.cuff(sd, gold, .90, .93, .05, .05, .02); armband(s, sd, M['band'], .035, .54, .34)
    N_ = [(-.62, 15.5), (-.50, 15.05), (-.28, 14.62), (0, 14.35), (.28, 14.62), (.50, 15.05), (.62, 15.5)]; Q = [Vector((x * s.k, (s.T.ray_cast(Vector((x * s.k, -8, s.z(z))), Vector((0, 1, 0)))[0] or Vector((0, -1.2, 0))).y - .10, s.z(z))) for x, z in N_]
    s.add(join([tube([tuple(p) for p in Q], .040, gold, 5), orient(lathe([(-.03, .13), (.03, .16), (.07, .10), (.09, .01)], gold, 'Z', 16), Q[3] + Vector((0, -.03, -.12)), (0, -1, 0))], 'chain'), s.st)
    W = sniper2(M, M['cyan']); W.update(kind='shoulder', scale=.80, drop=.0, tw=1.05, bob=-.10, stance=.74, cheek=.52, idx=(8, 34, 28), fore=(1.98, 0, -.42), elbow=(-.80, .55, -.55)); finish(h); return h, W
ALL = dict(borsuk=borsuk, yastreb=yastreb, kuker=kuker, panela=panela, iskra=iskra, samodiva=samodiva); OUT = os.path.dirname(os.path.abspath(__file__)) + '/out/'
if __name__ == '__main__':
    n = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else 'check'; t = time.time(); reset(); h, W = ALL[n](0); pose(h, W); print('ready', round(time.time() - t, 1), 'elbow/wrist bend/turn', h.rep, flush=True); studio((-1, -2, 10), 1.12, az=-72)
    if mode == 'check':
        camera((-1, -1.8, 10.0), -74, 4, 23.6, 720, 720); shoot(OUT + n + '_f.png', 10)
        for sd in 'RL': c = h.pb('finger3-1.' + sd).head; camera(c, -72, 6, 5.0, 420, 360); shoot(OUT + n + '_' + sd + '.png', 8)
        camera((-.8, h.E.y - .3, h.pb('head').head.z + .25), -50, 3, 4.2 if n != 'kuker' else 7.6, 720, 720); shoot(OUT + n + '_head.png', 10)
    if mode == 'final':
        camera((-1, -1.8, 10.0), -68, 4, 23.0, 1300, 1300); shoot(OUT + n + '_big.png', 40); camera((-.8, h.E.y - .6, h.pb('head').head.z - .9), -52, 4, 7.4, 1000, 1000); shoot(OUT + n + '_c.png', 28)
    if mode == 'one': camera((-1, -1.8, 9.9), -76, 3, 24.5, 760, 760); shoot(OUT + n + '_one.png', 10)
    if mode == 'hands':
        if n in ('panela', 'iskra', 'samodiva'): camera((-.8, h.E.y - .3, h.pb('head').head.z + .15), -76, 3, 5.4, 520, 460); shoot(OUT + n + '_head.png', 8)
        if n == 'kuker': camera((-.8, h.E.y - .3, h.pb('head').head.z + .25), -76, 3, 7.0, 640, 640); shoot(OUT + n + '_head.png', 10); camera((-1, -1.8, 9.9), -76, 3, 24.5, 760, 760); shoot(OUT + n + '_one.png', 10); sys.exit()
        for sd in 'RL': c = h.pb('finger3-1.' + sd).head; camera(c, -76, 3, 5.4, 520, 460); shoot(OUT + n + '_' + sd + '.png', 8)
        camera((-1, -1.8, 9.9), -76, 3, 24.5, 520, 520); shoot(OUT + n + '_one.png', 6)
    if mode == 'mid': camera((-.4, -1.2, 12.6), -60, 4, 8.6, 700, 700); shoot(OUT + n + '_mid.png', 14); camera((-1, -1.8, 9.9), -76, 3, 24.5, 960, 960); shoot(OUT + n + '_one.png', 12)
    if mode == 'feet': camera((-.6, -1.2, 1.4), -76, 6, 8.5, 760, 420); shoot(OUT + n + '_feet.png', 8)
    if mode in ('hands', 'feet') and n in ('panela', 'iskra', 'samodiva'): camera((-.8, h.E.y - .3, h.pb('head').head.z + .15), -62, 3, 5.0, 520, 460); shoot(OUT + n + '_head.png', 8)
    if mode == 'close': camera((-.8, h.E.y - .6, h.pb('head').head.z - .9), -52, 4, 7.4, 900, 900); shoot(OUT + n + '_c.png', 16)
    if mode == 'up':
        camera((-1, -1.8, 9.9), -76, 3, 24.5, 460, 460)
        for i in (8, 7, 6, 5): pose(h, W, pitch=float(np.linspace(-.8, .8, 9)[i]), spin=i * .3); shoot(OUT + f'mv/{n}_a{i:02d}.png', 8)
    if mode == 'move':
        os.makedirs(OUT + 'mv', exist_ok=True); camera((-1, -1.8, 9.9), -76, 3, 24.5, 460, 460)
        for i in range(14): pose(h, W, ph=i / 14, spin=i * .22); shoot(OUT + f'mv/{n}_r{i:02d}.png', 8)
        for i, p in enumerate(np.linspace(-.8, .8, 9)): pose(h, W, pitch=float(p), spin=i * .3); shoot(OUT + f'mv/{n}_a{i:02d}.png', 8)
