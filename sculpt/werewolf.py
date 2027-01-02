"""The werewolf that Johann von Wolfe turns into: he has burst out of the same hunting clothes, and what is left of them still hangs on him.
python werewolf.py out.pkl [final]

It is a man first. The chest, the shoulders, the hands and the way the knees bend are a man's, and the eyes are still his; the head, the coat of hair, the tail and the long feet on which it walks with
raised heels are a wolf's. From the man (wolfe.py) come the green coat, split down the back and torn to strips below the belt, the leather shoulder cape, the red neckcloth, the belt, the horn on its red
cord, the deerskin breeches, torn off at the knee, and a strap and some leather of each gaiter. The hat, the gun, the sword and the shoes are gone. His grey beard is still on its chin.
It is modelled half bent, between standing and running on all fours, so that neither stretches it far. The trunk is therefore worked out straight and then laid along the curve of the spine (un, re)."""
from wolfe import *
from wolfe import S as MANS
HAND = 1.78   # how big the hands are
S = dict(hand=1., head=1.0, leg=1.05, wide=1.0, tris=.66, grip=dict(L=HAND * .98, R=HAND * .98), place=dict(hips=(0, 1.03, -.14), spine=(0, 1.20, -.11), chest=(0, 1.40, -.01), neck=(0, 1.62, .15), head=(0, 1.73, .29), shoulder=(.325, 1.55, .06), elbow=(.550, 1.25, -.03), wrist=(.625, .88, .15), thigh=(.135, .99, -.13), knee=(.215, .60, .11), ankle=(.215, .25, -.13)))
BALL = A([.222, .060, .040])   # where the toes begin
FS = 1.2   # how big the feet are
HS, HW = 1.40, A([0, 1.80, .37])   # how big the head is, and where its middle is

# ---------------------------------------------------------------- the spine, and the space in which the trunk is straight
SC = curve([(0, .20, -.215), (0, .60, -.205), (0, .85, -.180), (0, 1.00, -.155), (0, 1.16, -.120), (0, 1.32, -.065), (0, 1.46, .005), (0, 1.58, .085), (0, 1.69, .185), (0, 1.77, .300), (0, 1.80, .420)], 70)
_L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(SC, axis=0), axis=1))]; _s0 = np.interp(1.0, SC[:, 1], _L) - 1.0   # so that at the hips it reads the same as the height
def _grid():
    ys, zs = np.arange(.1, 2.3, .005), np.arange(-1.0, 1.1, .005); Y, Z = np.meshgrid(ys, zs, indexing='ij'); P = np.stack([0 * Y, Y, Z], -1).reshape(-1, 3); T, O, D = along(P, SC); i = T * (len(SC) - 1); return np.interp(i, np.arange(len(SC)), _L).reshape(Y.shape) - _s0, (O * np.stack([0 * D[:, 0], -D[:, 2], D[:, 1]], 1)).sum(1).reshape(Y.shape)
from scipy import ndimage as ni
_G = [ni.spline_filter(ni.gaussian_filter(g, 3.)) for g in _grid()]   # smoothed, or the corners of the curve show in the paint as a grid of lines
def un(P):
    "how far along the spine each place is, and how far in front of it"
    c = np.stack([(P[:, 1] - .1) / .005, (P[:, 2] + 1.0) / .005]); return [ni.map_coordinates(g, c, order=3, mode='nearest', prefilter=False) for g in _G]
def re(x, s, n):
    "the other way: a place beside, along and in front of the spine"
    c = A([np.interp(s + _s0, _L, SC[:, i]) for i in range(3)]); d = nrm(A([np.interp(s + .01 + _s0, _L, SC[:, i]) for i in range(3)]) - A([np.interp(s - .01 + _s0, _L, SC[:, i]) for i in range(3)])); return c + A([x, 0, 0]) + A([0, -d[2], d[1]]) * n
def down(s): a, b = re(0, s - .01, 0), re(0, s + .01, 0); return nrm(a - b)
#      along the spine, half as wide, deep in front, deep behind: the outside of the coat
TR = A([(.62, .335, .270, .300), (.80, .300, .245, .270), (.95, .245, .200, .225), (1.05, .208, .170, .185), (1.13, .194, .158, .168), (1.25, .218, .186, .190), (1.38, .266, .224, .212), (1.50, .304, .248, .234), (1.62, .300, .236, .232), (1.70, .236, .200, .196), (1.78, .186, .172, .166), (1.90, .150, .148, .148), (2.10, .120, .120, .130)])
def rad(P):
    "round the trunk: the angle (0 in front), how far out, how far out the coat is there, and how far along the spine"
    s, n = un(P); x = P[:, 0]; th = np.arctan2(x, n); w = prof(s, TR[:, [0, 1]]); f = prof(s, TR[:, [0, 2]]); b = prof(s, TR[:, [0, 3]]); c = np.cos(th); d = f + (b - f) * sst(.3, -.3, c); return th, np.hypot(x, n), ((np.abs(np.sin(th)) / w) ** 2.4 + (np.abs(c) / d) ** 2.4) ** (-1 / 2.4), s
def tri(a, n, o=0.): return np.abs(((a * n + o) % 1) - .5) * 4 - 1   # a zigzag from -1 to 1
JW = HW + A([0, -.036, .010]) * HS

def own(J, HC):
    o = [('Jaw', 'Head', JW), ('EarL', 'Head', HW + A([.058, .088, -.030]) * HS), ('EarR', 'Head', HW + A([-.058, .088, -.030]) * HS), ('Scarf', 'Chest', re(.10, 1.68, -.19)), ('TailL', 'Hips', re(.12, 1.04, -.13)), ('TailR', 'Hips', re(-.12, 1.04, -.13)), ('Horn', 'Hips', A([.245, 1.08, .02])),
         ('Tail1', 'Hips', TAIL[3]), ('Tail2', 'Tail1', TAIL[11]), ('Tail3', 'Tail2', TAIL[18])]
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); o += finger_bones(s, x, J['wrist'] * m, J['elbow'] * m, HAND) + [('Toe' + s, 'Foot.' + s, BALL * m)]
    return o
TAIL = curve([(0, 1.07, -.25), (0, 1.03, -.37), (0, .92, -.50), (0, .74, -.58), (0, .56, -.60), (0, .42, -.57)], 26)

def build():
    K = kit(S, own); J, Wt, lit = K.J, K.Wt, K.value; K.value = lambda t: lit(t) + .07 * sst(1.35, .25, t['P'][:, 1]); K.leather = leather(K)   # its dark legs and hands would be lost against the ground
    K.wT = Wt(Hips=lambda P: sst(1.17, 1.03, un(P)[0]), Spine=lambda P: (lambda s: sst(1.03, 1.17, s) * sst(1.42, 1.25, s) + 1e-4)(un(P)[0]), Chest=lambda P: (lambda s: sst(1.25, 1.42, s) * sst(1.84, 1.70, s))(un(P)[0]), Neck=lambda P: (lambda s: sst(1.70, 1.84, s) * sst(1.98, 1.88, s))(un(P)[0]), Head=lambda P: sst(1.88, 1.98, un(P)[0]))
    body(K); coat(K); mantle(K); mane(K); scarf(K); gear(K); head(K); tail(K)
    for s, x in (('L', 1), ('R', -1)): arm(K, s, x); leg(K, s, x)
    return K

# ---------------------------------------------------------------- the trunk
def body(K):
    "chest, belly and neck, covered in hair that lies toward the tail"
    def chestf(P): th, r, R, s = rad(P); x = np.abs(P[:, 0]); pec = .020 * np.exp(-((s - 1.50) / .075) ** 2) * np.exp(-((np.abs(th) - .50) / .42) ** 2) - .014 * np.exp(-((s - 1.405) / .018) ** 2) * sst(1.1, .8, np.abs(th)) - .016 * np.exp(-(x / .016) ** 2) * sst(1.30, 1.40, s) * (np.abs(th) < 1); return (r - R + .030 - pec) * .85, th, s
    hair = lambda th, s: tufts(th / (2 * pi) + .5, (1.95 - s) / .105, 22)
    def f(P): d, th, s = chestf(P); m = np.abs(d) < .04; d[m] -= .016 * hair(th[m], s[m])[0]; return smax(d, np.maximum(1.0 - s, s - 1.96), .02) * .9
    def paint(t): d, th, s = chestf(t['P']); h, a, sd, o = hair(th, s); k = value(t) + .02 + .10 * sst(1.0, .3, np.abs(th)); return pelt(k, a, sd, o, streak=.9 * hairs(th / (2 * pi) + .5, (1.95 - s) / .105, 105))
    value = K.value; K.add('body', f, (-.32, .96, -.40), (.32, 1.98, .55), 2300, K.wT, paint, h=.0066, res=.85); K.fur = f

RIPS = [(pi, 1.50, .046, .150, .0), (pi - .95, 1.33, .020, .085, .55), (pi + .80, 1.28, .018, .090, -.5), (1.42, 1.36, .020, .070, .8), (-1.50, 1.28, .020, .075, .7)]   # where the coat has split: round it, along it, half as wide, half as long, leaning
SLITS = [(pi, 1.045, .30), (pi - .78, .93, .10), (pi + .86, .95, .11), (1.48, .96, .12), (-1.42, .93, .10)]   # the skirts cut to strips: where, how far up, and how much each opens
def coat(K):
    add, Wt, value = K.add, K.Wt, K.value; fold = lambda th, s: .034 * sst(1.06, .66, s) * np.sin(th * 6 + 1.1 * np.sin(s * 9) + .5) + .012 * sst(1.05, .8, s) * np.sin(th * 13 + 2)
    gap = lambda s: prof(s, [(.8, .150), (1.00, .060), (1.13, .050), (1.30, .080), (1.45, .118), (1.60, .145), (1.75, .18)]); hem = lambda th: .700 + .175 * (.5 + .5 * np.cos(th)) + .030 * tri(th / (2 * pi), 11, .2) + .022 * tri(th / (2 * pi), 27, .6)
    def edges(P):
        "how deep inside the cloth each place is, from the nearest edge, in metres"
        th, r, R, s = rad(P); i = np.where(np.cos(th) > 0, np.abs(P[:, 0]) - gap(s) - .005 * tri(s, 11), 1.); fr = i.copy(); i = np.minimum(i, (s - hem(th)) * .9); i = np.minimum(i, 1.705 - s)
        for a, c, w, l, lean in RIPS: da = ((th - a + pi) % (2 * pi) - pi) * R; ds = s - c; da = da - lean * ds; i = np.minimum(i, ((da / (w * (1 + .30 * tri(s, 24, a)))) ** 2 + np.abs(ds / l) ** 1.5 - 1) * w * .62)
        for a, c, w in SLITS: da = np.abs((th - a + pi) % (2 * pi) - pi) * R; i = np.minimum(i, np.where(s < c + .02, da - np.maximum(c - s, 0) * w - .003, .1))
        return i, fr, th, r, R, s
    def f(P): i, fr, th, r, R, s = edges(P); d = np.abs((r - R - fold(th, s) - .006 * np.sin(s * 46 + 3 * np.cos(th * 2)) * sst(.18, .02, np.abs(s - 1.20))) * .85) - .0085 - .003 * np.exp(-((fr - .018) / .010) ** 2); return smax(d, -i * .8, .005)
    def paint(t):
        P = t['P']; i, fr, th, r, R, s = edges(P); k = value(t) - .03; inn = r < R + fold(th, s) - .003; c = tone(k, 'loden'); c = mix(c, c * [.62, .58, .60], .5 * sst(.85, .68, s + .05 * (noise(P, 20) - .5))); se = np.abs(np.abs(th) - 1.52) * R; c = mix(c, c * [.5, .5, .55], .7 * sst(.0036, .0016, se) * (s > 1.06))
        ed = sst(.030, .028, fr) * (fr < .9); c = dark(mix(c, tone(k + .02, 'deer'), ed), ed, .45)   # the edge of his jerkin, still laced to the coat
        for y in LACE: c = mix(c, A([.07, .03, .05]), sst(.0085, .0065, np.hypot(fr - .0150, s - y)) * (fr < .9))
        raw = sst(.012, .002, i) * (fr > .004); c = mix(c, tone(k + .20 + .2 * np.sin(th * 130), 'loden') * [1.1, 1.05, .9], .9 * raw); return np.where(inn[:, None], tone(k - .15, 'hide'), c)
    LACE = (1.19, 1.27, 1.35, 1.43); side = lambda x: lambda P: (lambda th, r, R, s: 1.6 * sst(1.02, .84, s) * sst(.25, -.35, np.cos(th)) * sst(-.03, .05, P[:, 0] * x))(*rad(P))
    w0 = lambda n: lambda P: un(P)[0]
    add('coat', f, (-.42, .60, -.62), (.42, 1.80, .42), 3300, Wt(Hips=lambda P: sst(1.17, 1.03, un(P)[0]), Spine=lambda P: (lambda s: sst(1.03, 1.17, s) * sst(1.42, 1.25, s) + 1e-4)(un(P)[0]), Chest=lambda P: sst(1.25, 1.42, un(P)[0]), TailL=side(1), TailR=side(-1)), paint, h=.0072, res=1.05)
    # ---- two turns of the lace still hold across the chest; the rest has snapped and hangs
    at = lambda x, s, o=.012: (lambda n: re(x, s, n[int(np.argmax(np.minimum(K.fur(np.stack([re(x, s, v) for v in n])), f(np.stack([re(x, s, v) for v in n]))) < o))]))(np.linspace(.36, .05, 130)); g_ = lambda s: float(gap(A([s]))[0]) + .016; LC = []
    for a, b in ((1.19, 1.27), (1.27, 1.19)): LC.append(curve([at(-g_(a), a), at(-g_(a) * .5, a * .75 + b * .25), at(0, (a + b) / 2, .014), at(g_(b) * .5, a * .25 + b * .75), at(g_(b), b)], 12))
    for x, a in ((1, 1.35), (-1, 1.35), (1, 1.43), (-1, 1.43)): p = at(x * g_(a), a); LC.append(curve([p, p + [-.018 * x, -.012, .016], p + [-.030 * x, -.060, .020], p + [-.020 * x, -.105 - .03 * (x > 0), .016]], 9))
    lo, hi = around(np.vstack(LC), .012); add('lace', lambda P: np.min([np.sqrt((along(P, c)[1] ** 2).sum(1)) for c in LC], 0) - .0062, lo, hi, 620, K.wT, lambda t: tone(value(t) + .06, 'deer'), h=.0046, res=1.1); K.coat, K.at = f, at
    # ---- what is left of both sleeves
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); U = Limb(K.J['shoulder'] * m, K.J['elbow'] * m); o_ = .2 if x > 0 else .7; PR = [(-.34, .104), (-.12, .151), (.06, .167), (.40, .178)]
        eg = lambda a, o_=o_: .12 + .11 * tri(a / (2 * pi), 7, o_) + .05 * tri(a / (2 * pi), 17, o_)
        def torn(P, U=U, eg=eg): t, r, a = U(P); R = prof(t, PR) + .009 * np.sin(a * 5 + 1); return smax(np.abs(r - R) * .85 - .0095, np.maximum(-.30 - t, t - eg(a)) * U.L * .8, .006)
        def tornp(t, U=U, eg=eg): u, r, a = U(t['P']); k = value(t) - .09; inn = r < prof(u, PR) + .009 * np.sin(a * 5 + 1) - .003; c = np.where(inn[:, None], tone(k - .14, 'hide'), tone(k, 'loden')); return mix(c, tone(k + .22 + .2 * np.sin(a * 90), 'loden') * [1.1, 1.05, .9], sst(.016, .004, (eg(a) - u) * U.L))
        lo, hi = around([U.at(-.25), U.at(.35)], .22); add('torn' + s, torn, lo, hi, 760, Wt(**{'UpperArm_' + s: lambda P, U=U: sst(-.40, .0, U(P)[0]) + 1e-3, 'Chest': lambda P, U=U: 1.4 * sst(.02, -.30, U(P)[0])}), tornp, h=.0068, res=1.)

def mantle(K):
    "the leather cape, split at the front and torn to points, lying on the shoulders"
    add, Wt, value = K.add, K.Wt, K.value; Sh = K.J['shoulder']; U = Limb(Sh, K.J['elbow'])
    def under(P): X = P.copy(); X[:, 0] = np.abs(X[:, 0]); th, r, R, s = rad(P); return smin((r - R) * .85, cap(X, Sh + [-.06, .01, 0], U.at(.10), .170, .197), .045), th, s
    def inside(P, th, s): a = th / (2 * pi); e = np.sqrt((P[:, 0] / .435) ** 2 + (np.maximum(1.72 - s, 0) / .335) ** 2); i = (1 - .10 - .11 * tri(a, 9, .15) - .05 * tri(a, 23, .4) - e) * .32; c = np.cos(th); fr = s - 1.632 + .16 * sst(.06, .20, np.abs(P[:, 0])) - .016 * tri(a, 15) + .5 * sst(.20, -.25, c); mid = np.abs(P[:, 0]) - .050 - .45 * np.maximum(1.745 - s, 0) - .006 * tri(s, 19) + .5 * (c < 0); return np.minimum(np.minimum(np.minimum(i, fr), np.minimum(mid, .410 - np.abs(P[:, 0]) + .020 * tri(s, 13))), 1.775 + .10 * sst(.16, .27, np.abs(P[:, 0])) - s), e
    def f(P): d, th, s = under(P); i, e = inside(P, th, s); return smax(np.abs(d - .008 - .009 * sst(1.77, 1.70, s) - .012 * sst(.55, .95, e) - .010 * np.sin(th * 7 + 1) * sst(.4, .9, e)) - .0078, -i * .85, .006)
    def paint(t): P = t['P']; d, th, s = under(P); i, e = inside(P, th, s); k = value(t) - .01; c = tone(k, 'hide'); c = mix(c, tone(k + .04, 'deer'), .8 * sst(.010, .002, i)); return np.where((d < .003 + .009 * sst(1.77, 1.70, s) + .012 * sst(.55, .95, e))[:, None], tone(k - .18, 'hide'), c)
    sh = lambda x: lambda P: .9 * sst(.20, .42, P[:, 0] * x)
    add('mantle', f, (-.53, 1.25, -.38), (.53, 1.90, .42), 1700, Wt(Chest=1, UpperArm_L=sh(1), UpperArm_R=sh(-1)), paint, h=.0078, res=1.05, soft=.004); K.mantle = f
    # ---- both brass discs of the clasp are still there, but the chain between them has snapped
    v = np.linspace(.42, .05, 200); D = [(lambda Q: Q[int(np.argmax(f(Q) < .002))])(np.stack([re(x * .118, 1.678, a) for a in v])) for x in (1, -1)]; nn = nrm(re(0, 1.678, 1.) - re(0, 1.678, 0))
    def clasp(P):
        d = np.full(len(P), 9.)
        for c, x, links in zip(D, (1, -1), (4, 2)):
            q = P - c; n = nrm(nn + [x * .35, 0, 0]); h = q @ n; r = np.linalg.norm(q - h[:, None] * n, axis=1); d = np.minimum(d, smax(r - .0250, np.abs(h - .003 + .25 * np.maximum(r - .004, 0)) - .0064, .004)); d = np.minimum(d, ell(P, c + n * .008, (.009, .009, .008)))
            for i in range(links): d = np.minimum(d, ring(P, c + n * .010 + down(1.66) * (.012 + .0165 * i) + [-x * .003 * i, 0, 0], ((0, .2, 1.), (1., .1, .2))[i % 2], .0112, .0040, 1.5))
        return d
    lo, hi = around(D + [D[0] + down(1.66) * .07], .045); add('clasp', clasp, lo, hi, 520, Wt(Chest=1), K.metal('gold'), h=.0042, res=1.1)

def mane(K):
    "long hair from the back of the head down between the shoulders, over the cape; paler and shorter on the throat"
    add, value = K.add, K.value; rg = np.random.default_rng(8); SP = []
    for s0, n, r0, ln, lo in ((1.93, 10, .120, .135, 1.1), (1.86, 13, .135, .150, .0), (1.79, 14, .165, .165, .0), (1.72, 11, .240, .150, 1.5), (1.66, 9, .262, .145, 2.0), (1.59, 5, .272, .135, 2.45)):
        for i in range(n):
            th = lo + (2 * pi - 2 * lo) * (i + .5 + rg.uniform(-.2, .2)) / n; b = .5 - .5 * np.cos(th); p = re(np.sin(th) * r0, s0, np.cos(th) * r0); o = nrm(p - re(0, s0, 0)); d = down(s0); SP.append((spike(p - o * .02, o * (.62 + .25 * rg.random()) + d * .8, ln * (.72 + .55 * b) * rg.uniform(.85, 1.15), d * .50 + A([rg.uniform(-.25, .25), 0, 0]), 8), .041 + .012 * b))
    lo, hi = around(np.vstack([c for c, _ in SP]), .045)
    def paint(t):
        P = t['P']; th, r, R, s = rad(P); b = .5 - .5 * np.cos(th); k = value(t) + .10 - .17 * b; u = th / (2 * pi) + .5; h = hairs(u, (2.0 - s) / .11, 95); own = noise(np.stack([np.sin(th) * 6, np.cos(th) * 6, s * 16], 1), 1.); return tone(k - .04 + 1.5 * h + .22 * (own - .5) + .16 * sst(-.02, .10, r - R + .02) * (.4 + .6 * own), 'pelt')
    add('mane', lambda P: spikes(P, SP, .30), lo, hi, 3000, K.wT, paint, h=.0066, res=.95)

def scarf(K):
    "the red neckcloth: it has slipped round, so that the knot is at the nape and its ends lie on the back"
    add, value, Wt = K.add, K.value, K.Wt; c0 = 1.745
    def ringf(P): th, r, R, s = rad(P); w = s - c0 - .035 * np.cos(th) - .012 * np.sin(th); f = .0070 * np.sin(w * 140 + 2.2 * np.sin(th * 2)) + .004 * np.sin(w * 250 + 3 * np.sin(th * 3 + 1)); return smax(np.abs(r - R * prof(w, [(-.06, 1.04), (0, 1.03), (.05, 1.02)]) - .016 - f) - .0170, np.abs(w) - .046, .018) * .75
    KN = re(.085, c0 - .05, -.262); d = down(1.5); EN = [curve([KN, KN + d * .08 + [.02, .035, -.035], KN + d * .18 + [.05, .025, -.045], KN + d * .30 + [.07, -.010, -.050]], 12), curve([KN, KN + d * .06 + [-.03, .035, -.030], KN + d * .15 + [-.055, .030, -.045], KN + d * .235 + [-.06, .0, -.050]], 12)]; nn = nrm(re(0, 1.5, -1.) - re(0, 1.5, 0))
    def ends(P):
        q = ell(P, KN, (.036, .032, .032)) + .003 * np.sin((P[:, 0] + P[:, 1]) * 150)
        for C in EN: T, O, D = along(P, C); h = O @ nn; w = .018 + .030 * T ** .8; s_ = np.sqrt(np.maximum((O * O).sum(1) - h * h, 0)); q = np.minimum(q, smax(smax(s_ - w, np.abs(h + .007 * np.cos(s_ * 110)) - .0080, .006), np.where(T > .985, np.sqrt((O * O).sum(1)) - .006, -1.), .004))
        return q
    clothp = lambda k0: lambda t: tone(value(t) + k0 + .03 * np.sin((t['P'][:, 0] * .6 + t['P'][:, 1]) * 90), 'blood')
    add('scarf', ringf, (-.29, 1.42, -.24), (.29, 1.92, .50), 900, Wt(Neck=.55, Chest=.45), clothp(-.01), h=.0062, res=1.1); lo, hi = around(np.vstack(EN), .055); far = lambda P: sst(.05, .15, (P - KN) @ d); add('scarfend', ends, lo, hi, 560, Wt(Chest=lambda P: .45 * (1.02 - far(P)), Neck=lambda P: .55 * (1.02 - far(P)), Scarf=far), clothp(.02), h=.0054, res=1.1)

def gear(K):
    "the belt, the horn and its cord"
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold'); BE = 1.115
    def bl(P): th, r, R, s = rad(P); return th, r - R, s - BE + .014 * np.cos(th + .5), R
    def strap_(P): th, r, y, R = bl(P); return smax(np.abs((r - .016) * .85) - .0105 - .003 * np.exp(-((np.abs(y) - .029) / .005) ** 2), np.abs(y) - .0360, .005)
    def strapp(t): th, r, y, R = bl(t['P']); k = value(t); c = tone(k - .03, 'hide'); c = mix(c, tone(k + .24, 'hide'), .7 * sst(.0028, .0015, np.abs(np.abs(y) - .0220)) * (np.sin(th * 120) > -.1)); u = (th / .30 + .5) % 1 - .5; return mix(c, gold(t), sst(.0095, .0080, np.hypot(u * .30 * R, y)) * (np.abs(th) > .5))
    w = Wt(Hips=.6, Spine=.4); add('belt', strap_, (-.26, BE - .12, -.40), (.26, BE + .12, .12), 620, w, strapp, h=.0060, res=1.05)
    bc = re(0, BE - .012, float(prof(A([BE]), TR[:, [0, 2]])[0]) + .034); up_ = -down(BE); z_ = nrm(re(0, BE, 1.) - re(0, BE, 0)); RB = np.stack([A([1., 0, 0]), up_, z_], 1); add('buckle', lambda P: buckle(P, bc, .042, .048, RB), bc - .08, bc + .08, 320, w, gold, h=.0044, res=1.2)
    HN = curve([A(p) for p in ((.215, 1.130, .120), (.300, 1.030, .140), (.352, .925, .080), (.372, .885, -.045), (.365, .935, -.180))], 30); f, pt = horn(HN, .070); lo, hi = around(HN, .095); add('horn', f, lo, hi, 760, Wt(Horn=1), pt(K), h=.0050, res=1.15)
    def onto(x, s, sg=1, o=.013):
        v = np.linspace(.42, .03, 200) * sg; Q = np.stack([re(x, s, a) for a in v]); d = np.minimum(K.fur(Q), K.coat(Q))
        if s > 1.45: d = np.minimum(d, K.mantle(Q))
        return Q[int(np.argmax(d < o))]
    ST = curve([HN[3] + [0, .01, 0]] + [onto(x, s) for x, s in ((.165, 1.215), (.085, 1.31), (.0, 1.41), (-.085, 1.51), (-.165, 1.61))] + [re(-.262, 1.700, .020)] + [onto(x, s, -1) for x, s in ((-.165, 1.60), (-.075, 1.48), (.02, 1.36), (.115, 1.235))] + [re(.222, 1.12, -.09), HN[18] + [0, .03, 0]], 90)
    def cord(P): T, O, D = along(P, ST); ref = nrm(np.cross(D, A([.31, .2, .93]))); a = np.arctan2((O * np.cross(D, ref)).sum(1), (O * ref).sum(1)); return np.sqrt((O * O).sum(1)) - .0135 * (.90 + .16 * np.abs(np.cos(1.5 * (a + T * 190.))))
    lo, hi = around(ST, .03); add('cord', cord, lo, hi, 900, tied(K, K.wT, ST), lambda t: tone(value(t) + .05 + .10 * np.clip(t['cv'], -1, 1), 'blood'), h=.0056)

def tail(K):
    R = [(0, .040), (.15, .058), (.45, .088), (.70, .080), (.90, .040), (1, .010)]; add, value = K.add, K.value; L = .95; rg = np.random.default_rng(3); SP = []
    for i in range(12): j = 9 + i; a = i * 2.4; d = nrm(TAIL[min(j + 2, 25)] - TAIL[j]); o = A([np.cos(a), .15, np.sin(a)]); o = nrm(o - d * (o @ d)); SP.append((spike(TAIL[j] + o * .050, d + o * .42, .135 * rg.uniform(.85, 1.1), -o * .15, 7), .032))
    def at(P): T, O, D = along(P, TAIL); return T, np.sqrt((O * O).sum(1)), np.arctan2(O[:, 0], O @ A([0, .5, -.85]))
    def f(P): T, r, a = at(P); d = (r - prof(T, R)) * .9; m = np.abs(d) < .05; d[m] -= .020 * tufts(a[m] / (2 * pi) + .5, T[m] * L / .13, 9)[0] * sst(0, .15, T[m]); return np.minimum(d, spikes(P, SP))
    def paint(t): T, r, a = at(t['P']); h, u, s, o = tufts(a / (2 * pi) + .5, T * L / .13, 9); return pelt(value(t) + .05 - .12 * sst(.78, .95, T) - .10 * (.5 + .5 * np.cos(a)), u, s, o, streak=hairs(a / (2 * pi) + .5, T * L / .13))
    lo, hi = around(TAIL, .17); T_ = lambda P: along(P, TAIL)[0]; add('tail', f, lo, hi, 1500, K.Wt(Hips=lambda P: sst(.14, .04, T_(P)), Tail1=lambda P: sst(.04, .14, T_(P)) * sst(.50, .36, T_(P)), Tail2=lambda P: sst(.36, .50, T_(P)) * sst(.78, .64, T_(P)), Tail3=lambda P: sst(.64, .78, T_(P)) + 1e-4), paint, h=.0080, res=.9)

# ---------------------------------------------------------------- the limbs
def arm(K, s, x):
    "a man's arm, but longer, as thick as another man's leg, and covered in hair"
    add, Wt, value = K.add, K.Wt, K.value; m = A([x, 1, 1]); Sh, El, Wr = [K.J[n] * m for n in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); ROW = .135; rg = np.random.default_rng(4 + x); ou = lambda L: nrm(A([x, 0, 0]) - L.y * (x * L.y[0])); SP = []
    def at(P): t, r, a = U(P); t2, r2, a2 = F(P); far = sst(-.16, .16, t2); return t, r, t2, r2, ((a * (1 - far) + a2 * far) / (2 * pi)) % 1, ((t * U.L) * (1 - far) + (U.L + t2 * F.L) * far) / ROW
    for i in range(13): a = i * .483 + rg.uniform(-.1, .1); o = U.x * np.sin(a) + U.z * np.cos(a); SP.append((spike(U.at(.20 + .09 * (i % 2)) + o * .094, o * .40 + U.y * .88, .135 + .04 * rg.random(), U.y * .25), .038))
    for i in range(6): SP.append((spike(F.at(.0 + .07 * i) + (ou(F) * (.3 * (i % 2 * 2 - 1)) - F.z) * .084, -F.z * .9 + F.y * .55 + ou(F) * .2 * (i % 2 * 2 - 1), .150 - .012 * i, F.y * .4), .038))
    for i in range(5): SP.append((spike(F.at(.40 + .12 * i) + (ou(F) * .5 - F.z * .7) * .080, ou(F) * .35 - F.z * .55 + F.y * .9, .115, F.y * .2), .032))
    def bare(P):
        t, r, t2, r2, u, v = at(P); a = smax((r - prof(t, [(-.34, .074), (-.10, .126), (.14, .146), (.45, .134), (.85, .100), (1.1, .090)])) * .9, np.maximum(-.34 - t, t - 1.12) * U.L, .03); b = smax((r2 - prof(t2, [(-.2, .082), (0, .100), (.22, .128), (.50, .109), (.80, .082), (1.05, .078)])) * .9, np.maximum(-.18 - t2, t2 - 1.06) * F.L, .02); return blend(.04, a, b)
    def f(P): d = bare(P); m = np.abs(d) < .045; t, r, t2, r2, u, v = at(P[m]); d[m] -= .022 * tufts(u, v, 11)[0]; return np.minimum(d, spikes(P, SP)) * .88
    def paint(t):
        P = t['P']; u_, r, t2, r2, u, v = at(P); h, a, sd, o = tufts(u, v, 11); st = hairs(u, v); back = .5 - .5 * np.cos(2 * pi * u); k = value(t) + .05 - .10 * back + .07 * noise(P, 9); far = sst(.006, .020, bare(P) - .022 * h); c = pelt(k, a, sd, o, streak=st); return mix(c, pelt(k + .06, .5 * np.sin(u * 90 + v * 7), .6 + .4 * sst(.02, .09, bare(P)), o, streak=st), far)
    lo, hi = around([U.at(-.25), El, F.at(.96)], .225); add('arm' + s, f, lo, hi, 2700, Wt(**{'UpperArm_' + s: lambda P: sst(.16, -.16, F(P)[0]) * sst(-.40, .0, U(P)[0]) + 1e-3, 'Forearm_' + s: lambda P: sst(-.16, .16, F(P)[0]) * sst(1.10, .92, F(P)[0]), 'Hand_' + s: lambda P: sst(.92, 1.10, F(P)[0]), 'Chest': lambda P: 1.4 * sst(.02, -.30, U(P)[0])}), paint, h=.0070, res=.95)
    paw(K, s, x, Wr, El, HAND, 1350)

def leg(K, s, x):
    "breeches torn off at the knee, a hairy shin, and a long foot that stands on its toes"
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold'); m = A([x, 1, 1]); Th, Kn, An = [K.J[n] * m for n in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th, Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s; B = BALL * m; o_ = .1 if x > 0 else .55
    PB = [(-.26, .05), (-.12, .118), (.10, .156), (.35, .158), (.65, .134), (.90, .118), (1.12, .122)]; eg = lambda a: 1.02 + .075 * tri(a / (2 * pi), 8, o_) + .04 * tri(a / (2 * pi), 19, o_)
    def br(P): t, r, a = T(P); fo = .012 * np.sin(a * 4 + 3 * t + .6 * x) * sst(0, .5, t) + .007 * np.sin(t * 20 + 2 * np.sin(a)) * sst(.5, .9, t); d = (r - prof(t, PB) - fo) * .8; return smax(smax(d, -(d + .020), .004) if False else np.maximum(d, -(d + .020) * sst(.60, .72, t) - .05 * sst(.72, .60, t)), np.maximum(-.28 - t, t - eg(a)) * T.L * .8, .006)
    def brp(t): u, r, a = T(t['P']); k = value(t); c = K.leather('deer', -.05, lambda P: ((((a - x * pi / 2 + pi) % (2 * pi)) - pi) * r, u * T.L))(t); c = mix(c, c * [.72, .62, .60], .55 * sst(.45, .7, noise(t['P'], 9))); inn = (r < prof(u, PB) - .012) * (u > .7); c = mix(c, tone(k + .18, 'deer'), .8 * sst(.014, .004, (eg(a) - u) * T.L)); return np.where(inn[:, None], tone(k - .22, 'hide'), c)
    lo, hi = around([T.at(-.24), T.at(1.1)], .185); add('breech' + s, br, lo, hi, 820, Wt(**{'Hips': lambda P: sst(.28, -.12, T(P)[0]), th_: lambda P: sst(-.12, .28, T(P)[0]) + .02, sh_: lambda P: .7 * sst(.80, 1.12, T(P)[0])}), brp, h=.0074, res=.95)
    # ---- the shin
    ROW = .105; rg = np.random.default_rng(9 + x); SP = []
    for i in range(8): b = (i % 2 * 2 - 1); SP.append((spike(Q.at(.10 + .095 * i) + (-Q.z + Q.x * .5 * b) * .058, -Q.z * .75 + Q.y * .8 + Q.x * .3 * b, .115 - .006 * i, Q.y * .3), .030))
    PS = [(-.22, .064), (0, .100), (.18, .112), (.50, .086), (.80, .064), (1.1, .060)]
    def bare(P): t, r, a = Q(P); return smax((r - prof(t, PS)) * .9, np.maximum(-.24 - t, t - 1.06) * Q.L, .02), t, a
    def shin(P): d, t, a = bare(P); m = np.abs(d) < .04; d[m] -= .016 * tufts(a[m] / (2 * pi) + .5, t[m] * Q.L / ROW, 9)[0]; return np.minimum(d, spikes(P, SP)) * .9
    def shinp(t): d, u, a = bare(t['P']); h, b, sd, o = tufts(a / (2 * pi) + .5, u * Q.L / ROW, 9); return pelt(value(t) + .06 - .08 * (.5 - .5 * np.cos(a)), b, sd, o, streak=hairs(a / (2 * pi) + .5, u * Q.L / ROW))
    lo, hi = around([Q.at(-.2), Q.at(1.05)], .15); add('shin' + s, shin, lo, hi, 1250, Wt(**{th_: lambda P: .8 * sst(.10, -.20, Q(P)[0]), sh_: lambda P: sst(-.25, .08, Q(P)[0]) * sst(1.10, .88, Q(P)[0]) + 1e-3, ft: lambda P: sst(.88, 1.10, Q(P)[0])}), shinp, h=.0070, res=.95)
    # ---- a strap of the gaiter with its buckle, and the leather that still hangs on it
    GT = .34; ge = lambda a: GT + .20 + .16 * np.cos(a * x - .9 * pi / 2) + .05 * tri(a / (2 * pi), 9, o_)
    def rag(P):
        t, r, a = Q(P); R = prof(t, PS) + .020; d = smax(np.abs(r - R - .003 * np.sin(a * 5 + t * 20)) * .9 - .0075, np.maximum(GT - .05 - t, t - ge(a)) * Q.L * .8, .005); y = (t - GT - .02 * np.cos(a)) * Q.L; d = np.minimum(d, smax(np.abs(r - R - .010) - .0090, np.abs(y) - .0180, .004)); b = Q.at(GT + .02, 0, float(prof(A([GT]), PS)[0]) + .046); return np.minimum(d, buckle(P, b, .023, .024, np.stack([Q.x, Q.y, Q.z], 1)))
    def ragp(t): P = t['P']; u, r, a = Q(P); k = value(t); R = prof(u, PS) + .020; c = K.leather('hide', .01)(t); c = mix(c, tone(k + .16, 'deer'), .8 * sst(.012, .003, (ge(a) - u) * Q.L)); y = (u - GT - .02 * np.cos(a)) * Q.L; c = mix(c, tone(k - .10, 'hide'), (r > R + .006) * (np.abs(y) < .019) * 1.); c = np.where((r < R - .004)[:, None], tone(k - .2, 'hide'), c); return mix(c, gold(t), (np.abs(a) < .50) * (r > R + .0195) * 1.)
    lo, hi = around([Q.at(.2), Q.at(.8)], .15); add('rag' + s, rag, lo, hi, 560, Wt(**{sh_: 1}), ragp, h=.0052, res=1.05)
    # ---- the foot: +f forward from the ankle over the ball to the toes
    f_ = nrm(A([.10 * x, 0, 1.])); sd_ = np.cross(A([0, 1., 0]), f_) * x; FX = (-.056, -.019, .019, .054); FLn = (.86, 1., .98, .84); loc = lambda P: (lambda q: np.stack([q @ sd_, P[:, 1], q @ f_], 1))(P - B * [1, 0, 1]) / FS; TO = []
    for gx, l in zip(FX, FLn): TO.append(A([(gx * .80, .068, -.018), (gx * 1.12, .078, .045 * l), (gx * 1.28, .044, .098 * l), (gx * 1.32, .034, .128 * l)]))
    an = (An - B * [1, 0, 1]) / FS; an = A([an @ sd_, An[1] / FS, an @ f_])
    def toes(q):
        d = np.full(len(q), 9.)
        for p in TO:
            g = np.full(len(q), 9.)
            for j in range(3): g = smin(g, cap(q, p[j], p[j + 1], (.032, .0285, .0255)[j], (.0285, .0255, .0230)[j]), .006)
            d = np.minimum(d, g)
        return d
    def furon(q): n = sst(.030, .055, q[:, 1]) * sst(.075, .020, q[:, 2]); h, a, sd, o = tufts(.5 + q[:, 0] / .36, (q[:, 2] + .22 - q[:, 1] * .9) / .085, 10); return h * n, a, sd, o, n
    def foot(P):
        q = loc(P); d = blend(.030, cap(q, an, (0, .092, -.030), .054, .048), ell(q, (0, .062, -.005), (.078, .044, .055))); d = blend(.02, d, cap(q, an + [0, -.002, -.030], an + [0, -.050, -.010], .034, .030)); t_ = toes(q); d = blend(.010, d, t_); pd = np.min([ell(q, p[2] + [0, -.020, .012], (.024, .018, .030)) for p in TO] + [ell(q, (0, .028, -.006), (.066, .028, .044))], 0); d = blend(.006, d, pd); return smax((d - .015 * furon(q)[0]) * .9, -q[:, 1], .004) * FS
    def footp(t): q = loc(t['P']); k = value(t); h, a, sd, o, n = furon(q); skin = tone(k + .01, 'pad'); skin = mix(skin, skin * [1.22, 1.10, 1.08], .5 * sst(.055, .075, q[:, 1]) * sst(.01, .05, q[:, 2])); return mix(skin, pelt(k + .05, a, sd, o, streak=.8 * hairs(.5 + q[:, 0] / .36, (q[:, 2] + .2 - q[:, 1]) / .06)), sst(.10, .32, n + .35 * (h - .5) * (n > 0)))
    tw = lambda P: sst(-.012, .030, loc(P)[:, 2]); lo, hi = around([An, B, B + f_ * .13], .105); lo[1] = -.02; add('foot' + s, foot, lo, hi, 1250, Wt(**{ft: lambda P: 1.001 - tw(P), 'Toe' + s: tw}), footp, h=.0060, res=1.)
    CL = [curve([p[3] + [0, .004, -.008], p[3] + [0, .008, .022], p[3] + [0, -.002, .044], p[3] + [0, -.022, .058]], 8) for p in TO]; nails = lambda P: (lambda q: np.min([tube(q, c, [(0, .0160), (.35, .0150), (.7, .0090), (1, .0010)]) for c in CL], 0) * .9 * FS)(loc(P)); W = lambda p: B * [1, 0, 1] + (sd_ * p[0] + A([0, p[1], 0]) + f_ * p[2]) * FS
    lo, hi = around([W(p) for c in CL for p in c], .020); add('nails' + s, nails, lo, hi, 320, Wt(**{'Toe' + s: 1}), lambda t: tone(value(t) + .04, 'claw'), h=.0042)

# ---------------------------------------------------------------- the head
def head(K):
    "a wolf's head, though it is still he who looks out of it. Its own space: metres before it is made bigger, +z to the nose"
    add, Wt, value = K.add, K.Wt, K.value; loc = lambda P: (lambda q: q + .05 * np.maximum(q[:, 2:] - .06, 0) * [0, 0, 1.])((P - HW) / HS); ab = lambda q: np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); W = lambda p: HW + A([p[0], p[1], p[2] - .0476 * max(p[2] - .06, 0)]) * HS; lim = lambda lo, hi: (W(lo), W(hi))
    MW = [(.02, .060), (.06, .0480), (.10, .0395), (.15, .0350), (.19, .0325), (.215, .0300)]; up_ = lambda z: prof(z, [(.02, .064), (.055, .052), (.085, .0385), (.12, .0325), (.17, .0300), (.21, .0265)]); dn = lambda z: prof(z, [(.0, -.014), (.05, -.022), (.11, -.0215), (.16, -.026), (.215, -.0235)])   # the top of the snout, and the edge of the lip
    # the eye: where the ball is, which way it looks, and the slit between the lids, which slants up and away from the nose; (a, b) is along the slit and across it
    EYE, RB = A([.0385, .0345, .0600]), .0190; EX = nrm(A([.46, .10, .88])); EO = nrm(np.cross(A([0, 1., 0]), EX)); EU = np.cross(EX, EO); EO, EU = EO * np.cos(.36) + EU * np.sin(.36), EU * np.cos(.36) - EO * np.sin(.36)
    SLIT = ringed(A([(-.0235, -.0075), (-.0150, -.0078), (-.0040, -.0082), (.0080, -.0062), (.0165, -.0015), (.0205, .0030), (.0120, .0058), (.0020, .0062), (-.0080, .0038), (-.0165, -.0020)]), 80); slit = lambda X: inside(np.stack([(X - EYE) @ EO, (X - EYE) @ EU], 1), SLIT)
    rg = np.random.default_rng(12); BROW = [(spike((.012 + .0085 * i + .002 * j, .0500 + .0032 * i + .0085 * j, .0905 - .0066 * i - .0060 * j), (.72, .30 + .18 * j, -.34), .026 + .0036 * i, (.0, .03, -.55), 7), .0056) for i in range(6) for j in range(2)]
    def skull(P):
        q = loc(P); X = ab(q); x, y, z = X.T; d = blend(.030, ell(X, (0, .036, -.034), (.076, .070, .096)), ell(X, (.050, -.010, .004), (.038, .046, .056))); cy, hh = (up_(z) + dn(z)) / 2, (up_(z) - dn(z)) / 2; w = prof(z, MW); e = ((x / w) ** 2.6 + (np.abs(y - cy) / hh) ** 2.6) ** (1 / 2.6); mz = smax((e - 1) * np.minimum(w, hh) * .85, np.maximum(z - .212, .0 - z), .018); d = blend(.024, d, mz)
        d = smax(d, -ell(X, EYE + EX * .024, (.0260, .0150, .0190)), .012)   # the socket
        d = blend(.012, d, cap(X, (.010, .0525, .0815), (.0620, .0680, .0330), .0115, .0130)); d = blend(.014, d, cap(X, (.034, .0080, .0800), (.078, .016, .010), .0115, .0190))   # a heavy brow, and the cheekbone
        near = np.linalg.norm(X - EYE, axis=1) < .045; i = np.full(len(X), -9.); i[near] = slit(X[near]); f = blend(.006, d, ell(X, EYE, A([1, 1, 1.]) * (RB + .0034))); f = f - .0014 * np.exp(-((i + .0024) / .0014) ** 2); f = np.where((X - EYE) @ EX > -.002, smax(f, i, .0012), f); d = np.where(near, f, d)
        d = d - .0034 * np.sin(z * 210 + 70 * x * 1.2 - 40 * y) * np.exp(-((z - .130) / .032) ** 2) * sst(.0, .018, y) * sst(.0, .008, x); d = d + .0045 * np.exp(-(x / .0045) ** 2) * sst(.06, .09, z) * sst(.115, .095, z) * (y > 0)   # the snarl, and a furrow between the brows
        d = blend(.007, d, ell(X, (0, .0105, .2145), (.0215, .0160, .0165))); d = smax(d, -ell(X, (.0095, .0085, .2290), (.0060, .0050, .0080)), .003); d = smax(d, -cap(X, (.0140, .0065, .226), (.0190, .0020, .2120), .0028), .002); d = smax(d, -cap(X, (0, .004, .234), (0, -.020, .224), .0022), .003)
        return d
    def furon(q): x, y, z = ab(q).T; n = sst(.075, .020, z + .25 * np.maximum(.01 - y, 0)) * sst(.85, 1.35, np.linalg.norm((lambda e: np.stack([e @ EO / .034, e @ EU / .018, e @ EX / .045], 1))(ab(q) - EYE - EX * .012), axis=1)); h, a, sd, o = tufts(np.arctan2(q[:, 0], q[:, 1] - .01) / (2 * pi) + .5, (.25 - z) / .070, 16); return h * n, a, sd, o, n
    def headf(P): d = skull(P); q = loc(P); m = np.abs(d) < .03; qm = q[m]; d[m] -= .0125 * furon(qm)[0] + .0016 * tufts(np.arctan2(qm[:, 0], qm[:, 1] + .01) / (2 * pi) + .5, (.25 - qm[:, 2]) / .022, 22)[0] * sst(.05, .09, qm[:, 2]) * sst(.204, .190, qm[:, 2]); return np.minimum(d, spikes(ab(q), BROW, .3)) * HS * .86
    def paint(t):
        q = loc(t['P']); sx = q[:, 0]; X = ab(q); x, y, z = X.T; k = value(t) + .05; h, a, sd, o, n = furon(q); u = np.arctan2(sx, y - .01) / (2 * pi) + .5; st = hairs(u * .8, (.25 - z) / .05, 105); short = tone(k - .02 + .9 * st + .06 * np.sin(z * 260 + 3 * np.sin(u * 40)) - .14 * np.exp(-(x / .016) ** 2) * sst(.02, .03, y) + .10 * sst(.03, .0, y) * sst(.06, .10, z), 'pelt'); c = mix(short, pelt(k - .10 * np.exp(-(x / .03) ** 2) * (y > 0), a, sd, o, streak=.9 * st), np.clip(n * 1.4, 0, 1))
        c = mix(c, tone(k + .02 + 1.1 * st, 'grizzle'), .85 * sst(.100, .150, z) * sst(.018, -.004, y)); br = spikes(X, BROW); c = mix(c, tone(k - .02 + 1.5 * st, 'grizzle'), .50 * sst(.0045, .0, br) * sst(.008, .024, x)); c = mix(c, tone(k + .10 + 1.1 * st, 'grizzle'), .6 * np.exp(-((np.linalg.norm(X - [.066, .006, .052], axis=1)) / .022) ** 2))   # grey about the mouth, on the brows and on the cheeks, as his beard was
        lip = y - dn(z); c = mix(c, tone(k - .16, 'pad'), sst(.0060, .0030, lip) * sst(.045, .060, z) * sst(1.25, 1.05, x / prof(z, MW))); c = mix(c, A([.24, .04, .07]) * (.5 + .8 * k)[:, None] * sst(.03, .10, z)[:, None], sst(-.0005, -.0030, lip) * (z > .02) * (x < prof(z, MW) * .95) * sst(.2, -.3, t['N'][:, 1]))
        nose = sst(1.35, 1.12, np.linalg.norm((X - [0, .009, .2165]) / [.0235, .0175, .0170], axis=1)); c = mix(c, tone(k - .20 + .22 * sst(.012, .026, y), 'pad'), nose); c = mix(c, A([.03, .01, .03]), sst(1.1, .7, np.linalg.norm((X - [.0095, .0085, .2290]) / [.0060, .0050, .0085], axis=1)))
        near = np.linalg.norm(X - EYE, axis=1) < .05; i = np.full(len(x), -9.); i[near] = slit(X[near]); ea, eb = (X - EYE) @ EO, (X - EYE) @ EU; tear = np.exp(-((eb + .0085 + .30 * (ea + .024)) / .0034) ** 2) * sst(-.019, -.026, ea) * sst(-.058, -.034, ea); tail_ = np.exp(-((eb - .0045 - .25 * (ea - .020)) / .0040) ** 2) * sst(.016, .024, ea) * sst(.052, .030, ea)
        return mix(c, tone(k - .36, 'pad') * [.7, .6, .7], near * np.maximum.reduce([.97 * sst(-.0078, -.0040, i), .85 * tear, .80 * tail_]))   # the black rims of a wolf's eyes, drawn out to both sides
    wh = Wt(Head=1); lo, hi = lim((-.105, -.085, -.15), (.105, .130, .240)); add('head', headf, lo, hi, 3700, wh, paint, h=.0042, res=2.0)
    for s, sg in (('L', 1), ('R', -1)):
        def eye(t, sg=sg):
            X = loc(t['P']) * [sg, 1, 1] - EYE; a, b = X @ EO, X @ EU; i = inside(np.stack([a, b], 1), SLIT); r = np.hypot(a + .0010, b + .0006); an_ = np.arctan2(b, a); c = np.tile(A([.26, .12, .07]), (len(a), 1)); ir = mix(np.tile(hexc('d8700c'), (len(a), 1)), hexc('ffe27a'), .95 * sst(.0035, -.0060, b)) * (1 + .15 * np.sin(an_ * 19) * sst(.0045, .0065, r))[:, None]
            c = mix(c, hexc('2a0c06'), sst(.0118, .0112, r)); m = sst(.0106, .0096, r); c = mix(c, ir, m); c = glow(c, .95 * m * sst(.0036, .0050, r)); c = mix(c, A([.02, .01, .02]), sst(.0042, .0035, r)); c = c * (1 - .55 * sst(.0040, .0, i) * sst(-.001, .003, b))[:, None]; return mix(c, A([1., 1, .96]), sst(.0026, .0018, np.hypot(a - .0036 * sg - .0004, b - .0026)))
        c = EYE * [sg, 1, 1]; lo, hi = around([W(c)], .025 * HS); add('eye' + s, lambda P, c=c: ell(loc(P), c, A([1, 1, 1.]) * RB) * HS, lo, hi, 260, wh, eye, h=.0040, res=2.2, stuff={'*': 'none'})
    # ---- the lower jaw: it opens about its own bone
    JL, JT = (lambda z: prof(z, [(-.02, -.072), (.06, -.067), (.13, -.0590), (.19, -.0520)])), (lambda z: prof(z, [(-.02, -.030), (.05, -.0270), (.11, -.0265), (.16, -.0305), (.20, -.0285)])); JWd = [(-.03, .054), (.05, .0450), (.12, .0355), (.17, .0305), (.20, .0250)]
    def jaw(P): q = loc(P); x, y, z = ab(q).T; cy, hh = (JL(z) + JT(z)) / 2, (JT(z) - JL(z)) / 2; w = prof(z, JWd); e = ((x / w) ** 2.6 + (np.abs(y - cy) / hh) ** 2.6) ** (1 / 2.6); d = smax((e - 1) * np.minimum(w, hh) * .85, np.maximum(z - .194, -.03 - z), .016); mouth = ell(np.stack([x, y, z], 1), (0, JT(np.array([.1]))[0] + .004, .105), (.0215, .0150, .082)); d = smax(d, -mouth, .004); tg = ell(np.stack([x, y + 2.2 * x * x - .010 * np.sin((z - .05) * 16), z], 1), (0, -.0350, .095), (.0185, .0075, .072)); return np.minimum(d, tg) * HS
    def jawp(t):
        q = loc(t['P']); x, y, z = ab(q).T; k = value(t) + .03; st = hairs(np.arctan2(q[:, 0], -y - .03) / (2 * pi) * .8 + .5, (.25 - z) / .05, 105); c = mix(tone(k + .02 + 1.1 * st, 'pelt'), tone(k + .04 + 1.1 * st, 'grizzle'), .9 * sst(.05, .12, z)); top = sst(.0105, .0065, JT(z) - y + .0015 * np.sin(z * 500)); c = mix(c, tone(k - .26, 'pad'), top); w = prof(z, JWd); inn = (x < w * .72) * (y > JT(z) - .020) * (z < .178) * (z > .0); c = mix(c, A([.34, .05, .09]) * (.55 + .8 * k)[:, None], inn * 1.); return mix(c, A([.72, .24, .24]) * (.62 + .7 * k)[:, None], inn * (x < .0185) * (np.abs(y + 2.2 * x * x - .010 * np.sin((z - .05) * 16) + .0350) < .0095) * 1.)
    lo, hi = lim((-.055, -.072, -.035), (.055, -.010, .20)); add('jaw', jaw, lo, hi, 900, Wt(Jaw=lambda P: sst(-.020, .018, loc(P)[:, 2]) + 1e-3, Head=lambda P: sst(.018, -.020, loc(P)[:, 2])), jawp, h=.0048, res=1.4)
    def tooth(p, way, l, r, b=(0, 0, 0)): C = spike(p, way, l, b, 5); return lambda q: (lambda T, O: np.sqrt((O * O).sum(1)) - r * (1 - T * .93))(*along(q, C)[:2])
    UPT = [tooth((.0268, -.0185, .1900), (.02, -1, .10), .0385, .0078, (0, 0, -.25)), tooth((.0300, -.0180, .1440), (.05, -1, 0), .0150, .0062), tooth((.0315, -.0165, .1260), (.05, -1, 0), .0165, .0068), tooth((.0340, -.0150, .1050), (.05, -1, 0), .0190, .0080)] + [tooth((a, -.0195, .2060 - a * .35), (0, -1, .15), .0125, .0048) for a in (.0045, .0125)]
    LOT = [tooth((.0195, -.0345, .1770), (.10, 1, .12), .0300, .0070, (.05, 0, -.2)), tooth((.0265, -.0335, .1340), (.05, 1, 0), .0130, .0060), tooth((.0290, -.0325, .1160), (.05, 1, 0), .0130, .0062)] + [tooth((a, -.0335, .1850 - a * .3), (0, 1, .1), .0100, .0042) for a in (.0040, .0110)]
    for nm, L, wt, y0, y1 in (('fangs', UPT, wh, -.065, -.008), ('fangsj', LOT, Wt(Jaw=1), -.046, .002)): lo, hi = lim((-.046, y0, .088), (.046, y1, .218)); add(nm, lambda P, L=L: (lambda X: np.min([g(X) for g in L], 0))(ab(loc(P))) * HS, lo, hi, 420, wt, lambda t: tone(value(t) + .16, 'bone'), h=.0036, res=1.2)
    # ---- hair that stands out: the cheeks and the chin
    rg = np.random.default_rng(6); CK, CH = [], []
    for sg in (1, -1):
        for i, (y, z, l) in enumerate(((.074, -.060, .085), (.058, -.045, .090), (.038, -.040, .095), (.016, -.030, .100), (-.008, -.012, .110), (-.030, .004, .100), (-.048, .018, .080), (.050, -.085, .105), (.026, -.085, .110), (.0, -.072, .115), (-.030, -.050, .110), (-.052, -.022, .090))): CK.append((spike(W((sg * (.064 - .006 * (i > 6)), y, z)), (sg * .60, -.28 + y * 5, -.80), l * HS * rg.uniform(.9, 1.1), (-sg * .12, -.22, -.12), 7), .0250 * HS))
        for z, x, l in ((.180, .010, .046), (.158, .021, .044), (.140, .010, .050), (.128, .027, .042), (.104, .030, .044), (.098, .012, .050), (.072, .032, .050)): CH.append((spike(W((sg * x, -.050, z)), (sg * .30, -.62, -.80), l * HS, (0, .10, -.30), 7), .0140 * HS))
    CH.append((spike(W((0, -.046, .186)), (0, -1, -.25), .048 * HS, (0, 0, -.40), 7), .0140 * HS))
    def tuftp(col, k0): return lambda t: (lambda q, k: tone(k + k0 + .10 * np.sin(q[:, 0] * 330 + 3 * np.sin(q[:, 1] * 60)) + .08 * np.sin(q[:, 0] * 700 + q[:, 2] * 260) + .18 * (noise(q, 34) - .5), col))(loc(t['P']), value(t))
    for nm, L, wt, tr, col, k0, h in (('cheeks', CK, Wt(Head=.8, Neck=.2), 1300, 'pelt', .06, .0062), ('chin', CH, Wt(Jaw=1), 700, 'grizzle', -.04, .0050)): lo, hi = around(np.vstack([c for c, _ in L]), .035); add(nm, lambda P, L=L: spikes(P, L, .26), lo, hi, tr, wt, tuftp(col, k0), h=h, res=1.)
    # ---- the ears, one of them torn
    for s, sg in (('L', 1), ('R', -1)):
        a0 = A([sg * .056, .078, -.030]); up = nrm(A([sg * .42, 1., -.22])); fr = A([sg * .45, .15, 1.]); fr = nrm(fr - up * (fr @ up)); sd = np.cross(up, fr)
        HE = [(spike(a0 + sd * (v * (.031 - .010 * j)) + up * (.006 + .018 * j) + fr * (.016 - .004 * j), up * .9 - sd * v * (.35 + .3 * j) + fr * .25, .040 - .006 * j, fr * .25, 6), .0078) for j in range(3) for v in (-1, -.45, .45, 1)]   # pale hair that stands in the ear
        def ear(P, a0=a0, up=up, fr=fr, sd=sd, sg=sg, HE=HE):
            q = loc(P) - a0; h, w, d = q @ up, q @ sd, q @ fr; W_ = prof(h, [(-.03, .030), (.02, .041), (.06, .036), (.095, .019), (.116, .004)]); dp = prof(h, [(-.03, .030), (.02, .026), (.07, .016), (.116, .005)]); e = np.sqrt((w / W_) ** 2 + (d / dp) ** 2); o = (e - 1) * np.minimum(W_, dp) * .8; hol = (np.sqrt((w / (W_ * .74)) ** 2 + ((d - dp * .55) / (dp * .95)) ** 2) - 1) * np.minimum(W_, dp) * .62; o = smax(o, -np.maximum(hol, np.maximum(-.004 - h, h - .098)), .004); o = smax(o, np.maximum(h - .115, -.03 - h), .004)
            if sg < 0: o = smax(o, -cap(q @ np.stack([sd, up, fr], 1), (.056, .066, 0), (.014, .056, 0), .0120, .003), .003)
            return np.minimum(o * .9, spikes(loc(P), HE)) * HS
        def earp(t, a0=a0, up=up, fr=fr, sd=sd, HE=HE):
            X = loc(t['P']); q = X - a0; h, w, d = q @ up, q @ sd, q @ fr; k = value(t); W_ = prof(h, [(-.03, .030), (.02, .041), (.06, .036), (.095, .019), (.116, .004)]); inn = sst(.1, .5, t['N'] @ fr) * sst(.98, .80, np.abs(w) / W_) * sst(-.01, .01, h); st = .34 * (noise(np.stack([w * 420, h * 26, d * 300], 1), 1.) - .5) + .22 * (noise(np.stack([w * 900, h * 44, d * 700], 1), 1.) - .5)
            c = tone(k + st - .20 * sst(.07, .12, h), 'pelt'); c = mix(c, tone(k - .06 + .4 * st, 'pad') * [1.25, .98, .98], inn); return mix(c, tone(k + .08 + st, 'grizzle'), sst(.0015, -.0005, spikes(X, HE)))
        lo, hi = around([W(a0 - up * .03), W(a0 + up * .13)], .050 * HS); add('ear' + s, ear, lo, hi, 620, Wt(**{'Head': lambda P, a0=a0, up=up: sst(.020, -.005, (loc(P) - a0) @ up), 'Ear' + s: lambda P, a0=a0, up=up: sst(-.005, .020, (loc(P) - a0) @ up) + 1e-3}), earp, h=.0046, res=1.15)

if __name__ == '__main__': final = 'final' in sys.argv; finish('Werewolf', build, sys.argv[1], *((3072, 2048) if final else (1536, 1024)))
