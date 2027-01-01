"""Kratt's animations. He stalks on long thin legs with his head low, and the wheel on his back creaks round in every wind."""
from rig import *
FEET = dict(footL=((.05, 0, .14), .22, 0), footR=((-.06, 0, -.16), -.30, 0))
WIDE = dict(footL=((.16, 0, .26), .30, 0), footR=((-.16, 0, -.28), -.55, .15))
def body(chestR, freeL, freeR, wheel=0., jaw=0., tilt=(.0, .10), sash=0., skirt=0., **k):
    "wheel: how far it has turned. freeL is the rake, freeR the scythe, axL and axR where their width points"
    return dict(FEET, chestR=chestR, freeL=freeL, freeR=freeR, hal=((0, 1.2, -.3), (0, 1., 0), (0, 0, 1.)), rg=0., lg=0., Wheel=(tilt[0], tilt[1], wheel), Jaw=(0, jaw, 0), SashL=(0, -sash, 0), SkirtF=(0, -skirt, 0), SkirtB=(0, skirt, 0), **{'axL': (.3, .2, 1.), 'axR': (.35, -.10, 1.), 'poleL': (.9, .1, -.7), 'poleR': (-.9, .1, -.7), **k})
REST = body((.10, .30, 0), (.66, .86, .30), (-.62, .92, .22), hip=(0, -.12, -.05), hipR=(-.06, .10, 0), headR=(.04, .14, .05))
PROWL = body((.0, .52, 0), (.62, .92, .34), (-.66, .98, .06), hip=(0, -.14, -.02), hipR=(0, .20, 0), headR=(0, .10, 0), axR=(.10, .05, 1.), axL=(.2, .3, 1.), sash=.35, skirt=.16)
LOW = body((.0, .86, 0), (.50, .84, .46), (-.70, 1.16, -.16), hip=(0, -.36, .0), hipR=(0, .40, 0), headR=(0, .16, 0), axR=(.0, .45, -1.), axL=(.5, .2, .8), poleR=(-.9, .5, -.3), sash=.5, skirt=.24)   # creeping, the scythe laid back along his side
COCK = body((-.95, .16, 0), (.46, 1.04, .46), (-.82, 1.42, -.06), .0, .10, hip=(-.03, -.14, -.08), hipR=(-.55, .06, 0), headR=(-.10, .12, 0), axR=(-.5, .55, .25), poleR=(-.7, .3, -.9))
CUT = body((.62, .46, 0), (.72, .96, .02), (-.02, 1.02, .86), .0, .28, hip=(.04, -.22, .12), hipR=(.34, .16, 0), headR=(.10, .14, 0), axR=(.55, -.08, 1.), poleR=(-.9, .3, -.2), sash=-.3, **WIDE)
OVER = body((1.05, .40, 0), (.76, .96, -.10), (.34, 1.02, .66), .0, .20, hip=(.06, -.20, .08), hipR=(.60, .14, 0), headR=(.25, .14, 0), axR=(1., .0, .25), poleR=(-.8, .4, .3), sash=.2, **WIDE)
REAP0 = body((-1.25, .34, 0), (.34, 1.06, .56), (-.86, 1.10, .10), .0, .05, hip=(-.05, -.30, -.10), hipR=(-.80, .14, 0), headR=(-.05, .16, 0), axR=(-.75, .0, .55), poleR=(-.6, .6, -.8), sash=.3, **WIDE)
REAP1 = body((.0, .50, 0), (.66, 1.0, .10), (-.34, .96, .88), -.5, .40, hip=(.02, -.32, .14), hipR=(.0, .22, 0), headR=(.05, .12, 0), axR=(.05, .0, 1.), poleR=(-.9, .4, -.2), sash=-.4, skirt=.2, **WIDE)
REAP2 = body((1.20, .38, 0), (.78, 1.0, -.20), (.10, 1.00, .84), -1., .30, hip=(.07, -.26, .08), hipR=(.75, .16, 0), headR=(.35, .14, 0), axR=(.60, .0, .80), poleR=(-.8, .5, .2), sash=.2, skirt=.1, **WIDE)
REAR = body((.50, -.22, 0), (.72, 1.86, -.02), (-.72, .98, .10), .8, .55, hip=(0, -.06, -.12), hipR=(.25, -.06, 0), headR=(-.05, -.16, 0), axL=(-.7, .2, .5), poleL=(.9, .2, -.5), sash=.3)
REACH = body((-.42, .62, 0), (.26, 1.22, 1.06), (-.78, 1.02, -.16), 2.4, .65, hip=(0, -.24, .16), hipR=(-.20, .24, 0), headR=(.05, .0, 0), axL=(-1., .1, .1), poleL=(.9, .2, -.3), sash=-.5, skirt=.2, **WIDE)
HAUL = body((.55, .20, 0), (.44, 1.06, .26), (-.64, 1.00, .36), 6.2, .35, hip=(0, -.28, -.20), hipR=(.35, .02, 0), headR=(-.10, .22, 0), axL=(-.9, .1, .5), poleL=(.9, .1, -.6), sash=.5, skirt=-.1, **WIDE)
HUNCH = body((.0, .96, 0), (.24, 1.02, .50), (-.26, 1.02, .50), 1.5, .0, hip=(0, -.44, -.02), hipR=(0, .44, 0), headR=(0, .50, 0), axL=(-.6, .4, .6), axR=(.6, .4, .6), poleL=(1., .2, -.2), poleR=(-1., .2, -.2))
WHIRL = body((.0, .16, 0), (1.06, 1.40, .0), (-1.06, 1.30, .0), .0, .8, (.0, -.25), hip=(0, -.14, 0), hipR=(0, .06, 0), headR=(.0, .22, 0), axL=(.1, .2, 1.), axR=(-.72, .05, .70), poleL=(.1, 1., -.4), poleR=(-.1, 1., -.4), sash=-1.1, skirt=.75, footL=((.06, .06, .16), .5, .45), footR=((-.06, .0, -.14), -.4, .25))
def idle(t):
    w = t * pi * .8; b = np.sin(w); k = dict(REST); k['chestR'] = (.10 + .05 * np.sin(w * .5), .30 - .03 * b, .02 * np.sin(w * .5)); k['hip'] = (.016 * np.sin(w), -.12 + .012 * b, -.05)
    tick = sum(np.exp(-((t - a) / .05) ** 2) for a in (.9, 1.7)); k['headR'] = (.04 + .16 * np.sin(w * .5 - .6), .14 + .03 * np.sin(w - .5), .05 + .22 * sst_(t, .80, .88) * (1 - sst_(t, 1.62, 1.72)) + .03 * tick); k['Jaw'] = (0, .06 * np.sin(w * 2), 0); k['Wheel'] = (.0, .10 + .02 * b, .30 * np.sin(w * .5))
    for s, a in (('L', 0), ('R', 1.)): f = k['free' + s]; k['free' + s] = (f[0], f[1] + .018 * np.sin(w - a), f[2] + .02 * np.sin(w * .5 - a))
    k['SashL'] = (.06 * np.sin(w - 1), .0, 0); return k
def sst_(t, a, b): u = np.clip((t - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def gait(t, T, P, step, lift, arm, low, bob, tw):
    ph = t / T * 2 * pi; k = run(ph, P, step=step, lift=lift, bob=bob, tw=tw, low=low); s = np.sin(ph + .5)
    f = P['freeL']; k['freeL'] = (f[0], f[1] + .05 * max(s, 0), f[2] + arm * s); f = P['freeR']; k['freeR'] = (f[0], f[1] + .05 * max(-s, 0), f[2] - arm * s); h = P['headR']; k['headR'] = (.06 * np.sin(ph), h[1] + .04 * np.cos(2 * ph), .07 * np.sin(ph)); k['Wheel'] = (.03 * np.sin(ph), .10 + .03 * np.sin(2 * ph), -2 * pi * t / T / 10 * 2); k['Jaw'] = (0, .10 * np.sin(2 * ph), 0); q = P['SashL'][1]; k['SashL'] = (.15 * np.sin(ph), q - .12 * np.sin(2 * ph), 0); return k
def walk(t): return gait(t, .80, PROWL, .54, .34, .20, .02, .035, .22)
def stalk(t): return gait(t, .56, LOW, .60, .30, .08, .0, .025, .12)
def attack(t): return keys(t, [(0, REST), (.14, COCK), (.22, CUT, 1.5), (.30, OVER, .7), (.54, REST)])
def reap(t): return keys(t, [(0, REST), (.24, REAP0), (.30, REAP0), (.40, REAP1, 1.3), (.52, REAP2, .8), (.60, REAP2), (.84, REST)])
def slip(t): return keys(t, [(0, REST), (.12, HUNCH), (.24, HUNCH), (.50, LOW)])
def draw(t): return keys(t, [(0, REST), (.20, REAR), (.27, REAR), (.38, REACH, 1.4), (.50, REACH), (.74, HAUL, 1.3), (.82, HAUL), (1.02, dict(REST, Wheel=(0, .10, 2 * pi)))])
def storm(t): return keys(t, [(0, REST), (.16, HUNCH), (.25, WHIRL, .8)])
def whirl(t):
    a = t / .40 * 2 * pi; k = dict(WHIRL); k['root'] = a; k['Wheel'] = (0, -.25, -a * 1.); k['hip'] = (.03 * np.cos(a), -.14 + .02 * np.sin(a), .03 * np.sin(a)); k['headR'] = (0, .22, .06 * np.sin(a)); return k
def stun(t): a = t / 1.2 * 2 * pi; return body((.14 * np.sin(a), .58, .14 * np.cos(a)), (.52, .72, .28 + .08 * np.sin(a)), (-.52, .76, .26 - .08 * np.sin(a)), .5 * np.sin(a), .45, hip=(.06 * np.cos(a), -.26, -.02), hipR=(0, .16, .06 * np.cos(a)), headR=(.45 * np.sin(a), .46, .26 * np.cos(a)))
CLIPS = dict(idle=(5., 20, idle), walk=(.80, 30, walk), stalk=(.56, 30, stalk), attack=(.54, 40, attack), ability_q=(.84, 40, reap), ability_w=(.50, 30, slip), ability_e=(1.02, 30, draw), ability_r=(.25, 30, storm), whirl=(.40, 40, whirl), stun=(1.2, 20, stun))
