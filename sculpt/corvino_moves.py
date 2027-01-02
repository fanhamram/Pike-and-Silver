"""The papal guardsman's animations. He has stood guard at a door half his life. At rest he is a sentry: the musket grounded beside his foot, his left hand on his sword, and nothing moves but his
head and the bag on his chest, which fills and sinks with every breath he takes through the mask. He goes at the double with the musket sloped on his shoulder, upright as on parade, and holds
his sword still with his left hand. In a fight he has the gun levelled at the hip. He fires twice, one lock and then the other, and leans into it: the first shot rocks him, the second drives him back.
Each lock's dog drops onto its wheel just before its shot (DogA, DogB). His cape is never posed by hand: it is a small piece of cloth that hangs from his shoulders, falls, drags in the wind he runs
into, and lies over his legs, his sword and the ground (hang). Everything here is given in the figure's own space, in metres, with the ground at 0."""
from rig import *
from corvino import S, own, DOG, CAPE_U, CAPE_V, cape_at, cape_fold
from common import joints, kit
import human
MAN = human.Body(S); TALL = 2.155; PACE = 325 / (172 / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at
J = joints(S); UP = J['hips'][1] - .98; BUTT = .44   # how far the butt is behind the right hand's place on the gun
def body(k):
    "where his hips and his chest are in a pose, and how they are turned"
    R, X = turn(*k['hipR']), J['hips'] + A(k['hip'], float); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return R, X, c, X + R @ (J['spine'] - J['hips']) + mid @ (J['chest'] - J['spine'])
HILT, GRIP = A([.233, 1.089 + UP, .105]), nrm(A([-.24, .80, .55]))   # the grip of his sword, and along it
def fit(k):
    "turns a pose given in the figure's space into what rig.py wants"
    k = dict(k); R, H, c, X = body(k); on = lambda v: tuple(c.T @ (A(v, float) - X) + J['chest'] - [0, UP, 0]); p, d, u = k.pop('gun'); k['hal'] = (on(p), tuple(c.T @ nrm(A(d, float))), tuple(c.T @ A(u, float))); k.setdefault('rg', 0.); k.setdefault('lg', .46); sw = k.get('Sword', (0, 0, 0))
    h = k.pop('hilt', 0.)   # his left hand on his sword, wherever his hips take it
    if h: k['freeL'] = on(H + R @ (HILT - J['hips'])); k['axL'] = tuple(c.T @ (R @ GRIP))
    for s in 'LR':
        if 'hand' + s in k: p, a = k.pop('hand' + s); k['free' + s] = on(p); k['ax' + s] = tuple(c.T @ nrm(A(a, float)))
    b = k.get('Bag', (0, 0, 0)); lean = k['chestR'][1]; k['Bag'] = (b[0], b[1] - max(lean, 0) * .9 - .02, b[2] - k['chestR'][2] * .8); k['Breath'] = (0, -.05 - .34 * k.pop('air', .3), 0); k['Sword'] = sw; return k
def feet(l, r): return dict(footL=l, footR=r)
def grounded(x, z, lean=(0, 0), rg=.80):
    "the musket standing on its butt at that place on the ground, held near the top"
    d = nrm(A([lean[0], 1., lean[1]])); return dict(gun=(tuple(A([x, .004, z]) + d * (BUTT + rg)), tuple(d), (-.80, 0, -.60)), rg=rg)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def dogs(k, a, b): k['DogA'], k['DogB'] = (0, 0, -.86 * a), (0, 0, -.86 * b); return k

GUARD = dict(grounded(-.415, .130, (.035, -.010)), hilt=1., hip=(.015, -.012, 0), hipR=(-.06, -.02, 0), chestR=(-.04, -.07, 0), headR=(.02, .02, 0), poleR=(-.9, -.55, -.35), poleL=(.9, -.35, -.75), **feet(((.0, 0, .06), .32, 0), ((-.01, 0, -.03), -.42, 0)))
HIP = dict(gun=((-.165, 1.165, .070), (.10, -.03, 1.), (-.12, 1., 0)), lg=.43, hip=(0, -.100, .01), hipR=(-.42, .06, 0), chestR=(-.66, .15, 0), headR=(-.06, .04, 0), poleR=(-.9, -.1, -.9), poleL=(.55, -.9, .1), air=.4, **feet(((.03, 0, .20), .10, 0), ((-.07, 0, -.22), -.80, 0)))
AIM = dict(gun=((-.092, 1.568, .350), (.0, -.012, 1.), (0, 1., 0)), lg=.46, hip=(.01, -.105, .050), hipR=(-.52, .08, 0), chestR=(-.86, .13, .02), headR=(-.14, .16, .22), poleR=(-.9, -.30, -.1), poleL=(.35, -1., .1), air=1., **feet(((.03, 0, .26), .05, 0), ((-.10, 0, -.28), -.85, 0)))
KICK1 = dict(AIM, gun=((-.098, 1.584, .290), (.0, .090, 1.), (0, 1., -.05)), hip=(.0, -.090, .010), chestR=(-.94, .02, .03), headR=(-.15, .08, .20), air=.5)
KICK2 = dict(AIM, gun=((-.106, 1.608, .205), (.02, .300, 1.), (0, 1., -.2)), hip=(-.01, -.065, -.085), hipR=(-.60, -.04, 0), chestR=(-1.04, -.16, .04), headR=(-.18, -.05, .16), air=.0, **feet(((.03, .025, .26), .05, -.20), ((-.10, 0, -.30), -.85, 0)))
REEL = dict(grounded(-.44, .26, (.16, -.10), .74), hip=(-.02, -.10, -.03), hipR=(-.15, .05, 0), chestR=(-.20, .22, .05), headR=(.05, .30, .1), handL=((.36, 1.10, .22), (.2, .3, 1.)), poleR=(-.9, -.5, -.3), poleL=(.9, -.5, -.5), **feet(((.04, 0, .12), .30, 0), ((-.05, 0, -.12), -.50, 0)))
STRUCK = dict(REEL, hip=(0, -.06, -.14), hipR=(-.05, -.14, 0), chestR=(.20, -.34, .06), headR=(.25, -.55, .10), handL=((.52, 1.50, .24), (.3, .8, .3)), **feet(((.02, .04, .16), .30, -.25), ((-.05, 0, -.22), -.50, 0)))
KNEES = dict(REEL, **dict(grounded(-.44, .34, (.05, -.06), .46), hip=(0, -.56, -.02), hipR=(-.05, .10, 0), chestR=(-.10, .34, .04), headR=(.0, .62, .05), handL=((.30, .78, .36), (.3, -.5, 1.)), air=.05, **feet(((.02, .02, -.34), .12, 1.30), ((-.02, .02, -.40), -.12, 1.30))))
PRONE = dict(KNEES, hip=(.02, -.890, .10), hipR=(.05, 1.44, .05), chestR=(.10, 1.50, .06), headR=(.95, 1.38, .25), handL=((.58, .06, .22), (-.2, .05, -1.)), handR=((-.58, .05, 1.00), (-.3, .05, 1.)), poleL=(.9, .25, -.2), poleR=(-.9, .25, -.2), Sword=(0, -.66, .22), Flask=(0, -.1, .1), air=0., **feet(((.05, -.030, -.70), .25, 1.52), ((-.06, -.030, -.74), -.35, 1.50)))

# both barrels from the hip, low and wide, because no shoulder would stand it
BRACE = dict(HIP, gun=((-.215, 1.060, .030), (.16, .030, 1.), (-.10, 1., 0)), hip=(-.01, -.215, .060), hipR=(-.50, .12, 0), chestR=(-.74, .30, .02), headR=(.02, -.14, .04), poleR=(-.9, .1, -.9), poleL=(.7, -.9, .1), air=1., **feet(((.10, 0, .36), .15, 0), ((-.16, 0, -.34), -.95, 0)))
BLAST = dict(BRACE, gun=((-.240, 1.190, -.130), (.10, .880, 1.), (-.05, 1., -.80)), hip=(-.03, -.120, -.190), hipR=(-.66, -.14, 0), chestR=(-1.02, -.30, .06), headR=(-.02, .04, .05), air=.0, **feet(((.10, .070, .22), .15, -.42), ((-.16, 0, -.40), -.95, 0)))
# the musket hangs from his right hand while the left is busy
SPARE = dict(HIP, gun=((-.330, 1.030, .060), (-.06, .30, 1.), (-.25, 1., -.30)), hipR=(-.20, .05, 0), poleR=(-.9, .1, -.9), poleL=(.9, -.5, -.3))
REACH = dict(SPARE, handL=((.300, 1.010, .070), (-.3, -.8, .3)), hip=(.02, -.110, .0), chestR=(-.10, .18, -.04), headR=(-.08, .10, 0))
WIND = dict(SPARE, gun=((-.340, 1.080, .220), (-.10, .22, 1.), (-.25, 1., -.25)), handL=((.440, 1.700, -.300), (.2, .7, -.8)), hip=(.03, -.090, -.080), hipR=(.20, -.05, 0), chestR=(.56, -.14, -.10), headR=(-.55, .04, .06), air=1., **feet(((.05, 0, -.12), .55, 0), ((-.07, .030, .18), -.10, -.20)))
THROWN = dict(SPARE, gun=((-.370, 1.060, -.100), (-.28, .22, 1.), (-.25, 1., -.25)), handL=((.170, 1.700, .640), (-.1, .1, 1.)), hip=(-.01, -.120, .100), hipR=(-.36, .10, 0), chestR=(-.70, .26, .06), headR=(.44, -.06, 0), air=.2, **feet(((.05, .030, -.18), .30, .45), ((-.07, 0, .26), -.20, 0)))
AFTER = dict(THROWN, handL=((-.020, 1.160, .560), (-.4, -.6, .8)), chestR=(-.86, .36, .06), headR=(.60, -.14, 0))
# a handful of powder drawn across the burning match, and his face turned from it
CUP = dict(SPARE, gun=((-.330, 1.090, .030), (-.02, .34, 1.), (-.25, 1., -.30)), handL=((-.120, 1.130, .330), (-.9, .1, .5)), hip=(-.01, -.130, -.010), hipR=(-.40, .08, 0), chestR=(-.66, .22, .02), headR=(.34, .06, 0), air=1., **feet(((.04, 0, .22), .10, 0), ((-.09, 0, -.24), -.85, 0)))
FLARE = dict(SPARE, gun=((-.360, 1.060, -.110), (-.22, .30, 1.), (-.25, 1., -.30)), handL=((.380, 1.480, .560), (.5, .2, .9)), hip=(.02, -.120, .070), hipR=(-.10, .06, 0), chestR=(.18, .06, -.04), headR=(.42, .30, .16), air=.0, **feet(((.06, 0, .32), .25, 0), ((-.09, 0, -.26), -.75, 0)))
SPENT = dict(FLARE, handL=((.560, 1.300, .300), (.9, -.1, .5)), chestR=(.36, -.02, -.06), headR=(.24, .24, .14))
# the musket upright before his face, as at mass, and his brow against the barrels
VOW = dict(GUARD, hilt=0., gun=((-.050, 1.185, .360), (.02, 1., -.045), (0, .045, 1.)), rg=0., lg=.43, hip=(0, -.030, .0), hipR=(0., 0., 0), chestR=(0., .04, 0), headR=(0., .30, 0), poleR=(-.9, -.8, -.1), poleL=(.9, -.8, -.1), air=.15, **feet(((-.02, 0, .03), .16, 0), ((.02, 0, .0), -.16, 0)))
LIFT = dict(VOW, gun=((-.050, 1.300, .345), (.02, 1., -.030), (0, .030, 1.)), hip=(0, .0, .0), chestR=(0., -.10, 0), headR=(0., -.16, 0), air=1.1)
KICK3 = dict(KICK2, gun=((-.110, 1.640, .150), (.03, .520, 1.), (0, 1., -.45)), hip=(-.02, -.060, -.150), hipR=(-.64, -.10, 0), chestR=(-1.10, -.28, .05), headR=(-.16, -.02, .14), **feet(((.03, .060, .18), .05, -.35), ((-.10, 0, -.34), -.85, 0)))

def breathe(t, T): return .5 - .5 * np.cos(2 * pi * t / T)   # in through the mask, and out into the bag
def idle(t):   # he looks left down the road, then right, and once he looks down at his locks. Only his head does it
    T = 7.5; b = breathe(t, 2.5); k = dict(GUARD, air=.10 + .95 * b); look = go(t, (.9, .45, .70), (2.5, .55, -1.25), (4.1, .45, .55)); down = go(t, (4.9, .35, 1.), (6.1, .4, -1.)); add(k, 'headR', look - .30 * down, .34 * down - .02 * b, -.05 * look); w = np.sin(2 * pi * t / T)
    add(k, 'chestR', .07 * look - .03 * down, -.030 * (1 - b) + .03 * down, 0); add(k, 'hip', .006 * w, .004 * (1 - b), 0); k['Bag'] = (0, 0, .03 * np.sin(2 * pi * t / 2.5 + 1)); return fit(k)
def ready(t): w = t / 1.2 * 2 * pi; b = np.sin(w); k = dict(HIP, air=.5 - .5 * np.cos(w)); add(k, 'hip', 0, .010 * np.cos(w), .006 * b); add(k, 'chestR', .02 * b, .015 * np.cos(w), 0); p, d, u = k['gun']; k['gun'] = ((p[0], p[1] + .010 * np.cos(w - .4), p[2] + .006 * b), (d[0], d[1] + .012 * b, d[2]), u); return fit(k)
RUN = MAN.time('run', PACE)
def walk(t):   # at the double: a real man's run under a body held as on parade
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; k = MAN.legs(p, wide=1.15, ahead=.03, lift=.85, low=.03); h = k['hip']; k['hip'] = (0, -.05 + .70 * (h[1] + .05), 0); r = k['hipR']; k['hipR'] = (1.1 * r[0], .35 * r[1] + .05, .9 * r[2]); c = p['chestR']
    k['chestR'] = (.02 + .55 * c[0], .085 + .5 * (c[1] - .2), .5 * c[2]); k['headR'] = (.04 * np.sin(ph), .03 + .02 * np.cos(2 * ph), .02 * np.sin(ph)); R, H, ch, X = body(k); d = ch @ nrm(A([-.10, .80, -.60])); rest = X + ch @ (A([-.275, 1.735 - .010 * np.cos(2 * ph + .5), .015]) - J['chest'])   # where it lies on his shoulder
    k.update(gun=(tuple(rest - d * .44), tuple(d), tuple(ch @ A([-1., .15, .2]))), rg=0., hilt=1., poleR=(-.55, -1., -.15), poleL=(.8, -.2, -.9), air=.5 + .5 * np.cos(ph - .5)); k['Bag'] = (0, -.16 - .13 * np.cos(2 * ph + .4), .16 * np.sin(ph + .6)); k['Sword'] = (0, .10 * np.sin(2 * ph), .05 * np.sin(ph)); k['Flask'] = (0, .18 * np.sin(2 * ph + .8), -.10 + .10 * np.sin(ph)); return fit(k)
def attack(t):   # the shots are at .20 and .36
    k = keys(t, [(0, HIP), (.13, AIM, .6), (.20, AIM), (.232, KICK1, .5), (.33, AIM), (.36, AIM), (.395, KICK2, .5), (.56, lerp(KICK2, AIM, .75)), (.68, AIM), (.95, HIP)]); k['Bag'] = (0, puff(t, .25, -.35, .05) + puff(t, .42, -.60, .07), 0); k['Flask'] = (0, puff(t, .42, .3, .08), 0)
    return fit(dogs(k, go(t, (.10, .07, 1.), (.66, .12, -1.)), go(t, (.25, .07, 1.), (.76, .12, -1.))))
def both(t):   # both locks at once, at .32. It throws the muzzle at the sky and him back onto his heel
    k = keys(t, [(0, HIP), (.18, BRACE, .7), (.32, dict(BRACE, hip=(-.01, -.230, .070))), (.362, BLAST, .45), (.44, lerp(BLAST, BRACE, .10)), (.66, lerp(BRACE, HIP, .45)), (.92, HIP)]); k['Bag'] = (0, puff(t, .40, -.75, .08), .2 * puff(t, .55, 1., .10)); k['Flask'] = (0, puff(t, .42, .45, .09), 0); add(k, 'Sword', 0, puff(t, .44, -.25, .10), 0)
    a = go(t, (.12, .08, 1.), (.68, .14, -1.)); return fit(dogs(k, a, a))
def pot(t):   # out of his satchel, back over the shoulder, and away at .26
    k = keys(t, [(0, dict(SPARE, handL=((.24, 1.17, .36), (.1, .2, 1.)))), (.07, REACH, .8), (.17, WIND, .8), (.26, THROWN, .6), (.38, AFTER), (.52, lerp(AFTER, REACH, .5)), (.71, dict(SPARE, handL=((.24, 1.17, .36), (.1, .2, 1.))))]); k['Bag'] = (0, puff(t, .30, -.4, .08), .15 * puff(t, .36, 1., .10)); return fit(k)
def flash(t):   # powder swept across the match, alight at .20
    k = keys(t, [(0, dict(SPARE, handL=((.24, 1.17, .36), (.1, .2, 1.)))), (.11, CUP, .8), (.20, FLARE, .7), (.32, SPENT), (.45, lerp(SPENT, SPARE | dict(handL=((.24, 1.17, .36), (.1, .2, 1.))), .4)), (.70, dict(SPARE, handL=((.24, 1.17, .36), (.1, .2, 1.))))]); k['Bag'] = (0, puff(t, .24, -.5, .07), 0)
    return fit(dogs(k, puff(t, .17, 1., .05), 0))
def bless(t):   # a prayer with the gun for a candle, and one shot at .80
    k = keys(t, [(0, HIP), (.20, VOW, .8), (.40, VOW), (.52, LIFT), (.70, AIM, .8), (.80, AIM), (.842, KICK3, .45), (.94, lerp(KICK3, AIM, .12)), (1.18, AIM), (1.28, AIM), (1.50, HIP)]); k['Bag'] = (0, puff(t, .88, -.8, .09), 0); k['Flask'] = (0, puff(t, .90, .4, .09), 0)
    return fit(dogs(k, go(t, (.62, .10, 1.), (1.24, .14, -1.)), 0))
def stun(t):   # he hangs on to the musket and goes round it
    a = t / 1.2 * 2 * pi; k = dict(REEL); add(k, 'hip', .07 * np.cos(a), -.02, .05 * np.sin(a)); add(k, 'chestR', .16 * np.sin(a), .05 * np.cos(a), .16 * np.cos(a)); add(k, 'headR', .36 * np.sin(a + .5), .05, .32 * np.cos(a + .5)); add(k, 'hipR', 0, 0, .07 * np.cos(a)); k['handL'] = ((.36 + .08 * np.cos(a), 1.10, .22 + .08 * np.sin(a)), (.2, .3, 1.)); k['Bag'] = (0, .1 * np.sin(a), .2 * np.cos(a)); k['air'] = .2; return fit(k)
def die(t):   # struck, down on his knees with the musket for a crutch, one last breath, and over on his face
    k = keys(t, [(0, GUARD), (.14, dict(STRUCK, **{}), .6), (.24, STRUCK), (.52, KNEES, 1.7), (.78, dict(KNEES, chestR=(-.06, .42, .05), headR=(.05, .75, .05), air=.0)), (1.08, PRONE, 2.2), (2., PRONE)]); b = t - 1.08; add(k, 'hip', 0, .035 * abs(np.sin(b * 15)) * np.exp(-b * 9) * (b > 0), 0); k['air'] = .9 * np.exp(-((t - .60) / .10) ** 2) * (t < 1.)
    u = np.clip((t - .80) / .34, 0, 1); fall = u * u
    at, r, mid = A([-.84, .075 + .04 * abs(np.sin(max(t - 1.14, 0) * 16)) * np.exp(-max(t - 1.14, 0) * 8), .52]), turn(-.5) @ turn(0, pi / 2, 0) @ turn(-pi / 2, 0, 0), A([0, .35, 0.])
    if u > 0: k['loose'] = dict(Weapon=(at, r, fall, mid), DogA=(at, r, fall, mid - DOG[0]), DogB=(at, r, fall, mid - DOG[1]))
    return fit(k)

# ---------------------------------------------------------------- the cape
def _rig():
    K = kit(S, own); G = {}
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); W = J['wrist'] * m; a = nrm(W - J['elbow'] * m); u = A([0, .15, 1.]); q = nrm(u - a * (a @ u)); G[s] = (W + a * .088 * S['hand'], a, q, np.cross(a, q) * x)
    return Rig(dict(bones=K.bones, grips=G))
RIG = _rig(); RJ = RIG.J; PIN = A([[cape_at(u, v) for u in CAPE_U] for v in CAPE_V])   # five rows of three points: the strings of bones
# what it must lie on: the bone, from where to where, how thick there and there. The body's are set forward, so that the cloth is always pushed out at his back
_m = lambda p, x: p * A([x, 1, 1]); g0 = A([.246, 1.159, .075]); sd_ = nrm(A([.24, -.80, -.55]))
SOLID = [('Chest', A([0, 1.56, .07]), A([0, 1.44, .07]), .250, .268), ('Spine', A([0, 1.36, .07]), A([0, 1.24, .07]), .266, .286), ('Hips', A([0, 1.20, .07]), A([0, 1.00, .07]), .288, .260), ('Sword', g0, g0 + sd_ * .69, .028, .024), ('Weapon', A([-.02, -.43, 0.]), A([0, -.14, 0.]), .072, .050), ('Weapon', A([0, -.14, 0.]), A([0, .9, 0.]), .050, .035)]
for _s, _x in (('L', 1), ('R', -1)): SOLID += [('Thigh.' + _s, _m(J['thigh'], _x), _m(J['knee'], _x), .126, .100), ('Shin.' + _s, _m(J['knee'], _x), _m(J['ankle'], _x), .096, .060), ('Foot.' + _s, _m(J['ankle'], _x) - [0, .03, .05], _m(J['ankle'], _x) + [0, -.05, .12], .065, .050), ('UpperArm.' + _s, _m(J['shoulder'], _x), _m(J['elbow'], _x), .085, .082), ('Forearm.' + _s, _m(J['elbow'], _x), _m(J['wrist'], _x), .078, .050)]
def _links():
    "pairs of points, how far apart they are at rest, and how much nearer they may come. In groups in which no point comes twice"
    i = lambda r, c: r * 3 + c; G = [[(i(r, c), i(r + 1, c), 1.) for r in range(e, 4, 2) for c in range(3)] for e in (0, 1)] + [[(i(r, c), i(r, c + 1), .86) for r in range(1, 5)] for c in (0, 1)] + [[(i(r, 0), i(r, 2), .74) for r in range(1, 5)]] + [[(i(r, c), i(r + 1, c + d), .88) for r in range(e, 4, 2)] for e in (0, 1) for c, d in ((0, 1), (1, 1), (1, -1), (2, -1))] + [[(i(r, c), i(r + 2, c), .90) for c in range(3)] for r in range(3)]
    Q = PIN.reshape(-1, 3); return [(A([g[0] for g in q]), A([g[1] for g in q]), A([np.linalg.norm(Q[g[0]] - Q[g[1]]) for g in q]), A([g[2] for g in q])) for q in G]
LINKS = _links(); FREE = (np.arange(15) >= 3) * 1.
def _spots():
    "places all over the cloth, each between four of the points, and how thick it is there with its folds"
    W, T = [], []
    for r in np.linspace(0, 4, 17)[2:]:
        for c in np.linspace(0, 2, 7): i, j = min(int(r), 3), min(int(c), 1); a, b = r - i, c - j; w = np.zeros(15); w[i * 3 + j] += (1 - a) * (1 - b); w[i * 3 + j + 1] += (1 - a) * b; w[i * 3 + 3 + j] += a * (1 - b); w[i * 3 + 4 + j] += a * b; W.append(w); T.append(.014 + .030 * prof(A([CAPE_V[i] + a * (CAPE_V[i + 1] - CAPE_V[i])]), [(.1, .1), (.5, .5), (1., 1.)])[0])
    return A(W), A(T)
SPOT, THICK = _spots()
def _frame(d, x): y = -d / np.linalg.norm(d, axis=-1, keepdims=True); x = x - y * (x * y).sum(-1, keepdims=True); x = x / np.linalg.norm(x, axis=-1, keepdims=True); return np.stack([x, y, np.cross(x, y)], -1)
def _strings(P):
    "the turn of every bone of the cape, from where the points are: [four along, three strings]"
    a = np.stack([P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], P[:, 2] - P[:, 1]], 1); return _frame(P[1:] - P[:-1], -(a[1:] + a[:-1]))
REST0 = _strings(PIN)
def hang(clip, T, loop=False, head=0., air=.0, settle=0., fps=60):
    "lets the cape hang, drag and fall through a whole clip. head: metres a second he runs. air: how much the wind stirs it. settle: from when on it comes to rest before the clip ends. Gives the turns of its bones at a moment"
    n = max(8, int(round(T * fps))); ts = np.linspace(0, T, n + 1); pose = [RIG.solve(clip(t)) for t in ts]; sub = 5; dt = T / n / sub
    top = A([[X['Chest'] + R['Chest'] @ (p - RJ['Chest']) for p in PIN[0]] for R, X in pose]); E0, E1 = [A([[X[b] + R[b] @ (A(q, float) - RJ[b]) for b, *e in SOLID for q in (e[k],)] for R, X in pose]) for k in (0, 1)]; r0, r1 = [A([e[k] for e in SOLID]) for k in (3, 4)]
    back = A([[R[b] @ A([0, 0, -1.]) if b in ('Chest', 'Spine', 'Hips') else A([0, 0, 0.]) for b, *_ in SOLID] for R, X in pose]); R, X = pose[0]; hp = lambda b, p: X[b] + R[b] @ (p - RJ[b]); P = A([hp('Chest', p) * (1 - k) + hp('Hips', p) * k for p, k in zip(PIN.reshape(-1, 3), np.repeat([0, .6, 1, 1, 1], 3))]); V = 0 * P; laps = []
    def step(s, t, drag, calm=0.):
        nonlocal P, V
        i = min(int(s), n - 1); f = s - i; at = lambda a: a[i] * (1 - f) + a[i + 1] * f; w = 2 * pi * t / T; row = np.repeat(np.arange(5), 3); col = np.tile(np.arange(3), 5) - 1.
        k = max(1, round(T / 1.9)) if loop else T / 1.9; gust = air * np.stack([.55 * np.sin(k * w - row * .7), .0 * row, -.45 + 1.0 * np.sin(k * w * 1. - row * .9 + col * .8) + .35 * np.sin(2 * k * w - row * 1.3 - col)], 1)
        if head: gust = np.stack([.30 * np.sin(w - row * .9) + .10 * np.sin(3 * w - row), .55 + .45 * np.sin(2 * w - row * 1.15 + col * .5), -head * (1 + .16 * np.sin(2 * w - row * 1.2 + .8) + .10 * np.sin(3 * w + col * 1.7 - row))], 1)
        V = V + (A([0, -9.8, 0]) + drag * (gust - V)) * dt * FREE[:, None]; V *= np.exp(-calm * dt); Q = P + V * dt * FREE[:, None]; Q[:3] = at(top); a, b, bk = at(E0), at(E1), at(back); ab = b - a; L2 = (ab * ab).sum(1)
        for it in range(6):
            for p, q, l, lo in LINKS:
                d = Q[q] - Q[p]; m = np.linalg.norm(d, axis=1) + 1e-9; e = np.where(m > l, m - l, np.minimum(m - l * lo, 0)) / m * (1. if lo[0] == 1. else .7); wp, wq = FREE[p], FREE[q]; g = d * (e / np.maximum(wp + wq, 1))[:, None]; Q[p] += g * wp[:, None]; Q[q] -= g * wq[:, None]
            S_ = SPOT @ Q; d = S_[:, None] - a; u = np.clip((d * ab).sum(2) / L2, 0, 1); o = d - u[..., None] * ab; fwd = np.minimum((o * bk).sum(2), 0) * (np.abs(bk).sum(1) > 0); m = np.linalg.norm(o, axis=2) + 1e-9; deep = r0 + (r1 - r0) * u + THICK[:, None] - m; nn = o / m[..., None]
            turn_ = fwd < -.02; nn = np.where(turn_[..., None], nrm_(o - 1.6 * fwd[..., None] * bk), nn); j = deep.argmax(1); k_ = np.arange(len(j)); push = nn[k_, j] * np.maximum(deep[k_, j], 0)[:, None]; gy = np.maximum(.016 - S_[:, 1], 0); push[:, 1] += gy
            ww = SPOT * (np.abs(push).sum(1) > 0)[:, None]; Q += ((ww / np.maximum((ww * ww).sum(1, keepdims=True), .2)).T @ push) / np.maximum(ww.sum(0), 1.)[:, None] * FREE[:, None] * 1.0
        Vn = (Q - P) / dt; sp = np.linalg.norm(Vn, axis=1, keepdims=True); V = Vn * np.minimum(1, 9. / np.maximum(sp, 1e-9)); P = Q
    drag = 2.5 if head else 2.0
    for i in range(int(1.6 / dt) if not loop else int(.8 / dt)): step(0, 0, drag, 2.)   # hangs still first
    for lap in range(max(2, int(np.ceil(2.4 / T)) + 1) if loop else 1):
        rec = [P.copy()]
        for i in range(n * sub): step((i + 1) / sub, (i + 1) * dt, drag, .6); (i + 1) % sub == 0 and rec.append(P.copy())
        laps.append(A(rec))
    M = laps[-1]
    if loop: q = sst(.0, 1., np.linspace(0, 1, n + 1))[:, None, None]; M = M + (M[:1] - M[-1:]) * q   # the end of a lap joins its beginning
    if settle:
        for i in range(int(1.2 / dt)): step(n, T, drag, 4.)
        M = M + (P - M) * sst(settle, T, ts)[:, None, None]
    out = {}
    for c, nm in enumerate('LMR'): out.update({'Cape%s%d' % (nm, i + 1): [] for i in range(4)})
    for (R, X), P_ in zip(pose, M):
        F = _strings(P_.reshape(5, 3, 3))
        for c, nm in enumerate('LMR'):
            up = R['Chest']
            for i in range(4): w_ = F[i, c] @ REST0[i, c].T; out['Cape%s%d' % (nm, i + 1)].append(Ro.from_matrix(up.T @ w_)); up = w_
    out = {b: np.unwrap(A([r.as_euler('YXZ') for r in e]), axis=0) for b, e in out.items()}; return lambda t: {b: tuple(np.interp(t, ts, e[:, c]) for c in range(3)) for b, e in out.items()}
def nrm_(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def caped(clip, T, **k):
    "a clip with the cape on him"
    memo = []
    def f(t):
        if not memo: memo.append(hang(clip, T, **k))
        return dict(clip(t), **memo[0](t))
    return f
PRESENT = dict(VOW, gun=((-.245, 1.235, .325), (.0, 1., -.035), (0, .035, 1.)), lg=.40, hipR=(-.03, 0, 0), chestR=(-.05, -.07, 0), headR=(-.16, .0, 0))
BOW = dict(PRESENT, gun=((-.235, 1.165, .345), (.0, 1., .03), (0, -.03, 1.)), chestR=(-.03, .13, 0), headR=(.0, .46, 0), hip=(0, -.02, -.02))
def streak(t):   # he presents arms, bows over the gun, and then his eyes come up; through the mask one hears him breathe
    k = keys(t, [(0, GUARD), (.05, dict(PRESENT, hilt=0.)), (.25, PRESENT, .7), (.50, BOW), (.72, BOW), (1.05, PRESENT), (9., PRESENT)]); s = t - 1.2; w = pi * s; b = .5 - .5 * np.cos(w); k['air'] = .15 + .95 * b; k['hilt'] = 0.; add(k, 'hip', .006 * np.sin(w), .008 * b, 0); add(k, 'chestR', .02 * np.sin(w), -.045 * b, 0); add(k, 'headR', .07 * np.sin(w), .05 - .07 * b, .05 * np.sin(w)); p, d, u = k['gun']; k['gun'] = ((p[0], p[1] + .018 * b, p[2]), d, u); return fit(dogs(k, go(t, (.95, .07, 1.)), go(t, (1.06, .07, 1.))))
CAPES = ['Cape' + a + b for a in 'LMR' for b in '1234']
CLIPS = dict(idle=(7.5, 30, caped(idle, 7.5, loop=True, air=.9)), ready=(1.2, 30, caped(ready, 1.2, loop=True, air=.6)), walk=(RUN, 60, caped(walk, RUN, loop=True, head=PACE)), attack=(.95, 60, caped(attack, .95)), ability_q=(.92, 60, caped(both, .92)), ability_w=(.71, 60, caped(pot, .71)), ability_e=(.70, 60, caped(flash, .70)), ability_r=(1.50, 60, caped(bless, 1.50)), stun=(1.2, 30, caped(stun, 1.2, loop=True)), streak=(3.2, 30, rounded(caped(streak, 3.2, air=.7), 3.2, *CAPES)), die=(1.5, 60, caped(die, 1.5, settle=1.15)))
