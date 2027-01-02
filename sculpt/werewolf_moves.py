"""How the werewolf moves: a man's body doing a beast's work.
It runs on all fours, but as a person does who tries it, because a man's legs are longer than his arms: the hips stay higher than the shoulders, the back hardly bends, the knees come up outside the arms, the
palms are set down flat, and the head has to be held up to see. The feet land one after the other, right and then left, and then the hands in the same order, with all four off the ground before it starts
again: a gallop. Standing, it is a man again. It looks at its own hand, just as Wolfe looks at his.
Everything here is given in the figure's own space, in metres, with the ground at 0. ball: where the ball of a foot stands, how far the heel is raised from there, and how far it is turned out.
handL, handR: where the wrist is, which way the fingers and the palm face, and where the elbow points."""
from rig import *
from werewolf import S, BALL, HAND, own, kit
from wolfe import frame_of
from wolfe_moves import curl, puff, add, shift
TALL = 2.055; PACE = 375 / (190 / TALL)   # metres a second it runs: its speed in the game over the size it is drawn at
K_ = kit(S, own); J = {b[0]: b[2] for b in K_.bones}
def _rig():
    G = {}
    for s, x in (('L', 1), ('R', -1)): R_ = frame_of(J['Hand.' + s], J['Forearm.' + s], x); G[s] = (J['Hand.' + s] + R_[:, 0] * .088 * HAND, R_[:, 0], R_[:, 1], R_[:, 2])
    return Rig(dict(bones=K_.bones, grips=G))
RIG = _rig()
def fit(k):
    "turns a pose given in the figure's space into what rig.py wants"
    k = dict(k, hal=((0, 1., .6), (0, 1., 0), (1., 0, 0)), rg=0., lg=.3)
    for s, x in (('L', 1), ('R', -1)):
        b, p, yaw, toe = k.pop('ball' + s); R = turn(yaw * x, p); m = A([x, 1, 1]); k['foot' + s] = (tuple(A(b) + R @ (J['Foot.' + s] - BALL * m) - J['Foot.' + s]), yaw * x, p); k['Toe' + s] = (0, toe - p if toe < 9 else 0, 0)
        k['plant' + s] = k.pop('hand' + s); f, t = k.pop('claw' + s); k['Fing' + s] = curl(RIG.G, s, f); k['Tip' + s] = curl(RIG.G, s, t); k.setdefault('knee' + s, (.45 * x, 0, 1.))
    a, y, c = k.pop('tail'); k['Tail1'] = (y, a, 0); k['Tail2'] = (y * 1.2, c, 0); k['Tail3'] = (y * 1.3, c * 1.2, 0); k['Jaw'] = (0, k.pop('jaw'), 0); e = k.pop('ears'); k['EarL'] = (-.5 * e, -.9 * e, -.25 * e); k['EarR'] = (.5 * e, -.9 * e, .25 * e)
    h, c, b, fl, sc = k.pop('hang'); k['Horn'] = (b, h, b * .6 + .55 * sst(.15, .9, -h)); k['TailL'] = (b * .4, c, fl); k['TailR'] = (b * .4, c, -fl); k['Scarf'] = (b * .5, sc, b); return k
def mir(h): return tuple((-v[0], *v[1:]) for v in h)   # the same for the right hand

# ---------------------------------------------------------------- poses. ball = (place, heel, turned out, toes: 0 flat on the ground); tail = (up, aside, curl); hang = (horn, coat, aside, coat spread, neckcloth)
DANGLE = ((.600, .850, .215), (.05, -.95, .30), (-1., .05, -.15), (.8, 0, -1.)); FLAT = lambda x, z, y=.100: ((x, y, z), (.06 * np.sign(x), -.04, 1.), (0, -1., 0), (.55 * np.sign(x), .25, -1.))
def pose(**k): return dict(dict(hip=(0, 0, 0), hipR=(0, 0, 0), chestR=(0, 0, 0), headR=(0, 0, 0), handL=DANGLE, handR=mir(DANGLE), clawL=(.25, .30), clawR=(.25, .30), jaw=.10, ears=0., tail=(.0, 0, 0), hang=(0, 0, 0, 0, 0)), **k)
STAND = pose(hip=(-.02, -.02, .02), hipR=(-.04, -.06, -.02), chestR=(0, -.02, .02), headR=(.0, .08, 0), ballL=((.235, .06, .120), 0, .22, 0), ballR=((-.245, .06, -.010), 0, .34, 0))
LOOK = dict(STAND, hip=(.01, -.05, .0), chestR=(-.06, .10, -.02), headR=(-.32, .38, -.05), handR=((-.330, 1.270, .560), (.18, .92, .20), (.25, .10, -1.), (-1., -.7, -.2)), clawR=(.30, .45), jaw=.05, ears=.35)
READY = pose(hip=(.0, -.370, -.14), hipR=(-.12, .80, -.02), chestR=(-.16, .98, -.04), headR=(.02, .06, .03), ballL=((.290, .06, .060), .15, .35, 0), ballR=((-.300, .06, -.270), .35, .40, 0), handL=FLAT(.30, .58), handR=((-.560, .560, .220), (-.05, -.30, .95), (.45, -.85, .1), (-1., .3, -.8)), clawL=(-.24, -.38), clawR=(.20, .50), jaw=.24, ears=.45, tail=(.35, 0, .12), hang=(-.5, .05, 0, .08, .05))
def puts(k, **m): return dict(k, **m)

def idle(t):   # it breathes, holds up its own hand and looks at it, shakes it off, and puts its nose in the wind
    T = 7.0; w = t / T * 2 * pi; b = np.sin(4 * w); k = keys(t, [(0, STAND), (1.2, STAND), (2.1, LOOK), (3.3, LOOK), (3.75, STAND), (T, STAND)]); g = sst(2.5, 2.9, t) * sst(3.7, 3.4, t); f, u = k['clawR']; k['clawR'] = (f + .75 * g + .06 * np.sin(t * 27) * g, u + .7 * g); k['clawL'] = (.25 + .10 * b, .3 + .12 * b)
    sh = sst(3.55, 3.7, t) * sst(4.35, 4.0, t) * np.sin((t - 3.6) * 21); nose = sst(4.6, 5.1, t) * sst(6.8, 6.2, t); sn = nose * np.sin(t * 15) * .5; add(k, 'hip', .010 * np.sin(w), .012 * b - .01 * nose, 0); add(k, 'chestR', .03 * np.sin(w) + .10 * sh, -.035 * b - .10 * nose, .02 * np.sin(w)); add(k, 'headR', .34 * sh + .30 * nose * np.sin((t - 4.6) * 1.9), .02 * b - .38 * nose + .025 * sn, .16 * sh)
    shift(k, 'handL', (.006 * b, .018 * b, .010 * b)); shift(k, 'handR', (-.006 * b + .03 * sh, .018 * b, .010 * b)); k['jaw'] += .10 * (.5 + .5 * b) * (1 - nose) + .03 * sn; k['ears'] += .5 * abs(sh) - .15 * nose + .35 * puff(t, 1.0, 1., .07) + .35 * puff(t, 5.9, 1., .06); k['tail'] = (.05 + .04 * b + .12 * nose, .22 * np.sin(2 * w), .05 * np.cos(2 * w)); k['hang'] = (.03 * b, .03 * b, .05 * np.sin(2 * w) + .2 * sh, .02, .03 + .02 * b); return k
def ready(t):
    w = t / 1.2 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(READY); add(k, 'hip', .016 * b, .012 * c, .012 * b); add(k, 'chestR', .03 * b, .018 * c, .02 * b); add(k, 'headR', .05 * b, .02 * c, .02 * b); shift(k, 'handR', (.01 * b, .025 * c, .02 * b)); k['clawR'] = (.20 + .16 * b, .5 + .2 * b); k['jaw'] = .24 + .07 * c; k['tail'] = (.35 + .06 * c, .30 * b, .12); k['hang'] = (-.5 + .04 * c, .05 + .03 * c, .05 * b, .08, .05 + .03 * c); return k

# ---------------------------------------------------------------- the run
RUN, DUTY = .54, .275; STEP = PACE * RUN * DUTY   # how long four footfalls take, for what share of it each holds the ground, and how far the body goes over it meanwhile
LANDS = dict(ballR=.0, ballL=.13, handR=.43, handL=.56)
def sweep(u, at, z1, keep=.55):
    "one foot or hand: where it is fore and aft, how far through its time on the ground (or None), and how far through the air"
    v = (u - at) % 1; z0 = z1 - STEP
    if v < DUTY: q = v / DUTY; return z1 - STEP * q, q, None
    w = (v - DUTY) / (1 - DUTY); m = -STEP / DUTY * (1 - DUTY) * keep; return z0 * (2 * w ** 3 - 3 * w * w + 1) + m * (w ** 3 - 2 * w * w + w) + z1 * (3 * w * w - 2 * w ** 3) + m * (w ** 3 - w * w), None, w
def level(hipy, shy, hz, bend):
    "how far the trunk leans, so that hips and shoulders are at these heights"
    a, b = .6, 1.9
    for _ in range(22):
        p = (a + b) / 2; H, C = turn(0, p - bend), turn(0, p + bend); mid = Ro.from_matrix(np.stack([H, C])).mean().as_matrix(); y = hipy + (H @ (J['Spine'] - J['Hips']) + mid @ (J['Chest'] - J['Spine']) + C @ (J['UpperArm.L'] - J['Chest']))[1]
        if y > shy: a = p
        else: b = p
    return p
def walk(t):
    u = (t / RUN) % 1; w = 2 * pi * u; C = lambda at: np.cos(w - 2 * pi * at); hy = .930 - .036 * C(.21); sy = .828 - .062 * C(.64); bend = .05 + .10 * C(.92); p = level(hy, sy, 0, bend); hz = -.40 + .02 * C(.45); k = pose(hip=(.015 * C(.1), hy - J['Hips'][1], hz - J['Hips'][2]), hipR=(.07 * C(.30), p - bend, .05 * C(.0)), chestR=(-.06 * C(.75), p + bend, .05 * C(.50)), headR=(.02 * C(.5), .10 - .09 * C(.64), .03 * C(.5)))
    for s, x in (('L', 1), ('R', -1)):
        z, q, a = sweep(u, LANDS['ball' + s], .0)
        if a is None: heel = .10 - .18 * np.sin(pi * min(q * 1.5, 1)) + .75 * sst(.45, 1., q); k['ball' + s] = ((.285 * x, .06, z), heel, .22, 0.)
        else: up = .30 * np.sin(pi * a) ** .9 + .05 * (1 - a) * a; k['ball' + s] = ((.285 * x + .035 * x * np.sin(pi * a), .06 + up, z), .85 + .55 * np.sin(pi * min(a * 1.5, 1)) - .75 * sst(.35, 1., a), .22, (.85 * (1 - sst(0, .25, a)) * 0 + .35 * np.sin(pi * a)) if a > .12 else .35 * a / .12)
        k['knee' + s] = (.62 * x, .1, 1.)
        z, q, a = sweep(u, LANDS['hand' + s], .575)
        if a is None: r = sst(.50, 1., q); th = .03 + .62 * r; y = .100 + .15 * np.sin(.62 * r); c = (-.24 - .62 * r, -.38)
        else: th = prof(A([a]), [(0, .65), (.34, 1.95), (.62, 1.40), (.88, .25), (1, .03)])[0]; y = .100 + (.15 + .22 * sst(0, .20, a)) * max(np.sin(th), 0) * sst(1.02, .90, a) + .05 * np.sin(pi * a); b = np.sin(pi * a); c = (-.86 + .62 * sst(0, .22, a) + .60 * b * sst(.1, .3, a), -.38 + .80 * b)
        k['hand' + s] = ((.215 * x + .06 * x * (np.sin(pi * a) if q is None else 0), y, z), (.05 * x, -np.sin(th), np.cos(th)), (0, -np.cos(th), -np.sin(th)), (.60 * x, .25, -1.)); k['claw' + s] = c
    k['jaw'] = .26 + .08 * C(.2); k['ears'] = .75 + .10 * C(.5); k['tail'] = (.02 + .16 * C(.75), .10 * C(.3), .10 * C(.60)); k['hang'] = (-.95 + .22 * C(.45), -.05 + .20 * C(.80), .06 * C(.2), .12 + .05 * C(.5), .22 + .16 * C(.95)); return k

# ---------------------------------------------------------------- blows
COCK = puts(READY, hip=(.02, -.20, -.16), hipR=(.20, .42, .03), chestR=(.62, .40, .06), headR=(.05, .05, .0), handL=((.800, 1.500, -.020), (.35, .85, .30), (-.25, .10, 1.), (1., -.3, -.9)), handR=((-.560, .700, .420), (-.05, -.35, .95), (.45, -.85, .1), (-1., .3, -.8)), clawL=(-.10, .55), jaw=.35, ballR=((-.300, .06, -.290), .20, .40, 0))
RAKE = puts(READY, hip=(.0, -.27, .08), hipR=(-.22, .55, -.04), chestR=(-.45, .72, -.10), headR=(-.05, .12, .05), ballL=((.290, .06, .180), .05, .35, 0), ballR=((-.300, .06, -.290), .75, .40, 0), handL=((.240, .930, .920), (-.55, -.15, .85), (-.80, -.30, -.50), (1., .4, -.3)), handR=((-.620, .780, .050), (-.25, -.60, .75), (.45, -.75, .4), (-1., .3, -.8)), clawL=(-.05, .60), jaw=.55)
DONE = puts(RAKE, hipR=(-.36, .60, -.06), chestR=(-.85, .80, -.14), headR=(-.10, .10, .06), handL=((-.330, .560, .600), (-.85, -.50, .10), (-.35, -.30, -.90), (.7, .5, .6)), clawL=(.30, .75), jaw=.40)
def attack(t):   # the left arm, the wolf's own, tears from high outside across to the other knee. The claws are through at .22
    k = keys(t, [(0, READY), (.125, COCK, .7), (.215, RAKE, 1.6), (.300, DONE, .8), (.40, DONE), (.70, READY)]); k['tail'] = (.35 + .25 * puff(t, .24, 1., .10), .5 * puff(t, .12, 1., .07) - .7 * puff(t, .30, 1., .10), .1); k['hang'] = (-.45, .10 * puff(t, .3, 1., .1), .30 * puff(t, .33, 1., .10), .10, .05 + .35 * puff(t, .26, 1., .08)); k['ears'] = .8; return k
COIL = puts(READY, hip=(0, -.48, -.26), hipR=(0, 1.02, 0), chestR=(0, 1.16, 0), headR=(0, -.02, 0), ballL=((.290, .06, .030), .30, .35, 0), ballR=((-.290, .06, -.060), .30, .35, 0), handL=FLAT(.30, .52), handR=FLAT(-.30, .52), clawR=(-.24, -.38), jaw=.10, ears=.9, tail=(.10, 0, .2))
FLY = puts(COIL, hip=(0, .12, -.10), hipR=(0, 1.00, 0), chestR=(0, .92, 0), headR=(0, .05, 0), ballL=((.240, .42, -1.000), 1.55, .15, 9), ballR=((-.250, .55, -.860), 1.55, .15, 9), handL=((.420, 1.330, .960), (.10, .35, 1.), (-.20, -1., .45), (1., -.1, -.3)), handR=((-.420, 1.330, .960), (-.10, .35, 1.), (.20, -1., .45), (-1., -.1, -.3)), clawL=(-.15, .60), clawR=(-.15, .60), jaw=.68, tail=(.30, 0, .15), hang=(-.9, .15, 0, .2, .45))
TUCK = puts(FLY, hip=(0, .02, -.06), hipR=(0, 1.05, 0), chestR=(0, 1.15, 0), ballL=((.280, .46, -.120), .75, .3, 9), ballR=((-.280, .46, -.160), .75, .3, 9), handL=((.360, .640, .860), (.05, -.45, 1.), (0, -1., -.45), (1., .2, -.3)), handR=((-.360, .640, .860), (-.05, -.45, 1.), (0, -1., -.45), (-1., .2, -.3)), clawL=(.10, .75), clawR=(.10, .75))
PIN = puts(COIL, hip=(0, -.34, -.12), hipR=(0, 1.10, 0), chestR=(0, 1.34, 0), headR=(0, .30, 0), ballL=((.300, .06, .060), .40, .35, 0), ballR=((-.300, .06, .020), .40, .35, 0), handL=FLAT(.27, .60), handR=FLAT(-.27, .60), clawL=(.10, .45), clawR=(.10, .45), jaw=.60, tail=(.45, 0, .2), hang=(-.6, .25, 0, .1, .3))
def leap(t):   # it gathers itself, springs at .14 and comes down with both hands at .46
    k = keys(t, [(0, READY), (.12, COIL, .7), (.22, FLY, .8), (.34, FLY), (.41, TUCK), (.47, PIN, 1.4), (.56, PIN), (.85, READY)]); q = np.clip((t - .14) / .32, 0, 1); add(k, 'hip', 0, .42 * 4 * q * (1 - q) * (1 if 0 < q < 1 else 0), 0); h = .42 * 4 * q * (1 - q)
    for n in ('ballL', 'ballR', 'handL', 'handR'): shift(k, n, (0, h, 0)) if n[0] == 'h' else k.update({n: (tuple(A(k[n][0]) + [0, h, 0]), *k[n][1:])})
    k['tail'] = (k['tail'][0] + .4 * puff(t, .50, 1., .06), .1 * np.sin(t * 20), k['tail'][2]); return k
SEIZE = puts(PIN, hip=(0, -.22, .02), hipR=(0, .70, 0), chestR=(0, .82, 0), headR=(0, -.10, 0), ballL=((.290, .06, .200), .10, .35, 0), ballR=((-.300, .06, -.260), .55, .35, 0), handL=((.330, .900, .880), (-.35, -.05, 1.), (-.85, -.40, -.2), (1., .2, -.3)), handR=((-.330, .900, .880), (.35, -.05, 1.), (.85, -.40, -.2), (-1., .2, -.3)), clawL=(.0, .45), clawR=(.0, .45), jaw=.75)
BITE = puts(SEIZE, hip=(0, -.30, .08), hipR=(0, .85, 0), chestR=(0, 1.08, 0), headR=(0, .55, 0), handL=((.260, .700, .760), (-.45, -.25, .9), (-.85, -.40, -.3), (1., .3, -.3)), handR=((-.260, .700, .760), (.45, -.25, .9), (.85, -.40, -.3), (-1., .3, -.3)), clawL=(.70, .85), clawR=(.70, .85), jaw=.16)
def maul(t):   # both hands take hold, the jaws shut at .24, and it shakes what it has caught and tears
    k = keys(t, [(0, READY), (.13, SEIZE, .7), (.18, SEIZE), (.24, BITE, 1.5), (.72, BITE), (1.0, READY)]); g = sst(.27, .36, t) * sst(.80, .66, t); a = (t - .28) * 2 * pi / .165; s = g * np.sin(a); add(k, 'headR', .55 * s, .10 * g * np.cos(2 * a), .45 * s); add(k, 'chestR', .20 * s, 0, .12 * s); add(k, 'hip', .03 * s, .02 * g * np.cos(2 * a), 0); shift(k, 'handL', (.05 * s, .10 * s, -.05 * s)); shift(k, 'handR', (.05 * s, -.10 * s, .05 * s))
    k['jaw'] += .08 * g * (np.cos(2 * a) > .3); k['ears'] = 1.; k['tail'] = (.45, -.5 * s, .1); k['hang'] = (-.5 + .1 * s, .1, .25 * s, .1, .2 + .15 * abs(s)); return k
TALLEST = puts(STAND, hip=(0, .030, .03), hipR=(0, -.28, 0), chestR=(0, -.46, 0), headR=(0, -1.12, 0), handL=((.800, 1.060, -.160), (.55, -.70, .25), (-.2, .1, 1.), (.6, .1, -1.)), handR=((-.800, 1.060, -.160), (-.55, -.70, .25), (.2, .1, 1.), (-.6, .1, -1.)), clawL=(-.15, .75), clawR=(-.15, .75), ballL=((.280, .06, .140), .0, .35, 0), ballR=((-.290, .06, -.060), .10, .40, 0), jaw=.72, ears=1., tail=(-.25, 0, -.1), hang=(.05, .0, 0, .15, .10))
GASP = puts(STAND, hip=(0, -.16, -.02), hipR=(0, .25, 0), chestR=(0, .42, 0), headR=(0, .50, 0), handL=((.500, .780, .360), (-.2, -.90, .3), (-1., 0, -.2), (1., .1, -.8)), handR=((-.500, .780, .360), (.2, -.90, .3), (1., 0, -.2), (-1., .1, -.8)), clawL=(.9, .9), clawR=(.9, .9), ballL=((.280, .06, .140), .10, .35, 0), ballR=((-.290, .06, -.060), .20, .40, 0), jaw=.05, ears=.6, hang=(-.3, .05, 0, .05, .05))
def howl(t):   # it doubles over, draws breath, and throws its head back. The howl begins at .28
    k = keys(t, [(0, READY), (.14, GASP, .8), (.28, TALLEST, .8), (.86, TALLEST), (1.15, READY)]); g = sst(.26, .32, t) * sst(.95, .80, t); v = g * np.sin(t * 2 * pi * 13); add(k, 'headR', .05 * g * np.sin(t * 9), .025 * v - .08 * g * sst(.3, .8, t), .0); add(k, 'chestR', 0, .012 * v - .05 * g * sst(.3, .8, t), 0); add(k, 'hip', 0, .02 * g * sst(.3, .8, t), 0); k['jaw'] += .05 * v; k['clawL'] = tuple(c + .06 * v for c in k['clawL']); k['clawR'] = tuple(c - .06 * v for c in k['clawR']); k['tail'] = (k['tail'][0], .12 * np.sin(t * 9), k['tail'][2]); return k
HUNCH = puts(GASP, hip=(0, -.34, -.04), hipR=(0, .50, 0), chestR=(0, .88, 0), headR=(0, 1.05, 0), handL=((.540, .560, .440), (.05, -.80, .6), (-.6, -.5, -.5), (1., .4, -.5)), handR=((-.540, .560, .440), (-.05, -.80, .6), (.6, -.5, -.5), (-1., .4, -.5)), clawL=(.1, .5), clawR=(.1, .5))
BROAD = puts(TALLEST, hip=(0, -.05, .0), hipR=(0, -.10, 0), chestR=(0, -.22, 0), headR=(0, -.30, 0), handL=((.900, 1.420, .220), (.55, .60, .45), (-.2, -.2, 1.), (.5, -.5, -1.)), handR=((-.900, 1.420, .220), (-.55, .60, .45), (.2, -.2, 1.), (-.5, -.5, -1.)))
def rise(t):   # what Wolfe's ability_r ends in: it straightens, bursting out of his clothes, and roars
    k = keys(t, [(0, HUNCH), (.06, HUNCH), (.22, BROAD, .7), (.44, BROAD), (.75, READY)]); g = sst(.18, .24, t) * sst(.52, .42, t); v = g * np.sin(t * 2 * pi * 16); add(k, 'headR', .03 * v, .02 * v, .02 * v); add(k, 'chestR', 0, .012 * v, 0); shift(k, 'handL', (.008 * v, .01 * v, 0)); shift(k, 'handR', (.008 * v, -.01 * v, 0)); k['jaw'] += .05 * v; k['hang'] = (k['hang'][0], .05 + .4 * puff(t, .20, 1., .07), 0, .2 * puff(t, .22, 1., .1), .05 + .6 * puff(t, .22, 1., .08)); return k
def stun(t):
    a = t / 1.2 * 2 * pi; s, c = np.sin(a), np.cos(a); k = puts(STAND, hip=(.08 * c, -.17, .05 * s), hipR=(0, .18, .08 * c), chestR=(.06 * s, .34 + .14 * s, .17 * c), headR=(.34 * np.sin(a + .5), .55, .30 * np.cos(a + .5)), ballL=((.300, .06, .150), .05, .35, 0), ballR=((-.300, .06, -.090), .15, .45, 0), jaw=.34 + .06 * s, ears=.8, tail=(-.10, .25 * s, 0), hang=(-.2 + .08 * s, .05, .12 * c, .05, .05)); h = lambda x: ((x * .56 + .09 * c, .70 + .03 * s * x, .38 + .07 * s), (.10 * s, -1., .25 + .2 * s), (-x, 0, -.1), (x, .1, -.8)); k['handL'], k['handR'] = h(1), h(-1); k['clawL'] = k['clawR'] = (.35, .45); return k
REAR = puts(READY, hip=(.02, -.10, -.24), hipR=(.10, .05, .05), chestR=(.25, -.05, .10), headR=(.20, -.50, .15), handL=((.720, 1.180, .260), (.45, .55, .6), (-.3, -.3, 1.), (1., -.5, -.5)), handR=((-.660, 1.050, .280), (-.45, .35, .8), (.3, -.3, 1.), (-1., -.4, -.5)), clawL=(-.1, .5), clawR=(-.1, .5), jaw=.65, ballL=((.290, .06, .060), .05, .35, 0), ballR=((-.300, .06, -.300), .10, .40, 0), ears=1.)
SLUMP = puts(READY, hip=(.02, -.42, -.12), hipR=(.05, .95, .06), chestR=(.06, 1.22, .05), headR=(.10, .70, .10), handL=FLAT(.34, .56), handR=FLAT(-.30, .50), clawR=(-.24, -.38), jaw=.30, ballL=((.300, .06, -.100), .70, .35, 0), ballR=((-.310, .06, -.320), .95, .40, 0), ears=.9, tail=(.05, 0, -.1))
GIVES = puts(SLUMP, hip=(-.02, -.55, -.16), hipR=(.02, 1.10, .14), chestR=(-.05, 1.45, .30), headR=(-.10, .95, .30), handR=((-.52, .090, .36), (-.5, -.05, .8), (0, -1., 0), (-1., .5, -.3)), ballL=((.320, .08, -.420), 1.25, .35, 0), ballR=((-.330, .07, -.560), 1.45, .40, 0))
PRONE = puts(SLUMP, hip=(-.02, -.780, -.20), hipR=(.04, 1.38, .03), chestR=(-.06, 1.34, .04), headR=(-.80, .42, -.30), handL=((.560, .100, .560), (-.10, -.05, 1.), (0, -1., 0), (1., .35, .2)), handR=((-.600, .100, .420), (-.35, -.05, .9), (0, -1., 0), (-1., .35, .1)), clawL=(-.24, -.38), clawR=(-.24, -.38), ballL=((.330, .125, -1.180), 2.45, .30, 9), ballR=((-.300, .125, -1.200), 2.45, .45, 9), kneeL=(1., .0, .2), kneeR=(-1., .0, .2), jaw=.18, ears=.6, tail=(-.10, .25, -.05), hang=(-1.1, .02, .1, .1, .05))
CRAWL = puts(PRONE, handL=((.420, .100, .860), (-.10, -.05, 1.), (0, -1., 0), (1., .30, .0)), clawL=(-.24, -.38), chestR=(-.14, 1.30, -.04), headR=(-.45, .22, -.10), jaw=.30)
REST_ = puts(CRAWL, headR=(-.80, .42, -.30), chestR=(-.06, 1.34, .04), jaw=.14, ears=.3, tail=(-.22, .25, -.15))
def die(t):   # it rears back, comes down on its hands, one arm gives way, and it falls on its face. A man's hand reaches out once more, closes on the earth, and lets go
    k = keys(t, [(0, READY), (.11, REAR, .6), (.30, SLUMP, 1.6), (.40, SLUMP), (.55, GIVES, 1.5), (.76, PRONE, 1.7), (1.0, PRONE), (1.32, CRAWL), (1.62, CRAWL), (1.95, REST_), (3, REST_)])
    b = t - .76; add(k, 'hip', 0, .03 * abs(np.sin(b * 17)) * np.exp(-b * 10) * (b > 0), 0); g = sst(1.34, 1.55, t) * sst(1.90, 1.68, t); f, u = k['clawL']; k['clawL'] = (f + .55 * g, u + .60 * g); return k
def clip(f): return lambda t: fit(f(t))
SNARL = puts(READY, hip=(.0, -.16, -.02), hipR=(0, .14, 0), chestR=(0, .26, 0), headR=(-.14, .02, 0), ballL=((.290, .06, .140), .05, .35, 0), ballR=((-.300, .06, -.140), .15, .40, 0), handL=((.400, 1.370, .580), (.05, .90, .42), (-.35, -.35, .85), (1., -.6, -.3)), handR=((-.480, 1.330, .560), (-.05, .90, .42), (.35, -.35, .85), (-1., -.6, -.3)), clawL=(.05, .70), clawR=(.05, .70), jaw=.50, ears=.9, tail=(.25, 0, .12), hang=(-.1, .05, 0, .08, .05))
HOWL = puts(TALLEST, chestR=(.25, -.30, 0), headR=(.95, -.80, 0))
def streak(t):   # one long howl, and then it looks at you, claws up
    k = keys(t, [(0, GASP), (.10, GASP), (.30, HOWL, .8), (1.00, HOWL), (1.28, SNARL, 1.5), (9., SNARL)]); s = t - 1.4; w = pi * s; g = sst(.26, .36, np.float64(t)) * sst(1.10, .95, np.float64(t)); v = g * np.sin(t * 2 * pi * 11); on = sst(1.25, 1.45, np.float64(t)); r = on * np.sin(s * 2 * pi * 10); add(k, 'headR', .12 * np.sin(w) * on, .025 * v + (.05 * np.sin(2 * w) + .010 * r), .12 * np.sin(w - .6) * on); add(k, 'chestR', .06 * np.sin(w) * on, .012 * v + .03 * np.sin(2 * w) * on, .03 * np.sin(w) * on); add(k, 'hip', .015 * np.sin(w) * on, .010 * np.sin(2 * w) * on, 0)
    k['jaw'] += .05 * v + on * (-.12 + .12 * np.cos(2 * w) + .03 * r); k['ears'] += -.25 * puff(t, 1.05, 1., .1) + .10 * np.sin(2 * w) * on
    for n, d in (('L', 0.), ('R', 1.9)): a = np.sin(2 * w - d) * on; shift(k, 'hand' + n, (0, .035 * np.sin(w - d) * on, .045 * a)); c, e = k['claw' + n]; k['claw' + n] = (c + .22 * a, e + .18 * a)
    k['tail'] = (k['tail'][0], .30 * np.sin(w) * on, k['tail'][2]); k['hang'] = (k['hang'][0], k['hang'][1], .05 * np.sin(w) * on, *k['hang'][3:]); return k
CLIPS = dict(idle=(7., 30, clip(idle)), ready=(1.2, 30, clip(ready)), walk=(RUN, 60, clip(walk)), attack=(.70, 60, clip(attack)), ability_q=(.85, 60, clip(leap)), ability_w=(1.0, 60, clip(maul)), ability_e=(1.15, 60, clip(howl)), rise=(.75, 60, clip(rise)), stun=(1.2, 30, clip(stun)), streak=(3.4, 40, clip(streak)), die=(2.0, 60, clip(die)))
if __name__ == '__main__':   # do hands and feet reach the ground they should be on, and how high are hips and shoulders?
    for i in range(20):
        t = i / 20 * RUN; k = walk(t); R, X = RIG.solve(fit(k)); print('%.2f hip %.2f shoulder %.2f' % (i / 20, X['Hips'][1], X['UpperArm.L'][1]), ' '.join('%s %.2f,%.2f miss %.3f' % (s, X['Hand.' + s][2], X['Hand.' + s][1], np.linalg.norm(X['Hand.' + s] - A(k['hand' + s][0]))) for s in 'LR'), ' '.join('foot %s %.2f,%.2f miss %.3f' % (s, X['Toe' + s][2], X['Toe' + s][1], np.linalg.norm(X['Toe' + s] - A(k['ball' + s][0]))) for s in 'LR'))
