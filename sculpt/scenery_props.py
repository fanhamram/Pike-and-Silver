"""The scenery of both halves of the map.  python scenery_props.py ../scenery [names]

The Pantheon's half is a rocky Greek hillside seen flat: limestone, olive trees, cypresses, and the low scrub the Greeks call phrygana, which is
grey-green cushions of thyme, sage and lavender set apart on open ground. The Balance's half is desert: date palms, wind-cut sandstone, aloes,
and temple masonry with leaning walls under a flared cornice."""
import sys
from scenery_kit import *
R = np.random.default_rng

# ================================================================ painters
def leafy(p, col, k0=0., hi=None):
    def f(t):
        P = t['P']; dab = sst(.50, .60, noise(P * [1, 1.3, 1], 30)) - .5; big = noise(P, 9) - .5; k = p.value(t) + k0 + .15 * dab + .14 * big; c = tone(k, col)
        return mix(c, tone(k + .08, hi), .55 * sst(.54, .70, noise(P + 5, 7))) if hi else c
    return f
def sprig(p, col, k0=0., tip=.12, hi=None):
    def f(t):
        u, v, l = t['a'].T; k = p.value(t) * .75 + .16 + k0 + tip * (u - .4) + .10 * np.sin(l * 37) - .16 * np.exp(-(v / .16) ** 2) + .05 * v; c = tone(k, col); return mix(c, tone(k + .06, hi), sst(.25, .6, np.sin(l * 91) * .5 + .5) * .8) if hi else c
    return f
def rocky(p, col, moss=None, k0=0., lines=0., amount=.6):
    def f(t):
        P, N = t['P'], t['N']; k = p.value(t) + k0 + .09 * (noise(P, 5) - .5) + .10 * np.sign(noise(P * [1, .6, 1], 22) - .56) * .5
        if lines: k = k - lines * np.exp(-((((P[:, 1] * 5.2 + 1.3 * noise(P, 3)) % 1) - .5) / .09) ** 2)
        c = tone(k, col)
        if moss: m = sst(.52, .80, N[:, 1] + .5 * (noise(P, 8) - .5)) * sst(1 - amount, 1.12 - amount, noise(P + 9, 4)); kk = .30 + .42 * t['ao'] + .20 * (noise(P * [1, 1, 1], 36) - .5) + .12 * noise(P, 60); c = mix(c * (1 - .25 * np.exp(-((m - .4) / .25) ** 2))[:, None], tone(kk, moss), sst(.35, .55, m))
        return c
    return f
def barky(p, col, f_=26, k0=0.):
    def f(t): P = t['P']; an = np.arctan2(P[:, 0], P[:, 2]); k = p.value(t) + k0 + .16 * (noise(np.stack([P[:, 0] * 1.5, P[:, 1] * .28, P[:, 2] * 1.5], 1), f_) - .5) * 1.6; return tone(k, col)
    return f

def scatter_leaves(f, c, r, n, seed, L, w, lift=.35, droop=.5, segs=1, ymin=-9., jitter=.5, up=.25):
    "pointed leaves standing off a crown, so its outline looks like foliage and not like a ball"
    g = R(seed); bits = []; D = nrm(g.normal(size=(n, 3)) + [0, up, 0]); X = A(c, float) + D * A(r, float) * 1.25
    for _ in range(24): X = X - f(X)[:, None] * D * .7
    ok = np.abs(f(X)) < .03; Nn = grad(f, X)
    for i in range(n):
        if not ok[i] or X[i, 1] < ymin: continue
        side = nrm(np.cross(Nn[i], g.normal(size=3))); d = nrm(np.cross(side, Nn[i]) * (1 if g.random() < .5 else -1) * (1 - lift) + Nn[i] * lift + g.normal(size=3) * .12 * jitter); s = g.uniform(.7, 1.25)
        x = X[i] - Nn[i] * .02; t = x + d * L * s; m = x + d * L * s * .45; u = Nn[i]; bits.append(([x, m - side * w * s, t + A([0, -droop * L * .3, 0]), m + side * w * s, ], [(0, 1, 2), (0, 2, 3)], [(0, 0, i), (.45, -1, i), (1, 0, i), (.45, 1, i)]))
    return join(bits)

# ================================================================ the Pantheon's half
def olive(p):
    p.plain_shadow = True
    g = R(3)
    def trunk(P):
        an = P[:, 1] * 2.6; q = np.stack([P[:, 0] * np.cos(an) - P[:, 2] * np.sin(an), P[:, 1], P[:, 0] * np.sin(an) + P[:, 2] * np.cos(an)], 1); d = blend(.10, *[cap(q, (np.cos(a) * .15, -.08, np.sin(a) * .15), (np.cos(a) * .07, .62, np.sin(a) * .07), .105, .062) for a in (0, 1.7, 3.3, 4.8)])
        for b, r in (((.42, 1.12, .10), .05), ((-.38, 1.16, .16), .05), ((.02, 1.22, -.36), .05), ((.1, 1.3, .3), .04)): d = blend(.09, d, cap(P, (0, .56, 0), b, .085, r))
        for a in range(5): d = blend(.09, d, cap(P, (np.cos(a * 1.3) * .10, .10, np.sin(a * 1.3) * .10), (np.cos(a * 1.3) * .34, -.05, np.sin(a * 1.3) * .34), .07, .03))
        return d - .014 * (noise(P * [1, .35, 1], 26) - .5) * 2
    blobs = [((.0, 1.52, .0), (.48, .36, .48)), ((.50, 1.30, .12), (.40, .28, .38)), ((-.48, 1.34, .20), (.40, .29, .38)), ((.06, 1.38, -.50), (.42, .29, .36)), ((.10, 1.30, .54), (.38, .26, .34)), ((-.36, 1.24, -.32), (.30, .22, .30)), ((.42, 1.52, -.30), (.28, .22, .28))]
    def crown(P): return blend(.05, *[ell(P, c, r) for c, r in blobs]) - .09 * (noise(P, 8) - .5) * 2 - .03 * (noise(P, 22) - .5) * 2
    sway = lambda P, a: sst(.7, 1.9, P[:, 1])
    p.solid(trunk, (-.5, 0, -.5), (.55, 1.35, .5), .022, 240, barky(p, 'bark')); p.solid(crown, (-1, .92, -1), (1, 2, 1), .032, 240, leafy(p, 'olive', -.16, 'turf'), sway)
    bits = []
    for i, (c, r) in enumerate(blobs): bits.append(scatter_leaves(crown, c, r, 74, i, .23, .050, .34, .8))
    p.sheets(*join(bits), sprig(p, 'olive', -.02, .30, 'turf'), .5, sway)
def cypress(p):
    p.plain_shadow = True
    pr = [(0, .13), (.12, .24), (.45, .31), (.95, .285), (1.5, .185), (1.95, .06), (2.08, .0)]
    def f(P):
        th = np.arctan2(P[:, 0], P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); y = P[:, 1] - .14; fl = .035 * np.abs(np.sin(th * 3.5 + y * 2.6 + 2 * noise(P, 3))) ** .7 + .045 * (noise(P * [1, .45, 1], 13) - .5); return smax((r - prof(y, pr) - fl * sst(2.1, 1.5, y)) * .72, -y, .03)
    sway = lambda P, a: sst(.4, 2.2, P[:, 1]) * .7
    p.solid(lambda P: cap(P, (0, -.05, 0), (0, .3, 0), .085, .07), (-.12, 0, -.12), (.12, .3, .12), .02, 40, barky(p, 'bark')); p.solid(f, (-.42, .1, -.42), (.42, 2.25, .42), .026, 260, leafy(p, 'cypress', -.02), sway)
    g = R(4); bits = []
    for i in range(300):   # upswept sprays, close together, longer toward the foot
        y = g.random() ** 1.15 * 1.86; a = i * 2.39996 + g.normal() * .2; r = float(prof(A([y]), pr)[0]) * .97; o = A([np.sin(a), 0, np.cos(a)]); x = o * r + [0, y + .12, 0]; q = nrm(np.cross(o, [0, 1, 0]) + g.normal(size=3) * .25); L = g.uniform(.17, .27) * (1.1 - .25 * y); out = g.uniform(.25, .55)
        d = nrm(o * out + [0, 1, 0]); m = x + d * L * .42 + o * .012; bits.append(([x, m - q * L * .19, x + d * L, m + q * L * .19], [(0, 1, 2), (0, 2, 3)], [(0, 0, i), (.42, -1, i), (1, 0, i), (.42, 1, i)]))
    p.sheets(*join(bits), sprig(p, 'cypress', .04, .40, 'turf'), .35, sway)
def limerock(seed, blocks, moss=.62, n=13):
    def make(p):
        def f(P):
            W = P + .05 * (np.stack([noise(P + 11 * i, 3.4) for i in range(3)], 1) - .5); d = np.min([facets(W, c, r, seed + i, n, .022, .8, s) for i, (c, r, s) in enumerate(blocks)], 0); return smax(d + strata(W, 5.2, .035, seed) + .012 * noise(P, 17), -P[:, 1] - .05, .02)
        lo = np.min([A(c) - r * 1.15 for c, r, s in blocks], 0); hi = np.max([A(c) + r * 1.15 * A([1, max(1, s), 1]) for c, r, s in blocks], 0); lo[1] = -.06; p.solid(f, lo, hi, .024, p.tris, rocky(p, 'lime', 'turf', .02, .10, moss))
    return make
def fluted(P, c, r0, r1, y0, y1, cut=None):
    q = P - A([c[0], 0, c[1]]); th = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2]); u = np.clip((q[:, 1] - y0) / (y1 - y0), 0, 1); R_ = r0 + (r1 - r0) * u - .15 * r0 * np.abs(np.cos(th * 8)) ** 1.6; top = y1 if cut is None else y1 + cut(q); return smax((r - R_) * .8, np.maximum(q[:, 1] - top, y0 - q[:, 1]) * .8, .012)
def capital(P, c, y, r): q = P - A([c[0], y, c[1]]); rr = np.hypot(q[:, 0], q[:, 2]); return smin(smax((rr - r * prof(q[:, 1] / r, [(0, .86), (.18, .92), (.5, 1.34), (.56, 1.36)])) * .7, np.abs(q[:, 1] - .28 * r) - .28 * r, .012), rbox(q, (0, .72 * r, 0), (1.42 * r, .17 * r, 1.42 * r), .012), .01)
def column(p):
    cut = lambda q: .16 * q[:, 0] / .2 + .16 * (noise(q, 7) - .5) - .05
    def base(P): return np.minimum(rbox(P, (0, .06, 0), (.36, .08, .36), .02), rbox(P, (0, .18, 0), (.29, .05, .29), .02)) + .014 * noise(P, 14)
    ax = nrm(A([.9, 0, .45]))
    def drum(P): q = P - A([.12, .19, .62]); u = q @ ax; w = q - u[:, None] * ax; s = np.cross(ax, [0, 1, 0]); th = np.arctan2(w @ s, w[:, 1]); r = np.linalg.norm(w, axis=1); return smax((r - .195 + .028 * np.abs(np.cos(th * 8)) ** 1.6) * .8, np.abs(u) - .24 + .03 * noise(P, 9), .014)
    p.solid(base, (-.4, -.02, -.4), (.4, .25, .4), .02, 130, rocky(p, 'marble', 'turf', 0, 0, .45)); p.solid(lambda P: fluted(P, (0, 0), .215, .19, .20, 1.42, cut), (-.26, .18, -.26), (.26, 1.66, .26), .014, 560, rocky(p, 'marble', None, .02)); p.solid(drum, (-.25, -.02, .3), (.5, .42, .95), .014, 300, rocky(p, 'marble', 'turf', 0, 0, .4))
    p.solid(lambda P: capital(rot(P - A([-.46, .16, .30]), (1, 0, .4), -1.1), (0, 0), -.10, .19), (-.85, -.05, -.1), (-.1, .55, .7), .016, 200, rocky(p, 'marble', 'turf', 0, 0, .4)); g = R(8); bits = []
    for i in range(46):   # ivy climbing the shaft
        u = g.random(); y = .22 + 1.0 * u; a = 1.9 + 2.0 * u + g.normal() * .34; o = A([np.sin(a), 0, np.cos(a)]); x = o * .222 + [0, y, 0]; s = nrm(np.cross(o, [0, 1, 0]) + g.normal(size=3) * .3); d = nrm(A([0, -.7, 0]) + o * .55 + g.normal(size=3) * .25); L = .10 * g.uniform(.8, 1.3); bits.append(([x, x + d * L * .4 - s * L * .5, x + d * L, x + d * L * .4 + s * L * .5], [(0, 1, 2), (0, 2, 3)], [(0, 0, i), (.4, -1, i), (1, 0, i), (.4, 1, i)]))
    p.sheets(*join(bits), sprig(p, 'cypress', .16), .4)
def temple(p):
    cs = [(-.95, 0), (-.32, 0), (.32, 0), (.95, 0)]; cut = lambda q: .12 * q[:, 2] / .1 + .12 * noise(q, 7)
    def steps(P): return np.minimum(np.minimum(rbox(P, (0, .03, 0), (1.35, .07, .46), .015), rbox(P, (0, .13, 0), (1.24, .05, .36), .015)), rbox(P, (0, .23, 0), (1.14, .05, .26), .015)) + .016 * noise(P, 12)
    p.solid(steps, (-1.4, -.03, -.5), (1.4, .3, .5), .024, 240, rocky(p, 'marble', 'turf', 0, 0, .5))
    for i, c in enumerate(cs):
        top = 1.32 if i < 3 else .78; p.solid(lambda P, c=c, top=top, i=i: fluted(P, c, .135, .112, .27, top, None if i < 3 else cut), (c[0] - .17, .25, -.17), (c[0] + .17, top + (.2 if i == 3 else .02), .17), .012, 230, rocky(p, 'marble', None, .02))
        if i < 3: p.solid(lambda P, c=c: capital(P, c, 1.30, .115), (c[0] - .2, 1.27, -.2), (c[0] + .2, 1.44, .2), .012, 90, rocky(p, 'marble', None, .04))
    def arch(P): e = .5 + .05 * noise(P, 6) + .10 * P[:, 1]; return smax(np.minimum(rbox(P, (-.28, 1.49, 0), (.92, .075, .15), .012), np.minimum(rbox(P, (-.30, 1.62, 0), (.90, .055, .165), .01), rbox(P, (-.36, 1.70, 0), (.90, .035, .21), .01))), P[:, 0] - e, .02) + .010 * noise(P, 14)
    def frieze(t): c = rocky(p, 'marble', None, .03)(t); x, y = t['P'][:, 0], t['P'][:, 1]; u = (x / .158) % 1; b = (y > 1.572) * (y < 1.668); c = mix(c, tone(p.value(t) + .02, 'blue'), .72 * b * (u < .42)); return mix(c, tone(p.value(t), 'red'), .6 * b * (u > .46) * (u < .96) * sst(.4, .55, noise(t['P'], 9)))
    p.solid(arch, (-1.35, 1.4, -.25), (.8, 1.76, .25), .016, 260, frieze); p.solid(lambda P: facets(P, (1.0, .08, .62), .24, 5, 12, .02, .8) + .01 * noise(P, 14), (.7, -.03, .3), (1.3, .35, .95), .02, 90, rocky(p, 'marble', 'turf', 0, 0, .5))
def cushion(p, col, tipc, seed, n=90, spikes=0, hi=None):
    g = R(seed); bl = [((0, .22, 0), (.42, .34, .42)), ((.36, .14, .12), (.28, .24, .28)), ((-.30, .16, -.18), (.30, .25, .30)), ((-.10, .14, .34), (.26, .22, .26))]
    def f(P): return smax(blend(.05, *[ell(P, c, r) for c, r in bl]) - .05 * (noise(P, 10) - .5) * 2, -P[:, 1], .02)
    sway = lambda P, a: sst(.15, .8, P[:, 1]) * .6; p.solid(f, (-.75, -.02, -.65), (.75, .65, .7), .024, 110, leafy(p, col, -.08), sway); p.sheets(*join([scatter_leaves(f, c, r, n // 4, seed + i, .17, .036, .50, .3, ymin=.05, up=.5) for i, (c, r) in enumerate(bl)]), sprig(p, col, .02, .26, hi), .5, sway)
    bits = []
    for i in range(spikes):
        c, r = bl[i % 4]; a, e = g.random() * 2 * pi, g.uniform(.35, 1.5); d = nrm(A([np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e)])); x = A(c) + d * A(r) * .92; d = nrm(d + [0, .9, 0]); s = nrm(np.cross(d, g.normal(size=3))); L = g.uniform(.20, .32); m = x + d * L * .62
        for q in (s, nrm(np.cross(d, s))): bits.append(([x, m - q * .034, x + d * L, m + q * .034], [(0, 1, 2), (0, 2, 3)], [(0, 0, i), (.62, -1, i), (1, 0, i), (.62, 1, i)]))
    if bits:
        def fp(t): u = t['a'][:, 0]; k = p.value(t) * .5 + .30 + .3 * (u - .5) + .12 * np.sin(u * 46); return mix(tone(k, col), tone(k + .05, tipc), sst(.28, .40, u))
        p.sheets(*join(bits), fp, .5, sway)
def tuft(p):
    g = R(6); bits = []
    for i in range(11):
        a = i * 2.4; r = g.uniform(.0, .16); o = A([np.cos(a), 0, np.sin(a)]); L = g.uniform(.65, 1.1); bits.append(blade(o * r, nrm(o * g.uniform(.25, .75) + [0, 1, 0]), np.cross(o, [0, 1, 0]), L, .055, .75, 3, .3, lambda u: (1 - u) ** .7 * (.7 + .6 * u), i))
    bits = [(b[0], b[1], [(m[0], m[1], i) for m in b[2]]) for i, b in enumerate(bits)]; p.sheets(*join(bits), lambda t: tone(.12 + .66 * t['a'][:, 0] + .10 * np.sin(t['a'][:, 2] * 7) - .12 * np.exp(-(t['a'][:, 1] / .2) ** 2) + .05 * t['a'][:, 1], 'plain'), .7, lambda P, a: a[:, 0] ** 1.5)
def bloom(p):
    bits = []; g = R(2)
    for j, (x, z, h, s) in enumerate(((0, 0, .62, 1.), (.26, .12, .46, .85), (-.16, .24, .40, .8))):
        P, I, a = blade((x * .5, 0, z * .5), nrm(A([x * .6, 1, z * .6])), (1, 0, 0), h, .014, .1, 2, .2, lambda u: 1., 0); bits.append((P, I, [(m[0], m[1], 0) for m in a])); top = P[-2]
        for i in range(5): an = i * 2 * pi / 5 + j; o = A([np.cos(an), .42, np.sin(an)]); q = A([-np.sin(an), 0, np.cos(an)]); L = .17 * s; bits.append(([top, top + o * L * .75 - q * L * .55, top + o * L + [0, .01, 0], top + o * L * .75 + q * L * .55], [(0, 1, 2), (0, 2, 3)], [(0, 0, 1), (.75, -1, 1), (1, 0, 1), (.75, 1, 1)]))
    def f(t): u, v, l = t['a'].T; c = mix(tone(.25 + .4 * u, 'turf'), tone(.42 + .55 * u - .1 * np.exp(-(v / .2) ** 2), 'plain'), l > .5); return mix(c, A([.13, .10, .12]), (l > .5) * sst(.32, .20, u))
    p.sheets(*join(bits), f, .7, lambda P, a: P[:, 1])

# ================================================================ walls and gates: the piece is 2 long (x), its outside faces +z
def ashlar(P, h, l, square=False, off=.5):
    "square: a tower, whose courses run round all four faces"
    row = np.floor(P[:, 1] / h); x = (np.where(np.abs(P[:, 0]) > np.abs(P[:, 2]), P[:, 2], P[:, 0]) if square else P[:, 0]) / l + off * (row % 2); return np.minimum(np.abs(P[:, 1] / h - row - .5) * -h + h / 2, (.5 - np.abs(x % 1 - .5)) * l), row, np.floor(x)
def blocks(p, col, h, l, moss=None, extra=None, k0=0., cap=0., square=False):
    "cut stone. cap: how long the stones along the top are, since the game looks down on them"
    def f(t):
        P = t['P']; e, r, c_ = ashlar(P, h, l, square); s = (np.sin(r * 12.9 + c_ * 78.2) * 437.5) % 1; k = p.value(t) + k0 + .13 * (s - .5) + .08 * (noise(P, 6) - .5) + .05 * np.sign(noise(P * [1, .5, 1], 24) - .58); side = np.abs(t['N'][:, 1]) < .6; k = k - .22 * np.exp(-(e / .008) ** 2) * side
        if cap: u = P[:, 0] / cap; j = (.5 - np.abs(u % 1 - .5)) * cap; z = np.abs(P[:, 2]); k = k + (.10 * (np.sin(np.floor(u) * 37.7) * .5) - .30 * np.exp(-(j / .011) ** 2) - .16 * np.exp(-((z - .27) / .012) ** 2) - .10 * sst(.60, .74, noise(P, 7))) * ~side
        c = tone(k, col)
        if moss: m = sst(.50, .75, noise(P + 4, 5) + .45 * sst(.30, .0, P[:, 1]) - .1 + .2 * t['N'][:, 1]) * sst(.62, .30, P[:, 1]); c = mix(c, tone(.28 + .4 * t['ao'] + .25 * (noise(P, 36) - .5), moss), sst(.4, .6, m) * .85)
        return c if extra is None else extra(t, c, k)
    return f
def groove(P, h, l, d=.012, square=False): e, _, _ = ashlar(P, h, l, square); return d * np.exp(-(e / .012) ** 2)
def wall_greek(p):
    def f(P): d = np.minimum(rbox(P, (0, .10, 0), (1.03, .13, .37), .02), rbox(P, (0, .58, 0), (1.03, .50, .29), .015) + groove(P, .22, .52)); return d + .010 * noise(P, 12)
    def top(P): return np.minimum(rbox(P, (0, 1.11, 0), (1.03, .055, .36), .012), rbox(P, (0, 1.20, 0), (1.03, .045, .41), .015)) + .008 * noise(P, 12)
    def meander(t, c, k):   # the Greek key, painted along the band under the cornice
        P = t['P']; y = (P[:, 1] - .925) / .125; u = (P[:, 0] / .25) % 1; b = (y > 0) * (y < 1) * (np.abs(t['N'][:, 2]) > .5); key = ((y > .80) | (y < .16) | ((u < .15) & (y > .1)) | ((u > .15) & (u < .72) & (y > .62) & (y < .80)) * 0 | ((u > .58) & (u < .73) & (y > .32) & (y < .85)) | ((u > .30) & (u < .73) & (y > .32) & (y < .47))); return mix(c, tone(k, 'red'), .85 * b * key)
    p.solid(f, (-1.05, -.02, -.4), (1.05, 1.1, .4), .02, 150, blocks(p, 'marble', .22, .52, 'turf', meander)); p.solid(top, (-1.05, 1.04, -.44), (1.05, 1.26, .44), .02, 90, blocks(p, 'marble', 9., 9., None, None, -.02, .41))
def gate_greek(p):   # a square pier: base, shaft with a half column on each face, entablature, roof with gilded finials
    def base(P): return np.minimum(rbox(P, (0, .06, 0), (.50, .10, .50), .02), rbox(P, (0, .20, 0), (.44, .06, .44), .02)) + .008 * noise(P, 12)
    def shaft(P): q = np.abs(P[:, [0, 2]]); s = np.stack([q.max(1), P[:, 1], q.min(1)], 1); th = np.arctan2(s[:, 2], s[:, 0] - .30); r = np.hypot(s[:, 2], s[:, 0] - .30); return np.minimum(rbox(P, (0, .78, 0), (.34, .56, .34), .015) + groove(P, .22, .36, square=True), smax((r - .125 + .02 * np.abs(np.cos(th * 6)) ** 1.6) * .8, np.abs(P[:, 1] - .78) - .54, .01))
    def ent(P): return np.min([rbox(P, (0, 1.37, 0), (.46, .06, .46), .012), rbox(P, (0, 1.49, 0), (.42, .07, .42), .01), rbox(P, (0, 1.59, 0), (.53, .045, .53), .014)], 0)
    def roof(P): q = np.abs(P); m = np.maximum(q[:, 0], q[:, 2]); return smax((m * .55 + (P[:, 1] - 1.62) * .92 - .285) , 1.60 - P[:, 1], .01) + .012 * np.abs(np.sin(np.where(q[:, 0] > q[:, 2], P[:, 2], P[:, 0]) * 26)) ** .5
    def band(t, c, k): P = t['P']; u = (np.where(np.abs(P[:, 0]) > np.abs(P[:, 2]), P[:, 2], P[:, 0]) / .168) % 1; b = (P[:, 1] > 1.44) * (P[:, 1] < 1.545) * (np.abs(t['N'][:, 1]) < .5); return mix(c, tone(k, 'red'), .85 * b * (np.abs(u - .5) < .30))
    M = rocky(p, 'marble', None, .03); p.solid(base, (-.55, -.05, -.55), (.55, .28, .55), .02, 80, blocks(p, 'marble', 9., .5, 'turf')); p.solid(shaft, (-.46, .22, -.46), (.46, 1.36, .46), .014, 460, blocks(p, 'marble', .22, .36, square=True)); p.solid(ent, (-.56, 1.30, -.56), (.56, 1.65, .56), .016, 130, blocks(p, 'marble', 9., 9., None, band, .03))
    p.solid(roof, (-.56, 1.58, -.56), (.56, 1.98, .56), .016, 150, lambda t: tone(p.value(t) + .02 + .10 * np.sin(np.where(np.abs(t['P'][:, 0]) > np.abs(t['P'][:, 2]), t['P'][:, 2], t['P'][:, 0]) * 52), 'red'))
    def fin(P): return np.min([blend(.03, cap(P, (0, 1.88, 0), (0, 2.02, 0), .05, .035), ell(P, (0, 2.10, 0), (.085, .10, .085))) , *[ell(P, (x * .47, 1.70, z * .47), (.055, .085, .055)) for x in (-1, 1) for z in (-1, 1)]], 0)
    p.solid(fin, (-.55, 1.6, -.55), (.55, 2.24, .55), .016, 200, lambda t: tone(p.value(t) * .85 - .02 + .16 * np.sin(t['N'][:, 1] * 7), 'gold'))
def cavetto(P, y0, y1, w0, d0, flare):
    "the flared Egyptian cornice over a round moulding"
    u = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1); f = flare * (1 - np.sqrt(np.clip(1 - np.clip(u / .82, 0, 1) ** 2.2, 0, 1))); q = np.abs(P[:, [0, 2]]) - np.stack([w0 + f, d0 + f], 1); d = q.max(1) * .7; return smax(d, np.abs(P[:, 1] - (y0 + y1) / 2) - (y1 - y0) / 2, .012)
def torus_bar(P, y, w, d, r): q = np.abs(P[:, [0, 2]]) - [w, d]; o = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0); return np.hypot(o, P[:, 1] - y) - r
def feathers(y0, y1, n):
    "the painted leaves on a flared cornice: blue, red and green on pale stone"
    def f(t, c, k):
        P, N = t['P'], t['N']; s = np.where(np.abs(N[:, 2]) > np.abs(N[:, 0]), P[:, 0], P[:, 2]) * n; u = s % 1; w = np.floor(s) % 3; v = (P[:, 1] - y0) / (y1 - y0); on = (v > .05) * (v < .74) * (N[:, 1] < .5) * (np.abs(u - .5) < .36) * (np.hypot((u - .5) * .9, np.maximum(v - .52, 0) * 1.6) < .34); wear = sst(.30, .42, noise(P, 8))
        for i, cc in enumerate(('blue', 'red', 'aloe')): c = mix(c, tone(k + .03, cc), .82 * on * wear * (w == i))
        return mix(c, tone(k, 'red'), .75 * wear * (v > .80) * (v < .90) * (N[:, 1] < .5))
    return f
def wall_desert(p):
    def f(P): b = .44 - .13 * np.clip(P[:, 1], 0, 1.); return smax(np.maximum(np.abs(P[:, 2]) - b, np.abs(P[:, 0]) - 1.03) * .95, np.abs(P[:, 1] - .43) - .50, .015) + groove(P, .235, .62) + .012 * noise(P, 12)
    def corn(P): return np.minimum(cavetto(P, .97, 1.23, 1.10, .29, .15), torus_bar(P * [0, 1, 1], .945, 9, .28, .05))
    def glyph(t, c, k):   # a row of painted signs, worn
        P = t['P']; v = (P[:, 1] - .50) / .20; s = P[:, 0] / .19; u = s % 1 - .5; i = np.floor(s) % 4; b = (v > 0) * (v < 1) * (np.abs(t['N'][:, 2]) > .4); w = v - .5; g = np.where(i == 0, np.abs(np.hypot(u, w * 1.0) - .27) < .08, np.where(i == 1, (np.abs(u) < .07) & (np.abs(w) < .38) | (np.abs(w - .2) < .07) & (np.abs(u) < .28), np.where(i == 2, np.abs(w - .12 * np.sin(u * 22)) < .08, (np.hypot(u, w - .2) < .16) | (np.abs(u) < .25 * (.3 - w)) & (w < .1)))); wear = sst(.36, .46, noise(P, 7)); c = mix(c, tone(k, 'blue'), .75 * b * wear * (g > 0) * (i != 2)); return mix(c, tone(k, 'red'), .75 * b * wear * (g > 0) * (i == 2))
    p.solid(f, (-1.05, -.05, -.48), (1.05, .96, .48), .02, 150, blocks(p, 'stone', .235, .62, None, glyph)); p.solid(corn, (-1.05, .88, -.5), (1.05, 1.27, .5), .018, 230, lambda t: feathers(.97, 1.23, 7.77)(t, blocks(p, 'stone', 9., 9., None, None, -.03, .515)(t), p.value(t)))
def gate_desert(p):  # one tower of a pylon: leaning walls, round corner mouldings, the flared cornice, a winged sun on each face
    W = lambda y: .50 - .115 * y
    def f(P): w = W(P[:, 1]); q = np.abs(P[:, [0, 2]]); return smax((q.max(1) - w) * .96, np.abs(P[:, 1] - .78) - .88, .012) + groove(P, .215, .42, square=True) + .010 * noise(P, 12)
    def rolls(P): w = W(P[:, 1]); q = np.abs(P[:, [0, 2]]); return np.minimum(smax(np.hypot(q[:, 0] - w, q[:, 1] - w) - .045, P[:, 1] - 1.68, .01), torus_bar(P, 1.67, W(1.67), W(1.67), .048))
    def sun(t, c, k):
        P = t['P']; N = t['N']; x = np.where(np.abs(N[:, 2]) > np.abs(N[:, 0]), P[:, 0], P[:, 2]); y = P[:, 1] - 1.33; side = np.abs(N[:, 1]) < .4; ax = np.abs(x); wing = (ax > .07) * (ax < .30) * (y < .075 + .02 * np.cos(ax * 9)) * (y > -.055 - .10 * sst(.30, .10, ax) + .10 * sst(.1, .32, ax)); bar_ = np.sin(ax * 105) > -.55; c = mix(c, tone(k + .02 + .1 * bar_, 'blue'), .9 * side * wing * bar_); c = mix(c, tone(k + .1, 'gold'), .9 * side * wing * ~bar_); r = np.hypot(x, y); c = mix(c, tone(k + .05, 'red'), side * (r < .072)); c = mix(c, tone(k + .1, 'gold'), side * (np.abs(r - .078) < .014))
        ban = side * (ax < .115) * (P[:, 1] < 1.08) * (P[:, 1] > .42 + .10 * ax / .115); c = mix(c, tone(k - .02 + .08 * np.sin(x * 60), 'blue'), .95 * ban); return mix(c, tone(k + .08, 'gold'), .95 * ban * ((ax > .092) | (np.hypot(x, P[:, 1] - .80) < .045) | (np.abs(P[:, 1] - 1.05) < .016)))
    def roof(t):   # seen from above: a sunk panel with a blue border and a gilded sun
        P = t['P']; k = p.value(t); c = feathers(1.70, 2.02, 9.)(t, tone(k + .03, 'stone'), k); up = t['N'][:, 1] > .6; m = np.maximum(np.abs(P[:, 0]), np.abs(P[:, 2])); r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 0], P[:, 2]); k = k - .12 + .10 * (noise(P, 9) - .5); wear = sst(.30, .40, noise(P, 8)); c = mix(c, tone(k - .02 * (m < .33), 'stone'), up * 1.)
        c = mix(c, tone(k, 'blue'), .85 * up * wear * (m > .335) * (m < .385)); c = mix(c, tone(k, 'gold'), .9 * up * ((np.abs(m - .328) < .008) | (np.abs(m - .392) < .008))); c = mix(c, tone(k - .05, 'red'), .85 * up * wear * (r < .115)); ray = (r > .15) * (r < .255) * (np.abs((a * 12 / (2 * pi)) % 1 - .5) < .26 * (1.25 - r / .255 * .7)); return mix(c, tone(k + .02, 'gold'), .9 * up * wear * (ray | (np.abs(r - .13) < .016)))
    p.solid(f, (-.56, -.05, -.56), (.56, 1.7, .56), .02, 220, blocks(p, 'stone', .215, .42, None, sun, square=True)); p.solid(rolls, (-.58, -.05, -.58), (.58, 1.76, .58), .016, 300, lambda t: mix(tone(p.value(t) + .04, 'stone'), tone(p.value(t), 'red'), .7 * (np.sin(t['P'][:, 1] * 60) > .5))); p.solid(lambda P: cavetto(P, 1.70, 2.02, W(1.67) - .01, W(1.67) - .01, .17), (-.52, 1.68, -.52), (.52, 2.06, .52), .016, 240, roof)

# ================================================================ the Balance's half
def palm_at(p, line, r0, r1, seed, fr=14, L=1.0, dates=True, tris=230):
    Cc = curve(line, 16); top = Cc[-1]; g = R(seed)
    def trunk(P): t, o, d = along(P, Cc); ring_ = (t * 17) % 1; return np.linalg.norm(o, axis=1) - (r0 + (r1 - r0) * t ** .7 + .05 * np.exp(-t / .06) + .024 * ring_ ** 1.4) + .0
    def bp(t): u, o, d = along(t['P'], Cc); q = (u * 17) % 1; an = np.arctan2(o[:, 0], o[:, 2]); return tone(p.value(t) + .16 * (q - .5) - .22 * np.exp(-((q - .02) / .10) ** 2) + .09 * np.sin(an * 9 + np.floor(u * 17) * 2.4), 'trunk')
    lo = Cc.min(0) - r0 - .1; hi = Cc.max(0) + r0 + .05; lo[1] = -.04; p.solid(lambda P: smax(trunk(P) * .8, -P[:, 1] - .03, .01), lo, hi, .018, tris, bp); bits = []
    for i in range(fr):   # each frond: a bent rib with leaflets down both sides, thinner toward the tip
        ring2 = i >= fr * .62; a = i * 2.39996 + g.normal() * .10; el = (1.0 if ring2 else .42) + g.normal() * .10; o = A([np.cos(a), 0, np.sin(a)]); s = A([-np.sin(a), 0, np.cos(a)]); n = 9; x = top + o * .03; d = nrm(o * np.cos(el) + A([0, np.sin(el), 0])); l = L * (.82 if ring2 else 1) * g.uniform(.92, 1.1); P, I, m = [], [], []
        dr = (2.0 if ring2 else 1.75) * g.uniform(.9, 1.1); pts = [x]; ds = [d]
        for j in range(n): x = x + d * l / n; d = nrm(d + A([0, -dr / n, 0])); pts.append(x); ds.append(d)
        for j in range(n + 1): P.append(pts[j]); m.append((j / n, 0, i))
        for j in range(n):
            u = (j + .5) / n; w = L * .30 * np.sin(pi * min(u * .80 + .16, 1)) ** .7
            for sd in (-1, 1):
                up = nrm(np.cross(s, ds[j])); up = up if up[1] > 0 else -up; b = len(P); tip = pts[j + 1] + ds[j] * w * .75 + s * sd * w * .74 + up * w * .10 - A([0, w * .30, 0]); P.append(tip); m.append((u, sd, i)); I.append((j, j + 1, b) if sd > 0 else (j + 1, j, b))
        bits.append((P, I, m))
    def fp(t): u, v, l = t['a'].T; av = np.abs(v); k = p.value(t) * .55 + .20 + .12 * u + .20 * av - .04 + .09 * np.sin(l * 13) + .08 * np.sin(av * 9 + u * 60); c = tone(k, 'palm'); c = mix(c, tone(k + .10, 'dry'), .7 * sst(.80, 1.0, av) + .35 * sst(.8, 1, u)); return mix(c, tone(k + .22, 'dry'), np.exp(-(av / .07) ** 2) * .85)
    p.sheets(*join(bits), fp, .62, lambda P, a: .35 + .65 * a[:, 0], 1.0)
    if dates:
        cl = [top + A([np.cos(a) * .15, -.13, np.sin(a) * .15]) for a in (.4, 2.5, 4.4)]
        def df(P): return np.min([blend(.02, cap(P, top, c + [0, .06, 0], .014), ell(P, c, (.062, .095, .062))) for c in cl], 0) - .016 * (noise(P, 42) - .4)
        p.solid(df, top - .28, top + [.28, .06, .28], .012, 170, lambda t: tone(p.value(t) + .10 + .22 * (noise(t['P'], 42) - .4), 'dates'), lambda P, a: np.full(len(P), .35))
def palm(p): palm_at(p, [(0, 0, 0), (.03, .5, .02), (.10, 1.0, .03), (.22, 1.46, .04)], .105, .070, 1, 15, .98)
def palm_twin(p): palm_at(p, [(.06, 0, 0), (.20, .42, .03), (.40, .86, .06), (.50, 1.42, .08)], .095, .062, 2, 13, .84, True, 170); palm_at(p, [(-.06, 0, .02), (-.22, .34, -.02), (-.42, .66, -.05), (-.52, 1.00, -.06)], .09, .060, 5, 12, .74, False, 150)
def sandrock(seed, bl, n=9):
    def make(p):
        def f(P):   # soft layers wear back, hard layers stand out
            W = P + .08 * (np.stack([noise(P + 7 * i, 2.8) for i in range(3)], 1) - .5); d = blend(.05, *[facets(W, c, r, seed + i, n, .07, .86, s) for i, (c, r, s) in enumerate(bl)]); y = W[:, 1] * 6.5 + .8 * noise(P + seed, 2.); u = y % 1; return smax(d + .024 * np.exp(-((u - .5) / .20) ** 2) - .012 * np.sin(np.floor(y) * 9.7) + .010 * noise(P, 15), -P[:, 1] - .05, .02)
        def paint(t): P = t['P']; y = P[:, 1] * 6.5 + .8 * noise(P + seed, 2.); k = p.value(t) + .09 + .05 * np.sin(np.floor(y) * 5.1) + .07 * (noise(P * [1, 3, 1], 9) - .5); c = tone(k, 'stone'); c = mix(c, tone(k + .02, 'clay'), .30 * (np.sin(np.floor(y) * 3.7) > .2)); return mix(c, tone(k + .10, 'dry') * [1, .95, .86], .8 * sst(.66, .88, t['N'][:, 1] + .3 * (noise(P, 6) - .5)))
        lo = np.min([A(c) - r * 1.2 for c, r, s in bl], 0); hi = np.max([A(c) + r * 1.2 * A([1, max(1, s), 1]) for c, r, s in bl], 0); lo[1] = -.06; p.solid(f, lo, hi, .024, p.tris, paint)
    return make
def obelisk(p):
    W = lambda y: .185 - .052 * y
    def sh(P): q = np.abs(P[:, [0, 2]]); return smax(q.max(1) - W(P[:, 1]), np.abs(P[:, 1] - .95) - .82, .01) + .008 * noise(P, 13) + .05 * sst(.58, .75, noise(P + 3, 4)) * sst(.0, .03, q.min(1) - .07)
    def tip(P): q = np.abs(P[:, [0, 2]]).max(1); return smax(q * .92 + (P[:, 1] - 1.77) * .42 - W(1.77) * .92, 1.755 - P[:, 1], .006)
    def base(P): return np.minimum(rbox(P, (0, .04, 0), (.36, .08, .36), .02), rbox(P, (0, .15, 0), (.27, .05, .27), .02)) + .012 * noise(P, 12)
    def signs(t):
        P, N = t['P'], t['N']; k = p.value(t) + .02; c = tone(k, 'stone'); x = np.where(np.abs(N[:, 2]) > np.abs(N[:, 0]), P[:, 0], P[:, 2]) / W(P[:, 1]); s = P[:, 1] / .165; w = s % 1 - .5; i = np.floor(s) % 4; b = (np.abs(x) < .62) * (P[:, 1] > .25) * (P[:, 1] < 1.70) * (np.abs(N[:, 1]) < .5); u = x * .5
        g = np.where(i == 0, np.abs(np.hypot(u, w) - .20) < .065, np.where(i == 1, (np.abs(w - .10 * np.sin(u * 24)) < .07), np.where(i == 2, ((np.abs(u) < .055) & (np.abs(w) < .34)) | ((np.abs(w - .05) < .055) & (np.abs(u) < .22)) | (np.abs(np.hypot(u, w - .24) - .10) < .045), (np.abs(w + .1) < .06) | ((np.hypot(u - .1, w - .1) < .12)) | ((np.abs(u + .16) < .05) & (np.abs(w) < .3))))) > 0; c = mix(c, tone(k - .22, 'stone'), .9 * b * g); return mix(c, tone(k - .16, 'stone'), .8 * (np.abs(np.abs(x) - .72) < .05) * (P[:, 1] > .2) * (np.abs(N[:, 1]) < .5))
    p.solid(base, (-.4, -.04, -.4), (.4, .22, .4), .02, 80, blocks(p, 'stone', 9., 9.)); p.solid(sh, (-.22, .12, -.22), (.22, 1.8, .22), .015, 170, signs); p.solid(tip, (-.14, 1.75, -.14), (.14, 2.02, .14), .012, 24, lambda t: tone(p.value(t) * .85 - .06 + .10 * np.sin(t['P'][:, 1] * 50), 'gold')); p.solid(lambda P: facets(P, (.44, .05, .30), .15, 3, 9, .03, .8) + .008 * noise(P, 14), (.2, -.03, .1), (.65, .22, .5), .018, 50, rocky(p, 'stone'))
def sphinx(p):
    ab = lambda P: np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); er = lambda P: .016 * noise(P, 9) + .008 * noise(P, 22)
    def plinth(P): return rbox(P, (0, .06, 0), (.46, .12, 1.10), .02) + groove(P[:, [2, 1, 0]], 9., .55) + er(P)
    def body(P):
        X = ab(P); d = blend(.12, ell(P, (0, .42, -.25), (.27, .27, .62)), ell(P, (0, .50, .22), (.25, .30, .28)), ell(X, (.20, .36, -.62), (.17, .25, .28))); d = blend(.05, d, rbox(X, (.20, .255, .62), (.085, .085, .42), .05)); d = blend(.04, d, ell(X, (.20, .27, 1.02), (.10, .10, .09))); d = blend(.05, d, cap(X, (.31, .24, -.60), (.31, .22, -.22), .075, .06))
        for i in (-1, 0, 1): d = smax(d, -cap(X, (.20 + i * .045, .33, 1.13), (.20 + i * .045, .20, 1.13), .012), .012)
        return blend(.03, d, cap(P, (.10, .22, -.95), (.34, .22, -.62), .035, .03)) + er(P)
    hd = A([0, .98, .36])
    def head(P):
        X = ab(P) - hd; d = blend(.05, ell(X, (0, .02, .02), (.125, .165, .135)), rbox(X, (0, -.07, .06), (.075, .065, .07), .04)); d = blend(.015, d, cap(X, (0, .03, .150), (0, -.035, .178), .013, .022)); d = smax(d, -ell(X, (.052, .028, .155), (.032, .018, .03)), .01); d = blend(.008, d, ell(X, (.050, .026, .128), (.026, .014, .016))); d = blend(.010, d, cap(X, (0, -.083, .140), (.030, -.080, .130), .011, .007)); d = blend(.01, d, cap(X, (0, -.13, .11), (0, -.24, .12), .024, .032)); return blend(.05, d, cap(X, (0, -.10, -.02), (0, -.36, -.06), .10, .15)) + er(P) * .5
    def nemes(P):
        X = ab(P) - hd; r = blend(.03, smax(ell(X, (0, .055, -.02), (.165, .175, .165)), .045 - X[:, 1] + .5 * np.maximum(-X[:, 2], -.02), .01), smax(rbox(X, (.165, -.10, -.03), (.062 , .20, .085), .03), X[:, 0] - .24, .01)); r = smin(r, rbox(X, (.135, -.27, .085), (.045, .16, .035), .02), .03); r = smin(r, cap(X, (0, .10, .150), (0, .19, .165), .020, .013), .01); return r + .007 * np.sin(X[:, 1] * 95) * (X[:, 2] < .14) + er(P) * .5
    def hp(t): k = p.value(t) + .06; c = tone(k, 'stone'); X = ab(t['P']) - hd; e = ((X[:, 0] - .052) / .026) ** 2 + ((X[:, 1] - .028) / .012) ** 2; c = mix(c, tone(k * 0 + .22, 'stone'), .7 * (X[:, 2] > .08) * np.exp(-((e - 1.2) / .5) ** 2)); return c
    def np_(t): k = p.value(t) + .04; X = ab(t['P']) - hd; s = np.sin(X[:, 1] * 95) > .1; w = sst(.40, .52, noise(t['P'], 7)); c = tone(k, 'stone'); c = mix(c, tone(k, 'blue'), .7 * w * s); return mix(c, tone(k + .06, 'gold'), .65 * w * ~s)
    sand_ = rocky(p, 'stone', 'dry', .02, .07, .35); p.solid(plinth, (-.5, -.07, -1.15), (.5, .2, 1.15), .024, 90, blocks(p, 'stone', 9., 9.)); p.solid(body, (-.45, .14, -1.05), (.45, .85, 1.15), .022, 620, sand_); p.solid(head, hd + [-.2, -.45, -.25], hd + [.2, .22, .23], .010, 420, hp, None, 1.5); p.solid(nemes, hd + [-.26, -.46, -.22], hd + [.26, .27, .22], .012, 380, np_, None, 1.4)
def hypostyle(p):
    cs = [(-.80, 0), (0, 0), (.80, 0)]
    def col(P, c, top): q = P - A([c[0], 0, c[1]]); r = np.hypot(q[:, 0], q[:, 2]); th = np.arctan2(q[:, 0], q[:, 2]); y = q[:, 1]; return smax((r - prof(y, [(.0, .27), (.09, .26), (.10, .19), (.18, .205), (.5, .20), (1.10, .175), (1.13, .19), (1.18, .175), (1.40, .30), (1.44, .31)]) - .008 * np.abs(np.sin(th * 4))) * .8, np.maximum(y - top - (.12 * noise(P, 5) if top < 1.4 else 0), -.05 - y), .012) + .008 * noise(P, 12)
    def cp(t):
        P = t['P']; k = p.value(t) + .02; c = tone(k, 'stone'); y = P[:, 1]; x = (P[:, 0] + .4) % .8 - .4; th = np.arctan2(x, P[:, 2]); w = sst(.32, .44, noise(P, 7)); s = th * 8 / pi; u = s % 1 - .5
        for a, b, cc in ((.28, .33, 'red'), (.35, .40, 'blue'), (.88, .93, 'blue'), (.95, 1.0, 'red'), (1.10, 1.165, 'gold')): c = mix(c, tone(k + .03, cc), .75 * w * (y > a) * (y < b))
        pet = (y > 1.18) * (y < 1.41) * (np.abs(u) < .42 * np.sqrt(np.clip(1 - ((y - 1.18) / .22) ** 2, 0, 1))); c = mix(c, tone(k + .03, 'aloe'), .8 * w * pet); g = (y > .46) * (y < .82); i = np.floor(s * 1.0) % 3; v = (y - .64) / .18; gl = np.where(i == 0, np.abs(np.hypot(u, v * .5) - .24) < .08, np.where(i == 1, (np.abs(u) < .10) & (np.abs(v) < .8), np.abs(v * .5 - .1 * np.sin(u * 18)) < .08)); return mix(c, tone(k - .20, 'stone'), .8 * g * (gl > 0))
    p.solid(lambda P: rbox(P, (0, .0, 0), (1.22, .08, .40), .02) + groove(P, 9., .6) + .010 * noise(P, 12), (-1.3, -.03, -.45), (1.3, .12, .45), .024, 90, rocky(p, 'stone', 'dry', 0, 0, .5))
    for i, c in enumerate(cs): top = 1.44 if i < 2 else .74; p.solid(lambda P, c=c, top=top: col(P, c, top), (c[0] - .34, .05, -.34), (c[0] + .34, top + .12, .34), .015, 330 if i < 2 else 170, cp)
    p.solid(lambda P: smax(np.minimum(rbox(P, (-.36, 1.56, 0), (.80, .13, .25), .015), cavetto(P + A([.36, 0, 0]), 1.68, 1.88, .78, .23, .10)), P[:, 0] - .30 - .12 * noise(P, 5), .02) + .008 * noise(P, 12), (-1.3, 1.4, -.38), (.55, 1.92, .38), .017, 230, lambda t: feathers(1.68, 1.88, 9.)(t, blocks(p, 'stone', 9., .8)(t), p.value(t))); p.solid(lambda P: facets(P, (.98, .08, .50), .22, 4, 10, .03, .8) + .01 * noise(P, 14), (.7, -.03, .2), (1.3, .32, .8), .02, 70, rocky(p, 'stone', 'dry', 0, 0, .4))
def aloe(p):
    g = R(12); bits = []
    for i in range(17):
        r = i / 17; a = i * 2.4; el = .30 + 1.0 * r; o = A([np.cos(a), 0, np.sin(a)]); d = o * np.cos(el) + A([0, np.sin(el), 0]); P, I, m = blade(o * .05 + [0, .03, 0], d, A([-np.sin(a), 0, np.cos(a)]), .62 * g.uniform(.85, 1.1) * (1 - .25 * r), .085, -.35, 3, .55, lambda u: (1 - u ** 2.2) * (.75 + .5 * u)); bits.append((P, I, [(q[0], q[1], i) for q in m]))
    def f(t): u, v, l = t['a'].T; k = p.value(t) * .55 + .16 + .22 * u + .14 * np.abs(v) + .05 * np.sin(l * 9); c = tone(k, 'aloe'); c = mix(c, tone(k + .1, 'clay'), .8 * sst(.80, .98, u) + .5 * (np.abs(v) > .86) * (np.sin(u * 70) > 0)); return c
    p.sheets(*join(bits), f, .5); fl = []
    for q in range(2):
        x = A([.04 * q, .1, .03]); d = nrm(A([.10 - .3 * q, 1, .12 * q])); P, I, m = blade(x, d, (1, 0, 0), .82 - .16 * q, .014, .05, 2, .2, lambda u: 1.); fl.append((P, I, [(k[0], k[1], 0) for k in m])); tip = P[-2]
        for j in range(12): an = j * 2.4; o = A([np.cos(an), -.55, np.sin(an)]); b = tip - d * .022 * j; s = A([-np.sin(an), 0, np.cos(an)]); fl.append(([b, b + o * .05 - s * .022, b + o * .11, b + o * .05 + s * .022], [(0, 1, 2), (0, 2, 3)], [(0, 0, 1), (.5, -1, 1), (1, 0, 1), (.5, 1, 1)]))
    p.sheets(*join(fl), lambda t: mix(tone(.5 + .2 * t['a'][:, 1], 'aloe'), tone(.45 + .4 * t['a'][:, 0], 'clay'), t['a'][:, 2] > .5), .4, lambda P, a: sst(.2, .9, P[:, 1]))
def jars(p):
    def jar(P, c, s, pr): q = (P - A([c[0], 0, c[1]])) / s; r = np.hypot(q[:, 0], q[:, 2]); return smax(np.abs(r - prof(q[:, 1], pr) + .016) * .8 - .016, np.maximum(q[:, 1] - pr[-1][0], .01 - q[:, 1]), .008) * s
    tall = [(0, .10), (.10, .17), (.42, .25), (.68, .22), (.82, .10), (.92, .09), (.98, .13)]; fat = [(0, .14), (.12, .24), (.32, .30), (.52, .24), (.60, .16), (.66, .19)]
    def fp(c, s, a, b, base):
        def f(t): q = (t['P'] - A([c[0], 0, c[1]])) / s; th = np.arctan2(q[:, 0], q[:, 2]); y = q[:, 1]; k = p.value(t) + .04; cc = tone(k, base); z = np.abs((y - a) / .06 - 1.1 * (np.abs((th * 5 / pi) % 1 - .5) * 4 - 1)) < .5; cc = mix(cc, tone(k, 'blue'), .85 * z); return mix(cc, tone(k, 'cloth'), .85 * ((np.abs(y - a - .13) < .018) | (np.abs(y - a + .13) < .018) | (np.abs(y - b) < .02)))
        return f
    for c, s, pr, a, b, base, n in (((0, 0), .85, tall, .42, .72, 'clay', 190), ((.42, .16), .62, fat, .32, .52, 'dry', 150), ((-.20, .36), .46, fat, .32, .52, 'clay', 120)): p.solid(lambda P, c=c, s=s, pr=pr: jar(P, c, s, pr), (c[0] - .3 * s - .03, -.01, c[1] - .3 * s - .03), (c[0] + .3 * s + .03, pr[-1][0] * s + .02, c[1] + .3 * s + .03), .012, n, fp(c, s, a, b, base))
# ================================================================ the market stall, one for each jungle shop
def stall(p):
    posts = [(x, z) for x in (-.92, .92) for z in (-.55, .55)]
    def wood(P): return np.min([*[cap(P, (x, -.05, z), (x, 1.20 + (.15 if z < 0 else 0), z), .045, .038) for x, z in posts], rbox(P, (0, .46, .36), (.90, .035, .24), .015), *[rbox(P, (x, .22, .52), (.13, .23, .025), .012) for x in (-.70, -.42, -.14, .14, .42, .70)], cap(P, (-.95, 1.19, .55), (.95, 1.19, .55), .03), cap(P, (-.95, 1.34, -.55), (.95, 1.34, -.55), .03)], 0) + .006 * noise(P * [1, .3, 1], 30)
    def top(P): u = P[:, 2] / .78; y = 1.42 - .11 * u - .10 * np.sin(np.clip((P[:, 0] + 1.08) / 2.16, 0, 1) * pi) * .6 + .035 * np.cos(P[:, 0] * 2 * pi / .72) ; d = np.abs(P[:, 1] - y) * .85 - .018; val = np.maximum(np.abs(P[:, 2] - .775) - .018, np.abs(P[:, 1] - 1.255) - .10 - .035 * np.abs(np.cos(P[:, 0] * pi / .27))); return smax(np.minimum(smax(d, np.abs(P[:, 2]) - .78, .01), val * .9), np.abs(P[:, 0]) - 1.08, .01)
    def stripes(t): P = t['P']; k = p.value(t) - .16 + .05 * (noise(P * [2, .4, .4], 30) - .5); s = np.floor(P[:, 0] / .27 + .5) % 2; c = mix(tone(k, 'cloth'), tone(k, 'gold'), s); return mix(c, tone(k, 'red'), .9 * ((np.abs(P[:, 2]) > .735) & (np.abs(P[:, 2]) < .755)))
    p.solid(wood, (-1.02, -.02, -.65), (1.02, 1.56, .65), .018, 620, lambda t: tone(p.value(t) + .18 * (noise(t['P'] * [.5, .3, 1], 30) - .5), 'bark')); p.solid(top, (-1.12, 1.08, -.82), (1.12, 1.62, .82), .018, 420, stripes)
    G_ = [('red', (-.62, .55, .36), .075, 0), ('gold', (-.42, .54, .30), .065, 0), ('red', (-.50, .53, .48), .055, 0), ('blue', (-.12, .60, .34), .07, 1), ('aloe', (.08, .59, .42), .06, 1), ('clay', (.30, .60, .32), .08, 1), ('gold', (.58, .53, .36), .10, 2)]
    for col, c, r, kind in G_:
        f = (lambda P, c=c, r=r: ell(P, c, (r, r * .9, r))) if kind == 0 else (lambda P, c=c, r=r: blend(.03, ell(P, c, (r, r * 1.2, r)), cap(P, A(c), A(c) + [0, r * 2.0, 0], r * .35, r * .42))) if kind == 1 else (lambda P, c=c, r=r: np.minimum(rbox(P, c, (r * 1.5, r * .45, r), .015), rbox(P, A(c) + [.02, r * .8, 0], (r * 1.2, r * .4, r * .85), .015)))
        p.solid(f, A(c) - 2.1 * r, A(c) + 2.4 * r, .012, 60, lambda t, col=col: tone(p.value(t) + .12, col))
    p.solid(lambda P: np.minimum(rbox(P, (.92, .20, .92), (.21, .20, .21), .02, Ry(.4)) + .012 * (np.abs((P[:, 1] / .13) % 1 - .5) < .06), rbox(P, (.66, .13, 1.02), (.13, .13, .13), .02, Ry(-.3))), (.4, -.02, .55), (1.3, .45, 1.3), .016, 110, lambda t: tone(p.value(t) + .14 * (noise(t['P'] * [.4, 2, .4], 24) - .5) - .2 * (np.abs((t['P'][:, 1] / .13) % 1 - .5) < .05), 'trunk'))
    def barrel(P): q = P - A([-.86, .26, .90]); r = np.hypot(q[:, 0], q[:, 2]); return smax(r - .19 * (1 - .9 * q[:, 1] ** 2) - .012 * (np.abs(np.abs(q[:, 1]) - .13) < .025), np.abs(q[:, 1]) - .26, .01)
    p.solid(barrel, (-1.1, -.02, .65), (-.6, .55, 1.15), .014, 130, lambda t: mix(tone(p.value(t) + .1 * np.sin(np.arctan2(t['P'][:, 0] + .86, t['P'][:, 2] - .9) * 14), 'trunk'), tone(p.value(t), 'aloe') * .7, np.abs(np.abs(t['P'][:, 1] - .26) - .13) < .025))

# ================================================================ along the river
def reed(p):
    "bulrushes: arching blades with a few brown heads standing over them"
    g = R(41); bits = []; sway = lambda P, a: sst(.1, 2., P[:, 1]) ** 1.3
    for i in range(20):
        a = i * 2.4; r = .30 * np.sqrt(g.random()); o = A([np.cos(a), 0, np.sin(a)]); L = g.uniform(1.1, 1.95); P, I, m = blade(o * r, nrm(o * g.uniform(.08, .34) + [0, 1, 0]), np.cross(o, [0, 1, 0]), L, .052, .55 * g.uniform(.4, 1.3), 3, .35, lambda u: (1 - u) ** .6 * (.65 + .6 * u)); bits.append((P, I, [(q[0], q[1], i) for q in m]))
    def f(t): u, v, l = t['a'].T; k = .16 + .50 * u + .07 * np.sin(l * 7) - .12 * np.exp(-(v / .2) ** 2) + .05 * v; return mix(tone(k, 'cypress'), tone(k + .06, 'turf'), sst(.35, 1., u + .25 * np.sin(l * 5)))
    p.sheets(*join(bits), f, .6, sway)
    for i, (x, z, h) in enumerate(((.05, .04, 1.72), (-.20, .10, 1.48), (.16, -.20, 1.56))):
        t = A([x * 1.5, h, z * 1.5]); b = A([x, 0, z]); e = b + (t - b) * .80
        p.solid(lambda P, b=b, t=t, e=e: np.minimum(cap(P, b, t + (t - b) * .06, .016, .010), cap(P, e, t, .052, .048)), np.minimum(b, t) - .09, np.maximum(b, t) + [.09, .2, .09], .018, 28, lambda q: mix(tone(p.value(q) + .05, 'turf'), tone(p.value(q) + .02, 'dates'), sst(1.10, 1.14, q['P'][:, 1])), sway)
def papyrus(p):
    "tall bare stems, each with a burst of fine rays on top"
    g = R(43); bits = []; rays = []; sway = lambda P, a: sst(.1, 2., P[:, 1]) ** 1.3
    for i in range(9):
        a = i * 2.4; r = .06 + .24 * np.sqrt(i / 9); o = A([np.cos(a), 0, np.sin(a)]); L = g.uniform(1.15, 1.75) * (1.05 - .25 * r); P, I, m = blade(o * r, nrm(o * g.uniform(.12, .38) + [0, 1, 0]), np.cross(o, [0, 1, 0]), L, .026, .18, 3, .5, lambda u: 1 - .4 * u); bits.append((P, I, [(q[0], q[1], i) for q in m])); top = P[-2]; ax = nrm(A(P[-2]) - A(P[-5]))
        n = 15
        for j in range(n):
            b = j * 2 * pi / n + i; q = nrm(np.cross(ax, [1, .1, .3])); w = np.cross(ax, q); d = nrm(ax * g.uniform(.25, .9) + (q * np.cos(b) + w * np.sin(b))); sd = nrm(np.cross(d, ax)); l = g.uniform(.30, .42); mid = top + d * l * .55; end = top + d * l - A([0, .10, 0]); rays.append(([top, mid - sd * .030, end, mid + sd * .030], [(0, 1, 2), (0, 2, 3)], [(0, 0, i), (.55, -1, i), (1, 0, i), (.55, 1, i)]))
    p.sheets(*join(bits), lambda t: tone(.20 + .38 * t['a'][:, 0] + .08 * t['a'][:, 1], 'palm'), .6, sway); p.sheets(*join(rays), lambda t: mix(tone(.30 + .45 * t['a'][:, 0] + .05 * np.sin(t['a'][:, 2] * 5), 'palm'), tone(.55 + .3 * t['a'][:, 0], 'dry'), .8 * sst(.6, 1., t['a'][:, 0])), .7, sway)
def lily(p):
    "pads lying on the water, a third of a unit up, and one open flower"
    g = R(47); bits = []; y = .33
    for i, (x, z, r) in enumerate(((0, 0, .50), (.72, .30, .38), (-.55, .52, .42), (.18, .86, .30), (-.62, -.36, .30))):
        n = 11; a0 = g.random() * 6; P = [(x, y, z)]; a = [(0, 0, i)]; I = []
        for j in range(n + 1): b = a0 + .22 + (2 * pi - .44) * j / n; P.append((x + r * np.cos(b), y + .035 + .012 * (j % 2), z + r * np.sin(b))); a.append((1, j, i))
        bits.append((P, [(0, j + 2, j + 1) for j in range(n)], a))
    p.sheets(*join(bits), lambda t: mix(tone(.30 + .30 * t['a'][:, 0] + .05 * np.sin(t['a'][:, 2] * 5) - .10 * (np.abs(t['a'][:, 1] % 1 - .5) > .42) * (t['a'][:, 0] > .1), 'palm'), tone(A([.5]), 'red'), .55 * sst(.90, 1., t['a'][:, 0])), .8)
    fl = []
    for k, (n, el, L) in enumerate(((8, .25, .30), (7, .75, .27), (5, 1.15, .20))):
        for j in range(n): b = j * 2 * pi / n + k * .4; o = A([np.cos(b), 0, np.sin(b)]); d = o * np.cos(el) + A([0, np.sin(el), 0]); s = A([-np.sin(b), 0, np.cos(b)]); c = A([.40, y + .05, -.12]); fl.append(([c, c + d * L * .5 - s * .075, c + d * L, c + d * L * .5 + s * .075], [(0, 1, 2), (0, 2, 3)], [(0, 0, k), (.5, -1, k), (1, 0, k), (.5, 1, k)]))
    p.sheets(*join(fl), lambda t: mix(tone(.60 + .30 * t['a'][:, 0], 'plain'), A([.93, .42, .58]), .75 * sst(.25, 1., t['a'][:, 0]) * (t['a'][:, 2] < 1.5)) * mix(A([[1., .86, .42]]), A([[1., 1., 1.]]), sst(.0, .35, t['a'][:, 0])), .8)

# ================================================================ brush: what heroes hide in. Thick, tall and bright at the tips, so a strip reads as one shape from above
def brush_greek(p):
    "meadow grass up to the chest, with a spike of asphodel"
    g = R(61); bits = []; sway = lambda P, a: sst(.1, 2., P[:, 1]) ** 1.2
    for i in range(20):
        a = i * 2.4; r = .62 * np.sqrt((i + .5) / 20); o = A([np.cos(a), 0, np.sin(a)]); L = g.uniform(1.55, 2.15) * (1.06 - .22 * r); P, I, m = blade(o * r, nrm(o * g.uniform(.22, .62) + [0, 1, 0]), nrm(np.cross(o, [0, 1, 0]) + g.normal(size=3) * .25), L, .17, 1.25 * g.uniform(.6, 1.3), 4, .38, lambda u: (1 - u) ** .62 * (.62 + .75 * u)); bits.append((P, I, [(q[0], q[1], i) for q in m]))
    def f(t): u, v, l = t['a'].T; k = .14 + .74 * u + .05 * np.sin(l * 7) - .11 * np.exp(-(v / .16) ** 2) + .07 * v; return tone(k, 'meadow')
    p.sheets(*join(bits), f, .62, sway); fl = []
    for j, (x, z, h) in enumerate(((.18, .12, 1.95),)):
        P, I, m = blade((x, .4, z), nrm(A([x * .25, 1, z * .25])), (1, 0, 0), h - .4, .018, .08, 2, .2, lambda u: 1.); fl.append((P, I, [(q[0], q[1], 0) for q in m])); tip = A(P[-2])
        for q in range(9): an = q * 2.4; o = A([np.cos(an), .45, np.sin(an)]); b = tip - A([0, .055 * q, 0]); s = A([-np.sin(an), 0, np.cos(an)]); w = .055 + .006 * q; fl.append(([b, b + o * w - s * w * .7, b + o * w * 2.1, b + o * w + s * w * .7], [(0, 1, 2), (0, 2, 3)], [(0, 0, 1), (.5, -1, 1), (1, 0, 1), (.5, 1, 1)]))
    p.sheets(*join(fl), lambda t: mix(tone(.55 + .1 * t['a'][:, 1], 'turf'), tone(.58 + .36 * t['a'][:, 0], 'plain') * [1., .95, .97], t['a'][:, 2] > .5), .7, sway)
def brush_desert(p):
    "papyrus and halfa grass: a thicket of blades under round green heads with straw tips"
    g = R(67); bits = []; rays = []; sway = lambda P, a: sst(.1, 2., P[:, 1]) ** 1.2
    for i in range(14):
        a = i * 2.4; r = .62 * np.sqrt((i + .5) / 14); o = A([np.cos(a), 0, np.sin(a)]); L = g.uniform(1.25, 1.75); P, I, m = blade(o * r, nrm(o * g.uniform(.15, .5) + [0, 1, 0]), nrm(np.cross(o, [0, 1, 0]) + g.normal(size=3) * .25), L, .11, .9 * g.uniform(.6, 1.3), 3, .38, lambda u: (1 - u) ** .62 * (.62 + .75 * u)); bits.append((P, I, [(q[0], q[1], i) for q in m]))
    for i in range(7):
        a = i * 2.4 + 1; r = .50 * np.sqrt(i / 7); o = A([np.cos(a), 0, np.sin(a)]); L = g.uniform(1.5, 1.95) * (1.05 - .2 * r); P, I, m = blade(o * r, nrm(o * g.uniform(.1, .3) + [0, 1, 0]), np.cross(o, [0, 1, 0]), L, .030, .12, 2, .5, lambda u: 1 - .3 * u); bits.append((P, I, [(q[0], q[1], i + 20) for q in m])); top = A(P[-2]); ax = nrm(top - A(P[-5])); q = nrm(np.cross(ax, [1, .1, .3])); w = np.cross(ax, q)
        for j in range(11): b = j * 2 * pi / 11 + i; d = nrm(ax * g.uniform(.15, .7) + q * np.cos(b) + w * np.sin(b)); sd = nrm(np.cross(d, ax)); l = g.uniform(.36, .48); mid = top + d * l * .55; rays.append(([top, mid - sd * .055, top + d * l - A([0, .14, 0]), mid + sd * .055], [(0, 1, 2), (0, 2, 3)], [(0, 0, i), (.55, -1, i), (1, 0, i), (.55, 1, i)]))
    def f(t): u, v, l = t['a'].T; k = .10 + .62 * u + .05 * np.sin(l * 7) - .11 * np.exp(-(v / .16) ** 2) + .07 * v; return mix(tone(k, 'palm'), tone(k + .06, 'dry'), .8 * sst(.45, 1.05, u + .15 * np.sin(l * 5)) * (l < 19))
    p.sheets(*join(bits), f, .62, sway); p.sheets(*join(rays), lambda t: mix(tone(.34 + .46 * t['a'][:, 0] + .05 * np.sin(t['a'][:, 2] * 5) + .05 * t['a'][:, 1], 'palm'), tone(.62 + .3 * t['a'][:, 0], 'dry'), .85 * sst(.62, 1., t['a'][:, 0])), .75, sway)

LIST = dict(olive=(olive, 768), cypress=(cypress, 512), rock_lime_a=(limerock(31, [((0, .30, 0), .62, .95), ((.52, .14, .30), .36, .8), ((-.50, .12, .26), .32, .8)]), 512, 340), rock_lime_b=(limerock(47, [((.05, .55, 0), .52, 1.5), ((-.42, .30, .10), .42, 1.2), ((.46, .22, .18), .38, .9)]), 512, 460), stone_lime=(limerock(66, [((0, .10, 0), .55, .75)], .4, 10), 256, 60), column=(column, 512), temple=(temple, 1024),
    lavender=(lambda p: cushion(p, 'olive', 'lavender', 21, 130, 54), 512), broom=(lambda p: cushion(p, 'turf', 'broom', 22, 190, 0, 'broom'), 512), thyme=(lambda p: cushion(p, 'olive', 'red', 23, 180, 0), 256), tuft=(tuft, 128), bloom=(bloom, 128), wall_greek=(wall_greek, 512), gate_greek=(gate_greek, 768),
    palm=(palm, 768), palm_twin=(palm_twin, 768), rock_sand_a=(sandrock(12, [((0, .30, 0), .62, .9), ((.55, .12, .22), .36, .7), ((-.48, .10, .30), .30, .7)]), 512, 420), rock_sand_b=(sandrock(25, [((0, .62, 0), .48, 1.7), ((.42, .26, .12), .40, 1.0), ((-.40, .18, .16), .36, .8)]), 512, 460), stone_sand=(sandrock(38, [((0, .10, 0), .55, .7)]), 256, 60), obelisk=(obelisk, 512), sphinx=(sphinx, 1024), hypostyle=(hypostyle, 1024), aloe=(aloe, 256), jars=(jars, 512), wall_desert=(wall_desert, 512), gate_desert=(gate_desert, 768), stall=(stall, 1024), reed=(reed, 256), papyrus=(papyrus, 256), lily=(lily, 256), brush_greek=(brush_greek, 256), brush_desert=(brush_desert, 256))
def one(a):
    n, folder = a; f, size, *tris = LIST[n]; p = Prop(n, size); p.tris = tris[0] if tris else 0
    try: f(p); p.save(folder)
    except Exception: import traceback; print(n, traceback.format_exc()[-900:], flush=True)
if __name__ == '__main__':
    from multiprocessing import Pool
    names = sys.argv[2:] or list(LIST)
    with Pool(4, maxtasksperchild=1) as P: P.map(one, [(n, sys.argv[1]) for n in names], 1)
