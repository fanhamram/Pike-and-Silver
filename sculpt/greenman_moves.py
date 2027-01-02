"""The Green Man's animations. He has lived beside people for centuries and has learned how they stand and walk, so he is upright, easy and unhurried; but he moves as wood does when he means it:
he bends slowly, further than a man would, and then lets go all at once, like a branch that was held back. What makes him strong comes out of the ground, so he keeps low and his bare feet hold on.
His run is a real man's (human.py) with longer arms and rolling shoulders. His leaves, his beard and the loose vines at his wrists are never posed by hand: they are weights on springs that
trail after him (sway), and a wind that nobody else feels goes through them when he calls on the forest.
Places are given as where they would be if his chest stood upright, in metres, as rig.py wants them."""
from rig import *
from greenman import S, own, LASH
from common import kit
import human
MAN = human.Body(S); TALL = 2.15; PACE = 340 / (184 / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at
def _rig():
    K = kit(S, own); J, G = K.J, {}
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); W = J['wrist'] * m; a = nrm(W - J['elbow'] * m); u = A([0, .15, 1.]); q = nrm(u - a * (a @ u)); G[s] = (W + a * .088 * S['hand'], a, q, np.cross(a, q) * x)
    return Rig(dict(bones=K.bones, grips=G))
RIG = _rig()

# ---------------------------------------------------------------- leaves and loose vines
#            bones of a chain, which way each hangs at rest, how long each is, how stiff, how soon it is still, how far it may turn
CHAINS = [(('LashL', 'LashLT'), ((0, -1., 0),) * 2, LASH, 0., 2.2, 2.6), (('LashR', 'LashRT'), ((0, -1., 0),) * 2, LASH, 0., 2.2, 2.6), (('Beard',), ((0, -1., .30),), (.20,), 15., 5., .45), (('Cape', 'CapeTip'), ((0, -1., -.15), (0, -1., .05)), (.26, .24), 12., 4.5, .55), (('KiltF',), ((0, -1., .10),), (.28,), 11., 4., .8), (('KiltB',), ((0, -1., -.10),), (.28,), 11., 4., .7)]
def aim(a, b):
    "the smallest turn that takes direction a to b"
    a, b = nrm(A(a, float)), nrm(A(b, float)); v = np.cross(a, b); s = np.linalg.norm(v); return Ro.from_rotvec(v / max(s, 1e-9) * np.arctan2(s, a @ b))
def sway(clip, T, loop=False, head=0., wind=None, fps=60):
    "lets everything loose trail after him through a whole clip. head: metres a second he goes, which blows it back. wind: moment -> a push. Gives the turns at a moment"
    n = max(8, int(round(T * fps))); ts = np.linspace(0, T, n + 1); pose = [RIG.solve(clip(t)) for t in ts]; par = {b[0]: b[1] for b in RIG.B}; J = RIG.J; sub = 6; dt = T / n / sub; out = {}
    for bones, rest, L, stiff, damp, most in CHAINS:
        p = par[bones[0]]; at = A([X[p] + R[p] @ (J[bones[0]] - J[p]) for R, X in pose]); Rp = [R[p] for R, _ in pose]; rs = [nrm(A(r, float)) for r in rest]; free = stiff == 0.
        want = A([[(r if free else Rp[i] @ r) for r in rs] for i in range(n + 1)]); mid = lambda a, s: a[min(int(s), n)] + (a[min(int(s) + 1, n)] - a[min(int(s), n)]) * (s - int(s))
        q = [at[0] + sum(want[0][k] * L[k] for k in range(j + 1)) for j in range(len(L))]; v = [0 * x for x in q]; rec = []
        for lap in range(5 if loop else 2):
            rec = [[(q[j] - (q[j - 1] if j else at[0])) for j in range(len(L))]]
            for i in range(n * sub):
                s = (i + 1) / sub * (1 if (loop or lap) else 0); a0 = mid(at, s); w_ = mid(want, s); push = A([0, 0, -head * .9 * (1 + .35 * np.sin(s * 1.9) * (not loop))]) + (A(wind(s / n * T), float) if wind is not None and (loop or lap) else 0.); base = a0
                for j in range(len(L)):
                    goal = base + w_[j] * L[j]; acc = push + (A([0, -9.8, 0]) if free else 0.) + (goal - q[j]) * stiff ** 2; v[j] = (v[j] + acc * dt) * np.exp(-damp * dt); x = q[j] + v[j] * dt; x = base + nrm(x - base) * L[j]; x[1] = max(x[1], .02); v[j] = (x - q[j]) / dt; q[j] = x; base = x
                if (i + 1) % sub == 0: rec.append([(q[j] - (q[j - 1] if j else a0)) for j in range(len(L))])
        for j, b in enumerate(bones):
            e = []
            for i in range(n + 1):
                up = Rp[i] if j == 0 else up_[i]; local = up.T @ nrm(rec[i][j]); r = aim(rs[j], local).as_rotvec(); m = np.linalg.norm(r); r = r * (most * np.tanh(m / most) / m if m > 1e-6 else 1.); e.append(r)
            e = A(e)
            if loop: e = e + (e[0] - e[-1]) * (np.linspace(0, 1, n + 1)[:, None] ** 3)
            up_ = [(Rp[i] if j == 0 else up_[i]) @ Ro.from_rotvec(e[i]).as_matrix() for i in range(n + 1)]; out[b] = np.unwrap(Ro.from_rotvec(e).as_euler('YXZ'), axis=0)
    return lambda t: {b: tuple(np.array([np.interp(t, ts, e[:, c]) for c in range(3)])) for b, e in out.items()}
def whole(clip, T, loop=False, **k):
    "a clip with everything loose on him"
    memo = []
    def f(t):
        if not memo: memo.append(sway(clip, T, loop, **k))
        return dict(clip(t), **memo[0](t))
    return f

# ---------------------------------------------------------------- poses
FEET = dict(footL=((.05, 0, .10), .30, 0), footR=((-.05, 0, -.10), -.36, 0))
def body(chestR, freeL, freeR, claw=(.4, .4), **k):
    "claw: how far each hand is closed, left and right, from -.3 wide open to 1.3 a fist"
    return dict(FEET, chestR=chestR, freeL=freeL, freeR=freeR, claw=claw, hal=((0, 1.2, -.3), (0, 1., 0), (0, 0, 1.)), rg=0., lg=0., **{'hip': (0, 0, 0), 'hipR': (0, 0, 0), 'headR': (0, 0, 0), 'axL': (.25, .1, 1.), 'axR': (-.25, .1, 1.), 'poleL': (.8, -.1, -.8), 'poleR': (-.8, -.1, -.8), **k})
STAND = body((-.06, -.06, .03), (.50, .86, .06), (-.50, .86, .02), (.45, .55), hip=(-.045, -.020, 0), hipR=(-.16, .0, -.07), headR=(.04, .02, -.02), footL=((.07, 0, .13), .42, 0), footR=((-.02, 0, -.05), -.34, 0))
LOOK = dict(STAND, freeR=(-.26, 1.20, .46), claw=(.45, -.1), axR=(-.9, .35, .5), poleR=(-.7, -.9, -.2), headR=(-.20, .34, .02))   # his own hand, turned up before his eyes
READY = body((-.30, .28, .02), (.52, 1.10, .36), (-.58, 1.02, .22), (.15, .5), hip=(0, -.16, -.02), hipR=(-.34, .12, 0), headR=(.02, .10, 0), footL=((.09, 0, .26), .18, 0), footR=((-.12, 0, -.24), -.62, 0), axL=(.3, .7, .6), axR=(-.3, .4, .8), poleL=(.9, -.5, -.4), poleR=(-.9, -.4, -.5))
COIL = dict(READY, chestR=(-1.02, .16, .12), freeL=(.36, 1.22, .50), freeR=(-.72, 1.42, -.26), claw=(.1, 1.3), hip=(-.06, -.20, -.10), hipR=(-.72, .06, .05), headR=(-.22, .06, .02), axR=(-.2, 1., .1), poleR=(-.9, .1, -.5), footR=((-.13, 0, -.26), -.85, 0))
SWING = dict(READY, chestR=(.50, .30, -.08), freeL=(.62, 1.04, -.04), freeR=(-.10, 1.30, .74), claw=(.6, 1.3), hip=(.04, -.20, .16), hipR=(.16, .16, -.02), headR=(.06, .10, .0), axL=(.3, .2, 1.), axR=(-.2, 1., .15), poleR=(-1., .15, -.1), footL=((.09, 0, .34), .10, 0), footR=((-.13, .05, -.28), -.40, .45))
AFTER = dict(SWING, chestR=(.98, .40, -.14), freeR=(.16, 1.16, .66), hip=(.06, -.23, .17), headR=(.16, .16, -.04), poleR=(-.9, -.2, .1))
# brambles: down for them with the left hand, and up with them by the roots
DIG = dict(READY, chestR=(.34, .86, -.10), freeL=(.30, .74, .62), freeR=(-.62, 1.02, -.16), claw=(.5, .3), hip=(.03, -.42, .02), hipR=(.05, .40, 0), headR=(.10, .34, 0), axL=(-.9, .1, .3), poleL=(.9, .1, -.4), footL=((.11, 0, .32), .20, 0), footR=((-.13, .05, -.30), -.50, .55))
HAUL = dict(READY, chestR=(-.26, -.16, .05), freeL=(.44, 1.72, .56), freeR=(-.60, 1.10, .20), claw=(-.25, .2), hip=(0, -.06, .02), hipR=(-.12, -.02, 0), headR=(-.02, -.10, 0), axL=(-.9, .3, .3), poleL=(.9, -.6, .1), footL=((.10, 0, .30), .18, 0), footR=((-.11, .01, -.24), -.50, .10))
# vines: thrown from both wrists, then he hangs on to them
DRAW = dict(READY, chestR=(-.66, -.02, .06), freeL=(.20, 1.30, .34), freeR=(-.66, 1.36, -.20), claw=(.9, 1.1), hip=(-.02, -.16, -.14), hipR=(-.46, .02, 0), headR=(-.04, .04, 0), axL=(.2, 1., .2), axR=(-.2, 1., .2), footL=((.08, .02, .22), .12, -.15))
THROW = dict(READY, chestR=(.10, .44, 0), freeL=(.20, 1.40, .84), freeR=(-.20, 1.40, .86), claw=(-.25, -.25), hip=(0, -.20, .20), hipR=(.0, .26, 0), headR=(0, .10, 0), axL=(.3, 1., 0), axR=(-.3, 1., 0), poleL=(.9, -.7, 0), poleR=(-.9, -.7, 0), footL=((.09, 0, .40), .08, 0), footR=((-.12, .07, -.30), -.35, .60))
GRAB = dict(THROW, chestR=(.0, .18, 0), freeL=(.24, 1.26, .48), freeR=(-.24, 1.26, .46), claw=(1.3, 1.3), hip=(0, -.20, .02), hipR=(0, .08, 0), footR=((-.12, .0, -.20), -.45, 0), poleL=(1., -.4, -.2), poleR=(-1., -.4, -.2))
TOWED = dict(READY, chestR=(.06, .78, 0), freeL=(.15, 1.50, .82), freeR=(-.17, 1.46, .80), claw=(1.3, 1.3), hip=(0, -.20, .12), hipR=(.04, .66, 0), headR=(0, .16, 0), axL=(.3, 1., 0), axR=(-.3, 1., 0), poleL=(.9, -.6, .1), poleR=(-.9, -.6, .1))
# the slam
RISE = body((.0, -.30, 0), (.17, 2.20, .30), (-.17, 2.20, .30), (1.3, 1.3), hip=(0, .04, -.04), hipR=(0, -.16, 0), headR=(0, -.22, 0), footL=((.06, .05, .12), .25, .45), footR=((-.08, .05, -.12), -.35, .45), axL=(.9, .2, .5), axR=(-.9, .2, .5), poleL=(1., .2, .2), poleR=(-1., .2, .2))
SLAM = body((.0, 1.12, 0), (.16, .92, .70), (-.16, .92, .70), (1.3, 1.3), hip=(0, -.46, .02), hipR=(0, .58, 0), headR=(0, .46, 0), footL=((.14, 0, .24), .32, 0), footR=((-.14, .02, -.20), -.46, .30), axL=(.9, .2, .4), axR=(-.9, .2, .4), poleL=(1., .3, -.2), poleR=(-1., .3, -.2))
# the revival: he gathers it out of the ground and gives it
SINK = body((.0, .62, 0), (.40, .78, .50), (-.40, .78, .50), (.1, .1), hip=(0, -.40, -.02), hipR=(0, .30, 0), headR=(0, .44, 0), footL=((.12, 0, .18), .34, 0), footR=((-.12, 0, -.14), -.42, 0), axL=(-.9, .2, .5), axR=(.9, .2, .5), poleL=(1., -.2, -.3), poleR=(-1., -.2, -.3))
GIVE = body((.0, -.26, 0), (.62, 2.06, .30), (-.62, 2.06, .30), (-.3, -.3), hip=(0, .0, .03), hipR=(0, -.10, 0), headR=(0, -.34, 0), axL=(-.1, .6, .9), axR=(.1, .6, .9), poleL=(.5, -1., -.2), poleR=(-.5, -1., -.2), footL=((.08, 0, .14), .30, 0), footR=((-.08, 0, -.12), -.36, 0))
# the end
REEL = dict(READY, chestR=(.24, -.34, .10), freeL=(.72, 1.22, .18), freeR=(-.60, 1.34, .26), claw=(-.2, .2), hip=(0, -.10, -.14), hipR=(.12, -.10, .03), headR=(.18, -.42, .10), footL=((.07, .02, .16), .20, -.20))
KNEEL = body((.06, .10, .04), (.50, .84, .20), (-.48, .90, .26), (.2, .2), hip=(.0, -.56, .06), hipR=(.0, .0, 0), headR=(.10, .20, .06), footL=((.05, .05, -.38), .20, 1.38), footR=((-.05, .05, -.42), -.20, 1.38))
FOLD = body((.10, 1.30, .05), (.34, 1.16, .62), (-.30, 1.20, .64), (.5, .5), hip=(.01, -.70, -.12), hipR=(.04, .78, .02), headR=(.16, 1.46, .05), footL=((.06, .05, -.38), .22, 1.50), footR=((-.06, .05, -.42), -.22, 1.50), axL=(.9, .3, .3), axR=(-.9, .3, .3), poleL=(1., .1, -.2), poleR=(-1., .1, -.2))
# and not the end: he can bring himself back
PUSH = body((.04, .74, .03), (.34, 1.02, .52), (-.32, 1.00, .54), (.1, .1), hip=(.0, -.60, -.04), hipR=(.02, .36, 0), headR=(.06, .56, .03), footL=((.05, .05, -.38), .20, 1.40), footR=((-.05, .05, -.42), -.20, 1.40), axL=(.9, .2, .4), axR=(-.9, .2, .4), poleL=(1., .1, -.2), poleR=(-1., .1, -.2))
KNEE = body((-.18, .34, .04), (.34, .98, .40), (-.54, .92, .12), (.3, .6), hip=(-.02, -.44, .0), hipR=(-.16, .16, 0), headR=(.06, .0, .02), footL=((.10, 0, .30), .22, 0), footR=((-.07, .05, -.38), -.30, 1.25), axL=(.9, .3, .4), poleL=(.9, .2, -.3))
BACK = body((.0, -.24, 0), (.66, 1.06, .14), (-.66, 1.06, .14), (-.1, -.1), hip=(0, -.02, .02), hipR=(-.08, -.08, 0), headR=(0, -.30, 0), axL=(.1, .6, .9), axR=(-.1, .6, .9), poleL=(.6, -.9, -.4), poleR=(-.6, -.9, -.4), footL=((.09, 0, .22), .22, 0), footR=((-.10, 0, -.18), -.48, 0))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def shake(t, at, a, f=46., w=.10): u = t - at; return a * np.sin(u * f) * np.exp(-u / w) * (u > 0)   # a blow running back through wood
def hands(k): c = k.pop('claw'); return dict(k, ClawL=(0, 0, -c[0]), ClawR=(0, 0, c[1]))
def breath(k, w, a=1.): add(k, 'chestR', 0, -.022 * a * np.sin(w), 0); add(k, 'hip', 0, .006 * a * np.sin(w), 0); add(k, 'headR', 0, .014 * a * np.sin(w - .5), 0); add(k, 'freeL', .008 * a * np.sin(w), .008 * a * np.sin(w), 0); add(k, 'freeR', -.008 * a * np.sin(w), .008 * a * np.sin(w), 0); return k

GUST = lambda t: (3.4 * np.exp(-((t - 2.3) / .8) ** 2) * (1 + .6 * np.sin(t * 9)) + .5 * np.sin(t * 2.4), .9 * np.exp(-((t - 2.3) / .8) ** 2) * np.sin(t * 13), -1.2 * np.exp(-((t - 2.3) / .8) ** 2) * np.cos(t * 7))
def idle(t):   # a wind comes up from his right and he turns his face into it; then he lifts a hand and watches it close, as if it were still a surprise to him
    T = 8.; w = t / T * 2 * pi; u = go(t, (3.9, .9, 1.), (6.6, 1.1, -1.)); k = lerp(STAND, LOOK, u); gust = go(t, (1.3, .8, 1.), (3.2, .9, -1.)); breath(k, 3 * w); add(k, 'hip', .016 * np.sin(w), -.004, .006 * np.sin(w + 1)); add(k, 'hipR', .02 * np.sin(w), 0, .018 * np.sin(w)); add(k, 'chestR', -.10 * gust - .04 * u, -.03 * gust, .03 * gust); add(k, 'headR', -.50 * gust, -.14 * gust, -.05 * gust)
    c = go(t, (4.7, .35, .35), (5.15, .45, .55), (5.9, .5, .25), (6.7, .9, -.50)); k['claw'] = (.45 + .10 * np.sin(2 * w), k['claw'][1] + c * (u > 0)); return hands(k)
def ready(t): w = t / 1.4 * 2 * pi; k = breath(dict(READY), 2 * w, 1.1); add(k, 'hip', .030 * np.sin(w), -.012 * np.cos(2 * w), .010 * np.sin(w)); add(k, 'hipR', 0, 0, .025 * np.sin(w)); add(k, 'chestR', .05 * np.sin(w - .3), 0, -.03 * np.sin(w)); add(k, 'freeL', .02 * np.sin(w - .6), .030 * np.sin(w - .9), .03 * np.sin(w - .5)); add(k, 'freeR', .02 * np.sin(w - .8), .026 * np.sin(w - 1.2), -.03 * np.sin(w - .6)); k['claw'] = (.15 + .22 * np.sin(w - 1), .5 + .22 * np.sin(w + .6)); return hands(k)
RUN = MAN.time('run', PACE) * 1.12   # longer steps than most
def walk(t):
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; k = body((0, 0, 0), (0, 0, 0), (0, 0, 0), (.75, .85)); k.update(MAN.legs(p, wide=1.25, ahead=.03, lift=.95, low=.075))
    for n in ('footL', 'footR'): q, y, r = k[n]; k[n] = ((q[0], q[1] * 1.05, q[2] * 1.12), y, r)
    h = k['hip']; k['hip'] = (.030 * np.sin(ph + .5), h[1], 0); h = k['hipR']; k['hipR'] = (1.35 * h[0], h[1] + .16, 1.5 * h[2]); c = p['chestR']; k['chestR'] = (1.45 * c[0], .36 + 1.2 * (c[1] - .2), .10 * np.sin(ph + .4) + 1.3 * c[2]); k['headR'] = (.03 * np.sin(ph), .05 + .04 * np.cos(2 * ph), .03 * np.sin(ph + .6))
    for n, x in (('L', 1), ('R', -1)): k.update(MAN.hand(p, n, out=(.20, -.02, .04)))
    return hands(k)
LAND = .24
def attack(t):   # bent back as far as he goes, and let fly
    k = keys(t, [(0, READY), (.15, COIL, .65), (LAND, SWING, 2.0), (LAND + .09, AFTER, .6), (LAND + .20, AFTER), (.82, READY)]); add(k, 'chestR', shake(t, LAND, .05), 0, 0); add(k, 'headR', shake(t, LAND, -.05), 0, 0); return hands(k)
Q_ = .34
def brambles(t):   # his hand goes into the ground and comes up with them
    k = keys(t, [(0, READY), (.20, DIG, .7), (.25, DIG), (Q_, HAUL, 1.7), (.62, HAUL), (.98, READY)]); add(k, 'chestR', 0, shake(t, Q_, -.06, 34., .14), 0); add(k, 'freeL', 0, shake(t, Q_, .05, 34., .14), 0); on = sst(Q_, .44, np.float64(t)) * (1 - sst(.58, .8, np.float64(t))); k['claw'] = (k['claw'][0] + .9 * on, k['claw'][1]); return hands(k)
W_ = .25
def vines(t):   # both arms thrown out; when the vines have caught, he closes his hands on them
    k = keys(t, [(0, READY), (.15, DRAW, .65), (W_, THROW, 1.9), (.36, THROW), (.48, GRAB, .7), (.62, GRAB), (.92, READY)]); add(k, 'chestR', 0, shake(t, .47, .05), 0); return hands(k)
HAUL_T = .44
def towed(t):   # drawn through the air along his own vines, hand over hand, his legs streaming behind
    w = t / HAUL_T * 2 * pi; k = dict(TOWED); s, c = np.sin(w), np.cos(w); k['freeL'] = (.15, 1.48 + .04 * c, .66 + .18 * s); k['freeR'] = (-.17, 1.46 - .04 * c, .66 - .18 * s); add(k, 'chestR', -.16 * s, 0, .05 * c); add(k, 'hip', 0, .02 * np.cos(2 * w), 0); k['footL'] = ((.05, .30 + .05 * c, -.52 + .10 * s), .10, 1.15 + .15 * s); k['footR'] = ((-.05, .24 - .05 * c, -.60 - .10 * s), -.10, 1.20 - .15 * s); return hands(k)
E_ = .40
def slam(t):   # up on his toes with both fists over his head, and down with all of him; he stays there a moment, with his knuckles in the ground
    k = keys(t, [(0, READY), (.25, RISE, .6), (.29, RISE), (E_, SLAM, 2.3), (.66, SLAM), (1.10, READY)]); add(k, 'hip', 0, puff(t, E_ + .03, -.05, .03) + puff(t, .33, .07, .04), 0); add(k, 'chestR', 0, shake(t, E_, .07, 40., .12), 0); add(k, 'headR', 0, shake(t, E_, .09, 40., .12), 0); return hands(k)
R_ = .55
def revive(t):   # sinks, gathers, and opens like a tree in spring; the wind goes up through his leaves while it lasts
    k = keys(t, [(0, READY), (.34, SINK, .7), (.42, SINK), (R_, GIVE, 1.5), (1.25, GIVE), (1.70, READY)]); on = sst(R_, R_ + .05, np.float64(t)) * (1 - sst(1.15, 1.35, np.float64(t))); add(k, 'chestR', 0, .016 * np.sin(t * 38) * on, 0); add(k, 'freeL', .02 * np.sin(t * 6) * on, .03 * np.sin(t * 31) * on, 0); add(k, 'freeR', -.02 * np.sin(t * 6) * on, .03 * np.sin(t * 29) * on, 0); return hands(k)
UP = lambda a, b, s: (lambda t: (s * .25 * np.sin(t * 19), s * float(sst(a, a + .1, np.float64(t)) * (1 - sst(b, b + .25, np.float64(t)))) * (1 + .35 * np.sin(t * 23)), 0))
def stun(t):   # his feet stay rooted, and the rest of him goes round like a young tree in a storm
    a = t / 1.5 * 2 * pi; s, c = np.sin(a), np.cos(a); return hands(body((.22 * s, .22 + .12 * c, .22 * c), (.58 + .05 * s, .88, .18 + .14 * np.sin(a - 1)), (-.58 + .05 * s, .90, .16 - .14 * np.sin(a - 1)), (.05, .05), hip=(.10 * np.cos(a + .3), -.13, .06 * s), hipR=(.05 * s, .08, .10 * np.cos(a + .3)), headR=(.34 * np.sin(a - .7), .30 + .10 * c, .34 * np.cos(a - .7)), footL=((.09, 0, .12), .34, 0), footR=((-.09, 0, -.12), -.42, 0)))
def die(t):   # struck upright, down on both knees, and then he folds up and is only a heap of leaves and wood
    k = keys(t, [(0, READY), (.12, REEL, .6), (.22, REEL), (.50, KNEEL, 1.8), (.74, KNEEL), (1.22, FOLD, 1.9), (3, FOLD)]); add(k, 'hip', 0, puff(t, .52, -.03, .05) + .018 * abs(np.sin((t - 1.22) * 18)) * np.exp(-(t - 1.22) * 11) * (t > 1.22), 0); add(k, 'chestR', 0, puff(t, .55, .12, .07), .0); add(k, 'headR', 0, puff(t, .58, .22, .09), 0); return hands(k)
def rise(t):   # the wind gets into the heap first; then the man under it pushes himself up, sets a foot down, and stands there open-armed with the breath back in him
    k = keys(t, [(0, FOLD), (.30, FOLD), (.58, PUSH), (.84, KNEE), (1.14, BACK), (1.28, BACK), (1.60, READY)]); (x, y, z), yaw, p = k['footL']; k['footL'] = ((x, y + puff(t, .71, .10, .07), z), yaw, p); (x, y, z), yaw, p = k['footR']; k['footR'] = ((x, y + puff(t, .97, .05, .06), z), yaw, p); add(k, 'chestR', 0, .02 * np.sin(t * 40) * np.exp(-((t - .2) / .12) ** 2), 0); return hands(k)
GRASP = dict(STAND, freeR=(-.30, 1.47, .44), freeL=(.48, .92, .12), claw=(.45, -.2), axR=(-.9, .35, .5), poleR=(-.8, -.9, -.1), headR=(-.02, .08, .04), chestR=(-.10, -.02, .03))
def streak(t):   # he holds up an open hand, the wind comes to him, and he closes it
    k = keys(t, [(0, STAND), (.10, STAND), (.60, GRASP), (9., GRASP)]); s = t - 1.; w = pi * s; q = s % 2 if s > 0 else 0.; shut = sst(.35, .95, np.float64(q)) * sst(1.95, 1.55, np.float64(q)); on = sst(.85, .97, np.float64(q)) * sst(1.55, 1.40, np.float64(q)); breath(k, 2 * w); add(k, 'hip', .012 * np.sin(w), 0, 0); add(k, 'chestR', .03 * np.sin(w), 0, .01 * np.sin(w)); add(k, 'headR', .06 * np.sin(w) - .10 * shut, .07 * shut, .04 * np.sin(w)); f = k['freeR']; v = on * np.sin(q * 2 * pi * 9) * .006; k['freeR'] = (f[0] + .02 * shut + v, f[1] - .05 * shut + v, f[2]); k['claw'] = (k['claw'][0] + .08 * np.sin(w), k['claw'][1] + 1.45 * shut); return hands(k)
LOOSE = [b for c in CHAINS for b in c[0]]
CLIPS = dict(idle=(8., 30, whole(idle, 8., True, wind=GUST)), ready=(1.4, 30, whole(ready, 1.4, True)), walk=(RUN, 60, whole(walk, RUN, True, head=PACE)), attack=(.82, 60, whole(attack, .82)), ability_q=(.98, 60, whole(brambles, .98, wind=UP(Q_, .6, 9.))), ability_w=(.92, 60, whole(vines, .92)), charge=(HAUL_T, 60, whole(towed, HAUL_T, True, head=11.)),
             ability_e=(1.10, 60, whole(slam, 1.10, wind=UP(E_, .46, 26.))), ability_r=(1.70, 60, whole(revive, 1.70, wind=UP(.40, 1.2, 15.))), stun=(1.5, 30, whole(stun, 1.5, True)), streak=(3.0, 30, rounded(whole(streak, 3.0, wind=lambda t: (2.2 + 1.2 * np.sin(pi * t), .8 * np.sin(2 * pi * t), -.6)), 3.0, *LOOSE)), die=(1.7, 60, whole(die, 1.7)), rise=(1.60, 60, whole(rise, 1.60, wind=UP(.05, 1.1, 15.))))
if __name__ == '__main__':   # where his hands and feet are through a clip: python greenman_moves.py ability_e
    T, _, f = CLIPS[sys.argv[1]]
    for t in np.linspace(0, T, 13): R, X = RIG.solve(f(t)); print('%.2f' % t, *['%s %s' % (n, X[n].round(2)) for n in ('Hips', 'Head', 'Hand.L', 'Hand.R', 'Foot.L', 'Foot.R')])
