"""What things are made of. Every colour a painter asks for passes through here and picks up the marks of its material:
the twill and nap of wool, linen threads, a woven damask, leather grain and scuffs, wood grain, brushed and scratched metal.
The same pass, run a second time, says how rough and how metallic each spot is, so steel gleams in the game and wool does not."""
import numpy as np
from scipy.spatial import cKDTree
from bake import noise
A = np.array; pi = np.pi
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
_g = np.random.default_rng(3); _C = 20; _pts = (np.stack(np.meshgrid(*[np.arange(_C)] * 3, indexing='ij'), -1).reshape(-1, 3) + .5 + _g.uniform(-.42, .42, (_C ** 3, 3))) % _C; _tree = cKDTree(_pts, boxsize=_C); _val = _g.random(_C ** 3)
def cells(P, size):
    "irregular cells: how near a border (0 on it), and a number of the cell's own"
    d, i = _tree.query((P / size) % _C, k=2, workers=-1); return d[:, 1] - d[:, 0], _val[i[:, 0]], d[:, 0]
MATERIAL = dict(bone='bone', red='wool', yellow='wool', blue='wool', green='wool', moss='wool', black='wool', white='linen', steel='steel', gold='gold', leather='leather', glove='leather', skin='skin', beard='hair', hair='hair', wood='wood', spirit='leaf', marble='marble', night='hide', bronze='gold', teal='wool', ember='none', bark='bark', lichen='moss', cap='cap', straw='straw', oldwood='wood', rust='rust', sack='burlap', sand='sandstone', orb='none', wine='wool')
#             rough, metal
FEEL = dict(wool=(.97, 0), linen=(.92, 0), damask=(.72, 0), felt=(1., 0), leather=(.56, 0), wood=(.50, 0), steel=(.30, .9), gold=(.32, .9), skin=(.70, 0), hair=(.62, 0), leaf=(.60, 0), feather=(.88, 0), bone=(.66, 0), lace=(.95, 0), marble=(.42, 0), hide=(.58, 0), none=(.9, 0), bark=(.80, 0), moss=(.98, 0), cap=(.34, 0), straw=(.74, 0), rust=(.52, .55), burlap=(.97, 0), sandstone=(.86, 0), granite=(.30, 0), locks=(.94, 0))

class Surface:
    def __init__(s, t, swap):
        s.t, s.P, s.swap, s.memo, s.n = t, swap['grain'](t['P']) if 'grain' in swap else t['P'], swap, {}, len(t['P']); s.feel = False; s.lit = np.zeros(s.n)
        n = np.abs(t['N']); ax = n.argmax(1); r = np.arange(s.n); s.u = np.where(ax == 0, s.P[:, 2], s.P[:, 0]); s.v = np.where(ax == 1, s.P[:, 2], s.P[:, 1])
    def of(s, col): return s.swap.get(col, s.swap.get('*', MATERIAL[col]))
    def marks(s, m):
        "how much lighter or darker the material makes each spot, and a tint"
        if m in s.memo: return s.memo[m]
        P, u, v = s.P, s.u, s.v; cv, ao = s.t['cv'], s.t['ao']; one = np.ones((s.n, 3)); tint = one
        blot = noise(P, 13) - .5; worn = sst(.35, .9, cv + .5 * (noise(P, 95) - .5))
        if m == 'wool':
            tw = np.sin(2 * pi * (u + v) / .0135 + 1.0 * noise(P, 40)); nap = noise(P * [1, .16, 1], 150) - .5; k = .062 * tw * (.55 + .9 * noise(P, 22)) + .13 * nap + .15 * blot + .10 * worn
        elif m == 'linen':
            a, b = np.sin(2 * pi * u / .014 + noise(P, 30)), np.sin(2 * pi * v / .014 + noise(P + 3, 30)); k = .055 * np.where(a * b > 0, a, b) + .07 * (noise(P * [1, .12, 1], 170) - .5) + .10 * blot + .06 * worn
        elif m == 'damask':   # a pattern woven into the cloth: matt pomegranates and leaves on a shining ground
            q = 1 / .092; j = np.floor(v * q); x = (u * q * 1.35 + .5 * (j % 2)) % 1 - .5; y = (v * q) % 1 - .5; x = np.abs(x); bud = np.hypot(x / .19, (y - .02) / .30); f = sst(1.08, .94, bud) * (1 - sst(.70, .60, bud) * sst(.36, .44, bud)); lf = np.hypot((x - .30 - .22 * y) / .085, (y + .12) / .27); f = np.maximum(f, sst(1.08, .92, lf)); st = sst(.035, .018, np.abs(x - .30 - .24 * np.cos(y * 3))); f = np.maximum(f, .8 * st)
            k = .115 * (f - .35) + .030 * np.sin(2 * pi * v / .011) * (1 - f) + .040 * np.sin(2 * pi * (u + v) / .0125) * f + .10 * blot + .09 * worn
        elif m == 'felt': k = .16 * (noise(P, 260) - .5) + .14 * (noise(P * [1, .35, 1], 110) - .5) + .16 * blot + .16 * worn
        elif m == 'leather':
            e, c, _ = cells(P + .004 * (noise(P, 50) - .5)[:, None], .017); crease = sst(.055, .015, np.abs(noise(P * [1, .5, 1], 24) - .5)); sc = sst(.012, .004, np.abs(noise(P @ A([[.8, .6, 0], [-.6, .8, 0], [0, 0, 1.]]) * [70, 5, 70], 1.) - .5)) * sst(.52, .62, noise(P + 5, 16))
            k = -.060 * sst(.22, .03, e) + .050 * (c - .5) - .11 * crease + .13 * sc + .30 * blot + .22 * worn; tint = 1 - (.10 * sst(.55, .75, noise(P + 9, 11)))[:, None] * A([.2, .7, 1.])
        elif m == 'wood':
            w = noise(P * [1, .16, 1], 20); r = np.abs(np.sin(pi * (P[:, 0] * 74 + P[:, 2] * 52 + 7. * w))); fib = noise(P * [1, .045, 1], 420) - .5; k = -.17 * (1 - r) ** 2.2 + .15 * fib + .13 * (w - .5) + .14 * worn + .05; tint = 1 - (.14 * (1 - r) ** 2)[:, None] * A([0, .5, 1.])
        elif m in ('steel', 'gold'):
            br = noise(P * [1, .07, 1], 330) - .5; e, c, d = cells(P, .046); sc = np.zeros(s.n)
            for i, R in enumerate(([[.7, .7, 0], [-.7, .7, 0], [0, 0, 1.]], [[.9, -.43, 0], [.43, .9, 0], [0, 0, 1.]])): sc = np.maximum(sc, sst(.010, .003, np.abs(noise(P @ A(R) * [80, 5, 80] + 11 * i, 1.) - .5)) * sst(.50, .60, noise(P + 4 * i, 19)))
            dirt = sst(.75, .25, ao) * .6 + sst(-.15, -.7, cv); dirt = np.clip(dirt * (.5 + noise(P, 60)), 0, 1); a = 1. if m == 'steel' else .75
            k = a * (.10 * br + .085 * (.42 - d) * sst(0, .25, e) + .20 * sc + .11 * blot) + .16 * worn - .15 * dirt; tint = 1 - (.42 * dirt)[:, None] * (A([.05, .30, .55]) if m == 'steel' else A([.10, .42, .55]))
        elif m == 'skin': k = .060 * (noise(P, 330) - .5) + .05 * blot; tint = 1 - (.16 * sst(.50, .80, noise(P + 2, 60)))[:, None] * A([0, .6, .55])
        elif m == 'marble':   # grey and honey veins, chisel marks, and a few cracks
            Q = P + .05 * np.stack([noise(P + i, 12) - .5 for i in (0, 5, 9)], 1) * 2; vn = sst(.045, .004, np.abs(noise(Q, 9) - .5)) * sst(.35, .6, noise(P + 3, 7)); fn = sst(.030, .004, np.abs(noise(Q + 7, 21) - .5)) * sst(.45, .65, noise(P + 8, 10)); chis = noise(P * [1, .3, 1], 130) - .5; crack = sst(.010, .002, np.abs(noise(Q + 13, 15) - .5)) * sst(.55, .68, noise(P + 11, 8))
            k = -.13 * vn - .07 * fn + .07 * chis + .12 * blot + .16 * worn - .34 * crack; tint = 1 - (.30 * fn + .12 * vn)[:, None] * A([.1, .35, .8])
        elif m == 'sandstone':   # laid down in beds, pitted by the wind, chipped along the edges
            bed = noise(P * [.25, 1, .25], 26) - .5; e, c, d = cells(P, .055); pit = sst(.20, .05, d) * (c > .72); k = .13 * bed + .10 * (noise(P, 210) - .5) + .14 * blot + .20 * worn - .16 * pit; tint = 1 - (.22 * sst(.52, .78, noise(P * [.4, 1, .4] + 6, 17)))[:, None] * A([.05, .30, .55])
        elif m == 'granite':   # polished, with flecks of mica
            e, c, d = cells(P, .013); k = .05 * blot + .10 * worn + .20 * (c > .93) * sst(.45, .2, d) - .06 * (c < .25); tint = 1 - (.10 * (c > .5))[:, None] * A([.3, .2, -.1])
        elif m == 'hide': k = .10 * (noise(P * [1, .25, 1], 160) - .5) + .10 * blot + .10 * worn
        elif m == 'bone': k = -.15 * sst(.05, .01, np.abs(noise(P * [1, .10, 1], 75) - .5)) + .13 * (noise(P, 190) - .5) + .15 * blot
        elif m == 'leaf': k = .10 * (noise(P, 130) - .5) + .12 * blot; tint = 1 - (.30 * sst(.62, .80, noise(P + 6, 48)))[:, None] * A([0, .15, .6])
        elif m == 'bark':   # long fissures between plates, and paler wood where it is rubbed
            fis = sst(.060, .010, np.abs(noise(P * [1, .20, 1], 44) - .5)); fine = noise(P * [1, .10, 1], 190) - .5; k = -.20 * fis + .13 * fine + .16 * blot + .20 * worn; tint = 1 - (.22 * sst(.55, .78, noise(P + 4, 15)))[:, None] * A([.55, .05, .30])
        elif m == 'moss':   # small cushions, some gone yellow
            e, c, d = cells(P + .003 * (noise(P, 90) - .5)[:, None], .0125); k = .15 * (.45 - d) + .10 * (c - .5) + .12 * (noise(P, 240) - .5) + .16 * blot + .08 * worn; tint = 1 - (.30 * sst(.52, .78, noise(P + 6, 17)))[:, None] * A([-.25, .05, .75])
        elif m == 'straw': k = .16 * (noise(P * [1, .07, 1], 330) - .5) + .13 * blot + .10 * worn; tint = 1 - (.22 * sst(.58, .80, noise(P + 6, 21)))[:, None] * A([.25, .05, .30])
        elif m == 'burlap':   # a coarse open weave, with a thick thread here and there
            a, b = np.sin(2 * pi * u / .0155 + noise(P, 26)), np.sin(2 * pi * v / .0155 + noise(P + 3, 26)); k = .095 * np.where(a * b > 0, a, b) + .10 * (noise(P * [1, .10, 1], 120) - .5) + .18 * blot + .10 * worn; tint = 1 - (.24 * sst(.55, .75, noise(P + 4, 10)))[:, None] * A([.2, .35, .6])
        elif m == 'rust':   # pitted iron, bare and bright where it is rubbed, orange where it is not
            e, c, d = cells(P, .020); pit = sst(.30, .12, d) * (c > .55); r = sst(.40, .66, noise(P, 17) + .35 * (noise(P, 70) - .5)) * (1 - .8 * worn); k = -.12 * pit + .15 * (noise(P, 200) - .5) + .12 * blot + .24 * worn - .05 * r; tint = 1 - (.55 * (1 - r))[:, None] * A([.42, .12, -.25])
        elif m == 'cap': k = .05 * (noise(P, 120) - .5) + .12 * blot
        elif m == 'feather': k = .06 * (noise(P, 240) - .5)
        elif m in ('hair', 'locks'): k = .05 * (noise(P * [1, .1, 1], 300) - .5)
        else: k = np.zeros(s.n)
        s.memo[m] = (k, tint); return s.memo[m]
    def code(s, m):
        "roughness, metal, unused: worn and polished spots shine more, dirt and cracks less"
        k, _ = s.marks(m); r, g = FEEL[m]; r = np.clip(r - (.9 if g else .5) * k * (r < .9), .16, 1); return np.stack([r, np.full(s.n, g), np.ones(s.n)], 1)
