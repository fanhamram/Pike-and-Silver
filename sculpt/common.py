"""What every hero shares: proportions, colours, the painter, a head, gloved hands, and the steps from sculpt to file.
The look follows League of Legends: clean shapes, big folds, light painted in from above, brightest at the head."""
import sys, os, pickle, time
from types import SimpleNamespace
from clay import *
from bake import *
from surface import Surface, FEEL
pi = np.pi
RAMPS = dict(  # dark to light; the hue shifts as well as the brightness
    red=['2c0720', '6d1030', 'b01c30', 'dc3230', 'f25a38', 'ff8f58', 'ffd2a0'], yellow=['5a2418', 'a4541a', 'dc8e1c', 'f8bc2c', 'ffd84e', 'fff08a', 'fffbd8'],
    blue=['12083c', '1c2280', '1f4cc0', '2a7ce6', '4aaaf6', '8cd6ff', 'd8f6ff'], white=['4a3c70', '7a6c9c', 'aa9cc0', 'd0c4d2', 'e8dfdc', 'f8f0e4', 'ffffff'],
    steel=['1a1a3a', '3a4270', '6478a4', '94aacc', 'c0d4e8', 'e6f2fb', 'ffffff'], gold=['3a1424', '7c3420', 'bc6a1c', 'e8a22c', 'ffd050', 'fff0a0', 'fffff0'],
    leather=['220c1a', '4a1e20', '7c3c26', 'aa6032', 'd08a4a', 'ecb878', 'ffe4b4'], glove=['1c0a1a', '3a1820', '5c2c26', '824630', 'a8683e', 'cc9660', 'f0cc98'],
    skin=['5a1c30', 'a04a40', 'd88058', 'f4aa7c', 'ffc89e', 'ffdfc0', 'fff4e4'], beard=['3a0c18', '7c2214', 'bc4a16', 'e6781f', 'fb9f3c', 'ffc674', 'ffeab8'],
    wood=['240c18', '4c2020', '7c3c28', 'a86038', 'd08c54', 'eebc84', 'ffe6bc'], black=['0a0616', '181228', '2a2440', '423e60', '666888', '9aa2bc', 'dce4f0'],
    green=['0a1c30', '0f4038', '17704a', '2f9e54', '62c866', 'a8ea86', 'e8ffc0'], moss=['120c24', '22283c', '32464c', '4a6a5e', '749572', 'aac49c', 'e4f2d0'],
    marble=['4a3e66', '8478a0', 'b8aec4', 'dcd4d8', 'f0eae2', 'fbf6ec', 'ffffff'], night=['080616', '12122e', '20244e', '343e74', '5566a0', '8a9ccc', 'cfdcf4'], bronze=['2a1020', '5a2420', '964a20', 'c87a30', 'eaa850', 'ffd68c', 'fff4d0'],
    teal=['04283c', '065a68', '0c8c8c', '22b8a4', '64dcc0', 'a8f4dc', 'e8fff4'], ember=['a01a08', 'e04010', 'ff7418', 'ffa42c', 'ffd050', 'fff090', 'ffffe0'],
    spirit=['0a3a4a', '0c7a78', '1cc2a0', '5cf0b4', 'b0ffd0', 'e4ffe8', 'ffffff'], bone=['241432', '583a4c', '92705e', 'c6a680', 'e8d4aa', 'faf0d0', 'fffef2'], bark=['120a1e', '2a1a30', '48303c', '6e4c48', '9a7058', 'c49c72', 'ecd4a6'],
    lichen=['10142c', '20323e', '3a5a44', '66864a', '9cae54', 'd2d274', 'f8f4ba'], cap=['1e0838', '46125e', '7c2290', 'b43cb0', 'e06ac4', 'f8a8d8', 'ffe4f2'], straw=['2c1222', '6c3a22', 'ac742a', 'dcaa40', 'f6d268', 'feeea2', 'fffce0'], oldwood=['120e1e', '2c2638', '4e444e', '756862', '9c8c7a', 'c6b598', 'eee2c6'],
    wine=['1a0616', '3c0a24', '6a1230', '94203a', 'bc3c48', 'de6c64', 'f8b49c'], rust=['180a18', '40182a', '76302a', 'a8502e', 'd07e4a', 'eab48a', 'fce6d0'], sack=['281824', '54403e', '886a50', 'b49066', 'd8b688', 'f0daae', 'fef4d8'], sand=['4a2230', '7c4236', 'ac6e42', 'd09a58', 'e8be7c', 'f6dca2', 'fff4d4'],
    orb=['0a1a6a', '1440c8', '1e7cf4', '4cb8ff', '9ce2ff', 'dcf8ff', 'ffffff'], hair=['1c0814', '3a1620', '5c2a22', '834430', 'b06c48', 'd8a074', 'f8d4a8'])

def mix(a, b, k): return a + (b - a) * np.asarray(k)[..., None]
def around(pts, r): p = A(pts, float); return p.min(0) - r, p.max(0) + r
def dark(c, e, k=.38, w=.28):
    if NOW['skin'] is not None and NOW['skin'].feel: return c
    return c * (1 - k * np.exp(-((e - .5) / w) ** 2))[:, None]   # a drawn line where two colours meet
def glow(c, m):
    "marks spots that light up when their hero uses magic"
    s = NOW['skin']
    if s is not None: s.lit = np.maximum(s.lit, np.clip(m, 0, 1))
    return c
NOW = dict(skin=None)   # the surface being painted, so each colour picks up the marks of its material
def tone(k, col):
    s = NOW['skin']; k = np.asarray(k, float)
    if s is None or k.shape != (s.n,): return ramp(k, RAMPS[col])
    m = s.of(col)
    if s.feel: return s.code(m)
    d, tint = s.marks(m); return ramp(k + d, RAMPS[col]) * tint

def joints(S):
    k, w = S['leg'], S['wide']; up = (k - 1) * .95; j = dict(hips=(0, .98, 0), spine=(0, 1.13, 0), chest=(0, 1.29, 0), neck=(0, 1.55 - S.get('sunk', 0) / 2, S.get('ahead', 0) / 2 - .005), head=(0, 1.66 - S.get('sunk', 0), S.get('ahead', 0) + .01), shoulder=(.262 * w, 1.475, -.01), elbow=(.262 * w + .223, 1.225, -.035), wrist=(.262 * w + .413, 1.015, .03))
    a_ = S.get('arm', 1.); sh0 = j['shoulder']; j.update({n: tuple(sh0[i] + (j[n][i] - sh0[i]) * a_ for i in range(3)) for n in ('elbow', 'wrist')}); j = {n: A([x, y + up, z]) for n, (x, y, z) in j.items()}
    j.update({n: A([x, y * k, z]) for n, (x, y, z) in dict(thigh=(.13, .95, 0), knee=(.175, .53, .02), ankle=(.195, .115, -.025)).items()}); j.update({n: A(v, float) for n, v in S.get('place', {}).items()}); return j   # place: joints that are somewhere else, for a body that is not a person's

def kit(S, extra):
    "extra(J, HC): the hero's own bones, as (name, parent, place)"
    J = joints(S); up = J['hips'][1] - .98; top = 1.95 + up; key = nrm(A([.42, .80, .44])); parts = []; HC = J['head'] + A([0, .085 * S['head'], 0]); hk = S['head']
    bones = [('Root', None, A([0, 0, 0.])), ('Hips', 'Root', J['hips']), ('Spine', 'Hips', J['spine']), ('Chest', 'Spine', J['chest']), ('Neck', 'Chest', J['neck']), ('Head', 'Neck', J['head'])]
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); bones += [('UpperArm.' + s, 'Chest', J['shoulder'] * m), ('Forearm.' + s, 'UpperArm.' + s, J['elbow'] * m), ('Hand.' + s, 'Forearm.' + s, J['wrist'] * m), ('Thigh.' + s, 'Hips', J['thigh'] * m), ('Shin.' + s, 'Thigh.' + s, J['knee'] * m), ('Foot.' + s, 'Shin.' + s, J['ankle'] * m)]
    bones += [(n, p, A(j, float)) for n, p, j in extra(J, HC)] + [('Weapon', 'Root', A([0, 0, 0.]))]; ids = {b[0]: i for i, b in enumerate(bones)}
    def Wt(**k):
        def f(P):
            o = np.zeros((len(P), len(bones)))
            for n, v in k.items(): o[:, ids[n.replace('_', '.')]] = v(P) if callable(v) else v
            return o / np.maximum(o.sum(1, keepdims=True), 1e-9)
        return f
    def add(name, f, lo, hi, tris, w, paint, h=.0065, group=0, res=1., stuff=None, flat=False, squash=(1, 1, 1), soft=.0025):
        "stuff: which material each colour is here, where it is not the usual one. Its 'grain' turns a place so that wood runs along +Y. flat: for masonry, whose walls need few triangles and sharp corners. squash: press it this way while it is laid out, so that a face stays in one piece. soft: how far apart the surface is felt for the light on it"
        if name in S.get('skip', ()): return
        if flat: lo = A(lo, float) - [.0037, .0029, .0033]   # so that no wall lies exactly on the grid
        a, b = (None, None) if 'REPAINT' in os.environ else mesh(f, lo, hi, h, 10 ** 9 if flat else int(tris * S['tris']))
        if flat and a: from scenery_kit import slim; b = slim(*a, int(tris * S['tris']))
        parts.append(dict(name=name, f=f, lo=lo, hi=hi, high=a, low=b, w=w, paint=paint, group=group, res=res, stuff=stuff or {}, squash=squash, soft=soft))
    def value(t):
        "one brightness from 0 to 1: painted light, shade in the folds, bright edges, lighter toward the head"
        L = .5 + .5 * (t['N'] @ key); ao = sst(.08, .95, t['ao']); gy = sst(-.1, top, t['P'][:, 1]); br = noise(t['P'] * [1, .4, 1], 26) * .6 + noise(t['P'], 60) * .4 - .5; bounce = .07 * np.clip(-t['N'][:, 1], 0, 1) * ao
        return .13 + (.12 + .74 * L ** 1.2) * (.38 + .62 * ao) - .11 + (gy - .62) * .28 + br * .06 + bounce + .17 * np.clip(t['cv'], 0, 1) - .22 * np.clip(-t['cv'], 0, 1)
    def cloth(col, lining=None, on=None, k0=0., trim=None, edge=None, sheen=0.):
        def f(t):
            k = value(t) + k0 + sheen * np.sin((t['N'] @ key) * 6 + noise(t['P'], 8) * 3); c = tone(k, col)
            if lining: o = on(t['P']); c = dark(mix(tone(k * .92 - .03, lining), c, o), o, .42)
            if edge: e = edge(t['P']); c = dark(mix(c, tone(k + .06, trim), e), e, .32)
            return c
        return f
    def metal(col='steel', extra=None, k0=0.):
        def f(t):
            q = t['N'] @ nrm(A([.15, .9, .4])); k = .42 + .30 * q + .19 * np.sin(q * 7.5 + 1 + noise(t['P'], 9) * 2) + .30 * np.clip(t['cv'], 0, 1) - .28 * np.clip(-t['cv'], 0, 1); k = k * (.45 + .55 * sst(.05, .9, t['ao'])) - .04 + k0; c = tone(k, col)
            return c if extra is None else extra(t, c, k)
        return f
    # ---- a head: the face is one sculpted solid, its features painted on
    H = lambda x, y, z: HC + A([x, y, z]) * hk
    def gash(q):
        "an old sword cut from the brow over the eye to the cheek: how far across it, and how wide it is there"
        y = q[:, 1]; path = prof(y, [(-.062, -.0790), (-.040, -.0690), (-.022, -.0655), (-.002, -.0580), (.024, -.0530), (.040, -.0475), (.054, -.0465), (.078, -.0360)]) + .0009 * np.sin(y * 260) + .0003 * np.sin(y * 700 + 1)
        w = .0062 * prof(y, [(-.064, 0), (-.050, .45), (-.026, 1.), (-.004, .62), (.024, .62), (.042, 1.), (.062, .7), (.080, 0)]) * (1 + .22 * np.sin(y * 300 + 2)); eye = sst(-.003, -.009, y) + sst(.0195, .0235, y); return (q[:, 0] - path) * .93, np.maximum(w, 1e-4), eye * (q[:, 2] > .05) * (w > 2e-4)
    def skull(P, jaw=1., scar=False):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); h = H
        d = blend(.05, ell(X, h(0, .015, 0), A([.108, .125, .122]) * hk), rbox(X, h(0, -.075, .045), A([.070 * jaw, .055, .062]) * hk, .035)); d = blend(.03, d, ell(X, h(.060, -.030, .082), A([.034, .026, .030]) * hk)); d = blend(.025, d, ell(X, h(0, -.118, .092), A([.030, .020, .022]) * hk))
        d = blend(.018, d, cap(X, h(.014, .040, .119), h(.076, .046, .088), .018 * hk, .013 * hk)); d = smax(d, -ell(X, h(.043, .010, .137), A([.027, .017, .023]) * hk), .012)
        d = blend(.012, d, cap(X, h(0, .028, .121), h(0, -.026, .151), .0115 * hk, .019 * hk)); d = blend(.008, d, ell(X, h(.017, -.031, .134), A([.0135, .0115, .015]) * hk)); d = smax(d, -ell(X, h(.0095, -.044, .146), A([.0055, .005, .008]) * hk), .004)
        d = blend(.008, d, ell(X, h(.043, .008, .108), A([.0195, .0145, .0145]) * hk)); d = blend(.005, d, cap(X, h(.022, .021, .121), h(.064, .018, .106), .0055 * hk, .005 * hk))   # upper lids
        ear = smax(ell(X, h(.114, -.004, -.004), A([.014, .036, .024]) * hk), -ell(X, h(.127, -.002, .004), A([.008, .022, .013]) * hk), .006); d = blend(.008, d, ear)
        d = blend(.007, d, cap(X, h(0, -.071, .128), h(.022, -.074, .119), .0085 * hk, .005 * hk)); d = blend(.007, d, cap(X, h(0, -.086, .125), h(.017, -.084, .118), .0095 * hk, .006 * hk))
        if scar: s, w, on = gash((P - HC) / hk); a = np.abs(s) / w; d = d + hk * on * np.minimum(w / .0062, 1) * (.0042 * np.exp(-(a / .62) ** 2) - .0024 * np.exp(-((a - 1.35) / .45) ** 2))   # a groove between two raised lips
        return blend(.03, d, cap(X, J['neck'] + [0, -.02, 0], h(0, -.05, -.01), .074, .068))
    def face(brow, eyes='1f8cf0', scar=False):
        def f(t):
            q = (t['P'] - HC) / hk; sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; k = value(t) + .11 + .05 * np.exp(-((y + .01) / .06) ** 2); c = tone(k, 'skin'); fr = z > .06
            red = np.exp(-(((x - .062) / .026) ** 2 + ((y + .032) / .02) ** 2)) + np.exp(-((x / .020) ** 2 + ((y + .030) / .018) ** 2)) + .6 * (x > .100); c = mix(c, c * [1.05, .72, .64], np.clip(.55 * red, 0, 1) * (fr | (x > .1)))
            c = mix(c, c * [.80, .72, .80], .35 * fr * sst(-.055, -.10, y)); c = mix(c, c * [.62, .42, .46], .62 * fr * np.exp(-(((x - .043) / .030) ** 2 + ((y - .010) / .016) ** 2))); c = mix(c, c * [.72, .5, .5], .35 * fr * np.exp(-(((x - .046) / .022) ** 2 + ((y + .012) / .0035) ** 2)))
            c = mix(c, c * [.80, .58, .54], .5 * fr * np.exp(-((x - .003 - .5 * np.maximum(-.02 - y, 0) - .026) / .004) ** 2) * sst(-.03, -.04, y) * sst(-.075, -.06, y))   # from nose to mouth
            for yy in (.066, .080): c = mix(c, c * [.84, .64, .6], .35 * fr * np.exp(-((y - yy + 1.5 * x * x) / .0022) ** 2) * (x < .055))
            lip = np.maximum(np.exp(-(((x) / .022) ** 4 + ((y + .073) / .0055) ** 2)), np.exp(-(((x) / .018) ** 4 + ((y + .087) / .0065) ** 2))); c = mix(c, c * [.94, .56, .56], .8 * fr * lip); c = mix(c, c * [.4, .2, .25], .8 * fr * np.exp(-((y + .0790 + 1.2 * x * x) / .0018) ** 2) * (x < .026))
            e = ((x - .043) / .0212) ** 2 + ((y - .008 - .10 * (x - .043)) / .0112) ** 2; c = mix(c, A([.97, .94, .92]) * (1 - .30 * sst(.004, .018, y - .0))[:, None], fr * sst(1.08, .90, e)); ir = np.hypot(x - .042, y - .0085); inn = sst(1.0, .92, e)
            c = mix(c, hexc(eyes) * .55, fr * inn * sst(.0112, .0100, ir)); c = mix(c, hexc(eyes) * (1.25 - 40 * np.clip(y - .0085, -.008, .008))[:, None], fr * inn * sst(.0096, .0080, ir)); c = mix(c, A([.04, .02, .06]), fr * inn * sst(.0055, .0044, ir)); c = mix(c, A([1, 1, 1.]), fr * inn * sst(.0034, .0024, np.hypot(sx - .042 * np.sign(sx) - .0035, y - .0135)))
            c = mix(c, A([.13, .04, .07]), fr * np.exp(-((e - 1.10) / .20) ** 2) * sst(.003, .008, y + .0 * x)); c = mix(c, c * [.7, .42, .42], .6 * fr * np.exp(-((e - 1.12) / .16) ** 2) * (y < .004))
            b = np.abs(y - .040 - .10 * (x - .02) + 1.6 * np.maximum(x - .06, 0) ** 1.2) / (.0100 - .05 * np.maximum(x - .05, 0)); c = mix(c, tone(k - (.28 if brow == 'hair' else .10) + .10 * np.sin((x * 1.4 + y) * 520), brow), fr * sst(1.15, .7, b) * sst(.008, .016, x) * sst(.090, .078, x))
            if scar:   # healed skin: a pale shiny floor, pink swollen lips, stitch marks, and no eyebrow where it crosses
                s, w, on = gash(q); a = np.abs(s) / w; heal = tone(value(t) + .10, 'skin'); c = mix(c, heal * [1.0, .80, .76], on * sst(2.3, 1.5, a)); c = mix(c, heal * [1.0, .68, .63], .7 * on * np.exp(-((a - 1.25) / .5) ** 2)); c = mix(c, heal * [.74, .42, .42], .65 * on * np.exp(-((a - .72) / .22) ** 2)); c = mix(c, heal * [1.06, .90, .86], on * sst(.55, .30, a))
                st = np.exp(-(((y / .0125) % 1 - .5) / .13) ** 2) * sst(3.0, 2.6, a) * sst(1.2, 1.5, a) * (w > .003); c = mix(c, heal * [.84, .56, .54], .5 * on * st)
            return c
        return f
    def comb(P, n, d=.0045, tw=16): return d * hk * (np.abs(np.sin(np.arctan2(P[:, 0] - HC[0], P[:, 2] - HC[2] + .05) * n + P[:, 1] * tw + 1.2 * np.sin(P[:, 1] * 38))) - .5)
    def strands(col, k0=0.):
        def f(t): q = (t['P'] - HC) / hk; an = np.arctan2(q[:, 0], q[:, 2] + .05); k = value(t) + .03 + k0 + .08 * np.sin(an * 34 + q[:, 1] * 30 + 2 * np.sin(q[:, 1] * 38)) + .05 * np.sin(an * 71 + q[:, 1] * 44) + .15 * np.exp(-((q[:, 1] + .12) / .03) ** 2) + .12 * np.exp(-((q[:, 1] - .02) / .025) ** 2); return tone(k, col)
        return f
    # ---- a gloved fist, closed round a shaft
    grips = {}
    def fist(s, x, F, Wr, col='glove', tris=520):
        a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; hs = S['hand']; grips[s] = (Wr + a * .088 * hs, a, g, p); R_ = np.stack([a, g, p], 1)
        def hand(P):
            q = (P - Wr) @ R_ / hs; d = blend(.02, rbox(q, (.055, 0, -.030), (.048, .050, .024), .02), cap(q, (-.03, 0, -.01), (.03, 0, -.02), .042, .040))
            for i, gy in enumerate((-.042, -.014, .014, .042)):
                l = (.92, 1., 1.02, .96)[i]; fr = .0162; pts = [(.090, gy, -.036), (.122 * l, gy, -.012), (.124 * l, gy, .022), (.096, gy, .040), (.066, gy, .034)]
                for u, v in zip(pts, pts[1:]): d = smin(d, cap(q, u, v, fr), .005)
                d = blend(.008, d, ell(q, (.092, gy, -.048), (.015, .0125, .010)))   # knuckles
                d = smax(d, .0 - ell(q, (.060, gy + .014, -.056), (.030, .0022, .004)), .003) if i < 3 else d
            th_ = np.minimum(cap(q, (.020, .045, -.010), (.050, .064, .028), .021, .019), cap(q, (.050, .064, .028), (.098, .048, .058), .019, .015)); return smin(d, th_, .010) * hs
        def paint(t): q = (t['P'] - Wr) @ R_ / hs; k = value(t) + .05; c = tone(k, col); st = np.exp(-((np.abs(q[:, 1]) - .036) / .0018) ** 2) * (q[:, 2] < -.03) * (q[:, 0] < .075) * (np.sin(q[:, 0] * 900) > -.2); return mix(c, tone(k + .22, col), st * .8)
        lo, hi = around([Wr - a * .05, Wr + a * .15 * hs], .10 * hs); add('hand' + s, hand, lo, hi, tris, Wt(**{'Hand_' + s: 1}), paint, h=.0045, res=1.15)
    return SimpleNamespace(**{k: v for k, v in locals().items() if k not in ('S', 'extra')})

def finish(hero, build, out, T=2048, size=1024, only=None, **more):
    "sculpt, bake, paint, save. With REPAINT=1 set it reuses the last bake and only paints again."
    t0 = time.time(); K = build(); parts = [p for p in K.parts if not only or any(p['name'].startswith(o) for o in only)]; keep = out + '.bake'
    if 'REPAINT' in os.environ: R, t = pickle.load(open(keep, 'rb'))
    else: R, t = bake(parts, T); pickle.dump((R, t), open(keep, 'wb'))
    print('bake %.0fs' % (time.time() - t0), len(R['I']), 'triangles', ' '.join('%s:%d' % (p['name'], n) for p, n in zip(parts, np.bincount(R['pid'][R['I'][:, 0]], minlength=len(parts))))); col = np.zeros((len(t['Y']), 3)); feel = np.ones_like(col)
    for j, p in enumerate(parts):
        i = np.nonzero(t['pid'] == j)[0]
        if not len(i): continue
        q = {k: v[i] for k, v in t.items() if isinstance(v, np.ndarray) and len(v) == len(t['Y'])}; s = NOW['skin'] = Surface(q, p['stuff']); col[i] = p['paint'](q); s.feel = True; feel[i] = p['paint'](q) if p['name'] != 'head' else s.code('skin'); feel[i, 2] = 1 - s.lit   # the third number is 1 where nothing glows
    NOW['skin'] = None; img = sheet(t, col, size); orm = sheet(t, np.clip(feel, 0, 1)[:, [2, 0, 1]], size // 2); R['group'] = A([p['group'] for p in parts])[R['pid']]; R['names'] = [p['name'] for p in parts]
    pickle.dump(dict(hero=hero, R=R, bones=K.bones, grips=K.grips, img=img, orm=orm, **more), open(out, 'wb')); print('done %.0fs' % (time.time() - t0))
