"""MacCrimmon, a piper from the isle of Skye, about 1622. In the tale of the Cave of Gold a piper walks into the cave playing, and those above hear him wish for three hands, two for the pipes and one for the sword
("Och ochan mi, 's mi gun tri lamhan"). Here the fairies gave him the third.  python piper.py out.pkl [final]

From the references. John Taylor, the Water Poet, saw the Highlanders hunt at Braemar in 1618 and wrote down what they wore: shoes with but one sole, stockings "which they call short hose" of a warm stuff of divers
colours called tartan, garters that were bands or wreaths of hay or straw, a plaid about their shoulders, a handkerchief knitted with two knots about their neck, and flat blue caps. George Buchanan in 1582 says that
they love striped cloth, purple and blue above all. So his plaid is purple and blue. It is one long piece: pleated round him and belted, and what is left over goes up across his back and is pinned on his left shoulder with a silver brooch.
The shirt is the wide-sleeved linen one dyed with saffron. His sword is the kind carved on the tomb of Alasdair Crotach MacLeod at Rodel (1528): arms that slope toward the point and end in four rings. The MacLeods were the MacCrimmons' own chiefs.
The pipes lie under his left arm. Of the three drones, the big one is next to his head, as in the painting of the piper of Clan Grant (Waitt, 1714), and they have rings of horn and lines of tin let into the wood.
The chanter is silver: that too was a fairy's gift in one of the tales about the family.
He is modelled with the pipes beside him (ASIDE), so that no shadow of them is baked onto him. The animations put them under his arm."""
from common import *
from scipy.spatial.transform import Rotation as Ro
from face import Face, inside, ringed
from surface import MATERIAL, FEEL
S = dict(hand=1.10, grip=1.10 * .112 / .088, head=1.10, leg=1.08, wide=1.02, arm=1.02, sunk=.0, ahead=.014, tris=.425)
RAMPS.update(heather=['170a26', '2e1446', '4f2673', '743d9a', '9c62c0', 'c99ae0', 'f4dffb'], azure=['0a1030', '14255c', '1f4494', '326ac2', '5e9ae2', 'a2ccf6', 'e6f5ff'], saffron=['3c1606', '7c3a0a', 'ba6a12', 'de9422', 'f2ba40', 'fadd88', 'fff7d6'],
             russet=['260a0c', '551a12', '8c3218', 'bc5226', 'dc7c42', 'f2b280', 'ffe8cc'], oat=['4a3830', '7e6650', 'b09674', 'd6c09a', 'ecdcbc', 'f8f0dc', 'ffffff'], umber=['120a0c', '2a1814', '48291c', '6a4028', '92603c', 'c29468', 'efd2a8'],
             ginger=['2e0a0c', '661a10', 'a43812', 'd65e1c', 'f0883a', 'fbb678', 'ffe8c8'], ruddy=['581c2a', '9c463c', 'd07c5a', 'eea27c', 'fbc6a2', 'ffe0c8', 'fff6ec'], tan=['2a140e', '5a301c', '8e5830', 'ba8248', 'dcac70', 'f2d4a4', 'fff2da'],
             ebony=['0c0608', '20100f', '3c1f18', '5c3424', '845238', 'b88860', 'ecd0a8'], horn=['5a4632', '8e7656', 'c0aa82', 'e2d2ae', 'f4ead0', 'fdf8ea', 'ffffff'], juniper=['08201c', '103a2c', '1e5a3a', '377e4a', '64a866', 'a6d49c', 'e8fadc'],
             ghost=['1c4a10', '3c8418', '6cba28', '9ce03c', 'c8f45a', 'e8ffa6', 'fcffec'])
FEEL.update(silk=(.50, 0), ghost=(.50, 0)); MATERIAL.update(heather='wool', azure='wool', saffron='linen', russet='wool', oat='wool', umber='leather', ginger='hair', ruddy='skin', tan='leather', ebony='wood', horn='bone', juniper='leaf', ghost='ghost')
def turn(y, p, r): return Ro.from_euler('YXZ', [y, p, r]).as_matrix()
def shade(c, by, k):
    "darker or warmer by so much, where k is 1. Only the colour changes, not how the thing shines"
    return c if NOW['skin'] is not None and NOW['skin'].feel else mix(c, c * by, k)
def dull(c, by): return c + [by, 0, 0] if NOW['skin'] is not None and NOW['skin'].feel else c
F = .86                                   # how deep his body is for its width
WAIST, HEM, TOPK = 1.030, .545, 8         # on a body with legs of length 1, like py below; and how many bones carry the kilt
ASIDE = A([1.25, 0., 0.])                 # where the pipes are while he is modelled. rig.py puts them back
BESIDE = ('Pipes', 'Squeeze', 'Chanter', 'Blow', 'Drones', 'Ribbon', 'RibbonT')
UP = (S['leg'] - 1) * .95

# ---------------------------------------------------------------- the pipes, where they are when he plays: next to his chest in its own space. The animations read these too
def up_(x, y, z): return A([x, y + UP, z])
BAG = curve([up_(.275, 1.075, -.175), up_(.325, 1.120, -.080), up_(.340, 1.165, .040), up_(.285, 1.225, .165), up_(.185, 1.262, .262), up_(.112, 1.268, .318)], 30)
STOCK, SOLE = up_(.108, 1.285, .318), up_(.040, .905, .408)     # the chanter: where it leaves the bag, and its end
BLOW, LIPS = up_(.172, 1.280, .285), up_(.004, 1.658, .176)     # the blowpipe
DRONES = [(up_(.212, 1.262, .212), A([.050, .330, -.150]), 1.06), (up_(.252, 1.250, .180), A([.096, .330, -.142]), .74), (up_(.290, 1.232, .142), A([.142, .330, -.132]), .70)]   # where each begins, which way it points, how long
RIB = DRONES[0][0] + nrm(DRONES[0][1]) * .98                     # where the ribbons are tied

def own(J, HC):
    "his own bones: the kilt all round, the loose end of the plaid, what hangs from the belt, his cheeks, his fingers, and the pipes"
    h, c = J['hips'], J['chest']; w = h + A([0, .045, 0]); B = [('Kilt%d' % i, 'Hips', w + A([np.sin(i * pi / 4) * .195, 0, np.cos(i * pi / 4) * .175])) for i in range(TOPK)]
    B += [('Fly', 'Chest', up_(.15, 1.44, -.17)), ('FlyT', 'Fly', up_(.13, 1.02, -.245)), ('Pouch', 'Hips', w + A([-.10, .0, .20])), ('Dirk', 'Hips', w + A([-.215, .01, .06])), ('PuffL', 'Head', HC + A([.05, -.05, .07])), ('PuffR', 'Head', HC + A([-.05, -.05, .07])), ('Feather', 'Head', HC + A([.115, .10, .02]))]
    B += [('Pipes', 'Chest', BAG[14] + ASIDE), ('Squeeze', 'Pipes', BAG[13] + ASIDE + [.05, 0, 0]), ('Chanter', 'Pipes', STOCK + ASIDE), ('Blow', 'Pipes', BLOW + ASIDE), ('Drones', 'Pipes', DRONES[0][0] + ASIDE), ('Ribbon', 'Drones', RIB + ASIDE), ('RibbonT', 'Ribbon', RIB + ASIDE + [.02, -.17, -.05])]
    for s, x in (('L', 1), ('R', -1)):
        W, R_ = palm(J, x); B += [('Fing%s%d' % (s, i), 'Hand.' + s, W + R_ @ A([.060, g, -.026]) * S['hand']) for i, g in enumerate(ROWS)]
    return B
ROWS = (.042, .014, -.014, -.042)          # his four fingers, from the first to the little one, across the hand
HOLD = .112                                # how far from the wrist the chanter lies under them
def palm(J, x):
    "his hand as it is modelled: the wrist, and three directions: toward the fingers, along what it holds, and out of the palm"
    m = A([x, 1, 1]); W = J['wrist'] * m; a = nrm(W - J['elbow'] * m); u = A([0, .15, 1.]); g = nrm(u - a * (a @ u)); return W, np.stack([a, g, np.cross(a, g) * x], 1)

def build():
    K = kit(S, own); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P: (np.arctan2(P[:, 0], P[:, 2] / F), np.hypot(P[:, 0], P[:, 2] / F))
    body(K); plaid(K); belongings(K); head(K); bonnet(K); arms(K); legs(K); pipes(K); third_hand(K); return K

# ---------------------------------------------------------------- tartan
PLAID = (('heather', .046), ('azure', .030), ('night', .007), ('azure', .030), ('heather', .046), ('saffron', .0075))
HOSE = (('russet', .030), ('oat', .030))
def threads(x, rows):
    "which colour a thread at x has, as a share for each colour"
    T = sum(w for _, w in rows); u = np.asarray(x) % T; o = {}; a = 0.; soft = .0012
    for c, w in rows: o[c] = o.get(c, 0) + sst(a - soft, a + soft, u) * sst(a + w + soft, a + w - soft, u) + (sst(T - soft, T + soft, u) if a == 0 else 0); a += w
    return o
def tartan(k, u, v, rows):
    "cloth woven of coloured threads both ways: where they cross, both colours show, in the slanting lines of a twill"
    p, q = threads(u, rows), threads(v, rows); m = .5 + .30 * np.sign(np.sin(2 * pi * (u + v) / .0125)); return sum(tone(k, c) * (p[c] * (1 - m) + q[c] * m)[:, None] for c in p)

# ---------------------------------------------------------------- body: a man with big lungs. A leather jerkin over the saffron shirt
TP = [(.78, .205), (.88, .212), (.96, .207), (1.03, .195), (1.10, .196), (1.20, .214), (1.33, .230), (1.42, .216), (1.49, .160), (1.545, .104), (1.60, .066)]
def body(K):
    J, add, Wt, value, metal, dy, py, sec = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec
    def R(th, y): return prof(y, TP) + .010 * np.exp(-((y - 1.12) / .10) ** 2) * np.maximum(np.cos(th), 0) ** 3
    def trunk(P): th, r = sec(P); y = P[:, 1] - dy; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = smax((r - R(th, y)) * .82, y - 1.57, .03); return blend(.07, d, cap(X, py(.09, 1.446, -.012), J['shoulder'] + [-.010, -.016, 0], .088, .097))
    K.R, K.trunk = R, trunk; K.wT = Wt(Hips=lambda P: sst(1.10 + dy, .98 + dy, P[:, 1]), Spine=lambda P: sst(.98 + dy, 1.10 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    NB = [(0., y) for y in (1.115, 1.170, 1.225, 1.280, 1.335, 1.390)]
    def jerkin(P):
        th, r = sec(P); y = P[:, 1] - dy; d = trunk(P) - .011; fr = P[:, 0] - .017; on = (P[:, 2] > 0); d = d - .0040 * sst(.0035, -.0035, fr) * on; d = d + .0036 * np.sin(y * 62 + 4 * np.cos(th * 2)) * np.exp(-((y - 1.09) / .05) ** 2) + .0030 * np.sin((y + np.abs(P[:, 0]) * 1.5) * 50) * np.exp(-((y - 1.41) / .05) ** 2) * sst(.10, .17, np.abs(P[:, 0]))
        nk = smax(np.hypot(P[:, 0], (P[:, 2] - .020) / 1.05) - .094 - .30 * np.maximum(y - 1.52, 0), 1.475 - .30 * np.maximum(P[:, 2], 0) - y, .01); d = d - .0030 * np.exp(-((nk - .007) / .005) ** 2); return smax(smax(d, -nk, .008), .97 - y, .01)
    def jerkinp(t):
        P = t['P']; th, r = sec(P); y = P[:, 1] - dy; k = value(t); c = dull(tone(k + .03, 'umber'), .14); fr = np.where(P[:, 2] > 0, P[:, 0] - .017, 9); c = shade(c, [.55, .45, .45], np.exp(-((fr + .0) / .0045) ** 2)); st = (np.sin(y * 560) > -.2); c = mix(c, tone(k + .30, 'tan'), .8 * sst(.0016, .0008, np.abs(fr + .010)) * st)
        bk = np.where(P[:, 2] < 0, np.abs(np.abs(th) - 2.35) * r, 9); c = shade(c, [.5, .42, .42], .8 * np.exp(-(bk / .003) ** 2)); c = mix(c, tone(k + .30, 'tan'), .8 * sst(.0016, .0008, np.abs(bk - .008)) * st); return shade(c, [1.16, 1.10, 1.0], .5 * sst(.5, .75, noise(P, 12)))
    add('jerkin', jerkin, (-.39, .95 + dy, -.27), (.39, 1.60 + dy, .30), 2200, K.wT, jerkinp, h=.0062, res=1.05)
    bz = lambda x, y, f=jerkin: (lambda z: A([x, y + dy, z[int(np.argmax(f(np.stack([0 * z + x, 0 * z + y + dy, z], 1)) < 0))]]))(np.linspace(.4, 0, 400)); BT = [bz(*b) for b in NB]; K.bz = bz
    add('buttons', lambda P: np.min([np.minimum(ell(P, b, (.0098, .0098, .0075)), ell(P, b + [0, 0, .005], (.0055, .0055, .0065))) for b in BT], 0), *around(BT, .016), 300, Wt(Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]) + 1e-3, Spine=lambda P: sst(1.32 + dy, 1.18 + dy, P[:, 1])), metal('steel', k0=.02), h=.0030)
    add('neck', lambda P: cap(P, J['neck'] + [0, -.05, -.004], K.H(0, -.055, -.012), .078, .070), *around([J['neck'] + [0, -.05, 0], K.H(0, -.05, 0)], .10), 240, Wt(Neck=1, Head=lambda P: sst(K.HC[1] - .12, K.HC[1] - .05, P[:, 1]), Chest=lambda P: sst(J['neck'][1], J['neck'][1] - .05, P[:, 1])), lambda t: tone(value(t) - .04, 'ruddy'), h=.006)
    # a handkerchief with two knots about his neck
    NC = py(0, 1.530, .006)
    def kq(P): q = P - NC; a = np.arctan2(q[:, 0], q[:, 2]); return q, a, np.hypot(q[:, 0], q[:, 2] / 1.02), q[:, 1] + .034 * np.cos(a)
    KN = [NC + [x * .016, -.062, .118] for x in (1, -1)]
    def kerchief(P):
        q, a, r, y = kq(P); d = np.hypot((r - .104 - .006 * np.cos(a)) * .9, y * .72) - .0195 - .0030 * np.sin(y * 260 + 5 * np.sin(a * 2)); d = np.min([d] + [ell(P, k, (.0175, .0155, .0150)) for k in KN], 0)
        for k, x in zip(KN, (1, -1)): T, O, D = along(P, curve([k, k + [.018 * x, -.022, .010], k + [.034 * x, -.060, .008]], 8)); d = np.minimum(d, smax(smax(np.abs(O @ nrm(A([1, .5 * x, 0]))) - .010 - .012 * T, np.abs(O[:, 2]) - .0045, .003), np.abs(np.einsum('ij,ij->i', O, D)) - .004, .003))
        return d
    add('kerchief', kerchief, NC - [.15, .17, .15], NC + [.15, .08, .16], 900, Wt(Chest=.7, Neck=.3), lambda t: tone(value(t) + .04 + .03 * np.sin(kq(t['P'])[3] * 260), 'oat'), h=.0048, stuff=dict(oat='linen'))

# ---------------------------------------------------------------- the plaid: pleated round him under the belt, then up across his chest and his back to the left shoulder
def plaid(K):
    J, add, Wt, value, metal, dy, py, sec, trunk = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec, K.trunk; NP = 26
    def flat(th): return sst(.95, .60, np.abs(th + .10))   # smooth in front, pleated everywhere else
    def skirt(P):
        th, r = sec(P); y = P[:, 1] - dy; v = np.clip((WAIST - y) / (WAIST - HEM), -.1, 1.05); base = prof(y, [(HEM - .03, .318), (.62, .304), (.75, .282), (.90, .250), (1.0, .220), (1.05, .212)]); u = (th + pi) / (2 * pi) * NP; s = u % 1; saw = np.where(s < .82, s / .82, (1 - s) / .18); pl = (1 - flat(th)) * (saw - .5) * .030 * sst(-.02, .45, v)
        ap = .0075 * sst(-.018, .0, (th + .62) * r) * sst(.95, .7, th) * (np.abs(th) < 1.2); fo = flat(th) * .010 * np.sin(th * 6.5 + .8) * v; return th, r, y, v, base + pl + ap + fo, s   # the free edge of the apron lies over the pleats at his right
    def kilt(P):
        th, r, y, v, R, s = skirt(P); hm = HEM + .007 * np.sin(th * 5 + 1) + .003 * np.cos(2 * pi * s) - y; return smax(smax(np.abs(r - R + .004 * v) * .74 - .0075, hm, .006), y - 1.075, .008)
    def kiltp(t):
        P = t['P']; th, r, y, v, R, s = skirt(P); inn = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2]) < -.02 * r; k = value(t) - .04; u = th * .30 + .006; c = tartan(k - .05 * (1 - flat(th)) * np.cos(2 * pi * s), u, y + .012, PLAID); e = np.where(np.abs(th) < 1.2, (th + .62) * r, 9); c = shade(c, [.55, .5, .6], .7 * np.exp(-((e + .006) / .006) ** 2))
        fr = sst(.014, .008, y - HEM - .007 * np.sin(th * 5 + 1)); c = mix(c, tone(k + .05 + .16 * np.sin(th * 330), 'heather'), .55 * fr); return np.where(inn[:, None], c * .62 if not (NOW['skin'] and NOW['skin'].feel) else c, c)
    def side(i):
        a0 = i * 2 * pi / TOPK
        def f(P): th, r = sec(P); d = np.abs((th - a0 + pi) % (2 * pi) - pi) / (2 * pi / TOPK); return np.clip(1 - d, 0, 1) * sst(WAIST - .015, WAIST - .13, P[:, 1] - dy)
        return f
    wK = Wt(Hips=lambda P: 1 - sst(WAIST - .015, WAIST - .13, P[:, 1] - dy) + 1e-4, **{'Kilt%d' % i: side(i) for i in range(TOPK)}); K.wK, K.kilt = wK, kilt
    add('kilt', kilt, (-.36, HEM + dy - .03, -.33), (.36, 1.10 + dy, .33), 5200, wK, kiltp, h=.0058, res=1.25)
    # a belt of a hand's breadth, with a big brass buckle
    Rb = lambda th: prof(0 * th + WAIST, TP) + .0315
    def bl(P): th, r = sec(P); return th, r, P[:, 1] - WAIST - dy - .012
    def belt(P):
        th, r, y = bl(P); u = (th - .05) * r; d = smax(np.abs(r - Rb(th)) * .84 - .0065, np.abs(y) - .0275, .003) - .0014 * np.exp(-((np.abs(y) - .0225) / .003) ** 2); fr = np.cos(th) > 0
        bu = smax(np.hypot(u / 1.15, y) - .0440, -(np.hypot(u / 1.15, y) - .0270), .003); bu = smax(bu, np.abs((r - Rb(th) - .0120) * .9) - .0062, .003) - .0020 * np.exp(-((np.hypot(u / 1.15, y) - .0355) / .003) ** 2) * np.abs(np.sin(np.arctan2(y, u) * 8)); pin = smax(np.hypot(y, (r - Rb(th) - .0170) * .9) - .0042, np.abs(u - .006) - .0400, .002); return np.min([d, np.where(fr, bu, 9.), np.where(fr, pin, 9.)], 0)
    def beltp(t):
        P = t['P']; th, r, y = bl(P); u = (th - .05) * r; k = value(t); c = dull(tone(k + .02, 'ebony'), .12); c = mix(c, tone(k + .34, 'tan'), .8 * sst(.0017, .0008, np.abs(np.abs(y) - .0185)) * (np.sin(th * r * 520) > -.3)); q = np.hypot(u / 1.15, y); br = (np.cos(th) > 0) * (r > Rb(th) + .0062) * (((q < .0455) & (q > .0255)) | (np.abs(y) < .0052) & (np.abs(u - .006) < .042)); return mix(c, metal('gold', k0=.02)(t), br * 1.)
    add('belt', belt, (-.27, WAIST + dy - .04, -.25), (.27, WAIST + dy + .065, .28), 1000, Wt(Hips=.65, Spine=.35), beltp, h=(.0046, .0042, .0046), res=1.15, stuff=dict(ebony='leather')); K.belt = belt
    # what is left of it: a broad gathered band from his right hip over his chest and the left shoulder
    SL = A([.70, .74]) / np.hypot(.70, .74)
    def sash(P):
        "how far along the band (up toward the left shoulder), and how far across it"
        x, y = P[:, 0], P[:, 1] - dy - 1.245; back = P[:, 2] < -.005; s = x * SL[0] + y * SL[1]; w = -x * SL[1] + y * SL[0]; return s, w, back
    def band(P):
        s, w, back = sash(P); wd = prof(s, [(-.34, .125), (-.1, .100), (.12, .080), (.26, .062), (.34, .070)]); f = .0085 * np.cos(w / wd * 7.2 + 1.2 * np.sin(s * 9)) * sst(-.36, -.2, s); th, r = sec(P); off = trunk(P) - .034 - f - .010 * np.sqrt(np.clip(1 - (w / wd) ** 2, 0, 1)); d = np.maximum(off, -off - .030); d = smax(d, np.abs(w) - wd, .012); return smax(smax(smax(d, WAIST + dy - P[:, 1], .01), np.where(back, -P[:, 2] - .115, -9.), .01), np.where(P[:, 1] < 1.40 + dy, .02 - P[:, 2], -9.), .01)
    def bandp(t): P = t['P']; s, w, back = sash(P); k = value(t) - .04; return tartan(k, w * 1.5 + .02, s, PLAID)
    wB = Wt(Hips=lambda P: sst(1.08 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(.98 + dy, 1.10 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    add('sash', band, (-.33, WAIST + dy - .02, -.20), (.40, 1.66 + dy, .32), 2600, wB, bandp, h=.0060, res=1.25); K.sash = band
    # and the end of it, which hangs down his back from there
    def fly_(P):
        y = P[:, 1] - dy; v = np.clip((1.56 - y) / .86, 0, 1.05); cx = .150 - .125 * v; hw = prof(v, [(0, .100), (.2, .185), (.6, .245), (1, .262)]); u = (P[:, 0] - cx) / hw; zb = -prof(y, [(.66, .345), (.80, .325), (.95, .290), (1.05, .262), (1.20, .242), (1.33, .245), (1.42, .225), (1.50, .165), (1.58, .085)]) + .16 * np.clip(np.abs(P[:, 0]) - .06, 0, 1) ** 1.3; fo = (.010 + .016 * v) * np.cos(u * 8.5 + 2.0 * v + .6 * np.sin(v * 5)); return y, v, u, hw, zb + fo
    def fly(P):
        y, v, u, hw, z = fly_(P); d = np.abs(P[:, 2] - z) * .70 - .0080; lo = .700 + .050 * np.sin(u * 2.2 + .6) + .008 * np.sin(u * 17); return smax(smax(d, (np.abs(u) - 1) * hw, .008), np.maximum(lo - y, y - 1.585), .008)
    def flyp(t):
        P = t['P']; y, v, u, hw, z = fly_(P); k = value(t) - .03; c = tartan(k, u * .24 + .02, y + .02, PLAID); lo = .700 + .050 * np.sin(u * 2.2 + .6) + .008 * np.sin(u * 17); return mix(c, tone(k + .06 + .2 * np.sin(u * 95), 'heather'), .6 * sst(.020, .012, y - lo))
    wF = Wt(Chest=lambda P: sst(1.40, 1.52, P[:, 1] - dy) + 1e-4, Fly=lambda P: sst(1.52, 1.40, P[:, 1] - dy) * sst(.86, 1.06, P[:, 1] - dy), FlyT=lambda P: sst(1.06, .86, P[:, 1] - dy)); add('fly', fly, (-.28, .62 + dy, -.44), (.34, 1.62 + dy, .0), 3000, wF, flyp, h=.0062, res=1.2); K.fly, K.wF = fly, wF
    # pinned with a silver brooch as big as a saucer, a stone in the middle that is not from any quarry on Skye
    bc = K.bz(.118, 1.385, band) + [0, 0, .004]; bn = nrm(grad(band, bc[None])[0]); bx = nrm(np.cross(A([0, 1., 0]), bn)); by = np.cross(bn, bx); K.brooch = bc
    def bq(P): q = P - bc; return q @ bx, q @ by, q @ bn
    def brooch(P):
        x, y, z = bq(P); r, a = np.hypot(x, y), np.arctan2(y, x); d = smax(r - .0500, np.abs(z) - .0062 - .0018 * np.cos(r * 420), .003); d = np.minimum(d, ell(np.stack([x, y, z], 1), (0, 0, .006), (.0195, .0195, .0135)))
        for i in range(8): b = i * pi / 4 + .2; d = np.minimum(d, ell(np.stack([x - .0360 * np.cos(b), y - .0360 * np.sin(b), z], 1), (0, 0, .0070), (.0066, .0066, .0070)))
        return d
    def broochp(t):
        x, y, z = bq(t['P']); r, a = np.hypot(x, y), np.arctan2(y, x); k = value(t); c = metal('steel', k0=.06)(t); c = shade(c, [.34, .30, .42], .85 * sst(.25, .6, np.sin(a * 16 + 3 * np.sin(r * 300))) * (np.abs(r - .0255) < .0040)); g = sst(.0198, .0186, r) * (z > .004); return mix(c, glow(tone(k + .10 + .25 * np.exp(-(((x + .005) / .006) ** 2 + ((y - .006) / .005) ** 2)), 'ghost'), .75 * g), g)
    add('brooch', brooch, *around([bc], .062), 620, Wt(Chest=1), broochp, h=.0034, res=1.5)

# ---------------------------------------------------------------- a pouch and a dirk on his belt
def belongings(K):
    J, add, Wt, value, metal, dy, py = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py
    pc = py(-.105, .0, .0); z0 = K.bz(-.105, WAIST + .01, K.belt)[2]; O = A([-.105, WAIST + dy + .004, z0 + .002]); pn = nrm(A([-.34, .06, 1.])); px = nrm(np.cross(A([0, 1., 0]), pn)); pyy = np.cross(pn, px)
    def uq(P): q = P - O; return q @ px, q @ pyy, q @ pn
    def pouch(P):
        x, y, z = uq(P); hw = prof(y, [(-.185, .030), (-.160, .060), (-.11, .072), (-.05, .060), (-.02, .050)]); hz = prof(y, [(-.185, .012), (-.15, .030), (-.10, .032), (-.05, .020), (-.02, .014)]); z1 = z - .016 - .10 * np.maximum(-y - .02, 0); d = ((np.abs(x / hw) ** 2.4 + np.abs(z1 / hz) ** 2.4) ** (1 / 2.4) - 1) * np.minimum(hw, hz) * .85; d = smax(d, np.maximum(-.185 - y, y + .018), .008)
        fl = smax(np.abs(z1 - hz * np.sqrt(np.clip(1 - np.abs(x / hw) ** 2.4, .05, 1)) ** .9 - .002) - .0038, np.maximum(y + .016, -.098 - .030 * np.cos(x / .060 * 1.5) - y), .003); fl = smax(fl, np.abs(x) - hw - .002, .003); d = np.minimum(d, fl); d = np.minimum(d, smax(np.abs(x) - .018, np.hypot(np.maximum(np.abs(y + .008) - .030, 0), z - .006) - .0070, .003)); q = np.stack([x, y, z1], 1)
        for sx in (-1, 0, 1): d = np.min([d, cap(q, (sx * .024, -.120, .030), (sx * .027, -.190 - .012 * (sx == 0), .034), .0026), ell(q, (sx * .027, -.196 - .012 * (sx == 0), .034), (.0085, .016, .0085))], 0)
        return np.minimum(d, ell(q, (0, -.112, .034), (.0095, .0095, .0080)))
    def pouchp(t):
        x, y, z = uq(t['P']); k = value(t); c = dull(tone(k + .06, 'tan'), .10); z1 = z - .016 - .10 * np.maximum(-y - .02, 0); e = y + .098 + .030 * np.cos(x / .060 * 1.5); c = mix(c, tone(k + .30, 'oat'), .8 * sst(.0016, .0008, np.abs(e - .0075)) * (z > .03) * (np.sin(x * 620) > -.3)); ta = (y < -.178) & (np.abs(z1 - .034) < .012); c = mix(c, tone(k + .06 * np.sin(x * 1400), 'russet'), ta * 1.); return mix(c, metal('steel')(t), sst(.0100, .0088, np.hypot(x, y + .112)) * (z1 > .030))
    add('pouch', pouch, *around([O, O + [-.02, -.20, .03]], .095), 1100, Wt(Pouch=1), pouchp, h=.0044, res=1.15)
    a, b = py(-.195, WAIST + .075, .115), py(-.262, .760, .150); L = Limb(a, b)
    def dirk(P):
        t, r, th = L(P); y = t * L.L; q = np.stack([(P - a) @ L.x, y, (P - a) @ L.z], 1); hw = prof(y, [(.085, .0185), (.20, .0155), (.30, .009), (.325, .004)]); d = smax(np.maximum(np.abs(q[:, 0]) * .9 - hw, np.abs(q[:, 2]) - .0085), np.maximum(.085 - y, y - .325), .006); g = smax(np.hypot(q[:, 0], q[:, 2]) - prof(y, [(-.022, .020), (-.010, .019), (.0, .0105), (.035, .0145), (.070, .012), (.085, .020)]), np.maximum(-.022 - y, y - .088), .004); return np.minimum(d, g)
    def dirkp(t):
        u, r, th = L(t['P']); y = u * L.L; k = value(t); c = np.where((y < .084)[:, None], tone(k + .05 + .10 * np.sin(y * 300 + th * 2), 'ebony'), dull(tone(k + .02, 'umber'), .1)); m = (y < -.012) | (np.abs(y - .086) < .006) | (np.abs(y - .115) < .005) | (y > .300); return mix(c, metal('steel', k0=.02)(t), m * 1.)
    add('dirk', dirk, *around([a - L.y * .03, b], .035), 620, Wt(Dirk=1), dirkp, h=.0040, res=1.1, stuff=dict(grain=lambda P: np.stack(L(P), 1)))

# ---------------------------------------------------------------- head: about fifty, weathered, a broken nose, and eyes that have seen the inside of the hill
def cheek(q):
    "how much a place on his face swells when he blows"
    return .85 * np.exp(-(((np.abs(q[:, 0]) - 5.0) / 2.3) ** 2 + ((q[:, 1] + 3.0) / 2.4) ** 2)) * sst(-1.5, 1., q[:, 2])
def head(K):
    J, HC, H, hk, add, Wt, value, metal = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal
    MOVE = {10: (0, 8.4, 4.0), 152: (0, -9.6, 5.2), 377: (1.9, -9.4, 4.8), 400: (3.3, -8.7, 3.6), 1: (0, -2.15, 8.60), 2: (0, -3.10, 6.1), 358: (1.90, -1.95, 4.9), 327: (1.35, -2.75, 5.5), 168: (0, 3.3, 5.3), 6: (.10, 1.4, 7.55), 0: (0, -4.45, 6.0), 17: (0, -5.95, 5.8), 291: (2.2, -5.0, 4.5), 13: (0, -4.90, 5.9), 14: (0, -5.15, 5.9),
            397: (5.8, -6.2, -.1), 288: (6.6, -4.2, -1.8), 365: (4.9, -7.7, 1.4), 454: (7.2, .7, -2.4), 356: (7.2, 2.5, -2.0), 345: (6.6, .5, 2.6), 362: (1.80, 2.10, 3.7), 263: (5.15, 2.45, 2.6), 386: (3.45, 2.95, 4.1), 374: (3.5, 1.95, 3.9), 285: (1.35, 3.7, 5.6), 334: (4.2, 5.1, 4.8), 300: (6.3, 4.3, 2.7), 425: (4.0, -2.9, 3.4)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.8), (7.5, 9.2, 9.0)), ell(X, (0, -3.6, -.6), (5.6, 4.9, 4.8)))
    FC = Face(H(0, .004, .052), .0116 * hk, MOVE, crown); cm, sm = FC.cm, .0116 * hk; at_ = lambda x, y, out=0.: A([x, y, FC.surface(x, y) + out]); K.FC = FC
    LID = ringed(A([(1.80, 2.04), (2.25, 2.36), (3.00, 2.58), (3.80, 2.64), (4.55, 2.54), (5.15, 2.34), (4.55, 2.04), (3.85, 1.84), (3.05, 1.78), (2.25, 1.86)]), 90); BALL, RB = A([3.42, 2.28, 2.20]), 1.86
    CROW = [curve([(5.5, 2.35, 0), (6.1, 2.75, 0), (6.6, 3.0, 0)], 8), curve([(5.55, 2.15, 0), (6.2, 2.1, 0), (6.75, 2.0, 0)], 8), curve([(5.4, 1.85, 0), (6.0, 1.4, 0), (6.5, 1.0, 0)], 8)]; BAGS = curve([(1.9, 1.3, 0), (3.2, .75, 0), (4.7, 1.0, 0)], 14)
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1))
    def skull(q):
        X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 7.5) & (X[:, 1] > -9.9); e = X[near]; f = d[near]
        f = blend(.5, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .22))); f = blend(.9, f, cap(e, (1.2, 3.85, 5.35), (5.0, 4.65, 3.85), .78, .50)); ins = inside(e[:, :2], LID); f = f + .10 * np.exp(-((ins + .62) / .13) ** 2) * (e[:, 1] > 2.3) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f)
        f = f + .09 * np.exp(-(np.min([two(e, c)[1] for c in CROW], 0) / .14) ** 2) * (e[:, 2] > 0) + .10 * np.exp(-(two(e, BAGS)[1] / .20) ** 2) * (e[:, 2] > 1.)
        for yy, a in ((5.9, .09), (6.8, .08)): f = f + a * np.exp(-((e[:, 1] - yy + .02 * e[:, 0] ** 2 - .25 * np.sin(e[:, 0] * 1.1)) / .18) ** 2) * sst(5.2, 3.5, e[:, 0]) * (e[:, 2] > 1)
        f = blend(.35, f, cap(e, (0, -4.62, 5.95), (1.5, -4.85, 5.10), .44, .22), cap(e, (0, -5.50, 5.80), (1.3, -5.34, 5.00), .54, .24)); f = blend(.35, f, ell(e, (1.30, -2.10, 5.6), (.66, .60, .80))); f = smax(f, -ell(e, (.74, -2.78, 5.95), (.36, .24, .62)), .12); d[near] = f; return d
    def facep(t):
        P = t['P']; q = cm(P); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.3, 2., z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); k = .46 + .88 * (k - .46) + .06; c = tone(k, 'ruddy'); m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2)
        c = m(c, [1.04, .64, .60], fr * (.66 * spot(4.8, -.9, 1.9, 1.4) + .62 * spot(0, -2.0, 1.6, 1.2))); c = m(c, [1.06, 1.05, 1.03], .5 * fr * spot(0, 6.0, 3.5, 1.5)); c = m(c, [.84, .66, .62], .35 * (x > 6.2) * (z < 0))
        c = m(c, [.64, .42, .50], fr * (.60 * spot(3.5, 3.15, 2.1, .62) + .38 * spot(1.5, 2.6, .75, 1.3))); c = m(c, [.72, .48, .50], .55 * fr * drawn(two(np.stack([x, y], 1), BAGS)[1], .22)); c = m(c, [.66, .44, .44], .6 * drawn(np.min([two(np.stack([x, y], 1), c_)[1] for c_ in CROW], 0), .12) * (z > 0))
        for yy in (5.9, 6.8): c = m(c, [.74, .54, .52], .5 * fr * drawn(y - yy + .02 * x ** 2 - .25 * np.sin(x * 1.1), .15) * sst(5.2, 3.5, x))
        c = m(c, [.62, .38, .38], fr * (.50 * spot(0, -3.35, 1.1, .34) + .55 * drawn(np.hypot((x - 1.30) / .64, (y + 2.05) / .70) - 1, .18) * sst(1.4, 1.65, x))); c = m(c, [.26, .13, .18], .85 * fr * np.exp(-(((x - .76) / .34) ** 2 + ((y + 2.78) / .18) ** 2)) * (z > 4.6)); c = m(c, [1.12, 1.14, 1.14], fr * (.6 * np.exp(-((sx - .10) / .30) ** 2) * sst(-2.0, -1.3, y) * sst(3.2, 2.2, y) + .8 * np.exp(-(((sx - .14) / .36) ** 2 + ((y + 1.7) / .32) ** 2)) + .5 * spot(5.0, .8, 1.0, .35)))
        i = inside(np.stack([x, y], 1), LID); eye = z > 1.2; top_ = sst(2.02, 2.28, y - .10 * (x - 3.4)); c = m(c, [.50, .30, .36], .8 * eye * drawn(i + .58, .11) * top_); c = mix(c, A([.18, .07, .08]), eye * top_ * sst(-.22, -.12, i)); c = m(c, [.56, .34, .38], .75 * eye * (1 - top_) * sst(-.16, -.05, i))
        mo = (z > 2.5) * (x < 2.2) * np.exp(-((y + 5.05 ) / .75) ** 2); c = m(c, [.86, .46, .46], .8 * mo); c = mix(c, A([.22, .07, .09]), .9 * (z > 2.5) * (x < 1.7) * drawn(y + 5.05, .14)); fk = sst(.62, .74, noise(P, 210)) * sst(.45, .6, noise(P + 3, 30)); return m(c, [.84, .56, .46], .5 * fk * fr)   # freckles
    wH = Wt(Head=1); wF = Wt(Head=lambda P: 1 - cheek(cm(P)), PuffL=lambda P: cheek(cm(P)) * (P[:, 0] > 0), PuffR=lambda P: cheek(cm(P)) * (P[:, 0] <= 0)); CUT = -2.6
    add('head', lambda P: (lambda q: smax(skull(q), CUT - q[:, 2], .06))(cm(P)) * sm, H(-.118, -.155, -.02), H(.118, .125, .178), 3000, wF, facep, h=.0027, res=2.7, squash=(1, 1, .45), soft=.0055)
    add('back', lambda P: smax(FC.raw(cm(P)) + .012, cm(P)[:, 2] - CUT - .9, .06) * sm, H(-.130, -.13, -.16), H(.130, .14, .045), 360, wH, facep, h=.0060, res=.7)
    for s, x in (('L', 1), ('R', -1)):
        ec = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.42, 2.22; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), LID); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.96, .92, .88]), (len(X), 1)); c = shade(c, [.93, .72, .70], .6 * sst(1.1, 1.7, np.abs(X - ix))); ir = mix(np.tile(hexc('3f8a1c'), (len(X), 1)), hexc('d8ff70'), sst(.25, -.6, Y - iy) * .9) * (1 + .16 * np.sin(a * 17) * sst(.35, .6, r))[:, None]
            c = mix(c, hexc('12240c'), sst(.84, .78, r)); c = mix(c, ir, sst(.74, .64, r)); c = glow(c, .9 * sst(.74, .64, r) * sst(.30, .40, r)); c = mix(c, A([.03, .04, .03]), sst(.34, .28, r)); c = c * (1 - .50 * sst(.50, .0, i) * sst(1.8, 2.4, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.20, .14, np.hypot(X - ix - .30 * x, Y - iy - .24)))
        add('eye' + s, lambda P, ec=ec: ell(P, ec, A([1, 1, 1.]) * RB * sm), ec - RB * sm * 1.1, ec + RB * sm * 1.1, 200, wH, eyep, h=.0022, res=2.4, stuff={'*': 'none'})
    # eyebrows like heather on a cliff
    BR = [curve([at_(1.0, 3.75, .15), at_(2.4, 4.55, .45), at_(4.2, 5.00, .45), A(at_(5.9, 4.25, .55))], 14) * [x, 1, 1] for x in (1, -1)]
    def brows(P):
        q = cm(P); d = np.full(len(P), 9.)
        for c in BR: T, O, D = along(q, c); a = np.arctan2(O[:, 1], O[:, 2]); r = prof(T, [(0, .34), (.25, .66), (.65, .56), (1, .14)]); d = np.minimum(d, np.sqrt((O * O).sum(1)) - r * (1 + .18 * np.sin(a * 4 + T * 16)))
        return d * .8 * sm
    add('brows', brows, FC.m((-6.8, 2.8, 2.)), FC.m((6.8, 6.2, 8.)), 460, wH, lambda t: (lambda q: tone(value(t) + .02 + .14 * np.sin(np.abs(q[:, 0]) * 9 - q[:, 1] * 7 + 3 * noise(t['P'], 60)), 'ginger'))(cm(t['P'])), h=.0026, res=1.4)
    # the beard, which has not met a barber since he went into the hill: from ear to ear and down over the knots of the kerchief, in two points. The moustache hangs over it, and the blowpipe goes in between
    WK = [curve([at_(.15, -3.75, .30), at_(1.3, -3.95, .80), at_(2.8, -4.75, 1.5), at_(4.1, -6.1, 2.7), A(at_(5.0, -7.6, 3.9))], 20) * [x, 1, 1] for x in (1, -1)]; zc = at_(0, -9.0)[2]
    TIP = [curve([(2.3 * x, -7.0, zc - 1.2), (3.0 * x, -11.0, zc + .2), (2.9 * x, -15.5, zc + .9), (2.5 * x, -19.5, zc + 1.4), (1.7 * x, -22.6, zc + 1.5)], 20) for x in (1, -1)]
    def jaw(q): x, y = np.abs(q[:, 0]), q[:, 1]; return prof(x, [(0, -5.85), (1.6, -5.75), (2.6, -4.4), (3.6, -3.2), (5.0, -2.5), (6.2, -.8), (7.2, 1.6), (8.5, 2.2)]) - y   # how far below its upper edge
    def lock(q): a = np.arctan2(q[:, 0], q[:, 2] + 3.); return np.sin(a * 15 + 1.6 * np.sin(q[:, 1] * .55 + np.sign(q[:, 0])) + .25 * q[:, 1]), a
    def beard(q):
        st, a = lock(q); e = jaw(q); th = 3.1 * np.sqrt(np.clip(e / 3.2, 0, 1)) * sst(-4.2, .8, q[:, 2]) * prof(np.abs(q[:, 0]), [(0, 1), (4.5, 1), (6.5, .55), (8, .4)]); d1 = smax(smax(FC.raw(q) + .30 - th - .20 * st * sst(0, 2, e), -e, .3), np.maximum(-11.5 - q[:, 1], -4.2 - q[:, 2]), .8); d = d1
        for c in TIP: T, O, D = along(q, c); b = np.arctan2(O[:, 0], O[:, 2]); r = prof(T, [(0, 3.3), (.22, 4.05), (.5, 3.35), (.78, 2.00), (1, .30)]); d = smin(d, (np.sqrt((O[:, 0] / 1.06) ** 2 + O[:, 1] ** 2 + (O[:, 2] / .82) ** 2) - r * (1 + .085 * np.sin(b * 6 + 7 * T * np.sign(c[0, 0]) + 2 * np.sin(T * 8)) + .03 * np.sin(b * 15 + T * 9))) * .8, .8)
        return d, st
    def whisk(P):
        q = cm(P); d, st = beard(q)
        for c in WK: T, O, D = along(q, c); a = np.arctan2(O[:, 1], O[:, 2]); r = prof(T, [(0, .55), (.25, 1.05), (.6, 1.10), (.85, .72), (1, .12)]); d = np.minimum(d, (np.sqrt((O * O).sum(1)) - r * (1 + .11 * np.sin(a * 5 + T * 8))) * .85)
        return d * sm
    def whiskp(t):
        P = t['P']; q = cm(P); k = value(t) + .01; st, a = lock(q); m = np.min([np.sqrt((along(q, c)[1] ** 2).sum(1)) for c in WK], 0) < 1.15; x = np.abs(q[:, 0]); f = noise(P * [1, .25, 1], 300) - .5; b = np.sin(x * 4.2 + 1.4 * np.sin(q[:, 1] * .8) + .5 * q[:, 1]); low = sst(-9, -21, q[:, 1]); c = np.where(m[:, None], tone(k + .04 + .13 * np.sin(x * 4 + q[:, 1] * 6) + .16 * f, 'ginger'), tone(k - .04 + .08 * b + .05 * st + .22 * f + .10 * low, 'ginger')); gr = (x > 1.2) * (x < 2.9) * sst(-7.2, -9., q[:, 1]) * ~m; return mix(c, tone(k + .12 * b + .2 * f, 'oat'), .42 * gr * sst(.35, .6, noise(P * [1, .15, 1], 120)))   # the first grey, on both sides of his chin
    wB = Wt(Head=lambda P: (lambda q: (1 - cheek(q)) * (1 - .40 * sst(-11, -22, q[:, 1])))(cm(P)), PuffL=lambda P: cheek(cm(P)) * (P[:, 0] > 0), PuffR=lambda P: cheek(cm(P)) * (P[:, 0] <= 0), Chest=lambda P: .40 * sst(-11, -22, cm(P)[:, 1]))
    add('beard', whisk, FC.m((-10.5, -24.5, -5.)), FC.m((10.5, 3., 12.5)), 3000, wB, whiskp, h=.0040, res=1.35)
    # his hair, long over the ears and the collar
    ph = lambda a, y: a * 12 + 1.5 * np.sin(y * .6 + 2.1 * np.sin(a * 3)) + .5 * y
    def hair(P):
        q = cm(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; a = np.arctan2(q[:, 0], z + 3.6); b = np.abs(a); cl = np.sin(ph(a, y)); bot = prof(b, [(1.1, -5.5), (1.5, -8.0), (2.1, -10.5), (pi, -12.5)]) + (.5 * np.sin(a * 9 + .6) + .5 * cl); fr = 1.16 - .20 * sst(3.0, 6.5, y) + .05 * np.sin(y * 1.1) + .10 * sst(0, -6.0, y); cover = np.minimum(np.minimum(7.6 - y, y - bot), (b - fr) * 7.5); th = prof(y, [(-12, 1.6), (-7.5, 2.9), (-4.0, 2.9), (-1, 2.5), (2, 1.9), (7, .9)])
        base = smin(FC.raw(q), (np.hypot(x, (z + 3.6) / 1.05) - prof(y, [(-13, 5.4), (-8, 6.2), (-4, 6.6), (0, 6.0)])) * 1. + 9 * (y > 0), 1.)
        d = base + .40 - th * np.sqrt(np.clip(cover / 1.8, 0, 1)) + (.9 - .62 * np.sqrt(np.clip(1 - cl * cl * .9, 0, 1))) * .50; return smax(d, -cover - .1, .4) * .80 * sm
    def hairp(t): q = cm(t['P']); a = np.arctan2(q[:, 0], q[:, 2] + 3.6); st = np.sin(a * 60 + q[:, 1] * 2 + 4 * noise(t['P'], 40)) * .5 + noise(t['P'] * [1, .35, 1], 260) - .5; return tone(value(t) - .05 + .10 * st + .07 * np.sin(ph(a, q[:, 1])), 'ginger')
    add('hair', hair, FC.m((-11.5, -14.5, -15.5)), FC.m((11.5, 9.0, 5.0)), 2200, Wt(Head=lambda P: 1 - .45 * sst(-6, -12, cm(P)[:, 1]), Chest=lambda P: .45 * sst(-6, -12, cm(P)[:, 1])), hairp, h=.0050, res=1.1)

# ---------------------------------------------------------------- the bonnet: knitted in one piece, felted, dyed blue, and worn as flat as a bannock. A sprig of juniper and an eagle's feather in it
def bonnet(K):
    J, HC, H, hk, add, Wt, value, metal = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal; wH = Wt(Head=1); RH = turn(0, -.10, .12); HO = H(0, .070, -.014)
    def hq(P): q = (P - HO) @ RH / hk; return q, np.arctan2(q[:, 0], q[:, 2] / 1.10), np.hypot(q[:, 0], q[:, 2] / 1.10)
    def disc(P):
        q, th, r = hq(P); X = q - [-.018, .054, -.012]; sag = .34 * np.maximum(-X[:, 0] - .06, 0) + .10 * np.maximum(-X[:, 2] - .05, 0); y = X[:, 1] + sag; rr = np.hypot(X[:, 0], X[:, 2]); R = .186 + .005 * np.sin(th * 3 + 1) + .003 * np.sin(th * 7); h_ = .038 + .006 * np.sin(X[:, 0] * 30 + 1) * np.cos(X[:, 2] * 26); d = (((rr / R) ** 2.6 + np.abs(y / h_) ** 2.6) ** (1 / 2.6) - 1) * .034
        pu = np.exp(-((r - .135) / .03) ** 2) * (q[:, 1] < .045); d = d + .0035 * np.cos(th * 19) * pu; to = ell(X, (0, .040, 0), (.0135, .0120, .0135)); return np.minimum(smin(d, to, .008), 9) * hk
    def discp(t): q, th, r = hq(t['P']); X = q - [-.018, .054, -.012]; rr, a = np.hypot(X[:, 0], X[:, 2]), np.arctan2(X[:, 0], X[:, 2]); k = value(t) - .10; ri = .055 * np.sin(rr * 620) + .035 * np.sin(a * 60) * sst(.02, .1, rr); c = tone(k + ri, 'azure'); return shade(c, [.80, .80, .92], .5 * sst(.52, .76, noise(t['P'], 13)))
    add('bonnet', disc, HO - .225 * hk, HO + A([.225, .15, .225]) * hk, 1700, wH, discp, h=.0058, res=1.1, stuff=dict(azure='felt'))
    def band(P): q, th, r = hq(P); y = q[:, 1] - .012; return (np.hypot((r - .1215) * .9, np.maximum(np.abs(y) - .017, 0)) - .0085 - .0012 * np.sin(th * 70)) * hk
    add('hatband', band, HO - A([.16, .04, .17]) * hk, HO + A([.16, .06, .17]) * hk, 620, wH, lambda t: (lambda q: tone(value(t) - .14 + .09 * np.sin(q[1] * 70), 'azure'))(hq(t['P'])), h=.0046, stuff=dict(azure='felt'))
    at_ = lambda x, y, z: HO + RH @ A([x, y, z]) * hk; B0 = at_(.122, .020, .062); K.badge = B0; w3 = Wt(Feather=1)
    TW = [curve([B0, B0 + A([.030, .045, .030]), B0 + A([.060, .085, .062])], 9), curve([B0, B0 + A([.040, .030, -.005]), B0 + A([.090, .055, .000])], 9), curve([B0, B0 + A([.008, .055, .015]), B0 + A([.020, .115, .038])], 9)]; BE = [TW[0][5] + [.012, 0, .010], TW[1][5] + [.004, .012, .012], TW[2][5] + [.014, .002, .006], TW[0][3] + [.004, -.012, .014]]
    def sprig(P):
        d = np.full(len(P), 9.)
        for c in TW: T, O, D = along(P, c); u = np.einsum('ij,ij->i', O, D); r = np.sqrt((O * O).sum(1)); a = np.arctan2(O[:, 1], O[:, 0] + O[:, 2]); ndl = prof(T, [(0, .007), (.2, .020), (.7, .017), (1, .006)]) * (.62 + .38 * np.cos(a * 5 + np.floor(T * 7) * 2.) * np.cos((T * 7 % 1 - .5) * pi)); d = np.minimum(d, smax((r - ndl) * .55, np.abs(u) - .012, .003))
        return np.min([d] + [ell(P, b, (.0085, .0085, .0085)) for b in BE], 0)
    def sprigp(t): P = t['P']; b = np.min([np.linalg.norm(P - b, axis=1) for b in BE], 0) < .0095; r = np.min([np.sqrt((along(P, c)[1] ** 2).sum(1)) for c in TW], 0); k = value(t); return np.where(b[:, None], tone(k + .05, 'azure') * [1.1, .95, 1.], tone(k - .10 + 9 * r, 'juniper'))
    lo, hi = around(np.vstack(TW), .024); add('sprig', sprig, lo, hi, 1100, wH, sprigp, h=.0034, res=1.1, stuff=dict(azure='none'))
    FE = curve([B0 + [-.004, -.004, -.018], B0 + [.036, .080, -.050], B0 + [.062, .170, -.110], B0 + [.066, .245, -.190]], 20); fx = nrm(A([.86, .05, .42]))
    def feather(P): T, O, D = along(P, FE); w = O @ nrm(fx - D[0] * 0); n = np.linalg.norm(O - w[:, None] * nrm(fx), axis=1); hw = prof(T, [(0, .0045), (.18, .006), (.28, .022), (.70, .029), (.90, .021), (1, .004)]); nt = .004 * sst(.06, .0, np.abs(T - .55)) + .003 * sst(.04, 0, np.abs(T - .78)); return np.minimum(np.maximum(n * .9 - .0030, np.abs(w) - hw + nt * 2), np.sqrt((O * O).sum(1)) - .0042 * (1 - .6 * T))
    def featherp(t): T, O, D = along(t['P'], FE); w = O @ nrm(fx); k = value(t); c = mix(tone(k + .08 + .05 * np.sin((T * 46 + np.abs(w) * 260)), 'oat'), tone(k + .06 + .05 * np.sin((T * 46 + np.abs(w) * 260)), 'umber'), sst(.60, .68, T + np.abs(w) * 2 + .05 * np.sin(w * 300))); return mix(c, tone(k + .25, 'oat'), sst(.0036, .0024, np.sqrt((O * O).sum(1))))
    lo, hi = around(FE, .034); add('feather', feather, lo, hi, 420, w3, featherp, h=.0036, res=1.1, stuff=dict(umber='feather', oat='feather'))
    def pin(P): q = (P - B0); return np.minimum(ell(P, B0 + [.006, 0, .003], (.0125, .0165, .0165)), 9)
    add('pin', pin, B0 - .022, B0 + .024, 160, wH, metal('steel', k0=.08), h=.0034)

# ---------------------------------------------------------------- arms: the sleeves of a shirt with many ells of linen in them, and hands with fingers that move
def arms(K):
    J, add, Wt, value = K.J, K.add, K.Wt, K.value; hs = S['hand']
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, W = Limb(Sh, El), Limb(El, Wr); ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s
        def upper(P, U=U, x=x): t, r, a = U(P); R = prof(t, [(-.36, .005), (-.18, .034), (-.05, .084), (.12, .118), (.40, .124), (.70, .120), (.92, .104), (1.06, .070)]); f = .0068 * np.sin(a * 7 + 2.2 * np.sin(t * 5 + x)) * sst(-.05, .35, t) + .0050 * np.sin(t * 13 + 2.2 * np.sin(a + x)) * sst(.2, .6, t); return smax((r - R - f) * .82, np.maximum(-.36 - t, t - 1.04) * U.L, .02)
        def lower(P, W=W, x=x): t, r, a = W(P); dr = .030 * np.maximum(np.cos(a - 2.6 * x), 0) * np.sin(pi * np.clip(t, 0, 1)); R = prof(t, [(-.22, .070), (-.02, .104), (.25, .114), (.55, .110), (.78, .090), (.90, .060), (.94, .050)]) + dr; f = .0074 * np.sin(a * 8 + 1.6 * np.sin(t * 6 + x)) * sst(-.1, .3, t) * sst(.98, .84, t) + .0045 * np.sin(t * 17 + 2 * np.sin(a)); return smax((r - R - f) * .82, np.maximum(-.20 - t, t - .935) * W.L, .012)
        def linen(t, W=W): k = value(t) + .03; return tone(k, 'saffron')
        def sleeve(P, upper=upper, lower=lower): return blend(.035, upper(P), lower(P))
        lo, hi = around([U.at(-.34), El, W.at(.95)], .165); w_ = Wt(**{'Chest': lambda P, U=U: 1.4 * sst(.06, -.24, U(P)[0]), ua: lambda P, U=U, W=W: (sst(-.32, .05, U(P)[0]) + 1e-3) * sst(.22, -.22, W(P)[0]), fa: lambda P, W=W: sst(-.22, .22, W(P)[0])}); add('sleeve' + s, sleeve, lo, hi, 2000, w_, linen, h=.0062, res=1.1)
        def cuff(P, W=W): t, r, a = W(P); y = (t - .955) * W.L; return smax(np.abs(r - .0500) - .0075 - .0012 * np.sin(a * 26), np.abs(y) - .0165, .005)
        lo, hi = around([W.at(.955)], .066); add('cuff' + s, cuff, lo, hi, 300, Wt(**{fa: .6, ha: .4}), linen, h=.0048)
        Wr_, R_ = palm(J, x); K.grips[s] = (Wr + R_[:, 0] * HOLD * hs, R_[:, 0], R_[:, 1], R_[:, 2]); hq = lambda P, Wr=Wr, R_=R_: (P - Wr) @ R_ / hs
        PTS = [[(.060, g, -.026), (.060 + .044 * l, g * .96, -.034), (.060 + .076 * l, g * .93, -.022), (.060 + .098 * l, g * .92, -.006)] for g, l in zip(ROWS, (.94, 1.04, 1.0, .82))]; TH = [(.012, .040, .004), (.046, .060, .026), (.082, .050, .036), (.118, .036, .030)]
        def hand(P, hq=hq):
            q = hq(P); d = blend(.018, rbox(q, (.036, 0, -.014), (.032, .050, .020), .018), cap(q, (-.045, 0, -.004), (.0, 0, -.010), .035, .036), ell(q, (.020, .034, .006), (.032, .022, .020)))
            for p in PTS:
                for u, v, r0, r1 in zip(p, p[1:], (.0165, .0150, .0138), (.0150, .0138, .0115)): d = smin(d, cap(q, u, v, r0, r1), .005)
                d = blend(.008, d, ell(q, A(p[0]) + [0, 0, -.006], (.0150, .0125, .0110)))
            for u, v, r0, r1 in zip(TH, TH[1:], (.021, .0185, .0165), (.0185, .0165, .0125)): d = smin(d, cap(q, u, v, r0, r1), .010)
            return d * hs
        def handp(t, hq=hq):
            P = t['P']; q = hq(P); k = .50 + .78 * (value(t) - .46); c = tone(k, 'ruddy'); gy = np.min([np.abs(q[:, 1] - v) for v in ROWS], 0); kn = np.exp(-((q[:, 0] - .060) / .014) ** 2 - (gy / .012) ** 2) * (q[:, 2] < -.02); c = shade(c, [1.0, .70, .66], .6 * kn + .35 * sst(.13, .155, q[:, 0])); c = shade(c, [.60, .40, .40], .7 * np.exp(-((gy - .0140) / .0030) ** 2) * (q[:, 0] > .07))
            hr = sst(.60, .75, noise(P * [1, .3, 1], 260)) * sst(.075, .03, q[:, 0]) * (q[:, 2] < -.01); return mix(c, tone(k + .05, 'ginger'), .35 * hr)
        def fing(i, hq=hq):
            g = ROWS[i]; return lambda P: (lambda q: sst(.056, .084, q[:, 0]) * (q[:, 2] < .0165 - .25 * (q[:, 0] - .1)) * (np.argmin([np.abs(q[:, 1] - v * .95) for v in ROWS], 0) == i) * ~((q[:, 2] > .002) & (q[:, 0] < .10)))(hq(P)) * 1.
        fw = {'Fing%s%d' % (s, i): fing(i) for i in range(4)}; rest = lambda P, fw=fw: np.clip(1 - sum(f(P) for f in fw.values()), 0, 1) + 1e-6
        pts = A([Wr + R_ @ A(p) * hs for L_ in PTS + [TH] for p in L_] + [Wr - R_[:, 0] * .045]); lo, hi = around(pts, .035); add('hand' + s, hand, lo, hi, 1700, Wt(**{ha: rest}, **fw), handp, h=.0040, res=1.25)

# ---------------------------------------------------------------- legs: bare knees, short hose of tartan cut on the cross, garters of straw, and shoes with but one sole
def legs(K):
    J, add, Wt, value = K.J, K.add, K.Wt, K.value
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def leg(P, T=T, Q=Q, x=x):
            t, r, a = T(P); d = smax((r - prof(t, [(.2, .096), (.55, .084), (.86, .066), (1.0, .064), (1.1, .058)]) * (1 + .05 * np.cos(a))) * .9, np.maximum(.30 - t, t - 1.05) * T.L, .01); u, r, a = Q(P); d = blend(.03, d, smax(r - prof(u, [(-.06, .060), (.05, .058), (.2, .060), (.3, .060)]), np.maximum(-.08 - u, u - .30) * Q.L, .01)); return blend(.022, d, ell(P, A(Q.a) + [0, .005, .032], (.040, .046, .034)), cap(P, A(Q.a) + [0, -.045, .040], A(Q.a) + [0, -.085, .034], .020, .016))
        def legp(t, Q=Q): P = t['P']; k = .48 + .80 * (value(t) - .46); c = tone(k, 'ruddy'); c = shade(c, [1.02, .70, .66], .6 * np.exp(-(np.linalg.norm(P - Q.a - [0, .0, .05], axis=1) / .05) ** 2)); return mix(c, tone(k, 'ginger'), .30 * sst(.60, .75, noise(P * [1, .35, 1], 210)))
        lo, hi = around([T.at(.28), Kn, Q.at(.28)], .125); add('knee' + s, leg, lo, hi, 800, Wt(**{th_: lambda P, Q=Q: sst(.14, -.12, Q(P)[0]) + 1e-4, sh_: lambda P, Q=Q: sst(-.12, .14, Q(P)[0])}), legp, h=.0062)
        TOP = .175
        def hose(P, Q=Q): t, r, a = Q(P); R = prof(t, [(.12, .064), (.20, .070), (.34, .078), (.55, .066), (.82, .046), (1.0, .047), (1.1, .050)]) * (1 - .13 * np.cos(a) * np.exp(-((t - .34) / .2) ** 2)); cu = np.hypot((r - .0715) * .9, np.maximum(np.abs((t - TOP - .030) * Q.L) - .014, 0)) - .0095; return np.minimum(smax((r - R - .0020 * np.sin(t * 30 + 2 * np.sin(a)) * sst(.7, 1., t)) * .86, np.maximum(TOP - t, t - 1.08) * Q.L, .008), cu)
        def hosep(t, Q=Q): u, r, a = Q(t['P']); k = value(t) + .05; y = u * Q.L; w = a * .066; c = tartan(k, (w + y) * .7071, (w - y) * .7071, HOSE); b = (np.pi - np.abs(a)) * r; return shade(c, [.6, .5, .5], .7 * np.exp(-(b / .0028) ** 2))
        lo, hi = around([Q.at(.14), Q.at(1.06)], .100); add('hose' + s, hose, lo, hi, 1000, Wt(**{sh_: lambda P, Q=Q: sst(1.10, .86, Q(P)[0]) + 1e-3, ft: lambda P, Q=Q: sst(.86, 1.10, Q(P)[0])}), hosep, h=.0056, res=1.2)
        gc = Q.at(.275); gt = Q.at(.275, .083 * x, .012)
        def garter(P, Q=Q, gt=gt, x=x):   # a rope of straw with its ends sticking out
            t, r, a = Q(P); y = (t - .275) * Q.L; d = np.hypot(r - .0810, y) - .0115 - .0032 * np.sin(a * 13 + 3.5 * np.arctan2(y, r - .081)); d = np.minimum(d, ell(P, gt, (.014, .019, .017)))
            for dz, l in ((-.030, .060), (-.004, .075), (.026, .064)): d = np.minimum(d, cap(P, gt, gt + A([.016 * x, -l, dz]), .0050, .0078))
            return d
        def garterp(t, Q=Q): u, r, a = Q(t['P']); y = (u - .275) * Q.L; return tone(value(t) + .08 + .16 * np.sin(a * 13 + 3.5 * np.arctan2(y, r - .081) + 1) + .14 * (noise(t['P'] * [1, .2, 1], 320) - .5), 'straw')
        lo, hi = around([gc, gt, gt + A([.016 * x, -.078, 0])], .105); add('garter' + s, garter, lo, hi, 620, Wt(**{sh_: 1}), garterp, h=.0044, res=1.1)
        fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.17 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_
        def shoe(P, fl=fl):
            u, v, z = fl(P); lf = .010 * sst(.16, .25, z); w = prof(z, [(-.085, .037), (-.02, .041), (.08, .052), (.155, .054), (.205, .044), (.235, .028)]); hg = prof(z, [(-.09, .112), (-.03, .122), (.03, .118), (.08, .096), (.14, .070), (.20, .056), (.24, .045)]); X = np.stack([(u + .003) / w, np.maximum(v - .012 - lf, -.03) / (hg - lf * .6), (z - .072) / .166], 1); f = (np.sum(np.abs(X) ** 2.5, 1) ** (1 / 2.5) - 1) * .046; top = v - prof(z, [(-.10, .096), (-.05, .090), (-.01, .094), (.035, .108), (.06, .13)])
            g = np.abs(np.sin((z - .06) * 62)) ** 6 * np.exp(-((v - .078 + .12 * np.maximum(z - .05, 0)) / .022) ** 2) * (z > .02) * (z < .20); d = smax(smax(f, top, .005), .002 - v, .003) - .0020 * np.exp(-((top + .006) / .004) ** 2) + .0030 * g; so = smax(f - .0030, np.abs(v - .0060 - lf) - .0052, .003); return smax(np.minimum(d, so), -v, .002)
        def shoep(t, fl=fl): u, v, z = fl(t['P']); k = value(t) + .02; c = tone(k + .02, 'umber'); c = shade(c, [.5, .42, .5], .7 * np.exp(-((v - .0125) / .004) ** 2)); se = np.abs(np.abs(u) - .026 - .05 * np.maximum(.12 - z, 0)); c = mix(c, tone(k + .28, 'tan'), .8 * sst(.0022, .0010, se) * (z > .05) * (v > .03) * (np.sin(z * 520) > -.2)); return shade(c, [1.12, 1.05, .95], .5 * sst(.5, .75, noise(t['P'], 22)))
        wS = Wt(**{ft: 1}); lo, hi = around([fo - tu_ * .10, fo + tu_ * .25], .075); lo[1], hi[1] = -.02, .145; add('shoe' + s, shoe, lo, hi, 900, wS, shoep, h=.0050)
        LC = [curve([fo + tu_ * a + su * b + [0, c, 0] for a, b, c in pts], 10) for pts in (((.062, -.040, .078), (.086, .0, .111), (.110, .042, .070)), ((.062, .040, .078), (.086, .0, .113), (.110, -.046, .066)), ((.030, -.044, .094), (.048, .0, .128), (.066, .046, .088)))]; kn = fo + tu_ * .045 + [0, .130, 0]
        def lace(P, LC=LC, kn=kn, su=su, tu_=tu_): d = np.min([np.sqrt((along(P, c)[1] ** 2).sum(1)) for c in LC], 0) - .0052; d = np.minimum(d, ell(P, kn, (.0095, .0085, .0095))); return np.min([d] + [cap(P, kn, kn + su * e * .034 + tu_ * .012 - [0, .018, 0], .0046, .0052) for e in (1, -1)], 0)
        lo, hi = around(np.vstack(LC + [kn[None]]), .030); add('lace' + s, lace, lo, hi, 460, wS, lambda t: tone(value(t) + .10, 'tan'), h=.0038)

# ---------------------------------------------------------------- the pipes
def pipes(K):
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; B_ = BAG + ASIDE; o = ASIDE
    RAD = [(0, .022), (.10, .066), (.30, .104), (.50, .108), (.70, .084), (.86, .050), (.95, .032), (1, .027)]
    def bag(P): T, O, D = along(P, B_); a = np.arctan2(O[:, 0], O[:, 1]); r = np.sqrt((O * O).sum(1)); R = prof(T, RAD) * (1 + .035 * np.cos(a) - .05 * np.maximum(-np.cos(a), 0)); cr = .0030 * np.sin(T * 46 + 2.5 * np.sin(a * 2)) * np.exp(-((T - .84) / .10) ** 2) + .0022 * np.sin(T * 40 + a) * np.exp(-((T - .08) / .07) ** 2); se = .0050 * np.exp(-(((pi - np.abs(a)) * r) / .0055) ** 2); return (r - R - cr - se) * .86
    def bagp(t):
        P = t['P']; T, O, D = along(P, B_); a = np.arctan2(O[:, 0], O[:, 1]); r = np.sqrt((O * O).sum(1)); k = value(t) + .04; c = dull(tone(k, 'tan'), .14); e = (pi - np.abs(a)) * r; c = shade(c, [.52, .40, .38], .8 * np.exp(-((e - .008) / .004) ** 2)); st = sst(.0024, .0014, np.abs((T * .62 % .020) - .010)) * (e < .017); c = mix(c, tone(k + .10, 'umber'), .9 * st)
        pt = sst(.50, .60, noise(P, 8) * .8 + .2 * noise(P, 40)); return mix(c, dull(tone(k - .02, 'umber'), .14), .80 * pt * sst(.95, .85, T))   # the hide of a spotted calf
    sq = lambda P: .85 * sst(-.02, .07, P[:, 0] - o[0] - .31) * sst(.05, .25, along(P, B_)[0]) * sst(.85, .65, along(P, B_)[0]); add('bag', bag, *around(B_, .125), 1700, Wt(Pipes=lambda P: 1 - sq(P), Squeeze=sq), bagp, h=.0062, res=1.15)
    def turned(a, d, L, pf, paint, name, w, tris, out=.04, h=.0044, res=1.1):
        "something turned on a lathe: pf is its radius along its length"
        a = a + o; d = nrm(d); X = Limb(a, a + d * L); add(name, lambda P: (lambda q: smax((q[1] - prof(q[0] * L, pf)) * .80, np.maximum(-.004 - q[0] * L, q[0] * L - L), .002))(X(P)), *around([a, a + d * L], out), tris, w, lambda t: paint(t, X(t['P'])), h=h, res=res, stuff=dict(grain=lambda P: np.stack([(P - X.a) @ X.x, (P - X.a) @ X.y, (P - X.a) @ X.z], 1)))
    for i, (a, d, L) in enumerate(DRONES):
        g = (1.18, 1.05, 1.05)[i]; j = [.115, .115 + (L - .115) * .36, .115 + (L - .115) * .70] if i == 0 else [.105, .105 + (L - .105) * .48]
        pf = [(-.01, .0205), (.06, .0215), (j[0] - .014, .0225), (j[0] - .004, .0262), (j[0] + .006, .0225), (j[0] + .014, .0150)]
        for n, y in enumerate(j[1:]): pf += [(y - .085, .0158), (y - .030, .0172), (y - .020, .0270), (y - .006, .0285), (y + .002, .0200), (y + .008, .0112), (y + .040, .0112), (y + .044, .0190), (y + .056, .0190), (y + .062, .0150)]
        pf += [(L - .16, .0165), (L - .085, .0230), (L - .050, .0305), (L - .022, .0320), (L - .008, .0300), (L, .0235)]; pf = [(y, r * g) for y, r in pf]
        def paint(t, q, j=j, L=L, g=g):
            y = q[0] * L; k = value(t) - .03; c = tone(k, 'ebony'); col = sst(.0042, .0024, np.min([np.abs(((y * 1. - q[2] * .0125) / .060 % 1 - .5) * .060)], 0)); c = mix(c, metal('steel', k0=.12)(t), .9 * col * (y > j[0] + .02) * (y < L - .09))   # tin let into the wood, winding round
            ring_ = np.zeros(len(y), bool)
            for v in j[1:]: ring_ |= (y > v - .026) & (y < v + .003)
            ring_ |= y > L - .052; c = mix(c, tone(k + .06, 'horn'), ring_ * 1.); si = np.abs(y - j[0] + .002) < .009
            for v in j[1:]: si |= (y >= v + .003) & (y < v + .060)
            c = mix(c, metal('steel', k0=.06)(t), si * 1.); return mix(c, glow(tone(k * 0 + .62, 'ghost'), 1. * (y > L - .0035)), (y > L - .0035) * (q[1] < .0165 * g))   # and a light inside
        turned(a, d, L, pf, paint, ('bass', 'tenor', 'second')[i], Wt(Drones=1), (1500, 1050, 1050)[i], out=.046)
    # silk cords between them, with tassels
    E = [a + nrm(d) * L * f + o for (a, d, L), f in zip(DRONES, (.52, .80, .80))]; CO = [curve([E[0], (E[0] + E[1]) / 2 - [0, .060, .012], E[1]], 10), curve([E[1], (E[1] + E[2]) / 2 - [0, .060, .012], E[2]], 10), curve([E[2], E[2] + [.030, -.060, -.022], E[2] + [.030, -.135, -.045]], 10)]; TS = CO[2][-1]
    def cord(P):
        d = np.full(len(P), 9.)
        for c in CO: T, O, D = along(P, c); d = np.minimum(d, np.sqrt((O * O).sum(1)) - .0066 - .0010 * np.sin(T * 60))
        for (a, dd, L), e, r in zip(DRONES, E, (.0235, .0215, .0215)): d = np.minimum(d, ring(P, e, dd, r, .0060))
        for q in (TS, CO[0][5] * 0 + TS + [.022, .010, .006]): d = np.min([d, ell(P, q, (.0120, .0120, .0120)), smax(np.hypot(P[:, 0] - q[0], P[:, 2] - q[2]) - .0095 - .11 * np.maximum(q[1] - .014 - P[:, 1], 0) - .0012 * np.sin(np.arctan2(P[:, 0] - q[0], P[:, 2] - q[2]) * 9), np.maximum(P[:, 1] - q[1] + .006, q[1] - .085 - P[:, 1]), .003)], 0)
        return d
    lo, hi = around(np.vstack(CO + [E]), .035); lo[1] -= .07; add('cord', cord, lo, hi, 1100, Wt(Drones=1), lambda t: tone(value(t) + .03 + .08 * np.sin(t['P'] @ A([600, 700, 300.])), 'saffron'), h=.0044, stuff=dict(saffron='silk'))
    # two ribbons at the top of the big one
    RB = [curve([RIB + o + A(p) for p in pts], 24) for pts in (((0, 0, 0), (.030, -.070, -.050), (.020, -.170, -.060), (.045, -.300, -.105), (.030, -.420, -.110)), ((0, 0, 0), (-.022, -.060, -.055), (.000, -.160, -.095), (-.020, -.270, -.110), (.004, -.360, -.150)))]; rn = nrm(A([.45, .0, 1.]))
    def ribbon(P):
        d = ring(P, RIB + o, DRONES[0][1], .0255, .0075)
        for c in RB: T, O, D = along(P, c); n = nrm(np.cross(D, rn)); w = np.einsum('ij,ij->i', O, n); q = np.linalg.norm(O - w[:, None] * n, axis=1); e = np.einsum('ij,ij->i', O, D); d = np.minimum(d, smax(np.maximum(q * .9 - .0036, np.abs(w) - .0175 * sst(0, .08, T) - .004), np.abs(e) - .003 + .5 * np.maximum(.016 - np.abs(w), 0) * (T > .99), .002))
        return d
    fr_ = lambda P: RIB[1] + o[1] - P[:, 1]
    add('ribbon', ribbon, *around(np.vstack(RB), .034), 1100, Wt(Drones=lambda P: sst(.05, .0, fr_(P)), Ribbon=lambda P: sst(.0, .05, fr_(P)) * sst(.24, .12, fr_(P)), RibbonT=lambda P: sst(.12, .24, fr_(P))), lambda t: np.where((along(t['P'], RB[0])[1] ** 2).sum(1)[:, None] < (along(t['P'], RB[1])[1] ** 2).sum(1)[:, None], tone(value(t) + .05, 'azure'), tone(value(t) + .03, 'saffron')), h=.0042, stuff=dict(azure='silk', saffron='silk'))
    # the silver chanter: seven holes in front, with light in them
    d = SOLE - STOCK; L = np.linalg.norm(d); pf = [(-.01, .0225), (.030, .0235), (.050, .0270), (.060, .0200), (.072, .0135), (.16, .0130), (.30, .0155), (L - .050, .0175), (L - .026, .0250), (L - .012, .0385), (L - .004, .0395), (L, .0350)]
    def chanterp(t, q):
        y = q[0] * L; k = value(t); c = metal('steel', k0=.10)(t); c = shade(c, [.42, .36, .48], .8 * sst(.3, .7, np.sin(q[2] * 5 + y * 210)) * ((np.abs(y - .040) < .010) | (np.abs(y - L + .038) < .009))); ho = np.hypot(((y - .0950) / .0320 % 1 - .5) * .0320, q[2] * q[1]); on = (y > .095) * (y < .095 + .0320 * 7); c = mix(c, tone(0 * k + .10, 'night'), sst(.0078, .0062, ho) * on); return mix(c, glow(tone(0 * k + .66, 'ghost'), sst(.0060, .0046, ho) * on), sst(.0060, .0046, ho) * on)
    turned(STOCK, d, L, pf, chanterp, 'chanter', Wt(Chanter=1), 1100, out=.050, h=.0038, res=1.4)
    d = LIPS - BLOW; L2 = np.linalg.norm(d); pb = [(-.03, .0205), (.05, .0210), (.062, .0240), (.072, .0150), (.20, .0135), (L2 - .125, .0135), (L2 - .112, .0195), (L2 - .100, .0195), (L2 - .092, .0115), (L2, .0090)]
    turned(BLOW, d, L2, pb, lambda t, q: (lambda y, k: mix(mix(tone(k, 'ebony'), tone(k + .05, 'horn'), 1. * (y > L2 - .116)), metal('steel', k0=.06)(t), 1. * (np.abs(y - .062) < .010)))(q[0] * L2, value(t) + .04), 'blowpipe', Wt(Blow=1), 520, out=.032, h=.0038)

# ---------------------------------------------------------------- the third hand, and the sword in it. Both are the weapon: the grip is at 0 and the blade goes up
def third_hand(K):
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; wW = Wt(Weapon=1); BL = .96
    def blade(P):
        x, y, z = P.T; hw = prof(y, [(.07, .044), (.30, .0425), (.70, .0365), (.90, .0285), (BL, .0015)]); th = .0095 * np.clip(1 - np.abs(x) / np.maximum(hw, 1e-3), 0, 1) + .0012; fu = .0038 * np.exp(-(x / .0085) ** 4) * sst(.70, .60, y); return smax(np.maximum(np.abs(z) - th + fu, (np.abs(x) - hw) * .9), np.maximum(.070 - y, y - BL), .002)
    def bladep(t):
        x, y, z = t['P'].T; k = value(t); c = metal('steel', k0=.06)(t); hw = prof(y, [(.07, .044), (.30, .0425), (.70, .0365), (.90, .0285), (BL, .0015)]); c = mix(c, tone(k + .32, 'steel'), .7 * sst(.0065, .0035, hw - np.abs(x))); a = .0062 * np.sin(y * 62); kn = np.minimum(np.abs(x - a), np.abs(x + a)); on = sst(.0027, .0015, kn) * sst(.56, .50, y) * sst(.10, .13, y); return mix(c, glow(tone(0 * k + .60, 'ghost'), .9 * on), .9 * on)   # a plait runs down the middle of it
    add('blade', blade, (-.058, .06, -.02), (.058, BL + .01, .02), 700, wW, bladep, h=(.0034, .0080, .0026), group=1, res=1.25)
    ARM = A([.145, .128, 0]); QF = [ARM + A([np.cos(a), np.sin(a), 0]) * .0178 for a in (pi / 4 - .0, pi * 3 / 4, pi * 5 / 4, pi * 7 / 4)]
    def hilt(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); y = P[:, 1]; d = smax(np.hypot(X[:, 0], P[:, 2]) - prof(y, [(-.135, .0150), (-.05, .0190), (.02, .0165), (.065, .0190)]), np.maximum(-.135 - y, y - .070), .004); d = np.minimum(d, cap(X, (.0, .070, 0), ARM - [.016, .014, 0], .0185, .0125)); d = np.minimum(d, smax(rbox(P, (0, .085, 0), (.030, .034, .0125), .008), -9 + 0 * y, .001))
        for q in QF: d = np.minimum(d, ring(X, q, (0, 0, 1), .0125, .0068))
        pm = smax(np.linalg.norm((P - [0, -.160, 0]) * [1, 1, 1.9], axis=1) - .0370, -9 + 0 * y, .001) * .7; return np.min([d, pm, ell(P, (0, -.200, 0), (.0085, .0100, .0085))], 0)
    def hiltp(t): x, y, z = t['P'].T; k = value(t); c = metal('steel', k0=.02)(t); g = (y < .060) & (y > -.130) & (np.hypot(x, z) < .026); w = np.sin(y * 330 + np.arctan2(x, z)); c = np.where(g[:, None], tone(k + .05 + .12 * w, 'umber'), c); r = np.hypot(x, y + .160); pm = sst(.0175, .0160, r) * (np.abs(z) > .012); return mix(c, glow(tone(0 * k + .55, 'ghost'), .8 * pm), pm)
    add('hilt', hilt, (-.20, -.215, -.030), (.20, .175, .030), 1500, wW, hiltp, h=.0044, group=1, res=1.2)
    # twice as big as a man's, with fingers a little too long and one joint too many. It ends in mist
    s = 1.55; CX = .070 * s; G0 = A([-CX, -.022, 0]); q_ = lambda P: (P - G0) * [1, 1, -1] / s; RW = (-.045, -.015, .015, .045)
    FI = [[(.038, g, -.040), (.080 * l, g, -.036), (.104 * l, g * .98, -.008), (.094 * l, g * .97, .022), (.062 * l, g * .96, .034), (.036, g * .95, .027)] for g, l in zip(RW, (.90, 1.0, 1.02, .95))]; TH = [(-.030, .040, .010), (-.002, .064, .034), (.040, .056, .048), (.082, .046, .034)]
    TA = [curve([G0 + A(p) * [1, 1, -1] * s for p in pts], 26) for pts in (((-.05, 0, -.012), (-.13, -.014, -.010), (-.205, -.050, .012), (-.262, -.118, .010), (-.345, -.145, -.030)), ((-.06, .012, -.010), (-.14, .020, -.030), (-.215, .004, -.044), (-.285, .020, -.020), (-.330, .072, -.006)), ((-.06, -.018, 0), (-.13, -.052, .018), (-.175, -.110, .022), (-.165, -.180, .0), (-.205, -.240, -.020)))]
    def ghost(P):
        q = q_(P); d = blend(.022, rbox(q, (.006, 0, -.026), (.040, .056, .021), .019), cap(q, (-.060, 0, -.010), (-.02, 0, -.018), .030, .036), ell(q, (-.016, .034, .004), (.034, .024, .022)))
        for f in FI:
            rs = (.0170, .0152, .0142, .0132, .0118, .0088)
            for u, v, a, b in zip(f, f[1:], rs, rs[1:]): d = smin(d, cap(q, u, v, a, b), .005)
            for p, r in zip(f[:3], (.0185, .0165, .0155)): d = blend(.006, d, ell(q, p, (r, r, r)))
        for u, v, a, b in zip(TH, TH[1:], (.022, .0185, .0160), (.0185, .0160, .0105)): d = smin(d, cap(q, u, v, a, b), .010)
        d = d * s
        for c, r0 in zip(TA, (.050, .036, .036)): T, O, D = along(P, c); a = np.arctan2(O[:, 1], O[:, 2]); d = smin(d, (np.sqrt((O * O).sum(1)) - r0 * (1 - T) ** .8 * (1 + .12 * np.sin(a * 3 + T * 14)) - .0015) * .85, .030)
        return d
    def ghostp(t):
        P = t['P']; q = q_(P); k = value(t); fr = 1 - np.abs(t['N'][:, 2]); mist = sst(-.05, -.20, q[:, 0]); k2 = .42 + .55 * (k - .46) + .22 * fr + .12 * sst(.1, .8, t['cv']); gy = np.min([np.abs(q[:, 1] - v) for v in RW], 0); k2 = k2 - .16 * np.exp(-((gy - .0150) / .0030) ** 2) * (q[:, 0] > .045) + .16 * mist + .10 * np.sin(P @ A([20, 34, 16.]) * 2 + 4 * noise(P, 9)) * mist; return glow(tone(k2, 'ghost'), .55 + .35 * mist)
    lo, hi = around(np.vstack(TA + [A([G0 + A(p) * [1, 1, -1] * s for f in FI + [TH] for p in f])]), .062); add('ghost', ghost, lo, hi, 3000, wW, ghostp, h=.0064, group=1, res=1.0, stuff={'*': 'ghost'})
if __name__ == '__main__': finish('Piper', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
