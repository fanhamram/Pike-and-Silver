"""Poses the sculpt, bakes the animations and writes the .glb the game loads.  python rig.py sculpt.pkl out.glb"""
import sys, pickle, json, struct, io, importlib
from clay import *
from scipy.spatial.transform import Rotation as Ro
pi = np.pi

def frame(a, b): x = nrm(a); z = nrm(b - x * (x @ b)); return np.stack([x, np.cross(z, x), z], 1)
def turn(y=0, p=0, r=0): return Ro.from_euler('YXZ', [y, p, r]).as_matrix()

class Rig:
    def __init__(s, d):
        s.B = d['bones']; s.id = {b[0]: i for i, b in enumerate(s.B)}; s.J = {b[0]: b[2] for b in s.B}; s.G = d['grips']; s.up = s.J['Hips'][1] - .98
    def solve(s, k):
        "k: a pose. Gives each bone's turn and place in the model's space."
        J, R, X = s.J, {}, {}; k = dict(k)
        up = A([0, s.up, 0]); root = turn(k.get('root', 0)); R['Root'], X['Root'] = root, A([0, 0, 0.])
        R['Hips'] = turn(*k.get('hipR', (0, 0, 0))); X['Hips'] = J['Hips'] + A(k.get('hip', (0, 0, 0)), float)
        def kid(n, p, r): R[n] = r; X[n] = X[p] + R[p] @ (J[n] - J[p])
        c = turn(*k.get('chestR', (0, 0, 0))); mid = Ro.from_matrix(np.stack([R['Hips'], c])).mean().as_matrix(); kid('Spine', 'Hips', mid); kid('Chest', 'Spine', c)
        h = turn(*k.get('headR', (0, 0, 0))); kid('Neck', 'Chest', Ro.from_matrix(np.stack([c, h])).mean().as_matrix()); kid('Head', 'Neck', h)
        pl = k.get('plume', (0, 0))
        if 'Plume' in J: kid('Plume', 'Head', h @ turn(pl[1], pl[0], 0)); kid('PlumeTip', 'Plume', R['Plume'] @ turn(pl[1], pl[0] * 1.3, 0))
        for n, p, _ in s.B:   # a hero's own hanging pieces, such as a cape
            if n not in R and p in ('Hips', 'Chest', 'Head', 'Cape', 'WingL', 'WingR'): kid(n, p, R[p] @ turn(*k.get(n, (0, 0, 0))))
        for sd, x in (('L', 1), ('R', -1)):
            n = [b + '.' + sd for b in ('Thigh', 'Shin', 'Foot')]; fp, yaw, pitch = k['foot' + sd]; X[n[0]] = X['Hips'] + R['Hips'] @ (J[n[0]] - J['Hips']); s.limb(R, X, n, A([fp[0], fp[1], fp[2]], float) + J[n[2]], A(k.get('knee' + sd, (.12 * x, 0, 1.)), float), A([0, 0, 1.])); R[n[2]] = turn(yaw, pitch)   # knee: which way it points, if not ahead
        # the weapon, placed against the chest, and both hands on it
        g, dr, bl = [A(v, float) for v in k['hal']]; at = X['Chest'] + c @ (g + up - J['Chest']); y = nrm(c @ dr); b = c @ bl; xx = nrm(b - y * (y @ b)); R['Weapon'] = np.stack([xx, y, np.cross(xx, y)], 1); X['Weapon'] = at - y * k['rg']
        if 'pavise' in k: q, r = k['pavise']; R['Shield'], X['Shield'] = turn(*r), A(q, float)   # a shield that is placed by itself, wherever he stands, so that it can rest on the ground
        for sd, x in (('L', 1), ('R', -1)):
            n = [b + '.' + sd for b in ('UpperArm', 'Forearm', 'Hand')]; X[n[0]] = X['Chest'] + c @ (J[n[0]] - J['Chest']); G, a, gx, p = s.G[sd]; off = np.linalg.norm(G - J[n[2]]); free = k.get('free' + sd); grip = X['Weapon'] + y * k['rg' if sd == 'R' else 'lg'] if free is None else X['Chest'] + c @ (A(free, float) + up - J['Chest'])
            ax = y if free is None else c @ nrm(A(k.get('ax' + sd, (0, .3, 1.)), float))
            if 'on' + sd in k: grip, ax = X['Shield'] + R['Shield'] @ A(k['on' + sd][0], float), R['Shield'] @ nrm(A(k['on' + sd][1], float))   # a hand on the shield: where, and along what it closes
            if 'plant' + sd in k:   # a hand set down by itself, flat on the ground for instance: where the wrist is, which way the fingers and the palm face, and where the elbow points, all in the figure's own space
                q, f, pl, el = [A(v, float) for v in k['plant' + sd]]; f = nrm(f); g_ = np.cross(nrm(pl - f * (f @ pl)), f) * x; s.limb(R, X, n, q, el, A([x * .3, -.5, -.8])); R[n[2]] = np.stack([f, g_, np.cross(f, g_)], 1) @ np.stack([a, gx, np.cross(a, gx)], 1).T; continue
            fd = nrm(grip - X[n[0]])
            for _ in range(5): fa = nrm(fd - ax * (ax @ fd)); s.limb(R, X, n, grip - fa * off, c @ A(k.get('pole' + sd, (x * .7, -.8, -.5)), float), A([x * .3, -.5, -.8])); fd = X[n[2]] - X[n[1]]
            H0 = np.stack([a, gx, np.cross(a, gx)], 1); H1 = np.stack([fa, ax, np.cross(fa, ax)], 1); R[n[2]] = H1 @ H0.T
        if 'Basket' in J: kid('Basket', 'Weapon', turn(k.get('root', 0)).T @ turn(0, *k.get('Basket', (0, 0))))   # hangs straight down whichever way the weapon points, but for its swing
        if 'flail' in k:   # the chain and the beater of a flail, each pointing its own way in the model's space
            for n, p, v in zip(('Chain', 'Flail'), ('Weapon', 'Chain'), k['flail'][:2]): v = nrm(A(v, float)); ex = A(k['flail'][2], float); ex = nrm(ex - v * (v @ ex)); X[n] = X[p] + R[p] @ (J[n] - J[p]); R[n] = np.stack([ex, v, np.cross(ex, v)], 1)
        for n, p, _ in s.B:   # what hangs from or bends at a hand
            if n not in R and p in R and n not in ('String', 'Shield', 'BowU', 'BowD', 'Arrow', 'Nock'): kid(n, p, R[p] @ turn(*k.get(n, (0, 0, 0))))
        if 'String' in J: R['String'] = R['Weapon']; X['String'] = X['Weapon'] + R['Weapon'] @ (J['String'] - A([k.get('draw', 0.), 0, 0]))
        if 'Nock' in J: kid('Nock', 'String', R['String'])   # an arrow that stays on the string
        if 'BowU' in J:   # the limbs of a bow bend as it is drawn
            b = .46 * k.get('draw', 0.); [s_(n, 'Weapon', R['Weapon'] @ turn(0, 0, a)) for s_ in (kid,) for n, a in (('BowU', b), ('BowD', -b))]
        if 'Arrow' in J:   # arrow: 0 in the quiver, 1 in the right hand, 2 on the string, and the way between. quiver: where its tail is there, and which way it points
            a = k.get('arrow', 2.); (q, qd), sd = k['quiver'], lambda v: (lambda u: np.stack([u, nrm(np.cross(A([.2, .1, 1.]), u)), np.cross(u, nrm(np.cross(A([.2, .1, 1.]), u)))], 1))(nrm(v)); G, *_ = s.G['R']
            at = [(X['Quiver'] + R['Quiver'] @ (A(q, float) + up - J['Quiver']), sd(R['Quiver'] @ A(qd, float))), (X['Hand.R'] + R['Hand.R'] @ (G - J['Hand.R']), sd(c @ A(k.get('held', (.3, -.5, .8)), float))), (X['String'], R['String'])]
            i = min(int(a), 1); u = a - i; r0, r1 = at[i][1], at[i + 1][1]; R['Arrow'] = r0 @ Ro.from_rotvec(Ro.from_matrix(r0.T @ r1).as_rotvec() * u).as_matrix(); X['Arrow'] = at[i][0] * (1 - u) + at[i + 1][0] * u
        if 'Shield' in J and 'Shield' not in R:   # its place and the way it faces, both on the chest
            q, f = [A(v, float) for v in k['shield']]; z = nrm(c @ f); y = nrm(A([0, 1., 0]) - z * z[1]); R['Shield'] = np.stack([np.cross(y, z), y, z], 1); X['Shield'] = X['Chest'] + c @ (q + up - J['Chest'])
        for n in R:
            if n != 'Root': R[n] = root @ R[n]; X[n] = root @ X[n]
        if 'loose' in k: s.scatter(R, X, k['loose'])
        return R, X
    def scatter(s, R, X, loose):
        "pieces that have come off: bone -> (where its middle is, its turn, how far it has got there from 0 to 1, its middle on the bone). What hangs from a piece goes with it"
        R0, X0 = dict(R), dict(X)
        for n, p, _ in s.B:
            if n in loose:
                at, r, u, mid = loose[n]; c = X0[n] + R0[n] @ mid; d = Ro.from_matrix(r @ R0[n].T).as_rotvec(); R[n] = Ro.from_rotvec(d * u).as_matrix() @ R0[n]; X[n] = c + (at - c) * u - R[n] @ mid
            elif p is not None and p not in ('Root',) and n not in ('Weapon', 'Root', 'Hips'): q = R[p] @ R0[p].T; R[n] = q @ R0[n]; X[n] = X[p] + q @ (X0[n] - X0[p])
    def limb(s, R, X, n, goal, pole, pole0):
        J = s.J; a0, b0, c0 = J[n[0]], J[n[1]], J[n[2]]; l1, l2 = np.linalg.norm(b0 - a0), np.linalg.norm(c0 - b0); o = X[n[0]]; v = goal - o; L = np.clip(np.linalg.norm(v), abs(l1 - l2) + .02, (l1 + l2) * .998); v = nrm(v); p = nrm(pole - v * (v @ pole)); q = (l1 * l1 + L * L - l2 * l2) / (2 * L); e = o + v * q + p * np.sqrt(max(l1 * l1 - q * q, 0))
        X[n[1]] = e; X[n[2]] = o + v * L; R[n[0]] = frame(e - o, p) @ frame(b0 - a0, pole0).T; R[n[1]] = frame(X[n[2]] - e, p) @ frame(c0 - b0, pole0).T

class Chain:
    "no arms, as in a bird, a beast or a tower: every bone turns on the one before it. hip: moves the whole body; at: bone -> how far it is moved"
    def __init__(s, d): s.B = d['bones']; s.id = {b[0]: i for i, b in enumerate(s.B)}; s.J = {b[0]: b[2] for b in s.B}; s.legs = d['grips'].get('legs', []); s.d = d
    def solve(s, k):
        "step: a beast's foot -> how far it stands from its place, and how it is turned. Legs bend so that the feet stay there whatever the body does"
        R, X = {}, {}; J = s.J; at = dict(k.get('at', {}), Hips=k.get('hip', (0, 0, 0)))
        for n, p, j in s.B:
            if p is None: R[n], X[n] = np.eye(3), A([0, 0, 0.]); continue
            R[n] = R[p] @ turn(*k.get(n, (0, 0, 0))); X[n] = X[p] + R[p] @ (j - J[p] + A(at.get(n, (0, 0, 0)), float))
            for up, lo, foot, pole in s.legs:
                if n == foot: off, r = k.get('step', {}).get(foot, ((0, 0, 0), (0, 0, 0))); Rig.limb(s, R, X, (up, lo, foot), J[foot] + A(off, float), A(pole, float), A(pole, float)); R[foot] = turn(*r)
        if 'fall' in k: f, t = k['fall']; f.place(s, R, X, t)   # pieces that have come off, see falling.py
        return R, X

# ---------------------------------------------------------------- poses
F0 = dict(footL=((.05, 0, .10), .30, 0), footR=((-.07, 0, -.14), -.45, 0))
def lerp(a, b, t):
    if isinstance(a, dict): return {k: lerp(a.get(k, b.get(k)), b.get(k, a.get(k)), t) for k in {**a, **b}}
    if isinstance(a, (tuple, list)): return tuple(lerp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t
def keys(t, ks):
    for (t0, a, *_), (t1, b, *e) in zip(ks, ks[1:]):
        if t <= t1: u = np.clip((t - t0) / (t1 - t0), 0, 1); return lerp(a, b, u * u * (3 - 2 * u) if not e else u ** e[0])
    return ks[-1][1]
ROUND = 2.   # every hero has a `streak`, which their portrait plays when they are on a killstreak. Its last seconds, so many, run into each other and are repeated for as long as the pose is held
def rounded(f, T, *names):
    "a `streak` in which these bones only hang or swing, and have to be led back to where they were when the round began"
    def mix(x, a, b, w): return tuple(mix(*q, w) for q in zip(x, a, b)) if isinstance(x, tuple) else x + (a - b) * w
    def g(t):
        k = f(t); w = np.clip((t - T + ROUND) / ROUND, 0, 1) ** 3
        if w > 0: a, b = f(T - ROUND), f(T); k = dict(k, **{n: mix(k[n], a[n], b[n], w) for n in names})
        return k
    return g
def stride(ph, x, step, lift, duty=.40, w=0.):
    u = (ph / (2 * pi)) % 1
    if u < duty: q = u / duty; return ((w * x, .0 + .05 * max(q - .75, 0) * 4, step * (1 - 2 * q)), .08 * x, -.25 * max(.2 - q, 0) * 5 + .55 * max(q - .7, 0) / .3)
    q = (u - duty) / (1 - duty); return ((w * x, lift * np.sin(pi * q) ** .8 + .05 * (1 - q), step * (-1 + 2 * (q * q * (3 - 2 * q)))), .08 * x, .55 + .5 * np.sin(pi * min(q * 1.3, 1)) - .8 * q)
def run(ph, k, step=.46, lift=.30, bob=.045, tw=.20, low=.06):
    a = np.sin(ph + .6); k = dict(k); k['footL'] = stride(ph, 1, step, lift, w=-.05); k['footR'] = stride(ph + pi, -1, step, lift, w=-.05); y = bob * np.cos(2 * ph + .9)
    h = k.get('hip', (0, 0, 0)); k['hip'] = (h[0], h[1] - low + y, h[2]); r = k['hipR']; c = k['chestR']; k['hipR'] = (r[0] - tw * a, r[1], r[2] + .06 * np.sin(ph)); k['chestR'] = (c[0] + tw * .8 * a, c[1] + .03 * np.cos(2 * ph), c[2]); k['plume'] = (-.18 + .13 * np.sin(2 * ph + .4), .06 * np.sin(ph)); return k
# ---------------------------------------------------------------- the file
def clips_of(d):
    "a hero's moves are in <name>_moves.py; a troop names its own"
    if d.get('moves', '') is None: return {}   # an outfit moves as its hero does
    f, _, n = d.get('moves', d['hero'].lower() + '_moves:CLIPS').partition(':'); return getattr(importlib.import_module(f), n)
def moves(rig, clips, put):
    "every clip, frame by frame, as the file wants it. put: adds numbers to the file and gives back where they are"
    B = rig.B; par = [rig.id[b[1]] if b[1] else -1 for b in B]; f4 = np.float32
    anims = []
    for n, (T, fps, fn) in clips.items():
        m = int(round(T * fps)) + 1; ts = np.linspace(0, T, m); Q = np.zeros((len(B), m, 4)); X = np.zeros((len(B), m, 3))
        for j, t in enumerate(ts):
            r, x = rig.solve(fn(t))
            for i, b in enumerate(B):
                p = B[par[i]][0] if par[i] >= 0 else None; Q[i, j] = Ro.from_matrix(r[p].T @ r[b[0]] if p else r[b[0]]).as_quat(); X[i, j] = r[p].T @ (x[b[0]] - x[p]) if p else x[b[0]]
        for j in range(1, m): f = (Q[:, j] * Q[:, j - 1]).sum(1) < 0; Q[f, j] *= -1
        ti = put(ts.astype(f4), 5126, 'SCALAR', True); sm, chn = [], []
        rest = [b[2] - (B[par[i]][2] if par[i] >= 0 else 0) for i, b in enumerate(B)]
        for i, b in enumerate(B):
            sm.append(dict(input=ti, output=put(Q[i].astype(f4), 5126, 'VEC4'))); chn.append(dict(sampler=len(sm) - 1, target=dict(node=i, path='rotation')))
            if b[0] in ('Hips', 'Weapon', 'String', 'Shield') or np.abs(X[i] - rest[i]).max() > 1e-3: sm.append(dict(input=ti, output=put(X[i].astype(f4), 5126, 'VEC3'))); chn.append(dict(sampler=len(sm) - 1, target=dict(node=i, path='translation')))
        anims.append(dict(name=n, samplers=sm, channels=chn))
    return anims
def write(d, path):
    R = d['R']; rig = (Rig if 'Hand.L' in {b[0] for b in d['bones']} else Chain)(d); B = d['bones']; par = [rig.id[b[1]] if b[1] else -1 for b in B]; buf = bytearray(); views, acc = [], []
    def put(a, ct, ty, mm=False, tgt=None):
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': tgt} if tgt else {}))); buf.extend(a.tobytes())
        acc.append(dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty, **(dict(min=np.atleast_1d(a.min(0)).tolist(), max=np.atleast_1d(a.max(0)).tolist()) if mm else {}))); return len(acc) - 1
    f4 = np.float32; nodes = [dict(name=b[0].replace('.', '_'), translation=[float(v) for v in b[2] - (B[par[i]][2] if par[i] >= 0 else 0)]) for i, b in enumerate(B)]
    for i, p in enumerate(par):
        if p >= 0: nodes[p].setdefault('children', []).append(i)
    ib = np.stack([np.eye(4)] * len(B)).astype(f4); ib[:, 3, :3] = -np.stack([b[2] for b in B]); ibm = put(ib.reshape(-1, 16), 5126, 'MAT4'); meshes = []
    for g, name in ((0, d['hero']), (1, 'Weapon')):
        I = R['I'][(R['group'][R['I']] == g).all(1)]
        if not len(I): continue
        u, inv = np.unique(I, return_inverse=True); W = R['W'][u]; W = np.pad(W, ((0, 0), (0, max(4 - W.shape[1], 0)))); ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w[w < .01] = 0; w /= w.sum(1, keepdims=True); ix[w == 0] = 0
        at = dict(POSITION=put(R['P'][u].astype(f4), 5126, 'VEC3', True, 34962), NORMAL=put(R['N'][u].astype(f4), 5126, 'VEC3', tgt=34962), TEXCOORD_0=put(np.stack([R['uv'][u, 0], 1 - R['uv'][u, 1]], 1).astype(f4), 5126, 'VEC2', tgt=34962), JOINTS_0=put(ix.astype(np.uint8), 5121, 'VEC4', tgt=34962), WEIGHTS_0=put(w.astype(f4), 5126, 'VEC4', tgt=34962))
        meshes.append(dict(name=name, primitives=[dict(attributes=at, indices=put(inv.reshape(-1).astype(np.uint32), 5125, 'SCALAR', tgt=34963), material=0)])); nodes.append(dict(name=name, mesh=g, skin=0))
    anims = moves(rig, clips_of(d), put)
    vi = []
    for im_, qual in ((d['img'], 93), (d['orm'], 90)):
        o = io.BytesIO(); im_.save(o, 'JPEG', quality=qual, subsampling=0); im = np.frombuffer(o.getvalue(), np.uint8)
        while len(buf) % 4: buf.append(0)
        vi.append(len(views)); views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(im))); buf.extend(im.tobytes())
    while len(buf) % 4: buf.append(0)
    G = dict(asset=dict(version='2.0', generator='Pike and Silver sculpt'), scene=0, scenes=[dict(nodes=[0] + list(range(len(B), len(nodes))))], nodes=nodes, meshes=meshes, skins=[dict(joints=list(range(len(B))), inverseBindMatrices=ibm, skeleton=0)], animations=anims,
             materials=[dict(name='painted_light', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1), metallicFactor=1, roughnessFactor=1))], textures=[dict(source=0, sampler=0), dict(source=1, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9987)], images=[dict(bufferView=v, mimeType='image/jpeg') for v in vi], buffers=[dict(byteLength=len(buf))], bufferViews=views, accessors=acc)
    if not anims: del G['animations']
    js = json.dumps(G, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + buf); print(path, len(R['I']), 'triangles', (28 + len(js) + len(buf)) // 1024, 'KB')
if __name__ == '__main__': write(pickle.load(open(sys.argv[1], 'rb')), sys.argv[2])
