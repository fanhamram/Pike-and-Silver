"""Kratt as the Yule goat. In Estonia the goat (näärisokk) went from house to house around the new year, and all over the north people bind one from the last sheaf of the harvest
with red ribbon. Somebody made this one from a barn's tools again and gave it three drops of blood, so now it walks. Everything that was wood is straw here: a goat's head with
great horns bent back, hooves, a mane, and a wheel of braided straw like the ones that stood for the returning sun. The scythe and the rake are still his hands."""
from outfit import *
from kratt import sheaf, straws, lash
RAMPS['gold straw'] = ['2a1210', '6a3a16', 'ac6c1c', 'dea032', 'f6cc58', 'fdea9c', 'fffbe0']; RAMPS['ribbon'] = ['2e0418', '6c081e', 'b01224', 'e02a2a', 'f65a44', 'ff9a80', 'ffe0d0']; RAMPS['hoof'] = ['0c0810', '1c1418', '342420', '54382c', '7c5840', 'b08c68', 'e4ccac']
MATERIAL.update({'gold straw': 'straw', 'ribbon': 'linen', 'hoof': 'hide'})

def build():
    K = dress('kratt', ['trunk', 'strut*', 'ribs', 'ropes', 'yoke', 'bows', 'wheel', 'rags', 'spade', 'shaft', 'neck', 'knot', 'jaw', 'sickle', 'fork', 'sprig', 'upper*', 'fore?', 'peg*', 'lash*', 'thigh*', 'shin*', 'cloth*', 'foot*', 'collar*', 'shoe']); J, HC, hk, add, Wt, value, dy = K.J, K.HC, K.hk, K.add, K.Wt, K.value, K.up
    dye(K, ['sheaf', 'skirt'], straw='gold straw')
    py = lambda x, y, z: A([x, y + dy, z]); rb = K.cloth('ribbon', k0=.04)
    def straw(t, u, th, n=26, k0=0.):
        "straws that lie along u"
        k = value(t) + k0 + .10 * np.cos(th * n + 1.5 * np.sin(u * 3)) + .16 * (noise(np.stack([th * n / 7, u * .8, 0 * u], 1), 3.) - .5); return tone(k, 'gold straw')
    def bind(name, L, R, ties, w, tris, n=26, t0=-.02, t1=1.02, tw=.016, grain=True):
        "a round bundle along a limb, pulled in where ribbon is tied round it"
        L = L if isinstance(L, Limb) else Limb(*L)
        def q(P): t, r, th = L(P); y = np.min([np.abs(t - b) for b in ties], 0) * L.L; return t, r, th, y
        def f(P): t, r, th, y = q(P); Rr = prof(t, R) * (1 - .24 * np.exp(-(y / .030) ** 2)) + .0026 * np.cos(th * n + 1.5 * np.sin(t * 3)) * sst(tw, tw + .01, y); rib = (y < tw) * .006; return smax((r - Rr - rib * sst(tw, tw - .006, y)) * .8, np.maximum(t0 - t, t - t1) * L.L, .012)
        def paint(t): u, r, th, y = q(t['P']); return mix(straw(t, u * L.L * 9, th, n), rb(t), sst(tw + .002, tw - .002, y))
        lo, hi = around([L.at(t0), L.at(t1)], max(x[1] for x in R) * 1.25 + .01); add(name, f, lo, hi, tris, w, paint, h=.0056, stuff=dict(grain=lambda P: np.stack([(P - L.a) @ L.x, (P - L.a) @ L.y, (P - L.a) @ L.z], 1))); return L
    def tuft(name, o, n, L, R, N, seed, w, tris=420, **k):
        f, e = sheaf(o, n, L, R, N, seed, **k); o = A(o, float); n = nrm(A(n, float)); m = max(x[1] for x in R) * 1.2 + .02; lo, hi = around([o - n * .05 * L, o + n * L], m); add(name, f, lo, hi, tris, w, straws(value, e, 'gold straw'), h=.0056)
    # ------------------------------------------------------------ the body, laced across the breast
    bp = [(1.04 + dy, .085), (1.14 + dy, .112), (1.30 + dy, .165), (1.44 + dy, .200), (1.54 + dy, .190), (1.62 + dy, .120), (1.66 + dy, .07)]
    def lace_(P): th, r = sec(P, .84); y = P[:, 1] - dy; u = (y - 1.14) / .36; z = np.abs(((u * 2.0 + .25) % 1) * 2 - 1); return th, r, y, np.where((u > -.01) & (u < 1.02) & (np.abs(th) < 1.05), np.abs(np.abs(th) - .95 * z) * .17, 9.), np.abs(y - 1.135)
    def body(P): th, r, y, x, b = lace_(P); R = prof(P[:, 1], bp) * (1 - .10 * np.exp(-(b / .03) ** 2)) + .0034 * np.cos(th * 34 + 2 * np.sin(y * 5)) * sst(.012, .022, np.minimum(x, b)) + .006 * sst(.018, .011, np.minimum(x, b)); return smax((r - R) * .8, np.maximum(y - 1.655, 1.05 - y), .02)
    add('bodystraw', body, (-.25, 1.03 + dy, -.22), (.25, 1.68 + dy, .22), 1700, Wt(Chest=1), lambda t: (lambda th, r, y, x, b: mix(straw(t, y * 9, th, 34, -.02), rb(t), sst(.0155, .0125, np.minimum(x, b))))(*lace_(t['P'])), h=.0060)
    for i, (x, s) in enumerate(((1, 'L'), (-1, 'R'))): tuft('epaulet' + s, py(.20 * x, 1.63, -.03), (x, .18, -.05), .24, [(0, .060), (.4, .085), (1, .135)], 13, 30 + i, Wt(**{'UpperArm_' + s: .5, 'Chest': .5}), 800, core=.4, short=.6)
    # ------------------------------------------------------------ the yoke is a garland of straw with ribbon wound along it
    yk = curve([(-.46, 1.555 + dy, -.060), (-.34, 1.610 + dy, -.055), (-.18, 1.655 + dy, -.075), (0, 1.625 + dy, -.110), (.18, 1.655 + dy, -.075), (.34, 1.610 + dy, -.055), (.46, 1.555 + dy, -.060)], 33)
    def garl(P): T, O, D = along(P, yk); u = nrm(np.cross(D, A([0, 0, 1.]))); a = np.arctan2(np.einsum('ij,ij->i', O, u), O[:, 2]); s = np.abs(T - .5) * 2; return T, np.sqrt((O * O).sum(1)), a, s, np.abs(((T * 7 + a / (2 * pi)) % 1) - .5)
    add('garland', lambda P: (lambda T, r, a, s, z: (r - prof(s, [(0, .052), (.5, .062), (.9, .046), (1, .030)]) - .0030 * np.cos(a * 16 + T * 30) * sst(.10, .16, z) - .005 * sst(.13, .09, z)) * .8)(*garl(P)), (-.55, 1.46 + dy, -.20), (.55, 1.74 + dy, .03), 1300, Wt(Yoke=1), lambda t: (lambda T, r, a, s, z: mix(straw(t, T * 8, a + T * 2, 16), rb(t), sst(.125, .105, z)))(*garl(t['P'])), h=.0060)
    bl = A([-.44, 1.43 + dy, -.060])
    def bell(P): q = P - bl; y = q[:, 1]; r = np.hypot(q[:, 0], q[:, 2]); d = smax(np.abs(r - np.interp(y, [-.050, -.035, .03, .045], [.050, .042, .030, .012])) - .006, np.maximum(-.050 - y, y - .045), .006); return np.minimum(np.minimum(d, ring(P, bl + [0, .062, 0], (0, 0, 1), .018, .006)), ell(P, bl + [0, -.055, 0], (.014, .016, .014)))
    add('bell2', bell, bl - .08, bl + .10, 420, Wt(Yoke=1), K.metal('gold'), h=.0042)
    # ------------------------------------------------------------ the sun wheel: braided straw, eight spokes, ribbon where they meet it
    wc = J['chest'] + A([0, .095, -.265]); WR = .440
    def wq(P): q = P - wc; r = np.hypot(q[:, 0], q[:, 1]); a = np.arctan2(q[:, 0], q[:, 1]); z = q[:, 2]; s8 = ((a / (2 * pi) * 8 + .5) % 1 - .5) * 2 * pi / 8; return r, a, z, s8
    def wheel(P):
        r, a, z, s = wq(P); d = np.full(len(P), 9.)
        for i in range(3): p = a * 12 + i * 2 * pi / 3; d = smin(d, np.hypot(r - WR - .024 * np.sin(p), z - .018 * np.sin(2 * p)) * .8 - .0245, .004)   # a braid of three
        y = r * np.cos(s); x = r * np.sin(s); sp = smax(np.hypot(x, z) - .0185 - .006 * sst(.10, .30, np.abs(r - .25)) - .002 * np.cos(np.arctan2(x, z) * 7), np.maximum(y - WR, .05 - y), .008); d = np.minimum(d, sp); d = np.minimum(d, np.hypot(np.abs(r - .225), z) - .0150)
        st = .135 * (.62 + .38 * np.abs(((a / (2 * pi) * 8) % 1) - .5) * 2); d = np.minimum(d, smax((r - st) * .7, np.abs(z) - .034 * (1 - .6 * r / .14), .005)); k = np.hypot(np.hypot(r - WR, r * s), z) - .060; return np.minimum(d, smax(np.abs(k + .004) - .0065, np.abs(x) - .018, .004))
    def wheelp(t): r, a, z, s = wq(t['P']); x = r * np.sin(s); p = np.arctan2(z, r - WR); c = straw(t, r * 9, np.where(r < WR - .05, np.arctan2(x, z), p), 9); c = mix(c, tone(value(t) + .12 * np.cos(a * 36 + 6 * p), 'gold straw'), (r > WR - .05) * .6); red = np.maximum((np.abs(x) < .019) * (np.hypot(np.hypot(r - WR, r * s), z) > .048) * (r > .3), np.maximum(sst(.050, .046, r), (np.abs(r - .225) < .024) * (np.abs(x) < .022))); return mix(c, rb(t), red)
    add('sunwheel', wheel, wc - [.52, .52, .08], wc + [.52, .52, .08], 4200, Wt(Wheel=1), wheelp, h=.0060, res=1.)
    bw = []
    for b in (0., pi / 2, pi, 3 * pi / 2): e = A([np.sin(b), np.cos(b), 0]); bw.append((wc + e * (WR + .055) + [0, 0, -.01], e))
    def bows(P):
        d = np.full(len(P), 9.)
        for o, e in bw:
            n = A([e[1], -e[0], 0]); d = np.minimum(d, ell(P, o, (.018, .018, .018)))
            for sg in (1, -1): d = np.minimum(d, ring(P, o + n * sg * .040 + e * .010, nrm(e * .8 + A([0, 0, 1.]) * .55), .026, .0095, 1.5)); T, O, D = along(P, curve([o, o + n * sg * .030 + e * .05 + [0, 0, -.02], o + n * sg * .060 + e * .095, o + n * sg * .065 + e * .145 + [0, 0, -.02]], 8)); x = O @ nrm(np.cross(D[0], [0, 0, 1.])); d = np.minimum(d, smax(np.abs(x) - .012 - .008 * T, np.sqrt(np.maximum((O * O).sum(1) - x * x, 0)) - .006, .003))
        return d
    add('wheelbows', bows, wc - [.68, .68, .08], wc + [.68, .68, .08], 1300, Wt(Wheel=1), rb, h=(.0056, .0056, .0050), res=.9)
    # ------------------------------------------------------------ the goat's head
    Hq = lambda x, y, z: HC + A([x, y, z]) * hk; wH = Wt(Head=1)
    bind('goatneck', (py(0, 1.58, -.06), Hq(0, .01, -.03)), [(0, .085), (.5, .082), (1, .105)], [.50], Wt(Neck=1), 620, 24)
    MZ = Limb(Hq(0, .085, -.055), Hq(0, -.105, .285)); MR = [(0, .062), (.14, .112), (.36, .122), (.60, .096), (.85, .074), (1., .060)]
    def skull(P):
        t, r, th = MZ(P); X = P.copy(); X[:, 0] = np.abs(X[:, 0]); y = np.min([np.abs(t - b) for b in (.50, .86)], 0) * MZ.L; d = (r - prof(t, MR) * (1 - .16 * np.exp(-(y / .032) ** 2)) - .0032 * np.cos(th * 26 + np.sin(t * 9)) * sst(.016, .026, y) - .006 * sst(.017, .010, y)) * .8; d = smax(d, np.maximum(-.06 - t, t - 1.03) * MZ.L, .03)
        d = blend(.03, d, cap(X, Hq(.020, .095, .045), Hq(.072, .080, .060), .024 * hk, .018 * hk)); return smax(d, -ell(X, Hq(.066, .052, .102), A([.019, .015, .02]) * hk), .008)
    def skp(t): u, r, th = MZ(t['P']); y = np.min([np.abs(u - b) for b in (.50, .86)], 0) * MZ.L; X = t['P'].copy(); X[:, 0] = np.abs(X[:, 0]); e = ell(X, Hq(.066, .052, .102), A([.021, .017, .022]) * hk); c = mix(straw(t, u * 4, th, 26), rb(t), sst(.0185, .0155, y)); c = mix(c, tone(value(t) * .3, 'hoof'), sst(.002, -.001, e)); return mix(c, tone(value(t) * .4, 'hoof'), (u > .93) * sst(.018, .014, np.hypot(np.abs(t['P'][:, 0]) - .030, r * np.cos(th) - .05)))
    lo, hi = around([MZ.at(0), MZ.at(1)], .22); add('goathead', skull, lo, hi, 1700, wH, skp, h=.0054, res=1.3)
    add('embers', lambda P: (lambda X: ell(X, Hq(.064, .050, .098), A([.0135, .0115, .012]) * hk))(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)), Hq(-.09, .03, .07), Hq(.09, .075, .125), 200, wH, lambda t: glow(tone(.55 + .4 * sst(.02, 0, np.abs(np.abs(t['P'][:, 0]) - .064 * hk)), 'ember'), 1.), h=.0036)
    for s, x in (('L', 1), ('R', -1)):
        hc = curve([Hq(.040 * x, .130, -.010), Hq(.075 * x, .235, -.035), Hq(.120 * x, .325, -.120), Hq(.165 * x, .330, -.245), Hq(.200 * x, .240, -.335), Hq(.225 * x, .125, -.335), Hq(.245 * x, .055, -.275)], 30); up = A([x * .9, .2, 0])
        def hq(P, c=hc): T, O, D = along(P, c); u = nrm(np.cross(D, up)); v = np.cross(u, D); a = np.arctan2(np.einsum('ij,ij->i', O, u), np.einsum('ij,ij->i', O, v)); return T, np.sqrt((O * O).sum(1)), a, np.abs(((T * 8 + .15 * a / pi) % 1) - .5)
        add('horn' + s, lambda P, q=hq: (lambda T, r, a, z: (r - prof(T, [(0, .050), (.3, .046), (.7, .032), (1, .012)]) * (1 - .13 * sst(.16, .05, z)) - .0028 * np.cos(a * 12 + T * 25) * sst(.10, .16, z)) * .8)(*q(P)), *around(hc, .07), 1100, wH, lambda t, q=hq: (lambda T, r, a, z: mix(straw(t, T * 8, a + T * 2, 12, .04), rb(t), sst(.095, .075, z)))(*q(t['P'])), h=.0056)
        E0, E1 = Hq(.075 * x, .085, -.02), Hq(.215 * x, .060, -.05); ax = nrm(E1 - E0)
        def ear(P, E0=E0, E1=E1, ax=ax): t, r, th = Limb(E0, E1, (0, 1., 0))(P); L = Limb(E0, E1, (0, 1., 0)); q = P - L.a; u, v = q @ L.x, q @ L.z; w = prof(t, [(-.05, .022), (.35, .046), (.75, .034), (1.05, .004)]); return smax(np.maximum(np.abs(u) - w, np.abs(v - .25 * np.abs(u)) - .0115) * .8, np.maximum(-.05 - t, t - 1.05) * L.L, .006)
        add('ear' + s, ear, *around([E0, E1], .07), 320, wH, lambda t, E0=E0, E1=E1: (lambda q: straw(t, q[0] * 2, q[1] * 60, 6))(Limb(E0, E1, (0, 1., 0))(t['P'])), h=.0052)
    tuft('forelock', Hq(0, .135, .005), (0, .45, .8), .15, [(0, .030), (.4, .040), (1, .060)], 9, 12, wH, 420, core=.3)
    for i, (y, z, d, l) in enumerate([(.10, -.09, (0, .55, -1.), .21), (-.01, -.12, (0, .15, -1.), .22)]): tuft('mane%d' % i, Hq(0, y, z), d, l, [(0, .040), (.4, .065), (1, .110)], 11, 15 + i, Wt(Head=.7, Neck=.3), 620, core=.35)
    bind('goatjaw', (Hq(0, -.055, .070), Hq(0, -.160, .225)), [(0, .040), (.3, .060), (.8, .050), (1., .036)], [.62], Wt(Jaw=1), 420, 16, t0=-.05, t1=1.03, tw=.013)
    tuft('goatbeard', Hq(0, -.160, .200), (0, -1, .10), .30, [(0, .030), (.3, .045), (1, .040)], 9, 21, Wt(Jaw=1), 560, core=.45, short=.5)
    # ------------------------------------------------------------ arms and legs: bundles too, tied at the joints, with hooves
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]
        bind('armU' + s, (Sh, El), [(-.05, .050), (.15, .066), (.6, .060), (1.02, .050)], [.30, .84], Wt(**{'UpperArm_' + s: 1}), 620, 20, t0=-.08, t1=1.04); bind('armF' + s, (El, Wr), [(-.05, .048), (.25, .060), (.7, .052), (1.02, .040)], [.12, .55, .90], Wt(**{'Forearm_' + s: 1}), 620, 20, t0=-.06, t1=1.03)
        d = nrm(El - Sh); tuft('elbow' + s, El - d * .03, d + A([0, -.1, -.5]), .14, [(0, .045), (.4, .060), (1, .085)], 10, 40, Wt(**{'UpperArm_' + s: 1}), 420, core=.3)
        bind('legT' + s, (Th + A([0, .02, 0]), Kn), [(0, .070), (.3, .082), (.75, .070), (1.02, .055)], [.55, .88], Wt(**{'Thigh_' + s: 1}), 620, 22, t0=-.03, t1=1.03); tuft('knee' + s, Kn + A([0, .065, 0]), (0, -1, .05), .17, [(0, .052), (.35, .075), (1, .100)], 13, 44, Wt(**{'Thigh_' + s: 1}), 560, core=.25)
        bind('legS' + s, (Kn, An), [(-.05, .045), (.25, .062), (.6, .052), (1.02, .042)], [.52, .90], Wt(**{'Shin_' + s: 1}), 620, 20, t0=-.03, t1=1.05); tuft('fetlock' + s, An + A([0, .045, 0]), (0, -1, .12), .13, [(0, .046), (.4, .068), (1, .098)], 13, 48, Wt(**{'Foot_' + s: 1}), 560, core=.3)
        fo = A([An[0], 0, An[2] + .045]); tu = nrm(A([.16 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu)
        def hoof(P, fo=fo, tu=tu, su=su): q = P - fo; a, y, z = q @ su, q[:, 1], q @ tu; w = np.interp(y, [0, .12], [.072, .048]); zc = z - .020 + .28 * y; d = np.sqrt((np.abs(a) / w) ** 2.6 + (np.abs(zc) / (w * 1.28)) ** 2.6) ** (2 / 2.6) - 1; d = d * w * .75; d = smax(d, np.maximum(-y, y - .125), .010); return smax(d, (.0125 - .05 * y * 1.) * sst(-.03, .03, z) - np.abs(a), .005)
        add('hoof' + s, hoof, fo - [.11, .01, .12], fo + [.11, .14, .16], 420, Wt(**{'Foot_' + s: 1}), lambda t, fo=fo: tone(value(t) + .06 + .07 * np.sin(t['P'][:, 1] * 190), 'hoof'), h=.0052)
    return K
