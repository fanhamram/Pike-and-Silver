"""How something built of pieces comes down. A piece is one bone or several that stay together, with everything modelled on them. It lets go at a time of its own, drops, tumbles,
strikes what still stands and comes to lie still. Worked out once while the clip is baked, so the game only plays it back."""
from clay import *
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Ro
G = 9.5; STEP = 1 / 240

class Fall:
    def __init__(s, pose, plan, solid, T):
        """pose: how it stands before, as for any clip. plan: (bones, when they let go, how fast they set off, how fast they turn), what hangs from a bone goes with it.
        solid: boxes that pieces land on, each (its middle, half its size); the ground is at 0. T: how long the clip is"""
        s.pose, s.plan, s.solid, s.T, s.done = pose, plan, [(A(c, float), A(h, float)) for c, h in solid], T, None
    def place(s, rig, R, X, t):
        if s.done is None: s.done = [s.run(rig, *p) for p in s.taken(rig)]
        for ids, t0, c0, path, R0, X0 in s.done:
            if t < t0: continue
            i = min(int(round((t - t0) / STEP)), len(path) - 1); c, q = path[i]; M = Ro.from_quat(q).as_matrix()
            for n in ids: R[n] = M @ R0[n]; X[n] = M @ (X0[n] - c0) + c
    def taken(s, rig):
        "every bone goes with the nearest one above it that is named"
        up = {n: p for n, p, _ in rig.B}; own = {n: i for i, p in enumerate(s.plan) for n in p[0]}; out = [[] for _ in s.plan]
        for n in up:
            m = n
            while m is not None and m not in own: m = up[m]
            if m is not None: out[own[m]].append(n)
        return [(ids, *p[1:]) for ids, p in zip(out, s.plan)]
    def run(s, rig, ids, t0, v, w):
        R0, X0 = rig.solve(s.pose(t0)); P, W = rig.d['R']['P'], rig.d['R']['W']; o = []
        for n in ids: m = W[:, rig.id[n]] > .5; o.append((P[m] - rig.J[n]) @ R0[n].T + X0[n])
        Q = np.concatenate(o); H = Q[ConvexHull(Q).vertices]; c0 = (H.min(0) + H.max(0)) / 2 * .4 + Q.mean(0) * .6; q = H - c0; z = Q - c0; C = np.cov(z.T) + np.eye(3) * 1e-3; I = np.linalg.inv(np.eye(3) * np.trace(C) - C)   # as if its weight were spread over its surface
        c, v, w = c0.copy(), A(v, float), A(w, float); M = np.eye(3); path = []
        for k in range(int((s.T - t0) / STEP) + 2):
            path.append((c.copy(), Ro.from_matrix(M).as_quat())); v = v - [0, G * STEP, 0]; c = c + v * STEP; M = Ro.from_rotvec(w * STEP).as_matrix() @ M; r = q @ M.T; p = r + c; hits = [(i, -p[i, 1], A([0, 1., 0])) for i in np.nonzero(p[:, 1] < 0)[0]]
            for b, h in s.solid:
                e = np.abs(p - b) - h
                for i in np.nonzero((e < 0).all(1))[0]: a = int(np.argmax(e[i] + [0, .05, 0])); n = np.zeros(3); n[a] = np.sign(p[i, a] - b[a]) if a != 1 else 1.; hits.append((i, -e[i, a] if a != 1 else b[1] + h[1] - p[i, 1], n))
            if not hits: continue
            hits = sorted(hits, key=lambda x: -x[1])[:6]; Iw = M @ I @ M.T; hard = np.linalg.norm(v) > .6
            for _ in range(4):
                for i, d, n in hits:
                    a = r[i]; u = v + np.cross(w, a); un = u @ n
                    if un > 0: continue
                    j = -(1 + (.18 if hard else 0)) * un / (1 + n @ np.cross(Iw @ np.cross(a, n), a)); f = u - n * un; l = np.linalg.norm(f); J = n * j
                    if l > 1e-6: f = f / l; J = J - f * min(.55 * j, l / (1 + f @ np.cross(Iw @ np.cross(a, f), a)))
                    v = v + J; w = w + Iw @ np.cross(a, J)
            d, n = hits[0][1:]; c = c + n * min(d * .25, .02); w = w * .985; v = v * .995
            if np.linalg.norm(v) < .12 and np.linalg.norm(w) < .25: v = v * .9; w = w * .9
        return ids, t0, c0, path, R0, X0
