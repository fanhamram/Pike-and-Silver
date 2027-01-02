"""The Golem's animations. He is some tons of wet clay that does what it was told. Nothing he does is quick to begin, and nothing stops it once it has: the weight goes first, the arm follows, and the ground
answers a moment later (jar). He stands as he was taught to, straight and still, and keeps watch: his head goes slowly from one side to the other and the rest of him does not move. When there is work he sinks down
over his fists. He never looks angry and never hurries his hands. His run is a real man's (human.py), made wider and lower, with each foot coming down as if to stay.
Places are given as where they would be if his chest stood upright, in metres, as rig.py wants them. His arms reach .95 from the shoulder, and hanging straight down they nearly touch the ground."""
from rig import *
from golem import S, own, palm
from common import kit
import human
MAN = human.Body(S); TALL = 1.585; PACE = 340 / (186 / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at, before he has grown
def _rig():
    K = kit(S, own); J, G = K.J, {}
    for s, x in (('L', 1), ('R', -1)): m = A([x, 1, 1]); W = J['wrist'] * m; a, g, p = palm(J['elbow'] * m, W, x); G[s] = (W + a * .088 * S['hand'], a, g, p)
    return Rig(dict(bones=K.bones, grips=G))
RIG = _rig()

# ---------------------------------------------------------------- poses
def about(ax, a): return tuple(Ro.from_rotvec(A(ax) * a).as_euler('YXZ'))
def hands(k):
    "fist: how far each hand is closed, left and right, from -.3 spread to 1 shut"
    f = k.pop('fist'); al = k.pop('dead', 0.)
    for s, x, c in (('L', 1, f[0]), ('R', -1, f[1])): _, a, g, p = RIG.G[s]; k['Claw' + s] = about(g, -x * (1.15 * c - .05)); k['Tip' + s] = about(g, -x * 1.35 * max(c, -.1)); k['Thumb' + s] = about(nrm(a + .5 * g), x * .95 * c)
    k['Aleph'] = (0, .118 * al, 0); return k
def body(chestR, freeL, freeR, fist=(.45, .45), **k):
    return dict(dict(footL=((.03, 0, .06), .20, 0), footR=((-.03, 0, -.04), -.24, 0), hip=(0, 0, 0), hipR=(0, 0, 0), headR=(0, 0, 0), axL=(.25, .1, 1.), axR=(-.25, .1, 1.), poleL=(1., -.1, -.6), poleR=(-1., -.1, -.6), hal=((0, 1.2, -.3), (0, 1., 0), (0, 0, 1.)), rg=0., lg=0.), chestR=chestR, freeL=freeL, freeR=freeR, fist=fist, **k)
STAND = body((-.03, .02, .01), (.66, .74, .06), (-.66, .73, .04), (.40, .45), hip=(-.015, -.010, 0), hipR=(-.05, .0, -.02), headR=(.0, .06, 0))
READY = body((-.14, .36, .02), (.72, .84, .34), (-.74, .78, .22), (.80, .85), hip=(0, -.085, -.05), hipR=(-.10, .18, 0), headR=(.0, .12, 0), footL=((.05, 0, .14), .18, 0), footR=((-.07, 0, -.13), -.36, 0), poleL=(1., .1, -.5), poleR=(-1., .1, -.5))
def pose(**k): return dict(READY, **k)
# blows: one comes over with the right, the next is a wide sweep with the left
COIL = pose(chestR=(-.92, .12, .10), freeL=(.60, 1.02, .46), freeR=(-.86, 1.72, -.22), fist=(.6, 1.), hip=(-.05, -.07, -.10), hipR=(-.50, .06, .04), headR=(-.12, .06, 0), axR=(-.3, .9, .3), poleR=(-1., .5, -.5), footL=((.05, .03, .12), .14, -.12), footR=((-.08, 0, -.16), -.60, 0))
SMASH = pose(chestR=(.56, .66, -.08), freeL=(.80, .84, -.14), freeR=(-.14, .90, .78), fist=(.5, 1.), hip=(.05, -.19, .12), hipR=(.26, .30, 0), headR=(.10, .20, 0), axR=(-.4, .2, .9), poleR=(-1., .5, -.2), footL=((.06, 0, .24), .10, 0), footR=((-.08, .03, -.20), -.42, .34))
SPENT = pose(chestR=(.78, .78, -.12), freeL=(.82, .82, -.10), freeR=(.02, .72, .70), fist=(.5, 1.), hip=(.06, -.22, .12), hipR=(.32, .34, 0), headR=(.16, .24, 0), axR=(-.4, .2, .9), poleR=(-1., .5, -.2), footL=((.06, 0, .24), .10, 0), footR=((-.08, .04, -.20), -.40, .40))
COILL = pose(chestR=(1.00, .22, -.06), freeL=(.98, 1.12, -.16), freeR=(-.62, .98, .44), fist=(1., .6), hip=(.05, -.10, -.06), hipR=(.44, .10, -.03), headR=(.14, .08, 0), axL=(.3, 1., .2), poleL=(1., .3, -.6), footR=((-.06, .02, -.10), -.30, -.10))
SWEEP = pose(chestR=(-.48, .40, .06), freeL=(.18, 1.16, .86), freeR=(-.84, .84, -.06), fist=(1., .5), hip=(-.03, -.15, .10), hipR=(-.34, .22, 0), headR=(-.06, .10, 0), axL=(.1, 1., .1), poleL=(1., .4, -.2), footL=((.05, .02, .18), .0, .18))
SPENTL = dict(SWEEP, chestR=(-.84, .44, .10), freeL=(-.06, 1.10, .78), headR=(-.18, .12, 0), hipR=(-.46, .22, 0))
# the leap
SQUAT = pose(chestR=(.0, .82, 0), freeL=(.66, .76, .46), freeR=(-.66, .76, .46), fist=(.9, .9), hip=(0, -.25, -.08), hipR=(0, .52, 0), headR=(0, .10, 0), footL=((.06, 0, .06), .24, 0), footR=((-.06, 0, -.06), -.24, 0))
SPRING = pose(chestR=(.0, .30, 0), freeL=(.62, 1.20, -.52), freeR=(-.62, 1.20, -.52), fist=(.5, .5), hip=(0, .34, .06), hipR=(0, .46, 0), headR=(0, -.06, 0), footL=((.02, .22, -.34), .16, .85), footR=((-.02, .18, -.44), -.16, .95), poleL=(1., -.2, .3), poleR=(-1., -.2, .3))
ALOFT = pose(chestR=(.0, -.22, 0), freeL=(.44, 2.14, .16), freeR=(-.44, 2.14, .16), fist=(1., 1.), hip=(0, .74, .0), hipR=(0, -.12, 0), headR=(0, .28, 0), footL=((.04, .72, -.10), .20, .30), footR=((-.04, .58, -.20), -.20, .55), axL=(.9, .2, .4), axR=(-.9, .2, .4), poleL=(1., .1, .3), poleR=(-1., .1, .3))
CRASH = pose(chestR=(.0, 1.02, 0), freeL=(.34, .64, .70), freeR=(-.34, .64, .70), fist=(1., 1.), hip=(0, -.34, .02), hipR=(0, .56, 0), headR=(0, .24, 0), footL=((.12, 0, .10), .34, 0), footR=((-.12, 0, -.06), -.34, 0), axL=(.9, .1, .4), axR=(-.9, .1, .4), poleL=(1., .5, -.1), poleR=(-1., .5, -.1))
# the grab, what he does with them, and the throw
OPEN = pose(chestR=(-.60, .24, .06), freeL=(.66, .96, .40), freeR=(-.92, 1.20, -.02), fist=(.6, -.3), hip=(-.03, -.11, -.08), hipR=(-.34, .14, 0), headR=(-.04, .08, 0), axR=(-.2, 1., .2), poleR=(-1., .1, -.6), footR=((-.08, 0, -.16), -.50, 0))
REACH = pose(chestR=(.52, .60, -.06), freeL=(.84, .90, -.10), freeR=(-.20, 1.02, .98), fist=(.5, -.25), hip=(.05, -.19, .17), hipR=(.24, .28, 0), headR=(.04, .02, 0), axR=(-.1, 1., .1), poleR=(-1., .1, -.2), footL=((.06, 0, .28), .08, 0), footR=((-.08, .04, -.22), -.40, .42))
SHUT = dict(REACH, fist=(.6, .62), chestR=(.40, .46, -.04), freeR=(-.28, 1.10, .86), hip=(.04, -.16, .12))
HOLD = pose(chestR=(-.16, .08, .05), freeL=(.74, .80, .26), freeR=(-.66, 2.02, .34), fist=(.7, .62), hip=(-.03, -.07, -.03), hipR=(-.10, .06, 0), headR=(-.12, .0, .0), axR=(-.9, .25, .5), poleR=(-1., -.1, -.1))
WIND = dict(HOLD, chestR=(-.88, -.16, .10), freeL=(.52, 1.28, .62), freeR=(-.74, 1.98, -.34), hip=(-.05, -.10, -.13), hipR=(-.46, -.02, .04), headR=(-.06, .04, 0), axR=(-.6, .6, .6), poleR=(-1., .3, -.3), footL=((.05, .06, .16), .14, -.20), footR=((-.08, 0, -.18), -.62, 0))
HURL = pose(chestR=(.60, .58, -.10), freeL=(.84, .88, -.20), freeR=(-.18, 1.66, .94), fist=(.5, -.3), hip=(.05, -.15, .19), hipR=(.28, .26, 0), headR=(.06, .04, 0), axR=(-.8, .5, .2), poleR=(-1., .5, 0), footL=((.06, 0, .30), .08, 0), footR=((-.08, .08, -.26), -.36, .62))
OVER = dict(HURL, chestR=(.84, .80, -.14), freeR=(.08, 1.02, .88), fist=(.5, .2), hip=(.06, -.20, .18), headR=(.14, .10, 0))
# the boulder: both hands into the ground, and out with a piece of it
DIG = pose(chestR=(.0, 1.14, 0), freeL=(.30, .56, .58), freeR=(-.30, .56, .58), fist=(-.1, -.1), hip=(0, -.33, -.02), hipR=(0, .66, 0), headR=(0, .44, 0), footL=((.14, 0, .08), .36, 0), footR=((-.14, 0, -.08), -.36, 0), axL=(.3, .2, 1.), axR=(-.3, .2, 1.), poleL=(1., .2, -.1), poleR=(-1., .2, -.1))
HEAVE = pose(chestR=(.0, .46, 0), freeL=(.30, 1.02, .66), freeR=(-.30, 1.02, .66), fist=(.15, .15), hip=(0, -.20, -.10), hipR=(0, .30, 0), headR=(0, .18, 0), footL=((.14, 0, .10), .36, 0), footR=((-.14, 0, -.10), -.36, 0), axL=(.1, 1., .5), axR=(-.1, 1., .5), poleL=(1., -.4, -.1), poleR=(-1., -.4, -.1))
ABOVE = pose(chestR=(.0, -.34, 0), freeL=(.33, 2.16, -.06), freeR=(-.33, 2.16, -.06), fist=(.15, .15), hip=(0, -.02, -.10), hipR=(0, -.16, 0), headR=(0, .02, 0), footL=((.10, .03, .18), .26, -.12), footR=((-.10, 0, -.16), -.36, 0), axL=(-.2, .1, -1.), axR=(.2, .1, -1.), poleL=(1., .2, .3), poleR=(-1., .2, .3))
HEFT = pose(chestR=(.0, .62, 0), freeL=(.30, 1.52, .92), freeR=(-.30, 1.52, .92), fist=(-.2, -.2), hip=(0, -.14, .17), hipR=(0, .30, 0), headR=(0, .06, 0), footL=((.10, 0, .30), .22, 0), footR=((-.10, .07, -.24), -.32, .55), axL=(-.1, 1., -.2), axR=(.1, 1., -.2), poleL=(1., .1, .1), poleR=(-1., .1, .1))
# the ground
RAISE = pose(chestR=(.0, -.30, 0), freeL=(.40, 2.20, .10), freeR=(-.40, 2.20, .10), fist=(1., 1.), hip=(0, .03, -.06), hipR=(0, -.14, 0), headR=(0, .10, 0), footL=((.11, .02, .08), .30, .18), footR=((-.11, .02, -.08), -.32, .18), axL=(.9, .2, .4), axR=(-.9, .2, .4), poleL=(1., .1, .3), poleR=(-1., .1, .3))
POUND = pose(chestR=(.0, 1.06, 0), freeL=(.34, .62, .68), freeR=(-.34, .62, .68), fist=(1., 1.), hip=(0, -.33, .0), hipR=(0, .58, 0), headR=(0, .30, 0), footL=((.13, 0, .10), .34, 0), footR=((-.13, 0, -.08), -.34, 0), axL=(.9, .1, .4), axR=(-.9, .1, .4), poleL=(1., .5, -.1), poleR=(-1., .5, -.1))
# the end: the first letter goes, and with it whatever held him up
STOP = body((.0, .0, 0), (.68, .82, .10), (-.68, .82, .10), (.1, .1), hip=(0, -.02, 0), headR=(0, -.10, 0))
KNEEL = body((.02, .30, .03), (.62, .72, .20), (-.64, .72, .16), (.15, .15), hip=(0, -.30, .10), hipR=(0, .10, 0), headR=(.06, .50, .06), footL=((.02, .16, -.26), .16, 1.15), footR=((-.02, .16, -.30), -.16, 1.15))
HEAP = body((.06, 1.34, .05), (.52, .92, .66), (-.50, .88, .70), (.35, .35), hip=(0, -.475, -.02), hipR=(.02, .74, .01), headR=(.14, 1.52, .08), footL=((.04, .16, -.28), .20, 1.35), footR=((-.04, .16, -.32), -.20, 1.35), poleL=(1., .2, 0), poleR=(-1., .2, 0))

def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def up(k, u, out=0.):
    "the same pose with both hands so much higher in the world, and wider: fists that come down should stop at the ground"
    c = turn(*k['chestR']).T; return dict(k, freeL=tuple(A(k['freeL'], float) + c @ A([out, u, 0])), freeR=tuple(A(k['freeR'], float) + c @ A([-out, u, 0])))
SQUAT, CRASH, DIG, POUND, HEAP = up(SQUAT, .11), up(CRASH, .36, .05), up(DIG, .28), up(POUND, .34, .05), up(HEAP, .46, .10)
def jar(k, t, at, a=1.):
    "the ground answering a blow: it runs up through him, his head last"
    for n, late, c in (('hip', 0, (0, -.030, 0)), ('chestR', .02, (0, .055, 0)), ('headR', .05, (0, .110, 0))): u = t - at - late; w = a * np.sin(u * 30) * np.exp(-u / .085) * (u > 0); add(k, n, *[x * w for x in c])
    return k
def breath(k, w, a=1.): s = np.sin(w); add(k, 'chestR', 0, -.016 * a * s, 0); add(k, 'hip', 0, .005 * a * s, 0); add(k, 'freeL', .010 * a * s, .012 * a * s, 0); add(k, 'freeR', -.010 * a * s, .012 * a * s, 0); return k

def idle(t):   # on watch. Once in each round he looks down at his open hand, as if to see whether it is still clay
    T = 9.; w = t / T * 2 * pi; k = breath(dict(STAND), 2 * w); yaw = go(t, (.6, 1.3, .62), (3.0, 1.9, -1.16), (5.9, 1.0, .54)); add(k, 'headR', yaw, .03 * abs(yaw), 0); add(k, 'chestR', .22 * yaw, 0, 0); add(k, 'hip', .012 * np.sin(w), 0, 0)
    u = go(t, (6.3, .8, 1.), (8.0, .8, -1.)); k['freeR'] = tuple(lerp(k['freeR'], (-.44, 1.16, .60), u)); k['axR'] = tuple(lerp(k['axR'], (-1., .15, .35), u)); k['poleR'] = tuple(lerp(k['poleR'], (-1., -.5, -.3), u)); add(k, 'headR', -.20 * u, .30 * u, -.05 * u); k['fist'] = (.40 + .05 * np.sin(2 * w), .45 - .55 * u + .75 * puff(t, 7.75, u, .16)); return hands(k)
def ready(t): w = t / 1.8 * 2 * pi; k = breath(dict(READY), 2 * w, 1.5); add(k, 'hip', .022 * np.sin(w), -.008 * np.cos(2 * w), 0); add(k, 'hipR', 0, 0, .020 * np.sin(w)); add(k, 'chestR', .05 * np.sin(w - .3), 0, -.030 * np.sin(w)); add(k, 'headR', -.02 * np.sin(w - .4), 0, .02 * np.sin(w)); k['fist'] = (.80 + .15 * np.sin(w), .85 - .15 * np.sin(w)); return hands(k)
RUN = MAN.time('run', PACE) * 1.14
def tread(t, k, arms=('L', 'R')):
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; k = dict(k); k.update(MAN.legs(p, wide=1.22, ahead=.02, lift=.80, low=.055))
    for n in ('footL', 'footR'): q, y, r = k[n]; k[n] = ((q[0], q[1] * .95, q[2] * 1.12), y * 2., r)
    h = k['hip']; k['hip'] = (.045 * np.sin(ph + .5), h[1] * 1.25, 0); h = k['hipR']; k['hipR'] = (1.2 * h[0], h[1] + .12, 1.9 * h[2]); c = p['chestR']; k['chestR'] = (1.15 * c[0], .34 + 1.3 * (c[1] - .2), .13 * np.sin(ph + .4) + 1.3 * c[2]); k['headR'] = (.03 * np.sin(ph), .06 + .07 * np.cos(2 * ph + .5), .04 * np.sin(ph + .6))
    for n in arms: k.update(MAN.hand(p, n, out=(.22, -.10, .06)))
    return k, ph
def walk(t): return hands(tread(t, body((0, 0, 0), (0, 0, 0), (0, 0, 0), (.85, .9)))[0])
ATT = .28
def attack(t): return hands(jar(keys(t, [(0, READY), (.17, COIL, .65), (ATT, SMASH, 2.1), (ATT + .09, SPENT, .6), (ATT + .22, SPENT), (.98, READY)]), t, ATT, .8))
def attack_left(t): return hands(jar(keys(t, [(0, READY), (.17, COILL, .65), (ATT, SWEEP, 2.0), (ATT + .10, SPENTL, .6), (ATT + .20, SPENTL), (.96, READY)]), t, ATT, .5))
OFF, DOWN = .18, .68
def leap(t):   # the game carries him forward from OFF to DOWN; going up and coming down are here
    if t < OFF: k = keys(t, [(0, READY), (.13, SQUAT, .7), (OFF, SQUAT)])
    else: k = keys(t, [(OFF, SQUAT), (.27, SPRING, .7), (.45, ALOFT), (.55, ALOFT), (DOWN, CRASH, 2.2), (.92, CRASH), (1.42, READY)])
    return hands(jar(k, t, DOWN, 1.3))
GET = .22
def grab(t): return hands(keys(t, [(0, READY), (.11, OPEN, .7), (GET, REACH, 1.8), (.30, SHUT, .7), (.42, SHUT), (.80, READY)]))
def hold(t): w = t / 1.6 * 2 * pi; k = breath(dict(HOLD), w, 1.4); add(k, 'freeR', .018 * np.sin(2 * w), .012 * np.sin(3 * w), .016 * np.cos(2 * w)); add(k, 'chestR', .02 * np.sin(2 * w + .5), 0, .012 * np.sin(2 * w)); return hands(k)   # whoever it is struggles
def carry(t):
    k, ph = tread(t, dict(HOLD), ('L',)); c = k['chestR']; k['chestR'] = (c[0] * .5 - .10, .14 + .5 * (c[1] - .34), c[2] * .7); k['freeR'] = (-.66 + .02 * np.sin(ph), 2.00 + .045 * np.cos(2 * ph + .9), .32); k['headR'] = (-.04, .02 + .05 * np.cos(2 * ph + .5), 0); return hands(k)
LET = .22
def throw(t): return hands(keys(t, [(0, HOLD), (.12, WIND, .7), (LET, HURL, 2.0), (.32, OVER, .6), (.44, OVER), (.92, READY)]))
HEFT_T = .52
def boulder(t): k = keys(t, [(0, READY), (.13, DIG, .7), (.19, DIG), (.31, HEAVE, 1.6), (.42, ABOVE, .8), (HEFT_T, HEFT, 2.1), (.66, HEFT), (1.10, READY)]); add(k, 'chestR', puff(t, .22, .06, .03) * np.sin(t * 90), 0, 0); return hands(k)
POW, BEAT = .36, .6
def slam(t): return hands(jar(keys(t, [(0, READY), (.23, RAISE, .6), (.27, RAISE), (POW, POUND, 2.2), (.62, POUND), (1.08, READY)]), t, POW, 1.2))
def pound(t):   # one blow after another: starts and ends with his fists in the ground
    k = keys(t, [(0, POUND), (.10, POUND), (.38, RAISE, .75), (.46, RAISE), (BEAT, POUND, 2.2)]); return hands(jar(k, t, 0., 1.2))
def stun(t): a = t / 1.8 * 2 * pi; s, c = np.sin(a), np.cos(a); return hands(body((.16 * s, .26 + .10 * c, .15 * c), (.70 + .05 * s, .74, .14 + .12 * np.sin(a - 1)), (-.70 + .05 * s, .74, .12 - .12 * np.sin(a - 1)), (.15, .15), hip=(.07 * np.cos(a + .3), -.09, .05 * s), hipR=(.04 * s, .08, .07 * np.cos(a + .3)), headR=(.26 * np.sin(a - .7), .38 + .10 * c, .28 * np.cos(a - .7)), footL=((.06, 0, .08), .26, 0), footR=((-.06, 0, -.10), -.30, 0)))
def die(t): k = jar(jar(keys(t, [(0, READY), (.16, STOP, .7), (.34, STOP), (.62, KNEEL, 1.9), (.74, KNEEL), (1.08, HEAP, 2.0), (3, HEAP)]), t, .62, 1.3), t, 1.08, .9); k['dead'] = float(sst(.06, .22, np.float64(t))); return hands(k)
MEET = pose(chestR=(.0, .16, 0), freeL=(.095, 1.14, .76), freeR=(-.095, 1.14, .76), fist=(1., 1.), hip=(0, -.08, .0), hipR=(0, .10, 0), headR=(-.16, .10, 0), axL=(.0, 1., .1), axR=(.0, 1., .1), poleL=(1., .2, -.3), poleR=(-1., .2, -.3))
APART = dict(MEET, chestR=(.0, .12, 0), freeL=(.56, 1.18, .58), freeR=(-.56, 1.18, .58), headR=(-.16, .02, 0))
def streak(t):   # his two fists together, and the ground hears it
    k = keys(t, [(0, READY), (.28, APART, .8), (.42, MEET, 2.2), (9., MEET)]); s = t - .8; w = pi * s; q = s % 2 if s > 0 else 0.
    for a in (.60, 1.14): u = sst(a - .36, a - .12, np.float64(q)) * np.clip((a - q) / .10, 0, 1); k = lerp(k, APART, u)
    for a in (.42,) + (() if s < 0 else (.80 + 2 * (s // 2) + .60, .80 + 2 * (s // 2) + 1.14)): jar(k, t, a, 1.1)
    add(k, 'hip', .012 * np.sin(w), 0, 0); add(k, 'chestR', .04 * np.sin(w), 0, .02 * np.sin(w)); add(k, 'headR', .10 * np.sin(w), .03 * np.cos(w), .05 * np.sin(w)); return hands(breath(k, 2 * w, 1.4))
CLIPS = dict(idle=(9., 30, idle), ready=(1.8, 30, ready), walk=(RUN, 60, walk), attack=(.98, 60, attack), attack_left=(.96, 60, attack_left), ability_q=(1.42, 60, leap), ability_w=(.80, 60, grab), hold=(1.6, 30, hold), carry=(RUN, 60, carry), throw=(.92, 60, throw), ability_e=(1.10, 60, boulder), ability_r=(1.08, 60, slam), pound=(BEAT, 60, pound), stun=(1.8, 30, stun), streak=(2.8, 60, streak), die=(1.6, 60, die))
if __name__ == '__main__':   # where his hands and feet are through a clip: python golem_moves.py ability_e
    T, _, f = CLIPS[sys.argv[1]]
    for t in np.linspace(0, T, 13): R, X = RIG.solve(f(t)); print('%.2f' % t, *['%s %s' % (n, X[n].round(2)) for n in ('Hips', 'Head', 'Hand.L', 'Hand.R', 'Foot.L', 'Foot.R')])
