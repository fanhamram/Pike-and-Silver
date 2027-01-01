"""Condamne, a French fire witch: they hanged her, and the rope broke. She still wears it, and carries a piece of the gallows with a fire basket where the rope was.
python condamne.py out.pkl [final]

From the references: French and Flemish countrywomen of the 1620s to 1660s (Le Nain, Siberechts) wore a loose linen shirt with the sleeves pushed up, a tight
bodice laced in front with straps over the shoulders, and a wool skirt hitched up over a shorter petticoat to work in; bodice and skirt seldom match.
The condemned went to the scaffold barefoot, in the shirt, wrists tied. A hangman's knot is six or seven turns round the loop, its eye at the side of the neck.
A gallows is a hewn post and a beam, pegged, with a brace between. A cresset is an iron basket of upright straps and two or three hoops, hung from a bracket."""
from common import *
from kratt import tube, lash, turnm
from face import Face, inside, ringed
from surface import cells
from rig import turn
S = dict(hand=.96, head=1.09, leg=1.13, wide=.73, arm=.96, sunk=-.035, tris=.80)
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
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = body(P); d = blend(.014, d, cap(X, (.016, 1.513 + dy, .082), (.125, 1.540 + dy, .012), .0085, .0075)); d = smax(d, -ell(P, (0, 1.535 + dy, .088), (.014, .020, .020)), .014); return blend(.034, d, cap(P, J['neck'] + [0, -.03, 0], NECK, .0560, .0500))
    NECK = H(0, .006, .048) + A([0, -7.2, -5.2]) * .0116 * hk   # where it meets her skull
    def chest(P): return smax(smax(bust(P) + .004 * sst(1.552 + dy, 1.578 + dy, P[:, 1]), 1.36 + dy - P[:, 1], .005), P[:, 1] - 1.588 - dy, .003)   # the two dip under each other where they meet
    add('bust', chest, (-.24, 1.34 + dy, -.16), (.24, 1.66 + dy, .18), 520, Wt(Chest=lambda P: 1 - neck_w(P), Neck=neck_w), lambda t: skinp(t, -.035 * sst(1.49 + dy, 1.57 + dy, t['P'][:, 1])), h=.0045, res=1.3)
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
    add('skirt', skirt, (-.44, hb - .06, -.39), (.44, wy + .02, .39), 2900, wS, skirtp, h=.0066, res=.95)
    kn = [curve([kp + A(p) * [1, 1, 1] for p in q], 8) for q in ([(0, 0, 0), (.040, .030, .020), (.052, .062, .010)], [(0, 0, 0), (.046, -.006, .030), (.074, -.028, .030)], [(0, 0, 0), (.008, -.036, .046), (.024, -.082, .050)])]   # the end of the skirt pulled through and left hanging
    def knot(P): return blend(.012, ell(P, kp + A([.018, 0, .016]), (.036, .030, .034)), *[tube(P, c, [(0, .020), (.6, .021), (1, .010)]) for c in kn]) + .0035 * np.sin((P[:, 0] + P[:, 1] * 1.4 + P[:, 2]) * 160)
    add('knot', knot, kp - .09, kp + .13, 420, Wt(Hips=.8, SkirtL=.1, SkirtF=.1), lambda t: tone(value(t) + .05, 'wine'), h=.005)
    rp = [(hb - .02, .296), (hb + .14, .280), (J['knee'][1] + .04, .250), (.80 + dy, .214), (.95 + dy, .190)]; ph = J['knee'][1] - .155
    def pe(P): th = np.arctan2(P[:, 0], P[:, 2] / .88); r = np.hypot(P[:, 0], P[:, 2] / .88); y = P[:, 1]; return th, r, y, np.clip((1.0 + dy - y) / (1.0 + dy - ph), 0, 1.1), ph + .010 * np.sin(th * 5) + .004 * np.sin(th * 31)
    def petti(P): th, r, y, v, hem = pe(P); return smax(np.abs((r - prof(y, rp) - .024 * v * np.sin(th * 11 + .7) - .006 * np.sin(th * 24)) * .68) - .008, np.maximum(y - .90 - dy, (hem - y) * .8), .007)
    def pettip(t):
        th, r, y, v, hem = pe(t['P']); k = value(t) - .03; c = tone(k - .03, 'straw') * [.90, .80, .78]; u = (th * 15 / pi) % 1; s = sst(.30, .26, np.abs(u - .5)); c = dark(mix(c, tone(k - .06, 'rust') * [.80, .70, .80], s), s, .2); s2 = sst(.07, .04, np.abs(u - .5)); c = mix(c, tone(k + .10, 'white'), s2); return mix(c, c * [.62, .56, .56], .6 * sst(.12, 0, y - hem + .05 * noise(t['P'], 30)))
    add('petticoat', petti, (-.36, ph - .03, -.33), (.36, .92 + dy, .33), 1150, wS, pettip, h=.0066, res=.9, stuff=dict(straw='wool'))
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
    add('noose', lambda P: lay(P, loop, [(0, .0135), (1, .0135)]), (-.13, 1.40 + dy, -.12), (.13, 1.62 + dy, .20), 950, wN, ropep(K), h=.0038, res=1.3)
    k0 = onto(.046, 1.452 + dy, .040); k1 = k0 + A([.022, -.118, .012]); Kn_ = Limb(k0, k1)
    def coils(P):   # seven turns round the rope
        u, r, th = Kn_(P); n = 7; y = u * Kn_.L + th / (2 * pi) * .0165; i = np.clip(np.round(y / .0165), 0, n - 1) * .0165; return np.minimum(np.hypot(y - i, r - .0165) - .0092 * (.92 + .13 * np.abs(np.cos(th * 5 + y * 260))), cap(P, k0 - (k1 - k0) * .08, k1, .0135))
    add('coils', coils, k0 - [.05, .16, .05], k0 + [.08, .05, .06], 620, Wt(Chest=.45, Rope=.55), ropep(K, .03), h=.0036, res=1.3)
    tail = curve([k1 - (k1 - k0) * .1, k1 + A([.006, -.060, .006]), k1 + A([.020, -.115, .014]), k1 + A([.014, -.172, .020])], 20); rg_ = np.random.default_rng(4)
    fray = [curve([tail[-2], tail[-1] + A([x * .3, -.016, z * .3]), tail[-1] + A([x, -l, z]), tail[-1] + A([x * 1.5, -l * 1.4, z * 1.25])], 7) for x, z, l in zip(.034 * np.cos(np.arange(8) * .785 + .3), .026 * np.sin(np.arange(8) * .785 + .3), rg_.uniform(.030, .062, 8))]
    add('ropeend', lambda P: np.minimum(lay(P, tail, [(0, .0125), (.9, .0130), (1, .0150)]), np.min([tube(P, c, [(0, .0060), (.6, .0042), (1, .0016)]) for c in fray], 0)), tail.min(0) - [.07, .11, .06], tail.max(0) + [.07, .02, .06], 760, Wt(Rope=lambda P: sst(tail[-1][1] - .03, tail[0][1], P[:, 1]) + .02, RopeTip=lambda P: sst(tail[0][1], tail[-1][1] - .03, P[:, 1])), lambda t: ropep(K, .05)(t), h=.0036, res=1.2)
    # ------------------------------------------------------------ head: a measured average face, moved toward hers. All of it in centimetres: her eyes are at height 2.6, her chin at -8.8
    MOVE = {10: (0, 8.3, 4.3), 152: (0, -8.75, 4.75), 377: (1.05, -8.65, 4.45), 400: (2.1, -8.15, 3.5), 1: (0, -.85, 7.25), 2: (0, -1.95, 5.95), 358: (1.38, -1.0, 4.75), 327: (1.05, -1.62, 5.25), 168: (0, 3.2, 5.1), 6: (0, 1.9, 6.0),
            0: (0, -3.30, 6.0), 17: (0, -5.45, 5.75), 291: (2.5, -4.25, 4.15), 13: (0, -3.95, 5.60), 14: (0, -4.35, 5.65), 397: (4.65, -5.8, -.3), 288: (5.75, -4.3, -1.9), 365: (3.75, -6.8, 1.0), 454: (7.05, .7, -2.4), 356: (7.15, 2.4, -2.0), 345: (6.3, .85, 1.9),
            362: (1.85, 2.35, 3.75), 263: (5.0, 3.0, 2.75), 386: (3.45, 3.45, 4.2), 374: (3.5, 1.95, 3.8), 285: (1.35, 4.1, 5.0), 334: (4.2, 5.2, 4.35), 300: (6.1, 4.5, 2.6)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.8), (7.5, 9.9, 9.3)), ell(X, (0, -3.2, -.6), (5.0, 4.6, 4.6)))
    FC = Face(H(0, .006, .048), .0116 * hk, MOVE, crown); cm, sm = FC.cm, .0116 * hk
    lidline = ringed(A([(1.78, 2.28), (2.30, 2.92), (3.05, 3.38), (3.85, 3.46), (4.60, 3.24), (5.12, 2.98), (4.62, 2.42), (3.90, 2.04), (3.05, 1.92), (2.30, 2.04)]), 90); BALL, RB = A([3.45, 2.66, 2.20]), 1.88
    def smirk(q): "her left mouth corner sits a little higher"; return q[:, 1] - .26 * np.exp(-(((q[:, 0] - 2.5) / 1.3) ** 2 + ((q[:, 1] + 4.1) / 1.5) ** 2))
    bow = lambda x: prof(x, [(0, -3.38), (.50, -3.20), (1.2, -3.50), (2.0, -3.98), (2.55, -4.22)]); part = lambda x: prof(x, [(0, -4.22), (.7, -4.13), (1.6, -4.26), (2.55, -4.22)]); under = lambda x: prof(x, [(0, -5.52), (.8, -5.44), (1.6, -4.98), (2.2, -4.48), (2.55, -4.22)])
    def bare(q): return smin(9.6 - .050 * q[:, 0] ** 2 - q[:, 1], q[:, 2] - prof(q[:, 1], [(-3, -3.6), (0, -3.0), (2, -1.0), (4.6, .9), (8, 1.4)]), 1.6)   # the hairline, as how far a place is from her hair: round over the forehead, in at the temples, down in front of the ears
    def skull(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); d = smax(d, smin(q[:, 1] - 9.6, -2.6 - q[:, 2] + 9. * sst(5.5, 3.5, q[:, 1]), .5), .3); near = (X[:, 2] > 0) & (X[:, 1] < 7) & (X[:, 1] > -8)   # nobody sees the top of her skull
        e = X[near]; f = d[near]; f = blend(.45, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .24))); ins = inside(e[:, :2], lidline)   # lids over an eyeball, and the opening between them
        f = f + .10 * np.exp(-((ins + .62) / .11) ** 2) * (e[:, 1] > 2.9) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f)
        M = e.copy(); M[:, 1] = smirk(q[near]); f = blend(.30, f, cap(M, (0, -3.78, 5.62), (1.0, -3.66, 5.42), .46, .40), cap(M, (1.0, -3.66, 5.42), (2.25, -4.12, 4.35), .40, .14)); f = blend(.30, f, cap(M, (0, -4.84, 5.50), (1.0, -4.74, 5.18), .56, .48), cap(M, (1.0, -4.74, 5.18), (2.15, -4.34, 4.35), .48, .14))
        f = f + .13 * np.exp(-((M[:, 1] - part(M[:, 0])) / .12) ** 2) * sst(2.5, 1.9, M[:, 0]) * (M[:, 2] > 3); f = smax(f, -ell(e, (.60, -1.70, 5.55), (.34, .24, .62)), .12); d[near] = f
        tilt = turn(-.22, 0, 0); E0 = (X - A([7.05, .9, -3.3])) @ turn(-.42, 0, 0) @ turn(0, -.16, 0); rim = np.hypot(E0[:, 1] / (2.75 + .15 * E0[:, 1] * (E0[:, 1] > 0) * .5), E0[:, 2] / (1.55 + .16 * E0[:, 1])); ear = smax((rim - 1) * 1.5, np.abs(E0[:, 0] - .42 - .30 * rim ** 2) - .26, .22)   # a leaf with its edge rolled over, a hollow, and the small flap in front of it
        ear = blend(.18, ear, cap(E0, (.80, 2.1, -1.0), (.85, 2.3, .4), .20, .17), cap(E0, (.62, 1.1, .1), (.60, -.9, -.55), .22, .20)); ear = smax(ear, -ell(E0, (.95, -.35, .55), (.42, .85, .55)), .2); d = blend(.45, d, blend(.25, ear, ell(E0, (.35, -.4, 1.15), (.40, .55, .32)))) * sm
        return smax(blend(.020, d, smax(bust(P) + .004 * sst(1.566 + dy, 1.540 + dy, P[:, 1]), P[:, 1] - 1.715 - dy, .01)), 1.537 + dy - P[:, 1], .001)
    def facep(t):
        q = cm(t['P']); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; ear_ = sst(7.0, 7.5, x) * sst(4.2, 3.4, y) * sst(-1.2, -1.8, z); fr = sst(.5, 2.2, z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); c = skinp(t, .03)
        m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2)
        c = m(c, [1.03, .76, .70], fr * (.42 * spot(4.7, -.4, 2.1, 1.5) + .42 * spot(0, -.9, 1.1, 1.0) + .25 * spot(0, -8.4, 1.6, 1.2)) + .42 * ear_); c = m(c, [1.06, 1.04, .98], .5 * fr * spot(0, 6.2, 3.5, 1.6)); c = m(c, [.86, .84, .92], .40 * fr * sst(-4.8, -8.0, y) * sst(.6, 2.5, x))   # warm cheeks and nose, a light brow, a cooler jaw
        c = m(c, [.70, .50, .56], fr * (.62 * spot(3.5, 3.55, 2.2, .85) + .30 * spot(1.55, 2.9, .8, 1.3))); c = m(c, [.76, .58, .66], .36 * fr * np.exp(-(((x - 3.4) / 1.6) ** 2 + ((y - 1.28 + .05 * (x - 3.4) ** 2) / .30) ** 2)))   # the sockets, and tired skin below the eyes
        c = m(c, [.72, .50, .48], fr * (.55 * spot(0, -2.15, 1.0, .38) + .60 * drawn(np.hypot((x - 1.02) / .40, (y + 1.12) / .62) - 1, .20) * sst(1.10, 1.30, x) * sst(-1.75, -1.4, y) + .40 * spot(0, -5.95, 1.1, .30))); c = m(c, [.30, .16, .20], .85 * fr * np.exp(-(((x - .60) / .36) ** 2 + ((y + 1.72) / .17) ** 2)) * (z > 4.6))   # under the nose, round its wings, under the lip, the nostrils
        c = m(c, [1.12, 1.16, 1.18], fr * (.55 * np.exp(-((sx - .12) / .24) ** 2) * sst(-.9, -.4, y) * sst(3.4, 2.2, y) + .8 * np.exp(-(((sx - .14) / .30) ** 2 + ((y + .62) / .24) ** 2)) + .35 * spot(4.9, 1.0, 1.0, .35)))   # light down the nose and on the cheekbones
        fk = sst(.20, .13, cells(t['P'], .0052)[2]) * (cells(t['P'], .0052)[1] > .45) * np.exp(-((y - .2) / 1.5) ** 2) * sst(6.3, 4., x); c = m(c, [.80, .58, .48], .55 * fk * fr)
        # lips
        v = smirk(q); mo = (z > 2.5) * sst(2.62, 2.45, x); up = mo * sst(-.05, .05, bow(x) - v) * sst(-.03, .03, v - part(x)); lo = mo * sst(-.07, .07, v - under(x)) * sst(-.03, .03, part(x) - v); lip = tone(k + .02, 'skin'); c = mix(c, lip * [.70, .36, .38], .80 * up); c = mix(c, lip * [.86, .50, .48], .74 * lo)
        c = m(c, [1.25, 1.45, 1.42], .55 * lo * np.exp(-(((sx - .25) / .75) ** 2 + ((v + 4.78) / .16) ** 2))); c = mix(c, A([.24, .07, .10]), .88 * mo * drawn(v - part(x), .065 + .03 * sst(1.9, 2.4, x))); c = m(c, [.66, .46, .48], .5 * fr * spot(2.75, -4.15, .28, .30))
        # lids: a fold above, a heavy line of lashes that runs out past the corner, a thin one below
        i = inside(np.stack([x, y], 1), lidline); eye = z > 1.2; top_ = sst(2.55, 2.85, y - .12 * (x - 3.4)); c = m(c, [.58, .36, .42], .75 * eye * drawn(i + .60, .09) * top_ * sst(1.9, 2.5, x)); lash = top_ * sst(-.24 - .05 * sst(3., 5., x), -.14, i)
        wing = np.exp(-(((x - 5.45) / .42) ** 2 + ((y - 3.16 - .42 * (x - 5.3)) / .13) ** 2)); c = mix(c, A([.13, .05, .07]), eye * np.clip(np.maximum(lash, wing * 1.1), 0, 1)); c = m(c, [.55, .30, .32], .75 * eye * (1 - top_) * sst(-.17, -.05, i))
        # brows: strong and nearly straight, short strokes, the left one a little raised
        yb = prof(x, [(1.0, 3.98), (2.4, 4.62), (4.3, 5.22), (6.2, 4.55)]) + .24 * (sx > 0) * sst(1.5, 4., x); th = prof(x, [(1.0, .30), (1.8, .40), (4.0, .33), (6.2, .06)]); stroke = .5 + .5 * np.sin((x * 1.5 - (y - yb) * 2.4) * 8 + 2 * noise(t['P'], 60)); w = sst(1.25, .55, np.abs(y - yb) / th + .30 * stroke) * sst(.95, 1.35, x) * sst(6.3, 5.9, x); c = mix(c, tone(k - .36 + .10 * stroke, 'hair'), .93 * fr * w); c = mix(skinp(t, .03), c, sst(-12.5, -9.5, y))
        an = np.arctan2(sx - 2.4, 14 - y); root = bare(q) + 1.1 * noise(np.stack([an * 1.1, 0 * an, 0 * an], 1), 60) + .9 * noise(np.stack([an * 1.1, 0 * an, 0 * an], 1), 190); c = m(c, [.80, .62, .62], sst(1.9, .2, root)); return mix(c, tone(k - .44, 'hair') * [.95, .80, .88], .92 * sst(.95, .25, root) * sst(-2.2, -.8, y))   # fine hairs at the hairline
    wH = Wt(Head=lambda P: sst(HC[1] - .165, HC[1] - .09, P[:, 1]) + .02, Neck=lambda P: sst(HC[1] - .09, HC[1] - .165, P[:, 1]))
    add('head', skull, H(-.14, -.30, -.15), H(.14, .17, .18), 3300, wH, facep, h=.0026, res=3.6, squash=(1, 1, .42), soft=.0065)
    for s, x in (('L', 1), ('R', -1)):
        at_ = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.42 + .0 * x, 2.70; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), lidline); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.97, .91, .87]), (len(X), 1)); c = mix(c, c * [.95, .74, .70], .6 * sst(1.1, 1.7, np.abs(X - ix)))
            ir = mix(np.tile(hexc('9a4414'), (len(X), 1)), hexc('f39a2e'), sst(.25, -.65, Y - iy) * .9); ir = ir * (1 + .16 * np.sin(a * 17) * sst(.35, .6, r))[:, None]; c = mix(c, hexc('3c1410'), sst(.90, .84, r)); c = mix(c, ir, sst(.80, .70, r)); c = glow(c, .9 * sst(.80, .70, r) * sst(.36, .46, r)); c = mix(c, A([.07, .02, .04]), sst(.43, .37, r))
            c = c * (1 - .42 * sst(.62, .0, i) * sst(2.3, 2.9, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.19, .13, np.hypot(X - ix - .30 * x, Y - iy - .34)))   # shade from the lid, and one light in each eye on the same side
        add('eye' + s, lambda P, at_=at_: ell(P, at_, A([1, 1, 1.]) * RB * sm), at_ - RB * sm * 1.1, at_ + RB * sm * 1.1, 200, Wt(Head=1), eyep, h=.0022, res=2.6, stuff={'*': 'none'})
    # ------------------------------------------------------------ hair: long and uncombed, parted on her left. It sweeps across to her right and is tucked behind her left ear; one lock went white that morning
    LOCK = [([(2.2, 12.6, 3.6), (-2.0, 12.9, 5.0), (-6.0, 9.6, 4.2), (-8.1, 4.0, 1.9), (-8.0, -2.5, 1.4), (-7.4, -8.5, 2.6), (-8.6, -14, 4.6), (-7.0, -19, 7.0), (-7.6, -24, 8.6)], 1.6, 2.5, .30), ([(1.6, 13.6, .0), (-4.0, 13.2, .6), (-8.4, 8.5, -.6), (-9.4, 1.5, -2), (-9.0, -6, -2.0), (-10.2, -13, .6), (-9.6, -19, 4.2), (-10.4, -25, 6.4)], 2.4, 3.0, .35),
            ([(1.0, 13.9, -3.5), (-5, 12.2, -5), (-8.8, 6, -6), (-9.4, -2, -7), (-8.6, -10, -9), (-9.6, -18, -13), (-7.8, -28, -16.5)], 2.8, 3.1, .35), ([(0, 13.4, -6.5), (-3.5, 9.6, -11.2), (-5.6, 2, -12.8), (-5.4, -7, -12.4), (-6.4, -16, -15), (-4.4, -29, -18)], 3.0, 3.3, .35),
            ([(1.5, 13.3, -6.5), (1, 9, -12.3), (0, 1, -14.0), (-.4, -8, -13.4), (.8, -18, -16.4), (-.8, -32, -19)], 3.0, 3.3, .35), ([(3, 13.0, -5.8), (5.2, 9.2, -10.4), (6.1, 1.5, -12.2), (5.4, -7, -12.2), (6.6, -16, -15), (4.8, -28, -18)], 2.8, 3.1, .35),
            ([(2.6, 13.4, 0), (6, 11.8, -1.6), (8.2, 6.8, -4.4), (8.5, .8, -7.2), (7.6, -6, -9), (8.8, -14, -12), (7.4, -25, -16)], 2.4, 2.6, .35), ([(2.6, 12.7, 3.6), (5.2, 11.2, 3.3), (7.3, 7.4, .8), (8.1, 3.9, -2.6), (8.1, .2, -6.3), (7.4, -6.5, -8.8), (7.9, -16, -12)], 1.5, 1.7, .35),
            ([(5.6, 9.6, 3.6), (7.3, 5.4, 2.4), (7.6, .4, 1.6), (6.8, -4.6, 2.5), (7.7, -10.4, 3.6), (6.8, -14.4, 4.9)], .45, .75, .22), ([(-7.6, 5.0, 2.6), (-7.9, -1, 3.2), (-6.9, -6.4, 4.4), (-7.6, -11.2, 5.6), (-6.2, -16.6, 7.6)], .45, .75, .22),
            ([(-2.6, 7, -9.6), (-3.0, -2, -9.8), (-2.8, -10, -10.5), (-3.9, -18, -14), (-2.2, -26, -16.5)], 3.0, 3.6, .5), ([(3.0, 7, -9.4), (3.2, -2, -9.6), (2.9, -10, -10.3), (3.7, -18, -14), (2.6, -25, -16)], 3.0, 3.5, .5),
            ([(-8.0, -6, -.4), (-10.0, -12, 1.0), (-11.4, -17, 3.2), (-10.8, -22, 5.6), (-12.0, -26.5, 6.4)], .6, 1.0, .22), ([(-8.4, -8, -8), (-10.8, -16, -11.5), (-10.9, -24, -14.5), (-9.4, -31, -16.5)], .6, 1.1, .22), ([(2.6, -12, -14.4), (3.6, -19, -17.6), (2.4, -27, -18.6), (3.4, -34, -20)], .7, 1.1, .22),
            ([(8.2, -8, -9.6), (9.8, -15, -12), (9.3, -22, -14.4), (10.4, -28, -15.5)], .6, 1.0, .22), ([(-3.0, -10, -13.8), (-4.4, -18, -17), (-2.8, -27, -18.6), (-3.8, -33, -20)], .7, 1.1, .22)]
    WHITE = ([(2.5, 12.3, 3.6), (-1.2, 11.9, 6.0), (-4.9, 9.0, 5.5), (-7.2, 4.0, 3.5), (-7.4, -2.6, 2.7), (-6.3, -8.2, 4.0), (-7.2, -13.5, 5.8), (-5.6, -18, 8.0), (-6.0, -22, 9.2)], .30, 1.20, .22)
    def drape(C, r):
        "hair does not go through the shoulders: push a lock out to lie on them"
        for _ in range(12): d = body(C); out = np.clip(.026 + r * .45 - d, 0, .02) * sst(FC.m((0, -7, 0))[1], FC.m((0, -12, 0))[1], C[:, 1]); C = C + grad(body, C) * out[:, None]
        for _ in range(3): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        return C
    LC_ = [(drape(curve([FC.m(p) for p in pts], 30), r1 * sm), r0 * sm, r1 * sm, r2 * sm) for pts, r0, r1, r2 in LOCK + [WHITE]]; nL = len(LC_)
    def ropy(P, C, r0, r1, r2, n=3, seed=0., thin=.62):
        "a lock: a flat ribbon of strands that lies along the head, widest in the middle and drawn to a point"
        T, O, _ = along(P, C); G = np.gradient(C, axis=0); u = np.linspace(0, 1, len(C)); D = nrm(np.stack([np.interp(T, u, G[:, i]) for i in range(3)], 1)); e = (O * D).sum(1) * ((T < 1e-4) | (T > 1 - 1e-4)); o = nrm((P - FC.m((0, 2, -4))) * [1, .25, 1]); o = nrm(o - D * (o * D).sum(1)[:, None]); s = (O * np.cross(D, o)).sum(1); h_ = (O * o).sum(1); R = prof(T, [(0, r0), (.30, r1), (.62, r1 * .82), (.86, r1 * .50), (1, r2)]); a = s / R
        g = .13 * np.abs(np.sin(a * n + seed + 1.6 * np.sin(T * 6 + seed))); return (np.sqrt(s ** 2 + (h_ / thin) ** 2 + e ** 2) - R * (1 - g)) * .66, T, a
    LS = [dict(n=3 + i % 2, seed=i * 1.9, thin=.62) if i < nL - 1 else dict(n=1.6, seed=1., thin=.58) for i in range(nL)]
    def cap_(P):
        q = cm(P); x = np.abs(q[:, 0]); d = ell(q, (0, 3.9, -3.9), (8.1, 10.5, 9.95)); b_ = bare(q); d = d + .34 * sst(-2.8, -.7, b_); d = smax(d, (b_ + .7) * .8, .3)   # thin where it begins
        d = smax(d, -(q[:, 1] + 6.5), 1.); g = np.arctan2(q[:, 0] - 2.4, q[:, 2] + 4.); return (d + .16 * np.exp(-((q[:, 0] - 2.4) / .30) ** 2) * (q[:, 1] > 8) * (q[:, 2] > -6) - .05 * np.abs(np.sin(g * 24 + q[:, 1] * .3))) * sm
    def hair(P):
        d = cap_(P)
        for (C, r0, r1, r2), k_ in zip(LC_, LS):
            w = ((P > C.min(0) - r1 * 1.5) & (P < C.max(0) + r1 * 1.5)).all(1)   # only where this lock is
            if w.any(): d[w] = smin(d[w], ropy(P[w], C, r0, r1, r2, **k_)[0], .0045)
        return d
    def hairp(t):
        P = t['P']; best = cap_(P); q = cm(P); edge = sst(1.4, .0, np.abs(bare(q))); side = np.arctan2(q[:, 0] - 2.4, q[:, 2] + 4.) * 6; u = np.zeros(len(P)); which = np.full(len(P), -1)
        for i, ((C, r0, r1, r2), k_) in enumerate(zip(LC_, LS)): d, T, a = ropy(P, C, r0, r1, r2, **k_); b = d < best; side[b] = a[b]; best[b] = d[b]; u[b] = T[b]; which[b] = i
        fine = np.sin(side * 11 + 2.2 * np.sin(u * 7 + which)) * .55 + .45 * np.sin(side * 23 + which + 2.5 * np.sin(u * 4)); own = ((which * .618) % 1 - .5) * .10; up_ = t['N'][:, 1]; wave = q[:, 1] + .9 * np.sin(side * 5 + which) + .5 * fine
        k = value(t) - .22 + own + .075 * fine + .20 * np.exp(-((wave - 9.6) / 1.15) ** 2) * sst(.1, .5, up_) + .15 * np.exp(-((wave + 11.5) / 1.8) ** 2) - .10 * sst(.25, 0., u) * (which >= 0) - .10 * edge * (which < 0); c = tone(k, 'hair') * [.95, .84, .94]; w = (which == nL - 1) * 1.; return mix(c, tone(k + .36 + .05 * np.sin(side * 7 + 2 * np.sin(u * 6)) - .06 * np.abs(side), 'white') * [1., .95, .90], w * np.clip(.92 + .35 * fine, 0, 1))
    low = lambda P: HC[1] - P[:, 1]; hb_ = lambda P: sst(.02, -.10, P[:, 2] - HC[2])
    add('hair', hair, H(-.20, -.52, -.28), H(.20, .19, .20), 5900, Wt(Head=lambda P: sst(.27, .10, low(P)) + .03, Plume=lambda P: sst(.10, .27, low(P)) * sst(.50, .30, low(P)) * (.25 + .75 * hb_(P)), PlumeTip=lambda P: sst(.30, .50, low(P)) * (.3 + .7 * hb_(P)), Chest=lambda P: .55 * sst(.10, .27, low(P)) * (1 - .8 * hb_(P))), hairp, h=.0042, res=1.15, stuff=dict(hair='locks', white='locks'))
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
    wB = Wt(Basket=1); add('basket', basket, bt - [.16, .28, .16], bt + [.16, .20, .16], 2300, wB, ironp, h=.0042, group=1, res=1.25)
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
