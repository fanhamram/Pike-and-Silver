"""Osman, a janissary who died at his post and went on serving: a plain iron Kipchak war mask over his skull, and bare ribs with his soul burning behind them.
python osman.py out.pkl [final]

From the references. Janissaries wore the bork: a tall cap of white felt, its top folded over and hanging down the back like a sleeve, with a gold-worked band round the brow and
a brass holder at the front, for the spoon that was their company's badge and, on great days, for a plume of bird-of-paradise feathers so long that it curved over the head and fell
behind. Their long coats had the front corners turned up and tucked into the sash, which shows the lining and leaves the legs free to march. Officers' kaftans were edged with fur,
fastened with bars of braid, and had sleeves that hung empty behind the arms; the three balls and two waves on the cloth (cintamani) were for the brave. Wide striped sash, baggy
trousers, yellow boots, a sabre (kilij) at the left. The Kipchak masks of the steppe (Kovali, Lipovets) are of plain iron with a man's face: a very large hooked nose, open almond
eyes, a small shut mouth, bronze ears with a ring through them, and a hook at the brow to hang it by. Ottoman archers hung a flat quiver at the right hip, wore a steel guard on the
bow arm and drew with the thumb, which wore a ring. Their bow is the shortest of the Asian bows: horn on the belly, sinew on the back, stiff tips bent forward, a swollen grip.
A ribcage is egg-shaped, narrow at the top; ribs leave the spine level, dive at the sides, and the lower ones rise again in gristle to the breastbone."""
from common import *
from kratt import tube, turnm
from face import Face, inside, ringed
from ornament import VINE, PLATE, MEDAL, BALLS
S = dict(hand=1.02, head=1.10, leg=1.13, wide=.97, arm=1.03, sunk=0., tris=.66)
RAMPS['gilt'] = ['1c0c14', '4a2818', '8a5a22', 'c08a34', 'e6bc5c', 'fae6a0', 'fffbe0']; RAMPS['iron'] = ['1a110c', '42301f', '785a40', 'a8825e', 'd4a47c', 'f2c49c', 'ffdcb4']; RAMPS['coal'] = ['0d0b18', '1a1829', '2a2942', '3f3e5e', '5b5b80', '8888a8', 'c6c6dc']
RAMPS['hide2'] = ['0e060d', '1f1013', '37201b', '563525', '7e533a', 'ad825c', 'dfc298']; RAMPS['soul'] = ['043048', '067088', '10b0bc', '3ee4dc', '92fcec', 'd4fff6', 'ffffff']; RAMPS['madder'] = ['1c0612', '460c1c', '7a1824', 'a82a2a', 'c84838', 'e07a5a', 'f8c4a4']
RAMPS['saffron'] = ['3a1410', '7c3c14', 'b86c18', 'e09a28', 'f4c048', 'fce088', 'fff6d0']; RAMPS['sky'] = ['0c1424', '1b2e46', '2e4e6c', '4a7694', '74a2b8', 'aaccd6', 'e0f0f2']; RAMPS['felt'] = ['3c3040', '6e6068', 'a09088', 'cabca8', 'e8dcc6', 'f8f0e0', 'ffffff']; RAMPS['sable'] = ['0a0608', '1a100f', '30201a', '4e3628', '74543e', 'a0805e', 'd8bc98']
from surface import MATERIAL; MATERIAL.update(gilt='gold', iron='rust', coal='wool', hide2='leather', soul='none', madder='wool', saffron='damask', sky='wool', felt='felt', sable='hair')
GOLD = 'gilt'

def build():
    def more(J, HC):
        h, c = J['hips'], J['chest']; k = S['head']
        return [('Plume', 'Head', HC + A([0, .40, -.14]) * k), ('PlumeTip', 'Plume', HC + A([0, .02, -.225]) * k), ('Feather', 'Head', HC + A([0, .30, .12]) * k), ('FeatherMid', 'Feather', HC + A([0, .68, -.06]) * k), ('FeatherTip', 'FeatherMid', HC + A([0, .50, -.36]) * k), ('SkirtB', 'Hips', h + A([0, .0, -.12])), ('SkirtL', 'Hips', h + A([.13, .0, .03])), ('SkirtR', 'Hips', h + A([-.13, .0, .03])),
                ('SkirtBT', 'SkirtB', h + A([0, -.38, -.22])), ('SashR', 'Hips', h + A([-.115, .0, .145])), ('SleeveL', 'Chest', c + A([.27, .14, -.10])), ('SleeveR', 'Chest', c + A([-.27, .14, -.10])), ('Blade', 'Hips', h + A([.17, .02, .05])), ('Quiver', 'Hips', h + A([-.20, .0, -.05])), ('BowU', 'Weapon', A([.005, .09, 0.])), ('BowD', 'Weapon', A([.005, -.09, 0.])), ('String', 'Weapon', A([-.115, 0, 0.])), ('Arrow', 'String', A([-.115, 0, 0.]))]
    K = kit(S, more); J, HC, H, hk, add, Wt, cloth, metal, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.cloth, K.metal, K.value, K.up; py = lambda x, y, z: A([x, y + dy, z])
    def sec(P, f=.78): return np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f)
    gold = lambda t, k0=0.: metal(GOLD, k0=k0 - .02)(t)
    def rim(c, t, e, k=.34): return dark(mix(c, gold(t, .06), e), e, k)   # gold, with a drawn line where it meets the rest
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
    # ------------------------------------------------------------ his neck: bare bones
    NC = curve([py(0, 1.525, -.075), py(0, 1.585, -.050), H(0, -.045, -.030)], 20); NV = [NC[int(i)] for i in np.linspace(1, 18, 6)]
    def neck(P):
        d = tube(P, NC, [(0, .019), (1, .021)]); X = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)
        for c in NV: d = np.minimum(d, blend(.006, smax(np.hypot(P[:, 0], (P[:, 2] - c[2]) * 1.05) - .0285 + .005 * np.cos((P[:, 1] - c[1]) * 120), np.abs(P[:, 1] - c[1] + .15 * (P[:, 2] - c[2])) - .0125, .007), cap(X, c + [.012, .002, -.008], c + [.042, -.004, -.014], .0085, .0065), cap(P, c + [0, 0, -.015], c + [0, -.010, -.046], .0085, .0060)))
        return d
    add('neck', neck, py(-.06, 1.48, -.15), H(.06, .0, .03), 700, Wt(Neck=lambda P: sst(1.52 + dy, 1.58 + dy, P[:, 1]) + .01, Chest=lambda P: sst(1.58 + dy, 1.52 + dy, P[:, 1])), lambda t: bonep(t, .04), h=.0046)
    # ------------------------------------------------------------ the kaftan: madder red, open from the neck to the sash, with bars of braid down both edges
    tp = [(.92, .172), (1.02, .160), (1.10, .158), (1.20, .174), (1.30, .194), (1.40, .206), (1.48, .198), (1.54, .156), (1.585, .110)]
    def open_(y): return prof(y - dy, [(1.050, .010), (1.085, .036), (1.15, .088), (1.25, .134), (1.35, .152), (1.45, .150), (1.55, .112)])
    BARS = (1.130, 1.190, 1.250, 1.310, 1.370)
    def spots(u, y): return BALLS(u, y % 1)   # three balls and two waves
    def coat(P):
        th, r = sec(P); y = P[:, 1]; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); b = (r - prof(y - dy, tp)) * .80; b = blend(.045, b, cap(X, py(.08, 1.49, -.01), J['shoulder'], .062, .070)); fo = .0045 * np.sin(y * 70 + 3 * np.sin(th * 2)) * sst(1.22 + dy, 1.06 + dy, y)
        g = np.where(P[:, 2] > 0, open_(y) - X[:, 0], -9.); e = -g; bar = np.max([sst(.0085, .0045, np.abs(y - q - dy)) for q in BARS], 0) * sst(.125, .118, e) * (P[:, 2] > 0); d = np.abs(b - fo) - .0085 - .0030 * bar; return smax(smax(d, g, .005), np.maximum(y - 1.585 - dy, 1.0 + dy - y), .006)
    def coatp(t):
        P = t['P']; th, r = sec(P); y = P[:, 1]; e = np.where(P[:, 2] > 0, np.abs(P[:, 0]) - open_(y), 9.); inn = sst(.1, -.2, (t['N'] * nrm(P * [1, 0, 1.3])).sum(1)); k = value(t); out = 1 - inn; c = tone(k - .02, 'madder'); p = spots(th * 1.27 + .25, (y - dy - 1.0) * 3.6); c = mix(c, tone(k + .10, 'saffron'), sst(.008, -.008, p) * out * (e > .14)); c = mix(c, tone(k - .22, 'hide2'), inn)
        for q in BARS:   # braid, with a knot at its end
            z = np.abs(y - q - dy); bar = sst(.0078, .0062, z) * sst(.118, .114, e) * out; c = dark(mix(c, tone(k + .10 + .12 * np.sin(e * 900 + np.sign(y - q - dy) * 1.2), 'saffron'), bar), bar, .4); c = rim(c, t, sst(.0125, .0110, np.hypot(np.minimum(e - .120, 9), y - q - dy)) * out)
        return lamp(t, c, .26, .50 * inn)
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.00 + dy, P[:, 1]), Spine=lambda P: sst(1.00 + dy, 1.12 + dy, P[:, 1]) * sst(1.30 + dy, 1.17 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.17 + dy, 1.30 + dy, P[:, 1]))
    add('coat', coat, py(-.34, .98, -.21), py(.34, 1.60, .21), 1900, wT, coatp, h=.0052, res=1.25, stuff=dict(saffron='wool'))
    def on_coat(y): r = float(prof(A([y]), tp)[0]); x = float(open_(A([y + dy]))[0]) + .006; return py(x, y, .78 * np.sqrt(max(r * r - x * x, 0)) + .006)
    FU = curve([on_coat(y) for y in (1.075, 1.14, 1.22, 1.31, 1.40, 1.48)] + [py(.128, 1.560, .048), py(.118, 1.600, -.020), py(.070, 1.612, -.085), py(0, 1.614, -.108)], 46)
    def fur(P):   # sable, from the sash up each edge and round behind his neck
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); T, O, D = along(X, FU); u = nrm(X * [1, 0, 1.2] + [0, .5 * sst(1.50 + dy, 1.60 + dy, 0) + .0, 0] + np.outer(sst(1.46 + dy, 1.60 + dy, P[:, 1]), [0, .30, 0])); h_ = (O * u).sum(1); r = np.sqrt(np.maximum((O * O).sum(1) - h_ * h_, 0) + (1.45 * h_) ** 2); n = noise(P * [1, .55, 1], 62) - .5; m = noise(P * [1, .6, 1], 170) - .5; return (r - prof(T, [(0, .018), (.12, .030), (.50, .044), (.75, .056), (1, .060)]) - .016 * n - .016 * m) * .60
    def furp(t): k = value(t); n = .45 * noise(t['P'] * [1, .28, 1], 120) + .55 * noise(t['P'] * [1, .22, 1], 290) - .5; return tone(k - .14 + .36 * n + .12 * sst(-.1, .5, t['cv']), 'sable')
    add('fur', fur, py(-.24, 1.03, -.19), py(.24, 1.69, .22), 1700, Wt(Chest=lambda P: sst(1.14 + dy, 1.30 + dy, P[:, 1]) + .02, Spine=lambda P: sst(1.30 + dy, 1.14 + dy, P[:, 1])), furp, h=.0062, res=1.1)
    head(K, gold, rim, bonep); below(K, gold, rim, sec, py); limbs(K, gold, rim, py); arms(K, gold, rim, bonep)
    return K

def head(K, gold, rim, bonep):
    HC, H, hk, add, Wt, value, metal, dy = K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal, K.up
    # the mask. All of it in centimetres, as in face.py: the eyes are at height 2.6. A smith's idea of a stern man, hammered out of one sheet of iron: no gilding, no inlay
    MOVE = {10: (0, 8.6, 4.4), 152: (0, -9.6, 4.8), 377: (1.1, -9.3, 4.5), 400: (2.5, -8.4, 3.5), 1: (0, -2.05, 9.3), 2: (0, -2.75, 6.1), 358: (1.55, -1.75, 4.9), 327: (1.15, -2.45, 5.5), 168: (0, 3.5, 6.2), 6: (0, 1.5, 8.5), 0: (0, -4.25, 5.95), 17: (0, -6.0, 5.75), 291: (1.75, -5.0, 4.9), 13: (0, -4.95, 5.6), 14: (0, -5.2, 5.6),
            397: (5.1, -5.5, .3), 288: (6.0, -3.6, -1.7), 365: (4.0, -7.1, 1.7), 454: (7.1, .7, -2.2), 356: (7.2, 2.6, -1.9), 345: (6.4, .4, 2.3), 362: (1.55, 2.05, 3.9), 263: (5.40, 2.95, 2.7), 386: (3.45, 3.5, 4.0), 374: (3.5, 1.75, 3.9), 285: (1.25, 3.75, 6.1), 334: (4.2, 5.5, 5.0), 300: (6.4, 5.2, 2.7)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.2), (7.4, 9.0, 8.6)), ell(X, (0, -3.6, -.6), (5.0, 4.6, 4.6)))
    FC = Face(H(0, .006, .050), .0116 * hk, MOVE, crown); sm = .0116 * hk; cm = FC.cm
    sym = lambda p: A(p + [(-x, y) for x, y in p[::-1]], float)
    EDGE = ringed(sym([(.1, 9.0), (5.2, 8.9), (7.9, 7.4), (8.3, 2.6), (7.9, -1.4), (6.2, -4.8), (4.5, -7.6), (2.3, -9.5), (.25, -10.1)]), 200)
    EYES = ringed(A([(1.50, 1.98), (2.2, 2.55), (3.3, 3.08), (4.4, 3.22), (5.45, 2.88), (4.6, 2.05), (3.4, 1.62), (2.3, 1.58)], float), 100)
    line = lambda *p: curve([(x, y, 0) for x, y in p], 40)
    BROW = line((.30, 1.1), (.70, 2.75), (1.75, 3.90), (3.5, 4.85), (5.2, 5.20), (6.7, 4.70)); TASH = line((.05, -3.35), (1.2, -3.55), (2.6, -4.05), (4.0, -4.95), (4.9, -6.3), (5.0, -7.7)); CHEEK = line((1.9, -.2), (2.7, -2.0), (3.3, -3.1)); CUT = line((1.0, 7.4), (1.9, 5.2), (2.6, 3.6), (3.3, 1.2), (4.2, -1.2), (4.7, -2.4))
    def rim_(X): return np.maximum(inside(X[:, :2], EDGE), -2.2 + .25 * np.sin(X[:, 1] * .45) - X[:, 2])   # how far past its edge: round the face in front, and straight down before the ears at the sides
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1)), O[:, 1]
    def relief(q, X):
        "signed distances, in centimetres: to the brow, to the moustache (and how far along it), to the crease of the cheek, to the sword cut"
        T, d, _ = two(X, BROW); b = d - prof(T, [(0, .10), (.2, .36), (.5, .52), (.8, .40), (1, .08)]); T, d, _ = two(X, TASH); m = d - prof(T, [(0, .42), (.2, .62), (.5, .58), (.8, .36), (1, .05)]); Tc, c, _ = two(X, CHEEK); Ts, s, _ = two(q, CUT); return b, m, T, c, s / prof(Ts, [(0, .02), (.2, .20), (.45, .26), (.85, .20), (1, .02)])
    def mq(P): q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return q, X
    EA = A([7.25, 1.0, -1.9])
    def ears(X): e = smax(ell(X, EA, (.62, 1.75, 1.05)), -ell(X, EA + [.55, .15, .10], (.45, 1.05, .55)), .15); e = np.minimum(e, ell(X, EA + [.1, -1.55, .15], (.40, .45, .42))); return e, ring(X, EA + [.25, -2.75, .15], (1., 0, .15), .85, .17)
    def mask(P):
        q, X = mq(P); raw = FC.raw(q); near = (np.abs(raw) < 1.8) & (X[:, 2] > -3.2); d = np.maximum(np.abs(raw) - .3, -X[:, 2] - 3.); Y = X[near]; Q = q[near]; r = raw[near]; b, m, T, c, s = relief(Q, Y)
        r = r - .34 * sst(.16, -.30, b) - .46 * sst(.10, -.5, m) + .07 * np.sin(two(Y, TASH)[2] * 16 + 1) * (m < 0) + .16 * np.exp(-(c / .22) ** 2) - .10 * np.exp(-((np.abs(inside(Y[:, :2], EYES)) - .18) / .16) ** 2) + .16 * np.exp(-((Y[:, 1] + 5.08) / .15) ** 2) * (Y[:, 0] < 1.55) + .15 * np.exp(-(s / .8) ** 2) - .07 * np.exp(-((s - 1.6) / .6) ** 2)
        e = rim_(Y); r = r - .10 * np.exp(-((e - .30) / .20) ** 2) + .05 * (noise(P[near], 42) - .5); o = smax(np.abs(r - .06) - .27, -e, .10); o = smax(o, inside(Y[:, :2], EYES), .08); d[near] = o
        ea, rg = ears(X); hook = np.minimum(rbox(X, (0, 7.4, 4.75), (.42, 1.1, .35), .12), ring(X, (0, 6.35, 5.35), (1., 0, 0), .36, .15)); return np.minimum(np.minimum(d, hook), np.minimum(ea, rg)) * sm * .88
    def maskp(t):
        q, X = mq(t['P']); b, m, T, c_, s = relief(q, X); k = value(t); fr = X[:, 2] > -1; c = metal('iron', k0=.02)(t); pat = sst(.46, .70, noise(t['P'], 30) + .5 * (noise(t['P'], 95) - .5)); c = mix(c, c * [.66, .62, .66], .50 * pat); c = mix(c, tone(k - .02, 'rust') * [.9, .85, .85], .55 * sst(.62, .80, noise(t['P'], 55)) * sst(.85, .45, t['ao']))
        c = mix(c, c * [.34, .32, .42], .75 * np.exp(-((inside(X[:, :2], EYES) + .25) / .32) ** 2) * fr); hair = .5 + .5 * np.sin(two(X, TASH)[2] * 16 + 1); dk = tone(.06 + .30 * k + .16 * hair, 'iron'); c = mix(c, dk, .85 * sst(.05, -.10, m) * fr); c = mix(c, c * [.35, .33, .42], .8 * np.exp(-((m - .10) / .12) ** 2) * fr)
        ch = .5 + .5 * np.sin(X[:, 0] * 13 + X[:, 1] * 7); c = mix(c, tone(.10 + .32 * k + .16 * ch, 'iron'), .8 * sst(.04, -.10, b) * fr); c = mix(c, c * [.40, .38, .46], .7 * np.exp(-((b - .09) / .10) ** 2) * fr); c = mix(c, c * [.45, .42, .50], .6 * np.exp(-(c_ / .18) ** 2) * fr); c = mix(c, c * [.30, .26, .34], .85 * np.exp(-((X[:, 1] + 5.08) / .11) ** 2) * (X[:, 0] < 1.6) * fr)
        c = mix(c, tone(k + .34, 'iron'), .8 * np.exp(-(s / .75) ** 2) * fr); c = mix(c, c * [.4, .38, .46], .6 * np.exp(-((s - 1.25) / .25) ** 2) * fr)   # bare metal in the cut
        hi = np.exp(-(q[:, 0] / .32) ** 2) * sst(-2.6, -1.4, q[:, 1]) * sst(4., 2.6, q[:, 1]); c = mix(c, tone(k + .28, 'iron'), .5 * hi); e = rim_(X); dots = np.hypot(e - .55, (((np.arctan2(X[:, 0], X[:, 1] + 1) * 9) % 1) - .5) * .75); c = mix(c, c * [.38, .36, .44], sst(.20, .13, dots) * (X[:, 2] > -2)); ea, rg = ears(X); c = mix(c, metal('bronze', k0=-.06)(t), sst(.10, .04, np.minimum(ea, rg)) * sst(6.55, 6.75, X[:, 0]))
        return mix(tone(k - .30, 'iron') * [.7, .62, .62], c, np.maximum(sst(-.1, .1, FC.raw(q) + .12), X[:, 0] > 6.9))
    add('mask', mask, H(-.120, -.155, -.02), H(.120, .095, .165), 3000, Wt(Head=1), maskp, h=.0027, res=2.7, squash=(1, 1, .5), soft=.0035)
    def skull(P):   # bare bone behind the mask, with the jaw's angle and the hollow of the temple; two pits behind the eye holes
        q, X = mq(P); d = FC.raw(q) + .62; d = smax(d, -7.3 - q[:, 1] + .55 * np.maximum(2. - q[:, 2], 0), .8); d = blend(.5, d, cap(X, (5.9, -.6, -3.0), (5.3, -6.0, -1.2), .95, .85), cap(X, (5.3, -6.0, -1.2), (2.2, -8.6, 3.4), .85, .8), cap(X, (6.3, .2, -2.6), (6.0, .2, 2.0), .6)); d = smax(d, -ell(X, (7.4, 2.6, .2), (1.3, 1.9, 2.1)), .5); d = smax(d, -ell(X, (3.5, 2.5, 3.2), (2.25, 1.35, 1.9)), .25); return d * sm * .9
    def skullp(t):   # his eyes: a small cold light at the back of each
        q, X = mq(t['P']); c = bonep(t, .04); c = mix(c, c * [.5, .42, .45], .6 * sst(4.5, 7., q[:, 1])); r = np.hypot((X[:, 0] - 3.45) / 1.25, (X[:, 1] - 2.45) / .70); front = X[:, 2] > 0; c = mix(c, tone(value(t) - .3, 'coal'), front * sst(-.7, -1.4, inside(X[:, :2], EDGE))); c = mix(c, A([.012, .016, .04]), front * sst(2.3, 1.3, r)); f = front * sst(1.10, .15, r); c = mix(c, tone(.30 + .65 * f, 'soul'), sst(0, .45, f)); return glow(c, f)
    add('skull', skull, H(-.125, -.17, -.14), H(.125, .145, .125), 1100, Wt(Head=1), skullp, h=.0042, res=1.9)
    # ---- the cap of white felt, its top folded over behind and hanging like a sleeve; a band of gold work round the brow
    HW, HB, HZ = [(.02, .108), (.08, .1105), (.13, .1095), (.27, .102), (.37, .108), (.44, .116)], [(.02, .119), (.08, .122), (.13, .120), (.27, .100), (.37, .074), (.44, .050)], [(.02, .004), (.12, .000), (.27, -.018), (.37, -.040), (.44, -.074)]
    FL = curve([(0, .340, -.060), (0, .425, -.098), (0, .415, -.148), (0, .300, -.158), (0, .120, -.160), (0, -.120, -.190), (0, -.380, -.245)], 34)
    def low(z): return .061 - .075 * sst(.05, -.07, z)
    def hq(P): q = (P - HC) / hk; x, y, z = q.T; return q, x, y, z
    def hat(P):
        q, x, y, z = hq(P); w, b, zc = prof(y, HW), prof(y, HB), prof(y, HZ); r = (np.sqrt((x / w) ** 2 + ((z - zc) / b) ** 2) - 1) * np.minimum(w, b); l = low(z); r = r - .0060 * sst(.064, .058, y - l) * sst(-.004, .004, y - l) - .0030 * np.sin(y * 46 + 4 * np.sin(x * 16) + 6 * z) * sst(.16, .30, y); d = smax(r, np.maximum(l - y, y - .440), .020)
        T, O, D = along(q, FL); w2 = prof(T, [(0, .070), (.10, .092), (.20, .106), (.35, .104), (.6, .100), (1, .128)]); fo = .0060 * np.sin(x * 62 + 1) * sst(.3, .8, T) + .0035 * np.sin(T * 40 + x * 12) * sst(.1, .3, T); f = smax(np.abs(np.where(np.abs(D[:, 2]) > np.abs(D[:, 1]), O[:, 1], O[:, 2]) * 1. + fo + 1.4 * x * x * sst(.20, .5, T)) - prof(T, [(0, .016), (.12, .024), (.30, .017), (1, .0105)]), np.maximum(np.abs(x) - w2, np.maximum(-.02 - T, -.382 - y)), .010); f = np.where(np.sqrt((O * O).sum(1)) > .17, np.maximum(f, .05), f); return blend(.016, d, f) * hk * .80
    def hatp(t):
        q, x, y, z = hq(t['P']); k = value(t); T, O, D = along(q, FL); w, b, zc = prof(y, HW), prof(y, HB), prof(y, HZ); body = (np.sqrt((x / w) ** 2 + ((z - zc) / b) ** 2) < 1.14) & (y < .42); l = low(z); an = np.arctan2(x, z); c = tone(k + .03, 'felt'); st = sst(.52, .78, noise(t['P'], 10)); c = mix(c, c * [.86, .80, .74], .55 * st); c = mix(c, c * [.80, .72, .68], .5 * sst(.10, .0, y - l - .064) * body)
        u = y - l; bd = sst(.0655, .0640, u) * body; c = dark(mix(c, tone(k - .02, 'madder'), bd), bd, .5); p = VINE(an * 1.43 + .5, .5 + (u - .032) / .060); c = rim(c, t, sst(.02, -.02, p) * sst(.026, .023, np.abs(u - .032)) * body, .5); c = rim(c, t, np.maximum(sst(.0055, .0042, np.abs(u - .0045)), sst(.0042, .0030, np.abs(u - .0605))) * body)
        v = y + .382; hang = ~body & (z < -.13); c = mix(c, tone(k, 'madder'), sst(.0050, .0038, np.abs(v - .052)) * hang); c = mix(c, tone(k, 'madder'), sst(.0135, .0120, np.abs(v - .028)) * hang); return rim(c, t, sst(.0070, .0055, np.abs(v - .006)) * hang)
    yv = lambda P: (P[:, 1] - HC[1]) / hk; bk = lambda P: sst(-.122, -.145, (P[:, 2] - HC[2]) / hk)
    add('hat', hat, H(-.150, -.41, -.32), H(.150, .490, .150), 2300, Wt(Head=lambda P: 1 - bk(P) * sst(.42, .20, yv(P)) + .01, Plume=lambda P: bk(P) * sst(.42, .20, yv(P)) * sst(-.20, .06, yv(P)), PlumeTip=lambda P: bk(P) * sst(.06, -.20, yv(P))), hatp, h=.0056, res=1.6)
    # ---- the brass holder at his brow, and the company's spoon stuck in the band beside it
    zf = lambda x, y: prof(y, HZ) + prof(y, HB) * np.sqrt(np.clip(1 - (x / prof(y, HW)) ** 2, 0, 1)); pw = lambda y: prof(y, [(.060, .030), (.110, .032), (.150, .041), (.185, .030), (.235, .0215), (.300, .0170)])
    SA, SB = A([.066, .060, .0]), A([.083, .255, .0]); SA[2], SB[2] = [float(zf(A([p[0]]), A([p[1]]))[0]) + .012 for p in (SA, SB)]
    def spoon(q): d = cap(q, SA, SB, .0048, .0042); u = nrm(SB - SA); c = SB + u * .026; return np.minimum(d, smax(ell(q, c, (.0185, .0300, .0115)), -ell(q, c + [0, .001, .0085], (.0145, .0245, .0085)), .002))
    def brass(P):
        q, x, y, z = hq(P); o = z - zf(x, y); a = np.abs(x); e = pw(y) - a; d = smax(np.abs(o - .003) - .0055 - .0022 * np.exp(-((e - .0045) / .003) ** 2), np.maximum(-e, .058 - y), .002); d = smax(d, y - .300, .002); yy = np.clip(y, .15, .335); ax = np.stack([0 * x, yy, zf(0 * x, np.minimum(yy, .30)) + .016], 1); tb = np.linalg.norm(q - ax, axis=1) - prof(y, [(.15, .010), (.18, .0165), (.30, .0165), (.335, .0190)]) - .0030 * np.max([np.exp(-((y - v) / .0045) ** 2) for v in (.185, .245, .325)], 0); tb = smax(tb, y - .334, .003); return np.minimum(np.minimum(d, tb), spoon(q)) * hk * .9
    def brassp(t):
        q, x, y, z = hq(t['P']); c = gold(t, .10); e = pw(y) - np.abs(x); p = MEDAL(.5 + x / .066, .5 - (y - .116) / .086); eng = np.maximum(sst(.002, -.006, p) * (e > .007), sst(.0018, .0008, np.abs(e - .0085))) * (y < .172); c = mix(c, tone(value(t) - .20, GOLD), .85 * eng); return mix(c, tone(value(t) - .1, GOLD), .5 * sst(.55, .8, noise(t['P'], 40)))
    add('brass', brass, H(-.055, .050, .03), H(.120, .345, .170), 1300, Wt(Head=1), brassp, h=.0029, res=2.3)
    # ---- the plume: bird-of-paradise feathers, up out of the holder, over his head and down behind
    rg = np.random.default_rng(11); PL = []
    for i in range(9):
        s = (i - 4) / 4; l = 1 - .18 * abs(s) - .14 * rg.random() * (i != 4); up = .030 * np.cos(s * 1.6) + .022 * rg.uniform(-1, 1); pts = A([(0, .305, .082), (.10 * s * .35, .44, .100), (.10 * s * .7, .600 + up, .070), (.11 * s, .695 + up, -.045), (.13 * s, .675 + up, -.190), (.15 * s, .560 + .8 * up, -.310), (.17 * s, .390, -.380), (.18 * s, .200, -.410)]); c = curve(pts, 30); c = c[:max(int(30 * l), 20)]; PL.append((c, rg.uniform(-.7, .7) + s * .6))
    def strands(q):
        d = np.full(len(q), 9.); W = np.zeros(len(q)); TT = np.zeros(len(q))
        for c, a in PL:
            T, O, D = along(q, c); n = np.stack([0 * T, D[:, 2], -D[:, 1]], 1); s = O[:, 0] * np.cos(a) + (O * n).sum(1) * np.sin(a); h_ = np.sqrt(np.maximum((O * O).sum(1) - s * s, 0)); w = prof(T, [(0, .0050), (.12, .0100), (.45, .0290), (.75, .0330), (.90, .0210), (1, .001)]) * (1 + .05 * np.sin(T * 170 + 3 * np.sign(s))); e = (np.hypot(s / w, h_ / .0070) - 1) * .0062; me = e < d; W = np.where(me, np.abs(s), W); TT = np.where(me, T, TT); d = smin(d, e, .003)
        return d, W, TT
    def plume(P): return strands((P - HC) / hk)[0] * hk
    def plumep(t): d, w, T = strands((t['P'] - HC) / hk); k = value(t) + .04; br = .5 + .5 * np.sin(w * 900 - T * 260); c = mix(tone(k + .10 * br, 'madder'), tone(k + .04 + .12 * br, 'saffron'), sst(.62, .90, T + .05 * br)); return mix(c, tone(k - .1, 'hide2'), sst(.0032, .0012, w) * .22)
    bz = lambda P: along((P - HC) / hk, PL[4][0])[0]
    add('plume', plume, H(-.24, .150, -.49), H(.24, .790, .165), 3000, Wt(Head=lambda P: sst(.10, .02, bz(P)) + 1e-3, Feather=lambda P: sst(.02, .10, bz(P)) * sst(.55, .30, bz(P)), FeatherMid=lambda P: sst(.30, .55, bz(P)) * sst(.90, .60, bz(P)), FeatherTip=lambda P: sst(.60, .90, bz(P))), plumep, h=.0052, res=1.2, stuff=dict(madder='feather', saffron='feather', hide2='none'))

def below(K, gold, rim, sec, py):
    J, add, Wt, value, metal, dy = K.J, K.add, K.Wt, K.value, K.metal, K.up; FL = .84
    def stripes(c, k, u, out=1.):
        "the stripes along a sash, u across it in metres"
        v = (u / .046) % 1; z = lambda a, w: sst(w + .03, w, np.abs(v - a)) * out; c = mix(c, tone(k - .02, 'madder'), z(.22, .10)); c = mix(c, tone(k, 'sky'), np.maximum(z(.48, .035), z(.60, .035))); return mix(c, tone(k + .10, 'saffron'), z(.82, .05))
    # ------------------------------------------------------------ the sash: wide, striped, wound many times; its knot and its end at his right
    def sq(P): th, r = sec(P); y = P[:, 1] - dy; return th, r, y - 1.030 - .018 * np.sin(th + .7)
    def sash(P): th, r, u = sq(P); w = np.abs(np.sin(u * 62 + .7 * np.sin(th * 2 + 1) + .25 * np.sin(th * 5))) ** .7; return smax(np.abs((r - .174 + .10 * u - .0130 * w - .010 * np.cos(u * 22)) * .80) - .014, np.abs(u) - .082, .014)
    def sashp(t): th, r, u = sq(t['P']); k = value(t); return stripes(tone(k - .03, 'felt'), k, u + .010 * np.sin(th * 2 + 1) + .5)
    add('sash', sash, py(-.23, .92, -.19), py(.23, 1.14, .19), 1300, Wt(Hips=.8, Spine=.2), sashp, h=.0052, res=1.35, stuff=dict(felt='linen', saffron='wool'))
    sk = py(-.112, 1.030, .158); kn = lambda P: blend(.010, ell(P, sk, (.040, .038, .030)), ell(P, sk + [.034, .016, .0], (.026, .030, .022)), ell(P, sk + [-.030, -.016, -.006], (.024, .030, .022)))
    add('knot', lambda P: kn(P) + .0034 * np.sin((P[:, 0] * 1.3 + P[:, 1]) * 190), sk - .09, sk + .09, 320, Wt(Hips=1), lambda t: stripes(tone(value(t) - .03, 'felt'), value(t), (t['P'] - sk) @ A([.8, .6, 0]) + .5), h=.005, stuff=dict(felt='linen', saffron='wool'))
    BC = curve([py(-.118, 1.03, .165), (-.126, .90 + dy, .205), (-.140, .76 + dy * .8, .226), (-.150, .60 + dy * .6, .236)], 26)
    def bq(P): y = P[:, 1]; cx, cz = np.interp(y, BC[::-1, 1], BC[::-1, 0]), np.interp(y, BC[::-1, 1], BC[::-1, 2]); return P[:, 0] - cx, y, P[:, 2] - cz
    bot = BC[-1, 1]
    def band(P): x, y, z = bq(P); w = prof(y, [(bot, .047), (bot + .15, .044), (1.10, .030)]); fr = sst(bot + .066, bot + .058, y); z = z - .007 * np.sin(x * 120 + 1) * sst(1.05, .85, y); return smax(smax(np.abs(z) * .9 - .0062 + .0022 * fr, np.abs(x) - w + .006 * fr * (np.sin(x * 620) > 0), .004), np.maximum(y - 1.15, bot + .010 * np.abs(np.sin(x * 170)) - y), .005)
    def bandp(t): x, y, z = bq(t['P']); k = value(t); c = stripes(tone(k - .02, 'felt'), k, x + .5); u = y - bot; on = sst(.172, .168, u) * (u > .064); c = mix(c, tone(k - .02, 'madder'), on); c = rim(c, t, on * sst(.02, -.02, VINE(x * 10.6 + .5, .5 + (u - .118) / .070)) * (np.abs(u - .118) < .034), .5); c = rim(c, t, np.maximum(sst(.0045, .0032, np.abs(u - .168)), sst(.0055, .0040, np.abs(u - .066)))); return mix(c, tone(k + .04 + .16 * np.sign(np.sin(x * 620)), 'saffron'), u < .060)
    add('band', band, A([-.215, bot - .01, .12]), A([-.06, 1.17, .29]), 560, Wt(Hips=lambda P: sst(.80 + dy, 1.0 + dy, P[:, 1]), SashR=lambda P: sst(1.0 + dy, .80 + dy, P[:, 1])), bandp, h=.0050, res=1.6, stuff=dict(felt='linen', saffron='wool'))
    # ------------------------------------------------------------ the coat's skirts: the front corners turned up and tucked into the sash, so that the lining shows; long behind
    RS = [(.28, .400), (.45, .372), (.60, .345), (.74, .318), (.84, .292), (.91, .266), (.97, .236), (1.03, .200)]
    def tq(P):
        th = np.arctan2(P[:, 0], P[:, 2] / FL); r = np.hypot(P[:, 0], P[:, 2] / FL); y = P[:, 1] - dy * .5; v = np.clip((.98 - y) / .6, 0, 1.2); a = np.abs(th); hem = prof(a, [(0, 1.02), (.34, .985), (.62, .870), (.95, .690), (1.30, .520), (1.70, .400), (2.3, .330), (pi, .300)]); slope = (prof(a + .03, [(0, 1.02), (.34, .985), (.62, .870), (.95, .690), (1.30, .520), (1.70, .400), (2.3, .330), (pi, .300)]) - hem) / .03 / np.maximum(r, .1); eh = (y - hem) / np.sqrt(1 + slope ** 2)
        R = prof(y, RS) + v * (.018 * np.sin(th * 7 + .6) + .007 * np.sin(th * 17)) * sst(.5, 1.3, a); tw = .115 * sst(2.5, 1.5, a) + .012; return th, r, y, R, v, a, np.minimum(eh, (pi - .012 - .10 * v - a) * r), eh, tw
    def tails(P): th, r, y, R, v, a, e, eh, tw = tq(P); up = sst(.006, -.004, eh - tw) * (tw > .03); return smax(smax(np.abs(r - R - .005 * up) * .80 - .0068 - .0055 * up - .0045 * np.exp(-((eh - tw + .006) / .007) ** 2) * (tw > .03), -e, .006), y - 1.03, .006)
    def tailsp(t):
        th, r, y, R, v, a, e, eh, tw = tq(t['P']); inn = sst(.1, -.2, (t['N'] * nrm(t['P'] * [1, 0, 1])).sum(1)); out = 1 - inn; k = value(t) + .03 * v; c = tone(k - .02, 'madder'); p = spots(th * 1.27 + .25, (y - .30) * 3.6 + .15); c = mix(c, tone(k + .10, 'saffron'), sst(.008, -.008, p) * out); c = mix(c, tone(k - .02, 'saffron'), inn)
        up = sst(.001, -.001, eh - tw) * out * (tw > .03); lin = tone(k + .02, 'saffron'); z = np.abs(((eh * .7071 + th * .11) / .030) % 1 - .5) * 2; lin = mix(lin, tone(k - .14, 'saffron'), .55 * sst(.16, .06, z)); c = dark(mix(c, lin, up), up, .5); c = mix(c, c * [.55, .42, .42], .6 * sst(.018, .0, eh - tw) * (eh > tw) * out * (tw > .03)); c = rim(c, t, sst(.0050, .0035, np.abs(eh - tw + .010)) * out * (tw > .03))
        d = sst(.16, .0, eh) * sst(1.9, 2.5, a) * .4 * sst(.35, .7, noise(t['P'], 14)); c = mix(c, c * [.66, .58, .56], d); return rim(c, t, sst(.0120, .0100, e) * sst(1.3, 1.6, a))
    def part(n):
        def f(P):
            th = np.arctan2(P[:, 0], P[:, 2] / FL); v = sst(.97 + dy, .74 + dy, P[:, 1]); s, c = np.sin(th), np.cos(th); k = sst(J['knee'][1] + .15, J['knee'][1] - .30, P[:, 1]); L = sst(-.25, .25, s) * sst(-.75, -.35, c); R = sst(.25, -.25, s) * sst(-.75, -.35, c); B = np.clip(1 - L - R, 0, 1)
            return dict(Hips=1 - v, SkirtL=v * L, SkirtR=v * R, SkirtB=v * B * (1 - .8 * k), SkirtBT=v * B * .8 * k)[n]
        return f
    add('tails', tails, A([-.46, .30, -.40]), A([.46, 1.12, .40]), 2900, Wt(**{n: part(n) for n in ('Hips', 'SkirtL', 'SkirtR', 'SkirtB', 'SkirtBT')}), tailsp, h=.0066, res=1.1)
    # ------------------------------------------------------------ the sabre and the quiver
    BL = curve([py(.205, 1.020, .175), py(.190, .985, .085), py(.212, .930, -.060), py(.245, .840, -.230), py(.285, .710, -.400), py(.325, .545, -.545)], 40); hl = curve([py(.205, 1.018, .170), py(.210, 1.040, .240), py(.200, 1.052, .300), py(.190, 1.030, .335)], 20); Bn = nrm(A([1., -.05, .25]))
    def sabre(P):   # the sheath of his sword, curved and worn edge up, with its grip and guard
        T, O, D = along(P, BL); w = O @ Bn; h_ = np.sqrt(np.maximum((O * O).sum(1) - w * w, 0)); d = (np.hypot(h_, w * 2.0) - prof(T, [(0, .030), (.5, .032), (.85, .038), (1, .020)])) * .72
        for a, l in ((.03, .016), (.24, .012), (.50, .012), (.93, .045)): d = np.minimum(d, smax((np.hypot(h_, w * 1.9) - prof(T, [(0, .034), (.5, .036), (.85, .042), (1, .024)])) * .74, np.abs(T - a) * .95 - l, .003))
        T, O, D = along(P, hl); d = np.minimum(d, (np.hypot(O[:, 0] * 1.35, np.hypot(O[:, 1], O[:, 2])) - prof(T, [(0, .019), (.6, .016), (.85, .021), (1, .024)])) * .85); g = hl[1]; d = np.minimum(d, blend(.004, cap(P, g + [0, .062, -.012], g + [0, -.062, .012], .0085), ell(P, g, (.019, .024, .017)), ell(P, g + [0, .066, -.013], (.012, .012, .012)), ell(P, g + [0, -.066, .013], (.012, .012, .012)))); return d
    def sabrep(t):
        P = t['P']; T, O, D = along(P, BL); d0 = np.sqrt((O * O).sum(1)); T1, O1, _ = along(P, hl); d1 = np.sqrt((O1 * O1).sum(1)); k = value(t); c = tone(k - .02, 'hide2'); s = (O * np.cross(D, Bn)).sum(1); p = VINE(T * 7.5, .5 + s / .060); c = rim(c, t, sst(.015, -.015, p) * ((T > .28) & (T < .46) | (T > .55) & (T < .80)) * (np.abs(s) < .026), .5); on = np.max([sst(l + .002, l, np.abs(T - a) * .95) for a, l in ((.03, .016), (.24, .012), (.50, .012), (.93, .045))], 0); c = mix(c, gold(t, .05), on); hlt = d1 < d0; cc = mix(tone(k + .02, 'bone'), gold(t, .05), np.maximum(sst(.22, .20, T1), sst(.90, .92, T1))); return np.where((hlt & (P[:, 2] > .170))[:, None], cc, c)
    lo, hi = around(np.concatenate([BL, hl]), .075); add('sabre', sabre, lo, hi, 1300, Wt(Hips=lambda P: sst(.02, .12, P[:, 2]) * .6 + .1, Blade=lambda P: 1 - .6 * sst(.02, .12, P[:, 2])), sabrep, h=.0048, res=1.2)
    qa, qb = py(-.215, 1.045, -.030), py(-.285, .600, -.205); QL = Limb(qa, qb, (-.75, .1, .55)); rg = np.random.default_rng(5); AR = [(rg.uniform(-.042, .042), rg.uniform(-.012, .012), rg.uniform(.19, .25), rg.uniform(-.10, .10)) for _ in range(8)]; K.quiver = (qa, -QL.y)
    def qq(P): q = P - QL.a; return q @ QL.x, q @ QL.y, q @ QL.z
    def quiver(P):
        x, y, z = qq(P); w = prof(y, [(0, .066), (.12, .056), (.30, .046), (.47, .034)]); d = smax((((np.abs(x / w) ** 3 + np.abs(z / .030) ** 3) ** (1 / 3)) - 1) * .028, np.maximum(-y - .35 * x - .006, y - .47), .007); d = np.minimum(d, smax((((np.abs(x / (w + .005)) ** 3 + np.abs(z / .034) ** 3) ** (1 / 3)) - 1) * .031, np.minimum(np.abs(y + .35 * x - .012) - .011, np.abs(y - .455) - .020), .003))
        for ax, az, l, tl in AR:
            dx, dz = x - ax + tl * y, z - az; d = np.minimum(d, smax(np.hypot(dx, dz) - .0042, np.maximum(-y - l, y - .02), .002)); fv = smax(np.minimum(np.abs(dx) + 9. * (np.abs(dz) > .019), np.abs(dz) + 9. * (np.abs(dx) > .019)) - .0026, np.maximum(np.hypot(dx, dz) - .018 * sst(-l, -l + .03, y), np.maximum(-y - l + .012, y + l - .105)), .002); d = np.minimum(d, fv)
        return d
    def quiverp(t):
        x, y, z = qq(t['P']); k = value(t); c = tone(k + .02, 'hide2'); w = prof(y, [(0, .066), (.12, .056), (.30, .046), (.47, .034)]); p = MEDAL(.5 + x / .105, .5 + (y - .150) / .20); v = VINE(y * 6, .5 + x / .050); c = rim(c, t, np.maximum(sst(.014, -.010, p), sst(.02, -.02, v) * (y > .27) * (y < .42) * (np.abs(x) < .025)) * (y > .03), .5); c = rim(c, t, np.maximum(np.maximum(sst(.0125, .0110, np.abs(y + .35 * x - .012)), sst(.0215, .0200, np.abs(y - .455))), sst(.0075, .0055, w - np.abs(x)) * (y > .03)))
        ar = y < -.35 * x - .006; fl = mix(tone(k + .10, 'bone'), tone(k, 'red'), sst(.012, .008, np.abs(((y * 1. + .165) % .2) - .0)) * 0 + (np.sin(y * 210) > .55) * .9); i = np.argmin([np.hypot(x - a + tl * y, (z - b)) for a, b, l, tl in AR], 0); r = np.min([np.hypot(x - a + tl * y, z - b) for a, b, l, tl in AR], 0); return np.where(ar[:, None], mix(tone(k + .06, 'wood'), fl, sst(.0045, .0055, r)), c)
    lo, hi = around([qa + (qa - qb) * .60, qb], .085); add('quiver', quiver, lo, hi, 1700, Wt(Hips=.25, Quiver=.75), quiverp, h=.0042, res=1.25, stuff=dict(bone='feather', red='feather'))

def spots(u, y): return BALLS(u, y % 1)
def limbs(K, gold, rim, py):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; U, F = Limb(Th, Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def legs(P, U=U, F=F, x=x):   # very baggy trousers, bloused over the tops of his boots
            t, r, a = U(P); fo = .011 * np.sin(a * 6 + t * 3 + x) * sst(0, .5, t) + .006 * np.sin(t * 24 + 2 * np.sin(a * 2 + 1)) * sst(.45, 1., t); d = smax((r - prof(t, [(-.20, .055), (.0, .082), (.20, .114), (.40, .134), (.72, .138), (.95, .126), (1.08, .100)]) - fo) * .84, np.maximum(-.22 - t, t - 1.12) * U.L, .02); t, r, a = F(P); e = smax((r - prof(t, [(-.14, .112), (0, .122), (.13, .120), (.23, .100), (.31, .066)]) - .008 * np.sin(a * 9 + x) * sst(-.15, .1, t)) * .84, np.maximum(-.20 - t, t - .31) * F.L, .016); return blend(.035, d, e)
        def legsp(t, U=U, F=F): u, r, a = U(t['P']); k = value(t); w = np.abs(((a / (2 * pi) * 22) % 1) - .5) * 2; return mix(tone(k - .01, 'sky'), tone(k + .10, 'sky'), sst(.24, .12, w))
        lo, hi = around([U.at(-.2), Kn, F.at(.32)], .170); add('trouser' + s, legs, lo, hi, 1250, Wt(**{'Hips': lambda P, U=U: sst(.10, -.18, U(P)[0]), th_: lambda P, U=U, F=F: sst(-.18, .10, U(P)[0]) * sst(.14, -.10, F(P)[0]), sh_: lambda P, F=F: sst(-.10, .14, F(P)[0])}), legsp, h=.0074, res=.95)
        def boot(P, F=F, An=An, x=x):   # soft yellow leather, creased at the ankle, a little turned up at the toe
            t, r, a = F(P); d = smax((r - prof(t, [(.16, .076), (.32, .076), (.50, .070), (.78, .055), (1.05, .058)]) * (1 - .10 * np.cos(a)) - .0036 * np.sin(t * 50 + 1.5 * np.sin(a * 2)) * sst(.62, .85, t)) * .9, np.maximum(.16 - t, t - 1.12) * F.L, .008)
            q = (P - An) @ turnm(.28 * x, 0, 0); X, Y, Z = q.T; Y = Y + An[1]; w = prof(Z, [(-.085, .032), (-.03, .046), (.08, .054), (.155, .042), (.215, .018), (.232, .007)]); tp_ = prof(Z, [(-.085, .085), (-.02, .118), (.05, .102), (.12, .070), (.19, .056), (.240, .062)]); bt = prof(Z, [(-.1, 0), (.13, .0), (.235, .030)]); f = smax((np.sqrt((X / w) ** 2 + (np.maximum(Y - .018, 0) / np.maximum(tp_ - .018, .01)) ** 2) - 1) * np.minimum(w, .04) * .8, np.maximum(bt - Y, np.maximum(-.088 - Z, Z - .234)), .006); d = blend(.014, d, f); sole = smax((np.abs(X / (w + .005)) ** 2.4 - 1) * .018, np.maximum(np.abs(Y - bt - .006) - .008, np.maximum(-.092 - Z, Z - .232)), .003); return np.minimum(d, sole)
        def bootp(t, F=F, An=An, x=x):
            P = t['P']; u, r, a = F(P); k = value(t); q = (P - An) @ turnm(.28 * x, 0, 0); Z = q[:, 2]; bt = prof(Z, [(-.1, 0), (.13, .0), (.235, .030)]); c = tone(k - .05, 'saffron'); c = mix(c, c * [.80, .66, .58], .6 * sst(.5, .8, noise(P, 13)) + .5 * sst(.14, .03, P[:, 1])); se = np.abs(np.abs(a) - pi / 2) * r; c = mix(c, c * [.50, .36, .34], sst(.0026, .0014, se) * (u < .88)); return mix(c, tone(k - .10, 'hide2'), sst(.0165, .0140, P[:, 1] - bt))
        lo, hi = around([F.at(.1), An], .12); lo[1] = -.012; hi[2] = An[2] + .27; lo[0] -= .03; hi[0] += .03; add('boot' + s, boot, lo, hi, 1150, Wt(**{sh_: lambda P: sst(.085, .150, P[:, 1]), ft: lambda P: sst(.150, .085, P[:, 1])}), bootp, h=.0054, res=1.1, stuff=dict(saffron='leather'))

def arms(K, gold, rim, bonep):
    J, add, Wt, value, metal, dy = K.J, K.add, K.Wt, K.value, K.metal, K.up; steel = metal('steel', k0=-.20)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s; left = s == 'L'
        # the kaftan's own sleeve: wide, ending above the elbow, its edge turned back to show the lining
        def wide(P, U=U): t, r, a = U(P); R = prof(t, [(-.34, .030), (-.22, .070), (-.06, .090), (.15, .096), (.45, .099), (.66, .108)]) + .006 * np.sin(a * 4 + 1 + t * 3) * sst(.1, .5, t) + .004 * np.sin(t * 22 + 2 * np.sin(a)) * sst(.5, .2, t); cu = sst(.445, .46, t); return smax(np.where(t < .36, r - R, np.abs(r - R - .004 * cu)) * .86 - .0072 - .0060 * cu - .003 * np.exp(-((t - .47) / .018) ** 2), np.maximum(-.34 - t, t - .66) * U.L, .008)
        def widep(t, U=U): u, r, a = U(t['P']); inn = (r < prof(u, [(-.06, .090), (.15, .096), (.45, .099), (.66, .108)]) - .003) * (u > .2); k = value(t); c = tone(k - .01, 'madder'); p = spots(a / (2 * pi) * 2 + .1, (u - .1) * U.L * 4.2); c = mix(c, tone(k + .10, 'saffron'), sst(.008, -.008, p) * (u > -.12) * 1.); cu = sst(.445, .455, u); lin = tone(k + .02, 'saffron'); z = np.abs(((u * U.L * .7 + a * .05) / .028) % 1 - .5) * 2; lin = mix(lin, tone(k - .14, 'saffron'), .55 * sst(.16, .06, z)); c = dark(mix(c, lin, cu), cu, .5); c = rim(c, t, sst(.018, .013, np.abs(u - .475))); return mix(c, tone(k - .12, 'saffron'), inn * 1.)
        lo, hi = around([U.at(-.34), U.at(.68)], .125); add('wide' + s, wide, lo, hi, 950, Wt(Chest=lambda P, U=U: .9 * sst(.0, -.30, U(P)[0]), **{ua: lambda P, U=U: 1 - .9 * sst(.0, -.30, U(P)[0])}), widep, h=.0058, res=1.2)
        # and the long empty one that hangs behind it
        HS = curve([A([.262 * x, 1.505 + dy, -.085]), A([.300 * x, 1.460 + dy, -.135]), A([.322 * x, 1.300 + dy, -.165]), A([.336 * x, 1.080 + dy, -.190]), A([.346 * x, .860 + dy, -.215])], 30); hx = nrm(A([.80, 0, .60 * x * 1.]) * A([1, 1, 1.]))
        def hang(P, HS=HS, hx=hx): T, O, D = along(P, HS); u = O @ hx; h_ = np.sqrt(np.maximum((O * O).sum(1) - u * u, 0)); w = prof(T, [(0, .034), (.2, .056), (.7, .064), (.98, .074), (1, .074)]); cu = sst(.845, .86, T); d = ((np.abs(u / w) ** 3 + np.abs(h_ / (.0175 + .004 * cu + .004 * np.sin(u * 90 + 1))) ** 3) ** (1 / 3) - 1) * .0150; end = (P - HS[-1]) @ nrm(HS[-1] - HS[-2]); return smax(d, end - .004, .006)
        def hangp(t, HS=HS, hx=hx): T, O, D = along(t['P'], HS); u = O @ hx; k = value(t); L_ = T * .66; c = tone(k - .02, 'madder'); p = spots(u / .150 * .5 + .25, L_ * 3.6 + .1); c = mix(c, tone(k + .10, 'saffron'), sst(.008, -.008, p)); cu = sst(.850, .858, T); c = dark(mix(c, tone(k + .02, 'saffron'), cu), cu, .5); return rim(c, t, np.maximum(sst(.010, .007, np.abs(T - .875)), sst(.010, .007, np.abs(T - .985))))
        lo, hi = around(HS, .085); add('hang' + s, hang, lo, hi, 620, Wt(Chest=lambda P: sst(1.38 + dy, 1.50 + dy, P[:, 1]), **{'Sleeve' + s: lambda P: sst(1.50 + dy, 1.38 + dy, P[:, 1])}), hangp, h=.0060, res=1.1)
        # the shirt under it, green; pushed up over the elbow on the right, where his arm is bone
        def sleeve(P, U=U, F=F, end=.95 if left else .13, left=left): t, r, a = U(P); fo = .005 * np.sin(t * 26 + 2 * np.sin(a + 1)); d = smax((r - prof(t, [(-.10, .050), (.3, .058), (.85, .056), (1.1, .050)]) - fo) * .88, np.maximum(-.15 - t, t - 1.12) * U.L, .012); t2, r2, a2 = F(P); roll = 0 if left else .012 * np.exp(-((t2 - .05) / .07) ** 2) + .005 * np.sin(t2 * 90); return blend(.022, d, smax((r2 - prof(t2, [(0, .052), (.5, .046), (1, .036)]) - roll) * .9, np.maximum(-.14 - t2, t2 - end) * F.L, .010))
        def sleevep(t, U=U): u, r, a = U(t['P']); k = value(t); w = np.abs(((a / (2 * pi) * 14) % 1) - .5) * 2; return mix(tone(k + .02, 'sky'), tone(k + .14, 'sky'), sst(.30, .16, w))
        lo, hi = around([U.at(-.1), El, F.at(.97 if left else .2)], .085); add('sleeve' + s, sleeve, lo, hi, 620 if left else 480, Wt(**{ua: lambda P, F=F: sst(.10, -.12, F(P)[0]), fa: lambda P, F=F: sst(-.12, .10, F(P)[0])}), sleevep, h=.0056)
        if left:
            def guard(P, F=F):   # a smooth steel guard for the bow arm, drawn out to a point over the elbow, with a wrist piece hinged to it
                t, r, a = F(P); b = np.maximum(np.cos(a - pi), 0); top = .16 - .36 * b ** 5; R = prof(t, [(-.25, .080), (.0, .067), (.25, .064), (.60, .055), (.97, .050)]) + .0035 * np.cos(a * 2); e = np.minimum(t - top, .96 - t) * F.L; d = smax(np.abs(r - R) * .92 - .0058 - .0026 * np.exp(-((e - .006) / .0045) ** 2) + .003 * np.exp(-((t - .74) / .008) ** 2), -e * .8, .004)
                for q in (.34, .60): d = np.minimum(d, smax(np.abs(r - R - .005) - .0060, np.maximum(np.abs(t - q) * F.L - .0085, np.cos(a - pi) * .05 - .0), .003))
                return d
            def guardp(t, F=F):
                u, r, a = F(t['P']); b = np.maximum(np.cos(a - pi), 0); top = .16 - .36 * b ** 5; e = np.minimum(u - top, .96 - u) * F.L; k = value(t); c = metal('steel', k0=.0)(t) * [1.16, 1.0, .80]; wv = np.sin(u * 60 + 6 * noise(t['P'], 22)); c = mix(c, c * [.80, .80, .86], .5 * sst(.1, .8, wv)); c = rim(c, t, sst(.0100, .0085, e)); p = MEDAL(.5 + ((a - pi + pi) % (2 * pi) - pi) * r / .080, .5 - (u - .30) * F.L / .15); ab = np.abs((a - pi + pi) % (2 * pi) - pi); p = MEDAL(.5 + (ab - pi) * r / .080 * np.sign(a), .5 - (u - .30) * F.L / .15); c = rim(c, t, sst(.004, -.012, p) * (np.cos(a - pi) > .3), .5); st = np.max([sst(.0095, .0085, np.abs(u - q) * F.L) for q in (.34, .60)], 0) * (np.cos(a - pi) < .05); c = dark(mix(c, tone(k, 'hide2'), st), st, .4); return c
            lo, hi = around([F.at(-.25), F.at(1.)], .100); add('guard', guard, lo, hi, 900, Wt(**{fa: 1}), guardp, h=.0044, res=1.4)
        else:
            def fore(P, F=F): return np.minimum(tube(P, A([F.at(.02, .012), F.at(.3, .020), F.at(.6, .021), F.at(1.0, .013)]), [(0, .018), (.25, .0115), (.8, .0125), (1, .0185)]), tube(P, A([F.at(-.05, -.010), F.at(.3, -.016), F.at(.6, -.017), F.at(.97, -.014)]), [(0, .023), (.2, .0135), (.8, .0100), (1, .0130)]))
            lo, hi = around([El, Wr], .055); add('fore', fore, lo, hi, 460, Wt(**{fa: 1}), lambda t: bonep(t, .05), h=.0042, res=1.2)
        # a skeleton's hand, shut round a shaft; the right one wears the archer's ring on its thumb
        a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; hs = S['hand']; K.grips[s] = (Wr + a * .088 * hs, a, g, p); R_ = np.stack([a, g, p], 1); drawn = s == 'R'
        FG = []
        for i, gy in enumerate((-.043, -.0145, .0145, .043)):
            l = (.92, 1., 1.02, .96)[i]; FG.append([A(q, float) for q in ((.006, gy * .55, -.022), (.088, gy, -.040), (.124 * l, gy, -.014), (.126 * l, gy, .020), (.096, gy, .042)) + ((.060, gy, .036),)])
        TH = [A(q, float) for q in ((.006, .040, -.008), (.044, .066, .022), (.080, .060, .050), (.108, .046, .060))]
        def bone(q, u, v, r, e=1.45): t_ = np.clip((q - u) @ (v - u) / ((v - u) @ (v - u)), 0, 1); return np.linalg.norm(q - u - t_[:, None] * (v - u), axis=1) - r * (.74 + (e - .74) * np.maximum(np.exp(-(t_ / .20) ** 2), np.exp(-((1 - t_) / .20) ** 2)))
        def hand(P, Wr=Wr, R_=R_, FG=FG, TH=TH, drawn=drawn):
            q = (P - Wr) @ R_ / hs; d = np.full(len(q), 9.)
            for f in FG:
                n = len(f) - 1
                for j in range(n):
                    d = smin(d, bone(q, f[j], f[j + 1], (.0092, .0088, .0084, .0080, .0074)[j]), .0030)
            for u, v in zip(TH, TH[1:]): d = smin(d, bone(q, u, v, .0098), .003)
            for c_ in ((-.016, -.020, -.014), (-.018, .006, -.016), (-.014, .028, -.010), (-.034, -.010, -.006), (-.034, .014, -.006)): d = smin(d, ell(q, c_, (.0165, .0150, .0150)), .006)
            d = smin(d, cap(q, (-.07, 0, 0), (-.03, 0, -.004), .020, .022), .008)
            if drawn: d = np.minimum(d, smax(ring_(q, TH[1] * .35 + TH[2] * .65, TH[2] - TH[1]), 0 * d - 1, .001))
            return d * hs
        def ring_(q, c, ax): n = nrm(ax); u = (q - c) @ n; r = np.linalg.norm(q - c - u[:, None] * n, axis=1); return smax(np.abs(r - .0150) - .0036, np.abs(u) - .0085, .002)
        def handp(t, Wr=Wr, R_=R_, TH=TH, drawn=drawn):
            q = (t['P'] - Wr) @ R_ / hs; c = bonep(t, .06)
            if drawn:
                c = mix(c, gold(t, .08), sst(.0024, .0010, ring_(q, TH[1] * .35 + TH[2] * .65, TH[2] - TH[1])))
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
        P = t['P']; T, n, z, s = bowq(P); k = value(t) + .03; back = sst(-.002, .003, n); c = mix(tone(k - .02, 'bone') * [.72, .62, .50], tone(k - .03, 'madder'), back); p = VINE(P[:, 1] * 6.4, .5 + z / .044); c = rim(c, t, sst(.02, -.02, p) * back * (np.abs(z) < .0205) * (s > .18) * (s < .70), .5); c = mix(c, tone(k, 'hide2'), sst(.135, .125, s)); tp_ = sst(.76, .78, s); c = mix(c, tone(k - .06, 'hide2'), tp_); return rim(c, t, np.maximum(np.max([sst(.0085, .0070, np.abs(np.abs(P[:, 1]) - y)) for y in (.066, .440)], 0), sst(.965, .975, s)))
    add('bow', bow, (-.15, -.63, -.04), (.05, .63, .04), 1500, wW, bowp, h=(.0044, .0062, .0044), group=1, res=1.3, stuff=dict(madder='leather'))
    sx = -.115; up_ = lambda P: np.clip(np.abs(P[:, 1]) / NK[1], 0, 1)
    add('string', lambda P: np.minimum(cap(P, NK * [1, -1, 1], (sx, 0, 0), .0042), cap(P, NK, (sx, 0, 0), .0042)) - .0016 * (np.abs(P[:, 1]) < .035), (-.14, -.56, -.02), (-.07, .56, .02), 260, Wt(BowU=lambda P: up_(P) * (P[:, 1] > 0), BowD=lambda P: up_(P) * (P[:, 1] <= 0), String=lambda P: 1 - up_(P)), lambda t: mix(tone(value(t) + .16, 'bone'), tone(value(t), 'red'), (np.abs(t['P'][:, 1]) < .032) * 1.), h=(.0034, .010, .0034), group=1, res=.6, stuff=dict(bone='none'))
    def arrow(P):   # a long light war arrow: a narrow steel head and low feathers
        q = P - [sx, 0, 0]; X = q[:, 0]; r = np.hypot(q[:, 1], q[:, 2]); an = np.arctan2(q[:, 1], q[:, 2]); d = smax(r - .0060, np.maximum(-X, X - .60), .002); h_ = smax(np.abs(q[:, 1]) - prof(X, [(.585, .0075), (.615, .0160), (.690, .0005)]), np.maximum(np.abs(q[:, 2]) - prof(X, [(.585, .0075), (.615, .0070), (.690, .0010)]), np.maximum(.580 - X, X - .690)), .002); f = np.abs(((an / (2 * pi) * 3 + .25) % 1) - .5) * 2 * pi / 3 * np.maximum(r, .004); w = smax(f - .0026, np.maximum(r - prof(X, [(.025, .008), (.050, .024), (.150, .018), (.175, .006)]), np.maximum(.022 - X, X - .175)), .002); return np.minimum(d, np.minimum(h_, w))
    add('arrow', arrow, (sx - .01, -.03, -.03), (sx + .70, .03, .03), 620, Wt(Arrow=1), lambda t: (lambda X: np.where((X > .583)[:, None], steel(t), np.where((X < .18)[:, None] & (np.hypot(t['P'][:, 1], t['P'][:, 2]) > .0068)[:, None], mix(tone(value(t) + .12, 'bone'), tone(value(t), 'red'), (np.abs(X - .10) < .012) * 1.), tone(value(t) + .08, 'wood'))))(t['P'][:, 0] - sx), h=(.0050, .0036, .0036), group=1, res=.9, stuff=dict(bone='feather', red='feather'))

if __name__ == '__main__': finish('Osman', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1280, 1024)))
