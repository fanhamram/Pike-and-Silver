"""Condamne, a French fire witch: they hanged her, and the rope broke. She still wears it, and carries a piece of the gallows with a fire basket where the rope was.
python condamne.py out.pkl [final]

From the references: French and Flemish countrywomen of the 1620s to 1660s (Le Nain, Siberechts) wore a loose linen shirt with the sleeves pushed up, a tight
bodice laced in front with straps over the shoulders, and a wool skirt hitched up over a shorter petticoat to work in; bodice and skirt seldom match.
The condemned went to the scaffold barefoot, in the shirt, wrists tied. A hangman's knot is six or seven turns round the loop, its eye at the side of the neck.
A gallows is a hewn post and a beam, pegged, with a brace between. A cresset is an iron basket of upright straps and two or three hoops, hung from a bracket."""
from common import *
from kratt import tube, lash, turnm
S = dict(hand=.96, head=.97, leg=1.13, wide=.73, arm=.96, sunk=-.035, tris=.80)
ARM = A([.36, .985, 0.])   # where the basket hangs on the weapon
EYE = 'e8761a'

def lay(P, c, r, twist=520., dig=.10, strands=3):
    "a rope along a curve: twisted strands. r: [(share of its length, radius)]"
    T, O, D = along(P, c); ref = nrm(np.cross(D, A([.31, .2, .93]))); up = np.cross(D, ref); a = np.arctan2((O * up).sum(1), (O * ref).sum(1)); R = prof(T, r); L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
    return np.sqrt((O * O).sum(1)) - R * (1 - dig + dig * 1.6 * np.abs(np.cos(strands / 2 * (a + T * L * twist / strands * .55))))
def ropep(K, k0=0.):
    def f(t): k = K.value(t) + .06 + k0; return tone(k + .10 * np.clip(t['cv'], -1, 1), 'sack')
    return f

def build():
    def more(J, HC):
        h = J['hips']; c = J['chest']
        return [('Plume', 'Head', HC + A([0, -.10, -.125])), ('PlumeTip', 'Plume', HC + A([0, -.34, -.17])), ('SkirtF', 'Hips', h + A([0, .03, .09])), ('SkirtB', 'Hips', h + A([0, .03, -.09])), ('SkirtL', 'Hips', h + A([.12, .03, 0])), ('SkirtR', 'Hips', h + A([-.12, .03, 0])),
                ('SkirtBT', 'SkirtB', h + A([0, -.42, -.22])), ('Rope', 'Chest', c + A([.055, .125, .125])), ('RopeTip', 'Rope', c + A([.07, -.08, .15])), ('FingL', 'Hand.L', J['wrist'] + nrm(J['wrist'] - J['elbow']) * .085 * S['hand']), ('Basket', 'Weapon', ARM)]
    K = kit(S, more); J, HC, H, hk, add, Wt, cloth, metal, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.cloth, K.metal, K.value, K.up
    def sec(P): return np.arctan2(P[:, 0], P[:, 2] / .80), np.hypot(P[:, 0], P[:, 2] / .80)
    def wrap(a): return (a + pi) % (2 * pi) - pi
    # ------------------------------------------------------------ the body under it all
    tp = [(.90 + dy, .170), (1.00 + dy, .172), (1.07 + dy, .146), (1.135 + dy, .119), (1.20 + dy, .122), (1.30 + dy, .144), (1.39 + dy, .152), (1.455 + dy, .150), (1.505 + dy, .118), (1.545 + dy, .076), (1.58 + dy, .054), (1.64 + dy, .050)]
    def body(P):
        th, r = sec(P); y = P[:, 1]; d = (r - prof(y, tp)) * .8; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = blend(.045, d, ell(X, (.064, 1.345 + dy, .084), (.066, .070, .058)))
        return blend(.035, d, cap(X, (.06, 1.50 + dy, -.020), J['shoulder'] + [-.01, .012, 0], .042, .046))
    def onto(x, y, out=0., back=False):
        "the place on the body at x, y, and so far out from it"
        z = np.linspace(.32, 0, 220) * (-1 if back else 1); d = body(np.stack([0 * z + x, 0 * z + y, z], 1)); i = int(np.argmax(d < out)); return A([x, y, z[i] if d[i] < out else 0.])
    wT = Wt(Hips=lambda P: sst(1.13 + dy, 1.01 + dy, P[:, 1]), Spine=lambda P: sst(1.01 + dy, 1.13 + dy, P[:, 1]) * sst(1.33 + dy, 1.19 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.19 + dy, 1.33 + dy, P[:, 1]))
    def burn(P):
        "the mark the rope left: a raw band round the neck that climbs toward the knot, under her left ear"
        q = P - (J['neck'] + A([0, .065, .005])); a = np.arctan2(q[:, 0], q[:, 2]); y = q[:, 1] - .030 * np.cos(a - 1.9); w = np.exp(-(y / .0125) ** 2); tw = np.sin((a * .055 + y * .8) * 480); return w, tw, np.exp(-((np.abs(y) - .017) / .005) ** 2)
    def skinp(t, k0=.0):
        k = value(t); k = .46 + .80 * (k - .46) + .035 + k0; c = tone(k, 'skin'); w, tw, e = burn(t['P']); c = mix(c, c * [.80, .34, .34], np.clip(w * (.78 + .22 * tw), 0, 1)); return mix(c, c * [.90, .56, .58], .6 * e)
    def neck_w(P): return sst(1.52 + dy, 1.60 + dy, P[:, 1])
    def bust(P):   # collarbones, and the hollow between them
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = body(P); d = blend(.014, d, cap(X, (.016, 1.513 + dy, .082), (.125, 1.540 + dy, .012), .0085, .0075)); d = smax(d, -ell(P, (0, 1.535 + dy, .088), (.014, .020, .020)), .014); return smax(smax(d, 1.36 + dy - P[:, 1], .005), P[:, 1] - 1.635 - dy, .005)
    add('bust', bust, (-.24, 1.34 + dy, -.16), (.24, 1.66 + dy, .18), 620, Wt(Chest=lambda P: 1 - neck_w(P), Neck=neck_w), skinp, h=.0045, res=1.3)
    # ------------------------------------------------------------ a linen shirt, drawn in with a cord at a wide neck
    def nl(th): return 1.492 + dy - .050 * np.cos(th) - .012 * np.cos(2 * th)
    def shirt(P):
        th, r = sec(P); y = P[:, 1]; e = nl(th) - y; ga = np.sin(th * 23 + .6 * np.sin(th * 5)) * (.25 + .75 * np.cos(th) ** 2); d = np.abs(body(P) - .011 - .0045 * ga * np.exp(-np.maximum(e, 0) / .05) - .006 * np.exp(-((e - .005) / .012) ** 2)) - .0065; return smax(smax(d * .85, np.maximum(-e - .004 * ga, 1.20 + dy - y), .006), np.abs(P[:, 0]) - .162, .01)
    def shirtp(t):
        th, r = sec(t['P']); e = nl(th) - t['P'][:, 1]; k = value(t) - .03; c = tone(k, 'white'); cord = sst(.0042, .0028, np.abs(e - .019)); return mix(c, tone(k - .30, 'sack'), .9 * cord)
    add('shirt', shirt, (-.25, 1.18 + dy, -.19), (.25, 1.56 + dy, .20), 820, wT, shirtp, h=.005, res=1.15)
    # ------------------------------------------------------------ the bodice: laced in front over the shirt, straps, and tabs at the waist
    def gap(y): return prof(y, [(1.02 + dy, .016), (1.14 + dy, .018), (1.30 + dy, .036), (1.42 + dy, .052)])
    def top(th): return 1.418 + dy + .034 * sst(1.0, 2.6, np.abs(th)) - .014 * np.exp(-((np.abs(th) - .55) / .35) ** 2)
    def bo(P): th, r = sec(P); return th, r, P[:, 1], np.abs(P[:, 0]) - gap(P[:, 1]) + 9. * (P[:, 2] < 0)
    def flare(y): return .030 * sst(1.115 + dy, 1.00 + dy, y)
    def bodice(P):
        th, r, y, g = bo(P); u = (th / .42 + .5) % 1 - .5; tab = (.030 - np.abs(u) * .42 * r) * sst(1.10 + dy, 1.07 + dy, y) - 9. * (y > 1.10 + dy); bot = 1.005 + dy + .018 * (np.abs(u) * 2) ** 3; seam = .0030 * sum(np.exp(-((np.abs(th) - a - .10 * (y - 1.13 - dy)) / .020) ** 2) for a in (.62, 1.25, 2.2))
        d = np.abs(body(P) - .019 - flare(y) + seam - .0035 * np.exp(-((g - .008) / .006) ** 2)) - .0075; d = smax(d * .85, -g, .004); d = smax(d, np.maximum(y - top(th), bot - y), .005); return smax(d, np.where(y < 1.085 + dy, .0035 - np.abs(np.abs(u) - .5) * .42 * r, -1.), .003)
    def bodp(t):
        th, r, y, g = bo(t['P']); inn = (t['N'][:, 0] * t['P'][:, 0] + t['N'][:, 2] * t['P'][:, 2]) < -.02 * r; k = value(t) - .15; c = tone(k, 'black') * [1.06, .90, .90]; c = np.where(inn[:, None], tone(k - .12, 'sack'), c); u = (th / .42 + .5) % 1 - .5; bot = 1.005 + dy + .018 * (np.abs(u) * 2) ** 3
        b = np.maximum(sst(.014, .0115, top(th) - y), np.maximum(sst(.013, .0105, g), sst(.011, .009, y - bot))) * ~inn; c = dark(mix(c, tone(k + .16, 'wine'), b), b, .42)
        st = np.maximum.reduce([np.exp(-((np.abs(np.abs(th) - a - .10 * (y - 1.13 - dy)) - .030) / .006) ** 2) for a in (.62, 1.25, 2.2)]) * (np.sin(y * 760) > -.1) * (y > 1.06 + dy); c = mix(c, tone(k + .30, 'black'), .65 * st * ~inn)
        for yy in LY: h = np.hypot(g - .019, y - yy); c = mix(c, tone(k + .30, 'rust'), sst(.0088, .0076, h) * ~inn); c = mix(c, A([.05, .02, .05]), sst(.0050, .0040, h) * ~inn)
        return c
    LY = 1.052 + dy + np.arange(8) * .0495
    add('bodice', bodice, (-.24, .99 + dy, -.21), (.24, 1.47 + dy, .22), 1500, wT, bodp, h=.0046, res=1.2)
    def strap(x):
        pts = [onto(x * .112, 1.385 + dy, .012), onto(x * .118, 1.455 + dy, .019), (x * .118, 1.540 + dy, .040), (x * .114, 1.556 + dy, -.020), onto(x * .106, 1.49 + dy, .018, True), onto(x * .096, 1.42 + dy, .012, True)]; return curve(pts, 26)
    SC = [strap(1), strap(-1)]
    def straps(P):
        d = np.full(len(P), 9.)
        for c in SC: T, O, D = along(P, c); n = nrm(P - A([0, 1.36 + dy, -.02])); n = nrm(n - D * (n * D).sum(1)[:, None]); s = (O * np.cross(D, n)).sum(1); q = (O * n).sum(1); d = np.minimum(d, smax(np.abs(s) - .021, np.abs(q) - .0075, .005))
        return d
    def strapp(t):
        k = value(t) - .14; c = tone(k, 'black') * [1.06, .90, .90]; b = np.full(len(k), 9.)
        for co in SC: T, O, D = along(t['P'], co); n = nrm(t['P'] - A([0, 1.36 + dy, -.02])); n = nrm(n - D * (n * D).sum(1)[:, None]); s = np.abs((O * np.cross(D, n)).sum(1)); d = np.linalg.norm(O, axis=1); b = np.where(d < .035, s, b)
        e = sst(.012, .0145, b) * (b < 1); return dark(mix(c, tone(k + .16, 'wine'), e), e, .42)
    add('straps', straps, (-.16, 1.37 + dy, -.18), (.16, 1.60 + dy, .17), 420, Wt(Chest=1), strapp, h=.0045, res=1.1)
    def lacing():
        C = []
        for i in range(len(LY) - 1):
            for x in (1, -1):
                a, b = LY[i], LY[i + 1]; pa, pb = onto(x * (gap(a) + .017), a, .029), onto(-x * (gap(b) + .017), b, .029); m = (pa + pb) / 2; m[2] = onto(0, (a + b) / 2, .024)[2] + (.006 if x > 0 else 0); C.append(A([pa, m, pb]))
        y = LY[-1]; bow = onto(0, y + .004, .030); C += [curve([bow, bow + A([x * .030, .018, .012]), bow + A([x * .046, -.004, .012]), bow + A([x * .018, -.006, .008]), bow], 10) for x in (1, -1)] + [curve([bow, bow + A([x * .016, -.040, .012]), bow + A([x * .026, -.088, .006])], 8) for x in (1, -1)]; return C
    LC = lacing(); add('lace', lambda P: np.min([np.sqrt((along(P, c)[1] ** 2).sum(1)) for c in LC], 0) - .0040, (-.09, 1.03 + dy, .05), (.09, 1.46 + dy, .24), 760, wT, lambda t: tone(value(t) + .18, 'sack'), h=.0032, res=1.2)
    # ------------------------------------------------------------ the skirt, hitched up on her left over a shorter striped petticoat
    wy = 1.092 + dy; hb = J['knee'][1] - .245; KA = .74
    rs = [(hb - .03, .352), (hb + .12, .325), (J['knee'][1] + .04, .290), (.80 + dy, .252), (.92 + dy, .222), (1.02 + dy, .192), (1.065 + dy, .160), (wy, .138)]
    kp = A([np.sin(KA) * .195, 1.005 + dy, np.cos(KA) * .195 * .86])
    def sk(P):
        th = np.arctan2(P[:, 0], P[:, 2] / .86); r = np.hypot(P[:, 0], P[:, 2] / .86); y = P[:, 1]; v = np.clip((wy - y) / (wy - hb), 0, 1.1); b = np.exp(-(wrap(th - KA) / .82) ** 2); hem = hb + .56 * b ** .9 + .020 * np.sin(th * 3 + .5) - .045 * np.exp(-(wrap(th - 3.0) / .9) ** 2); q = P - kp; a = np.arctan2(wrap(th - KA) * r, -q[:, 1] + .02); return th, r, y, v, b, hem, a
    def fold(th, v, b, a):   # box pleats at the waist opening to deep folds; on the hitched side they all run to the knot
        return (1 - b) * ((.006 + .034 * v) * np.sin(th * 9 + 1.3 * np.sin(th * 2 + 1)) + .010 * v * np.sin(th * 21 + 1)) + b * (.019 * np.cos(a * 11) * sst(0, .10, v) + .034 * sst(.05, .45, v))
    def skirt(P):
        th, r, y, v, b, hem, a = sk(P); R = prof(y, rs) + .020 * v + fold(th, v, b, a); d = np.abs((r - R) * .50) - .0100 - .004 * np.exp(-((y - hem - .016) / .010) ** 2); return smax(d, np.maximum(y - wy, (hem - y) * .8), .008)
    def part(n):   # turns with the hips at the top, lower down with the cloth's own bones
        def f(P):
            th = np.arctan2(P[:, 0], P[:, 2] / .86); v = sst(1.06 + dy, .80 + dy, P[:, 1]); c, s = np.cos(th), np.sin(th); w = dict(SkirtF=np.maximum(c, 0) ** 2, SkirtB=np.maximum(-c, 0) ** 2, SkirtL=np.maximum(s, 0) ** 2, SkirtR=np.maximum(-s, 0) ** 2); k = sst(J['knee'][1] + .25, hb + .05, P[:, 1])
            if n == 'Hips': return 1 - v
            if n == 'SkirtB': return v * w['SkirtB'] * (1 - .8 * k)
            if n == 'SkirtBT': return v * w['SkirtB'] * .8 * k
            return v * w[n]
        return f
    wS = Wt(**{n: part(n) for n in ('Hips', 'SkirtF', 'SkirtB', 'SkirtL', 'SkirtR', 'SkirtBT')})
    def skirtp(t):
        th, r, y, v, b, hem, a = sk(t['P']); e = y - hem; k = value(t) - .02 + .05 * v; out = (r - prof(y, rs) - .020 * v - fold(th, v, b, a)) > 0; c = np.where(out[:, None], tone(k, 'wine'), tone(k - .14, 'rust')); g = np.maximum(sst(.052, .049, e) * sst(.026, .029, e), sst(.072, .0705, e) * sst(.061, .0625, e)) * out; c = dark(mix(c, tone(k - .14, 'black') * [1.1, .84, .84], g), g, .25)
        dirt = sst(.16, 0, e + .05 * noise(t['P'], 30)) * (1 - b) * .55; c = mix(c, c * [.66, .60, .58], dirt); px, py = wrap(th + .62) * r, y - hb - .30; m = np.maximum(np.abs(px + .1 * py), np.abs(py - .12 * px)); pa = sst(.056, .053, m) * out   # a patch, sewn on with big stitches
        c = dark(mix(c, tone(k + .10, 'rust') * [.92, .74, .78], pa), pa, .3); s = sst(.0030, .0018, np.abs(m - .047)) * (np.sin((px + py) * 420) > -.1) * out; return mix(c, tone(k + .40, 'sack'), .85 * s)
    add('skirt', skirt, (-.44, hb - .06, -.39), (.44, wy + .02, .39), 3300, wS, skirtp, h=.0066, res=.95)
    kn = [curve([kp + A(p) * [1, 1, 1] for p in q], 8) for q in ([(0, 0, 0), (.040, .030, .020), (.052, .062, .010)], [(0, 0, 0), (.046, -.006, .030), (.074, -.028, .030)], [(0, 0, 0), (.008, -.036, .046), (.024, -.082, .050)])]   # the end of the skirt pulled through and left hanging
    def knot(P): return blend(.012, ell(P, kp + A([.018, 0, .016]), (.036, .030, .034)), *[tube(P, c, [(0, .020), (.6, .021), (1, .010)]) for c in kn]) + .0035 * np.sin((P[:, 0] + P[:, 1] * 1.4 + P[:, 2]) * 160)
    add('knot', knot, kp - .09, kp + .13, 420, Wt(Hips=.8, SkirtL=.1, SkirtF=.1), lambda t: tone(value(t) + .05, 'wine'), h=.005)
    rp = [(hb - .02, .296), (hb + .14, .280), (J['knee'][1] + .04, .250), (.80 + dy, .214), (.95 + dy, .190)]; ph = J['knee'][1] - .155
    def pe(P): th = np.arctan2(P[:, 0], P[:, 2] / .88); r = np.hypot(P[:, 0], P[:, 2] / .88); y = P[:, 1]; return th, r, y, np.clip((1.0 + dy - y) / (1.0 + dy - ph), 0, 1.1), ph + .010 * np.sin(th * 5) + .004 * np.sin(th * 31)
    def petti(P): th, r, y, v, hem = pe(P); return smax(np.abs((r - prof(y, rp) - .024 * v * np.sin(th * 11 + .7) - .006 * np.sin(th * 24)) * .68) - .008, np.maximum(y - .90 - dy, (hem - y) * .8), .007)
    def pettip(t):
        th, r, y, v, hem = pe(t['P']); k = value(t) - .03; c = tone(k - .03, 'straw') * [.90, .80, .78]; u = (th * 15 / pi) % 1; s = sst(.30, .26, np.abs(u - .5)); c = dark(mix(c, tone(k - .06, 'rust') * [.80, .70, .80], s), s, .2); s2 = sst(.07, .04, np.abs(u - .5)); c = mix(c, tone(k + .10, 'white'), s2); return mix(c, c * [.62, .56, .56], .6 * sst(.12, 0, y - hem + .05 * noise(t['P'], 30)))
    add('petticoat', petti, (-.36, ph - .03, -.33), (.36, .92 + dy, .33), 1500, wS, pettip, h=.0066, res=.9, stuff=dict(straw='wool'))
    # what she keeps at her belt: a cord, a tinder pouch and a fire steel
    def belt(P): th, r = sec(P); y = P[:, 1] - 1.062 - dy + .018 * np.cos(th - .9); a = y / .0165; i = np.clip(np.round(a), -1, 1) * .0165; return np.hypot(y - i, (r - prof(P[:, 1], tp) - .060) * .8) - .0088 * (.9 + .14 * np.abs(np.cos(th * 46 + y * 180)))
    add('belt', belt, (-.27, 1.0 + dy, -.24), (.27, 1.13 + dy, .24), 760, Wt(Hips=.75, Spine=.25), ropep(K, -.10), h=.0042)
    pc = A([-.205, .955 + dy, .095])
    def pouch(P): q = P - pc; d = ell(P, pc, (.046, .054, .036)); n = smax(np.hypot(q[:, 0], q[:, 2] * 1.1) - .018 - .010 * np.abs(q[:, 1] - .056) / .016 + .003 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 9), np.abs(q[:, 1] - .060) - .020, .004); return blend(.012, d + .0025 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 9) * sst(0, .05, q[:, 1]), n)
    add('pouch', pouch, pc - .07, pc + [.07, .10, .07], 300, Wt(Hips=.7, SkirtR=.3), lambda t: mix(cloth('leather', k0=.0)(t), tone(value(t) + .2, 'sack'), sst(.006, .004, np.abs(t['P'][:, 1] - pc[1] - .050))), h=.0042)
    st = A([-.100, .900 + dy, .222])   # the steel: a bar with its ends curled back
    steel_ = [st + A(p) for p in ((-.006, .012, 0), (-.022, .014, 0), (-.030, 0, .002), (-.022, -.018, .004), (0, -.022, .005), (.022, -.018, .004), (.030, 0, .002), (.022, .014, 0), (.006, .012, 0))]; sc_ = curve(steel_, 26)
    add('firesteel', lambda P: np.minimum(tube(P, sc_, [(0, .004), (.5, .0078), (1, .004)]), cap(P, st + [0, .012, 0], A([-.112, 1.045 + dy, .176]), .0040)), st - .05, [-.04, 1.08 + dy, .27], 320, Wt(Hips=.6, SkirtF=.4), lambda t: mix(metal('steel')(t), tone(value(t) + .1, 'sack'), t['P'][:, 1] > st[1] + .020), h=.0036)
    # ------------------------------------------------------------ the noose, with its end snapped off
    loop = curve([(0, 1.588 + dy, -.082), (.070, 1.580 + dy, -.050), (.098, 1.548 + dy, .020), onto(.078, 1.498 + dy, .020), onto(.046, 1.455 + dy, .030), onto(.0, 1.440 + dy, .032), onto(-.046, 1.462 + dy, .030), onto(-.078, 1.502 + dy, .020), (-.098, 1.552 + dy, .016), (-.070, 1.580 + dy, -.050), (0, 1.588 + dy, -.082)], 54)
    wN = Wt(Chest=lambda P: sst(1.60 + dy, 1.52 + dy, P[:, 1]) + .35, Neck=lambda P: .6 * sst(1.52 + dy, 1.60 + dy, P[:, 1]))
    add('noose', lambda P: lay(P, loop, [(0, .0135), (1, .0135)]), (-.13, 1.40 + dy, -.12), (.13, 1.62 + dy, .20), 1150, wN, ropep(K), h=.0038, res=1.3)
    k0 = onto(.046, 1.452 + dy, .040); k1 = k0 + A([.022, -.118, .012]); Kn_ = Limb(k0, k1)
    def coils(P):   # seven turns round the rope
        u, r, th = Kn_(P); n = 7; y = u * Kn_.L + th / (2 * pi) * .0165; i = np.clip(np.round(y / .0165), 0, n - 1) * .0165; return np.minimum(np.hypot(y - i, r - .0165) - .0092 * (.92 + .13 * np.abs(np.cos(th * 5 + y * 260))), cap(P, k0 - (k1 - k0) * .08, k1, .0135))
    add('coils', coils, k0 - [.05, .16, .05], k0 + [.08, .05, .06], 620, Wt(Chest=.45, Rope=.55), ropep(K, .03), h=.0036, res=1.3)
    tail = curve([k1 - (k1 - k0) * .1, k1 + A([.006, -.060, .006]), k1 + A([.020, -.115, .014]), k1 + A([.014, -.172, .020])], 20); rg_ = np.random.default_rng(4)
    fray = [curve([tail[-2], tail[-1] + A([x * .3, -.016, z * .3]), tail[-1] + A([x, -l, z]), tail[-1] + A([x * 1.5, -l * 1.4, z * 1.25])], 7) for x, z, l in zip(.034 * np.cos(np.arange(8) * .785 + .3), .026 * np.sin(np.arange(8) * .785 + .3), rg_.uniform(.030, .062, 8))]
    add('ropeend', lambda P: np.minimum(lay(P, tail, [(0, .0125), (.9, .0130), (1, .0150)]), np.min([tube(P, c, [(0, .0060), (.6, .0042), (1, .0016)]) for c in fray], 0)), tail.min(0) - [.07, .11, .06], tail.max(0) + [.07, .02, .06], 760, Wt(Rope=lambda P: sst(tail[-1][1] - .03, tail[0][1], P[:, 1]) + .02, RopeTip=lambda P: sst(tail[0][1], tail[-1][1] - .03, P[:, 1])), lambda t: ropep(K, .05)(t), h=.0036, res=1.2)
    # ------------------------------------------------------------ head: her own face
    SHORT = .93
    def skull(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); h = H; y = X[:, 1] - HC[1]; X[:, 1] = HC[1] + np.where(y < 0, y / SHORT, y)   # a short lower face
        d = blend(.05, ell(X, h(0, .016, -.002), A([.103, .124, .120]) * hk), rbox(X, h(0, -.066, .044), A([.046, .052, .056]) * hk, .036)); d = blend(.030, d, ell(X, h(.052, -.030, .080), A([.034, .030, .031]) * hk)); d = blend(.030, d, ell(X, h(.030, -.078, .066), A([.036, .038, .046]) * hk)); d = blend(.022, d, ell(X, h(0, -.113, .094), A([.019, .016, .018]) * hk))
        d = blend(.020, d, cap(X, h(.016, .042, .1115), h(.070, .047, .086), .012 * hk, .010 * hk)); d = smax(d, -ell(X, h(.0415, .007, .137), A([.029, .0185, .0225]) * hk), .016)
        d = blend(.020, d, cap(X, h(0, .020, .119), h(0, -.029, .1430), .0080 * hk, .0112 * hk)); d = blend(.006, d, ell(X, h(.0115, -.033, .132), A([.0100, .0088, .012]) * hk)); d = smax(d, -ell(X, h(.0075, -.0425, .141), A([.0042, .0040, .007]) * hk), .003)
        d = blend(.007, d, ell(X, h(.0415, .006, .1065), A([.0245, .0190, .0158]) * hk)); d = blend(.004, d, cap(X, h(.019, .0185, .1205), h(.0675, .0205, .1020), .0050 * hk, .0044 * hk)); d = blend(.004, d, cap(X, h(.023, -.0100, .1175), h(.060, -.0080, .1040), .0028 * hk, .0024 * hk))   # lids
        ear = smax(ell(X, h(.108, -.004, -.006), A([.012, .032, .021]) * hk), -ell(X, h(.120, -.002, .002), A([.007, .019, .011]) * hk), .005); d = blend(.008, d, ear)
        d = blend(.0055, d, cap(X, h(.006, -.0665, .1275), h(.0250, -.0725, .1145), .0080 * hk, .0034 * hk)); d = blend(.0055, d, cap(X, h(0, -.0815, .1240), h(.0185, -.0785, .1155), .0092 * hk, .0046 * hk))
        X[:, 1] = P[:, 1]; return blend(.026, d, cap(X, J['neck'] + [0, -.03, 0], h(0, -.05, -.012), .0530, .0500))
    def facep(t):
        q = (t['P'] - HC) / hk; sx, x, y, z = q[:, 0], np.abs(q[:, 0]), np.where(q[:, 1] < 0, q[:, 1] / SHORT, q[:, 1]), q[:, 2]; fr = z > .055; c = skinp(t, .05 * np.exp(-((y + .01) / .07) ** 2)); k = value(t)
        ch = np.exp(-(((x - .060) / .024) ** 2 + ((y + .030) / .016) ** 2)) + .55 * np.exp(-((x / .016) ** 2 + ((y + .032) / .014) ** 2)); c = mix(c, c * [1.02, .74, .68], np.clip(.42 * ch, 0, 1) * fr); fk = sst(.66, .74, noise(t['P'], 210)) * np.exp(-((y + .020) / .020) ** 2) * sst(.085, .05, x); c = mix(c, c * [.84, .62, .52], .55 * fk * fr)   # freckles
        c = mix(c, c * [.66, .44, .50], .58 * fr * np.exp(-(((x - .044) / .031) ** 2 + ((y - .012) / .018) ** 2))); c = mix(c, c * [.66, .46, .56], .50 * fr * np.exp(-(((x - .043) / .021) ** 2 + ((y + .0165) / .0055) ** 2)))   # tired round the eyes
        c = mix(c, c * [.82, .76, .84], .30 * fr * sst(-.060, -.10, y)); y = y - .16 * np.maximum(sx - .008, 0) * (y < -.05); up = np.exp(-(((x - .008) / .014) ** 2 + ((y + .0685 + .20 * np.maximum(x - .008, 0)) / .0048) ** 2)) + np.exp(-(((x) / .0255) ** 4 + ((y + .0725) / .0036) ** 2)); lo = np.exp(-((x / .0205) ** 4 + ((y + .0825) / .0064) ** 2)); lip = np.clip(np.maximum(up, lo), 0, 1); c = mix(c, tone(k + .06, 'skin') * [.86, .36, .36], .80 * fr * lip); c = mix(c, c * [1.18, 1.3, 1.3], .5 * fr * np.exp(-((x / .007) ** 2 + ((y + .0815) / .0022) ** 2)))
        c = mix(c, c * [.34, .16, .22], .85 * fr * np.exp(-((y + .0760 + .0020 * np.cos(x * 260) + .2 * np.maximum(x - .016, 0)) / .0016) ** 2) * sst(.0310, .026, x)); y = np.where(q[:, 1] < 0, q[:, 1] / SHORT, q[:, 1])
        ex, ey = x - .0420, y - .0060 - .16 * (x - .0420); e = (ex / .0242) ** 2 + (ey / np.where(ey > 0, .0124, .0112)) ** 2; inn = sst(1.0, .92, e); c = mix(c, A([.97, .93, .90]) * (1 - .36 * sst(.004, .018, y))[:, None], fr * sst(1.08, .92, e)); ir = np.hypot(x - .0412, y - .0070)
        c = mix(c, hexc(EYE) * [.42, .30, .40], fr * inn * sst(.0136, .0124, ir)); c = mix(c, hexc(EYE) * (1.02 - 48 * np.clip(y - .0070, -.009, .009))[:, None], fr * inn * sst(.0120, .0100, ir)); c = glow(c, .9 * fr * inn * sst(.0120, .0100, ir) * sst(.0046, .0060, ir)); c = mix(c, A([.06, .02, .05]), fr * inn * sst(.0058, .0048, ir)); c = mix(c, A([1, 1, 1.]), fr * inn * sst(.0038, .0028, np.hypot(sx - .0412 * np.sign(sx) - .0042, y - .0125)))
        wing = np.exp(-(((x - .0685) / .0060) ** 2 + ((y - .0135 - .40 * (x - .0685)) / .0024) ** 2)); c = mix(c, A([.10, .03, .06]), fr * np.clip(np.exp(-((e - 1.12) / .24) ** 2) * sst(.000, .006, ey) + wing, 0, 1)); c = mix(c, c * [.60, .34, .38], .6 * fr * np.exp(-((e - 1.12) / .18) ** 2) * (ey < .002))
        ya = .0375 + .25 * (x - .016) - 4.6 * np.maximum(x - .050, 0) ** 1.35 + .0035 * (sx > 0); b = np.abs(y - ya) / np.maximum(.0054 - .070 * np.maximum(x - .040, 0), .0016); c = mix(c, tone(k - .34 + .10 * np.sin((x * 1.6 + y) * 620), 'hair'), .92 * fr * sst(1.15, .7, b) * sst(.011, .018, x) * sst(.084, .076, x))
        return c
    wH = Wt(Head=lambda P: sst(HC[1] - .165, HC[1] - .09, P[:, 1]) + .02, Neck=lambda P: sst(HC[1] - .09, HC[1] - .165, P[:, 1]))
    add('head', skull, H(-.14, -.32, -.15), H(.14, .16, .18), 2200, wH, facep, h=.0030, res=2.5)
    # ------------------------------------------------------------ hair: dark, long, uncombed; one lock went white that morning
    part_ = .030
    LOCK = [([(-.040, .118, .050), (-.105, .085, .070), (-.128, .000, .060), (-.118, -.110, .050), (-.140, -.215, .070), (-.120, -.330, .085)], .040, .030, .006), ([(-.060, .125, -.010), (-.128, .050, -.010), (-.140, -.080, -.010), (-.128, -.220, .005), (-.160, -.350, .020)], .050, .040, .008),
            ([(-.050, .110, -.070), (-.110, .010, -.085), (-.112, -.140, -.110), (-.100, -.310, -.130), (-.130, -.470, -.150)], .060, .048, .008), ([(.0, .110, -.090), (-.030, .0, -.130), (-.030, -.170, -.145), (-.045, -.350, -.160), (-.020, -.540, -.185)], .066, .054, .008),
            ([(.050, .110, -.070), (.060, .0, -.115), (.050, -.160, -.140), (.065, -.330, -.155), (.045, -.500, -.190)], .062, .050, .008), ([(.070, .110, -.040), (.118, .010, -.060), (.114, -.130, -.090), (.128, -.290, -.110), (.105, -.430, -.150)], .054, .042, .007), ([(.070, .122, .010), (.122, .050, .010), (.130, -.060, -.005), (.118, -.170, -.030), (.140, -.285, -.040)], .044, .034, .006)]
    WHITE = ([(.034, .128, .066), (.078, .104, .086), (.112, .040, .076), (.121, -.040, .060), (.112, -.130, .052), (.134, -.222, .070)], .015, .021, .003)
    LC_ = [(curve([H(*p) for p in pts], 16), r0, r1, r2) for pts, r0, r1, r2 in LOCK + [WHITE]]
    def ropy(P, C, r0, r1, r2, n=5, seed=0., thin=.80):
        "a lock: flat strands side by side, pinched at the tip"
        T, O, D = along(P, C); e = (O * D).sum(1); o = nrm(P - (HC + A([0, -.02, -.02]))); o = nrm(o - D * (o * D).sum(1)[:, None]); s = (O * np.cross(D, o)).sum(1); q = (O * o).sum(1); R = prof(T, [(0, r0), (.45, r1), (.8, r1 * .72), (1, r2)]) * hk; a = s / R
        g = .22 * np.abs(np.sin(a * n + seed + 2.2 * np.sin(T * 7 + seed))) ; return (np.sqrt((s / 1.12) ** 2 + (q / thin) ** 2 + e ** 2) - R * (.86 + g)) * .72, T, a
    def cap_(P):
        q = (P - HC) / hk; d = ell(P, H(0, .004, -.020), A([.121, .144, .128]) * hk); lineup = .050 + .062 * np.clip((q[:, 1] - .03) / .09, 0, 1.3) - .5 * np.maximum(.02 - q[:, 1], 0) + 1.1 * np.maximum(np.abs(q[:, 0]) - .07, 0) * 0; d = smax(d, (q[:, 2] - lineup) * hk * .8, .010); d = smax(d, -(q[:, 1] + .13) * hk, .02)
        return d + .0055 * np.exp(-((q[:, 0] - part_) / .007) ** 2) * (q[:, 1] > .05) * (q[:, 2] > -.06) - .0035 * np.abs(np.sin(np.arctan2(q[:, 0] - part_, q[:, 2] + .02) * 13 + q[:, 1] * 20))
    def hair(P):
        d = cap_(P)
        for i, (C, r0, r1, r2) in enumerate(LC_): d = blend(.010, d, ropy(P, C, r0, r1, r2, *((4, i * 1.7, .55) if i == len(LC_) - 1 else (5, i * 1.7)))[0])
        return d
    def hairp(t):
        P = t['P']; best = np.full(len(P), 9.); u = np.zeros(len(P)); w = np.zeros(len(P)); side = np.zeros(len(P))
        for i, (C, r0, r1, r2) in enumerate(LC_): d, T, a = ropy(P, C, r0, r1, r2, *((4, i * 1.7, .55) if i == len(LC_) - 1 else (5, i * 1.7))); b = d < best; side[b] = a[b]; best[b] = d[b]; u[b] = T[b]; w[b] = float(i == len(LC_) - 1)
        q = (P - HC) / hk; k = value(t) + .07 * np.sin(np.arctan2(q[:, 0] - part_, q[:, 2] + .05) * 44 + q[:, 1] * 26 + 2 * np.sin(q[:, 1] * 24)) + .17 * np.exp(-((q[:, 1] - .070 + .02 * np.sin(q[:, 0] * 90)) / .020) ** 2) + .10 * np.exp(-((q[:, 1] + .20 + .03 * np.sin(q[:, 0] * 50)) / .035) ** 2)
        c = tone(k - .24, 'hair') * [.92, .84, .98]; st_ = np.sin(side * 15 + 3 * np.sin(u * 8)); w = w * sst(.006, .002, best) * np.clip(.62 + .75 * st_ + .9 * sst(.0, .25, u), 0, 1) * sst(0, .06, u); return mix(c, tone(k - .02 + .13 * st_, 'white') * [1., .95, .90], w)
    low = lambda P: HC[1] - P[:, 1]; hb_ = lambda P: sst(.02, -.10, P[:, 2] - HC[2])
    add('hair', hair, H(-.24, -.60, -.28), H(.24, .17, .16), 3900, Wt(Head=lambda P: sst(.27, .10, low(P)) + .03, Plume=lambda P: sst(.10, .27, low(P)) * sst(.50, .30, low(P)) * (.25 + .75 * hb_(P)), PlumeTip=lambda P: sst(.30, .50, low(P)) * (.3 + .7 * hb_(P)), Chest=lambda P: .55 * sst(.10, .27, low(P)) * (1 - .8 * hb_(P))), hairp, h=.0050, res=1.1)
    # ------------------------------------------------------------ arms: full sleeves pushed up to the elbow, bare forearms, a cut cord on each wrist
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr)
        def slv(P, U=U, F=F):
            t, r, th = U(P); g = np.sin(th * 9 + 2 * np.sin(t * 5)); a = smax((r - prof(t, [(-.34, .050), (-.12, .072), (.15, .078), (.50, .092), (.85, .086), (1.05, .066), (1.2, .05)]) * (1 + .055 * g * sst(-.1, .5, t) + .045 * np.sin(t * 17 + 2 * np.sin(th + .5)) * sst(.3, .8, t))) * .75, np.maximum(-.30 - t, t - 1.10) * U.L, .02)
            t, r, th = F(P); b = smax((r - prof(t, [(-.25, .05), (-.05, .078), (.10, .074), (.20, .056), (.27, .060)]) * (1 + .06 * np.sin(th * 11 + t * 6))) * .75, np.maximum(-.20 - t, t - .255 - .012 * np.sin(th * 3)) * F.L, .010); return blend(.03, a, b)
        def slp(t, F=F): u, r, th = F(t['P']); k = value(t) - .03; c = tone(k, 'white'); return mix(c, tone(k - .26, 'sack'), .8 * sst(.016, .010, np.abs(u - .20)))
        lo, hi = around([U.at(-.35), El, F.at(.30)], .12); add('sleeve' + s, slv, lo, hi, 900, Wt(**{ua: lambda P, U=U, F=F: sst(.12, -.12, F(P)[0]) * sst(-.30, .12, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.12, .12, F(P)[0]), 'Chest': lambda P, U=U: .8 * sst(.12, -.30, U(P)[0])}), slp, h=.0052, res=1.05)
        def fore(P, F=F):   # a little muscle, flat toward the wrist
            t, r, th = F(P); return (r - prof(t, [(-.05, .040), (.15, .0430), (.40, .0395), (.75, .0285), (.95, .0250), (1.1, .0250)]) * (1 + .10 * np.cos(2 * th) * sst(.6, 1., t))) * .9 + .004 * (t > 9)
        def forep(t, F=F): u, r, th = F(t['P']); c = skinp(t, -.02); w = np.exp(-((u - .855) / .045) ** 2); return mix(c, c * [.84, .44, .44], .75 * w)
        lo, hi = around([F.at(.0), F.at(1.04)], .06); add('forearm' + s, lambda P, fore=fore, F=F: smax(fore(P), np.maximum(-.02 - F(P)[0], F(P)[0] - 1.06) * F.L, .01), lo, hi, 300, Wt(**{fa: lambda P, F=F: sst(1.06, .92, F(P)[0]) + 1e-3, 'Hand_' + s: lambda P, F=F: sst(.92, 1.06, F(P)[0])}), forep, h=.0045, res=1.2)
        e0 = F.at(.86, x=.030, z=.016); ends = [curve([e0, e0 + A([x * .014, -.020, .012]) * f, e0 + A([x * .010, -.064, .018]) * f], 8) for f in (1., .72)]
        def cord(P, F=F, ends=ends): return np.minimum(lash(P, F, .86, .0345, 3, .0074), np.min([tube(P, c, [(0, .0062), (.75, .0058), (1, .0082)]) for c in ends], 0))
        lo, hi = around([F.at(.78), F.at(.94), ends[0][-1]], .055); add('cord' + s, cord, lo, hi, 520, Wt(**{fa: 1}), ropep(K, .04), h=.0036, res=1.2)
        # ---- hands: the right closed round the staff, the left open
        a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; hs = S['hand']; K.grips[s] = (Wr + a * .088 * hs, a, g, p); R_ = np.stack([a, g, p], 1); fy = (-.0375, -.0125, .0125, .0370)
        shut = s == 'R'
        def fingers(q, shut=shut):
            d = np.full(len(q), 9.)
            for i, gy in enumerate(fy):
                l = (.88, .98, 1.02, .95)[i]; gy = gy if shut else gy
                if shut: pts = [(.088, gy, -.032), (.119 * l, gy, -.012), (.121 * l, gy, .020), (.096, gy, .038), (.070, gy, .034)]; rr = (.0136, .0132, .0126, .0118, .0106)
                else: z = (.004, -.002, 0., .008)[i]; pts = [(.084, gy, -.028), (.084 + .040 * l, gy * 1.30, -.026 + z), (.084 + .070 * l, gy * 1.52, -.012 + z), (.084 + .094 * l, gy * 1.64, .008 + z)]; rr = (.0134, .0124, .0112, .0078)
                f = np.full(len(q), 9.)
                for j, (u, v) in enumerate(zip(pts, pts[1:])): f = smin(f, cap(q, u, v, rr[j], rr[j + 1]), .004)
                d = np.minimum(d, f)
            return d
        def hand(P, Wr=Wr, R_=R_, hs=hs, shut=shut, fingers=fingers):
            q = (P - Wr) @ R_ / hs; d = blend(.018, rbox(q, (.052, 0, -.026), (.043, .043, .0165), .015), cap(q, (-.03, 0, -.004), (.03, 0, -.016), .0265, .029)); d = blend(.006, d, fingers(q))
            for gy in fy: d = blend(.007, d, ell(q, (.088, gy, -.040), (.012, .0098, .0075)))
            th_ = np.minimum(cap(q, (.016, .036, -.012), (.050, .054, .020), .0185, .0155), cap(q, (.050, .054, .020), (.096, .042, .050), .0150, .0110)) if shut else np.minimum(cap(q, (.016, .034, -.014), (.056, .070, .006), .0185, .0145), cap(q, (.056, .070, .006), (.098, .088, .026), .0140, .0085)); return smin(d, th_, .010) * hs
        def handp(t, Wr=Wr, R_=R_, hs=hs, shut=shut):
            q = (t['P'] - Wr) @ R_ / hs; c = skinp(t, .0); kn = np.exp(-((q[:, 0] - .088) / .012) ** 2) * (q[:, 2] < -.03); c = mix(c, c * [1.0, .76, .70], .5 * kn)
            if not shut:
                for i, gy in enumerate(fy): l = (.88, .98, 1.02, .95)[i]; e = A([.084 + .094 * l, gy * 1.64, .008 + (.004, -.002, 0., .008)[i]]); c = mix(c, c * [.50, .36, .38], .8 * sst(.026, .010, np.linalg.norm(q - e, axis=1)))   # soot on the fingertips
            return c
        lo, hi = around([Wr - a * .05, Wr + a * .19 * hs], .085 * hs); W_ = {'Hand_' + s: 1}
        if s == 'L': fw = lambda P, Wr=Wr, R_=R_, hs=hs: (lambda q: sst(.080, .098, q[:, 0]) * sst(.062, .054, q[:, 1] - .35 * np.maximum(q[:, 0] - .11, 0)))((P - Wr) @ R_ / hs); W_ = dict(Hand_L=lambda P, fw=fw: 1.001 - fw(P), FingL=fw)
        add('hand' + s, hand, lo, hi, 900, Wt(**W_), handp, h=.0036, res=1.35)
        # ------------------------------------------------------------ bare legs and feet
        T = Limb(Th, Kn); Q = Limb(Kn, An); fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.16 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def leg(P, T=T, Q=Q):
            t, r, th = T(P); a = smax((r - prof(t, [(.1, .086), (.5, .076), (.85, .060), (1., .055), (1.1, .05)])) * .9, np.maximum(.50 - t, t - 1.06) * T.L, .02); t, r, th = Q(P); cf = .012 * np.exp(-((t - .30) / .20) ** 2) * np.cos(th - pi) ; b = smax((r - prof(t, [(-.1, .050), (.05, .054), (.28, .0555), (.60, .041), (.88, .0300), (1.1, .0300)]) - cf) * .9, np.maximum(-.08 - t, t - 1.05) * Q.L, .01); return blend(.014, blend(.03, a, b), ell(P, Q.at(.0, z=.030), (.034, .040, .026)))
        lo, hi = around([T.at(.3), Kn, Q.at(1.05)], .09); add('leg' + s, leg, lo, hi, 560, Wt(**{'Thigh_' + s: lambda P, Q=Q: sst(.08, -.10, Q(P)[0]) + 1e-3, 'Shin_' + s: lambda P, Q=Q: sst(-.10, .08, Q(P)[0]) * sst(1.06, .90, Q(P)[0]), 'Foot_' + s: lambda P, Q=Q: sst(.90, 1.06, Q(P)[0])}), lambda t: skinp(t, .03), h=.0055, res=.9)
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return np.stack([q @ su, q[:, 1], q @ tu_], 1)   # across (outward), up, forward
        TO = [(-.027, .0165, .176, .0165), (-.006, .0130, .181, .0120), (.011, .0120, .175, .0110), (.026, .0115, .165, .0105), (.040, .0110, .151, .0100)]
        def foot(P, fl=fl):
            q = fl(P); d = blend(.030, ell(q, (.002, .036, -.032), (.0325, .038, .038)), ell(q, (-.004, .034, .104), (.0450, .0285, .052)), cap(q, (-.004, .072, .020), (-.008, .038, .100), .034, .024), cap(q, (.008, .024, -.02), (.016, .020, .100), .024, .022)); d = blend(.026, d, cap(q, (0, .135, -.002), (0, .070, .002), .0290, .034))
            d = blend(.010, d, ell(q, (-.031, .104, 0), (.012, .014, .013)), ell(q, (.029, .092, -.006), (.011, .014, .012)))   # ankle bones
            for u, v, w, r in TO: d = smin(d, smin(cap(q, (u * .9, v + .008, w - .050), (u, v, w - .006), r * .92, r * .95), ell(q, (u, v - .001, w), (r, r * .88, r * 1.15)), .004), .0065)
            return smax(d, -q[:, 1], .004)
        def footp(t, fl=fl):
            q = fl(t['P']); c = skinp(t, .06); c = mix(c, c * [.56, .46, .46], .6 * sst(.030, .0, q[:, 1] + .03 * (noise(t['P'], 40) - .5)))
            for u, v, w, r in TO: c = mix(c, c * [1.16, 1.06, 1.06], .8 * sst(1., .8, np.hypot((q[:, 0] - u) / (r * .62), (q[:, 2] - w - .004) / (r * .66))) * (q[:, 1] > v))
            return c
        lo, hi = around([fo - tu_ * .07, fo + tu_ * .20, fo + [0, .15, 0]], .06); lo[1] = -.02; add('foot' + s, foot, lo, hi, 900, Wt(**{'Foot_' + s: 1}), footp, h=.0040, res=1.)
        if s == 'L': add('anklecord', lambda P, Q=Q: lash(P, Q, .86, .0385, 2, .0080), *around([Q.at(.78), Q.at(.94)], .06), 300, Wt(Shin_L=1), ropep(K), h=.004)
    # ------------------------------------------------------------ the staff: +Y toward the top, +X the way its arm points. The right hand holds it at 0
    wW = Wt(Weapon=1); adz = lambda P, f=34.: .0022 * np.abs(np.sin(P[:, 1] * f + 2.2 * np.sin(P[:, 1] * 9) + P[:, 2] * 30))
    top_, bot_ = 1.085, -1.12
    def hewn(y): return prof(y, [(bot_, .0200), (-.6, .0240), (0, .0235), (.55, .0270), (.85, .0320), (top_, .0330)])
    def bend(y): return .010 * np.sin(y * 2.3 + .4), .008 * np.sin(y * 1.7 + 2)
    def post(P):   # squared with an axe, worn round where she holds it, torn off at both ends
        bx, bz = bend(P[:, 1]); X, Y, Z = P[:, 0] - bx, P[:, 1], P[:, 2] - bz; w = hewn(Y); rd = np.exp(-((Y - .0) / .16) ** 2); d = smax(np.abs(X) - w, np.abs(Z) - w, .008 + .03 * rd) + adz(P) * (1 - rd); d = smax(d, np.hypot(X, Z) - w * 1.27, .006)
        j1 = top_ + .075 * (noise(P * [1, 0, 1], 105) - .62) + 1.0 * Z - .5 * X; j0 = bot_ - .09 * (noise(P * [1, 0, 1] + 3, 115) - .6) + .6 * X; return smax(d, np.maximum((Y - j1) * .7, (j0 - Y) * .7), .003)
    arm0, arm1 = A([-.085, .965, 0]), A([.415, .992, 0]); AL = Limb(arm0, arm1); br0, br1 = A([.020, .700, 0]), A([.235, .965, 0]); BL = Limb(br0, br1)
    def beam(L, w, e0, e1, sd):
        def f(P):
            t, r, th = L(P); q = P - L.a; x_, z_ = q @ L.x, q @ L.z; y = t * L.L; d = smax(np.abs(x_) - w, np.abs(z_) - w, .007) + .0018 * np.abs(np.sin(y * 40 + 2 * np.sin(y * 13 + sd))); n = noise(np.stack([x_, 0 * y, z_], 1) + sd, 105) - .6; return smax(d, np.maximum(y - L.L - e1 * n, -y + e0 * n), .003)
        return f
    be, bra = beam(AL, .0285, .010, .085, 1.), beam(BL, .0190, 0., 0., 5.)
    add('post', lambda P: post(P), (-.07, bot_ - .08, -.07), (.07, top_ + .08, .07), 950, wW, lambda t: woodp(t, 0), h=(.0042, .0068, .0042), group=1, res=1.2, stuff=dict(oldwood='wood'))
    def tally(P):
        "how many were hanged from it: cuts in fives, on the side that faces her"
        bx, bz = bend(P[:, 1]); y = P[:, 1] - .30; u = P[:, 0] - bx; i = np.floor(y / .105); q = y - i * .105; on = (i >= 0) * (i < 3) * (P[:, 2] > bz); c = np.min([np.abs(q - .016 - .013 * j) for j in range(4)], 0); c = np.where((i == 2) & (q > .046), 9, c); sl = np.abs((q - .035) - u * 1.35) * .6; return on * np.maximum(sst(.0032, .0014, c) * sst(.019, .016, np.abs(u)), sst(.0030, .0013, sl) * (np.abs(u) < .020) * (i < 2))
    def woodp(t, kind):
        k = value(t) + .05; c = tone(k, 'oldwood') * [1.02, .92, .86]; P = t['P']
        if kind == 0:
            hl_ = np.exp(-(P[:, 1] / .17) ** 2); c = mix(c, tone(k + .05, 'wood') * [.95, .88, .84], .7 * hl_); c = mix(c, c * [.34, .26, .30], tally(P)); br = np.maximum(sst(top_ - .035, top_ + .0, P[:, 1]), sst(bot_ + .03, bot_, P[:, 1])); c = mix(c, tone(k + .12, 'wood'), .85 * br * (t['cv'] > -.5))   # pale torn wood
            so = sst(.72, .92, P[:, 1]) * .35; return mix(c, c * [.40, .36, .42], so)
        e = sst(AL.L - .030, AL.L, ((P - AL.a) @ AL.y)) if kind == 1 else 0 * k; c = mix(c, tone(k + .12, 'wood'), .8 * e); return mix(c, c * [.36, .32, .38], .55 * sst(.10, .0, np.hypot(P[:, 0] - ARM[0], P[:, 1] - ARM[1])) + .15)
    grainA = lambda L: (lambda P: np.stack([(P - L.a) @ L.x, (P - L.a) @ L.y, (P - L.a) @ L.z], 1))
    lo, hi = around([arm0, arm1], .06); hi[0] += .05; add('beam', be, lo, hi, 420, wW, lambda t: woodp(t, 1), h=.0046, group=1, res=1.2, stuff=dict(oldwood='wood', grain=grainA(AL)))
    lo, hi = around([br0, br1], .05); add('brace', bra, lo, hi, 260, wW, lambda t: woodp(t, 2), h=.0046, group=1, res=1.1, stuff=dict(oldwood='wood', grain=grainA(BL)))
    pg = [A([0, .972, 0]), A([.045, .735, 0]), A([.205, .930, 0])]; add('pegs', lambda P: np.min([np.minimum(cap(P, c - [0, 0, .044], c + [0, 0, .046], .0085), 9) for c in pg], 0), (-.03, .70, -.07), (.24, 1.0, .07), 260, wW, lambda t: tone(value(t) + .14, 'wood'), h=.004, group=1)
    # the old rope, wound round the beam; the basket's chain goes through it
    def wound(P): return lash(P, AL, (ARM[0] - arm0[0]) / .5, .0385, 4, .0098)
    e1 = ARM + A([-.040, .030, .034]); dang = curve([e1, e1 + A([-.020, -.030, .016]), e1 + A([-.030, -.100, .010]), e1 + A([-.022, -.150, .012])], 10); df = [curve([dang[-2], dang[-1] + A([x, -.030, z])], 4) if False else A([dang[-2], dang[-1] + A([x, -.034, z])]) for x, z in ((.014, .004), (-.012, .008), (.002, -.013), (-.004, .015))]
    add('wound', lambda P: np.minimum(np.minimum(wound(P), lay(P, dang, [(0, .0088), (1, .0098)])), np.min([cap(P, c[0], c[1], .0050, .0016) for c in df], 0)), ARM - [.10, .18, .07], ARM + [.08, .07, .08], 760, wW, ropep(K, -.06), h=.004, group=1, res=1.1)
    # the fire basket, on its own bone so that it hangs and swings
    bt = ARM + A([0, -.185, 0]); bm = lambda d_: bt + A([0, -d_, 0]); RR = [(0, .112), (.06, .124), (.13, .112), (.19, .072), (.205, .045)]
    def basket(P):
        q = P - bt; d_ = -q[:, 1]; r = np.hypot(q[:, 0], q[:, 2]); th = np.arctan2(q[:, 0], q[:, 2]); n = 8; a = (wrap(th * n) / n); R = prof(d_, RR); stv = smax(smax(np.abs(r - R) * .8 - .0045, np.abs(a) * np.maximum(r, .02) - .0098, .003), np.maximum(-d_ - .030, d_ - .205), .003)   # upright straps, their ends standing up over the rim
        tip = .016 * sst(0, -.030, d_); stv = np.minimum(stv, smax(smax(np.abs(r - .112 - tip) * .8 - .0042, np.abs(a) * np.maximum(r, .02) - .0098 * sst(-.050, -.018, d_) - .001, .003), np.maximum(d_ - .01, -.048 - d_), .003))
        for h_, w in ((.006, .0105), (.082, .0085), (.155, .0080)): d_r = smax(np.abs(r - prof(A([h_]), RR)[0] - .0062) - .0048, np.abs(d_ - h_) - w, .003); stv = np.minimum(stv, d_r)
        cup = smax(np.abs(np.sqrt(r ** 2 + (d_ - .165) ** 2) - .062) - .005, .172 - d_, .004); stv = np.minimum(stv, np.minimum(cup, ell(P, bm(.246), (.015, .020, .015))))
        for i in range(3): an = i * 2 * pi / 3 + .4; e = bt + A([np.sin(an) * .118, -.002, np.cos(an) * .118]); stv = np.minimum(stv, np.minimum(chain(P, bt + A([0, .100, 0]), e, 5), ell(P, e, (.012, .012, .012))))
        return np.minimum(stv, np.minimum(ring(P, bt + A([0, .112, 0]), (0, 0, 1), .020, .0062), chain(P, ARM + A([0, -.030, 0]), bt + A([0, .128, 0]), 2, .0062)))
    def chain(P, a, b, n, r=.0046):
        v = A(b) - A(a); L = np.linalg.norm(v); y = v / L; x0 = nrm(np.cross(y, A([.3, .1, .9]))); z0 = np.cross(y, x0); q = P - a; t = q @ y; X, Z = q @ x0, q @ z0; l = L / n; d = np.full(len(P), 9.)
        for i in range(n): u, w = (X, Z) if i % 2 else (Z, X); c = (i + .5) * l; yy = np.maximum(np.abs(t - c) - l * .30, 0); d = np.minimum(d, np.hypot(np.hypot(yy, u) - r * 2.3, w) - r)
        return d
    def ironp(t):
        q = t['P'] - bt; d_ = -q[:, 1]; r = np.hypot(q[:, 0], q[:, 2]); k = value(t) + .04; c = metal('steel', k0=-.30)(t) * [1.04, .86, .80]; inn = (t['N'][:, 0] * q[:, 0] + t['N'][:, 2] * q[:, 2]) < 0; ht = sst(-.045, .0, d_) * sst(.22, .10, d_); c = mix(c, tone(.42 + .30 * ht, 'ember'), ht * np.where(inn, .88, .16) * (r < .14)); return c
    wB = Wt(Basket=1); add('basket', basket, bt - [.16, .28, .16], bt + [.16, .20, .16], 2600, wB, ironp, h=.0042, group=1, res=1.25)
    rc = np.random.default_rng(9); CO = [(bt + A([rr * np.cos(a), -.062 - .5 * rr + e, rr * np.sin(a)]), R0, Ro_) for rr, a, e, R0, Ro_ in [(.072 * np.sqrt((i + .4) / 15), i * 2.4, rc.uniform(-.012, .030), rc.uniform(.026, .036), turnm(*rc.uniform(-1, 1, 3))) for i in range(15)]]
    def coals(P):
        d = ell(P, bm(.105), (.096, .056, .096))
        for c, R0, M in CO: d = smin(d, rbox(P, c, (R0, R0 * .72, R0 * .85), .009, M), .006)
        return d
    def coalp(t):
        k = value(t); q = t['P'] - bt; crack = np.clip(.30 - 1.1 * t['cv'] + 1.5 * (noise(t['P'], 90) - .5) + .30 * (1 - t['ao']), 0, 1); c = mix(tone(k - .16, 'black'), tone(.02 + .62 * crack, 'ember'), sst(.28, .62, crack)); return glow(c, sst(.45, .75, crack))
    add('coals', coals, bt - [.13, .19, .13], bt + [.13, .02, .13], 620, wB, coalp, h=.0050, group=1, res=1.1)
    return K
if __name__ == '__main__': finish('Condamne', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
