"""Johann von Wolfe, an old soldier turned huntsman: a green hunting coat, a leather shoulder cape, a tall felt hat, a short gun with a mouth like a bell, and the left arm of a wolf.
python wolfe.py out.pkl [final]

From the references. A German hunter painted by Joachim von Sandrart in 1643 wears a thick wool coat to the upper thigh over a short doublet, loose breeches of the same cloth and stockings.
Huntsmen carried a horn on a cord, and a hanger: a short straight sword with a grip of stag's antler (Hirschfänger). A tuft of boar's bristles or a pheasant's tail in the hat is the sign of their trade.
The blunderbuss is older than its name: a book of 1556 describes a short gun that shoots a dozen bullets at once, and Henrick Theilmans had a Dutch patent for a "donderbus" in 1598. The barrel
is under 60 cm, of brass or steel, and opens toward the mouth. German guns of this time have stocks inlaid with stag's horn, and a wheel that strikes the spark.
The left arm is the designer's. It also fits the most famous werewolf trial, at Bedburg near Cologne in 1589: the wolf there was said to have lost its left forepaw, and Peter Stumpp his left hand.
His sleeve is torn off there and nothing covers the arm, and no other fur is on him, so that it stands out. What the werewolf inherits (werewolf.py) is made with the same colours and painters from here."""
from common import *
from kratt import tube, turnm
from face import Face, inside, ringed
from surface import MATERIAL, FEEL, cells
S = dict(hand=1.10, head=1.05, leg=1.13, wide=1.08, arm=1.0, ahead=.014, sunk=.008, tris=.72)
PAW, LONG = 1.50, 1.16   # how big the wolf's hand is, and how much longer than the other that forearm
S['grip'] = dict(L=PAW * .98, R=S['hand'])
RAMPS.update(loden=['090d18', '131f26', '213732', '36543f', '5a7a52', '93a878', 'dde4bc'], deer=['26121a', '55302a', '8c583a', 'bb8550', 'd9ac76', 'eed09e', 'fcf2d8'], hide=['150813', '33151b', '5a2723', '83402c', 'ae653e', 'd69a68', 'f6d6ae'],
             pelt=['0a0810', '191420', '2d2630', '473d42', '6a5d58', '9a8a78', 'dccbb0'], blood=['22040e', '560a1c', '961422', 'cb2c2a', 'ea5e3e', 'fa986a', 'ffdcb8'], weather=['481626', '8a3a38', 'be7250', 'de9a72', 'f0b890', 'fad4b4', 'fff0e0'],
             grizzle=['0e0a12', '1e1820', '342c32', '53494c', '7e7472', 'b6aaa0', 'ece2d4'], claw=['0a0810', '1a1620', '322a34', '54464a', '806e68', 'b8a694', 'f0e6d2'], pad=['0a070e', '171018', '271c24', '3d2e34', '5b4848', '8a7268', 'c8b0a0'])
MATERIAL.update(loden='wool', deer='leather', hide='leather', pelt='fur', blood='wool', weather='skin', grizzle='hair', claw='claw', pad='leather'); FEEL.update(fur=(.86, 0), claw=(.34, 0))

# ---------------------------------------------------------------- fur, for the man's arm and for the whole werewolf
_r = np.random.default_rng(11); _J = _r.random((4, 97)); _K = _r.random((4, 97))
def tufts(u, v, n, layers=4, sway=.20):
    """fur in pointed locks that lie over each other like slates. u: round the limb, 0 to 1. v: along it the way the hair lies, in locks. n: how many locks go round.
    Gives how high each place stands (0 to 1), how far across its lock it is (-1 to 1), how far down it (0 to 1), and a number of the lock's own"""
    H = np.full(len(u), -1.); O = np.zeros((3, len(u)))
    for k in range(layers):
        w = u * n + k / layers + sway * np.sin(v * 2.1 + k * 2.1 + 4 * pi * u); j = np.floor(w); f = w - j - .5; c = (j.astype(int) % n) * 7 + k; o = v + _J[k, c % 97] + k * .37; i = np.floor(o); s = o - i; g = c + i.astype(int) * 13; f = f + (_K[k, g % 97] - .5) * (.10 + .55 * s ** 1.5)   # each bends its own way
        half = .74 * (1 - s) ** .62 * np.minimum(.55 + 1.6 * s, 1) + .004; a = f / half; split = .16 * np.abs(np.sin(a * 2.6 + 9 * _K[k, (g + 5) % 97])) * s; h = (.30 + .70 * np.minimum(s * 1.7, 1) - .30 * sst(.6, 1, s)) * np.clip(1 - np.abs(a) ** 2.4, 0, 1) ** .6 * (.72 + .28 * _K[k, (g + 29) % 97]) - split; w_ = h > H
        H = np.where(w_, h, H); O = np.where(w_, np.stack([a, s, _J[k, (c * 3 + i.astype(int) * 31) % 97]]), O)
    return np.maximum(H, 0), O[0], O[1], O[2]
def pelt(k, a, s, own, col='pelt', tip=.10, streak=0.):
    "the colour of a lock: darker where it comes out from under the last, lighter toward its tip, hairs drawn on it all the way down"
    hair = .5 * np.sin(a * 8 + own * 20 + 3 * s) + .5 * np.sin(a * 17 + own * 50 - 4 * s); return tone(k - .07 - .20 * (1 - s) ** 2.4 + tip * s + .11 * hair * (.5 + .5 * s) + 1.25 * streak - .07 * np.abs(np.clip(a, -1, 1)) ** 3 + .17 * (own - .5), col)
def hairs(u, v, n=150):
    "single hairs, drawn along the fur. u: round the limb, 0 to 1; v: along it, in locks"
    w = 2 * pi * u * n; return .042 * np.sin(w * .23 + 1.9 * np.sin(v * 1.1 + u * 19)) + .044 * np.sin(w * .41 + 2.3 * np.sin(v * .8 + u * 31 + 1)) + .034 * np.sin(w * .67 + 1.6 * np.sin(v * 1.5 + u * 23 + 2))
def spikes(P, L, split=0.):
    "locks that stand away from the body. L: (a curve, how thick it begins). split: how deep the furrows are between the strands of one"
    d = np.full(len(P), 9.)
    for C, r in L:
        w = ((P > C.min(0) - r * 1.6) & (P < C.max(0) + r * 1.6)).all(1)
        if not w.any(): continue
        T, O, D = along(P[w], C); R = r * prof(T, [(0, 1), (.45, .74), (.8, .34), (1, .04)])
        if split: e = nrm(np.cross(D, A([.3, .5, .2]))); R = R * (1 - split * np.abs(np.sin(2.5 * np.arctan2((O * e).sum(1), (O * np.cross(D, e)).sum(1)) + 1.5 * T + C[0, 0] * 90)) ** 3)
        d[w] = np.minimum(d[w], (np.sqrt((O * O).sum(1)) - R) * (.75 if split else .9))
    return d
def spike(at, way, long, bend=(0, -.3, 0), n=7): at, way, bend = A(at, float), nrm(A(way, float)), A(bend, float); u = np.linspace(0, 1, n)[:, None]; return at + way * long * u + bend * long * u * u

# ---------------------------------------------------------------- a hand with claws: +x of its own space runs along the fingers, +y toward the thumb, +z out of the palm
def frame_of(Wr, El, x): a = nrm(Wr - El); g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); return np.stack([a, g, np.cross(a, g) * x], 1)
FY, FL_ = (-.0480, -.0165, .0165, .0480), (.84, .98, 1.02, .92)
def finger(i):
    gy, l = FY[i], FL_[i]; return A([(.080, gy, -.020), (.080 + .052 * l, gy * 1.20, -.021), (.080 + .094 * l, gy * 1.34, -.006), (.080 + .122 * l, gy * 1.40, .016)])
KNUCKLE, MIDDLE = A([.084, 0, -.020]), A([.132, 0, -.020])
THUMB = A([(.012, .040, -.008), (.050, .074, .012), (.084, .086, .036)])
def paw(K, s, x, Wr, El, hs, tris=1500, fur=True):
    "the wolf's hand. Its bones are Hand, then Fing at the knuckles and Tip at the middle joint"
    R_ = frame_of(Wr, El, x); loc = lambda P: (P - Wr) @ R_ / hs; K.grips[s] = (Wr + R_[:, 0] * .088 * hs * .98, R_[:, 0], R_[:, 1], R_[:, 2])
    def parts(q):
        f = np.full(len(q), 9.)
        for i in range(4):
            p = finger(i); g = np.full(len(q), 9.)
            for j in range(3): g = smin(g, cap(q, p[j], p[j + 1], (.0215, .0185, .0168)[j], (.0190, .0172, .0150)[j]), .005)
            for j, r in ((1, .0205), (2, .0182)): g = blend(.006, g, ell(q, p[j] + [0, 0, -.004], (r * 1.05, r * .92, r * .92)))   # knotted joints
            f = np.minimum(f, g)
        return f, blend(.006, cap(q, THUMB[0], THUMB[1], .0260, .0205), cap(q, THUMB[1], THUMB[2], .0200, .0160))
    def hair(q):   # only on the back of the hand
        on = sst(.006, -.014, q[:, 2]) * sst(.142, .112, q[:, 0]); h, a, sd, own = tufts(.5 + q[:, 1] / .34, q[:, 0] / .080, 10); return h * on, a, sd, own, on
    def hand(P):
        q = loc(P); f, th = parts(q); d = blend(.022, rbox(q, (.050, 0, -.016), (.044, .058, .0235), .020), cap(q, (-.034, 0, -.004), (.02, 0, -.010), .039, .046)); d = blend(.010, d, f)
        for gy in FY: d = blend(.009, d, ell(q, (.084, gy, -.036), (.017, .0135, .011)))
        d = blend(.012, d, th); pd = np.min([ell(q, (.080, gy * 1.05, .006), (.018, .0135, .010)) for gy in FY] + [ell(q, (.034, -.022, .010), (.030, .026, .012)), ell(q, (.030, .030, .012), (.026, .020, .013))] + [ell(q, finger(i)[3] + [-.006, 0, .012], (.013, .0115, .008)) for i in range(4)], 0); d = blend(.004, d, pd)
        return (d - (.014 * hair(q)[0] if fur else 0)) * hs * .9
    def paint(t):
        q = loc(t['P']); k = value(t); h, a, sd, own, on = hair(q); skin = tone(k + .02, 'pad'); kn = np.min([np.linalg.norm((q - finger(i)[j]) * [1, 1, .5], axis=1) for i in range(4) for j in (1, 2)], 0); skin = mix(skin, skin * [1.25, 1.12, 1.10], .5 * sst(.022, .010, kn) * (q[:, 2] < 0)); skin = mix(skin, skin * [.66, .60, .66], .6 * (q[:, 2] > .012) * sst(.02, .05, q[:, 0]))
        return mix(skin, pelt(k + .05, a, sd, own, streak=.8 * hairs(.5 + q[:, 1] / .34, q[:, 0] / .05)), sst(.10, .32, on + .35 * (h - .5) * (on > 0)))
    value = K.value
    def w_(P): q = loc(P); f, th = parts(q); m = sst(-.004, .004, th - f) * sst(.074, .096, q[:, 0]); return m, q[:, 0]
    W = K.Wt(**{'Hand_' + s: lambda P: 1.001 - w_(P)[0], 'Fing' + s: lambda P: (lambda m, a: m * sst(.142, .122, a))(*w_(P)), 'Tip' + s: lambda P: (lambda m, a: m * sst(.122, .142, a))(*w_(P))})
    lo, hi = around([Wr + R_ @ A(p) * hs for p in ((-.06, 0, 0), (.20, 0, 0), (.08, .08, .03), (.08, -.06, 0))], .068 * hs); K.add('hand' + s, hand, lo, hi, tris, W, paint, h=.0048, res=1.2)
    CL = []
    for p in [finger(i)[2:] for i in range(4)] + [THUMB[1:]]: w = nrm(p[1] - p[0]); w = nrm(w + [.0, 0, .25]); CL.append(curve([p[1] - w * .012 + [0, 0, -.003], p[1] + w * .020 + [0, 0, -.001], p[1] + w * .041 + [0, 0, .011], p[1] + w * .054 + [0, 0, .028]], 9))
    def claws(P): q = loc(P); return np.min([tube(q, c, [(0, .0130), (.35, .0128), (.7, .0078), (1, .0008)]) for c in CL], 0) * hs * .9
    cw = lambda P: (lambda q: 1. * (np.min([((q - c[:, None]) ** 2).sum(2).min(0) for c in CL[:4]], 0) < ((q - CL[4][:, None]) ** 2).sum(2).min(0)))(loc(P))
    lo, hi = around([Wr + R_ @ p * hs for c in CL for p in c], .016 * hs); K.add('claws' + s, claws, lo, hi, 420, K.Wt(**{'Hand_' + s: lambda P: 1 - cw(P), 'Tip' + s: cw}), lambda t: tone(value(t) + .03 + .10 * sst(.14, .20, loc(t['P'])[:, 0]), 'claw'), h=.0034, res=1.1)
def finger_bones(s, x, Wr, El, hs): R_ = frame_of(Wr, El, x); return [('Fing' + s, 'Hand.' + s, Wr + R_ @ KNUCKLE * hs), ('Tip' + s, 'Fing' + s, Wr + R_ @ MIDDLE * hs)]

# ---------------------------------------------------------------- the net: rolled up at his back here, and open in wolfe_net.py
ROLL = A([-.020, .075, -.252])   # where its middle is, from the hips
def twine(a, y): return np.maximum(1 - np.abs(((a * 7 / (2 * pi) + y / .052) % 1) - .5) * 5.5, 1 - np.abs(((a * 7 / (2 * pi) - y / .052) % 1) - .5) * 5.5)   # two sets of cords that cross
def cords(k, h, rub=0.): c = tone(k - .05 + .16 * h, 'sack'); return mix(c, c * [.50, .40, .36], sst(.25, -.15, h) * .9)
def roll(K):
    "a net rolled up across the small of his back, tied to the belt with two straps, its lead weights hanging out"
    c = K.J['hips'] + ROLL; hw = .150; WT = [c + A([x, -.072 - dy, -.020 - dz]) for x, dy, dz in ((-.125, .030, .0), (-.080, .050, .012), (.010, .034, .016), (.060, .052, .004), (.120, .026, .0))]
    def q_(P): q = P - c; return q[:, 0], np.hypot(q[:, 1], q[:, 2] * 1.12), np.arctan2(q[:, 2], q[:, 1])
    def body(P): x, r, a = q_(P); h = twine(a, x); u = r / .05; end = np.abs(x) - hw + .008 * np.sin(a * 3 + x * 9); return smax(r - .0600 - .005 * np.sin(x * 46 + 1) - .0060 * np.clip(h, -.3, 1) + .012 * np.exp(-(((np.abs(x + .012) - .082) / .012) ** 2)), end, .018) * .85
    def f(P):
        d = body(P); x, r, a = q_(P)
        for w in WT: d = np.minimum(d, np.minimum(ell(P, w, (.0165, .0205, .0165)), cap(P, w, c + (w - c) * [1, .55, .6], .0060, .0060)))
        return np.minimum(d, smax(np.abs(r - .0560) - .0085, np.abs(np.abs(x + .012) - .082) - .0120, .004))
    def paint(t):
        P = t['P']; x, r, a = q_(P); k = K.value(t) + .02; col = cords(k, np.where(np.abs(x) > hw - .016, np.sin(r * 420 + a), twine(a, x))); col = mix(col, K.leather('hide', -.02)(t), (np.abs(np.abs(x + .012) - .082) < .0135) * (r < .069) * 1.); w = np.min([np.linalg.norm((P - v) * [1, .8, 1], axis=1) for v in WT], 0); return mix(col, K.metal('steel', k0=-.12)(t), (w < .0180) * 1.)
    K.add('net', f, c - [.19, .16, .10], c + [.19, .085, .10], 640, K.Wt(Net=1), paint, h=.0050, res=1.1)

# ---------------------------------------------------------------- the man
def wolfarm(J): El = A(J['elbow']) + [.012, -.008, 0]; return A(J['shoulder']), El, El + (J['wrist'] - J['elbow']) * LONG
def own(J, HC):
    h, c = J['hips'], J['chest']; _, El, Wr = wolfarm(J)
    return [('Plume', 'Head', HC + A([-.125, .115, -.01]) * S['head']), ('PlumeTip', 'Plume', HC + A([-.17, .27, -.16]) * S['head']), ('Scarf', 'Chest', c + A([.045, .165, .145])), ('TailL', 'Hips', h + A([.10, .0, -.11])), ('TailR', 'Hips', h + A([-.10, .0, -.11])),
            ('Horn', 'Hips', h + A([.235, .06, .06])), ('Blade', 'Hips', h + A([.215, .03, -.05])), ('Bag', 'Hips', h + A([-.235, .035, -.06])), ('Net', 'Hips', h + ROLL)] + finger_bones('L', 1, Wr, El, PAW)
def frame_kit():
    "the skeleton, its left forearm stretched"
    K = kit(S, own); _, El, Wr = wolfarm(K.J)
    for i, (n, p, j) in enumerate(K.bones): K.bones[i] = (n, p, El if n == 'Forearm.L' else Wr if n == 'Hand.L' else j)
    return K
def build():
    K = frame_kit(); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P, f=.80: (np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f))
    K.leather = leather(K); trunk(K); cape(K); belt(K); head(K); hat(K); right_arm(K); left_arm(K); legs(K); gun(K); roll(K); return K
def leather(K):
    def f(col, k0=0., seam=None):
        "seam: how far each place is from the nearest seam, and along it, in metres"
        def g(t):
            k = K.value(t) + k0; c = tone(k, col)
            if seam: s, l = seam(t['P']); c = mix(c, c * [.55, .46, .50], .7 * np.exp(-(s / .0040) ** 2)); c = mix(c, tone(k + .26, col), .75 * sst(.0030, .0016, np.abs(np.abs(s) - .0075)) * (np.sin(l * 560) > -.2))
            return c
        return g
    return f

CP = [(.700, .346), (.80, .322), (.90, .290), (.98, .246), (1.045, .200), (1.12, .206), (1.24, .240), (1.35, .256), (1.44, .240), (1.51, .176), (1.56, .115)]   # the coat: height, and how far out it is
def trunk(K):
    J, add, Wt, value, metal, dy, sec = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.sec
    wT = K.wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1])); cp_ = K.cp = [(y + dy, r) for y, r in CP]; hem = .715 + dy
    # ---- a laced jerkin of deerskin
    tp = [(.84 + dy, .236), (.94 + dy, .212), (1.03 + dy, .178), (1.12 + dy, .180), (1.25 + dy, .212), (1.36 + dy, .228), (1.45 + dy, .208), (1.52 + dy, .135), (1.57 + dy, .085), (1.60 + dy, .03)]
    LY = 1.085 + dy + np.arange(7) * .058; gp = lambda y: prof(y, [(1.0 + dy, .010), (1.5 + dy, .030)])
    def jerkin(P):
        th, r = sec(P); y = P[:, 1]; x = np.abs(P[:, 0]); g = (x - gp(y)) * (P[:, 2] > 0) + 9. * (P[:, 2] <= 0); d = (r - prof(y, tp) - .008 * sst(-.004, .006, g) - .004 * np.exp(-((g - .010) / .006) ** 2) + .005 * np.exp(-((np.abs(th) - .62 - .25 * (y - 1.2 - dy)) / .030) ** 2) - .003 * np.sin(y * 60 + 3 * np.cos(th * 2)) * np.exp(-((y - 1.08 - dy) / .07) ** 2)) * .78; return smax(d, np.maximum(y - 1.585 - dy, .86 + dy - y), .02)
    def jerkp(t):
        P = t['P']; th, r = sec(P); y = P[:, 1]; x = np.abs(P[:, 0]); g = x - gp(y); k = value(t) - .01; c = K.leather('deer', -.01, lambda P: ((np.abs(th) - .62 - .25 * (y - 1.2 - dy)) * r, y))(t); inn = (g < 0) * (P[:, 2] > 0); c = np.where(inn[:, None], tone(k - .12, 'white') * [.94, .88, .84], c); e = np.exp(-((g - .0045) / .0030) ** 2) * (P[:, 2] > 0); c = mix(c, c * [.45, .36, .40], .8 * e)
        for yy in LY: h = np.hypot(g - .0165, y - yy); c = mix(c, A([.07, .03, .05]), sst(.0068, .0050, h) * (P[:, 2] > 0))
        return c
    add('jerkin', jerkin, (-.27, .84 + dy, -.24), (.27, 1.6 + dy, .24), 560, wT, jerkp, h=.006, res=1.1)
    fz = lambda y: prof(y, tp) * .80 + .010; LC = [A([(sg * (gp(a) + .0165), a, fz(a) - .001), (0, (a + b) / 2, fz((a + b) / 2) + .007 + .004 * (sg > 0)), (-sg * (gp(b) + .0165), b, fz(b) - .001)]) for a, b in zip(LY, LY[1:]) for sg in (1, -1)]
    add('lace', lambda P: np.min([np.sqrt((along(P, c)[1] ** 2).sum(1)) for c in LC], 0) - .0052, (-.07, 1.06 + dy, .10), (.07, 1.46 + dy, .24), 560, wT, lambda t: tone(value(t) + .02, 'hide'), h=.0040, res=1.1)
    # ---- the coat: open in front, slit behind, its skirts in a few big folds
    def co(P):
        th, r = sec(P); y = P[:, 1]; v = np.clip((1.02 + dy - y) / (1.02 + dy - hem), 0, 1.1); op = prof(y, [(hem, .50), (.86 + dy, .34), (1.03 + dy, .20), (1.20 + dy, .36), (1.40 + dy, .60), (1.55 + dy, .66)]); return th, r, y, v, op, np.abs(th) - op
    def coat(P):
        th, r, y, v, op, e = co(P); a = np.abs(th); fold = .044 * v ** .9 * np.sin(a * 5.6 + .5 + .6 * v + .3 * (th > 0)) * sst(.0, .35, e) + .008 * v * np.sin(th * 13 + 1); R = prof(y, cp_) + fold + .006 * np.exp(-((e * r - .016) / .012) ** 2) + .006 * np.exp(-(((y - hem - .018)) / .012) ** 2)
        w = .0055 * np.sin(y * 62 + 5 * np.cos(th * 2 + .4)) * np.exp(-((y - 1.13 - dy) / .07) ** 2) + .006 * np.sin(y * 24 + 3 * th) * sst(1.15 + dy, 1.35 + dy, y) * sst(.9, 1.5, a); d = smax(np.abs((r - R - w) * .68) - .0115, -e * r * .9, .010); vent = (.030 + .12 * v - np.abs(a - pi)) * r * .8; d = smax(d, np.where(v > .16, vent, -1.), .008); return smax(d, np.maximum(y - 1.555 - dy, hem - .008 * np.sin(th * 7) - y), .010)
    def wing(x): return lambda P: 1.5 * sst(.03, .6, co(P)[3]) * sst(-.03, .05, P[:, 0] * x) * sst(-.10, .06, P[:, 2])
    def tail(x): return lambda P: sst(.05, .5, co(P)[3]) * sst(-.03, .05, P[:, 0] * x) * sst(.06, -.10, P[:, 2])
    def coatp(t):
        P = t['P']; th, r, y, v, op, e = co(P); k = value(t) - .03; inn = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2]) < -.02 * r; c = tone(k - .04 * v, 'loden'); ed = np.minimum(np.minimum(e * r, y - hem), np.where(v > .16, (np.abs(np.abs(th) - pi) - .030 - .12 * v) * r, 9.)); b = sst(.030, .0275, ed) * ~inn
        c = dark(mix(c, tone(k + .03, 'hide'), b), b, .5); st = sst(.0028, .0014, np.abs(ed - .0225)) * (np.sin((y + th * .25) * 520) > -.2) * ~inn; c = mix(c, tone(k + .30, 'hide'), .7 * st); mud = sst(.16, .0, y - hem + .07 * (noise(P, 24) - .5)) * .5 * ~inn; c = mix(c, c * [.74, .62, .56] + A([.03, .02, .01]), mud); return np.where(inn[:, None], tone(k - .16, 'hide'), c)
    wing_or = lambda x: wing(x); add('coat', coat, (-.40, hem - .03, -.35), (.40, 1.58 + dy, .35), 2500, Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]) * (1 - .85 * sst(.05, .5, co(P)[3])), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]), Thigh_L=wing_or(1), Thigh_R=wing_or(-1), TailL=tail(1), TailR=tail(-1)), coatp, h=.0066, res=1.0)
    # ---- toggles of antler, each in a loop of cord
    def spot(y, x):
        th = x * (prof(A([y]), [(1.20 + dy, .36), (1.40 + dy, .60)])[0] + .20); r = prof(A([y]), cp_)[0] + .016; return A([np.sin(th) * r, y, np.cos(th) * r * .80]), nrm(A([np.sin(th), 0, np.cos(th) / .8]))
    TG = [spot(y + dy, x) for y in (1.185, 1.265, 1.345) for x in (1, -1)]
    def toggles(P): return np.min([cap(P, p + A([0, .004, 0]) - np.cross(n, [0, 1., 0]) * .030, p - A([0, .004, 0]) + np.cross(n, [0, 1., 0]) * .030, .0100, .0078) for p, n in TG] + [ring(P, p + n * .001, np.cross(n, [0, 1., 0]), .0105, .0040, 1.6) for p, n in TG], 0)
    Q = A([p for p, n in TG]); add('toggles', toggles, Q.min(0) - .05, Q.max(0) + .05, 560, wT, lambda t: mix(tone(value(t) + .12, 'bone'), tone(value(t) + .02, 'hide'), sst(.0060, .0045, np.min([np.abs((t['P'] - p) @ np.cross(n, [0, 1., 0])) + 9. * (np.linalg.norm(t['P'] - p, axis=1) > .05) for p, n in TG], 0))), h=.0042)

def cape(K):
    "a short cape of oiled leather over the shoulders, as against rain. It is torn away over the wolf's arm. Above it, a red neckcloth"
    J, HC, add, Wt, value, metal, dy, sec = K.J, K.HC, K.add, K.Wt, K.value, K.metal, K.up, K.sec; cp_ = K.cp; MC = K.py(0, 1.60, -.012)
    def under(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); th, r = sec(P); d = (r - prof(P[:, 1], cp_[3:]) - .008) * .78; d = smax(d, P[:, 1] - 1.56 - dy, .04); return blend(.09, d, cap(X, K.py(.10, 1.475, -.01), J['shoulder'] + [.012, -.006, 0], .082, .110), cap(P, K.py(0, 1.50, -.012), HC + [0, -.06, -.01], .100, .090))
    def reach(P): q = P - MC; return np.sqrt((q[:, 0] / .375) ** 2 + (np.minimum(q[:, 1], 0) / .250) ** 2 + (q[:, 2] / .300) ** 2), np.arctan2(q[:, 0] / .375, q[:, 2] / .300)
    def edge(P, a): x = P[:, 0]; jag = .060 * (np.abs(((a * 3.1 + .3) % 1) - .5) * 4 - 1) + .035 * (np.abs(((a * 7.3) % 1) - .5) * 4 - 1); m = sst(.12, .24, x); return 1 - m * (.38 + jag)   # torn short on the left
    def gap(P): return np.where(P[:, 2] > .02, .016 + .34 * np.maximum(1.515 + dy - P[:, 1], 0) - np.abs(P[:, 0] + .012), -1.)
    K.hid = lambda P: .026 * sst(.90, .70, reach(P)[0]) * sst(1.36 + dy, 1.42 + dy, P[:, 1]) * (P[:, 0] < .1)
    def mantle(P):
        e, a = reach(P); E = edge(P, a); fl = .018 * sst(.55, 1.05, e); fo = .010 * sst(.5, 1., e) * np.sin(a * 6 + .8); d = np.abs(under(P) - .016 - fl - fo - .0045 * np.exp(-((e - E + .03) / .025) ** 2)) - .0085; d = smax(d, (e - E) * .22, .005); d = smax(d, gap(P) * .9, .005); return smax(d, P[:, 1] - 1.625 - dy, .008)
    def mantlep(t):
        P = t['P']; e, a = reach(P); E = edge(P, a); k = value(t) - .02; c = tone(k, 'hide'); torn = sst(.10, .2, P[:, 0]); x = np.minimum((E - e) * .25, -gap(P)); c = mix(c, tone(k + .24, 'hide'), .75 * (1 - torn) * sst(.0028, .0014, np.abs(x - .0135)) * (np.sin((a + P[:, 1]) * 130) > -.2)); c = mix(c, tone(k + .18, 'deer'), .85 * torn * sst(.012, .003, x)); inn = under(P) < .010; return np.where(inn[:, None], tone(k - .18, 'hide'), c)
    def sh(x): return lambda P: .55 * sst(.60, 1.05, reach(P)[0]) * sst(.16, .30, P[:, 0] * x)
    K.top = lambda x: lambda P: sh(x)(P) * sst(1.34 + dy, 1.44 + dy, P[:, 1])
    add('mantle', mantle, (-.43, 1.31 + dy, -.37), (.43, 1.64 + dy, .37), 1500, Wt(Chest=lambda P: 1 + 0 * P[:, 0], UpperArm_L=sh(1), UpperArm_R=sh(-1)), mantlep, h=.0060, res=1.15, soft=.004)
    # ---- the clasp: two brass discs and a chain
    z = np.linspace(.36, 0, 300); at = lambda x, y: (lambda d: A([x, y, z[int(np.argmax(d < .028))]]))(under(np.stack([0 * z + x, 0 * z + y, z], 1))); c0, c1 = at(.040, 1.512 + dy), at(-.066, 1.510 + dy); cn = A([0, .25, 1.])
    def clasp(P):
        d = np.full(len(P), 9.)
        for c in (c0, c1): q = P - c; n = nrm(cn + [(c[0] + .012) * 4, 0, 0]); h = q @ n; r = np.linalg.norm(q - h[:, None] * n, axis=1); d = np.minimum(d, smax(r - .0230, np.abs(h - .003 + .25 * np.maximum(r - .004, 0)) - .0058, .004)); d = np.minimum(d, ell(P, c + n * .007, (.0085, .0085, .007)))
        for i in range(4): u = (i + .5) / 4; p = c0 * (1 - u) + c1 * u + [0, -.020 * np.sin(pi * u), .010]; d = np.minimum(d, ring(P, p, ((0, .2, 1.), (0, 1., .3))[i % 2], .0105, .0038, 1.5))
        return d
    lo, hi = around([c0, c1], .040); add('clasp', clasp, lo, hi, 520, Wt(Chest=1), metal('gold'), h=.0040, res=1.1)
    # ---- the neckcloth, wound twice and knotted, its ends hanging
    NC = J['neck'] + A([0, .030, .012]); RN = turnm(0, .20, .04)
    def wound(P):
        q = (P - NC) @ RN; a = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2] * .96); y = q[:, 1] + .010 * np.cos(a); w = y + .020 * np.sin(a + .7); f = .0065 * np.sin(w * 150 + 2.2 * np.sin(a * 2)) + .004 * np.sin(w * 260 + 3 * np.sin(a * 3 + 1)); R = prof(y, [(-.060, .128), (-.02, .116), (.03, .100), (.060, .086)]); return smax(np.abs(r - R - f) - .0180, np.abs(y) - .050, .020) * .72
    KN = NC + RN @ A([.012, -.030, .128]); EN = [curve([KN, KN + A([.006, -.060, .030]), KN + A([.014, -.150, .030]), KN + A([.020, -.225, .034])], 14), curve([KN, KN + A([-.012, -.050, .032]), KN + A([-.030, -.115, .034]), KN + A([-.046, -.170, .030])], 14)]
    def ends(P):
        d = ell(P, KN + [0, 0, .004], (.030, .026, .024)) + .003 * np.sin((P[:, 0] + P[:, 1]) * 170)
        for C in EN: T, O, D = along(P, C); s = O[:, 0] * np.sign(.1 + 0 * T); z_ = np.sqrt(np.maximum((O * O).sum(1) - O[:, 0] ** 2, 0)); w = .014 + .022 * T ** .8; d = np.minimum(d, smax(smax(np.abs(s) - w, np.abs(z_ - 0) - .0085 + .003 * np.cos(s * 200), .006), (T > .985) * (np.sqrt((O * O).sum(1)) - .006) - (T <= .985) * 1., .004))
        return d
    clothp = lambda k0: lambda t: tone(value(t) + k0 + .03 * np.sin((t['P'][:, 0] * .6 + t['P'][:, 1]) * 90), 'blood')
    add('scarf', wound, NC - [.155, .085, .155], NC + [.155, .085, .155], 760, Wt(Neck=.55, Chest=.45), clothp(-.01), h=.0052, res=1.15)
    lo, hi = around(np.vstack(EN), .045); add('scarfend', ends, lo, hi, 460, Wt(Chest=lambda P: sst(KN[1] - .10, KN[1], P[:, 1]) + .02, Scarf=lambda P: sst(KN[1], KN[1] - .10, P[:, 1])), clothp(.02), h=.0048, res=1.1)
    K.reach, K.mantle = reach, mantle

def horn(C, r=.046):
    "a cow's horn with brass bands. C: a curve from the mouthpiece to the bell"
    R = [(0, .0095), (.06, .0125), (.30, .0235), (.70, .74 * r), (1, r)]; e = nrm(C[-1] - C[-2])
    def f(P):
        T, O, D = along(P, C); q = np.sqrt((O * O).sum(1)); b = .0040 * sum(np.exp(-((T - c) / w) ** 4) for c, w in ((.07, .030), (.46, .020), (.955, .040))); d = (q - prof(T, R) - b) * .9; d = np.minimum(d, ell(P, C[0], (.014, .014, .014))); cut = (P - C[-1]) @ e; d = smax(d, np.where(T > .5, cut, -1.), .003); return smax(d, -np.maximum(q - prof(T, R) + .0085, .84 - T), .003)
    def paint(K):
        gold = K.metal('gold')
        def g(t): T, O, D = along(t['P'], C); k = K.value(t); c = mix(tone(k + .08, 'bone'), tone(k - .02, 'hide'), sst(.55, .15, T + .20 * (noise(t['P'], 22) - .5))); c = mix(c, c * [1.1, 1.02, .9], .5 * noise(t['P'] * [1, 1, 1], 90)); c = mix(c, tone(k - .25, 'hide'), (T > .90) * (np.sqrt((O * O).sum(1)) < prof(T, R) - .004)); return mix(c, gold(t), np.maximum.reduce([np.abs(T - c_) < w for c_, w in ((.07, .032), (.46, .022), (.955, .042))]) * (np.sqrt((O * O).sum(1)) > prof(T, R) - .003) + (T < .012))
        return g
    return f, paint
def tied(K, w, C):
    "a cord moves with the body, but its two ends with the horn they are tied to"
    def f(P): T = along(P, C)[0]; e = np.maximum(sst(.085, .010, T), sst(.915, .990, T))[:, None]; return w(P) * (1 - e) + K.Wt(Horn=1)(P) * e
    return f
def buckle(P, c, w, h, R=None):
    "a square brass buckle with its tongue; +z faces out"
    q = P - c; q = q if R is None else q @ R; x, y = np.abs(q[:, 0]), np.abs(q[:, 1]); o = np.hypot(np.maximum(x - w + .012, 0), np.maximum(y - h + .012, 0)) - .012 + np.minimum(np.maximum(x - w + .012, y - h + .012), 0); return np.minimum(np.hypot(o, q[:, 2] - .004) - .0068, cap(q, (-w, 0, .006), (w, .002, .010), .0052, .0040))

def belt(K):
    J, add, Wt, value, metal, dy, sec = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.sec; cp_ = K.cp; py = K.py; gold = metal('gold'); BE = 1.040 + dy
    def bl(P): th, r = sec(P); y = P[:, 1] - BE + .012 * np.cos(th + .5); return th, r, y
    def strap_(P): th, r, y = bl(P); return smax(np.abs((r - .2165 - .05 * np.abs(y)) * .8) - .0100 - .0028 * np.exp(-((np.abs(y) - .029) / .005) ** 2), np.abs(y) - .0360, .005)
    def strapp(t): th, r, y = bl(t['P']); k = value(t); c = tone(k - .03, 'hide'); c = mix(c, tone(k + .24, 'hide'), .7 * sst(.0028, .0015, np.abs(np.abs(y) - .0220)) * (np.sin(th * 120) > -.1)); u = (th / .30 + .5) % 1 - .5; return mix(c, gold(t), sst(.0095, .0080, np.hypot(u * .30 * r, y)) * (np.abs(th) > .5))
    add('belt', strap_, (-.26, BE - .06, -.22), (.26, BE + .06, .22), 520, Wt(Hips=.65, Spine=.35), strapp, h=.0054, res=1.05)
    bc = A([0, BE - .012, .187]); add('buckle', lambda P: buckle(P, bc, .040, .046), bc - .075, bc + .075, 320, Wt(Hips=.65, Spine=.35), gold, h=.0042, res=1.2)
    # ---- the horn at his left side, on a cord that crosses from the right shoulder
    HN = curve([py(.215, 1.120, .235), py(.290, 1.015, .255), py(.335, .915, .195), py(.350, .880, .075), py(.345, .930, -.055)], 30); f, pt = horn(HN, .066); lo, hi = around(HN, .09); add('horn', f, lo, hi, 760, Wt(Horn=1), pt(K), h=.0046, res=1.2)
    z = np.linspace(.42, 0, 320)
    def onto(x, y, out=.012, back=False): Z = z * (-1 if back else 1); q = np.stack([0 * Z + x, 0 * Z + y + dy, Z], 1); th, r = sec(q); d = np.minimum((r - prof(q[:, 1], cp_)) * .8, K.mantle(q) if y > 1.33 else 9.); i = int(np.argmax(d < out)); return A([x, y + dy, Z[i]])
    ST = curve([HN[3] + [0, .01, 0], py(.222, 1.10, .150)] + [onto(x, y) for x, y in ((.150, 1.185), (.060, 1.285), (-.040, 1.385), (-.125, 1.470))] + [py(-.170, 1.592, .030), py(-.172, 1.588, -.060)] + [onto(x, y, .012, True) for x, y in ((-.120, 1.47), (-.030, 1.36), (.070, 1.245), (.160, 1.13))] + [py(.262, 1.03, -.060), HN[18] + [0, .03, 0]], 84)
    def cord(P): T, O, D = along(P, ST); ref = nrm(np.cross(D, A([.31, .2, .93]))); a = np.arctan2((O * np.cross(D, ref)).sum(1), (O * ref).sum(1)); return np.sqrt((O * O).sum(1)) - .0125 * (.90 + .16 * np.abs(np.cos(1.5 * (a + T * 190.))))
    lo, hi = around(ST, .03); add('cord', cord, lo, hi, 900, tied(K, Wt(Hips=lambda P: sst(1.10 + dy, .98 + dy, P[:, 1]), Spine=lambda P: sst(.98 + dy, 1.10 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1])), ST), lambda t: tone(value(t) + .05 + .10 * np.clip(t['cv'], -1, 1), 'blood'), h=.0050)
    # ---- the hanger: a stag's antler for a grip, a brass shell, a black scabbard
    b0, b1 = py(.246, 1.045, -.050), py(.300, .560, -.420); BL = Limb(b0, b1, (1., 0, 0)); AN = curve([BL.at(-.03), BL.at(-.12, .004), BL.at(-.205, .018), BL.at(-.265, .044)], 16)
    def blade(P):
        q = P - b0; y = q @ BL.y; X, Z = q @ BL.x, q @ BL.z; w = prof(y, [(0, .0250), (.45, .0225), (.58, .0190), (.615, .004)]); s = smax(np.hypot(np.maximum(np.abs(X) - .008, 0), np.maximum(np.abs(Z) - w + .010, 0)) - .0100, np.maximum(-y, y - .615), .004)
        for yy, h_ in ((.020, .030), (.56, .060)): s = np.minimum(s, smax(np.hypot(np.maximum(np.abs(X) - .009, 0), np.maximum(np.abs(Z) - w + .0075, 0)) - .0115, np.abs(y - yy) - h_ * .6, .004))
        T, O, D = along(P, AN); an = np.sqrt((O * O).sum(1)) - prof(T, [(0, .0155), (.6, .0185), (.85, .0205), (1, .0165)]) - .0022 * np.sin(T * 40 + 3 * np.sin(np.arctan2(O[:, 0], O[:, 2]) * 2)); g = cap(P, BL.at(-.022 / BL.L, 0, -.055), BL.at(-.026 / BL.L, 0, .058), .0085, .0095); g = np.minimum(g, ell(P, BL.at(-.016 / BL.L), (.030, .030, .030))); g = np.minimum(g, ell(P, BL.at(-.026 / BL.L, 0, .062), (.0135, .0135, .0135))); g = np.minimum(g, ell(P, BL.at(-.024 / BL.L, 0, -.060), (.0135, .0135, .0135)))
        return np.minimum(np.minimum(s, an), g)
    def bladep(t):
        P = t['P']; y = (P - b0) @ BL.y; T, O, D = along(P, AN); an = np.sqrt((O * O).sum(1)) < .026; k = value(t); c = tone(k - .02, 'black'); c = mix(c, tone(k + .10 - .25 * sst(.5, .7, noise(P * 1., 70)), 'bone'), an * (y < -.034) * 1.); return mix(c, gold(t), np.maximum.reduce([(np.abs(y - .020) < .019) * 1., (y > .522) * 1., (y > -.046) * (y < -.0005) * 1.]))
    lo, hi = around([b1, b0, AN[-1]], .070); add('hanger', blade, lo, hi, 980, Wt(Blade=1), bladep, h=.0048, res=.95)
    # ---- on his right, a round powder flask and a bag for what he shoots
    fn = nrm(A([-.90, .05, .42])); fc = py(-.292, .905, .095); fu = nrm(A([0, 1., 0]) - fn * fn[1]); FR = np.stack([np.cross(fu, fn), fu, fn], 1)
    def flask(P):
        q = (P - fc) @ FR; r = np.hypot(q[:, 0], q[:, 1]); z_ = np.abs(q[:, 2]); d = smax(r - .068, z_ - prof(r, [(0, .030), (.045, .026), (.068, .014)]), .010); d = np.minimum(d, np.hypot(r - .066, z_) - .0100); d = np.minimum(d, smax(r - .020, z_ - .036, .005)); n = smax(np.hypot(q[:, 0], q[:, 2]) - prof(q[:, 1], [(.05, .020), (.09, .0125), (.125, .0095)]), np.maximum(.05 - q[:, 1], q[:, 1] - .125), .003); return np.minimum(d, np.minimum(n, np.min([ring(P, fc + FR @ A([x * .058, .050, 0]), FR[:, 2], .0125, .0042) for x in (-1, 1)], 0)))
    def flaskp(t): q = (t['P'] - fc) @ FR; r = np.hypot(q[:, 0], q[:, 1]); k = value(t); a = np.arctan2(q[:, 0], q[:, 1]); c = tone(k + .04, 'wood'); c = mix(c, tone(k + .22, 'bone'), sst(.0045, .0030, np.abs(r - .043 - .006 * np.cos(a * 8)))); return mix(c, gold(t), np.maximum.reduce([(r > .0585) * 1., (r < .0215) * 1., (q[:, 1] > .066) * 1.]))
    lo, hi = around([fc, fc + fu * .12], .085); add('flask', flask, lo, hi, 720, Wt(Bag=.6, Hips=.4), flaskp, h=.0046, res=1.15)
    bn = nrm(A([-.84, 0, -.54])); gs = np.cross(A([0, 1., 0]), bn); bg = py(-.262, .880, -.135); RB = np.stack([gs, A([0, 1., 0]), bn], 1); flap = lambda q: -.010 - .060 * np.sqrt(np.clip(1 - (q[:, 0] / .135) ** 2, 0, 1))
    def bag(P):
        q = (P - bg) @ RB; x, y, zz = q.T; w = prof(y, [(-.13, .100), (-.05, .124), (.07, .110), (.10, .098)]); d = smax(smax(np.abs(x) - w, np.abs(y + .008) - .112, .045), np.abs(zz + .004) - prof(y, [(-.12, .044), (-.05, .054), (.10, .028)]), .032) + .004 * np.sin(x * 40 + 1) * sst(-.02, -.10, y); f = smax(d - .0090 - .002 * np.exp(-((y - flap(q) - .008) / .006) ** 2), np.maximum(flap(q) - y, -zz - .030), .005); return np.minimum(np.minimum(d, f), np.min([cap(P, bg + RB @ A([sx * .060, .090, .0]), py(-.205, 1.045, -.07 + .05 * sx), .011, .011) for sx in (-1, 1)] + [ell(P, bg + RB @ A([0, -.056, .062]), (.014, .016, .014))], 0))
    def bagp(t): q = (t['P'] - bg) @ RB; k = value(t) + .01; c = tone(k - .03, 'deer') * [.86, .76, .74]; f = (q[:, 1] > flap(q)) * (q[:, 2] > -.02); c = mix(c, tone(k + .0, 'hide'), f * 1.); e = q[:, 1] - flap(q); c = mix(c, c * [.45, .38, .42], np.exp(-((e + .004) / .005) ** 2) * (q[:, 2] > 0)); c = mix(c, tone(k + .28, 'hide'), .7 * f * sst(.0028, .0014, np.abs(e - .014)) * (np.sin(q[:, 0] * 560) > -.1)); return mix(c, tone(k + .16, 'bone'), sst(.020, .017, np.linalg.norm(q - [0, -.056, .066], axis=1)))
    lo, hi = around([bg, py(-.205, 1.045, -.07)], .15); add('bag', bag, lo, hi, 900, Wt(Bag=1), bagp, h=.0056, res=1.0)

def ribbon(P, C, r0, r1, r2, mid, n=3, seed=0., thin=.60):
    "a lock of hair or beard: flat against what is behind it, with strands, drawn to a point. mid: the middle of the head. Gives its surface, how far along it, and how far across"
    T, O, D = along(P, C); o = nrm(P - mid); o = nrm(o - D * (o * D).sum(1)[:, None]); s = (O * np.cross(D, o)).sum(1); h_ = np.sqrt(np.maximum((O * O).sum(1) - s * s, 0)); R = prof(T, [(0, r0), (.30, r1), (.62, r1 * .84), (.86, r1 * .48), (1, r2)]); a = s / R; g = .16 * np.abs(np.sin(a * n + seed + 1.6 * np.sin(T * 6 + seed))); return (np.sqrt(s ** 2 + (h_ / thin) ** 2) - R * (1 - g)) * .66, T, a
def locks(P, LS, mid, d, k=.0045):
    "blends a list of locks into d. Gives the surface, and for the painter: how far along and across the nearest lock, and which it is"
    T_, A_, W_, best = np.zeros(len(P)), np.zeros(len(P)), np.full(len(P), -1), d.copy()
    for i, (C, r0, r1, r2) in enumerate(LS):
        w = ((P > C.min(0) - r1 * 1.5) & (P < C.max(0) + r1 * 1.5)).all(1)
        if w.any(): e, T, a = ribbon(P[w], C, r0, r1, r2, mid, n=3 + i % 2, seed=i * 1.9); d[w] = smin(d[w], e, k); m = e < best[w]; j = np.nonzero(w)[0][m]; best[j] = e[m]; T_[j] = T[m]; A_[j] = a[m]; W_[j] = i
    return d, T_, A_, W_
def lockp(k, T, a, which, k0=-.06):
    fine = .55 * np.sin(a * 11 + 2.2 * np.sin(T * 7 + which)) + .45 * np.sin(a * 23 + which + 2.5 * np.sin(T * 4)); return tone(k + k0 + .10 * (((which * .618) % 1) - .5) + .085 * fine - .12 * sst(.25, 0., T) * (which >= 0) + .08 * T, 'grizzle')

def head(K):
    J, HC, H, hk, add, Wt, value, metal = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal
    # his face, in centimetres as in face.py: broad and weathered, a heavy brow, a nose broken once, deep-set eyes the colour of amber
    MOVE = {10: (0, 8.6, 4.2), 152: (0, -9.3, 5.2), 377: (1.9, -9.1, 4.8), 400: (3.5, -8.4, 3.7), 1: (0, -1.75, 8.0), 2: (0, -2.75, 6.0), 358: (1.95, -1.60, 4.7), 327: (1.50, -2.40, 5.35), 168: (0, 3.2, 5.55), 6: (0, 1.5, 7.25), 0: (0, -4.25, 5.95), 17: (0, -5.95, 5.75), 291: (2.75, -5.05, 4.1), 13: (0, -4.80, 5.6), 14: (0, -5.0, 5.6),
            397: (5.9, -6.2, -.2), 288: (6.7, -4.2, -1.9), 365: (4.9, -7.5, 1.2), 454: (7.4, .7, -2.4), 356: (7.4, 2.5, -2.0), 345: (6.9, .55, 2.1), 362: (1.85, 2.15, 3.6), 263: (5.20, 2.45, 2.6), 386: (3.5, 3.0, 4.15), 374: (3.5, 1.85, 3.85), 285: (1.25, 3.25, 6.0), 334: (4.3, 4.35, 5.3), 300: (6.5, 3.85, 3.1), 425: (4.2, -3.2, 3.2)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.8), (7.7, 9.6, 9.0)), ell(X, (0, -3.6, -.6), (5.8, 4.8, 4.6)))
    FC = Face(H(0, .004, .052), .0116 * hk, MOVE, crown); cm, sm = FC.cm, .0116 * hk; MID = FC.m((0, 1, -3.))
    LID = ringed(A([(1.76, 2.08), (2.25, 2.52), (3.00, 2.84), (3.80, 2.86), (4.55, 2.62), (5.05, 2.28), (4.55, 2.02), (3.85, 1.84), (3.05, 1.80), (2.25, 1.90)]), 90); BALL, RB = A([3.42, 2.40, 2.15]), 1.86
    part = lambda x: prof(x, [(0, -4.92), (.8, -4.86), (1.7, -5.00), (2.8, -5.25)]); bow = lambda x: prof(x, [(0, -4.42), (.5, -4.34), (1.3, -4.55), (2.1, -4.9), (2.8, -5.25)]); low = lambda x: prof(x, [(0, -5.80), (.8, -5.74), (1.7, -5.50), (2.8, -5.25)])
    FOLD = curve([(2.10, -1.5, 0), (3.0, -2.9, 0), (3.6, -4.6, 0), (3.5, -5.9, 0)], 24)
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1))
    bent = lambda q: q - np.stack([.28 * np.exp(-((q[:, 1] - .6) / 1.3) ** 2) * sst(4.6, 6.6, q[:, 2]), 0 * q[:, 1], 0 * q[:, 1]], 1)   # the nose was broken to his left
    def skull(P):
        q = bent(cm(P)); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 7.5) & (X[:, 1] > -9.5); e = X[near]; f = d[near]
        f = blend(.5, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .22))); f = blend(1.0, f, cap(e, (1.2, 3.55, 5.55), (4.9, 4.25, 4.25), .74, .58)); ins = inside(e[:, :2], LID); f = f + .09 * np.exp(-((ins + .55) / .12) ** 2) * (e[:, 1] > 2.4) * (e[:, 2] > 1.5) + .11 * np.exp(-((ins + .85) / .20) ** 2) * (e[:, 1] < 2.1) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f)
        f = blend(.35, f, cap(e, (0, -4.62, 5.50), (1.9, -4.86, 4.72), .40, .18), cap(e, (0, -5.38, 5.42), (1.7, -5.30, 4.72), .50, .22)); f = f + .14 * np.exp(-((e[:, 1] - part(e[:, 0])) / .13) ** 2) * sst(2.7, 2.1, e[:, 0]) * (e[:, 2] > 2.5); T, g = two(e, FOLD); f = f + .26 * np.exp(-(g / .30) ** 2) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)) - .14 * np.exp(-((g - .75) / .45) ** 2) * (e[:, 0] > 2.6)
        for yy in (5.5, 6.45): f = f + .10 * np.exp(-((e[:, 1] - yy + .03 * e[:, 0] ** 2) / .16) ** 2) * sst(4.6, 3., e[:, 0])
        f = f + .14 * np.exp(-((e[:, 0] - .52 - .06 * (e[:, 1] - 4)) / .16) ** 2) * sst(2.9, 3.4, e[:, 1]) * sst(5.4, 4.7, e[:, 1]); f = blend(.35, f, ell(e, (1.35, -1.75, 5.4), (.72, .60, .78))); f = smax(f, -ell(e, (.74, -2.38, 5.75), (.38, .25, .62)), .12); d[near] = f
        return smax(d, -2.6 - q[:, 2], .3) * sm
    def facep(t):
        q = cm(t['P']); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.3, 2., z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); k = .46 + .88 * (k - .46) + .085; c = tone(k, 'weather'); P = t['P']
        m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2)
        c = m(c, [1.05, .74, .66], fr * (.60 * spot(5.0, -.2, 1.9, 1.3) + .70 * spot(0, -1.5, 1.5, 1.2))); c = m(c, [1.06, 1.05, 1.0], .5 * fr * spot(0, 6.0, 3.5, 1.5)); c = m(c, [.74, .66, .72], .45 * fr * spot(4.8, -3.9, 1.6, 2.1))
        c = m(c, [.60, .42, .50], fr * (.72 * spot(3.4, 3.05, 2.2, .75) + .50 * spot(1.5, 2.5, .75, 1.3))); c = m(c, [.66, .48, .56], .62 * fr * np.exp(-(((x - 3.4) / 1.7) ** 2 + ((y - .90 + .06 * (x - 3.4) ** 2) / .30) ** 2)))   # dark sockets, and bags under the eyes
        c = m(c, [.62, .40, .40], fr * (.55 * spot(0, -2.95, 1.1, .36) + .6 * drawn(np.hypot((x - 1.35) / .66, (y + 1.72) / .70) - 1, .18) * sst(1.4, 1.7, x))); c = m(c, [.26, .13, .18], .85 * fr * np.exp(-(((x - .76) / .38) ** 2 + ((y + 2.38) / .19) ** 2)) * (z > 4.6)); T, g = two(np.stack([x, y], 1), FOLD); c = m(c, [.56, .36, .38], .70 * fr * drawn(g, .18) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)))
        for yy in (5.5, 6.45): c = m(c, [.62, .44, .46], .6 * fr * drawn(y - yy + .03 * x ** 2, .13) * sst(4.8, 3., x))
        c = m(c, [.58, .40, .42], .7 * fr * drawn(x - .52 - .06 * (y - 4), .13) * sst(2.9, 3.4, y) * sst(5.5, 4.8, y))
        for a in (-.30, .08, .42): u, v = x - 5.35, y - 2.3; c = m(c, [.62, .44, .46], .55 * fr * drawn(v - a * u - .5 * a, .08) * sst(.1, .4, u) * sst(1.7, 1.0, u))
        c = m(c, [1.14, 1.16, 1.16], fr * (.6 * np.exp(-((sx - .12 - .28 * np.exp(-((y - .6) / 1.3) ** 2)) / .28) ** 2) * sst(-1.9, -1.2, y) * sst(3.0, 2.0, y) + .8 * np.exp(-(((sx - .16) / .36) ** 2 + ((y + 1.35) / .28) ** 2)) + .45 * spot(5.1, .9, 1.0, .38)))
        mo = (z > 2.5) * sst(2.86, 2.6, x); up = mo * sst(-.05, .05, bow(x) - y) * sst(-.03, .03, y - part(x)); lo = mo * sst(-.07, .07, y - low(x)) * sst(-.03, .03, part(x) - y); lip = tone(k, 'weather'); c = mix(c, lip * [.74, .46, .44], .8 * up); c = mix(c, lip * [.86, .58, .54], .7 * lo); c = mix(c, A([.20, .07, .09]), .9 * mo * drawn(y - part(x), .075))
        i = inside(np.stack([x, y], 1), LID); eye = z > 1.2; top_ = sst(2.1, 2.4, y - .10 * (x - 3.4)); c = m(c, [.46, .28, .34], .8 * eye * drawn(i + .52, .10) * top_); c = mix(c, A([.13, .06, .08]), eye * top_ * sst(-.20, -.11, i)); c = m(c, [.52, .30, .32], .8 * eye * (1 - top_) * sst(-.18, -.05, i)); stub = sst(-1.5, -3.5, y) * sst(3.4, 5.0, x + .4 * np.maximum(-y - 5, 0)); return mix(c, tone(k - .14, 'grizzle'), .7 * fr * np.clip(stub, 0, 1))
    wH = K.wH = Wt(Head=1); add('head', skull, H(-.118, -.155, -.02), H(.118, .125, .165), 2900, wH, facep, h=.0026, res=2.9, squash=(1, 1, .45), soft=.0055)
    for s, x in (('L', 1), ('R', -1)):
        at_ = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.40, 2.38; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), LID); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.93, .86, .80]), (len(X), 1)); c = mix(c, c * [.94, .68, .62], .6 * sst(1.0, 1.6, np.abs(X - ix))); ir = mix(np.tile(hexc('c87416'), (len(X), 1)), hexc('ffd868'), sst(.25, -.6, Y - iy) * .9) * (1 + .16 * np.sin(a * 17) * sst(.35, .6, r))[:, None]
            c = mix(c, hexc('3a1608'), sst(.86, .80, r)); c = mix(c, ir, sst(.76, .66, r)); c = glow(c, .9 * sst(.76, .66, r) * sst(.30, .40, r)); c = mix(c, A([.03, .02, .03]), sst(.36, .30, r)); c = c * (1 - .50 * sst(.55, .0, i) * sst(1.9, 2.5, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.19, .13, np.hypot(X - ix - .30 * x, Y - iy - .26)))
        add('eye' + s, lambda P, at_=at_: ell(P, at_, A([1, 1, 1.]) * RB * sm), at_ - RB * sm * 1.1, at_ + RB * sm * 1.1, 200, wH, eyep, h=.0022, res=2.4, stuff={'*': 'none'})
    def both(L):
        o = []
        for pts, *r in L:
            for x in (1, -1): o.append((curve([FC.m(A(p, float) * [x, 1, 1]) for p in pts], 12), *[v * sm for v in r]))
        return o
    # ---- eyebrows like brushes, and a grey beard that stands out at the cheeks as a wolf's ruff does
    BR = both([([(1.0, 3.75, 6.5), (2.6, 4.45, 6.35), (4.4, 4.85, 5.5), (6.1, 4.2, 4.0)], .42, .66, .10), ([(3.4, 4.5, 5.9), (4.9, 5.1, 5.2), (6.5, 5.1, 3.9)], .30, .42, .06)])
    add('brows', lambda P: locks(P, BR, MID, np.full(len(P), 9.))[0], FC.m((-7.4, 2.8, 2.4)), FC.m((7.4, 6.2, 7.6)), 420, wH, lambda t: lockp(value(t), *locks(t['P'], BR, MID, np.full(len(t['P']), 9.))[1:], k0=-.17), h=.0032, res=1.4, stuff=dict(grizzle='locks'))
    BD = both([([(7.0, 3.4, .2), (7.7, .0, .9), (8.5, -3.6, 1.0), (9.8, -7.2, .4)], .6, 1.35, .08), ([(6.9, .8, 1.6), (7.5, -3.2, 2.4), (8.3, -6.8, 2.4), (9.4, -10.4, 1.6)], .7, 1.55, .08), ([(6.0, -2.4, 3.4), (6.7, -6.0, 3.9), (7.0, -9.6, 4.0), (7.8, -11.6, 3.4)], .7, 1.65, .08),
               ([(4.7, -5.2, 4.7), (5.1, -8.4, 5.4), (4.9, -10.8, 5.7), (5.3, -13.0, 5.2)], .7, 1.65, .08), ([(2.9, -6.6, 5.7), (3.2, -9.8, 6.7), (2.9, -12.0, 7.0), (3.1, -14.2, 6.3)], .7, 1.65, .08), ([(1.0, -6.9, 6.3), (1.2, -9.8, 7.3), (.9, -12.8, 7.6), (.5, -15.2, 6.8)], .7, 1.70, .08),
               ([(6.0, -3.6, 1.6), (6.9, -7.6, 1.4), (7.6, -11.6, .8)], 1.0, 1.9, .08), ([(4.2, -7.2, 2.8), (4.7, -10.4, 3.0), (5.0, -12.6, 2.6)], 1.0, 2.0, .08), ([(.35, -3.55, 6.85), (2.0, -4.05, 6.9), (3.9, -5.5, 6.0), (5.9, -8.3, 5.4)], .46, .98, .08), ([(.3, -6.55, 6.1), (.5, -7.6, 6.7), (.5, -8.8, 7.0)], .5, .8, .2)])
    def fill(P): X = cm(P); X[:, 0] = np.abs(X[:, 0]); return np.min([cap(X, (6.3, -2.6, .6), (4.8, -7.6, 3.0), 1.35, 1.9), cap(X, (4.8, -7.6, 3.0), (0, -9.4, 4.6), 1.9, 2.3)], 0) * sm
    beard = lambda P: locks(P, BD, MID, fill(P)); low_ = lambda P: HC[1] - P[:, 1]
    add('beard', lambda P: beard(P)[0], FC.m((-11.5, -20.4, -2.2)), FC.m((11.5, 4.2, 9.6)), 2600, Wt(Head=lambda P: sst(.33, .14, low_(P)) + .1, Chest=lambda P: .55 * sst(.16, .36, low_(P))), lambda t: lockp(value(t) + .05 * sst(6, 1, np.abs(cm(t['P'])[:, 0])), *beard(t['P'])[1:], k0=-.05), h=.0044, res=1.15, stuff=dict(grizzle='locks'))
    # ---- long grey hair, thrown back from under the hat
    HR = both([([(6.7, 6.4, 1.2), (7.9, 2.4, -.6), (8.6, -2.2, -1.6), (9.9, -6.6, -2.6)], .8, 1.5, .1), ([(6.4, 6.6, -2.4), (8.5, 1.6, -4.4), (8.9, -3.6, -5.6), (10.3, -7.8, -7.0)], 1.6, 2.3, .1), ([(5.6, 7, -7), (7.9, .6, -9.2), (8.0, -5.0, -10.0), (9.3, -9.8, -11.8)], 2.2, 2.7, .1), ([(3.0, 7, -10.5), (4.2, 0, -13.0), (4.3, -6, -13.3), (5.4, -11.6, -15.2)], 2.4, 2.9, .1),
               ([(.6, 7, -11.4), (1.0, -1, -13.9), (1.1, -7, -14.0), (.9, -12.8, -16.2)], 2.4, 2.9, .1), ([(5.6, -1, -10.6), (6.4, -6, -12.6), (6.9, -10.8, -15.4)], .9, 1.5, .1), ([(7.9, -1.0, -6.6), (9.3, -5.0, -8.4), (10.8, -8.8, -10.8)], .8, 1.3, .1)])
    def cap_(P): q = cm(P); d = ell(q, (0, 3.7, -4.0), (8.15, 10.3, 9.9)); d = smax(d, q[:, 2] - .8 - .45 * np.maximum(q[:, 1] - 1, 0), .6); return smax(d, -(q[:, 1] + 6.5), 1.) * sm
    hair = lambda P: locks(P, HR, MID, cap_(P))
    add('hair', lambda P: hair(P)[0], FC.m((-12.6, -19.4, -18.6)), FC.m((12.6, 9.5, 3.6)), 2300, Wt(Head=lambda P: sst(.34, .12, low_(P)) + .12, Chest=lambda P: .6 * sst(.14, .36, low_(P))), lambda t: lockp(value(t), *hair(t['P'])[1:], k0=-.09), h=.0052, res=1.05, stuff=dict(grizzle='locks'))

def hat(K):
    "tall and soft, pinched at the front, with a narrow brim; a red cord, a brass pin, a brush of boar's bristles and two long feathers from a pheasant's tail"
    HC, H, hk, add, Wt, value, metal = K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal; wH = K.wH; HO = H(0, .068, -.014); RH = turnm(.04, -.15, .07); hl = lambda P: (P - HO) @ RH / hk; W = lambda p: HO + RH @ A(p) * hk
    polar = lambda q: (np.arctan2(q[:, 0], q[:, 2]), np.hypot(q[:, 0], (q[:, 2] - .002) / 1.08)); CR = [(-.03, .1440), (.0, .1425), (.05, .1340), (.12, .1210), (.19, .1100), (.25, .0960)]
    def crown(P): q = hl(P); th, r = polar(q); y = q[:, 1] + .30 * np.maximum(-q[:, 2] - .02, 0) * sst(.08, .22, q[:, 1]); pin = .022 * np.exp(-((np.abs(q[:, 0]) - .078) / .034) ** 2) * sst(.02, .10, q[:, 2]) * sst(.08, .19, y) + .020 * np.exp(-(q[:, 0] / .040) ** 2) * sst(.17, .23, y); sl = .006 * np.sin(y * 42 + 2 * np.sin(th * 2)) * sst(.03, .10, y); return (smax(r - prof(y, CR) - sl, np.maximum(y - .232, -.03 - y), .040) + pin) * .84 * hk
    by = lambda th, r: .004 + .050 * sst(.14, .27, r) * (.30 - .70 * np.cos(2 * th)) * np.where(np.cos(th) < 0, .7, 1.) + .020 * np.exp(-((th + 1.5) / .6) ** 2) * sst(.15, .25, r)
    def brim(P): q = hl(P); th, r = polar(q); R = .246 + .008 * np.sin(th * 2 + 1) + .005 * np.sin(th * 5); return smax((np.abs(q[:, 1] - by(th, r)) - .0085 - .0045 * np.exp(-((r - R + .010) / .008) ** 2)) * .78, np.maximum(r - R, .06 - r) * .9, .009) * hk
    def feltp(rim): 
        def f(t): q = hl(t['P']); th, r = polar(q); k = value(t) - .05; c = tone(k, 'loden') * [1.02, .98, .92]; c = mix(c, c * [1.2, 1.1, .92], .4 * sst(.5, .75, noise(t['P'], 14))); e = sst(.226, .232, r + .008 * np.sin(th * 2 + 1)) * rim; return dark(mix(c, tone(k + .06, 'hide'), e), e, .45)
        return f
    fe = dict(loden='felt'); add('crown', crown, HO - [.20, .06, .21], HO + [.20, .30, .21], 1100, wH, feltp(0.), h=.0055, stuff=fe, res=1.1); add('brim', brim, HO - .31, HO + .31, 1000, wH, feltp(1.), h=(.0055, .0048, .0055), stuff=fe, res=1.15)
        # two turns of cord
    def cords(P): q = hl(P); th, r = polar(q); d = np.min([np.hypot(r - prof(q[:, 1], CR) - .006, q[:, 1] - y_) for y_ in (.019, .040)], 0); return (d - .0125 * (.90 + .14 * np.abs(np.cos(th * 22 + q[:, 1] * 160)))) * hk
    add('hatcord', cords, HO - [.19, .05, .20], HO + [.19, .10, .20], 620, wH, lambda t: tone(value(t) + .05 + .10 * np.clip(t['cv'], -1, 1), 'blood'), h=.0046)
    pin = W([-.136, .034, .030]); pn = nrm(RH @ A([-1., .05, .30])); BU = np.random.default_rng(5); BRS = []
    for i in range(15): u = BU.uniform(-1, 1, 2); w = nrm(A([-.34 + .28 * u[0], 1., -.22 + .42 * u[1]])); p0 = A([-.138, .036, .016]); BRS.append((W(p0) + (RH @ w) * np.linspace(0, .150 + .030 * u[0], 6)[:, None] * hk + (RH @ A([-.10, -.06, -.16])) * (np.linspace(0, 1, 6)[:, None] ** 2) * .16 * hk, .0150 * hk))
    def brush(P):
        d = np.full(len(P), 9.)
        for C, r in BRS: T, O, D = along(P, C); d = np.minimum(d, (np.sqrt((O * O).sum(1)) - r * prof(T, [(0, .8), (.5, .85), (.85, .55), (1, .12)])) * .9)
        q = P - pin; h = q @ pn; rr = np.linalg.norm(q - h[:, None] * pn, axis=1); return np.minimum(d, smax(rr - .030 * hk, np.abs(h - .004) - .010 + .18 * rr, .004))
    def brushp(t): T = np.min([along(t['P'], C)[0] + 9. * (np.sqrt((along(t['P'], C)[1] ** 2).sum(1)) > r * 1.3) for C, r in BRS], 0); T = np.minimum(T, 1); k = value(t) + .05; c = tone(k - .06, 'hide') * [.7, .66, .72]; c = mix(c, tone(k + .16, 'sack'), sst(.60, .86, T)); q = t['P'] - pin; h = q @ pn; rr = np.linalg.norm(q - h[:, None] * pn, axis=1); return mix(c, metal('gold')(t), (rr < .031 * hk) * (np.abs(h) < .018))
    lo, hi = around(np.vstack([C for C, r in BRS] + [pin[None]]), .035); add('brush', brush, lo, hi, 900, wH, brushp, h=.0046, res=1.1, stuff=dict(hide='locks', sack='locks'))
    FE = [(curve([W(p) for p in pts], 26), sd) for pts, sd in (([(-.128, .050, -.016), (-.168, .170, -.070), (-.196, .285, -.190), (-.190, .335, -.350), (-.166, .315, -.500)], 0.), ([(-.124, .050, -.036), (-.190, .140, -.110), (-.246, .205, -.235), (-.262, .215, -.380)], 1.))]
    def vane(P):
        best = np.full(len(P), 9.); S_ = np.zeros(len(P)); T_ = np.zeros(len(P)); I_ = np.zeros(len(P))
        for i, (C, sd) in enumerate(FE): T, O, D = along(P, C); sd_ = nrm(np.cross(D, RH @ A([.55, .8, 0.]))); s = (O * sd_).sum(1); n = np.sqrt(np.maximum((O * O).sum(1) - s * s, 0)); w = prof(T, [(0, .006), (.10, .020), (.35, .034), (.75, .026), (1, .003)]) * hk; d = smax(np.abs(s) - w, n - .0055 * hk - .0035 * np.exp(-(s / .006) ** 2), .004) * .85; m = d < best; best = np.where(m, d, best); S_ = np.where(m, s / w, S_); T_ = np.where(m, T, T_); I_ = np.where(m, sd, I_)
        return best, S_, T_, I_
    def vanep(t): d, s, T, i = vane(t['P']); k = value(t) + .05; bar = np.sin((T * (17 - 3 * i) - .9 * np.abs(s)) * 2 * pi); fine = .05 * np.sin((np.abs(s) * 3 + T * 60) * 2.5); c = tone(k + .02 + fine, 'rust') * [1.08, .98, .84]; c = mix(c, tone(k - .20 + fine, 'hide') * [.62, .56, .62], sst(.45, .75, bar)); return mix(c, tone(k + .24, 'bone'), sst(.14, .06, np.abs(s)) * .8)
    lo, hi = around(np.vstack([C for C, s in FE]), .045); up_ = lambda P: np.linalg.norm(P - FE[0][0][0], axis=1) / hk
    add('feathers', lambda P: vane(P)[0], lo, hi, 900, Wt(Head=lambda P: sst(.14, .03, up_(P)) + 1e-3, Plume=lambda P: sst(.03, .14, up_(P)) * sst(.42, .22, up_(P)), PlumeTip=lambda P: sst(.22, .42, up_(P))), vanep, h=.0046, res=1.25, stuff=dict(rust='feather', hide='feather', bone='none'))

def right_arm(K):
    "a full sleeve with a turned-back cuff, and a glove"
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; m = A([-1, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr)
    def slv(P):
        t, r, th = U(P); fo = lambda u: np.sin(u * 17 + 2.2 * np.sin(th + .6)); a = smax((r - prof(t, [(-.30, .05), (-.12, .096), (.15, .106), (.55, .096), (.9, .084), (1.1, .070)]) - .0065 * fo(t) * sst(.25, .8, t)) * .8, np.maximum(-.32 - t, t - 1.12) * U.L, .02); t, r, th = F(P); b = smax((r - prof(t, [(-.2, .060), (0, .084), (.4, .082), (.8, .070), (1, .064)]) - .006 * np.sin(t * 19 + 2 * np.sin(th + 1)) * sst(.7, .1, t)) * .8, np.maximum(-.15 - t, t - .90) * F.L, .02); return blend(.03, a, b) + K.hid(P)
    def slp(t): u, r, th = U(t['P']); k = value(t) - .03; c = tone(k, 'loden'); se = np.abs(np.abs(th) - pi) * r; return mix(c, c * [.5, .5, .55], .7 * sst(.0036, .0016, se) * (F(t['P'])[0] < .1))
    lo, hi = around([U.at(-.35), El, F.at(.95)], .13); add('sleeveR', slv, lo, hi, 860, Wt(UpperArm_R=lambda P: sst(.12, -.12, F(P)[0]) * sst(-.35, .05, U(P)[0]) + 1e-3, Forearm_R=lambda P: sst(-.12, .12, F(P)[0]), Chest=lambda P: 1.6 * sst(.06, -.25, U(P)[0])), slp, h=.0062)
    def cu(P): t, r, th = F(P); return t, r, th, .50 + .03 * np.cos(th * 2) + .05 * np.exp(-((np.abs(th) - 2.4) / .35) ** 2)
    def cuff(P): t, r, th, e = cu(P); R = prof(t, [(.46, .118), (.70, .106), (.92, .086), (.98, .078)]) + .005 * np.exp(-((t - e - .05) / .03) ** 2); return smax(np.abs((r - R) * .9) - .0125, np.maximum(e - t, t - .97) * F.L, .010)
    def cufp(t): u, r, th, e = cu(t['P']); c = K.leather('hide', .01)(t); k = value(t); return mix(c, tone(k + .28, 'hide'), .75 * sst(.0030, .0016, np.abs((u - e) * F.L - .016)) * (np.sin(th * 60) > -.2))
    lo, hi = around([F.at(.45), F.at(1.)], .14); add('cuffR', cuff, lo, hi, 460, Wt(Forearm_R=1), cufp, h=.0055)
    gunhand(K, Wr, El)

# how each hand holds the gun. Seen from the gun (its own space: +X up, +Y to the muzzle, +Z to the left): which way the hand's own axes point, and where its wrist is.
# The glove takes the thin of the stock from the right, thumb over the top; the paw lies under the barrel with its palm up
def on_gun(roll, slant, at, where, side):
    "roll: how far the palm is turned from facing straight across. slant: how far the fingers point along the gun instead of across it. at: where the gun's middle runs, seen from the hand. where: how far up the gun"
    c, s_ = np.cos(roll), np.sin(roll); p, e = (A([c, 0, -s_]), A([-s_, 0, -c])) if side == 'L' else (A([-s_, 0, c]), A([-c, 0, -s_])); y = A([0, 1., 0]); a = np.sin(slant) * y + np.cos(slant) * e; g = np.cos(slant) * y - np.sin(slant) * e; R = np.stack([a, g, p], 1); return R, A([0, where, 0]) - R @ A(at)
SLANT, GRIP = .85, A([.090, .004, .0365]); HOLD = .355   # HOLD: where the wolf's hand takes the gun
ON = dict(R=on_gun(-.60, SLANT, GRIP, .0, 'R'), L=on_gun(.34, .50, A([.080, .0, .0395]) * PAW, HOLD, 'L'))
def gunhand(K, Wr, El):
    "the glove, closed round the stock, with its first finger at the trigger"
    R_ = frame_of(Wr, El, -1); hs = S['hand']; loc = lambda P: (P - Wr) @ R_; K.grips['R'] = (Wr + R_[:, 0] * .088 * hs, R_[:, 0], R_[:, 1], R_[:, 2]); d_, e_, p_ = A([np.sin(SLANT), np.cos(SLANT), 0]), A([np.cos(SLANT), -np.sin(SLANT), 0]), A([0, 0, 1.])
    def w(y, th, r): th = np.radians(th); return GRIP + d_ * y + (e_ * np.sin(th) - p_ * np.cos(th)) * r   # up the gun, round it (0 on its right, 90 below, 180 on its left), and out from its middle
    FI = [curve([w(.046, 8, .055), w(.078, 22, .051), w(.096, 55, .053), w(.088, 92, .053)], 9)] + [curve([w(y, -4, .057), w(y + .004, 42, .0505), w(y + .004, 95, .0485), w(y + .002, 150, .0475), w(y, 192, .0470)], 11) for y in (.022, -.011, -.043)]; TH = curve([A([.018, .030, -.012]), w(.006, -62, .054), w(.030, -108, .049), w(.060, -140, .048)], 10); WB = A([.046, -.002, -.021])
    def hand(P):
        q = loc(P); d = blend(.018, rbox(q, WB, (.046, .046, .0215), .018), cap(q, (-.034, 0, -.006), (.026, 0, -.018), .045, .042))
        for i, C in enumerate(FI): f = tube(q, C, [(0, .0190), (.5, .0178), (1, .0160)]); d = blend(.0055, d, f); d = blend(.008, d, ell(q, C[1] + [-.002, 0, -.006], (.0160, .0140, .0120)))
        return smin(d, tube(q, TH, [(0, .0250), (.4, .0215), (1, .0170)]), .010) * .95
    def paint(t): q = loc(t['P']); k = K.value(t) + .05; c = tone(k, 'glove'); st = np.exp(-((np.abs(q[:, 1]) - .038) / .0020) ** 2) * (q[:, 2] < -.034) * (q[:, 0] < .080) * (np.sin(q[:, 0] * 820) > -.2); return mix(c, tone(k + .22, 'glove'), st * .8)
    lo, hi = around([Wr + R_ @ v for C in FI + [TH] for v in C] + [Wr - R_[:, 0] * .05], .040); K.add('handR', hand, lo, hi, 900, K.Wt(Hand_R=1), paint, h=.0043, res=1.15)

def left_arm(K):
    """the arm that is turning into a wolf's. At the shoulder it is still his own, in its torn sleeve; then the skin darkens, its veins show, the first hair comes through, and from the elbow on it is all wolf.
    It also begins as thick as the other arm, and only grows out of proportion on its way down"""
    add, Wt, value = K.add, K.Wt, K.value; Sh, El, Wr = wolfarm(K.J); U, F = Limb(Sh, El), Limb(El, Wr); ROW = .125
    def at(P): t, r, a = U(P); t2, r2, a2 = F(P); far = sst(-.16, .16, t2); return t, r, t2, r2, ((a * (1 - far) + a2 * far) / (2 * pi)) % 1, ((t * U.L) * (1 - far) + (U.L + t2 * F.L) * far) / ROW
    def grown(P, u, v): return sst(.1, 4.6, v + .5 * np.sin(2 * pi * u * 3 + 1) + 1.1 * (noise(P, 11) - .5))   # how far the change has gone, from 0 to 1
    SP = []; rg = np.random.default_rng(4)
    for i in range(7): a = i * 2.4; o = U.x * np.sin(a) + U.z * np.cos(a); SP.append((spike(U.at(.72 + .045 * i) + o * .078, o * .36 + U.y * .90, .075 + .008 * i, U.y * .25), .024 + .001 * i))
    for i in range(5): SP.append((spike(F.at(.02 + .07 * i) + (F.x * (.25 * (i % 2 * 2 - 1)) - F.z) * .072, -F.z * .9 + F.y * .55 + F.x * .2 * (i % 2 * 2 - 1), .135 - .012 * i, F.y * .4), .034))   # at the elbow
    for i in range(6): SP.append((spike(F.at(.34 + .12 * i) + (F.x * .5 - F.z * .7) * .074, F.x * .35 - F.z * .55 + F.y * .9, .110, F.y * .2), .029))   # along the outside of the forearm
    def bare(P):
        t, r, t2, r2, u, v = at(P); a = smax((r - prof(t, [(-.34, .060), (-.10, .086), (.10, .088), (.42, .083), (.70, .083), (1.1, .084)])) * .9, np.maximum(-.34 - t, t - 1.12) * U.L, .03); b = smax((r2 - prof(t2, [(-.2, .080), (0, .092), (.24, .114), (.50, .104), (.80, .085), (1.05, .081)])) * .9, np.maximum(-.18 - t2, t2 - 1.06) * F.L, .02)
        a = blend(.022, a, cap(P, U.at(.36) + U.z * .028, U.at(.74) + U.z * .030, .066, .060)); a = blend(.022, a, cap(P, U.at(.30) - U.z * .030 + U.x * .010, U.at(.62) - U.z * .026, .064, .058)); return blend(.035, a, b)   # the two muscles of the upper arm
    def fur(P, u, v): h, a, s, o = tufts(u, v, 10); g = grown(P, u, v); on = sst(.22, .66, g + .16 * (o - .5)); return h * on ** 1.3, a, s, o, on, g   # it rises out of the skin little by little
    def arm(P):
        d = bare(P); m = np.abs(d) < .045; t, r, t2, r2, u, v = at(P[m]); h, _, _, _, on, _ = fur(P[m], u, v); d[m] -= .021 * h; return np.minimum(d, spikes(P, SP)) * .88
    def armp(t):
        P = t['P']; u_, r, t2, r2, u, v = at(P); h, a, s, o, on, g = fur(P, u, v); st = hairs(u, v); back = .5 - .5 * np.cos(2 * pi * u); k = value(t) + .05 - .08 * back * g + .07 * noise(P, 9); d = bare(P); far = sst(.006, .020, d - .021 * h)
        c = pelt(k, a, s, o, streak=st); c = mix(c, tone(k - .02 - .05 * np.abs(a) + 1.3 * st, 'grizzle'), .75 * sst(.95, .45, g))   # the first hair is as grey as his own
        vein = lambda f, w: np.exp(-((noise(P + .05 * noise(P, 30)[:, None], f) - .5) / w) ** 2); ill = sst(.0, .40, g); skin = tone(.43 + .74 * (k - .46), 'weather') * [1., .95, .90]; skin = mix(skin, tone(k - .12, 'grizzle') * [1.10, .88, .88], .85 * ill)
        skin = mix(skin, A([.19, .08, .12]) * (.5 + .8 * k)[:, None], np.maximum(.50 * vein(15, .022), .42 * vein(34, .040)) * sst(-.06, .12, g) * sst(.9, .5, g)); q = st + .05 * (noise(P, 60) - .5); th = .11 - .24 * sst(.0, .42, g); skin = mix(skin, tone(k - .10 + 1.1 * st, 'grizzle'), .80 * sst(th, th + .05, q) * sst(.02, .12, g))   # hair by hair, closer and closer together
        c = mix(skin, c, sst(.15, .60, on + .9 * st)); tuft = spikes(P, SP) < bare(P) - .021 * h; return mix(c, pelt(k + .06, .5 * np.sin(u * 90 + v * 7), .6 + .4 * sst(.02, .09, d), o, streak=st), far * tuft)
    lo, hi = around([U.at(-.3), El, F.at(1.0)], .215); add('arm', arm, lo, hi, 3000, Wt(UpperArm_L=lambda P: sst(.16, -.16, F(P)[0]) * sst(-.40, .0, U(P)[0]) + 1e-3, Forearm_L=lambda P: sst(-.16, .16, F(P)[0]) * sst(1.10, .92, F(P)[0]), Hand_L=lambda P: sst(.92, 1.10, F(P)[0]), Chest=lambda P: 1.4 * sst(.02, -.30, U(P)[0])), armp, h=.0058, res=1.25)
    # ---- what is left of the sleeve: whole at the shoulder, and below that torn to strips that hang down over the arm
    STRIPS = [(.35, .034, .44, .3), (1.55, .040, .60, 1.2), (2.75, .036, .38, 2.), (-1.25, .034, .32, .8), (-2.45, .032, .50, 2.6)]; PR = [(-.30, .078), (-.12, .104), (.06, .112), (.25, .120), (.9, .128)]   # where round the arm, half as wide, how far down, and a number of its own
    def deep(P, t, a):
        "how far inside the cloth, in metres"
        i = (.10 + .035 * (np.abs(((a * 1.43 + .2) % 1) - .5) * 4 - 1) - t) * U.L
        for a0, w, l, n in STRIPS: da = ((a - a0 + pi) % (2 * pi) - pi) * .115 - .018 * np.sin(t * 5 + n); i = np.maximum(i, np.minimum(w * np.clip(1 - np.maximum(t, 0) / l, 0, 1) ** .55 * (1 + .16 * np.sin(t * 43 + n * 5) + .12 * np.sin(t * 101 + n)) - np.abs(da), (l - t) * U.L))
        return i
    wav = lambda t, a: .005 * np.sin(a * 5 + 1) * sst(-.3, .1, t) + .004 * np.sin(t * 15 + a * 2) * sst(.1, .4, t)
    def cloth(P, t, r, a): w = sst(-.02, .22, t); return (r - prof(t, PR)) * (1 - w) + (bare(P) / .9 - .019 - .012 * sst(.2, .6, t)) * w - wav(t, a)   # how far outside the cloth: it hangs round the shoulder, and its strips lie along the arm
    def torn(P): t, r, a = U(P); return smax(np.abs(cloth(P, t, r, a)) * .85 - .0070, np.maximum((-.28 - t) * U.L, -deep(P, t, a)) * .8, .005)
    def tornp(t): P = t['P']; u, r, a = U(P); k = value(t) - .07; inn = cloth(P, u, r, a) < -.003; c = tone(k, 'loden'); c = np.where(inn[:, None], tone(k - .14, 'hide'), c); return mix(c, tone(k + .18 + .2 * np.sin(a * 90 + u * 30), 'loden') * [1.1, 1.05, .9], .85 * sst(.0085, .002, deep(P, u, a)))
    lo, hi = around([U.at(-.25), U.at(.75)], .165); add('torn', torn, lo, hi, 1050, Wt(UpperArm_L=lambda P: sst(-.40, .0, U(P)[0]) + 1e-3, Chest=lambda P: 1.4 * sst(.02, -.30, U(P)[0])), tornp, h=.0052, res=1.1)
    paw(K, 'L', 1, Wr, El, PAW, 1700)

def legs(K):
    "loose breeches of deerskin; long leather gaiters buttoned down the outside and strapped under the knee; square-toed shoes"
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; gold = metal('gold')
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def br(P, T=T, x=x): t, r, a = T(P); fo = .011 * np.sin(a * 4 + 3 * t + .6 * x) * sst(.0, .5, t) * sst(1.02, .8, t) + .006 * np.sin(t * 22 + 2 * np.sin(a)) * sst(.55, .95, t); return smax((r - prof(t, [(-.25, .03), (-.12, .080), (.12, .114), (.35, .136), (.62, .140), (.84, .122), (.98, .088), (1.08, .05)]) - fo) * .8, np.maximum(-.28 - t, t - 1.08) * T.L, .02)
        def brp(t, T=T, x=x): u, r, a = T(t['P']); return K.leather('deer', -.06, lambda P: ((((a - x * pi / 2 + pi) % (2 * pi)) - pi) * r, u * T.L))(t)
        lo, hi = around([T.at(-.25), T.at(1.1)], .16); add('breech' + s, br, lo, hi, 560, Wt(**{'Hips': lambda P, T=T: sst(.28, -.12, T(P)[0]), th_: lambda P, T=T: sst(-.12, .28, T(P)[0]) + .02, sh_: lambda P, T=T: .55 * sst(.85, 1.08, T(P)[0])}), brp, h=.0068, res=.95)
        fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.15 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_   # outward, up, forward
        top = lambda a: -.16 - .05 * np.cos(a)   # the gaiter reaches over the front of the knee
        GR = [(-.24, .126), (-.10, .110), (.0, .098), (.08, .088), (.28, .099), (.58, .078), (.82, .060), (.95, .064), (1.06, .078)]
        def gait(P, Q=Q, x=x):
            t, r, a = Q(P); w = .0055 * np.abs(np.sin(t * 13 + 1.3 * np.sin(a + .6 * x))) ** .8 * sst(.35, .6, t); d = np.abs((r - prof(t, GR) - w - .0035 * np.exp(-((t - top(a) - .03) / .03) ** 2)) * .88) - .0095; d = smax(d, np.maximum(top(a) - t, t - 1.04 - .06 * np.cos(a)) * Q.L, .008); b = a * x - pi / 2; return d - .0045 * sst(.16, .12, np.abs(b - .07)) * sst(.0, .03, t)
        BT = [(Q.at(u) + (Q.x * x) * (prof(A([u]), GR)[0] + .013) * .998 + Q.z * .004, u) for u in (.16, .27, .38, .49, .60, .71, .82)]
        def straps(P, Q=Q, x=x, BT=BT):
            t, r, a = Q(P); d = smax(np.abs(r - prof(t, GR) - .014) - .0085, np.abs(t - .055 - .012 * np.cos(a)) * Q.L - .0165, .004); b = Q.at(.055 + .010, 0, prof(A([.06]), GR)[0] + .026); R_ = np.stack([Q.x, Q.y, Q.z], 1); d = np.minimum(d, buckle(P, b, .021, .022, R_)); return np.minimum(d, np.min([ell(P, p, (.0125, .0125, .0125)) for p, u in BT], 0))
        def strapp(t, Q=Q, BT=BT): P = t['P']; k = value(t); c = tone(k - .10, 'hide'); u, r, a = Q(P); c = mix(c, tone(k + .16, 'bone'), (np.min([np.linalg.norm(P - p, axis=1) for p, u_ in BT], 0) < .0145) * 1.); return mix(c, gold(t), (np.abs(a) < .42) * (r > prof(u, GR) + .0235) * (u < .15))
        def gaitp(t, Q=Q, x=x): u, r, a = Q(t['P']); inn = r < prof(u, GR) - .004; k = value(t); c = K.leather('hide', .01, lambda P: ((a * x - pi / 2 + .085) * r, u * Q.L))(t); c = mix(c, tone(k + .26, 'hide'), .7 * sst(.0032, .0016, np.abs((u - top(a)) * Q.L - .014)) * (np.sin(a * 60) > -.2)); mud = sst(.9, 1.1, u + .3 * (noise(t['P'], 22) - .5)); c = mix(c, c * [.80, .70, .62] + .02, .7 * mud); return np.where(inn[:, None], tone(k - .2, 'hide'), c)
        lo, hi = around([Q.at(-.26), Q.at(1.1)], .135); lo[1] = max(lo[1], .02); wQ = Wt(**{sh_: lambda P, Q=Q: sst(1.10, .84, Q(P)[0]) * (1 - .55 * sst(.0, -.22, Q(P)[0])) + .001, ft: lambda P, Q=Q: sst(.84, 1.10, Q(P)[0]), th_: lambda P, Q=Q: .55 * sst(.0, -.22, Q(P)[0])}); add('gaiter' + s, gait, lo, hi, 900, wQ, gaitp, h=.0058, res=1.05)
        lo, hi = around([Q.at(0), Q.at(.9)], .135); add('straps' + s, straps, lo, hi, 620, wQ, strapp, h=.0044, res=1.05)
        def shoe(P, fl=fl):
            u, v, z = fl(P); w = prof(z, [(-.085, .042), (-.02, .050), (.08, .060), (.175, .062), (.235, .056), (.262, .040)]); hg = prof(z, [(-.09, .12), (0, .150), (.07, .116), (.15, .082), (.22, .062), (.262, .044)]); X = np.stack([(u + .004) / w, np.maximum(v - .022, -.03) / hg, (z - .084) / .182], 1); f = (np.sum(np.abs(X) ** 2.9, 1) ** (1 / 2.9) - 1) * .050 - .0038 * np.sin(z * 85 + 1) * np.exp(-((z - .120) / .030) ** 2) * (v > .04)
            sole = smax(f - .0095, np.maximum(v - .026, -v), .004); heel = rbox(np.stack([u, v, z], 1), (0, .020, -.046), (.044, .022, .036), .010); return smax(np.minimum(np.minimum(f, sole), heel), -v, .003)
        def shoep(t, fl=fl): u, v, z = fl(t['P']); k = value(t) + .01; c = tone(k - .05, 'hide') * [.86, .82, .88]; c = mix(c, c * [.95, .84, .74] + .035, .6 * sst(.09, .02, v + .05 * (noise(t['P'], 22) - .5))); return mix(c, tone(k - .22, 'black'), sst(.029, .025, v))
        lo, hi = around([fo - tu_ * .10, fo + tu_ * .27], .09); lo[1], hi[1] = -.02, .19; add('shoe' + s, shoe, lo, hi, 620, Wt(**{ft: 1}), shoep, h=.0056)

LOCKWORK = 'steel'
def gun(K):
    "the blunderbuss: +Y toward the muzzle, +X up. The right hand holds it at 0, the left at HOLD (see ON)"
    add, value, metal = K.add, K.value, K.metal; hb = K.Wt(Weapon=1); brass, steel = metal('gold'), metal('steel', k0=-.08); AX = .034
    def stock(P):
        X, Y, Z = P.T; ax_ = prof(Y, [(-.37, -.098), (-.26, -.078), (-.12, -.036), (0, -.010), (.12, .004), (.6, .006)]); hx = prof(Y, [(-.37, .082), (-.32, .078), (-.18, .050), (-.03, .029), (.05, .030), (.14, .042), (.26, .038), (.34, .032), (.50, .026)]); hz = prof(Y, [(-.37, .036), (-.2, .034), (-.02, .026), (.12, .036), (.26, .034), (.36, .030), (.50, .025)])
        d = (np.sqrt(np.sqrt(((X - ax_) / hx) ** 4 + (Z / hz) ** 4)) - 1) * np.minimum(hx, hz) * .9; d = smax(d, np.maximum(-.370 - Y, Y - .50), .010); ck = ell(P, (-.060, -.235, -.030), (.040, .095, .022)); return blend(.015, d, ck)   # the cheek rest of a German stock
    def stockp(t):
        X, Y, Z = t['P'].T; k = value(t) + .03 + .04 * np.sin(Y * 60 + X * 90 + 3 * np.sin(Y * 14)); c = tone(k, 'wood'); s_ = np.abs(Z) > .010; w = np.full(len(k), 9.)
        for cx, cy, r0, tn, a0, f in ((-.100, -.285, .046, 1.6, 0, 1), (-.062, -.175, .030, 1.4, 2, -1), (-.130, -.205, .020, 1.2, 1, -1)): r = np.hypot(X - cx, Y - cy); an = (np.arctan2(X - cx, Y - cy) * f - a0) / (2 * pi); w = np.minimum(w, np.where(r < r0, np.abs(((r / r0 * tn - an + .5) % 1) - .5) / tn * r0, 9))
        w = np.minimum(w, np.where((Y > .22) & (Y < .46), np.abs(X - .002 - .012 * np.sin(Y * 42)), 9)); c = mix(c, tone(k + .24, 'bone'), s_ * sst(.0052, .0030, w)); pb = np.hypot(((Y / .075) % 1 - .5) * .075, X - .002); c = mix(c, tone(k + .28, 'bone'), s_ * (Y > .22) * (Y < .46) * sst(.0095, .0078, pb)); return mix(c, mix(tone(k + .22, 'bone'), brass(t), (Y > 0) * 1.), np.maximum(Y < -.342, Y > .470) * 1.)
    add('stock', stock, (-.20, -.39, -.07), (.06, .52, .06), 800, hb, stockp, h=(.0046, .0062, .0044), group=1, res=1.15)
    BR = [(.06, .0330), (.20, .0300), (.40, .0270), (.52, .0290), (.60, .0400), (.665, .0620), (.690, .0760)]
    def barrel(P):
        X, Y, Z = P[:, 0] - AX, P[:, 1], P[:, 2]; r, a = np.hypot(X, Z), np.arctan2(X, Z); R = prof(Y, BR) * np.where(Y < .30, poly(a, 8, 1.), 1.) + .0045 * sum(np.exp(-((Y - c) / .010) ** 4) for c in (.085, .310, .500)) + .006 * np.exp(-((Y - .682) / .010) ** 4); d = smax((r - R) * .8, np.maximum(.06 - Y, Y - .692), .004); return smax(d, -np.maximum((r - prof(Y, [(.40, .017), (.52, .019), (.60, .030), (.665, .052), (.695, .068)])) * .8, .46 - Y), .003)
    def barp(t): X, Y, Z = t['P'].T; r = np.hypot(X - AX, Z); a = np.arctan2(X - AX, Z); c = brass(t); k = value(t); gr = np.maximum(sst(.0030, .0016, np.abs(Y - .565 - .012 * np.sin(a * 6))), sst(.0030, .0016, np.abs(Y - .335))); c = mix(c, c * [.46, .36, .34], .8 * gr); ins = (r < prof(Y, BR) - .004) * (Y > .47); return mix(c, A([.06, .03, .05]) + .25 * c * sst(.60, .69, Y)[:, None], ins * 1.)
    add('barrel', barrel, (-.06, .04, -.10), (.13, .71, .10), 1250, hb, barp, h=(.0044, .0058, .0044), group=1, res=1.25)
    def lock(P):   # a wheel lock: the plate, the cover of the wheel, and the cock that holds the stone against it
        X, Y, Z = P.T; d = smax(smax(np.hypot((X + .002) / .030, (Y - .13) / .105) * .030 - .030, np.abs(Z + .040) - .0065, .003), -9 + 0 * X, .001); d = np.minimum(d, smax(np.hypot(X - .004, Y - .120) - .0330, np.abs(Z + .048) - .0085, .005)); d = np.minimum(d, ell(P, (.004, .120, -.058), (.012, .012, .006)))
        d = np.minimum(d, blend(.006, cap(P, (.006, .200, -.050), (.046, .212, -.050), .0095, .0080), cap(P, (.046, .212, -.050), (.072, .176, -.046), .0080, .0100), cap(P, (.072, .176, -.046), (.060, .146, -.044), .0115, .0095))); d = np.minimum(d, rbox(P, (.040, .135, -.042), (.012, .026, .013), .004)); g = curve([(-.030, .01, 0), (-.070, .045, 0), (-.072, .120, 0), (-.040, .175, 0)], 12); T, O, D = along(P, g); d = np.minimum(d, np.sqrt((O * O).sum(1)) - .0075); return np.minimum(d, cap(P, (-.030, .085, 0), (-.058, .072, 0), .0050))
    add('lock', lock, (-.10, -.01, -.075), (.10, .26, .02), 760, hb, lambda t: mix(steel(t), brass(t), ((t['P'][:, 0] < -.034) | ((np.hypot(t['P'][:, 0] - .004, t['P'][:, 1] - .120) < .034) & (t['P'][:, 2] < -.0480))) * 1.), h=.0042, group=1)
if __name__ == '__main__': finish('Wolfe', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
