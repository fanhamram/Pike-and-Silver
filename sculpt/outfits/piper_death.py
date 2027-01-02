"""MacCrimmon as Death. In the Dance of Death that Hans Holbein drew and Hans Lutzelburger cut in wood (Lyon, 1538; the Fool came with the edition of 1545) Death fetches everybody, from the pope to the ploughman, and for the Fool
he plays the bagpipe. So here is a piper without any flesh on him: bones in what the moths have left of his plaid, drones turned from bone as well, his red hair still on, and on his belt the hourglass that stands or hangs in
nearly all of the pictures."""
from outfit import *
from surface import FEEL
RAMPS.update({'dead bone': ['2a1a20', '5c4438', '947858', 'c6ac80', 'e4d2a8', 'f6ecd0', 'ffffff'], 'grave': ['08060e', '151022', '261c3a', '3c2e56', '5c4c7c', '9486b0', 'dcd4ec'], 'moth plum': ['12060f', '260c1e', '421630', '5e2440', '803c58', 'b07488', 'e6c8cc'], 'mould': ['081410', '10281f', '1e3f30', '305a40', '517c58', '8cae88', 'dcead4'], 'sand': ['5a3414', '9a6420', 'd09436', 'eebe5c', 'fbdc90', 'fff0c4', 'ffffff']})
MATERIAL.update({'dead bone': 'bone', 'grave': 'wool', 'moth plum': 'linen', 'mould': 'wool', 'sand': 'straw'})
BN = 'dead bone'

def build():
    K = dress('piper'); J, HC, H, hk, add, Wt, value, metal, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal, K.up, K.py; import piper as M_
    cm, sm, FC = inner(K, 'back', 'cm'), inner(K, 'back', 'sm'), inner(K, 'back', 'FC'); pO = inner(K, 'pouch', 'uq'); cell = dict(zip(pO.__code__.co_freevars, pO.__closure__)); O_, px, pu, pn = [cell[n].cell_contents for n in ('O', 'px', 'pyy', 'pn')]; wPo = pick(K, ['pouch'])[0]['w']; sash = inner(K, 'sash', 'sash', 'paint'); trunk, R = K.trunk, K.R
    W = {n: pick(K, [n])[0]['w'] for n in ('kneeL', 'kneeR', 'handL', 'handR', 'sleeveL', 'sleeveR', 'neck')}; HQ = {s: pick(K, ['hand' + s])[0]['paint'].__defaults__[0] for s in 'LR'}; PTS, TH = inner(K, 'handL', 'PTS'), inner(K, 'handL', 'TH'); hs = M_.S['hand']
    drop(K, ['jerkin', 'buttons', 'kerchief', 'neck', 'head', 'back', 'eye?', 'brows', 'beard', 'sprig', 'pouch', 'hand?', 'cuff?', 'knee?', 'hose?', 'garter?'])
    old = lambda t, k0=0.: (lambda P: tone(value(t) + .03 + k0 - .16 * sst(.56, .72, noise(P, 16)) + .07 * (noise(P * [1, .3, 1], 190) - .5) + .16 * np.clip(t['cv'], -.8, .8), BN))(t['P'])
    # ------------------------------------------------------------ the clothes, as the moths left them
    dye(K, ['kilt', 'fly', 'sash'], heather='grave', azure='mould', saffron='moth plum', night='night'); dye(K, ['sleeve?'], saffron='moth plum'); dye(K, ['bonnet', 'hatband'], azure='grave'); dye(K, ['feather'], oat='jet', umber='jet'); dye(K, ['bag'], tan='grave', umber='night'); dye(K, ['bass', 'tenor', 'second', 'blowpipe'], ebony=BN, horn='grave'); dye(K, ['ribbon'], azure='moth plum', saffron='mould'); dye(K, ['cord'], saffron='mould'); dye(K, ['shoe?', 'belt'], umber='ebony')
    torn = lambda a, b=0.: .5 * np.sin(a * 7 + 1.2 + b) + .32 * np.sin(a * 17 + 2 * np.sin(a * 3) + b) + .25 * np.sin(a * 37 + b)
    clip(K, ['kilt'], lambda P: np.maximum(M_.HEM + dy + .045 + .050 * torn(sec(P)[0]) - P[:, 1], np.where(P[:, 1] < .88 + dy, (.27 - noise(P * [1, .55, 1], 15)) * .075, -9.)))
    clip(K, ['fly'], lambda P: .80 + dy + .075 * torn(P[:, 0] * 7.) - P[:, 1]); clip(K, ['sash'], lambda P: np.abs(sash(P)[1] + .010) - .052 - .012 * torn(sash(P)[0] * 9, 2.))
    # ------------------------------------------------------------ ribs over the dark
    NR = 7
    def cage(P): th, r = sec(P, M_.F); return th, r, P[:, 1] - dy, np.abs(th)
    def ribs(P):
        th, r, y, a = cage(P); d = np.full(len(P), 9.); R_ = R(th, y) - .004
        for i in range(NR): yc = 1.478 - i * .050 - .040 * np.cos(th) - .012 * np.cos(2 * th); d = np.minimum(d, smax(np.hypot((r - R_) * .86, (y - yc) * .92) - .0135 + .002 * np.sin(a * 2), (.05 + .24 * max(i - 3, 0) - a) * .2, .004))
        return d
    zf = lambda x, y: (lambda z: z[int(np.argmax(trunk(np.stack([0 * z + x, 0 * z + y + dy, z], 1)) < 0))])(np.linspace(.4, 0, 400)); ST = curve([py(0, y, zf(0, y) + .002) for y in (1.455, 1.38, 1.29, 1.215)], 16); zb = lambda y: -(lambda z: z[int(np.argmax(trunk(np.stack([0 * z, 0 * z + y + dy, -z], 1)) < 0))])(np.linspace(.4, 0, 400)); SP = curve([py(0, y, zb(y) + .006) for y in (1.06, 1.15, 1.25, 1.35, 1.45, 1.52)], 30)
    CL = [curve([py(.022 * x, 1.462, zf(0, 1.45) - .004), py(.10 * x, 1.495, .085), J['shoulder'] * [x, 1, 1] + [-.020 * x, .045, .020]], 14) for x in (1, -1)]
    zs = zb(1.38); SC = [A([.125 * x, 1.385 + dy, zs + .030]) for x in (1, -1)]
    def bones(P):
        T, O, D = along(P, ST); d = smin(ribs(P), smax(np.abs(O[:, 0]) - prof(T, [(0, .034), (.25, .021), (.8, .025), (1, .010)]), np.hypot(O[:, 1], O[:, 2]) - .0125, .004), .008); T, O, D = along(P, SP); q = np.abs((T * 9) % 1 - .5) * 2; d = smin(d, np.sqrt((O * O).sum(1)) - .024 - .008 * (1 - q ** 2), .006); d = np.minimum(d, smax(np.abs(O[:, 0]) - .050 * (1 - q), np.hypot(O[:, 1], O[:, 2] + .012) - .012, .004))
        X = side(P) - SC[0]; z_ = X[:, 2] - .55 * X[:, 0]; d = smin(d, smax(np.abs(z_) * .85 - .0125, np.maximum(np.abs(X[:, 0] - .01) * 1.25 - .070 - .35 * X[:, 1], np.maximum(-.115 - X[:, 1], X[:, 1] - .075)), .012), .006); d = smin(d, cap(X, (-.045, .030, -.030), (.075, .080, .030), .011, .016), .006)   # the shoulder blades
        for c in CL: d = smin(d, tube(P, c, [(0, .020), (.3, .0145), (.7, .0145), (1, .022)]), .006)
        return d
    wT = K.wT; add('ribs', bones, (-.36, 1.04 + dy, -.27), (.36, 1.57 + dy, .30), 3000, wT, lambda t: old(t), h=.0052, res=1.2)
    add('dark', lambda P: smax(trunk(P) + .022 + .030 * sst(1.20, 1.08, P[:, 1] - dy), np.maximum(1.0 + dy - P[:, 1], np.maximum(P[:, 1] - 1.49 - dy, np.abs(P[:, 0]) - .165)), .02), (-.36, .98 + dy, -.24), (.36, 1.54 + dy, .26), 560, wT, lambda t: tone(value(t) - .26, 'grave'), h=.0075, res=.7)
    a, b = J['neck'] + [0, -.045, -.012], H(0, -.050, -.020); NB = Limb(a, b)
    def neckbone(P): t, r, an = NB(P); return smax((r - .034 - .011 * np.cos(t * 2 * pi * 4) - .012 * np.maximum(-P[:, 2] * 0, 0)) * .8, np.maximum(-.1 - t, t - 1.1) * NB.L, .006)
    add('neckbone', neckbone, *around([a, b], .06), 420, W['neck'], lambda t: old(t, -.08), h=.0048)
    # ------------------------------------------------------------ arms and legs
    def shaft(L, pf, off=None):
        def f(P): q = P if off is None else P - off; t, r, a = L(q); return smax((r - prof(t, pf)) * .85, np.maximum(-.06 - t, t - 1.06) * L.L, .012)
        return f
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; U, F_ = Limb(Sh, El), Limb(El, Wr); wr, Rm = M_.palm(J, x); side_ = Rm[:, 1]
        hum, rad, uln = shaft(U, [(-.06, .030), (.03, .050), (.15, .033), (.5, .0275), (.85, .035), (1.0, .048), (1.06, .035)]), shaft(F_, [(-.06, .018), (.02, .030), (.14, .020), (.5, .0185), (.85, .022), (1.0, .029), (1.06, .020)], side_ * .021), shaft(F_, [(-.06, .030), (.0, .036), (.12, .023), (.5, .0165), (.9, .016), (1.0, .021), (1.06, .012)], -side_ * .021)
        arm = lambda P, hum=hum, rad=rad, uln=uln: smin(hum(P), np.minimum(rad(P), uln(P)), .008); add('armbone' + s, arm, *around([Sh, El, Wr], .075), 1300, W['sleeve' + s], lambda t: old(t), h=.0052, res=1.1)
        rag = lambda P, U=U: (lambda q: (q[0] - .58 - .17 * torn(q[2])) * U.L)(U(P)); clip(K, ['sleeve' + s], lambda P, U=U, rag=rag: np.maximum(rag(P), (-.10 + .05 * torn(U(P)[2], 1.) - U(P)[0]) * U.L)); over(K, ['sleeve' + s], lambda t, c, U=U: mix(c, tone(value(t) - .30, 'grave'), sst(.55, .75, t['N'] @ U.y)))
        hq = HQ[s]; KN = [[p[0]] + p[1:] for p in PTS]
        def hand(P, hq=hq):
            q = hq(P); d = smin(ell(q, (-.012, .014, -.010), (.026, .022, .018)), ell(q, (-.012, -.018, -.010), (.026, .022, .018)), .008)
            for p in KN:
                d = smin(d, cap(q, (.004, p[0][1] * .62, -.016), p[0], .0115, .0120), .004)
                for u, v, r0, r1 in zip(p, p[1:], (.0112, .0100, .0092), (.0100, .0092, .0070)): d = smin(d, cap(q, u, v, r0, r1), .003)
                for u, r0 in zip(p, (.0178, .0155, .0138)): d = smin(d, ell(q, u, (r0, r0, r0)), .004)
            for u, v, r0, r1 in zip(TH, TH[1:], (.014, .0125, .0110), (.0125, .0110, .0090)): d = smin(d, np.minimum(cap(q, u, v, r0, r1), ell(q, v, (.0165, .0165, .0165))), .004)
            return d * hs
        pts = A([wr + Rm @ A(p) * hs for L_ in PTS + [TH] for p in L_] + [wr - Rm[:, 0] * .045]); add('bonehand' + s, hand, *around(pts, .035), 1700, W['hand' + s], lambda t: old(t, .02), h=.0036, res=1.25)
        T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); sd = A([x, 0, 0.])
        fem, tib, fib = shaft(T, [(0, .05), (.3, .038), (.6, .036), (.84, .044), (.97, .060), (1.06, .046)]), shaft(Q, [(-.06, .040), (.02, .058), (.13, .042), (.5, .030), (.85, .033), (1.0, .046), (1.06, .036)], -sd * .010), shaft(Q, [(-.02, .010), (.04, .024), (.14, .015), (.6, .0135), (.9, .016), (1.0, .026), (1.06, .016)], sd * .036 - [0, 0, .012])
        leg = lambda P, fem=fem, tib=tib, fib=fib, Kn=Kn: np.minimum(smax(smin(smin(fem(P), tib(P), .008), fib(P), .006), P[:, 1] - Kn[1] - .20, .01), ell(P, Kn + [0, .006, .050], (.034, .038, .022))); add('legbone' + s, leg, *around([Kn + [0, .20, 0], An], .085), 1100, lambda P, w=W['knee' + s], An=An, F=Wt(**{'Foot_' + s: 1}): (lambda g: w(P) * (1 - g) + F(P) * g)(sst(An[1] + .03, An[1] - .03, P[:, 1])[:, None]), lambda t: old(t), h=.0056, res=1.1)
        c0 = [Q.at(.80), Q.at(.89), Q.at(.97)]; ro = (.056, .064, .060); hos = lambda P, c0=c0, x=x: np.min([ring(P, c + [0, 0, .004], nrm(A([.16 * np.sin(i * 2 + x), 1, .22 * np.cos(i * 2.4)])), r, .0185) for i, (c, r) in enumerate(zip(c0, ro))], 0) - .0025 * np.sin(np.arctan2(P[:, 0] - c0[1][0], P[:, 2] - c0[1][2]) * 11 + P[:, 1] * 60); add('slump' + s, hos, *around(c0, .095), 700, Wt(**{'Shin_' + s: lambda P, An=An: sst(An[1] - .01, An[1] + .07, P[:, 1]) + 1e-3, 'Foot_' + s: lambda P, An=An: sst(An[1] + .07, An[1] - .01, P[:, 1])}), lambda t: tone(value(t) - .02, 'moth plum'), h=.0056)
    # ------------------------------------------------------------ the skull
    def sym(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return X
    SO = lambda X: ell(X, (3.15, 1.55, 5.4), (2.30, 2.15, 3.1)); NO = lambda X: np.minimum(ell(X, (.72, -2.0, 6.0), (.82, 1.15, 2.1)), ell(X, (.15, -.9, 6.0), (.62, 1.35, 2.0)))
    def teeth(q): a = np.arctan2(q[:, 0], q[:, 2] - .6); r = np.hypot(q[:, 0] / 3.0, (q[:, 2] - .6) / 4.75); return a, r, np.abs(np.sin(a * 6.5))
    def skull(q):
        X = sym(q); a, r, g = teeth(q); d = blend(1.6, ell(X, (0, 4.4, -3.5), (7.3, 8.5, 8.9)), ell(X, (0, 1.2, 1.2), (5.3, 5.6, 4.9))); d = blend(1.0, d, ell(X, (0, -2.6, 2.6), (3.3, 2.6, 3.0))); d = blend(.7, d, cap(X, (.9, 3.75, 5.3), (5.3, 3.55, 3.2), .95, .75)); d = blend(.6, d, cap(X, (3.4, -.85, 4.2), (6.8, .1, -.8), 1.15, .75)); d = blend(.4, d, cap(X, (.25, 1.9, 5.7), (.4, .3, 6.7), .55, .45))
        d = smax(d, -ell(X, (8.5, 1.9, .2), (2.1, 3.2, 3.3)), .6); d = smax(d, -SO(X), .35); d = smax(d, -NO(X), .2); d = smax(d, -ell(X, (4.6, -3.6, 2.4), (1.5, 2.0, 2.6)), .5)
        j = blend(.5, cap(X, (6.1, -.8, -1.4), (5.3, -6.2, .0), .85, 1.05), cap(X, (5.3, -6.2, .0), (1.5, -8.1, 4.5), 1.10, 1.30)); j = blend(.6, j, ell(X, (.0, -8.3, 4.9), (2.2, 1.35, 1.25))); j = blend(.5, j, smax((np.abs(r - .98) * 3.4 - .45), np.abs(q[:, 1] + 6.9) - .8, .3) + 9 * (q[:, 2] < .6)); d = smin(d, j, .15)
        tt = lambda y0, h: smax(smax((np.abs(r - 1.02) * 3.4 - .42), np.abs(q[:, 1] - y0) - h, .25) + .34 * (1 - g) ** 3, 9. * (q[:, 2] < 1.2) - 8.9 + 0 * r, .01); return np.minimum(d, np.minimum(tt(-4.45, .62), tt(-5.75, .62)))
    def skullp(t):
        q = cm(t['P']); X = sym(q); a, r, g = teeth(q); k = value(t); c = old(t, .02); inn = np.minimum(SO(X), NO(X)); c = mix(c, tone(k - .34, 'grave'), sst(.16, -.10, inn)); th = (np.abs(r - 1.02) * 3.4 < .62) & (q[:, 1] < -3.75) & (q[:, 1] > -6.4) & (q[:, 2] > .9); c = mix(c, tone(k + .10, 'horn'), th * 1.); c = mix(c, tone(k - .28, BN), .85 * th * sst(.30, .10, g)); c = mix(c, tone(k * 0 + .03, 'night'), .9 * (np.abs(r - 1.0) * 3.4 < .9) * (q[:, 2] > 1.) * np.exp(-((q[:, 1] + 5.10) / .11) ** 2))
        cr = np.abs(q[:, 0] - 2.6 - .35 * np.sin(q[:, 1] * 3.1) - .18 * np.sin(q[:, 1] * 7.7)); c = mix(c, tone(k - .34, BN), .8 * sst(.13, .05, cr) * (q[:, 1] > 4.2) * (q[:, 2] > 0) * (q[:, 1] < 7.6)); gl = np.exp(-np.maximum(np.linalg.norm(X - [3.15, 1.6, 3.2], axis=1) - 1.1, 0) / .55) * (SO(X) < .1); return mix(c, glow(tone(0 * k + .42, 'ghost'), .6 * gl), .75 * gl)
    add('skull', lambda P: skull(cm(P)) * sm * .85, FC.m((-8.4, -10.2, -13.2)), FC.m((8.4, 13.6, 8.0)), 3200, Wt(Head=1), skullp, h=.0034, res=2.1)
    EY = [FC.m(A([3.10 * x, 1.60, 3.5])) for x in (1, -1)]; add('lights', lambda P: np.min([ell(P, e, A([1, 1, .8]) * 1.02 * sm) for e in EY], 0), *around(EY, 1.3 * sm), 200, Wt(Head=1), lambda t: glow(tone(0 * value(t) + .74 + .2 * sst(.8 * sm, .2 * sm, np.min([np.linalg.norm((t['P'] - e)[:, :2], axis=1) for e in EY], 0)), 'ghost'), 1.), h=.0026, res=1.2)
    # ------------------------------------------------------------ the hourglass, which hangs where the pouch was
    hc = O_ + pn * .048 + A([0, -.118, 0]); HL = .078
    def hq_(P): q = P - hc; return q @ px, q[:, 1], q @ nrm(np.cross(px, A([0, 1., 0])))
    def glassr(y): u = np.abs(y) / HL; return prof(u, [(0, .0060), (.14, .0110), (.40, .0330), (.70, .0385), (.92, .0320), (1, .026)])
    def hour(P):
        x, y, z = hq_(P); r, a = np.hypot(x, z), np.arctan2(x, z); d = smax((r - glassr(y)) * .7, np.abs(y) - HL, .003)
        for e in (1, -1): d = np.minimum(d, smax(r - .0530 - .002 * np.sin(a * 10), np.abs(y - e * (HL + .006)) - .0085, .004))
        for i in range(4): b = i * pi / 2 + pi / 4; d = np.minimum(d, np.hypot(x - .0440 * np.sin(b), z - .0440 * np.cos(b)) - .0052 - .0022 * np.cos(y * 110) + 9 * (np.abs(y) > HL))
        d = np.minimum(d, ring(np.stack([x, y, z], 1), (0, HL + .026, 0), (1, 0, 0), .0140, .0040)); tp = O_ - hc; return np.minimum(d, cap(np.stack([x, y, z], 1), (0, HL + .036, 0), (tp @ px, tp[1], tp @ nrm(np.cross(px, A([0, 1., 0])))), .0050, .0050))
    def hourp(t):
        x, y, z = hq_(t['P']); r, a = np.hypot(x, z), np.arctan2(x, z); k = value(t); gl = (np.abs(y) < HL - .002) & (r < glassr(y) + .004); low = (y < 0) & (y < -.030 + .10 * (.03 - r)) | (y > 0) & (y < .020); c = np.where(gl[:, None], np.where(low[:, None], tone(k + .06, 'sand'), tone(k + .16 + .25 * np.exp(-((a - .5) / .18) ** 2), 'steel')), tone(k + .04, 'ebony')); return mix(c, metal('gold', k0=.0)(t), (np.abs(np.abs(y) - HL - .006) < .0035) * (r > .050) * 1.)
    add('hourglass', hour, *around([hc + [0, .12, 0], hc - [0, .09, 0], O_], .060), 1300, wPo, hourp, h=.0038, res=1.25)
    return K
