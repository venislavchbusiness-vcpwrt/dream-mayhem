"""The workshop: a real human body, dressed and armed in Blender. Units: 1 = 10 cm, the merc looks along -Y, his left is +X."""
import bpy, math, json, random, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + '/mh/makehuman/data/'
R = random.Random(7); S = None
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; return S
def link(o): S.collection.objects.link(o); return o
def upd(): bpy.context.view_layer.update()
# ---------- materials ----------
class Mat:
    """a small language for node materials: m.noise(...), m.mix(...), m.out(...)"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.p = s.t.nodes['Principled BSDF']; s.co = None
    def n(s, k, **kw):
        q = s.t.nodes.new('ShaderNode' + k)
        for a, v in kw.items(): setattr(q, a, v)
        return q
    def l(s, a, b): s.t.links.new(a, b); return b
    def put(s, sock, v):
        if v is None: return
        if hasattr(v, 'is_output') or isinstance(v, bpy.types.NodeSocket): s.l(v, sock)
        else:
            if hasattr(sock.default_value, '__len__') and not hasattr(v, '__len__'): v = (v,) * len(sock.default_value)
            if hasattr(sock.default_value, '__len__') and len(sock.default_value) == 4 and len(v) == 3: v = (*v, 1)
            sock.default_value = v
    def coord(s, k='Object'):
        if k == 'Object':
            if s.co is None: s.co = s.n('Attribute'); s.co.attribute_name = 'rest'
            return s.co.outputs['Vector']
        if s.co is None: s.co = s.n('TexCoord')
        return s.co.outputs[k]
    def map(s, scale, k='Object', rot=(0, 0, 0), loc=(0, 0, 0)):
        q = s.n('Mapping'); s.put(q.inputs['Vector'], s.coord(k)); q.inputs['Scale'].default_value = scale if hasattr(scale, '__len__') else (scale,) * 3; q.inputs['Rotation'].default_value = rot; q.inputs['Location'].default_value = loc; return q.outputs[0]
    def noise(s, scale, detail=5, rough=.55, vec=None, dist=0):
        q = s.n('TexNoise'); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail; q.inputs['Roughness'].default_value = rough; q.inputs['Distortion'].default_value = dist; s.put(q.inputs['Vector'], vec or s.coord()); return q.outputs['Fac'] if 'Fac' in q.outputs else q.outputs[0]
    def voro(s, scale, feature='F1', vec=None, out='Distance', rnd=1):
        q = s.n('TexVoronoi', feature=feature); q.inputs['Scale'].default_value = scale; q.inputs['Randomness'].default_value = rnd; s.put(q.inputs['Vector'], vec or s.coord()); return q.outputs[out]
    def ramp(s, f, *stops):
        q = s.n('ValToRGB'); s.put(q.inputs[0], f); e = q.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for a, (pos, c) in zip(e, stops): a.position = pos; a.color = (*c, 1) if hasattr(c, '__len__') else (c, c, c, 1)
        return q.outputs[0]
    def rng(s, f, a, b, c=0, d=1):
        q = s.n('MapRange'); s.put(q.inputs[0], f)
        for i, v in enumerate((a, b, c, d)): q.inputs[i + 1].default_value = v
        return q.outputs[0]
    def math(s, op, a, b=None, c=None):
        q = s.n('Math', operation=op)
        for i, v in enumerate((a, b, c)): s.put(q.inputs[i], v)
        return q.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        q = s.n('Mix', data_type='RGBA', blend_type=mode, clamp_result=True); s.put(q.inputs[0], f); s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
    def bump(s, h, strength=.3, dist=.05, nrm=None):
        q = s.n('Bump'); q.inputs['Strength'].default_value = strength; q.inputs['Distance'].default_value = dist; s.put(q.inputs['Height'], h)
        if nrm is not None: s.put(q.inputs['Normal'], nrm)
        return q.outputs[0]
    def edge(s, r=.05, lo=.02, hi=.2):
        """1 on worn edges"""
        b = s.n('Bevel', samples=4); b.inputs['Radius'].default_value = r; g = s.n('NewGeometry'); d = s.n('VectorMath', operation='DOT_PRODUCT'); s.put(d.inputs[0], b.outputs[0]); s.put(d.inputs[1], g.outputs['Normal']); return s.rng(s.math('SUBTRACT', 1, d.outputs['Value']), lo, hi)
    def ao(s, dist=.6, lo=.25, hi=.9):
        q = s.n('AmbientOcclusion', samples=6); q.inputs['Distance'].default_value = dist; return s.rng(q.outputs['AO'], lo, hi)
    def attr(s, name, out='Fac'): q = s.n('Attribute'); q.attribute_name = name; return q.outputs[out]
    def set(s, **k):
        names = dict(col='Base Color', rough='Roughness', metal='Metallic', nrm='Normal', sss='Subsurface Weight', sssc='Subsurface Scale', coat='Coat Weight', coatr='Coat Roughness', emit='Emission Color', emits='Emission Strength', sheen='Sheen Weight', spec='Specular IOR Level', alpha='Alpha', aniso='Anisotropic')
        for a, v in k.items(): s.put(s.p.inputs[names[a]], v)
        return s.m
def metal(name, col, wear=(.62, .6, .56), rough=.42, metalness=.85, dirt=(.06, .045, .035), scratch=1., wr=.05, paint=False):
    m = Mat(name); n1 = m.noise(1.7, 8, .62); n2 = m.noise(9, 6, .7); base = m.mix(m.rng(n1, .3, .7), tuple(c * .72 for c in col), tuple(min(1, c * 1.22) for c in col))
    e = m.edge(wr, .015, .16); chip = m.rng(m.math('ADD', m.math('MULTIPLY', e, 1.15 * scratch), m.math('SUBTRACT', n2, .62)), .38, .5)
    scr = m.rng(m.noise(5, 3, .5, m.map((1, 14, 1), rot=(.4, .3, .8))), .69, .73); chip = m.math('MAXIMUM', chip, m.math('MULTIPLY', scr, .55 * scratch)); chip = m.math('MINIMUM', chip, 1)
    c = m.mix(chip, base, wear); a = m.ao(.7); grime = m.math('MULTIPLY', m.math('SUBTRACT', 1, a), m.rng(n1, .2, .6, .55, 1)); c = m.mix(grime, c, dirt)
    return m.set(col=c, metal=m.mix(chip, metalness if not paint else 0., 1.), rough=m.math('ADD', m.rng(n2, .2, .8, rough - .12, rough + .16), m.math('MULTIPLY', grime, .3)), nrm=m.bump(m.math('ADD', m.math('MULTIPLY', n2, .35), m.math('MULTIPLY', chip, -.6)), .22, .02))
def cloth(name, col, weave=38, dirt=(.05, .042, .035), rough=.9, fold=.0, var=.3, sheen=.25):
    m = Mat(name); n1 = m.noise(1.1, 7, .6); n2 = m.noise(14, 4, .6); c = m.mix(m.rng(n1, .3, .7), tuple(q * (1 - var) for q in col), tuple(min(1, q * (1 + var)) for q in col))
    e = m.edge(.06, .03, .3); c = m.mix(m.math('MULTIPLY', e, .4), c, tuple(min(1, q * 1.9 + .05) for q in col)); a = m.ao(1.3, .15, .92); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, a), .9), c, dirt)
    w = m.n('TexWave', wave_type='BANDS', bands_direction='DIAGONAL'); w.inputs['Scale'].default_value = weave; m.put(w.inputs['Vector'], m.coord()); h = m.math('ADD', m.math('MULTIPLY', w.outputs[1], .12), m.math('MULTIPLY', n2, .5))
    return m.set(col=c, rough=rough, nrm=m.bump(h, .35, .03), sheen=sheen, spec=.25)
def leather(name, col, rough=.5):
    m = Mat(name); n1 = m.noise(1.6, 7, .6); v = m.voro(26, 'DISTANCE_TO_EDGE'); e = m.edge(.07, .02, .25); c = m.mix(m.rng(n1, .3, .7), tuple(q * .6 for q in col), tuple(min(1, q * 1.3) for q in col)); c = m.mix(m.math('MULTIPLY', e, .55), c, tuple(min(1, q * 2.3 + .05) for q in col)); a = m.ao(.6, .2, .85); c = m.mix(m.math('SUBTRACT', 1, a), c, (.02, .014, .01))
    return m.set(col=c, rough=m.rng(n1, .2, .8, rough - .1, rough + .2), nrm=m.bump(m.math('ADD', m.math('MULTIPLY', m.rng(v, 0, .12), .4), n1), .25, .03))
def glow(name, col, k=6): m = Mat(name); return m.set(col=(0, 0, 0), emit=col, emits=k)
def hairmat(name, a, b, rough=.35):
    m = Mat(name); h = m.n('HairInfo'); q = m.mix(h.outputs['Random'], a, b); return m.set(col=m.mix(m.rng(h.outputs['Intercept'], 0, .6), tuple(c * .45 for c in a), q), rough=rough, spec=.5)
# ---------- meshes ----------
def mesh(name, V, F, mat=None, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); m.validate(); m.update()
    if smooth: m.shade_smooth()
    o = link(bpy.data.objects.new(name, m))
    if mat: m.materials.append(mat)
    return o
def mod(o, k, **kw):
    q = o.modifiers.new(k.lower(), k)
    for a, v in kw.items(): setattr(q, a, v)
    return q
def bevel(o, w=.03, seg=2, ang=.6): return mod(o, 'BEVEL', width=w, segments=seg, limit_method='ANGLE', angle_limit=ang, harden_normals=False)
def bake(o):
    """modifiers become real geometry"""
    upd(); g = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(g); m = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=g); o.modifiers.clear(); o.data = m; return o
def box(sx, sy, sz, mat, loc=(0, 0, 0), rot=(0, 0, 0), bv=.05, seg=2, taper=1., name='box'):
    x, y, z = sx / 2, sy / 2, sz / 2; t = taper
    V = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * t, -y * t, z), (x * t, -y * t, z), (x * t, y * t, z), (-x * t, y * t, z)]
    o = mesh(name, V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat); o.location = loc; o.rotation_euler = rot
    if bv: bevel(o, bv, seg)
    return o
def prism(P, depth, mat, loc=(0, 0, 0), rot=(0, 0, 0), bv=.04, seg=2, name='prism'):
    """an outline in X/Z pulled out along Y"""
    n = len(P); V = [(x, -depth / 2, z) for x, z in P] + [(x, depth / 2, z) for x, z in P]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = mesh(name, V, F, mat); o.location = loc; o.rotation_euler = rot; fixn(o)
    if bv: bevel(o, bv, seg)
    return o
def fixn(o):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); return o
def lathe(P, mat, axis='X', seg=40, loc=(0, 0, 0), rot=(0, 0, 0), name='lathe', bv=.02, cap=True):
    """a profile [(along, radius)] spun round"""
    V = []; F = []; n = len(P)
    for a, r in P:
        for k in range(seg):
            t = k / seg * 2 * math.pi; u, v = r * math.cos(t), r * math.sin(t); V.append({'X': (a, u, v), 'Y': (u, a, v), 'Z': (u, v, a)}[axis])
    for i in range(n - 1):
        for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    if cap: F += [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))]
    o = mesh(name, V, F, mat); o.location = loc; o.rotation_euler = rot; fixn(o)
    if bv: bevel(o, bv, 2, .5)
    return o
def tube(P, r, mat, res=6, name='tube', cyc=False, flat=None):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new('BEZIER'); s.bezier_points.add(len(P) - 1); s.use_cyclic_u = cyc
    for b, p in zip(s.bezier_points, P): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = link(bpy.data.objects.new(name, c)); c.materials.append(mat); return o
def join(L, name='part'):
    """many objects into one mesh, modifiers applied"""
    upd(); g = bpy.context.evaluated_depsgraph_get(); import bmesh; B = bmesh.new(); mats = []
    for o in L:
        e = o.evaluated_get(g); m = bpy.data.meshes.new_from_object(e, depsgraph=g); m.transform(o.matrix_world); ix = []
        for q in m.materials:
            if q not in mats: mats.append(q)
            ix.append(mats.index(q))
        n0 = len(B.faces); B.from_mesh(m); B.faces.ensure_lookup_table()
        for f in B.faces[n0:]: f.material_index = ix[f.material_index] if ix else 0
    m = bpy.data.meshes.new(name); B.to_mesh(m); B.free()
    for q in mats: m.materials.append(q)
    for o in L: bpy.data.objects.remove(o)
    return link(bpy.data.objects.new(name, m))
# ---------- the body ----------
class Human:
    def __init__(s, targets, mat):
        V = []; s.G = {}; g = ''
        for l in open(D + '3dobjs/base.obj'):
            p = l.split()
            if not p: continue
            if p[0] == 'v': V.append([float(q) for q in p[1:4]])
            elif p[0] == 'g': g = p[1]
            elif p[0] == 'f': s.G.setdefault(g, []).append([int(q.split('/')[0]) - 1 for q in p[1:]])
        V = np.array(V)
        for f, w in targets.items():
            for side in ((f.replace('*', 'l'), f.replace('*', 'r')) if '*' in f else (f,)):
                for q in ((side.replace('@', 'left'), side.replace('@', 'right')) if '@' in side else (side,)):
                    A = np.array([[float(x) for x in l.split()] for l in open(D + 'targets/' + q + '.target') if l[0] != '#' and len(l.split()) == 4])
                    if A.size: V[A[:, 0].astype(int)] += w * A[:, 1:]
        V = V[:, [0, 2, 1]] * np.array([1, -1, 1]); V[:, 2] -= V[np.unique(np.array(s.G['body']))][:, 2].min(); s.V = V
        rig = json.load(open(D + 'rigs/default.mhskel')); J = {k: V[v].mean(0) for k, v in rig['joints'].items()}; s.J = J
        a = bpy.data.armatures.new('rig'); s.rig = link(bpy.data.objects.new('rig', a)); bpy.context.view_layer.objects.active = s.rig; bpy.ops.object.mode_set(mode='EDIT')
        for k, b in rig['bones'].items():
            e = a.edit_bones.new(k); e.head = J[b['head']]; e.tail = J[b['tail']]
            P = [Vector(J[q]) for q in rig['planes'][b['rotation_plane']]] if b['rotation_plane'] in rig['planes'] else None
            if P: 
                nv = (P[1] - P[0]).cross(P[2] - P[1])
                if nv.length > 1e-5: e.align_roll(nv)
        for k, b in rig['bones'].items():
            if b['parent']: a.edit_bones[k].parent = a.edit_bones[b['parent']]
        bpy.ops.object.mode_set(mode='OBJECT'); s.W = json.load(open(D + 'rigs/default_weights.mhw'))['weights']
        s.vw = {}
        for b, L in s.W.items():
            for i, w in L: s.vw.setdefault(int(i), []).append((b, w))
        s.body = s.sub('body', s.G['body'], V, mat); s.N = None
    def sub(s, name, F, V, mat, rig=True):
        """some faces of the body as their own object, still following the skeleton"""
        ids = sorted({i for f in F for i in f}); ix = {q: k for k, q in enumerate(ids)}; o = mesh(name, [V[i] for i in ids], [[ix[i] for i in f] for f in F], mat); o['ids'] = ids; s.skin(o, ids, rig); return o
    def skin(s, o, ids, rig=True):
        vg = {}
        for k, i in enumerate(ids):
            for b, w in s.vw.get(i, ()):
                if b not in vg: vg[b] = o.vertex_groups.new(name=b)
                vg[b].add([k], w, 'REPLACE')
        if rig: s.follow(o)
    def follow(s, o): q = mod(o, 'ARMATURE', object=s.rig, use_deform_preserve_volume=True); return q
    def normals(s, V=None):
        V = s.V if V is None else V; N = np.zeros_like(V); F = np.array(s.G['body']); a, b, c, d = (V[F[:, i]] for i in range(4)); n = np.cross(c - a, d - b)
        for i in range(4): np.add.at(N, F[:, i], n)
        return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    def weightlike(s, o, only=None):
        """a new piece takes the skeleton weights of the nearest skin"""
        from mathutils.kdtree import KDTree; ids = sorted({i for f in s.G['body'] for i in f}); k = KDTree(len(ids))
        for i in ids: k.insert(s.V[i], i)
        k.balance(); vg = {}; mw = o.matrix_world
        for v in o.data.vertices:
            A = {}
            for co, i, d in k.find_n(mw @ v.co, 6):
                for b, w in s.vw.get(i, ()): A[b] = A.get(b, 0) + w / (d + .05)
            t = sum(A.values())
            for b, w in A.items():
                if w / t < .01: continue
                if b not in vg: vg[b] = o.vertex_groups.new(name=b)
                vg[b].add([v.index], w / t, 'REPLACE')
        s.follow(o); return o
    def rigid(s, o, bone): g = o.vertex_groups.new(name=bone); g.add(list(range(len(o.data.vertices))), 1, 'REPLACE'); q = mod(o, 'ARMATURE', object=s.rig); return o
    # posing: everything in world directions
    def pb(s, b): return s.rig.pose.bones[b]
    def aim(s, b, d, twist=0):
        p = s.pb(b); upd(); cur = (p.tail - p.head).normalized(); d = Vector(d).normalized(); q = Quaternion(d, twist) @ cur.rotation_difference(d); M = p.matrix.copy(); h = M.translation.copy(); M = q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M; M.translation = h; p.matrix = M; upd()
    def turn(s, b, ax, ang):
        p = s.pb(b); upd(); M = p.matrix.copy(); h = M.translation.copy(); p.matrix = Matrix.Translation(h) @ Matrix.Rotation(ang, 4, Vector(ax)) @ Matrix.Translation(-h) @ M; upd()
    def limb(s, a, b, end, goal, pole):
        """two-bone reach that respects the hinge: elbows and knees only bend the way they do on a person"""
        upd(); B = s.rig.data.bones; ra, rb, re = (B[q].matrix_local.translation.copy() for q in (a, b, end)); u0 = (re - ra).normalized(); p0 = (rb - ra) - u0 * (rb - ra).dot(u0); p0 = Vector((0, -1, 0)) if 'leg' in a else p0.normalized()
        A = s.pb(a).head.copy(); l1 = (rb - ra).length; l2 = (re - rb).length; G = Vector(goal); d = G - A; L = min(d.length, (l1 + l2) * .995); u = d.normalized(); x = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); p = Vector(pole) - u * Vector(pole).dot(u); p.normalize(); E = A + u * (l1 * x) + p * (l1 * math.sqrt(max(0, 1 - x * x))); W = A + u * L
        def fr(d, q): d = d.normalized(); q = (q - d * q.dot(d)).normalized(); return Matrix((d, q, d.cross(q))).transposed()
        for bone, r0, d1, at in ((a, rb - ra, E - A, A), (b, re - rb, W - E, E)):
            Q = (fr(d1, p) @ fr(r0, p0).inverted()).to_4x4(); Mx = Q @ B[bone].matrix_local; Mx.translation = at; s.pb(bone).matrix = Mx; upd()
        return E
    def move(s, b, off): p = s.pb(b); upd(); M = p.matrix.copy(); M.translation += Vector(off); p.matrix = M; upd()
def grow_hair(name, P, mat, root=.02, tip=.004):
    P = P if len(P) else [[Vector((0, 0, -50)), Vector((0, 0, -51))]]
    c = bpy.data.hair_curves.new(name); c.add_curves([len(p) for p in P]); c.attributes['position'].data.foreach_set('vector', np.array([q for p in P for q in p], np.float32).ravel()); r = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', np.array([root + (tip - root) * i / max(1, len(p) - 1) for p in P for i in range(len(p))], np.float32)); c.materials.append(mat); return link(bpy.data.objects.new(name, c))
def scatter(V, F, n, pred=lambda p: 1, rnd=R):
    """points spread evenly over faces, with their normals"""
    T = []; A = []
    for f in F:
        a = Vector(V[f[0]])
        for i in range(1, len(f) - 1):
            b, c = Vector(V[f[i]]), Vector(V[f[i + 1]]); x = (b - a).cross(c - a)
            if x.length > 0: T.append((a, b, c, x.normalized())); A.append(x.length)
    O = []
    for a, b, c, nn in rnd.choices(T, A, k=n):
        u, v = rnd.random(), rnd.random()
        if u + v > 1: u, v = 1 - u, 1 - v
        p = a + (b - a) * u + (c - a) * v
        if rnd.random() < pred(p): O.append((p, nn))
    return O
# ---------- light and camera ----------
def lamp(loc, aim, e, size, col, name='lamp'):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = e; l.size = size; l.color = col; o = link(bpy.data.objects.new(name, l)); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(target, az, el, scale, w, h, dist=60):
    """az 0 = from the front (-Y), 90 = from his left (+X)"""
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.ortho_scale = scale; c.clip_end = 500; o = link(bpy.data.objects.new('cam', c)); o.location = Vector(target) + d * dist; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; S.render.resolution_x = w; S.render.resolution_y = h; return o
def shoot(f, samples=64, trans=True):
    S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 5; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False
    S.render.film_transparent = trans; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.render.use_persistent_data = True; S.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); print('SHOT', f, round(time.time() - t, 1), 's', flush=True)

def stamp_rest():
    """remember where every point was before posing"""
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'rest' not in o.data.attributes: n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
