"""The animations of Osman's dead. They are in a hurry, and nothing in them is soft: a limb is where it was or where it is going, and the rest hangs.
They come up hands first, hauling themselves out by the edge of the hole as a man climbs out of a trench; they run bent forward with the shield out and the sabre trailing,
on a real person's stride (human.py); and when their time is up the bones drop where they stand.
"aim" is the wind-up the game holds just before a blow, and "attack" starts at the blow, as with the other troops (troop_moves.py)."""
from rig import *
from dead import S
from common import joints
import human
MAN = human.Body(S); J = joints(S); UP = J['hips'][1] - .98
def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def shake(k, t, at, a, f=14., fade=8.):
    for n, lag, s in (('chestR', 0, .8), ('headR', .04, 1.6)):
        u = t - at - lag
        if u > 0: e = s * a * np.exp(-u * fade); add(k, n, e * np.sin(u * 2 * pi * f), .7 * e * np.sin(u * 2 * pi * f * 1.2 + 1), e * np.sin(u * 2 * pi * f * .9 + 2))
    return k
def hang(k, wind=0., sway=0.):
    "the torn skirts give way to the legs, and the cap's flap swings"
    f = max(k['footL'][0][2], k['footR'][0][2], 0.); b = max(-k['footL'][0][2], -k['footR'][0][2], 0.); return dict(k, plume=(.10 + wind, sway), SkirtF=(0, -1.5 * f - .10, sway), SkirtB=(0, 1.1 * b + .6 * wind, sway))

# ---- the swordsman: round shield before him, sabre in his right hand
SH = dict(shield=((.17, 1.16, .40), (.30, .05, 1.)), freeL=(.25, 1.14, .17), poleL=(.9, -.6, -.1), axL=(0, 1., .1))
R0 = dict(SH, hip=(0, -.10, 0), hipR=(-.20, .10, 0), chestR=(-.28, .22, .0), headR=(.02, .0, .06), hal=((-.40, 1.05, .22), (-.35, .80, .45), (.2, -.5, .8)), rg=0., lg=0., poleR=(-.9, -.5, -.4), footL=((.03, 0, .14), .15, 0), footR=((-.04, 0, -.14), -.5, 0))
COCK = dict(R0, hip=(-.01, -.04, -.06), hipR=(-.42, .0, 0), chestR=(-.72, -.04, .05), headR=(-.02, .05, .0), hal=((-.33, 1.62, -.02), (-.35, .62, -.70), (.3, .7, .6)), poleR=(-1., .2, -.2), footL=((.03, .02, .20), .05, 0), footR=((-.06, 0, -.22), -.7, 0), shield=((.22, 1.18, .38), (.75, .05, .7)))
HEW = dict(R0, hip=(.03, -.20, .15), hipR=(.28, .18, 0), chestR=(.62, .46, .05), headR=(.05, .1, 0), hal=((-.02, .98, .46), (.45, -.25, .86), (.3, -.95, 0)), poleR=(-.9, -.1, -.1), footL=((.04, 0, .32), .05, 0), footR=((-.06, .03, -.30), -.5, .35), shield=((.32, 1.05, .28), (.7, .05, .7)), freeL=(.33, 1.10, .09))
RUNP = dict(R0, chestR=(-.10, .46, 0), headR=(.0, .04, .05), hal=((-.44, .98, -.02), (-.50, .45, -.74), (.1, .8, .5)), poleR=(-.9, .1, -.5))
def idle(t): w = t / 2. * 2 * pi; k = dict(R0); add(k, 'chestR', .03 * np.sin(w), .02 * np.cos(w), .02 * np.sin(w)); add(k, 'headR', .10 * np.sin(w + 1), .04 * np.sin(2 * w), .10 * np.sin(w)); return hang(shake(k, (t + .6) % 2., .6, .03), .03 * np.sin(w), .04 * np.cos(w))
RUN = MAN.time('run', 350 / 47.)   # quicker on his feet than a living man of that size would have to be
RUN = max(RUN, .46)
def walk(t):
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; k = dict(RUNP); k.update(MAN.legs(p, wide=1.05, ahead=.03, lift=1., low=.05)); c = RUNP['chestR']; k['chestR'] = (c[0] + .8 * p['chestR'][0], c[1] + .05 * np.sin(2 * ph), .6 * p['chestR'][2]); g, d, b = RUNP['hal']; k['hal'] = ((g[0], g[1] + .03 * np.sin(2 * ph), g[2] + .06 * np.sin(ph)), d, b); k['headR'] = (.05 * np.sin(ph), .02 + .07 * np.sin(2 * ph + 1), .10 * np.sin(ph + .5)); return hang(k, .45 + .12 * np.sin(2 * ph), .12 * np.sin(ph))
def aim(t): return hang(keys(t, [(0, R0), (.16, COCK, .8), (9, COCK)]))
def attack(t): return hang(shake(keys(t, [(0, COCK), (.09, HEW, 1.8), (.20, HEW), (.44, R0)]), t, .10, .07), puff(t, .14, .5, .07))
def stun(t): a = t / 1.2 * 2 * pi; k = dict(R0, hip=(.05 * np.cos(a), -.17, 0), chestR=(-.1 + .1 * np.sin(a), .40, .10 * np.cos(a)), headR=(.35 * np.sin(a + 1), .5, .25 * np.cos(a)), shield=((.25, .98, .32), (.5, -.25, .8)), hal=((-.40, .98, .16), (-.25, -.35, .9), (0, 1., .3))); return hang(k, .05)
LOW = -2.1   # how far under the ground he starts
def rise(t):   # the hands break out first; he hauls himself up on them, gets a foot over, and stands. He fights from .60
    y = np.interp(t, [0, .10, .20, .36, .50, .60], [LOW, LOW + .30, -1.15, -.62, -.24, -.10]); u = sst(.34, .58, t); grab = lambda x: (x * .36, .02 - y + .98 - .98, .26); k = dict(R0); k['hip'] = (0, y, -.10 * (1 - u)); pit = .75 * sst(.0, .18, t) * sst(.56, .36, t); k['chestR'] = (-.25 * u, .15 + pit, .05 * np.sin(t * 30) * (1 - u)); k['hipR'] = (-.15 * u, .3 * pit, 0); k['headR'] = (.1 * np.sin(t * 22) * (1 - u), .25 - .9 * pit * (1 - u), .08)
    st_ = lambda f: ((f[0][0], min(f[0][1] + max(y + .30, LOW) * (1 - u), 0.) if t < .58 else 0., f[0][2] * u), f[1], f[2] + .8 * (1 - u)); k['footL'], k['footR'] = st_(R0['footL']), st_(R0['footR'])
    c = turn(*k['chestR']); base = A([0, 1.29 + y, -.10 * (1 - u)]); g = lambda p: tuple(c.T @ (A(p, float) - base) + A([0, 1.29, 0]))
    hand = sst(.50, .34, t)   # both hands on the edge of the hole, and the sabre flat on the ground
    hy = np.interp(t, [0, .10, .16], [-.25, .30, .05]); L, R_ = g((.40, hy, .20)), g((-.42, hy, .22)); rest = lerp(R0, R0, 0); k['freeL'] = lerp(tuple(R0['freeL']), L, hand); k['hal'] = (lerp(tuple(R0['hal'][0]), R_, hand), lerp(tuple(R0['hal'][1]), tuple(c.T @ A([-.25, .35, .9])), hand), lerp(tuple(R0['hal'][2]), tuple(c.T @ A([.3, .9, 0])), hand)); k['shield'] = (lerp(tuple(R0['shield'][0]), g((.46, hy - .02, .30)), hand), lerp(tuple(R0['shield'][1]), tuple(c.T @ A([.3, .9, .5])), hand)); k['poleL'], k['poleR'] = (1., .6 * hand - .5, -.5), (-1., .6 * hand - .5, -.5); return hang(shake(k, t, .56, .05), .2 * np.sin(t * 16) * (1 - u))
def die(t):   # the strings are cut: straight down, the chest over the legs, the head off and away
    k = keys(t, [(0, R0), (.07, dict(R0, chestR=(-.5, -.35, .1), headR=(.2, -.5, .2)), .6), (.34, dict(R0, hip=(0, -.66, .0), hipR=(-.1, .2, .1), chestR=(-.1, .55, .1), headR=(.2, .7, .2), footL=((.06, .03, -.28), .4, 1.45), footR=((-.06, .03, -.34), -.5, 1.45)), 1.9), (.58, dict(R0, hip=(.02, -.90, .05), hipR=(.2, .8, .2), chestR=(.3, 1.45, .25), headR=(.5, 1.5, .4), footL=((.14, .03, -.40), .7, 1.5), footR=((-.14, .03, -.38), -.8, 1.5)), 1.7), (2, dict(R0, hip=(.02, -.90, .05), hipR=(.2, .8, .2), chestR=(.3, 1.45, .25), headR=(.5, 1.5, .4), footL=((.14, .03, -.40), .7, 1.5), footR=((-.14, .03, -.38), -.8, 1.5)))]); loose = {}
    for n, t0, d, at, r, mid in (('Head', .12, .44, A([.18, .16, .62]), turn(.7) @ turn(0, .9, .6), A([0, .06, 0.])), ('Weapon', .06, .46, A([-.62, .05, .30]), turn(.8) @ turn(0, pi / 2, 0), A([0, .4, 0.])), ('Shield', .10, .50, A([.60, .05, .26]), turn(.3, -pi / 2 + .1, 0), A([0, 0, 0.]))):
        u = np.clip((t - t0) / d, 0, 1)
        if u > 0: loose[n] = (at + A([.10 * sst(.56, .95, t) * (n == 'Head'), .05 * abs(np.sin((t - t0 - d) * 16)) * np.exp(-(t - t0 - d) * 7) * (t > t0 + d), 0]), turn(0, 0, -.8 * sst(.56, .95, t) * (n == 'Head')) @ r, float(u ** 1.8), mid)
    if loose: k['loose'] = loose
    return hang(k)
RISEN = dict(idle=(2., 20, idle), walk=(RUN, 40, walk), attack=(.44, 40, attack), aim=(.18, 30, aim), stun=(1.2, 15, stun), rise=(.60, 40, rise), die=(1.05, 40, die))

# ---- the archer: one clip. Out of the ground drawing, shoots at the sky at .40 with Osman, and falls back into it
def bowpose(c_, g, up, d, pull, r=None, **k):
    c = turn(*c_); C0 = A([0, 1.29, 0.]); at = lambda v: tuple(c.T @ (A(v, float) - C0) + C0); d = nrm(A(d, float)); up = nrm(A(up, float) - d * (A(up, float) @ d)); r = A(g) - d * (.115 + pull) if r is None else r
    return dict(chestR=c_, hal=(at(g), tuple(c.T @ up), tuple(c.T @ d)), rg=0., lg=0., freeR=at(r), draw=pull, axR=tuple(c.T @ up), poleR=tuple(c.T @ A([-.6, .3, -.9])), poleL=(.7, -.6, 0), footL=((-.03, 0, .18), .15, 0), footR=((.0, 0, -.18), -.95, 0), **k)
NOCKED = bowpose((-.9, .25, 0), (.14, 1.28, .56), (-.3, 1., .1), (0, -.25, 1.), .08, hip=(0, -.12, 0), hipR=(-.7, .1, 0), headR=(-.1, .1, 0))
DRAWN = bowpose((-1.12, -.36, .02), (.12, 1.88, .52), (-.12, .60, -.78), (0, .78, .62), .40, hip=(0, -.06, 0), hipR=(-.8, -.10, 0), headR=(-.06, -.38, .06))   # at the sky
def shot_(t):
    y = np.interp(t, [0, .06, .20, .28], [LOW, LOW + .2, -.25, 0]) + np.interp(t, [.78, 1.10, 1.3], [0, -1.1, -1.9]) * (t > .78); k = keys(t, [(0, NOCKED), (.16, NOCKED), (.33, DRAWN, .8), (.40, DRAWN), (.80, DRAWN), (2, NOCKED)])
    if t > .405: k['draw'] = .035 * np.sin((t - .41) * 180) * np.exp(-(t - .41) * 24); q = turn(*k['chestR']); k['freeR'] = tuple(q.T @ (A([-.48, 1.24, -.42]) - A([0, 1.29, 0])) + A([0, 1.29, 0.])) if t > .43 else lerp(k['freeR'], tuple(q.T @ (A([-.48, 1.24, -.42]) - A([0, 1.29, 0])) + A([0, 1.29, 0.])), (t - .405) / .025)
    if t > .415: k['loose'] = dict(Nock=(A([0, -6., 0]), np.eye(3), 1., A([-.115, 0, 0.])))   # it is gone: the game draws it from here
    k = shake(k, t, .41, .10); k = shake(k, t, .76, .16, 12., 2.); add(k, 'hip', 0, y, 0); add(k, 'hipR', 0, .5 * sst(.80, 1.1, t), 0); add(k, 'chestR', 0, .9 * sst(.80, 1.1, t), 0)
    for f in ('footL', 'footR'): p, a, b = k[f]; k[f] = ((p[0], p[1] + y, p[2]), a, b)
    return hang(k, .25 * np.sin(t * 11))
ARCHER = dict(volley=(1.3, 40, shot_), idle=(1., 2, lambda t: hang(dict(NOCKED))))

# ---- the banner: driven into the ground, then it flies; at the end it is cut down
def fly(t, T=2.4, a=1.):
    w = t / T * 2 * pi; k = {'Flag%d' % i: ((.16 + .10 * i) * a * np.sin(w * 2 - i * 1.05) + (.10 if i == 0 else 0), .03 * np.sin(w + i), -.035 * (1.4 - a) * (i + 1) + .03 * np.sin(w * 2 - i)) for i in range(5)}; k.update({'Tail%d' % i: (0, .07 * np.sin(w * 2 + i * 2), .09 + .08 * np.sin(w + i * 2)) for i in range(3)}); return k
def plant(t):
    k = fly(t * 1.0 + .0, a=.35 + .65 * sst(.10, .60, t)); y = np.interp(t, [0, .13], [1.4, 0]) ** 1.5 if t < .13 else 0.; k['hip'] = (0, y, 0); q = t - .13; s = np.exp(-q * 7) * np.sin(q * 42) if q > 0 else 0.; k['Hips'] = (0, .07 * s, .05 * s)
    for i in range(5): a = k['Flag%d' % i]; k['Flag%d' % i] = (a[0], a[1], a[2] + (.22 - .30 * sst(0, .22, t)) * (1 - sst(.25, .6, t)))
    return k
def fall(t):
    u = np.clip(t / .55, 0, 1) ** 2.1; k = fly(t, a=1 - .8 * u); b = .06 * abs(np.sin((t - .55) * 17)) * np.exp(-(t - .55) * 7) * (t > .55); k['Hips'] = (.12 * u, 0, -(1.47 * u - b)); k['hip'] = (0, -.05 * u - .9 * sst(.95, 1.5, t), 0)
    for i in range(5): a = k['Flag%d' % i]; k['Flag%d' % i] = (a[0] + .30 * u * (1 if i % 2 else -1), a[1] + .5 * u * (i == 0), a[2])
    return k
BANNER = dict(idle=(2.4, 30, fly), plant=(.9, 60, plant), die=(1.5, 40, fall))
