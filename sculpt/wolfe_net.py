"""The net that Wolfe throws, open. He takes it from his back and flings it in ability_q; when it leaves his hand the game puts this one there and moves it to where it lands.
python wolfe_net.py out.pkl, then python rig.py out.pkl ../models/wolfe_net.glb

A bird-catcher's casting net: square meshes of cord, a thicker line round the edge, and lead weights on that line to pull it down. It is 2.3 metres across when it lies flat.
Nothing here is carved: a cord is a three-sided stick from knot to knot, laid out below, because a net carved out of a block would cost ten times the triangles.
Its bones are a ring of eight on the edge, a ring of eight half-way, and one in the middle, and every knot goes with the nearest ones. So it can be a bundle, a sail or a blanket.
Its middle is at 0, and it flies toward +Z."""
from common import *
from wolfe import cords
from rig import keys
S = dict(hand=1., head=1., leg=1., wide=1., tris=1.)
RAD, GAP, CORD, EDGE, N = 1.15, .23, .0165, .0230, 8      # half as wide, how far apart the cords are, how thick they are, and how many bones to a ring
at = lambda i, r: A([r * np.sin(i * 2 * pi / N), 0, r * np.cos(i * 2 * pi / N)])
BONES = [('Root', None, A([0, 0, 0.])), ('Mid', 'Root', A([0, 0, 0.]))] + [('In%d' % i, 'Mid', at(i, RAD / 2)) for i in range(N)] + [('Out%d' % i, 'Mid', at(i, RAD)) for i in range(N)]

def sticks():
    "the cords, each from one crossing to the next: where it begins, where it ends, and how thick it is"
    L = []; h = np.sqrt(.5); u, v = A([h, 0, h]), A([-h, 0, h]); c = (np.arange(-6, 6) + .5) * GAP
    for a, b in ((u, v), (v, u)):
        for k in c[np.abs(c) < RAD * .97]:
            e = np.sqrt(RAD ** 2 - k ** 2); t = np.r_[-e, c[np.abs(c) < e - GAP * .22], e]; L += [(a * p + b * k, a * q + b * k, CORD) for p, q in zip(t, t[1:])]
    M = 32; w = [A([np.sin(i * 2 * pi / M), 0, np.cos(i * 2 * pi / M)]) * RAD for i in range(M)]; return L + [(w[i], w[(i + 1) % M], EDGE) for i in range(M)]
LEAD = [A([np.sin(a), 0, np.cos(a)]) * RAD * 1.012 for a in (np.arange(16) + .5) * pi / 8]
def prism(L):
    V, F = [], []
    for a, b, r in L:
        d = nrm(b - a); s = nrm(np.cross(A([0, 1., 0]), d)); o = len(V); V += [p + (s * np.sin(t) + A([0, 1., 0]) * np.cos(t)) * r * 1.2 for p in (a, b) for t in (0, 2 * pi / 3, 4 * pi / 3)]
        for i in range(3): j = (i + 1) % 3; F += [(o + i, o + j, o + 3 + i), (o + j, o + 3 + j, o + 3 + i)]
    V, F = A(V), np.array(F); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); m = np.repeat(A([(a + b) / 2 for a, b, r in L]), 6, 0); w = ((V[F].mean(1) - m) * n).sum(1) < 0; F[w] = F[w][:, ::-1]; return V, F
def beads(C, r):
    f = (1 + 5 ** .5) / 2; v = nrm(A([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)])); t = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    return np.concatenate([c + v * r for c in C]), np.concatenate([t + 12 * i for i in range(len(C))])
def build():
    K = kit(S, lambda J, HC: []); K.bones[:] = BONES; K.ids.clear(); K.ids.update({b[0]: i for i, b in enumerate(BONES)}); K.idn = set(K.ids); K.grips.clear(); value = K.value; L = sticks(); SA, SB, SR = A([l[0] for l in L]), A([l[1] for l in L]), A([l[2] for l in L])
    from scipy.spatial import cKDTree; SP = np.concatenate([SA + (SB - SA) * t for t in np.linspace(.04, .96, 9)]); tree = cKDTree(SP)
    def near(P, out=False):
        "how far the nearest cord is, and which it is"
        _, c = tree.query(P, k=5, workers=-1); c = c % len(L); ab = SB[c] - SA[c]; o = P[:, None] - SA[c]; t = np.clip((o * ab).sum(2) / (ab * ab).sum(2), 0, 1); d = np.linalg.norm(o - t[..., None] * ab, axis=2) - SR[c]; i = d.argmin(1); r = np.arange(len(P)); return (d[r, i], c[r, i]) if out else d[r, i]
    def ring(P, i):   # how much a place belongs to the i-th pair of bones: all of it there, none at the next pair
        a = np.arctan2(P[:, 0], P[:, 2]) - i * 2 * pi / N; return np.maximum(1 - np.abs((a + pi) % (2 * pi) - pi) * N / (2 * pi), 0)
    q = lambda P: np.hypot(P[:, 0], P[:, 2]) / RAD * 2; W = {'Mid': lambda P: np.maximum(1 - q(P), 0) + 1e-6}
    for i in range(N): W['In%d' % i] = lambda P, i=i: ring(P, i) * np.maximum(1 - np.abs(q(P) - 1), 0); W['Out%d' % i] = lambda P, i=i: ring(P, i) * np.clip(q(P) - 1, 0, 1)
    def put(name, f, low, paint, res): K.parts.append(dict(name=name, f=f, lo=low[0].min(0) - .03, hi=low[0].max(0) + .03, high=low, low=low, w=K.Wt(**W), paint=paint, group=0, res=res, stuff={}, squash=(1, 1, 1), soft=.0025))
    def cordp(t):
        P = t['P']; D, I = near(P, True); ab = SB[I] - SA[I]; l = np.linalg.norm(ab, axis=1); u = ((P - SA[I]) * ab).sum(1) / l; h = np.sin(u / .034 * 2 * pi + np.arctan2(P[:, 1], ((P - SA[I]) * np.cross(ab, [0, 1., 0])).sum(1) / l)); knot = np.exp(-(np.minimum(u, l - u) / .020) ** 2)
        c = cords(value(t) + .10 + .05 * (SR[I] > CORD) - .10 * knot, .5 + .5 * h); return mix(c, c * [.72, .62, .56], .7 * knot)
    put('cords', near, prism(L), cordp, 1.); put('leads', lambda P: np.min([np.linalg.norm(P - c, axis=1) for c in LEAD], 0) - .046, beads(LEAD, .046), K.metal('steel', k0=-.10), .8); return K

# ---------------------------------------------------------------- how it moves. A shape says where each ring is: how wide, how high above the middle, and how much it is creased
def shape(mid, inn, out, twist=(0, 0), tip=0., fold=0.): return dict(mid=mid, inn=inn, out=out, twist=twist, tip=tip, fold=fold)
def pose(k):
    "tip: the whole net tipped forward, so that it stands up in the air. fold: every other bone of the edge drawn in, which makes creases"
    M = {}; c, s = np.cos(k['tip']), np.sin(k['tip'])
    for n, (r, y), w, rest in (('In', k['inn'], k['twist'][0], RAD / 2), ('Out', k['out'], k['twist'][1], RAD)):
        for i in range(N): a = i * 2 * pi / N + w; f = 1 - k['fold'] * (i % 2) * (1 if n == 'Out' else .4); M[n + str(i)] = A([r * f * np.sin(a), y - k['mid'], r * f * np.cos(a)]) - at(i, rest)
    return dict(at=dict(M, Mid=(0, k['mid'], 0)), Mid=(0, k['tip'], 0))
BUNDLE = shape(0., (.07, .02), (.13, -.02), (1.2, 2.4), 1.15, .1); OPEN = shape(0., (.52, .17), (1.02, .34), (.15, .25), 1.15, .05); WIDE = shape(.0, (.57, .10), (1.13, .16), (.0, .0), .55, .02)
FLAT = shape(.030, (.55, .026), (1.06, .030), (0, -.05), 0., .07); DOME = shape(.52, (.56, .40), (1.10, .05), (0, 0), 0., .03); DRAPE = shape(2.27, (.37, 1.96), (.50, 1.43), (.10, .24), 0., .16)   # the last is over somebody of a hero's size: the cords don't stretch, so the edge hangs at the hips
def fly(t): k = keys(t, [(0, BUNDLE), (.20, OPEN, .7), (.40, WIDE)]); w = np.sin(t * 40) * .03 * sst(.05, .2, t); k['out'] = (k['out'][0], k['out'][1] + w); k['twist'] = tuple(x + 3.2 * (t - .40) for x in k['twist']); return pose(k)   # the edge runs ahead and the middle trails, as the weights pull it open
def land(t): k = keys(t, [(0, dict(WIDE, tip=.0)), (.10, DOME, .7), (.24, FLAT), (.5, FLAT)]); k['mid'] += .05 * np.exp(-((t - .30) / .04) ** 2); return pose(k)
def caught(t): k = keys(t, [(0, shape(2.42, (.56, 2.40), (1.10, 2.28))), (.10, shape(2.29, (.50, 2.10), (.90, 1.80)), .8), (.20, dict(DRAPE, out=(.44, 1.40)), .7), (.30, DRAPE), (.6, DRAPE)]); return pose(k)
def struggle(t): a = t / .8 * 2 * pi; k = dict(DRAPE); k['twist'] = (.10 + .08 * np.sin(a), .24 + .06 * np.sin(a + 1)); k['inn'] = (.37 + .03 * np.sin(2 * a), 1.96 + .03 * np.sin(a)); k['out'] = (.50 + .05 * np.sin(2 * a + .8), 1.43 + .03 * np.sin(a + .6)); k['mid'] += .02 * np.sin(2 * a + 1); return pose(k)
NET = dict(fly=(.40, 60, fly), land=(.50, 60, land), caught=(.60, 60, caught), struggle=(.80, 30, struggle))
if __name__ == '__main__': finish('Net', build, sys.argv[1], 1024, 512, moves='wolfe_net:NET')
