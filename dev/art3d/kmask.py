"""Kuker's mask: a carved wooden face. Heavy frown, deep eye holes, hooked nose, open mouth full of uneven teeth"""
from wear import *
import random
from scipy.interpolate import PchipInterpolator as PI
KW = [-2.1, -1.5, -.6, .4, 1.1, 1.75]; WI = PI(KW, [.78, 1.12, 1.46, 1.52, 1.36, .95]); DI = PI(KW, [1.30, 1.42, 1.40, 1.36, 1.24, .85])
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
G = lambda x, s: np.exp(-(x / s) ** 2)
def paintwood():
    m = Mat('kmask'); w, k = m.attr('kwhite'), m.attr('kblack'); chis = m.noise(3.2, 2, .4); grain = m.noise(5, 7, .65, m.map((7, 7, .7))); fine = m.noise(26, 4, .6)
    red = m.mix(m.rng(grain, .3, .75), (.33, .016, .010), (.17, .008, .006)); wh = m.mix(m.rng(grain, .35, .75), (.74, .67, .54), (.46, .37, .26)); c = m.mix(w, red, wh)
    chip = m.rng(m.math('ADD', m.math('MULTIPLY', m.edge(.07, .02, .20), .9), m.math('SUBTRACT', m.noise(4.5, 7, .72), .60)), .30, .40); c = m.mix(chip, c, m.mix(m.rng(grain, .3, .7), (.20, .105, .050), (.10, .050, .024)))
    c = m.mix(m.math('MULTIPLY', m.rng(m.noise(1.6, 8, .75), .52, .72), .45), c, (.030, .014, .010)); c = m.mix(k, c, (.006, .004, .004)); a = m.ao(.9, .12, .9); c = m.mix(m.math('MULTIPLY', m.math('SUBTRACT', 1, a), .9), c, (.015, .006, .005))
    h = m.math('ADD', m.math('ADD', m.math('MULTIPLY', chis, 1.6), m.math('MULTIPLY', grain, .7)), m.math('MULTIPLY', fine, .15)); return m.set(col=c, rough=.52, spec=.45, nrm=m.bump(h, .45, .05))
MW, MC = .80, -1.10
def mouth(x): t = np.clip(np.abs(x) / MW, 0, 1); return MC + .30 * t ** 2, .37 * np.sqrt(np.maximum(0, 1 - t ** 2.4))
def surf(u, w):
    """u -1..1 around the face, w height in eye distances; gives x, y, z in eye distances from between the eyes"""
    a = u * math.radians(96); W = WI(w); D = DI(w); x = W * np.sin(a); y = .90 - D * np.cos(a); X = np.abs(x); fr = ss(np.cos(a), -.05, .45)
    wb = .40 + .50 * X; d = .50 * G(w - wb, .17) * ss(-X, -1.35, -1.0) + .16 * G(w - wb - .28, .11) * ss(-X, -1.1, -.6) + .12 * G(w - wb - .55, .10) * ss(-X, -1.0, -.4)
    d -= .62 * G(X - .62, .34) * G(w - .06 - .22 * (X - .54), .25)
    r = ss(-w, -.55, .34); n = 1.02 * r * ss(w, -.66, -.30); d += n * np.exp(-(X / (.13 + .13 * r)) ** 2.6) + .30 * G(X - .29, .12) * G(w + .36, .14)
    d += .36 * G(X - .92, .28) * G(w + .34, .24); t = np.clip(((X - .36) * .60 + (-.42 - w) * .75) / (.60 ** 2 + .75 ** 2), 0, 1); d -= .16 * np.exp(-(((X - .36 - .60 * t) ** 2 + (w + .42 + .75 * t) ** 2) / .07 ** 2))
    mc, hh = mouth(x); q = (np.abs(w - mc) - hh); inn = ss(-q, -.02, .07) * (X < MW); d += .24 * G(w - mc, .62) * ss(-X, -1.15, -.5) + .15 * np.exp(-(q / .10) ** 2) * ss(-X, -.98, -.80) + .26 * G(X, .55) * G(w + 1.72, .20); dm = d - .85 * inn
    z = w - .55 * np.exp(-(X / .26) ** 2) * ss(-w, -.05, .34) * ss(w, -.75, -.40); y2 = y - dm * fr; x2 = x + np.sign(x) * .14 * G(X - 1.0, .35) * G(w + .32, .3)
    e = ((X - .64) / .32) ** 2 + ((w - .06 - .22 * (X - .54)) / .25) ** 2; blk = np.maximum(ss(-e, -1.55, -1.05), np.maximum(inn, ss(-np.abs(q), -.055, -.03) * (X < MW + .05)))
    wob = .035 * np.sin(X * 7 + w * 5); band = lambda v, c, h: ss(-np.abs(v - c), -h - .02, -h + .02)
    wh = ss(-e, -3.7, -3.2) * ss(e, 1.4, 1.6) * ss(X + wob * .6, .27, .32); f = w - .50 * X + wob; wh = np.maximum(wh, np.maximum(band(f, .98, .075), band(f, 1.28, .065)) * (w > .75)); c = w + .42 * X + wob; wh = np.maximum(wh, (band(c, .02, .07) + band(c, -.26, .065) + band(c, -.54, .055)) * ss(X, .72, .82) * (w < .02))
    return x2, y2, z, wh, blk
def carve(h, M, tuft, dark):
    """returns the wooden mask with its teeth and eyes, and the strips the brows and the beard grow from"""
    E, q = h.E, h.s; nu, nw = 260, 300; U, WW = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-2.1, 1.75, nw)); x, y, z, wh, bk = surf(U, WW); P = lambda x, y, z: Vector((E.x + 1.20 * x * q, E.y + (1.20 * y - .62) * q, E.z + (1.20 * z + .10) * q))
    o = mesh('kmask', [P(*p) for p in zip(x.ravel(), y.ravel(), z.ravel())], [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nw - 1) for i in range(nu - 1)], paintwood()); fixn(o)
    for n, v in (('kwhite', wh), ('kblack', bk)): o.data.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', v.ravel().astype(np.float32))
    mod(o, 'SMOOTH', factor=.4, iterations=2); mod(o, 'SOLIDIFY', thickness=.16 * q, offset=-1); L = [o]; at = lambda X, w: [float(k) for k in surf(np.array(math.degrees(math.asin(max(-1, min(1, X / float(WI(w)))))) / 96), np.array(w))[:3]]
    rnd = random.Random(4); bone = metal('ktooth', (.68, .58, .38), wear=(.36, .22, .10), rough=.35, paint=True, scratch=.6)
    def tooth(X, w, d, l, r, out=.10):
        p = at(X, w); s_ = l * q; t = lathe([(-.06, r * .8 * q), (.0, r * q), (s_ * .35, r * .98 * q), (s_ * .72, r * .62 * q), (s_ * .95, r * .22 * q), (s_, .004)], bone, 'Z', 16, bv=0); L.append(orient(t, P(p[0], p[1] + out, p[2]), Vector(d), up=(0, -1, 0)))
    for i in range(8): X = -.66 + 1.32 * i / 7 + rnd.uniform(-.02, .02); mc, hh = mouth(np.array(X)); big = abs(abs(X) - .47) < .1; tooth(X, float(mc + hh) + .05, (X * .10 + rnd.uniform(-.08, .08), -.10, -1), (.58 if big else .36) * rnd.uniform(.88, 1.12), .105 if big else .088)
    for i in range(7): X = -.54 + 1.08 * i / 6 + rnd.uniform(-.02, .02); mc, hh = mouth(np.array(X)); tooth(X, float(mc - hh) - .04, (X * .12 + rnd.uniform(-.08, .08), -.14, 1), .32 * rnd.uniform(.85, 1.15), .085)
    for g in (-1, 1): tooth(g * .72, -1.18, (g * .30, -.42, 1), .92, .125, -.02)
    am = glow('amber', (1, .30, .02), 7)
    for g in (-1, 1): p = at(g * .60, .06); c = P(p[0] + g * .02, p[1] - .16, p[2]); n = Vector((g * .55, -1, -.05)); L += [orient(lathe([(-.1, .125 * q), (.04, .12 * q), (.10, .08 * q), (.12, .001)], am, 'Z', 24, bv=0), c, n)]
    def strip(f, a, b, n=26):
        V = []
        for i in range(n):
            X = a + (b - a) * i / (n - 1)
            for k in range(4): p = at(X, f(X, k / 3)); V.append(P(p[0], p[1] - .03, p[2]))
        t = mesh('strip', V, [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(n - 1) for k in range(3)], dark); t.data.update()
        if sum(f.normal.y for f in t.data.polygons) > 0: t.data.flip_normals(); t.data.update()
        return t
    brows = [strip(lambda X, t: .44 + .50 * abs(X) + .20 * t, *(ab if g > 0 else (-ab[1], -ab[0]))) for g in (-1, 1) for ab in ((.16, 1.12),)]; beard = strip(lambda X, t: -1.98 + .26 * t + .30 * abs(X) ** 2, -.80, .80, 34)
    crest = strip(lambda X, t: 1.50 + .22 * t, -.88, .88, 34); return join(L, 'kmask'), brows, beard, crest
