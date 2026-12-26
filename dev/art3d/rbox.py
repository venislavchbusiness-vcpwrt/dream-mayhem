"""Samodiva on a finished, artist-made body (Microsoft Rocketbox, MIT licence), wired to our own posing tools"""
from six import *
import os
from scipy.ndimage import gaussian_filter
RB = os.path.dirname(os.path.abspath(__file__)) + '/rb/p1/'
NM = {'Pelvis': 'root', 'Spine': 'spine04', 'Spine1': 'spine03', 'Spine2': 'spine02', 'Neck': 'neck01', 'Head': 'head'}
for a in 'RL':
    NM.update({f'{a} Clavicle': f'clavicle.{a}', f'{a} UpperArm': f'upperarm01.{a}', f'{a} Forearm': f'lowerarm01.{a}', f'{a} Hand': f'wrist.{a}', f'{a} Thigh': f'upperleg01.{a}', f'{a} Calf': f'lowerleg01.{a}', f'{a} Foot': f'foot.{a}', f'{a} Toe0': f'toe.{a}'})
    for i in range(5):
        for j, q in enumerate(('', '1', '2')): NM[f'{a} Finger{i}{q}'] = f'finger{i + 1}-{j + 1}.{a}'
def tex(name, tint=None, sat=1., val=1., normal=True, alpha=False, sss=.10, rough=(.42, .62), pre='f010_', nrm=.8, grime=False):
    m = bpy.data.materials.new('rb_' + name); m.use_nodes = True; T = m.node_tree; N = T.nodes; P = N.get('Principled BSDF') or next(q for q in N if q.type == 'BSDF_PRINCIPLED'); c = N.new('ShaderNodeTexImage'); c.image = bpy.data.images.load((q2 if os.path.exists(q2 := os.path.dirname(os.path.abspath(__file__)) + f'/rb/p2/{name}_color.png') else RB + f'{pre}{name}_color.tga'), check_existing=True); out = c.outputs['Color']
    h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; T.links.new(out, h.inputs['Color']); out = h.outputs['Color']; T.links.new(out, P.inputs['Base Color']); m['hsv'] = h.name
    if normal:
        n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(RB + f'{pre}{name}_normal.tga', check_existing=True); n.image.colorspace_settings.name = 'Non-Color'; q = N.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nrm; T.links.new(n.outputs['Color'], q.inputs['Color']); T.links.new(q.outputs['Normal'], P.inputs['Normal'])
        s = N.new('ShaderNodeTexImage'); s.image = bpy.data.images.load(RB + f'{pre}{name}_specular.tga', check_existing=True); s.image.colorspace_settings.name = 'Non-Color'; r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = rough[1]; r.inputs['To Max'].default_value = rough[0]; T.links.new(s.outputs['Color'], r.inputs['Value']); T.links.new(r.outputs['Result'], P.inputs['Roughness'])
    if grime:  # dirt and wear from the arena: how much is painted on the points, the pattern comes from the sheet
        A = N.new('ShaderNodeAttribute'); A.attribute_name = 'grime'; uvn = N.new('ShaderNodeTexCoord'); z = N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 26; z.inputs['Detail'].default_value = 8; z.inputs['Roughness'].default_value = .68; T.links.new(uvn.outputs['UV'], z.inputs['Vector'])
        a1 = N.new('ShaderNodeMath'); a1.operation = 'ADD'; T.links.new(A.outputs['Fac'], a1.inputs[0]); T.links.new(z.outputs['Fac'], a1.inputs[1]); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .62; mr.inputs['From Max'].default_value = 1.35; mr.inputs['To Max'].default_value = .82; T.links.new(a1.outputs[0], mr.inputs['Value'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (.115, .080, .052, 1); T.links.new(mr.outputs['Result'], mx.inputs[0]); T.links.new(out, mx.inputs[6]); T.links.new(mx.outputs[2], P.inputs['Base Color'])
    P.inputs['Subsurface Weight'].default_value = sss; P.inputs['Subsurface Radius'].default_value = (1, .35, .2); P.inputs['Subsurface Scale'].default_value = .12
    if alpha: T.links.new(c.outputs['Alpha'], P.inputs['Alpha'])
    return m
class Real(Human):
    def __init__(s, scale=10.0, shape=None, face=None):
        try: bpy.ops.wm.fbx_import(filepath=RB + 'Female_Party_01_facial.fbx')
        except Exception: bpy.ops.import_scene.fbx(filepath=RB + 'Female_Party_01_facial.fbx')
        src = next(o for o in bpy.data.objects if o.type == 'MESH' and 'hipoly' in o.name); ar = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); upd(); MW = src.matrix_world.copy(); AW = ar.matrix_world.copy(); me = src.data
        co = np.array([v.co for v in me.vertices]); 
        if face and me.shape_keys:
            K = me.shape_keys.key_blocks; b = np.array([q.co for q in K['Basis'].data])
            for n, w in face.items():
                for q in K:
                    if q.name.split('_', 2)[-1] == n: co = co + w * (np.array([z.co for z in q.data]) - b)
        V = np.array([MW @ Vector(c) for c in co]) * scale; hd = {b.name.replace('Bip01 ', ''): np.array(AW @ b.head_local) * scale for b in ar.data.bones}
        if hd['L Toe0'][1] > hd['L Foot'][1]: V[:, :2] *= -1; [v.__setitem__(slice(0, 2), -v[:2]) for v in hd.values()]
        z0 = V[:, 2].min(); V[:, 2] -= z0
        for v in hd.values(): v[2] -= z0
        x0 = hd['Pelvis'][0]; V[:, 0] -= x0
        for v in hd.values(): v[0] -= x0
        if shape: V, hd = shape(V, hd)
        s.hd = hd; s.V = V; par = {'spine04': 'root', 'spine03': 'spine04', 'spine02': 'spine03', 'neck01': 'spine02', 'neck02': 'neck01', 'neck03': 'neck02', 'head': 'neck03'}; J = {NM[k]: v for k, v in hd.items() if k in NM}
        J['neck02'] = J['neck01'] * .6 + J['head'] * .4; J['neck03'] = J['neck01'] * .3 + J['head'] * .7; tl = {}
        for a in 'RL':
            J['lowerarm02.' + a] = (J['lowerarm01.' + a] + J['wrist.' + a]) / 2; par.update({f'clavicle.{a}': 'spine02', f'upperarm01.{a}': f'clavicle.{a}', f'lowerarm01.{a}': f'upperarm01.{a}', f'lowerarm02.{a}': f'lowerarm01.{a}', f'wrist.{a}': f'lowerarm02.{a}', f'upperleg01.{a}': 'root', f'lowerleg01.{a}': f'upperleg01.{a}', f'foot.{a}': f'lowerleg01.{a}', f'toe.{a}': f'foot.{a}'})
            tl.update({f'clavicle.{a}': f'upperarm01.{a}', f'upperarm01.{a}': f'lowerarm01.{a}', f'lowerarm01.{a}': f'lowerarm02.{a}', f'lowerarm02.{a}': f'wrist.{a}', f'wrist.{a}': f'finger3-1.{a}', f'upperleg01.{a}': f'lowerleg01.{a}', f'lowerleg01.{a}': f'foot.{a}', f'foot.{a}': f'toe.{a}'})
            for i in range(1, 6):
                for j in (1, 2, 3): par[f'finger{i}-{j}.{a}'] = f'finger{i}-{j - 1}.{a}' if j > 1 else f'wrist.{a}'; tl[f'finger{i}-{j}.{a}'] = f'finger{i}-{j + 1}.{a}'
        tl.update({'root': 'spine04', 'spine04': 'spine03', 'spine03': 'spine02', 'spine02': 'neck01', 'neck01': 'neck02', 'neck02': 'neck03', 'neck03': 'head'}); A = bpy.data.armatures.new('rig'); s.rig = link(bpy.data.objects.new('rig', A)); bpy.context.view_layer.objects.active = s.rig; bpy.ops.object.mode_set(mode='EDIT')
        for n, p in J.items():
            e = A.edit_bones.new(n); e.head = p; q = tl.get(n)
            if q in J: t = J[q]
            elif 'finger' in n: a, b = n[:-3], n[-2:]; t = p + (p - J[f'{a}2{b}']) * .85
            elif n == 'head': t = p + np.array((0, 0, 1.6))
            else: t = p + np.array((0, -.7, 0))
            e.tail = t
        for n, p in par.items(): A.edit_bones[n].parent = A.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); s.J = {k + '____head': np.array(v) for k, v in J.items()}
        gn = [g.name.replace('Bip01 ', '') for g in src.vertex_groups]; s.vw = {}; s.raw = {}
        for v in me.vertices:
            L = {}
            for g in v.groups:
                b = gn[g.group]; t = NM.get(b, 'head'); w = g.weight
                if t.startswith('lowerarm01'):
                    a = t[-1]; ax = J['wrist.' + a] - J['lowerarm01.' + a]; u = float(np.dot(V[v.index] - J['lowerarm01.' + a], ax) / np.dot(ax, ax)); q = max(0, min(1, (u - .25) / .55)); L['lowerarm02.' + a] = L.get('lowerarm02.' + a, 0) + w * q; w *= 1 - q
                L[t] = L.get(t, 0) + w
            s.vw[v.index] = [(b, w) for b, w in L.items() if w > 1e-4]
        uv = me.uv_layers[0]; mats = [m.name for m in me.materials]; s.P = []; s.G = {'body': []}
        for p in me.polygons: vs = list(p.vertices); s.P.append((vs, [tuple(uv.data[l].uv) for l in p.loop_indices], mats[p.material_index][5:])); s.G['body'].append(vs)
        for o in (src, ar): bpy.data.objects.remove(o)
        g = lambda b: J[b]; s.hs = float(np.linalg.norm(g('finger3-1.R') - g('wrist.R'))) / 1.27; s.k = float(np.linalg.norm(g('lowerarm01.R') - g('upperarm01.R')) + np.linalg.norm(g('wrist.R') - g('lowerarm01.R'))) / 6.14; eL, eR = hd['LEye'], hd['REye']; s.E = Vector((eL + eR) / 2); s.s = float(np.linalg.norm(eL - eR)); s.live = []; s.fleece = []; s.N = None
    def part(s, name, pred, mat, sub=1):
        """faces chosen by pred(points, material name) as one piece, with their own texture layout"""
        L = [p for p in s.P if pred(s.V[p[0]], p[2])]; ids = sorted({i for p in L for i in p[0]}); ix = {q: k for k, q in enumerate(ids)}; o = mesh(name, [tuple(s.V[i]) for i in ids], [[ix[i] for i in p[0]] for p in L], mat); u = o.data.uv_layers.new(name='UVMap'); k = 0
        for f, p in zip(o.data.polygons, L):
            order = [ix[i] for i in p[0]]; mp = dict(zip(order, p[1]))
            for l in f.loop_indices: u.data[l].uv = mp[o.data.loops[l].vertex_index]
        o['ids'] = ids; s.skin(o, ids, True); sub and mod(o, 'SUBSURF', levels=1, render_levels=sub); return o
