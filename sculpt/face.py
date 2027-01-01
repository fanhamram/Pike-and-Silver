"""A head made from a measured one. face.json is an average face, 468 places in centimetres. A hero's own face comes from saying where some of those places
move to: bigger eyes, a narrower jaw. The rest of the face follows smoothly, and the skull, ears and neck are added behind it."""
import json, os
from clay import *
import trimesh, scipy.ndimage as ni
from scipy.interpolate import RBFInterpolator, LinearNDInterpolator, CubicSpline
_d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'face.json'))); AVERAGE, TRI = A(_d['V']), A(_d['F'])
MID = A([0, -.5, -3.])   # everything is measured outward from here, inside the head
# which places make up what, on her left (+x); the eye and lips run round, the brow from the nose outward
EYE = [362, 398, 384, 385, 386, 387, 388, 466, 263, 249, 390, 373, 374, 380, 381, 382]; LIPS = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]; PART = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
BROW = [285, 295, 282, 283, 276]; BROWTOP = [336, 296, 334, 293, 300]
def ringed(p, n=160): p = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return CubicSpline(s, p, bc_type='periodic')(np.linspace(0, s[-1], n, endpoint=False))
def inside(q, loop):
    "how far q (x, y) is inside a closed line; less than 0 outside"
    a, b = loop, np.roll(loop, -1, 0); ab = b - a; o = np.full(len(q), 9.); w = np.zeros(len(q), bool)
    for i in range(len(a)):
        v = q - a[i]; t = np.clip(v @ ab[i] / max(ab[i] @ ab[i], 1e-12), 0, 1); o = np.minimum(o, np.hypot(*(v - t[:, None] * ab[i]).T)); c = (a[i, 1] > q[:, 1]) != (b[i, 1] > q[:, 1]); w ^= c & (q[:, 0] < ab[i, 0] * (q[:, 1] - a[i, 1]) / (ab[i, 1] if ab[i, 1] else 1e-9) + a[i, 0])
    return np.where(w, o, -o)

class Face:
    def __init__(s, place, size, moves, skull, after=None, rough=1.0):
        "place, size: where the eyes' middle is in the figure, and metres to a centimetre. moves: number -> its new place, on her left or in the middle. skull: a distance formula in centimetres for all that the face does not cover"
        s.at, s.k = A(place, float), size; src, dst = [], []
        from scipy.spatial import cKDTree
        twin = cKDTree(AVERAGE).query(AVERAGE * [-1, 1, 1])[1]
        for i, p in moves.items():
            src.append(AVERAGE[i]); dst.append(p)
            if twin[i] != i: src.append(AVERAGE[twin[i]]); dst.append(A(p) * [-1, 1, 1])
        src, dst = A(src), A(dst, float); V = AVERAGE + RBFInterpolator(src, dst - src, kernel='thin_plate_spline', smoothing=.002)(AVERAGE)
        if after: V = after(V)
        s.V = V; v, f = trimesh.remesh.subdivide_loop(V, TRI, iterations=3); q = v - MID
        an, el, r = s.polar(q); n = 481; s.g = np.linspace(-pi, pi, 2 * n - 1), np.linspace(-pi / 2, pi / 2, n); E_, A_ = np.meshgrid(s.g[1], s.g[0], indexing='ij')
        face = LinearNDInterpolator(np.stack([an, el], 1), r)(np.stack([A_.ravel(), E_.ravel()], 1)).reshape(A_.shape); on = np.isfinite(face)
        D = np.stack([np.cos(E_) * np.sin(A_), np.sin(E_), np.cos(E_) * np.cos(A_)], -1).reshape(-1, 3); lo, hi = np.full(len(D), 1.), np.full(len(D), 24.)   # how far out the skull is, by halving
        for _ in range(16): m = (lo + hi) / 2; w = skull(MID + D * m[:, None]) < 0; lo = np.where(w, m, lo); hi = np.where(w, hi, m)
        back = ((lo + hi) / 2).reshape(A_.shape); deep = ni.distance_transform_edt(on); far = ni.distance_transform_edt(~on)
        near = ni.distance_transform_edt(deep < 3, return_distances=False, return_indices=True); gap = np.where(on, np.nan_to_num(face) - back, 0.); gap = np.where(deep < 3, gap[near[0], near[1]], gap); hold = deep >= 3
        for sig, times in ((14, 30), (6, 30), (3, 20)):   # how far face and skull are apart at the edge, carried on smoothly past it until it fades away
            for _ in range(times): gap = np.where(hold, gap, ni.gaussian_filter(gap, sig, mode=('nearest', 'wrap')))
        R = back + gap * np.where(hold, 1, sst(75, 0, far))
        R = ni.gaussian_filter(R, rough, mode=('nearest', 'wrap')); gy, gx = np.gradient(R, s.g[1][1] - s.g[1][0], s.g[0][1] - s.g[0][0]); steep = np.hypot(gy, gx / np.maximum(np.cos(E_), .15)) / R
        s.R, s.c = R, ni.gaussian_filter(1 / np.sqrt(1 + np.minimum(steep, 1.6) ** 2), 2.5)
        pt = lambda I: V[I]; s.eye = ringed(pt(EYE)); s.lips = ringed(pt(LIPS)); s.part = pt(PART); s.brow = pt(BROW); s.browtop = pt(BROWTOP)
    def polar(s, q): r = np.linalg.norm(q, axis=1); return np.arctan2(q[:, 0], q[:, 2]), np.arcsin(np.clip(q[:, 1] / np.maximum(r, 1e-9), -1, 1)), r
    def cm(s, P): return (P - s.at) / s.k + A([0, 2.6, 0])
    def m(s, q): return (A(q, float) - A([0, 2.6, 0])) * s.k + s.at
    def surface(s, x, y):
        "how far forward the face is at x, y"
        z = np.linspace(9.5, -2, 460); d = s.raw(np.stack([0 * z + x, 0 * z + y, z], 1)); return z[int(np.argmax(d < 0))]
    def raw(s, q):
        an, el, r = s.polar(q - MID); n = len(s.g[1]); ij = [(el + pi / 2) / pi * (n - 1), (an + pi) / (2 * pi) * (2 * n - 2)]; return (r - ni.map_coordinates(s.R, ij, order=1, mode='nearest')) * ni.map_coordinates(s.c, ij, order=1, mode='nearest')
    def __call__(s, P): return s.raw(s.cm(P)) * s.k
pi = np.pi
