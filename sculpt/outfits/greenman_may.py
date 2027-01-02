"""The Green Man in spring, as the King of the May. On the first of May people went into the woods before sunrise, came home with green branches and flowers, and dressed a man
in them from head to foot. London milkmaids danced with a garland of hoops and flowers on their heads, which is where his crown comes from. His leaves are new and green, hawthorn
and wild roses grow out of his beard, a rope of flowers crosses his chest where the autumn vine was, and the ribbons of the maypole hang from his belt and wrists."""
from outfit import *
import greenman
RAMPS.update({'may light': ['1c3c08', '3f7410', '72aa1c', 'a8d638', 'd2ee62', 'ecfa9c', 'fdffe0'], 'may green': ['06280e', '0e5018', '228426', '46b334', '84d650', 'bdf088', 'eeffcc'], 'may deep': ['021c16', '06402c', '0e6a42', '249058', '54b87a', '98d8a2', 'd8f4d4'], 'may blue': ['04202c', '0a4650', '1a7270', '3c9c8c', '74c4a8', 'b0e2c8', 'e4f8ea'], 'withy': ['0c1810', '20381c', '3c5e28', '60863a', '8cae58', 'bcd28a', 'e8f2cc'], 'hazel': ['140c0e', '33211c', '5c402c', '886442', 'b48e62', 'dabc90', 'f6e6c8']})
MATERIAL.update({'may light': 'leaf', 'may green': 'leaf', 'may deep': 'leaf', 'may blue': 'leaf', 'withy': 'bark', 'hazel': 'bark'})

def build():
    K = dress('greenman', ['mouthvines'], tris=.84); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py
    dye(K, ['*'], leafred='may green', leaforange='may light', leafgold='may light', leafrust='may deep', leafolive='may blue', vinegrey='withy', vinebrown='hazel')
    r = np.random.default_rng(7); ks = lambda *w: str(r.choice(list(w)))
    def on(f, p, out=.0): p = A(p, float); g = grad(f, p[None], .01)[0]; q = p - g * (f(p[None])[0] - out); return q, grad(f, q[None], .01)[0]
    from foliage import grad
    top = lambda P: blend(.05, K.body(P), K.L['L'].arm(P), K.L['R'].arm(P))
    # ------------------------------------------------------------ the crown: a wreath on his brow and two hoops of flowers crossed above it
    W_ = []; c0 = HC + A([0, .02, -.02]) * hk
    for i in range(15):
        a = i / 15 * 2 * pi; n = nrm(A([np.sin(a), .42, np.cos(a)])); p = c0 + A([np.sin(a) * .205, .105 - .02 * np.cos(a), np.cos(a) * .215]) * hk; W_.append((p, n, (.060 if i % 2 == 0 else .046) * (1.1 if i in (0, 1, 14) else 1), ('rose', 'daisy', 'prim', 'corn', 'rose', 'poppy')[i % 6]))
    HO = c0 + A([0, .150, -.010]) * hk; RH, TH_ = .190 * hk, .24 * hk
    hoops = [A([HO + A([np.cos(t) * RH * np.cos(b), np.sin(t) * TH_, np.cos(t) * RH * np.sin(b)]) for t in np.linspace(-.08, pi + .08, 30)]) for b in (.50, .50 + pi / 2)]
    for j, hp in enumerate(hoops):
        for i in range(2, 29, 3): p = hp[i]; n = nrm(p - HO - A([0, -.02, 0])); W_.append((p + n * .012, n, .043 + .008 * (i % 2), ('daisy', 'corn', 'rose', 'marigold', 'daisy', 'violet')[(i // 3 + j * 2) % 6]))
    tp = HO + A([0, TH_ + .030, 0]); W_ += [(tp + [0, .030, 0], A([.1, .5, .9]), .070, 'rose'), (tp + [0, .02, -.03], A([-.1, .4, -1.]), .060, 'rose')]
    add('hoops', lambda P: np.min([np.sqrt((along(P, h_)[1] ** 2).sum(1)) - .0135 - .003 * np.sin(along(P, h_)[0] * 130) for h_ in hoops], 0), HO - [RH + .05, .06, RH + .05], HO + [RH + .05, TH_ + .05, RH + .05], 760, Wt(Head=1), lambda t: tone(value(t) + .02, 'may green'), h=.0052, stuff={'*': 'leaf'})
    flowers(K, 'crownflowers', W_, Wt(Head=1), each=84)
    # ------------------------------------------------------------ flowers in his beard and over his shoulders, a rope of them across his chest, and a belt
    m = lambda X, Y, Z: K.FC.m((X, Y, Z)); B_ = [(m(X, Y, Z), A([X * .10, -.05 - .02 * abs(Y + 6), 1.]), s, k_) for X, Y, Z, s, k_ in [(-5.0, -6.3, 7.6, .036, 'daisy'), (3.6, -8.6, 9.0, .040, 'rose'), (-1.6, -11.5, 10.6, .042, 'corn'), (6.6, -4.0, 5.6, .034, 'prim'), (-3.9, -13.5, 9.6, .034, 'haw'), (2.2, -14.5, 10.2, .036, 'daisy'), (-7.4, -2.2, 3.6, .034, 'violet')]]
    be = lambda P: .75 * sst(-.06, -.30, P[:, 1] - HC[1]); flowers(K, 'beardflowers', B_, Wt(Head=lambda P: 1 - be(P), Beard=lambda P: be(P) + 1e-4), each=90)
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    G = [on(K.body, py(x, y, z), .058) for x, y, z in [(-.20, 1.49, .10), (-.155, 1.43, .2), (-.105, 1.37, .2), (-.05, 1.31, .2), (.01, 1.25, .2), (.065, 1.19, .2), (.12, 1.13, .2), (.165, 1.08, .14), (.21, 1.05, .05)] + [(.20, 1.07, -.08), (.14, 1.13, -.2), (.08, 1.20, -.2)]]
    flowers(K, 'garland', [(p, n + A([0, .12, 0]), (.060, .047)[i % 2], ('rose', 'daisy', 'corn', 'poppy', 'daisy', 'prim', 'violet', 'daisy')[i % 8]) for i, (p, n) in enumerate(G)], wT, each=90)
    BT = []
    for i in range(17): a = i / 17 * 2 * pi + .1; p, n = on(K.body, py(np.sin(a) * .25, 1.052 - .01 * np.cos(a), np.cos(a) * .2), .066); BT.append((p, n + A([0, .25, 0]), (.055, .043, .049)[i % 3], ('daisy', 'corn', 'rose', 'marigold', 'daisy', 'violet', 'poppy')[i % 7]))
    flowers(K, 'beltflowers', BT, Wt(Hips=.85, Spine=.15), each=80)
    SH = []
    for x, y, z in [(-.30, 1.62, .06), (-.38, 1.56, -.06), (-.22, 1.62, -.10), (-.42, 1.50, .06), (.20, 1.62, -.12), (.12, 1.60, .0)]: p, n = on(top, py(x, y, z), .085); SH.append((p, n, r.uniform(.040, .052), ks('rose', 'daisy', 'prim', 'haw', 'corn')))
    ar = lambda x: (lambda P: .9 * sst(.20, .40, P[:, 0] * x)); flowers(K, 'shoulderflowers', SH, Wt(Chest=lambda P: 1 - ar(1)(P) - ar(-1)(P) + 1e-3, UpperArm_L=ar(1), UpperArm_R=ar(-1)), each=90)
    # ------------------------------------------------------------ ribbons of the maypole
    o = A([0, 0, 1.]); wk = lambda f: Wt(**{'Hips': lambda P: sst(.86 + dy, 1.02 + dy, P[:, 1]) + .05, f: lambda P: sst(1.02 + dy, .86 + dy, P[:, 1])})
    for i, (a, col, L, ed) in enumerate([(.35, 'petal red', .44, 'petal white'), (.62, 'petal white', .36, None), (.10, 'petal blue', .38, 'petal white'), (-.30, 'petal yellow', .42, None), (-.55, 'petal red', .34, None), (pi - .3, 'petal blue', .46, None), (pi + .05, 'petal yellow', .42, 'petal white'), (pi + .4, 'petal red', .46, 'petal white')]):
        e = A([np.sin(a), 0, np.cos(a)]); p0 = on(K.body, py(e[0] * .25, 1.03, e[2] * .2), .060)[0]; sw = .018 * np.sin(i * 2.3); ribbon(K, 'ribbon%d' % i, [p0, p0 + e * .05 + [sw, -L * .3, 0], p0 + e * .065 + [-sw, -L * .68, 0], p0 + e * .085 + [sw * 1.5, -L, 0]], e, .023, col, wk('KiltF' if np.cos(a) > 0 else 'KiltB'), edge=ed, twist=.5 * np.sin(i * 1.7))
    knees(K, ['ribbon?'], .6)
    for i, (x, col) in enumerate([(-.10, 'petal red'), (.0, 'petal white'), (.10, 'petal blue'), (-.05, 'petal yellow'), (.06, 'petal red')]):
        p0 = c0 + A([x * 1.2, .07, -.205]) * hk; L = .50 + .06 * np.sin(i * 2.); cp = lambda P: sst(1.66 + dy, 1.40 + dy, P[:, 1]); ribbon(K, 'hairribbon%d' % i, [p0, p0 + [x * .3, -L * .25, -.085], p0 + [x * .6, -L * .6, -.125], p0 + [x * .8, -L, -.155]], (0, 0, -1.), .020, col, Wt(Head=lambda P: 1 - cp(P) + 1e-3, Cape=lambda P: cp(P) * sst(1.10 + dy, 1.40 + dy, P[:, 1]), CapeTip=lambda P: cp(P) * sst(1.40 + dy, 1.10 + dy, P[:, 1])), twist=.4 * np.sin(i * 2.1))
    for s, x in (('L', 1), ('R', -1)):
        F = Limb(J['elbow'] * [x, 1, 1], J['wrist'] * [x, 1, 1]); flowers(K, 'wrist' + s, [(F.at(.86, .088 * np.cos(a), .088 * np.sin(a)), F.at(.86, np.cos(a), np.sin(a)) - F.at(.86), (.040, .032)[i % 2], ('daisy', 'corn', 'rose')[i % 3]) for i, a in enumerate(np.arange(8) * pi / 4)], Wt(**{'Forearm_' + s: 1}), each=80)
    return K
