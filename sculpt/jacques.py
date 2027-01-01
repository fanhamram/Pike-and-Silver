"""Jacques, a French skirmisher: a long green coat, a cape on one shoulder, a wide hat pinned up at one side. His pact with the forest does not show.
python jacques.py out.pkl [final]

From the references: men of the 1620s wore soft falling collars, longer hair with one love lock, pointed beards, boots with deep cuffs, and wide
hats; a musketeer's belt carried 8 to 14 wooden bottles of powder on cords with a pouch of bullets; Louis XIII's gun of about 1620
has a slim walnut stock with a scrolled butt, wire inlay and mother-of-pearl buttons."""
from common import *
S = dict(hand=1.08, head=.95, waist=.86, leg=1.16, tris=.80, wide=.84)

def build():
    K = kit(S, lambda J, HC: [('Cape', 'Chest', J['chest'] + A([.08, .16, -.14])), ('CapeTip', 'Cape', J['chest'] + A([.10, -.22, -.24])), ('TailL', 'Hips', J['hips'] + A([.10, .0, -.12])), ('TailR', 'Hips', J['hips'] + A([-.10, .0, -.12]))])
    J, HC, H, hk, add, Wt, cloth, metal, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.cloth, K.metal, K.value, K.up; wa = S['waist']; gold = metal('gold')
    def sec(P): return np.arctan2(P[:, 0], P[:, 2] / .80), np.hypot(P[:, 0], P[:, 2] / .80)
    # ------------------------------------------------------------ trunk: a cream doublet under the coat
    tp = [(.92 + dy, .176), (1.02 + dy, .160), (1.12 + dy, .160), (1.25 + dy, .192), (1.36 + dy, .208), (1.45 + dy, .192), (1.52 + dy, .125), (1.57 + dy, .078), (1.60 + dy, .03)]
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    def tcut(P): th, r = sec(P); y = P[:, 1] - 1.0 - dy; q = (th / .34) % 1 - .5; return sst(.16, .08, np.abs(((y + .25 * q * .06) / .075) % 1 - .5)) * sst(.36, .28, np.abs(q)) * (np.abs(th) > .17) * (np.abs(th) < 1.5) * (y > .10)
    def trunk(P): th, r = sec(P); y = P[:, 1]; d = (r - prof(y, tp) - .012 * np.exp(-(th / .10) ** 2) + .005 * tcut(P) - .006 * np.exp(-(((np.abs(th) - .10) / .02) ** 2))) * .78; return smax(d, np.maximum(y - 1.585 - dy, .93 + dy - y), .02)
    add('doublet', trunk, (-.26, .90 + dy, -.24), (.26, 1.6 + dy, .24), 420, wT, cloth('white', 'red', lambda P: 1 - tcut(P), k0=-.06), h=.006)
    def bz(y): return prof(y, tp) * .80 + .008
    by = np.arange(1.06, 1.50, .046) + dy; bp = np.stack([0 * by, by, bz(by) + .004], 1)
    add('buttons', lambda P: np.min([ell(P, b, (.0125, .0125, .009)) for b in bp], 0), (-.03, 1.02 + dy, .06), (.03, 1.53 + dy, .24), 260, wT, gold, h=.004)
    # ------------------------------------------------------------ the coat: broad facings turned back, wide pleated skirts, open in front
    hem = J['knee'][1] - .06; cp_ = [(hem - .02, .350), (hem + .14, .322), (.86 + dy, .292), (.95 + dy, .268), (1.03 + dy, .206), (1.12 + dy, .190), (1.25 + dy, .218), (1.36 + dy, .236), (1.45 + dy, .220), (1.52 + dy, .150), (1.56 + dy, .11)]
    def co(P):
        th, r = sec(P); y = P[:, 1]; v = np.clip((1.02 + dy - y) / (1.02 + dy - hem), 0, 1.1); op = prof(y, [(hem, .72), (.80 + dy, .56), (1.03 + dy, .34), (1.25 + dy, .50), (1.45 + dy, .62), (1.55 + dy, .50)]); return th, r, y, v, op, np.abs(th) - op
    def coat(P):
        th, r, y, v, op, e = co(P); fold = .040 * v ** .8 * np.sin(np.abs(th) * 8.5 + 1.2 + .5 * v) * sst(.02, .35, e) + .010 * v * np.sin(th * 17); face = sst(.36, .30, e); R = prof(y, cp_) + fold + .013 * face + .007 * np.exp(-((e - .33) / .03) ** 2) + .008 * np.exp(-(((y - hem - .035)) / .006) ** 2); w = .004 * np.sin(y * 70 + 4 * np.cos(th * 3)) * np.exp(-((y - 1.05 - dy) / .07) ** 2)
        d = smax(np.abs((r - R - w) * .66) - .011, -e * r * .9, .010); vent = (.035 + .10 * v - np.abs(np.abs(th) - pi)) * r * .8; d = smax(d, np.where(v > .22, vent, -1.), .008); return smax(d, np.maximum(y - 1.545 - dy, hem - .012 * np.sin(th * 9) - y), .010)
    def wing(x): return lambda P: 1.6 * sst(.03, .6, co(P)[3]) * sst(-.03, .05, P[:, 0] * x) * sst(-.10, .06, P[:, 2])
    def tail(x): return lambda P: sst(.05, .5, co(P)[3]) * sst(-.03, .05, P[:, 0] * x) * sst(.06, -.10, P[:, 2])
    def coatp(t):
        th, r, y, v, op, e = co(t['P']); k = value(t) - .10; inn = np.where(np.abs(r - prof(y, cp_)) > -1, (t['N'][:, 0] * t['P'][:, 0] + t['N'][:, 2] * t['P'][:, 2]) < -.02 * r, False); c = tone(k - .10 * v, 'green'); fc = e < .335; c = mix(c, tone(k + .02, 'yellow') * [.94, .86, .84], fc * 1.); c[inn] = tone(k - .10, 'yellow')[inn]
        g = np.maximum(sst(.320, .326, e) * sst(.365, .358, e), np.maximum(sst(hem + .046, hem + .042, y) * sst(hem + .026, hem + .030, y), sst(hem + .018, hem + .012, y))) * ~inn; c = dark(mix(c, tone(k + .10, 'gold'), g), g, .36)
        b = sst(hem + .078, hem + .074, y) * sst(hem + .064, hem + .068, y) * (e > .40) * ~inn; c = mix(c, tone(k + .05, 'gold'), .9 * b)
        bt = np.hypot((e - .24) * r, ((y / .075) % 1 - .5) * .075); m = fc * (y > .86 + dy) * ~inn; loop = m * (e > .06) * (e < .24) * sst(.006, .004, np.abs(((y / .075) % 1 - .5) * .075)); c = mix(c, tone(k - .16, 'yellow'), loop); c = mix(c, tone(k + .16 + 6 * (.012 - bt), 'gold'), m * sst(.0125, .0105, bt)); return c
    add('coat', coat, (-.42, hem - .03, -.36), (.42, 1.58 + dy, .36), 3000, Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]) * (1 - .85 * sst(.05, .5, co(P)[3])), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]), Thigh_L=wing(1), Thigh_R=wing(-1), TailL=tail(1), TailR=tail(-1)), coatp, h=.0068, res=.95)
    # sash and buckle
    def sash(P): th, r = sec(P); y = P[:, 1] - 1.035 - dy + .02 * np.cos(th - .5); return smax(np.abs((r - .174 - .005 * np.sin(y * 190 + 1.5 * np.sin(th * 3))) * .8) - .012, np.abs(y) - .034, .010)
    add('sash', sash, (-.24, .96 + dy, -.2), (.24, 1.11 + dy, .2), 320, Wt(Hips=.6, Spine=.4), cloth('red'), h=.0055)
    kn = A([.115, 1.03 + dy, .150])
    def skn(P):
        d = ell(P, kn, (.030, .026, .022))
        for a, b in (((.02, -.10, .03), (.045, -.24, .035)), ((-.015, -.09, .03), (-.02, -.19, .035))):
            T, O, D = along(P, curve([kn, kn + A(a), kn + A(b)], 10)); q = np.abs(O[:, 0] * .9 + .004 * np.sin(T * 9)); d = np.minimum(d, smax(smax(q - .012 - .018 * T, np.sqrt(np.maximum((O * O).sum(1) - O[:, 0] ** 2, 0)) - .0075, .005), (kn[1] - P[:, 1]) + b[1] + .004, .004))
        return d
    lo, hi = around([kn, kn + [0, -.25, .03]], .06); add('knot', skn, lo, hi, 320, Wt(Hips=.75, Thigh_L=.25), lambda t: mix(cloth('red', k0=.03)(t), gold(t), sst(kn[1] - .165, kn[1] - .172, t['P'][:, 1]) * (t['P'][:, 0] > kn[0] + .0) * sst(kn[1] - .215, kn[1] - .22, t['P'][:, 1])), h=.005)
    # ------------------------------------------------------------ the belt of powder bottles, from the left shoulder to the right hip
    def on(x, y, out): z = prof(A([y]), cp_)[0] * .80 * np.sqrt(max(1 - (x / prof(A([y]), cp_)[0]) ** 2, .05)); return A([x, y, z + out])
    strap = curve([(.16, 1.525 + dy, -.02), on(.150, 1.46 + dy, .020), on(.075, 1.33 + dy, .030), on(-.02, 1.20 + dy, .030), on(-.115, 1.08 + dy, .034), on(-.185, 1.00 + dy, .020), (-.225, .965 + dy, -.02), (-.13, 1.08 + dy, -.185), (.03, 1.32 + dy, -.212), (.13, 1.50 + dy, -.13), (.16, 1.525 + dy, -.02)], 60)
    def st(P): T, O, D = along(P, strap); n = nrm(P * [1, 0, 1] + 1e-6); s = np.einsum('ij,ij->i', O, nrm(np.cross(D, n))); return T, s, np.sqrt(np.maximum((O * O).sum(1) - s * s, 0))
    def strp(P): T, s, n = st(P); return smax(np.abs(s) - .025, n - .009 - .003 * np.exp(-((np.abs(s) - .020) / .004) ** 2), .005)
    lo, hi = around(strap, .05); add('strap', strp, lo, hi, 460, wT, lambda t: (lambda T, s, n: mix(cloth('leather', k0=-.02)(t), tone(value(t) + .20, 'leather'), sst(.0028, .0014, np.abs(np.abs(s) - .0165)) * (np.sin(T * 700) > -.2)))(*st(t['P'])), h=.0055)
    tb = [.115, .165, .215, .265, .315, .365]; BO = []
    for i, u in enumerate(tb): p = strap[int(round(u * 59 * 1.0))]; o = nrm(p * [1, 0, 1]); BO.append((p + o * .020 + [0, -.022, 0], o))
    def bott(P):
        d = np.full(len(P), 9.)
        for p, o in BO: q = P - p; r = np.hypot(q[:, 0], q[:, 2] - 0); y = -q[:, 1]; d = np.minimum(d, np.minimum(smax(r - prof(y, [(-.012, .010), (0, .0165), (.012, .0165), (.018, .0135), (.05, .0195), (.082, .0165), (.096, .007)]), np.maximum(y - .096, -.012 - y), .004), cap(P, p + [0, .012, 0], p + [0, .036, 0] - o * .012, .0035)))
        return d
    def botp(t):
        k = value(t) + .04; c = tone(k, 'wood'); y = np.full(len(k), 9.); best = np.full(len(k), 9.)
        for p, o in BO: q = t['P'] - p; r = np.hypot(q[:, 0], q[:, 2]); w = r < best; best[w] = r[w]; y[w] = -q[w, 1]
        c = mix(c, gold(t), np.maximum(sst(.017, .015, y) * (y > -.013), sst(.074, .077, y))); return mix(c, tone(k, 'white'), (y < -.013) * 1.)
    P_ = A([b[0] for b in BO]); add('bottles', bott, P_.min(0) - [.04, .12, .04], P_.max(0) + .05, 1100, wT, botp, h=.0042, res=1.1)
    # bullet pouch on the right hip, a small bear trap at the back of the left
    pc = A([-.288, .90 + dy, .05])
    def pouch(P): q = P - pc; d = rbox(P, pc, (.040, .055, .050), .024); f = smax(d - .007, -(q[:, 1] - .002 + .03 * np.abs(q[:, 2] / .05) ** 2), .004); return np.minimum(np.minimum(d, f), ell(P, pc + [-.047, .004, 0], (.010, .011, .011)))
    add('pouch', pouch, pc - .10, pc + .10, 260, Wt(Hips=.8, Thigh_R=.2), lambda t: mix(cloth('leather', k0=.03)(t), gold(t), (t['P'][:, 0] < pc[0] - .0485) * (np.hypot(t['P'][:, 1] - pc[1] - .004, t['P'][:, 2] - pc[2]) < .013)), h=.005)
    tc = A([.318, .87 + dy, -.050]); tn = nrm(A([1., .05, -.45])); tu = A([0, 1., 0]) - tn * tn[1]; tu = nrm(tu); ts = np.cross(tu, tn)
    def trap(P):
        q = P - tc; X, Y, Z = q @ ts, q @ tu, q @ tn; d = np.minimum(ring(P, tc, tn, .078, .009), smax(np.abs(np.hypot(X, Y) - .026) - .004, np.abs(Z) - .004, .002)); a = np.arctan2(Y, X); an = ((a / (2 * pi) * 14) % 1 - .5) * 2 * pi / 14; r = np.hypot(X, Y)
        tx = r * np.cos(an); ty = r * np.sin(an); q2 = np.stack([tx, ty, Z], 1); d = np.minimum(d, cap(q2, (.078, 0, 0), (.060, 0, .030), .0085, .002)); d = np.minimum(d, np.minimum(cap(P, tc + ts * .085, tc + ts * .128, .013, .010), cap(P, tc - ts * .085, tc - ts * .128, .013, .010))); return np.minimum(d, cap(P, tc + tu * .07, A([.225, 1.01 + dy, -.04]), .006))
    add('trap', trap, tc - .15, tc + .16, 900, Wt(Hips=.75, TailL=.25), metal('steel', k0=-.12), h=.0045)
    # ------------------------------------------------------------ falling lace collar
    def cl(P): th = np.arctan2(P[:, 0], P[:, 2] / .86); r = np.hypot(P[:, 0], P[:, 2] / .86); return th, r, .212 + .012 * np.abs(np.sin(th * 9)) - .055 * np.exp(-(th / .16) ** 2)
    def coly(th, r): return prof(r, [(.070, 1.640), (.082, 1.632), (.110, 1.585), (.150, 1.555), (.19, 1.523), (.24, 1.470)]) + dy - .030 * np.cos(th) * sst(.08, .2, r) + .006 * np.sin(th * 9) * sst(.10, .2, r)
    def collar(P): th, r, R = cl(P); d = smax((np.abs(P[:, 1] - coly(th, r)) - .009) * .62, np.maximum(r - R, .066 - r), .008); return smax(d, (.030 - r * np.abs(np.sin(th)) * 1.) * (np.cos(th) > 0) - 1. * (np.cos(th) <= 0), .006)
    def colp(t):
        th, r, R = cl(t['P']); k = value(t) - .02; c = tone(k, 'white'); e = R - r; u = th * 9 / pi; f = np.hypot((u % 1 - .5) * .070, e - .021); hol = np.maximum(sst(.0052, .0036, f), (e > .006) * (e < .040) * sst(.0035, .002, np.abs(f - .0115)) * (np.sin(np.arctan2(e - .021, (u % 1 - .5) * .07) * 6) > -.2)); hol = np.maximum(hol, sst(.002, .001, np.abs(e - .044))); return mix(c, tone(k - .34, 'white'), hol * .85)
    add('collar', collar, (-.26, 1.42 + dy, -.24), (.26, 1.67 + dy, .24), 800, Wt(Chest=lambda P: sst(1.62 + dy, 1.54 + dy, P[:, 1]) + .1, Neck=lambda P: sst(1.54 + dy, 1.62 + dy, P[:, 1])), colp, h=(.0055, .0045, .0055), res=1.2, stuff={'white': 'linen'})
    tie = A([0, 1.545 + dy, .150]); add('tie', lambda P: np.minimum(ell(P, tie, (.017, .015, .014)), np.min([cap(P, tie, tie + A([x, -.085 + .012 * abs(x) * 30, .018]), .006, .010) for x in (-.03, .02)] + [ring(P, tie + A([x * .027, .004, .002]), (.2 * x, .3, 1), .016, .006, 1.5) for x in (-1, 1)], 0)), tie - .11, tie + .06, 300, Wt(Chest=1), cloth('red', k0=.05), h=.0042)
    # ------------------------------------------------------------ head
    wH = Wt(Head=lambda P: sst(HC[1] - .17, HC[1] - .09, P[:, 1]) + .02, Neck=lambda P: sst(HC[1] - .09, HC[1] - .17, P[:, 1])); fp_ = K.face('hair', eyes='5f86b4')
    add('head', lambda P: K.skull(P, .90), H(-.15, -.27, -.15), H(.15, .16, .18), 1700, wH, fp_, h=.0032, res=2.4)
    def tash(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); m = blend(.008, cap(X, H(.005, -.057, .141), H(.044, -.066, .126), .0095 * hk, .0090 * hk), cap(X, H(.044, -.066, .126), H(.074, -.052, .108), .0088 * hk, .0022 * hk)); g = blend(.012, ell(X, H(0, -.108, .124), A([.018, .014, .016]) * hk), cap(X, H(0, -.118, .128), H(0, -.180, .150), .0185 * hk, .003 * hk)); return np.minimum(m, g) + K.comb(P, 19, .0022, 60)
    add('beard', tash, H(-.10, -.21, .06), H(.10, -.02, .19), 420, Wt(Head=1), K.strands('hair', -.20), h=.0034, res=1.5)
    def hair(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); q = (X - HC) / hk; d = ell(X, H(0, -.020, -.030), A([.134, .150, .126]) * hk); d = smax(d, (q[:, 2] - .030 - .25 * np.maximum(q[:, 1], 0)) * hk, .012)
        for pts, r0, r1 in (([(.112, .02, .01), (.132, -.08, .018), (.118, -.16, .030), (.140, -.225, .022)], .036, .012), ([(.100, .0, -.06), (.125, -.10, -.06), (.112, -.19, -.045), (.135, -.255, -.05)], .046, .014), ([(.04, .0, -.12), (.055, -.12, -.125), (.045, -.21, -.110), (.065, -.275, -.125)], .054, .016)):
            T, O, D = along(X, curve([H(*p) for p in pts], 12)); d = blend(.016, d, (np.sqrt((O * O).sum(1)) - (r0 + (r1 - r0) * T ** 1.5) * hk) * .9)
        T, O, D = along(P, curve([H(*p) for p in ((.110, -.10, .04), (.135, -.19, .075), (.118, -.27, .105), (.140, -.34, .115))], 14)); lock = (np.sqrt((O * O).sum(1)) - prof(T, [(0, .022), (.5, .020), (1, .006)]) * hk) * .9; return np.minimum(d, lock) + K.comb(P, 12, .008)
    add('hair', hair, H(-.20, -.36, -.22), H(.20, .15, .16), 1250, Wt(Head=lambda P: sst(HC[1] - .34, HC[1] - .12, P[:, 1]) + .15, Chest=lambda P: .7 * sst(HC[1] - .14, HC[1] - .34, P[:, 1])), K.strands('hair', -.17), h=.005, res=1.15)
    add('lockbow', lambda P: np.minimum(ell(P, H(.128, -.252, .100), (.013, .011, .013)), np.min([ring(P, H(.128 + x * .024, -.247, .104), (.3 * x, .4, 1), .014, .0055, 1.5) for x in (-1, 1)], 0)), H(.06, -.30, .05), H(.20, -.20, .15), 220, Wt(Head=.4, Chest=.6), cloth('red', k0=.05), h=.004)
    # wide felt hat, one side pinned up
    RH = turnm(-.16, -.10, .12); HO = H(.0, .072, -.010)
    def hl(P): q = (P - HO) @ RH / hk; return q, np.arctan2(q[:, 0], q[:, 2]), np.hypot(q[:, 0], q[:, 2])
    def by_(th, r): up_ = np.exp(-((((th - 1.9 + pi) % (2 * pi)) - pi) / .75) ** 2); return .010 + (.055 * sst(.13, .29, r)) * (.25 + .5 * np.cos(2 * th + .3)) + up_ * .30 * np.maximum(r - .15, 0) ** .9 * 1.6 - .035 * sst(.15, .29, r) * np.exp(-(th / .6) ** 2)
    def brim(P): q, th, r = hl(P); up_ = np.exp(-((((th - 1.9 + pi) % (2 * pi)) - pi) / .75) ** 2); R = .285 - .075 * up_ + .006 * np.sin(th * 3); lip = .0065 * np.exp(-((r - R + .010) / .008) ** 2); return smax((np.abs(q[:, 1] - by_(th, r)) - .0085 - lip) * .75, np.maximum(r - R, .05 - r) * .9, .010) * hk
    def brimp(t): q, th, r = hl(t['P']); up_ = np.exp(-((((th - 1.9 + pi) % (2 * pi)) - pi) / .75) ** 2); R = .285 - .075 * up_ + .006 * np.sin(th * 3); k = value(t) - .02 + .02 * np.sin(r * 90); e = sst(R - .020, R - .015, r); c = tone(k - .06, 'leather') * [.78, .72, .78]; return dark(mix(c, tone(k + .10, 'gold'), e), e, .4)
    add('brim', brim, HO - .34, HO + .34, 1150, Wt(Head=1), brimp, h=(.0055, .005, .0055), res=1.15, stuff={'leather': 'felt'})
    def crown(P): q, th, r = hl(P); y = q[:, 1]; dent = .020 * np.exp(-((q[:, 0] - 0) / .045) ** 2) * sst(.09, .19, y) * (q[:, 2] > -.2) + .014 * np.exp(-((np.abs(q[:, 0]) - .085) / .03) ** 2) * sst(.02, .12, q[:, 2]) * sst(.10, .17, y); return (smax(np.hypot(q[:, 0], q[:, 2] * .94) - prof(y, [(-.03, .150), (.02, .146), (.10, .126), (.20, .104)]), np.maximum(y - .200 + dent * 1.6, -.03 - y), .035) + dent * .5) * .85 * hk
    add('crown', crown, HO - [.19, .05, .19], HO + .22, 460, Wt(Head=1), lambda t: tone(value(t) - .08, 'leather') * [.78, .72, .78], h=.0055, stuff={'leather': 'felt'})
    def band(P): q, th, r = hl(P); r = np.hypot(q[:, 0], q[:, 2] * .94); y = q[:, 1] - .034; d = smax(np.abs(r - prof(q[:, 1], [(-.03, .150), (.02, .146), (.10, .124)]) - .004) - .006, np.abs(y) - .022, .004); b = np.abs(q[:, 0] + .055); z = q[:, 2] - .143; bk = smax(rbox(np.stack([b, y, z], 1), (0, 0, 0), (.030, .032, .014), .006), -rbox(np.stack([b, y, z], 1), (0, 0, .01), (.017, .019, .03), .003), .003); return np.minimum(d, bk) * hk
    def bandp(t): q, th, r = hl(t['P']); y = np.abs(q[:, 1] - .034); m = (np.abs(q[:, 0] + .055) < .032) * (q[:, 2] > .10) * ((np.abs(q[:, 0] + .055) > .0165) | (y > .0185)); return mix(cloth('red')(t), gold(t), np.maximum(m, sst(.016, .018, y)))
    add('band', band, HO - [.19, .02, .19], HO + [.19, .10, .19], 380, Wt(Head=1), bandp, h=.0045)
    # ------------------------------------------------------------ a short riding cape, worn on the left shoulder only, as the cavaliers did
    sh_ = J['shoulder']; sc_ = sh_ + A([-.045, 0, -.012])
    def shc(P): q = P - sc_; th = np.arctan2(q[:, 2], q[:, 0]); r = np.hypot(q[:, 0] * .96, q[:, 2] * .94); v = (.135 - q[:, 1]) / .355; return th, r, v
    def sR(th, v): return prof(v, [(0, .030), (.10, .100), (.25, .148), (.5, .172), (1., .200), (1.2, .210)]) * (1 + .78 * np.clip(np.cos(th), 0, 1) ** 2 * np.clip(v, 0, 1) + .16 * np.clip(np.cos(th), 0, 1)) + .016 * np.clip(v - .15, 0, 1) * np.sin(th * 8 + .8)
    def shoul(P): th, r, v = shc(P); hm = 1. - .10 * (1 - np.cos(th)) * .5; return smax(smax(np.abs(r - sR(th, v)) * .62 - .010, np.maximum(-v, v - hm) * .30, .008), -(P[:, 0] - sh_[0] + .150), .008)
    def shoup(t):
        th, r, v = shc(t['P']); k = value(t); hm = 1. - .10 * (1 - np.cos(th)) * .5; inn = r < sR(th, v) - .002; c = np.where(inn[:, None], tone(k - .10, 'yellow'), tone(k - .05, 'black')); e = np.maximum(sst(hm - .085, hm - .070, v), sst(hm - .155, hm - .148, v) * sst(hm - .118, hm - .125, v)) * ~inn; return dark(mix(c, tone(k + .06, 'gold'), e), e, .4)
    add('shouldercape', shoul, sh_ - [.20, .26, .26], sh_ + [.46, .17, .25], 1300, Wt(Chest=lambda P: 1 - .8 * sst(-.02, .12, P[:, 0] - sh_[0]), UpperArm_L=lambda P: .8 * sst(-.02, .12, P[:, 0] - sh_[0])), shoup, h=.0062, res=.95)
    # a half cape hanging from it down the back
    ct, cb = 1.51 + dy, .66 + dy * .8
    def cv_(P): v = (ct - P[:, 1]) / (ct - cb); xm = .125 + .03 * v; hw = .155 + .085 * v; u = (P[:, 0] - xm) / hw; return u, v, -(.175 + .20 * np.clip(v, 0, 1.2) ** .9) + .11 * np.clip(np.abs(u), 0, 1.2) ** 2.2 * (1 - .25 * v) + (.010 + .022 * v) * np.sin(u * 9.5 + .7) - .02
    def cape(P): u, v, z = cv_(P); hm = 1. - .055 * np.abs(np.sin(u * 5.5)) ** .7; return smax((np.abs(P[:, 2] - z) - .010) * .62, np.maximum((np.abs(u) - 1) * .16, np.maximum(-v, v - hm) * .6), .008)
    def capep(t): u, v, z = cv_(t['P']); hm = 1. - .055 * np.abs(np.sin(u * 5.5)) ** .7; k = value(t); out = t['N'][:, 2] < 0; c = np.where(out[:, None], tone(k - .02, 'black'), tone(k - .10, 'yellow')); e = np.maximum(sst(.90, .915, np.abs(u)), sst(hm - .035, hm - .028, v)); c = dark(mix(c, tone(k + .06, 'gold'), e), e, .4); return c
    add('cape', cape, (-.16, cb - .03, -.46), (.46, ct + .02, .06), 1300, Wt(Chest=lambda P: sst(.35, .02, cv_(P)[1]) + 1e-3, Cape=lambda P: sst(.02, .35, cv_(P)[1]) * sst(.95, .45, cv_(P)[1]), CapeTip=lambda P: sst(.45, .95, cv_(P)[1])), capep, h=.0065, res=.8)
    # a gilt button where the brim is pinned up
    bg = HO + RH @ A([.172, .085, .010]) * hk; bn = nrm(RH @ A([1., -.05, .25]))
    def badge(P): q = P - bg; z = q @ bn; r = np.linalg.norm(q - z[:, None] * bn, axis=1); d = smax(r - .024, np.abs(z) - .008, .004); d = np.minimum(d, smax(np.abs(r - .023) - .005, np.abs(z) - .012, .004)); return d
    add('badge', badge, bg - .05, bg + .05, 200, Wt(Head=1), gold, h=.004)
    # ------------------------------------------------------------ limbs
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr)
        def slv(P, U=U, F=F):
            t, r, th = U(P); a = smax((r - prof(t, [(-.30, .05), (-.12, .092), (.15, .098), (.6, .080), (1.0, .070), (1.2, .06)]) * (1 + .05 * np.sin(t * 20 + 2 * np.sin(th)) * sst(.4, .9, t))) * .8, np.maximum(-.32 - t, t - 1.12) * U.L, .02); t, r, th = F(P); b = smax((r - prof(t, [(-.2, .05), (0, .070), (.5, .068), (1, .064)]) * (1 + .06 * np.sin(t * 22 + 2 * np.sin(th + 1)) * sst(.6, .1, t))) * .8, np.maximum(-.15 - t, t - .92) * F.L, .02); return blend(.03, a, b)
        def slp(t, U=U, F=F): u, r, th = U(t['P']); k = value(t) - .08; c = tone(k, 'green'); g = sst(.020, .014, np.abs(u - .10)) * (F(t['P'])[0] < -.2); return dark(mix(c, tone(k + .08, 'gold'), g), g, .35)
        lo, hi = around([U.at(-.35), El, F.at(.95)], .13); add('sleeve' + s, slv, lo, hi, 620, Wt(**{ua: lambda P, U=U, F=F: sst(.12, -.12, F(P)[0]) * sst(-.35, .10, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.12, .12, F(P)[0]), 'Chest': lambda P, U=U: .8 * sst(.10, -.35, U(P)[0])}), slp, h=.0062)
        if x < 0:  # a padded roll of loops where the right sleeve is sewn on
            def roll(P, U=U): t, r, th = U(P); return np.hypot(np.abs(r - .092), (t + .06) * U.L) - .020 - .007 * np.abs(np.sin(th * 7))
            def rollp(t, U=U): th = U(t['P'])[2]; return cloth('green', 'yellow', lambda P: sst(.35, .5, np.abs(np.sin(U(P)[2] * 7))), k0=-.05)(t)
            lo, hi = around([U.at(-.06)], .14); add('roll', roll, lo, hi, 460, Wt(Chest=.5, UpperArm_R=.5), rollp, h=.0055)
        def cu(P, F=F): t, r, th = F(P); return t, r, th, .54 + .03 * np.cos(th * 2)
        def cuff(P, cu=cu, F=F): t, r, th, e = cu(P); R = prof(t, [(.50, .108), (.70, .100), (.92, .082), (.98, .074)]) + .005 * np.exp(-((t - e - .05) / .02) ** 2); return smax(np.abs((r - R) * .9) - .012, np.maximum(e - t, t - .97) * F.L, .010)
        def cufp(t, cu=cu, F=F): u, r, th, e = cu(t['P']); k = value(t) + .0; c = tone(k, 'yellow'); g = np.maximum(sst(e + .085, e + .075, u), 0); c = dark(mix(c, tone(k + .10, 'gold'), g), g, .4); a = ((th / (2 * pi) * 5) % 1 - .5) * 2 * pi / 5 * .09; b = np.hypot(a, (u - .80) * F.L); return mix(c, tone(k + .16, 'gold'), sst(.0125, .0105, b))
        lo, hi = around([F.at(.5), F.at(1.)], .13); add('cuff' + s, cuff, lo, hi, 420, Wt(**{fa: 1}), cufp, h=.0055)
        def lace(P, F=F): t, r, th = F(P); return smax(np.abs((r - prof(t, [(.90, .066), (1.0, .070), (1.13, .088)]) - .006 * np.sin(th * 11) * sst(.95, 1.1, t)) * .8) - .0065, np.maximum(.90 - t, t - 1.12 + .02 * np.abs(np.sin(th * 5.5))) * F.L, .005)
        lo, hi = around([F.at(.9), F.at(1.13)], .10); add('lace' + s, lace, lo, hi, 330, Wt(**{fa: .7, 'Hand_' + s: .3}), cloth('white', k0=-.02), h=.005)
        K.fist(s, x, F, Wr, 'glove')
        T = Limb(Th + A([0, .02, 0]), Kn)
        def br(P, T=T): t, r, th = T(P); return (r - prof(t, [(-.25, .03), (-.12, .080), (.12, .106), (.35, .116), (.60, .108), (.88, .088), (1.02, .072), (1.10, 0)]) * (1 + .035 * np.sin(th * 7 + 2 * t))) * .8
        def brp(t, T=T, x=x): u, r, th = T(t['P']); k = value(t) - .06; c = tone(k + .04, 'black'); w = np.abs(((th - x * pi / 2 + pi) % (2 * pi)) - pi) * r; g = sst(.014, .010, np.abs(w)); return dark(mix(c, tone(k + .06, 'gold'), g), g, .4)
        lo, hi = around([T.at(-.25), T.at(1.1)], .15); add('breech' + s, br, lo, hi, 420, Wt(**{'Hips': lambda P, T=T: sst(.28, -.12, T(P)[0]), 'Thigh_' + s: lambda P, T=T: sst(-.12, .28, T(P)[0]) + .02, 'Shin_' + s: lambda P, T=T: .55 * sst(.85, 1.08, T(P)[0])}), brp, h=.007)
        # tall boots with deep turned-down tops
        Q = Limb(Kn, An); fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.14 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_)
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_
        def boot(P, Q=Q, fl=fl):
            t, r, th = Q(P); a = smax((r - prof(t, [(-.06, .080), (.1, .080), (.34, .079), (.70, .062), (1.0, .060), (1.1, .06)]) * (1 + .055 * np.abs(np.sin(t * 15 + .9 * np.cos(th))) ** .7 * sst(.35, .7, t))) * .8, np.maximum(-.06 - t, t - 1.08) * Q.L, .01); u, y, z = fl(P); w = prof(z, [(-.075, .042), (0, .050), (.10, .056), (.17, .054), (.235, .036)]); hg = prof(z, [(-.08, .115), (0, .125), (.08, .095), (.16, .066), (.24, .042)]); X = np.stack([u / w, np.maximum(y - .015, -.02) / hg, (z - .078) / .165], 1); b = (np.sum(np.abs(X) ** 2.8, 1) ** (1 / 2.8) - 1) * .05
            d = blend(.025, a, b); sole = smax(b - .008, np.maximum(y - .030, -y), .004); heel = rbox(np.stack([u, y, z], 1), (0, .020, -.040), (.040, .022, .034), .010); d = smax(np.minimum(np.minimum(d, sole), heel), -np.maximum(np.abs(z - .012) - .020, y - .018), .006)
            st_ = smax(np.abs(d) - .009, np.maximum(np.abs(z - .035 + .5 * (y - .10)) - .017, y - .150), .004); fly = smax(ell(np.stack([u, y, z], 1), (0, .118, .062), (.052, .012, .042), None), -9 + 0 * u, .001); return smax(np.minimum(d, np.minimum(st_, fly)), -y, .005)
        def bootp(t, fl=fl): u, y, z = fl(t['P']); k = value(t) + .0; c = tone(k, 'leather') * [.86, .80, .82]; g = (np.abs(z - .035 + .5 * (y - .10)) < .0175) * (y < .20) * (y > .03); c = mix(c, tone(k - .06, 'glove'), g); f = np.hypot(u / .052, (z - .062) / .042) < 1.0; c = mix(c, tone(k + .02, 'leather'), f * (y > .10) * (y < .14)); c = mix(c, gold(t), (np.hypot(u, z - .062) < .012) * (y > .12)); return mix(c, tone(k - .06, 'black'), sst(.032, .028, y))
        lo, hi = around([Q.at(-.1), fo - tu_ * .09, fo + tu_ * .25], .10); lo[1] = -.02; add('boot' + s, boot, lo, hi, 900, Wt(**{'Shin_' + s: lambda P, Q=Q: sst(1.08, .86, Q(P)[0]) + .001, 'Foot_' + s: lambda P, Q=Q: sst(.86, 1.08, Q(P)[0])}), bootp, h=.0058, stuff=dict(black='leather'))
        def top(P, Q=Q): t, r, th = Q(P); f = .008 * np.sin(th * 5 + 1); R = prof(t, [(-.12, .128), (-.04, .134), (.10, .120), (.26, .100), (.34, .088)]) + f; a = smax(np.abs((r - R) * .85) - .010 - .004 * np.exp(-((t + .10) / .03) ** 2), np.maximum(-.115 - .03 * np.cos(th) - t, t - .30 - .025 * np.cos(th * 2)) * Q.L, .010); return a
        def topp(t, Q=Q): u, r, th = Q(t['P']); k = value(t) + .02; c = tone(k, 'leather'); e = sst(.262, .27, u - .025 * np.cos(th * 2)); st1 = (np.abs(u - .235 - .025 * np.cos(th * 2)) < .006) * (np.sin(th * 48) > -.2); c = mix(c, tone(k + .22, 'leather'), st1 * .8); return dark(mix(c, tone(k + .06, 'gold'), e), e, .3)
        lo, hi = around([Q.at(-.15), Q.at(.35)], .16); add('boottop' + s, top, lo, hi, 560, Wt(**{'Shin_' + s: 1}), topp, h=.006)
    # ------------------------------------------------------------ the musket: +Y toward the muzzle, +X up. The right hand holds it at 0, the left at .46
    hb = Wt(Weapon=1); sx = lambda P: (P[:, 0], P[:, 1], P[:, 2])
    def stock(P):
        X, Y, Z = sx(P); ax_ = prof(Y, [(-.40, -.092), (-.30, -.080), (-.12, -.034), (0, -.010), (.12, 0), (1., 0)]); hx = prof(Y, [(-.40, .070), (-.34, .066), (-.18, .042), (-.02, .025), (.05, .026), (.14, .036), (.26, .032), (.34, .028), (1.02, .024)]); hz = prof(Y, [(-.40, .027), (-.2, .026), (0, .022), (.12, .030), (.26, .029), (.36, .025), (1.02, .021)]); q = np.hypot((X - ax_) / hx, Z / hz); d = (q - 1) * np.minimum(hx, hz) * .9
        d = smax(d, np.maximum(-.395 - Y - .05 * (X + .09) ** 2 * 20 * 0, Y - 1.03), .010); return np.minimum(blend(.012, d, smax(np.hypot(X + .150, Y + .335) - .030, np.abs(Z) - .023, .006)), smax(np.abs(np.hypot(X + .150, Y + .335) - .019) - .005, np.abs(Z) - .028, .003))
    def stockp(t):
        X, Y, Z = sx(t['P']); k = value(t) + .04 + .04 * np.sin(Y * 60 + X * 90 + 3 * np.sin(Y * 14)); c = tone(k, 'wood'); s_ = np.abs(Z) > .012; w = np.full(len(k), 9.)
        for cx, cy, r0, tn, a0, f in ((-.085, -.250, .040, 1.6, 0, 1), (-.060, -.150, .024, 1.4, 2, -1), (-.105, -.330, .020, 1.2, 1, -1)): r = np.hypot(X - cx, Y - cy); an = (np.arctan2(X - cx, Y - cy) * f - a0) / (2 * pi); w = np.minimum(w, np.where(r < r0, np.abs(((r / r0 * tn - an + .5) % 1) - .5) / tn * r0, 9))
        w = np.minimum(w, np.where((Y > .36) & (Y < 1.), np.abs(X - .010 * np.sin(Y * 40)), 9)); c = mix(c, tone(k + .22, 'gold'), s_ * sst(.0036, .0018, w)); b = np.hypot(X + .150, Y + .335); c = mix(c, tone(k + .18, 'white'), s_ * sst(.013, .011, b)); pb = np.hypot(((Y / .11) % 1 - .5) * .11, X - .0) ; c = mix(c, tone(k + .24, 'white'), s_ * (Y > .42) * sst(.0075, .006, pb)); return mix(c, gold(t), np.maximum(Y < -.372, np.maximum(Y > .985, np.maximum(np.abs(Y - .36) < .010, np.abs(Y - .68) < .012))))
    add('stock', stock, (-.20, -.42, -.05), (.06, 1.05, .05), 900, hb, stockp, h=(.0045, .0065, .0042), group=1, res=1.2, stuff={'white': 'bone'})
    def barrel(P):
        X, Y, Z = P[:, 0] - .030, P[:, 1], P[:, 2]; r, th = np.hypot(X, Z), np.arctan2(X, Z); R = prof(Y, [(.10, .026), (.45, .0235), (.52, .0215), (1.40, .0185), (1.46, .0215), (1.52, .0305), (1.545, .0310)]) * np.where(Y < .5, poly(th, 8, 1.), 1.); b = .004 * sum(np.exp(-((Y - c) / .010) ** 4) for c in (.50, .985, 1.12, 1.40)); d = smax((r - R - b) * .9, np.maximum(.10 - Y, Y - 1.545), .004); d = smax(d, -np.maximum(r - .0135, 1.44 - Y), .003); return np.minimum(d, rbox(P, (.062, 1.44, 0), (.010, .016, .0045), .003))
    def barp(t): Y = t['P'][:, 1]; r = np.hypot(t['P'][:, 0] - .030, t['P'][:, 2]); c = metal('steel', k0=-.06)(t); g = np.maximum(Y > 1.455, np.max([np.abs(Y - c_) < .012 for c_ in (.50, .985, 1.12, 1.40)], 0)); c = mix(c, gold(t), g); return mix(c, A([.05, .03, .08]), (r < .0145) * (Y > 1.40))
    add('barrel', barrel, (-.02, .07, -.05), (.09, 1.57, .05), 900, hb, barp, h=(.0042, .0075, .0042), group=1, res=1.1)
    def lock(P):
        Z = P[:, 2]; q = np.stack([P[:, 0], P[:, 1], Z], 1); d = smax(np.hypot((P[:, 0] + .002) / .022, (P[:, 1] - .15) / .092) * .022 - .022, np.abs(Z + .030) - .006, .003); d = np.minimum(d, blend(.006, cap(q, (.0, .095, -.040), (.038, .070, -.040), .0085, .0065), cap(q, (.038, .070, -.040), (.066, .098, -.036), .0065, .0085), cap(q, (.066, .098, -.036), (.058, .124, -.036), .009, .0075)))
        d = np.minimum(d, rbox(q, (.046, .172, -.034), (.026, .008, .013), .004)); d = np.minimum(d, rbox(q, (.018, .158, -.036), (.008, .020, .012), .004)); g = curve([(-.024, .03, 0), (-.058, .06, 0), (-.060, .12, 0), (-.034, .17, 0)], 12); T, O, D = along(q, g); d = np.minimum(d, np.sqrt((O * O).sum(1)) - .0055); return np.minimum(d, cap(q, (-.024, .09, 0), (-.048, .082, 0), .004))
    add('lock', lock, (-.08, .0, -.06), (.09, .27, .02), 620, hb, lambda t: mix(metal('steel')(t), gold(t), (t['P'][:, 0] < -.028) | (np.hypot(t['P'][:, 0] - .062, t['P'][:, 1] - .108) < .017)), h=.004, group=1)
    return K

def turnm(y, p, r):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_euler('YXZ', [y, p, r]).as_matrix()
if __name__ == '__main__': finish('Jacques', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
