"""Augustine as a cuirassier of the 1620s, the heavy horse that made up the last armored regiments of Europe. Three-quarter armor, black from the forge with gilt edges and
rivets: a peascod breastplate, laminated tassets that run from the waist to the knee, tall boots below them, and a burgonet with a face for a visor, like the ones
from Savoy that were called death's heads. A red sash tells friend from foe. His beard comes out from under the mask, and the halberd stays."""
from outfit import *
RAMPS['black steel'] = ['05060c', '12141f', '232838', '39415a', '5b6784', '9aa6c0', 'e8eefa']; MATERIAL['black steel'] = 'steel'

def build():
    K = dress('augustine', ['doublet', 'skirt', 'belt', 'buckle', 'purse', 'sword', 'guard', 'brim*', 'crown', 'band', 'knot', 'puff*', 'tie*', 'sleeve*', 'cuff*', 'breech*', 'garter*', 'calf*', 'shoe*', 'seat']); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    dye(K, ['gorget'], steel='black steel'); dye(K, ['plume*'], blue='crimson', yellow='jet', red='crimson')
    bs = K.metal('black steel', k0=-.06); gold = K.metal('gold'); wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    def plates(rim, studs=None):
        "black plate with gilt rims and rivets. rim(t): 1 on a rim. studs(t): how far from a rivet"
        def f(t):
            c = bs(t); k = value(t); e = np.clip(rim(t), 0, 1); c = dark(mix(c, tone(k + .10, 'gold'), e), e, .4)
            if studs: c = mix(c, tone(k + .14, 'gold'), sst(.0095, .0070, studs(t)))
            return c
        return f
    lam = lambda v, n: np.clip(v * n, 0, n - .001) % 1   # where on its own plate each spot is, 0 at the top
    # ------------------------------------------------------------ breast and back
    bp = [(1.03 + dy, .168), (1.06 + dy, .160), (1.13 + dy, .182), (1.25 + dy, .238), (1.36 + dy, .262), (1.45 + dy, .240), (1.53 + dy, .168), (1.57 + dy, .125)]
    def R(th, y): return prof(y, bp) + .050 * np.exp(-(th / .50) ** 2) * sst(1.035 + dy, 1.13 + dy, y) * sst(1.44 + dy, 1.20 + dy, y) + .010 * np.exp(-(th / .06) ** 2) * sst(1.07 + dy, 1.16 + dy, y)
    def cuirass(P): th, r = sec(P); y = P[:, 1]; lip = .009 * np.exp(-((y - 1.045 - dy) / .011) ** 2); return smax((r - R(th, y) - lip) * .74, np.maximum(y - 1.56 - dy, 1.03 + dy - y), .012)
    def crim(t):
        th, r = sec(t['P']); y = t['P'][:, 1]; f = np.abs(th) < 1.5; w = np.abs(np.abs(th) - .62 * prof(y, [(1.05 + dy, .55), (1.3 + dy, 1.), (1.5 + dy, 1.05)])) * r; return np.maximum(sst(1.060 + dy, 1.056 + dy, y), f * np.maximum(sst(.0165, .0145, w) * sst(.0075, .0095, w), sst(.0040, .0020, w)))
    def stu(t): th, r = sec(t['P']); y = t['P'][:, 1]; a = ((th * 14 / (2 * pi)) % 1 - .5) * 2 * pi / 14 * .17; return np.hypot(a, y - 1.078 - dy)
    add('cuirass', cuirass, (-.32, 1.0 + dy, -.28), (.32, 1.59 + dy, .32), 1100, wT, plates(crim, stu), h=.006)
    # ------------------------------------------------------------ the skirt of plates all round, and the breeches that show under it
    fy, fl, FN = 1.055 + dy, .235, 4
    def fv(P): th, r = sec(P); return th, r, (fy - P[:, 1]) / fl
    def fauld(P): th, r, v = fv(P); return smax(np.abs((r - .172 - .138 * np.clip(v, 0, 1.1) ** .70 - .013 * lam(v, FN)) * .75) - .009, np.maximum(-v, v - 1 + .10 * np.exp(-(th / .5) ** 2)) * fl, .006)
    hipw = Wt(Hips=lambda P: 1 - .5 * sst(.3, 1., fv(P)[2]) * sst(.03, .10, np.abs(P[:, 0])), Thigh_L=lambda P: .5 * sst(.3, 1., fv(P)[2]) * sst(.03, .10, P[:, 0]), Thigh_R=lambda P: .5 * sst(.3, 1., fv(P)[2]) * sst(.03, .10, -P[:, 0]))
    def frim(t): th, r, v = fv(t['P']); return sst(.80, .88, lam(v, FN)) * (v < 1.05)
    def fstu(t): th, r, v = fv(t['P']); a = ((th * 10 / (2 * pi)) % 1 - .5) * 2 * pi / 10 * r; return np.hypot(a, (lam(v, FN) - .42) * fl / FN)
    add('fauld', fauld, (-.36, .78 + dy, -.33), (.36, 1.08 + dy, .33), 1100, hipw, plates(frim, fstu), h=.0058)
    add('seat', lambda P: ell(P, J['hips'] + A([0, -.035, 0]), (.180, .13, .145)), (-.22, .78 + dy, -.18), (.22, 1.08 + dy, .18), 120, Wt(Hips=1), K.cloth('crimson'), h=.009)
    # ------------------------------------------------------------ a sash from the right shoulder to the left hip, tied in a bow there
    def on(th, y, out=.016): r = max(R(A([th]), A([y]))[0], prof(A([y]), [(1.36 + dy, .0), (1.38 + dy, .272), (1.44 + dy, .276), (1.49 + dy, .236), (1.545 + dy, .160), (1.60 + dy, .12)])[0]) + out; return A([r * np.sin(th), y, r * .8 * np.cos(th)])
    SA = curve([on(-1.35, 1.545 + dy, .02), on(-.95, 1.47 + dy), on(-.52, 1.375 + dy, .022), on(-.05, 1.255 + dy, .020), on(.55, 1.15 + dy), on(1.15, 1.075 + dy), on(1.75, 1.05 + dy, .018), on(2.3, 1.10 + dy), on(2.8, 1.21 + dy), on(3.3, 1.33 + dy), on(3.85, 1.44 + dy), on(4.45, 1.53 + dy, .02), on(-1.35 + 2 * pi, 1.545 + dy, .02)], 70)
    rad = lambda P: nrm(P * [1, .25, 1] - [0, .25 * 1.2, 0])
    def sash(P): d, T, s = strip(P, SA, rad, .047, .010); return d * .9 + .0035 * np.sin(s * 210 + 2.5 * np.sin(T * 40)) * sst(.05, .03, np.abs(s))
    lo, hi = around(SA, .07); add('sash', sash, lo, hi, 900, wT, lambda t: mix(K.cloth('crimson', k0=.04)(t), tone(value(t) + .10, 'gold'), sst(.0385, .0405, np.abs(strip(t['P'], SA, rad, .047, .01)[2]))), h=.0058, res=1.1, stuff={'crimson': 'damask'})
    kn = on(1.32, 1.055 + dy, .034); out = nrm(kn * [1, 0, 1])
    def knot(P):
        d = ell(P, kn, (.030, .030, .030)); u = nrm(np.cross(A([0, 1., 0]), out))
        for sg in (1, -1): d = np.minimum(d, ring(P, kn + u * sg * .050 + A([0, -.012, 0]), nrm(out * .5 + A([0, .75, 0]) + u * .3 * sg), .034, .0125, 1.5))
        for sg, L in ((1, .30), (-.55, .24)):
            T, O, D = along(P, curve([kn, kn + u * sg * .03 + out * .045 + A([0, -L * .35, 0]), kn + u * sg * .05 + out * .060 + A([0, -L * .7, 0]), kn + u * sg * .055 + out * .050 + A([0, -L, 0])], 12)); w = O @ u; o = np.sqrt(np.maximum((O * O).sum(1) - w * w, 0)); d = np.minimum(d, smax(np.abs(w + .004 * np.sin(T * 9)) - .016 - .026 * T, o - .0065, .004))
        return d
    lo, hi = around([kn, kn + out * .05 + [0, -.30, 0]], .09); add('sashknot', knot, lo, hi, 700, Wt(Hips=.8, Thigh_L=.2), lambda t: mix(K.cloth('crimson', k0=.05)(t), tone(value(t) + .12, 'gold'), sst(kn[1] - .215, kn[1] - .222, t['P'][:, 1])), h=.005, stuff={'crimson': 'damask'})
    # ------------------------------------------------------------ the helmet, a mask with holes for the eyes, and plates down the neck
    def hq(P): q = (P - HC) / hk; return q, np.arctan2(q[:, 0], q[:, 2] + .01), q[:, 1]
    def helm(P):
        q, an, y = hq(P); a = np.abs(an); r = np.hypot(q[:, 0], q[:, 2] + .01); d = np.abs(ell(q, (0, .012, -.010), (.147, .176, .158))) - .0085; d = smax(d, np.maximum(-.085 - y, .052 - y - 9 * (a > .95)), .006)   # the bowl, open in front
        cheek = smax(np.abs(r - prof(y, [(-.17, .128), (-.10, .134), (0, .150), (.03, .155)])) - .0085, np.maximum(y - .03, np.maximum(-.150 + .035 * sst(1.7, .95, a) - y, (.86 - a) * .15)), .006); d = np.minimum(d, cheek)
        comb = smax(np.hypot(q[:, 1] - .012, q[:, 2] + .010) - .205 + .012 * np.abs(q[:, 2] + .01) / .1, np.maximum(np.abs(q[:, 0]) - .010, np.maximum(-.02 - y, .04 - y)), .006); d = blend(.012, d, comb)
        return np.minimum(d, smax(np.abs(r - .156) - .006, np.abs(y - .050) - .010, .003)) * hk   # a band where the bowl ends
    def peak(P): q, an, y = hq(P); r = np.hypot(q[:, 0], q[:, 2] + .01); v = (r - .145) / .085; return smax(np.abs(y - .062 + .030 * np.clip(v, 0, 1.3) ** 1.6 + .022 * np.clip(np.abs(an) / 1.1, 0, 1.2) ** 2) - .0065 - .004 * np.exp(-((v - .92 + .3 * (np.abs(an) / 1.15) ** 2) / .08) ** 2), np.maximum(.135 - r, np.maximum(v - 1 + .34 * (np.abs(an) / 1.15) ** 2, (np.abs(an) - 1.22) * 1.2) * .085), .005) * hk
    def mask(P):
        q, an, y = hq(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = np.abs(ell(X, (0, -.01, 0), (.130, .165, .158))) - .0075; d = smax(d, np.maximum(y - .058, np.maximum(-.050 - .30 * np.maximum(X[:, 0] - .035, 0) - y, .02 - q[:, 2])), .006)
        d = blend(.014, d, cap(X, (0, .030, .160), (0, -.036, .182), .012, .019)); d = blend(.012, d, cap(X, (.010, .026, .166), (.092, .050, .124), .0145, .009)); E = X - [.044, .007, .15]; E = np.stack([E[:, 0], E[:, 1] - .42 * E[:, 0], E[:, 2]], 1); d = smax(d, -ell(E, (0, 0, 0), (.030, .0125, .06)), .005); d = smax(d, -smax(np.abs(np.abs(X[:, 0] - .060) - .008) - .0026, np.abs(y + .030) - .011, .002), .003)
        return d * hk
    def neck(P): q, an, y = hq(P); v = (-.095 - y) / .115; r = np.hypot(q[:, 0], q[:, 2] + .01); return smax(np.abs(r - .142 - .055 * np.clip(v, 0, 1.1) ** 1.4 - .010 * lam(v, 3)) * .8 - .008, np.maximum(np.maximum(-v, v - 1) * .115, (1.25 - np.abs(an)) * .15), .005) * hk
    wH = Wt(Head=1); band = lambda t: (lambda q, an, y: np.maximum(sst(.012, .010, np.abs(y - .050)) * (np.hypot(q[:, 0], q[:, 2] + .01) > .150), np.maximum(sst(.190, .194, np.hypot(y - .012, q[:, 2] + .01) + .012 * np.abs(q[:, 2] + .01) / .1) * (np.abs(q[:, 0]) < .014), np.maximum(sst(-.138, -.141, y), sst(.895, .875, np.abs(an)) * (y < .03)))))(*hq(t['P']))
    hst = lambda t: (lambda q, an, y: np.hypot(((an * 9 / pi) % 1 - .5) * pi / 9 * .15, y - .078))(*hq(t['P']))
    add('helm', helm, H(-.20, -.19, -.24), H(.20, .24, .20), 1500, wH, plates(band, hst), h=.0048, res=1.35)
    add('peak', peak, H(-.24, -.02, -.02), H(.24, .11, .26), 380, wH, plates(lambda t: (lambda q, an, y: sst(.80, .84, (np.hypot(q[:, 0], q[:, 2] + .01) - .145) / .085 + .3 * (np.abs(an) / 1.15) ** 2))(*hq(t['P']))), h=.0048, res=1.2)
    add('mask', mask, H(-.16, -.10, .0), H(.16, .09, .22), 950, wH, plates(lambda t: (lambda q, an, y: np.maximum(sst(.0030, .0018, np.abs(y - .039 - .30 * (np.abs(q[:, 0]) - .044))) * (np.abs(q[:, 0]) > .012) * (np.abs(q[:, 0]) < .1), sst(-.036, -.040, y + .30 * np.maximum(np.abs(q[:, 0]) - .035, 0)) * (np.abs(q[:, 0]) > .02)))(*hq(t['P']))), h=.0040, res=1.7)
    add('neckplates', neck, H(-.25, -.24, -.26), H(.25, -.07, .12), 520, Wt(Head=lambda P: sst(-.22, -.10, (P - HC)[:, 1] / hk) + .15, Neck=lambda P: sst(-.10, -.22, (P - HC)[:, 1] / hk)), plates(lambda t: sst(.74, .86, lam((-.095 - hq(t['P'])[2]) / .115, 3))), h=.005)
    def ros(P): q, an, y = hq(P); X = np.abs(q[:, 0]) - .158; r = np.hypot(q[:, 1] + .012, q[:, 2] + .01); a = np.arctan2(q[:, 1] + .012, q[:, 2] + .01); return smax(r - .030 - .004 * np.cos(a * 8), np.abs(X) - .009 + .10 * r - .008 * np.exp(-(r / .010) ** 2), .004) * hk
    add('rosettes', ros, H(-.19, -.06, -.06), H(.19, .04, .04), 360, wH, gold, h=.0042); tube_ = curve([H(0, .135, -.135), H(0, .215, -.165)], 6); add('plumeholder', lambda P: smax(cap(P, tube_[0], tube_[-1], .024 * hk, .034 * hk), -cap(P, tube_[-1], tube_[-1] * 2 - tube_[0], .024 * hk, .03 * hk), .004), *around(tube_, .05), 220, wH, gold, h=.0048)
    # ------------------------------------------------------------ arms and legs
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr); wua = {ua: lambda P, U=U, F=F: sst(.12, -.12, F(P)[0]) * sst(-.5, .05, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.12, .12, F(P)[0]), 'Chest': lambda P, U=U: .8 * sst(.05, -.5, U(P)[0])}
        PN = 5
        def paul(P, U=U): t, r, th = U(P); v = (t + .52) / 1.0; R_ = prof(t, [(-.56, .0), (-.50, .070), (-.36, .128), (-.10, .164), (.16, .160), (.48, .128)]); return smax(np.abs((r - R_ - .013 * lam(v, PN)) * .62) - .009, np.maximum(-.54 - t, t - .48) * U.L, .006)
        lo, hi = around([U.at(-.5), U.at(.5)], .20); add('pauldron' + s, paul, lo, hi, 1100, Wt(**{ua: lambda P, U=U: sst(-.55, .0, U(P)[0]) + .05, 'Chest': lambda P, U=U: .9 * sst(.0, -.55, U(P)[0])}), plates(lambda t, U=U: sst(.78, .87, lam((U(t['P'])[0] + .52), PN)) * (U(t['P'])[1] > .05), lambda t, U=U: np.hypot(((U(t['P'])[2] * 4 / pi) % 1 - .5) * pi / 4 * .15, (lam(U(t['P'])[0] + .52, PN) - .40) * U.L / PN)), h=.0058)
        def slv(P, U=U, F=F): t, r, th = U(P); a = smax((r - prof(t, [(.1, .08), (.4, .082), (.75, .078), (1.1, .066)]) * (1 + .05 * np.sin(t * 24 + 2 * np.sin(th)))) * .8, np.maximum(.1 - t, t - 1.1) * U.L, .02); t, r, th = F(P); return blend(.03, a, smax((r - .066) * .8, np.maximum(-.15 - t, t - .35) * F.L, .02))
        lo, hi = around([U.at(.1), El, F.at(.35)], .11); add('sleeves' + s, slv, lo, hi, 340, Wt(**wua), K.cloth('crimson', k0=-.02), h=.0062)
        oc = nrm(A([x * .9, -.05, -.25]))
        def cowter(P, U=U, F=F, El=El, oc=oc): d = np.abs(ell(P, El + oc * .006, (.083, .083, .083))) - .009; q = P - El; d = smax(d, -(q @ oc) - .030, .006); w = El + oc * .070; z = (P - w) @ oc; rr = np.linalg.norm(P - w - z[:, None] * oc, axis=1); d = np.minimum(d, smax(rr - .066, np.abs(z - .25 * rr + .008) - .007, .004)); return np.minimum(d, ell(P, w + oc * .012, (.018, .018, .018)))
        add('couter' + s, cowter, El - .15, El + .15, 420, Wt(**{ua: .45, fa: .55}), plates(lambda t, El=El, oc=oc: (lambda q: np.maximum(sst(.054, .058, np.linalg.norm(q - (q @ oc)[:, None] * oc, axis=1)) * (q @ oc > .035), (np.linalg.norm(q - oc * .082, axis=1) < .020)))(t['P'] - El)), h=.005)
        def vamb(P, F=F): t, r, th = F(P); return smax(np.abs((r - prof(t, [(.10, .080), (.25, .079), (.5, .072), (.7, .066)]) - .008 * np.exp(-((t - .13) / .03) ** 2)) * .85) - .008, np.maximum(.10 - t, t - .70) * F.L, .005)
        lo, hi = around([F.at(.1), F.at(.7)], .11); add('vambrace' + s, vamb, lo, hi, 300, Wt(**{fa: 1}), plates(lambda t, F=F: sst(.165, .150, F(t['P'])[0])), h=.0055)
        def gau(P, F=F): t, r, th = F(P); e = .52 + .03 * np.cos(2 * th); return smax(np.abs((r - prof(t, [(.50, .112), (.66, .096), (.92, .070), (1.03, .072)]) - .006 * np.exp(-((t - e - .03) / .02) ** 2)) * .85) - .009, np.maximum(e - t, t - 1.03) * F.L, .006)
        lo, hi = around([F.at(.5), F.at(1.03)], .15); add('gauntlet' + s, gau, lo, hi, 420, Wt(**{fa: 1}), plates(lambda t, F=F: np.maximum(sst(.60, .585, F(t['P'])[0] - .03 * np.cos(2 * F(t['P'])[2])), sst(.985, .995, F(t['P'])[0])), lambda t, F=F: np.hypot(((F(t['P'])[2] * 4 / pi) % 1 - .5) * pi / 4 * .09, (F(t['P'])[0] - .67) * F.L)), h=.0052)
        at, T = leg(K, x); TN = 6
        def brc(P, T=T): t, r, th = T(P); return smax((r - prof(t, [(-.10, .03), (.02, .105), (.2, .138), (.6, .128), (.9, .108), (1.05, .090)]) * (1 + .035 * np.sin(th * 7 + 2 * t))) * .8, np.maximum(-.08 - t, t - 1.05) * T.L, .02)
        lo, hi = around([T.at(-.3), T.at(1.05)], .18); add('breeches' + s, brc, lo, hi, 420, Wt(**{'Hips': lambda P, T=T: sst(.28, -.12, T(P)[0]), 'Thigh_' + s: lambda P, T=T: sst(-.12, .28, T(P)[0]) * sst(1.1, .9, T(P)[0]) + .02, 'Shin_' + s: lambda P, T=T: sst(.9, 1.1, T(P)[0])}), K.cloth('crimson', k0=-.06), h=.0065)
        def tass(P, at=at, T=T):
            t, r, a = at(P); v = (t - .14) / .82; w = np.abs(a - .55) - (1.62 - .30 * v); return smax(np.abs((r - prof(t, [(.10, .150), (.3, .164), (.7, .150), (.97, .126)]) - .012 * lam(v, TN) - .006 * np.exp(-((a - .25) / .10) ** 2)) * .75) - .0085, np.maximum(np.maximum(-v, v - 1 + .06 * np.clip(np.abs(a - .55) / 1.3, 0, 1) ** 3) * T.L, w * .13), .006)
        lo, hi = around([T.at(.1), T.at(.98)], .20); add('tasset' + s, tass, lo, hi, 1300, Wt(**{'Hips': lambda P, T=T: .8 * sst(.25, -.05, T(P)[0]), 'Thigh_' + s: lambda P, T=T: sst(-.05, .25, T(P)[0]) + .2}), plates(lambda t, at=at: (lambda u, r, a: np.maximum(sst(.78, .88, lam((u - .14) / .82, TN)), sst(-.085, -.06, np.abs(a - .55) - (1.62 - .30 * (u - .14) / .82))) * (r > .1))(*at(t['P'])), lambda t, at=at, T=T: (lambda u, r, a: np.hypot((np.abs(a - .55) - 1.28 + .26 * u) * .15, (lam((u - .14) / .82, TN) - .40) * T.L / TN))(*at(t['P']))), h=.0058)
        Kn = J['knee'] * m
        def pol(P, Kn=Kn, x=x): d = np.abs(ell(P, Kn + [0, .005, .012], (.108, .100, .108))) - .009; d = smax(d, .012 - (P - Kn)[:, 2] - .030, .006); d = blend(.008, d, cap(P, Kn + [0, .075, .088], Kn + [0, -.060, .100], .010, .010)); w = Kn + A([x * .112, .0, .010]); q = P - w; rr = np.hypot(q[:, 1], q[:, 2] * .85); return np.minimum(d, smax(rr - .058, np.abs(q[:, 0] * x - .22 * rr) - .007, .004))
        add('poleyn' + s, pol, Kn - .19, Kn + .19, 520, Wt(**{'Thigh_' + s: .5, 'Shin_' + s: .5}), plates(lambda t, Kn=Kn, x=x: (lambda q: np.maximum(sst(.046, .050, np.hypot(q[:, 1], q[:, 2] * .85 - .0085)) * (q[:, 0] * x > .105), sst(-.074, -.079, q[:, 1]) + sst(.082, .087, q[:, 1])))(t['P'] - Kn)), h=.0055)
        boot(K, s, x, 'jet', top=.10, wide=.098, trim='gold', spur='gold')
    rapier(K, 'broadsword', (.262, 1.010 + dy, .100), (.430, .470 + dy, -.480), Wt(Hips=.6, Thigh_L=.4), metal='gold', tris=760); return K
