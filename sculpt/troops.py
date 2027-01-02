"""The four troops: marble hoplites and putti for the Pantheon, jackal-headed troopers and ba-birds for the Balance.
python troops.py hoplite|putto|jackal|ba out.pkl

They come in crowds and are seen small, so they are chunky, light on triangles, and carry their side's colour in one big shape each.
What the references say, and where it went:
- Hoplite: a bronze cuirass hammered into the shape of a chest, flaring at the waist over strips of leather; a helmet of one piece with almond
  eyes and a long nose guard; a shield dished like a bowl with a flat rim, the forearm through its middle and the hand at its edge. Its sign is
  a Gorgon's head, like the bronze one from a shield found at Olympia and the painted one on the Chigi vase.
- Putto: Duquesnoy's, pudgy babies with large heads, round bellies and soft creases instead of joints.
- Jackal: the black jackal of Anubis in a striped headcloth. His sickle sword goes by Tutankhamun's, a handle a fifth of its length, then a
  straight shank, then a half-moon sharpened on the outside. A cowhide shield 1.7 times as high as wide with a round top, and a bull's tail at his belt.
- Ba-bird: wooden ones with a gilded face, a striped wig, a red sun disk, a broad collar and many-coloured wings.
Anything the same on both sides is slimmed down as one half and mirrored, which keeps faces straight with few triangles."""
from common import *

def slim(P, I, tris, half=False):
    "fewer triangles, spent where the shape bends. half: one half, closed by a wall at x = 0, which is taken off and replaced by a mirrored copy"
    import pymeshlab as ml, trimesh
    c = trimesh.graph.connected_component_labels(trimesh.Trimesh(P, I, process=False).face_adjacency, node_count=len(I)); I = I[np.bincount(c)[c] > .004 * len(I)]; u, v = np.unique(I, return_inverse=True); P, I = P[u], v.reshape(-1, 3)   # crumbs
    m = ml.MeshSet(); m.add_mesh(ml.Mesh(P, I.astype(np.int32))); less = lambda n: m.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n), qualitythr=.3, preservenormal=True, planarquadric=True, planarweight=.0008, optimalplacement=True)
    get = lambda: (m.current_mesh().vertex_matrix().astype(float), m.current_mesh().face_matrix().astype(int)); wall = lambda P, I: (np.abs(P[I, 0]).max(1) < .004) & (nrm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]))[:, 0] < -.9)
    if not half: less(tris); return get()
    less(tris * .6); P, I = get(); less(tris / 2 + wall(P, I).sum() * .9); P, I = get(); I = I[~wall(P, I)]
    e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); b = np.unique(u[n == 1]); P[b, 0] = 0
    t = trimesh.Trimesh(np.concatenate([P, P * [-1, 1, 1]]), np.concatenate([I, I[:, ::-1] + len(P)]), process=True); t.remove_unreferenced_vertices(); return A(t.vertices), A(t.faces)
def sculptor(K):
    "K.add, but slimmed by slim, with the number of triangles meant as it stands. mirror: the same on both sides. hide: where it is always covered and can go"
    def add(name, f, lo, hi, tris, w, paint, mirror=False, hide=None, **k):
        K.add(name, f, lo, hi, 10 ** 9, w, paint, **k); q = K.parts[-1]
        if q['low'] is None: return
        if not np.isscalar(tris): q['low'] = tris; return   # laid by hand
        P, I = q['low']; h = A(k.get('h', .0065)) * 1.
        if mirror: P, I = mesh(lambda P: np.maximum(f(P), -P[:, 0]), A([-.01, lo[1], lo[2]]), hi, h, 10 ** 9)[0]
        P, I = slim(P, I, tris, mirror)
        if hide is not None: I = I[~hide(P)[I].all(1)]; u, v = np.unique(I, return_inverse=True); P, I = P[u], v.reshape(-1, 3)
        q['low'] = P, I
    return add
def plate(c, outline, scales, front, back):
    "a shield's mesh, laid by hand so that its edge stays a clean curve: rings of its outline, each a share of the whole. front, back: how high each side stands at a place"
    o = A(outline, float); o = o[::-1] if (o[:, 0] * np.roll(o[:, 1], -1) - o[:, 1] * np.roll(o[:, 0], -1)).sum() < 0 else o; n = len(o); P, I = [], []
    for z, flip in ((front, 0), (back, 1)):
        b = len(P) * 1; r = [o * s for s in scales] + [o[:1] * 0]; at = sum(len(x) for x in P) if P else 0; q = np.concatenate(r); P.append(np.column_stack([q, z(q[:, 0], q[:, 1])])); j = np.arange(n); k = (j + 1) % n; f = []
        for i in range(len(scales) - 1): a, d = i * n, (i + 1) * n; f += [np.column_stack([a + j, a + k, d + j]), np.column_stack([a + k, d + k, d + j])]
        f += [np.column_stack([(len(scales) - 1) * n + j, (len(scales) - 1) * n + k, 0 * j + len(scales) * n])]; f = np.concatenate(f) + at; I.append(f[:, ::-1] if flip else f)
    m = len(P[0]); I.append(np.concatenate([np.column_stack([j, m + j, k]), np.column_stack([k, m + j, m + k])])); return np.concatenate(P) + c, np.concatenate(I)
def bump(x, c, w, p=4): return np.exp(-np.abs((x - c) / w) ** p)   # 1 on a plateau, falling off quickly
def rimmed(c, g, e, k=.38): return dark(mix(c, g, e), e, k)   # an edging of another colour with a drawn line along it

def segs(P, S):
    "smooth skin weights from the nearest bones: S maps a bone to (from, to, how far it reaches)"
    d = {n: np.maximum(cap(P, a, b, 0), 0) / r for n, (a, b, r) in S.items()}; m = np.min(list(d.values()), 0); return {n: np.exp(-((v - m) / .30) ** 2 * 3) * (v < m + .6) for n, v in d.items()}
def person(K, tp, arm, leg, foot, extra=None, flat=.80, belly=0., delt=0.):
    "one smooth body: trunk, arms and legs, with weights. delt: how far the shoulder muscle stands out"
    J, dy = K.J, K.up; m = A([-1, 1, 1]); T = {'Hips': (J['hips'] + [0, -.04, 0], J['hips'] + [0, .03, 0], .17), 'Spine': (J['spine'], J['spine'] + [0, .05, 0], .17), 'Chest': (J['chest'], J['chest'] + [0, .16, 0], .19), 'Neck': (J['neck'], J['head'], .07)}
    for s, k in (('L', A([1, 1, 1])), ('R', m)):
        a, e, w, t, n, f = [J[q] * k for q in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; T.update({'UpperArm.' + s: (a, e, .09), 'Forearm.' + s: (e, w, .08), 'Thigh.' + s: (t, n, .13), 'Shin.' + s: (n, f, .10), 'Foot.' + s: (f, f + [0, -.05, .10], .08)})
    def f(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); y = X[:, 1] - dy; r = np.hypot(X[:, 0], X[:, 2] / flat); lo, hi = tp[0][0], tp[-1][0]; d = smax((r - prof(y, tp) - belly * np.exp(-((y - 1.06) / .10) ** 2) * np.clip(X[:, 2] / .15, 0, 1)) * flat, np.maximum(y - hi, lo - y), .03)
        a, e, w = J['shoulder'], J['elbow'], J['wrist']; U, F = Limb(a, e), Limb(e, w); t, rr, th = U(X); q = smax((rr - prof(t, [(-.25, arm[0] * .8), (0, arm[0]), (.5, arm[1]), (1, arm[2]), (1.15, arm[2] * .8)]) - delt * np.exp(-((t - .18) / .20) ** 2) + delt * .55 * np.exp(-((t - .42) / .06) ** 2)) * .9, np.maximum(-.3 - t, t - 1.15) * U.L, .02); t, rr, _ = F(X); q = blend(.025, q, smax((rr - prof(t, [(-.2, arm[2] * .8), (0, arm[2]), (.3, arm[3]), (1, arm[4])])) * .9, np.maximum(-.2 - t, t - 1.02) * F.L, .02)); d = blend(.045, d, q)
        t_, n, g = J['thigh'], J['knee'], J['ankle']; U, F = Limb(t_, n), Limb(n, g); t, rr, _ = U(X); q = smax((rr - prof(t, [(-.2, leg[0] * .9), (.1, leg[0]), (.6, leg[1]), (1, leg[2]), (1.15, leg[2] * .85)])) * .9, np.maximum(-.25 - t, t - 1.12) * U.L, .02); t, rr, th = F(X); q = blend(.03, q, smax((rr - prof(t, [(-.2, leg[2] * .8), (0, leg[2]), (.3, leg[3]), (.8, leg[4]), (1.1, leg[4])]) * (1 - .12 * np.cos(th) * np.exp(-((t - .3) / .25) ** 2))) * .9, np.maximum(-.2 - t, t - 1.1) * F.L, .02))
        fo = A([g[0], 0, g[2]]); z = X[:, 2] - fo[2]; X2 = np.stack([X[:, 0] - fo[0] - .12 * z, X[:, 1], z], 1); q = blend(.03, q, ell(X2, (0, foot[1] * .5, .055), (foot[0], foot[1] * .62, foot[2]))); q = blend(.03, q, ell(X2, (0, foot[1] * .6, -.02), (foot[0] * .8, foot[1] * .8, .06))); d = blend(.05, d, q); d = np.maximum(d, -X[:, 1]); return d if extra is None else extra(X, d, P)
    def w(P):
        S = segs(P, T); sd = {'L': sst(-.02, .02, P[:, 0]), 'R': sst(.02, -.02, P[:, 0])}; return K.Wt(**{n.replace('.', '_'): (lambda q, v=v, n=n: v * (sd[n[-1]] if n[-2] == '.' else 1.)) for n, v in S.items()})(P)
    x = J['wrist'][0] + .06; return f, A([-x, -.02, -.32]), A([x, 1.66 + dy, .34]), w
def sandal(K, foot):
    "a sole and straps on a bare foot: how far each place is from its ankle's foot, and which parts are strap or sole"
    g = K.J['ankle']
    def at(P): x = np.abs(P[:, 0]); z = P[:, 2] - g[2]; return x - g[0] - .12 * z, P[:, 1], z, x < .42
    def straps(P): x, y, z, on = at(P); return np.maximum.reduce([bump(z, .075, .013), bump(z, .020 + .25 * (y - .06), .012), bump(x, 0, .010) * (z > .03) * (z < .12)]) * (y < foot[1] * 1.5) * (y > .012) * on
    def sole(P): x, y, z, on = at(P); return sst(.026, .020, y) * on
    return straps, sole

def plumage(F):
    F = [(A([x, y]), A([np.cos(t), np.sin(t)]), L, W, h, k) for x, y, t, L, W, h, k in F]
    def f(a, b, z):
        D = np.full(len(a), 9.); I = np.zeros(len(a), int); U, S = np.zeros(len(a)), np.zeros(len(a))
        for i, (r, d, L, W, h, k) in enumerate(F):
            p, q = a - r[0], b - r[1]; u = (p * d[0] + q * d[1]) / L; s = (p * -d[1] + q * d[0]) / W; w = np.where(u > .72, np.sqrt(np.clip(1 - ((u - .72) / .28) ** 2, 0, 1)), .62 + .38 * sst(0, .5, u)); e = np.maximum(np.maximum((np.abs(s) - w) * W * .85, (u - 1) * L), (-.04 - u) * L)
            o = smax(e, np.abs(z - .0045 * s * np.sign(d[0] + .3)) - h * (1 - .35 * s * s), .004); n = o < D; D[n] = o[n]; I[n] = i; U[n] = u[n]; S[n] = s[n]
        return D, I, U, S
    return f
def wings(K, root, span, F, arm, paint, tris, camber=.10, res=.9, stuff=None, add=None):
    "a pair of wings of separate feathers. arm: the line of the bones, thick at the front edge"
    fl = plumage(F); kind = A([q[6] for q in F]); ac = curve([(*p, 0.) for p in arm], 14)
    for s, x in (('L', 1), ('R', -1)):
        r0 = A(root) * [x, 1, 1]
        def loc(P, r0=r0, x=x): q = P - r0; a = q[:, 0] * x; return a, q[:, 1], q[:, 2] + camber * span * np.clip(a / span, 0, 1.1) ** 2
        def bone(a, b, z): T, O, D = along(np.stack([a, b, z], 1), ac); return np.sqrt(O[:, 0] ** 2 + O[:, 1] ** 2 + (O[:, 2] * 1.25) ** 2) - prof(T, [(0, .040), (.45, .034), (1, .016)]), T
        def f(P, loc=loc): a, b, z = loc(P); return blend(.010, fl(a, b, z)[0], bone(a, b, z)[0]) * .85
        def p(t, loc=loc): a, b, z = loc(t['P']); d, i, u, v = fl(a, b, z); e, T = bone(a, b, z); return paint(t, kind[i], u, v, sst(.011, .003, e - d), T, i)
        pts = A([(q[0], q[1]) for q in F] + [(q[0] + np.cos(q[2]) * q[3], q[1] + np.sin(q[2]) * q[3]) for q in F] + list(arm)); mn, mx = pts.min(0) - .05, pts.max(0) + .05; c = A([[mn[0] * x, mn[1], -.07 - camber * span], [mx[0] * x, mx[1], .05]]) + r0; B = 'Wing' + s; at = lambda P, loc=loc: loc(P)[0] / span
        add('wing' + s, f, c.min(0), c.max(0), tris, K.Wt(**{'Chest' if 'Chest' in K.idn else 'Hips': lambda P, at=at: sst(.10, -.04, at(P)), B: lambda P, at=at: sst(-.04, .10, at(P)) * sst(.62, .34, at(P)) + 1e-4, B + '2': lambda P, at=at: sst(.34, .62, at(P))}), p, h=(.0075, .0075, .0055), res=res, stuff=stuff)
def wingpair(K, root, span, drop, n, paint, tris, up=.10, lift=.25, res=.9):
    "spread wings: rows of overlapping feathers, longest near the tip"
    for s, x in (('L', 1), ('R', -1)):
        r0 = A(root) * [x, 1, 1]
        def loc(P, r0=r0, x=x): q = P - r0; a = q[:, 0] * x / span; b = -(q[:, 1] - lift * span * np.sin(np.clip(a, 0, 1) * pi * .55)); return a, b, q[:, 2]
        def shape(a): return drop * prof(a, [(-.02, .42), (.12, .62), (.40, .72), (.62, .86), (.82, .92), (.94, .72), (1.02, .30)]), up * prof(a, [(-.02, .5), (.2, .9), (.6, 1.), (.9, .55), (1.02, .1)])
        def f(P, loc=loc):
            a, b, z = loc(P); L, U = shape(a); u = a * n + .55 * np.clip(b / drop, 0, 1.2); s_ = np.abs(u % 1 - .5) * 2; v = b / np.maximum(L, 1e-3); L2 = L * (1 - .16 * s_ ** 2.5); row = np.where(v < .30, v / .30, np.where(v < .60, (v - .30) / .30, (v - .60) / .40)); th = .0075 + .012 * row * (v > 0) + .006 * (1 - s_ ** 2) + .012 * sst(.10, -.5, b / np.maximum(U, 1e-3)); zz = z + .10 * span * a ** 2 + .035 * np.clip(v, 0, 1) - .02
            return smax((np.abs(zz) - th) * .7, np.maximum((b - L2) * .7, np.maximum((-b - U) * .8, np.maximum(-.03 - a, a - 1.0) * span)), .008)
        def p(t, loc=loc): a, b, z = loc(t['P']); L, U = shape(a); u = a * n + .55 * np.clip(b / drop, 0, 1.2); return paint(t, a, b / np.maximum(L, 1e-3), np.abs(u % 1 - .5) * 2, np.floor(u))
        lo = np.minimum(r0 + [-.03 * x, -drop - .02, -.18], r0 + [span * x, .02, .06]); hi = np.maximum(r0 + [-.03 * x, 0, .06], r0 + [span * x, up + lift * span + .02, .06]); B = 'Wing' + s
        K.add('wing' + s, f, lo, hi, tris, K.Wt(**{'Chest' if 'Chest' in K.idn else 'Hips': lambda P, loc=loc: sst(.10, -.04, loc(P)[0]), B: lambda P, loc=loc: sst(-.04, .10, loc(P)[0]) * sst(.66, .36, loc(P)[0]) + 1e-4, B + '2': lambda P, loc=loc: sst(.36, .66, loc(P)[0])}), p, h=(.009, .009, .006), res=res)
def quill(k, u, v): return k - .15 * np.abs(v) ** 3 + .10 * bump(v, 0, .10) + .10 * sst(.0, .5, u) - .07   # a feather: pale along its quill, dark where it slides under the next
def eyes_glow(c, q, x, y, r, col='ember'): d = np.hypot((np.abs(q[:, 0]) - x) / r[0], (q[:, 1] - y) / r[1]); return mix(c, tone(1.05 - .45 * d, col), sst(1.05, .85, d) * (q[:, 2] > 0))
def plane2(q): return np.stack([np.abs(q[:, 0]), np.abs(q[:, 1]), 0 * q[:, 0]], 1)
def waist(X, y, R, flat=.84):
    "keeps the hips from swelling out over a belt of this radius"
    return np.where(X[:, 0] < .36, (np.hypot(X[:, 0], X[:, 2] / flat) - prof(y, [(.86, .45), (.93, .26), (.97, R), (1.08, R), (1.16, .45)])) * .6, -1.)
def gilt(t, k0=0.): k = .5 + .5 * (t['N'] @ nrm(A([.3, .8, .5]))); return tone(.40 + .34 * k + k0, 'gold')   # gold for signs: bright all over, so that they read from afar

# ---- a Gorgon's head, the sign on the hoplites' shields: staring eyes under heavy brows, a wide grin with tusks, the tongue out, snakes for hair
SNAKES = [curve([(np.sin(a) * r + np.cos(a) * w, np.cos(a) * r - np.sin(a) * w, 0) for r, w in ((.12, 0), (.150, .012), (.190, .026), (.225, .006), (.255, -.012), (L, .010))], 18) for a, L in ((.24, .290), (.70, .296), (1.15, .296), (1.60, .296), (2.05, .290), (2.52, .276))]
def gorgon(q):
    "how far outside the face, and outside the snakes"
    x, y = np.abs(q[:, 0]), q[:, 1]; X = np.stack([x, y, 0 * x], 1); h = np.full(len(x), 9.)
    for c in SNAKES: T, O, D = along(X, c); h = np.minimum(h, np.minimum(np.sqrt((O * O).sum(1)) - .0285 + .012 * T, cap(X, c[-3], c[-1] + (c[-1] - c[-3]) * .4, .0225, .0100)))
    return (((x / .176) ** 2.3 + (np.abs(y + .004) / np.where(y > 0, .168, .176)) ** 2.3) ** (1 / 2.3) - 1) * .17, h
def gorgon_face(c, q):
    f, h = gorgon(q); x, y = np.abs(q[:, 0]), q[:, 1]; one = np.ones(len(x)); on = sst(.003, -.001, f); ink = tone(one * .12, 'red'); line = lambda c, d, w, k=1.: mix(c, ink, k * sst(w, w * .45, np.abs(d)) * on); shape = lambda c, d, col, w=.007: mix(mix(c, ink, sst(w + .002, w - .001, d) * on), col, sst(.0015, -.001, d) * on)
    ivory = tone(.80 - .9 * np.abs(y - .03), 'yellow') * .25 + tone(one * .84, 'white') * .75; c = mix(c, c * [.86, .62, .50], .75 * on * np.maximum(sst(-.045, -.002, f), np.exp(-((x - .075) / .060) ** 2 - ((y - .040) / .044) ** 2)))   # hollow eyes, a round face
    curl = np.hypot((x + .021) % .042 - .021, y - .132 + 1.9 * x * x); c = np.where((y > .116 - 1.9 * x * x)[:, None], mix(c, c * [.80, .52, .42], on), c); c = shape(c, np.where(f < -.012, curl - .0150, 9.), tone(one * .66, 'yellow'), .005); c = line(c, np.where(f < -.012, curl - .004, 9.), .005)
    slit = np.maximum(np.hypot(x - .072, y - .006) - .050, np.hypot(x - .078, y - .078) - .054); c = shape(c, slit, ivory, .009); c = mix(c, tone(one * .42, 'red'), sst(.0205, .0185, np.hypot(x - .071, y - .038)) * (slit < 0)); c = mix(c, ink, sst(.0115, .0095, np.hypot(x - .071, y - .038)) * (slit < 0))
    c = mix(c, ink, on * sst(.0125, .0085, np.abs(y - .066 - .34 * (x - .05) + 4.2 * np.maximum(x - .075, 0) ** 2)) * sst(.006, .012, x) * sst(.136, .118, x))   # brows knit over the nose
    c = shape(c, np.maximum(np.hypot(x - .021, y + .026) - .0165, -1.), tone(one * .70, 'yellow'), .006); c = shape(c, np.maximum(x - .0125 - .10 * (.03 - y), np.abs(y - .005) - .033), tone(one * .80, 'yellow'), .0045); c = line(c, np.where((y < -.018) & (y > -.075), x - .050 - .95 * np.maximum(-.018 - y, 0) ** .9, 9.), .0055, .85)
    my = y + .088 - 1.9 * x * x; m = np.maximum(np.abs(my) - .034 * np.sqrt(np.clip(1.02 - (x / .128) ** 2, .02, 1)), x - .126); c = shape(c, m, mix(ivory, tone(one * .30, 'red'), sst(.0085, .0045, np.abs(my))), .009); c = mix(c, ink, .85 * (m < -.001) * sst(.0040, .0018, np.abs((x + .0145) % .029 - .0145)))
    fang = lambda X, up: np.maximum(np.abs(x - X) - .34 * (.050 - up * my), -.004 - up * my) * .9; c = shape(c, fang(.058, -1), ivory, .005); c = shape(c, fang(.094, 1), ivory, .005)
    c = shape(c, np.maximum(np.hypot(x, np.maximum(-.126 - y, 0)) - .033, y + .088), tone(.50 + .2 * sst(.0, .03, x), 'red'), .008); c = line(line(c, np.where((y < -.092) & (y > -.140), x, 9.), .0045), f, .009); off = sst(.0, .004, f)
    eye = np.min([np.hypot(x - p[0], y - p[1]) for p in [k[-2] for k in SNAKES]], 0); return mix(c, ink, np.maximum(.9 * off * sst(.0060, .0035, np.abs(h - .003)), off * sst(.0062, .0044, eye)))

def hoplite():
    S = dict(hand=1.45, head=1.34, leg=.86, tris=.62, wide=1.10, arm=.98); K = kit(S, lambda J, HC: [('Plume', 'Head', HC + A([0, .22, -.05])), ('PlumeTip', 'Plume', HC + A([0, .16, -.26])), ('Cape', 'Chest', J['chest'] + A([0, .16, -.14])), ('CapeTip', 'Cape', J['chest'] + A([0, -.18, -.20])), ('Shield', 'Root', A([1.4, 1., 0]))]); K.idn = {b[0] for b in K.bones}
    J, HC, hk, Wt, metal, value, dy = K.J, K.HC, K.hk, K.Wt, K.metal, K.value, K.up; add = sculptor(K); marble = lambda t: tone(value(t) + .02, 'marble'); gold = metal('gold'); bronze = lambda t, k=0.: metal('bronze', k0=.03 + k)(t)
    # ---- the man: marble, in greaves and sandals
    foot = (.064, .088, .135); straps, sole = sandal(K, foot); kn, an = J['knee'][1], J['ankle'][1]
    def more(X, d, P):   # greaves stand off the leg, with a swirl round the calf and a boss for the knee
        y = X[:, 1]; leg = X[:, 0] < .36; L = Limb(J['knee'], J['ankle']); t, r, th = L(X); d = d - .012 * sst(kn + .065, kn + .050, y) * sst(an + .005, an + .020, y) * leg; d = d - .012 * np.exp(-((t + .02) / .09) ** 2 - (th / .7) ** 2) * leg
        d = d + .006 * np.exp(-((t - .30 - .16 * np.cos(th)) / .030) ** 2) * (np.abs(th) > .5) * leg * (t > .1); d = d - .008 * (np.exp(-((y - kn - .052) / .012) ** 2) + np.exp(-((y - an - .024) / .011) ** 2)) * leg; return d - .007 * straps(P) - .006 * sole(P)
    f, lo, hi, w = person(K, [(.90, .185), (1.0, .176), (1.10, .180), (1.25, .225), (1.38, .250), (1.46, .225), (1.53, .13), (1.58, .085), (1.66, .07)], (.100, .094, .070, .080, .055), (.128, .110, .082, .094, .066), foot, more, delt=.016)
    def body(t):
        P = t['P']; c = marble(t); y = P[:, 1]; x = np.abs(P[:, 0]); leg = x < .36; X = np.stack([x, y, P[:, 2]], 1); g = sst(kn + .062, kn + .055, y) * sst(an + .006, an + .012, y) * leg; c = mix(c, bronze(t), g); e = np.maximum(bump(y, kn + .050, .014), bump(y, an + .024, .012)) * leg; c = rimmed(c, gold(t), sst(.3, .7, e))
        c = rimmed(c, tone(value(t) - .04, 'leather'), np.maximum(sst(.35, .6, straps(P)), sole(P))); F = Limb(J['elbow'], J['wrist'])(X); b = sst(.50, .53, F[0]) * sst(.98, .96, F[0]) * (F[1] < .1); c = mix(c, tone(value(t), 'leather'), b); return rimmed(c, gold(t), np.maximum(bump(F[0], .54, .035), bump(F[0], .93, .035)) * (F[1] < .1))
    add('body', f, lo, hi, 1100, w, body, mirror=True, h=.0085, hide=lambda V: (V[:, 1] - dy < 1.46) & (V[:, 1] - dy > .80) & (np.abs(V[:, 0]) < .30) & (np.hypot(V[:, 0], V[:, 2]) < .35) & ((V[:, 1] - dy < 1.16) | (np.abs(V[:, 0]) < .17)))
    # ---- the cuirass: a hammered chest, flaring at the waist
    shd = J['shoulder']
    def cui(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); x, y, z = X[:, 0], X[:, 1] - dy, X[:, 2]; front = sst(-.02, .05, z); r = np.hypot(x, z / .82); d = (r - prof(y, [(.985, .262), (1.02, .225), (1.07, .204), (1.13, .205), (1.25, .242), (1.38, .268), (1.46, .245), (1.52, .165), (1.56, .12)])) * .8
        pec = bump(x, .098, .082) * bump(y - .10 * (x - .09), 1.375, .068); d = d - .022 * pec * front; ab = sum(bump(x, .040, .032) * bump(y, yy, .030) for yy in (1.265, 1.195, 1.125)); d = d - .011 * ab * front + .008 * np.exp(-(x / .010) ** 2) * (y > 1.06) * (y < 1.43) * front
        d = d + .009 * np.exp(-((y - 1.070 - .9 * np.maximum(x - .05, 0)) / .012) ** 2) * front * (x < .19); d = d - .014 * bump(x, .105, .075) * bump(y, 1.37, .085) * (1 - front) + .012 * np.exp(-(x / .018) ** 2) * (1 - front)
        arm = cap(X, shd + [-.005, -.012, 0], shd + [.30, .02, 0], .108); neck = np.hypot(x, (z - .02) / 1.05) - .112 - .35 * np.maximum(y - 1.50, 0) * 0; d = smax(d, -arm, .014); d = smax(d, -np.maximum(neck, 1.455 - .25 * np.maximum(z, 0) - y), .012); d = smax(d, .985 - y, .010)
        rim = np.exp(-((arm - .008) / .009) ** 2) * (d > -.05) + np.exp(-((y - .998) / .012) ** 2); return d - .008 * np.clip(rim, 0, 1)
    def cuip(t):
        P = t['P']; X = P.copy(); X[:, 0] = np.abs(X[:, 0]); x, y, z = X[:, 0], X[:, 1] - dy, X[:, 2]; c = bronze(t, .02); arm = cap(X, shd + [-.005, -.012, 0], shd + [.30, .02, 0], .108); neck = np.maximum(np.hypot(x, (z - .02) / 1.05) - .112, 1.455 - .25 * np.maximum(z, 0) - y); g = np.maximum(np.maximum(sst(.024, .018, arm), sst(.022, .016, neck)), sst(1.016, 1.010, y)); return rimmed(c, gold(t), g)
    add('cuirass', cui, (-.30, .96 + dy, -.27), (.30, 1.60 + dy, .28), 560, Wt(Hips=lambda P: sst(1.10 + dy, 1.00 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.10 + dy, P[:, 1]) * sst(1.26 + dy, 1.14 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.14 + dy, 1.26 + dy, P[:, 1])), cuip, mirror=True, h=.007, res=1.2)
    # ---- the helmet, one piece of bronze
    H = lambda x, y, z: HC + A([x, y, z]) * hk; Q_ = lambda P: np.stack([np.abs(P[:, 0]), P[:, 1] - HC[1], P[:, 2] - HC[2]], 1) / hk
    def parts(Q):
        x, y, z = Q.T; E = Q - A([.057, .004, 0]); a = .22; ex, ey = E[:, 0] * np.cos(a) + E[:, 1] * np.sin(a), -E[:, 0] * np.sin(a) + E[:, 1] * np.cos(a); eye = (np.hypot(ex / .044, ey / (.0205 + .1 * np.maximum(-ex, 0))) - 1) * .020; slot = x - .0105 - .20 * np.clip(-.055 - y, 0, 1) ** 1.1; slot = np.maximum(slot, y + .045); return eye, slot
    low = lambda z: -.165 - .42 * np.clip(z - .02, 0, .2) + .35 * np.clip(-z - .02, 0, .2)
    def helm(P):
        Q = Q_(P); x, y, z = Q.T; eye, slot = parts(Q); crown = ell(Q, (0, .045, -.008), (.134, .146, .152)); bk = np.clip(-z, 0, .2); fr = np.clip(z, 0, .2)
        sk = (np.hypot(x / (prof(y, [(-.24, .116), (-.16, .124), (-.05, .134), (.05, .136)]) + .25 * bk * np.clip(-.06 - y, 0, .1) * 4), (z - .004) / (prof(y, [(-.24, .168), (-.12, .160), (.0, .154), (.05, .153)]) + 1.6 * np.clip(-.07 - y, 0, .1) * (z < 0))) - 1) * .130; d = blend(.03, crown, smax(sk, np.maximum(y - .05, low(z) - y), .010))
        brow = np.exp(-((y - .056 - .30 * np.maximum(x - .02, 0) + 2.2 * np.maximum(x - .06, 0) ** 1.3) / .009) ** 2) * (z > .02); d = d - .011 * brow - .008 * np.exp(-((y - low(z) - .012) / .010) ** 2) - .007 * np.exp(-((eye - .006) / .006) ** 2) * (z > .03) - .006 * np.exp(-((slot - .008) / .007) ** 2) * (z > .05) * (y < -.03); d = d - .007 * np.exp(-(x / .013) ** 2) * (y > .06)
        d = smax(d, -np.maximum(np.minimum(eye, slot), .05 - z), .005); return blend(.007, d, cap(Q, (0, .050, .150), (0, -.062, .178), .013, .0105)) * hk * .85
    def helmp(t):
        Q = Q_(t['P']); x, y, z = Q.T; eye, slot = parts(Q); c = bronze(t); inn = (np.hypot(x, z) < .118) * (y < .04) * 1.; g = np.maximum(np.maximum(sst(.017, .012, eye) * (z > .04), sst(.016, .011, slot) * (z > .05) * (y < -.035)), sst(.024, .019, y - low(z))); g = np.maximum(g, sst(.014, .010, np.abs(y - .056 - .30 * np.maximum(x - .02, 0) + 2.2 * np.maximum(x - .06, 0) ** 1.3)) * (z > .02)); g = np.maximum(g, sst(.014, .010, x) * (z > .14) * (y > -.07)); return mix(rimmed(c, gold(t), g, .45), A([.05, .03, .09]), inn)
    add('helm', helm, H(-.20, -.27, -.22), H(.20, .21, .22), 760, Wt(Head=1), helmp, mirror=True, h=.0062, res=1.5)
    add('face', lambda P: ell(P, H(0, -.02, .050), A([.104, .12, .076]) * hk), H(-.12, -.15, -.04), H(.12, .12, .15), 90, Wt(Head=1), lambda t: eyes_glow(tone(value(t) * .5 - .1, 'marble'), (t['P'] - HC) / hk, .056, .003, (.030, .014)), mirror=True, h=.012, res=1.2)
    # ---- a crest of horsehair, standing on a gold holder and falling behind
    def cr(P): q = (P - H(0, .03, -.01)) / hk; r = np.hypot(q[:, 1], q[:, 2]); return q, r, -np.arctan2(q[:, 2], q[:, 1])
    def crest(P):
        q, r, a = cr(P); top = prof(a, [(-1.15, .190), (-.85, .262), (-.3, .318), (.4, .330), (1.2, .318), (1.9, .330), (2.5, .385)]) + .007 * np.sin(a * 11 + 1) + .004 * np.sin(a * 27); w = .017 + .019 * np.sin(np.clip((r - .15) / (top - .15), 0, 1) * 2.5) + .0030 * np.sin(a * 64 + 11 * r); hair = smax(np.abs(q[:, 0]) - w, np.maximum(r - top, .150 - r), .010); hair = smax(hair, np.maximum(a - 2.45, -1.12 - a) * .22, .012)
        hold = smax(smax(np.abs(q[:, 0]) - .019, np.abs(r - .163) - .014, .005), np.maximum(a - 2.2, -1.02 - a) * .16, .005); return np.minimum(hair, hold) * hk * .8
    def crestp(t):
        q, r, a = cr(t['P']); k = .30 + .55 * value(t) + .085 * np.sin(a * 64 + 11 * r) + .05 * np.sin(a * 117 - 8 * r) - .20 * sst(.27, .17, r) + .10 * sst(.27, .33, r); c = tone(k, 'red'); return rimmed(c, gold(t), sst(.180, .175, r))
    add('crest', crest, H(-.055, -.34, -.42), H(.055, .38, .31), 440, Wt(Head=lambda P: sst(-.02, .10, (P - HC)[:, 2]) + .4, Plume=lambda P: sst(.10, -.10, (P - HC)[:, 2]), PlumeTip=lambda P: sst(-.12, -.28, (P - HC)[:, 2])), crestp, mirror=True, h=.0068, res=1.1, stuff=dict(red='feather'))
    # ---- strips of leather: two rows at the waist, one at each shoulder
    def row(P, n, y0, L, R0, R1, off=0.):
        th = np.arctan2(P[:, 0], P[:, 2] / .80); r = np.hypot(P[:, 0], P[:, 2] / .80); s = ((th / (2 * pi) * n + off) % 1 - .5) * 2; v = (y0 - P[:, 1]) / L; R = R0 + (R1 - R0) * np.clip(v, 0, 1.1) - .012 * np.abs(s) ** 2; e = np.maximum(-v, v - 1 + .16 * np.abs(s) ** 2.5) * L; return smax(smax(np.abs((r - R) * .8) - .011, e * .9, .007), (np.abs(s) - .90) * pi * R / n, .007), s, v
    NT = 14; up_, dn_ = (1.02 + dy, .15, .245, .300), (1.00 + dy, .275, .235, .325)
    def skirt(P): return np.minimum(row(P, NT, *up_, .5)[0], row(P, NT, *dn_)[0])
    def skp(t):
        a, s1, v1 = row(t['P'], NT, *up_, .5); b, s2, v2 = row(t['P'], NT, *dn_); o = a < b; s, v = np.where(o, s1, s2), np.where(o, v1, v2); k = value(t) - .12 * np.abs(s) ** 3; c = mix(tone(k, 'red'), tone(k + .02, 'white'), o * 1.); g = np.maximum(sst(.80, .84, v), sst(.34, .26, np.hypot(s, (v - .45) * np.where(o, 1.6, 3.2))) * (1 - o)); return rimmed(c, gold(t), g)
    lg = lambda P: .72 * sst(.98 + dy, .74 + dy, P[:, 1]); side = lambda x: (lambda P: lg(P) * sst(-.06, .06, P[:, 0] * x))
    add('skirt', skirt, (-.36, .70 + dy, -.30), (.36, 1.05 + dy, .30), 640, Wt(Hips=lambda P: 1 - lg(P), Thigh_L=side(1), Thigh_R=side(-1)), skp, mirror=True, h=.0072, stuff=dict(red='leather', white='leather'))
    for s, x in (('L', 1), ('R', -1)):
        U = Limb(J['shoulder'] * [x, 1, 1], J['elbow'] * [x, 1, 1], (0, 0, 1))
        def sp(P, U=U, x=x):   # over the shoulder, open toward the armpit
            t, r, th = U(P); th = ((th * x + pi * .5 + pi) % (2 * pi)) - pi; u = th / 1.95; n = 6; s_ = ((u * .5 + .5) * n % 1 - .5) * 2; R = prof(t, [(-.36, .085), (-.18, .118), (0, .129), (.5, .139)]) - .010 * s_ ** 2; L = .44 - .10 * u * u; v = (t + .34) / (L + .34); e = np.maximum(-v, v - 1 + .10 * np.abs(s_) ** 2.5) * (L + .34) * U.L; return smax(smax(np.abs(r - R) - .011, np.maximum(e * .9, (np.abs(u) - .97) * .2), .007), (np.abs(s_) - .90) * .065, .007), s_, v
        def spp(t, sp=sp): d, s_, v = sp(t['P']); k = value(t) - .12 * np.abs(s_) ** 3; return rimmed(tone(k, 'red'), gold(t), np.maximum(sst(.84, .88, v), sst(.16, .12, v)))
        c = J['shoulder'] * [x, 1, 1] + A([.03 * x, .0, 0]); add('strips' + s, lambda P, sp=sp: sp(P)[0], c - .24, c + .24, 230, Wt(**{'UpperArm_' + s: .75, 'Chest': .25}), spp, h=.0072, stuff=dict(red='leather'))
    # ---- the cloak
    cv = lambda P: (1.50 + dy - P[:, 1]) / .80
    def fold(P): v = cv(P); hw = .205 + .13 * v; u = P[:, 0] / hw; return v, u, hw, -(.205 + .14 * np.clip(v, 0, 1.2)) + .075 * np.abs(u) ** 2.2 + .028 * np.cos(u * 8.5) * sst(.05, .7, v)
    def cape(P): v, u, hw, z = fold(P); return smax((np.abs(P[:, 2] - z) - .012) * .7, np.maximum((np.abs(u) - 1) * hw * .8, np.maximum(-v, v - 1 + .035 * np.cos(u * 8.5)) * .7), .01)
    def capep(t): v, u, hw, z = fold(t['P']); k = value(t); c = tone(k, 'red'); g = np.maximum(sst(.90, .92, v), sst(.90, .93, np.abs(u))); g = np.maximum(g, sst(.016, .010, np.abs(v - .835))); return rimmed(c, tone(k + .06, 'gold'), g)
    add('cape', cape, (-.37, .66 + dy, -.44), (.37, 1.53 + dy, -.08), 320, Wt(Chest=lambda P: sst(.35, .0, cv(P)) + 1e-3, Cape=lambda P: sst(0, .35, cv(P)) * sst(1, .5, cv(P)), CapeTip=lambda P: sst(.5, 1., cv(P))), capep, mirror=True, h=.0085, res=.8)
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); K.fist(s, x, Limb(J['elbow'] * m, J['wrist'] * m), J['wrist'] * m, 'marble', tris=300)
    # ---- the spear, a leaf blade at one end and a spike at the other
    hb = Wt(Weapon=1)
    def spear(P):
        r, x, y, z = np.hypot(P[:, 0], P[:, 2]), np.abs(P[:, 0]), P[:, 1], np.abs(P[:, 2]); d = smax(r - prof(y, [(-.80, .019), (.95, .018), (1.0, .031), (1.05, .031), (1.12, .020)]), np.maximum(y - 1.14, -.80 - y), .004); w_ = prof(y, [(1.08, .010), (1.13, .034), (1.20, .066), (1.28, .056), (1.52, .001)]); bl = np.maximum((x - w_) * .85, np.maximum((z - .004 - .022 * np.clip(1 - x / np.maximum(w_, .004), 0, 1) * np.clip(w_ / .045, 0, 1)) * .8, np.maximum(1.08 - y, y - 1.52))); d = np.minimum(d, bl)
        return np.minimum(d, smax(r - .031 * np.clip((y + 1.04) / .2, 0, 1), np.maximum(y + .78, -1.04 - y), .004))
    add('spear', spear, (-.08, -1.06, -.04), (.08, 1.54, .04), 300, hb, lambda t: (lambda y: np.where((y > 1.11)[:, None], metal('steel', k0=.10)(t), np.where(((np.abs(y - 1.03) < .08) | (y < -.77))[:, None], gold(t), np.where((np.abs(y) < .17)[:, None], tone(value(t), 'red'), tone(value(t) + .02, 'wood')))))(t['P'][:, 1]), h=(.0055, .018, .0055), group=1, stuff=dict(red='leather'))
    # ---- the shield: a deep bowl with a flat rim
    sc = A([1.4, 1., 0]); R = .42
    def dish(P): q = P - sc; r = np.hypot(q[:, 0], q[:, 1]); return q, r, .105 * np.sqrt(np.clip(1 - (r / (R * .88)) ** 2, 0, 1)) ** .8 * sst(R * .90, R * .84, r) - .03
    sign = lambda q: np.minimum(*gorgon(q))
    def shield(P):
        q, r, z = dish(P); d = smax(np.abs(q[:, 2] - z) * .75 - .013, r - R, .008); rim = smax(np.abs(q[:, 2] + .020) - .020, np.maximum(r - R, R * .83 - r), .009); return blend(.006, d, rim)
    an_ = np.linspace(0, 2 * pi, 28, endpoint=False)[::-1]; disc = plate(sc, np.column_stack([np.sin(an_), np.cos(an_)]) * R, (1., .84, .76, .42), lambda x, y: np.where(np.hypot(x, y) > R * .82, 0., dish(np.stack([x + sc[0], y + sc[1], 0 * x], 1))[2] + .016), lambda x, y: np.where(np.hypot(x, y) > R * .82, -.040, dish(np.stack([x + sc[0], y + sc[1], 0 * x], 1))[2] - .016))
    def shp(t):
        q, r, z = dish(t['P']); a = np.arctan2(q[:, 0], q[:, 1]); k = value(t); bk = (t['N'][:, 2] < -.2) * 1.; b = sign(q); c = tone(k + .04 - .16 * sst(.035, .0, b), 'red'); c = rimmed(c, gilt(t, -.10), sst(R * .775, R * .79, r), .45); c = rimmed(c, tone(.74 + .16 * t['N'][:, 1] + .12 * (k - .5), 'yellow'), sst(.004, .0, b), .6); c = gorgon_face(c, q)
        w = ((a / (2 * pi) * 20) % 1 - .5) * 2; wave = sst(.30, .18, np.abs((r - R * .915) / .024 - .55 * np.sin(w * pi))) * (r > R * .84) * (r < R * .99); c = mix(c, tone(k - .22, 'bronze'), .8 * wave); return mix(c, tone(k - .1, 'leather'), bk)
    add('shield', shield, sc - [.44, .44, .07], sc + [.44, .44, .13], disc, Wt(Shield=1), shp, h=(.0078, .0078, .006), group=1, res=1.6, stuff=dict(red='none', yellow='none')); return K

def jackal():
    S = dict(hand=1.38, head=1.22, leg=.96, tris=.62, wide=1.0, arm=1.02); K = kit(S, lambda J, HC: [('Cape', 'Hips', J['hips'] + A([0, .02, -.17])), ('CapeTip', 'Cape', J['hips'] + A([0, -.26, -.29])), ('Shield', 'Root', A([1.4, 1., 0]))]); K.idn = {b[0] for b in K.bones}
    J, HC, H, hk, Wt, metal, value, dy = K.J, K.HC, K.H, K.hk, K.Wt, K.metal, K.value, K.up; add = sculptor(K); gold = metal('gold'); foot = (.056, .080, .135); straps, sole = sandal(K, foot)
    # ---- a lean black body, banded with gold
    def mus(X, d, P):
        y = X[:, 1] - dy; x = X[:, 0]; d = smax(d, waist(X, y, .166), .015); g = sst(-.02, .05, X[:, 2]); d = d - .020 * bump(x, .088, .074) * bump(y - .12 * (x - .08), 1.375, .060) * g - .009 * sum(bump(x, .036, .029) * bump(y, q, .027) for q in (1.245, 1.180, 1.115, 1.055)) * g + .007 * np.exp(-(x / .010) ** 2) * (y > 1.0) * (y < 1.43) * g; d = d - .012 * bump(x, .100, .065) * bump(y, 1.36, .080) * (1 - g) + .010 * np.exp(-(x / .018) ** 2) * (1 - g) * (y > 1.0) * (y < 1.45)
        return d - .007 * straps(P) - .006 * sole(P) - .007 * np.maximum(*bands(X)[:2])
    def bands(Q):
        x = np.abs(Q[:, 0]); Q = np.stack([x, Q[:, 1], Q[:, 2]], 1); U, F, L = Limb(J['shoulder'], J['elbow'])(Q), Limb(J['elbow'], J['wrist'])(Q), Limb(J['knee'], J['ankle'])(Q); g = np.maximum(bump(U[0], .54, .085, 8) * (U[1] < .1), bump(F[0], .78, .17, 8) * (F[1] < .085)); an = bump(L[0], .82, .10, 8) * (L[1] < .085)
        return g, an, np.maximum(np.maximum(bump(U[0], .54, .040, 8) * (U[1] < .1), bump(F[0], .78, .10, 8) * (F[1] < .085)), bump(L[0], .82, .045, 8) * (L[1] < .085))
    f, lo, hi, w = person(K, [(.90, .165), (1.0, .150), (1.10, .152), (1.25, .200), (1.38, .234), (1.46, .214), (1.53, .12), (1.58, .080), (1.66, .07)], (.092, .088, .062, .072, .050), (.115, .098, .068, .084, .052), foot, mus, delt=.018)
    def bodyp(t):
        P = t['P']; k = value(t) - .10; c = tone(k, 'night'); g, an, bl = bands(P); c = rimmed(c, gold(t), sst(.4, .6, np.maximum(g, an))); c = rimmed(c, tone(k + .10, 'blue'), sst(.4, .6, bl)); return rimmed(c, gold(t), np.maximum(sst(.35, .6, straps(P)), sole(P)))
    add('body', f, lo, hi, 1150, w, bodyp, mirror=True, h=.0085, hide=lambda V: (V[:, 1] - dy < .98) & (V[:, 1] - dy > .76) & (np.hypot(V[:, 0], V[:, 2]) < .35))
    # ---- the head: a long muzzle, a high brow, tall ears
    er = turn3(0, -.10, -.22); base = A([.060, .110, -.030])
    def jh(P):
        q = (P - HC) / hk; X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); d = blend(.045, ell(X, (0, .030, -.010), (.100, .104, .118)), ell(X, (.050, -.022, .040), (.050, .054, .066))); mz = blend(.018, cap(X, (0, .002, .09), (0, -.034, .290), .050, .030), cap(X, (0, -.058, .06), (0, -.072, .262), .041, .021)); mz = blend(.015, mz, cap(X, (.016, -.030, .12), (.013, -.046, .285), .034, .020)); d = blend(.030, d, mz); d = blend(.008, d, ell(X, (0, -.018, .318), (.024, .019, .018)))
        d = blend(.014, d, cap(X, (.016, .060, .104), (.074, .078, .056), .019, .012)); d = smax(d, -ell(X, (.052, .030, .108), (.026, .014, .024)), .010); d = blend(.006, d, ell(X, (.050, .028, .086), (.022, .0135, .022))); d = d + .011 * np.exp(-((X[:, 1] + .053 + .06 * (X[:, 2] - .1)) / .006) ** 2) * (X[:, 2] > .09); d = blend(.03, d, cap(X, (0, -.05, -.02), (0, -.20, -.04), .078, .085))
        e = (X - base) @ er; n = np.hypot(e[:, 0], e[:, 2] / .60); ea = smax((n - prof(e[:, 1], [(-.04, .044), (.05, .060), (.13, .054), (.22, .028), (.290, .003)])) * .7, np.maximum(e[:, 1] - .290, -.05 - e[:, 1]), .006); ho = np.hypot(e[:, 0] / .85, (e[:, 2] - .038) / .80) - prof(e[:, 1], [(-.02, .010), (.05, .042), (.13, .036), (.22, .016), (.265, .002)]); return blend(.02, d, smax(ea, -ho * .7, .005)) * hk * .9
    def jhp(t):
        q = (t['P'] - HC) / hk; X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); x, y, z = X.T; k = value(t) - .07; c = tone(k, 'night'); e = (X - base) @ er; ho = np.hypot(e[:, 0] / .85, (e[:, 2] - .038) / .80) - prof(e[:, 1], [(-.02, .010), (.05, .042), (.13, .036), (.22, .016), (.265, .002)]); inn = sst(.004, .000, ho) * (e[:, 1] > .0) * (y > .11); c = rimmed(c, tone(k + .04 - .25 * sst(.10, .0, e[:, 1]), 'gold'), inn)
        c = mix(c, tone(k - .25, 'night'), sst(.298, .306, z)); nost = sst(1.1, .8, np.hypot((x - .012) / .007, (y + .018) / .006)) * (z > .31); c = mix(c, A([.02, .02, .05]), nost); d = np.hypot((z - .088) / .030, (y - .030 - .30 * (.090 - z)) / .0150); side = (x > .032) * (z > .03); ln = bump(y, .030 + .22 * (.07 - z), .0065) * (z > -.02) * (z < .07) * (x > .05); c = mix(c, gilt(t), np.maximum(sst(1.75, 1.45, d) * side, ln)); c = mix(c, A([.03, .03, .10]), sst(1.30, 1.10, d) * side); return mix(c, A([.70, .97, 1.]) * np.clip(1.2 - .35 * d, 0, 1)[:, None], sst(1.0, .80, d) * side)
    add('head', jh, H(-.19, -.26, -.17), H(.19, .43, .35), 1000, Wt(Head=lambda P: sst(HC[1] - .22, HC[1] - .12, P[:, 1]) + .05, Neck=lambda P: sst(HC[1] - .12, HC[1] - .22, P[:, 1])), jhp, mirror=True, h=.0064, res=1.5)
    # ---- a striped headcloth, tight over the brow, wide behind the ears, two ends falling on the chest
    py = lambda x, y, z: (A([x, y + dy, z]) - HC) / hk; lp = curve([py(.140, 1.765, .030), py(.158, 1.650, .060), py(.142, 1.545, .125), py(.128, 1.455, .195), py(.122, 1.350, .228)], 18)
    def wig_(q):
        X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); x, y, z = X.T; sk = ell(X, (0, .022, -.032), (.131, .130, .127)); wd = prof(y, [(-.30, .176), (-.20, .186), (-.08, .172), (.02, .144), (.07, .125)]); fl = smax((np.hypot(x / wd, (z + .045) / prof(y, [(-.30, .070), (-.1, .092), (.06, .095)])) - 1) * .09, np.maximum(y - .06, -.285 - y), .018)
        T, O, D = along(X, lp); n = nrm(np.cross(D, A([1., 0, 0]))); dp = (O * n).sum(1); ac = np.sqrt(np.maximum((O * O).sum(1) - dp ** 2, 0)); st = smax(np.abs(dp) - .014, ac - .037, .008); d = smax(blend(.03, sk, fl), z - .012 - .30 * np.maximum(y - .06, 0), .012); return blend(.016, d, st), T, st - d, y
    def wig(P): q = (P - HC) / hk; d, T, o, y = wig_(q); return (d - .0030 * np.sin(y * 125)) * hk * .85
    def wigp(t):
        q = (t['P'] - HC) / hk; d, T, o, y = wig_(q); k = value(t); s = sst(-.25, .25, np.sin(y * 125)); c = rimmed(tone(k, 'blue'), tone(k + .05, 'gold'), s, .3); b = np.maximum(sst(.955, .965, T) * (o < .0), sst(-.012, -.002, q[:, 2]) * (y > .035)); return rimmed(c, gilt(t), b)
    add('wig', wig, H(-.25, -.44, -.19), H(.25, .19, .24), 700, Wt(Head=lambda P: sst(HC[1] - .34, HC[1] - .16, P[:, 1]) + .05, Chest=lambda P: sst(HC[1] - .16, HC[1] - .34, P[:, 1])), wigp, mirror=True, h=.0070, res=1.15)
    # ---- the broad collar: rows of beads, drops along the edge
    def col(P): th = np.arctan2(P[:, 0], P[:, 2] / .84); r = np.hypot(P[:, 0], P[:, 2] / .84); y = prof(r, [(.07, 1.60), (.10, 1.555), (.16, 1.528), (.22, 1.492), (.30, 1.395)]) + dy - .055 * np.cos(th) * sst(.1, .28, r); return th, r, y
    def colp(t):
        th, r, y = col(t['P']); b = np.floor((r - .075) / .048); u = (r - .075) % .048; k = value(t) + .03 + .10 * np.sin(th * 36 + 1.5 * b); c = tone(k, 'blue'); c = mix(c, tone(k, 'teal'), (b == 1) * 1.); c = mix(c, tone(k, 'red'), (b == 2) * 1.); g = np.maximum(sst(.010, .007, np.minimum(u, .048 - u)), sst(.252, .256, r)); return rimmed(c, gold(t), g, .3)
    add('collar', lambda P: (lambda th, r, y: smax((np.abs(P[:, 1] - y) - .016) * .62, np.maximum(r - .276, .07 - r), .008))(*col(P)), (-.31, 1.29 + dy, -.27), (.31, 1.64 + dy, .27), 380, Wt(Chest=1), colp, h=.0072, res=1.2)
    # ---- a pleated kilt, its front corner wrapped over, a belt and an apron
    def kl(P): th = np.arctan2(P[:, 0], P[:, 2] / .84); r = np.hypot(P[:, 0], P[:, 2] / .84); v = (1.02 + dy - P[:, 1]) / .40; return th, r, v, prof(v, [(0, .186), (.16, .218), (.34, .262), (1, .335)])
    aw = lambda v: .046 + .030 * np.clip(v, 0, 1)
    def kilt(P):
        th, r, v, R = kl(P); hem = 1 - .10 * np.exp(-(th / .55) ** 2); pl = np.abs(np.sin(th * 15 + .6 * v)) ** .7; d = smax(np.abs((r - R - .012 * pl * sst(.12, .3, v)) * .8) - .013, np.maximum(-v, v - hem) * .36, .008); belt = smax(np.abs((r - R - .010) * .8) - .017, np.abs(v - .085) * .40 - .030, .010)
        ap = smax(np.abs((r - R - .034) * .8) - .012, np.maximum((np.abs(P[:, 0]) - aw(v)) * .9, np.maximum(-v, v - 1.02) * .36) * (P[:, 2] > 0) + (P[:, 2] <= 0) * .2, .007); return np.minimum(np.minimum(d, belt), ap)
    def kp(t):
        P = t['P']; th, r, v, R = kl(P); k = value(t); pl = np.abs(np.sin(th * 15 + .6 * v)) ** .7; c = tone(k - .02 - .16 * sst(.5, .05, pl) * sst(.12, .3, v), 'white'); c = rimmed(c, tone(k + .04, 'blue'), sst(.90, .92, v)); ap = (np.abs(P[:, 0]) < aw(v) + .004) * (P[:, 2] > 0) * (r > R + .020); b = np.floor(v * 8.5) % 2; a = np.where(b[:, None] > 0, tone(k + .06, 'blue'), tone(k + .10, 'gold')); a = rimmed(a, gilt(t), np.maximum(sst(.010, .006, aw(v) - np.abs(P[:, 0])), sst(.93, .95, v))); c = np.where(ap[:, None], a, c)
        bl = sst(.175, .165, v); c = rimmed(c, gold(t), bl); gem = bump(v, .085, .035) * (np.abs(((th / (2 * pi) * 18) % 1) - .5) < .34) * (np.abs(P[:, 0]) > .05); return rimmed(c, tone(k + .06, 'teal'), sst(.4, .6, gem))
    dn = lambda P: .70 * sst(.96 + dy, .68 + dy, P[:, 1]); sd = lambda x: (lambda P: dn(P) * sst(-.06, .06, P[:, 0] * x)); add('kilt', kilt, (-.38, .58 + dy, -.33), (.38, 1.06 + dy, .36), 760, Wt(Hips=lambda P: 1 - dn(P), Thigh_L=sd(1), Thigh_R=sd(-1)), kp, mirror=True, h=.0085, stuff=dict(blue='linen'))
    # ---- a bull's tail at the belt, as kings wore it
    tl = curve([J['hips'] + A(p) for p in ((0, .02, -.16), (0, -.02, -.235), (0, -.22, -.30), (0, -.42, -.33), (0, -.60, -.37))], 20)
    def tail(P): T, O, D = along(P, tl); return np.sqrt((O * O).sum(1)) - prof(T, [(0, .022), (.60, .017), (.68, .024), (.80, .046), (.92, .036), (1, .006)]) - .003 * np.sin(np.arctan2(O[:, 0], O[:, 2]) * 7) * (T > .68)
    lo, hi = around(tl, .06); add('tail', tail, lo, hi, 170, Wt(Hips=lambda P: sst(.2, 0, along(P, tl)[0]) + 1e-3, Cape=lambda P: sst(0, .2, along(P, tl)[0]) * sst(.75, .40, along(P, tl)[0]), CapeTip=lambda P: sst(.40, .75, along(P, tl)[0])), lambda t: (lambda T: rimmed(tone(value(t) - .04, 'night'), gold(t), np.maximum(bump(T, .65, .05), sst(.12, .10, T))))(along(t['P'], tl)[0]), h=.0075)
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); K.fist(s, x, Limb(J['elbow'] * m, J['wrist'] * m), J['wrist'] * m, 'night', tris=300)
    # ---- the sickle sword
    hb = Wt(Weapon=1); kc = curve([(0, .10, 0), (0, .24, 0), (.002, .37, 0), (.045, .455, 0), (.115, .545, 0), (.150, .665, 0), (.128, .795, 0), (.055, .905, 0), (-.030, .965, 0)], 30)
    def blade(P): T, O, D = along(P, kc); s = np.sign(O[:, 0] * D[:, 1] - O[:, 1] * D[:, 0]) * np.hypot(O[:, 0], O[:, 1]); return T, s, prof(T, [(0, .019), (.27, .020), (.36, .030), (.55, .050), (.78, .046), (.92, .026), (1, .004)])
    def kho(P):
        T, s, w_ = blade(P); cut = sst(.27, .40, T); e = np.clip((w_ - s) / (2 * w_), 0, 1); d = smax((np.abs(s) - w_) * .9, (np.abs(P[:, 2]) - .0045 - .0155 * np.where(cut > 0, 1 - cut + cut * np.clip(e * 2.2, 0, 1), 1)) * .9, .003); r = np.hypot(P[:, 0], P[:, 2]); return np.minimum(d, smax(r - prof(P[:, 1], [(-.19, .022), (-.175, .038), (-.14, .034), (-.12, .022), (.08, .022), (.10, .036), (.135, .034)]), np.maximum(-.19 - P[:, 1], P[:, 1] - .14), .005))
    def khp(t): P = t['P']; T, s, w_ = blade(P); cut = sst(.27, .40, T); c = metal('bronze', k0=.10)(t); c = rimmed(c, metal('steel', k0=.22)(t), cut * sst(-.1, .1, s / w_)); h_ = P[:, 1] < .145; return np.where(h_[:, None], np.where(((P[:, 1] < -.115) | (P[:, 1] > .085))[:, None], gold(t), tone(value(t) + .04, 'blue')), c)
    add('khopesh', kho, (-.08, -.21, -.045), (.23, 1.0, .045), 420, hb, khp, h=(.0055, .006, .0045), group=1, res=1.2, stuff=dict(blue='leather'))
    # ---- the shield: bent hide on a frame, its top round
    sc = A([1.4, 1., 0]); W = .285; flat = lambda x: -.62 * x ** 2
    def edge(P): q = P - sc; y = q[:, 1]; return q, np.maximum(np.hypot(q[:, 0], np.maximum(y - .15, 0)) - W - .025 * np.clip((.15 - y) / .6, 0, 1), -.47 - y)
    def scales(q):
        "the sign of the Balance: a pair of scales under the sun"
        x, y = np.abs(q[:, 0]), q[:, 1]; f_ = np.stack([x, y, 0 * x], 1); c = lambda a, b, r, r2=None: cap(f_, (*a, 0), (*b, 0), r, r2); d = np.minimum(c((0, -.27), (0, .17), .019, .014), c((0, .125), (.150, .095), .015, .012)); d = np.minimum(d, np.minimum(c((.150, .095), (.098, -.06), .0055), c((.150, .095), (.202, -.06), .0055))); d = np.minimum(d, smax(np.hypot(x - .150, y + .055) - .066, y + .055, .004)); d = np.minimum(d, c((0, -.285), (.085, -.295), .020, .013)); return np.minimum(d, np.hypot(x, y - .235) - .046)
    def shield(P): q, e = edge(P); z = q[:, 2] - flat(q[:, 0]); d = smax(np.abs(z) - .016 - .014 * sst(-.050, -.038, e), e, .008); return np.minimum(d, smax(scales(q), np.abs(z - .018) - .012, .010))
    a_ = np.linspace(-pi / 2, pi / 2, 15); ol = np.concatenate([np.column_stack([np.sin(a_) * W, .15 + np.cos(a_) * W]), [(W + .025, -.25), (W + .025, -.47), (0, -.47), (-W - .025, -.47), (-W - .025, -.25)]]); disc = plate(sc, ol, (1., .84, .45), lambda x, y: flat(x) + .016 + .013 * (np.maximum(np.hypot(x, np.maximum(y - .15, 0)) - W, -.47 - y) > -.03), lambda x, y: flat(x) - .024)
    def shp(t):
        q, e = edge(t['P']); k = value(t); bk = (t['N'][:, 2] < -.2) * 1.; s = scales(q); c = tone(k + .05 - .15 * sst(.030, .0, s), 'blue'); c = rimmed(c, tone(k + .08, 'teal'), sst(-.098, -.094, e)); c = rimmed(c, tone(k + .04, 'gold'), sst(.006, .003, np.abs(e + .100))); c = rimmed(c, gold(t), sst(-.050, -.045, e), .45); c = rimmed(c, gilt(t, .0), sst(.004, .0, s), .6); return mix(c, tone(k - .05, 'leather'), bk)
    add('shield', shield, sc - [.34, .49, .11], sc + [.34, .46, .05], disc, Wt(Shield=1), shp, h=(.0078, .0078, .006), group=1, res=1.1, stuff=dict(blue='none', teal='none')); return K
def turn3(y, p, r):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_euler('YXZ', [y, p, r]).as_matrix()

def putto():
    S = dict(sunk=.105, hand=1.12, head=1.80, leg=.56, tris=.72, wide=.78, arm=.70); RAMPS['skin'] = RAMPS['marble']; K = kit(S, lambda J, HC: [(n, p, J['chest'] + A([x, y, -.13])) for n, p, x, y in (('WingL', 'Chest', .06, .12), ('WingL2', 'WingL', .40, .22), ('WingR', 'Chest', -.06, .12), ('WingR2', 'WingR', -.40, .22))] + [('Cape', 'Hips', J['hips'] + A([.12, 0, -.10])), ('CapeTip', 'Cape', J['hips'] + A([.20, -.05, -.32])), ('String', 'Weapon', A([-.10, 0, 0.]))]); K.idn = {b[0] for b in K.bones}
    J, HC, H, hk, Wt, metal, value, dy = K.J, K.HC, K.H, K.hk, K.Wt, K.metal, K.value, K.up; add = sculptor(K); gold = metal('gold'); blush = lambda c, m: mix(c, c * [1.02, .78, .74], m); marble = lambda t: tone(value(t) + .03, 'marble')
    # ---- a baby's body: soft rolls at the wrists and thighs, a round belly
    def fat(X, d, P):
        d = smax(d, np.where(X[:, 0] < .36, (np.hypot(X[:, 0] * .86, X[:, 2] / .92) - prof(X[:, 1] - dy, [(.82, .45), (.875, .225), (.90, .218), (.955, .218), (1.0, .45)])) * .6, -1.), .012)   # nothing swells out over the cloth
        for a, b, tt, k in ((J['shoulder'], J['elbow'], .92, .6), (J['elbow'], J['wrist'], .84, 1.), (J['thigh'], J['knee'], .52, 1.), (J['knee'], J['ankle'], .78, .8)): L = Limb(a, b); t, r, _ = L(X); d = d + .013 * k * np.exp(-((t - tt) * L.L / .013) ** 2) * (r < .16)
        y = X[:, 1] - dy; x = X[:, 0]; d = d - .012 * bump(x, .085, .070) * bump(y, 1.345, .055) * (X[:, 2] > 0) - .018 * np.exp(-((x - .085) / .07) ** 2 - ((y - .93) / .06) ** 2) * (X[:, 2] < 0); return d + .016 * np.exp(-((x ** 2 + (y - 1.06) ** 2) / .014 ** 2)) * (X[:, 2] > 0)
    f, lo, hi, w = person(K, [(.88, .17), (.96, .205), (1.06, .220), (1.18, .203), (1.32, .185), (1.42, .165), (1.50, .115), (1.56, .08), (1.60, .06)], (.088, .088, .068, .078, .048), (.140, .132, .094, .102, .060), (.052, .080, .095), fat, .86, .050)
    def bodyp(t): P = t['P']; X = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); m = sum(np.exp(-(np.linalg.norm(X - J[q], axis=1) / r) ** 2) for q, r in (('elbow', .085), ('knee', .10))) + .8 * np.exp(-(np.linalg.norm(X - J['ankle'] - [0, -.03, .09], axis=1) / .06) ** 2); return blush(marble(t), np.clip(.55 * m + .35 * sst(.55, .25, t['ao']), 0, 1))
    add('body', f, lo, hi, 980, w, bodyp, mirror=True, h=.0085)
    # ---- the head: a big round skull, full cheeks low on the face, a button nose, a small mouth
    def head(P):
        X = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); e = lambda c, r: ell(X, H(*c), A(r) * hk)
        d = blend(.05, e((0, .028, -.012), (.120, .118, .122)), e((0, -.042, .034), (.096, .078, .084))); d = blend(.030, d, e((.054, -.052, .066), (.043, .040, .042))); d = blend(.040, d, e((0, -.098, .074), (.040, .027, .032)))
        d = smax(d, -e((.043, .002, .1365), (.030, .024, .020)), .022); d = blend(.004, d, e((.042, .002, .0915), (.0240, .0210, .0220))); d = blend(.010, d, e((0, -.030, .124), (.0135, .0120, .017)))
        d = blend(.006, d, cap(X, H(0, -.0700, .116), H(.016, -.0670, .107), .0066 * hk, .0035 * hk)); d = blend(.006, d, cap(X, H(0, -.0825, .113), H(.012, -.0780, .106), .0072 * hk, .0045 * hk))
        d = blend(.008, d, smax(e((.122, -.012, -.004), (.013, .027, .019)), -e((.134, -.010, .002), (.008, .016, .011)), .005)); return blend(.02, d, cap(P, H(0, -.06, -.015), H(0, -.20, -.02), .046 * hk))
    def facep(t):
        q = (t['P'] - HC) / hk; k = .30 + .62 * value(t) + .10; c = tone(k, 'marble'); x, y = np.abs(q[:, 0]), q[:, 1]; fr = q[:, 2] > .05; spot = lambda cx, cy, r: np.exp(-(((x - cx) / r) ** 2 + ((y - cy) / r) ** 2)) * fr; c = mix(c, c * [1.03, .72, .68], np.clip(.80 * spot(.066, -.046, .026) + .45 * spot(0, -.032, .012) + .35 * spot(0, -.106, .014) + .5 * (x > .116), 0, 1))
        e = np.hypot((x - .042) / .0225, (y - .002) / .0170); ir = np.hypot(x - .0405, y - .0015); eye = sst(1.02, .90, e) * fr; c = mix(c, c * [.66, .56, .62], .28 * np.exp(-((e - 1.10) / .18) ** 2) * fr); c = mix(c, A([1., .98, .94]), eye); c = mix(c, tone(k * 0 + .30, 'gold'), eye * sst(.0172, .0160, ir)); c = mix(c, tone(.52 + 22 * ir - 12 * (y - .0015), 'ember'), eye * sst(.0154, .0140, ir)); c = mix(c, tone(k * 0 + .06, 'gold'), eye * sst(.0085, .0072, ir)); c = mix(c, A([1, 1, 1.]), eye * sst(.0060, .0046, np.hypot(q[:, 0] - .0405 * np.sign(q[:, 0]) - .005, y - .0075)))
        c = mix(c, tone(k * 0 + .16, 'gold'), np.exp(-((e - 1.06) / .12) ** 2) * fr * sst(.004, .011, y)); br = np.exp(-((y - .050 + 11 * (x - .046) ** 2) / .0036) ** 2) * sst(.018, .028, x) * sst(.072, .060, x) * fr; c = mix(c, tone(k - .16, 'gold'), .7 * br)
        lip = np.maximum(np.exp(-((x / .0170) ** 4 + ((y + .0695 - 14 * x * x) / .0062) ** 2)), np.exp(-((x / .0135) ** 4 + ((y + .0820 - 14 * x * x) / .0066) ** 2))) * fr; c = mix(c, c * [.98, .50, .50], .85 * lip); return mix(c, c * [.45, .25, .32], .85 * fr * np.exp(-((y + .0758 - 20. * x * x) / .0017) ** 2) * (x < .020))
    add('head', head, H(-.16, -.21, -.15), H(.16, .16, .16), 880, Wt(Head=1), facep, mirror=True, h=.0060, res=1.9, stuff=dict(marble='none'))
    # ---- curls: fat locks that wind up like snails, laid in rings round the crown
    cl = []
    for el, n, off in ((1.35, 3, 0.), (.92, 8, .2), (.50, 11, .0), (.10, 12, .5), (-.28, 10, .0), (-.62, 8, .5)):
        for i in range(n):
            a = (i + off) / n * 2 * pi; v = A([np.sin(a) * np.cos(el), np.sin(el), np.cos(a) * np.cos(el)])
            if v[2] > .30 and v[1] < .42 + .25 * abs(v[0]): continue
            o = A([.0, .030, -.016]) + v * [.122, .116, .120]; u = nrm(np.cross(v, [.02, 1, .03])); cl.append((H(*o), v, u, np.cross(u, v), (.039 if el > -.5 else .034) * (1 + .12 * np.sin(i * 2.4 + el * 5)), 1 if (i + int(el * 9)) % 2 else -1))
    def locks(P):
        d = np.full(len(P), 9.); sp = np.zeros(len(P))
        for c, v, a, b, r, s in cl:
            q = (P - c) / hk; n = q @ v; x, y = q @ a, (q @ b) * s; R = np.hypot(x, y); th = np.arctan2(y, x); e = (np.sqrt(R ** 2 + (n * 1.25) ** 2) - r) * .9; g = np.cos(th - R / r * 5.2); e = e - .0050 * g * sst(.15, .4, R / r) * sst(1.15, .9, R / r); m = e < d; d = np.where(m, e, d); sp = np.where(m, g, sp)
        return d, sp
    def curls(P): d = ell(P, H(0, .030, -.022), A([.124, .124, .120]) * hk) / hk; d = smax(d, (P - HC)[:, 2] / hk - .040 - .9 * np.maximum((P - HC)[:, 1] / hk - .06, 0), .01); return blend(.004, d, locks(P)[0]) * hk * .9
    add('curls', curls, H(-.18, -.15, -.19), H(.18, .20, .16), 800, Wt(Head=1), lambda t: tone(value(t) - .01 + .07 * locks(t['P'])[1], 'gold'), h=.0066, res=1.1, stuff=dict(gold='hair'))
    # ---- wings of separate feathers, the long ones dipped in gold
    dg = np.deg2rad; F = [(.20 + .035 * i, .135 + .016 * i, dg(-66 + 15.5 * i), .34 + .030 * i - .006 * max(i - 4, 0) ** 2 * 2, .046, .0062, 0) for i in range(6)] + [(.03 + .042 * i, .03 + .025 * i, dg(-97 + 6 * i), .30 + .012 * i, .044, .0062, 0) for i in range(5)]
    F += [(.03 + .052 * i, .045 + .026 * i, dg(-92 + 11 * i), .175 + .010 * i, .040, .0125, 1) for i in range(8)] + [(.03 + .055 * i, .055 + .026 * i, dg(-86 + 11 * i), .085 + .006 * i, .034, .0185, 2) for i in range(8)]
    def wp(t, k_, u, v, b, T, i): k = quill(value(t) + .07, u, v); c = tone(k, 'marble'); c = mix(c, tone(k + .02, 'gold'), np.maximum(sst(.74, .84, u) * (k_ == 0), sst(.80, .90, u) * (k_ == 1) * .8)); return rimmed(c, tone(value(t) + .04, 'gold'), b, .3)
    wings(K, J['chest'] + A([.05, .10, -.13]), .78, F, [(0, 0), (.14, .11), (.30, .175), (.44, .185)], wp, 540, add=add)
    # ---- a red cloth wound low round the hips, knotted at the side, its end flying behind
    def cl_(P): th = np.arctan2(P[:, 0], P[:, 2] / .92); r = np.hypot(P[:, 0] * .86, P[:, 2] / .92); y = P[:, 1] - .925 - dy + .045 * np.cos(th - 1.1); return th, r, y
    def cloth(P): th, r, y = cl_(P); R = .232 + .012 * np.cos(th * 2) - .10 * np.maximum(y - .03, 0); fo = .012 * np.abs(np.sin(y * 42 + 1.2 * np.sin(th + .6))) ; d = smax((np.abs(r - R) - .016 - fo) * .8, np.abs(y) - .072 - .012 * np.sin(th * 3), .018); kn = J['hips'] + A([.225, .0, -.095]); return blend(.012, d, ell(P, kn, (.042, .050, .046)) - .004 * np.sin(P[:, 1] * 120))
    add('cloth', cloth, (-.34, .78 + dy, -.29), (.34, 1.10 + dy, .29), 400, Wt(Hips=.85, Thigh_L=lambda P: .3 * sst(.02, .14, P[:, 0]), Thigh_R=lambda P: .3 * sst(-.02, -.14, P[:, 0])), lambda t: tone(value(t) + .03, 'red'), h=.0078)
    tail = curve([J['hips'] + A(p) for p in ((.19, .0, -.10), (.23, -.03, -.24), (.26, -.13, -.38), (.34, -.12, -.56), (.36, -.20, -.68))], 20)
    def tl(P): T, O, D = along(P, tail); s = O[:, 1] + .3 * O[:, 0]; n = np.sqrt(np.maximum((O * O).sum(1) - s * s, 0)); return smax(np.abs(s) - .030 - .065 * T, n - .015 - .006 * np.sin(s * 85 + T * 5) * T, .008)
    lo, hi = around(tail, .12); add('tail', tl, lo, hi, 170, Wt(Hips=lambda P: sst(.3, 0, along(P, tail)[0]) + 1e-3, Cape=lambda P: sst(0, .3, along(P, tail)[0]) * sst(.9, .4, along(P, tail)[0]), CapeTip=lambda P: sst(.4, .9, along(P, tail)[0])), lambda t: (lambda T: rimmed(tone(value(t) + .03, 'red'), tone(value(t) + .05, 'gold'), sst(.90, .92, T)))(along(t['P'], tail)[0]), h=.0072)
    # ---- a quiver on its strap
    qa, qb = J['chest'] + A([-.11, .20, -.185]), J['chest'] + A([.09, -.17, -.205]); ql = Limb(qa, qb); ends = ((.022, .012), (-.022, .016), (0, -.024))
    def quiv(P):
        t, r, th = ql(P); d = smax(r - prof(t, [(0, .062), (.1, .052), (1, .040)]) - .007 * (bump(t, .05, .05) + bump(t, .93, .05)), np.maximum(-t, t - 1) * ql.L, .006); sh = [cap(P, ql.at(.1, a, b), ql.at(-.30, a * 1.3, b * 1.3), .0065) for a, b in ends]
        for a, b in ends: q = (P - ql.at(-.26, a * 1.3, b * 1.3)) @ np.stack([ql.x, ql.y, ql.z], 1); sh.append(smax(np.minimum(np.abs(q[:, 0]), np.abs(q[:, 2])) - .0045, np.maximum(np.hypot(q[:, 0], q[:, 2]) - .022, np.abs(q[:, 1]) - .036), .003))
        return np.minimum(d, np.min(sh, 0))
    lo, hi = around([ql.at(-.42), qb], .085); add('quiver', quiv, lo, hi, 210, Wt(Chest=1), lambda t: (lambda q: np.where((q < -.02)[:, None], tone(value(t) + .1, 'marble'), rimmed(tone(value(t), 'red'), gold(t), ((q < .11) | (q > .87)) * 1.)))(ql(t['P'])[0]), h=.0060, stuff=dict(red='leather'))
    def strap(P): u = nrm(A([.55, .83, 0.])); y = P[:, 1] - dy; r = np.hypot(P[:, 0], P[:, 2] / .86); R = prof(y, [(1.0, .216), (1.06, .222), (1.18, .205), (1.32, .187), (1.42, .167), (1.50, .118)]) + .050 * np.exp(-((y - 1.06) / .10) ** 2) * np.clip(P[:, 2] / .15, 0, 1) + .010; return smax((np.abs(r - R) - .010) * .85, np.abs((P - J['chest'] - [0, .02, 0]) @ u) - .021, .006)
    add('strap', strap, J['chest'] + [-.24, -.20, -.22], J['chest'] + [.24, .24, .26], 190, Wt(Chest=lambda P: sst(-.10, .02, (P - J['chest'])[:, 1]) + .05, Spine=lambda P: sst(.02, -.10, (P - J['chest'])[:, 1])), lambda t: (lambda e: rimmed(tone(value(t) + .02, 'red'), gold(t), sst(.013, .016, e)))(np.abs((t['P'] - J['chest'] - [0, .02, 0]) @ nrm(A([.55, .83, 0.])))), h=.0070, stuff=dict(red='leather'))
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); K.fist(s, x, Limb(J['elbow'] * m, J['wrist'] * m), J['wrist'] * m, 'marble', tris=250)
    # ---- the bow: +X toward the target, +Y along the limbs
    bw = curve([(-.15, -.46, 0), (-.055, -.39, 0), (.055, -.21, 0), (.0, -.05, 0), (.0, .05, 0), (.055, .21, 0), (-.055, .39, 0), (-.15, .46, 0)], 36); hb = Wt(Weapon=1)
    def bow(P): T, O, D = along(P, bw); return np.minimum(np.sqrt((O * O).sum(1)) - .010 - .014 * np.sin(np.clip(T, 0, 1) * pi) - .007 * bump(T, .5, .055), np.min([ell(P, (-.158, .468 * s, 0), (.027, .027, .022)) for s in (1, -1)], 0))
    add('bow', bow, (-.20, -.54, -.04), (.10, .54, .04), 260, hb, lambda t: rimmed(gold(t), tone(value(t), 'red'), (np.abs(t['P'][:, 1]) < .060) * 1.), h=.0060, group=1, stuff=dict(red='leather'))
    add('string', lambda P: np.minimum(cap(P, (-.125, -.43, 0), (-.10, 0, 0), .0055), cap(P, (-.125, .43, 0), (-.10, 0, 0), .0055)), (-.15, -.46, -.02), (-.07, .46, .02), 90, Wt(Weapon=lambda P: np.clip(np.abs(P[:, 1]) / .43, 0, 1), String=lambda P: 1 - np.clip(np.abs(P[:, 1]) / .43, 0, 1)), lambda t: tone(value(t) + .2, 'marble'), h=(.004, .008, .004), group=1, res=.6)
    def heart(P): x, y = P[:, 0] - .395, np.abs(P[:, 1]); w_ = prof(x, [(-.050, .004), (-.040, .030), (-.018, .042), (.030, .026), (.088, .001)]); return smax((y - w_ - .012 * np.exp(-((x + .045) / .012) ** 2) * (y > .012)) * .8, np.maximum(np.abs(P[:, 2]) - .004 - .012 * np.clip(1 - y / np.maximum(w_, .004), 0, 1), np.maximum(-.052 - x, x - .088)), .003)
    def arr(P): d = cap(P, (-.10, 0, 0), (.36, 0, 0), .0085); fl = smax(np.minimum(np.abs(P[:, 1]), np.abs(P[:, 2])) - .004, np.maximum(np.hypot(P[:, 1], P[:, 2]) - .032 + .25 * np.maximum(P[:, 0] + .03, 0), np.maximum(-.09 - P[:, 0], P[:, 0] - .03)), .003); return np.minimum(d, np.minimum(heart(P), fl))
    add('arrow', arr, (-.13, -.07, -.045), (.50, .07, .045), 230, Wt(String=1), lambda t: np.where((t['P'][:, 0] > .345)[:, None], gold(t), np.where((t['P'][:, 0] < .035)[:, None], tone(value(t) + .1, 'red'), tone(value(t), 'wood'))), h=.0052, group=1, stuff=dict(red='feather')); return K

def ba():
    S = dict(hand=1., head=1.5, leg=.60, tris=.9, wide=.7); K = kit(S, lambda J, HC: []); value, metal = K.value, K.metal; add = sculptor(K); gold = metal('gold')
    # its own bones: the bird flies upright here and is tipped forward by its animations
    C = A([0, .62, 0]); HC = A([0, 1.03, .03]); hk = 1.45; bones = [('Root', None, A([0, 0, 0.])), ('Hips', 'Root', C), ('Head', 'Hips', A([0, .86, .01])), ('WingL', 'Hips', A([.10, .74, -.03])), ('WingL2', 'WingL', A([.52, .90, -.05])), ('WingR', 'Hips', A([-.10, .74, -.03])), ('WingR2', 'WingR', A([-.52, .90, -.05])), ('Tail', 'Hips', A([0, .42, -.10])), ('LegL', 'Hips', A([.075, .46, .04])), ('LegR', 'Hips', A([-.075, .46, .04]))]
    ids = {b[0]: i for i, b in enumerate(bones)}; K.bones[:] = bones; K.ids.clear(); K.ids.update(ids); K.idn = set(ids); K.grips.clear(); Wt = K.Wt
    H = lambda x, y, z: HC + A([x, y, z]) * hk; q_ = lambda P: (P - HC) / hk
    # ---- a falcon's body, scaled with small feathers, pale in front
    def body(P): X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = blend(.06, ell(P, C + [0, .02, .015], (.155, .235, .150)), ell(P, C + [0, .19, .01], (.105, .10, .095))); d = blend(.05, d, ell(X, C + [.075, -.16, .03], (.070, .105, .075))); v = (P[:, 1] - .45) * 21; u = np.arctan2(P[:, 0], P[:, 2]) * 6 + .5 * pi * (np.floor(v) % 2); return d - .007 * (1 - np.abs(np.sin(u))) * (1 - v % 1)
    def bodyp(t):
        P = t['P']; v = (P[:, 1] - .45) * 21; th = np.arctan2(P[:, 0], P[:, 2]); u = th * 6 + .5 * pi * (np.floor(v) % 2); k = value(t) + .02 - .16 * sst(.30, .02, v % 1) + .05 * (1 - np.abs(np.sin(u))); fr = sst(1.5, 1.1, np.abs(th)); c = mix(tone(k, 'teal'), tone(k + .05, 'white'), fr); tip = sst(.40, .15, v % 1) * sst(.75, .35, np.abs(np.sin(u))); return mix(c, tone(k, 'red'), .8 * tip * fr)
    K.add('body', body, (-.20, .30, -.20), (.20, .92, .22), 560, Wt(Hips=lambda P: sst(.92, .80, P[:, 1]) + .02, Head=lambda P: sst(.80, .92, P[:, 1])), bodyp, h=.008, stuff=dict(teal='feather', white='feather', red='feather'))
    # ---- a gilded face, the lips parted to spit
    def head(P):
        X = q_(P); X = np.stack([np.abs(X[:, 0]), X[:, 1], X[:, 2]], 1); d = blend(.05, ell(X, (0, .015, 0), (.105, .122, .115)), ell(X, (0, -.062, .040), (.074, .072, .074))); d = blend(.030, d, ell(X, (.056, -.030, .076), (.034, .028, .032))); d = blend(.018, d, ell(X, (0, -.116, .088), (.026, .019, .021))); d = blend(.018, d, cap(X, (.016, .044, .112), (.074, .046, .084), .015, .012)); d = smax(d, -ell(X, (.043, .010, .135), (.028, .017, .023)), .012)
        d = blend(.012, d, cap(X, (0, .030, .114), (0, -.022, .140), .0095, .0145)); d = blend(.008, d, ell(X, (.013, -.026, .128), (.0115, .0095, .013))); d = blend(.006, d, ell(X, (.043, .007, .103), (.0215, .0150, .0150))); d = blend(.005, d, cap(X, (.022, .018, .117), (.064, .016, .102), .0050))
        d = blend(.008, d, cap(X, (0, -.0610, .119), (.023, -.0655, .108), .0085, .0050)); d = blend(.008, d, cap(X, (0, -.0880, .114), (.019, -.0830, .107), .0095, .0055)); d = smax(d, -ell(X, (0, -.0745, .128), (.0165, .0080, .030)), .004)
        d = blend(.03, d, cap(X, (0, -.08, 0), (0, -.17, -.01), .060, .070)); d = blend(.008, d, smax(ell(X, (.110, -.002, .006), (.012, .030, .020)), -ell(X, (.121, .0, .012), (.008, .018, .011)), .005)); return blend(.012, d, smax(cap(X, (0, -.125, .098), (0, -.205, .116), .0155, .0200), -.215 - X[:, 1], .006)) * hk
    def headp(t):
        q = q_(t['P']); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; k = value(t) + .02; c = metal('gold', k0=.06)(t); fr = z > .05; e = np.hypot((x - .043) / .0235, (y - .007) / .0130); dk = tone(np.full(len(x), .16), 'blue'); kohl = np.maximum(sst(1.42, 1.28, e), bump(y, .004 - .10 * (x - .07), .0050) * (x > .06) * (x < .102)); br = bump(y, .043 - 5 * (x - .045) ** 2, .0058) * (x > .014) * (x < .090); c = mix(c, dk, np.clip(np.maximum(kohl, br), 0, 1) * (z > .02))
        c = mix(c, A([1, .98, .92]), sst(1.0, .88, e) * fr); ir = np.hypot(x - .042, y - .008); c = mix(c, tone(1.0 - 22 * ir, 'ember'), sst(.0125, .0110, ir) * sst(1.0, .88, e) * fr); c = mix(c, dk, sst(.0055, .0042, ir) * fr); m = np.hypot(x / .0185, (y + .0745) / .0095); c = mix(c, tone(.70 - .40 * m, 'ember'), sst(1.25, .95, m) * fr); bd = (y < -.128) * (z > .07) * (x < .03); return mix(c, tone(k + .1 * np.sin(y * 420), 'blue'), bd * 1.)
    add('head', head, H(-.14, -.24, -.14), H(.14, .16, .18), 880, Wt(Head=1), headp, mirror=True, h=.0056, res=1.7)
    # ---- a striped wig, tight over the brow, its two ends lying on the collar
    lp = curve([(.118, .020, .028), (.128, -.080, .050), (.112, -.180, .082), (.104, -.270, .100)], 14)
    def wig_(q):
        X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); x, y, z = X.T; sk = ell(X, (0, .024, -.024), (.129, .127, .124)); fl = smax((np.hypot(x / prof(y, [(-.24, .150), (-.12, .160), (.02, .134)]), (z + .032) / .098) - 1) * .095, np.maximum(y - .03, -.225 - y), .014); T, O, D = along(X, lp); n = nrm(np.cross(D, A([1., 0, 0]))); dp = (O * n).sum(1); ac = np.sqrt(np.maximum((O * O).sum(1) - dp ** 2, 0)); st = smax(np.abs(dp) - .014, ac - .034, .008); d = smax(blend(.03, sk, fl), z - .026 - .50 * np.maximum(y - .05, 0), .012); return blend(.014, d, st), T, st - d, y
    def wig(P): q = q_(P); d, T, o, y = wig_(q); return (d - .0028 * np.sin(y * 140)) * hk * .85
    def wigp(t):
        q = q_(t['P']); d, T, o, y = wig_(q); k = value(t); c = rimmed(tone(k, 'blue'), tone(k + .05, 'gold'), sst(-.25, .25, np.sin(y * 140)), .3); c = mix(c, tone(k + .04, 'red'), sst(.017, .012, np.abs(y - .066 - .1 * q[:, 2]))); return rimmed(c, gilt(t), np.maximum(sst(.94, .955, T) * (o < 0), sst(.002, .012, q[:, 2] - .5 * np.maximum(y - .05, 0)) * (y > .03)))
    add('wig', wig, H(-.22, -.31, -.16), H(.22, .18, .14), 620, Wt(Head=1), wigp, mirror=True, h=.0066, res=1.1)
    # ---- the sun between two horns
    dc = H(0, .250, -.005); hn = curve([(.02, -.155, 0), (.135, -.120, 0), (.190, .02, 0), (.165, .165, 0)], 14)
    def disk(P): q = P - dc; r = np.hypot(q[:, 0], q[:, 1]); X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); T, O, D = along(X, hn); d = smax(r - .135, np.abs(q[:, 2]) - .020 - .030 * np.sqrt(np.clip(1 - (r / .112) ** 2, 0, 1)) - .012 * sst(.112, .118, r), .006); return np.minimum(d, np.sqrt((O * O).sum(1)) - .024 + .016 * T)
    def diskp(t): r = np.hypot(*(t['P'] - dc)[:, :2].T); return rimmed(gold(t), tone(.46 - .26 * r / .125 + .22 * (value(t) - .5), 'ember'), sst(.113, .109, r), .5)
    add('disk', disk, dc - [.23, .19, .07], dc + [.23, .21, .07], 340, Wt(Head=1), diskp, mirror=True, h=.0070, res=1.1)
    # ---- a broad collar
    def col(P): th = np.arctan2(P[:, 0], P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); return th, r, prof(r, [(.05, .880), (.09, .855), (.13, .825), (.19, .740)]) - .030 * np.cos(th)
    def colp(t): th, r, y = col(t['P']); b = np.floor((r - .055) / .036); u = (r - .055) % .036; k = value(t) + .03 + .10 * np.sin(th * 26 + b); c = mix(tone(k, 'blue'), tone(k, 'red'), (b == 2) * 1.); c = mix(c, tone(k, 'teal'), (b == 1) * 1.); return rimmed(c, gold(t), np.maximum(sst(.009, .006, np.minimum(u, .036 - u)), sst(.158, .161, r)), .3)
    add('collar', lambda P: (lambda th, r, y: smax((np.abs(P[:, 1] - y) - .014) * .6, np.maximum(r - .176, .05 - r), .008))(*col(P)), (-.20, .67, -.20), (.20, .93, .20), 280, Wt(Hips=.7, Head=.3), colp, h=.0070)
    # ---- smooth banded wings, like the winged figures in tomb paintings
    def wp(t, a, v, s, i):   # bands of colour: gold at the shoulder, teal, red, then long blue feathers with pale tips
        k = value(t) + .02 - .16 * s ** 3 + .10 * sst(.12, .04, s); c = tone(k, 'blue'); c = mix(c, tone(k + .05, 'white'), sst(.88, .91, v)); c = mix(c, tone(k + .03, 'red'), sst(.60, .585, v)); c = mix(c, tone(k + .06, 'gold'), sst(.03, .02, np.abs(v - .60))); c = mix(c, tone(k + .02, 'teal'), sst(.315, .30, v)); c = mix(c, tone(k + .06, 'gold'), sst(.03, .02, np.abs(v - .31))); return mix(c, tone(k + .06, 'gold'), sst(.03, .0, v))
    wingpair(K, A([.08, .72, -.03]), .92, .44, 9, wp, 520, up=.09, lift=.22)
    for q in K.parts[-2:]: q['stuff'] = dict(blue='feather', white='feather', red='feather', teal='feather')
    # ---- a fan of tail feathers, and two legs
    def tl(P): v = (.44 - P[:, 1]) / .40; w_ = .055 + .13 * np.clip(v, 0, 1); u = P[:, 0] / w_; s = np.abs((u * 2.5 + .5) % 1 - .5) * 2; return v, u, s, w_
    def tail(P): v, u, s, w_ = tl(P); return smax((np.abs(P[:, 2] + .10 + .10 * v + .03 * u * u) - .010 - .008 * (1 - s * s)) * .8, np.maximum((np.abs(u) - 1) * w_, np.maximum(-v, v - 1 + .10 * s ** 2.5 + .06 * u * u) * .4), .008)
    def tp_(t): v, u, s, w_ = tl(t['P']); k = value(t) - .14 * s ** 3; c = tone(k, 'blue'); c = mix(c, tone(k + .05, 'white'), sst(.84, .87, v)); return mix(c, tone(k + .06, 'gold'), np.maximum(sst(.05, .035, np.abs(v - .80)), sst(.05, .035, np.abs(v - .42))))
    K.add('tail', tail, (-.22, .00, -.30), (.22, .46, -.05), 260, Wt(Hips=lambda P: sst(.25, 0, tl(P)[0]), Tail=lambda P: sst(0, .25, tl(P)[0]) + 1e-3), tp_, h=(.008, .009, .007), stuff=dict(blue='feather', white='feather'))
    for s, x in (('L', 1), ('R', -1)):
        a, b = A([.075 * x, .44, .04]), A([.085 * x, .27, .05])
        def lg(P, a=a, b=b, x=x): d = cap(P, a, b, .026, .020); return np.minimum(d, np.min([smin(cap(P, b, b + A([dx, -.02, dz]), .020, .015), cap(P, b + A([dx, -.02, dz]), b + A([dx * 1.35, -.075, dz * 1.35]), .015, .003), .01) for dx, dz in ((-.045, .07), (0, .09), (.045, .07), (0, -.05))], 0))
        K.add('leg' + s, lg, b - .13, a + [.10, .05, .12], 170, Wt(**{'Leg' + s: 1}), lambda t, b=b: mix(tone(value(t) + .02, 'gold'), tone(value(t) - .1, 'black'), sst(b[1] - .035, b[1] - .05, t['P'][:, 1])), h=.0065, stuff=dict(gold='leather', black='leather'))
    return K

ALL = {n: (f, n.upper()) for n, f in globals().copy().items() if n in ('hoplite', 'putto', 'jackal', 'ba')}
if __name__ == '__main__': f, m = ALL[sys.argv[1]]; finish(sys.argv[1].capitalize(), f, sys.argv[2], 1536, 1024, moves='troop_moves:' + m)
