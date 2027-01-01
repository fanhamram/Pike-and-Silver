"""Shared steps for scenery: solids from distance formulas (rocks, trunks, masonry), leaves cut from sheets, one painted texture, one .glb.
Everything is sculpted about 2 units tall and scaled in the game. Light is painted mostly from above, because the game turns each copy a different way."""
import json, struct, io, time
import xatlas, trimesh, scipy.ndimage as ni
from PIL import Image
from trimesh.ray.ray_pyembree import RayMeshIntersector as Rays
from clay import *
from bake import ramp, noise, hexc
pi = np.pi; KEY = nrm(A([.18, .93, .30]))
C = dict(  # dark to light, the hue shifting on the way
    lime=['2e2a48', '56506c', '84808c', 'aea69e', 'd0c7b4', 'eae4d0', 'fdfbee'], marble=['3e3a60', '6e6a8c', 'a09cac', 'ccc6c4', 'e6e0d4', 'f6f2e6', 'ffffff'],
    turf=['1c2c28', '34482c', '516836', '708642', '92a452', 'b8c270', 'dcdc9c'], olive=['1a2834', '2f4640', '4c6850', '6f8a62', '95aa78', 'bccb9a', 'e2e8c4'],
    cypress=['0c1c2c', '14342f', '205036', '34703e', '55924a', '86b25c', 'c0d488'], bark=['22141e', '44302e', '6a4e40', '8f7056', 'b29474', 'd2b896', 'eedcbc'],
    lavender=['2c1c58', '4c3490', '7050c0', '9474dc', 'b89af0', 'd8c2fc', 'f4eaff'], poppy=['4c0620', '8c1024', 'c8242a', 'ea4430', 'fc7046', 'ffa878', 'ffe0c0'], broom=['5a3410', '9a6414', 'd09a1c', 'f0c42c', 'ffe250', 'fff094', 'fffcdc'],
    stone=['4a2230', '7c4236', 'ac6e42', 'd09a58', 'e8be7c', 'f6dca2', 'fff4d4'], palm=['0c2430', '144434', '246a38', '45903c', '78b244', 'b0ce5c', 'e2e890'], trunk=['2a141c', '54302a', '80523a', 'a8764c', 'cc9c68', 'e6c490', 'fae6be'],
    dates=['3a0e14', '6e2416', 'a4481a', 'd07426', 'eca040', 'fcc874', 'fff0c0'], aloe=['0e2838', '1c4c4c', '347460', '5a9a74', '8cbc8a', 'c0daa8', 'eaf4d0'], dry=['3a2424', '664430', '96703e', 'c09a54', 'dcbe74', 'f0dc9e', 'fff6d0'],
    clay=['3c1420', '742c26', 'ac4c2e', 'd4703c', 'ec965a', 'fabe88', 'ffe6c4'], blue=['0e0c40', '16247c', '1c48b0', '2a74d4', '4ca4ec', '90d0fa', 'dcf4ff'], red=['30081c', '64102a', 'a01c2c', 'cc3432', 'e85c42', 'fa9068', 'ffd4b0'], gold=['3a1820', '78381e', 'b86e1e', 'e4a42c', 'fcd050', 'fff0a0', 'fffff0'],
    meadow=['0e2a2c', '1c5236', '2f7c38', '55a63c', '8cc84a', 'c4e26a', 'f0f6a8'],
    plain=['5a5a60', '80807e', 'a4a49c', 'c4c4b8', 'dedece', 'f2f2e6', 'ffffff'], cloth=['4c3a50', '806a70', 'b09a8e', 'd6c4aa', 'ece0c6', 'f8f2e0', 'fffefa'])
def tone(k, c): return ramp(k, C[c])
def mix(a, b, k): return a + (b - a) * np.asarray(k)[..., None]
def rot(v, ax, an): ax = nrm(A(ax, float)); return v * np.cos(an) + np.cross(ax, v) * np.sin(an) + ax * (v @ ax)[..., None] * (1 - np.cos(an))
def Ry(a): c, s = np.cos(a), np.sin(a); return A([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def slim(P, I, tris):
    "fewer triangles, keeping flat walls flat and corners sharp"
    import pymeshlab as ml
    m = ml.MeshSet(); m.add_mesh(ml.Mesh(P, I.astype(np.int32))); m.meshing_decimation_quadric_edge_collapse(targetfacenum=int(tris), qualitythr=.4, preservenormal=True, preservetopology=False, planarquadric=True, planarweight=.002, optimalplacement=True); q = m.current_mesh(); return q.vertex_matrix().astype(float), q.face_matrix().astype(int)

class Prop:
    def __init__(s, name, size=512, res=None): s.name, s.size, s.T, s.parts, s.t0 = name, size, res or size * 2, [], time.time(); s.plain_shadow = False   # True: the leaves cast no shadow, only the crown under them, which is far less to draw
    def solid(s, f, lo, hi, h, tris, paint, sway=None, res=1.):
        hi_, _ = mesh(f, lo, hi, h, 10 ** 9)
        lo_ = slim(*hi_, tris)
        s.parts.append(dict(f=f, high=hi_, P=lo_[0], I=lo_[1], N=grad(f, lo_[0]), a=np.zeros((len(lo_[0]), 3)), paint=paint, sway=sway, res=res)); return s
    def sheets(s, P, I, a, paint, up=.6, sway=None, res=1., N=None):
        "thin leaves. a: three numbers per point the painter can use, usually how far along, how far across, and which leaf"
        P, I = A(P, float), A(I, int); n = np.zeros_like(P); fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
        for k in range(3): np.add.at(n, I[:, k], fn)
        n = nrm(n); n[n[:, 1] < 0] *= -1; n = nrm(n * (1 - up) + A([0, up, 0])) if N is None else N
        s.parts.append(dict(f=None, high=(P, I), P=P, I=I, N=n, a=A(a, float), paint=paint, sway=sway, res=res)); return s
    def value(s, t, y0=None, y1=None):
        lo, hi = s.span if y0 is None else (y0, y1); L = .5 + .5 * (t['N'] @ KEY); ao = sst(.05, .95, t['ao']); gy = (t['P'][:, 1] - lo) / max(hi - lo, 1e-6); br = noise(t['P'] * [1, .5, 1], 14) * .6 + noise(t['P'], 34) * .4 - .5
        return .04 + (.10 + .74 * L ** 1.25) * (.36 + .64 * ao) + (gy - .5) * .16 + br * .09 + .20 * np.clip(t['cv'], 0, 1) - .24 * np.clip(-t['cv'], 0, 1)
    def save(s, folder):
        off = 0; P, I, N, a, pid, sw = [], [], [], [], [], []
        for j, p in enumerate(s.parts):
            P.append(p['P']); I.append(p['I'] + off); N.append(p['N']); a.append(p['a']); pid.append(np.full(len(p['P']), j)); q = p['sway']; sw.append(np.zeros(len(p['P'])) if q is None else q(p['P'], p['a'])); off += len(p['P'])
        P, I, N, a, pid, sw = [np.concatenate(x) for x in (P, I, N, a, pid, sw)]
        # drop what is buried inside other solids
        deep = np.zeros(len(P), bool)
        for j, p in enumerate(s.parts):
            if p['f'] is None: continue
            m = pid != j; lo, hi = p['high'][0].min(0), p['high'][0].max(0); m &= ((P > lo) & (P < hi)).all(1)
            if m.any(): d = np.zeros(len(P)); d[m] = p['f'](P[m]); deep |= d < -.03
        I = I[~deep[I].all(1)]; s.span = (P[:, 1].min(), P[:, 1].max()); T = s.T; res = A([p['res'] for p in s.parts])[pid]
        at = xatlas.Atlas(); at.add_mesh((P * res[:, None] + pid[:, None] * A([9., 0, 0])).astype(np.float32), I.astype(np.uint32), N.astype(np.float32)); co = xatlas.ChartOptions(); co.max_iterations = 2; co.max_cost = 6.; po = xatlas.PackOptions(); po.resolution = T; po.padding = 4; po.bilinear = True
        at.generate(co, po); vm, F, uv = at[0]; F = F.astype(int); uv = uv * [at.width / max(at.width, at.height), at.height / max(at.width, at.height)]; P, N, a, pid, sw = P[vm], N[vm], a[vm], pid[vm], sw[vm]
        px = uv * T - .5; tri = np.full((T, T), -1, np.int32); bar = np.zeros((T, T, 3), np.float32)
        for i, f in enumerate(F):
            A_, B_, C_ = px[f]; lo = np.maximum(np.floor(np.minimum(np.minimum(A_, B_), C_)).astype(int), 0); hi = np.minimum(np.ceil(np.maximum(np.maximum(A_, B_), C_)).astype(int), T - 1); D = (B_[0] - A_[0]) * (C_[1] - A_[1]) - (C_[0] - A_[0]) * (B_[1] - A_[1])
            if abs(D) < 1e-9: continue
            x = np.arange(lo[0], hi[0] + 1); y = np.arange(lo[1], hi[1] + 1)[:, None]; w1 = ((x - A_[0]) * (C_[1] - A_[1]) - (C_[0] - A_[0]) * (y - A_[1])) / D; w2 = ((B_[0] - A_[0]) * (y - A_[1]) - (x - A_[0]) * (B_[1] - A_[1])) / D; w0 = 1 - w1 - w2
            Y, X = np.nonzero((w0 >= -.03) & (w1 >= -.03) & (w2 >= -.03)); tri[lo[1] + Y, lo[0] + X] = i; bar[lo[1] + Y, lo[0] + X] = np.stack([w[Y, X] for w in (w0, w1, w2)], 1)
        Y, X = np.nonzero(tri >= 0); f = F[tri[Y, X]]; w = np.clip(bar[Y, X], 0, 1); w /= w.sum(1, keepdims=True); E = lambda q: np.einsum('ij,ijk->ik', w, q[f]); p, n, at_ = E(P), nrm(E(N)), E(a); q = pid[f[:, 0]]; cv = np.zeros(len(p))
        for j, pt in enumerate(s.parts):
            i = np.nonzero(q == j)[0]; g = pt['f']
            if g is None or not len(i): continue
            x0 = p[i].copy(); x = x0
            for _ in range(3): d = g(x); Gd = np.stack([g(x + v * .002) - g(x - v * .002) for v in np.eye(3)], 1) / .004; x = x - np.clip(d / np.maximum((Gd * Gd).sum(1), .05), -.03, .03)[:, None] * Gd
            far = np.linalg.norm(x - x0, axis=1) > .08; x[far] = x0[far]; p[i] = x; n[i] = grad(g, x, .004); e = .010; cv[i] = (sum(g(x + v * e) + g(x - v * e) for v in np.eye(3)) - 6 * g(x)) / e
        V, J, o = [], [], 0
        for pt in s.parts: v, t = pt['high']; V.append(v); J.append(t + o); o += len(v)
        v, t = A([[-6, 0, -6], [6, 0, -6], [6, 0, 6], [-6, 0, 6.]]), A([[0, 2, 1], [0, 3, 2]]); V.append(v); J.append(t + o)     # the ground
        tm = trimesh.Trimesh(np.concatenate(V), np.concatenate(J), process=False); rays = Rays(tm); k3 = np.nonzero((Y % 3 == 0) & (X % 3 == 0))[0]; o3 = p[k3] + n[k3] * .028; rng = np.random.default_rng(1); occ = np.zeros(len(k3)); K = 26
        for _ in range(K):
            d = nrm(nrm(rng.normal(size=o3.shape)) + n[k3] * 1.02); loc, ir, _ = rays.intersects_location(o3, d, multiple_hits=False); occ[ir] += np.clip(1 - np.linalg.norm(loc - o3[ir], axis=1) / .6, 0, 1)
        g0 = np.zeros((T // 3 + 1, T // 3 + 1)); g1 = g0.copy(); g0[Y[k3] // 3, X[k3] // 3] = 1 - occ / K; g1[Y[k3] // 3, X[k3] // 3] = 1; ao = ni.gaussian_filter(g0, .9) / np.maximum(ni.gaussian_filter(g1, .9), 1e-6); ao = ni.map_coordinates(ao, [Y / 3, X / 3], order=1); ao = np.where(ao > 0, ao, .6)
        tx = dict(P=p, N=n, a=at_, ao=ao, cv=np.clip(cv * .5, -1, 1)); col = np.zeros((len(p), 3))
        for j, pt in enumerate(s.parts):
            i = np.nonzero(q == j)[0]
            if len(i): col[i] = pt['paint']({k: v[i] for k, v in tx.items()})
        img = np.zeros((T, T, 3), np.float32); on = np.zeros((T, T), bool); img[Y, X] = np.clip(col, 0, 1); on[Y, X] = 1; ix = ni.distance_transform_edt(~on, return_distances=False, return_indices=True); img = img[ix[0], ix[1]]; im = Image.fromarray((img * 255 + .5).astype(np.uint8)).resize((s.size, s.size), Image.LANCZOS)
        solid = A([p['f'] is not None for p in s.parts]); S = F[solid[pid[F[:, 0]]]] if solid.any() and not solid.all() and s.plain_shadow else None
        glb('%s/%s.glb' % (folder, s.name), P, N, uv, sw, F, im, S); print('%-14s %5d triangles  %.0fs' % (s.name, len(F), time.time() - s.t0), flush=True)

def glb(path, P, N, uv, sw, F, im, S=None):
    buf = bytearray(); views, acc = [], []
    def put(a, ct, ty, tgt, mm=False):
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=tgt)); buf.extend(a.tobytes()); acc.append(dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(acc) - 1
    f4 = np.float32; at = dict(POSITION=put(P.astype(f4), 5126, 'VEC3', 34962, True), NORMAL=put(N.astype(f4), 5126, 'VEC3', 34962), TEXCOORD_0=put(uv.astype(f4), 5126, 'VEC2', 34962), TEXCOORD_1=put(np.stack([sw, sw * 0], 1).astype(f4), 5126, 'VEC2', 34962)); ix = put(F.reshape(-1).astype(np.uint32), 5125, 'SCALAR', 34963); more = [] if S is None else [dict(name='Shadow', primitives=[dict(attributes=dict(POSITION=at['POSITION'], NORMAL=at['NORMAL'], TEXCOORD_1=at['TEXCOORD_1']), indices=put(S.reshape(-1).astype(np.uint32), 5125, 'SCALAR', 34963))])]
    o = io.BytesIO(); im.save(o, 'JPEG', quality=91, subsampling=0); b = o.getvalue()
    while len(buf) % 4: buf.append(0)
    views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b))); buf.extend(b)
    while len(buf) % 4: buf.append(0)
    G = dict(asset=dict(version='2.0', generator='Pike and Silver scenery'), scene=0, scenes=[dict(nodes=list(range(1 + len(more))))], nodes=[dict(name='Prop', mesh=0)] + [dict(name='Shadow', mesh=1) for m in more], meshes=[dict(name='Prop', primitives=[dict(attributes=at, indices=ix, material=0)])] + more, materials=[dict(name='painted_light', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=1))],
             textures=[dict(source=0, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9987)], images=[dict(bufferView=len(views) - 1, mimeType='image/jpeg')], buffers=[dict(byteLength=len(buf))], bufferViews=views, accessors=acc)
    js = json.dumps(G, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + buf)

# ---- shapes several props share
def blade(root, d, side, L, w, droop, n=4, fold=.25, taper=None, leaf=0.):
    "one leaf: a strip from root along d, bending down by droop, folded along its middle. Returns points, triangles, marks"
    P, a, I = [], [], []; x = A(root, float); d = nrm(A(d, float)); side = nrm(A(side, float))
    for i in range(n + 1):
        u = i / n; ww = w * (taper(u) if taper else np.sin(pi * min(u * .85 + .12, 1)) ** .8); up = nrm(np.cross(side, d)); up = up if up[1] >= 0 else -up
        P += [x - side * ww + up * ww * fold, x, x + side * ww + up * ww * fold]; a += [(u, -1, leaf), (u, 0, leaf), (u, 1, leaf)]; x = x + d * L / n; d = nrm(d + A([0, -droop / n, 0]))
        if i < n: b = 3 * i; I += [(b, b + 1, b + 4), (b, b + 4, b + 3), (b + 1, b + 2, b + 5), (b + 1, b + 5, b + 4)]
    return P, I, a
def join(bits):
    P, I, a, o = [], [], [], 0
    for p, i, m in bits: P += list(p); I += [tuple(np.add(t, o)) for t in i]; a += list(m); o += len(p)
    return P, I, a
def facets(P, c, r, seed, n=11, k=.03, flat=0., squash=1.):
    "a cracked block: a ball cut by planes"
    g = np.random.default_rng(seed); q = (P - A(c, float)) / [1, squash, 1]; d = np.linalg.norm(q, axis=1) - r * 1.12
    for i in range(n):
        v = nrm(g.normal(size=3) * [1, .75, 1]); d = smax(d, q @ v - r * g.uniform(.62, .98), k)
    if flat: d = smax(d, q[:, 1] - r * flat, k)
    return d * min(1, squash)
def strata(P, f, amp, seed=0): y = P[:, 1] * f + 1.4 * noise(P + seed, 2.2); return amp * (np.abs(y % 1 - .5) ** .5)
