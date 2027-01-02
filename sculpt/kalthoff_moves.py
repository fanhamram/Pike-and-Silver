"""Kalthoff's animations. He stands as the aldermen of his town do for their portrait: square on both feet, a fist on his hip, and the gun upright beside him where others have a staff. Then he wipes that hand down his apron, holds it up
to see what came off on it, and wishes he had not looked. He runs with his back straight and a real man's legs under him (human.py), and everything on his belt swings. He shoots standing almost upright, the gun at his waist, as he
would show a customer how little there is to it, and throws the lever round with his right hand as soon as the ball is out (lever), as the real gun is worked.
Everything here is given in the figure's own space, in metres, with the ground at 0; fit turns it into what rig.py wants. The apron lies on whichever leg pushes it, and the handkerchief on the apron (drape)."""
from rig import *
from kalthoff import S, own, PIVOT
from common import joints, kit
import human
MAN = human.Body(S); TALL = 2.265; HEIGHT = 180; PACE = 325 / (HEIGHT / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at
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
HIP = ((.276, 1.262, .050), (-.25, .35, 1.))   # his fist on his hip, just above the belt
STAND = pose(hip=(.018, -.014, .0), hipR=(.06, -.03, .03), chestR=(.02, -.06, -.02), headR=(.12, .0, .03), footL=((.01, 0, -.02), .30, 0), footR=((-.04, 0, .07), -.40, 0), gun=((-.370, 1.205, .190), (-.16, .97, .16), (.30, .15, -1.)), handL=HIP, poleL=(1., -.05, -.45), poleR=(-.9, -.5, -.6))
READY = pose(hip=(.0, -.060, .0), hipR=(-.44, .03, 0), chestR=(-.60, .09, .02), headR=(-.04, -.02, .05), footL=((.00, 0, .24), .05, 0), footR=((-.07, 0, -.21), -.85, 0), gun=((-.205, 1.285, .215), (.13, .06, 1.), (-.18, 1., 0)), poleR=(-1., -.15, -.45), poleL=(.6, -1., .05))
AIM = pose(hip=(.005, -.085, .050), hipR=(-.48, .05, 0), chestR=(-.68, .17, .03), headR=(-.06, .04, .09), footL=((.00, 0, .31), .05, 0), footR=((-.08, .01, -.25), -.85, .1), gun=((-.205, 1.290, .270), (.11, .03, 1.), (-.12, 1., 0)), poleR=(-1., .05, -.45), poleL=(.6, -1., .05))
KICK = dict(AIM, hip=(-.005, -.065, -.035), hipR=(-.54, -.02, 0), chestR=(-.82, -.04, .05), headR=(-.10, -.12, .05), footL=((.00, .02, .31), .05, -.12), footR=((-.08, 0, -.25), -.85, 0), gun=((-.225, 1.325, .150), (.10, .24, 1.), (-.12, 1., -.2)))
WORK = dict(AIM, hip=(.0, -.070, .0), hipR=(-.44, .03, 0), chestR=(-.54, .14, .04), headR=(-.20, .22, .10), gun=((-.190, 1.310, .205), (.20, .12, 1.), (-.30, 1., 0)), poleR=(-1., -.2, -.3))
TUCK = pose(chestR=(-.10, .12, 0), headR=(0, -.10, 0), gun=((-.215, 1.240, .315), (.66, .58, .30), (-.45, .40, .80)), poleL=(.9, -.7, -.2), poleR=(-.95, -.5, -.45))
REEL = pose(hip=(.01, -.070, -.16), hipR=(.05, -.16, .04), chestR=(.25, -.32, .08), headR=(.18, -.36, .12), footL=((.00, .03, .18), .15, -.25), footR=((-.05, 0, -.40), -.60, 0), gun=((-.300, 1.285, .290), (.40, .80, .35), (-.5, .2, .8)), poleR=(-1., -.4, -.3))
SIT = pose(hip=(.0, -.868, -.38), hipR=(.05, -.36, .0), chestR=(.06, -.20, .03), headR=(.10, .20, .08), footL=((.08, .02, .54), .45, -.50), footR=((-.09, .02, .44), -.55, -.40), gun=((-.300, .500, .100), (.74, .22, .36), (-.3, .8, .4)), poleR=(-1., .2, -.6), poleL=(1., .1, -.5))
SLUMP = dict(SIT, hip=(.01, -.883, -.41), hipR=(.05, -.44, .02), chestR=(.10, -.24, .10), headR=(.16, .50, .22), footL=((.12, .02, .57), .65, -.60), footR=((-.12, .02, .50), -.75, -.50), gun=((-.310, .500, .190), (.88, -.16, .34), (-.1, .9, .3)), handR=((-.470, .090, -.060), (.2, .0, 1.)), handL=((.490, .085, -.040), (-.25, .0, 1.)))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def shift(k, at=(0, 0, 0), d=(0, 0, 0), u=(0, 0, 0)): k['gun'] = tuple(tuple(A(a) + b) for a, b in zip(k['gun'], (at, d, u)))
def over(T, K):
    "how far forward a sheet that hangs from the front of his belt has to be turned to pass over a leg from T to K"
    u = []
    for q in np.linspace(.40, 1.06, 10): c = lerp(T, K, q) - J['hips'] - [0, .0, .175]; d = np.hypot(c[1], c[2]); u.append(np.arctan2(c[2], -c[1]) + np.arcsin(min(np.interp(q, (.1, .4, .72, 1.06), (.126, .144, .142, .090)) / d, 1.)))
    return max(u)
OVER = over(J['thigh'], J['knee']) + .0
def drape(k, back=0., sway=0., swing=0., pack=0., purse=0.):
    "what hangs on him. The apron is pushed forward by a knee and hangs straight down from it. back: how far the wind of his going blows it, sway: to his left, swing: what is on his belt, purse: how far that is lifted behind him"
    f = fit(k); R, X = RIG.solve(dict(f, root=0)); H = R['Hips']; U, L, O = {}, {}, {}
    for s, x in (('L', 1), ('R', -1)):
        T, Sh, F = [H.T @ (X[q + '.' + s] - X['Hips']) + J['hips'] for q in ('Thigh', 'Shin', 'Foot')]; U[s] = over(T, Sh) - OVER; b = Sh - F; L[s] = np.arctan2(-b[2], b[1]); a = Sh - T; O[s] = np.arctan2(a[0] * x, np.hypot(a[1], a[2])) + .02
    for s, o, x in (('L', 'R', 1), ('R', 'L', -1)):   # a raised knee takes some of the other side with it
        u = min(max(U[s], .42 * U[o], 0.), 1.62); u -= back * sst(.25, 0., u); l = max(L[s] - .05, min(u, .12), 0.) - back * .8
        f['Apron' + s] = (0, -u, x * (max(O[s], 0) * .9 + .10 * min(u, 1.)) + sway); f['Apron' + s + 'T'] = (0, u - min(l, u + .3), sway * .6)
    f['Kerchief'] = (0, .80 * f['ApronL'][1] - .12 * abs(swing), f['ApronL'][2] + .5 * sway); f['WindingKey'] = (0, .5 * f['ApronR'][1] + .5 * swing, .5 * sway - .04); f['Pot'] = (0, -.5 * swing, .6 * sway + .9 * max(O['L'] - .09, 0)); f['Purse'] = (.3 * sway, purse + .5 * back + .35 * abs(swing), .7 * sway); f['Pack'] = (sway * .3, pack, sway * .25); return f

def idle(t):   # he stands and looks about him; then he wipes his hand, looks at it, and is sorry that he did
    T = 8.; w = t / T * 2 * pi; b = np.sin(w * 2); k = dict(STAND); wipe = go(t, (1.0, .50, 1.), (5.3, .60, -1.)); see = go(t, (2.75, .50, 1.), (4.75, .45, -1.)); rub = np.sin((t - 1.55) / .60 * 2 * pi - pi / 2) * .5 + .5 if 1.55 < t < 2.75 else 0.; away = go(t, (3.75, .30, 1.), (5.2, .7, -1.)); proud = go(t, (5.9, .6, 1.), (7.2, .7, -1.)) * .6
    flick = np.sin((t - 4.15) * 2 * pi / .22) * sst(4.13, 4.20, t) * sst(4.72, 4.55, t); add(k, 'hip', .010 * np.sin(w), .005 * b - .006 * wipe, 0); add(k, 'chestR', -.05 * wipe + .07 * see - .05 * away, -.018 * b + .07 * wipe * (1 - see) - .05 * proud, .02 * np.sin(w)); add(k, 'hipR', .03 * np.sin(w), 0, .01 * np.sin(w))
    add(k, 'headR', -.10 * wipe * (1 - see) + .16 * see * (1 - away) - .58 * away - .22 * proud, .30 * wipe * (1 - see) + .14 * see * (1 - away) - .06 * away - .07 * proud, .10 * see * (1 - away) - .14 * away); shift(k, (.004 * np.sin(w), .006 * b, 0), (.012 * np.sin(w), 0, .01 * b))
    top, low = (.075, 1.215, .300), (.105, .960, .345); on = lerp(top, low, rub); eye = (.255, 1.640, .400)
    if wipe > 0: q = lerp(lerp(HIP[0], on, wipe), eye, see); q = tuple(A(q) + [.020 * np.sin(pi * wipe) * (1 - see) + .012 * flick, .012 * flick, .075 * np.sin(pi * wipe) * (1 - see)]); d = lerp(lerp(HIP[1], (1., -.20, -.10), wipe), (.80, .25 + .5 * flick, -.30), see); k['handL'] = (q, d); k['poleL'] = lerp(k['poleL'], (1., -.5, -.3), wipe)
    return drape(k, .01 * b + .03 * rub * wipe, .010 * np.sin(w), .03 * np.sin(w * 2), .008 * b)
def ready(t): w = t / 1.1 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(READY); add(k, 'hip', .012 * b, -.010 + .010 * c, .008 * b); add(k, 'chestR', .03 * b, .012 * c, 0); add(k, 'headR', -.03 * b, .015 * c, 0); shift(k, (.006 * b, .010 * c, .010 * b), (.02 * b, .015 * c, 0)); return drape(k, .02 * c, .02 * b, .05 * c, .01 * c)
RUN = MAN.time('run', PACE)
def soles(k, deep=.012):
    "his shoes are longer than the feet of the man that was measured: lifts each until its toe and heel are no deeper in the ground than this"
    for s, x in (('L', 1), ('R', -1)):
        p, yaw, pitch = k['foot' + s]; a = J['ankle'][1]; M = turn(yaw, pitch); low = min((M @ A([0, y - a, z]))[1] for y, z in ((0, -.10), (0, .15), (.010, .26))) + a + p[1]; k['foot' + s] = ((p[0], p[1] + max(-deep - low, 0), p[2]), yaw, pitch)
def walk(t):   # long steps and a straight back; the gun is carried across him, away from the ruff
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; s1, s2, c2 = np.sin(ph), np.sin(2 * ph + .6), np.cos(2 * ph); k = dict(TUCK); k.update(MAN.legs(p, wide=1.25, ahead=.02, lift=.90, low=.06)); soles(k); h = k['hip']; k['hip'] = (.022 * np.sin(ph + .5), -.085 + .85 * (h[1] + .085), 0); h = k['hipR']; k['hipR'] = (1.35 * h[0] - .03, h[1] + .02, 1.6 * h[2])
    k['chestR'] = (-.10 + 1.0 * p['chestR'][0], .13 + .7 * (p['chestR'][1] - .2), 1.2 * p['chestR'][2]); k['headR'] = (.05 * s1, -.10 + .04 * np.cos(2 * ph + .5), .03 * s1); y = k['hip'][1] + .085; shift(k, (.014 * s1, y * .8 + .020 * s2, .012 * np.sin(ph + .4)), (.03 * s1, .03 * s2, 0)); return drape(k, .20 + .08 * np.sin(2 * ph + .8), .07 * s1, .24 * np.sin(2 * ph + .4) + .10 * s1, .05 * np.sin(2 * ph + 1), .14)
LAND = .14
def attack(t):   # the ball leaves at LAND; then the lever goes round, out to the right and back
    k = keys(t, [(0, READY), (.10, AIM, .6), (LAND, AIM), (LAND + .035, KICK, .5), (.27, WORK, .8), (.42, WORK), (.56, READY)]); a = go(t, (.235, .10, 2.65), (.350, .10, -2.65)); k['lever'] = a; k['onlever'] = go(t, (.175, .06, 1.), (.450, .07, -1.)); k['LockWheel'] = (0, 0, -3.5 * sst(LAND - .03, LAND + .04, t) + 3.5 * sst(.24, .44, t)); add(k, 'chestR', -.10 * np.sin(pi * np.clip((t - .24) / .21, 0, 1)), 0, 0); return drape(k, puff(t, LAND + .05, .16, .04), .03 * np.sin(t * 14), puff(t, LAND + .07, .35, .06), puff(t, LAND + .06, .05, .04))
def stun(t):
    a = t / 1.2 * 2 * pi; s, c = np.sin(a), np.cos(a); k = dict(STAND, hip=(.085 * c, -.13, .05 * s), hipR=(-.15, .06, .09 * c), chestR=(-.16 + .18 * s, .28, .18 * c), headR=(.38 * np.sin(a + .5), .42, .32 * np.cos(a + .5)), footL=((.05, 0, .14), .30, 0), footR=((-.07, 0, -.14), -.55, 0)); k.pop('handL'); k['poleL'] = (.9, -.7, -.1); k['gun'] = ((-.22 + .05 * c, 1.08 + .02 * s, .36 + .04 * s), (.66 + .05 * c, .30, .34), (-.3, .8, .4)); return drape(k, .03, .07 * c, .14 * s, .03 * s)
SLIP = lerp(REEL, SIT, .5); SLIP = dict(SLIP, hip=(.0, -.42, -.36), hipR=(.05, -.28, .0), footL=((.06, .05, .40), .40, -.55), footR=((-.07, .02, .26), -.55, -.35))
def die(t):   # his legs go and he sits down hard against the bundle on his back, the gun across his knees; then his head sinks, as if he had dozed off over it
    sit = dict(SIT, handR=(SIT['gun'][0], SIT['gun'][1])); slip = dict(SLIP, handR=(SLIP['gun'][0], SLIP['gun'][1]), handL=((.0, 1.02, .38), SLIP['gun'][1])); reel = dict(REEL, handR=(REEL['gun'][0], REEL['gun'][1])); k = keys(t, [(0, dict(STAND, handR=(STAND['gun'][0], STAND['gun'][1]), handL=HIP)), (.12, dict(reel, handL=((-.110, 1.605, .440), REEL['gun'][1])), .6), (.28, slip, 1.), (.44, dict(sit, handL=((.040, .565, .270), SIT['gun'][1])), 1.3), (.66, dict(sit, handL=((.040, .565, .270), SIT['gun'][1]))), (1.15, SLUMP, 1.5), (3, SLUMP)])
    add(k, 'hip', 0, .055 * abs(np.sin((t - .44) * 17)) * np.exp(-(t - .44) * 9) * (t > .44), 0); add(k, 'headR', 0, puff(t, .50, .24, .05) - puff(t, 1.19, .06, .05), 0); return drape(k, puff(t, .36, .2, .08), 0, puff(t, .46, .5, .06), puff(t, .47, .12, .05), 1.15 * sst(.22, .44, t))

# ---------------------------------------------------------------- his abilities. The times have to match cast and the like in scripts/data.gd
def walk_aim(t):   # the same legs, but the gun stays levelled: the game turns him at the waist toward whoever he shoots at, and walks him backwards when they are behind him
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; s1, c2 = np.sin(ph), np.cos(2 * ph); k = dict(READY); k.update(MAN.legs(p, wide=1.30, ahead=.0, lift=.72, low=.09)); soles(k); h = k['hip']; k['hip'] = (.018 * np.sin(ph + .5), -.110 + .50 * (h[1] + .11), 0); h = k['hipR']; k['hipR'] = (.8 * h[0] - .12, .05 + .5 * h[1], h[2])
    k['chestR'] = (-.46 + .35 * p['chestR'][0], .10 + .4 * (p['chestR'][1] - .2), .6 * p['chestR'][2]); k['headR'] = (-.04 + .02 * s1, .0 + .02 * c2, .05); y = k['hip'][1] + .110; shift(k, (.008 * s1, y * .6 - .01, .008 * c2), (.012 * s1, .012 * c2, 0)); return drape(k, .18 + .07 * np.sin(2 * ph + .8), .06 * s1, .22 * np.sin(2 * ph + .4) + .08 * s1, .04 * np.sin(2 * ph + 1), .12)
GAP = .10; FIRST = .15
def rapid(t):   # eight shots, one every GAP from FIRST on. He leans into them, and his hand never leaves the lever. The game breaks it off when the last ball is out
    n = (t - FIRST) / GAP; on = sst(.06, .14, t) * sst(1.06, .96, t); beat = (n % 1.) if 0 <= n < 8 else 1.; j = np.exp(-beat * 5.) * (0 <= n < 8); lean = dict(AIM, hip=(.01, -.130, .075), chestR=(-.66, .22, .03), headR=(-.05, .10, .09), gun=((-.200, 1.280, .255), (.11, .02, 1.), (-.12, 1., 0)))
    k = keys(t, [(0, READY), (.12, lean, .7), (.95, lean), (1.25, READY)]); a = .5 - .5 * np.cos(2 * pi * np.clip(n, 0, 8)); k['lever'] = 1.35 * a * on; k['onlever'] = on; k['LockWheel'] = (0, 0, -2 * pi * np.clip(n, 0, 8)); add(k, 'chestR', -.06 * j, -.07 * j, 0); add(k, 'headR', .02 * j, -.05 * j, 0); add(k, 'hip', 0, .006 * j, -.014 * j); shift(k, (-.004 * j, .012 * j, -.050 * j), (0, .055 * j, 0))
    return drape(k, .04 * j + .03 * on, .03 * np.sin(t * 31) * on, .10 * np.sin(t * 31) * on, .03 * j)
CARRY = dict(READY, gun=((-.345, 1.215, .130), (-.16, .62, .78), (.10, .70, -.70)), hipR=(-.16, .04, 0), chestR=(-.14, .08, 0), headR=(-.06, .06, 0), poleR=(-1., -.3, -.6), poleL=(1., -.5, -.3), handL=((.30, 1.20, .30), (-.1, .3, 1.)))
def one_hand(t, *ks):   # the gun waits in his right hand while the left is busy
    return keys(t, [(0, dict(CARRY, handL=((.02, 1.235, .52), (.2, .2, 1.))))] + list(ks))
def turret(t):   # a folded turret from behind his hip, and out in front of him with a swing from below: it leaves his hand at .30
    take = dict(CARRY, handL=((.330, 1.110, -.230), (-.5, -.5, -.7)), hip=(.02, -.120, -.02), hipR=(.10, .10, 0), chestR=(.34, .10, -.12), headR=(-.20, .12, .04), footL=((.0, 0, .14), .15, 0), footR=((-.07, 0, -.18), -.75, 0))
    low = dict(take, handL=((.330, .800, .140), (-.1, -.7, .7)), hip=(.02, -.235, .05), chestR=(.06, .40, -.10), headR=(-.02, .0, .0), footL=((.02, 0, .34), .10, 0), footR=((-.07, .03, -.28), -.75, .30)); let = dict(low, handL=((.215, 1.270, .640), (.0, .5, 1.)), hip=(.01, -.150, .100), hipR=(-.12, .10, 0), chestR=(-.34, .20, .05), headR=(.16, -.02, 0))
    k = one_hand(t, (.11, take, .8), (.21, low, .9), (.30, let, .7), (.42, dict(let, handL=((.150, 1.420, .610), (-.1, .8, .8)), hip=(.01, -.110, .085))), (.80, dict(CARRY, handL=((.02, 1.235, .52), (.2, .2, 1.))))); return drape(k, puff(t, .30, .10, .08), .04 * np.sin(t * 12), puff(t, .32, .5, .08), puff(t, .32, .08, .06))
def keg(t):   # up from the hip to his shoulder, a step, and away at .25 with all his weight behind it
    up = dict(CARRY, handL=((.345, 1.780, -.120), (.2, .7, -.6)), hip=(.03, -.090, -.090), hipR=(.20, -.06, 0), chestR=(.50, -.16, -.14), headR=(-.46, .02, .06), footL=((.0, .05, .16), .15, -.20), footR=((-.07, 0, -.22), -.75, 0), poleL=(1., -.3, -.2))
    let = dict(CARRY, handL=((.150, 1.700, .620), (-.1, .2, 1.)), hip=(.0, -.160, .120), hipR=(-.34, .14, 0), chestR=(-.62, .34, .08), headR=(.36, -.10, 0), footL=((.0, 0, .42), .10, 0), footR=((-.07, .05, -.28), -.75, .45), poleL=(1., -.1, .0)); gone = dict(let, handL=((-.060, 1.060, .520), (-.5, -.6, .7)), chestR=(-.76, .46, .08), headR=(.46, -.18, 0))
    k = one_hand(t, (.13, up, .8), (.25, let, .6), (.36, gone), (.46, gone), (.82, dict(CARRY, handL=((.02, 1.235, .52), (.2, .2, 1.))))); return drape(k, puff(t, .28, .18, .09), .05 * np.sin(t * 11), puff(t, .30, .6, .08), puff(t, .30, .12, .06))
def wind(t):   # the lever round and round, as far as the springs will go and then further, and at .35 he shows them what that gives
    low = dict(READY, hip=(.0, -.150, .02), hipR=(-.30, .10, 0), chestR=(-.34, .30, .05), headR=(-.10, .30, .06), gun=((-.165, 1.290, .300), (.55, .30, .80), (-.35, 1., -.10)), footL=((.03, 0, .22), .15, 0), footR=((-.10, 0, -.20), -.85, 0)); high = dict(STAND, hip=(.0, -.010, .05), hipR=(-.10, -.06, 0), chestR=(-.16, -.20, .04), headR=(.14, -.24, .04), gun=((-.270, 1.560, .330), (.05, .88, .46), (-.1, .46, -.88)), footL=((.01, 0, .20), .20, 0), footR=((-.07, 0, -.16), -.70, 0), poleR=(-1., -.2, -.2), poleL=(.8, -.9, .1)); high.pop('handL')
    k = keys(t, [(0, READY), (.07, low, .8), (.30, dict(low, hip=(.0, -.175, .02))), (.38, high, .7), (.66, high), (.95, READY)]); u = np.clip((t - .07) / .23, 0, 1); k['lever'] = 2.5 * (.5 - .5 * np.cos(2 * pi * 3 * u)); k['onlever'] = go(t, (.02, .05, 1.), (.30, .05, -1.)); k['LockWheel'] = (0, 0, -6 * pi * u - 5 * pi * np.clip((t - .30) / .65, 0, 1) ** .6); add(k, 'chestR', .05 * np.sin(6 * pi * u), 0, .03 * np.sin(6 * pi * u)); s = np.sin(t * 75) * sst(.34, .40, t) * sst(.70, .55, t); shift(k, (.004 * s, .004 * s, 0))
    return drape(k, puff(t, .38, .12, .07), .05 * np.sin(t * 20) * sst(.9, .5, t), .25 * np.sin(6 * pi * u) + puff(t, .40, .4, .06), puff(t, .38, .10, .06))
SHOWS = dict(STAND, chestR=(-.02, -.05, .0), headR=(-.16, .03, .03), gun=((-.300, 1.235, .320), (-.06, .98, .06), (.35, .05, -1.)), handL=((.33, 1.20, .30), (-.1, .3, 1.)), poleL=(1., -.5, -.2), poleR=(-.95, -.5, -.4))
KNOWS = dict(SHOWS, chestR=(.06, -.06, .02), headR=(-.18, .07, .10), handL=((.075, 1.850, .130), (.15, .8, -.5)), poleL=(1., -.25, .15))
def streak(t):   # the gun upright beside him, the lever once round, and a finger to his temple: it is all up here
    k = keys(t, [(0, SHOWS), (.48, SHOWS), (.85, KNOWS), (9., KNOWS)]); s = t - 1.; w = pi * s; q = s % 2 if s > 0 else 0.; k['lever'] = go(t, (.12, .14, 2.65), (.30, .14, -2.65)); k['onlever'] = go(t, (.0, .10, 1.), (.46, .10, -1.)); k['LockWheel'] = (0, 0, -2 * pi * s); tap = sum(puff(q, a, 1., .055) for a in (.40, .62, .84)); nod = sst(1.05, 1.25, np.float64(q)) * sst(1.95, 1.6, np.float64(q)); add(k, 'hip', .010 * np.sin(w), .005 * np.sin(2 * w), 0); add(k, 'chestR', .03 * np.sin(w), -.018 * np.sin(2 * w), .01 * np.sin(w)); add(k, 'headR', .05 * np.sin(w), .10 * nod, .04 * np.sin(w) - .10 * nod)
    p, d = k['handL']; k['handL'] = (tuple(A(p) + [.035 * (1 - tap) * sst(.8, .9, np.float64(t)) + .05 * nod, -.015 * nod, .03 * nod]), d); return drape(k, .01 * np.sin(w), .010 * np.sin(w), .04 * np.sin(w), .01 * np.sin(w))
CLIPS = dict(idle=(8., 30, idle), ready=(1.1, 30, ready), walk=(RUN, 60, walk), walk_aim=(RUN, 60, walk_aim), attack=(.56, 60, attack), ability_q=(1.25, 60, rapid), ability_w=(.80, 60, turret), ability_e=(.82, 60, keg), ability_r=(.95, 60, wind), stun=(1.2, 30, stun), streak=(3.0, 30, streak), die=(1.5, 60, die))
