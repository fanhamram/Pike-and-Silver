"""Kalthoff, a gunsmith of the Solingen family, trying out the gun he has just finished: a greasy leather apron, rolled sleeves, black hands, and spectacles pushed up on a bald head.
python kalthoff.py out.pkl [final]

From the references. The guns are real: the Kalthoffs of Solingen sold repeating muskets to half the courts of Europe, the first with a wheel lock. Powder is kept in the butt and the balls in a
tube under the barrel. A lever that is also the trigger guard is swung sideways, half a circle out and back, and that one stroke puts ball and powder into a sliding steel block at the breech and
winds the lock. So his gun has all of these, and the tube is cut open at the side to show the balls waiting in it. It is shorter and thicker than Jacques's, because he shoots from closer.
Smiths in prints of the time wear a leather apron with a bib over doublet and breeches, sleeves rolled past the elbow, stockings and low shoes. Spectacles were two lenses in leather or brass.
The apron is the biggest thing on him, and everything on it has happened to it: the hand he wiped down it, the print of the other one, burns from the forge, a patch. It is painted in apronp.
On his back he carries the legs of the next turret (kalthoff_turret.py), and a wheel for its clockwork.
His colours are tan against petrol blue, with brass, and a red neckerchief by his face."""
from common import *
from face import Face, inside, ringed
S = dict(hand=1.16, head=1.10, leg=.98, wide=1.08, arm=1.0, sunk=.035, ahead=.045, tris=.62)
RAMPS['tan'] = ['1a0c12', '43211a', '774423', 'a86a33', 'd0954f', 'ecc080', 'fbe8be']; RAMPS['petrol'] = ['060c1e', '0c2036', '133e58', '1d6278', '388c9c', '76bcc0', 'd0f0ea']; RAMPS['slate'] = ['0a0a1a', '191c36', '2b3152', '434d72', '697698', '9fa9c0', 'dce2ee']
RAMPS['madder'] = ['22060f', '4e0e1c', '861a20', 'b62e26', 'dc543a', 'f29068', 'ffdcc0']; RAMPS['shirt'] = ['3c3242', '6c5f66', '9c8f86', 'c6bba8', 'e6dfca', 'f7f2e4', 'ffffff']; RAMPS['ruddy'] = ['4c1824', '943c34', 'ca7050', 'eb9b72', 'fbc098', 'ffdcc0', 'fff2e4']
RAMPS['iron'] = ['15111a', '332b32', '5a4e52', '877c7a', 'b4aaa2', 'dad2c8', 'faf7f0']; RAMPS['grease'] = ['040206', '0a070d', '130e16', '20191f', '3a3134', '6c615e', 'c0b8b2']; RAMPS['glass'] = ['0a2030', '123c54', '1e6480', '3a98b0', '78ccd8', 'c0f0f0', 'ffffff']; RAMPS['walnut'] = ['1a0812', '3c1618', '662a1e', '92482a', 'b86e40', 'dca06c', 'f8d8b0']
from surface import MATERIAL, FEEL
FEEL.update(grease=(.30, 0), glass=(.16, 0)); MATERIAL.update(tan='leather', petrol='wool', slate='wool', madder='linen', shirt='linen', ruddy='skin', iron='hair', grease='grease', glass='glass', walnut='wood')
F = .84   # how deep his body is for its width
PIVOT, WHEEL = A([-.031, .165, 0.]), A([.010, .122, -.049])   # on the gun: what the lever turns about, and the middle of the lock's wheel

def own(J, HC):
    "his own bones: the two halves of the apron and their lower ends, what hangs from his belt, the bundle on his back, and the two parts of the gun that move"
    h = J['hips']; return [('ApronL', 'Hips', h + A([.11, .0, .225])), ('ApronR', 'Hips', h + A([-.11, .0, .225])), ('ApronLT', 'ApronL', A([.13, .50, .24])), ('ApronRT', 'ApronR', A([-.13, .50, .24])), ('Hammer', 'Hips', h + A([-.285, .05, .05])), ('Rag', 'Hips', h + A([.215, .05, .17])), ('Pot', 'Hips', h + A([.300, .03, -.06])),
                                ('Pack', 'Chest', J['chest'] + A([0, .06, -.26])), ('Guard', 'Weapon', PIVOT), ('LockWheel', 'Weapon', WHEEL)]

def build():
    K = kit(S, own); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P: (np.arctan2(P[:, 0], P[:, 2] / F), np.hypot(P[:, 0], P[:, 2] / F))
    body(K); apron(K); belongings(K); head(K); arms(K); legs(K); pack(K); gun(K); return K

# ---------------------------------------------------------------- dirt
def shade(c, by, k):
    "darker or warmer by so much, where k is 1. Only the colour changes, not how the thing shines"
    return c if NOW['skin'] is not None and NOW['skin'].feel else mix(c, c * by, k)
def dull(c, by):
    "the same colour, but it shines less: for a big flat sheet that would otherwise flash white all at once"
    return c + [by, 0, 0] if NOW['skin'] is not None and NOW['skin'].feel else c
def smut(c, k, P, thin=0., thick=0.):
    "grease on whatever is below it: thin, it soaks in and darkens; thick, it is black, wet in some places and dull in others"
    thin, thick = np.clip(thin, 0, 1), np.clip(thick, 0, 1); g = tone(.30 + .55 * (k - .45), 'grease')
    if NOW['skin'] is not None and NOW['skin'].feel: g = g * [0, 0, 1.] + (.30 + .45 * sst(.40, .56, noise(P, 95)))[:, None] * [1., 0, 0]
    return mix(shade(c, [.50, .42, .42], thin), g, thick)
def streaks(u, v, a, b, w, n=4, gap=.021):
    "what fingers leave when they are wiped from a to b: n lines side by side, fading and breaking up toward the end"
    a, b = A(a, float), A(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; s = (u - a[0]) * d[0] + (v - a[1]) * d[1]; x = (u - a[0]) * -d[1] + (v - a[1]) * d[0] + .25 * np.maximum(s, 0) ** 2; o = np.zeros(len(u))
    for i in range(n): c = (i - (n - 1) / 2) * gap; l = L * (.80 + .22 * np.sin(i * 2.3 + 1)); q = np.clip(s / l, 0, 1); o = np.maximum(o, sst(1., .55, np.abs(x - c) / (w * (1 - .45 * q))) * sst(-.012, .002, s) * sst(1.02, .55, s / l))
    return o, x, s
def handprint(u, v, c, size, turn_=0., x=1):
    "how far inside the print of an open hand: palm, four fingers in their joints, and a thumb"
    p = np.stack([(u - c[0]) * x, v - c[1]], 1); r = A([[np.cos(turn_), -np.sin(turn_)], [np.sin(turn_), np.cos(turn_)]]); p = p @ r / size; d = ((np.abs(p[:, 0] / (.42 - .10 * np.clip(-p[:, 1] - .05, 0, 1))) ** 2.8 + np.abs((p[:, 1] + .06) / .46) ** 2.8) ** (1 / 2.8) - 1) * .4; d = np.maximum(d, .030 - np.abs(p[:, 1] - .10 - .35 * (p[:, 0] + .1) ** 2 - .12 * p[:, 0]) - .05 * np.maximum(p[:, 0] - .18, 0)); d = np.maximum(d, .026 - np.abs(np.hypot(p[:, 0] + .42, p[:, 1] + .30) - .36))
    def seg(a, b, w): a, b = A(a), A(b); t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1) - w
    for (ax, ay), (bx, by), w in (((-.30, .44), (-.42, .92), .085), ((-.10, .50), (-.13, 1.10), .092), ((.11, .50), (.15, 1.06), .090), ((.30, .40), (.42, .80), .076), ((-.44, -.02), (-.80, .30), .095)):
        a, b = A([ax, ay]), A([bx, by])
        for s0, s1 in ((0., .24), (.38, .60), (.74, 1.)): d = np.minimum(d, seg(a + (b - a) * s0, a + (b - a) * s1, w))
    return -d * size

# ---------------------------------------------------------------- body
TP = [(.78, .262), (.88, .258), (.96, .240), (1.03, .226), (1.12, .234), (1.22, .246), (1.34, .254), (1.43, .236), (1.50, .178), (1.55, .122), (1.60, .075)]
def body(K):
    J, add, Wt, value, metal, dy, py, sec = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec; brass = metal('gold', k0=-.04)
    def R(th, y): return prof(y, TP) + .052 * np.exp(-((y - 1.115) / .125) ** 2) * np.maximum(np.cos(th), 0) ** 1.4   # a good eater
    def trunk(P):
        th, r = sec(P); y = P[:, 1] - dy; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = (r - R(th, y)) * .80; d = smax(d, y - 1.56, .03); return blend(.07, d, cap(X, py(.10, 1.452, -.012), J['shoulder'] + [-.006, -.012, 0], .090, .108))
    K.R, K.trunk = R, trunk
    wT = Wt(Hips=lambda P: sst(1.10 + dy, .98 + dy, P[:, 1]), Spine=lambda P: sst(.98 + dy, 1.10 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1])); K.wT = wT
    # a sleeveless jerkin of petrol wool, its skirt cut into tabs
    def tabs(th): u = (th + pi) / (2 * pi) * 8; return np.abs((u + .5) % 1 - .5) / 8 * 2 * pi, np.floor(u + .5)
    def jerkin(P):
        th, r = sec(P); y = P[:, 1] - dy; u, i = tabs(th); v = np.clip((1.0 - y) / .2, 0, 1); d = trunk(P) - .010 * (1 + .6 * v) - .004 * np.cos(i * pi) * v; d = d - .0035 * np.exp(-((y - .815) / .010) ** 2); d = smax(d, (.0035 + .055 * np.maximum(.955 - y, 0) - u * r) * (y < .96) - 9. * (y >= .96), .006)
        d = d + .0028 * np.exp(-((np.abs(np.abs(th) - 2.35 + .25 * (y - 1.2)) * r) / .0045) ** 2) * (y > 1.0) + .0028 * np.exp(-((pi - np.abs(th)) * r / .0045) ** 2) * (y > 1.0); w = .005 * np.sin(y * 62 + 3 * np.cos(th * 2)) * np.exp(-((y - 1.06) / .06) ** 2); d = d + w
        d = smax(d, .795 - y, .008); nk = smax(np.hypot(P[:, 0], (P[:, 2] - .030) / 1.05) - .112, 1.50 - y, .01); return smax(d, -nk, .01)
    def jerkinp(t):
        P = t['P']; th, r = sec(P); y = P[:, 1] - dy; u, i = tabs(th); k = value(t); c = tone(k - .01, 'petrol'); ed = np.maximum(sst(.829, .825, y), sst(.0155, .0125, u * r - .055 * np.maximum(.955 - y, 0)) * (y < .955)); c = dark(mix(c, tone(k + .02, 'tan'), ed), ed, .5)
        for s in (2.35 - .25 * (y - 1.2), pi): q = np.abs(np.abs(th) - s) * r; c = shade(c, [.45, .46, .56], .8 * sst(.0042, .002, q) * (y > 1.0)); c = mix(c, tone(k + .22, 'petrol'), .7 * sst(.0024, .0012, np.abs(q - .009)) * (np.sin(y * 620) > -.1) * (y > 1.0))
        return smut(c, k, P, .55 * sst(.56, .80, noise(P, 9) + .15 * (noise(P, 40) - .5)) + .35 * sst(1.0, .8, y))
    add('jerkin', jerkin, (-.40, .77 + dy, -.30), (.40, 1.58 + dy, .32), 2500, wT, jerkinp, h=.0064)
    # the sewn-on rolls where its armholes end
    for s, x in (('L', 1), ('R', -1)):
        U = Limb(J['shoulder'] * [x, 1, 1], J['elbow'] * [x, 1, 1]); K.U = U
        def wing(P, U=U): t, r, th = U(P); q = np.abs((th / (2 * pi) * 9) % 1 - .5) * 2; return smax(np.hypot((r - .119) * .85, t * U.L + .004 - .25 * (r - .119)) - .0215 + .0060 * sst(.72, 1., q), -9 + 0 * r, .001)
        def wingp(t, U=U): th = U(t['P'])[2]; q = np.abs((th / (2 * pi) * 9) % 1 - .5) * 2; k = value(t); e = sst(.86, .92, q); return dark(mix(tone(k + .0, 'petrol'), tone(k + .04, 'tan'), e), e, .5)
        lo, hi = around([U.at(-.05)], .155); add('wing' + s, wing, lo, hi, 560, Wt(**{'Chest': .45, 'UpperArm_' + s: .55}), wingp, h=.0055)
    # shirt at the neck, the neck itself, and a red neckerchief, knotted in front
    NC = py(0, 1.535, .022)
    KN = py(.010, 1.487, .168); TA = [curve([KN, KN + [.026, -.030, .016], KN + [.050, -.072, .022], KN + [.060, -.120, .018]], 12), curve([KN, KN + [-.022, -.034, .016], KN + [-.036, -.080, .020], KN + [-.038, -.136, .014]], 12)]
    def kerchief(P):
        q = P - NC; y = q[:, 1] + .30 * q[:, 2]; a = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2] * .98); f = .0062 * np.sin(y * 150 + 1.6 * np.sin(a * 2 + .5) + .6 * a) + .0030 * np.sin(a * 7 + y * 50); d = (np.hypot(r - .106 - .30 * np.minimum(y, 0), y * .78) - .031 + f) * .82; d = blend(.016, d, ell(P, KN, (.027, .022, .020)))
        for T, O, D in [along(P, c) for c in TA]: d = np.minimum(d, smax(np.abs(O[:, 0] + .4 * O[:, 1] * 0) - prof(T, [(0, .012), (.5, .026), (.86, .034), (1, .030)]), np.hypot(O[:, 1] * .3, O[:, 2] + .0045 * np.sin(O[:, 0] * 170 + 2 * T)) - .0078, .004))
        return d
    def kerp(t): P = t['P']; k = value(t) - .03; c = tone(k, 'madder'); T = np.minimum(*[np.where(np.linalg.norm(O, axis=1) < .05, 1 - T_, 9) for T_, O, D in [along(P, c_) for c_ in TA]]); c = mix(c, tone(k + .16, 'shirt'), .8 * sst(.050, .030, np.abs(T - .13))); return smut(c, k, P, .75 * sst(.52, .72, noise(P, 22)))
    add('kerchief', kerchief, NC - [.16, .20, .16], NC + [.16, .07, .22], 1500, Wt(Chest=1., Neck=lambda P: .9 * sst(1.50 + dy, 1.56 + dy, P[:, 1])), kerp, h=.0046, res=1.1)
    add('neck', lambda P: cap(P, J['neck'] + [0, -.05, -.004], K.H(0, -.055, -.012), .082, .078), *around([J['neck'] + [0, -.05, 0], K.H(0, -.05, 0)], .10), 240, Wt(Neck=1, Head=lambda P: sst(K.HC[1] - .12, K.HC[1] - .05, P[:, 1]), Chest=lambda P: sst(J['neck'][1], J['neck'][1] - .05, P[:, 1])), lambda t: tone(value(t) - .04, 'ruddy'), h=.006)

# ---------------------------------------------------------------- the apron
WAIST, HEM = 1.030, .400
def apron(K):
    J, add, Wt, value, metal, dy, py, sec, trunk = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec, K.trunk; brass = metal('gold', k0=-.02); leather = K.cloth('tan', k0=-.10)
    HOLES = ((-.170, HEM + .012, .030), (-.212, HEM + .004, .020), (.118, HEM + .010, .026))   # burnt out of the hem: how far round, how high, how wide
    def at(P):
        "how far round him from the middle of the front, and how high, both in metres; and where the apron lies"
        th, r = sec(P); y = P[:, 1] - dy; v = np.clip((WAIST - y) / (WAIST - HEM), 0, 1.1); sk = prof(y, [(HEM - .03, .312), (.55, .300), (.72, .292), (.90, .284), (1.0, .268), (1.06, .250)]) + .050 * np.sin(th) ** 2 * sst(.02, .35, v); fo = (.021 * np.cos(th * 5.2 + .5) + .010 * np.sin(th * 9.5 + 1.1)) * v ** .8
        up_ = K.R(th, y) + .020 - .010 * np.exp(-((y - WAIST) / .026) ** 2); R = np.where(y > WAIST, up_, smax(up_ * 1., sk + fo, .03) * sst(.0, .10, v) + up_ * sst(.10, .0, v)); return th * .27, y, r, th, v, R
    def edge(P, a=None, holes=True):
        "how far outside its edge: less than 0 on the apron"
        u, y, r, th, v, R = a or at(P); bib = np.maximum(np.abs(P[:, 0]) - prof(y, [(1.02, .225), (1.10, .196), (1.22, .160), (1.34, .134), (1.43, .126)]), -P[:, 2] * 4); sk = (np.abs(th) - prof(y, [(HEM, 1.22), (.70, 1.42), (1.0, 1.66), (1.06, 1.70)])) * r; s = sst(1.015, 1.065, y)
        top = 1.428 - .10 * np.maximum(.10 - np.abs(P[:, 0]), 0) * 1.; hm = HEM + .010 * np.sin(th * 7 + 1) + .006 * np.sin(th * 17) + .05 * np.maximum(np.abs(th) - .9, 0) ** 2; e = smax(bib * s + sk * (1 - s), np.maximum(y - top, hm - y), .025)
        for a_, b_, c_ in HOLES * holes: e = smax(e, c_ * (1 + .25 * np.sin(5 * np.arctan2(y - b_, u - a_) + a_ * 90)) - np.hypot(u - a_, y - b_), .006)
        return e
    PC, PW, PH = (.0, 1.285), .082, .060   # the pocket on the bib
    def pocket(P, y): return smax(np.abs(P[:, 0] - PC[0]) - PW + .10 * np.maximum(PC[1] - y, 0), np.abs(y - PC[1]) - PH, .022)
    PAT = (.112, .560, .052, .058, .12)   # the patch: where, how wide and high, how crooked
    def patch(u, y): a, b = u - PAT[0], y - PAT[1]; c, s = np.cos(PAT[4]), np.sin(PAT[4]); return smax(np.abs(a * c - b * s) - PAT[2], np.abs(a * s + b * c) - PAT[3], .010)
    def hide(P):
        a = at(P); u, y, r, th, v, R = a; e = edge(P, a, False); pk = pocket(P, y) + 9 * (P[:, 2] < 0); pt = patch(u, y); wr = .0032 * np.sin(u * 60 + 9 * np.sin(y * 9)) * np.exp(-((y - .95) / .06) ** 2); cr = .0030 * np.exp(-((y - 1.155 - .25 * u * u) / .007) ** 2) + .0026 * np.exp(-((y - .705 + .3 * u * u) / .008) ** 2)
        o = .0035 * np.exp(-((e + .010) / .006) ** 2) + .0100 * sst(.002, -.003, pk) + .0025 * np.exp(-((pk + .006) / .004) ** 2) + .0050 * sst(.002, -.002, pt) - cr + wr; q = (r - R) * .76; d = np.maximum(q - o - .0075, -q - .0075 - .024 * sst(.0, -.07, e) * sst(.10, .25, v)); return smax(d, edge(P, a) * .86, .005)
    K.hide = hide
    def apronp(t):
        P = t['P']; a = at(P); u, y, r, th, v, R = a; e = edge(P, a, False); pk = pocket(P, y) + 9 * (P[:, 2] < 0); pt = patch(u, y); k = value(t); N1, N3, N8, N25 = noise(P, 11), noise(P, 30), noise(P, 85), noise(P, 260); rough = .55 * (N8 - .5) + .45 * (N25 - .5); inn = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2] < -.02 * r) * (y < 1.0)
        k = k + .05 + .11 * sst(1.05, .55, y); c = dull(tone(k - .015, 'tan'), .22); c = shade(c, [1.10, 1.06, .98], .5 * np.exp(-((u / .11) ** 2 + ((y - 1.13) / .10) ** 2)))   # rubbed pale over the belly
        c = mix(c, dull(tone(k - .12, 'walnut') * [1., .94, .9], .22), .80 * sst(.0015, -.0015, pt)); st = lambda d, at_, f: sst(.0026, .0014, np.abs(d + at_)) * (f > -.25)
        sew = np.maximum(st(e, .0165, np.sin((u + y) * 560)) * (y > HEM + .03), np.maximum(st(pk, .0095, np.sin((P[:, 0] + y) * 620)), st(pt, .0080, np.sin((u - y) * 520)))); c = shade(c, [.52, .42, .42], .75 * (np.exp(-((e + .0235) / .0035) ** 2) + np.exp(-((pk - .0025) / .0035) ** 2) + np.exp(-((pt - .0025) / .003) ** 2)).clip(0, 1)); c = mix(c, tone(k + .26, 'tan'), .9 * sew)
        # ---- what has happened to it. thin: soaked in and brown; thick: lying on top, black and shining
        low = sst(1.0, .42, y); blot = lambda a_, b_, w, h_, soft=.35: sst(1. + soft * .5, 1. - soft * .5, np.hypot((u - a_) / w, (y - b_) / h_) + 1.1 * rough + .9 * (N3 - .5)); thin = .80 * sst(.52, .68, N1 * .55 + N3 * .45 + .10 * low) + .10 * low; thick = np.zeros(len(u))
        for a_, b_, w, h_ in ((.010, 1.090, .125, .085), (-.150, .800, .085, .190), (.100, .770, .105, .150), (-.030, .930, .110, .070), (-.100, .520, .110, .080), (.190, .560, .080, .120)): thin = np.maximum(thin, .85 * blot(a_, b_, w, h_, .7))
        for a_, b_, w, h_ in ((.030, 1.100, .078, .040), (-.045, .955, .048, .030), (.055, .455, .060, .030), (-.215, .610, .030, .050), (.215, .720, .028, .046), (-.088, 1.190, .020, .014), (.098, 1.330, .013, .018)): thick = np.maximum(thick, .97 * blot(a_, b_, w, h_, .22))   # where he rests the barrel, and where the brush has dripped
        def wipe(a_, b_, w, n, gap, thick, thin):   # a hand drawn down it
            o, x, s = streaks(u, y, a_, b_, w, n, gap); L = np.hypot(a_[0] - b_[0], a_[1] - b_[1]); q = np.clip(s / L, 0, 1); brk = sst(.44, .58, noise(np.stack([x * 300, s * 20, 0 * x], 1), 1.) * .8 + .2 * N25 + .40 * (1 - q) - .05); hw = n * gap / 2; palm = sst(1.12, .92, np.hypot(x / (hw * 1.02), (s + .012) / (hw * .72)) + .7 * rough); return np.maximum(thick, .97 * np.maximum(o * brk, palm)), np.maximum(thin, .95 * sst(hw * 1.3, hw * .8, np.abs(x) + .05 * rough) * sst(-.03, .01, s) * sst(1.15, .5, q))
        thick, thin = wipe((-.095, .925), (-.205, .640), .0150, 4, .0255, thick, thin); thick, thin = wipe((.165, .650), (.235, .470), .0125, 4, .0215, thick, thin); thick, thin = wipe((.050, 1.215), (.135, 1.130), .0095, 3, .0180, thick, thin); thick, thin = wipe((-.010, .690), (-.045, .520), .0110, 3, .0200, thick, thin)
        h = handprint(u, y, (.085, .815), .112, -.30) + .004 * rough; thin = np.maximum(thin, .6 * sst(-.014, .004, h)); thick = np.maximum(thick * sst(.004, -.014, h), .96 * sst(-.0012, .0016, h) * sst(.20, .34, N8 * .6 + N25 * .4))   # and the whole print of one
        for a_, b_, l in ((-.056, 1.222, .060), (-.034, 1.222, .100), (.014, 1.222, .045), (-.060, .935, .13), (-.032, .930, .07), (.070, .440, .03), (.222, .690, .09)): dr = np.hypot(u - a_ - .003 * np.sin(y * 70 + a_ * 99), np.maximum(np.maximum(y - b_, b_ - l - y), 0)); ew = .0044 + .0036 * np.exp(-((y - b_ + l) / .010) ** 2); thick = np.maximum(thick, .97 * sst(ew * 1.05, ew * .75, dr))   # drips
        thick = np.maximum(thick, .95 * sst(.800, .822, noise(P + 2, 75)) * sst(.40, .55, noise(P + 8, 9))); c = smut(c, k, P, thin, thick)   # and spatter
        burn = np.zeros(len(u))
        for a_, b_, c_ in HOLES + ((-.060, .590, .008), (.190, .850, .006), (-.150, 1.000, .005), (.018, .560, .010), (.040, .640, .007), (-.205, .470, .013), (-.182, .448, .008)): burn = np.maximum(burn, sst(c_ * 2.1 + .006, c_ * .9, np.hypot(u - a_, y - b_) + .012 * rough))
        burn = np.maximum(burn, .85 * sst(.030, .004, -e + .022 * (N3 - .5) + .010 * rough) * (y < HEM + .12)); c = shade(c, [.62, .36, .26], np.clip(burn * 1.6, 0, 1)); c = mix(c, tone(k * .5, 'grease') * [1.2, 1, 1], sst(.45, .9, burn)); return np.where(inn[:, None], tone(.5 * k - .05, 'tan') * .8, c)
    half = lambda P: sst(-.070, .070, P[:, 0]); sk = lambda P: sst(.015, .15, at(P)[4]); tip = lambda P: sst(.64, 1.0, at(P)[4])
    wA = Wt(Hips=lambda P: sst(1.10 + dy, .98 + dy, P[:, 1]) * (1 - sk(P)), Spine=lambda P: sst(.98 + dy, 1.10 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]), Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]), ApronL=lambda P: half(P) * sk(P) * (1 - tip(P)), ApronR=lambda P: (1 - half(P)) * sk(P) * (1 - tip(P)), ApronLT=lambda P: half(P) * tip(P), ApronRT=lambda P: (1 - half(P)) * tip(P))
    add('apron', hide, (-.36, HEM + dy - .03, -.14), (.36, 1.45 + dy, .36), 3600, wA, apronp, h=.0060, res=1.35, stuff=dict(walnut='leather'))
    # ------------------------------------------------------------ what it hangs by: two straps that cross on his back
    def outer(P): return np.minimum(trunk(P) - .012, hide(P))
    def onto(x, y, out=0., back=False, f=outer):
        z = np.linspace(.42, 0, 340) * (-1 if back else 1); d = f(np.stack([0 * z + x, 0 * z + y, z], 1)); i = int(np.argmax(d < out)); return A([x, y, z[i] if d[i] < out else 0.])
    K.onto = onto; K.outer = outer
    def over(x, z, out=0.): y = np.linspace(1.70, 1.30, 320) + dy; d = trunk(np.stack([0 * y + x, y, 0 * y + z], 1)) - .012; return A([x, y[int(np.argmax(d < out))], z])
    O_ = .0065
    def strap_(x): return curve([onto(.104 * x, 1.395 + dy, O_), onto(.118 * x, 1.440 + dy, O_), over(.134 * x, .075, O_), over(.142 * x, .0, O_), over(.136 * x, -.075, O_)] + [onto(a * x, y + dy, O_, True) for a, y in ((.118, 1.42), (.075, 1.335), (.020, 1.235), (-.045, 1.135), (-.105, 1.050))], 64)
    ST = [strap_(1), strap_(-1)]
    def sl(P, c): T, O, D = along(P, c); q = P - py(0, 1.25, 0); n = nrm(q * A([1, 0, 1.3]) + np.outer(sst(1.40 + dy, 1.52 + dy, P[:, 1]), [0, .34, 0])); s = np.einsum('ij,ij->i', O, nrm(np.cross(D, n))); return T, s, np.sqrt(np.maximum((O * O).sum(1) - s * s, 0))
    for c, s in zip(ST, 'LR'):
        def strap(P, c=c, l=(.0015 if s == 'L' else 0.)): T, a, n = sl(P, c); return smax(np.abs(a) - .0190, n - .0070 - l * 2 - .0020 * np.exp(-((np.abs(a) - .0150) / .004) ** 2), .004)
        def strapp(t, c=c): T, a, n = sl(t['P'], c); k = value(t) - .06; c_ = tone(k, 'tan'); c_ = mix(c_, tone(k + .24, 'tan'), .7 * sst(.0026, .0014, np.abs(np.abs(a) - .0120)) * (np.sin(T * 1000) > -.1)); c_ = smut(c_, k, t['P'], .6 * sst(.55, .75, noise(t['P'], 19))); rv = np.hypot(a, (T - .022) * 1.02) ; return mix(c_, brass(t), sst(.0135, .0115, rv))
        lo, hi = around(c, .045); add('strap' + s, strap, lo, hi, 620, K.wT, strapp, h=.0052)
    # ------------------------------------------------------------ the belt, pulled tight over it
    def bl(P): th, r = sec(P); return th, r, P[:, 1] - WAIST - dy - .008 * np.cos(th - .5) + .012 * np.cos(th)
    def Rb(th, y): return K.R(th, WAIST + 0 * th) + .0265 - .004 * (np.cos(th) < -.1)
    def belt(P): th, r, y = bl(P); return smax(np.abs((r - Rb(th, y)) * .82) - .0085 - .0022 * np.exp(-((np.abs(y) - .0200) / .004) ** 2), np.abs(y) - .0255, .004)
    def beltp(t): th, r, y = bl(t['P']); k = value(t) - .16; c = tone(k, 'tan') * [.92, .84, .84]; c = mix(c, tone(k + .24, 'tan'), .7 * sst(.0026, .0014, np.abs(np.abs(y) - .0150)) * (np.sin(th * 130) > 0)); return smut(c, k, t['P'], .5 * sst(.5, .75, noise(t['P'], 21)))
    wB = Wt(Hips=.65, Spine=.35); add('belt', belt, (-.31, WAIST + dy - .06, -.27), (.31, WAIST + dy + .06, .32), 560, wB, beltp, h=.0054)
    b0 = onto(-.070, WAIST + dy - .012, .018); bn = nrm(A([-.30, 0, 1.])); RB = np.stack([np.cross(A([0, 1., 0]), bn), A([0, 1., 0]), bn], 1)
    def buckle(P): q = (P - b0) @ RB; x, y, z = q.T; f = smax(smax(np.abs(x) - .036, np.abs(y) - .034, .012), -smax(np.abs(x) - .0235, np.abs(y) - .0215, .008), .004); f = smax(f, np.abs(z) - .0068, .004); return np.minimum(f, cap(q, (-.030, 0, .004), (.032, .001, .008), .0052, .0042))
    add('buckle', buckle, b0 - .055, b0 + .055, 260, wB, brass, h=.0040)

# ---------------------------------------------------------------- tools in the pocket and on the belt
def belongings(K):
    J, add, Wt, value, metal, dy, py, onto = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.onto; brass, steel = metal('gold', k0=.0), metal('steel', k0=-.06)
    p0 = onto(0, 1.345 + dy, 0.); n = nrm(A([0, -.10, 1.])); up = nrm(A([0, 1., .10])); q_ = lambda P: np.stack([P[:, 0], (P - p0) @ up, (P - p0) @ n], 1)   # across, up out of the pocket, away from him
    def tools(P):   # brass dividers, a turnscrew, a file, and a folded drawing
        q = q_(P); x, y, z = q.T; d = np.minimum(cap(q, (.030, -.03, .012), (.041, .042, .014), .0060, .0070), cap(q, (.056, -.03, .012), (.045, .042, .014), .0060, .0070)); d = np.minimum(d, smax(np.hypot(x - .043, y - .050) - .0150, np.abs(z - .014) - .0085, .004)); d = np.minimum(d, cap(q, (.043, .062, .014), (.043, .080, .014), .0052))
        h = cap(q, (-.008, -.03, .013), (-.008, .014, .013), .0048); h = np.minimum(h, (np.hypot(x + .008, z - .013) - prof(y, [(.010, .006), (.018, .0125), (.040, .0105), (.060, .0150), (.072, .0120), (.078, .002)])) * .8); h = smax(h, y - .080, .004); d = np.minimum(d, h)
        pa = np.min([smax(smax(np.abs(x + .047 - .3 * (y - .02) * s - .004 * s) - .0165, np.abs(z - .006 - .007 * i) - .0024, .002), y - .040 + .012 * i + .25 * s * (x + .047), .002) for i, s in ((0, 1), (1, -1))], 0); return np.minimum(smax(np.minimum(d, pa), -.012 - y, .001), mouth(q))
    def mouth(q): x, y, z = q.T; return smax(smax(np.abs(x) - .072, np.abs(y + .020) - .021, .006), np.maximum((z - .0255 - .60 * y) * .86, -.012 - z), .005)   # the pocket gapes open where they stand in it
    def toolsp(t):
        q = q_(t['P']); x, y, z = q.T; k = value(t) + .04; c = brass(t); c = mix(c, steel(t), sst(.020, .016, x) * 1.); w = (np.abs(x + .008) < .018) * (y > .011); c = mix(c, tone(k, 'walnut'), w * 1.); c = mix(c, brass(t), (np.abs(x + .008) < .018) * (np.abs(y - .0165) < .004) * 1.); pa = (x < -.027) * 1.; c = mix(c, tone(k + .06, 'shirt'), pa); le = mouth(q) < .0012; le = le * (z > -.02) * 1.; c = mix(c, mix(tone(k + .02, 'tan'), tone(k + .26, 'tan'), .8 * sst(.0022, .0012, np.abs(y + .0085)) * (np.sin(x * 620) > -.2)), le)
        ln = np.minimum(np.abs(((y * 110) % 1) - .5) / 110, np.abs(np.hypot(x + .050, y - .012) - .010)); return mix(c, tone(k - .25, 'petrol'), .7 * pa * (1 - le) * sst(.0016, .0008, ln) * (z > .010))
    add('tools', tools, p0 + [-.075, -.05, -.03], p0 + [.075, .10, .05], 900, Wt(Chest=1), toolsp, h=.0034, res=1.35)
    # a hammer through a loop at his right hip
    h0 = py(-.300, 1.045, .060); H_ = Limb(h0, h0 + A([-.040, -.300, .030]), (.35, 0, 1.))
    def hammer(P):
        t, r, a = H_(P); q = P - h0; y = q @ H_.y; x, z = q @ H_.x, q @ H_.z; sh = np.hypot(x / 1.25, z) - prof(y, [(-.02, .0125), (.06, .0110), (.20, .0140), (.29, .0165), (.31, .0130)]); sh = smax(sh, np.maximum(-.030 - y, y - .310), .004)
        hd = smax(np.maximum(np.abs(x) - .0195, np.abs(y + .004) - .0195), np.abs(z) - .030, .006); hd = np.minimum(hd, smax(np.hypot(x, y + .004) - prof(z, [(.026, .017), (.034, .0175), (.042, .0235), (.060, .0235)]), np.maximum(.024 - z, z - .061), .004)); wg = prof(-z, [(.02, .019), (.075, .004)]); hd = np.minimum(hd, smax(np.maximum(np.abs(x) - .0195, np.abs(y + .004) - wg), np.maximum(-z - .078, z + .020), .003)); lp = smax(np.abs(np.hypot(x, z) - .0235) - .0045, np.abs(y - .050) - .016, .003); return np.min([sh, hd, lp, cap(P, (-.286, 1.022, .086), (-.243, 1.030, .078), .0100)], 0)   # the loop is sewn to the belt
    def hammerp(t): y = (t['P'] - h0) @ H_.y; k = value(t) + .03; c = tone(k, 'wood'); c = smut(c, k, t['P'], .7 * sst(.17, .27, y + .05 * (noise(t['P'], 40) - .5)), .7 * sst(.62, .74, noise(t['P'], 50)) * (y > .16)); c = mix(c, tone(k - .12, 'tan'), (np.abs(y - .050) < .0175) * (np.hypot((t['P'] - h0) @ H_.x, (t['P'] - h0) @ H_.z) > .0185)); return mix(c, steel(t), sst(.0185, .0165, y) * 1.)
    lo, hi = around([H_.at(-.1), H_.at(1.05)], .09); add('hammer', hammer, lo, hi, 760, Wt(Hammer=1), hammerp, h=.0044, res=1.05)
    # a rag tucked behind the belt on the left, wiped black
    r0 = onto(.226, 1.045 + dy, .014); rn = nrm(A([r0[0], 0, r0[2] / F])); rx = np.cross(A([0, 1., 0]), rn)
    def rq(P): q = P - r0; return q @ rx, -q[:, 1], q @ rn
    def rag(P): x, y, z = rq(P); w = prof(y, [(-.035, .030), (.0, .028), (.05, .046), (.12, .060), (.25, .066)]); f = .015 * np.sin(x * 78 + 1 + 5 * y) * sst(-.02, .12, y); lo_ = .215 + .30 * x; return smax(np.abs(z - .004 - f - .035 * y) * .62 - .0062, np.maximum(np.maximum(np.abs(x + .010 * np.sin(y * 20)) - w, y - lo_), -.040 - y), .005)
    def ragp(t): x, y, z = rq(t['P']); P = t['P']; k = value(t) + .02; c = tone(k, 'shirt'); c = mix(c, tone(k, 'madder'), .8 * sst(.0045, .0030, np.abs(y - .195 - .35 * x)) + .8 * sst(.0030, .0018, np.abs(y - .182 - .35 * x))); return smut(c, k, P, .75 * sst(.42, .62, noise(P, 18)), np.maximum(.95 * sst(.50, .58, noise(P + 7, 26) * .7 + .3 * noise(P, 80)), .9 * sst(.004, -.004, np.abs(((x + .25 * y) / .017) % 1 - .5) * .017 - .0062 + .010 * np.abs(y - .105) / .05 + .006 * (noise(P, 60) - .5))) * sst(.0, .04, y))   # black where he wiped four fingers on it
    lo, hi = around([r0 + [0, .03, 0], r0 - [0, .22, 0]], .10); add('rag', rag, lo, hi, 620, Wt(Rag=lambda P: sst(.0, .05, rq(P)[1]), Hips=lambda P: sst(.05, .0, rq(P)[1])), ragp, h=.0050)
    # where the grease comes from: a brass pot of it with the brush still in, run over at the lip
    g0 = py(.322, .955, -.060)
    def pq(P): q = P - g0; return np.hypot(q[:, 0], q[:, 2]), q[:, 1], np.arctan2(q[:, 0], q[:, 2]), q
    def pot(P):
        r, y, a, q = pq(P); d = smax(r - prof(y, [(-.062, .036), (-.045, .050), (-.010, .056), (.022, .047), (.034, .043), (.042, .049)]), np.maximum(-.064 - y, y - .043), .006); d = smax(d, -np.maximum(r - .037, .026 - y), .003); d = np.minimum(d, ell(P, g0 + [0, .020, 0], (.040, .016, .040))); d = np.minimum(d, ring(P, g0 + [-.012, .060, 0], (.3, 0, 1.), .046, .0048))
        d = np.minimum(d, cap(q, (.006, .02, .004), (.030, .105, .020), .0085, .0070)); return np.min([d, ell(q, (.032, .112, .0215), (.010, .012, .010)), cap(P, (.278, 1.003, -.050), (.243, 1.012, -.045), .0080)], 0)   # and a hook over the belt
    def potp(t): r, y, a, q = pq(t['P']); P = t['P']; k = value(t); c = brass(t); c = shade(c, [.5, .36, .36], np.exp(-((y - .030) / .004) ** 2)); run = .038 - (.055 * np.maximum(np.sin(a * 3 + 1), 0) ** 2 + .020 * np.maximum(np.sin(a * 7), 0)); g = np.maximum(sst(-.002, .003, y - run) * (y < .050) * (r > .034), (r < .042) * (y > .012) * (y < .046)) * 1.; br = (np.linalg.norm(q - A([.018, .068, .012]), axis=1) < .052) * (y > .046) * (r < .05); c = mix(c, tone(k + .04, 'wood'), br * 1.); return smut(c, k, P, 0, g * ~br)
    lo, hi = g0 - .075, g0 + [.075, .14, .075]; add('pot', pot, lo, hi, 760, Wt(Pot=1), potp, h=.0046)

# ---------------------------------------------------------------- head
def head(K):
    J, HC, H, hk, add, Wt, value, metal = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal; brass = metal('gold', k0=-.10)
    # a broad, ruddy, curious face: a big round nose, full cheeks, eyes wide open. In centimetres, as in face.py
    MOVE = {10: (0, 8.7, 4.5), 152: (0, -9.2, 5.2), 377: (1.7, -9.0, 4.9), 400: (3.3, -8.2, 3.8), 1: (0, -1.95, 8.75), 2: (0, -2.95, 6.3), 358: (2.10, -1.75, 4.9), 327: (1.60, -2.55, 5.7), 168: (0, 3.3, 5.6), 6: (0, 1.4, 7.1), 0: (0, -4.35, 6.1), 17: (0, -6.0, 5.9), 291: (2.8, -4.75, 4.3), 13: (0, -4.85, 5.7), 14: (0, -5.05, 5.7),
            397: (6.0, -6.0, .2), 288: (6.8, -3.9, -1.6), 365: (5.0, -7.4, 1.6), 454: (7.5, .7, -2.2), 356: (7.5, 2.6, -2.0), 345: (6.6, .30, 2.6), 362: (1.85, 2.15, 3.8), 263: (5.25, 2.40, 2.7), 386: (3.5, 3.20, 4.4), 374: (3.5, 1.70, 4.0), 285: (1.3, 3.8, 6.0), 334: (4.2, 5.2, 5.0), 300: (6.4, 4.4, 2.9), 425: (3.9, -3.0, 3.6)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 4.0, -3.6), (7.9, 9.3, 9.3)), ell(X, (0, -3.6, -.6), (5.6, 5.0, 4.8)))
    FC = Face(H(0, .004, .052), .0116 * hk, MOVE, crown); cm, sm = FC.cm, .0116 * hk; at_ = lambda x, y, out=0.: A([x, y, FC.surface(x, y) + out]); K.FC = FC
    LID = ringed(A([(1.80, 2.06), (2.30, 2.70), (3.05, 3.14), (3.85, 3.18), (4.62, 2.86), (5.15, 2.36), (4.62, 1.96), (3.88, 1.68), (3.05, 1.63), (2.28, 1.80)]), 90); BALL, RB = A([3.46, 2.42, 2.30]), 1.86
    low = lambda x: prof(x, [(0, -5.85), (.8, -5.80), (1.7, -5.50), (2.7, -4.95)]); part = lambda x: prof(x, [(0, -5.00), (.8, -4.96), (1.7, -4.98), (2.7, -4.80)])
    FOLD = curve([(2.1, -1.5, 0), (3.1, -2.7, 0), (3.9, -4.0, 0), (4.1, -5.4, 0)], 24)
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1))
    def skull(q):
        X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 8.5) & (X[:, 1] > -9.5); e = X[near]; f = d[near]
        f = blend(.5, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .22))); ins = inside(e[:, :2], LID); f = f + .09 * np.exp(-((ins + .55) / .12) ** 2) * (e[:, 1] > 2.5) * (e[:, 2] > 1.5) + .11 * np.exp(-((ins + .85) / .20) ** 2) * (e[:, 1] < 2.1) * (e[:, 2] > 1.5) - .10 * np.exp(-((ins + .50) / .18) ** 2) * (e[:, 1] < 2.1) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f)   # bags under them
        f = blend(.35, f, cap(e, (0, -5.45, 5.60), (1.8, -5.25, 4.85), .55, .24)); f = f + .14 * np.exp(-((e[:, 1] - part(e[:, 0])) / .13) ** 2) * sst(2.8, 2.2, e[:, 0]) * (e[:, 2] > 2.5); T, g = two(e, FOLD); f = f + .26 * np.exp(-(g / .32) ** 2) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)) - .16 * np.exp(-((g - .9) / .55) ** 2) * (e[:, 0] > 2.8)
        for i, yy in enumerate((5.95, 6.75, 7.5)): f = f + .09 * np.exp(-((e[:, 1] - yy - .25 * np.cos(e[:, 0] * 1.1) + .02 * e[:, 0] ** 2) / .15) ** 2) * sst(4.8, 3.2, e[:, 0])   # brows always up
        f = blend(.45, f, ell(e, (0, -1.85, 7.35), (1.28, 1.12, 1.30)), ell(e, (1.40, -1.80, 5.6), (.78, .68, .85))); f = smax(f, -ell(e, (.74, -2.62, 6.1), (.40, .28, .66)), .12); d[near] = f; return d
    def facep(t):
        P = t['P']; q = cm(P); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.3, 2., z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); k = .46 + .88 * (k - .46) + .06 - .17 * sst(.25, .95, t['N'][:, 1]) * sst(3., 8., y); c = tone(k, 'ruddy'); m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2)
        c = m(c, [1.05, .66, .58], fr * (.62 * spot(4.9, -.4, 2.0, 1.5) + .78 * spot(0, -1.8, 1.7, 1.3)) + .5 * (x > 7.2) * (y < 3)); c = m(c, [1.07, 1.06, 1.02], .5 * fr * spot(0, 7.0, 4., 2.0)); c = m(c, [1.08, 1.07, 1.05], .5 * sst(9.5, 12.5, y))   # the light on his bald head
        c = m(c, [.66, .46, .52], fr * (.55 * spot(3.45, 3.5, 2.2, .70) + .42 * spot(1.5, 2.6, .75, 1.3))); c = m(c, [.70, .50, .56], .6 * fr * np.exp(-(((x - 3.5) / 1.7) ** 2 + ((y - .78 + .06 * (x - 3.4) ** 2) / .28) ** 2)))
        c = m(c, [.62, .40, .40], fr * (.55 * spot(0, -3.15, 1.3, .36) + .6 * drawn(np.hypot((x - 1.45) / .72, (y + 1.78) / .78) - 1, .18) * sst(1.5, 1.8, x))); c = m(c, [.26, .13, .18], .85 * fr * np.exp(-(((x - .76) / .40) ** 2 + ((y + 2.62) / .20) ** 2)) * (z > 4.6)); T, g = two(np.stack([x, y], 1), FOLD); c = m(c, [.60, .38, .38], .62 * fr * drawn(g, .18) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)))
        for yy in (5.95, 6.75, 7.5): c = m(c, [.66, .46, .46], .5 * fr * drawn(y - yy - .25 * np.cos(x * 1.1) + .02 * x ** 2, .13) * sst(5.0, 3.4, x))
        for a in (-.35, .02, .36): u, v = x - 5.5, y - 2.3; c = m(c, [.64, .46, .46], .5 * fr * drawn(v - a * u - .5 * a, .08) * sst(.1, .4, u) * sst(1.9, 1.1, u))
        c = m(c, [1.14, 1.16, 1.16], fr * (.55 * np.exp(-((sx - .12) / .30) ** 2) * sst(-1.3, -.6, y) * sst(3.0, 2.0, y) + .9 * np.exp(-(((sx - .28) / .48) ** 2 + ((y + 1.25) / .36) ** 2)) + .4 * spot(4.8, .6, 1.1, .45)))
        mo = (z > 2.5) * sst(2.8, 2.5, x); c = mix(c, tone(k, 'ruddy') * [.90, .56, .54], .75 * mo * sst(-.07, .07, y - low(x)) * sst(-.03, .03, part(x) - y)); c = mix(c, A([.16, .05, .07]), .9 * mo * drawn(y - part(x), .10))
        i = inside(np.stack([x, y], 1), LID); eye = z > 1.2; top_ = sst(2.1, 2.4, y - .06 * (x - 3.4)); c = m(c, [.50, .30, .34], .75 * eye * drawn(i + .52, .10) * top_); c = mix(c, A([.16, .07, .08]), eye * top_ * sst(-.19, -.11, i)); c = m(c, [.56, .34, .36], .75 * eye * (1 - top_) * sst(-.16, -.05, i))
        # soot and grease: a thumb across the brow, a dab on the cheek and the nose, and powder burnt in round the right eye
        N = .5 * noise(P, 170) + .5 * noise(P, 480); u, v = sx + 3.4, y - 6.9 - .20 * (sx + 3.4); gr = sst(.95, .55, np.abs(v) / .62 + 1.5 * (N - .5)) * sst(-2.0, -1.5, u) * sst(3.4, .6, u + 1.4 * (noise(P * [1, 5, 1], 60) - .5)); gr = np.maximum(gr, .9 * sst(1.15, .7, np.hypot((sx - 4.9) / 1.05, (y + 1.5 + .5 * (sx - 4.9)) / .62) + 1.7 * (N - .5))); gr = np.maximum(gr, .75 * sst(1.1, .6, np.hypot((sx + .75) / .55, (y + 1.3) / .45) + 1.5 * (N - .5)))
        gr = np.maximum(gr, .85 * sst(1.1, .7, np.hypot((sx - 1.2) / 2.3, (y - 11.6) / .8) + 1.9 * (N - .5)) * (z > -2)); pw = np.exp(-(((sx + 4.6) / 2.5) ** 2 + ((y - 1.2) / 2.2) ** 2)) * sst(.60, .78, noise(P, 420) * .7 + .3 * noise(P, 200)); return smut(c, k, P, np.maximum(.8 * gr * fr, .8 * pw * fr), .62 * gr)
    wH = Wt(Head=1); CUT = -2.6
    add('head', lambda P: (lambda q: smax(skull(q), CUT - q[:, 2], .06))(cm(P)) * sm, H(-.125, -.165, -.02), H(.125, .165, .175), 3000, wH, facep, h=.0027, res=2.8, squash=(1, 1, .45), soft=.0055)
    def back(P):   # the rest of his head, and the ears
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = smax(FC.raw(q) + .012, q[:, 2] - CUT - .9, .06); c = A([8.35, .9, -3.2]); e = smax(ell(X, c, (.95, 3.1, 2.1)), -ell(X, c + [.75, .15, .55], (.75, 2.2, 1.35)), .35); e = blend(.3, e, ell(X, c + [-.15, -2.6, .55], (.75, .95, .85))); return blend(.5, d, e) * sm
    add('back', back, H(-.145, -.13, -.17), H(.145, .165, .045), 1000, wH, facep, h=.0042, res=1.5, soft=.0055)
    for s, x in (('L', 1), ('R', -1)):
        ec = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.42, 2.42; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), LID); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.96, .91, .85]), (len(X), 1)); c = shade(c, [.93, .66, .60], .6 * sst(1.05, 1.7, np.abs(X - ix))); ir = mix(np.tile(hexc('b8701c'), (len(X), 1)), hexc('ffd873'), sst(.25, -.6, Y - iy) * .9) * (1 + .16 * np.sin(a * 17) * sst(.35, .6, r))[:, None]
            c = mix(c, hexc('2c160c'), sst(.84, .78, r)); c = mix(c, ir, sst(.74, .64, r)); c = glow(c, .8 * sst(.74, .64, r) * sst(.30, .40, r)); c = mix(c, A([.03, .02, .04]), sst(.35, .29, r)); c = c * (1 - .50 * sst(.55, .0, i) * sst(2.1, 2.7, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.20, .14, np.hypot(X - ix - .30 * x, Y - iy - .30)))
        add('eye' + s, lambda P, ec=ec: ell(P, ec, A([1, 1, 1.]) * RB * sm), ec - RB * sm * 1.1, ec + RB * sm * 1.1, 200, wH, eyep, h=.0022, res=2.4, stuff={'*': 'none'})
    # ------------------------------------------------------------ hair: thick brows, a moustache waxed out past his cheeks, a short spade of a beard singed at one edge, and what is left round his head standing on end
    lk = lambda X, c, r, g=0., n=5: (lambda T, O, D: np.sqrt((O * O).sum(1)) - prof(T, r) * (1 + g * np.sin(np.arctan2(O[:, 1], O[:, 2]) * n + T * 5)))(*along(X, c))
    BR = [curve([at_(1.25, 4.55 + l, .10), at_(2.6, 5.35 + l, .22), at_(4.3, 5.75 + l, .22), at_(5.9, 5.05 + l, .25), at_(6.7, 4.1 + l, .2) + [.25, 0, 0]], 14) for l in (.35, -.05)]   # the left one higher
    def brows(P): q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = np.where(q[:, 0] > 0, *[lk(X, c, [(0, .36), (.25, .66), (.6, .62), (.85, .42), (1, .08)]) for c in BR]); return (d + .13 * np.sin((X[:, 0] * 1.5 - X[:, 1] * 1.9) * 4.6)) * sm
    def hairp(k0=0., tip=None, f=9., th=0.):
        def g(t): P = t['P']; q = cm(P); k = value(t) + k0; st = np.sin((q[:, 0] * np.sign(q[:, 0]) * 1.2 - q[:, 1] * 1.5 + q[:, 2]) * f * .35 + 4 * noise(P, 40)) * .5 + noise(P * [1, .35, 1], 260) - .5; c = tone(k + .12 * st, 'iron'); return c if tip is None else tip(t, q, k, c, st)
        return g
    add('brows', brows, FC.m((-7.8, 3.3, 1.0)), FC.m((7.8, 7.4, 8.0)), 520, wH, hairp(-.16, f=14.), h=.0026, res=1.6)
    TA = [curve([at_(.25, -3.55, .15), at_(1.5, -3.95, .45), at_(3.1, -4.75, .55), A([5.2, -5.3, 4.6]), A([7.3, -4.7, 3.7]), A([8.7, -3.2, 3.1]), A(e)], 26) for e in ((8.9, -1.6, 2.9), (9.7, -2.4, 2.9))]
    TR = [[(0, .72), (.18, 1.02), (.42, .98), (.65, .70), (.85, .40), (1, .07)], [(0, .72), (.18, 1.02), (.42, .98), (.65, .74), (.85, .46), (1, .22)]]
    def tash(P): q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return np.where(q[:, 0] > 0, *[lk(X, c, r, .07, 7) for c, r in zip(TA, TR)]) * sm * .9
    add('tash', tash, FC.m((-10.6, -7.0, 1.5)), FC.m((10.6, -.9, 8.6)), 760, wH, hairp(-.02, lambda t, q, k, c, st: mix(c, tone(k - .22 + .1 * st, 'madder') * [.8, .7, .7], sst(-7.6, -9.3, q[:, 0])), f=5.), h=.0031, res=1.6)   # its right end got too near a fuse
    upper = lambda x: prof(x, [(0, -6.55), (1.3, -6.45), (2.5, -6.7), (3.5, -5.6), (4.8, -4.4), (6.1, -2.4), (7.3, .6), (8.2, 2.4)])
    def beard(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); x, y, z = X.T; m = upper(x) - y + .25 * np.sin(x * 7); gr = np.sin(q[:, 0] * 4.2 + 1.3 * np.sin(y * 1.1) + 1.2 * z) * .6 + np.sin(q[:, 0] * 9.5 - y * 1.0 + z * 2) * .4; d = FC.raw(q) + .5 - (1.75 + .5 * sst(3, 0, x)) * sst(-.1, 1.5, m) * sst(-3.6, -2.0, z) * (1 - .0 * x); sp = ell(X, (0, -9.6, 4.7), (4.3, 3.6, 3.1)); tip = blend(.6, cap(X, (.75, -10.5, 5.2), (1.5, -14.2, 5.6), 1.75, .30), cap(X, (2.6, -9.7, 4.2), (3.5, -12.4, 4.2), 1.5, .28), cap(X, (4.5, -7.9, 2.4), (5.6, -10.3, 2.0), 1.3, .25)); d = blend(1.1, d, sp, tip) - .17 * gr; return smax(d, upper(x) * 0 - m * .8 - .15, .3) * sm
    add('beard', beard, FC.m((-9.2, -15.2, -4.4)), FC.m((9.2, 3.2, 8.6)), 1500, wH, hairp(-.04, lambda t, q, k, c, st: (lambda w: mix(mix(c, tone(k + .16 + .1 * st, 'iron'), .7 * sst(-8.6, -11.5, q[:, 1]) * sst(3.2, .6, np.abs(q[:, 0]))), tone(k - .30 + .1 * st, 'walnut'), w))(sst(.2, .9, sst(-10.2, -12.6, q[:, 1] + .0) * sst(-1.6, -3.4, q[:, 0])))), h=.0040, res=1.35)
    LO = []   # the tufts: where each grows, as an angle from the front and a height, and where it goes
    for a, y0, out, up, dn, r in ((1.62, 4.6, 2.9, 2.6, -1.2, 1.35), (1.80, 2.2, 3.4, .9, -1.6, 1.45), (2.02, 5.6, 3.6, 2.9, -.4, 1.55), (2.20, 1.6, 3.7, .0, -.8, 1.60), (2.42, 4.6, 4.2, 2.2, .0, 1.65), (2.62, .4, 3.4, -1.2, .0, 1.60), (2.80, 3.4, 4.3, 1.5, .0, 1.70), (3.10, -1.2, 2.9, -1.9, .0, 1.5), (3.14, 5.4, 3.6, 2.6, .0, 1.5)):
        n = A([np.sin(a), 0, np.cos(a)]); s_ = A([np.cos(a), 0, -np.sin(a)]); rr = np.linspace(3, 14, 200); b = A([0, y0, -3.6]) + n * rr[int(np.argmax(FC.raw(A([0, y0, -3.6]) + n * rr[:, None]) > -.5))]; LO.append((curve([b, b + n * out * .45 + [0, up * .25, 0] + s_ * dn * .2, b + n * out * .85 + [0, up * .75, 0] + s_ * dn * .9, b + n * out * 1.05 + [0, up * 1.5, 0] + s_ * dn * 1.7], 10), r))
    def hair(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); x, y, z = X.T; a = np.arctan2(x, z + 3.6); top = 6.3 + .8 * np.sin(a * 6); cover = np.minimum(np.minimum(top - y, y + 5.2), (a - 1.50 + .05 * np.abs(y - 3)) * 7.); d = FC.raw(q) + .45 - 1.75 * sst(-.2, 1.8, cover)
        for c, r in LO: d = blend(.9, d, (lk(X, c, [(0, r), (.35, r * .92), (.7, r * .55), (1, .10)], .10, 5)) * .9)
        return smax(d + .15 * np.sin(a * 22 + y * 1.1 + 2 * np.sin(y * .7)), -cover - .4 - 9. * (np.hypot(x, z + 3.6) > 9.2), .4) * sm
    add('hair', hair, FC.m((-14.5, -8.0, -18.5)), FC.m((14.5, 13.0, 1.0)), 2300, Wt(Head=1), hairp(-.06, f=7.), h=.0046, res=1.15)
    # ------------------------------------------------------------ his spectacles, pushed up out of the way: two round lenses in brass, sewn to a leather strap
    LN = nrm(A([.20, .50, .84])); LC = A([3.15, 9.15, 0]); LC[2] = FC.surface(LC[0], LC[1]) + .55; R_ = 2.75
    def ql(X): q = X - LC; h = q @ LN; return np.linalg.norm(q - h[:, None] * LN, axis=1), h
    def frames(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); r, h = ql(X); d = np.hypot(np.maximum(np.abs(r - R_) - .18, 0), np.maximum(np.abs(h - .15) - .42, 0)) - .22; d = np.minimum(d, np.hypot(r - R_ - .05, h - .62) - .30); br = curve([LC + [-2.5, .5, .4], (0, 9.95, LC[2] + .95), LC * [-1, 1, 1] + [2.5, .5, .4]], 9); T, O, D = along(q, br); d = np.minimum(d, np.sqrt((O * O).sum(1)) - .34)
        for an in (.5, 2.7, 4.4): e = nrm(np.cross(LN, [0, 1., 0])); g = np.cross(LN, e); c = LC + e * np.cos(an) * (R_ + .32) + g * np.sin(an) * (R_ + .32) + LN * .5; d = np.minimum(d, ell(X, c, (.34, .34, .34)))
        return d * sm
    add('frames', frames, FC.m((-7.4, 4.8, 2.)), FC.m((7.4, 13.2, 10.5)), 1000, wH, lambda t: smut(brass(t), value(t), t['P'], .6 * sst(.55, .8, noise(t['P'], 60))), h=.0030, res=1.25)
    def lens(P): q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); r, h = ql(X); return smax(r - R_ - .05, np.abs(h - .28 + .030 * r * r) - .22, .05) * sm
    def lensp(t):
        q = cm(t['P']); s = np.sign(q[:, 0]); X = q * A([1, 1, 1.]); X[:, 0] = np.abs(X[:, 0]); e = nrm(np.cross(A([0, 1., 0]), LN)); g = np.cross(LN, e); p = X - LC; a, b = p @ e * s / R_, p @ g / R_; r = np.hypot(a, b); k = .42 + .34 * b - .18 * sst(.6, 1., r) + .10 * a; c = tone(k, 'glass'); gl = sst(.05, -.02, np.abs(a * .8 + b * .6 - .34) - .17) * sst(.86, .78, r); c = mix(c, tone(.96 + 0 * k, 'glass'), .80 * gl); gl = sst(.03, -.02, np.abs(a * .8 + b * .6 + .02) - .045) * sst(.86, .78, r); c = mix(c, tone(.90 + 0 * k, 'glass'), .6 * gl); c = glow(c, .55 * sst(.9, .7, r)); return smut(c, value(t), t['P'], .7 * sst(.62, .80, noise(t['P'], 45)) * sst(.1, .7, r))
    add('lens', lens, FC.m((-6.6, 5.6, 2.)), FC.m((6.6, 12.6, 9.8)), 360, wH, lensp, h=.0028, res=1.5)
    def strap(P): q = cm(P); d = FC.raw(q); line = prof(q[:, 2], [(-13, 5.2), (-6, 7.2), (0, 8.4), (4, 9.1)]); return smax(smax(np.abs(d - .30 - .45 * sst(6.8, 5.0, np.abs(q[:, 0])) * (q[:, 2] > 0) - 1.25 * sst(-2.6, -5., q[:, 2]) * sst(8.2, 6.5, q[:, 1]) ) - .26, np.abs(q[:, 1] - line) - .85, .12), (4.6 - np.abs(q[:, 0])) - 9. * (q[:, 2] < 0), .05) * sm
    add('strap', strap, FC.m((-10.8, 3.4, -15.5)), FC.m((10.8, 11.0, 6.5)), 520, wH, lambda t: mix(tone(value(t) - .12, 'tan'), tone(value(t) + .2, 'tan'), .6 * (np.abs(np.abs(cm(t['P'])[:, 1] - prof(cm(t['P'])[:, 2], [(-13, 5.2), (-6, 7.2), (0, 8.4), (4, 9.1)])) - .58) < .08) * (np.sin((cm(t['P'])[:, 0] - cm(t['P'])[:, 2]) * 9) > 0)), h=.0036, res=1.1)

# ---------------------------------------------------------------- arms: shirt sleeves rolled past the elbow, a smith's forearms, and hands that no soap will help
def arms(K):
    J, add, Wt, value, metal, dy = K.J, K.add, K.Wt, K.value, K.metal, K.up
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, W = Limb(Sh, El), Limb(El, Wr); ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s
        def sleeve(P, U=U, x=x): t, r, a = U(P); f = .0085 * np.sin(a * 5 + 7 * t + x) * sst(-.1, .3, t) + .0060 * np.sin(t * 21 + 2.2 * np.sin(a + x)) * sst(.25, .7, t); return smax((r - prof(t, [(-.34, .005), (-.16, .028), (-.06, .074), (.10, .118), (.34, .126), (.58, .116), (.76, .092), (.86, .082)]) - f) * .78, np.maximum(-.34 - t, t - .84) * U.L, .02)
        def sleevep(t, U=U): u, r, a = U(t['P']); k = value(t) - .01; c = tone(k, 'shirt'); return smut(c, k, t['P'], .55 * sst(.56, .78, noise(t['P'], 12)) * sst(.1, .7, u))
        lo, hi = around([U.at(-.32), U.at(.86)], .14); add('sleeve' + s, sleeve, lo, hi, 800, Wt(**{ua: lambda P, U=U: sst(-.32, .05, U(P)[0]) + 1e-3, 'Chest': lambda P, U=U: 1.4 * sst(.06, -.24, U(P)[0])}), sleevep, h=.0062, res=1.05)
        def roll(P, U=U, x=x):   # turned over three times
            t, r, a = U(P); y = (t - .800 + .020 * np.cos(a - 1)) * U.L; sp = .0038 * np.sin(y * 210 + a * .5 * x + 1.) + .0045 * np.sin(a * 4 + y * 30); return smax(np.hypot(np.maximum(np.abs(y) - .017, 0), np.maximum(np.abs(r - .0865) - .008, 0)) - .0185 - sp * (r > .085), .060 - r, .006) * .86
        def rollp(t, U=U, x=x): u, r, a = U(t['P']); y = (u - .800 + .020 * np.cos(a - 1)) * U.L; k = value(t) + .03; c = tone(k, 'shirt'); c = shade(c, [.55, .52, .60], .7 * np.exp(-(((y * 210 + a * .5 * x + 1. + pi / 2) / (2 * pi) + .5) % 1 - .5) ** 2 / .007)); return smut(c, k, t['P'], .6 * sst(.48, .70, noise(t['P'], 20)), .8 * sst(.66, .74, noise(t['P'] + 4, 24)))
        lo, hi = around([U.at(.80)], .135); add('roll' + s, roll, lo, hi, 560, Wt(**{ua: 1}), rollp, h=.0054, res=1.1)
        def arm(P, U=U, W=W):
            t, r, a = U(P); up_ = smax(r - prof(t, [(.55, .066), (.85, .064), (1.0, .060), (1.15, .052)]), np.maximum(.58 - t, t - 1.08) * U.L, .02); t, r, a = W(P); bul = 1 + .13 * np.cos(a - 1.9 * x) * np.exp(-((t - .24) / .20) ** 2) + .08 * np.cos(a + 2.0 * x) * np.exp(-((t - .30) / .22) ** 2) + .022 * np.cos(a * 4 + 3 * t) * sst(.5, .7, t) * sst(1.0, .8, t)
            return blend(.030, up_, smax((r - prof(t, [(-.14, .052), (0, .064), (.24, .080), (.50, .067), (.80, .049), (1.0, .046), (1.1, .046)]) * bul) * .88, np.maximum(-.14 - t, t - 1.12) * W.L, .01))
        def armp(t, W=W, x=x):
            u, r, a = W(t['P']); P = t['P']; k = value(t); k = .47 + .80 * (k - .46); c = tone(k, 'ruddy'); N = noise(P, 34); N2 = noise(P, 90); c = shade(c, [1., .70, .64], .5 * sst(.15, -.1, np.abs(u))); hair_ = sst(.60, .72, noise(P * [1, 1, 1] + 0, 300)) * np.exp(-((a - .6 * x) / 1.1) ** 2) * sst(.15, .35, u) * sst(.95, .8, u); c = shade(c, [.60, .46, .44], .45 * hair_)
            for uu, aa in ((.36, .5), (.52, 1.3), (.63, .1)): b = np.hypot((u - uu) * W.L, ((a * x - aa + pi) % (2 * pi) - pi) * r); c = mix(c, tone(k + .10, 'ruddy') * [1.02, .84, .80], sst(.0085, .0065, b)); c = shade(c, [.72, .44, .42], .8 * np.exp(-((b - .0085) / .0022) ** 2))   # old burns
            ed = .62 + .20 * (N - .5) + .09 * np.sin(a * 2 + x) + .10 * np.maximum(np.sin(a * 5 + 1), 0) ** 3; return smut(c, k, P, .9 * sst(ed - .22, ed + .02, u) * (.55 + .45 * sst(.3, .6, N2)) + .5 * sst(.62, .78, noise(P, 15)), .90 * sst(ed + .05, ed + .20, u) * sst(.46, .58, N2 * .6 + N * .4))
        K.armp = armp; lo, hi = around([U.at(.55), El, W.at(1.1)], .11); add('arm' + s, arm, lo, hi, 900, Wt(**{ua: lambda P, W=W: sst(.16, -.16, W(P)[0]), fa: lambda P, W=W: sst(-.16, .16, W(P)[0]) * sst(1.10, .94, W(P)[0]), ha: lambda P, W=W: sst(.94, 1.10, W(P)[0])}), armp, h=.0056, res=1.25)
        K.fist(s, x, W, Wr, 'ruddy', 900); a_, g_, p_ = K.grips[s][1:]; hs = S['hand']
        def bare(t, Wr=Wr, R_=np.stack([a_, g_, p_], 1), hs=hs):
            P = t['P']; q = (P - Wr) @ R_ / hs; k = .50 + .70 * (value(t) - .46); c = tone(k, 'ruddy'); gy = np.min([np.abs(q[:, 1] - v) for v in (-.042, -.014, .014, .042)], 0); kn = np.exp(-((q[:, 0] - .092) / .016) ** 2 - (gy / .012) ** 2) * (q[:, 2] < -.02); c = shade(c, [1.0, .70, .62], .5 * kn); N, N2 = noise(P, 40), noise(P, 120); gap = np.exp(-((gy - .014) / .0042) ** 2) * (q[:, 0] > .06)
            worn = np.maximum(kn, .8 * sst(.30, .75, t['cv'])); tip = sst(.085, .125, np.hypot(q[:, 0], np.maximum(-q[:, 2], 0) * .8)); return smut(c, k, P, (.62 + .3 * tip) * sst(.30, .52, N) * (1 - .6 * worn), np.maximum(.95 * sst(.535, .60, N * .45 + .55 * N2 + .10 * tip - .02) * (1 - .9 * worn), .85 * gap))   # black in the creases and at the fingertips, skin between
        K.parts[-1]['paint'] = bare

# ---------------------------------------------------------------- legs: baggy breeches tied below the knee, stockings, and low shoes
def legs(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; brass = metal('gold', k0=.0)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def breech(P, T=T, x=x): t, r, a = T(P); g = np.abs(np.sin(a * 3.5 + .6 * x)) ** .8; return smax((r - prof(t, [(-.25, .04), (-.10, .092), (.12, .112), (.42, .118), (.72, .116), (.93, .097), (1.02, .080), (1.10, .070)]) * (1 + .060 * (g - .5) * sst(.1, .8, t) + .030 * np.sin(t * 13 + 2 * np.sin(a + x)))) * .80, np.maximum(-.24 - t, t - 1.09) * T.L, .016)
        def breechp(t, T=T, x=x): u, r, a = T(t['P']); k = value(t) + .0; c = tone(k, 'slate'); se = np.abs(((a - x * pi / 2 + pi) % (2 * pi)) - pi) * r; c = shade(c, [.5, .5, .6], .8 * sst(.0042, .002, se)); bt = np.hypot(se - .0, (((u - .70) / .085) % 1 - .5) * .085 * T.L); c = mix(c, brass(t), sst(.0105, .0085, bt) * (u > .70) * (u < .96)); return smut(c, k, t['P'], .5 * sst(.55, .78, noise(t['P'], 11)) + .4 * sst(.5, 1.0, u) * noise(t['P'], 30), .85 * sst(.68, .76, noise(t['P'] + 7, 15)))
        lo, hi = around([T.at(-.22), T.at(1.1)], .165); add('breech' + s, breech, lo, hi, 850, Wt(**{'Hips': lambda P, T=T: sst(.22, -.14, T(P)[0]), th_: lambda P, T=T, Q=Q: sst(-.14, .22, T(P)[0]) * sst(.13, -.10, Q(P)[0]), sh_: lambda P, Q=Q: sst(-.10, .13, Q(P)[0])}), breechp, h=.0068, res=.9)
        gc = Q.at(.085); gt = Q.at(.085, .083 * x, .025)
        def garter(P, Q=Q, gt=gt, x=x):
            t, r, a = Q(P); d = smax(np.abs(r - .0795) - .0085, np.abs((t - .085) * Q.L) - .0135, .005); o = nrm(A([x, 0, .3])); d = np.minimum(d, ell(P, gt, (.014, .013, .014)))
            for dz, l in ((-.030, .085), (.034, .105)): T_, O, D = along(P, curve([gt, gt + o * .016 + [0, -.03, dz * .7], gt + o * .010 + [0, -l, dz * 1.3]], 8)); d = np.minimum(d, smax(np.abs(O @ A([0, 0, 1.])) - .006 - .010 * T_, np.hypot(O[:, 0], O[:, 1] * .3) - .0055, .003))
            return np.minimum(d, np.min([ring(P, gt + o * .004 + [0, .006, dz], (1., .2 * np.sign(dz), .1), .0165, .0052, 1.4) for dz in (-.018, .018)], 0))
        lo, hi = around([gc, gt], .115); add('garter' + s, garter, lo, hi, 420, Wt(**{sh_: 1}), K.cloth('madder', k0=.02), h=.0050)
        def stock(P, Q=Q, x=x):   # the right one has come down
            t, r, a = Q(P); sl = sst(.25, .55, t) * (1. if x < 0 else .30); g = .0095 * (np.abs(np.sin(t * 17 + 1.3 * np.sin(a + .7))) ** .7 - .4) * sl; return smax((r - prof(t, [(-.10, .070), (.06, .066), (.26, .076), (.50, .066), (.80, .048), (1.0, .050), (1.1, .052)]) * (1 - .10 * np.cos(a) * np.exp(-((t - .28) / .2) ** 2)) - g - .008 * sl * sst(.55, .8, t)) * .84, np.maximum(-.08 - t, t - 1.08) * Q.L, .01)
        def stockp(t, Q=Q): u, r, a = Q(t['P']); k = value(t) - .01; c = tone(k + .05, 'shirt') * [1.02, .96, .86]; c = shade(c, [.72, .70, .72], .35 * sst(.0, .8, np.sin(a * 34))); return smut(c, k, t['P'], .45 * sst(.54, .76, noise(t['P'], 14)) + .4 * sst(.6, 1., u), .8 * sst(.70, .78, noise(t['P'] + 9, 22)))
        lo, hi = around([Q.at(-.08), Q.at(1.08)], .10); add('stocking' + s, stock, lo, hi, 520, Wt(**{sh_: lambda P, Q=Q: sst(1.10, .86, Q(P)[0]) + 1e-3, ft: lambda P, Q=Q: sst(.86, 1.10, Q(P)[0])}), stockp, h=.0058, stuff=dict(shirt='wool'))
        fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.17 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_
        def shoe(P, fl=fl):
            u, v, z = fl(P); w = prof(z, [(-.085, .044), (-.02, .050), (.08, .062), (.160, .067), (.215, .058), (.245, .038)]); hg = prof(z, [(-.09, .115), (-.03, .128), (.03, .122), (.08, .104), (.14, .086), (.21, .070), (.25, .05)]); X = np.stack([(u + .003) / w, np.maximum(v - .018, -.03) / hg, (z - .076) / .172], 1); f = (np.sum(np.abs(X) ** 2.6, 1) ** (1 / 2.6) - 1) * .052 - .0035 * np.sin(z * 95) * np.exp(-((z - .120) / .025) ** 2) * (v > .04)
            d = smax(f, -np.maximum(np.hypot(u / .052, (z + .012) / .060) - 1, (.098 - v) * 9) * .05, .006)
            la = smax(np.abs(f - .0045) - .0060, np.maximum(np.abs(z - .060 - .25 * (v - .09)) - .0165, .052 - v), .004); so = smax(f - .0095, np.maximum(v - .026, -v), .004); he = smax(f - .0080, np.maximum(np.maximum(v - .040, -v), z + .018), .004); d = np.min([d, la, so, he], 0); return smax(d, -np.maximum(np.abs(z - .012) - .024, v - .014), .004)
        bu = fo + tu_ * .074 + [0, .1085, 0]; bn = nrm(A([0, 1., 0]) + tu_ * .55); bx = np.cross(bn, tu_); bx = nrm(bx); by = np.cross(bn, bx)
        def shoep(t, fl=fl): u, v, z = fl(t['P']); P = t['P']; k = value(t) + .01; c = tone(k - .02, 'walnut'); c = shade(c, [.72, .62, .62], .6 * sst(.16, .30, z)); la = (np.abs(z - .060 - .25 * (v - .09)) < .0175) * (v > .05); c = dark(mix(c, tone(k + .02, 'tan'), la * 1.), la * 1., .4); c = shade(c, [.5, .42, .42], .8 * np.exp(-((v - .0285) / .004) ** 2)); c = mix(c, tone(k - .22, 'tan'), sst(.0270, .0250, v)); return smut(c, k, P, .6 * sst(.48, .70, noise(P, 20)), .9 * sst(.66, .74, noise(P + 6, 24)) * (v > .03))
        wS = Wt(**{ft: 1}); lo, hi = around([fo - tu_ * .10, fo + tu_ * .25], .085); lo[1], hi[1] = -.02, .165; add('shoe' + s, shoe, lo, hi, 1000, wS, shoep, h=.0052, stuff=dict(walnut='leather'))
        def buck(P, bu=bu, bx=bx, by=by, bn=bn): q = P - bu; a, b, c = q @ bx, q @ by, q @ bn; f = smax(smax(np.abs(a) - .025, np.abs(b) - .020, .010), -smax(np.abs(a) - .0155, np.abs(b) - .0115, .006), .003); return np.minimum(smax(f, np.abs(c) - .0060, .003), cap(np.stack([a, b, c], 1), (0, -.015, .003), (0, .015, .003), .0036))
        add('buckle' + s, buck, bu - .042, bu + .042, 200, wS, brass, h=.0036)

# ---------------------------------------------------------------- on his back: the three legs of the next turret in a leather case, and a wheel for it
def pack(K):
    J, add, Wt, value, metal, dy, py = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py; brass, steel = metal('gold', k0=-.02), metal('steel', k0=-.04); wP = Wt(Pack=1)
    C = Limb(py(.190, 1.000, -.272), py(-.165, 1.475, -.290), (0, 0, -1.)); tri = [(.030 * np.sin(a), .030 * np.cos(a)) for a in (.0, 2.09, 4.19)]; LEN = (1.52, 1.46, 1.58)
    def case(P): t, r, a = C(P); R = prof(t, [(0, .060), (.5, .066), (1., .072)]) * (1 + .03 * np.cos(a * 3)); d = smax(r - R, np.maximum(-t, t - 1.) * C.L, .016); d = smax(d, -np.maximum(r - R + .012, (.93 - t) * C.L), .004); return d - .0055 * (np.exp(-(((t - .985) * C.L) / .010) ** 4) + np.exp(-(((t - .20) * C.L) / .013) ** 4) + np.exp(-(((t - .78) * C.L) / .013) ** 4) + np.exp(-(((t - .02) * C.L) / .012) ** 4))
    def casep(t):
        u, r, a = C(t['P']); k = value(t) - .03; c = tone(k, 'walnut'); b = np.max([sst(w + .002, w - .001, np.abs((u - q) * C.L)) for q, w in ((.985, .0115), (.20, .0145), (.78, .0145), (.02, .0135))], 0); c = dark(mix(c, tone(k + .04, 'tan'), b), b, .5); sm_ = np.abs(((a - pi + pi) % (2 * pi)) - pi) * r; c = mix(c, tone(k + .22, 'tan'), .7 * (1 - b) * sst(.0035, .002, np.abs(sm_ - .010)) * (np.sin(u * 320) > 0)); return smut(c, k, t['P'], .6 * sst(.55, .75, noise(t['P'], 16)) + .9 * (r < .058) * (u > .9))
    lo, hi = around([C.a, C.b], .088); add('case', case, lo, hi, 760, wP, casep, h=.0058, stuff=dict(walnut='leather'))
    def sticks(P):
        t, r, a = C(P); y = t * C.L; x, z = r * np.sin(a), r * np.cos(a); d = np.full(len(P), 9.)
        for (cx, cz), l in zip(tri, LEN): e = l * C.L; rr = np.hypot(x - cx, z - cz); an = np.arctan2(x - cx, z - cz); iron_ = np.exp(-np.maximum((e - .125 - y) / .004, 0) ** 2); d = np.minimum(d, smax(rr - prof(y - e, [(-.5, .0235), (-.118, .0225), (-.115, .0265), (-.060, .0240), (-.045, .0165), (0, .0015)]) * np.where(y < e - .12, poly(an, 8, .9), 1.), np.maximum(y - e, .5 * C.L - y), .003))
        return d
    def sticksp(t):
        u, r, a = C(t['P']); y = u * C.L; x, z = r * np.sin(a), r * np.cos(a); i = np.argmin([np.hypot(x - cx, z - cz) for cx, cz in tri], 0); e = A(LEN)[i] * C.L; k = value(t) + .05; c = tone(k, 'wood'); c = mix(c, tone(k + .1, 'madder'), .8 * sst(.007, .005, np.abs(y - e + .150))); return mix(smut(c, k, t['P'], .5 * sst(.55, .75, noise(t['P'], 20))), steel(t), (y > e - .1165) * 1.)
    lo, hi = around([C.at(.9), C.at(1.6)], .075); add('sticks', sticks, lo, hi, 760, wP, sticksp, h=.0048)
    wc, wn = C.at(.49, 0, .0835), nrm(C.z); WB = np.stack([C.x, C.y, C.z], 1)
    def wheel(P):   # a clock wheel: teeth, rim, five spokes
        q = (P - wc) @ WB; r, a = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], q[:, 1]); tooth = .0068 * sst(-.35, .35, np.cos(a * 22)); d = smax(r - .0800 - tooth, np.abs(q[:, 2]) - .0095, .003); sp = np.abs(((a / (2 * pi) * 5) % 1 - .5)) * 2 * pi / 5 * r; hole = smax(smax(r - .0610, .0235 - r, .004), .0085 - (pi / 5 * r - sp), .004); d = smax(d, -hole, .003); return np.minimum(d, smax(r - .0175, np.abs(q[:, 2]) - .0175, .004))
    add('wheel', wheel, wc - .11, wc + .11, 850, wP, lambda t: smut(brass(t), value(t), t['P'], .7 * sst(.5, .75, noise(t['P'], 26)), .8 * sst(.66, .74, noise(t['P'] + 3, 24))), h=.0042, res=1.1)

# ---------------------------------------------------------------- the gun
def gun(K):
    "+Y toward the muzzle, +X up. The right hand holds it at 0, the left at .42"
    add, value, metal, Wt = K.add, K.value, K.metal, K.Wt; hb = Wt(Weapon=1); brass, steel = metal('gold', k0=-.02), metal('steel', k0=-.06); xyz = lambda P: (P[:, 0], P[:, 1], P[:, 2]); BX = .047   # how high the barrel lies
    def stock(P):
        X, Y, Z = xyz(P); ax_ = prof(Y, [(-.41, -.108), (-.28, -.086), (-.13, -.038), (0, -.012), (.12, 0), (1., 0)]); hx = prof(Y, [(-.41, .080), (-.34, .077), (-.20, .050), (-.05, .034), (.04, .033), (.12, .036), (.24, .033), (.50, .027), (.56, .025)]); hz = prof(Y, [(-.41, .030), (-.2, .029), (-.02, .0290), (.05, .0290), (.12, .033), (.26, .032), (.50, .026), (.56, .024)])
        d = ((np.abs((X - ax_) / hx) ** 2.4 + np.abs(Z / hz) ** 2.4) ** (1 / 2.4) - 1) * np.minimum(hx, hz) * .9; d = smax(d, np.maximum(-.405 - Y + .5 * (X + .108) ** 2, Y - .555), .008); gr = .0022 * np.maximum(0, np.sin(Y * 190)) * sst(.30, .32, Y) * sst(.50, .48, Y); return np.minimum(d + gr, smax(np.hypot(X + .102, Y + .300) - .0285, np.abs(Z + .006) - .0300, .003))
    def stockp(t):
        X, Y, Z = xyz(t['P']); P = t['P']; k = value(t) + .05; c = tone(k + .03 * np.sin(Y * 60 + X * 90 + 3 * np.sin(Y * 14)), 'walnut'); lid = np.hypot(X + .102, Y + .300); c = shade(c, [.42, .32, .36], .8 * np.exp(-((lid - .0300) / .0035) ** 2)); g = np.maximum.reduce([Y < -.378, (lid < .0285) * (np.abs(Z + .006) > .0235), np.abs(Y - .300) < .0075, np.abs(Y - .548) < .009]) * 1.
        for i in range(7): o = np.abs(Y + .205 - .0095 * i) if i % 5 != 4 else np.abs((Y + .205 - .019) + (X + .066) * 1.0) ; c = mix(c, tone(k + .30, 'tan'), .9 * sst(.0019, .0009, o) * (np.abs(X + .066) < .015) * (Z > .012))   # he has kept count of something
        c = smut(c, k, P, .75 * np.exp(-((Y - .41) / .09) ** 4) * sst(.3, .6, noise(P, 40)) + .6 * sst(.56, .76, noise(P, 17)), .85 * sst(.60, .70, noise(P + 3, 38)) * np.exp(-((Y - .0) / .10) ** 2)); r = (lid < .019) * (lid > .0165) | (lid < .006); return mix(c, brass(t) * np.where(r, .55, 1.)[:, None], g)
    add('stock', stock, (-.20, -.43, -.05), (.05, .58, .05), 1000, hb, stockp, h=(.0045, .0060, .0042), group=1, res=1.2)
    def box(P):   # the works: a brass box with the steel block sliding through it
        q = A([.020, .145, 0]); d = rbox(P, q, (.046, .092, .0355), .007); d = smax(d, -smax(np.maximum(np.abs(P[:, 0] - .016) - .030, np.abs(P[:, 1] - .145) - .074), .0335 - P[:, 2], .002), .0015); blk = rbox(P, (.038, .196, 0), (.0190, .0190, .0560), .004); blk = smax(blk, -np.maximum(np.hypot(P[:, 0] - .038, P[:, 1] - .196) - .0105, .049 - np.abs(P[:, 2])), .002)
        d = np.minimum(d, blk); d = np.minimum(d, rbox(P, (.071, .118, 0), (.008, .032, .0125), .003)); d = np.minimum(d, rbox(P, (.080, .096, 0), (.008, .0045, .0115), .002)); sc = np.min([ell(P, (.020 + a * .036, .145 + b * .082, .0350), (.0070, .0070, .0045)) for a in (-1, 1) for b in (-1, 1)], 0); return np.minimum(d, sc)
    def scroll(u, v): r = np.hypot(u, v); a = np.arctan2(v, u); return np.abs((np.log(np.maximum(r, 1e-4) / .006) * 1.55 - a) / (2 * pi) % 1 - .5) * r
    def boxp(t):
        X, Y, Z = xyz(t['P']); P = t['P']; k = value(t); c = brass(t); pl = (Z > .030) * (np.abs(X - .016) < .031) * (np.abs(Y - .145) < .075); sc = np.minimum(np.where(np.hypot(X - .018, Y - .108) < .030, scroll(X - .018, Y - .108), 9), np.where(np.hypot(X - .014, Y - .180) < .030, scroll(X - .014, -(Y - .180)), 9)); c = shade(c, [.36, .24, .24], .85 * pl * sst(.0026, .0012, sc)); c = mix(c, steel(t), ((np.abs(X - .038) < .0195) * (np.abs(Y - .196) < .0195) * (np.abs(Z) > .0365) | (X > .0665)) * 1.)
        rs = (Z < -.030) * 1.; c = mix(c, steel(t), rs * (np.hypot(X - .038, Y - .196) > .0) * 1.); bore = (np.hypot(X - .038, Y - .196) < .0100) * (np.abs(Z) > .040); c = mix(c, A([.03, .02, .05]), bore * 1.); return smut(c, k, P, .7 * sst(.5, .72, noise(P, 34)) + .5 * sst(.9, .4, t['ao']), .8 * sst(.66, .74, noise(P + 5, 30)))
    add('box', box, (-.04, .03, -.07), (.10, .25, .07), 1000, hb, boxp, h=.0036, group=1, res=1.5)
    def barrel(P):   # eight-sided and thick, flared at the mouth
        X, Y, Z = P[:, 0] - BX, P[:, 1], P[:, 2]; r, a = np.hypot(X, Z), np.arctan2(X, Z); R = prof(Y, [(.20, .0365), (.40, .0330), (.62, .0290), (.96, .0265), (1.000, .0330), (1.045, .0440), (1.065, .0455)]) * np.where(Y < .97, poly(a, 8, 1.), 1.); b = .0042 * sum(np.exp(-((Y - c) / .0095) ** 4) for c in (.235, .548, .800, .960)); d = smax((r - R - b) * .9, np.maximum(.20 - Y, Y - 1.065), .004); d = smax(d, -np.maximum(r - .0195 - .012 * sst(1.02, 1.065, Y), .95 - Y), .003)
        return np.min([d, rbox(P, (BX + .036, .985, 0), (.010, .013, .0045), .003), rbox(P, (.030, .800, 0), (.020, .010, .017), .004), rbox(P, (.030, .955, 0), (.020, .008, .015), .004)], 0)
    def barp(t): Y = t['P'][:, 1]; r = np.hypot(t['P'][:, 0] - BX, t['P'][:, 2]); c = metal('steel', k0=-.13)(t); g = np.maximum(Y > .985, np.max([np.abs(Y - c_) < .0115 for c_ in (.235, .548, .800, .960)], 0)) * 1.; c = mix(c, brass(t), g); c = shade(c, [.50, .44, .50], .8 * sst(.90, 1.06, Y + .05 * (noise(t['P'], 30) - .5))); return mix(c, A([.03, .02, .04]), (r < .033) * (r < .0200 + .012 * sst(1.02, 1.065, Y)) * (Y > 1.0) * 1.)
    add('barrel', barrel, (-.01, .17, -.06), (.11, 1.09, .06), 1900, hb, barp, h=(.0042, .0060, .0042), group=1, res=1.15)
    TX = -.0035
    def tube_(P):   # the balls lie in a row in a brass tube, open at the sides
        X, Y, Z = P[:, 0] - TX, P[:, 1], P[:, 2]; r = np.hypot(X, Z); R = .0235 + .0030 * np.exp(-((Y - .965) / .010) ** 4) + .0030 * np.exp(-((Y - .575) / .010) ** 4); d = smax(np.abs(r - R + .0035) - .0035, np.maximum(.53 - Y, Y - .985), .003); sl = np.maximum(np.abs(X) - .0125, np.maximum(.600 - Y, Y - .940)); d = smax(d, -sl, .003); cp = smax(r - prof(Y, [(.975, .0245), (.988, .0245), (.996, .0120), (1.004, .0130), (1.012, .0165), (1.022, .0120), (1.026, .002)]), np.maximum(.975 - Y, Y - 1.026), .003); return np.minimum(d, cp)
    add('tube', tube_, (-.04, .51, -.04), (.035, 1.04, .04), 760, hb, lambda t: smut(brass(t), value(t), t['P'], .6 * sst(.5, .75, noise(t['P'], 30))), h=(.0038, .0060, .0038), group=1, res=1.1)
    def balls(P): Y = P[:, 1]; y = ((Y - .600) / .0310 % 1 - .5) * .0310; return smax(np.sqrt((P[:, 0] - TX) ** 2 + y * y + P[:, 2] ** 2) - .0168, np.maximum(.600 - Y, Y - .941), .001)
    add('balls', balls, (-.03, .59, -.03), (.02, .95, .03), 480, hb, lambda t: tone(value(t) + .06 + .25 * sst(.3, .9, t['N'] @ nrm(A([.8, .2, -.3]))), 'iron') * [.90, .96, 1.06], h=.0040, group=1, stuff=dict(iron='steel'))
    def lock(P):   # on the right: the dog that holds the stone, the pan, and the plate under the wheel
        q = P; d = smax(np.hypot((P[:, 0] - .012) / 1., (P[:, 1] - .122)) - .0525, np.abs(P[:, 2] + .0385) - .0035, .002); d = np.minimum(d, rbox(q, (.059, .120, -.046), (.0095, .024, .0125), .004)); dog = curve([(.008, .222, -.046), (.040, .236, -.049), (.078, .222, -.050), (.088, .186, -.050), (.078, .158, -.049)], 12); T, O, D = along(q, dog); d = np.minimum(d, np.sqrt((O * O).sum(1)) - prof(T, [(0, .0125), (.2, .0085), (.8, .0080), (1, .0100)])); d = np.minimum(d, rbox(q, (.073, .148, -.049), (.0135, .0125, .0095), .003)); return np.min([d, ell(q, (.008, .222, -.050), (.0135, .0135, .0100)), cap(q, (-.040, .090, 0), (-.064, .078, 0), .0045, .0055)], 0)
    def lockp(t): X, Y, Z = xyz(t['P']); c = steel(t); c = mix(c, brass(t), ((X > .048) * (X < .070) * (np.abs(Y - .120) < .0250)) * 1.); c = mix(c, tone(value(t) + .0, 'bark'), (np.abs(Y - .141) < .006) * (X > .060) * (X < .086) * 1.); return smut(c, value(t), t['P'], .6 * sst(.5, .75, noise(t['P'], 36)), .7 * sst(.66, .74, noise(t['P'] + 2, 30)))
    add('lock', lock, (-.08, .05, -.07), (.11, .26, .01), 760, hb, lockp, h=.0036, group=1, res=1.1, stuff=dict(bark='marble'))
    def spin(P): q = P - WHEEL; r, a = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], q[:, 1]); d = smax(r - .0400 - .0022 * np.sign(np.cos(a * 18)) * .6, np.abs(q[:, 2]) - .0065, .002); d = smax(d, -smax(np.hypot(r - .0255, ((a / (2 * pi) * 5) % 1 - .5) * 2 * pi / 5 * .0255) - .0075, -9 + 0 * r, .001), .002); return np.minimum(d, smax(np.maximum(np.abs(q[:, 0]), np.abs(q[:, 1])) - .0085, np.abs(q[:, 2] + .006) - .010, .002))
    add('lockwheel', spin, WHEEL - .055, WHEEL + .055, 620, Wt(LockWheel=1), lambda t: mix(metal('steel', k0=.04)(t), brass(t), (np.hypot(*(t['P'] - WHEEL)[:, :2].T) > .0335) * 1.), h=.0032, group=1, res=1.1)
    GU = curve([PIVOT + [-.002, 0, 0], (-.052, .150, 0), (-.082, .095, 0), (-.098, .030, 0), (-.100, -.040, 0), (-.088, -.092, 0), (-.066, -.108, 0), (-.058, -.092, 0)], 26)
    def guard(P): T, O, D = along(P, GU); w = prof(T, [(0, .0140), (.15, .0095), (.45, .0120), (.8, .0100), (1, .0120)]); d = np.hypot(np.maximum(np.abs(O[:, 2]) - w + .004, 0), np.sqrt(np.maximum((O * O).sum(1) - O[:, 2] ** 2, 0))) - .0058; return np.minimum(d, smax(np.hypot(P[:, 1] - PIVOT[1], P[:, 2]) - .0190, np.abs(P[:, 0] - PIVOT[0] + .004) - .0060, .003))
    add('guard', guard, (-.125, -.13, -.035), (-.015, .20, .035), 640, Wt(Guard=1), lambda t: smut(brass(t), value(t), t['P'], .7 * sst(.45, .7, noise(t['P'], 40)), .8 * sst(.62, .72, noise(t['P'] + 3, 34))), h=(.0036, .0046, .0036), group=1, res=1.1)

if __name__ == '__main__': finish('Kalthoff', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1280, 1024)), only=os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None)
