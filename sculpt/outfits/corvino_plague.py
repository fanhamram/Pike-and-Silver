"""Corvino as a plague doctor. Charles de Lorme, physician to the king of France, designed the suit in 1619: a long coat of waxed cloth or goatskin, a hood tucked under it,
gloves, a flat black hat, and a mask with round glass eyes and a beak half a foot long, stuffed with herbs and vinegar sponges against the bad air. Raven is what his name means, so
the beak suits him. His powder charges have become medicines on a strap across his chest, and a brass censer swings from his belt."""
from outfit import *
RAMPS.update({'waxed': ['05060b', '0f1119', '1c1f2b', '2e3240', '464b5c', '747a8c', 'c8cedc'], 'goatskin': ['1c0c0c', '42231a', '6e4128', '9a663c', 'c49058', 'e6bf88', 'fbe9c4'], 'oxblood': ['18040a', '380814', '620f1e', '8c1a28', 'b03236', 'd86a5c', 'f8c0a8'], 'potion': ['04241c', '0a5a34', '18a04c', '4ade70', '9cf8a0', 'd8ffd4', 'ffffff'], 'glass eye': ['02181c', '06484c', '0e8480', '30c8b4', '84f0d8', 'd0fff2', 'ffffff']})
MATERIAL.update({'waxed': 'leather', 'goatskin': 'leather', 'oxblood': 'wool', 'potion': 'ice', 'glass eye': 'ice'})

def build():
    K = dress('corvino', ['plate', 'shirt', 'ruff', 'strap', 'cape', 'rose?', 'dagger', 'mask', 'tie', 'stopper', 'hose', 'bag', 'cords', 'helmet', 'nape', 'peak', 'cheeks', 'pivots', 'roll?', 'sleeve?', 'fauld', 'tasset?', 'hangers?', 'garter?', 'flask', 'cord']); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, lambda x, y, z: A([x, y + K.up, z])
    dye(K, ['glove*', 'hand*'], kid='goatskin'); dye(K, ['breech*', 'seat'], trunk='waxed', lining='waxed', piping='waxed'); dye(K, ['calf*'], hose='waxed', band='waxed', piping='waxed', ribbon='waxed'); dye(K, ['shoe*'], shoe='jet', ribbon='jet', hose='jet', piping='jet', band='jet'); dye(K, ['belt', 'buckle', 'sword', 'guard'], gilt='gold', leather='goatskin')
    gold = K.metal('gold'); wax = K.cloth('waxed', k0=.03, sheen=.05); hide = K.cloth('goatskin')
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    # ------------------------------------------------------------ the coat: close above the belt, buttoned down the front, split in front and behind so that each half goes with its leg
    tp = [(.98, .222), (1.05, .186), (1.12, .180), (1.24, .228), (1.36, .252), (1.45, .236), (1.52, .168), (1.58, .108)]
    def torso(P): th, r = sec(P); return blend(.05, (r - prof(P[:, 1] - dy, tp)) * .80, cap(side(P), py(.09, 1.47, -.01), J['shoulder'] + [-.01, -.005, 0], .070, .086))
    def coat(P): th, r = sec(P); y = P[:, 1] - dy; x = P[:, 0]; d = torso(P) + .0035 * np.sin(y * 62 + 2.5 * np.sin(th * 2)) * sst(1.20, 1.08, y) - .006 * sst(.004, -.004, np.abs(x + .030) - .030) * (P[:, 2] > 0); return smax(d, np.maximum(y - 1.58, 1.02 - y), .012)
    add('coat', coat, py(-.38, 1.0, -.25), py(.38, 1.60, .27), 1150, wT, lambda t: (lambda P, c: mix(c, c * [.4, .38, .45], .8 * np.exp(-((P[:, 0] + .060) / .004) ** 2) * (P[:, 2] > 0)))(t['P'], wax(t)), h=.0060, res=1.2)
    FL = .84; RS = [(.20, .392), (.35, .366), (.55, .330), (.75, .298), (.92, .264), (1.04, .214), (1.12, .188), (1.20, .180)]; hem = .250
    def kq(P): th = np.arctan2(P[:, 0], P[:, 2] / FL); r = np.hypot(P[:, 0], P[:, 2] / FL); y = P[:, 1]; v = np.clip((1.14 - y) / .9, 0, 1.2); R = prof(y, RS) + v * (.022 * np.sin(th * 7 + .9) + .009 * np.sin(th * 16 + 1)); gap = np.where(P[:, 2] > 0, .002 + .085 * np.clip(v - .12, 0, 1), .002 + .075 * np.clip(v - .30, 0, 1)); return th, r, y, v, R, np.abs(P[:, 0]) - gap + 1. * (v < np.where(P[:, 2] > 0, .10, .28)), y - hem - .015 * np.sin(th * 4 + 1)
    def skirt(P): th, r, y, v, R, e, h_ = kq(P); lip = .004 * np.exp(-((np.minimum(e, h_) - .010) / .008) ** 2); return smax(smax(np.abs((r - R) * .80) - .0085 - lip, np.maximum(-e, -h_), .005), y - 1.155, .006)
    def skirtp(t): th, r, y, v, R, e, h_ = kq(t['P']); inn = sst(.1, -.2, (t['N'] * nrm(t['P'] * [1, 0, 1])).sum(1)); k = value(t); c = mix(wax(t), tone(k + .02, 'oxblood'), inn); m = np.minimum(e, h_); st = sst(.0030, .0016, np.abs(m - .022)) * (np.sin((y + th * .3) * 420) > -.1) * (1 - inn); c = mix(c, tone(k + .24, 'waxed'), .8 * st); mud = sst(.34, .0, h_ + .10 * noise(t['P'], 16)) * .55; return mix(c, tone(k - .02, 'hazel' if 'hazel' in RAMPS else 'leather'), mud * sst(.45, .65, noise(t['P'], 24)) * (1 - inn))
    ky = J['knee'][1]
    def half(x): return lambda P: sst(-.05, .05, P[:, 0] * x)
    dn = lambda P: .88 * sst(1.12, .78, P[:, 1]); sh = lambda P: .55 * sst(ky + .06, ky - .26, P[:, 1])
    add('coatskirt', skirt, (-.47, .20, -.42), (.47, 1.24, .42), 3200, Wt(Hips=lambda P: 1 - dn(P), **{b + s: (lambda P, x=x, q=q: dn(P) * half(x)(P) * (sh(P) if q else 1 - sh(P))) for s, x in (('L', 1), ('R', -1)) for b, q in (('Thigh_', 0), ('Shin_', 1))}), skirtp, h=.0068, res=1.1)
    z = np.linspace(.34, 0, 260); B = []
    for y in np.arange(1.19, 1.49, .052) + dy: B.append([-.030, y, z[int(np.argmax((lambda P: coat(P) - .004)(np.stack([0 * z - .030, 0 * z + y, z], 1)) < 0))]])
    B = A(B); add('coatbuttons', lambda P: np.min([ell(P, b, (.0135, .0135, .0095)) for b in B], 0), B.min(0) - .03, B.max(0) + .03, 360, wT, gold, h=.0040)
    # ------------------------------------------------------------ the hood with its collar over the shoulders, the mask and its beak
    MC = py(0, 1.60, -.01)
    def ho(P): q = P - MC; return np.sqrt((q[:, 0] / .375) ** 2 + (np.minimum(q[:, 1], 0) / .255) ** 2 + (q[:, 2] / .300) ** 2), np.arctan2(q[:, 0] / .375, q[:, 2] / .300)
    def skull_(P): q = (P - HC) / hk; return blend(.03, ell(q, (0, .022, -.014), (.122, .146, .142)), ell(q, (0, -.070, .020), (.094, .090, .104))) * hk
    def cowl(P): return blend(.050, blend(.03, torso(P), cap(side(P), J['shoulder'] + [-.01, -.005, 0], J['elbow'], .096, .080)) - .014, cap(P, py(0, 1.50, -.01), HC + A([0, -.06, 0]), .085, .088), skull_(P))
    def hood(P): e, a = ho(P); w = .0045 * np.sin(a * 9 + 1) * sst(.55, .95, e) + .004 * np.sin(P[:, 1] * 90 + 3 * np.sin(a * 2)) * np.exp(-((P[:, 1] - 1.60 - dy) / .05) ** 2); d = np.abs(cowl(P) - .006 - w - .005 * np.exp(-((e - .97) / .03) ** 2)) - .0085; return smax(d, (e - 1 - .02 * np.cos(a * 5)) * .22, .006)
    def seam(c, k, d, s, col='goatskin'): c = mix(c, c * [.46, .36, .38], .8 * sst(.0036, .0014, np.abs(d))); return mix(c, tone(k + .26, col), .9 * sst(.0026, .0014, np.abs(np.abs(d) - .0075)) * (np.sin(s) > .0))
    def hoodp(t): P = t['P']; e, a = ho(P); k = value(t); c = hide(t); q = (P - HC) / hk; c = seam(c, k, q[:, 0] * (q[:, 1] > -.12) * (q[:, 2] < .1) + 9 * ~((q[:, 1] > -.12) * (q[:, 2] < .1)), (q[:, 1] + q[:, 2]) * 260); c = seam(c, k, (e - .93) * .27, a * 90); inn = cowl(P) < .004; return np.where(inn[:, None], tone(k - .2, 'goatskin'), c)
    hd = lambda P: sst(HC[1] - .20, HC[1] - .12, P[:, 1]); nk = lambda P: sst(1.53 + dy, 1.61 + dy, P[:, 1]) * (np.hypot(P[:, 0], P[:, 2]) < .17); shl = lambda x: (lambda P: .55 * sst(.60, 1.05, ho(P)[0]) * sst(.14, .28, P[:, 0] * x))
    add('hood', hood, py(-.42, 1.30, -.34), A([.42, HC[1] + .20 * hk, .34]), 2400, Wt(Head=hd, Neck=lambda P: nk(P) * (1 - hd(P)), Chest=lambda P: (1 - nk(P)) * (1 - hd(P)) + 1e-3, UpperArm_L=shl(1), UpperArm_R=shl(-1)), hoodp, h=.0062, res=1.3)
    BK = curve([(0, -.010, .080), (0, -.008, .150), (0, -.022, .225), (0, -.060, .300), (0, -.118, .360), (0, -.168, .390)], 40); br = [(0, .078), (.18, .067), (.40, .048), (.65, .031), (.88, .015), (1, .006)]
    def bk(P): q = (P - HC) / hk; T, O, D = along(q * [1.16, 1, 1], BK); up = np.cross(D, [1., 0, 0]); return q, T, O, (O * up).sum(1)
    def mask(P):
        q, T, O, s = bk(P); r = np.linalg.norm(O, axis=1); d = r - prof(T, br) - .003 * np.exp(-((s * np.sign(-1) - .004) / .004) ** 2) * (np.abs(O[:, 0]) > .3 * r) * (T > .12); X = side(q); pl = smax(np.abs(ell(q, (0, .006, -.010), (.131, .140, .156))) - .008, np.maximum(.045 - q[:, 2], np.maximum(np.abs(q[:, 1] - .004) - .078, X[:, 0] - .112)), .010); d = blend(.020, pl, d)
        ax = nrm(A([.42, .06, .90])); E = X - [.058, .034, .124]; h_ = E @ ax; rr = np.linalg.norm(E - h_[:, None] * ax, axis=1); cup = smax(rr - .0400, np.abs(h_ + .004) - .020, .004); cup = smax(cup, -smax(rr - .0285, -h_ - .004, .002), .002); d = np.minimum(d, cup); lens = np.maximum(rr - .030, np.abs(h_ + .0005) - .004) ; d = np.minimum(d, np.minimum(lens, ell(np.stack([rr, h_], 1) @ np.array([[1, 0, 0], [0, 1, 0]]), (0, .002, 0), (.029, .0085, .1))))
        nos = np.hypot((X[:, 0] - .030) * 1., 0) * 0 + 9; return np.minimum(d, nos) * hk * .9
    def maskp(t):
        P = t['P']; q, T, O, s = bk(P); k = value(t) + .02; c = tone(k - .03, 'goatskin') * [1.0, .94, .90]; bb = (q[:, 2] > .150); lo_ = np.abs(O[:, 0]); c = seam(c, k, np.where(bb, q[:, 0], 9.) * (s * -1 < 9), T * 210); mo = np.abs(s + .30 * prof(T, br)); c = mix(c, c * [.30, .22, .26], .9 * sst(.0042, .0018, mo) * bb * (T > .22)); c = mix(c, c * [.62, .5, .5], .6 * sst(.75, 1., T))
        X = side(q); ax = nrm(A([.42, .06, .90])); E = X - [.058, .034, .124]; h_ = E @ ax; rr = np.linalg.norm(E - h_[:, None] * ax, axis=1); cup = sst(.0425, .0412, rr) * (np.abs(h_ + .004) < .0225); c = mix(c, c * [.4, .3, .32], .7 * sst(.050, .042, rr) * (q[:, 2] > .05)); c = mix(c, gold(t), cup); gl = sst(.0285, .0275, rr) * (h_ > -.006) * (h_ < .0125); g = tone(.30 + .45 * np.clip(-E[:, 1] / .028, -.6, 1) * .5 + .5 * sst(.010, .004, np.hypot(E[:, 0] + .008, E[:, 1] - .012)), 'glass eye'); c = mix(c, g, gl)
        for f, r_ in ((.50, .009), (.58, .008), (.66, .007)): i = int(f * 39); c = mix(c, A([.03, .01, .02]), sst(r_ * .55, r_ * .38, np.hypot((q - BK[i]) @ nrm(BK[i + 1] - BK[i]), s - .012)) * (lo_ > .01))
        return glow(c, .55 * gl)
    add('beakmask', mask, H(-.16, -.21, .0), H(.16, .12, .44), 2400, Wt(Head=1), maskp, h=.0040, res=2.2, stuff={'goatskin': 'hide'})
    def sq(P): q = (P - HC) / hk; return q, q[:, 1] - .030 + .10 * (q[:, 2] - .06)
    add('straps', lambda P: (lambda q, y: smax(np.abs(ell(q, (0, .022, -.014), (.122, .146, .142)) - .024) - .0065, np.maximum(np.abs(y) - .013, q[:, 2] - .085), .004) * hk)(*sq(P)), H(-.17, -.04, -.20), H(.17, .09, .12), 420, Wt(Head=1), K.cloth('oxblood'), h=.0050, stuff={'oxblood': 'leather'})
    # ------------------------------------------------------------ the hat, and two feathers of his own bird
    RHt = turnm(.02, -.10, .05); HO = H(.0, .100, -.022); hl = lambda P: (P - HO) @ RHt / hk
    def hq(P): q = hl(P); th = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2]); return q, th, r, q[:, 1]
    def hat(P): q, th, r, y = hq(P); R = .240 + .007 * np.sin(th * 2 + 1); by = .010 - .022 * sst(.15, .24, r) + .020 * np.cos(2 * th) * -sst(.16, .24, r) + .008 * np.sin(th * 3) * sst(.17, .24, r); d = smax((np.abs(y - by) - .0085 - .005 * np.exp(-((r - R + .010) / .008) ** 2)) * .85, np.maximum(r - R, .09 - r), .010); cr = smax(r - prof(y, [(-.02, .153), (.05, .152), (.12, .143), (.15, .132)]) + .003 * np.sin(y * 50 + 3 * np.sin(th)), np.maximum(y - .128 + .016 * np.exp(-(r / .05) ** 2), -.01 - y), .028); return blend(.012, d, cr) * hk * .9
    def hatp(t): q, th, r, y = hq(t['P']); k = value(t) - .01; c = tone(k + .02 * np.sin(r * 120), 'jet'); b = sst(.027, .024, np.abs(y - .038)) * (r < .165) * (r > .12); return dark(mix(c, tone(k + .06, 'oxblood'), b), b, .4)
    add('doctorhat', hat, HO - .36 * hk, HO + .36 * hk, 1500, Wt(Head=1), hatp, h=(.0062, .0050, .0062), res=1.15, stuff={'oxblood': 'damask'})
    for i, (a, L, tl) in enumerate([(-1.75, .32, .32), (-1.98, .26, .18)]): p0 = A([np.sin(a) * .150, .035, np.cos(a) * .150]); d = A([np.sin(a) * tl, .62, np.cos(a) * .35 - .55]); W_ = lambda p: HO + (A(p) @ np.linalg.inv(RHt)) * hk; feather(K, 'ravenfeather%d' % i, [W_(p0), W_(p0 + d * L * .35), W_(p0 + d * L * .72 + [0, -.012, 0]), W_(p0 + d * L + [0, -.045, -.03])], .030, 'jet', Wt(Head=1), 420, lean=.18)
    # ------------------------------------------------------------ sleeves with deep cuffs over the gloves
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr)
        def slv(P, U=U, F=F): t, r, th = U(P); a = smax((r - prof(t, [(-.30, .060), (-.10, .098), (.15, .104), (.5, .097), (.9, .088), (1.15, .082)]) * (1 + .035 * np.sin(t * 26 + 2.2 * np.sin(th)) * sst(.5, .9, t))) * .82, np.maximum(-.30 - t, t - 1.10) * U.L, .02); t, r, th = F(P); return blend(.025, a, smax((r - prof(t, [(-.15, .080), (.1, .088), (.5, .086), (.7, .084)]) * (1 + .04 * np.sin(t * 24 + 2 * np.sin(th)) * sst(.4, .1, t))) * .82, np.maximum(-.12 - t, t - .66) * F.L, .010))
        W = Wt(**{ua: lambda P, U=U, F=F: sst(.14, -.14, F(P)[0]) * sst(-.35, .05, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.14, .14, F(P)[0]), 'Chest': lambda P, U=U: 1.2 * sst(.06, -.25, U(P)[0])})
        lo, hi = around([U.at(-.3), El, F.at(.7)], .13); add('coatsleeve' + s, slv, lo, hi, 760, W, wax, h=.0058)
        def cuff(P, F=F): t, r, th = F(P); return smax(np.abs((r - prof(t, [(.34, .116), (.55, .106), (.74, .096)]) - .004 * np.sin(th * 3 + 1)) * .85) - .0075 - .003 * np.exp(-((t - .37) / .02) ** 2), np.maximum(.35 - t, t - .72) * F.L, .006)
        lo, hi = around([F.at(.3), F.at(.75)], .14); add('coatcuff' + s, cuff, lo, hi, 420, Wt(**{fa: 1}), lambda t, F=F: (lambda u, r, th: dark(mix(wax(t), gold(t), sst(.013, .011, np.hypot(((th * 2 / pi) % 1 - .5) * pi / 2 * .10, (u - .54) * F.L))), sst(.016, .013, np.hypot(((th * 2 / pi) % 1 - .5) * pi / 2 * .10, (u - .54) * F.L)), .2))(*F(t['P'])), h=.0054)
    # ------------------------------------------------------------ medicines on a strap, and the censer
    def on(th, y, out): r = prof(A([y]), tp)[0] + out; return py(r * np.sin(th), y, r * .8 * np.cos(th))
    SA = curve([on(1.25, 1.475, .030), on(.85, 1.42, .026), on(.45, 1.345, .024), on(.0, 1.25, .024), on(-.5, 1.165, .024), on(-1.1, 1.10, .026), on(-1.8, 1.08, .030), on(-2.5, 1.16, .026), on(-3.1, 1.28, .026), on(-3.7, 1.39, .026), on(-4.3, 1.46, .028), on(1.25 - 2 * pi, 1.475, .030)], 80); rad = lambda P: nrm(P * [1, .2, 1] - [0, .2 * 1.2, 0])
    lo, hi = around(SA, .05); add('medicinestrap', lambda P: strip(P, SA, rad, .024, .0075)[0] * .9, lo, hi, 620, wT, lambda t: (lambda d, T, s: seam(tone(value(t) + .02, 'oxblood'), value(t), np.abs(s) - .0235, T * 400, 'goatskin'))(*strip(t['P'], SA, rad, .024, .0075)), h=.0052, stuff={'oxblood': 'leather'})
    V = []
    for i, f in enumerate((.035, .095, .155, .215, .275, .335)): j = int(f * 79); n = rad(SA[j][None])[0]; V.append((SA[j] + n * .024 + A([0, -.022, 0]), n))
    def vials(P):
        d = np.full(len(P), 9.)
        for c, n in V: q = P - c; r = np.hypot(q[:, 0], q[:, 2]); d = np.minimum(d, smax(r - prof(q[:, 1], [(-.052, .014), (-.040, .0205), (.018, .0205), (.030, .0105), (.040, .0105), (.042, .0135), (.060, .0125)]), np.maximum(q[:, 1] - .060, -.050 - q[:, 1]), .005))
        return d
    def vialsp(t):
        q = t['P'][:, None] - A([c for c, _ in V])[None]; i = np.argmin(np.linalg.norm(q, axis=2), 1); y = q[np.arange(len(i)), i, 1]; k = value(t); c = np.zeros((len(i), 3))
        for j, col in enumerate(('potion', 'ruby2', 'potion', 'amber2', 'potion', 'ruby2')): m = i == j; c[m] = tone(k - .10, col)[m]
        c = glow(c, .35 * (y < .016)); c = mix(c, tone(k + .3, 'white'), .6 * sst(.006, .002, np.abs(y - .016))); return mix(c, tone(k + .05, 'goatskin'), y > .038)
    RAMPS['ruby2'] = ['30020e', '7a0420', 'c40c30', 'f03048', 'ff7878', 'ffc4b8', 'ffffff']; RAMPS['amber2'] = ['3a1402', '843a04', 'd07c0c', 'f8b428', 'ffdc70', 'fff4b8', 'ffffff']; MATERIAL['ruby2'] = MATERIAL['amber2'] = 'ice'
    VC = A([c for c, _ in V]); add('vials', vials, VC.min(0) - .08, VC.max(0) + .08, 1100, wT, vialsp, h=.0046, res=1.3)
    f0 = J['hips'] + A([-.250, .060, -.020]); fb = f0 + A([-.060, -.290, .050])
    def censer(P):
        q = P - fb; a = np.arctan2(q[:, 0], q[:, 2]); d = ell(q, (0, 0, 0), (.058, .056, .058)); d = np.minimum(d, smax(np.hypot(q[:, 0], q[:, 2]) - .064, np.abs(q[:, 1]) - .008, .004)); d = blend(.006, d, cap(q, (0, .05, 0), (0, .085, 0), .020, .010)); d = np.minimum(d, smax(np.hypot(q[:, 0], q[:, 2]) - .030, np.abs(q[:, 1] + .060) - .010, .004)); ho_ = np.hypot(((a * 7 / (2 * pi)) % 1 - .5) * 2 * pi / 7 * .05, np.abs(np.abs(q[:, 1]) - .028)) - .0115; d = smax(d, -np.maximum(ho_, .044 - np.linalg.norm(q, axis=1)), .003)
        C = np.linspace(fb + [0, .088, 0], f0, 11); u = nrm(f0 - fb); 
        for i in range(10): n = nrm(np.cross(u, A([1., 0, 0]) if i % 2 else A([0, 0, 1.]))); d = np.minimum(d, ring(P, (C[i] + C[i + 1]) / 2, n, .0125, .0036))
        return d
    def censerp(t): q = t['P'] - fb; r = np.linalg.norm(q, axis=1); e = sst(.050, .046, r); return glow(mix(gold(t), tone(.60 + .2 * noise(t['P'], 60), 'ember'), e), .9 * e)
    lo, hi = around([fb, f0], .085); add('censer', censer, lo, hi, 1300, Wt(Flask=1), censerp, h=.0044, res=1.3)
    return K
