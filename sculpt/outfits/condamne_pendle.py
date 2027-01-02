"""Condamne as one of the witches of Pendle, hanged in Lancashire in 1612. The woodcuts of those years give a witch what any Englishwoman wore to church: a black gown with a
stiff pointed bodice, a broad white collar and cuffs, and a tall felt hat. They give her a beast for a servant too, often an owl, and this one sits on the gallows post.
The noose stays. They were hanged as well, and she would not take it off."""
from outfit import *
RAMPS['crow'] = ['07060f', '12101f', '211e33', '35304c', '514a6a', '857d9c', 'cbc4da']; RAMPS['plum'] = ['1a0824', '34123e', '581f5e', '7f3280', 'a8529f', 'd18fc4', 'f4d4ec']; RAMPS['owl'] = ['1c1018', '40261e', '6e4428', '9c6a38', 'c8964e', 'e8c484', 'fbecc8']
MATERIAL.update(crow='wool', plum='wool', owl='feather')

def build():
    K = dress('condamne', ['bodice', 'straps', 'lace', 'sleeve*', 'forearm*', 'foot*', 'anklecord', 'cord?', 'knot']); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    body = inner(K, 'shirt', 'body'); drop(K, ['shirt']); dye(K, ['skirt'], wine='crow', rust='plum', black='plum'); dye(K, ['petticoat'], straw='plum', rust='crow', white='crow'); dye(K, ['leg*'], skin='plum'); slim(K, ['leg*'], .010); knees(K, ['skirt', 'petticoat'], .72)
    wT = Wt(Hips=lambda P: sst(1.13 + dy, 1.01 + dy, P[:, 1]), Spine=lambda P: sst(1.01 + dy, 1.13 + dy, P[:, 1]) * sst(1.33 + dy, 1.19 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.19 + dy, 1.33 + dy, P[:, 1]))
    # ------------------------------------------------------------ the gown: a stiff bodice that ends in a point, piped along its seams, with a row of buttons
    def gq(P): th, r = sec(P); y = P[:, 1] - dy; return th, r, y, 1.058 - .105 * np.exp(-(th / .30) ** 2) + .010 * np.cos(th * 2), np.abs(np.abs(th) - prof(y, [(.95, .10), (1.10, .24), (1.30, .50), (1.48, .78)]))
    def flare(y): return .036 * sst(1.115, .99, y)
    def gown(P): th, r, y, low, se = gq(P); d = np.abs(body(P) - .018 - flare(y) - .0045 * np.exp(-(se * r / .006) ** 2) * (np.abs(th) < 1.2) - .004 * np.exp(-((y - low - .008) / .008) ** 2)) - .0085; return smax(smax(d * .85, np.maximum(y - 1.515, low - y), .006), np.abs(P[:, 0]) - .165, .010)
    def gownp(t): th, r, y, low, se = gq(t['P']); k = value(t) - .03; c = tone(k, 'crow'); p = np.maximum(sst(.0055, .0035, se * r) * (np.abs(th) < 1.2), sst(.0140, .0110, y - low)); inn = (np.abs(th) < prof(y, [(.95, .10), (1.10, .24), (1.30, .50), (1.48, .78)])); c = mix(c, tone(k + .02, 'plum'), inn * (np.cos(th) > 0)); return dark(mix(c, tone(k + .16, 'silver'), p), p, .4)
    add('gown', gown, (-.25, .93 + dy, -.21), (.25, 1.54 + dy, .24), 1500, wT, gownp, h=.0050, res=1.25, stuff={'silver': 'linen', 'plum': 'damask'})
    z = np.linspace(.34, 0, 260); by = np.arange(1.005, 1.44, .047) + dy; B = A([[0, y, z[int(np.argmax((lambda P: body(P) - .030 - flare(P[:, 1] - dy))(np.stack([0 * z, 0 * z + y, z], 1)) < 0))]] for y in by])
    add('buttons', lambda P: np.min([ell(P, b, (.0115, .0115, .0085)) for b in B], 0), B.min(0) - .03, B.max(0) + .03, 420, wT, K.metal('silver'), h=.0036)
    # ------------------------------------------------------------ the collar, white linen edged with lace, under the noose
    def cq(P): th, r = sec(P); y = P[:, 1] - dy; R = np.hypot(P[:, 0], (P[:, 2] + .01) / .86); a = np.arctan2(P[:, 0], P[:, 2] + .01); return a, R, y, .178 + .008 * np.abs(np.sin(a * 11)) + .016 * np.cos(a) ** 2 - R
    def collar(P): a, R, y, e = cq(P); d = np.abs(body(P) - .0235 - .010 * sst(.07, .0, e) - .003 * np.sin(a * 13) * sst(.09, .02, e)) - .0055; d = smax(d * .8, -e, .005); d = smax(d, np.maximum(1.33 - y, y - 1.600 - .03 * np.cos(a)), .006); return smax(d, .004 + .30 * np.maximum(1.560 - y, 0) - np.abs(P[:, 0]) - 9 * (P[:, 2] < 0), .004)
    def collarp(t): a, R, y, e = cq(t['P']); k = value(t) + .02; c = tone(k, 'white'); u = a * 11 / pi; f = np.hypot((u % 1 - .5) * .046, e - .020); h_ = np.maximum(sst(.0046, .0032, f), (e < .036) * (e > .006) * sst(.0030, .0018, np.abs(f - .0100))); h_ = np.maximum(h_, sst(.0022, .0012, np.abs(e - .041))); return mix(c, tone(k - .36, 'white'), .9 * h_)
    add('collar', collar, (-.24, 1.33 + dy, -.22), (.24, 1.66 + dy, .25), 1300, Wt(Chest=lambda P: sst(1.60 + dy, 1.53 + dy, P[:, 1]) + .15, Neck=lambda P: sst(1.53 + dy, 1.60 + dy, P[:, 1])), collarp, h=.0048, res=1.4, stuff={'white': 'linen'})
    # ------------------------------------------------------------ the hat
    RH = turnm(.10, -.13, -.10); HO = H(.004, .088, -.018); hl = lambda P: (P - HO) @ RH / hk
    def hq(P): q = hl(P); th = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2] * .96); lean = .030 * np.clip(q[:, 1] / .3, 0, 1.2) ** 2; rc = np.hypot(q[:, 0], (q[:, 2] + lean) * .96); return q, th, r, rc, .222 + .008 * np.sin(th * 2 + 1) + .004 * np.sin(th * 5)
    def brimy(th, r): return .012 + .030 * sst(.14, .22, r) * np.cos(2 * th) * -.9 + .010 * np.sin(th * 3 + 1) * sst(.15, .22, r) - .012 * sst(.14, .22, r)
    def brim(P): q, th, r, rc, R = hq(P); return smax((np.abs(q[:, 1] - brimy(th, r)) - .0085 - .0055 * np.exp(-((r - R + .010) / .008) ** 2)) * .8, np.maximum(r - R, .05 - r) * .9, .010) * hk
    def brimp(t): q, th, r, rc, R = hq(t['P']); k = value(t) - .02 + .02 * np.sin(r * 90); return tone(k, 'jet')
    add('hatbrim', brim, HO - .32, HO + .32, 1000, Wt(Head=1), brimp, h=(.0058, .005, .0058), res=1.1)
    def crown(P): q, th, r, rc, R = hq(P); y = q[:, 1]; y = np.where(y > .06, .06 + (y - .06) * 1.38, y); cr = .007 * np.sin(y * 60 + 2 * np.sin(th)) * sst(.10, .16, y) * sst(.30, .24, y); return smax(rc - prof(y, [(-.04, .142), (.02, .139), (.10, .122), (.22, .098), (.34, .080)]) + cr, np.maximum(y - .325 + .03 * np.exp(-(rc / .04) ** 2), -.035 - y), .018) * .68 * hk
    add('hatcrown', crown, HO - [.19, .05, .19], HO + [.19, .40, .19], 620, Wt(Head=1), lambda t: tone(value(t) - .03, 'jet'), h=.0058)
    def band(P): q, th, r, rc, R = hq(P); y = q[:, 1] - .038; d = smax(np.abs(rc - prof(q[:, 1], [(-.04, .142), (.02, .139), (.10, .122)]) - .004) - .006, np.abs(y) - .024, .004); X = np.stack([q[:, 0] - .0, y, q[:, 2] - .137], 1); bk = smax(rbox(X, (0, 0, 0), (.034, .036, .012), .006), -rbox(X, (0, 0, .01), (.021, .023, .03), .003), .003); return np.minimum(d, np.minimum(bk, cap(X, (-.004, -.030, .006), (-.004, .026, .008), .0045))) * hk
    add('hatband', band, HO - [.19, .03, .19], HO + [.19, .12, .19], 480, Wt(Head=1), lambda t: (lambda q: mix(K.cloth('plum', k0=.02)(t), K.metal('silver')(t), (q[:, 2] > .129) * (np.abs(q[:, 0]) < .036) * np.maximum.reduce([np.abs(q[:, 0]) > .0200, np.abs(q[:, 1] - .038) > .0220, (np.abs(q[:, 0] + .004) < .0055) * (q[:, 2] > .1465)])))(hl(t['P'])), h=.0044, res=1.1)
    # ------------------------------------------------------------ close sleeves with a wing at the shoulder and a turned back cuff, and shoes
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr)
        def slv(P, U=U, F=F):
            t, r, th = U(P); w = np.sin(t * 30 + 2.2 * np.sin(th)); a = smax((r - prof(t, [(-.34, .030), (-.16, .066), (.10, .070), (.5, .062), (.9, .053), (1.15, .048)]) * (1 + .035 * w * sst(.5, .9, t))) * .85, np.maximum(-.34 - t, t - 1.12) * U.L, .02); t, r, th = F(P); return blend(.022, a, smax((r - prof(t, [(-.15, .046), (.1, .052), (.5, .047), (.9, .040), (1.0, .039)]) * (1 + .05 * np.sin(t * 26 + 2 * np.sin(th)) * sst(.5, .1, t))) * .85, np.maximum(-.12 - t, t - .97) * F.L, .010))
        W = Wt(**{ua: lambda P, U=U, F=F: sst(.14, -.14, F(P)[0]) * sst(-.30, .12, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.14, .14, F(P)[0]), 'Chest': lambda P, U=U: .8 * sst(.12, -.30, U(P)[0])})
        lo, hi = around([U.at(-.3), El, F.at(1)], .09); add('gownsleeve' + s, slv, lo, hi, 760, W, K.cloth('crow'), h=.0052)
        def wing(P, U=U): t, r, th = U(P); R = prof(t, [(-.16, .072), (.02, .094), (.10, .090)]); return smax(np.abs((r - R - .004 * np.abs(np.sin(th * 6))) * .8) - .010, np.maximum(-.15 - t, t - .10) * U.L, .008)
        lo, hi = around([U.at(-.14), U.at(.1)], .12); add('wing' + s, wing, lo, hi, 460, Wt(**{ua: .6, 'Chest': .4}), lambda t, U=U: (lambda u, r, th: mix(tone(value(t), 'crow'), tone(value(t) + .03, 'plum'), sst(.35, .25, np.abs(np.sin(th * 6)))))(*U(t['P'])), h=.0050)
        def cuff(P, F=F): t, r, th = F(P); e = .70 + .015 * np.abs(np.sin(th * 5)); return smax(np.abs((r - prof(t, [(.68, .066), (.85, .054), (1.02, .045)])) * .85) - .0060, np.maximum(e - t, t - 1.02) * F.L, .005)
        lo, hi = around([F.at(.68), F.at(1.02)], .08); add('linencuff' + s, cuff, lo, hi, 420, Wt(**{fa: 1}), lambda t, F=F: (lambda u, r, th: mix(tone(value(t) + .02, 'white'), tone(value(t) - .30, 'white'), np.maximum(sst(.0048, .0034, np.hypot(((th * 5 / pi) % 1 - .5) * pi / 5 * .062, (u - .775) * F.L)), sst(.0020, .0012, np.abs(u - .845) * F.L))))(*F(t['P'])), h=.0044, res=1.2)
        boot(K, s, x, 'jet', top=.76, wide=.064, sole='jet', tris=760, toe=.17)
        fo = A([J['ankle'][0] * x, 0, J['ankle'][2]]); tu = nrm(A([.16 * x, 0, 1.])); b0 = fo + tu * .088 + A([0, .088, 0]); n = nrm(tu * .55 + A([0, 1., 0])); u = nrm(np.cross(n, tu)); v = np.cross(u, n)
        def buck(P, b0=b0, n=n, u=u, v=v): q = P - b0; X = np.stack([q @ u, q @ v, q @ n], 1); return smax(rbox(X, (0, 0, 0), (.030, .026, .009), .005), -rbox(X, (0, 0, .01), (.018, .014, .02), .003), .003)
        add('shoebuckle' + s, buck, b0 - .05, b0 + .05, 160, Wt(**{'Foot_' + s: 1}), K.metal('silver'), h=.0036)
    # ------------------------------------------------------------ the owl on the gallows post
    ob = A([0, 1.150, 0]); wW = Wt(Weapon=1)
    def oq(P): q = (P - ob) * [-1, 1, -1] / 1.3; return q, np.arctan2(q[:, 0], q[:, 2])
    def owl(P):
        q, a = oq(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = ell(X, (0, .050, -.008), (.066, .100, .064)); d = blend(.022, d, ell(X, (0, .165, .006), (.066, .056, .058))); face = ell(X, (.026, .168, .046), (.036, .044, .020)); d = blend(.006, d, face)
        d = smax(d, -ell(X, (.026, .172, .074), (.0155, .0165, .014)), .006); d = np.minimum(d, ell(X, (.026, .172, .057), (.0135, .0135, .010))); d = blend(.004, d, cap(X, (0, .168, .066), (0, .146, .080), .010, .004)); d = np.minimum(d, cap(X, (.040, .205, .0), (.058, .242, -.006), .016, .003))
        wing_ = ell(X, (.058, .040, -.016), (.024, .092, .052)) + .003 * np.sin(q[:, 1] * 150 + np.abs(q[:, 2]) * 60); d = np.minimum(d, wing_); d = np.minimum(d, smax(ell(q, (0, -.062, -.052), (.036, .070, .016)), q[:, 1] + .01, .004)); return np.minimum(d, np.min([cap(X, (.020 + .012 * i, -.030, .038), (.022 + .017 * i, -.052, .052), .0085, .007) for i in (-1, 0, 1)], 0)) * 1.3
    def owlp(t):
        q, a = oq(t['P']); x = np.abs(q[:, 0]); y = q[:, 1]; k = value(t) + .04; c = tone(k - .02, 'owl'); ro = np.floor(y / .020); sp = sst(.27, .12, np.hypot((((a * 9 / pi) + .5 * (ro % 2) + .18 * np.sin(ro * 2.4 + a * 3)) % 1 - .5) * 1.5, ((y / .020) % 1 - .5) * .8)); fr = (q[:, 2] > .0) * (y < .12) * (x < .05); c = mix(c, tone(k + .12, 'white'), fr * 1.); c = mix(c, tone(k - .26, 'owl'), sp * (.9 - .4 * fr)); bars = sst(.1, .5, np.sin(y * 150 + np.abs(q[:, 2]) * 60)) * (x > .060) * (y < .13); c = mix(c, tone(k - .22, 'owl'), .8 * bars)
        f = np.hypot((x - .026) / .036, (y - .168) / .044); fd = sst(1.08, .95, f) * (q[:, 2] > .040); c = mix(c, tone(k + .16, 'white'), fd); c = mix(c, tone(k - .25, 'owl'), sst(.12, .05, np.abs(f - 1.03)) * (q[:, 2] > .035)); e = np.hypot(x - .026, y - .172); ey = sst(.0150, .0135, e) * (q[:, 2] > .050); c = mix(c, tone(.75 - 18 * e, 'ember'), ey); c = mix(c, A([.02, .01, .03]), sst(.0080, .0068, e) * (q[:, 2] > .05)); c = mix(c, tone(k, 'straw'), (x < .0085) * (q[:, 2] > .070) * (y < .172)); return mix(c, tone(k, 'straw'), (y < -.026) * (q[:, 2] > .02))
    add('owl', owl, ob - [.13, .19, .12], ob + [.13, .34, .13], 1700, wW, owlp, h=.0046, group=1, res=1.7, stuff={'straw': 'hide', 'white': 'feather'})
    return K
