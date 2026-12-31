"""Poses the sculpt, bakes the animations and writes the .glb the game loads.  python rig.py sculpt.pkl out.glb"""
import sys, pickle, json, struct, io
from clay import *
from scipy.spatial.transform import Rotation as Ro
pi = np.pi

def frame(a, b): x = nrm(a); z = nrm(b - x * (x @ b)); return np.stack([x, np.cross(z, x), z], 1)
def turn(y=0, p=0, r=0): return Ro.from_euler('YXZ', [y, p, r]).as_matrix()

class Rig:
    def __init__(s, d):
        s.B = d['bones']; s.id = {b[0]: i for i, b in enumerate(s.B)}; s.J = {b[0]: b[2] for b in s.B}; s.G = d['grips']; s.up = s.J['Hips'][1] - .98; s.heavy = d.get('style') == 'dota'
    def solve(s, k):
        "k: a pose. Gives each bone's turn and place in the model's space."
        J, R, X = s.J, {}, {}; k = dict(k)
        if s.heavy: h, c, e = k.get('hip', (0, 0, 0)), k['chestR'], k.get('headR', (0, 0, 0)); k['hip'] = (h[0], h[1] - .045, h[2] - .03); k['chestR'] = (c[0], c[1] + .10, c[2]); k['footL'], k['footR'] = [((k[f][0][0] + x, *k[f][0][1:]), *k[f][1:]) for f, x in (('footL', .055), ('footR', -.055))]
        up = A([0, s.up, 0]); root = turn(k.get('root', 0)); R['Root'], X['Root'] = root, A([0, 0, 0.])
        R['Hips'] = turn(*k.get('hipR', (0, 0, 0))); X['Hips'] = J['Hips'] + A(k.get('hip', (0, 0, 0)), float)
        def kid(n, p, r): R[n] = r; X[n] = X[p] + R[p] @ (J[n] - J[p])
        c = turn(*k.get('chestR', (0, 0, 0))); mid = Ro.from_matrix(np.stack([R['Hips'], c])).mean().as_matrix(); kid('Spine', 'Hips', mid); kid('Chest', 'Spine', c)
        h = turn(*k.get('headR', (0, 0, 0))); kid('Neck', 'Chest', Ro.from_matrix(np.stack([c, h])).mean().as_matrix()); kid('Head', 'Neck', h)
        pl = k.get('plume', (0, 0)); kid('Plume', 'Head', h @ turn(pl[1], pl[0], 0)); kid('PlumeTip', 'Plume', R['Plume'] @ turn(pl[1], pl[0] * 1.3, 0))
        for sd, x in (('L', 1), ('R', -1)):
            n = [b + '.' + sd for b in ('Thigh', 'Shin', 'Foot')]; fp, yaw, pitch = k['foot' + sd]; X[n[0]] = X['Hips'] + R['Hips'] @ (J[n[0]] - J['Hips']); s.limb(R, X, n, A([fp[0], fp[1], fp[2]], float) + J[n[2]], A([.12 * x, 0, 1.]), A([0, 0, 1.])); R[n[2]] = turn(yaw, pitch)
        # the halberd, placed against the chest, and both hands on it
        g, dr, bl = [A(v, float) for v in k['hal']]; at = X['Chest'] + c @ (g + up - J['Chest']); y = nrm(c @ dr); b = c @ bl; xx = nrm(b - y * (y @ b)); R['Halberd'] = np.stack([xx, y, np.cross(xx, y)], 1); X['Halberd'] = at - y * k['rg']
        for sd, x in (('L', 1), ('R', -1)):
            n = [b + '.' + sd for b in ('UpperArm', 'Forearm', 'Hand')]; X[n[0]] = X['Chest'] + c @ (J[n[0]] - J['Chest']); G, a, gx, p = s.G[sd]; off = np.linalg.norm(G - J[n[2]]); free = k.get('free' + sd); grip = X['Halberd'] + y * k['rg' if sd == 'R' else 'lg'] if free is None else X['Chest'] + c @ (A(free, float) + up - J['Chest'])
            ax = y if free is None else c @ nrm(A([0, .3, 1.])); fd = nrm(grip - X[n[0]])
            for _ in range(5): fa = nrm(fd - ax * (ax @ fd)); s.limb(R, X, n, grip - fa * off, c @ A(k.get('pole' + sd, (x * .7, -.8, -.5)), float), A([x * .3, -.5, -.8])); fd = X[n[2]] - X[n[1]]
            H0 = np.stack([a, gx, np.cross(a, gx)], 1); H1 = np.stack([fa, ax, np.cross(fa, ax)], 1); R[n[2]] = H1 @ H0.T
        for n in R:
            if n != 'Root': R[n] = root @ R[n]; X[n] = root @ X[n]
        return R, X
    def limb(s, R, X, n, goal, pole, pole0):
        J = s.J; a0, b0, c0 = J[n[0]], J[n[1]], J[n[2]]; l1, l2 = np.linalg.norm(b0 - a0), np.linalg.norm(c0 - b0); o = X[n[0]]; v = goal - o; L = np.clip(np.linalg.norm(v), abs(l1 - l2) + .02, (l1 + l2) * .998); v = nrm(v); p = nrm(pole - v * (v @ pole)); q = (l1 * l1 + L * L - l2 * l2) / (2 * L); e = o + v * q + p * np.sqrt(max(l1 * l1 - q * q, 0))
        X[n[1]] = e; X[n[2]] = o + v * L; R[n[0]] = frame(e - o, p) @ frame(b0 - a0, pole0).T; R[n[1]] = frame(X[n[2]] - e, p) @ frame(c0 - b0, pole0).T

# ---------------------------------------------------------------- poses
F0 = dict(footL=((.05, 0, .10), .30, 0), footR=((-.07, 0, -.14), -.45, 0))
GUARD = dict(F0, hip=(0, -.05, 0), hipR=(-.25, .04, 0), chestR=(-.38, .10, 0), headR=(.02, .06, 0), hal=((-.34, 1.0, .20), (.82, .40, .46), (.3, -.75, .5)), rg=-.36, lg=.18)
def lerp(a, b, t):
    if isinstance(a, dict): return {k: lerp(a.get(k, b.get(k)), b.get(k, a.get(k)), t) for k in {**a, **b}}
    if isinstance(a, (tuple, list)): return tuple(lerp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t
def keys(t, ks):
    for (t0, a, *_), (t1, b, *e) in zip(ks, ks[1:]):
        if t <= t1: u = np.clip((t - t0) / (t1 - t0), 0, 1); return lerp(a, b, u * u * (3 - 2 * u) if not e else u ** e[0])
    return ks[-1][1]
def stride(ph, x, step, lift, duty=.40, w=0.):
    u = (ph / (2 * pi)) % 1
    if u < duty: q = u / duty; return ((w * x, .0 + .05 * max(q - .75, 0) * 4, step * (1 - 2 * q)), .08 * x, -.25 * max(.2 - q, 0) * 5 + .55 * max(q - .7, 0) / .3)
    q = (u - duty) / (1 - duty); return ((w * x, lift * np.sin(pi * q) ** .8 + .05 * (1 - q), step * (-1 + 2 * (q * q * (3 - 2 * q)))), .08 * x, .55 + .5 * np.sin(pi * min(q * 1.3, 1)) - .8 * q)
def run(ph, k, step=.46, lift=.30, bob=.045, tw=.20, low=.06):
    a = np.sin(ph + .6); k = dict(k); k['footL'] = stride(ph, 1, step, lift, w=-.05); k['footR'] = stride(ph + pi, -1, step, lift, w=-.05); y = bob * np.cos(2 * ph + .9)
    h = k.get('hip', (0, 0, 0)); k['hip'] = (h[0], h[1] - low + y, h[2]); r = k['hipR']; c = k['chestR']; k['hipR'] = (r[0] - tw * a, r[1], r[2] + .06 * np.sin(ph)); k['chestR'] = (c[0] + tw * .8 * a, c[1] + .03 * np.cos(2 * ph), c[2]); k['plume'] = (-.18 + .13 * np.sin(2 * ph + .4), .06 * np.sin(ph)); return k
CARRY = dict(GUARD, hipR=(-.06, .12, 0), chestR=(-.18, .22, 0), headR=(0, .05, 0), hal=((-.33, 1.02, .14), (.56, .66, .50), (.7, -.5, -.2)), rg=-.36, lg=.18)
LANCE = dict(GUARD, hipR=(-.30, .25, 0), chestR=(-.45, .42, 0), headR=(0, .10, 0), hal=((-.30, .98, .02), (.34, .40, .86), (.8, -.6, 0)), rg=-.34, lg=.14, hip=(0, -.10, .05))
WIND = dict(GUARD, hip=(0, -.04, -.04), hipR=(-.5, 0, 0), chestR=(-.85, -.08, 0), headR=(-.05, .05, 0), hal=((-.20, 1.40, .30), (-.45, .80, -.40), (.2, .5, 1.)), rg=-.05, lg=-.50, footR=((-.10, 0, -.26), -.6, 0))
HIT = dict(GUARD, hip=(.03, -.16, .12), hipR=(.35, .12, 0), chestR=(.60, .34, 0), headR=(.05, .15, 0), hal=((-.05, 1.16, .46), (.15, .30, .94), (.1, -1., 0)), rg=-.02, lg=-.44, footR=((-.10, .03, -.34), -.5, .3), footL=((.07, 0, .30), .15, 0))
SPIN = dict(GUARD, hip=(0, -.14, 0), hipR=(0, .10, 0), chestR=(.10, .22, 0), headR=(.35, .05, 0), hal=((.05, 1.14, .46), (.96, .02, .12), (.0, 0, 1.)), rg=-.10, lg=.24, footL=((.16, 0, .06), .4, 0), footR=((-.16, 0, -.04), -.4, 0))
RAISE = dict(GUARD, hip=(0, .0, .03), hipR=(-.05, -.05, 0), chestR=(-.10, -.20, 0), headR=(.0, -.30, 0), hal=((-.36, 1.98, .16), (.10, 1., .10), (.4, 0, 1.)), rg=-.05, lg=0., freeL=(.62, 1.72, .22), poleL=(.8, -.8, -.2), poleR=(-.9, -.4, .1))
DOWN = dict(GUARD, lg=.24, freeL=(.34, 1.20, .34))
def idle(t): b = np.sin(t * pi); return dict(GUARD, hip=(0, -.05 + .012 * b, 0), chestR=(-.38 + .02 * np.sin(t * pi + 1), .10 - .025 * b, 0), headR=(.02 + .05 * np.sin(t * pi - .7), .06 + .02 * b, 0), plume=(.05 * np.sin(t * pi - 1), .04 * np.sin(t * pi)))
def attack(t): k = keys(t, [(0, WIND), (.13, HIT, 1.6), (.22, HIT), (.42, GUARD)]); k['plume'] = (.35 * np.exp(-((t - .17) / .07) ** 2) - .2 * np.exp(-((t - .06) / .05) ** 2), 0); return k
def spin(t): k = dict(SPIN); k['root'] = -2 * pi * (t / .42) - pi / 2; k['plume'] = (-.35, -.25); return k
def charge(t): return run(t / .44 * 2 * pi, LANCE, step=.56, lift=.34, bob=.05, tw=.14, low=.05)
def cry(t): k = keys(t, [(0, DOWN), (.12, dict(DOWN, hip=(0, -.16, 0))), (.32, RAISE), (1.1, RAISE)]); k['chestR'] = (k['chestR'][0], k['chestR'][1] + .02 * np.sin(t * 30) * (t > .3), 0); k['plume'] = (.25 * np.exp(-((t - .33) / .08) ** 2), 0); return k
def stun(t): a = t / 1.2 * 2 * pi; return dict(GUARD, hip=(.05 * np.cos(a), -.17, 0), hipR=(-.2, .10, .05 * np.cos(a)), chestR=(-.3 + .10 * np.sin(a), .42, .12 * np.cos(a)), headR=(.25 * np.sin(a), .62, .22 * np.cos(a)), hal=((-.33, .96, .27), (.35, .92, .20), (.3, 0, 1.)), plume=(.12 * np.sin(a), .1 * np.cos(a)))
CLIPS = dict(idle=(2., 20, idle), walk=(.62, 30, lambda t: run(t / .62 * 2 * pi, CARRY)), attack=(.42, 40, attack), ability_q=(.42, 40, spin), ability_e=(.44, 30, charge), ability_r=(1.1, 30, cry), stun=(1.2, 20, stun))

# ---------------------------------------------------------------- the file
def write(d, path):
    R = d['R']; rig = Rig(d); B = d['bones']; par = [rig.id[b[1]] if b[1] else -1 for b in B]; buf = bytearray(); views, acc = [], []
    def put(a, ct, ty, mm=False, tgt=None):
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': tgt} if tgt else {}))); buf.extend(a.tobytes())
        acc.append(dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty, **(dict(min=np.atleast_1d(a.min(0)).tolist(), max=np.atleast_1d(a.max(0)).tolist()) if mm else {}))); return len(acc) - 1
    f4 = np.float32; nodes = [dict(name=b[0].replace('.', '_'), translation=[float(v) for v in b[2] - (B[par[i]][2] if par[i] >= 0 else 0)]) for i, b in enumerate(B)]
    for i, p in enumerate(par):
        if p >= 0: nodes[p].setdefault('children', []).append(i)
    ib = np.stack([np.eye(4)] * len(B)).astype(f4); ib[:, 3, :3] = -np.stack([b[2] for b in B]); ibm = put(ib.reshape(-1, 16), 5126, 'MAT4'); meshes = []
    for g, name in ((0, 'Augustine'), (1, 'Weapon')):
        I = R['I'][(R['group'][R['I']] == g).all(1)]; u, inv = np.unique(I, return_inverse=True); W = R['W'][u]; ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w[w < .01] = 0; w /= w.sum(1, keepdims=True); ix[w == 0] = 0
        at = dict(POSITION=put(R['P'][u].astype(f4), 5126, 'VEC3', True, 34962), NORMAL=put(R['N'][u].astype(f4), 5126, 'VEC3', tgt=34962), TEXCOORD_0=put(np.stack([R['uv'][u, 0], 1 - R['uv'][u, 1]], 1).astype(f4), 5126, 'VEC2', tgt=34962), JOINTS_0=put(ix.astype(np.uint8), 5121, 'VEC4', tgt=34962), WEIGHTS_0=put(w.astype(f4), 5126, 'VEC4', tgt=34962))
        meshes.append(dict(name=name, primitives=[dict(attributes=at, indices=put(inv.reshape(-1).astype(np.uint32), 5125, 'SCALAR', tgt=34963), material=0)])); nodes.append(dict(name=name, mesh=g, skin=0))
    anims = []
    for n, (T, fps, fn) in CLIPS.items():
        m = int(round(T * fps)) + 1; ts = np.linspace(0, T, m); Q = np.zeros((len(B), m, 4)); X = np.zeros((len(B), m, 3))
        for j, t in enumerate(ts):
            r, x = rig.solve(fn(t))
            for i, b in enumerate(B):
                p = B[par[i]][0] if par[i] >= 0 else None; Q[i, j] = Ro.from_matrix(r[p].T @ r[b[0]] if p else r[b[0]]).as_quat(); X[i, j] = r[p].T @ (x[b[0]] - x[p]) if p else x[b[0]]
        for j in range(1, m): f = (Q[:, j] * Q[:, j - 1]).sum(1) < 0; Q[f, j] *= -1
        ti = put(ts.astype(f4), 5126, 'SCALAR', True); sm, chn = [], []
        for i, b in enumerate(B):
            sm.append(dict(input=ti, output=put(Q[i].astype(f4), 5126, 'VEC4'))); chn.append(dict(sampler=len(sm) - 1, target=dict(node=i, path='rotation')))
            if b[0] in ('Hips', 'Halberd'): sm.append(dict(input=ti, output=put(X[i].astype(f4), 5126, 'VEC3'))); chn.append(dict(sampler=len(sm) - 1, target=dict(node=i, path='translation')))
        anims.append(dict(name=n, samplers=sm, channels=chn))
    o = io.BytesIO(); d['img'].save(o, 'JPEG', quality=93, subsampling=0); im = np.frombuffer(o.getvalue(), np.uint8)
    while len(buf) % 4: buf.append(0)
    views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(im))); buf.extend(im.tobytes())
    while len(buf) % 4: buf.append(0)
    G = dict(asset=dict(version='2.0', generator='Pike and Silver sculpt'), scene=0, scenes=[dict(nodes=[0, len(B), len(B) + 1])], nodes=nodes, meshes=meshes, skins=[dict(joints=list(range(len(B))), inverseBindMatrices=ibm, skeleton=0)], animations=anims,
             materials=[dict(name='painted' if d['style'] == 'dota' else 'painted_light', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.97))], textures=[dict(source=0, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9987)], images=[dict(bufferView=len(views) - 1, mimeType='image/jpeg')], buffers=[dict(byteLength=len(buf))], bufferViews=views, accessors=acc)
    js = json.dumps(G, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + buf); print(path, len(R['I']), 'triangles', (28 + len(js) + len(buf)) // 1024, 'KB')
if __name__ == '__main__': write(pickle.load(open(sys.argv[1], 'rb')), sys.argv[2])
