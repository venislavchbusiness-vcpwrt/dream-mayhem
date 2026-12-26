from lib import *
import lib
def skin():
    m = Mat('skin'); n1 = m.noise(1.3, 6, .6); n2 = m.noise(22, 5, .65); pore = m.voro(60, 'F1')
    c = m.mix(m.rng(n1, .3, .7), (.68, .43, .325), (.82, .56, .44)); c = m.mix(m.math('MULTIPLY', m.attr('red'), .6), c, (.72, .25, .19)); c = m.mix(m.math('MULTIPLY', m.attr('stub'), m.rng(n2, .3, .6, .45, .85)), c, (.30, .22, .20)); a = m.ao(.5, .3, .95); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, a), .6), c, (.36, .14, .10))
    dirt = m.math('MULTIPLY', m.rng(m.noise(2.6, 8, .7), .56, .72), .4); c = m.mix(dirt, c, (.07, .045, .03)); c = m.mix(m.rng(m.voro(9, 'F1'), .0, .16, .35, 0), c, (.55, .28, .20)); wr = m.noise(2.2, 4, .5, m.map((1, 1, 5)))
    return m.set(col=c, rough=m.rng(n2, .3, .7, .36, .55), sss=.12, sssc=.12, spec=.55, nrm=m.bump(m.math('ADD', m.math('ADD', m.math('MULTIPLY', pore, .9), m.math('MULTIPLY', n2, 1.3)), m.math('ADD', m.math('MULTIPLY', wr, 1.2), m.math('MULTIPLY', m.attr('scar'), -2.5))), .34, .022))
M = 'macrodetails/'
T = {M + 'caucasian-male-young': 1, M + 'universal-male-young-maxmuscle-averageweight': .5, M + 'universal-male-young-maxmuscle-maxweight': .62, M + 'proportions/male-young-maxmuscle-maxweight-idealproportions': .7, M + 'height/male-young-maxmuscle-maxweight-maxheight': .25,
     'torso/torso-vshape-incr': .9, 'torso/torso-muscle-dorsi-incr': 1, 'torso/torso-muscle-pectoral-incr': 1, 'torso/torso-scale-horiz-incr': .45, 'torso/torso-scale-depth-incr': .35, 'armslegs/*-upperarm-shoulder-muscle-incr': 1.2, 'armslegs/*-upperarm-muscle-incr': 1.3, 'armslegs/*-lowerarm-muscle-incr': 1.4, 'armslegs/*-lowerarm-scale-horiz-incr': .5, 'armslegs/*-lowerarm-scale-depth-incr': .5, 'armslegs/*-upperarm-scale-depth-incr': .4, 'armslegs/*-hand-scale-incr': 1.1, 'armslegs/*-foot-scale-incr': 1.6,
     'head/head-scale-horiz-incr': .5, 'head/head-scale-depth-incr': .5, 'head/head-scale-vert-incr': .5, 'neck/neck-scale-horiz-incr': 1.1, 'neck/neck-scale-depth-incr': .8, 'armslegs/*-upperleg-muscle-incr': .8, 'armslegs/*-lowerleg-muscle-incr': .7,
     'chin/chin-width-incr': .9, 'chin/chin-bones-incr': .8, 'chin/chin-prominent-incr': 1.0, 'chin/chin-height-incr': .3, 'chin/chin-cleft-incr': .5, 'head/head-rectangular': .6, 'head/head-square': .5, 'cheek/*-cheek-bones-incr': .8, 'cheek/*-cheek-inner-decr': .6, 'cheek/*-cheek-volume-decr': .5, 'forehead/forehead-trans-forward': .35, 'eyebrows/eyebrows-trans-forward': .8, 'eyebrows/eyebrows-trans-down': .6, 'eyebrows/eyebrows-angle-down': .5,
     'nose/nose-hump-incr': 1.1, 'nose/nose-point-down': .5, 'ears/*-ear-scale-incr': .6, 'nose/nose-scale-horiz-incr': .4, 'nose/nose-scale-depth-incr': .9, 'nose/nose-width2-incr': .6, 'expression/units/caucasian/eyebrows-@-down': .8, 'expression/units/caucasian/eye-@-slit': .15, 'expression/units/caucasian/mouth-compression': .4, 'expression/units/caucasian/nose-compression': .3, 'mouth/mouth-angles-down': .5, 'eyes/*-eye-bag-incr': .5, 'head/head-age-incr': .35}
def eye(h, side, gaze, iris):
    c = Vector(h.J['eye.%s____head' % side]); ids = np.unique(np.array(h.G['helper-%s-eye' % side.lower()])); P = h.V[ids]; c = Vector((P.max(0) + P.min(0)) / 2); r = float((P[:, 0].max() - P[:, 0].min()) / 2) * .985
    m = Mat('eye' + side); g = m.n('SeparateXYZ'); m.put(g.inputs[0], m.coord()); ang = m.math('DIVIDE', m.math('MULTIPLY', g.outputs[1], -1), r); n = m.noise(9 / r * .3, 6, .7, dist=2)
    col = m.ramp(ang, (0, (.42, .33, .29)), (.70, (.72, .66, .62)), (.84, (.78, .72, .68)), (.868, (.03, .025, .022)), (.89, iris), (.945, tuple(q * .45 for q in iris)), (.955, (.003, .003, .003))); mt = m.set(col=col, rough=.12, coat=1, coatr=.02, spec=.6)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=r, location=c); o = bpy.context.object; o.data.shade_smooth(); o.data.materials.append(mt); o.rotation_euler = gaze; h.r = r; return o, c
def curl(p, n, d, L, k, bend, rnd, wild=.1, seg=8, g=0):
    """one hair: starts along n, turns into d"""
    P = [p - n * .02]; v = (n + Vector((rnd.gauss(0, wild), rnd.gauss(0, wild), rnd.gauss(0, wild)))).normalized(); st = L / seg; q = p.copy()
    for i in range(seg):
        v = (v.lerp(d(q, i / seg), bend) + Vector((rnd.gauss(0, wild), rnd.gauss(0, wild), rnd.gauss(0, wild))) * .35).normalized(); q = q + v * st; P.append(q.copy())
    return P
def head(h):
    J = h.J; O = []; b = h.body; ids = b['ids']; V = h.V; F = h.G['body']
    eL, cL = eye(h, 'L', (0.02, 0, -.06), (.20, .30, .34)); eR, cR = eye(h, 'R', (0.02, 0, -.06), (.20, .30, .34)); O += [eL, eR]; E = (cL + cR) / 2; s = (cL - cR).length; h.E, h.s = E, s
    top = V[np.unique(np.array(F))][:, 2].max(); h.top = top; print('eyes', E, 'gap', s, 'top', top)
    red = b.data.attributes.new('red', 'FLOAT', 'POINT'); st = b.data.attributes.new('stub', 'FLOAT', 'POINT'); r1 = []; r2 = []
    def ell(p, c, r): return max(0, 1 - sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)))
    for i in ids:
        x, y, z = V[i]; u, v, w = (x - E.x) / s, (y - E.y) / s, (z - E.z) / s; q = 0; k = 0
        if w > -3 and abs(u) < 2.2:
            q = max(ell((abs(u), v, w), (0, -.9, -.75), (.45, .8, .4)), .75 * ell((abs(u), v, w), (.85, -.3, -.75), (.5, .9, .5)), .9 * ell((abs(u), v, w), (1.35, 1.1, -.3), (.35, .5, .8)), .35)
            jaw = max(0, min(1, (-w - 1.05) / .35)) * max(0, min(1, (1.15 - v) / .5)) * max(0, min(1, (w + 2.9) / .5)); mous = ell((u, v, w), (0, -.7, -1.18), (.75, .8, .22)); lips = ell((u, v, w), (0, -.8, -1.52), (.52, .7, .2)); side = max(0, min(1, (abs(u) - .95) / .25)) * max(0, min(1, (1.0 - abs(v - .75)) / .5)) * max(0, min(1, (1.0 - abs(w + .4)) / .4)); k = max(jaw, min(1, mous * 2), side * .8) * (1 - min(1, lips * 2.5)); k = max(k, .95 * max(0, min(1, (w + 1.0) / 1.2)) * max(0, min(1, (v - 1.15 + max(0, .9 * (w - .1))) / .3)), .95 * max(0, min(1, (w - .75) / .3)) * max(0, min(1, (v + .1) / .4)))
        elif w <= -3: q = .15
        r1.append(q); r2.append(k)
    red.data.foreach_set('value', r1); st.data.foreach_set('value', r2)
    sc = b.data.attributes.new('scar', 'FLOAT', 'POINT'); r3 = []
    for i in ids:
        x, y, z = V[i]; u, v, w = (x - E.x) / s, (y - E.y) / s, (z - E.z) / s; a = -.62 + .10 * (w - .2); r3.append(max(0, 1 - abs(u - a) / .10) * (1 if -.95 < w < .85 and v < .6 and not -.16 < w < .12 else 0))
    sc.data.foreach_set('value', r3)
    rnd = random.Random(3); hm = hairmat('hair', (.012, .009, .008), (.05, .034, .024)); C = E + Vector((0, 1.35 * s, .35 * s)); hf = [f for f in F if V[f[0]][2] > E.z - 3.2 * s]
    loc = lambda p: ((p.x - E.x) / s, (p.y - E.y) / s, (p.z - E.z) / s)
    # brows
    def brow(p):
        u, v, w = loc(p); u = abs(u); m = .235 + .26 * (u - .12) - .42 * max(0, u - .66); return 1 if .10 < u < 1.0 and abs(w - m) < .125 - .07 * max(0, u - .3) and v < .45 else 0
    P = [curl(p, n, lambda q, t, sg=(1 if p.x > E.x else -1): Vector((sg * .95, .12, .25 - .3 * t)), .17 * s * rnd.uniform(.7, 1.2), 0, .7, rnd, .08, 5) for p, n in scatter(V, hf, 170000, brow, rnd)]; O.append(grow_hair('brows', P, hm, .0065, .002)); print('brows', len(P))
    # lashes line and beard
    def beard(p):
        u, v, w = loc(p); a = abs(u); return 1 if a < .60 and v < .2 and -1.36 + .10 * a - .28 * max(0, a - .35) < w < -1.13 - .16 * a else 0
    def bd(p):
        u, v, w = loc(p); return Vector((math.copysign(.6, u), -.25, -.55))
    P = [curl(p, n, lambda q, t, d=bd(p): d, s * rnd.uniform(.07, .13), 0, .5, rnd, .12, 6) for p, n in scatter(V, hf, 170000, beard, rnd)]; wm = hm; O.append(grow_hair('beard', [q for q in P if abs((q[0].x - E.x) / s) > .20 or q[0].z > E.z - 1.75 * s], hm, .0065, .002)); O.append(grow_hair('beardw', [q for q in P if not (abs((q[0].x - E.x) / s) > .20 or q[0].z > E.z - 1.75 * s)], wm, .0065, .002)); print('beard', len(P))
    # hair: short sides, long on top, combed up and back
    def zone(p):
        u, v, w = loc(p); a = abs(u); front = 1.32 + .12 * a * a
        if v < .1 and w < front: return 0
        if w < .15 and v < 1.75: return 0
        if v < .85 and w < 1.32 - .9 * (v - .1): return 0
        if w < -.75: return 0
        return 1 if (w > 1.35 and a < 1.0) or (v > 2.2 and w > 1.1 and a < .9) else 2
    A = scatter(V, hf, 260000, lambda p: zone(p) > 0, rnd); P = []; Pw = []; Ps = []
    for p, n in A:
        z = zone(p); u, v, w = loc(p)
        if z == 1 and rnd.random() < .5: continue
        if z == 1:
            k = max(0, 1 - max(0, v) / 2.4); L = s * (.62 + .85 * k) * rnd.uniform(.7, 1.15); d = lambda q, t, u=u, k=k: Vector((u * .18 - .10, -.42 * k * (1 - 2.2 * t) + 1.15 * t + .45 * (1 - k), 1.0 - 1.35 * t))
            (Pw if abs(u + .30 + .05 * v) < .17 else P).append(curl(p, n, d, L, 0, .55, rnd, .06, 10))
        elif rnd.random() < .35 + .65 * max(0, min(1, (w - .1) / 1.1)): Ps.append(curl(p, n, lambda q, t: Vector((u * .1, .7, -.5)), s * (.035 + .13 * max(0, min(1, (w - .3) / 1.2))) * rnd.uniform(.7, 1.3), 0, .5, rnd, .1, 3) if 1 else 0)
    O.append(grow_hair('hair', P, hm, .0085, .003)); O.append(grow_hair('sides', Ps, hm, .0042, .0015)); O.append(grow_hair('hairw', Pw, wm, .0085, .003)); print('hair', len(P), len(Pw))
    for o in O: h.stick(o, 'head')
    return O
def stick(h, o, bone):
    c = o.constraints.new('CHILD_OF'); c.target = h.rig; c.subtarget = bone; upd(); c.inverse_matrix = (h.rig.matrix_world @ h.rig.data.bones[bone].matrix_local).inverted(); return o
Human.stick = stick
def studio(t, k=1., az=-90, warm=1):
    """key from the camera side and above, cool fill from the front, strong warm and cold edges from behind"""
    t = Vector(t); a = math.radians(az); f = Vector((math.sin(a), -math.cos(a), 0)); r_ = Vector((-f.y, f.x, 0))  # f to the camera, r_ to the right on the picture
    P = lambda x, y, z: t + r_ * x + f * y + Vector((0, 0, z))
    lamp(P(-9, 24, 20), t, 8200 * k, 8, (1, .94, .86), 'key'); lamp(P(24, 14, 4), t, 1500 * k, 12, (.62, .78, 1), 'fill'); lamp(P(17, -15, 13), t, 15000 * k, 6, (1, .62, .32) if warm else (.7, .85, 1), 'rimR'); lamp(P(-19, -14, 14), t, 13000 * k, 6, (.60, .82, 1), 'rimL'); lamp(P(0, -8, 26), t, 5000 * k, 8, (.9, .95, 1), 'top')
    w = bpy.data.worlds.new('w'); S = lib.S; S.world = w; n = w.node_tree.nodes['Background']; n.inputs[0].default_value = (.30, .36, .42, 1); n.inputs[1].default_value = .32
if __name__ == '__main__':
    reset(); h = Human(T, skin()); mod(h.body, 'SUBSURF', levels=1, render_levels=2); head(h); studio(h.E, az=-38)
    camera(h.E + Vector((0, 0, -.3 * h.s)), -38, 4, 5.6, 620, 700); shoot(os.path.dirname(os.path.abspath(__file__)) + '/out/face.png', 40)
    camera((0, 0, 10), -38, 4, 23, 700, 760); shoot(os.path.dirname(os.path.abspath(__file__)) + '/out/body.png', 24)
