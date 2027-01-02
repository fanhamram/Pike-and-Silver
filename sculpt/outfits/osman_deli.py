"""Osman as a deli, which means madman: the horsemen of the Ottoman border who rode ahead of the army and asked for the worst places. Nicolas de Nicolay met one in 1551 and drew him.
He wore the skin of a leopard over his shoulders, a cap made of another with the wing of an eagle standing on it, and breeches of bear skin with the hair turned out. Asked why, they said: so that the enemy is afraid
before we come near. Here the leopard's own head is the cap, its upper jaw over the iron mask, and the eagle gave both its wings. The sash, the sabre, the bow and the yellow boots he already had."""
from outfit import *
from surface import FEEL, cells
RAMPS.update({'leopard': ['2c140c', '6e3c16', 'b87824', 'e2a63c', 'f6cb6c', 'fee8ac', 'fffbe6'], 'rosette': ['080406', '140a0a', '22120e', '38201a', '583628', '8c6448', 'd4b898'], 'bear': ['0c0608', '1e1010', '38201a', '5a3626', '84543a', 'b88a64', 'e8ccac'], 'eagle': ['0c080c', '20141a', '3c2622', '64422e', '946c46', 'c8a678', 'f4e2c0'], 'eagle pale': ['4a3628', '8c6e50', 'c4a880', 'e6d4b0', 'f6ecd4', 'fdf8ec', 'ffffff'], 'sea green': ['04181c', '083438', '105858', '1c8478', '3cb49c', '88dcc4', 'dcf8ec'], 'pink nose': ['24080c', '541c1c', '8c3c34', 'bc6450', 'e0947c', 'f8c8b4', 'fff0e8']})
MATERIAL.update({'leopard': 'fur', 'rosette': 'fur', 'bear': 'fur', 'eagle': 'feather', 'eagle pale': 'feather', 'sea green': 'damask', 'pink nose': 'hide'}); FEEL.setdefault('fur', (.86, 0))

def build():
    K = dress('osman', ['hat', 'brass', 'plume', 'fur', 'hang?', 'band']); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py
    swing = pick(K, ['tails'])[0]['w']; drop(K, ['tails']); wH = Wt(Head=1); dye(K, ['coat', 'wide?'], madder='sea green')
    shag = lambda P, a=.014: a * (noise(P * [1, .5, 1], 62) - .5) + .5 * a * (noise(P * [1, .55, 1], 170) - .5)
    def spotted(t, k0=0., size=.056, pale=0.):   # rosettes: broken rings, darker gold inside
        k = value(t) + k0; n = .45 * noise(t['P'] * [1, .35, 1], 130) + .55 * noise(t['P'] * [1, .3, 1], 290) - .5; k = k + .26 * n; c = tone(k + .02, 'leopard'); c = mix(c, tone(k + .10, 'eagle pale'), pale) if np.ndim(pale) or pale else c
        b, v, d = cells(t['P'] + .010 * (noise(t['P'], 40) - .5)[:, None], size); c = mix(c, c * [.80, .62, .48], .8 * sst(.30, .20, d)); gap = sst(.24, .36, noise(t['P'] + 5., 52)); m = sst(.205, .235, d) * sst(.385, .345, d) * gap; small = sst(.16, .12, d) * (v > .55) * .0; return mix(c, tone(k * .7, 'rosette'), np.clip(m + small, 0, 1) * (1 - .6 * np.clip(pale, 0, 1)))
    # ------------------------------------------------------------ bear skin breeches, hair outward
    slim(K, ['trouser?'], lambda P: -.004 - 1.5 * shag(P, .017) * sst(J['knee'][1] - .16, J['knee'][1] - .10, P[:, 1]))
    def bear(t): k = value(t); n = .5 * noise(t['P'] * [1, .28, 1], 95) + .5 * noise(t['P'] * [1, .24, 1], 240) - .5; return tone(k - .02 + .42 * n + .10 * sst(-.1, .5, t['cv']), 'bear')
    for p in pick(K, ['trouser?']): p['paint'] = bear; p['stuff'] = {}
    # ------------------------------------------------------------ the leopard over his back: shoulders, flanks, hind legs and tail
    RC = [(.28, .405), (.50, .365), (.70, .335), (.86, .302), (.98, .252), (1.06, .222), (1.20, .226), (1.34, .250), (1.46, .252), (1.53, .212), (1.585, .150), (1.62, .122)]
    def cl(P):
        th, r = sec(P, .84); y = P[:, 1] - dy * sst(.3, 1.1, P[:, 1]); b = pi - np.abs(th); wide = prof(y, [(.30, 1.16), (.50, 1.30), (.72, 1.42), (.92, 1.30), (1.06, 1.20), (1.22, 1.34), (1.36, 1.70), (1.47, 2.15), (1.56, 2.55), (1.62, 2.6)]); hem = prof(b, [(0, .585), (.16, .640), (.42, .720), (.66, .700), (.84, .520), (.98, .385), (1.16, .360), (1.30, .420), (1.6, .60)]); return th, r, y, b, np.minimum((wide - b) * r * .9, (y - hem) * .62) + .012 * (noise(P, 32) - .5)
    def cloak(P): th, r, y, b, e = cl(P); v = np.clip((1.02 - y) / .6, 0, 1.2); R = prof(y, RC) + .020 * v * np.sin(b * 6.5 + .7) + .006 * np.sin(y * 30 + 3 * b); th_ = .0125 * sst(-.004, .030, e) + .002; return smax((np.abs(r - R) - th_) * .74 - 1.0 * shag(P, .010) * (r > R), np.maximum(-e, y - 1.615), .006)
    def cloakp(t): th, r, y, b, e = cl(t['P']); v = np.clip((1.02 - y) / .6, 0, 1.2); inn = (t['N'] * (t['P'] * [1, 0, 1])).sum(1) < -.03 * r; c = spotted(t, 0., .062, .75 * sst(.060, .012, e)); return np.where(inn[:, None], tone(value(t) - .04, 'pink nose') * [1., .86, .76], c)
    wCh = Wt(Chest=1); wCl = lambda P: (lambda c: swing(P) * (1 - c) + wCh(P) * c)(sst(1.02 + dy, 1.24 + dy, P[:, 1])[:, None]); add('leopardskin', cloak, (-.47, .30, -.44), (.47, 1.66 + dy, .24), 3300, wCl, cloakp, h=.0066, res=1.1)
    TL = curve([(0, .660, -.315), (.012, .520, -.372), (-.010, .380, -.408), (-.004, .262, -.430), (.030, .190, -.462)], 30); lo, hi = around(TL, .05); add('leopardtail', lambda P: (lambda T, O, D: (np.sqrt((O * O).sum(1)) - prof(T, [(0, .022), (.2, .026), (.85, .026), (1, .014)]) - 1.1 * shag(P, .012)) * .75)(*along(P, TL)), lo, hi, 420, swing, lambda t: (lambda T: mix(spotted(t, 0., .040), tone(value(t) + .02, 'rosette'), np.maximum(sst(.93, .95, T), sst(.16, .24, np.abs(((T * 7) % 1) - .5) * 1.) * sst(.45, .55, T))))(along(t['P'], TL)[0]), h=.0056)
    # its forelegs, knotted over the breastbone under a gilt boss
    for s, x in (('L', 1), ('R', -1)):
        fl = curve([py(.235 * x, 1.545, -.03), py(.185 * x, 1.540, .095), py(.095 * x, 1.455, .178), py(.005 * x, 1.375 + .010 * x, .202 + .010 * x), py(-.050 * x, 1.285, .206), py(-.072 * x, 1.215, .200)], 30); pw = fl[-1]
        def arm(P, c=fl, pw=pw): T, O, D = along(P, c); d = np.sqrt((O * O).sum(1)) - prof(T, [(0, .060), (.25, .048), (.55, .030), (.85, .027), (1, .030)]) - .9 * shag(P, .010); q = P - pw; to = np.min([ell(P, pw + A([o, -.030 + 4 * o * o, .010]), (.0135, .019, .016)) for o in (-.027, -.009, .009, .027)], 0); return np.minimum(blend(.012, d, ell(P, pw + [0, -.008, .004], (.036, .030, .026))), to) * .8
        cw = [(pw + A([o, -.044 + 4 * o * o, .018]), pw + A([o * 1.1, -.064 + 4 * o * o, .026])) for o in (-.027, -.009, .009, .027)]
        lo, hi = around(np.concatenate([fl, [pw - [0, .05, 0]]]), .075); add('foreleg' + s, lambda P, arm=arm, cw=cw: np.minimum(arm(P), np.min([cap(P, a, b, .0062, .0015) for a, b in cw], 0)), lo, hi, 1000, wCh, lambda t, cw=cw, pw=pw: mix(spotted(t, 0., .044), tone(value(t) + .05, 'bone'), sst(.0105, .0085, np.min([np.linalg.norm(t['P'] - (a * .35 + b * .65), axis=1) for a, b in cw], 0))), h=.0054, res=1.15)
    bs = py(0, 1.378, .242); add('boss', lambda P: (lambda q: (lambda r: smax(r - .040, np.abs(q[:, 2]) - .013 - .010 * sst(.03, .0, r) + .004 * np.exp(-((r - .024) / .004) ** 2), .004))(np.hypot(q[:, 0], q[:, 1])))(P - bs), bs - .05, bs + .05, 260, wCh, lambda t: (lambda r: mix(K.metal('gilt')(t), tone(value(t) + .1, 'berry'), sst(.0135, .0115, r)))(np.hypot(t['P'][:, 0] - bs[0], t['P'][:, 1] - bs[1])), h=.0042)
    # ------------------------------------------------------------ its head for a cap
    def hq(P): q = (P - HC) / hk; X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return q, X
    def cat(P):
        q, X = hq(P); d0 = ell(q, (0, .045, -.018), (.140, .168, .158)); low = prof(X[:, 0], [(0, .108), (.05, .100), (.085, .060), (.110, -.030), (.130, -.120), (.16, -.14)]) * (q[:, 2] > -.02) + (-.185) * (q[:, 2] <= -.02); low = np.where(q[:, 2] > -.02, low, np.minimum(-.185, low)); sh = smax(np.abs(d0 - .006) - .014, (np.where(q[:, 2] > -.02, low, -.185) - q[:, 1]) * .55, .012)
        top = ell(X, (0, .172, .045), (.110, .062, .125)); mz = ell(X, (0, .150, .165), (.062, .040, .070)); chk = ell(X, (.052, .158, .120), (.046, .040, .055)); br = cap(X, (.030, .205, .110), (.080, .200, .060), .020, .018); d = blend(.022, sh, top, mz, chk, br); d = blend(.008, d, ell(X, (.022, .140, .205), (.026, .022, .030)))   # the two pads its whiskers grow from
        d = smax(d, -ell(X, (.050, .186, .135), (.017, .0095, .016)), .004); d = blend(.008, d, smax(np.abs(ell(X, (.098, .240, -.005), (.042, .046, .028))) - .007, -.02 - X[:, 2] + .0 * d, .005)); return (d * .78 - .8 * shag(P, .010)) * hk
    def catp(t):
        q, X = hq(t['P']); pale = np.maximum(sst(.060, .035, np.hypot(X[:, 0] * .8, (q[:, 1] - .140) * 1.) ) * (q[:, 2] > .16), .8 * sst(.030, .018, np.hypot(X[:, 0] - .050, (q[:, 1] - .172) * 1.3)) * (q[:, 2] > .09)); c = spotted(t, 0., .040, pale); k = value(t); e = np.hypot((X[:, 0] - .050) / 1.5, q[:, 1] - .186 - .25 * (X[:, 0] - .050)); f = q[:, 2] > .10; c = mix(c, tone(k * .5, 'rosette'), sst(.0135, .0105, e) * f); c = mix(c, glow(tone(.80 + 0 * e, 'hot eye'), .6), sst(.0078, .0062, e) * f); c = mix(c, tone(k * .5, 'rosette'), sst(.0026, .0018, np.abs(X[:, 0] - .050)) * sst(.0078, .0062, e) * f)
        c = mix(c, tone(k, 'pink nose'), sst(.021, .018, np.hypot(X[:, 0], (q[:, 1] - .164) * 1.5)) * (q[:, 2] > .205)); st = sst(.0035, .0022, np.abs(X[:, 0] - .022 - .6 * np.maximum(q[:, 1] - .15, 0) - .10 * (.20 - q[:, 2]))) * (q[:, 1] < .180) * (q[:, 1] > .140) * f; c = mix(c, tone(k * .6, 'rosette'), .8 * st); ear = (np.hypot(X[:, 0] - .098, q[:, 1] - .240) < .036) * (q[:, 2] > -.010); return mix(c, tone(k + .06, 'eagle pale'), ear * .8 * (t['N'][:, 2] > .2))
    RAMPS['hot eye'] = ['2c1404', '8a4804', 'e09a0c', 'ffd428', 'fff07c', 'fffcd0', 'ffffff']; MATERIAL['hot eye'] = 'none'
    add('leopardhead', cat, H(-.19, -.22, -.22), H(.19, .32, .26), 3000, wH, catp, h=.0050, res=1.7)
    FG = [(H(.030 * x, .122, .208), H(.033 * x, .060, .214), .0105) for x in (1, -1)] + [(H(.052 * x, .122, .172), H(.054 * x, .094, .172), .0070) for x in (1, -1)] + [(H(o, .124, .220), H(o, .106, .221), .0050) for o in (-.014, -.005, .005, .014)]
    add('fangs', lambda P: np.min([cap(P, a, b, r * hk, .0014) for a, b, r in FG], 0), H(-.075, .05, .15), H(.075, .14, .24), 420, wH, lambda t: tone(value(t) + .05, 'bone'), h=.0036, res=1.3)
    # ------------------------------------------------------------ the wings of an eagle behind its ears
    for s, x in (('L', 1), ('R', -1)):
        o = A([.085 * x, .150, -.075]); bk = nrm(A([.80 * x, 0, -.62])); up = A([0, 1., 0]); nn = nrm(np.cross(bk, up)); FE = []
        for i in range(9): a = -.10 + i * .225; d = np.cos(a) * up + np.sin(a) * bk; L = (.50, .53, .52, .48, .43, .37, .31, .26, .22)[i]; r0 = o + d * .03; sd = -np.sin(a) * up + np.cos(a) * bk; FE.append((curve([r0, r0 + d * L * .4 - sd * .012, r0 + d * L * .75 + nn * .010 * x, r0 + d * L + sd * .030 + nn * .030 * x], 14), .0365 - .0010 * i, i))
        CV = [(o + (np.cos(a) * up + np.sin(a) * bk) * l, np.cos(a) * up + np.sin(a) * bk) for l, n in ((.085, 5), (.150, 6), (.215, 7)) for a in np.linspace(-.12, 1.75, n)]
        def qq(P, FE=FE, nn=nn, x=x):
            q = (P - HC) / hk; E = []
            for c, w, i in FE: T, O, D = along(q, c); sd = nrm(np.cross(D, nn)); u = (O * sd).sum(1); z = (O * np.cross(sd, D)).sum(1) + .0032 * (i % 2) - .004; wd = w * prof(T, [(0, .25), (.12, .70), (.35, 1.), (.75, .96), (.92, .66), (1, .10)]); E.append((smax(smax(np.abs(z + .9 * u * u / w * .25) - .0052, np.abs(u) - wd, .003), np.abs((O * D).sum(1)) - .003, .002), T, u / np.maximum(wd, 1e-3), i))
            return q, E
        def wing(P, qq=qq, CV=CV, nn=nn, o=o):
            q, E = qq(P); d = np.min([e[0] for e in E], 0)
            for c, dr in CV: v = q - c; l = v @ dr; u = v @ np.cross(dr, nn); z = v @ nn; d = np.minimum(d, (np.sqrt((l / .050) ** 2 + (u / .034) ** 2 + (z / .0125) ** 2) - 1) * .0125)
            return blend(.006, d, ell(q, o, (.030, .034, .030))) * hk * .85
        def wingp(t, qq=qq, CV=CV, nn=nn):
            q, E = qq(t['P']); j = np.stack([e[0] for e in E]).argmin(0); a_ = np.arange(len(j)); T, u = [np.stack([e[z] for e in E])[j, a_] for z in (1, 2)]; k = value(t) + .04 * np.sin(u * 30 + T * 60); au = np.abs(u); c = mix(tone(k + .02, 'eagle pale'), tone(k + .04, 'eagle'), sst(.46, .66, T + .10 * np.sin(j * 2.2) - .10 * au)); bar = sst(.10, .22, np.abs(((T * 6.5 - .5 * au + j * .37) % 1) - .5) - .14) * (T < .66) * (T > .12); c = mix(c, tone(k, 'eagle'), .75 * bar); c = mix(c, tone(k + .20, 'eagle pale'), sst(.10, .05, au) * (T < .9))
            dc = np.stack([np.linalg.norm((q - c0) * 1., axis=1) for c0, _ in CV]); m = dc.argmin(0); near = dc.min(0); l = np.einsum('ij,ij->i', q - np.stack([c0 for c0, _ in CV])[m], np.stack([dr for _, dr in CV])[m]); cov = (near < .040) * (np.stack([e[0] for e in E]).min(0) > .001); cc = mix(tone(k + .04, 'eagle'), tone(k + .10, 'eagle pale'), sst(.020, .044, l)); return mix(c, cc, cov * 1.)
        pts = np.concatenate([c for c, _, _ in FE]); lo, hi = around(HC + pts * hk, .065); add('eaglewing' + s, wing, lo, hi, 2700, wH, wingp, h=.0056, res=1.2)
    smaller(K, ['eaglewing?'], H(0, .130, -.030), .70)
    return K
