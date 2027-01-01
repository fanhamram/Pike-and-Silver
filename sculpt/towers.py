"""The towers and base guardians, three for each side, sculpted and painted like the troops.
python towers.py brazier|mirror|jupiter|cobra|eye|anubis|marble_ruin|sand_ruin out.pkl

The Pantheon builds in marble: a Doric column with a fire on top, a round temple carrying a burning mirror like the one Archimedes is said
to have turned on ships, and a colossus after the Artemision Bronze, a god about to throw. The Balance builds in sandstone: a pylon with a
rearing cobra, the uraeus on a pharaoh's brow, a pylon carrying the winged sun with the eye of Horus in it, and Anubis in black granite
with the scales he weighs hearts on. Whatever hangs from the bone Turret turns to face what the tower is shooting at; the rest stands still."""
from troops import *
from troops import turn3
RAMPS['eye'] = RAMPS['orb']

# ---------------------------------------------------------------- shapes for buildings
def tower(bones):
    "the kit's tools with a tower's own bones instead of a body's"
    K = kit(dict(hand=1., head=1., leg=1., tris=1., wide=1.), lambda J, HC: []); K.bones[:] = [('Root', None, A([0, 0, 0.]))] + [(n, p, A(j, float)) for n, p, j in bones]
    K.ids.clear(); K.ids.update({b[0]: i for i, b in enumerate(K.bones)}); K.idn = set(K.ids); K.grips.clear(); return K
def drum(P, R, y0, y1, k=.012): return smax(np.hypot(P[:, 0], P[:, 2]) - R, np.maximum(y0 - P[:, 1], P[:, 1] - y1), k)
def slab(P, w, y0, y1, k=.012): return smax(np.maximum(np.abs(P[:, 0]), np.abs(P[:, 2])) - w, np.maximum(y0 - P[:, 1], P[:, 1] - y1), k)
def torus(P, R, y, r, flat=1.): return np.hypot(np.hypot(P[:, 0], P[:, 2]) - R, (P[:, 1] - y) / flat) * min(1, flat) - r
def angle(P): return np.arctan2(P[:, 0], P[:, 2])
def wedge(P, n, off=0.):
    "the same slice of a circle, n times: across it, outward, and which one"
    a = angle(P); w = 2 * pi / n; i = np.floor(a / w + .5 + off); q = a - (i - off) * w; r = np.hypot(P[:, 0], P[:, 2]); return r * np.sin(q), r * np.cos(q), i % n
def face(P):
    "on a square tower: across the wall it is on, outward, and which wall"
    x, z = P[:, 0], P[:, 2]; f = np.abs(z) >= np.abs(x); return np.where(f, x * np.sign(z), -z * np.sign(x)), np.where(f, np.abs(z), np.abs(x)), np.where(f, np.where(z > 0, 0, 2), np.where(x > 0, 1, 3))
def band(y, a, b, s=.006): return sst(a - s, a + s, y) * sst(b + s, b - s, y)
def near(x, w, s=.005): return sst(w + s, w - s, np.abs(x))
def box2(x, y, w, h): return np.maximum(np.abs(x) - w, np.abs(y) - h)
def seg2(x, y, a, b): a, b = A(a, float), A(b, float); q = np.stack([x, y], 1) - a; d = b - a; t = np.clip(q @ d / (d @ d), 0, 1); return np.linalg.norm(q - t[:, None] * d, axis=1)
def meander(u, v):
    "a Greek key, u and v both running 0 to 1 over one turn of it: how far from the line"
    u = u % 1; pts = [(0, .08), (.84, .08), (.84, .92), (.22, .92), (.22, .40), (.55, .40), (.55, .62)]; return np.min([seg2(u, v, a, b) for a, b in zip(pts, pts[1:])] + [seg2(u, v, (1., .08), (1.2, .08))], 0)
def glyph(u, v, i):
    "one of ten signs, in a cell from -1 to 1: how far inside it"
    x = np.abs(u); s = [np.minimum(np.minimum(box2(u, v + .35, .10, .55), box2(u, v - .12, .46, .10)), np.abs(np.hypot(u / .8, (v - .55)) - .26) - .09),   # ankh
        np.minimum(np.abs(np.hypot(u, v * 1.9) - .62) - .11, np.hypot(u, v) - .22), np.abs(v - .22 * np.arcsin(np.sin(u * 9)) / 1.57) - .12, np.abs(np.hypot(u, v) - .46) - .12,   # eye, water, sun
        np.minimum(np.abs(np.hypot(u, v) - .46) - .10, np.hypot(u, v) - .16), np.maximum(np.hypot(u, v + .35) - .72, -.35 - v), smax(np.hypot((u - .1 * v) / .28, v / .85) - 1, -v - .8, .1) * .3,   # loaf, reed
        np.minimum(seg2(u, v, (-.5, -.55), (.5, -.55)) - .12, np.minimum(seg2(u, v, (-.05, -.5), (-.35, .1)) - .22, seg2(u, v, (-.3, .2), (-.55, .55)) - .15)), box2(x - .38, v, .12, .62), np.minimum(box2(u, v + .55, .6, .12), np.minimum(box2(u, v, .12, .5), box2(u, v - .5, .42, .12)))]   # bird, pillars, djed
    return -np.choose(i.astype(int) % 10, s)
def writing(u, v, w, h, seed=0):
    "a column of signs: 1 where one is cut"
    c, r = np.floor(u / w), np.floor(v / h); i = np.floor(np.abs(np.sin(c * 12.9 + r * 78.2 + seed * 3.7)) * 997) % 10; return sst(-.03, .05, glyph(((u / w) % 1 - .5) * 2.5, ((v / h) % 1 - .5) * 2.5, i))
def laurel(u, v, n):
    "a garland along u, which runs 0 to 1: leaves in pairs along a stem"
    q = (u * n) % 1; return np.maximum(near(v, .05, .04), sst(1.1, .9, np.hypot((q - .5 - .35 * (np.abs(v) - .5)) / .30, (np.abs(v) - .48) / .40)))
def spot(d, r, s): return np.exp(-(np.maximum(d - r, 0) / s) ** 2)
def fire(t, k): return tone(k, 'ember')
def faint(c, k, m): return c * (1 - k * m)[:, None]
def inlay(t, c, k, m, col, edge=.30): return dark(mix(c, tone(k, col), m), m, edge)
def leafy(t, k, c, y, col='lichen', h=.30, a=.8):
    "moss creeping up from the ground, thickest in the shade and on ledges"
    m = sst(.50, .66, noise(t['P'], 13) + .25 * (1 - t['ao']) + .16 * t['N'][:, 1] - .9 * np.maximum(y, 0) / h * .4) * sst(h, h * .3, y); return mix(c, tone(k + .02, col), a * m)
def sandy(t, k, c, y, h=.24): m = sst(.42, .60, noise(t['P'], 9) * .7 + .42 * np.clip(t['N'][:, 1], 0, 1) + .22 * (1 - t['ao']) - .7 * np.maximum(y, 0) / h * .5) * sst(h, h * .2, y); return mix(c, tone(np.clip(k * .8 + .22, 0, .86), 'sand'), .85 * m)

# ---------------------------------------------------------------- the Pantheon
def brazier():
    K = tower([('Turret', 'Root', (0, 1.80, 0)), ('Muzzle', 'Turret', (0, 2.34, 0))]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal('gold'), metal('bronze')
    def base(P):
        a, b, _ = wedge(P, 4); d = np.minimum(slab(P, .50, 0, .11, .02), slab(P, .43, .10, .21, .018)); d = np.minimum(d, slab(P, .36, .20, .29, .016)); d = np.minimum(d, torus(P, .285, .335, .050, .9)); return np.minimum(d, drum(P, .300, .28, .31))
    def basep(t):
        P = t['P']; y = P[:, 1]; k = value(t); c = tone(k, 'marble'); g = near(y - .335, .050) * (np.hypot(P[:, 0], P[:, 2]) < .345); c = inlay(t, c, k, g * (1 - 0), 'gold'); c = np.where((g > .5)[:, None], gold(t), c); u, w, f = face(P); m = meander(u / .105, (y - .118) / .078) < .11
        m = m * (w > .425) * band(y, .116, .198); c = inlay(t, c, k - .02, m * 1., 'red'); return leafy(t, k, c, y)
    add('base', base, (-.52, -.01, -.52), (.52, .40, .52), 620, Wt(Root=1), basep, h=.0095, flat=True)
    R = lambda y: prof(y, [(.34, .262), (.70, .258), (1.10, .242), (1.52, .212)]); NF = 16
    def flute(P): return np.abs(np.sin(angle(P) * NF / 2))
    def shaft(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = r - R(y) + .026 * np.sqrt(np.clip(1 - (1 - flute(P)) ** 2, 0, 1)) * sst(.36, .42, y) * sst(1.52, 1.46, y); d = smax(d * .8, np.maximum(.33 - y, y - 1.56), .01)
        return np.minimum(d, np.min([torus(P, R(A([q]))[0] - .004, q, .020, 1.3) for q in (1.495,)], 0))
    def shaftp(t): P = t['P']; y = P[:, 1]; k = value(t) - .03; c = tone(k, 'marble'); g = near(y - 1.495, .030); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); return leafy(t, k, c, y, h=.62, a=.55)
    add('shaft', shaft, (-.30, .32, -.30), (.30, 1.58, .30), 1500, Wt(Root=1), shaftp, h=(.0075, .018, .0075))
    # red cloth hung from the capital in swags, long between them, and a gold garland round the middle
    def hang(P): a = angle(P); v = np.abs(((a / (2 * pi) * 4 + .5) % 1) - .5) * 2; return a, v, 1.50 - prof(v, [(0, .20), (.55, .27), (.74, .62), (.90, .74), (1, .76)])   # v: 0 at the middle of a swag, 1 where it hangs
    def cloth(P): a, v, lo = hang(P); r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; s = (1.50 - y); f = .016 * np.sin(v * 21) * sst(.62, .74, v) + .012 * np.sin((s / (.14 + .2 * v)) * 9) * sst(.60, .50, v); q = R(y) + .030 + .035 * s * sst(.5, .8, v) + f; return smax(np.abs(r - q) * .7 - .015, np.maximum(lo - y, y - 1.53) * .8, .012)
    def clothp(t): a, v, lo = hang(t['P']); y = t['P'][:, 1]; k = value(t) + .02; c = tone(k, 'red'); g = np.maximum(band(y - lo, .028, .060), (y - lo < .012) * 1.); c = np.where((g > .5)[:, None], tone(k + .06, 'gold'), dark(c, g)); d = near(v - 1, .10, .02) * sst(.14, .10, np.abs(y - lo - .20) + np.abs(v - 1) * .6); return inlay(t, c, k + .05, d, 'gold')
    add('cloth', cloth, (-.36, .70, -.36), (.36, 1.56, .36), 1150, Wt(Root=1), clothp, h=.009)
    def capital(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = smax((r - prof(y, [(1.52, .215), (1.56, .250), (1.62, .335), (1.665, .375), (1.68, .368)])) * .75, np.maximum(1.52 - y, y - 1.685), .006); d = np.minimum(d, slab(P, .405, 1.675, 1.775, .012)); X = np.stack([np.abs(P[:, 0]), y, np.abs(P[:, 2])], 1)
        return np.minimum(d, np.minimum(ell(X, (.345, 1.80, .345), (.075, .085, .075)), ell(X, (.345, 1.88, .345), (.030, .055, .030))))
    def capp(t): P = t['P']; y = P[:, 1]; k = value(t); c = tone(k, 'marble'); u, w, f = face(P); r = np.hypot(P[:, 0], P[:, 2]); g = np.maximum((w > .392) * np.maximum(band(y, 1.672, 1.692), band(y, 1.757, 1.78)), (y > 1.782) * (r > .38)); a, b, _ = wedge(P, 22); egg = band(y, 1.60, 1.668) * near(a, .020); c = inlay(t, c, k, egg * (w < .39), 'red'); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.)); return c
    add('capital', capital, (-.45, 1.50, -.45), (.45, 1.96, .45), 820, Wt(Root=1), capp, h=.009, flat=True)
    # the fire bowl: bronze, with a lion on the side it throws from and rams' horns round the rim
    def bowl(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = smax((r - prof(y, [(1.77, .17), (1.81, .10), (1.87, .085), (1.92, .14), (1.99, .29), (2.08, .375), (2.14, .385)])) * .7, np.maximum(1.77 - y, y - 2.145), .008); d = smax(d, -ell(P, (0, 2.20, 0), (.345, .17, .345)), .008); d = np.minimum(d, torus(P, .375, 2.14, .030)); d = np.minimum(d, torus(P, .095, 1.875, .030)); return d
    def bowlp(t): P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t); c = bronze(t); a, b, _ = wedge(P, 16); g = np.maximum((y > 2.108) * 1., near(y - 1.875, .034)); lf = (np.hypot(a / .038, (y - 2.015) / .060) < 1) * (y < 2.09) * (r > .2); g = np.maximum(g, lf * 1.); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); inn = (r < .34) * (y > 2.02); c = mix(c, tone(.55 + .3 * noise(P, 20), 'ember'), .7 * inn); return glow(c, inn * .6)
    add('bowl', bowl, (-.42, 1.76, -.42), (.42, 2.19, .42), 900, Wt(Turret=1), bowlp, h=.0085)
    def prongs(P):
        a, b, _ = wedge(P, 6, .5); q = np.stack([np.abs(a), P[:, 1], b], 1); h = curve([(0, 2.06, .36), (0, 2.13, .445), (0, 2.25, .465), (0, 2.345, .405)], 12); T, O, D = along(q, h); return np.linalg.norm(O, axis=1) - prof(T, [(0, .040), (.5, .030), (1, .006)])
    add('prongs', prongs, (-.51, 2.0, -.51), (.51, 2.38, .51), 620, Wt(Turret=1), lambda t: gold(t), h=.0085)
    L = A([0, 2.045, .385])
    def lion(P):
        q = P - L; X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); an = np.arctan2(X[:, 0], X[:, 1]); r = np.hypot(X[:, 0], X[:, 1]); d = smax(r - .145 - .016 * np.cos(an * 15), np.abs(X[:, 2] - .01) - .050 * np.clip(1.25 - r / .15, .2, 1), .015) * .8
        d = blend(.03, d, ell(X, (0, .010, .045), (.085, .090, .070))); d = blend(.02, d, ell(X, (0, -.030, .100), (.050, .042, .048))); d = blend(.012, d, ell(X, (.022, -.045, .128), (.026, .022, .022))); d = blend(.008, d, ell(X, (0, -.020, .148), (.018, .012, .014))); d = blend(.012, d, cap(X, (.016, .045, .105), (.062, .050, .085), .015, .012)); d = smax(d, -ell(X, (0, -.085, .115), (.030, .020, .050)), .008); return blend(.01, d, ell(X, (.082, .078, .02), (.026, .028, .020)))
    def lionp(t): q = t['P'] - L; x = np.abs(q[:, 0]); c = gold(t); e = np.hypot((x - .038) / .016, (q[:, 1] - .024) / .010); m = np.maximum(sst(1.1, .8, e), sst(1.1, .7, np.hypot(x / .032, (q[:, 1] + .084) / .020))) * (q[:, 2] > .05); return glow(mix(c, tone(.8 + 0 * x, 'ember'), m), m)
    add('lion', lion, L - [.18, .18, .07], L + [.18, .18, .19], 560, Wt(Turret=1), lionp, h=.006, res=1.3)
    rg = np.random.default_rng(3); co = [(np.sqrt(rg.uniform(0, 1)) * .30, rg.uniform(0, 2 * pi), rg.uniform(.045, .075)) for _ in range(30)]
    def coals(P): return np.minimum(ell(P, (0, 2.045, 0), (.34, .05, .34)), np.min([rbox(P, (r * np.sin(a), 2.07 + .10 * (1 - (r / .3) ** 2) * (i % 3) / 2, r * np.cos(a)), (s, s * .7, s * .8), .018, turn3(a * 3, .3 * np.sin(i), .4 * np.cos(i * 2))) for i, (r, a, s) in enumerate(co)], 0))
    def coalp(t): k = value(t); h = np.clip(.95 * (1 - t['ao']) + .55 * noise(t['P'], 30) - .08 - .5 * t['cv'], 0, 1); return glow(mix(tone(k * .6 - .05, 'black'), tone(.25 + h, 'ember'), sst(.10, .35, h)), sst(.10, .4, h))
    add('coals', coals, (-.36, 2.0, -.36), (.36, 2.27, .36), 520, Wt(Turret=1), coalp, h=.0095, res=.9); return K

MC = A([0, 2.09, 0]); MR = .36
def mirror():
    K = tower([('Turret', 'Root', (0, 1.55, 0)), ('Mirror', 'Turret', MC), ('Muzzle', 'Mirror', MC + [0, 0, .12])]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal('gold'), metal('bronze')
    def base(P): return np.min([drum(P, .50, 0, .08, .018), drum(P, .445, .07, .15, .016), drum(P, .39, .14, .22, .014)], 0)
    def basep(t): P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t); c = tone(k, 'marble'); g = (r > .38) * band(y, .192, .225) * (r < .40); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.)); a, b, _ = wedge(P, 14); c = faint(c, .30, near(a, .003, .004) * (t['N'][:, 1] < .5) * (y < .14)); return leafy(t, k, c, y)
    add('base', base, (-.52, -.01, -.52), (.52, .24, .52), 640, Wt(Root=1), basep, h=.0095, flat=True)
    def core(P): r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = drum(P, .215, .20, 1.16, .01); a, b, _ = wedge(P, 4); door = np.maximum(box2(a, y - .56, .075, .30), .17 - b); arch = np.maximum(np.hypot(a, y - .86) - .075, .17 - b); return smax(d, -np.minimum(door, arch), .008)
    def corep(t): P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t); c = tone(k + .02, 'red'); a, b, _ = wedge(P, 4); o = np.minimum(box2(a, y - .56, .075, .30), np.hypot(a, y - .86) - .075); inn = (r < .205) * (o < .005); fr = band(o, .004, .030) * (r > .2) + band(y, 1.08, 1.12) + band(y, .24, .27); c = np.where((fr > .5)[:, None], gold(t), dark(c, np.clip(fr, 0, 1))); w = np.clip(1.15 - (y - .26) / .75, 0, 1); return glow(mix(c, tone(.25 + .6 * w, 'ember'), inn * 1.), inn * .8 * w)
    add('core', core, (-.24, .20, -.24), (.24, 1.18, .24), 620, Wt(Root=1), corep, h=.0095, flat=True)
    def cols(P):
        a, b, _ = wedge(P, 8, .5); q = np.stack([a, P[:, 1], b - .325], 1); r, y = np.hypot(q[:, 0], q[:, 2]), P[:, 1]; an = np.arctan2(q[:, 0], q[:, 2]); d = smax((r - prof(y, [(.26, .052), (.6, .051), (1.02, .042)]) + .005 * np.abs(np.sin(an * 5))) * .9, np.maximum(.2 - y, y - 1.10), .004); d = np.minimum(d, np.hypot(r - .050, (y - .245)) - .020); d = np.minimum(d, smax((r - prof(y, [(1.02, .044), (1.06, .058), (1.11, .080)])) * .8, np.maximum(1.02 - y, y - 1.115), .004)); return np.minimum(d, rbox(q, (0, 1.135, 0), (.078, .026, .078), .006))
    def colp(t): y = t['P'][:, 1]; k = value(t) + .02; c = tone(k, 'marble'); g = np.maximum(band(y, 1.03, 1.108), band(y, .222, .268)); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); return leafy(t, k, c, y, h=.6, a=.5)
    add('columns', cols, (-.43, .20, -.43), (.43, 1.17, .43), 2700, Wt(Root=1), colp, h=(.0075, .0095, .0075), flat=True)
    def roof(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = drum(P, .405, 1.15, 1.30, .01); d = np.minimum(d, drum(P, .450, 1.29, 1.345, .012)); a, b, _ = wedge(P, 20); cone = smax((r - prof(y, [(1.33, .43), (1.42, .30), (1.50, .20), (1.56, .165)]) - .012 * np.abs(np.cos(angle(P) * 10)) ** 6) * .62, np.maximum(1.33 - y, y - 1.56), .01); d = np.minimum(d, cone)
        a, b, _ = wedge(P, 8); return np.minimum(d, ell(np.stack([a, y, b], 1), (0, 1.375, .425), (.042, .070, .026)))
    def roofp(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t); c = tone(k, 'marble'); fz = band(y, 1.175, 1.28) * (r > .39) * (r < .42); c = inlay(t, c, k, fz, 'red'); u = angle(P) / (2 * pi); m = (meander(u * 24, (y - 1.19) / .075) < .12) * band(y, 1.18, 1.275); a, b, _ = wedge(P, 8); ant = (np.hypot(a / .046, (y - 1.375) / .074) < 1) * (r > .395) * (y > 1.35); g = np.maximum(m * fz, np.maximum(band(y, 1.318, 1.35) * (r > .44), ant)); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.))
        tl = (y > 1.345) * (r < .42) * (1 - ant); rows = np.abs(((r / .075) % 1) - .06); c = mix(c, tone(k - .02, 'red'), tl * 1.); c = faint(c, .30, tl * sst(.09, .02, rows)); rg_ = tl * (np.abs(np.cos(angle(P) * 10)) ** 6 > .55); return mix(c, tone(k + .10, 'red'), .6 * rg_)
    add('roof', roof, (-.47, 1.13, -.47), (.47, 1.58, .47), 1100, Wt(Root=1), roofp, h=.009, stuff=dict(red='marble'))
    yk = curve([(.475, 2.09, 0), (.455, 1.90, 0), (.345, 1.73, 0), (.18, 1.645, 0), (0, 1.615, 0)], 20)
    def yoke(P):
        X = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); T, O, D = along(X, yk); nn = O[:, 0] * D[:, 1] - O[:, 1] * D[:, 0]; d = smax(np.abs(nn) - .030, np.abs(O[:, 2]) - .050 - .014 * T, .012); d = np.minimum(d, smax(np.hypot(X[:, 1] - 2.09, X[:, 2]) - .070, np.abs(X[:, 0] - .475) - .045, .01)); d = np.minimum(d, ell(X, (.53, 2.09, 0), (.032, .045, .045)))
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; return np.minimum(d, smax((r - prof(y, [(1.53, .175), (1.56, .165), (1.59, .10), (1.64, .075)])) * .8, np.maximum(1.53 - y, y - 1.64), .008))
    def yokep(t): P = t['P']; y = P[:, 1]; x = np.abs(P[:, 0]); c = bronze(t); q = np.hypot(y - 2.09, P[:, 2]); g = np.maximum((x > .44) * near(q - .058, .014), (x > .515) * 1.); g = np.maximum(g, near(y - 1.575, .016) * (np.hypot(x, P[:, 2]) < .2)); X = np.stack([x, y, P[:, 2]], 1); T, O, D = along(X, yk); g = np.maximum(g, near(O[:, 2], .016) * (np.linalg.norm(O, axis=1) < .07) * (T < .93) * (T > .1)); return np.where((g > .5)[:, None], gold(t), dark(c, g * 1.))
    add('yoke', yoke, (-.58, 1.52, -.19), (.58, 2.18, .19), 900, Wt(Turret=1), yokep, h=.0085)
    def rays(P):   # long and short rays in turn, like the sun's on a crown
        q = P - MC; a = np.arctan2(q[:, 0], q[:, 1]); r = np.hypot(q[:, 0], q[:, 1]); w = 2 * pi / 16; i = np.floor(a / w + .5); u = a - i * w; L = np.where(i % 2 == 0, .525, .455); s = np.clip((L - r) / (L - MR + .02), -1, 1); return r, u * r, s, L, q
    def gem(P): return ell(P, MC + [0, 0, .045], (.068, .068, .055))
    add('gem', gem, MC - [.08, .08, .02], MC + [.08, .08, .11], 260, Wt(Mirror=1), lambda t: glow(tone(.74 + .2 * value(t), 'ember'), 1. + 0 * t['ao']), h=.006, res=1.2)
    def disc(P):
        r, u, s, L, q = rays(P); bowl = .55 * np.minimum(r, MR) ** 2 - .045; d = smax(np.abs(q[:, 2] - bowl) * .9 - .018, r - MR, .008); rim = np.hypot(r - MR, q[:, 2] - .025) - .030; ry = smax(np.maximum(np.abs(u) - .052 * s, r - L) * .8, np.abs(q[:, 2] - .020) - .016 * np.clip(1.2 - np.abs(u) / .05, .25, 1), .004); d = np.minimum(d, np.minimum(rim, np.maximum(ry, MR - .02 - r)))
        d = np.minimum(d, np.hypot(r - .066, q[:, 2] - .0) - .020); d = np.minimum(d, smax(np.hypot(q[:, 1], q[:, 2] - .01) - .030, np.maximum(np.abs(q[:, 0]) - .46, MR - .01 - np.abs(q[:, 0])), .006)); return np.minimum(d, smax(r - .15 + .5 * np.clip(-q[:, 2] - .05, 0, 1), np.maximum(q[:, 2] + .01, -.115 - q[:, 2]), .012))
    def discp(t):
        r, u, s, L, q = rays(t['P']); a = np.arctan2(q[:, 0], q[:, 1]); k = value(t); fr = (t['N'][:, 2] > .0) * (r < MR - .025); c = gold(t); sil = metal('steel', k0=.10)(t); c = mix(c, sil, fr * 1.); eng = np.maximum(near(r - .125, .004), near(r - .30, .005)); w = np.abs(((a / (2 * pi) * 24) % 1) - .5) * 2; ry = (r > .13) * (r < .29) * (w < .62 * (.29 - r) / .16 + .05); c = mix(c, gold(t), np.maximum(eng, ry) * fr); c = faint(c, .30, fr * near(w - (.62 * (.29 - r) / .16 + .05), .05, .04) * (r > .13) * (r < .29)); c = mix(c, tone(1.05 - r * 4.5, 'ember'), fr * sst(.19, .05, r) * .85)
        bk = (q[:, 2] < -.02) * (r < .33) * (r > .16); c = np.where((bk > .5)[:, None], bronze(t), c); lau = laurel(a / (2 * pi), (r - .245) / .055, 18) * bk; c = mix(c, gold(t), lau); return glow(c, fr * np.clip(.75 - 2.2 * r + .45 * ry, 0, 1))
    add('disc', disc, MC - [.55, .55, .14], MC + [.55, .55, .12], 2900, Wt(Mirror=1), discp, h=(.0065, .0065, .006), res=1.25, stuff=dict(steel='gold')); return K

def jupiter():
    S = dict(hand=1.22, head=1.06, leg=1.10, tris=.95, wide=1.20, arm=1.06); K = kit(S, lambda J, HC: [('Cape', 'Chest', J['chest'] + A([.04, .16, -.15])), ('CapeTip', 'Cape', J['chest'] + A([.04, -.22, -.21]))]); K.idn = {b[0] for b in K.bones}
    J, HC, H, hk, add, Wt, metal, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.metal, K.value, K.up; gold = metal('gold')
    def mus(X, d, P):   # the chest, ribs and belly of a heroic nude
        y = X[:, 1] - dy; x = X[:, 0]; g = sst(-.02, .05, X[:, 2]); d = d - .026 * np.exp(-(((x - .100) / .085) ** 2 + ((y - 1.385) / .058) ** 2)) * g; d = d + g * (.013 * np.exp(-(x / .013) ** 2) * (y > 1.02) * (y < 1.45) + .012 * np.exp(-((y - 1.315 + .9 * (x - .10) ** 2) / .012) ** 2) * (x < .20))
        d = np.where((y > .55) & (y < 1.14) & (x < .34), smax(d, (np.hypot(x, X[:, 2] / .84) - prof(y, [(.55, .40), (.72, .29), (.90, .215), (.98, .186), (1.14, .186)])) * .8, .02), d)   # room for the mantle
        for yy in (1.250, 1.185, 1.115): d = d + .008 * np.exp(-((y - yy) / .010) ** 2) * (x < .085) * g
        d = d + .009 * np.exp(-((x - .095) / .012) ** 2) * (y > 1.04) * (y < 1.29) * g + .014 * np.exp(-((y - 1.01 - .55 * x) / .014) ** 2) * (x > .05) * (x < .22) * g
        for i in range(3): d = d + .006 * np.exp(-((y - 1.295 + .045 * i + .35 * (x - .17)) / .008) ** 2) * (x > .135) * (x < .25) * g
        return d + .010 * np.exp(-(X[:, 0] / .016) ** 2) * sst(.02, -.05, X[:, 2]) * (y > 1.0) * (y < 1.45)
    f, lo, hi, w = person(K, [(.90, .188), (1.0, .176), (1.10, .178), (1.25, .236), (1.38, .276), (1.46, .256), (1.53, .155), (1.58, .100), (1.66, .078)], (.122, .108, .074, .088, .058), (.140, .118, .080, .096, .062), (.060, .085, .138), mus, .78, 0., .07)
    vein = lambda P: sst(.012, .004, np.abs(noise(P + .05 * np.stack([noise(P + i, 12) - .5 for i in (0, 5, 9)], 1) * 2 + 3, 6.5) - .5)) * sst(.44, .56, noise(P + 21, 5))
    def body(t):
        P = t['P']; k = value(t) + .01; c = tone(k, 'marble'); x = np.abs(P[:, 0]); Q = np.stack([x, P[:, 1], P[:, 2]], 1); v = vein(P); c = mix(c, tone(k + .10, 'gold'), v); F, L = Limb(J['elbow'], J['wrist'])(Q), Limb(J['knee'], J['ankle'])(Q); g = np.maximum((F[0] > .42) * (F[0] < .97) * (F[1] < .1), (L[0] > .12) * (L[0] < .93) * (L[1] < .13)) * 1.; c = dark(mix(c, gold(t), g), g); r = np.maximum(near(F[0] - .70, .10, .02) * (F[1] < .1), near(L[0] - .52, .26, .02) * near(L[2], .7, .1) * (L[1] < .13)) * (g > .5); c = inlay(t, c, k, r, 'red'); foot = sum(near(P[:, 2] - J['ankle'][2] - z, .012) for z in (.04, .10)) * (P[:, 1] < .11) * (x < .42) + (P[:, 1] < .020); return mix(c, gold(t), np.clip(foot, 0, 1))
    add('body', f, lo, hi, 2300, w, body, h=.0095)
    def headp(t):
        q = (t['P'] - HC) / hk; x, y = np.abs(q[:, 0]), q[:, 1]; k = value(t) + .05; c = tone(k, 'marble'); fr = q[:, 2] > .05; c = mix(c, tone(k + .1, 'gold'), vein(t['P'] + 2)); c = faint(c, .40, fr * np.exp(-(((x - .043) / .032) ** 2 + ((y - .014) / .017) ** 2))); br = np.exp(-(np.abs(y - .043 - .25 * (x - .02) + 1.6 * np.maximum(x - .06, 0) ** 1.2) / .010) ** 2) * sst(.008, .016, x) * sst(.088, .076, x) * fr; c = mix(c, tone(k - .15, 'gold'), br); m = fr * np.hypot((x - .043) / .0215, (y - .008) / .0125); g = (m < 1.05) * fr; return glow(eyes_glow(c, q, .043, .008, (.0215, .0125)), g)
    skull = K.skull; add('head', lambda P: skull(P, 1.1), H(-.15, -.24, -.16), H(.15, .18, .20), 1000, Wt(Head=lambda P: sst(HC[1] - .20, HC[1] - .10, P[:, 1]) + .05, Neck=lambda P: sst(HC[1] - .10, HC[1] - .20, P[:, 1])), headp, h=.0065, res=1.6, stuff=dict(skin='marble'))
    rg = np.random.default_rng(8); cl, bd = [], []
    for i in range(90): v = nrm(rg.normal(size=3)); v[1] = abs(v[1]) * 1.1 - .35; v = nrm(v); cl += [(H(*(v * [.118, .125, .120] + [0, .022, -.014])), rg.uniform(.028, .040))] if not (v[2] > .30 and v[1] < .55) else []
    for i in range(26): a = rg.uniform(-1., 1.) * 2.1; cl.append((H(.125 * np.sin(a), rg.uniform(-.19, -.06), -.035 - .095 * np.cos(a)), rg.uniform(.034, .046)))
    for i in range(46): a = rg.uniform(-1.25, 1.25); v = rg.uniform(0, 1); bd.append((H((.098 - .045 * v) * np.sin(a), -.075 - .030 * abs(np.cos(a)) - .125 * v * np.cos(a) ** .5, .035 + (.095 - .018 * v) * np.cos(a)), rg.uniform(.024, .036) * (1 - .2 * v)))
    bd += [(H(x * s, y, z), r) for s in (1, -1) for x, y, z, r in ((.012, -.056, .136, .016), (.030, -.062, .128, .017), (.046, -.078, .112, .018))]
    def balls(P, c): return np.min([np.linalg.norm(P - p, axis=1) - r * hk for p, r in c], 0) + .0035 * np.sin(np.min([np.linalg.norm(P - p, axis=1) for p, r in c], 0).clip(0, .05) * 260)
    mouth = lambda P: ell(P, H(0, -.083, .140), A([.022, .007, .030]) * hk)
    hairp = lambda t: tone(value(t) - .15 + .04 * noise(t['P'], 40), 'gold')
    add('hair', lambda P: np.minimum(smax(ell(P, H(0, .030, -.022), A([.138, .134, .134]) * hk), ((P - HC)[:, 2] / hk - .045 - .9 * np.maximum((P - HC)[:, 1] / hk - .06, 0)) * hk, .01), balls(P, cl)), H(-.20, -.27, -.20), H(.20, .20, .14), 1000, Wt(Head=1), hairp, h=.0072)
    add('beard', lambda P: smax(balls(P, bd), -mouth(P), .004), H(-.15, -.27, -.01), H(.15, -.02, .19), 640, Wt(Head=1), hairp, h=.0062, res=1.2)
    def crown(P):
        q = (P - HC) / hk @ turn3(0, -.12, 0); a = np.arctan2(q[:, 0], q[:, 2] + .012); r = np.hypot(q[:, 0], (q[:, 2] + .012) * .97); d = np.maximum(np.abs(r - .140) - .012, np.abs(q[:, 1] - .078) - .020); w_ = 2 * pi / 11; i = np.clip(np.floor(a / w_ + .5), -4, 4); u = a - i * w_; an = .95; s = (r - .138) * np.sin(an) + (q[:, 1] - .080) * np.cos(an); o = (r - .138) * np.cos(an) - (q[:, 1] - .080) * np.sin(an); L = .185; ry = np.maximum(np.maximum(np.abs(u) * r, np.abs(o) * 1.5) - .024 * np.clip(1 - s / L, 0, 1), np.maximum(-.01 - s, s - L)); return np.minimum(d, ry) * hk * .85
    add('crown', crown, H(-.34, .0, -.34), H(.34, .26, .36), 620, Wt(Head=1), gold, h=.0075)
    # a red mantle: wrapped round his hips, its top rolled over, one end thrown over his left shoulder and down his back
    def wr(P): th = np.arctan2(P[:, 0], P[:, 2] / .86); r = np.hypot(P[:, 0], P[:, 2] / .86); top = 1.01 + dy + .055 * np.sin(th); v = (top - P[:, 1]) / (.40 + .13 * np.cos(th + .9)); return th, r, v, top
    def wrap(P): th, r, v, top = wr(P); f = np.abs(np.sin(th * 5 + 2.4 * v + .9 * np.sin(th * 2))); R = .196 + .125 * np.clip(v, 0, 1.1) ** .85 + .036 * sst(0, .35, v) + .026 * f * sst(.03, .4, v); d = smax(np.abs((r - R) * .7) - .015, np.maximum(-v, v - 1) * .36, .01); roll = np.hypot(r - .215, P[:, 1] - top) - .036 - .008 * np.sin(th * 9 + 40 * (P[:, 1] - top)); return blend(.015, d, roll * .9)
    def wrp(t): th, r, v, top = wr(t['P']); k = value(t) + .03; c = tone(k, 'red'); g = np.maximum(band(v, .885, .965, .012), band(v, .82, .845, .008)); return dark(mix(c, tone(k + .06, 'gold'), g), g)
    sd = lambda x: (lambda P: .62 * sst(.05, .9, wr(P)[2]) * sst(-.06, .06, P[:, 0] * x)); add('wrap', wrap, (-.40, .42 + dy, -.37), (.40, 1.13 + dy, .37), 1350, Wt(Hips=lambda P: 1 - .62 * sst(.05, .9, wr(P)[2]), Thigh_L=sd(1), Thigh_R=sd(-1)), wrp, h=.011)
    sh = curve([J['hips'] + A(p) for p in ((.17, .10, .13), (.215, .33, .185), (.20, .47, .135), (.17, .535, .0), (.13, .47, -.15), (.03, .30, -.205))], 24)
    def sash(P): T, O, D = along(P, sh); n_ = nrm(np.cross(D, A([1., 0, 0]) * .25 + np.stack([O[:, 0] * 0, 0 * T, 0 * T], 1))); s = O[:, 0]; n = np.sqrt(np.maximum((O * O).sum(1) - s * s, 0)); return smax(np.abs(s) - .082, n - .026 - .008 * np.sin(s * 120), .012)
    lo_, hi_ = around(sh, .11); add('sash', sash, lo_, hi_, 420, Wt(Chest=lambda P: sst(.02, .25, along(P, sh)[0]) + 1e-3, Spine=lambda P: sst(.25, .0, along(P, sh)[0])), lambda t: (lambda s, k: dark(mix(tone(k, 'red'), tone(k + .06, 'gold'), near(np.abs(s) - .066, .012)), near(np.abs(s) - .066, .012)))(along(t['P'], sh)[1][:, 0], value(t) + .03), h=.0085)
    def cp(P): v = (1.49 + dy - P[:, 1]) / 1.0; x = P[:, 0] - .05; hw = .17 + .13 * v; return v, x / hw
    def cape(P): v, u = cp(P); z = -(.205 + .17 * np.clip(v, 0, 1.2)) + .05 * np.abs(u) ** 2.2 + .026 * np.sin(u * 9 + 2 * v) * np.clip(v, .15, 1); return smax((np.abs(P[:, 2] - z) - .014) * .66, np.maximum((np.abs(u) - 1) * .2, np.maximum(-v, v - 1 + .05 * np.abs(np.sin(u * 4.5))) * .9), .01)
    def capep(t): v, u = cp(t['P']); k = value(t) + .02; g = np.maximum(band(v, .90, .95, .008), sst(.90, .93, np.abs(u))); b = (meander(u * 4.5, (v - .78) / .08) < .12) * band(v, .78, .865, .003) * (np.abs(u) < .86); c = tone(k, 'red'); return dark(mix(c, tone(k + .06, 'gold'), np.maximum(g, b)), np.maximum(g, b))
    cv = lambda P: cp(P)[0]; add('cape', cape, (-.30, .46 + dy, -.47), (.40, 1.53 + dy, -.08), 620, Wt(Chest=lambda P: sst(.35, .0, cv(P)) + 1e-3, Cape=lambda P: sst(0, .35, cv(P)) * sst(1, .5, cv(P)), CapeTip=lambda P: sst(.5, 1., cv(P))), capep, h=.011, res=.9)
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); K.fist(s, x, Limb(J['elbow'] * m, J['wrist'] * m), J['wrist'] * m, 'marble', tris=330)
    gl = K.grips['L'][0]; add('palm', lambda P: ell(P, gl, (.050, .058, .050)), gl - .07, gl + .07, 90, Wt(Hand_L=1), lambda t: tone(value(t) + .02, 'marble'), h=.008)
    def plinth(P): return np.min([drum(P, .60, -.40, -.31, .018), drum(P, .545, -.32, -.24, .014), drum(P, .490, -.25, -.06, .01), drum(P, .535, -.075, .0, .014)], 0)
    def plp(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .10; c = tone(k, 'marble'); u = angle(P) / (2 * pi); fz = band(y, -.235, -.085) * (r < .505) * (r > .48); c = inlay(t, c, k, fz, 'red'); m = laurel(u, (y + .16) / .052, 30) * fz; g = np.maximum(m, band(y, -.052, -.018) * (r > .52)); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.)); c = mix(c, tone(k + .1, 'gold'), vein(P + 4) * (y > -.02)); return leafy(t, k, c, y + .40, h=.36)
    add('plinth', plinth, (-.62, -.41, -.62), (.62, .01, .62), 1000, Wt(Root=1), plp, h=.0095, flat=True)
    # the thunderbolt as the Greeks drew it: a grip, and three forks of lightning from either end
    def forks():
        out = []
        for s in (1, -1):
            for i, (x, y) in enumerate(((0, .78), (.16, .60), (-.16, .60))):
                p = [A([0, .10 * s, 0])]; n = 5
                for j in range(1, n + 1): u = j / n; p.append(A([x * np.sin(u * pi * .62) * 1.15 + (.045 if j % 2 else -.045) * (1 - .5 * u) * (j < n), s * (.10 + (y - .10) * u), (.040 if (j + i) % 2 else -.040) * (j < n)]))
                out += [(p[j], p[j + 1], j / n, (j + 1) / n) for j in range(n)]
        return out
    FK = forks(); hb = Wt(Weapon=1)
    def bolt(P): d = np.min([cap(P, a, b, .026 * (1 - u) + .006, .026 * (1 - v) + .003) for a, b, u, v in FK], 0); return np.minimum(d, smax(np.hypot(P[:, 0], P[:, 2]) - prof(np.abs(P[:, 1]), [(0, .036), (.07, .034), (.095, .058), (.13, .050), (.17, .020)]), np.abs(P[:, 1]) - .17, .006))
    def boltp(t): P = t['P']; r = np.hypot(P[:, 0], P[:, 2]); g = np.abs(P[:, 1]) < .125; c = np.where(g[:, None], gold(t), tone(.72 + .28 * value(t) + .1 * np.sin(P[:, 1] * 60), 'ember')); return glow(c, (~g) * 1.)
    add('bolt', bolt, (-.26, -.80, -.09), (.26, .80, .09), 900, hb, boltp, h=(.0065, .009, .0065), group=1); return K

# ---------------------------------------------------------------- the Balance
def pylon(K, w0, w1, y0, y1, flare, look, tris=900):
    "a battered sandstone block with rolled corners, a flaring cornice and painted walls"
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold'); Wd = lambda y: w0 + (w1 - w0) * np.clip((y - y0) / (y1 - y0), 0, 1); yc = y1 + .17
    def steps(P): return np.minimum(slab(P, w0 + .12, 0, .10, .016), slab(P, w0 + .055, .09, y0 + .01, .014))
    def stepp(t): P = t['P']; y = P[:, 1]; u, w, f = face(P); k = value(t); c = tone(k, 'sand'); j = np.maximum(near(((u / .155 + .5 * (y > .095)) % 1) - .5, .012, .02), near(y - .096, .003)); c = faint(c, .40, j * (t['N'][:, 1] < .6)); g = band(y, y0 - .040, y0 - .012) * (w > w0 + .04) * (w < w0 + .07); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.)); return sandy(t, k, c, y)
    add('steps', steps, (-w0 - .14, -.01, -w0 - .14), (w0 + .14, y0 + .03, w0 + .14), 620, Wt(Root=1), stepp, h=.010, flat=True)
    def wall(P):
        u, w, f = face(P); y = P[:, 1]; W_ = Wd(y); d = smax(w - W_, np.maximum(y0 - y, y - y1 - .02), .012); X = np.abs(P); d = np.minimum(d, np.maximum(np.hypot(X[:, 0] - W_, X[:, 2] - W_) - .032, np.maximum(y0 - y, y - y1))); q = (y - y1) / .17; fl = smax((w - w1 - .010 - flare * np.clip(q, 0, 1) ** 2.2) * .8, np.maximum(y1 - y, y - yc), .008); d = np.minimum(d, fl); d = np.minimum(d, slab(P, w1 + flare + .020, yc - .01, yc + .05, .012))
        pn = np.maximum(np.abs(u) - W_ + .060, np.maximum(y0 + .05 - y, y - y1 + .05)); d = np.where(pn < 0, d + .010 * sst(0, -.012, pn), d); return np.minimum(d, np.maximum(np.hypot(w - w1 - .006, y - y1) - .026, 0 * y - 1))
    def wallp(t):
        P = t['P']; u, w, f = face(P); y = P[:, 1]; W_ = Wd(y); k = value(t); c = tone(k, 'sand'); pn = (np.abs(u) < W_ - .066) * (y > y0 + .055) * (y < y1 - .055); c = look(t, c, k, u / np.maximum(W_ - .066, .01), (y - y0 - .055) / (y1 - y0 - .11), u, y, f, pn * 1.)
        q = (y - y1) / .17; lv = (q > .17) * (q < .93) * (w > w1) * (y < yc - .012); s = np.floor((u / (w1 + flare * np.clip(q, 0, 1) ** 2.2)) * 5.5 + 50) % 3; stripe = np.where((s == 0)[:, None], tone(k, 'blue'), np.where((s == 1)[:, None], tone(k + .02, 'teal'), tone(k, 'red'))); c = mix(c, stripe, lv * .92); e = near(((u / (w1 + flare * np.clip(q, 0, 1) ** 2.2)) * 5.5) % 1 - .5, .5, .0) * 0 + (np.abs(((u / (w1 + flare * np.clip(q, 0, 1) ** 2.2)) * 5.5) % 1 - .5) > .43)
        g = np.maximum(lv * e, np.maximum(near(y - y1, .028) * (w > w1 - .01), (y > yc - .012) * (w > w1 + flare))); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.)); return sandy(t, k, c, y - y0 + .10)
    R_ = w1 + flare + .05; R_ = max(R_, w0 + .05); add('wall', wall, (-R_, y0 - .02, -R_), (R_, yc + .07, R_), tris, Wt(Root=1), wallp, h=.0095, res=1.15, stuff=dict(blue='marble', teal='marble', red='marble')); return yc + .05

def cobra():
    Y = 1.30; n1, n2, hd = A([0, Y + .17, -.12]), A([0, Y + .42, -.11]), A([0, Y + .70, .03]); K = tower([('Turret', 'Root', (0, Y, 0)), ('Neck1', 'Turret', n1), ('Neck2', 'Neck1', n2), ('Head', 'Neck2', hd), ('Jaw', 'Head', hd + [0, -.005, .05]), ('Muzzle', 'Head', hd + [0, .015, .27])]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold')
    def look(t, c, k, a, b, u, y, f, pn):   # columns of signs under a winged disk, a blue foot
        ft = pn * sst(.17, .165, b); c = mix(c, tone(k, 'blue'), ft); c = mix(c, tone(k + .04, 'gold'), ft * (np.abs(((u / .055) % 1) - .5) < .14)); mid = pn * (b > .20) * (b < .74); cl = np.abs(((a + 1) * 1.5) % 1 - .5); g = mid * np.maximum(cl > .465, 0); w = mid * writing(u + .2, y, .112, .112, 1) * (cl < .40); c = mix(c, tone(k + .01, 'sand') * [1.02, .98, .90], mid * .5); col = np.where((np.floor((a + 1) * 1.5) == 1)[:, None], tone(k - .02, 'red'), tone(k - .02, 'blue')); c = dark(mix(c, col, w), w, .25)
        x = np.abs(a); dk = pn * sst(.155, .140, np.hypot(u, (y - (Y - .375)))* 1.0 + .07); v = (y - (Y - .375) + .10 * x ** 1.5) / .055; wg = pn * (x > .2) * (x < .98) * sst(1.05, .95, np.abs(v)); c = mix(c, np.where(((np.floor(v * 1.5 + 9) % 2) > 0)[:, None], tone(k, 'blue'), tone(k + .04, 'teal')), wg); c = mix(c, tone(k + .12, 'white'), wg * (np.abs((a * 11) % 1 - .5) > .42)); c = dark(mix(c, tone(k + .05, 'red'), dk), dk); g = np.maximum(g, np.maximum(pn * near(np.hypot(u, y - (Y - .375)) - .083, .009), pn * np.maximum(near(b - .185, .012), near(b - .755, .012)))); return dark(mix(c, gold(t), g), g)
    pylon(K, .39, .285, .19, 1.08, .085, look, 1000)
    sp = [(.24 * np.cos(a) * s, Y + .055 + h, .24 * np.sin(a) * s) for a, s, h in ((2.6, 1.02, 0), (3.5, 1.02, 0), (4.4, 1., .005), (5.3, 1., .01), (6.2, .98, .015), (7.1, .96, .025), (8.0, .92, .04), (8.9, .86, .06), (9.8, .76, .085), (10.5, .60, .10))]; coil = curve(sp + [(0, Y + .17, -.155), (0, Y + .26, -.175)], 54)
    def coilf(P): T, O, D = along(P, coil); return np.linalg.norm(O, axis=1) - prof(T, [(0, .012), (.18, .050), (.5, .070), (1, .088)])
    def scale(P, t_, a, n, m): v = t_ * n; u = a * m + .5 * (np.floor(v) % 2); return np.hypot((u % 1 - .5) * 2, v % 1)
    def coilp(t):
        T, O, D = along(t['P'], coil); k = value(t) - .16; o = nrm(O); a = np.arctan2(o[:, 1], np.einsum('ij,ij->i', o, np.cross(D, A([0, 1., 0])))); s = scale(t['P'], T, a / (2 * pi), 44, 7); c = tone(k + .03 - .18 * sst(.75, 1.1, s), 'gold'); b = (np.floor(T * 11) % 2) * (T > .1) * (a > -.5); return dark(mix(c, tone(k - .14 * sst(.75, 1.1, s), 'blue'), b), b, .3)
    add('coil', coilf, (-.34, Y - .02, -.34), (.34, Y + .30, .34), 1150, Wt(Turret=lambda P: sst(Y + .28, Y + .12, P[:, 1]) + .01, Neck1=lambda P: sst(Y + .12, Y + .28, P[:, 1])), coilp, h=.0085, stuff=dict(blue='cap', gold='gold'))
    nk = curve([(0, Y + .15, -.15), (0, Y + .26, -.175), (0, Y + .42, -.145), (0, Y + .58, -.070), (0, Y + .69, .0), (0, Y + .715, .045)], 30)
    def nl(P): T, O, D = along(P, nk); n = np.cross(D, A([1., 0, 0])); return T, O[:, 0], -np.einsum('ij,ij->i', O, n) * -1   # along, across, toward the back or the belly
    def hw(T): return prof(T, [(0, .088), (.18, .13), (.36, .245), (.52, .285), (.68, .24), (.84, .125), (1, .075)])
    def neck(P): T, x, n = nl(P); w = hw(T); q = np.abs(x) / w; th = prof(T, [(0, .088), (.25, .075), (.5, .058), (.8, .060), (1, .066)]); bend = .11 * w * np.clip(q, 0, 1.2) ** 2 * sst(.2, .45, T) * sst(.95, .7, T); ed = np.hypot(q, (n + bend * 1.6) / th); return smax((ed - 1) * np.minimum(w, th) * .8, np.maximum(-T, T - 1) * .1 - .004, .01)
    def neckp(t):   # the underside in gold plates, lapis and carnelian cells on the hood, an eye on its back
        T, x, n = nl(t['P']); w = hw(T); q = np.abs(x) / w; k = value(t) - .13; bl = t['N'][:, 2] > -.1; v = T * 15; pl = near(x, .052 + .02 * np.sin(T * 3), .004); c = tone(k + .02 - .20 * sst(.25, .0, v % 1), 'gold'); cell = bl * (1 - pl) * sst(.16, .20, T) * sst(.96, .92, T); i = np.floor(q * 4.2 + T * 8) % 3; cc = np.where((i == 0)[:, None], tone(k, 'blue'), np.where((i == 1)[:, None], tone(k + .03, 'teal'), tone(k + .02, 'red'))); c = mix(c, cc, cell); ln = cell * np.maximum(np.abs((q * 4.2 + T * 8) % 1 - .5) > .41, q > .90); ln = np.maximum(ln, cell * near(np.abs(x) - .060, .008)); c = np.where((ln > .5)[:, None], gold(t), dark(c, ln * 1.))
        s = scale(t['P'], T, x * 5.5, 16, 2.2); bk = tone(k + .02 - .16 * sst(.75, 1.1, s), 'blue'); e = np.hypot(np.abs(x) - .105, (T - .50) * .52); o = np.maximum(near(e - .058, .014), (e < .026) * 1.); bk = dark(mix(bk, gold(t), np.maximum(o, q > .90)), np.maximum(o, (q > .90) * 1.)); c = np.where(bl[:, None], c, bk); return glow(c, bl * cell * (i == 1) * .8 * (1 - ln))
    add('hood', neck, (-.31, Y + .12, -.28), (.31, Y + .74, .12), 1500, Wt(Neck1=lambda P: sst(.45, .15, nl(P)[0]) + .005, Neck2=lambda P: sst(.15, .45, nl(P)[0]) * sst(.98, .75, nl(P)[0]), Head=lambda P: sst(.75, .98, nl(P)[0])), neckp, h=.0075, res=1.25, stuff=dict(blue='cap', teal='cap', red='cap'))
    def hx(P): q = P - hd; return np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
    def headf(P):
        X = hx(P); d = blend(.04, ell(X, (0, .030, .035), (.098, .064, .115)), ell(X, (0, .022, .150), (.066, .044, .105))); d = blend(.02, d, ell(X, (.070, .030, .030), (.040, .038, .060))); d = blend(.012, d, cap(X, (.044, .066, .150), (.082, .078, .060), .016, .020)); d = smax(d, -ell(X, (.071, .046, .118), (.018, .015, .026)), .006); d = np.minimum(d, ell(X, (.060, .046, .116), (.017, .015, .024))); d = smax(d, -(X[:, 1] + .006 - .05 * np.clip(X[:, 2] - .15, 0, 1)), .008)
        return np.minimum(d, cap(X, (.034, .004, .205), (.032, -.062, .212), .011, .002))
    def headp(t):
        X = hx(t['P']); k = value(t) - .12; c = gold(t); s = scale(t['P'], X[:, 2] * 1.0, X[:, 0], 26, 22); c = mix(c, tone(k - .12 * sst(.7, 1.1, s), 'blue'), (X[:, 1] > .075 - .25 * np.clip(X[:, 2] - .05, 0, 1)) * (X[:, 0] < .050)); e = np.hypot((X[:, 1] - .046) / .0155, (X[:, 2] - .116) / .0245); eye = (e < 1.0) * (X[:, 0] > .050); c = mix(c, tone(.15 + 0 * k, 'blue'), sst(1.7, 1.4, e) * (X[:, 0] > .05)); c = mix(c, tone(.80 - .35 * e, 'orb'), eye * 1.); m = (X[:, 1] < .004) * (t['N'][:, 1] < -.3) * (X[:, 0] < .06); c = mix(c, tone(k + .1, 'red'), m * 1.); fang = (X[:, 1] < -.006) * (X[:, 2] > .185); c = mix(c, tone(k + .25, 'bone'), fang * 1.); return glow(c, eye * 1.)
    add('head', headf, hd - [.13, .09, .10], hd + [.13, .13, .28], 900, Wt(Head=1), headp, h=.0055, res=1.5)
    def jaw(P): X = hx(P); return smax(ell(X, (0, -.022, .110), (.068, .030, .125)), X[:, 1] + .012, .008)
    add('jaw', jaw, hd + [-.09, -.07, -.03], hd + [.09, .01, .26], 260, Wt(Jaw=1), lambda t: mix(gold(t), tone(value(t) + .05, 'red'), (t['N'][:, 1] > .5) * (hx(t['P'])[:, 0] < .052) * 1.), h=.0055, res=1.2)
    sc = hd + A([0, .185, .0])
    def disk(P): q = P - sc; r = np.hypot(q[:, 0], q[:, 1]); d = smax(r - .105, np.abs(q[:, 2]) - .034 * np.sqrt(np.clip(1.15 - (r / .105) ** 2, .05, 1.1)), .008); return np.minimum(np.minimum(d, np.hypot(r - .105, q[:, 2]) - .016), cap(P, sc - [0, .12, 0], sc - [0, .09, 0], .030, .030))
    add('sun', disk, sc - [.13, .15, .05], sc + [.13, .13, .05], 320, Wt(Head=1), lambda t: (lambda r: glow(mix(gold(t), tone(.72 - 4. * r, 'orb'), sst(.090, .086, r)), sst(.090, .086, r)))(np.hypot(*(t['P'] - sc)[:, :2].T)), h=.0065, res=1.2); return K

EC = A([0, 1.82, 0]); ER = .33
def horus(x, y):
    "the eye of Horus, x running toward the nose: the white, the ring of the iris, and everything drawn in kohl"
    u = np.clip((x + .20) / .42, 0, 1); up = .018 + .088 * np.sin(u * pi) ** .8; lo = .018 - .062 * np.sin(u * pi) ** .9; white = np.minimum(up - y, y - lo) * ((x > -.20) * (x < .22)); iris = np.hypot(x - .0, y - .030)
    lid = np.minimum(np.abs(y - up), np.abs(y - lo)) + 9 * np.maximum(np.abs(x - .01) - .215, 0); tail = seg2(x, y, (-.19, .018), (-.285, .018)); ub = np.clip((x + .28) / .52, 0, 1); brow = np.abs(y - .085 - .100 * np.sin(ub * pi * .85 + .25)) + 9 * np.maximum(np.abs(x + .02) - .26, 0)
    drop = seg2(x, y, (.065, -.045), (.045, -.190)); s = np.linspace(0, 1, 15); a = s * 4.9; rr = .125 * (1 - .78 * s); cx, cy = -.140, -.125; pts = np.stack([cx + rr * np.cos(a * 1. + .78) * 1.05, cy + rr * np.sin(a + .78) * .78], 1); curl = np.min([seg2(x, y, p, q) for p, q in zip(pts, pts[1:])], 0); link = seg2(x, y, (-.055, -.040), tuple(pts[0])); return white, iris, np.min([lid - .012, tail - .014, brow - .017, drop - (.010 + .016 * np.clip((-.04 - y) / .15, 0, 1)), curl - .012, link - .012], 0)
def eye():
    K = tower([('Turret', 'Root', (0, 1.38, 0)), ('Mirror', 'Turret', EC), ('Muzzle', 'Mirror', EC + [0, .03, .14]), ('WingL', 'Mirror', EC + [.28, -.12, -.02]), ('WingL2', 'WingL', EC + [.61, .10, -.04]), ('WingR', 'Mirror', EC + [-.28, -.12, -.02]), ('WingR2', 'WingR', EC + [-.61, .10, -.04])]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold')
    def look(t, c, k, a, b, u, y, f, pn):   # a tall feather of truth between two columns of signs
        ft = pn * sst(.145, .14, b); c = mix(c, tone(k, 'blue'), ft); c = mix(c, tone(k + .04, 'gold'), ft * (np.abs(((u / .055) % 1) - .5) < .14)); mid = pn * (b > .165); x = np.abs(a); sd = mid * (x > .50); w = sd * writing(np.abs(u) + .03, y, .125, .115, 4); c = dark(mix(c, tone(k - .02, 'blue'), w), w, .25); q = (b - .20) / .74; cy = mid * sst(.46, .44, x); c = mix(c, tone(k - .02, 'blue'), cy); fw = .30 * np.sin(np.clip(q, 0, 1) * pi * .78 + .18) ** .7; fe = cy * (x < fw) * (q > 0) * (q < 1); c = mix(c, tone(k + .10 - .22 * (np.abs(((q * 15 - 2.2 * x) % 1) - .5) > .40), 'white'), fe * 1.); c = mix(c, tone(k + .02, 'teal'), fe * (q < .24)); g = np.maximum(fe * (x < .035), np.maximum(mid * near(x - .475, .028, .01), pn * near(b - .155, .012))); g = np.maximum(g, cy * near(x - fw, .025, .01) * (q > 0) * (q < 1)); return dark(mix(c, gold(t), g), g)
    pylon(K, .42, .262, .20, 1.14, .095, look, 1000)
    def stand(P):
        P = P + [0, .24, 0]; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; X = np.stack([np.abs(P[:, 0]), y, P[:, 2]], 1); d = smax((r - prof(y, [(1.59, .20), (1.63, .185), (1.66, .09), (1.72, .070), (1.80, .085)])) * .75, np.maximum(1.59 - y, y - 1.80), .008); hn = curve([(.03, 1.735, 0), (.20, 1.72, 0), (.365, 1.84, 0), (.425, 2.06, 0), (.385, 2.27, 0), (.335, 2.38, 0)], 20); T, O, D = along(X, hn); return np.minimum(d, np.linalg.norm(O, axis=1) - prof(T, [(0, .060), (.35, .052), (.75, .034), (1, .006)]))
    add('horns', stand, (-.49, 1.34, -.22), (.49, 2.17, .22), 1000, Wt(Turret=lambda P: sst(1.54, 1.44, P[:, 1]) + 1e-3, Mirror=lambda P: sst(1.44, 1.54, P[:, 1])), lambda t: (lambda y, r, k: np.where(((y < 1.70) & (r < .25))[:, None], mix(gold(t), tone(k, 'blue'), band(y, 1.60, 1.635)), np.where((band(y, 1.78, 1.83) + (y > 2.30) + band(y, 2.02, 2.05) > .5)[:, None], gold(t), tone(k + .04, 'bone'))))(t['P'][:, 1] + .24, np.hypot(t['P'][:, 0], t['P'][:, 2]), value(t)), h=.0085)
    def sun(P):
        q = P - EC; r = np.hypot(q[:, 0], q[:, 1]); d = smax(r - ER, np.abs(q[:, 2]) - .028 - .050 * np.sqrt(np.clip(1 - (r / ER) ** 2, 0, 1)), .010); d = np.minimum(d, np.hypot(r - ER, q[:, 2]) - .030); w, i, kh = horus(q[:, 0], q[:, 1]); fr = q[:, 2] > 0; d = np.where(fr, d - .014 * sst(.006, -.006, kh) - .010 * sst(.066, .050, i), d); return d * .9
    def sunp(t):
        q = t['P'] - EC; r = np.hypot(q[:, 0], q[:, 1]); k = value(t); fr = t['N'][:, 2] > .0; w, i, kh = horus(q[:, 0], q[:, 1]); rm = r > ER - .030; c = tone(k - .02, 'blue'); a = np.arctan2(q[:, 0], q[:, 1]); st = (np.abs(((a / (2 * pi) * 32) % 1) - .5) < .22) * (r > .255); c = mix(c, tone(k + .05, 'gold'), st * 1.); c = mix(c, gold(t), near(r - .250, .007)); wh = (w > .004) * (r < .25); c = mix(c, tone(k + .22, 'white'), wh * 1.); ii = sst(.062, .057, i); c = mix(c, tone(1.05 - 7 * i, 'orb'), ii); c = mix(c, A([.03, .03, .12]), sst(.024, .020, i)); c = dark(mix(c, gold(t), sst(.003, -.003, kh)), sst(.003, -.003, kh), .5)
        rb = np.abs(((a / (2 * pi) * 24) % 1) - .5) * 2; bk = mix(tone(k, 'red'), tone(k + .05, 'gold'), (rb < .30) * (r > .10) + near(r - .10, .012)); c = np.where(fr[:, None], c, bk); c = np.where(rm[:, None], gold(t), dark(c, sst(ER - .04, ER - .03, r))); g = fr * (ii * 1. + .55 * wh + .28 * (r < .25)); return glow(c, np.clip(g, 0, 1) * ~rm)
    add('sun', sun, EC - [.38, .38, .10], EC + [.38, .38, .12], 1500, Wt(Mirror=1), sunp, h=(.0062, .0062, .0062), res=1.7)
    def wp(t, a, v, s, i): k = value(t) + .03 - .16 * s ** 3 + .10 * sst(.12, .04, s); c = tone(k, 'blue'); c = mix(c, tone(k + .06, 'white'), sst(.87, .90, v)); c = mix(c, tone(k + .03, 'red'), sst(.60, .585, v)); c = mix(c, tone(k + .06, 'gold'), sst(.03, .02, np.abs(v - .60))); c = mix(c, tone(k + .02, 'teal'), sst(.315, .30, v)); c = mix(c, tone(k + .06, 'gold'), sst(.03, .02, np.abs(v - .31))); return mix(c, tone(k + .06, 'gold'), sst(.03, .0, v))
    K.idn.add('Hips'); K.ids['Hips'] = K.ids['Mirror']; wingpair(K, EC + A([.27, -.05, -.02]), .66, .42, 8, wp, 620, up=.08, lift=.42)
    for q in K.parts[-2:]: q['stuff'] = dict(blue='feather', white='feather', red='feather', teal='feather')
    return K

def anubis():
    RAMPS['night'] = ['06060f', '10101f', '1c1e33', '30344f', '525a78', '8e98b4', 'e2ecfa']
    S = dict(hand=1.22, head=1.10, leg=1.14, tris=1.5, wide=1.16, arm=1.06, skip=('khopesh', 'shield')); K = jackal(S, 'Scales', ([(.90, .176), (1.0, .160), (1.10, .162), (1.25, .226), (1.38, .276), (1.46, .262), (1.53, .165), (1.58, .100), (1.66, .080)], (.118, .102, .070, .084, .056), (.130, .110, .076, .092, .057), (.056, .082, .138))); J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; gold = metal('gold')
    for p in K.parts:
        if p['name'] in ('body', 'head', 'handL', 'handR'): p['stuff'] = dict(night='granite')
    def plinth(P): return np.min([slab(P, .56, -.42, -.33, .016), slab(P, .505, -.34, -.27, .012), slab(P, .455, -.28, -.08, .01), slab(P, .505, -.095, .0, .012)], 0)
    def plp(t):
        P = t['P']; y = P[:, 1]; u, w, f = face(P); k = value(t) + .10; c = tone(k, 'sand'); fz = band(y, -.265, -.100) * (w < .47); c = inlay(t, c, k, fz, 'blue'); g = fz * writing(u + .5, y + .2425, .125, .125, 7) * (np.abs(y + .18) < .0625); up = y > -.012; rim = up * near(w - .43, .012); tp_ = up * (w < .415); c = mix(c, tone(k - .22, 'night'), tp_ * 1.); g = np.maximum(g, np.maximum(rim, band(y, -.070, -.030) * (w > .49))); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.)); return sandy(t, k, c, y + .42, h=.30)
    add('plinth', plinth, (-.58, -.43, -.58), (.58, .01, .58), 620, Wt(Root=1), plp, h=.0095, stuff=dict(night='granite'), flat=True)
    # a lotus sceptre with a blue sun in the flower
    hb = Wt(Weapon=1); O_ = A([0, 1.16, 0])
    def staff(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = smax(r - prof(y, [(-1.08, .024), (.80, .021), (.86, .034), (.90, .046), (.94, .034)]), np.maximum(y - .96, -1.08 - y), .004); d = np.minimum(d, np.min([np.hypot(r - .024, (y - q)) - .014 for q in (-.16, .16, .74, -.98)], 0)); a, b, i = wedge(P, 6)
        for off, L, w, out in ((0, .25, .062, .13), (.5, .20, .050, .17)):
            a, b, i = wedge(P, 6, off); v = (y - .93) / L; c_ = .030 + out * np.clip(v, 0, 1.1) ** 1.3; d = np.minimum(d, smax((np.hypot((b - c_) * 1.0, 0) - .012), np.maximum(np.abs(a) - w * np.sin(np.clip(v, 0, 1) * pi * .80 + .42) ** 1.0 * (v < 1.1), np.maximum(-v, v - 1) * L), .005) * .8)
        return d
    def staffp(t): y = t['P'][:, 1]; a, b, i = wedge(t['P'], 6); k = value(t); c = tone(k, 'blue'); g = np.minimum.reduce([np.abs(y - q) for q in (-.16, .16, .74, -.98)]) < .024; g = g | (y > .82) & (y < .935) | (y < -.96); c = np.where(g[:, None], gold(t), c); pt = y > .935; return np.where(pt[:, None], mix(tone(k + .02, 'blue'), tone(k + .05, 'gold'), sst(1.07, 1.15, y)), np.where((np.abs(y) < .15)[:, None], tone(k - .05, 'leather'), c))
    add('staff', staff, (-.21, -1.10, -.21), (.21, 1.22, .21), 900, hb, staffp, h=(.0065, .016, .0065), group=1, stuff=dict(blue='cap'))
    add('orb', lambda P: np.linalg.norm(P - O_, axis=1) - .098, O_ - .11, O_ + .11, 260, hb, lambda t: glow(tone(.38 + .42 * noise(t['P'], 26), 'orb'), 1. + 0 * t['ao']), h=.008, group=1, res=1.2)
    # the scales: a heart in one pan, a feather in the other
    so = A([1.4, 1., 0])
    def sc_(P): q = P - so; return q, np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
    def scales(P):
        q, X = sc_(P); d = np.minimum(cap(X, (0, -.10, 0), (0, .06, 0), .017), blend(.01, cap(X, (0, -.10, 0), (.17, -.075, 0), .016, .013), cap(X, (.17, -.075, 0), (.25, -.10, 0), .013, .010))); d = np.minimum(d, np.hypot(np.hypot(X[:, 0], X[:, 1] - .085) - .022, X[:, 2]) - .010); p = X - A([.25, 0, 0])
        for i in range(3): a = i * 2 * pi / 3 + .5; d = np.minimum(d, cap(X, (.25, -.10, 0), (.25 + .105 * np.cos(a), -.42, .105 * np.sin(a)), .0065))
        r = np.hypot(p[:, 0], p[:, 2]); d = np.minimum(d, smax(np.abs(ell(p, (0, -.415, 0), (.128, .070, .128))) - .010, p[:, 1] + .418, .005)); return np.minimum(d, np.hypot(r - .125, p[:, 1] + .418) - .010)
    add('scales', scales, so - [.41, .51, .15], so + [.41, .13, .15], 1000, Wt(Scales=1), lambda t: gold(t), h=.007, group=1)
    def load(P): q, X = sc_(P); h = A([.25, -.395, 0]); s = q - h; ht = blend(.02, ell(np.stack([np.abs(s[:, 0]), s[:, 1], s[:, 2]], 1), (.026, .030, 0), (.036, .038, .034)), cap(s, (0, .02, 0), (0, -.025, 0), .034, .012)); s = q + [.25, .36, 0]; u = np.clip((s[:, 1] + .05) / .20, 0, 1); fe = smax(np.abs(s[:, 2] + .02) - .008, np.maximum(np.abs(s[:, 0] - .03 * u ** 2) - .036 * np.sin(u * pi * .82 + .2), np.abs(s[:, 1] - .05) - .10), .005); return np.minimum(ht, fe * .8)
    add('load', load, so - [.34, .46, .06], so + [.34, -.20, .06], 260, Wt(Scales=1), lambda t: np.where((t['P'][:, 0] > so[0])[:, None], tone(value(t) + .05, 'red'), tone(value(t) + .2, 'white')), h=.006, group=1, stuff=dict(white='feather', red='cap')); return K

# ---------------------------------------------------------------- what is left when one falls, the same heap for all three
def heap(seed, stones, spread=.62):
    "tumbled blocks: where each lies, how big, and how it is turned"
    rg = np.random.default_rng(seed); out = []
    for i in range(stones): a = i * 2.4 + rg.uniform(-.4, .4); r = spread * np.sqrt((i + .5) / stones); s = rg.uniform(.055, .125); out.append((A([r * np.sin(a), s * .55 + .16 * max(0, .35 - r), r * np.cos(a)]), A([s * rg.uniform(1., 1.6), s * .8, s * rg.uniform(.8, 1.2)]), turn3(rg.uniform(0, 6), rg.uniform(-.5, .5), rg.uniform(-.5, .5))))
    return out
def blocks(P, H_): return np.min([rbox(P, c, h, .012, R) for c, h, R in H_], 0) + .010 * (noise(P, 16) - .5)
def lying(P, a, b, off=0.): L = Limb(a, b, (0, 1, 0)); t, r, th = L(P); return t, r, th + off, L
def marble_ruin():
    K = tower([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold'); H_ = heap(3, 22); w = Wt(Root=1); dr = [((-.34, .17, -.16), (.10, .19, -.30), .175), ((.20, .16, .10), (.44, .16, .34), .165), ((-.28, .15, .34), (-.44, .13, .12), .160)]
    def drums(P):
        d = drum(P, .30, 0, .15, .02); r = np.hypot(P[:, 0], P[:, 2]); d = np.minimum(d, smax(r - .235 + .020 * np.sqrt(np.clip(1 - (1 - np.abs(np.sin(angle(P) * 8))) ** 2, 0, 1)), np.maximum(-P[:, 1], P[:, 1] - .30 - .20 * noise(P * [1, 0, 1], 4) - .25 * P[:, 0]), .01))
        for a, b, R in dr: t, r, th, L = lying(P, a, b); d = np.minimum(d, smax(r - R + .018 * np.sqrt(np.clip(1 - (1 - np.abs(np.sin(th * 8))) ** 2, 0, 1)), np.maximum(-t, t - 1) * L.L - .03 * noise(P, 9), .01))
        return d
    def drp(t): k = value(t) - .06; P = t['P']; c = tone(k, 'marble'); r = np.hypot(P[:, 0], P[:, 2]); g = band(P[:, 1], .10, .15) * (r < .31) * (r > .24); c = np.where((g > .5)[:, None], gold(t), c); return leafy(t, k, c, P[:, 1], h=.5)
    add('drums', drums, (-.66, -.01, -.56), (.66, .62, .60), 1500, w, drp, h=.0095, flat=True)
    add('blocks', lambda P: blocks(P, H_), (-.85, -.01, -.85), (.85, .40, .85), 1100, w, lambda t: leafy(t, value(t) - .06, tone(value(t) - .04, 'marble'), t['P'][:, 1], h=.4), h=.0105)
    def rag(P): th = np.arctan2(P[:, 0] - .02, P[:, 2] - .30); r = np.hypot((P[:, 0] - .02) / 1.25, P[:, 2] - .30); y = .030 + .17 * np.exp(-(np.hypot(P[:, 0] - .12, P[:, 2] - .18) / .16) ** 2) + .020 * np.sin(th * 5 + r * 22); return smax(np.abs(P[:, 1] - y) * .7 - .013, r - .27 - .05 * np.sin(th * 3 + 1), .01)
    add('rag', rag, (-.42, -.01, -.06), (.46, .30, .66), 480, w, lambda t: (lambda k, e: dark(mix(tone(k, 'red'), tone(k + .05, 'gold'), e), e))(value(t) + .02, band(np.hypot((t['P'][:, 0] - .02) / 1.25, t['P'][:, 2] - .30) - .05 * np.sin(np.arctan2(t['P'][:, 0] - .02, t['P'][:, 2] - .30) * 3 + 1), .225, .250)), h=.009)
    q = A([-.05, .17, .02]); Q = turn3(.5, -1.0, .2); add('ring', lambda P: (lambda X: np.hypot(np.hypot(X[:, 0], X[:, 1]) - .20, X[:, 2]) - .026 + .0 * X[:, 0])((P - A([-.42, .13, -.42])) @ Q), (-.68, -.02, -.68), (-.16, .36, -.16), 260, w, gold, h=.0085); return K
def sand_ruin():
    K = tower([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold'); H_ = heap(11, 24); w = Wt(Root=1)
    def stump(P): u, d_, f = face(P); y = P[:, 1]; d = np.minimum(slab(P, .44, 0, .10, .016), smax(d_ - .36 + .10 * y, np.maximum(-y, y - .22 - .34 * noise(P * [1, 0, 1] + 2, 3.2) - .16 * P[:, 2]), .012)); X = np.abs(P); return np.minimum(d, np.maximum(np.hypot(X[:, 0] - .345, X[:, 2] - .345) - .032, y - .30 - .4 * P[:, 0] * np.sign(P[:, 2])))
    def stp(t): P = t['P']; u, d_, f = face(P); y = P[:, 1]; k = value(t) - .06; c = tone(k, 'sand'); m = (np.abs(u) < .29) * band(y, .12, .235) * (d_ > .30); c = mix(c, tone(k, 'blue'), m); c = mix(c, tone(k + .04, 'gold'), m * (np.abs(((u / .055) % 1) - .5) < .14)); g = band(y, .235, .262) * (np.abs(u) < .30) * (d_ > .30); w_ = (y > .28) * (np.abs(u) < .27) * (d_ > .29) * writing(u + .2, y, .112, .112, 1); c = mix(c, tone(k - .02, 'blue'), w_); return sandy(t, k, np.where((g > .5)[:, None], gold(t), c), y, h=.3)
    add('stump', stump, (-.47, -.01, -.47), (.47, .66, .47), 800, w, stp, h=.0100, flat=True, res=1.1, stuff=dict(blue='marble')); cor = [(A([.42, .14, .36]), A([.24, .07, .09]), turn3(.6, .15, .32)), (A([-.48, .12, .22]), A([.20, .07, .09]), turn3(-1.1, -.2, .25))]
    def corn(P): return np.min([(lambda q: rbox(q + np.stack([0 * q[:, 0], 0 * q[:, 0], -.7 * (q[:, 1] + .07) ** 2 * 6], 1), (0, 0, 0), h, .01))((P - c) @ R) for c, h, R in cor], 0)
    def corp(t):
        k = value(t) - .06; c0 = tone(k, 'sand')
        for c, h, R in cor: q = (t['P'] - c) @ R; i = (np.abs(q) < h + .06).all(1); s = np.floor(q[:, 0] / .055 + 50) % 3; col = np.where((s == 0)[:, None], tone(k, 'blue'), np.where((s == 1)[:, None], tone(k + .02, 'teal'), tone(k, 'red'))); m = i * (np.abs(q[:, 1]) < .050) * (np.abs(q[:, 0]) < h[0] - .012) * (t['N'] @ R[:, 2] > .3); c0 = mix(c0, col, m * 1.); e = i * (q[:, 1] > .048); c0 = np.where((e > .5)[:, None], gold(t), c0)
        return c0
    add('cornice', corn, (-.80, -.02, -.10), (.80, .40, .72), 420, w, corp, h=.0085, res=1.2, stuff=dict(blue='marble', teal='marble', red='marble'))
    add('blocks', lambda P: blocks(P, H_), (-.85, -.01, -.85), (.85, .40, .85), 1100, w, lambda t: sandy(t, value(t) - .06, tone(value(t) - .06, 'sand'), t['P'][:, 1], h=.25), h=.0105); D_ = A([-.18, .22, .52]); R_ = turn3(-.3, -.85, .15)
    def shard(P): q = (P - D_) @ R_; r = np.hypot(q[:, 0], q[:, 1]); return smax(smax(r - .24, np.abs(q[:, 2]) - .022 - .010 * sst(.20, .22, r), .006), q[:, 0] * .5 + q[:, 1] * .8 - .05 - .02 * np.sin(q[:, 0] * 60), .004)
    add('shard', shard, D_ - .30, D_ + .30, 260, w, lambda t: (lambda r: np.where((r > .20)[:, None], gold(t), tone(value(t) + .1, 'blue')))(np.hypot(*((t['P'] - D_) @ R_)[:, :2].T)), h=.0085); return K

ALL = dict(brazier='Tower', mirror='Tower', jupiter='Guardian', cobra='Tower', eye='Tower', anubis='Guardian', marble_ruin='Ruin', sand_ruin='Ruin')
if __name__ == '__main__':
    n, T = sys.argv[1], int(os.environ.get('T', 1536)); finish(ALL[n], globals()[n], sys.argv[2], T, 1024 if T >= 1024 else T, moves='tower_moves:' + n.upper())
