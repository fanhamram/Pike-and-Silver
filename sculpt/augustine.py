"""Bertrand Augustine, captain of the Company of the Helm: a landsknecht in slashed and puffed cloth with a blessed halberd.
One sculpt, two finishes: 'dota' (chunky, faceted, earthier, worn) and 'league' (sleeker, smoother, brighter, light painted in)."""
import sys, pickle
from clay import *
from bake import *
pi = np.pi
STYLES = dict(
    dota=dict(poly=.75, face=.55, hand=1.60, head=1.14, puff=1.16, waist=1.18, leg=.82, share=.68, ridge=.24, tris=.50, wide=1.26, grunge=1.),
    league=dict(poly=0., face=0., hand=1.08, head=.94, puff=.82, waist=.82, leg=1.16, share=.60, ridge=.13, tris=.74, wide=.93, grunge=0.))
RAMPS = dict(
    dota=dict(
        red=['1d0a10', '43121a', '7a1f1e', 'a5301f', 'c44c2a', 'dd7c48', 'f0b27c'], yellow=['2e1a10', '66401a', '9c6a1e', 'c8922b', 'dfb248', 'efd07c', 'fbeab8'],
        blue=['0b1022', '15234a', '20407a', '2f60a0', '4a83bb', '7dacd0', 'bcd8e6'], white=['2f2a30', '6a5f60', '9c9086', 'c4b8a4', 'dcd2ba', 'ece5d0', 'faf6e8'],
        steel=['12131a', '2a2e38', '4a515c', '6f7983', '98a2a8', 'c5cccb', 'f3f4ea'], gold=['25140e', '55311a', '8a5a20', 'b98530', 'dcb050', 'f3d890', 'fff4cf'],
        leather=['140c0b', '2c1a14', '4a2d1e', '6a432a', '8c5f3a', 'b0835a', 'd6b088'], skin=['3a1a18', '703a2c', 'a5613f', 'c98458', 'dfa477', 'edc39b', 'fbe3c8'],
        beard=['220d0a', '4a1d10', '7a3416', 'a04e1f', 'bd6d30', 'd79552', 'f0c48c'], wood=['140c0a', '2c1b14', '4c301e', '6e482a', '8e643c', 'b28a5a', 'd8b88a']),
    league=dict(
        red=['2c0720', '6d1030', 'b01c30', 'dc3230', 'f25a38', 'ff8f58', 'ffd2a0'], yellow=['5a2418', 'a4541a', 'dc8e1c', 'f8bc2c', 'ffd84e', 'fff08a', 'fffbd8'],
        blue=['12083c', '1c2280', '1f4cc0', '2a7ce6', '4aaaf6', '8cd6ff', 'd8f6ff'], white=['5a4a78', '9080a8', 'c4b4cc', 'e6dce0', 'f6f0ea', 'fffaf2', 'ffffff'],
        steel=['1a1a3a', '3a4270', '6478a4', '94aacc', 'c0d4e8', 'e6f2fb', 'ffffff'], gold=['3a1424', '7c3420', 'bc6a1c', 'e8a22c', 'ffd050', 'fff0a0', 'fffff0'],
        leather=['220c1a', '4a1e20', '7c3c26', 'aa6032', 'd08a4a', 'ecb878', 'ffe4b4'], skin=['5a1c30', 'a04a40', 'd88058', 'f4aa7c', 'ffc89e', 'ffdfc0', 'fff4e4'],
        beard=['3a0c18', '7c2214', 'bc4a16', 'e6781f', 'fb9f3c', 'ffc674', 'ffeab8'], wood=['240c18', '4c2020', '7c3c28', 'a86038', 'd08c54', 'eebc84', 'ffe6bc']))

def joints(S):
    k = S['leg']; w = S['wide']; up = (k - 1) * .95; j = dict(hips=(0, .98, 0), spine=(0, 1.13, 0), chest=(0, 1.29, 0), neck=(0, 1.55, -.005), head=(0, 1.66, .01), shoulder=(.262 * w, 1.475, -.01), elbow=(.262 * w + .223, 1.225, -.035), wrist=(.262 * w + .413, 1.015, .03))
    j = {n: A([x, y + up, z]) for n, (x, y, z) in j.items()}
    j.update({n: A([x, y * k, z]) for n, (x, y, z) in dict(thigh=(.13, .95, 0), knee=(.175, .53, .02), ankle=(.195, .115, -.025)).items()}); return j

def build(style):
    S = STYLES[style]; J = joints(S); C = RAMPS[style]; dota = style == 'dota'; PG = S['poly']; pf = S['puff']; parts = []
    bones = [('Root', None, A([0, 0, 0.])), ('Hips', 'Root', J['hips']), ('Spine', 'Hips', J['spine']), ('Chest', 'Spine', J['chest']), ('Neck', 'Chest', J['neck']), ('Head', 'Neck', J['head'])]
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); bones += [('UpperArm.' + s, 'Chest', J['shoulder'] * m), ('Forearm.' + s, 'UpperArm.' + s, J['elbow'] * m), ('Hand.' + s, 'Forearm.' + s, J['wrist'] * m),
                                   ('Thigh.' + s, 'Hips', J['thigh'] * m), ('Shin.' + s, 'Thigh.' + s, J['knee'] * m), ('Foot.' + s, 'Shin.' + s, J['ankle'] * m)]
    HC = J['head'] + A([0, .085 * S['head'], 0]); plume_at = HC + A([.02, .16, -.10]); bones += [('Plume', 'Head', plume_at), ('PlumeTip', 'Plume', plume_at + A([.0, .06, -.26])), ('Halberd', 'Root', A([0, 0, 0.]))]
    ids = {b[0]: i for i, b in enumerate(bones)}
    def Wt(**k):
        def f(P):
            o = np.zeros((len(P), len(bones)))
            for n, v in k.items(): o[:, ids[n.replace('_', '.')]] = v(P) if callable(v) else v
            return o / o.sum(1, keepdims=True)
        return f
    def add(name, f, lo, hi, tris, w, paint, h=.0065, group=0, res=1.):
        a, b = mesh(f, lo, hi, h, int(tris * S['tris'])); parts.append(dict(name=name, f=f, lo=lo, hi=hi, high=a, low=b, w=w, paint=paint, group=group, res=res))
    def around(pts, r): p = A(pts, float); return p.min(0) - r, p.max(0) + r
    # ------------------------------------------------------------ paint
    up = J['hips'][1] - .98; top = 1.95 + up; key = nrm(A([.42, .80, .44]))
    def value(t, soft=1.):
        "one brightness from 0 to 1: painted light, shade in the folds, bright edges, lighter toward the head"
        N = nrm(t['N'] * (1 - S['face']) + t['Nf'] * S['face']); L = .5 + .5 * (N @ key); ao = sst(.08, .95, t['ao']); gy = sst(-.1, top, t['P'][:, 1]); br = noise(t['P'] * [1, .4, 1], 26) * .6 + noise(t['P'], 60) * .4 - .5; cv = t['cv'] * soft
        if dota:
            k = (.16 + .54 * L) * (.50 + .50 * ao) + (gy - .62) * .22 + br * .16 + .24 * np.clip(cv, 0, 1) - .22 * np.clip(-cv, 0, 1)
            return k + .06
        k = (.12 + .78 * L ** 1.15) * (.42 + .58 * ao) + (gy - .62) * .26 + br * .07 + .16 * np.clip(cv, 0, 1) - .20 * np.clip(-cv, 0, 1)
        return k + .05
    def wear(t, c, metal=False):
        if not dota: return c
        P = t['P']; g = sst(.50, .72, noise(P, 17) * .55 + noise(P + 3, 44) * .45); c = c * (1 - .20 * g)[:, None]
        mud = sst(.55, .02, P[:, 1] + (noise(P, 20) - .5) * .35) * .62; c = mix(c, A([.27, .20, .14]) * (.5 + .7 * value(t))[:, None], mud)
        return c
    def mix(a, b, k): return a + (b - a) * np.asarray(k)[..., None]
    def cloth(col, lining=None, on=None, k0=0., trim=None, edge=None):
        def f(t):
            k = value(t) + k0; c = ramp(k, C[col])
            if lining: o = on(t['P']); c = mix(ramp(k * .92 - .03, C[lining]), c, o); c = c * (1 - .38 * np.exp(-((o - .5) / .28) ** 2))[:, None]
            if edge: e = edge(t['P']); c = mix(c, ramp(k + .08, C[trim]), e); c = c * (1 - .35 * np.exp(-((e - .5) / .3) ** 2))[:, None]
            return wear(t, c)
        return f
    def metal(col='steel', extra=None):
        def f(t):
            N = nrm(t['N'] * (1 - S['face'] * .6) + t['Nf'] * S['face'] * .6); q = N @ nrm(A([.15, .9, .4])); k = .42 + .30 * q + (.10 if dota else .20) * np.sin(q * 7.5 + 1 + noise(t['P'], 9) * 2) + .30 * np.clip(t['cv'], 0, 1) - .25 * np.clip(-t['cv'], 0, 1)
            k = k * (.5 + .5 * sst(.05, .9, t['ao'])) + (.05 if dota else -.04)
            if dota: k = k - .16 * sst(.45, .75, noise(t['P'], 30)) - .04 + .22 * (noise(t['P'] * [3, .6, 3], 40) > .80)
            c = ramp(k, C[col])
            return c if extra is None else extra(t, c, k)
        return f
    # ------------------------------------------------------------ trunk
    wa = S['waist']; bw = S['wide'] * .6 + .4; dy = up
    tp = [(.94 + dy, .165 * wa), (1.06 + dy, .160 * wa), (1.13 + dy, .168 * wa), (1.25 + dy, .212 * bw), (1.36 + dy, .242 * bw), (1.45 + dy, .222 * bw), (1.52 + dy, .140), (1.57 + dy, .08), (1.60 + dy, .03)]
    NP = 10
    def sec(P): th = np.arctan2(P[:, 0], P[:, 2] / .80); return th, np.hypot(P[:, 0], P[:, 2] / .80)
    def trunk(P):
        th, r = sec(P); R = prof(P[:, 1], tp) + .035 * np.exp(-(th / .7) ** 2) * sst(1.0 + dy, 1.22 + dy, P[:, 1]) * sst(1.5 + dy, 1.34 + dy, P[:, 1]); _, b = panes(th, NP, S['share'], .5)
        return smax((r - R * (1 + S['ridge'] * .42 * (b - .6)) * poly(th, NP, PG)) * .75, np.maximum(P[:, 1] - 1.585 - dy, .95 + dy - P[:, 1]), .02)
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    add('doublet', trunk, (-.30, .93 + dy, -.26), (.30, 1.6 + dy, .28), 620, wT, cloth('red', 'yellow', lambda P: panes(sec(P)[0], NP, S['share'], .5)[0]))
    # steel collar over the shoulders, gilt edge
    gp = [(1.36 + dy, .268 * bw), (1.42 + dy, .274 * bw), (1.49 + dy, .230 * bw), (1.545 + dy, .150), (1.60 + dy, .112), (1.66 + dy, .122)]
    def gorget(P):
        th, r = sec(P); r = np.hypot(P[:, 0] * .92, P[:, 2] / .90); y = P[:, 1] + .055 * np.cos(2 * th) * sst(1.55 + dy, 1.40 + dy, P[:, 1]) - .02 * np.cos(th); R = prof(y, gp) * poly(th, 12, PG); lip = .012 * (np.exp(-((y - 1.385 - dy) / .014) ** 2) + np.exp(-((y - 1.645 - dy) / .012) ** 2))
        return smax(np.abs((r - R - lip) * .72) - .014, np.maximum(y - 1.66 - dy, 1.37 + dy - y), .012)
    def ge(t, c, k):
        P = t['P']; th = sec(P)[0]; y = P[:, 1] + .055 * np.cos(2 * th) * sst(1.55 + dy, 1.40 + dy, P[:, 1]) - .02 * np.cos(th); e = np.maximum(sst(1.408 + dy, 1.402 + dy, y), sst(1.626 + dy, 1.632 + dy, y)); return mix(c * (1 - .4 * np.exp(-((e - .5) / .3) ** 2))[:, None], ramp(k + .06, C['gold']), e)
    add('gorget', gorget, (-.33, 1.28 + dy, -.32), (.33, 1.70 + dy, .32), 420, Wt(Chest=lambda P: sst(1.64 + dy, 1.52 + dy, P[:, 1]) + .15, Neck=lambda P: sst(1.52 + dy, 1.64 + dy, P[:, 1])), metal(extra=ge), h=.006)
    # skirt of the doublet: broad tabs, yellow edged
    hy = .985 + dy; NT = 10
    def tab(P): th, r = sec(P); u = (th / (2 * pi) * NT + .5) % 1; return th, r, np.abs(u - .5) * 2, (hy + .03 - P[:, 1]) / .17
    def skirt(P):
        th, r, s, v = tab(P); R = .175 * wa + .085 * np.clip(v, 0, 1.2) ** .8 + .012 * np.sqrt(np.clip(1 - s * s, 0, 1)); gap = (s - (.93 - .10 * v)) * .06
        return smax(smax(np.abs((r - R) * .78) - .012, np.maximum(-v, v - 1 + .16 * s ** 3) * .17, .01), gap * 1.6, .01)
    add('skirt', skirt, (-.30, .80 + dy, -.26), (.30, 1.03 + dy, .26), 560, Wt(Hips=lambda P: 1 - .45 * sst(.0, 1., tab(P)[3]) * (np.abs(P[:, 0]) > .03), Thigh_L=lambda P: .45 * sst(0, 1., tab(P)[3]) * (P[:, 0] > .03), Thigh_R=lambda P: .45 * sst(0, 1., tab(P)[3]) * (P[:, 0] < -.03)),
        cloth('red', trim='yellow', edge=lambda P: np.maximum(sst(.80 - .12 * 0, .86, tab(P)[2] + .10 * tab(P)[3]), sst(.80, .86, tab(P)[3] + .16 * tab(P)[2] ** 3))), h=.006)
    # belt, buckle, pouch, and the short sword every landsknecht wore
    def belt(P): th, r = sec(P); return smax(np.abs((r - .188 * wa * poly(th, 12, PG)) * .8) - .014, np.abs(P[:, 1] - 1.018 - dy) - .026, .008)
    add('belt', belt, (-.24, .97 + dy, -.2), (.24, 1.06 + dy, .2), 150, Wt(Hips=1), cloth('leather'))
    bz = .188 * wa * .8 + .012
    add('buckle', lambda P: smax(rbox(P, (0, 1.018 + dy, bz), (.046, .040, .016), .008), -rbox(P, (0, 1.018 + dy, bz + .02), (.024, .019, .02), .004), .004), (-.06, .96 + dy, bz - .03), (.06, 1.07 + dy, bz + .04), 90, Wt(Hips=1), metal('gold'), h=.004)
    px_ = -.205 * wa
    add('pouch', lambda P: blend(.03, rbox(P, (px_, .925 + dy, .085), (.045, .065, .055), .03), rbox(P, (px_ - .012, .955 + dy, .09), (.045, .035, .058), .02)), (px_ - .07, .83 + dy, 0), (px_ + .06, 1.01 + dy, .16), 110, Wt(Hips=1), cloth('leather', k0=.06))
    sa, sb = A([.215 * wa, .985 + dy, .10]), A([.345, .74 + dy, -.36]); sd = nrm(sb - sa); sg = sa - sd * .02
    def sword(P): return np.minimum(blend(.01, cap(P, sa, sb, .030, .022), cap(P, sb - sd * .03, sb, .030, .012)), np.minimum(cap(P, sg, sg - sd * .13, .019, .017), ell(P, sg - sd * .15, (.034, .034, .034))))
    def swp(t): c = cloth('leather', k0=-.02)(t); s = (t['P'] - sg) @ sd; g = metal('gold')(t); return mix(c, g, np.maximum(sst(-.112, -.118, s), np.maximum(sst(.44, .45, s), np.exp(-((s - .10) / .018) ** 8))))
    lo, hi = around([sa, sb, sg - sd * .19], .06); add('sword', sword, lo, hi, 170, Wt(Hips=1), swp)
    sx = nrm(np.cross(sd, A([0, 1., 0]))); 
    def guard(P):
        q = P - sg; a, b, c = q @ sx, q @ np.cross(sx, sd), q @ sd; th = np.linspace(0, 2 * pi, 25); pts = np.stack([.062 * np.sin(th), .034 * np.sin(2 * th), 0 * th], 1); X = np.stack([a, b, c], 1); return np.min([cap(X, pts[i], pts[i + 1], .0125) for i in range(24)], 0)
    lo, hi = around([sg], .1); add('guard', guard, lo, hi, 170, Wt(Hips=1), metal('gold'), h=.005)
    # ------------------------------------------------------------ head
    hk = S['head']; H = lambda x, y, z: HC + A([x, y, z]) * hk
    def ang(d, k=.55): return d
    def skull(P):
        X = P * A([1, 1, 1.]); X = X.copy(); X[:, 0] = np.abs(X[:, 0]); h = lambda x, y, z: H(x, y, z)
        d = blend(.05, ell(X, h(0, .015, 0), A([.108, .125, .122]) * hk), rbox(X, h(0, -.075, .045), A([.070, .055, .062]) * hk, .035)); d = blend(.03, d, ell(X, h(.058, -.035, .083), A([.034, .028, .030]) * hk))
        d = blend(.02, d, cap(X, h(.012, .040, .118), h(.075, .046, .088), .019 * hk, .014 * hk)); d = smax(d, -ell(X, h(.043, .012, .136), A([.026, .017, .022]) * hk), .012)
        d = blend(.014, d, cap(X, h(0, .025, .122), h(0, -.028, .150), .013 * hk, .022 * hk)); d = blend(.01, d, ell(X, h(.018, -.032, .134), A([.014, .012, .015]) * hk)); d = blend(.01, d, ell(X, h(.112, -.005, -.005), A([.016, .034, .022]) * hk))
        d = blend(.012, d, ell(X, h(.043, .008, .108), A([.019, .014, .014]) * hk)); return blend(.03, d, cap(X, J['neck'] + [0, -.02, 0], h(0, -.05, -.01), .078, .072))
    def face(t):
        q = (t['P'] - HC) / hk; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; k = value(t) + .10; c = ramp(k, C['skin']); fr = z > .06
        c = mix(c, c * [1.05, .74, .66], .55 * fr * (np.exp(-(((x - .062) / .026) ** 2 + ((y + .035) / .02) ** 2)) + np.exp(-((x / .020) ** 2 + ((y + .030) / .018) ** 2))))
        c = mix(c, c * [.62, .44, .46], .6 * fr * np.exp(-(((x - .043) / .030) ** 2 + ((y - .008) / .016) ** 2)))
        e = ((x - .043) / .0205) ** 2 + ((y - .008 - .10 * (x - .043)) / .0105) ** 2; c = mix(c, A([.96, .93, .86]) * (.9 if dota else 1.), fr * sst(1.1, .85, e)); ir = np.hypot(x - .042, y - .009); c = mix(c, hexc('2f6da8' if dota else '1f8cf0'), fr * sst(.0098, .0082, ir)); c = mix(c, A([.05, .03, .06]), fr * sst(.0052, .0040, ir)); c = mix(c, A([1, 1, 1.]), fr * sst(.0032, .0022, np.hypot(x - .0455, y - .0135)))
        c = mix(c, A([.13, .05, .05]), fr * np.exp(-((e - 1.15) / .28) ** 2) * (y > .004) * .95)
        bz = np.abs(y - .040 - .10 * (x - .02) + 1.6 * np.maximum(x - .06, 0) ** 1.2) / .0095; c = mix(c, ramp(k - .08, C['beard']), fr * sst(1.1, .7, bz) * sst(.010, .018, x) * sst(.088, .078, x)); return c
    wH = Wt(Head=lambda P: sst(HC[1] - .17, HC[1] - .09, P[:, 1]) + .02, Neck=lambda P: sst(HC[1] - .09, HC[1] - .17, P[:, 1]))
    add('head', skull, H(-.15, -.27, -.15), H(.15, .16, .18), 560, wH, face, h=.0048, res=2.1)
    def comb(P, n): return .0045 * hk * (np.abs(np.sin(np.arctan2(P[:, 0] - HC[0], P[:, 2] - HC[2] + .05) * n + P[:, 1] * 16)) - .5)
    def beard(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = blend(.03, cap(X, H(.030, -.095, .100), H(.052, -.255, .150), .056 * hk, .012 * hk), cap(X, H(.096, .010, .020), H(.070, -.085, .075), .024 * hk, .040 * hk)); m = blend(.012, cap(X, H(.004, -.054, .140), H(.068, -.074, .122), .020 * hk, .019 * hk), cap(X, H(.068, -.074, .122), H(.135, -.038, .095), .018 * hk, .005 * hk))
        lip = ell(X, H(0, -.078, .150), A([.022, .008, .02]) * hk); return np.minimum(smax(d, -lip, .008), m) + comb(P, 11)
    def bp(t): q = (t['P'] - HC) / hk; k = value(t) + .05 + .10 * np.sin(np.arctan2(q[:, 0], q[:, 2] + .05) * 34 + q[:, 1] * 30) + .14 * np.exp(-((q[:, 1] + .13) / .035) ** 2) * (0 if dota else 1); return ramp(k, C['beard'])
    add('beard', beard, H(-.16, -.29, -.01), H(.16, .05, .20), 420, Wt(Head=1), bp, h=.005, res=1.4)
    def hair(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); q = (X - HC) / hk; d = ell(X, H(0, -.03, -.030), A([.132, .150, .122]) * hk); return smax(d, np.maximum(q[:, 2] - .035 - .25 * np.maximum(q[:, 1], 0), -.135 - q[:, 1]) * hk, .012) + comb(P, 9)
    add('hair', hair, H(-.16, -.16, -.18), H(.16, .15, .08), 260, Wt(Head=1), bp, h=.0055, res=1.1)
    # the broad slashed hat, tipped to one side
    ca, sa_ = np.cos(-.26), np.sin(-.26); cb, sb_ = np.cos(-.13), np.sin(-.13); RH = A([[ca, -sa_, 0], [sa_, ca, 0], [0, 0, 1]]) @ A([[1, 0, 0], [0, cb, -sb_], [0, sb_, cb]]); HO = H(-.012, .085, -.008); NB = 9
    def hl(P): q = (P - HO) @ RH / hk; return q, np.arctan2(q[:, 0], q[:, 2]), np.hypot(q[:, 0], q[:, 2])
    def lobes(th): u = (th / (2 * pi) * NB) % 1; return np.abs(u - .5) * 2
    def brim(P):
        q, th, r = hl(P); s = lobes(th); R = .225 + .030 * np.sqrt(np.clip(1 - s ** 2, 0, 1)); y0 = .015 + .050 * sst(.12, .26, r) + .014 * np.cos(2 * th + 1); th_ = .013 + .010 * np.sqrt(np.clip(1 - s ** 2, 0, 1))
        d = smax(np.abs(q[:, 1] - y0) - th_, r - R, .02); return smax(d, -smax(np.abs(q[:, 1] - y0) - .05, smax((s - 1) * -.09 * 1 + 0 * s - .012, .165 - r, .01) * -1 * -1, .005), .008) * .8 * hk if False else smax(d, ((s - .93) * r * .32) * (r > .16) - .02 * (r <= .16), .008) * .8 * hk
    def brp(t):
        q, th, r = hl(t['P']); s = lobes(th); e = np.maximum(sst(.215, .222, r - .030 * np.sqrt(np.clip(1 - s ** 2, 0, 1)) + .0), sst(.74, .80, s) * sst(.155, .165, r)); k = value(t) - .10; c = ramp(k, C['red']); c = mix(c, ramp(k + .06, C['yellow']), e); return wear(t, c * (1 - .4 * np.exp(-((e - .5) / .3) ** 2))[:, None])
    add('brim', brim, HO - .33, HO + .33, 760, Wt(Head=1), brp, h=(.0065, .0055, .0065), res=1.15)
    def crown(P):
        q, th, r = hl(P); u, b = panes(th, 8, .66); R = .148 * (1 + .10 * (b - .6)); return smax(ell(q, (0, .045, 0), (.150, .078, .150)) - .012 * (b - .6), -q[:, 1] - .02, .01) * hk
    add('crown', crown, HO - .20 * hk, HO + .20 * hk, 300, Wt(Head=1), cloth('red', 'yellow', lambda P: np.maximum(panes(hl(P)[1], 8, .66)[0], sst(.05, .03, hl(P)[2])), k0=-.12), res=1.15)
    def band(P): q, th, r = hl(P); return smax(np.abs(r - .150) - .012, np.abs(q[:, 1] - .046) - .017, .008) * hk
    add('band', band, HO - .2 * hk, HO + .2 * hk, 150, Wt(Head=1), metal('gold'), h=.005)
    # three great ostrich plumes
    PL = [('white', [(.02, .10, -.07), (.05, .26, -.10), (.07, .335, -.24), (.05, .25, -.41), (.02, .10, -.46), (.0, .04, -.40)], .118), ('blue', [(-.05, .09, -.05), (-.14, .20, -.09), (-.23, .22, -.20), (-.29, .10, -.31), (-.28, -.01, -.31)], .098), ('yellow', [(.08, .09, -.05), (.17, .20, -.09), (.25, .20, -.20), (.30, .08, -.30), (.28, -.03, -.30)], .098)]
    for n_, (col, pts, wd) in enumerate(PL):
        cv_ = curve([H(*p) for p in pts], 26); side = nrm(np.cross(nrm(cv_[12] - cv_[0]), nrm(cv_[-1] - cv_[12]))); 
        def pl(P, cv_=cv_, side=side, wd=wd):
            T, O, D = along(P, cv_); s = O @ side; n = np.einsum('ij,ij->i', O, np.cross(D, side)); w = wd * hk * prof(T, [(0, .22), (.12, .62), (.45, 1.), (.8, 1.), (1, .7)]); fr = np.abs(((T * 11 + np.abs(s) / wd * .9) % 1) - .5) * 2; w = w * (1 - .20 * fr ** 2 * (np.abs(s) / w > .45)); th_ = .020 * hk + .010 * hk * (1 - np.clip(np.abs(s) / w, 0, 1)); end = np.linalg.norm(O, axis=1)
            return (np.sqrt((s / w) ** 2 + ((n + .25 * s * s / wd) / th_) ** 2 + (np.einsum('ij,ij->i', O, D) / .05) ** 2) - 1) * th_ * .75
        def pp(t, cv_=cv_, side=side, wd=wd, col=col):
            T, O, D = along(t['P'], cv_); s = np.abs(O @ side) / (wd * hk); k = value(t) + .10 + .11 * np.sin((T * 11 + s * .9) * 2 * pi) * sst(.1, .5, s) + .10 * (1 - T) - .02; c = ramp(k, C[col]); return mix(c, ramp(k + .28, C['white']), sst(.075, .035, s))
        lo, hi = around(cv_, .10); add('plume_' + col, pl, lo, hi, 300, Wt(Head=lambda P, c=cv_: sst(.18, .02, along(P, c)[0]) + 1e-3, Plume=lambda P, c=cv_: sst(.02, .2, along(P, c)[0]) * sst(.8, .4, along(P, c)[0]), PlumeTip=lambda P, c=cv_: sst(.4, .8, along(P, c)[0])), pp, h=.0065)
    # ------------------------------------------------------------ limbs
    grips = {}
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; ua, fa, hd = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s; main, lin = ('blue', 'white') if x > 0 else ('yellow', 'red')
        U = Limb(Sh, El); F = Limb(El, Wr); sh = S['share']
        def puff(L, pts, n, off=.25):
            def f(P): t, r, th = L(P); _, b = panes(th, n, sh, off); R = prof(t, pts) * pf; return (r - R * (1 + S['ridge'] * (b - .7)) * poly(th, n, PG)) * .62
            return f, (lambda P: panes(L(P)[2], n, sh, off)[0])
        f, on = puff(U, [(-.55, 0), (-.46, .075), (-.2, .150), (.12, .172), (.40, .140), (.54, .070), (.60, 0)], 8); lo, hi = around([U.at(-.5), U.at(.6)], .2)
        add('puffA' + s, f, lo, hi, 430, Wt(**{ua: .82, 'Chest': lambda P, U=U: .9 * sst(.15, -.45, U(P)[0])}), cloth(main, lin, on))
        f, on = puff(U, [(.46, 0), (.52, .075), (.68, .122), (.88, .118), (1.02, .068), (1.08, 0)], 7); lo, hi = around([U.at(.45), U.at(1.1)], .15)
        add('puffB' + s, f, lo, hi, 260, Wt(**{ua: lambda P, U=U: sst(1.15, .8, U(P)[0]) + .02, fa: lambda P, U=U: .6 * sst(.8, 1.1, U(P)[0])}), cloth(main, lin, on))
        def tie(P, U=U): t, r, th = U(P); return smax(np.abs(r - .078 * pf) - .014, np.abs(t - .52) * U.L - .016, .01)
        lo, hi = around([U.at(.5)], .12); add('tie' + s, tie, lo, hi, 90, Wt(**{ua: 1}), cloth('white' if x > 0 else 'red', k0=.05))
        def fore(P, F=F): t, r, th = F(P); w = .5 + .5 * np.cos(t * 2 * pi * 3.5); R = prof(t, [(-.18, .02), (-.08, .070), (.12, .088), (.45, .076), (.95, .055), (1.0, .05)]) * (.5 + .5 * pf); return smax((r - R * (1 + .10 * w) * poly(th, 8, PG)) * .8, np.maximum(t - 1, -.2 - t) * F.L, .01)
        lo, hi = around([F.at(-.2), F.at(1)], .12); add('sleeve' + s, fore, lo, hi, 230, Wt(**{fa: lambda P, F=F: sst(-.2, .1, F(P)[0]) + .1, ua: lambda P, F=F: .6 * sst(.1, -.2, F(P)[0])}), cloth(main, lin, lambda P, F=F: sst(-.35, -.05, np.cos(F(P)[0] * 2 * pi * 3.5))))
        def cuff(P, F=F): t, r, th = F(P); R = prof(t, [(.60, .108), (.74, .090), (.95, .062), (1.02, .060)]) * (.6 + .4 * S['hand']) * poly(th, 8, PG); return smax(np.abs((r - R) * .85) - .011, np.maximum(.62 + .03 * np.cos(4 * th) - t, t - 1.03) * F.L, .01)
        lo, hi = around([F.at(.55), F.at(1.05)], .16); add('cuff' + s, cuff, lo, hi, 170, Wt(**{fa: 1}), cloth('leather', trim='gold', edge=lambda P, F=F: sst(.70, .68, F(P)[0] - .03 * np.cos(4 * F(P)[2]))))
        # a gloved fist, closed round the shaft
        a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; hs = S['hand']; G = Wr + a * .088 * hs; grips[s] = (G, a, g, p); R_ = np.stack([a, g, p], 1)
        def hand(P, Wr=Wr, R_=R_, hs=hs):
            q = (P - Wr) @ R_ / hs; d = blend(.02, rbox(q, (.055, 0, -.030), (.048, .050, .024), .02), cap(q, (-.03, 0, -.01), (.03, 0, -.02), .042, .040))
            for i, gy in enumerate((-.042, -.014, .014, .042)):
                l = (.92, 1., 1.02, .96)[i]; fr = .0165; pts = [(.090, gy, -.036), (.122 * l, gy, -.012), (.124 * l, gy, .022), (.096, gy, .040), (.066, gy, .034)]
                for u, v in zip(pts, pts[1:]): d = smin(d, cap(q, u, v, fr), .006)
            th_ = np.minimum(cap(q, (.020, .045, -.010), (.050, .064, .028), .021, .019), cap(q, (.050, .064, .028), (.098, .048, .058), .019, .015)); return smin(d, th_, .012) * hs
        lo, hi = around([Wr - a * .05, Wr + a * .15 * hs], .10 * hs); add('hand' + s, hand, lo, hi, 400, Wt(**{hd: 1}), cloth('leather', k0=.10), h=.005)
        # breeches: wide strips of one colour over billowing lining
        main, lin = ('yellow', 'red') if x > 0 else ('blue', 'white'); T = Limb(Th + A([0, .02, 0]), Kn); f, on = puff(T, [(-.30, .02), (-.16, .115), (.2, .150), (.58, .172), (.86, .150), (1.0, .088), (1.07, 0)], 8); lo, hi = around([T.at(-.3), T.at(1.1)], .2)
        add('breech' + s, f, lo, hi, 440, Wt(**{'Hips': lambda P, T=T: sst(.28, -.12, T(P)[0]), 'Thigh_' + s: lambda P, T=T: sst(-.12, .28, T(P)[0]) + .02, 'Shin_' + s: lambda P, T=T: .55 * sst(.80, 1.1, T(P)[0])}), cloth(main, lin, on))
        Q = Limb(Kn, An); gc = 'white' if x > 0 else 'red'
        def garter(P, Q=Q, x=x):
            t, r, th = Q(P); d = smax(np.abs(r - .082) - .015, np.abs(t - .06) * Q.L - .022, .01); c = Q.at(.06, .100 * x, .02); e = A([x, 0, 0.])
            for sg in (1, -1): d = np.minimum(d, ell(P, c + A([.012 * x, .022 * 1, sg * .050]), (.022, .030, .046))); d = np.minimum(d, cap(P, c, c + A([.030 * x, -.105, sg * .035]), .012, .020))
            return smin(d, ell(P, c, (.022, .022, .022)), .008)
        lo, hi = around([Q.at(.0), Q.at(.12)], .17); add('garter' + s, garter, lo, hi, 230, Wt(**{'Shin_' + s: 1}), cloth(gc, k0=.06), h=.0055)
        def calf(P, Q=Q): t, r, th = Q(P); R = prof(t, [(-.1, .05), (0, .074), (.28, .086), (.72, .055), (1.0, .050), (1.15, .05)]); q = P - Q.at(t.clip(0, 1).mean() * 0 + .3, 0, -.018); return smax((r - R * (1 + .16 * np.clip(-np.cos(th), 0, 1) * np.exp(-((t - .3) / .25) ** 2)) * poly(th, 8, PG)) * .85, np.maximum(t - 1.12, -.1 - t) * Q.L, .01)
        stripe = (lambda P, Q=Q: sst(-.25, .25, np.sin(Q(P)[2] * 4))) if x > 0 else None; lo, hi = around([Q.at(-.1), Q.at(1.15)], .12)
        add('calf' + s, calf, lo, hi, 170, Wt(**{'Shin_' + s: lambda P, Q=Q: sst(1.1, .9, Q(P)[0]) + .05, 'Foot_' + s: lambda P, Q=Q: sst(.9, 1.1, Q(P)[0])}), cloth('white', 'red', stripe) if x > 0 else cloth('yellow'))
        # the "cow's mouth" shoe: very wide at the toe, slashed
        fo = A([An[0], 0, An[2]]); tu = nrm(A([.16 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu)
        def fl(P, fo=fo, tu=tu, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu
        def shoe(P, fl=fl):
            a_, y, z = fl(P); w = prof(z, [(-.075, .045), (0, .056), (.12, .088), (.19, .098), (.235, .080)]); hgt = prof(z, [(-.08, .10), (0, .115), (.08, .090), (.16, .070), (.24, .045)]); X = np.stack([a_ / w, np.maximum(y - .0, -.02) / hgt, np.where(z > .08, (z - .08) / .165, (z - .08) / .165)], 1)
            d = (np.sum(np.abs(X) ** 3.2, 1) ** (1 / 3.2) - 1) * .058; d = blend(.02, d, cap(P, fo + [0, .09, 0], fo + [0, .135, 0], .058, .062)); return smax(np.minimum(d, smax(d - .010, y - .026, .004)), -y, .006)
        def shp(t, fl=fl): a_, y, z = fl(t['P']); e = sst(.35, .6, np.sin(a_ * 105 + pi / 2)) * np.exp(-((z - .125) / .036) ** 4) * (y > .035); k = value(t); c = ramp(k + .02, C['leather']); c = mix(c * (1 - .4 * np.exp(-((e - .5) / .3) ** 2))[:, None], ramp(k + .15, C['red']), e); c = mix(c, ramp(k - .16, C['leather']), sst(.031, .027, y)); return wear(t, c)
        lo, hi = around([fo - tu * .09, fo + tu * .25, fo + [0, .17, 0]], .12); lo[1] = -.02; add('shoe' + s, shoe, lo, hi, 230, Wt(**{'Foot_' + s: 1}), shp, h=.006)
    pel = lambda P: ell(P, J['hips'] + A([0, -.035, 0]), (.185, .13, .145)); add('seat', pel, (-.22, .78 + dy, -.18), (.22, 1.08 + dy, .18), 120, Wt(Hips=1), cloth('red'), h=.009)
    # ------------------------------------------------------------ the blessed halberd: +Y along the shaft, blade toward +X
    hb = Wt(Halberd=1); big = 1.34 if dota else 1.16; y0 = 1.10
    def shaft(P): r = np.hypot(P[:, 0], P[:, 2]); th = np.arctan2(P[:, 0], P[:, 2]); return smax(r - .0235 * poly(th, 8, PG) * (1 + .10 * np.exp(-((P[:, 1] + .80) / .03) ** 2)), np.maximum(P[:, 1] - y0 - .1, -.86 - P[:, 1]), .008)
    add('shaft', shaft, (-.05, -.9, -.05), (.05, 1.25, .05), 130, hb, cloth('wood', trim='gold', edge=lambda P: np.maximum(sst(-.76, -.77, P[:, 1]), 0)), h=(.0055, .012, .0055), group=1)
    def blade(P):
        q = (P - [0, y0 + .17, 0]) / big; X, Y = q[:, 0], q[:, 1]; hh = .062 + .215 * np.clip(X / .34, 0, 1.2) ** 1.9; e = .335 - 1.05 * Y ** 2; th_ = .021 * np.clip(1 - np.clip(X / np.maximum(e, .05), 0, 1) ** 2.2, .16, 1); a = smax(np.maximum((np.abs(Y) - hh) * .7, np.maximum(X - e, .0 - X)), np.abs(q[:, 2]) - th_, .004)
        u = -X; h2 = .060 * np.clip(1 - u / .27, 0, 1) ** .8; Y2 = Y + .55 * np.clip(u, 0, 1) ** 1.6; b = smax(np.maximum((np.abs(Y2) - h2) * .8, np.maximum(u - .26, -u)), np.abs(q[:, 2]) - .019 * np.clip(1 - np.abs(Y2) / np.maximum(h2, .004), .15, 1), .004)
        v = Y - .12; w = .044 * np.clip(prof(v, [(0, .5), (.10, 1.), (.46, 0)]), 0, 1); c = np.maximum((np.abs(X) - w) * .9, np.maximum(-v, v - .46)); c = smax(c, np.abs(q[:, 2]) - .024 * np.clip(1 - np.abs(X) / np.maximum(w, .003), .12, 1), .004)
        hole = np.max([np.maximum(np.abs(X - .135) - .010, np.abs(Y) - .042), ], 0); hole = np.minimum(hole, np.maximum(np.abs(X - .135) - .030, np.abs(Y - .010) - .010)); return np.minimum(np.minimum(smax(a, -hole, .003), b), c) * big
    def blp(t, c, k):
        q = (t['P'] - [0, y0 + .17, 0]) / big; X, Y = q[:, 0], q[:, 1]; e = .335 - 1.05 * Y ** 2 - X; k = k * .55 + .30 + .16 * np.sin(X * 9 + Y * 5 + .6) + .10 * (np.abs(t['N'][:, 2]) < .8) + (.10 if not dota else .02); c = ramp(k, C['steel']); c = mix(c, ramp(k + .28, C['steel']), sst(.050, .040, e) * (X > .08) * (.9 if not dota else .7)); c = c * (1 - .4 * np.exp(-((e - .048) / .006) ** 2) * (X > .08))[:, None]
        ho = np.minimum(np.maximum(np.abs(X - .135) - .010, np.abs(Y) - .042), np.maximum(np.abs(X - .135) - .030, np.abs(Y - .010) - .010)); return mix(c, ramp(k + .22, C['gold']), sst(.011, .007, ho))
    add('blade', blade, (-.32, y0 - .16, -.04), (.42, y0 + .85, .04), 640, hb, metal(extra=blp), h=(.006, .006, .0035), group=1, res=1.1)
    def sock(P): r = np.hypot(P[:, 0], P[:, 2]); th = np.arctan2(P[:, 0], P[:, 2]); return smax(r - prof(P[:, 1] - y0, [(-.10, .030), (-.03, .034), (0, .050), (.03, .036), (.24, .040), (.30, .056), (.34, .034)]) * poly(th, 8, PG), np.maximum(P[:, 1] - y0 - .33, y0 - .1 - P[:, 1]), .006)
    add('socket', sock, (-.08, y0 - .12, -.08), (.08, y0 + .36, .08), 190, hb, metal('gold'), h=.005, group=1)
    def tass(P): r = np.hypot(P[:, 0], P[:, 2]); th = np.arctan2(P[:, 0], P[:, 2]); return (r - prof(y0 - .05 - P[:, 1], [(-.01, 0), (.0, .040), (.05, .056), (.16, .072), (.21, .060), (.225, 0)]) * (1 + .14 * np.cos(th * 9))) * .7
    add('tassel', tass, (-.11, y0 - .30, -.11), (.11, y0 - .02, .11), 170, hb, cloth('red', 'yellow', lambda P: sst(-.3, .1, np.cos(np.arctan2(P[:, 0], P[:, 2]) * 9))), group=1)
    return parts, bones, grips

if __name__ == '__main__':
    import time; st = sys.argv[1]; out = sys.argv[2]; t0 = time.time(); T = 2048
    parts, bones, grips = build(st); print('sculpt %.0fs' % (time.time() - t0), sum(len(p['high'][1]) for p in parts), 'full,', sum(len(p['low'][1]) for p in parts), 'slim')
    R, t = bake(parts, T); print('bake %.0fs' % (time.time() - t0), len(R['I']), 'triangles')
    col = np.zeros((len(t['Y']), 3))
    for j, p in enumerate(parts):
        i = np.nonzero(t['pid'] == j)[0]
        if len(i): col[i] = p['paint']({k: v[i] for k, v in t.items() if isinstance(v, np.ndarray) and len(v) == len(t['Y'])})
    g = col @ A([.3, .59, .11])[:, None] * np.ones(3); h = sst(.0, 1.75, t['P'][:, 1]) if True else 0
    if st == 'dota': col = (g + (col - g) * .76) * (.60 + .36 * h)[:, None]; col[t['pid'] >= len(parts) - 5] *= 1.25
    img = sheet(t, col, 1024); R['group'] = A([p['group'] for p in parts])[R['pid']]; R['names'] = [p['name'] for p in parts]
    pickle.dump(dict(style=st, R=R, bones=bones, grips=grips, img=img, J=joints(STYLES[st])), open(out, 'wb')); print('done %.0fs' % (time.time() - t0))
