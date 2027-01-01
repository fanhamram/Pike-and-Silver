"""Bertrand Augustine, captain of the Company of the Helm: a landsknecht in slashed and puffed cloth with a blessed halberd.
python augustine.py out.pkl [final]

From the references: panes of cloth over billowing lining that sags above the knee, small cuts inside each pane, ribbons tied at the
joints, a hat with a split brim under ostrich plumes with gold spangles, a katzbalger with its S-shaped guard, very wide slashed shoes,
and a parade halberd: concave edge with cusps, ridged spike, down-turned beak, long straps, gilded etching, a red shaft studded with brass."""
from common import *
S = dict(hand=1.10, head=.96, puff=.86, waist=.84, leg=1.14, share=.70, ridge=.20, tris=.76, wide=.95)

def build():
    K = kit(S, lambda J, HC: [('Plume', 'Head', HC + A([.02, .16, -.10])), ('PlumeTip', 'Plume', HC + A([.02, .22, -.36]))])
    J, HC, H, hk, add, Wt, cloth, metal, value, up = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.cloth, K.metal, K.value, K.up
    wa, bw, pf, sh = S['waist'], S['wide'] * .6 + .4, S['puff'], S['share']; dy = up
    # ---- cloth cut in panes: how high the surface stands, where the outer cloth is, and where its piped edge runs
    def paned(th, v, n, off=0., rows=0, sag=None):
        u = (th / (2 * pi) * n + off) % 1; s = np.abs(u - .5) * 2; on, b = panes(th, n, sh, off); q = (u - .5) * 2 / sh; pipe = np.exp(-((s - sh + .07) / .045) ** 2)
        cut = np.zeros(len(th))
        if rows: w = (v * rows + .42 * q) % 1; cut = sst(.150, .095, np.abs(w - .5)) * sst(.66, .54, np.abs(q)) * sst(.02, .10, v) * sst(.98, .90, v)
        low = (1 - on) * (0 if sag is None else sag); return on * (1 - cut), b - .30 * cut + .12 * pipe + low, pipe
    # ------------------------------------------------------------ trunk
    tp = [(.94 + dy, .165 * wa), (1.06 + dy, .160 * wa), (1.13 + dy, .168 * wa), (1.25 + dy, .212 * bw), (1.36 + dy, .242 * bw), (1.45 + dy, .222 * bw), (1.52 + dy, .140), (1.57 + dy, .08), (1.60 + dy, .03)]
    def sec(P): return np.arctan2(P[:, 0], P[:, 2] / .80), np.hypot(P[:, 0], P[:, 2] / .80)
    def tpan(P): th, r = sec(P); return paned(th, (P[:, 1] - 1.04 - dy) / .36, 10, .5, 3)
    def belly(P): th, r = sec(P); return prof(P[:, 1], tp) + .035 * np.exp(-(th / .7) ** 2) * sst(1.0 + dy, 1.22 + dy, P[:, 1]) * sst(1.5 + dy, 1.34 + dy, P[:, 1])
    def trunk(P): th, r = sec(P); return smax((r - belly(P) * (1 + S['ridge'] * .42 * (tpan(P)[1] - .6))) * .75, np.maximum(P[:, 1] - 1.585 - dy, .95 + dy - P[:, 1]), .02)
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    add('doublet', trunk, (-.30, .93 + dy, -.26), (.30, 1.6 + dy, .28), 760, wT, cloth('red', 'yellow', lambda P: tpan(P)[0], trim='gold', edge=lambda P: .75 * sst(.5, .9, tpan(P)[2])), h=.0055, stuff={'red': 'damask', 'blue': 'damask'})
    # steel collar over the shoulders, gilt edges, an etched band, and the Company's helm on the breast
    gp = [(1.36 + dy, .268 * bw), (1.42 + dy, .274 * bw), (1.49 + dy, .230 * bw), (1.545 + dy, .150), (1.60 + dy, .112), (1.66 + dy, .122)]
    def gy(P): th = sec(P)[0]; return th, P[:, 1] + .055 * np.cos(2 * th) * sst(1.55 + dy, 1.40 + dy, P[:, 1]) - .02 * np.cos(th)
    def gorget(P):
        th, y = gy(P); r = np.hypot(P[:, 0] * .92, P[:, 2] / .90); R = prof(y, gp); lip = .012 * (np.exp(-((y - 1.387 - dy) / .013) ** 2) + np.exp(-((y - 1.645 - dy) / .012) ** 2)) + .005 * np.exp(-((y - 1.448 - dy) / .005) ** 2) + .012 * np.exp(-(th / .05) ** 2) * sst(1.40 + dy, 1.50 + dy, y)
        return smax(np.abs((r - R - lip) * .72) - .014, np.maximum(y - 1.66 - dy, 1.37 + dy - y), .012)
    def ge(t, c, k):
        th, y = gy(t['P']); e = np.maximum(sst(1.406 + dy, 1.401 + dy, y), sst(1.628 + dy, 1.633 + dy, y)); w = (y - 1.427 - dy) / .013; vine = sst(.40, .22, np.abs(w - .62 * np.sin(th * 22))) + sst(.30, .16, np.hypot(((th * 22 / pi) % 1 - .5) * 2.2, w + .55 * np.sign(np.sin(th * 22)))); e2 = np.clip(vine, 0, 1) * (np.abs(w) < 1.05)
        c = c * (1 - .28 * (np.abs(w) < 1.15))[:, None]; c = mix(c, tone(k + .08, 'gold'), e2 * .95); return dark(mix(c, tone(k + .06, 'gold'), e), e, .4)
    add('gorget', gorget, (-.33, 1.28 + dy, -.32), (.33, 1.70 + dy, .32), 900, Wt(Chest=lambda P: sst(1.64 + dy, 1.52 + dy, P[:, 1]) + .15, Neck=lambda P: sst(1.52 + dy, 1.64 + dy, P[:, 1])), metal(extra=ge, k0=-.10), h=.0055, res=1.1)
    zz = np.linspace(.05, .40, 1400); ec = A([0, 1.405 + dy, 0]); ec[2] = zz[np.nonzero(gorget(ec + zz[:, None] * A([0, 0, 1.])) < 0)[0].max()]; g_ = [(gorget((ec + d)[None])[0] - gorget((ec - d)[None])[0]) for d in np.eye(3) * .02]; en = nrm(A(g_)); ec = ec + en * .010; eu = np.cross(en, A([1., 0, 0]))
    def emb(P):
        q = P - ec; X, Y, Z = np.abs(q[:, 0]), q @ eu, q @ en; r = np.hypot(X, Y); d = smax(np.abs(Z + .008) - .018, r - .062, .004); d = np.minimum(d, np.hypot(r - .058, Z - .010) - .0065); hl = ell(np.stack([X, Y, Z], 1), (0, .006, .010), (.032, .036, .022)); hl = smin(hl, rbox(np.stack([X, Y, Z], 1), (0, -.018, .012), (.027, .018, .012), .006), .006)
        hl = smax(hl, -rbox(np.stack([X, Y, Z], 1), (0, .002, .034), (.024, .0036, .012), .001), .002); return np.minimum(d, np.minimum(hl, cap(np.stack([X, Y, Z], 1), (0, -.034, .020), (0, .044, .018), .0045)))
    def embp(t): q = t['P'] - ec; r = np.hypot(q[:, 0], q @ eu); Z = q @ en; c = metal('gold')(t); i = (r < .052) & (Z < .0135); c[i] = tone(value(t) + .02, 'blue')[i]; return glow(c, .8 * i + .4 * (r < .040) * ~i)
    add('emblem', emb, ec - .085, ec + .085, 420, Wt(Chest=1), embp, h=.0036, res=1.5)
    # skirt of the doublet: broad tabs with a gold edge and two cuts each
    hy = .985 + dy; NT = 10
    def tab(P): th, r = sec(P); u = (th / (2 * pi) * NT + .5) % 1; return th, r, (u - .5) * 2, (hy + .03 - P[:, 1]) / .18
    def tcut(P): th, r, s, v = tab(P); return sst(.035, .018, np.abs(np.abs(s) - .30 - .05 * np.sin(v * 9))) * sst(.30, .38, v) * sst(.80, .72, v)
    def skirt(P):
        th, r, s, v = tab(P); a = np.abs(s); R = .175 * wa + .088 * np.clip(v, 0, 1.2) ** .8 + .014 * np.sqrt(np.clip(1 - a * a, 0, 1)) - .004 * tcut(P) + .004 * np.exp(-((np.maximum(a, v + .16 * a ** 3 - .06) - .90) / .05) ** 2)
        return smax(smax(np.abs((r - R) * .78) - .011, np.maximum(-v, v - 1 + .16 * a ** 3) * .18, .008), (a - (.94 - .10 * v)) * .10, .008)
    side = lambda x: (lambda P: .45 * sst(0, 1., tab(P)[3]) * (P[:, 0] * x > .03))
    add('skirt', skirt, (-.30, .80 + dy, -.26), (.30, 1.03 + dy, .26), 1000, Wt(Hips=lambda P: 1 - .45 * sst(.0, 1., tab(P)[3]) * (np.abs(P[:, 0]) > .03), Thigh_L=side(1), Thigh_R=side(-1)),
        cloth('red', 'yellow', lambda P: 1 - tcut(P), trim='gold', edge=lambda P: np.maximum(sst(.80, .85, np.abs(tab(P)[2]) + .10 * tab(P)[3]), sst(.82, .87, tab(P)[3] + .16 * np.abs(tab(P)[2]) ** 3))), h=.0055, stuff={'red': 'damask'})
    # belt, buckle, purse, katzbalger
    def belt(P): th, r = sec(P); y = np.abs(P[:, 1] - 1.018 - dy); return smax(np.abs((r - .190 * wa - .003 * np.exp(-((y - .020) / .004) ** 2)) * .8) - .013, y - .027, .006)
    def beltp(t): th = np.arctan2(t['P'][:, 0], t['P'][:, 2] / .8); y = t['P'][:, 1] - 1.018 - dy; c = cloth('glove', k0=.04)(t); s = np.hypot(((th / .19) % 1 - .5) * .19 * .17, y); return dark(mix(c, metal('gold')(t), sst(.0095, .0075, s)), sst(.0105, .0065, s), .4)
    add('belt', belt, (-.24, .97 + dy, -.2), (.24, 1.06 + dy, .2), 260, Wt(Hips=1), beltp, h=.005)
    bz = .190 * wa * .8 + .012
    def buckle(P): d = smax(rbox(P, (0, 1.018 + dy, bz), (.048, .042, .014), .010), -rbox(P, (0, 1.018 + dy, bz + .02), (.028, .022, .03), .006), .004); d = np.minimum(d, cap(P, (-.034, 1.018 + dy, bz + .006), (.040, 1.018 + dy, bz + .012), .006, .004)); return np.minimum(d, np.min([ell(P, (a * .044, 1.018 + dy + b * .038, bz + .008), (.010, .010, .010)) for a in (-1, 1) for b in (-1, 1)], 0))
    add('buckle', buckle, (-.07, .96 + dy, bz - .03), (.07, 1.08 + dy, bz + .04), 260, Wt(Hips=1), metal('gold'), h=.0036, res=1.2)
    px = -.205 * wa; pc = A([px - .008, .925 + dy, .090])
    def purse(P): q = P - pc; d = blend(.02, ell(P, pc + [0, -.012, 0], (.050, .058, .046)), ell(P, pc + [0, .040, 0], (.030, .030, .030))); return np.minimum(d + .0035 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 9) * sst(-.06, .03, q[:, 1]), np.minimum(ring(P, pc + [0, .042, 0], (0, 1, 0), .029, .007), ell(P, pc + [0, -.078, 0], (.011, .017, .011))))
    def pursep(t): y = t['P'][:, 1] - pc[1]; g = np.maximum(sst(.008, .006, np.abs(y - .042)), sst(-.066, -.069, y)); return mix(cloth('leather')(t), metal('gold')(t), g)
    add('purse', purse, pc - .10, pc + .10, 260, Wt(Hips=1), pursep, h=.0045)
    sa, sb = A([.215 * wa, .985 + dy, .10]), A([.345, .74 + dy, -.36]); sd = nrm(sb - sa); sg = sa - sd * .02; sx = nrm(np.cross(sd, A([0, 1., 0]))); sy = np.cross(sx, sd)
    def loc(P): q = P - sg; return np.stack([q @ sx, q @ sy, q @ sd], 1)
    def sword(P):
        X = loc(P); z = X[:, 2]; w = np.interp(z, [0, .42, .50], [.029, .024, .012]); d = smax((np.hypot(X[:, 0] / .62, X[:, 1]) - w) * .62, np.maximum(-z - .01, z - .50), .01); d = np.minimum(d, smax((np.hypot(X[:, 0] / .7, X[:, 1]) - w - .005) * .7, np.minimum(np.abs(z - .10) - .014, np.abs(z - .455) - .040), .004)); g = np.hypot(X[:, 0], X[:, 1]) - np.interp(z, [-.14, -.03], [.021, .014]) - .002 * np.sin(z * 330); d = np.minimum(d, smax(g, np.maximum(-.135 - z, z), .004))
        return np.minimum(d, blend(.006, ell(X, (0, 0, -.148), (.036, .036, .016)), ell(X, (0, 0, -.162), (.018, .018, .012))))
    def swp(t): X = loc(t['P']); z = X[:, 2]; c = cloth('black', k0=.04)(t); c = mix(c, cloth('red')(t), (z < -.005) * (z > -.134)); return mix(c, metal('gold')(t), np.maximum(z < -.134, np.maximum(np.abs(z - .10) < .015, z > .414)))
    lo, hi = around([sa, sb, sg - sd * .19], .06); add('sword', sword, lo, hi, 420, Wt(Hips=1), swp, h=.005, stuff={'black': 'leather'})
    th_ = np.linspace(0, 2 * pi, 33); eight = np.stack([.066 * np.sin(th_), .038 * np.sin(2 * th_), 0 * th_], 1)
    def guard(P): X = loc(P); return np.minimum(np.min([cap(X, eight[i], eight[i + 1], .0105) for i in range(32)], 0), np.minimum(ell(X, (.066, 0, 0), (.016, .016, .016)), ell(X, (-.066, 0, 0), (.016, .016, .016))))
    lo, hi = around([sg], .1); add('guard', guard, lo, hi, 420, Wt(Hips=1), metal('gold'), h=.0042)
    # ------------------------------------------------------------ head
    wH = Wt(Head=lambda P: sst(HC[1] - .17, HC[1] - .09, P[:, 1]) + .02, Neck=lambda P: sst(HC[1] - .09, HC[1] - .17, P[:, 1]))
    add('head', lambda P: K.skull(P, scar=True), H(-.15, -.27, -.15), H(.15, .16, .18), 2000, wH, K.face('beard', scar=True), h=.0028, res=2.6)
    def beard(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = blend(.022, cap(X, H(.026, -.108, .098), H(.044, -.235, .140), .046 * hk, .016 * hk), cap(X, H(.044, -.225, .138), H(.062, -.285, .160), .017 * hk, .004 * hk)); d = blend(.022, d, cap(X, H(.100, .020, .012), H(.074, -.080, .066), .017 * hk, .036 * hk)); d = blend(.018, d, cap(X, H(.070, -.095, .080), H(.088, -.190, .098), .030 * hk, .008 * hk))
        m = blend(.010, cap(X, H(.006, -.055, .142), H(.056, -.072, .128), .0165 * hk, .0165 * hk), cap(X, H(.056, -.072, .128), H(.112, -.066, .100), .0160 * hk, .0105 * hk)); m = blend(.008, m, cap(X, H(.112, -.066, .100), H(.146, -.028, .088), .0105 * hk, .003 * hk)); gap = -ell(X, H(0, -.050, .160), A([.006, .012, .02]) * hk)
        lip = ell(X, H(0, -.082, .150), A([.024, .012, .03]) * hk); return np.minimum(smax(d, -lip, .008) + K.comb(P, 13, .007), smax(m, gap, .005) + K.comb(P, 17, .0035, 40))
    add('beard', beard, H(-.17, -.31, -.01), H(.17, .06, .20), 1100, Wt(Head=1), K.strands('beard'), h=.0042, res=1.5)
    def hair(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); q = (X - HC) / hk; d = ell(X, H(0, -.030, -.030), A([.133, .158, .124]) * hk); d = smax(d, np.maximum(q[:, 2] - .035 - .25 * np.maximum(q[:, 1], 0), -.150 + .012 * np.sin(q[:, 0] * 60) - q[:, 1]) * hk, .012); return blend(.012, d, ring(P, H(0, -.135, -.028), (0, 1, .1), .098 * hk, .020 * hk) + .5 * (q[:, 2] > .02)) + K.comb(P, 11, .007)
    add('hair', hair, H(-.17, -.19, -.18), H(.17, .15, .08), 560, Wt(Head=1), K.strands('beard', -.05), h=.005, res=1.1)
    # the hat: a wide brim split into lobes, each edged in gold with a lining puff between, tipped to one side
    ca, s1, cb, s2 = np.cos(-.26), np.sin(-.26), np.cos(-.13), np.sin(-.13); RH = A([[ca, -s1, 0], [s1, ca, 0], [0, 0, 1]]) @ A([[1, 0, 0], [0, cb, -s2], [0, s2, cb]]); HO = H(-.012, .085, -.008); NB = 9
    def hl(P): q = (P - HO) @ RH / hk; return q, np.arctan2(q[:, 0], q[:, 2]), np.hypot(q[:, 0], q[:, 2])
    def lobe(th, r): s = np.abs((th / (2 * pi) * NB) % 1 - .5) * 2; ro = np.sqrt(np.clip(1 - s ** 2, 0, 1)); R = .222 + .042 * ro; return s, ro, R
    def brimy(th, r): return .012 + .058 * sst(.12, .27, r) + .016 * np.cos(2 * th + 1)
    def brim(P):
        q, th, r = hl(P); s, ro, R = lobe(th, r); lip = .006 * np.exp(-((np.maximum(s * .235, r) - np.minimum(R, .235 + .03 * ro) + .012) / .007) ** 2); d = smax(np.abs(q[:, 1] - brimy(th, r)) - .009 - .010 * ro * sst(.27, .20, r) - lip, r - R, .012); return smax(d, (s - .90) * r * .33 * (r > .150) - .02 * (r <= .150), .007) * .8 * hk
    def brp(t):
        q, th, r = hl(t['P']); s, ro, R = lobe(th, r); e = np.maximum(sst(R - .020, R - .014, r), sst(.72, .78, s) * sst(.150, .160, r)); k = value(t) - .08; c = tone(k + .04 * np.sin(r * 160 + 3 * s), 'red'); w = sst(.10, .06, np.abs(((r - .165) / .022) % 1 - .5)) * (s < .34) * (r > .165) * (r < .22); c = dark(mix(c, tone(k + .02, 'yellow'), w), w); return dark(mix(c, tone(k + .10, 'gold'), e), e, .42)
    add('brim', brim, HO - .33, HO + .33, 1700, Wt(Head=1), brp, h=(.0055, .0045, .0055), res=1.2, stuff={'red': 'felt'})
    def under(P): q, th, r = hl(P); b = .5 + .5 * np.cos(th * NB); return smax(np.abs(q[:, 1] - brimy(th, r) + .004) - .006 - .012 * b, np.maximum(r - .222 - .012 * b, .13 - r), .010) * .7 * hk
    add('brim_lining', under, HO - .30, HO + .30, 700, Wt(Head=1), cloth('yellow', k0=-.12), h=(.0065, .005, .0065), res=.7)
    def cp(P): q, th, r = hl(P); return q, th, r, paned(th, np.zeros(len(P)), 8)
    def crown(P): q, th, r, p = cp(P); return smax(ell(q, (0, .045, 0), (.152, .082, .152)) - .016 * (p[1] - .6) * sst(.02, .07, r), -q[:, 1] - .02, .01) * hk
    add('crown', crown, HO - .21 * hk, HO + .21 * hk, 520, Wt(Head=1), cloth('red', 'yellow', lambda P: np.maximum(cp(P)[3][0], sst(.05, .03, hl(P)[2])), k0=-.10, trim='gold', edge=lambda P: .7 * sst(.5, .9, cp(P)[3][2]) * sst(.03, .06, hl(P)[2])), res=1.15, stuff={'red': 'felt'})
    def band(P):
        q, th, r = hl(P); d = np.hypot(np.abs(r - .152), np.abs(np.abs(q[:, 1] - .046) - .012)) - .0075; d = np.minimum(d, smax(np.abs(r - .150) - .007, np.abs(q[:, 1] - .046) - .013, .003)); a = (th / (2 * pi) * 16) % 1 - .5; return np.minimum(d, np.sqrt((a * .058) ** 2 + (r - .158) ** 2 + (q[:, 1] - .046) ** 2) - .0085) * hk
    def bandp(t): q, th, r = hl(t['P']); a = (th / (2 * pi) * 16) % 1 - .5; g = np.hypot(a * .058, q[:, 1] - .046) < .0085; c = metal('gold')(t); c[g] = tone(value(t) + .12, 'white')[g]; return c
    add('band', band, HO - .2 * hk, HO + .2 * hk, 480, Wt(Head=1), bandp, h=.0042, res=1.1)
    def knot(P): c = H(-.085, .125, .118); q = P - c; d = ell(P, c, (.022, .022, .018)); return np.minimum(d, np.min([ring(P, c + A([np.cos(a) * .034, np.sin(a) * .034, -.004]), nrm(A([-np.sin(a), np.cos(a), .9])), .019, .0085, 1.6) for a in np.arange(5) / 5 * 2 * pi + .3], 0))
    # great ostrich plumes: soft barbs in clumps, a pale spine set with gold spangles
    PL = [('white', [(.02, .10, -.07), (.05, .26, -.10), (.07, .335, -.24), (.05, .25, -.41), (.02, .10, -.46), (.0, .04, -.40)], .118), ('blue', [(-.05, .09, -.05), (-.14, .20, -.09), (-.24, .23, -.20), (-.30, .11, -.32), (-.29, -.02, -.32)], .100), ('yellow', [(.08, .09, -.05), (.17, .21, -.09), (.25, .22, -.20), (.31, .09, -.31), (.29, -.03, -.31)], .100),
          ('red', [(-.02, .10, -.09), (-.05, .22, -.19), (-.09, .20, -.34), (-.11, .05, -.43), (-.09, -.08, -.40)], .092), ('white', [(.05, .10, -.08), (.12, .19, -.20), (.17, .13, -.35), (.17, -.02, -.41)], .084)]
    for n_, (col, pts, wd) in enumerate(PL):
        cv = curve([H(*p) for p in pts], 26); sd_ = nrm(np.cross(nrm(cv[12] - cv[0]), nrm(cv[-1] - cv[12]))); L_ = np.linalg.norm(np.diff(cv, axis=0), axis=1).sum() / hk
        def parts_(P, cv=cv, sd_=sd_, wd=wd, L_=L_):
            T, O, D = along(P, cv); s = O @ sd_ / hk; n = np.einsum('ij,ij->i', O, np.cross(D, sd_)) / hk; a = np.abs(s) / wd; ph = T * L_ * 15 - a * 1.1 + .15 * np.sign(s); return T, s, n, a, ph, np.einsum('ij,ij->i', O, D)
        def pl(P, wd=wd, f=parts_):
            T, s, n, a, ph, e = f(P); clump = np.abs((ph % 1) - .5) * 2; w = wd * prof(T, [(0, .20), (.12, .60), (.45, 1.), (.8, 1.), (1, .72)]) * (1 - .26 * clump ** 3 * sst(.3, .8, a)); sp = np.exp(-(s / .007) ** 2); th = .013 + .013 * (1 - np.clip(np.abs(s) / w, 0, 1)) + .006 * (1 - clump ** 2) * sst(.12, .4, a) + .006 * sp
            return (np.sqrt((s / w) ** 2 + ((n + .30 * s * s / wd) / th) ** 2 + (e / .05) ** 2) - 1) * th * .72 * hk
        def pp(t, col=col, f=parts_):
            T, s, n, a, ph, e = f(t['P']); k = value(t) + .04 + .12 * np.cos(ph * 2 * pi) * sst(.1, .5, a) + .05 * np.sin(ph * 6 * pi) * sst(.2, .6, a) - .10 * sst(.35, .05, a) + .10 * sst(.6, 1., a); c = tone(k, col); c = mix(c, tone(k + .24, 'white'), sst(.075, .040, a)); g = np.hypot(((T * 9) % 1 - .5) * .075, s) ; m = (T > .12) * sst(.0085, .0065, g); return dark(mix(c, tone(.62 + .8 * (.01 - g) / .01 * .3, 'gold'), m), m, .5)
        lo, hi = around(cv, .11); add('plume%d' % n_, pl, lo, hi, 700, Wt(Head=lambda P, c=cv: sst(.18, .02, along(P, c)[0]) + 1e-3, Plume=lambda P, c=cv: sst(.02, .2, along(P, c)[0]) * sst(.8, .4, along(P, c)[0]), PlumeTip=lambda P, c=cv: sst(.4, .8, along(P, c)[0])), pp, h=.0055, stuff={'white': 'feather', 'blue': 'feather', 'yellow': 'feather', 'red': 'feather'})
    add('knot', knot, H(-.18, .04, .04), H(.0, .21, .19), 420, Wt(Head=1), cloth('blue', k0=.05), h=.0045)
    # ------------------------------------------------------------ limbs
    def bow(c, out, down, r=1.):
        "a ribbon tied in a bow: two loops, a knot and two tails"
        c, out = A(c, float), nrm(A(out, float)); dn = nrm(A(down, float) - out * (out @ A(down, float))); sd_ = np.cross(out, dn)
        def f(P):
            d = ell(P, c + out * .010 * r, A([.017, .017, .017]) * r)
            for s in (1, -1):
                o = c + sd_ * s * .043 * r - dn * .012 * r + out * .012 * r; q = P - o; X = np.stack([q @ sd_ / 1.55, q @ dn, q @ out], 1) / r; d = np.minimum(d, smax(np.abs(np.hypot(X[:, 0], X[:, 1]) - .019) - .0055, np.abs(X[:, 2]) - .013, .005) * r)
                T, O, D = along(P, curve([c + out * .006 * r, c + (dn * .045 + sd_ * s * .018 + out * .014) * r, c + (dn * .085 + sd_ * s * .036 + out * .004) * r, c + (dn * .120 + sd_ * s * .030 + out * .012) * r], 12)); w = O @ sd_; d = np.minimum(d, np.maximum(smax(np.abs(w) - (.009 + .008 * T) * r, np.sqrt(np.maximum((O * O).sum(1) - w * w, 0)) - .0048 * r, .003), T * 0 - 1 + (T >= .999) * (1 + (P - c) @ dn - .118 * r)))
            return d
        return f, around([c + dn * .06 * r], .115 * r)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr); main, lin, rib = ('blue', 'white', 'red') if x > 0 else ('red', 'yellow', 'blue')
        def puff(L, pts, n, v0, v1, rows, off=.25, sag=0.):
            def pn(P): t, r, th = L(P); v = (t - v0) / (v1 - v0); return t, r, th, paned(th, v, n, off, rows, sag * sst(.35, .9, v))
            def f(P): t, r, th, p = pn(P); R = prof(t, pts) * pf; w = noise(P * [1, 1, 1], 34) - .5; return (r - R * (1 + S['ridge'] * (p[1] - .7)) - .006 * w * sst(.03, .10, R)) * .60
            return f, dict(on=lambda P: pn(P)[3][0], edge=lambda P: .8 * sst(.45, .9, pn(P)[3][2]) * sst(.05, .08, L(P)[1]))
        f, c = puff(U, [(-.55, 0), (-.46, .075), (-.2, .150), (.12, .174), (.40, .142), (.54, .070), (.60, 0)], 7, -.45, .5, 3); lo, hi = around([U.at(-.5), U.at(.6)], .2)
        add('puffA' + s, f, lo, hi, 950, Wt(**{ua: .82, 'Chest': lambda P, U=U: .9 * sst(.15, -.45, U(P)[0])}), cloth(main, lin, trim='gold', **c), h=.0055, stuff=dict(red='damask', blue='damask'))
        f, c = puff(U, [(.46, 0), (.52, .075), (.68, .124), (.88, .120), (1.02, .068), (1.08, 0)], 6, .5, 1.05, 2); lo, hi = around([U.at(.45), U.at(1.1)], .15)
        add('puffB' + s, f, lo, hi, 560, Wt(**{ua: lambda P, U=U: sst(1.15, .8, U(P)[0]) + .02, fa: lambda P, U=U: .6 * sst(.8, 1.1, U(P)[0])}), cloth(main, lin, trim='gold', **c), h=.0055, stuff=dict(red='damask', blue='damask'))
        def tie(P, U=U): t, r, th = U(P); return smax(np.abs(r - .078 * pf - .003 * np.sin(th * 14)) - .013, np.abs(t - .52) * U.L - .015, .008)
        bf, (bl, bh) = bow(U.at(.52, 0, 0) + nrm(A([x, .75, .25])) * .088 * pf, (x, .75, .25), A([.3 * x, -1, .2]), 1.15); f = lambda P, a=tie, b=bf: np.minimum(a(P), b(P)); lo, hi = around([U.at(.5)], .10); add('tie' + s, f, np.minimum(lo, bl), np.maximum(hi, bh), 620, Wt(**{ua: 1}), cloth(rib, k0=.05), h=.0045)
        # a plain fitted sleeve, a quiet place between the puffs and the hand
        def fore(P, F=F): t, r, th = F(P); R = prof(t, [(-.18, .02), (-.08, .070), (.12, .084), (.45, .072), (.95, .053), (1.0, .05)]) * (.5 + .5 * pf); w = np.abs(np.sin(t * 9 + .8 * np.sin(th + 1))) ** .8 * sst(.7, .1, t); return smax((r - R * (1 + .07 * w)) * .8, np.maximum(t - 1, -.2 - t) * F.L, .01)
        lo, hi = around([F.at(-.2), F.at(1)], .12); add('sleeve' + s, fore, lo, hi, 300, Wt(**{fa: lambda P, F=F: sst(-.2, .1, F(P)[0]) + .1, ua: lambda P, F=F: .6 * sst(.1, -.2, F(P)[0])}), cloth(lin, k0=-.04))
        def ct(P, F=F): t, r, th = F(P); return t, r, th, .60 + .035 * np.cos(4 * th)
        def cuff(P, ct=ct, F=F): t, r, th, e = ct(P); R = prof(t, [(.56, .116), (.74, .090), (.95, .062), (1.02, .060)]) * (.6 + .4 * S['hand']) + .005 * np.exp(-((t - e - .045) / .022) ** 2) + .004 * np.exp(-((t - .955) / .015) ** 2); return smax(np.abs((r - R) * .85) - .010, np.maximum(e - t, t - 1.03) * F.L, .008)
        def cuffp(t, ct=ct): u, r, th, e = ct(t['P']); k = value(t) + .05; c = tone(k, 'glove'); g = np.maximum(sst(e + .085, e + .075, u), .0 + sst(.02, .012, np.abs(u - .955))); st = (np.abs(u - e - .115) < .008) * (np.sin(th * 46) > -.1); c = mix(c, tone(k + .22, 'leather'), st * .8); d = np.abs(np.abs(((th / (2 * pi) * 4) % 1) - .5) * .5 + np.abs(u - .82) * .9 - .10); c = mix(c, tone(k + .16, 'leather'), sst(.014, .007, d)); return dark(mix(c, tone(k + .08, 'gold'), g), g, .4)
        lo, hi = around([F.at(.5), F.at(1.05)], .16); add('cuff' + s, cuff, lo, hi, 460, Wt(**{fa: 1}), cuffp, h=.005)
        K.fist(s, x, F, Wr)
        # wide breeches: heavy panes with the lining sagging out over the knee
        main, lin, rib = ('red', 'yellow', 'white') if x > 0 else ('blue', 'white', 'red'); T = Limb(Th + A([0, .02, 0]), Kn); f, c = puff(T, [(-.30, .02), (-.16, .115), (.2, .148), (.58, .172), (.84, .162), (1.0, .090), (1.07, 0)], 7, -.1, 1.0, 4, sag=.42); lo, hi = around([T.at(-.3), T.at(1.1)], .22)
        add('breech' + s, f, lo, hi, 1050, Wt(**{'Hips': lambda P, T=T: sst(.28, -.12, T(P)[0]), 'Thigh_' + s: lambda P, T=T: sst(-.12, .28, T(P)[0]) + .02, 'Shin_' + s: lambda P, T=T: .55 * sst(.80, 1.1, T(P)[0])}), cloth(main, lin, trim='gold', **c), h=.006, stuff=dict(red='damask', blue='damask'))
        Q = Limb(Kn, An)
        def garter(P, Q=Q): t, r, th = Q(P); return smax(np.abs(r - .083 - .003 * np.sin(th * 13)) - .013, np.abs(t - .06) * Q.L - .020, .008)
        bf, (bl, bh) = bow(Q.at(.06, .094 * x, .03), (x, .1, .35), (0, -1, 0), 1.45); f = lambda P, a=garter, b=bf: np.minimum(a(P), b(P)); lo, hi = around([Q.at(.06)], .11); add('garter' + s, f, np.minimum(lo, bl), np.maximum(hi, bh), 640, Wt(**{'Shin_' + s: 1}), cloth(rib, k0=.06), h=.0048)
        # plain hose, left quiet so the eye goes up
        def calf(P, Q=Q): t, r, th = Q(P); R = prof(t, [(-.1, .05), (0, .074), (.28, .084), (.72, .054), (1.0, .049), (1.15, .05)]); w = np.abs(np.sin(t * 26 + 1.5 * np.sin(th))) ** .8 * (sst(.80, .98, t) + sst(.2, .05, t)); return smax((r - R * (1 + .17 * np.clip(-np.cos(th), 0, 1) * np.exp(-((t - .3) / .25) ** 2) + .05 * w)) * .85, np.maximum(t - 1.12, -.1 - t) * Q.L, .01)
        lo, hi = around([Q.at(-.1), Q.at(1.15)], .12); add('calf' + s, calf, lo, hi, 420, Wt(**{'Shin_' + s: lambda P, Q=Q: sst(1.1, .9, Q(P)[0]) + .05, 'Foot_' + s: lambda P, Q=Q: sst(.9, 1.1, Q(P)[0])}), cloth('white' if x > 0 else 'yellow', k0=-.08))
        # the "cow's mouth" shoe: very wide at the toe, slashed, with a strap over the instep
        fo = A([An[0], 0, An[2]]); tu = nrm(A([.16 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu)
        def fl(P, fo=fo, tu=tu, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu
        def slit(P, fl=fl): a_, y, z = fl(P); w = np.interp(z, [.10, .22], [.030, .034]); u = (a_ / w) % 1 - .5; return sst(.20, .12, np.abs(u)) * sst(.092, .104, z) * sst(.178, .166, z) * (np.abs(a_) < w * 2.4) * (y > .02)
        def shoe(P, fl=fl, fo=fo, slit=slit):
            a_, y, z = fl(P); w = prof(z, [(-.075, .044), (0, .055), (.12, .086), (.19, .098), (.235, .084)]); hg = prof(z, [(-.08, .10), (0, .115), (.08, .088), (.16, .066), (.24, .046)]); X = np.stack([a_ / w, np.maximum(y, -.02) / hg, (z - .08) / .165], 1); d = (np.sum(np.abs(X) ** 3.2, 1) ** (1 / 3.2) - 1) * .058 + .006 * slit(P); d = blend(.02, d, cap(P, fo + [0, .09, 0], fo + [0, .125, 0], .056, .058))
            d = np.minimum(d, smax(d - .008, np.abs(z - .052 - .25 * (y - .08)) - .012, .003)); d = np.minimum(d, ring(P, fo + [0, .135, 0], (0, 1, 0), .056, .010)); return smax(np.minimum(d, smax(d - .010, y - .022, .004)), -y, .006)
        def shp(t, fl=fl, slit=slit): a_, y, z = fl(t['P']); e = slit(t['P']); k = value(t) + .08; c = tone(k, 'black'); c = dark(mix(c, tone(k + .10, 'red'), e), e, .4); g = (np.abs(z - .052 - .25 * (y - .08)) < .0125) * (y > .03); c = mix(c, tone(k + .02, 'leather'), g); return mix(c, tone(k - .04, 'glove'), sst(.024, .020, y))
        lo, hi = around([fo - tu * .09, fo + tu * .25, fo + [0, .17, 0]], .12); lo[1] = -.02; add('shoe' + s, shoe, lo, hi, 560, Wt(**{'Foot_' + s: 1}), shp, h=.005, stuff=dict(black='leather'))
    add('seat', lambda P: ell(P, J['hips'] + A([0, -.035, 0]), (.185, .13, .145)), (-.22, .78 + dy, -.18), (.22, 1.08 + dy, .18), 120, Wt(Hips=1), cloth('red'), h=.009)
    # ------------------------------------------------------------ the blessed halberd: +Y along the shaft, blade toward +X
    hb = Wt(Weapon=1); big = 1.22; y0 = 1.10; oct_ = lambda th, k=1.: poly(th, 8, k)
    def pol(P): return np.hypot(P[:, 0], P[:, 2]), np.arctan2(P[:, 0], P[:, 2])
    def stud(P): r, th = pol(P); a = ((th / (pi / 2)) % 1 - .5) * (pi / 2) * .024; b = ((P[:, 1] / .062 + .5 * (np.floor(th / (pi / 2)) % 2)) % 1 - .5) * .062; return np.hypot(a, b)
    def shaft(P): r, th = pol(P); y = P[:, 1]; b = .006 * np.exp(-((y + .79) / .035) ** 4) + .004 * (np.exp(-((y + .40) / .012) ** 4) + np.exp(-((y - .62) / .012) ** 4)); return smax(r - .0235 * oct_(th) - b - .003 * sst(.009, .004, stud(P)) * (y > -.38) * (y < .60), np.maximum(y - y0 - .1, -.86 - y), .008)
    def shp_(t): y = t['P'][:, 1]; k = value(t) + .02; mid = (y > -.40) * (y < .62); c = np.where(mid[:, None], tone(k, 'red'), tone(k + .04, 'wood')); c = mix(c, tone(k + .22, 'gold'), mid * sst(.0085, .006, stud(t['P']))); return mix(c, metal('gold')(t), np.maximum(y < -.745, np.maximum(np.abs(y + .40) < .013, np.abs(y - .62) < .013)))
    add('shaft', shaft, (-.05, -.9, -.05), (.05, 1.25, .05), 420, hb, shp_, h=(.0045, .008, .0045), group=1)
    def bl(P): q = (P - [0, y0 + .17, 0]) / big; return q[:, 0], q[:, 1], q[:, 2]
    def edge(Y): return .335 + .16 * np.abs(Y) - .35 * np.maximum(np.abs(Y) - .24, 0)   # a shallow hollow in the middle, the points forward
    def half(X): return .060 + .215 * np.clip(X / .34, 0, 1.2) ** 1.8 - .022 * np.exp(-((X - .150) / .016) ** 2) + .012 * np.exp(-((X - .118) / .016) ** 2)
    def cross(X, Y): return np.minimum(np.maximum(np.abs(X - .135) - .009, np.abs(Y) - .040), np.maximum(np.abs(X - .135) - .028, np.abs(Y - .010) - .009))
    def blade(P):
        X, Y, Z = bl(P); e = edge(Y); hh = half(X); bev = sst(.0, .055, e - X); th = .004 + .013 * bev + .005 * sst(.0, .012, hh - np.abs(Y)) * bev; a = smax(np.maximum((np.abs(Y) - hh) * .7, np.maximum((X - e) * .9, -X)), np.abs(Z) - th, .003); a = np.minimum(a, smax(np.hypot(X - .135, Y) - .062, np.abs(Z) - .024 - .003 * np.exp(-((np.hypot(X - .135, Y) - .056) / .004) ** 2), .004))
        u = -X; h2 = .062 * np.clip(1 - u / .29, 0, 1) ** .7 + .016 * np.exp(-((u - .10) / .014) ** 2); Y2 = Y + 1.05 * np.clip(u - .02, 0, 1) ** 1.7; b = smax(np.maximum((np.abs(Y2) - h2) * .7, np.maximum(u - .28, -u)), np.abs(Z) - .020 * np.clip(1 - np.abs(Y2) / np.maximum(h2, .004), .15, 1), .003)
        v = Y - .12; w = np.clip(prof(v, [(0, .018), (.05, .020), (.085, .046), (.14, .040), (.50, 0)]), 0, 1); c = np.maximum((np.abs(X) - w) * .9, np.maximum(-v, v - .50)); c = smax(c, np.abs(Z) - .027 * np.clip(1 - np.abs(X) / np.maximum(w, .003), .10, 1), .003); return np.minimum(np.minimum(smax(a, -cross(X, Y), .003), b), c) * big
    def scroll(X, Y):
        "gilded vines etched in the steel"
        d = np.full(len(X), 9.)
        for cx, cy, r0, tn, a0, f in ((.215, .125, .046, 1.5, 2.6, 1), (.255, .045, .030, 1.3, 3.6, -1), (.085, .055, .020, 1.2, 1., 1), (.225, .205, .024, 1.2, 3., -1)):
            for g in (1, -1): dx, dy_ = X - cx, Y * g - cy; r = np.hypot(dx, dy_); an = (np.arctan2(dy_, dx) * f - a0) / (2 * pi); k = r / r0 * tn; d = np.minimum(d, np.where(r < r0, np.abs(((k - an + .5) % 1) - .5) / tn * r0, np.abs(r - r0) + .004 * 0 + (r - r0)))
        return d
    def blp(t, c, k):
        X, Y, Z = bl(t['P']); e = edge(Y) - X; ax = (X > .02) * (np.abs(Y) < half(X) + .02) * (e > -.02); flat = np.abs(t['N'][:, 2]) > .75; k = k * .5 + .30 + .14 * np.sin(X * 9 + Y * 5 + .6) + .12 * ~flat; c = tone(k, 'steel'); c = c * (1 - .22 * ax * sst(.052, .062, e))[:, None]
        g = ax * sst(.066, .072, e) * sst(.006, .014, half(X) - np.abs(Y)) * (np.hypot(X - .135, Y) > .066) * sst(.0042, .0022, scroll(X, Y)); c = glow(mix(c, tone(k + .16, 'gold'), g), g); c = mix(c, tone(k + .24, 'steel'), ax * sst(.050, .040, e)); c = c * (1 - .4 * np.exp(-((e - .054) / .005) ** 2) * ax)[:, None]
        r = np.hypot(X - .135, Y); disc = (r < .063) * (X > .02) * (np.abs(Z) > .017); c = mix(c, tone(k + .06, 'gold'), disc); ho = cross(X, Y); c = glow(mix(c, tone(.95 - 12 * np.clip(ho, 0, .1), 'yellow'), (X > .02) * sst(.016, .004, ho)), (X > .02) * np.maximum(sst(.016, .004, ho), .35 * disc)); v = Y - .12; sp = (v > .06) * (np.abs(X) < .06); return mix(c, tone(k + .10, 'gold'), sp * (v < .12) * sst(.006, .003, np.abs(np.abs(X) - .024 + .1 * (v - .06))))
    add('blade', blade, (-.36, y0 - .22, -.04), (.45, y0 + .97, .04), 2300, hb, metal(extra=blp), h=(.0045, .0045, .003), group=1, res=1.35)
    def sock(P): r, th = pol(P); y = P[:, 1] - y0; d = smax(r - prof(y, [(-.10, .030), (-.03, .034), (-.015, .050), (.01, .050), (.03, .036), (.24, .040), (.275, .058), (.30, .058), (.36, .030)]) * oct_(th), np.maximum(y - .35, -.1 - y), .005); lang = np.maximum(np.maximum(np.abs(P[:, 0]) - .012, np.abs(np.abs(P[:, 2]) - .025) - .006), np.maximum(y, -.46 - y)); return np.minimum(d, lang)
    def sockp(t): y = t['P'][:, 1] - y0; c = metal('gold')(t); s = metal('steel')(t); b = (y < -.10); nail = np.hypot(t['P'][:, 0], ((y / .11) % 1 - .5) * .11); return mix(mix(c, s, b), c, b * sst(.0075, .006, nail))
    add('socket', sock, (-.08, y0 - .48, -.08), (.08, y0 + .37, .08), 620, hb, sockp, h=(.0045, .006, .0045), group=1)
    def tass(P): r, th = pol(P); v = y0 - .05 - P[:, 1]; tw = th + v * 3; return np.minimum((r - prof(v, [(-.01, 0), (0, .040), (.05, .058), (.16, .078), (.215, .070), (.235, 0)]) * (1 + .13 * np.cos(tw * 11))) * .65, np.minimum(ring(P, (0, y0 - .062, 0), (0, 1, 0), .044, .010), ring(P, (0, y0 - .090, 0), (0, 1, 0), .050, .008)))
    def tasp(t): r, th = pol(t['P']); v = y0 - .05 - t['P'][:, 1]; o = sst(-.3, .1, np.cos((th + v * 3) * 11)); c = cloth('red', 'yellow', lambda P: o)(t); return mix(c, metal('gold')(t), (v < .049) * (r > .042))
    add('tassel', tass, (-.12, y0 - .31, -.12), (.12, y0 - .02, .12), 560, hb, tasp, h=.005, group=1)
    return K

if __name__ == '__main__': finish('Augustine', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
