"""Second generation of the wardrobe: clean cuts, one idea per person, own footwear"""
from people import *
from arms import *
from sixm import grip as grip0, extras, tap, start, finish, teamlook, RUNF, gunat, hand
import bmesh
def cut(o, p, n, test=None):
    """a straight, clean cut: everything on the side n points to goes away"""
    b = bmesh.new(); b.from_mesh(o.data); p, n = Vector(p), Vector(n).normalized(); F = [f for f in b.faces if test is None or test(f.calc_center_median())]; G_ = list({v for f in F for v in f.verts}) + list({e for f in F for e in f.edges}) + F; bmesh.ops.bisect_plane(b, geom=G_, plane_co=p, plane_no=n, dist=1e-4)
    b.faces.ensure_lookup_table(); D_ = [f for f in b.faces if (f.calc_center_median() - p).dot(n) > 1e-3 and (test is None or test(f.calc_center_median()))]; bmesh.ops.delete(b, geom=D_, context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(o.data); b.free(); o.data.shade_smooth()
def linestripe(name, base, line, gap=.17, w=.075, rough=.55):
    """two straight stripes, painted by distance, so the edges stay sharp"""
    m = Mat(name); n1 = m.noise(1.1, 7, .6); c = m.mix(m.rng(n1, .3, .7), tuple(q * .78 for q in base), tuple(min(1, q * 1.22) for q in base)); d = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('ABSOLUTE', m.attr('sd')), gap)); c = m.mix(m.rng(d, w - .012, w + .012, 1, 0), c, line); a = m.ao(1.3, .15, .92); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, a), .85), c, tuple(q * .16 for q in base)); return m.set(col=c, rough=rough, sheen=.3, spec=.4, nrm=m.bump(m.noise(20, 4, .6), .12, .02))
class Wear(Tailor):
    def shirt(s, m, bottom=10.2, sleeve=.9, off=.13, open_=0, neck=16.2, fold=.8, sleeves=True, trim=None, th=.09, smooth=6, stripes=False, puff=0):
        """one garment: laid over the body, smoothed, creased, then cut straight at wrist, hem, neck and front"""
        h = s.h; V = h.V; z = s.z; arm = ('upperarm', 'lowerarm', 'shoulder01', 'clavicle', 'wrist'); names = TORSO + (arm if sleeves is True else arm[:1] + arm[2:4]); keep = [f for f in h.G['body'] if all(dom(h, i).startswith(names) and z(bottom) - .9 < V[i][2] < z(neck) + .8 for i in f)]; ar = {sd: s.arm(sd) for sd in 'RL'}
        def bulk(v): 
            p = Vector(v); r = off
            for sd in 'RL':
                f = ar[sd][2]; t = (p - f.o).dot(f.z)
                if t > 0 and v[0] * ar[sd][3] > 2.2 * s.k: r += puff * math.exp(-((t - (f.len - sleeve - .35)) / .45) ** 2)
            return r
        O = np.array([bulk(v) for v in V])[:, None]; o = h.sub('shirt', keep, V + h.N * O, m, rig=False); mod(o, 'SMOOTH', factor=.5, iterations=smooth); mod(o, 'SUBSURF', levels=2, render_levels=2); bake(o); me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); d = np.zeros(n); els = [ar[sd][2].o for sd in 'RL']; sds = np.full(n, 9., np.float32)
        for i, (x, y, zz) in enumerate(co.tolist()):
            p = Vector((x, y, zz)); de = min((p - q).length for q in els); w = .18 + .9 * math.exp(-(de / .8) ** 2) + .55 * math.exp(-((zz - z(11.2)) / .8) ** 2) * (abs(x) < 2.3); q = mn.noise((x * .8, y * .8, (zz + .5 * abs(x)) * 1.9)); d[i] = fold * w * (.11 * max(-.4, 1 - abs(q) * 2.6) + .03 * mn.noise((x * 1.6, y * 1.6, zz * 3.2)))
            if stripes and abs(x) > 1.2 * s.k:
                B0, fa, fw, sx = ar['R' if x < 0 else 'L']; t = (p - fa.o).dot(fa.z) / fa.len; u = max(0, min(1, (t - .75) / .5)); A = []
                for f in (fa, fw): q = p - f.at((p - f.o).dot(f.z)); A.append((math.atan2(q.dot(f.y) * sx * -1, q.dot(f.x)), q.length))
                sds[i] = abs(A[0][0] * (1 - u) + A[1][0] * u) * (A[0][1] * (1 - u) + A[1][1] * u)
        co += no * d[:, None].astype(np.float32); me.vertices.foreach_set('co', co.ravel()); me.update(); me.attributes.new('sd', 'FLOAT', 'POINT').data.foreach_set('value', sds)
        cut(o, (0, 0, z(bottom)), (0, 0, -1), lambda c: abs(c.x) < 2.6); cut(o, (0, -.1, z(neck)), (0, -.32, 1), lambda c: abs(c.x) < 1.2 * s.k and c.z > z(14.6))
        for sd in 'RL':
            f, fa, sx = ar[sd][2], ar[sd][1], ar[sd][3]
            if sleeves is True: cut(o, f.at(f.len - sleeve), f.z, lambda c, f=f, sx=sx: c.x * sx > 2.4 * s.k and (c - f.o).dot(f.z) > -.3)
            else: cut(o, fa.at(fa.len * sleeves), fa.z, lambda c, fa=fa, sx=sx: c.x * sx > 1.6 * s.k and (c - fa.o).dot(fa.z) > -.8 and (c - fa.at((c - fa.o).dot(fa.z))).length < 1.25 * s.k)
        if open_:
            a = z(bottom); H = z(neck) - a
            for g in (-1, 1): cut(o, (g * open_[0], 0, a), Vector((-g * H, 0, g * g * (open_[1] - open_[0]))).normalized() * 1, lambda c, g=g: c.y < -.25 and c.x * g > 0 and c.x * g < 2)
        s.edges = trim(o) if trim else []
        mod(o, 'SOLIDIFY', thickness=th, offset=1); mod(o, 'BEVEL', width=.02, segments=2, limit_method='ANGLE', angle_limit=1.0); return h.skinned(o)
    def cuff(s, sd, m, a, b, off, th=.12, bv=.05):
        B, fa, fw, sx = s.arm(sd); l = fw.len; o, _ = plate(B, fw, [(l * a, -180, 180), (l * b, -180, 180)], off, th, m, 44, 6, 3, bv, closed=True, far=3); return s.add(o, 'lowerarm02.' + sd)
    def hem(s, m, z0, z1, off, th=.12): o, _ = plate(s.T, s.fr, [(s.z(z0), -180, 180), (s.z(z1), -180, 180)], off, th, m, 60, 5, 6, .05, closed=True); return s.add(o, 'spine05')
    def handwear(s, sd, m, cuffm=None, off=.05, bare=()):
        h = s.h; V = h.V; sx = -1 if sd == 'R' else 1; wn = ('wrist.' + sd, 'finger', 'metacarpal'); wr = s.J('wrist.' + sd); f_ = s.arm(sd)[2]; F = [f for f in h.G['body'] if V[f[0]][0] * sx > 0 and all(dom(h, i).startswith(wn) or dom(h, i) == 'lowerarm02.' + sd for i in f) and not (bare and all(any(b in dom(h, i) for b in bare) for i in f))]; g = h.sub('glove', F, V + h.N * off, m, rig=False); mod(g, 'SUBSURF', levels=1, render_levels=1); bake(g); cut(g, wr - f_.z * .80, -f_.z); mod(g, 'SOLIDIFY', thickness=.04, offset=1); h.skinned(g)
        if cuffm: s.cuff(sd, cuffm, .80, .97, .10, .08, .03)
    def legs(s, m, bottom=2.5, loose=1., fold=1., stripes=False, taper=1., top=10.75, flare=0):
        h = s.h; V = h.V; hz = s.z(top); q_ = s.J('lowerleg01.R').z / 5.71
        def off(v): z = v[2] / q_; return loose * (.13 + .08 * math.exp(-((z - 9) / 1.6) ** 2) + .11 * math.exp(-((z - 6.6) / 1.0) ** 2) + (.20 if bottom > 2 else .16) * math.exp(-((z - (4.1 if bottom > 2 else 2.0)) / .7) ** 2)) - (.05 * max(0, min(1, (3.2 - z) / .4)) if bottom > 2 else 0) - (.05 if top < 11 else -.06) * max(0, z - 10) + flare * max(0, min(1, (3.1 - z) / 1.7))
        o = shell(h, lambda v: (bottom - .5) * q_ < v[2] < hz + .5 and abs(v[0]) < 3.4, off, m, 'pants', sub=0, th=0); mod(o, 'SMOOTH', factor=.5, iterations=4); mod(o, 'SUBSURF', levels=3, render_levels=3); bake(o); me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); d = np.zeros(n); sd = np.full(n, 9., np.float32); bz = 4.1 if bottom > 2 else 1.9; LG = {g: tuple(np.array([[p.z, p.x, p.y] for p in (s.J('foot.' + a), s.J('lowerleg01.' + a), s.J('upperleg02.' + a), s.J('upperleg01.' + a) + Vector((0, 0, .6)))]).T) for g, a in ((-1, 'R'), (1, 'L'))}
        for i, (x, y, z) in enumerate(co.tolist()):
            z /= q_; g = 1 if x > 0 else -1; back = max(0, min(1, (y + .2) / .8 + .3)); w = .16 + .8 * math.exp(-((z - 5.4) / 1.1) ** 2) * (.35 + .65 * back) + .9 * math.exp(-((z - bz) / .6) ** 2) + .7 * math.exp(-((z - 9.4) / .8) ** 2) * math.exp(-(x / 1.7) ** 2); tilt = .55 * (x - g * 1.7) + .35 * y; q = mn.noise((x * .55 + g * 7, y * .55, (z + tilt) * 1.9)); d[i] = fold * (w * (.15 * max(-.4, 1 - abs(q) * 2.6) + .04 * mn.noise((x * 1.3 + 9, y * 1.3, (z - tilt) * 3.6))) + .03 * mn.noise((x * .8, y * .8, z * .35)))
            if stripes: J_ = LG[g]; zz_ = z * q_; t_ = np.interp(zz_, J_[0], J_[1]), np.interp(zz_, J_[0], J_[2]); dx, dy = (x - t_[0]) * g, y - t_[1]; sd[i] = abs(math.atan2(dy, dx)) * math.hypot(dx, dy)
        co += no * d[:, None].astype(np.float32); me.vertices.foreach_set('co', co.ravel()); me.update(); me.attributes.new('sd', 'FLOAT', 'POINT').data.foreach_set('value', sd); cut(o, (0, 0, bottom * q_), (0, 0, -1)); cut(o, (0, 0, hz), (0, 0, 1)); mod(o, 'SOLIDIFY', thickness=.07, offset=0); bake(o); return h.weightlike(o)
    # ---------- footwear ----------
    def last(s, sd, m, P, sole, solem, name='shoe', vox=.07):
        """lofted shoe. P: [(y, half width, height)], sole: (thickness, overhang, heel)"""
        h = s.h; an = s.J('foot.' + sd); tw = -.10 if sd == 'R' else .10; X0, Y0 = an.x, an.y; seg = 28; V = []; F = []; t0 = sole[0]
        for y, w, z in P:
            for k in range(seg): t = 2 * math.pi * k / seg; c, q = math.cos(t), math.sin(t); V.append((X0 + w * math.copysign(abs(c) ** .66, c) + tw * y, Y0 + y, t0 + (z - t0) * (.5 + .5 * math.copysign(abs(q) ** (.85 if q > 0 else .35), q))))
        n = len(P)
        for i in range(n - 1):
            for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
        F += [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))]; o = mesh(name, V, F, m); fixn(o); mod(o, 'REMESH', mode='VOXEL', voxel_size=vox); mod(o, 'SMOOTH', factor=.5, iterations=6); bake(o); o.data.shade_smooth(); o.data.materials.clear(); o.data.materials.append(m); e = sole[1]
        yy = np.linspace(P[0][0] - e, P[-1][0] + e, 26); wd = lambda y: np.interp(y, [p[0] for p in P], [p[1] for p in P]) + e; rnd_ = lambda y: math.sqrt(max(0, 1 - max(0, (P[0][0] + .55 - y) / (.55 + e)) ** 2)) * math.sqrt(max(0, 1 - max(0, (y - P[-1][0] + .45) / (.45 + e)) ** 2)); R_ = [(X0 + max(.05, wd(y) * rnd_(y)) + tw * y, Y0 + y) for y in yy]; L_ = [(X0 - max(.05, wd(y) * rnd_(y)) + tw * y, Y0 + y) for y in yy[::-1]]; Q = R_ + L_; k = len(Q); tz = lambda y: t0 + .06 + .10 * max(0, (Y0 + P[0][0] + 1. - y))
        Vv = [(x, y, 0.0 + .12 * max(0, (Y0 + P[0][0] + .8 - y)) ** 1.5) for x, y in Q] + [(x, y, tz(y)) for x, y in Q]; sl = mesh('sole', Vv, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], solem); fixn(sl); bevel(sl, .045, 2, .8); L = [o, sl]
        if sole[2]: L.append(box(2 * wd(P[-1][0] - .5), 1.15, sole[2], solem, (X0 + tw * .3, Y0 + P[-1][0] - .52, sole[2] / 2 - .02), bv=.05))
        return L, BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]), (X0, Y0, tw)
    BOOT = [(-2.85, .34, .55), (-2.65, .62, .74), (-2.2, .78, .90), (-1.6, .80, 1.02), (-1.0, .72, 1.30), (-.4, .68, 1.68), (.2, .67, 1.72), (.60, .58, 1.6), (.82, .38, 1.3)]
    def over(s, b, X0, Y0, tw, t, w, m, th=.07, off=.02, a=108): fy = Frame((X0, Y0 - 1.0, .7), (tw, 1, 0), (0, 0, 1)); return strap(b, [(fy.at(t), fy.dir(math.radians(q))) for q in np.linspace(-a, a, 7)], w, m, th, off, False, 30, 3)
    def laces(s, b, X0, Y0, tw, m, t0=-.55, t1=.55, n=5, w=34):
        fy = Frame((X0, Y0 - 1.0, .7), (tw, 1, 0), (0, 0, 1)); L = []; pt = lambda t, a: (lambda c, d: (b.ray_cast(c + d * 3, -d, 3)[0] or c + d * .5) + d * .05)(fy.at(t), fy.dir(math.radians(a)))
        for i in range(n):
            t = t0 + (t1 - t0) * i / (n - 1); u = t0 + (t1 - t0) * min(n - 1, i + 1) / (n - 1)
            for g in (-1, 1): L.append(tube([tuple(pt(t, g * w)), tuple(pt((t + u) / 2, 0)), tuple(pt(u, -g * w))], .04, m, 3))
        return L
    def shaft2(s, sd, m, top, off=.09, wide=0, rows=None, cap=None, frm=.32, th=.13):
        B, hip, kn, an, sx = s.leg(sd); fs = Frame(an, kn - an, (0, -1, 0)); l = fs.len; o, at = plate(B, fs, [(frm, -180, 180), (l * top, -180, 180)], off, th, m, 48, 14, 4, .05, closed=True, far=4); L = [o]
        if cap: q, _ = plate(B, fs, [(l * (top - cap[1]), -180, 180), (l * (top + .02), -180, 180)], off + .06, cap[2], cap[0], 48, 4, 4, .07, closed=True, far=4); L.append(q)
        return L, B, fs, at
    def feet(s, kind, M, **k):
        h = s.h; q = k.get('size', 1.); P = [(y * q, w * k.get('wide', 1), z * k.get('high', 1)) for y, w, z in s.BOOT]
        for sd in 'RL':
            if kind == 'work':  # Borsuk: heavy brown work boot, two buckles, wool top
                L, b, a = s.last(sd, k['m'], [(y, w * 1.10, z) for y, w, z in P], (.34, .09, .42), M['rubber']); fr = Frame((a[0] - a[2] * 1.8, a[1] - 1.75, .40), (0, 0, 1), (-a[2], -1, 0)); L.append(plate(b, fr, [(0, -98, 98), (.24, -94, 94), (.44, -74, 74)], .015, .07, M['steel'], 26, 8, 3, .03, far=3)[0])
                S_, B, fs, at = s.shaft2(sd, k['m'], .56, cap=(k['top'], .10, .26)); l = fs.len
                for t in (.20, .36): st, sa = strap(B, [(fs.at(l * t), fs.dir(x)) for x in N8], .30, M['leather'], .08, .22, True, 40, 4); S_ += [st, orient(box(.36, .42, .1, M['brass'], bv=.04), *sa(.80 if sd == 'R' else .30))]
            elif kind == 'field':  # Yastreb: laced soft boots, low and quiet
                L, b, a = s.last(sd, k['m'], P, (.22, .05, 0), M['rubber']); L += s.laces(b, *a, k['lace'], -.75, .75, 6); S_, B, fs, at = s.shaft2(sd, k['m'], .46, .08, cap=(k['top'], .07, .10))
            elif kind == 'tsarvul':  # Kuker: leather moccasins over white wool wraps, tied with cord
                L, b, a = s.last(sd, k['m'], [(-3.05, .10, 1.02), (-2.85, .34, .98), (-2.5, .62, .80), (-2.0, .78, .72), (-1.4, .78, .80), (-.8, .70, .95), (0, .68, .95), (.55, .56, .92), (.78, .36, .8)], (.10, .02, 0), k['m']); wl, b2, _ = s.last(sd, k['wool'], [(-2.3, .5, .75), (-1.8, .66, .95), (-1.0, .64, 1.25), (-.3, .62, 1.7), (.3, .60, 1.7), (.62, .45, 1.45)], (.2, 0, 0), k['wool'], 'sock'); L += wl[:1]; bpy.data.objects.remove(wl[1]); L += [tube([tuple(Vector((a[0] + g * .70, a[1] - 1.6, .70))), tuple(Vector((a[0], a[1] - 1.1, 1.36))), tuple(Vector((a[0] - g * .70, a[1] - .2, .95)))], .045, k['cord'], 3) for g in (-1, 1)]
                S_, B, fs, at = s.shaft2(sd, k['wool'], .66, .12, th=.12); l = fs.len
                for g in (-1, 1): N_ = 60; pts = []; 
                for g in (-1, 1): S_.append(tube([tuple(at((.5 + g * (.5 * i / 5)) % 1, .04 + .92 * i / 26, .04)[0]) for i in range(27)], .045, k['cord'], 3))
            elif kind == 'sneaker':  # Panela: white trainers with a thick sole
                L, b, a = s.last(sd, k['m'], [(y * q, w * k.get('wide', 1), z) for y, w, z in [(-2.75, .38, .62), (-2.5, .66, .82), (-2.0, .80, .92), (-1.4, .78, 1.04), (-.8, .68, 1.30), (-.2, .64, 1.46), (.35, .62, 1.48), (.72, .46, 1.36)]], (.36, .07, 0), k['sole']); L += s.laces(b, *a, k['lace'], -.55, .35, 5, 30); fr = Frame((a[0], a[1] - 1.0, .7), (a[2], 1, 0), (0, 0, 1))
                for t in (-.25, .15): L.append(strap(b, [(fr.at(t + .22 * i), fr.dir(math.radians(-(42 + 26 * i) if sd == 'R' else (42 + 26 * i)))) for i in range(3)], .16, k['line'], .03, .015, False, 16, 3)[0])
                col, _ = plate(b, Frame((a[0], a[1] - .05, 1.12), (0, 0, 1), (0, -1, 0)), [(0, -180, 180), (.22, -180, 180)], .02, .10, k['line'], 40, 3, 3, .04, closed=True, far=2); L.append(col); S_ = []
            elif kind == 'chunky':  # Panela: huge layered trainers
                P2 = [(-3.10, .42, .92), (-2.85, .74, 1.10), (-2.3, .90, 1.20), (-1.6, .88, 1.32), (-.9, .78, 1.58), (-.2, .74, 1.80), (.40, .72, 1.84), (.95, .56, 1.70)]
                L, b, a = s.last(sd, k['m'], P2, (.60, .15, 0), k['sole']); sl = L[1]; c0 = sum((v.co for v in sl.data.vertices), Vector()) / len(sl.data.vertices)
                for z0, z1, g_, mt in ((-.02, .16, 1.035, k['dark']), (.31, .39, 1.03, k['accent'])):  # outsole and a coloured seam round the midsole
                    c = sl.copy(); c.data = sl.data.copy(); bpy.context.collection.objects.link(c); zz = [v.co.z for v in c.data.vertices]; lo, hi = min(zz), max(zz); md = (lo + hi) / 2
                    for v in c.data.vertices: top = v.co.z > md; v.co.x = c0.x + (v.co.x - c0.x) * (g_ + .015); v.co.y = c0.y + (v.co.y - c0.y) * g_; v.co.z = (z1 if top else z0) + .10 * max(0, (c0.y - 1.4 - v.co.y))
                    c.data.materials.clear(); c.data.materials.append(mt); L.append(c)
                fr = Frame((a[0] - a[2] * 1.9, a[1] - 1.9, .62), (0, 0, 1), (-a[2], -1, 0)); L.append(plate(b, fr, [(0, -112, 112), (.20, -108, 108), (.40, -70, 70)], .02, .07, k['grey'], 30, 8, 3, .03, far=3)[0])
                fh = Frame((a[0], a[1] + .1, .62), (0, 0, 1), (0, 1, 0)); L.append(plate(b, fh, [(0, -84, 84), (.55, -78, 78), (.95, -46, 46)], .02, .09, k['grey'], 26, 10, 3, .03, far=3)[0]); L.append(plate(b, fh, [(.15, -40, 40), (.60, -34, 34)], .11, .07, k['accent'], 18, 6, 3, .02, far=3)[0])
                fy = Frame((a[0], a[1] - 1.0, .9), (a[2], 1, 0), (0, 0, 1))
                for g in (-1, 1):
                    for t in (-.85, -.25): L.append(strap(b, [(fy.at(t + .16 * i), fy.dir(math.radians(g * (36 + 24 * i)))) for i in range(4)], .20, k['grey'], .06, .02, False, 18, 3)[0])
                L += s.laces(b, *a, k['lace'], -.80, .45, 6, 32); col, _ = plate(b, Frame((a[0], a[1] - .05, 1.42), (0, 0, 1), (0, -1, 0)), [(0, -180, 180), (.30, -180, 180)], .03, .16, k['line'], 40, 3, 3, .06, closed=True, far=2); L.append(col); S_ = []
            elif kind == 'sleek':  # Samodiva: slim pointed ankle boots
                L, b, a = s.last(sd, k['m'], [(y * q, w, z) for y, w, z in [(-2.80, .16, .32), (-2.5, .36, .44), (-1.95, .53, .60), (-1.35, .55, .86), (-.75, .51, 1.25), (-.1, .49, 1.58), (.35, .47, 1.60), (.62, .36, 1.45)]], (.12, .02, .26), k['sole']); S_, B, fs, at = s.shaft2(sd, k['m'], .32, .025, frm=.16, th=.06); L.append(strap(b, [(Frame((a[0], a[1] - .1, 1.30), (0, .25, 1), (0, -1, 0)).at(0), Frame((a[0], a[1] - .1, 1.30), (0, .25, 1), (0, -1, 0)).dir(x)) for x in N8], .10, k['gold'], .05, .03, True, 36, 3)[0])
            elif kind == 'combat':  # Iskra: tall black boots, yellow laces, thick sole
                L, b, a = s.last(sd, k['m'], P, (.34, .07, .36), M['rubber']); L += s.laces(b, *a, k['lace'], -.75, .75, 6); S_, B, fs, at = s.shaft2(sd, k['m'], k.get('top', .66), k.get('fit', .09), cap=(k['m'], .05, .09), th=k.get('th', .13))
                for i in range(8): v = .10 + .10 * i; S_ += [tube([tuple(at(.5 - g * .05, v, .03)[0]), tuple(at(.5, v + .045, .06)[0]), tuple(at(.5 + g * .05, v + .09, .03)[0])], .038, k['lace'], 3) for g in (-1, 1)]
            else:  # Samodiva: soft white winter boots with a fur top
                L, b, a = s.last(sd, k['m'], [(y, w * .94, z) for y, w, z in P], (.24, .05, .26), k['sole']); S_, B, fs, at = s.shaft2(sd, k['m'], .62, .13, cap=(k['m'], .10, .16), th=.15); l = fs.len; st, sa = strap(B, [(fs.at(l * .16), fs.dir(x)) for x in N8], .16, k['tie'], .06, .27, True, 40, 4); S_.append(st); h.fleece.append(('shag', None, k['fur'], .34, 650)); 
            j = join(L, 'shoe' + sd); h.rigid(j, 'foot.' + sd)
            if S_: j2 = join(S_, 'shaft' + sd); s.add(j2, 'lowerleg01.' + sd)
            if kind == 'winter':
                h.fleece.pop(); q2, _ = plate(B, fs, [(l * .56, -180, 180), (l * .66, -180, 180)], .30, .06, k['m'], 44, 3, 3, .02, closed=True, far=4); s.add(q2, 'lowerleg01.' + sd); h.fleece.append(('shag', q2, k['fur'], .42, 650))
