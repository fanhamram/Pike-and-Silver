"""MacCrimmon's animations. Whatever he does he plays: both hands stay on the chanter and the blowpipe stays in his mouth, unless somebody knocks him silly or kills him. Standing, he plays something slow and taps his foot to it.
He runs as the pipers of a regiment did, straight up, so that the tune does not shake. The third hand does all the fighting, and when there is nothing to fight it beats time with the sword.
The pipes are modelled beside him (ASIDE in piper.py). Here they are put under his arm, and the blowpipe is pointed at his mouth wherever his head goes (pipes). The kilt is pushed aside by whichever leg wants to go that way (drape)."""
from rig import *
from piper import S, own, palm, ASIDE, BAG, STOCK, SOLE, BLOW, LIPS, UP, HOLD, TOPK, WAIST
from common import joints, kit
import human
MAN = human.Body(S); SCALE = 79.5; PACE = 330 / SCALE   # the size he is drawn at, and the metres a second he runs: his speed in the game over that
J = joints(S); BONES = kit(S, own).bones; PLACE = {b[0]: A(b[2], float) for b in BONES}
def _grips():
    G = {}
    for s, x in (('L', 1), ('R', -1)): W, R_ = palm(J, x); G[s] = (W + R_[:, 0] * HOLD * S['hand'], R_[:, 0], R_[:, 1], R_[:, 2])
    return G
GRIPS = _grips(); RIG = Rig(dict(bones=BONES, grips=GRIPS)); MID = BAG[14]
MOUTH = LIPS - A([.004, 0, .010])
def euler(R): return tuple(Ro.from_matrix(R).as_euler('YXZ'))
def between(a, b):
    "the turn that takes direction a to direction b"
    a, b = nrm(A(a)), nrm(A(b)); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-6 else Ro.from_rotvec(v / s * np.arctan2(s, a @ b)).as_matrix()
def chest(k):
    "where his chest is in a pose, and how it is turned"
    R = turn(*k['hipR']); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return J['hips'] + A(k['hip'], float) + R @ (J['spine'] - J['hips']) + mid @ (J['chest'] - J['spine']), c
def mouth(k):
    "where his mouth is, seen from his chest"
    c, h = turn(*k['chestR']), turn(*k['headR']); n = Ro.from_matrix(np.stack([c, h])).mean().as_matrix(); return J['chest'] + (J['neck'] - J['chest']) + c.T @ (n @ (J['head'] - J['neck']) + h @ (MOUTH - J['head']))
# ---------------------------------------------------------------- the pipes
TUNE = ((0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 1, 1), (0, 0, 0, 1, 1, 0, 1), (0, 0, 1, 1, 0, 0, 1), (0, 1, 1, 0, 0, 0, 1), (1, 0, 1, 0, 0, 0, 1), (0, 0, 0, 0, 1, 1, 1), (0, 0, 0, 0, 1, 0, 1))   # which fingers are up for a note: three of the left hand, then four of the right
SLOW, FAST = (0, 3, 2, 4, 5, 4, 1, 2), (4, 1, 3, 1, 5, 2, 4, 0, 3, 1, 5, 1)
def fingers(k, t, rate, notes):
    "his fingers play, rate notes a second"
    n = t * rate; i = int(np.floor(n + 1e-6)); u = sst(0, .35, n - i); a, b = TUNE[notes[(i - 1) % len(notes)]], TUNE[notes[i % len(notes)]]; up = A(a) * (1 - u) + A(b) * u
    for s, x in (('L', 1), ('R', -1)):
        _, a_, g, p = GRIPS[s]
        for j in range(4): w = (up[j] if j < 3 else .8) if s == 'L' else up[3 + j]; k['Fing%s%d' % (s, j)] = tuple(Ro.from_rotvec(np.cross(a_, -p) * .52 * w).as_euler('YXZ'))
def pipes(k):
    "puts the pipes under his arm, both hands on them and the blowpipe in his mouth. bag: how far off its place the bag is, and its turn. chant: the turn of the chanter. squeeze: how hard his elbow presses. breath: how far his cheeks are blown out. lips: 1 while the blowpipe is in his mouth"
    k = dict(k); off, r = k.get('bag', ((0, 0, 0), (0, 0, 0))); Rp = turn(*r); at = lambda q: MID + A(off, float) + Rp @ (q - MID); k['Pipes'] = tuple(r); sh = dict(Pipes=tuple(A(off, float) - ASIDE)); ch = turn(*k.get('chant', (0, 0, 0))); k['Chanter'] = k.get('chant', (0, 0, 0)); d = SOLE - STOCK
    for s, x in (('L', 1), ('R', -1)):
        if k.get('grip' + s, 1) and 'hand' + s not in k: q = (.088 + .045 if s == 'L' else .262) / np.linalg.norm(d); k['free' + s] = tuple(at(STOCK + ch @ (d * q)) - [0, UP, 0]); k['ax' + s] = tuple(Rp @ ch @ -nrm(d))
    L = np.linalg.norm(LIPS - BLOW); u0 = LIPS - BLOW; B = BLOW; m = Rp.T @ (mouth(k) - MID - A(off, float)) + MID; lip = k.get('lips', 1.); rest = Ro.from_rotvec([.10, 0, -.42]).as_matrix() @ u0; w = lerp(tuple(nrm(rest)), tuple(nrm(m - B)), lip); far = np.linalg.norm(m - B) - L; k['Blow'] = euler(between(u0, w)); sh['Blow'] = tuple(nrm(A(w)) * np.clip(far, -.05, .05) * lip)
    q = k.get('squeeze', 0.); sh['Squeeze'] = (-.030 * q, 0, -.004 * q); b = k.get('breath', 0.); sh['PuffL'] = (.010 * b, 0, .005 * b); sh['PuffR'] = (-.010 * b, 0, .005 * b); k['shift'] = sh; return k
# ---------------------------------------------------------------- the third hand
def fit(k):
    "k: a pose in the figure's own space, in metres, with the ground at 0. sword: where its grip is, which way the blade points, and which way the fingers do"
    k = pipes(k); X, c = chest(k); on = lambda v: tuple(c.T @ (A(v, float) - X) + J['chest'] - [0, UP, 0]); p, d, u = k['sword']; k['hal'] = (on(p), tuple(c.T @ nrm(A(d, float))), tuple(c.T @ A(u, float))); k['rg'] = k['lg'] = 0.
    for s in 'LR':
        if 'hand' + s in k: p, a = k.pop('hand' + s); k['free' + s] = on(p); k['ax' + s] = tuple(c.T @ nrm(A(a, float)))
    return k
# ---------------------------------------------------------------- what hangs on him
DIR = [A([np.sin(i * 2 * pi / TOPK), 0, np.cos(i * 2 * pi / TOPK)]) for i in range(TOPK)]
def out(i, a): "a panel of the kilt swung out by a"; d = DIR[i]; return tuple(Ro.from_rotvec(A([-d[2], 0, d[0]]) * a).as_euler('YXZ'))
NEAR = np.linspace(0, 2 * pi, 32, endpoint=False); DEEP = np.linspace(.13, .47, 7); BONE = np.stack([PLACE['Kilt%d' % i] for i in range(TOPK)])
CLOTH = np.stack([np.stack([np.sin(a) * r, 0 * r + BONE[0][1] - DEEP, np.cos(a) * r * .86], 1) for a in NEAR for r in [.212 + .225 * DEEP]]).reshape(-1, 3)   # places all over the kilt, and which two bones carry each
SHARE = np.repeat(np.stack([np.clip(1 - np.abs((NEAR - i * 2 * pi / TOPK + pi) % (2 * pi) - pi) / (2 * pi / TOPK), 0, 1) for i in range(TOPK)], 1), len(DEEP), 0); AXIS = np.stack([[-d[2], 0, d[0]] for d in DIR]); LEVER = np.tile(DEEP, len(NEAR)); OUTW = nrm(CLOTH * [1, 0, 1])
def cleared(G, legs, hang=None):
    "swings the panels further out until no leg comes through them"
    C, Ra = [], []
    for T, Kn, An in legs: u = np.linspace(.15, 1, 12)[:, None]; v = np.linspace(.08, .8, 8)[:, None]; C += [T + (Kn - T) * u, Kn + (An - Kn) * v]; Ra += [.108 - .030 * u[:, 0], .086 - .006 * v[:, 0]]
    C, Ra = np.concatenate(C), np.concatenate(Ra); G = A(G, float)
    for _ in range(14):
        M = Ro.from_rotvec(AXIS * G[:, None]).as_matrix(); Q = sum(SHARE[:, i, None] * ((CLOTH - BONE[i]) @ M[i].T + BONE[i]) for i in range(TOPK)); d = nrm(Q * [1, 0, 1]); s = d @ C.T; e2 = (C * C).sum(1) - C[:, 1] ** 2 - s * s + (Q[:, 1, None] - C[:, 1]) ** 2; need = np.where((e2 < Ra ** 2) & (s > 0), s + np.sqrt(np.clip(Ra ** 2 - e2, 0, None)) + .020, 0).max(1); short = np.clip(need - (Q * d).sum(1), 0, .25) / LEVER
        if short.max() < .01: break
        G = np.minimum(G + (SHARE ** .5 * (short * .8)[:, None]).max(0), 1.5)
    return G
def drape(k, wind=0., sway=0., swirl=0., bounce=0., fly=0.):
    "wind: how far the air of his going blows everything back. sway: to his left. swirl: how far the kilt flies out all round, in a turn. bounce: what is on his belt. fly: the end of the plaid lifts by so much."
    f = fit(k); R, X = RIG.solve(dict(f, root=0)); H = R['Hips']; legs = [[H.T @ (X[q + '.' + s] - X['Hips']) + J['hips'] for q in ('Thigh', 'Shin', 'Foot')] for s in 'LR']; lean = H.T @ A([0, -1., 0])
    hang = [float(np.arctan2(lean @ d, -lean[1])) - wind * d[2] + sway * d[0] + swirl for d in DIR]; G = cleared([h if h > 0 else max(h, -.04) for h in hang], legs); G = cleared([max(G[i], .5 * max(G[i - 1], G[(i + 1) % TOPK]) - .05) for i in range(TOPK)], legs)   # the cloth beside a panel that is pushed comes along with it
    for i in range(TOPK): f['Kilt%d' % i] = out(i, G[i])
    a = .55 * G[0] + .45 * G[7]; dp = nrm(DIR[0] + .9 * DIR[7]); f['Pouch'] = tuple(Ro.from_rotvec(A([-dp[2], 0, dp[0]]) * (a + .5 * abs(bounce)) + A([0, 0, .5 * sway + .3 * bounce])).as_euler('YXZ')); a = .6 * G[6] + .4 * G[7]; dp = nrm(DIR[6] + .7 * DIR[7]); f['Dirk'] = tuple(Ro.from_rotvec(A([-dp[2], 0, dp[0]]) * (a + .12 * abs(bounce))).as_euler('YXZ'))
    c = k['chestR']; back = max(G[4], .8 * G[3], .8 * G[5]); f['Fly'] = (0, max(-.8 * c[1], -.12) + .55 * wind + .5 * fly, .5 * sway - .6 * c[2]); f['FlyT'] = (0, .55 * back + .5 * wind + .5 * fly, .5 * sway); w = turn(*c).T @ A([0, -1., 0]); f['Feather'] = (0, -.25 * wind, .12 * sway); f['Ribbon'] = (.6 * sway, -.8 * c[1] + 1.0 * wind + .6 * fly, -.8 * c[2] + .8 * sway); f['RibbonT'] = (0, .5 * wind + .5 * fly, .9 * sway + .3 * bounce); f['Drones'] = (0, .012 * bounce, .010 * bounce); return f
# ---------------------------------------------------------------- poses
def pose(**k): return dict(dict(hip=(0, 0, 0), hipR=(0, 0, 0), chestR=(0, 0, 0), headR=(0, 0, 0), bag=((0, 0, 0), (0, 0, 0)), chant=(0, 0, 0), squeeze=0., breath=.5, lips=1., poleL=(1., -.45, -.25), poleR=(-1., -.55, -.25), sword=((-.66, 1.30, .22), (.10, 1., .12), (.85, -.05, .55))), **k)
STAND = pose(hip=(-.020, -.012, 0), hipR=(-.06, -.03, -.03), chestR=(-.05, -.05, .02), headR=(.10, .04, -.02), footL=((.02, 0, .10), .38, 0), footR=((-.03, 0, -.03), -.35, 0))
READY = pose(hip=(0, -.060, .0), hipR=(-.30, .02, 0), chestR=(-.16, .04, 0), headR=(.10, .05, -.02), footL=((.02, 0, .17), .25, 0), footR=((-.06, 0, -.17), -.65, 0), sword=((-.62, 1.34, .36), (.18, .80, .62), (.80, -.40, .40)), breath=.8)
def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def float_(k, at=(0, 0, 0), d=(0, 0, 0), u=(0, 0, 0)): k['sword'] = tuple(tuple(A(a) + b) for a, b in zip(k['sword'], (at, d, u)))

def idle(t):   # a slow air. His foot keeps the time, his elbow the wind, and the sword goes along with it like the stick of a bandmaster
    T = 8.; w = t / T * 2 * pi; b = np.sin(w * 2); beat = (t % 1.); tap = np.sin(pi * np.clip(beat / .42, 0, 1)) ** 2; k = dict(STAND); add(k, 'hip', .012 * np.sin(w), .004 * b, 0); add(k, 'chestR', .03 * np.sin(w), .018 * b - .010, .022 * np.sin(w)); look = go(t, (4.6, .7, 1.), (6.7, .7, -1.)); add(k, 'headR', .05 * np.sin(w + .5) - .30 * look, .022 * np.cos(2 * pi * t) + .02 * look, .03 * np.sin(w + 1)); add(k, 'hipR', .02 * np.sin(w), 0, .012 * np.sin(w))
    p, yaw, pitch = k['footL']; k['footL'] = (p, yaw, -.28 * tap); k['squeeze'] = .5 - .5 * np.cos(w * 4); k['breath'] = .55 + .45 * np.cos(w * 4 + .6); s = np.sin(pi * t); c = np.cos(pi * t); turn_ = go(t, (4.9, .5, 1.), (6.2, .6, -1.)); float_(k, (.060 * s, .045 * abs(c) + .02 * b, .03 * c), (.30 * s - .5 * turn_, 0, .18 * c + .5 * turn_), (.1 * s, 0, 0)); fingers(k, t, 3., SLOW); return drape(k, .01 * b, .018 * np.sin(w), 0, .03 * s, .02 * b)
def ready(t):   # on the balls of his feet, and the tune gets faster
    w = t / 1.2 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(READY); add(k, 'hip', .012 * b, -.008 + .010 * c, 0); add(k, 'chestR', .03 * b, .012 * c, .02 * b); add(k, 'headR', -.02 * b, .02 * c, 0); k['squeeze'] = .5 + .5 * b; k['breath'] = .8 - .2 * b; float_(k, (.025 * b, .035 * c, .03 * b), (.10 * b, 0, .10 * c)); fingers(k, t, 10., FAST); return drape(k, .01 * c, .03 * b, 0, .06 * c, .02 * c)
RUN = MAN.time('run', PACE)
def soles(k, deep=.008):
    "lifts each foot until its toe and heel are no deeper in the ground than this"
    for s in 'LR':
        p, yaw, pitch = k['foot' + s]; a = J['ankle'][1]; M = turn(yaw, pitch); low = min((M @ A([0, y - a, z]))[1] for y, z in ((0, -.10), (0, .15), (.010, .24))) + a + p[1]; k['foot' + s] = ((p[0], p[1] + max(-deep - low, 0), p[2]), yaw, pitch)
def walk(t):   # his legs run and the rest of him sails along on top of them
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; s1, s2, c2 = np.sin(ph), np.sin(2 * ph + .6), np.cos(2 * ph); k = dict(STAND); k.update(MAN.legs(p, wide=1.2, ahead=.02, lift=.95, low=.05)); soles(k); h = k['hip']; k['hip'] = (.018 * np.sin(ph + .5), -.075 + .80 * (h[1] + .075), 0); h = k['hipR']; k['hipR'] = (1.0 * h[0], h[1] + .03, 1.2 * h[2]); q = p['chestR']
    k['chestR'] = (-.04 + .45 * q[0], .10 + .5 * (q[1] - .2), .6 * q[2]); k['headR'] = (.02 * s1, -.03 + .03 * c2, .02 * s1); k['squeeze'] = .5 + .4 * s1; k['breath'] = .8 - .2 * s1; y = k['hip'][1] + .075; k['sword'] = ((-.58 + .03 * s1, 1.26 + y * .5 + .03 * s2, -.02), (-.16, .62, -.66), (.80, .30, .45)); float_(k, (0, 0, 0), (.06 * s1, .05 * s2, .05 * c2)); fingers(k, t, 6 / RUN, FAST[:6]); return drape(k, .30 + .07 * np.sin(2 * ph + .8), .07 * s1, .04, .30 * np.sin(2 * ph + .4) + .10 * s1, .30 + .10 * np.sin(2 * ph))
LAND = .24
def attack(t):   # the hand draws back behind his shoulder and is gone at LAND: from there the game flies it at whoever is being hit, and lets it come back by itself
    back = dict(READY, hipR=(-.42, 0, 0), chestR=(-.44, -.06, .03), headR=(.06, .03, .02), hip=(0, -.065, -.03), sword=((-.62, 1.68, -.20), (-.25, .62, -.74), (.15, .76, .62))); let = dict(READY, hip=(.0, -.095, .055), hipR=(-.10, .05, 0), chestR=(.18, .12, -.03), headR=(.06, .12, -.03), sword=((-.30, 1.42, .82), (.10, .30, 1.), (.25, -.95, .30)), squeeze=1., breath=1.)
    home = dict(let, sword=((-.66, 1.62, .15), (-.1, 1., .1), (.85, -.05, .55))); k = keys(t, [(0, READY), (.13, back, .8), (LAND, let, 1.6), (.30, let), (.40, home), (.62, READY)]); fingers(k, t, 11.3, FAST); return drape(k, puff(t, .27, .12, .07), .03 * np.sin(t * 12), 0, puff(t, .26, .3, .06), puff(t, .28, .2, .08))
# ---------------------------------------------------------------- his tunes. The times have to match cast and the like in scripts/data.gd
WAIT = dict(READY, sword=((-.62, 1.52, .10), (-.05, 1., .10), (.85, -.05, .55)))
def skirl(t):   # a great breath, the pipes swung up, and at .30 his elbow comes down on the bag with everything he has
    up = dict(WAIT, hip=(0, -.020, -.07), hipR=(-.22, -.06, 0), chestR=(-.24, -.26, .04), headR=(.14, -.14, .02), breath=1.5, squeeze=-.9, chant=(0, -.20, 0), footL=((.02, .03, .17), .25, -.20)); blow = dict(WAIT, hip=(0, -.140, .09), hipR=(-.06, .10, 0), chestR=(.10, .30, -.03), headR=(.0, .10, -.02), breath=-.3, squeeze=1.5, chant=(0, -.55, 0), footL=((.02, 0, .32), .20, 0), footR=((-.06, .03, -.24), -.60, .28))
    k = keys(t, [(0, READY), (.18, up, .7), (.30, blow, 1.5), (.52, blow), (.80, READY)]); s = np.sin(t * 90) * sst(.28, .32, t) * sst(.56, .44, t); add(k, 'chestR', 0, .010 * s, 0); add(k, 'headR', .012 * s, 0, 0); fingers(k, max(t - .25, 0), 24., FAST); return drape(k, puff(t, .36, .22, .10), .02 * s, 0, puff(t, .33, .5, .07) + .3 * s, puff(t, .38, .5, .12))
def march(t):   # at attention, a knee lifted as high as it goes, and the foot stamped down on the beat at .25
    high = dict(WAIT, hip=(-.05, .012, 0), hipR=(-.04, -.03, -.05), chestR=(-.04, -.16, .03), headR=(.06, -.08, 0), footL=((.00, .27, .17), .10, .20), footR=((-.01, 0, .0), -.20, 0), breath=1.2, squeeze=-.5, sword=((-.58, 1.72, .20), (.05, 1., -.05), (.85, 0, .55))); stamp = dict(WAIT, hip=(0, -.085, .03), hipR=(-.06, .05, 0), chestR=(-.06, .06, 0), headR=(.06, .10, 0), footL=((.01, 0, .20), .12, 0), footR=((-.02, 0, -.09), -.25, 0), breath=.3, squeeze=1.2, sword=((-.58, 1.50, .30), (.05, .85, .55), (.85, -.35, .45)))
    tall = dict(stamp, hip=(0, -.006, .02), chestR=(-.05, -.14, 0), headR=(.08, -.10, 0), breath=1., squeeze=.3, sword=((-.56, 1.95, .10), (.0, 1., .0), (.85, 0, .55))); k = keys(t, [(0, READY), (.15, high, .7), (.25, stamp, 1.6), (.42, tall, .8), (.66, tall), (.90, READY)]); fingers(k, t, 12., SLOW); return drape(k, puff(t, .27, .08, .06), 0, puff(t, .27, .18, .05), puff(t, .28, .6, .06), puff(t, .29, .35, .08))
def reel(t):   # a hop and a whole turn on one foot, kilt flying, the other heel at his knee: the music goes at .15
    hop = dict(WAIT, hip=(0, .10, 0), hipR=(0, -.03, 0), chestR=(0, -.06, .04), headR=(0, .0, .04), footL=((-.02, .55, -.04), .55, .75), footR=((.10, .11, .0), -.35, .55), breath=1., squeeze=.8, sword=((-.60, 1.60, .05), (-.60, .75, .10), (.85, .30, .55))); dip = dict(READY, hip=(0, -.13, .0)); k = keys(t, [(0, READY), (.06, dip, .8), (.18, hop, .7), (.34, hop), (.48, dict(dip, hip=(0, -.10, 0)), 1.), (.72, READY)]); k['root'] = 2 * pi * sst(.05, .52, t); fingers(k, t, 16., FAST)
    return drape(k, 0, .05 * np.sin(t * 20) * sst(.7, .4, t), .75 * sst(.06, .22, t) * sst(.62, .36, t), .5 * np.sin(t * 24) * sst(.7, .3, t), .9 * sst(.08, .24, t) * sst(.66, .38, t))
def fairy(t):   # he draws in all the air there is, the ground lets go of him, and at .50 the tune is out
    draw = dict(WAIT, hip=(0, .06, -.05), hipR=(-.10, -.10, 0), chestR=(-.08, -.34, .0), headR=(.05, -.34, 0), footL=((.02, .10, .10), .25, .55), footR=((-.02, .12, -.10), -.30, .75), breath=1.6, squeeze=-1.2, chant=(0, -.25, 0), sword=((-.50, 2.05, -.05), (-.10, 1., -.10), (.85, .05, .55))); low = dict(draw, hip=(0, -.10, 0), footL=((.02, 0, .12), .25, 0), footR=((-.04, 0, -.12), -.50, 0), chestR=(-.08, .18, 0), headR=(.05, .20, 0), sword=((-.62, 1.15, .25), (.2, .8, .5), (.85, -.35, .45)))
    out_ = dict(draw, hip=(0, .17, .05), hipR=(-.05, .06, 0), chestR=(.0, .16, 0), headR=(.0, .02, 0), footL=((.04, .22, .16), .25, .50), footR=((-.06, .16, -.20), -.35, .95), breath=-.2, squeeze=1.6, chant=(0, -.50, 0), sword=((-.55, 2.10, .25), (.45, .80, .40), (.85, -.45, .5))); k = keys(t, [(0, READY), (.12, low, .8), (.40, draw, .8), (.50, out_, 1.4), (.85, dict(out_, hip=(0, .19, .03))), (1.08, dict(READY, hip=(0, -.11, 0)), 1.5), (1.30, READY)])
    s = np.sin(t * 70) * sst(.46, .52, t) * sst(.95, .8, t); add(k, 'headR', .010 * s, 0, 0); r = sst(.50, .90, t); a = 2 * pi * r; p, d, u = k['sword']; M = turn(a, 0, 0); k['sword'] = (tuple(M @ A(p)), tuple(M @ A(d)), tuple(M @ A(u))); fingers(k, t, 20., FAST); return drape(k, puff(t, .55, .10, .1), .05 * np.sin(t * 9), .22 * sst(.3, .5, t) * sst(1.1, .9, t) + puff(t, .53, .30, .07), .3 * s, .6 * sst(.3, .52, t) * sst(1.15, .9, t) + .08 * np.sin(t * 22) * sst(.4, .6, t) * sst(1.1, .9, t))
def stun(t):   # the pipe has gone out of his mouth and the bag out of breath
    a = t / 1.2 * 2 * pi; s, c = np.sin(a), np.cos(a); k = dict(STAND, hip=(.080 * c, -.13, .05 * s), hipR=(-.12, .06, .08 * c), chestR=(-.10 + .16 * s, .26, .16 * c), headR=(.36 * np.sin(a + .5), .30, .30 * np.cos(a + .5)), footL=((.06, 0, .15), .30, 0), footR=((-.07, 0, -.14), -.55, 0), lips=0., breath=-.3, squeeze=1.5, bag=((0, -.030, .0), (0, .05, -.06)), sword=((-.60 + .10 * c, 1.05 + .05 * s, .25), (.40 + .5 * c, -.35, .80), (.5, .6, .3)))
    fingers(k, 0, 1., (0,)); return drape(k, .03, .08 * c, 0, .15 * s, .03 * s)
def die(t):   # the drones run down, he goes on his knees, and bows over the pipes as if he were listening to the last of it. The sword stays upright in the ground
    reel_ = dict(STAND, hip=(0, -.05, -.10), hipR=(.05, -.12, .03), chestR=(.18, -.26, .06), headR=(.15, -.30, .10), footL=((.02, .02, .20), .2, -.2), footR=((-.05, 0, -.28), -.55, 0), lips=.0, sword=((-.55, 1.60, .20), (-.3, .8, .4), (.85, -.2, .5))); knee = dict(STAND, hip=(0, -.62, -.02), hipR=(0, .10, 0), chestR=(.02, .20, 0), headR=(.05, .15, .05), footL=((.0, .0, -.26), .15, 1.30), footR=((.0, .0, -.30), -.15, 1.30), lips=0., squeeze=1., breath=-.3, kneeL=(.25, -.1, 1.), kneeR=(-.25, -.1, 1.), sword=((-.50, 1.25, .55), (.0, -1., .0), (.85, 0, .5)))
    bow = dict(knee, hip=(0, -.715, -.12), hipR=(.02, .16, 0), chestR=(.10, .46, .04), headR=(.22, .80, .12), squeeze=1.6, bag=((0, -.02, .0), (0, .05, -.05)), sword=((-.46, .955, .58), (.03, -1., .02), (.85, 0, .5))); k = keys(t, [(0, STAND), (.12, reel_, .6), (.42, knee, 1.6), (.60, dict(knee, hip=(0, -.60, -.02))), (1.25, bow, 1.5), (3, bow)]); u = go(t, (.10, .2, 1.)); add(k, 'headR', 0, puff(t, .47, .20, .05), 0); fingers(k, min(t, .8), 5., SLOW); return drape(k, puff(t, .36, .10, .08), 0, puff(t, .36, .22, .07), puff(t, .45, .5, .06), puff(t, .40, .4, .08))
CLIPS = dict(idle=(8., 30, idle), ready=(1.2, 30, ready), walk=(RUN, 60, walk), attack=(.62, 60, attack), ability_q=(.80, 60, skirl), ability_w=(.90, 60, march), ability_e=(.72, 60, reel), ability_r=(1.30, 60, fairy), stun=(1.2, 30, stun), die=(1.6, 60, die))

# ---------------------------------------------------------------- the fairies, who have a simpler skeleton: each bone turns on the one before it
DANCE = 1.12
def dance(t):
    "a skip on one foot, then on the other. The free knee comes up, the arms wave over the head, and the wings never stop"
    ph = 2 * pi * t / DANCE; s, hop = np.sin(ph), np.abs(np.sin(ph + .25)); k = dict(hip=(.05 * s, -.06 + .17 * hop, 0), Hips=(.30 * s, .06, .10 * s), Spine=(-.12 * s, .05, -.10 * s), Chest=(-.16 * s, -.04, -.14 * s), Neck=(.05 * s, -.05, .06 * s), Head=(.08 * s, -.10 + .08 * np.cos(2 * ph), .14 * s), Hair=(.2 * s, -.25 * np.cos(2 * ph), -.25 * s))
    for n, x, a in (('L', 1, ph), ('R', -1, ph + pi)):
        u = max(np.sin(a), 0) ** .8; b = max(-np.sin(a), 0); k['Thigh' + n] = (.25 * x * u, -1.25 * u + .22 * b, .10 * x); k['Shin' + n] = (0, 1.55 * u + .18 + .25 * (1 - hop) * b, 0); k['Foot' + n] = (0, .30 * u + .35 * hop * b, 0)
        k['UpperArm' + n] = (-.25 * x, .1 * np.cos(a), x * (.95 + .55 * np.sin(a + .5))); k['Forearm' + n] = (-.35 * x, 0, x * (.55 + .35 * np.sin(a - .4))); k['Hand' + n] = (0, 0, x * .5 * np.sin(a - 1.1)); f = np.sin(2 * pi * 5 * t / DANCE); k['Wing' + n] = (x * (.18 + .55 * f), 0, x * .10 * f)
    return k
FAIRY = dict(dance=(DANCE, 24, dance))
