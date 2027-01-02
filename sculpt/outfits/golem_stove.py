"""The Golem as a tiled stove. Clay and fire are also what a stove is made of, and the best room of every house in Prague had one: a tower of green glazed tiles with pictures pressed into them, tier on tier, a cornice round each, an iron
door for the wood and a crown of tiles on top. Nothing in the house was warmer, so the washing was hung on a rail round it, and the cat slept on it.
The pictures are old ones: a bowl, which gives off more heat than a flat tile, a rose, and a cut diamond, which was the fashion around 1600. Green comes from copper in the glaze, honey from iron, cream from tin."""
from outfit import *
from golem import clayed, warm
from masonry import made, plain, courses
RAMPS.update({'stove green': ['03100e', '082822', '0e4a38', '18734e', '3ea26c', '90d6a2', 'eefff2'], 'stove honey': ['2a0f08', '5e2a0c', '985012', 'cc7e1e', 'eeaa3c', 'fcd888', 'fff8e0'], 'stove cream': ['3e3444', '7c6c68', 'b6a68e', 'ddcfb0', 'f3e9cc', 'fcf6e4', 'ffffff'], 'stove brick': ['2a0e14', '5a2020', '8c3a2a', 'b85a3e', 'd68662', 'efba98', 'fff0e0'], 'soot': ['040306', '0c0a0e', '181418', '2a2426', '423a3a', '6a605c', 'a89e96'],
              'cat': ['0e0e16', '23242e', '41434e', '666a74', '92979e', 'c4c8ca', 'f8faf8'], 'sock red': ['2c0814', '641020', 'a02028', 'cc3e34', 'e66c50', 'f6a888', 'ffe8d8'], 'sock blue': ['0c1230', '1c2c5c', '2e4c8c', '4a72b4', '78a0d2', 'b0cce8', 'f0f8ff']})
MATERIAL.update({'stove green': 'glaze', 'stove honey': 'glaze', 'stove cream': 'glaze', 'stove brick': 'fired', 'soot': 'fired', 'cat': 'hair', 'sock red': 'wool', 'sock blue': 'wool'})
@made('glaze', .20)
def _(s): P = s.P; return .035 * (noise(P, 30) - .5) + .05 * (noise(P * [1, .35, 1], 12) - .5) + .07 * sst(.3, .9, s.t['cv']), plain(s)   # glass over clay: smooth, and it ran a little before it set

# ---------------------------------------------------------------- one tile
BOWL, ROSE, GEM = 0, 1, 2
def tile(a, b, W, H, kind):
    "a tile laid flat. a, b: how far to the right and up from its middle; W, H: its size. Gives how far it stands out, and how much of each place is joint, rim and picture"
    e = np.minimum(W / 2 - np.abs(a), H / 2 - np.abs(b)); joint = sst(.0075, .0030, e); rim = np.sqrt(np.clip(1 - ((e - .0135) / .0075) ** 2, 0, 1)); m = np.maximum(np.minimum(W, H) / 2 - .024, .012); r = np.hypot(a, b) / m; ph = np.arctan2(a, b)
    R5 = .64 + .36 * np.abs(np.cos(2.5 * ph)) ** .55; r2 = r / (.36 + .20 * np.abs(np.sin(2.5 * ph)) ** .55); rose = .014 * np.sqrt(np.clip(1 - (r / R5) ** 2, 0, 1)) + .009 * np.sqrt(np.clip(1 - r2 ** 2, 0, 1)) + .006 * np.sqrt(np.clip(1 - (r / .20) ** 2, 0, 1)) - .003 * np.exp(-((r2 - 1) / .12) ** 2); lay = sst(1.03, .97, r / R5)
    bowl = -.030 * np.sqrt(np.clip(1 - r ** 2, 0, 1)) + .006 * np.exp(-((r - 1.02) / .10) ** 2) + .020 * np.sqrt(np.clip(1 - (r / (.34 + .07 * np.cos(8 * ph))) ** 2, 0, 1)); q = np.maximum(np.abs(a) / np.maximum(W / 2 - .022, .01), np.abs(b) / np.maximum(H / 2 - .022, .01)); gem = .030 * np.clip(1 - q, 0, 1)
    return .0075 * rim - .012 * joint + np.choose(kind, [bowl, rose, gem]) * (e > .018), joint, rim, np.choose(kind, [sst(.46, .40, r / (.92 + .17 * np.cos(8 * ph))), lay, sst(.34, .28, q)]) * (e > .018)
def rows(t, R):
    "which row of tiles, from a list of (from, to)"
    i = np.zeros(len(t), int); d = np.full(len(t), 9.)
    for j, (a, b) in enumerate(R): e = np.maximum(a - t, t - b); w = e < d; d[w] = e[w]; i[w] = j
    return i, d
def six(l, rad, off, R, K0):
    "six tiles round a limb in rows, with flat sides. rad: how thick it is along its length. Gives f(P) -> how far outside, and what lies there"
    R = A(R, float)
    def at(P):
        t, r, th = l(P); w = pi / 3; f = (th + off) / w; i = np.round(f); q = (f - i) * w; rr = prof(t, rad); j, out = rows(t, R); W = rr * 2 * np.sin(w / 2) * 1.03; H = (R[j, 1] - R[j, 0]) * l.L; b = (t - R[j].mean(1)) * l.L; a = r * np.sin(q); kind = ((i.astype(int) + j + K0) % 2) + 1
        h, jo, ri, pi_ = tile(a, np.clip(b, -H / 2, H / 2), W, H, kind); on = sst(.012, .0, out * l.L); return r * np.cos(q) - rr * np.cos(w / 2) * 1.03 - h * on, np.ones(len(P)), jo * on, ri * on, pi_ * on, kind, (i * 7 + j * 3 + K0) % 5
    return at
def bands(l, L):
    "mouldings round a limb: [(where, half as high, how thick)], in metres"
    def f(P): t, r, _ = l(P); return np.min([np.hypot(np.maximum(np.abs((t - a) * l.L) - h * .5, 0), np.maximum(r - R + h * .5, 0)) - h * .5 for a, h, R in L], 0)
    return f
def bun(P, c, ax, r, n=12, flat=.86):
    "a ribbed ball"
    q = P - c; ax = nrm(A(ax, float)); s = nrm(np.cross(ax, A([.31, .2, .9]))); u = np.cross(ax, s); h = q @ ax; x, z = q @ s, q @ u; ph = np.arctan2(x, z); return (np.sqrt(x * x + z * z + (h / flat) ** 2) - r - .006 * np.abs(np.cos(ph * n / 2)) ** .6) * .9
def lobed(u, v):
    "the outline of a tile of the crown, 1 high and about as wide: three round leaves on a foot. Below 0 is inside"
    return smin(smin(np.maximum(np.abs(u) - .36 + .12 * v, np.abs(v - .2) - .22), np.hypot(u, v - .70) - .27, .06), np.minimum(np.hypot(u - .30, v - .44), np.hypot(u + .30, v - .44)) - .19, .05)

def glazed(K, heat, what):
    "what(P): how much of each place is tile, joint, rim, picture, which picture, and a number of the tile's own. What is no tile is honey"
    def f(t):
        P = t['P']; k = K.value(t); k = .46 + 1.05 * (k - .47); on, jo, ri, pc, kind, own = what(P); run = noise(P * [1, .3, 1], 20) - .5; c = tone(k - .02 + .018 * (own - 2) + .10 * run, 'stove green'); c = mix(c, tone(k - .16, 'stove green'), .75 * sst(-.05, -.5, t['cv'])); c = mix(c, tone(k + .10, 'stove green'), .8 * ri * sst(.0, .5, t['cv'] + .3))
        c = mix(c, tone(k + .05 + .06 * run, 'stove cream'), pc * (kind == ROSE)); c = mix(c, tone(k + .04, 'stove honey'), pc * ((kind == BOWL) + .0)); c = mix(c, tone(k + .03 + .08 * run, 'stove honey'), 1 - on); j = jo * on; c = mix(c, tone(k - .20, 'soot'), .9 * j); g = j * np.clip(heat(P), 0, 1); c = mix(c, tone(.30 + .55 * sst(.3, .9, g), 'kiln'), sst(.25, .55, g)); glow(c, .8 * sst(.25, .55, g)); return c
    return f

def build():
    K = dress('golem', ['tiles', 'hoop*', 'girdle']); J, Wt, HC, hk, low = K.J, K.Wt, K.HC, K.hk, K.low; H = lambda x, y, z: HC + A([x, y, z]) * hk; drop(K, ['trunk', 'arm?', 'leg?']); p = lambda *a: A(a, float) + low
    honey = dict(clay='stove honey', loam='stove honey', mud='stove honey'); dye(K, ['hand?', 'foot?'], **honey); dye(K, ['stones?'], cobble='stove green', loam='stove cream'); dye(K, ['face', 'plug'], clay='stove cream', loam='stove cream', mud='stove cream')
    # ------------------------------------------------------------ the trunk: a fire box, and a wider tier on top of it
    TIER = [(.745, 1.012), (1.064, 1.366)]
    DOOR = A([0, .868]); arch = lambda x, y: np.where(y > DOOR[1] + .02, np.hypot(x, y - DOOR[1] - .02) - .098, np.maximum(np.abs(x) - .098, DOOR[1] - .098 - y))
    def box(P):
        q = P - low; x, y, z = q[:, 0], q[:, 1], q[:, 2]; up = sst(1.02, 1.06, y); X = .272 + .088 * up; Z = .236 + .004 * up; z = z - .020 + .050 * up; a, b = np.abs(x) - X + .045, np.abs(z) - Z + .045; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - .045, x, y, z, X, Z, b + .03 * 0 > a
    def face(P):
        d, x, y, z, X, Z, fr = box(P); j, out = rows(y, A(TIER)); T = A(TIER)[j]; n = np.where(fr, 4, 2); n = np.where(fr & (j == 0) & (z > 0), 4, n); half = np.where(fr, X, Z); W = 2 * half / n; u = np.where(fr, x * np.sign(z), -z * np.sign(x)); i = np.clip(np.floor((u + half) / W), 0, n - 1); a = u + half - (i + .5) * W
        m = T.mean(1); hi = y > m; HH = (T[:, 1] - T[:, 0]) / 2; b = y - (T[:, 0] + HH * (.5 + hi)); kind = np.where(j == 0, np.where(hi, BOWL, GEM), ((i + hi).astype(int) % 2) + 1); h, jo, ri, pc = tile(a, np.clip(b, -HH / 2, HH / 2), W, HH, kind); on = sst(.010, .0, out); return d, h, on, jo, ri, pc, kind, (i * 3 + hi * 2 + j + 2 * fr) % 5, y, u
    MOLD = [(.722, .026, .020), (1.026, .016, .020), (1.048, .018, .042), (1.380, .016, .018), (1.408, .020, .046)]   # the cornices: at what height, half as high, how far out
    def lid(q): g = lambda u: sst(.44, .485, np.abs(u % 1 - .5)); u, v = (q[:, 0] + q[:, 2]) / .125, (q[:, 0] - q[:, 2]) / .125; return np.maximum(g(u), g(v)) * sst(1.418, 1.424, q[:, 1]) * sst(.130, .140, np.hypot(q[:, 0], q[:, 2] + .02))   # flat tiles laid cornerwise on top
    def trunk(P):
        d, h, on, *_, y, u = face(P); d = np.maximum(d - h * on, .725 - y); q = P - low
        for m, hh, o in MOLD: d = smin(d, np.hypot(np.maximum(np.abs(y - m) - hh * .55, 0), np.maximum(box(P)[0] - o + hh * .45, 0)) - hh * .45 - .003 * np.abs(np.cos(u * pi / .034)) * (o > .03), .004)
        top = box(P)[0]; d = smax(d, y - 1.424 + .30 * np.minimum(top, 0) , .012); d = np.minimum(d, smax(np.hypot(q[:, 0], q[:, 2] + .02) - prof(y, [(1.40, .175), (1.47, .135), (1.52, .125), (1.60, .120)]), np.maximum(1.40 - y, P[:, 1] - HC[1] + .03), .02))
        d = d + .006 * lid(q); return smax(d, -np.maximum(arch(q[:, 0], q[:, 1]), .13 - q[:, 2]), .004) * .9
    heat = lambda P: 1.3 * warm(P, p(0, .87, .25), .26) + .9 * warm(P, p(0, 1.10, .2), .16); plaster = glazed(K, heat, lambda P: face(P)[2:8])
    def trunkp(t):
        q = t['P'] - low; c = plaster(t); y = q[:, 1]; k = K.value(t); inn = sst(.004, -.002, arch(q[:, 0], q[:, 1])) * (q[:, 2] > .10) * sst(.252, .244, q[:, 2]); lit = np.clip(.95 - 1.6 * np.maximum(y - .86, 0) / .15 + .3 * (noise(t['P'], 30) - .5) - 2.2 * np.maximum(q[:, 2] - .19, 0) / .06, .0, 1)
        return (lambda o: (glow(o, inn * sst(.3, .6, lit)), o)[1])(mix(mix(c, mix(np.where(((np.floor((q[:, 0] + q[:, 2]) / .125) + np.floor((q[:, 0] - q[:, 2]) / .125)) % 2 > .5)[:, None], tone(k - .06, 'stove green'), tone(k - .10, 'stove cream')), tone(k - .2, 'soot'), .8 * lid(q)), sst(1.418, 1.426, y)), mix(tone(k - .1, 'soot'), tone(.25 + .6 * lit, 'kiln'), sst(.15, .5, lit)), inn))
    K.add('stove_trunk', trunk, p(-.43, .68, -.35), p(.43, 1.50, .33) + [0, .12, 0], 6200, K.wT, trunkp, h=.0056, res=1.15, stuff=dict(kiln='none'))
    # the fire and its door
    FL = [((-.052, .775), .030, .125), ((-.018, .775), .034, .175), ((.022, .775), .032, .145), ((.056, .775), .028, .105)]
    def fire(P):
        q = P - low; d = np.full(len(P), 9.)
        for i, ((x, y), r, h) in enumerate(FL): v = np.clip((q[:, 1] - y) / h, 0, 1.2); xx = q[:, 0] - x - .016 * np.sin(v * 5 + i * 2.1) * v; d = np.minimum(d, (np.hypot(xx, (q[:, 2] - .205 - .008 * np.sin(i * 2.))) - r * np.sqrt(np.clip(v * 4, 0, 1)) * np.clip(1 - v, 0, 1) ** .8 + .001) * .6)
        logs = np.minimum(cap(q, (-.085, .785, .200), (.060, .795, .232), .020), cap(q, (.085, .783, .196), (-.045, .800, .236), .019)); return np.minimum(d, logs)
    def firep(t): q = t['P'] - low; logs = np.minimum(cap(q, (-.085, .785, .200), (.060, .795, .232), .020), cap(q, (.085, .783, .196), (-.045, .800, .236), .019)) < .002; v = np.clip((q[:, 1] - .775) / .16, 0, 1); g = np.where(logs, .30 * (noise(t['P'], 70) > .5), 1.); c = np.where(logs[:, None], mix(tone(K.value(t) - .2, 'soot'), tone(.35 + 0 * v, 'kiln'), g / .3 * .8), tone(.96 - .62 * v, 'kiln')); glow(c, np.where(logs, g, 1.)); return c
    K.add('fire', fire, p(-.11, .755, .15), p(.11, .97, .26), 520, K.wT, firep, h=.0042, res=1.2, stuff=dict(kiln='none'))
    hinge = p(.122, 0, .292); hd = nrm(A([.975, 0, .22])); hn = np.cross(hd, A([0, 1., 0])) * -1
    def iron(P):
        q = P - low; x, y, z = q[:, 0], q[:, 1], q[:, 2]; a = arch(x, y); d = smax(np.abs(a - .012) - .014, np.abs(z - .268) - .020, .006); bars = np.maximum(np.minimum(np.abs((x + .0245) % .049 - .0245), np.abs(y - .895)) - .0060, np.maximum(np.abs(z - .262) - .006, a)); d = np.minimum(d, bars)
        u = (P - hinge) @ hd; w = (P - hinge) @ hn; l = smax(arch(u - .112, y) - .004, np.abs(w) - .0075, .004); star = np.hypot(u - .112, y - .925) - .026 - .010 * np.cos(5 * np.arctan2(u - .112, y - .925)); l = np.maximum(l, -star); l = np.minimum(l, np.maximum(arch(u - .112, y) - .004, np.maximum(-arch(u - .112, y) - .014, np.abs(w) - .0125)))
        for yy in (.815, .935): l = np.minimum(l, np.minimum(np.maximum(np.maximum(np.abs(y - yy) - .009, np.abs(u - .065) - .075), np.abs(w) - .0125), np.hypot(u, w) + 0 * y - .014 + 9 * (np.abs(y - yy) > .022)))
        return np.minimum(l, np.hypot(np.hypot(u - .190, y - .862) - .018, np.abs(w) - .012) - .0055)
    K.add('door', iron, p(-.14, .74, .22), p(.36, 1.03, .40), 1250, K.wT, K.metal('steel', k0=.02), h=.0040, res=1.1)
    # ------------------------------------------------------------ arms and legs: six tiles round, a ribbed ball for each joint
    for s, x in (('L', 1), ('R', -1)):
        l = K.L[s]; U, F, T, Q, big = l.U, l.F, l.T, l.Q, l.big; ht = lambda P, l=l: .9 * warm(P, l.El, .17) + .7 * warm(P, l.F.at(.55), .15)
        ua = six(U, [(.3, .136 * big), (.9, .128 * big)], .5, [(.38, .84)], 0); fa = six(F, [(.1, .150 * big), (.5, .172 * big), (.95, .150 * big)], .2, [(.20, .56), (.585, .945)], 1 + (x > 0)); bd = bands(F, [(.965, .020, .164 * big), (1.005, .016, .146 * big), (.572, .012, .176 * big)]); ball = lambda P, l=l, big=big: bun(P, l.El, l.F.y + l.U.y, .138 * big)
        def arm(P, ua=ua, fa=fa, bd=bd, ball=ball, U=U, F=F):
            tu, tf = U(P)[0], F(P)[0]; a = smax(ua(P)[0], np.maximum(.10 - tu, tu - .90) * U.L, .008); b = smax(fa(P)[0], np.maximum(.13 - tf, tf - 1.05) * F.L, .008); return np.minimum(np.minimum(a, b), np.minimum(bd(P), ball(P))) * .9
        def what(P, ua=ua, fa=fa, bd=bd, ball=ball, U=U, F=F):
            a, b = ua(P), fa(P); tu, tf = U(P)[0], F(P)[0]; up = np.maximum(a[0], np.maximum(.10 - tu, tu - .90) * U.L) < np.maximum(b[0], np.maximum(.13 - tf, tf - 1.05) * F.L); o = [np.where(up, i, j) for i, j in zip(a[1:], b[1:])]; o[0] = o[0] * (np.minimum(bd(P), ball(P)) > .0035); return o
        lo, hi = around([U.at(.1), l.El, F.at(1.04)], .215); K.add('stove_arm' + s, arm, lo, hi, 2500, l.wA, glazed(K, ht, what), h=.0060)
        # the shoulder: a ribbed dome, and a crown of tiles round the outside of it
        Sh = l.Sh; ax = nrm(A([.46 * x, 1., -.06])); out = nrm(A([x, 0, 0]) - ax * (ax[0] * x)); fr = np.cross(ax, out) * -x; wd = Wt(**{'Chest': .38, 'UpperArm_' + s: .62}); R_ = .186 * big; c0 = Sh + A([.006 * x, .010, -.004])
        def dome(P, c0=c0, ax=ax, out=out, fr=fr, R_=R_):
            q = P - c0; h = q @ ax; u, v = q @ out, q @ fr; rr = np.hypot(u, v); ph = np.arctan2(v, u); on = sst(.02, .06, rr); d = np.sqrt(rr * rr + (h / 1.06) ** 2) - R_ - .009 * np.abs(np.cos(ph * 7)) ** .6 * on * (h > .0); d = smax(d, -.02 - h, .01); d = np.minimum(d, np.hypot(np.maximum(np.abs(h - .0) - .010, 0), np.maximum(rr - R_ - .010, 0)) - .010)
            return np.minimum(d, np.minimum(np.linalg.norm(q - ax * (R_ * 1.06 + .018), axis=1) - .024, np.hypot(np.maximum(np.abs(h - R_ * 1.06 + .004) - .006, 0), np.maximum(rr - .030, 0)) - .006)) * .9
        def domep(t, c0=c0, ax=ax, out=out, fr=fr, R_=R_): q = t['P'] - c0; h = q @ ax; u, v = q @ out, q @ fr; rr = np.hypot(u, v); k = .46 + 1.05 * (K.value(t) - .47); run = noise(t['P'], 16) - .5; rib = np.abs(np.cos(np.arctan2(v, u) * 7)); c = mix(tone(k + .02 + .1 * run, 'stove green'), tone(k - .14, 'stove green'), sst(.35, .0, rib) * (rr > .03)); return mix(c, tone(k + .03, 'stove honey'), np.maximum(sst(.024, .020, h), sst(R_ * 1.06 - .012, R_ * 1.06 - .008, h)))
        K.add('dome' + s, dome, c0 - .26, c0 + .26, 950, wd, domep, h=.0056)
        M = []
        for a in np.linspace(-1.62, 1.62, 7): r = out * np.cos(a) + fr * np.sin(a); v = nrm(ax * .80 + r * .62); n = nrm(r - v * (r @ v)); M.append((c0 + r * (R_ + .010) + ax * .006, np.cross(v, n), v, n))
        crown(K, 'crest' + s, M, .112, wd, 900)
        # the leg
        th = six(T, [(.1, .168), (.5, .170), (.9, .156)], 0., [(.26, .80)], x > 0); sh = six(Q, [(.1, .146), (.6, .160), (1.1, .168)], .5, [(.24, .62), (.645, 1.02)], 1); bl = bands(Q, [(.632, .012, .166), (1.05, .020, .182), (1.10, .020, .196)]); kn = lambda P, l=l, x=x: bun(P, l.Kn + A([.002 * x, .006, .022]), (0, 1, 0), .142); hl = lambda P, l=l: .9 * warm(P, l.Kn, .18)
        def leg(P, th=th, sh=sh, bl=bl, kn=kn, T=T, Q=Q):
            tt, tq = T(P)[0], Q(P)[0]; a = smax(th(P)[0], np.maximum(-.05 - tt, tt - .88) * T.L, .008); b = smax(sh(P)[0], np.maximum(.15 - tq, tq - 1.10) * Q.L, .008); return np.maximum(np.minimum(np.minimum(a, b), np.minimum(bl(P), kn(P))), .030 - P[:, 1]) * .9
        def whatl(P, th=th, sh=sh, bl=bl, kn=kn, T=T, Q=Q):
            a, b = th(P), sh(P); tt, tq = T(P)[0], Q(P)[0]; up = np.maximum(a[0], np.maximum(-.05 - tt, tt - .88) * T.L) < np.maximum(b[0], np.maximum(.15 - tq, tq - 1.10) * Q.L); o = [np.where(up, i, j) for i, j in zip(a[1:], b[1:])]; o[0] = o[0] * (np.minimum(bl(P), kn(P)) > .0035); return o
        lo, hi = around([T.at(-.05), l.Kn, Q.at(1.)], .205); lo[1] = .025; K.add('stove_leg' + s, leg, lo, hi, 2100, l.wL, glazed(K, hl, whatl), h=.0062, res=.95)
    # ------------------------------------------------------------ on his head: the crown of the stove, and who sleeps in it
    M = []; c0 = H(0, .158, -.008)
    for a in np.linspace(0, 2 * pi, 10)[:-1] + pi / 9: r = A([np.sin(a), 0, np.cos(a)]); v = nrm(A([0, 1., 0]) + r * .42); n = nrm(r - v * (r @ v)); M.append((c0 + r * A([.136, 0, .134]) * hk, np.cross(v, n), v, n))
    crown(K, 'crown', M, .100 * hk, Wt(Head=1), 1150, band=lambda P: (lambda q: np.hypot(np.maximum(np.abs(q[:, 1]) - .010, 0), np.maximum(np.abs(np.hypot(q[:, 0], q[:, 2] * 1.01) - .128 * hk) - .012, 0)) - .009)(P - c0))
    cat(K, H, hk)
    # ------------------------------------------------------------ on his back: the chimney, and a rail with the washing
    o = p(.205, 1.34, -.215); y_ = nrm(A([.06, 1., -.05])); x_ = nrm(np.cross(y_, A([0, 0, 1.]))); z_ = np.cross(x_, y_); B = np.stack([x_, y_, z_], 1); wc = Wt(Chest=1)
    def chim(P):
        q = (P - o) @ B; x, y, z = q.T; w = .066 + .018 * (np.abs(y - .395) < .022); d = np.maximum(np.maximum(np.abs(x), np.abs(z)) - w, np.maximum(-y, y - .460)); fx = np.abs(x) > np.abs(z); u = np.where(fx, z, x) + .5 * w; r = np.floor(y / .044); m = np.minimum(np.abs((y / .044) % 1 - .5), 9); g = np.abs(((u / .088 + .5 * (r % 2)) % 1) - .5); gr = np.maximum(sst(.40, .47, m), sst(.43, .475, g))
        return np.maximum(d + .0055 * gr + .004 * (noise(P, 30) - .5), -np.maximum(np.maximum(np.abs(x), np.abs(z)) - .040, .36 - y))
    def chimp(t): q = (t['P'] - o) @ B; x, y, z = q.T; k = K.value(t); w = .066 + .018 * (np.abs(y - .395) < .022); fx = np.abs(x) > np.abs(z); u = np.where(fx, z, x) + .5 * w; r = np.floor(y / .044); m = np.abs((y / .044) % 1 - .5); f = u / .088 + .5 * (r % 2); g = np.abs(f % 1 - .5); c = tone(k + .02 + .07 * np.sin(np.floor(f) * 5.1 + r * 3.7), 'stove brick'); c = mix(c, tone(k + .10, 'stove cream') * [.86, .82, .78], np.maximum(sst(.40, .46, m), sst(.43, .47, g)) * .85); return mix(c, tone(k - .12, 'soot'), np.maximum(.85 * sst(.40, .47, y + .05 * (noise(t['P'], 25) - .5)), 1. * (np.maximum(np.abs(x), np.abs(z)) < .046) * (y > .35)))
    lo, hi = around([o, o + y_ * .46], .10); K.add('chimney', chim, lo, hi, 900, wc, chimp, h=.0052, stuff={'stove cream': 'fired'})
    washing(K, p); return K

def crown(K, name, M, size, w, tris, band=None):
    "tiles with three leaves that stand in a row. M: [(foot, to its left, up, out)]"
    M = [(A(c), np.stack([a, b, n], 1)) for c, a, b, n in M]
    def near(P):
        d = np.full(len(P), 9.); uv = np.zeros((len(P), 2)); who = np.zeros(len(P), int)
        for i, (c, R) in enumerate(M): q = (P - c) @ R / size; e = lobed(q[:, 0], q[:, 1]); th = .085 + .05 * np.sqrt(np.clip(1 - ((q[:, 0] / .2) ** 2 + ((q[:, 1] - .62) / .28) ** 2), 0, 1)) * (q[:, 2] > 0); e = smax(e, np.abs(q[:, 2] + .25 * q[:, 1] * (1 - q[:, 1]) * 0) - th, .06) * size; m = e < d; d[m] = e[m]; uv[m] = q[m][:, :2]; who[m] = i
        return d, uv, who
    def f(P): d = near(P)[0]; return d * .9 if band is None else np.minimum(d, band(P)) * .9
    def paint(t):
        d, uv, who = near(t['P']); k = .46 + 1.05 * (K.value(t) - .47); e = lobed(*uv.T); u, v = uv.T; c = tone(k + .04, 'stove honey'); c = mix(c, tone(k + .0, 'stove green'), sst(-.075, -.095, e)); r = np.hypot(u, v - .66); c = mix(c, tone(k + .08, 'stove cream'), sst(.145, .125, r * (1 + .0 * who))); return c if band is None else mix(tone(k + .02, 'stove honey'), c, band(t['P']) > .003)
    lo, hi = around([c + R[:, 1] * size * .5 for c, R in M], size * .72); K.add(name, f, lo, hi, tris, w, paint, h=.0048, res=1.15)

def cat(K, H, hk):
    "curled up, its chin on the edge"
    Wt = K.Wt; w = Wt(Head=1); an = np.linspace(.75, 5.35, 9); C = curve([H(np.sin(a) * .078, .232 + .006 * np.sin(a * 2), -.014 + np.cos(a) * .076) for a in an], 30); TH = [(0, .050), (.18, .068), (.45, .064), (.72, .058), (.92, .046), (1, .038)]; hc = H(-.030, .258, .104); fw = nrm(A([.22, -.16, 1.])); rt = nrm(np.cross(A([0, 1., 0]), fw)); up = np.cross(fw, rt); R = np.stack([rt, up, fw], 1); loc = lambda P: (P - hc) @ R / hk
    tail = curve([H(.066, .215, .060), H(.124, .225, .050), H(.158, .190, .030), H(.172, .120, .022), H(.170, .050, .034), H(.186, .002, .050)], 22)
    def f(P):
        T, O, _ = along(P, C); d = np.sqrt((O * O).sum(1)) - prof(T, TH) * hk; d = blend(.02, d, ell(P, H(.062, .226, .052), A([.050, .050, .048]) * hk)); q = loc(P); h = blend(.014, ell(q, (0, 0, 0), (.050, .042, .044)), ell(q, (0, -.014, .036), (.026, .019, .022)), ell(q, (0, .012, .030), (.022, .016, .018)))
        for sx in (1, -1): e = q - [.030 * sx, .046, -.004]; v = np.clip((e[:, 1] + .016) / .046, 0, 1); h = smin(h, smax(np.hypot(e[:, 0] - .006 * sx * v, e[:, 2] * 1.7) - .021 * (1 - v) - .001, np.abs(e[:, 1] - .006) - .024, .004), .004)
        d = np.minimum(d, h * hk); d = blend(.008, d, cap(P, H(-.085, .222, .060), H(-.088, .196, .128), .020 * hk, .017 * hk)); T, O, _ = along(P, tail); d = blend(.008, d, np.sqrt((O * O).sum(1)) - prof(T, [(0, .022), (.5, .018), (.9, .016), (1, .010)]) * hk); return (d - .004 * (noise(P * [1, .6, 1], 110) - .5)) * .85
    def paint(t):
        P = t['P']; q = loc(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; hd = ell(q, (0, .006, .004), (.056, .066, .064)) < .0; T, O, _ = along(P, C); T2, O2, _ = along(P, tail); tl = (O2 * O2).sum(1) < (.026 * hk) ** 2; s = np.where(tl, np.sin(T2 * 44), np.sin(T * 40 + 2.5 * noise(P, 20))); s = np.where(hd, np.sin(x * 260 * (y > .012) + 0) * (y > .012) * (x < .024) - .3, s); k = K.value(t) + .03
        n = noise(P * [1, .4, 1], 160) - .5; c = mix(tone(k + .10 + .2 * n, 'cat'), tone(k - .17 + .2 * n, 'cat'), sst(.25, .6, s)); m = lambda c, to, a: mix(c, np.tile(A(to, float), (len(c), 1)), np.clip(a, 0, 1)); white = np.maximum(hd * sst(1.15, .9, np.hypot(x / .024, (y + .020) / .020)) * (z > .02), (np.linalg.norm(P - H(-.088, .196, .128), axis=1) < .030 * hk) * 1.); white = np.maximum(white, tl * sst(.90, .95, T2))
        c = mix(c, tone(k + .26 + .15 * n, 'cat'), white); c = m(c, [.90, .52, .50], hd * sst(1.2, .8, np.hypot(x / .0062, (y + .0060) / .0045)) * (z > .04)); c = m(c, [.06, .05, .07], hd * np.exp(-((y - .009 + .9 * (x - .022) ** 2 * 30 * -1) / .0021) ** 2) * (np.abs(x - .022) < .011) * (z > .01)); ear = hd * (y > .036) * (z > -.006) * (x > .022) * (x < .040) * (y < .060); return mix(c, c * [1.15, .78, .74], .8 * ear)
    lo, hi = around(np.concatenate([C, tail, [hc]]), .085 * hk); K.add('stove_cat', f, lo, hi, 1700, w, paint, h=.0046, res=1.45)

def washing(K, p):
    "a pole on two iron hooks, two stockings that are no pair, and a towel"
    Wt = K.Wt; Y, Z = 1.046, -.335; at = p(0, Y, Z); w0 = K.wT(at[None])[0]; w = lambda P: np.tile(w0, (len(P), 1))
    def pole(P): q = P - at; d = cap(q, (-.285, 0, 0), (.285, 0, 0), .0125); return np.minimum(d, np.minimum.reduce([np.minimum(ell(q, (.290 * s, 0, 0), (.022, .022, .022)), np.minimum(cap(q, (.215 * s, .0, .075), (.215 * s, -.024, .010), .008), cap(q, (.215 * s, -.024, .010), (.215 * s, -.006, -.020), .008))) for s in (1, -1)]))
    K.add('pole', pole, at - [.33, .05, .05], at + [.33, .05, .10], 420, w, lambda t: (lambda q: np.where(((np.abs(np.abs(q[:, 0]) - .215) < .012) & (np.hypot(q[:, 1], q[:, 2]) > .0135))[:, None], K.metal('steel')(t), tone(K.value(t) + .05 * np.sin(q[:, 1] * 900), 'wood')))(t['P'] - at), h=.0042)
    for n, x, ln, toe, col, trim in (('sockA', -.135, .215, -1, 'sock red', 'stove cream'), ('sockB', .150, .185, 1, 'sock blue', 'sock red')):
        o = at + [x, 0, 0]; S = curve([(0, .012, .0), (0, -.06, -.020), (.0, -ln * .72, -.018), (.012 * toe, -ln * .95, -.016), (.060 * toe, -ln * 1.10, -.018), (.105 * toe, -ln * 1.12, -.022)], 26); TH = [(0, .040), (.25, .039), (.60, .032), (.80, .036), (.95, .028), (1, .018)]
        def sock(P, o=o, S=S): q = P - o; T, O, _ = along(q, S); d = (np.sqrt(O[:, 0] ** 2 + O[:, 1] ** 2 + (O[:, 2] * 2.1) ** 2) - prof(T, TH)) * .55; over = np.maximum(np.maximum(np.abs(q[:, 0]) - .040, np.abs(np.hypot(q[:, 1], q[:, 2]) - .018) - .0045), -q[:, 1]); tab = np.maximum(np.maximum(np.abs(q[:, 0]) - .040, np.abs(q[:, 2] - .018) - .0045), np.maximum(q[:, 1], -.055 - q[:, 1])); return smin(d, np.minimum(over, tab), .006) + .0016 * np.cos(q[:, 0] * 900) * (T < .3)
        def sockp(t, o=o, S=S, col=col, trim=trim, n=n): T, O, _ = along(t['P'] - o, S); k = K.value(t) + .02; b = sst(-.1, .1, np.sin(T * 46)) if n == 'sockA' else np.maximum(sst(.80, .83, T), np.exp(-((T - .70) / .035) ** 4)); return mix(tone(k, col), tone(k + .04, trim), b)
        lo, hi = around(o + S, .062); K.add(n, sock, lo, hi, 330, w, sockp, h=.0044, stuff={'stove cream': 'wool'})
    o = at + [.008, 0, 0]
    def towel(P): q = P - o; wv = .006 * np.sin(q[:, 0] * 75) * sst(0, -.1, q[:, 1]); z = q[:, 2] + wv; over = np.maximum(np.abs(np.hypot(q[:, 1], q[:, 2]) - .0185) - .005, -q[:, 1]); legs = np.minimum(np.maximum(np.abs(z + .0185) - .005, np.maximum(q[:, 1], -.235 - q[:, 1])), np.maximum(np.abs(q[:, 2] - .0185) - .005, np.maximum(q[:, 1], -.10 - q[:, 1]))); return np.maximum(np.minimum(over, legs), np.abs(q[:, 0]) - .060) * .8
    def towelp(t): q = t['P'] - o; k = K.value(t) + .05; y = -q[:, 1]; b = np.maximum(np.exp(-((y - .165) / .010) ** 4), np.maximum(np.exp(-((y - .190) / .005) ** 4), np.exp(-((y - .140) / .005) ** 4))); return mix(tone(k, 'white'), tone(k, 'sock red'), b)
    K.add('towel', towel, o - [.075, .25, .04], o + [.075, .035, .04], 300, w, towelp, h=.0044)
