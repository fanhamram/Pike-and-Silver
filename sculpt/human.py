"""How real people move, for heroes who are people. human.json holds a few movements measured from the motion capture database of
Carnegie Mellon University (mocap.cs.cmu.edu, free for any use), boiled down to what a pose here is made of: turns of the hips, chest and head,
and where the feet and hands are, in shares of the person's own leg and arm.
To measure them again from a copy of the database in BVH files: python human.py folder_of_bvh_files"""
import sys, os, json, glob
import numpy as np
from scipy.spatial.transform import Rotation as Ro
pi = np.pi; HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'human.json')
# loops: a file, the seconds of it to look at, and the least that two steps can take. acts: a file, from when to when
LOOPS = dict(run=('09_01', 0, 9, .6), swagger=('91_33', 4., 8.5, .9), heavy=('17_08', 2, 9, 1.), undead=('104_03', 2, 9, 1.))
ACTS = dict(chop=('79_01', .25, 1.9), aim=('79_96', 1.2, 2.5), stand=('82_08', .2, 2.6))
PARTS = ('hipR', 'chestR', 'headR', 'hip', 'footL', 'footR', 'feetL', 'feetR', 'handL', 'handR', 'elbowL', 'elbowR')

def bvh(path):
    L = open(path).read().split('\n'); J, st, i = [], [], 0
    while not L[i].startswith('MOTION'):
        w = L[i].split()
        if w and w[0] in ('ROOT', 'JOINT'): J.append(dict(n=w[1], p=st[-1] if st else -1)); cur = len(J) - 1
        elif w and w[0] == 'End': cur = -2
        elif w and w[0] == '{': st.append(cur)
        elif w and w[0] == '}': st.pop()
        elif w and w[0] == 'OFFSET' and cur >= 0: J[cur]['o'] = np.array(w[1:], float)
        elif w and w[0] == 'CHANNELS': J[cur]['ch'] = w[2:]
        i += 1
    dt = float(L[i + 2].split()[-1]); X = np.array([l.split() for l in L[i + 3:] if l.strip()], float)[1:]; c = 0; P, R = {}, {}; o = {}
    for j in J:
        v = X[:, c:c + len(j['ch'])]; c += len(j['ch']); rc = [a for a, ch in enumerate(j['ch']) if 'rot' in ch]; r = Ro.from_euler(''.join(j['ch'][a][0] for a in rc), v[:, rc], degrees=True).as_matrix(); o[j['n']] = j['o']
        if j['p'] < 0: P[j['n']] = v[:, [j['ch'].index(a + 'position') for a in 'XYZ']]; R[j['n']] = r
        else: q = J[j['p']]['n']; P[j['n']] = P[q] + R[q] @ j['o']; R[j['n']] = R[q] @ r
    return P, R, o, dt
def parts(P, R, o, head):
    "head: which way they face, in radians. Everything is turned to face +Z, as the heroes do"
    n = np.linalg.norm; leg = n(o['LeftLeg']) + n(o['LeftFoot']); arm = n(o['LeftForeArm']) + n(o['LeftHand']); H = Ro.from_euler('Y', -np.asarray(head)[:, None]).as_matrix(); t = lambda v: np.einsum('...ab,...b->...a', H, v); e = lambda m: (lambda v: v - 2 * pi * np.round(v.mean(0) / 2 / pi))(np.unwrap(Ro.from_matrix(H @ m).as_euler('YXZ'), axis=0))
    low = min(np.percentile(P[s + 'Foot'][:, 1], 3) for s in ('Left', 'Right')); out = dict(hipR=e(R['Hips']), chestR=e(R['Spine1']), headR=e(R['Head'])); mid = P['Hips']; out['hip'] = np.stack([0 * mid[:, 1], (mid[:, 1] - low) / leg, 0 * mid[:, 1]], 1)
    for s, S in (('L', 'Left'), ('R', 'Right')):
        f = t(P[S + 'Foot'] - mid) / leg; f[:, 1] = (P[S + 'Foot'][:, 1] - low) / leg; out['foot' + s] = f; d = t(R[S + 'Foot'] @ o[S + 'ToeBase']); r = o[S + 'ToeBase']; out['feet' + s] = np.stack([np.arctan2(d[:, 0], np.hypot(d[:, 1], d[:, 2])), np.unwrap(np.arctan2(-d[:, 1], d[:, 2])) - np.arctan2(-r[1], r[2]), 0 * d[:, 0]], 1); C = np.swapaxes(R['Spine1'], 1, 2)
        for a, b in (('hand', 'Hand'), ('elbow', 'ForeArm')): out[a + s] = np.einsum('nab,nb->na', C, P[S + b] - P[S + 'Arm']) / arm
    return out, leg
def going(P, dt):
    v = np.gradient(P['Hips'][:, [0, 2]], dt, axis=0); k = int(.5 / dt); v = np.stack([np.convolve(np.pad(v[:, i], k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in (0, 1)], 1); return np.unwrap(np.arctan2(v[:, 0], v[:, 1])), np.linalg.norm(v, axis=1)
def loop(path, a, b, least, K=6):
    P, R, o, dt = bvh(path); hd, sp = going(P, dt); q, leg = parts(P, R, o, hd); i = slice(int(a / dt), min(int(b / dt), len(hd))); s = (q['footL'][:, 2] - q['footR'][:, 2])[i]; ts = np.arange(len(s)) * dt; best = None
    for T in np.arange(least, 1.9, .005):   # the length of two steps that fits best
        if T * 1.25 > ts[-1]: break
        M = design(ts / T * 2 * pi, 2); c, *_ = np.linalg.lstsq(M, s, rcond=None); r = ((M @ c - s) ** 2).mean() * (1 + .15 * T)
        if best is None or r < best[0]: best = (r, T)
    T = best[1]; M = design(ts / T * 2 * pi, K); w = np.linalg.lstsq(M, s, rcond=None)[0]; zero = np.arctan2(w[2], w[1]); M = design(ts / T * 2 * pi - zero, K); reg = np.diag([0] + [.02 * k * k for k in range(1, K + 1) for _ in (0, 1)]); C = {}   # starts with the left foot furthest forward
    for n, v in q.items(): C[n] = np.linalg.solve(M.T @ M + reg, M.T @ v[i]).T.round(4).tolist()
    return dict(T=round(float(T), 3), pace=round(float(sp[i].mean() / leg), 3), parts=C)
def design(ph, K): return np.stack([np.ones_like(ph)] + [f(k * ph) for k in range(1, K + 1) for f in (np.cos, np.sin)], -1)
def act(path, a, b, fps=30):
    P, R, o, dt = bvh(path); l = P['LeftUpLeg'] - P['RightUpLeg']; i0 = int(a / dt); q, leg = parts(P, R, o, np.full(len(l), np.arctan2(-l[i0, 2], l[i0, 0]))); ix = np.arange(a / dt, min(b / dt, len(l) - 1), 1 / fps / dt).astype(int); return dict(T=round(b - a, 3), parts={n: v[ix].round(4).tolist() for n, v in q.items()})

ALL = json.load(open(HERE)) if os.path.exists(HERE) else {}
def at(name, u):
    "the measured parts of a movement, u of the way through it, from 0 to 1"
    d = ALL[name]
    if 'pace' in d: m = design(np.array(u * 2 * pi), 6); return {n: np.array(c) @ m for n, c in d['parts'].items()}
    return {n: np.array([np.interp(u * (len(v) - 1), np.arange(len(v)), c) for c in np.array(v).T]) for n, v in d['parts'].items()}
def still(name):
    "where each part is on average, so that only the movement round it can be used"
    d = ALL[name]; return {n: np.array(c)[:, 0] if 'pace' in d else np.array(c).mean(0) for n, c in d['parts'].items()}
class Body:
    "puts measured parts on a hero of this build. S: the hero's proportions"
    def __init__(s, S):
        from common import joints
        s.J = J = joints(S); n = np.linalg.norm; s.up = J['hips'][1] - .98; s.leg = n(J['knee'] - J['thigh']) + n(J['ankle'] - J['knee']); s.arm = n(J['elbow'] - J['shoulder']) + n(J['wrist'] - J['elbow'])
    def legs(s, p, wide=1., ahead=0., lift=1., low=0.):
        "hips and feet. wide: how far apart the feet are. ahead: how much further forward they come down. lift: how high they swing up behind"
        o = dict(hip=(0, (p['hip'][1] - 1.12) * s.leg - .03 - low, 0), hipR=tuple(p['hipR']))
        for k, x in (('L', 1), ('R', -1)): f = p['foot' + k] * s.leg; o['foot' + k] = ((f[0] * wide - s.J['ankle'][0] * x, max(f[1], 0) * lift, f[2] + ahead * s.leg - s.J['ankle'][2]), .10 * x, float(np.clip(p['feet' + k][1], -.5, 1.9)))
        return o
    def hand(s, p, k, out=(0, 0, 0)):
        "one free arm. out: how much further off the hand is held, in shares of the arm"
        x = 1 if k == 'L' else -1; h = p['hand' + k] + np.array(out) * [x, 1, 1]; e = p['elbow' + k] - p['hand' + k] * .5; c = s.J['shoulder'] * [x, 1, 1]; return {'free' + k: tuple(c + h * s.arm * 1.06 - [0, s.up, 0]), 'pole' + k: tuple(e + [.15 * x, 0, -.1])}
    def time(s, name, v):
        "how long two steps must take for the feet to keep hold of the ground at v metres a second"
        return ALL[name]['pace'] * ALL[name]['T'] * s.leg / v
def warp(t, ks):
    "ks: (when in the clip, how far through the measured movement)"
    return float(np.interp(t, *zip(*ks)))
if __name__ == '__main__':
    f = {os.path.basename(p)[:-4]: p for p in glob.glob(sys.argv[1] + '/**/*.bvh', recursive=True)}; d = {n: loop(f[p], *q) for n, (p, *q) in LOOPS.items()}; d.update({n: act(f[p], a, b) for n, (p, a, b) in ACTS.items()}); json.dump(d, open(HERE, 'w'), separators=(',', ':'))
    for n, v in d.items(): print(n, v['T'], v.get('pace', ''), {k: [round(float(x), 2) for x in (np.array(c)[:, 0] if 'pace' in v else c[0])] for k, c in v['parts'].items()})
