"""The papal guardsman's animations. He has stood guard at a door half his life. At rest he is a sentry: the musket grounded beside his foot, his left hand on his sword, and nothing moves but his
head and the bag on his chest, which fills and sinks with every breath he takes through the mask. He goes at the double with the musket sloped on his shoulder, upright as on parade, and holds
his sword still with his left hand. In a fight he has the gun levelled at the hip. He fires twice, one lock and then the other, and leans into it: the first shot rocks him, the second drives him back.
Each lock's dog drops onto its wheel just before its shot (DogA, DogB). Everything here is given in the figure's own space, in metres, with the ground at 0."""
from rig import *
from musketeer import S, own, DOG
from common import joints
import human
MAN = human.Body(S); TALL = 2.155; PACE = 325 / (172 / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at
J = joints(S); UP = J['hips'][1] - .98; BUTT = .44   # how far the butt is behind the right hand's place on the gun
def body(k):
    "where his hips and his chest are in a pose, and how they are turned"
    R, X = turn(*k['hipR']), J['hips'] + A(k['hip'], float); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return R, X, c, X + R @ (J['spine'] - J['hips']) + mid @ (J['chest'] - J['spine'])
HILT, GRIP = A([.237, 1.088 + UP, .110]), nrm(A([-.16, .72, .66]))   # the grip of his sword, and along it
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
def stun(t):   # he hangs on to the musket and goes round it
    a = t / 1.2 * 2 * pi; k = dict(REEL); add(k, 'hip', .07 * np.cos(a), -.02, .05 * np.sin(a)); add(k, 'chestR', .16 * np.sin(a), .05 * np.cos(a), .16 * np.cos(a)); add(k, 'headR', .36 * np.sin(a + .5), .05, .32 * np.cos(a + .5)); add(k, 'hipR', 0, 0, .07 * np.cos(a)); k['handL'] = ((.36 + .08 * np.cos(a), 1.10, .22 + .08 * np.sin(a)), (.2, .3, 1.)); k['Bag'] = (0, .1 * np.sin(a), .2 * np.cos(a)); k['air'] = .2; return fit(k)
def die(t):   # struck, down on his knees with the musket for a crutch, one last breath, and over on his face
    k = keys(t, [(0, GUARD), (.14, dict(STRUCK, **{}), .6), (.24, STRUCK), (.52, KNEES, 1.7), (.78, dict(KNEES, chestR=(-.06, .42, .05), headR=(.05, .75, .05), air=.0)), (1.08, PRONE, 2.2), (2., PRONE)]); b = t - 1.08; add(k, 'hip', 0, .035 * abs(np.sin(b * 15)) * np.exp(-b * 9) * (b > 0), 0); k['air'] = .9 * np.exp(-((t - .60) / .10) ** 2) * (t < 1.)
    u = np.clip((t - .80) / .34, 0, 1); fall = u * u
    at, r, mid = A([-.84, .075 + .04 * abs(np.sin(max(t - 1.14, 0) * 16)) * np.exp(-max(t - 1.14, 0) * 8), .52]), turn(-.5) @ turn(0, pi / 2, 0) @ turn(-pi / 2, 0, 0), A([0, .35, 0.])
    if u > 0: k['loose'] = dict(Weapon=(at, r, fall, mid), DogA=(at, r, fall, mid - DOG[0]), DogB=(at, r, fall, mid - DOG[1]))
    return fit(k)
CLIPS = dict(idle=(7.5, 30, idle), ready=(1.2, 30, ready), walk=(RUN, 60, walk), attack=(.95, 60, attack), stun=(1.2, 30, stun), die=(1.5, 60, die))
