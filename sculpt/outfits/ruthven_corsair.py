"""Ruthven as the man his fleet was sent to hang. Jack Ward, probably from Faversham in Kent, was pressed into the king's navy, deserted, stole a barque out of Portsmouth harbour and ended up in Tunis.
He turned Turk with his whole crew, took the name Yusuf Reis, became so rich that ballads were sung about him in London, and died there in 1622, perhaps of the plague.
What they wore is the dress of the sea captains of Tunis and Algiers: white muslin wound round a red cap, a long kaftan of figured silk with short sleeves over a striped shirt, closed with braid and belted with a
shawl, a curved dagger stuck in it, breeches as wide as sacks, and boots of yellow morocco. The sword, the teeth and the one bare hand are still his own."""
from outfit import *
import ruthven as R
RAMPS.update({'sea silk': ['03161c', '062c36', '0a4a54', '10707a', '24989a', '6cccc0', 'd0f6e8'], 'saffron silk': ['3c1408', '782c0a', 'b8540e', 'e4861c', 'f8b03c', 'ffd884', 'fff6d8'], 'muslin': ['4a4468', '8a88a8', 'bcbccc', 'dedce2', 'f2efea', 'fdfbf6', 'ffffff'], 'yellow morocco': ['34160c', '6c3410', 'a86018', 'd48e28', 'f0b84a', 'fddc8c', 'fff6d8'], 'cap red': ['22040e', '4c0816', '820e22', 'b41a2c', 'd83c3c', 'f27c66', 'ffd4bc'], 'coral': ['3c0410', '84081c', 'cc2030', 'f4504c', 'ff8c78', 'ffccb8', 'ffffff'], 'stripe': ['2a1030', '541c40', '8c2c48', 'bc4a50', 'e07c64', 'f8b890', 'fff0d8'], 'jade': ['06241c', '0c4836', '1c7454', '48a47c', '8cd0a8', 'c8f0d4', 'ffffff']})
MATERIAL.update({'sea silk': 'damask', 'saffron silk': 'damask', 'muslin': 'linen', 'yellow morocco': 'leather', 'cap red': 'felt', 'coral': 'ice', 'stripe': 'damask', 'jade': 'ice'})

def build():
    K = dress('ruthven', ['hat', 'anchor', 'plume', 'collar', 'wing?', 'cuff?', 'lace?', 'band', 'chain', 'whistle', 'sash', 'tails', 'ribbon', 'hose?', 'buttons']); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py; gold = K.metal('gilt', k0=.05)
    dye(K, ['coat'], navy='sea silk', blood='saffron silk'); dye(K, ['boot?'], jet='yellow morocco', blood='cap red'); dye(K, ['hilt'], blood='sea silk')
    R.bare_shoulders(K); clip(K, ['boot?'], lambda P: P[:, 1] - J['knee'][1] + .050)   # the breeches hang over them
    # ------------------------------------------------------------ the silk of the kaftan: a net of pointed arches with a pomegranate in each
    def net(P):
        th = np.arctan2(P[:, 0], P[:, 2] / .86); u, v = th * 7 / pi, P[:, 1] / .150; a = (u + .25 * np.sin(v * 2 * pi)) % 1; i = np.floor(v) % 2
        x, y = ((u + .5) % 1 - .5) * .135, ((v + .5) % 1 - .5) * .150; x2, y2 = (u % 1 - .5) * .135, (v % 1 - .5) * .150; far = np.hypot(x / .045, y / .060) > np.hypot(x2 / .045, y2 / .060); x, y = np.where(far, x2, x), np.where(far, y2, y); return x, y
    def figured(t, c):
        P = t['P']; x, y = net(P); k = value(t); o = np.abs(x) / .0675 + np.abs(y) / .075; line = sst(.055, .030, np.abs(o - .93 - .10 * np.cos(y * 70))); q = np.hypot(x / .0195, (y + .004) / .0255); fruit = sst(1.06, .96, q); leaf = sst(.0045, .0025, np.abs(np.hypot(x, y + .006) - .036) + .010 * (np.cos(np.arctan2(x, -y) * 5) > .2)) * (y > -.045)
        crown = sst(.004, .002, np.maximum(np.abs(x) - .004 - .25 * (y - .020), np.abs(y - .030) - .009)); g = np.maximum.reduce([line, crown, .9 * leaf, sst(.12, .06, np.abs(q - 1))]); blue = c[:, 2] > c[:, 0] * 1.05   # not on the lining, and not on the braid
        c2 = mix(c, tone(k - .02, 'cap red'), fruit); c2 = mix(c2, tone(k + .10 + .06 * np.sin((x + y) * 1400), 'gilt'), np.maximum(g, fruit * (np.sin(x * 620) * np.sin(y * 620) > .55))); return np.where(blue[:, None], c2, c)
    over(K, ['coat'], figured)
    # ------------------------------------------------------------ its sleeves end at the elbow, and a striped shirt comes out of them
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); ua, fa, ha = 'UpperArm_' + s, 'Forearm_' + s, 'Hand_' + s
        dye(K, ['sleeve' + s], navy='sea silk')
        def striped(k, a, u): w = (a * 7 / pi) % 2; c = mix(tone(k + .06, 'muslin'), tone(k + .02, 'saffron silk'), sst(.30, .36, np.abs(w - 1))); return mix(c, tone(k - .02, 'cap red'), sst(.10, .06, np.abs(np.abs(w - 1) - .62)))
        def sil(t, c, U=U, F=F):
            u, r, a = U(t['P']); k = value(t); xx, yy = ((a * 3 / pi) % 1 - .5) * .09, ((u * 2.4 + .5 * (np.floor(a * 3 / pi) % 2)) % 1 - .5) * .115; q = np.hypot(xx / .017, yy / .022); f = sst(1.06, .96, q); rim = np.maximum(sst(.16, .08, np.abs(q - 1)), sst(.16, .08, np.abs(np.hypot(xx / .034, yy / .045) - 1))); return mix(mix(c, tone(k - .02, 'cap red'), f), tone(k + .10, 'gilt'), rim)
        over(K, ['sleeve' + s], sil)
        def half(P, U=U): t, r, a = U(P); R_ = prof(t, [(.55, .100), (.80, .122), (1.04, .136), (1.2, .140)]) + .005 * np.cos(a * 3); e = (1.045 + .05 * np.cos(a + .6) - t) * U.L; return smax(np.abs((r - R_) * .85) - .0075 - .0032 * np.exp(-((e - .009) / .007) ** 2), np.maximum(-e, (.56 - t) * U.L), .005)
        def halfp(t, U=U, sil=sil):
            u, r, a = U(t['P']); R_ = prof(u, [(.55, .100), (.80, .122), (1.04, .136), (1.2, .140)]) + .005 * np.cos(a * 3); k = value(t); e = (1.045 + .05 * np.cos(a + .6) - u) * U.L; c = sil(t, tone(k, 'sea silk')); br = tone(k + .12 + .09 * np.sin(a * 150), 'gilt'); g = np.maximum(sst(.0200, .0185, e), sst(.0044, .0030, np.abs(e - .0285))); c = dark(mix(c, br, g), g, .4); return np.where((r < R_ - .003)[:, None], tone(k - .04, 'saffron silk'), c)
        add('halfsleeve' + s, half, *around([U.at(.5), U.at(1.12)], .16), 620, Wt(**{ua: lambda P, U=U: sst(1.25, .90, U(P)[0]) + .05, fa: lambda P, U=U: .55 * sst(.90, 1.25, U(P)[0])}), halfp, h=.0056, res=1.05)
        def shirt(P, U=U, F=F): t, r, a = F(P); w = .0055 * np.sin(t * 30 + 2.2 * np.sin(a + x)) * sst(1.0, .6, t); return smax((r - prof(t, [(-.25, .074), (.0, .088), (.25, .092), (.55, .086), (.80, .072), (.93, .052), (1.02, .050), (1.10, .050)]) - w - .004 * np.exp(-((t - .985) / .035) ** 2)) * .82, np.maximum(-.22 - t, t - 1.06) * F.L, .010)
        def shirtp(t, F=F): u, r, a = F(t['P']); k = value(t); c = striped(k, a, u); g = sst(.935, .945, u); return dark(mix(c, tone(k + .10 + .08 * np.sin(a * 60), 'gilt'), g), g, .4)
        add('shirt' + s, shirt, *around([F.at(-.25), F.at(1.1)], .125), 760, Wt(**{ua: lambda P, F=F: sst(.10, -.18, F(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.18, .10, F(P)[0]) * sst(1.10, .92, F(P)[0]), ha: lambda P, F=F: .8 * sst(.92, 1.10, F(P)[0])}), shirtp, h=.0054)
        # ------------------------------------------------------------ breeches as wide as sacks. At the top they are no wider than what he usually wears, so that they stay inside the kaftan
        Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_ = 'Thigh_' + s, 'Shin_' + s
        def salvar(P, T=T, Q=Q, x=x): t, r, a = T(P); fo = np.sin(a * 6 + 1.5 * np.sin(t * 4 + x)); d = smax((r - prof(t, [(-.22, .05), (.0, .064), (.12, .078), (.26, .095), (.50, .112), (.75, .132), (.92, .140), (1.02, .128), (1.12, .100)]) - .0085 * fo * sst(.25, .7, t)) * .78, np.maximum(-.25 - t, t - 1.10) * T.L, .035); t, r, a = Q(P); return blend(.030, d, smax((r - prof(t, [(-.15, .090), (0, .078), (.3, .058)])) * .85, np.maximum(-.14 - t, t - .28) * Q.L, .016))
        def salvarp(t, T=T): u, r, a = T(t['P']); k = value(t); c = tone(k, 'cap red'); w = (a * 9 / pi) % 2; return mix(c, tone(k - .03, 'stripe'), sst(.14, .10, np.abs(w - 1)) * sst(.1, .3, u))
        add('salvar' + s, salvar, *around([T.at(-.24), Kn, Q.at(.28)], .165), 1150, Wt(**{'Hips': lambda P, T=T: sst(.36, .04, T(P)[0]), th_: lambda P, T=T, Q=Q: sst(.04, .36, T(P)[0]) * sst(.16, -.10, Q(P)[0]), sh_: lambda P, Q=Q: sst(-.10, .16, Q(P)[0])}), salvarp, h=.0066, res=1., stuff={'stripe': 'damask', 'cap red': 'damask'})
    # ------------------------------------------------------------ a striped shawl round his waist, over the kaftan, with fringed ends
    coat, body = K.coat, K.body; SY = 1.062 + dy
    def waist(P): return blend(.05, coat(P), (K.sec(P)[1] - .190) * .8)
    def sy(P): return P[:, 1] - SY - .018 * np.sin(np.arctan2(P[:, 0], P[:, 2]) + .8)
    def shawl(P): y = sy(P); th = np.arctan2(P[:, 0], P[:, 2]); w = .0065 * np.sin(y * 118 + 2.2 * np.sin(th * 2 + 1)); return smax(np.abs(waist(P) - .016 - w) - .0100, np.abs(y) - .064, .010)
    def band(k, v): c = tone(k, 'saffron silk'); w = (v / .050) % 1; c = mix(c, tone(k + .05, 'muslin'), sst(.16, .13, np.abs(w - .5))); c = mix(c, tone(k - .03, 'cap red'), sst(.035, .025, np.abs(np.abs(w - .5) - .20))); return mix(c, tone(k, 'sea silk'), sst(.035, .025, np.abs(np.abs(w - .5) - .36)))
    add('shawl', shawl, py(-.27, .96, -.24), py(.27, 1.17, .27), 1500, Wt(Hips=.6, Spine=.4), lambda t: band(value(t), sy(t['P']) * 1. + .025 + .004 * np.sin(t['P'][:, 0] * 30)), h=.0058, res=1.1)
    z = np.linspace(.40, .10, 400); kz = lambda x, y: z[int(np.argmax(waist(np.stack([0 * z + x, 0 * z + y, z], 1)) < 0))]; kn = A([.105, SY + .004, kz(.105, SY) + .034])
    def ends(P):
        q = P - kn; d = blend(.016, ell(P, kn, (.040, .042, .030)), ell(P, kn + [.032, .020, -.004], (.032, .026, .020)), ell(P, kn + [-.034, .012, -.002], (.032, .024, .018)))
        for cx, L, a in ((.024, .320, .16), (-.030, .255, -.05)):
            v = np.clip(-q[:, 1] / L, 0, 1.); u = q[:, 0] - cx - a * v * L * .5; w = .020 + .042 * v; z_ = q[:, 2] - .006 - .030 * v + .012 * np.sin(u * 90 + 2 * v) * v; d = smin(d, smax(smax(np.abs(z_) * .84 - .0068, np.abs(u) - w, .004), np.maximum(q[:, 1], -q[:, 1] - L + .008 * np.abs(np.sin(u * 260)) * (v > .8)), .004), .010)
        return d
    def endsp(t): q = t['P'] - kn; L = np.where(q[:, 0] > .05 * np.maximum(-q[:, 1], 0) / .1 * .35, .320, .255); e = -q[:, 1] / L; k = value(t); c = np.where((e < .10)[:, None], band(k, q[:, 1]), band(k, e * .155)); g = sst(.84, .855, e); return mix(c, tone(k + .06 + .16 * np.sin(q[:, 0] * 520), 'gilt'), g)
    add('shawlends', ends, kn - [.13, .35, .08], kn + [.17, .07, .09], 900, Wt(Hips=lambda P: sst(-.10, .0, P[:, 1] - kn[1]), Sash=lambda P: sst(.0, -.10, P[:, 1] - kn[1]) + 1e-3), endsp, h=.0048, res=1.1)
    # the dagger in it
    f0 = A([-.085, SY, kz(-.085, SY) + .006]); da, db = f0 + [-.055, .150, .022], f0 + [.045, -.110, .004]; DL = Limb(da, db, (1, 0, .1))
    def dq(P): q = P - da; return q @ DL.x, q @ DL.y, q @ DL.z
    def dagger(P):
        x, y, z_ = dq(P); c = .034 * sst(.10, .30, y) ** 1.5; w = prof(y, [(-.045, .0270), (-.030, .0215), (.00, .0135), (.045, .0150), (.066, .0290), (.080, .0250), (.18, .0215), (.27, .0085)]); d = (np.sqrt(((x - c) / w) ** 2 + (z_ / (w * .66)) ** 2) - 1) * w * .66; return smax(d, np.maximum(-.050 - y, y - .275), .006)
    def daggerp(t):
        x, y, z_ = dq(t['P']); k = value(t); c = np.where((y < .056)[:, None], tone(k + .06, 'jade'), gold(t)); c = mix(c, gold(t), np.maximum(sst(.009, .007, np.abs(y - .060)), sst(.008, .006, np.abs(y + .046)))); st = np.hypot(x, ((y - .008) / .024 % 1 - .5) * .024); c = mix(c, gold(t), sst(.0052, .0038, st) * (y > -.02) * (y < .05)); g = sst(.0092, .0078, np.hypot(x - .034 * sst(.10, .30, y) ** 1.5, ((y - .09) / .034 % 1 - .5) * .034)) * (y > .09) * (y < .27); return mix(c, tone(k - .02, 'coral'), g)
    add('dagger', dagger, *around([da - (db - da) * .25, db], .06), 560, Wt(Hips=.6, Spine=.4), daggerp, h=.0042, res=1.3)
    # ------------------------------------------------------------ a low standing collar where the lace was, and knots of braid down the front instead of buttons
    def ring_(P): q = P - py(0, 0, -.006); th = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2] / .94); y = P[:, 1] - dy; top = 1.648 + .012 * np.cos(th); R_ = prof(y, [(1.55, .118), (1.60, .096), (1.65, .088)]); return th, r, y, R_, np.minimum(top - y, (np.abs(th) - .10 - .6 * np.maximum(1.64 - y, 0)) * r)
    def neckband(P): th, r, y, R_, e = ring_(P); return smax(np.abs(r - R_) * .9 - .0068 - .003 * np.exp(-((e - .008) / .006) ** 2), np.maximum(-e, 1.545 - y), .005)
    add('neckband', neckband, py(-.15, 1.53, -.15), py(.15, 1.68, .15), 420, Wt(Chest=lambda P: sst(1.66 + dy, 1.55 + dy, P[:, 1]) + .2, Neck=lambda P: .7 * sst(1.55 + dy, 1.66 + dy, P[:, 1])), lambda t: (lambda th, r, y, R_, e, k: dark(mix(tone(k, 'sea silk'), tone(k + .12 + .08 * np.sin(th * 120), 'gilt'), sst(.0165, .0150, e)), sst(.0165, .0150, e), .4))(*ring_(t['P']), value(t)), h=.0050)
    # ------------------------------------------------------------ the turban. In shares of his head, from its middle
    RT = turnm(.03, -.10, .05); TC = A([0, .104, -.014]); tl = lambda P: ((P - HC) / hk - TC) @ RT; TR = A([.172, .112, .178]); wh = Wt(Hat=1)
    def tur(P): q = tl(P); m = np.linalg.norm(q / TR, axis=1); n = q / TR / np.maximum(m, 1e-6)[:, None]; d = (m - 1) * .140; x = np.abs(n[:, 0]); return q, n, d, x, n[:, 1] * .86 + x * .62
    def turban(P):
        q, n, d, x, lat = tur(P); ph = np.abs(np.sin(lat * 4.6 * pi / 2 + .25 * np.sin(x * 5))) ** .6; fine = .0016 * np.sin(lat * 66 + 3 * np.sin(x * 4)) * sst(.15, .5, ph); d = d - .018 * ph - fine - .004 * (noise(n, 4) - .5); d = smax(d, -ell(q, (0, -.095, .012), (.104, .130, .118)), .010)
        return smax(smax(d, -.066 - q[:, 1] - .30 * np.maximum(-q[:, 2] - .02, 0), .014), -ell(q, (0, .118, -.01), (.066, .040, .066)), .010) * .85 * hk
    def turbanp(t): q, n, d, x, lat = tur(t['P']); k = value(t) - .06; ph = np.abs(np.sin(lat * 4.6 * pi / 2 + .25 * np.sin(x * 5))) ** .6; c = tone(k - .18 * sst(.40, .05, ph), 'muslin'); return mix(c, tone(k + .02, 'saffron silk'), .85 * sst(.93, .98, ph) * sst(.25, .15, np.abs(np.sin(lat * 4.6 * pi / 4 + .4))))
    add('turban', turban, H(-.235, -.020, -.255), H(.235, .290, .225), 2300, wh, turbanp, h=.0056, res=1.35)
    def kv(P): q = tl(P) - [0, .070, -.008]; return q, np.arctan2(q[:, 0], q[:, 2]), np.hypot(q[:, 0], q[:, 2])
    def cap_(P): q, a, r = kv(P); return np.minimum(smax((np.sqrt((r / .070) ** 2 + (q[:, 1] / .088) ** 2) - 1) * .070 - .0055 * np.abs(np.sin(a * 4)) * sst(0, .03, r), -.03 - q[:, 1], .01) * .8, ell(q, (0, .092, 0), (.014, .018, .014))) * hk
    add('cap', cap_, H(-.11, .14, -.14), H(.12, .32, .10), 480, wh, lambda t: (lambda q, a, r: mix(mix(tone(value(t), 'cap red'), gold(t), sst(.20, .10, np.abs(np.sin(a * 4)))), gold(t), sst(.074, .080, q[:, 1])))(*kv(t['P'])), h=.0050)
    world = lambda p: HC + (A(p) @ np.linalg.inv(RT) + TC) * hk
    def onto(a, y): e = A([np.sin(a), 0, np.cos(a)]); rr = np.sqrt(max(1 - (y / TR[1]) ** 2, 0)); p = A([e[0] * TR[0] * rr, y, e[2] * TR[2] * rr]); n = nrm(p / TR ** 2); return p + n * .018, n
    p, n = onto(.55, .004); v = nrm(A([0, 1., 0]) - n * n[1]); M3 = np.stack([np.cross(v, n), v, n], 1)
    def bq(P): x, y, d = ((tl(P) - p) @ M3).T; return x, y, d, np.hypot(x, y * .84 + .10 * np.abs(x))
    def brooch(P): x, y, d, r = bq(P); s = smax(r - .034 + .003 * np.cos(np.arctan2(x, y) * 9), np.abs(d) - .008, .004); return blend(.003, s, ell(np.stack([x, y, d], 1), (0, -.002, .008), (.016, .020, .012))) * hk * .9
    def broochp(t): x, y, d, r = bq(t['P']); return mix(gold(t), tone(value(t) - .04, 'coral'), sst(1.03, .96, np.hypot(x / .0165, (y + .002) / .0205)))
    b0 = world(p); add('brooch', brooch, b0 - .07, b0 + .07, 420, wh, broochp, h=.0036, res=1.4); w1 = Wt(Hat=lambda P: sst(.14, .02, np.linalg.norm(P - b0, axis=1)) + 1e-3, Feather=lambda P: sst(.02, .14, np.linalg.norm(P - b0, axis=1)))
    for i, (l, hg, bk) in enumerate([(0, .19, .09), (.045, .15, .06)]): feather(K, 'egret%d' % i, [world(p + [l * .2, .012, .010]), world(p + [.018 + l, hg * .50, .006]), world(p + [.030 + l * 1.5, hg * .88, -.040]), world(p + [.036 + l * 1.9, hg, -bk - .04]), world(p + [.040 + l * 2.1, hg * .93, -bk - .10])], .026, 'jet', w1, 460)
    # the end of the muslin hangs down behind his left ear
    TL = curve([world([.120, .000, -.130]), H(.150, -.010, -.140), H(.150, -.110, -.140), H(.140, -.230, -.150), H(.135, -.330, -.165)], 30)
    def tl_(P): d, T, s_ = strip(P, TL, lambda P: nrm(P * [1, 0, 1]), .034 + .0 * P[:, 0], .0062); return d, T, s_
    add('tailend', lambda P: tl_(P)[0] + .004 * np.sin(tl_(P)[2] * 160) * 1., *around(TL, .055), 420, Wt(Hat=lambda P: sst(HC[1] - .16, HC[1] + .0, P[:, 1]) + 1e-3, Chest=lambda P: sst(HC[1] - .0, HC[1] - .16, P[:, 1]) * .9), lambda t: (lambda d, T, s_: mix(tone(value(t) + .02, 'muslin'), tone(value(t) + .04, 'saffron silk'), np.maximum(sst(.88, .90, T), sst(.02, .01, np.abs(T - .83)))))(*tl_(t['P'])), h=.0050)
    return K
