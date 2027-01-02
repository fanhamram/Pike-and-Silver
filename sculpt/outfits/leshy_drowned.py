"""Leshy where the forest has gone under. When a millpond or a flooded river swallows a wood, its lord goes on living at the bottom and the Slavs call him by another name: Vodyanoy,
the vodnik of the Czechs, all pond weed and mud, with frogs for company. He keeps the souls of the drowned in little lidded pots, and if you lift a lid, one gets away. So: lily pads over his
shoulders for the mantle of bones, a fisherman's net he tore and kept, with its cork floats, over a cape of weed, cattails behind his back, mussels on his arms and legs, two
pots at his belt, and a carp that lives between his ribs where the light was. The bones lashed to his arms and legs are brown, as bones from a bog are."""
from outfit import *
from scipy.spatial import cKDTree
RAMPS['pond bone'] = ['0c1a24', '27423f', '54705f', '8ca585', 'c0cba6', 'e9ebcc', 'ffffff']; RAMPS['bog bone'] = ['140a0c', '3a1c14', '683a20', '9a6636', 'c8985a', 'eccb94', 'fff4dc']; RAMPS['weed'] = ['071c14', '11401e', '226a24', '449430', '82bc40', 'c6e074', 'f8fcd0']; RAMPS['pad'] = ['06261e', '0d4a38', '18744a', '389e52', '74c65c', 'bce884', 'f6ffdc']; RAMPS['pad red'] = ['1e0820', '48143a', '7c2a4c', 'aa4a58', 'd0806c', 'ecb890', 'fff0d8']
RAMPS['wisp'] = ['4a2404', '985408', 'e0900c', 'ffc428', 'ffe468', 'fff6b4', 'ffffff']; RAMPS['mussel'] = ['06081c', '121c44', '22366c', '3c5890', '6a84b0', 'aebcd4', 'f8f4fc']; RAMPS['carp'] = ['4c0c04', '942408', 'd8480c', 'ff7a18', 'ffaa3c', 'ffd888', 'fffce8']; RAMPS['frog'] = ['082808', '165010', '2c841c', '58b828', '98e040', 'd8f888', 'fcffe0']; RAMPS['cork'] = ['2a1408', '582e14', '8c5426', 'b87e42', 'dcaa6c', 'f4d4a0', 'fff6e0']; RAMPS['cattail'] = ['1c0a04', '42200c', '6e3a16', '965826', 'bc8044', 'e0b078', 'fff0d0']
MATERIAL.update({'pond bone': 'bone', 'bog bone': 'bone', 'weed': 'moss', 'pad': 'leaf', 'pad red': 'leaf', 'wisp': 'leaf', 'mussel': 'steel', 'carp': 'leaf', 'frog': 'hide', 'cork': 'bark', 'cattail': 'moss'})

def frames(L, up=(.31, .57, .76)):
    "where each thing is, which way it looks, and two directions across that"
    C, N = A([l[0] for l in L], float), nrm(A([l[1] for l in L], float)); u = nrm(np.cross(N, A([l[3] if len(l) > 3 and np.ndim(l[3]) else up for l in L], float))); return C, N, u, np.cross(N, u), cKDTree(C)
def nearest(one, tree, n):
    "the nearest of many like things: one(P, i) gives [distance, ...]; this gives the index and whatever one() gave"
    def at(P):
        _, I = tree.query(P, k=n, workers=1); I = np.reshape(I, (len(P), n)); best = None
        for j in range(n):
            e = [A(x, float) for x in one(P, I[:, j])] + [I[:, j].astype(float)]
            if best is None: best = e
            else: m = e[0] < best[0]; best = [np.where(m, a, b) for a, b in zip(e, best)]
        return best
    return at
def pads(K, name, L, w, each=110, h=.0054, res=1.1):
    "lily pads. L: (middle, which way is up, how wide from the middle out, where the cut in its edge points)"
    C, N, u, v, tree = frames(L); R = A([l[2] for l in L], float)
    def one(P, i):
        q = P - C[i]; y, x, z = -(q * v[i]).sum(1), (q * u[i]).sum(1), (q * N[i]).sum(1); ro = np.hypot(x, y); ph = np.arctan2(x, y); r = R[i]; s = ro / r
        z0 = .20 * r * np.minimum(s, 1.05) ** 5 - .10 * r * s ** 2 + .05 * r * np.sin(ph * 3 + i) * np.minimum(s, 1) ** 2; d = smax(np.abs(z - z0) * .8 - .0060, (ro - r * (1 + .02 * np.sin(ph * 7 + 2 * i))) * .9, .004); return smax(d, np.clip((.26 - np.abs(ph)) * ro, -.05, .05), .004), s, ph, z - z0
    at = nearest(one, tree, min(5, len(L)))
    def paint(t):
        d, s, ph, z, i = at(t['P']); k = K.value(t) + .04 + .08 * np.sin(i * 5.); m = np.abs(((ph + .1 * np.sin(s * 5 + i)) / (2 * pi) * 15) % 1 - .5) * s; c = tone(k + .10 * s - .05, 'pad'); c = mix(c, tone(k + .26, 'pad'), .8 * sst(.060, .025, m) * sst(1., .7, s)); c = mix(c, tone(k + .10, 'pad red'), .85 * sst(.90, .97, s)); c = mix(c, tone(k + .12, 'weed') * [1.1, .95, .5], .5 * sst(.60, .70, noise(t['P'], 30))); return mix(c, tone(k + .02, 'pad red'), (z < 0) * 1.)
    lo, hi = C.min(0) - R.max() * 1.15, C.max(0) + R.max() * 1.15; K.add(name, lambda P: at(P)[0], lo, hi, int(each * len(L)), w, paint, h=h, res=res)
def lilies(K, name, L, w, each=300, h=.0042, res=1.5):
    "water lilies. L: (heart, which way it looks, how wide from the middle out, None, colour)"
    C, N, u, v, tree = frames(L); R = A([l[2] for l in L], float); W = [(9, .30, 1.0, 0.), (8, .75, .88, .35), (6, 1.5, .68, .1)]; cols = [l[4] for l in L]
    def one(P, i):
        q = P - C[i]; x, y, z = (q * u[i]).sum(1), (q * v[i]).sum(1), (q * N[i]).sum(1); ro = np.hypot(x, y); ph = np.arctan2(y, x); r = R[i]; d = np.hypot(ro, z - .14 * r) - .25 * r; d = d + .012 * r * np.sin(ph * 9) * np.sin(z / r * 40); ring = 0 * d - 1; S = ro / r
        for j, (n, cup, big, o) in enumerate(W):
            b = r * big; s = ro / b; f = ((ph + o + i) / (2 * pi) * n) % 1 - .5; z0 = cup * b * s ** 1.5 + .03 * b * j - .03 * b * (1 - (2 * f) ** 2); wd = .40 * b * np.sqrt(np.clip(np.minimum(s * 2.4, (1 - s) * 2.6), 0, 1)) * (1 - .25 * s); e = smax(np.abs(z - z0) * (.62 if cup < 1 else .45) - .0052, np.abs(f) * 2 * pi / n * ro - wd, .003); m = e < d; d = np.where(m, e, d); ring = np.where(m, j, ring); S = np.where(m, s, S)
        return np.maximum(d, ro - 1.1 * r), ring, S
    at = nearest(one, tree, min(3, len(L)))
    def paint(t):
        d, j, s, i = at(t['P']); k = K.value(t) + .05; c = np.zeros((len(d), 3)); i = i.astype(int)
        for n, col in enumerate(cols): m = i == n; c[m] = mix(tone(k - .10 - .10 * sst(.5, 0, s), col), tone(k + .08, col), sst(.3, .9, s))[m]
        return mix(c, tone(k + .06, 'petal yellow'), (j < 0) * 1.)
    lo, hi = C.min(0) - R.max() * 1.2, C.max(0) + R.max() * 1.2; K.add(name, lambda P: at(P)[0], lo, hi, int(each * len(L)), w, paint, h=h, res=res)
def shells(K, name, L, w, each=150, h=.0042):
    "mussels. L: (middle, which way its back looks, how long, which way its point looks)"
    C, N, u, v, tree = frames(L); R = A([l[2] for l in L], float)
    def one(P, i): q = P - C[i]; x, y, z = (q * u[i]).sum(1), (q * v[i]).sum(1), (q * N[i]).sum(1); r = R[i]; s = np.clip(y / r + .5, 0, 1); wd = .33 * (1 - .62 * s ** 1.6); k0 = np.sqrt((x / (wd * r)) ** 2 + (y / (.5 * r)) ** 2 + (z / (.24 * r)) ** 2); return (k0 - 1) * r * .20 , np.hypot(x, y - .5 * r) / r, z / r
    at = nearest(one, tree, min(3, len(L)))
    def paint(t): d, g, z, i = at(t['P']); k = K.value(t) + .06 * np.sin(i * 4.); return mix(tone(k - .06 + .05 * np.sin(g * 34), 'mussel'), tone(k + .22, 'mussel'), sst(.035, .015, np.abs(z)) * .7 + .5 * sst(.3, .1, g))
    K.add(name, lambda P: at(P)[0], C.min(0) - R.max() * .7, C.max(0) + R.max() * .7, int(each * len(L)), w, paint, h=h, res=1.2)
def rushes(K, name, L, w, tris, h=.0056):
    "cattails and their leaves. L: (places along it, 'tail' or half the width of a blade, which way its face looks)"
    L = [(curve(A(p, float), 14), k, A(n, float)) for p, k, n in L]
    def each(P):
        for c, k, n in L:
            T, O, D = along(P, c); r = np.sqrt((O * O).sum(1))
            if k == 'tail': yield (r - prof(T, [(0, .0095), (.60, .0080), (.655, .0080), (.668, .0250), (.70, .0285), (.84, .0275), (.865, .0230), (.875, .0070), (.90, .0085), (.97, .0060), (1., .0015)])) * .7, T, r, 0 * T
            else: o = nrm(n - D * (D @ n)[:, None]); x = np.einsum('ij,ij->i', O, np.cross(D, o)); wd = k * prof(T, [(0, .5), (.25, .9), (.55, 1.), (.85, .55), (1, .04)]); z = np.einsum('ij,ij->i', O, o) - .35 * np.abs(x); yield smax(np.abs(z) * .8 - .0055, np.maximum(np.abs(x) - wd, np.sqrt(np.maximum(r * r - x * x, 0)) - .03 - .35 * np.abs(x)), .003), T, x / k, 0 * T + 1
    def paint(t):
        E = list(each(t['P'])); i = np.stack([e[0] for e in E]).argmin(0); j = np.arange(len(i)); T, x, leaf = [np.stack([e[z] for e in E])[i, j] for z in (1, 2, 3)]; k = K.value(t) + .05 * np.sin(i * 3.); c = tone(k + .06 - .16 * sst(.3, 0, T) + .10 * np.cos(x * 9) * leaf, 'weed'); c = mix(c, tone(k + .12, 'barley'), leaf * sst(.80, 1., T)); c = mix(c, tone(k + .05 + .10 * (noise(t['P'], 260) - .5), 'cattail'), (1 - leaf) * sst(.655, .66, T) * sst(.875, .87, T)); return mix(c, tone(k + .1, 'barley'), (1 - leaf) * sst(.87, .875, T))
    q = np.concatenate([c for c, _, _ in L]); K.add(name, lambda P: np.min([e[0] for e in each(P)], 0), q.min(0) - .05, q.max(0) + .05, tris, w, paint, h=h)

def build():
    K = dress('leshy', ['shrooms*', 'rot*', 'shelf*', 'growship*', 'cape', 'heart', 'hoops*']); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    wM = pick(K, ['mantle'])[0]['w']; drop(K, ['mantle']); dye(K, ['gauntlet*', 'greave*', 'tassets', 'fox'], ivory='bog bone'); dye(K, ['*'], ivory='pond bone', usnea='weed', spirit='wisp')
    snowed(K, ['skull', 'antler*', 'knee*', 'foot*', 'gauntlet*', 'greave*', 'blades'], lo=.62, hi=.95, col='weed')
    # ------------------------------------------------------------ lily pads over the shoulders, the upper ones on the lower ones, and lilies among them
    top = lambda r: prof(r, [(.06, 1.645), (.12, 1.640), (.20, 1.628), (.27, 1.600), (.33, 1.545), (.38, 1.470), (.42, 1.380), (.48, 1.22)]) + dy
    def spot(a, r, out=0.): e = A([np.sin(a), 0, np.cos(a) * .82]); s = float(top(A([r + .03]))[0] - top(A([r - .03]))[0]) / .06; n = nrm(e * -s + A([0, 1., 0])); return e * r + A([0, float(top(A([r]))[0]), -.035]) + n * out, n, e
    L = []
    for row, (r, R, out, angles) in enumerate([(.385, .105, .004, (.98, 1.40, 1.85, 2.30, 2.75, 3.22, -.98, -1.42, -1.86, -2.30, -2.72)), (.270, .112, .026, (.86, 1.45, 2.05, 2.65, 3.30, -.88, -1.48, -2.08, -2.62)), (.165, .088, .040, (1.25, 2.1, 3.0, -1.3, -2.15))]):
        for i, a in enumerate(angles): p, n, e = spot(a, r + .012 * np.sin(i * 2.3 + row), out + .007 * (i % 2)); L.append((p, n + .12 * A([np.sin(i * 4.), 0, np.cos(i * 4.)]), R * (1 + .12 * np.sin(i * 3.1 + row)), np.cross(n, e * np.cos(i * 1.7) + np.cross(n, e) * np.sin(i * 1.7))))
    pads(K, 'pads', L, wM, 118)
    for i, (a, r, R, col) in enumerate([(1.02, .30, .088, 'petal white'), (-1.20, .33, .080, 'petal pink'), (2.55, .24, .084, 'petal pink'), (-2.5, .31, .080, 'petal white')]): p, n, e = spot(a, r, .050); q = wM(p[None])[0]; lilies(K, 'lily%d' % i, [(p, n + .3 * e, R, None, col)], lambda P, q=q: np.repeat(q[None], len(P), 0), 330)
    lilies(K, 'crown', [(H(.122, .120, .030), (.75, .45, .55), .074 * hk, None, 'petal white'), (H(-.118, .124, .025), (-.7, .5, .55), .066 * hk, None, 'petal pink'), (H(-.095, .137, -.137), (-.5, .6, -.6), .060 * hk, None, 'petal white'), (H(.105, .127, -.142), (.5, .6, -.6), .060 * hk, None, 'petal pink')], Wt(Head=1), 320)
    pads(K, 'crownpads', [(H(.132, .070, .045), (.9, .2, .5), .075 * hk, (0, 1, .2)), (H(-.130, .078, .045), (-.9, .2, .5), .068 * hk, (0, 1, .2)), (H(.145, .065, -.10), (1, .25, -.3), .070 * hk, (0, 1, .2)), (H(-.140, .065, -.10), (-1, .25, -.3), .074 * hk, (0, 1, .2))], Wt(Head=1), 105)
    # ------------------------------------------------------------ a frog between the antlers
    g = lambda P: side((P - HC) / hk)
    def frog(P): q = g(P); return blend(.010, ell(q, (0, .192, -.066), (.043, .032, .056)), ell(q, (0, .214, -.014), (.040, .023, .036)), ell(q, (.023, .236, -.016), (.0140, .0140, .0150)), cap(q, (.036, .182, -.095), (.066, .200, -.055), .019, .013), cap(q, (.066, .200, -.055), (.062, .166, -.078), .012, .008), cap(q, (.062, .164, -.078), (.078, .160, -.030), .008, .010), cap(q, (.030, .192, -.024), (.050, .176, -.004), .011, .008), cap(q, (.050, .176, -.004), (.054, .158, .018), .008, .011)) * hk
    def frogp(t): q = g(t['P']); n = t['N']; k = value(t) + .08; c = mix(tone(k, 'frog'), tone(k - .22, 'frog'), sst(.60, .68, noise(t['P'] + 3, 55)) * sst(0, .4, n[:, 1])); c = mix(c, tone(k + .14, 'petal yellow'), .8 * sst(.005, .003, np.abs(q[:, 0] - .030 + .3 * np.maximum(-q[:, 2] - .07, 0))) * sst(.2, .5, n[:, 1]) * (q[:, 2] < -.03)); c = mix(c, tone(k + .15, 'bone'), sst(-.1, -.5, n[:, 1]) * (q[:, 0] < .04) + sst(.214, .206, q[:, 1]) * sst(.0, .01, q[:, 2])); c = mix(c, tone(k - .35, 'frog'), sst(.0022, .0010, np.abs(q[:, 1] - .2105)) * sst(-.005, .003, q[:, 2])); e = (q - A([.023, .237, -.016])) / .0145; o = np.linalg.norm(e, axis=1); l = e @ nrm(A([.75, .15, .62])); m = sst(1.35, 1.2, o) * sst(.45, .6, l); c = mix(c, tone(k * .5 + .52, 'wisp'), m); return mix(c, A([.02, .02, .03]), m * sst(.22, .14, np.abs(e[:, 1] - .15)) * sst(.72, .80, l))
    add('frog', frog, H(-.10, .145, -.135), H(.10, .262, .040), 900, Wt(Head=1), frogp, h=.0040, res=1.3)
    # ------------------------------------------------------------ a carp between the ribs
    F = Limb(A([-.050, 1.285 + dy, -.085]), A([.045, 1.345 + dy, .040])); fx = nrm(A([.045, .06, .125]) + A([.05, 0, 0])); fu = nrm(A([0, 1., 0]) - fx * fx[1]); fs = np.cross(fx, fu); fc = A([0, 1.305 + dy, -.020])
    def fq(P): q = (P - fc) / 1.22; x = q @ fx; return x, q @ fu, q @ fs - .012 * np.sin(x * 26)
    def carp(P):
        x, y, z = fq(P); Q = np.stack([x, y, z], 1); body = ell(Q, (.018, 0, 0), (.088, .046, .034)); stem = cap(Q, (-.03, 0, 0), (-.090, .004, 0), .024, .010); fan = smax(np.abs(z) * .8 - .0045, np.maximum(np.hypot(x + .078, y - .004) - .062, np.maximum(x + .080, np.abs(y - .004) - .010 - .95 * (-.080 - x))) + .3 * np.maximum(.030 - np.abs(y - .004), 0) * (x < -.115), .004); fin = smax(np.abs(z) * .8 - .0045, np.maximum(np.abs(x - .005) - .042, np.maximum(y - .066 - .25 * (x - .005), .02 - y)), .004); return smin(smin(blend(.014, body, stem), fan, .006), fin, .006) * 1.22
    def carpp(t): x, y, z = fq(t['P']); k = value(t) + .12; u, v = x / .017, y / .017; u = u + .5 * (np.floor(v) % 2); e = np.hypot(u - np.floor(u) - .2, v - np.floor(v) - .5); c = tone(k - .14 + .30 * sst(.75, .3, e), 'carp'); c = mix(c, tone(k + .22, 'carp'), sst(-.012, -.034, y)); fin = np.maximum(sst(-.085, -.095, x), sst(.046, .052, y)); c = mix(c, tone(k + .08 + .14 * np.sin(np.arctan2(y, x + .07) * 40), 'petal red'), fin); c = mix(c, tone(k + .0, 'carp'), sst(.062, .068, x)); r = np.hypot(x - .082, y - .012); c = mix(c, tone(k + .4, 'wisp'), sst(.0095, .0080, r)); c = mix(c, A([.02, .02, .02]), sst(.0050, .0038, r)); glow(c, .16); return c
    add('carp', carp, fc - .19, fc + .19, 860, Wt(Chest=1), carpp, h=.0046, res=1.1)
    # ------------------------------------------------------------ a cape of weed with a torn net over it, and the floats along its edge
    ct, cb = 1.600 + dy, .600; ln = np.random.default_rng(7).uniform(.84, 1.05, 15)
    def cv(P): v = (ct - P[:, 1]) / (ct - cb); wd = .235 + .085 * np.clip(v, 0, 1.1); u = P[:, 0] / wd; z = -(.235 + .190 * np.clip(v, 0, 1.2) ** .8) + .16 * np.clip(np.abs(u), 0, 1.3) ** 2.2 * (1 - .35 * v) + (.004 + .018 * np.clip(v, 0, 1)) * np.sin(u * 8 + 1.1 * np.sin(v * 4)); w = u * 7.5 + 7.5 + .35 * np.sin(v * 8 + u * 5); i = np.clip(np.floor(w), 0, 14).astype(int); return u, v, z, np.abs(w - np.floor(w) - .5), ln[i], wd
    low = lambda u: .80 + .05 * np.cos(u * 3 + .6) - .10 * sst(.35, 1., u)
    def net(P, u, v): p = .060; a, b = (P[:, 0] + .9 * (P[:, 1])) / p, (P[:, 0] - .9 * P[:, 1]) / p; e = lambda q: np.abs(q - np.floor(q) - .5) * p * .74; d = np.minimum(e(a), e(b)); rope = np.abs(v - low(u)) * (ct - cb); return np.where(v < low(u), np.minimum(d, rope * .7), rope * .7), rope, np.maximum(0, .0085 - np.hypot(e(a), e(b)))
    def cape(P): u, v, z, f, l, wd = cv(P); d, rope, knot = net(P, u, v); half = .5 - .30 * sst(-.22, 0, v - l); cord = .0070 * sst(.0070, .0020, d) * (v < low(u) + .02); return smax((np.abs(P[:, 2] - z - .006 * np.cos(f * 2 * pi) + .5 * cord) - .0095 - .5 * cord) * .55, np.maximum(np.maximum((np.abs(u) - 1) * wd, (f - half) * .030 * sst(.70, .86, v) - .02 * sst(.86, .70, v)), np.maximum(-v, v - l) * .8), .006)
    def capep(t): u, v, z, f, l, wd = cv(t['P']); d, rope, knot = net(t['P'], u, v); k = value(t) + .28 * (noise(t['P'] * [1, .14, 1], 120) - .5); c = tone(k - .04 + .10 * np.cos(f * 2 * pi) + .08 * v, 'weed'); return mix(c, tone(value(t) + .14 + .10 * np.sin((t['P'][:, 1] + t['P'][:, 0]) * 420), 'rope' if 'rope' in RAMPS else 'cork'), np.maximum(sst(.0062, .0042, d), sst(.0110, .0085, rope)) * (v < low(u) + .02) * (t['N'][:, 2] < .1))
    cp = lambda P: cv(P)[1]; wC = Wt(Chest=lambda P: sst(.40, .02, cp(P)) + 1e-3, Cape=lambda P: sst(.02, .40, cp(P)) * sst(.95, .45, cp(P)), CapeTip=lambda P: sst(.45, .95, cp(P)))
    add('cape', cape, (-.36, cb - .07, -.50), (.36, ct + .02, -.02), 3300, wC, capep, h=.0054, res=1.1)
    fl = []
    for u in (-.86, -.5, -.14, .22, .58, .90): v = float(low(A([u]))[0]); y = ct - v * (ct - cb); x = u * (.235 + .085 * v); fl.append(A([x, y, float(cv(A([[x, y, 0.]]))[2][0]) - .026]))
    fl = A(fl)
    def floats(P): return np.min([smax(np.sqrt(((P[:, 0] - c[0]) / .050) ** 2 + ((P[:, 1] - c[1]) / .034) ** 2 + ((P[:, 2] - c[2]) / .034) ** 2) * .034 - .034, .006 - np.hypot(P[:, 1] - c[1], P[:, 2] - c[2]), .003) for c in fl], 0)
    add('floats', floats, fl.min(0) - .06, fl.max(0) + .06, 660, wC, lambda t: tone(value(t) + .08 + .16 * (noise(t['P'], 70) - .5), 'cork'), h=.0050)
    # ------------------------------------------------------------ cattails behind his back
    for s, x in (('L', 1), ('R', -1)):
        p = lambda *q: [(a * x, b + dy, c) for a, b, c in q]
        rushes(K, 'rushes' + s, [(p((.06, 1.22, -.22), (.14, 1.52, -.27), (.27, 1.82, -.35), (.42, 2.06, -.43)), 'tail', (0, 0, 1)), (p((.08, 1.20, -.22), (.20, 1.48, -.26), (.40, 1.70, -.33), (.63, 1.84, -.40)), 'tail', (0, 0, 1)), (p((.03, 1.25, -.24), (.07, 1.58, -.30), (.12, 1.90, -.40), (.19, 2.16, -.50)), 'tail', (0, 0, 1)),
            (p((.07, 1.22, -.22), (.18, 1.55, -.28), (.36, 1.84, -.40), (.58, 1.97, -.52)), .021, (0, .2, 1)), (p((.08, 1.18, -.21), (.24, 1.42, -.25), (.48, 1.56, -.34), (.72, 1.52, -.42)), .022, (0, .6, 1)), (p((.05, 1.25, -.23), (.10, 1.60, -.29), (.22, 1.95, -.42), (.33, 2.12, -.58)), .020, (0, .2, 1))], Wt(Chest=1), 1500)
    # ------------------------------------------------------------ mussels on his arms and legs, and the two pots
    rg = np.random.default_rng(3)
    for s, x in (('L', 1), ('R', -1)):
        for nm, a, b, bn, ts, r in (('arm', J['elbow'], J['wrist'], 'Forearm_' + s, (.14, .30, .46, .68), .098), ('shin', J['knee'], J['ankle'], 'Shin_' + s, (.14, .32, .48, .70), .096)):
            F = Limb(a * [x, 1, 1], b * [x, 1, 1]); L = []
            for i, t in enumerate(ts): out = nrm(A([x * .9, 0, .5]) + A([0, 0, 1.]) * rg.uniform(-.9, .8)) if nm == 'shin' else nrm(A([.3 * x, .9, .2]) + A([0, 0, 1.]) * rg.uniform(-.8, .8)); d = F.at(1.) - F.at(0.); d = nrm(d); out = nrm(out - d * (out @ d)); L.append((F.at(t) + out * (r - .030 * sst(.5, .9, t)), out, rg.uniform(.070, .095), d * rg.uniform(-.6, 1) + np.cross(d, out) * rg.uniform(-1, 1)))
            shells(K, 'mussels' + nm + s, L, Wt(**{bn: 1}))
    for i, (a, y, r, sz) in enumerate([(.80, .900, .275, 1.0), (-1.05, .915, .275, .88)]):
        c = A([np.sin(a) * r, y + dy, np.cos(a) * r * .84]); th = 'Thigh_L' if a > 0 else 'Thigh_R'; PR = [(-.060, .0), (-.058, .026), (-.045, .036), (-.005, .047), (.022, .040), (.034, .031), (.037, .040), (.045, .041), (.050, .034), (.062, .018), (.066, .008), (.072, .012), (.080, .011), (.086, .0)]
        def qv(P, c=c, sz=sz): q = (P - c) / sz; return np.hypot(q[:, 0], q[:, 2]), q[:, 1], np.arctan2(q[:, 0], q[:, 2])
        def pot(P, c=c, sz=sz, qv=qv): r_, y_, h_ = qv(P); d = smax((r_ - prof(y_, PR)) * .62, np.maximum(-.060 - y_, y_ - .086), .003) * sz; return smin(d, cap(P, c + A([0, .07, 0]) * sz, c + A([-np.sin(a) * .035, .15, -np.cos(a) * .035]), .0062, .0062), .003)
        def potp(t, qv=qv, i=i): r_, y_, h_ = qv(t['P']); k = value(t) + .10; c_ = tone(k + .10, 'petal white'); wave = np.abs(((h_ / (2 * pi) * 7) % 1) - .5); c_ = mix(c_, tone(k - .05, 'petal blue'), np.maximum(sst(.0035, .0020, np.abs(y_ - .024)), np.maximum(sst(.0035, .0020, np.abs(y_ + .040)), sst(.0060, .0035, np.abs(y_ + .008 - .022 * np.cos(wave * 2 * pi)))))); c_ = mix(c_, tone(k - .02, 'petal blue'), sst(.060, .064, y_)); lid = sst(.0035, .0015, np.abs(y_ - .0345)); c_ = mix(c_, tone(k * .5 + .5, 'wisp'), lid); glow(c_, .8 * lid); return mix(c_, tone(k, 'cork'), sst(.086, .090, y_))
        add('pot%d' % i, pot, c - .075, c + A([.075, .17, .075]), 420, Wt(Hips=.35, **{th: .65}), potp, h=.0046, res=1.2)
    return K
