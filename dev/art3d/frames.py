"""renders one merc for the game: legs and upper body apart, so any step goes with any aim.  python3 frames.py NAME TEAM [test]"""
import sys, os, json; A_ = sys.argv[1:]; sys.argv = ['x']
from six import *
from bpy_extras.object_utils import world_to_camera_view
n, team = A_[0], int(A_[1]); test = len(A_) > 2; D = os.path.dirname(os.path.abspath(__file__)) + f'/fr/{n}{team}/'; os.makedirs(D, exist_ok=True); reset()
if n == 'samodiva':
    import samo2; h, W, M = samo2.build(team)
else: h, W = ALL[n](team)
if n != 'samodiva':  # skin under the trousers would show, because the legs are a separate picture
    import bmesh; B = bpy.data.objects['body']; top = max((o.matrix_world @ v.co).z for o in bpy.data.objects if o.name.startswith('pants') and o.type == 'MESH' for v in o.data.vertices) - .22
    bm_ = bmesh.new(); bm_.from_mesh(B.data); bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if (B.matrix_world @ v.co).z < top and abs(v.co.x) < 2.9], context='VERTS'); bm_.to_mesh(B.data); bm_.free()
if not getattr(h, 'after', None): h.after = lambda q: None
S = 420; ORT = 27.; LOW = ('pants', 'skirt', 'shoe', 'shaft'); isl = lambda o: o.name.startswith(LOW); static = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVES', 'CURVE')]; flc, aft = list(h.fleece), h.after; k = h.J['root____head'][2] / 10.54; fz = h.rig.data.bones['foot.R'].head_local.z; J = {}
studio((-1, -2, 10), 1.12, az=-72); cam = lambda *a: camera(*a)
def mode(m):
    for o in static:  # with the legs alone the rest is unseen but still throws its shadow on them
        hid = (m == 'U' and isl(o)) or (m == 'L' and not isl(o)); soft = m == 'L' and hid and o.type == 'MESH'; o.hide_render = hid and not soft; o.visible_camera = not soft
    h.fleece = [f for f in flc if m == 'A' or (f[1] is not None and isl(f[1])) == (m == 'L')]; h.after = aft if m != 'L' else (lambda q: None)
B_ = h.rig.data.bones['foot.R']; E0 = math.atan2((B_.tail_local - B_.head_local).z, (B_.tail_local - B_.head_local).xy.length)
def px(p): sc = bpy.context.scene; q = world_to_camera_view(sc, sc.camera, Vector(p)); return [round(q.x * sc.render.resolution_x, 2), round((1 - q.y) * sc.render.resolution_y, 2)]
def feet(F):  # kick and tuck: the legs go somewhere of their own
    for sd, f, r in F: h.limb('upperleg01.' + sd, 'lowerleg01.' + sd, 'foot.' + sd, Vector(f), Vector((-.38 if sd == 'R' else -.1, -1, 0))); ankle(h, sd, -r, E0, False)
    extras(h)
def snap(name, sam=8):
    f = D + name + '.png'; J[name] = dict(root=px(h.pb('root').head), o=px((0, 0, 0)))
    if name[0] == 'U': J[name]['mz'] = px(W['at']((W['muzzle'], 0, .13 if n == 'samodiva' else 0))); J[name]['sh'] = px(h.pb('upperarm01.R').head)
    shoot(f, sam)
C0 = ((-1, -1.8, 10.6), -76, 3, ORT, S, S)
NR = 36; low = [('L_r%02d' % i, dict(ph=i / NR)) for i in range(NR)] + [('L_idle', {})]
from pose import RUNF
lp = lambda a, b, t: a + (b - a) * t; Q = .235 * k
IDLE = dict(R=(1.9 * k * W.get('stance', 1), 0., 0.), L=(-2.2 * k * W.get('stance', 1), 0., 0.)); SX = dict(R=-1.2, L=.95)
def step(ph): return {sd: (lambda u: (-u[0] * Q + .1, u[1] * Q, u[2]))(RUNF((ph + q) % 1)) for sd, q in (('L', 0), ('R', .5))}
def flight(v):  # v 1: shooting up, -1: falling. The very numbers the old mercs jumped with
    n = (11 + v * 4, 9 + v * 9, -.18) if v > 0 else (9, 3 + v, -.22); f = (-12 - v * 2, 3 + v, .62) if v > 0 else (-10 + v * 2, 5 + v * 3, .34); return dict(R=(-n[0] * Q, n[1] * Q, n[2]), L=(-f[0] * Q, f[1] * Q, f[2]))
KICK = dict(R=(1.3 * k, 0., .0), L=(-5.6 * k, 5.6 * k - fz, -.75)); TUCK = dict(R=(-1.2 * k, 4.6 * k - fz, .35), L=(-2.6 * k, 5.6 * k - fz, .25))
mix = lambda a, b, t: {s_: tuple(lp(x, y, t) for x, y in zip(a[s_], b[s_])) for s_ in 'RL'}
def legs(F, ph=None, down=0., t=1.):
    """any place for the two feet, hips lowered by down"""
    pose(h, W, **(dict(ph=ph) if ph is not None and t > .5 else {})); hop = (.26 + .51 * math.cos(ph * 4 * math.pi - 2.14)) * k if ph is not None else 0; drop(down + hop * (t - (1 if t > .5 else 0)))
    for sd in 'RL': y, z, r_ = F[sd]; h.limb('upperleg01.' + sd, 'lowerleg01.' + sd, 'foot.' + sd, Vector((SX[sd] * W.get('stance', 1), y, fz + z)), Vector((-.38 if sd == 'R' else -.1, -1, 0))); ankle(h, sd, r_, E0, z < .15)
    extras(h)
def drop(d):
    if d: b = h.pb('root'); m = b.matrix.copy(); m.translation.z -= d; b.matrix = m; upd()
more = [('L_a%d' % i, dict(F=flight(v))) for i, v in enumerate((1, .66, .33, .01, -.33, -.66, -1))] + [('L_c%d' % i, dict(F=IDLE, down=d * k)) for i, d in enumerate((.65, 1.3, 1.95, 2.6))]
more += [('L_b%d_%02d' % (j, i), dict(F=mix(IDLE, step(i / 12), t), ph=i / 12, t=t)) for j, t in enumerate((.33, .67)) for i in range(12)]
more += [('L_d%d_%02d' % (j, i), dict(F=step(i / 12), ph=i / 12, down=d * k)) for j, d in enumerate((1.1, 2.2)) for i in range(12)]  # landing on the run
more += [('L_k%d' % j, dict(F=mix(IDLE, KICK, t))) for j, t in enumerate((.35, .7, 1.))] + [('L_t%d' % j, dict(F=mix(flight(.5), TUCK, t))) for j, t in enumerate((.35, .7, 1.))]
only = A_[2] if test else ''  # test: a few; legs: only the leg pictures
if only == 'legs': test = False
if only == 'look': low = [low[i] for i in (0, 3, 5, 7, 9, 12, 14, 18, 19, 20)]
if only == 'up': low = more = []  # up: a few of the upper bodies
mode('L'); cam(*C0); pose(h, W)
for nm, kw in low: pose(h, W, **kw); snap(nm)
for nm, kw in (more if only != 'look' else more[::4]): legs(**kw); snap(nm)
if only and only != 'up': old = json.load(open(D + 'j.json')) if os.path.exists(D + 'j.json') else {}; old.update(J); json.dump(old, open(D + 'j.json', 'w')); print('DONE', n, team); sys.stdout.flush(); os._exit(0)
mode('U'); ang = np.linspace(-80, 80, 21); sets = ([('U', dict())] + ([('Uv', dict(spin=math.pi / 6))] if n == 'borsuk' else [])) if n != 'yastreb' else [('Ua', dict(draw=0.)), ('Ud', dict(draw=.25)), ('Ub', dict(draw=.5)), ('Ue', dict(draw=.75)), ('Uc', dict(draw=1.))]
if n in ('panela', 'samodiva'): sets += [('Up', dict(act=dict(pump=1.25))), ] if n == 'panela' else [('Up', dict(act=dict(bolt=1.)))]
def throw(u):
    """the right hand leaves the gun and throws: u 0 back over the shoulder, 1 up and over, 2 out in front"""
    s0 = h.pb('upperarm01.R').head.copy(); q = h.k; p = s0 + Vector(((-.9, 2.3, 2.6), (-.7, -.6, 4.4), (-.5, -4.3, 1.3))[u]) * q; d = Vector(((0, .5, 1), (0, -.7, .8), (0, -1, -.1))[u]); hold(h, 'R', p, d, Vector((0, d.z, -d.y)), .3, .7, ((-.8, .3, -.8), (-.8, .6, -.2), (-.6, .3, -1))[u]); extras(h)
def bolt():
    a = W['at']; g = Vector(W['grip']); c = a((g.x - .15, -.34, g.z + 1.15)); f = (a((1, 0, 0)) - a((0, 0, 0))).normalized(); up_ = (a((0, 0, 1)) - a((0, 0, 0))).normalized(); hold(h, 'R', c, f * .9 + up_ * .2 + Vector((.25, 0, 0)), up_, .30, .75, (-.7, .5, -.8)); extras(h)
for p_, kw in sets:
    if n == 'yastreb': W['arrow'].hide_render = p_ == 'Ua'
    for i, a in enumerate(ang):
        if test and i not in (4, 10, 16): continue
        pose(h, W, pitch=-math.radians(a), **kw); bolt() if 'bolt' in kw.get('act', {}) else 0; snap(f'{p_}_{i:02d}')
if n == 'yastreb': W['arrow'].hide_render = True
for u in range(3):  # throwing, at seven aims
    for i in (range(0, 21, 3) if not test else (9,)): kw = dict(draw=0.) if n == 'yastreb' else {}; pose(h, W, pitch=-math.radians(ang[i]), **kw); throw(u); snap(f'Ut{u}_{i:02d}')
if n == 'yastreb': W['arrow'].hide_render = False
mode('A'); pose(h, W, **(dict(draw=1.) if n == 'yastreb' else {})); H = h.pb('head').head; big = n in ('kuker',); cam((H.x, H.y - (.5 if big else .35), H.z + (1.3 if big else .75)), -66, 3, 5.8 if big else 4.3 if n in ('borsuk', 'iskra') else 3.7, 260, 260); snap('head', 12)
if team == 0: cam(*C0[:3], ORT, 900, 900) if 0 else cam(C0[0], C0[1], C0[2], ORT, 900, 900); snap('hero', 14)
json.dump(J, open(D + 'j.json', 'w')); print('DONE', n, team)
