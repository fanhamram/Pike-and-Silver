"""Kratt as what he steals. People made a kratt to carry other folk's goods home, and the richest goods in Estonia were the silver of the guilds and churches of Reval: great lidded cups hung with the medals
of dead brothers, candlesticks, dishes beaten into faces, and the gilt sun that stood on the altar. This master could not stop. So the whole haul was tied together and given its three drops of blood: a dish for a face,
a branched candlestick with its candles still burning for a crown, a guild's welcome cup for a body, balusters for limbs, and the sun from the altar turning on his back where the cartwheel was."""
from outfit import *
from scipy.spatial import cKDTree
RAMPS.update({'plate silver': ['12142c', '3a4468', '7888ac', 'b2bfd0', 'dee6ec', 'f8fbfb', 'ffffff'], 'church gold': ['240c0c', '642e10', 'b06c18', 'e4a42c', 'f8cc58', 'fdeaa0', 'fffce4'], 'ruby': ['24020c', '5c0418', 'a80c20', 'e0202c', 'fa5c50', 'ffa490', 'ffe8dc'], 'sapphire': ['04082c', '0c1c6c', '183cb8', '2c68ec', '68a0fa', 'aaccff', 'eef6ff'], 'wax': ['6a4a34', 'a88458', 'd8ba84', 'f2dfb0', 'fcf2d4', 'fffbee', 'ffffff'], 'altar cloth': ['20041c', '50082c', '8c1030', 'c02034', 'e2463c', 'f88c6a', 'ffd4b8'], 'pearl': ['4c4458', '8c8498', 'c4bcc4', 'e8e0dc', 'f8f2ea', 'ffffff', 'ffffff']})
MATERIAL.update({'plate silver': 'gold', 'church gold': 'gold', 'ruby': 'ice', 'sapphire': 'ice', 'wax': 'skin', 'altar cloth': 'damask', 'pearl': 'ice'})

def build():
    K = dress('kratt', ['trunk', 'strut*', 'ribs', 'ropes', 'yoke', 'bows', 'bell', 'wheel', 'rags', 'spade', 'shaft', 'neck', 'knot', 'sickle', 'fork', 'sprig', 'upper?', 'fore?', 'peg?', 'lash??', 'thigh?', 'shin?', 'cloth?', 'footL', 'shoe', 'sheaf', 'belt', 'sash']); J, HC, hk, add, Wt, value, dy, py = K.J, K.HC, K.hk, K.add, K.Wt, K.value, K.up, K.py
    wSk = pick(K, ['skirt'])[0]['w']; drop(K, ['skirt']); sv = K.metal('plate silver'); gd = K.metal('church gold'); wH = Wt(Head=1); wC = Wt(Chest=1)
    def scroll(u, v, n=1.): return sst(.20, .10, np.abs(np.sin(u * 70 * n + 1.9 * np.sin(v * 95 * n)))) * sst(.25, .5, np.abs(np.cos(u * 35 * n))) + sst(.16, .08, np.abs(np.sin(v * 95 * n + 1.6 * np.sin(u * 70 * n + 1)))) * .6
    def cut(c, m): return c * (1 - .62 * np.clip(m, 0, 1))[:, None]
    for n in ('blade', 'rake', 'jaw', 'collar?', 'footR'):
        for p in pick(K, [n]): p['stuff'] = {**p['stuff'], 'plate silver': 'gold', 'church gold': 'gold', '*': 'gold'}
    def repaint(names, f):
        for p in pick(K, names): p['paint'] = f; p['stuff'] = {}
    repaint(['jaw', 'rake', 'footR'], sv); repaint(['collar?'], gd)
    # the blade is a carving knife's silver, gilt along its back, with a vine cut into it
    Wr = J['wrist'] * [-1, 1, 1]; repaint(['blade'], lambda t: (lambda d: mix(cut(sv(t), scroll(t['P'][:, 1], t['P'][:, 0] + t['P'][:, 2], .7) * sst(.20, .30, d) * sst(.95, .8, d)), gd(t), sst(.15, .10, d)))(np.linalg.norm(t['P'] - Wr, axis=1)))
    def turned(name, L, R, w, tris, gold=(), flute=0, lo_=-.05, hi_=1.04, h=.0054):
        "a piece turned on a lathe. R: [(share of its length, radius)]. gold: the shares where it is gilt, (middle, half width). flute: how many hollows run down it"
        L = L if isinstance(L, Limb) else Limb(*L); hol = lambda t, th: flute and .0035 * np.abs(np.cos(th * flute / 2)) ** .7 * np.clip(sum(sst(.02, .05, np.abs(t - g) - w_) * 1. for g, w_ in gold) - len(gold) + 1, 0, 1)
        def f(P): t, r, th = L(P); return smax((r - prof(t, R) - hol(t, th)) * .62, np.maximum(lo_ - t, t - hi_) * L.L, .006)
        def paint(t): u, r, th = L(t['P']); g = np.max([sst(w_ + .006, w_ - .004, np.abs(u - q)) for q, w_ in gold] or [0 * u], 0); return mix(sv(t), gd(t), g)
        lo, hi = around([L.at(lo_), L.at(hi_)], max(x[1] for x in R) + .015); add(name, f, lo, hi, tris, w, paint, h=h, res=1.15); return L
    # ------------------------------------------------------------ the welcome cup: lobed below, a band of engraving, a gilt lip, and the lid
    BP = [(1.02, .112), (1.040, .116), (1.055, .104), (1.085, .062), (1.105, .058), (1.120, .084), (1.145, .092), (1.168, .080), (1.185, .060), (1.215, .098), (1.27, .146), (1.33, .170), (1.44, .186), (1.530, .186), (1.545, .206), (1.580, .208), (1.595, .184), (1.63, .150), (1.665, .090), (1.69, .046)]
    def cq(P): th, r = sec(P - [0, 0, -.015], .92); return th, r, P[:, 1] - dy
    def cup(P): th, r, y = cq(P); lobe = .012 * np.abs(np.cos(th * 7)) ** .7 * sst(1.20, 1.25, y) * sst(1.355, 1.32, y) + .009 * np.abs(np.cos(th * 9)) ** .7 * sst(1.600, 1.615, y) * sst(1.675, 1.65, y); return smax((r - prof(y, BP) - lobe - .004 * np.exp(-((np.minimum(np.abs(y - 1.372), np.abs(y - 1.522))) / .006) ** 2)) * .66, np.maximum(y - 1.685, 1.025 - y), .010)
    def cupp(t):
        th, r, y = cq(t['P']); c = sv(t); band = sst(1.385, 1.392, y) * sst(1.510, 1.503, y); c = cut(c, band * scroll(th * .18, y)); g = np.maximum(sst(1.532, 1.538, y) * sst(1.600, 1.592, y), np.maximum(sst(1.112, 1.118, y) * sst(1.176, 1.170, y), np.maximum(sst(1.366, 1.369, y) * sst(1.379, 1.376, y), sst(1.050, 1.045, y)))); c = mix(c, gd(t), g); s = np.hypot(th * .18, y - 1.448) ; c = mix(c, gd(t), sst(.050, .046, s) * (np.abs(th) < 1)); return mix(c, cut(gd(t), np.ones(len(y)) * .9), (np.abs(s - .040) < .0028) * (np.abs(th) < 1) + (np.minimum(np.abs(th * .18), np.abs(y - 1.448)) < .004) * (s < .034) * (np.abs(th) < 1))
    add('cup', cup, (-.25, 1.01 + dy, -.26), (.25, 1.70 + dy, .22), 3400, wC, cupp, h=.0056, res=1.25)
    # two handles, and the medals of the brothers hung between them
    for s, x in (('L', 1), ('R', -1)):
        hc = curve([py(.170 * x, 1.560, -.02), py(.255 * x, 1.625, -.025), py(.315 * x, 1.560, -.025), py(.285 * x, 1.430, -.02), py(.205 * x, 1.300, -.02), py(.215 * x, 1.215, -.015), py(.265 * x, 1.215, -.015)], 34); add('handle' + s, lambda P, c=hc: np.minimum(tube(P, c, [(0, .018), (.3, .024), (.7, .017), (1, .010)]), np.min([ell(P, c[i], (q, q, q)) for i, q in ((9, .034), (22, .026), (33, .022))], 0)), *around(hc, .045), 950, wC, gd, h=.0054)
    MD = [(a, 1.345 + .030 * abs(a) ** 2, r) for a, r in ((-1.15, .036), (-.62, .044), (0, .052), (.62, .044), (1.15, .036))]; MC = []
    for a, y, r in MD: n = A([np.sin(a), 0, np.cos(a) * .9]); q = prof(y, BP) + .028; MC.append((A([np.sin(a) * q, y - r + dy, np.cos(a) * q * .92 - .015]), nrm(n + [0, .10, 0]), r, A([np.sin(a) * (q - .012), 1.515 + dy, np.cos(a) * (q - .012) * .92 - .015])))
    def medals(P):
        d = np.full(len(P), 9.)
        for o, n, r, top in MC:
            q = P - o; z = q @ n; u = nrm(np.cross([0, 1., 0], n)); a = q @ u; b = q @ np.cross(n, u); rr = np.hypot(a, b * (.90 + .1 * (b > 0))); d = np.minimum(d, smax(rr - r - .004 * np.cos(np.arctan2(a, b) * 6), np.abs(z) - .0062 - .005 * sst(r * .62, r * .40, rr) - .0030 * np.exp(-((rr - r + .004) / .005) ** 2), .003)); up = o + A([0, r, 0]); ln = np.linalg.norm(top - up); v = (top - up) / ln; w = (P - up) @ v; k = np.linalg.norm(P - up - np.clip(w, 0, ln)[:, None] * v, axis=1) - .0066 - .0030 * np.cos(w * 290); d = np.minimum(d, k)
        return d
    lo, hi = around([m[0] for m in MC] + [m[3] for m in MC], .07); add('medals', medals, lo, hi, 1500, wC, lambda t: (lambda i: mix(gd(t), sv(t), np.isin(i, (1, 3)) * 1.))(np.argmin([np.linalg.norm((t['P'] - m[0]) * [1, .55, 1], axis=1) for m in MC], 0)), h=.0044, res=1.3)
    # ------------------------------------------------------------ shells for shoulders
    for s, x in (('L', 1), ('R', -1)):
        Sh = J['shoulder'] * [x, 1, 1]; c0 = Sh + A([.055 * x, -.005, 0]); n = nrm(A([.80 * x, .75, .12])); up = nrm(A([-.75 * x, .80, 0]) - n * (n @ A([-.75 * x, .80, 0]))); sd = np.cross(up, n)
        def sq(P, c0=c0, n=n, up=up, sd=sd): q = P - c0; a, b, z = q @ sd, q @ up + .115, q @ n; an = np.arctan2(a, -b + .24); rr = np.hypot(a, b - .24); return a, b, z, np.arctan2(a, .24 - b), rr
        def shell(P, sq=sq): a, b, z, an, rr = sq(P); R = .252 * (1 - .16 * (np.abs(an) / .85) ** 2.2) + .007 * np.cos(an * 22); dome = .085 - 2.6 * (a * a + (b - .10) ** 2) + .0062 * np.cos(an * 22) * sst(.04, .12, rr); return smax((np.abs(z - dome) - .0085) * .7, np.maximum(rr - R, (np.abs(an) - .95) * np.maximum(rr, .03)), .005)
        def shellp(t, sq=sq): a, b, z, an, rr = sq(t['P']); c = cut(sv(t), .7 * sst(-.5, -.95, np.cos(an * 22)) * sst(.04, .12, rr)); return mix(c, gd(t), np.maximum(sst(.060, .052, rr), sst(-.026, -.020, rr - .252 * (1 - .16 * (np.abs(an) / .85) ** 2.2))))
        lo, hi = c0 - .24, c0 + .24; add('shell' + s, shell, lo, hi, 1700, Wt(**{'UpperArm_' + s: .75, 'Chest': .25}), shellp, h=.0058, res=1.1)
    # ------------------------------------------------------------ the sun from the altar, with a crystal at its middle
    wc = J['chest'] + A([0, .095, -.265]); NR = 24
    def wq(P): q = P - wc; return np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], q[:, 1]), q[:, 2]
    def sun(P):
        r, a, z = wq(P); u = a / (2 * pi) * NR; i = np.round(u); wavy = (i % 2 == 0); s = (u - i) * 2 * pi / NR * np.maximum(r, .1); L_ = np.where(wavy, .475, np.where(i % 4 == 1, .535, .505)); v = np.clip((r - .15) / (L_ - .15), 0, 1.2); s = np.where(wavy, s + .011 * np.sin(v * 15) * sst(0, .3, v), s); w = np.where(wavy, .0195, .0225) * np.clip(1 - v, 0, 1) ** .75 + .0035
        ray = smax(smax(np.abs(s) - w, np.abs(z) - .0115 + .25 * np.abs(s), .003), np.maximum(r - L_, .13 - r), .004) * .8; rg = np.hypot(r - .300, z) - .0125; rg = np.minimum(rg, np.hypot(r - .300, 0) * 0 + smax(np.abs(r - .172) - .030, np.abs(z) - .019 + .010 * np.abs(np.cos(a * 12)), .005)); gm = np.hypot(np.hypot((((a / (2 * pi) * 12) % 1) - .5) * 2 * pi / 12 * r, r - .172), (np.abs(z) - .016) * 1.1) - .0165; gl = np.sqrt((r / .140) ** 2 + (z / .040) ** 2); return np.minimum(np.minimum(ray, rg), np.minimum(gm, (gl - 1) * .038))
    def sunp(t):
        r, a, z = wq(t['P']); k = value(t); u = a / (2 * pi) * NR; c = gd(t); c = mix(c, sv(t), (np.round(u) % 2 == 0) * sst(.205, .212, r) * (np.abs(r - .300) > .014)); i = np.floor(a / (2 * pi) * 12) % 2; gm = np.hypot((((a / (2 * pi) * 12) % 1) - .5) * 2 * pi / 12 * r, r - .172) < .0165; c = np.where(gm[:, None], np.where((i == 0)[:, None], tone(k + .12, 'ruby'), tone(k + .12, 'sapphire')), c); cr = np.hypot(t['P'][:, 0] - wc[0], t['P'][:, 1] - wc[1]); gl = r < .137; y = np.cos(a) * r; x = np.sin(a) * r; cross = np.maximum((np.abs(x) < .014) * (np.abs(y) < .085), (np.abs(y - .018) < .014) * (np.abs(x) < .060)); g = mix(tone(k + .22 + .10 * np.cos(a * 16) * sst(.03, .10, r), 'ice'), gd(t), cross * 1.); return np.where(gl[:, None], g, c)
    add('altarsun', sun, wc - [.56, .56, .05], wc + [.56, .56, .05], 6200, Wt(Wheel=1), sunp, h=.0058, res=1.05)
    add('sunaxle', lambda P: cap(P, wc, wc + [0, 0, .14], .030, .030), wc - [.05, .05, .02], wc + [.05, .05, .18], 160, wC, sv, h=.007)
    # ------------------------------------------------------------ the dish with a face
    Hq = lambda x, y, z: HC + A([x, y, z]) * hk; dn = nrm(A([0, .60, .80])); du = nrm(A([0, .80, -.60])); dc = Hq(0, .035, .125)
    def dq(P): q = (P - dc) / hk; a, b, z = q[:, 0], q @ du, q @ dn; return a, b, z, np.hypot(a, b), np.arctan2(a, b)
    G = lambda x, s: np.exp(-(x / s) ** 2)
    eye = lambda x, b: np.hypot((x - .050) * .90 + (b - .020) * .42, (b - .020) * 1.55 - (x - .050) * .62)
    def relief(a, b, r, th):
        x = np.abs(a); d = .034 * sst(.140, .02, r); d = d + .024 * G(b - .034 - .62 * x + 4.5 * np.maximum(x - .055, 0) ** 1.3, .012) * sst(.112, .085, x); d = d + .030 * G(x, .011 + .10 * np.maximum(.028 - b, 0) ** 1.0) * sst(-.046, -.030, b) * sst(.066, .045, b); d = d - .032 * G(eye(x, b), .021); d = d + .016 * G(np.hypot(x - .066, b + .036), .024)
        mo = b + .072 - .22 * x - 2.5 * x * x; d = d - .024 * sst(.019, .011, np.abs(mo)) * sst(.088, .072, x) + .012 * G(mo - .027, .009) * sst(.098, .075, x) + .012 * G(mo + .027, .009) * sst(.085, .06, x); return d + .011 * np.abs(np.cos(th * 12)) ** .8 * sst(.138, .146, r) * sst(.172, .164, r)
    def dish(P): a, b, z, r, th = dq(P); R = .236 + .007 * np.cos(th * 16); base = -.030 + .024 * sst(.145, .205, r) + relief(a, b, r, th) + .008 * G(r - R + .010, .007); return smax((np.abs(z - base) - .0085) * .60, r - R, .005) * hk
    def dishp(t):
        a, b, z, r, th = dq(t['P']); x = np.abs(a); k = value(t); c = sv(t); fr = (t['N'] @ dn) > -.1; c = cut(c, sst(.176, .180, r) * sst(.220, .216, r) * scroll(th * .2, r, .9)); c = mix(c, gd(t), np.maximum(sst(.222, .226, r), sst(.134, .140, r) * sst(.176, .172, r) * (np.cos(th * 12) ** 2 > .12))); e = eye(x, b); c = mix(c, tone(k * .25, 'jet'), sst(.0225, .0190, e) * fr); mo = b + .072 - .22 * x - 2.5 * x * x; tooth = .0165 - .0125 * np.abs(((a / .0235) % 1) - .5) * 2; c = mix(c, tone(k * .25, 'jet'), sst(.0165, .0140, np.abs(mo)) * sst(.083, .076, x) * fr); gape = sst(.0010, -.0010, np.abs(mo) - .0125 + np.where((a / .0235) % 1 < 2, .011 * (1 - np.abs(((a / .0235 + (mo > 0) * .5) % 1) - .5) * 2), 0)) * sst(.078, .072, x); c = mix(c, glow(tone(.62 + .2 * (1 - x / .08), 'ember'), 1.), gape * fr); c = mix(c, glow(tone(.82 - 16 * np.maximum(e - .004, 0), 'ember'), 1.), sst(.0150, .0125, e) * fr)
        for bx, by, sz, run_ in ((-.034, .112, 1.2, .050), (.008, .128, 1.5, .078), (.046, .108, 1.1, .038)):
            X, y = a - bx + .0015 * np.sin(b * 160), by - b; dr = np.minimum(np.hypot(X, y) - .0105 * sz, np.minimum(np.maximum(np.abs(X) - .0042 * sz, np.maximum(-y, y - run_)), np.hypot(X, y - run_) - .0062 * sz)); c = mix(c, tone(.16 + .42 * k, 'ruby'), sst(.0012, -.0008, dr) * fr)
        return c
    add('facedish', dish, dc - .27 * hk, dc + .27 * hk, 3300, wH, dishp, h=.0048, res=1.9)
    turned('silverneck', (py(0, 1.655, -.035), Hq(0, .005, .020)), [(-.05, .050), (.10, .050), (.20, .030), (.45, .044), (.60, .028), (.85, .040), (1., .075)], Wt(Neck=.6, Head=.4), 480, gold=((.45, .10),))
    # ------------------------------------------------------------ the branched candlestick, leaning back so that it stands when he stoops
    cu = nrm(A([0, .80, -.60])); cf = np.cross(A([1., 0, 0]), cu); co = Hq(0, .045, .070) - dn * .038 * hk; CQ = lambda x, y, z=0.: co + (A([x, 0, 0]) + cu * y + cf * z) * hk; TIP = [(0, .36), (.135, .315), (-.135, .315), (.262, .235), (-.262, .235)]
    SP = [(-.02, .060), (.04, .058), (.08, .030), (.16, .024), (.21, .046), (.25, .046), (.30, .022), (.52, .019), (.60, .040), (.66, .020), (.90, .022), (1.0, .030)]; ST = Limb(CQ(0, 0), CQ(0, .36))
    AR = [curve([CQ(0, .225), CQ(.06 * s, .165), CQ(.125 * s, .190), CQ(.135 * s, .250), CQ(.135 * s, .315)], 20) for s in (1, -1)] + [curve([CQ(0, .150), CQ(.10 * s, .075), CQ(.215 * s, .080), CQ(.262 * s, .150), CQ(.262 * s, .235)], 24) for s in (1, -1)]
    def cand(P):
        t, r, th = ST(P); d = smax(r - prof(t, SP) * hk, np.maximum(-.05 - t, t - 1.0) * ST.L, .005) * .7
        for c in AR: d = np.minimum(d, tube(P, c, [(0, .0130), (.5, .0150), (1, .0125)])); d = np.minimum(d, ell(P, c[len(c) // 2], (.022, .022, .022)))
        for x, y in TIP: q = P - CQ(x, y); h_ = q @ cu; r = np.linalg.norm(q - h_[:, None] * cu, axis=1); d = np.minimum(d, smax(np.abs(h_ - .9 * r ** 1.6 - .002) - .0065, r - .048 - .003 * np.cos(h_ * 0), .004)); d = np.minimum(d, smax(r - .026, np.abs(h_ - .018) - .020, .005))
        return d
    tips = np.array([CQ(*q) for q in TIP]); lo, hi = around(np.concatenate([tips, [CQ(0, -.05)], *AR]), .07)
    add('candlestick', cand, lo, hi, 3400, wH, lambda t: mix(sv(t), gd(t), np.maximum(sst(.050, .046, np.linalg.norm(t['P'] - ST.at(.23), axis=1)), np.max([sst(.055, .050, np.linalg.norm(t['P'] - q, axis=1)) * sst(.006, .012, (t['P'] - q) @ cu) for q in tips] + [sst(.030, .026, np.linalg.norm(t['P'] - c[len(c) // 2], axis=1)) for c in AR], 0))), h=.0050, res=1.15)
    HT = [.155, .110, .135, .090, .120]
    def near(P): i = cKDTree(tips + cu * .08).query(P)[1]; q = P - tips[i]; h_ = q @ cu; v = q - h_[:, None] * cu; return i, h_, np.linalg.norm(v, axis=1), np.arctan2(v @ cf, v[:, 0]), A(HT)[i]
    def candles(P): i, y, r, a, l = near(P); drip = .0055 * np.clip(np.sin(a * 3 + i * 2.1) + .3, 0, 1) * sst(l * .25 * (1 + .6 * np.sin(a * 2 + i)), l * .85, y); return smax(r - .0195 - drip, np.maximum(.01 - y, y - l + .006 * np.cos(a + i)), .006)
    add('candles', candles, lo, hi + [0, .16, .0] - [0, 0, .10] + [0, 0, .10], 1000, wH, lambda t: (lambda i, y, r, a, l: mix(tone(value(t) + .02 + .25 * sst(l * .5, l, y), 'wax'), glow(tone(.80 + 0 * y, 'wax'), .5), sst(l * .72, l, y)))(*near(t['P'])), h=.0046)
    def flames(P): i, y, r, a, l = near(P); v = (y - l + .004) / .085; return (r - prof(v, [(-.05, .003), (.08, .012), (.30, .0195), (.55, .0145), (.85, .005), (1., .0008)]) * (1 + .1 * np.sin(v * 9 + i))) * .7 + .4 * np.maximum(np.maximum(-v, v - 1), 0) * .085
    add('flames', flames, lo - [0, 0, .14], hi + [0, .24, .0], 620, wH, lambda t: (lambda i, y, r, a, l: glow(tone(np.clip(.98 - .55 * (y - l) / .085, .35, 1.), 'ember'), 1.))(*near(t['P'])), h=.0040)
    # ------------------------------------------------------------ the altar cloth round his waist, its four corners hanging, a fringe of gold
    top = 1.070 + dy
    def sk(P):   # a tongue before, a wide piece behind, and room at both sides for his legs, because nothing on him bends
        th, r = sec(P, .92); y = P[:, 1]; a = np.abs(th); v = np.clip((top - y) / .48, 0, 1.2); bk = .655 + dy * .8 - .13 * np.maximum(np.cos(th * 2), 0) ** 1.6 * (a > 1.5) - .05 * sst(1.9, 1.35, a) * (a > 1.3); return th, r, y, np.maximum(np.maximum(np.minimum(y - .545 - dy * .7 - .55 * np.maximum(a * r, 0), (.50 - a) * r), np.minimum(y - bk, (a - 1.32) * r)), y - .985 - dy), v
    def cloth_(P): th, r, y, e, v = sk(P); R = prof(v, [(0, .098), (.06, .120), (.17, .195), (.6, .228), (1.1, .262)]) + .020 * v ** .7 * np.cos(th * 8 + .8 * np.sin(th * 2)) + .006 * v * np.cos(th * 19); return smax(np.abs(r - R) * .68 - .0105, np.maximum(y - top, -e * .9), .006)
    def clothp(t): th, r, y, e, v = sk(t['P']); k = value(t); dm = .10 * sst(-.1, .3, np.sin(th * 14 + 2 * np.sin(y * 40)) * np.sin(y * 48 + 2 * np.sin(th * 7))); c = tone(k - .04 + dm, 'altar cloth'); b = sst(.036, .038, e) * sst(.062, .060, e); c = mix(c, tone(k + .08 + .12 * np.sin(th * 46 + e * 160), 'church gold'), b); b2 = sst(.072, .074, e) * sst(.080, .078, e); c = mix(c, tone(k + .08, 'church gold'), b2); fr = sst(.031, .028, e); c = mix(c, tone(k + .22 * np.sin(th * 120), 'church gold'), fr); cr = np.minimum(np.abs(th), np.abs(np.abs(th) - pi)) * r; z = y - np.where(np.abs(th) < 1, .735, .700) - dy * .7; kr = np.maximum((cr < .010) * (np.abs(z) < .050), (np.abs(z - .012) < .010) * (cr < .034)); return mix(c, tone(k + .12, 'church gold'), kr * 1.)
    add('altarcloth', cloth_, (-.31, .48 + dy * .6, -.30), (.31, top + .03, .30), 2900, wSk, clothp, h=.0060, res=1.15)
    # the silver of some table pushed in at the waist, and ropes of pearls round it
    CU = []; rnd = np.random.default_rng(4)
    for i in range(11): a = 2 * pi * i / 11 + .18; l = .205 + .07 * rnd.random(); b = A([np.sin(a) * .092, 1.030 + dy, np.cos(a) * .086]); e = b + A([np.sin(a) * (.125 + .03 * rnd.random()), l * .95, np.cos(a) * .120]); CU.append((Limb(b, e, tuple(nrm(A([np.sin(a), 0, np.cos(a)])))), i % 3))
    def cutl(P, which=False):
        D = []
        for L, kind in CU:
            q = P - L.a; y = q @ L.y / L.L; u, v = q @ L.x, q @ L.z; out = np.where(np.abs(L.x @ nrm(L.a * [1, 0, 1])) > .7, 1, 0); n, s = (u, v) if out else (v, u); hd = np.hypot(u, v) - .0085 - .002 * np.sin(y * 20)
            if kind == 0: top_ = (np.sqrt(((y - .88) * L.L / .046) ** 2 + (s / .030) ** 2 + ((n - .6 * s * s * 9) / .012) ** 2) - 1) * .012   # a spoon
            elif kind == 1: top_ = smax(smax(np.abs(n) - .0050, np.abs(s - .006 * np.sin(y * 3)) - .0180 * sst(1.16, .92, y), .003), np.maximum(.58 - y, y - 1.14) * L.L, .003)   # a knife
            else: top_ = np.minimum(np.min([cap(np.stack([s, (y - .80) * L.L, n], 1), (o, 0, 0), (o, .085, .006), .0062, .0034) for o in (-.020, 0, .020)], 0), smax(np.abs((y - .78) * L.L) - .012, np.maximum(np.abs(s) - .026, np.abs(n) - .006), .004))   # a fork
            D.append(np.minimum(smax(hd, np.maximum(-y, y - .84) * L.L, .004), top_))
        D = np.stack(D); return (D.argmin(0) if which else D.min(0))
    lo, hi = around([L.at(0) for L, _ in CU] + [L.at(1.16) for L, _ in CU], .05); add('tablesilver', cutl, lo, hi, 3100, pick(K, ['cup'])[0]['w'] if False else Wt(Hips=1), lambda t: mix(sv(t), gd(t), np.isin(cutl(t['P'], True), (2, 5, 8, 10)) * 1.), h=.0048, res=1.05)
    pr = []
    for y0, r0, amp, ph in ((1.052, .122, .010, 0), (1.035, .130, .030, 1.2)): pr += [A([np.sin(a) * r0, y0 + dy - amp * (1 + np.cos(a * 2 + ph)) * .5, np.cos(a) * r0 * .92]) for a in np.arange(0, 2 * pi, .0235 / r0)]
    lp = girdle(lambda P: cloth_(P), [(-.42, 1.035 + dy, .016), (-.30, .945 + dy, .016), (0, .880 + dy, .016), (.30, .945 + dy, .016), (.42, 1.035 + dy, .016)], .016, n=90); ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(lp, axis=0), axis=1))]); pr += [A([np.interp(s, ln, lp[:, i]) for i in range(3)]) for s in np.arange(0, ln[-1], .0235)]; pr = np.array(pr); tr = cKDTree(pr)
    lo, hi = around(pr, .03); add('pearls', lambda P: tr.query(P)[0] - .0128, lo, hi, 2900, wSk, lambda t: tone(value(t) + .10, 'pearl'), h=.0050, res=.9)
    # ------------------------------------------------------------ balusters for limbs, a cup turned over for a foot
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr_, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]
        turned('armU' + s, (Sh, El), [(-.10, .048), (.06, .050), (.12, .030), (.18, .044), (.24, .030), (.42, .056), (.56, .050), (.74, .026), (.80, .040), (.86, .026), (.95, .044), (1.04, .046)], Wt(**{'UpperArm_' + s: 1}), 820, gold=((.18, .05), (.80, .05), (1.0, .08)), flute=8, lo_=-.12, hi_=1.05)
        turned('armF' + s, (El, Wr_), [(-.08, .040), (.03, .050), (.10, .032), (.17, .042), (.23, .028), (.50, .036), (.66, .052), (.78, .046), (.88, .026), (.93, .036), (1.03, .036)], Wt(**{'Forearm_' + s: 1}), 820, gold=((.17, .05), (.93, .05)), flute=8, lo_=-.09, hi_=1.03)
        turned('legT' + s, (Th + A([0, .05, 0]), Kn), [(-.05, .034), (.10, .042), (.30, .050), (.48, .048), (.62, .030), (.68, .046), (.74, .046), (.80, .030), (.90, .046), (1.02, .050)], Wt(**{'Thigh_' + s: 1}), 820, gold=((.71, .055), (1.0, .09)), flute=8)
        turned('legS' + s, (Kn, An), [(-.05, .044), (.05, .052), (.13, .030), (.20, .046), (.27, .030), (.46, .060), (.60, .052), (.80, .026), (.87, .040), (.94, .026), (1.04, .044)], Wt(**{'Shin_' + s: 1}), 900, gold=((.20, .05), (.87, .05)), flute=8)
    fo = A([J['ankle'][0], 0, J['ankle'][2] + .030])
    def gob(P): q = P - fo; y = q[:, 1]; r, th = np.hypot(q[:, 0], q[:, 2] / 1.18), np.arctan2(q[:, 0], q[:, 2]); return smax((r - prof(y, [(0, .112), (.012, .116), (.024, .104), (.050, .078), (.085, .060), (.110, .044), (.130, .050), (.150, .036)]) - .0055 * np.abs(np.cos(th * 5)) ** .8 * sst(.022, .034, y) * sst(.100, .080, y)) * .66, np.maximum(-y, y - .150), .006)
    add('gobletfoot', gob, fo - [.14, .01, .16], fo + [.14, .17, .16], 1100, Wt(Foot_L=1), lambda t: mix(sv(t), gd(t), np.maximum(sst(.024, .020, t['P'][:, 1]), sst(.112, .116, t['P'][:, 1]))), h=.0054)
    return K
