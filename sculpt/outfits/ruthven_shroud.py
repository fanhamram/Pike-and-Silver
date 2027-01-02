"""Ruthven as they buried him. A rich Englishman of his time went into the ground in a winding sheet of fine linen, gathered above the head and below the feet and tied there in a knot, as the brasses on their
tombs show it, and his friends laid sprigs of rosemary on him, for remembrance. When the dead of Santorini would not lie still, people said so: a man had to be found whole in his grave, his sheet
bitten and bloody, before the priests would burn him. This one untied the lower knot and left the upper one. The linen is torn and has earth on it, his feet and his arm are wrapped in strips of it, and the rosemary
is still pinned to his breast with a mourning ribbon."""
from outfit import *
import ruthven as R
RAMPS.update({'grave linen': ['1e1b34', '4a4662', '817c8a', 'b0aaa4', 'd2ccbc', 'eae6d8', 'ffffff'], 'earth': ['150c10', '301e1e', '52382e', '7a5a44', 'a28464', 'ccb494', 'f0e6d2'], 'old cloth': ['1c1828', '3e384a', '686068', '948a80', 'b8ae98', 'd8d0ba', 'f4f0e2'], 'tarnish': ['14141c', '2c3030', '4c5248', '747a62', '9ca080', 'c8caa8', 'f0f0dc'], 'rosemary': ['0c1a24', '183638', '2c5648', '4a7a58', '78a07a', 'b0caa8', 'e6f0dc'], 'mourning': ['06050c', '100e18', '1a1826', '2c2a3c', '484660', '7c7c98', 'c4c6d8']})
MATERIAL.update({'grave linen': 'linen', 'earth': 'linen', 'old cloth': 'linen', 'tarnish': 'gold', 'rosemary': 'leaf', 'mourning': 'damask'})

def build():
    K = dress('ruthven', ['hat', 'anchor', 'plume', 'collar', 'wing?', 'cuff?', 'lace?', 'band', 'chain', 'whistle', 'coat', 'buttons', 'boot?', 'ribbon', 'lovelock']); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py
    dye(K, ['doublet'], ivory='old cloth', gilt='tarnish'); dye(K, ['hose?'], ivory='old cloth', gilt='tarnish'); dye(K, ['sash', 'tails'], blood='mourning', gilt='tarnish'); dye(K, ['sleeve?'], navy='grave linen'); dye(K, ['handR'], kid='grave linen'); dye(K, ['hilt'], gilt='tarnish', blood='mourning')
    HEM_Y, HIP_Y = R.HEM_Y, R.HIP_Y; R.bare_shoulders(K)
    def soiled(t, c, more=0.):   # earth, most of it low down
        P = t['P']; k = value(t); n = .6 * noise(P, 9) + .4 * noise(P, 27); low = sst(1.12, .42, P[:, 1]) * .50 + .07 + more; c = mix(c, tone(k - .02, 'earth'), .80 * sst(.14, .50, low * (.25 + 1.2 * n))); return mix(c, c * [.80, .76, .70], .6 * sst(.55, .68, noise(P, 6)))
    def woven(t, k0=0., col='grave linen'): P = t['P']; k = value(t) + k0; return tone(k - .09 + .012 * np.sin(P[:, 1] * 620) + .10 * (noise(P * [1, .18, 1], 34) - .5) + .10 * (noise(P, 5) - .5), col)
    over(K, ['hose?'], lambda t, c: soiled(t, c, .06)); over(K, ['sleeve?'], lambda t, c: soiled(t, c, .10))
    # ------------------------------------------------------------ the sheet, thrown round him like a cloak. It hangs where his coat hangs, and the coat's bones carry it
    def open_(y): return prof(y, [(HEM_Y - .05, 1.10), (.60, .98), (.85, .82), (1.10, .64), (1.28, .48), (1.45, .34), (1.60, .20), (1.72, .12), (1.80, .30)])
    sec = lambda P: K.sec(P, .86); SHO = J['shoulder']
    def fold(th, y): v = np.clip((1.62 - y) / (1.62 - HEM_Y), 0, 1.1); a = np.abs(th); return (.014 + .050 * v) * np.sin(a * 8.5 + 1.2 + 1.6 * np.sin(y * 3.1 + th)) * sst(0, .2, v) + .014 * v * np.sin(th * 19 + 1 + 1.5 * np.sin(a * 2)) + .009 * np.sin(y * 22 + 5 * np.sin(a * 1.5 + .4)) * sst(1.15, 1.35, y)
    def outer(P):
        th, r = sec(P); y = P[:, 1]; d = (r - R.coat_r(y) - .012 - .034 * np.exp(-((y - 1.27) / .13) ** 2) - fold(th, y)) * .60; X = side(P); return blend(.06, d, np.where(y > 1.35, cap(X, py(.085, 1.512, -.014), SHO + [-.004, -.004, 0], .086, .100), 9.))
    def torn(th): return HEM_Y - .010 + .075 * np.abs((th * 2.1 + .3) % 1 - .5) * 2 + .060 * sst(.5, .8, noise(np.stack([th * 2, 0 * th, 0 * th + 3.], 1), 3.)) + .018 * np.abs((th * 9.3) % 1 - .5) * 2 + .020 * np.abs(np.sin(th * 23 + 2 * np.sin(th * 7)))
    RIPS = ((.95, .30), (1.75, .17), (2.45, .24), (-1.25, .22), (-2.05, .30), (-2.75, .15))
    def edge(P):
        th, r = sec(P); y = P[:, 1]; a = np.abs(th); h = y - torn(th); f = (a - open_(y)) * r + .007 * np.sin(y * 47 + 2 * np.sin(y * 19)); s = np.where(y < .98, (pi - a) * r - .004 - .050 * np.clip((.98 - y) / .6, 0, 1), 9.)
        rip = np.min([np.abs(th - c - .05 * np.sin(y * 21)) * r + .004 - .20 * np.maximum(HEM_Y + l - y, 0) for c, l in RIPS], 0); return np.minimum(np.minimum(f, s), np.where(y < HEM_Y + .34, rip, 9.)), h
    def sheet(P):
        y = P[:, 1]; d0 = outer(P); e, h = edge(P); m = np.minimum(e, h); d = np.abs(d0 + .007) - .0078; d = smax(d, -m * .8, .005); d = smax(d, y - 1.800, .01); return smax(d, np.where(y > 1.35, np.abs(P[:, 0]) - SHO[0] - .040, -1.), .012)
    def sheetp(t):
        P = t['P']; e, h = edge(P); m = np.minimum(e, h); inn = outer(P + t['N'] * .004) < outer(P); c = soiled(t, woven(t, -.10 * inn)); fr = sst(.020, .002, m) * sst(.35, .6, noise(P * [1, .15, 1], 260)); c = mix(c, c * [.62, .56, .56], .7 * fr); th, r = sec(P)
        bl = np.exp(-(((th - .42) * r / .030) ** 2 + ((P[:, 1] - 1.655) / .050) ** 2)) + .8 * np.exp(-(((th - .30) * r / .012) ** 2 + ((P[:, 1] - 1.57) / .060) ** 2)); return mix(c, tone(value(t) - .10, 'blood'), .85 * sst(.35, .55, bl * (.6 + .8 * noise(P, 40))) * ~inn)
    def rows(v): m = A([(a + b) / 2 for a, b in zip(R.SKIRT_V, R.SKIRT_V[1:])]); m = np.r_[-.06, m]; return np.stack([np.interp(v, m, np.eye(4)[i]) for i in range(4)], 1)
    top = lambda P: rows((HIP_Y - P[:, 1]) / (HIP_Y - HEM_Y))[:, 0]; sh = lambda x: lambda P: .55 * sst(.19, .27, P[:, 0] * x) * (P[:, 1] > 1.45)
    add('sheet', sheet, (-.52, HEM_Y - .04, -.49), (.52, 1.82, .44), 4700, Wt(Hips=lambda P: top(P) * sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: top(P) * sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]), UpperArm_L=sh(1), UpperArm_R=sh(-1), **K.skirt), sheetp, h=.0066, res=1.1)
    # ------------------------------------------------------------ and the other end of it over his head, with the knot still in it
    KN = A([0, .190, -.040]); KT = A([.016, .300, -.095]); ax = nrm(KT - KN)
    def head_(P): q = (P - HC) / hk; return q, blend(.075, ell(q, (0, .020, -.010), (.148, .158, .166)), cap(q, (0, .100, -.022), KN, .090, .026)), np.arctan2(q[:, 0], q[:, 2] + .03)
    def cowl(P):
        q, d, a = head_(P); near = sst(.02, .17, q[:, 1]); d = d - (.004 + .010 * near) * np.abs(np.sin(a * 5.5 + .8 * np.sin(q[:, 1] * 14))) - .004 * np.sin(a * 17 + q[:, 1] * 20) * near; n = cap(P, py(0, 1.50, -.012), HC + A([0, -.06, -.012]) * hk, .135, .118); n = n - .007 * np.sin(P[:, 1] * 78 + 3.5 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 1.5 + .5)); return blend(.060, d * hk * .85, n * .85, np.maximum(outer(P) - .012 - .010 * np.sin(np.arctan2(P[:, 0], P[:, 2] + .03) * 9 + 1), P[:, 1] - 1.80))
    def face_(P): q = (P - HC) / hk; x = np.abs(q[:, 0]); return q[:, 2] - .078 - .85 * np.maximum(-.050 - q[:, 1], 0) - .30 * np.maximum(q[:, 1] - .02, 0) + 1.5 * np.maximum(x - .098, 0) * sst(-.130, -.085, q[:, 1]), q
    def rim(P): f, q = face_(P); return np.minimum(-f, 9.), q   # how far inside the edge that frames his face
    def low(P): th = np.arctan2(P[:, 0], P[:, 2] + .03); return P[:, 1] - 1.545 - .030 * np.sin(th * 2 + .8) - .045 * np.abs((th * 1.9 + .2) % 1 - .5) * 2 - .012 * np.abs((th * 7.3) % 1 - .5) * 2 - .050 * sst(.10, .30, np.abs(P[:, 0]))
    def hood(P):
        e, q = rim(P); under = q[:, 1] < -.135; v = np.maximum(-.135 - q[:, 1], 0); op = np.where(under, np.where(q[:, 2] > 0, np.abs(q[:, 0]) - .062 - .28 * v + .010 * np.sin(q[:, 1] * 40), 9.), e); d = np.abs(cowl(P) - .006) - .0080 - .0045 * np.exp(-((op - .012) / .010) ** 2); return smax(smax(d, -op * .8, .006), -low(P) * .7, .006)
    def hoodp(t): P = t['P']; e, q = rim(P); inn = cowl(P) < .004; c = soiled(t, woven(t, .02 - .18 * inn), .04); tr = np.exp(-((q[:, 1] - KN[1] + .012) / .016) ** 2); c = mix(c, c * [.60, .55, .60], .6 * tr); bl = np.exp(-(((P[:, 0] - .105) / .030) ** 2 + ((P[:, 1] - 1.700) / .055) ** 2)) + .9 * np.exp(-(((P[:, 0] - .085) / .014) ** 2 + ((P[:, 1] - 1.60) / .060) ** 2)); return mix(c, tone(value(t) - .08, 'blood'), .88 * sst(.35, .55, bl * (.6 + .8 * noise(P, 40))) * ~inn * (P[:, 2] > 0))
    hd = lambda P: sst(HC[1] - .20, HC[1] - .11, P[:, 1]); nk = lambda P: sst(1.72, 1.80, P[:, 1]) * (1 - hd(P)); shl = lambda x: (lambda P: .55 * sst(.19, .29, P[:, 0] * x)); wh = Wt(Head=hd, Neck=nk, Chest=lambda P: (1 - nk(P)) * (1 - hd(P)) * (1 - .55 * sst(.19, .29, np.abs(P[:, 0]))) + 1e-3, UpperArm_L=shl(1), UpperArm_R=shl(-1))
    add('hood', hood, A([-.42, 1.46, -.34]), A([.42, HC[1] + .215 * hk, .32]), 2900, wh, hoodp, h=.0062, res=1.3)
    def tq(P): q = (P - HC) / hk - KN; s = q @ ax; o = q - s[:, None] * ax; a = np.arctan2(o[:, 0], o[:, 2]); return s, np.linalg.norm(o, axis=1), a
    def tuft(P): s, r, a = tq(P); R_ = prof(s, [(-.03, .030), (.0, .024), (.025, .034), (.07, .058), (.125, .080)]) * (1 + .20 * np.sin(a * 6 + 1) * sst(.0, .06, s)); d = smax(np.abs(r - R_ * .88) * .7 - .0062 - .016 * sst(.03, .0, s), s - .098 - .020 * np.sin(a * 3 + .6) - .008 * np.sin(a * 11), .004); cord = np.hypot((r - .034) * .9, np.abs(np.abs(s) - .0075)) - .0085; return np.minimum(smax(d, -.03 - s, .01), cord) * hk * .85
    def tuftp(t): s, r, a = tq(t['P']); k = value(t); return mix(soiled(t, woven(t, .0 - .16 * (r < .05) * (s > .05)), .0), tone(k - .02 + .12 * np.sin(a * 14 + s * 500), 'mourning'), sst(.019, .016, np.abs(s)) * (r > .026))
    wt = Wt(Head=lambda P: sst(.05, .0, tq(P)[0]) + 1e-3, Hat=lambda P: sst(.0, .05, tq(P)[0])); M = HC + (KN + ax * .05) * hk; add('knot', tuft, M - .145, M + .145, 1000, wt, tuftp, h=.0048, res=1.25)
    for x, l in ((1, 1.), (-1, .75)): a = lambda d, r_, x=x: HC + (KN + A([.62 * r_ * x, -d, .78 * r_ + .010])) * hk; ribbon(K, 'cord%d' % (x > 0), [a(0, .036), a(.018, .066), a(.050 * l, .096), a(.085 * l, .122), a(.120 * l, .140)], (x * .62, .45, .78), .0125, 'mourning', Wt(Head=1), 170)
    clip(K, ['hair'], lambda P: np.where(P[:, 1] > 1.62, cowl(P) + .010, -1.), .004)
    # ------------------------------------------------------------ strips of linen round his arms, and his legs and feet
    def wound(t, a, turns, L): return (t * turns + a / (2 * pi)) % 1   # where in a turn of the strip a place is
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); El, Wr, Kn, An = [J[k] * m for k in ('elbow', 'wrist', 'knee', 'ankle')]; F, Q = Limb(El, Wr), Limb(Kn, An); fa, ha, sh_, ft = 'Forearm_' + s, 'Hand_' + s, 'Shin_' + s, 'Foot_' + s
        def strips(P, F=F, x=x): t, r, a = F(P); w = wound(t, a * x, 7.5, F.L); return smax((r - prof(t, [(.10, .074), (.45, .066), (.80, .050), (.95, .047), (1.12, .050)]) - .0085 * (w ** 1.5) - .002 * np.sin(t * 40 + a)) * .80, np.maximum(.10 - t, t - 1.10) * F.L, .008)
        def stripsp(t, F=F, x=x): u, r, a = F(t['P']); w = wound(u, a * x, 7.5, F.L); c = soiled(t, woven(t, .02 - .22 * sst(.16, .0, w)), .12); return c
        add('wrist' + s, strips, *around([F.at(.1), F.at(1.1)], .095), 620, Wt(**{fa: lambda P, F=F: sst(1.08, .90, F(P)[0]) + .02, ha: lambda P, F=F: .9 * sst(.90, 1.08, F(P)[0])}), stripsp, h=.0050, res=1.15)
        def fringe(P, F=F): t, r, a = F(P); R_ = prof(t, [(.0, .092), (.35, .108), (.60, .118)]) + .006 * np.cos(a * 4 + 1); e = (.50 + .07 * np.sin(a * 2 + .5) + .05 * np.abs(((a * 1.9) % 1) - .5) * 2 - t) * F.L; return smax(np.abs((r - R_) * .8) - .0062, np.maximum(-e, (.0 - t) * F.L), .004)   # the torn end of his sleeve
        add('fringe' + s, fringe, *around([F.at(-.05), F.at(.68)], .135), 520, Wt(**{fa: 1}), lambda t, F=F: soiled(t, woven(t, np.where(F(t['P'])[1] < .100, -.08, .0)), .08), h=.0054)
        fo = A([An[0], 0, An[2]]); tu = nrm(A([.15 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu) * x
        def fl(P, fo=fo, tu=tu, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu
        def turns(P, Q=Q, fl=fl, x=x): t, r, a = Q(P); u, v, z = fl(P); on = sst(.16, .07, v) * sst(-.03, .05, z); return np.where(on > .5, (z * 24 + .35 * u / .05) % 1, wound(t, a * x, 9.5, Q.L))
        def foot(P, Q=Q, fl=fl):
            t, r, a = Q(P); w = turns(P); b = smax((r - prof(t, [(-.14, .080), (.02, .076), (.22, .080), (.40, .074), (.70, .053), (.95, .047), (1.1, .050)]) - .0085 * w ** 1.5) * .82, np.maximum(-.13 - t, t - 1.12) * Q.L, .01); u, v, z = fl(P)
            wd = prof(z, [(-.085, .032), (-.02, .040), (.08, .050), (.165, .053), (.230, .046), (.262, .030)]); hg = prof(z, [(-.09, .09), (0, .125), (.07, .092), (.15, .060), (.23, .042), (.262, .030)]); X = np.stack([(u + .004) / wd, np.maximum(v - .020, -.025) / hg, (z - .084) / .176], 1); f = (np.sum(np.abs(X) ** 2.6, 1) ** (1 / 2.6) - 1) * .046 - .0060 * w ** 1.5
            toe = np.min([ell(np.stack([u, v, z], 1), (c, .020, .236 - .55 * abs(c + .022)), (.0135 if i else .0175, .0150, .030)) for i, c in enumerate((-.032, -.008, .011, .028, .043))], 0); return smax(np.minimum(blend(.028, b, smax(f, z - .208, .01)), toe), -v, .004)
        def footp(t, Q=Q, fl=fl): w = turns(t['P']); u, v, z = fl(t['P']); k = value(t); c = soiled(t, woven(t, .02 - .24 * sst(.16, .0, w)), .10); sk = tone(k + .02, 'pallor') * [.94, .90, .94]; nail = sst(.006, .002, np.abs(z - .252 + .55 * np.abs(u + .022))) * (v > .022); return mix(c, mix(sk, tone(k - .25, 'raven'), nail), sst(.205, .211, z) * (v < .07))
        lo, hi = around([Q.at(-.13), fo - tu * .09, fo + tu * .27], .10); lo[1] = -.02; add('foot' + s, foot, lo, hi, 1250, Wt(**{sh_: lambda P: sst(.095, .180, P[:, 1]), ft: lambda P: sst(.180, .095, P[:, 1])}), footp, h=.0056, res=1.05)
    # ------------------------------------------------------------ rosemary on his breast, tied with black ribbon
    z = np.linspace(.42, .05, 500); on = lambda x, y, o: A([x, y, z[int(np.argmax(np.minimum(outer(np.stack([0 * z + x, 0 * z + y, z], 1)), 9) < 0))] + o]); B0 = on(.120, 1.560, .022); wc = Wt(Chest=1)
    for i, (dx, l, o) in enumerate(((-.045, .165, .012), (.010, .190, .020), (.060, .150, .010))): bough(K, 'rosemary%d' % i, [B0 - [dx * .35, .050, .002], B0 + [0, .0, o * .4], B0 + [dx * .6, l * .55, o * .3 - .010], on(.120 + dx, 1.560 + l * .84, .018)], .030, wc, 420, snow=-9., dens=44., col='rosemary', lean=.5)
    flowers(K, 'rosemaryflowers', [(on(.120 + a, 1.560 + b, .036), (.15, .3, 1.), .0135, 'violet' if i % 2 else 'corn') for i, (a, b) in enumerate(((-.030, .085), (-.006, .120), (.020, .070), (.042, .098), (.008, .155), (-.012, .050)))], wc, 60)
    bow = B0 + [0, -.006, .012]
    for i, x in enumerate((1, -1)): ribbon(K, 'mourning%d' % i, [bow, bow + [.030 * x, .016, .016], bow + [.052 * x, .004, .012], bow + [.034 * x, -.012, .010], bow + [.004 * x, -.002, .008]], (0, .25, 1.), .0110, 'mourning', wc, 150); ribbon(K, 'mourningend%d' % i, [bow, bow + [.014 * x, -.040, .010], bow + [.026 * x, -.085, .006], bow + [.030 * x, -.125 - .02 * i, .000]], (0, .2, 1.), .0115, 'mourning', wc, 130)
    add('mourningknot', lambda P: ell(P, bow + [0, 0, .010], (.0150, .0135, .0115)), bow - .03, bow + .035, 90, wc, lambda t: tone(value(t) + .04, 'mourning'), h=.0042)
    return K
