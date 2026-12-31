"""Paints the ground of both halves of the map as tiles that repeat without a seam.  python scenery_ground.py ../scenery
Each picture holds the painted colour, and in its alpha how high the surface stands there, so the game can let grass creep between stones.
A tile covers about 900 game units. The light comes from the same side as the game's sun: the lower left."""
import sys, numpy as np, scipy.ndimage as ni
from scipy.spatial import cKDTree
from PIL import Image
from bake import ramp
N = 1024; yy, xx = np.mgrid[0:N, 0:N] / N
G = dict(
    turf=['1c2c28', '34482c', '516836', '708642', '92a452', 'b8c270', 'dcdc9c'], straw=['3a2c2c', '6a5236', '967a42', 'b89c54', 'd2bb70', 'e8d896', 'f8f0c4'],
    lime=['3a3850', '605c70', '8b8488', 'b0a89e', 'cdc5b4', 'e4dfce', 'f8f5e8'], dirt=['3c2a30', '64483e', '8e6c50', 'b08e68', 'c8a980', 'dcc49c', 'f0e0c0'],
    sand=['7a4630', 'a46a3c', 'c88e50', 'deac68', 'ecc584', 'f6dba4', 'fff0cc'], stone=['5a2e30', '86503a', 'b07a48', 'cc9a5e', 'e0b87c', 'f0d29e', 'fcecca'],
    marble=['484660', '77748a', 'a5a0a8', 'c8c2be', 'dedacf', 'efece2', 'fdfcf6'], bed=['1e3038', '3a4c4e', '5e6a62', '86897a', 'aea78c', 'ccc2a2', 'ece4c8'],
    packed=['6a3c2c', '905a38', 'b07c4a', 'c89860', 'd8ae76', 'e6c492', 'f4dcb4'])

def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def fbm(seed, f, rough=.55, stretch=(1, 1), warp=None):
    "soft noise from 0 to 1 that wraps round; f is how many blobs fit across"
    r = np.random.default_rng(seed); o = np.zeros((N, N)); a = 1.
    for k in range(5):
        fx, fy = max(1, int(f * 2 ** k * stretch[0])), max(1, int(f * 2 ** k * stretch[1]))
        if max(fx, fy) > N // 3: break
        g = r.random((fy, fx)); u, v = (xx, yy) if warp is None else (xx + warp[0], yy + warp[1])
        o += a * ni.map_coordinates(g, [(v * fy) % fy, (u * fx) % fx], order=3, mode='grid-wrap'); a *= rough
    o -= o.min(); o /= o.max(); s = np.sort(o.ravel()); return np.searchsorted(s, o.ravel()).reshape(N, N) / o.size
def cells(seed, n, warp=.0, relax=2, squash=1.):
    "irregular stones: distance to the joint, distance to the middle, and a number of its own for each"
    r = np.random.default_rng(seed); p = r.random((n, 2)); g = np.stack([xx.ravel(), yy.ravel()], 1)
    for _ in range(relax):
        q = r.random((40 * n, 2)); i = cKDTree(p, boxsize=1).query(q)[1]; d = (q - p[i] + .5) % 1 - .5; p = (p + np.stack([np.bincount(i, d[:, k], n) for k in (0, 1)], 1) / np.maximum(np.bincount(i, minlength=n), 1)[:, None]) % 1
    if warp: g = g + warp * np.stack([fbm(seed + 1, 9).ravel() - .5, fbm(seed + 2, 9).ravel() - .5], 1)
    g %= 1; d, i = cKDTree(p, boxsize=1).query(g, k=3); a = (p[i[:, 0]] - g + .5) % 1 - .5; best = np.full(len(g), 9.)
    for k in (1, 2):
        b = (p[i[:, k]] - g + .5) % 1 - .5; e = b - a; best = np.minimum(best, ((a + b) / 2 * e).sum(1) / np.maximum(np.linalg.norm(e, axis=1), 1e-9))
    own = r.random((n, 4)); return best.reshape(N, N), d[:, 0].reshape(N, N), own[i[:, 0]].reshape(N, N, 4), (-a).reshape(N, N, 2)
def blur(a, s): return ni.gaussian_filter(a, s, mode='wrap')
def light(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N / 2 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N / 2 * k; n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n @ np.array([-.44, .39, .81])
def tone(k, c): return ramp(np.clip(k, 0, 1).ravel(), G[c]).reshape(N, N, 3)
def mix(a, b, k): return a + (b - a) * k[..., None]
def strokes(seed, n, size, angle, spread):
    "short brush marks, all over: brightness of the top mark at each spot, and how far along it we are"
    r = np.random.default_rng(seed); out = np.zeros((N, N)); al = np.zeros((N, N)); w0, l0 = size
    for i in range(n):
        x, y = r.random(2) * N; a = angle + r.normal() * spread; l = l0 * r.uniform(.6, 1.4); w = w0 * r.uniform(.7, 1.3); m = int(l + 3); Y, X = np.mgrid[-m:m + 1, -m:m + 1]; c, s = np.cos(a), np.sin(a)
        u = (X * c + Y * s) / l; v = (-X * s + Y * c + .25 * l * u * u * r.choice([-1, 1])) / (w * np.clip(1 - np.maximum(u, -.6), .12, 1)); k = (np.abs(u) < 1) & (np.abs(v) < 1); yi, xi = (int(y) + Y[k]) % N, (int(x) + X[k]) % N; val = r.random(); out[yi, xi] = val - .25 * (v[k] > .2); al[yi, xi] = (u[k] + 1) / 2
    return out, al

def grass():
    m = fbm(1, 4); b, al = strokes(2, 15000, (3.4, 17), -np.pi / 2 + .25, .55); clump = fbm(3, 13)
    k = .33 + .17 * (m - .5) + .19 * (b - .4) + .17 * (al - .5) + .15 * (clump - .5); dry = sst(.62, .86, fbm(4, 5) * .8 + .2 * b); c = mix(tone(k, 'turf'), tone(k + .05, 'straw') * [.88, .94, .80], dry * .62)
    r = np.random.default_rng(5)      # tiny clover and daisies
    for col, n, s in (((.98, .96, .86), 34, 2.6), ((.93, .80, .34), 22, 2.4)):
        for _ in range(n):
            x, y = r.random(2) * N; Y, X = np.mgrid[-5:6, -5:6]; q = np.hypot(X, Y) < s; c[(int(y) + Y[q]) % N, (int(x) + X[q]) % N] = np.array(col) * r.uniform(.82, 1)
    return c, .35 + .35 * b + .2 * clump
def limestone():
    e, d, own, a = cells(11, 34, .05); crack = np.abs(fbm(12, 5) - .5); slope = (a * (own[..., :2] - .5)).sum(-1) * 5; edge = sst(.0, .016, e - .004 + .010 * (fbm(13, 40) - .5)); steps = np.floor((fbm(14, 6) + slope) * 5) / 5
    h = edge * (.55 + .25 * own[..., 2] + .5 * slope + .22 * steps) - .10 * sst(.012, .0, crack) * edge; L = light(blur(h, 1.8), .036); k = .27 + .46 * L + .10 * (own[..., 3] - .5) + .12 * (fbm(15, 24) - .5) - .20 * (1 - edge) + .10 * blur(h - blur(h, 9), 1); c = tone(k, 'lime')
    lich = sst(.80, .90, fbm(16, 11)) * edge; c = mix(c, tone(k - .02, 'straw') * [1.02, .92, .66], lich * .45); g, gh = grass(); c = mix(c, g * .86, sst(.013, .003, e) * .9); return c, np.clip(.25 + .75 * h, 0, 1)
def path_greek():
    e, d, own, a = cells(21, 150, .03); has = (own[..., 0] > .50) * 1.; size = .006 + .011 * own[..., 1]; s = sst(size, size + .006, e) * has; h = s * (.6 + .4 * own[..., 2] + 4 * (a * (own[..., 2:] - .5)).sum(-1)); base = fbm(22, 6); grit = fbm(23, 90, .8)
    b, al = strokes(24, 3500, (6, 26), .5, 1.2); k = .50 + .20 * (base - .5) + .08 * (grit - .5) + .09 * (b - .4); c = tone(k - .16 * blur(s, 5) * (1 - s), 'dirt'); L = light(blur(h, 1.4), .022); c = mix(c, tone(.20 + .56 * L + .14 * (own[..., 3] - .5) + .07 * (grit - .5), 'lime') * [.98, .95, .89], s * .84)
    peb, _, po, _ = cells(25, 1500, 0, 0); p = sst(.004, .007, peb) * (po[..., 0] > .86) * (1 - s); c = mix(c, tone(.45 + .35 * po[..., 1] + .2 * p, 'lime'), p * .75); return c, .25 + .2 * base + .5 * s
def sand():
    w = (fbm(31, 3) - .5, fbm(32, 3) - .5); ph = (yy * 26 + xx * 8 + 2.6 * w[0] + 1.2 * w[1]) % 1; rip = np.where(ph < .68, ph / .68, (1 - ph) / .32); rip = blur(rip, 1.6); keep = sst(.25, .75, fbm(33, 4)); h = rip * (.25 + .75 * keep); L = light(h, .0085)
    b, al = strokes(34, 2600, (9, 60), -.30, .16); grit = fbm(35, 120, .9); k = .14 + .60 * L + .10 * (fbm(36, 3) - .5) + .06 * (b - .4) + .06 * (grit - .5) + .07 * (rip - .5) * keep; c = tone(k, 'sand'); return c, .3 + .4 * h
def cracked():
    e, d, own, a = cells(41, 44, .045); edge = sst(.001, .013, e + .008 * (fbm(42, 44) - .5)); lay = (fbm(43, 4) + 1.2 * (a * (own[..., :2] - .5)).sum(-1)) * 7; band = np.abs(lay % 1 - .5) * 2; h = edge * (.5 + .3 * own[..., 2]) + .3 * np.floor(lay) / 7 * edge + .06 * band * edge
    L = light(blur(h, 1.3), .040); k = .20 + .52 * L + .10 * (own[..., 3] - .5) - .30 * (1 - edge) + .09 * (fbm(44, 30, stretch=(1, 3)) - .5) + .05 * (band - .5); c = tone(k, 'stone'); s, _ = sand(); drift = np.clip(sst(.012, .004, e) + sst(.66, .86, fbm(45, 4)), 0, 1); return mix(c, s * .96, drift * .92), np.clip(.2 + .7 * h, 0, 1) * (1 - drift) + .3 * drift
def path_desert():
    e, d, own, a = cells(51, 90, .02); has = (own[..., 0] > .52) * 1.; s = sst(.006, .013, e) * has; bury = sst(.30, .62, fbm(52, 5)); s = s * bury; h = s * (.6 + .4 * own[..., 2] + 3 * (a * (own[..., 2:] - .5)).sum(-1)); base = fbm(53, 5); grit = fbm(54, 100, .85); b, al = strokes(55, 3000, (7, 34), .5, 1.0)
    k = .47 + .18 * (base - .5) + .07 * (grit - .5) + .09 * (b - .4) - .14 * blur(s, 5) * (1 - s); c = tone(k, 'packed'); L = light(blur(h, 1.4), .022); c = mix(c, tone(.17 + .55 * L + .12 * (own[..., 3] - .5) + .06 * (grit - .5), 'stone'), s * .8); return c, .25 + .2 * base + .5 * s
def river_bed():
    "rounded pebbles of two sizes in fine silt"
    e, d, own, a = cells(81, 260, .02); e = np.minimum(e, (.024 + .014 * own[..., 1] - d) * .8); has = (own[..., 0] > .18) * 1.; s = sst(.003, .012, e) * has; dome = np.sqrt(np.clip(e / .03, 0, 1)) * has; e2, d2, o2, _ = cells(82, 1500, 0, 0); e2 = np.minimum(e2, .014 - d2); s2 = sst(.002, .006, e2) * (o2[..., 0] > .35) * (1 - s); dome = dome + .35 * np.sqrt(np.clip(e2 / .012, 0, 1)) * s2
    silt = sst(.52, .78, fbm(83, 4)); L = light(blur(dome, 1.6), .016); base = fbm(84, 5); k = .30 + .34 * (L - .5) + .12 * (base - .5); c = tone(k + .04, 'packed') * [.72, .84, .84]
    stone = tone(.20 + .52 * L + .26 * (own[..., 1] - .5) + .05 * (fbm(85, 60) - .5), 'bed'); warm = tone(.22 + .5 * L + .2 * (own[..., 1] - .5), 'stone'); stone = mix(stone, warm, (own[..., 2] > .80) * .45); c = mix(c, tone(.22 + .5 * L + .3 * (o2[..., 1] - .5), 'bed'), s2 * .8); c = mix(c, stone, s); return mix(c, tone(k + .10, 'packed') * [.78, .90, .88], silt * .45), .25 + .6 * np.clip(dome, 0, 1) * (1 - .5 * silt)
def water():
    "not a colour: red is the web of light on the bed, green is lacy foam, blue is ripples drawn out along the current"
    warp = (.05 * (fbm(91, 5) - .5), .05 * (fbm(92, 5) - .5)); e, _, _, _ = cells(93, 60, .06); web = np.exp(-(e / .011) ** 1.3); e2, _, o, _ = cells(94, 420, .03); lace = np.clip(np.exp(-(e2 / .0055) ** 2) + sst(.55, .85, fbm(95, 7)) * .5, 0, 1) * sst(.15, .6, fbm(96, 9)); rip = fbm(97, 9, .6, (.45, 2.6), warp)
    return np.stack([blur(web, 1.2), blur(lace, .8), rip], -1), np.ones((N, N))
def slabs(col, seed, n, jitter):
    "cut paving, laid in rows"
    row = np.floor(yy * n); v = yy * n - row; o = np.random.default_rng(seed).random((n, 4)); r = row.astype(int) % n; u = xx * n * .5 + o[r, 0]; cu = np.floor(u); fu = u - cu; cw = cu.astype(int) % max(1, n // 2); own = np.random.default_rng(seed + 1).random((n, n, 4))[r, cw]; e = np.minimum(np.minimum(v, 1 - v) / n, np.minimum(fu, 1 - fu) / n * 2); e = e + jitter * (fbm(seed + 2, 40) - .5)
    edge = sst(.0015, .0065, e); chip = sst(.88, .95, fbm(seed + 3, 9)); h = edge * (.6 + .3 * own[..., 0] + .25 * (fu - .5) * (own[..., 1] - .5) + .25 * (v - .5) * (own[..., 2] - .5)) - .2 * chip * edge; L = light(blur(h, 1.2), .026); vein = np.exp(-(np.abs(fbm(seed + 4, 5) - .5) / .012) ** 2)
    k = .24 + .50 * L + .15 * (own[..., 3] - .5) - .30 * (1 - edge) + .08 * (fbm(seed + 5, 18) - .5) - (.09 * vein if col == 'marble' else 0); return tone(k, col), .3 + .6 * h
if __name__ == '__main__':
    todo = dict(grass=grass, limestone=limestone, path_greek=path_greek, sand=sand, cracked=cracked, path_desert=path_desert, river_bed=river_bed, water=water, paving_greek=lambda: slabs('marble', 61, 8, .002), paving_desert=lambda: slabs('stone', 71, 8, .005))
    for n, f in todo.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        c, h = f(); im = np.concatenate([np.clip(c, 0, 1), np.clip(h, .02, 1)[..., None]], -1); Image.fromarray((im * 255 + .5).astype(np.uint8)).save('%s/ground_%s.webp' % (sys.argv[1], n), quality=90, exact=True); print(n)
