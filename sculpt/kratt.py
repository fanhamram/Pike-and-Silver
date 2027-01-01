"""Kratt, a servant out of Estonian folklore: farm tools and straw bound together, woken by three drops of blood.   python kratt.py out.pkl [final]

Everything on him is something from a barn. A bucket for a head, with a sickle stuck in it; an ox yoke for shoulders; a sheaf for a body; a scythe
and a hay rake for hands; pitchforks for feet; a broken cartwheel on his back that the wind turns. The belt is the woven red and white kind
worn in Estonia. He is all long thin lines, so that nobody takes him for Leshy, who is thick and low."""
from common import *
S = dict(hand=1., head=1.34, leg=1.26, wide=1.10, arm=1.52, sunk=.03, ahead=.17, tris=.57)

def turnm(y, p, r):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_euler('YXZ', [y, p, r]).as_matrix()
def tube(P, c, r):
    "a rounded tube along a curve; r: [(share of its length, radius)]"
    T, O, D = along(P, c); return np.sqrt((O * O).sum(1)) - prof(T, r)
def up_to(n):
    n = nrm(A(n, float)); x = nrm(np.cross(n, A([.13, .2, 1.]))); return np.stack([x, n, np.cross(x, n)], 1)
def lash(P, L, t, R, turns=3, rr=.013):
    "rope wound round a pole: turns of it side by side, each twisted from three strands"
    u, r, th = L(P); y = (u - t) * L.L + th / (2 * pi) * rr * .6; n = np.clip(np.round(y / (rr * 1.75) + (turns - 1) / 2), 0, turns - 1) - (turns - 1) / 2; y = y - n * rr * 1.75; a = np.arctan2(y, r - R); return np.hypot(r - R, y) - rr * (.90 + .17 * np.cos(3 * a + th * R / rr * 1.6))

def sheaf(o, n, L, R, N, seed, core=.55, thick=.0105, short=.62, layers=2, bow=0.):
    "a bundle of straw that opens along n: tufts of uneven length, in layers, round a full middle. R: [(share of L, radius)]"
    o = A(o, float); M = up_to(n); ln = np.random.default_rng(seed).uniform(short, 1., (layers, N)); sh = np.random.default_rng(seed + 50).uniform(-1, 1, (layers, N))
    def loc(P): q = (P - o) @ M; return q[:, 1] / L, np.hypot(q[:, 0], q[:, 2]), np.arctan2(q[:, 0], q[:, 2])
    def each(P):
        y, r, a = loc(P); Ry = prof(y, R); out = []
        for k in range(layers):
            u = a / (2 * pi) * N + .47 * k + .22 * np.sin(y * 5 + k) * sst(.2, 1, y); i = np.floor(u).astype(int) % N; f = u - np.floor(u) - .5; l = ln[k][i] * (1 - .10 * k); v = np.clip(y / l, 0, 1); half = prof(v, [(0, .50), (.45, .46), (.75, .27), (1, .04)])
            Rk = Ry * (1 - .17 * k) + sh[k][i] * .016 * sst(.3, 1., v) + .006 * np.cos(f * 2 * pi) + .0022 * np.cos(f * 2 * pi * 4); d = smax((np.abs(r - Rk) - thick) * .8, (np.abs(f) - half) * 2 * pi * np.maximum(r, .012) / N * .8, .006); out.append((smax(d, np.maximum(y - l, -.04 - y) * L, .005), f, v, sh[k][i], k))
        return y, r, Ry, out
    def f(P): y, r, Ry, out = each(P); return np.minimum(np.min([e[0] for e in out], 0), smax(r - Ry * .80, np.maximum(y - core, -.05 - y) * L, .012))
    return f, each
def straws(value, each, col='straw', k0=0.):
    def p(t):
        y, r, Ry, out = each(t['P']); D = np.stack([e[0] for e in out]); i = D.argmin(0); g = lambda j: np.choose(i, [e[j] for e in out]); k = value(t) + k0 - .16 * sst(.22, 0, y) + .09 * g(3) + .10 * np.cos(g(1) * 2 * pi * 4) + .13 * (g(2) - .45) - .10 * i; return tone(k, col)
    return p

def build():
    def own(J, HC):
        c = J['chest']; b = [('Jaw', 'Head', HC + A([0, -.125, .0]) * S['head']), ('Wheel', 'Chest', c + A([0, .095, -.265])), ('SashL', 'Hips', J['hips'] + A([.03, .05, .12])), ('SkirtF', 'Hips', J['hips'] + A([0, .04, .06])), ('SkirtB', 'Hips', J['hips'] + A([0, .04, -.06]))]; return b
    K = kit(S, own); J, HC, H, hk, add, Wt, value, dy, metal = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.metal
    wood = lambda k0=.03, col='oldwood': (lambda t: tone(value(t) + k0, col))
    iron = lambda k0=.0: metal('rust', k0=k0)
    ropep = lambda t: tone(value(t) + .10, 'sack')
    LJ = {}   # limbs
    grain = lambda L: dict(grain=lambda P: np.stack([(P - L.a) @ L.x, (P - L.a) @ L.y, (P - L.a) @ L.z], 1))   # wood that runs along a limb
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.30 + dy, 1.16 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.16 + dy, 1.30 + dy, P[:, 1]))
    # ------------------------------------------------------------ the body: one sheaf, pinched by its belt
    sec = lambda P: (np.arctan2(P[:, 0], P[:, 2] / .86), np.hypot(P[:, 0], P[:, 2] / .86))
    tp = [(.98 + dy, .085), (1.05 + dy, .078), (1.13 + dy, .092), (1.26 + dy, .140), (1.37 + dy, .158), (1.46 + dy, .140), (1.53 + dy, .100), (1.60 + dy, .070)]
    def trunk(P): th, r = sec(P); y = P[:, 1]; w = th + .9 * (y - 1.05 - dy); c = np.abs(np.sin(w * 5.5)); return smax((r - prof(y, tp) + .012 - .020 * c ** .6 - .0045 * np.cos(w * 44 + 2 * np.sin(y * 20))) * .72, np.maximum(y - 1.58 - dy, .98 + dy - y), .015)
    def trunkp(t): th, r = sec(t['P']); y = t['P'][:, 1]; w = th + .9 * (y - 1.05 - dy); n = np.sin(np.floor(w * 44 / 2 / pi) * 12.99) * 43758.5; n = n - np.floor(n); return tone(value(t) + .02 + .09 * np.cos(w * 44) + .12 * (n - .5) - .16 * sst(.35, .05, np.abs(np.sin(w * 5.5))), 'straw')
    add('trunk', trunk, (-.20, .96 + dy, -.18), (.20, 1.60 + dy, .18), 1500, wT, trunkp, h=.0052)
    f, e = sheaf((0, 1.47 + dy, .01), (0, 1, .10), .24, [(0, .095), (.4, .130), (1, .215)], 20, 3, core=.38, short=.58, thick=.0090); add('ruff', f, (-.28, 1.44 + dy, -.26), (.28, 1.76 + dy, .30), 2100, Wt(Chest=1), straws(value, e, k0=-.02), h=.0056)
    # ropes that hold it: two round the chest, crossed in front
    X0 = Limb((0, 1.0 + dy, 0), (0, 1.6 + dy, 0))
    def ropes(P):
        th, r = sec(P); d = np.full(len(P), 9.)
        for s_ in (1, -1): yy = 1.345 + dy + s_ * .088 * np.sin(th); R = prof(yy, tp) + .016; y = P[:, 1] - yy; a = np.arctan2(y, r - R); d = np.minimum(d, np.hypot(r - R, y) * .9 - .0150 * (.90 + .18 * np.cos(3 * a + th * 15 * s_)))
        return np.minimum(d, ell(P, (0, 1.345 + dy, prof(A([1.345 + dy]), tp)[0] * .86 + .020), (.030, .026, .020)))
    add('ropes', ropes, (-.21, 1.22 + dy, -.19), (.21, 1.47 + dy, .20), 1050, wT, ropep, h=.0050)
    # a horseshoe nailed on for luck
    hs0 = A([.0, 1.285 + dy, .150]); hR = turnm(0, .30, .12)
    def shoe(P): q = (P - hs0) @ hR; X = q * [1, .86, 1]; a = np.arctan2(X[:, 0], X[:, 1]); d = smax(np.abs(np.hypot(X[:, 0], X[:, 1]) - .050) - .0135, np.abs(q[:, 2]) - .0075, .004); d = smax(d, .80 - np.abs(a - 0) * 1. if False else (np.abs(np.abs(a) - 0) - 2.55) * .05, .004); ho = np.min([np.hypot(X[:, 0] - .050 * np.sin(b), X[:, 1] - .050 * np.cos(b)) for b in (-2., -1.3, -.6, .6, 1.3, 2.)], 0); return smax(d, .0050 - ho, .002)
    add('shoe', shoe, hs0 - .08, hs0 + .08, 420, wT, iron(.08), h=.0034, res=1.2)
    # ------------------------------------------------------------ the woven belt, and its two ends
    def belt(P): th, r = sec(P); y = P[:, 1] - 1.055 - dy + .012 * np.cos(th); return smax((np.abs(r - .104 - .004 * np.cos(y * 90)) - .0095) * .9, np.abs(y) - .046, .006)
    def weave(u, v, k):
        "u along the belt, v across it from -1 to 1: red lozenges on white between red and green edges"
        q = np.abs((u % 1) - .5) * 2; z = np.abs(np.abs(q - .5) * 2 + np.abs(v) * 1.45 - .72); on = np.maximum(sst(.20, .12, z), sst(.20, .12, np.hypot((q - .5) * 2, v * 1.4))); c = tone(k + .10, 'white'); c = mix(c, tone(k + .02, 'red'), np.maximum(on, sst(.15, .10, np.abs(q - 1) + np.abs(v) * .5))); c = mix(c, tone(k, 'red'), sst(.68, .72, np.abs(v))); return mix(c, tone(k - .08, 'green'), sst(.80, .84, np.abs(v)) * sst(.95, .92, np.abs(v)))
    add('belt', belt, (-.15, .97 + dy, -.13), (.15, 1.14 + dy, .13), 620, Wt(Hips=.7, Spine=.3), lambda t: (lambda th, r: weave(th / (2 * pi) * 11, (t['P'][:, 1] - 1.055 - dy + .012 * np.cos(th)) / .046, value(t)))(*sec(t['P'])), h=.0046, res=1.5, stuff=dict(red='linen', green='linen'))
    sb = A([.045, 1.045 + dy, .112]); ends = [(curve([sb, sb + [.012, -.12, .035], sb + [.030, -.30, .062], sb + [.022, -.50, .070]], 12), .032), (curve([sb + [-.02, 0, 0], sb + [-.030, -.10, .030], sb + [-.046, -.24, .052], sb + [-.052, -.385, .050]], 12), .030)]
    def sashq(P): G = [(along(P, c), w) for c, w in ends]; D = np.stack([(g[1] ** 2).sum(1) for g, w in G]); i = D.argmin(0); T = np.choose(i, [g[0] for g, w in G]); O = np.where(i[:, None] == 0, G[0][0][1], G[1][0][1]); return T, O[:, 0], np.hypot(O[:, 1], O[:, 2]), i
    def sash(P):
        d = ell(P, sb + [-.01, .005, .012], (.040, .036, .022))
        for c, w in ends: T, O, D = along(P, c); x = O[:, 0]; n = np.hypot(O[:, 1], O[:, 2]); fr = np.abs(((x / w * 2.5) % 1) - .5) ; d = np.minimum(d, smax(smax((n - .0085) * .9, np.abs(x) - w * (1 + .10 * sst(.8, 1, T)), .004), (fr - .30) * w * .4 - .06 * (T < .90), .003))
        return d
    def sashp(t): T, x, n, i = sashq(t['P']); k = value(t) + .05; c = weave(T * np.where(i == 0, 7., 5.4), x / .031, k); kn = sst(.050, .042, np.linalg.norm(t['P'] - sb - [-.01, .005, .012], axis=1)); return mix(mix(c, tone(k + .05, 'red'), sst(.895, .905, T)), tone(k, 'red'), kn)
    lo, hi = around(np.concatenate([c for c, _ in ends]), .05); add('sash', sash, lo, hi, 760, Wt(Hips=lambda P: sst(.35, .0, sashq(P)[0]) + 1e-3, SashL=lambda P: sst(.0, .35, sashq(P)[0])), sashp, h=.0044, res=1.4, stuff=dict(red='linen', green='linen'))
    # ------------------------------------------------------------ a skirt of straw
    wS = Wt(Hips=lambda P: sst(1.0 + dy - .30, 1.0 + dy, P[:, 1]) + .05, SkirtF=lambda P: sst(1.0 + dy, .74 + dy, P[:, 1]) * sst(-.07, .07, P[:, 2]), SkirtB=lambda P: sst(1.0 + dy, .74 + dy, P[:, 1]) * sst(.07, -.07, P[:, 2]))
    f, e = sheaf((0, 1.035 + dy, 0), (0, -1, 0), .46, [(0, .080), (.18, .135), (.55, .190), (1, .245)], 22, 8, core=.26, short=.50, thick=.0100); add('skirt', f, (-.30, .53 + dy, -.30), (.30, 1.07 + dy, .30), 3900, wS, straws(value, e, k0=.0), h=.0060)
    # ------------------------------------------------------------ the yoke he carries for shoulders
    yk = curve([(-.50, 1.560 + dy, -.060), (-.36, 1.590 + dy, -.050), (-.20, 1.625 + dy, -.060), (-.08, 1.575 + dy, -.085), (0, 1.555 + dy, -.095), (.08, 1.575 + dy, -.085), (.20, 1.625 + dy, -.060), (.36, 1.590 + dy, -.050), (.50, 1.560 + dy, -.060)], 33)
    def yoke(P):
        T, O, D = along(P, yk); s = np.abs(T - .5) * 2; r = prof(s, [(0, .036), (.20, .046), (.45, .060), (.75, .048), (.90, .034), (1, .040)]); d = np.sqrt((O[:, 1] / 1.12) ** 2 + O[:, 0] ** 2 + (O[:, 2] * 1.05) ** 2) - r; X = P.copy(); X[:, 0] = np.abs(X[:, 0])
        d = smin(d, np.sqrt((O * O).sum(1)) - .012 - .034 * np.exp(-((s - .84) / .020) ** 2), .01); return smax(d, .010 - np.hypot(X[:, 0] - .145, X[:, 2] + .070), .004)
    def yokep(t):
        T, O, D = along(t['P'], yk); s = np.abs(T - .5) * 2; k = value(t) + .02; c = tone(k, 'oldwood'); c = mix(c, iron(.06)(t), sst(.885, .895, s)); z = np.abs((s * 26) % 1 - .5); car = sst(.20, .10, np.abs(z - .25 - .0)) * (np.abs(O[:, 1]) < .020) * (s > .30) * (s < .62) * (O[:, 2] > 0); c = mix(c, tone(k - .26, 'oldwood'), car); return c
    add('yoke', yoke, (-.58, 1.47 + dy, -.18), (.58, 1.72 + dy, .03), 1400, Wt(Chest=1), yokep, h=.0056, stuff=dict(grain=lambda P: P[:, [1, 0, 2]]))
    def bows(P):   # bent ash under each shoulder
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = tube(X, curve([(.145, 1.70 + dy, -.055), (.150, 1.58 + dy, -.010), (.165, 1.45 + dy, .060), (.235, 1.375 + dy, .070), (.315, 1.44 + dy, .030), (.345, 1.57 + dy, -.030), (.350, 1.68 + dy, -.050)], 20), [(0, .014), (1, .014)]); return np.minimum(d, np.minimum(cap(X, (.125, 1.680 + dy, -.055), (.170, 1.680 + dy, -.055), .008), cap(X, (.328, 1.655 + dy, -.050), (.374, 1.655 + dy, -.050), .008)))
    add('bows', bows, (-.40, 1.34 + dy, -.10), (.40, 1.73 + dy, .11), 900, Wt(Chest=1), wood(.04, 'wood'), h=.0054)
    # a cow bell on the yoke's end
    bl = A([.455, 1.44 + dy, -.060])
    def bell(P): q = P - bl; y = q[:, 1]; w = np.interp(y, [-.060, -.045, .045], [.052, .045, .027]); r = np.maximum(np.abs(q[:, 0]) * 1.0, np.abs(q[:, 2]) * 1.25) * .6 + .4 * np.hypot(q[:, 0], q[:, 2] * 1.25); d = smax(np.abs(r - w + .004) - .006, np.maximum(-.060 - y, y - .046), .006); d = np.minimum(d, smax(r - w, np.maximum(.034 - y, y - .050), .006)); d = np.minimum(d, ring(P, bl + [0, .066, 0], (0, 0, 1), .018, .0065)); return np.minimum(d, np.minimum(cap(P, bl, bl + [0, -.055, 0], .006), ell(P, bl + [0, -.066, 0], (.015, .015, .015))))
    add('bell', bell, bl - [.07, .09, .07], bl + [.07, .11, .07], 480, Wt(Chest=1), metal('gold', k0=-.10), h=.0042, stuff=dict(gold='rust'))
    # ------------------------------------------------------------ the wheel: eleven spokes, a piece of its rim gone
    wc = J['chest'] + A([0, .095, -.265]); WR = .435; NS = 10; gone = (.62, 1.42); gaps = [a for a in np.arange(NS) * 2 * pi / NS]
    def wq(P): q = P - wc; return np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], q[:, 1]), q[:, 2]
    def brk(a): return smax(gone[0] - a, a - gone[1], .02) * -1. - .03 * np.sin(a * 31)
    def wheel(P):
        r, a, z = wq(P); rim = smax(np.abs(r - WR) - .030, np.abs(z) - .026, .008); rim = smax(rim, .0035 - np.abs(((a / (2 * pi) * 5 + .25) % 1) - .5) * 2 * pi * r / 5, .004); tyre = smax(np.abs(r - WR - .034) - .0085, np.abs(z) - .030, .004); gp = smax(gone[0] - a, a - gone[1], .05) + .05 * np.sin(z * 90 + r * 70); d = smax(np.minimum(rim, tyre), -gp * r * .8, .006)
        hub = np.minimum(smax(r - np.interp(np.abs(z), [0, .03, .075], [.074, .068, .046]), np.abs(z) - .080, .010), smax(r - .060, np.abs(np.abs(z) - .058) - .009, .004)); hub = smax(hub, -smax(r - .022, .05 - np.abs(z), .005), .004); d = np.minimum(d, hub)
        for i, b in enumerate(gaps):
            e = A([np.sin(b), np.cos(b), 0]); L_ = WR - .01 if not gone[0] < (b if b < pi else b - 2 * pi) < gone[1] else .255; q0 = wc + e * .05; q1 = wc + e * L_; d = blend(.006, d, cap(P, q0, q1, .0195, .0150)) if L_ > .3 else blend(.006, d, smax(cap(P, q0, q1, .0195, .0165), (P - wc) @ e - L_ + .05 + .02 * np.sin(P[:, 2] * 260), .003))
        return d
    def wheelp(t): r, a, z = wq(t['P']); k = value(t) + .04; c = tone(k + .03 * np.sin(a * 60), 'oldwood'); c = mix(c, iron(.04)(t), np.maximum(sst(WR + .0245, WR + .0265, r), (r < .066) * sst(.047, .050, np.abs(z)) * sst(.070, .067, np.abs(z)))); return mix(c, tone(k + .16, 'straw'), sst(.045, .01, np.abs(smax(gone[0] - a, a - gone[1], .05))) * (r > .30) * (r < WR + .02) * .7)
    add('wheel', wheel, wc - [.50, .50, .10], wc + [.50, .50, .10], 3000, Wt(Wheel=1), wheelp, h=.0062, res=.9, stuff=dict(grain=lambda P: (lambda r, a, z: np.where((r > WR - .034)[:, None], np.stack([r, a * WR, z], 1), np.stack([((a / 2 / pi * NS + .5) % 1 - .5) * 2 * pi / NS * r + np.floor(a / 2 / pi * NS + .5) * .7, r, z], 1)))(*wq(P))))
    # rags knotted to the rim, which stream when it turns
    rags = []
    for b, L_, w_, col in ((.35, .24, .036, 'red'), (2.05, .20, .032, 'sack'), (3.35, .26, .036, 'red'), (4.75, .21, .034, 'sack')):
        e = A([np.sin(b), np.cos(b), 0]); n = A([e[1], -e[0], 0]); o = wc + e * (WR + .01); rags.append((curve([o, o + e * .05 + n * L_ * .30 + [0, 0, -.02], o + e * .035 + n * L_ * .65 + [0, 0, .015], o + e * .06 + n * L_ + [0, 0, -.025]], 10), e, w_, col))
    def ragq(P):
        out = []
        for c, e, w, col in rags: T, O, D = along(P, c); x = O @ e; out.append((T, x, np.sqrt(np.maximum((O * O).sum(1) - x * x, 0)), w))
        return out
    def ragf(P):
        d = np.full(len(P), 9.)
        for (T, x, n, w), (c, e, _, col) in zip(ragq(P), rags): W_ = w * (.45 + .75 * sst(0, .4, T)) ; fr = (T - .90 + .10 * np.abs(np.sin(x / w * 3.))) * .2; d = np.minimum(d, smax(smax((n - .0082 - .004 * np.cos(x / w * 5)) * .8, np.abs(x + .010 * np.sin(T * 9)) - W_, .004), fr, .004)); d = np.minimum(d, ring(P, c[0], np.cross(e, [0, 0, 1.]), .042, .014, 1.5))
        return d
    def ragp(t): Q = ragq(t['P']); D = np.stack([np.hypot(q[1], q[2]) + .3 * (q[0] >= 1) for q in Q]); i = D.argmin(0); k = value(t) + .04; rd = A([c[3] == 'red' for c in rags])[i]; x = np.choose(i, [q[1] / q[3] for q in Q]); c = mix(tone(k + .04, 'sack'), tone(k, 'red'), rd * 1.); return mix(c, tone(k + .10, 'white'), rd * sst(.12, .08, np.abs(np.abs(x) - .55)))
    lo, hi = around(np.concatenate([c for c, *_ in rags]), .06); add('rags', ragf, lo, hi, 950, Wt(Wheel=1), ragp, h=(.0056, .0056, .0048), res=.9, stuff=dict(red='wool', white='linen'))
    # ------------------------------------------------------------ the head: a bucket turned over, something burning in it
    BT = turnm(0, .04, .055); NB = 12
    def bq(P): q = ((P - HC) @ BT) / hk; return q, np.hypot(q[:, 0], q[:, 2]), np.arctan2(q[:, 0], q[:, 2])
    Rb = lambda y: np.interp(y, [-.175, .150], [.1420, .1060]); cut = np.random.default_rng(6).uniform(-.006, .014, NB); cut[[2, 7]] = (.034, .028)
    def eyeq(q, s):   # two slanted holes, one bigger than the other
        x, y = q[:, 0] * s - .050, q[:, 1] - .032; c, n = np.cos(.52), np.sin(.52); u, v = x * c + y * n, -x * n + y * c; w, h_ = (.0400, .0200) if s > 0 else (.0350, .0165); return smax((np.sqrt((u / w) ** 2 + (v / h_) ** 2) - 1) * .018, v - .0050, .003)
    def mouthq(q):   # a grin split through the staves, splinters for teeth
        x, y = q[:, 0], q[:, 1]; m = -.064 + .10 * x + .6 * x * x - .007 * np.sin(x * 40); op = .0270 * sst(.106, .045, np.abs(x + .006)); tz = np.abs(((x * 27 + .2) % 1) - .5) * 2; bz = np.abs(((x * 27 + .7) % 1) - .5) * 2; return np.maximum(smax(y - m - op + .0240 * tz, m - op + .0210 * bz - y, .002), np.abs(x + .006) - .106)
    def holes(q): return np.maximum(np.minimum(np.minimum(eyeq(q, 1), eyeq(q, -1)), mouthq(q)), .03 - q[:, 2])
    def bucket(P):
        q, r, a = bq(P); y = q[:, 1]; u = a / (2 * pi) * NB; i = np.floor(u).astype(int) % NB; f = np.abs(u - np.floor(u) - .5) * 2; rp = r / poly(a + pi / NB, NB, .5); d = np.abs(r - Rb(y) + .006 + .0016 * f ** 2) - .0105 + .0050 * sst(.90, 1., f); d = smax(d, np.maximum(y - .150, -.175 + cut[i] - y), .003); lid = smax(r - .100, np.abs(y - .134) - .008, .004); d = np.minimum(d, lid + .0022 * sst(.10, .04, np.abs(((q[:, 0] * 17) % 1) - .5))); return smax(d, -holes(q), .0035) * hk
    def bucketp(t):
        q, r, a = bq(t['P']); u = a / (2 * pi) * NB; i = np.floor(u).astype(int) % NB; f = np.abs(u - np.floor(u) - .5) * 2; k = value(t) + .10 + .10 * (np.sin(i * 7.3) * .5); inn = sst(-.3, -.6, np.einsum('ij,ij->i', t['N'], nrm(q * [1, 0, 1] + 1e-6) @ BT.T)) * (q[:, 1] < .12); c = tone(k, 'oldwood'); c = mix(c, tone(k - .30, 'oldwood'), .8 * sst(.90, .98, f) * (q[:, 1] < .145)); h_ = holes(q); ft = q[:, 2] > .05; c = mix(c, tone(k * .35 - .06, 'black'), .92 * sst(.020, .004, h_ + .010 * (noise(t['P'], 70) - .5)) * ft); rim = sst(.0036, .0008, h_) * ft; c = mix(c, tone(k * .3 + .16, 'ember'), rim); glow(c, .7 * rim)
        c = mix(c, tone(.55 + .2 * k, 'ember') * .8, .9 * inn); glow(c, .6 * inn)
        for bx, by, sz in ((-.034, .076, 1.25), (.003, .088, 1.5), (.040, .074, 1.2)):   # three drops of blood
            x, y = (q[:, 0] - bx) / sz, (q[:, 1] - by) / sz; w = .0094 * np.sqrt(np.clip(1 - ((y + .004) / .0100) ** 2, 0, 1)) * (y < .0) + .0094 * np.clip(1 - y / .021, 0, 1) ** 1.2 * (y >= 0); dr = sst(1.15, .85, np.abs(x) / np.maximum(w, 1e-4)) * (w > 4e-4) * (q[:, 2] > 0); run_ = sst(.0026, .0016, np.abs(x)) * (y < 0) * (y > -.030 * sz); dr = np.maximum(dr, run_ * (q[:, 2] > 0)); c = mix(c, tone(.20 + .42 * k, 'red'), dr); glow(c, .16 * dr)
        return c
    add('bucket', bucket, H(-.18, -.21, -.18), H(.18, .19, .18), 3000, Wt(Head=1), bucketp, h=.0038, res=1.9, stuff=dict(red='none', black='none'))
    def hoop(P): q, r, a = bq(P); y = q[:, 1]; d = np.full(len(P), 9.); return np.min([smax(np.abs(r - Rb(y0) - .0050) - .0055, np.abs(y - y0 - .003 * np.sin(a * 2 + y0 * 50)) - .0135, .003) for y0 in (.118, -.128)] + [ell(q, (Rb(y0) * np.sin(b), y0, Rb(y0) * np.cos(b) + .006 * np.sign(np.cos(b))), (.0085, .0085, .0095)) for y0 in (.118, -.128) for b in (.45, -.45, 1.9, -1.9)], 0) * hk
    add('hoops', hoop, H(-.17, -.17, -.17), H(.17, .15, .17), 1000, Wt(Head=1), iron(.10), h=.0040, res=1.3)
    add('ember', lambda P: blend(.03, ell(P, H(0, .020, .035), A([.080, .058, .058]) * hk), ell(P, H(0, -.060, .035), A([.085, .038, .066]) * hk)), H(-.11, -.13, -.06), H(.11, .11, .12), 260, Wt(Head=1), lambda t: (lambda q: glow(tone(.34 + .40 * (noise(t['P'], 34) - .5) * 2 + .22 * np.exp(-((q[:, 1] - .02) / .05) ** 2), 'ember'), np.ones(len(q))))((t['P'] - HC) / hk), h=.0060, res=1.1)
    f, e = sheaf(H(0, -.105, -.005), (0, -1, .10), .185, [(0, .100), (.35, .118), (1, .165)], 12, 21, core=.55, short=.55); add('beard', f, H(-.19, -.30, -.18), H(.19, -.07, .22), 1000, Wt(Head=.75, Neck=.25), straws(value, e, k0=-.02), h=.0058)
    f, e = sheaf(H(-.030, .135, .012), (-.30, 1, -.25), .170, [(0, .030), (.4, .046), (1, .105)], 8, 33, core=.45, short=.55); add('tuft', f, H(-.20, .11, -.16), H(.10, .31, .12), 700, Wt(Head=1), straws(value, e, k0=.05), h=.0050)
    bc = curve([H(*p) for p in ((.150, -.120, .0), (.158, -.190, .050), (.110, -.255, .105), (0, -.275, .125), (-.110, -.255, .105), (-.158, -.190, .050), (-.150, -.120, .0))], 22)
    add('bail', lambda P: np.minimum(tube(P, bc, [(0, .0088), (1, .0088)]), np.minimum(smax(tube(P, bc, [(0, .0200), (.5, .0235), (1, .0200)]), (np.abs(P[:, 0] - HC[0]) - .070), .005), np.minimum(ell(P, H(.147, -.122, 0), A([.014, .017, .017])), ell(P, H(-.147, -.122, 0), A([.014, .017, .017]))))), H(-.19, -.32, -.04), H(.19, -.09, .17), 620, Wt(Jaw=1), lambda t: mix(iron(.06)(t), wood(.12, 'wood')(t), sst(.071, .068, np.abs(t['P'][:, 0] - HC[0])) * (t['P'][:, 1] < H(0, -.22, 0)[1])), h=.0044)
    # a sickle left in the bucket's bottom, like a crest
    SB = curve([H(*p) for p in ((.020, .095, .050), (.028, .200, .108), (.046, .305, .098), (.066, .375, .030), (.080, .392, -.055), (.086, .372, -.105))], 24); SN = nrm(A([1., -.10, .05]))
    def sickq(P): T, O, D = along(P, SB); n = O @ SN; B_ = nrm(np.cross(D, SN)); return T, n, np.einsum('ij,ij->i', O, B_)
    def sick(P):
        T, n, b = sickq(P); w = prof(T, [(0, .013), (.2, .036), (.5, .050), (.8, .036), (1, .014)]); d = smax(np.abs(n) - .0085 * (1 - .65 * np.clip((b + w) / (2 * w), 0, 1)), np.abs(b) - w, .003); hh = blend(.006, cap(P, H(.086, .376, -.095), H(.090, .345, -.150), .015, .017), cap(P, H(.090, .345, -.150), H(.098, .285, -.240), .021, .026)); return np.minimum(d, hh)
    def sickp(t): T, n, b = sickq(t['P']); w = prof(T, [(0, .013), (.2, .036), (.5, .050), (.8, .036), (1, .014)]); ed = np.clip((b + w) / (2 * w), 0, 1); c = iron(.06)(t); c = mix(c, metal('steel', k0=.12)(t), sst(.50, .62, ed)); return mix(c, wood(.06, 'wood')(t), sst(.0, .012, (t['P'] - H(.088, .360, -.122)) @ nrm(A([.008, -.060, -.090]))))
    lo, hi = around(np.concatenate([SB, [H(.098, .285, -.240)]]), .06); add('sickle', sick, lo, hi, 760, Wt(Head=1), sickp, h=.0042, res=1.2)
    add('neck', lambda P: blend(.01, cap(P, (0, 1.50 + dy, -.01), H(0, .09, -.02), .026, .024), lash(P, Limb((0, 1.50 + dy, -.01), H(0, .0, -.02)), .30, .030, 4, .012)), around([A([0, 1.50 + dy, -.01])], .08)[0], H(.08, .12, .09), 460, Wt(Neck=.6, Head=.4), wood(.0), h=.0052, res=.7)
    # ------------------------------------------------------------ limbs: poles, lashed where they bend
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr)
        def upper(P, U=U): t, r, th = U(P); return blend(.012, smax(r - prof(t, [(-.06, .026), (.1, .029), (.5, .024), (.9, .027), (1.06, .030)]) - .0022 * np.sin(th * 2 + t * 9), np.maximum(-.08 - t, t - 1.07) * U.L, .008), ell(P, U.at(.42, .012, .018), (.018, .026, .016)))
        lo, hi = around([U.at(-.08), U.at(1.07)], .05); add('upper' + s, upper, lo, hi, 420, Wt(**{ua: 1}), wood(.06), h=.0052, stuff=grain(U))
        f, e = sheaf(U.at(-.12), A([.95 * x, -.55, .0]), .285, [(0, .050), (.25, .100), (.6, .128), (1, .150)], 19, 40 + x, core=.40, short=.52, thick=.0090); q = around([U.at(-.12), U.at(-.12) + nrm(A([.95 * x, -.55, 0])) * .285], .18); add('tuft' + s, f, q[0], q[1], 2300, Wt(**{ua: .75, 'Chest': .25}), straws(value, e, k0=-.03), h=.0056)
        add('lashE' + s, lambda P, U=U, F=F, El=El: np.minimum(np.minimum(lash(P, U, .955, .036, 4, .0125), lash(P, F, .055, .038, 4, .0125)), ell(P, El, (.045, .045, .045))), El - .11, El + .11, 760, Wt(**{ua: lambda P, F=F: sst(.06, -.06, F(P)[0]), fa: lambda P, F=F: sst(-.06, .06, F(P)[0])}), ropep, h=.0050)
        a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; K.grips[s] = (Wr + a * .088, a, g, p); R_ = np.stack([a, g, p], 1); W_ = lambda v, Wr=Wr, R_=R_: Wr + R_ @ A(v, float)
        fc = curve([F.at(-.04), F.at(.25, 0, .022), F.at(.60, 0, -.016), F.at(.95, 0, 0), W_((.10, 0, 0))], 16) if x < 0 else curve([F.at(-.04), F.at(.5, .006, .0), W_((.06, 0, 0))], 8)
        def fore(P, fc=fc, F=F, x=x, W_=W_, a=a):
            d = tube(P, fc, [(0, .030), (.15, .026), (.7, .025), (.95, .029), (1, .024)])
            if x < 0:
                for u_, o_ in ((.36, .020), (.68, -.014)): d = blend(.006, d, cap(P, F.at(u_, 0, o_), F.at(u_ + .03, -.018, o_ + .125), .0125, .0165))   # the two handles of a scythe
            return d
        lo, hi = around(np.concatenate([fc, [F.at(.38, -.018, .15), F.at(.71, -.018, .12)]]), .045); add('fore' + s, fore, lo, hi, 720, Wt(**{fa: lambda P, F=F: sst(1.08, .96, F(P)[0]) + 1e-3, 'Hand_' + s: lambda P, F=F: sst(.96, 1.08, F(P)[0])}), wood(.06), h=.0050, stuff=grain(F))
        def collar(P, F=F, Wr=Wr, R_=R_): q = (P - Wr) @ R_; r = np.hypot(q[:, 1], q[:, 2]); return np.minimum(smax(r - .0385, np.abs(q[:, 0] - .030) - .030, .006), np.min([smax(r - .0435, np.abs(q[:, 0] - b) - .0055, .003) for b in (.010, .050)], 0))
        if x < 0:   # the scythe: a long blade, hollow on its inner side, a rib along its back
            bc_ = curve([(.060, -.060, .006), (.112, .030, .002), (.165, .20, .0), (.190, .44, .0), (.165, .70, .0), (.085, .94, .0), (-.035, 1.13, .0)], 34)
            def bladeq(P, Wr=Wr, R_=R_, bc_=bc_): q = (P - Wr) @ R_; T, O, D = along(q, bc_); return q, T, O[:, 2], np.einsum('ij,ij->i', O, np.stack([D[:, 1], -D[:, 0], 0 * T], 1))   # outward from the hollow side
            BW = [(0, .022), (.07, .044), (.16, .096), (.40, .100), (.70, .078), (.90, .042), (1, .006)]
            def blade(P, bladeq=bladeq):
                q, T, n, b = bladeq(P); w = prof(T, BW); e_ = np.clip((b + w) / (w + .012), 0, 1); d = smax(np.abs(n + .010 * (1 - e_) ** 2) - (.0026 + .0075 * e_), np.maximum(-w - .0025 * np.sin(T * 95) * sst(.5, .9, T) - b, b - .010), .003); rib = np.hypot(n - .002, (b - .006)) - prof(T, [(0, .016), (.5, .0135), (.85, .009), (.97, .004), (1, .0)]); return np.minimum(d, smax(rib, np.maximum(-.001 - T, T - .985), .002))
            def bladep(t, bladeq=bladeq):
                q, T, n, b = bladeq(t['P']); w = prof(T, BW); ed = np.clip((b + w) / w, 0, 1.2); k = value(t); c = iron(.05)(t); c = mix(c, metal('steel', k0=-.02)(t), .75 * sst(.95, .70, ed)); c = mix(c, metal('steel', k0=.24)(t), sst(.36, .28, ed + .03 * np.sin(T * 120))); st = sst(.52, .66, noise(t['P'] * [1, 1, 1], 15)) * sst(.30, .55, ed) * sst(1., .85, ed); c = mix(c, tone(k + .02, 'rust'), .8 * st); rn = np.abs(((T * 9) % 1) - .5) * 2; mk = sst(.10, .05, np.abs(np.abs(rn - .5) * 2 * .5 + np.abs(ed - .62) * 2.2 - .28)) * (T > .18) * (T < .62); return mix(c, tone(.35 + .4 * k, 'ember') , .0 * mk)
            cs = A([W_(v) for v in bc_]); lo, hi = around(cs, .10); add('blade', blade, lo, hi, 1900, Wt(Hand_R=1), bladep, h=(.0055, .0055, .0055), group=1, res=1.0)
            ring_ = lambda P, collar=collar, Wr=Wr, R_=R_: np.minimum(collar(P), (lambda q: smax(rbox(q, (.070, -.030, .0), (.036, .040, .022), .008), -9 + 0 * q[:, 0], .004))((P - Wr) @ R_)); lo, hi = around([W_((.03, 0, 0)), W_((.09, -.05, 0))], .07); add('collarR', ring_, lo, hi, 420, Wt(Hand_R=1), iron(.10), h=.0044)
        else:   # the rake: a bar, its braces and nine teeth
            bar = .30; tt = np.linspace(-.27, .27, 8); tl = [.150, .160, .155, .162, .110, .158, .160, .148]
            def rake(P, Wr=Wr, R_=R_):
                q = (P - Wr) @ R_; yb = .225 - .55 * q[:, 1] ** 2; d = smax(rbox(np.stack([q[:, 0] - yb, q[:, 1], q[:, 2]], 1), (0, 0, 0), (.0235, bar, .020), .008), np.abs(q[:, 1]) - bar, .005); d = np.minimum(d, cap(q, (.0, 0, 0), (.225, 0, 0), .024, .018))
                for s_ in (1, -1): d = np.minimum(d, tube(q, curve([(.035, .012 * s_, -.004), (.090, .065 * s_, -.010), (.150, .125 * s_, -.006), (.215, .160 * s_, .0)], 9), [(0, .0125), (1, .0115)]))
                for y_, l_ in zip(tt, tl): xb = .225 - .55 * y_ ** 2; d = np.minimum(d, tube(q, curve([(xb, y_, -.030), (xb + .004, y_, .030), (xb - .006, y_ * 1.02, l_ * .65), (xb - .034, y_ * 1.03, l_)], 8), [(0, .0125), (.35, .0125), (1, .0045)]))
                return d
            def rakep(t, Wr=Wr, R_=R_): q = (t['P'] - Wr) @ R_; k = value(t) + .06; c = tone(k, 'oldwood'); teeth = sst(.024, .030, q[:, 2]); c = mix(c, tone(k + .10, 'wood'), teeth); return mix(c, metal('steel', k0=.08)(t), sst(.088, .094, q[:, 2]))
            lo, hi = around([W_(v) for v in ((0, 0, 0), (.27, bar, 0), (.27, -bar, 0), (.20, bar, .17), (.20, -bar, .17))], .035); add('rake', rake, lo, hi, 1900, Wt(Hand_L=1), rakep, h=.0054, stuff=dict(grain=lambda P, Wr=Wr, R_=R_: (lambda q: np.where((q[:, 0] > .17)[:, None], q[:, [0, 1, 2]], q[:, [1, 0, 2]]))((P - Wr) @ R_)))
            lo, hi = around([W_((.03, 0, 0))], .07); add('collarL', collar, lo, hi, 300, Wt(Hand_L=1), iron(.10), h=.0044)
            f, e = sheaf(W_((-.02, 0, 0)), -a, .15, [(0, .034), (.4, .060), (1, .085)], 8, 60, core=.3, short=.6); q = around([W_((-.02, 0, 0)), W_((-.17, 0, 0))], .10); add('cuffL', f, q[0], q[1], 420, Wt(Forearm_L=1), straws(value, e, k0=.0), h=.0054)
        # legs
        T = Limb(Th + A([-.02 * x, .06, 0]), Kn); Q_ = Limb(Kn, An); wl, ws, wf = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        lo, hi = around([T.at(-.06), T.at(1.05)], .05); add('thigh' + s, lambda P, T=T: (lambda t, r, th: smax(r - prof(t, [(-.06, .034), (.15, .036), (.6, .029), (.97, .028)]) - .0025 * np.sin(th * 2 + t * 8), np.maximum(-.08 - t, t - .99) * T.L, .01))(*T(P)), lo, hi, 420, Wt(**{wl: 1}), wood(.06), h=.0054, stuff=grain(T))
        add('lashK' + s, lambda P, T=T, Q_=Q_, Kn=Kn: np.minimum(np.minimum(lash(P, T, .950, .042, 4, .0135), lash(P, Q_, .050, .040, 4, .0135)), ell(P, Kn, (.052, .050, .052))), Kn - .12, Kn + .12, 800, Wt(**{wl: lambda P, Q_=Q_: sst(.06, -.06, Q_(P)[0]), ws: lambda P, Q_=Q_: sst(-.06, .06, Q_(P)[0])}), ropep, h=.0052)
        sc = curve([Q_.at(.02), Q_.at(.35, 0, .020), Q_.at(.75, 0, -.006), An + A([0, .0, .0])], 14); lo, hi = around(sc, .05); add('shin' + s, lambda P, sc=sc: tube(P, sc, [(0, .031), (.3, .026), (.8, .025), (1, .030)]), lo, hi, 460, Wt(**{ws: 1}), wood(.06), h=.0052, stuff=grain(Q_))
        f, e = sheaf(Q_.at(.50), -Q_.y, .17, [(0, .036), (.4, .066), (1, .088)], 9, 70 + x, core=.3, short=.55); q = around([Q_.at(.50), Q_.at(.50) - Q_.y * .17], .10); add('wrap' + s, f, q[0], q[1], 480, Wt(**{ws: 1}), straws(value, e, k0=-.03), h=.0056)
        add('lashS' + s, lambda P, Q_=Q_: lash(P, Q_, .53, .034, 3, .0125), Q_.at(.53) - .07, Q_.at(.53) + .07, 360, Wt(**{ws: 1}), ropep, h=.0050)
        fo = A([An[0], 0, An[2]]); tines = []
        for an, L_ in ((-.44, .285), (.0, .325), (.44, .285)): an = an + .06 * x; e_ = A([np.sin(an), 0, np.cos(an)]); sd = A([np.sin(an) * .7, 0, .25]); tines.append(curve([An + [0, .01, .0], An + sd * .05 + [0, -.030, .030], fo + e_ * .115 + [0, .085, 0], fo + e_ * .200 + [0, .052, 0], fo + e_ * L_ + [0, .008, 0]], 12))
        tines.append(curve([An + [0, .0, -.005], An + [0, -.040, -.050], fo + [0, .030, -.120], fo + [0, .008, -.165]], 9))
        def foot(P, tines=tines, An=An, Q_=Q_):
            d = np.minimum(smax((lambda t, r, th: smax(r - .040, np.maximum(.86 - t, t - 1.02) * Q_.L, .006))(*Q_(P)), -9 + 0 * P[:, 0], .003), ell(P, An + [0, -.012, .004], (.044, .036, .046)))
            for c in tines: d = blend(.010, d, tube(P, c, [(0, .022), (.4, .0195), (.8, .0140), (1, .0040)]))
            return smax(d, -P[:, 1] - .002, .004)
        lo, hi = around(np.concatenate(tines + [[Q_.at(.84)]]), .05); lo[1] = -.02; add('foot' + s, foot, lo, hi, 1100, Wt(**{wf: lambda P, Q_=Q_: 1. * (Q_(P)[0] > 1.02) + .02, ws: lambda P, Q_=Q_: 1. * (Q_(P)[0] <= 1.02)}), lambda t: mix(iron(.08)(t), metal('steel', k0=.10)(t), .8 * sst(.050, .015, t['P'][:, 1])), h=.0052)
    return K

if __name__ == '__main__': finish('Kratt', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
