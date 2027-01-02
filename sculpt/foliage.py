"""What grows: vines that lie on a body like muscles, and leaves with real outlines. Used by greenman.py, and for whatever else should be overgrown.
A vine is a tube along a curve. Hundreds of them cost little, because every place only asks the few stretches of vine nearest to it.
A leaf is a thin sheet, flat enough for few triangles. Its outline is real, not painted, so that it shows against the sky."""
from common import *
from scipy.spatial import cKDTree, Delaunay
import scipy.ndimage as ni

def onto(f, p, depth=0., n=7):
    "moves places onto the skin of a solid, or this far outside it"
    p = A(p, float).reshape(-1, 3).copy()
    for _ in range(n): d = f(p) - depth; p = p - np.clip(d, -.05, .05)[:, None] * grad(f, p, .004)
    return p
def lie(f, pts, r, sink=.35, n=None):
    "a vine that follows these places over a body, sunk a little into it. r: [(share of its length, radius)]"
    c = curve(pts, 40); L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); n = n or max(5, int(L / .022)); c = curve(pts, n); rr = prof(np.linspace(0, 1, n), r) if isinstance(r, list) else np.full(n, r); q = c.copy()
    for _ in range(7): d = f(q) - rr * (1 - 2 * sink); q = q - np.clip(d, -.05, .05)[:, None] * grad(f, q, .004)
    q[1:-1] = .25 * q[:-2] + .5 * q[1:-1] + .25 * q[2:]; return q, r

class Vines:
    def __init__(s, L, step=.011):
        "L: [(places along it, radius or [(share of its length, radius)])]"
        a, b, ra, rb, vid, at, fr = [], [], [], [], [], [], []; s.n = len(L); s.long = []
        for i, (c, r) in enumerate(L):
            c = A(c, float); n = max(3, int(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() / step) + 1); c = curve(c, n) if len(c) > 2 else c[0] + (c[-1] - c[0]) * np.linspace(0, 1, n)[:, None]; t = np.linspace(0, 1, n); rr = prof(t, r) if isinstance(r, list) else np.full(n, float(r)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; s.long.append(l[-1])
            D = nrm(np.diff(c, axis=0)); u = nrm(np.cross(D[0], [.31, .2, .93])); U = []
            for d in D: u = nrm(u - d * (u @ d)); U.append(u)   # a frame carried along it without twisting
            a.append(c[:-1]); b.append(c[1:]); ra.append(rr[:-1]); rb.append(rr[1:]); vid.append(np.full(n - 1, i)); at.append(l[:-1]); fr.append(A(U))
        s.a, s.b, s.ra, s.rb, s.vid, s.at, s.fr = [np.concatenate(x) for x in (a, b, ra, rb, vid, at, fr)]; s.ab = s.b - s.a; s.ll = (s.ab ** 2).sum(1); s.tree = cKDTree((s.a + s.b) / 2); s.long = A(s.long); s.box = s.a.min(0) - s.ra.max() * 1.3, s.a.max(0) + s.ra.max() * 1.3; s.k = min(14, len(s.a)); s.last = None
    def near(s, P, twist=True):
        "distance to the nearest vine and to the next one, which it is, how far along it and how far round it"
        if s.last is not None and len(s.last[0]) == len(P) and np.abs(s.last[0] - P).max() < .009: I = s.last[1]   # painting asks about the same places over and over, a hair apart
        else: _, I = s.tree.query(P, k=s.k, workers=-1); s.last = P.copy(), I
        d1 = np.full(len(P), 9.); v1 = np.full(len(P), -1); j1 = np.zeros(len(P), int); t1 = np.zeros(len(P)); D = []
        for c in range(s.k):
            i = I[:, c]; q = P - s.a[i]; t = np.clip(np.einsum('ij,ij->i', q, s.ab[i]) / s.ll[i], 0, 1); d = np.linalg.norm(q - t[:, None] * s.ab[i], axis=1) - (s.ra[i] + (s.rb[i] - s.ra[i]) * t); D.append(d); w = d < d1; d1[w] = d[w]; v1[w] = s.vid[i][w]; j1[w] = i[w]; t1[w] = t[w]
        d2 = np.full(len(P), 9.)
        for c in range(s.k): w = s.vid[I[:, c]] != v1; d2[w] = np.minimum(d2[w], D[c][w])
        o = P - s.a[j1] - t1[:, None] * s.ab[j1]; e = nrm(s.ab[j1]); x = np.einsum('ij,ij->i', o, s.fr[j1]); y = np.einsum('ij,ij->i', o, np.cross(e, s.fr[j1])); along_ = s.at[j1] + t1 * np.sqrt(s.ll[j1]); r = s.ra[j1] + (s.rb[j1] - s.ra[j1]) * t1
        return SimpleNamespace(d=d1, d2=d2, id=v1, s=along_, a=np.arctan2(y, x), r=r)
    def __call__(s, P, soft=.004, ridges=.10):
        "ridges: how deep its grain shows, as a share of its thickness"
        out = np.full(len(P), .06); m = ((P > s.box[0] - .05) & (P < s.box[1] + .05)).all(1)
        if m.any(): q = s.near(P[m]); out[m] = smin(q.d, q.d2, soft) - ridges * q.r * s.strand(q)
        return out
    @staticmethod
    def strand(q):
        "the grain of a vine: a few long furrows that wander round it, and now and then a knot where a leaf once grew. One in five is two stems wound round each other"
        two = q.id % 5 == 3; way = 1 - 2 * (q.id % 2); w = np.where(two, q.a + q.s * 30 * way, q.a * 1.5 + 9 * way * q.s + .9 * np.sin(q.s * 21 + q.id * 2.1) + q.id); u = q.s / .085 + .37 * q.id; knot = np.exp(-(((u % 1) - .5) / .085) ** 2) * (np.sin(np.floor(u) * 7.7 + q.id) > .1)
        return np.where(two, 1.5, 1.) * (np.abs(np.sin(w)) ** .7 - .65) + 1.3 * knot
    def grain(s, P): q = s.near(P); r = np.maximum(q.d + q.r, .002); return np.stack([r * np.cos(q.a) + .31 * q.id, q.s, r * np.sin(q.a) + .17 * q.id], 1)   # so that bark runs along each vine

# ---------------------------------------------------------------- leaves. Outlines are for a leaf 1 long with its stalk at 0, 0: the right half, from the stalk to the tip
SHAPE = dict(
    ivy=[(.10, -.06), (.36, .02), (.33, .18), (.54, .46), (.25, .50), (.17, .68)],   # five points, as in the coats of 1610
    oak=[(.06, .10), (.17, .17), (.19, .27), (.11, .33), (.27, .42), (.29, .54), (.14, .59), (.25, .71), (.22, .82), (.09, .86)],
    beech=[(.17, .16), (.28, .40), (.23, .66), (.10, .87)],
    vine=[(.16, -.08), (.38, .02), (.30, .12), (.52, .36), (.47, .50), (.27, .47), (.30, .68), (.16, .78)],
    long=[(.09, .12), (.17, .34), (.16, .58), (.08, .82)])
RIB = dict(ivy=[.24, .55], oak=[.24, .45, .66, .84], beech=[.34, .66], vine=[.26, .55], long=[.28, .6])
GRID = 220
class Kind:
    def __init__(s, n):
        h = A(SHAPE[n], float); s.out = np.vstack([[[0, 0.]], h, [[0, 1.]], (h * [-1, 1])[::-1]]); s.rib = np.stack([0 * A(RIB[n]), A(RIB[n])], 1); V = np.vstack([s.out, s.rib]); T = Delaunay(V).simplices; c = V[T].mean(1)
        from face import inside
        T = T[inside(c, s.out) > 1e-4]; x = V[T]; s.V = V; s.F = np.where((np.cross(np.c_[x[:, 1] - x[:, 0], 0 * x[:, 0, 0]], np.c_[x[:, 2] - x[:, 0], 0 * x[:, 0, 0]])[:, 2] > 0)[:, None], T, T[:, [0, 2, 1]]); s.edge = len(s.out)
        g = np.linspace(-.8, 1.2, GRID); X, Y = np.meshgrid(g, g, indexing='ij'); s.grid = inside(np.stack([X.ravel(), Y.ravel()], 1), s.out).reshape(X.shape)
        side = [(p[0], p[1]) for p in h if p[0] > .2] or [(.15, .5)]; s.lobes = A([side[int(i)] for i in np.linspace(0, len(side) - 1, 3).round()])
    def deep(s, x, y): return ni.map_coordinates(s.grid, [(x + .8) / 2 * (GRID - 1), (y + .8) / 2 * (GRID - 1)], order=1, mode='nearest')   # how far inside the outline
KINDS = {}
def kind(n):
    if n not in KINDS: KINDS[n] = Kind(n)
    return KINDS[n]

class Leaves:
    "a heap of leaves: each (kind, root, which way it points, which way its face looks, length, how much its tip curls, how far its halves fold up, hue, group)"
    TH = .0022
    def __init__(s, L):
        s.L = L; s.kinds = sorted({l[0] for l in L}); s.k = A([s.kinds.index(l[0]) for l in L]); s.o = A([l[1] for l in L], float); y = nrm(A([l[2] for l in L], float)); z = A([l[3] for l in L], float); z = nrm(z - y * (y * z).sum(1, keepdims=True)); s.M = np.stack([np.cross(y, z), y, z], 2); s.size, s.curl, s.fold, s.hue = [A([l[i] for l in L], float) for i in (4, 5, 6, 7)]; s.zone = [l[8] for l in L]; s.seed = np.random.default_rng(4).uniform(0, 9, len(L))
        pts, own = [], []
        for i in range(len(L)):
            K = kind(s.kinds[s.k[i]]); V = np.vstack([K.V, K.V[K.F].mean(1)]); pts.append(s.lift(i, V)); own.append(np.full(len(V), i))
        s.pts = np.concatenate(pts); s.own = np.concatenate(own); s.tree = cKDTree(s.pts); s.lo, s.hi = s.pts.min(0) - .02, s.pts.max(0) + .02; s.last = {}
    def height(s, i, x, y): return -s.curl[i] * y * np.abs(y) + s.fold[i] * np.sqrt(x * x + .0016) + .030 * np.sin(y * 7 + s.seed[i]) * np.abs(x) * 2   # the sheet: a falling tip, halves that fold up, and a wave at the edge
    def lift(s, i, V, off=0.): q = np.stack([V[:, 0], V[:, 1], s.height(np.full(len(V), i), V[:, 0], V[:, 1]) + off], 1) * s.size[i]; return s.o[i] + q @ s.M[i].T
    def find(s, P, side):
        "the leaf each place is on, and where on it"
        m = s.last.get(side)
        if m is not None and len(m[0]) == len(P) and np.abs(m[0] - P).max() < .03: return s.on(P, m[1])   # the same places again, a hair apart
        _, I = s.tree.query(P, k=12, workers=-1); best = np.full(len(P), 9.); R = [np.zeros(len(P), int)] + [np.zeros(len(P)) for _ in range(4)]
        for c in range(12):
            i = s.own[I[:, c]]; q = np.einsum('ij,ijk->ik', P - s.o[i], s.M[i]) / s.size[i][:, None]; x, y = q[:, 0], q[:, 1]; h = (q[:, 2] - s.height(i, x, y)) * s.size[i]; dp = np.zeros(len(P))
            for j, n in enumerate(s.kinds): m = s.k[i] == j; dp[m] = kind(n).deep(x[m], y[m])
            e = np.abs(h - side * s.TH) + np.maximum(-dp, 0) * s.size[i]; w = e < best; best[w] = e[w]
            for a, b in zip(R, (i, x, y, h, dp)): a[w] = b[w]
        s.last[side] = P.copy(), R[0]; return R
    def on(s, P, i):
        q = np.einsum('ij,ijk->ik', P - s.o[i], s.M[i]) / s.size[i][:, None]; x, y = q[:, 0], q[:, 1]; dp = np.zeros(len(P))
        for j, n in enumerate(s.kinds): m = s.k[i] == j; dp[m] = kind(n).deep(x[m], y[m])
        return [i, x, y, (q[:, 2] - s.height(i, x, y)) * s.size[i], dp]
    def sheet(s, side):
        "one face of every leaf, as a formula. Only right near it, which is all that painting it needs"
        def f(P): i, x, y, h, dp = s.find(P, side); d = (side * h - s.TH) * .9; return np.where((side * h > -.011) & (dp * s.size[i] > -.03), d, .05)
        return f
    def mesh(s, side, fine=0):
        V, F = [], []; n = 0
        for i in range(len(s.L)):
            K = kind(s.kinds[s.k[i]]); v, f = K.V, K.F; off = np.where(np.arange(len(v)) < K.edge, .15, 1.) * side * s.TH / s.size[i]
            for _ in range(fine):
                import trimesh; w = np.c_[v, off]; w, f = trimesh.remesh.subdivide(w[:, :3], f); v, off = w[:, :2], w[:, 2]
            p = s.lift(i, v, off); V.append(p); F.append((f if side > 0 else f[:, ::-1]) + n); n += len(p)
        return np.concatenate(V), np.concatenate(F).astype(int)
    def parts(s, K, name, w, paint, back=.5, res=1.):
        "adds both faces to a hero. w: zone -> its bones, given the leaves' roots and the places asked about. Each leaf goes as one piece unless its zone says otherwise. They go first in the list: bake.py sets the pieces out in a row, and so far along it the smallest leaves would be lost to rounding and get no paint"
        for side, nm, rs in ((1, name, res), (-1, name + 'back', res * back)):
            def wt(P, side=side): i = s.find(P, side)[0]; return w(s, i, P)
            def pt(t, side=side): return paint(t, side, *s.find(t['P'], side))
            if nm in getattr(K, 'skip', ()): continue
            K.parts.insert(0, dict(name=nm, f=s.sheet(side), lo=s.lo, hi=s.hi, high=s.mesh(side, 1), low=s.mesh(side), w=wt, paint=pt, group=0, res=rs, stuff={'*': 'leaf'}, squash=(1, 1, 1), soft=.0025))
