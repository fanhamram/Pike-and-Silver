"""How Johann von Wolfe moves. An old soldier who has carried a gun all his life: everything he does with it is short and practised. The stock sits in his shoulder when he fights, the wolf's paw lies under the barrel, and it kicks like a mule.
His left arm is not his own. At rest it rises by itself, its claws closing, until he notices and puts it down. When he dies it is the last of him to go.
Everything here is given in the figure's own space, in metres, with the ground at 0. The gun is placed first and both hands follow it. Either 'pole' says where the right hand holds it and which way the muzzle points,
or 'butt' does: how far the stock sits from the hollow of his right shoulder (x, y, z on the chest), and which way the muzzle points. 'edge' is the way the top of the barrel faces. 'plantL' and 'plantR' take a hand off the gun."""
from rig import *
from wolfe import S, ON, frame_kit, frame_of
import human
MAN = human.Body(S); TALL = 2.233; PACE = 330 / (165 / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at
K_ = frame_kit(); J = {b[0]: b[2] for b in K_.bones}; UP = K_.up
def _rig():
    G = {}
    for s, x in (('L', 1), ('R', -1)): R_ = frame_of(J['Hand.' + s], J['Forearm.' + s], x); G[s] = (J['Hand.' + s] + R_[:, 0] * .088 * S['grip'][s], R_[:, 0], R_[:, 1], R_[:, 2])
    return Rig(dict(bones=K_.bones, grips=G))
RIG = _rig()
def curl(G, s, a):
    "turns a finger's bone toward the palm"
    _, f, g, p = G[s]; return tuple(Ro.from_rotvec(np.cross(f, p) * a).as_euler('YXZ'))
HOLLOW = A([-.172, 1.515, .135]); BUTT = A([-.086, -.372, 0])   # the hollow of his right shoulder, and the middle of the stock's end on the gun
def body(k): R = turn(*k['hipR']); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return c, J['Hips'] + A(k['hip'], float) + R @ (J['Spine'] - J['Hips']) + mid @ (J['Chest'] - J['Spine'])
def gun(k):
    "where the gun is, and how it is turned"
    c, X = body(k); q, d = k['butt' if 'butt' in k else 'pole']; y = nrm(A(d, float)); b = A(k['edge'], float); x = nrm(b - y * (y @ b)); R = np.stack([x, y, np.cross(x, y)], 1); return (X + c @ (HOLLOW + A(q, float) - J['Chest']) - R @ BUTT if 'butt' in k else A(q, float)), R
def held(k, hands='LR'):
    "the same pose, with the place of each hand on the gun worked out, unless the pose says where that hand is"
    k = dict(k); c, _ = body(k); g, W = gun(k); k.pop('butt', 0); k['pole'], k['edge'] = (tuple(g), tuple(W[:, 1])), tuple(W[:, 0])
    for s in hands:
        if 'plant' + s not in k: R, w = ON[s]; k['plant' + s] = (tuple(g + W @ w), tuple(W @ R[:, 0]), tuple(W @ R[:, 2]), tuple(c @ A(k['pole' + s], float)))
    return k
def fit(k):
    "turns a pose given in the figure's space into what rig.py wants"
    k = held(k); c, X = body(k); p, W = gun(k); del k['pole'], k['edge']
    k['hal'] = (tuple(c.T @ (p - X) + J['Chest'] - [0, UP, 0]), tuple(c.T @ W[:, 1]), tuple(c.T @ W[:, 0])); k['rg'] = k['lg'] = 0.; f, t = k.pop('claw', (.3, .4)); k['FingL'] = curl(RIG.G, 'L', f); k['TipL'] = curl(RIG.G, 'L', t); n = k.pop('net', 0.)
    if n: k['loose'] = {'Net': netted(k, n)}
    return k
def netted(k, n):
    "the rolled-up net. n: 0 on his belt, 1 in the paw, 2 out of sight inside him, 3 on the belt again"
    R, X = RIG.solve(k); h = R['Hand.L']; G, a, g, p = RIG.G['L']; paw = (X['Hand.L'] + h @ (G - J['Hand.L'] + p * .085), h @ np.stack([g, np.cross(a, g), a], 1)); gone = (X['Hips'] + R['Hips'] @ A([0, .06, 0]), R['Hips'])
    return (*(paw if n < 1.5 else gone), min(n, 1.) if n < 1.5 else min(3. - n, 1.), J['Net'] * 0)

# ---------------------------------------------------------------- poses
def pose(**k): return dict(dict(hip=(0, 0, 0), hipR=(0, 0, 0), chestR=(0, 0, 0), headR=(0, 0, 0), poleL=(.75, -1., -.1), poleR=(-1., -.15, -.3), edge=(0, 1., 0), claw=(.66, .98)), **k)
HANG = ((.545, 1.075, .085), (.10, -.95, .22), (-1., -.05, .25), (.5, 0, -1.)); LIFT = ((.395, 1.330, .400), (-.20, .92, .22), (-.30, .15, -1.), (.9, -.6, -.3))
STAND = pose(hip=(-.045, -.020, 0), hipR=(-.06, .02, -.05), chestR=(-.02, -.03, .035), headR=(.08, .02, -.01), footL=((.07, 0, .10), .38, 0), footR=((-.02, 0, -.05), -.36, 0), pole=((-.430, 1.010, .150), (.14, -.42, .90)), edge=(.3, .87, .40), poleR=(-1., -.4, -.3), plantL=HANG, claw=(.30, .45))
LOOK = dict(STAND, hip=(-.05, -.030, -.01), chestR=(.10, .06, .03), headR=(.36, .40, .04), plantL=LIFT, claw=(.55, .75))
READY = pose(hip=(-.01, -.120, -.02), hipR=(-.46, .06, 0), chestR=(-.42, .15, .02), headR=(-.02, .06, 0), footL=((.02, 0, .25), .05, 0), footR=((-.11, 0, -.25), -.80, 0), butt=((-.015, -.045, .0), (.14, -.30, 1.)))
AIM = pose(hip=(.00, -.155, .05), hipR=(-.50, .10, 0), chestR=(-.46, .24, .03), headR=(-.02, .10, .03), footL=((.02, 0, .30), .05, 0), footR=((-.11, 0, -.27), -.80, 0), butt=((.0, .030, .0), (.10, -.03, 1.)))
KICK = pose(hip=(-.02, -.10, -.09), hipR=(-.58, -.04, .02), chestR=(-.68, -.20, .05), headR=(-.10, -.10, .02), footL=((.02, .02, .28), .05, -.20), footR=((-.11, 0, -.29), -.80, 0), butt=((-.01, .010, -.055), (.08, .46, .90)))
SETTLE = pose(hip=(-.01, -.13, -.05), hipR=(-.50, .04, .0), chestR=(-.50, .05, .03), headR=(-.03, .03, 0), footL=((.02, 0, .27), .05, 0), footR=((-.11, 0, -.27), -.80, 0), butt=((-.015, -.020, -.01), (.13, -.10, 1.)))
FREE = {n: v for n, v in READY.items() if n != 'butt'}   # the same, for poses that put the gun somewhere else
PORT = pose(pole=((-.200, 1.225, .290), (.60, .65, .42)), edge=(-.1, .55, -.82), poleL=(.4, -1., -.1), poleR=(-1., -.45, -.3))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def shift(k, n, at=(0, 0, 0), by=(0, 0, 0)): p, r, *e = k[n]; k[n] = (tuple(A(p) + at), tuple(A(r) + by), *e)
def drape(k, back=0., side=0., horn=0., scarf=0.):
    "what hangs on him: the skirts of the coat, the horn, the sword, the bag, the ends of the neckcloth, and the feathers"
    k['TailL'] = (0, back, .5 * side); k['TailR'] = (0, back * .9, .5 * side); k['Horn'] = (side * .5, horn, side); k['Blade'] = (side * .4, .8 * horn, .6 * side); k['Bag'] = (0, .7 * horn, side * .7); k['Scarf'] = (side, -scarf, side); return k

def idle(t):   # the gun on his shoulder; the arm comes up by itself, he looks at it, closes the hand and puts it down with a shake
    T = 7.2; w = t / T * 2 * pi; b = np.sin(3 * w); k = keys(t, [(0, STAND), (1.9, STAND), (2.9, LOOK), (4.25, LOOK), (4.75, dict(STAND, claw=(1.25, 1.2))), (5.3, STAND), (T, STAND)]); grip = sst(3.2, 3.75, t) * sst(4.9, 4.5, t); tw = (sst(1.2, 1.5, t) * sst(2.3, 1.9, t)) * np.sin(t * 22) + .5 * grip * np.sin(t * 31)
    f, u = k['claw']; k['claw'] = (f + .22 * tw + .75 * grip, u + .25 * tw + .55 * grip); shake = sst(4.55, 4.7, t) * sst(5.35, 4.95, t) * np.sin((t - 4.6) * 24); shift(k, 'plantL', (.030 * shake, .006 * b + .03 * abs(shake) * .5, .020 * shake), (.25 * shake, 0, .10 * shake)); away = sst(.5, 1.0, t) * sst(2.1, 1.6, t); off = sst(5.5, 6.0, t) * sst(7.1, 6.5, t)
    add(k, 'hip', .014 * np.sin(w), .005 * b, 0); add(k, 'hipR', .04 * np.sin(w), 0, .015 * np.sin(w)); add(k, 'chestR', .03 * np.sin(w), -.020 * b, 0); add(k, 'headR', -.55 * away + .38 * off, .012 * b + .03 * off, .03 * away); shift(k, 'pole', (.004 * np.sin(w), .007 * b, -.004 * b), (0, .012 * b, 0)); k['plume'] = (.05 * b - .10 * away + .08 * off, .05 * np.sin(w * 2)); return drape(k, .015 * b, .02 * np.sin(w), .02 * np.sin(2 * w), .02 * b)
def ready(t):
    w = t / 1.3 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(READY); add(k, 'hip', .014 * b, -.010 + .010 * c, .010 * b); add(k, 'chestR', .03 * b, .014 * c, .010 * b); add(k, 'headR', .03 * b, -.01 * c, 0); shift(k, 'butt', (0, .004 * c, 0), (.03 * b, .020 * c, 0)); k['claw'] = (.66 + .03 * b, .98 + .04 * c); k['plume'] = (.06 * c, .05 * b); return drape(k, .03 + .02 * c, .03 * b, .04 * b, .03 * c)
RUN = MAN.time('run', PACE)
def sole(f): (_, y, _), _, p = f; a = J['Foot.L'][1]; return max(0., -(y + a + min(-a * np.cos(p) - z * np.sin(p) for z in (-.08, .17, .275))))   # how far the foot would sink into the ground
def walk(t):   # he runs bent forward with the gun across him
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; s2, c2, s1 = np.sin(2 * ph + .6), np.cos(2 * ph), np.sin(ph); k = dict(PORT); k.update(MAN.legs(p, wide=1.25, ahead=.02, lift=.92, low=.06)); h = k['hip']; [k.update({n: ((k[n][0][0], k[n][0][1] + sole(k[n]), k[n][0][2]), *k[n][1:])}) for n in ('footL', 'footR')]; k['hip'] = (.018 * np.sin(ph + .5), -.07 + .85 * (h[1] + .07), 0); h = k['hipR']; k['hipR'] = (1.25 * h[0], h[1] + .08, h[2])
    k['chestR'] = (-.14 + .9 * p['chestR'][0], .24 + .8 * (p['chestR'][1] - .2), .8 * p['chestR'][2]); k['headR'] = (.02 * s1, .01 + .03 * c2, .02 * s1); y = k['hip'][1] + .07; sway = p['chestR'][0]; shift(k, 'pole', (.10 * sway + .012 * s1, y + .022 * s2, .05 * np.cos(ph)), (.16 * s1, .05 * s2, .10 * np.cos(ph)))
    k['plume'] = (-.22 + .12 * s2, .06 * s1); return drape(k, .20 + .12 * s2, .10 * s1, .16 * np.sin(2 * ph - .4), .25 + .15 * s2)
def attack(t):   # it goes off at .20
    k = keys(t, [(0, READY), (.11, AIM, .6), (.20, AIM), (.240, KICK, .5), (.42, SETTLE, .8), (.66, READY)]); j = puff(t, .235, 1., .035); add(k, 'headR', 0, -.10 * j, .03 * j); add(k, 'hip', 0, -.012 * j, 0); k['claw'] = (.66 + .10 * sst(.1, .2, t) * sst(.5, .3, t), 1.0); k['plume'] = (.30 * puff(t, .28, 1., .06) - .16 * puff(t, .42, 1., .08), 0); return drape(k, .05 + .30 * puff(t, .32, 1., .09), 0, .30 * puff(t, .32, 1., .10), .05 + .5 * puff(t, .30, 1., .07))
LOW = dict(pole=((-.440, 1.020, .180), (.16, -.30, .95)), edge=(.3, .87, .40), poleR=(-1., -.4, -.3))   # the gun held low in one hand, out of the way
REACH = dict(FREE, hip=(-.02, -.15, -.07), hipR=(-.05, .06, .0), chestR=(.40, .20, -.06), headR=(-.12, .06, -.03), footL=((.02, 0, .20), .10, 0), plantL=((.190, 1.085, -.375), (-.93, -.20, .30), (-.25, .05, 1.), (.9, .2, -.6)), claw=(.35, .40), **LOW)
OVER = dict(REACH, hip=(-.01, -.10, -.02), hipR=(-.20, .02, .0), chestR=(-.02, -.06, .05), headR=(-.06, .02, .03), footL=((.02, .06, .26), .05, -.15), plantL=((.560, 1.790, -.060), (.05, .80, -.60), (-.1, .60, .80), (1., -.3, .1)), claw=(.60, .70))
FLING = dict(REACH, hip=(.01, -.17, .10), hipR=(-.52, .14, .0), chestR=(-.66, .28, .02), headR=(-.04, .10, .0), footL=((.02, 0, .36), .05, 0), plantL=((.080, 1.620, .900), (-.05, .30, .95), (-.15, -.90, .35), (.9, -.7, 0.)), claw=(-.12, .05))
SWEPT = dict(FLING, hip=(.01, -.19, .09), hipR=(-.55, .16, .0), chestR=(-.80, .36, .0), headR=(.0, .06, .0), plantL=((.060, 1.180, .720), (-.30, -.55, .78), (-.20, -.75, -.60), (.9, -.5, .1)), claw=(.15, .30))
def throw(t):   # the paw takes the rolled-up net from his back, and flings it over the shoulder; it leaves the hand at .27, and there the game has to put the open one (wolfe_net.py)
    k = keys(t, [(0, held(READY, 'L')), (.12, REACH, .7), (.155, REACH), (.21, OVER), (.267, FLING, 1.3), (.38, SWEPT, .6), (.46, SWEPT), (.70, held(READY, 'L'))]); k['net'] = 0. if t < .135 else min((t - .135) / .03, 1.) if t < .27 else 2. if t < .60 else 2. + min((t - .60) / .08, 1.)
    j = puff(t, .30, 1., .07); k['plume'] = (.28 * j - .12 * puff(t, .42, 1., .07), -.10 * puff(t, .16, 1., .07)); return drape(k, .04 + .22 * puff(t, .36, 1., .09), .16 * puff(t, .17, 1., .07) - .16 * puff(t, .36, 1., .09), .28 * j, .05 + .4 * j)
BRACE = dict(AIM, hip=(.0, -.21, .07), hipR=(-.50, .16, 0), chestR=(-.48, .36, .03), headR=(-.02, .16, .03), footL=((.02, 0, .34), .05, 0), butt=((.0, .010, .0), (.07, -.24, 1.)))
BOOM = dict(KICK, hip=(-.02, -.02, -.20), hipR=(-.56, -.24, .0), chestR=(-.70, -.42, .05), headR=(-.10, .02, .0), footL=((.05, .16, .36), .05, -.50), footR=((-.12, .05, -.22), -.75, .10), butt=((-.01, .0, -.060), (.05, .85, .70)))
ALOFT = dict(KICK, hip=(.0, .08, -.10), hipR=(-.50, .16, .0), chestR=(-.56, .20, .03), headR=(-.05, .0, .0), footL=((.05, .34, .36), .05, -.45), footR=((-.13, .30, .06), -.60, -.10), butt=((-.01, .0, -.02), (.10, .40, .95)))
SKID = dict(READY, hip=(-.01, -.34, -.06), hipR=(-.50, .36, .0), chestR=(-.46, .52, .02), headR=(-.02, -.06, .0), footL=((.05, 0, .42), .05, 0), footR=((-.15, 0, -.34), -.90, 0), butt=((-.015, -.020, .0), (.13, -.18, 1.)))
def blast(t):   # a double charge. It goes off at .20 and throws him off his feet: the game moves him back from then until he comes down at .46, and he skids on a little
    k = keys(t, [(0, READY), (.13, BRACE, .7), (.20, BRACE), (.245, BOOM, .5), (.345, ALOFT), (.46, SKID, 1.4), (.58, SKID), (.84, READY)]); j = puff(t, .24, 1., .04); add(k, 'headR', 0, -.14 * j, .04 * j); add(k, 'hip', 0, -.03 * puff(t, .50, 1., .035), 0)
    k['claw'] = (.66 + .12 * sst(.1, .2, t) * sst(.6, .4, t), 1.02); k['plume'] = (.45 * sst(.20, .27, t) * sst(.52, .44, t) - .22 * puff(t, .54, 1., .07), 0); return drape(k, .05 - .22 * sst(.20, .27, t) * sst(.50, .42, t) + .20 * puff(t, .54, 1., .07), 0, -.35 * sst(.20, .27, t) * sst(.50, .42, t) + .3 * puff(t, .54, 1., .08), .05 - .3 * sst(.20, .27, t) * sst(.50, .42, t))
ASIDE = dict(pole=((-.475, 1.060, -.060), (-.18, -.50, .85)), edge=(.2, .80, .52), poleR=(-1., -.5, -.5))   # the gun held back, out of the paw's way
WIND = dict(FREE, hip=(.02, -.16, -.07), hipR=(.02, .06, .0), chestR=(.52, .08, -.06), headR=(-.06, .05, .0), footL=((.03, 0, .22), .15, 0), plantL=((.800, 1.480, -.200), (.62, .62, -.48), (.50, .10, .86), (.5, -.9, -.4)), claw=(.10, .45), **ASIDE)
RAKE = dict(WIND, hip=(.03, -.19, .08), hipR=(-.36, .14, .0), chestR=(-.20, .24, .02), headR=(-.02, .12, .0), footL=((.03, 0, .36), .05, 0), plantL=((.440, 1.300, .740), (.40, .10, .91), (-.90, -.15, .40), (.9, -.7, -.1)), claw=(.05, .40))
ACROSS = dict(RAKE, hip=(.0, -.21, .10), hipR=(-.56, .16, .0), chestR=(-.82, .32, .0), headR=(.06, .10, .0), plantL=((-.160, 1.080, .760), (-.66, -.20, .72), (-.62, -.50, -.60), (.9, -.6, .2)), claw=(.35, .60))
PAST = dict(ACROSS, chestR=(-.92, .30, .0), plantL=((-.300, 1.020, .560), (-.90, -.20, .38), (-.25, -.45, -.85), (.8, -.6, .5)), claw=(.45, .65))
def swipe(t):   # the wolf's arm does what it likes best: one wide sweep from his left to his right. The claws are straight in front of him at .20
    k = keys(t, [(0, held(READY, 'L')), (.12, WIND, .7), (.20, RAKE, 1.5), (.26, ACROSS, .8), (.34, PAST, .6), (.42, PAST), (.68, held(READY, 'L'))]); j = puff(t, .24, 1., .06); k['plume'] = (.20 * puff(t, .34, 1., .07), .26 * j - .16 * puff(t, .12, 1., .06)); return drape(k, .04 + .12 * puff(t, .32, 1., .08), .20 * puff(t, .12, 1., .06) - .30 * j, .14 * j, .05 + .3 * j)
def stun(t):
    a = t / 1.2 * 2 * pi; s, c = np.sin(a), np.cos(a); k = dict(FREE, hip=(.09 * c, -.16, .05 * s), hipR=(-.15, .08, .08 * c), chestR=(-.10 + .18 * s, .36, .18 * c), headR=(.36 * np.sin(a + .5), .48, .30 * np.cos(a + .5)), footL=((.07, 0, .13), .30, 0), footR=((-.07, 0, -.15), -.55, 0), pole=((-.40 + .05 * c, 1.02, .26 + .04 * s), (.10 + .10 * c, -.62, .75)), plantL=((.50 + .07 * c, 1.03 + .03 * s, .20 + .05 * s), (.10, -.95, .30 + .15 * s), (-1., -.05, .25), (.6, 0, -1.)), claw=(.35 + .15 * s, .5 + .2 * c)); k['plume'] = (.18 * s, .16 * c); return drape(k, .04, .10 * c, .12 * s, .05)
DROP = dict(pole=((-.78, .055, .42), (.42, .03, .90)), edge=(.95, .2, -.4))
HIT = dict(FREE, hip=(.02, -.07, -.16), hipR=(-.30, -.16, .03), chestR=(-.20, -.38, .08), headR=(.10, -.42, .10), footL=((.02, .05, .20), .10, -.35), footR=((-.08, 0, -.36), -.55, 0), pole=((-.42, 1.18, .22), (-.25, .55, .75)), plantL=((.66, 1.36, .28), (.75, .55, .35), (-.2, -.4, 1.), (.4, -1., -.2)), plantR=((-.50, 1.22, .18), (-.6, .1, .8), (.3, .3, 1.), (-.8, -.6, -.2)), claw=(-.10, .15))
SIT = dict(HIT, hip=(.0, -.74, -.46), hipR=(-.10, -.60, .0), chestR=(-.05, -.50, .05), headR=(.05, .10, .05), footL=((.04, -.02, .30), .25, -.55), footR=((-.05, -.02, .18), -.30, -.60), pole=((-.66, .50, .42), (.10, -.30, .90)), plantL=((.50, .98, .02), (.25, .90, .40), (-.3, -.1, 1.), (1., -.4, -.2)), plantR=((-.50, .14, -.66), (-.5, -.15, -.5), (0, -1., 0), (-.6, 0, -.8)), claw=(.1, .5))
BACK = dict(SIT, hip=(.0, -.945, -.42), hipR=(.02, -1.50, .02), chestR=(.05, -1.50, .04), headR=(.20, -1.28, .10), footL=((.10, -.045, .42), .45, -1.25), footR=((-.08, -.045, .36), -.55, -1.20), plantL=((.38, .80, -.82), (-.10, .97, .15), (-.2, -.15, 1.), (1., -.2, .3)), plantR=((-.80, .085, -.66), (-.90, -.02, .42), (.1, 1., .1), (-.3, .2, -1.)), claw=(.35, .6), **DROP)
LAST = dict(BACK, headR=(.42, -1.34, .05), plantL=((.86, .110, -.60), (.92, -.05, .38), (.05, 1., .05), (.3, .3, -1.)), claw=(.50, .75))
def die(t):   # thrown back off his feet; the gun falls; he lies still, and only the arm still reaches up, claws at the air and drops
    k = keys(t, [(0, held(READY)), (.10, HIT, .6), (.24, dict(HIT, hip=(.02, -.22, -.34))), (.50, SIT, 1.7), (.74, BACK, 1.5), (1.20, BACK), (1.52, LAST, 2.2), (3, LAST)]); b = t - .74; c = t - 1.52; add(k, 'hip', 0, .045 * abs(np.sin(b * 16)) * np.exp(-b * 9) * (b > 0), 0); add(k, 'headR', 0, puff(t, .80, .20, .05), 0)
    reach = sst(.70, .86, t) * sst(1.30, 1.15, t); k['claw'] = tuple(v + d * reach * np.sin((t - .8) * 17) for v, d in zip(k['claw'], (.45, .45))); shift(k, 'plantL', (.02 * reach * np.sin(t * 20), .05 * abs(np.sin(c * 14)) * np.exp(-c * 10) * (c > 0), 0)); k['plume'] = (.3 * puff(t, .78, 1., .07), 0); return drape(k, .10 * sst(.1, .5, t), 0, .25 * puff(t, .5, 1., .12), .4 * puff(t, .45, 1., .12))
GRASP = dict(FREE, hip=(-.02, -.20, -.02), hipR=(-.10, .22, .03), chestR=(-.05, .52, -.06), headR=(.25, .62, .10), footL=((.06, 0, .16), .25, 0), footR=((-.06, 0, -.16), -.45, 0), pole=((-.62, .60, .30), (-.10, -.85, .50)), plantL=((.300, 1.020, .480), (-.55, -.25, .80), (-.40, -.80, -.45), (1., .1, -.3)), plantR=((.060, 1.180, .400), (.85, -.10, .50), (.30, -.60, -.75), (-1., -.3, .1)), claw=(.95, 1.0))
BURST = dict(GRASP, hip=(.0, -.34, -.08), hipR=(.0, .55, .0), chestR=(.0, .98, .0), headR=(.0, 1.15, .0), footL=((.10, 0, .16), .35, 0), footR=((-.10, 0, -.10), -.35, 0), plantL=((.560, .740, .420), (.10, -.80, .60), (-.60, -.50, -.5), (1., .5, -.5)), plantR=((-.540, .760, .400), (-.10, -.80, .60), (.60, -.50, -.5), (-1., .5, -.5)), claw=(-.10, .55), **DROP)
def change(t):   # it takes him: he grips the arm, doubles over, and at .55 it has to be the werewolf that stands there (rise, in werewolf_moves.py, begins where this ends)
    k = keys(t, [(0, held(READY)), (.20, GRASP, .7), (.34, GRASP), (.55, BURST, 1.3), (1, BURST)]); s = np.sin(t * 2 * pi * 15) * sst(.10, .45, t); add(k, 'chestR', .03 * s, .02 * s, 0); add(k, 'headR', -.04 * s, .03 * s, 0); shift(k, 'plantL', (.008 * s, .010 * s, 0)); k['claw'] = tuple(v + .12 * s for v in k['claw']); k['plume'] = (.10 * s, 0); return drape(k, .05 + .15 * sst(.3, .55, t), .03 * s, -.5 * sst(.1, .5, t), .1 * sst(.1, .5, t))
def clip(f): return lambda t: fit(f(t))
PAW = dict(STAND, hip=(-.03, -.02, 0), chestR=(.02, -.04, .02), headR=(-.18, .10, .03), pole=((-.330, 1.190, .230), (-.20, .78, -.58)), edge=(-.1, .6, .8), poleR=(-.9, -.6, -.3), plantL=((.245, 1.455, .400), (-.10, .96, .16), (-.62, .10, .78), (1., -.7, -.1)), claw=(.25, .35))
def streak(t):   # the gun goes up on his shoulder; the paw comes up beside his face by itself, and this time he lets it
    k = keys(t, [(0, STAND), (.10, STAND), (.60, PAW), (9., PAW)]); s = t - .8; w = pi * s; q = s % 2 if s > 0 else 0.; on = sst(.4, .7, np.float64(t)); grip = sst(.55, .80, np.float64(q)) * sst(1.60, 1.25, np.float64(q)); f, u = k['claw']; k['claw'] = (f + (.12 * np.sin(3 * w) * (1 - grip) + .55 * grip) * on, u + (.14 * np.sin(3 * w - .7) * (1 - grip) + .60 * grip) * on); tw = .5 * grip * np.sin(q * 2 * pi * 8)
    shift(k, 'plantL', (.010 * np.sin(w) * on, .014 * np.sin(2 * w) * on + .004 * tw, -.02 * grip), (.06 * np.sin(w) + .04 * tw, 0, .10 * grip)); add(k, 'hip', .010 * np.sin(w), .005 * np.sin(2 * w), 0); add(k, 'chestR', .03 * np.sin(w), -.018 * np.sin(2 * w), 0); add(k, 'headR', .05 * np.sin(w) + .08 * grip, .08 * grip, .05 * np.sin(w) - .05 * grip); k['plume'] = (.06 * np.sin(2 * w), .06 * np.sin(w)); return drape(k, .015 * np.sin(w), .02 * np.sin(w), .03 * np.sin(w), .03 * np.sin(2 * w))
CLIPS = dict(idle=(7.2, 30, clip(idle)), ready=(1.3, 30, clip(ready)), walk=(RUN, 60, clip(walk)), attack=(.66, 60, clip(attack)), ability_q=(.70, 60, clip(throw)), ability_w=(.84, 60, clip(blast)), ability_e=(.68, 60, clip(swipe)), ability_r=(.60, 60, clip(change)), stun=(1.2, 30, clip(stun)), streak=(2.8, 30, clip(streak)), die=(1.7, 60, clip(die)))
