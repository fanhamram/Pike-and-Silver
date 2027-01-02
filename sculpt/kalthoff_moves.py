"""Kalthoff's animations. He is not a soldier, he is a craftsman trying something out, and the gun has more of his attention than the enemy does. At rest he wipes his hand down his apron, looks at what
came off on it, and tilts the gun to the light to peer at the lock. He goes at a hurried jog with a real man's legs under it (human.py), belly first, head pushed forward, and everything on his belt swings.
He shoots from under his arm, bent over the lock to see it work, and throws the lever round with his right hand as soon as the ball is out (lever), as the real gun is worked.
Everything here is given in the figure's own space, in metres, with the ground at 0; fit turns it into what rig.py wants. The apron lies on whichever leg pushes it (drape)."""
from rig import *
from kalthoff import S, own, PIVOT
from common import joints, kit
import human
MAN = human.Body(S); TALL = 1.84; HEIGHT = 152; PACE = 325 / (HEIGHT / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at
J = joints(S); UP = J['hips'][1] - .98
def _rig():
    G = {}
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); W = J['wrist'] * m; a = nrm(W - J['elbow'] * m); u = A([0, .15, 1.]); q = nrm(u - a * (a @ u)); G[s] = (W + a * .088 * S['hand'], a, q, np.cross(a, q) * x)
    return Rig(dict(bones=kit(S, own).bones, grips=G))
RIG = _rig()
def chest(k):
    "where his chest is in a pose, and how it is turned"
    R = turn(*k['hipR']); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return J['hips'] + A(k['hip'], float) + R @ (J['spine'] - J['hips']) + mid @ (J['chest'] - J['spine']), c
def held(k):
    "the gun in the figure's space: where its 0 is, and its three directions (up, along the barrel, to his left)"
    p, d, u = [A(v, float) for v in k['gun']]; y = nrm(d); x = nrm(u - y * (y @ u)); return p - y * k['rg'], np.stack([x, y, np.cross(x, y)], 1)
def fit(k):
    k = dict(k); X, c = chest(k); on = lambda v: tuple(c.T @ (A(v, float) - X) + J['chest'] - [0, UP, 0]); p, d, u = k['gun']; k['hal'] = (on(p), tuple(c.T @ nrm(A(d, float))), tuple(c.T @ A(u, float)))
    if k.get('lever', 0) or k.get('onlever', 0):   # the right hand goes to the lever and takes it round
        a = k['lever']; O, R = held(k); T = turn(0, a, 0); h = A([-.100, -.022, 0.]); w = k['onlever']; q = O + R @ (PIVOT + T @ (h - PIVOT)); k['handR'] = (lerp(tuple(A(p, float)), tuple(q), w), lerp(tuple(R[:, 1]), tuple(R @ T @ A([.12, 1., 0])), w)); k['Guard'] = (0, a, 0)
    for s in 'LR':
        if 'hand' + s in k: p, a = k.pop('hand' + s); k['free' + s] = on(p); k['ax' + s] = tuple(c.T @ A(a, float))
    return k

# ---------------------------------------------------------------- poses
def pose(**k): return dict(dict(hip=(0, 0, 0), hipR=(0, 0, 0), chestR=(0, 0, 0), headR=(0, 0, 0), rg=0., lg=.40, lever=0., onlever=0., poleL=(.9, -.7, -.1), poleR=(-.9, -.6, -.4)), **k)
STAND = pose(hip=(.030, -.012, .020), hipR=(-.12, -.05, .04), chestR=(-.16, -.02, -.02), headR=(.02, .10, .03), footL=((.03, 0, .06), .30, 0), footR=((-.05, 0, -.05), -.42, 0), gun=((-.185, 1.030, .375), (.62, .66, .26), (-.45, .30, .85)))
READY = pose(hip=(.0, -.095, .0), hipR=(-.46, .08, 0), chestR=(-.62, .24, .02), headR=(-.04, .10, .05), footL=((.00, 0, .22), .05, 0), footR=((-.08, 0, -.22), -.80, 0), gun=((-.215, 1.090, .235), (.13, .05, 1.)  , (-.18, 1., 0)), poleR=(-1., -.15, -.45), poleL=(.6, -1., .05))
AIM = pose(hip=(.005, -.130, .050), hipR=(-.50, .10, 0), chestR=(-.70, .36, .03), headR=(-.06, .16, .10), footL=((.00, 0, .28), .05, 0), footR=((-.09, .01, -.26), -.80, .1), gun=((-.215, 1.095, .290), (.11, .02, 1.), (-.12, 1., 0)), poleR=(-1., .05, -.45), poleL=(.6, -1., .05))
KICK = dict(AIM, hip=(-.005, -.105, -.035), hipR=(-.56, .02, 0), chestR=(-.84, .10, .05), headR=(-.10, .02, .06), footL=((.00, .02, .28), .05, -.12), footR=((-.09, 0, -.26), -.80, 0), gun=((-.235, 1.125, .165), (.10, .24, 1.), (-.12, 1., -.2)))
WORK = dict(AIM, hip=(.0, -.110, .0), hipR=(-.46, .08, 0), chestR=(-.56, .30, .04), headR=(-.22, .34, .12), gun=((-.190, 1.120, .215), (.20, .12, 1.), (-.30, 1., 0)), poleR=(-1., -.2, -.3))
TUCK = pose(chestR=(-.10, .22, 0), headR=(0, -.05, 0), gun=((-.210, 1.060, .340), (.66, .56, .30), (-.45, .40, .80)), poleL=(.9, -.7, -.2), poleR=(-.95, -.5, -.45))
REEL = pose(hip=(.01, -.060, -.16), hipR=(.05, -.16, .04), chestR=(.25, -.32, .08), headR=(.18, -.36, .12), footL=((.00, .03, .16), .15, -.25), footR=((-.05, 0, -.36), -.60, 0), gun=((-.300, 1.130, .290), (.40, .80, .35), (-.5, .2, .8)), poleR=(-1., -.4, -.3))
SIT = pose(hip=(.0, -.715, -.34), hipR=(.05, -.36, .0), chestR=(.06, -.20, .03), headR=(.10, .20, .08), footL=((.07, .02, .46), .45, -.50), footR=((-.08, .02, .38), -.55, -.40), gun=((-.300, .460, .100), (.74, .22, .36), (-.3, .8, .4)), poleR=(-1., .2, -.6), poleL=(1., .1, -.5))
SLUMP = dict(SIT, hip=(.01, -.730, -.37), hipR=(.05, -.44, .02), chestR=(.10, -.24, .10), headR=(.16, .50, .22), footL=((.11, .02, .49), .65, -.60), footR=((-.11, .02, .43), -.75, -.50), gun=((-.310, .470, .190), (.88, -.16, .34), (-.1, .9, .3)), handR=((-.450, .090, -.060), (.2, .0, 1.)), handL=((.470, .085, -.040), (-.25, .0, 1.)))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def shift(k, at=(0, 0, 0), d=(0, 0, 0), u=(0, 0, 0)): k['gun'] = tuple(tuple(A(a) + b) for a, b in zip(k['gun'], (at, d, u)))
def over(T, K):
    "how far forward a sheet that hangs from the front of his belt has to be turned to pass over a leg from T to K"
    u = []
    for q in np.linspace(.15, 1.06, 12): c = lerp(T, K, q) - J['hips'] - [0, .0, .225]; d = np.hypot(c[1], c[2]); u.append(np.arctan2(c[2], -c[1]) + np.arcsin(min((.128 - .018 * q) / d, 1.)))
    return max(u)
OVER = over(J['thigh'], J['knee']) + .0
def drape(k, back=0., sway=0., swing=0., pack=0.):
    "what hangs on him. The apron is pushed forward by a knee and hangs straight down from it. back: how far the wind of his going blows it, sway: to his left, swing: what is on his belt"
    f = fit(k); R, X = RIG.solve(dict(f, root=0)); H = R['Hips']; U, L, O = {}, {}, {}
    for s, x in (('L', 1), ('R', -1)):
        T, Sh, F = [H.T @ (X[q + '.' + s] - X['Hips']) + J['hips'] for q in ('Thigh', 'Shin', 'Foot')]; U[s] = over(T, Sh) - OVER; b = Sh - F; L[s] = np.arctan2(-b[2], b[1]); a = Sh - T; O[s] = np.arctan2(a[0] * x, np.hypot(a[1], a[2])) + .02
    for s, o, x in (('L', 'R', 1), ('R', 'L', -1)):   # a raised knee takes some of the other side with it
        u = min(max(U[s], .42 * U[o], 0.) * 1.06, 1.62); u -= back * sst(.25, 0., u); l = max(L[s] - .05, min(u, .12), 0.) - back * .8
        f['Apron' + s] = (0, -u, x * (max(O[s], 0) * .9 + .10 * min(u, 1.)) + sway); f['Apron' + s + 'T'] = (0, u - min(l, u + .3), sway * .6)
    f['Hammer'] = (0, .6 * swing, .5 * sway - .03); f['Rag'] = (0, .5 * back + .8 * swing, sway); f['Pot'] = (0, -.5 * swing, .6 * sway); f['Pack'] = (sway * .3, pack, sway * .25); return f

def idle(t):   # he wipes his hand, looks at it, and then has to have another look at the lock
    T = 8.; w = t / T * 2 * pi; b = np.sin(w * 3); k = dict(STAND); wipe = go(t, (.9, .45, 1.), (3.9, .55, -1.)); see = go(t, (2.45, .40, 1.), (3.45, .45, -1.)); peer = go(t, (4.5, .6, 1.), (7.1, .7, -1.)); rub = np.sin((t - 1.3) / .55 * 2 * pi - pi / 2) * .5 + .5 if 1.3 < t < 2.4 else 0.
    add(k, 'hip', .012 * np.sin(w), .006 * b - .02 * peer, 0); add(k, 'chestR', .05 * peer - .05 * see, -.022 * b + .07 * peer + .03 * wipe, .02 * np.sin(w)); add(k, 'headR', -.16 * see - .10 * peer + .22 * go(t, (.1, .4, 1.), (.9, .4, -1.)), .26 * see + .16 * peer - .05 * wipe, .12 * peer - .06 * see)
    shift(k, (.030 * wipe + .02 * peer, .012 * b + .10 * peer + .015 * wipe, .02 * wipe + .02 * peer), (-.06 * peer, -.34 * peer + .04 * np.sin(w * 2) * peer, .10 * peer), (.25 * peer, .65 * peer, -.35 * peer))
    O, R = held(k); g = tuple(O + R[:, 1] * k['rg']); ax = tuple(R[:, 1]); top, low = (-.185, 1.045, .365), (-.245, .800, .365); on = lerp(top, low, rub); eye = (-.110, 1.300, .440)
    if wipe > 0: q = lerp(lerp(g, on, wipe), eye, see); d = lerp(lerp(ax, (1., .25, .15), wipe), (.75, .15, -.35), see); k['handR'] = (q, d); k['poleR'] = lerp(k['poleR'], (-1., -.3, -.5), wipe)
    return drape(k, .01 * b + .03 * rub * wipe, .012 * np.sin(w), .04 * np.sin(w * 2), .01 * b)
def ready(t): w = t / 1.1 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(READY); add(k, 'hip', .012 * b, -.012 + .012 * c, .008 * b); add(k, 'chestR', .03 * b, .014 * c, 0); add(k, 'headR', -.03 * b, .02 * c, 0); shift(k, (.006 * b, .012 * c, .010 * b), (.02 * b, .015 * c, 0)); return drape(k, .02 * c, .02 * b, .05 * c, .01 * c)
RUN = MAN.time('run', PACE)
def soles(k, deep=.030):
    "his shoes are longer than the feet of the man that was measured: lifts each until its toe and heel are no deeper in the ground than this"
    for s, x in (('L', 1), ('R', -1)):
        p, yaw, pitch = k['foot' + s]; a = J['ankle'][1]; M = turn(yaw, pitch); low = min((M @ A([0, y - a, z]))[1] for y, z in ((0, -.10), (0, .15), (.010, .26))) + a + p[1]; k['foot' + s] = ((p[0], p[1] + max(-deep - low, 0), p[2]), yaw, pitch)
def walk(t):   # short, quick steps; the gun is carried like something that must not be spilled
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; s1, s2, c2 = np.sin(ph), np.sin(2 * ph + .6), np.cos(2 * ph); k = dict(TUCK); k.update(MAN.legs(p, wide=1.35, ahead=.02, lift=.84, low=.07)); soles(k); h = k['hip']; k['hip'] = (.022 * np.sin(ph + .5), -.085 + .85 * (h[1] + .085), 0); h = k['hipR']; k['hipR'] = (1.35 * h[0] - .03, h[1] + .02, 1.6 * h[2])
    k['chestR'] = (-.10 + 1.0 * p['chestR'][0], .25 + .8 * (p['chestR'][1] - .2), 1.2 * p['chestR'][2]); k['headR'] = (.05 * s1, -.04 + .05 * np.cos(2 * ph + .5), .03 * s1); y = k['hip'][1] + .085; shift(k, (.014 * s1, y * .8 + .020 * s2, .012 * np.sin(ph + .4)), (.03 * s1, .03 * s2, 0)); return drape(k, .20 + .08 * np.sin(2 * ph + .8), .07 * s1, .24 * np.sin(2 * ph + .4) + .10 * s1, .05 * np.sin(2 * ph + 1))
LAND = .14
def attack(t):   # the ball leaves at LAND; then the lever goes round, out to the right and back
    k = keys(t, [(0, READY), (.10, AIM, .6), (LAND, AIM), (LAND + .035, KICK, .5), (.27, WORK, .8), (.42, WORK), (.56, READY)]); a = go(t, (.235, .10, 2.65), (.350, .10, -2.65)); k['lever'] = a; k['onlever'] = go(t, (.175, .06, 1.), (.450, .07, -1.)); k['LockWheel'] = (0, 0, -3.5 * sst(LAND - .03, LAND + .04, t) + 3.5 * sst(.24, .44, t)); add(k, 'chestR', -.10 * np.sin(pi * np.clip((t - .24) / .21, 0, 1)), 0, 0); return drape(k, puff(t, LAND + .05, .16, .04), .03 * np.sin(t * 14), puff(t, LAND + .07, .35, .06), puff(t, LAND + .06, .05, .04))
def stun(t):
    a = t / 1.2 * 2 * pi; s, c = np.sin(a), np.cos(a); k = dict(STAND, hip=(.085 * c, -.13, .05 * s), hipR=(-.15, .06, .09 * c), chestR=(-.16 + .18 * s, .28, .18 * c), headR=(.38 * np.sin(a + .5), .42, .32 * np.cos(a + .5)), footL=((.05, 0, .14), .30, 0), footR=((-.07, 0, -.14), -.55, 0)); k['gun'] = ((-.20 + .05 * c, .92 + .02 * s, .38 + .04 * s), (.66 + .05 * c, .30, .34), (-.3, .8, .4)); return drape(k, .03, .07 * c, .14 * s, .03 * s)
SLIP = lerp(REEL, SIT, .5); SLIP = dict(SLIP, hip=(.0, -.34, -.34), hipR=(.05, -.28, .0), footL=((.06, .05, .34), .40, -.55), footR=((-.07, .02, .22), -.55, -.35))
def die(t):   # his legs go and he sits down hard against the bundle on his back, the gun across his knees; then his head sinks, as if he had dozed off over it
    sit = dict(SIT, handR=(SIT['gun'][0], SIT['gun'][1])); slip = dict(SLIP, handR=(SLIP['gun'][0], SLIP['gun'][1]), handL=((.0, 1.0, .36), SLIP['gun'][1])); reel = dict(REEL, handR=(REEL['gun'][0], REEL['gun'][1])); k = keys(t, [(0, dict(STAND, handR=(STAND['gun'][0], STAND['gun'][1]), handL=((.095, 1.290, .470), STAND['gun'][1]))), (.12, dict(reel, handL=((-.110, 1.450, .440), REEL['gun'][1])), .6), (.28, slip, 1.), (.44, dict(sit, handL=((.040, .525, .270), SIT['gun'][1])), 1.3), (.66, dict(sit, handL=((.040, .525, .270), SIT['gun'][1]))), (1.15, SLUMP, 1.5), (3, SLUMP)])
    add(k, 'hip', 0, .055 * abs(np.sin((t - .44) * 17)) * np.exp(-(t - .44) * 9) * (t > .44), 0); add(k, 'headR', 0, puff(t, .50, .24, .05) - puff(t, 1.19, .06, .05), 0); return drape(k, puff(t, .36, .2, .08), 0, puff(t, .46, .5, .06), puff(t, .47, .12, .05))
CLIPS = dict(idle=(8., 30, idle), ready=(1.1, 30, ready), walk=(RUN, 60, walk), attack=(.56, 60, attack), stun=(1.2, 30, stun), die=(1.5, 60, die))
