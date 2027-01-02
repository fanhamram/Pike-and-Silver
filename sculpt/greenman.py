"""The Green Man, a wild spirit of the forest in the shape of a man: vines wound about each other, plates of bark, and a coat of autumn leaves.
python greenman.py out.pkl [final]

The designer's words: "a human mass of vines, leaves, and bark, in autumn colors".
From the references. Green men walked in English pageants all through these years, to clear the crowd. In Chester in 1610 there were two, in a habit "Embroydred and Stitch'd on with
Ivie-leaves", with "a huge black shaggie Hayre, Savage-like" and "Ivie Garlands upon their heads"; an inn sign of the 1680s had "a kind of Hercules with ... green leaves about his pudenda and
head". So he is built like a Hercules, with leaves on his head, his shoulders and about his hips. But he is no statue: the designer did not like him with a stomach of muscles, so
between the chest and the hips he is an old twisted stem, with one leafy vine climbing across him. In the carved leaf faces of churches the leaves grow out of the brow,
the cheeks and the chin and make the hair and the beard, and many of them have vines coming out of the corners of the mouth. In autumn a leaf turns from its edge inward and the veins are the
last to lose their green, which is how each leaf here is painted.
He must never be taken for Leshy: no skull, no antlers, no hood, no fungus and nothing open in his chest. He has a man's face, a man's hands and a man's bare feet, he stands upright,
and he is red and gold where Leshy is moss and bone."""
from foliage import *
from face import Face, inside, ringed
S = dict(hand=1.30, head=1.22, leg=1.06, wide=1.17, arm=1.07, sunk=.015, ahead=.035, tris=1.)
RAMPS.update(
    rind=['160812', '341820', '5e3028', '8e5436', 'b87c4e', 'dcae7a', 'f8deb4'], barkgrey=['100a12', '261a20', '453434', '6a544a', '917860', 'bca080', 'e6d2b0'], vinebrown=['16080f', '361418', '642c1e', '944c28', 'be763c', 'e0aa6a', 'f8dca8'], vinegrey=['140c14', '2e2026', '52403c', '7c6450', 'a68c6a', 'ccb48c', 'f0e0bc'], vineolive=['161010', '362a1a', '5e4c24', '877232', 'ae9a4e', 'd2c282', 'f2eac4'],
    leafred=['2e0414', '660a1c', 'a81a1c', 'da3a20', 'f4682c', 'ffa054', 'ffd8a0'], leaforange=['4a1012', '8e2a10', 'cc5410', 'f2801a', 'ffa632', 'ffcc66', 'ffeeb8'], leafgold=['4e260e', '94560e', 'd08c12', 'f2b820', 'ffd748', 'ffec88', 'fffbd4'], leafrust=['260a10', '4e1a16', '7e341a', 'a85024', 'c87432', 'e09c50', 'f6d094'], leafolive=['1c1c10', '424414', '6e741c', '9ca22c', 'c6c84a', 'e4e280', 'f8f6c6'],
    sap=['7a2c06', 'b85208', 'ee8a10', 'ffb828', 'ffdc60', 'fff2a8', 'fffde8'])
from surface import MATERIAL, cells; MATERIAL.update(rind='bark', vinebrown='bark', vinegrey='bark', vineolive='bark', barkgrey='bark', leafred='leaf', leaforange='leaf', leafgold='leaf', leafrust='leaf', leafolive='leaf', sap='none')
VINE = ('vinebrown', 'vinegrey', 'vinebrown', 'vinebrown', 'vineolive', 'vinegrey', 'vinebrown')
HUES = ('leafred', 'leaforange', 'leafgold', 'leafrust', 'leafolive')
BELT = 1.045

def own(J, HC):
    "his own bones: fingers, the beard, leaves down his back and about his hips, and a loose vine on each forearm"
    h, c = J['hips'], J['chest']; b = [('Beard', 'Head', HC + A([0, -.07, .09]) * S['head']), ('Cape', 'Chest', c + A([0, .10, -.17])), ('CapeTip', 'Cape', c + A([0, -.16, -.22])), ('KiltF', 'Hips', h + A([0, .02, .13])), ('KiltB', 'Hips', h + A([0, .02, -.13]))]
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); w, e = J['wrist'] * m, J['elbow'] * m; a = nrm(w - e); k = e + (w - e) * .80 + A([0, -.045, 0]); b += [('Claw' + s, 'Hand.' + s, w + a * .085 * S['hand']), ('Lash' + s, 'Forearm.' + s, k), ('Lash' + s + 'T', 'Lash' + s, k + A([0, -LASH[0], 0]))]
    return b
LASH = .17, .17   # how long each half of the loose vines is

def build():
    K = kit(S, own); K.skip = S.get('skip', ()); K.leaves = []; K.rng = np.random.default_rng(12); flesh(K); trunk(K); arms(K); legs(K); head(K); bark(K); foliage(K); return K

# ---------------------------------------------------------------- the man under it all. Nothing of this is seen: it is what the vines lie on
def flesh(K):
    J, dy = K.J, K.up; K.py = lambda x, y, z: A([x, y + dy, z]); py = K.py
    T = [(.86, .160), (.93, .184), (1.0, .186), (1.09, .166), (1.19, .190), (1.31, .238), (1.41, .248), (1.48, .215), (1.54, .135), (1.60, .088), (1.70, .080)]
    def side(P): X = P.copy(); X[:, 0] = np.abs(X[:, 0]); return X
    def body(P):
        X = side(P); y = P[:, 1] - dy; r = np.hypot(P[:, 0], (P[:, 2] + .006) / .74); d = (r - prof(y, T)) * .78; d = smax(d, np.maximum(y - 1.68, .86 - y), .02)
        d = blend(.045, d, ell(X, py(.100, 1.380, .098), (.130, .092, .062)), cap(X, py(.215, 1.40, -.055), py(.125, 1.16, -.075), .070, .045)); d = blend(.05, d, cap(X, py(.050, 1.60, -.035), py(.255, 1.525, -.030), .062, .066), ell(X, py(.090, .945, -.090), (.098, .100, .080))); return blend(.03, d, cap(P, py(0, 1.56, -.01), K.HC + [0, -.05, -.02], .088, .080)) - .016 * np.exp(-(P[:, 0] / .020) ** 2) * (P[:, 2] > 0) * 0
    K.body, K.L = body, {}
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; U, F = Limb(Sh, El), Limb(El, Wr); T_, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); big = 1.0 if x > 0 else 1.06   # he strikes with his right
        def arm(P, U=U, F=F, Sh=Sh, El=El, x=x, big=big):
            t, r, th = U(P); a = smax(r - big * (prof(t, [(-.2, .05), (.1, .078), (.42, .083), (.75, .066), (1, .060)]) + .010 * np.cos(th) * sst(.1, .5, t) * sst(1., .7, t)), np.maximum(-.1 - t, t - 1.02) * U.L, .03); t, r, th = F(P); b = smax(r - big * prof(t, [(0, .060), (.26, .079), (.6, .064), (.92, .046), (1.1, .044)]), np.maximum(-.02 - t, t - 1.10) * F.L, .02)
            return blend(.03, blend(.035, a, ell(P, Sh + A([.012 * x, .004, -.002]), A([.104, .112, .108]) * big)), b)
        def leg(P, T=T_, Q=Q, x=x):
            t, r, th = T(P); a = smax(r - prof(t, [(-.2, .095), (0, .124), (.3, .132), (.68, .100), (1, .067)]), np.maximum(-.14 - t, t - 1.02) * T.L, .03); t, r, th = Q(P); b = smax(r - prof(t, [(-.02, .066), (.22, .072), (.6, .055), (.93, .041), (1.05, .044)]), np.maximum(-.04 - t, t - 1.06) * Q.L, .02); return blend(.03, a, b, ell(P, Q.at(.28, .006 * x, -.040), (.068, .118, .068)), ell(P, T.at(.80, -.035 * x, .030), (.050, .080, .050)), ell(P, Q.at(0, 0, .022), (.052, .056, .044)))
        K.L[s] = SimpleNamespace(x=x, m=m, Sh=Sh, El=El, Wr=Wr, Th=Th, Kn=Kn, An=An, U=U, F=F, T=T_, Q=Q, arm=arm, leg=leg, big=big)
    def whole(P): X = side(P); l = K.L['L']; return blend(.04, body(P), l.arm(X), l.leg(X))
    K.whole = whole

def vined(K, name, f, L, lo, hi, tris, w, core=.011, h=.0055, res=1., heart=None, ridges=.085, soft=.005, more=None, hue=0):
    "a solid of vines over a dark core of bark. heart: where the sap shows in the gaps"
    V = Vines(L); value = K.value
    def solid(P): d = smin(f(P) + core, V(P, soft, ridges), .004); return d if more is None else more(P, d)
    def paint(t):
        P = t['P']; q = V.near(P); k = value(t); on = sst(.006, .001, q.d); sd = np.sin(q.id * 12.9898 + hue) * 43758.5453; sd = sd - np.floor(sd); c = np.zeros((len(P), 3)); g_ = Vines.strand(q); kk = k - .03 + .16 * (sd - .5) - .16 * sst(-.35, -.60, g_) + .05 * g_
        for n in sorted(set(VINE)): m = A([v == n for v in VINE])[(q.id + hue) % len(VINE)]; c = np.where(m[:, None], tone(kk, n), c)
        c = mix(c, tone(k - .24, 'rind'), 1 - on); c = mix(c, c * [.50, .36, .42], .75 * np.exp(-((q.d2 - q.d) / .0045) ** 2) * on)   # a drawn line where two vines meet
        m = sst(.58, .70, noise(P + 3, 14)) * sst(0, .6, t['N'][:, 1]); c = mix(c, tone(k + .04, 'leafolive') * [.9, .9, .8], .55 * m * on)   # a little moss that has not turned
        g = sst(.62, .25, t['ao']) * (1 - .0 * on) * sst(-.05, -.45, t['cv'])
        if heart is not None: g = np.clip(g * 1.4, 0, 1) * heart(P); c = mix(c, tone(.45 + .5 * k, 'sap'), .85 * g); glow(c, g)
        else: glow(c, .5 * g)
        return c
    K.add(name, solid, lo, hi, tris, w, paint, h=h, res=res, stuff={'grain': V.grain}); return V

def trunk(K):
    dy, py, Wt, r = K.up, K.py, K.Wt, K.rng; L = []; f = K.body; j = lambda a=.006: r.uniform(-a, a, 3)
    def put(pts, rad, sink=.30): L.append(lie(f, [A(p) + [0, dy, 0] + j() for p in pts], rad, sink))
    # from the hips to the ribs they wind about him and about each other, as on an old stem of wisteria. Nothing here may mirror the other side or run straight down: that reads as a stomach with muscles
    def wind(a0, turn, y0, y1, rad, sink, n=7): u = np.linspace(0, 1, n); a = a0 + turn * u; L.append(lie(f, np.stack([np.sin(a) * .21, y0 + (y1 - y0) * u + dy, np.cos(a) * .16], 1) + r.uniform(-.008, .008, (n, 3)), [(0, rad * .8), (.2, rad), (.5, rad * r.uniform(.78, 1.)), (.8, rad), (1, rad * .55)], sink))
    for i in range(17): wind(2 * pi * i / 17 + r.normal(0, .05), 1.75 + r.normal(0, .12), .955, 1.335 + r.uniform(-.02, .02), r.choice([.017, .020, .024, .027]), .36)
    for a0, turn, y1, rad in ((.35, -2.0, 1.33, .018), (2.6, -2.3, 1.34, .022), (-2.5, -2.3, 1.34, .020), (-1.1, -2.2, 1.35, .024)): wind(a0, turn, .965, y1, rad, .04)   # and a few the other way, over the rest
    K.climb = [A(p) + [0, dy, 0] for p in ((.205, .97, .10), (.135, 1.06, .16), (.035, 1.17, .17), (-.060, 1.28, .17), (-.120, 1.38, .17), (-.185, 1.47, .12), (-.250, 1.535, .02))]   # one climbs right across him to his shoulder, with leaves on it
    c, rr = lie(f, K.climb, [(0, .019), (.3, .024), (.7, .021), (1, .015)], -.45); L.append((c, rr)); K.climb = c; t = np.linspace(0, 1, len(c)); d = nrm(np.gradient(c, axis=0)); g = grad(f, c, .01); L.append((c + (np.cross(d, g) * np.cos(t * 17)[:, None] + g * np.sin(t * 17)[:, None]) * .024, .0105))   # and a thin one goes up round it
    for x in (1, -1):
        X = lambda *p: (p[0] * x, p[1], p[2])
        for i in range(6): u = i / 5; put([X(.012, 1.462 - .158 * u, .17), X(.085, 1.462 - .165 * u - .012 * np.sin(pi * u), .19), X(.180, 1.455 - .115 * u, .14), X(.255, 1.455 - .070 * u, .065)], [(0, .013), (.3, .0235), (.7, .0215), (1, .013)])   # chest, a fan from the breastbone to the arm
        for i in range(6): u = i / 5; put([X(.235, 1.43 - .03 * u, -.055), X(.205 - .02 * u, 1.35 - .10 * u, -.125), X(.110, 1.28 - .17 * u, -.155), X(.022, 1.20 - .17 * u, -.14)], [(0, .014), (.4, .0235), (1, .013)])   # the wings of the back
        for i in range(4): u = i / 3; put([X(.030, 1.635 - .10 * u, -.085), X(.105, 1.565 - .07 * u, -.100), X(.200, 1.540 - .03 * u, -.075), X(.285, 1.530 - .01 * u, -.040)], [(0, .015), (.5, .0235), (1, .014)])   # neck to shoulder
        put([X(.010, 1.492, .12), X(.095, 1.508, .11), X(.190, 1.522, .07), X(.275, 1.530, .01)], [(0, .019), (.5, .0165), (1, .018)], .15)   # collar bone
        put([X(.020, 1.05, -.13), X(.022, 1.22, -.15), X(.024, 1.38, -.16), X(.024, 1.56, -.11)], [(0, .024), (.5, .028), (1, .018)])
        for a, b in ((.35, .9), (.85, 1.35), (1.5, 1.9), (2.3, 2.5)): put([X(.10 * np.sin(a), 1.50, .11 * np.cos(a) - .01), X(.09 * np.sin((a + b) / 2), 1.57, .10 * np.cos((a + b) / 2)), X(.09 * np.sin(b), 1.67, .09 * np.cos(b))], [(0, .014), (.5, .0205), (1, .015)])   # neck
        for a in (.5, 1.1, 1.7, 2.4): put([X(.20 * np.sin(a), 1.02, .15 * np.cos(a)), X(.20 * np.sin(a + .1), .95, .15 * np.cos(a + .1)), X(.17 * np.sin(a + .1), .87, .13 * np.cos(a + .1))], .024)
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]) * sst(1.64 + dy, 1.55 + dy, P[:, 1] - .3 * np.maximum(np.abs(P[:, 0]) - .1, 0)), Neck=lambda P: sst(1.55 + dy, 1.62 + dy, P[:, 1]) * sst(1.72 + dy, 1.64 + dy, P[:, 1]) * (np.abs(P[:, 0]) < .14), Head=lambda P: sst(1.64 + dy, 1.72 + dy, P[:, 1]),
            UpperArm_L=lambda P: .6 * sst(.20, .33, P[:, 0]) * sst(1.28 + dy, 1.40 + dy, P[:, 1]), UpperArm_R=lambda P: .6 * sst(.20, .33, -P[:, 0]) * sst(1.28 + dy, 1.40 + dy, P[:, 1]))
    K.wT = wT; c = py(0, 1.30, .05); vined(K, 'trunk', lambda P: smax(f(P), P[:, 1] - 1.66 - dy, .01), L, (-.36, .86 + dy, -.25), (.36, 1.68 + dy, .25), 3500, wT, h=.0054, res=1.1, heart=lambda P: np.exp(-(np.linalg.norm((P - c) * [1, .8, .6], axis=1) / .17) ** 2))
    # the belt: three thick vines plaited round him, with the ends hanging
    def bp(a, off=0., y=0.): return A([np.sin(a) * .25, BELT + y, np.cos(a) * .2])
    B = []; n = 64
    for i in range(3):
        a = np.linspace(0, 2 * pi, n, endpoint=False); w = a * 7 + i * 2 * pi / 3; p = np.stack([np.sin(a) * .24, BELT - .020 - .012 * np.cos(a) + .024 * np.sin(w) + dy, np.cos(a) * .19], 1); q = onto(f, p, 0.); g = grad(f, q, .004); q = q + g * (.034 + .013 * np.cos(w))[:, None]; B.append((np.vstack([q, q[:1]]), .0195))
    V = Vines(B)
    def beltp(t): q = V.near(t['P']); k = K.value(t) + .06 + .05 * Vines.strand(q); c = np.where((q.id % 3 == 0)[:, None], tone(k, 'vineolive'), np.where((q.id % 3 == 1)[:, None], tone(k, 'vinebrown'), tone(k + .03, 'vinegrey'))); return mix(c, c * [.5, .36, .42], .7 * np.exp(-((q.d2 - q.d) / .004) ** 2))
    K.add('belt', lambda P: V(P, .003, .10), (-.32, BELT - .12 + dy, -.28), (.32, BELT + .07 + dy, .28), 900, Wt(Hips=.7, Spine=.3), beltp, h=.0052, stuff={'grain': V.grain})

def arms(K):
    Wt, r, value = K.Wt, K.rng, K.value
    for s, l in K.L.items():
        x, U, F, big = l.x, l.U, l.F, l.big; L = []; f = l.arm; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; uo = lambda t, th, R=.11: U.at(t, R * np.sin(th), R * np.cos(th)); fo = lambda t, th, R=.09: F.at(t, R * np.sin(th), R * np.cos(th)); j = lambda: r.uniform(-.004, .004, 3)
        out = np.arctan2(x * U.x[0], x * U.z[0]); put = lambda pts, rad, sink=.3: L.append(lie(f, [p + j() for p in pts], rad, sink))
        top = l.Sh + A([-.05 * x, .085, 0])
        for i in range(7):   # the shoulder: a fan from the collar bone over the top, gathered halfway down the arm
            a = -1.5 + 3.0 * i / 6; put([l.Sh + A([-.055 * x, .075 + .02 * np.cos(a), .10 * np.sin(-a)]), l.Sh + A([.055 * x * np.cos(a) + .01 * x, .070, .12 * np.sin(-a)]), uo(.22, out + a * .75 * x, .13), uo(.56, out + a * .22 * x, .10)], [(0, .013), (.5, .0245), (1, .012)])
        for a, w in ((-1.15, .0215), (-.58, .0245), (.0, .028), (.56, .0245), (1.1, .0215)): put([uo(.18, a), uo(.45, a * 1.15, .12), uo(.78, a * .7), uo(1.02, a * .4, .08)], [(0, .013), (.45, w), (1, .013)])
        for a, w in ((-1.1, .0215), (-.55, .0245), (.0, .027), (.55, .0245), (1.1, .0215)): put([uo(.12, pi + a), uo(.45, pi + a * 1.1, .12), uo(.80, pi + a * .6), uo(1.0, pi + a * .3, .08)], [(0, .013), (.4, w), (1, .013)])
        for i in range(8): a = i * 2 * pi / 8 + .2; put([uo(.93, a, .08), fo(.10, a + .15 * x), fo(.32, a + .40 * x), fo(.66, a + .80 * x), fo(1.02, a + 1.05 * x, .06)], [(0, .014), (.35, .0235), (.7, .0180), (1, .0125)])
        turns = 2.6 if x < 0 else 1.9; q = np.linspace(0, 1, 34); co = onto(f, [fo(1.0 - .98 * u, 2 * pi * turns * u * x + .8, .10) for u in q], .016); L.append((co, [(0, .010), (.1, .0155), (.8, .0145), (1, .006)]))
        if x < 0: q = np.linspace(0, 1, 26); L.append((onto(f, [fo(.95 - .75 * u, -2 * pi * 1.4 * u * x + 3.2, .10) for u in q], .018), [(0, .010), (.15, .0125), (1, .006)]))
        q = np.linspace(0, 1, 20); L.append((onto(f, [uo(.98 - .62 * u, 2 * pi * 1.1 * u * x + 1., .11) for u in q], .013), [(0, .011), (.5, .0125), (1, .005)]))
        wA = Wt(**{ua: lambda P, U=U, F=F: sst(.10, -.10, F(P)[0]) * sst(-.38, .05, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.10, .10, F(P)[0]) * sst(1.06, .96, F(P)[0]), 'Hand_' + s: lambda P, F=F: sst(.96, 1.06, F(P)[0]), 'Chest': lambda P, U=U: .8 * sst(.05, -.38, U(P)[0])}); l.wA = wA
        lo, hi = around([l.Sh, l.El, F.at(1.05)], .145); vined(K, 'arm' + s, f, L, lo, hi, 1780, wA, h=.0054, hue=3 if x > 0 else 0)
        # the hand: roots for fingers, but a man's hand, half open
        hs = S['hand'] * (1. if x > 0 else 1.05); a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; Wr = l.Wr; K.grips[s] = (Wr + a * .088 * S['hand'], a, g, p); R_ = np.stack([a, g, p], 1)
        fing = [[(.020, y * .55, -.006), (.082, y, -.020), (.126 * k, y * 1.20, -.014 + 2 * y * y), (.160 * k, y * 1.30, .006 + .10 * y), (.190 * k, y * 1.34, .032 + .18 * y)] for y, k in ((-.048, .90), (-.0165, 1.0), (.0155, 1.04), (.047, .97))]; th_ = [(.000, .030, .000), (.040, .066, .012), (.078, .082, .030), (.112, .080, .052)]
        H = Vines([(A(v), [(0, .012), (.28, .0150), (.42, .0168), (.52, .0128), (.66, .0148), (.76, .0118), (.88, .0112), (1, .0050)]) for v in fing] + [(A(th_), [(0, .016), (.4, .0215), (.62, .0175), (.74, .0190), (1, .0085)]), (A([(-.03, -.030, -.014), (.02, -.012, -.030), (.07, .020, -.032)]), .0125), (A([(-.03, .030, -.012), (.02, .014, -.030), (.07, -.026, -.032)]), .0125), (A([(-.01, -.046, .0), (.0, -.02, .034), (.0, .02, .034), (-.01, .046, .002), (-.005, .02, -.034), (-.012, -.02, -.034), (-.02, -.046, .0)]), .0115)], .006)
        def hand(P, H=H, Wr=Wr, R_=R_, hs=hs): q = (P - Wr) @ R_ / hs; return blend(.005, blend(.02, rbox(q, (.042, 0, -.006), (.038, .046, .018), .016), cap(q, (-.03, 0, 0), (.03, 0, -.004), .034, .034)), H(q, .003, .08)) * hs
        def handp(t, H=H, Wr=Wr, R_=R_, hs=hs):
            q = (t['P'] - Wr) @ R_ / hs; v = H.near(q); k = value(t) + .05; c = tone(k + .05 * Vines.strand(v), 'vinebrown'); c = np.where((v.id % 3 == 1)[:, None], tone(k + .04, 'vinegrey'), c); tip = sst(.72, .95, v.s / H.long[v.id]) * (v.id < 5); c = mix(c, tone(k - .10, 'rind'), .8 * tip); c = mix(c, c * [.5, .36, .42], .7 * np.exp(-((v.d2 - v.d) / .004) ** 2)); glow(c, .6 * sst(.55, .2, t['ao'])); return c
        cl = lambda P, Wr=Wr, R_=R_, hs=hs: (lambda q: sst(.066, .100, q[:, 0]) * sst(.064, .050, q[:, 1]))((P - Wr) @ R_ / hs); wH = Wt(**{'Claw' + s: cl, 'Hand_' + s: lambda P, cl=cl: 1 - cl(P) + 1e-4})
        lo, hi = around([Wr - a * .05] + [Wr + R_ @ (A(v) * hs) for f_ in fing + [th_] for v in f_], .036); K.add('hand' + s, hand, lo, hi, 900, wH, handp, h=.0046, res=1.15, stuff={'grain': lambda P, H=H, Wr=Wr, R_=R_, hs=hs: H.grain((P - Wr) @ R_ / hs)})
        # a vine that has come loose from the coil and hangs from his wrist
        k0 = [b[2] for b in K.bones if b[0] == 'Lash' + s][0]; st = F.at(.86, 0, 0); cu = [st, k0, k0 + [.006, -LASH[0] * .5, .012], k0 + [-.004, -LASH[0], .0], k0 + [.006, -LASH[0] - .09, .010], k0 + [.030 * x, -LASH[0] - .15, .016], k0 + [.040 * x, -LASH[0] - .135, .034]]; cv = [st + [0, 0, -.02], k0 + [-.016, -.03, -.03], k0 + [-.022, -.12, -.022], k0 + [-.008, -.19, -.030]]; W = Vines([(A(cu), [(0, .013), (.6, .0105), (1, .0045)]), (A(cv), [(0, .011), (1, .004)])]); l.lash = A(cu), A(cv)
        yl = lambda P, k0=k0: k0[1] - P[:, 1]; wl = Wt(**{fa: lambda P: sst(.03, -.02, yl(P)) + 1e-4, 'Lash' + s: lambda P: sst(-.02, .03, yl(P)) * sst(LASH[0] + .04, LASH[0] - .04, yl(P)), 'Lash' + s + 'T': lambda P: sst(LASH[0] - .04, LASH[0] + .04, yl(P))}); l.wl = wl; lo, hi = around(np.vstack([cu, cv]), .025)
        K.add('lash' + s, lambda P, W=W: W(P, .003, .10), lo, hi, 220, wl, lambda t: tone(value(t) + .10, 'vineolive'), h=.0046, stuff={'grain': W.grain})

def legs(K):
    Wt, r, value = K.Wt, K.rng, K.value
    for s, l in K.L.items():
        x, T, Q = l.x, l.T, l.Q; L = []; f = l.leg; wl, ws, wf = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s; to = lambda t, th, R=.15: T.at(t, R * np.sin(th), R * np.cos(th)); qo = lambda t, th, R=.12: Q.at(t, R * np.sin(th), R * np.cos(th)); j = lambda: r.uniform(-.004, .004, 3); put = lambda pts, rad, sink=.3: L.append(lie(f, [p + j() for p in pts], rad, sink))
        for a, w, e in ((-.85, .026, .95), (-.30, .030, 1.0), (.25, .030, 1.0), (.80, .027, .96), (1.45, .024, 1.0), (2.1, .027, 1.02), (2.75, .029, 1.02), (-2.9, .029, 1.02), (-2.2, .027, 1.0), (-1.5, .024, .98)): put([to(-.08, a * .95), to(.30, a), to(.66, a * .96), to(e, a * .85 if abs(a) < 1.2 else a, .11)], [(0, .016), (.45, w), (1, .014)])
        for i in range(9): a = i * 2 * pi / 9 + .1; b = .026 if abs((a + pi) % (2 * pi) - pi) > 1.7 else .0205; put([qo(-.03, a, .10), qo(.24, a + .10 * x), qo(.60, a + .30 * x), qo(1.06, a + .50 * x, .08)], [(0, .014), (.32, b), (.75, .0165), (1, .014)])
        q = np.linspace(0, 1, 34); L.append((onto(f, [qo(1.0 - 1.0 * u, -2 * pi * 2.1 * u * x + .5, .11) for u in q], .015), [(0, .012), (.1, .0155), (.8, .0140), (1, .006)])); q = np.linspace(0, 1, 30); L.append((onto(f, [to(.96 - .80 * u, 2 * pi * 1.0 * u * x + 2.2, .15) for u in q], .015), [(0, .010), (.3, .0155), (1, .007)]))
        wL = Wt(**{'Hips': lambda P, T=T: sst(.22, -.12, T(P)[0]), wl: lambda P, T=T, Q=Q: sst(-.12, .22, T(P)[0]) * sst(.10, -.10, Q(P)[0]) + 1e-3, ws: lambda P, Q=Q: sst(-.10, .10, Q(P)[0]) * sst(1.06, .90, Q(P)[0]), wf: lambda P, Q=Q: sst(.90, 1.06, Q(P)[0])}); l.wL = wL
        lo, hi = around([T.at(-.1), l.Kn, Q.at(1.05)], .15); vined(K, 'leg' + s, f, L, lo, hi, 1560, wL, h=.0062, hue=5 if x > 0 else 2, res=.9)
        # a man's bare foot, grown from roots
        yaw = .16 * x; d = A([np.sin(yaw), 0, np.cos(yaw)]); n = np.cross([0, 1., 0], d) * x; o = A([l.An[0], 0, l.An[2]]); at = lambda u, v, y: o + d * u + n * v + A([0, y, 0])   # forward, outward, up
        toes = [[at(-.02, -.018, .085), at(.06, -.030, .070), at(.145, -.042, .036), at(.200, -.046, .022), at(.238, -.044, .016)]] + [[at(-.02, -.010 + .010 * i, .082 - .008 * i), at(.06, -.012 + .018 * i, .062 - .008 * i), at(.140 - .012 * i, -.010 + .0235 * i, .034 - .002 * i), at(.188 - .018 * i, -.008 + .0255 * i, .021), at(.216 - .021 * i, -.006 + .0260 * i, .013)] for i in range(4)]
        G = Vines([(A(v), [(0, .016), (.35, .0225), (.62, .0235), (.80, .0185), (.92, .0215), (1, .0145)] if i == 0 else [(0, .014), (.35, .0190), (.62, .0180), (.80, .0140), (.92, .0160), (1, .0105)]) for i, v in enumerate(toes)] + [(A([at(-.05, -.03, .05), at(-.085, 0, .035), at(-.05, .036, .045), at(.01, .050, .034), at(.08, .066, .024)]), .019), (A([at(-.02, -.046, .10), at(.030, -.01, .092), at(.01, .044, .085), at(-.05, .04, .07)]), .014)], .008)
        def foot(P, G=G, at=at): d_ = blend(.03, ell(P, at(-.046, 0, .040), (.045, .044, .046)), cap(P, at(0, 0, .11), at(-.01, 0, .060), .046, .050), cap(P, at(-.03, .002, .046), at(.110, .010, .024), .046, .036)); return smax(blend(.008, d_, G(P, .005, .10)), -P[:, 1] - .002, .006)
        def footp(t, G=G): v = G.near(t['P']); k = value(t) + .07; c = tone(k + .05 * Vines.strand(v), 'vinebrown'); c = np.where((v.id % 2 == 1)[:, None], tone(k + .04, 'vinegrey'), c); c = mix(c, c * [.5, .36, .42], .7 * np.exp(-((v.d2 - v.d) / .005) ** 2)); return mix(c, tone(k - .14, 'rind'), .6 * sst(.045, .0, t['P'][:, 1]))
        lo, hi = around(np.vstack([v for v in toes] + [[at(-.09, 0, .03), at(0, 0, .14)]]), .05); lo[1] = -.02; K.add('foot' + s, foot, lo, hi, 600, Wt(**{wf: lambda P, Q=Q: sst(.90, 1.04, Q(P)[0]) + 1e-3, ws: lambda P, Q=Q: sst(1.04, .90, Q(P)[0])}), footp, h=.0054, res=.9, stuff={'grain': G.grain}); l.at = at

# ---------------------------------------------------------------- a man's face, grown in bark
def head(K):
    J, HC, H, hk, add, Wt, value = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value
    MOVE = {10: (0, 8.4, 4.4), 152: (0, -9.2, 5.2), 377: (1.7, -9.0, 4.9), 400: (3.2, -8.2, 3.6), 1: (0, -1.55, 8.3), 2: (0, -2.65, 6.3), 358: (1.95, -1.45, 4.8), 327: (1.45, -2.3, 5.5), 168: (0, 3.3, 5.3), 6: (0, 1.5, 6.9), 0: (0, -4.2, 6.1), 17: (0, -5.9, 5.9), 291: (2.75, -5.0, 4.1), 13: (0, -4.75, 5.7), 14: (0, -5.0, 5.7),
            397: (5.8, -5.8, -.1), 288: (6.7, -3.9, -1.9), 365: (4.8, -7.0, 1.4), 454: (7.5, .7, -2.2), 356: (7.6, 2.6, -1.8), 345: (6.7, .35, 2.6), 362: (1.85, 2.15, 3.4), 263: (5.25, 2.65, 2.4), 386: (3.5, 3.15, 3.9), 374: (3.5, 1.75, 3.6), 285: (1.35, 3.5, 5.7), 334: (4.3, 4.8, 5.0), 300: (6.6, 4.3, 2.9), 425: (4.1, -3.2, 3.2)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.8), (7.9, 9.8, 9.2)), ell(X, (0, -3.6, -.6), (5.8, 5.0, 4.8)))
    sm = .0120 * hk; FC = Face(H(0, .006, .050), sm, MOVE, crown); cm = FC.cm; K.FC = FC; BALL, RB = A([3.42, 2.38, 1.75]), 1.80
    LID = ringed(A([(1.70, 1.95), (2.3, 2.50), (3.1, 2.86), (3.9, 2.94), (4.7, 2.78), (5.25, 2.50), (4.7, 2.02), (3.9, 1.72), (3.0, 1.66), (2.2, 1.78)]), 90)
    part = lambda x: prof(x, [(0, -4.90), (1.4, -4.92), (2.8, -5.25)])
    def plates(q): W = q * [1, .30, 1] + .5 * np.stack([noise(q + 3, .22) - .5, 0 * q[:, 0], 0 * q[:, 0]], 1) * 3; return cells(W + 40, 2.3)[0]   # the bark is cracked into long plates
    def flow(q): x, y = np.abs(q[:, 0]), q[:, 1]; e = np.hypot((x - 3.5) / 1.3, y - 2.3); m = np.hypot(x / 1.6, y + 5); return x * 2.6 + 4.2 * np.exp(-(e / 2.1) ** 2) * (e / 2.1) * 2 + 3.2 * np.exp(-(m / 2.2) ** 2) * 2 + 2.4 * noise(q * [1, .25, 1], .55)   # grain that runs round the eyes and the mouth as it runs round a knot
    def skull(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 8.5) & (X[:, 1] > -9.5); e = X[near]; f = d[near]
        f = blend(.9, f, cap(e, (1.15, 3.55, 5.5), (4.5, 4.75, 4.35), .95, .62), cap(e, (4.5, 4.75, 4.35), (6.6, 4.2, 2.6), .62, .35)); f = blend(1.1, f, cap(e, (3.1, -.35, 4.75), (5.7, .70, 2.9), .80, .60))   # a heavy brow and high cheekbones
        f = smax(f, -ell(e, (3.45, 2.25, 5.2), (1.95, 1.02, 2.2)), .5); f = blend(.3, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .20))); ins = inside(e[:, :2], LID); f = np.where(e[:, 2] > 1.0, smax(f, ins, .10), f)
        f = blend(.4, f, ell(e, (1.25, -1.65, 5.6), (.78, .62, .80))); f = smax(f, -ell(e, (.74, -2.35, 5.95), (.42, .26, .62)), .12); f = blend(.35, f, cap(e, (0, -4.45, 5.65), (2.0, -4.75, 4.8), .42, .20), cap(e, (0, -5.38, 5.55), (1.8, -5.35, 4.8), .55, .24)); f = f + .20 * np.exp(-((e[:, 1] - part(e[:, 0])) / .16) ** 2) * sst(3.0, 2.2, e[:, 0]) * (e[:, 2] > 2.5)
        quiet = np.clip(np.exp(-(((e[:, 0] - 3.45) / 1.9) ** 2 + ((e[:, 1] - 2.3) / .9) ** 2)) + .6 * np.exp(-((e[:, 0] / 2.6) ** 2 + ((e[:, 1] + 5) / .9) ** 2)), 0, 1); cr = plates(q[near]); f = f + (.17 * np.exp(-(cr / .11) ** 2) - .04 * sst(.1, .6, cr)) * (1 - quiet) + .07 * np.sin(flow(q[near]) * 3.1) * (1 - .6 * quiet); d[near] = f
        return smax(d, -2.0 - q[:, 2], .4) * sm
    def facep(t):
        q = cm(t['P']); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.3, 2., z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); k = .46 + 1.0 * (k - .46) + .06; g = np.sin(flow(q) * 3.1); cr = plates(q); m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1))
        c = tone(k + .045 * g, 'rind'); c = mix(c, tone(k + .05, 'vinegrey'), .45 * sst(.45, .7, noise(t['P'] + 5, 17))); c = m(c, [.46, .30, .32], .62 * fr * np.exp(-(cr / .10) ** 2) * (1 - .8 * np.exp(-(((x - 3.45) / 1.9) ** 2 + ((y - 2.3) / .9) ** 2)) - .6 * np.exp(-((x / 2.6) ** 2 + ((y + 5) / .9) ** 2)))); c = m(c, [1.16, 1.12, 1.02], .5 * fr * sst(.3, .9, t['cv']))
        c = m(c, [1.08, .78, .58], .55 * fr * (spot(4.9, -.4, 1.7, 1.2) + spot(0, -1.6, 1.2, 1.2))); c = m(c, [.50, .34, .40], fr * (.75 * spot(3.45, 3.15, 2.3, .75) + .6 * spot(1.4, 2.4, .8, 1.3) + .45 * spot(3.5, 1.1, 1.8, .5))); c = m(c, [.30, .16, .18], .85 * fr * np.exp(-(((x - .76) / .42) ** 2 + ((y + 2.38) / .2) ** 2)) * (z > 4.6)); c = m(c, [.28, .15, .18], .9 * (z > 2.5) * sst(3.0, 2.5, x) * np.exp(-((y - part(x)) / .13) ** 2)); c = m(c, [.95, .68, .56], .5 * (z > 2.5) * sst(2.6, 1.8, x) * np.exp(-((y + 5.0) / .8) ** 4))
        i = inside(np.stack([x, y], 1), LID); return m(c, [.30, .16, .18], .8 * (z > 1.2) * np.exp(-((i + .18) / .28) ** 2))
    wH = Wt(Head=1); add('face', skull, H(-.125, -.150, .0), H(.125, .135, .175), 2100, wH, facep, h=.0027, res=2.5, squash=(1, 1, .5), soft=.0050, stuff={'grain': lambda P: (lambda q: np.stack([.0045 * flow(q), P[:, 1] * 1., P[:, 2]], 1))(cm(P))})
    for s, x in (('L', 1), ('R', -1)):
        at_ = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):   # lit from within like a lantern, but with a man's iris
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.42, 2.34; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), LID); a = np.arctan2(Y - iy, X - ix); c = tone(.34 - .10 * sst(.9, 1.9, np.abs(X - ix)), 'sap'); ir = tone(.62 + .20 * sst(.5, -.5, Y - iy) + .10 * np.sin(a * 13) * sst(.3, .6, r), 'sap'); c = mix(c, hexc('5a1a06'), sst(.84, .76, r)); c = mix(c, ir, sst(.74, .64, r)); glow(c, sst(.78, .60, r) * .9 + .25); c = mix(c, hexc('2a0a08'), sst(.34, .28, r)); c = c * (1 - .55 * sst(.45, .0, i))[:, None]; return mix(c, A([1, 1, .9]), sst(.19, .13, np.hypot(X - ix - .28 * x, Y - iy - .28)))
        add('eye' + s, lambda P, at_=at_: ell(P, at_, A([1, 1, 1.]) * RB * sm), at_ - RB * sm * 1.1, at_ + RB * sm * 1.1, 180, wH, eyep, h=.0022, res=2.2, stuff={'*': 'none'})
    # the back of the head, and the vines that come from the corners of his mouth
    def dome(P): return blend(.03, ell(P, H(0, .020, -.022), A([.112, .132, .128]) * hk), cap(P, H(0, -.03, -.03), H(0, -.14, -.02), .088 * hk, .084 * hk))
    K.dome = dome; L = []
    for x in (1, -1):
        for a in np.linspace(.35, 2.9, 7): e = np.linspace(.15, 1, 5); L.append(lie(dome, [H(.15 * np.sin(a) * np.sin(u * 2.0) * x, .02 + .17 * np.cos(u * 2.0), -.02 + .15 * np.cos(a) * np.sin(u * 2.0)) for u in e], .015, .42))
    vined(K, 'dome', lambda P: smax(dome(P), (P[:, 2] - HC[2]) / hk - .045 + 0 * P[:, 0], .01), [v for v in L], H(-.15, -.16, -.19), H(.15, .18, .08), 380, Wt(Head=lambda P: sst(-.15, -.08, (P[:, 1] - HC[1]) / hk) + .02, Neck=lambda P: sst(-.08, -.15, (P[:, 1] - HC[1]) / hk)), h=.0062, res=.6)
    m = lambda X, Y, Z, x: FC.m((X * x, Y, Z)); W = []
    for x in (1, -1): W += [(A([m(2.3, -5.0, 4.3, x), m(3.1, -4.9, 5.0, x), m(4.3, -5.4, 4.9, x), m(5.4, -6.9, 4.6, x), m(5.5, -8.8, 4.9, x), m(4.5, -9.9, 5.8, x), m(3.9, -9.0, 6.5, x)]), [(0, .010), (.3, .0105), (1, .0045)]), (A([m(2.2, -5.2, 4.4, x), m(3.0, -6.2, 5.3, x), m(3.3, -8.2, 5.9, x), m(2.5, -10.6, 6.3, x), m(2.9, -12.6, 6.5, x)]), [(0, .009), (.4, .0090), (1, .0040)])]
    M = Vines(W, .007); K.mouth = W; be = lambda P: sst(.0, -.10, P[:, 1] - HC[1] + .09); lo, hi = around(np.vstack([w[0] for w in W]), .03); K.be = be; add('mouthvines', lambda P: M(P, .002, .10), lo, hi, 340, Wt(Head=lambda P: 1 - .8 * be(P), Beard=lambda P: .8 * be(P)), lambda t: tone(value(t) + .12, 'vineolive'), h=.0036, res=1.2, stuff={'grain': M.grain})

# ---------------------------------------------------------------- bark
def bark(K):
    dy, py, Wt, value = K.up, K.py, K.Wt, K.value
    def jag(u, n, s): v = u * n + s; i = np.floor(v); f = v - i; h = lambda i: (np.sin(i * 12.9898 + s) * 43758.5453) % 1; return h(i) + (h(i + 1) - h(i)) * f   # an uneven broken edge
    def plate(name, f, P0, uv, half, tris, w, off=.026, th=.011, seed=0., h=.0052, lift=.016, res=1.):
        "a plate of bark that stands off a limb. uv: place -> how far along and across it, in metres from its middle. half: half its length and width"
        def g(P):
            u, v = uv(P); wa = noise(P + seed, 16) - .5; W = np.stack([v / .034 + 1.1 * wa, u / .092 + .8 * wa, 0 * u + seed * 3.3], 1); cr, c, _ = cells(W + 30, 1.); e = np.minimum(half[0] * (1 - .42 * jag(v / half[1], 3.3, seed + (u > 0) * 7)) - np.abs(u), half[1] * (1 - .26 * jag(u / half[0], 3.1, seed + 3 + (v > 0) * 5)) * np.sqrt(np.clip(1.15 - (u / half[0]) ** 2, .04, 1)) - np.abs(v)); return u, v, e, cr, c   # oak bark: long blocks, each at its own height, with deep cracks between
        def solid(P): u, v, e, cr, c = g(P); d = np.abs(f(P) - off - lift * sst(.05, .0, e) ** 2 * sst(0, half[0], np.abs(u))) - th - .0075 * (c - .5) + .0085 * np.exp(-(cr / .10) ** 2); return smax(d * .80, -e * .7, .005)
        def paint(t): u, v, e, cr, c_ = g(t['P']); k = value(t); k = .35 + .90 * (k - .46) + .12 * (c_ - .5); c = tone(k, 'barkgrey'); c = mix(c, tone(k + .02, 'rind'), .75 * sst(.45, .66, noise(t['P'] + seed, 15))); c = mix(c, c * [.34, .22, .26], .85 * np.exp(-(cr / .085) ** 2)); c = mix(c, tone(k + .16, 'rind'), .6 * sst(.008, .003, e)); m = sst(.55, .66, noise(t['P'] + seed + 4, 12)) * sst(.0, .6, t['N'][:, 1]); return mix(c, tone(k + .03, 'leafolive') * [.86, .84, .66], .6 * m)
        lo, hi = around([P0], max(half) + .07); K.add(name, solid, lo, hi, tris, w, paint, h=h, res=res, stuff={'grain': lambda P: np.stack([uv(P)[1], uv(P)[0], 0 * P[:, 0] + seed], 1)})
    for s, l in K.L.items():
        x = l.x; on = lambda L, t0, a0, R: (lambda P: (lambda t, r, th: ((t - t0) * L.L, ((th - a0 + pi) % (2 * pi) - pi) * R))(*L(P)))
        out = np.arctan2(x * l.F.x[0], x * l.F.z[0]); back = np.arctan2(*[(A([0, .5, -1.]) @ v) for v in (l.F.x, l.F.z)])
        plate('barkarm' + s, l.arm, l.F.at(.42, .07 * np.sin(out), .07 * np.cos(out)), on(l.F, .44, out, .080), (.125, .082), 300, Wt(**{'Forearm_' + s: 1}), seed=1.3 + x)
        plate('barkshin' + s, l.leg, l.Q.at(.42, 0, .07), on(l.Q, .42, .12 * x, .078), (.185, .078), 330, Wt(**{'Shin_' + s: 1}), seed=4.1 + x)
        plate('barkthigh' + s, l.leg, l.T.at(.56, .10 * x, .05), on(l.T, .60, .95 * x, .11), (.155, .085), 260, Wt(**{'Thigh_' + s: 1}), seed=7.7 + x, off=.028)
    l = K.L['L']   # his left shoulder is armoured with three overlapping plates; the right one is all leaves
    for i, (c, n, ha) in enumerate(((A([.300, 1.600, -.005]), A([.35, 1., .05]), (.105, .125)), (A([.395, 1.555, .0]), A([.9, .75, .05]), (.090, .135)), (A([.440, 1.455, .0]), A([1., .15, .05]), (.080, .120)))):
        c = c + [0, dy, 0]; n = nrm(n); d = nrm(A([1., -1.2, 0]) - n * (n @ A([1., -1.2, 0]))); w = np.cross(n, d); uv = lambda P, c=c, d=d, w=w: ((P - c) @ d, (P - c) @ w)
        def under(P, c=c, n=n, i=i): return np.where((P - c) @ n > -.09, blend(.04, K.body(P), l.arm(P)) - .018 * (2 - i), .2)
        plate('barkshoulder%d' % i, under, c, uv, ha, 330, Wt(UpperArm_L=(.35, .7, .95)[i], Chest=(.65, .3, .05)[i]), seed=2.2 + 3 * i, off=.030, th=.014, lift=.014)

# ---------------------------------------------------------------- leaves
def turned(K, B):
    "the paint of his leaves: each has a colour of its own and is turning to the next from its edge inward"
    def paint(t, side, i, x, y, h, dp):
        k = K.value(t); hu = B.hue[i].astype(int); sd = (np.sin(i * 78.233) * 43758.5453) % 1; c = np.zeros((len(x), 3)); inn = np.zeros_like(c); k = .42 + .74 * (k - .46) + .10 * (sd - .5) - (.02 if side > 0 else .13); zone = A(B.zone)[i]; k = k - .05 * (zone == 'hair') - .03 * (zone == 'kilt') - .04 * (hu == 0) + .17 * (zone == 'hair') * (side < 0)   # the backs of his crown are seen from behind him, against the light
        NEXT = (1, 2, 4, 1, 2); rib = np.abs(x); ax = np.abs(x); side_ = np.full(len(x), 9.)   # the side veins leave the middle one at an angle
        for j, n in enumerate(B.kinds):
            m = B.k[i] == j
            if m.any(): lo_ = kind(n).lobes; side_[m] = np.min([np.abs((ax[m] * lo[1] - (y[m] - b0) * lo[0]) / np.hypot(*lo)) + 9 * ((y[m] - b0) < -.02) for lo, b0 in [((a, b - b0), b0) for (a, b) in lo_ for b0 in [max(b - a * .9, .02)]]], 0)
        for n in range(5): m = hu == n; c[m] = 0; c = np.where(m[:, None], tone(k, HUES[n]), c); inn = np.where(m[:, None], tone(k + .05, HUES[NEXT[n]]), inn)
        nz = noise(t['P'] + 2, 24) - .5; c = mix(c, inn, .85 * sst(.05, .20, dp + .16 * nz + .07 * (sd - .5)))   # it turns from the edge inward
        v = np.maximum(sst(.022, .009, rib) * sst(1., .8, y), .8 * sst(.014, .006, side_) * sst(.0, .03, dp)); c = mix(c, tone(k + .16, 'leafgold' if side > 0 else 'leafrust'), .62 * v); c = mix(c, c * [.66, .50, .52], .45 * sst(.05, .02, np.abs(side_ - .0)) * (1 - v) * sst(0, .03, dp) + .35 * sst(.06, .03, rib) * (1 - v))
        c = mix(c, c * [.58, .40, .44], .7 * sst(.030, .006, dp) + .55 * sst(.24, .0, y)); spot = sst(.70, .78, noise(t['P'] + 9, 70)) * sst(.4, .6, noise(t['P'] + 5, 15)); c = mix(c, tone(k - .20, 'leafrust'), .6 * spot); glow(c, .55 * v); return c
    return paint

def foliage(K):
    J, HC, H, hk, dy, py = K.J, K.HC, K.H, K.hk, K.up, K.py; r = np.random.default_rng(23); L = []
    def leaf(kind_, root, d, n, size, hue, zone, curl=None, fold=None): L.append((kind_, A(root, float), A(d, float) + r.normal(0, .10, 3), A(n, float) + r.normal(0, .12, 3), size * r.uniform(.90, 1.12), r.uniform(.10, .34) if curl is None else curl, r.uniform(.10, .30) if fold is None else fold, hue, zone))
    pick = lambda *w: float(r.choice(5, p=A(w, float) / sum(w)))   # red, orange, gold, rust, olive
    # hair: rows that grow from the brow and sweep up and back, so that from in front he wears a crown of leaves
    for row, (el, n, a0, a1, size, rise) in enumerate(((.42, 7, 0, 1.30, .170, .95), (.74, 6, .16, 1.75, .195, .78), (1.08, 5, .2, 2.8, .210, .55), (.66, 3, 2.0, 2.95, .215, .0), (1.38, 4, .25, 1.55, .180, .38), (1.24, 3, 2.15, 3.02, .200, .0), (.30, 4, 1.85, 2.98, .210, -.2), (-.06, 4, 1.80, 2.95, .205, -.5), (-.40, 3, 2.05, 2.9, .195, -.8))):
        for i in range(n):
            a = (a0 + (a1 - a0) * (i + .5 * 0) / (n - 1)) if row else -a1 + 2 * a1 * i / (n - 1)
            for x in ((1,) if row == 0 else (1, -1)):
                an = a * x + r.normal(0, .05); ce = np.cos(el); nr = nrm(A([np.sin(an) * ce, np.sin(el), np.cos(an) * ce])); ri = rise + (-.75 - rise) * sst(1.25, 2.35, a); p = onto(K.dome, HC + A([0, .02, -.02]) * hk + nr * .15, -.006)[0]; away = A([np.sin(an) * .55, 0, np.cos(an) * .25 - .55]); d = A([0, ri, 0]) + away * (1.1 - .3 * max(ri, 0)) + nr * .36; leaf(r.choice(['ivy', 'vine', 'beech', 'ivy']), p, d, nr + A([0, .35, 0]), size, pick(3, 3.2, 2.2, .7, .4), 'hair', curl=r.uniform(.15, .45))
    for el, d in ((1.30, (.1, .10, -1.)), (1.05, (-.1, -.45, -1.))): nr = A([0, np.sin(el), -np.cos(el)]); leaf('ivy', onto(K.dome, HC + A([0, .02, -.02]) * hk + nr * .15, -.006)[0], d, nr, .20, 1, 'hair')   # where the two sides part
    m = lambda X, Y, Z: K.FC.m((X, Y, Z))
    for x in (1, -1):
        for X, Y, Z, d, size, kd, hue in ((1.5, 4.2, 5.9, (.85, .42, .30), .118, 'long', 1), (3.6, 5.0, 5.2, (.95, .50, .05), .112, 'long', 2), (1.0, -3.3, 6.6, (.95, -.42, .32), .098, 'long', 2), (1.6, -3.5, 6.1, (.72, -.85, .30), .105, 'long', 1)): leaf(kd, m(X * x, Y, K.FC.surface(X * x, Y) + .75), (d[0] * x, d[1], d[2] + .12), (.15 * x, .25, 1.), size, hue, 'brow', curl=.12, fold=.2)   # eyebrows and moustache
        for X, Y, Z, d, size, hue in ((7.5, 4.6, 1.2, (.45, -.55, -.55), .150, 1), (7.6, 2.6, .6, (.42, -.80, -.35), .145, 0), (7.3, .6, -.4, (.60, -.75, .0), .135, 1), (7.0, -1.8, .2, (.50, -.90, .10), .150, 0), (6.1, -4.2, 2.2, (.38, -1., .25), .150, 1), (5.3, -6.2, 3.4, (.26, -1., .30), .165, 0), (3.9, -7.4, 4.5, (.20, -1., .34), .185, 2), (2.1, -7.6, 5.5, (.09, -1., .30), .205, 1), (6.6, -3.2, .2, (.6, -.8, -.1), .150, 3), (4.7, -7.6, 2.4, (.3, -1., .1), .185, 0), (2.6, -8.9, 4.0, (.14, -1., .16), .215, 3)): leaf('ivy' if r.random() < .55 else 'beech', m(X * x, Y, Z), (d[0] * x, d[1], d[2]), (.55 * x * (X / 7), .18, 1.), size, hue, 'beard', curl=r.uniform(.05, .22))
    leaf('ivy', m(0, -7.4, 6.0), (0, -1., .30), (0, .2, 1), .175, 2, 'beard', curl=.1); leaf('beech', m(0, -8.8, 5.0), (0.02, -1., .16), (0, .2, 1), .235, 0, 'beard', curl=.1)
    # a coat of leaves over the shoulders and the upper back, open in front
    top = lambda P: blend(.05, K.body(P), K.L['L'].arm(P * [1, 1, 1]), K.L['R'].arm(P))
    c = py(0, 1.56, -.03)
    for row, (R, n, a0, size) in enumerate(((.15, 5, .75, .185), (.225, 7, .88, .205), (.300, 8, .98, .220), (.380, 8, 1.10, .225))):
        for i in range(n):
            for x in (1, -1):
                a = (a0 + (pi - a0) * (i + .35 * (row % 2)) / (n - .65)) * x
                if abs(a) > pi: continue
                sd = np.abs(np.sin(a)); p = c + A([np.sin(a) * R * 1.02, .10 - .55 * max(R - .22, 0) * (1 - .55 * sd), np.cos(a) * R * .66])
                if x > 0 and .9 < abs(a) < 2.25 and R > .2: continue   # the plates are here
                q = onto(top, p, .022 + .006 * row * 0)[0]; g = grad(top, q[None], .01)[0]; d = A([np.sin(a), -.55 - .8 * (row > 2), np.cos(a) * .8]); d = d - g * (d @ g) + g * .30; leaf(r.choice(['vine', 'oak', 'ivy', 'vine']), q, d, g + A([0, .25, 0]), size, pick(4, 3, 1.3, 1, .35) if row < 4 else pick(4, 1.5, .5, 2, .3), 'coat')
    for i in range(18):   # down the middle of his back, narrowing to the belt
        v = (i // 3) / 5; u = (i % 3 - 1) + .35 * ((i // 3) % 2) - .17; p = py(u * .105 * (1.15 - .55 * v), 1.50 - .36 * v, -.2); q = onto(top, p, .020)[0]; leaf(r.choice(['oak', 'vine', 'beech']), q, (u * .22, -1., -.24), (u * .2, .25, -1.), .215, pick(4, 2, .8, 2, .4), 'cape', curl=.05)
    for X in (-.032, .045): q = onto(top, py(X, 1.53 + X * .3, -.2), .024)[0]; leaf('vine', q, (X * 3, -1., -.22), (X, .3, -1.), .215, 0 if X > 0 else 1, 'cape', curl=.05)   # over the join of the two
    # about his hips
    for row, (y, n, size, tilt) in enumerate(((1.005, 13, .300, .26), (1.022, 12, .250, .42), (1.040, 11, .165, .70))):
        for i in range(n): a = 2 * pi * (i + .5 * row) / n + r.normal(0, .04); p = onto(K.body, py(np.sin(a) * .22, y, np.cos(a) * .17), .022 + .010 * row)[0]; o = A([np.sin(a), 0, np.cos(a)]); leaf('oak' if row == 0 else r.choice(['oak', 'vine', 'long', 'beech']), p, o * tilt + [0, -1., 0], o + [0, .25, 0], size, (pick(1.5, 1, .3, 4, 1.), pick(3, 2, .6, 2, .5), pick(1.5, 3, 2, .6, .4))[row], 'kilt', curl=r.uniform(-.05, .14))
    # a few on his limbs, where the coiled vines sprout
    for s, l in K.L.items():
        x = l.x
        def sprout(F, f, t, a, size, d, zone, kd='ivy'): p = onto(f, F.at(t, .1 * np.sin(a), .1 * np.cos(a)), .016)[0]; g = grad(f, p[None], .01)[0]; leaf(kd, p, F.y * d + g * .75, g + F.y * -d * .5, size, pick(3, 3, 2, .6, .6), zone)
        for t, a, z in ((.90, .5, .105), (.84, 2.4, .11), (.80, -1.4, .10), (.20, 1.7, .11), (.12, -2.0, .12)): sprout(l.F, l.arm, t, a * x, z, -1., 'fore' + s)
        for t, a, z in ((.52, .2, .10), (.66, 2.6, .11)): sprout(l.U, l.arm, t, a * x, z, 1., 'upper' + s)
        for t, a, z in ((.90, .9, .12), (.86, -.9, .115), (.90, 2.6, .12), (.84, -2.4, .115), (.10, 1.5, .11), (.16, -2.7, .12)): sprout(l.Q, l.leg, t, a * x, z, -1., 'shin' + s)
        cu, cv = l.lash; leaf('ivy', cu[3], (.6 * x, -.7, .3), (.2, .2, 1), .100, 1, 'lash' + s); leaf('beech', cu[4], (-.6 * x, -.7, .2), (0, .2, 1), .100, 0, 'lash' + s); leaf('ivy', cv[3], (.1, -1., -.3), (0, .2, -1), .100, 2, 'lash' + s)
    c = K.climb; d = nrm(np.gradient(c, axis=0)); g = grad(K.body, c, .01)
    for u, side, size, hue, kd in ((.16, -1, .105, 2, 'ivy'), (.30, 1, .120, 1, 'vine'), (.43, -1, .115, 0, 'ivy'), (.57, 1, .110, 2, 'ivy'), (.70, -1, .125, 1, 'vine')): i = int(u * (len(c) - 1)); o = nrm(np.cross(d[i], g[i])) * side; leaf(kd, c[i] + g[i] * .022, o * .8 + d[i] * .25 + g[i] * .30 + A([0, -.35, 0]), g[i] + A([0, .25, 0]), size, hue, 'climb')
    B = K.leaves = Leaves(L); ix = {b[0]: i for i, b in enumerate(K.bones)}; zn = {z: A([q == z for q in B.zone]) for z in set(B.zone)}
    def w(B, i, P):
        o = np.zeros((len(P), len(K.bones))); ro = B.o[i]
        def give(z, **k):
            m = zn[z][i]
            if m.any():
                W = K.Wt(**k)(ro[m]); o[m] = W
        m = zn['climb'][i]; o[m] = K.wT(ro[m]) if m.any() else o[m]
        give('hair', Head=1); give('brow', Head=1); give('beard', Head=lambda Q: 1 - .75 * K.be(Q - [0, .05, 0]), Beard=lambda Q: .75 * K.be(Q - [0, .05, 0]) + 1e-4)
        arm = lambda x: (lambda Q: .95 * sst(.17, .40, Q[:, 0] * x)); cp = lambda Q: .8 * sst(1.50 + dy, 1.28 + dy, Q[:, 1]) * (Q[:, 2] < -.05); give('coat', Chest=lambda Q: 1 - arm(1)(Q) - arm(-1)(Q) + 1e-4, UpperArm_L=arm(1), UpperArm_R=arm(-1)); give('cape', Chest=lambda Q: 1 - cp(Q) + 1e-4, Cape=lambda Q: cp(Q) * sst(1.20 + dy, 1.36 + dy, Q[:, 1]), CapeTip=lambda Q: cp(Q) * sst(1.36 + dy, 1.20 + dy, Q[:, 1]))
        m = zn['kilt'][i]
        if m.any():   # these bend: their roots stay at the belt and their tips go with the thigh under them
            v = sst(.0, .16, ro[m][:, 1] - P[m][:, 1]); Q = ro[m]; a = np.arctan2(Q[:, 0], Q[:, 2]); fr = np.exp(-(a / .55) ** 2); bk = np.exp(-((np.abs(a) - pi) / .9) ** 2); th_ = (1 - fr) * (1 - .8 * bk); W = np.zeros((m.sum(), len(K.bones))); W[:, ix['Hips']] = 1 - .9 * v; W[:, ix['KiltF']] = .9 * v * fr; W[:, ix['KiltB']] = .9 * v * bk * .8; W[:, ix['Thigh.L']] = .9 * v * th_ * (Q[:, 0] > 0); W[:, ix['Thigh.R']] = .9 * v * th_ * (Q[:, 0] <= 0); o[m] = W / W.sum(1, keepdims=True)
        for s in 'LR': l = K.L[s]; give('fore' + s, **{'Forearm_' + s: 1}); give('upper' + s, **{'UpperArm_' + s: 1}); give('shin' + s, **{'Shin_' + s: 1}); m = zn['lash' + s][i]; o[m] = l.wl(ro[m]) if m.any() else o[m]
        return o
    B.parts(K, 'leaves', w, turned(K, B), back=.42, res=.85); print(len(L), 'leaves')

if __name__ == '__main__': finish('Greenman', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
