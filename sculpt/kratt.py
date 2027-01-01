"""Kratt, a servant out of Estonian folklore: farm tools and straw bound together, woken by three drops of blood.   python kratt.py out.pkl [final]

Everything on him is something from a barn. A spade for a face, its own shaft bent back behind it, with a sickle and a hay fork tied in beside it;
an ox yoke for shoulders; poles and barrel hoops for a chest; one bundle of straw at the waist; a scythe and a hay rake for hands; a fork for one foot
and a leather shoe on the other; a broken cartwheel on his back that the wind turns. The belt is the woven red and white kind worn in Estonia.
He is all long thin lines, so that nobody takes him for Leshy, who is thick and low.
Each piece hangs from one bone and never bends, because in his storm they all come apart and fly."""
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
        c = J['chest']; b = [('Jaw', 'Head', HC + A([0, -.100, .02]) * S['head']), ('Sickle', 'Head', HC + A([.05, .05, -.07]) * S['head']), ('Fork', 'Head', HC + A([-.05, .05, -.07]) * S['head']), ('Yoke', 'Chest', c + A([0, .27, -.08])), ('Wheel', 'Chest', c + A([0, .095, -.265])), ('SashL', 'Hips', J['hips'] + A([.03, .05, .12])), ('SkirtF', 'Hips', J['hips'] + A([0, .04, .06])), ('SkirtB', 'Hips', J['hips'] + A([0, .04, -.06]))]; return b
    K = kit(S, own); J, HC, H, hk, add, Wt, value, dy, metal = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.metal
    wood = lambda k0=.03, col='oldwood': (lambda t: tone(value(t) + k0, col))
    iron = lambda k0=.0: metal('rust', k0=k0)
    ropep = lambda t: tone(value(t) + .10, 'sack')
    LJ = {}   # limbs
    grain = lambda L: dict(grain=lambda P: np.stack([(P - L.a) @ L.x, (P - L.a) @ L.y, (P - L.a) @ L.z], 1))   # wood that runs along a limb
    # ------------------------------------------------------------ the chest: three poles, and barrel hoops for ribs
    sec = lambda P: (np.arctan2(P[:, 0], P[:, 2] / .86), np.hypot(P[:, 0], P[:, 2] / .86)); py = lambda x, y, z: A([x, y + dy, z])
    for n, a, b, r0, r1 in (('trunk', (0, 1.03, -.010), (0, 1.625, -.050), .040, .034), ('strutL', (.030, 1.045, .030), (.235, 1.60, -.020), .027, .024), ('strutR', (-.034, 1.045, .026), (-.215, 1.61, -.022), .025, .027)):
        L = Limb(py(*a), py(*b)); lo, hi = around([L.a, L.b], .06); add(n, lambda P, L=L, r0=r0, r1=r1: (lambda t, r, th: smax(r - r0 - (r1 - r0) * t - .0030 * np.sin(th * 2 + t * 9) - .008 * np.exp(-((t - .55) / .04) ** 2) * (np.cos(th - 1) > 0), np.maximum(-t, t - 1) * L.L, .008))(*L(P)), lo, hi, 460, Wt(Chest=1), wood(.07), h=.0056, stuff=grain(L))
    HP = [(1.265, .128, .10), (1.365, .166, .06), (1.462, .190, .03)]
    def hoopq(P, h_): y0, R, k = h_; q = P - py(0, y0, .012); return q[:, 1] + k * q[:, 2], np.hypot(q[:, 0], q[:, 2] / .80), np.arctan2(q[:, 0], q[:, 2] / .80)
    def ribs(P):
        d = np.full(len(P), 9.)
        for i, h_ in enumerate(HP): y, r, a = hoopq(P, h_); d = np.minimum(d, smax(np.abs(r - h_[1]) * .85 - .0085, np.abs(y - .004 * np.sin(a * 3 + i)) - .0165, .004))
        st = tube(P, curve([py(0, 1.235, .102), py(.002, 1.31, .136), py(0, 1.41, .158), py(0, 1.495, .158)], 10), [(0, .018), (.5, .027), (1, .020)]); return np.minimum(d, st)
    add('ribs', ribs, (-.22, 1.21 + dy, -.18), (.22, 1.53 + dy, .21), 1700, Wt(Chest=1), lambda t: (lambda o: mix(tone(value(t) + .08, 'oldwood'), iron(.08)(t), o))(np.any([(np.abs(hoopq(t['P'], h_)[0]) < .022) & (np.abs(hoopq(t['P'], h_)[1] - h_[1]) < .016) for h_ in HP[1:2]], 0) * 1.), h=.0052, res=1.1)
    # rope, where the poles cross at the top and where they go into the straw
    TL = Limb(py(0, 1.03, -.010), py(0, 1.625, -.050))
    add('ropes', lambda P: np.minimum(lash(P, TL, .30, .078, 3, .0150), lash(P, TL, .845, .050, 4, .0140)), (-.13, 1.15 + dy, -.15), (.13, 1.61 + dy, .11), 900, Wt(Chest=1), ropep, h=.0052)
    # a horseshoe nailed on for luck
    hs0 = A([.0, 1.400 + dy, .190]); hR = turnm(0, -.10, .12)
    def shoe(P): q = (P - hs0) @ hR; X = q * [1, .86, 1]; a = np.arctan2(X[:, 0], X[:, 1]); d = smax(np.abs(np.hypot(X[:, 0], X[:, 1]) - .050) - .0135, np.abs(q[:, 2]) - .0075, .004); d = smax(d, .80 - np.abs(a - 0) * 1. if False else (np.abs(np.abs(a) - 0) - 2.55) * .05, .004); ho = np.min([np.hypot(X[:, 0] - .050 * np.sin(b), X[:, 1] - .050 * np.cos(b)) for b in (-2., -1.3, -.6, .6, 1.3, 2.)], 0); return smax(d, .0050 - ho, .002)
    add('shoe', shoe, hs0 - .08, hs0 + .08, 420, Wt(Chest=1), iron(.08), h=.0034, res=1.2)
    # ------------------------------------------------------------ the woven belt, and its two ends
    def belt(P): th, r = sec(P); y = P[:, 1] - 1.055 - dy + .012 * np.cos(th); return smax((np.abs(r - .104 - .004 * np.cos(y * 90)) - .0095) * .9, np.abs(y) - .046, .006)
    def weave(u, v, k):
        "u along the belt, v across it from -1 to 1: red lozenges on white between red and green edges"
        q = np.abs((u % 1) - .5) * 2; z = np.abs(np.abs(q - .5) * 2 + np.abs(v) * 1.45 - .72); on = np.maximum(sst(.20, .12, z), sst(.20, .12, np.hypot((q - .5) * 2, v * 1.4))); c = tone(k + .10, 'white'); c = mix(c, tone(k + .02, 'red'), np.maximum(on, sst(.15, .10, np.abs(q - 1) + np.abs(v) * .5))); c = mix(c, tone(k, 'red'), sst(.68, .72, np.abs(v))); return mix(c, tone(k - .08, 'green'), sst(.80, .84, np.abs(v)) * sst(.95, .92, np.abs(v)))
    add('belt', belt, (-.15, .97 + dy, -.13), (.15, 1.14 + dy, .13), 620, Wt(Hips=1), lambda t: (lambda th, r: weave(th / (2 * pi) * 11, (t['P'][:, 1] - 1.055 - dy + .012 * np.cos(th)) / .046, value(t)))(*sec(t['P'])), h=.0046, res=1.5, stuff=dict(red='linen', green='linen'))
    sb = A([.045, 1.045 + dy, .112]); ends = [(curve([sb, sb + [.012, -.12, .035], sb + [.030, -.30, .062], sb + [.022, -.50, .070]], 12), .032), (curve([sb + [-.02, 0, 0], sb + [-.030, -.10, .030], sb + [-.046, -.24, .052], sb + [-.052, -.385, .050]], 12), .030)]
    def sashq(P): G = [(along(P, c), w) for c, w in ends]; D = np.stack([(g[1] ** 2).sum(1) for g, w in G]); i = D.argmin(0); T = np.choose(i, [g[0] for g, w in G]); O = np.where(i[:, None] == 0, G[0][0][1], G[1][0][1]); return T, O[:, 0], np.hypot(O[:, 1], O[:, 2]), i
    def sash(P):
        d = ell(P, sb + [-.01, .005, .012], (.040, .036, .022))
        for c, w in ends: T, O, D = along(P, c); x = O[:, 0]; n = np.hypot(O[:, 1], O[:, 2]); fr = np.abs(((x / w * 2.5) % 1) - .5) ; d = np.minimum(d, smax(smax((n - .0085) * .9, np.abs(x) - w * (1 + .10 * sst(.8, 1, T)), .004), (fr - .30) * w * .4 - .06 * (T < .90), .003))
        return d
    def sashp(t): T, x, n, i = sashq(t['P']); k = value(t) + .05; c = weave(T * np.where(i == 0, 7., 5.4), x / .031, k); kn = sst(.050, .042, np.linalg.norm(t['P'] - sb - [-.01, .005, .012], axis=1)); return mix(mix(c, tone(k + .05, 'red'), sst(.895, .905, T)), tone(k, 'red'), kn)
    lo, hi = around(np.concatenate([c for c, _ in ends]), .05); add('sash', sash, lo, hi, 760, Wt(Hips=lambda P: sst(.35, .0, sashq(P)[0]) + 1e-3, SashL=lambda P: sst(.0, .35, sashq(P)[0])), sashp, h=.0044, res=1.4, stuff=dict(red='linen', green='linen'))
    # ------------------------------------------------------------ the one bundle of straw: it stands up above the belt and hangs below it
    f, e = sheaf((0, 1.050 + dy, 0), (0, 1, 0), .205, [(0, .086), (.35, .104), (1, .178)], 16, 3, core=.42, short=.55, thick=.0100); add('sheaf', f, (-.23, 1.0 + dy, -.23), (.23, 1.28 + dy, .23), 1700, Wt(Hips=1), straws(value, e, k0=.0), h=.0058)
    wS = Wt(Hips=lambda P: sst(1.0 + dy - .30, 1.0 + dy, P[:, 1]) + .05, SkirtF=lambda P: sst(1.0 + dy, .74 + dy, P[:, 1]) * sst(-.07, .07, P[:, 2]), SkirtB=lambda P: sst(1.0 + dy, .74 + dy, P[:, 1]) * sst(.07, -.07, P[:, 2]))
    f, e = sheaf((0, 1.035 + dy, 0), (0, -1, 0), .46, [(0, .080), (.18, .135), (.55, .190), (1, .245)], 22, 8, core=.26, short=.50, thick=.0100); add('skirt', f, (-.30, .53 + dy, -.30), (.30, 1.07 + dy, .30), 3900, wS, straws(value, e, k0=.0), h=.0060)
    # ------------------------------------------------------------ the yoke he carries for shoulders
    yk = curve([(-.50, 1.560 + dy, -.060), (-.36, 1.590 + dy, -.050), (-.20, 1.625 + dy, -.060), (-.08, 1.575 + dy, -.085), (0, 1.555 + dy, -.095), (.08, 1.575 + dy, -.085), (.20, 1.625 + dy, -.060), (.36, 1.590 + dy, -.050), (.50, 1.560 + dy, -.060)], 33)
    def yoke(P):
        T, O, D = along(P, yk); s = np.abs(T - .5) * 2; r = prof(s, [(0, .036), (.20, .046), (.45, .060), (.75, .048), (.90, .034), (1, .040)]); d = np.sqrt((O[:, 1] / 1.12) ** 2 + O[:, 0] ** 2 + (O[:, 2] * 1.05) ** 2) - r; X = P.copy(); X[:, 0] = np.abs(X[:, 0])
        d = smin(d, np.sqrt((O * O).sum(1)) - .012 - .034 * np.exp(-((s - .84) / .020) ** 2), .01); return smax(d, .010 - np.hypot(X[:, 0] - .145, X[:, 2] + .070), .004)
    def yokep(t):
        T, O, D = along(t['P'], yk); s = np.abs(T - .5) * 2; k = value(t) + .02; c = tone(k, 'oldwood'); c = mix(c, iron(.06)(t), sst(.885, .895, s)); z = np.abs((s * 26) % 1 - .5); car = sst(.20, .10, np.abs(z - .25 - .0)) * (np.abs(O[:, 1]) < .020) * (s > .30) * (s < .62) * (O[:, 2] > 0); c = mix(c, tone(k - .26, 'oldwood'), car); return c
    add('yoke', yoke, (-.58, 1.47 + dy, -.18), (.58, 1.72 + dy, .03), 1400, Wt(Yoke=1), yokep, h=.0056, stuff=dict(grain=lambda P: P[:, [1, 0, 2]]))
    def bows(P):   # bent ash under each shoulder
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = tube(X, curve([(.145, 1.70 + dy, -.055), (.150, 1.58 + dy, -.010), (.165, 1.45 + dy, .060), (.235, 1.375 + dy, .070), (.315, 1.44 + dy, .030), (.345, 1.57 + dy, -.030), (.350, 1.68 + dy, -.050)], 20), [(0, .014), (1, .014)]); return np.minimum(d, np.minimum(cap(X, (.125, 1.680 + dy, -.055), (.170, 1.680 + dy, -.055), .008), cap(X, (.328, 1.655 + dy, -.050), (.374, 1.655 + dy, -.050), .008)))
    add('bows', bows, (-.40, 1.34 + dy, -.10), (.40, 1.73 + dy, .11), 900, Wt(Yoke=1), wood(.04, 'wood'), h=.0054)
    # a cow bell on the yoke's end
    bl = A([.455, 1.44 + dy, -.060])
    def bell(P): q = P - bl; y = q[:, 1]; w = np.interp(y, [-.060, -.045, .045], [.052, .045, .027]); r = np.maximum(np.abs(q[:, 0]) * 1.0, np.abs(q[:, 2]) * 1.25) * .6 + .4 * np.hypot(q[:, 0], q[:, 2] * 1.25); d = smax(np.abs(r - w + .004) - .006, np.maximum(-.060 - y, y - .046), .006); d = np.minimum(d, smax(r - w, np.maximum(.034 - y, y - .050), .006)); d = np.minimum(d, ring(P, bl + [0, .066, 0], (0, 0, 1), .018, .0065)); return np.minimum(d, np.minimum(cap(P, bl, bl + [0, -.055, 0], .006), ell(P, bl + [0, -.066, 0], (.015, .015, .015))))
    add('bell', bell, bl - [.07, .09, .07], bl + [.07, .11, .07], 480, Wt(Yoke=1), metal('gold', k0=-.10), h=.0042, stuff=dict(gold='rust'))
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
    # ------------------------------------------------------------ the head: a spade bent over a knot of rope, something burning behind it
    HL = lambda P: (P - HC) / hk; SC = curve([(0, .172, -.020), (0, .130, .062), (0, .066, .132), (0, -.014, .194), (0, -.100, .250), (0, -.150, .292)], 26); SL = np.linalg.norm(np.diff(SC, axis=0), axis=1).sum()
    WB = [(0, .046), (.12, .054), (.165, .100), (.205, .142), (.30, .153), (.60, .157), (1, .158)]
    def faceq(P):
        "on the spade: across it, down it as a share of its length, and off its face"
        q = HL(P); T, O, D = along(q, SC); return q, q[:, 0], T + np.einsum('ij,ij->i', O, D) / SL, O[:, 1] * D[:, 2] - O[:, 2] * D[:, 1]
    def eyeq(x, s, k):   # two slanted holes, one bigger than the other
        X, Y = x * k - .063, (.445 - s) * SL; c, n = np.cos(.50), np.sin(.50); u, v = X * c + Y * n, -X * n + Y * c; w, h_ = (.0460, .0235) if k > 0 else (.0405, .0195); return smax((np.sqrt((u / w) ** 2 + (v / h_) ** 2) - 1) * .020, v - .0062, .003)
    def form(x, s): return -1.75 * x * x + .0150 * np.exp(-(x / .019) ** 2) * sst(.66, .30, s) - .010 * np.exp(-((np.abs(x) - .064) / .040) ** 2 - ((s - .47) / .15) ** 2) + .006 * np.sin(x * 23 + s * 9) * sst(.5, 1., s)
    def spade(P):
        q, x, s, o = faceq(P); w = prof(s, WB); ax = np.abs(x); end = 1.02 - .36 * (ax / .158) ** 1.55 - .010 * np.sin(x * 95) * (np.abs(x - .05) < .05) - .035 * np.exp(-((x + .085) / .010) ** 2)   # a pointed end, with a nick out of it
        d = smax((np.abs(o - form(x, s)) - .0072 - .0022 * sst(.95, .5, s)) * .80, np.maximum(ax - w, np.maximum((s - end) * SL * .85, -s * SL)), .004)
        d = np.minimum(d, smax(np.hypot(ax - prof(s, WB) * .97, o - form(x, s)) - .0125, np.maximum(.205 - s, s - .40) * SL, .004))   # the rolled edge for the boot to push on
        d = smax(d, -np.minimum(eyeq(x, s, 1), eyeq(x, s, -1)), .003); return d * hk
    def spadep(t):
        q, x, s, o = faceq(t['P']); ax = np.abs(x); k = value(t); ft = sst(-.3, .2, t['N'] @ nrm(A([0, .6, .8]))); end = 1.02 - .36 * (ax / .158) ** 1.55; ed = (end - s) * SL
        hm = noise(t['P'] * [1, 1, 1], 30) - .5; c = metal('steel', k0=-.34)(t); c = mix(c, tone(k - .16 + .30 * hm, 'steel'), .55); ru = sst(.40, .60, noise(t['P'], 12) + .34 * (noise(t['P'], 44) - .5) + .30 * sst(.42, .05, s) - .30 * sst(.10, .02, ed) + .22 * sst(.09, .155, ax) + .16 * (1 - ft)); c = mix(c, mix(iron(-.02)(t), tone(k - .02 + .25 * hm, 'rust'), .5), .95 * ru)
        sc = sst(.10, .03, np.abs(((x * 3.1 + s * 2.3 + .05 * np.sin(s * 30)) * 4 % 1) - .5)) * sst(.50, .62, noise(t['P'] + 2, 16)) * sst(.55, .75, s); c = mix(c, tone(k + .10, 'steel'), .6 * sc * ft); c = mix(c, mix(metal('steel', k0=.02)(t), tone(k + .12, 'steel'), .5), sst(.030, .019, ed + .012 * (noise(t['P'], 60) - .5)) * ft)
        h_ = np.minimum(eyeq(x, s, 1), eyeq(x, s, -1)); c = mix(c, tone(k * .32 - .05, 'black'), .94 * sst(.026, .006, h_ + .012 * (noise(t['P'], 70) - .5)) * ft); rim = sst(.0042, .0008, h_); c = mix(c, tone(k * .3 + .22, 'ember'), rim); glow(c, .8 * rim)
        for bx, by, sz in ((-.040, .262, 1.55), (.0, .215, 1.95), (.040, .262, 1.45)):   # three drops of blood, which woke him
            X, y = (x - bx) / sz, (by - s) * SL / sz; w = .0094 * np.sqrt(np.clip(1 - ((y + .004) / .0100) ** 2, 0, 1)) * (y < .0) + .0094 * np.clip(1 - y / .021, 0, 1) ** 1.2 * (y >= 0); dr = sst(1.15, .85, np.abs(X) / np.maximum(w, 1e-4)) * (w > 4e-4) * ft; dr = np.maximum(dr, sst(.0026, .0016, np.abs(X)) * (y < 0) * (y > -.030) * ft); c = mix(c, tone(.22 + .42 * k, 'red'), dr); glow(c, .18 * dr)
        return c
    lo, hi = H(-.20, -.20, -.07), H(.20, .22, .36); add('spade', spade, lo, hi, 3400, Wt(Head=1), spadep, h=.0044, res=2.1, stuff=dict(red='none', black='none', steel='rust'))
    ey = [(lambda i: H(k * .066, SC[i][1] - .016, SC[i][2] - .030))(int(.445 * 25)) for k in (1, -1)]; eR = turnm(0, -.75, 0)
    add('ember', lambda P: blend(.03, ell(P, H(0, .030, .060), A([.085, .056, .050]) * hk), ell(P, ey[0], A([.064, .040, .020]) * hk, eR), ell(P, ey[1], A([.060, .037, .020]) * hk, eR)), H(-.16, -.12, -.01), H(.16, .12, .22), 380, Wt(Head=1), lambda t: (lambda q, cr: glow(mix(tone(value(t) * .55, 'black'), tone(.30 + .50 * cr, 'ember'), cr), cr))(HL(t['P']), np.maximum(sst(.085, .02, np.abs(noise(t['P'], 22) - .5)), sst(.45, .60, t['N'] @ nrm(A([0, .68, .73]))))), h=.0060, res=1.3)
    # the spade's shaft, which runs back from its socket to a grip, and the rope that holds everything to it
    ST = curve([H(*p) for p in ((0, .150, .035), (0, .172, -.030), (.004, .205, -.110), (.006, .262, -.205), (.004, .318, -.285))], 18); GX = nrm(A([1., .10, .0])); ge = ST[-1]
    def shaft(P): d = tube(P, ST, [(0, .030), (.25, .034), (.32, .026), (1, .0235)]); return blend(.008, d, cap(P, ge - GX * .092, ge + GX * .092, .0225, .0225), smax(tube(P, ST, [(0, .038), (1, .038)]), np.abs((P - ST[6]) @ nrm(ST[7] - ST[5])) - .008, .003))
    lo, hi = around(np.concatenate([ST, [ge - GX * .10, ge + GX * .10]]), .05); add('shaft', shaft, lo, hi, 900, Wt(Head=1), lambda t: mix(wood(.08, 'wood')(t), iron(.08)(t), sst(.36, .34, along(t['P'], ST)[0])), h=.0050, res=1.1, stuff=dict(grain=lambda P: np.stack([P[:, 0], (P - HC) @ nrm(A([0, .5, -.85])), (P - HC) @ nrm(A([0, .85, .5]))], 1)))
    NK = Limb((0, 1.49 + dy, -.045), H(0, .165, -.045)); kt = lambda y: (H(0, y, 0)[1] - NK.a[1]) / (NK.b[1] - NK.a[1])
    add('neck', lambda P: np.minimum((lambda t, r, th: smax(r - .032 - .0025 * np.sin(th * 2 + t * 7), np.maximum(-t, t - 1) * NK.L, .006))(*NK(P)), lash(P, NK, .30, .034, 4, .0125)), around([NK.a], .06)[0], H(.08, .20, .06), 560, Wt(Neck=1), lambda t: (lambda q: mix(wood(.05)(t), ropep(t), sst(.0335, .0355, q[1]) * (np.abs(q[0] - .30) < .12)))(NK(t['P'])), h=.0052, res=.8, stuff=grain(NK))
    def knot(P):
        d = np.minimum(lash(P, NK, kt(.075), .062, 6, .0185), smax(NK(P)[1] - .066, np.abs(NK(P)[0] - kt(.075)) * NK.L - .088, .01))
        for a, b in ((H(-.072, .140, .010), H(.075, -.010, .020)), (H(.072, .140, .010), H(-.075, -.010, .020)), (H(.060, .145, -.115), H(-.060, .0, -.110)), (H(-.060, .145, -.115), H(.060, .0, -.110))): L = Limb(a, b); t, r, th = L(P); d = np.minimum(d, smax(np.hypot(r, 0) - .0165 * (.92 + .14 * np.cos(3 * th + t * 30)), np.maximum(-t, t - 1) * L.L, .006))   # two turns crosswise over the rest
        return d
    add('knot', knot, H(-.115, -.040, -.155), H(.115, .185, .070), 1700, Wt(Head=1), ropep, h=.0052, res=1.1)
    # his jaw: the head of an iron claw, teeth upward
    JB = curve([H(*p) for p in ((-.150, -.095, .105), (-.105, -.158, .165), (0, -.182, .190), (.105, -.158, .165), (.150, -.095, .105))], 20)
    def jaw(P):
        d = tube(P, JB, [(0, .012), (.5, .0165), (1, .012)]); d = blend(.008, d, tube(P, curve([H(0, -.182, .188), H(0, -.180, .090), H(0, -.120, .0), H(0, -.060, -.045)], 10), [(0, .0165), (1, .0150)]))
        for i, u in enumerate((.02, .17, .33, .50, .67, .83, .98)): c = JB[int(round(u * 19))]; d = blend(.005, d, tube(P, curve([c, c + A([0, .032, .018]) * hk, c + A([0, (.072, .092, .084, .064, .088, .094, .066)[i], .010]) * hk], 8), [(0, .0140), (.4, .0120), (1, .0030)]))
        return d
    lo, hi = around(np.concatenate([JB, [H(0, -.20, -.06), H(0, .0, .22)]]), .04); add('jaw', jaw, lo, hi, 1150, Wt(Jaw=1), lambda t: mix(iron(.10)(t), metal('steel', k0=.16)(t), sst(-.120, -.080, HL(t['P'])[:, 1]) * (HL(t['P'])[:, 2] > .09)), h=.0044, res=1.2)
    # a sickle, tied in by its handle, hooks forward over one side
    SB = curve([H(*p) for p in ((.092, .190, -.135), (.128, .275, -.190), (.158, .375, -.185), (.166, .448, -.105), (.158, .462, -.010), (.142, .425, .070), (.130, .378, .105))], 28); SN = nrm(A([1., -.22, .05])); SH = (H(.040, .030, -.070), H(.093, .192, -.136))
    def sickq(P): T, O, D = along(P, SB); n = O @ SN; B_ = nrm(np.cross(D, SN)); return T, n, np.einsum('ij,ij->i', O, B_)
    SW = [(0, .017), (.12, .024), (.40, .046), (.70, .042), (.90, .022), (1, .003)]
    def sick(P):
        T, n, b = sickq(P); w = prof(T, SW); b = b * SK; e = np.clip((b + w) / (2 * w), 0, 1); d = smax(np.abs(n) - .0105 * (1 - .62 * e), np.abs(b) - w, .003); return np.minimum(d, blend(.006, cap(P, *SH, .024, .019), smax(cap(P, *SH, .0265, .0265), np.abs((P - SH[1]) @ nrm(SH[1] - SH[0]) + .008) - .012, .003)))
    SK = -1. if (nrm(np.cross(SB[15] - SB[13], SN)) @ (H(.15, .33, -.04) - SB[14])) < 0 else 1.   # the edge is on the hollow side
    def sickp(t): T, n, b = sickq(t['P']); w = prof(T, SW); ed = np.clip((b * SK + w) / (2 * w), 0, 1); c = mix(iron(.06)(t), metal('steel', k0=.14)(t), sst(.42, .56, ed + .06 * (noise(t['P'], 40) - .5))); u = (t['P'] - SH[1]) @ nrm(SH[1] - SH[0]); return mix(c, mix(wood(.08, 'wood')(t), iron(.10)(t), sst(-.022, -.020, u)), sst(.008, .004, u))
    lo, hi = around(np.concatenate([SB, SH]), .06); add('sickle', sick, lo, hi, 1300, Wt(Sickle=1), sickp, h=.0044, res=1.2)
    # a hay fork on the other side, tines up
    FH = (H(-.036, .020, -.070), H(-.120, .215, -.170)); fd = nrm(FH[1] - FH[0]); fs_ = nrm(np.cross(fd, A([.25, .15, 1.]))); fb = nrm(np.cross(fs_, fd)); FT = [curve([FH[1], FH[1] + fs_ * u * .35 + fd * .020, FH[1] + fs_ * u * .95 + fd * .072 - fb * .010, FH[1] + fs_ * u + fd * .19 - fb * .004, FH[1] + fs_ * u * 1.06 + fd * l + fb * .030], 14) for u, l in ((-.082, .315), (0., .345), (.082, .300))]
    def fork(P):
        d = blend(.006, cap(P, *FH, .0240, .0215), smax(cap(P, FH[1] - fd * .07, FH[1] + fd * .012, .0285, .0240), -9 + 0 * P[:, 0], .002))
        for c in FT: d = blend(.007, d, tube(P, c, [(0, .0165), (.5, .0135), (.85, .0105), (1, .0030)]))
        return d
    lo, hi = around(np.concatenate([*FT, FH]), .045); add('fork', fork, lo, hi, 950, Wt(Fork=1), lambda t: (lambda u: mix(wood(.08)(t), mix(iron(.09)(t), metal('steel', k0=.10)(t), sst(.10, .24, u)), sst(-.072, -.068, u)))((t['P'] - FH[1]) @ fd), h=.0046, res=1.1, stuff=dict(grain=lambda P: np.stack([(P - HC) @ fs_, (P - HC) @ fd, (P - HC) @ fb], 1)))
    # one sprig of rowan pushed into the rope: it keeps harm away
    TW = curve([H(*p) for p in ((-.062, .085, -.020), (-.120, .135, -.010), (-.168, .215, -.020), (-.190, .300, -.050))], 12); LV = []
    for i, (u, sd) in enumerate(((.42, 1), (.52, -1), (.68, 1), (.80, -1), (1., 0))): c = TW[int(u * 11)]; v = nrm(A([-.55 - .2 * sd, .55 - .62 * sd, .45])); LV.append((c, c + v * (.096 - .012 * (i % 2)), nrm(A([.15, .45, 1.]) - v * (v @ A([.15, .45, 1.])))))
    def sprig(P):
        d = tube(P, TW, [(0, .0095), (1, .0055)])
        for a, b, n in LV: L = b - a; l = np.linalg.norm(L); y = nrm(L); x = np.cross(y, n); q = P - a; t = np.clip(q @ y / l, 0, 1); w = .0300 * np.sin(pi * np.clip(t, .02, 1) ** .75) + .002; d = np.minimum(d, smax(smax(np.abs(q @ n + 9. * (q @ x) ** 2 * -1) * .8 - .0046, np.abs(q @ x) - w, .004), np.abs(q @ y - l / 2) - l / 2, .004))
        for o in ((-.006, -.012, .020), (.014, -.022, .012), (.004, -.030, .026)): d = np.minimum(d, ell(P, TW[3] + A(o), (.0155, .0155, .0155)))
        return d
    lo, hi = around(np.concatenate([TW, [b for _, b, _ in LV]]), .035); add('sprig', sprig, lo, hi, 620, Wt(Head=1), lambda t: (lambda k, D, B_: mix(mix(tone(k + .05, 'wood'), tone(k + .10 + .10 * sst(.0035, .001, np.min([np.abs((t['P'] - a) @ np.cross(nrm(b - a), n)) for a, b, n in LV], 0)), 'green'), sst(.0095, .0125, D)), tone(k + .06, 'red'), B_))(value(t), np.sqrt((along(t['P'], TW)[1] ** 2).sum(1)), sst(.0185, .0165, np.min([np.linalg.norm(t['P'] - TW[3] - A(o), axis=1) for o in ((-.006, -.012, .020), (.014, -.022, .012), (.004, -.030, .026))], 0))), h=.0040, res=1.1, stuff=dict(red='none', green='leaf'))
    # ------------------------------------------------------------ limbs: poles, lashed where they bend
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; ua, fa = 'UpperArm_' + s, 'Forearm_' + s; U, F = Limb(Sh, El), Limb(El, Wr)
        def upper(P, U=U): t, r, th = U(P); return blend(.012, smax(r - prof(t, [(-.06, .034), (.1, .035), (.5, .029), (.9, .032), (1.06, .034)]) - .0022 * np.sin(th * 2 + t * 9), np.maximum(-.08 - t, t - 1.07) * U.L, .008), ell(P, U.at(.42, .012, .018), (.018, .026, .016)))
        lo, hi = around([U.at(-.08), U.at(1.07)], .05); add('upper' + s, upper, lo, hi, 420, Wt(**{ua: 1}), wood(.06), h=.0052, stuff=grain(U))
        pg = Limb(A([.315 * x, 1.60 + dy, -.050]), Sh + A([0, -.01, 0])); lo, hi = around([pg.at(-.1), pg.at(1)], .07)   # a peg down from the yoke, and the rope the arm swings in
        add('peg' + s, lambda P, pg=pg: np.minimum((lambda t, r, th: smax(r - .030, np.maximum(-.25 - t, t - 1) * pg.L, .006))(*pg(P)), lash(P, pg, .22, .034, 3, .0125)), lo, hi, 520, Wt(Yoke=1), lambda t, pg=pg: mix(wood(.05)(t), ropep(t), sst(.0315, .0335, pg(t['P'])[1])), h=.0052)
        add('lashA' + s, lambda P, U=U, Sh=Sh: np.minimum(lash(P, U, .085, .040, 4, .0140), ell(P, Sh, (.056, .054, .056)) - .004 * np.sin((P[:, 1] + P[:, 2] * .5) * 260)), Sh - .11, Sh + .11, 760, Wt(**{ua: 1}), ropep, h=.0052)
        add('lashU' + s, lambda P, U=U: lash(P, U, .925, .037, 4, .0130), U.at(.925) - .08, U.at(.925) + .08, 430, Wt(**{ua: 1}), ropep, h=.0050)
        add('lashF' + s, lambda P, F=F, El=El: np.minimum(lash(P, F, .075, .037, 4, .0130), ell(P, El, (.046, .046, .046))), El - .11, El + .11, 520, Wt(**{fa: 1}), ropep, h=.0050)
        a = F.y; g = nrm(A([0, .15, 1.]) - a * (a @ A([0, .15, 1.]))); p = np.cross(a, g) * x; K.grips[s] = (Wr + a * .088, a, g, p); R_ = np.stack([a, g, p], 1); W_ = lambda v, Wr=Wr, R_=R_: Wr + R_ @ A(v, float)
        fc = curve([F.at(-.04), F.at(.25, 0, .022), F.at(.60, 0, -.016), F.at(.90, 0, 0), F.at(1.0)], 16) if x < 0 else curve([F.at(-.04), F.at(.5, .006, .0), F.at(1.0)], 8)
        def fore(P, fc=fc, F=F, x=x, W_=W_, a=a):
            d = tube(P, fc, [(0, .034), (.15, .031), (.7, .030), (.95, .033), (1, .030)])
            if x < 0:
                for u_, o_ in ((.36, .020), (.68, -.014)): d = blend(.006, d, cap(P, F.at(u_, 0, o_), F.at(u_ + .03, -.018, o_ + .125), .0125, .0165))   # the two handles of a scythe
            return d
        lo, hi = around(np.concatenate([fc, [F.at(.38, -.018, .15), F.at(.71, -.018, .12)]]), .045); add('fore' + s, fore, lo, hi, 720, Wt(**{fa: 1}), wood(.06), h=.0050, stuff=grain(F))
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
        # legs
        T = Limb(Th + A([-.02 * x, .06, 0]), Kn); Q_ = Limb(Kn, An); wl, ws, wf = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        lo, hi = around([T.at(-.06), T.at(1.05)], .05); add('thigh' + s, lambda P, T=T: (lambda t, r, th: smax(r - prof(t, [(-.06, .039), (.15, .041), (.6, .034), (.97, .034)]) - .0025 * np.sin(th * 2 + t * 8), np.maximum(-.08 - t, t - .99) * T.L, .01))(*T(P)), lo, hi, 420, Wt(**{wl: 1}), wood(.06), h=.0054, stuff=grain(T))
        add('lashT' + s, lambda P, T=T: lash(P, T, .925, .041, 4, .0135), T.at(.925) - .08, T.at(.925) + .08, 460, Wt(**{wl: 1}), ropep, h=.0052)
        add('lashK' + s, lambda P, Q_=Q_, Kn=Kn: np.minimum(lash(P, Q_, .070, .041, 4, .0135), ell(P, Kn, (.052, .050, .052))), Kn - .12, Kn + .12, 560, Wt(**{ws: 1}), ropep, h=.0052)
        sc = curve([Q_.at(.02), Q_.at(.35, 0, .020), Q_.at(.75, 0, -.006), An + A([0, .0, .0])], 14); lo, hi = around(sc, .05); add('shin' + s, lambda P, sc=sc: tube(P, sc, [(0, .036), (.3, .032), (.8, .030), (1, .034)]), lo, hi, 460, Wt(**{ws: 1}), wood(.06), h=.0052, stuff=grain(Q_))
        if x > 0:   # a leather shoe, with a white footcloth and red cords: what people here wore
            CL = Limb(Q_.at(.50), Q_.at(1.03)); CR = [(0, .050), (.15, .0475), (.5, .050), (.85, .046), (1, .046)]
            def clothf(P): t, r, th = CL(P); return smax((r - prof(t, CR) - .0035 * np.sin(th + t * 24) - .004 * np.exp(-((((t * 4.5 + th / (2 * pi)) % 1) - .5) / .10) ** 2)) * .8, np.maximum(-t - .02 * np.sin(th * 3), t - 1) * CL.L, .008)
            def clothp(t): T_, r, th = CL(t['P']); k = value(t) + .06; z = [np.abs(((T_ * 2.6 + sg * th / (2 * pi) + .25) % 1) - .5) * CL.L / 2.6 for sg in (1, -1)]; w = np.minimum(*z); return mix(tone(k - .12 * sst(.020, .008, w), 'white'), tone(k + .04, 'red'), sst(.0100, .0075, w))
            lo, hi = around([CL.a, CL.b], .07); add('cloth' + s, clothf, lo, hi, 620, Wt(**{ws: 1}), clothp, h=.0052, res=1.3, stuff=dict(red='wool'))
            ya = .16; fw, sd_ = A([np.sin(ya), 0, np.cos(ya)]), A([np.cos(ya), 0, -np.sin(ya)]); F0_ = A([An[0], 0, An[2]])
            def shq(P): q = P - F0_; return np.stack([q @ sd_, q[:, 1], q @ fw], 1)
            def shoef(P):
                q = shq(P); z = q[:, 2]; w = prof(z, [(-.100, .030), (-.070, .056), (.02, .060), (.110, .072), (.180, .060), (.235, .030), (.262, .010)]); hh = prof(z, [(-.100, .060), (-.060, .098), (.01, .104), (.085, .082), (.170, .060), (.230, .048), (.262, .046)]); y0 = .004 + .055 * sst(.170, .262, z)
                d = (np.sqrt((q[:, 0] / w) ** 2 + (np.maximum(q[:, 1] - y0, 0) / hh) ** 2) - 1) * np.minimum(w, hh) * .8; d = smax(d, np.maximum(y0 - q[:, 1], np.maximum(-.104 - z, z - .262)), .010); d = d - .0035 * np.sin(np.arctan2(q[:, 0], z - .085) * 15) * sst(.10, .15, z) * sst(.030, .055, q[:, 1]); cu = np.hypot(np.hypot(q[:, 0], z + .006) - .050, (q[:, 1] - .108) * .8) - .0135; return blend(.008, d, cu, ell(P, An + [0, -.02, .0], (.045, .05, .045)))
            def shoep(t): q = shq(t['P']); k = value(t) + .06; c = tone(k, 'leather'); c = mix(c, tone(k - .22, 'leather'), sst(.016, .010, q[:, 1]) * (q[:, 2] < .17)); hol = np.abs(((np.arctan2(q[:, 0], q[:, 2] + .006) / (2 * pi) * 11) % 1) - .5); return mix(c, tone(k + .04, 'red'), np.maximum(sst(.10, .085, np.abs(q[:, 1] - .108) / .2) * sst(.30, .22, hol) * sst(.10, .085, np.hypot(q[:, 0], q[:, 2])), 0) * sst(.012, .009, np.abs(q[:, 1] - .110)))
            lo, hi = around([F0_ + fw * .25, F0_ - fw * .09], .085); lo[1] = -.01; hi[1] = .17; add('foot' + s, shoef, lo, hi, 1100, Wt(**{wf: 1}), shoep, h=.0050, res=1.2, stuff=dict(red='wool')); continue
        add('lashS' + s, lambda P, Q_=Q_: lash(P, Q_, .80, .034, 5, .0125), Q_.at(.80) - .08, Q_.at(.80) + .08, 420, Wt(**{ws: 1}), ropep, h=.0050)
        fo = A([An[0], 0, An[2]]); tines = []
        for an, L_ in ((-.44, .285), (.0, .325), (.44, .285)): an = an + .06 * x; e_ = A([np.sin(an), 0, np.cos(an)]); sd = A([np.sin(an) * .7, 0, .25]); tines.append(curve([An + [0, .01, .0], An + sd * .05 + [0, -.030, .030], fo + e_ * .115 + [0, .085, 0], fo + e_ * .200 + [0, .052, 0], fo + e_ * L_ + [0, .008, 0]], 12))
        tines.append(curve([An + [0, .0, -.005], An + [0, -.040, -.050], fo + [0, .030, -.120], fo + [0, .008, -.165]], 9))
        def foot(P, tines=tines, An=An, Q_=Q_):
            d = np.minimum(smax((lambda t, r, th: smax(r - .040, np.maximum(.86 - t, t - 1.02) * Q_.L, .006))(*Q_(P)), -9 + 0 * P[:, 0], .003), ell(P, An + [0, -.012, .004], (.044, .036, .046)))
            for c in tines: d = blend(.010, d, tube(P, c, [(0, .022), (.4, .0195), (.8, .0140), (1, .0040)]))
            return smax(d, -P[:, 1] - .002, .004)
        lo, hi = around(np.concatenate(tines + [[Q_.at(.84)]]), .05); lo[1] = -.02; add('foot' + s, foot, lo, hi, 1100, Wt(**{wf: 1}), lambda t: mix(iron(.08)(t), metal('steel', k0=.10)(t), .8 * sst(.050, .015, t['P'][:, 1])), h=.0052)
    return K

if __name__ == '__main__': finish('Kratt', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
