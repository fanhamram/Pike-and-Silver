"""Lays the slim mesh out flat, reads the full sculpt behind every texel, and paints it."""
import numpy as np, xatlas, trimesh, scipy.ndimage as ni
from clay import *
from trimesh.ray.ray_pyembree import RayMeshIntersector as Rays

def hexc(s): return A([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def ramp(k, stops):
    x = np.linspace(0, 1, len(stops)); c = A([hexc(s) for s in stops]); k = np.clip(k, 0, 1); return np.stack([np.interp(k, x, c[:, i]) for i in range(3)], 1)
_r = np.random.default_rng(7); _N = ni.gaussian_filter(_r.random((48, 48, 48)), 1., mode='wrap'); _N = (_N - _N.min()) / np.ptp(_N)
def noise(P, f): return ni.map_coordinates(_N, [(P[:, i] * f + 7.3 * i) % 48 for i in range(3)], order=1, mode='grid-wrap')

def assemble(parts):
    "join the slim pieces and drop what is buried inside other pieces"
    P, I, N, pid, W = [], [], [], [], []; o = 0
    for j, p in enumerate(parts):
        v, f = p['low']; deep = np.zeros(len(v), bool); mid = np.concatenate([v[f].mean(1), v[f[:, [0, 1]]].mean(1), v[f[:, [1, 2]]].mean(1), v[f[:, [2, 0]]].mean(1)]); under = np.zeros(len(mid), bool)
        for i, q in enumerate(parts):
            if i == j or q['group'] != p['group']: continue
            for at, out in ((v, deep), (mid, under)):   # a long triangle can have all its corners buried and still show
                m = ((at > A(q['lo']) - .01) & (at < A(q['hi']) + .01)).all(1)
                if m.any(): d = np.zeros(len(at)); d[m] = q['f'](at[m]); out |= d < -.022
        f = f[~(deep[f].all(1) & under.reshape(4, -1).all(0))]; u, inv = np.unique(f, return_inverse=True); v = v[u]; f = inv.reshape(-1, 3)
        P.append(v); I.append(f + o); N.append(grad(p['f'], v, p.get('soft', .0025))); pid.append(np.full(len(v), j)); W.append(p['w'](v)); o += len(v)
    return [np.concatenate(x) for x in (P, I, N, pid, W)]

def bake(parts, T, hard=0.):
    P, I, N, pid, W = assemble(parts); S = A([p.get('res', 1.) for p in parts])
    at = xatlas.Atlas(); L = A([p.get('squash', (1, 1, 1)) for p in parts], float)[pid]; at.add_mesh((P * L * S[pid][:, None] + pid[:, None] * A([9., 0, 0])).astype(np.float32), I.astype(np.uint32), nrm(N / L).astype(np.float32))
    co = xatlas.ChartOptions(); co.max_iterations = 2; co.max_cost = 4.; po = xatlas.PackOptions(); po.resolution = T; po.padding = 5; po.bilinear = True
    at.generate(co, po); vm, F, uv = at[0]; F = F.astype(int); k = max(at.width, at.height); uv = uv * [at.width / k, at.height / k]
    R = dict(P=P[vm], N=N[vm], W=W[vm], pid=pid[vm], I=F, uv=uv); fn = nrm(np.cross(R['P'][F[:, 1]] - R['P'][F[:, 0]], R['P'][F[:, 2]] - R['P'][F[:, 0]]))
    px = uv * T - .5; tri = np.full((T, T), -1, np.int32); bar = np.zeros((T, T, 3), np.float32)
    for i, f in enumerate(F):
        a, b, c = px[f]; lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int), 0); hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int), T - 1)
        D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(D) < 1e-9: continue
        x = np.arange(lo[0], hi[0] + 1); y = np.arange(lo[1], hi[1] + 1)[:, None]
        w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / D; w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / D; w0 = 1 - w1 - w2
        yy, xx = np.nonzero((w0 >= -.02) & (w1 >= -.02) & (w2 >= -.02)); tri[lo[1] + yy, lo[0] + xx] = i; bar[lo[1] + yy, lo[0] + xx] = np.stack([w[yy, xx] for w in (w0, w1, w2)], 1)
    Y, X = np.nonzero(tri >= 0); ti = tri[Y, X]; f = F[ti]; w = np.clip(bar[Y, X], 0, 1); w /= w.sum(1, keepdims=True)
    p = np.einsum('ij,ijk->ik', w, R['P'][f]); q = R['pid'][f[:, 0]]; n = np.zeros_like(p); cv = np.zeros(len(p))
    for j, pt in enumerate(parts):
        i = np.nonzero(q == j)[0]
        if not len(i): continue
        g, x0 = pt['f'], p[i].copy(); x = x0
        for _ in range(3):
            e = .002; d = g(x); G = np.stack([g(x + v * e) - g(x - v * e) for v in np.eye(3)], 1) / (2 * e); x = x - np.clip(d / np.maximum((G * G).sum(1), .05), -.02, .02)[:, None] * G
        far = np.linalg.norm(x - x0, axis=1) > .05; x[far] = x0[far]; p[i] = x; n[i] = grad(g, x); e = .007
        G = np.linalg.norm(np.stack([g(x + v * .003) - g(x - v * .003) for v in np.eye(3)], 1) / .006, axis=1)
        cv[i] = (sum(g(x + v * e) + g(x - v * e) for v in np.eye(3)) - 6 * g(x)) / e / np.maximum(G, .3)
    # light reaching each point, from the full sculpt
    V, J = [], []; o = 0
    for j, pt in enumerate(parts): v, t = pt['high']; V.append(v + [pt['group'] * 20, 0, 0]); J.append(t + o); o += len(v)
    tm = trimesh.Trimesh(np.concatenate(V), np.concatenate(J), process=False); rays = Rays(tm); cen = tm.triangles_center
    s = np.nonzero((Y % 3 == 0) & (X % 3 == 0))[0]; a = p[s] + n[s] * .005 + A([pt['group'] for pt in parts])[q[s]][:, None] * A([20., 0, 0]); rng = np.random.default_rng(1); occ = np.zeros(len(s)); K = 28
    for _ in range(K):
        d = nrm(nrm(rng.normal(size=a.shape)) + n[s] * 1.02); h = rays.intersects_first(a, d); hh = h >= 0; occ[hh] += np.clip(1 - np.linalg.norm(cen[h[hh]] - a[hh], axis=1) / .4, 0, 1)
    g0 = np.zeros((T // 3 + 1, T // 3 + 1)); g1 = g0.copy(); g0[Y[s] // 3, X[s] // 3] = 1 - occ / K; g1[Y[s] // 3, X[s] // 3] = 1
    ao = (ni.gaussian_filter(g0, .9) / np.maximum(ni.gaussian_filter(g1, .9), 1e-6)); ao = ni.map_coordinates(ao, [Y / 3, X / 3], order=1); ao = np.where(ao > 0, ao, .6)
    return R, dict(Y=Y, X=X, P=p, N=n, Nf=fn[ti], pid=q, ao=ao, cv=np.clip(cv * .5, -1, 1), T=T)

def sheet(t, col, out):
    T = t['T']; img = np.zeros((T, T, 3), np.float32); on = np.zeros((T, T), bool); img[t['Y'], t['X']] = np.clip(col, 0, 1); on[t['Y'], t['X']] = 1
    ix = ni.distance_transform_edt(~on, return_distances=False, return_indices=True); img = img[ix[0], ix[1]][::-1]
    from PIL import Image
    return Image.fromarray((img * 255 + .5).astype(np.uint8)).resize((out, out), Image.LANCZOS)
