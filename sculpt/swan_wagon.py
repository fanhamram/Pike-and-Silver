"""The war wagon of Swan's wagon fort. It stands still; the game sets eight of them in a ring.
python swan_wagon.py out.pkl [final], then python rig.py out.pkl ../models/swan_wagon.glb

From what is written about them: a heavy farm wagon with four big wheels tyred in iron. Its sides lean outward over the wheels. On the side toward the enemy a second wall of planks
stands on top, pierced with loopholes for crossbows and handguns, and under the floor hangs another plank, with slits of its own, so that nobody crawls through. A box at one end holds
stones, to throw and to keep the wagon from being tipped over. The wagons were chained to each other, and each flew a small banner, often with the chalice.
The side toward the enemy is +Z. The camera looks down into it, so the floor, the stones and what leans on the wall are all there."""
from common import *
from swan_arms import CUP
S = dict(hand=1., head=1., leg=1., wide=1., tris=1.)
RAMPS['timber'] = ['1c1018', '3e2624', '68442f', '93683f', 'bc9058', 'dcb880', 'f6e0b4']; RAMPS['iron'] = ['0a0a14', '1c1e2a', '343844', '525864', '7c8490', 'aeb6c0', 'e4eaf0']; RAMPS['rock'] = ['26222e', '484450', '6e6a72', '949090', 'b8b2aa', 'd8d2c4', 'f4f0e4']
RAMPS['scarlet'] = ['2c0614', '5e0e1e', '981c26', 'c83430', 'e85c42', 'f89068', 'ffd0a8']; RAMPS['chalk'] = ['5c5058', '8a7e80', 'b4a8a0', 'd6ccbe', 'ece4d4', 'f8f4e8', 'ffffff']
from surface import MATERIAL; MATERIAL.update(timber='wood', iron='steel', rock='sandstone', scarlet='wool', chalk='none')
HALF, FLOOR, RIM, TOP = 1.38, .86, 1.30, 2.02      # half its length, and how high the floor, the sides and the wall go
LEAN = .17                                          # how much the sides lean out over a metre
AX, AZ, WR = .88, .60, .50                          # where the wheels are, and how big
lie = dict(grain=lambda P: np.stack([P[:, 1], P[:, 0], P[:, 2]], 1))   # its planks lie along it
def side(y): return .46 + LEAN * (y - FLOOR)
def box(P, c, h, r=.008): return rbox(P, c, h, r)
def rowed(y, y0, w):
    "planks one above the other: which one, and how far from the nearest gap"
    u = (y - y0) / w; i = np.floor(u); return i, (.5 - np.abs(u - i - .5)) * w

def build():
    K = kit(S, lambda J, HC: []); add, value, metal = K.add, K.value, K.metal; W = K.Wt(Root=1); iron = metal('iron')
    def wood(t, i=0., gap=None, k0=0.):   # each plank has its own shade; dirt at the gaps and near the ground
        P = t['P']; h = np.sin(i * 12.9898 + 4.1) * 43758.5; h = h - np.floor(h); k = value(t) + k0 + .15 * (h - .5) + .05; c = tone(k, 'timber'); c = mix(c, c * [.86, .90, 1.02], h * .5); c = mix(c, c * [.62, .58, .56], .45 * sst(.75, .15, P[:, 1]))
        return c if gap is None else c * (1 - .62 * np.exp(-(gap / .010) ** 2))[:, None]
    def nails(c, t, x, d, r=.011): return mix(c, iron(t), sst(r + .002, r - .002, np.hypot(x, d)))
    # ------------------------------------------------------------ the body: two low sides that lean out, two ends, and the floor
    def q_(P): return P[:, 2] - np.sign(P[:, 2]) * (side(P[:, 1]) - .46)      # straightens the lean
    def body(P):
        x, y = P[:, 0], P[:, 1]; z = q_(P); i, g = rowed(y, FLOOR, .147); e = .004 * np.sin(i * 7.7); Q = np.stack([x, y, z], 1); mid = (FLOOR + RIM) / 2; h = (RIM - FLOOR) / 2 + .01
        s = np.minimum(smax(np.abs(np.abs(z) - .46 - e) - .026, np.maximum(np.abs(x) - HALF - .012 * np.sin(i * 5.1), np.abs(y - mid) - h), .010), smax(np.abs(np.abs(x) - HALF + .05 - e) - .026, np.maximum(np.abs(z) - .46, np.abs(y - mid) - h), .010)) + .011 * np.exp(-(g / .008) ** 2) * (y > FLOOR + .03) * (y < RIM - .03)
        return np.minimum(s, box(Q, (0, FLOOR, 0), (HALF, .030, .47)))
    def bodyp(t):
        P = t['P']; y = P[:, 1]; z = q_(P); up = (t['N'][:, 1] > .7) & (y < FLOOR + .06); i, g = rowed(y, FLOOR, .147); j, gz = rowed(z, -.48, .16); i = np.where(up, j + 20, i + 7 * np.sign(z)); c = wood(t, i, np.where(up, gz, g), k0=np.where(up, -.02, 0.)); return nails(c, t, np.abs(np.abs(P[:, 0]) - HALF + .05), np.where(up, 9., g - .055))
    add('body', body, (-HALF - .06, FLOOR - .05, -.62), (HALF + .06, RIM + .04, .62), 420, W, bodyp, h=.012, stuff=lie, res=1., flat=True)
    # ------------------------------------------------------------ the wall on the enemy's side, and the plank that hangs under the floor
    HOLES = (-.967, .967); WZ = lambda y: side(y) + .040
    def hole(P, x0, y0, tall, wide): x, y = np.abs(P[:, 0] - x0), P[:, 1] - y0; return np.minimum(smax(x - wide, np.abs(y) - tall, .01), smax(x - wide * 2.6, np.abs(y) - wide * 1.1, .01))   # a slit crossed by a short one, to aim by
    def wall(P):
        x, y = P[:, 0], P[:, 1]; z = P[:, 2] - WZ(y); i, g = rowed(y, 1.24, .197); ends = np.abs(x) - HALF - .03 - .035 * np.sin(i * 4.3 + 1); top = y - TOP - .012 * np.sin(x * 5) - .010 * np.sin(x * 17); d = smax(np.abs(z - .005 * np.sin(i * 9)) - .028, np.maximum(ends, np.maximum(1.24 - y, top)), .010) + .012 * np.exp(-(g / .009) ** 2) * (y > 1.28) * (y < TOP - .05)
        for x0 in HOLES: d = smax(d, -hole(P, x0, 1.64, .155, .030), .008)
        return d
    CW, CY = .47, 1.63
    def wallp(t):
        P = t['P']; y = P[:, 1]; i, g = rowed(y, 1.24, .197); c = wood(t, i + 31, g, .03); out = P[:, 2] > WZ(y); k = value(t)
        for x0 in (-.3225, .3225):   # a chalice painted on each half of it, long ago, in chalk white
            m = CUP((P[:, 0] - x0) / CW + .5, (y - CY) / CW + .5) * CW; c = mix(c, tone(k + .16, 'chalk'), .90 * sst(.006, -.006, m) * out * sst(.30, .46, noise(P + 3, 34) + .25 * sst(0, .03, g)))
        for x0 in HOLES: c = mix(c, c * [.34, .30, .34], .8 * sst(.030, .0, hole(P, x0, 1.64, .155, .030)))
        return nails(c, t, np.abs(np.abs(np.abs(P[:, 0]) - .645) - .645), g - .07)
    add('wall', wall, (-HALF - .10, 1.20, .48), (HALF + .10, TOP + .05, .78), 900, W, wallp, h=.011, stuff=lie, res=1.35, flat=True)
    def under(P):
        d = smax(np.abs(P[:, 2] - .415 - .03 * (.8 - P[:, 1])) - .024, np.maximum(np.abs(P[:, 0]) - 1.30, np.abs(P[:, 1] - .46) - .215 - .010 * np.sin(P[:, 0] * 6)), .010); g = np.abs(P[:, 1] - .47); d = d + .010 * np.exp(-(g / .008) ** 2)
        for x0 in (-.22, .22): d = smax(d, -smax(np.abs(P[:, 0] - x0) - .085, np.abs(P[:, 1] - .57) - .022, .01), .006)
        for x0 in (-.60, .60): d = np.minimum(d, ring(P, (x0, .735, .425), (1, 0, 0), .070, .013))
        return d
    add('under', under, (-1.36, .20, .34), (1.36, .86, .50), 420, W, lambda t: mix(wood(t, np.floor((t['P'][:, 1] - .47) * 2) + 50, np.abs(t['P'][:, 1] - .47), -.05), iron(t), sst(.690, .695, t['P'][:, 1])), h=.011, stuff=lie, res=.8, flat=True)
    # ------------------------------------------------------------ what holds it together: posts up the sides, straps, the beam below, the two axles
    POST = (-1.29, -.645, 0., .645, 1.29)
    def posts(P):
        y = P[:, 1]; z = np.abs(P[:, 2]) - side(y) - .052; d = np.full(len(P), 9.)
        for x0 in POST: a = np.where(P[:, 2] > 0, TOP - .10, RIM + .03) + .02 * np.sin(x0 * 9); d = np.minimum(d, smax(np.maximum(np.abs(P[:, 0] - x0) - .040, np.abs(z - np.where((P[:, 2] > 0) & (y > RIM), .040, 0.)) - .034), np.maximum(FLOOR - .10 - y, y - a), .010))
        d = np.minimum(d, box(P, (0, FLOOR - .065, 0), (.98, .045, .070))); return np.minimum(d, np.min([box(P, (x, WR + .05, 0), (.060, .060, AZ - .06), .012) for x in (-AX, AX)] + [box(P, (x, FLOOR - .11, 0), (.055, .10, .30), .012) for x in (-AX, AX)], 0))
    def postp(t): P = t['P']; y = P[:, 1]; c = wood(t, np.round(P[:, 0] / .645) + 70, k0=-.07); m = np.maximum(sst(.030, .026, np.abs(y - RIM + .05)), sst(.030, .026, np.abs(y - FLOOR - .05))) * (np.abs(P[:, 2]) > .40); return dark(mix(c, iron(t), m), m, .4)
    add('posts', posts, (-1.36, .44, -.72), (1.36, TOP, .80), 760, W, postp, h=.011, res=.8, flat=True)
    # ------------------------------------------------------------ four wheels: twelve spokes, a heavy rim, an iron tyre with its nails
    NS = 12
    def wq(P): x = np.abs(P[:, 0]) - AX; y = P[:, 1] - WR; z = np.abs(P[:, 2]) - AZ; z = z + .10 * (WR - np.hypot(x, y)) * .35; return np.hypot(x, y), np.arctan2(x, y), z   # a little dished
    def wheels(P):
        r, a, z = wq(P); rim = smax(np.abs(r - WR + .060) - .040, np.abs(z) - .038, .010); tyre = smax(np.abs(r - WR + .012) - .012, np.abs(z) - .044, .005); hub = smax(r - np.interp(np.abs(z), [0, .04, .11], [.092, .084, .055]), np.abs(z) - .115, .012); w = 2 * pi / NS; b = (a + w / 2) % w - w / 2; sp = smax(np.hypot(b * r, z) - np.interp(r, [.08, .42], [.026, .019]), np.maximum(r - WR + .07, .05 - r), .006); return np.minimum(np.minimum(rim, tyre), blend(.012, hub, sp)) * .95
    def wheelp(t): r, a, z = wq(t['P']); i = np.floor(a / 2 / pi * NS + .5); k = value(t) + .04; c = wood(t, np.where(r > WR - .11, np.floor(a / 2 / pi * 6), i) + 90, k0=-.02); m = np.maximum(sst(WR - .026, WR - .023, r), sst(.100, .096, r) * sst(.062, .066, np.abs(z)) * sst(.100, .096, np.abs(z))); return dark(mix(c, iron(t), m), m, .4)
    add('wheels', wheels, (-AX - .54, -.03, -AZ - .15), (AX + .54, 1.03, AZ + .15), 2600, W, wheelp, h=.0105, res=.8, stuff=dict(grain=lambda P: (lambda r, a, z: np.where((r > WR - .11)[:, None], np.stack([r, a * WR, z], 1), np.stack([((a / 2 / pi * NS + .5) % 1 - .5) * 2 * pi / NS * r + np.floor(a / 2 / pi * NS + .5) * .7, r, z], 1)))(*wq(P))))
    # ------------------------------------------------------------ inside: the stones in their box, a keg, and what was left leaning on the wall
    g = np.random.default_rng(7); STONES = [(A([-.93 + .21 * (i % 4) - .02 * (i // 4), FLOOR + .13 + .12 * (i // 12), -.27 + .19 * (i // 4 % 3)]) + g.uniform(-.03, .03, 3), g.uniform(.095, .125, 3) * [1.1, .85, 1.]) for i in range(20)]
    add('stones', lambda P: np.min([ell(P, c, r) for c, r in STONES], 0) - .010 * (noise(P, 16) - .5), (-1.20, FLOOR, -.46), (-.16, FLOOR + .42, .30), 620, W, lambda t: (lambda k: tone(k + .10 * (noise(t['P'] + 4, 5) - .5), 'rock'))(value(t) + .03), h=.013, res=.8)
    KEG = A([.92, FLOOR + .24, -.14])
    def keg(P): q = P - KEG; r = np.hypot(q[:, 0], q[:, 2]); y = q[:, 1]; w = .175 - .55 * y * y; d = smax(r - w, np.abs(y) - .215, .010); d = smax(d, -smax(r - .145, .195 - y, .006), .006); hoop = np.min([smax(np.abs(r - w - .004) - .009, np.abs(np.abs(y) - h) - .020, .004) for h in (.085, .175)], 0); return np.minimum(d, hoop)
    def kegp(t): q = t['P'] - KEG; a = np.arctan2(q[:, 0], q[:, 2]) / 2 / pi * 14; y = np.abs(q[:, 1]); r = np.hypot(q[:, 0], q[:, 2]); side_ = r > .14; m = np.maximum(sst(.022, .018, np.abs(y - .085)), sst(.022, .018, np.abs(y - .175))) * side_ * (q[:, 1] < .2); return mix(wood(t, np.floor(a) + 120, np.where(side_, (.5 - np.abs(a % 1 - .5)) * .075, 9.), .05), iron(t), m)
    add('keg', keg, KEG - [.21, .25, .21], KEG + [.21, .25, .21], 420, W, kegp, h=.010, res=.8)
    POLES = [(A([.42, FLOOR + .03, .18]), A([.60, 2.44, .62])), (A([.20, FLOOR + .03, .14]), A([.17, 2.36, .60]))]; FP = (A([-1.29, RIM - .3, -.50]), A([-1.29, 3.02, -.56]))
    def poles(P):
        d = np.min([cap(P, a, b, .019, .016) for a, b in POLES] + [cap(P, *FP, .024, .018), ell(P, FP[1] + [0, .03, 0], (.034, .05, .034))], 0); b = POLES[0][1]; F = Limb(b, b + nrm(b - POLES[0][0]) * .42, (0, 0, 1.)); q = P - b; y = q @ F.y; x = q @ F.x; z = q @ F.z; d = np.minimum(d, smax(np.hypot(np.maximum(np.abs(x) - prof(y, [(-.02, .010), (.05, .040), (.30, .024), (.42, .002)]), 0), z) - .008, np.maximum(-.02 - y, y - .42), .004))   # a spear
        b = POLES[1][1]; u = nrm(b - POLES[1][0]); v = A([1., 0, 0]); n = len(P); return np.minimum(d, np.min([cap(P, b, b + v * .13 * s + u * .06, .014, .013) for s in (-1, 1)] + [cap(P, b + v * .13 * s + u * .06, b + v * .11 * s + u * .36, .013, .005) for s in (-1, 1)] + [cap(P, b, b + u * .34, .013, .005)], 0))   # and a farmer's fork
    def polep(t): P = t['P']; m = np.where(P[:, 0] > -.5, sst(2.39, 2.42, P[:, 1] + .10 * (P[:, 0] < .35)), sst(3.0, 3.01, P[:, 1])); return mix(wood(t, np.round(P[:, 0] * 3) + 150, k0=.05), iron(t), m)
    add('poles', poles, (-1.36, .90, -.64), (.86, 3.12, .78), 620, W, polep, h=(.010, .012, .010), res=.7)
    # ------------------------------------------------------------ the little banner: red, with two tails and the chalice in gold
    FX, FY = FP[1][0], 2.72
    def fq(P): x = P[:, 0] - FX; return x, P[:, 1] - FY + .10 * x * x, P[:, 2] + .555 - .075 * np.sin(x * 8.5 + P[:, 1] * 1.5) * sst(0, .3, x)
    def flag(P): x, y, z = fq(P); w = .25 - .05 * x; d = smax(np.abs(z) * .8 - .0115, np.maximum(np.maximum(np.abs(y) - w, -.022 - x), x - .84 - .0 * y), .006); return smax(d, (x - .56 - 1.25 * np.abs(y)) * .6, .006)
    def flagp(t): x, y, z = fq(t['P']); k = value(t) + .10 + .10 * np.sin(x * 8.5 + 1.2); c = tone(k, 'scarlet'); m = CUP((x - .27) / .36 + .5, y / .36 + .5) * .36; c = mix(c, tone(k + .16, 'gold'), sst(.005, -.003, m)); e = np.minimum(.25 - .05 * x - np.abs(y), -(x - .56 - 1.25 * np.abs(y)) * .6); return mix(c, tone(k + .16, 'gold'), sst(.026, .021, e))
    add('flag', flag, (FX - .05, FY - .38, -.72), (FX + .90, FY + .34, -.40), 420, W, flagp, h=.0085, res=1.2, stuff=dict(gold='linen'))
    # ------------------------------------------------------------ the chains to the next wagon: two at each end, hanging
    def links():
        for s in (-1, 1):
            for y, z, sag in ((1.16, .50, .17), (.60, .20, .14)):
                c = curve([(s * (HALF - .02), y, z), (s * (HALF + .17), y - sag, z), (s * (HALF + .38), y - sag * 1.02, z * .96), (s * (HALF + .55), y - .02, z * .92)], 9)
                for i in range(8): yield (c[i] + c[i + 1]) / 2, nrm(c[i + 1] - c[i]), i % 2
    LK = list(links())
    def chain(P):
        d = np.full(len(P), 9.)
        for c, u, odd in LK:
            n = nrm(np.cross(u, [0, 0, 1.])); v = n if odd else np.cross(u, n); q = P - c; a, b = q @ u, q @ v; h = q @ np.cross(u, v); near = np.abs(a) < .15; e = np.hypot(np.maximum(np.abs(a) - .030, 0), b) - .030; d = np.where(near, np.minimum(d, np.hypot(e, h) - .0125), d)
        return d
    for s, n in ((1, 'chainL'), (-1, 'chainR')): add(n, chain, *((HALF - .08, .36, .10), (HALF + .62, 1.24, .58)) if s > 0 else ((-HALF - .62, .36, .10), (-HALF + .08, 1.24, .58)), 560, W, metal('iron', k0=.10), h=.0085, res=.6)
    return K
STILL = {}
if __name__ == '__main__': finish('Wagon', build, sys.argv[1], *((2048, 1024) if sys.argv[2:] == ['final'] else (1024, 1024)), moves='swan_wagon:STILL')
