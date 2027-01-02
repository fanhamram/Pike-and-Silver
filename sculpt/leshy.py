"""Leshy, the forest's own healer, and a skeleton through and through: a stag's skull on a man's bones, an open cage of ribs with a light in it, feet whose
long toe bones spread like roots, and moss and mushrooms on whatever holds still.   python leshy.py out.pkl [final]

The idea comes from a Polish statue of Leszy that Adam chose: antlers, a skull in a hood, very long claws, legs that end in roots. Jason then asked for more bone and
less flesh, so there is no bark on him any more: wound roots looked like muscle. The hood has slipped back off the skull and is a collar of moss.

From the references. A long bone is never a straight tube: it bows a little, is thinnest about the middle and swells to nearly twice that at the joints. The ulna is thick at the
elbow, where it sticks out behind as the point of the elbow, and thin at the wrist; the radius is the other way round, and there is a gap between them. The shoulder
blade is a thin triangle with a ridge that runs out over the shoulder. A deer's back has tall spines over the shoulders that lean backward. The first ribs meet the
breastbone and the last ones hang free. Old bone in the open cracks along its length first, flakes later, and goes grey and green where it stays damp. To keep a
skeleton from looking weak, its hands, feet and joints are bigger than life.
Each bone turns as one stiff piece with the joint it belongs to (nothing bends but the moss), and the ends are round about the joint, so they still meet in every pose.
The Green Man is the one of leaves, vines and bark. Leshy keeps to pale bone and cold grey-green. Heal and poison share one light, the pale green of glowing wood."""
from common import *
from surface import MATERIAL
S = dict(hand=1.42, head=1.32, leg=1.04, wide=.94, arm=1.27, sunk=.09, ahead=.12, tris=.62)
RAMPS['ivory'] = ['161326', '413b47', '7e756a', 'b6ac96', 'ddd5be', 'f5efde', 'ffffff']; RAMPS['usnea'] = ['101a2a', '24393e', '465f54', '71886e', 'a0b28c', 'cdd9b2', 'f6f8e0']; MATERIAL.update(ivory='bone', usnea='moss')

def turnm(y, p, r):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_euler('YXZ', [y, p, r]).as_matrix()
def tube(P, c, r):
    "a rounded tube along a curve; r: [(share of its length, radius)]"
    T, O, D = along(P, c); return np.sqrt((O * O).sum(1)) - prof(T, r)
def up_to(n):
    n = nrm(A(n, float)); x = nrm(np.cross(n, A([.13, .2, 1.]))); return np.stack([x, n, np.cross(x, n)], 1)

def bone(P, pts, r, waist=.66, k=.006):
    "a row of small bones, each thin in the middle and thick at both ends. pts: where they meet, r: how thick they are there"
    d = np.full(len(P), 9.)
    for a, b, r0, r1 in zip(pts, pts[1:], r, r[1:]):
        a, b = A(a, float), A(b, float); ab = b - a; t = np.clip((P - a) @ ab / (ab @ ab), 0, 1); d = smin(d, np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (r0 + (r1 - r0) * t) * (waist + (1 - waist) * np.abs(2 * t - 1) ** 2.6), k)
    return d
def slab(P, a, b, c, r):
    "a flat bone with three corners, r thick and round at the edge"
    a, b, c = [A(v, float) for v in (a, b, c)]; n = nrm(np.cross(b - a, c - a)); h = (P - a) @ n; q = P - h[:, None] * n; e = np.full(len(P), -9.)
    for u, v in ((a, b), (b, c), (c, a)): e = smax(e, (q - u) @ np.cross(nrm(v - u), n), .010)
    return np.hypot(np.maximum(e, 0), h) + np.minimum(np.maximum(e, np.abs(h)), 0) - r
def grain(L): return lambda P: np.stack([P @ L.x, P @ L.y, P @ L.z], 1)   # so that cracks run along a limb

def growing(K):
    "gives a kit its mushrooms"
    add, value = K.add, K.value
    # ------------------------------------------------------------ mushrooms: (foot, way up, stem, cap radius, cap height)
    def shrooms(name, L, tris, w, h=.0052, res=1.1):
        L = [(A(b, float), up_to(n), s, R, hc) for b, n, s, R, hc in L]
        def each(P, i):
            b, M, s, R, hc = L[i]; q = (P - b) @ M; r = np.hypot(q[:, 0], q[:, 2]); y = q[:, 1] - s; a = np.arctan2(q[:, 0], q[:, 2]); dome = ell(np.stack([r, y, 0 * y], 1), (0, -.12 * hc, 0), (R, hc * 1.12, R))
            lip = np.exp(-((r - R * .97) / (.10 * R)) ** 2); under = .50 * hc * (1 - (r / R) ** 2) - .10 * hc + .035 * R * np.abs(np.sin(a * 13)) * sst(.25, .5, r / R) * sst(1., .85, r / R); g = smax(dome - .06 * R * lip, under - y, .10 * R); st = cap(q, (0, -.02, 0), (0, s + .3 * hc, 0), .30 * R, .17 * R); return g, smin(g, st, .05 * R), r / R, y / hc, a
        def f(P): return np.min([each(P, i)[1] for i in range(len(L))], 0)
        def paint(t):
            best = np.full(len(t['P']), 9.); out = np.zeros((len(best), 3)); k = value(t)
            G = [each(t['P'], i) for i in range(len(L))]; A_ = np.stack([g[1] for g in G]); i = A_.argmin(0); pick = lambda j: np.choose(i, [g[j] for g in G]); g, r, y, a = pick(0), pick(2), pick(3), pick(4); up = np.einsum('ij,ij->i', t['N'], np.stack([l[1][:, 1] for l in L])[i]); capm = sst(.006, .002, g); top = capm * sst(-.05, .15, up)
            n = np.floor(i * 1.7) + 5; spots = np.zeros(len(r))
            for rr, m, sz in ((0., 1, .17), (.40, 5, .12), (.68, 9, .10), (.88, 13, .06)):
                q = (a / (2 * pi) * m + i * .37 + rr * 3) % 1 - .5; spots = np.maximum(spots, sst(sz, sz * .72, np.hypot(r - rr, q * 2 * pi / m * max(rr, .0) if m > 1 else 0 * q)))
            c = tone(k - .02, 'bone'); gl = capm * (1 - top); c = mix(c, tone(k * .7 + .34, 'spirit'), gl); glow(c, .75 * gl * (.5 + .5 * np.abs(np.sin(a * 13)))); col = tone(k + .06 - .10 * sst(.3, .95, r), 'cap'); col = mix(col, tone(k + .16, 'cap'), sst(.90, .99, r)); col = mix(col, tone(k * .6 + .46, 'spirit'), spots); c = mix(c, col, top); glow(c, .55 * spots * top); return c
        bs = A([l[0] for l in L]); tp = A([l[0] + l[1][:, 1] * (l[2]) for l in L]); R = max(l[3] for l in L) * 1.15; q = np.concatenate([bs - .02, bs + .02, tp - R, tp + R]); add(name, f, q.min(0), q.max(0), tris, w, paint, h=h, res=res, stuff={'bone': 'hide'})
    return shrooms

def build():
    def own(J, HC):
        b = [('Jaw', 'Head', HC + A([0, -.035, -.01]) * S['head']), ('Cape', 'Chest', J['chest'] + A([0, .16, -.20])), ('CapeTip', 'Cape', J['chest'] + A([0, -.20, -.27])), ('TailL', 'Hips', J['hips'] + A([.10, .0, -.10])), ('TailR', 'Hips', J['hips'] + A([-.10, .0, -.10]))]
        for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); w = J['wrist'] * m; b.append(('Claw' + s, 'Hand.' + s, w + nrm(w - J['elbow'] * m) * .078 * S['hand']))
        return b
    K = kit(S, own); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    def bonep(k0=.05, moss=.0, low=0.):
        "old bone: brown in the hollows, grey-green where the damp sits. low: how much lighter toward the ground, where the painted light fades"
        def f(t):
            P, N = t['P'], t['N']; k = value(t) + k0 + low * sst(1.1, .1, P[:, 1]); c = tone(k, 'ivory'); c = mix(c, tone(k - .08, 'ivory') * [.94, .83, .70], .70 * sst(.60, .15, t['ao'])); c = mix(c, c * [.95, .91, .80], .7 * sst(.50, .68, noise(P + 3, 11)))
            c = mix(c, tone(k - .25, 'ivory'), .7 * sst(-.15, -.6, t['cv'])); c = c * (1 - (low > 0) * sst(.75, .0, P[:, 1])[:, None] * A([-.02, .02, .13]))   # shade is violet, and down there he is all in shade: without this his feet turn lilac
            return mix(c, tone(k + .0, 'usnea'), moss * sst(.55, .62, noise(P, 17)) * sst(-.1, .5, N[:, 1])) if moss else c
        return f
    def mossp(k0=.0):
        "threads that hang down"
        return lambda t: tone(value(t) + k0 + .30 * (noise(t['P'] * [1, .10, 1], 170) - .5) + .16 * (noise(t['P'] * [1, .3, 1], 45) - .5), 'usnea')
    shrooms = growing(K)
    def strands(L):
        "hanging moss: (where from, how long, how wide)"
        def f(P):
            d = np.full(len(P), 9.)
            for i, (a, l, w) in enumerate(L): v = (a[1] - P[:, 1]) / l; r = np.hypot(P[:, 0] - a[0] - .010 * np.sin(v * 5 + i), P[:, 2] - a[2] - .008 * np.sin(v * 4 + 2 * i)); th = np.arctan2(P[:, 0] - a[0], P[:, 2] - a[2]); d = np.minimum(d, smax((r - w * prof(v, [(-.14, .40), (-.02, .9), (.1, 1.25), (.6, .8), (1., .12)]) * (1 + .22 * np.sin(th * 4 + v * 9))) * .7, np.maximum(-.12 - v, v - 1) * l, .005))
            return d
        q = A([a for a, _, _ in L]); l = max(v[1] for v in L); return f, q.min(0) - [.04, l + .02, .04], q.max(0) + [.04, .03, .04]
    # ------------------------------------------------------------ backbone: each bone of it turns as one piece
    back = curve([(0, 1.030 + dy, -.070), (0, 1.120 + dy, -.045), (0, 1.220 + dy, -.085), (0, 1.340 + dy, -.145), (0, 1.450 + dy, -.150), (0, 1.535 + dy, -.095), (0, 1.590 + dy, -.020), (0, 1.625 + dy, .060)], 41); N_ = 15; tall = [(0, .060), (.25, .066), (.48, .110), (.66, .175), (.80, .140), (.92, .062), (1, .045)]
    def backbone(P):
        T, O, D = along(P, back); u = T * N_; f = np.abs(u - np.floor(u) - .5); n = np.stack([0 * T, D[:, 2], -D[:, 1]], 1); z = (O * n).sum(1); e = (O * D).sum(1); d = np.sqrt(O[:, 0] ** 2 + np.maximum(z * 1.0, z * 1.15) ** 2 + e ** 2) - .037 * (.80 + .30 * sst(.10, .34, f) - .46 * sst(.41, .5, f)); d = smax(d, np.abs(0 * f) - 1, .01)
        for i in range(N_):
            s = (i + .5) / N_; j = s * 40; c = back[int(j)] + (back[min(int(j) + 1, 40)] - back[int(j)]) * (j % 1); t = nrm(back[min(int(j) + 1, 40)] - back[int(j)]); m = A([0, t[2], -t[1]]); l = prof(A([s]), tall)[0]; tip = c + m * l - t * l * .22
            d = smin(d, smin(cap(P * [1.25, 1, 1], c + m * .02, tip, .0155, .0115), ell(P, tip, (.0125, .018, .016)), .008), .010); w = .064 - .012 * abs(s - .4)
            X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = smin(d, cap(X, c + m * .018, c + A([w, 0, 0]) + m * .034 + t * .006, .0135, .0110), .008)
        return d * .9
    def backy(P): u = along(P, back)[0] * N_ - .5; j = np.floor(u); return np.interp((j + .5 + sst(.40, .60, u - j)) / N_, np.linspace(0, 1, 41), back[:, 1] - dy)
    wB = Wt(Hips=lambda P: sst(1.14, 1.05, backy(P)), Spine=lambda P: sst(1.05, 1.14, backy(P)) * sst(1.28, 1.18, backy(P)) + 1e-4, Chest=lambda P: sst(1.18, 1.28, backy(P)) * sst(1.585, 1.535, backy(P)), Neck=lambda P: sst(1.535, 1.585, backy(P)) * sst(1.625, 1.595, backy(P)), Head=lambda P: sst(1.595, 1.625, backy(P)))
    add('backbone', backbone, (-.09, .98 + dy, -.34), (.09, 1.68 + dy, .12), 3000, wB, bonep(.09, .5), h=.0050, res=1.1)
    # ------------------------------------------------------------ ribs: five pairs that meet the breastbone and two that hang free
    rw = [.128, .172, .198, .208, .206, .194, .172]
    def rib(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = np.full(len(P), 9.)
        for i, R in enumerate(rw):
            y0 = 1.530 + dy - .0485 * i; e = (.16, .15, .15, .16, .20, .95, 1.30)[i]; p = np.linspace(pi * .955, e, 13); u = np.cos(p); drop = .050 + .009 * i; c = np.stack([R * np.sin(p) ** .9, y0 - drop * (1 + u) * .8 + .045 * sst(.55, 1., u) * (i < 5), (R * .84 + .010) * u + .004], 1); T, O, D = along(X, c)
            d = np.minimum(d, np.hypot(np.hypot(O[:, 0], O[:, 2]) * 1.22, O[:, 1]) - prof(T, [(0, .0155), (.12, .0185), (.5, .0185), (.85, .0160), (1, .0135 if i < 5 else .0070)]))
        st = blend(.010, *[rbox(P, (0, 1.455 + dy - .043 * i, .168 + .006 * np.sin(i * .8)), (.026 - .002 * i, .0205, .013), .010) for i in range(5)], cap(P, (0, 1.265 + dy, .168), (0, 1.215 + dy, .160), .014, .007)); st = blend(.014, st, ell(P, (0, 1.480 + dy, .158), (.042, .026, .018)))
        return blend(.008, d, st) + .0014 * np.sin(P[:, 0] * 120) * np.sin(P[:, 1] * 55)
    add('ribs', rib, (-.24, 1.05 + dy, -.21), (.24, 1.56 + dy, .21), 3500, Wt(Chest=1), bonep(.07, .45), h=.0048, res=1.1, stuff={'grain': lambda P: np.stack([np.hypot(P[:, 0], P[:, 2]), .2 * np.arctan2(P[:, 0], P[:, 2]), P[:, 1]], 1)})   # cracks that run round with them
    # shoulder blades with a ridge that runs out over the shoulder, and collar bones
    sh = J['shoulder']; acro = sh + A([.014, .078, -.004])
    def blade(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); g = sh + A([-.040, -.004, -.030]); hi, lo_ = A([.088, 1.565 + dy, -.185]), A([.126, 1.290 + dy, -.192]); d = slab(X, g, lo_, hi, .0085); m = (g + lo_ + hi) / 3; d = smax(d, -ell(X, m + A([-.01, -.02, -.030]), (.055, .075, .024)), .012); d = blend(.012, d, bone(X, [g, lo_], [.022, .020], .62), bone(X, [lo_, hi], [.018, .016], .7))
        r0 = A([.088, 1.500 + dy, -.212]); r1 = (r0 + acro) / 2 + A([.0, .020, -.055]); d = blend(.012, d, slab(X, r0, r1, g + (hi - g) * .4, .008), bone(X, [r0, r1, acro], [.014, .019, .026], .85)); d = blend(.014, d, ell(X, acro, (.056, .024, .044), turnm(0, 0, -.25)), ell(X, sh + A([-.030, .0, -.012]), (.036, .046, .042)), cap(X, sh + A([-.040, .030, .0]), sh + A([-.020, .020, .055]), .018, .013))
        c = curve([(.026, 1.492 + dy, .156), (.090, 1.515 + dy, .140), (.170, 1.560 + dy, .072), acro + A([-.022, .008, .016])], 12); return blend(.010, d, tube(X, c, [(0, .0230), (.15, .0165), (.6, .0155), (1, .0210)]))
    add('blades', blade, (-.34, 1.22 + dy, -.26), (.34, 1.65 + dy, .20), 1900, Wt(Chest=1), bonep(.07, .6), h=.0054, res=1.05)
    # the light in him: puffballs that grow off the backbone
    hb = [(A([.000, 1.335, .020]), .058), (A([.056, 1.285, .030]), .036), (A([-.054, 1.300, .020]), .040), (A([.010, 1.245, .035]), .032), (A([-.034, 1.400, .010]), .034), (A([.044, 1.392, .000]), .031)]
    def heart(P): root = A([0, 1.280 + dy, -.120]); return blend(.010, *[ell(P, c + [0, dy, 0], (r, r * .95, r)) for c, r in hb], *[cap(P, root, c + [0, dy, 0], .018, .011) for c, r in hb])
    add('heart', heart, (-.11, 1.19 + dy, -.15), (.11, 1.45 + dy, .09), 640, Wt(Chest=1), lambda t: (lambda k, v: glow(mix(tone(.48 + .5 * k, 'spirit'), tone(.25 + .3 * k, 'spirit'), v), 1 - .5 * v))(value(t), np.maximum(sst(.0, -.35, t['cv']), sst(-.05, -.10, t['P'][:, 2]))), h=.006, res=.8)
    # ------------------------------------------------------------ hips
    th_, hp = J['thigh'], J['hips'][1]
    def pelvis(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); i0, i1, i2 = A([.052, hp + .058, -.092]), A([.098, hp + .148, -.078]), A([.188, hp + .108, .040]); d = blend(.030, slab(X, i0, i1, i2, .0085), slab(X, i0, i2, th_ + A([-.01, .02, -.01]), .0085), ell(X, (i0 + i1 + i2) / 3 + [0, 0, -.012], (.030, .030, .012)))
        rim = curve([(.050, hp + .062, -.098), (.092, hp + .146, -.084), (.158, hp + .150, -.022), (.194, hp + .104, .044), (.170, hp + .044, .042), th_ + A([.0, .030, .012])], 14); d = blend(.016, d, tube(X, rim, [(0, .020), (.3, .018), (.6, .021), (.78, .024), (1, .022)]))
        d = blend(.018, d, ell(X, th_ + A([-.012, .006, -.002]), (.058, .060, .060))); pub, isc = A([.014, hp - .070, .062]), A([.072, hp - .125, -.052]); d = blend(.012, d, bone(X, [th_ + A([-.02, -.01, .02]), pub, isc, th_ + A([-.01, -.02, -.02])], [.026, .022, .027, .026], .66))
        sac = blend(.014, ell(P, (0, hp + .050, -.082), (.062, .066, .036)), cap(P, (0, hp + .02, -.092), (0, hp - .045, -.112), .034, .020)); d = blend(.016, d, sac); tail = curve([(0, hp - .040, -.112), (0, hp - .090, -.132), (0, hp - .140, -.168), (0, hp - .165, -.215)], 9); T, O, D = along(P, tail); return blend(.008, d, np.sqrt((O * O).sum(1)) - prof(T, [(0, .020), (1, .009)]) * (.84 + .28 * np.cos(T * 5 * 2 * pi)))
    add('pelvis', pelvis, (-.24, hp - .20, -.25), (.24, hp + .19, .12), 1900, Wt(Hips=1), bonep(.08, .5, .05), h=.0052, res=1.05)
    # a cord slung between the hip bones, with a fox's skull and four long bones on it
    bk = A([0, hp - .005, .118]); cd = curve([(-.212, hp + .100, .040), (-.150, hp + .045, .100), (0, hp + .018, .122), (.150, hp + .045, .100), (.212, hp + .100, .040)], 21)
    def cord(P): T, O, D = along(P, cd); a = np.arctan2(O[:, 1], O[:, 0] + O[:, 2]); return (np.sqrt((O * O).sum(1)) - .0120 - .0030 * np.cos(2 * a + T * 90)) * .8
    add('cord', cord, *around(cd, .03), 420, Wt(Hips=1), lambda t: tone(value(t) + .02, 'oldwood'), h=.0046)
    def charms(P):
        d = np.full(len(P), 9.)
        for x, l in ((-.150, .120), (-.088, .155), (.092, .140), (.152, .110)): c = cd[int(round((x + .212) / .424 * 20))]; d = np.minimum(d, bone(P, [c + [0, .004, .006], c + [.006, -l, .014]], [.0165, .0150], .55))
        return d
    add('charms', charms, (-.20, hp - .16, .05), (.20, hp + .10, .16), 560, Wt(Hips=1), bonep(.10, .0, .05), h=.0042)
    def fox(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); q = X - bk; d = blend(.018, ell(q, (0, .012, 0), (.044, .038, .034)), cap(q, (0, -.005, .018), (0, -.055, .040), .024, .011)); d = blend(.008, d, cap(q, (.030, .000, .012), (.036, -.022, .002), .010, .008)); d = smax(d, -ell(q, (.020, .004, .034), (.0125, .0135, .016)), .004); d = smax(d, -ell(q, (.0, -.050, .052), (.005, .009, .008)), .003)
        return np.minimum(d, np.minimum(cap(q, (.012, -.055, .040), (.012, -.073, .044), .0052, .0015), cap(q, (.026, .040, -.005), (.050, .072, -.012), .010, .0035)))
    add('fox', fox, bk - [.08, .10, .06], bk + [.08, .10, .08], 620, Wt(Hips=1), bonep(.10, .0, .05), h=.0036, res=1.3)
    # ------------------------------------------------------------ the skull
    def Q(P): X = (P - HC) / hk; X[:, 0] = np.abs(X[:, 0]); return X
    oc, on = A([.071, .022, .062]), nrm(A([.80, .22, .56])); molars = curve([(.040, -.052, .072), (.033, -.078, .150), (.022, -.104, .232)], 9)
    def skull(P):
        q = Q(P); d = blend(.040, ell(q, (0, .045, -.040), (.086, .080, .105)), ell(q, (0, .048, .045), (.070, .044, .066))); mz = blend(.030, cap(q * [1.12, 1, 1], (0, .018, .070), (0, -.040, .200), .056, .038), cap(q * [1.1, 1, 1], (0, -.040, .200), (0, -.082, .300), .037, .024), cap(q, (.030, -.030, .080), (.018, -.085, .240), .030, .017)); d = blend(.030, d, mz)
        d = blend(.010, d, ring(q, oc, on, .0365, .0105)); d = blend(.012, d, cap(q, (.082, -.014, .070), (.088, -.020, -.015), .012, .011)); d = smax(d, -ell(q, (.098, .032, -.030), (.020, .034, .038)), .010); d = smax(d, -ell(q - on * .012, oc, (.0300, .0300, .0340)), .006)
        d = smax(d, -ell(q, (0, -.046, .285), (.0185, .018, .060), turnm(0, .36, 0)), .006); d = smax(d, -ell(q, (.046, -.012, .122), (.008, .010, .030), turnm(-.2, .35, 0)), .005); d = smin(d, cap(q, (0, .050, .100), (0, -.018, .215), .010, .005), .016)   # ridge of the nose
        T, O, D = along(q, molars); d = smin(d, np.sqrt((O * O).sum(1)) - .0120 - .0035 * np.cos(T * 2 * pi * 6.5), .004); d = smin(d, cap(q, (.010, -.095, .305), (.0155, -.122, .328), .0105, .0050), .008); return blend(.014, d, ell(q, (.046, .104, -.032), (.030, .030, .030))) * hk
    def skullp(t):
        q = Q(t['P']); c = bonep(.09, .30)(t); k = value(t); y = q[:, 1]; z = q[:, 2]; hole = sst(.036, .026, np.linalg.norm(q - oc - on * .004, axis=1)); c = mix(c, tone(k * .35 + .02, 'night'), hole); ho = sst(1.10, .9, np.linalg.norm((q - [0, -.046, .285]) @ turnm(0, .36, 0) / [.0185, .018, .060], axis=1)); c = mix(c, tone(k * .35, 'night'), ho)
        sx = (t['P'][:, 0] - HC[0]) / hk; cr = sst(.0030, .0010, np.abs(sx - .0030 * np.sin(z * 260) - .0018 * np.sin(z * 610))) * (z < .17) * (y > .0); hair = sst(.022, .006, np.abs(noise(t['P'], 13) - .5)) * sst(.55, .68, noise(t['P'] + 7, 9)); c = mix(c, c * [.52, .38, .40], .8 * np.maximum(cr, hair)); th_ = sst(-.012, -.020, y - np.interp(z, [.07, .15, .235], [-.052, -.078, -.104])) * (z > .06) * (z < .25); return mix(c, tone(k + .18, 'ivory'), .6 * th_)
    add('skull', skull, H(-.13, -.15, -.17), H(.13, .15, .36), 2200, Wt(Head=1), skullp, h=.0036, res=1.9, stuff={'grain': lambda P: P[:, [0, 2, 1]]})
    low = curve([(.050, -.100, .060), (.038, -.120, .130), (.022, -.136, .205)], 8)
    def jaw(P):
        q = Q(P); d = blend(.018, cap(q, (.078, -.030, -.012), (.064, -.118, .022), .012, .017), cap(q, (.064, -.118, .022), (.030, -.148, .170), .0165, .0135), cap(q, (.030, -.148, .170), (.006, -.160, .285), .0135, .0115)); T, O, D = along(q, low); d = smin(d, np.sqrt((O * O).sum(1)) - .0100 - .003 * np.cos(T * 2 * pi * 5.5), .004); return smin(d, cap(q, (.007, -.155, .285), (.0095, -.132, .312), .0085, .004), .006) * hk
    add('jaw', jaw, H(-.11, -.19, -.05), H(.11, .0, .34), 900, Wt(Jaw=1), bonep(.07, .30), h=.0038, res=1.5, stuff={'grain': lambda P: P[:, [0, 2, 1]]})
    add('eyes', lambda P: ell(Q(P), oc - on * .013, (.0155, .0155, .0155)) * hk, H(-.10, -.01, .02), H(.10, .05, .09), 160, Wt(Head=1), lambda t: glow(tone(.40 + .45 * sst(.017, .0, np.linalg.norm(Q(t['P']) - oc - on * .004, axis=1)), 'spirit'), np.ones(len(t['P']))), h=.0032, res=1.6)
    # ------------------------------------------------------------ antlers, a little different on each side
    HA = {1: [([(.048, .105, -.035), (.13, .195, -.11), (.27, .275, -.17), (.43, .350, -.13), (.55, .445, -.03), (.60, .560, .06)], .0285, .010), ([(.085, .155, -.070), (.125, .200, .030), (.120, .290, .120)], .018, .004), ([(.19, .235, -.14), (.240, .300, -.05), (.240, .410, .03)], .017, .004), ([(.33, .305, -.165), (.365, .410, -.20), (.350, .530, -.18)], .016, .004), ([(.45, .360, -.12), (.540, .400, -.20), (.610, .500, -.24)], .014, .004), ([(.53, .430, -.05), (.505, .530, -.05), (.460, .630, -.01)], .013, .004), ([(.58, .505, .01), (.660, .545, .03), (.720, .640, .05)], .012, .0035)],
          -1: [([(.048, .105, -.035), (.14, .190, -.10), (.28, .255, -.15), (.42, .345, -.15), (.53, .460, -.07), (.57, .590, .02)], .0285, .010), ([(.088, .155, -.065), (.140, .195, .035), (.150, .280, .130)], .018, .004), ([(.20, .225, -.13), (.255, .285, -.03), (.270, .385, .05)], .017, .004), ([(.31, .275, -.155), (.330, .385, -.21), (.300, .500, -.21)], .016, .004), ([(.46, .380, -.13), (.560, .405, -.19), (.650, .490, -.21)], .014, .004), ([(.50, .425, -.09), (.460, .530, -.10), (.410, .610, -.06)], .013, .004), ([(.55, .530, -.02), (.620, .590, .02), (.660, .690, .05)], .012, .0035)]}
    for s, x in (('L', 1), ('R', -1)):
        cs = [(curve([H(*(A([.048 * x, .105, -.035]) + .90 * A([(a - .048) * x, b - .105, c + .035]))) for a, b, c in p], 13 if len(p) > 3 else 7), r0 * hk, r1 * hk) for p, r0, r1 in HA[x]]; main = cs[0][0]
        def ant(P, cs=cs, main=main):
            d = np.full(len(P), 9.)
            for i, (c, r0, r1) in enumerate(cs): T, O, D = along(P, c); d = blend(.014, d, np.sqrt((O * O).sum(1)) - (r0 + (r1 - r0) * T ** (.8 if i else 1.)) * (1 + .07 * np.sin(np.arctan2(O[:, 1], O[:, 0] + O[:, 2]) * 5 + 9 * T)))
            a = main[0]; n = nrm(main[1] - main[0]); q = P - a - n * .012; h = q @ n; r = np.linalg.norm(q - h[:, None] * n, axis=1); return blend(.008, d, np.hypot(r - .034 * hk, h) - .0125 * hk - .003 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 9))
        def antp(t, cs=cs):
            k = value(t) + .04; best = np.full(len(k), 9.); tip = np.zeros(len(k))
            for i, (c, r0, r1) in enumerate(cs): T, O, D = along(t['P'], c); d = (O * O).sum(1); w = d < best; best[w] = d[w]; tip[w] = (T if i else .55 * T)[w]
            g = np.linalg.norm(t['P'] - H(0, .05, -.03), axis=1); c = mix(tone(k - .10, 'ivory') * [.96, .86, .74], tone(k + .06, 'ivory'), sst(.02, .55, tip + .45 * (g - .12))); m = sst(.50, .60, noise(t['P'] + 1, 16)) * sst(-.1, .5, t['N'][:, 1]) * sst(.62, .30, g); return mix(c, tone(k + .05, 'usnea'), .85 * m)
        lo, hi = around(np.concatenate([c for c, _, _ in cs]), .045); add('antler' + s, ant, lo, hi, 1650, Wt(Head=1), antp, h=.0056, res=.95, stuff={'grain': lambda P: P[:, [1, 0, 2]]})
        # beard moss hanging from the beam
        f_, lo, hi = strands([(main[int(12 * u)], l, w) for u, l, w in ((.34, .17, .020), (.47, .11, .015), (.63, .15, .018), (.80, .09, .013))]); add('beard' + s, f_, lo, hi, 520, Wt(Head=1), mossp(.06), h=.0056)
    # ------------------------------------------------------------ the hood, slipped back into a collar of moss, and two long tails of it that leave the backbone bare
    def mc(P): z = P[:, 2] + .060; return np.arctan2(P[:, 0], z / .86), np.hypot(P[:, 0], z / .86)
    my = [(.06, 1.640), (.11, 1.632), (.17, 1.612), (.22, 1.585), (.27, 1.535), (.32, 1.455)]; ln = np.random.default_rng(11).uniform(0, 1, 32)
    def cowl(P):
        th, r = mc(P); w = (th / (2 * pi) + .5) * 31 + .6 * np.sin(r * 30) * sst(.75, 1.2, np.abs(th)); i = np.clip(np.floor(w), 0, 31).astype(int); f = np.abs(w - np.floor(w) - .5); end = .185 + .095 * ln[i] - .020 * np.cos(th); q = sst(.10, .22, r); half = .5 - .40 * sst(-.085, .0, r - end); y = prof(r, my) + dy - .018 * np.cos(th) + .010 * np.cos(f * 2 * pi) * q
        d = (np.abs(P[:, 1] - y) - .0115) * .62; d = smax(d, np.maximum(r - end, .088 - r), .008); d = smax(d, np.maximum((f - half) * r * 2 * pi / 31, (.709 - np.abs(th)) * r), .007); return d
    add('cowl', cowl, (-.32, 1.42 + dy, -.36), (.32, 1.68 + dy, .24), 1500, Wt(Chest=1), lambda t: tone(value(t) + .04 + .34 * (noise(np.stack([mc(t['P'])[0] * .30, mc(t['P'])[1] * .12, 0 * t['ao']], 1), 170) - .5), 'usnea'), h=.0058, res=.95)
    ct, cb = 1.53 + dy, .74; l2 = np.random.default_rng(4).uniform(.62, 1.04, 12)
    def cv_(P): v = (ct - P[:, 1]) / (ct - cb); u = (np.abs(P[:, 0]) - .070 - .030 * v) / .145; z = -(.215 + .155 * np.clip(v, 0, 1.2) ** .8) + .060 * np.clip(u, 0, 1.3) ** 2 * (1 - .3 * v) + (.004 + .014 * v) * np.sin(u * 13 + 1.3 * np.sin(v * 5)); w = u * 6 + 1.4 * np.clip(u * (1 - u), 0, 1) * np.sin(v * 7 + P[:, 0] * 9); i = np.clip(np.floor(w), 0, 5).astype(int) + 6 * (P[:, 0] > 0); return u, v, z, np.abs(w - np.floor(w) - .5), l2[i]
    def cape(P): u, v, z, f, l = cv_(P); half = .5 - .10 * sst(.1, .3, v) - .24 * sst(-.5, 0, v - l); return smax((np.abs(P[:, 2] - z - .008 * np.cos(f * 2 * pi)) - .0100) * .55, np.maximum(np.maximum(np.maximum(-u, u - 1) * .145, (f - half) * .024), np.maximum(-v, v - l) * .8), .006)
    def capep(t): u, v, z, f, l = cv_(t['P']); k = value(t) + .30 * (noise(t['P'] * [1, .10, 1], 170) - .5) + .08 * np.cos(f * 2 * pi); return tone(k + .02 + .12 * sst(.3, 1., v / l), 'usnea')
    add('cape', cape, (-.26, cb - .06, -.40), (.26, ct + .02, -.08), 1500, Wt(Chest=lambda P: sst(.35, .02, cv_(P)[1]) + 1e-3, Cape=lambda P: sst(.02, .35, cv_(P)[1]) * sst(.95, .45, cv_(P)[1]), CapeTip=lambda P: sst(.45, .95, cv_(P)[1])), capep, h=.0060, res=.8)
    for s, x in (('L', 1), ('R', -1)): f_, lo, hi = strands([(A([.060 * x, hp + .020, -.100]), .30, .020), (A([.105 * x, hp + .060, -.092]), .24, .018), (A([.150 * x, hp + .090, -.060]), .32, .018)]); add('tail' + s, f_, lo, hi, 460, Wt(Hips=lambda P: sst(-.08, .0, P[:, 1] - hp), **{'Tail' + s: lambda P: sst(.0, -.08, P[:, 1] - hp)}), mossp(.08), h=.0056)
    yb = sh[1]
    shrooms('shroomsback', [((-.262, yb + .080, -.030), (-.42, 1., -.10), .080, .112, .068), ((-.175, yb + .062, -.120), (-.12, 1., -.50), .090, .084, .056), ((-.300, yb + .060, .018), (-.85, 1., .30), .050, .062, .040), ((-.215, yb + .020, -.170), (-.50, 1., -.90), .060, .052, .034), ((.255, yb + .080, -.040), (.40, 1., -.20), .065, .074, .048), ((.190, yb + .055, -.120), (.25, 1., -.60), .060, .054, .036)], 2200, Wt(Chest=1), h=.0056, res=1.25)
    # ------------------------------------------------------------ limbs
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; F = Limb(El, Wr); U = Limb(Sh, El)
        v = nrm(Wr - Sh); pt = A([x * .3, -.5, -.8]); pt = nrm(pt - v * (v @ pt)); hg = nrm(np.cross(v, pt))   # the way the point of the elbow looks, and the pin it turns on
        if hg[2] < 0: hg = -hg
        def humerus(P, Sh=Sh, El=El, U=U, hg=hg, pt=pt, x=x):
            t, r, th = U(P); sh_ = smax((r - prof(t, [(-.05, .050), (.10, .046), (.25, .036), (.50, .0285), (.78, .034), (1, .046)]) * (1 + .07 * np.cos(3 * th))) * .9, np.maximum(-.02 - t, t - 1.) * U.L, .02)
            d = blend(.020, sh_, ell(P, Sh, (.058, .058, .058)), ell(P, U.at(.07) + A([.030 * x, .012, .010]), (.040, .050, .040)), cap(P, U.at(.34) + A([.020 * x, .010, .012]), U.at(.50) + A([.014 * x, .004, .010]), .020, .012)); return blend(.014, d, ell(P, El - hg * .030, (.040, .042, .042)), ell(P, El + hg * .030, (.040, .040, .040)), cap(P, El - hg * .060, El + hg * .060, .026))
        add('humerus' + s, humerus, *around([Sh, El], .105), 900, Wt(**{ua: 1}), bonep(.08, .5), h=.0054, stuff={'grain': grain(U)})
        # ulna and radius, with air between them; the point of the elbow grows into a spike, and two more stand on the ulna
        tip = El - F.y * .175 + pt * .105; ul = curve([El + pt * .030 - F.y * .030, F.at(.25) + pt * .022 - hg * .022, F.at(.60) + pt * .016 - hg * .038, Wr - F.y * .006 - hg * .026], 12); ra = curve([El - pt * .006 + F.y * .030 + hg * .034, F.at(.28) + hg * .046, F.at(.62) + hg * .052, Wr - F.y * .006 + hg * .022], 12)
        def forearm(P, El=El, Wr=Wr, F=F, hg=hg, pt=pt, ul=ul, ra=ra, tip=tip):
            d = blend(.014, tube(P, ul, [(0, .036), (.18, .030), (.45, .0215), (.85, .0175), (1, .0225)]), tube(P, ra, [(0, .029), (.12, .0215), (.45, .0230), (.82, .0315), (1, .0340)]), ell(P, Wr - F.y * .004, (.046, .034, .040))); d = blend(.016, d, tube(P, curve([El + pt * .034 - F.y * .010, El + pt * .062 - F.y * .085, tip], 7), [(0, .036), (.45, .026), (1, .0050)]))
            for a, l, r in ((.34, .105, .0170), (.58, .080, .0140)): b = F.at(a) + pt * .018 - hg * .030; d = blend(.012, d, tube(P, curve([b, b + pt * l * .55 - F.y * l * .15, b + pt * l * .9 - F.y * l * .75], 6), [(0, r * 1.25), (.5, r * .8), (1, .0040)]))
            return d
        add('forearm' + s, forearm, *around([El, Wr, tip, F.at(.5)], .085), 1300, Wt(**{fa: 1}), bonep(.09, .5), h=.0052, stuff={'grain': grain(F)})
        # the hand: small bones at the wrist, three long fingers and a thumb, each ending in a sickle claw
        hs = S['hand']; a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; K.grips[s] = (Wr + a * .088 * hs, a, g, p); R_ = np.stack([a, g, p], 1)
        fing = [[(.014, y * .50, -.004), (.070, y * 1.00, -.014), (.122, y * 1.38, -.026), (.175 * l, y * 1.75, -.010)] for y, l in ((-.040, .96), (0., 1.05), (.040, 1.))]; claws = [curve([f[3], (f[3][0] + .060, f[3][1] * 1.16, .006), (f[3][0] + .125, f[3][1] * 1.30, .046), (f[3][0] + .165, f[3][1] * 1.36, .104)], 9) for f in fing]; thumb = [(.006, .026, .000), (.048, .076, .022), (.088, .092, .046)]; claws.append(curve([thumb[2], (.120, .100, .070), (.145, .100, .108), (.150, .094, .140)], 8))
        def fingers(P, Wr=Wr, R_=R_):
            q = (P - Wr) @ R_ / hs; d = blend(.006, ell(q, (0, 0, 0), (.026, .034, .025)), *[ell(q, (.018 + .003 * (i % 2), y, .004 * (-1) ** i), (.0175, .0155, .0190)) for i, y in enumerate((-.026, 0., .026))])
            for f in fing: d = smin(d, bone(q, f, [.0165, .0185, .0172, .0155], .60, .004), .005)
            return smin(d, bone(q, thumb, [.0170, .0172, .0150], .62, .004), .005) * hs
        def clawf(P, Wr=Wr, R_=R_): q = (P - Wr) @ R_ / hs; return np.min([tube(q, c, [(0, .0140), (.12, .0170), (.55, .0110), (1, .0030)]) for c in claws], 0) * hs
        def cT(P, Wr=Wr, R_=R_):
            q = (P - Wr) @ R_ / hs; b = np.full(len(q), 9.); o = np.zeros(len(q))
            for c in claws: T, O, D = along(q, c); e = (O * O).sum(1); w = e < b; b[w] = e[w]; o[w] = T[w]
            return o
        def bent(P, Wr=Wr, R_=R_): q = (P - Wr) @ R_ / hs; return sst(.066, .078, q[:, 0]) * sst(.075, .060, q[:, 1] - .25 * q[:, 0] + .01)
        wH = Wt(**{'Claw' + s: bent, 'Hand_' + s: lambda P, bent=bent: 1 - bent(P) + 1e-4})
        add('hand' + s, fingers, *around([Wr - a * .05] + [Wr + R_ @ (A(v) * hs) for f in fing + [thumb] for v in f], .04), 1150, wH, bonep(.11, .3), h=.0044, stuff={'grain': grain(F)})
        add('claws' + s, clawf, *around([Wr + R_ @ (v * hs) for c in claws for v in c], .035), 720, wH, lambda t, cT=cT: (lambda k, T: mix(mix(tone(k - .12, 'ivory') * [.92, .80, .68], tone(k + .06, 'ivory'), sst(.02, .22, T)), tone(k + .20, 'ivory'), sst(.5, .9, T)))(value(t) + .12 + .04 * np.sin(cT(t['P']) * 60), cT(t['P'])), h=.0044, res=1.1)
        # thigh bone, shin bones and kneecap
        wl, ws, wf = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s; tr = Th + A([.056 * x, -.030, -.004]); T = Limb(tr, Kn); Q_ = Limb(Kn, An)
        def femur(P, Th=Th, Kn=Kn, T=T, tr=tr, x=x):
            q = P - A([0, 0, 1.]) * (.018 * np.sin(pi * np.clip((P - tr) @ T.y / T.L, 0, 1)))[:, None]; t, r, th = T(q); d = smax((r - prof(t, [(-.10, .040), (.08, .046), (.25, .037), (.50, .0300), (.78, .037), (1, .050)]) * (1 + .06 * np.cos(3 * th + 1))) * .9, np.maximum(-.06 - t, t - 1.) * T.L, .02)
            d = blend(.022, d, cap(P, Th, tr + [0, .004, 0], .034, .038), ell(P, Th, (.050, .050, .050)), ell(P, tr + A([.006 * x, .022, -.006]), (.034, .046, .038))); return blend(.014, d, ell(P, Kn + A([.030, 0, -.004]), (.036, .046, .050)), ell(P, Kn + A([-.030, 0, -.004]), (.036, .046, .050)))
        add('femur' + s, femur, *around([Th, tr, Kn], .085), 900, Wt(**{wl: 1}), bonep(.10, .5, .12), h=.0056, stuff={'grain': grain(T)})
        fb = curve([Kn + A([.056 * x, -.072, -.012]), Q_.at(.45) + A([.062 * x, 0, -.016]), An + A([.042 * x, .004, -.006])], 9)
        def shin(P, Kn=Kn, An=An, Q_=Q_, fb=fb, x=x):
            t, r, th = Q_(P); d = smax((r - prof(t, [(.08, .056), (.20, .042), (.50, .0285), (.80, .0310), (1, .044)]) * (1 + .13 * np.exp(-(th / .5) ** 2))) * .9, np.maximum(.10 - t, t - 1.) * Q_.L, .02); d = blend(.018, d, ell(P, Kn + A([0, -.060, 0]), (.066, .030, .052)), ell(P, Kn + A([0, -.088, .038]), (.020, .030, .016)), ell(P, An + A([-.034 * x, .006, 0]), (.020, .032, .024)))
            return blend(.008, d, tube(P, fb, [(0, .0220), (.15, .0140), (.8, .0140), (1, .0215)]))
        add('shin' + s, shin, *around([Kn, An], .09), 1000, Wt(**{ws: 1}), bonep(.12, .5, .18), h=.0056, stuff={'grain': grain(Q_)})
        kc = Kn + A([.002 * x, .006, .058]); add('knee' + s, lambda P, kc=kc: blend(.010, ell(P, kc, (.036, .042, .022)), cap(P, kc + [0, -.02, -.004], kc + [0, -.075, -.016], .018, .012)), *around([kc, kc - [0, .07, 0]], .05), 260, Wt(**{wl: .45, ws: .55}), bonep(.12, .0, .10), h=.0050)
        # the foot: long toe bones that spread every way, as roots would, and hook into the ground
        fo = A([An[0], 0, An[2]]); toes = []
        for i, (an, L_, r0) in enumerate(((-.58, .245, .0235), (-.12, .285, .0255), (.34, .275, .0245), (.92, .225, .0220), (2.45, .170, .0230), (-2.40, .180, .0230))): an = an * x; e = A([np.sin(an + .10 * x), 0, np.cos(an + .10 * x)]); n = np.cross(e, [0, 1., 0]) * .012 * (-1) ** i; toes.append(([An + e * .022 - [0, .026, 0], fo + e * L_ * .44 + n + [0, .066, 0], fo + e * L_ * .74 - n + [0, .034, 0]], r0, curve([fo + e * L_ * .74 - n + [0, .034, 0], fo + e * L_ * .96 + [0, .032, 0], fo + e * (L_ + .060) + n * 1.4 + [0, .004, 0]], 6)))
        def foot(P, An=An, toes=toes):
            d = blend(.012, ell(P, An + A([0, -.004, 0]), (.046, .044, .048)), ell(P, An + A([0, -.034, .026]), (.044, .028, .040)), ell(P, An + A([0, -.034, -.026]), (.036, .028, .036)))
            for c, r, cl in toes: d = smin(d, smin(bone(P, c, [r, r * 1.02, r * .86], .62, .004), tube(P, cl, [(0, r * .78), (.25, r * .80), (1, .0045)]), .004), .007)
            return smax(d, -P[:, 1] - .004, .006)
        lo, hi = around([An] + [v for c, _, cl in toes for v in [*c, *cl]], .05); lo[1] = -.02; add('foot' + s, foot, lo, hi, 1500, Wt(**{wf: 1}), bonep(.14, .6, .27), h=.0054)
        if x < 0: shrooms('shroomsleg' + s, [(fo + A([-.085, .060, .055]), (-.5, 1., .3), .040, .042, .028), (fo + A([-.060, .070, -.060]), (-.7, 1., -.6), .030, .030, .020), (Q_.at(.38) + A([-.066, 0, -.010]), (-.9, 1., .1), .032, .036, .024)], 560, Wt(**{wf: lambda P: 1. * (P[:, 1] < .24) + 1e-6, ws: lambda P: 1. * (P[:, 1] >= .24)}), h=.0046)
        b = F.at(.45) + hg * .050; shrooms('shroomsarm' + s, [(b, tuple(hg * .7 + A([0, .8, 0])), .030, .040, .026), (F.at(.64) + hg * .056, tuple(hg + A([0, .5, 0])), .022, .029, .019)] if x > 0 else [(U.at(.56) + A([-.026, .008, 0]), (-.7, 1., .1), .034, .044, .029), (U.at(.72) + A([-.030, .006, .008]), (-.9, .8, .3), .024, .030, .020)], 420, Wt(**{fa if x > 0 else ua: 1}), h=.0042)
    return K

if __name__ == '__main__': finish('Leshy', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
