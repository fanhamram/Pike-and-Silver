"""Kalthoff, a gunsmith of the Solingen family, in his own town: a well-off burgher of about 1622, in a black wool jerkin over a murrey doublet, full knee breeches, a starched linen ruff and a tall felt hat without a feather. Over it he has tied
his workshop apron, black with grease, and the grease is winning. python kalthoff.py out.pkl [final]

From the references. The guns are real: the Kalthoffs of Solingen sold repeating muskets to half the courts of Europe, the first with a wheel lock. Powder is kept in the butt and the balls in a
tube under the barrel. A lever that is also the trigger guard is swung sideways, half a circle out and back, and that one stroke puts ball and powder into a sliding steel block at the breech and
winds the lock. So his gun has all of these, and the tube is cut open at the side to show the balls waiting in it. It is shorter and thicker than Jacques's, because he shoots from closer.
What a townsman wore in the north of Europe then: good wool, black or a sober red-brown, and no gold, lace or plumes, which were for the court. The money is in the cloth, in the number of buttons and above all in the white linen, a ruff starched into folds
and cuffs turned back over the sleeve. The hat is the tall, stiff one painters gave to merchants and aldermen; it never had a buckle. A purse on the belt, knitted stockings, garters with plain ends, black shoes closed with a tie.
The apron is the workshop's, a smith's leather apron with a bib, and everything on it has happened to it: the hand he wiped down it, the print of the other one, burns from the forge, a patch. It is painted in apronp. It is hooked onto two buttons of
the jerkin and held by his belt, and what it did not catch is on his ruff, his cuffs, his breeches and his handkerchief.
On his back he carries the legs of the next turret (kalthoff_turret.py), and at his hip the key that winds it.
Black, white linen and the brown apron keep him apart from Jacques, who also has a hat and a gun, and the tall hat from Jacinto, who also wears black and white."""
from common import *
from scipy.spatial.transform import Rotation as Ro
from face import Face, inside, ringed
S = dict(hand=1.08, head=1.04, leg=1.15, wide=.90, arm=1.03, sunk=-.02, ahead=.012, tris=.545)
RAMPS['tan'] = ['1a0c12', '43211a', '774423', 'a86a33', 'd0954f', 'ecc080', 'fbe8be']; RAMPS['madder'] = ['22060f', '4e0e1c', '861a20', 'b62e26', 'dc543a', 'f29068', 'ffdcc0']; RAMPS['shirt'] = ['3c3242', '6c5f66', '9c8f86', 'c6bba8', 'e6dfca', 'f7f2e4', 'ffffff']
RAMPS['iron'] = ['15111a', '332b32', '5a4e52', '877c7a', 'b4aaa2', 'dad2c8', 'faf7f0']; RAMPS['grease'] = ['040206', '0a070d', '130e16', '20191f', '3a3134', '6c615e', 'c0b8b2']; RAMPS['glass'] = ['0a2030', '123c54', '1e6480', '3a98b0', '78ccd8', 'c0f0f0', 'ffffff']; RAMPS['walnut'] = ['1a0812', '3c1618', '662a1e', '92482a', 'b86e40', 'dca06c', 'f8d8b0']
RAMPS['sable'] = ['07060b', '110f15', '1c1a21', '2a2730', '3b3741', '5a5560', 'a49ea8']; RAMPS['murrey'] = ['14070e', '2b0f1a', '471a2a', '632836', '7e3b46', 'a26068', 'dcaeaa']; RAMPS['hat'] = ['08060a', '110e13', '1b181d', '28242b', '39343d', '5a535d', 'a8a0a6']; RAMPS['ash'] = ['101016', '24242c', '3f4049', '60626b', '898c93', 'bbbdc1', 'eceeee']
RAMPS['holland'] = ['463c5c', '827690', 'b6aaba', 'dbd2d2', 'f1ebe2', 'fcf8f2', 'ffffff']; RAMPS['pale'] = ['4e1c2c', '924a3e', 'c87e60', 'e8a986', 'f8cbaa', 'fee2cc', 'fff7ee']; RAMPS['sandy'] = ['2a140c', '562c14', '8c4e22', 'bc7a3c', 'e0aa66', 'f4d6a0', 'fff2da']
from surface import MATERIAL, FEEL
FEEL.update(grease=(.30, 0), glass=(.16, 0), silk=(.64, 0)); MATERIAL.update(tan='leather', madder='linen', shirt='linen', iron='hair', grease='grease', glass='glass', walnut='wood', hat='felt', sable='wool', murrey='wool', ash='wool', holland='linen', pale='skin', sandy='hair')
def turn(y, p, r): return Ro.from_euler('YXZ', [y, p, r]).as_matrix()
F = .84   # how deep his body is for its width
PIVOT, WHEEL = A([-.031, .165, 0.]), A([.010, .122, -.049])   # on the gun: what the lever turns about, and the middle of the lock's wheel

def own(J, HC):
    "his own bones: the two halves of the apron and their lower ends, what hangs from his belt, the bundle on his back, and the two parts of the gun that move"
    h, hk = J['hips'], S['head']; lo = HEM + h[1] - .98 + .10; return [('ApronL', 'Hips', h + A([.10, .0, .175])), ('ApronR', 'Hips', h + A([-.10, .0, .175])), ('ApronLT', 'ApronL', A([.12, lo, .22])), ('ApronRT', 'ApronR', A([-.12, lo, .22])), ('WindingKey', 'Hips', h + A([-.215, .05, .03])), ('Kerchief', 'Hips', h + A([.165, .05, .12])), ('Pot', 'Hips', h + A([.245, .03, -.06])),
                                ('Purse', 'Hips', h + A([-.13, .04, -.17])), ('Pack', 'Chest', J['chest'] + A([0, .06, -.22])), ('Guard', 'Weapon', PIVOT), ('LockWheel', 'Weapon', WHEEL)]

def build():
    K = kit(S, own); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P: (np.arctan2(P[:, 0], P[:, 2] / F), np.hypot(P[:, 0], P[:, 2] / F))
    body(K); apron(K); belongings(K); head(K); hat(K); arms(K); legs(K); pack(K); gun(K); return K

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
    if NOW['skin'] is not None and NOW['skin'].feel: g = g * [0, 0, 1.] + (.76 + .14 * sst(.40, .56, noise(P, 95)))[:, None] * [1., 0, 0]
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
TP = [(.78, .214), (.88, .217), (.96, .208), (1.03, .190), (1.10, .188), (1.20, .199), (1.33, .211), (1.42, .199), (1.49, .150), (1.545, .098), (1.60, .062)]
def braid(c, k, d, t, w=.0042, col='sable', up=.17):
    "a narrow braid sewn on along a line, of the same colour as the cloth but silk, so it only shows by its shine: d is how far from it, w half its width"
    b = sst(w, w * .75, np.abs(d)); return mix(c, tone(k + up + .05 * np.sin((t['P'] @ A([.6, 1., .5])) * 900), col), .85 * b)
def body(K):
    J, add, Wt, value, metal, dy, py, sec = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec
    def R(th, y): return prof(y, TP) + .012 * np.exp(-((y - 1.095) / .10) ** 2) * np.maximum(np.cos(th), 0) ** 3   # business is good
    def trunk(P):
        th, r = sec(P); y = P[:, 1] - dy; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = (r - R(th, y)) * .80; d = smax(d, y - 1.56, .03); return blend(.07, d, cap(X, py(.09, 1.446, -.012), J['shoulder'] + [-.010, -.016, 0], .084, .092))
    K.R, K.trunk = R, trunk
    wT = Wt(Hips=lambda P: sst(1.10 + dy, .98 + dy, P[:, 1]), Spine=lambda P: sst(.98 + dy, 1.10 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1])); K.wT = wT
    # the jerkin: black wool, without sleeves, cut close, its skirt in eight plain tabs. Every edge has a braid that only shows from nearby
    NT = 8
    def tabs(th): u = (th + pi) / (2 * pi) * NT; return np.abs((u + .5) % 1 - .5) / NT * 2 * pi, np.floor(u + .5)
    def edge_(u, r, y): return np.minimum(u * r - .002 - .05 * np.maximum(.955 - y, 0) * (y < .955), y - .845 - .010 * sst(.030, .0, u * r))   # how far inside the edge of its tab
    def jerkin(P):
        th, r = sec(P); y = P[:, 1] - dy; u, i = tabs(th); v = np.clip((.99 - y) / .15, 0, 1); d = trunk(P) - .010 * (1 + 1.7 * v) - .0045 * np.cos(i * pi) * v - .021 * sst(1.030, .955, y) * np.exp(-((np.abs(th) - 1.75) / .52) ** 2); e = edge_(u, r, y); d = d - .0030 * np.exp(-((e - .007) / .006) ** 2) * (y < .955)
        d = smax(d, np.where(y < .975, -e, -9.), .006); d = smax(d, .80 - y, .008); d = d - .0030 * np.exp(-((y - .985) / .008) ** 2) + .0024 * np.exp(-((pi - np.abs(th)) * r / .0045) ** 2) * (y > 1.0)
        fr = P[:, 0] - .016; d = d + .0034 * sst(.0035, -.0035, fr) * (P[:, 2] > 0) * (y > 1.0) - .0034 * (P[:, 2] > 0) * (y > 1.0)   # the left side is buttoned over the right
        fo = .0042 * np.sin(y * 70 + 3 * np.cos(th * 2)) * np.exp(-((y - 1.075) / .045) ** 2) + .0030 * np.sin((y * 1.0 + np.abs(P[:, 0]) * 1.5) * 52) * np.exp(-((y - 1.40) / .05) ** 2) * sst(.10, .17, np.abs(P[:, 0])); d = d + fo
        nk = smax(np.hypot(P[:, 0], (P[:, 2] - .020) / 1.05) - .088, 1.50 - y, .01); return smax(d, -nk, .01)
    def jerkinp(t):
        P = t['P']; th, r = sec(P); y = P[:, 1] - dy; u, i = tabs(th); k = value(t); c = tone(k + .01, 'sable'); e = edge_(u, r, y); c = np.where((y < .962)[:, None], braid(c, k, e - .0080, t, .0042), c); c = braid(c, k, y - .985, t, .0050)
        fr = np.where((P[:, 2] > 0) & (y > 1.0), P[:, 0] - .0235, 9); c = braid(c, k, fr, t, .0030); hole = np.where((P[:, 2] > 0) & (y > 1.34) & (y < 1.47), np.maximum(np.abs(P[:, 0] - .006) - .0125, np.abs(((y - 1.370) / .0270 + .5) % 1 - .5) * .0270 - .0012), 9); c = mix(c, tone(k + .22, 'sable'), sst(.0010, .0, hole)); c = braid(c, k, np.where(y > 1.0, (pi - np.abs(th)) * r - .010, 9), t, .0028)
        sd = np.exp(-((np.abs(th) - 1.35) / .50) ** 2); N8 = noise(P, 85); thi, thk = np.zeros(len(P)), np.zeros(len(P))
        for a_, b_, w, n, g in (((.215, 1.215), (.170, 1.075), .0115, 4, .0215), ((-.235, 1.240), (-.205, 1.110), .0110, 4, .0210), ((.095, 1.475), (.060, 1.395), .0090, 3, .0175), ((-.46, 1.300), (-.43, 1.180), .0110, 4, .0210)):   # black hides the grease, but not its shine
            o, x, s_ = streaks(th * .19, y, a_, b_, w, n, g); L = np.hypot(a_[0] - b_[0], a_[1] - b_[1]); q = np.clip(s_ / L, 0, 1); thk = np.maximum(thk, .95 * o * sst(.40, .56, noise(np.stack([x * 300, s_ * 20, 0 * x], 1), 1.) * .8 + .2 * N8 + .40 * (1 - q) - .05)); thi = np.maximum(thi, .8 * sst(n * g * .68, n * g * .4, np.abs(x)) * sst(-.03, .01, s_) * sst(1.15, .5, q))
        c = mix(c, tone(k + .16, 'ash'), .22 * sst(.54, .74, noise(P, 13)) * (y > .9)); return smut(c, k, P, .6 * thi, np.maximum(thk, .85 * sst(.66, .73, noise(P + 4, 26)) * sst(1.25, 1.0, y) * sd))   # and where he has brushed the filings off it, it is grey
    add('jerkin', jerkin, (-.37, .80 + dy, -.28), (.37, 1.58 + dy, .30), 2900, wT, jerkinp, h=.0060, res=1.15)
    # plain wings over the shoulders, where the sleeves of the doublet under it come out
    for s, x in (('L', 1), ('R', -1)):
        U = Limb(J['shoulder'] * [x, 1, 1], J['elbow'] * [x, 1, 1])
        def wing(P, U=U, x=x): t, r, th = U(P); up_ = np.cos(th - .25 * x); return smax(np.hypot((r - .108) * .80, np.maximum(np.abs(t * U.L + .004 - .34 * (r - .108)) - .012 * sst(-.6, .6, up_), 0)) - .0155, -9 + 0 * r, .001)
        def wingp(t, U=U): u, r, th = U(t['P']); k = value(t); return braid(tone(k + .01, 'sable'), k, u * U.L - .012, t, .0038)
        lo, hi = around([U.at(-.05)], .145); add('wing' + s, wing, lo, hi, 480, Wt(**{'Chest': .45, 'UpperArm_' + s: .55}), wingp, h=.0052)
    add('neck', lambda P: cap(P, J['neck'] + [0, -.05, -.004], K.H(0, -.055, -.012), .070, .064), *around([J['neck'] + [0, -.05, 0], K.H(0, -.05, 0)], .09), 240, Wt(Neck=1, Head=lambda P: sst(K.HC[1] - .12, K.HC[1] - .05, P[:, 1]), Chest=lambda P: sst(J['neck'][1], J['neck'][1] - .05, P[:, 1])), lambda t: tone(value(t) - .04, 'pale'), h=.006)
    # the ruff: many ells of white linen, starched and set with hot irons into a row of eights, lower in front so that he can see his work. It is the dearest thing he has on, and he has touched it
    NC, NF = py(0, 1.560, .004), 23; u_ = np.linspace(-.30, 1.30, 41)
    def ruff_(P):
        q = P - NC; a = np.arctan2(q[:, 0], q[:, 2]); b = np.abs(a); r = np.hypot(q[:, 0], q[:, 2]); sl = prof(b, [(0, -.50), (.55, -.40), (1.10, .08), (1.57, .30), (2.3, .36), (pi, .34)]); y = q[:, 1] - (r - .060) * sl; Re = prof(b, [(0, .192), (.8, .194), (1.57, .206), (pi, .202)]); return a, r, y, Re, prof(r, [(.058, .012), (.085, .021), (.13, .0275), (.20, .0300)])
    def ruff(P):
        a, r, y, Re, am = ruff_(P); la = 2 * pi * np.maximum(r, .05) / NF; x = (a / (2 * pi) * NF) % 1 * la; d = np.full(len(P), 9.); near = np.nonzero((np.abs(y) < am + .02) & (r < Re + .02) & (r > .035))[0]
        if len(near):
            X = np.stack([x[near], y[near]], 1); L, M = la[near], am[near]; B = .070 + .070 * sst(.07, .15, r[near]); pts = [np.stack([L * u - B * L * np.sin(4 * pi * u), M * np.sin(2 * pi * u) * (1 + .06 * np.cos(4 * pi * u))], 1) for u in u_]; e = np.full(len(near), 9.)
            for p_, n_ in zip(pts[:-1], pts[1:]): D = n_ - p_; w = np.clip(np.einsum('ij,ij->i', X - p_, D) / np.einsum('ij,ij->i', D, D), 0, 1)[:, None]; e = np.minimum(e, np.linalg.norm(X - p_ - w * D, axis=1))
            d[near] = e
        far = np.hypot(np.maximum(np.abs(y) - am, 0), np.maximum(r - Re, 0)); d = np.where(d > 8, far + .004, d); d = d - .0036 - .0011 * np.exp(-((r - Re + .003) / .004) ** 2); d = np.minimum(d, np.hypot(np.maximum(np.abs(y) - .016, 0), r - .064) - .0065)   # and the band it is gathered into
        return smax(smax(d, r - Re, .003), .052 - r, .003)
    def ruffp(t):
        P = t['P']; a, r, y, Re, am = ruff_(P); k = value(t); k = k + .12 - .30 * sst(.13, .065, r); c = tone(k, 'holland'); c = mix(c, tone(k - .14, 'holland'), .7 * sst(.0016, .0006, np.abs(Re - r - .0085))); N, N2 = noise(P, 120), noise(P, 190); gr = np.zeros(len(P))   # a hem along its edge
        for aa, rr, s_ in ((-.50, .168, .015), (-.64, .174, .016), (-.78, .170, .014), (.42, .172, .013), (.95, .176, .012), (-1.9, .182, .015), (-2.04, .184, .014)): gr = np.maximum(gr, sst(1.25, .75, np.hypot((a - aa) * r / s_, (r - rr) / (s_ * 1.5)) + 1.2 * (N - .5)))   # where he has straightened it
        return smut(c, k, P, .80 * gr + .30 * sst(.62, .80, noise(P, 14)), .74 * gr * sst(.42, .58, N2))
    add('ruff', ruff, NC - [.23, .15, .22], NC + [.23, .125, .23], 5000, Wt(Chest=.75, Neck=.25), ruffp, h=(.0042, .0040, .0042), res=1.5)

# ---------------------------------------------------------------- the apron
WAIST, HEM = 1.030, .520
def apron(K):
    J, add, Wt, value, metal, dy, py, sec, trunk = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec, K.trunk
    HOLES = ((-.170, HEM + .012, .030), (-.212, HEM + .004, .020), (.118, HEM + .010, .026))   # burnt out of the hem: how far round, how high, how wide
    def at(P):
        "how far round him from the middle of the front, and how high, both in metres; and where the apron lies"
        th, r = sec(P); y = P[:, 1] - dy; v = np.clip((WAIST - y) / (WAIST - HEM), 0, 1.1); sk = prof(y, [(HEM - .03, .288), (.60, .278), (.75, .268), (.90, .252), (1.0, .224), (1.06, .208)]) + .036 * np.sin(th) ** 2 * sst(.02, .35, v); fo = (.021 * np.cos(th * 5.2 + .5) + .010 * np.sin(th * 9.5 + 1.1)) * v ** .8
        up_ = K.R(th, y) + .020 - .010 * np.exp(-((y - WAIST) / .026) ** 2); R = np.where(y > WAIST, up_, smax(up_ * 1., sk + fo, .03) * sst(.0, .10, v) + up_ * sst(.10, .0, v)); return th * .25, y, r, th, v, R
    def edge(P, a=None, holes=True):
        "how far outside its edge: less than 0 on the apron"
        u, y, r, th, v, R = a or at(P); bib = np.maximum(np.abs(P[:, 0]) - prof(y, [(1.02, .180), (1.10, .152), (1.20, .126), (1.30, .106), (1.36, .100)]), -P[:, 2] * 4); sk = (np.abs(th) - prof(y, [(HEM, 1.10), (.75, 1.26), (1.0, 1.52), (1.06, 1.56)])) * r; s = sst(1.015, 1.065, y)
        top = 1.352 - .16 * np.maximum(.085 - np.abs(P[:, 0]), 0); hm = HEM + .010 * np.sin(th * 7 + 1) + .006 * np.sin(th * 17) + .05 * np.maximum(np.abs(th) - .9, 0) ** 2; e = smax(bib * s + sk * (1 - s), np.maximum(y - top, hm - y), .025)
        for a_, b_, c_ in HOLES * holes: e = smax(e, c_ * (1 + .25 * np.sin(5 * np.arctan2(y - b_, u - a_) + a_ * 90)) - np.hypot(u - a_, y - b_), .006)
        return e
    PC, PW, PH = (.0, 1.222), .076, .056   # the pocket on the bib
    def pocket(P, y): return smax(np.abs(P[:, 0] - PC[0]) - PW + .10 * np.maximum(PC[1] - y, 0), np.abs(y - PC[1]) - PH, .022)
    PAT = (.112, .655, .046, .050, .12)   # the patch: where, how wide and high, how crooked
    def patch(u, y): a, b = u - PAT[0], y - PAT[1]; c, s = np.cos(PAT[4]), np.sin(PAT[4]); return smax(np.abs(a * c - b * s) - PAT[2], np.abs(a * s + b * c) - PAT[3], .010)
    def hide(P):
        a = at(P); u, y, r, th, v, R = a; e = edge(P, a, False); pk = pocket(P, y) + 9 * (P[:, 2] < 0); pt = patch(u, y); wr = .0032 * np.sin(u * 60 + 9 * np.sin(y * 9)) * np.exp(-((y - .95) / .06) ** 2); cr = .0030 * np.exp(-((y - 1.155 - .25 * u * u) / .007) ** 2) + .0026 * np.exp(-((y - .705 + .3 * u * u) / .008) ** 2)
        o = .0035 * np.exp(-((e + .010) / .006) ** 2) + .0100 * sst(.002, -.003, pk) + .0025 * np.exp(-((pk + .006) / .004) ** 2) + .0050 * sst(.002, -.002, pt) - cr + wr; q = (r - R) * .76; d = np.maximum(q - o - .0075, -q - .0075 - .024 * sst(.0, -.07, e) * sst(.10, .25, v)); return smax(d, edge(P, a) * .86, .005)
    K.hide = hide; K.under = lambda P: (lambda a: smax(edge(P, a) + .010, a[5] - .004 - a[2], .002))(at(P))   # where the apron covers what is on him
    def apronp(t):
        P = t['P']; a = at(P); u, y, r, th, v, R = a; e = edge(P, a, False); pk = pocket(P, y) + 9 * (P[:, 2] < 0); pt = patch(u, y); k = value(t); N1, N3, N8, N25 = noise(P, 11), noise(P, 30), noise(P, 85), noise(P, 260); rough = .55 * (N8 - .5) + .45 * (N25 - .5); inn = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2] < -.02 * r) * (y < 1.0)
        k = k + .05 + .11 * sst(1.05, .55, y); c = dull(tone(k - .015, 'tan'), .22); c = shade(c, [1.10, 1.06, .98], .5 * np.exp(-((u / .11) ** 2 + ((y - 1.13) / .10) ** 2)))   # rubbed pale over the belly
        c = mix(c, dull(tone(k - .12, 'walnut') * [1., .94, .9], .22), .80 * sst(.0015, -.0015, pt)); st = lambda d, at_, f: sst(.0026, .0014, np.abs(d + at_)) * (f > -.25)
        sew = np.maximum(st(e, .0165, np.sin((u + y) * 560)) * (y > HEM + .03), np.maximum(st(pk, .0095, np.sin((P[:, 0] + y) * 620)), st(pt, .0080, np.sin((u - y) * 520)))); c = shade(c, [.52, .42, .42], .75 * (np.exp(-((e + .0235) / .0035) ** 2) + np.exp(-((pk - .0025) / .0035) ** 2) + np.exp(-((pt - .0025) / .003) ** 2)).clip(0, 1)); c = mix(c, tone(k + .26, 'tan'), .9 * sew)
        y0 = y; y = np.where(y < 1.03, .40 + (y - HEM) * 1.235, 1.03 + (y - 1.03) * 1.24)   # the marks were laid out on a longer apron
        # ---- what has happened to it. thin: soaked in and brown; thick: lying on top, black and shining
        low = sst(1.0, .42, y); blot = lambda a_, b_, w, h_, soft=.35: sst(1. + soft * .5, 1. - soft * .5, np.hypot((u - a_) / w, (y - b_) / h_) + 1.1 * rough + .9 * (N3 - .5)); thin = .84 * sst(.42, .62, N1 * .55 + N3 * .45 + .12 * low) + .16 * low + .10; thick = np.zeros(len(u))
        for a_, b_, w, h_ in ((.010, 1.090, .125, .085), (-.150, .800, .085, .190), (.100, .770, .105, .150), (-.030, .930, .110, .070), (-.100, .520, .110, .080), (.190, .560, .080, .120)): thin = np.maximum(thin, .85 * blot(a_, b_, w, h_, .7))
        for a_, b_, w, h_ in ((.030, 1.100, .078, .040), (-.045, .955, .048, .030), (.055, .455, .060, .030), (-.215, .610, .030, .050), (.215, .720, .028, .046), (-.088, 1.190, .020, .014), (.098, 1.330, .013, .018), (-.190, .890, .040, .070), (.205, .900, .026, .060), (-.020, .560, .075, .034), (-.150, .480, .050, .040), (.120, .575, .030, .046), (.075, 1.000, .050, .022)): thick = np.maximum(thick, .97 * blot(a_, b_, w, h_, .22))   # where he rests the barrel, and where the brush has dripped
        def wipe(a_, b_, w, n, gap, thick, thin):   # a hand drawn down it
            o, x, s = streaks(u, y, a_, b_, w, n, gap); L = np.hypot(a_[0] - b_[0], a_[1] - b_[1]); q = np.clip(s / L, 0, 1); brk = sst(.44, .58, noise(np.stack([x * 300, s * 20, 0 * x], 1), 1.) * .8 + .2 * N25 + .40 * (1 - q) - .05); hw = n * gap / 2; palm = sst(1.12, .92, np.hypot(x / (hw * 1.02), (s + .012) / (hw * .72)) + .7 * rough); return np.maximum(thick, .97 * np.maximum(o * brk, palm)), np.maximum(thin, .95 * sst(hw * 1.3, hw * .8, np.abs(x) + .05 * rough) * sst(-.03, .01, s) * sst(1.15, .5, q))
        thick, thin = wipe((-.095, .925), (-.205, .640), .0150, 4, .0255, thick, thin); thick, thin = wipe((.165, .650), (.235, .470), .0125, 4, .0215, thick, thin); thick, thin = wipe((.050, 1.215), (.135, 1.130), .0095, 3, .0180, thick, thin); thick, thin = wipe((-.010, .690), (-.045, .520), .0110, 3, .0200, thick, thin)
        h = handprint(u, y0, (.082, .862), .104, -.30) + .004 * rough; thin = np.maximum(thin, .6 * sst(-.014, .004, h)); thick = np.maximum(thick * sst(.004, -.014, h), .96 * sst(-.0012, .0016, h) * sst(.20, .34, N8 * .6 + N25 * .4))   # and the whole print of one
        for a_, b_, l in ((-.056, 1.222, .060), (-.034, 1.222, .100), (.014, 1.222, .045), (-.060, .935, .13), (-.032, .930, .07), (.070, .440, .03), (.222, .690, .09)): dr = np.hypot(u - a_ - .003 * np.sin(y * 70 + a_ * 99), np.maximum(np.maximum(y - b_, b_ - l - y), 0)); ew = .0044 + .0036 * np.exp(-((y - b_ + l) / .010) ** 2); thick = np.maximum(thick, .97 * sst(ew * 1.05, ew * .75, dr))   # drips
        thick = np.maximum(thick, .95 * sst(.800, .822, noise(P + 2, 75)) * sst(.40, .55, noise(P + 8, 9))); c = smut(c, k, P, thin, thick)   # and spatter
        burn = np.zeros(len(u))
        for a_, b_, c_ in HOLES + ((-.060, .590, .008), (.190, .850, .006), (-.150, 1.000, .005), (.018, .560, .010), (.040, .640, .007), (-.190, .600, .012), (-.170, .578, .008)): burn = np.maximum(burn, sst(c_ * 2.1 + .006, c_ * .9, np.hypot(u - a_, y0 - b_) + .012 * rough))
        burn = np.maximum(burn, .85 * sst(.030, .004, -e + .022 * (N3 - .5) + .010 * rough) * (y0 < HEM + .12)); c = shade(c, [.62, .36, .26], np.clip(burn * 1.6, 0, 1)); c = mix(c, tone(k * .5, 'grease') * [1.2, 1, 1], sst(.45, .9, burn)); return np.where(inn[:, None], tone(.5 * k - .05, 'tan') * .8, c)
    half = lambda P: sst(-.060, .060, P[:, 0]); sk = lambda P: sst(.015, .15, at(P)[4]); tip = lambda P: sst(.64, 1.0, at(P)[4])
    wA = Wt(Hips=lambda P: sst(1.10 + dy, .98 + dy, P[:, 1]) * (1 - sk(P)), Spine=lambda P: sst(.98 + dy, 1.10 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]), Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]), ApronL=lambda P: half(P) * sk(P) * (1 - tip(P)), ApronR=lambda P: (1 - half(P)) * sk(P) * (1 - tip(P)), ApronLT=lambda P: half(P) * tip(P), ApronRT=lambda P: (1 - half(P)) * tip(P))
    add('apron', hide, (-.34, HEM + dy - .03, -.14), (.34, 1.37 + dy, .32), 3200, wA, apronp, h=.0060, res=1.35, stuff=dict(walnut='leather'))
    # ------------------------------------------------------------ what holds it up: two pewter buttons of the jerkin through tabs of leather at its corners
    def outer(P): return np.minimum(trunk(P) - .012, hide(P))
    def onto(x, y, out=0., back=False, f=outer):
        z = np.linspace(.42, 0, 340) * (-1 if back else 1); d = f(np.stack([0 * z + x, 0 * z + y, z], 1)); i = int(np.argmax(d < out)); return A([x, y, z[i] if d[i] < out else 0.])
    K.onto = onto; K.outer = outer
    BT = [onto(.086 * x, 1.336 + dy, .004) for x in (1, -1)] + [onto(.0, y + dy, -.002) for y in (1.370, 1.397, 1.424, 1.451)]
    def buttons(P): return np.min([np.minimum(ell(P, b, (r, r, r * .75)), ell(P, b + [0, 0, r * .5], (r * .5, r * .5, r * .6))) for b, r in zip(BT, (.0135, .0135, .0086, .0086, .0086, .0086))], 0)
    add('buttons', buttons, *around(BT, .022), 440, Wt(Chest=1), lambda t, m=metal('steel', k0=.06): m(t) if NOW['skin'] is not None and NOW['skin'].feel else m(t) * [1.02, .95, .86], h=.0032)
    # ------------------------------------------------------------ his belt, over the apron: a hand's breadth of black leather with a brass buckle
    def bl(P): th, r = sec(P); return th, r, P[:, 1] - WAIST - dy + .006 * np.cos(th)
    def Rb(th): return K.R(th, WAIST + 0 * th) + .0265 - .004 * (np.cos(th) < -.1)
    TB = .16   # how far round the buckle is
    def belt(P):
        th, r, y = bl(P); u = (th - TB) * r; d = smax((np.abs((r - Rb(th)) * .82) - .0062), np.abs(y) - .0230, .003) - .0012 * np.exp(-((np.abs(y) - .0185) / .003) ** 2); e = smax((np.abs((r - Rb(th) - .0095) * .82) - .0052), np.maximum(np.abs(y) - .0215, np.maximum(.012 - u, u - .092 + .5 * y * y / .02)), .003)   # the end comes through the buckle and over
        bu = np.maximum(np.abs(u) - .0235, np.abs(y) - .0330); bu = smax(smax(bu, -np.maximum(np.abs(u) - .0140, np.abs(y) - .0235), .003), np.abs((r - Rb(th) - .0120) * .9) - .0062, .003); to = smax(np.hypot(y, (r - Rb(th) - .0175) * .9) - .0040, np.abs(u - .006) - .0200, .002); lo_ = smax(smax(np.abs(u - .060) - .0065, np.abs(y) - .0265, .002), np.abs((r - Rb(th) - .0120) * .9) - .0075, .003); return np.min([d, np.where(np.cos(th) > 0, e, 9.), np.where(np.cos(th) > 0, np.minimum(bu, to), 9.), np.where(np.cos(th) > 0, lo_, 9.)], 0)
    def beltp(t):
        P = t['P']; th, r, y = bl(P); u = (th - TB) * r; k = value(t); c = dull(tone(k + .03, 'hat'), .10); c = mix(c, tone(k + .30, 'tan'), .75 * sst(.0016, .0007, np.abs(np.abs(y) - .0165)) * (np.sin(th * r * 560) > -.3)); ho = np.hypot(((u + .0) / .024 % 1 - .5) * .024, y); c = mix(c, tone(0 * k + .05, 'hat'), sst(.0036, .0026, ho) * (u > .095) * (u < .20))
        br = (np.cos(th) > 0) * (r > Rb(th) + .0068) * ((np.abs(u) < .0245) | (np.abs(y) < .0045) * (np.abs(u - .006) < .021)) * ~((np.abs(u) < .0135) * (np.abs(y) < .0230) * (np.abs(y) > .0046)); c = mix(c, metal('gold', k0=.0)(t), br * 1.); return smut(c, k, P, .4 * sst(.5, .75, noise(P, 21)), .8 * sst(.66, .74, noise(P + 2, 30)) * (P[:, 2] > .05))
    add('belt', belt, (-.27, WAIST + dy - .05, -.25), (.27, WAIST + dy + .05, .28), 900, Wt(Hips=.65, Spine=.35), beltp, h=(.0046, .0040, .0046), res=1.2)
    # ------------------------------------------------------------ and his purse on it, behind his right hip, where he can feel it with his elbow
    k0 = onto(-.128, WAIST + dy - .004, .0005, True, belt); pn_ = nrm(A([k0[0] * .9, 0, k0[2] / F])); px = np.cross(A([0, 1., 0]), pn_); K.purse = k0
    def uq(P): q = P - k0; return q @ px, q[:, 1], q @ pn_
    def purse(P):
        x, y, z = uq(P); z0 = z; z = z - .020 - .16 * np.maximum(-y - .03, 0); hw = prof(y, [(-.190, .030), (-.172, .056), (-.13, .066), (-.085, .058), (-.060, .040), (-.050, .034), (-.036, .042), (-.022, .040)]); hz = prof(y, [(-.190, .014), (-.165, .032), (-.12, .038), (-.085, .030), (-.060, .0175), (-.050, .015), (-.036, .018), (-.022, .016)]); a = np.arctan2(x / hw, z / hz); f = .05 * np.sin(a * 9) * sst(-.14, -.06, y)
        d = ((np.abs(x / hw) ** 2.3 + np.abs(z / hz) ** 2.3) ** (1 / 2.3) - 1 - f) * np.minimum(hw, hz) * .85; d = smax(d, np.maximum(-.190 - y, y + .022), .008); d = np.minimum(d, smax(np.hypot(np.maximum(np.abs(x) - .018, 0), np.hypot(np.maximum(np.abs(y + .050) - .002, 0), np.maximum(np.abs(z) - .006, 0))) - .0150, -9. + 0 * x, .001))   # drawn shut with a thong
        for sx in (-1, 1): d = np.min([d, cap(np.stack([x, y, z], 1), (sx * .014, -.050, .016), (sx * .020, -.098, .037), .0032, .0032), ell(np.stack([x, y, z], 1), (sx * .020, -.100, .040), (.0075, .0085, .0075)), smax(np.hypot(x - sx * .020, z - .0415) - .0066 - .08 * np.maximum(-.104 - y, 0), np.maximum(y + .104, -.136 - y), .002)], 0)
        return np.min([d] + [smax(np.abs(x - sx * .024) - .0075, np.hypot(np.maximum(np.abs(y + .008) - .030, 0), z0 - .004 - .22 * np.maximum(-.018 - y, 0)) - .0066, .003) for sx in (-1, 1)], 0)
    def pursep(t):
        x, y, z = uq(t['P']); P = t['P']; k = value(t) + .02; z = z - .020 - .16 * np.maximum(-y - .03, 0); c = dull(tone(k - .03, 'tan') * [.92, .84, .80], .12); c = mix(c, tone(k + .16, 'tan'), .8 * (np.min([np.abs(np.abs(x) - .014 - .125 * (-.05 - y)), 0 * x + 9], 0) < .0036) * (y > -.100) * (y < -.046) * (z > .018 + .42 * (-.05 - y) - .002))
        tas = (np.min([np.hypot(x - sx * .020, z - .0415) for sx in (-1, 1)], 0) < .0105) * (y < -.094) * (y > -.138) * (z > .0375); c = mix(c, tone(k + .10 + .10 * np.sin(x * 2400), 'tan'), tas * 1.); c = mix(c, tone(k - .22, 'tan'), .8 * sst(.0050, .0030, np.abs(y + .050))); se = np.abs(np.abs(x) - prof(y, [(-.190, .030), (-.172, .056), (-.13, .066), (-.085, .058), (-.060, .040)]) + .010) + 9 * (y > -.075); c = mix(c, tone(k + .28, 'tan'), .8 * sst(.0016, .0007, se) * (np.sin(y * 620) > -.3)); return smut(c, k, P, .5 * sst(.52, .76, noise(P, 18)), .8 * sst(.64, .72, noise(P + 7, 30)))
    lo, hi = around([k0, k0 + pn_ * .03 - [0, .19, 0]], .085); add('purse', purse, lo, hi, 900, Wt(Purse=lambda P: sst(.0, -.05, P[:, 1] - k0[1]) + 1e-3, Hips=lambda P: sst(-.05, .0, P[:, 1] - k0[1])), pursep, h=.0044, res=1.1)

# ---------------------------------------------------------------- what he carries: tools in the pocket of the bib, the key of his turrets, a handkerchief, and the grease itself
def belongings(K):
    J, add, Wt, value, metal, dy, py, onto = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.onto; brass, steel = metal('gold', k0=.0), metal('steel', k0=-.06)
    p0 = onto(0, 1.278 + dy, 0.); n = nrm(A([0, -.10, 1.])); up = nrm(A([0, 1., .10])); q_ = lambda P: np.stack([P[:, 0], (P - p0) @ up, (P - p0) @ n], 1)   # across, up out of the pocket, away from him
    def tools(P):   # brass dividers, a turnscrew, a file, and a folded drawing
        q = q_(P); x, y, z = q.T; d = np.minimum(cap(q, (.030, -.03, .012), (.041, .042, .014), .0060, .0070), cap(q, (.056, -.03, .012), (.045, .042, .014), .0060, .0070)); d = np.minimum(d, smax(np.hypot(x - .043, y - .050) - .0150, np.abs(z - .014) - .0085, .004)); d = np.minimum(d, cap(q, (.043, .062, .014), (.043, .080, .014), .0052))
        h = cap(q, (-.008, -.03, .013), (-.008, .014, .013), .0048); h = np.minimum(h, (np.hypot(x + .008, z - .013) - prof(y, [(.010, .006), (.018, .0125), (.040, .0105), (.060, .0150), (.072, .0120), (.078, .002)])) * .8); h = smax(h, y - .080, .004); d = np.minimum(d, h)
        pa = np.min([smax(smax(np.abs(x + .047 - .3 * (y - .02) * s - .004 * s) - .0165, np.abs(z - .006 - .007 * i) - .0024, .002), y - .040 + .012 * i + .25 * s * (x + .047), .002) for i, s in ((0, 1), (1, -1))], 0); return np.minimum(smax(np.minimum(d, pa), -.012 - y, .001), mouth(q))
    def mouth(q): x, y, z = q.T; return smax(smax(np.abs(x) - .067, np.abs(y + .020) - .021, .006), np.maximum((z - .0255 - .60 * y) * .86, -.012 - z), .005)   # the pocket gapes open where they stand in it
    def toolsp(t):
        q = q_(t['P']); x, y, z = q.T; k = value(t) + .04; c = brass(t); c = mix(c, steel(t), sst(.020, .016, x) * 1.); w = (np.abs(x + .008) < .018) * (y > .011); c = mix(c, tone(k, 'walnut'), w * 1.); c = mix(c, brass(t), (np.abs(x + .008) < .018) * (np.abs(y - .0165) < .004) * 1.); pa = (x < -.027) * 1.; c = mix(c, tone(k + .06, 'shirt'), pa); le = mouth(q) < .0012; le = le * (z > -.02) * 1.; c = mix(c, mix(tone(k + .02, 'tan'), tone(k + .26, 'tan'), .8 * sst(.0022, .0012, np.abs(y + .0085)) * (np.sin(x * 620) > -.2)), le)
        ln = np.minimum(np.abs(((y * 110) % 1) - .5) / 110, np.abs(np.hypot(x + .050, y - .012) - .010)); return mix(c, tone(k - .25, 'murrey'), .7 * pa * (1 - le) * sst(.0016, .0008, ln) * (z > .010))
    add('tools', tools, p0 + [-.075, -.05, -.03], p0 + [.075, .10, .05], 900, Wt(Chest=1), toolsp, h=.0034, res=1.35)
    # the key that winds a turret's spring, as on kalthoff_turret.py, hung from the belt at his right hip on a strap
    h0 = py(-.232, 1.030, .052); H_ = Limb(h0, h0 + A([-.100, -.212, .060]), (-.35, 0, .94))
    def hk_(P): q = P - h0; return q @ H_.x, q @ H_.y, q @ H_.z
    def key(P):
        x, y, z = hk_(P); bw = np.hypot(np.hypot(np.abs(x) - .0300, (y - .070) * 1.15) - .0210, z * 1.1) - .0075; d = blend(.008, bw, ell(np.stack([x, y, z], 1), (0, .072, 0), (.014, .016, .0105))); st = np.hypot(x, z) - prof(y, [(.075, .0085), (.100, .0085), (.103, .0125), (.112, .0125), (.115, .0078), (.190, .0078), (.194, .0120), (.240, .0120)]) * np.where(y > .192, poly(np.arctan2(x, z), 4, 1.), 1.); d = np.minimum(d, smax(st, np.maximum(.07 - y, y - .238), .003))
        ri = smax(np.hypot(np.maximum(np.abs(x) - .0075, 0), np.abs(z) * 1.2) - .0036, np.maximum(-.012 - y, y - .078), .003); return np.min([d, ri, cap(P, h0 - H_.y * .006, h0 + [.026, .012, -.012], .0068), ring(P, h0 + H_.y * .062, H_.x, .0155, .0042, 1.5)], 0)
    def keyp(t): x, y, z = hk_(t['P']); k = value(t); c = smut(brass(t), k, t['P'], .6 * sst(.5, .75, noise(t['P'], 30)), .8 * sst(.64, .72, noise(t['P'] + 3, 28))); rb = (y < .050) | ((np.abs(x) < .012) & (np.abs(z) < .0052) & (y < .060)) | (np.linalg.norm(t['P'] - h0 - H_.y * .062, axis=1) < .0135); return mix(c, tone(k - .02, 'walnut'), rb * 1.)
    lo, hi = around([H_.at(-.08), H_.at(1.02)], .065); add('key', key, lo, hi, 800, Wt(WindingKey=1), keyp, h=.0038, res=1.1)
    # his handkerchief, plain linen with a hem, tucked into the belt on the left. It was clean this morning
    r0 = onto(.188, 1.042 + dy, .020); rn = nrm(A([r0[0], 0, r0[2] / F])); rx = np.cross(A([0, 1., 0]), rn)
    def rq(P): q = P - r0; return q @ rx, -q[:, 1], q @ rn
    def rag(P): x, y, z = rq(P); w = prof(y, [(-.040, .040), (.0, .028), (.04, .044), (.12, .070), (.25, .080)]); f = .0085 * np.sin(x * 105 + 1.2 + 4 * y) * sst(.0, .09, y); return smax(np.abs(K.outer(P) - prof(y, [(-.04, .026), (.03, .027), (.07, .016)]) - f) * .78 - .0056, np.maximum(np.maximum(np.abs(x + .010 * np.sin(y * 20)) - w, tip_(x, y)), -.042 - .012 * np.sin(x * 95 + .8) - y), .005)
    def tip_(x, y): return (y - .215 + .95 * np.abs(x + .012) - .002 * np.sin(x * 90)) * .72
    def ragp(t):
        x, y, z = rq(t['P']); P = t['P']; k = value(t) + .04; c = tone(k, 'holland'); e = -tip_(x, y); c = mix(c, tone(k - .22, 'holland'), .75 * sst(.0019, .0009, np.abs(e - .011)))
        N, N2 = noise(P, 30), noise(P, 110); o, sx, sl = streaks(x, y, (.030, .050), (-.012, .172), .0105, 4, .0205); brk = sst(.36, .52, noise(np.stack([sx * 300, sl * 20, 0 * sx], 1), 1.) * .8 + .2 * N2 + .35 * (1 - np.clip(sl / .13, 0, 1)) - .05); th_ = .75 * sst(1.35, .6, np.hypot((x - .010) / .060, (y - .105) / .085) + .9 * (N - .5)); return smut(c, k, P, th_, .94 * np.maximum(o * brk, sst(1.05, .85, np.hypot((x - .026) / .040, (y - .046) / .016) + .7 * (N2 - .5))))   # black where he wiped his fingers on it
    lo, hi = around([r0 + [0, .03, 0], r0 - [0, .20, 0]], .115); add('kerchief', rag, lo, hi, 760, Wt(Kerchief=lambda P: sst(.0, .05, rq(P)[1]), Hips=lambda P: sst(.05, .0, rq(P)[1])), ragp, h=.0050, res=1.2)
    # where the grease comes from: a brass pot of it with the brush still in, run over at the lip
    g0 = py(.294, .955, -.066)
    def pq(P): q = P - g0; return np.hypot(q[:, 0], q[:, 2]), q[:, 1], np.arctan2(q[:, 0], q[:, 2]), q
    def pot(P):
        r, y, a, q = pq(P); d = smax(r - prof(y, [(-.062, .036), (-.045, .050), (-.010, .056), (.022, .047), (.034, .043), (.042, .049)]), np.maximum(-.064 - y, y - .043), .006); d = smax(d, -np.maximum(r - .037, .026 - y), .003); d = np.minimum(d, ell(P, g0 + [0, .020, 0], (.040, .016, .040))); d = np.minimum(d, ring(P, g0 + [-.012, .060, 0], (.3, 0, 1.), .046, .0048))
        d = np.minimum(d, cap(q, (.006, .02, .004), (.030, .105, .020), .0085, .0070)); return np.min([d, ell(q, (.032, .112, .0215), (.010, .012, .010)), cap(P, g0 + [-.044, .048, .010], g0 + [-.112, .068, .020], .0080)], 0)   # and a hook over the sash
    def potp(t): r, y, a, q = pq(t['P']); P = t['P']; k = value(t); c = brass(t); c = shade(c, [.5, .36, .36], np.exp(-((y - .030) / .004) ** 2)); run = .038 - (.055 * np.maximum(np.sin(a * 3 + 1), 0) ** 2 + .020 * np.maximum(np.sin(a * 7), 0)); g = np.maximum(sst(-.002, .003, y - run) * (y < .050) * (r > .034), (r < .042) * (y > .012) * (y < .046)) * 1.; br = (np.linalg.norm(q - A([.018, .068, .012]), axis=1) < .052) * (y > .046) * (r < .05); c = mix(c, tone(k + .04, 'wood'), br * 1.); return smut(c, k, P, 0, g * ~br)
    lo, hi = g0 - [.125, .075, .075], g0 + [.075, .14, .075]; add('pot', pot, lo, hi, 760, Wt(Pot=1), potp, h=.0046)

# ---------------------------------------------------------------- head: a long face with high cheekbones, the beard trimmed to a point this morning, and hair cut short enough to keep out of the works
def head(K):
    J, HC, H, hk, add, Wt, value, metal, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal, K.up, K.py
    # in centimetres, as in face.py: high cheekbones, a narrow jaw, a long straight nose, heavy eyelids
    MOVE = {10: (0, 8.6, 4.2), 152: (0, -10.0, 5.5), 377: (1.5, -9.8, 5.0), 400: (2.75, -9.1, 3.8), 1: (0, -1.95, 8.55), 2: (0, -2.95, 6.1), 358: (1.45, -1.75, 4.8), 327: (1.08, -2.50, 5.45), 168: (0, 3.3, 5.5), 6: (0, 1.5, 7.35), 0: (0, -4.40, 6.1), 17: (0, -6.05, 5.85), 291: (2.35, -4.95, 4.25), 13: (0, -4.90, 5.7), 14: (0, -5.10, 5.7),
            397: (5.15, -6.5, -.1), 288: (6.05, -4.5, -1.8), 365: (4.25, -8.0, 1.4), 454: (6.9, .7, -2.4), 356: (7.0, 2.5, -2.0), 345: (6.5, .75, 2.3), 362: (1.80, 2.15, 3.7), 263: (5.25, 2.80, 2.6), 386: (3.45, 3.10, 4.2), 374: (3.5, 1.85, 3.85), 285: (1.25, 3.9, 5.6), 334: (4.2, 5.5, 4.7), 300: (6.2, 4.8, 2.7), 425: (3.7, -3.4, 2.5)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.8), (7.3, 9.4, 9.0)), ell(X, (0, -3.6, -.6), (5.0, 4.8, 4.6)))
    FC = Face(H(0, .004, .052), .0116 * hk, MOVE, crown); cm, sm = FC.cm, .0116 * hk; at_ = lambda x, y, out=0.: A([x, y, FC.surface(x, y) + out]); K.FC = FC
    LID = ringed(A([(1.76, 2.06), (2.25, 2.44), (3.00, 2.68), (3.80, 2.76), (4.60, 2.72), (5.25, 2.58), (4.60, 2.12), (3.85, 1.82), (3.05, 1.76), (2.25, 1.86)]), 90); BALL, RB = A([3.42, 2.38, 2.20]), 1.86
    part = lambda x: prof(x, [(0, -5.00), (.8, -4.95), (1.7, -5.06), (2.4, -5.00)]); bow = lambda x: prof(x, [(0, -4.52), (.5, -4.40), (1.3, -4.66), (2.4, -5.00)]); low = lambda x: prof(x, [(0, -5.95), (.8, -5.88), (1.6, -5.52), (2.4, -5.00)]); FOLD = curve([(1.9, -1.8, 0), (2.5, -3.1, 0), (2.85, -4.3, 0), (2.8, -5.3, 0)], 20)
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1))
    def skull(q):
        X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 7.5) & (X[:, 1] > -9.9); e = X[near]; f = d[near]
        f = blend(.5, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .22))); f = blend(.9, f, cap(e, (1.3, 4.05, 5.30), (4.6, 5.00, 3.95), .62, .42)); ins = inside(e[:, :2], LID); f = f + .10 * np.exp(-((ins + .62) / .13) ** 2) * (e[:, 1] > 2.4) * (e[:, 2] > 1.5) + .05 * np.exp(-((ins + .75) / .18) ** 2) * (e[:, 1] < 2.0) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f)
        f = blend(.35, f, cap(e, (0, -4.70, 5.62), (1.7, -4.95, 4.82), .42, .18), cap(e, (0, -5.48, 5.55), (1.5, -5.34, 4.82), .52, .22)); f = f + .13 * np.exp(-((e[:, 1] - part(e[:, 0])) / .12) ** 2) * sst(2.5, 1.9, e[:, 0]) * (e[:, 2] > 2.5); T, g = two(e, FOLD); f = f + .10 * np.exp(-(g / .30) ** 2) * np.sin(pi * np.clip(T * .9 + .1, 0, 1))
        f = blend(.6, f, ell(e, (.0, -9.1, 5.2), (1.35, .90, 1.0))); f = blend(.35, f, ell(e, (1.02, -1.95, 5.5), (.56, .52, .74))); f = smax(f, -ell(e, (.60, -2.56, 5.85), (.32, .22, .60)), .12); d[near] = f; return d
    def facep(t):
        P = t['P']; q = cm(P); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.3, 2., z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); k = .46 + .86 * (k - .46) + .085; c = tone(k, 'pale'); m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2)
        c = m(c, [1.04, .72, .70], fr * (.50 * spot(4.7, -.6, 1.5, 1.1) + .22 * spot(0, -1.8, 1.1, 1.1))); c = m(c, [1.06, 1.05, 1.03], .5 * fr * spot(0, 6.0, 3.5, 1.5)); c = m(c, [.80, .68, .72], .60 * fr * spot(4.4, -3.9, 1.3, 1.9))   # red from the forge, and hollow under the cheekbones
        c = m(c, [.66, .46, .56], fr * (.62 * spot(3.5, 3.35, 2.1, .70) + .40 * spot(1.5, 2.6, .75, 1.3))); c = m(c, [.72, .54, .60], .45 * fr * np.exp(-(((x - 3.4) / 1.6) ** 2 + ((y - .95 + .06 * (x - 3.4) ** 2) / .26) ** 2)))
        c = m(c, [.62, .40, .40], fr * (.50 * spot(0, -3.15, 1.0, .34) + .55 * drawn(np.hypot((x - 1.02) / .54, (y + 1.90) / .62) - 1, .18) * sst(1.1, 1.35, x) + .40 * spot(0, -6.55, 1.1, .28))); c = m(c, [.26, .13, .18], .85 * fr * np.exp(-(((x - .62) / .32) ** 2 + ((y + 2.56) / .17) ** 2)) * (z > 4.6)); T, g = two(np.stack([x, y], 1), FOLD); c = m(c, [.66, .44, .46], .42 * fr * drawn(g, .15) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)))
        c = m(c, [1.12, 1.14, 1.14], fr * (.6 * np.exp(-((sx - .10) / .24) ** 2) * sst(-1.9, -1.2, y) * sst(3.2, 2.2, y) + .8 * np.exp(-(((sx - .14) / .30) ** 2 + ((y + 1.5) / .28) ** 2)) + .55 * spot(5.0, 1.0, 1.0, .35)))
        mo = (z > 2.5) * sst(2.5, 2.25, x); up = mo * sst(-.05, .05, bow(x) - y) * sst(-.03, .03, y - part(x)); lo = mo * sst(-.07, .07, y - low(x)) * sst(-.03, .03, part(x) - y); lip = tone(k, 'pale'); c = mix(c, lip * [.76, .52, .50], .75 * up); c = mix(c, lip * [.92, .66, .62], .7 * lo); c = mix(c, A([.20, .06, .09]), .9 * mo * drawn(y - part(x), .075))
        i = inside(np.stack([x, y], 1), LID); eye = z > 1.2; top_ = sst(2.1, 2.38, y - .12 * (x - 3.4)); c = m(c, [.50, .30, .38], .8 * eye * drawn(i + .58, .11) * top_); c = mix(c, A([.15, .06, .09]), eye * top_ * sst(-.22, -.12, i)); c = m(c, [.56, .34, .38], .75 * eye * (1 - top_) * sst(-.16, -.05, i))
        rb = .18 * (sx < 0); yb = prof(x, [(1.0, 4.00), (2.6, 4.95), (4.3, 5.60), (6.4, 4.60)]) + rb * prof(x, [(1., 0), (4., 1.1), (6.4, .5)]); w_ = prof(x, [(1.0, .30), (1.8, .42), (4.0, .32), (6.4, .07)]); st = .5 + .5 * np.sin((x * 1.5 - (y - yb) * 2.0) * 7 + 3 * noise(P, 60)); w = sst(1.3, .6, np.abs(y - yb) / w_ + .30 * st) * sst(.8, 1.2, x) * sst(6.6, 6.1, x); c = mix(c, tone(k - .36 + .22 * st, 'sandy'), .90 * fr * w)   # one eyebrow a little higher than the other
        jaw = fr * sst(-2.6, -4.6, y + .28 * (6.5 - x)) * sst(-11., -9., y) * sst(.2, 1.2, np.hypot(x / 2.6, (y + 5.1) / 1.2)); c = mix(c, c * A([.80, .66, .56]), .55 * jaw * (.55 + .45 * sst(.35, .65, noise(P, 420))))   # shaved yesterday
        # he has scratched his cheek with the hand he had just used
        N = .5 * noise(P, 170) + .5 * noise(P, 480); gr = 0. * x; u, v = sx + 4.6, y + .9 - .34 * (sx + 4.6); gr = np.maximum(gr, .85 * sst(1.15, .55, np.abs(v) / .50 + 1.6 * (N - .5)) * sst(-1.5, -1.0, u) * sst(2.0, .2, u + 1.2 * (noise(P * [1, 5, 1], 60) - .5))); return smut(c, k, P, .75 * gr * fr, .70 * gr * fr)
    wH = Wt(Head=1); CUT = -2.6
    add('head', lambda P: (lambda q: smax(skull(q), CUT - q[:, 2], .06))(cm(P)) * sm, H(-.115, -.155, -.02), H(.115, .125, .175), 3000, wH, facep, h=.0026, res=2.9, squash=(1, 1, .45), soft=.0055)
    add('back', lambda P: smax(FC.raw(cm(P)) + .012, cm(P)[:, 2] - CUT - .9, .06) * sm, H(-.125, -.13, -.16), H(.125, .14, .045), 360, wH, facep, h=.0060, res=.7)
    for s, x in (('L', 1), ('R', -1)):
        ec = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.42, 2.34; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), LID); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.96, .92, .90]), (len(X), 1)); c = shade(c, [.93, .72, .70], .6 * sst(1.1, 1.7, np.abs(X - ix))); ir = mix(np.tile(hexc('4f7f78'), (len(X), 1)), hexc('c4ecd8'), sst(.25, -.6, Y - iy) * .9) * (1 + .16 * np.sin(a * 17) * sst(.35, .6, r))[:, None]
            c = mix(c, hexc('15242a'), sst(.84, .78, r)); c = mix(c, ir, sst(.74, .64, r)); c = glow(c, .8 * sst(.74, .64, r) * sst(.34, .44, r)); c = mix(c, A([.03, .03, .05]), sst(.38, .32, r)); c = c * (1 - .50 * sst(.50, .0, i) * sst(1.9, 2.5, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.20, .14, np.hypot(X - ix - .30 * x, Y - iy - .24)))
        add('eye' + s, lambda P, ec=ec: ell(P, ec, A([1, 1, 1.]) * RB * sm), ec - RB * sm * 1.1, ec + RB * sm * 1.1, 200, wH, eyep, h=.0022, res=2.4, stuff={'*': 'none'})
    # a full moustache brushed out to the sides and a beard trimmed to a point, which rests on the ruff
    WK = [curve([at_(.10, -3.62, .10), at_(1.1, -3.90, .30), at_(2.3, -4.45, .34), at_(3.3, -4.75, .40), at_(4.35, -4.45, .55)], 18) * [x, 1, 1] for x in (1, -1)]; BT = curve([at_(0, -6.05, -.30), at_(0, -7.4, .10), at_(0, -9.2, .35), A([0, -11.0, at_(0, -9.2)[2] + .55]), A([0, -12.9, at_(0, -9.2)[2] + .75])], 20)
    def beard(q):
        "how far outside the beard, and how far along it: wide as the mouth at the top, a point at the end"
        T, O, D = along(q, BT); e = np.einsum('ij,ij->i', O, nrm(np.cross(D, A([1., 0, 0])))); wx = prof(T, [(0, 1.25), (.10, 2.05), (.26, 2.95), (.45, 2.85), (.68, 1.95), (.88, 1.05), (1, .30)]); we = prof(T, [(0, .50), (.25, 1.05), (.5, 1.35), (.75, 1.10), (1, .25)]); a = np.arctan2(O[:, 0] / wx, e / we); st = np.sin(a * 9 + 1.5 * np.sin(T * 7) + np.sign(O[:, 0]) * T * 5); return (np.sqrt((O[:, 0] / wx) ** 2 + (e / we) ** 2 + (np.einsum('ij,ij->i', O, D) / .8) ** 2) - 1 - .055 * st * sst(.02, .25, T) - .030 * np.sin(a * 21 + T * 6)) * np.minimum(wx, we) * .8, T, st
    def whisk(P):
        q = cm(P); d, T, st = beard(q)
        for c in WK: T, O, D = along(q, c); a = np.arctan2(O[:, 1], O[:, 2]); r = prof(T, [(0, .34), (.25, .56), (.55, .58), (.80, .36), (1, .06)]); d = np.minimum(d, (np.sqrt((O * O).sum(1)) - r * (1 + .12 * np.sin(a * 5 + T * 9))) * .85)
        return d * sm
    def whiskp(t):
        P = t['P']; q = cm(P); k = value(t) - .02; d, T, st = beard(q); m = np.min([np.sqrt((along(q, c)[1] ** 2).sum(1)) for c in WK], 0) < .75; x = np.abs(q[:, 0]); f = noise(P * [1, .30, 1], 300) - .5; c = np.where(m[:, None], tone(k - .02 + .16 * np.sin(x * 5 + q[:, 1] * 17 + 2 * np.sin(x)) + .16 * f, 'sandy'), tone(k - .03 + .09 * st + .24 * f + .10 * sst(.3, 1., T), 'sandy')); return shade(c, [.62, .50, .46], .7 * sst(.5, .0, T) * ~m * sst(1.2, .4, x))
    lo, hi = np.vstack(WK + [BT - [2.6, 0, 1.5], BT + [2.6, 0, 1.6]]).min(0) - .5, np.vstack(WK + [BT - [2.6, 0, 1.5], BT + [2.6, 0, 1.6]]).max(0) + .5; add('whiskers', whisk, FC.m(lo), FC.m(hi), 1250, wH, whiskp, h=.0027, res=1.5)
    # ------------------------------------------------------------ his hair: sandy, brushed back from his face, over the ears and to the nape
    ph = lambda a, y: a * 11 + 1.3 * np.sin(y * .8 + 2.1 * np.sin(a * 3)) + .7 * y
    def hair(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); x, y, z = X.T; a = np.arctan2(q[:, 0], z + 3.6); b = np.abs(a); cl = np.sin(ph(a, y)); bot = prof(b, [(1.0, -4.6), (1.5, -5.1), (1.9, -5.6), (pi, -7.0)]) + (.30 * np.sin(a * 9 + .6) + .28 * cl) * sst(1.35, 1.7, b); fr = 1.10 - .30 * sst(3.6, 7.6, y) + .04 * np.sin(y * 1.3) + .20 * sst(-.5, -5.0, y); cover = np.minimum(np.minimum(8.0 - y, y - bot), (b - fr) * 7.5); th = prof(y, [(-7, 1.9), (-4.0, 2.2), (-1, 2.1), (2, 1.6), (7, .9)]); d = FC.raw(q) + .40 - th * np.sqrt(np.clip(cover / 1.5, 0, 1)) + (.9 - .62 * np.sqrt(np.clip(1 - cl * cl * .9, 0, 1))) * .36 + .08 * np.sin(a * 60 + y * 2)
        return smax(d, -cover - .1, .4) * .80 * sm
    def hairp(t): q = cm(t['P']); a = np.arctan2(q[:, 0], q[:, 2] + 3.6); k = value(t) - .06; st = np.sin(a * 60 + q[:, 1] * 2 + 4 * noise(t['P'], 40)) * .5 + noise(t['P'] * [1, .35, 1], 260) - .5; return tone(k + .10 * st + .07 * np.sin(ph(a, q[:, 1])), 'sandy')
    add('hair', hair, FC.m((-11, -8.8, -15.5)), FC.m((11, 9.0, 4.6)), 2000, wH, hairp, h=.0046, res=1.2)

# ---------------------------------------------------------------- the hat: stiff black felt, as tall as a loaf of sugar, with a flat brim and a plain band, as the aldermen wear it
def hat(K):
    J, HC, H, hk, add, Wt, value = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value; wH = Wt(Head=1); TOPY = .262
    RH = turn(0, -.05, -.045); HO = H(0, .078, -.016)
    def hq(P): q = (P - HO) @ RH / hk; return q, np.arctan2(q[:, 0], q[:, 2] / 1.10), np.hypot(q[:, 0], q[:, 2] / 1.10)
    def rise(th, r): w = sst(.118, .205, r); return -.010 + .010 * sst(.11, .20, r) + w * (.022 * np.cos(2 * (th - 1.50)) + .010 * np.cos(th - 1.3) - .006)   # the brim has taken a curve over the years
    def Rb(th): return .196 + .004 * np.cos(2 * th)
    def brim(P): q, th, r = hq(P); R = Rb(th); d = np.abs(q[:, 1] - rise(th, r)) * .84 - .0046 - .0022 * np.exp(-((r - R + .004) / .004) ** 2); return smax(smax(d, r - R, .004), .085 - r, .004) * hk
    def dust(P, k): return .30 * sst(.52, .78, noise(P, 9) + .15 * (noise(P, 60) - .5))
    def brimp(t):
        q, th, r = hq(t['P']); P = t['P']; k = value(t); c = tone(k, 'hat'); c = mix(c, tone(k + .16, 'hat'), .8 * sst(.0050, .0038, np.abs(r - Rb(th) + .0045))); g = np.zeros(len(P)); N = noise(P, 120)
        for a_, w_ in ((1.02, .013), (1.16, .014), (1.30, .013), (1.43, .011), (-1.25, .012)): g = np.maximum(g, sst(1.25, .75, np.hypot((th - a_) * r / w_, (r - .178) / .020) + 1.0 * (N - .5)))   # he takes it off by the brim
        return smut(mix(c, tone(k + .14, 'ash'), .5 * dust(P, k)), k, P, .0, .85 * g)
    add('brim', brim, HO - .26 * hk, HO + .26 * hk, 1300, wH, brimp, h=(.0052, .0044, .0052), res=1.1)
    def crown(P): q, th, r = hq(P); y = q[:, 1]; R = prof(y, [(-.02, .1165), (.0, .1165), (.05, .1145), (.13, .1030), (.21, .0885), (.27, .0790)]) + .0016 * np.sin(y * 46 + 2 * np.cos(th + .5)) * sst(.06, .12, y) - .0025 * np.maximum(np.cos(th * 2 + .5), 0) * sst(.10, .24, y); top = TOPY - .007 * np.exp(-((q[:, 0] / .05) ** 2 + (q[:, 2] / .05) ** 2)) - .03 * q[:, 2] * 0; return smax((r - R) * .95, np.maximum(y - top, -.018 - y), .020) * hk
    def crownp(t): q, th, r = hq(t['P']); P = t['P']; k = value(t); c = tone(k + .06 * sst(.5, .9, np.cos(th - .6)), 'hat'); c = mix(c, tone(k + .18, 'hat'), .55 * sst(.012, .0, TOPY - .006 - q[:, 1]) * (r > .060)); return mix(c, tone(k + .14, 'ash'), dust(P, k))
    add('crown', crown, HO - [.15, .04, .15], HO + A([.15, .30, .15]) * hk, 1100, wH, crownp, h=.0060)
    def band(P): q, th, r = hq(P); y = q[:, 1] - .024; R = .1168 - .03 * np.maximum(y, 0); d = smax(np.abs(r - R) - .0046 - .0012 * np.sin(y * 420), np.abs(y) - .0165, .004); a = (th - 1.9 + pi) % (2 * pi) - pi; kn = smax(np.abs(r - R - .003) - .0060, np.maximum(np.abs(a) * r - .0105, np.abs(y) - .0195), .004); return np.minimum(d, kn) * hk   # silk ribbon, its end turned under on the left
    def bandp(t): q, th, r = hq(t['P']); k = value(t); y = q[:, 1] - .024; return tone(k + .02 + .05 * np.sin(y * 420), 'murrey')
    add('band', band, HO - .16 * hk, HO + .16 * hk, 560, wH, bandp, h=.0040, res=1.1, stuff=dict(murrey='silk'))

# ---------------------------------------------------------------- arms: the sleeves of a murrey doublet, buttoned at the wrist, and plain linen cuffs turned back. Then the hands, which nobody would shake
def arms(K):
    J, add, Wt, value, metal, dy = K.J, K.add, K.Wt, K.value, K.metal, K.up; pewter = lambda t, m=metal('steel', k0=.06): mix(m(t), m(t) * [1.02, .95, .86], 1.) if NOW['skin'] is None or not NOW['skin'].feel else m(t)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, W = Limb(Sh, El), Limb(El, Wr); ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s
        def sleeve(P, U=U, x=x): t, r, a = U(P); R = prof(t, [(-.34, .005), (-.16, .028), (-.05, .074), (.12, .107), (.36, .110), (.62, .096), (.82, .076), (.93, .062), (1.02, .057)]); op = sst(.0, .2, t) * sst(1., .8, t); w_ = noise(np.stack([a * .35, t * 1.2, 0 * t + x], 1), 2.2) - .5; f = .0052 * np.sin(t * 15 + 2.6 * np.sin(a + .8 * x) + 9 * w_) * op * (.5 + .5 * np.cos(a - 1.)) + .0026 * np.sin(t * 38 - 2.5 * np.sin(a * 1. + x) + 8 * w_) * sst(.60, .88, t); return smax((r - R - f) * .84, np.maximum(-.34 - t, t - 1.0) * U.L, .02)
        def sleevep(t, U=U, x=x):
            u, r, a = U(t['P']); P = t['P']; k = value(t) + .02; c = tone(k, 'murrey'); se = ((a - 2.6 * x + pi) % (2 * pi) - pi) * r; c = shade(c, [.50, .40, .44], .8 * np.exp(-(se / .0026) ** 2)); c = mix(c, tone(k + .13, 'murrey'), .6 * (sst(.0015, .0006, np.abs(np.abs(se) - .0060)) * (np.sin(u * U.L * 620) > -.2)))
            return smut(c, k, P, .65 * sst(.56, .78, noise(P, 12)) * sst(.3, 1., u), .8 * sst(.69, .75, noise(P + 5, 24)) * sst(.45, .9, u))
        lo, hi = around([U.at(-.32), U.at(1.0)], .135); add('sleeve' + s, sleeve, lo, hi, 1100, Wt(**{ua: lambda P, U=U: sst(-.32, .05, U(P)[0]) + 1e-3, 'Chest': lambda P, U=U: 1.4 * sst(.06, -.24, U(P)[0])}), sleevep, h=.0058, res=1.1)
        def fore(P, U=U, W=W):   # the close part, with some fullness left at the elbow
            t, r, a = U(P); up_ = smax(r - prof(t, [(.70, .058), (.9, .060), (1.0, .059), (1.12, .050)]), np.maximum(.72 - t, t - 1.08) * U.L, .02); t, r, a = W(P); f = .0026 * np.sin(t * 34 + 2.6 * np.sin(a + x)) * sst(.50, .05, t) * sst(-.2, .0, t); return blend(.030, up_, smax((r - prof(t, [(-.14, .050), (0, .060), (.22, .066), (.55, .055), (.85, .045), (1.02, .042)]) - f) * .88, np.maximum(-.14 - t, t - 1.02) * W.L, .01))
        def forep(t, W=W, x=x):
            u, r, a = W(t['P']); P = t['P']; k = value(t) + .02; c = tone(k, 'murrey'); se = ((a - 2.2 * x + pi) % (2 * pi) - pi) * r; c = shade(c, [.5, .4, .44], .8 * np.exp(-((se - .009) / .0024) ** 2)); bt = np.hypot(se, ((u / .085) % 1 - .5) * .085 * W.L); c = mix(c, pewter(t), sst(.0060, .0048, bt) * (u > .18)); N, N2 = noise(P, 30), noise(P, 90); ed = .44 + .30 * (N - .5) + .10 * np.sin(a * 3 + x); return smut(c, k, P, .85 * sst(ed - .35, ed + .10, u), .90 * sst(ed + .10, ed + .34, u) * sst(.44, .60, N2 * .6 + N * .4))
        lo, hi = around([U.at(.68), El, W.at(1.02)], .10); add('forearm' + s, fore, lo, hi, 760, Wt(**{ua: lambda P, W=W: sst(.16, -.16, W(P)[0]), fa: lambda P, W=W: sst(-.16, .16, W(P)[0])}), forep, h=.0056, res=1.15)
        def cq(P, W=W): t, r, a = W(P); y = (1.02 - t) * W.L; sc = .5 + .5 * np.sin(a * 3 + 1); return y, r, a, .100 + .006 * sc, sc   # y: back from the wrist
        def cuff(P, cq=cq): y, r, a, e, sc = cq(P); R = prof(y, [(-.006, .0490), (.010, .0560), (.050, .0705), (.110, .0830)]) + .0022 * np.sin(a * 7 + 1) * sst(.02, .09, y); d = (np.abs(r - R) - .0040) * .88; d = smax(d, np.maximum(y - e, -.006 - y), .004); return np.minimum(d, smax(np.abs(r - .0475) - .0075, np.abs(y + .001) - .0080, .004))
        def cuffp(t, cq=cq):
            y, r, a, Re, sc = cq(t['P']); P = t['P']; k = value(t) + .04; c = tone(k, 'holland'); e = Re - y; c = mix(c, tone(k - .20, 'holland'), .8 * sst(.0017, .0007, np.abs(e - .0110)))
            N, N2 = noise(P, 26), noise(P, 120); g = .55 * N + .25 * N2 + .25 * sst(.10, .0, y); return smut(c, k, P, .85 * sst(.36, .58, g), .94 * sst(.475, .545, g))   # his cuffs have had the worst of it
        lo, hi = around([W.at(1.03), W.at(.48)], .105); add('cuff' + s, cuff, lo, hi, 1150, Wt(**{fa: 1, ha: lambda P, W=W: .9 * sst(.96, 1.04, W(P)[0])}), cuffp, h=.0046, res=1.35)
        K.fist(s, x, W, Wr, 'pale', 900); a_, g_, p_ = K.grips[s][1:]; hs = S['hand']
        def bare(t, Wr=Wr, R_=np.stack([a_, g_, p_], 1), hs=hs):
            P = t['P']; q = (P - Wr) @ R_ / hs; k = .52 + .70 * (value(t) - .46); c = tone(k, 'pale'); gy = np.min([np.abs(q[:, 1] - v) for v in (-.042, -.014, .014, .042)], 0); kn = np.exp(-((q[:, 0] - .092) / .016) ** 2 - (gy / .012) ** 2) * (q[:, 2] < -.02); c = shade(c, [1.0, .74, .70], .5 * kn); N, N2 = noise(P, 40), noise(P, 120); gap = np.exp(-((gy - .014) / .0042) ** 2) * (q[:, 0] > .06)
            worn = np.maximum(kn, .8 * sst(.30, .75, t['cv'])); tip = sst(.085, .125, np.hypot(q[:, 0], np.maximum(-q[:, 2], 0) * .8)); return smut(c, k, P, (.62 + .3 * tip) * sst(.30, .52, N) * (1 - .6 * worn), np.maximum(.95 * sst(.535, .60, N * .45 + .55 * N2 + .10 * tip - .02) * (1 - .9 * worn), .85 * gap))   # black in the creases and at the fingertips, skin between
        K.parts[-1]['paint'] = bare

# ---------------------------------------------------------------- legs: full breeches of the same murrey wool, gathered under the knee, grey knitted stockings, and black shoes closed with a tie
def legs(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; pewter = lambda t, m=metal('steel', k0=.06): mix(m(t), m(t) * [1.02, .95, .86], 1.) if NOW['skin'] is None or not NOW['skin'].feel else m(t)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def breech(P, T=T, x=x): t, r, a = T(P); g = np.abs(np.sin(a * 4.5 + .6 * x)) ** .8; return smax((r - (1 + .09 * np.cos(a + x * pi / 2 - .3 * x) * sst(-.1, .25, t) * sst(1.0, .8, t)) * prof(t, [(-.25, .04), (-.10, .088), (.12, .114), (.42, .128), (.72, .126), (.90, .102), (1.02, .068), (1.10, .060)]) * (1 + .075 * (g - .5) * sst(.3, .9, t) + .022 * np.sin(t * 13 + 2 * np.sin(a + x)))) * .80, np.maximum(-.24 - t, t - 1.09) * T.L, .016)
        def breechp(t, T=T, x=x):
            u, r, a = T(t['P']); P = t['P']; k = value(t) + .02; c = tone(k, 'murrey'); se = ((a + x * pi / 2 + pi) % (2 * pi) - pi) * r; c = shade(c, [.5, .4, .44], .8 * np.exp(-((se - .0100) / .0026) ** 2)); c = mix(c, tone(k + .13, 'murrey'), .6 * sst(.0015, .0006, np.abs(se - .0150)) * (np.sin(u * T.L * 620) > -.2)); bt = np.hypot(se, ((u / .115) % 1 - .5) * .115 * T.L); c = mix(c, pewter(t), sst(.0094, .0076, bt) * (u > .15) * (u < .95))   # buttoned down the outside
            thin = .55 * sst(.54, .78, noise(P, 11)) * sst(-.1, .3, u); thick = .85 * sst(.68, .75, noise(P + 7, 17))
            if x < 0: h = handprint((a - .62) * .115, -u * T.L, (0, -.215), .105, .35) + .004 * (noise(P, 90) - .5); thin = np.maximum(thin, .6 * sst(-.014, .004, h)); thick = np.maximum(thick * sst(.004, -.014, h), .94 * sst(-.0012, .0016, h) * sst(.24, .40, noise(P, 110)))   # he has leaned on it
            return smut(c, k, P, thin, thick)
        lo, hi = around([T.at(-.22), T.at(1.1)], .165); add('breech' + s, breech, lo, hi, 1000, Wt(**{'Hips': lambda P, T=T: sst(.22, -.14, T(P)[0]), th_: lambda P, T=T, Q=Q: sst(-.14, .22, T(P)[0]) * sst(.13, -.10, Q(P)[0]), sh_: lambda P, Q=Q: sst(-.10, .13, Q(P)[0])}), breechp, h=.0066, res=1.1)
        gc = Q.at(.075); gt = Q.at(.075, -.070 * x, .020)
        def garter(P, Q=Q, gt=gt, x=x):   # a plain band, knotted on the outside, with two short ends
            t, r, a = Q(P); d = smax(np.abs(r - .0675) - .0075 + .0016 * np.sin((t - .075) * Q.L * 420), np.abs((t - .075) * Q.L) - .0145, .005); o = nrm(A([x, 0, .3])); d = np.minimum(d, ell(P, gt, (.0125, .0125, .0135)))
            for dz, l in ((-.022, .060), (.026, .078)): T_, O, D = along(P, curve([gt, gt + o * .012 + [0, -.022, dz * .7], gt + o * .008 + [0, -l, dz * 1.2]], 8)); d = np.minimum(d, smax(smax(np.abs(O @ A([0, 0, 1.])) - .0085 - .003 * T_, np.abs(O @ o) - .0042, .002), np.abs(np.einsum('ij,ij->i', O, D)) - .004, .003))
            return d
        def garterp(t, Q=Q, gt=gt): k = value(t); return tone(k + .05 + .05 * np.sin((Q(t['P'])[0] - .075) * Q.L * 420), 'hat')
        lo, hi = around([gc, gt], .105); add('garter' + s, garter, lo, hi, 420, Wt(**{sh_: 1}), garterp, h=.0048)
        def stock(P, Q=Q): t, r, a = Q(P); return smax((r - prof(t, [(.0, .050), (.06, .056), (.26, .070), (.50, .058), (.80, .040), (1.0, .043), (1.1, .046)]) * (1 - .14 * np.cos(a) * np.exp(-((t - .28) / .2) ** 2))) * .86, np.maximum(.035 - t, t - 1.08) * Q.L, .01)
        def stockp(t, Q=Q, x=x):
            u, r, a = Q(t['P']); P = t['P']; k = value(t) - .01; b = np.abs(((a - x * pi / 2 + pi) % (2 * pi)) - pi) * r; c = tone(k + .09 + .035 * np.sin(a * 34), 'ash') * [1.02, .98, .94]; c = shade(c, [.66, .62, .66], .7 * np.exp(-((b - .0) / .0022) ** 2)); return smut(c, k, P, .50 * sst(.54, .76, noise(P, 14)), .8 * sst(.68, .76, noise(P + 9, 22)))   # knitted in ribs, the seam inside
        lo, hi = around([Q.at(.02), Q.at(1.08)], .095); add('stocking' + s, stock, lo, hi, 460, Wt(**{sh_: lambda P, Q=Q: sst(1.10, .86, Q(P)[0]) + 1e-3, ft: lambda P, Q=Q: sst(.86, 1.10, Q(P)[0])}), stockp, h=.0056)
        fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.17 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_
        def shoe(P, fl=fl):
            u, v, z = fl(P); lf = .030 * sst(.120, -.020, z); w = prof(z, [(-.085, .037), (-.02, .041), (.08, .052), (.160, .055), (.215, .046), (.250, .028)]); hg = prof(z, [(-.09, .124), (-.03, .130), (.03, .121), (.08, .101), (.14, .074), (.21, .056), (.25, .04)]); X = np.stack([(u + .003) / w, np.maximum(v - .014 - lf, -.03) / (hg - lf * .6), (z - .078) / .174], 1); f = (np.sum(np.abs(X) ** 2.5, 1) ** (1 / 2.5) - 1) * .046
            top = v - prof(z, [(-.10, .112), (-.05, .106), (-.01, .112), (.035, .128), (.06, .15)]); d = smax(smax(f, top, .005), lf + .004 - v, .003) - .0016 * np.exp(-((top + .006) / .004) ** 2); so = smax(f - .0032, np.abs(v - .0085 - lf) - .0068, .003); he = smax(smax(np.abs(u + .002) - .0300, np.abs(z + .044) - .0330, .016), np.maximum(v - lf - .012, -v), .003); return smax(np.min([d, so, he], 0), -v, .003)
        def shoep(t, fl=fl): u, v, z = fl(t['P']); P = t['P']; k = value(t) + .01; lf = .030 * sst(.120, -.020, z); c = tone(k + .03, 'hat'); c = shade(c, [.5, .42, .5], .8 * np.exp(-((v - .0185 - lf) / .004) ** 2)); so = v < .0165 + lf; c = mix(c, tone(k - .14, 'walnut') * [.86, .80, .80], so * 1.); c = mix(c, tone(k + .20, 'ash'), .35 * sst(.5, .75, noise(P, 24)) * sst(.06, .02, v - lf)); return smut(c, k, P, 0., .7 * sst(.68, .76, noise(P + 6, 24)) * (v > .03))   # the street is on them as well
        wS = Wt(**{ft: 1}); lo, hi = around([fo - tu_ * .10, fo + tu_ * .25], .075); lo[1], hi[1] = -.02, .150; add('shoe' + s, shoe, lo, hi, 900, wS, shoep, h=.0050, stuff=dict(hat='leather', walnut='leather'))
        bu = fo + tu_ * .088 + [0, .1060, 0]; bn = nrm(A([0, 1., 0]) + tu_ * .62); bx = nrm(np.cross(bn, tu_)); by = np.cross(bn, bx)
        def latch(P, bu=bu, bx=bx, by=by, bn=bn):   # the two straps of the shoe meet here and are tied
            q = P - bu; q = np.stack([q @ bx, q @ by, q @ bn], 1); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = ell(q, (0, 0, .003), (.0085, .0080, .0070)); d = np.minimum(d, ring(X, (.0200, .002, .004), (.15, .2, 1.), .0125, .0040, 1.7)); d = np.minimum(d, cap(X, (.004, 0, .002), (.019, .024, .0015), .0042, .0036))
            f = X[:, 2] + .006 + .30 * np.maximum(X[:, 0] - .012, 0) + 9. * X[:, 0] ** 2; return np.minimum(d, smax(np.abs(f) * .85 - .0048, np.maximum(np.abs(q[:, 1] + .002) - .0125 - .10 * X[:, 0], X[:, 0] - .046), .003))
        def latchp(t, bu=bu, bx=bx, by=by, bn=bn): q = (t['P'] - bu); z = q @ bn; x_ = np.abs(q @ bx); k = value(t); f = z + .006 + .30 * np.maximum(x_ - .012, 0) + 9. * x_ ** 2; return mix(tone(k + .04, 'ash') * [1., .95, .90], tone(k + .05, 'hat'), sst(.0068, .0052, np.abs(f)) * ~((x_ < .010) & (z > -.001)))
        add('latch' + s, latch, bu - .056, bu + .056, 420, wS, latchp, h=.0036, stuff=dict(hat='leather', ash='linen'))

# ---------------------------------------------------------------- on his back: the three legs of the next turret in a leather case, and a wheel for it
def pack(K):
    J, add, Wt, value, metal, dy, py = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py; trunk = K.trunk; brass, steel = metal('gold', k0=-.02), metal('steel', k0=-.04); wP = Wt(Pack=1)
    C = Limb(py(.165, 1.075, -.258), py(-.150, 1.475, -.262), (0, 0, -1.)); tri = [(.030 * np.sin(a), .030 * np.cos(a)) for a in (.0, 2.09, 4.19)]; LEN = (1.44, 1.36, 1.50)
    def case(P): t, r, a = C(P); R = prof(t, [(0, .054), (.5, .060), (1., .066)]) * (1 + .03 * np.cos(a * 3)); d = smax(r - R, np.maximum(-t, t - 1.) * C.L, .016); d = smax(d, -np.maximum(r - R + .012, (.93 - t) * C.L), .004); return d - .0055 * (np.exp(-(((t - .985) * C.L) / .010) ** 4) + np.exp(-(((t - .20) * C.L) / .013) ** 4) + np.exp(-(((t - .78) * C.L) / .013) ** 4) + np.exp(-(((t - .02) * C.L) / .012) ** 4))
    def casep(t):
        u, r, a = C(t['P']); P = t['P']; k = value(t) - .05; c = dull(tone(k - .02, 'walnut') * [.92, .86, .82], .12); b = np.max([sst(w + .002, w - .001, np.abs((u - q) * C.L)) for q, w in ((.985, .0115), (.20, .0145), (.78, .0145), (.02, .0135))], 0); se = ((a - .9 + pi) % (2 * pi) - pi) * r; c = shade(c, [.5, .4, .4], .8 * np.exp(-(se / .003) ** 2)); c = mix(c, tone(k + .26, 'tan'), .85 * sst(.0019, .0009, np.abs(np.abs(se) - .0085)) * (np.sin(u * C.L * 480) > -.3)); c = shade(c, [1.25, 1.18, 1.10], .6 * sst(.56, .76, noise(P, 22))); c = dark(mix(c, brass(t), b), b, .5); return smut(c, k, P, .6 * sst(.55, .75, noise(P, 16)) + .9 * (r < .053) * (u > .9), .8 * sst(.68, .75, noise(P + 4, 24)))   # plain leather, sewn, and scuffed by now
    lo, hi = around([C.a, C.b], .088); add('case', case, lo, hi, 760, wP, casep, h=.0056, stuff=dict(walnut='leather'))
    def sticks(P):   # their upper ends, as on the turret: an iron shoe, a flat lug, and the brass pin they fold on
        t, r, a = C(P); y = t * C.L; x, z = r * np.sin(a), r * np.cos(a); d = np.full(len(P), 9.)
        for i, ((cx, cz), l) in enumerate(zip(tri, LEN)):
            e = l * C.L; X, Z = x - cx, z - cz; rr = np.hypot(X, Z); an = np.arctan2(X, Z); w = smax(rr - prof(y - e, [(-.5, .0235), (-.118, .0225), (-.115, .0268), (-.100, .0268), (-.096, .0250), (-.062, .0240), (-.056, .0268), (-.046, .0268)]) * np.where(y < e - .12, poly(an, 8, .9), 1.), np.maximum(y - e + .046, .5 * C.L - y), .004)
            lug = smax(np.abs(X) - .0075, np.hypot(Z, np.maximum(y - e + .022, 0)) - .0205, .003); pin = smax(np.hypot(Z, y - e + .020) - .0080, np.abs(X) - .0170, .003); nut = smax(np.hypot(Z, y - e + .020) - .0120, np.abs(np.abs(X) - .0120) - .0030, .002); d = np.min([d, smax(lug, e - .06 - y, .002), pin, nut], 0); d = np.minimum(d, w)
        return d
    def sticksp(t):
        u, r, a = C(t['P']); y = u * C.L; x, z = r * np.sin(a), r * np.cos(a); i = np.argmin([np.hypot(x - cx, z - cz) for cx, cz in tri], 0); q = A(tri)[i].T; e = A(LEN)[i] * C.L; k = value(t) + .05; c = tone(k, 'wood'); c = mix(c, tone(k + .1, 'madder'), .8 * sst(.007, .005, np.abs(y - e + .150))); c = mix(smut(c, k, t['P'], .5 * sst(.55, .75, noise(t['P'], 20))), steel(t), (y > e - .1165) * 1.)
        return mix(c, brass(t), (np.abs(x - q[0]) > .0078) * (np.hypot(z - q[1], y - e + .020) < .0135) * 1.)
    lo, hi = around([C.at(.9), C.at(1.5)], .075); add('sticks', sticks, lo, hi, 800, wP, sticksp, h=.0044)
    wc, wn = C.at(.49, 0, .0735), nrm(C.z); WB = np.stack([C.x, C.y, C.z], 1)
    def wheel(P):   # a clock wheel: teeth, rim, five spokes
        q = (P - wc) @ WB; r, a = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], q[:, 1]); tooth = .0068 * sst(-.35, .35, np.cos(a * 22)); d = smax(r - .0800 - tooth, np.abs(q[:, 2]) - .0095, .003); sp = np.abs(((a / (2 * pi) * 5) % 1 - .5)) * 2 * pi / 5 * r; hole = smax(smax(r - .0610, .0235 - r, .004), .0085 - (pi / 5 * r - sp), .004); d = smax(d, -hole, .003); return np.minimum(d, smax(r - .0175, np.abs(q[:, 2]) - .0175, .004))
    add('wheel', wheel, wc - .11, wc + .11, 850, wP, lambda t: smut(brass(t), value(t), t['P'], .7 * sst(.5, .75, noise(t['P'], 26)), .8 * sst(.66, .74, noise(t['P'] + 3, 24))), h=.0042, res=1.1)
    # the strap it hangs from: over his right shoulder, and round under his left arm
    def over(x, z, out=0.): y = np.linspace(1.70, 1.25, 340) + dy; d = trunk(np.stack([0 * y + x, y, 0 * y + z], 1)) - .012; return A([x, y[int(np.argmax(d < out))], z])
    def side(a, y, out): r = np.linspace(.36, 0, 340); q = np.stack([r * np.sin(a), 0 * r + y + dy, r * np.cos(a) * F], 1); d = trunk(q) - .012; return q[int(np.argmax(d < out))]
    O_ = .0065; BA = curve([C.at(.84, 0, -.056)] + [side(a, y, O_) for a, y in ((-2.72, 1.37), (-2.45, 1.440))] + [over(-.112, -.070, O_), over(-.116, .005, O_), over(-.112, .075, O_)] + [side(a, y, o) for a, y, o in ((-.62, 1.405, O_), (-.28, 1.315, .002), (.10, 1.235, .001), (.50, 1.165, .001), (.95, 1.110, .004), (1.45, 1.080, O_), (2.00, 1.075, O_), (2.50, 1.090, O_))] + [C.at(.11, 0, -.048)], 68)
    def bq(P): T, O, D = along(P, BA); q = P - py(0, 1.25, 0); n = nrm(q * A([1, 0, 1.3]) + np.outer(sst(1.38 + dy, 1.50 + dy, P[:, 1]), [0, .34, 0])); s = np.einsum('ij,ij->i', O, nrm(np.cross(D, n))); return T, s, np.sqrt(np.maximum((O * O).sum(1) - s * s, 0))
    def baldric(P): T, a, n = bq(P); en = sst(.030, .055, np.minimum(T, 1 - T)); return smax(smax(np.abs(a) - .010 - .0135 * en, n - .0095 + .0027 * en - .0018 * np.exp(-((np.abs(a) - .0195) / .004) ** 2), .004), -K.under(P), .002)
    def baldricp(t): T, a, n = bq(t['P']); k = value(t); P = t['P']; c = dull(tone(k - .04, 'walnut') * [.90, .84, .80], .10); c = mix(c, tone(k + .24, 'tan'), .8 * sst(.0017, .0008, np.abs(np.abs(a) - .0165)) * (np.sin(T * 1150) > -.3)); c = shade(c, [.55, .44, .42], .8 * sst(.0215, .0245, np.abs(a))); return smut(c, k, P, .5 * sst(.54, .76, noise(P, 18)), .8 * sst(.68, .75, noise(P + 4, 26)))
    lo, hi = around(BA, .045); add('baldric', baldric, lo, hi, 800, K.wT, baldricp, h=.0050)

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
