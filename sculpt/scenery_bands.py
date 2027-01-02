"""Paints what is laid into the floor of the two bases.  python scenery_bands.py ../scenery [names]
bands_greek and bands_desert: eight strips one above the other, each repeating from left to right. The last four make two strips twice as wide. shaders/ground.gdshader
bends them round the throne and runs them along the avenue and the ways to the gates. pool_greek and pool_desert: the bottom of the spring heroes return to.
As with the other ground tiles, alpha says how high the surface stands."""
import sys, numpy as np, scipy.ndimage as ni
from scipy.spatial import cKDTree
from PIL import Image
import scenery_ground as sg
from scenery_ground import N, G, sst, fbm, blur, light, tone, mix, cells
import towers
from shrines import star5
pi = np.pi
def meander(u, v): return towers.meander(u.ravel(), np.broadcast_to(v, u.shape).ravel()).reshape(u.shape)
G.update(red=['3c1420', '641c24', '8c2c2c', 'ae4636', 'c86a50', 'dc947a', 'f0c4ae'], blue=['101c3c', '1a2e5c', '26487e', '38689e', '5c8cba', '90b2d2', 'cadcea'], green=['12302c', '1e4a3a', '34684a', '548860', '7ea67e', 'aac4a2', 'd8e4cc'],
         gold=['4a2818', '7a4a1c', 'aa7424', 'd09c38', 'e8c05c', 'f6dc90', 'fff4cc'], aqua=['0c3444', '145062', '207484', '3a9aa0', '68bcb6', 'a0d8cc', 'dcf2e6'], lapis=['0c1438', '141f56', '1c3078', '2a489a', '4a6cb8', '809cd4', 'c4d2ee'])

class Strip:
    "one band. X runs along it and V from -1 to 1 across it, in the same measure"
    def __init__(s, row, rows, base, off=0.):
        h = 128 * rows; s.y = slice(row * 128, (row + rows) * 128); s.L = 2 * N / h; y, x = np.mgrid[0:h, 0:N]; s.X = (x + .5) / N * s.L; s.V = (y + .5) / h * 2 - 1; s.px = 2 / h; s.ops = [(None, base, off, 0.)]; edge = 1 - 9 * s.px; s.lay(edge - np.abs(s.V), 'marble' if base not in EAST else 'stone', .02)
    def lay(s, sd, col, off=0., rise=.35): s.ops.append((sd, col, off, rise)); return s
    def near(s, pts, size=0.):
        "how far from a drawn line, which repeats with the strip"
        p = np.asarray(pts, float); t = cKDTree(np.concatenate([p + [k * s.L, 0] for k in (-1, 0, 1)])); return t.query(np.stack([s.X.ravel(), s.V.ravel()], 1))[0].reshape(s.X.shape) - size
    def every(s, n, off=0.): "the middle of each of n repeats: across it, and which"; w = s.L / n; q = s.X / w + off; return ((q % 1) - .5) * w, np.floor(q).astype(int) % n
EAST = ('stone', 'lapis', 'sand')
def ell(x, y, cx, cy, a, b, turn=0.):
    c, s = np.cos(turn), np.sin(turn); u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c; return (np.hypot(u / a, v / b) - 1) * min(a, b)
def petal(x, y, cx, cy, turn, l, w, tip=.72):
    "from its foot at cx, cy outward; turn 0 points up (-V)"
    c, s = np.cos(turn), np.sin(turn); u, v = (x - cx) * c + (y - cy) * s, (x - cx) * s - (y - cy) * c; t = np.clip(v / l, 0, 1); return np.maximum(np.abs(u) - w * np.sin(pi * np.clip(t, .0, 1) ** tip) ** .8, np.maximum(-v, v - l)) * .8
def line(*ps, n=60): "a smooth line through its corners"; p = np.array(ps, float); t = np.linspace(0, len(p) - 1, n * (len(p) - 1)); return np.stack([ni.gaussian_filter1d(np.interp(t, range(len(p)), p[:, k]), n * .22, mode='nearest') for k in (0, 1)], 1)
def many(pts, step, n): return np.concatenate([np.asarray(pts) + [k * step, 0] for k in range(n)])

def greek():
    o = []
    s = Strip(0, 1, 'red'); s.lay((meander(s.X / s.L * 6, (s.V * .5 / .80 + .5)) - .118) * 1.55, 'marble', .05); s.lay(.80 - np.abs(s.V) , 'marble', .05, .0); o.append(s)
    s = Strip(1, 1, 'blue'); t = np.linspace(0, 1, 150); a = pi - 2 * pi * 1.35 * (1 - t); r = .10 + .48 * t; sp = np.stack([.22 + r * np.cos(a), .02 - r * np.sin(a) * 1.0], 1); tail = line(sp[-1], (-.46, .34), (-.80, .62), (-1.3, .70)); w = np.concatenate([sp, tail]); s.lay(s.near(many(w + [1, 0], 2, 8), .105), 'marble', .07); s.lay(.60 - s.V, 'marble', .05); o.append(s)
    s = Strip(2, 1, 'marble', .02); st = s.near(np.stack([np.linspace(0, 16, 900), .10 * np.sin(np.linspace(0, 16, 900) * 2 * pi / 4)], 1), .035); s.lay(st, 'straw', -.12); mid = .10 * np.sin(s.X * 2 * pi / 4)
    for k in (-1, 1):
        for off in (0., .5): x, i = s.every(12, off + .25 * (k > 0)); d = petal(s.V * -k + mid * k, x, 0, -.36, pi + .0, .01, .01) * 0 + 9; c_, s_ = np.cos(.62), np.sin(.62); u = (x + .34) * c_ + (s.V - mid) * k * s_; v = -(x + .34) * s_ + (s.V - mid) * k * c_; q = np.clip(u / .92, 0, 1); d = np.maximum(np.abs(v) - .185 * np.sin(pi * q ** .8), np.maximum(-u, u - .92)) * .85; s.lay(d, 'green', .05 * k + .10 * (off > 0)); s.lay(np.maximum(np.abs(v) - .018, d + .05), 'green', -.25, 0.)
    x, i = s.every(12, .1); s.lay(np.minimum(ell(x, s.V, -.10, .30, .085, .085), ell(x, s.V, .55, -.34, .085, .085)), 'red', .05); o.append(s)
    s = Strip(3, 1, 'blue', -.06); A_, w = .44, 2 * pi / (16 / 6); f = [s.V - A_ * np.sin(s.X * w), s.V + A_ * np.sin(s.X * w)]; g = np.sqrt(1 + (A_ * w * np.cos(s.X * w)) ** 2); over = np.floor(s.X / (16 / 12) + .5).astype(int) % 2
    x, i = s.every(6); s.lay(np.minimum(ell(x, s.V, 0 - .667, 0, .10, .10), ell(x, s.V, .667, 0, .10, .10)), 'gold', .05)
    for turn in (0, 1):
        for j in (0, 1):
            on = np.where((over == j) == bool(turn), -9., 9.); d = np.abs(f[j]) / g; s.lay(np.maximum(d - .255, on), 'marble', .03); s.lay(np.maximum(d - .175, on), ('red', 'green')[j], .06, .1); s.lay(np.maximum(d - .07, on), 'gold' if j else 'marble', .08, .1)
    o.append(s)
    s = Strip(4, 2, 'marble', .03); x, i = s.every(4)   # palmettes, and a lotus between each two
    for k in range(9): a = (k - 4) * .335; s.lay(petal(x, s.V, .07 * (k - 4), .44, a, 1.10 - .055 * abs(k - 4) ** 1.4, .085), ('red', 'gold', 'blue')[(k % 2) * 1 if k != 4 else 2] if k % 2 == 0 or k == 4 else 'gold', .04)
    s.lay(ell(x, s.V, 0, .50, .24, .16), 'red', .02); s.lay(ell(x, s.V, 0, .50, .11, .08), 'gold', .1)
    x, i = s.every(4, .5)
    for a, l in ((-.62, .80), (.62, .80), (-.34, .92), (.34, .92), (0, 1.0)): s.lay(petal(x, s.V, .05 * np.sign(a), .40, a * .55, l, .10, .62), 'blue' if abs(a) != .34 else 'aqua', .10 * (a == 0) + .03)
    s.lay(ell(x, s.V, 0, .46, .12, .12), 'gold', .05)
    v = np.concatenate([line((-1, .52), (-.72, .74), (-.38, .70), (-.14, .50)), line((1, .52), (.72, .74), (.38, .70), (.14, .50))]); s.lay(s.near(many(v + [2, 0], 2, 4), .035), 'gold', .0); o.append(s)
    s = Strip(6, 2, 'lime', .08); x, i = s.every(4)   # squares of coloured marble set corner to corner
    s.lay(np.maximum(np.abs(x), np.abs(s.V)) - .88, 'marble', .04); d = np.abs(x) + np.abs(s.V); s.lay(d * .7 - .60, 'red', .00); s.lay(d * .7 - .60, 'green', .0) if 0 else None
    s.lay(np.where(i % 2 == 0, d * .7 - .60, 9.), 'green', .02, 0.); r = np.hypot(x, s.V); s.lay(r - .46, 'marble', .05); s.lay(r - .36, 'gold', .0, .1)
    a = np.arctan2(x, s.V); s.lay(np.maximum(r - .34, np.abs(((a / (2 * pi) * 8) % 1) - .5) * .30 - .085), 'marble', .1, .1); cx, cy = np.abs(x) - .70, np.abs(s.V) - .70; s.lay(np.hypot(cx, cy) - .11, 'blue', .04); o.append(s); return o

def desert():
    o = []
    s = Strip(0, 1, 'stone', .12); tri = np.abs(((s.X * 1.5) % 1) - .5) * 4 - 1
    for k, c in zip((-.56, -.28, 0, .28, .56), ('lapis', 'aqua', 'lapis', 'aqua', 'lapis')): s.lay(np.abs(s.V - k - .10 * tri) * .72 - .062, c, .06, .2)
    o.append(s)
    s = Strip(1, 1, 'stone', .10); q = s.X % 4; cuts = [0, .12, .88, 1.0, 1.12, 1.88, 2.0, 2.12, 2.88, 3.0, 3.12, 3.88, 4.0]
    for a, c in zip((.12, 1.12, 2.12, 3.12), ('lapis', 'red', 'aqua', 'gold')): s.lay(np.maximum(np.abs(q - a - .38) - .36, np.abs(s.V) - .74), c, .02); s.lay(np.maximum(np.abs(q - a - .38) - .05, np.abs(s.V) - .74), 'stone', .22, .1)
    o.append(s)
    s = Strip(2, 1, 'stone', .14); x, i = s.every(8); v = np.stack([np.linspace(0, 16, 1600), .62 + .16 * np.cos(np.linspace(0, 16, 1600) * 2 * pi)], 1); s.lay(s.near(v, .05), 'green', .0)
    for a, l, c in ((-.95, .82, 'green'), (.95, .82, 'green'), (-.52, 1.05, 'lapis'), (.52, 1.05, 'lapis'), (0, 1.22, 'aqua')): s.lay(petal(x, s.V, 0, .48, a, l, .15, .62), c, .06)
    x, i = s.every(8, .5); s.lay(petal(x, s.V, 0, .52, 0, .95, .20, .5), 'red', .04); s.lay(petal(x, s.V, 0, .52, 0, .60, .10, .5), 'gold', .04, .1); o.append(s)
    s = Strip(3, 1, 'lapis', -.04); x, i = s.every(12); s.lay(star5(x.ravel() * .5, -s.V.ravel() * .5, .31).reshape(x.shape) * 2, 'gold', .12); o.append(s)
    s = Strip(4, 2, 'stone', .13); x, i = s.every(4)   # open lotuses, and heads of papyrus between them
    s.lay(s.near(np.stack([np.linspace(0, 8, 900), .74 + 0 * np.linspace(0, 8, 900)], 1), .05), 'green', .02); s.lay(np.maximum(np.abs(x) - .05, np.abs(s.V - .5) - .25), 'green', .02)
    for a, l, c in ((-1.12, .74, 'green'), (1.12, .74, 'green'), (-.78, .92, 'lapis'), (.78, .92, 'lapis'), (-.40, 1.04, 'aqua'), (.40, 1.04, 'aqua'), (0, 1.14, 'lapis')): s.lay(petal(x, s.V, 0, .42, a, l, .125, .62), c, .05)
    s.lay(ell(x, s.V, 0, .42, .17, .11), 'red', .04); x, i = s.every(4, .5); s.lay(np.maximum(np.abs(x) - .045, np.abs(s.V - .42) - .33), 'green', .02); fan = np.maximum(np.maximum(-.58 - s.V, s.V - .16), np.abs(x) - (.07 + .36 * np.clip((.16 - s.V) / .74, 0, 1) ** 1.5)); s.lay(fan, 'green', .08); s.lay(np.maximum(fan + .03, np.abs(((np.arctan2(x, .55 - s.V) * 9) % 1) - .5) * .12 - .022), 'gold', .1, .1); s.lay(np.maximum(np.abs(s.V + .60) - .055, np.abs(x) - .45), 'red', .05); o.append(s)
    s = Strip(6, 2, 'sand', .0); x, i = s.every(4)   # rosettes in checked squares, as on the ceilings of Theban tombs
    sq = np.maximum(np.abs(x), np.abs(s.V)); s.lay(sq - .90, 'stone', .16); ck = (np.floor((x + 1) * 7.9) + np.floor((s.V + 1) * 7.9)) % 2; s.lay(np.where((sq < .87) & (sq > .74) & (ck > .5), -.02, 9.), 'red', .05, 0.); s.lay(sq - .74, 'stone', .18, .1); r = np.hypot(x, s.V); a = np.arctan2(x, s.V)
    s.lay(np.where(i % 2 == 0, r - .66, 9.), 'lapis', .02); s.lay(np.where(i % 2 == 1, r - .66, 9.), 'red', .0); w = np.abs(((a / (2 * pi) * 12) % 1) - .5) * 2; s.lay(np.maximum(r - .58 + .10 * w ** 2, np.maximum(.20 - r, (w - .74) * r * .26)), 'stone', .26, .2); s.lay(r - .17, 'gold', .08); o.append(s); return o

def atlas(strips, seed):
    H = np.zeros((N, N)); D = np.zeros((N, N)); own = fbm(seed, 14)
    for s in strips:
        h = H[s.y]; d = D[s.y]
        for sd, col, off, rise in s.ops[1:]: e = sd / s.px; m = sst(1.2, -1.2, e); h[:] = h * (1 - .5 * m * (rise > 0)) + rise * m; d[:] = np.maximum(d * (1 - m * .8), np.exp(-(e / 1.7) ** 2))
    wear = sst(.80, .93, fbm(seed + 1, 8)); h = H + .20 * (fbm(seed + 2, 10) - .5) - .30 * D - .25 * wear; L = light(blur(h, 1.1), .016); k = .26 + .44 * L - .16 * D + .10 * (own - .5) + .06 * (fbm(seed + 3, 40) - .5); c = np.zeros((N, N, 3))
    for s in strips:
        q = None
        for sd, col, off, rise in s.ops: t = ramp_(k[s.y] + off, col); q = t if sd is None else mix(q, t, sst(1., -1., sd / s.px))
        c[s.y] = q
    pale = 'lime' if seed < 50 else 'stone'; c = mix(c, ramp_(k - .02, pale), .30 * sst(.45, .75, fbm(seed + 4, 22)) + .55 * wear); return c, np.clip(.55 + .30 * H - .35 * D - .30 * wear, 0, 1)
def ramp_(k, c): return sg.ramp(np.clip(k, 0, 1).ravel(), G[c]).reshape(k.shape + (3,))

# ---------------------------------------------------------------- the bottom of the springs
def disc(): x, y = (sg.xx - .5) * 2, (sg.yy - .5) * 2; return x, y, np.hypot(x, y), np.arctan2(x, y)
def tiled(seed, ops, grout):
    "a mosaic of small stones. Large shapes keep a clean edge, as where the stones along it were cut to fit"
    e, d, own, a = cells(seed, 9000, 0., 2); k = .46 + .22 * (own[..., 0] - .5) + .05 * (fbm(seed + 1, 6) - .5); c = None
    for sd, col, off in ops: t = ramp_(k + off, col); c = t if sd is None else mix(c, t, sst(.0022, -.0022, sd))
    g = sst(.0026, .0008, e); return mix(c, np.array(grout, float), g * .50), np.clip(.5 + .2 * own[..., 1] - .3 * g, 0, 1)
def pool_greek():   # the snake of Asclepius, coiled on the bottom of his spring
    x, y, r, a = disc(); u = a / (2 * pi); ops = [(None, 'aqua', .04), (np.abs(r - .905) - .075, 'marble', .10), ((meander(u * 22 % 1, (r - .835) / .14) - .13), 'blue', .02)]; ops[2] = (np.maximum(ops[2][0], np.abs(r - .905) - .068), 'blue', .02); ops += [(np.abs(r - .80) - .016, 'red', .05), (np.abs(r - .76) - .012, 'gold', .05)]
    for n_, R_ in ((22, .68),):   # a laurel wreath
        for k in (-1, 1): q = ((u * n_ + .25 * k) % 1 - .5) * 2 * pi * R_ / n_; c_, s_ = np.cos(.6), np.sin(.6); p, v = (q + .06) * c_ + (r - R_) * k * s_, -(q + .06) * s_ + (r - R_) * k * c_; leaf = np.maximum(np.abs(v) - .030 * np.sin(pi * np.clip(p / .14, 0, 1)), np.maximum(-p, p - .14)); ops += [(leaf - .006, 'blue', -.20), (leaf, 'green', .22 + .08 * k)]
    t = np.linspace(0, 1, 2600); th = .6 + 2 * pi * 2.55 * (1 - t); R = .56 * (1 - .80 * t) + .018 * np.sin(t * 46); P = np.stack([R * np.sin(th), R * np.cos(th)], 1); P = P[: int(2600 * .97)]; w = np.interp(np.linspace(0, 1, len(P)), [0, .12, .55, .93, .96, 1], [.006, .026, .046, .040, .055, .050]); d, i = cKDTree(P).query(np.stack([x.ravel(), y.ravel()], 1)); d = d.reshape(N, N); i = i.reshape(N, N); body = d - w[i]
    ops += [(body - .014, 'blue', -.20), (body, 'gold', .10), (np.where((i // 46) % 2 == 0, np.maximum(body + .010, d - w[i] * .62), 9.), 'green', .0), (np.maximum(body + .012, d - w[i] * .22), 'marble', .08)]; hx, hy = P[-1]; dr = P[-1] - P[-40]; dr /= np.linalg.norm(dr); q, v = (x - hx) * dr[0] + (y - hy) * dr[1], -(x - hx) * dr[1] + (y - hy) * dr[0]
    ops += [(ell(q, v, .01, 0, .085, .060), 'blue', -.20), (ell(q, v, .01, 0, .072, .048), 'gold', .12), (ell(q, np.abs(v), .018, .026, .012, .012), 'blue', -.2), (np.maximum(np.abs(np.abs(v) - .5 * np.clip(q - .12, 0, 1)) - .006, np.maximum(.07 - q, q - .155)), 'red', .0)]; return tiled(21, ops, (.10, .24, .28))
def pool_desert():   # a garden pond as the tombs at Thebes show it: fish and lotus round the sign of life
    x, y, r, a = disc(); u = a / (2 * pi); tri = np.abs(((y * 11) % 1) - .5) * 0; z = np.abs(((x * 10) % 1) - .5) * .05; ops = [(None, 'aqua', .0), (np.abs(((y + z) * 13 % 1) - .5) / 13 - .006, 'lapis', .0)]
    b = np.floor(u * 64) % 4; f = np.abs((u * 64) % 1 - .5); rim = np.abs(r - .915) - .060; ops += [(np.abs(r - .915) - .085, 'stone', .22)] + [(np.where(b == k, np.maximum(rim, (f - .40) * .09), 9.), c, .02) for k, c in enumerate(('lapis', 'red', 'aqua', 'gold'))] + [(np.abs(r - .80) - .012, 'gold', .08)]
    q, i = ((u * 8) % 1 - .5) * 2 * pi / 8, np.floor(u * 8).astype(int) % 2; X, Y = np.sin(q) * r, np.cos(q) * r - .60
    for a_, l in ((-1.0, .17), (1.0, .17), (-.52, .21), (.52, .21), (0, .23)): ops.append((np.where(i == 0, petal(X, Y, 0, .085, a_, l, .036, .62), 9.), 'lapis' if a_ else 'marble', .10))
    fx = X + .01; body = ell(fx, Y, .02, 0, .115, .062); tail = np.maximum(np.abs(Y) - .060 * np.clip((-.07 - fx) / .07, 0, 1) - .004, np.maximum(-.155 - fx, fx + .06)); fin = np.maximum(np.maximum(.02 - np.abs(Y), np.abs(Y) - .085), np.abs(fx - .01 - (np.abs(Y) - .05) * -.6) - .035); fish = np.minimum(np.minimum(body, tail), fin)
    ops += [(np.where(i == 1, fish - .012, 9.), 'lapis', -.15), (np.where(i == 1, fish, 9.), 'gold', .08), (np.where(i == 1, np.maximum(body + .012, np.abs(fx - .065 - Y * Y * 4) - .008), 9.), 'red', .05), (np.where(i == 1, ell(fx, Y, .095, -.016, .011, .011), 9.), 'lapis', -.2), (np.where(i == 1, np.maximum(body + .01, .012 - Y), 9.), 'marble', .06)]
    disc_ = r - .395; ops += [(np.abs(r - .40) - .020, 'stone', .22), (disc_ + .02, 'lapis', .0), (np.maximum(disc_ + .05, star5((((u * 20) % 1 - .5) * 2 * pi * .32 / 20).ravel(), (r - .325).ravel(), .030).reshape(N, N)), 'gold', .12)]
    ank = np.minimum(np.minimum(np.maximum(ell(x, y, 0, -.115, .095, .130), -ell(x, y, 0, -.105, .048, .078)), np.maximum(np.abs(x) - .030 - .02 * np.clip((y - .05) / .2, 0, 1), np.abs(y - .13) - .125)), np.maximum(np.abs(y - .035) - .028 - .015 * np.abs(x) / .15, np.abs(x) - .155)); ops += [(ank - .014, 'marble', .1), (ank, 'gold', .10)]; return tiled(31, ops, (.10, .16, .26))
if __name__ == '__main__':
    todo = dict(bands_greek=lambda: atlas(greek(), 11), bands_desert=lambda: atlas(desert(), 61), pool_greek=pool_greek, pool_desert=pool_desert)
    for n, f in todo.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        c, h = f(); im = np.concatenate([np.clip(c, 0, 1), np.clip(h, .02, 1)[..., None]], -1); im = Image.fromarray((im * 255 + .5).astype(np.uint8)); im.save('%s/ground_%s.webp' % (sys.argv[1], n), quality=90, exact=True); print(n)
