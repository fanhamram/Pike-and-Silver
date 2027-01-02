"""The fairies who dance round everyone the Fairy Tune bewilders. Each stands as high as a man's knee.  python piper_fairy.py out.pkl [1] [final]     1: the lad, otherwise the lass
In 1600 or so fairies dance in rings by moonlight, and whoever steps into the ring loses the way and the night (Shakespeare's Dream; the tales of Skye). They dress in what grows: a gown of petals and a garland, or a jerkin of leaves and a
foxglove for a cap, which is the fairies' own flower in Gaelic and in English. Wings came later to them in pictures. They have them here, like a mayfly's, so that they are seen for what they are from above."""
from common import *
RAMPS.update(fey=['14401c', '2f7a22', '66b428', 'a2dc40', 'd2f268', 'f0ffb0', 'feffec'], petal=['3c1050', '74248a', 'b048c0', 'de7ee0', 'f4b4f0', 'fddcfa', 'ffffff'], wing=['2c6a50', '58a874', '96d890', 'c8f4a0', 'e8ffc0', 'f8ffe4', 'ffffff'], flax=['6a3410', 'a86418', 'dc9a2c', 'f8c84c', 'ffe684', 'fff6c4', 'ffffff'],
             fair=['6a3038', 'b06a56', 'e6a07c', 'fcc8a0', 'ffe0c2', 'fff0e0', 'ffffff'], oak=['20100c', '4c2818', '804a24', 'b47434', 'dca050', 'f4cc86', 'fff0cc'])
from surface import MATERIAL, FEEL
MATERIAL.update(fey='leaf', petal='leaf', wing='ghost', flax='hair', fair='skin', oak='hair'); FEEL.setdefault('ghost', (.50, 0))
S = dict(hand=1., head=1.42, leg=.98, wide=.74, arm=.96, sunk=.02, ahead=.01, tris=.5)

def own(J, HC):
    c = J['chest']; return [('WingL', 'Chest', c + [.045, .12, -.095]), ('WingR', 'Chest', c + [-.045, .12, -.095]), ('Hair', 'Head', HC + [0, .12, -.07])]
def build(lad=False):
    K = kit(S, own); J, add, Wt, H, HC = K.J, K.add, K.Wt, K.H, K.HC; value = lambda t: .80 * K.value(t) - .05   # deep colours, because the sun of the game and their own light wash them out
    up = K.up; hk = S['head']; sec = lambda P: (np.arctan2(P[:, 0], P[:, 2]), np.hypot(P[:, 0], P[:, 2] / .84)); lit = lambda c, m: glow(c, m)
    body_ = [(.92, .135), (1.00, .128), (1.10, .100), (1.22, .116), (1.34, .125), (1.43, .100), (1.50, .058), (1.58, .046)]
    wT = Wt(Hips=lambda P: sst(1.14 + up, 1.00 + up, P[:, 1]), Spine=lambda P: sst(1.0 + up, 1.12 + up, P[:, 1]) * sst(1.32 + up, 1.2 + up, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.2 + up, 1.32 + up, P[:, 1]))
    def trunk(P): th, r = sec(P); y = P[:, 1] - up; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(.05, smax((r - prof(y, body_)) * .85, y - 1.60, .02), cap(X, A([.05, 1.43 + up, -.005]), J['shoulder'] + [-.01, -.008, 0], .055, .050))
    col = 'fey' if lad else 'petal'
    def bodice(t):
        P = t['P']; th, r = sec(P); y = P[:, 1] - up; k = value(t) + .10; c = tone(k, col); sk = sst(1.492, 1.498, y + .030 * np.cos(th)); c = mix(c, tone(k, 'fair'), sk); v = np.exp(-((np.abs(P[:, 0]) - .035) / .005) ** 2) * (P[:, 2] > 0) * (1 - sk); return lit(mix(c, tone(k + .3, 'wing'), v * .7), .25 * (1 - sk))
    add('body', trunk, (-.30, .90 + up, -.20), (.30, 1.62 + up, .20), 620, wT, bodice, h=.010)
    # ---- a skirt of petals, or of oak leaves: two rows that lie over each other like tiles
    n = 7
    def skirt(P):
        th, r = sec(P); y = P[:, 1] - up; d = None
        for row, (top, low, flare) in enumerate(((1.085, .70, .215), (1.10, .87, .165))):
            u = np.clip((top - y) / (top - low), 0, 1.3); a = (th * n / (2 * pi) + .5 * row) % 1 - .5; R = .098 + flare * u ** .8 + .020 * (np.cos(a * 2 * pi)) * u - .012 * row * 0 + .014 * row; ragged = (.012 * np.abs(np.sin(u * 15)) if lad else 0); end = low + .115 * (np.abs(a) * 2) ** 1.9 + ragged
            q = smax(smax(np.abs(r - R) * .62 - .0085, end - y, .008), y - top, .01); d = q if d is None else np.minimum(d, q)
        return d
    def petals(t):
        P = t['P']; th, r = sec(P); y = P[:, 1] - up; k = value(t) + .12 - .12 * sst(1.08, .80, y); a = (th * n / (2 * pi)) % 1 - .5; b = (th * n / (2 * pi) + .5) % 1 - .5; c = tone(k, col); e = sst(.95, .80, y); c = mix(c, tone(k + .16, 'wing' if lad else 'flax'), e * .55)
        v = np.exp(-(np.minimum(np.abs(a), np.abs(b)) * 2 * pi / n * r / .0055) ** 2); return lit(mix(c, tone(k + .25, 'wing'), .6 * v), .30 + .5 * e)
    sk = lambda s: (lambda P: .62 * sst(1.0 + up, .78 + up, P[:, 1]) * sst(-.06, .06, P[:, 0] * s))
    add('skirt', skirt, (-.38, .66 + up, -.36), (.38, 1.12 + up, .36), 900, Wt(Hips=lambda P: .38 + .62 * sst(.78 + up, 1.0 + up, P[:, 1]), Thigh_L=sk(1), Thigh_R=sk(-1)), petals, h=.0088)
    # ---- arms and legs, bare, with pointed toes
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); a, b, c = [J[q] * m for q in ('shoulder', 'elbow', 'wrist')]; f = nrm(c - b); tip = c + f * .10; side = nrm(np.cross(f, [0, 0, 1.]))
        def arm(P, a=a, b=b, c=c, f=f): d = blend(.02, cap(P, a, b, .038, .030), cap(P, b, c, .031, .021)); d = blend(.012, d, cap(P, c + f * .02, c + f * .055, .024, .020)); [d := blend(.006, d, cap(P, c + f * .05 + A([0, 0, z]), c + f * (.125 - abs(z) * 1.2) + A([0, -.006, z * 1.7]), .0105, .008)) for z in (-.018, 0, .018)]; return blend(.008, d, cap(P, c + f * .02 + A([0, .006, .018]), c + f * .07 + A([0, .01, .048]), .0095, .0075))
        def armp(t, c=c, f=f): k = value(t) + .10; o = tone(k, 'fair'); q = (t['P'] - c) @ f + .05 + .016 * np.sin(np.arctan2(t['P'][:, 1] - c[1], t['P'][:, 2] - c[2]) * 5); return lit(dark(mix(tone(k, 'fey'), o, sst(-.003, .003, q)), sst(-.003, .003, q)), .14)
        add('arm' + s, arm, *around([a, b, tip], .06), 330, Wt(**{'Chest': lambda P, a=a, b=b: .6 * sst(.05, -.02, (P - a) @ nrm(b - a)), 'UpperArm_' + s: lambda P, b=b, f=f: sst(.03, -.03, (P - b) @ f), 'Forearm_' + s: lambda P, b=b, c=c, f=f: sst(-.03, .03, (P - b) @ f) * sst(.02, -.02, (P - c) @ f), 'Hand_' + s: lambda P, c=c, f=f: sst(-.02, .02, (P - c) @ f)}), armp, h=.0078)
        a, b, c = [J[q] * m for q in ('thigh', 'knee', 'ankle')]; toe = c + [.01 * x, -.075, .135]
        def leg(P, a=a, b=b, c=c, toe=toe): d = blend(.03, cap(P, a, b, .070, .046), cap(P, b + [0, 0, -.004], c, .047, .028)); d = blend(.03, d, ell(P, b * .68 + c * .32 + [0, 0, -.020], (.044, .085, .044))); d = blend(.018, d, cap(P, c, toe, .032, .016)); return blend(.012, d, cap(P, toe, toe + A([0, .050, .030]), .013, .005))
        def legp(t, c=c, x=x): k = value(t) + .08; y = t['P'][:, 1]; q = y - c[1] - .055 - .025 * np.cos(np.arctan2(t['P'][:, 0] - c[0], t['P'][:, 2] - c[2]) * 4); return lit(dark(mix(tone(k - .10, 'fey'), tone(k + .12, 'petal'), sst(.004, -.004, q)), sst(.004, -.004, q)), .16)
        add('leg' + s, leg, *around([a, b, c, toe, toe + A([0, .05, .03])], .09), 420, Wt(**{'Thigh_' + s: lambda P, b=b: sst(b[1] - .04, b[1] + .04, P[:, 1]), 'Shin_' + s: lambda P, b=b, c=c: sst(b[1] + .04, b[1] - .04, P[:, 1]) * sst(c[1] - .02, c[1] + .03, P[:, 1]), 'Foot_' + s: lambda P, c=c: sst(c[1] + .03, c[1] - .02, P[:, 1])}), legp, h=.0095)
    # ---- a head like a child's, with great eyes and pointed ears
    def head(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = blend(.05, ell(X, H(0, .020, 0), A([.112, .122, .120]) * hk), ell(X, H(0, -.072, .048), A([.058, .056, .060]) * hk)); d = blend(.03, d, ell(X, H(.060, -.030, .068), A([.036, .032, .034]) * hk)); d = blend(.016, d, cap(X, H(0, -.012, .116), H(0, -.034, .131), .008 * hk, .0125 * hk)); d = blend(.01, d, ell(X, H(0, -.073, .102), A([.020, .011, .010]) * hk))
        d = smax(d, -ell(X, H(.046, .006, .150), A([.034, .028, .036]) * hk), .016); d = blend(.014, d, cap(X, H(.100, -.005, -.005), H(.178, .070, -.045), .021 * hk, .004 * hk)); return blend(.03, d, cap(P, J['neck'] + [0, -.03, 0], H(0, -.04, -.01), .046, .044))
    def headp(t):
        q = (t['P'] - HC) / hk; sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = z > .05; k = value(t) + .10; c = tone(k, 'fair'); c = mix(c, c * [1.02, .70, .66], .55 * (fr * np.exp(-(((x - .066) / .024) ** 2 + ((y + .036) / .018) ** 2)) + (x > .125) + .6 * fr * np.exp(-((x / .014) ** 2 + ((y + .034) / .012) ** 2))).clip(0, 1))
        if NOW['skin'] is not None and NOW['skin'].feel: return c
        ya = y - .006 - .22 * (x - .046); e = ((x - .046) / .031) ** 2 + (ya / np.where(ya > 0, .027, .021)) ** 2; c = mix(c, c * [.72, .5, .55], .5 * fr * np.exp(-((e - 1.15) / .35) ** 2)); c = mix(c, A([.10, .06, .07]), fr * sst(1.22, 1.06, e) * np.where(ya > -.006, 1, .35)); c = mix(c, A([.97, 1., .95]), fr * sst(1.0, .86, e))
        r = np.hypot((x - .0445) / .0165, (y - .006) / .0200); c = mix(c, hexc('2f8a1c') * (1.6 - 30 * np.clip(y - .006, -.02, .015))[:, None], fr * sst(1.05, .94, r) * sst(1.05, .95, e)); c = mix(c, A([.03, .07, .03]), fr * sst(.56, .46, r)); c = mix(c, A([1, 1, 1.]), fr * sst(.0064, .0048, np.hypot(sx - .0445 * np.sign(sx) - .006, y - .014)))
        bw = np.abs(y - .052 - .30 * (x - .03) + 9 * np.maximum(x - .05, 0) ** 2) / .0052; c = mix(c, tone(k - .18, 'oak'), .85 * fr * sst(1.1, .7, bw) * sst(.014, .020, x) * sst(.082, .074, x)); c = mix(c, c * [.95, .50, .55], .8 * fr * np.exp(-((x / .019) ** 4 + ((y + .074) / .0085) ** 2))); return mix(c, A([.42, .10, .16]), fr * sst(.0030, .0018, np.abs(y + .071 - 7 * x * x)) * sst(.032, .026, x))
    add('head', head, *around([H(0, -.20, 0), H(0, .14, 0), H(.18, .07, 0), H(-.18, .07, 0), H(0, 0, .14), H(0, 0, -.12)], .03), 900, Wt(Head=1, Neck=lambda P: 1.2 * sst(J['head'][1] - .01, J['head'][1] - .07, P[:, 1])), headp, h=.0095, res=1.5)
    hc = 'oak' if lad else 'flax'; wH = Wt(Head=1, Hair=lambda P: 3 * sst(HC[1] + .10, HC[1] + .28, P[:, 1]) + 2 * sst(HC[2] - .16, HC[2] - .30, P[:, 2]))
    def hair(P):
        X = P - HC; q = X / hk; d = ell(P, H(0, .030, -.014), A([.132, .132, .140]) * hk); d = smax(d, -ell(P, H(0, -.045, .135), A([.100, .110, .105]) * hk), .012); d = smax(d, -.115 * hk - X[:, 1], .02); d = smax(d, .012 - (ell(P, H(.128, .020, -.010), A([.030, .030, .035]) * hk) + .0), .01) if False else d
        d = d + .0055 * np.sin(np.arctan2(q[:, 0], q[:, 2] + .03) * 15 + q[:, 1] * 22)
        L = [((0, .05, -.10), (.02, -.05, -.17), (.05, -.12, -.17), .040), ((.07, .02, -.08), (.12, -.07, -.10), (.16, -.07, -.12), .034), ((-.07, .02, -.08), (-.12, -.07, -.10), (-.16, -.06, -.12), .034)] if lad else [((0, .11, -.05), (-.03, .24, -.10), (.03, .34, -.20), .056), ((.06, .09, -.06), (.11, .20, -.10), (.20, .25, -.15), .042), ((-.06, .09, -.06), (-.14, .18, -.10), (-.17, .28, -.18), .042),
            ((.05, .0, -.10), (.12, -.05, -.18), (.22, -.01, -.25), .044), ((-.05, .0, -.10), (-.14, -.04, -.17), (-.21, .02, -.26), .044), ((0, .04, -.11), (.02, .0, -.23), (-.02, .08, -.33), .050)]
        for a, b, c, r in L:
            C = curve([H(*a), H(*b), H(*c), H(*(2 * A(c) - A(b) + A([-.3 * c[0], .05, .03])))], 9); m = np.full(len(P), 9.)
            for i in range(len(C) - 1): u = i / (len(C) - 1); v = (i + 1) / (len(C) - 1); m = np.minimum(m, cap(P, C[i], C[i + 1], r * hk * (1 - u) ** .8 + .003, r * hk * (1 - v) ** .8 + .003))
            d = blend(.016, d, m)
        return d
    add('hair', hair, H(-.32, -.20, -.46), H(.32, .46, .13), 1000, wH, lambda t: lit(K.strands(hc, .06)(t), .22 * sst(HC[1] + .1, HC[1] + .4, t['P'][:, 1])), h=.0105)
    if lad:   # a foxglove on his head, its bell downward
        up0, up1 = H(0, .060, -.010), H(.025, .290, -.095); D = nrm(up1 - up0); Lh = np.linalg.norm(up1 - up0)
        def bell(P): q = P - up0; h_ = q @ D; r = np.linalg.norm(q - h_[:, None] * D, axis=1); u = h_ / Lh; an = np.arctan2(q[:, 0], q[:, 2]); return smax(smax((r - hk * prof(u, [(-.16, .176), (0, .140), (.25, .122), (.6, .098), (.86, .058), (1.02, .010)])) * .8, -.13 * Lh - .020 * np.sin(an * 5) - h_, .01), h_ - Lh * 1.02, .01)
        add('cap', bell, *around([up0 - D * .05, up1], .20 * hk), 420, wH, lambda t: lit((lambda k, u: mix(tone(k + .14, 'petal'), tone(k + .1, 'fey'), sst(.80, .88, u)))(value(t), (t['P'] - up0) @ D / Lh), .35), h=.011)
    else:     # a garland
        G = [H(.146 * np.sin(a), .068 + .020 * np.cos(a) * -1, -.012 + .150 * np.cos(a)) for a in np.linspace(0, 2 * pi, 9, endpoint=False)]
        add('garland', lambda P: np.minimum(np.min([ell(P, g, A([.030, .026, .030]) * hk) + .004 * np.sin(np.arctan2(P[:, 1] - g[1], P[:, 0] - g[0]) * 5) for g in G], 0), np.hypot(np.hypot(P[:, 0] - HC[0], (P[:, 2] - HC[2] + .012 * hk)) - .148 * hk, P[:, 1] - HC[1] - .068 * hk) - .014 * hk), *around(G, .05), 560, Wt(Head=1), lambda t: lit((lambda k, d: mix(tone(k + .12, 'fey'), mix(tone(k + .22, 'petal'), tone(k + .2, 'flax'), sst(.013, .010, d)), sst(.046, .040, d)))(value(t), np.min([np.linalg.norm(t['P'] - g - nrm(g - HC) * .02, axis=1) for g in G], 0)), .4), h=.0088)
    # ---- wings like a mayfly's, two on each side
    for s, x in (('L', 1), ('R', -1)):
        o = J['chest'] + A([.030 * x, .12, -.085]); W = [(o, nrm(A([.66 * x, .70, -.30])), .60, .150), (o - [0, .05, 0], nrm(A([.80 * x, -.42, -.36])), .42, .115)]; fc = nrm(A([.38 * x, .0, .92]))
        def parts_(P, W=W, fc=fc):
            out = []
            for a, d, L, w in W: n_ = nrm(fc - d * (fc @ d)); e = np.cross(n_, d); q = P - a; u = q @ d / L; v = q @ e; out.append((u, v, q @ n_, w * prof(u, [(-.02, .06), (.10, .22), (.45, .74), (.75, 1.), (.92, .74), (1.0, .10)]), L))
            return out
        def wing(P, parts_=parts_): return np.min([smax(smax((np.abs(v) - w) * .75, np.abs(n_ - .05 * u * u) - .0075, .003), np.maximum(u - 1, -u - .02) * L, .004) for u, v, n_, w, L in parts_(P)], 0)
        def wingp(t, parts_=parts_):
            k = value(t) * .5 + .42; c = tone(k, 'wing'); m = np.full(len(k), .55)
            for u, v, n_, w, L in parts_(t['P']):
                on = (np.abs(v) < w + .012) & (u > -.05) & (u < 1.05) & (np.abs(n_ - .05 * u * u) < .02); rim = np.exp(-((np.abs(v) - w) / .008) ** 2) + np.exp(-((u - 1) * L / .012) ** 2); ve = np.exp(-(np.abs(((v / np.maximum(w, .01)) * 2.2 + .5) % 1 - .5) * np.maximum(w, .01) / 2.2 / .0035) ** 2) + .8 * np.exp(-(np.abs((u * 6 + np.abs(v) * 9) % 1 - .5) / .07) ** 2); c = mix(c, tone(k - .22, 'fey'), np.clip(rim + .7 * ve, 0, 1) * on * .8)
            return lit(c, m)
        add('wing' + s, wing, *around([a + d * L * q for a, d, L, w in W for q in (0, .75, 1)], .13), 420, Wt(**{'Wing' + s: 1}), wingp, h=.0075)
    K.bones = [(b.replace('.', ''), p and p.replace('.', ''), q) for b, p, q in K.bones]; return K
if __name__ == '__main__': lad = '1' in sys.argv; finish('PiperFairy', lambda: build(lad), sys.argv[1], *((1024, 512) if 'final' in sys.argv else (1024, 512)), moves='piper_moves:FAIRY')
