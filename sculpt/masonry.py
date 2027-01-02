"""Stone, paint and gilding for the towers and guardians. They stand twice as tall as a hero and are seen from high above, so what suits a hero's coat looks wrong on them:
threads as thick as rope, veins like scribbles, light painted on one side that the sun then contradicts. Here the patterns are large and the light is the same all round."""
from common import *
from common import RAMPS, NOW
from surface import Surface, FEEL, MATERIAL, cells
from clay import sst

RAMPS.update(parian=['38334e', '6b6478', 'a29a9e', 'd2c8bd', 'ece4d6', 'f9f4e8', 'fffefa'], limestone=['45283c', '7c4a3e', 'b07c50', 'd9aa6c', 'f0cd92', 'fae6b8', 'fff9e2'],
    redpaint=['2c0a1a', '5c1224', '92202a', 'bc3630', 'd65a42', 'ea8e68', 'ffd0ac'], bluepaint=['10103c', '1a2766', '23479a', '3270c4', '5a9cda', '9ccaee', 'def2ff'], greenpaint=['06263a', '0c4c58', '157c7c', '2fa896', '70ccb2', 'b4e6d2', 'eefff6'],
    ochre=['4a1c20', '84441e', 'b87424', 'dca038', 'f2c860', 'fce69c', 'fffbe0'], gilt=['3c1826', '7a3a22', 'b46c24', 'dc9c32', 'f6c858', 'ffeaa0', 'fffef0'], brass=['2a1224', '572824', '8c4a28', 'b87436', 'daa056', 'f4cf90', 'fff2d2'],
    cast=['220c22', '4a1c26', '803822', 'b6662a', 'e09a44', 'fad08a', 'fff4d6'], tile=['3a1020', '702420', 'a83c28', 'cc5834', 'e27c4c', 'f4aa78', 'ffdcb8'], banner=['2a061a', '5e0e26', '981a2a', 'c42c2e', 'de4a38', 'f47e56', 'ffc69a'], moss=RAMPS['moss'])
OWN = {}
def made(name, rough, metal=0):
    "a material of this file's own: surface.py asks here before it looks among the heroes'"
    def keep(f): OWN[name] = f; FEEL[name] = (rough, metal); return f
    return keep
if not hasattr(Surface, 'heroes'):
    Surface.heroes = Surface.marks
    def marks(s, m):
        if m not in OWN: return s.heroes(m)
        if m not in s.memo: s.memo[m] = OWN[m](s)
        return s.memo[m]
    Surface.marks = marks
def plain(s): return np.ones((s.n, 3))
def rubbed(s): return sst(.30, .9, s.t['cv'])
@made('ashlar', .60)
def _(s):   # marble: soft clouds, and a few long faint veins that all lean the same way
    P = s.P; Q = P @ A([[.80, .55, .1], [-.55, .80, .2], [.1, -.2, .97]]) * [3.2, .9, 3.2] + .16 * (noise(P, 5) - .5)[:, None]; v = np.abs(noise(Q, 2.6) - .5); vein = sst(.022, .0, v) * sst(.45, .62, noise(P + 3, 3.5))
    return .09 * (noise(P, 6) - .5) + .035 * (noise(P, 40) - .5) - .07 * vein + .10 * rubbed(s), 1 - (.10 * vein)[:, None] * A([.3, .4, .2])
@made('limestone', .84)
def _(s):   # laid down in beds, with a little grit
    P = s.P; bed = noise(P * [.3, 1, .3], 15) - .5; return .07 * bed + .05 * (noise(P, 120) - .5) + .08 * (noise(P, 6) - .5) + .12 * rubbed(s), 1 - (.10 * sst(.5, .75, noise(P * [.5, 1, .5] + 6, 7)))[:, None] * A([.05, .3, .6])
@made('plaster', .74)
def _(s): P = s.P; return .07 * (noise(P, 9) - .5) + .035 * (noise(P * [1, .25, 1], 60) - .5) + .06 * rubbed(s), plain(s)
@made('glaze', .30)
def _(s): return .06 * (noise(s.P, 12) - .5) + .08 * rubbed(s), plain(s)
@made('hanging', .90)
def _(s): P = s.P; return .06 * (noise(P * [1, .3, 1], 20) - .5) + .08 * rubbed(s), plain(s)
@made('polish', .36, .9)
def _(s): P = s.P; dirt = sst(.6, .15, s.t['ao']); return .05 * (noise(P, 18) - .5) + .12 * rubbed(s) - .08 * dirt, plain(s)
OWN['mirrored'] = OWN['polish']; FEEL['mirrored'] = (.26, .9)   # the bull's bronze
MATERIAL.update(parian='ashlar', limestone='limestone', redpaint='plaster', bluepaint='plaster', greenpaint='plaster', ochre='plaster', gilt='polish', brass='polish', cast='mirrored', tile='plaster', banner='hanging')

# ---------------------------------------------------------------- light
def light(t):
    "one brightness from 0 to 1. The same from every side: a tower stands any way round, and its top turns, so which side is sunny is left to the game"
    up = t['N'][:, 1]; ao = sst(.05, .92, t['ao']); return (.47 + .13 * sst(-.1, 1, up) - .10 * sst(0, -1, up)) * (.42 + .58 * ao) + .07 * (t['P'][:, 1] / 2.3 - .4) + .15 * np.clip(t['cv'], 0, 1) - .22 * np.clip(-t['cv'], 0, 1) + .03
def gild(col='gilt', k0=0., deep=0.):
    "deep: how much darker its shadows and brighter its lights are, for a large polished body"
    def f(t): up = t['N'][:, 1]; k = .46 + .20 * up + .07 * np.sin(up * 6 + 1) + .24 * np.clip(t['cv'], 0, 1) - .26 * np.clip(-t['cv'], 0, 1); return tone(((k - .48) * (1 + deep) + .48) * (.50 + .50 * sst(.05, .9, t['ao'])) + k0, col)
    return f
def feeling(): return NOW['skin'] is not None and NOW['skin'].feel
def shade(c, m):
    "darker by a share (lighter where it is negative), in the colour only"
    return c if feeling() else np.clip(c * (1 - np.asarray(m))[:, None], 0, 1)

# ---------------------------------------------------------------- stone
def courses(u, y, h, w, shift=.5):
    "blocks in rows: how far from the nearest joint, and a number of the block's own"
    r = np.floor(y / h); x = u / w + shift * (r % 2); i = np.floor(x); fy, fx = y / h - r, x - i; n = np.abs(np.sin(i * 12.9 + r * 78.2 + 1.7) * 437.5) % 1; return np.minimum(np.minimum(fy, 1 - fy) * h, np.minimum(fx, 1 - fx) * w), n
def joint(c, d, on=1., s=.0045, k=.34): return shade(c, on * (k * sst(s * 1.6, s * .5, d) - .07 * sst(s * 1.6, s * 2.2, d) * sst(s * 5, s * 3, d)))
def coat(t, c, k, m, col, wear=1., line=.30):
    "paint on stone, rubbed away at the corners and flaked off here and there"
    P = t['P']; off = sst(.60, .65, .60 * noise(P + 4, 11) + .25 * noise(P, 45) + .34 * np.clip(t['cv'], 0, 1)) * wear; m = np.asarray(m, float) * (1 - off); return dark(mix(c, tone(k, col), m), m, line)
def grown(t, c, k, y, top, a=.9):
    "moss in clumps with an edge to them, where water stands"
    P = t['P']; q = .62 * noise(P, 9) + .30 * noise(P, 30) + .16 * sst(.3, .9, t['N'][:, 1]) + .16 * (1 - t['ao']) - .34 * np.clip(y / top, 0, 2); m = sst(.47, .495, q); e = sst(.44, .48, q); return mix(shade(c, .22 * e * (1 - m)), tone(k + .55 * (noise(P, 34) - .5) - .04, 'lichen'), a * m)
def drifted(t, c, k, y, top):
    "sand blown against the foot and lying on the steps"
    P = t['P']; q = .55 * noise(P, 6) + .15 * noise(P, 25) + .30 * sst(.3, .9, t['N'][:, 1]) + .18 * (1 - t['ao']) - .40 * np.clip(y / top, 0, 2); m = sst(.46, .52, q); return mix(c, tone(k * .7 + .20 + .10 * (noise(P * [1, 3, 1], 30) - .5), 'sand'), .8 * m)

# ---------------------------------------------------------------- signs cut in the walls
def _box(x, y, cx, cy, w, h): return np.maximum(np.abs(x - cx) - w, np.abs(y - cy) - h)
def _seg(x, y, a, b, r): a, b = A(a, float), A(b, float); d = b - a; q = np.stack([x, y], 1) - a; s = np.clip(q @ d / (d @ d), 0, 1); return np.linalg.norm(q - s[:, None] * d, axis=1) - r
def sign(u, v, i):
    "one of ten signs, upright in a cell from -1 to 1: how far outside its lines"
    R, x = np.hypot, np.abs(u); lens = np.maximum(R(u, v + .62), R(u, v - .38)) - .85; tri = np.abs(((u * 1.5) % 1) - .5) * 4 - 1; least = lambda *d: np.min(d, 0)
    s = [least(np.abs(R(u / .80, v - .48) - .34) - .10, _box(u, v, 0, -.40, .10, .50), _box(u, v, 0, .03, .52, .10)),                                                         # ankh
        least(np.abs(lens + .05) - .075, R(u, v + .12) - .19, np.maximum(np.abs(R(u, v + .62) - 1.16) - .075, x - .66) + 9 * (v < 0)),                                        # eye
        np.maximum(least(*[np.abs(v - j - .12 * tri) - .085 for j in (-.46, 0, .46)]), x - .84), least(np.abs(R(u, v) - .62) - .11, R(u, v) - .22),                             # water, sun
        least((R((u - .16 * v) / .30, (v - .14) / .78) - 1) * .3, _seg(u, v, (-.12, -.5), (-.16, -.92), .07)),                                                               # reed
        least((R((u + .08 - .3 * v) / .52, (v + .08) / .28) - 1) * .28, _seg(u, v, (.26, .05), (.36, .48), .12), R(u - .38, v - .55) - .17, _seg(u, v, (.5, .54), (.80, .40), .05), _seg(u, v, (-.42, -.18), (-.84, -.44), .09), _seg(u, v, (-.06, -.3), (-.06, -.86), .05), _seg(u, v, (.14, -.3), (.14, -.86), .05), _box(u, v, .10, -.88, .30, .05)),   # ibis
        least(_box(u, v, 0, 0, .15, .84), *[_box(u, v, 0, j, .44, .075) for j in (.76, .50, .24)], _box(u, v, 0, -.82, .40, .10)),                                              # djed
        least((R(u / .36, (v + .16) / .52) - 1) * .36, R(u, v - .46) - .19, _seg(x, v, (.3, .1), (.66, .42), .065), _seg(x, v, (.3, -.16), (.72, -.16), .065), _seg(x, v, (.28, -.42), (.62, -.74), .065)),   # scarab
        least(np.maximum(R(u, v - .12) - .78, v - .12), R(u, v - .52) - .22), least(_seg(u, v, (0, -.90), (0, .1), .07), _seg(x, v, (0, .0), (.50, .66), .10), _seg(u, v, (0, .1), (0, .82), .11))]   # basket, lotus
    return np.choose(i.astype(int) % 10, s)
def written(t, c, k, on, x, y, w, h, size, seed, col):
    "signs in cells w wide and h high, always whole. x and y are measured from a corner of the first cell"
    i, j = np.floor(x / w), np.floor(y / h); n = np.floor(i * 3 + j * 7 + seed).astype(int) % 10; u, v = (x / w - i - .5) * 2 * w / size, (y / h - j - .5) * 2 * h / size; d = sign(u, v, n); m = on * sst(.035, -.035, d); lit = on * (1 - m) * sst(.05, -.05, sign(u, v + .10, n)); c = shade(c, -.16 * lit); m2 = on * sst(.03, -.03, np.maximum(d, sign(u, v - .10, n)))
    return mix(mix(c, tone(k - .20, col), m), tone(k, col), m2)   # the upper edge of a cut is in shade
