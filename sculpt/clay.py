"""Sculpting tools. Every piece is a solid described by a distance formula, meshed densely, then slimmed down.
Units are metres, +Y is up, the figure faces +Z and +X is its left."""
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
A = np.array

def nrm(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---- distance formulas
def smin(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k; return np.minimum(a, b) - h * h * k / 4
def smax(a, b, k): return -smin(-a, -b, k)
def blend(k, *ds):
    d = ds[0]
    for e in ds[1:]: d = smin(d, e, k)
    return d
def ell(P, c, r, R=None):
    q = P - A(c, float)
    if R is not None: q = q @ R
    r = A(r, float); a = np.linalg.norm(q / r, axis=1); b = np.linalg.norm(q / (r * r), axis=1)
    return a * (a - 1) / np.maximum(b, 1e-6)
def cap(P, a, b, r0, r1=None):
    a, b = A(a, float), A(b, float); r1 = r0 if r1 is None else r1; ab = b - a
    t = np.clip((P - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (r0 + (r1 - r0) * t)
def rbox(P, c, h, r, R=None):
    q = P - A(c, float)
    if R is not None: q = q @ R
    q = np.abs(q) - (A(h, float) - r); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def ring(P, c, ax, R, r, flat=1.):
    q = P - A(c, float); ax = nrm(A(ax, float)); h = q @ ax; rr = np.linalg.norm(q - h[:, None] * ax, axis=1); return np.hypot(rr - R, h / flat) * min(1, flat) - r

def curve(pts, n=28):
    from scipy.interpolate import CubicSpline
    p = A(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return CubicSpline(s / s[-1], p)(np.linspace(0, 1, n))
def along(P, C):
    "nearest place on a curve: share of its length, and the offset from it"
    best = np.full(len(P), 1e9); T = np.zeros(len(P)); O = np.zeros_like(P); D = np.zeros_like(P); n = len(C) - 1
    for i in range(n):
        a, b = C[i], C[i + 1]; ab = b - a; t = np.clip((P - a) @ ab / (ab @ ab), 0, 1); o = P - a - t[:, None] * ab; d = (o * o).sum(1); w = d < best
        best[w] = d[w]; T[w] = (i + t[w]) / n; O[w] = o[w]; D[w] = nrm(ab)
    return T, O, D

class Limb:
    "A frame along a bone: t runs 0 to 1 from a to b, th is the angle round it (0 = front)."
    def __init__(s, a, b, front=(0, 0, 1)):
        s.a, s.b = A(a, float), A(b, float); s.L = np.linalg.norm(s.b - s.a); s.y = (s.b - s.a) / s.L
        s.z = nrm(A(front, float) - s.y * (s.y @ A(front, float))); s.x = np.cross(s.y, s.z)
    def __call__(s, P):
        q = P - s.a; t = q @ s.y / s.L; x, z = q @ s.x, q @ s.z; return t, np.hypot(x, z), np.arctan2(x, z)
    def at(s, t, x=0, z=0): return s.a + s.y * s.L * t + s.x * x + s.z * z

def poly(th, n, k):
    "how far a round section is pulled toward an n-sided one (k from 0 round to 1 flat sides)"
    if not n or k <= 0: return 1.
    w = 2 * np.pi / n; q = (th + w / 2) % w - w / 2; return 1 - k + k * np.cos(w / 2) / np.cos(q) * 1.03
def panes(th, n, share=.62, off=0.):
    "cloth cut into n strips: 1 on a strip, 0 on the lining between, and how round each bulges"
    u = (th / (2 * np.pi) * n + off) % 1; s = np.abs(u - .5) * 2; on = 1 - sst(share - .07, share + .07, s)
    b = np.where(s < share, np.sqrt(np.clip(1 - (s / share) ** 2 * .9, 0, 1)), .55 * np.sqrt(np.clip(1 - ((1 - s) / (1 - share)) ** 2 * .9, 0, 1))); return on, b
def prof(t, pts):
    from scipy.interpolate import PchipInterpolator
    p = A(pts, float); return PchipInterpolator(p[:, 0], p[:, 1])(np.clip(t, p[0, 0], p[-1, 0]))

# ---- from formula to mesh
def grad(f, P, e=.0025): return nrm(np.stack([f(P + d * e) - f(P - d * e) for d in np.eye(3)], 1))
def mesh(f, lo, hi, h, tris):
    h = np.broadcast_to(A(h, float), 3); ax = [np.arange(l - 2 * s, u + 3 * s, s) for l, u, s in zip(lo, hi, h)]
    X = np.stack(np.meshgrid(*ax, indexing='ij'), -1); V = np.concatenate([f(c) for c in np.array_split(X.reshape(-1, 3), max(1, X.size // 900000))]).reshape(X.shape[:3])
    V[[0, -1]] = V[:, [0, -1]] = V[:, :, [0, -1]] = 1
    P, I, _, _ = marching_cubes(V, 0, spacing=tuple(h)); P = P + A([a[0] for a in ax]); D = (P, I)
    if tris < len(I): P, I = fs.simplify(P.astype(np.float32), I.astype(np.int32), 1 - tris / len(I), agg=4)
    if len(I) > 1.7 * tris:   # a long shaft stops early, its triangles being too thin: squash it to a cube first
        k = np.ptp(P, 0) ** .7; P, I = fs.simplify((P / k).astype(np.float32), I.astype(np.int32), 1 - tris / len(I), agg=4); P = P * k
    out = []
    for P, I in (D, (P, I)):
        P, I = P.astype(float), I.astype(int)
        if (np.cross(P[I[:, 1]], P[I[:, 2]]) * P[I[:, 0]]).sum() < 0: I = I[:, [0, 2, 1]]
        out.append((P, I))
    return out
