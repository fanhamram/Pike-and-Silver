"""The ship of Isis, which the river brings with an offering for whoever takes it. It is two pieces, so that the game can color the sail after what the ship carries.
python isis_ship.py hull|sail out.pkl [final], then python rig.py out.pkl ../models/isis_ship.glb (or isis_sail.glb)

Every spring, in Greek and in Egyptian ports alike, the priests of Isis launched a small ship without a crew. Apuleius watched them do it (Metamorphoses 11.16): a ship painted all over in
the Egyptian way, a tall round mast of pine, a bright sail with a prayer written on it in gold, a stern that curved up into the neck of a goose covered in gold leaf, and a hull of
polished citron wood. Everyone brought winnowing baskets full of spices and gifts to lay on it. Lucian adds the goddess's sign on both sides of the bow. Its front is +Z."""
from common import *
from common import RAMPS, NOW
import masonry as M
from masonry import gild, sign, written, shade, feeling
from surface import MATERIAL
S = dict(hand=1., head=1., leg=1., wide=1., tris=1.)
RAMPS['citron'] = ['2a0f16', '5c2620', '94492a', 'c4733a', 'e09c56', 'f4c888', 'ffeccb']; RAMPS['pine'] = ['2a1618', '5a3226', '8c5a38', 'b88450', 'd8ac74', 'f0d2a0', 'fff0d4']
RAMPS['rose'] = ['3a0620', '7c1038', 'b8224e', 'e04a68', 'f47e8c', 'fcb4b4', 'ffe4de']; RAMPS['linen'] = ['5c5664', '8e8894', 'bab4b8', 'dcd6d2', 'f0ebe2', 'faf7f0', 'ffffff']; RAMPS['fig'] = ['120618', '2a1034', '4a1e54', '723678', '9c5a9c', 'c890c4', 'f0d0ec']
RAMPS['flame'] = ['c83808', 'f06810', 'ff9420', 'ffbc3c', 'ffdc70', 'fff2b0', 'ffffea']; MATERIAL.update(citron='wood', pine='wood', rose='leaf', linen='linen', fig='none', flame='none')
L = 1.62; MAST = .12; YARD = 2.10
lie = dict(grain=lambda P: np.stack([P[:, 1], P[:, 2], P[:, 0]], 1))    # its planks lie along it
def U(z): return np.clip(np.abs(z) / L, 0, 1)
def beam(z): return .44 * np.maximum(1 - U(z) ** 2.5, 0) ** .72
def keel(z): return -.02 + .50 * U(z) ** 3.0
def rail(z): return .50 + .36 * U(z) ** 2.5
def deck(z): return rail(z) - .12
def up_(P): return (P[:, 1] - keel(P[:, 2])) / (rail(P[:, 2]) - keel(P[:, 2]))      # 0 at the keel, 1 at the rail
def wide(P): return beam(P[:, 2]) * np.clip(up_(P), 1e-4, 1.1) ** .42

def hull():
    K = kit(S, lambda J, HC: []); add, value, metal = K.add, K.value, K.metal; W = K.Wt(Root=1); gold = gild('gilt', .04)
    def wood(t, i=0., gap=None, col='citron', k0=0.):
        h = np.sin(i * 12.9898 + 4.1) * 43758.5; h = h - np.floor(h); c = tone(value(t) + k0 + .10 * (h - .5) + .06, col); return c if gap is None else shade(c, .55 * np.exp(-(gap / .008) ** 2))
    # ------------------------------------------------------------ the hull: planks, two thick rails along it, and the deck
    def body(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; s = up_(P); w = wide(P) + .020 * np.exp(-((s - .66) / .035) ** 2) + .026 * np.exp(-((s - .985) / .045) ** 2) - .006 * np.exp(-(((s * 7.5) % 1 - .5) / .09) ** 2) * (s < .62)
        d = np.maximum((x - w) * .78, np.maximum(y - rail(z), (keel(z) - y) * .8)); d = np.maximum(d, np.abs(z) - L)
        return smax(d, -np.maximum(np.maximum(x - wide(P) + .045, deck(z) - y), np.abs(z) - 1.36), .012)
    def bodyp(t):
        P = t['P']; x, y, z = P[:, 0], P[:, 1], P[:, 2]; s = up_(P); out = np.abs(x) > wide(P) - .030; k = value(t) + .05; i = np.floor(s * 7.5); c = wood(t, i, (np.abs((s * 7.5) % 1 - .5) < .5) * np.abs((s * 7.5) % 1 - .5) * .07)
        band = out * sst(.70, .712, s) * sst(.945, .933, s); c = dark(mix(c, tone(k - .03, 'bluepaint'), band), band)
        ht = rail(z) - keel(z); c = written(t, c, k + .12, band * (np.abs(z) < 1.02), z + 2.0, (s - .712) * ht, .135, .221 * ht.mean(), .112, 3, 'gilt')
        for b in (.655, .985): g = out * sst(.050, .040, np.abs(s - b)); c = dark(mix(c, gold(t), g), g)
        c = mix(c, tone(k - .02, 'redpaint'), out * sst(.34, .325, s))
        e = sign((z - 1.17) / .135 * -np.sign(x) * -1, (y - rail(z) + .15) / .135, np.full(len(z), 1)); e = np.where(np.abs(z - 1.17) < .15, e, 9.); m = out * sst(.22, .16, e); c = mix(c, tone(k + .16, 'linen'), m * .95); c = mix(c, tone(.05 + 0 * k, 'bluepaint'), out * sst(.05, -.05, e))       # the eyes it finds its way with
        fl = (np.abs(x) < wide(P) - .042) * (y < deck(z) + .03); j = np.floor(x / .085 + .5); c = np.where((fl > 0)[:, None], wood(t, j + 30, (.5 - np.abs(x / .085 + .5 - j - .5)) * .085, 'pine', .02), c); return c
    add('hull', body, (-.52, -.06, -L), (.52, .90, L), 3600, W, bodyp, h=.0105, stuff=lie, res=1.15)
    # ------------------------------------------------------------ the stern: the neck and head of a goose in gold leaf
    N = curve([(0, .60, -1.50), (0, .95, -1.70), (0, 1.32, -1.69), (0, 1.58, -1.52), (0, 1.64, -1.33)], 18); HD = A([0, 1.625, -1.27])
    def goose(P):
        T, O, D = along(P, N); r = np.linalg.norm(O, axis=1); a = np.arctan2(O[:, 0], O @ A([0, 1., 0]) + O[:, 2]); d = r - prof(T, [(0, .115), (.35, .078), (.75, .054), (1, .058)]) - .004 * np.sin(T * 62) * sst(.95, .8, T)
        d = blend(.03, d, ell(P, HD + [0, .012, .0], (.062, .066, .095))); beak = smax(ell(P, HD + [0, -.018, .130], (.040, .026, .105)), -(np.abs(P[:, 1] - HD[1] + .020) - .0025), .003); return smin(d, beak, .012)
    def goosep(t):
        P = t['P']; c = gold(t); T, O, D = along(P, N); k = value(t); f = np.sin(T * 62 + 2.2 * np.cos(np.arctan2(O[:, 0], O[:, 2]) * 5)) * sst(.86, .7, T); c = shade(c, .30 * sst(.2, -.7, f)); b = P[:, 2] > HD[2] + .070; c = dark(mix(c, tone(k + .02, 'redpaint'), b * 1.), b * 1.)
        e = np.hypot(P[:, 1] - HD[1] - .022, P[:, 2] - HD[2] - .030); c = mix(c, tone(k + .2, 'linen'), sst(.026, .022, e)); return mix(c, A([.04, .03, .08]), sst(.016, .012, e))
    add('goose', goose, (-.15, .48, -1.86), (.15, 1.74, -1.00), 1300, W, goosep, h=.0085)
    # ------------------------------------------------------------ the bow, rolled outward at the top, with the goddess's sign on it
    B = curve([(0, .58, 1.50), (0, .86, 1.67), (0, 1.14, 1.70), (0, 1.33, 1.62), (0, 1.36, 1.49), (0, 1.27, 1.43), (0, 1.20, 1.50)], 26)
    def bow(P): T, O, D = along(P, B); return (np.hypot(np.abs(O[:, 0]) / prof(T, [(0, .9), (.5, 1.25), (1, 1.5)]), np.hypot(O[:, 1], O[:, 2])) - prof(T, [(0, .105), (.45, .062), (.8, .042), (1, .034)])) * .8
    add('bow', bow, (-.14, .46, 1.34), (.14, 1.44, 1.80), 760, W, lambda t: (lambda T, k: dark(mix(wood(t, 3.), gold(t), (T > .42) * 1.), (T > .42) * 1. + .5 * (np.abs(T - .42) < .01)))(along(t['P'], B)[0], value(t)), h=.0085)
    # ------------------------------------------------------------ a small shrine on the stern: a cornice, a round roof, and a lamp burning on it
    Z0 = -.93; Y0 = float(deck(A([Z0]))[0]); hw = .185
    def shrine(P):
        q = P - A([0, Y0, Z0]); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; hx = hw + .05 * np.exp(-((y - .46) / .035) ** 2) + .020 * np.exp(-((y - .39) / .012) ** 2); d = np.maximum(np.maximum(x - hx, np.abs(z) - hx * 1.05), np.maximum(-y - .02, y - .47)) * .85; r = smax(np.hypot(x, (y - .42) * 1.25) - .195, np.maximum(np.abs(z) - .215, .45 - y), .008)
        return smin(smax(d, -np.maximum(np.maximum(x - .105, np.abs(y - .185) - .165), .06 - z), .006), r, .006)
    def shrinep(t):
        q = t['P'] - A([0, Y0, Z0]); x, y, z = q[:, 0], q[:, 1], q[:, 2]; k = value(t) + .06; c = tone(k, 'linen'); g = sst(.40, .41, y) * (y < .48); roof = sst(.475, .482, y); side_ = np.where(np.abs(z) > np.abs(x) * 1.05 + .004, x, z); c = mix(c, tone(k - .05, 'redpaint'), (y < .05) * 1.)
        st = ((side_ / .042) % 1 < .5); c = mix(c, tone(k - .04, 'bluepaint'), g * st); c = mix(c, tone(k - .02, 'ochre'), g * (1 - st)); c = mix(c, tone(k - .03, 'bluepaint'), roof); c = mix(c, gold(t), roof * sst(.012, .008, np.abs(((z / .086) % 1 - .5) * .086))); ins = (z > .04) * (np.abs(x) < .107) * (y > .01) * (y < .36) * (z < .17)
        c = mix(c, tone(.45 + .5 * np.exp(-((y - .13) / .10) ** 2), 'flame'), ins * .85); glow(c, ins * .9); wr = (np.abs(x) > .125) * (z > .15) + (np.abs(x) > .17) * (np.abs(z) < .15); return written(t, c, k, wr * (y > .07) * (y < .36), side_ + 1., y - .07, .075, .095, .070, 2, 'bluepaint')
    add('shrine', shrine, (-.27, Y0 - .03, Z0 - .28), (.27, Y0 + .66, Z0 + .28), 620, W, shrinep, h=.0075, flat=False)
    LAMPS = [A([0, Y0 + .625, Z0]), A([0, 1.02, 1.20])]
    def lamp(P):
        d = np.full(len(P), 9.)
        for c in LAMPS: q = P - c; r = np.hypot(q[:, 0], q[:, 2]); y = q[:, 1]; d = np.minimum(d, smax(np.hypot(r, y * 1.1) - .092, np.maximum(y - .028, -(np.hypot(r, (y - .05) * 1.1) - .078)), .006)); d = np.minimum(d, cap(q, (0, -.04, 0), (0, -.10, 0), .028, .040))
        return np.minimum(d, cap(P, (0, .62, 1.20), (0, .96, 1.20), .030, .020))
    add('lamps', lamp, (-.11, .58, Z0 - .12), (.11, Y0 + .68, 1.32), 700, W, gild('brass', .05), h=.0085)
    def fire(P):
        d = np.full(len(P), 9.)
        for i, c in enumerate(LAMPS): q = P - c; y = q[:, 1]; r = np.hypot(q[:, 0] + .018 * np.sin(y * 26 + i), q[:, 2] + .014 * np.sin(y * 21 + 1 + i)); d = np.minimum(d, (r - prof(y, [(-.04, .03), (.02, .064), (.08, .050), (.15, .022), (.20, .002)])) * .7)
        return d
    add('fire', fire, (-.09, .96, Z0 - .09), (.09, Y0 + .84, 1.29), 420, W, lambda t: (lambda y: glow(tone(1.02 - 3.6 * np.clip(y, 0, .2) + .1 * noise(t['P'], 20), 'flame'), 1. + 0 * y))(np.where(t['P'][:, 2] > 0, t['P'][:, 1] - LAMPS[1][1], t['P'][:, 1] - LAMPS[0][1])), h=.0085)
    # ------------------------------------------------------------ the mast and its stays, and the two steering oars
    def mast(P): q = P - A([0, 0, MAST]); d = cap(P, (0, .34, MAST), (0, 2.50, MAST), .050, .030); d = np.minimum(d, smax(np.hypot(q[:, 0], q[:, 2]) - .085, np.abs(P[:, 1] - 2.27) - .035, .012)); return np.minimum(d, ell(P, (0, 2.55, MAST), (.048, .060, .048)))
    add('mast', mast, (-.10, .33, MAST - .10), (.10, 2.63, MAST + .10), 520, W, lambda t: mix(wood(t, 5., None, 'pine', .03), gold(t), np.maximum(sst(2.215, 2.225, t['P'][:, 1]), sst(.03, .02, np.abs(t['P'][:, 1] - 1.0)))), h=.0085, res=.9)
    ST = [((0, 2.24, MAST), (x * .36, .56, z)) for x in (-1, 1) for z in (-.42, .62)] + [((0, 2.26, MAST), (0, 1.02, 1.64)), ((0, 2.26, MAST), (0, 1.18, -1.62))]
    add('stays', lambda P: np.min([cap(P, a, b, .0125) for a, b in ST], 0), (-.40, .52, -1.66), (.40, 2.30, 1.68), 560, W, lambda t: tone(value(t) + .10 * np.sin(t['P'][:, 1] * 160), 'pine'), h=.0095, res=.6)
    OR = [(A([x * .40, 1.12, -1.02]), A([x * .60, .06, -1.50])) for x in (-1, 1)]
    def oars(P):
        d = np.full(len(P), 9.)
        for a, b in OR: l = Limb(a, b, (1, 0, .2)); q = P - a; t = q @ l.y / l.L; x, z = q @ l.x, q @ l.z; d = np.minimum(d, np.maximum(np.hypot(x, z) - .023, np.maximum(-t, t - .97) * l.L)); d = np.minimum(d, smax(np.hypot(x / prof(t, [(.5, .012), (.60, .085), (.9, .105), (1, .09)]), z / .022) * .022 - .022, np.maximum(.52 - t, t - 1) * l.L, .008))
        return np.minimum(d, np.min([rbox(P, (x * .41, .76, -1.16), (.07, .035, .05), .01) for x in (-1, 1)], 0))
    def oarp(t):
        T = np.min([np.where(np.sign(a[0]) == np.sign(t['P'][:, 0]), (t['P'] - a) @ (b - a) / ((b - a) @ (b - a)), 9.) for a, b in OR], 0); k = value(t) + .05; c = wood(t, 9., None, 'pine', .02); bl = sst(.55, .57, T); st = ((T * 16) % 1 < .5) * 1.; c = mix(c, tone(k, 'bluepaint'), bl * st); return mix(c, tone(k, 'ochre'), bl * (1 - st))
    add('oars', oars, (-.76, .02, -1.64), (.76, 1.16, -.94), 620, W, oarp, h=.0095, res=.8)
    # ------------------------------------------------------------ what people brought: winnowing baskets of fruit and flowers, loaves, and jars of wine and oil
    BK = [(-.17, -.44, .20), (.18, -.20, .19), (-.16, .42, .20), (.17, .66, .18), (-.03, .96, .16)]; g = np.random.default_rng(11); FR = []
    for i, (x, z, r) in enumerate(BK):
        y = float(deck(A([z]))[0]) + .10
        for j in range(13): a = j * 2.4; q = r * .80 * np.sqrt((j + .5) / 13); FR.append((A([x + q * np.cos(a), y + .075 * (1 - (q / r) ** 2) + g.uniform(-.008, .012), z + q * np.sin(a)]), g.uniform(.040, .056), (i * 2 + (j % 3 == 0)) % 4))
    FC = A([f[0] for f in FR]); FS = A([f[1] for f in FR]); FK = A([f[2] for f in FR])
    def baskets(P):
        d = np.full(len(P), 9.)
        for x, z, r in BK: y = float(deck(A([z]))[0]); q = P - A([x, y, z]); R = np.hypot(q[:, 0], q[:, 2]); w = r * (.72 + 2.6 * np.clip(q[:, 1], -.02, .11)); an = np.arctan2(q[:, 0], q[:, 2]); d = np.minimum(d, smax(smax(R - w - .006 * np.sin(an * 22) * np.sin(q[:, 1] * 130), np.maximum(q[:, 1] - .115, -q[:, 1]), .012), -np.maximum(R - w + .024, .045 - q[:, 1]), .008) * .9)
        return d
    add('baskets', baskets, (-.42, .36, -.68), (.42, .66, 1.16), 900, W, lambda t: (lambda P, k: tone(k + .10 * np.sin(P[:, 1] * 130) * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 30 + P[:, 0] * 90 + P[:, 2] * 90) + .05, 'straw'))(t['P'], value(t)), h=.0085)
    def fruit(P): from scipy.spatial import cKDTree; D, I = cKDTree(FC).query(P, k=4); return np.min(D - FS[I], 1)
    def fruitp(t):
        from scipy.spatial import cKDTree
        D, I = cKDTree(FC).query(t['P'], k=4); i = I[np.arange(len(D)), np.argmin(D - FS[I], 1)]; k = value(t) + .08; c = np.zeros((len(k), 3))
        for n, col in enumerate(('redpaint', 'fig', 'ochre', 'green')): c = np.where((FK[i] == n)[:, None], tone(k, col), c)
        return c
    add('fruit', fruit, (-.42, .42, -.68), (.42, .74, 1.16), 1900, W, fruitp, h=.0095, res=.8)
    JR = [(A([.20, .40, -.56]), (.10, 1., .1)), (A([.27, .40, .20]), (.20, 1., -.1)), (A([-.28, .40, -.06]), (-.16, 1., .1)), (A([-.22, .41, .98]), (-.1, 1., -.25))]
    def jars(P):
        d = np.full(len(P), 9.)
        for a, n in JR: l = Limb(a, a + nrm(A(n)) * .46); t, r, th = l(P); b = (r - prof(t, [(0, .02), (.12, .055), (.50, .098), (.68, .080), (.80, .036), (.93, .034), (.96, .050), (1, .048)])) * .8; b = np.maximum(b, np.maximum(-t, t - 1) * l.L); d = np.minimum(d, b); q = P - a; x, y = np.abs(q @ l.x), t * l.L; z = q @ l.z; d = np.minimum(d, np.hypot(np.hypot(x - .046, (y - .36) * .62) - .040, z) - .012)
        return d
    def jarp(t):
        k = value(t) + .04; T = np.full(len(k), 9.); best = T.copy()
        for a, n in JR: l = Limb(a, a + nrm(A(n)) * .46); s, r, th = l(t['P']); w = r < best; T[w] = s[w]; best[w] = r[w]
        c = tone(k, 'cast'); b = np.abs(T - .55) < .085; z = np.abs(((T * 34) % 2) - 1) < .5; c = mix(c, tone(k + .05, 'linen'), b * .9); return mix(c, tone(k - .1, 'bluepaint'), b * z * .9)
    add('jars', jars, (-.44, .36, -.70), (.44, .92, 1.12), 900, W, jarp, h=.0085)
    # ------------------------------------------------------------ a garland of roses hung along both rails
    def hang(z): n = .34; u = (z / n) % 1; return (1 - (2 * u - 1) ** 2), np.minimum(u, 1 - u) * n
    def garland(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; s, e = hang(z); cy = rail(z) - .015 - .105 * s; Q = P.copy(); Q[:, 1] = cy; cx = np.maximum(wide(Q), .0) + .040; return (np.hypot(x - cx, (y - cy) * .82) - .030 - .020 * np.exp(-(e / .045) ** 2) - .020 * (noise(P, 52) - .45)) * .62 + 9. * (np.abs(z) > 1.37)
    def garlandp(t):
        from surface import cells
        P = t['P']; s, e = hang(P[:, 2]); k = value(t) + .08; a, n, d = cells(P, .048); r = np.maximum((n > .52) * 1., sst(.060, .045, e)); c = tone(k + .16 * (.4 - d), 'green'); return mix(c, tone(k + .30 * (.42 - d) + .04, 'rose'), r)
    add('garland', garland, (-.60, .33, -1.40), (.60, .90, 1.40), 2200, W, garlandp, h=.0098, res=.8)
    return K

def sail():
    K = kit(S, lambda J, HC: []); add, value = K.add, K.value; W = K.Wt(Root=1); gold = gild('gilt', .06); TOP, LOW = YARD - .05, .98
    def uv(P): return P[:, 0] / .84, (TOP - P[:, 1]) / (TOP - LOW)
    def belly(x, v): return MAST + .060 + .34 * np.sin(np.clip(v, 0, 1) * 2.35) * (1 - .55 * x * x)
    def cloth(P):
        x, v = uv(P); foot = 1 + .05 * (1 - x * x) * -1; w = .97 + .05 * v; d = (np.abs(P[:, 2] - belly(x, v) - .010 * np.cos(x * 7 * pi)) - .013) * .78; return smax(d, np.maximum((np.abs(x) - w) * .84, np.maximum(-v, v - foot) * (TOP - LOW)), .008)
    def clothp(t):
        P = t['P']; x, v = uv(P); k = .60 + .20 * (t['N'] @ nrm(A([.2, .8, .5]))) * np.sign(t['N'][:, 1] + .3) * .6 + .14 * np.cos(x * 7 * pi) + .05 * (noise(P, 30) - .5); c = tone(k, 'linen'); c = shade(c, .20 * np.exp(-((((x * 3.5) % 1) - .5) / .035) ** 2)); c = shade(c, .16 * np.exp(-((((v * 5) % 1) - .5) / .05) ** 2))
        X, Y = x * .84, (.47 - v) * (TOP - LOW); r = np.hypot(X, Y); disc = sst(.150, .143, r); a = np.hypot(X, Y - .07); horn = (np.abs(a - .245 + .055 * np.clip(Y / .3, -1, 1)) < .034 * sst(.33, .05, Y)) * (Y < .30) * (np.abs(X) > .02); base = (np.abs(X) < .035) * (Y < -.14) * (Y > -.30) + (np.abs(X) < .10) * (np.abs(Y + .30) < .018)
        g = np.clip(disc + horn + base, 0, 1); ring_ = np.abs(r - .172) < .007; c = dark(mix(c, gold(t), g), g, .5); c = mix(c, tone(k - .05, 'redpaint'), sst(.118, .111, r)); c = mix(c, gold(t), (r < .05) * 1.)
        bd = (np.abs(v - .875) < .070) * (np.abs(x) < .93); c = written(t, c, k, bd * 1., P[:, 0] + 2., (v - .805) * (TOP - LOW) * -1 + .157, .135, .157, .125, 5, 'gilt'); e = np.maximum(np.abs(x) > .93, (v > .955) | (v < .035)) * 1.; return dark(mix(c, tone(k - .02, 'redpaint'), e), e)
    add('cloth', cloth, (-.90, LOW - .03, .10), (.90, TOP + .02, .60), 1500, W, clothp, h=.0095, res=1.5)
    def yard(P): d = cap(P, (-.96, YARD, MAST + .075), (0, YARD + .02, MAST + .075), .020, .036); d = np.minimum(d, cap(P, (.96, YARD, MAST + .075), (0, YARD + .02, MAST + .075), .020, .036)); r = np.hypot(P[:, 1] - YARD + .01, P[:, 2] - MAST - .070); u = np.abs(((P[:, 0] / .84 * 3.5) % 1) - .5) * .24; return np.minimum(d, smax(np.abs(r - .042) - .010, u - .016, .006))
    add('yard', yard, (-1.0, YARD - .07, MAST - .01), (1.0, YARD + .07, MAST + .16), 520, W, lambda t: (lambda x, k: mix(tone(k + .05, 'pine'), gold(t), sst(.88, .89, x)))(np.abs(t['P'][:, 0]), value(t)), h=.0085, res=.8)
    SH = [((x * .84, LOW + .04, .34), (x * .40, .62, -.62)) for x in (-1, 1)]; add('sheets', lambda P: np.min([cap(P, a, b, .0125) for a, b in SH], 0), (-.88, .58, -.66), (.88, 1.06, .38), 160, W, lambda t: tone(value(t) + .08, 'pine'), h=.0095, res=.5)
    return K

if __name__ == '__main__':
    big = 'final' in sys.argv; finish(sys.argv[1].capitalize(), dict(hull=hull, sail=sail)[sys.argv[1]], sys.argv[2], 2048 if big else 1024, (1024 if sys.argv[1] == 'hull' else 512) if big else 512, moves='leshy_moves:STILL')
