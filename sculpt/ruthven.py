"""Ruthven, a captain in King James's navy whom something bit on Santorini: a gentleman from the boots up, and since that night something else above the collar.
python ruthven.py out.pkl [final]

From the references. There was no uniform yet, so an officer wore what he could pay for. Two portraits at Greenwich show what that was: an officer of 24, painted in 1619, in a black silk doublet
and wide hose with rows of braid and a tall black hat, and Sir Thomas Love, who was a captain in the fleet of 1620, in a grey doublet under a loose braided coat with gold buttons, with lace turned back over
his cuffs, one hand on his hip. Over that a man at sea had a sea-gown, a long coarse coat with a high collar. His badge is the Lord Admiral's: an anchor fouled by its own cable. A captain's whistle hangs on a gold chain.
At court men let one lock grow long and laid it over the left shoulder, tied with a ribbon.
What is not from there: the coat is cut closer and its collar stands up as no tailor's ever did, and it is lined with the color he thinks about. His left hand is bare, because he has thrown that glove at so many people.
From above he is a black hat with a gold edge and a white plume, turned up in front like a cocked hat, in a tall red collar, on a long blue coat."""
from common import *
from kratt import tube, turnm
from face import Face, inside, ringed
from surface import MATERIAL
S = dict(hand=1.04, head=1.05, leg=1.20, wide=.93, arm=1.04, sunk=-.016, ahead=.006, tris=.66)
RAMPS['navy'] = ['03040f', '070a1e', '0c1230', '141d48', '243264', '4c6092', 'a8bcdc']; RAMPS['blood'] = ['1c0412', '48081e', '82102a', 'b41e32', 'd8443e', 'f08a68', 'ffd4b0']; RAMPS['ivory'] = ['4c3c48', '8c7668', 'bea98c', 'e0cfae', 'f3e8cf', 'fdf7e8', 'ffffff']
RAMPS['lace'] = ['55607c', '8d97b2', 'bcc4d4', 'dde1e8', 'f2f3f3', 'fcfbf6', 'ffffff']; RAMPS['gilt'] = ['1c0c14', '4a2818', '8a5a22', 'c08a34', 'e6bc5c', 'fae6a0', 'fffbe0']; RAMPS['jet'] = ['05040b', '0e0c16', '191722', '2b2834', '484454', '7a768a', 'c4c2d0']; RAMPS['pallor'] = ['2a2644', '5f5c80', '9793b0', 'c0bccc', 'dcd9e0', 'efedee', 'ffffff']
RAMPS['raven'] = ['05040b', '0d0c17', '191826', '2b2b3e', '48495f', '7d8099', 'c8cce0']; RAMPS['blade'] = ['1a1c34', '46506e', '8390ac', 'b6c2d4', 'dbe4ee', 'f3f8fb', 'ffffff']; RAMPS['kid'] = ['3c2c2c', '7a6050', 'b09474', 'd6bf98', 'eedfc0', 'fbf3de', 'ffffff']
MATERIAL.update(navy='felt', blood='damask', ivory='damask', lace='lace', gilt='gold', jet='felt', pallor='skin', raven='hair', blade='steel', kid='hide')
nrm_ = nrm

def anchor(x, y, k=1.):
    "the badge, flat: how far a place is outside an anchor about .11 k high. The cable winds about it"
    x, y = x / k, y / k; X = np.abs(x); d = np.maximum(X - .0052, np.abs(y + .002) - .040); d = np.minimum(d, np.abs(np.hypot(x, y - .0485) - .0092) - .0036); d = np.minimum(d, np.maximum(X - .0225 - .2 * np.abs(y - .0315), np.abs(y - .0300) - .0040))
    r = np.hypot(x, y - .004); arms = np.maximum(np.abs(r - .0430) - .0052 - .10 * np.maximum(y + .030, 0), y + .0085 + .12 * X); fl = np.maximum(np.maximum(np.abs((X - .0375) * .55 + (y + .0110) * .83) - .0125, np.abs((X - .0375) * .83 - (y + .0110) * .55) - .0130 - .55 * ((X - .0375) * .55 + (y + .0110) * .83)), -.9 * ((X - .0375) * .55 + (y + .0110) * .83) - .012); d = np.minimum(np.minimum(d, arms), fl)
    cab = np.maximum(np.abs(x - .0165 * np.sin((y - .040) * 72)) - .0042, np.maximum(-.045 - y, y - .044)); return np.minimum(d, cab) * k, cab * k

# the skirts of his coat. v: how far down, from 0 at the hips to 1 at the hem. u: how far round, from 0 at the front edge to 1 at the slit behind. Six strings of bones carry them, three on each side
HIP_Y, HEM_Y = 1.130, .395
SKIRT_V, SKIRT_U = (0., .36, .68, 1.), ((1, .05), (1, .45), (1, .92), (-1, .92), (-1, .45), (-1, .05))
def coat_r(y): return prof(y, [(HEM_Y - .05, .452), (.55, .418), (.75, .368), (.90, .332), (1.00, .312), (1.08, .282), (1.20, .210), (1.285, .188), (1.38, .200), (1.50, .228), (1.60, .242), (1.68, .228), (1.74, .190), (1.79, .135)])
def coat_open(y): return prof(y, [(HEM_Y - .05, 1.12), (.60, 1.00), (.85, .84), (1.10, .70), (1.28, .60), (1.45, .58), (1.60, .52), (1.72, .42), (1.80, .60)])   # half the gap in front
def coat_fold(th, y): v = np.clip((HIP_Y + .08 - y) / (HIP_Y + .08 - HEM_Y), 0, 1.1); return .048 * v ** .8 * np.sin(np.abs(th) * 9.5 + 1.2 + .5 * v) + .016 * v * np.sin(th * 17 + 1 + 1.5 * np.sin(np.abs(th) * 2))
def coat_at(x, u, v): y = HIP_Y + (HEM_Y - HIP_Y) * v; r = coat_r(A([y]))[0]; o = coat_open(A([y]))[0]; a = x * (o + u * (pi - o)); return A([r * np.sin(a), y, .86 * r * np.cos(a)])
STRINGS = ('A', 'B', 'C', 'D', 'E', 'F')   # from his left knee round behind him to his right knee

def own(J, HC):
    "his own bones: the coat, the ends of his sash, the long lock, the whistle, hat and plume, and the fingers of his bare hand"
    h, c = J['hips'], J['chest']; hk = S['head']; a, g, p, W = palm(J, 'L'); hs = S['hand']; q = lambda u, v, w: W + (a * u + g * v + p * w) * hs
    B = [('Coat%s%d' % (n, i + 1), 'Coat%s%d' % (n, i) if i else 'Hips', coat_at(*t, SKIRT_V[i])) for n, t in zip(STRINGS, SKIRT_U) for i in range(3)]
    return B + [('Sash', 'Hips', h + A([.110, .050, .172])), ('Lock', 'Chest', HC + A([.086, -.190, .090])), ('Whistle', 'Chest', c + A([-.010, .070, .184])), ('Hat', 'Head', HC + A([0, .070, -.015]) * hk), ('Feather', 'Hat', HC + A([.10, .105, .02]) * hk), ('FingL', 'Hand.L', q(.092, 0, -.022)), ('TipL', 'FingL', q(.146, 0, -.012)), ('ThumbL', 'Hand.L', q(.030, .046, .006))]
def palm(J, s):
    "the directions of a hand as it was made: along the arm, up at the thumb, and out of the palm. And where the wrist is"
    x = 1 if s == 'L' else -1; m = A([x, 1, 1]); W = J['wrist'] * m; a = nrm(W - J['elbow'] * m); u = A([0, .15, 1.]); g = nrm(u - a * (a @ u)); return a, g, np.cross(a, g) * x, W

def build():
    K = kit(S, own); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P, f=.80: (np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f)); u = K.up
    K.wT = K.Wt(Hips=lambda P: sst(1.12 + u, 1.0 + u, P[:, 1]), Spine=lambda P: sst(1.0 + u, 1.12 + u, P[:, 1]) * sst(1.32 + u, 1.18 + u, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + u, 1.32 + u, P[:, 1]))
    coat(K); doublet(K); collar(K); head(K); hat(K); arms(K); hand(K); legs(K); rapier(K); return K

def doublet(K):
    "ivory silk, close to the body, drawn down to a point in front, with a row of gold buttons and braid on either side of them"
    J, add, Wt, value, metal, dy, py, sec = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec; gold = metal('gilt', k0=.04)
    DB = [(.90, .212), (.96, .194), (1.02, .172), (1.07, .160), (1.13, .160), (1.21, .176), (1.30, .197), (1.39, .208), (1.46, .196), (1.53, .156), (1.58, .106), (1.63, .078)]
    def body(P): th, r = sec(P); y = P[:, 1] - dy; return (r - prof(y, DB) - .020 * (P[:, 2] > 0) * np.cos(th) ** 4 * np.exp(-((y - 1.15) / .11) ** 2)) * .82
    K.body = body; BT = np.arange(1.09, 1.56, .044) + dy
    def low(th): return .945 + dy - .055 * np.exp(-(th / .30) ** 2)
    def f(P):
        th, r = sec(P); y = P[:, 1]; d = body(P); fr = P[:, 2] > 0; seam = np.abs(P[:, 0]); d = d - .0055 * fr * np.exp(-((seam - .004) / .013) ** 2) * sst(.98 + dy, 1.02 + dy, y); d = smax(d, low(th) - y, .006); d = smax(d, y - 1.625 - dy, .006)
        return np.minimum(d, np.where(fr & (seam < .03), np.sqrt(seam ** 2 + ((y - BT[np.abs(y[:, None] - BT).argmin(1)]) ** 2) + (np.maximum(np.abs(body(P) - .007), 0)) ** 2) - .0105, 9.))
    def paint(t):
        P = t['P']; th, r = sec(P); y = P[:, 1]; x = np.abs(P[:, 0]); fr = P[:, 2] > 0; k = value(t) + .04; c = tone(k, 'ivory'); i = np.abs(y[:, None] - BT).argmin(1); b = np.hypot(x, y - BT[i])
        br = np.abs(x - .030 - .12 * np.maximum(y - 1.10 - dy, 0)); ln = fr * np.maximum(sst(.0052, .0036, br), sst(.0040, .0024, np.abs(br - .0125))); pk = np.sin((x * 1.0 + y) * 210) * np.sin((x * 1.0 - y) * 210); c = mix(c, c * [.72, .62, .60], .55 * sst(.72, .90, pk) * sst(.050, .060, x - .12 * np.maximum(y - 1.10 - dy, 0)))   # pinked: rows of small cuts
        c = mix(c, c * [.55, .48, .50], .7 * fr * np.exp(-(x / .0028) ** 2)); c = dark(mix(c, tone(k - .04 + .10 * np.sin(y * 900), 'gilt'), ln), ln, .4); m = fr * sst(.0112, .0098, b); c = mix(c, c * .5, fr * sst(.0150, .0105, b)); return mix(c, gold(t), m)
    add('doublet', f, (-.24, .88 + dy, -.20), (.24, 1.64 + dy, .25), 1500, K.wT, paint, h=.0052, res=1.1)
    # ------------------------------------------------------------ a sash of red silk over it, knotted on his left, with gold at the ends
    SY = 1.052 + dy; kn = A([.098, SY - .004, .166])
    def lies(P): return np.maximum(body(P), (sec(P)[1] - .172) * .8)
    def sash(P): y = P[:, 1] - SY - .030 * P[:, 0] / .2; th, r = sec(P); w = .0042 * np.sin(y * 150 + 1.2 * np.sin(th * 3)); d = smax(np.abs(lies(P) - .0100 - w) - .0070 - .004 * np.exp(-(y / .03) ** 2), np.abs(y) - .0400, .006); return smax(d, np.where(np.abs(th) > coat_open(P[:, 1]) - .12, K.coat(P) + .024, -1.), .006)
    def silk(t, k0=0.): return tone(value(t) + k0, 'blood')
    add('sash', sash, (-.23, SY - .10, -.20), (.23, SY + .10, .26), 620, Wt(Hips=.55, Spine=.45), silk, h=.0052, res=.9)
    def tails(P):
        q = P - kn; d = blend(.014, ell(P, kn, (.034, .030, .026)), ell(P, kn + [.030, .016, .006], (.030, .020, .016)), ell(P, kn + [-.030, .010, .008], (.028, .018, .015)))
        for cx, L, a in ((.022, .300, .16), (-.026, .245, -.05)):
            v = np.clip(-q[:, 1] / L, 0, 1.); u = q[:, 0] - cx - a * .5 * v * L * 2 * .5; w = .016 + .032 * v; z = q[:, 2] - .010 - .032 * v + .010 * np.sin(u * 105 + 2 * v) * v; d = smin(d, smax(smax(np.abs(z) * .86 - .0062, np.abs(u) - w, .004), np.maximum(q[:, 1], -q[:, 1] - L), .004), .010)
        return d
    def tailsp(t): q = t['P'] - kn; L = np.where(q[:, 0] > .0 + .05 * np.maximum(-q[:, 1], 0) / .1 * .35, .300, .245); e = -q[:, 1] / L; k = value(t); g = sst(.845, .860, e); return dark(mix(silk(t), tone(k + .10 + .12 * np.sin(q[:, 0] * 900), 'gilt'), np.maximum(g, .9 * sst(.014, .010, np.abs(e - .79)))), g, .4)
    add('tails', tails, kn - [.11, .32, .07], kn + [.15, .05, .09], 760, Wt(Hips=lambda P: sst(-.10, .0, P[:, 1] - kn[1]), Sash=lambda P: sst(.0, -.10, P[:, 1] - kn[1]) + 1e-3), tailsp, h=.0046, res=1.1)
    # ------------------------------------------------------------ the falling band, all points and holes, and over it a chain with his whistle
    def under(P): return blend(.025, body(P) - .004, cap(P, py(0, 1.53, -.006), K.H(0, -.06, -.02), .086, .062))
    def cut(P):
        x, z = P[:, 0], P[:, 2]; X = np.abs(x); th = np.arctan2(x, z + .03); sc = .0075 * np.abs(np.sin(th * 15)); front = smax(X - .125, 1.440 + dy - P[:, 1] + .18 * X, .02); side_ = np.where(z > .02, front, smax(1.515 + dy - P[:, 1], X - .15, .02)); sl = .002 + .16 * np.maximum(1.560 + dy - P[:, 1], 0) - X; return smax(side_ + sc, sl * (z > 0) - 9 * (z <= 0), .006)
    def band(P): m = cut(P); d = np.abs(under(P) - .0100 - .003 * np.sin(P[:, 0] * 52 + 1) * sst(0, -.05, m)) - .0052; d = smax(d, m * .9, .004); return smax(d, P[:, 1] - 1.628 - dy + .25 * np.clip(P[:, 2], -.06, .09), .006)
    def bandp(t): P = t['P']; m = cut(P); k = value(t) + .10; c = tone(k, 'lace'); u = np.arctan2(P[:, 0], P[:, 2] + .03) * 15; hole = np.sin(u * 2 + 1.5) * np.cos(m * 330) ; c = mix(c, c * [.50, .50, .62], .75 * sst(.25, .6, hole) * sst(-.040, -.034, m) * sst(-.006, -.010, m)); return mix(c, c * [.60, .58, .68], .6 * np.exp(-((m + .043) / .0020) ** 2))
    add('band', band, (-.18, 1.40 + dy, -.12), (.18, 1.66 + dy, .24), 1000, Wt(Chest=lambda P: sst(1.63 + dy, 1.54 + dy, P[:, 1]) + .1, Neck=lambda P: sst(1.54 + dy, 1.63 + dy, P[:, 1])), bandp, h=.0046, res=1.25)
    def on(x, y, o): z = np.linspace(.35, .0, 600); q = np.stack([0 * z + x, 0 * z + y, z], 1); return A([x, y, z[int(np.argmax(np.min([body(q), band(q), K.coat(q) + 9 * (K.coat_edge(q)[0] < 0)], 0) < 0))] + o])
    K.on = on; WH = K.J['chest'] + A([-.010, .070, .184]); loop = curve([on(-.098, 1.535 + dy, -.004), on(-.100, 1.480 + dy, .006), on(-.074, 1.415 + dy, .008), WH + [0, .004, .0], on(.066, 1.420 + dy, .008), on(.098, 1.485 + dy, .006), on(.098, 1.535 + dy, -.004)], 90)
    def chain(P): T, O, D = along(P, loop); u = T * 46 * 2 * pi; n = nrm(np.cross(D, [0, 0, 1.])); a, b = (O * n).sum(1), np.linalg.norm(O - n * (O * n).sum(1)[:, None], axis=1); w = .5 + .5 * np.cos(u); return np.hypot(a / (.55 + .45 * w), b / (1 - .45 * w)) * .6 - .0044 + .0010 * np.cos(2 * u)
    add('chain', chain, *around(loop, .014), 620, Wt(Chest=1), gold, h=.0036, res=.9)
    def pipe(P):   # a boatswain's call: a ball with a hole, a pipe over it, and a keel to hold it by
        q = P - WH - [0, -.050, .010]; d = np.linalg.norm(q - [.010, -.022, 0], axis=1) - .0165; d = np.minimum(d, cap(q, (-.030, .030, 0), (.008, -.004, 0), .0058, .0075)); d = np.minimum(d, smax(np.abs(q[:, 2]) - .0026, rbox(q * [1, 1, 0], (-.012, -.008, 0), (.016, .012, .02), .008), .002)); return np.min([d, ring(q, (-.006, .044, 0), (0, 0, 1.), .0100, .0032), ring(q, (-.012, .026, 0), (0, 0, 1.), .0075, .0030)], 0)
    add('whistle', pipe, WH - [.05, .105, .03], WH + [.045, .02, .04], 420, Wt(Whistle=1), gold, h=.0034, res=1.2)

def coat(K):
    "dark blue wool to the middle of his calf, close at the waist and wide at the hem, open down the front and slit up the back, with gold braid on every edge"
    J, add, Wt, value, metal, dy, py = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py; gold = metal('gilt', k0=.04); sec = lambda P: K.sec(P, .86); CT = 1.795; SHO = J['shoulder']
    def outer(P):
        th, r = sec(P); y = P[:, 1]; d = (r - coat_r(y) - coat_fold(th, y)) * .70; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(.05, d, np.where(y > 1.35, cap(X, py(.085, 1.512, -.014), SHO + [-.004, -.004, 0], .078, .090), 9.))
    def edge(P):   # how far inside its edges: the front, the hem and the slit behind
        th, r = sec(P); y = P[:, 1]; a = np.abs(th); hem = HEM_Y + .012 * np.sin(a * 9.5 + 1.7) + .055 * sst(.35, 0, a - coat_open(y)); slit = np.where(y < .98, (pi - a) * r - .004 - .055 * np.clip((.98 - y) / .6, 0, 1), 9.); return np.minimum((a - coat_open(y)) * r, slit), y - hem
    K.coat = outer; K.coat_edge = edge
    def f(P):
        y = P[:, 1]; d0 = outer(P); e, h = edge(P); m = np.minimum(e, h); d = np.abs(d0 + .009) - .0090 - .0040 * np.exp(-((m - .011) / .008) ** 2); d = smax(d, -m * .85, .006); d = smax(d, y - CT, .01); q = np.where(P[:, 2] > -.02, 1., 0.)
        return smax(d, np.where(y > 1.35, np.abs(P[:, 0]) - SHO[0] - .010, -1.), .01)
    FR = np.array([1.305, 1.385, 1.465, 1.545, 1.625])   # where the braid loops across his chest to the buttons
    def paint(t):
        P = t['P']; th, r = sec(P); y = P[:, 1]; e, h = edge(P); m = np.minimum(e, h); inn = outer(P + t['N'] * .004) < outer(P); k = value(t) - .02; c = tone(k + .10 * np.clip(t['cv'], 0, 1), 'navy')
        g = np.maximum(sst(.0270, .0255, m) * sst(.0110, .0125, m), sst(.0055, .0040, np.abs(m - .0365))); g = np.maximum(g, .9 * (y < 1.2) * sst(.0048, .0034, np.abs(m - .0490 - .0062 * np.sin((np.where(h < e, th * r, y)) * 130))))
        i = np.abs(y[:, None] - FR).argmin(1); dyy = np.abs(y - FR[i]); ee = e - .030; loop = (ee > 0) * (ee < .085) * sst(.0045, .0032, np.abs(np.where(ee < .068, np.abs(dyy - .0075), np.hypot(ee - .068, dyy) - .0075 - .010 * 0))) ; btn = sst(.0125, .0108, np.hypot(ee - .070, dyy)) * (y > 1.25)
        b_ = pi - np.abs(th); cu = prof(y, [(.98, .20), (1.10, .24), (1.25, .34), (1.42, .52), (1.56, .74)]); sm_ = np.maximum(sst(.0046, .0034, np.abs(np.abs(b_ - cu) * r - .0050)), sst(.0046, .0034, np.abs(b_ * r - .0050))) * (y > .985) * (y < 1.60); bw = sst(.0165, .0145, np.hypot((b_ - .245) * r, y - 1.065)); g = np.maximum(g, .9 * sm_ * sst(1.0, .9, b_))
        br = tone(k + .12 + .09 * np.sin((y + th * r) * 800), 'gilt'); c = dark(mix(c, br, np.maximum(g, loop * (y > 1.25))), np.maximum(g, loop * (y > 1.25)), .45); c = mix(c, gold(t), np.maximum(btn, bw)); lin = tone(k + .03, 'blood'); lin = mix(lin, br, .9 * sst(.0120, .0105, m)); return np.where(inn[:, None], lin, c)
    def rows(v): m = A([(a + b) / 2 for a, b in zip(SKIRT_V, SKIRT_V[1:])]); m = np.r_[-.06, m]; return np.stack([np.interp(v, m, np.eye(4)[i]) for i in range(4)], 1)   # his hips, then the three bones of a string
    def v_(P): return (HIP_Y - P[:, 1]) / (HIP_Y - HEM_Y)
    def cols(P):
        th = np.arctan2(P[:, 0], P[:, 2] / .86); o = coat_open(P[:, 1]); q = (np.abs(th) - o) / (pi - o); k = [u for _, u in SKIRT_U[:3]]; W = np.stack([np.interp(q, k, e) for e in np.eye(3)], 1); z = 0 * W; return np.where(th[:, None] >= 0, np.concatenate([W, z], 1), np.concatenate([z, W[:, ::-1]], 1))   # the slit keeps left and right apart
    K.skirt = {'Coat%s%d' % (n, i): (lambda P, j=j, i=i: cols(P)[:, j] * rows(v_(P))[:, i]) for j, n in enumerate(STRINGS) for i in (1, 2, 3)}; top = lambda P: rows(v_(P))[:, 0]
    sh = lambda x: lambda P: .55 * sst(.19, .27, P[:, 0] * x) * (P[:, 1] > 1.45)
    w = Wt(Hips=lambda P: top(P) * sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: top(P) * sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]), UpperArm_L=sh(1), UpperArm_R=sh(-1), **K.skirt)
    add('coat', f, (-.50, HEM_Y - .03, -.47), (.50, CT + .02, .42), 5200, w, paint, h=.0066, res=1.05)
    # buttons that stand out from it, the same ones that the braid runs to
    at = []
    for x in (1, -1):
        for y in FR:
            a = np.linspace(.3, 1.6, 400); R = coat_r(A([y]))[0]; q = np.stack([R * np.sin(a) * x, 0 * a + y, .86 * R * np.cos(a)], 1); i = int(np.argmin(np.abs(edge(q)[0] - .100))); n = nrm(A([np.sin(a[i]) * x, 0, np.cos(a[i])])); z = np.linspace(-.03, .05, 200); p = q[i] + n * z[:, None]; at.append(p[int(np.argmax(outer(p) > 0))])
    at = A(at)
    add('buttons', lambda P: np.min([ell(P, b, (.0120, .0120, .0120)) for b in at], 0), *around(at, .02), 420, w, gold, h=.0040, res=.9)

def collar(K):
    "it stands up behind his head like two wings, blue without and red within"
    J, add, Wt, value, dy = K.J, K.add, K.Wt, K.value, K.up; C = A([0, 0, -.018]); B0, B1 = 1.500 + dy, 1.835 + dy
    def at(P): q = P - C; th = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2]); a = np.abs(th); y = P[:, 1]; v = np.clip((y - B0) / (B1 - B0), -.1, 1.1); return q, th, a, r, y, v
    def R(a, v): return prof(v, [(-.1, .172), (.0, .165), (.18, .150), (.45, .166), (.75, .196), (1., .232), (1.1, .245)]) * (1 + .10 * np.exp(-((a - 1.0) / .45) ** 2) * v) + .004 * np.sin(a * 11) * v
    def rim(a): return prof(a, [(0, 1.66), (.70, 1.690), (.92, 1.772), (1.10, 1.818), (1.35, 1.800), (1.75, 1.775), (2.3, 1.790), (pi, 1.812)]) + dy   # highest at two points beside his cheeks, and again behind
    def front(v): return prof(v, [(0, .86), (.25, .70), (.6, .78), (1., 1.00)])
    def ed(P): q, th, a, r, y, v = at(P); return np.minimum((a - front(v)) * r, (rim(a) - y) * .9)
    def f(P): q, th, a, r, y, v = at(P); m = ed(P); d = np.abs(r - R(a, v)) * .86 - .0082 - .0036 * np.exp(-((m - .009) / .007) ** 2); d = smax(d, -m, .005); return smax(d, B0 - y, .01)
    def paint(t):
        P = t['P']; q, th, a, r, y, v = at(P); m = ed(P); k = value(t); inn = (r < R(a, v)) ; br = tone(k + .14 + .09 * np.sin((a * r + y) * 800), 'gilt'); g = np.maximum(sst(.0240, .0225, m) * sst(.0085, .0100, m), sst(.0048, .0034, np.abs(m - .0330))); o = dark(mix(tone(k + .02, 'navy'), br, g), g, .45)
        bd = sst(.0130, .0115, m); return np.where(inn[:, None], dark(mix(tone(k + .10, 'blood'), br, bd), bd, .4), o)
    add('collar', f, (-.30, B0 - .01, -.30), (.30, B1 + .01, .22), 1900, Wt(Chest=lambda P: sst(1.72 + dy, 1.55 + dy, P[:, 1]) + .45, Neck=lambda P: .55 * sst(1.55 + dy, 1.72 + dy, P[:, 1])), paint, h=.0054, res=1.25)

def head(K):
    J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    # a narrow face, handsome and starved: high cheekbones with hollows under them, a fine straight nose, heavy lids, and a mouth that is amused. In centimetres, as in face.py
    MOVE = {10: (0, 8.7, 4.3), 152: (0, -10.0, 5.2), 377: (1.55, -9.8, 4.8), 400: (2.7, -9.0, 3.6), 1: (0, -2.05, 7.9), 2: (0, -2.90, 6.1), 358: (1.32, -1.80, 4.9), 327: (1.02, -2.50, 5.5), 168: (0, 3.3, 5.75), 6: (0, 1.3, 7.05), 0: (0, -4.45, 6.0), 17: (0, -6.05, 5.9), 291: (2.50, -4.95, 4.3), 13: (0, -4.98, 5.7), 14: (0, -5.14, 5.7),
            397: (4.9, -6.3, -.2), 288: (5.9, -3.8, -1.8), 365: (4.0, -7.9, 1.4), 454: (7.0, .7, -2.4), 356: (7.0, 2.5, -2.0), 345: (6.6, .55, 2.5), 362: (1.72, 2.10, 3.6), 263: (5.15, 2.85, 2.5), 386: (3.40, 2.95, 4.1), 374: (3.45, 1.80, 3.7), 285: (1.20, 3.30, 5.95), 334: (4.3, 4.85, 5.0), 300: (6.2, 4.6, 2.7), 425: (3.65, -3.2, 2.25)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.9, -3.8), (7.3, 9.5, 9.0)), ell(X, (0, -3.6, -.6), (5.2, 4.8, 4.6)))
    FC = Face(H(0, .004, .052), .0116 * hk, MOVE, crown); cm, sm = FC.cm, .0116 * hk; K.FC = FC
    LID = ringed(A([(1.66, 1.96), (2.18, 2.40), (2.95, 2.68), (3.75, 2.84), (4.55, 2.90), (5.12, 2.86), (4.62, 2.26), (3.90, 1.84), (3.05, 1.70), (2.2, 1.80)]), 90); BALL, RB = A([3.42, 2.32, 2.10]), 1.86
    part = lambda x: prof(x, [(0, -5.06), (.8, -5.02), (1.7, -5.10), (2.55, -4.98)]); bow = lambda x: prof(x, [(0, -4.62), (.5, -4.52), (1.3, -4.72), (2.1, -4.94), (2.55, -4.98)]); low = lambda x: prof(x, [(0, -5.86), (.8, -5.80), (1.7, -5.48), (2.55, -4.98)])
    FOLD = curve([(1.75, -1.7, 0), (2.60, -3.0, 0), (3.20, -4.4, 0), (3.25, -5.8, 0)], 24)
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1))
    EAR = turnm(-.42, 0, 0) @ turnm(0, -.16, 0)
    def skull(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 7.5) & (X[:, 1] > -9.5); e = X[near]; f = d[near]
        f = blend(.5, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .22))); f = blend(.9, f, cap(e, (1.1, 3.45, 5.50), (4.8, 4.45, 4.05), .58, .42)); ins = inside(e[:, :2], LID); f = f + .09 * np.exp(-((ins + .50) / .12) ** 2) * (e[:, 1] > 2.4) * (e[:, 2] > 1.5) + .08 * np.exp(-((ins + .75) / .18) ** 2) * (e[:, 1] < 2.0) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f)
        f = blend(.35, f, cap(e, (0, -4.76, 5.55), (1.8, -4.96, 4.80), .34, .16), cap(e, (0, -5.46, 5.50), (1.7, -5.38, 4.78), .46, .20)); f = f + .15 * np.exp(-((e[:, 1] - part(e[:, 0])) / .13) ** 2) * sst(2.65, 2.0, e[:, 0]) * (e[:, 2] > 2.5); T, g = two(e, FOLD); f = f + .13 * np.exp(-(g / .30) ** 2) * np.sin(pi * np.clip(T * .9 + .1, 0, 1))
        for sx in (.95,): f = np.minimum(f, smax(cap(e, (sx, -4.95, 5.62), (sx, -5.72, 5.98), .17, .035), e[:, 1] + 4.9, .05))   # the points of two teeth over his lip
        f = blend(.35, f, ell(e, (.98, -1.95, 5.45), (.52, .50, .70))); f = smax(f, -ell(e, (.58, -2.54, 5.80), (.32, .22, .60)), .12); d[near] = f
        E0 = (X - A([6.95, .5, -3.3])) @ EAR; tipy = E0[:, 1] - .9; rim = np.hypot(E0[:, 1] / (3.1 + .30 * np.maximum(E0[:, 1], 0)), E0[:, 2] / np.maximum(1.75 + .17 * np.minimum(E0[:, 1], 0) - .33 * np.maximum(E0[:, 1], 0), .25)); ear = smax((rim - 1) * 1.3, np.abs(E0[:, 0] - .42 - .30 * np.minimum(rim, 1.2) ** 2) - .28, .22)   # drawn up to a point
        return blend(.45, d, blend(.25, smax(ear, -ell(E0, (.95, -.35, .55), (.42, .85, .55)), .2), ell(E0, (.35, -.4, 1.15), (.40, .55, .32)))) * sm
    def facep(t):
        q = cm(t['P']); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.3, 2., z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); k = .46 + .86 * (k - .46) + .075 - .10 * sst(6.5, 11., y); c = tone(k, 'pallor'); P = t['P']
        m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2)
        c = m(c, [1.06, .84, .86], fr * (.50 * spot(4.7, -.2, 1.6, 1.0) + .42 * spot(0, -1.9, 1.1, 1.1))); c = m(c, [.66, .60, .76], .78 * fr * spot(4.6, -3.4, 1.5, 2.2)); c = m(c, [.80, .76, .88], .5 * fr * spot(5.9, 4.6, 1.2, 2.0)); c = m(c, [1.06, .82, .84], .6 * sst(6.9, 7.5, x) * sst(4.5, 3.5, np.abs(y)))
        c = m(c, [.62, .36, .46], fr * (.80 * spot(3.4, 2.9, 2.2, .85) + .50 * spot(1.5, 2.5, .75, 1.2))); c = m(c, [.72, .44, .54], .70 * fr * np.exp(-(((x - 3.5) / 1.7) ** 2 + ((y - .95 + .06 * (x - 3.4) ** 2) / .50) ** 2)))   # he has not slept since Santorini
        c = m(c, [.64, .46, .54], fr * (.50 * spot(0, -3.1, 1.0, .36) + .55 * drawn(np.hypot((x - .98) / .50, (y + 1.92) / .62) - 1, .18) * sst(1.05, 1.3, x) + .40 * spot(0, -6.45, 1.2, .30))); c = m(c, [.30, .18, .28], .85 * fr * np.exp(-(((x - .60) / .33) ** 2 + ((y + 2.54) / .17) ** 2)) * (z > 4.6)); T, g = two(np.stack([x, y], 1), FOLD); c = m(c, [.66, .50, .60], .55 * fr * drawn(g, .16) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)))
        c = m(c, [1.10, 1.10, 1.08], fr * (.6 * np.exp(-((sx - .12) / .24) ** 2) * sst(-1.9, -1.2, y) * sst(3.2, 2.2, y) + .8 * np.exp(-(((sx - .14) / .30) ** 2 + ((y + 1.65) / .26) ** 2)) + .55 * spot(5.1, 1.0, 1.0, .35)))
        mo = (z > 2.5) * sst(2.56, 2.30, x); up = mo * sst(-.05, .05, bow(x) - y) * sst(-.03, .03, y - part(x)); lo = mo * sst(-.07, .07, y - low(x)) * sst(-.03, .03, part(x) - y); lip = tone(k, 'pallor'); c = mix(c, lip * [.78, .26, .32], .88 * up); c = mix(c, lip * [.88, .32, .36], .85 * lo); c = mix(c, A([.16, .03, .07]), .9 * mo * drawn(y - part(x), .080))
        fang = (np.abs(x - .95) < .19 - .17 * np.clip((-4.95 - y) / .78, 0, 1)) * (y < -4.96) * (y > -5.78) * (z > 5.45); c = np.where(fang[:, None], A([.99, .98, .95]) * (1 - .18 * sst(-5.05, -4.96, y))[:, None], c)
        i = inside(np.stack([x, y], 1), LID); eye = z > 1.2; top_ = sst(2.0, 2.3, y - .16 * (x - 3.4)); c = m(c, [.46, .28, .38], .8 * eye * drawn(i + .48, .10) * top_); c = mix(c, A([.08, .03, .07]), eye * top_ * sst(-.24, -.13, i)); c = m(c, [.58, .26, .34], .85 * eye * (1 - top_) * sst(-.18, -.05, i))
        yb = prof(x, [(.85, 3.25), (2.2, 3.90), (4.2, 5.10), (6.2, 4.75)]); w_ = prof(x, [(.85, .40), (1.8, .48), (4.0, .38), (6.2, .08)]); stroke = .5 + .5 * np.sin((x * 1.5 - (y - yb) * 2.0) * 7 + 3 * noise(P, 60)); w = sst(1.3, .55, np.abs(y - yb) / w_ + .34 * stroke) * sst(.65, 1.1, x) * sst(6.4, 5.9, x); c = mix(c, tone(k - .40 + .18 * stroke, 'raven'), .95 * fr * w)
        # a thin moustache, and a tuft on the chin that comes to a point
        ym = prof(x, [(.0, -3.70), (.35, -3.72), (1.2, -3.92), (2.4, -4.45), (3.2, -4.55), (3.9, -4.10)]); wm = prof(x, [(.0, .10), (.35, .30), (1.2, .40), (2.4, .26), (3.9, .05)]); s2 = .5 + .5 * np.sin((x * 2.2 + (y - ym) * 2.4) * 6 + 2 * noise(P, 60)); mu = sst(1.25, .6, np.abs(y - ym) / wm + .3 * s2) * sst(.12, .30, x) * sst(3.9, 3.5, x); return mix(c, tone(k - .40 + .18 * s2, 'raven'), .94 * fr * mu)
    wH = Wt(Head=1); lo, hi = H(-.135, -.165, -.170), H(.135, .165, .165); add('head', skull, lo, hi, 3600, wH, facep, h=.0027, res=2.7, squash=(1, 1, .55), soft=.0055)
    def beard(P): q = cm(P); d = cap(q, (0, -7.3, 6.0), (0, -9.6, 6.1), .80, .72); d = blend(.5, d, cap(q, (0, -9.6, 6.1), (.15, -12.0, 6.5), .72, .10)); an = np.arctan2(q[:, 0], q[:, 2] - 4.8); return smax(d - .10 * np.abs(np.sin(an * 7 + q[:, 1] * .8)), -6.75 - .0 * an + q[:, 1] * 0 + (q[:, 1] + 6.75), .3) * sm * .85 if False else (d - .10 * np.abs(np.sin(an * 7 + q[:, 1] * .8))) * sm * .85
    def beardp(t): q = cm(t['P']); an = np.arctan2(q[:, 0], q[:, 2] - 4.8); return tone(value(t) - .30 + .14 * np.sin(an * 14 + q[:, 1] * 1.6), 'raven')
    add('beard', beard, H(-.022, -.190, .070), H(.022, -.095, .150), 240, wH, beardp, h=.0030, res=1.5)
    N0, N1 = J['neck'] + [0, -.06, -.004], H(0, -.020, -.012); add('neck', lambda P: smax(cap(P, N0, N1, .060, .055) - .006 * np.exp(-(((P[:, 0]) / .014) ** 2 + ((P[:, 1] - J['neck'][1] - .035) / .022) ** 2)) * (P[:, 2] > 0), P[:, 1] - HC[1] + .02, .01), N0 - .08, N1 + .08, 260, Wt(Neck=lambda P: sst(HC[1] - .05, HC[1] - .12, P[:, 1]) + .01, Head=lambda P: sst(HC[1] - .12, HC[1] - .05, P[:, 1])), lambda t: tone(value(t) + .03, 'pallor') * [.94, .92, .96], h=.0055, res=1.2)
    for s, x in (('L', 1), ('R', -1)):
        at_ = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.38, 2.30; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), LID); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.95, .88, .86]), (len(X), 1)); c = mix(c, c * [.95, .62, .62], .8 * sst(.9, 1.7, np.abs(X - ix))); ir = mix(np.tile(hexc('b01426'), (len(X), 1)), hexc('ff6a4a'), sst(.25, -.6, Y - iy) * .9) * (1 + .16 * np.sin(a * 17) * sst(.35, .6, r))[:, None]
            c = mix(c, hexc('2a0610'), sst(.84, .78, r)); c = mix(c, ir, sst(.74, .64, r)); c = glow(c, .9 * sst(.74, .64, r) * sst(.28, .40, r)); c = mix(c, A([.03, .01, .03]), sst(.34, .28, r)); c = c * (1 - .50 * sst(.50, .0, i) * sst(1.9, 2.5, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.19, .13, np.hypot(X - ix - .28 * x, Y - iy - .24)))
        add('eye' + s, lambda P, at_=at_: ell(P, at_, A([1, 1, 1.]) * RB * sm), at_ - RB * sm * 1.1, at_ + RB * sm * 1.1, 200, wH, eyep, h=.0022, res=2.4, stuff={'*': 'none'})
    # ------------------------------------------------------------ black hair, parted under the hat and combed back behind the ears, to his shoulders inside the collar
    def hp(q): an = np.arctan2(q[:, 0], q[:, 2] + 3.4); A_ = np.abs(an); lo = prof(A_, [(0, 8.6), (.42, 8.2), (.66, 6.6), (.86, 3.6), (1.02, 1.0), (1.16, -1.6), (1.30, -4.6), (1.50, -8.0), (1.85, -10.6), (2.4, -12.2), (3.15, -12.8)]); return an, A_, lo
    def locks(an, y): u = an * 8.6 + .55 * np.sin(y * .55 + an * 3) + .7 * np.sin(an * 3 + .6); return np.abs(np.sin(u)), np.sin(an * 33 + 1.5 * np.sin(y * .7 + an * 5))
    def hair(P):
        q = cm(P); an, A_, lo = hp(q); b, f = locks(an, q[:, 1]); y = q[:, 1]; wv = .35 * np.sin(y * .75 + 1.5 * np.sin(an * 3)) * sst(1., -5., y); T = .70 + .62 * b ** .7 + .14 * f + .55 * sst(3., -3., y) + wv; base = FC.raw(q); col = (np.hypot(q[:, 0] / 1.0, (q[:, 2] + 3.6) / 1.06) - prof(y, [(-14, 5.9), (-9, 7.0), (-4, 7.1), (1, 6.6), (4, 6.2)])) * .9; d = np.where(y > 2.5, base - T, np.minimum(base - T + 9 * sst(2.5, -1, y) * 0, col - T * .85)); mixy = sst(4., 1., y); d = (base - T) * (1 - mixy) + np.minimum(base - T, col - T * .85) * mixy
        low_ = lo - .9 * b ** .6 - .25 * f; d = smax(d, (low_ - y) * .8, .5); ear = ell(np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1), (7.4, .9, -3.0), (2.2, 3.2, 2.3)); return smax(d, -ear * .8, .5) * sm * .82
    def hairp(t): q = cm(t['P']); an, A_, lo = hp(q); b, f = locks(an, q[:, 1]); k = value(t) - .33 + .18 * (b - .5) + .08 * np.sin(an * 58 + 2 * np.sin(q[:, 1] * .7 + an * 11)) + .05 * np.sin(an * 121 + q[:, 1]); k = k + .20 * np.exp(-((q[:, 1] + 1.5 + .8 * np.sin(an * 5)) / 1.5) ** 2); return tone(k, 'raven')
    add('hair', hair, H(-.135, -.215, -.185), H(.135, .165, .115), 2300, Wt(Head=lambda P: sst(HC[1] - .19, HC[1] - .06, P[:, 1]) + .15, Neck=lambda P: .85 * sst(HC[1] - .06, HC[1] - .19, P[:, 1])), hairp, h=.0036, res=1.5, soft=.004)
    # the lovelock: from behind his left ear forward over the collar and down his breast, tied with a red ribbon
    on = lambda x, y, o: K.on(x, HC[1] + y, o); LK = curve([H(.078, -.020, -.012), H(.090, -.080, .022), H(.090, -.140, .062), on(.084, -.215, .016), on(.080, -.280, .018), on(.066, -.345, .017), on(.074, -.395, .012)], 50); BOW = on(.079, -.288, .024)
    def lock(P): T, O, D = along(P, LK); e1 = nrm(np.cross(D, [0, 0, 1.])); e2 = np.cross(D, e1); a = np.arctan2((O * e1).sum(1), (O * e2).sum(1)); s_ = np.abs(np.sin(a * 1.5 + T * 17)); return (np.sqrt((O * O).sum(1)) - prof(T, [(0, .012), (.15, .0200), (.45, .0215), (.64, .0150), (.80, .0185), (.94, .0110), (1, .0030)]) * (.80 + .28 * s_)) * .72
    def lockp(t): T, O, D = along(t['P'], LK); e1 = nrm(np.cross(D, [0, 0, 1.])); e2 = np.cross(D, e1); a = np.arctan2((O * e1).sum(1), (O * e2).sum(1)); s_ = np.abs(np.sin(a * 1.5 + T * 17)); return tone(value(t) - .30 + .24 * (s_ - .5) + .07 * np.sin(a * 11 + T * 60), 'raven')
    wL = Wt(Head=lambda P: sst(HC[1] - .17, HC[1] - .05, P[:, 1]), Chest=lambda P: sst(HC[1] - .05, HC[1] - .17, P[:, 1]) * sst(HC[1] - .25, HC[1] - .17, P[:, 1]) + 1e-3, Lock=lambda P: sst(HC[1] - .17, HC[1] - .25, P[:, 1])); add('lovelock', lock, *around(LK, .040), 620, wL, lockp, h=.0038, res=1.3)
    def bow_(P):
        d = ell(P, BOW, (.0235, .0120, .0215))
        for x in (1, -1): d = np.minimum(d, smax(ell(P, BOW + A([.028 * x, .010, .016]), (.0270, .0150, .0100), turnm(0, 0, .5 * x)), -ell(P, BOW + A([.032 * x, .010, .020]), (.0150, .0070, .0120), turnm(0, 0, .5 * x)), .004)); d = np.minimum(d, smax(cap(P * [1, 1, 1], BOW + [0, 0, .014], BOW + A([.022 * x, -.058, .028]), .0095, .0120), np.abs(P[:, 2] - BOW[2] - .016 - .12 * (BOW[1] - P[:, 1])) - .0036, .002))
        return d
    add('ribbon', bow_, BOW - [.065, .080, .035], BOW + [.065, .040, .060], 380, Wt(Lock=1), lambda t: tone(value(t) + .06, 'blood'), h=.0034, res=1.1)

def hat(K):
    "black felt. The brim is fastened up in front with the Lord Admiral's anchor, and a white plume lies round the crown"
    J, H, hk, add, Wt, value, metal = K.J, K.H, K.hk, K.add, K.Wt, K.value, K.metal; gold = metal('gilt', k0=.06); HO = H(0, .072, -.014); RH = turnm(0, -.13, 0); loc = lambda P: (P - HO) @ RH / hk; RX, RZ = .1040, .1190
    def ang(q): return np.arctan2(q[:, 0] / RX, q[:, 2] / RZ), np.hypot(q[:, 0] / RX, q[:, 2] / RZ)
    def crown(q): a, r = ang(q); y = q[:, 1]; R = prof(y, [(-.03, 1.02), (0, 1.0), (.06, .93), (.115, .86), (.145, .78), (.160, .55)]) ; d = (r - R) * .105 * .92; top = y - .150 + .022 * np.exp(-((q[:, 0] / .030) ** 2)) - .020 * np.clip(-q[:, 2] / .1, -1, 1) * 0; return smax(smax(d, top, .022), -.020 - y, .006)
    def fr_(a): return np.exp(-(np.abs(a) / .80) ** 2.6)   # 1 where the brim is turned up, straight ahead
    def height(e, a): w = fr_(a); flat = -.010 + .030 * e / .1 * np.abs(np.sin(a)) ** 2 * 1.2 + .9 * np.maximum(e - .06, 0) ** 1.5 + .35 * e * sst(2.3, 3.1, np.abs(a)); return w * (-.004 + 2.9 * np.maximum(e - .007, 0) + .0 * e) + (1 - w) * flat
    def out(a): return prof(np.abs(a), [(0, .0500), (.45, .0530), (.80, .0720), (1.15, .1030), (1.57, .1140), (2.2, .1060), (2.7, .0930), (pi, .0880)])   # how far past the crown it reaches
    def brim(q):
        a, r = ang(q); e = (r - 1) * np.hypot(RX * np.sin(a), RZ * np.cos(a)); h = height(e, a); g = (height(e + .002, a) - height(e - .002, a)) / .004; n = np.sqrt(1 + g * g); L = out(a); m = (L - e - (q[:, 1] - h) * g / (1 + g * g)) * n   # how far inside its edge, along the felt
        d = np.abs(q[:, 1] - h) / n - .0062 - .0030 * np.exp(-((m - .006) / .006) ** 2); return smax(smax(d, -m, .004), -e - .010, .004), m, a
    def f(P): q = loc(P); return np.minimum(smin(crown(q), brim(q)[0], .012), 9.) * hk * .9
    def paint(t):
        q = loc(t['P']); b, m, a = brim(q); k = value(t) - .02; c = tone(k + .08 * np.clip(t['cv'], 0, 1), 'jet'); on = b < .006; br = tone(k + .20 + .09 * np.sin(a * 130), 'gilt'); g = on * np.maximum(sst(.0210, .0195, m), .9 * sst(.0040, .0028, np.abs(m - .0275))); c = dark(mix(c, br, g), g, .4)
        y = q[:, 1]; bd = ~on * sst(.046, .044, y) * sst(.000, .002, y); c = dark(mix(c, tone(k + .10, 'blood'), bd), bd, .4); return mix(c, br, ~on * np.maximum(sst(.0040, .0028, np.abs(y - .046)), sst(.0040, .0028, np.abs(y - .006))))
    lo, hi = H(-.262, .030, -.262), H(.262, .275, .215); wh = Wt(Hat=1); add('hat', f, lo, hi, 2100, wh, paint, h=.0050, res=1.35)
    # the anchor stands on the turned-up front, facing whoever he looks at
    def front(x, y): e = np.linspace(.0, .060, 240); z = []; w = 0; return np.interp(y, height(e, 0 * e), e)
    ya = .078; ez = front(0, ya); AO = A([0, ya, RZ + ez + .012]); sl = nrm(A([0, 2.9, 1.])); nn = np.cross([1., 0, 0], sl); RA = np.stack([A([1., 0, 0]), sl, nn], 1)
    def badge(P): q = (loc(P) - AO) @ RA; bend = q[:, 2] + 3.2 * q[:, 0] ** 2 * 1.3; d, cb = anchor(q[:, 0], q[:, 1], 1.18); return smax(d * .8, np.abs(bend) - .0068 - .003 * sst(0, -.005, d) - .002 * (cb < .001), .003) * hk
    def badgep(t): q = (loc(t['P']) - AO) @ RA; d, cb = anchor(q[:, 0], q[:, 1], 1.18); c = metal('gilt', k0=.14)(t); return glow(mix(c, c * [.72, .62, .60], .6 * (cb < .001) * (np.sin(q[:, 1] * 420) > .2)), .55 * (cb > .001))
    M = HO + RH @ (AO * hk); add('anchor', badge, M - .078 * hk, M + .078 * hk, 760, wh, badgep, h=.0030, res=1.35)
    from outfit import feather
    hq = lambda x, y, z: HO + RH @ (A([x, y, z]) * hk); w1 = Wt(Hat=lambda P: sst(.16, .0, np.linalg.norm(P - hq(.10, .05, .02), axis=1)) + 1e-3, Feather=lambda P: sst(.0, .16, np.linalg.norm(P - hq(.10, .05, .02), axis=1)))
    feather(K, 'plume', [hq(.096, .030, .060), hq(.128, .088, .030), hq(.126, .134, -.040), hq(.082, .150, -.120), hq(.010, .120, -.190), hq(-.060, .060, -.235)], .046, 'lace', w1, 1100, h=.0052)

def arms(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; gold = metal('gilt', k0=.04)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s
        # a stiff wing at the shoulder, looped with braid
        def wing(P, U=U, Sh=Sh): t, r, a = U(P); v = np.clip((P[:, 1] - Sh[1] + .075) / .13, 0, 1); q = (t + .01) * U.L; s_ = (q + .030) / .075; top = prof(s_, [(-.3, .098), (0, .108), (.5, .120), (1., .126), (1.3, .122)]) + .004 * np.cos(a * 10); d = np.abs(r - top + .010 * (1 - v)) - .0100 * (.35 + .65 * v) - .0035 * np.exp(-((s_ - .93) / .09) ** 2); return smax(smax(d, np.abs(q - .0075 - .010 * (1 - v)) - .0375 * (.15 + .85 * v ** .5), .006), -v * .05 + .002, .006) * .8
        def wingp(t, U=U): u, r, a = U(t['P']); k = value(t) + .02; c = tone(k, 'navy'); q = (u + .01) * U.L; w = np.abs(((a * 10 / pi) % 2) - 1); g = np.maximum(sst(.029, .031, q), np.maximum(sst(.0032, .0020, np.abs(q + .012 - .036 * w)), sst(.0034, .0022, np.abs(q - .0250)))); return dark(mix(c, tone(k + .14 + .08 * np.sin(a * 190), 'gilt'), g), g, .4)
        add('wing' + s, wing, *around([U.at(.015)], .175), 720, Wt(Chest=lambda P, U=U: .55 * sst(.10, -.25, U(P)[0]) + .05, **{ua: .9}), wingp, h=.0048, res=1.1)
        def sleeve(P, U=U, F=F, x=x):
            t, r, a = U(P); d = smax((r - prof(t, [(-.30, .050), (-.10, .088), (.12, .094), (.50, .086), (.85, .080), (1.1, .070)]) - .0060 * np.sin(t * 19 + 2 * np.sin(a + .5)) * sst(.45, .9, t)) * .80, np.maximum(-.28 - t, t - 1.08) * U.L, .02); t, r, a = F(P); return blend(.040, d, smax((r - prof(t, [(-.15, .068), (0, .078), (.35, .078), (.6, .076)]) - .0050 * np.sin(t * 24 + 2 * np.sin(a)) * sst(.4, .1, t)) * .82, np.maximum(-.16 - t, t - .58) * F.L, .02))
        lo, hi = around([U.at(-.28), El, F.at(.6)], .120); add('sleeve' + s, sleeve, lo, hi, 1150, Wt(**{ua: lambda P, F=F, U=U: sst(.16, -.16, F(P)[0]) * sst(-.35, .05, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.16, .16, F(P)[0]), 'Chest': lambda P, U=U: .9 * sst(.06, -.25, U(P)[0])}), lambda t: tone(value(t) + .0 + .08 * np.clip(t['cv'], 0, 1), 'navy'), h=.0058, res=.95)
        # the cuff, turned back nearly to the elbow, with three rows of braid and a button to each
        CU = [(.34, .116), (.42, .111), (.60, .099), (.80, .083), (.86, .079)]
        def cuff(P, F=F): t, r, a = F(P); R = prof(t, CU) + .0035 * np.cos(a * 2 + .4); e = np.minimum(t - .36 - .030 * np.cos(a - .5), .845 - t) * F.L; d = np.abs((r - R) * .88 + .006) - .0062 - .0034 * np.exp(-((e - .008) / .006) ** 2); d = smax(d, -e, .004); return np.minimum(d, smax((r - .070) * .9, np.maximum(.52 - t, t - .84) * F.L, .01))
        def cuffp(t, F=F, x=x):
            u, r, a = F(t['P']); R = prof(u, CU) + .0035 * np.cos(a * 2 + .4); inn = r < R - .0070; k = value(t) + .03; c = tone(k, 'navy'); br = tone(k + .13 + .08 * np.sin(a * 170), 'gilt'); e = (u - .36 - .030 * np.cos(a - .5)) * F.L; g = np.maximum.reduce([sst(.0115, .0100, e)] + [sst(.0062, .0048, np.abs(e - q)) for q in (.030, .055, .080)]); c = dark(mix(c, br, g), g, .45); return np.where(inn[:, None], tone(k - .02, 'blood'), c)
        add('cuff' + s, cuff, *around([F.at(.30), F.at(.87)], .135), 900, Wt(**{fa: 1}), cuffp, h=.0050, res=1.15)
        def lace(P, F=F):   # linen frills at the wrist
            t, r, a = F(P); R = prof(t, [(.78, .058), (.88, .066), (1.00, .080), (1.10, .094)]) + (.0060 * np.sin(a * 9) + .0025 * np.sin(a * 20 + 1)) * sst(.84, 1.0, t); e = (1.045 + .012 * np.abs(np.sin(a * 9 + .8)) - t) * F.L; return smax(smax(np.abs((r - R) * .78) - .0046, -e, .003), (.78 - t) * F.L, .003)
        def lacep(t, F=F): u, r, a = F(t['P']); k = value(t) + .10; c = tone(k, 'lace'); e = 1.045 - u; c = mix(c, c * [.50, .50, .62], .7 * sst(.2, .6, np.sin(a * 36) * np.cos(e * F.L * 420)) * sst(.16, .13, e) * sst(.015, .03, e)); return c
        add('lace' + s, lace, *around([F.at(.80), F.at(1.08)], .115), 760, Wt(**{fa: lambda P, F=F: sst(1.06, .86, F(P)[0]) + .02, ha: lambda P, F=F: .9 * sst(.86, 1.06, F(P)[0])}), lacep, h=.0044, res=1.05)
    F = Limb(J['elbow'] * [-1, 1, 1], J['wrist'] * [-1, 1, 1]); K.fist('R', -1, F, J['wrist'] * [-1, 1, 1], 'kid', 760)
    a, g, p, W = palm(J, 'L'); K.grips['L'] = (W + a * .088 * S['hand'], a, g, p)

def hand(K):
    "the bare left hand: long white fingers, and nails that are not a gentleman's"
    J, add, Wt, value = K.J, K.add, K.Wt, K.value; hs = S['hand']; a, g, p, W = palm(J, 'L'); R_ = np.stack([a, g, p], 1); FN = []
    for gy, l, sp in ((-.036, .84, -.16), (-.0125, .97, -.05), (.0125, 1.0, .05), (.036, .93, .15)):
        b = A([.088, gy, -.020]); at = lambda u, w: b + A([u * l, sp * u * l, w]); FN.append([b, at(.052, .004), at(.088, .020), at(.112, .040), at(.140, .068)])
    TH = [A([.018, .034, -.002]), A([.052, .064, .018]), A([.086, .072, .034]), A([.112, .070, .058])]
    def parts(q):
        d = blend(.018, rbox(q, (.050, .002, -.016), (.046, .042, .0175), .014), cap(q, (-.030, 0, -.006), (.026, 0, -.012), .034, .032)); nail = np.full(len(q), 9.)
        for f in FN:
            for (u, v), (r0, r1) in zip(zip(f, f[1:3]), ((.0125, .0108), (.0108, .0096))): d = smin(d, cap(q, u, v, r0, r1), .006)
            d = smin(d, cap(q, f[2], f[2] * .35 + f[3] * .65, .0096, .0082), .004); d = blend(.006, d, ell(q, f[1] + [0, 0, -.003], (.0135, .0118, .0118)), ell(q, f[0] + [.004, 0, -.006], (.0150, .0122, .0120)), ell(q, f[2], (.0115, .0104, .0104)))
            nail = np.min([nail, cap(q, f[2] * .45 + f[3] * .55 + [0, 0, -.002], f[3] + [0, 0, .004], .0076, .0060), cap(q, f[3] + [0, 0, .004], f[4], .0060, .0008)], 0)
        d = smin(d, cap(q, TH[0], TH[1], .0165, .0130), .012); d = smin(d, cap(q, TH[1], TH[2], .0125, .0100), .006); nail = np.min([nail, cap(q, TH[2] * .6 + TH[1] * .4, TH[2] + [.004, 0, .004], .0088, .0066), cap(q, TH[2] + [.004, 0, .004], TH[3], .0066, .0008)], 0)
        for f in FN: d = smax(d, -ell(q, (.045, f[0][1] * .7, -.0365), (.040, .0026, .0034)), .003)   # the sinews stand out on the back of it
        return d * 1., nail
    loc = lambda P: (P - W) @ R_ / hs
    def f(P): return np.minimum(*parts(loc(P))) * hs
    def paint(t): q = loc(t['P']); d, n = parts(q); k = value(t) + .04; c = tone(k, 'pallor'); c = mix(c, c * [.86, .66, .76], .5 * np.exp(-((q[:, 0] - .140) / .016) ** 2) + .45 * np.exp(-((q[:, 0] - .090) / .014) ** 2) * (q[:, 2] < -.01)); c = mix(c, c * [.66, .68, .90], .45 * sst(.56, .70, noise(t['P'] * [1, 1, 1], 46)) * (q[:, 0] < .09)); nn = n < d; return np.where(nn[:, None], mix(tone(k - .24, 'raven'), tone(k + .1, 'raven'), sst(.0, .8, t['cv'])), c)
    tip = sst; l_ = lambda P: loc(P); thumb = lambda q: (q[:, 1] > .050 - .22 * (q[:, 0] - .030)) & (q[:, 1] > .041) & (q[:, 0] < .135) & (q[:, 1] > .030 + .20 * q[:, 0])
    def w(P):
        q = loc(P); near = np.min([cap(q, *z, .010, .010) for z in zip(TH, TH[1:])], 0); fing = np.min([cap(q, *z, .010, .010) for f in FN for z in zip(f, f[1:])], 0); th = (near < fing) & (q[:, 0] > .016); ti = sst(.128, .152, q[:, 0]) * ~th; fi = sst(.078, .102, q[:, 0]) * ~th * (1 - ti); tt = th * sst(.016, .040, q[:, 0]); return tt, fi, ti
    add('handL', f, *around([W - a * .05, W + a * .25 * hs + p * .06], .095 * hs), 1700, Wt(Hand_L=lambda P: 1 - sum(w(P)), ThumbL=lambda P: w(P)[0], FingL=lambda P: w(P)[1], TipL=lambda P: w(P)[2]), paint, h=.0034, res=1.4, soft=.0018)

def legs(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def hose(P, T=T, Q=Q, x=x): t, r, a = T(P); d = smax((r - prof(t, [(-.22, .05), (.0, .064), (.12, .078), (.26, .095), (.50, .098), (.80, .078), (1.05, .066)]) - .0060 * np.sin(t * 15 + 2.4 * np.sin(a + .8 * x)) * sst(.15, .8, t)) * .82, np.maximum(-.25 - t, t - 1.08) * T.L, .02); t, r, a = Q(P); return blend(.035, d, smax((r - prof(t, [(-.15, .066), (0, .068), (.3, .058)])) * .85, np.maximum(-.18 - t, t - .28) * Q.L, .016))
        def hosep(t, T=T, x=x): u, r, a = T(t['P']); k = value(t) + .03; c = tone(k, 'ivory'); w = np.abs(a - 1.15 * x) * r; g = np.maximum(sst(.0050, .0036, np.abs(w - .0115)), sst(.0046, .0032, np.hypot(w, ((u * 26) % 1 - .5) / 26 * T.L) - .004)); return dark(mix(c, tone(k + .04 + .08 * np.sin(u * 700), 'gilt'), g), g, .4)
        lo, hi = around([T.at(-.24), Kn, Q.at(.28)], .135); add('hose' + s, hose, lo, hi, 820, Wt(**{'Hips': lambda P, T=T: sst(.36, .04, T(P)[0]), th_: lambda P, T=T, Q=Q: sst(.04, .36, T(P)[0]) * sst(.12, -.12, Q(P)[0]), sh_: lambda P, Q=Q: sst(-.12, .12, Q(P)[0])}), hosep, h=.0066, res=.95)
        fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.15 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_   # outward, up, forward
        KY = Kn[1]; yt = lambda a: KY + .070 + .040 * np.cos(a)   # the top of the boot, higher before the knee
        SH = [(.02, .060), (.10, .060), (.17, .061), (.28, .073), (.40, .084), (.50, .083), (KY - .08, .085), (KY - .02, .094), (KY + .05, .108), (KY + .12, .116)]
        def boot(P, Q=Q, fl=fl, x=x):
            t, r, a = Q(P); y = P[:, 1]; R = prof(y, SH) * (1 - .12 * sst(KY - .1, KY, y) * np.clip(np.sin(a) * x, 0, 1)); cr = .0070 * np.sin(y * 92 + 1.8 * np.sin(a * 2 + 1)) * (np.exp(-((y - .175) / .05) ** 2) + .5 * np.exp(-((y - .54) / .06) ** 2)); b = (r - R - cr) * .84; b = smax(b, -(b + .0125) - 2. * np.maximum(KY - .04 - y, 0), .005); b = b - .0042 * np.exp(-((y - yt(a) + .012) / .009) ** 2); b = smax(b, np.maximum(y - yt(a), .03 - y), .006)
            u, v, z = fl(P); w = prof(z, [(-.085, .036), (-.02, .046), (.08, .054), (.165, .054), (.230, .044), (.275, .026)]); hg = prof(z, [(-.09, .11), (0, .150), (.07, .112), (.15, .082), (.23, .060), (.275, .040)]); X = np.stack([(u + .004) / w, np.maximum(v - .036, -.03) / hg, (z - .090) / .186], 1); f = (np.sum(np.abs(X) ** 2.8, 1) ** (1 / 2.8) - 1) * .050 - .0030 * np.sin(z * 90 + 1) * np.exp(-((z - .120) / .028) ** 2) * (v > .05)
            d = blend(.028, b, f); sole = smax(f - .0070, np.maximum(v - .036, -v), .004); sole = smax(sole, -np.maximum(np.abs(z - .018) - .032, v - .024), .004); return smax(np.minimum(d, sole), -v, .003)
        def bootp(t, Q=Q, fl=fl, x=x):
            u, r, a = Q(t['P']); o, v, z = fl(t['P']); y = t['P'][:, 1]; k = value(t) + .02; c = tone(k, 'jet'); inn = (y > KY - .04) * (r < prof(y, SH) * (1 - .12 * sst(KY - .1, KY, y) * np.clip(np.sin(a) * x, 0, 1)) - .0055); e = yt(a) - y; c = mix(c, tone(k + .10, 'gilt'), .9 * sst(.0052, .0040, np.abs(e - .020))); se = np.abs(np.abs(a) - pi) * r; c = mix(c, c * [.5, .5, .6], .8 * sst(.0035, .0018, se) * (y > .12)); c = mix(c, tone(k - .10, 'leather') * [.7, .6, .6], sst(.0385, .0355, v)); return np.where(inn[:, None], tone(k - .02, 'blood'), c)
        wB = Wt(**{sh_: lambda P: sst(.095, .180, P[:, 1]), ft: lambda P: sst(.180, .095, P[:, 1])}); lo, hi = around([Q.at(-.05), fo - tu_ * .09, fo + tu_ * .28], .11); pad = A([.05, 0, .05]); lo, hi = lo - pad, hi + pad; lo[1] = -.02; hi[1] = KY + .13; add('boot' + s, boot, lo, hi, 1550, wB, bootp, h=.0058, res=1., stuff=dict(jet='leather'))

def bare_shoulders(K):
    "for outfits without the wings at his shoulders, which hide where coat and sleeve meet: the sleeve follows his chest farther out, so that no gap opens in front when the arm goes back"
    for p in K.parts:
        if p['name'] in ('sleeveL', 'sleeveR'):
            s = p['name'][-1]; m = A([1 if s == 'L' else -1, 1, 1]); U, F = Limb(K.J['shoulder'] * m, K.J['elbow'] * m), Limb(K.J['elbow'] * m, K.J['wrist'] * m)
            p['w'] = K.Wt(**{'UpperArm_' + s: lambda P, F=F, U=U: sst(.16, -.16, F(P)[0]) * sst(-.20, .34, U(P)[0]) + 1e-3, 'Forearm_' + s: lambda P, F=F: sst(-.16, .16, F(P)[0]), 'Chest': lambda P, U=U: sst(.34, -.20, U(P)[0])}); K.kept = K.kept and K.kept - {p['name']}

# the rapier, drawn along +Y from the middle of the grip. +X is the side of the knuckles
TIP = 1.120
def rapier(K):
    "gilded, with a swept hilt. Real blades are two fingers wide at most; this one is half as wide again, so that it shows"
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gilt', k0=.06); sw = Wt(Weapon=1)
    bow = curve([(.012, .072, 0), (.052, .060, .004), (.072, .010, .004), (.060, -.050, .002), (.018, -.088, 0)], 40); q0 = curve([(-.110, .112, 0), (-.080, .090, 0), (-.020, .078, 0), (.030, .078, 0), (.080, .068, 0), (.112, .040, 0)], 40)
    rings = [curve([(-.030, .078, .010), (-.020, .096, .052), (.012, .112, .060), (.040, .096, .046), (.050, .070, .008)], 30), curve([(-.016, .120, .010), (.0, .134, .036), (.020, .138, .034), (.028, .122, .008)], 24), curve([(-.030, .078, -.010), (-.022, .098, -.050), (.010, .116, -.056), (.040, .096, -.044), (.050, .070, -.008)], 30), curve([(.044, .040, .010), (.030, .070, .048), (.006, .100, .058)], 20), curve([(.044, .040, -.010), (.030, .070, -.048), (.006, .110, -.056)], 20)]
    def hilt(P):
        y = P[:, 1]; r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 0], P[:, 2]); d = smax(np.hypot(P[:, 0] / 1.15, P[:, 2]) - .0150 + .0016 * np.sin(y * 430 + 1.5 * a), np.maximum(-.064 - y, y - .070), .003); pm = ell(P, (0, -.094, 0), (.0265, .0300, .0265)) - .0022 * np.cos(a * 8); d = np.min([d, pm, cap(P, (0, -.120, 0), (0, -.132, 0), .0080, .0060), rbox(P, (0, .078, 0), (.024, .0120, .0150), .004)], 0)
        d = np.minimum(d, tube(P, q0, [(0, .0120), (.12, .0070), (.5, .0095), (.88, .0070), (1, .0120)])); d = np.minimum(d, tube(P, bow, [(0, .0070), (.5, .0095), (1, .0065)]))
        for c in rings: d = np.minimum(d, tube(P, c, [(0, .0052), (.5, .0068), (1, .0052)]))
        return d
    def hiltp(t): P = t['P']; y = P[:, 1]; r = np.hypot(P[:, 0], P[:, 2]); gr = (y > -.062) * (y < .066) * (r < .0195); k = value(t); return np.where(gr[:, None], mix(tone(k + .02, 'blood'), tone(k + .14, 'gilt'), sst(.3, .7, np.sin(y * 430 + 1.5 * np.arctan2(P[:, 0], P[:, 2])))), gold(t))
    add('hilt', hilt, (-.135, -.145, -.080), (.135, .155, .080), 2100, sw, hiltp, h=.0034, group=1, res=1.15, soft=.0018)
    def wide(y): return prof(y, [(.07, .0150), (.15, .0165), (.17, .0200), (.60, .0170), (1.00, .0125), (TIP, .0012)])
    def blade(P): y = P[:, 1]; w = wide(y); x, z = np.abs(P[:, 0]), np.abs(P[:, 2]); d = (x / w + z / (.0068 - .0026 * np.clip(y / TIP, 0, 1)) - 1) * .0052; d = d + .0016 * np.exp(-(x / .0034) ** 2) * sst(.74, .70, y); return smax(d, np.maximum(.066 - y, y - TIP), .002)
    def bladep(t):
        P = t['P']; y = P[:, 1]; x = P[:, 0]; w = wide(y); c = metal('blade', k0=.10)(t); ed = sst(.62, .80, np.abs(x) / w); c = mix(c, tone(value(t) + .36, 'blade'), .8 * ed); ful = np.exp(-(x / .0030) ** 2) * sst(.74, .70, y); c = mix(c, c * [.52, .55, .70], .75 * ful); g = sst(.285, .275, y); vine = np.sin(y * 150) * .0085; gl = g * np.maximum(sst(.0032, .0018, np.abs(x - vine)), sst(.0032, .0018, np.abs(x + vine))); c = mix(c, tone(value(t) + .16, 'gilt'), .9 * np.maximum(gl, sst(.0036, .0024, np.abs(y - .292)))); return glow(c, .85 * np.maximum(ful, .45 * ed * sst(.30, .5, y)))
    add('blade', blade, (-.026, .055, -.012), (.026, TIP + .01, .012), 700, sw, bladep, h=(.0026, .0075, .0019), group=1, res=1.2, soft=.0012)

if __name__ == '__main__': finish('Ruthven', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1280, 1024)))
