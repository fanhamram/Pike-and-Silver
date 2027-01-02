"""Osman as his namesake, Sultan Osman II. He was seventeen when his own janissaries dragged him off the throne and killed him, in May of 1622, the year of this war.
His portraits show the largest turban in the room: white muslin wound over a quilted red cap, with black heron feathers standing up out of jewelled brooches and strings of
pearls between them. Over it all goes a kaftan of cloth of gold, woven with tulips in a net of pointed arches, open in front, lined and edged with sable and long enough to
reach his boots. The sash is a belt of gold plates with rubies, and a dagger stands in it. His mask is gold as well."""
from outfit import *
import osman
from ornament import Pattern, bez
RAMPS['cloth of gold'] = ['2c120c', '6e3a14', 'ac6e1e', 'd9a236', 'f3ca62', 'fde9a6', 'fffce6']; RAMPS['sultan red'] = ['1c0410', '460617', '7a0c20', 'aa1526', 'c92a30', 'dc5040', 'f29070']; RAMPS['black fox'] = ['05040a', '0e0b13', '1c1721', '322833', '504048', '82696c', 'cbb5aa']; RAMPS['ruby'] = ['30020e', '7a0420', 'c40c30', 'f03048', 'ff7878', 'ffc4b8', 'ffffff']; RAMPS['emerald'] = ['02241c', '045038', '088a58', '20c07c', '78eab0', 'd0ffe4', 'ffffff']; RAMPS['muslin'] = ['4a4468', '8a88a8', 'c0c0d0', 'e4e2e6', 'f8f5f0', 'ffffff', 'ffffff']
MATERIAL.update({'cloth of gold': 'damask', 'ruby': 'ice', 'emerald': 'ice', 'muslin': 'linen', 'sultan red': 'damask', 'black fox': 'hair'})

def _tulips(d):   # two rows of tulips, each in an arch of leaves
    def petal(x, y, a, L, w):
        c, s = np.cos(a), np.sin(a); q = np.concatenate([bez((0, 0), (w, L * .25), (w * .8, L * .75), (0, L), n=30), bez((0, L), (-w * .8, L * .75), (-w, L * .25), (0, 0), n=30)]); d.fill([(x + u * c + v * s, y + u * s - v * c) for u, v in q])
    for x, y in ((.5, .5), (0, 0), (0, 1)):
        for s in (-1, 1): d.line(bez((x, y - .5), (x + s * .05, y - .33), (x + s * .47, y - .22), (x + s * .5, y)), .022, .034); d.line(bez((x + s * .5, y), (x + s * .47, y + .22), (x + s * .05, y + .33), (x, y + .5)), .034, .022)
        petal(x, y + .03, 0, .27, .085); petal(x - .015, y + .04, -.50, .25, .060); petal(x + .015, y + .04, .50, .25, .060); d.line(bez((x, y + .0), (x + .01, y + .14), (x - .01, y + .30), n=60), .018, .014)
        for s in (-1, 1): petal(x, y + .26, s * .95, .24, .036)
        for dx, a in ((0, 0), (-.060, -.3), (.060, .3)): d.line(bez((x + dx * .7, y - .03), (x + dx, y - .10), (x + dx * 1.2, y - .15), n=40), .012, .004, on=0)
TULIPS = Pattern(_tulips, True)

def build():
    osman.BALLS = lambda u, v: TULIPS(u, (-v) % 1)
    K = dress('osman', ['hat', 'brass', 'plume', 'sash', 'knot', 'band', 'fur']); J, HC, H, hk, add, Wt, value, dy, metal, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.metal, K.py
    dye(K, ['mask'], iron='gilt', rust='gilt'); dye(K, ['coat', 'tails', 'wide*', 'hang*'], madder='cloth of gold', saffron='sultan red'); dye(K, ['trouser*', 'sleeve*'], sky='sultan red'); dye(K, ['boot*'], saffron='sultan red'); dye(K, ['sabre', 'quiver'], hide2='sultan red'); dye(K, ['bow'], madder='jet')
    gold = metal('gilt'); skirt = pick(K, ['tails'])[0]; swing = skirt['w']; drop(K, ['tails']); slim(K, ['trouser*'], lambda P: .026 + .052 * sst(J['knee'][1] + .12, J['thigh'][1] - .14, P[:, 1]))
    tp = [(.92, .172), (1.02, .160), (1.10, .158), (1.20, .174), (1.30, .194), (1.40, .206), (1.48, .198), (1.54, .156), (1.585, .110)]; open_ = inner(K, 'coat', 'open_')
    def furry(P, a=62): return .0085 * (noise(P * [1, .55, 1], a) - .5) + .0045 * (noise(P * [1, .5, 1], 130) - .5)
    def furp(t): k = value(t); n = .45 * noise(t['P'] * [1, .28, 1], 120) + .55 * noise(t['P'] * [1, .22, 1], 290) - .5; return tone(k - .12 + .38 * n + .12 * sst(-.1, .5, t['cv']), 'black fox')
    # ------------------------------------------------------------ the sable: a collar out to the shoulders and two broad lapels down to the belt
    def base(P): th, r = sec(P, .78); X = side(P); return blend(.045, (r - prof(P[:, 1] - dy, tp)) * .80, cap(X, py(.08, 1.49, -.01), J['shoulder'], .062, .070))
    def collar(P):
        y = P[:, 1] - dy; x = np.abs(P[:, 0]); R = np.hypot(P[:, 0], (P[:, 2] + .015) * 1.1); up = np.sqrt(P[:, 0] ** 2 + ((y - 1.60) * 1.05) ** 2 + (P[:, 2] + .03) ** 2) - .285; lap = np.maximum(x - open_(P[:, 1]) - prof(y, [(1.06, .030), (1.20, .058), (1.36, .100), (1.48, .130)]), -P[:, 2]); e = smin(up, lap, .03); neck = np.maximum(.066 - R, y - 1.66 + .28 * np.maximum(P[:, 2] + .02, 0))
        d = np.abs(base(P) - .026 - .012 * sst(1.50, 1.60, y)) - .020 * np.sqrt(np.clip(1 - np.clip(1 + e / .05, 0, 1) ** 2, .02, 1)); return smax(smax(smax(d, e, .012), np.where(P[:, 2] > 0, open_(P[:, 1]) - .006 - x, -9.), .008), np.maximum(neck, 1.055 - y), .010) + furry(P)
    def far(P): return .5 * sst(.17, .27, np.abs(P[:, 0]))
    add('sable', collar, py(-.33, 1.03, -.29), py(.33, 1.70, .27), 2600, Wt(Chest=lambda P: (sst(1.14 + dy, 1.30 + dy, P[:, 1]) + .02) * (1 - far(P)), Spine=lambda P: sst(1.30 + dy, 1.14 + dy, P[:, 1]), UpperArm_L=lambda P: far(P) * (P[:, 0] > 0), UpperArm_R=lambda P: far(P) * (P[:, 0] < 0)), furp, h=.0068, res=1.)
    # ------------------------------------------------------------ the kaftan below the belt: to the ankles, open in front, its edges rolls of fur
    FL = .84; RS = [(.10, .405), (.30, .382), (.45, .358), (.60, .332), (.74, .312), (.86, .294), (.95, .280), (1.06, .220), (1.14, .178)]
    def kq(P):
        th = np.arctan2(P[:, 0], P[:, 2] / FL); r = np.hypot(P[:, 0], P[:, 2] / FL); y = P[:, 1]; v = np.clip((1.06 - y) / .8, 0, 1.2); R = prof(y, RS) + v * (.017 * np.sin(th * 8 + .5) + .007 * np.sin(th * 19)) * sst(.4, 1.2, np.abs(th)); a0 = prof(y, [(.15, .66), (.60, .44), (.95, .16), (1.10, .06)]); return th, r, y, R, (np.abs(th) - a0) * r, y - .200 - .012 * np.sin(th * 5)
    def kaftan(P):
        th, r, y, R, e, h_ = kq(P); d = smax(smax(np.abs(r - R) * .82 - .0075, np.maximum(-e, -h_), .006), y - 1.13, .006); f = np.minimum(np.hypot(e - .020, (r - R) * .9) - .026, np.maximum(np.hypot(h_ - .020, (r - R) * .9) - .025, -e)); return blend(.008, d, smax(f, np.maximum(y - 1.12, -h_ - .010), .012) + furry(P))
    def kaftanp(t):
        th, r, y, R, e, h_ = kq(t['P']); inn = sst(.1, -.2, (t['N'] * nrm(t['P'] * [1, 0, 1])).sum(1)); k = value(t); c = tone(k - .02, 'cloth of gold'); p = osman.BALLS(th * 1.27 + .25, (y - .30) * 3.6 + .15); in_ = sst(.010, -.010, p); c = mix(c, tone(k - .02, 'sultan red'), in_); c = mix(c, tone(k + .22, 'cloth of gold'), .8 * sst(.012, .006, np.abs(p)))
        c = mix(c, tone(k - .12, 'sultan red'), inn); ee = np.minimum(e, h_); b = sst(.064, .060, ee) * (1 - inn); c = dark(mix(c, tone(k + .02, 'sultan red'), b), b, .4); return mix(c, furp(t), sst(.050, .044, ee))
    add('kaftan', kaftan, (-.46, .15, -.40), (.46, 1.16, .40), 3600, swing, kaftanp, h=.0070, res=1.15); knees(K, ['kaftan'], .55)
    # ------------------------------------------------------------ the belt of gold plates, with a great ruby in front and a dagger through it
    def bq(P): th, r = sec(P, .80); y = P[:, 1] - dy - 1.040 - .014 * np.sin(th + .7); n = 11; i = np.round(th / (2 * pi) * n); return th, r, y, i, (th - i * 2 * pi / n) * .19
    def belt(P):
        th, r, y, i, u = bq(P); R = .190 - .06 * y; d = smax(np.abs((r - R) * .8) - .010, np.abs(y) - .046, .008); pl = smax(np.abs((r - R - .006) * .8) - .009, ((np.abs(u) / .048) ** 4 + (np.abs(y) / .054) ** 4) ** .25 * .05 - .05, .007); pl = blend(.003, pl, np.sqrt(u * u + y * y + ((r - R - .014) * .8) ** 2) - .0185)
        b = A([0, 1.040 + dy, .168]); q = P - b; return np.minimum(np.minimum(d, pl), blend(.004, smax(np.hypot(q[:, 0], q[:, 1]) - .066 + .003 * np.cos(np.arctan2(q[:, 0], q[:, 1]) * 12), np.abs(q[:, 2]) - .012, .006), ell(q, (0, 0, .008), (.030, .030, .020))))
    def beltp(t):
        th, r, y, i, u = bq(t['P']); k = value(t); pl = np.abs(u) < .047; c = np.where(pl[:, None], gold(t), tone(k - .05, 'sultan red')); q = t['P'] - A([0, 1.040 + dy, .168]); fr = (np.hypot(q[:, 0], q[:, 1]) < .070) * (q[:, 2] > -.02); c = np.where(fr[:, None], gold(t), c)
        g = np.hypot(u, y); c = mix(c, c * [.5, .36, .30], .8 * sst(.005, .002, np.abs(((np.abs(u) / .037) ** 4 + (np.abs(y) / .043) ** 4) ** .25 - 1) * .04) * pl * ~fr); gem = sst(.0185, .0170, g) * ~fr; c = mix(c, mix(tone(k - .12, 'ruby'), tone(k - .12, 'emerald'), (i % 2 == 0) * 1.), gem); rr = np.hypot(q[:, 0], q[:, 1]); c = mix(c, tone(k - .14, 'ruby'), sst(.030, .028, rr) * fr)
        a = np.arctan2(q[:, 0], q[:, 1]); pr = np.hypot(((a * 12 / (2 * pi)) % 1 - .5) * 2 * pi / 12 * .048, rr - .048); return mix(c, tone(k + .25, 'muslin'), sst(.0095, .0080, pr) * fr)
    add('jewelbelt', belt, py(-.23, .96, -.19), py(.23, 1.12, .23), 2100, Wt(Hips=.8, Spine=.2), beltp, h=.0046, res=1.5, stuff={'muslin': 'ice'})
    da, db = py(-.090, 1.150, .205), py(-.020, .860, .225); DL = Limb(da, db, (1, 0, .1))
    def dagger(P):
        q = P - da; x, y, z = q @ DL.x, q @ DL.y, q @ DL.z; c = .030 * sst(.10, .30, y) ** 1.5; w = prof(y, [(-.075, .028), (-.05, .016), (.03, .015), (.055, .030), (.07, .026), (.20, .022), (.29, .008)]); d = (np.sqrt(((x - c) / w) ** 2 + (z / (w * .62)) ** 2) - 1) * w * .62; return smax(d, np.maximum(-.085 - y, y - .30), .006)
    def daggerp(t):
        q = t['P'] - da; x, y, z = q @ DL.x, q @ DL.y, q @ DL.z; k = value(t); c = np.where((y < .045)[:, None], tone(k - .08, 'emerald'), gold(t)); b = np.maximum(sst(.008, .006, np.abs(y - .045)), sst(.010, .008, np.abs(y + .05))); c = mix(c, gold(t), b); g = sst(.0095, .0080, np.hypot(x - .030 * sst(.10, .30, y) ** 1.5, ((y - .09) / .036 % 1 - .5) * .036)) * (y > .09) * (y < .27); return mix(c, tone(k - .12, 'ruby'), g)
    lo, hi = around([da - (db - da) * .28, db], .05); add('dagger', dagger, lo, hi, 620, Wt(Hips=.8, Spine=.2), daggerp, h=.0042, res=1.4)
    # ------------------------------------------------------------ the turban. In shares of his head, from its middle
    RT = turnm(0, -.10, 0); TC = A([0, .168, -.014]); tl = lambda P: ((P - HC) / hk - TC) @ RT; TR = A([.212, .168, .204])
    def tur(P):
        q = tl(P); m = np.linalg.norm(q / TR, axis=1); n = q / TR / np.maximum(m, 1e-6)[:, None]; d = (m - 1) * .175; x = np.abs(n[:, 0]); lat = n[:, 1] * .82 + x * .74; return q, n, d, x, lat
    def turban(P):
        q, n, d, x, lat = tur(P); w = lat * 5.6; ph = np.abs(np.sin(w * pi / 2 + .25 * np.sin(x * 5))) ** .6; fine = .0016 * np.sin(lat * 74 + 3 * np.sin(x * 4)) * sst(.15, .5, ph); d = d - .019 * ph - fine - .004 * (noise(n, 4) - .5); d = smax(d, -ell(q, (0, -.155 + .03, .012), (.103, .15, .114)), .010); return smax(smax(d, -.116 - q[:, 1] - .35 * np.maximum(-q[:, 2] - .02, 0), .016), -ell(q, (0, .175, -.01), (.080, .045, .080)), .010) * .85 * hk
    def turbanp(t): q, n, d, x, lat = tur(t['P']); k = value(t) - .07; w = lat * 5.6; ph = np.abs(np.sin(w * pi / 2 + .25 * np.sin(x * 5))) ** .6; c = tone(k - .16 * sst(.40, .05, ph), 'muslin'); g = np.maximum(sst(.05, .02, np.abs(ph - .52)) * .0, sst(.35, .15, np.abs((w / 2 + .25) % 3 - .5) * 3) * sst(.90, .97, ph)); return mix(c, tone(k + .02, 'cloth of gold'), .85 * g)
    add('turban', turban, H(-.27, -.05, -.28), H(.27, .41, .26), 3000, Wt(Head=1), turbanp, h=.0060, res=1.5)
    def kav(P): q = tl(P) - [0, .135, -.008]; a = np.arctan2(q[:, 0], q[:, 2]); return q, a, np.hypot(q[:, 0], q[:, 2])
    def kavuk(P): q, a, r = kav(P); return smax((np.sqrt((r / .078) ** 2 + (q[:, 1] / .092) ** 2) - 1) * .078 - .0060 * np.abs(np.sin(a * 6)) * sst(.0, .03, r), -.05 - q[:, 1], .01) * .8 * hk
    add('kavuk', lambda P: np.minimum(kavuk(P), ell(kav(P)[0], (0, .098, 0), (.020, .024, .020)) * hk), H(-.12, .21, -.15), H(.13, .46, .12), 620, Wt(Head=1), lambda t: (lambda q, a, r: mix(mix(tone(value(t), 'sultan red'), gold(t), sst(.25, .12, np.abs(np.sin(a * 6)))), gold(t), sst(.078, .084, q[:, 1])))(*kav(t['P'])), h=.0052)
    # ------------------------------------------------------------ three brooches with heron feathers, and pearls between them
    def onto(a, y):   # a place on the turban: round it from the front by a, and so high
        e = A([np.sin(a), 0, np.cos(a)]); rr = np.sqrt(max(1 - (y / TR[1]) ** 2, 0)); p = A([e[0] * TR[0] * rr, y, e[2] * TR[2] * rr]); n = nrm(p / TR ** 2); return p + n * .018, n
    W3 = Wt(Head=lambda P: sst(.34, .26, (P[:, 1] - HC[1]) / hk) + 1e-3, Feather=lambda P: sst(.26, .34, (P[:, 1] - HC[1]) / hk) * sst(.72, .45, (P[:, 1] - HC[1]) / hk), FeatherMid=lambda P: sst(.45, .72, (P[:, 1] - HC[1]) / hk))
    world = lambda p: HC + (A(p) @ np.linalg.inv(RT) + TC) * hk; B = [(0., .010, 1.25), (.80, .035, .85), (-.80, .035, .85)]
    for i, (a, y, z) in enumerate(B):
        p, n = onto(a, y); v = nrm(A([0, 1., 0]) - n * n[1]); u = np.cross(v, n); M3 = np.stack([u, v, n], 1)
        def brooch(P, p=p, M3=M3, z=z):
            x, y, d = ((tl(P) - p) @ M3 / z).T; r = np.hypot(x, y * .80 + .10 * np.abs(x)); s = smax(r - .046 + .0035 * np.cos(np.arctan2(x, y) * 10), np.abs(d) - .008, .004); s = blend(.003, s, ell(np.stack([x, y, d], 1), (0, -.004, .008), (.022, .027, .014))); s = np.minimum(s, cap(np.stack([x, y, d], 1), (0, .04, .004), (0, .090, .010), .015, .010)); return np.minimum(s, ell(np.stack([x, y, d], 1), (0, -.074, .004), (.011, .016, .010))) * z * hk * .9
        def broochp(t, p=p, M3=M3, z=z, i=i):
            x, y, d = ((tl(t['P']) - p) @ M3 / z).T; k = value(t); c = gold(t); g = sst(1.02, .96, np.hypot(x / .0225, (y + .004) / .0275)); c = mix(c, tone(k - .14, 'ruby' if i else 'emerald'), g); a_ = np.arctan2(x, y); rr = np.hypot(x, y * .80 + .10 * np.abs(x)); pr = np.hypot(((a_ * 10 / (2 * pi)) % 1 - .5) * 2 * pi / 10 * .0355, rr - .0355); c = mix(c, tone(k + .25, 'muslin'), sst(.0072, .0060, pr) * (y < .05)); return mix(c, tone(k - .12, 'ruby'), y < -.058)
        b0 = world(p); add('brooch%d' % i, brooch, b0 - .13 * z, b0 + .15 * z, int(700 * z), Wt(Head=1), broochp, h=.0036, res=1.9, stuff={'muslin': 'ice'})
        q = lambda s, o, l=0.: world(p + M3 @ A([l, s, o])); sd = np.sin(a)
        for j, (l, hgt, bk) in enumerate([(0, .35, .08), (.05, .28, .04), (-.05, .30, .06)][:3 if i == 0 else 2]): l = l if i == 0 else (l * .5 + .012); feather(K, 'heron%d%d' % (i, j), [q(.07 * z, .008, l * .15), world(p + A([sd * .02 + l * .5, hgt * z * .42, .020 * np.cos(a)])), world(p + A([sd * .06 + l, hgt * z * .76, -.010])), world(p + A([sd * .11 + l * 1.5, hgt * z, -bk])), world(p + A([sd * .15 + l * 1.9, hgt * z * 1.02, -bk - .10]))], .026 * z if j else .031 * z, 'jet', W3, int(560 * z), tip='jet', lean=.25)
    PE = []
    for s in (-1, 1):
        for sag in (.052, .088):
            for f in np.linspace(.10, .90, 9): PE.append(onto(s * .80 * f, .012 - .010 * (1 - f) + .028 * f - sag * np.sin(pi * f))[0] + [0, 0, .004])
    PE = A(PE); add('pearls', lambda P: (lambda q: np.min([np.linalg.norm(q - p, axis=1) for p in PE], 0) - .0088)(tl(P)) * hk, H(-.25, .0, .0), H(.25, .25, .27), 900, Wt(Head=1), lambda t: tone(value(t) + .18, 'muslin'), h=.0042, res=1.2, stuff={'*': 'ice'})
    smaller(K, ['turban', 'kavuk', 'brooch?', 'heron*', 'pearls'], H(0, .050, -.010), .84); return K
