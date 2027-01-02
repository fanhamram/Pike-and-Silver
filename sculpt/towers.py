"""The towers, two for each side, sculpted and painted like the troops. The base guardians are in guardians.py and use the same tools.
python towers.py brazier|mirror|cobra|eye|marble_ruin|sand_ruin out.pkl

The Pantheon builds in marble: a Doric column with a fire on top, and a round temple carrying a burning mirror like the one Archimedes is
said to have turned on ships. The Balance builds in sandstone: a pylon with a rearing cobra, the uraeus on a pharaoh's brow, and a pylon
carrying the winged sun with the eye of Horus in it. Whatever hangs from the bone Turret turns to face what the tower is shooting at; the rest stands still."""
from troops import *
from troops import turn3
from masonry import *
RAMPS['eye'] = RAMPS['orb']

# ---------------------------------------------------------------- shapes for buildings
def tower(bones):
    "the kit's tools with a tower's own bones instead of a body's"
    K = kit(dict(hand=1., head=1., leg=1., tris=1., wide=1.), lambda J, HC: []); K.bones[:] = [('Root', None, A([0, 0, 0.]))] + [(n, p, A(j, float)) for n, p, j in bones]
    K.ids.clear(); K.ids.update({b[0]: i for i, b in enumerate(K.bones)}); K.idn = set(K.ids); K.grips.clear(); return K
def site(bones):
    "a tower whose light is the same all round, and whose pieces lie exactly on the sculpt, with nothing under the ground"
    K = tower(bones); add = K.add; K.value = light; K.metal = gild
    def put(name, f, *a, low=None, **k):
        "low: the piece as it was turned on a wheel or squared, where thinning out the sculpt would leave its edges ragged"
        add(name, f, *a, **k); p = K.parts[-1]
        if p['low'] is None: return
        v, i = low or p['low']; o = v.copy()
        for _ in range(3): d = f(v); n = np.stack([f(v + e) - f(v - e) for e in np.eye(3) * .002], 1) / .004; v = v - np.clip(d / np.maximum((n * n).sum(1), .2), -.01, .01)[:, None] * n
        far = np.linalg.norm(v - o, axis=1) > .02; v[far] = o[far]
        if low:
            i = i[~np.all([f(A([a, b, 12 - a - b]) / 12 @ v[i]) < -.012 for a in range(13) for b in range(13 - a)], 0)]   # what lies wholly inside the piece
        p['low'] = v, i[~(v[i][:, :, 1] < .004).all(1)]
    K.add = put; return K
def turned(rows, n=0, at=(0, 0), wide=(1, 1), by=0., corner=.018):
    "a piece turned from rows of (how wide, how high). n: how many sides, or 0 for a square block with its corners rounded off"
    out = []
    for r, y in rows:
        if n: a = np.arange(n) * 2 * pi / n; x, z = r * np.sin(a), r * np.cos(a)
        else: c = min(corner, r * .5); x, z = A([(-r + c, r), (r - c, r), (r, r - c), (r, -r + c), (r - c, -r), (-r + c, -r), (-r, -r + c), (-r, r - c)]).T
        x, z = x * wide[0], z * wide[1]; co, si = np.cos(by), np.sin(by); z = z + at[1]; x = x + at[0]; out.append(np.stack([x * co + z * si, np.full(len(x), y), z * co - x * si], 1))
    m = len(out[0]); q = np.arange(m); w = (q + 1) % m; I = [np.concatenate([np.stack([a + q, a + w, a + m + w], 1), np.stack([a + q, a + m + w, a + m + q], 1)]) for a in range(0, m * (len(rows) - 1), m)]; return np.concatenate(out), np.concatenate(I)
def joined(*ps): n = np.cumsum([0] + [len(p[0]) for p in ps]); return np.concatenate([p[0] for p in ps]), np.concatenate([p[1] + k for p, k in zip(ps, n)])
def block(r, y0, y1, inner, b=.018): return [(r, y0), (r, y1 - b), (r - b, y1), (inner, y1)]   # a step, its top reaching in to the next one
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
def spot(d, r, s): return np.exp(-(np.maximum(d - r, 0) / s) ** 2)
def fire(t, k): return tone(k, 'ember')

# ---------------------------------------------------------------- the Pantheon
def brazier():
    K = site([('Turret', 'Root', (0, 1.80, 0)), ('Muzzle', 'Turret', (0, 2.34, 0))]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal(), metal('brass')
    def base(P):
        a, b, _ = wedge(P, 4); d = np.minimum(slab(P, .50, 0, .11, .02), slab(P, .43, .10, .21, .018)); d = np.minimum(d, slab(P, .36, .20, .29, .016)); d = np.minimum(d, torus(P, .285, .335, .050, .9)); return np.minimum(d, drum(P, .300, .28, .31))
    def basep(t):   # a red band with a pale key round the middle step
        P = t['P']; y = P[:, 1]; k = value(t); c = tone(k, 'parian'); u, w, f = face(P); side = t['N'][:, 1] < .5; d, n = courses(u, y, .105, .255, 0.); c = joint(shade(c, .09 * (n - .5)), d, side * (y < .10))
        fz = side * (w > .425) * band(y, .113, .203); c = coat(t, c, k - .03, fz, 'redpaint'); m = meander(u / .1228 + .5, (y - .124) / .068) < .125; c = mix(c, tone(k + .06, 'parian'), m * fz * band(y, .120, .196, .002)); c = grown(t, c, k, y, .30)
        g = near(y - .335, .050) * (np.hypot(P[:, 0], P[:, 2]) < .345); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('base', base, (-.52, -.01, -.52), (.52, .40, .52), 1100, Wt(Root=1), basep, h=.0095, flat=True, low=joined(turned(block(.50, 0, .11, .41)), turned(block(.43, .10, .21, .34)), turned(block(.36, .20, .29, .24)), turned([(.285 + .0555 * np.cos(q), .335 + .05 * np.sin(q)) for q in np.linspace(-1.5, 2.4, 9)], 36)))
    R = lambda y: prof(y, [(.34, .262), (.70, .258), (1.10, .242), (1.52, .212)]); NF = 16
    def flute(P): return np.abs(np.sin(angle(P) * NF / 2))
    def shaft(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = r - R(y) + .026 * np.sqrt(np.clip(1 - (1 - flute(P)) ** 2, 0, 1)) * sst(.36, .42, y) * sst(1.52, 1.46, y); d = smax(d * .8, np.maximum(.33 - y, y - 1.56), .01)
        return np.minimum(d, np.min([torus(P, R(A([q]))[0] - .004, q, .020, 1.3) for q in (1.495,)], 0))
    def shaftp(t): P = t['P']; y = P[:, 1]; k = value(t) - .02 - .15 * (1 - sst(0, .55, flute(P))) * sst(.38, .44, y); c = tone(k, 'parian'); d = np.min([np.abs(y - q) for q in (.66, .96, 1.24)], 0); c = joint(c, d, s=.005); g = near(y - 1.495, .030); c = grown(t, c, k, y - .28, .34, .8); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('shaft', shaft, (-.30, .32, -.30), (.30, 1.58, .30), 1500, Wt(Root=1), shaftp, h=(.0075, .018, .0075))
    # red cloth hung from the capital in swags, long between them, and a gold garland round the middle
    def hang(P): a = angle(P); v = np.abs(((a / (2 * pi) * 4 + .5) % 1) - .5) * 2; return a, v, 1.50 - prof(v, [(0, .20), (.55, .27), (.74, .62), (.90, .74), (1, .76)])   # v: 0 at the middle of a swag, 1 where it hangs
    def cloth(P): a, v, lo = hang(P); r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; s = (1.50 - y); f = .016 * np.sin(v * 21) * sst(.62, .74, v) + .012 * np.sin((s / (.14 + .2 * v)) * 9) * sst(.60, .50, v); q = R(y) + .030 + .035 * s * sst(.5, .8, v) + f; return smax(np.abs(r - q) * .7 - .015, np.maximum(lo - y, y - 1.53) * .8, .012)
    def clothp(t):
        P = t['P']; a, v, lo = hang(P); y = P[:, 1]; s = 1.50 - y; fold = np.sin(v * 21) * sst(.62, .74, v) + .8 * np.sin((s / (.14 + .2 * v)) * 9) * sst(.60, .50, v); k = value(t) + .07 * fold - .05 * sst(.1, .7, s) + .02; c = tone(k, 'banner'); e = y - lo
        g = np.maximum((e < .034) * 1., band(e, .050, .062)); return dark(mix(c, tone(k + .08, 'ochre'), g), g)
    add('cloth', cloth, (-.36, .70, -.36), (.36, 1.56, .36), 1150, Wt(Root=1), clothp, h=.009)
    def capital(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = smax((r - prof(y, [(1.52, .215), (1.56, .250), (1.62, .335), (1.665, .375), (1.68, .368)])) * .75, np.maximum(1.52 - y, y - 1.685), .006); d = np.minimum(d, slab(P, .405, 1.675, 1.775, .012)); X = np.stack([np.abs(P[:, 0]), y, np.abs(P[:, 2])], 1)
        return np.minimum(d, np.minimum(ell(X, (.345, 1.80, .345), (.075, .085, .075)), ell(X, (.345, 1.88, .345), (.030, .055, .030))))
    def capp(t):   # pale tongues on red under the slab, and a red line round its top
        P = t['P']; y = P[:, 1]; k = value(t); c = tone(k, 'parian'); u, w, f = face(P); r = np.hypot(P[:, 0], P[:, 2]); a, b, _ = wedge(P, 20); ech = band(y, 1.565, 1.668) * (w < .392) * (t['N'][:, 1] < .5); c = coat(t, c, k + .03, ech, 'redpaint'); q = np.where(y < 1.615, np.hypot(a, (y - 1.615) * .8), np.abs(a)); eg = ech * sst(.033, .029, q)
        c = mix(c, tone(k + .10, 'parian'), eg); top = (t['N'][:, 1] > .7) * (y > 1.765) * (y < 1.79); c = coat(t, c, k, top * band(w, .335, .362, .002), 'redpaint'); c = shade(c, .22 * top * sst(.24, .17, r)); g = np.maximum((w > .392) * np.maximum(band(y, 1.672, 1.692), band(y, 1.757, 1.78)), (y > 1.782) * (r > .38)); return np.where((g > .5)[:, None], gold(t), dark(c, g * 1.))
    add('capital', capital, (-.45, 1.50, -.45), (.45, 1.96, .45), 1400, Wt(Root=1), capp, h=.009, flat=True, low=joined(turned([(.215, 1.52), (.250, 1.56), (.295, 1.59), (.335, 1.62), (.360, 1.645), (.375, 1.665), (.368, 1.68)], 36), turned([(.33, 1.675), (.389, 1.675), (.405, 1.691), (.405, 1.759), (.389, 1.775), (.08, 1.775)], corner=.016),
        *[turned([(.070, 1.77), (.075, 1.80), (.070, 1.83), (.059, 1.852), (.038, 1.873), (.030, 1.882), (.027, 1.902), (.018, 1.924), (.001, 1.935)], 9, (x, z)) for x in (-.345, .345) for z in (-.345, .345)]))
    # the fire bowl: bronze, with a lion on the side it throws from and rams' horns round the rim
    def bowl(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = smax((r - prof(y, [(1.77, .17), (1.81, .10), (1.87, .085), (1.92, .14), (1.99, .29), (2.08, .375), (2.14, .385)])) * .7, np.maximum(1.77 - y, y - 2.145), .008); d = smax(d, -ell(P, (0, 2.20, 0), (.345, .17, .345)), .008); d = np.minimum(d, torus(P, .375, 2.14, .030)); d = np.minimum(d, torus(P, .095, 1.875, .030)); return d
    def bowlp(t): P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t); c = bronze(t); a, b, _ = wedge(P, 16); g = np.maximum((y > 2.108) * 1., near(y - 1.875, .034)); lf = (np.hypot(a / .038, (y - 2.015) / .060) < 1) * (y < 2.09) * (r > .2); g = np.maximum(g, lf * 1.); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); inn = (r < .34) * (y > 2.02); c = mix(c, tone(.10 + .35 * noise(P, 20), 'ember'), .8 * inn); return glow(c, inn * .45)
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
    def coals(P): return np.minimum(ell(P, (0, 2.045, 0), (.34, .05, .34)), np.min([rbox(P, (r * np.sin(a), 2.07 + .10 * (1 - (r / .3) ** 2) * (i % 3) / 2, r * np.cos(a)), (s, s * .7, s * .8), .030, turn3(a * 3, .3 * np.sin(i), .4 * np.cos(i * 2))) for i, (r, a, s) in enumerate(co)], 0))
    def coalp(t): h = np.clip(.95 * (1 - t['ao']) + .60 * noise(t['P'], 16) - .12 - .5 * t['cv'], 0, 1); return glow(mix(tone(.16 + .10 * noise(t['P'], 40), 'black'), tone(h * 1.1 - .12, 'ember'), sst(.22, .46, h)), .75 * sst(.25, .60, h))
    add('coals', coals, (-.36, 2.0, -.36), (.36, 2.27, .36), 520, Wt(Turret=1), coalp, h=.0095, res=.9); return K

MC = A([0, 2.09, 0]); MR = .36
def mirror():
    K = site([('Turret', 'Root', (0, 1.55, 0)), ('Mirror', 'Turret', MC), ('Muzzle', 'Mirror', MC + [0, 0, .12])]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal(), metal('brass')
    def base(P): return np.min([drum(P, .50, 0, .08, .018), drum(P, .445, .07, .15, .016), drum(P, .39, .14, .22, .014)], 0)
    def basep(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t); c = tone(k, 'parian'); side = t['N'][:, 1] < .5; i = np.clip(np.floor(y / .0733), 0, 2); d, n = courses(angle(P) / (2 * pi) * 14 + .5 * i, y * 0 + .5, 1., 1., 0.); c = joint(shade(c, .09 * (n - .5)), d * r * 2 * pi / 14, side * (y < .205)); c = grown(t, c, k, y, .24)
        g = (r > .38) * band(y, .192, .225) * (r < .40); return np.where((g > .5)[:, None], gold(t), dark(c, g * 1.))
    add('base', base, (-.52, -.01, -.52), (.52, .24, .52), 1000, Wt(Root=1), basep, h=.0095, flat=True, low=joined(turned(block(.50, 0, .08, .43), 48), turned(block(.445, .07, .15, .375), 48), turned(block(.39, .14, .22, .18), 48)))
    def core(P): r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = drum(P, .215, .20, 1.16, .01); a, b, _ = wedge(P, 4); door = np.maximum(box2(a, y - .56, .075, .30), .17 - b); arch = np.maximum(np.hypot(a, y - .86) - .075, .17 - b); return smax(d, -np.minimum(door, arch), .008)
    def corep(t):   # red plaster over a dark foot, a gilt frame round each door and the fire inside
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .04; c = tone(k, 'redpaint'); a, b, _ = wedge(P, 4); o = np.minimum(box2(a, y - .56, .075, .30), np.hypot(a, y - .86) - .075); inn = (r < .205) * (o < .005); ft = sst(.392, .386, y) * (1 - inn); c = dark(mix(c, tone(k - .12, 'redpaint'), ft), ft); c = mix(c, tone(k + .06, 'ochre'), (1 - inn) * near(y - .408, .007, .002))
        fr = np.clip(band(o, .004, .030) * (r > .2) + band(y, 1.08, 1.12) + band(y, .24, .27), 0, 1); c = np.where((fr > .5)[:, None], gold(t), dark(c, fr)); w = np.clip(1.10 - (y - .26) / .75, 0, 1); return glow(mix(c, tone(.10 + .55 * w, 'ember'), inn * 1.), inn * .7 * w)
    add('core', core, (-.24, .20, -.24), (.24, 1.18, .24), 1200, Wt(Root=1), corep, h=.0095, flat=True)
    def cols(P):
        a, b, _ = wedge(P, 8, .5); q = np.stack([a, P[:, 1], b - .325], 1); r, y = np.hypot(q[:, 0], q[:, 2]), P[:, 1]; an = np.arctan2(q[:, 0], q[:, 2]); d = smax((r - prof(y, [(.26, .052), (.6, .051), (1.02, .042)]) + .005 * np.abs(np.sin(an * 5))) * .9, np.maximum(.2 - y, y - 1.10), .004); d = np.minimum(d, np.hypot(r - .050, (y - .245)) - .020); d = np.minimum(d, smax((r - prof(y, [(1.02, .044), (1.06, .058), (1.11, .080)])) * .8, np.maximum(1.02 - y, y - 1.115), .004)); return np.minimum(d, rbox(q, (0, 1.135, 0), (.078, .026, .078), .006))
    def colp(t): y = t['P'][:, 1]; k = value(t) + .03 - .06 * sst(.30, .95, y); c = tone(k, 'parian'); c = joint(c, np.abs(y - .62), s=.004); g = np.maximum(band(y, 1.03, 1.108), band(y, .222, .268)); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('columns', cols, (-.43, .20, -.43), (.43, 1.17, .43), 2700, Wt(Root=1), colp, h=(.0075, .0095, .0075), flat=True, low=joined(*[turned(w, n, (0, .325), by=(i + .5) * pi / 4, corner=.008) for i in range(8) for w, n in (([(.062, .222), (.070, .245), (.062, .262), (.0525, .270), (.051, .60), (.042, 1.02), (.058, 1.06), (.080, 1.11)], 10), ([(.05, 1.109), (.072, 1.109), (.078, 1.115), (.078, 1.161)], 0))]))
    def roof(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = drum(P, .405, 1.15, 1.30, .01); d = np.minimum(d, drum(P, .450, 1.29, 1.345, .012)); a, b, _ = wedge(P, 20); cone = smax((r - prof(y, [(1.33, .43), (1.42, .30), (1.50, .20), (1.56, .165)]) - .012 * np.abs(np.cos(angle(P) * 10)) ** 6) * .62, np.maximum(1.33 - y, y - 1.56), .01); d = np.minimum(d, cone)
        a, b, _ = wedge(P, 8); return np.minimum(d, ell(np.stack([a, y, b], 1), (0, 1.375, .425), (.042, .070, .026)))
    def roofp(t):   # a pale key on red, and clay tiles laid in rings, every one its own colour
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t); c = tone(k, 'parian'); fz = band(y, 1.172, 1.283) * (r > .39) * (r < .42); c = coat(t, c, k, fz, 'redpaint'); u = angle(P) / (2 * pi); m = meander(u * 18, (y - 1.190) / .075) < .125; c = mix(c, tone(k + .08, 'parian'), m * fz * band(y, 1.184, 1.271, .002))
        a, b, _ = wedge(P, 8); ant = (np.hypot(a / .046, (y - 1.375) / .074) < 1) * (r > .395) * (y > 1.35); g = np.maximum(band(y, 1.318, 1.35) * (r > .44), ant); tl = (y > 1.338) * (r < .432) * (1 - ant); rw = np.floor((.43 - r) / .068); f = (.43 - r) / .068 - rw; cov = np.abs(np.cos(angle(P) * 10)) ** 6; i = np.floor(u * 20 + .5 * (cov < .4)) + 31 * (cov < .4); n = np.abs(np.sin(i * 12.9 + rw * 78.2) * 437.5) % 1
        kt = k - .04 + .13 * (n - .5) + .10 * (cov - .4) + .05 * sst(.35, .05, f) - .16 * sst(.80, 1., f) - .10 * sst(.25, .0, np.abs(cov - .30)); c = mix(c, tone(np.minimum(kt, .74), 'tile'), tl * 1.); return np.where((g > .5)[:, None], gold(t), dark(c, g * 1.))
    add('roof', roof, (-.47, 1.13, -.47), (.47, 1.58, .47), 1700, Wt(Root=1), roofp, h=.009, low=joined(turned([(.25, 1.15), (.395, 1.15), (.405, 1.16), (.405, 1.30)], 40), turned([(.39, 1.29), (.438, 1.29), (.450, 1.302), (.450, 1.333), (.438, 1.345), (.40, 1.345)], 40), turned([(.43, 1.335), (.375, 1.373), (.30, 1.42), (.20, 1.50), (.165, 1.56)], 40),
        *[turned([(np.cos(q), 1.375 + .070 * np.sin(q)) for q in np.linspace(-.6, 1.55, 6)], 8, (0, .425), (.042, .026), i * pi / 4) for i in range(8)]))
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
        r, u, s, L, q = rays(t['P']); a = np.arctan2(q[:, 0], q[:, 1]); k = value(t); fr = (t['N'][:, 2] > .0) * (r < MR - .025); c = gold(t); sil = tone(.50 + .9 * (r - .2) + .10 * np.sin(a * 2 + 1) * sst(.05, .3, r), 'steel'); c = mix(c, sil, fr * 1.); eng = np.maximum(near(r - .125, .004), near(r - .30, .005)); w = np.abs(((a / (2 * pi) * 24) % 1) - .5) * 2; ry = (r > .13) * (r < .29) * (w < .62 * (.29 - r) / .16 + .05); c = mix(c, gold(t), np.maximum(eng, ry) * fr); c = shade(c, .30 * fr * near(w - (.62 * (.29 - r) / .16 + .05), .05, .04) * (r > .13) * (r < .29)); c = mix(c, tone(1.05 - r * 4.5, 'ember'), fr * sst(.19, .05, r) * .85)
        bk = (q[:, 2] < -.02) * (r < .33) * (r > .16); c = np.where((bk > .5)[:, None], bronze(t), c); ray = bk * (np.abs((a / (2 * pi) * 16) % 1 - .5) * 2 < (.325 - r) / .15); c = dark(mix(c, gold(t), ray), ray); return glow(c, fr * np.clip(.75 - 2.2 * r + .45 * ry, 0, 1))
    add('disc', disc, MC - [.55, .55, .14], MC + [.55, .55, .12], 2900, Wt(Mirror=1), discp, h=(.0065, .0065, .006), res=1.25, stuff=dict(steel='polish')); return K

# ---------------------------------------------------------------- the Balance
def pylon(K, w0, w1, y0, y1, flare, look, tris=900):
    "a battered sandstone block with rolled corners, a flaring cornice and painted walls"
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); Wd = lambda y: w0 + (w1 - w0) * np.clip((y - y0) / (y1 - y0), 0, 1); yc = y1 + .17; E = w1 + flare + .020
    def steps(P): return np.minimum(slab(P, w0 + .12, 0, .10, .016), slab(P, w0 + .055, .09, y0 + .01, .014))
    def stepp(t): P = t['P']; y = P[:, 1]; u, w, f = face(P); k = value(t); c = tone(k, 'limestone'); d, n = courses(u, y - .002, .096, .24); c = joint(shade(c, .10 * (n - .5)), d, t['N'][:, 1] < .6); return drifted(t, c, k, y, .26)
    add('steps', steps, (-w0 - .14, -.01, -w0 - .14), (w0 + .14, y0 + .03, w0 + .14), 900, Wt(Root=1), stepp, h=.010, flat=True, low=joined(turned(block(w0 + .12, 0, .10, w0 + .035)), turned(block(w0 + .055, .09, y0 + .01, w0 - .03))))
    def wall(P):
        u, w, f = face(P); y = P[:, 1]; W_ = Wd(y); d = smax(w - W_, np.maximum(y0 - y, y - y1 - .02), .012); X = np.abs(P); d = np.minimum(d, np.maximum(np.hypot(X[:, 0] - W_, X[:, 2] - W_) - .032, np.maximum(y0 - y, y - y1))); q = (y - y1) / .17; fl = smax((w - w1 - .010 - flare * np.clip(q, 0, 1) ** 2.2) * .8, np.maximum(y1 - y, y - yc), .008); d = np.minimum(d, fl); d = np.minimum(d, slab(P, E, yc - .01, yc + .05, .012))
        pn = np.maximum(np.abs(u) - W_ + .060, np.maximum(y0 + .05 - y, y - y1 + .05)); d = np.where(pn < 0, d + .010 * sst(0, -.012, pn), d); return np.minimum(d, np.maximum(np.hypot(w - w1 - .006, y - y1) - .026, 0 * y - 1))
    def wallp(t):
        P = t['P']; u, w, f = face(P); y = P[:, 1]; W_ = Wd(y); k = value(t); c = tone(k, 'limestone'); pn = (np.abs(u) < W_ - .066) * (y > y0 + .055) * (y < y1 - .055) * 1.; c = look(t, c, k, u / np.maximum(W_ - .066, .01), (y - y0 - .055) / (y1 - y0 - .11), u, y, f, pn)
        q = (y - y1) / .17; lv = (q > .16) * (q < .95) * (w > w1) * (y < yc - .008); x = u / (w1 + flare * np.clip(q, 0, 1) ** 2.2) * 4.5 + 50.5; i = np.floor(x) % 3; e = np.abs(x % 1 - .5); leaf = lv * sst(.44, .40, np.where(q > .70, np.hypot(e, (q - .70) * 1.55), e)); col = np.where((i == 0)[:, None], tone(k + .03, 'redpaint'), np.where((i == 1)[:, None], tone(k + .03, 'bluepaint'), tone(k + .03, 'greenpaint')))   # tall leaves, red, blue and green
        c = mix(c, tone(k + .04, 'ochre'), lv * 1.); c = dark(mix(c, col, leaf), leaf); top = (t['N'][:, 1] > .7) * (y > yc); ln = top * band(w, E - .085, E - .050, .002); c = coat(t, c, k - .04, ln, 'bluepaint'); c = mix(c, tone(k, 'ochre'), top * near(w - E + .100, .006, .002))
        g = np.maximum(near(y - y1, .028) * (w > w1 - .01), (y > yc - .012) * (w > E - .014)) * 1.; c = np.where((g > .5)[:, None], gold(t), dark(c, g)); return drifted(t, c, k, y - y0 + .10, .26)
    R_ = w1 + flare + .05; R_ = max(R_, w0 + .05); add('wall', wall, (-R_, y0 - .02, -R_), (R_, yc + .07, R_), tris, Wt(Root=1), wallp, h=.0095, res=1.15); return yc + .05
def niches(t, c, k, a, b, on, h):
    "the foot of a wall painted like the front of a palace: blue doorways with round heads between pale piers"
    ft = on * sst(h, h - .005, b); x = (a + 1) * 2.5; e = np.abs(x % 1 - .5); d = ft * sst(.34, .31, np.where(b > h * .62, np.hypot(e, (b / h - .62) * .95), e)) * (b > h * .08); ln = ft * sst(.40, .37, np.where(b > h * .62, np.hypot(e, (b / h - .62) * .95), e)) * (b > h * .04); c = mix(c, tone(k + .06, 'limestone'), ft); c = mix(c, tone(k + .06, 'ochre'), ln); return dark(mix(c, tone(k - .02, 'bluepaint'), d), d)
def winged(t, c, k, on, u, v):
    "the winged sun: red feathers over blue and green ones. u and v are measured from its middle"
    x = np.abs(u); s = (x - .075) / .165; tp = .058 - .020 * s ** 2; h = .112 * np.sqrt(np.clip(1 - (np.maximum(s - .45, 0) / .55) ** 2, 0, 1)); q = (tp - v) / np.maximum(h, .004); wg = on * (s > -.1) * (s < 1) * sst(-.03, .03, q) * sst(1.03, .97, q); n = s * 7 + .5 * q; i = np.floor(n) % 2; fe = np.where((i == 0)[:, None], tone(k + .02, 'bluepaint'), tone(k + .05, 'greenpaint')); fe = mix(fe, tone(k + .04, 'redpaint'), sst(.36, .33, q))
    ln = np.maximum(near(q - .345, .035, .02), sst(.40, .46, np.abs(n % 1 - .5)) * (q > .36)); c = dark(mix(c, mix(fe, tone(k + .10, 'ochre'), ln), wg), wg); r = np.hypot(u, v); c = dark(mix(c, tone(k + .10, 'ochre'), on * sst(.090, .086, r)), on * sst(.090, .086, r)); c = mix(c, tone(k + .10 - .8 * r, 'redpaint'), on * sst(.070, .066, r)); return c

def cobra():
    Y = 1.30; n1, n2, hd = A([0, Y + .17, -.12]), A([0, Y + .42, -.11]), A([0, Y + .70, .03]); K = site([('Turret', 'Root', (0, Y, 0)), ('Neck1', 'Turret', n1), ('Neck2', 'Neck1', n2), ('Head', 'Neck2', hd), ('Jaw', 'Head', hd + [0, -.005, .05]), ('Muzzle', 'Head', hd + [0, .015, .27])]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal()
    def look(t, c, k, a, b, u, y, f, pn):   # two rows of large signs under a winged sun, and a palace front at the foot
        c = niches(t, c, k, a, b, pn, .170); y0, y1 = .245 + .205 * .78, .245 + .745 * .78; mid = pn * (b > .205) * (b < .745); cw = .176; c = written(t, c, k, mid * (np.abs(u) < 1.5 * cw), u + 1.5 * cw, y - y0, cw, (y1 - y0) / 2, .160, f * 2, 'bluepaint')
        c = winged(t, c, k, pn, u, y - Y + .375)
        g = pn * np.maximum(near(b - .187, .014, .003), near(b - .762, .012, .003)); return dark(mix(c, tone(k + .08, 'ochre'), g), g)
    pylon(K, .39, .285, .19, 1.08, .085, look, 1500)
    sp = [(.24 * np.cos(a) * s, Y + .055 + h, .24 * np.sin(a) * s) for a, s, h in ((2.6, 1.02, 0), (3.5, 1.02, 0), (4.4, 1., .005), (5.3, 1., .01), (6.2, .98, .015), (7.1, .96, .025), (8.0, .92, .04), (8.9, .86, .06), (9.8, .76, .085), (10.5, .60, .10))]; coil = curve(sp + [(0, Y + .17, -.155), (0, Y + .26, -.175)], 54)
    def coilf(P): T, O, D = along(P, coil); return np.linalg.norm(O, axis=1) - prof(T, [(0, .012), (.18, .050), (.5, .070), (1, .088)])
    def scale(P, t_, a, n, m): v = t_ * n; u = a * m + .5 * (np.floor(v) % 2); return np.hypot((u % 1 - .5) * 2, v % 1)
    def coilp(t):
        T, O, D = along(t['P'], coil); k = value(t) - .04; o = nrm(O); a = np.arctan2(o[:, 1], np.einsum('ij,ij->i', o, np.cross(D, A([0, 1., 0])))); s = scale(t['P'], T, a / (2 * pi), 44, 7); c = tone(k + .03 - .18 * sst(.75, 1.1, s), 'gilt'); b = (np.floor(T * 11) % 2) * (T > .1) * (a > -.5); return dark(mix(c, tone(k - .14 * sst(.75, 1.1, s), 'blue'), b), b, .3)
    add('coil', coilf, (-.34, Y - .02, -.34), (.34, Y + .30, .34), 1150, Wt(Turret=lambda P: sst(Y + .28, Y + .12, P[:, 1]) + .01, Neck1=lambda P: sst(Y + .12, Y + .28, P[:, 1])), coilp, h=.0085, stuff=dict(blue='glaze'))
    nk = curve([(0, Y + .15, -.15), (0, Y + .26, -.175), (0, Y + .42, -.145), (0, Y + .58, -.070), (0, Y + .69, .0), (0, Y + .715, .045)], 30)
    def nl(P): T, O, D = along(P, nk); n = np.cross(D, A([1., 0, 0])); return T, O[:, 0], -np.einsum('ij,ij->i', O, n) * -1   # along, across, toward the back or the belly
    def hw(T): return prof(T, [(0, .088), (.18, .13), (.36, .245), (.52, .285), (.68, .24), (.84, .125), (1, .075)])
    def neck(P): T, x, n = nl(P); w = hw(T); q = np.abs(x) / w; th = prof(T, [(0, .088), (.25, .075), (.5, .058), (.8, .060), (1, .066)]); bend = .11 * w * np.clip(q, 0, 1.2) ** 2 * sst(.2, .45, T) * sst(.95, .7, T); ed = np.hypot(q, (n + bend * 1.6) / th); return smax((ed - 1) * np.minimum(w, th) * .8, np.maximum(-T, T - 1) * .1 - .004, .01)
    def neckp(t):   # the underside in gold plates, lapis and carnelian cells on the hood, an eye on its back
        T, x, n = nl(t['P']); w = hw(T); q = np.abs(x) / w; k = value(t) - .04; bl = t['N'][:, 2] > -.1; v = T * 15; pl = near(x, .052 + .02 * np.sin(T * 3), .004); c = tone(k + .02 - .20 * sst(.25, .0, v % 1), 'gold'); cell = bl * (1 - pl) * sst(.16, .20, T) * sst(.96, .92, T); i = np.floor(q * 4.2 + T * 8) % 3; cc = np.where((i == 0)[:, None], tone(k, 'blue'), np.where((i == 1)[:, None], tone(k + .03, 'teal'), tone(k + .02, 'red'))); c = mix(c, cc, cell); ln = cell * np.maximum(np.abs((q * 4.2 + T * 8) % 1 - .5) > .41, q > .90); ln = np.maximum(ln, cell * near(np.abs(x) - .060, .008)); c = np.where((ln > .5)[:, None], gold(t), dark(c, ln * 1.))
        s = scale(t['P'], T, x * 5.5, 16, 2.2); bk = tone(k + .02 - .16 * sst(.75, 1.1, s), 'blue'); e = np.hypot(np.abs(x) - .105, (T - .50) * .52); o = np.maximum(near(e - .058, .014), (e < .026) * 1.); bk = dark(mix(bk, gold(t), np.maximum(o, q > .90)), np.maximum(o, (q > .90) * 1.)); c = np.where(bl[:, None], c, bk); return glow(c, bl * cell * (i == 1) * .8 * (1 - ln))
    add('hood', neck, (-.31, Y + .12, -.28), (.31, Y + .74, .12), 1500, Wt(Neck1=lambda P: sst(.45, .15, nl(P)[0]) + .005, Neck2=lambda P: sst(.15, .45, nl(P)[0]) * sst(.98, .75, nl(P)[0]), Head=lambda P: sst(.75, .98, nl(P)[0])), neckp, h=.0075, res=1.25, stuff=dict(blue='glaze', teal='glaze', red='glaze'))
    def hx(P): q = P - hd; return np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
    def headf(P):
        X = hx(P); d = blend(.04, ell(X, (0, .030, .035), (.098, .064, .115)), ell(X, (0, .022, .150), (.066, .044, .105))); d = blend(.02, d, ell(X, (.070, .030, .030), (.040, .038, .060))); d = blend(.012, d, cap(X, (.044, .066, .150), (.082, .078, .060), .016, .020)); d = smax(d, -ell(X, (.071, .046, .118), (.018, .015, .026)), .006); d = np.minimum(d, ell(X, (.060, .046, .116), (.017, .015, .024))); d = smax(d, -(X[:, 1] + .006 - .05 * np.clip(X[:, 2] - .15, 0, 1)), .008)
        return np.minimum(d, cap(X, (.034, .004, .205), (.032, -.062, .212), .011, .002))
    def headp(t):
        X = hx(t['P']); k = value(t) - .05; c = gold(t); s = scale(t['P'], X[:, 2] * 1.0, X[:, 0], 26, 22); c = mix(c, tone(k - .12 * sst(.7, 1.1, s), 'blue'), (X[:, 1] > .075 - .25 * np.clip(X[:, 2] - .05, 0, 1)) * (X[:, 0] < .050)); e = np.hypot((X[:, 1] - .046) / .0155, (X[:, 2] - .116) / .0245); eye = (e < 1.0) * (X[:, 0] > .050); c = mix(c, tone(.15 + 0 * k, 'bluepaint'), sst(1.7, 1.4, e) * (X[:, 0] > .05)); c = mix(c, tone(.80 - .35 * e, 'orb'), eye * 1.); m = (X[:, 1] < .004) * (t['N'][:, 1] < -.3) * (X[:, 0] < .06); c = mix(c, tone(k + .1, 'red'), m * 1.); fang = (X[:, 1] < -.006) * (X[:, 2] > .185); c = mix(c, tone(k + .25, 'bone'), fang * 1.); return glow(c, eye * 1.)
    add('head', headf, hd - [.13, .09, .10], hd + [.13, .13, .28], 900, Wt(Head=1), headp, h=.0055, res=1.5, stuff=dict(blue='glaze', red='glaze'))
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
    K = site([('Turret', 'Root', (0, 1.38, 0)), ('Mirror', 'Turret', EC), ('Muzzle', 'Mirror', EC + [0, .03, .14]), ('WingL', 'Mirror', EC + [.28, -.12, -.02]), ('WingL2', 'WingL', EC + [.61, .10, -.04]), ('WingR', 'Mirror', EC + [-.28, -.12, -.02]), ('WingR2', 'WingR', EC + [-.61, .10, -.04])]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal()
    def look(t, c, k, a, b, u, y, f, pn):   # an ostrich feather, for truth, on blue between two columns of signs
        c = niches(t, c, k, a, b, pn, .145); x = np.abs(u); mid = pn * (b > .18); y0, hh = .255 + .18 * .83, .80 * .83 / 4; c = written(t, c, k, mid * (x > .115) * (x < .285 - .105 * b), x - .115, y - y0, .160 - .060 * b, hh, .125 - .040 * b, f * 2 + (u > 0) * 5, 'redpaint')
        cy = mid * sst(.110, .107, x); c = mix(c, tone(k - .05, 'bluepaint'), cy); q = (b - .215) / .74; sp = .034 * np.clip((q - .55) / .45, 0, 1) ** 2; w = .066 * np.clip(np.sin(np.clip(.06 + .80 * q, 0, 1) * pi), 0, 1) ** .55 * np.sqrt(np.clip(1 - (np.maximum(q - .84, 0) / .16) ** 2, 0, 1)); w = np.where(q < .12, .008 + (w - .008) * sst(.06, .12, q), w); z = u - sp; br = (q * 16 - np.abs(z) * 46) % 1; fe = cy * (q > 0) * (q < 1) * sst(.003, -.003, np.abs(z) - w * (1 - .07 * (br > .82)))
        c = dark(mix(c, tone(k + .16 - .13 * sst(.25, .5, np.abs(br - .5)), 'parian'), fe), fe); c = mix(c, tone(k + .05, 'ochre'), cy * (q > 0) * (q < .97) * near(z, .006, .002)); g = np.maximum(mid * near(x - .112, .007, .002), pn * near(b - .162, .012, .003)); return dark(mix(c, tone(k + .08, 'ochre'), g), g)
    pylon(K, .42, .262, .20, 1.14, .095, look, 1500)
    def stand(P):
        P = P + [0, .24, 0]; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; X = np.stack([np.abs(P[:, 0]), y, P[:, 2]], 1); d = smax((r - prof(y, [(1.59, .20), (1.63, .185), (1.66, .09), (1.72, .070), (1.80, .085)])) * .75, np.maximum(1.59 - y, y - 1.80), .008); hn = curve([(.03, 1.735, 0), (.20, 1.72, 0), (.365, 1.84, 0), (.425, 2.06, 0), (.385, 2.27, 0), (.335, 2.38, 0)], 20); T, O, D = along(X, hn); return np.minimum(d, np.linalg.norm(O, axis=1) - prof(T, [(0, .060), (.35, .052), (.75, .034), (1, .006)]))
    add('horns', stand, (-.49, 1.34, -.22), (.49, 2.17, .22), 1000, Wt(Turret=lambda P: sst(1.54, 1.44, P[:, 1]) + 1e-3, Mirror=lambda P: sst(1.44, 1.54, P[:, 1])), lambda t: (lambda y, r, k: np.where(((y < 1.70) & (r < .25))[:, None], mix(gold(t), tone(k, 'bluepaint'), band(y, 1.60, 1.635)), np.where((band(y, 1.78, 1.83) + (y > 2.30) + band(y, 2.02, 2.05) > .5)[:, None], gold(t), tone(k + .04, 'bone'))))(t['P'][:, 1] + .24, np.hypot(t['P'][:, 0], t['P'][:, 2]), value(t) + .06), h=.0085, stuff=dict(bone='plaster'))
    def sun(P):
        q = P - EC; r = np.hypot(q[:, 0], q[:, 1]); d = smax(r - ER, np.abs(q[:, 2]) - .028 - .050 * np.sqrt(np.clip(1 - (r / ER) ** 2, 0, 1)), .010); d = np.minimum(d, np.hypot(r - ER, q[:, 2]) - .030); w, i, kh = horus(q[:, 0], q[:, 1]); fr = q[:, 2] > 0; d = np.where(fr, d - .014 * sst(.006, -.006, kh) - .010 * sst(.066, .050, i), d); return d * .9
    def sunp(t):
        q = t['P'] - EC; r = np.hypot(q[:, 0], q[:, 1]); k = value(t); fr = t['N'][:, 2] > .0; w, i, kh = horus(q[:, 0], q[:, 1]); rm = r > ER - .030; c = tone(k - .02, 'blue'); a = np.arctan2(q[:, 0], q[:, 1]); st = (np.abs(((a / (2 * pi) * 32) % 1) - .5) < .22) * (r > .255); c = mix(c, tone(k + .05, 'gold'), st * 1.); c = mix(c, gold(t), near(r - .250, .007)); wh = (w > .004) * (r < .25); c = mix(c, tone(k + .22, 'white'), wh * 1.); ii = sst(.062, .057, i); c = mix(c, tone(1.05 - 7 * i, 'orb'), ii); c = mix(c, A([.03, .03, .12]), sst(.024, .020, i)); c = dark(mix(c, gold(t), sst(.003, -.003, kh)), sst(.003, -.003, kh), .5)
        rb = np.abs(((a / (2 * pi) * 24) % 1) - .5) * 2; bk = mix(tone(k, 'red'), tone(k + .05, 'gold'), (rb < .30) * (r > .10) + near(r - .10, .012)); c = np.where(fr[:, None], c, bk); c = np.where(rm[:, None], gold(t), dark(c, sst(ER - .04, ER - .03, r))); g = fr * (ii * 1. + .55 * wh + .28 * (r < .25)); return glow(c, np.clip(g, 0, 1) * ~rm)
    add('sun', sun, EC - [.38, .38, .10], EC + [.38, .38, .12], 1500, Wt(Mirror=1), sunp, h=(.0062, .0062, .0062), res=1.7, stuff=dict(blue='glaze', red='glaze', white='glaze', gold='polish'))
    def wp(t, a, v, s, i):   # long blue feathers, green ones over them and short red ones at the top, each with a rounded end and a pale quill
        k = value(t) + .05; e = .045 * s ** 2; long = sst(.345 - e, .355 - e, v); short = sst(.175 - e, .165 - e, v); c = tone(k - .05 * (v - .6), 'greenpaint'); c = mix(c, tone(k + .10 * sst(.5, 1., v), 'bluepaint'), long); c = mix(c, tone(k, 'redpaint'), short); c = mix(c, tone(k + .08, 'ochre'), np.maximum(near(v - .350 + e, .014, .005), np.maximum(near(v - .170 + e, .014, .005), near(v - .01, .012, .004)))); c = mix(c, tone(k - .02, 'bluepaint'), sst(.0, -.02, v)); c = shade(c, .42 * sst(.78, .97, s) * (v > .03) + .16 * sst(.0, .12, v - .36 + e) * sst(.20, .0, v - .36 + e)); return mix(c, tone(k + .22, 'bluepaint'), .6 * long * sst(.10, .05, s))
    K.idn.add('Hips'); K.ids['Hips'] = K.ids['Mirror']; wingpair(K, EC + A([.27, -.05, -.02]), .66, .42, 8, wp, 800, up=.08, lift=.42)
    for q in K.parts[-2:]: q['stuff'] = dict(bluepaint='feather', redpaint='feather', greenpaint='feather')
    return K

# ---------------------------------------------------------------- what is left when one falls, the same heap for all three
def heap(seed, stones, spread=.62):
    "tumbled blocks: where each lies, how big, and how it is turned"
    rg = np.random.default_rng(seed); out = []
    for i in range(stones): a = i * 2.4 + rg.uniform(-.4, .4); r = spread * np.sqrt((i + .5) / stones); s = rg.uniform(.055, .125); out.append((A([r * np.sin(a), s * .55 + .16 * max(0, .35 - r), r * np.cos(a)]), A([s * rg.uniform(1., 1.6), s * .8, s * rg.uniform(.8, 1.2)]), turn3(rg.uniform(0, 6), rg.uniform(-.5, .5), rg.uniform(-.5, .5))))
    return out
def blocks(P, H_): return np.min([rbox(P, c, h, .012, R) for c, h, R in H_], 0) + .010 * (noise(P, 16) - .5)
def lying(P, a, b, off=0.): L = Limb(a, b, (0, 1, 0)); t, r, th = L(P); return t, r, th + off, L
def marble_ruin():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); H_ = heap(3, 22); w = Wt(Root=1); dr = [((-.34, .17, -.16), (.10, .19, -.30), .175), ((.20, .16, .10), (.44, .16, .34), .165), ((-.28, .15, .34), (-.44, .13, .12), .160)]
    def drums(P):
        d = drum(P, .30, 0, .15, .02); r = np.hypot(P[:, 0], P[:, 2]); d = np.minimum(d, smax(r - .235 + .020 * np.sqrt(np.clip(1 - (1 - np.abs(np.sin(angle(P) * 8))) ** 2, 0, 1)), np.maximum(-P[:, 1], P[:, 1] - .30 - .20 * noise(P * [1, 0, 1], 4) - .25 * P[:, 0]), .01))
        for a, b, R in dr: t, r, th, L = lying(P, a, b); d = np.minimum(d, smax(r - R + .018 * np.sqrt(np.clip(1 - (1 - np.abs(np.sin(th * 8))) ** 2, 0, 1)), np.maximum(-t, t - 1) * L.L - .03 * noise(P, 9), .01))
        return d
    def drp(t): k = value(t) - .06; P = t['P']; c = tone(k, 'parian'); r = np.hypot(P[:, 0], P[:, 2]); g = band(P[:, 1], .10, .15) * (r < .31) * (r > .24); c = np.where((g > .5)[:, None], gold(t), c); return grown(t, c, k, P[:, 1], .45)
    add('drums', drums, (-.66, -.01, -.56), (.66, .62, .60), 1500, w, drp, h=.0095, flat=True)
    add('blocks', lambda P: blocks(P, H_), (-.85, -.01, -.85), (.85, .40, .85), 1100, w, lambda t: grown(t, tone(value(t) - .04, 'parian'), value(t) - .06, t['P'][:, 1], .36), h=.0105)
    def rag(P): th = np.arctan2(P[:, 0] - .02, P[:, 2] - .30); r = np.hypot((P[:, 0] - .02) / 1.25, P[:, 2] - .30); y = .030 + .17 * np.exp(-(np.hypot(P[:, 0] - .12, P[:, 2] - .18) / .16) ** 2) + .020 * np.sin(th * 5 + r * 22); return smax(np.abs(P[:, 1] - y) * .7 - .013, r - .27 - .05 * np.sin(th * 3 + 1), .01)
    add('rag', rag, (-.42, -.01, -.06), (.46, .30, .66), 480, w, lambda t: (lambda k, e: dark(mix(tone(k, 'banner'), tone(k + .05, 'ochre'), e), e))(value(t) + .02, band(np.hypot((t['P'][:, 0] - .02) / 1.25, t['P'][:, 2] - .30) - .05 * np.sin(np.arctan2(t['P'][:, 0] - .02, t['P'][:, 2] - .30) * 3 + 1), .225, .250)), h=.009)
    q = A([-.05, .17, .02]); Q = turn3(.5, -1.0, .2); add('ring', lambda P: (lambda X: np.hypot(np.hypot(X[:, 0], X[:, 1]) - .20, X[:, 2]) - .026 + .0 * X[:, 0])((P - A([-.42, .13, -.42])) @ Q), (-.68, -.02, -.68), (-.16, .36, -.16), 260, w, gold, h=.0085); return K
def sand_ruin():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); H_ = heap(11, 24); w = Wt(Root=1)
    def stump(P): u, d_, f = face(P); y = P[:, 1]; d = np.minimum(slab(P, .44, 0, .10, .016), smax(d_ - .36 + .10 * y, np.maximum(-y, y - .22 - .34 * noise(P * [1, 0, 1] + 2, 3.2) - .16 * P[:, 2]), .012)); X = np.abs(P); return np.minimum(d, np.maximum(np.hypot(X[:, 0] - .345, X[:, 2] - .345) - .032, y - .30 - .4 * P[:, 0] * np.sign(P[:, 2])))
    def stp(t): P = t['P']; u, d_, f = face(P); y = P[:, 1]; k = value(t) - .05; c = tone(k, 'limestone'); on = (np.abs(u) < .29) * (d_ > .29) * (y > .12) * 1.; c = niches(t, c, k, u / .29, (y - .12) / .78, on, .150); g = on * band(y, .240, .262); c = mix(c, tone(k + .06, 'ochre'), g); c = written(t, c, k, on * (y > .27) * (np.abs(u) < .264), u + .264, y - .275, .176, .21, .160, 1, 'bluepaint'); return drifted(t, c, k, y, .3)
    add('stump', stump, (-.47, -.01, -.47), (.47, .66, .47), 800, w, stp, h=.0100, flat=True, res=1.1); cor = [(A([.42, .14, .36]), A([.24, .07, .09]), turn3(.6, .15, .32)), (A([-.48, .12, .22]), A([.20, .07, .09]), turn3(-1.1, -.2, .25))]
    def corn(P): return np.min([(lambda q: rbox(q + np.stack([0 * q[:, 0], 0 * q[:, 0], -.7 * (q[:, 1] + .07) ** 2 * 6], 1), (0, 0, 0), h, .01))((P - c) @ R) for c, h, R in cor], 0)
    def corp(t):
        k = value(t) - .06; c0 = tone(k, 'limestone')
        for c, h, R in cor: q = (t['P'] - c) @ R; i = (np.abs(q) < h + .06).all(1); s = np.floor(q[:, 0] / .055 + 50) % 3; col = np.where((s == 0)[:, None], tone(k, 'bluepaint'), np.where((s == 1)[:, None], tone(k + .02, 'greenpaint'), tone(k, 'redpaint'))); m = i * (np.abs(q[:, 1]) < .050) * (np.abs(q[:, 0]) < h[0] - .012) * (t['N'] @ R[:, 2] > .3); c0 = mix(c0, col, m * 1.); e = i * (q[:, 1] > .048); c0 = np.where((e > .5)[:, None], gold(t), c0)
        return c0
    add('cornice', corn, (-.80, -.02, -.10), (.80, .40, .72), 420, w, corp, h=.0085, res=1.2)
    add('blocks', lambda P: blocks(P, H_), (-.85, -.01, -.85), (.85, .40, .85), 1100, w, lambda t: drifted(t, tone(value(t) - .05, 'limestone'), value(t) - .05, t['P'][:, 1], .25), h=.0105); D_ = A([-.18, .22, .52]); R_ = turn3(-.3, -.85, .15)
    def shard(P): q = (P - D_) @ R_; r = np.hypot(q[:, 0], q[:, 1]); return smax(smax(r - .24, np.abs(q[:, 2]) - .022 - .010 * sst(.20, .22, r), .006), q[:, 0] * .5 + q[:, 1] * .8 - .05 - .02 * np.sin(q[:, 0] * 60), .004)
    add('shard', shard, D_ - .30, D_ + .30, 260, w, lambda t: (lambda r: np.where((r > .20)[:, None], gold(t), tone(value(t) + .1, 'bluepaint')))(np.hypot(*((t['P'] - D_) @ R_)[:, :2].T)), h=.0085); return K

ALL = dict(brazier='Tower', mirror='Tower', cobra='Tower', eye='Tower', marble_ruin='Ruin', sand_ruin='Ruin')
if __name__ == '__main__':
    n, T = sys.argv[1], int(os.environ.get('T', 1536 if 'ruin' in sys.argv[1] else 3072)); finish(ALL[n], globals()[n], sys.argv[2], T, T * 2 // 3, moves='tower_moves:' + n.upper())
