"""Jacinto, an inquisitor of Spain: a friar from the waist down and from the neck up, and one of Cromwell's horsemen in between, with a pistol in each fist.
python jacinto.py out.pkl [final]

From the references. The friar is a Dominican, the order that gave Spain most of its inquisitors: a tunic of undyed white wool, over it a scapular (one long strip of cloth, before and
behind), a leather belt with the rosary on the left, where a knight has his sword, and out of doors a black cloak with a black hood whose round cape ends in a point at the small of the
back. The crown of the head is shaved and a ring of hair left round it. The cross of the Spanish Inquisition is green and made of two rough logs with the branches lopped off.
From his belt hangs a girdle book, whose leather runs on past the covers into a tail with a plaited knot, so that it hangs upside down and is the right way up when he lifts it.
The soldier is after Cromwell in the film of 1970 (from memory: no picture of it was at hand), filled in from what his cavalry wore: a broad plain linen collar without lace, a blackened breast and back with nothing on it but its ridge and
its rivets, a buff leather coat (here only its sleeves show, with silver lace along them), long gauntlets, and riding boots with wide bucket tops, spur leathers and spurs.
The pistols are Spanish, with the patilla lock: its big spring and its cock are on the outside. Barrels are eight-sided at the breech, then round after three rings, with a muzzle like a cannon's;
the butt is rounded with a ring of brass let into it, and a hook on the inner side holds them on the belt. Real ones are about 32 cm long. His are half as big again, so that they show.
He is black and white with one green cross, and from above he is a bare crown in a dark ring, on a white collar, on a black cloak."""
from common import *
from kratt import tube, turnm
from face import Face, inside, ringed
S = dict(hand=1.12, head=1.06, leg=1.16, wide=.98, arm=1.0, sunk=-.008, ahead=.012, tris=.765)
RAMPS['habit'] = ['43345a', '75658a', 'a898ac', 'd2c6c4', 'ebe2d2', 'f9f2e2', 'ffffff']; RAMPS['cappa'] = ['05040c', '0e0c1a', '1a182c', '2b2940', '47475f', '7b7f98', 'c6cde0']; RAMPS['plate'] = ['05060d', '10131d', '212735', '3b4556', '63707f', 'a3b1bd', 'f0f6fa']
RAMPS['buff'] = ['301818', '683c20', 'a06e34', 'cc9c56', 'e6c280', 'f7dfac', 'fff6de']; RAMPS['boot'] = ['10080e', '27141a', '452420', '673a2a', '90563a', 'c2885c', 'f0cca0']; RAMPS['verde'] = ['04201e', '084634', '0d7448', '1c9f5a', '4fc87a', '98e8a6', 'e8ffe2']
RAMPS['olive'] = ['3c1822', '7c4036', 'b46e50', 'd89c74', 'edbe96', 'fadab8', 'fff2e0']; RAMPS['ring'] = ['0a070d', '191217', '2c2226', '463a3b', '6e605b', 'a49689', 'e0d6c6']; RAMPS['violet'] = ['0c0418', '1e0a34', '361452', '542674', '7a469a', 'ac80c4', 'e6d0f2']; RAMPS['walnut'] = ['14080e', '30161a', '552a20', '7e462c', 'a86a40', 'd49e68', 'f6d8a8']
from surface import MATERIAL; MATERIAL.update(habit='felt', cappa='felt', plate='steel', buff='leather', boot='leather', verde='felt', olive='skin', ring='hair', violet='felt', walnut='wood')
BUTT = np.radians(56)   # between the barrel and the part of the stock in his hand
GUN = 1.16              # how much bigger the pistols are than drawn below

def logs(x, y, w=.019, up=.145, down=.205, arm=.118, at=.045):
    "the cross of the Inquisition, two rough logs with the stumps of their branches: how far a place is outside it. Its middle is where they cross"
    seg = lambda ax, ay, bx, by, r0, r1: (lambda t: np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) - (r0 + (r1 - r0) * t))(np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1))
    wob = .0022 * np.sin(y * 95 + 1) + .0016 * np.sin(x * 120); d = np.maximum(np.abs(x - .003 * np.sin(y * 24)) - w * (1 - .6 * (y - .0)) + wob, np.maximum(y - up, -down - y)); e = np.maximum(np.abs(y - .004 * np.sin(x * 26 + .5)) - w * .94 + wob, np.abs(x) - arm); d = np.minimum(d, e)
    for a, b, c, f in ((.012, .085, .040, .112), (-.012, .050, -.038, .078), (.012, -.085, .038, -.060), (-.012, -.130, -.040, -.106), (.070, .012, .086, .040), (-.078, .010, -.094, .036), (-.055, -.012, -.070, -.036)): d = np.minimum(d, seg(a * w / .019, b, c * w / .019, f, w * .52, w * .40))
    return d

def own(J, HC):
    "his own bones: the skirts of the tunic, the scapular, the cloak, what hangs from the belt and from his arms, and a pistol in each hand"
    h, c = J['hips'], J['chest']; B = [('Scap', 'Hips', h + A([0, .045, .150])), ('ScapTip', 'Scap', h + A([0, -.30, .215])), ('SkirtB', 'Hips', h + A([0, .0, -.10])), ('SkirtL', 'Hips', h + A([.15, .0, -.04])), ('SkirtR', 'Hips', h + A([-.15, .0, -.04])),
        ('Cloak', 'Chest', c + A([0, .17, -.17])), ('CloakMid', 'Cloak', c + A([0, -.22, -.25])), ('CloakTip', 'CloakMid', c + A([0, -.66, -.31]))]
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); B += [('Sleeve' + s, 'Forearm.' + s, J['elbow'] * m), ('Pistol' + s, 'Hand.' + s, hold(J, s)[0])]
    return B
def hold(J, s):
    "where a fist closes, and its directions: along the arm, along what it holds (up, at the thumb), and out of the palm"
    m = A([1 if s == 'L' else -1, 1, 1]); W = J['wrist'] * m; a = nrm(W - J['elbow'] * m); u = A([0, .15, 1.]); g = nrm(u - a * (a @ u)); return W + a * .088 * S['hand'], a, g, np.cross(a, g) * m[0]

def build():
    K = kit(S, own); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P, f=.80: (np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f))
    K.wT = K.Wt(Hips=lambda P: sst(1.12 + K.up, 1.0 + K.up, P[:, 1]), Spine=lambda P: sst(1.0 + K.up, 1.12 + K.up, P[:, 1]) * sst(1.32 + K.up, 1.18 + K.up, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + K.up, 1.32 + K.up, P[:, 1]))
    armour(K); habit(K); cloak(K); head(K); arms(K); legs(K); belt(K); pistols(K); return K

def armour(K):
    J, HC, hk, add, Wt, value, metal, dy, py, sec = K.J, K.HC, K.hk, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec; iron = metal('plate', k0=.07)
    cp_ = [(y + dy, r) for y, r in ((1.066, .228), (1.082, .212), (1.104, .190), (1.14, .190), (1.21, .212), (1.30, .233), (1.38, .236), (1.45, .216), (1.52, .172), (1.57, .120), (1.60, .080))]
    def shape(P):   # the whole body of it, before the holes are cut
        th, r = sec(P); y = P[:, 1]; fr = P[:, 2] > 0; X = np.abs(P[:, 0]); R = prof(y, cp_) + fr * (.026 * np.maximum(1 - X / .135, 0) * sst(1.055 + dy, 1.12 + dy, y) * sst(1.54 + dy, 1.42 + dy, y) + .014 * np.exp(-((y - 1.185 - dy) / .065) ** 2) * np.cos(th) ** 2) - ~fr * .008 * np.exp(-(X / .035) ** 2); return (r - R) * .80
    def holes(P):   # how far inside an edge: the neck, the arms and the waist
        X = np.abs(P[:, 0]); y = P[:, 1] - dy; th, r = sec(P); neck = (1.505 - .062 * np.cos(th) - y); arm = np.hypot((X - .300) / .92, (y - 1.405) / 1.30, (P[:, 2] + .004) * 0) - .112; return np.minimum(neck, arm), y - 1.066
    def rivet(P, b): th, r = sec(P); u = th / (2 * pi) * 26 + .5; return np.hypot((u - np.round(u)) * 2 * pi / 26 * r * .9, b - .033)   # how far from the nearest of the row round his waist
    def plate(P):
        e, b = holes(P); e = np.minimum(e, b); d = shape(P) - .0065 * np.exp(-((e - .006) / .0075) ** 2); d = smax(d, -np.minimum(e, 9.), .004); return smax(d, -(shape(P) + .040), .01)
    def platep(t):
        P = t['P']; e, b = holes(P); c = iron(t); k = value(t); m = np.minimum(e, b); inn = (t['N'] * (P * [1, 0, 1])).sum(1) < 0; st = np.exp(-((m - .0185) / .0030) ** 2); c = mix(c, c * [.36, .34, .44], .8 * st); ed = sst(.0150, .0125, m); c = mix(c, metal('steel', k0=.02)(t), ed)   # bright where the edges are rolled
        X = np.abs(P[:, 0]); c = mix(c, metal('steel', k0=.10)(t), .75 * sst(.0085, .0030, X) * (P[:, 2] > 0) * sst(1.10 + dy, 1.14 + dy, P[:, 1]))   # and worn bright along the ridge
        w = rivet(P, b); rv = sst(.0088, .0074, w); c = mix(c, c * [.34, .32, .42], .8 * np.exp(-((w - .0100) / .0024) ** 2)); c = mix(c, tone(.62 + .30 * sst(.007, .0, w) + .3 * (k - .5), 'gold'), rv); db = np.hypot(P[:, 0] - .085, P[:, 1] - 1.335 - dy) * (P[:, 2] > 0) + 9 * (P[:, 2] <= 0); c = mix(c, metal('steel', k0=.05)(t), .8 * np.exp(-((db - .0150) / .0038) ** 2)); c = mix(c, c * [.42, .42, .5], sst(.0135, .006, db)); return c   # a row of brass rivets, and the dent of the bullet it was proved with
    K.shape = lambda P: smax(shape(P), P[:, 1] - 1.55 - dy, .02)
    def proof(P): return plate(P) + .0055 * np.exp(-((np.hypot(P[:, 0] - .085, P[:, 1] - 1.335 - dy) / .010) ** 2)) * (P[:, 2] > 0)
    add('plate', proof, (-.27, 1.03 + dy, -.24), (.27, 1.56 + dy, .25), 2100, K.wT, platep, h=.0052, res=1.1)
    # under it, the tunic again, where the arms and the neck come out
    def trunk(P): X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = shape(P) + .018; d = smax(d, P[:, 1] - 1.53 - dy, .03); return smax(blend(.05, d, cap(X, py(.10, 1.455, -.01), J['shoulder'] + [-.01, 0, 0], .070, .088)), 1.10 + dy - P[:, 1], .01)
    K.trunk = trunk; add('trunk', trunk, (-.36, 1.08 + dy, -.22), (.36, 1.58 + dy, .22), 420, K.wT, K.cloth('habit', k0=-.10), h=.0075, res=.7)

def habit(K):
    J, add, Wt, value, dy, py, sec = K.J, K.add, K.Wt, K.value, K.up, K.py, K.sec; hem = .360
    sk_ = [(hem - .03, .384), (.50, .370), (.70, .342), (.86 + dy, .286), (.96 + dy, .232), (1.02 + dy, .198), (1.07 + dy, .182)]; TOP = 1.065 + dy
    def sk(P): th, r = sec(P, .84); y = P[:, 1]; v = np.clip((1.03 + dy - y) / (1.03 + dy - hem), 0, 1.1); op = prof(y, [(hem - .03, 1.12), (.60, .98), (.90, .74), (1.00 + dy, .50), (TOP, .42)]); return th, r, y, v, np.abs(th) - op
    def fold(th, v, e): return (.036 * v ** .8 * np.sin(np.abs(th) * 8 + .9 + .5 * v) + .012 * v * np.sin(th * 17 + 1)) * sst(.0, .30, e) + .004 * np.sin(th * 26) * np.exp(-((v - .03) / .10) ** 2)
    def skirt(P):   # split before both knees for riding, and the front corners fall open
        th, r, y, v, e = sk(P); R = prof(y, sk_) + fold(th, v, e) + .020 * np.exp(-(e / .13) ** 2) * v; low = hem + .012 * np.sin(th * 5) + .10 * sst(.35, 0, e); d = np.abs((r - R) * .66) - .0095 - .004 * np.exp(-((y - low - .014) / .009) ** 2) - .004 * np.exp(-((e - .05) / .035) ** 2); d = smax(d, -e * r * .8, .008); return smax(d, np.maximum(y - TOP, (low - y) * .9), .008)
    def skirtp(t):
        P = t['P']; th, r, y, v, e = sk(P); inn = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2]) < -.02 * r; k = value(t) - .07 - .03 * v; c = tone(k, 'habit'); low = hem + .012 * np.sin(th * 5) + .10 * sst(.35, 0, e); m = np.minimum(y - low, e * r); c = mix(c, c * [.66, .56, .60], .6 * np.exp(-((m - .030) / .0030) ** 2)); dirt = sst(.24, 0, y - low + .10 * (noise(P, 22) - .3)); c = mix(c, c * [.66, .56, .50], .55 * dirt)   # the road is on his hem
        return np.where(inn[:, None], tone(k - .24, 'habit') * [.92, .88, .94], c)
    def wing(x): return lambda P: 1.5 * sst(.02, .44, sk(P)[3]) * sst(-.03, .05, P[:, 0] * x) * sst(-.14, .10, P[:, 2])
    def side(x): return lambda P: sst(.05, .5, sk(P)[3]) * sst(-.03, .08, P[:, 0] * x) * sst(.14, -.02, P[:, 2])
    K.skirtW = Wt(Hips=lambda P: 1 - .94 * sst(.03, .40, sk(P)[3]), Thigh_L=wing(1), Thigh_R=wing(-1), SkirtL=side(1), SkirtR=side(-1), SkirtB=lambda P: 1.4 * sst(.05, .5, sk(P)[3]) * sst(.04, -.16, P[:, 2]) * sst(.22, .04, np.abs(P[:, 0])))
    add('skirt', skirt, (-.45, hem - .04, -.40), (.45, TOP + .02, .36), 2700, K.skirtW, skirtp, h=.0066, res=1.)
    # ------------------------------------------------------------ the scapular: it comes out from under the breastplate and hangs between his knees, with the green cross on it
    B0, B1 = .400, 1.085 + dy; mid = .775
    def sc(P):
        x, y = P[:, 0], P[:, 1]; v = np.clip((1.03 + dy - y) / (1.03 + dy - B0), 0, 1.05); w = .112 + .028 * v; z = prof(y, [(B0 - .02, .276), (.70, .264), (.94 + dy, .232), (1.000 + dy, .206), (1.030 + dy, .190), (1.060 + dy, .196), (B1, .180)]) - (.9 - .60 * v) * x ** 2 + .017 * sst(.02, .9, v) * np.sin(x * 30 + .8 + .8 * v) + .007 * np.sin(x * 70 + y * 4) * sst(0, .2, v) * (1 - .5 * v) + .004 * np.sin(x * 120) * np.exp(-((v - .02) / .10) ** 2); return x, y, v, w, z
    def scap(P): x, y, v, w, z = sc(P); cr = logs(x, y - mid); e = np.minimum(w - np.abs(x), y - B0 - .006 * np.sin(x * 30)); d = np.abs((P[:, 2] - z) * .88 - .0022 * sst(.0015, -.0030, cr)) - .0070 - .0022 * np.exp(-((e - .007) / .006) ** 2); return smax(d, np.maximum(-e, y - B1), .004)
    def scapp(t):
        P = t['P']; x, y, v, w, z = sc(P); k = value(t) + .05; e = np.minimum(w - np.abs(x), y - B0 - .006 * np.sin(x * 30)); c = tone(k, 'habit'); cr = logs(x, y - mid); bk = P[:, 2] < z - .002; ln = sst(.0250, .0235, e) * sst(.0135, .0150, e); c = dark(mix(c, tone(k - .22, 'verde'), ln * ~bk), ln * ~bk, .25); c = mix(c, c * [.50, .46, .56], .65 * np.exp(-(np.maximum(cr, 0) / .006) ** 2) * (cr > 0) * ~bk)
        on = sst(.0012, -.0012, cr) * ~bk; bark = np.where(np.abs(x) < .021, x, y); gr = .5 + .5 * np.sin(bark * 620 + 3 * noise(P * [1, .2, 1], 60)); g = tone(k - .27 + .16 * gr * sst(0, -.012, cr) - .12 * np.exp(-((cr + .003) / .003) ** 2), 'verde'); c = mix(c, g, on); c = glow(c, .95 * sst(-.001, -.006, cr) * ~bk); return mix(c, c * [.66, .56, .50], .5 * sst(.16, 0, y - B0 + .08 * (noise(P, 22) - .3)))
    add('scapular', scap, (-.17, B0 - .03, .13), (.17, B1 + .01, .32), 900, Wt(Hips=lambda P: sst(.16, .0, sc(P)[2]) + 1e-3, Scap=lambda P: sst(.0, .16, sc(P)[2]) * sst(.85, .40, sc(P)[2]), ScapTip=lambda P: sst(.40, .85, sc(P)[2])), scapp, h=.0050, res=1.35, stuff=dict(verde='felt'))

def cloak(K):
    J, HC, H, hk, add, Wt, value, dy, py, sec = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py, K.sec; CT, CB = 1.515 + dy, .150
    rc = [(CB - .03, .488), (.40, .466), (.75, .416), (.95 + dy, .348), (1.15 + dy, .296), (1.30 + dy, .276), (1.42 + dy, .252), (CT, .206)]
    def cl(P): th, r = sec(P, .86); y = P[:, 1]; v = np.clip((CT - y) / (CT - CB), 0, 1.05); return th, r, y, v, np.abs(th) - prof(y, [(CB - .03, 1.60), (.8, 1.72), (1.20 + dy, 1.86), (CT, 1.70)])
    def fold(th, v, e): return .034 * sst(.06, .8, v) * np.sin(np.abs(th) * 10 + 2.2 + .8 * v) + .013 * sst(.1, .9, v) * np.sin(th * 21 + 1) + .018 * np.exp(-(e / .10) ** 2) * v
    def cape(P):
        th, r, y, v, e = cl(P); R = prof(y, rc) + fold(th, v, e); low = CB + .018 * np.sin(np.abs(th) * 10 + 2.6) + .05 * sst(.30, 0, e); d = np.abs((r - R) * .66) - .0105 - .004 * np.exp(-((y - low - .014) / .010) ** 2) - .0035 * np.exp(-((e - .035) / .025) ** 2); d = smax(d, -e * r * .8, .008); return smax(d, np.maximum(y - CT, (low - y) * .9), .010)
    def capep(t):
        P = t['P']; th, r, y, v, e = cl(P); inn = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2]) > 0; inn = (r - prof(y, rc) - fold(th, v, e)) < 0; k = value(t) - .08 + .16 * v; c = tone(k + .22 * np.clip(t['cv'], 0, 1) + .05 * np.sin(np.abs(th) * 10 + 2.2 + .8 * v), 'cappa'); xx, yy = (np.abs(th) - pi) * np.sign(th) * r, y - .865; cx = logs(xx / 1.75, yy / 1.75) * 1.75; cs_ = sst(.0015, -.0015, cx); gr = .5 + .5 * np.sin(np.where(np.abs(xx) < .036, xx, yy) * 360 + 3 * noise(P * [1, .2, 1], 40)); c = mix(c, c * .45, .8 * np.exp(-(np.maximum(cx, 0) / .008) ** 2) * (cx > 0)); c = glow(mix(c, tone(k - .15 + .14 * gr * sst(0, -.02, cx), 'verde'), cs_), .9 * sst(-.002, -.010, cx) * ((r - prof(y, rc) - fold(th, v, e)) > 0)); low = CB + .018 * np.sin(np.abs(th) * 10 + 2.6) + .05 * sst(.30, 0, e); m = np.minimum(y - low, e * r); c = mix(c, tone(k + .26, 'cappa'), .45 * np.exp(-((m - .026) / .0024) ** 2)); dirt = sst(.26, 0, y - low + .12 * (noise(P, 20) - .3)); c = mix(c, tone(k + .16, 'rust') * [.70, .66, .70], .32 * dirt)
        return np.where(inn[:, None], tone(k + .02, 'violet'), c)
    add('cloak', cape, (-.54, CB - .05, -.50), (.54, CT + .02, .10), 2600, Wt(Chest=lambda P: sst(.16, .0, cl(P)[3]) + 1e-3, Cloak=lambda P: sst(0, .16, cl(P)[3]) * sst(.52, .22, cl(P)[3]), CloakMid=lambda P: sst(.22, .52, cl(P)[3]) * sst(.92, .55, cl(P)[3]), CloakTip=lambda P: sst(.55, .92, cl(P)[3])), capep, h=.0070, res=.95)
    # ------------------------------------------------------------ the cape of the hood: over both shoulders, open before the breastplate, with a point behind
    MC = py(0, 1.585, -.01)
    def under(P):   # what it lies on
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = K.shape(P) - .004; a, b = J['shoulder'] + [.0, -.006, 0], J['elbow']; d = blend(.07, d, cap(X, py(.09, 1.465, -.01), a, .084, .098), cap(P, py(0, 1.47, -.014), HC + [0, -.06, -.01], .100, .066)); d = blend(.04, d, cap(X, a, b, .098, .100)); th, r, y, v, e = cl(P); return blend(.03, d, np.where(P[:, 2] < 0, np.maximum((r - prof(y, rc) - fold(th, v, e) - .008) * .66, np.maximum(P[:, 2] + .05, y - CT + .02)), 9.))
    def reach(P):
        q = P - MC; a = np.arctan2(q[:, 0] / .36, q[:, 2] / .30); e = np.sqrt((q[:, 0] / .425) ** 2 + (np.minimum(q[:, 1], 0) / .262) ** 2 + (q[:, 2] / .330) ** 2); return e / (1 + .34 * np.exp(-((np.abs(a) - pi) / .42) ** 2)), a
    def gap(P): y = P[:, 1] - dy; return (np.abs(P[:, 0]) - prof(y, [(1.30, .205), (1.38, .165), (1.46, .105), (1.53, .060), (1.58, .040)])) * .9 + 9 * (P[:, 2] < 0)   # how far from its front edges
    def mantle(P):
        e, a = reach(P); g = gap(P); f = .010 * sst(.55, 1., e) * np.sin(np.abs(a) * 9 + 1.3) + .004 * np.sin(a * 23 + 1) * sst(.5, 1., e); m = np.minimum((1 - e) * .25, g); d = np.abs(under(P) - .0135 - f - .0045 * np.exp(-((m - .012) / .010) ** 2)) - .0075; d = smax(d, (e - 1) * .25, .005); d = smax(d, -g, .005); return smax(d, np.where(np.hypot(P[:, 0], P[:, 2]) < .17, P[:, 1] - 1.60 - dy, -1.), .01)
    def mantlep(t):
        P = t['P']; e, a = reach(P); g = gap(P); k = value(t) - .17; c = tone(k + .12 * np.clip(t['cv'], 0, 1), 'cappa'); m = np.minimum((1 - e) * .25, g); c = mix(c, tone(k + .28, 'cappa'), .6 * np.exp(-((m - .0200) / .0022) ** 2)); inn = under(P + t['N'] * .004) < under(P); return np.where(inn[:, None], tone(k - .02, 'violet'), c)
    sh = lambda x: lambda P: .85 * sst(.55, 1.0, reach(P)[0]) * sst(.17, .31, P[:, 0] * x)
    add('mantle', mantle, (-.52, 1.10 + dy, -.42), (.52, 1.65 + dy, .36), 2100, Wt(Chest=lambda P: 1 - .5 * sst(1.34 + dy, 1.22 + dy, P[:, 1]) * (P[:, 2] < -.1) * (np.abs(P[:, 0]) < .24), Cloak=lambda P: .5 * sst(1.34 + dy, 1.22 + dy, P[:, 1]) * (P[:, 2] < -.1) * (np.abs(P[:, 0]) < .24), UpperArm_L=sh(1), UpperArm_R=sh(-1)), mantlep, h=.0060, res=1.1, soft=.004)
    # ------------------------------------------------------------ the hood, thrown back: a thick roll round the neck that widens into an empty bag behind
    roll = curve([py(.118, 1.520, .048), py(.140, 1.566, .005), py(.146, 1.604, -.060), py(.104, 1.632, -.128), py(0, 1.640, -.160), py(-.104, 1.632, -.128), py(-.146, 1.604, -.060), py(-.140, 1.566, .005), py(-.118, 1.520, .048)], 46); HO = py(0, 1.650, -.120); HR = turnm(0, -.40, 0)
    def hood(P):
        T, O, D = along(P, roll); s = np.sin(pi * np.clip(T, 0, 1)); ang = np.arctan2(O[:, 1], np.linalg.norm(O[:, [0, 2]], axis=1) * np.sign((O * (P - MC)).sum(1))); d = np.sqrt((O * O).sum(1)) - (.010 + .030 * s ** 1.1) - .005 * np.sin(ang * 3 + T * 13) * s
        q = P - py(0, 1.74, -.20); hang = np.hypot(q[:, 0] * .92, q[:, 1]); bag = blend(.06, ell(P, py(0, 1.545, -.205), (.168, .092, .080), turnm(0, -.30, 0)), cap(P, py(0, 1.50, -.222), py(.004, 1.370, -.262), .088, .030)) + .0095 * np.sin(hang * 66 + .6 * np.sin(q[:, 0] * 9)) * sst(.10, .20, hang) * sst(.50, .34, hang)   # its folds hang from both shoulders like a chain
        return smax(blend(.04, d, bag), -ell(P, HO, (.096, .078, .080), HR), .022)
    def hoodp(t): P = t['P']; k = value(t) - .13; c = tone(k + .14 * np.clip(t['cv'], 0, 1), 'cappa'); inn = ell(P, HO, (.102, .084, .086), HR) < 0; return np.where(inn[:, None], tone(k + .06, 'violet'), c)
    add('hood', hood, (-.22, 1.25 + dy, -.36), (.22, 1.72 + dy, .10), 1400, Wt(Chest=1), hoodp, h=.0056, res=1.05)
    # ------------------------------------------------------------ the collar: plain linen, cut square, two broad ends over the breastplate
    def lies(P): return blend(.025, under(P) - .0215, cap(P, py(0, 1.52, -.008), HC + [0, -.05, -.012], .104, .062))
    def cut(P):
        x, z = P[:, 0], P[:, 2]; X = np.abs(x); a = smax(X - .176, z - .5, .02); front = smax(a, 1.392 + dy - P[:, 1] + .10 * X, .012); back = smax(a, -.060 - z, .02); sl = .0035 + .080 * np.maximum(1.545 + dy - P[:, 1], 0) - X; return smax(smax(front, back, .01), sl * (z > 0) - 9 * (z <= 0), .006)
    z_ = lambda P: np.clip(P[:, 2], -.06, .09)
    def collar(P): m = cut(P); w = .0025 * np.sin(P[:, 0] * 46 + 2) * sst(.0, -.06, m); d = np.abs(lies(P) - .0085 - w - .0035 * np.exp(-((m + .008) / .007) ** 2)) - .0052; d = smax(d, m * .9, .004); return smax(d, P[:, 1] - 1.628 - dy + .35 * z_(P) + 1.1 * np.maximum(-.005 - z_(P), 0), .006)
    def collarp(t): P = t['P']; m = cut(P); k = value(t) + .08; c = tone(k, 'white'); c = mix(c, c * [.62, .56, .70], .60 * np.exp(-((m + .0165) / .0018) ** 2)); return mix(c, c * [.74, .68, .80], .5 * sst(1.590 + dy, 1.625 + dy, P[:, 1]))
    add('collar', collar, (-.21, 1.36 + dy, -.08), (.21, 1.65 + dy, .27), 1000, Wt(Chest=lambda P: sst(1.63 + dy, 1.55 + dy, P[:, 1]) + .1, Neck=lambda P: sst(1.55 + dy, 1.63 + dy, P[:, 1])), collarp, h=.0046, res=1.2, stuff=dict(white='linen'))

def head(K):
    J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    # his face: gaunt and square, a high hooked nose, a mouth that turns down. All of it in centimetres, as in face.py
    MOVE = {10: (0, 8.7, 4.3), 152: (0, -9.5, 5.3), 377: (1.9, -9.3, 4.9), 400: (3.3, -8.6, 3.7), 1: (0, -1.95, 8.0), 2: (0, -2.75, 6.1), 358: (1.55, -1.65, 4.9), 327: (1.20, -2.35, 5.5), 168: (0, 3.3, 5.7), 6: (0, 1.3, 7.75), 0: (0, -4.35, 6.0), 17: (0, -6.00, 5.9), 291: (2.60, -5.25, 4.3), 13: (0, -4.90, 5.7), 14: (0, -5.10, 5.7),
            397: (5.7, -6.1, -.1), 288: (6.5, -3.9, -1.8), 365: (4.9, -7.6, 1.5), 454: (7.2, .7, -2.4), 356: (7.2, 2.5, -2.0), 345: (6.7, .35, 2.2), 362: (1.80, 2.20, 3.6), 263: (5.15, 2.40, 2.5), 386: (3.45, 2.95, 4.1), 374: (3.5, 1.80, 3.7), 285: (1.20, 3.20, 6.0), 334: (4.2, 4.35, 5.2), 300: (6.3, 4.1, 2.9), 425: (3.9, -3.3, 2.7)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.9, -3.8), (7.6, 9.5, 9.0)), ell(X, (0, -3.6, -.6), (5.6, 4.8, 4.6)))
    FC = Face(H(0, .004, .052), .0116 * hk, MOVE, crown); cm, sm = FC.cm, .0116 * hk
    LID = ringed(A([(1.76, 2.06), (2.25, 2.48), (3.00, 2.74), (3.80, 2.76), (4.55, 2.56), (5.05, 2.30), (4.55, 1.98), (3.85, 1.76), (3.05, 1.72), (2.25, 1.86)]), 90); BALL, RB = A([3.42, 2.30, 2.10]), 1.86
    part = lambda x: prof(x, [(0, -5.00), (.8, -4.96), (1.7, -5.14), (2.65, -5.46)]); bow = lambda x: prof(x, [(0, -4.56), (.5, -4.48), (1.3, -4.70), (2.1, -5.12), (2.65, -5.46)]); low = lambda x: prof(x, [(0, -5.84), (.8, -5.82), (1.7, -5.66), (2.65, -5.46)])
    FOLD = curve([(1.90, -1.7, 0), (2.80, -3.1, 0), (3.35, -4.8, 0), (3.30, -6.3, 0)], 24)
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1))
    EAR = turnm(-.42, 0, 0) @ turnm(0, -.16, 0)
    def skull(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 7.5) & (X[:, 1] > -9.5); e = X[near]; f = d[near]
        f = blend(.5, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .22))); f = blend(.9, f, cap(e, (1.1, 3.35, 5.55), (4.7, 4.15, 4.15), .70, .48)); ins = inside(e[:, :2], LID); f = f + .09 * np.exp(-((ins + .50) / .12) ** 2) * (e[:, 1] > 2.4) * (e[:, 2] > 1.5) + .08 * np.exp(-((ins + .75) / .18) ** 2) * (e[:, 1] < 2.0) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f)
        f = blend(.35, f, cap(e, (0, -4.74, 5.55), (1.9, -5.02, 4.80), .36, .18), cap(e, (0, -5.46, 5.50), (1.8, -5.52, 4.78), .46, .20)); f = f + .15 * np.exp(-((e[:, 1] - part(e[:, 0])) / .13) ** 2) * sst(2.75, 2.1, e[:, 0]) * (e[:, 2] > 2.5); T, g = two(e, FOLD); f = f + .24 * np.exp(-(g / .30) ** 2) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)) - .10 * np.exp(-((g - .75) / .45) ** 2) * (e[:, 0] > 2.6)
        for yy in (5.35, 6.25, 7.05): f = f + .07 * np.exp(-((e[:, 1] - yy + .03 * e[:, 0] ** 2) / .14) ** 2) * sst(4.2, 3., e[:, 0])
        f = f + .15 * np.exp(-((e[:, 0] - .50 - .07 * (e[:, 1] - 4)) / .16) ** 2) * sst(2.8, 3.3, e[:, 1]) * sst(5.3, 4.5, e[:, 1]); f = blend(.35, f, ell(e, (1.10, -1.85, 5.5), (.60, .54, .72))); f = smax(f, -ell(e, (.64, -2.44, 5.85), (.36, .24, .62)), .12); d[near] = f
        E0 = (X - A([7.15, .5, -3.3])) @ EAR; rim = np.hypot(E0[:, 1] / (3.0 + .08 * E0[:, 1] * (E0[:, 1] > 0)), E0[:, 2] / (1.7 + .17 * E0[:, 1])); ear = smax((rim - 1) * 1.6, np.abs(E0[:, 0] - .42 - .30 * rim ** 2) - .28, .22); ear = blend(.18, ear, cap(E0, (.80, 2.2, -1.0), (.85, 2.4, .4), .22, .18), cap(E0, (.62, 1.1, .1), (.60, -.9, -.55), .24, .20))
        return blend(.45, d, blend(.25, smax(ear, -ell(E0, (.95, -.35, .55), (.42, .85, .55)), .2), ell(E0, (.35, -.4, 1.15), (.40, .55, .32)))) * sm
    def facep(t):
        q = cm(t['P']); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.3, 2., z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); k = .46 + .86 * (k - .46) + .045 - .13 * sst(6.5, 11., y); c = tone(k, 'olive'); P = t['P']
        m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2); up_ = sst(7.5, 10.5, y)
        c = m(c, [.90, .90, .96], .55 * up_ * sst(.36, .62, noise(P, 420) * .6 + noise(P + 3, 230) * .4)); c = m(c, [1.10, 1.12, 1.14], .6 * up_ * np.exp(-(((sx - 1.5) / 2.6) ** 2 + ((z + .5) / 2.6) ** 2)))   # the shaved crown: a shadow of stubble, and a shine
        c = m(c, [1.05, .76, .70], fr * (.40 * spot(4.9, -.4, 1.9, 1.2) + .46 * spot(0, -1.7, 1.2, 1.2))); c = m(c, [1.05, 1.05, 1.02], .5 * fr * spot(0, 6.2, 3.5, 1.5)); c = m(c, [.68, .60, .68], .62 * fr * spot(4.9, -3.9, 1.6, 2.3)); c = m(c, [1.0, .78, .72], .6 * sst(7.1, 7.7, x) * sst(4.5, 3.5, np.abs(y)))
        st = sst(-1.6, -5.2, y + .9 * np.exp(-(x / 2.) ** 2) * (y > -4.7) * 1. - .35 * np.maximum(x - 4, 0)) * sst(8.2, 6.2, x) * (1 - .8 * np.exp(-(x / 2.3) ** 4 - ((y + 5.2) / .62) ** 2)) * sst(-2.5, .5, z); dots = noise(P, 520) * .6 + noise(P + 3, 300) * .4; c = m(c, [.64, .64, .74], .62 * st); c = mix(c, tone(k - .22 + .4 * (dots - .5), 'ring'), .34 * st * sst(.38, .62, dots))   # shaved this morning, and dark already
        c = m(c, [.56, .38, .46], fr * (.72 * spot(3.4, 3.0, 2.1, .72) + .52 * spot(1.5, 2.5, .75, 1.3))); c = m(c, [.66, .48, .56], .58 * fr * np.exp(-(((x - 3.4) / 1.6) ** 2 + ((y - .90 + .06 * (x - 3.4) ** 2) / .30) ** 2)))
        c = m(c, [.62, .40, .40], fr * (.55 * spot(0, -3.0, 1.1, .36) + .6 * drawn(np.hypot((x - 1.10) / .56, (y + 1.82) / .66) - 1, .18) * sst(1.2, 1.45, x) + .42 * spot(0, -6.45, 1.3, .30))); c = m(c, [.26, .13, .18], .85 * fr * np.exp(-(((x - .66) / .36) ** 2 + ((y + 2.44) / .18) ** 2)) * (z > 4.6)); T, g = two(np.stack([x, y], 1), FOLD); c = m(c, [.52, .34, .38], .72 * fr * drawn(g, .18) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)))
        for yy in (5.35, 6.25, 7.05): c = m(c, [.66, .48, .50], .5 * fr * drawn(y - yy + .03 * x ** 2, .12) * sst(4.4, 3., x))
        c = m(c, [.52, .36, .40], .75 * fr * drawn(x - .50 - .07 * (y - 4), .13) * sst(2.8, 3.3, y) * sst(5.4, 4.6, y))
        for a in (-.25, .12, .45): u, v = x - 5.35, y - 2.3; c = m(c, [.66, .48, .50], .45 * fr * drawn(v - a * u - .5 * a, .07) * sst(.1, .4, u) * sst(1.5, .9, u))
        c = m(c, [1.14, 1.16, 1.16], fr * (.6 * np.exp(-((sx - .12) / .26) ** 2) * sst(-1.9, -1.2, y) * sst(3.2, 2.2, y) + .8 * np.exp(-(((sx - .16) / .34) ** 2 + ((y + 1.55) / .28) ** 2)) + .45 * spot(5.0, .9, 1.0, .35)))
        mo = (z > 2.5) * sst(2.71, 2.45, x); up = mo * sst(-.05, .05, bow(x) - y) * sst(-.03, .03, y - part(x)); lo = mo * sst(-.07, .07, y - low(x)) * sst(-.03, .03, part(x) - y); lip = tone(k, 'olive'); c = mix(c, lip * [.74, .46, .46], .75 * up); c = mix(c, lip * [.84, .56, .54], .65 * lo); c = mix(c, A([.18, .06, .09]), .9 * mo * drawn(y - part(x), .080))
        i = inside(np.stack([x, y], 1), LID); eye = z > 1.2; top_ = sst(2.1, 2.4, y - .10 * (x - 3.4)); c = m(c, [.46, .28, .34], .8 * eye * drawn(i + .48, .10) * top_); c = mix(c, A([.12, .05, .08]), eye * top_ * sst(-.21, -.12, i)); c = m(c, [.52, .32, .36], .75 * eye * (1 - top_) * sst(-.16, -.05, i))
        yb = prof(x, [(.75, 3.05), (2.2, 3.62), (4.3, 4.42), (6.3, 3.85)]); w_ = prof(x, [(.75, .52), (1.8, .66), (4.0, .56), (6.3, .12)]); stroke = .5 + .5 * np.sin((x * 1.5 - (y - yb) * 2.0) * 7 + 3 * noise(P, 60)); w = sst(1.3, .55, np.abs(y - yb) / w_ + .34 * stroke) * sst(.55, 1.0, x) * sst(6.5, 6.0, x); return mix(c, tone(k - .34 + .20 * stroke, 'ring'), .95 * fr * w)
    wH = Wt(Head=1); lo, hi = H(-.135, -.155, -.170), H(.135, .165, .165); add('head', skull, lo, hi, 3400, wH, facep, h=.0027, res=2.7, squash=(1, 1, .55), soft=.0055)
    N0, N1 = J['neck'] + [0, -.06, -.004], H(0, -.020, -.012); add('neck', lambda P: smax(cap(P, N0, N1, .066, .060) - .006 * np.exp(-(((P[:, 0]) / .014) ** 2 + ((P[:, 1] - J['neck'][1] - .035) / .022) ** 2)) * (P[:, 2] > 0), P[:, 1] - HC[1] + .02, .01), N0 - .08, N1 + .08, 260, Wt(Neck=lambda P: sst(HC[1] - .05, HC[1] - .12, P[:, 1]) + .01, Head=lambda P: sst(HC[1] - .12, HC[1] - .05, P[:, 1])), lambda t: tone(value(t) + .02, 'olive') * [.94, .92, .94], h=.0055, res=1.2)
    for s, x in (('L', 1), ('R', -1)):
        at_ = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.38, 2.30; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), LID); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.94, .89, .84]), (len(X), 1)); c = mix(c, c * [.93, .70, .66], .6 * sst(1.1, 1.7, np.abs(X - ix))); ir = mix(np.tile(hexc('4f6a58'), (len(X), 1)), hexc('b4d0b0'), sst(.25, -.6, Y - iy) * .9) * (1 + .16 * np.sin(a * 17) * sst(.35, .6, r))[:, None]
            c = mix(c, hexc('141c1c'), sst(.82, .76, r)); c = mix(c, ir, sst(.72, .62, r)); c = glow(c, .8 * sst(.72, .62, r) * sst(.34, .44, r)); c = mix(c, A([.03, .03, .05]), sst(.38, .32, r)); c = c * (1 - .55 * sst(.50, .0, i) * sst(1.9, 2.5, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.18, .12, np.hypot(X - ix - .28 * x, Y - iy - .22)))
        add('eye' + s, lambda P, at_=at_: ell(P, at_, A([1, 1, 1.]) * RB * sm), at_ - RB * sm * 1.1, at_ + RB * sm * 1.1, 200, wH, eyep, h=.0022, res=2.4, stuff={'*': 'none'})
    # ------------------------------------------------------------ the ring of hair: cropped like a Roundhead's, a straight fringe before, clear of the ears, down to the nape behind
    def hp(q): an = np.arctan2(q[:, 0], q[:, 2] + 3.4); A_ = np.abs(an); lo = prof(A_, [(0, 8.15), (.45, 7.95), (.72, 7.1), (.92, 4.6), (1.06, 2.2), (1.22, 1.9), (1.36, 3.5), (1.62, 4.1), (1.92, 2.6), (2.15, -1.6), (2.5, -4.6), (3.15, -5.2)]); return an, A_, lo
    def locks(an): u = an * 9.6 + .7 * np.sin(an * 3 + .6); return np.abs(np.sin(u)), np.sin(an * 37 + 2 * np.sin(an * 5))
    def hair(P):
        q = cm(P); an, A_, lo = hp(q); b, f = locks(an + .030 * (q[:, 1] - 6) * np.sign(an)); cr_ = np.hypot(q[:, 0] / .98, (q[:, 2] + 3.5) / 1.16) - 5.75 - .22 * b - .12 * f; low_ = lo - .70 * b ** .6 - .20 * f; T = (.62 + .50 * b ** .7 + .14 * f + .30 * sst(9., 2., q[:, 1]) * sst(1.5, 2., A_) - .25 * sst(1.2, .0, cr_)) * (.45 + .55 * sst(-.2, 2.2, q[:, 1] - low_))
        d = FC.raw(q) - T; d = smax(d, (low_ - q[:, 1]) * .8, .45); return smax(d, -cr_ * .85 - 9 * (q[:, 1] < 4), .4) * sm * .85
    def hairp(t):
        q = cm(t['P']); an, A_, lo = hp(q); b, f = locks(an + .030 * (q[:, 1] - 6) * np.sign(an)); k = value(t) - .41 + .16 * (b - .5) + .08 * np.sin(an * 62 + 2 * np.sin(an * 11)) + .05 * np.sin(an * 131); k = k + .15 * np.exp(-((q[:, 1] - 8.8 + 1.4 * (A_ > 1) * (A_ - 1)) / 1.0) ** 2); c = tone(k, 'ring'); gr = sst(.75, 1.05, A_) * sst(2.2, 1.7, A_) * sst(.30, .62, noise(np.stack([an * 1.2, 0 * an, 0 * an], 1), 34)); return mix(c, tone(k + .30, 'ring'), .75 * gr)   # grey at the temples
    add('hair', hair, H(-.125, -.110, -.175), H(.125, .165, .115), 1700, wH, hairp, h=.0034, res=1.5, soft=.004)

def arms(K):
    J, add, Wt, value, metal, dy = K.J, K.add, K.Wt, K.value, K.metal, K.up; hs = S['hand']
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s; dn = A([0, -1., 0]); dn = nrm(dn - F.y * (F.y @ dn)); sd = np.cross(F.y, dn)
        END = .60   # how far down the forearm the wide sleeve goes
        def bell(P, F=F, dn=dn, sd=sd):
            q = P - F.a; t = q @ F.y / F.L; u, w = q @ dn, q @ sd; c = prof(t, [(-.3, 0), (0, .010), (.35, .052), (.75, .088)]); a = prof(t, [(-.3, .080), (0, .104), (.35, .142), (.75, .172)]); b = prof(t, [(-.3, .080), (0, .096), (.35, .096), (.75, .090)]); an = np.arctan2(w / b, (u - c) / a); fo = .006 * np.sin(an * 5 + t * 5 + 1) * sst(0, .4, t) + .005 * np.sin(t * 24 + 2 * an) * sst(.30, .02, t); rr = np.hypot((u - c) / a, w / b); return (rr - 1) * np.minimum(a, b) * (1 + .35 * np.cos(an) ** 2) * .86 - fo, t, u, an
        def rim(u): return END + .10 * sst(.0, .22, u)   # its lower lip hangs a little further out
        def sleeve(P, U=U, bell=bell):
            t, r, a = U(P); d = smax((r - prof(t, [(-.30, .052), (-.10, .084), (.15, .097), (.55, .096), (1.0, .100), (1.15, .088)]) - .0105 * np.sin(t * 17 + 2 * np.sin(a + .5)) * sst(.15, .6, t)) * .78, np.maximum(-.32 - t, t - 1.10) * U.L, .02)
            e, t2, u, an = bell(P); L = np.linalg.norm(Wr - El); cu = sst(rim(u) - .175, rim(u) - .160, t2); e = e - .0095 * cu - .0035 * np.exp(-((t2 - rim(u) + .016) / .012) ** 2); e = smax(e, np.maximum(-.20 - t2, t2 - rim(u)) * L, .006); d = blend(.045, d, e); return smax(d, -smax(e + .0185 + .0095 * cu, (.16 - t2) * L, .02), .004)
        def sleevep(t, bell=bell):
            e, t2, u, an = bell(t['P']); inn = (t2 > .10) * (e < -.0045); k = value(t) - .03; c = tone(k, 'habit'); h = rim(u) - t2; c = mix(c, c * [.56, .48, .56], .75 * np.exp(-((h - .170) / .010) ** 2)); c = mix(c, c * [.66, .58, .64], .6 * np.exp(-((h - .030) / .0055) ** 2)); return np.where(inn[:, None], tone(k - .24, 'habit') * [.92, .86, .94], c)
        hang = lambda P, bell=bell: 1.2 * sst(.03, .15, bell(P)[2]) * sst(.02, .30, bell(P)[1]); lo, hi = around([U.at(-.32), El, F.at(.7), F.at(.3) + dn * .17, F.at(.7) + dn * .2], .12)
        add('sleeve' + s, sleeve, lo, hi, 1500, Wt(**{ua: lambda P, F=F, U=U: sst(.16, -.16, F(P)[0]) * sst(-.35, .05, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.16, .16, F(P)[0]), 'Chest': lambda P, U=U: 2. * sst(.06, -.20, U(P)[0]), 'Sleeve' + s: hang}), sleevep, h=.0060, res=1.)
        # the buff coat's sleeve, close to the arm, with silver lace along it
        def buff(P, F=F): t, r, a = F(P); return smax((r - prof(t, [(0, .066), (.4, .063), (.75, .053), (1., .046)]) - .004 * np.sin(t * 22 + 2 * np.sin(a)) * sst(.9, .5, t)) * .85, np.maximum(.05 - t, t - .96) * F.L, .008)
        def buffp(t, F=F): u, r, a = F(t['P']); k = value(t); c = tone(k, 'buff'); w = np.abs(((a / (2 * pi) * 5) % 1 - .5) * 2 * pi / 5 * r); l = sst(.0068, .0055, w); return dark(mix(c, tone(k + .10 + .10 * np.sin(u * 260), 'steel'), l), l, .45)
        add('buff' + s, buff, *around([F.at(.02), F.at(1.)], .085), 420, Wt(**{fa: lambda P, F=F: sst(1.02, .84, F(P)[0]) + .01, ha: lambda P, F=F: .6 * sst(.84, 1.02, F(P)[0])}), buffp, h=.0052, res=.9)
        # the gauntlet's stiff cuff
        def cuff(P, F=F): t, r, a = F(P); R = prof(t, [(.58, .104), (.72, .085), (.86, .062), (1.00, .056)]) + .0035 * np.cos(a * 2); d = (r - R) * .80; e = t - .60 - .035 * np.cos(a - .4); d = d - .0035 * np.exp(-((e - .03) / .022) ** 2); d = smax(d, np.maximum(-e, t - 1.0) * F.L, .004); return smax(d, -smax(d + .010, (t - .93) * F.L, .01), .003)
        def cuffp(t, F=F): u, r, a = F(t['P']); R = prof(u, [(.58, .104), (.72, .085), (.86, .062), (1.00, .056)]) + .0035 * np.cos(a * 2); inn = (r < R - .006) * (u < .9); e = u - .60 - .035 * np.cos(a - .4); k = value(t) + .03; c = tone(k, 'boot'); c = mix(c, tone(k + .24, 'boot'), .8 * sst(.010, .006, np.abs(e - .055)) * (np.sin(a * 60) > -.2)); c = mix(c, c * [.5, .42, .44], np.exp(-((u - .875) / .012) ** 2)); return np.where(inn[:, None], tone(k - .12, 'buff'), c)
        add('cuff' + s, cuff, *around([F.at(.55), F.at(1.05)], .115), 560, Wt(**{fa: 1}), cuffp, h=.0048, res=1.05)
        G, a_, g_, p_ = K.grips[s] = hold(J, s); R_ = np.stack([a_, g_, p_], 1)
        def hand(P, Wr=Wr, R_=R_):   # three fingers round the stock, the first along the trigger, the thumb over the top
            q = (P - Wr) @ R_ / hs; d = blend(.02, rbox(q, (.055, 0, -.030), (.048, .050, .024), .02), cap(q, (-.012, 0, -.006), (.03, 0, -.02), .047, .041))
            for i, gy in enumerate((-.042, -.014, .014)):
                l = (.94, 1., 1.02)[i]; fr = .0165; pts = [(.090, gy, -.036), (.122 * l, gy, -.012), (.124 * l, gy, .022), (.096, gy, .040), (.066, gy, .034)]
                for u, v in zip(pts, pts[1:]): d = smin(d, cap(q, u, v, fr), .005)
                d = blend(.008, d, ell(q, (.092, gy, -.048), (.015, .0125, .010))); d = smax(d, -ell(q, (.060, gy + .014, -.056), (.030, .0022, .004)), .003)
            for u, v in zip([(.088, .042, -.036), (.120, .056, -.030), (.142, .068, -.012)], [(.120, .056, -.030), (.142, .068, -.012), (.146, .070, .012)]): d = smin(d, cap(q, u, v, .0155), .005)
            d = blend(.008, d, ell(q, (.092, .042, -.048), (.015, .0125, .010))); th_ = np.minimum(cap(q, (.020, .045, -.010), (.048, .068, .022), .021, .019), cap(q, (.048, .068, .022), (.090, .074, .036), .019, .015)); return smin(d, th_, .010) * hs
        def handp(t, Wr=Wr, R_=R_): q = (t['P'] - Wr) @ R_ / hs; k = value(t) + .06; c = tone(k, 'boot'); st = np.exp(-((np.abs(q[:, 1]) - .036) / .0018) ** 2) * (q[:, 2] < -.03) * (q[:, 0] < .075) * (np.sin(q[:, 0] * 900) > -.2); return mix(c, tone(k + .22, 'boot'), st * .8)
        add('hand' + s, hand, *around([Wr - a_ * .05, Wr + a_ * .17 * hs + g_ * .04], .10 * hs), 880, Wt(**{ha: 1}), handp, h=.0043, res=1.1)

def legs(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def hose(P, T=T, Q=Q, x=x): t, r, a = T(P); d = smax((r - prof(t, [(-.20, .045), (.02, .074), (.25, .100), (.60, .103), (.90, .088), (1.1, .078)]) - .010 * np.sin(t * 14 + 2.4 * np.sin(a + .8 * x)) * sst(.3, .9, t)) * .80, np.maximum(-.22 - t, t - 1.10) * T.L, .02); t, r, a = Q(P); return blend(.035, d, smax((r - prof(t, [(-.15, .074), (0, .086), (.3, .078)])) * .85, np.maximum(-.18 - t, t - .30) * Q.L, .016))
        lo, hi = around([T.at(-.2), Kn, Q.at(.3)], .135); add('hose' + s, hose, lo, hi, 620, Wt(**{'Hips': lambda P, T=T: sst(.22, -.14, T(P)[0]), th_: lambda P, T=T, Q=Q: sst(-.14, .22, T(P)[0]) * sst(.12, -.12, Q(P)[0]), sh_: lambda P, Q=Q: sst(-.12, .12, Q(P)[0])}), lambda t: tone(value(t) + .02, 'cappa') * [1.12, 1., .96], h=.0070, res=.8)
        fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.15 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_   # outward, up, forward
        KY = Kn[1]; yt = lambda a: KY + .055 + .030 * np.cos(a)   # the top of the bucket, higher before the knee
        SH = [(.02, .066), (.10, .069), (.16, .073), (.26, .088), (.36, .100), (.46, .099), (KY - .10, .102), (KY - .04, .116), (KY + .03, .131), (KY + .09, .138)]
        def boot(P, Q=Q, fl=fl, x=x):
            t, r, a = Q(P); y = P[:, 1]; R = prof(y, SH) * (1 - .24 * sst(KY - .1, KY, y) * np.clip(np.sin(a) * x, 0, 1)); cr = .0080 * np.sin(y * 92 + 1.8 * np.sin(a * 2 + 1)) * (np.exp(-((y - .145) / .06) ** 2) + .55 * np.exp(-((y - .43) / .07) ** 2)) + .005 * np.sin(a * 3 + 1) * sst(KY - .08, KY + .05, y); b = (r - R - cr) * .82; b = smax(b, -(b + .0135) - 2. * np.maximum(KY - .07 - y, 0), .005); b = b - .0045 * np.exp(-((y - yt(a) + .012) / .009) ** 2); b = smax(b, np.maximum(y - yt(a), .03 - y), .006)
            u, v, z = fl(P); w = prof(z, [(-.085, .040), (-.02, .050), (.08, .060), (.165, .060), (.225, .052), (.255, .038)]); hg = prof(z, [(-.09, .10), (0, .135), (.07, .110), (.15, .082), (.22, .064), (.255, .046)]); X = np.stack([(u + .004) / w, np.maximum(v - .028, -.03) / hg, (z - .080) / .176], 1); f = (np.sum(np.abs(X) ** 3.0, 1) ** (1 / 3.0) - 1) * .050 - .0035 * np.sin(z * 90 + 1) * np.exp(-((z - .115) / .030) ** 2) * (v > .05)
            d = blend(.028, b, f); sole = smax(f - .0085, np.maximum(v - .030, -v), .004); sole = smax(sole, -np.maximum(np.abs(z - .010) - .026, v - .018), .004); return smax(np.minimum(d, sole), -v, .003)
        def bootp(t, Q=Q, fl=fl, x=x):
            u, r, a = Q(t['P']); o, v, z = fl(t['P']); y = t['P'][:, 1]; k = value(t) - .04; c = tone(k, 'boot'); inn = (y > KY - .07) * (r < prof(y, SH) * (1 - .24 * sst(KY - .1, KY, y) * np.clip(np.sin(a) * x, 0, 1)) - .0055); c = mix(c, c * [.80, .72, .70], .5 * sst(.16, .02, y + .05 * (noise(t['P'], 20) - .5))); e = yt(a) - y; c = mix(c, tone(k + .22, 'boot'), .8 * sst(.0028, .0016, np.abs(e - .024)) * (np.sin(a * 70) > -.1)); se = np.abs(np.abs(a) - pi) * r; c = mix(c, c * [.48, .40, .44], .8 * sst(.0035, .0018, se) * (y > .1)); c = mix(c, tone(k - .24, 'boot'), sst(.0325, .0295, v)); return np.where(inn[:, None], tone(k - .06, 'buff'), c)
        wB = Wt(**{sh_: lambda P: sst(.085, .165, P[:, 1]), ft: lambda P: sst(.165, .085, P[:, 1])}); lo, hi = around([Q.at(-.05), fo - tu_ * .09, fo + tu_ * .25], .12); pad = A([.06, 0, .06]); lo, hi = lo - pad, hi + pad; lo[1] = -.02; hi[1] = KY + .10; add('boot' + s, boot, lo, hi, 1650, wB, bootp, h=.0058, res=1.)
        # the spur: a strap with a broad butterfly of leather over the instep, a steel bow round the heel, a long neck and its star
        hl = fo + A([0, .088, 0]) - tu_ * .066; st = hl - tu_ * .062 + A([0, .012, 0])
        def spur(P, fl=fl, hl=hl, st=st, tu_=tu_, su=su):
            o, v, z = fl(P); bw = np.abs(np.hypot(o / .060, (z - .012) / .084) - 1) * .060; y = v - .092 + .24 * np.maximum(z, 0) * 0 - .030 * sst(-.05, .07, z); d = smax(bw - .0075, np.abs(y) - .0085, .003); bf = smax(np.abs(np.hypot(o / .062, np.maximum(v - .03, 0) / (.118 - .30 * (z - .055))) - 1) * .050 - .0085, (np.hypot(o / .050, (z - .060) / (.026 + .32 * np.abs(o))) - 1) * .03, .004); bf = np.where(v > .05, bf, 9.); n = cap(P, hl, st, .0080, .0062)
            q = P - st; a, b = q @ tu_, q[:, 1]; an = np.arctan2(b, a); rr = np.hypot(a, b); star = smax(rr - .0120 - .0150 * (np.abs(((an / (2 * pi) * 7) % 1) - .5) * 2) ** 1.6, np.abs(q @ su) - .0038, .002); return np.min([d, bf, n, star], 0)
        lo, hi = around([st, fo + A([0, .09, 0]) + tu_ * .10], .085); add('spur' + s, spur, lo, hi, 620, Wt(**{ft: 1}), lambda t, fl=fl: (lambda o, v, z: mix(metal('steel', k0=.03)(t), tone(value(t) - .01, 'boot'), sst(-.030, -.024, z)))(*fl(t['P'])), h=.0038, res=1.)

def belt(K):
    J, add, Wt, value, metal, dy, py, sec = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec; Y = 1.030 + dy; leather = K.cloth('boot', k0=.02)
    def rb(th): return .2130 + .0370 * np.exp(-(th / .76) ** 6)   # over the scapular in front
    def strap(P): th, r = sec(P, .84); y = P[:, 1] - Y; return smax(np.abs((r - rb(th) - .30 * np.maximum(-y, 0)) * .82) - .0090 - .0022 * np.exp(-((np.abs(y) - .0250) / .004) ** 2), np.abs(y) - .0300, .004)
    def strapp(t): th, r = sec(t['P'], .84); y = t['P'][:, 1] - Y; c = leather(t); return mix(c, tone(value(t) + .24, 'boot'), .7 * sst(.0026, .0014, np.abs(np.abs(y) - .0205)) * (np.sin(th * 130) > 0))
    add('belt', strap, (-.27, Y - .045, -.24), (.27, Y + .045, .24), 460, Wt(Hips=.8, Spine=.2), strapp, h=.0052, res=1.)
    bz = (rb(0.) + .010) * .84; bk = A([0, Y, bz])
    def buckle(P): q = P - bk; fr_ = np.maximum(np.abs(q[:, 0]) - .0400, np.abs(q[:, 1]) - .0365); d = smax(np.abs(fr_ + .0060) - .0062, np.abs(q[:, 2] - .006 + 1.2 * q[:, 0] ** 2) - .0070, .003); return np.minimum(d, cap(q, (-.036, 0, .010), (.036, 0, .010), .0052, .0040))
    add('buckle', buckle, bk - [.055, .05, .03], bk + [.055, .05, .035], 280, Wt(Hips=.8, Spine=.2), metal('steel', k0=.06), h=.0036, res=1.2)
    # ------------------------------------------------------------ the rosary: on his left, a loop of big beads and a cross of two rough sticks
    def at_(th, y, out): r = rb(th) + out; return A([np.sin(th) * r, y, np.cos(th) * r * .84])
    loop = curve([at_(.52, Y - .020, .018), at_(.56, Y - .120, .070), at_(.66, Y - .235, .118), at_(.86, Y - .285, .134), at_(1.08, Y - .220, .122), at_(1.22, Y - .105, .076), at_(1.26, Y - .020, .020)], 200); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))]; n = 22
    BD = A([[np.interp(u, L, loop[:, i]) for i in range(3)] for u in (np.arange(n) + .5) / n * L[-1]]); BIG = np.arange(n) % 6 == 2; low_ = loop[np.argmin(loop[:, 1])]; CX = low_ + A([.006, -.115, .012]); cn = nrm(A([np.sin(.86), 0, np.cos(.86)])); cs = np.cross(A([0, 1., 0]), cn)
    def near(P): D = np.stack([np.linalg.norm(P - b, axis=1) - (.0158 if g else .0122) for b, g in zip(BD, BIG)], 1); i = D.argmin(1); return D[np.arange(len(P)), i], i
    def cr(P): q = P - CX; u, v, w = q @ cs, q[:, 1], q @ cn; return smax(logs(u / .42, v / .42, .024) * .42 * .9, np.abs(w) - .0085, .005), logs(u / .42, v / .42, .024)
    def beads(P): d = np.minimum(near(P)[0], tube(P, loop, [(0, .0036), (1, .0036)])); return np.min([d, cap(P, low_, CX + [0, .060, 0], .0034), ell(P, low_ + [0, -.030, .006], (.0140, .0140, .0140)), cr(P)[0]], 0)
    def beadsp(t): P = t['P']; i = near(P)[1]; k = value(t) + .08; c = mix(tone(k, 'walnut'), metal('steel', k0=.06)(t), (BIG[i] * (near(P)[0] < .004)) * 1.); q = cr(P)[0] < .003; g = tone(k - .26, 'verde'); return glow(np.where(q[:, None], g, c), .8 * q)
    def lying(at=CX, r0=0., r1=1e-6): return lambda P: K.skirtW(at + (P - at) * sst(r0, r1, np.linalg.norm(P - at, axis=1))[:, None])   # what lies on his skirt goes where the cloth goes, or it would sink in. Within r0 of `at` it stays stiff
    lo, hi = around(np.vstack([loop, CX[None] - [0, .085, 0], CX[None] + cs * .05, CX[None] - cs * .05]), .024); add('beads', beads, lo, hi, 1700, lying(CX, .075, .16), beadsp, h=.0036, res=1.2)
    # ------------------------------------------------------------ the girdle book, hanging by its tail on his right
    bn = nrm(A([-.80, .06, .60])); bu = nrm(A([0, 1., 0]) - bn * bn[1]); bs = np.cross(bu, bn); RB = np.stack([bs, bu, bn], 1); top = at_(-.92, Y - .005, .022); bc = top + A([-.066, -.205, .046])   # across, up, out from him
    BX, BY, BZ = .066, .084, .031
    def bl(P): return (P - bc) @ RB
    def book(P):
        q = bl(P); x, y, z = q.T; d = rbox(q, (0, 0, 0), (BX, BY, BZ), .007)
        d = smax(d, -smax(np.abs(z) - BZ + .0080, BX - .0065 - x, .002), .002); w = prof(y, [(BY - .02, .058), (BY + .02, .046), (BY + .07, .018), (BY + .105, .012)]); skin = smax((np.hypot(x / w, z / (w * .55 + .004)) - 1) * w * .55 + .0035 * np.sin(np.arctan2(x, z * 2) * 7) * sst(BY, BY + .03, y), np.maximum(BY - .015 - y, y - BY - .11), .004); d = blend(.010, d, skin)   # the leather gathered over the top
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): d = np.minimum(d, smax(smax(np.abs(z) - BZ - .0035, -(np.abs(z) - BZ + .004), .001), np.maximum(-(sx * x - BX + .024), -(sy * y - BY + .024)) + 0 * x, .002) + 9 * ((sx * x > BX + .003) | (sy * y > BY + .003)))
        d = np.minimum(d, ell(q, (0, 0, BZ), (.0150, .0150, .0075))); return np.min([d] + [rbox(q, (BX - .004, yy, 0), (.0085, .0085, BZ + .004), .003) for yy in (-.042, .042)], 0)
    def bookp(t):
        q = bl(t['P']); x, y, z = q.T; k = value(t) + .04; c = tone(k - .20, 'wine') * [.96, .86, .84]; pg = (np.abs(z) < BZ - .0075) * (x > BX - .0085) * (np.abs(y) < BY); br = metal('gold', k0=.02)(t); co = np.maximum(np.abs(x) > BX - .0245, 0) * (np.abs(y) > BY - .0245) * (np.abs(y) < BY + .004) * (np.abs(z) > BZ - .002); cl = (np.min([np.abs(y - yy) for yy in (-.042, .042)], 0) < .0092) * (x > BX - .0135); bs_ = np.hypot(x, y) < .0155; ln = np.exp(-((np.maximum(np.abs(x) - BX + .030, np.abs(y) - BY + .030)) / .0022) ** 2) * (np.abs(z) > BZ - .004) * (np.abs(y) < BY)
        c = mix(c, c * [.45, .40, .45], .8 * ln); c = np.where(pg[:, None], tone(k + .06 + .12 * np.sin(z * 2600), 'sack'), c); return np.where(((co + cl + bs_ * (z > 0)) > 0)[:, None], br, c)
    Kt = bc + RB @ A([0, BY + .122, 0]); on = at_(-.92, Y, -.004)   # the knot, and where its thong goes round the belt
    def knot(P):   # a plaited ball over the belt
        q = P - Kt; r = np.linalg.norm(q, axis=1); a, b = np.arctan2(q[:, 0], q[:, 2]), np.arcsin(np.clip(q[:, 1] / np.maximum(r, 1e-6), -1, 1)); return np.min([r - .0235 - .0035 * np.abs(np.sin(a * 3 + b * 3)) * np.abs(np.cos(a * 3 - b * 3)) ** .5, cap(P, Kt, bc + RB @ A([0, BY + .08, 0]), .012), cap(P, Kt, on, .0135, .0120)], 0)
    lo, hi = around([bc], .125); hi = np.maximum(hi, Kt + .01); add('book', book, lo, hi, 1100, lying(bc - [0, .15, 0], .25, .36), bookp, h=.0042, res=1.15); lo, hi = around([Kt, on], .045); add('knot', knot, lo, hi, 300, lying(bc - [0, .15, 0], .25, .36), lambda t: tone(value(t) - .12 + .2 * np.clip(t['cv'], -1, 1), 'wine') * [.92, .84, .86], h=.0036, res=1.2)

def gunframe(J, s):
    "a pistol in his fist: where its middle is, and its directions: along the barrel, up, and outward, where the lock is"
    G, a, g, p = hold(J, s); return G + p * .006, np.stack([a * np.sin(BUTT) + g * np.cos(BUTT), g * np.sin(BUTT) - a * np.cos(BUTT), -p], 1)
def pistols(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; HB = .062; END = .400; c3 = lambda pts: curve([(a, b, 0.) for a, b in pts], 60)
    stock = c3([(.325, .0415), (.22, .0400), (.12, .0370), (.055, .0300), (.012, .0080), (-.026, -.046), (-.058, -.094)]); sr = [(0, .0150), (.30, .0172), (.50, .0205), (.62, .0225), (.74, .0205), (.88, .0200), (1, .0265)]; PM = A([-.072, -.116, 0]); g = A([np.cos(BUTT), np.sin(BUTT), 0]); gp = A([-g[1], g[0], 0])
    guard = c3([(.092, .0230), (.088, -.006), (.060, -.022), (.028, -.016), (.012, -.006)]); cock = c3([(.050, .050), (.034, .070), (.030, .094), (.044, .112), (.062, .110)]); spring = c3([(.060, .040), (.098, .030), (.146, .040), (.150, .048), (.110, .050)])
    def parts(q):
        b, u, o = q.T; e = u - HB; r = np.hypot(e, o); an = np.arctan2(e, o); oct_ = sst(.172, .164, b); R = prof(b, [(.02, .0225), (.17, .0200), (.19, .0170), (.37, .0155), (.380, .0200), (END - .004, .0205), (END, .0190)]) + .0035 * sum(np.exp(-((b - v) / w) ** 4) for v, w in ((.172, .0022), (.181, .0042), (.190, .0022), (.372, .0025)))
        bar = smax(r - R * (1 + (poly(an, 8, .95) - 1) * oct_), np.maximum(b - END, .020 - b), .002); bar = smax(bar, -smax(r - .0105, .33 - b, .002), .002); bar = np.minimum(bar, np.minimum(ell(q, (END - .016, HB + .0215, 0), (.006, .0050, .003)), rbox(q, (.034, HB + .0235, 0), (.006, .005, .006), .002)))
        T, O, D = along(q, stock); side = np.abs(O[:, 2]); wood = np.sqrt(np.maximum((O * O).sum(1) - side ** 2, 0) + (side / prof(T, [(0, 1.05), (.5, 1.05), (.8, .86), (1, 1.)])) ** 2) - prof(T, sr); pom = blend(.010, ell(q, PM, (.034, .031, .034), np.stack([g, gp, A([0, 0, 1.])], 1)), ell(q, PM - g * .022, (.016, .037, .037), np.stack([g, gp, A([0, 0, 1.])], 1)))
        ringb = smax(np.abs(((q - PM) @ g) - .012) - .0055, np.linalg.norm(q - PM - np.outer((q - PM) @ g, g), axis=1) - .0345, .002); wood = smin(wood, pom, .008); rod = np.minimum(cap(q, (.15, .0235, 0), (.372, .0330, 0), .0058, .0070), np.min([rbox(q, (v, .036, 0), (.007, .022, .0185), .005) for v in (.235, .315)], 0))
        lock = rbox(q, (.090, .047, .0215), (.066, .0140, .0050), .004); T, O, D = along(q, cock + [0, 0, .031]); ck = smax(np.sqrt(O[:, 0] ** 2 + O[:, 1] ** 2) - prof(T, [(0, .0120), (.3, .0075), (.7, .0070), (1, .0085)]), np.abs(O[:, 2]) - .0052, .002); jaws = np.min([rbox(q, (.063, .104, .030), (.0130, .0040, .0100), .002), rbox(q, (.063, .119, .030), (.0125, .0038, .0100), .002), cap(q, (.056, .120, .030), (.056, .140, .030), .0042), ring(q, (.056, .150, .030), (0, 0, 1.), .0085, .0034)], 0)
        flint = rbox(q, (.076, .1115, .030), (.0110, .0038, .0080), .001); T, O, D = along(q, spring + [0, 0, .031]); sp = smax(np.sqrt(O[:, 0] ** 2 + O[:, 1] ** 2) - .0042, np.abs(O[:, 2]) - .0060, .0015); c, s_ = np.cos(.22), np.sin(.22); RF = A([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]]); fz = np.minimum(rbox(q, (.104, .099, .029), (.0050, .0225, .0115), .002, RF), np.minimum(rbox(q, (.096, .0735, .029), (.0160, .0055, .0110), .003), cap(q, (.118, .074, .030), (.128, .060, .030), .0048)))
        gd = np.minimum(tube(q, guard, [(0, .0050), (.5, .0056), (1, .0045)]), cap(q, (.052, .016, 0), (.044, -.008, 0), .0042, .0034)); hook = np.minimum(rbox(q, (.118, .050, -.0265), (.060, .0055, .0026), .002), cap(q, (.060, .049, -.018), (.060, .049, -.027), .0075)); tang = rbox(q, (.012, .0530, 0), (.022, .0050, .0075), .003); return bar, wood, ringb, rod, np.min([lock, ck, jaws, sp, fz], 0), flint, np.min([gd, hook, tang], 0)
    for s, x in (('L', 1), ('R', -1)):
        G, R_ = gunframe(J, s); loc = lambda P, G=G, R_=R_: (P - G) @ R_ / GUN
        def gun(P, loc=loc): return np.min(parts(loc(P)), 0) * GUN
        def gunp(t, loc=loc):
            q = loc(t['P']); D = np.stack(parts(q), 1); D[:, 2] -= .0022; i = D.argmin(1); k = value(t) + .05; b, u, o = q.T; bar = metal('plate', k0=.12)(t); br = metal('gold', k0=.03)(t); bar = mix(bar, br, np.maximum.reduce([np.exp(-((b - .181) / .010) ** 8), np.exp(-((b - END + .012) / .011) ** 8), sst(HB + .0205, HB + .0225, u) * (i == 0)]))
            wood = tone(k, 'walnut'); w = np.abs(((q - PM) @ g) - .060); wood = mix(wood, wood * [.5, .4, .42], .5 * sst(.05, .03, np.abs(w)) * (np.sin(((q - PM) @ g) * 700 + o * 500) * np.sin(((q - PM) @ g) * 700 - o * 500) > .0)); wood = mix(wood, br, np.maximum(sst(.314, .316, b), (((q - PM) @ g) < -.022) * 1.)); steel = metal('steel', k0=-.02)(t); steel = mix(steel, steel * [.5, .5, .6], .6 * sst(.0026, .0012, np.abs(np.hypot((b - .090) / 1.9, u - .047) - .0165)) * (o > .024)); out = np.zeros((len(b), 3))
            for j, c in enumerate((bar, wood, br, mix(wood, steel, (np.min([np.abs(b - v) for v in (.235, .315)], 0) < .0075) * 1.), steel, tone(k - .15, 'bone') * [.75, .72, .76], steel)): out = np.where((i == j)[:, None], c, out)
            return out
        pts = [G + R_ @ A(v) * GUN for v in ((END, HB, 0), (.05, .17, .03), (-.10, -.15, 0), (.06, -.02, -.03))]; add('pistol' + s, gun, *around(pts, .045), 2100, Wt(**{'Pistol' + s: 1}), gunp, h=.0034, group=1, res=1.25, soft=.0018)

if __name__ == '__main__': finish('Jacinto', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1280, 1024)))
