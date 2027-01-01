"""Leshy, the forest's own healer: a stag's skull under a hood of moss, an open cage of ribs with a light in it, roots for feet, and mushrooms
wherever there is room.   python leshy.py out.pkl [final]

The idea comes from a Polish statue of Leszy that Adam chose: antlers, a skull in a hood, very long claws, legs that end in roots. The bones
and the fungus come from the game's own description. Heal and poison share one light, the pale green of glowing wood."""
from common import *
S = dict(hand=1.42, head=1.32, leg=1.04, wide=.94, arm=1.27, sunk=.09, ahead=.12, tris=.69)

def turnm(y, p, r):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_euler('YXZ', [y, p, r]).as_matrix()
def tube(P, c, r):
    "a rounded tube along a curve; r: [(share of its length, radius)]"
    T, O, D = along(P, c); return np.sqrt((O * O).sum(1)) - prof(T, r)
def up_to(n):
    n = nrm(A(n, float)); x = nrm(np.cross(n, A([.13, .2, 1.]))); return np.stack([x, n, np.cross(x, n)], 1)

def growing(K):
    "gives a kit its mushrooms"
    add, value = K.add, K.value
    # ------------------------------------------------------------ mushrooms: (foot, way up, stem, cap radius, cap height)
    def shrooms(name, L, tris, w, h=.0052, res=1.1):
        L = [(A(b, float), up_to(n), s, R, hc) for b, n, s, R, hc in L]
        def each(P, i):
            b, M, s, R, hc = L[i]; q = (P - b) @ M; r = np.hypot(q[:, 0], q[:, 2]); y = q[:, 1] - s; a = np.arctan2(q[:, 0], q[:, 2]); dome = ell(np.stack([r, y, 0 * y], 1), (0, -.12 * hc, 0), (R, hc * 1.12, R))
            lip = np.exp(-((r - R * .97) / (.10 * R)) ** 2); under = .50 * hc * (1 - (r / R) ** 2) - .10 * hc + .035 * R * np.abs(np.sin(a * 13)) * sst(.25, .5, r / R) * sst(1., .85, r / R); g = smax(dome - .06 * R * lip, under - y, .10 * R); st = cap(q, (0, -.02, 0), (0, s + .3 * hc, 0), .30 * R, .17 * R); return g, smin(g, st, .05 * R), r / R, y / hc, a
        def f(P): return np.min([each(P, i)[1] for i in range(len(L))], 0)
        def paint(t):
            best = np.full(len(t['P']), 9.); out = np.zeros((len(best), 3)); k = value(t)
            G = [each(t['P'], i) for i in range(len(L))]; A_ = np.stack([g[1] for g in G]); i = A_.argmin(0); pick = lambda j: np.choose(i, [g[j] for g in G]); g, r, y, a = pick(0), pick(2), pick(3), pick(4); up = np.einsum('ij,ij->i', t['N'], np.stack([l[1][:, 1] for l in L])[i]); capm = sst(.006, .002, g); top = capm * sst(-.05, .15, up)
            n = np.floor(i * 1.7) + 5; spots = np.zeros(len(r))
            for rr, m, sz in ((0., 1, .17), (.40, 5, .12), (.68, 9, .10), (.88, 13, .06)):
                q = (a / (2 * pi) * m + i * .37 + rr * 3) % 1 - .5; spots = np.maximum(spots, sst(sz, sz * .72, np.hypot(r - rr, q * 2 * pi / m * max(rr, .0) if m > 1 else 0 * q)))
            c = tone(k - .02, 'bone'); gl = capm * (1 - top); c = mix(c, tone(k * .7 + .34, 'spirit'), gl); glow(c, .75 * gl * (.5 + .5 * np.abs(np.sin(a * 13)))); col = tone(k + .06 - .10 * sst(.3, .95, r), 'cap'); col = mix(col, tone(k + .16, 'cap'), sst(.90, .99, r)); col = mix(col, tone(k * .6 + .46, 'spirit'), spots); c = mix(c, col, top); glow(c, .55 * spots * top); return c
        bs = A([l[0] for l in L]); tp = A([l[0] + l[1][:, 1] * (l[2]) for l in L]); R = max(l[3] for l in L) * 1.15; q = np.concatenate([bs - .02, bs + .02, tp - R, tp + R]); add(name, f, q.min(0), q.max(0), tris, w, paint, h=h, res=res, stuff={'bone': 'hide'})
    return shrooms

def build():
    def own(J, HC):
        b = [('Jaw', 'Head', HC + A([0, -.035, -.01]) * S['head']), ('Cape', 'Chest', J['chest'] + A([0, .16, -.20])), ('CapeTip', 'Cape', J['chest'] + A([0, -.20, -.27])), ('TailL', 'Hips', J['hips'] + A([.10, .0, -.10])), ('TailR', 'Hips', J['hips'] + A([-.10, .0, -.10]))]
        for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); w = J['wrist'] * m; b.append(('Claw' + s, 'Hand.' + s, w + nrm(w - J['elbow'] * m) * .078 * S['hand']))
        return b
    K = kit(S, own); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    def sec(P, f=.80): return np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f)
    def bonep(k0=.05, moss=.0, tip=None):
        def f(t):
            k = value(t) + k0; c = tone(k, 'bone'); c = mix(c, tone(k - .20, 'bark'), .55 * sst(.35, .05, t['ao']))
            if tip: c = mix(c, tone(k - .12, 'bark'), tip(t['P']))
            return mix(c, tone(k + .04, 'lichen'), moss * sst(.54, .64, noise(t['P'], 19)) * sst(-.2, .5, t['N'][:, 1])) if moss else c
        return f
    def barkp(k0=0., moss=.5):
        def f(t): k = value(t) + k0; return mix(tone(k, 'bark'), tone(k + .05, 'lichen'), moss * sst(.53, .62, noise(t['P'] + 2, 15)) * sst(-.1, .6, t['N'][:, 1]))
        return f
    shrooms = growing(K)
    # brackets: half rounds that grow in steps out of a limb, banded from rust to cream: (place, outward, radius)
    def shelves(name, L, tris, w, h=.005):
        L = [(A(c, float), nrm(A(n, float)), R) for c, n, R in L]
        def each(P, i):
            c, n, R = L[i]; u = nrm(A([0, 1., 0]) - n * n[1]); s = np.cross(n, u); q = P - c; x, y, z = q @ n, q @ u - .10 * (q @ n), q @ s; a = np.arctan2(z, x); r = np.hypot(x, z * .88) / (R * (1 + .05 * np.sin(a * 5 + i * 2))); return smax(np.hypot(r - 0, 0) * R - R, np.abs(y - .012 * np.sin(a * 4 + i) * r) - (.20 * R * (1.15 - r) + .05 * R), .010), r, y
        def f(P): return np.min([each(P, i)[0] for i in range(len(L))], 0)
        def paint(t):
            G = [each(t['P'], i) for i in range(len(L))]; i = np.stack([g[0] for g in G]).argmin(0); r, y = np.choose(i, [g[1] for g in G]), np.choose(i, [g[2] for g in G]); k = value(t); b = r * 5.2 + .25 * (noise(t['P'], 40) - .5); c = tone(k - .12, 'leather'); c = mix(c, tone(k, 'yellow') * [.95, .80, .70], sst(.25, .45, np.sin(b * 2 * pi * .5) * .5 + .5) * .75); c = mix(c, tone(k + .10, 'cap'), .55 * np.exp(-((r - .74) / .05) ** 2)); c = mix(c, tone(k + .14, 'bone'), sst(.84, .92, r)); un = sst(.2, -.3, t['N'][:, 1]); return mix(c, tone(k + .02, 'bone'), un)
        q = A([l[0] for l in L]); m = max(l[2] for l in L) * 1.12; add(name, f, q.min(0) - m, q.max(0) + m, tris, w, paint, h=h, stuff={'yellow': 'hide', 'leather': 'hide', 'bone': 'hide'})
    # ------------------------------------------------------------ trunk: twisted roots round a hollow chest
    tp = [(.93 + dy, .130), (1.00 + dy, .135), (1.09 + dy, .098), (1.17 + dy, .112), (1.28 + dy, .158), (1.40 + dy, .178), (1.49 + dy, .168), (1.56 + dy, .115), (1.61 + dy, .07)]
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.30 + dy, 1.16 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.16 + dy, 1.30 + dy, P[:, 1]))
    cav = A([0, 1.335 + dy, .085])
    def trunk(P):
        th, r = sec(P); y = P[:, 1]; w = th * 4 + 9 * (y - 1.) + .7 * np.sin(y * 17); d = (r - prof(y, tp) + .020 - .024 * np.abs(np.sin(w)) ** .7 - .007 * np.sin(th * 11 - y * 30)) * .72; d = smax(d, np.maximum(y - 1.60 - dy, .92 + dy - y), .02)
        d = smax(d, -ell(P, cav, (.140, .150, .150)), .022); sp = np.hypot(P[:, 0], P[:, 2] + .100) - .034 - .009 * np.cos((y - 1.) / .050 * 2 * pi); return blend(.02, d, smax(sp, np.maximum(y - 1.52 - dy, 1.0 + dy - y), .01))
    def trunkp(t): c = barkp(.0, .5)(t); q = np.exp(-(ell(t['P'], cav + [0, -.01, -.06], (.10, .11, .07)) / .05).clip(0) ** 2); k = value(t); return mix(c, tone(k * .5 + .22, 'spirit'), .42 * q * (t['P'][:, 2] > -.10))
    add('trunk', trunk, (-.24, .90 + dy, -.22), (.24, 1.62 + dy, .21), 1250, wT, trunkp, h=.0058)
    def rib(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = np.full(len(P), 9.); ph = np.linspace(pi * .96, .17, 12)
        for i in range(6):
            y0 = 1.490 + dy - .058 * i; R = prof(A([y0 - .03]), tp)[0] + .014; e = .17 + (.05 * max(i - 3, 0)) ** .8; p = np.linspace(pi * .97, e, 11); u = np.cos(p); c = np.stack([R * np.sin(p), y0 - .038 * (1 + u) + .030 * sst(.72, 1., u), R * .80 * u + .012 * sst(0, 1, u)], 1); d = np.minimum(d, tube(X, c, [(0, .012), (.35, .0165), (.75, .0150), (1, .0105)]) )
        st = blend(.012, rbox(P, (0, 1.370 + dy, .158), (.020, .085, .011), .009), ell(P, (0, 1.455 + dy, .150), (.032, .022, .016)), cap(P, (0, 1.28 + dy, .158), (0, 1.235 + dy, .146), .013, .006)); coll = cap(X, (.018, 1.487 + dy, .140), (.170, 1.535 + dy, .060), .016, .014); return blend(.007, d, st, smin(coll, cap(X, (.170, 1.535 + dy, .06), (.235, 1.545 + dy, .0), .014, .017), .01)) + .0022 * np.sin(P[:, 0] * 130) * np.sin(P[:, 1] * 60)
    add('ribs', rib, (-.27, 1.12 + dy, -.20), (.27, 1.60 + dy, .20), 2500, wT, bonep(.06, .35), h=.0046, res=1.15)
    hb = [(A([.000, 1.325, .020]), .062), (A([.046, 1.290, .035]), .038), (A([-.048, 1.300, .030]), .042), (A([.012, 1.260, .045]), .034), (A([-.030, 1.372, .025]), .036), (A([.040, 1.365, .020]), .034)]
    add('heart', lambda P: blend(.016, *[ell(P, c + [0, dy, 0], (r, r * 1.1, r)) for c, r in hb]), (-.11, 1.20 + dy, -.06), (.11, 1.43 + dy, .10), 420, wT, lambda t: (lambda k, v: glow(mix(tone(.48 + .5 * k, 'spirit'), tone(.25 + .3 * k, 'spirit'), v), 1 - .5 * v))(value(t), sst(.0, -.35, t['cv'])), h=.006, res=.8)
    # ------------------------------------------------------------ belt, a small skull, and strips of bark hanging from it
    def belt(P):
        th, r = sec(P); y = P[:, 1] - 1.035 - dy + .014 * np.cos(th); d = np.full(len(P), 9.)
        for f in (0, 2 * pi / 3, 4 * pi / 3): w = th * 8 + f; d = np.minimum(d, np.hypot(r - .172 - .013 * np.cos(w), y - .021 * np.sin(w)) - .0185)
        return d * .85
    add('belt', belt, (-.24, .96 + dy, -.20), (.24, 1.11 + dy, .20), 900, Wt(Hips=.75, Spine=.25), lambda t: tone(value(t) + .10 + .06 * np.sin(np.arctan2(t['P'][:, 0], t['P'][:, 2]) * 60), 'yellow') * [.78, .66, .62], h=.0052, stuff={'yellow': 'bark'})
    bk = A([0, 1.020 + dy, .172])
    def fox(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); q = X - bk; d = blend(.018, ell(q, (0, .012, 0), (.044, .038, .034)), cap(q, (0, -.005, .018), (0, -.055, .040), .024, .011)); d = blend(.008, d, cap(q, (.030, .000, .012), (.036, -.022, .002), .010, .008)); d = smax(d, -ell(q, (.020, .004, .034), (.0125, .0135, .016)), .004); d = smax(d, -ell(q, (.0, -.050, .052), (.005, .009, .008)), .003)
        return np.minimum(d, np.minimum(cap(q, (.012, -.055, .040), (.012, -.073, .044), .0052, .0015), cap(q, (.026, .040, -.005), (.050, .072, -.012), .010, .002)))
    add('fox', fox, bk - [.08, .10, .06], bk + [.08, .10, .08], 620, Wt(Hips=1), bonep(.05), h=.0036, res=1.3)
    hem = J['knee'][1] + .03; sk = [(hem - .12, .300), (hem + .1, .262), (.88 + dy, .218), (.97 + dy, .180), (1.04 + dy, .160)]; N_ = 13; rl = np.random.default_rng(5).uniform(0, 1, N_)
    def strip(P): th, r = sec(P, .84); y = P[:, 1]; u = (th / (2 * pi) * N_ + .5 + .35 * np.sin((1. - y) * 5)) % N_; i = np.floor(u).astype(int) % N_; f = u - np.floor(u) - .5; v = np.clip((1.02 + dy - y) / (1.02 + dy - hem), 0, 1.5); return th, r, y, f, v, 1.02 + dy - (1.02 + dy - hem) * (.72 + .42 * rl[i]), i
    def skirt(P):
        th, r, y, f, v, end, i = strip(P); R = prof(y, sk) + .020 * np.cos(f * 2 * pi) * sst(0, .4, v) + .012 * np.where(i % 2, 1, -1) * sst(0, .3, v); half = .47 - .17 * sst(.05, .45, v) - .30 * sst(.20, .0, y - end); d = smax(np.abs(r - R) * .7 - .0085, (np.abs(f) - half) * 2 * pi * r / N_ * .8, .006); return smax(d, np.maximum(end - .01 - y, y - 1.045 - dy), .006)
    def wing(x): return lambda P: 1.5 * sst(.02, .45, strip(P)[4]) * sst(-.04, .06, P[:, 0] * x) * sst(-.10, .05, P[:, 2])
    def tail(x): return lambda P: sst(.02, .45, strip(P)[4]) * sst(-.04, .06, P[:, 0] * x) * sst(.05, -.10, P[:, 2])
    def skirtp(t): th, r, y, f, v, end, i = strip(t['P']); k = value(t); c = tone(k - .02, 'bark'); c = mix(c, tone(k + .02, 'lichen'), sst(.34, .06, y - end + .05 * (noise(t['P'], 30) - .5))); e = sst(.26, .33, np.abs(f)) * sst(.1, .4, v); c = mix(c, tone(k + .12, 'bark'), .6 * e); return mix(c, tone(k + .05, 'bark'), .8 * sst(.05, .02, np.abs(f)))
    add('skirt', skirt, (-.34, hem - .14, -.30), (.34, 1.05 + dy, .30), 1800, Wt(Hips=lambda P: 1 - .85 * sst(.02, .45, strip(P)[4]), Thigh_L=wing(1), Thigh_R=wing(-1), TailL=tail(1), TailR=tail(-1)), skirtp, h=.0068, res=.9)
    # ------------------------------------------------------------ the skull
    def Q(P): X = (P - HC) / hk; X[:, 0] = np.abs(X[:, 0]); return X
    oc, on = A([.071, .022, .062]), nrm(A([.80, .22, .56])); molars = curve([(.040, -.052, .072), (.033, -.078, .150), (.022, -.104, .232)], 9)
    def skull(P):
        q = Q(P); d = blend(.040, ell(q, (0, .045, -.040), (.086, .080, .105)), ell(q, (0, .048, .045), (.070, .044, .066))); mz = blend(.030, cap(q * [1.12, 1, 1], (0, .018, .070), (0, -.040, .200), .056, .038), cap(q * [1.1, 1, 1], (0, -.040, .200), (0, -.082, .300), .037, .024), cap(q, (.030, -.030, .080), (.018, -.085, .240), .030, .017)); d = blend(.030, d, mz)
        d = blend(.010, d, ring(q, oc, on, .0365, .0105)); d = blend(.012, d, cap(q, (.082, -.014, .070), (.088, -.020, -.015), .012, .011)); d = smax(d, -ell(q, (.098, .032, -.030), (.020, .034, .038)), .010); d = smax(d, -ell(q - on * .012, oc, (.0300, .0300, .0340)), .006)
        d = smax(d, -ell(q, (0, -.046, .285), (.0185, .018, .060), turnm(0, .36, 0)), .006); d = smax(d, -ell(q, (.046, -.012, .122), (.008, .010, .030), turnm(-.2, .35, 0)), .005); d = smin(d, cap(q, (0, .050, .100), (0, -.018, .215), .010, .005), .016)   # ridge of the nose
        T, O, D = along(q, molars); d = smin(d, np.sqrt((O * O).sum(1)) - .0120 - .0035 * np.cos(T * 2 * pi * 6.5), .004); d = smin(d, cap(q, (.010, -.095, .305), (.0155, -.122, .328), .0105, .0050), .008); return blend(.014, d, ell(q, (.046, .104, -.032), (.030, .030, .030))) * hk
    def skullp(t):
        q = Q(t['P']); c = bonep(.09, .30)(t); k = value(t); y = q[:, 1]; z = q[:, 2]; hole = sst(.036, .026, np.linalg.norm(q - oc - on * .004, axis=1)); c = mix(c, tone(k * .35 + .02, 'bark'), hole); ho = sst(1.10, .9, np.linalg.norm((q - [0, -.046, .285]) @ turnm(0, .36, 0) / [.0185, .018, .060], axis=1)); c = mix(c, tone(k * .35, 'bark'), ho)
        sx = (t['P'][:, 0] - HC[0]) / hk; cr = sst(.0030, .0010, np.abs(sx - .0030 * np.sin(z * 260) - .0018 * np.sin(z * 610))) * (z < .17) * (y > .0); hair = sst(.022, .006, np.abs(noise(t['P'], 13) - .5)) * sst(.55, .68, noise(t['P'] + 7, 9)); c = mix(c, c * [.52, .38, .40], .8 * np.maximum(cr, hair)); th_ = sst(-.012, -.020, y - np.interp(z, [.07, .15, .235], [-.052, -.078, -.104])) * (z > .06) * (z < .25); return mix(c, tone(k + .18, 'bone'), .6 * th_)
    add('skull', skull, H(-.13, -.15, -.17), H(.13, .15, .36), 2200, Wt(Head=1), skullp, h=.0036, res=1.9)
    low = curve([(.050, -.100, .060), (.038, -.120, .130), (.022, -.136, .205)], 8)
    def jaw(P):
        q = Q(P); d = blend(.018, cap(q, (.078, -.030, -.012), (.064, -.118, .022), .012, .017), cap(q, (.064, -.118, .022), (.030, -.148, .170), .0165, .0135), cap(q, (.030, -.148, .170), (.006, -.160, .285), .0135, .0115)); T, O, D = along(q, low); d = smin(d, np.sqrt((O * O).sum(1)) - .0100 - .003 * np.cos(T * 2 * pi * 5.5), .004); return smin(d, cap(q, (.007, -.155, .285), (.0095, -.132, .312), .0085, .004), .006) * hk
    add('jaw', jaw, H(-.11, -.19, -.05), H(.11, .0, .34), 900, Wt(Jaw=1), bonep(.05, .30), h=.0038, res=1.5)
    add('eyes', lambda P: ell(Q(P), oc - on * .013, (.0155, .0155, .0155)) * hk, H(-.10, -.01, .02), H(.10, .05, .09), 160, Wt(Head=1), lambda t: glow(tone(.40 + .45 * sst(.017, .0, np.linalg.norm(Q(t['P']) - oc - on * .004, axis=1)), 'spirit'), np.ones(len(t['P']))), h=.0032, res=1.6)
    # ------------------------------------------------------------ antlers, a little different on each side
    HA = {1: [([(.048, .105, -.035), (.13, .195, -.11), (.27, .275, -.17), (.43, .350, -.13), (.55, .445, -.03), (.60, .560, .06)], .0285, .010), ([(.085, .155, -.070), (.125, .200, .030), (.120, .290, .120)], .018, .004), ([(.19, .235, -.14), (.240, .300, -.05), (.240, .410, .03)], .017, .004), ([(.33, .305, -.165), (.365, .410, -.20), (.350, .530, -.18)], .016, .004), ([(.45, .360, -.12), (.540, .400, -.20), (.610, .500, -.24)], .014, .004), ([(.53, .430, -.05), (.505, .530, -.05), (.460, .630, -.01)], .013, .004), ([(.58, .505, .01), (.660, .545, .03), (.720, .640, .05)], .012, .0035)],
          -1: [([(.048, .105, -.035), (.14, .190, -.10), (.28, .255, -.15), (.42, .345, -.15), (.53, .460, -.07), (.57, .590, .02)], .0285, .010), ([(.088, .155, -.065), (.140, .195, .035), (.150, .280, .130)], .018, .004), ([(.20, .225, -.13), (.255, .285, -.03), (.270, .385, .05)], .017, .004), ([(.31, .275, -.155), (.330, .385, -.21), (.300, .500, -.21)], .016, .004), ([(.46, .380, -.13), (.560, .405, -.19), (.650, .490, -.21)], .014, .004), ([(.50, .425, -.09), (.460, .530, -.10), (.410, .610, -.06)], .013, .004), ([(.55, .530, -.02), (.620, .590, .02), (.660, .690, .05)], .012, .0035)]}
    for s, x in (('L', 1), ('R', -1)):
        cs = [(curve([H(*(A([.048 * x, .105, -.035]) + .90 * A([(a - .048) * x, b - .105, c + .035]))) for a, b, c in p], 13 if len(p) > 3 else 7), r0 * hk, r1 * hk) for p, r0, r1 in HA[x]]; main = cs[0][0]
        def ant(P, cs=cs, main=main):
            d = np.full(len(P), 9.)
            for i, (c, r0, r1) in enumerate(cs): T, O, D = along(P, c); d = blend(.014, d, np.sqrt((O * O).sum(1)) - (r0 + (r1 - r0) * T ** (.8 if i else 1.)) * (1 + .07 * np.sin(np.arctan2(O[:, 1], O[:, 0] + O[:, 2]) * 5 + 9 * T)))
            a = main[0]; n = nrm(main[1] - main[0]); q = P - a - n * .012; h = q @ n; r = np.linalg.norm(q - h[:, None] * n, axis=1); return blend(.008, d, np.hypot(r - .034 * hk, h) - .0125 * hk - .003 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 9))
        def antp(t, cs=cs):
            k = value(t) + .04; best = np.full(len(k), 9.); tip = np.zeros(len(k))
            for i, (c, r0, r1) in enumerate(cs): T, O, D = along(t['P'], c); d = (O * O).sum(1); w = d < best; best[w] = d[w]; tip[w] = (T if i else .55 * T)[w]
            g = np.linalg.norm(t['P'] - H(0, .05, -.03), axis=1); c = mix(tone(k - .10, 'bark'), tone(k + .05, 'bone'), sst(.02, .62, tip + .45 * (g - .12))); m = sst(.50, .60, noise(t['P'] + 1, 16)) * sst(-.1, .5, t['N'][:, 1]) * sst(.62, .30, g); return mix(c, tone(k + .05, 'lichen'), .85 * m)
        lo, hi = around(np.concatenate([c for c, _, _ in cs]), .045); add('antler' + s, ant, lo, hi, 1650, Wt(Head=1), antp, h=.0056, res=.95)
        # beard moss hanging from the beam
        hang = [(main[int(12 * u)], l, w) for u, l, w in ((.34, .17, .020), (.47, .11, .015), (.63, .15, .018), (.80, .09, .013))]
        def beard(P, hang=hang):
            d = np.full(len(P), 9.)
            for i, (a, l, w) in enumerate(hang): v = (a[1] - P[:, 1]) / l; r = np.hypot(P[:, 0] - a[0] - .010 * np.sin(v * 5 + i), P[:, 2] - a[2] - .008 * np.sin(v * 4 + 2 * i)); th = np.arctan2(P[:, 0] - a[0], P[:, 2] - a[2]); d = np.minimum(d, smax((r - w * prof(v, [(-.15, .9), (.1, 1.25), (.6, .8), (1., .12)]) * (1 + .22 * np.sin(th * 4 + v * 9))) * .7, np.maximum(-.12 - v, v - 1) * l, .005))
            return d
        q = A([a for a, _, _ in hang]); add('beard' + s, beard, q.min(0) - [.04, .19, .04], q.max(0) + [.04, .03, .04], 520, Wt(Head=1), lambda t: tone(value(t) + .10 + .07 * np.sin(t['P'][:, 1] * 160 + 9 * noise(t['P'], 30)), 'lichen'), h=.0056)
    # ------------------------------------------------------------ hood and mantle
    def hoodq(P): q = (P - HC) / hk; return q
    def hood(P):
        q = hoodq(P); th = np.arctan2(q[:, 0], q[:, 1] + .02); d = blend(.06, ell(q, (0, .030, -.055), (.128, .128, .140)), cap(q, (0, -.050, -.075), (0, -.190, -.085), .128, .165), cap(q, (0, .075, -.120), (0, .060, -.225), .075, .018)); fold = .0055 * np.sin(np.arctan2(q[:, 0], -q[:, 2] - .02) * 9 + 5 * q[:, 1] + 12 * np.abs(q[:, 0])) * sst(.05, -.10, q[:, 1]); d = d - fold
        face = q[:, 2] - .022 - .42 * np.maximum(q[:, 1] - .03, 0) - .010 * np.sin(th * 9) - .006 * np.sin(th * 21 + 1) + .30 * np.maximum(-.10 - q[:, 1], 0); rim = .007 * np.exp(-((face + .014) / .012) ** 2); return smax(smax(np.abs(d + .010) - .0095 - rim, face, .008), -.235 - q[:, 1], .01) * hk
    def hoodp(t): q = hoodq(t['P']); k = value(t); th = np.arctan2(q[:, 0], q[:, 1] + .02); inn = sst(.0, -.4, np.einsum('ij,ij->i', t['N'], nrm(q - [0, -.02, -.06]))); c = tone(k + .0, 'lichen'); c = mix(c, tone(k - .22, 'bark'), inn); face = q[:, 2] - .022 - .42 * np.maximum(q[:, 1] - .03, 0) - .010 * np.sin(th * 9) - .006 * np.sin(th * 21 + 1) + .30 * np.maximum(-.10 - q[:, 1], 0); return mix(c, tone(k + .16, 'lichen'), .8 * sst(-.026, -.016, face) * (1 - inn))
    add('hood', hood, H(-.20, -.25, -.28), H(.20, .19, .12), 1400, Wt(Head=lambda P: sst(-.17, -.07, (P[:, 1] - HC[1]) / hk) + .02, Neck=lambda P: .6 * sst(-.07, -.17, (P[:, 1] - HC[1]) / hk), Chest=lambda P: .4 * sst(-.12, -.20, (P[:, 1] - HC[1]) / hk)), hoodp, h=(.0056, .0056, .0056))
    cnt = A([7, 11, 14, 18, 22, 25, 29, 32, 35]); r0_, dr = .085, .046; zf = .80
    def leafy(th, r):
        "which leaf of the shingled mantle lies on top here: how far along it, how far across it, its number, and how deep inside the mantle's edge"
        s = (r - r0_) / dr; lim = prof(np.abs(th), [(.50, 4.9), (1.2, 5.4), (1.9, 5.3), (2.6, 5.8), (pi, 6.1)]); j = np.clip(np.floor(s), -1, 8).astype(int)
        def at(j): n = cnt[np.clip(j, 0, 8)]; u = th / (2 * pi) * n + .5 * (j % 2) + .13 * j; return u - np.floor(u) - .5, np.floor(u) * 7 + j * 31
        f0, i0 = at(j); f1, i1 = at(j - 1); tip1 = .85 * (1 - np.abs(2 * f1) ** 1.5); over = (s - j) < tip1; t = np.where(over, (s - j + 1) / (1 + .85), (s - j) / (1 + .85)); f = np.where(over, f1, f0); edge = np.where(over, tip1 - (s - j), 1.); row = np.where(over, j - 1, j); out = np.maximum(row - np.floor(lim), 0) * 1.; out = np.where(row > np.floor(lim), s - np.floor(lim) - 1 + .05, -edge); return t, f, np.where(over, i1, i0), out
    def mc(P): z = P[:, 2] + .035; return np.arctan2(P[:, 0], z / zf), np.hypot(P[:, 0], z / zf)
    my = [(.06, 1.645), (.12, 1.640), (.20, 1.625), (.27, 1.592), (.33, 1.530), (.38, 1.452), (.42, 1.360), (.48, 1.20)]
    def mantle(P): th, r = mc(P); t, f, i, out = leafy(th, r); op = prof(r, [(.08, .95), (.16, .78), (.30, .88), (.45, 1.15)]) + .05 * np.sin(r * 90); y = prof(r, my) + dy + .05 * sst(1.9, pi, np.abs(th)) * sst(.1, .25, r) ; d = (np.abs(P[:, 1] - y - .020 * t * (1 - .5 * np.abs(2 * f) ** 2)) - .0095) * .48; d = smax(d, out * dr * .8, .004); return smax(d, np.maximum((op - np.abs(th)) * r, .07 - r), .006)
    def mantlep(t):
        th, r = mc(t['P']); s, f, i, out = leafy(th, r); own_ = np.sin(i * 12.9898) * 43758.5453; own_ = own_ - np.floor(own_); k = value(t) + .22 * (s - .5) + .12 * (own_ - .5); c = tone(k, 'lichen'); c = mix(c, tone(k + .02, 'yellow') * [.86, .70, .60], .75 * sst(.62, .95, own_)); c = mix(c, tone(k + .0, 'cap') * .9, .35 * sst(.22, .05, own_)); vein = np.maximum(sst(.045, .015, np.abs(f)), .6 * sst(.16, .06, np.abs(((s * 6 + np.abs(f) * 4.5) % 1) - .5)) * (np.abs(f) < .40)); c = mix(c, tone(k + .17, 'lichen'), .65 * vein); c = mix(c, c * [.50, .48, .62], .7 * sst(.22, .0, s)); un = sst(.1, -.5, t['N'][:, 1]); return mix(c, tone(k - .22, 'bark'), un * .7)
    armw = lambda x: (lambda P: .85 * sst(.20, .36, P[:, 0] * x) * sst(-.30, -.05, P[:, 2] + .05))
    add('mantle', mantle, (-.47, 1.16 + dy, -.45), (.47, 1.74 + dy, .36), 3300, Wt(Chest=lambda P: 1 - armw(1)(P) - armw(-1)(P) - .6 * sst(1.45 + dy, 1.20 + dy, P[:, 1]) * (P[:, 2] < -.15), Cape=lambda P: .6 * sst(1.45 + dy, 1.20 + dy, P[:, 1]) * (P[:, 2] < -.15), UpperArm_L=armw(1), UpperArm_R=armw(-1)), mantlep, h=(.0062, .0046, .0062), res=1.05, stuff={'lichen': 'leaf', 'yellow': 'leaf', 'cap': 'leaf'})
    # a long tail of hanging moss down the back
    ct, cb = 1.52 + dy, .52; ln = np.random.default_rng(11).uniform(.70, 1.06, 15)
    def cv_(P): v = (ct - P[:, 1]) / (ct - cb); u = P[:, 0] / (.185 + .05 * v); z = -(.165 + .215 * np.clip(v, 0, 1.2) ** .75) + .10 * np.clip(np.abs(u), 0, 1.2) ** 2.2 * (1 - .3 * v) + (.006 + .016 * v) * np.sin(u * 11 + 1.3 * np.sin(v * 5)); return u, v, z
    def capeh(u, v): w = (u * .5 + .5) * 14 + .6 * np.sin(v * 6); i = np.clip(np.floor(w), 0, 14).astype(int); return w - np.floor(w) - .5, ln[i]
    def cape(P): u, v, z = cv_(P); f, l = capeh(u, v); nar = .5 - .42 * sst(-.45, 0, v - l); return smax((np.abs(P[:, 2] - z - .007 * np.cos(f * 2 * pi) * sst(.1, .5, v)) - .0095) * .55, np.maximum(np.maximum((np.abs(u) - 1) * .18, (np.abs(f) - nar) * .024), np.maximum(-v, v - l) * .9), .006)
    def capep(t): u, v, z = cv_(t['P']); f, l = capeh(u, v); k = value(t) + .07 * np.sin(u * 60 + 9 * noise(t['P'] * [1, .2, 1], 24)) + .10 * np.cos(f * 2 * pi); c = tone(k - .05 + .16 * sst(.3, 1., v / l), 'lichen'); return mix(c, tone(k - .15, 'bark'), .6 * (t['N'][:, 2] > .1))
    add('cape', cape, (-.27, cb - .08, -.46), (.27, ct + .02, .02), 1500, Wt(Chest=lambda P: sst(.35, .02, cv_(P)[1]) + 1e-3, Cape=lambda P: sst(.02, .35, cv_(P)[1]) * sst(.95, .45, cv_(P)[1]), CapeTip=lambda P: sst(.45, .95, cv_(P)[1])), capep, h=.0064, res=.8)
    yb = 1.60 + dy
    shrooms('shroomsback', [((-.215, yb + .01, -.085), (-.42, 1., -.22), .085, .118, .070), ((-.095, yb + .03, -.190), (-.12, 1., -.50), .100, .088, .058), ((-.300, yb - .05, .010), (-.75, 1., .10), .060, .068, .042), ((-.200, yb - .02, -.220), (-.40, 1., -.80), .065, .052, .034), ((.205, yb + .01, -.120), (.40, 1., -.30), .080, .080, .052), ((.110, yb + .03, -.205), (.20, 1., -.60), .065, .056, .038), ((.285, yb - .03, -.030), (.70, 1., .05), .050, .050, .032)], 2500, Wt(Chest=1), h=.0056, res=1.25)
    # ------------------------------------------------------------ limbs
    def knot(P, L, turns, ph, R, r, lo=0., hi=1.):
        "a root wound round a limb"
        t, q, th = L(P); a = (th - 2 * pi * turns * t - ph + pi) % (2 * pi) - pi; Rt = prof(t, R); return smax((np.hypot(q - Rt, a * Rt * .86) - prof(t, r)) * .85, np.maximum(lo - t, t - hi) * L.L, .01)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr); back = nrm(A([.35 * x, .25, -1.]))
        wA = Wt(**{ua: lambda P, U=U, F=F: sst(.10, -.10, F(P)[0]) * sst(-.30, .08, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.10, .10, F(P)[0]), 'Chest': lambda P, U=U: .8 * sst(.08, -.30, U(P)[0])})
        # bone within, roots without
        def abone(P, U=U, F=F, El=El, Sh=Sh): t, r, th = U(P); a = smax(r - prof(t, [(0, .050), (.15, .036), (.5, .031), (.85, .036), (1, .048)]), np.maximum(-.05 - t, t - 1.) * U.L, .02); b = np.minimum(cap(P, F.at(0, .018 * 1), F.at(1., .016), .026, .022), cap(P, F.at(-.02, -.022), F.at(1., -.018), .024, .019)); return blend(.016, a, b, ell(P, El, (.050, .046, .050)))
        lo, hi = around([U.at(-.05), El, F.at(1.)], .08); add('armbone' + s, abone, lo, hi, 700, wA, bonep(.06, .3), h=.0055)
        def aroot(P, U=U, F=F, Sh=Sh, El=El, back=back, x=x):
            d = ell(P, Sh + A([-.015 * x, -.005, 0]), (.088, .080, .088)) + .010 * np.sin(P[:, 1] * 90 + P[:, 0] * 60); d = blend(.02, d, knot(P, U, 1.15 * x, .4, [(-.1, .05), (.2, .050), (1.05, .050)], [(-.1, .036), (.5, .026), (1.05, .026)], -.1, 1.06), knot(P, U, .9 * x, 2.6, [(-.1, .05), (1.05, .048)], [(-.1, .034), (.6, .022), (1.05, .024)], -.1, 1.06), knot(P, U, -.8 * x, 4.6, [(0, .046), (1.05, .046)], [(-.1, .026), (.6, .016), (1.05, .018)], -.1, 1.06))
            t, r, th = F(P); sp = th * 7 + 3 * np.sin(t * 5); g = .012 * np.abs(np.sin(sp / 2)) ** .6; R = prof(t, [(.20, .045), (.40, .062), (.72, .078), (.95, .062), (1.05, .050)]); top = .36 + .07 * np.sin(th * 3 + 1) + .05 * np.sin(th * 7); gaunt = smax((r - R - g) * .8, np.maximum(top - t, t - 1.02) * F.L, .012); d = blend(.016, d, gaunt, knot(P, F, 1.0 * x, 1., [(-.05, .046), (.6, .052)], [(-.05, .024), (.6, .018)], -.06, .6), knot(P, F, -.8 * x, 3.4, [(-.05, .046), (.6, .050)], [(-.05, .022), (.6, .014)], -.06, .6))
            return blend(.022, d, cap(P, El - back * .01, El + back * .10, .036, .020), cap(P, El + back * .10, El + back * .17 + A([0, .07, 0]), .020, .004), cap(P, F.at(.55) + back * .05, F.at(.42) + back * .135, .022, .004), cap(P, F.at(.30) + back * .03, F.at(.16) + back * .10, .016, .003))
        lo, hi = around([U.at(-.1), El, F.at(1.), El + back * .19 + [0, .06, 0]], .105); add('armroot' + s, aroot, lo, hi, 1500, wA, barkp(.05, .75), h=.0060)
        if x > 0: shelves('shelfarm' + s, [(F.at(.56) + A([.050, .01, .0]), (1., .15, .15), .080), (F.at(.74) + A([.060, .0, .01]), (1., .1, .3), .066), (F.at(.40) + A([.045, .02, -.01]), (1., .2, -.1), .056)], 560, Wt(**{fa: 1}))
        else: shelves('shelfarm' + s, [(U.at(.45) + A([-.040, 0, .0]), (-1., .1, .25), .066), (U.at(.66) + A([-.042, 0, .0]), (-1., .1, .05), .054), (F.at(.70) + A([-.060, .0, .0]), (-1., .1, .2), .062)], 560, wA)
        # the hand: a knuckled palm, three long fingers and a thumb, each ending in a sickle claw
        hs = S['hand']; a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; K.grips[s] = (Wr + a * .088 * hs, a, g, p); R_ = np.stack([a, g, p], 1)
        fing = [[(.060, y * .8, -.012), (.120, y * 1.35, -.026), (.175 * l, y * 1.75, -.010)] for y, l in ((-.036, .96), (0., 1.05), (.036, 1.))]; claws = [curve([f[2], (f[2][0] + .060, f[2][1] * 1.16, .006), (f[2][0] + .125, f[2][1] * 1.30, .046), (f[2][0] + .165, f[2][1] * 1.36, .104)], 9) for f in fing]; thumb = [(.010, .036, .004), (.048, .076, .022), (.088, .092, .046)]; claws.append(curve([thumb[2], (.120, .100, .070), (.145, .100, .108), (.150, .094, .140)], 8))
        def fingers(P, Wr=Wr, R_=R_):
            q = (P - Wr) @ R_ / hs; d = blend(.018, rbox(q, (.040, 0, -.006), (.042, .044, .019), .016), cap(q, (-.03, 0, 0), (.02, 0, -.002), .036, .036))
            for f in fing: d = blend(.007, d, cap(q, f[0], f[1], .0165, .0135), cap(q, f[1], f[2], .0140, .0120), ell(q, f[1], (.0175, .0165, .0170)), ell(q, f[2], (.0160, .0155, .0155)))
            d = blend(.008, d, cap(q, thumb[0], thumb[1], .0175, .0145), cap(q, thumb[1], thumb[2], .0145, .0125), ell(q, thumb[1], (.017, .017, .017))); return d * hs
        def clawf(P, Wr=Wr, R_=R_): q = (P - Wr) @ R_ / hs; return np.min([tube(q, c, [(0, .0135), (.12, .0165), (.55, .0105), (1, .0015)]) for c in claws], 0) * hs
        def cT(P, Wr=Wr, R_=R_):
            q = (P - Wr) @ R_ / hs; b = np.full(len(q), 9.); o = np.zeros(len(q))
            for c in claws: T, O, D = along(q, c); e = (O * O).sum(1); w = e < b; b[w] = e[w]; o[w] = T[w]
            return o
        wH = Wt(**{'Claw' + s: lambda P, Wr=Wr, R_=R_: (lambda q: sst(.060, .095, q[:, 0]) * sst(.075, .060, q[:, 1] - .25 * q[:, 0] + .01))((P - Wr) @ R_ / hs), 'Hand_' + s: lambda P, Wr=Wr, R_=R_: 1 - (lambda q: sst(.060, .095, q[:, 0]) * sst(.075, .060, q[:, 1] - .25 * q[:, 0] + .01))((P - Wr) @ R_ / hs) + 1e-4})
        lo, hi = around([Wr - a * .05] + [Wr + R_ @ (A(v) * hs) for f in fing + [thumb] for v in f], .04); add('hand' + s, fingers, lo, hi, 850, wH, lambda t: mix(barkp(.05, .4)(t), tone(value(t) + .04, 'bone'), .55 * sst(.15, .45, t['cv'])), h=.0048)
        lo, hi = around([Wr + R_ @ (v * hs) for c in claws for v in c], .035); add('claws' + s, clawf, lo, hi, 720, wH, lambda t, cT=cT: (lambda k, T: mix(mix(tone(k - .20, 'bark'), tone(k + .08, 'bone'), sst(.02, .35, T)), tone(k + .20, 'bone'), sst(.7, 1., T)))(value(t) + .06 * np.sin(cT(t['P']) * 60), cT(t['P'])), h=.0044, res=1.1)
        # legs: bundled roots, a cap of bone on the knee, and roots that spread where they meet the ground
        T = Limb(Th + A([0, .03, 0]), Kn); Q_ = Limb(Kn, An); wl = 'Thigh_' + s; ws = 'Shin_' + s; wf = 'Foot_' + s
        wL = Wt(**{'Hips': lambda P, T=T: sst(.25, -.10, T(P)[0]), wl: lambda P, T=T, Q_=Q_: sst(-.10, .25, T(P)[0]) * sst(.10, -.10, Q_(P)[0]) + 1e-3, ws: lambda P, Q_=Q_: sst(-.10, .10, Q_(P)[0]) * sst(1.02, .74, Q_(P)[0]), wf: lambda P, Q_=Q_: sst(.74, 1.02, Q_(P)[0])})
        fo = A([An[0], 0, An[2]]); toes = []
        for i, (an, L_, w_) in enumerate(((-.62, .215, .030), (-.10, .255, .034), (.42, .235, .031), (1.05, .185, .026), (2.55, .165, .027), (-2.35, .175, .027), (-1.35, .160, .022))): an = an * x; e = A([np.sin(an + .12 * x), 0, np.cos(an + .12 * x)]); n = np.cross(e, [0, 1., 0]); toes.append((curve([An + A([0, .11, 0]) + e * .020, fo + e * .075 + [0, .100, 0], fo + e * L_ * .62 + n * .022 * (-1) ** i + [0, .034 + .010 * (i % 2), 0], fo + e * L_ + n * .006 + [0, .012, 0], fo + e * (L_ + .045) - n * .030 * (-1) ** i + [0, .006, 0]], 11), w_))
        def leg(P, T=T, Q_=Q_, toes=toes, x=x):
            t, r, th = T(P); a = smax((r - prof(t, [(-.2, .05), (0, .088), (.3, .092), (.75, .066), (1.05, .056)]) - .019 * np.abs(np.sin(th * 2.5 + t * 4.5 * x)) ** .7 + .012) * .75, np.maximum(-.16 - t, t - 1.04) * T.L, .02); t, r, th = Q_(P); b = smax((r - prof(t, [(-.05, .056), (.25, .050), (.6, .054), (.9, .066), (1.05, .070)]) - .018 * np.abs(np.sin(th * 2.5 - t * 4. * x + 1)) ** .7 + .012) * .75, np.maximum(-.06 - t, t - 1.04) * Q_.L, .02); d = blend(.03, a, b)
            for c, w in toes: d = blend(.018, d, tube(P, c, [(0, w * 1.05), (.35, w * .95), (.7, w * .62), (1, .005)]))
            return smax(d, -P[:, 1] - .004, .006)
        lo, hi = around([T.at(-.1), Kn, An] + [v for c, _ in toes for v in c], .10); lo[1] = -.02; add('leg' + s, leg, lo, hi, 1750, wL, barkp(.10, .9), h=.0066)
        kc = Kn + A([.005 * x, .005, .062])
        def knee(P, kc=kc, Q_=Q_): q = P - kc; d = smax(ell(q, (0, 0, -.020), (.060, .074, .046)), -(q[:, 2] + .012), .008); d = smax(d, -ell(q, (0, -.004, .034), (.020, .034, .014)), .008); return blend(.010, d, cap(P, Q_.at(.14, 0, .050), Q_.at(.62, 0, .046), .020, .007))
        lo, hi = around([kc, Q_.at(.62, 0, .046)], .085); add('knee' + s, knee, lo, hi, 420, Wt(**{wl: lambda P, Q_=Q_: .5 * sst(.12, -.05, Q_(P)[0]), ws: lambda P, Q_=Q_: 1 - .5 * sst(.12, -.05, Q_(P)[0])}), bonep(.07, .3), h=.0052)
        if x < 0: shrooms('shroomsfoot' + s, [(fo + A([-.075, .055, .045]), (-.5, 1., .3), .045, .042, .028), (fo + A([-.115, .030, -.010]), (-.7, 1., .0), .030, .030, .020), (Q_.at(.50) + A([-.045, 0, .0]), (-.9, 1., .2), .040, .036, .024)], 560, Wt(**{wf: lambda P, Q_=Q_: sst(.66, .80, Q_(P)[0]) + 1e-3, ws: lambda P, Q_=Q_: sst(.80, .66, Q_(P)[0])}), h=.0046)
        else: shelves('shelfleg', [(T.at(.50) + A([.066, 0, .01]), (1., .1, .25), .062), (T.at(.72) + A([.058, 0, .0]), (1., .1, .0), .050), (Q_.at(.45) + A([.045, 0, .0]), (1., .1, .2), .050)], 460, Wt(**{wl: lambda P, Q_=Q_: 1. * (Q_(P)[0] < .1) + 1e-3, ws: lambda P, Q_=Q_: 1. * (Q_(P)[0] >= .1)}))
    return K

if __name__ == '__main__': finish('Leshy', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
