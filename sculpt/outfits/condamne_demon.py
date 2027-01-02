"""Condamne as the Demon of Fire. On 29 January 1617 the court of France danced The Deliverance of Renaud, and King Louis XIII himself, fifteen years old, came out of the painted mountain as a demon of fire:
a mask, a crown of flames, and a stiff costume covered in tongues of gold and orange silk that threw the candlelight back at every step. Somebody left the costume in a trunk, and Condamne found it.
The bodice and skirts follow the drawings for the court ballets: cut like the armor of an old Roman, but in satin, the skirt held out like a bell. The noose she still wears over it."""
from outfit import *
RAMPS.update({'flame silk': ['42080e', '8c180c', 'd03c0a', 'f86a10', 'ff982c', 'ffc868', 'fff0c0'], 'hot silk': ['6a1c06', 'b84a08', 'f07c10', 'ffa828', 'ffcc54', 'ffe894', 'fff8d8'], 'deep satin': ['1c0412', '48081c', '861024', 'c02024', 'e84830', 'ff8c5c', 'ffd8bc'], 'stage gold': ['2c100c', '70380e', 'b87818', 'eab030', 'fcd868', 'fff2b4', 'ffffec'], 'soot satin': ['08040c', '180a18', '2c1426', '482238', '703a50', 'a87080', 'e4c4c8']})
MATERIAL.update({'flame silk': 'damask', 'hot silk': 'damask', 'deep satin': 'damask', 'stage gold': 'gold', 'soot satin': 'damask'})

def build():
    K = dress('condamne', ['petticoat', 'straps', 'lace', 'foot?', 'anklecord', 'knot', 'belt', 'pouch', 'firesteel'], tris=.64); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py
    wS, wT = pick(K, ['skirt'])[0]['w'], pick(K, ['bodice'])[0]['w']; drop(K, ['skirt']); gd = K.metal('stage gold'); wH = Wt(Head=1)
    def heat(k, v):   # from nearly white at the root through orange to deep red at the tip
        c = mix(tone(k + .06, 'hot silk'), tone(k, 'flame silk'), sst(.10, .50, v)); return mix(c, tone(k + .02, 'deep satin'), sst(.60, 1., v))
    def licks(u, v, n, seed=0.):   # a row of painted flames on cloth: u round the body, v from the foot of the flames (0) to the height of the tallest (1). how far inside one (0 to 1)
        x = u * n + .30 * np.sin(v * 5.2 + seed + 1.1 * np.sin(u * 2 * pi)); i = np.floor(x); f = np.abs(x - i - .5) * 2; top = .62 + .38 * np.sin(i * 2.4 + seed) ** 2; w = np.clip(1 - v / top, 0, 1) ** .65 * (1 - .22 * np.exp(-((v - .10) / .10) ** 2)); return np.clip((w - f) * 3.2, 0, 1) * (v > -.02) * (v < top), v / top
    def flamed(c, k, u, v, n, seed=0., trim='stage gold'):
        m, q = licks(u, v, n, seed); m = np.where(v < 0, 1., m); c = mix(c, tone(k + .10, trim), sst(.0, .10, m)); return mix(c, heat(k, np.clip(q, 0, 1)), sst(.22, .34, m))
    # ------------------------------------------------------------ what she keeps: shirt and bodice in new cloth, the noose, the gallows done up for the stage
    def bodp(t): th, r = sec(t['P']); y = t['P'][:, 1] - dy; k = value(t) - .02; inn = (t['N'] * (t['P'] * [1, 0, 1])).sum(1) < -.02 * r; c = flamed(tone(k, 'deep satin'), k, th / (2 * pi), (y - 1.065) / .33, 11, .4); e = np.maximum(sst(1.392, 1.398, y - .034 * sst(1.0, 2.6, np.abs(th)) + .014 * np.exp(-((np.abs(th) - .55) / .35) ** 2)), sst(.0135, .011, np.abs(np.abs(t['P'][:, 0]) - prof(y, [(1.02, .016), (1.14, .018), (1.30, .036), (1.42, .052)]) - .008)) * (t['P'][:, 2] > 0)); c = mix(c, tone(k + .14, 'stage gold'), e); return np.where(inn[:, None], tone(k - .1, 'soot satin'), c)
    def put(names, f, **stuff):
        for p in pick(K, names): p['paint'] = f; p['stuff'] = {k.replace('_', ' '): v for k, v in stuff.items()}
    put(['bodice'], bodp); dye(K, ['shirt', 'sleeve?', 'forearm?'], white='hot silk', sack='hot silk')
    def stripes(t, old): y = t['P'][:, 1]; a = np.arctan2(t['P'][:, 2], t['P'][:, 0]); s = np.sin(y * 21 + a); k = value(t); c = mix(tone(k, 'deep satin'), tone(k + .04, 'hot silk'), sst(-.10, .10, s)); return mix(c, tone(k + .14, 'stage gold'), sst(.16, .10, np.abs(s)))
    over(K, ['post', 'beam', 'brace'], stripes)
    for n in ('post', 'beam', 'brace'):
        for p in pick(K, [n]): p['stuff'] = {'deep satin': 'linen'}
    put(['basket'], gd)
    # a gilt sun with a face, where the bodice ends in front
    so = girdle(pick(K, ['bodice'])[0]['f'], [(.30, 1.115 + dy), (.31, 1.115 + dy)], .0, n=2)[0]; so = A([0, 1.115 + dy, so[2] + .010])
    def sun(P): q = P - so; r, a = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], q[:, 1]); R = .050 + .026 * np.abs(((a / (2 * pi) * 12) % 1) - .5) * 2 * (1 - .25 * (np.floor(a / (2 * pi) * 12 + .5) % 2)); X = np.abs(q[:, 0]); d = .012 + .010 * sst(.046, .010, r) + .006 * np.exp(-(X / .006) ** 2) * (np.abs(q[:, 1]) < .018) - .007 * np.exp(-((np.hypot(X - .016, q[:, 1] - .010)) / .007) ** 2) - .006 * np.exp(-((q[:, 1] + .020 - 9 * X * X) / .004) ** 2) * (X < .020); return smax(np.abs(q[:, 2]) - d, r - R, .004) * .8
    add('sunface', sun, so - [.09, .09, .03], so + [.09, .09, .05], 620, wT, gd, h=.0042, res=1.5)
    # ------------------------------------------------------------ the bell of flames: two rows of stiff silk tongues over a short skirt
    top = 1.088 + dy
    def under(P): th, r = sec(P, .88); y = P[:, 1]; v = np.clip((top - y) / .56, 0, 1.15); hem = .575 + dy * .6 + .030 * np.abs(np.sin(th * 7)) ** .8; return th, r, y, v, hem
    def usk(P): th, r, y, v, hem = under(P); R = prof(v, [(0, .132), (.10, .185), (.35, .262), (.7, .325), (1.1, .372)]) + .020 * v * np.cos(th * 14); return smax(np.abs(r - R) * .62 - .0105, np.maximum(y - top, hem - y), .006)
    def uskp(t): th, r, y, v, hem = under(t['P']); k = value(t); inn = (t['N'] * (t['P'] * [1, 0, 1])).sum(1) < -.02 * r; c = flamed(tone(k - .02, 'deep satin'), k, th / (2 * pi), (y - hem - .018) / .25, 14, 1.3); c = mix(c, tone(k + .14, 'stage gold'), sst(.016, .013, y - hem)); return np.where(inn[:, None], tone(k - .06, 'soot satin'), c)
    add('fireskirt', usk, (-.42, .53 + dy * .5, -.38), (.42, top + .03, .38), 2500, wS, uskp, h=.0066, res=1.05); knees(K, ['fireskirt'], .55)
    def tongues(name, n, C, wd, tris, ph=0., res=1.1, w=wS, org=(0, 0), squash=.88, lean=.0):
        "a ring of flames. C: where each goes, (how far out, height)"
        cv = curve([(0, y, r) for r, y in C], 30); L = np.linalg.norm(np.diff(cv, axis=0), axis=1).sum()
        def at(P):
            a = np.arctan2(P[:, 0], P[:, 2] / squash); r = np.hypot(P[:, 0], P[:, 2] / squash); i = np.round((a - ph) / (2 * pi) * n); b = a - ph - i * 2 * pi / n; Q = np.stack([r * np.sin(b), P[:, 1], r * np.cos(b)], 1); T, O, D = along(Q, cv); long = 1 - .20 * (i % 2); T = T / long; x = Q[:, 0] - wd * .42 * np.sin(T * 5.4 + i * 1.3) * sst(.15, .6, T) ; o = np.sqrt(np.maximum((O * O).sum(1) - O[:, 0] ** 2, 0)) * np.sign(O[:, 1] * D[:, 2] * 0 + O[:, 2] * D[:, 1] * -1 + O[:, 1] * D[:, 2]); return T, x, o, i, (T - 1) * L
        W = [(0, .92), (.20, 1.), (.45, .88), (.70, .52), (.88, .24), (1., .02)]
        def f(P): T, x, o, i, e = at(P); w_ = wd * prof(T, W); return smax(smax(np.abs(o + .35 * x * x / wd - .010 * np.exp(-(x / (.20 * wd)) ** 2)) - .0082, np.abs(x) - w_, .005), np.maximum(e, -np.inf), .003) * .72
        def paint(t): T, x, o, i, e = at(t['P']); k = value(t); w_ = np.maximum(wd * prof(T, W), 1e-3); s = np.abs(x) / w_; c = heat(k + .03, np.clip(T * .95 + .22 * s - .12, 0, 1)); c = mix(c, tone(k + .10, 'hot silk'), .8 * sst(.34, .20, s) * sst(.75, .45, T)); return mix(c, tone(k + .14, 'stage gold'), np.maximum(sst(.74, .84, s), sst(.95, .97, T)))
        rr = max(r for r, _ in C) + .05; ys = [y for _, y in C]; add(name, f, (-rr, min(ys) - .05, -rr * squash), (rr, max(ys) + .05, rr * squash), tris, w, paint, h=.0062, res=res)
    tongues('flamesA', 10, [(.150, 1.070 + dy), (.235, 1.005 + dy), (.335, .890 + dy * .9), (.415, .770 + dy * .8), (.480, .725 + dy * .8), (.535, .765 + dy * .8)], .100, 4600, ph=pi / 10); tongues('flamesB', 10, [(.145, 1.078 + dy), (.220, 1.045 + dy), (.300, .985 + dy), (.365, .930 + dy), (.420, .925 + dy), (.462, .970 + dy)], .074, 3000, ph=0.)
    knees(K, ['flamesA'], .30)
    def belt(P): th, r = sec(P); y = P[:, 1] - 1.078 - dy; return smax(np.abs(r - .150 - .004 * np.cos(th * 24)) * .75 - .016, np.abs(y) - .021 - .004 * np.cos(th * 24), .008)
    add('girdle', belt, (-.21, 1.03 + dy, -.19), (.21, 1.13 + dy, .19), 620, Wt(Hips=.75, Spine=.25), gd, h=.0048)
    # ------------------------------------------------------------ flames that stand up behind each shoulder, slashed puffs below them, gauntlets
    def fire(name, L, w, tris, glowing=0., res=1.25, h=.0052):
        "loose flames. L: [(places, half its width, what its face looks toward)]"
        L = [(curve(c, 18), wd, nrm(A(n, float))) for c, wd, n in L]; W = [(0, .55), (.18, .95), (.40, 1.), (.66, .62), (.86, .26), (1., .02)]
        def one(P, c, wd, n): T, O, D = along(P, c); s = nrm(np.cross(D, n)); x = (O * s).sum(1); o = (O * np.cross(s, D)).sum(1); e = (O * D).sum(1); return T, x, smax(smax(np.abs(o + .5 * x * x / wd - .008 * np.exp(-(x / (.22 * wd)) ** 2)) - .0078 * prof(T, [(0, 1), (.8, .9), (1, .5)]), np.abs(x) - wd * prof(T, W), .004), np.abs(e) - .004, .003) * .75
        f = lambda P: np.min([one(P, *q)[2] for q in L], 0)
        def paint(t): E = [one(t['P'], *q) for q in L]; i = np.stack([e[2] for e in E]).argmin(0); j = np.arange(len(i)); T, x = [np.stack([e[z] for e in E])[i, j] for z in (0, 1)]; wd = A([q[1] for q in L])[i]; k = value(t); s = np.abs(x) / np.maximum(wd * prof(T, W), 1e-3); c = heat(k, np.clip(T * 1.0 + .20 * s + .02, 0, 1)); c = mix(c, tone(k + .06, 'hot silk'), .7 * sst(.36, .20, s) * sst(.7, .4, T)); c = mix(c, tone(k + .14, 'stage gold'), np.maximum(sst(.76, .86, s), sst(.95, .97, T))); return glow(c, glowing * sst(.1, .5, T)) if glowing else c
        lo, hi = around(np.concatenate([c for c, _, _ in L]), max(q[1] for q in L) + .02); add(name, f, lo, hi, tris, w, paint, h=h, res=res)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr)
        fire('shoulderfire' + s, [([Sh + A([-.030 * x, .030, z0]), Sh + A([(.035 + .02 * q) * x, .085, z0 * 1.3]), Sh + A([(.080 + .05 * q) * x, .135 + .03 * q, z0 * 1.9]), Sh + A([(.105 + .10 * q) * x, .230 + .05 * (1 - abs(z0) * 12), z0 * 2.4])], .034, (.9 * x, .25, z0 * 6)) for z0, q in ((-.055, .5), (-.018, 1.), (.022, .9), (.058, .4))], Wt(**{ua: .5, 'Chest': .5}), 1250)
        def puff(P, U=U): t, r, th = U(P); return smax((r - prof(t, [(-.30, .040), (-.16, .084), (.06, .112), (.30, .106), (.46, .070), (.52, .056)]) * (1 + .055 * np.cos(th * 8))) * .74, np.maximum(-.30 - t, t - .52) * U.L, .012)
        def puffp(t, U=U): u, r, th = U(t['P']); k = value(t); a = np.cos(th * 8); c = mix(tone(k + .04, 'hot silk'), tone(k, 'deep satin'), sst(-.25, -.05, a)); c = mix(c, tone(k + .14, 'stage gold'), np.maximum(sst(.20, .12, np.abs(a + .15)) * (u < .44), sst(.43, .45, u))); return c
        lo, hi = around([U.at(-.25), U.at(.5)], .14); add('puff' + s, puff, lo, hi, 900, Wt(**{ua: lambda P, U=U: sst(-.34, .06, U(P)[0]) + .1, 'Chest': lambda P, U=U: .9 * sst(.06, -.34, U(P)[0])}), puffp, h=.0056, res=1.15)
        def gaunt(P, F=F): t, r, th = F(P); e = .40 - .13 * np.abs(np.cos(th * 2.5)) ** 1.4; return smax(np.abs(r - prof(t, [(.20, .086), (.45, .070), (.75, .053), (.98, .043)])) * .8 - .0066, np.maximum(e - t, t - .96) * F.L * .8, .004)
        def gauntp(t, F=F): u, r, th = F(t['P']); k = value(t); e = .40 - .13 * np.abs(np.cos(th * 2.5)) ** 1.4; c = heat(k + .02, np.clip((.96 - u) / .66, 0, 1)); return mix(c, tone(k + .14, 'stage gold'), np.maximum(sst(.045, .035, u - e), sst(.90, .92, u)))
        lo, hi = around([F.at(.25), F.at(1.)], .11); add('firecuff' + s, gaunt, lo, hi, 620, Wt(**{fa: 1}), gauntp, h=.0048, res=1.15)
        # red stockings with a flame up each side, and dancing shoes
        Kn, An = J['knee'] * m, J['ankle'] * m; Q = Limb(Kn, An)
        def stock(t, old, Q=Q, x=x): u, r, th = Q(t['P']); k = value(t); o = ((-th * x - pi / 2 + pi) % (2 * pi) - pi) / (2 * pi); c = flamed(tone(k, 'deep satin'), k, th / (2 * pi) + .07, (.98 - u) / .62, 5, .8); g = sst(.040, .030, np.abs(u - .06)); return mix(c, tone(k + .14, 'stage gold'), g)
        over(K, ['leg' + s], stock)
        for p in pick(K, ['leg' + s]): p['stuff'] = {'deep satin': 'linen', 'hot silk': 'linen', 'flame silk': 'linen'}
        boot(K, s, x, 'deep satin', top=.93, wide=.050, sole='stage gold', tris=700, toe=.17, stuff='damask')
        fo = A([An[0], 0, An[2]]); tu = nrm(A([.16 * x, 0, 1.])); b0 = fo + tu * .085 + A([0, .100, 0]); n = nrm(tu * .6 + A([0, 1., 0])); u_ = nrm(np.cross(n, tu)); v_ = np.cross(u_, n)
        def rose(P, b0=b0, n=n, u_=u_, v_=v_): q = P - b0; a, b, z = q @ u_, q @ v_, q @ n; r, an = np.hypot(a, b), np.arctan2(a, b); return np.minimum(smax(r - .040 - .006 * np.cos(an * 8), np.abs(z - .006 * np.cos(an * 8) - .25 * r) - .0085, .004), ell(np.stack([a, b, z], 1), (0, 0, .010), (.013, .013, .011))) * .8
        add('rosette' + s, rose, b0 - .06, b0 + .06, 300, Wt(**{'Foot_' + s: 1}), lambda t, b0=b0: (lambda r: mix(heat(value(t) + .05, np.clip(r / .05, 0, 1)), gd(t), sst(.015, .012, r)))(np.linalg.norm(t['P'] - b0, axis=1)), h=.0042)
    # ------------------------------------------------------------ a half mask of gilt leather, flames for eyebrows
    hd = pick(K, ['head'])[0]['f']; ey = [(np.array(p['lo']) + np.array(p['hi'])) / 2 for p in pick(K, ['eyeL', 'eyeR'])]
    def mq(P): q = (P - HC) / hk; X = np.abs(q[:, 0]); Y = q[:, 1]; e0 = (ey[0] - HC) / hk; ex, ey_ = abs(e0[0]), e0[1]; ed = np.hypot((X - ex) / .0265 , (Y - ey_ + .10 * (X - ex)) / .0135) - 1; lick = np.abs(((X / .030 + .3 * np.sin(Y * 40)) % 1) - .5) * 2; upper = ey_ + .050 + .030 * sst(.02, .11, X) + .030 * (1 - lick) ** 1.0; lower = ey_ - .030 + .012 * np.cos(X * 42) - .035 * np.exp(-(X / .016) ** 2); return q, X, Y, ed, upper, lower
    def mask(P): q, X, Y, ed, up_, lw = mq(P); return smax(smax(np.abs(hd(P) - .0085) - .0048, np.maximum(np.maximum(Y - up_, lw - Y), np.maximum(X - .128 - .25 * (Y - .0), .02 - q[:, 2])) * hk * .8, .003), -ed * .012, .002)
    add('mask', mask, H(-.16, -.10, .0), H(.16, .17, .20), 1500, wH, lambda t: (lambda q, X, Y, ed, up_, lw: mix(mix(gd(t), heat(value(t) + .04, np.clip((Y - up_ + .065) / .065, 0, 1)), sst(up_ - .068, up_ - .060, Y)), tone(value(t), 'soot satin'), sst(.34, .22, ed)))(*mq(t['P'])), h=.0034, res=1.9)
    # ------------------------------------------------------------ the crown: a band, flames all round that are tallest in front, and three plumes
    bc = H(0, .098, -.012); RB = A([.150, 1, .166]) * hk
    def band(P): q = (P - bc); r = np.hypot(q[:, 0] / RB[0], q[:, 2] / RB[2]); a = np.arctan2(q[:, 0], q[:, 2]); y = q[:, 1] - .10 * q[:, 2] * 0; return np.minimum(smax(np.abs(r - 1.02) * .150 * hk - .0095, np.abs(y) - .024, .006), np.hypot(np.hypot(((a * 9 / (2 * pi)) % 1 - .5) * 2 * pi / 9 * .16, y), (r - 1.09) * .15) - .0125)
    add('crownband', band, bc - [.22, .05, .23], bc + [.22, .05, .23], 760, wH, lambda t: (lambda q: (lambda a: mix(gd(t), tone(value(t) + .10, 'berry'), sst(.0155, .0135, np.hypot(((a * 9 / (2 * pi)) % 1 - .5) * 2 * pi / 9 * .16, q[:, 1])) * (np.hypot(q[:, 0] / RB[0], q[:, 2] / RB[2]) > 1.05)))(np.arctan2(q[:, 0], q[:, 2])))(t['P'] - bc), h=.0046)
    FL = []; rnd = np.random.default_rng(7)
    for i in range(15):
        a = 2 * pi * i / 15; n = A([np.sin(a), 0, np.cos(a)]); sd = A([np.cos(a), 0, -np.sin(a)]); tall = (.135 + .115 * (.5 + .5 * np.cos(a)) ** 1.5) * (1. if i % 2 == 0 else .76) * hk; b = bc + n * RB * 1.0 + A([0, .010, 0]); z = .032 * (1 if i % 2 else -1); FL.append(([b, b + n * .018 + sd * z * .5 + A([0, tall * .32, 0]), b + n * .050 - sd * z + A([0, tall * .66, 0]), b + n * .060 + sd * z * .9 + A([0, tall, 0])], .038 if i % 2 == 0 else .030, n))
    fire('firecrown', FL, wH, 3000, glowing=.5, res=1.15)
    for i, (x, l, col, tp) in enumerate(((0, 1., 'flame silk', 'deep satin'), (.085, .86, 'hot silk', 'flame silk'), (-.085, .86, 'hot silk', 'flame silk'))): feather(K, 'plume%d' % i, [H(x * .8, .12, -.10), H(x * 1.1, .12 + .20 * l, -.15), H(x * 1.5, .12 + .33 * l, -.25), H(x * 1.9, .12 + .32 * l, -.38), H(x * 2.2, .12 + .18 * l, -.47), H(x * 2.4, .0, -.49)], .082, col, wH, 800, tip=tp)
    smaller(K, ['plume?'], H(0, .10, -.10), .72)
    return K
