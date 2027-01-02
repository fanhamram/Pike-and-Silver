"""Jack of the Clock: the painted iron man on the clock tower who strikes the bell when the hour comes. Towns from Burgundy to Bohemia had one, or a pair, since the 14th century; the one at Dijon was called Jacquemart, in England he was Jack o' the clock.
Kalthoff makes guns that wind themselves, so this is the best of his works, or it is Kalthoff himself and he has got a little too fond of clockwork: nobody in town is sure.
How each part follows: the bell he should strike is his hat, and the hammer comes with it. On his chest is the dial, with one hand, as all clocks had then, day above and night below. His ruff is a cog, his waist is the going train. The sun and the moon hang before his thighs, as on the
clock in Prague. Two lead weights drive him, and the key to wind him up is in his back. He is painted in the colors of his town, one leg red and one striped, and the paint has been out in the weather."""
from outfit import *
from masonry import made, plain
from kalthoff import smut, F, Ro
RAMPS.update({'jack red': ['2a0610', '5e0c18', '9c1a1e', 'cc3424', 'e85c3a', 'f89c74', 'ffe0cc'], 'jack blue': ['080a2e', '101a58', '1a328c', '2850b8', '4c80d8', '92b8f0', 'e4f0ff'], 'jack cream': ['42343c', '806c64', 'b8a48a', 'dfcfac', 'f4e8ca', 'fdf6e4', 'ffffff'], 'jack skin': ['4a1a20', '8c4838', 'c47c58', 'e8aa80', 'fad0a8', 'ffe6cc', 'fffaf2'], 'jack black': ['05050a', '0e0d14', '1a1822', '2c2a36', '464452', '7a7888', 'c8c8d4'],
              'bell': ['161410', '38301c', '64502a', '94743a', 'c09c54', 'e4cc8c', 'fffae0'], 'verdigris': ['08201e', '134640', '24746a', '48a08e', '82c8b0', 'bce6d2', 'f2fff8'], 'bare iron': ['14141c', '30323c', '545862', '80868e', 'aeb4b8', 'd8dcdc', 'ffffff']})
MATERIAL.update({k: 'enamel' for k in ('jack red', 'jack blue', 'jack cream', 'jack skin', 'jack black')}); MATERIAL.update({'bell': 'gold', 'verdigris': 'fired', 'bare iron': 'steel'}); MATERIAL['grease'] = 'grease'
@made('enamel', .40)
def _(s): P = s.P; return .05 * (noise(P, 34) - .5) + .05 * (noise(P * [1, .3, 1], 120) - .5) + .10 * sst(.3, .9, s.t['cv']), plain(s)   # oil paint over iron, laid on with a brush
if 'fired' not in FEEL: FEEL['fired'] = (.78, 0)

def worn(K, t, col, k0=0., chip=1., drip=None):
    "paint that has been out in the weather: bare iron where edges stick out, and grease that has run down from a joint. drip(P): how near below one"
    P = t['P']; k = .46 + 1.02 * (K.value(t) - .47) + k0; c = tone(k + .03 * (noise(P * [1, .25, 1], 26) - .5), col) if isinstance(col, str) else col(k); ch = sst(.60, .66, .55 * noise(P, 44) + .25 * noise(P + 3, 130) + .34 * np.clip(t['cv'], 0, 1) * chip); c = mix(c, tone(k - .03, 'bare iron'), ch * chip)
    if drip is None: return c
    d = drip(P); return smut(c, k, P, .7 * d * sst(.35, .6, noise(P * [1, .18, 1], 50)), .9 * d * sst(.55, .62, noise(P * [1, .12, 1], 70)))
def cog(P, c, R_, r, th, n, tooth=.016, hole=0.):
    "a wheel lying flat in the frame R_ (its axis is +Y). Gives how far outside, how far from the middle, and the angle"
    q = (P - c) @ R_; rr = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); u = np.abs((a * n / (2 * pi)) % 1 - .5) * 2; rim = r + tooth * sst(.62, .38, u); d = smax((rr - rim) * .9, np.abs(q[:, 1]) - th, .004); return (d if not hole else smax(d, hole - rr, .003)), rr, a
def turned_(l, pts, lo, hi): return lambda P: (lambda t, r, a: smax((r - prof(t, pts)) * .9, np.maximum(lo - t, t - hi) * l.L, .006))(*l(P))
def paned(l, pts, lo, hi, n, x=1, deep=.012):
    "round breeches or sleeves cut into strips, all of it carved from one block"
    def f(P): t, r, a = l(P); e = np.sin(pi * np.clip((t - lo) / (hi - lo), 0, 1)) ** .5; return smax((r - prof(t, pts) + deep * (1 - np.abs(np.cos(a * n / 2)) ** .5) * e) * .88, np.maximum(lo - t, t - hi) * l.L, .010)
    return f

def build():
    K = dress('kalthoff', ['jerkin', 'wing?', 'ruff', 'apron', 'buttons', 'belt', 'purse', 'tools', 'key', 'kerchief', 'pot', 'head', 'back', 'eye?', 'whiskers', 'hair', 'brim', 'crown', 'band', 'sleeve?', 'forearm?', 'cuff?', 'breech?', 'garter?', 'stocking?', 'case', 'sticks', 'wheel', 'baldric', 'neck', 'latch?'])
    drop(K, ['hand?']); was, K.S['tris'] = K.S['tris'], .87   # he is turned on a lathe: what is round has to look round
    J, Wt, HC, hk, dy, add = K.J, K.Wt, K.HC, K.hk, K.up, K.add; p = lambda x, y, z: A([x, y + dy, z]); H = lambda x, y, z: HC + A([x, y, z]) * hk; brass = K.metal('gold', k0=-.02); wT = K.wT; wC, wH = Wt(Chest=1), Wt(Head=1); I3 = np.eye(3); sec = lambda P: (np.arctan2(P[:, 0], P[:, 2] / F), np.hypot(P[:, 0], P[:, 2] / F))
    dye(K, ['shoe?'], hat='jack black', walnut='jack red', ash='bare iron')
    # ------------------------------------------------------------ the chest: painted iron, with the dial in the middle
    CP = [(1.150, .150), (1.175, .176), (1.24, .204), (1.34, .226), (1.43, .214), (1.50, .160), (1.55, .105), (1.60, .080)]
    def chest(P):
        th, r = sec(P); y = P[:, 1] - dy; R = prof(y, CP) + .030 * np.exp(-((y - 1.27) / .11) ** 2) * np.maximum(np.cos(th), 0) ** 4; d = (r - R) * .82; d = smax(d, np.maximum(1.160 - y, y - 1.565), .010); X = side(P); arm = ell(X, J['shoulder'] + [-.004, -.004, 0], (.098, .098, .098)); d = smax(blend(.05, d, cap(X, p(.10, 1.44, -.01), J['shoulder'] + [-.05, -.01, 0], .080, .085)), -arm, .006)
        for yy, w in ((1.182, .010), (1.535, .010)): d = d - .0055 * np.exp(-((y - yy) / w) ** 2)
        return d - .0035 * np.exp(-((np.abs(np.abs(th) - pi / 2) * r - .012) / .004) ** 2) * (y < 1.42)
    def star(u, v, r): a = np.arctan2(u, v); return np.hypot(u, v) - r * (.58 + .42 * np.cos(5 * a))
    def chestp(t):
        P = t['P']; th, r = sec(P); y = P[:, 1] - dy; c = worn(K, t, 'jack blue'); w = .088; i = np.floor(y / w); u = (th * .205 / w + .5 * (i % 2) + .5) % 1 - .5; v = (y / w) % 1 - .5; s = star(u * w, v * w, .0165); c = mix(c, brass(t), sst(.0012, -.0008, s) * (y > 1.20) * (y < 1.51)); return mix(c, brass(t), np.maximum(sst(.014, .011, np.abs(y - 1.182)), sst(.014, .011, np.abs(y - 1.535))))
    add('jack_chest', chest, p(-.36, 1.13, -.26), p(.36, 1.62, .30), 2300, wT, chestp, h=.0058, res=1.15)
    DC = p(0, 1.345, .226); DN = nrm(A([0, .10, 1.])); DU = nrm(np.cross(np.cross(DN, A([0, 1., 0])), DN)); DR = np.cross(DU, DN); dq = lambda P: ((P - DC) @ DR, (P - DC) @ DU, (P - DC) @ DN); RD = .124; hour = -.42
    def hand_(u, v): c, s = np.cos(hour), np.sin(hour); a, b = u * c - v * s, u * s + v * c; return np.minimum.reduce([np.maximum(np.abs(a) - .0052 - .05 * np.maximum(.030 - b, 0) * 0, np.maximum(-.034 - b, b - .066)), np.maximum(np.abs(a) * .9 + (b - .060) * .62 - .020, .060 - b), np.hypot(a, b + .040) - .0120, np.hypot(a, b) - .0135])
    def dial(P): u, v, n = dq(P); r = np.hypot(u, v); d = smax(r - RD, np.abs(n + .012) - .016, .004); d = np.minimum(d, np.hypot(r - RD, (n - .002)) - .0115); d = d - .0025 * np.exp(-((r - .072) / .004) ** 2) * (n > 0); return np.minimum(d, smax(hand_(u, v), np.abs(n - .010) - .0050, .003))
    def dialp(t):
        u, v, n = dq(t['P']); r = np.hypot(u, v); a = np.arctan2(u, v); k = .50 + .9 * (K.value(t) - .47); c = tone(k + .10, 'jack cream'); q = np.abs((a / (2 * pi) * 12 + .5) % 1 - .5) / 12 * 2 * pi * r; i = np.round(a / (2 * pi) * 12) % 12; two = np.where(i % 3 == 0, np.abs(q - .0042), q); bar = np.maximum(two - np.where(i % 3 == 0, .0024, .0034), np.abs(r - .098) - .0135); c = mix(c, tone(k - .30, 'jack black'), sst(.0008, -.0008, bar))
        sky = np.where((v + .010 * np.cos(u * 60) > -.002)[:, None], tone(k + .24 + 1.2 * v, 'jack blue'), tone(k - .20, 'jack blue')); w = .030; s = star((u / w + .5 * (np.floor(v / w) % 2)) % 1 * w - w / 2, v % w - w / 2, .0070); sky = mix(sky, tone(k + .2, 'jack cream'), (v < -.006) * sst(.0008, -.0005, s)); ray = np.hypot(u - .030, v - .032) - .0125 - .0045 * np.cos(8 * np.arctan2(u - .030, v - .032)); sky = mix(sky, tone(k + .16, 'gold'), (v > .002) * sst(.0008, -.0008, ray)); c = np.where((r < .070)[:, None], sky, c); c = np.where((np.abs(r - .073) < .0045)[:, None], brass(t), c)
        c = np.where(((np.hypot(r - RD, n - .002) < .0125) | (r > RD))[:, None], brass(t), c); hh = (hand_(u, v) < .0008) & (n > .0055); return np.where(hh[:, None], tone(k + .02, 'jack red'), c)
    lo, hi = around([DC], .15); add('jack_dial', dial, lo, hi, 1150, wC, dialp, h=.0042, res=1.7, stuff={'gold': 'gold'})
    # ------------------------------------------------------------ the ruff is a cog, and so is the belt
    tl = Ro.from_rotvec([.30, 0, 0]).as_matrix(); RC = p(0, 1.572, .012)
    def ruff(P): d, rr, a = cog(P, RC, tl, .162, .0155, 22, .026, .066); q = (P - RC) @ tl; d = d + .0060 * sst(.088, .094, rr) * sst(.150, .144, rr) * sst(.007, .010, np.abs(q[:, 1])); return d
    def ruffp(t): q = (t['P'] - RC) @ tl; rr = np.hypot(q[:, 0], q[:, 2]); return np.where(((rr > .091) & (rr < .147))[:, None], worn(K, t, 'jack cream', .06, .8), brass(t))
    add('jack_ruff', ruff, RC - [.21, .10, .21], RC + [.21, .10, .21], 1150, Wt(Chest=.75, Neck=.25), ruffp, h=.0046, res=1.2)
    add('jack_neck', lambda P: np.minimum(cap(P, J['neck'] + [0, -.07, -.004], H(0, -.06, -.012), .046, .046), np.min([ell(P, J['neck'] + [0, yy, -.004 + .12 * yy], (.060, .016, .060)) for yy in (.018, .048)], 0)), *around([J['neck'] + [0, -.07, 0], H(0, -.06, 0)], .075), 200, Wt(Neck=1, Head=lambda P: sst(HC[1] - .12, HC[1] - .05, P[:, 1]), Chest=lambda P: sst(J['neck'][1], J['neck'][1] - .05, P[:, 1])), brass, h=.0055)
    G = [('jack_wheel', p(0, 1.120, .0), .192, .0200, 26, .020, 1300), ('jack_pinion', p(0, 1.068, .0), .148, .0140, 20, .016, 620)]
    oily = lambda t: smut(brass(t), K.value(t), t['P'], .5 * sst(.5, .72, noise(t['P'], 24)), .8 * sst(.62, .69, noise(t['P'] + 4, 30)))
    for n, c, r, th, teeth, to, tris in G:   # each wheel turns in one piece, whatever his back does
        def wheel(P, c=c, r=r, th=th, teeth=teeth, to=to): e, rr, a = cog(P * [1, 1, 1 / .92], c, I3, r, th, teeth, to); w = np.abs((a * 6 / (2 * pi)) % 1 - .5) / 6 * 2 * pi * rr; return e + .0075 * sst(.108, .114, rr) * sst(r - .020, r - .026, rr) * sst(.010, .014, w)
        w0 = wT(c[None])[0]; add(n, wheel, c - [r + .03, th + .02, r + .03], c + [r + .03, th + .02, r + .03], tris, lambda P, w0=w0: np.tile(w0, (len(P), 1)), oily, h=.0048, res=1.2)
    add('jack_arbor', lambda P: smax(np.hypot(P[:, 0], P[:, 2]) - .088 - .004 * np.cos((P[:, 1] - dy) * 240), np.maximum(1.00 + dy - P[:, 1], P[:, 1] - dy - 1.19), .004), p(-.11, .99, -.11), p(.11, 1.20, .11), 260, wT, oily, h=.0056)
    # ------------------------------------------------------------ legs: breeches of carved wood, a brass ball at each knee, one leg red and one striped
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An, Sh, El, Wr = [J[k] * m for k in ('thigh', 'knee', 'ankle', 'shoulder', 'elbow', 'wrist')]; T, Q, U, W = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An), Limb(Sh, El), Limb(El, Wr); ua, fa, ha, th_, sh_, ft = ['%s_%s' % (b, s) for b in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Shin', 'Foot')]
        N = 12; br = paned(T, [(-.22, .060), (-.10, .106), (.08, .138), (.26, .150), (.42, .140), (.54, .108), (.60, .074)], -.17, .585, N, x); wL = Wt(**{'Hips': lambda P, T=T: sst(.22, -.14, T(P)[0]), th_: lambda P, T=T: sst(-.14, .22, T(P)[0]) + 1e-3})
        def breech(P, br=br, T=T): t, r, a = T(P); return np.minimum(br(P), np.hypot(np.maximum(np.abs((t - .590) * T.L) - .012, 0), np.maximum(r - .078, 0)) - .009)
        def breechp(t, T=T): u, r, a = T(t['P']); i = np.round(a * N / (2 * pi)) % 2; c = np.where((i > .5)[:, None], worn(K, t, 'jack red'), worn(K, t, 'jack cream', .02)); c = mix(c, tone(K.value(t) - .22, 'jack blue'), sst(.40, .46, np.abs((a * N / (2 * pi) + .5) % 1 - .5))); return np.where((u > .565)[:, None], brass(t), c)
        lo, hi = around([T.at(-.15), T.at(.62)], .165); add('jack_breech' + s, breech, lo, hi, 1150, wL, breechp, h=.0062)
        leg_ = turned_(T, [(.55, .064), (.70, .068), (.88, .056), (.95, .050)], .55, .955); calf = turned_(Q, [(.06, .046), (.12, .056), (.30, .070), (.52, .060), (.76, .042), (.90, .040), (.96, .046)], .07, .955); knee = lambda P, Kn=Kn, x=x: np.minimum(ell(P, Kn + A([0, 0, .002]), (.062, .062, .064)), np.hypot(np.hypot(*(P - Kn)[:, 1:].T) - .034, np.maximum(np.abs(P[:, 0] - Kn[0]) - .062, 0)) - .008)
        ank = lambda P, An=An: ell(P, An + A([0, .012, 0]), (.046, .046, .046)); gart = lambda P, Q=Q: (lambda t, r, a: np.hypot(np.maximum(np.abs((t - .135) * Q.L) - .008, 0), np.maximum(r - .060, 0)) - .007)(*Q(P))
        def leg(P, L=(leg_, calf, knee, ank, gart)): return np.min([f(P) for f in L], 0)
        def legp(t, T=T, Q=Q, L=(leg_, calf, knee, ank, gart), x=x):
            P = t['P']; D = A([f(P) for f in L]); i = D.argmin(0); a = np.where(i == 0, T(P)[2], Q(P)[2]); tq = Q(P)[0]; dr = lambda P: sst(.62, .12, tq) * (i == 1) + sst(.70, .95, T(P)[0]) * (i == 0) * .6
            c = worn(K, t, 'jack red', .0, 1., dr) if x > 0 else np.where((np.abs((a * 10 / (2 * pi)) % 1 - .5) < .25)[:, None], worn(K, t, 'jack cream', .02, 1., dr), worn(K, t, 'jack blue', .02, 1., dr)); return np.where(((i == 2) | (i == 3) | (i == 4))[:, None], brass(t), c)
        lo, hi = around([T.at(.55), Kn, Q.at(.98)], .085); add('jack_leg' + s, leg, lo, hi, 1000, Wt(**{th_: lambda P, Q=Q: sst(.05, -.05, Q(P)[0]) + 1e-4, sh_: lambda P, Q=Q: sst(-.05, .05, Q(P)[0]) * sst(1.06, .96, Q(P)[0]), ft: lambda P, Q=Q: sst(.96, 1.06, Q(P)[0])}), legp, h=.0052, res=1.1)
        # the arms: a ball in the shoulder, a carved puff, a ball in the elbow, and a flared cuff
        pf = paned(U, [(-.08, .066), (.04, .100), (.24, .124), (.44, .112), (.56, .078), (.62, .060)], -.05, .60, 10, x); up_ = turned_(U, [(.55, .048), (.75, .052), (.92, .044)], .55, .93); sb = lambda P, Sh=Sh: ell(P, Sh + A([-.004, -.004, 0]) * m, (.080, .080, .080)); rg = lambda P, U=U: (lambda t, r, a: np.hypot(np.maximum(np.abs((t - .600) * U.L) - .010, 0), np.maximum(r - .060, 0)) - .008)(*U(P))
        def puff(P, L=(pf, up_, sb, rg)): return np.min([f(P) for f in L], 0)
        def puffp(t, U=U, L=(pf, up_, sb, rg)): P = t['P']; i = A([f(P) for f in L]).argmin(0); a = U(P)[2]; j = np.round(a * 10 / (2 * pi)) % 2; c = np.where((j > .5)[:, None], worn(K, t, 'jack red'), worn(K, t, 'jack cream', .02)); c = mix(c, tone(K.value(t) - .22, 'jack blue'), sst(.40, .46, np.abs((a * 10 / (2 * pi) + .5) % 1 - .5))); return np.where((i == 1)[:, None], worn(K, t, 'jack blue'), np.where((i >= 2)[:, None], brass(t), c))
        lo, hi = around([Sh, U.at(.95)], .14); add('jack_puff' + s, puff, lo, hi, 1050, Wt(**{ua: 1}), puffp, h=.0056, res=1.1)
        fr = turned_(W, [(.08, .040), (.16, .050), (.38, .064), (.62, .056), (.70, .052)], .09, .74); eb = lambda P, El=El, W=W: np.minimum(ell(P, El, (.057, .057, .057)), np.hypot(np.hypot((P - El) @ W.y, (P - El) @ W.z) - .030, np.maximum(np.abs((P - El) @ W.x) - .057, 0)) - .0075)
        def cuff(P, W=W): t, r, a = W(P); R = prof(t, [(.60, .088), (.74, .066), (.90, .050), (1.02, .046)]); d = smax(np.abs(r - R) - .0060, np.maximum(.60 - t, t - .99) * W.L, .004); return np.minimum(d, np.minimum(np.hypot(r - .088, (t - .605) * W.L) - .0085, np.hypot(r - .050, (t - .975) * W.L) - .0085))
        def fore(P, L=(fr, eb, cuff)): return np.min([f(P) for f in L], 0)
        def forep(t, W=W, L=(fr, eb, cuff)): P = t['P']; i = A([f(P) for f in L]).argmin(0); u, r, a = W(P); g = (i == 1) | ((i == 2) & ((np.abs(u - .605) * W.L < .010) | (u > .945))); dr = lambda P: sst(.55, .10, u) * (i == 0); return np.where(g[:, None], brass(t), np.where((i == 2)[:, None], worn(K, t, 'jack red'), worn(K, t, 'jack blue', 0., 1., dr)))
        lo, hi = around([El, W.at(1.0)], .105); add('jack_fore' + s, fore, lo, hi, 1000, Wt(**{fa: 1, ua: lambda P, W=W: .9 * sst(.04, -.10, W(P)[0])}), forep, h=.0050, res=1.15)
        K.fist(s, x, W, Wr, 'jack black', 850); K.parts[-1]['name'] = 'jack_hand' + s
        # what hangs before his thighs: the sun, and the moon
        sun = x > 0; o = p(.098 * x, .905, .222); ny = nrm(A([.16 * x, .10, 1.])); uy = nrm(A([0, 1., 0]) - ny * ny[1]); rx = np.cross(uy, ny); BR = np.stack([rx, uy, ny], 1)
        def shield(u, v): w = .088 * np.where(v > -.02, 1., np.sqrt(np.clip(1 - ((v + .02) / .125) ** 2, 0, 1))); return np.maximum(np.abs(u) - w, np.maximum(v - .125 + .010 * np.cos(u * 36), -.147 - v)) * .9
        def plate(P, o=o, BR=BR, sun=sun):
            u, v, n = ((P - o) @ BR).T; n = n + 1.9 * u * u; e = shield(u, v); d = smax(e, np.abs(n) - .0075, .004); d = d - .0045 * np.exp(-((e + .008) / .005) ** 2); r = np.hypot(u, v + .005); face = np.sqrt(np.clip(1 - (r / .044) ** 2, 0, 1)) if sun else np.sqrt(np.clip(1 - (r / .050) ** 2, 0, 1)) * (np.hypot(u - .020, v - .004) > .036); no = .006 * np.exp(-((u + (0 if sun else .034)) / .006) ** 2 - ((v + .004) / .012) ** 2)
            return np.minimum(d - (.013 * face + no) * (n > 0), np.hypot(np.hypot(u, v - .139) - .012, n) - .0042)
        def platep(t, o=o, BR=BR, sun=sun):
            u, v, n = ((t['P'] - o) @ BR).T; e = shield(u, v); k = .50 + .95 * (K.value(t) - .47); c = worn(K, t, 'jack blue', -.04); r = np.hypot(u, v + .005); a = np.arctan2(u, v + .005); g = tone(k + .10, 'gold')
            if sun: ray = r - .052 - .020 * np.abs(((a / (2 * pi) * 12) % 1) - .5) * 2 * np.where(np.floor(a / (2 * pi) * 12 + .5) % 2 > .5, 1., .6); on = sst(.0015, -.001, ray); c = mix(c, g, on); X = np.abs(u); q = v + .005
            else: on = sst(.001, -.001, np.maximum(r - .052, .036 - np.hypot(u - .020, v - .004))); c = mix(c, tone(k + .16, 'jack cream'), on); X = np.abs(u + .034) + .004; q = v + .004; w = .040; s_ = star((u / w + .5) % 1 * w - w / 2, (v / w + .25) % 1 * w - w / 2, .0085); c = mix(c, g, (on < .1) * sst(.001, -.001, s_) * (r > .058) * (e < -.018))
            line = np.minimum.reduce([np.hypot(X - .016, (q - .010) * 1.6) - .0042, np.maximum(np.abs(q + .020 - 14 * X * X) - .0016, X - .015), np.maximum(np.abs(q - .020 + 8 * (X - .015) ** 2) - .0014, np.abs(X - .016) - .008)]) if sun else np.minimum(np.hypot(u + .033, (q - .010) * 1.6) - .0042, np.maximum(np.abs(q + .016) - .0014, np.abs(u + .036) - .008)); c = mix(c, tone(k - .28, 'jack red'), on * sst(.0008, -.0006, line)); return np.where(((e > -.0145) | (v > .130))[:, None], brass(t), c)
        b0, b1 = ('ApronL', 'ApronLT') if x > 0 else ('ApronR', 'ApronRT'); lo, hi = around([o + uy * .14, o - uy * .145], .10); add('jack_plate' + s, plate, lo, hi, 620, Wt(**{b0: lambda P: sst(.80 + dy, .90 + dy, P[:, 1]) + 1e-3, b1: lambda P: sst(.90 + dy, .80 + dy, P[:, 1])}), platep, h=.0042, res=1.35)
    # a bar between the breeches, that they hang on
    add('jack_hip', lambda P: smax(blend(.03, ell(P, p(0, 1.000, -.005), (.165, .075, .135)), ell(P, p(0, .955, -.01), (.10, .085, .10))), P[:, 1] - 1.045 - dy, .006), p(-.19, .84, -.17), p(.19, 1.07, .17), 300, Wt(Hips=1), lambda t: worn(K, t, 'jack blue', -.05), h=.0066)
    # ------------------------------------------------------------ the lead weights that drive him, on their cords
    for n, bone, at, ln, L_, r in (('plumbA', 'Pot', p(.222, 1.085, -.070), .085, .120, .036), ('plumbB', 'WindingKey', p(-.222, 1.085, -.020), .120, .105, .034)):
        def plumb(P, at=at, ln=ln, L_=L_, r=r): q = P - at; y = -q[:, 1]; rr = np.hypot(q[:, 0], q[:, 2]); d = np.maximum(rr - .0055 - .0012 * np.sin(y * 320 + 2 * np.arctan2(q[:, 0], q[:, 2])), np.maximum(-.02 - y, y - ln)) * .8; b = smax((rr - prof(y, [(ln + .006, .010), (ln + .018, r * .8), (ln + .032, r), (ln + L_ - .02, r * 1.06), (ln + L_, r * .86)])) * .85, np.maximum(ln + .004 - y, y - ln - L_), .005); return np.minimum.reduce([d, b, np.hypot(np.hypot(q[:, 0], y - ln) - .0105, q[:, 2]) - .0042])
        def plumbp(t, at=at, ln=ln): y = at[1] - t['P'][:, 1]; c = brass(t); c = np.where((np.abs(y - ln - .05) < .012)[:, None], worn(K, t, 'jack red'), c); return np.where((y < ln - .012)[:, None], tone(K.value(t), 'rope') if 'rope' in RAMPS else tone(K.value(t) - .05, 'jack cream'), c)
        lo, hi = around([at + [0, .02, 0], at - [0, ln + L_, 0]], .05); add(n, plumb, lo, hi, 330, Wt(**{bone: 1}), plumbp, h=.0042)
    # ------------------------------------------------------------ the key in his back
    KO = p(0, 1.335, -.165); ro = Ro.from_rotvec([0, 0, .42]).as_matrix()
    def key(P):
        q = (P - KO) @ ro; x, y, z = np.abs(q[:, 0]), q[:, 1], -q[:, 2]; d = cap(q, (0, 0, .04), (0, 0, -.150), .0175); d = np.minimum(d, smax(np.hypot(q[:, 0], y) - .052, np.abs(z - .020) - .012, .005)); bow = np.hypot(x - .088, (z - .190) * 1.08); w = smax(np.minimum(bow - .074, smax(x - .05, np.abs(z - .170) - .032, .01)), -(bow - .036), .008); d = blend(.008, d, smax(w, np.abs(y) - .0125, .007)); return d
    lo, hi = around([KO, KO - [0, 0, .20]], .20); add('jack_key', key, lo, hi, 1000, Wt(Pack=1), lambda t: smut(brass(t), K.value(t), t['P'], 0 * t['ao'], .8 * sst(.66, .72, noise(t['P'] + 9, 26))), h=.0054, res=1.1)
    face(K, H, hk, wH, brass); bell(K, H, hk, wH); smaller(K, ['jack_bell', 'jack_hammer'], H(0, .040, -.006), A([.81, .76, .81])); K.S['tris'] = was; return K

def face(K, H, hk, wH, brass):
    "a painted wooden face, cut with few strokes, to be seen from the street"
    HC = K.HC; loc = lambda P: (P - HC) / hk
    def head(P):
        q = loc(P); X = side(q); d = blend(.03, ell(X, (0, .010, -.006), (.102, .122, .112)), rbox(X, (0, -.070, .030), (.070, .062, .066), .034)); d = blend(.012, d, ell(X, (.056, -.026, .078), (.030, .026, .026))); nose = np.maximum(np.abs(q[:, 0]) * .9 - prof(q[:, 1], [(-.036, .0215), (-.020, .0175), (.030, .0085)]), np.maximum(q[:, 2] - prof(q[:, 1], [(-.036, .146), (-.026, .150), (.034, .112)]), np.maximum(-.036 - q[:, 1], q[:, 1] - .036))); d = blend(.008, d, nose)
        d = blend(.010, d, cap(X, (.014, .046, .104), (.066, .050, .082), .0085, .0065)); d = d + .0055 * np.exp(-((X[:, 0] - .046 + .10 * (q[:, 1] + .08)) / .0030) ** 2) * sst(-.060, -.068, q[:, 1]) * (q[:, 2] > .03) + .0060 * np.exp(-((q[:, 1] + .0660) / .0034) ** 2) * (X[:, 0] < .047) * (q[:, 2] > .05); return np.minimum(d, ell(X, (.104, .0, -.010), (.014, .030, .020))) * hk   # the lower jaw can drop, as a nutcracker's
    def headp(t):
        P = t['P']; q = loc(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = z > .035; c = worn(K, t, 'jack skin', .06, .55); k = .46 + .9 * (K.value(t) - .47); m = lambda c, to, a: mix(c, tone(k + to[1], to[0]), np.clip(a, 0, 1)); c = m(c, ('jack red', .12), .72 * fr * sst(.0245, .0215, np.hypot(x - .057, y + .026)))
        e = np.hypot((x - .040) / .0205, (y - .014) / .0140); c = m(c, ('jack black', -.28), fr * sst(1.22, 1.14, e)); c = m(c, ('jack cream', .18), fr * sst(.98, .90, e)); ir = np.hypot(x - .038, y - .0135); c = m(c, ('jack blue', .12), fr * sst(.0108, .0098, ir)); glow(c, fr * sst(.0100, .0085, ir) * sst(.0050, .0060, ir)); c = m(c, ('jack black', -.3), fr * sst(.0058, .0048, ir)); c = m(c, ('jack cream', .4), fr * sst(.0030, .0020, np.hypot(x - .0415, y - .0180)))
        c = m(c, ('jack black', -.22), fr * sst(.0058, .0044, np.abs(y - .047 + 5 * np.maximum(x - .045, 0) ** 2 * 1.5)) * sst(.008, .012, x) * sst(.072, .068, x)); c = m(c, ('jack red', -.02), fr * (x < .030) * sst(.0062, .0050, np.abs(y + .0735 - 2.2 * x * x))); c = m(c, ('jack black', -.3), .9 * fr * np.maximum(np.exp(-((x - .046 + .10 * (y + .08)) / .0022) ** 2) * (y < -.064), np.exp(-((y + .0660) / .0022) ** 2) * (x < .046)))
        h = (z < .035 + .25 * (y > .03) * 0) & (y > -.085) & (x < .100); return mix(c, tone(k - .05 + .10 * np.sin(np.arctan2(q[:, 0], z) * 26), 'jack black'), h * 1.)   # painted hair
    K.add('jack_head', head, H(-.125, -.145, -.125), H(.125, .14, .16), 1900, wH, headp, h=.0040, res=2.1)
    MS = [curve([H(.004 * s, -.046, .128), H(.036 * s, -.060, .122), H(.072 * s, -.052, .102), H(.096 * s, -.022, .092), H(.088 * s, .000, .098), H(.076 * s, -.008, .104)], 26) for s in (1, -1)]; GO = curve([H(0, -.108, .088), H(0, -.140, .104), H(0, -.172, .124)], 10)
    def must(P):
        d = np.full(len(P), 9.)
        for C in MS: T, O, D = along(P, C); d = np.minimum(d, np.sqrt((O * O).sum(1)) - prof(T, [(0, .012), (.25, .0155), (.55, .0115), (.85, .0065), (1, .0055)]) * hk)
        T, O, D = along(P, GO); return np.minimum(d, np.sqrt((O * O).sum(1)) - prof(T, [(0, .020), (.4, .017), (1, .004)]) * hk)
    lo, hi = around(np.concatenate([*MS, GO]), .03); K.add('jack_moustache', must, lo, hi, 520, wH, lambda t: worn(K, t, 'jack black', .02, .5), h=.0036, res=1.3)

def bell(K, H, hk, wH):
    "his hat, and the hammer that goes with it"
    tl = Ro.from_rotvec([-.10, 0, .05]).as_matrix(); BO = H(0, .052, -.006); BP = [(-.012, .186), (.0, .192), (.014, .188), (.040, .164), (.085, .142), (.150, .130), (.200, .122), (.225, .108), (.240, .080), (.247, .040), (.250, .0)]; loc = lambda P: (P - BO) @ tl / hk
    def f(P):
        q = loc(P); r = np.hypot(q[:, 0], q[:, 2]); y = q[:, 1]; a = np.arctan2(q[:, 0], q[:, 2]); R = prof(y, BP)
        for yy, w, o in ((.030, .0030, .0040), (.040, .0022, .0026), (.118, .0026, .0032), (.168, .0026, .0032), (.204, .0030, .0036)): R = R + o * np.exp(-((y - yy) / w) ** 2)
        d = smax((r - R) * .80, np.maximum(-.010 - y, y - .248), .004); d = smax(d, -smax((r - prof(y, [(-.02, .176), (.03, .150), (.10, .128)])) * .8, y - .070, .01), .004); u = (a / (2 * pi) * 10) % 1 - .5; s = np.hypot(u * 2 * pi / 10 * .130, y - .143) - .0155 * (.58 + .42 * np.cos(5 * np.arctan2(u, (y - .143) * 12))); d = d - .0038 * sst(.001, -.002, s)
        for i in range(3): c, sn = np.cos(i * pi / 3), np.sin(i * pi / 3); b, n = q[:, 0] * c + q[:, 2] * sn, -q[:, 0] * sn + q[:, 2] * c; d = np.minimum(d, np.hypot(np.hypot(b, (y - .252) * .92) - .036, n) - .0092)
        return np.minimum(d, np.hypot(np.maximum(np.abs(y - .292) - .006, 0), np.maximum(r - .018, 0)) - .006) * hk
    bm = K.metal('bell', k0=-.02)
    def paint(t): P = t['P']; q = loc(P); y = q[:, 1]; c = bm(t); run = sst(.50, .68, .7 * noise(P * [1, .16, 1], 46) + .22 * sst(.6, .1, t['ao']) + .16 * noise(P, 90)); return mix(c, tone(K.value(t) + .04, 'verdigris'), .85 * np.clip(run + .5 * np.exp(-((y - .030) / .012) ** 2) * sst(.3, .6, noise(P, 30)), 0, 1) * sst(.5, .0, np.clip(t['cv'], 0, 1)))
    lo, hi = around([BO + tl @ A([0, y, 0]) * hk for y in (0, .28)], .215 * hk); K.add('jack_bell', f, lo, hi, 2000, wH, paint, h=.0050, res=1.3, stuff={'verdigris': 'fired'})
    C = curve([H(-.150, .070, -.110), H(-.222, .080, -.100), H(-.262, .145, -.070), H(-.262, .225, -.035), H(-.240, .255, -.015)], 24); hc = H(-.208, .228, -.006); ax = nrm(A([1., -.10, .02]))
    def ham(P): T, O, D = along(P, C); d = np.sqrt((O * O).sum(1)) - prof(T, [(0, .012), (.5, .0085), (1, .0085)]) * hk; q = P - hc; h = q @ ax; r = np.linalg.norm(q - h[:, None] * ax, axis=1); d = np.minimum(d, smax(r - prof(h / hk, [(-.052, .030), (-.040, .036), (-.022, .026), (.022, .026), (.036, .036), (.046, .032)]) * hk, np.abs(h + .003) - .049 * hk, .004)); return np.minimum(d, ell(P, H(-.150, .068, -.110), A([.022, .022, .022]) * hk))
    lo, hi = around(np.concatenate([C, [hc]]), .062); K.add('jack_hammer', ham, lo, hi, 460, wH, K.metal('steel', k0=-.08), h=.0046, res=1.1)
