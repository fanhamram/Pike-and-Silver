"""Condamne's animations. She was hanged and it did not take. She is in no hurry any more: she stands very still, upright, her head a little crooked on
her neck, and now and then takes hold of the noose and cracks her neck straight. Then the fire comes all at once.
Her run and its timing are a real person's, measured (human.py), made upright and light for bare feet; her left hand holds the hitched skirt out of
the way, as women in long skirts do when they run, and the staff goes ahead of her with the basket swinging from it.
She throws fire as you would throw a stone, blows it off her palm as you would blow dust, and calls it up out of the ground with an open hand.
Stunned, she hangs: limp, on her toes, turning a little, as if the rope still held her."""
from types import SimpleNamespace
from rig import *
from condamne import S
from common import joints
import human
MAN = human.Body(S); PACE = 328 / 77.1   # metres a second she runs: her speed in the game over the size she is drawn at
J = joints(S); CROOK = .17                # how far her head hangs to the side
F1 = dict(footL=((-.045, 0, .07), .34, 0), footR=((.02, 0, -.06), -.30, 0))
def st(chestR, at, d, e=(-1., 0, .25), **k):
    "a pose with the staff held at a place on the chest, pointing along d with its arm toward e, both given in the body's own space"
    c = turn(*chestR); return dict(F1, chestR=chestR, hal=(at, tuple(c.T @ nrm(A(d, float))), tuple(c.T @ A(e, float))), **{'rg': 0., 'lg': 0., 'hip': (0, 0, 0), 'hipR': (0, 0, 0), 'headR': (0, 0, CROOK), 'freeL': (.33, .84, .06), 'axL': (.25, .35, 1.), 'poleL': (.75, -.3, -.7), 'poleR': (-.9, -.6, -.4), 'FingL': (0, 0, -.25), **k})
STAND = st((-.10, .0, -.03), (-.37, 1.01, .15), (.02, 1., .03), hip=(-.045, -.012, 0), hipR=(-.06, 0, .07), headR=(.02, .03, CROOK), freeL=(.335, .86, .08))
NECK = dict(STAND, freeL=(.13, 1.50, .175), axL=(-.7, .8, .15), poleL=(.9, -.5, .1), FingL=(0, 0, -.9), headR=(.10, .10, CROOK + .10))
READY = st((-.26, .05, 0), (-.34, 1.10, .24), (-.10, .97, .22), (-.35, 0, 1.), hip=(0, -.05, 0), hipR=(-.15, .02, 0), headR=(.02, .03, .10), freeL=(.30, 1.22, .36), axL=(.25, .15, -1.), poleL=(.8, -.9, -.1), footL=((-.03, 0, .15), .15, 0), footR=((.0, 0, -.15), -.55, 0))
CARRY = st((-.05, .07, 0), (-.335, 1.10, .235), (-.10, .92, .40), (-.10, -.2, 1.), headR=(0, 0, .06), freeL=(.190, 1.005, .185), axL=(-.45, -.15, .9), poleL=(1., .1, -.45), FingL=(0, 0, -1.))
COCK = st((-.62, -.10, .06), (-.40, 1.22, -.02), (-.34, .80, -.50), (.1, .6, .8), hip=(-.02, -.03, -.07), hipR=(-.38, -.02, 0), headR=(-.06, .02, .05), freeL=(.30, 1.22, .42), axL=(.2, .5, -.8), poleL=(.9, -.4, -.1), poleR=(-.9, -.1, -.6), footL=((-.03, .02, .14), .15, -.1), footR=((.0, 0, -.18), -.6, 0))
LASH = st((.34, .26, -.04), (-.13, 1.16, .50), (.16, .56, .82), (.02, -.65, .75), hip=(.02, -.11, .15), hipR=(.18, .08, 0), headR=(.02, .05, -.06), freeL=(.48, 1.08, -.16), axL=(.4, .1, .9), poleL=(.7, -.2, -.8), footL=((-.03, 0, .36), .08, 0), footR=((-.02, .05, -.26), -.5, .45))
# Q: she takes fire out of the basket and throws it overhand
TAKE = st((.30, -.14, .05), (-.33, 1.12, .20), (-.02, 1., -.02), (.2, 0, 1.), hip=(-.02, -.03, -.05), hipR=(.16, -.04, 0), headR=(-.10, -.22, .05), freeL=(.10, 1.72, .30), axL=(.2, .3, 1.), poleL=(.9, -.3, .2), FingL=(0, 0, -1.1), footL=((-.04, 0, .12), .5, 0), footR=((.0, 0, -.12), -.3, 0))
WIND = st((.62, -.20, -.10), (-.36, 1.10, .22), (-.06, 1., .04), (-.4, 0, 1.), hip=(.0, -.05, -.12), hipR=(.35, -.06, 0), headR=(-.05, -.06, -.02), freeL=(.50, 1.70, -.24), axL=(-.2, .4, 1.), poleL=(1., -.1, -.4), FingL=(0, 0, -.9), footL=((-.02, .10, .22), .2, -.25), footR=((.0, 0, -.16), -.4, 0))
THROW = st((-.62, .34, .10), (-.34, 1.12, .06), (-.14, 1., .02), (-.8, 0, .6), hip=(.02, -.13, .18), hipR=(-.34, .10, 0), headR=(.10, .05, .02), freeL=(.06, 1.24, .66), axL=(.5, .5, -.4), poleL=(.9, .1, .3), FingL=(0, 0, .25), footL=((-.02, 0, .40), .05, 0), footR=((-.02, .07, -.28), -.5, .6))
# W: a breath off her open palm
DRAW = st((-.16, -.28, .0), (-.38, 1.06, .10), (-.05, 1., -.02), (-.8, 0, .6), hip=(0, .0, -.09), hipR=(-.10, -.08, 0), headR=(.0, -.34, .08), freeL=(.07, 1.57, .31), axL=(-.9, .1, -.5), poleL=(.9, -.8, .1), FingL=(0, 0, -.1), footL=((-.04, 0, .16), .2, 0), footR=((.0, 0, -.16), -.4, 0))
BLOW = st((-.10, .40, .0), (-.40, 1.14, -.06), (-.24, 1., -.20), (-.9, 0, .2), hip=(0, -.11, .14), hipR=(-.08, .16, 0), headR=(.0, .16, .0), freeL=(.04, 1.60, .40), axL=(-.9, .1, -.5), poleL=(.9, -.7, .2), FingL=(0, 0, .15), footL=((-.03, 0, .36), .08, 0), footR=((-.01, .04, -.26), -.45, .4))
# E: a low sweep of the hand that pulls the fire up
LOW = st((-.72, .46, .06), (-.35, 1.25, .14), (-.20, 1., -.16), (-.9, 0, .2), hip=(-.03, -.24, .03), hipR=(-.40, .14, 0), headR=(.10, .12, .05), freeL=(-.10, .86, .48), axL=(.6, .2, -.5), poleL=(.8, -.3, .5), FingL=(0, 0, .1), footL=((.02, 0, .24), .1, 0), footR=((-.06, .03, -.24), -.5, .3))
RISE = st((.46, -.26, -.05), (-.36, 1.10, .20), (-.08, 1., .12), (-.5, 0, 1.), hip=(.02, .01, .04), hipR=(.22, -.04, 0), headR=(-.12, -.20, .02), freeL=(.62, 1.72, .22), axL=(-.5, .2, -.9), poleL=(.9, -.6, -.3), FingL=(0, 0, -.55), footL=((.0, 0, .18), .25, 0), footR=((-.02, .05, -.20), -.4, .4))
# R: the staff up, the butt of it into the ground, and the hand slowly shut
UP = st((-.06, -.24, .03), (-.27, 1.66, .16), (-.04, 1., .05), (-.2, 0, 1.), hip=(0, .045, .02), hipR=(-.03, -.08, 0), headR=(-.02, -.34, .04), freeL=(.50, 1.74, .10), axL=(-.3, .3, 1.), poleL=(.9, -.5, -.2), poleR=(-.9, -.2, .2), FingL=(0, 0, .2), footL=((-.02, .05, .10), .25, .5), footR=((.02, .05, -.08), -.3, .5))
SLAM = st((-.12, .36, .02), (-.27, 1.27, .40), (-.02, 1., .05), (-.2, 0, 1.), hip=(0, -.25, .05), hipR=(-.08, .12, 0), headR=(.02, .12, .0), freeL=(.44, .84, .22), axL=(.3, .1, 1.), poleL=(.9, -.2, -.4), poleR=(-.9, -.3, -.2), FingL=(0, 0, .2), footL=((.01, 0, .22), .25, 0), footR=((-.04, .02, -.22), -.5, .2))
CALL = st((.10, -.10, .0), (-.30, 1.10, .28), (-.02, 1., .04), (-.2, 0, 1.), hip=(0, -.06, .05), hipR=(.03, .0, 0), headR=(.0, -.10, CROOK), freeL=(.30, 1.42, .42), axL=(.2, .4, -1.), poleL=(.9, -.7, .0), FingL=(0, 0, -.1), footL=((-.02, 0, .18), .2, 0), footR=((.0, 0, -.18), -.45, 0))
SHUT = dict(CALL, freeL=(.27, 1.33, .38), FingL=(0, 0, -1.5), headR=(.04, .04, CROOK + .05))
HANG = st((-.10, .16, .05), (-.36, .98, .12), (-.03, 1., .06), hip=(0, .030, 0), hipR=(-.05, .02, 0), headR=(.10, .42, .46), freeL=(.265, .80, .04), axL=(.1, .3, 1.), poleL=(.5, -.2, -.9), FingL=(0, 0, -.5), footL=((-.10, .075, .02), .12, .85), footR=((.08, .07, -.03), -.10, .9))
CATCH = dict(HANG, hip=(0, .075, -.02), chestR=(.0, -.20, .0), headR=(-.05, -.24, .50), freeL=(.10, 1.52, .15), axL=(-.7, .8, .15), poleL=(.9, -.3, .1), FingL=(0, 0, -1.2), footL=((-.08, .12, .05), .12, 1.0), footR=((.07, .12, -.04), -.10, 1.05))
KNEES = dict(CATCH, hip=(0, -.57, .04), hipR=(.05, .04, 0), chestR=(.08, .30, .05), headR=(.10, .58, .40), freeR=(-.30, .84, .14), axR=(-.2, .2, 1.), freeL=(.20, 1.20, .24), footL=((-.06, .03, -.42), .1, 1.45), footR=((.05, .03, -.46), -.1, 1.45))
FLAT = dict(KNEES, hip=(.16, -1.00, .16), hipR=(.35, 1.10, .72), chestR=(.50, 1.18, .86), headR=(.75, 1.12, 1.15), freeL=(.34, 1.30, .46), freeR=(-.18, 1.46, .50), axL=(.3, .8, .4), footL=((.02, .03, -.60), .3, 1.5), footR=((.14, .03, -.52), .1, 1.5))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def swing(t, at, a, f=1.55, fade=3.2):
    "how a thing on a chain goes on swinging after a jerk"
    return a * np.exp(-(t - at) * fade) * np.sin((t - at) * 2 * pi * f) if t > at else 0.
def knees(k):
    "where the knees and the middles of the shins are, seen from the hips"
    R, X = dict(Hips=turn(*k.get('hipR', (0, 0, 0)))), dict(Hips=J['hips'] + A(k.get('hip', (0, 0, 0)), float)); out = []; me = SimpleNamespace(J={})
    for s, x in (('L', 1), ('R', -1)):
        n = [b + s for b in ('T', 'K', 'F')]; me.J.update(zip(n, [J[b] * [x, 1, 1] for b in ('thigh', 'knee', 'ankle')])); fp, yaw, _ = k['foot' + s]; X[n[0]] = X['Hips'] + R['Hips'] @ (me.J[n[0]] - J['hips']); Rig.limb(me, R, X, n, A(fp, float) + me.J[n[2]], A([.12 * x, 0, 1.]), A([0, 0, 1.])); a, b = [R['Hips'].T @ (X[i] - X['Hips']) for i in n[1:]]; out += [a, a + (b - a) * .55]
    return out
def dress(k, back=0., wide=0., sway=0.):
    "the skirt lies on whichever leg pushes it. back: how far it blows back, wide: how far it stands out, sway: to her left"
    f, b, o = [0., 0.], [0., 0.], [0., 0.]
    for i, p in enumerate(knees(k)):   # i // 2: which leg, i % 2: its knee or its shin
        s = i // 2; d = max(.03 - p[1], .12); rz = (.205, .25)[i % 2]; lean = lambda q, rest: max(np.arctan2(q + .075 - .09, d) - np.arctan2(rest - .09, d), 0.); f[s] = max(f[s], lean(p[2], rz)); b[s] = max(b[s], lean(-p[2], rz)); o[s] = max(o[s], lean(p[0] * (1 - 2 * s), rz + .03))
    F, B = max(f), max(b); return dict(k, SkirtF=(0, -1.4 * F + back * .25 * (F < .1), sway * .6), SkirtB=(0, 1.4 * B + back + wide, sway * .6), SkirtBT=(0, .6 * back, sway * .5), SkirtL=(0, .3 * back - 1.25 * f[0] + 1.2 * b[0], 1.1 * o[0] + wide + sway), SkirtR=(0, .3 * back - 1.25 * f[1] + 1.2 * b[1], -1.1 * o[1] - wide + sway))
def hangs(k, hair=(0, 0), rope=(0, 0), basket=(0, 0), **more): return dress(dict(k, plume=hair, Rope=(0, rope[0], rope[1]), RopeTip=(0, rope[0] * .8, rope[1] * .8), Basket=basket), **more)

def idle(t):   # very still; then a hand to the noose, and her neck goes straight with a crack
    T = 7.; w = t / T * 2 * pi; b = np.sin(w * 2); up = go(t, (3.1, .7, 1.), (5.0, .8, -1.)); k = lerp(STAND, NECK, up); add(k, 'chestR', 0, -.020 * b, .008 * np.sin(w)); add(k, 'hip', .006 * np.sin(w), .005 * b, 0)
    roll = go(t, (3.75, .45, .16), (4.25, .07, -.46), (4.36, .16, .06)) + go(t, (5.1, 1.5, .24)); add(k, 'headR', .16 * go(t, (.8, .9, 1.), (2.2, .8, -1.)) - .10 * go(t, (4.25, .07, 1.), (5.0, .9, -1.)), .05 * go(t, (.8, .9, 1.), (2.2, .8, -1.)) - .10 * go(t, (4.25, .1, 1.), (5.0, .8, -1.)), roll)
    jolt = swing(t, 4.27, .12, 2.2, 5.); f = k['FingL']; k['FingL'] = (0, 0, f[2] - .35 * (1 - up) * max(np.sin(w * 2 + 1.), 0) ** 3); return hangs(k, (.03 * b + jolt, .5 * jolt), (.02 * b + jolt, .03 * np.sin(w) + jolt), (.035 * np.sin(w * 3), .045 * np.sin(w * 4 + 1)), sway=.012 * np.sin(w * 2))
def ready(t):
    w = t / 1.6 * 2 * pi; b = np.sin(w); k = dict(READY); add(k, 'hip', .010 * b, .010 * np.cos(2 * w), 0); add(k, 'chestR', .02 * b, .012 * np.cos(2 * w), 0); add(k, 'freeL', 0, .018 * np.cos(w), 0); k['FingL'] = (0, 0, -.30 + .18 * np.sin(w + 1)); return hangs(k, (.04 + .02 * b, 0), (-.05 + .02 * b, 0), (.07 * b, .08 * np.cos(w)))
RUN = MAN.time('run', PACE)
def walk(t):
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; h = dict(MAN.legs(p, wide=.80, ahead=.03, lift=.74)); k = dict(CARRY); k.update(h); c = (.95 * p['chestR'][0], .09 + .6 * (p['chestR'][1] - .2), .6 * p['chestR'][2]); g, d, e = CARRY['hal']; k['chestR'] = c; M = turn(*c).T @ turn(*CARRY['chestR']); dd = turn(0, .05 * np.sin(2 * ph + 1.2), .05 * np.sin(ph))
    k['hal'] = ((g[0] + .012 * np.sin(ph), g[1] + .020 * np.sin(2 * ph + .5), g[2] + .03 * np.sin(ph + .4)), tuple(M @ dd @ A(d)), tuple(M @ dd @ A(e))); q = k['hipR']; k['hipR'] = (1.3 * q[0], .5 * q[1] + .03, 1.25 * q[2]); k['headR'] = (.12 * c[0], .0 + .03 * np.cos(2 * ph), .07 + .03 * np.sin(ph))
    return hangs(k, (.42 + .13 * np.sin(2 * ph + .6), .16 * np.sin(ph + .5)), (-.30 + .28 * np.sin(2 * ph + 1.), .30 * np.sin(ph)), (.22 + .17 * np.sin(2 * ph + .3), .20 * np.sin(ph + .8)), back=.24 + .07 * np.sin(2 * ph + .9), wide=.03, sway=.07 * np.sin(ph + .3))
def attack(t):   # she swings the basket like a censer; the ember flies out at .22
    k = keys(t, [(0, READY), (.13, COCK, .7), (.22, LASH, 1.9), (.33, LASH), (.60, READY)]); return hangs(k, (puff(t, .30, .0, .08) + swing(t, .16, .35, 1.8, 4.), swing(t, .14, .4, 1.8, 4.)), (swing(t, .18, -.6, 2., 4.), swing(t, .1, .4, 2., 4.)), (puff(t, .14, .65, .07) - puff(t, .25, 1.15, .075) + puff(t, .46, .30, .07), puff(t, .14, .3, .07)), back=puff(t, .24, .16, .09), sway=swing(t, .12, .12, 1.6, 4.))
def throw(t): k = keys(t, [(0, READY), (.10, TAKE, .7), (.19, WIND, .9), (.28, THROW, 1.8), (.42, THROW), (.74, READY)]); return hangs(k, (swing(t, .2, .5, 1.7, 3.5), swing(t, .12, -.55, 1.7, 3.5)), (swing(t, .2, -.7, 2., 3.5), swing(t, .15, -.4, 2., 3.5)), (swing(t, .08, .45, 1.6, 3.), swing(t, .1, .3, 1.5, 3.)), back=puff(t, .32, .20, .12), sway=swing(t, .14, -.20, 1.5, 3.5))
def breathe(t):   # released at .30 and blown for a quarter of a second more
    k = keys(t, [(0, READY), (.20, DRAW, .7), (.30, BLOW, 1.6), (.56, BLOW), (.82, READY)]); on = sst(.28, .32, t) * sst(.58, .52, t); add(k, 'headR', .16 * np.sin((t - .30) * 2 * pi / .5) * on, 0, 0); add(k, 'chestR', .10 * np.sin((t - .30) * 2 * pi / .5) * on, 0, 0); return hangs(k, (.28 * on + swing(t, .56, -.3, 1.6, 4.), .0), (-.25 * on, 0), (swing(t, .26, .55, 1.6, 3.), .1), back=.16 * on)
def wall(t): k = keys(t, [(0, READY), (.16, LOW, .8), (.30, RISE, 1.5), (.52, RISE), (.84, READY)]); return hangs(k, (swing(t, .17, .5, 1.7, 3.5), swing(t, .15, .75, 1.7, 3.5)), (swing(t, .2, -.7, 2., 3.5), swing(t, .15, .5, 2., 3.5)), (swing(t, .14, .5, 1.6, 3.), swing(t, .14, .5, 1.5, 3.)), sway=swing(t, .14, .34, 1.5, 3.5), wide=puff(t, .32, .14, .12))
def pyre(t):   # the butt strikes at .40; then her open hand comes up and shuts as the fire takes, at 1.30
    k = keys(t, [(0, READY), (.24, UP, .7), (.30, UP), (.40, SLAM, 2.2), (.54, SLAM), (.95, CALL), (1.18, CALL), (1.30, SHUT, 1.6), (1.55, SHUT), (1.90, READY)]); add(k, 'FingL', 0, 0, .12 * np.sin(t * 34) * sst(.8, 1.0, t) * sst(1.2, 1.1, t)); add(k, 'hip', 0, puff(t, .42, -.03, .03), 0)
    return hangs(k, (swing(t, .36, .8, 1.5, 3.) - .12 * sst(.0, .24, t) * sst(.4, .3, t), swing(t, .4, .3, 1.5, 3.)), (swing(t, .36, -.9, 1.9, 3.), swing(t, .4, .4, 1.9, 3.)), (swing(t, .39, .7, 1.7, 2.2), swing(t, .39, .4, 1.4, 2.2)), wide=puff(t, .46, .26, .10) - puff(t, .34, .06, .06))
def stun(t):   # as if the rope still held her
    a = t / 2.4 * 2 * pi; k = dict(HANG); add(k, 'hip', .05 * np.sin(a), .012 * np.cos(2 * a), .03 * np.cos(a)); add(k, 'hipR', .16 * np.sin(a + .6), .03 * np.cos(a), -.07 * np.sin(a)); add(k, 'chestR', .12 * np.sin(a + .3), .03 * np.cos(a), -.05 * np.sin(a)); add(k, 'headR', .08 * np.sin(a), .03 * np.cos(a), .04 * np.sin(a)); return hangs(k, (.15 + .05 * np.cos(a), .10 * np.sin(a - .6)), (.08, .12 * np.sin(a - .8)), (.10 * np.cos(a), .16 * np.sin(a - .5)), sway=.06 * np.sin(a - .7))
def die(t):   # a jerk, as at the end of a rope; a hand to the noose; then there is nothing holding her up
    k = keys(t, [(0, READY), (.09, CATCH, .5), (.34, CATCH), (.62, KNEES, 1.8), (.78, KNEES), (1.10, FLAT, 1.9), (2, FLAT)]); tw = sst(.09, .14, t) * sst(.42, .30, t); add(k, 'hipR', .14 * np.sin(t * 38) * tw, 0, .06 * np.sin(t * 31) * tw); add(k, 'hip', 0, .035 * abs(np.sin((t - 1.10) * 18)) * np.exp(-(t - 1.10) * 12) * (t > 1.10), 0)
    u = np.clip((t - .30) / .62, 0, 1)
    if u > 0: fall = u ** 2.2; k['loose'] = dict(Weapon=(A([-.62, .13, .30]), turn(-.5) @ turn(0, 0, pi / 2 + .0) @ turn(.9), fall, A([0, -.05, 0.])))
    return hangs(k, (swing(t, .09, -.5, 2., 4.) + .5 * sst(.8, 1.1, t), 0), (swing(t, .09, .6, 2., 4.), 0), (swing(t, .05, .5, 1.6, 2.) * (1 - sst(.6, .9, t)) + 1.45 * sst(.72, .95, t), swing(t, .3, .4, 1.5, 2.) * (1 - sst(.6, .9, t))), wide=puff(t, .60, .25, .12) - .25 * sst(.8, 1.1, t))
PALM = st((-.06, -.04, .0), (-.35, 1.03, .17), (.02, 1., .03), hip=(-.03, -.012, 0), hipR=(-.04, 0, .05), headR=(-.20, .12, CROOK), freeL=(.225, 1.53, .37), axL=(.2, .4, -1.), poleL=(.9, -.9, .0), FingL=(0, 0, -.05))
def streak(t):   # she lifts a handful of fire beside her face, plays with it, and her neck goes over with a crack and back
    k = keys(t, [(0, STAND), (.10, STAND), (.55, PALM), (9., PALM)]); s = t - .8; w = pi * s; on = sst(.4, .7, np.float64(t)); q = s % 2 if s > 0 else 0.; over = sst(.92, .98, np.float64(q)) * sst(1.95, 1.35, np.float64(q)); add(k, 'hip', .010 * np.sin(w), .005 * np.sin(2 * w), 0); add(k, 'chestR', .03 * np.sin(w), -.018 * np.sin(2 * w), .010 * np.sin(w)); add(k, 'headR', .06 * np.sin(w), .05 * np.sin(w + .6) - .05 * over, .03 * np.sin(w) - .46 * over + .05 * np.sin((q - .98) * 50) * np.exp(-(q - .98) * 14) * (q > .98))
    f = k['freeL']; k['freeL'] = (f[0] + .020 * np.sin(w) * on, f[1] + .024 * np.sin(2 * w) * on, f[2] + .016 * np.cos(w) * on); k['FingL'] = (0, 0, k['FingL'][2] - (.30 + .30 * np.sin(2 * w - .6)) * on); jolt = np.sin((q - .95) * 13) * np.exp(-(q - .95) * 4.5) * (q > .95)
    return hangs(k, (.05 * np.sin(w) + .10 * jolt, .06 * np.sin(w - .5) + .10 * jolt), (.03 * np.sin(w) + .12 * jolt, .05 * np.sin(w) + .12 * jolt), (.05 * np.sin(w), .05 * np.sin(2 * w)), sway=.015 * np.sin(w))
CLIPS = dict(idle=(7., 30, idle), ready=(1.6, 30, ready), walk=(RUN, 60, walk), attack=(.60, 60, attack), ability_q=(.74, 60, throw), ability_w=(.82, 60, breathe), ability_e=(.84, 60, wall), ability_r=(1.90, 60, pyre), stun=(2.4, 30, stun), streak=(2.8, 30, streak), die=(1.6, 60, die))
