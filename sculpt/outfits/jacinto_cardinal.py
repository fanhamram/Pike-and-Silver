"""Jacinto as a cardinal at war. Richelieu was made a cardinal in September 1622, and a few years later he walked the sea wall at La Rochelle with a breastplate over his red robes:
that is the picture this is after. Scarlet watered silk, a cape with an ermine border, a surplice of white lace over the red cassock, gloves, a gold cross on a chain, black armor with
bands of gold, and the wide red hat with its cords and rows of tassels, which a pope puts on a new cardinal's head once and which then hangs over his tomb. He wears it to fight in."""
from outfit import *
RAMPS.update({'scarlet': ['24040f', '560717', '940e20', 'c81a2a', 'ea3a3c', 'ff8074', 'ffd6cc'], 'scarlet glove': ['20040c', '4a0814', '84101e', 'b62028', 'dc4438', 'f68a6c', 'ffdcc8'], 'gold thread': ['7a4814', 'b87e20', 'e8b03c', 'f6c858', 'ffe58c', 'fff6c8', 'ffffff'], 'ermine': ['6a6684', 'a09cb2', 'cfcbd6', 'ece8ea', 'faf7f2', 'ffffff', 'ffffff'], 'grizzle': ['0c0a10', '1e1a20', '3a3438', '5e565a', '8c8488', 'c2bcbe', 'f2eeee']})
MATERIAL.update({'gold thread': 'damask', 'scarlet': 'felt', 'scarlet glove': 'leather', 'ermine': 'felt', 'grizzle': 'hair'})

def build():
    K = dress('jacinto'); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py; gold = K.metal('gold')
    dye(K, ['cloak', 'mantle', 'hood'], cappa='scarlet', verde='gold thread'); dye(K, ['scapular'], habit='scarlet', verde='gold thread'); dye(K, ['trunk'], habit='scarlet'); dye(K, ['cuff?', 'hand?'], boot='scarlet glove'); dye(K, ['boot?', 'belt', 'spur?'], boot='jet'); dye(K, ['buckle', 'spur?', 'plate'], steel='gold'); dye(K, ['beads'], walnut='scarlet glove', steel='gold', verde='gold thread'); dye(K, ['hose?'], cappa='scarlet')
    red = lambda k: tone(k, 'scarlet')
    def moire(t, c): P = t['P']; n = .7 * noise(P * [1, .30, 1], 8) + .3 * noise(P * [1, .25, 1], 21); w = np.abs(np.sin(34 * n)) ** 3; return c * (.97 + .16 * w)[:, None]   # the water marks of the silk
    over(K, ['cloak', 'hood', 'mantle', 'scapular'], moire)
    def lace(u, v):   # how much of it is thread. u along its edge, v up from the edge, in metres
        a, b = u * 2 * pi / .040, v * 2 * pi / .034; ro = np.hypot(((u / .046) % 1 - .5) * .046, v - .034); net = np.abs(np.sin(a * 1.5 + b) * np.sin(a * 1.5 - b)); fl = np.minimum(np.abs(ro - .0150), ro - .0045); an = np.arctan2(v - .034, ((u / .046) % 1 - .5)); thread = np.maximum(sst(.42, .22, net), np.maximum(sst(.0040, .0022, fl), sst(.35, .6, np.abs(np.cos(an * 3))) * (ro < .0145))); return np.maximum(thread, np.maximum(sst(.004, .002, np.abs(v - .0035)), sst(.0045, .0025, np.abs(v - .064))))
    # ------------------------------------------------------------ the surplice: white to above the knee with a deep border of lace, and the red cassock shows through it and under it
    sk = inner(K, 'skirt', 'sk'); Y0 = .615
    def edge(P): th, r, y, v, e = sk(P); return y - Y0 + .010 * np.abs(np.cos(th * r / .046 * pi)), th * r, v, e, r
    slim(K, ['skirt'], lambda P: -.0060 * sst(-.002, .004, edge(P)[0]))
    def rochet(t, c): h, u, v, e, r = edge(t['P']); k = value(t); n = t['N']; P = t['P']; inn = (n[:, 0] * P[:, 0] + n[:, 2] * P[:, 2]) < -.02 * r; w = np.where(h > .12, 1, lace(u, np.where(h > .066, h - .058, h))) * (h > 0) * ~inn; w = np.where((h > .066) & (h < .075), 1, w) * ~inn; low = sst(.030, .0, np.abs(P[:, 1] - .40)); return mix(red(k - .10 - .14 * inn - .10 * np.exp(-(np.minimum(h, 0) / .03) ** 2) * (h < 0)), tone(k + .10, 'habit'), w)
    over(K, ['skirt'], rochet)
    for p in pick(K, ['sleeve?']):
        bell, rim = p['paint'].__defaults__[0], dict(zip(p['paint'].__code__.co_freevars, p['paint'].__closure__))['rim'].cell_contents
        def sl(t, c, bell=bell, rim=rim): e, t2, u, an = bell(t['P']); h = (rim(u) - t2) * .30; inn = (t2 > .10) * (e < -.0045); k = value(t); w = lace(an * .13, h); on = (h < .066) * ~inn; return np.where(inn[:, None], red(k - .2), mix(c, mix(red(k - .12), tone(k + .08, 'habit'), w), on))
        over(K, [p['name']], sl)
    # ------------------------------------------------------------ the cape's border of ermine
    reach, gap = inner(K, 'mantle', 'reach'), inner(K, 'mantle', 'gap')
    def bd(P): e, a = reach(P); return np.minimum((1 - e) * .27, gap(P)), a, e
    slim(K, ['mantle'], lambda P: -(.0070 + .016 * np.clip(noise(P, 60) - .25, 0, 1)) * sst(.058, .046, bd(P)[0]))
    def ermine(t, c):
        m, a, e = bd(t['P']); P = t['P']; f = pelt(K, t, 'ermine', .16); g = gap(P); s = np.where(g < (1 - e) * .27, P[:, 1] * 1.25 + .02, a * .36); i = np.round(s / .060); x, y = s - i * .060, m - .028 + .010 * np.where(i % 2 > 0, 1, -1); tail = sst(.0015, -.0015, np.hypot(x, (y - .003) * .42) - .0062 * sst(-.018, .012, -y + .004)); return mix(mix(c, c * .55, .7 * np.exp(-((m - .057) / .006) ** 2)), mix(f, tone(.02 + .2 * value(t), 'jet'), tail), sst(.054, .050, m))
    over(K, ['mantle'], ermine)
    # ------------------------------------------------------------ bands of gold down his black breastplate
    def etched(t, c):
        P = t['P']; th = np.arctan2(P[:, 0], P[:, 2] / .8); y = P[:, 1] - dy; k = value(t); o = c * 0; on = np.zeros(len(P))
        for m in (-.62, .62, 2.2, -2.2, pi): d = ((th - m + pi) % (2 * pi) - pi) * .22 * (1 if abs(m) > 3 else prof(y, [(1.05, .8), (1.35, 1.1), (1.5, .8)])); b = np.abs(d); q = (y / .058) % 1 - .5; sc = np.hypot(d / .019, q * 1.5); v = np.maximum(sst(.0038, .0024, np.abs(b - .0250)), np.maximum(sst(.20, .12, np.abs(sc - .55)), sst(.22, .15, np.hypot(d / .019, q * 1.5 - .0)))) * (b < .0285); on = np.maximum(on, v)
        return mix(c, gold(t), on * (y > 1.09) * (y < 1.50))
    over(K, ['plate'], etched)
    # ------------------------------------------------------------ the gold cross on its chain
    fs = [p['f'] for p in pick(K, ['plate', 'collar', 'mantle'])]; zz = np.linspace(.42, 0, 420)
    def front(x, y, out=0.): P = np.stack([0 * zz + x, 0 * zz + y, zz], 1); return A([x, y, zz[int(np.argmax(np.min([f(P) for f in fs], 0) < 0))] + out])
    wT = Wt(Chest=1); C0 = front(0, 1.265 + dy, .014); gem = [(0, 0), (0, .050), (0, -.066), (.040, 0), (-.040, 0)]
    def cq(P): q = P - C0; return q[:, 0], q[:, 1], q[:, 2] + .25 * (q[:, 1]) * 0
    def cr(P):
        x, y, z = cq(P); X = np.abs(x); w = lambda s: .0125 + .0105 * sst(.022, .056, s); d = np.minimum(np.maximum(X - w(np.abs(y) - .012 * (y < 0)), np.maximum(y - .066, -.084 - y)), np.maximum(np.abs(y) - w(X), X - .056)); d = smax(d, np.abs(z) - .0085, .003); return np.minimum(d, np.min([ell(P - C0, (a, b, .008), (.0088, .0088, .0065)) for a, b in gem], 0))
    def crp(t): x, y, z = cq(t['P']); g = np.min([np.hypot(x - a, y - b) for a, b in gem], 0); c = mix(gold(t), tone(value(t) + .05, 'violet') * [1.1, .9, 1.4], sst(.0092, .0080, g) * (z > .004)); return c
    add('pectoral', cr, C0 - [.075, .10, .03], C0 + [.075, .085, .035], 420, wT, crp, h=.0034, res=1.4)
    for s, x in (('L', 1), ('R', -1)):
        pts = curve([front(x * a, y + dy, .006) for a, y in ((.004, 1.335), (.035, 1.368), (.070, 1.400), (.100, 1.440))], 15); seg = [(pts[i], pts[i + 1]) for i in range(14)]
        lo, hi = around(pts, .02); add('chain' + s, lambda P, seg=seg: np.min([ring(P, (a + b) / 2, nrm(np.cross(b - a, A([0, 0, 1.]) if i % 2 else A([.3, 1., .2]))), .0085, .0032) for i, (a, b) in enumerate(seg)], 0), lo, hi, 380, wT, gold, h=.0036, res=.9)
    # ------------------------------------------------------------ the hat: low, round, with a brim as wide as his shoulders
    RHt = turnm(.02, -.06, .03); HO = H(0, .088, -.022); hl = lambda P: (P - HO) @ RHt / hk; at = lambda p: HO + (A(p) @ np.linalg.inv(RHt)) * hk; BR = .350
    def hq(P): q = hl(P); return q, np.arctan2(q[:, 0], q[:, 2]), np.hypot(q[:, 0], q[:, 2]), q[:, 1]
    def hat(P): q, th, r, y = hq(P); R = BR + .006 * np.sin(th * 3 + 1); by = .016 - .046 * sst(.15, BR, r) ** 1.4 - .014 * np.cos(2 * th) * sst(.16, BR, r) * -1 + .006 * np.sin(th * 4) * sst(.2, BR, r); d = smax((np.abs(y - by) - .0095 - .0060 * np.exp(-((r - R + .012) / .010) ** 2)) * .85, np.maximum(r - R, .09 - r), .012); cr_ = smax(r - prof(y, [(-.02, .156), (.05, .154), (.10, .146), (.15, .120)]), np.maximum(y - .112 - .012 * np.cos(r * 12), -.02 - y), .030); return blend(.016, d, cr_) * hk * .9
    def hatp(t): q, th, r, y = hq(t['P']); k = value(t) - .07; c = red(k + .025 * np.sin(r * 150)); c = mix(c, red(k - .24), .8 * (t['N'] @ np.linalg.inv(RHt)[1] * 1 < -.2)); b = sst(.0075, .0055, np.abs(np.abs(y - .034) - .0135)) * (r < .168) * (r > .12); c = dark(mix(c, gold(t), b), b, .3); return mix(c, gold(t), sst(.0055, .0040, np.abs(r - BR + .018)) * (y < .05))
    add('galero', hat, HO - .42 * hk, HO + .42 * hk, 1900, Wt(Head=1), hatp, h=(.0066, .0052, .0066), res=1.15, stuff={'scarlet': 'felt'})
    # its cords, down both sides of his face and over the collar, and the tassels on his chest, one, two, three
    hd = lambda P: sst(HC[1] - .17 * hk, HC[1] - .04 * hk, P[:, 1]); nk = lambda P: sst(1.48 + dy, 1.58 + dy, P[:, 1]); wC = Wt(Head=hd, Neck=lambda P: nk(P) * (1 - hd(P)), Chest=lambda P: (1 - nk(P)) * (1 - hd(P)) + 1e-3)
    def tas(P, p, l=.062, r=.0195):
        q = P - p; y = -q[:, 1]; a = np.arctan2(q[:, 0], q[:, 2]); ro = np.hypot(q[:, 0], q[:, 2]); return np.minimum(ell(q, (0, -.006, 0), (.0150, .0135, .0150)), smax(ro - prof(y, [(.010, .0100), (.020, .0150), (l, r)]) - .0016 * np.sin(a * 9), np.maximum(y - l, .008 - y), .004))
    for s, x in (('L', 1), ('R', -1)):
        T0 = front(x * .120, 1.392 + dy, .014); rows = [[0.], [-.026, .026], [-.050, 0., .050]]; TS = [[front(x * .120 + o, 1.372 + dy - .078 * j, .020) for o in r] for j, r in enumerate(rows)]
        cord = curve([at((x * .150, .020, .030)), H(x * .138, -.020, .060), H(x * .112, -.120, .085), front(x * .088, 1.515 + dy, .012), front(x * .108, 1.450 + dy, .012), T0], 60); segs = [(T0, TS[0][0])] + [(a, b) for j in (0, 1) for a in TS[j] for b in TS[j + 1] if abs(a[0] - b[0]) < .034]; fl = [p for r in TS for p in r]
        def f(P, cord=cord, segs=segs, fl=fl, T0=T0): d = tube(P, cord, [(0, .0085), (1, .0085)]); return np.min([d, ell(P, T0, (.017, .015, .015))] + [cap(P, a + [0, 0, -.004], b + [0, 0, -.004], .0052) for a, b in segs] + [tas(P, p) for p in fl], 0)
        def paint(t, fl=fl, cord=cord):
            P = t['P']; k = value(t) + .05; i = np.argmin([np.abs(P - p) @ A([1, .25, .6]) for p in fl], 0); q = P - A(fl)[i]; y = -q[:, 1]; a = np.arctan2(q[:, 0], q[:, 2]); near = (np.hypot(q[:, 0], q[:, 2]) < .026) * (y > -.022) * (y < .07); c = red(k + .10 * np.sin((P[:, 1] + P[:, 0] * x) * 420) * ~near + near * .09 * np.sin(a * 9)); return mix(c, gold(t), near * (y > -.002) * (y < .0125))
        lo, hi = around(np.vstack([cord, A(fl) - [0, .065, 0]]), .035); add('cord' + s, f, lo, hi, 1150, wC, paint, h=.0042, res=1.2)
    # ------------------------------------------------------------ a moustache turned up at its ends, and a pointed beard under his lip
    cm, sm = inner(K, 'hair', 'cm'), inner(K, 'hair', 'sm'); ms = curve([(-4.3, -2.7, 4.6), (-3.1, -3.75, 5.6), (-1.5, -3.55, 6.9), (0, -3.15, 7.2), (1.5, -3.55, 6.9), (3.1, -3.75, 5.6), (4.3, -2.7, 4.6)], 40)
    def bq(P): q = cm(P); return q, tube(q, ms, [(0, .12), (.15, .36), (.36, .62), (.5, .40), (.64, .62), (.85, .36), (1, .12)]) - .07 * np.sin(q[:, 0] * 7 + q[:, 1] * 4), np.minimum(cap(q, (0, -6.5, 6.5), (0, -9.2, 6.3), .55, 1.45), cap(q, (0, -9.2, 6.3), (0, -13.2, 6.5), 1.45, .22)) - .10 * np.sin(q[:, 0] * 8 + .8 * np.sin(q[:, 1]))
    add('beard', lambda P: np.minimum(*bq(P)[1:]) * sm * .9, H(-.075, -.20, .0), H(.075, -.01, .14), 620, Wt(Head=1), lambda t: (lambda q: tone(value(t) - .22 + .14 * np.sin(q[:, 0] * 13 + q[:, 1] * 2) + .07 * np.sin(q[:, 0] * 31) + .22 * sst(-10.5, -13, q[:, 1]), 'grizzle'))(cm(t['P'])), h=.0032, res=1.5)
    return K
