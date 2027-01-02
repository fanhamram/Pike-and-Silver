"""What the Green Man makes grow: a clump of brambles, a length of his vines, and the spring that brings back the fallen. Each is a small textured piece that stands still.
python greenman_growths.py bramble|vine|spring out.pkl, then python rig.py out.pkl ../models/greenman_bramble.glb
Brambles and vines are the same wood and the same leaves as he is, but hardly any of them red: red is the colour of an enemy's abilities. What grows over the fallen is green and white, because it is spring."""
from greenman import *
RAMPS.update(shoot=['101e12', '20421c', '3c7228', '66a63a', '9cd058', 'd0ee8e', 'f6fed2'], petal=['4a2c50', '8a5a82', 'c890b0', 'f0c0d0', 'ffe2e6', 'fff4f0', 'ffffff'], berry=['08040e', '180a22', '30123c', '521e58', '803c80', 'b878b0', 'f0d0e8'])
MATERIAL.update(shoot='leaf', petal='leaf', berry='lacquer' if 'lacquer' in MATERIAL.values() else 'leaf')
SHAPE.update(thorn=[(.20, .03), (.09, .45)], petal=[(.16, .25), (.36, .62), (.26, .93)]); RIB.update(thorn=[.4], petal=[.5])
S0 = dict(S, tris=1.)

def leafy(K, V, L, back=.45, res=1.):
    "hangs leaves, thorns and petals on a piece. The last word of each says which it is"
    B = Leaves(L); base = turned(K, B); zone = A(B.zone)
    def paint(t, side, i, x, y, h, dp):
        z = zone[i]; k = K.value(t); c = base(t, side, i, x, y, h, dp); k = .44 + .74 * (k - .46) + .10 * ((np.sin(i * 78.233) * 43758.5453) % 1 - .5) - (.0 if side > 0 else .12)
        for n, f in (('thorn', lambda: mix(tone(k, 'leafrust'), tone(k + .26, 'barkgrey'), sst(.15, .8, y))), ('shoot', lambda: mix(tone(k, 'shoot'), tone(k + .2, 'shoot'), .7 * sst(.03, .010, np.abs(x)) + .5 * sst(.07, .02, dp))), ('petal', lambda: mix(tone(k + .30, 'petal'), tone(k + .10, 'petal') * [1., .72, .80], sst(.34, .0, y)))):
            m = z == n
            if m.any(): c = np.where(m[:, None], f(), c)
        return c
    B.parts(K, 'leaves', lambda B, i, P: K.Wt(Root=1)(P), paint, back=back, res=res)

def wood(K, name, L, lo, hi, tris, hue=0, ramp=None, h=.0075, ridges=.12):
    V = Vines(L); W = K.Wt(Root=1)
    def paint(t):
        q = V.near(t['P']); k = K.value(t) + .06; sd = (np.sin(q.id * 12.9898 + hue) * 43758.5453) % 1; g = Vines.strand(q); kk = k + .12 * (sd - .5) + .06 * g; c = np.zeros((len(k), 3))
        for n in sorted(set(VINE)): m = A([v == n for v in VINE])[(q.id + hue) % len(VINE)]; c = np.where(m[:, None], tone(kk, ramp or n), c)
        return mix(c, c * [.50, .36, .42], .7 * np.exp(-((q.d2 - q.d) / .006) ** 2))
    K.add(name, lambda P: V(P, .004, ridges), lo, hi, tris, W, paint, h=h, stuff={'grain': V.grain}); return V

def bramble(K):
    r = np.random.default_rng(6); C, L = [], []
    for i in range(11):   # long canes that spring up, bow over under their own weight and come down again somewhere else
        a = i * 2.399 + .3; b = a + r.uniform(1.7, 2.9); R0, R1 = r.uniform(.10, .34), r.uniform(.50, .66); top = r.uniform(.46, .86) * (1 if i % 3 else .72); p0, p1 = A([np.cos(a) * R0, -.07, np.sin(a) * R0]), A([np.cos(b) * R1, -.05 if i % 4 else .22, np.sin(b) * R1]); m = (p0 + p1) / 2; o = A([-np.sin(a), 0, np.cos(a)]) * r.uniform(-.2, .2)
        c = curve([p0, p0 * .8 + m * .2 + [0, top * .66, 0] + o * .4, m + [0, top, 0] + o, p1 * .85 + m * .15 + [0, top * .52, 0] + o * .5, p1], 26); w = r.uniform(.023, .032); C.append((c, [(0, w), (.55, w * .80), (1, w * .42)]))
    wood(K, 'canes', C, (-.82, -.10, -.82), (.82, .98, .82), 1500, h=.0065)
    pick = lambda: float(r.choice(5, p=A([.25, 2.2, 3.2, .8, 2.6]) / 9.05))
    for c, w in C:
        d = nrm(np.gradient(c, axis=0)); u0 = r.uniform(0, 6)
        def out(j, a): s = nrm(np.cross(d[j], [.3, .2, .9])); return nrm(s * np.cos(a) + np.cross(d[j], s) * np.sin(a))
        for j in range(3, 25, 3): g = out(j, u0 + j * 2.1); L.append(('thorn', c[j] + g * prof(j / 25, w) * .5, g - d[j] * .35, d[j], r.uniform(.10, .145), .3, .0, 3., 'thorn'))
        for j in (7, 11, 15, 19): g = out(j, u0 + 1 + j * 1.3); g = nrm(g + A([0, .45, 0])); L.append((r.choice(['beech', 'ivy', 'vine']), c[j] + g * .02, g + d[j] * .6 * (1 if j % 2 else -1), nrm(g * .3 + A([0, 1., 0])), r.uniform(.19, .27), r.uniform(.1, .4), r.uniform(.1, .3), pick(), 'leaf'))
    for i in range(7): a = i * .9 + .2; q = A([np.cos(a), 0, np.sin(a)]); L.append(('beech' if i % 2 else 'vine', q * .30 + [0, .02, 0], q + [0, .35, 0], (0, 1., 0), .26, .3, .15, pick(), 'leaf'))   # round its foot
    ber = [C[i][0][j] - A([0, .05, 0]) + r.normal(0, .02, 3) for i, j in ((1, 15), (4, 12), (2, 18))]; balls = A([b + nrm(r.normal(0, 1, 3)) * .030 * A([1, 1.25, 1]) for b in ber for _ in range(13)])
    K.add('berries', lambda P: smin_all(P, balls, .0195), balls.min(0) - .03, balls.max(0) + .03, 240, K.Wt(Root=1), lambda t: tone(K.value(t) + .10, 'berry'), h=.006)
    leafy(K, None, L)

def smin_all(P, B, r):
    d, _ = cKDTree(B).query(P, k=3); return blend(.006, d[:, 0] - r, d[:, 1] - r, d[:, 2] - r)

def vine(K):
    "one length of it lies along X from 0 to 1 and joins the next, because every stem has gone round a whole number of times"
    r = np.random.default_rng(3); t = np.linspace(-.03, 1.03, 44); C = []; L = []
    for i in range(3): a = 2 * pi * (t * (1 if i < 2 else 2) + i / 2.); R = .052 if i < 2 else .088; C.append((np.stack([t, np.cos(a) * R, np.sin(a) * R], 1), .060 if i < 2 else .020))
    wood(K, 'stems', C, (-.03, -.2, -.2), (1.03, .2, .2), 620, hue=2)
    for i in range(7): a = i * 2.4; g = A([0, np.cos(a), np.sin(a)]); x = (i + .5) / 7; L.append((('ivy', 'beech', 'vine')[i % 3], A([x, 0, 0]) + g * .09, g + A([-.5, .25, 0]), nrm(A([.6, .5, 0]) + g * .3), r.uniform(.22, .30), .25, .2, (2., 4., 1., 2., 4., 1., 2.)[i], 'leaf'))
    for i in range(5): a = i * 1.9 + 1; g = A([0, np.cos(a), np.sin(a)]); L.append(('thorn', A([(i + .2) / 5, 0, 0]) + g * .08, g + A([-.5, 0, 0]), (1, 0, 0), .11, .3, .0, 3., 'thorn'))
    leafy(K, None, L)

def spring(K):
    r = np.random.default_rng(9); C, L = [], []
    for i in range(6):
        a = i * 2.399; R = .07 + .05 * i; q = A([np.cos(a), 0, np.sin(a)]); h = .78 - .085 * i; c = curve([q * R * .6 + [0, -.05, 0], q * R + [0, h * .5, 0], q * (R + .10) + [0, h * .85, 0] + A([-q[2], 0, q[0]]) * .06, q * (R + .20) + [0, h * .96, 0]], 16); C.append((c, [(0, .026), (1, .010)]))
        d = nrm(np.gradient(c, axis=0))
        for j in (4, 7, 9, 11, 13): b = j * 2.1 + i; s = A([np.cos(b), .45, np.sin(b)]); L.append((('beech', 'long', 'ivy')[j % 3], c[j], s + d[j] * .5, A([0, 1., 0]) + s * .2, r.uniform(.17, .25), .25, .2, 4., 'shoot'))
        for p, size in ((c[-1], .135), (c[10] + q * .05 + [0, .04, 0], .105)):   # a blossom of five petals that looks up and out
            n = nrm(q * .7 + [0, 1., 0]); s = nrm(np.cross(n, [.2, .1, 1.])); e = np.cross(n, s)
            for m in range(5): g = s * np.cos(m * 2 * pi / 5 + i) + e * np.sin(m * 2 * pi / 5 + i); L.append(('petal', p + g * .008, g + n * .35, n, size, -.25, .12, 2., 'petal'))
    for i in range(8): a = i * .8; q = A([np.cos(a), 0, np.sin(a)]); L.append(('beech', q * .16 + [0, .01, 0], q + [0, .4, 0], (0, 1., 0), .25, .35, .15, 4., 'shoot'))
    wood(K, 'shoots', C, (-.62, -.08, -.62), (.62, .95, .62), 700, ramp='shoot', h=.007); leafy(K, None, L)

def piece(what):
    def build(): K = kit(S0, lambda J, HC: []); K.skip = (); {'bramble': bramble, 'vine': vine, 'spring': spring}[what](K); return K
    return build
STILL = {}
if __name__ == '__main__': finish(sys.argv[1].capitalize(), piece(sys.argv[1]), sys.argv[2], 1024, 512, moves='greenman_growths:STILL')
