"""Swan as the Swan Knight of the old romances, who comes down the river in a boat drawn by a swan. His armor is of the years his people fought in, about 1430: a white harness,
which means bare polished steel, with a round breastplate, a skirt of hoops and a mail collar under a bascinet. Knights of Bohemia and Germany wore crests of leather, wood and
real feathers on their helmets, and a swan with lifted wings was a favorite. A mantle of swan feathers goes over the mail. He keeps the flail, because he knows how to use it."""
from outfit import *
RAMPS['swan white'] = ['34406e', '7080ae', 'a9b6d6', 'd6dff0', 'f0f5fc', 'ffffff', 'ffffff']; RAMPS['white harness'] = ['171c34', '3c486a', '6f7f9e', 'a5b2c8', 'd2dae6', 'f4f7fb', 'ffffff']; RAMPS['river'] = ['0a1038', '14246e', '1c42a6', '2a6cd0', '5a9cec', 'a2cdfa', 'e4f2ff']
MATERIAL.update({'swan white': 'feather', 'white harness': 'steel', 'river': 'linen'})

def build():
    K = dress('swan', ['hat', 'rivets', 'belt', 'buckle', 'strap', 'bag', 'boot*', 'straps?']); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py
    dye(K, ['coat', 'sleeve*'], straw2='river', hide3='gilt'); dye(K, ['hose*'], plum='river'); dye(K, ['hand*'], weather='cream'); dye(K, ['board'], red='white harness'); dye(K, ['rim'], steel='gold'); dye(K, ['mail'], hide3='gilt'); dye(K, ['falchion'], black='river', hide3='gilt')
    st = K.metal('white harness', k0=.0); gold = K.metal('gold'); cowl, jack, dr = inner(K, 'mail', 'cowl'), inner(K, 'coat', 'jack'), inner(K, 'dags', 'dr'); onarm = pick(K, ['dags'])[0]['w']; onskirt = pick(K, ['coat'])[0]['w']; drop(K, ['dags']); slim(K, ['hose*'], .010)
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    def plates(rim, studs=None):
        def f(t):
            c = st(t); k = value(t); e = np.clip(rim(t), 0, 1); c = dark(mix(c, tone(k + .08, 'gold'), e), e, .4)
            return mix(c, tone(k + .14, 'gold'), sst(.0095, .0070, studs(t))) if studs else c
        return f
    lam = lambda v, n: np.clip(v * n, 0, n - .001) % 1
    # ------------------------------------------------------------ the breastplate, round like a barrel, and a skirt of hoops
    bp = [(1.03, .214), (1.06, .206), (1.13, .226), (1.24, .268), (1.35, .288), (1.44, .268), (1.50, .20)]
    def R(th, y): return prof(y - dy, bp) + .034 * np.exp(-(th / .75) ** 2) * sst(1.05 + dy, 1.16 + dy, y) * sst(1.44 + dy, 1.28 + dy, y)
    def cuirass(P): th, r = sec(P); y = P[:, 1]; rid = .006 * np.exp(-(np.abs(np.abs(th) - .55 * prof(y - dy, [(1.05, .35), (1.3, 1.), (1.5, 1.5)])) * r / .010) ** 2) * (np.abs(th) < 1.4); d = np.abs((r - R(th, y) - rid - .009 * np.exp(-((y - 1.05 - dy) / .012) ** 2)) * .74) - .010; return smax(d, np.maximum(y - 1.47 - dy, 1.035 + dy - y), .008)
    def crim(t): th, r = sec(t['P']); y = t['P'][:, 1]; w = np.abs(np.abs(th) - .55 * prof(y - dy, [(1.05, .35), (1.3, 1.), (1.5, 1.5)])) * r; return np.maximum(sst(1.064 + dy, 1.060 + dy, y), sst(.0065, .0045, w) * (np.abs(th) < 1.4))
    add('cuirass', cuirass, (-.34, 1.01 + dy, -.30), (.34, 1.50 + dy, .34), 1100, wT, plates(crim), h=.006)
    FN, fy, fl = 4, 1.055 + dy, .225
    def fv(P): th, r = sec(P); return th, r, (fy - P[:, 1]) / fl
    def fauld(P): th, r, v = fv(P); return smax(np.abs((r - .218 - .120 * np.clip(v, 0, 1.1) ** .80 - .014 * lam(v, FN)) * .75) - .009, np.maximum(-v, v - 1 + .12 * np.exp(-(th / .30) ** 2)) * fl, .006)
    add('fauld', fauld, (-.40, .80 + dy, -.35), (.40, 1.08 + dy, .35), 1200, onskirt, plates(lambda t: (lambda th, r, v: sst(.80, .88, lam(v, FN)))(*fv(t['P'])), lambda t: (lambda th, r, v: np.hypot(((th * 9 / (2 * pi)) % 1 - .5) * 2 * pi / 9 * r, (lam(v, FN) - .42) * fl / FN))(*fv(t['P']))), h=.0060)
    def belt(P): th, r = sec(P); y = P[:, 1] - 1.000 - dy + .014 * np.cos(th); n = 16; u = ((th / (2 * pi) * n) % 1 - .5) * 2 * pi / n * .27; return np.maximum(np.abs((r - .272 + .4 * y) * .75) - .012, np.maximum(np.abs(u), np.abs(y)) - .0) , u, y, r
    def knightbelt(P): d, u, y, r = belt(P); k = smax(np.abs((r - .276 + .4 * y) * .75) - .012, np.hypot(u, y) - .043 + .003 * np.cos(np.arctan2(u, y) * 8), .006); k = np.minimum(k, smax(np.abs((r - .272 + .4 * y) * .75) - .011, np.abs(y) - .017, .005)); return blend(.004, k, np.sqrt(u * u + y * y + ((r - .288 + .4 * y) * .75) ** 2) - .018)
    add('knightbelt', knightbelt, (-.33, .93 + dy, -.29), (.33, 1.06 + dy, .29), 800, Wt(Hips=1), lambda t: (lambda d, u, y, r: mix(gold(t), tone(value(t) + .02, 'river'), sst(.0175, .0160, np.hypot(u, y))))(*belt(t['P'])), h=.0052, stuff={'river': 'ice'})
    # ------------------------------------------------------------ the mantle: two rows of swan feathers, each of them goes with the arm or with the chest
    def plume_(u, s=.47): return np.clip(1 - (np.abs(u) / s) ** 2.2, 0, 1) ** .62
    def rows(P): e, a, u, _ = dr(P); u2 = (a / (2 * pi) * 17) % 1 - .5; return e, a, u, 1.16 + .34 * plume_(u), u2, .98 + .25 * plume_(u2)
    def mantle(P):
        e, a, u, e1, u2, e2 = rows(P); b = blend(.02, cowl(P), jack(P) + .004 + 9 * (e < .9)); d1 = np.abs(b - .012 - .012 * sst(.95, 1.3, e) * (1 - (1.8 * u) ** 2)) - .0070; d1 = smax(d1, np.maximum(e - e1, .90 - e) * .20, .005); d2 = np.abs(b - .027 - .008 * (1 - (1.8 * u2) ** 2)) - .0075; d2 = smax(d2, np.maximum(e - e2, .80 - e) * .20, .005); return np.minimum(d1, d2)
    def mantlep(t):
        e, a, u, e1, u2, e2 = rows(t['P']); b = cowl(t['P']); top = e < e2 + .01; top &= np.minimum(b, jack(t['P'])) > .018; U, E1 = np.where(top, u2, u), np.where(top, e2, e1); k = value(t); br = np.sin((np.abs(U) * 1.1 + e * 1.5) * 120); c = tone(k + .04 + .05 * br, 'swan white'); c = mix(c, tone(k - .16, 'swan white'), .8 * sst(.018, .006, np.abs(U))); c = mix(c, tone(k - .20, 'swan white'), .7 * sst(.10, .0, e - np.where(top, .80, e2)) * ~top)
        return mix(c, c * [.72, .78, .92], .5 * sst(.06, .02, E1 - e) * sst(0, .02, E1 - e))
    add('mantle', mantle, (-.66, 1.10 + dy, -.50), (.66, 1.64 + dy, .50), 2700, onarm, mantlep, h=.0060, res=1.25)
    # ------------------------------------------------------------ the bascinet, and on it the swan
    def hq(P): q = (P - HC) / hk; return q, np.abs(q[:, 0]), q[:, 1], q[:, 2]
    def shell(q): return blend(.05, ell(q, (0, .012, -.012), (.156, .176, .172)), cap(q, (0, .10, -.055), (0, .215, -.085), .085, .012))
    def face_(q): X = np.abs(q[:, 0]); return smax(X - prof(q[:, 1], [(-.20, .092), (-.03, .096), (.05, .082), (.08, .060)]), q[:, 1] - .066, .02)
    def helm(P): q, X, y, z = hq(P); s = shell(q); f = np.where(z > 0, face_(q), 9.); d = np.abs(s + .002) - .0085; d = smax(d, np.maximum(-.108 - .05 * z - y, -f), .006); rimf = np.hypot(np.minimum(np.abs(f - .012), .1), s - .006) - .0115; return np.minimum(d, smax(rimf, -.112 - y, .004)) * hk
    def helmp(t): q, X, y, z = hq(t['P']); f = np.where(z > 0, face_(q), 9.); s = shell(q); k = value(t); e = np.maximum(sst(.026, .024, f), sst(-.088, -.092, y)); c = dark(mix(st(t), gold(t), e), e, .4); a = np.arctan2(q[:, 0], q[:, 2]); inn = s < -.004; return np.where(inn[:, None], tone(k - .2, 'hide3'), c)
    wH = Wt(Head=1); add('bascinet', helm, H(-.20, -.15, -.22), H(.20, .25, .20), 1250, wH, helmp, h=.0050, res=1.4)
    def tq(P): q, X, y, z = hq(P); a = np.arctan2(q[:, 0], q[:, 2] + .025); r = np.hypot(q[:, 0], (q[:, 2] + .025) * .94); return a, r, y - .095 - .10 * (-.025 - z) * .25
    def torse(P): a, r, y = tq(P); return (np.hypot(r - .146, y) - .025 * (1 - .16 * np.abs(np.cos(a * 7 + np.arctan2(y, r - .146) * .5)) ** 4)) * .85 * hk
    add('torse', torse, H(-.20, .04, -.22), H(.20, .15, .17), 620, wH, lambda t: (lambda a, r, y: np.where((np.sin((a * 7 + np.arctan2(y, r - .146) * .5)) * np.cos((a * 7 + np.arctan2(y, r - .146) * .5)) > 0)[:, None], tone(value(t), 'river'), tone(value(t) + .05, 'swan white')))(*tq(t['P'])), h=.0052, stuff={'swan white': 'linen', 'river': 'damask'})
    NK = curve([(0, .20, -.02), (0, .285, -.095), (0, .385, -.120), (0, .480, -.070), (0, .520, .010), (0, .505, .070)], 36)
    def bird(P):
        q = (P - HC) / hk; d = tube(q, NK, [(0, .060), (.18, .044), (.45, .030), (.8, .027), (1, .030)]); d = blend(.045, d, ell(q, (0, .190, -.030), (.092, .062, .118))); d = blend(.014, d, ell(q, (0, .500, .088), (.033, .032, .044))); bk = cap(q, (0, .490, .122), (0, .462, .190), .0185, .0085); bk = smax(bk, np.abs(q[:, 0]) - .016, .004); return np.minimum(blend(.006, d, bk), ell(q, (0, .510, .128), (.011, .012, .013))) * hk
    def birdp(t):
        q = (t['P'] - HC) / hk; k = value(t); T, O, D = along(q, NK); a = np.arctan2(q[:, 0], q[:, 2] + .03); sc = (T * 20) ; u = np.hypot(((a * 7 / pi + .5 * (np.floor(sc) % 2)) % 1 - .5) * 1., (sc % 1 - .2)); c = tone(k + .03 - .10 * sst(.42, .60, u) * (q[:, 1] < .42), 'swan white'); be = q[:, 1] * .38 + q[:, 2] * .92; b = sst(.300, .304, be); c = mix(c, tone(k + .05, 'straw') * [1.06, .66, .30], b)
        bl = np.maximum(sst(.016, .013, np.linalg.norm(q - [0, .510, .130], axis=1)), sst(.008, .004, np.abs(be - .299)) * (q[:, 1] > .45)); ey = np.hypot(q[:, 1] - .508, q[:, 2] - .098); bl = np.maximum(bl, sst(.0095, .0080, ey) * (q[:, 1] > .45)); c = mix(c, A([.025, .02, .045]), bl); return mix(c, A([1, 1, 1.]), sst(.0032, .0020, np.hypot(q[:, 1] - .511, q[:, 2] - .101)) * (q[:, 1] > .45))
    add('swancrest', bird, H(-.13, .11, -.19), H(.13, .58, .23), 1300, wH, birdp, h=.0046, res=1.5)
    for s, x in (('L', 1), ('R', -1)):
        ro = A([.088 * x, .175, -.035]); eu = nrm(A([.34 * x, 1., .10])); eb = nrm(A([.38 * x, -.02, -1.])); eb = nrm(eb - eu * (eb @ eu)); n = np.cross(eu, eb) * x; FE = []
        for i in range(9): a = np.radians(-4 + 12.0 * i); L = .47 - .030 * i; dr_ = np.cos(a) * eu + np.sin(a) * eb; o = ro + eu * (.135 - .018 * i) * .9 + eb * (.006 * i); FE.append((curve([o, o + dr_ * L * .5, o + dr_ * L + eb * (.085 - .006 * i) - eu * .01], 9), .037, (i % 2 - .5) * .0075))
        for i in range(7): a = np.radians(2 + 14.5 * i); L = .215 - .012 * i; dr_ = np.cos(a) * eu + np.sin(a) * eb; o = ro + eu * (.120 - .020 * i) * .9 + eb * .006 * i; FE.append((curve([o, o + dr_ * L * .5, o + dr_ * L + eb * .03], 7), .033, None))
        arm = curve([ro, ro + eu * .11 - eb * .012, ro + eu * .24 + eb * .012], 10)
        def parts_(q, FE=FE, n=n):
            best = np.full(len(q), 9.); W, TT, LL = best.copy(), 0 * best, 0 * best
            for c, w0, off in FE:
                T, O, D = along(q, c); z = O @ n; ac = np.sqrt(np.maximum((O * O).sum(1) - z * z, 0)); w = w0 * prof(T, [(0, .45), (.3, .85), (.75, 1.), (.93, .72), (1, .15)]); zz = np.abs(z - off) - .0065 if off is not None else np.abs(np.abs(z) - .0085) - .0070; d = smax(ac - w, zz - .004 * (1 - np.clip(ac / np.maximum(w, 1e-4), 0, 1) ** 2), .004); m = d < best; best = np.where(m, d, best); W = np.where(m, ac, W); TT = np.where(m, T, TT); LL = np.where(m, np.linalg.norm(c[-1] - c[0]), LL)
            return best, W, TT, LL
        def wing(P, arm=arm, parts_=parts_): q = (P - HC) / hk; return blend(.008, parts_(q)[0], tube(q, arm, [(0, .030), (.5, .025), (1, .012)])) * hk * .9
        def wingp(t, arm=arm, parts_=parts_):
            q = (t['P'] - HC) / hk; d, w, T, L = parts_(q); k = value(t); c = tone(k + .05 + .045 * np.sin((w * 1.1 - T * L * .9) * 520), 'swan white'); c = mix(c, tone(k - .20, 'swan white'), .85 * sst(.0035, .0015, w)); c = mix(c, tone(k - .12, 'swan white'), .8 * sst(.35, .0, T)); ar = np.sqrt((along(q, arm)[1] ** 2).sum(1)); return mix(c, tone(k + .06, 'swan white'), sst(.034, .028, ar))
        pts = np.concatenate([c for c, _, _ in FE] + [arm]); lo, hi = around(HC + pts * hk, .06); add('wing' + s, wing, lo, hi, 1600, wH, wingp, h=.0056, res=1.3)
    # ------------------------------------------------------------ arms and legs
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr); oc = nrm(A([x * .9, -.05, -.25]))
        def cowter(P, El=El, oc=oc):
            d = np.abs(ell(P, El + oc * .010, (.108, .108, .108))) - .009; q = P - El; d = smax(d, -(q @ oc) - .020, .006); w = El + oc * .100; z = (P - w) @ oc; e = P - w - z[:, None] * oc; rr = np.linalg.norm(e, axis=1); a = np.arctan2(e[:, 1], e @ np.cross(oc, [0, 1., 0])); return np.minimum(d, smax(rr - .070 - .006 * np.abs(np.cos(a * 4)), np.abs(z - .25 * rr + .004 - .004 * np.cos(a * 8)) - .008, .004))
        add('couter' + s, cowter, El - .19, El + .19, 440, Wt(**{ua: .45, fa: .55}), plates(lambda t, El=El, oc=oc: (lambda q: sst(.056, .060, np.linalg.norm(q - (q @ oc)[:, None] * oc, axis=1)) * (q @ oc > .07))(t['P'] - El)), h=.0052)
        def vamb(P, F=F): t, r, th = F(P); return smax(np.abs((r - prof(t, [(.16, .104), (.30, .100), (.6, .088), (.95, .070)]) - .009 * np.exp(-((t - .20) / .03) ** 2) - .009 * np.exp(-((t - .92) / .03) ** 2)) * .85) - .009, np.maximum(.16 - t, t - .96) * F.L, .005)
        lo, hi = around([F.at(.1), F.at(1.)], .13); add('vambrace' + s, vamb, lo, hi, 420, Wt(**{fa: 1}), plates(lambda t, F=F: np.maximum(sst(.255, .240, F(t['P'])[0]), sst(.865, .880, F(t['P'])[0]))), h=.0056)
        at, T = leg(K, x)
        def cuisse(P, at=at, T=T): t, r, a = at(P); return smax(np.abs((r - prof(t, [(.20, .150), (.5, .142), (.86, .124)]) - .006 * np.exp(-((a - .25) / .10) ** 2)) * .8) - .009, np.maximum(np.maximum(.22 - t, t - .86) * T.L, (np.abs(a - .35) - 1.75) * .12), .006)
        lo, hi = around([T.at(.15), T.at(.9)], .19); add('cuisse' + s, cuisse, lo, hi, 460, Wt(**{'Thigh_' + s: 1}), plates(lambda t, at=at: (lambda u, r, a: np.maximum(sst(.80, .815, u), sst(-.10, -.07, np.abs(a - .35) - 1.75)))(*at(t['P']))), h=.0060)
        Kn = J['knee'] * m
        def pol(P, Kn=Kn, x=x): d = np.abs(ell(P, Kn + [0, .005, .012], (.116, .106, .116))) - .009; d = smax(d, .012 - (P - Kn)[:, 2] - .030, .006); d = blend(.008, d, cap(P, Kn + [0, .080, .096], Kn + [0, -.066, .108], .010, .010)); w = Kn + A([x * .122, .0, .010]); q = P - w; rr = np.hypot(q[:, 1], q[:, 2] * .85); a = np.arctan2(q[:, 1], q[:, 2]); return np.minimum(d, smax(rr - .066 - .006 * np.abs(np.cos(a * 4)), np.abs(q[:, 0] * x - .22 * rr - .004 * np.cos(a * 8)) - .007, .004))
        add('poleyn' + s, pol, Kn - .21, Kn + .21, 460, Wt(**{'Thigh_' + s: .5, 'Shin_' + s: .5}), plates(lambda t, Kn=Kn, x=x: (lambda q: np.maximum(sst(.052, .056, np.hypot(q[:, 1], q[:, 2] * .85 - .0085)) * (q[:, 0] * x > .115), sst(-.078, -.083, q[:, 1]) + sst(.086, .091, q[:, 1])))(t['P'] - Kn)), h=.0055)
        Q = Limb(Kn, J['ankle'] * m)
        def grv(P, Q=Q, x=x): t, r, th = Q(P); return smax((r - prof(t, [(.10, .100), (.22, .104), (.40, .102), (.70, .078), (.92, .070), (1.0, .076)]) - .010 * np.sin(-th * x) * np.exp(-((t - .35) / .2) ** 2) + .006 * np.exp(-(th / .15) ** 2) * -1) * .85, np.maximum(.10 - t, t - .97) * Q.L, .010)
        lo, hi = around([Q.at(.08), Q.at(1.)], .13); add('greave' + s, grv, lo, hi, 460, Wt(**{'Shin_' + s: 1}), plates(lambda t, Q=Q: (lambda u, r, th: np.maximum(sst(.165, .150, u), np.maximum(sst(.915, .930, u), sst(.0055, .0035, np.abs(np.abs(th) - 1.45) * r))))(*Q(t['P']))), h=.0056)
        boot(K, s, x, 'white harness', top=.72, wide=.064, stuff='steel', tris=760, toe=.20)
    smaller(K, ['swancrest', 'wing?'], H(0, .120, -.010), .70)
    return K
