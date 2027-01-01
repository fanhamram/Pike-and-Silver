"""Osman, a janissary who died at his post and went on serving: a Kipchak war mask over his skull, an open coat, and bare ribs with his soul burning behind them.
python osman.py out.pkl [final]

From the references: janissaries wore a tall felt cap (bork) with a flap of cloth hanging behind, a metal plate at the brow, a long coat with its skirts tucked up, a wide
sash and baggy trousers; a sabre (kilij) hung at the left and daggers went through the sash. The Kipchak horsemen of the steppe rode in masks of iron with a man's face: almond
eyes cut through, a strong nose, a shut mouth and a moustache, some of it gilded; they were worn over a helmet and hung from a hook at the brow. Ottoman archers hung a flat quiver
at the right hip and drew with the thumb, which wore a ring of horn or gold. Their bow is the shortest of the Asian bows: horn on the belly, sinew on the back, stiff tips
bent forward, a swollen grip. A ribcage is egg-shaped, narrow at the top; ribs leave the spine level, dive at the sides, and the lower ones rise again in gristle to the breastbone."""
from common import *
from kratt import tube, lash, turnm
from face import Face, inside, ringed
from condamne import lay
from ornament import VINE, CORNER, PLATE, MEDAL, BALLS
S = dict(hand=1.02, head=1.10, leg=1.13, wide=.97, arm=1.03, sunk=0., tris=.66)
RAMPS['gilt'] = ['1c0c14', '4a2818', '8a5a22', 'c08a34', 'e6bc5c', 'fae6a0', 'fffbe0']; RAMPS['blued'] = ['06091a', '10203c', '1c4260', '2c6a84', '5498a8', '98ccd0', 'e0f6f2']; RAMPS['coal'] = ['05040a', '0d0b16', '171424', '262236', '403a50', '6c6678', 'b0acb6']
RAMPS['hide2'] = ['0e060d', '1f1013', '37201b', '563525', '7e533a', 'ad825c', 'dfc298']; RAMPS['lapis'] = ['070620', '0d1142', '142568', '1e4198', '3468c2', '74a2de', 'c8def6']; RAMPS['soul'] = ['043048', '067088', '10b0bc', '3ee4dc', '92fcec', 'd4fff6', 'ffffff']
from surface import MATERIAL; MATERIAL.update(gilt='gold', blued='steel', coal='wool', hide2='leather', lapis='damask', soul='none')
GOLD = 'gilt'

def build():
    def more(J, HC):
        h, c = J['hips'], J['chest']
        return [('Plume', 'Head', HC + A([0, .20, -.13])), ('PlumeTip', 'Plume', HC + A([0, -.14, -.20])), ('SkirtF', 'Hips', h + A([0, -.02, .15])), ('SkirtFT', 'SkirtF', h + A([0, -.30, .19])), ('SkirtB', 'Hips', h + A([0, .0, -.12])), ('SkirtL', 'Hips', h + A([.13, .0, .03])), ('SkirtR', 'Hips', h + A([-.13, .0, .03])),
                ('SkirtBT', 'SkirtB', h + A([0, -.38, -.22])), ('SashR', 'Hips', h + A([-.115, .0, .145])), ('Blade', 'Hips', h + A([.17, .02, .05])), ('Quiver', 'Hips', h + A([-.20, .0, -.05])), ('BowU', 'Weapon', A([.005, .09, 0.])), ('BowD', 'Weapon', A([.005, -.09, 0.])), ('String', 'Weapon', A([-.115, 0, 0.])), ('Arrow', 'String', A([-.115, 0, 0.]))]
    K = kit(S, more); J, HC, H, hk, add, Wt, cloth, metal, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.cloth, K.metal, K.value, K.up; py = lambda x, y, z: A([x, y + dy, z])
    def sec(P, f=.78): return np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f)
    def wrap(a): return (a + pi) % (2 * pi) - pi
    gold = lambda t, k0=0.: metal(GOLD, k0=k0 - .02)(t)
    def rim(c, t, e, k=.34): return dark(mix(c, gold(t, .06), e), e, k)   # a gilded edge, with a drawn line where it meets the rest
    def leatherp(t, k0=0.): return tone(value(t) + k0, 'hide2')
    def coal(t, k0=0.): return tone(value(t) + k0, 'coal')
    SOUL = py(0, 1.345, -.010)
    def lamp(t, c, r=.17, w=.75):
        "the light of his soul on whatever is near it and faces it"
        v = SOUL - t['P']; d = np.linalg.norm(v, axis=1); f = np.clip((t['N'] * v).sum(1) / np.maximum(d, 1e-6) * .75 + .30, 0, 1) * sst(r, .03, d); return glow(mix(c, tone(.35 + .5 * f, 'soul'), w * f), .55 * f)
    # ------------------------------------------------------------ the ribcage
    NR = 7; aw = [.084, .118, .138, .150, .156, .154, .145]; y0 = [1.532 - .050 * i for i in range(NR)]; dr = [.046, .066, .082, .094, .102, .106, .106]; ys = [1.482, 1.444, 1.406, 1.369, 1.334, 1.314, None]; RC = []; CC = []
    for i in range(NR):
        a, y, d = aw[i], y0[i], dr[i]; fx, fz = a * (.62 + .02 * i), .100 + .004 * min(i, 4) - .006 * max(i - 5, 0); RC.append(curve([py(.016, y, -.098), py(.50 * a, y + .002, -.122), py(.90 * a, y - .26 * d, -.070), py(1.0 * a, y - .60 * d, .005), py(.90 * a, y - .88 * d, .065), py(fx, y - d, fz)], 30))
        e = RC[-1][-1]; s = py(.016, ys[i], .121) if ys[i] else CC[-1][5]; CC.append(curve([e, e + (s - e) * .45 + A([.010, -.012 - .004 * max(i - 2, 0), .009]), s], 14))
    def ribs(P):   # flat bones, taller than they are thick
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = np.full(len(P), 9.)
        for i, (c, g) in enumerate(zip(RC, CC)):
            near = (X[:, 1] > min(c[:, 1].min(), g[:, 1].min()) - .03) & (X[:, 1] < max(c[:, 1].max(), g[:, 1].max()) + .03)
            if not near.any(): continue
            Q = X[near]; T, O, D = along(Q, c); up = A([0, 1., 0]) - D * D[:, 1:2]; up = nrm(up); v = (O * up).sum(1); n = np.sqrt(np.maximum((O * O).sum(1) - v * v, 0)); r = prof(T, [(0, .0135), (.15, .0120), (.6, .0135), (.95, .0150), (1, .0155)]); e = (np.hypot(v, n * 1.55) - r) * .82
            T, O, D = along(Q, g); e = blend(.006, e, np.sqrt((O * O).sum(1)) - .0108); d[near] = np.minimum(d[near], e)
        st = blend(.014, smax(ell(P, py(0, 1.478, .118), (.036, .036, .014)), -ell(P, py(0, 1.522, .122), (.014, .014, .03)), .006), rbox(P, py(0, 1.386, .124), (.0205, .070, .0085), .008), ell(P, py(0, 1.300, .120), (.010, .028, .007))); d = blend(.006, d, st + .0022 * np.cos(P[:, 1] * 190) * (np.abs(P[:, 0]) < .03))
        cl = tube(X, curve([py(.020, 1.508, .112), py(.075, 1.524, .108), py(.135, 1.542, .060), py(.205, 1.556, .010)], 18), [(0, .0165), (.2, .0110), (.75, .0115), (1, .0145)]); return blend(.004, d, cl)
    def bonep(t, k0=.02):
        k = value(t) + k0; c = tone(k, 'bone'); c = mix(c, c * [.66, .56, .52], .55 * sst(.62, .30, t['ao'])); return c
    def ribp(t):
        P = t['P']; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); c = bonep(t, .07); g = np.min([np.sqrt((along(X, q)[1] ** 2).sum(1)) for q in CC], 0) - .0105; rb = np.min([np.sqrt((along(X, q)[1] ** 2).sum(1)) for q in RC], 0) - .0115; gr = sst(.004, -.004, g - rb) * (P[:, 2] > 0) * (X[:, 0] > .022); c = mix(c, c * [.84, .80, .88], .7 * gr); return lamp(t, c, .20, .72)
    add('ribs', ribs, py(-.23, 1.08, -.14), py(.23, 1.58, .145), 4300, Wt(Chest=lambda P: sst(1.05 + dy, 1.20 + dy, P[:, 1]) + .02, Spine=lambda P: sst(1.20 + dy, 1.05 + dy, P[:, 1])), ribp, h=.0040, res=1.25)
    VY = [1.535 - .036 * i for i in range(16)]; vz = lambda y: prof(A([y]), [(.98, -.030), (1.10, -.030), (1.20, -.066), (1.32, -.098), (1.45, -.098), (1.54, -.072)])[0]
    def spine(P):
        d = np.full(len(P), 9.)
        for i, y in enumerate(VY): w = .021 + .0009 * i; c = py(0, y, vz(y)); d = np.minimum(d, blend(.006, smax(np.hypot(P[:, 0] - c[0], (P[:, 2] - c[2]) * 1.1) - w + .004 * np.cos((P[:, 1] - c[1]) * 110), np.abs(P[:, 1] - c[1]) - .0135, .007), cap(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1), c + [.010, .002, -.010], c + [.040 + .0007 * i, .005, -.022], .0070, .0055)))
        return np.minimum(d, tube(P, curve([py(0, y, vz(y)) for y in VY], 30), [(0, .014), (1, .018)]))
    add('spine', spine, py(-.07, .97, -.14), py(.07, 1.56, .02), 800, Wt(Chest=lambda P: sst(1.16 + dy, 1.28 + dy, P[:, 1]), Spine=lambda P: sst(1.28 + dy, 1.16 + dy, P[:, 1]) * sst(1.0 + dy, 1.10 + dy, P[:, 1]) + .01, Hips=lambda P: sst(1.10 + dy, 1.0 + dy, P[:, 1])), lambda t: lamp(t, bonep(t), .22, .7), h=.0046)
    def soul(P):   # a flame, still, where his heart was
        q = P - SOUL; y = q[:, 1]; a = np.arctan2(q[:, 0], q[:, 2]); cx, cz = .012 * np.sin(y * 42) * sst(0, .08, y), .008 * np.cos(y * 38) * sst(0, .08, y); return (np.hypot(q[:, 0] - cx, q[:, 2] - cz) - prof(y, [(-.062, .002), (-.045, .028), (-.010, .046), (.030, .036), (.070, .017), (.110, .002)]) * (1 + .10 * np.cos(3 * a + y * 55))) * .75
    add('soul', soul, SOUL - .07, SOUL + [.07, .13, .07], 320, Wt(Chest=1), lambda t: glow(tone(.55 + .42 * np.exp(-((t['P'][:, 1] - SOUL[1] + .01) / .05) ** 2) + .10 * np.sin(t['P'][:, 1] * 130 + 3 * np.arctan2(t['P'][:, 0], t['P'][:, 2] + .01)), 'soul'), 1. + 0 * t['ao']), h=.0045, stuff={'*': 'none'})
    # ------------------------------------------------------------ the coat, open from the neck to the sash
    tp = [(.92, .172), (1.02, .160), (1.10, .156), (1.20, .168), (1.30, .184), (1.40, .194), (1.48, .188), (1.54, .150), (1.585, .105)]
    def open_(y): return prof(y - dy, [(1.050, .000), (1.085, .026), (1.15, .084), (1.25, .134), (1.35, .154), (1.45, .156), (1.55, .118)])
    def coat(P):
        th, r = sec(P); y = P[:, 1]; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); b = (r - prof(y - dy, tp)) * .80; b = blend(.045, b, cap(X, py(.08, 1.49, -.01), J['shoulder'], .060, .066)); fo = .0045 * np.sin(y * 70 + 3 * np.sin(th * 2)) * sst(1.22 + dy, 1.06 + dy, y)
        g = np.where(P[:, 2] > 0, open_(y) - X[:, 0], -9.); d = np.abs(b - fo) - .0085 - .0035 * np.exp(-((g + .007) / .006) ** 2); return smax(smax(d, g, .005), np.maximum(y - 1.585 - dy, 1.0 + dy - y), .006)
    def coatp(t):
        P = t['P']; th, r = sec(P); y = P[:, 1]; e = np.where(P[:, 2] > 0, np.abs(P[:, 0]) - open_(y), 9.); inn = sst(.1, -.2, (t['N'] * nrm(P * [1, 0, 1.3])).sum(1)); k = value(t); c = tone(k - .02, 'coal'); c = mix(c, tone(k - .16, 'hide2'), inn)
        fa = sst(.034, .032, e) * (1 - inn); c = dark(mix(c, tone(k + .0, 'hide2'), fa), fa, .3); c = rim(c, t, np.maximum(sst(.0095, .0075, e), sst(.0030, .0018, np.abs(e - .034))) * (1 - inn))
        for yy in (1.100, 1.135, 1.170, 1.205, 1.240): c = mix(c, gold(t, .10), sst(.0085, .0070, np.hypot(e - .021, y - yy - dy)) * (1 - inn))
        return lamp(t, c, .26, .55 * inn)
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.00 + dy, P[:, 1]), Spine=lambda P: sst(1.00 + dy, 1.12 + dy, P[:, 1]) * sst(1.30 + dy, 1.17 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.17 + dy, 1.30 + dy, P[:, 1]))
    add('coat', coat, py(-.34, .98, -.21), py(.34, 1.60, .21), 1500, wT, coatp, h=.0052, res=1.1)
    # the strap across it, with its buckles
    BD = curve([py(-.150, 1.560, -.03), py(-.142, 1.575, .045), py(-.098, 1.505, .124), py(-.035, 1.420, .152), py(.045, 1.318, .158), py(.118, 1.215, .142), py(.165, 1.120, .085), py(.168, 1.070, .010)], 44)
    def bq(P): T, O, D = along(P, BD); n = nrm(P * [1, .0, 1.2] - A([0, 0, -.02]) + [0, .0, 0]); n = nrm(n - D * (n * D).sum(1)[:, None]); return T, (O * np.cross(D, n)).sum(1), (O * n).sum(1)
    BK = (.300, .415, .640)
    def strap(P):
        T, s, q = bq(P); d = smax(np.abs(s) - .0185, np.abs(q) - .0068, .004)
        for b, l in zip(BK, (.0085, .034, .0085)): L = .74; d = np.minimum(d, smax(smax(np.abs(s) - .0255 + (.30 * np.abs(T - b) * L if l > .02 else 0), np.abs(T - b) * L - l, .004), np.abs(q - .003) - .0095, .004))
        return d
    def strapp(t):
        T, s, q = bq(t['P']); c = leatherp(t, .05); a = np.abs(s); c = rim(c, t, sst(.0125, .0142, a)); st = (((T * 32) % 1) > .35) * sst(.0016, .0008, np.abs(a - .0100)); c = mix(c, tone(value(t) + .30, 'hide2'), .8 * st); z = np.abs((T * 15) % 1 - .5) * .05 * 1.4 + a; c = mix(c, gold(t, .05), sst(.0070, .0056, z) * (1 - sst(.0036, .0026, z)))
        for b, l in zip(BK, (.0085, .034, .0085)):
            on = sst(l + .002, l, np.abs(T - b) * .74) * (q > -.004); g = gold(t, .06)
            if l > .02: p = PLATE(.5 + (T - b) * .74 / .072, .5 + s / .056); g = mix(tone(value(t) - .12, 'hide2'), g, sst(.014, -.006, p))
            c = mix(c, g, on)
        return c
    lo, hi = around(BD, .045); add('strap', strap, lo, hi, 900, Wt(Chest=lambda P: sst(1.10 + dy, 1.28 + dy, P[:, 1]) + .05, Spine=lambda P: sst(1.28 + dy, 1.10 + dy, P[:, 1])), strapp, h=.0040, res=1.5)
    # ------------------------------------------------------------ the mantle: a short cape over both shoulders, its front corners cut to a point
    CF = .74
    def Rm(y): return prof(y - dy, [(1.05, .415), (1.16, .398), (1.30, .376), (1.40, .356), (1.47, .322), (1.52, .268), (1.555, .195), (1.585, .128), (1.612, .090)])
    def front(y): return prof(y - dy, [(1.10, .305), (1.20, .268), (1.32, .222), (1.42, .184), (1.52, .132), (1.60, .070)])
    def hem(th): a = np.abs(th); return dy + prof(a, [(0, 1.115), (.55, 1.125), (.85, 1.19), (1.45, 1.255), (2.1, 1.19), (2.7, 1.06), (pi, 1.02)])
    def mq(P):
        th = np.arctan2(P[:, 0], (P[:, 2] + .012) / CF); r = np.hypot(P[:, 0], (P[:, 2] + .012) / CF); y = P[:, 1]; v = np.clip((1.47 + dy - y) / .40, 0, 1.2); R = Rm(y) + v * (.014 * np.sin(th * 9 + 1.1 * np.sin(th * 2)) + .005 * np.sin(th * 21)); R1 = (Rm(y - .006) - Rm(y + .006)) / .012; return th, r, y, R, 1 / np.sqrt(1 + R1 ** 2), np.where(P[:, 2] > -.02, np.abs(P[:, 0]) - front(y), 9.), y - hem(th)
    def mantle(P): th, r, y, R, sl, ef, eh = mq(P); d = np.abs((r - R) * sl * .84) - .0070 - .003 * np.exp(-((np.minimum(ef, eh) - .008) / .007) ** 2); return smax(smax(d, np.maximum(-ef, -eh * .9), .005), y - 1.612 - dy, .004)
    def mantlep(t):
        th, r, y, R, sl, ef, eh = mq(t['P']); inn = sst(.0, -.25, (t['N'] * nrm(t['P'] * [1, 0, 1.4])).sum(1)) * (y < 1.50 + dy); k = value(t) - .02; c = tone(k, 'coal'); q = np.clip(ef, 0, 9) / .125, np.clip(eh, 0, 9) / .125; p = CORNER(*q) * .125; co = sst(.0016, -.0004, p) * (1 - inn); fld = (q[0] < 1) & (q[1] < 1)
        c = mix(c, tone(k - .05, 'hide2'), .8 * (1 - inn) * (np.hypot(*q) < .66) * sst(-.004, .004, p) * 0); c = rim(c, t, co * fld, .5); e = np.minimum(ef, eh); c = rim(c, t, sst(.0100, .0080, e)); c = rim(c, t, sst(.0026, .0014, np.abs(e - .0175)) * (1 - inn)); return mix(c, tone(k - .10, 'hide2') * [1., .92, .86], inn * sst(.008, .012, e))
    far = lambda P: sst(.155, .315, np.abs(P[:, 0])) * sst(1.60 + dy, 1.50 + dy, P[:, 1]); wM = Wt(Chest=lambda P: 1 - .88 * far(P), UpperArm_L=lambda P: .88 * far(P) * (P[:, 0] > 0), UpperArm_R=lambda P: .88 * far(P) * (P[:, 0] <= 0))
    add('mantle', mantle, py(-.45, 1.0, -.35), py(.45, 1.63, .34), 3000, wM, mantlep, h=.0062, res=1.05)
    # shoulder plates of boiled leather, tips turned up
    OUT = [A([(.095, -.085), (.17, -.150), (.27, -.148), (.36, -.085), (.475, .004), (.36, .092), (.27, .155), (.17, .158), (.085, .105), (.075, .01)]), A([(.060, -.070), (.12, -.115), (.19, -.105), (.300, .012), (.19, .118), (.12, .130), (.050, .095)])]
    def plq(P, i):
        s, z = np.abs(P[:, 0]), P[:, 2]; h_ = prof(s, [(.05, 1.625), (.12, 1.620), (.20, 1.603), (.29, 1.566), (.36, 1.552), (.42, 1.570), (.48, 1.612)]) if i == 0 else prof(s, [(.03, 1.665), (.10, 1.658), (.17, 1.642), (.23, 1.634), (.28, 1.652), (.32, 1.69)]); h_ = h_ - (3.3 if i == 0 else 3.9) * z * z + dy + .010 * np.exp(-(z / .007) ** 2) * sst(.10, .2, s); e = inside(np.stack([s, z], 1), OUT[i]); return s, z, P[:, 1] - h_, e
    def plate_(P):
        d = np.full(len(P), 9.)
        for i in (0, 1): s, z, o, e = plq(P, i); sl = 1 / np.sqrt(1 + (6.8 * z) ** 2 + .12); d = np.minimum(d, smax(np.abs(o) * sl - .0075 - .0035 * np.exp(-((e - .007) / .005) ** 2), -e, .004))
        return d
    def platep(t):
        P = t['P']; Q = [plq(P, i) for i in (0, 1)]; up = np.abs(Q[1][2]) - .02 * (Q[1][3] > -.004) < np.abs(Q[0][2]); s, z, o, e = [np.where(up, b, a) for a, b in zip(*Q)]; top_ = sst(-.1, .25, t['N'][:, 1]); k = value(t) + .02; c = tone(k, 'hide2'); az = np.abs(z); u, v = (s - .13) / .115, az / .115
        p = np.where(up, VINE(s * 7.5 + .2, .5 + (az - .050) / .060), VINE(s * 6.2 + (z > 0) * .5, .5 + (az - .073) / .080)); band = np.where(up, sst(.032, .027, np.abs(az - .050)), sst(.043, .037, np.abs(az - .073))) * sst(.018, .024, e); c = rim(c, t, sst(.02, -.02, p) * band * top_, .5); c = mix(c, tone(k - .26, 'hide2'), sst(.0020, .0008, np.abs(e - .0165))); return rim(c, t, sst(.0125, .0105, e))
    add('plates', plate_, py(-.50, 1.44, -.17), py(.50, 1.70, .175), 1700, Wt(Chest=lambda P: 1 - .62 * sst(.14, .32, np.abs(P[:, 0])), UpperArm_L=lambda P: .62 * sst(.14, .32, P[:, 0]), UpperArm_R=lambda P: .62 * sst(.14, .32, -P[:, 0])), platep, h=.0052, res=1.35)
    # ------------------------------------------------------------ a high collar, gilt along its edge, and a dark throat with a golden point
    def cq(P): th = np.arctan2(P[:, 0], (P[:, 2] + .01) / .92); r = np.hypot(P[:, 0], (P[:, 2] + .01) / .92); y = P[:, 1] - dy; v = np.clip((y - 1.560) / .24, -.2, 1.2); a = np.abs(th); top = prof(a, [(0, 1.60), (.62, 1.63), (.95, 1.765), (1.25, 1.835), (1.9, 1.800), (pi, 1.790)]); return th, r, y, v, np.minimum((top - y) * .85, (a - .56 - .16 * np.clip(v, 0, 1)) * r)
    def collar(P): th, r, y, v, e = cq(P); a = np.abs(th); R = .104 + .078 * np.clip(v, 0, 2) ** 1.7 + .030 * np.exp(-((a - 1.05) / .34) ** 2) * np.clip(v, 0, 1.2) ** 2; return smax(smax(np.abs((r - R) * .84) - .0070 - .0035 * np.exp(-((e - .007) / .005) ** 2), -e, .005), 1.545 - y, .004)
    def collarp(t): th, r, y, v, e = cq(t['P']); inn = sst(.15, -.15, (t['N'] * nrm(t['P'] * [1, 0, 1])).sum(1)); k = value(t); c = mix(tone(k, 'hide2'), tone(k - .10, 'coal'), inn); p = VINE(np.abs(th) * 1.25, .5 + (e - .046) / .056); c = rim(c, t, sst(.02, -.02, p) * sst(.032, .027, np.abs(e - .046)) * (1 - inn), .5); return rim(c, t, sst(.0125, .0105, e))
    add('collar', collar, py(-.25, 1.53, -.24), py(.25, 1.86, .24), 1000, Wt(Chest=1), collarp, h=.0050, res=1.4)
    def throat(P):
        y = P[:, 1] - dy; d = cap(P, py(0, 1.545, -.030), H(0, -.03, -.012), .070, .074) + .0016 * np.sin(y * 300); x = np.abs(P[:, 0]); bib = smax(smax(np.abs(np.hypot(P[:, 0], (P[:, 2] + .012) / .90) - prof(y, [(1.47, .158), (1.54, .118), (1.60, .088), (1.66, .084)])) * .8 - .0060, np.maximum(1.478 + 1.05 * x - y, y - 1.660), .004), -P[:, 2] + .0, .006); return np.minimum(smax(d, 1.50 - y, .01), bib)
    def throatp(t): y = t['P'][:, 1] - dy; x = np.abs(t['P'][:, 0]); e = (y - 1.478 - 1.05 * x) * .69; f = sst(.05, .07, np.hypot(t['P'][:, 0], t['P'][:, 2]) ) * (t['P'][:, 2] > 0) * (y < 1.655); c = coal(t, -.06); c = mix(c, tone(value(t) - .22, 'lapis'), f * sst(.0, .004, e)); return rim(c, t, np.maximum(sst(.0105, .0085, e), sst(.0030, .0016, np.abs(e - .030))) * f)
    add('throat', throat, py(-.17, 1.46, -.13), py(.17, 1.84, .16), 700, Wt(Chest=lambda P: sst(1.66 + dy, 1.58 + dy, P[:, 1]), Neck=lambda P: sst(1.58 + dy, 1.66 + dy, P[:, 1]) + .01), throatp, h=.0050, stuff=dict(coal='linen'))
    head(K, gold, rim, coal); below(K, gold, rim, coal, leatherp, sec, wrap, py); limbs(K, gold, rim, coal, leatherp, bonep, py); arms(K, gold, rim, leatherp, bonep)
    return K

def head(K, gold, rim, coal):
    HC, H, hk, add, Wt, value, metal, dy = K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal, K.up
    # the mask. All of it in centimetres, as in face.py: the eyes are at height 2.6, and the face is a measured average one, drawn out into an armourer's idea of a man
    MOVE = {10: (0, 8.3, 4.6), 152: (0, -10.2, 5.0), 377: (.85, -9.9, 4.6), 400: (2.0, -8.8, 3.6), 1: (0, -1.15, 8.15), 2: (0, -2.25, 6.3), 358: (1.45, -1.25, 4.9), 327: (1.10, -1.90, 5.5), 168: (0, 3.3, 5.7), 6: (0, 1.8, 7.0), 0: (0, -3.75, 6.15), 17: (0, -5.75, 5.9), 291: (2.35, -4.55, 4.3), 13: (0, -4.45, 5.75), 14: (0, -4.75, 5.8),
            397: (4.5, -5.7, .1), 288: (5.6, -3.9, -1.7), 365: (3.4, -7.3, 1.5), 454: (7.0, .7, -2.4), 356: (7.1, 2.6, -2.0), 345: (6.25, 1.0, 2.3), 362: (1.75, 2.15, 3.8), 263: (5.15, 3.15, 2.8), 386: (3.45, 3.35, 4.1), 374: (3.5, 1.95, 3.9), 285: (1.25, 4.1, 5.6), 334: (4.2, 5.6, 4.7), 300: (6.3, 5.0, 2.7)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.2), (7.4, 9.0, 8.6)), ell(X, (0, -3.6, -.6), (5.0, 4.6, 4.6)))
    FC = Face(H(0, .006, .050), .0116 * hk, MOVE, crown); sm = .0116 * hk; cm = FC.cm
    sym = lambda p: A(p + [(-x, y) for x, y in p[::-1]], float)
    EDGE = ringed(sym([(.1, 8.6), (4.5, 8.2), (6.9, 6.0), (7.0, 2.6), (6.5, -.6), (5.6, -3.6), (4.3, -6.4), (2.2, -9.0), (.25, -10.9)]), 200)
    EYES = ringed(A([(1.62, 1.95), (2.2, 2.62), (3.1, 3.16), (4.0, 3.30), (4.9, 3.18), (5.55, 3.05), (4.9, 2.42), (4.0, 1.94), (3.1, 1.72), (2.3, 1.74)], float), 100)
    line = lambda *p: curve([(x, y, 0) for x, y in p], 40)
    BROW = line((.22, 1.9), (.85, 3.5), (2.2, 4.75), (4.0, 5.25), (5.7, 4.75), (6.7, 3.7)); CURL = line((5.9, 4.9), (6.3, 5.9), (5.4, 6.5), (4.8, 5.9), (5.3, 5.5)); CHEEK = line((1.55, .95), (2.9, .05), (4.5, -.05), (6.3, 1.2)); LOOP = line((6.3, -.9), (5.0, -1.3), (3.9, -2.2), (4.1, -3.2), (4.9, -3.0), (4.8, -2.3)); TASH = line((.10, -2.95), (1.1, -3.05), (2.4, -3.75), (3.7, -3.95), (4.9, -3.1), (5.3, -2.1))
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1)), O[:, 1]
    BEARD = lambda X: np.maximum(np.abs(X[:, 0]) / 1.55 + np.abs(X[:, 1] + 8.3) / 2.5 - .12 * np.cos(np.arctan2(np.abs(X[:, 0]) / 1.55, (X[:, 1] + 8.3) / 2.5) * 6) - 1, 0 * X[:, 0] - 1) * 1.2
    def gilt(X):
        "how far outside the gilded parts a place on the mask is, in centimetres, and the moustache by itself"
        T, d, _ = two(X, BROW); g = d - prof(T, [(0, .22), (.2, .46), (.5, .74), (.8, .55), (1, .12)]); g = np.minimum(g, two(X, CURL)[1] - .17); g = np.minimum(g, np.abs(inside(X[:, :2], EYES) + .24) - .17); T, d, _ = two(X, CHEEK); g = np.minimum(g, d - prof(T, [(0, .05), (.4, .15), (1, .10)])); T, d, _ = two(X, LOOP); g = np.minimum(g, d - prof(T, [(0, .12), (.5, .20), (1, .16)]))
        T, d, _ = two(X, TASH); m = d - prof(T, [(0, .34), (.25, .62), (.55, .60), (.85, .24), (1, .06)]); return np.minimum(np.minimum(g, m), BEARD(X)), m, T
    def mq(P): q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return q, X
    def mask(P):
        q, X = mq(P); raw = FC.raw(q); near = (np.abs(raw) < 1.6) & (X[:, 2] > -3.2); d = np.maximum(np.abs(raw) - .3, -X[:, 2] - 3.); Y = X[near]; r = raw[near]
        g, m, T = gilt(Y); r = r - .20 * sst(.10, -.12, g) - .16 * sst(0, -.5, m) + .05 * np.sin(Y[:, 0] * 9 + Y[:, 1] * 5) * (m < 0) + .10 * np.exp(-((Y[:, 1] + 4.62 + .05 * Y[:, 0] ** 2) / .16) ** 2) * (Y[:, 0] < 2.2); e = inside(Y[:, :2], EDGE); r = r - .12 * np.exp(-((e - .22) / .18) ** 2)
        b = smax(np.abs(r - .06) - .27, -e, .10); b = smax(b, inside(Y[:, :2], EYES), .08); b = smax(b, -ell(Y, (.62, -2.0, 5.9), (.30, .20, .8)), .08); d[near] = b; return d * sm * .92
    def maskp(t):
        q, X = mq(t['P']); g, m, T = gilt(X); k = value(t); n = t['N']; c = metal('blued', k0=.10)(t); pat = sst(.50, .68, noise(t['P'], 34) + .4 * (noise(t['P'], 110) - .5)) * sst(.95, .45, t['ao']); c = mix(c, tone(k + .10, 'teal'), .50 * pat); c = mix(c, c * [.45, .42, .55], .55 * np.exp(-((inside(X[:, :2], EYES) + .7) / .5) ** 2) * (X[:, 2] > 1))
        hi = np.exp(-(q[:, 0] / .30) ** 2) * sst(-1.9, -.8, q[:, 1]) * sst(4., 2.6, q[:, 1]) + .7 * np.exp(-(((X[:, 0] - 4.6) / 1.1) ** 2 + ((X[:, 1] - .75) / .35) ** 2)); c = mix(c, tone(k + .30, 'blued'), .55 * np.clip(hi, 0, 1))
        on = sst(.09, .0, g) * (X[:, 2] > -1); gl = gold(t, .08); engraved = .5 + .5 * np.sin(X[:, 0] * 10 + X[:, 1] * 6); gl = mix(gl, tone(k - .16, GOLD), .55 * sst(.72, .95, engraved) * (m < -.05)); c = mix(c, c * [.22, .18, .28], .85 * sst(.30, .10, np.abs(g - .03) * 1.6)); c = mix(c, gl, on)
        e = inside(X[:, :2], EDGE); c = mix(c, gold(t, -.02), sst(.34, .26, e)); ins = inside(X[:, :2], EYES); c = mix(c, A([.02, .02, .05]), sst(-.06, .0, ins)); back = sst(-.1, .1, FC.raw(q) + .12); return mix(tone(k - .2, 'coal'), c, back)
    add('mask', mask, H(-.105, -.185, -.02), H(.105, .085, .155), 2700, Wt(Head=1), maskp, h=.0027, res=2.7, squash=(1, 1, .5), soft=.0035, stuff=dict(teal='none'))
    def hood(P):   # black cloth over his skull; two pits behind the eye holes
        q, X = mq(P); d = (FC.raw(q) + .62) ; d = smax(d, -ell(X, (3.5, 2.5, 3.2), (2.15, 1.25, 1.9)), .25); return smax(d * sm, H(0, -.155, 0)[1] - P[:, 1], .006)
    def hoodp(t):   # his eyes: a small cold light at the back of each
        q, X = mq(t['P']); c = coal(t, -.14); r = np.hypot((X[:, 0] - 3.45) / 1.25, (X[:, 1] - 2.45) / .70); pit = (X[:, 2] > 0) * sst(2.1, 1.3, r); c = mix(c, A([.012, .016, .04]), pit); f = (X[:, 2] > 0) * sst(1.05, .15, r); c = mix(c, tone(.30 + .65 * f, 'soul'), sst(0, .45, f)); return glow(c, f)
    add('hood', hood, H(-.125, -.17, -.14), H(.125, .145, .125), 900, Wt(Head=1), hoodp, h=.0042, res=1.9)
    # ---- the cap: felt over a frame, square at the top, a dip in the middle
    def hq(P): q = (P - HC) / hk; x, y, z = q.T; w = prof(y, [(.0, .104), (.06, .108), (.12, .119), (.20, .146), (.285, .178), (.335, .196)]); b = prof(y, [(0, .116), (.08, .124), (.20, .112), (.335, .092)]); zc = prof(y, [(0, .006), (.12, -.002), (.335, -.036)]); return q, x, y, z, w, b, z - zc
    def brimy(x): return .047 - .032 * np.exp(-(x / .013) ** 2) - .012 * np.exp(-(x / .034) ** 2)
    def hat(P):
        q, x, y, z, w, b, zz = hq(P); n = prof(y, [(0, 2.1), (.13, 2.5), (.32, 4.8)]); s = (np.abs(x / w) ** n + np.abs(zz / b) ** n) ** (1 / n); d = (s - 1) * np.minimum(w, b) * .92; top = .335 - .042 * np.clip(1 - (x / .172) ** 2, 0, 1) ** .8; low = np.where(z > .03, brimy(x), .040 - .07 * sst(.03, -.06, z)); d = d - .0055 * np.exp(-((y - low - .006) / .0055) ** 2)
        seam = np.exp(-((np.abs(x) - 3.4 * np.maximum(y - .205, 0) ** 1.5) / .0030) ** 2) * (y > .205) * (z > 0); d = d - .003 * seam + .004 * np.sin(y * 52 + 7 * x) * sst(.10, .2, y) * sst(.05, -.05, z); return smax(d, np.maximum(y - top, low - y), .007) * hk
    BRO = lambda x, y: PLATE(.5 + x / .104, .5 - (y - .128) / .134) * .104
    def cornerq(x, y, w, top=.335): return CORNER(np.clip(w * 1.0 - np.abs(x), 0, 1) / .125, np.clip(top - .012 - y, 0, 1) / .175)
    def hatp(t):
        q, x, y, z, w, b, zz = hq(t['P']); k = value(t); fr = sst(.15, .45, t['N'][:, 2]); bk = sst(-.15, -.45, t['N'][:, 2]); c = tone(k - .05, 'coal'); low = np.where(z > .03, brimy(x), .040 - .07 * sst(.03, -.06, z)); c = mix(c, tone(k - .02, 'hide2'), 0 * k)
        p = cornerq(x, y, w); c = mix(c, mix(tone(k - .10, 'hide2'), gold(t, .04), sst(.012, -.008, p)), np.maximum(fr, bk) * np.maximum(sst(.012, -.008, p), .0)); seam = sst(.0036, .0020, np.abs(np.abs(x) - 3.4 * np.maximum(y - .205, 0) ** 1.5)) * (y > .205) * fr; a = np.hypot(np.abs(x) - .046, y - .092); arc = sst(.0036, .0020, np.abs(a - .042)) * fr * (y > .060) * (np.abs(x) > .052); c = rim(c, t, np.maximum(seam, arc)); return rim(c, t, np.maximum(sst(.0125, .0105, y - low), sst(.0100, .0080, .335 - .042 * np.clip(1 - (x / .172) ** 2, 0, 1) ** .8 - y) * (np.abs(zz) > b * .8)))
    add('hat', hat, H(-.205, -.05, -.15), H(.205, .355, .145), 1900, Wt(Head=1), hatp, h=.0048, res=1.7, stuff=dict(coal='felt'))
    zf = lambda x, y: (lambda q: q)(prof(y, [(0, .006), (.12, -.002), (.335, -.036)]) + prof(y, [(0, .116), (.08, .124), (.20, .112), (.335, .092)]) * np.clip(1 - np.abs(x / prof(y, [(.0, .104), (.06, .108), (.12, .119), (.20, .146), (.285, .178), (.335, .196)])) ** 2.6, 0, 1) ** (1 / 2.6))
    def brooch(P):
        q = (P - HC) / hk; x, y, z = q.T; o = z - zf(x, y); p = BRO(x, y); out = np.maximum(np.abs(x) / .0520 + np.abs(y - .128) / .0670 - 1.16, -1) * .05; d = smax(np.abs(o - .003) - .0055 - .0045 * sst(.0020, -.0015, p), smax(out, np.maximum(np.abs(x) - .0497, np.abs(y - .128) - .0656), .002), .002); return np.minimum(d, ell(q, (0, .128, zf(A([0.]), A([.128]))[0] + .006), (.0125, .0125, .0115))) * hk
    def broochp(t):
        q = (t['P'] - HC) / hk; x, y, z = q.T; p = BRO(x, y); k = value(t); c = mix(tone(k - .22, 'hide2'), gold(t, .08), sst(.0012, -.0008, p)); r = np.hypot(x, y - .128)
        for bx, by in ((0, .183), (0, .073), (.040, .128)): d = np.hypot(np.abs(x) - bx, y - by); c = mix(c, tone(.55 + .6 * k, 'orb'), sst(.0052, .0040, d)); 
        j = tone(.30 + .4 * k, 'orb'); j = mix(j, A([.90, .96, 1.]), sst(.0098, .0090, r)); j = mix(j, tone(.52 + 0 * k, 'orb'), sst(.0076, .0068, r)); j = mix(j, A([.03, .04, .16]), sst(.0040, .0032, r)); j = mix(j, A([1, 1, 1.]), sst(.0024, .0014, np.hypot(x + .0042, y - .1328))); on = sst(.0128, .0118, r); return glow(mix(c, j, on), .8 * on * sst(.0030, .0045, r))   # a stone against the evil eye
    add('brooch', brooch, H(-.06, .050, .05), H(.06, .21, .16), 900, Wt(Head=1), broochp, h=.0028, res=2.6, stuff=dict(orb='none'))
    def crest(P):   # a crescent, its foot between two curls, and a horn at each corner of the cap
        q = (P - HC) / hk; X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2] + .034], 1); x, y, z = X.T; r = np.hypot(x, y - 0.3900); m = smax(r - .066, .0510 - np.hypot(x, y - 0.4055), .004); d = smax(m * .9, np.abs(z) - .0110 * sst(.072, .035, r * 0 + np.abs(y - .44) * .0 + .03) - .0 , .004); cu = curve([(.004, 0.298, 0), (.036, 0.302, 0), (.052, 0.324, 0), (.034, 0.340, 0), (.022, 0.326, 0), (.034, 0.319, 0)], 26); d = blend(.004, d, tube(X, cu, [(0, .0125), (.5, .0100), (1, .0050)]))
        sp = smax(np.maximum(x / .016 + np.abs(y - 0.3220) / .046 - 1, -1) * .015, np.abs(z) - .010, .003); d = blend(.004, d, sp); d = blend(.006, d, rbox(X, (0, .294, 0), (.030, .012, .016), .005)); T, O, D = along(X, curve([(.030, 0.292, .030), (.085, 0.308, .034), (.140, 0.330, .030), (.178, 0.338, .016)], 20)); d = np.minimum(d, np.hypot(O[:, 1], O[:, 2]) - .0085)
        ho = cap(X, (.160, 0.308, -.006), (.285, 0.342, -.014), .0265, .0015); return blend(.008, d, smax(ho, .150 - x, .003)) * hk
    add('crest', crest, H(-.30, .265, -.085), H(.30, .470, .03), 1300, Wt(Head=1), lambda t: gold(t, .06), h=.0040, res=1.3)
    # ---- the flap of cloth: from the cap's corners down behind his shoulders
    def vq(P):
        q = P - HC; y = q[:, 1] / hk; th = np.arctan2(q[:, 0], -(q[:, 2] + .010)); w = prof(y, [(-.56, .215), (-.38, .205), (-.15, .165), (.08, .155), (.31, .196)]); b = prof(y, [(-.56, .290), (-.38, .245), (-.15, .180), (.08, .150), (.31, .105)]); r = np.hypot(q[:, 0] / hk, (q[:, 2] + .010) / hk); R = w * b / np.sqrt((b * np.sin(th)) ** 2 + (w * np.cos(th)) ** 2); v = np.clip((.31 - y) / .8, 0, 1); R = R + v * (.013 * np.sin(th * 7) + .005 * np.sin(th * 17 + 1)); hem = -.50 + .16 * (np.abs(th) / 1.7) ** 2 + .020 * np.abs(np.sin(th * 5.5)) + .014 * np.sin(th * 23); return th, r, y, R, v, np.minimum((1.66 - .10 * v - np.abs(th)) * np.maximum(r, .05), (y - hem)), hem
    def veil(P): th, r, y, R, v, e, hem = vq(P); return smax(smax(np.abs(r - R) * .80 - .0058, -e, .004), y - .315, .004) * hk
    def veilp(t): th, r, y, R, v, e, hem = vq(t['P']); q = t['P'] - HC; inn = sst(.1, -.2, (t['N'] * nrm(q * [1, 0, 1])).sum(1)); k = value(t) - .03; c = tone(k + .03 * np.sin(th * 7), 'coal'); c = mix(c, tone(k - .08, 'hide2'), .8 * inn); p = MEDAL(.5 + th * .80, .5 - (y + .22) / .22); c = rim(c, t, sst(.008, -.004, p) * (1 - inn) * (np.abs(th) < .7), .5); c = rim(c, t, np.maximum(sst(.0110, .0090, 1.66 * np.maximum(r, .05) - .10 * v * r - np.abs(th) * np.maximum(r, .05)), sst(.0026, .0014, np.abs(y - hem - .050)) + sst(.0026, .0014, np.abs(y - hem - .038))) * (1 - .0 * inn)); return c
    yv = lambda P: (P[:, 1] - HC[1]) / hk; add('veil', veil, H(-.25, -.60, -.33), H(.25, .33, .04), 1500, Wt(Head=lambda P: sst(.02, .22, yv(P)) + .01, Plume=lambda P: sst(.22, .02, yv(P)) * sst(-.36, -.12, yv(P)), PlumeTip=lambda P: sst(-.12, -.36, yv(P))), veilp, h=.0056, res=1.05)

def below(K, gold, rim, coal, leatherp, sec, wrap, py):
    J, add, Wt, value, metal, dy = K.J, K.add, K.Wt, K.value, K.metal, K.up; FL = .84
    # ------------------------------------------------------------ the sash: blue silk, wound three times; then a belt with a great gilt plate
    def sash(P): th, r = sec(P); y = P[:, 1] - dy; u = y - 1.055 - .020 * np.sin(th * 1. + .7); w = np.abs(np.sin(u * 82 + .55 * np.sin(th * 3 + 1))) ** .7; return smax(np.abs((r - .170 - .0120 * w - .010 * np.cos(u * 30)) * .80) - .014, np.abs(u) - .056, .012)
    def sashp(t): th, r = sec(t['P']); u = t['P'][:, 1] - dy - 1.055 - .020 * np.sin(th + .7); k = value(t) - .08; c = tone(k, 'lapis'); p = VINE(th * 1.9, .5 + (u - .010) / .050); c = rim(c, t, sst(.02, -.02, p) * sst(.026, .022, np.abs(u - .010)), .5); return rim(c, t, sst(.0030, .0018, np.abs(np.abs(u - .010) - .0285)))
    add('sash', sash, py(-.22, .97, -.18), py(.22, 1.14, .18), 1000, Wt(Hips=.8, Spine=.2), sashp, h=.0052, res=1.35)
    sk = A([-.118, 1.050 + dy, .128])
    add('knot', lambda P: blend(.010, ell(P, sk, (.038, .034, .030)), ell(P, sk + [.030, .012, .002], (.022, .030, .022)), ell(P, sk + [-.030, -.010, -.004], (.022, .026, .022))) + .0030 * np.sin((P[:, 0] * 1.2 + P[:, 1]) * 210), sk - .08, sk + .08, 260, Wt(Hips=1), lambda t: tone(value(t) - .04, 'lapis'), h=.005)
    def belt(P):
        th, r = sec(P); y = P[:, 1] - dy - .960 + .012 * np.cos(th); d = smax(np.abs((r - .186) * .8) - .0085 - .0030 * np.exp(-((np.abs(y) - .029) / .004) ** 2), np.abs(y) - .034, .005); q = P - BP; p = PLATE(.5 + q[:, 0] / .176, .5 - q[:, 1] / .158) * .16; out = np.maximum(np.abs(q[:, 0]) / .090 + np.abs(q[:, 1]) / .083 - 1.17, -1) * .07; z = q[:, 2] + 1.6 * q[:, 0] ** 2
        d = np.minimum(d, smax(np.abs(z) - .0085 - .0055 * sst(.003, -.003, p), smax(out, np.maximum(np.abs(q[:, 0]) - .083, np.abs(q[:, 1]) - .078), .004), .003)); return np.minimum(d, ell(P, BP + [0, 0, .010], (.0175, .0175, .014)))
    BP = py(0, .962, .157)
    def beltp(t):
        th, r = sec(t['P']); y = t['P'][:, 1] - dy - .960 + .012 * np.cos(th); q = t['P'] - BP; c = leatherp(t); c = rim(c, t, sst(.0225, .0245, np.abs(y))); c = mix(c, gold(t, .06), sst(.0120, .0105, np.hypot((th * 8 / pi - np.round(th * 8 / pi)) * r * pi / 8, y))); p = PLATE(.5 + q[:, 0] / .176, .5 - q[:, 1] / .158) * .16; on = (np.maximum(np.abs(q[:, 0]) / .090 + np.abs(q[:, 1]) / .083 - 1.17, 0) < .05) * (np.abs(q[:, 0]) < .086) * (q[:, 2] > -.040) * (np.abs(q[:, 1]) < .081) * (r > .1985 - .0 * r)
        g = mix(tone(value(t) - .20, 'hide2'), gold(t, .06), sst(.003, -.002, p)); j = mix(tone(.25 + .6 * value(t), 'orb'), A([1, 1, 1.]), sst(.005, .003, np.hypot(q[:, 0] + .005, q[:, 1] - .006))); on2 = sst(.018, .0165, np.hypot(q[:, 0], q[:, 1])); return glow(mix(mix(c, g, on * 1.), j, on2 * on), .5 * on2 * on)
    add('belt', belt, py(-.23, .87, -.18), py(.23, 1.05, .20), 1500, Wt(Hips=1), beltp, h=.0042, res=1.5, stuff=dict(orb='none'))
    # ------------------------------------------------------------ the coat's skirts: two long points in front, a split back; a blue apron and the end of the sash
    RS = [(.16, .345), (.30, .325), (.50, .285), (.70, .246), (.85, .214), (.95, .186), (1.02, .170)]
    def tq(P):
        th = np.arctan2(P[:, 0], P[:, 2] / FL); r = np.hypot(P[:, 0], P[:, 2] / FL); y = P[:, 1] - dy * .5; v = np.clip((.98 - y) / .7, 0, 1.2); a = np.abs(th); R = prof(y, RS) + v * (.016 * np.sin(th * 8 + .6) + .006 * np.sin(th * 19)); fr = sst(1.42, 1.36, a); hem = np.where(a < 1.20, .175 + 1.05 * np.maximum(a - .46, 0) ** 1.25 + .9 * np.maximum(.46 - a, 0), .300 + .10 * np.abs(np.sin(a * 3.2)) + .030 * np.abs(np.sin(a * 11)) + .22 * sst(2.3, 1.66, a))
        e = np.minimum(np.where(a < 1.20, np.minimum(a - .300 - .05 * v, 1.06 - a), np.minimum(a - 1.66, pi - .012 - .10 * v - a)) * r, (y - hem) * np.where(a < 1.20, .62, .9)); return th, r, y, R, v, e
    def tails(P): th, r, y, R, v, e = tq(P); return smax(smax(np.abs(r - R) * .80 - .0068 - .0025 * np.exp(-((e - .007) / .006) ** 2), -e, .005), y - .985, .006)
    def tailsp(t):
        th, r, y, R, v, e = tq(t['P']); inn = sst(.1, -.2, (t['N'] * nrm(t['P'] * [1, 0, 1])).sum(1)); a = np.abs(th); k = value(t) + .04 * v; c = tone(k - .03, 'coal'); c = mix(c, tone(k - .10, 'hide2'), inn); fr = (a < 1.20) * (1 - inn)
        p = MEDAL(.5 + (a - .62) * r / .15, .5 - (y - .64) / .20); q = VINE((y * 5.2), .5 + (e - .040) / .046); c = rim(c, t, sst(.02, -.02, q) * sst(.0255, .0215, np.abs(e - .040)) * fr * sst(.93, .88, y) * sst(.10, .22, y), .5); b = BALLS(th * 2.2, (y * 4.6) % 1); c = mix(c, tone(k + .07, 'hide2'), sst(.01, -.01, b) * (1 - inn) * (a > 1.30) * sst(.05, .07, e) * .9); d = sst(.24, .0, y - .17) * .35; c = mix(c, c * [.72, .64, .60], d); return rim(c, t, sst(.0105, .0085, e))
    def part(n):
        def f(P):
            th = np.arctan2(P[:, 0], P[:, 2] / FL); v = sst(.97 + dy, .74 + dy, P[:, 1]); s, c = np.sin(th), np.cos(th); k = sst(J['knee'][1] + .15, J['knee'][1] - .30, P[:, 1]); L = sst(-.25, .25, s) * sst(-.75, -.35, c); R = sst(.25, -.25, s) * sst(-.75, -.35, c); B = np.clip(1 - L - R, 0, 1)
            return dict(Hips=1 - v, SkirtL=v * L, SkirtR=v * R, SkirtB=v * B * (1 - .8 * k), SkirtBT=v * B * .8 * k)[n]
        return f
    add('tails', tails, A([-.42, .05, -.36]), A([.42, 1.10, .36]), 2700, Wt(**{n: part(n) for n in ('Hips', 'SkirtL', 'SkirtR', 'SkirtB', 'SkirtBT')}), tailsp, h=.0066, res=1.)
    def panel(x0, w, top, bot, zs, tat):
        C = curve([(x0[i], y + dy * .5, z) for i, (y, z) in enumerate(zs)], 26)
        def q(P): y = P[:, 1] - dy * .5; cx, cz = np.interp(y, C[::-1, 1] - dy * .5, C[::-1, 0]), np.interp(y, C[::-1, 1] - dy * .5, C[::-1, 2]); x = P[:, 0] - cx; n = noise(np.stack([P[:, 0] * 1., 0 * y, 0 * y], 1), 320) - .5; hem = bot + tat * np.maximum(1.15 * np.abs(np.sin(P[:, 0] * 95 + 1)) + 1.3 * n, 0) + .25 * tat * np.abs(x) / w; ww = w * (1 + .12 * (top - y) / (top - bot)); return x, y, P[:, 2] - cz - .008 * np.sin(x * 2 * pi / w * .9 + 1) * sst(top, bot + .1, y) + .9 * x * x, ww - np.abs(x), y - hem
        def f(P): x, y, z, e, h_ = q(P); return smax(smax(np.abs(z) * .9 - .0060 - .0022 * np.exp(-((e - .006) / .005) ** 2), np.maximum(-e, -h_ * .6), .004), y - top, .005)
        return q, f, C
    aq, apron, AC = panel((0, 0, .002, .004, 0), .066, .935, .250, ((.94, .164), (.80, .188), (.62, .206), (.42, .220), (.22, .228)), .085)
    def apronp(t):
        x, y, z, e, h_ = aq(t['P']); fr = sst(-.2, .2, t['N'][:, 2]); k = value(t) - .06; c = tone(k, 'lapis'); c = mix(c, tone(k - .12, 'coal'), 1 - fr); p = MEDAL(.5 + x / .100, .5 - (y - .585) / .205); q = VINE((y - .80) * 7, .5 + x / .075); c = rim(c, t, sst(.014, -.010, p) * fr, .5); c = rim(c, t, sst(.02, -.02, q) * (np.abs(y - .785) < .070) * (np.abs(x) < .040) * fr, .5); c = rim(c, t, np.maximum(sst(.0035, .0020, np.abs(e - .0125)), sst(.0026, .0014, np.abs(e - .0205))) * fr)
        for yy, w in ((.425, .0085), (.400, .0035), (.700, .0030)): c = rim(c, t, sst(w + .0012, w, np.abs(y - yy)) * fr)
        worn = sst(.40, .30, y); c = mix(c, tone(k - .02, 'hide2'), .55 * worn * sst(.35, .7, noise(t['P'], 26))); return mix(c, tone(k - .10, 'coal'), .65 * sst(.050, .0, h_))
    aw = lambda P: sst(.94 + dy * .5, .78 + dy * .5, P[:, 1]); al = lambda P: sst(.62 + dy * .5, .36 + dy * .5, P[:, 1])
    add('apron', apron, A([-.09, .24, .12]), A([.09, 1.01, .27]), 720, Wt(Hips=lambda P: 1 - aw(P), SkirtF=lambda P: aw(P) * (1 - al(P)), SkirtFT=lambda P: aw(P) * al(P)), apronp, h=.0050, res=1.5)
    bq, band, _ = panel((-.118, -.126, -.136, -.142), .034, 1.00, .36, ((1.01, .150), (.84, .188), (.62, .212), (.34, .232)), .045)
    def bandp(t):
        x, y, z, e, h_ = bq(t['P']); fr = sst(-.2, .2, t['N'][:, 2]); k = value(t) - .05; c = tone(k, 'lapis'); lw = sst(.560, .556, y); c = mix(c, tone(k + .05, 'hide2'), lw); q = VINE(y * 9., .5 + x / .046); c = rim(c, t, sst(.02, -.02, q) * (np.abs(x) < .0225) * fr * ((y < .535) * (y > .42) + (y > .64) * (y < .90)), .5); c = rim(c, t, sst(.0032, .0018, np.abs(e - .0060)) * fr)
        for yy in (.560, .600, .405): c = rim(c, t, sst(.0055, .0043, np.abs(y - yy)) * fr)
        return mix(c, tone(k + .16 * np.sign(np.sin(x * 900)), 'sack'), sst(.400, .396, y))
    add('band', band, A([-.20, .36, .11]), A([-.07, 1.09, .28]), 420, Wt(Hips=lambda P: sst(.78 + dy, 1.0 + dy, P[:, 1]), SashR=lambda P: sst(1.0 + dy, .78 + dy, P[:, 1])), bandp, h=.0048, res=1.5)
    # ------------------------------------------------------------ two daggers through the sash, the sabre, the quiver
    def hilt(o, d, L=.150, bow=.35):   # a yataghan's grip: no guard, and two ears at the end
        d = nrm(A(d, float)); u = nrm(A([0, 1., 0]) - d * d[1]); return curve([o - d * .10, o, o + d * L * .5 + u * .004, o + d * L + u * (-.006), o + d * (L + .030) - u * .030], 22), np.cross(d, u)
    HI = [hilt(py(-.115, 1.030, .158), (-.84, .42, .36)), hilt(py(-.150, .985, .140), (-.94, .10, .32), .165)]
    def hilts(P):
        d = np.full(len(P), 9.)
        for c, n in HI:
            T, O, D = along(P, c); w = O @ n; h_ = np.sqrt(np.maximum((O * O).sum(1) - w * w, 0)); r = prof(T, [(0, .019), (.38, .0185), (.55, .0165), (.78, .0205), (1, .024)]); d = np.minimum(d, (np.hypot(h_, w * 1.45) - r) * .85); d = np.minimum(d, smax(np.hypot(h_, w * 1.3) - .0265, np.abs(T - .40) * .30 - .0065, .003)); d = np.minimum(d, smax(np.hypot(h_, w * 1.3) - r - .0035, np.abs(np.abs(T - .64) - .07) * .30 - .0035, .002))
        return d
    def hiltp(t):
        k = value(t); c = tone(k + .02, 'hide2'); best = np.full(len(k), 9.)
        for co, n in HI:
            T, O, D = along(t['P'], co); r = np.sqrt((O * O).sum(1)); me = r < best; best = np.minimum(best, r); cc = mix(tone(k + .04, 'hide2'), tone(k - .04, 'bone'), sst(.52, .53, T) * 1.); cc = mix(cc, gold(t, .05), np.maximum(sst(.10, .085, np.abs(T - .34)), np.maximum(sst(.014, .011, np.abs(np.abs(T - .64) - .07)), sst(.93, .95, T)))); c = np.where(me[:, None], cc, c)
        return c
    lo, hi = around(np.concatenate([c for c, _ in HI]), .05); add('hilts', hilts, lo, hi, 760, Wt(Hips=1), hiltp, h=.0040, res=1.4, stuff=dict(bone='bone'))
    BL = curve([py(.205, 1.020, .175), py(.190, .985, .085), py(.212, .930, -.060), py(.245, .840, -.230), py(.285, .710, -.400), py(.325, .545, -.545)], 40); hl = curve([py(.205, 1.018, .170), py(.210, 1.040, .240), py(.200, 1.052, .300), py(.190, 1.030, .335)], 20); Bn = nrm(A([1., -.05, .25]))
    def sabre(P):   # the sheath of his sword, curved and worn edge up, with its grip and guard
        T, O, D = along(P, BL); w = O @ Bn; h_ = np.sqrt(np.maximum((O * O).sum(1) - w * w, 0)); d = (np.hypot(h_, w * 2.0) - prof(T, [(0, .030), (.5, .032), (.85, .038), (1, .020)])) * .72
        for a, l in ((.03, .016), (.24, .012), (.50, .012), (.93, .045)): d = np.minimum(d, smax((np.hypot(h_, w * 1.9) - prof(T, [(0, .034), (.5, .036), (.85, .042), (1, .024)])) * .74, np.abs(T - a) * .95 - l, .003))
        T, O, D = along(P, hl); d = np.minimum(d, (np.hypot(O[:, 0] * 1.35, np.hypot(O[:, 1], O[:, 2])) - prof(T, [(0, .019), (.6, .016), (.85, .021), (1, .024)])) * .85); g = hl[1]; d = np.minimum(d, blend(.004, cap(P, g + [0, .062, -.012], g + [0, -.062, .012], .0085), ell(P, g, (.019, .024, .017)), ell(P, g + [0, .066, -.013], (.012, .012, .012)), ell(P, g + [0, -.066, .013], (.012, .012, .012)))); return d
    def sabrep(t):
        P = t['P']; T, O, D = along(P, BL); d0 = np.sqrt((O * O).sum(1)); T1, O1, _ = along(P, hl); d1 = np.sqrt((O1 * O1).sum(1)); k = value(t); c = tone(k - .0, 'hide2'); s = (O * np.cross(D, Bn)).sum(1); p = VINE(T * 7.5, .5 + s / .060); c = rim(c, t, sst(.015, -.015, p) * ((T > .28) & (T < .46) | (T > .55) & (T < .80)) * (np.abs(s) < .026), .5); on = np.max([sst(l + .002, l, np.abs(T - a) * .95) for a, l in ((.03, .016), (.24, .012), (.50, .012), (.93, .045))], 0); c = mix(c, gold(t, .05), on); hlt = d1 < d0; cc = mix(tone(k + .02, 'bone'), gold(t, .05), np.maximum(sst(.22, .20, T1), sst(.90, .92, T1))); return np.where((hlt & (P[:, 2] > .170))[:, None], cc, c)
    lo, hi = around(np.concatenate([BL, hl]), .075); add('sabre', sabre, lo, hi, 1300, Wt(Hips=lambda P: sst(.02, .12, P[:, 2]) * .6 + .1, Blade=lambda P: 1 - .6 * sst(.02, .12, P[:, 2])), sabrep, h=.0048, res=1.2)
    qa, qb = py(-.215, 1.045, -.030), py(-.285, .600, -.205); QL = Limb(qa, qb, (-.75, .1, .55)); rg = np.random.default_rng(5); AR = [(rg.uniform(-.042, .042), rg.uniform(-.012, .012), rg.uniform(.19, .25), rg.uniform(-.10, .10)) for _ in range(8)]; K.quiver = (qa, -QL.y)
    def qq(P): q = P - QL.a; return q @ QL.x, q @ QL.y, q @ QL.z
    def quiver(P):
        x, y, z = qq(P); w = prof(y, [(0, .066), (.12, .056), (.30, .046), (.47, .034)]); d = smax((((np.abs(x / w) ** 3 + np.abs(z / .030) ** 3) ** (1 / 3)) - 1) * .028, np.maximum(-y - .35 * x - .006, y - .47), .007); d = np.minimum(d, smax((((np.abs(x / (w + .005)) ** 3 + np.abs(z / .034) ** 3) ** (1 / 3)) - 1) * .031, np.minimum(np.abs(y + .35 * x - .012) - .011, np.abs(y - .455) - .020), .003))
        for ax, az, l, tl in AR:
            dx, dz = x - ax + tl * y, z - az; d = np.minimum(d, smax(np.hypot(dx, dz) - .0042, np.maximum(-y - l, y - .02), .002)); fv = smax(np.minimum(np.abs(dx) + 9. * (np.abs(dz) > .019), np.abs(dz) + 9. * (np.abs(dx) > .019)) - .0026, np.maximum(np.hypot(dx, dz) - .018 * sst(-l, -l + .03, y), np.maximum(-y - l + .012, y + l - .105)), .002); d = np.minimum(d, fv)
        return d
    def quiverp(t):
        x, y, z = qq(t['P']); k = value(t); c = tone(k - .0, 'hide2'); w = prof(y, [(0, .066), (.12, .056), (.30, .046), (.47, .034)]); p = MEDAL(.5 + x / .105, .5 + (y - .150) / .20); v = VINE(y * 6, .5 + x / .050); c = rim(c, t, np.maximum(sst(.014, -.010, p), sst(.02, -.02, v) * (y > .27) * (y < .42) * (np.abs(x) < .025)) * (y > .03), .5); c = rim(c, t, np.maximum(np.maximum(sst(.0125, .0110, np.abs(y + .35 * x - .012)), sst(.0215, .0200, np.abs(y - .455))), sst(.0075, .0055, w - np.abs(x)) * (y > .03)))
        ar = y < -.35 * x - .006; fl = mix(tone(k + .10, 'bone'), tone(k, 'red'), sst(.012, .008, np.abs(((y * 1. + .165) % .2) - .0)) * 0 + (np.sin(y * 210) > .55) * .9); i = np.argmin([np.hypot(x - a + tl * y, (z - b)) for a, b, l, tl in AR], 0); r = np.min([np.hypot(x - a + tl * y, z - b) for a, b, l, tl in AR], 0); return np.where(ar[:, None], mix(tone(k + .06, 'wood'), fl, sst(.0045, .0055, r)), c)
    lo, hi = around([qa + (qa - qb) * .60, qb], .085); add('quiver', quiver, lo, hi, 1700, Wt(Hips=.25, Quiver=.75), quiverp, h=.0042, res=1.25, stuff=dict(bone='feather', red='feather'))

def limbs(K, gold, rim, coal, leatherp, bonep, py):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; U, F = Limb(Th, Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def legs(P, U=U, F=F):   # baggy trousers, gathered under the knee
            t, r, a = U(P); fo = .010 * np.sin(a * 5 + t * 3 + x) * sst(0, .5, t) + .007 * np.sin(t * 26 + 2 * np.sin(a * 2 + 1)) * sst(.35, .9, t); d = smax((r - prof(t, [(-.20, .115), (.05, .132), (.40, .140), (.72, .138), (.92, .114), (1.06, .080)]) - fo) * .84, np.maximum(-.22 - t, t - 1.10) * U.L, .02); t, r, a = F(P); e = smax((r - prof(t, [(-.14, .098), (0, .094), (.10, .080), (.20, .066)]) - .006 * np.sin(a * 11) * sst(-.1, .1, t)) * .88, np.maximum(-.20 - t, t - .22) * F.L, .012); return blend(.030, d, e)
        lo, hi = around([U.at(-.2), Kn, F.at(.22)], .165); add('trouser' + s, legs, lo, hi, 950, Wt(**{'Hips': lambda P, U=U: sst(.10, -.18, U(P)[0]), th_: lambda P, U=U, F=F: sst(-.18, .10, U(P)[0]) * sst(.12, -.10, F(P)[0]), sh_: lambda P, F=F: sst(-.10, .12, F(P)[0])}), lambda t, U=U: (lambda q: mix(tone(value(t) - .05, 'coal'), tone(value(t) + .03, 'coal'), sst(.0, .5, np.sin(q[2] * 14)) * .5))(U(t['P'])), h=.0074, res=.85)
        def boot(P, F=F, Kn=Kn, An=An, m=m):   # a leg of leather, straps, a knee plate with its points swept up, and a pointed foot
            t, r, a = F(P); d = smax((r - prof(t, [(.02, .082), (.20, .078), (.45, .070), (.75, .055), (1.05, .058)]) * (1 - .10 * np.cos(a) * sst(.1, .4, t)) - .0030 * np.sin(t * 52 + np.sin(a * 2)) * sst(.55, .8, t)) * .9, np.maximum(.16 - t, t - 1.12) * F.L, .008)
            for b in (.48, .66, .84): d = np.minimum(d, smax(r - prof(A([b]), [(.02, .082), (.45, .078), (.75, .064), (1.05, .064)])[0] * (1 - .10 * np.cos(a)), np.abs(t - b - .020 * np.sin(a)) * F.L - .0105, .004))
            top = .10 - .085 * np.exp(-((np.abs(a) - 0) / .30) ** 2) - .36 * np.maximum(np.cos(a - x * 1.15), 0) ** 9; R = prof(t, [(-.34, .190), (-.16, .142), (.06, .100), (.25, .086), (.42, .076)]) * (1 - .05 * np.cos(a)) + .008 * np.exp(-(a / .16) ** 2); low = .40 - .10 * np.abs(np.cos(a * 1.5)); g = smax(np.abs(r - R) * .9 - .0068 - .003 * np.exp(-(((t - top) * F.L - .007) / .005) ** 2), np.maximum(top - t, t - low) * F.L * .7, .004); d = np.minimum(d, g)
            q = (P - An) @ turnm(.30 * x, 0, 0); X, Y, Z = q.T; Y = Y + An[1]; w = prof(Z, [(-.085, .030), (-.03, .046), (.08, .052), (.16, .038), (.235, .008)]); tp_ = prof(Z, [(-.085, .085), (-.02, .115), (.05, .100), (.12, .066), (.20, .048), (.245, .052)]); bt = prof(Z, [(-.1, 0), (.14, .0), (.245, .026)]); f = smax((np.sqrt((X / w) ** 2 + (np.maximum(Y - .018, 0) / np.maximum(tp_ - .018, .01)) ** 2) - 1) * np.minimum(w, .04) * .8, np.maximum(bt - Y, np.maximum(-.088 - Z, Z - .245)), .006); return blend(.014, d, f)
        def bootp(t, F=F, Kn=Kn, An=An):
            P = t['P']; u, r, a = F(P); k = value(t) + .03; c = tone(k - .05, 'hide2'); top = .10 - .085 * np.exp(-(a / .30) ** 2) - .36 * np.maximum(np.cos(a - x * 1.15), 0) ** 9; R = prof(u, [(-.34, .190), (-.16, .142), (.06, .100), (.25, .086), (.42, .076)]) * (1 - .05 * np.cos(a)); low = .40 - .10 * np.abs(np.cos(a * 1.5)); on = (r > R - .012) * (u > top - .02) * (u < low + .012); e = np.minimum(u - top, low - u) * F.L * .8; g = tone(k + .02, 'hide2'); p = VINE(a * .95 + .25, .5 + (e - .028) / .036); g = rim(g, t, sst(.02, -.02, p) * sst(.019, .016, np.abs(e - .028)), .5); g = rim(g, t, sst(.0115, .0095, e)); c = np.where(on[:, None], g, c)
            for b in (.48, .66, .84): z = np.abs(u - b - .020 * np.sin(a)) * F.L; st = sst(.0115, .0100, z) * (r > .056) * (1 - on); c = dark(mix(c, tone(k - .16, 'hide2'), st), st, .3); c = mix(c, gold(t, .05), sst(.0125, .0110, np.maximum(z, np.abs(wrap_(a - x * .9)) * r)) * (1 - on))
            return mix(c, tone(k - .14, 'coal'), sst(.022, .014, P[:, 1]))
        lo, hi = around([F.at(-.25), An], .20); lo[1] = -.01; hi[2] = An[2] + .28; lo[0] -= .02; hi[0] += .02; add('boot' + s, boot, lo, hi, 1700, Wt(**{sh_: lambda P: sst(.085, .150, P[:, 1]), ft: lambda P: sst(.150, .085, P[:, 1])}), bootp, h=.0054, res=1.1)
def wrap_(a): return (a + pi) % (2 * pi) - pi

def arms(K, gold, rim, leatherp, bonep):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; steel = metal('steel', k0=-.20)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s
        def sleeve(P, U=U, F=F): t, r, a = U(P); fo = .006 * np.sin(t * 24 + 2 * np.sin(a + 1)) + .004 * np.sin(a * 6); d = smax((r - prof(t, [(-.15, .060), (.1, .068), (.5, .064), (.85, .060), (1.1, .052)]) - fo) * .88, np.maximum(-.22 - t, t - 1.12) * U.L, .012); t2, r2, a2 = F(P); return blend(.022, d, smax((r2 - .052 - .004 * np.sin(t2 * 40)) * .9, np.maximum(-.14 - t2, t2 - .30) * F.L, .01))
        def sleevep(t, U=U):
            u, r, a = U(t['P']); k = value(t); c = mix(tone(k - .02, 'coal'), tone(k - .16, 'lapis'), .35)
            for b, sl in ((.46, .06), (.60, -.05), (.74, .05)): z = np.abs(u - b - sl * np.sin(a)) * U.L; st = sst(.0125, .0110, z); c = dark(mix(c, tone(k, 'hide2'), st), st, .3); c = mix(c, gold(t), sst(.0022, .0010, np.abs(z - .0085)))
            return c
        lo, hi = around([U.at(-.2), El, F.at(.3)], .095); add('sleeve' + s, sleeve, lo, hi, 620, Wt(**{ua: lambda P, F=F: sst(.10, -.12, F(P)[0]), fa: lambda P, F=F: sst(-.12, .10, F(P)[0])}), sleevep, h=.0056, stuff=dict(lapis='wool'))
        side = 1.35 * x
        def brace(P, F=F):   # a laced leather guard, two straps, and a fin at the elbow
            t, r, a = F(P); top = .07 - .22 * np.maximum(np.cos(a - pi), 0) ** 6; R = prof(t, [(-.2, .078), (.05, .064), (.35, .058), (.80, .046), (1.0, .052)]); d = smax(np.abs(r - R) * .92 - .0062 - .0028 * np.exp(-((np.minimum(t - top, 1.0 - t) * F.L - .006) / .005) ** 2), np.maximum(top - t, t - 1.0) * F.L * .8, .004)
            for b in (.34, .56, .78): d = np.minimum(d, smax(r - prof(A([b]), [(.05, .072), (.35, .0665), (.80, .0545)])[0], np.abs(t - b) * F.L - .0095, .003)); q = P - F.at(b, *(A([np.sin(side), np.cos(side)]) * prof(A([b]), [(.05, .072), (.35, .0665), (.80, .0545)])[0])); d = np.minimum(d, rbox(P, F.at(b, *(A([np.sin(side), np.cos(side)]) * prof(A([b]), [(.05, .070), (.35, .0650), (.80, .0530)])[0])), (.0125, .0135, .0125), .004))
            return np.minimum(d, (r - prof(t, [(0, .050), (.9, .038)])) * .9 + 9. * (t > .97) + 9. * (t < .05))
        def bracep(t, F=F):
            u, r, a = F(t['P']); top = .07 - .22 * np.maximum(np.cos(a - pi), 0) ** 6; k = value(t) + .02; c = tone(k, 'hide2'); e = np.minimum(u - top, 1. - u) * F.L; z = wrap_(a - side - pi) * r; la = np.minimum(np.abs(np.abs(z) - .010 - .0 * z), 9); cr = np.abs(np.abs(((u * F.L / .020) % 1) - .5) * .020 * 2 - np.abs(z)) ; c = mix(c, tone(k - .28, 'coal'), sst(.0125, .0110, np.abs(z)) * .8); c = mix(c, tone(k + .18, 'sack'), sst(.0030, .0018, cr) * (np.abs(z) < .0150)); p = MEDAL(.5 + wrap_(a - side) * r / .075 * 0 + wrap_(a) * r / .075, .5 + (u - .45) * F.L / .17); c = rim(c, t, sst(.012, -.008, p) * (np.abs(wrap_(a)) < 1.1), .5)
            for b in (.34, .56, .78): st = sst(.0105, .0092, np.abs(u - b) * F.L); c = dark(mix(c, tone(k - .12, 'hide2'), st), st, .3); c = mix(c, gold(t, .06), sst(.0155, .0140, np.maximum(np.abs(u - b) * F.L, np.abs(wrap_(a - side)) * r)) * (r > .050))
            return rim(c, t, sst(.0105, .0085, e))
        lo, hi = around([F.at(-.2), F.at(1.)], .105); add('brace' + s, brace, lo, hi, 1150, Wt(**{fa: 1}), bracep, h=.0044, res=1.3)
        # a skeleton's hand, shut round a shaft; the right one wears steel claws and the archer's ring on its thumb
        a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; hs = S['hand']; K.grips[s] = (Wr + a * .088 * hs, a, g, p); R_ = np.stack([a, g, p], 1); claw = s == 'R'
        FG = []
        for i, gy in enumerate((-.043, -.0145, .0145, .043)):
            l = (.92, 1., 1.02, .96)[i]; FG.append([A(q, float) for q in ((.006, gy * .55, -.022), (.088, gy, -.040), (.124 * l, gy, -.014), (.126 * l, gy, .020), (.096, gy, .042)) + (((.060, gy, .036),) if not claw else ((.056, gy, .044), (.030, gy, .020)))])
        TH = [A(q, float) for q in ((.006, .040, -.008), (.044, .066, .022), (.080, .060, .050), (.108, .046, .060))]
        def bone(q, u, v, r, e=1.45): t_ = np.clip((q - u) @ (v - u) / ((v - u) @ (v - u)), 0, 1); return np.linalg.norm(q - u - t_[:, None] * (v - u), axis=1) - r * (.74 + (e - .74) * np.maximum(np.exp(-(t_ / .20) ** 2), np.exp(-((1 - t_) / .20) ** 2)))
        def hand(P):
            q = (P - Wr) @ R_ / hs; d = np.full(len(q), 9.)
            for f in FG:
                n = len(f) - 1
                for j in range(n):
                    if claw and j >= 4: tt = np.clip((q - f[4]) @ (f[6] - f[4]) / ((f[6] - f[4]) @ (f[6] - f[4])), 0, 1); d = smin(d, tube(q, curve(f[4:], 9), [(0, .0125), (.4, .0100), (1, .0012)]), .003); break
                    d = smin(d, bone(q, f[j], f[j + 1], (.0092, .0088, .0084, .0080, .0074)[j]), .0030)
            for u, v in zip(TH, TH[1:]): d = smin(d, bone(q, u, v, .0098), .003)
            for c_ in ((-.016, -.020, -.014), (-.018, .006, -.016), (-.014, .028, -.010), (-.034, -.010, -.006), (-.034, .014, -.006)): d = smin(d, ell(q, c_, (.0165, .0150, .0150)), .006)
            d = smin(d, cap(q, (-.07, 0, 0), (-.03, 0, -.004), .020, .022), .008)
            if claw: d = np.minimum(d, smax(ring_(q, TH[1] * .35 + TH[2] * .65, TH[2] - TH[1]), 0 * d - 1, .001))
            return d * hs
        def ring_(q, c, ax): n = nrm(ax); u = (q - c) @ n; r = np.linalg.norm(q - c - u[:, None] * n, axis=1); return smax(np.abs(r - .0150) - .0036, np.abs(u) - .0085, .002)
        def handp(t):
            q = (t['P'] - Wr) @ R_ / hs; c = bonep(t, .06)
            if claw:
                tip = np.min([tube(q, curve(f[4:], 9), [(0, .0125), (.4, .0100), (1, .0012)]) for f in FG], 0); c = mix(c, steel(t), sst(.0030, .0012, tip)); c = mix(c, gold(t, .08), sst(.0024, .0010, ring_(q, TH[1] * .35 + TH[2] * .65, TH[2] - TH[1])))
            return c
        lo, hi = around([Wr - a * .075, Wr + a * .14 * hs], .085 * hs); add('hand' + s, hand, lo, hi, 1250, Wt(**{ha: 1}), handp, h=.0036, res=1.5)
    # ------------------------------------------------------------ the bow: +X toward the target, +Y along it. The hand holds it at 0
    wW = Wt(Weapon=lambda P: sst(.26, .07, np.abs(P[:, 1])) + 1e-3, BowU=lambda P: sst(.07, .26, P[:, 1]), BowD=lambda P: sst(.07, .26, -P[:, 1])); BW = curve([(-.030, -.605, 0), (-.062, -.555, 0), (-.112, -.500, 0), (-.085, -.400, 0), (-.022, -.270, 0), (.018, -.140, 0), (.004, -.055, 0), (.004, .055, 0), (.018, .140, 0), (-.022, .270, 0), (-.085, .400, 0), (-.112, .500, 0), (-.062, .555, 0), (-.030, .605, 0)], 64); NK = A([-.088, .532, 0])
    def bowq(P): T, O, D = along(P, BW); n = O[:, 0] * D[:, 1] - O[:, 1] * D[:, 0]; return T, n, P[:, 2], np.abs(T - .5) * 2
    def bow(P):   # thin toward the target and wide across, but for the grip and the stiff tips
        T, n, z, s = bowq(P); a = prof(s, [(0, .0200), (.09, .0215), (.17, .0135), (.50, .0115), (.72, .0125), (.80, .0150), (1, .0085)]); b = prof(s, [(0, .0165), (.09, .0180), (.20, .0235), (.50, .0240), (.72, .0160), (.80, .0095), (1, .0075)]); d = (np.sqrt((n / a) ** 2 + (z / b) ** 2) - 1) * np.minimum(a, b) * .85; d = smax(d, np.abs(P[:, 1]) - .612, .004)
        for y in (.066, .440): d = np.minimum(d, smax((np.sqrt((n / (a + .0030)) ** 2 + (z / (b + .0030)) ** 2) - 1) * np.minimum(a, b), np.abs(np.abs(P[:, 1]) - y) - .0075, .002))
        return d
    def bowp(t):
        P = t['P']; T, n, z, s = bowq(P); k = value(t) + .03; back = sst(-.002, .003, n); c = mix(tone(k - .02, 'bone') * [.72, .62, .50], tone(k - .03, 'wine'), back); p = VINE(P[:, 1] * 6.4, .5 + z / .044); c = rim(c, t, sst(.02, -.02, p) * back * (np.abs(z) < .0205) * (s > .18) * (s < .70), .5); c = mix(c, tone(k, 'hide2'), sst(.135, .125, s)); tp_ = sst(.76, .78, s); c = mix(c, tone(k - .06, 'coal'), tp_); return rim(c, t, np.maximum(np.max([sst(.0085, .0070, np.abs(np.abs(P[:, 1]) - y)) for y in (.066, .440)], 0), sst(.965, .975, s)))
    add('bow', bow, (-.15, -.63, -.04), (.05, .63, .04), 1500, wW, bowp, h=(.0044, .0062, .0044), group=1, res=1.3, stuff=dict(wine='leather'))
    sx = -.115; up_ = lambda P: np.clip(np.abs(P[:, 1]) / NK[1], 0, 1)
    add('string', lambda P: np.minimum(cap(P, NK * [1, -1, 1], (sx, 0, 0), .0042), cap(P, NK, (sx, 0, 0), .0042)) - .0016 * (np.abs(P[:, 1]) < .035), (-.14, -.56, -.02), (-.07, .56, .02), 260, Wt(BowU=lambda P: up_(P) * (P[:, 1] > 0), BowD=lambda P: up_(P) * (P[:, 1] <= 0), String=lambda P: 1 - up_(P)), lambda t: mix(tone(value(t) + .16, 'bone'), tone(value(t), 'red'), (np.abs(t['P'][:, 1]) < .032) * 1.), h=(.0034, .010, .0034), group=1, res=.6, stuff=dict(bone='none'))
    def arrow(P):   # a long light war arrow: a narrow steel head and low feathers
        q = P - [sx, 0, 0]; X = q[:, 0]; r = np.hypot(q[:, 1], q[:, 2]); an = np.arctan2(q[:, 1], q[:, 2]); d = smax(r - .0060, np.maximum(-X, X - .60), .002); h_ = smax(np.abs(q[:, 1]) - prof(X, [(.585, .0075), (.615, .0160), (.690, .0005)]), np.maximum(np.abs(q[:, 2]) - prof(X, [(.585, .0075), (.615, .0070), (.690, .0010)]), np.maximum(.580 - X, X - .690)), .002); f = np.abs(((an / (2 * pi) * 3 + .25) % 1) - .5) * 2 * pi / 3 * np.maximum(r, .004); w = smax(f - .0026, np.maximum(r - prof(X, [(.025, .008), (.050, .024), (.150, .018), (.175, .006)]), np.maximum(.022 - X, X - .175)), .002); return np.minimum(d, np.minimum(h_, w))
    add('arrow', arrow, (sx - .01, -.03, -.03), (sx + .70, .03, .03), 620, Wt(Arrow=1), lambda t: (lambda X: np.where((X > .583)[:, None], steel(t), np.where((X < .18)[:, None] & (np.hypot(t['P'][:, 1], t['P'][:, 2]) > .0068)[:, None], mix(tone(value(t) + .12, 'bone'), tone(value(t), 'red'), (np.abs(X - .10) < .012) * 1.), tone(value(t) + .08, 'wood'))))(t['P'][:, 0] - sx), h=(.0050, .0036, .0036), group=1, res=.9, stuff=dict(bone='feather', red='feather'))

if __name__ == '__main__': finish('Osman', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1280, 1024)))
