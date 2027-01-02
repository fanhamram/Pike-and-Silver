"""Griet, a gunner who walked out on her mercenary company and took its best gun along: a dented breastplate over a hitched-up kirtle, an iron cap over a headcloth, a mailed left hand, and a hand mortar of bronze.
python griet.py out.pkl [final]

From the references. "Dulle Griet" (Mad Meg) of Flemish sayings marches off to rob hell itself. Bruegel painted her in 1563 in a breastplate, an iron cap over a cloth and one mailed glove, a kitchen apron full of loot; Ghent's great bombard has her name.
Women of a company wore the kirtle of any countrywoman: a wool skirt tucked up into the belt to walk in, over a shorter one or over breeches, a linen cloth round the head and another round the neck.
Hand mortars of the time are bronze or iron, the barrel 10 to 33 cm long and as wide as a fist or more, with a narrow powder chamber behind, a wheel lock, and a short, heavy stock. They threw grenades about a hundred yards, and at sea grappling irons on a line.
Great guns of bronze have raised mouldings and two handles on top, often cast as dolphins. A breastplate was tested with a shot, and the dent was left as the maker's proof.
Gunners and musketeers wound their spare match round the hat to keep it dry. A burst of powder leaves blue-black grains under the skin for life: she has some on her right cheek."""
from common import *
from kratt import tube, turnm
from face import Face, inside, ringed
from surface import MATERIAL
S = dict(hand=1.07, head=1.11, leg=1.07, wide=.90, arm=1.0, ahead=.010, sunk=-.018, tris=.72)
RAMPS.update(woad=['0a1228', '10293c', '1b4a58', '2b7078', '549a94', '98c6b4', 'def0da'], ochre=['2c1020', '66301f', 'a45a1e', 'd08a2c', 'e8b352', 'f6d996', 'fff6dc'], buff=['2a1420', '5a3226', '90603f', 'be8d57', 'dcb67c', 'f0daac', 'fff6e2'],
             boot=['10070e', '271419', '452720', '68402e', '916246', 'bc906c', 'e8ccac'], flax=['2a1418', '5c361f', '95642e', 'c99746', 'e8c478', 'f8e4ac', 'fffae2'], iron=['0b0b17', '1d1f2c', '353948', '545a6b', '7f889a', 'b4becb', 'ecf2f7'])
MATERIAL.update(woad='wool', ochre='wool', buff='leather', boot='leather', flax='hair', iron='steel')

# ---------------------------------------------------------------- how each hand holds the gun. Its own space: +Y to the muzzle, +X up, +Z to her left
AX = .046                       # how high the middle of the barrel runs over the hand
BAR, AT = AX + .172, .335       # the left hand holds the handle on top: how high it is, and how far forward
SLANT, GRIP = .85, A([.090, .004, .0365])
def frame_of(Wr, El, x): a = nrm(Wr - El); g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); return np.stack([a, g, np.cross(a, g) * x], 1)
def _right():
    c, s_ = np.cos(-.60), np.sin(-.60); p, e = A([-s_, 0, c]), A([-c, 0, -s_]); y = A([0, 1., 0]); a = np.sin(SLANT) * y + np.cos(SLANT) * e; g = np.cos(SLANT) * y - np.sin(SLANT) * e; R = np.stack([a, g, p], 1); return R, -R @ GRIP
def _left(tilt=.80):
    "the fist closes on the handle from above and from her left, its thumb forward"
    a = nrm(A([-np.cos(tilt), .10, -np.sin(tilt)])); g = nrm(A([0, 1., 0]) - a * a[1]); R = np.stack([a, g, np.cross(a, g)], 1); return R, A([BAR, AT, 0]) - a * .092 * S['hand']
ON = dict(R=_right(), L=_left())

def lay(P, c, r, twist=520., dig=.10, strands=3):
    "a rope along a curve. r: [(share of its length, radius)]"
    T, O, D = along(P, c); ref = nrm(np.cross(D, A([.31, .2, .93]))); up = np.cross(D, ref); a = np.arctan2((O * up).sum(1), (O * ref).sum(1)); L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
    return np.sqrt((O * O).sum(1)) - prof(T, r) * (1 - dig + dig * 1.6 * np.abs(np.cos(strands / 2 * (a + T * L * twist / strands * .55))))
def grapnel(P, o, k=1., spin=.4):
    "a grappling iron with four arms, its ring at o + (0, .17, 0) and its arms below. k: how big"
    q = (P - o) / k; d = blend(.006, cap(q, (0, -.10, 0), (0, .13, 0), .0135, .0105), ell(q, (0, -.10, 0), (.022, .022, .022))); d = np.minimum(d, ring(q, (0, .155, 0), (1, 0, .3), .0235, .0068))
    for i in range(4):
        a = spin + i * pi / 2; e = A([np.cos(a), 0, np.sin(a)]); C = curve([A([0, -.095, 0]), e * .045 + [0, -.118, 0], e * .100 + [0, -.090, 0], e * .124 + [0, -.030, 0], e * .112 + [0, .022, 0]], 12); d = smin(d, tube(q, C, [(0, .0150), (.6, .0118), (.86, .0095), (1, .0022)]), .005)
        t = nrm(A([-e[0] * .8, .5, -e[2] * .8])); w = np.cross(t, A([-e[2], 0, e[0]])); z = C[-3]; v = q - z; d = np.minimum(d, smax(np.maximum(np.abs(v @ A([-e[2], 0, e[0]])) - .030 * np.clip(1 - (v @ A([0, 1., 0]) + .012) / .050, 0, 1), np.abs(v @ nrm(A([e[0], .25, e[2]]))) - .0055), np.abs(v[:, 1] - .008) - .026, .003))   # the flukes, like spades
    return d * k
def own(J, HC):
    h, c = J['hips'], J['chest']
    return [('Plume', 'Head', HC + A([0, -.075, -.130]) * S['head']), ('PlumeTip', 'Plume', HC + A([0, -.34, -.175])), ('SkirtF', 'Hips', h + A([0, .03, .09])), ('SkirtB', 'Hips', h + A([0, .03, -.09])), ('SkirtL', 'Hips', h + A([.13, .03, 0])), ('SkirtR', 'Hips', h + A([-.13, .03, 0])), ('SkirtBT', 'SkirtB', h + A([0, -.36, -.22])),
            ('Sash', 'Hips', h + A([.165, .055, .135])), ('Bombs', 'Hips', h + A([.245, .035, -.030])), ('Bag', 'Hips', h + A([-.215, .035, .095])), ('Coil', 'Hips', h + A([-.200, .050, -.145]))]

def build():
    K = kit(S, own); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P, f=.82: (np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f))
    K.wT = K.Wt(Hips=lambda P: sst(1.12 + K.up, 1.0 + K.up, P[:, 1]), Spine=lambda P: sst(1.0 + K.up, 1.12 + K.up, P[:, 1]) * sst(1.32 + K.up, 1.18 + K.up, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + K.up, 1.32 + K.up, P[:, 1]))
    plate(K); skirt(K); waist(K); arms(K); legs(K); head(K); cap_and_cloth(K); gun(K); return K
def ropep(K, k0=0.): return lambda t: tone(K.value(t) + .06 + k0 + .10 * np.clip(t['cv'], -1, 1), 'sack')
def leatherp(K, col, k0=0.): return lambda t: tone(K.value(t) + k0, col)
def wrap(a): return (a + pi) % (2 * pi) - pi
def buckle(P, c, w, h, R=None):
    q = P - c; q = q if R is None else q @ R; x, y = np.abs(q[:, 0]), np.abs(q[:, 1]); o = np.hypot(np.maximum(x - w + .010, 0), np.maximum(y - h + .010, 0)) - .010 + np.minimum(np.maximum(x - w + .010, y - h + .010), 0); return np.minimum(np.hypot(o, q[:, 2] - .004) - .0058, cap(q, (-w, 0, .006), (w, .002, .009), .0046, .0036))

BODY = [(.98, .176), (1.05, .166), (1.12, .144), (1.20, .166), (1.30, .206), (1.40, .212), (1.47, .188), (1.525, .130), (1.565, .082), (1.60, .062), (1.66, .058)]
def plate(K):
    "the kirtle's bodice, and over it breast and back of steel, held by two straps"
    J, HC, H, hk, add, Wt, value, dy, sec = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.sec; wT = K.wT; bp = [(y + dy, r) for y, r in BODY]; steel, gold = K.metal('steel', k0=-.13), K.metal('gold')
    def body(P):
        th, r = sec(P); y = P[:, 1]; d = (r - prof(y, bp) - .016 * np.exp(-((y - 1.33 - dy) / .09) ** 2) * np.cos(th) * (np.cos(th) > 0)) * .8; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(.05, d, cap(X, (.07, 1.485 + dy, -.018), J['shoulder'] + [-.004, .010, 0], .062, .074))
    K.body = body
    def onto(x, y, out=0., back=False): z = np.linspace(.36, 0, 260) * (-1 if back else 1); d = body(np.stack([0 * z + x, 0 * z + y, z], 1)); i = int(np.argmax(d < out)); return A([x, y, z[i] if d[i] < out else 0.])
    K.onto = onto
    def bod(P): return smax(body(P) + .004, np.maximum(P[:, 1] - 1.585 - dy, .97 + dy - P[:, 1]), .01)
    add('bodice', bod, (-.34, .95 + dy, -.24), (.34, 1.6 + dy, .24), 620, wT, lambda t: tone(value(t) - .05, 'woad'), h=.0062)
    # ---- breast and back. ny: where its neck is cut, hole: how far inside the arm's opening
    ny = lambda th: 1.478 + dy + .040 * sst(.5, 1.5, np.abs(th)) + .004 * np.abs(th)
    def hole(P): X = np.abs(P[:, 0]); s = J['shoulder']; return np.hypot((P[:, 1] - s[1] + .012 + .30 * (X - s[0])) * .86, P[:, 2] - s[2] - .010) - .116 + 9. * (X < .12)
    DENT = A([.118, 1.235 + dy]); PROOF = A([-.052, 1.345 + dy]); wy = 1.088 + dy
    def edge(P): th, r = sec(P); y = P[:, 1]; return np.minimum(np.minimum(ny(th) - y, hole(P)), y - 1.030 - dy - .010 * np.cos(th * 2))
    def shape(P):
        th, r = sec(P); y = P[:, 1]; f = (P[:, 2] > 0) * 1.; pc = .034 * np.exp(-((y - 1.20 - dy) / .10) ** 2) * np.exp(-(th / .62) ** 2) * f + .010 * np.exp(-(th / .10) ** 2) * sst(1.09 + dy, 1.16 + dy, y) * f   # it runs forward to a keel low down, as they wore them
        R = prof(y, [(1.02 + dy, .216), (1.055 + dy, .190), (wy, .160), (1.13 + dy, .170), (1.22 + dy, .204), (1.33 + dy, .240), (1.42 + dy, .236), (1.48 + dy, .200), (1.54 + dy, .150)]) + pc
        u = np.hypot(P[:, 0] - DENT[0], (y - DENT[1]) * .8); v = np.hypot(P[:, 0] - PROOF[0], y - PROOF[1]); R = R - f * (.030 * np.exp(-(u / .030) ** 2) - .0055 * np.exp(-((u - .050) / .013) ** 2)) - f * (.0095 * np.exp(-(v / .0105) ** 4) - .0026 * np.exp(-((v - .015) / .004) ** 2)); return (r - R) * .80
    def cuirass(P):
        e = edge(P); d = np.abs(shape(P) - .0068 * np.exp(-((e - .0095) / .0070) ** 2)) - .0068; th, r = sec(P); d = smax(d, -e * .9, .005); d = smax(d, .0022 - np.abs(np.abs(th) - 1.50) * r, .003)   # the seam between breast and back
        return np.minimum(d, np.maximum(shape(P) + .006, .004 - e * .9))   # closed inside
    def platep(t):
        P = t['P']; th, r = sec(P); y = P[:, 1]; e = edge(P); c = steel(t); k = value(t); ln = np.exp(-((e - .0205) / .0016) ** 2); c = mix(c, c * [.52, .48, .56], .8 * ln); u = np.hypot(P[:, 0] - DENT[0], (y - DENT[1]) * .8); f = P[:, 2] > 0
        for x in (-1, 1): s = np.abs(np.abs(th) - .48 - .16 * (y - 1.10 - dy) / .3); c = mix(c, c * [.66, .62, .70], .7 * f * sst(.016, .012, s * r) * sst(.0118, .0096, s * r + 0.) * 0 + .7 * f * np.exp(-((s * r - .012) / .0018) ** 2) * sst(.02, .04, e) * .5)
        scr = np.exp(-((((P[:, 0] + .6 * y) * 26) % 1 - .5) / .030) ** 2) * (noise(P, 11) > .62); c = mix(c, c * 1.35 + .05, .35 * scr); rust_ = sst(.60, .78, noise(P, 15) * .7 + noise(P, 42) * .3 + .22 * sst(.030, .0, e) + .18 * np.exp(-(u / .030) ** 2) * f); return mix(c, tone(k - .06, 'rust'), .55 * rust_)
    add('plate', cuirass, (-.33, 1.0 + dy, -.26), (.33, 1.56 + dy, .30), 2100, wT, platep, h=.0052, res=1.35, stuff=dict(rust='steel'))
    def strap(x): return curve([onto(x * .125, 1.425 + dy, .052), onto(x * .135, 1.485 + dy, .040), (x * .140, 1.575 + dy, .035), (x * .140, 1.585 + dy, -.030), onto(x * .135, 1.50 + dy, .042, True), onto(x * .125, 1.43 + dy, .046, True)], 26)
    SC = [strap(1), strap(-1)]; BK = []
    for c, x in zip(SC, (1, -1)): i = 5; d_ = nrm(c[i + 1] - c[i - 1]); n = nrm(c[i] - A([c[i][0] * .8, 1.38 + dy, -.02])); n = nrm(n - d_ * (n @ d_)); BK.append((c[i] + n * .006, np.stack([np.cross(d_, n), d_, n], 1)))
    def straps(P):
        d = np.full(len(P), 9.)
        for c in SC: T, O, D = along(P, c); n = nrm(P - A([0, 1.36 + dy, -.02])); n = nrm(n - D * (n * D).sum(1)[:, None]); s = (O * np.cross(D, n)).sum(1); q = (O * n).sum(1); d = np.minimum(d, smax(smax(np.abs(s) - .0235, np.abs(q) - .0068, .004), np.sqrt((O * O).sum(1)) - .034, .003))
        for c, R in BK: d = np.minimum(d, buckle(P, c, .030, .024, R))
        for c in SC: d = np.minimum(d, np.minimum(ell(P, c[1] + [0, 0, .008], (.010, .010, .008)), ell(P, c[-2] - [0, 0, .008], (.010, .010, .008))))
        return d
    def strapp(t): P = t['P']; k = value(t); c = tone(k - .02, 'boot'); b = np.max([(np.linalg.norm(P - c_, axis=1) < .046) * (((P - c_) @ R_)[:, 2] > .0035) for c_, R_ in BK] + [np.linalg.norm(P - c_[i] - [0, 0, z], axis=1) < .0125 for c_ in SC for i, z in ((1, .008), (-2, -.008))], 0); return mix(c, gold(t), b * 1.)
    add('straps', straps, (-.19, 1.38 + dy, -.27), (.19, 1.63 + dy, .27), 620, Wt(Chest=1), strapp, h=.0046, res=1.1)
    # ---- a linen cloth round the neck, crossed in front and tucked in
    NC = J['neck'] + A([0, .012, .010]); RN = turnm(0, .24, 0)
    def nk(P): q = (P - NC) @ RN; a = np.arctan2(q[:, 0], q[:, 2]); return q[:, 1], np.hypot(q[:, 0], q[:, 2] * .96), a
    def kerchief(P):
        y, r, a = nk(P); w = y + .020 * np.sin(a + .5); f = .0060 * np.sin(w * 140 + 2.4 * np.sin(a * 2 + .5)) + .0035 * np.sin(w * 250 + 3 * np.sin(a * 3)); R = prof(y, [(-.090, .182), (-.055, .146), (-.015, .108), (.025, .088), (.050, .080)]); d = (r - R - f) * .72; d = smax(np.abs(d + .010) - .012, np.maximum(y - .046 - .010 * np.cos(a), -.095 - y), .016); return d
    def kerp(t): y, r, a = nk(t['P']); k = value(t) - .02; c = tone(k, 'white'); return mix(c, c * [.80, .72, .72], .5 * sst(.55, .8, noise(t['P'], 14)))
    add('kerchief', kerchief, NC - [.21, .13, .20], NC + [.21, .09, .21], 900, Wt(Neck=lambda P: .6 * sst(-.06, .03, nk(P)[0]), Chest=lambda P: 1 - .6 * sst(-.06, .03, nk(P)[0])), kerp, h=.0052, res=1.1)

KA = .66
def skirt(K):
    "a wool kirtle, tucked up into the belt in front so that she can walk, its ochre lining turned out there"
    J, add, Wt, value, dy = K.J, K.add, K.Wt, K.value, K.up; wy = 1.075 + dy; hb = J['knee'][1] - .190
    rs = [(hb - .03, .372), (hb + .12, .350), (J['knee'][1] + .06, .318), (.80 + dy, .278), (.92 + dy, .250), (1.00 + dy, .216), (1.045 + dy, .184), (wy, .160)]; kp = [A([x * np.sin(KA) * .212, 1.012 + dy, np.cos(KA) * .212 * .88]) for x in (1, -1)]
    def sk(P):
        th = np.arctan2(P[:, 0], P[:, 2] / .88); r = np.hypot(P[:, 0], P[:, 2] / .88); y = P[:, 1]; v = np.clip((wy - y) / (wy - hb), 0, 1.1); b = np.exp(-(np.abs(th) / .98) ** 3.2); hem = hb + .375 * b + .050 * b * np.cos(th * 2.2) * 0 - .055 * np.exp(-((np.abs(th)) / .36) ** 2) + .014 * np.sin(th * 3 + .5) - .030 * np.exp(-(wrap(th - 3.0) / .9) ** 2); s = np.abs(th); a = np.arctan2((s - KA) * r, 1.030 + dy - y); return th, r, y, v, b, hem, a
    def fold(th, v, b, a): return (1 - b) * ((.006 + .036 * v) * np.sin(th * 8 + 1.3 * np.sin(th * 2 + 1)) + .010 * v * np.sin(th * 19 + 1)) + b * (.020 * np.cos(a * 9) * sst(0, .10, v) + .040 * sst(.05, .40, v))
    turned = lambda y, hem, b: sst(.45, .65, b) * sst(.086, .080, y - hem)   # the part that is folded over
    def skirt_(P): th, r, y, v, b, hem, a = sk(P); R = prof(y, rs) + .018 * v + fold(th, v, b, a) + .011 * turned(y, hem, b); return smax(np.abs((r - R) * .50) - .0098 - .004 * np.exp(-((y - hem - .016) / .010) ** 2), np.maximum(y - wy, (hem - y) * .8), .008)
    def part(n):
        def f(P):
            th = np.arctan2(P[:, 0], P[:, 2] / .88); v = sst(1.05 + dy, .78 + dy, P[:, 1]); c, s = np.cos(th), np.sin(th); w = dict(SkirtF=np.maximum(c, 0) ** 2, SkirtB=np.maximum(-c, 0) ** 2, SkirtL=np.maximum(s, 0) ** 2, SkirtR=np.maximum(-s, 0) ** 2); k = sst(J['knee'][1] + .25, hb + .05, P[:, 1])
            if n == 'Hips': return 1 - v
            if n == 'SkirtB': return v * w['SkirtB'] * (1 - .8 * k)
            if n == 'SkirtBT': return v * w['SkirtB'] * .8 * k
            return v * w[n]
        return f
    K.wS = Wt(**{n: part(n) for n in ('Hips', 'SkirtF', 'SkirtB', 'SkirtL', 'SkirtR', 'SkirtBT')})
    def skirtp(t):
        th, r, y, v, b, hem, a = sk(t['P']); e = y - hem; k = value(t) - .01 + .05 * v; out = (r - prof(y, rs) - .018 * v - fold(th, v, b, a)) > 0; tu = turned(y, hem, b); c = tone(k, 'woad'); g = np.maximum(sst(.046, .043, e) * sst(.022, .025, e), sst(.064, .0625, e) * sst(.054, .0555, e)) * (b < .5) * out; c = dark(mix(c, tone(k + .06, 'ochre'), g), g, .25)
        dirt = sst(.17, 0, e + .06 * noise(t['P'], 26)) * (1 - b) * .6; c = mix(c, c * [.72, .62, .58], dirt); px, py = wrap(th + 1.55) * r, y - hb - .27; m = np.maximum(np.abs(px + .12 * py), np.abs(py - .15 * px)); pa = sst(.058, .055, m) * out; c = dark(mix(c, tone(k + .02, 'ochre') * [.90, .84, .86], pa), pa, .3); s = sst(.0032, .0018, np.abs(m - .048)) * (np.sin((px + py) * 400) > -.1) * out; c = mix(c, tone(k + .30, 'white'), .8 * s)
        c = mix(c, tone(k - .02, 'ochre'), np.maximum(tu * out, ~out * 1. * (1 - .0))); return mix(c, c * [.62, .52, .56], ~out * .5)
    add('skirt', skirt_, (-.47, hb - .07, -.42), (.47, wy + .02, .43), 2900, K.wS, skirtp, h=.0066, res=.95)
    K.kp = kp

def waist(K):
    "the sash of the company she left, faded and torn, and what hangs from her belt: bombs, a bag of shot, a coil of rope with a grappling iron"
    J, add, Wt, value, dy, sec = K.J, K.add, K.Wt, K.value, K.up, K.sec; wy = 1.035 + dy; h = J['hips']; gold, iron = K.metal('gold'), K.metal('iron')
    def sh(P): th, r = sec(P, .88); y = P[:, 1] - wy + .020 * np.sin(th - .5); return th, r, y
    def sash(P): th, r, y = sh(P); R = .2030 - .16 * y + .012 * np.cos(y / .05 * 1.3); f = .0052 * np.sin(y * 170 + 2.3 * np.sin(th * 2 + 1)) + .003 * np.sin(y * 300 + 3 * np.sin(th * 3)); return smax(np.abs(r - R - f + .012) - .0200, np.abs(y) - .043 - .005 * np.sin(th * 3), .018) * .75
    cl = lambda k0: lambda t: tone(value(t) + k0 + .03 * np.sin((t['P'][:, 0] * .6 + t['P'][:, 1]) * 90), 'ochre')
    add('sash', sash, (-.28, wy - .08, -.25), (.28, wy + .08, .25), 900, Wt(Hips=.8, Spine=.2), cl(.0), h=.0054, res=1.05)
    KN = A([.150, wy + .002, .172]); EN = [(curve([KN, KN + A([.020, -.060, .034]), KN + A([.040, -.180, .040]), KN + A([.056, -.400, .046])], 16), .046), (curve([KN, KN + A([-.012, -.050, .038]), KN + A([-.022, -.140, .048]), KN + A([-.016, -.290, .056])], 14), .038)]; n_ = nrm(A([.55, 0, .84])); side = np.cross([0, 1., 0], n_)
    def ends(P, paint=False):
        d = ell(P, KN + n_ * .012, (.036, .032, .032)) + .0035 * np.sin((P[:, 0] + P[:, 1]) * 150); W_ = np.full(len(P), 9.)
        for C, w0 in EN:
            T, O, D = along(P, C); s = (P - C[0]) @ side - np.interp(T, np.linspace(0, 1, len(C)), (C - C[0]) @ side); z_ = O @ n_; w = .018 + (w0 - .018) * T ** .7; low = C[-1][1] + .030 * np.sin(s * 120 + w0 * 90) + .022 * np.sin(s * 260); rip = smin(np.abs(s - .012) - .0045 * sst(.55, .9, T), 9 + 0 * s, .01)
            f = smax(smax(np.abs(s) - w, np.abs(z_ - .007 * np.sin(s * 110 + T * 3)) - .0062, .005), low - P[:, 1], .004); f = smax(f, -np.where(T > .55, rip, 9.), .003); d = np.minimum(d, f); W_ = np.where(np.abs(z_) < .03, np.minimum(W_, P[:, 1] - low), W_)
        return W_ if paint else d
    def endp(t): e = ends(t['P'], True); c = cl(.02)(t); k = value(t); c = mix(c, tone(k - .03, 'white'), .85 * sst(.046, .043, e) * sst(.018, .021, e)); return mix(c, tone(k + .25, 'ochre'), .8 * sst(.010, .002, e))
    lo, hi = around(np.vstack([c for c, _ in EN]), .065); add('sashend', ends, lo, hi, 720, Wt(Hips=lambda P: sst(KN[1] - .08, KN[1], P[:, 1]) + .01, Sash=lambda P: sst(KN[1], KN[1] - .08, P[:, 1])), endp, h=.0050, res=1.1)
    # ---- two bombs in a leather sling at her left hip
    BO = [(h + A([.285, -.105, .030]), .069), (h + A([.287, -.125, -.110]), .065)]; top = h + A([.235, .035, -.030])
    def bombs(P):
        d = np.full(len(P), 9.)
        for c, r in BO:
            n = nrm(A([.35, 1, 0])); d = np.minimum(d, np.linalg.norm(P - c, axis=1) - r); d = np.minimum(d, cap(P, c + n * r * .9, c + n * (r + .016), .0165, .0145)); fu = curve([c + n * (r + .012), c + n * (r + .030) + [.004, 0, .004], c + n * (r + .040) + [.022, -.004, .010]], 8); d = np.minimum(d, tube(P, fu, [(0, .0068), (1, .0060)]))
            q = P - c; b = np.minimum(np.abs(q @ nrm(A([0, .1, 1.]))), np.abs(q @ nrm(A([1., .1, .1])))); d = np.minimum(d, smax(np.abs(np.linalg.norm(q, axis=1) - r - .003) - .0045, b - .0095, .003)); d = np.minimum(d, cap(P, c + [-.02, r * .8, 0], top + [0, 0, (c[2] - top[2]) * .5], .0085, .0085))
        return d
    def bombp(t):
        P = t['P']; c_ = iron(t); k = value(t); st = np.zeros(len(k)); fz = np.zeros(len(k))
        for c, r in BO: q = P - c; R = np.linalg.norm(q, axis=1); b = np.minimum(np.abs(q @ nrm(A([0, .1, 1.]))), np.abs(q @ nrm(A([1., .1, .1])))); st = np.maximum(st, (R < .1) * (b < .0125) * (R > r + .0035)); n = nrm(A([.35, 1, 0])); u = q @ n; fz = np.maximum(fz, (R < .13) * (u > r + .016)); st = np.maximum(st, (q[:, 0] < -.012) * (R > r + .004) * (R < .22) * (u > r * .2))
        return mix(mix(c_, tone(k + .0, 'boot'), st), tone(k + .15, 'sack'), fz * (1 - st))
    lo, hi = around([c for c, _ in BO] + [top], .095); add('bombs', bombs, lo, hi, 900, Wt(Bombs=1), bombp, h=.0046, res=1.15)
    # ---- a bag of shot at her right, in front
    bc = h + A([-.235, -.085, .130])
    def bag(P): q = P - bc; a = np.arctan2(q[:, 0], q[:, 2]); d = ell(P, bc, (.072, .078, .058)) + .003 * np.sin(a * 9) * sst(0, .07, q[:, 1]) - .004 * sst(.5, .9, noise(P, 34)) * (q[:, 1] < .02); n = smax(np.hypot(q[:, 0], q[:, 2] * 1.1) - .024 - .016 * np.abs(q[:, 1] - .084) / .020 + .004 * np.sin(a * 9), np.abs(q[:, 1] - .090) - .026, .004); return np.minimum(blend(.014, d, n), cap(P, bc + [0, .085, 0], h + A([-.205, .040, .110]), .0085))
    add('bag', bag, bc - .10, bc + [.10, .15, .10], 420, Wt(Bag=1), lambda t: mix(tone(value(t) + .02, 'buff'), tone(value(t) + .1, 'sack'), sst(.0085, .0060, np.abs(t['P'][:, 1] - bc[1] - .080))), h=.0048, res=1.05)
    # ---- the coil
    cc = h + A([-.262, -.090, -.170]); nx = nrm(A([-.80, .10, -.60])); ux = nrm(A([0, 1., 0]) - nx * nx[1]); vx = np.cross(nx, ux); RG = [(.118, .000), (.104, .024), (.122, .026), (.108, -.010), (.128, .010)]; CO = []
    for i, (R, z) in enumerate(RG): u = np.linspace(0, 2 * pi, 33) + i * .9; CO.append(cc + (ux * np.cos(u)[:, None] * 1.16 + vx * np.sin(u)[:, None] * .92) * (R + .003 * np.sin(u * 3 + i))[:, None] + nx * (z + .004 * np.sin(u * 2 + i * 2))[:, None])
    tie = cc + ux * .132
    def coil(P): d = np.min([lay(P, c, [(0, .0135), (1, .0135)], 600) for c in CO], 0); q = P - tie; return np.minimum(d, smax(np.abs(np.hypot(q @ ux, (q @ nx - .010) * .8) - .026) - .006, np.abs(q @ vx) - .014, .003))
    lo, hi = around(np.vstack(CO), .035); add('coil', coil, lo, hi, 1700, Wt(Coil=1), lambda t: mix(ropep(K, .0)(t), tone(value(t) - .04, 'boot'), (np.abs((t['P'] - tie) @ vx) < .0155) * (np.hypot((t['P'] - tie) @ ux, ((t['P'] - tie) @ nx - .010) * .8) > .0195) * (np.linalg.norm(t['P'] - tie, axis=1) < .05)), h=.0046, res=1.1)
    go = cc + nx * .030 + A([0, -.175, 0]); add('irons', lambda P: np.minimum(grapnel(P, go, .86), cap(P, go + [0, .145, 0], cc - ux * .10 + nx * .012, .0078)), go - [.13, .13, .13], go + [.13, .22, .13], 900, Wt(Coil=1), lambda t: mix(iron(t), tone(value(t) + .08, 'sack'), (t['P'][:, 1] > go[1] + .157) * 1.), h=.0044, res=1.1)

def arms(K):
    "sleeves of the kirtle rolled up over the shirt's. Her right forearm is bare but for a leather guard; the left has a gauntlet of steel"
    J, add, Wt, value, metal, dy = K.J, K.add, K.Wt, K.value, K.metal, K.up; steel, gold = metal('steel', k0=-.11), metal('gold')
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr)
        wA = Wt(**{ua: lambda P, U=U, F=F: sst(.12, -.12, F(P)[0]) * sst(-.30, .10, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.12, .12, F(P)[0]), 'Chest': lambda P, U=U: .9 * sst(.08, -.28, U(P)[0])})
        def slv(P, U=U, F=F, x=x):
            t, r, th = U(P); fo = np.sin(t * 15 + 2.4 * np.sin(th + .6 * x)); a = smax((r - prof(t, [(-.34, .060), (-.10, .104), (.12, .116), (.45, .108), (.80, .092), (1.05, .076), (1.2, .06)]) - .0070 * fo * sst(.20, .8, t) - .004 * np.sin(th * 6) * sst(.5, .0, t)) * .78, np.maximum(-.33 - t, t - 1.12) * U.L, .02)
            t, r, th = F(P); b = smax((r - prof(t, [(-.25, .05), (-.05, .080), (.10, .076), (.22, .070)]) * (1 + .03 * np.sin(th * 7))) * .8, np.maximum(-.20 - t, t - .19) * F.L, .010); return blend(.03, a, b)
        def slp(t, U=U, F=F): u, r, th = U(t['P']); k = value(t) - .02; c = tone(k, 'woad'); g = np.exp(-((u + .01 - .03 * np.cos(th)) / .010) ** 2) * (F(t['P'])[0] < -.3); return mix(c, c * [.72, .74, .78], .6 * g)
        lo, hi = around([U.at(-.35), El, F.at(.24)], .145); add('sleeve' + s, slv, lo, hi, 860, wA, slp, h=.0060)
        def roll(P, F=F):   # the cuff, rolled up twice, and the shirt under it
            t, r, th = F(P); y = t * F.L; d = np.hypot((y - .024 - .006 * np.sin(th * 2 + 1)) * .85, r - .080 - .003 * np.sin(th * 5)) - .0215 - .0028 * np.sin(th * 13 + 2 * np.sin(th * 3)); return blend(.006, d, smax(np.abs(r - .070 + .10 * (y - .040) - .003 * np.sin(th * 11)) - .0085, np.abs(y - .050) - .016, .005)) * .85
        def rollp(t, F=F): u, r, th = F(t['P']); y = u * F.L; k = value(t); return mix(tone(k + .0, 'woad') * [.92, .95, .96], tone(k - .03, 'white'), sst(.046, .048, y + .10 * (.078 - r)))
        lo, hi = around([F.at(-.04), F.at(.30)], .115); add('roll' + s, roll, lo, hi, 520, Wt(**{fa: lambda P, F=F: sst(-.10, .10, F(P)[0]) + .2, ua: lambda P, F=F: .5 * sst(.10, -.10, F(P)[0])}), rollp, h=.0052)
        def fore(P, F=F): t, r, th = F(P); return smax((r - prof(t, [(-.05, .050), (.15, .0580), (.35, .0560), (.72, .0420), (.95, .0365), (1.1, .0365)]) * (1 + .09 * np.cos(2 * th) * sst(.6, 1., t))) * .9, np.maximum(-.02 - t, t - 1.06) * F.L, .01)
        wF = Wt(**{fa: lambda P, F=F: sst(1.06, .92, F(P)[0]) + 1e-3, 'Hand_' + s: lambda P, F=F: sst(.92, 1.06, F(P)[0])}); lo, hi = around([F.at(0), F.at(1.04)], .075); add('forearm' + s, fore, lo, hi, 300, wF, lambda t, F=F: mix(skin(K, t), skin(K, t) * [.52, .42, .46], .55 * sst(.55, .75, noise(t['P'], 16)) * sst(.4, .9, F(t['P'])[0])), h=.0050, res=1.1)
        if s == 'R':
            def guard(P, F=F): t, r, th = F(P); y = t * F.L; R = prof(t, [(.36, .0660), (.60, .0575), (.94, .0470)]); d = smax(np.abs(r - R - .0025 * np.sin(y * 90)) - .0062 - .003 * np.exp(-((np.abs(t - .65) - .27) / .03) ** 2), np.abs(t - .65) * F.L - .29 * F.L, .004); return np.minimum(d, np.min([np.hypot(y - F.L * u, r - prof(A([u]), [(.36, .0660), (.60, .0575), (.94, .0470)])[0] - .0075) - .0068 for u in (.47, .82)], 0))
            lo, hi = around([F.at(.33), F.at(.97)], .09); add('guard', guard, lo, hi, 460, Wt(**{fa: 1}), lambda t, F=F: (lambda u, r, th, k: mix(tone(k + .0, 'boot'), tone(k + .08, 'buff'), (np.min([np.abs(u - v) * F.L for v in (.47, .82)], 0) < .0085) * 1.))(*F(t['P']), value(t)), h=.0048); gunhand(K, Wr, El)
        else: gauntlet(K, F, Wr, El, steel, gold)

def skin(K, t, k0=.0): k = K.value(t); return tone(.46 + .80 * (k - .46) + .005 + k0, 'skin') * [1., .95, .93]
def gunhand(K, Wr, El):
    "the right hand in an old glove, closed round the stock, with its first finger at the trigger"
    R_ = frame_of(Wr, El, -1); hs = S['hand']; loc = lambda P: (P - Wr) @ R_; K.grips['R'] = (Wr + R_[:, 0] * .088 * hs, R_[:, 0], R_[:, 1], R_[:, 2]); d_, e_, p_ = A([np.sin(SLANT), np.cos(SLANT), 0]), A([np.cos(SLANT), -np.sin(SLANT), 0]), A([0, 0, 1.])
    def w(y, th, r): th = np.radians(th); return GRIP + d_ * y + (e_ * np.sin(th) - p_ * np.cos(th)) * r
    FI = [curve([w(.046, 8, .053), w(.078, 22, .049), w(.096, 55, .051), w(.088, 92, .051)], 9)] + [curve([w(y, -4, .055), w(y + .004, 42, .0485), w(y + .004, 95, .0465), w(y + .002, 150, .0455), w(y, 192, .0450)], 11) for y in (.020, -.011, -.041)]; TH = curve([A([.018, .030, -.012]), w(.006, -62, .052), w(.030, -108, .047), w(.060, -140, .046)], 10); WB = A([.046, -.002, -.021])
    def hand(P):
        q = loc(P); d = blend(.018, rbox(q, WB, (.046, .044, .0205), .018), cap(q, (-.034, 0, -.006), (.026, 0, -.018), .042, .040))
        for i, C in enumerate(FI): f = tube(q, C, [(0, .0182), (.5, .0170), (1, .0152)]); d = blend(.0055, d, f); d = blend(.008, d, ell(q, C[1] + [-.002, 0, -.006], (.0155, .0135, .0115)))
        return smin(d, tube(q, TH, [(0, .0240), (.4, .0205), (1, .0162)]), .010) * .95
    def paint(t): q = loc(t['P']); k = K.value(t) + .05; c = tone(k, 'buff'); st = np.exp(-((np.abs(q[:, 1]) - .036) / .0020) ** 2) * (q[:, 2] < -.033) * (q[:, 0] < .080) * (np.sin(q[:, 0] * 820) > -.2); c = mix(c, tone(k - .25, 'buff'), st * .8); return mix(c, c * [.50, .42, .44], .6 * sst(.48, .70, noise(t['P'], 24) + .3 * sst(.08, .13, q[:, 0])))
    lo, hi = around([Wr + R_ @ v for C in FI + [TH] for v in C] + [Wr - R_[:, 0] * .05], .040); K.add('handR', hand, lo, hi, 900, K.Wt(Hand_R=1), paint, h=.0042, res=1.15)
def gauntlet(K, F, Wr, El, steel, gold):
    "a fist in a leather glove, its back covered with plates that lie over each other, and a long flared cuff"
    R_ = frame_of(Wr, El, 1); hs = S['hand']; K.grips['L'] = (Wr + R_[:, 0] * .088 * hs, R_[:, 0], R_[:, 1], R_[:, 2]); loc = lambda P: (P - Wr) @ R_ / hs; FY = (-.042, -.014, .014, .042); L_ = (.92, 1., 1.02, .96)
    def pts(i): gy, l = FY[i], L_[i]; return [(.090, gy, -.036), (.122 * l, gy, -.012), (.124 * l, gy, .022), (.096, gy, .040), (.066, gy, .034)]
    def raw(q):
        d = blend(.02, rbox(q, (.055, 0, -.030), (.048, .050, .024), .02), cap(q, (-.03, 0, -.01), (.03, 0, -.02), .042, .040))
        for i in range(4):
            p = pts(i)
            for u, v in zip(p, p[1:]): d = smin(d, cap(q, u, v, .0162), .005)
        th_ = np.minimum(cap(q, (.020, .045, -.010), (.050, .064, .028), .021, .019), cap(q, (.050, .064, .028), (.098, .048, .058), .019, .015)); return smin(d, th_, .010)
    lo, hi = around([Wr - R_[:, 0] * .05, Wr + R_[:, 0] * .15 * hs], .10 * hs); add, Wt, value = K.add, K.Wt, K.value
    add('handL', lambda P: raw(loc(P)) * hs, lo, hi, 560, Wt(Hand_L=1), lambda t: tone(value(t) + .0, 'boot'), h=.0045, res=1.05)
    def plates(P):
        q = loc(P); b = rbox(q, (.050, 0, -.032), (.046, .052, .024), .02); d = np.full(len(q), 9.)
        for i, x0 in enumerate((-.012, .020, .050)): d = np.minimum(d, smax(smax(np.abs(b - .0085 - .0026 * i - .05 * (q[:, 0] - x0)) - .0034, np.maximum(x0 - q[:, 0], q[:, 0] - x0 - .040), .003), q[:, 2] + .018 + .9 * np.maximum(np.abs(q[:, 1]) - .046, 0), .003))
        for i in range(4):   # a plate on each joint of each finger
            p = [A(v) for v in pts(i)]
            for j, (u, v) in enumerate(((p[0] * .6 + p[1] * .4 - [.010, 0, .004], p[1]), (p[1], p[2]))): n = A([(.5, 0, -.86), (1, 0, .05)][j]); T, O, D = along(q, A([u, v])); r = np.sqrt((O * O).sum(1)); d = np.minimum(d, smax(np.abs(r - .0205) - .0030, np.maximum(.004 - O @ n, np.abs(q[:, 1] - FY[i]) - .0128), .002))
            d = np.minimum(d, ell(q, p[0] + [.002, 0, -.012], (.0155, .0135, .0095)))
        return d * hs
    add('platesL', plates, lo - .01, hi + .01, 900, Wt(Hand_L=1), steel, h=.0038, res=1.25)
    CP = [(.30, .104), (.40, .092), (.62, .072), (.84, .058), (1.02, .060)]
    def cuff(P):
        t, r, th = F(P); R = prof(t, CP) + .0022 * np.cos(th * 8) * sst(.95, .55, t); e = np.minimum(t - .315 - .020 * np.cos(th * 2), 1.02 - t) * F.L; d = np.abs((r - R - .0060 * np.exp(-((e - .0075) / .006) ** 2)) * .92) - .0052; d = smax(d, -e, .004); return np.minimum(d, np.min([ell(P, F.at(.90, np.sin(a) * .0655, np.cos(a) * .0655), (.007, .007, .007)) for a in np.arange(6) * pi / 3], 0))
    def cuffp(t): u, r, th = F(t['P']); c = steel(t); k = value(t); inn = r < prof(u, CP) - .003; ln = np.exp(-((u - .375 - .020 * np.cos(th * 2)) * F.L / .0016) ** 2); c = mix(c, c * [.5, .46, .54], .8 * ln); c = mix(c, tone(k - .05, 'rust'), .5 * sst(.62, .80, noise(t['P'], 17))); c = mix(c, gold(t), (np.abs(u - .90) < .030) * (r > .0650) * 1.); return np.where(inn[:, None], tone(k - .16, 'boot'), c)
    lo, hi = around([F.at(.28), F.at(1.04)], .125); add('cuffL', cuff, lo, hi, 760, Wt(Forearm_L=lambda P: sst(1.12, .90, F(P)[0]) + 1e-3, Hand_L=lambda P: .6 * sst(.90, 1.12, F(P)[0])), cuffp, h=.0048, res=1.2, stuff=dict(rust='steel'))

def legs(K):
    "breeches of buff leather, and high boots with their tops turned down"
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; gold = metal('gold')
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def br(P, T=T, x=x): t, r, a = T(P); fo = .009 * np.sin(a * 4 + 3 * t + .6 * x) * sst(.0, .5, t) * sst(1.02, .8, t) + .006 * np.sin(t * 22 + 2 * np.sin(a)) * sst(.55, .95, t); return smax((r - prof(t, [(-.25, .03), (-.12, .080), (.12, .112), (.35, .126), (.62, .124), (.84, .108), (.98, .086), (1.08, .06)]) - fo) * .8, np.maximum(-.28 - t, t - 1.10) * T.L, .02)
        lo, hi = around([T.at(-.25), T.at(1.1)], .15); add('breech' + s, br, lo, hi, 460, Wt(**{'Hips': lambda P, T=T: sst(.28, -.12, T(P)[0]), th_: lambda P, T=T: sst(-.12, .28, T(P)[0]) + .02, sh_: lambda P, T=T: .55 * sst(.85, 1.08, T(P)[0])}), lambda t: tone(value(t) - .02, 'buff'), h=.0068, res=.9)
        fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.16 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_
        GR = [(-.16, .118), (.0, .108), (.12, .100), (.30, .102), (.55, .084), (.80, .068), (.95, .070), (1.06, .080)]
        def shaft(P, Q=Q, x=x): t, r, a = Q(P); w = .0065 * np.abs(np.sin(t * 12 + 1.3 * np.sin(a + .6 * x))) ** .8 * sst(.40, .7, t); return smax((r - prof(t, GR) - w) * .88, np.maximum(-.06 - t, t - 1.04 - .06 * np.cos(a)) * Q.L, .008)
        def foot(P, fl=fl):
            u, v, z = fl(P); w = prof(z, [(-.085, .045), (-.02, .053), (.08, .065), (.170, .069), (.232, .060), (.265, .040)]); hg = prof(z, [(-.09, .13), (0, .160), (.07, .124), (.15, .092), (.22, .070), (.265, .046)]); X = np.stack([(u + .004) / w, np.maximum(v - .022, -.03) / hg, (z - .086) / .186], 1); f = (np.sum(np.abs(X) ** 2.7, 1) ** (1 / 2.7) - 1) * .052 - .0042 * np.sin(z * 80 + 1) * np.exp(-((z - .110) / .032) ** 2) * (v > .04)
            sole = smax(f - .0050, np.maximum(v - .026, -v), .004); heel = rbox(np.stack([u, v, z], 1), (0, .022, -.046), (.046, .024, .037), .010); return smax(np.minimum(np.minimum(f, sole), heel), -v, .003)
        def boot(P, shaft=shaft, foot=foot): return blend(.030, shaft(P), foot(P))
        def bootp(t, fl=fl): u, v, z = fl(t['P']); k = value(t) + .03; c = tone(k - .02, 'boot'); c = mix(c, c * [1.02, .92, .80] + .045, .75 * sst(.20, .03, v + .12 * (noise(t['P'], 20) - .5))); return mix(c, tone(k - .24, 'black'), sst(.031, .027, v))
        lo, hi = around([Q.at(-.10), fo - tu_ * .10, fo + tu_ * .28], .12); lo[1] = -.02; wQ = Wt(**{sh_: lambda P, Q=Q: sst(1.12, .80, Q(P)[0]) * (1 - .45 * sst(.02, -.20, Q(P)[0])) + .001, ft: lambda P, Q=Q: sst(.80, 1.12, Q(P)[0]), th_: lambda P, Q=Q: .45 * sst(.02, -.20, Q(P)[0])}); add('boot' + s, boot, lo, hi, 1250, wQ, bootp, h=.0060, res=1.)
        TP = [(-.17, .128), (-.10, .126), (.05, .138), (.20, .150), (.28, .153)]
        def top(P, Q=Q, x=x):   # the boot's top, folded down and hanging wide
            t, r, a = Q(P); low = .215 + .055 * np.cos(a) + .020 * np.sin(a * 3 + x); f = .0070 * np.sin(a * 5 + 1.5 * x + 2 * t) * sst(-.05, .2, t); d = smax(np.abs((r - prof(t, TP) - f) * .88) - .0095, np.maximum(-.150 - .03 * np.cos(a) - t, t - low) * Q.L, .009); return np.minimum(d, smax(np.abs((r - .1175) * .9) - .0085, np.maximum(-.150 - .03 * np.cos(a) - t, t - .02) * Q.L, .007))
        def topp(t, Q=Q, x=x): u, r, a = Q(t['P']); k = value(t); low = .215 + .055 * np.cos(a) + .020 * np.sin(a * 3 + x); e = (low - u) * Q.L; c = tone(k + .0, 'buff') * [.96, .90, .88]; c = mix(c, tone(k - .28, 'buff'), .7 * sst(.0032, .0016, np.abs(e - .013)) * (np.sin(a * 70) > -.2)); return mix(c, c * [.70, .60, .58], .5 * sst(.5, .75, noise(t['P'], 18)))
        lo, hi = around([Q.at(-.20), Q.at(.33)], .185); add('boottop' + s, top, lo, hi, 760, Wt(**{sh_: lambda P, Q=Q: 1 - .45 * sst(.02, -.20, Q(P)[0]), th_: lambda P, Q=Q: .45 * sst(.02, -.20, Q(P)[0])}), topp, h=.0060)

# ---------------------------------------------------------------- her head, from the measured face. Everything in centimetres: eyes at 2.6, chin at -9
def bare(q): "how far a place is from the cloth on her head: more than 0 where her face is"; x = np.abs(q[:, 0]); return smin(7.35 - .045 * x ** 2 - q[:, 1], q[:, 2] - prof(q[:, 1], [(-9, -7.4), (-5, -4.6), (-1, -2.4), (2, -1.1), (5, .6), (7, 2.2)]), 1.8)
def head(K):
    J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up; sm = .0118 * hk
    MOVE = {10: (0, 8.3, 4.2), 152: (0, -8.95, 4.95), 377: (1.15, -8.85, 4.65), 400: (2.35, -8.3, 3.7), 1: (0, -.95, 7.35), 2: (0, -2.0, 6.0), 358: (1.45, -1.1, 4.75), 327: (1.12, -1.72, 5.28), 168: (0, 3.1, 5.05), 6: (.08, 1.8, 6.05),
            0: (0, -3.75, 6.15), 17: (0, -5.55, 5.95), 291: (2.75, -4.60, 4.15), 13: (0, -4.30, 5.75), 14: (0, -4.62, 5.80), 397: (4.95, -5.8, -.2), 288: (5.95, -4.2, -1.9), 365: (4.05, -6.95, 1.2), 454: (7.15, .7, -2.4), 356: (7.15, 2.4, -2.0), 345: (6.45, .75, 2.0),
            362: (1.85, 2.30, 3.70), 263: (4.85, 2.75, 2.75), 386: (3.40, 3.32, 4.15), 374: (3.45, 1.92, 3.75), 285: (1.35, 4.0, 5.05), 334: (4.2, 5.0, 4.45), 300: (6.1, 4.4, 2.65)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.8), (7.5, 9.9, 9.3)), ell(X, (0, -3.4, -.6), (5.5, 4.9, 4.7)))
    FC = K.FC = Face(H(0, .006, .048), sm, MOVE, crown); cm = FC.cm; K.sm = sm
    lidline = ringed(A([(1.78, 2.22), (2.28, 2.82), (3.00, 3.27), (3.78, 3.33), (4.52, 3.10), (5.05, 2.78), (4.55, 2.26), (3.82, 1.91), (3.00, 1.82), (2.30, 1.95)]), 90); BALL, RB = A([3.43, 2.58, 2.18]), 1.87
    def smirk(q): "her right mouth corner is pulled up"; return q[:, 1] - .34 * np.exp(-(((q[:, 0] + 2.6) / 1.3) ** 2 + ((q[:, 1] + 4.4) / 1.5) ** 2))
    bow = lambda x: prof(x, [(0, -3.74), (.55, -3.54), (1.3, -3.84), (2.1, -4.30), (2.70, -4.56)]); part = lambda x: prof(x, [(0, -4.50), (.7, -4.44), (1.7, -4.56), (2.75, -4.58)]); under = lambda x: prof(x, [(0, -5.62), (.8, -5.55), (1.7, -5.20), (2.30, -4.78), (2.70, -4.56)]); NB = J['neck'] + [0, -.03, 0]; NT = H(0, .006, .048) + A([0, -7.6, -5.0]) * sm
    def skull(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 7) & (X[:, 1] > -8.5); e = X[near]; f = d[near]; f = blend(.45, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .24))); ins = inside(e[:, :2], lidline)
        f = f + .11 * np.exp(-((ins + .60) / .12) ** 2) * (e[:, 1] > 2.7) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f); f = f + .030 * np.exp(-((e[:, 1] - 1.05 + .10 * (e[:, 0] - 3.3) ** 2) / .16) ** 2) * sst(1.6, 2.4, e[:, 0]) * sst(5.3, 4.4, e[:, 0])   # bags under the eyes
        M = e.copy(); M[:, 1] = smirk(q[near]); f = blend(.30, f, cap(M, (0, -4.22, 5.76), (1.1, -4.10, 5.52), .46, .40), cap(M, (1.1, -4.10, 5.52), (2.45, -4.50, 4.35), .36, .12)); f = blend(.30, f, cap(M, (0, -4.98, 5.70), (1.1, -4.92, 5.38), .58, .50), cap(M, (1.1, -4.92, 5.38), (2.35, -4.66, 4.40), .42, .12)); f = f + .14 * np.exp(-((M[:, 1] - part(M[:, 0])) / .12) ** 2) * sst(2.7, 2.1, M[:, 0]) * (M[:, 2] > 3)
        fr = e[:, 0] - 1.85 - .42 * np.maximum(-1.9 - e[:, 1], 0); f = f + .05 * np.exp(-(fr / .24) ** 2) * sst(-1.6, -2.3, e[:, 1]) * sst(-5.2, -4.2, e[:, 1]); f = smax(f, -ell(e, (.70, -1.92, 5.75), (.38, .25, .62)), .12); d[near] = f
        return smax(blend(.016, d * sm, cap(P, NB, NT, .059, .054)), 1.50 + dy - P[:, 1], .001)
    def facep(t):
        q = cm(t['P']); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.5, 2.2, z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); c = skin(K, t, .045); m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2)
        c = m(c, [1.03, .72, .64], fr * (.55 * spot(4.8, -.5, 2.0, 1.5) + .62 * spot(0, -1.1, 1.3, 1.0) + .25 * spot(0, -8.7, 1.6, 1.2))); c = m(c, [1.06, 1.04, .98], .5 * fr * spot(0, 5.8, 3.5, 1.4)); c = m(c, [.84, .80, .86], .45 * fr * sst(-5.0, -8.4, y) * sst(.6, 2.5, x))
        c = m(c, [.68, .48, .54], fr * (.62 * spot(3.4, 3.35, 2.2, .80) + .34 * spot(1.5, 2.8, .8, 1.3))); c = m(c, [.72, .52, .58], .50 * fr * np.exp(-(((x - 3.4) / 1.5) ** 2 + ((y - 1.05 + .10 * (x - 3.3) ** 2) / .20) ** 2)))
        c = m(c, [.80, .60, .58], .42 * fr * np.exp(-((x - 1.85 - .42 * np.maximum(-1.9 - y, 0)) / .20) ** 2) * sst(-1.5, -2.3, y) * sst(-5.4, -4.4, y)); c = m(c, [.80, .60, .57], .32 * fr * (np.exp(-((y - 6.0 - .10 * np.cos(x)) / .11) ** 2) * sst(4., 2.5, x) + np.exp(-((y - 5.25 - .12 * np.cos(x)) / .10) ** 2) * sst(3.2, 1.8, x) + np.exp(-((x - .55) / .12) ** 2) * sst(3.1, 3.5, y) * sst(4.9, 4.4, y)))   # from nose to mouth, across the brow, between the brows
        for j, a0 in enumerate((.30, .0, -.28)): u = x - 5.15; c = m(c, [.72, .52, .50], .5 * sst(-.05, .1, u) * sst(1.1, .6, u) * np.exp(-((y - 2.55 - a0 * (1 + u * 1.3)) / .07) ** 2) * (z > .0))   # crow's feet
        c = m(c, [.72, .50, .48], fr * (.55 * spot(0, -2.35, 1.1, .38) + .55 * drawn(np.hypot((x - 1.20) / .46, (y + 1.28) / .66) - 1, .20) * sst(1.28, 1.50, x) * sst(-1.95, -1.6, y) + .40 * spot(0, -6.1, 1.2, .30))); c = m(c, [.30, .16, .20], .85 * fr * np.exp(-(((x - .70) / .38) ** 2 + ((y + 1.94) / .17) ** 2)) * (z > 4.6))
        c = m(c, [1.12, 1.15, 1.16], fr * (.55 * np.exp(-((sx - .12) / .26) ** 2) * sst(-1.1, -.6, y) * sst(3.2, 2.0, y) + .7 * np.exp(-(((sx - .14) / .34) ** 2 + ((y + .88) / .26) ** 2)) + .35 * spot(4.9, .8, 1.0, .35)))
        g = np.array([(-3.2, .2), (-4.4, -.6), (-3.9, -1.8), (-5.2, .3), (-2.7, -1.2), (-4.9, -1.5), (-5.6, -.9), (-3.5, -2.9), (-4.5, 1.0), (-5.9, .9), (-2.5, .7), (-4.2, -3.6), (-5.4, -2.7), (-3.0, -2.2), (-6.1, -.1), (-4.0, .5)]); pw = np.max([sst(.125 + .045 * (i % 3), .04, np.hypot(sx - a, y - b)) for i, (a, b) in enumerate(g)], 0); c = mix(c, A([.16, .17, .26]), .78 * pw * fr)   # powder under the skin
        so = sst(.52, .72, noise(t['P'], 12) * .7 + noise(t['P'], 30) * .3) * .34 * sst(3.4, 5.2, x) * (sx < 0); c = m(c, [.58, .50, .54], so * (y < 6.5))
        v = smirk(q); mo = (z > 2.5) * sst(2.85, 2.66, x); up = mo * sst(-.05, .05, bow(x) - v) * sst(-.03, .03, v - part(x)); lo = mo * sst(-.07, .07, v - under(x)) * sst(-.03, .03, part(x) - v); lip = tone(k + .02, 'skin'); c = mix(c, lip * [.76, .42, .42], .80 * up); c = mix(c, lip * [.92, .56, .54], .74 * lo); c = m(c, [1.20, 1.32, 1.30], .5 * lo * np.exp(-(((sx - .25) / .75) ** 2 + ((v + 4.90) / .15) ** 2))); c = mix(c, A([.24, .07, .10]), .90 * mo * drawn(v - part(x), .075 + .03 * sst(1.9, 2.5, x))); c = m(c, [.66, .46, .48], .55 * fr * spot(2.95, -4.45, .30, .32))
        i = inside(np.stack([x, y], 1), lidline); eye = z > 1.2; top_ = sst(2.40, 2.70, y - .12 * (x - 3.4)); c = m(c, [.56, .36, .40], .75 * eye * drawn(i + .60, .10) * top_ * sst(1.9, 2.5, x)); lash = top_ * sst(-.20, -.10, i); c = mix(c, A([.15, .07, .08]), eye * np.clip(lash, 0, 1)); c = m(c, [.58, .34, .34], .75 * eye * (1 - top_) * sst(-.17, -.05, i))
        yb = prof(x, [(.9, 3.80), (2.3, 4.38), (4.2, 4.98), (6.1, 4.30)]) + .42 * (sx < 0) * sst(1.2, 4., x) - .10 * (sx > 0) * sst(3., 1., x); th = prof(x, [(.9, .30), (1.8, .42), (4.0, .34), (6.1, .06)]); stroke = .5 + .5 * np.sin((x * 1.5 - (y - yb) * 2.4) * 8 + 2 * noise(t['P'], 60)); w = sst(1.25, .55, np.abs(y - yb) / th + .30 * stroke) * sst(.85, 1.25, x) * sst(6.2, 5.8, x); c = mix(c, tone(k - .30 + .12 * stroke, 'flax') * [.86, .78, .74], .92 * fr * w)
        b = bare(q); an = np.arctan2(sx, 12 - y); root = b - .55 + .7 * noise(np.stack([an * 1.1, 0 * an, 0 * an], 1), 70); c = m(c, [.72, .56, .56], sst(1.3, .0, b) * (y > -6)); c = mix(skin(K, t, .0) * (1 - .25 * sst(-9, -11, y))[:, None], c, sst(-13.5, -10.5, y)); return mix(c, tone(k - .20 + .10 * np.sin(an * 160), 'flax'), .92 * sst(.75, .25, root) * sst(.2, 2.2, y))
    wH = Wt(Head=lambda P: sst(HC[1] - .175, HC[1] - .10, P[:, 1]) + .02, Neck=lambda P: sst(HC[1] - .10, HC[1] - .175, P[:, 1])); add('head', skull, H(-.14, -.30, -.15), H(.14, .17, .19), 3300, wH, facep, h=.0026, res=3.6, squash=(1, 1, .42), soft=.0065)
    for s, x in (('L', 1), ('R', -1)):
        at_ = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.42, 2.60; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), lidline); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.95, .89, .85]), (len(X), 1)); c = mix(c, c * [.95, .72, .68], .7 * sst(1.0, 1.7, np.abs(X - ix))); ir = mix(np.tile(hexc('3c6478'), (len(X), 1)), hexc('8cc2c8'), sst(.25, -.65, Y - iy) * .9); ir = ir * (1 + .18 * np.sin(a * 17) * sst(.35, .6, r))[:, None]
            c = mix(c, hexc('16222c'), sst(.86, .80, r)); c = mix(c, ir, sst(.76, .66, r)); c = mix(c, A([.04, .03, .05]), sst(.36, .30, r)); c = c * (1 - .42 * sst(.55, .0, i) * sst(2.2, 2.7, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.19, .13, np.hypot(X - ix - .28 * x, Y - iy - .30)))
        add('eye' + s, lambda P, at_=at_: ell(P, at_, A([1, 1, 1.]) * RB * sm), at_ - RB * sm * 1.1, at_ + RB * sm * 1.1, 200, Wt(Head=1), eyep, h=.0022, res=2.6, stuff={'*': 'none'})

def cap_and_cloth(K):
    "a linen cloth tied behind, a cap of iron on it with spare match wound round, and a thick braid of flaxen hair"
    J, HC, H, hk, add, Wt, value = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value; FC, sm = K.FC, K.sm; cm = FC.cm; iron, steel = K.metal('iron'), K.metal('iron', k0=.10); wH = Wt(Head=1)
    def lin(q): return ell(q, (0, 3.7, -3.9), (8.25, 10.4, 10.2))
    def cloth(P):
        q = cm(P); b = bare(q); x, y, z = q.T; a = np.arctan2(y + 5.5, -(z + 9)); fo = .20 * np.sin(np.arctan2(x, y + 9) * 17 + .5 * z) * sst(3., -5., z) + .16 * np.sin(y * 1.9 + np.abs(x) * .5 + z * .35) * sst(1.5, -2., z); d = lin(q) - fo * 1.1 - .32 * np.exp(-((b + .45) / .40) ** 2); d = smax(d, b * .8, .35); d = smax(d, -7.2 - y - .25 * (z + 8), .8)
        KN = A([0, -4.6, -12.6]); d = blend(.9, d, ell(q, KN, (2.1, 1.7, 1.7)) + .14 * np.sin((x + y * 1.4) * 4))
        for s_ in (1, -1): C = curve([KN, KN + A([2.0 * s_, -.8, -1.1]), KN + A([3.5 * s_, -4.0, -1.6]), KN + A([4.0 * s_, -7.8 - .8 * s_, -1.0])], 10); T, O, D = along(q, C); n = nrm(A([.25 * s_, .1, -1.])); w = O @ np.cross(n, nrm(C[-1] - C[0])); h_ = O @ n; d = blend(.35, d, smax(np.abs(w) - prof(T, [(0, .8), (.4, 1.5), (1, 1.9)]), np.abs(h_ - .25 * np.sin(w * 2.2)) - .34, .3) + 9. * ((T > .999) | (T < .001)) * (np.linalg.norm(O, axis=1) > .6))
        return d * sm * .9
    def clothp(t): q = cm(t['P']); k = value(t) - .02; c = tone(k, 'white'); b = bare(q); c = mix(c, c * [.66, .58, .64], .7 * np.exp(-((b + .95) / .10) ** 2)); return mix(c, c * [.78, .70, .70], .5 * sst(.52, .75, noise(t['P'], 13)))
    low = lambda P: HC[1] - P[:, 1]; add('cloth', cloth, H(-.15, -.20, -.27), H(.15, .18, .12), 1700, Wt(Head=lambda P: 1. - .5 * sst(.09, .18, low(P)) * (P[:, 2] < HC[2] - .12), Plume=lambda P: .5 * sst(.09, .18, low(P)) * (P[:, 2] < HC[2] - .12)), clothp, h=.0046, res=1.25)
    # ---- the iron cap: a low comb from front to back, a turned rim, rivets. It sits a little to one side
    RC = turnm(0, -.10, -.07); C0 = A([0, 5.2, -3.7])
    def cp(P): q = (cm(P) - C0) @ RC; return q
    def dome(q): x, y, z = q.T; return ell(q, (0, .0, 0), (9.35, 9.9, 11.3)) - .55 * np.exp(-(x / .55) ** 2) * sst(.5, 4., y) + .75 * np.exp(-(((x - 5.6) / 1.9) ** 2 + ((y - 5.2) / 1.7) ** 2)) * (z > 0)
    def ironcap(P):
        q = cp(P); x, y, z = q.T; e = y - .35 - .020 * np.abs(z); a = np.arctan2(x, z); d = np.abs(dome(q) - .50 * np.exp(-((e - .35) / .38) ** 2)) - .34; d = smax(d, -e, .20)
        for i in range(10): th = (i + .5) * pi / 5; d = np.minimum(d, ell(q, (np.sin(th) * 9.45, 1.55, np.cos(th) * 11.35), (.42, .42, .42)))
        return d * sm * .9
    def capp(t): q = cp(t['P']); x, y, z = q.T; k = value(t); c = steel(t); c = mix(c, c * [.5, .46, .54], .8 * np.exp(-((y - 2.45) / .10) ** 2)); c = mix(c, tone(k - .04, 'rust'), .55 * sst(.56, .78, noise(t['P'], 14) * .7 + noise(t['P'], 40) * .3 + .15 * sst(2., 0., y))); return np.where((dome(q) < -.15)[:, None] & (y < 9)[:, None], tone(k - .2, 'iron'), c)
    add('cap', ironcap, H(-.16, .02, -.20), H(.16, .25, .14), 1250, wH, capp, h=.0042, res=1.45, stuff=dict(rust='steel'))
    u = np.linspace(0, 1, 76); w_ = u * 2.15 * 2 * pi + 2.5; f_ = .985 + .012 * np.sin(w_ * 2.3); CORD = np.stack([np.sin(w_) * 9.55 * f_, 3.15 + 1.05 * u * 1.3 + .22 * np.sin(w_ * 1.7), np.cos(w_) * 11.45 * f_], 1); CORD *= np.stack([np.sqrt(np.clip(1 - (CORD[:, 1] / 10.4) ** 2, .2, 1)) * 1.035, 0 * u + 1, np.sqrt(np.clip(1 - (CORD[:, 1] / 10.4) ** 2, .2, 1)) * 1.035], 1)
    e0 = CORD[-1]; tg = nrm(CORD[-1] - CORD[-3]); END = curve([e0, e0 + tg * 1.6 + [0, .5, 0] + nrm(e0 * [1, 0, 1]) * .5, e0 + tg * 2.9 + [0, 2.2, 0] + nrm(e0 * [1, 0, 1]) * 1.3, e0 + tg * 3.4 + [0, 4.3, 0] + nrm(e0 * [1, 0, 1]) * 1.5], 12); WHOLE = np.vstack([CORD, END[1:]]); toP = lambda c: FC.m(c @ RC.T + C0); MC = toP(WHOLE); tip = MC[-1]
    def matchp(t): P = t['P']; r = np.linalg.norm(P - tip, axis=1); c = ropep(K, .06)(t); c = mix(c, A([.12, .09, .10]), sst(.034, .020, r)); hot = sst(.0135, .0085, r); return glow(mix(c, hexc('ff9a2c'), hot), .9 * hot)
    lo, hi = around(MC, .02); add('match', lambda P: lay(P, MC, [(0, .0078), (.97, .0080), (1, .0070)], 760), lo, hi, 1100, wH, matchp, h=.0036, res=1.15)
    # ---- the braid: three strands that go over and under each other
    BR = curve([FC.m((0, -5.0, -12.6)), FC.m((.4, -9.5, -15.0)), FC.m((.8, -17, -15.6)), FC.m((.2, -26, -16.6)), FC.m((-.8, -35, -17.6)), FC.m((-1.0, -41, -18.4))], 60); G = np.gradient(BR, axis=0); Ln = np.linalg.norm(np.diff(BR, axis=0), axis=1).sum()
    def braid(P, which=False):
        T, O, D = along(P, BR); n = nrm(A([0, 0, -1.]) - D * (D @ A([0, 0, -1.]))[:, None]); s = (O * np.cross(D, n)).sum(1); h_ = (O * n).sum(1); w = prof(T, [(0, .021), (.15, .027), (.55, .025), (.84, .017), (.90, .011), (1, .018)]); ph = T * Ln * 78; d = np.full(len(P), 9.); idx = np.zeros(len(P)); gr = np.zeros(len(P)); e = np.maximum((T > .9999) * (O * D).sum(1), 0)
        for k in range(3): p = ph + 2 * pi * k / 3; cx, cz = np.sin(p) * w * .62, np.sin(2 * p) * w * .34; f = np.sqrt((s - cx) ** 2 + ((h_ - cz) * 1.25) ** 2 + e ** 2) - w * .66 * (1 - .07 * np.abs(np.sin(6 * np.arctan2(h_ - cz, s - cx) + p))); m = f < d; idx[m] = k; gr[m] = (np.arctan2(h_ - cz, s - cx) * 9 + p * 1.5)[m]; d = np.minimum(d, f)
        tuft = np.sqrt(s ** 2 + h_ ** 2 + e ** 2) - prof(T, [(.86, .011), (.93, .019), (.985, .014), (1, .004)]) * (1 - .15 * np.abs(np.sin(5 * np.arctan2(s, h_)))); d = np.where(T > .88, tuft, d); band = np.hypot((T - .88) * Ln, np.hypot(s, h_) - .0125) - .0075; d = np.minimum(d, band); return (T, gr, idx, band) if which else d * .8
    def braidp(t): T, gr, idx, band = braid(t['P'], True); k = value(t) + .02 + .05 * np.sin(gr) + .12 * np.clip(t['cv'], -1, 1) - .06 * (T > .9); return mix(tone(k, 'flax'), tone(value(t), 'woad'), sst(.003, .001, band))
    lo, hi = around(BR, .05); ly = lambda P: HC[1] - P[:, 1]; add('braid', braid, lo, hi, 1500, Wt(Head=lambda P: .6 * sst(.14, .08, ly(P)), Plume=lambda P: sst(.06, .16, ly(P)) * sst(.46, .28, ly(P)) + .02, PlumeTip=lambda P: sst(.28, .46, ly(P))), braidp, h=.0042, res=1.15, stuff=dict(flax='locks'))
    # ---- a few strands that got out in front of the cloth
    WI = [([(5.2, 5.9, 3.2), (6.7, 3.6, 2.6), (7.1, .4, 2.6), (6.6, -2.6, 3.3), (7.1, -5.0, 3.6)], .42), ([(-5.0, 6.1, 3.3), (-6.5, 4.0, 2.9), (-7.2, 1.2, 2.5), (-6.9, -1.4, 2.9)], .36), ([(1.6, 7.4, 4.2), (3.0, 6.9, 4.9), (4.5, 5.6, 4.5), (5.2, 4.2, 3.9)], .34)]; WC = [(FC.m(curve(c, 14)), r * sm) for c, r in WI]
    lo, hi = around(np.vstack([c for c, _ in WC]), .012); add('wisps', lambda P: np.min([tube(P, c, [(0, r * .7), (.3, r), (.8, r * .7), (1, r * .15)]) for c, r in WC], 0), lo, hi, 420, wH, lambda t: tone(value(t) + .02 + .05 * np.sin(t['P'][:, 0] * 900), 'flax'), h=.0026, res=1.2)

MUZZLE = .560
def gun(K):
    "the hand mortar: +Y toward the muzzle, +X up. The right hand holds it at 0, the left the handle on top (see ON)"
    add, value, metal = K.add, K.value, K.metal; hb = K.Wt(Weapon=1); brz, iron, gold = metal('bronze', k0=.02), metal('iron'), metal('gold')
    def stock(P):
        X, Y, Z = P.T; ax_ = prof(Y, [(-.34, -.094), (-.24, -.072), (-.12, -.034), (0, -.010), (.10, .002), (.20, -.016), (.40, -.032)]); hx = prof(Y, [(-.34, .086), (-.28, .080), (-.16, .050), (-.03, .029), (.05, .030), (.12, .050), (.22, .068), (.36, .058), (.42, .040)]); hz = prof(Y, [(-.34, .044), (-.2, .038), (-.02, .026), (.06, .032), (.14, .060), (.24, .084), (.36, .078), (.42, .05)])
        return smax((np.sqrt(np.sqrt(((X - ax_) / hx) ** 4 + (Z / hz) ** 4)) - 1) * np.minimum(hx, hz) * .9, np.maximum(-.340 - Y, Y - .415), .012)
    def stockp(t):
        X, Y, Z = t['P'].T; k = value(t) + .02 + .04 * np.sin(Y * 60 + X * 90 + 3 * np.sin(Y * 14)); c = tone(k, 'wood') * [.94, .88, .86]; notch = np.zeros(len(k))
        for i in range(7): notch = np.maximum(notch, sst(.0042, .0022, np.abs(Y + .250 - .019 * i - .14 * (X + .075))) * sst(.030, .026, np.abs(X + .075 + .0 * i)) * (Z > 0) * (i != 5))   # one cut for every gate it opened
        c = mix(c, c * [.34, .26, .28], .85 * notch); return mix(c, iron(t), np.maximum(Y < -.308, 0) * 1.)
    add('stock', stock, (-.20, -.36, -.10), (.10, .43, .10), 760, hb, stockp, h=(.0048, .0060, .0046), group=1, res=1.1)
    BR = [(.075, .050), (.110, .068), (.150, .074), (.215, .074), (.262, .104), (.330, .110), (.470, .104), (.525, .114), (.548, .128), (MUZZLE, .126)]; RG = ((.118, .010, .010), (.208, .010, .009), (.268, .012, .011), (.292, .006, .006), (.425, .006, .006), (.448, .012, .009), (.545, .013, .009)); BO = [(.20, .050), (.27, .078), (.50, .078), (MUZZLE, .084)]
    def barrel(P):
        X, Y, Z = P[:, 0] - AX, P[:, 1], P[:, 2]; r = np.hypot(X, Z); R = prof(Y, BR) + sum(h * np.exp(-((Y - c) / w) ** 4) for c, w, h in RG); a = np.arctan2(Z, X); lf = .0042 * sst(.2, .9, np.abs(np.cos(a * 6)) - np.abs(Y - .358) / .055) * (np.abs(Y - .358) < .052); d = smax((r - R - lf) * .8, np.maximum(.075 - Y, Y - MUZZLE), .006); d = np.minimum(d, ell(P, (AX, .062, 0), (.030, .030, .030))); return smax(d, -np.maximum((r - prof(Y, BO)) * .8, .215 - Y), .004)
    def barp(t):
        X, Y, Z = t['P'].T; r = np.hypot(X - AX, Z); a = np.arctan2(Z, X - AX); c = brz(t); k = value(t); ins = (r < prof(Y, BO) + .004) * (Y > .22); gr = np.max([np.exp(-((np.abs(Y - c_) - w - .003) / .0022) ** 2) for c_, w, h in RG], 0); c = mix(c, c * [.46, .34, .36], .7 * gr); ver = sst(.55, .78, noise(t['P'], 18) * .7 + noise(t['P'], 50) * .3 - .35 * np.clip(t['cv'], 0, 1)); c = mix(c, tone(k - .02, 'teal') * [.80, .86, .80], .42 * ver); soot = sst(.47, .56, Y + .05 * (noise(t['P'], 22) - .5)); c = mix(c, c * [.34, .30, .34], .62 * soot)
        deep = A([.07, .04, .05]) + .25 * c * sst(.48, .56, Y)[:, None]; return glow(mix(c, deep, ins * 1.), .8 * ins * sst(.50, .30, Y))
    add('barrel', barrel, (-.10, .025, -.15), (.20, MUZZLE + .01, .15), 2000, hb, barp, h=(.0046, .0050, .0046), group=1, res=1.35)
    DO = curve([(AX + .098, .235, 0), (BAR - .020, .252, 0), (BAR, .285, 0), (BAR, .335, 0), (BAR, .385, 0), (BAR - .018, .418, 0), (AX + .098, .436, 0)], 30)   # the handle, cast as a dolphin: its head in front, its tail behind
    def handle(P):
        T, O, D = along(P, DO); a = np.arctan2(O[:, 2], (O * np.cross(D, [0, 0, 1.])).sum(1)); d = np.sqrt((O * O).sum(1)) - prof(T, [(0, .016), (.12, .0150), (.3, .0165), (.7, .0175), (.84, .0220), (1, .0240)]) - .0010 * np.cos(T * 130) * np.cos(a * 4); hd = DO[26]; d = blend(.008, d, ell(P, hd, (.022, .030, .023)), ell(P, hd + [-.016, .034, 0], (.011, .020, .013)))
        d = np.minimum(d, ell(P, hd + [.008, .006, .020], (.0062, .0062, .0052))); d = np.minimum(d, ell(P, hd + [.008, .006, -.020], (.0062, .0062, .0052))); fin = smax(np.abs(P[:, 2]) - .0042, np.hypot((P[:, 0] - BAR - .018) / 1.0, (P[:, 1] - .400) / 1.5) - .018, .003); tail = smax(np.abs(P[:, 0] - BAR + .012 - .5 * (P[:, 1] - .235)) - .0048, np.hypot((P[:, 1] - .232) / .9, (np.abs(P[:, 2]) - .018) / 1.1) - .020, .004); return np.minimum(np.minimum(d, fin), tail)
    add('handle', handle, (AX + .06, .19, -.05), (BAR + .05, .47, .05), 1000, hb, metal('bronze', k0=.05), h=.0040, group=1, res=1.2)
    def lock(P):   # a wheel lock on her right, the trigger below
        X, Y, Z = P.T; z0 = -.068; d = smax(np.hypot((X + .004) / .032, (Y - .150) / .088) * .032 - .032, np.abs(Z - z0 + 0) - .0100, .003); d = np.minimum(d, smax(np.hypot(X - .002, Y - .145) - .0330, np.abs(Z - z0 + .010) - .0090, .005)); d = np.minimum(d, ell(P, (.002, .145, z0 - .021), (.012, .012, .006)))
        d = np.minimum(d, blend(.006, cap(P, (.004, .212, z0 - .010), (.052, .224, z0 - .012), .0100, .0085), cap(P, (.052, .224, z0 - .012), (.080, .186, z0 - .006), .0085, .0110), cap(P, (.080, .186, z0 - .006), (.064, .156, z0), .0125, .0100))); g = curve([(-.030, .01, 0), (-.074, .045, 0), (-.082, .110, 0), (-.060, .170, 0)], 12); T, O, D = along(P, g); d = np.minimum(d, np.sqrt((O * O).sum(1)) - .0078); return np.minimum(d, cap(P, (-.030, .080, 0), (-.060, .066, 0), .0054))
    add('lock', lock, (-.11, -.01, -.11), (.11, .26, .02), 760, hb, lambda t: mix(iron(t), gold(t), ((t['P'][:, 0] < -.042) | ((np.hypot(t['P'][:, 0] - .002, t['P'][:, 1] - .145) < .034) & (t['P'][:, 2] < -.0815))) * 1.), h=.0042, group=1)
    add('bands', lambda P: smax(np.abs(np.minimum(stock(P), barrel(P)) - .002) - .0062, np.abs(P[:, 1] - .397) - .0130, .003), (-.13, .37, -.14), (.17, .42, .14), 420, hb, iron, h=.0046, group=1)
if __name__ == '__main__': finish('Griet', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
