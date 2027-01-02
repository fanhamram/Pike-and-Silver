"""Jacques's animations. A marksman, light on his feet and always watching. He carries the musket ready across his body, muzzle up past the left shoulder,
as the skirmisher on the left does in the picture Adam chose. His run and the way he brings the gun to his shoulder are a real man's, measured (human.py).
For a long shot he leans in over a bent front knee; for the longest he goes down on one knee."""
from rig import *
from jacques import S
import human
MAN = human.Body(S); PACE = 325 / 82.2   # metres a second he runs: his speed in the game over the size he is drawn at
F1 = dict(footL=((-.02, 0, .10), .22, 0), footR=((-.01, 0, -.10), -.42, 0))
def gun(chestR, at, d, u, **k):
    "a pose with the musket at a place on the chest, pointing along d with its top toward u, both given in the body's own space"
    c = turn(*chestR); return dict(F1, chestR=chestR, hal=(at, tuple(c.T @ nrm(A(d, float))), tuple(c.T @ A(u, float))), rg=0., **{'lg': .46, **k})
PORT = gun((-.14, .0, 0), (-.20, 1.05, .25), (.60, .78, .20), (-.3, .3, .9), hip=(0, -.025, 0), hipR=(-.10, .0, 0), headR=(.05, .04, 0), poleR=(-1., -.35, -.5), poleL=(.9, -.7, -.1))
READY = gun((-.38, .14, 0), (-.20, 1.08, .28), (.34, .58, .74), (-.4, .7, -.3), hip=(0, -.10, .0), hipR=(-.25, .06, 0), headR=(.02, .04, 0), poleR=(-.9, -.6, -.4), poleL=(.7, -.8, .1), footL=((.0, 0, .18), .15, 0), footR=((-.06, 0, -.20), -.65, 0))
TUCK = gun((-.10, .30, 0), (-.19, 1.06, .25), (.62, .66, .42), (-.3, .4, .8), headR=(0, 0, 0), hipR=(0, 0, 0), poleR=(-.9, -.5, -.5), poleL=(.9, -.7, -.1))
AIM = gun((-.86, .10, .02), (-.085, 1.435, .345), (0, .01, 1.), (0, 1., 0), hip=(.01, -.10, .05), hipR=(-.52, .05, 0), headR=(-.18, .14, .26), poleR=(-.9, -.25, -.1), poleL=(.35, -1., .1), footL=((.02, 0, .24), .05, 0), footR=((-.10, 0, -.28), -.85, 0))
KICK = gun((-1.02, -.16, .03), (-.095, 1.465, .250), (0, .24, 1.), (0, 1., -.1), hip=(0, -.06, -.07), hipR=(-.60, -.05, 0), headR=(-.20, -.04, .18), poleR=(-.9, -.35, -.1), poleL=(.35, -1., .1), footL=((.02, .02, .24), .05, -.16), footR=((-.10, 0, -.28), -.85, 0))
LEAN = dict(gun((-.92, .22, .03), (-.085, 1.435, .345), (0, .005, 1.), (0, 1., 0)), hip=(.02, -.24, .17), hipR=(-.55, .12, 0), headR=(-.22, .18, .30), poleR=(-.9, -.1, -.1), poleL=(.35, -1., .1), footL=((.02, 0, .42), .05, 0), footR=((-.12, .05, -.42), -.8, .35))
LEANK = dict(gun((-1.14, -.10, .05), (-.095, 1.47, .220), (0, .34, 1.), (0, 1., -.1)), hip=(.0, -.14, .0), hipR=(-.68, -.02, 0), headR=(-.24, -.06, .18), poleR=(-.9, -.35, -.1), poleL=(.35, -1., .1), footL=((.02, .03, .40), .05, -.20), footR=((-.12, .0, -.42), -.8, .1))
KNEEL = dict(gun((-.88, .14, .02), (-.085, 1.435, .345), (0, .01, 1.), (0, 1., 0)), hip=(-.02, -.54, .03), hipR=(-.55, .04, 0), headR=(-.20, .16, .28), poleR=(-.9, -.2, -.1), poleL=(.35, -1., .1), footL=((.02, 0, .46), .05, 0), footR=((-.06, .04, -.40), -.5, 1.25))
KNEELK = dict(KNEEL, **{k: v for k, v in gun((-1.14, -.20, .05), (-.095, 1.48, .200), (0, .48, 1.), (0, 1., -.1)).items() if k in ('chestR', 'hal')}, hip=(-.02, -.50, -.08), headR=(-.24, -.10, .16))
SNAP = gun((-.60, .16, 0), (-.20, 1.12, .24), (.0, .03, 1.), (0, 1., 0), hip=(.01, -.16, .08), hipR=(-.40, .10, 0), headR=(-.05, .08, .06), poleR=(-1., -.1, -.5), poleL=(.5, -1., .1), footL=((.02, 0, .32), .05, 0), footR=((-.10, .02, -.34), -.75, .2))
SNAPK = gun((-.82, -.10, 0), (-.22, 1.15, .12), (.0, .30, 1.), (0, 1., 0), hip=(.0, -.12, -.05), hipR=(-.50, .0, 0), headR=(-.05, -.02, .04), poleR=(-1., -.1, -.5), poleL=(.5, -1., .1), footL=((.02, .03, .32), .05, -.2), footR=((-.10, .0, -.34), -.75, 0))
LOW = gun((.16, .62, 0), (-.24, 1.08, .10), (-.35, .85, .05), (-.6, -.4, .4), hip=(.02, -.50, .06), hipR=(-.05, .30, 0), headR=(.10, .42, 0), freeL=(.20, .88, .56), poleR=(-.9, -.6, -.3), poleL=(.7, -.5, .1), footL=((.05, 0, .40), .10, 0), footR=((-.06, .04, -.36), -.4, 1.2))
REACH = gun((.35, .05, 0), (-.20, 1.10, .18), (-.20, .95, .15), (-.6, -.3, .4), hip=(0, -.14, -.02), hipR=(.1, .05, 0), headR=(.25, .2, 0), freeL=(.42, .98, -.16), poleR=(-.9, -.6, -.3), poleL=(.8, -.4, -.5))
STAGGER = gun((.50, -.34, .10), (-.22, 1.14, .24), (.45, .80, .25), (-.3, .3, .9), hip=(.02, -.08, -.20), hipR=(.35, -.12, .05), headR=(.3, -.5, .15), poleR=(-.9, -.5, -.4), freeL=(.66, 1.44, -.02), poleL=(.9, -.4, -.5), footL=((.0, .05, .14), .2, -.3), footR=((-.02, 0, -.36), -.4, 0))
SIT = dict(STAGGER, chestR=(.25, -.45, .10), hip=(.0, -.80, -.42), hipR=(.20, -.65, .05), headR=(.2, -.1, .1), freeR=(-.62, 1.10, -.20), axR=(-.2, .1, 1.), freeL=(.60, 1.15, -.22), footL=((.06, .02, .20), .3, -.2), footR=((-.04, 0, .06), -.4, 0))
SPRAWL = dict(SIT, chestR=(.22, -1.50, .04), hip=(.0, -.98, -.50), hipR=(.12, -1.42, 0), headR=(.7, -1.36, 0), freeR=(-.74, 1.62, -.06), freeL=(.72, 1.34, -.06), footL=((.10, .0, .30), .5, -.9), footR=((-.02, .0, -.10), -.3, 0))
def drape(k, back=0., sway=0.): return dict(k, Cape=(sway, .05 + back, 0), CapeTip=(sway * 1.4, .03 + back * .9, 0), TailL=(0, .03 + back * .6, sway * .5), TailR=(0, .03 + back * .6, sway * .5))
def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def idle(t):   # he looks one way, then the other, then listens; his weight goes with his eyes
    T = 6.; w = t / T * 2 * pi; b = np.sin(w * 3); k = dict(PORT); look = go(t, (.5, .28, .62), (1.9, .34, -1.24), (2.5, .16, .22), (3.0, .16, -.22), (3.9, .3, .62)); up = go(t, (4.5, .18, 1.), (5.3, .3, -1.)); add(k, 'headR', look, .02 * b - .16 * up, -.10 * look + .12 * up)
    add(k, 'chestR', .30 * look, -.018 * b + .02 * abs(look), 0); add(k, 'hipR', .12 * look, 0, .05 * look); add(k, 'hip', .05 * look, .007 * b - .02 * abs(look), 0); g, d, e = k['hal']; k['hal'] = ((g[0], g[1] + .008 * b + .03 * up, g[2]), d, e); k['plume'] = (.06 * np.sin(w * 3 - 1) + .1 * up, -.25 * look); return drape(k, .02 * np.sin(w * 2 - 1), .03 * np.sin(w * 3 - .5) - .06 * look)
def ready(t): w = t / 1.2 * 2 * pi; b = np.sin(w); k = dict(READY); add(k, 'hip', .012 * b, -.015 + .012 * np.cos(2 * w), 0); add(k, 'chestR', .03 * b, .012 * np.cos(2 * w), 0); add(k, 'headR', -.02 * b, 0, 0); k['plume'] = (.06 * np.cos(2 * w), .03 * b); return drape(k, .03, .03 * b)
RUN = MAN.time('run', PACE)
def walk(t):   # low and quick, head level, the musket kept still across him while his hips do the work
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; c = (-.10 + 1.25 * p['chestR'][0], .26 + .8 * (p['chestR'][1] - .2), .9 * p['chestR'][2]); k = dict(TUCK); k.update(MAN.legs(p, wide=1.1, ahead=.02, lift=1., low=.05)); k['chestR'] = c; h = k['hip']; k['hip'] = (0, -.08 + .75 * (h[1] + .08), 0); h = k['hipR']; k['hipR'] = (1.6 * h[0], h[1] + .08, 1.1 * h[2]); g, d, e = TUCK['hal']; k['hal'] = ((g[0] + .015 * np.sin(ph), g[1] + .022 * np.sin(2 * ph + .6), g[2]), d, e)
    k['headR'] = (.10 * np.sin(ph) * 0 + .14 * np.sin(ph * 1. + .9), -.01 + .02 * np.cos(2 * ph), .03 * np.sin(ph)); k['plume'] = (-.24 + .18 * np.sin(2 * ph + .4), .07 * np.sin(ph)); return drape(k, .46 + .14 * np.sin(2 * ph + .8), .14 * np.sin(ph))
def smoke(k, t, at, big=1.): k['plume'] = (puff(t, at + .05, .45 * big, .05), 0); return drape(k, puff(t, at + .07, .30 * big, .08) + .03)
def attack(t): return smoke(keys(t, [(0, READY), (.13, AIM, .6), (.20, AIM), (.235, KICK, .5), (.38, AIM), (.44, AIM), (.64, READY)]), t, .20)   # fires at .20
def long_(t): k = keys(t, [(0, READY), (.10, dict(READY, hip=(0, -.06, -.07))), (.28, LEAN, .6), (.55, LEAN), (.585, LEANK, .5), (.78, lerp(LEANK, AIM, .7)), (1.0, READY)]); add(k, 'hip', 0, .005 * np.sin(t * 9), .02 * sst(.28, .55, t)); return smoke(k, t, .55, 1.4)
def wound(t): return smoke(keys(t, [(0, READY), (.11, SNAP, .6), (.20, SNAP), (.235, SNAPK, .5), (.36, SNAP), (.56, READY)]), t, .20)
def pact(t): k = keys(t, [(0, READY), (.12, dict(READY, hip=(0, -.18, .02), chestR=(-.30, .30, 0))), (.38, KNEEL, .7), (1.0, KNEEL), (1.04, KNEELK, .5), (1.28, KNEEL), (1.42, KNEEL), (1.70, READY)]); still_ = sst(.38, .8, t) * (t < 1.); add(k, 'chestR', .006 * np.sin(t * 8) * (1 - still_), .03 * sst(.4, .95, t) * (t < 1.0), 0); return smoke(k, t, 1.0, 1.8)
def trap(t): return drape(keys(t, [(0, PORT), (.09, REACH, .7), (.25, LOW, 1.3), (.36, LOW), (.60, PORT)]), .10 + puff(t, .25, .2, .08))
def stun(t): a = t / 1.2 * 2 * pi; k = gun((-.20 + .18 * np.sin(a), .42, .20 * np.cos(a)), (-.16, 1.04, .24), (.45, .85, .20), (-.5, .2, .4), hip=(.10 * np.cos(a), -.18, .05 * np.sin(a)), hipR=(-.2, .10, .09 * np.cos(a)), headR=(.42 * np.sin(a + .5), .50, .34 * np.cos(a + .5)), plume=(.18 * np.sin(a), .16 * np.cos(a))); return drape(k, .05, .14 * np.cos(a))
def die(t):   # knocked back off his feet, sits down hard and goes over on his back, and the musket leaves his hands
    k = keys(t, [(0, PORT), (.12, STAGGER, .6), (.26, dict(STAGGER, hip=(.02, -.20, -.34))), (.52, SIT, 1.7), (.80, SPRAWL, 1.5), (2, SPRAWL)]); b = t - .80; add(k, 'hip', 0, .05 * abs(np.sin(b * 16)) * np.exp(-b * 9) * (b > 0), 0); add(k, 'headR', 0, puff(t, .86, .22, .05), 0)
    q = (t - .24) / .46; u = np.clip(q, 0, 1); hop = .5 * 4 * u * (1 - u) * .5 + (.05 * abs(np.sin((q - 1) * 9)) * np.exp(-(q - 1) * 4) if q > 1 else 0)
    if q > 0: k['loose'] = dict(Weapon=(A([.62, .05 + hop, .42]), turn(.9) @ turn(0, pi / 2, 0) @ turn(0, 0, 1.2), u, A([0, .5, 0.])))
    k['plume'] = (-.3 * (t < .5), .1); return drape(k, -.05 if t > .5 else .25)
SLOPE = gun((-.14, -.05, .03), (-.27, 1.16, .20), (-.20, .80, -.62), (-.1, .6, .8), hip=(-.04, -.015, 0), hipR=(-.08, .0, -.05), headR=(.10, .04, .03), poleR=(-.9, -.5, -.3), freeL=(.34, .96, .20), axL=(.1, .3, 1.), poleL=(.9, -.5, -.6))
TIP = dict(SLOPE, chestR=(-.02, -.08, .03), headR=(-.16, .08, .08), freeL=(.15, 1.79, .25), axL=(-.7, .2, .6), poleL=(1., -.35, .15))
def streak(t):   # the musket goes up on his shoulder, and he touches his hat to whoever is next
    k = keys(t, [(0, SLOPE), (.22, SLOPE), (.60, TIP), (9., TIP)]); s = t - .8; w = pi * s; nod = puff(s, .45, 1., .22); add(k, 'hip', .012 * np.sin(w), .006 * np.sin(2 * w), 0); add(k, 'chestR', .03 * np.sin(w), -.016 * np.sin(2 * w), .012 * np.sin(w)); add(k, 'headR', .05 * np.sin(w) - .04 * nod, .20 * nod, .05 * np.sin(w)); f = k['freeL']; k['freeL'] = (f[0], f[1] - .030 * nod, f[2] + .035 * nod); k['plume'] = (.10 * np.sin(w - .8) + .2 * nod, .08 * np.sin(w)); return drape(k, .04 + .03 * np.sin(w), .05 * np.sin(w))
CLIPS = dict(idle=(6., 30, idle), ready=(1.2, 30, ready), walk=(RUN, 60, walk), attack=(.64, 60, attack), ability_q=(1.0, 60, long_), ability_w=(.60, 60, trap), ability_e=(.56, 60, wound), ability_r=(1.70, 60, pact), stun=(1.2, 30, stun), streak=(2.8, 30, streak), die=(1.4, 60, die))
