"""The base guardians: a brazen bull for the Pantheon and a giant scarab for the Balance.
python guardians.py bull|scarab out.pkl

The bull is the hollow bronze one that Perillos is said to have cast for Phalaris: a door in its flank, a fire beneath it, and smoke and a
bellow from its nose and mouth. It stands on a furnace instead of a pyre, with the gilded horns, the headband and the red cloth over its back
that a bull wore to a sacrifice. The scarab is Khepri, who rolls the sun up into the morning: Scarabaeus sacer with the six teeth on its
brow and the four on each foreleg, which the Egyptians read as rays, inlaid like a pharaoh's pectoral, with feathered wings under its wing cases.
Legs are listed in K.grips['legs'] as (upper, lower, foot, which way the knee points), so that the moves can keep the feet where they stand."""
from towers import *
from towers import turn3
from surface import cells

def mir(P): return np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)
def side(names, f):
    "the same weight for the left and the right one of a pair"
    return {n + s: (lambda P, x=x: f(P) * (P[:, 0] * x > 0)) for s, x in (('L', 1), ('R', -1)) for n in names}

# ---------------------------------------------------------------- stone
def laurel(u, v, n):
    "a garland along u, which runs 0 to 1: leaves in pairs along a stem"
    q = (u * n) % 1; return np.maximum(near(v, .05, .04), sst(1.1, .9, np.hypot((q - .5 - .35 * (np.abs(v) - .5)) / .30, (np.abs(v) - .48) / .40)))
def faint(c, k, m): return c * (1 - k * m)[:, None]
def inlay(t, c, k, m, col, edge=.30): return dark(mix(c, tone(k, col), m), m, edge)
def leafy(t, k, c, y, col='lichen', h=.30, a=.8):
    "moss creeping up from the ground, thickest in the shade and on ledges"
    m = sst(.50, .66, noise(t['P'], 13) + .25 * (1 - t['ao']) + .16 * t['N'][:, 1] - .9 * np.maximum(y, 0) / h * .4) * sst(h, h * .3, y); return mix(c, tone(k + .02, col), a * m)
def sandy(t, k, c, y, h=.24): m = sst(.42, .60, noise(t['P'], 9) * .7 + .42 * np.clip(t['N'][:, 1], 0, 1) + .22 * (1 - t['ao']) - .7 * np.maximum(y, 0) / h * .5) * sst(h, h * .2, y); return mix(c, tone(np.clip(k * .8 + .22, 0, .86), 'sand'), .85 * m)
def pylon(K, w0, w1, y0, y1, flare, look, tris=900):
    "a battered sandstone block with rolled corners, a flaring cornice and painted walls"
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold'); Wd = lambda y: w0 + (w1 - w0) * np.clip((y - y0) / (y1 - y0), 0, 1); yc = y1 + .17
    def steps(P): return np.minimum(slab(P, w0 + .12, 0, .10, .016), slab(P, w0 + .055, .09, y0 + .01, .014))
    def stepp(t): P = t['P']; y = P[:, 1]; u, w, f = face(P); k = value(t); c = tone(k, 'sand'); j = np.maximum(near(((u / .155 + .5 * (y > .095)) % 1) - .5, .012, .02), near(y - .096, .003)); c = faint(c, .40, j * (t['N'][:, 1] < .6)); g = band(y, y0 - .040, y0 - .012) * (w > w0 + .04) * (w < w0 + .07); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.)); return sandy(t, k, c, y)
    add('steps', steps, (-w0 - .14, -.01, -w0 - .14), (w0 + .14, y0 + .03, w0 + .14), 620, Wt(Root=1), stepp, h=.010, flat=True)
    def wall(P):
        u, w, f = face(P); y = P[:, 1]; W_ = Wd(y); d = smax(w - W_, np.maximum(y0 - y, y - y1 - .02), .012); X = np.abs(P); d = np.minimum(d, np.maximum(np.hypot(X[:, 0] - W_, X[:, 2] - W_) - .032, np.maximum(y0 - y, y - y1))); q = (y - y1) / .17; fl = smax((w - w1 - .010 - flare * np.clip(q, 0, 1) ** 2.2) * .8, np.maximum(y1 - y, y - yc), .008); d = np.minimum(d, fl); d = np.minimum(d, slab(P, w1 + flare + .020, yc - .01, yc + .05, .012))
        pn = np.maximum(np.abs(u) - W_ + .060, np.maximum(y0 + .05 - y, y - y1 + .05)); d = np.where(pn < 0, d + .010 * sst(0, -.012, pn), d); return np.minimum(d, np.maximum(np.hypot(w - w1 - .006, y - y1) - .026, 0 * y - 1))
    def wallp(t):
        P = t['P']; u, w, f = face(P); y = P[:, 1]; W_ = Wd(y); k = value(t); c = tone(k, 'sand'); pn = (np.abs(u) < W_ - .066) * (y > y0 + .055) * (y < y1 - .055); c = look(t, c, k, u / np.maximum(W_ - .066, .01), (y - y0 - .055) / (y1 - y0 - .11), u, y, f, pn * 1.)
        q = (y - y1) / .17; lv = (q > .17) * (q < .93) * (w > w1) * (y < yc - .012); s = np.floor((u / (w1 + flare * np.clip(q, 0, 1) ** 2.2)) * 5.5 + 50) % 3; stripe = np.where((s == 0)[:, None], tone(k, 'blue'), np.where((s == 1)[:, None], tone(k + .02, 'teal'), tone(k, 'red'))); c = mix(c, stripe, lv * .92); e = near(((u / (w1 + flare * np.clip(q, 0, 1) ** 2.2)) * 5.5) % 1 - .5, .5, .0) * 0 + (np.abs(((u / (w1 + flare * np.clip(q, 0, 1) ** 2.2)) * 5.5) % 1 - .5) > .43)
        g = np.maximum(lv * e, np.maximum(near(y - y1, .028) * (w > w1 - .01), (y > yc - .012) * (w > w1 + flare))); c = np.where((g > .5)[:, None], gold(t), dark(c, g * 1.)); return sandy(t, k, c, y - y0 + .10)
    R_ = w1 + flare + .05; R_ = max(R_, w0 + .05); add('wall', wall, (-R_, y0 - .02, -R_), (R_, yc + .07, R_), tris, Wt(Root=1), wallp, h=.0095, res=1.15, stuff=dict(blue='marble', teal='marble', red='marble')); return yc + .05

# ---------------------------------------------------------------- the Pantheon's brazen bull
BY = 1.02                                         # the top of the furnace, where it stands
HB = A([0, BY + 1.00, .74]); HR = turn3(0, .62, 0)   # its head, looking down its nose
def bull():
    j = lambda x, y, z: (x, BY + y, z); bones = [('Turret', 'Root', (0, BY, 0)), ('Body', 'Turret', j(0, .84, -.36)), ('Chest', 'Body', j(0, .84, .10)), ('Neck', 'Chest', j(0, .98, .40)), ('Head', 'Neck', HB + HR @ A([0, .0, -.06])), ('Jaw', 'Head', HB + HR @ A([0, -.065, .06])), ('Muzzle', 'Head', HB + HR @ A([0, -.06, .44]))]
    for s, x in (('L', 1), ('R', -1)):
        bones += [('Ear' + s, 'Head', HB + HR @ A([.135 * x, .025, -.03])), ('Fore1' + s, 'Chest', j(.185 * x, .62, .36)), ('Fore2' + s, 'Fore1' + s, j(.200 * x, .355, .385)), ('Fore3' + s, 'Fore2' + s, j(.200 * x, .115, .365)), ('Hind1' + s, 'Body', j(.170 * x, .62, -.34)), ('Hind2' + s, 'Hind1' + s, j(.195 * x, .365, -.545)), ('Hind3' + s, 'Hind2' + s, j(.195 * x, .115, -.470))]
    bones += [('Tail1', 'Body', j(0, 1.03, -.69)), ('Tail2', 'Tail1', j(0, .80, -.83)), ('Tail3', 'Tail2', j(0, .52, -.83))]
    K = tower(bones); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal('gold'), metal('bronze', k0=-.11)
    K.grips['legs'] = [l for s in 'LR' for l in (('Fore1' + s, 'Fore2' + s, 'Fore3' + s, (0, 0, 1.)), ('Hind1' + s, 'Hind2' + s, 'Hind3' + s, (0, 0, -1.)))]
    # ---- the furnace: a marble drum with a fire behind four arches, and a bronze grate on top that turns with the bull
    AY, AW = .44, .125
    def arch(P): a, b, _ = wedge(P, 8); return np.minimum(box2(a, P[:, 1] - .34, AW, .12), np.hypot(a, P[:, 1] - .46) - AW), a, b
    def base(P):
        d = np.min([drum(P, .70, 0, .09, .018), drum(P, .645, .08, .175, .016), drum(P, .555, .16, .80, .012), drum(P, .585, .655, .69, .01), drum(P, .625, .80, .865, .014), drum(P, .600, .76, .81, .01)], 0); o, a, b = arch(P); d = smax(d, -np.maximum(o, .40 - b), .010)
        d = np.minimum(d, smax(np.abs(o - .018) - .016, np.abs(b - .548) - .030, .008)); a, b, _ = wedge(P, 8, .5); q = np.hypot(a, b - .545) - .048 + .007 * np.abs(np.sin(np.arctan2(a, b - .545) * 4)); return np.minimum(d, np.maximum(q, np.maximum(.17 - P[:, 1], P[:, 1] - .67)))
    def basep(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .08; c = tone(k, 'marble'); u = angle(P) / (2 * pi); fz = band(y, .695, .755) * (r > .54) * (r < .57); c = inlay(t, c, k, fz, 'red'); o, a, b = arch(P); inn = (o < .004) * (b < .535) * (r < .552); w = np.clip(1.15 - (y - .22) / .40, 0, 1)
        m = meander(u * 30, (y - .698) / .054) < .13; g = np.maximum(m * fz, np.maximum(band(y, .812, .852) * (r > .615), band(y, .660, .686) * (r > .575))); g = np.maximum(g, band(o, .006, .032) * (b > .55) * (b < .59)); a8, b8, _ = wedge(P, 8, .5); ca = (np.hypot(a8, b8 - .545) < .056) * (band(y, .595, .655) + band(y, .175, .215)); g = np.maximum(g, ca)
        c = np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1))); m2 = (meander(u * 22, (y - .097) / .060) < .12) * band(y, .095, .160) * (r > .63); c = inlay(t, c, k, m2 * 1., 'red'); c = leafy(t, k, c, y, h=.4); return glow(mix(c, tone(.10 + .50 * w + .35 * (noise(P * [1, .6, 1], 24) - .5), 'ember'), inn * 1.), inn * (.22 + .36 * w))
    add('furnace', base, (-.72, -.01, -.72), (.72, .88, .72), 2700, Wt(Root=1), basep, h=.0095, flat=True)
    def grate(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = drum(P, .575, .860, BY - .02, .012); d = np.minimum(d, np.hypot(r - .560, (y - BY + .045) * .8) - .040); a, b, _ = wedge(P, 20); slot = np.maximum(np.abs(a) - .020 - .035 * (b - .15) * (b < .46), np.maximum(.15 - b, b - .44)); d = smax(d, -np.maximum(slot, BY - .055 - y), .006); return d
    def gratep(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; a, b, _ = wedge(P, 20); c = bronze(t); rim = (r > .515) * 1.; c = np.where((rim > .5)[:, None], gold(t) * .92, c * .80); c = mix(c, tone(value(t) + .03, 'red'), near(y - BY + .045, .020) * (r > .58)); hot = (np.abs(a) < .034) * (r > .14) * (r < .46) * (y < BY - .028); c = mix(c, tone(.18 + .42 * noise(P, 18), 'ember'), hot * 1.); near_ = sst(.50, .15, r) * (y > BY - .03) * .16; return glow(mix(c, tone(.5 + 0 * r, 'ember'), near_ * (1 - hot)), np.clip(hot * 1. + near_ * .5, 0, 1))
    add('grate', grate, (-.62, .85, -.62), (.62, BY + .02, .62), 900, Wt(Turret=1), gratep, h=.0085, flat=True)
    # ---- the body: cast in plates, hollow, all its weight over the forelegs
    L = lambda P: mir(P) - A([0, BY, 0])
    dz, dy_ = -.10, .74   # the middle of the door
    def door(X): return box2(X[:, 1] - dy_, X[:, 2] - dz, .135, .145) - .030
    def curls(P, s=.094): e, c, d = cells(P * [1, .9, 1.25], s); return e, c, d
    def mane(X): return sst(.16, .30, X[:, 2] - .55 * np.maximum(.98 - X[:, 1], 0)) * sst(.60, .78, X[:, 1]) * sst(.86, .74, X[:, 2] - .35 * (X[:, 1] - 1.0))   # where its coat is thick
    def trunk(X):
        d = blend(.10, ell(X, (0, .79, -.14), (.285, .300, .56)), ell(X, (.045, .85, -.45), (.205, .255, .245))); d = blend(.07, d, ell(X, (.155, .84, .25), (.205, .355, .255))); d = blend(.09, d, ell(X, (0, 1.135, .235), (.185, .215, .335))); d = blend(.07, d, ell(X, (0, .625, .40), (.175, .225, .215)))
        d = blend(.08, d, cap(X, (0, 1.05, .36), (0, 1.01, .70), .262, .195)); dw = smax(ell(X, (0, .76, .60), (.060, .27, .215)), .46 - X[:, 1], .02) + .008 * np.sin((X[:, 2] * .8 - X[:, 1]) * 46); d = blend(.05, d, dw)
        d = blend(.06, d, ell(X, (.150, .73, -.38), (.125, .255, .190))); d = blend(.05, d, cap(X, (.175, .70, .345), (.195, .47, .380), .118, .085)); d = blend(.05, d, cap(X, (.165, .62, -.36), (.190, .44, -.48), .105, .074)); d = blend(.03, d, ell(X, (.100, 1.055, -.50), (.045, .035, .070))); return d
    def body(P):
        X = L(P); d = trunk(X); th = np.arctan2(X[:, 0], X[:, 1] - .80); dr = door(X); on = (X[:, 0] > .12)
        d = d - .016 * sst(.004, -.008, dr) * on + .012 * np.exp(-(dr / .006) ** 2) * on; sl = np.maximum(box2(X[:, 1] - dy_ - .035, X[:, 2] - dz, .055, .095), .012 - np.abs(((X[:, 2] - dz + .2) % .052) - .026)); d = smax(d, -np.maximum(sl, .20 - X[:, 0]), .005)
        for hy in (-.085, .085): d = blend(.006, d, np.maximum(rbox(np.stack([X[:, 0] * 0, X[:, 1], X[:, 2]], 1), (0, dy_ + hy, dz + .175), (.1, .020, .058), .010), d - .024))   # hinges
        for z0, a0 in ((.055, .03), (-.335, -.05)):   # where the plates meet, with rivets along both sides
            s = X[:, 2] - z0 - a0 * np.sin(th * 2); d = d + .010 * np.exp(-(s / .006) ** 2) * (X[:, 1] > .46); q = np.hypot((th * 7 / pi * 2 % 1 - .5) * .30 * pi / 14, np.abs(s) - .030); d = d - .010 * sst(.016, .008, q) * (X[:, 1] > .48)
        e, c, dd = curls(P); m = mane(X); d = d - m * (.030 * (.55 - dd) + .007 * np.sin(dd * 21))
        d = d + .012 * np.exp(-((np.hypot(X[:, 2] - .22, (X[:, 1] - .80) * .8) - .215) / .020) ** 2) * (X[:, 2] < .20) * (X[:, 0] > .1); return d + .010 * np.exp(-((np.hypot(X[:, 2] + .42, (X[:, 1] - .76) * .85) - .200) / .020) ** 2) * (X[:, 2] > -.42) * (X[:, 0] > .1)
    def bodyp(t):
        P = t['P']; X = L(P); k = value(t); c = bronze(t); y = X[:, 1]; th = np.arctan2(X[:, 0], X[:, 1] - .80); dr = door(X); on = (X[:, 0] > .15); e, cc, dd = curls(P); m = mane(X)
        pat = sst(.52, .25, t['ao']) * .55 + .45 * sst(.55, .70, noise(P, 11)) * sst(.75, .45, t['ao']); c = mix(c, tone(k + .02, 'teal') * [.80, .92, .88], np.clip(pat, 0, .7) * (1 - m)); c = mix(c, tone(k - .10, 'bronze'), m * .6); c = mix(c, tone(k + .10, 'bronze'), m * sst(.42, .15, dd) * .7)   # green where the rain sits, curls rubbed bright
        g = np.zeros(len(y))
        for z0, a0 in ((.055, .03), (-.335, -.05)): s = X[:, 2] - z0 - a0 * np.sin(th * 2); q = np.hypot((th * 7 / pi * 2 % 1 - .5) * .30 * pi / 14, np.abs(s) - .030); g = np.maximum(g, sst(.017, .013, q) * (y > .48)); c = faint(c, .55, near(s, .005, .005) * (y > .46))
        fr = band(dr, -.032, .002) * on; hg = np.max([np.maximum(np.abs(y - dy_ - h) < .021, 0) * (np.abs(X[:, 2] - dz - .175) < .060) for h in (-.085, .085)], 0) * on; g = np.maximum(g, np.maximum(fr, hg)); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); bars = (np.abs(y - dy_ - .035) < .058) * (np.abs(X[:, 2] - dz) < .098) * on; sl = bars * (np.abs(((X[:, 2] - dz + .2) % .052) - .026) > .012); c = mix(c, tone(k - .12, 'bronze'), bars * 1.); c = mix(c, tone(.30 + .30 * noise(P, 30), 'ember'), sl * 1.)
        und = sst(-.35, -.85, t['N'][:, 1]) * sst(.72, .48, y) * sst(.62, .30, np.abs(X[:, 2] + .02)); c = mix(c, tone(.30 + .35 * k, 'ember'), und * .75); return glow(c, np.clip(sl + .30 * und, 0, 1))
    zs = lambda P: P[:, 2]; gl = lambda P: sst(.34, .62, P[:, 2] + .25 * (P[:, 1] - BY - .95))
    add('body', body, (-.40, BY + .36, -.76), (.40, BY + 1.40, .95), 3000, Wt(Body=lambda P: sst(.14, -.16, zs(P)), Chest=lambda P: sst(-.16, .14, zs(P)) * (1 - gl(P)) + 1e-3, Neck=lambda P: gl(P)), bodyp, h=(.0085, .0085, .0095), res=1.15)
    # ---- legs: short, thick, with cloven hooves of gold
    fl = curve([j(.180, .66, .350), j(.195, .48, .382), j(.200, .355, .392), j(.200, .22, .368), j(.200, .115, .362), j(.200, .07, .385)], 24); hl = curve([j(.165, .66, -.350), j(.186, .50, -.455), j(.195, .375, -.540), j(.195, .24, -.502), j(.195, .115, -.468), j(.195, .07, -.445)], 24)
    def hoof(X, z): q = X - A([.200, 0, z]); r = np.hypot(q[:, 0], q[:, 2] * .86); d = smax(r - prof(q[:, 1], [(0, .092), (.05, .084), (.105, .062)]), np.maximum(-q[:, 1], q[:, 1] - .105), .012); return smax(d, -np.maximum(np.abs(q[:, 0]) - .007, .020 - q[:, 2]), .008)
    def leg(C, R_, zh, bump):
        def f(P):
            X = mir(P); T, O, D = along(X, C); r = np.linalg.norm(O, axis=1); d = r - prof(T, R_); d = blend(.02, d, ell(X, bump[0], bump[1])); Q = X - A([0, BY, 0]); d = d + .007 * np.exp(-((np.abs(O[:, 0]) - .030) / .010) ** 2) * sst(.5, .62, T) * sst(.95, .8, T); d = np.minimum(d, np.maximum(np.abs(np.linalg.norm(O, axis=1) - prof(T, R_)) - .012, np.abs(T - .80) - .030)); dc = [cap(X, A([.200 + s * .028, BY + .115, zh - .055]), A([.200 + s * .032, BY + .095, zh - .075]), .018, .010) for s in (1, -1)]; return np.minimum(blend(.012, d, *dc), hoof(Q, zh))
        return f
    def legp(C):
        def p(t):
            P = t['P']; X = mir(P); T, O, D = along(X, C); y = P[:, 1] - BY; c = bronze(t); k = value(t); pat = sst(.50, .25, t['ao']) * .6; c = mix(c, tone(k + .02, 'teal') * [.80, .92, .88], pat); h = y < .098; g = np.maximum(h * 1., near(T - .80, .036, .006) * (y > .10)); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); c = mix(c, tone(k - .05, 'red'), near(T - .80, .014, .004) * (y > .10)); inn = sst(.25, -.6, t['N'][:, 0] * np.sign(P[:, 0])) * sst(.5, .2, y) * .5; return glow(mix(c, tone(.35 + .3 * k, 'ember'), inn * .6), inn * .5)
        return p
    def legw(C, n, up):
        a = lambda P: along(mir(P), C)[0]; kn = .46
        return {**{up: lambda P: sst(.16, .0, a(P)) + 1e-4}, **side([n + '1'], lambda P: sst(.0, .16, a(P)) * sst(kn + .07, kn - .07, a(P))), **side([n + '2'], lambda P: sst(kn - .07, kn + .07, a(P)) * sst(.93, .84, a(P))), **side([n + '3'], lambda P: sst(.84, .93, a(P)))}
    add('forelegs', leg(fl, [(0, .105), (.25, .092), (.44, .070), (.52, .070), (.66, .048), (.80, .050), (.88, .062), (1, .058)], .400, (j(.198, .360, .412), (.052, .062, .050))), (-.32, BY - .005, .22), (.32, BY + .72, .52), 1000, Wt(**legw(fl, 'Fore', 'Chest')), legp(fl), h=.0075)
    add('hindlegs', leg(hl, [(0, .100), (.22, .088), (.42, .062), (.52, .060), (.66, .046), (.80, .050), (.88, .062), (1, .058)], -.430, (j(.195, .395, -.565), (.036, .060, .036))), (-.32, BY - .005, -.66), (.32, BY + .72, -.24), 1000, Wt(**legw(hl, 'Hind', 'Body')), legp(hl), h=.0075)
    def off(X):   # how far outside the trunk, true even where its parts run into each other
        d = trunk(X); m = np.abs(d) < .09; G = np.ones(len(d)); q = X[m]; G[m] = np.linalg.norm(np.stack([trunk(q + v * .004) - trunk(q - v * .004) for v in np.eye(3)], 1) / .008, axis=1); return d / np.maximum(G, .35)
    # ---- the red cloth over its back, fringed with gold, and a collar of gold laurel
    def cl(P): X = L(P); return X, off(X), X[:, 2] + .165, np.arctan2(X[:, 0], X[:, 1] - .80)
    def cloth(P): X, d, z, th = cl(P); lo = .955 + .010 * np.sin(z * 90); f = .010 * np.sin(z * 44 + 1.5) * sst(.3, 1.1, th); return smax(np.abs(d - .017 - f * .7) - .012, np.maximum(np.abs(z) - .150, lo - X[:, 1]) * .9, .010)
    def clothp(t):
        X, d, z, th = cl(t['P']); k = value(t) - .07; c = tone(k, 'red'); v = X[:, 1] - .955; fr = sst(.040, .034, v); g = np.maximum(band(np.abs(z), .108, .132), band(v, .040, .060)); u = np.hypot(z, (th * .30)) ; sunr = np.maximum(near(u - .052, .008), (u < .026) * 1.); g = np.maximum(g, sunr * (th < .6)); w = np.hypot(z, v - .125); g = np.maximum(g, np.maximum(near(w - .040, .007), (w < .016) * 1.) * (th > .6)); c = dark(mix(c, tone(k + .06, 'gold'), g), g); return mix(c, tone(k - .03 + .16 * np.sin(z * 260), 'gold'), fr)
    add('cloth', cloth, (-.37, BY + .90, -.34), (.37, BY + 1.33, .02), 620, Wt(Body=lambda P: sst(.14, -.16, zs(P)), Chest=lambda P: sst(-.16, .14, zs(P)) + 1e-3), clothp, h=.0085)
    nC, nD = A([0, .96, .525]), nrm(A([0, .36, .92]))
    def wreath(P): X = L(P); q = X - nC; s = q @ nD; d = off(X); th = np.arctan2(q[:, 0], q @ np.cross(nD, A([1., 0, 0])) * -1); u = np.abs(th) * 6.5; i = np.floor(u); f = u - i; lf = np.hypot((f - .45) / .66, (np.abs(s) - .030 - .022 * f) / .032); return smax(np.abs(d - .016) - .012 - .018 * np.clip(1 - lf, 0, 1), np.minimum(lf - 1, (np.abs(s) - .016) / .03) * .024, .006)
    add('wreath', wreath, (-.36, BY + .40, .30), (.36, BY + 1.40, .86), 900, Wt(Chest=lambda P: 1 - gl(P) + 1e-3, Neck=lambda P: gl(P)), lambda t: gold(t), h=.0075)
    # ---- the head
    hx = lambda P: mir((P - HB) @ HR); W = lambda x, y, z: HB + HR @ A([x, y, z])
    hcurve = curve([(.090, .085, -.030), (.220, .100, -.050), (.355, .105, .010), (.450, .175, .120), (.470, .305, .195), (.425, .430, .205)], 30)
    def nos(X): return ell(X, (.060, -.010, .385), (.030, .023, .036))
    def headf(P):
        X = hx(P); d = blend(.05, rbox(X, (0, .020, .010), (.136, .104, .135), .075), cap(X, (0, .020, .10), (0, -.008, .285), .118, .092)); d = blend(.04, d, ell(X, (0, -.010, .325), (.118, .078, .080))); d = blend(.035, d, ell(X, (.085, -.050, .055), (.060, .088, .115))); d = blend(.025, d, cap(X, (.050, .098, .080), (.142, .082, .080), .040, .034)); d = blend(.02, d, cap(X, (.010, .070, .14), (.006, .040, .30), .030, .024))
        d = smax(d, -ell(X, (.134, .036, .140), (.032, .030, .040)), .012); d = np.minimum(d, ell(X, (.112, .037, .138), (.028, .025, .032))); d = blend(.012, d, cap(X, (.088, .070, .165), (.142, .056, .108), .016, .021)); rim = ell(X, (.064, -.008, .372), (.048, .038, .044)); d = blend(.018, d, rim); d = smax(d, -nos(X), .006); d = smax(d, -(X[:, 1] + .052 - .03 * np.clip(X[:, 2] - .30, 0, 1)), .010); d = d + .007 * np.exp(-((X[:, 1] - .005 + .30 * (X[:, 2] - .30)) / .008) ** 2) * sst(.18, .23, X[:, 2]) * sst(.33, .29, X[:, 2]) * (X[:, 0] > .06)
        return blend(.03, d, cap(X, (0, .020, -.06), (0, .000, -.20), .125, .130))
    def headp(t):
        X = hx(t['P']); k = value(t) + .03; c = bronze(t); pat = sst(.50, .22, t['ao']) * .6; c = mix(c, tone(k, 'teal') * [.80, .92, .88], pat); e = np.hypot((X[:, 1] - .036) / .021, (X[:, 2] - .138) / .028); eye = (e < 1.05) * (X[:, 0] > .080); c = mix(c, tone(.10 + 0 * k, 'bronze'), sst(1.8, 1.4, e) * (X[:, 0] > .085)); c = mix(c, tone(.72 - .50 * e, 'ember'), eye * 1.); n = sst(.006, -.004, nos(X)); c = mix(c, tone(.55 + 0 * k, 'ember'), n); m = (t['N'] @ HR[:, 1] < -.55) * (X[:, 1] < -.030) * (X[:, 0] < .075) * (X[:, 2] > .05); c = mix(c, tone(.60 + .2 * noise(t['P'], 24), 'ember'), m * 1.)
        bd = band(X[:, 1] - .6 * (X[:, 2] - .10), .018, .066) * (X[:, 2] > .03) * (X[:, 0] < .13) * (X[:, 1] > .05); c = dark(mix(c, tone(k - .12, 'red'), bd), bd); c = mix(c, tone(k, 'gold'), near(np.abs(X[:, 1] - .6 * (X[:, 2] - .10) - .042) - .019, .004, .002) * bd); mz = sst(.315, .345, X[:, 2]) * (1 - n); c = mix(c, tone(k - .14, 'bronze'), .5 * mz); return glow(c, np.clip(eye + n + m, 0, 1))
    def box_(pts, r): q = A([W(x * s, y, z) for x, y, z in pts for s in (1, -1)]); return q.min(0) - r, q.max(0) + r
    lo, hi = box_([(.19, .15, -.20), (.15, -.14, .42), (.15, .14, .42), (.17, -.16, -.20)], .03)
    add('head', headf, lo, hi, 1500, Wt(Head=lambda P: sst(-.20, -.08, hx(P)[:, 2]) + 1e-3, Neck=lambda P: sst(-.08, -.20, hx(P)[:, 2])), headp, h=.0060, res=1.7)
    def jaw(P): X = hx(P); d = blend(.03, cap(X, (.055, -.096, .05), (.030, -.090, .30), .040, .038), ell(X, (0, -.090, .312), (.080, .036, .055))); d = smax(d, X[:, 1] + .058, .008); return np.minimum(d, smax(ell(X, (0, -.056, .312), (.062, .016, .032)), -(X[:, 1] + .066), .004))
    lo, hi = box_([(.12, -.05, .0), (.12, -.15, .0), (.12, -.15, .38), (.12, -.04, .38)], .02); add('jaw', jaw, lo, hi, 460, Wt(Jaw=1), lambda t: (lambda X, k, n: glow(mix(mix(bronze(t), tone(k - .14, 'bronze'), .5 * sst(.27, .30, X[:, 2])), tone(.45 + 0 * k, 'ember'), n), n))(hx(t['P']), value(t), sst(.4, .7, t['N'] @ HR[:, 1]) * (hx(t['P'])[:, 0] < .055) * (hx(t['P'])[:, 2] < .28)), h=.0058, res=1.3)
    def horns(P): X = hx(P); T, O, D = along(X, hcurve); r = np.linalg.norm(O, axis=1); return (r - prof(T, [(0, .082), (.18, .076), (.50, .058), (.80, .032), (1, .005)]) + .0035 * np.sin(T * 130) * sst(.55, .2, T)) * .95
    lo, hi = box_([(.08, .0, -.14), (.52, .0, -.14), (.52, .46, .27), (.08, .46, .27)], .03)
    add('horns', horns, lo, hi, 1000, Wt(Head=1), lambda t: (lambda T, k: np.where((band(T, .20, .29) > .5)[:, None], tone(k, 'red'), gold(t)))(along(hx(t['P']), hcurve)[0], value(t)), h=.0070)
    rg = np.random.default_rng(5); cu = []
    for i in range(34): a, r = i * 2.4, .105 * np.sqrt((i + .5) / 34); cu.append((A([abs(r * np.cos(a)) * 1.2, .100 + .035 * (1 - (r / .11) ** 2) + rg.uniform(-.004, .006), .010 + r * np.sin(a) * 1.0]), rg.uniform(.022, .030)))
    add('poll', lambda P: (lambda X: np.min([np.linalg.norm(X - p, axis=1) - r for p, r in cu], 0) + .0035 * np.sin(np.min([np.linalg.norm(X - p, axis=1) for p, r in cu], 0).clip(0, .05) * 260))(hx(P)), *box_([(.16, .06, -.12), (.16, .18, .14)], .03), 620, Wt(Head=1), lambda t: mix(tone(value(t) - .14, 'bronze'), gold(t), sst(.15, .6, t['cv']) * .8), h=.0066)
    def ears(P): X = hx(P) - A([.140, .020, -.040]); q = X @ turn3(0, 0, -.28).T; u = q[:, 0] / .190; w = .052 * np.sin(np.clip(u, 0, 1) ** .8 * pi * .93 + .12); d = smax(np.hypot(q[:, 1] / 1., q[:, 2] / .62) * .8 - w * .8, np.maximum(-q[:, 0], q[:, 0] - .185), .008); return smax(d, -(np.hypot(q[:, 1] * 1., (q[:, 2] - .036) / .8) - w * .72 - (1 - sst(.1, .25, u)) * -.03), .006)
    add('ears', ears, *box_([(.12, -.11, -.12), (.36, .08, .04)], .03), 360, Wt(**side(['Ear'], lambda P: 0 * P[:, 0] + 1.)), lambda t: bronze(t), h=.0065)
    # ---- the tail, ending in a tuft
    tc = curve([j(0, 1.02, -.66), j(0, 1.01, -.755), j(0, .88, -.825), j(0, .70, -.840), j(0, .50, -.825), j(0, .30, -.835)], 28)
    def tail(P): T, O, D = along(P, tc); a = np.arctan2(O[:, 0], O[:, 2]); return np.linalg.norm(O, axis=1) - prof(T, [(0, .046), (.15, .034), (.6, .022), (.70, .026), (.82, .060), (.92, .050), (1, .006)]) + .008 * np.sin(a * 5 + T * 40) * sst(.68, .78, T)
    add('tail', tail, (-.08, BY + .26, -.92), (.08, BY + 1.09, -.60), 460, Wt(Body=lambda P: sst(.10, .0, along(P, tc)[0]) + 1e-4, Tail1=lambda P: sst(.0, .10, along(P, tc)[0]) * sst(.45, .30, along(P, tc)[0]), Tail2=lambda P: sst(.30, .45, along(P, tc)[0]) * sst(.75, .60, along(P, tc)[0]), Tail3=lambda P: sst(.60, .75, along(P, tc)[0])), lambda t: (lambda T: np.where((band(T, .665, .715) > .5)[:, None], gold(t), mix(bronze(t), tone(value(t) - .12, 'bronze'), .6 * sst(.70, .74, T))))(along(t['P'], tc)[0]), h=.0075)
    return K

# ---------------------------------------------------------------- the Balance's giant scarab
SY = .965                                          # the top of the turning disc it stands on
SUN, SR = A([0, SY + .70, 1.00]), .215
def scarab():
    j = lambda x, y, z: (x, SY + y, z); bones = [('Turret', 'Root', (0, SY, 0)), ('Body', 'Turret', j(0, .34, -.10)), ('Front', 'Body', j(0, .38, .20)), ('Head', 'Front', j(0, .34, .50)), ('Sun', 'Turret', SUN), ('Muzzle', 'Sun', SUN)]
    for s, x in (('L', 1), ('R', -1)):
        bones += [('Ant' + s, 'Head', j(.170 * x, .36, .64)), ('Case' + s, 'Body', j(.17 * x, .60, .17)), ('Wing1' + s, 'Body', j(.17 * x, .56, .12)), ('Wing2' + s, 'Wing1' + s, j(.70 * x, .58, .12))]
        bones += [('Fore1' + s, 'Front', j(.25 * x, .27, .42)), ('Fore2' + s, 'Fore1' + s, j(.46 * x, .47, .62)), ('Fore3' + s, 'Fore2' + s, j(.235 * x, .66, .96)), ('Mid1' + s, 'Body', j(.30 * x, .23, .08)), ('Mid2' + s, 'Mid1' + s, j(.60 * x, .40, .16)), ('Mid3' + s, 'Mid2' + s, j(.465 * x, .055, .22)), ('Hind1' + s, 'Body', j(.26 * x, .23, -.30)), ('Hind2' + s, 'Hind1' + s, j(.52 * x, .40, -.50)), ('Hind3' + s, 'Hind2' + s, j(.385 * x, .055, -.36))]
    K = tower(bones); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gold'); one = lambda P: 0 * P[:, 0] + 1.
    K.grips['legs'] = [(n + '1' + s, n + '2' + s, n + '3' + s, (.9 * x, .8, 0)) for s, x in (('L', 1), ('R', -1)) for n in ('Fore', 'Mid', 'Hind')]
    # ---- a low pylon with the sun's boat on its walls, and a disc on top that turns with the beetle
    def look(t, c, k, a, b, u, y, f, pn):
        x = np.abs(a); c = mix(c, tone(k - .06, 'blue'), pn); q = np.hypot(u, (b - .52) * .36); sun = sst(.100, .094, q); cy = .60 + .16 * np.sin(np.clip((x - .2) / .75, 0, 1) * pi * .8) ; v = (cy - b) / (.30 * sst(1.02, .55, x) + .06); wg = pn * (x > .22) * (x < .95) * sst(-.03, .03, v) * sst(1.04, .96, v + .10 * np.abs(np.sin(x * 24))); w = mix(mix(tone(k - .02, 'red'), tone(k + .03, 'teal'), sst(.28, .32, v)), tone(k + .04, 'gold'), sst(.62, .66, v)); c = mix(c, w, wg); c = mix(c, tone(k - .16, 'blue'), wg * (np.abs((x * 7.64) % 1 - .5) > .44) * (v > .32) * .8)
        wv = pn * band(b, .03, .17); c = mix(c, tone(k + .04, 'teal'), wv * (np.abs(np.sin(u * 42) * .030 - (b - .10)) < .026)); c = dark(mix(c, tone(k + .02, 'red'), pn * sun), pn * sun); g = pn * np.maximum(near(q - .108, .012), np.maximum(near(b - .205, .016), near(x - .975, .012))); return dark(mix(c, gold(t), g), g)
    yt = pylon(K, .500, .445, .20, .665, .095, look, 900)
    def disc(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = smax(r - .535, np.maximum(yt - .02 - y, y - SY + .006), .010); d = np.minimum(d, np.hypot(r - .530, (y - SY + .035) * .9) - .034); return np.minimum(d, drum(P, .44, SY - .03, SY, .006))
    def discp(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t); c = tone(k - .05, 'blue'); a, b, i = wedge(P, 24); up = y > SY - .034; pet = up * (r > .15) * (r < .43) * (np.abs(a) < .052 * np.sin(np.clip((b - .13) / .30, 0, 1) * pi * .9 + .2)); c = mix(c, np.where((i % 2 == 0)[:, None], tone(k + .05, 'teal'), tone(k, 'red')), pet * 1.)
        st = up * (r < .15); c = mix(c, tone(k + .05, 'gold'), st * 1.); g = np.maximum(up * np.maximum(near(r - .15, .010), near(r - .435, .012)), (r > .49) * 1.); g = np.maximum(g, pet * (np.abs(a) > .040 * np.sin(np.clip((b - .13) / .30, 0, 1) * pi * .9 + .2)) * .8); return dark(mix(c, gold(t), g), g)
    add('disc', disc, (-.58, yt - .03, -.58), (.58, SY + .02, .58), 620, Wt(Turret=1), discp, h=.0085, flat=True, stuff=dict(blue='marble', teal='marble', red='marble'))
    # ---- the body under the wing cases, ringed like a beetle's, and the chest
    L = lambda P: mir(P) - A([0, SY, 0]); shell = lambda X, o=0.: ell(X, (0, .300, -.235), (.455 + o, .400 + o, .560 + o))
    def belly(P): X = L(P); d = smax(ell(X, (0, .300, -.215), (.405, .300, .500)), X[:, 1] - .450, .05); d = d + .012 * np.exp(-((((X[:, 2] + .2) * 9.5) % 1 - .5) / .12) ** 2) * (X[:, 2] < .10); return blend(.06, d, ell(X, (0, .255, .10), (.300, .150, .260)))
    def bellyp(t): X = L(t['P']); k = value(t); q = ((X[:, 2] + .2) * 9.5) % 1; up = t['N'][:, 1] > .1; c = tone(k - .10, 'blue'); c = np.where(up[:, None], mix(tone(k + .02, 'red'), gold(t), near(q - .5, .16, .04)), mix(c, gold(t), near(q - .5, .10, .03))); return c
    add('belly', belly, (-.44, SY + .02, -.76), (.44, SY + .58, .40), 1000, Wt(Body=1), bellyp, h=.0100, stuff=dict(blue='cap', red='cap'))
    fs = lambda X: ell(X, (0, .330, .340), (.425, .262, .262))
    def front(P):
        X = L(P); d = smax(fs(X), .120 - X[:, 2] - .10 * np.abs(X[:, 0]), .03); d = smax(d, X[:, 2] - .520 - .25 * np.maximum(X[:, 0] - .12, 0), .03); d = smax(d, .195 - X[:, 1], .04); e = fs(X); rim = np.minimum(X[:, 2] - .135 - .10 * X[:, 0], .30); d = d - .012 * sst(.035, .020, np.abs(rim)) ; d = d - .010 * sst(.006, -.006, near_disc(X)); return blend(.05, d, ell(X, (0, .235, .32), (.300, .135, .190)))
    def near_disc(X): return np.hypot(X[:, 0], (X[:, 2] - .345) * .92) - .082
    def frontp(t):
        P = t['P']; X = L(P); k = value(t); up = X[:, 1] > .262; c = np.where(up[:, None], tone(k - .17, 'blue'), tone(k - .22, 'gold')); q = near_disc(X) + .082; sun = (q < .074) * up; x = X[:, 0]; z = X[:, 2] - .345; v = (z + .030 - .16 * x) / .070; wg = up * (x > .100) * (x < .345) * sst(1.06, .96, np.abs(v)); row = np.floor((v + 1) * 1.5); wc = np.where((row == 0)[:, None], tone(k - .12, 'red'), np.where((row == 1)[:, None], tone(k - .04, 'gold'), tone(k - .08, 'teal'))); c = mix(c, wc, wg); c = mix(c, tone(k - .20, 'blue'), wg * (row < 2) * (np.abs((x * 21 + v * .8) % 1 - .5) > .44) * .7)
        c = mix(c, tone(k - .08, 'red'), sun * 1.); rim = np.abs(X[:, 2] - .135 - .10 * x); g = np.max([near(rim, .024), up * near(q - .082, .010), wg * (np.abs(v) > .90), up * (fs(X) > -.05) * near(X[:, 1] - .285, .018), up * (X[:, 2] > .492 + .25 * np.maximum(x - .12, 0))], 0); c = np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1))); return glow(c, sun * .55)
    add('front', front, (-.46, SY + .06, .06), (.46, SY + .66, .62), 1100, Wt(Front=1), frontp, h=.0080, res=1.3, stuff=dict(blue='cap', teal='cap', red='cap'))
    # ---- the head: a broad shovel with six teeth, like rays
    def headc(P): X = (L(P) - A([0, .310, .565])) / 1.30; return X
    def head(P):
        X = headc(P); r = np.hypot(X[:, 0], (X[:, 2] + .06) * 1.05); a = np.arctan2(X[:, 0], X[:, 2] + .06); w = pi / 7; u = ((a + w / 2) % w) - w / 2; R_ = .215 + .062 * np.clip(1 - np.abs(u) / (w * .42), 0, 1) ** .8 * (np.abs(a) < pi / 7 * 2.9 + .2); y0 = .030 - .34 * np.clip(X[:, 2], 0, 1) ** 1.2; d = smax((r - R_) * .72, np.abs(X[:, 1] - y0) - .050 * np.sqrt(np.clip(1.08 - (r / .30) ** 2, .06, 1)), .014); d = smax(d, -X[:, 2] - .10, .02)
        d = blend(.03, d, ell(X, (0, .060, -.02), (.130, .060, .110))); d = blend(.014, d, ell(X, (.165, .050, -.020), (.050, .044, .060))); return blend(.03, d, cap(X, (0, .02, -.04), (0, .03, -.16), .11, .12)) * 1.30
    def headp(t):
        X = headc(t['P']); k = value(t); c = gold(t); r = np.hypot(X[:, 0], (X[:, 2] + .06) * 1.05); a = np.arctan2(X[:, 0], X[:, 2] + .06); w = pi / 7; u = ((a + w / 2) % w) - w / 2; up = t['N'][:, 1] > .1; cell = up * (r > .125) * (r < .205) * (np.abs(u) < w * .36) * (X[:, 2] > .02); c = dark(mix(c, np.where((np.round(np.abs(a) / w) % 2 == 0)[:, None], tone(k, 'blue'), tone(k + .02, 'teal')), cell * 1.), cell * .5); e = np.hypot(np.hypot(X[:, 0] - .168, X[:, 2] + .018) / .040, 0); eye = (e < 1.) * (X[:, 1] > .030); c = mix(c, tone(.10 + 0 * k, 'blue'), sst(1.35, 1.1, e) * (X[:, 1] > .02)); c = mix(c, tone(.86 - .40 * e, 'orb'), eye * 1.); return glow(c, eye * 1.)
    add('head', head, (-.40, SY + .08, .34), (.40, SY + .48, .93), 950, Wt(Head=1), headp, h=.0072, res=1.35, stuff=dict(blue='cap', teal='cap'))
    ac = curve([j(.170, .36, .640), j(.265, .425, .730), j(.340, .500, .750), j(.390, .510, .815)], 16)
    def ants(P): X = mir(P); T, O, D = along(X, ac); d = np.linalg.norm(O, axis=1) - prof(T, [(0, .016), (.6, .012), (.72, .012), (1, .012)]); return np.minimum(d, np.min([ell(X, j(.378 + .022 * i, .508 + .024 * i, .806 - .024 * i), (.040, .014, .040)) for i in range(3)], 0))
    add('antennae', ants, (-.48, SY + .30, .60), (.48, SY + .62, .90), 340, Wt(**side(['Ant'], one)), lambda t: gold(t), h=.0065)
    # ---- the wing cases, each a shell of lapis with gold ribs
    def ribs(X): a = np.arctan2(X[:, 0], np.maximum(X[:, 1] - .24, .02)); return a / 1.45
    for s, x in (('L', 1), ('R', -1)):
        def case(P, x=x): X = L(P); sx = P[:, 0] * x; d = shell(X); d = d - .010 * np.exp(-((np.abs((ribs(X) * 5.0) % 1 - .5) - .5) / .09) ** 2) * sst(.05, .12, X[:, 0]); d = smax(np.abs(d + .016) - .016, np.maximum(.004 - sx, np.maximum(X[:, 2] - .190 + .25 * np.maximum(X[:, 0] - .25, 0), .215 - X[:, 1] - .05 * X[:, 2])), .008); return d
        def casep(t, x=x):
            X = L(t['P']); k = value(t); o = shell(X) > -.016; k = k - .13; c = tone(k - .04, 'blue'); u = ribs(X) * 5.0; rb = np.abs(np.abs(u % 1 - .5) - .5) < .075; z = X[:, 2]; cell = np.floor((z + .9) / .078 + .5 * (np.floor(u) % 2)); cc = (np.floor(u) % 2 == 1) * ((cell % 3) == 0); c = mix(c, tone(k + .03, 'teal'), cc * 1.); ln = (np.floor(u) % 2 == 1) * (np.abs(((z + .9) / .078 + .5 * (np.floor(u) % 2)) % 1 - .5) > .44); red = np.hypot(X[:, 0] - .235, z - .085) < .046; c = mix(c, tone(k + .02, 'red'), red * 1.)
            g = np.max([rb * (X[:, 0] > .03), ln * .9, near(np.hypot(X[:, 0] - .235, z - .085) - .053, .009), (X[:, 0] < .028) * 1., (z > .150 - .25 * np.maximum(X[:, 0] - .25, 0)) * 1., (X[:, 1] < .250) * 1.], 0); c = np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1) * 1.)); return np.where(o[:, None], c, tone(k - .12, 'red'))
        lo = np.minimum(A([-.004 * x, SY + .16, -.84]), A([.50 * x, SY + .16, -.84])); hi = np.maximum(A([-.004 * x, SY + .73, .24]), A([.50 * x, SY + .73, .24])); add('case' + s, case, lo, hi, 1050, Wt(**{'Case' + s: 1}), casep, h=.0082, res=1.35, stuff=dict(blue='cap', teal='cap', red='cap'))
        # ---- the wings, feathered, modelled spread; folded once in the middle under the cases. A group of their own, or they would shade the cases
        for n, a0, a1 in (('1', .17, .72), ('2', .68, 1.30)):
            def sheet_(P, x=x): q = P - A([0, SY + .565, .12]); a = (q[:, 0] * x - .17) / 1.13; b = -q[:, 2]; ld = .060 * np.sin(np.clip(a, 0, 1) * pi) + .05 * a; tr = prof(a, [(-.02, .20), (.10, .33), (.35, .43), (.60, .44), (.85, .36), (1.0, .10)]); return a, b + ld, tr + ld, q[:, 1] - .035 * np.sin(np.clip(a, 0, 1) * pi)
            def wing(P, a0=a0, a1=a1, x=x):
                a, b, tr, h_ = sheet_(P); sx = P[:, 0] * x; u = a * 11 + .5 * b; sc = np.abs(u % 1 - .5) * 2; v = b / tr; row = np.where(v < .33, v / .33, np.where(v < .64, (v - .33) / .31, (v - .64) / .36)); th = .0055 + .0075 * np.clip(row, 0, 1) + .004 * (1 - sc ** 2) + .014 * sst(.06, .0, b); return smax((np.abs(h_) - th) * .8, np.maximum(np.maximum(b - tr * (1 - .09 * sc ** 2), -b) * .7, np.maximum(a0 - sx, sx - a1)), .005)
            def wingp(t):
                a, b, tr, h_ = sheet_(t['P']); v = b / tr; k = value(t) - .12; u = a * 11 + .5 * b; sc = np.abs(u % 1 - .5) * 2; row = np.where(v < .33, v / .33, np.where(v < .64, (v - .33) / .31, (v - .64) / .36)); k = k - .16 * sc ** 4 - .12 * sst(.25, .0, row) + .05; c = tone(k, 'blue'); c = mix(c, tone(k + .02, 'teal'), sst(.64, .62, v)); c = mix(c, tone(k, 'red'), sst(.33, .31, v)); tip = sst(.90, .93, v); c = mix(c, tone(k + .06, 'gold'), tip); ld = sst(.045, .035, b); ln = np.maximum(near(v - .33, .018, .006), near(v - .64, .016, .006)); c = mix(c, gold(t), np.maximum(ld, ln)); return glow(c, np.clip(tip * .8 + (v < .64) * (v > .33) * .35, 0, 1))
            lo = np.minimum(A([a0 * x, SY + .50, -.38]), A([a1 * x, SY + .50, -.38])); hi = np.maximum(A([a0 * x, SY + .66, .26]), A([a1 * x, SY + .66, .26])); add('wing' + n + s, wing, lo, hi, 420, Wt(**{'Wing' + n + s: 1}), wingp, h=(.0085, .0060, .0085), group=1, stuff=dict(blue='feather', teal='feather', red='feather'))
    # ---- six legs in gold: toothed forelegs that hold the sun, and four to stand on
    def seg(X, a, b, r0, r1, w=.62): M = Limb(a, b, (0, 1, 0)); t, r, th = M(X); fl = np.sqrt((np.sin(th) * w) ** 2 + np.cos(th) ** 2); q = prof(t, [(-.06, .6), (.08, 1.), (.5, .96), (.92, .9), (1.06, .6)]) * (r0 + (r1 - r0) * np.clip(t, 0, 1)); return smax(r * fl - q, np.maximum(-.05 - t, t - 1.05) * M.L, .012), t, th, M
    LG = {n: [j(*p) for p in v] for n, v in dict(Fore=((.25, .27, .42), (.46, .47, .62), (.235, .66, .96)), Mid=((.30, .23, .08), (.60, .40, .16), (.465, .055, .22)), Hind=((.26, .23, -.30), (.52, .40, -.50), (.385, .055, -.36))).items()}
    def legs(P):
        X = mir(P); out = []
        for n, (a, b, c) in LG.items():
            r = .074 if n == 'Fore' else .060; d1, _, _, _ = seg(X, a, b, r, r * .80); d2, t, th, M = seg(X, b, c, r * .72, r * .62); ds = [d1, d2, np.linalg.norm(X - A(b), axis=1) - r * .86]
            if n == 'Fore':
                ax = nrm(A(c) - A(b)); o = nrm(A([.75, .75, -.2])); o = nrm(o - ax * (o @ ax))
                for i in range(4): p = A(b) + (A(c) - A(b)) * (.26 + .21 * i); ds.append(cap(X, p + o * .02, p + o * (.105 - .006 * i) + ax * .035, .030, .006))
                ds.append(cap(X, A(c), A(c) + A([-.040, .012, .010]), .034, .018))
            else:
                ax = nrm(A(c) - A(b)); o = nrm(A([1., .1, 0])); o = nrm(o - ax * (o @ ax))
                for i in range(3): p = A(b) + (A(c) - A(b)) * (.30 + .22 * i); ds.append(cap(X, p + o * .01, p + o * .070 + ax * .04, .018, .004))
                f = A([.055, -.030, .055 if n == 'Mid' else -.075]); ds += [cap(X, A(c), A(c) + f, .030, .020), cap(X, A(c) + f, A(c) + f + A([.030, -.006, .02]), .016, .006), cap(X, A(c) + f, A(c) + f + A([.005, -.006, .040 if n == 'Mid' else -.040]), .016, .006)]
            out.append(np.min(ds, 0))
        return np.min(out, 0)
    def legsp(t):
        X = mir(t['P']); k = value(t); c = gold(t); g = np.zeros(len(k))
        for n, (a, b, c_) in LG.items():
            M = Limb(a, b, (0, 1, 0)); q, r, th = M(X); g = np.maximum(g, (q > .22) * (q < .82) * (r < .09) * (np.abs(th) < .75)); M = Limb(b, c_, (0, 1, 0)); q, r, th = M(X); m = (q > .20) * (q < .80) * (r < .062) * (np.abs(th) < .8); g = np.maximum(g, m * (np.abs((q * 7) % 1 - .5) < .36))
        return dark(mix(c, tone(k - .03, 'blue'), g), g)
    def lw(P):
        X = mir(P); o = {}; ds = {}
        for n, (a, b, c) in LG.items(): ds[n + '1'] = cap(X, a, b, 0); ds[n + '2'] = cap(X, b, c, 0); ds[n + '3'] = np.linalg.norm(X - A(c) - A([.03, -.02, 0]), axis=1) - .030 * (n != 'Fore')
        m = np.min(list(ds.values()), 0); return {n: np.exp(-((v - m) / .022) ** 2) for n, v in ds.items()}
    W_ = {n + s: (lambda P, n=n, x=x: lw(P)[n] * (P[:, 0] * x > 0)) for s, x in (('L', 1), ('R', -1)) for n in [a + b for a in LG for b in '123']}
    add('legs', legs, (-.72, SY - .01, -.64), (.72, SY + .76, 1.04), 2600, Wt(**W_), legsp, h=.0085, stuff=dict(blue='cap'))
    # ---- the sun it holds up, ringed with gold
    def sun(P): q = P - SUN; r = np.linalg.norm(q, axis=1); return np.minimum(r - SR, np.hypot(np.hypot(q[:, 1], q[:, 2]) - SR - .006, q[:, 0]) - .022)
    def sunp(t): q = t['P'] - SUN; k = value(t); g = np.abs(q[:, 0]) < .024; n = noise(t['P'], 9); n = .65 * n + .35 * noise(t['P'] + 2 * np.stack([n, n[::1], n], 1) * .1, 17); c = tone(np.clip(.16 + .60 * sst(.25, .85, n) + .10 * q[:, 1] / SR, 0, 1), 'orb'); return glow(np.where(g[:, None], gold(t), c), (~g) * .55)
    add('sun', sun, SUN - .26, SUN + .26, 700, Wt(Sun=1), sunp, h=.0100, res=1.2); return K

ALL = dict(bull='Guardian', scarab='Guardian')
if __name__ == '__main__':
    n, T = sys.argv[1], int(os.environ.get('T', 1536)); finish(ALL[n], globals()[n], sys.argv[2], T, 1024 if T >= 1024 else T, moves='guardian_moves:' + n.upper())
