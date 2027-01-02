"""The Golem of Prague: a man as broad as a gate, pressed together by hand out of river clay, with part of a roof still on his back.
python golem.py out.pkl [final]

From the legend. Rabbi Judah Loew (about 1525 to 1609) made him out of clay from the bank of the Vltava to keep watch over the Jewish town. Some tell that he was woken by a strip of parchment laid in his
mouth, others that it was the word emet, truth, on his brow: rub out its first letter and met is left, dead, and he was clay again. He has both here. Nothing is written on the parchment that anyone can see,
because what it says is the name of God. The oldest story of such a figure, written down about 1630 and told of Rabbi Elijah of Chelm, says that he "continued to grow" until his maker was afraid of him, and that is his
innate passive. In later tellings the body glowed red as fire when he was brought to life, which is the heat in his cracks. He cannot speak, so he has a mouth but no voice. When his work was done he was laid in the attic of
the Old-New Synagogue, under its tall roof, and nobody was to go up there. In 1622 he has come down again, through the tiles.
How each part follows from that: fingers have been drawn through the clay all over him, in long furrows, because that is how he was made. The roof is of beaver tails, the flat tiles with a round end that lie on the roofs of
old Prague. The iron hoops are off barrels: somebody put them on to hold him together, and he has grown out over their edges. Cobbles from the river bed are pressed into his knuckles.
His face is plain and grave. Artists around 1900 drew golems, and the people who made them, out of ugly ideas about Jews; nothing of that belongs here. He is not a monster, he is a watchman."""
from common import *
from surface import MATERIAL, FEEL, cells
S = dict(hand=2.30, head=1.16, leg=.80, wide=1.72, arm=1.27, sunk=.205, ahead=.185, tris=1., place=dict(thigh=(.200, .752, -.01), knee=(.262, .425, .035), ankle=(.290, .105, -.02)))
RAMPS.update(
    clay=['151428', '2b3046', '4b556a', '737e8a', '9fa5a4', 'cbc6b6', 'f4ecd8'], loam=['2a1826', '54363a', '856050', 'b58c6a', 'd8b68c', 'f0d8b0', 'fff4dc'], mud=['120e1a', '281f2a', '443640', '625058', '867274', 'b0a098', 'ddd2c4'],
    tile=['360e1e', '6e2224', 'a83c28', 'd25c34', 'ea8450', 'f8b27e', 'ffe2c0'], tileold=['2c121e', '5a2a2a', '8c4632', 'b46a46', 'd09068', 'e8ba94', 'fce6cc'], cobble=['1c1a2c', '383a50', '5e6478', '8a929e', 'b4bcbe', 'dcdfd8', 'fdfbf0'],
    parchment=['5a3a34', '8e6a4c', 'c09c6c', 'e4c690', 'f6e2b4', 'fff4d6', 'fffdf2'], kiln=['8a1408', 'd43a10', 'ff6a1e', 'ff9a3c', 'ffc870', 'ffeab0', 'fffbe8'])
MATERIAL.update(clay='clay', loam='clay', mud='clay', tile='fired', tileold='fired', cobble='granite', parchment='linen', kiln='none')
FEEL.update(clay=(.80, 0), fired=(.78, 0))
from masonry import made, plain
from neutrals import tidy
@made('clay', .80)
def _(s):   # smoothed by hand, with grit in it, and a fine net of cracks where it has dried
    P = s.P; n = noise(P, 230) - .5; e, c, d = cells(P + .004 * (noise(P, 40) - .5)[:, None], .034); dry = sst(.46, .66, noise(P + 8, 7)); return .06 * n + .10 * (noise(P, 11) - .5) + .05 * (noise(P * [1, .3, 1], 90) - .5) - .07 * sst(.07, .01, e) * dry + .16 * sst(.3, .9, s.t['cv']), 1 - (.16 * sst(.52, .76, noise(P + 4, 9)))[:, None] * A([-.10, .12, .42])
@made('fired', .78)
def _(s): P = s.P; e, c, d = cells(P, .016); return .07 * (noise(P, 190) - .5) + .13 * (noise(P, 17) - .5) - .12 * sst(.22, .08, d) * (c > .8) + .20 * sst(.25, .8, s.t['cv']), plain(s)

def own(J, HC):
    "his own bones: two joints of four fingers and a thumb on each hand, and a bit of clay behind the first letter on his brow"
    b = [('Aleph', 'Head', HC + PIVOT)]
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); w, e = J['wrist'] * m, J['elbow'] * m; a, g, p = palm(e, w, x); hs = S['hand']; q = lambda u, v, n: w + (a * u + g * v + p * n) * hs; b += [('Claw' + s, 'Hand.' + s, q(.088, 0, -.012)), ('Tip' + s, 'Claw' + s, q(.140, 0, -.008)), ('Thumb' + s, 'Hand.' + s, q(.020, .046, .006))]
    return b
def palm(el, wr, x): a = nrm(wr - el); u = A([0, .15, 1.]); g = nrm(u - a * (a @ u)); return a, g, np.cross(a, g) * x   # along the fingers, toward the thumb, and out of the palm
PIVOT = A([0, -.11, .05])

# ---------------------------------------------------------------- clay
PAT = .165   # he was built up out of handfuls of clay about this big
def pats(P):
    "the handful each place belongs to: how near its edge (0 on it), a number of its own, and another"
    W = P + .034 * np.stack([noise(P + i, 8) - .5 for i in (0, 4, 9)], 1) * 2 + .007 * np.stack([noise(P + i, 34) - .5 for i in (1, 5, 8)], 1) * 2; e, c, d = cells(W * [1, .80, 1] + 7.1, PAT); return e, c, (c * 17.3) % 1
def pressed(P, u, v, much=1., w=.040):
    "each handful was pushed on and then drawn out with the fingers, every one in a direction of its own. u: across, v: along, in metres"
    e, c, n = pats(P); a = (c - .5) * 2.0; q = u * np.cos(a) + v * np.sin(a) + .010 * (noise(P + 2, 9) - .5); r = np.abs(np.sin(pi * (q / w + n))) ** .7 - .5; on = sst(.30, .42, n) * sst(.04, .22, e); return much * (-.0075 * r * on - .026 * (n - .45) * sst(.0, .13, e) + .011 * sst(.085, .0, e) + .004 * (noise(P, 16) - .5))
def opened(P, heat, lines=(), deep=.028, w=.090):
    "the cracks: along the edges of the handfuls where it is hot inside, and where lines says. Gives how deep, and how far into one"
    e = pats(P)[0]; h = np.clip(heat(P), 0, 1) * sst(.34, .52, noise(P + 12, 6)); g = h * sst(w, .0, e)
    for pts, r in lines:
        T, O, _ = along(P + .010 * np.stack([noise(P + i, 26) - .5 for i in (2, 6, 3)], 1) * 2, A(pts, float)); rr = prof(T, r); g = np.maximum(g, sst(1., .0, np.linalg.norm(O * [1, 1, .35], axis=1) / np.maximum(rr, 1e-4)) * sst(.0015, .004, rr))
    return deep * g, g
def warm(P, c, r): return np.exp(-(np.linalg.norm(P - c, axis=1) / r) ** 2)

def build():
    K = kit(S, own); K.H2 = lambda x, y, z: K.HC + A([x, y, z]) * K.hk; body(K); arms(K); legs(K); head(K); roof(K); hoops(K); return tidy(K)

def clayed(K, heat, lines=(), loam=0.):
    "paints clay: blue-grey and damp low down and in the folds, pale ochre where it has dried, and fire in the cracks"
    def f(t):
        P = t['P']; k = K.value(t); k = .415 + 1.10 * (k - .47); e, c_, n = pats(P); c = tone(k + .07 * (n - .5), 'clay'); dry = np.clip(sst(.52, .68, noise(P + 1, 6) * .5 + .30 * c_ + noise(P + 9, 19) * .15 + .22 * np.clip(t['cv'], -.3, 1) + .10 * t['N'][:, 1] + loam), 0, 1); c = mix(c, tone(k + .03, 'loam'), .72 * dry)
        wet = sst(.32, .02, P[:, 1] + .10 * (noise(P, 9) - .5)); c = mix(c, tone(k - .03, 'mud'), .80 * wet); c = mix(c, c * [.50, .44, .58], .65 * np.clip(sst(-.10, -.6, t['cv']) + .6 * sst(.07, .0, e), 0, 1))
        g = opened(P, heat, lines)[1]; c = mix(c, tone(k - .14, 'loam') * [1., .82, .74], .8 * sst(.03, .30, g)); on = sst(.26, .48, g); c = mix(c, tone(.16 + .80 * sst(.30, 1., g), 'kiln'), on); glow(c, on * (.45 + .55 * sst(.4, .9, g))); return c
    return f

# ---------------------------------------------------------------- the trunk
def body(K):
    J, Wt = K.J, K.Wt; K.low = low = A([0, J['hips'][1] - .828, 0]); HC = K.HC - low; side = lambda P: np.concatenate([np.abs(P[:, :1]), P[:, 1:]], 1); K.heart = A([.03, 1.06, .17]) + low   # low: the trunk is drawn for hips .828 high, and set down where they are
    def bulk(P):
        P = P - low; X = side(P); d = blend(.09, rbox(X, (0, 1.185, -.045), (.340, .185, .215), .130), ell(X, (0, .955, .025), (.262, .185, .222)), rbox(X, (0, .805, -.005), (.236, .095, .165), .085)); d = blend(.040, d, rbox(X, (.155, 1.205, .130), (.150, .088, .088), .060))
        d = blend(.07, d, ell(X, (.170, 1.335, -.110), (.235, .145, .190)), cap(X, (.10, 1.375, -.040), (.390, 1.350, -.030), .115, .115)); d = blend(.05, d, cap(P, (0, 1.22, .01), HC + [0, -.070, -.035], .155, .112)); return blend(.05, d, ell(X, (.110, .785, -.100), (.125, .115, .095)))
    K.bulk = bulk; heat = lambda P: 1.05 * warm(P, K.heart, .25) + .8 * (P[:, 2] < -.05) * sst(1.08, .96, P[:, 1] - low[1]) + .8 * warm(P, A([.17, .87, .20]) + low, .10); K.heat = heat
    # one great crack runs across his chest, from where a heart would be, and it has branches
    lines = [([(.285, 1.235, .15), (.225, 1.150, .20), (.140, 1.115, .23), (.090, 1.075, .24), (.030, 1.070, .24), (-.020, 1.020, .245), (-.090, 1.000, .245), (-.135, .940, .23)], [(0, .003), (.18, .013), (.42, .030), (.60, .027), (.85, .014), (1, .002)]), ([(.095, 1.080, .24), (.105, 1.020, .24), (.155, .985, .22), (.165, .930, .21)], [(0, .020), (.5, .014), (1, .002)]),
            ([(.010, 1.055, .24), (-.050, 1.105, .24), (-.105, 1.120, .23), (-.170, 1.190, .22), (-.265, 1.210, .18)], [(0, .020), (.5, .014), (1, .002)]), ([(-.065, 1.010, .245), (-.045, .950, .245), (-.060, .905, .24)], [(0, .014), (1, .002)])]; lines = [(A(p) + low, r) for p, r in lines]
    def solid(P):
        d = bulk(P); a = np.arctan2(P[:, 0], P[:, 2] + .05); y = P[:, 1] - low[1]; roofed = sst(-.02, -.12, P[:, 2]) * sst(.93, .99, y) * sst(.37, .32, np.abs(P[:, 0]))   # smooth under the tiles
        return d + .014 * roofed + (1 - roofed) * pressed(P, a * .26, P[:, 1]) + .012 * np.exp(-((P[:, 0] + .008 * np.sin(P[:, 1] * 30)) / .012) ** 2) * sst(1.12, 1.16, y) * sst(1.32, 1.26, y) * (P[:, 2] > 0) + opened(P, heat, lines)[0]
    wT = Wt(Hips=lambda P: sst(1.00, .86, P[:, 1] - low[1]), Spine=lambda P: sst(.86, 1.00, P[:, 1] - low[1]) * sst(1.17, 1.02, P[:, 1] - low[1]) + 1e-4, Chest=lambda P: sst(1.02, 1.17, P[:, 1] - low[1]) * sst(1.50, 1.38, P[:, 1] - low[1] - .3 * np.maximum(np.abs(P[:, 0]) - .12, 0) - .25 * np.maximum(-P[:, 2], 0)), Neck=lambda P: sst(1.36, 1.44, P[:, 1] - low[1]) * (np.abs(P[:, 0]) < .15) * sst(-.12, .0, P[:, 2]) * .9,
            UpperArm_L=lambda P: .55 * sst(.24, .42, P[:, 0]) * sst(1.08, 1.24, P[:, 1] - low[1]), UpperArm_R=lambda P: .55 * sst(.24, .42, -P[:, 0]) * sst(1.08, 1.24, P[:, 1] - low[1]))
    K.wT = wT; K.add('trunk', solid, A([-.52, .64, -.36]) + low, A([.52, 1.52, .34]) + low, 3500, wT, clayed(K, heat, lines), h=.0062, res=1.1)

# ---------------------------------------------------------------- arms: the further down, the heavier
def arms(K):
    J, Wt = K.J, K.Wt; K.L = {}
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); big = 1. if x > 0 else 1.07; ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s; bands = (.30,) if x > 0 else (.24, .74)
        def arm(P, U=U, F=F, Sh=Sh, x=x, big=big, bands=bands):
            t, r, th = U(P); a = smax(r - big * poly(th + .5, 6, .45) * prof(t, [(-.3, .10), (.1, .140), (.45, .144), (.80, .116), (1.02, .108)]), np.maximum(-.15 - t, t - 1.04) * U.L, .04); t, r, th = F(P); swell = sum(.013 * np.exp(-((np.abs(t - b) - .135) / .055) ** 2) - .008 * np.exp(-((t - b) / .07) ** 2) for b in bands)
            b = smax(r - big * poly(th + .2, 6, .55) * (prof(t, [(-.05, .108), (.20, .152), (.50, .172), (.80, .164), (1.0, .122), (1.1, .112)]) + swell), np.maximum(-.07 - t, t - 1.09) * F.L, .03); return blend(.03, blend(.04, a, ell(P, Sh + A([.006 * x, .012, -.004]), A([.182, .176, .180]) * big)), b)
        heat = lambda P, F=F, El=El: .95 * warm(P, El, .14) + .85 * warm(P, F.at(.58, -.02 * x, .10), .17)
        def solid(P, arm=arm, U=U, F=F, heat=heat, x=x):
            t, r, th = F(P); t2, r2, t3 = U(P); low = sst(-.05, .12, t); d = arm(P) + pressed(P, low * th * .15 + (1 - low) * t3 * .13, low * t * F.L + (1 - low) * (t2 - 1) * U.L) + .010 * np.exp(-((t - .02 + .02 * np.sin(th * 2)) / .030) ** 2); return d + opened(P, heat)[0]
        wA = Wt(**{ua: lambda P, U=U, F=F: sst(.13, -.13, F(P)[0]) * sst(-.45, .08, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.13, .13, F(P)[0]) * sst(1.08, .95, F(P)[0]), ha: lambda P, F=F: sst(.95, 1.08, F(P)[0]), 'Chest': lambda P, U=U: .8 * sst(.08, -.45, U(P)[0])})
        lo, hi = around([Sh, El, F.at(1.06)], .215); K.add('arm' + s, solid, lo, hi, 1750, wA, clayed(K, heat), h=.0064)
        K.L[s] = SimpleNamespace(x=x, Sh=Sh, El=El, Wr=Wr, U=U, F=F, arm=arm, big=big, bands=bands, wA=wA); hand(K, s, K.L[s])

def hand(K, s, l):
    "four fingers as thick as a wrist, and cobbles for knuckles"
    x, Wt = l.x, K.Wt; hs = S['hand'] * (1. if x > 0 else 1.05); a, g, p = palm(l.El, l.Wr, x); Wr = l.Wr; K.grips[s] = (Wr + a * .088 * S['hand'], a, g, p); R_ = np.stack([a, g, p], 1); loc = lambda P: (P - Wr) @ R_ / hs; Y = (-.0495, -.0165, .0165, .0485); Ln = (.90, 1.0, 1.02, .94)
    def solid(P):
        q = loc(P); d = blend(.022, rbox(q, (.046, 0, -.006), (.050, .066, .030), .024), cap(q, (-.05, 0, 0), (.01, 0, -.002), .050, .052), ell(q, (.030, .040, .018), (.040, .030, .026)))
        for y, k in zip(Y, Ln):
            c = [(.078, y, -.008), (.118 * k, y * 1.05, -.012), (.152 * k, y * 1.05, .004), (.182 * k, y * 1.02, .030)]; f = np.minimum(np.minimum(cap(q, c[0], c[1], .0190, .0180), cap(q, c[1], c[2], .0190, .0175)), cap(q, c[2], c[3], .0178, .0150)); d = smin(d, f, .006)
        th = np.minimum(cap(q, (.000, .046, .006), (.050, .082, .022), .0250, .0215), cap(q, (.050, .082, .022), (.096, .084, .044), .0215, .0165)); d = smin(d, th, .010); return d * hs + pressed(P, q[:, 1] * hs, q[:, 0] * hs, .55)
    def w4(P): q = loc(P); f = (q[:, 1] < .068) & (q[:, 0] > .05); return q, f
    wH = Wt(**{'Claw' + s: lambda P: (lambda q, f: f * sst(.072, .100, q[:, 0]) * sst(.150, .128, q[:, 0]))(*w4(P)), 'Tip' + s: lambda P: (lambda q, f: f * sst(.128, .150, q[:, 0]))(*w4(P)), 'Thumb' + s: lambda P: (lambda q: sst(.056, .074, q[:, 1]) * (q[:, 0] > -.01))(loc(P)), 'Hand_' + s: lambda P: 1e-3 + (lambda q, f: 1 - np.clip(f * sst(.072, .100, q[:, 0]) + sst(.056, .074, q[:, 1]) * (q[:, 0] > -.01), 0, 1))(*w4(P))})
    heat = lambda P: 1.0 * warm(P, Wr + a * .05 * hs, .13); mn, mx = around([Wr - a * .10] + [Wr + R_ @ (A(v) * hs) for v in ((.19, -.05, .03), (.19, .05, .03), (.10, .09, .05), (0, -.06, -.03), (0, .06, -.03), (.19, 0, .03))], .045)
    K.add('hand' + s, lambda P: solid(P) + opened(P, heat, (), .016)[0], mn, mx, 1150, wH, clayed(K, heat, (), .05), h=.0052, res=1.1)
    rng = np.random.default_rng(5 if x > 0 else 8); st = [(A([.078 + rng.uniform(-.006, .004), y * 1.04, -.029]), A([.0230, .0172, .0200]) * rng.uniform(.92, 1.12, 3), Ro_(rng)) for y in Y]; st += [(A([.036, -.034, -.034]), A([.022, .025, .014]), Ro_(rng)), (A([.030, .018, -.034]), A([.019, .021, .013]), Ro_(rng))]
    def stones(P): q = loc(P); return np.min([smax(ell(q, c, r, R), rbox(q, c, r * .86, .004, R @ Ro_(np.random.default_rng(i))), .006) for i, (c, r, R) in enumerate(st)], 0) * hs - .005 * (noise(P, 22) - .5)   # river stones, some with a flat side
    def paint(t): q = loc(t['P']); i = np.argmin([ell(q, c, r, R) for c, r, R in st], 0); k = K.value(t) - .03 + .06 * np.sin(i * 2.4 + x); return np.where((i % 3 == 1)[:, None], tone(k, 'loam') * [.92, .84, .82], tone(k, 'cobble'))
    mn, mx = around([Wr + R_ @ (c * hs) for c, _, _ in st], .05); K.add('stones' + s, stones, mn, mx, 420, Wt(**{'Hand_' + s: 1}), paint, h=.0048)
def Ro_(rng): from scipy.spatial.transform import Rotation as Ro; return Ro.from_rotvec(rng.normal(0, .35, 3)).as_matrix()

# ---------------------------------------------------------------- legs like gateposts
def legs(K):
    J, Wt = K.J, K.Wt
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .03, 0]), Kn), Limb(Kn, An); l = K.L[s]; l.T, l.Q, l.Th, l.Kn, l.An = T, Q, Th, Kn, An; wt, ws, wf = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def leg(P, T=T, Q=Q, x=x):
            t, r, th = T(P); a = smax(r - poly(th, 6, .4) * prof(t, [(-.3, .130), (0, .168), (.40, .172), (.80, .146), (1.02, .130)]), np.maximum(-.22 - t, t - 1.04) * T.L, .04); t, r, th = Q(P); b = smax(r - poly(th + .5, 6, .5) * prof(t, [(-.05, .126), (.25, .150), (.60, .162), (1.0, .172), (1.2, .176)]), np.maximum(-.07 - t, t - 1.12) * Q.L, .03); return blend(.03, a, b, ell(P, Kn + A([.004 * x, .012, .060]), (.094, .086, .080)))
        heat = lambda P, Kn=Kn: 1.1 * warm(P, Kn + [0, -.03, .06], .16)
        def solid(P, leg=leg, T=T, Q=Q, heat=heat):
            t, r, th = T(P); t2, r2, t3 = Q(P); low = sst(-.05, .12, t2); d = leg(P) + pressed(P, (1 - low) * th * .15 + low * t3 * .15, (1 - low) * (t - 1) * T.L + low * t2 * Q.L) + .010 * np.exp(-((t2 - .03 + .04 * np.cos(t3)) / .040) ** 2); return d + opened(P, heat)[0]
        wL = Wt(**{'Hips': lambda P, T=T: sst(.24, -.16, T(P)[0]), wt: lambda P, T=T, Q=Q: sst(-.16, .24, T(P)[0]) * sst(.14, -.14, Q(P)[0]) + 1e-3, ws: lambda P, Q=Q: sst(-.14, .14, Q(P)[0]) * sst(1.10, .84, Q(P)[0]), wf: lambda P, Q=Q: sst(.84, 1.10, Q(P)[0])}); l.leg, l.wL = leg, wL
        lo, hi = around([T.at(-.15), Kn, Q.at(1.)], .195); lo[1] = .035; K.add('leg' + s, solid, lo, hi, 1250, wL, clayed(K, heat), h=.0070, res=.85)
        yaw = .20 * x; d_ = A([np.sin(yaw), 0, np.cos(yaw)]); n = np.cross([0, 1., 0], d_) * x; R_ = np.stack([d_, n, [0, 1., 0]], 1); o = A([An[0], 0, An[2]])
        def foot(P, R_=R_, o=o):
            q = (P - o) @ R_; d = blend(.05, rbox(q, (.050, .004, .052), (.178, .142, .062), .050), ell(q, (-.04, 0, .09), (.160, .152, .110)))
            for i, (v, l_) in enumerate(((-.090, .220), (-.028, .230), (.034, .222), (.094, .205))): d = smin(d, ell(q, (l_ - .035, v, .040), (.056, .035, .048)), .010)   # four toes, squeezed out with the side of a hand
            d = d + pressed(P, q[:, 1], q[:, 0], .6); return smax(d, -q[:, 2] + .001, .010)
        lo, hi = around([o + R_ @ A(v) for v in ((-.20, -.155, .02), (-.20, .155, .02), (.25, -.14, .02), (.25, .14, .02), (0, 0, .18))], .03); lo[1] = -.012
        K.add('foot' + s, foot, lo, hi, 620, Wt(**{wf: lambda P, Q=Q: sst(.80, 1.02, Q(P)[0]) + 1e-3, ws: lambda P, Q=Q: sst(1.02, .80, Q(P)[0]) * .8}), clayed(K, lambda P: 0 * P[:, 0]), h=.0068, res=.85)

# ---------------------------------------------------------------- the head, and what is written on it
LETTERS = dict(  # as you see them, each in a square from 0 to 1: (from, to, half as thick at each end). Hebrew runs from right to left, so the first letter stands on your right
    aleph=[((.07, .93), (.30, .66), .075, .085), ((.30, .66), (.88, .10), .085, .080), ((.66, .93), (.86, .74), .065, .095), ((.84, .72), (.60, .44), .045, .035), ((.30, .62), (.13, .42), .040, .055), ((.13, .42), (.30, .16), .060, .085), ((.30, .10), (.08, .07), .060, .055)],
    mem=[((.10, .93), (.27, .78), .070, .085), ((.28, .74), (.12, .42), .050, .045), ((.12, .42), (.10, .06), .045, .045), ((.30, .70), (.52, .86), .035, .070), ((.52, .86), (.78, .80), .080, .085), ((.78, .80), (.88, .50), .080, .060), ((.88, .50), (.86, .10), .055, .055), ((.86, .08), (.34, .08), .075, .075)],
    tav=[((.10, .88), (.80, .88), .080, .085), ((.80, .86), (.90, .66), .080, .055), ((.90, .66), (.90, .05), .055, .050), ((.20, .84), (.12, .55), .040, .045), ((.12, .55), (.24, .28), .050, .075), ((.24, .28), (.20, .08), .070, .070), ((.20, .07), (.03, .06), .065, .055)])
SIZE, GAP = .070, .0080   # how tall the letters are on his brow, and how far apart
def written(u, v):
    "how far outside the strokes, in metres, and which letter: 0 aleph, 1 mem, 2 tav. u: to your right, v: up, from the middle of the word"
    d = np.full(len(u), 9.); w = np.zeros(len(u), int)
    for i, n in enumerate(('aleph', 'mem', 'tav')):
        x = (u - (1 - i) * (SIZE * .92 + GAP)) / SIZE + .5; y = v / SIZE + .5; q = np.stack([x, y], 1); e = np.full(len(u), 9.)
        for a, b, r0, r1 in LETTERS[n]: a, b = A(a), A(b); ab = b - a; t = np.clip((q - a) @ ab / (ab @ ab), 0, 1); e = np.minimum(e, np.linalg.norm(q - a - t[:, None] * ab, axis=1) - 1.15 * (r0 + (r1 - r0) * t))
        m = e * SIZE < d; d = np.where(m, e * SIZE, d); w = np.where(m, i, w)
    return d, w
def head(K):
    HC, hk, H, Wt, value = K.HC, K.hk, K.H2, K.Wt, K.value; loc = lambda P: (P - HC) / hk
    def brow(q): return .145 * np.arctan2(q[:, 0], q[:, 2] + .020), q[:, 1] - .094   # a place on the forehead, laid flat
    def smooth(q):
        "a face in a few big planes, as a man makes one who has only his hands and a stick"
        X = np.concatenate([np.abs(q[:, :1]), q[:, 1:]], 1); d = blend(.05, rbox(X, (0, .050, -.008), (.132, .138, .132), .100), rbox(X, (0, -.085, .030), (.110, .078, .100), .050)); d = blend(.022, d, rbox(X, (0, .026, .112), (.122, .024, .036), .016))   # the skull, the jaw, and a brow like a lintel
        d = smax(d, -rbox(X, (.056, -.018, .158), (.038, .0235, .052), .014), .010); d = blend(.020, d, ell(X, (.078, -.058, .092), (.038, .030, .032)))
        y = q[:, 1]; d = blend(.010, d, smax(smax((X[:, 0] - prof(y, [(-.064, .0285), (-.040, .0250), (.000, .0150), (.034, .0140)])) * .95, q[:, 2] - prof(y, [(-.064, .1740), (-.052, .1760), (.034, .1440)]) + 5. * X[:, 0] ** 2, .012), np.maximum(y - .036, -.064 - y), .009))   # a long straight nose, cut off square underneath
        d = blend(.010, d, rbox(X, (0, -.088, .118), (.052, .0100, .020), .008), rbox(X, (0, -.116, .114), (.046, .0120, .020), .009)); return blend(.02, d, rbox(X, (0, -.150, .088), (.062, .024, .038), .020))
    mouth = lambda q: np.exp(-((q[:, 1] + .1010) / .0055) ** 2) * sst(.072, .056, np.abs(q[:, 0])) * (q[:, 2] > .05); K.face = smooth; heat = lambda P: (lambda q: .95 * sst(.0, -.06, q[:, 2]) + .9 * np.exp(-(((q[:, 0] - .115) / .05) ** 2 + ((q[:, 1] + .02) / .09) ** 2)))(loc(P))
    def skull(P):
        q = loc(P); u, v = brow(q); d = smooth(q); front = (q[:, 2] > .02) & (q[:, 1] > .035); quiet = sst(.0, .07, q[:, 2]); w = np.full(len(q), 9.); i = np.nonzero(front)[0]; w[i] = written(u[i], v[i])[0]
        d = d + .016 * mouth(q) + pressed(P, np.arctan2(q[:, 0], q[:, 2]) * .13, q[:, 1], 1., .030) * (.55 - .40 * quiet)
        return (d + .0125 * sst(.0012, -.0030, w) - .0026 * np.exp(-((w - .0048) / .0026) ** 2) * (w < 9)) * hk + opened(P, heat, (), .018)[0]   # the letters were cut with a stick, which threw up an edge round them
    plain_ = clayed(K, heat, (), .04)
    def paint(t):
        q = loc(t['P']); u, v = brow(q); c = plain_(dict(t, ao=.25 + .75 * t['ao'])); X = np.abs(q[:, 0]); fr = q[:, 2] > .04; on = fr & (q[:, 1] > .03); w = np.where(on, written(u, v)[0], 9.); m = lambda c, to, a: mix(c, c * A(to), np.clip(a, 0, 1))
        c = m(c, [.30, .25, .36], .92 * fr * np.exp(-(((X - .056) / .038) ** 4 + ((q[:, 1] + .016) / .022) ** 4))); c = m(c, [.28, .22, .30], .9 * mouth(q)); c = m(c, [.55, .48, .58], .6 * fr * np.exp(-((q[:, 1] + .074) / .009) ** 2) * (X < .04)); c = m(c, [1.14, 1.10, 1.02], .6 * fr * sst(.2, .8, t['cv']))
        c = m(c, [.60, .40, .40], .75 * np.exp(-((w - .003) / .0035) ** 2)); g = sst(.0006, -.0014, w); c = mix(c, tone(.44 + .42 * sst(-.001, -.0050, w), 'kiln'), g); glow(c, g); return c
    lo, hi = H(-.175, -.20, -.17), H(.175, .215, .20); K.add('face', skull, lo, hi, 2500, Wt(Head=1), paint, h=.0036, res=1.9, soft=.0030)
    for s, x in (('L', 1), ('R', -1)):   # an ember at the back of each eye
        c = H(.056 * x, -.016, .110); r = .0175 * hk; K.add('eye' + s, lambda P, c=c: ell(P, c, (r * 1.35, r * .80, r)), c - r * 1.5, c + r * 1.5, 90, Wt(Head=1), lambda t, c=c: glow(tone(.84 - .44 * sst(.2, 1.1, np.hypot((t['P'][:, 0] - c[0]) * .75, (t['P'][:, 1] - c[1]) * 1.25) / r), 'kiln'), np.ones(len(t['P']))), h=.0030, res=1.8)
    # the strip of parchment in his mouth, folded so that nobody can read it
    cu = [(0, -.1005, .100), (0, -.1015, .136), (0, -.110, .150), (0, -.135, .157), (0, -.160, .160), (0, -.186, .172)]; cu = curve([H(*c) for c in cu], 24); PW = .0270 * hk
    def strip(P): T, O, D = along(P, cu); n = np.cross(D, [1., 0, 0]); return smax(np.abs(np.einsum('ij,ij->i', O, n) + .0016 * np.cos(O[:, 0] / PW * 2.2) - .003) - .0030, smax(np.abs(O[:, 0]) - PW + .0012 * np.sin(T * 60), np.linalg.norm(O - O[:, :1] * [1, 0, 0], axis=1) * (T > .995) - .003, .001), .0015)
    def stripp(t): T, O, D = along(t['P'], cu); k = value(t); c = tone(k + .20, 'parchment'); c = mix(c, c * [.78, .62, .48], .75 * np.maximum(sst(.70, 1., np.abs(O[:, 0]) / PW), np.exp(-((T - .62) / .020) ** 2))); return mix(c, c * [.6, .42, .34], .8 * np.maximum(sst(.93, 1., T), sst(.32, .20, T)))
    K.add('strip', strip, cu.min(0) - [PW + .006, .010, .012], cu.max(0) + [PW + .006, .010, .012], 240, Wt(Head=1), stripp, h=.0024, res=1.7)
    # a plug of clay behind the first letter. When he dies it comes forward and fills it, and what is left on his brow says dead
    BACK = .020
    def plug(P):
        q = loc(P + A([0, 0, BACK])); u, v = brow(q); m = SIZE * .92 + GAP; return smax(smooth(q) * hk, smax(np.abs(u - m) - .036, np.abs(v) - .037, .004) * hk, .003)
    K.add('plug', lambda P: np.maximum(plug(P), -(loc(P + A([0, 0, BACK]))[:, 2] - .03) * hk), H(.010, .03, .03), H(.140, .150, .17), 120, Wt(Aleph=1), lambda t: tone(.50 + .25 * t['N'][:, 1] + .08 * (noise(t['P'], 40) - .5), 'loam'), h=.0040, soft=.004)

# ---------------------------------------------------------------- what he brought down with him from the attic
def roof(K):
    from foliage import onto
    Wt = K.Wt; rng = np.random.default_rng(21); under = lambda P: np.minimum(K.bulk(P), np.minimum(K.L['L'].arm(P), K.L['R'].arm(P))); blunt = lambda P: blend(.09, K.bulk(P), K.L['L'].arm(P), K.L['R'].arm(P)); T = []
    def lay(p, down, arm, chip=0., w=.118, l=.170, old=None):
        "a tile at a place, its round end pointing down the slope and lying on the row below. arm: how much of it moves with the arm it lies on"
        n = grad(blunt, p[None], .035)[0]; dn = nrm(A(down, float) - n * (n @ A(down, float))); sd = np.cross(n, dn); a = rng.normal(0, .045); dn = dn * np.cos(a) + sd * np.sin(a); n = nrm(n - .19 * dn + rng.normal(0, .018, 3)); dn = nrm(dn - n * (n @ dn)); R = np.stack([np.cross(dn, n), dn, n], 1); T.append(SimpleNamespace(c=p + n * .014, R=R, w=w * rng.uniform(.95, 1.02), l=l, arm=arm, chip=chip, hue=rng.random(), old=rng.random() if old is None else old))
    def pauldron(x, rows):
        Sh = K.L['L' if x > 0 else 'R'].Sh; ax = nrm(A([.50 * x, 1., -.10])); out = nrm(A([x, 0, 0]) - ax * (ax[0] * x)); fr = np.cross(ax, out) * -x
        for po, az, chips in rows:
            for a, c in zip(az, chips):
                if c is None: continue
                r = out * np.cos(a) + fr * np.sin(a); d = ax * np.cos(po) + r * np.sin(po); lay(onto(blunt, Sh + d * .19, .004)[0], r * np.cos(po) - ax * np.sin(po), .62, c)
    pauldron(1, [(1.62, (-1.2, -.60, 0., .60, 1.2), (.25, 0, 0, .5, 0)), (1.20, (-1.55, -.92, -.30, .32, .94, 1.55), (0, 0, .3, 0, 0, .25)), (.78, (-1.75, -.85, .0, .85), (0, .2, 0, 0)), (.36, (-1.1, .5), (0, .3))])
    pauldron(-1, [(1.22, (-1.5, -.85, -.2), (0, .55, .3)), (.80, (-1.85, -.95, -.05, .85), (0, 0, .35, .8)), (.36, (-1.1, .5), (.2, 0))])
    def behind(x, y):
        "the place on his back at this height"
        z = np.full(1, -.60)
        for _ in range(60): z = z + np.clip(blunt(A([[x, y, z[0]]])) - .006, .0005, .04) * .8
        return A([x, y, z[0]])
    for i, (y, xs) in enumerate(((.985, (-.175, -.058, .058, .175)), (1.070, (-.235, -.117, .0, .117, .235)), (1.155, (-.290, -.175, -.058, .058, .175, .290)), (1.240, (-.235, -.117, .0, .117, .235)), (1.322, (-.175, -.058, .058, .175)), (1.395, (-.117, .0, .117)))):
        for j, u in enumerate(xs):
            c = {(0, 0): None, (0, 1): .75, (0, 3): .45, (1, 4): None, (1, 0): .3, (2, 5): .5, (3, 1): .35, (4, 3): .25}.get((i, j), 0.)
            if c is not None: lay(behind(u, y + K.low[1]), (0, -1, -.45 * i / 5), 0., c)
    def tile(P, k):
        q = (P - k.c) @ k.R; x, y, z = q.T; z = z + .9 * x * x - .35 * y * y; h = k.w / 2; e = k.l / 2 - h * .82; flat = np.where(y > e, np.hypot(x, (y - e) / .82) - h, np.maximum(np.abs(x) - h, -k.l / 2 - y))
        if k.chip: flat = np.maximum(flat, (y - e - h * (.75 - 1.1 * k.chip)) + (x * np.sin(k.hue * 9) * .8) + .020 * (noise(P * 1. + k.hue * 5, 24) - .5) * 2)   # broken off
        return smax(flat + .004 * (noise(P + k.hue, 45) - .5), np.abs(z) - .0095, .005)
    C = A([k.c for k in T]); from scipy.spatial import cKDTree; tree = cKDTree(C)
    def near(P):
        d = np.full(len(P), .05); w = np.zeros(len(P), int); _, I = tree.query(P, k=7, distance_upper_bound=.16, workers=-1)
        for i in np.unique(I):
            if i == len(T): continue
            m = np.nonzero((I == i).any(1))[0]; e = tile(P[m], T[i]); b = e < d[m]; d[m[b]] = e[b]; w[m[b]] = i
        return d, w
    arm = A([k.arm for k in T]); left = C[:, 0] > 0; w = Wt(Chest=lambda P: 1 - arm[near(P)[1]], UpperArm_L=lambda P: (lambda i: arm[i] * left[i])(near(P)[1]), UpperArm_R=lambda P: (lambda i: arm[i] * ~left[i])(near(P)[1])); hue, old = A([k.hue for k in T]), A([k.old for k in T])
    def paint(t):
        P = t['P']; i = near(P)[1]; k = K.value(t) + .06 + .10 * (hue[i] - .5); c = mix(tone(k, 'tile'), tone(k, 'tileold'), sst(.35, .75, old[i])); up = sst(-.1, .7, t['N'][:, 1]); ms = sst(.53, .60, .62 * noise(P + 4, 10) + .30 * noise(P, 36) + .14 * (1 - t['ao']) + .05 * up - .03) * up; c = mix(c, tone(k - .04 + .30 * (noise(P, 60) - .5), 'lichen'), .85 * ms); return mix(c, c * [.5, .36, .42], .55 * sst(.45, .15, t['ao']))
    lo, hi = around(C, .125); K.add('tiles', lambda P: near(P)[0], lo, hi, 3300, w, paint, h=.0062, res=1.05); K.tiles = T

def hoops(K):
    "iron off barrels, riveted where the ends overlap. He has swollen out on both sides of them"
    Wt = K.Wt; iron = K.metal('steel', k0=-.20)
    def rusty(t): P = t['P']; r = sst(.50, .66, .6 * noise(P + 3, 14) + .4 * noise(P, 50) + .14 * (1 - t['ao'])); return mix(iron(t), tone(K.value(t) - .04, 'rust'), .75 * r)
    def band(name, mid, ax, f, half, w, lo, hi, tris, seam, thick=.0125):
        ax = nrm(A(ax, float)); mid = A(mid, float); e0 = nrm(A(seam, float) - ax * (ax @ A(seam, float))); e1 = np.cross(ax, e0)
        def solid(P):
            q = P - mid; h = q @ ax; a = np.arctan2(q @ e1, q @ e0); r = np.hypot(q @ e0, q @ e1); g = f(P); over = .010 * sst(-.02, .02, a) * sst(.62, .58, a); d = smax(smax(g - thick - over, -g - .018, .003), np.abs(h + .004 * np.sin(a * 2)) - half, .005)
            for aa in (.13, .44): p = mid + (e0 * np.cos(aa) + e1 * np.sin(aa)) * 1.; c = e0 * np.cos(aa) + e1 * np.sin(aa); s_ = (q @ c > 0); u = np.linalg.norm(q - np.outer(q @ c, c), axis=1); d = np.minimum(d, np.where(s_, np.maximum(ell(np.stack([u, g - thick - .010, 0 * u], 1), (0, 0, 0), (.0135, .0095, .0135)), np.abs(h) - half), 9.))
            return d
        K.add(name, solid, lo, hi, tris, w, rusty, h=.0052, stuff=dict(steel='rust') if False else {})
    for s, l in K.L.items():
        for j, b in enumerate(l.bands): at = l.F.at(b); lo, hi = around([at], .215); band('hoop%s%d' % (s, j), at, l.F.y + A([.05, 0, .06 - .1 * j]), lambda P, l=l: l.arm(P), .0265, l.wA, lo, hi, 330, (l.x, .2, .9 - .5 * j))
    band('girdle', A([0, .880, .01]) + K.low, (.03, 1, .05), K.bulk, .042, K.wT, A([-.36, .77, -.30]) + K.low, A([.36, 1.0, .32]) + K.low, 620, (-.35, 0, 1), .0165)

if __name__ == '__main__': finish('Golem', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
