"""Kratt's animations. He stalks on long thin legs with his head low, and the wheel on his back creaks round in every wind."""
from rig import *
FEET = dict(footL=((.05, 0, .14), .22, 0), footR=((-.06, 0, -.16), -.30, 0))
WIDE = dict(footL=((.16, 0, .26), .30, 0), footR=((-.16, 0, -.28), -.55, .15))
def body(chestR, freeL, freeR, wheel=0., jaw=0., tilt=(.0, .10), sash=0., skirt=0., **k):
    "wheel: how far it has turned. freeL is the rake, freeR the scythe, axL and axR where their width points"
    return dict(FEET, chestR=chestR, freeL=freeL, freeR=freeR, hal=((0, 1.2, -.3), (0, 1., 0), (0, 0, 1.)), rg=0., lg=0., Wheel=(tilt[0], tilt[1], wheel), Jaw=(0, jaw + .24, 0), SashL=(0, -sash, 0), SkirtF=(0, -skirt, 0), SkirtB=(0, skirt, 0), **{'axL': (.3, .2, 1.), 'axR': (.35, -.10, 1.), 'poleL': (.9, .1, -.7), 'poleR': (-.9, .1, -.7), **k})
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
    tick = sum(np.exp(-((t - a) / .05) ** 2) for a in (.9, 1.7)); k['headR'] = (.04 + .16 * np.sin(w * .5 - .6), .14 + .03 * np.sin(w - .5), .05 + .22 * sst_(t, .80, .88) * (1 - sst_(t, 1.62, 1.72)) + .03 * tick); k['Jaw'] = (0, .24 + .07 * np.sin(w * 2), 0); k['Wheel'] = (.0, .10 + .02 * b, .30 * np.sin(w * .5))
    for s, a in (('L', 0), ('R', 1.)): f = k['free' + s]; k['free' + s] = (f[0], f[1] + .018 * np.sin(w - a), f[2] + .02 * np.sin(w * .5 - a))
    k['SashL'] = (.06 * np.sin(w - 1), .0, 0); return k
def sst_(t, a, b): u = np.clip((t - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def gait(t, T, P, step, lift, arm, low, bob, tw):
    ph = t / T * 2 * pi; k = run(ph, P, step=step, lift=lift, bob=bob, tw=tw, low=low); s = np.sin(ph + .5)
    f = P['freeL']; k['freeL'] = (f[0], f[1] + .05 * max(s, 0), f[2] + arm * s); f = P['freeR']; k['freeR'] = (f[0], f[1] + .05 * max(-s, 0), f[2] - arm * s); h = P['headR']; k['headR'] = (.06 * np.sin(ph), h[1] + .04 * np.cos(2 * ph), .07 * np.sin(ph)); k['Wheel'] = (.03 * np.sin(ph), .10 + .03 * np.sin(2 * ph), -2 * pi * t / T / 10 * 2); k['Jaw'] = (0, .26 + .12 * np.sin(2 * ph), 0); q = P['SashL'][1]; k['SashL'] = (.15 * np.sin(ph), q - .12 * np.sin(2 * ph), 0); return k
def walk(t): return gait(t, .80, PROWL, .54, .34, .20, .02, .035, .22)
def stalk(t): return gait(t, .56, LOW, .60, .30, .08, .0, .025, .12)
def attack(t): return keys(t, [(0, REST), (.14, COCK), (.22, CUT, 1.5), (.30, OVER, .7), (.54, REST)])
def reap(t): return keys(t, [(0, REST), (.24, REAP0), (.30, REAP0), (.40, REAP1, 1.3), (.52, REAP2, .8), (.60, REAP2), (.84, REST)])
def slip(t): return keys(t, [(0, REST), (.12, HUNCH), (.24, HUNCH), (.50, LOW)])
def draw(t): return keys(t, [(0, REST), (.20, REAR), (.27, REAR), (.38, REACH, 1.4), (.50, REACH), (.74, HAUL, 1.3), (.82, HAUL), (1.02, dict(REST, Wheel=(0, .10, 2 * pi)))])
def storm(t): return keys(t, [(0, REST), (.16, HUNCH), (.25, WHIRL, .8)])
# In the storm every piece comes off and flies round on its own. Each: how far out and how high it flies, where it starts on the circle, how many
# times it goes round, how fast it tumbles, and where its middle is, seen from its bone. Long sharp things fly outside, on the circle where he cuts.
STORM = 2.25
BITS = dict(Hips=(.62, .95, .3, 2.2, 5., (0, -.14, 0)), Chest=(1.02, 1.45, 3.6, 2.4, 6., (0, .02, 0)), Yoke=(1.50, 2.15, 1.9, 2.5, 7., (0, 0, 0)), Wheel=(1.72, 1.30, 5.1, 2.7, 9., (0, 0, 0)), Neck=(.50, 2.35, 0., 1.6, 1.2, (0, .20, .14)),
    Sickle=(1.95, 1.95, .8, 3.4, 13., (.12, .44, -.01)), Fork=(2.05, .85, 2.5, 3.2, 11., (-.13, .375, -.16)), **{'Hand.R': (2.25, 1.10, 4.3, 3.5, 0., (-.07, -.01, .52)), 'Hand.L': (2.10, 1.60, 1.2, 3.5, 0., (.09, -.18, .05)),
    'UpperArm.L': (1.25, 2.70, 2.2, 2.5, 8., (.17, -.19, 0)), 'UpperArm.R': (1.60, 2.55, 5.4, 2.5, 9., (-.17, -.19, 0)), 'Forearm.L': (1.35, .55, 4.9, 2.9, 10., (.14, -.16, .04)), 'Forearm.R': (1.75, 2.95, 3.3, 2.6, 9., (-.14, -.16, .04)),
    'Thigh.L': (1.15, .40, 1.5, 2.7, 8., (.02, -.26, 0)), 'Thigh.R': (1.60, .50, 3.1, 2.8, 9., (-.02, -.26, 0)), 'Shin.L': (1.00, 2.85, .9, 2.4, 8., (.01, -.26, 0)), 'Shin.R': (1.45, 1.85, 4.2, 2.6, 9., (-.01, -.26, 0)),
    'Foot.L': (1.30, .95, 5.9, 2.9, 7., (0, -.05, .08)), 'Foot.R': (1.90, .40, 5.7, 3.1, 8., (0, -.08, .08))})
GRIP = {s: np.stack([[x * .654, -.723, .224], [-x * .075, .232, .97], [-x * .753, -.651, .098]], 1) for s, x in (('L', 1), ('R', -1))}   # along the arm, along the tool, and off its face
TURN0 = np.array([.3, .8, .5]) / np.linalg.norm([.3, .8, .5])
def whirl(t):
    u = t / STORM; out = {}; k = dict(lerp(HUNCH, WHIRL, sst_(t, 0, .25)) if t < STORM * .5 else lerp(WHIRL, REST, sst_(t, STORM - .5, STORM - .15)))
    for i, (n, (r, y, a, laps, tum, mid)) in enumerate(BITS.items()):
        late = .10 * ((i * .618) % 1); w = sst_(t, late, late + .24) * (1 - sst_(t, STORM - .48 + late, STORM - .22 + late)); grow = .55 + .45 * sst_(t, .0, .50)
        b = a - laps * 2 * pi * u - .35 * np.sin(u * 2 * pi); rr = r * grow * (1 + .07 * np.sin(t * 5 + i * 2)); yy = y * (.75 + .25 * grow) + .16 * np.sin(t * 4.2 + i * 1.7); at = np.array([rr * np.sin(b), yy, rr * np.cos(b)]); face_ = turn(b)
        if n == 'Hand.R': m = face_ @ np.stack([[0, 0, 1.], [-1, 0, 0], [0, 1, 0]], 1) @ GRIP['R'].T   # the scythe lies flat and its point leads
        elif n == 'Hand.L': m = face_ @ np.stack([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]], 1) @ GRIP['L'].T   # the rake's teeth lead
        elif n == 'Neck': m = turn(.5 * np.sin(t * 5.2), .15 + .2 * np.sin(t * 6.1), .30 * np.sin(t * 4.3))   # the head always looks where he is going
        elif n == 'Wheel': m = face_ @ turn(0, pi / 2 - .35, 0) @ turn(0, 0, tum * t)
        else: ax = Ro.from_euler('YX', [i * 2.4, i * 1.1]).apply(TURN0); m = face_ @ Ro.from_rotvec(ax * (tum * t + i)).as_matrix()
        out[n] = (at, m, w, np.array(mid, float))
    k['loose'] = out; return k
def stun(t): a = t / 1.2 * 2 * pi; return body((.14 * np.sin(a), .58, .14 * np.cos(a)), (.52, .72, .28 + .08 * np.sin(a)), (-.52, .76, .26 - .08 * np.sin(a)), .5 * np.sin(a), .45, hip=(.06 * np.cos(a), -.26, -.02), hipR=(0, .16, .06 * np.cos(a)), headR=(.45 * np.sin(a), .46, .26 * np.cos(a)))
CLIPS = dict(idle=(5., 20, idle), walk=(.80, 30, walk), stalk=(.56, 30, stalk), attack=(.54, 40, attack), ability_q=(.84, 40, reap), ability_w=(.50, 30, slip), ability_e=(1.02, 30, draw), ability_r=(.25, 30, storm), whirl=(STORM, 40, whirl), stun=(1.2, 20, stun))
