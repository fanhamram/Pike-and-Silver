"""Swan's animations. He fought in a wall of shields, and moves as if he were still one of it: low, square to the front, the shield between him and the enemy before anything else.
He has all the time in the world. At rest the shield stands on the ground with his hand on its top, the butt of the flail is set beside his foot, and now and then he bows his head over
the chalice, as his people did before a battle. He goes at a soldier's jog, with a real man's legs under it (human.py), short steps, the load held still and the bag and the beater bouncing.
He strikes from behind the shield: it opens like a door, the pole comes over, and it shuts again.
The beater is never posed by hand. Where the top of the pole goes is known from the pose, and the chain and the beater are let fall from it as two weights on strings (swing), so that it
trails, whips over and swings out by itself. Everything here is given in the figure's own space, in metres, with the ground at 0."""
from rig import *
from swan import S, own, LINK, BEAT, GZ
from common import joints, kit
import human
MAN = human.Body(S); TALL = 2.14; PACE = 330 / (168 / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at
J = joints(S); UP = J['hips'][1] - .98
def _rig():
    G = {}
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); W = J['wrist'] * m; a = nrm(W - J['elbow'] * m); u = A([0, .15, 1.]); q = nrm(u - a * (a @ u)); G[s] = (W + a * .088 * S['hand'], a, q, np.cross(a, q) * x)
    return Rig(dict(bones=kit(S, own).bones, grips=G))
RIG = _rig()
def chest(k):
    "where his chest is in a pose, and how it is turned"
    R = turn(*k['hipR']); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return J['hips'] + A(k['hip'], float) + R @ (J['spine'] - J['hips']) + mid @ (J['chest'] - J['spine']), c
def fit(k):
    "turns a pose given in the figure's space into what rig.py wants"
    k = dict(k); X, c = chest(k); on = lambda v: tuple(c.T @ (A(v, float) - X) + J['chest'] - [0, UP, 0]); p, d = k.pop('pole'); k['hal'] = (on(p), tuple(c.T @ nrm(A(d, float))), tuple(c.T @ A(k.pop('edge', (1., 0, .2)), float))); k['lg'] = k['rg']
    for s in 'LR':
        if 'hand' + s in k: p, a = k.pop('hand' + s); k['free' + s] = on(p); k['ax' + s] = tuple(c.T @ A(a, float))
    return k

# ---------------------------------------------------------------- the flail
L1, L2 = BEAT - LINK, .50
def swing(clip, T, loop=False, air=1.1, fps=60, body=.33, start=None):
    "lets the chain and the beater fall from the top of the pole through a whole clip. loop: until the end runs into the beginning. air: how much it is held back, a number or one for each moment. Gives the two directions at a moment"
    n = int(round(T * fps)); ts = np.linspace(0, T, n + 1); tip, mid = [], []
    for t in ts: R, X = RIG.solve(fit(clip(t))); tip.append(X['Weapon'] + R['Weapon'] @ A([0, LINK, 0.])); mid.append((X['Hips'], X['Head']))
    tip = A(tip); mid = A(mid); sub = 16; dt = T / n / sub; rounds = max(4, int(4 / T)) if loop else 1; p0 = tip[0]; v = nrm(A(start or (0, -1., 0), float)); p1, p2 = p0 + v * L1, p0 + v * (L1 + L2); o1, o2 = p1.copy(), p2.copy(); out = []
    def at(a, s): i = int(s); u = s - i; return a[i] * (1 - u) + a[min(i + 1, n)] * u
    for _ in range(0 if loop else 240): p1, o1, p2, o2 = _fall(p0, p1, o1, p2, o2, 1 / 960, 9.); p1, p2 = _clear(p1, p2, mid[0], body)   # it has come to rest before it starts
    for r in range(rounds):
        out = [(p1 - p0, p2 - p1)]
        for i in range(n * sub):
            s = (i + 1) / sub; p0 = at(tip, s); p1, o1, p2, o2 = _fall(p0, p1, o1, p2, o2, dt, air(s * dt * sub) if callable(air) else air); p1, p2 = _clear(p1, p2, at(mid, s), body)
            if (i + 1) % sub == 0: out.append((p1 - p0, p2 - p1))
    D = A([[nrm(a), nrm(b)] for a, b in out])
    if loop: w = np.linspace(0, 1, n + 1)[:, None, None]; D = D + (D[0] - D[-1]) * w ** 3; D = D / np.linalg.norm(D, axis=2, keepdims=True)
    return lambda t: (lambda s: tuple(tuple(nrm(v)) for v in at(D, s)))(np.clip(t / T * n, 0, n))
def _fall(p0, p1, o1, p2, o2, dt, air):
    k = np.exp(-air * dt); g = A([0, -9.8, 0]) * dt * dt; a, b = p1 + (p1 - o1) * k + g, p2 + (p2 - o2) * k + g; o1, o2 = p1, p2
    for _ in range(6): a = p0 + nrm(a - p0) * L1; v = b - a; e = (np.linalg.norm(v) - L2) * nrm(v); a = a + e * .85; b = b - e * .15
    a = p0 + nrm(a - p0) * L1; return a, o1, a + nrm(b - a) * L2, o2
def _clear(p1, p2, m, r):   # not through him, and not through the ground
    a, b = m; ab = b - a; t = np.clip((p2 - a) @ ab / (ab @ ab), -.6, 1.1); v = p2 - a - ab * t; d = np.linalg.norm(v)
    if d < r: p2 = p2 + v / max(d, 1e-6) * (r - d)
    if p2[1] < .05: p2 = A([p2[0], .05, p2[2]])
    return p1, p2
def whole(clip, T, loop=False, edge=(1., 0, 0), **k):
    "a clip with its flail"
    memo = []
    def f(t):
        if not memo: memo.append(swing(clip, T, loop, **k))
        return dict(fit(clip(t)), flail=(*memo[0](t), edge))
    return f

# ---------------------------------------------------------------- poses
BAR, LIP = ((0, 0, GZ), (0, 1., 0)), ((-.06, .628, -.012), (1., .04, 0))   # his hand on the bar behind the shield, and laid over its top
def pose(**k): return dict(dict(hip=(0, 0, 0), hipR=(0, 0, 0), chestR=(0, 0, 0), headR=(0, 0, 0), rg=0., onL=BAR, poleL=(.9, -.6, -.3), poleR=(-.9, -.5, -.4)), **k)
STAND = pose(hip=(-.035, -.015, 0), hipR=(-.10, .02, -.05), chestR=(-.05, -.05, .035), headR=(.10, -.06, -.01), footL=((.06, 0, .12), .40, 0), footR=((-.02, 0, -.06), -.36, 0), pole=((-.545, 1.150, .255), (-.20, 1., -.10)), rg=.53, pavise=((.560, .632, .330), (.34, -.07, .0)), onL=LIP, poleL=(1., .1, -.5), poleR=(-.9, -.35, -.5))
READY = pose(hip=(-.01, -.115, -.03), hipR=(-.50, .08, 0), chestR=(-.42, .20, 0), headR=(.06, .03, 0), footL=((.00, 0, .26), .05, 0), footR=((-.10, 0, -.26), -.80, 0), pole=((-.500, 1.300, -.060), (-.30, .86, -.34)), rg=-.02, pavise=((.160, 1.010, .560), (.06, .05, .03)), poleL=(.9, -.7, -.2), poleR=(-1., -.4, -.5))
COCK = pose(hip=(-.03, -.09, -.10), hipR=(-.72, .02, .03), chestR=(-.82, -.10, .10), headR=(-.34, .02, 0), footL=((.00, .03, .24), .05, -.18), footR=((-.12, 0, -.30), -.90, 0), pole=((-.430, 1.760, -.240), (-.30, .62, -.72)), rg=-.05, pavise=((.260, 1.050, .540), (.20, .0, .02)), poleL=(.9, -.6, -.1), poleR=(-1., .1, -.3))
OVER = pose(hip=(.00, -.10, .06), hipR=(-.20, .12, .0), chestR=(-.10, .18, -.04), headR=(.02, .10, 0), footL=((.00, 0, .40), .05, -.05), footR=((-.11, .03, -.34), -.70, .25), pole=((-.340, 1.850, .380), (.14, .74, .66)), rg=-.06, pavise=((.430, 1.030, .380), (.62, .0, -.05)), poleL=(1., -.5, -.3), poleR=(-.9, .3, -.1))
BLOW = pose(hip=(.03, -.22, .17), hipR=(.16, .24, -.02), chestR=(.44, .52, -.06), headR=(.04, .20, 0), footL=((.00, 0, .46), .05, 0), footR=((-.10, .06, -.36), -.55, .50), pole=((-.250, 1.290, .690), (.30, -.06, 1.)), rg=-.08, pavise=((.560, .980, .200), (1.00, .0, -.10)), poleL=(1., -.5, -.4), poleR=(-.9, -.1, -.2))
THROUGH = dict(BLOW, hip=(.04, -.24, .16), chestR=(.66, .54, -.10), headR=(.10, .16, 0), pole=((-.170, 1.110, .660), (.52, -.34, .82)), pavise=((.580, .970, .160), (1.08, .02, -.12)))
TUCK = pose(hipR=(0, 0, 0), chestR=(-.16, .26, 0), headR=(0, 0, 0), pole=((-.330, 1.330, .250), (-.24, .62, -.74)), rg=-.10, pavise=((.300, 1.060, .470), (.20, .10, .05)), poleL=(.9, -.7, -.3), poleR=(-.9, -.7, -.1))
REEL = pose(hip=(.01, -.10, -.16), hipR=(.20, -.10, .04), chestR=(.30, -.34, .08), headR=(.20, -.44, .12), footL=((.00, .03, .18), .15, -.25), footR=((-.06, 0, -.38), -.60, 0), pole=((-.600, 1.220, .120), (-.50, .80, -.10)), pavise=((.400, .990, .330), (.40, -.20, -.10)), poleR=(-.9, -.5, -.4))
SINK = pose(hip=(.05, -.52, -.02), hipR=(-.05, .18, .04), chestR=(-.05, .48, .06), headR=(.05, .60, .05), footL=((.02, 0, .20), .15, 0), footR=((-.05, .04, -.44), -.20, 1.35), pole=((-.620, .640, .300), (-.45, .50, .55)), pavise=((.160, .640, .640), (.10, .03, .02)), onL=LIP, handR=((-.420, .820, .260), (.2, .3, 1.)), poleL=(1., -.2, -.3))
PRAY = dict(SINK, hip=(.05, -.56, .00), chestR=(.02, .46, .05), headR=(.0, .84, .04), pole=((-.720, .060, .420), (-.50, .04, .86)), handR=((-.060, 1.060, .560), (1., .1, .1)))
OUT = dict(PRAY, hip=(.05, -.90, .10), hipR=(.10, 1.20, .10), chestR=(.18, 1.50, .06), headR=(.75, 1.44, .0), footL=((.10, .02, -.42), .25, 1.50), footR=((-.06, .02, -.52), -.15, 1.55), pole=((-.740, .040, .430), (-.50, .0, .86)), pavise=((.720, .060, .520), (-.22, 1.54, .0)), handR=((-.440, .100, .980), (.9, .1, .5)), poleL=(1., .1, .4), poleR=(-1., .1, .4))
COIL = pose(hip=(-.06, -.21, -.20), hipR=(.02, .10, -.03), chestR=(.44, .20, .08), headR=(.04, .00, 0), footL=((.00, .06, .16), .05, -.22), footR=((-.11, 0, -.32), -.75, 0), pole=((-.430, 1.220, .240), (-.34, .84, -.34)), rg=-.02, pavise=((.440, 1.000, .240), (.72, -.10, .10)), poleL=(1., -.5, -.6), poleR=(-1., -.5, -.2))
SLAM = pose(hip=(.05, -.20, .40), hipR=(-.62, .26, 0), chestR=(-1.02, .32, -.10), headR=(-.04, .08, 0), footL=((.02, 0, .76), .05, 0), footR=((-.10, .07, -.34), -.62, .72), pole=((-.560, 1.240, -.160), (-.52, .62, -.58)), rg=-.02, pavise=((.030, 1.190, 1.250), (-.06, -.14, .04)), poleL=(.8, -.8, .1), poleR=(-1., -.2, -.6))
HEFT = pose(hip=(-.02, -.05, -.04), hipR=(-.34, .02, 0), chestR=(-.30, -.06, .04), headR=(.04, .06, 0), footL=((.00, .05, .26), .05, -.15), footR=((-.10, 0, -.26), -.80, 0), pole=((-.480, 1.260, -.020), (-.32, .80, -.44)), rg=-.02, pavise=((.160, 1.240, .600), (.04, -.10, .03)), poleL=(1., -.5, -.2), poleR=(-1., -.4, -.4))
SET_ = (.090, .628, .750), (.0, -.15, 0)   # where the shield stands when it is set down, its top leaning back to him
GUARD = pose(hip=(.00, -.44, .07), hipR=(-.34, .16, .02), chestR=(-.50, .34, .03), headR=(-.02, .06, 0), footL=((.03, 0, .30), .12, 0), footR=((-.11, .03, -.42), -.55, .85), pole=((-.380, .960, .120), (-.34, .74, -.58)), rg=-.10, pavise=SET_, poleL=(1., -.5, -.2), poleR=(-1., -.6, -.2))

CALL_ = pose(hip=(.02, -.03, -.03), hipR=(-.30, -.03, .02), chestR=(-.34, -.22, .07), headR=(-.02, -.20, .03), footL=((.00, 0, .28), .10, 0), footR=((-.10, 0, -.28), -.80, 0), pole=((-.400, 2.060, .140), (.0, 1., 0)), rg=.02, pavise=((.400, 1.040, .470), (.48, -.08, -.06)), poleL=(1., -.5, -.3), poleR=(-1., -.1, -.2))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def shift(k, n, at=(0, 0, 0), by=(0, 0, 0)): p, r = k[n]; k[n] = (tuple(A(p) + at), tuple(A(r) + by))
def hang(k, front=0., back=0., side=0., bag=0.): k['SkirtF'] = (side, -front, 0); k['SkirtB'] = (side, back, 0); k['Bag'] = (0, bag, side); k['Blade'] = (side * .6, .7 * bag, 0); return k

def idle(t):   # he looks along the line to both sides, then bows his head over the shield; the shield and the pole stand still, only he moves
    T = 7.; w = t / T * 2 * pi; b = np.sin(3 * w); k = dict(STAND); look = go(t, (.5, .45, .55), (1.7, .6, -1.05), (3.0, .5, .50)); bow = go(t, (3.9, .7, 1.), (5.7, .8, -1.)); add(k, 'hip', .020 * np.sin(w) - .012 * look, .006 * b - .010 * bow, .010 * bow); add(k, 'hipR', .06 * look, .03 * bow, .02 * np.sin(w)); add(k, 'chestR', .24 * look, -.022 * b + .10 * bow, .012 * np.sin(w + 1))
    add(k, 'headR', look - .10 * bow * 1., .015 * b + .48 * bow, -.05 * look); return hang(k, .0, .02 + .01 * b, .012 * np.sin(w), .03 * np.sin(w * 2))
def ready(t): w = t / 1.3 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(READY); add(k, 'hip', .016 * b, -.012 + .012 * c, .012 * b); add(k, 'chestR', .035 * b, .014 * c, .010 * b); add(k, 'headR', -.02 * b, 0, 0); shift(k, 'pavise', (.010 * b, .010 * c, .012 * b), (.02 * b, 0, .01 * b)); shift(k, 'pole', (.012 * b, .014 * np.cos(2 * w - .6), .02 * np.sin(w - .5)), (0, 0, .03 * b)); return hang(k, .05, .05 + .02 * c, .02 * b, .04 * c)
RUN = MAN.time('run', PACE)
def walk(t):
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; s2, c2, s1 = np.sin(2 * ph + .6), np.cos(2 * ph), np.sin(ph); k = dict(TUCK); k.update(MAN.legs(p, wide=1.35, ahead=.02, lift=.84, low=.085)); h = k['hip']; k['hip'] = (.018 * np.sin(ph + .5), -.10 + .75 * (h[1] + .10), 0); h = k['hipR']; k['hipR'] = (1.3 * h[0] - .06, h[1] + .10, 1.3 * h[2])
    k['chestR'] = (-.16 + .75 * p['chestR'][0], .25 + .8 * (p['chestR'][1] - .2), .8 * p['chestR'][2]); k['headR'] = (.02 * s1, -.02 + .03 * c2, .02 * s1); y = k['hip'][1] + .10; shift(k, 'pavise', (.016 * s1, y * .8 + .016 * s2, .02 * np.sin(ph + .4)), (.07 * s1, .03 * s2, .035 * s1)); shift(k, 'pole', (.014 * s1, y + .020 * s2, .018 * np.sin(ph + 1)), (.02 * s1, .05 * s2, 0)); return hang(k, .12 + .10 * np.sin(2 * ph), .30 + .12 * np.sin(2 * ph + .8), .09 * s1, .16 * np.sin(2 * ph + .4))
LAND = .28
SPENT = lambda t: .4 if t < LAND + .01 else 13.   # the blow goes into whatever it met
def attack(t):   # the beater lands at LAND: the pole has to be down before it, because the beater comes after
    k = keys(t, [(0, READY), (.125, COCK, .7), (.205, OVER, 1.5), (.265, BLOW, .9), (.36, THROUGH, .6), (.48, THROUGH), (.80, READY)]); add(k, 'chestR', 0, puff(t, LAND + .02, .05, .03), 0); add(k, 'headR', 0, puff(t, LAND + .02, .07, .04), 0); shift(k, 'pavise', (0, 0, puff(t, .64, .17, .08))); return hang(k, .05 + puff(t, .32, .20, .09), .05 + puff(t, .16, .25, .06) - puff(t, .36, .15, .08), .05 * np.sin(t * 12) * (t < .6), puff(t, .34, .4, .08))
def stun(t):
    a = t / 1.2 * 2 * pi; s, c = np.sin(a), np.cos(a); k = dict(READY, hip=(.09 * c, -.19, .05 * s), hipR=(-.2, .10, .08 * c), chestR=(-.22 + .18 * s, .40, .18 * c), headR=(.36 * np.sin(a + .5), .50, .30 * np.cos(a + .5)), footL=((.06, 0, .14), .30, 0), footR=((-.08, 0, -.16), -.55, 0), pole=((-.52 + .05 * c, 1.02, .24 + .04 * s), (-.34 + .08 * c, .80, .30)), pavise=((.32 + .05 * c, .80 + .02 * s, .46), (.25 + .10 * s, .16, -.14 + .06 * c)), rg=.05); return hang(k, .03, .08, .07 * c, .10 * s)
def die(t):   # struck back; the shield goes down in front of him and he goes down behind it, holding on; the flail drops; his head sinks to the rim, and they fall together
    k = keys(t, [(0, dict(READY, handR=((-.500, 1.300, -.060), (-.30, .86, -.34)))), (.12, dict(REEL, handR=((-.600, 1.220, .120), (-.50, .80, -.10))), .6), (.36, SINK, 1.5), (.56, PRAY), (.70, PRAY), (1.02, OUT, 2.1), (3, OUT)]); add(k, 'hip', 0, .03 * abs(np.sin((t - 1.02) * 20)) * np.exp(-(t - 1.02) * 12) * (t > 1.02) - puff(t, .38, .02, .04), 0); shift(k, 'pavise', (0, puff(t, 1.07, .02, .03), 0)); return hang(k, puff(t, .36, .3, .08), .05 + puff(t, .40, .3, .08), 0, puff(t, .38, .4, .07))
HIT, DOWN = .20, .24   # when the shield meets whoever is in front of him, and when it meets the ground
def bash(t):   # he pulls the shield in to his shoulder, then throws all his weight behind it with one long step
    k = keys(t, [(0, READY), (.10, COIL, .7), (HIT, SLAM, 1.6), (.36, SLAM), (.70, READY)]); j = puff(t, HIT + .025, 1, .025); add(k, 'hip', 0, -.02 * j, .02 * j); add(k, 'chestR', -.05 * j, .05 * j, 0); add(k, 'headR', 0, .10 * j, .05 * j); shift(k, 'pavise', (0, 0, -.010 * j), (0, -.05 * j, 0))
    p, *a = k['footL']; k['footL'] = ((p[0], p[1] + puff(t, .15, .09, .035) + puff(t, .53, .06, .07), p[2]), *a); return hang(k, .05 - puff(t, .22, .25, .06) + puff(t, .36, .18, .08), .05 + puff(t, .24, .40, .07), .05 * np.sin(t * 11) * (t < .57), -puff(t, .22, .4, .07) + puff(t, .36, .3, .08))
def set_down(t):   # up, and down with all of him behind it: the edge bites into the ground and he is behind it before the dust is
    k = keys(t, [(0, READY), (.11, HEFT, .7), (DOWN, GUARD, 2.), (.55, GUARD)]); j = puff(t, DOWN + .035, 1, .035); add(k, 'hip', 0, -.05 * j, .01 * j); add(k, 'chestR', 0, .07 * j, 0); add(k, 'headR', 0, .12 * j, 0); return hang(k, .05 + puff(t, DOWN + .03, .30, .06), .05 + puff(t, DOWN - .02, .40, .06), 0, puff(t, DOWN + .04, .5, .06))
def guard(t):   # the shield does not move, and neither do his feet. He breathes, leans into it, and watches over the rim
    w = t / 2.4 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(GUARD); add(k, 'hip', .010 * b, -.008 + .008 * c, .008 * c - .008); add(k, 'chestR', .03 * b, .016 - .016 * c, .012 * b); add(k, 'headR', .20 * b, .02 - .02 * c, 0); shift(k, 'pole', (.006 * b, -.006 + .006 * c, 0), (0, 0, .02 * b)); return hang(k, .05, .05, .02 * b, .02 * b)
def lift(t):   # he rocks it loose and comes up with it
    k = keys(t, [(0, GUARD), (.12, dict(GUARD, hip=(.00, -.38, .05), chestR=(-.46, .26, 0), pavise=((.090, .650, .700), (.0, -.27, 0)))), (.45, READY)]); return hang(k, .05 + puff(t, .25, .15, .08), .05 + puff(t, .22, .2, .08), 0, puff(t, .28, .3, .08))
CALL = .45   # when his foot comes down and the wagons are there
def rally(t):   # he whirls the flail over his head, round and round, which means the same to every man of his: close the ring. On the call he stamps his foot down
    k = keys(t, [(0, READY), (.16, CALL_, .8), (.74, CALL_), (1.10, READY)]); up = sst(.02, .18, np.float64(t)) * sst(1.0, .70, np.float64(t)); w = 2 * pi * (t / .36); c, s = np.cos(w), np.sin(w); shift(k, 'pole', (.05 * s * up, .03 * up, .05 * c * up), (.52 * s * up, 0, .52 * c * up)); j = puff(t, CALL + .035, 1, .035)
    add(k, 'hip', .012 * s * up, -.07 * j, .012 * c * up); add(k, 'chestR', .05 * c * up, .07 * j, .03 * s * up); add(k, 'headR', .10 * np.sin(t * 7) * up, .10 * j, 0); p, *a = k['footL']; k['footL'] = ((p[0], p[1] + puff(t, .36, .16, .05) * (t < CALL + .02), p[2] + .10 * sst(.34, CALL, np.float64(t)) * sst(1.05, .8, np.float64(t))), *a)
    return hang(k, .05 + puff(t, .36, .30, .06), .05 + puff(t, .24, .18, .08) + puff(t, CALL, .25, .07), .04 * s * up, puff(t, CALL + .05, .5, .07))
WHIRL_ = dict(CALL_, chestR=(-.16, -.06, .05), hipR=(-.14, .0, .02), headR=(-.20, .04, .02), rg=.22, pole=((-.380, 1.830, .160), (.0, 1., 0)), pavise=((.300, .900, .520), (.34, -.08, -.04)))
def streak(t):   # the flail goes round and round over his head, and he only looks
    k = keys(t, [(0, READY), (.24, WHIRL_, .8), (9., WHIRL_)]); s = t - 1.; w = pi * s; up = sst(.04, .30, np.float64(t)); a = 5 * w; c, n = np.cos(a), np.sin(a); shift(k, 'pole', (.045 * n * up, .02 * np.sin(w), .045 * c * up), (.42 * n * up, 0, .42 * c * up)); add(k, 'hip', .010 * n * up, .006 * np.sin(2 * w), .008 * c * up); add(k, 'chestR', .035 * c * up, -.016 * np.sin(2 * w), .025 * n * up); add(k, 'headR', .10 * np.sin(w), .03 * np.sin(w), .03 * np.sin(w)); shift(k, 'pavise', (0, .008 * np.sin(2 * w), 0)); return hang(k, .03, .04, .03 * n * up, .03 * np.sin(2 * w))
CLIPS = dict(idle=(7., 30, whole(idle, 7., True, air=2.)), ready=(1.3, 30, whole(ready, 1.3, True)), walk=(RUN, 60, whole(walk, RUN, True, air=2.5)), attack=(.80, 60, whole(attack, .80, air=SPENT)), stun=(1.2, 30, whole(stun, 1.2, True)), streak=(3.0, 60, rounded(whole(streak, 3.0), 3.0, 'flail')), die=(1.5, 60, whole(die, 1.5)),
    ability_q=(.70, 60, whole(bash, .70)), ability_w=(.55, 60, whole(set_down, .55)), guard=(2.4, 30, whole(guard, 2.4, True, air=2.)), ability_r=(1.10, 60, whole(rally, 1.10)), lift=(.45, 60, whole(lift, .45, start=(-.2, -1., -.1))))
if __name__ == '__main__':   # where the beater is through a blow
    f = attack; g = swing(f, .80, air=SPENT)
    for t in np.arange(0, .81, .02): R, X = RIG.solve(fit(f(t))); a, b = g(t); q = X['Weapon'] + R['Weapon'] @ A([0, LINK, 0]); print('%.2f' % t, 'tip', q.round(2), 'end', (q + A(a) * L1 + A(b) * L2).round(2), 'pole', R['Weapon'][:, 1].round(2), 'beater', A(b).round(2))
