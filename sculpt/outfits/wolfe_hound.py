"""Wolfe as a hound of God. At Jürgensburg in Livonia an old man called Thiess told his judges that he was a werewolf, and that it was honest work: on three nights of the year the werewolves go down into
hell, in the wolf skins they put on, with whips of iron, and win back the grain and the cattle that the sorcerers have carried off there. If they do not, the harvest fails. The devil has no friends among
them, he said: they are God's hounds. He was over eighty when they tried him in 1691, so in this war he was young.
So: a white wolf skin worn as a hood, its paws crossed under a horseshoe brooch, such as the Livs wore, a coat of indigo wool, legs wrapped in linen with cords, a woven belt with red figures, a coil of iron
chain with a handle, and a sheaf of the grain."""
from outfit import *
import wolfe as man, werewolf as beast
from wolfe import tufts, hairs
RAMPS.update({'white pelt': ['1e2850', '4a5a8c', '7e90b8', 'b0bdd6', 'd8dfea', 'f3f5f9', 'ffffff'], 'indigo wool': ['05071c', '0d1238', '182258', '25387e', '4060a6', '7f9cd0', 'dde8f8'], 'wrap linen': ['4a4458', '8a8094', 'bcb0b0', 'e0d6c8', 'f4ecdc', 'fffaee', 'ffffff'], 'band red': ['2c0410', '640a1a', 'a81422', 'dc2a2c', 'f4564c', 'ff988a', 'ffdcd4'], 'flax hair': ['3a2c30', '6c5650', 'a08a74', 'ccb894', 'e8d8b4', 'f8f0d8', 'ffffff'], 'grey cloth': ['141626', '2a2e42', '484e64', '6c748a', '969eb0', 'c4cad4', 'f4f6f8']})
MATERIAL.update({'white pelt': 'fur', 'indigo wool': 'wool', 'wrap linen': 'linen', 'band red': 'wool', 'flax hair': 'hair', 'grey cloth': 'wool'})

def band(K, t, u, v, half):
    "a woven belt: red figures on white. u: metres along it, v: metres from its middle, half: half its width"
    k = K.value(t) + .06 + .05 * np.sin(u * 900) * np.sin(v * 900); w = half * 2.1; n = np.floor(u / w); a, b = np.abs((u / w - n - .5) * w), np.abs(v); e = half / 10; m = a + b; line = lambda x, c: sst(e * 1.3, e * .8, np.abs(x - c))
    one = np.maximum.reduce([line(m, half * .78), line(m, half * .42), (m < e * 1.5) * 1.]); two = np.maximum.reduce([line(np.abs(a - b), 0) * (m < half * 1.35), line(m, half * 1.36) * (b < half * .72), sst(e, .5 * e, np.minimum(a, b)) * (np.maximum(a, b) < half * .35)]); r = np.where(n % 2 == 0, one, two) * (b < half * .76); r = np.maximum(r, sst(half * .82, half * .86, b)); return mix(tone(k, 'wrap linen'), tone(k, 'band red'), r)
def belted(K, name, C, w, wide, tris, tails=None, **kw):
    "such a belt along a curve, tied in front"
    out = lambda P: nrm(P * [1, .25, 1] - [0, .25 * C[:, 1].mean(), 0]) if kw.get('out') is None else kw['out'](P); ln = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
    K.add(name, lambda P: strip(P, C, out, wide, .0095)[0], *around(C, wide + .025), tris, w, lambda t: (lambda d, T, s: band(K, t, T * ln, s, wide))(*strip(t['P'], C, out, wide, .0095)), h=.0054, res=1.25)
def hanging(K, name, pts, out, w, wide, tris=300):
    "a loose end of it, with a fringe"
    c = curve(A(pts, float), 16); ln = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); out = nrm(A(out, float))
    def at(P): T, O, D = along(P, c); x = np.einsum('ij,ij->i', O, nrm(np.cross(D, out))); return T, x, np.sqrt(np.maximum((O * O).sum(1) - x * x, 0))
    def f(P): T, x, o = at(P); return smax(np.abs(x) - wide * (1 + .12 * T), o - .0070, .004)
    K.add(name, f, *around(c, wide + .03), tris, w, lambda t: (lambda T, x, o: mix(band(K, t, T * ln, x, wide), tone(K.value(t) + .10 + .16 * np.sin(x * 800), 'band red'), (T > .84) * 1.))(*at(t['P'])), h=.0052, res=1.2)
def sheaf(K, name, c, up, R, half, w, wE, n, ear, tris, cords=(0.,), seed=2, spread=.75):
    "a sheaf: c its middle, where it is tied, up the way its ears point, R how thick it is there, half how far it goes to either side"
    c = A(c, float); y_ = nrm(A(up, float)); x_ = nrm(np.cross(y_, A([.1, .2, 1.]))); M = np.stack([x_, y_, np.cross(x_, y_)], 1); rg = np.random.default_rng(seed)
    def q_(P): q = (P - c) @ M; return q[:, 1], np.hypot(q[:, 0], q[:, 2]), np.arctan2(q[:, 0], q[:, 2])
    RR = lambda y: R * prof(y / half, [(-1.1, 1.75), (-.5, 1.28), (0, 1.), (.5, 1.28), (1.05, 1.80)])
    def body(P): y, r, a = q_(P); d = (r - RR(y)) * .72 - .05 * R * np.sin(a * 17 + 8 * y / half); cut = np.maximum(y - half * (.92 + .10 * np.sin(a * 5 + 1)), -half * (.95 + .10 * np.sin(a * 6) + .06 * np.sin(a * 13)) - y); d = smax(d, cut, .010); return np.min([d] + [np.hypot(r - RR(y) - .004, y - o * half) - .0125 for o in cords], 0)
    def paint(t): y, r, a = q_(t['P']); rope = np.min([np.abs(y - o * half) for o in cords], 0); return mix(straw(K, t, a * R * 1.2, y, -.02), tone(K.value(t) + .05 + .14 * np.sin(a * 30 + y * 500), 'band red'), sst(.0135, .0115, rope) * (r > RR(y) + .002))
    pts = np.stack([c + M @ A([sx * R * 1.9, s * half * 1.12, sz * R * 1.9]) for s in (-1, 1) for sx in (-1, 1) for sz in (-1, 1)]); K.add(name, body, pts.min(0), pts.max(0), tris, w, paint, h=.0062)
    E = []
    for i in range(n): a = i * 2.4 + rg.uniform(-.3, .3); e = np.sqrt((i + .6) / n); o = M @ A([np.sin(a), 0, np.cos(a)]); E.append((c + y_ * half * (.78 + .12 * (1 - e)) + o * R * 1.15 * e, y_ + o * spread * e, ear * rg.uniform(.9, 1.1), o * .18 * e + A([0, -.10, 0])))
    ears(K, name + 'ears', E, wE, each=92)
def chainwhip(K, name, c, n_, w, R=.085, loops=3, tris=1150):
    "a whip of iron links, coiled, with a wooden handle"
    n_ = nrm(A(n_, float)); u = nrm(np.cross(A([0, 1., 0]), n_)); v = np.cross(n_, u); th = np.linspace(.4, .4 + loops * 2 * pi, loops * 18); rg = 1 + .09 * np.sin(th * .7 + 1); P_ = A(c, float) + np.outer(np.cos(th) * R * rg, u) + np.outer(np.sin(th) * R * 1.18 * rg, v) + np.outer((th / (2 * pi) - loops / 2) * .016, n_)
    tail_ = [P_[-1] + u * -.02 + v * -.06 + n_ * .012, P_[-1] - v * .16 + n_ * .016, P_[-1] - v * .24 - u * .02 + n_ * .012]; C = curve(np.vstack([P_[::3], tail_]), loops * 22 + 10); ln = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); N = int(ln / .046); h0, h1 = P_[0] + v * .05 - u * .01 + n_ * .018, P_[0] - v * .145 + u * .05 + n_ * .020; steel = K.metal('steel')
    def links(P): T, O, D = along(P, C); ref = nrm(np.cross(D, n_ + .01)); a = np.arctan2((O * np.cross(D, ref)).sum(1), (O * ref).sum(1)); s = T * N; flat = np.cos(a + pi / 2 * np.floor(s)) ** 2; return np.sqrt((O * O).sum(1)) - .0088 - .0072 * flat * np.sin(np.clip(s - np.floor(s), 0, 1) * pi) ** .5
    def f(P): return np.minimum(links(P) * .8, np.minimum(cap(P, h0, h1, .0125, .0160), ell(P, h1, (.021, .021, .021))))
    K.add(name, f, *around(np.vstack([C, [h0, h1]]), .035), tris, w, lambda t: (lambda g: mix(steel(t) * .62, tone(K.value(t) + .06 + .10 * np.sin((t['P'] @ v) * 420), 'oak' if 'oak' in RAMPS else 'hide'), g))((np.minimum(cap(t['P'], h0, h1, .0125, .0160), ell(t['P'], h1, (.021, .021, .021))) < links(t['P'])) * 1.), h=.0046, res=1.1)

class Borrow:
    "stands in for a kit, to borrow pieces of another hero: it only writes down what would be added"
    def __init__(s, K): s.K, s.got = K, {}
    def __getattr__(s, n): return getattr(s.K, n)
    def Wt(s, **k): return k
    def add(s, name, f, lo, hi, tris, w, paint, **k): s.got[name] = dict(f=f, lo=A(lo, float), hi=A(hi, float), tris=tris, paint=paint, kw=k)

def build():
    K = dress('wolfe', ['clasp', 'crown', 'brim', 'hatcord', 'brush', 'feathers', 'scarf', 'scarfend', 'bag', 'belt', 'buckle', 'hanger', 'toggles']); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py
    under, gap = inner(K, 'mantle', 'under'), inner(K, 'mantle', 'gap'); drop(K, ['mantle']); MC = py(0, 1.60, -.012)
    dye(K, ['coat', 'sleeveR', 'torn'], loden='indigo wool', hide='band red', deer='band red'); dye(K, ['gaiter*'], hide='wrap linen', deer='wrap linen'); dye(K, ['straps*'], hide='band red', deer='band red'); dye(K, ['breech*'], deer='grey cloth', hide='grey cloth'); dye(K, ['jerkin'], deer='wrap linen', hide='band red'); dye(K, ['cuffR'], hide='white pelt', deer='white pelt'); dye(K, ['arm', 'hand*'], pelt='white pelt', grizzle='white pelt'); dye(K, ['hair', 'beard', 'brows', 'head'], grizzle='flax hair')
    # ------------------------------------------------------------ the wolf skin: a furry hood that comes down over the shoulders and the back
    def skull_(P): q = (P - HC) / hk; return blend(.03, ell(q, (0, .022, -.012), (.142, .158, .160)), ell(q, (0, -.080, .002), (.122, .110, .120))) * hk
    def cowl(P): return blend(.05, under(P) + .006, skull_(P), cap(P, py(0, 1.50, -.03), HC + A([0, -.06, -.02]), .100, .105))
    def face_(P): q = (P - HC) / hk; w = prof(q[:, 1], [(-.34, -.05), (-.25, .030), (-.185, .076), (-.11, .112), (-.02, .122), (.06, .112), (.115, .072), (.140, .0), (.16, -.06)]); return np.minimum(w - np.abs(q[:, 0]), q[:, 2] - prof(q[:, 1], [(-.30, -.05), (-.10, .0), (.05, .035), (.14, .060)])) * hk
    def reach(P): q = P - MC; a = np.arctan2(q[:, 0] / .42, q[:, 2] / .34); b = np.exp(-((np.abs(a) - pi) / .62) ** 2); e = np.sqrt((q[:, 0] / .43) ** 2 + (np.minimum(q[:, 1], 0) / (.300 + .190 * b)) ** 2 + (q[:, 2] / (.34 + .10 * b)) ** 2); return e + .20 * sst(.13, .27, P[:, 0]), a
    ROW = .115
    def lock(P): a = np.arctan2(P[:, 0], P[:, 2] + .03); return (a / (2 * pi) + .5) % 1, (HC[1] + .30 - P[:, 1] + 1.1 * np.hypot(P[:, 0], P[:, 2] + .03)) / ROW
    def rim(P): e, a = reach(P); lo_ = sst(HC[1] - .24, HC[1] - .30, P[:, 1]); return np.minimum(np.where(P[:, 1] > MC[1] + .03, 9., (1. - e) * .30), np.where(lo_ > 0, -gap(P) * .9, 9.)), e, a
    def hood(P):
        c = cowl(P); m, e, a = rim(P); o = face_(P); near = (np.abs(c - .03) < .07) & (m > -.06); th = np.zeros(len(P)); th[near] = tufts(*lock(P[near]), 15)[0]; far = .020 * sst(.5, 1., e) * (P[:, 1] < MC[1] + .05)
        d = smax(c - .020 - far - .030 * th, .008 + .5 * far - c, .006); return smax(smax(d, -(m + .050 * (th - .35)) * .9, .006), (o - .016 * (th - .3)) * .9, .010)
    def furp(t, k0=0.): P = t['P']; u, v = lock(P); h, a, s, own = tufts(u, v, 15); inn = cowl(P) < .0125; c = man.pelt(value(t) + .05 + k0, a, s, own, col='white pelt', streak=hairs(u, v)); return np.where(inn[:, None], tone(value(t) - .08, 'hide'), c)
    hd = lambda P: sst(HC[1] - .20 * hk, HC[1] - .10 * hk, P[:, 1]); nk = lambda P: sst(1.50 + dy, 1.60 + dy, P[:, 1]) * (np.hypot(P[:, 0], P[:, 2]) < .2); shl = lambda x: lambda P: .55 * sst(.60, 1.05, reach(P)[0]) * sst(.16, .30, P[:, 0] * x) * (1 - hd(P)); low = lambda P: .7 * sst(1.34 + dy, 1.14 + dy, P[:, 1])
    wP = Wt(Head=hd, Neck=lambda P: nk(P) * (1 - hd(P)), Chest=lambda P: (1 - nk(P)) * (1 - hd(P)) * (1 - low(P)) + 1e-3, Spine=lambda P: (1 - hd(P)) * low(P), UpperArm_L=shl(1), UpperArm_R=shl(-1))
    add('wolfskin', hood, py(-.50, 1.00, -.52), A([.50, HC[1] + .26 * hk, .40]), 4300, wP, furp, h=.0066, res=1.15)
    clip(K, ['cord'], lambda P: np.maximum(.030 - hood(P), P[:, 1] - 1.36 - dy)); slim(K, ['cuffR'], lambda P: -.016 * noise(P * [1, .5, 1], 60) - .007 * noise(P, 160)); over(K, ['cuffR'], lambda t, c: pelt(K, t, 'white pelt'))
    clip(K, ['hair', 'beard'], lambda P: np.minimum(cowl(P) - .004, -face_(P) - .010 - 9 * (P[:, 1] < HC[1] - .22)))
    # ------------------------------------------------------------ its head, borrowed from the werewolf and hollow, over his own
    B = Borrow(K); beast.head(B); O = H(0, .075, .030); s_, zc = 1.30, .74; R_ = turnm(0, .10, 0); HW = beast.HW
    def to(P): q = (P - O) @ R_ / s_; return HW + q * np.stack([1 + 0 * q[:, 0], 1 + 0 * q[:, 0], np.where(q[:, 2] > 0, 1 / zc, 1.)], 1)
    def back(p): q = A(p, float) - HW; q = q * [1, 1, zc if q[2] > 0 else 1]; return O + R_ @ q * s_
    hollow = lambda P: -np.minimum(skull_(P) - .010, 9.)
    for n, tris, res in (('head', 3000, 1.5), ('fangs', 300, 1.), ('earL', 560, 1.1), ('earR', 560, 1.1), ('eyeL', 120, 1.), ('eyeR', 120, 1.)):
        g = B.got[n]; cs = A([back([x, y, z]) for x in (g['lo'][0], g['hi'][0]) for y in (g['lo'][1], g['hi'][1]) for z in (g['lo'][2], g['hi'][2])])
        def f(P, g=g, n=n): d = g['f'](to(P)) * s_ * .82; return smax(smax(d, hollow(P), .006), np.minimum(np.minimum(face_(P) * .9 - .012, .150 * hk - (P[:, 2] - HC[2])), O[1] - .030 - P[:, 1]), .008) if n == 'head' else d
        def paint(t, g=g): return g['paint']({**t, 'P': to(t['P']), 'N': t['N'] @ R_})
        add('skin' + n, f, cs.min(0) - .01, cs.max(0) + .01, tris, Wt(Head=1), paint if n[:3] != 'eye' else lambda t: tone(value(t) * .5 + .05, 'jet'), h=.0052, res=res)
    dye(K, ['skin*'], pelt='white pelt', grizzle='white pelt')
    # ------------------------------------------------------------ its paws, crossed on his chest, and the brooch
    hug = lambda P: np.minimum(np.minimum(hood(P), pick(K, ['coat'])[0]['f'](P)), pick(K, ['jerkin'])[0]['f'](P)); cl = []
    for s, x, o in (('L', 1, .030), ('R', -1, .050)):
        pc = girdle(hug, [(.95 * x, 1.50 + dy, .020), (.62 * x, 1.455 + dy, .030), (.25 * x, 1.385 + dy, o), (-.16 * x, 1.300 + dy, o), (-.38 * x, 1.215 + dy, .034)], n=30); fur(K, 'pelt_paw' + s, pc, [(0, .050), (.4, .036), (.75, .034), (.90, .046), (1, .030)], 'white pelt', Wt(Chest=lambda P: sst(1.20 + dy, 1.34 + dy, P[:, 1]) + .2, Spine=lambda P: sst(1.34 + dy, 1.20 + dy, P[:, 1])), 760, shag=1.5); e = nrm(pc[-1] - pc[-3]); n_ = nrm(pc[-1] * [1, 0, 1]); sd = np.cross(e, n_)
        for j in (-1.2, -.4, .4, 1.2): a = pc[-1] + sd * j * .017 + e * .020; cl.append((a, a + e * .034 - n_ * .012))
    add('pelt_claws', lambda P: np.min([cap(P, a, b, .0078, .0016) for a, b in cl], 0), *around([p for c in cl for p in c], .012), 200, Wt(Spine=1), lambda t: tone(value(t) + .05, 'claw'), h=.0036)
    bc = girdle(hug, [(.02, 1.335 + dy, .098), (.04, 1.335 + dy, .098)], n=2)[0]; gold = K.metal('gold'); oo = nrm(A([0, .12, 1.])); uu = np.cross(oo, A([1., 0, 0]))
    def brooch(P): q = P - bc; x, y, z = q[:, 0], q @ uu, q @ oo; a = np.arctan2(x, -y); r = np.hypot(x, y); d = np.hypot((r - .044) * .8, z) - .0078 - .0016 * np.cos(a * 22); d = np.where(np.abs(a) < .28, np.maximum(d, (.28 - np.abs(a)) * r), d); e = np.min([ell(P, bc + A([sx * .014, 0, 0]) - uu * .046 + oo * .003, (.0115, .0115, .0115)) for sx in (1, -1)], 0); return np.minimum(np.minimum(d, e), cap(P, bc + uu * .058 - A([.026, 0, 0]) + oo * .010, bc - uu * .066 + A([.030, 0, 0]) + oo * .010, .0048, .0026))
    add('brooch', brooch, bc - .085, bc + .085, 560, Wt(Chest=1), gold, h=.0040, res=1.3)
    # ------------------------------------------------------------ the belt, the whip and the sheaf
    hug = lambda P: np.minimum(pick(K, ['coat'])[0]['f'](P), pick(K, ['jerkin'])[0]['f'](P)); W_ = Wt(Hips=.65, Spine=.35); C = girdle(hug, [(a, 1.035 + dy) for a in np.linspace(-pi, pi, 25)], .010, n=80); belted(K, 'band', C, W_, .041, 900)
    kn = girdle(hug, [(-.34, 1.035 + dy, .030), (-.33, 1.035 + dy, .030)], n=2)[0]; o = nrm(kn * [1, 0, 1]); sd = np.cross(A([0, 1., 0]), o)
    add('bandknot', lambda P: smin(ell(P, kn, (.026, .036, .026)), cap(P, kn + sd * .02, kn - sd * .02, .022, .022), .01) + .002 * np.sin((P @ sd) * 300), kn - .05, kn + .05, 200, W_, lambda t: band(K, t, (t['P'] - kn) @ sd + .04, t['P'][:, 1] - kn[1], .041), h=.005)
    for i, (dx, l) in enumerate(((.022, .30), (-.030, .24))): hanging(K, 'bandend%d' % i, [kn + o * .012, kn + sd * dx + o * .030 - A([0, l * .35, 0]), kn + sd * dx * 1.6 + o * .050 - A([0, l * .7, 0]), kn + sd * dx * 2. + o * .055 - A([0, l, 0])], o, Wt(Hips=.45, Thigh_R=.55), .027)
    hp = girdle(hug, [(1.42, 1.0 + dy, .030), (1.43, 1.0 + dy, .030)], n=2)[0]; chainwhip(K, 'whip', hp - A([0, .105, .03]), A([1., .10, -.10]), Wt(Blade=1))
    bp = girdle(hug, [(-1.92, 1.0 + dy, .075), (-1.91, 1.0 + dy, .075)], n=2)[0]; sheaf(K, 'grain', bp - A([0, .10, 0]), A([-.22, -1., -.20]), .050, .205, Wt(Bag=1), Wt(Bag=1), 15, .215, 620, cords=(0., .13), spread=.55)
    # ------------------------------------------------------------ linen wound round his legs, with cords crossed over it
    for s, x in (('L', 1), ('R', -1)):
        at, L = leg(K, x, 'knee', 'ankle', .0)
        def cords(t, c, at=at): T, r, a = at(t['P']); u = a / (2 * pi); k = value(t); wr = T * 6.5 + u; ed = np.abs(wr - np.floor(wr) - .5); c = mix(c, c * [.66, .62, .70], .8 * sst(.43, .49, ed)); g = np.minimum(*[np.abs((T * 3.2 + sg * u * 2) % 1 - .5) for sg in (1, -1)]); return mix(c, tone(k + .04, 'band red'), sst(.060, .045, g) * (T > .12) * (T < .98))
        over(K, ['gaiter' + s], cords)
    return K
