from borsuk import *
from gear import *
from mathutils import noise as mn
def palette(team):
    P = {}
    t = ((.022, .16, .34), (.40, .022, .015))[team]
    P['steel'] = metal('steel', (.19, .20, .205), rough=.36, scratch=1.25); P['dark'] = metal('dark', (.085, .09, .097), rough=.42, scratch=1.15); P['team'] = metal('team', t, wear=(.50, .49, .47), rough=.42, paint=True, scratch=1.15); P['white'] = metal('white', (.62, .60, .55), wear=(.25, .24, .23), rough=.5, paint=True, scratch=1.2)
    P['brass'] = metal('brass', (.62, .40, .13), wear=(.95, .75, .40), rough=.3, metalness=1, scratch=.5); P['olive'] = metal('olive', (.115, .125, .085), rough=.5, paint=True, scratch=1.2)
    P['tank'] = cloth('tank', (.045, .048, .052), 60); P['pants'] = cloth('pants', (.185, .155, .115), 45, var=.25); P['band'] = cloth('band', tuple(min(1, c * 1.3) for c in t), 50); P['web'] = cloth('web', (.13, .115, .08), 70, sheen=.1)
    P['leather'] = leather('leather', (.17, .082, .038)); P['black'] = leather('black', (.045, .041, .039), .5); P['rubber'] = cloth('rubber', (.018, .018, .019), 20, sheen=0, rough=.7); P['glow'] = glow('glow', ((.2, .75, 1), (1, .3, .15))[team], 2.2)
    return P
def dom(h, i): L = h.vw.get(i); return max(L, key=lambda q: q[1])[0] if L else ''
def pick(h, names): return [f for f in h.G['body'] if any(dom(h, f[0]).startswith(n) for n in names)]
TORSO = ('spine', 'root', 'pelvis', 'breast', 'clavicle', 'neck', 'shoulder01', 'upperleg01')
def boot(h, sd, M):
    """a proper heavy boot, lofted, not a painted foot"""
    an = Vector(h.rig.data.bones['foot.' + sd].head_local); tw = -.10 if sd == 'R' else .10; X0, Y0 = an.x, an.y; S_ = [(-3.05, .30, .30), (-2.95, .55, .56), (-2.6, .80, .80), (-2.0, .90, .92), (-1.4, .86, 1.05), (-.8, .74, 1.42), (-.2, .72, 1.75), (.35, .70, 1.75), (.72, .58, 1.55), (.90, .36, 1.2)]
    seg = 28; V = []; F = []
    for y, w, z in S_:
        for k in range(seg):
            t = 2 * math.pi * k / seg; c, q = math.cos(t), math.sin(t); e = .62; V.append((X0 + w * math.copysign(abs(c) ** e, c) + tw * y, Y0 + y, .30 + (z - .30) * (.5 + .5 * math.copysign(abs(q) ** (.8 if q > 0 else .35), q))))
    n = len(S_)
    for i in range(n - 1):
        for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    F += [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))]; o = mesh('boot' + sd, V, F, M['black']); fixn(o); mod(o, 'REMESH', mode='VOXEL', voxel_size=.08); mod(o, 'SMOOTH', factor=.5, iterations=6); bake(o); o.data.shade_smooth(); o.data.materials.clear(); o.data.materials.append(M['black']); L = [o]
    out = [(X0 + (w + .10) * (1 if w > .5 else .95) + tw * y, Y0 + y - (.08 if y < -2.9 else 0)) for y, w, z in S_] + [(X0 - (w + .10) * (1 if w > .5 else .95) + tw * y, Y0 + y - (.08 if y < -2.9 else 0)) for y, w, z in reversed(S_)]
    def slab(P, z0, z1, m): k = len(P); q = mesh('s', [(x, y, z) for z in (z0, z1) for x, y in P], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m); fixn(q); bevel(q, .05, 2, .8); return q
    L.append(slab(out, .14, .40, M['rubber']))
    for y in (-2.7, -2.25, -1.8, -1.35, .1, .5): L.append(box(1.62 if y > -2.6 and y < 0 else 1.3, .27, .2, M['rubber'], (X0 + tw * y, Y0 + y, .1), bv=.03))
    b = BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); fr = Frame((X0 - tw * 2, Y0 - 1.95, .36), (0, 0, 1), (tw * -1, -1, 0)); a, at = plate(b, fr, [(0, -100, 100), (.22, -96, 96), (.46, -78, 78)], .02, .08, M['steel'], 26, 8, 3, .03, far=3); L.append(a); L += rivets(at, [(.03, .5), (.97, .5)], .05, M['dark'])
    fy = Frame((X0, Y0 - 1.0, .7), (tw, 1, 0), (0, 0, 1))
    for t in (-.45, .10, .62): q, sa = strap(b, [(fy.at(t), fy.dir(math.radians(a))) for a in (-112, -60, -20, 20, 60, 112)], .30, M['leather'], .08, .02, False, 30, 3); L += [q, orient(box(.3, .36, .08, M['steel'], bv=.03), *sa(.24))]
    j = join(L, 'boot' + sd); h.rigid(j, 'foot.' + sd); return j
def trousers(h, M):
    V = h.V; z0 = 10.75
    def off(v):
        z = v[2]; return .16 + .10 * math.exp(-((z - 9) / 1.6) ** 2) + .15 * math.exp(-((z - 6.6) / 1.0) ** 2) + .24 * math.exp(-((z - 4.1) / .55) ** 2) - .06 * max(0, min(1, (3.2 - z) / .4)) - .06 * max(0, z - 10)
    o = shell(h, lambda v: 2.6 < v[2] < z0 and abs(v[0]) < 3.4, off, M['pants'], 'pants', sub=0, th=0); mod(o, 'SMOOTH', factor=.5, iterations=3); mod(o, 'SUBSURF', levels=3, render_levels=3); bake(o)
    me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); d = np.zeros(n)
    for i in range(n):
        x, y, z = map(float, co[i]); s = 1 if x > 0 else -1; back = max(0, min(1, (y + .2) / .8 + .3)); w = .22 + .9 * math.exp(-((z - 5.4) / 1.1) ** 2) * (.35 + .65 * back) + 1.0 * math.exp(-((z - 4.1) / .6) ** 2) + .75 * math.exp(-((z - 9.4) / .8) ** 2) * math.exp(-(x / 1.7) ** 2)
        tilt = .55 * (x - s * 1.7) + .35 * y; q = mn.noise((x * .55 + s * 7, y * .55, (z + tilt) * 1.9)); r = 1 - abs(q) * 2.6; q2 = mn.noise((x * 1.3 + 9, y * 1.3, (z - tilt) * 3.6)); d[i] = w * (.17 * max(-.4, r) + .06 * q2) + .03 * mn.noise((x * .8, y * .8, z * .35))
    co += no * d[:, None].astype(np.float32); me.vertices.foreach_set('co', co.ravel()); me.update(); mod(o, 'SMOOTH', factor=.4, iterations=1); mod(o, 'SOLIDIFY', thickness=.07, offset=0); bake(o); o.data.shade_smooth(); return h.weightlike(o)
def fur(h, bvhF, pred, n, L, mat, name='fur', d=lambda p, n: n, lift=.2, rnd=random.Random(5), wild=.3, seg=7, r=.018):
    P = []
    for p, nn in scatter(h.V, bvhF, n, pred, rnd): v = d(p, nn).normalized(); P.append(curl(p + nn * lift, (nn + v * .3).normalized(), lambda q, t, v=v: Vector((v.x, v.y, v.z - .7 * t)), L * rnd.uniform(.6, 1.25), 0, .35, rnd, wild, seg))
    return grow_hair(name, P, mat, r, r * .25)
OWN = True
def dress(h, M):
    if OWN: return dress_own(h, M)
    G = []; add = lambda o, b: (h.rigid(o, b), G.append(o))[1]; V = h.V; tF = pick(h, TORSO); T = tree(h, 0, tF); fr = Frame((0, 0, 0), (0, 0, 1), (0, -1, 0)); st = 'spine02'
    G.append(h.skinned(shell(h, lambda v: 10.2 < v[2] < 16.35 and abs(v[0]) < 2.5 and not (v[2] > 15.7 and abs(v[0]) < 1.0), .05, M['tank'], 'tank', 1, .05, 2)))
    # chest, belly, back
    for s in (-1, 1):
        R_ = [(12.95, 4, 44), (13.5, 4, 60), (14.5, 4, 64), (15.2, 4, 52), (15.75, 7, 36)]; rows = [(t, a * s, b * s) if s > 0 else (t, -b, -a) for t, a, b in R_]
        o, at = plate(T, fr, rows, .24, .17, M['steel'], 20, 16, 9, .05, bulge=.1); L = [o]; o2, a2 = plate(T, fr, [(13.75, *sorted((14 * s, 53 * s))), (14.95, *sorted((14 * s, 47 * s)))], .42, .07, M['dark'], 14, 10, 9, .03, bulge=.1); L.append(o2); L += rivets(at, [(.07, .08), (.93, .12), (.95, .55), (.07, .93), (.9, .93), (.5, .04)], .07, M['steel'])
        if s < 0:
            for k in range(3): p, n = a2(.30 + .16 * k, .52); L.append(orient(box(.13, .72, .06, M['white'], bv=.02), p, n, spin=.35))
        add(join(L, 'chest'), st)
        R_ = [(12.5, 124, 172), (13.6, 112, 174), (14.8, 112, 174), (15.6, 138, 174)]; o, at = plate(T, fr, [(t, *sorted((a * s, b * s))) for t, a, b in R_], .24, .16, M['steel'], 16, 14, 8, .05); add(join([o] + rivets(at, [(.08, .1), (.92, .1), (.08, .9), (.92, .9)], .07, M['steel']), 'back'), st)
    o, at = plate(T, fr, [(12.75, -5, 5), (15.6, -7, 7)], .36, .16, M['dark'], 6, 16, 9, .04); add(join([o] + [bolt(*at(.5, v), .075, M['steel']) for v in (.08, .36, .64, .92)], 'sternum'), st)
    for k in range(4):
        z = 10.75 + .56 * k; o, at = plate(T, fr, [(z, -50 + 2 * k, 50 - 2 * k), (z + .34, -56, 56), (z + .7, -52, 52)], .17 + .035 * (3 - k), .12, M['dark' if k % 2 else 'steel'], 22, 6, 6, .04); add(join([o] + rivets(at, [(.06, .5), (.94, .5)], .06, M['steel']), 'belly'), ('spine05', 'spine04', 'spine03', 'spine03')[k])
    for z, w in ((13.55, .42), (12.35, .36)):
        for s in (-1, 1): o, sa = strap(T, [((0, 0, z), (math.sin(math.radians(a * s)), -math.cos(math.radians(a * s)), 0)) for a in (44, 70, 95, 120, 140)], w, M['web'], .08, .16); add(join([o, orient(box(w * 1.2, .34, .1, M['dark'], bv=.03), *sa(.42))], 'strap'), 'spine03' if z < 13 else st)
    for s in (-1, 1): o, sa = strap(T, [((s * 1.45, -.1, 14.4), (0, -1, 0)), ((s * 1.45, -.1, 14.9), (0, -.9, .5)), ((s * 1.5, -.1, 15.0), (0, -.2, 1)), ((s * 1.45, .1, 14.9), (0, .9, .55)), ((s * 1.4, .1, 14.3), (0, 1, 0))], .62, M['leather'], .12, .30, far=5); add(o, st)
    # belt
    o, at = plate(T, fr, [(10.25, -180, 180), (10.85, -180, 180)], .27, .13, M['leather'], 60, 5, 6, .03, closed=True); L = [o]; bu = lambda a, v=.5: at((a + 180) / 360, v)
    L.append(orient(box(1.0, .74, .16, M['steel'], bv=.06), *bu(0))); L.append(orient(box(.62, .40, .1, M['team'], bv=.03), *[bu(0)[0] + bu(0)[1] * .13, bu(0)[1]]))
    for a, w, hh in ((-38, .75, .95), (-72, .8, 1.05), (-128, .8, 1.0), (40, .75, .95), (76, .8, 1.05), (130, .8, 1.0)): p, n = bu(a, .35); L.append(orient(pouch(w, hh, .42, M['web'], M['leather'], M['steel']), p + Vector((0, 0, -.18)), n))
    for k in range(6): p, n = bu(-93 - k * 3.4, .55); L.append(orient(lathe([(-.38, .085), (.18, .085), (.22, .07), (.40, .05), (.46, .012)], M['brass'], 'Y', 12, bv=0), p + n * .08, n))
    add(join(L, 'belt'), 'spine05'); G.append(trousers(h, M))
    # legs
    for sd, s in (('R', -1), ('L', 1)):
        J = lambda b: Vector(h.rig.data.bones[b].head_local); hip, kn, an = J('upperleg02.' + sd), J('lowerleg01.' + sd), J('foot.' + sd); lF = pick(h, ('lowerleg', 'upperleg', 'foot')); lF = [f for f in lF if V[f[0]][0] * s > 0]; B = tree(h, .1, lF); fs = Frame(an, kn - an, (0, -1, 0)); l = fs.len
        o, _ = plate(B, fs, [(.35, -180, 180), (l * .30, -180, 180), (l * .64, -180, 180)], .10, .14, M['black'], 44, 14, 4, .05, closed=True, far=4); c_, _ = plate(B, fs, [(l * .56, -180, 180), (l * .67, -180, 180)], .20, .13, M['leather'], 44, 4, 4, .05, closed=True, far=4); L = [o, c_]
        o, at = plate(B, fs, [(l * .10, -36, 36), (l * .4, -52, 52), (l * .74, -50, 50)], .30, .13, M['steel'], 16, 12, 6, .05, bulge=.07, far=4); o2, _ = plate(B, fs, [(l * .18, -8, 8), (l * .68, -10, 10)], .45, .09, M['dark'], 5, 10, 6, .03, bulge=.05, far=4); L += [o, o2] + rivets(at, [(.08, .12), (.92, .12), (.06, .85), (.94, .85)], .065, M['steel'])
        for t in (.22, .48): q, sa = strap(B, [(fs.at(l * t), fs.dir(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .3, M['leather'], .08, .27, True, 40, 4); L += [q, orient(box(.34, .4, .09, M['steel'], bv=.03), *sa(.75)), orient(box(.34, .4, .09, M['steel'], bv=.03), *sa(.25))]
        add(join(L, 'shin'), 'lowerleg01.' + sd)
        fk = Frame(kn - Vector((0, 0, .75)), (0, 0, 1), (0, -1, 0)); o, at = plate(B, fk, [(.05, -34, 34), (.5, -56, 56), (1.0, -56, 56), (1.5, -36, 36)], .30, .15, M['black'], 16, 12, 6, .06, bulge=.16); o2, a2 = plate(B, fk, [(.3, -26, 26), (.75, -40, 40), (1.2, -28, 28)], .47, .1, M['team' if sd == 'R' else 'steel'], 12, 10, 6, .04, bulge=.16); L = [o, o2] + rivets(a2, [(.12, .5), (.88, .5)], .06, M['steel'])
        for z in (.35, 1.2): L.append(strap(B, [(fk.at(z), fk.dir(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .24, M['web'], .06, .24, True, 40, 4)[0])
        add(join(L, 'knee'), 'lowerleg01.' + sd)
        ft = Frame(kn, hip - kn, (s, -.25, 0)); lt = ft.len; L = [strap(B, [(ft.at(lt * t), ft.dir(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .3, M['web'], .07, .2, True, 44, 4)[0] for t in (.52, .74)]
        _, at = plate(B, ft, [(lt * .4, -30, 30), (lt * .85, -30, 30)], .25, .02, M['web'], 8, 8, 4, 0); bpy.data.objects.remove(_); p, n = at(.5, .5); L.append(orient(pouch(1.15, 1.35, .42, M['web'], M['leather'], M['steel']), p, n)); add(join(L, 'thigh'), 'upperleg02.' + sd); G.append(boot(h, sd, M))
    # arms
    for sd, s in (('R', -1), ('L', 1)):
        J = lambda b: Vector(h.rig.data.bones[b].head_local); sh, el, wr = J('upperarm01.' + sd), J('lowerarm01.' + sd), J('wrist.' + sd); aF = [f for f in pick(h, ('upperarm', 'lowerarm', 'shoulder01', 'clavicle', 'wrist')) if V[f[0]][0] * s > 0]; B = tree(h, 0, aF); fa = Frame(sh, el - sh, (s * .55, 0, 1)); l = fa.len
        big = sd == 'R'; lam = [(-1.25, .55, 118, .34, .19, 'team'), (.35, 1.05, 104, .27, .15, 'steel'), (.85, 1.55, 92, .19, .13, 'steel')] if big else [(-1.0, .35, 100, .24, .15, 'steel'), (.2, .85, 86, .17, .12, 'dark')]
        for k, (t0, t1, a, of, th, mm) in enumerate(lam):
            rows = [(t0, -a * .55, a * .55), (t0 * .5 + t1 * .5, -a, a), (t1, -a * .94, a * .94)]; o, at = plate(B, fa, rows, of, th, M[mm], 30, 14 if not k else 7, 10, .06, bulge=.12 if not k else .03, far=6); L = [o]; L += rivets(at, [(.05, .8), (.95, .8), (.28, .9), (.72, .9), (.5, .9)] if not k else [(.05, .6), (.95, .6)], .075, M['steel'])
            if not k:
                o2, _ = plate(B, fa, [(t1 - .16, -a * .95, a * .95), (t1 + .05, -a * .95, a * .95)], of + .03, th + .07, M['steel'], 30, 3, 10, .04, bulge=0, far=6); L.append(o2)
                if big:
                    o3, _ = plate(B, fa, [(t0 + .1, -10, 10), (t1 - .16, -17, 17)], of + th + .02, .05, M['white'], 8, 14, 10, .015, bulge=.10, far=6); L.append(o3)
            j = join(L, 'pauldron'); h.rigid(j, 'upperarm01.' + sd); G.append(j)
        o, _ = strap(B, [(fa.at(l * .68), fa.dir(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .55, M['band'], .07, .12, True, 44, 4); add(o, 'upperarm02.' + sd)
        fw = Frame(el, wr - el, (s * .5, .3, 1)); l = fw.len; L = []; o, at = plate(B, fw, [(l * .40, -180, 180), (l * .97, -180, 180)], .06, .1, M['leather'], 40, 12, 3, .03, closed=True, far=3); L.append(o); o, at = plate(B, fw, [(l * .34, -58, 58), (l * .6, -72, 72), (l * .95, -58, 58)], .18, .13, M['steel'], 18, 12, 5, .05, far=3); L.append(o); L += rivets(at, [(.1, .1), (.9, .1), (.1, .9), (.9, .9)], .06, M['steel']); o, _ = plate(B, fw, [(l * .45, -20, 20), (l * .88, -24, 24)], .32, .07, M['team' if big else 'dark'], 8, 10, 5, .03, far=3); L.append(o)
        for t in (.5, .85): L.append(strap(B, [(fw.at(l * t), fw.dir(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .24, M['black'], .06, .16, True, 40, 3)[0])
        add(join(L, 'bracer'), 'lowerarm02.' + sd); wn = ('wrist.' + sd, 'finger', 'metacarpal'); hF = [f for f in h.G['body'] if all(dom(h, i).startswith(wn) or dom(h, i) == 'lowerarm02.' + sd and (Vector(V[i]) - wr).length < .5 for i in f) and V[f[0]][0] * s > 0]
        g = h.sub('glove', hF, V + h.N * .055, M['black'], rig=False); mod(g, 'SUBSURF', levels=1, render_levels=1); mod(g, 'SOLIDIFY', thickness=.03, offset=1); G.append(h.skinned(g))
    fm = hairmat('fur', (.035, .028, .024), (.16, .135, .115), .6); fw_ = hairmat('furw', (.42, .39, .35), (.72, .69, .63), .6); c = Vector((0, .15, 0)); ring = lambda p: (1 if 1.12 < math.hypot(p.x * .82, p.y - .15) < 2.2 and p.z > 15.3 else 0); dr = lambda p, n: Vector((p.x, (p.y - .15) * 1.2, .15))
    ln = lambda p: abs(abs(math.atan2(p.x, -(p.y - .15))) - 1.95) < .26
    f1 = fur(h, tF, lambda p: ring(p) and not ln(p), 150000, .60, fm, 'fur', dr, .30, wild=.17, r=.0125); f2 = fur(h, tF, lambda p: ring(p) and ln(p), 150000, .64, fw_, 'furw', dr, .31, wild=.17, r=.0125); G += [h.stick(f1, st), h.stick(f2, st)]
    o, at = plate(T, fr, [(15.5, -180, 180), (16.3, -180, 180)], .16, .1, M['leather'], 40, 6, 4, .03, closed=True); add(o, st)
    return G
def dress_own(h, M):
    """Borsuk as he always was: sheepskin jacket, yellow strap, jeans, brown boots"""
    G = []; add = lambda o, b: (h.rigid(o, b), G.append(o))[1]; V = h.V; tF = pick(h, TORSO); T = tree(h, 0, tF); fr = Frame((0, 0, 0), (0, 0, 1), (0, -1, 0)); st = 'spine02'
    wool = cloth('wool', (.56, .46, .30), 12, var=.2, sheen=.6); hide = leather('hide', (.30, .155, .07)); yel = cloth('yel', (.62, .34, .03), 50); den = cloth('den', (.062, .088, .15), 60, var=.35); fm = hairmat('fleece', (.50, .41, .27), (.80, .70, .52), .8); arm = ('upperarm', 'lowerarm', 'shoulder01', 'clavicle'); jb = TORSO + arm
    G.append(h.skinned(shell(h, lambda v: 10.2 < v[2] < 16.5 and abs(v[0]) < 2.4, .05, M['tank'], 'tank', 1, .05, 2)))
    wrist = {sd: Vector(h.rig.data.bones['wrist.' + sd].head_local) for sd in 'LR'}; far = lambda v: min((Vector(v) - q).length for q in wrist.values())
    opn = lambda v: v[1] < -.2 and abs(v[0]) < .55 + .16 * max(0, v[2] - 13.2) and v[2] < 16.2
    jacket = lambda v: v[2] > 10.0 and far(v) > .75 and not opn(v) and not (v[2] > 16.35 and abs(v[0]) < 1.5) and not (v[2] > 17)
    vi = [i for i in range(len(V)) if i in h.vw]; ok = {i: jacket(V[i]) and dom(h, i).startswith(jb) for i in vi}; keep = [f for f in h.G['body'] if all(ok.get(i) for i in f)]
    off = np.array([.26 + (.16 * math.exp(-((far(v) - 1.1) / .5) ** 2) if abs(v[0]) > 3 else 0) for v in V])[:, None]; W = V + h.N * off; o = h.sub('jacket', keep, W, wool, rig=False); mod(o, 'SMOOTH', factor=.5, iterations=5); mod(o, 'SUBSURF', levels=2, render_levels=2); bake(o)
    me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    d = np.array([.10 * (1 - 2.2 * abs(mn.noise((x * .7, y * .7, z * 1.5)))) + .035 * mn.noise((x * 5, y * 5, z * 5)) for x, y, z in co.tolist()]); co += no * d[:, None].astype(np.float32); me.vertices.foreach_set('co', co.ravel()); me.update(); mod(o, 'SOLIDIFY', thickness=.1, offset=1); h.skinned(o); G.append(o)
    # short curly fleece all over, following the sleeves through real skin weights
    rnd = random.Random(9); G.append(('fleece', o, fm))
    # collar turned up, leather edges down the front, yellow strap, belt
    for z0, z1, of, w0, w1 in ((15.75, 16.75, .42, 152, 146),):
        q, _ = plate(T, fr, [(z0, -w0, w0), (z1, -w1, w1)], of, .26, wool, 50, 8, 5, .1, bulge=.1); add(q, 'spine01'); G.append(('fleece', q, fm))
    q, sa = strap(T, [((0, 0, 15.6), (-.75, -.35, .55)), ((0, 0, 14.9), (-.45, -1, 0)), ((0, 0, 13.6), (.12, -1, 0)), ((0, 0, 12.2), (.62, -1, 0)), ((0, 0, 11.4), (1, -.35, 0)), ((0, 0, 11.6), (1, .4, 0)), ((0, 0, 12.6), (.5, 1, 0)), ((0, 0, 14.4), (-.35, 1, 0)), ((0, 0, 15.6), (-.7, .5, .55))], .78, yel, .1, .50, True, 90); L = [q]
    for k in range(9): p, nn = sa(.10 + .045 * k); L.append(orient(lathe([(-.40, .10), (.20, .10), (.26, .08), (.42, .05), (.50, .012)], M['brass'], 'Y', 12, bv=0), p + nn * .06, nn, up=(.3, 0, 1)))
    add(join(L, 'strap'), st)
    q, at = plate(T, fr, [(9.95, -180, 180), (10.55, -180, 180)], .40, .13, hide, 60, 5, 6, .03, closed=True); bu = lambda a, v=.5: at((a + 180) / 360, v); L = [q, orient(box(.95, .72, .16, M['steel'], bv=.06), *bu(0))]
    for a, m_ in ((-62, den), (-108, hide), (58, hide), (120, den)): p, nn = bu(a, .4); L.append(orient(pouch(.95, 1.15, .42, m_, hide, M['steel']), p - Vector((0, 0, .2)), nn))
    add(join(L, 'belt'), 'spine05'); M2 = dict(M); M2['pants'] = den; G.append(trousers(h, M2))
    for sd, s in (('R', -1), ('L', 1)):
        J = lambda b: Vector(h.rig.data.bones[b].head_local); hip, kn, an = J('upperleg02.' + sd), J('lowerleg01.' + sd), J('foot.' + sd); lF = [f for f in pick(h, ('lowerleg', 'upperleg', 'foot')) if V[f[0]][0] * s > 0]; B = tree(h, .1, lF); fs = Frame(an, kn - an, (0, -1, 0)); l = fs.len
        o, _ = plate(B, fs, [(.35, -180, 180), (l * .30, -180, 180), (l * .62, -180, 180)], .10, .15, hide, 44, 14, 4, .05, closed=True, far=4); c_, _ = plate(B, fs, [(l * .54, -180, 180), (l * .68, -180, 180)], .18, .2, wool, 44, 4, 4, .08, closed=True, far=4); L = [o, c_]
        for t in (.16, .30, .44): q, sa = strap(B, [(fs.at(l * t), fs.dir(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .24, M['leather'], .08, .24, True, 40, 4); L += [q, orient(box(.3, .32, .09, M['steel'], bv=.03), *sa(.80))]
        add(join(L, 'shaft'), 'lowerleg01.' + sd); fk = Frame(kn - Vector((0, 0, .75)), (0, 0, 1), (0, -1, 0)); o, at = plate(B, fk, [(.05, -34, 34), (.5, -56, 56), (1.0, -56, 56), (1.5, -36, 36)], .30, .15, M['black'], 16, 12, 6, .06, bulge=.16); o2, a2 = plate(B, fk, [(.3, -26, 26), (.75, -40, 40), (1.2, -28, 28)], .47, .1, M['steel'], 12, 10, 6, .04, bulge=.16); L = [o, o2]
        for z in (.35, 1.2): L.append(strap(B, [(fk.at(z), fk.dir(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .24, M['web'], .06, .24, True, 40, 4)[0])
        add(join(L, 'knee'), 'lowerleg01.' + sd); ft = Frame(kn, hip - kn, (s, -.35, 0)); lt = ft.len; L = [strap(B, [(ft.at(lt * t), ft.dir(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .28, hide, .07, .22, True, 44, 4)[0] for t in (.50, .74)]; q, at = plate(B, ft, [(lt * .36, -34, 34), (lt * .86, -38, 38)], .27, .05, M['band'], 10, 10, 4, .02); L.append(q); p, nn = at(.5, .5); L.append(orient(pouch(1.1, 1.3, .42, M['web'], hide, M['steel']), p, nn)); add(join(L, 'thigh'), 'upperleg02.' + sd)
        MB = dict(M); MB['black'] = hide; G.append(boot(h, sd, MB))
        sh, el, wr = J('upperarm01.' + sd), J('lowerarm01.' + sd), J('wrist.' + sd); aF = [f for f in pick(h, arm + ('wrist',)) if V[f[0]][0] * s > 0]; B = tree(h, 0, aF); fa = Frame(sh, el - sh, (s * .55, -.2, 1)); la = fa.len
        q, at = plate(B, fa, [(la * .22, -26, 26), (la * .62, -28, 28)], .52, .07, M['band'], 8, 8, 6, .02); L = [q]; p, nn = at(.5, .5); L.append(orient(box(.16, .8, .05, M['white'], bv=.02), p, nn, spin=.35)); add(join(L, 'patch'), 'upperarm02.' + sd)
        fw = Frame(el, wr - el, (s * .5, .3, 1)); lw = fw.len; q, _ = plate(B, fw, [(lw * .66, -180, 180), (lw * .92, -180, 180)], .20, .28, wool, 40, 6, 3, .1, closed=True, far=3); add(q, 'lowerarm02.' + sd); G.append(('fleece', q, fm))
        wn = ('wrist.' + sd, 'finger', 'metacarpal'); hF = [f for f in h.G['body'] if V[f[0]][0] * s > 0 and all(dom(h, i).startswith(wn) or dom(h, i) == 'lowerarm02.' + sd and (Vector(V[i]) - wr).length < .5 for i in f) and not any(('finger%d-%d' % (k, j)) in dom(h, i) for i in f for k in range(1, 6) for j in (2, 3))]
        g = h.sub('glove', hF, V + h.N * .06, hide, rig=False); mod(g, 'SUBSURF', levels=1, render_levels=1); mod(g, 'SOLIDIFY', thickness=.05, offset=1); G.append(h.skinned(g))
    h.fleece = [x for x in G if isinstance(x, tuple)]; return G
def skinned(h, o):
    """bake a cut-out layer but keep its skeleton weights"""
    bake(o); h.follow(o); return o
Human.skinned = skinned
if __name__ == '__main__':
    t0 = time.time(); reset(); h = Human(T, skin()); sharpen(h, .85, 10, lambda v: 0 if v[2] > 16.9 or v[2] < 1.2 or abs(v[0]) > 5.9 else 1); mod(h.body, 'SUBSURF', levels=1, render_levels=2); head(h); M = palette(0); dress(h, M); print('built', round(time.time() - t0, 1)); studio((0, 0, 11), az=-50); k = sys.argv[1] if len(sys.argv) > 1 else 'b'
    if 'b' in k: camera((0, 0, 9.8), -52, 3, 22, 620, 760); shoot(os.path.dirname(os.path.abspath(__file__)) + '/out/d1.png', 20); camera((0, 0, 9.8), 20, 3, 22, 620, 760); shoot(os.path.dirname(os.path.abspath(__file__)) + '/out/d2.png', 20)
    if 't' in k: camera((0, 0, 14.5), -48, 6, 9.5, 900, 800); shoot(os.path.dirname(os.path.abspath(__file__)) + '/out/d3.png', 32)
