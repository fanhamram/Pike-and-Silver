"""Leshy's animations. He is a tree that walks: slow and heavy. Every step is a long haul that ends in a thud which runs up through him, and his arms and head
arrive late. He turns his head in notches, like wood that creaks. He stoops, his arms hang almost to his knees, and his claws and jaw move on their own.
The roll of his shoulders and hips is a heavy man's, measured (human.py) and made bigger."""
from rig import *
import human
PACE = 330 / 87.8   # metres a second he walks: his speed in the game over the size he is drawn at
FEET = dict(footL=((.05, 0, .10), .28, 0), footR=((-.06, 0, -.12), -.38, 0))
def body(chestR, freeL, freeR, claw=(0., 0.), jaw=0., **k):
    "claw: how far each hand is closed, left and right. jaw: how far it drops"
    return dict(FEET, chestR=chestR, freeL=freeL, freeR=freeR, hal=((0, 1.2, -.3), (0, 1., 0), (0, 0, 1.)), rg=0., lg=0., ClawL=(0, 0, -claw[0]), ClawR=(0, 0, claw[1]), Jaw=(0, jaw, 0), **{'axL': (.25, .1, 1.), 'axR': (-.25, .1, 1.), 'poleL': (.9, -.1, -.7), 'poleR': (-.9, -.1, -.7), **k})
REST = body((.06, .36, 0), (.60, .92, .22), (-.58, .88, .20), (.35, .40), .05, hip=(0, -.10, -.04), hipR=(-.06, .08, 0), headR=(.02, .10, 0))
MARCH = body((.0, .46, 0), (.56, .98, .20), (-.56, .98, .20), (.30, .30), .05, hip=(0, -.08, -.02), hipR=(0, .16, 0), headR=(0, .08, 0))
BACK = body((-.85, .02, .16), (.44, 1.12, .44), (-.62, 1.72, -.22), (.5, -.35), .15, hip=(-.06, -.12, -.14), hipR=(-.45, -.02, .06), headR=(-.05, .02, 0), poleR=(-.8, .2, -.9), axR=(-.2, 1., .4))
FLING = body((.62, .62, -.06), (.56, .90, -.10), (-.14, 1.22, .96), (.5, .25), .45, hip=(.05, -.24, .18), hipR=(.30, .22, 0), headR=(.05, .12, 0), poleR=(-.9, -.2, -.3), axR=(-1., .2, -.1), footL=((.06, 0, .36), .12, 0), footR=((-.08, .04, -.30), -.45, .35))
SPENT = dict(FLING, chestR=(.92, .86, -.16), freeR=(.14, .92, .66), hip=(.07, -.30, .20), headR=(.20, .30, -.10), Jaw=(0, .15, 0), ClawR=(0, 0, .6))
GATHER = body((.0, .50, 0), (.20, 1.12, .44), (-.20, 1.12, .44), (.75, .75), .10, hip=(0, -.16, -.03), hipR=(0, .18, 0), headR=(0, .28, 0), axL=(.8, .2, .5), axR=(-.8, .2, .5), poleL=(1., -.1, -.2), poleR=(-1., -.1, -.2))
OFFER = body((.0, .20, 0), (.30, 1.36, .80), (-.30, 1.36, .80), (-.25, -.25), .40, hip=(0, -.09, .07), hipR=(0, .08, 0), headR=(0, -.04, 0), axL=(1., .1, .1), axR=(-1., .1, .1), poleL=(1., -.6, -.1), poleR=(-1., -.6, -.1), footL=((.05, 0, .22), .15, 0), footR=((-.07, 0, -.22), -.35, 0))
HIGH = body((-.1, .02, 0), (.66, 1.95, .16), (-.66, 1.95, .16), (-.2, -.2), .45, hip=(0, .0, -.02), hipR=(-.05, .0, 0), headR=(-.03, -.22, 0), poleL=(1., -.1, -.6), poleR=(-1., -.1, -.6))
GROUND = body((.0, .98, 0), (.30, 1.00, .80), (-.30, 1.00, .80), (.05, .05), .30, hip=(0, -.40, .0), hipR=(0, .50, 0), headR=(0, .30, 0), poleL=(1., .2, -.3), poleR=(-1., .2, -.3), footL=((.10, 0, .24), .25, 0), footR=((-.10, .02, -.26), -.35, .35))
CURL = body((.0, .80, 0), (.18, 1.10, .46), (-.18, 1.10, .46), (.9, .9), .0, hip=(0, -.32, -.02), hipR=(0, .36, 0), headR=(0, .62, 0), axL=(.8, .2, .5), axR=(-.8, .2, .5), poleL=(1., -.1, -.2), poleR=(-1., -.1, -.2))
BLOOM = body((.0, -.14, 0), (.92, 1.66, .18), (-.92, 1.66, .18), (-.35, -.35), .55, hip=(0, .02, .02), hipR=(0, -.06, 0), headR=(0, -.42, 0), axL=(.3, 1., .3), axR=(-.3, 1., .3), poleL=(.6, -1., -.3), poleR=(-.6, -1., -.3))
def drape(k, back=0., sway=0.): return dict(k, Cape=(sway, .03 + back - .75 * max(k['chestR'][1], 0), 0), CapeTip=(sway * 1.5, .02 + back * .9 - .15 * max(k['chestR'][1], 0), 0), TailL=(0, .03 + back * .6, sway * .5), TailR=(0, .03 + back * .6, sway * .5))
def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def creak(t, t0, t1, a, n=4):
    "turns by a, in n notches, each of which gives all at once"
    q = np.clip((t - t0) / (t1 - t0), 0, 1) * n; f = np.floor(q); return a * (f + sst(.45, 1., q - f)) / n
def shake(t, at, a, w=.10): u = t - at; return a * np.sin(u * 62) * np.exp(-u / w) * (u > 0)   # a knock running through wood
def idle(t):   # sways like a tree in a slow wind, and looks about him in notches
    T = 7.; w = t / T * 2 * pi; s, b = np.sin(w), np.sin(2 * w); k = dict(REST); add(k, 'chestR', .09 * s, -.05 * b + .02, .09 * np.sin(w + .4)); add(k, 'hip', .05 * np.sin(w + .2), -.02 + .020 * b, .02 * b); add(k, 'hipR', .03 * s, 0, .05 * np.sin(w + .2))
    look = creak(t, .8, 1.9, .55) - creak(t, 3.2, 4.9, 1.0, 6) + creak(t, 5.7, 6.6, .45, 3); add(k, 'headR', look - .05 * s, .05 * np.sin(2 * w - .9), .10 * np.sin(w - .6) - .12 * look); add(k, 'chestR', .22 * look, 0, 0)
    for n, x, d in (('L', 1, .9), ('R', -1, 1.3)): f = k['free' + n]; k['free' + n] = (f[0] + .05 * np.sin(w - d), f[1] - .02 + .025 * np.sin(2 * w - d), f[2] + .07 * np.sin(w * (2 if x > 0 else 1) - d)); k['Claw' + n] = (0, 0, -x * (.35 + .28 * np.sin(w * 2 - 1 + x) + puff(t, 2.2 if x > 0 else 5.2, .35, .18)))
    k['Jaw'] = (0, .05 + .16 * max(np.sin(2 * w - 1.9), 0) ** 2, 0); return drape(k, .03 * np.sin(w - 1), .07 * np.sin(w - .7))
STEP, HOLD = .96, .37   # two steps take this long, and each foot is on the ground for this share of it
def tread(u, x):   # lands flat, holds the ground, then is dragged off it toe last and hauled round
    u %= 1; far = PACE * STEP * HOLD / 2; ahead = -.02
    if u < HOLD: q = u / HOLD; return ((.07 * x, .10 * max(q - .72, 0) / .28, far * (1 - 2 * q) + ahead), .22 * x, .75 * max(q - .70, 0) / .30)
    q = (u - HOLD) / (1 - HOLD); z = -1 - .10 * np.sin(pi * min(q / .35, 1)) + 2 * sst(.10, .96, q) + .08 * np.sin(pi * np.clip((q - .6) / .4, 0, 1)); return ((.07 * x + .10 * x * np.sin(pi * q), .10 * (1 - q) ** 2 + .24 * np.sin(pi * q ** 1.25), far * z + ahead), (.22 + .15 * np.sin(pi * q)) * x, 1.05 * (1 - sst(.15, .80, q)) - .30 * np.sin(pi * np.clip((q - .55) / .45, 0, 1)))
def walk(t):
    u = t / STEP; ph = 2 * pi * u; e = (2 * u) % 1; h, m = human.at('heavy', u), human.still('heavy'); r = {n: h[n] - m[n] for n in ('chestR', 'hipR', 'headR')}; k = dict(MARCH); k['footL'], k['footR'] = tread(u, 1), tread(u + .5, -1); side = np.cos(ph - .9)   # over the foot he stands on
    fall = sst(.80, 1.16, e + (e < .5)) - sst(.16, .80, e) * (e < .8) if e >= .8 or e < .16 else 1 - sst(.16, .80, e); thud = shake(e * STEP / 2, .02, 1.)
    k['hip'] = (.085 * side, -.16 - .13 * fall, .02 - .03 * fall); k['hipR'] = (-.34 * np.cos(ph) + r['hipR'][0], .22, -.13 * side + 1.5 * r['hipR'][2]); k['chestR'] = (.30 * np.cos(ph - .5) + 1.4 * r['chestR'][0], .54 + .15 * fall + .018 * thud, .16 * np.cos(ph - 1.2) + 1.4 * r['chestR'][2])
    k['headR'] = (.10 * np.cos(ph - 1.5), .16 + .20 * sst(.0, .22, e) * (1 - sst(.3, .9, e)) + .035 * thud, .15 * np.cos(ph - 2.0)); k['Jaw'] = (0, .06 + .22 * sst(.02, .14, e) * (1 - sst(.2, .6, e)), 0)
    for n, x in (('L', 1), ('R', -1)): f = MARCH['free' + n]; s = -x * np.cos(ph - .9); k['free' + n] = (f[0] + .05 * x * abs(s), f[1] - .06 + .07 * max(s, 0) - .05 * fall, f[2] + .02 + .30 * s); k['Claw' + n] = (0, 0, -x * (.28 - .22 * s))
    return drape(k, .26 + .12 * np.cos(4 * pi * (u - .12)), .16 * np.cos(ph - 1.5))
def fling(a, b, rest, end):
    def f(t): k = keys(t, [(0, REST), (a, BACK, .8), (b, FLING, 1.9), (b + .09, SPENT, .6), (rest, SPENT), (end, REST)]); add(k, 'chestR', 0, .02 * shake(t, b + .02, 1.), 0); add(k, 'headR', 0, .05 * shake(t, b + .03, 1.), 0); return drape(k, puff(t, b + .03, .35, .09) + .08 * (t < b))
    return f
def offer(t): k = keys(t, [(0, REST), (.14, GATHER, .8), (.26, OFFER, .7), (.46, OFFER), (.76, REST)]); add(k, 'hip', 0, -.05 * sst(.26, .32, t) * (1 - sst(.46, .7, t)), .05 * sst(.2, .28, t) * (1 - sst(.46, .7, t))); add(k, 'headR', 0, .03 * shake(t, .26, 1.), 0); return drape(k, puff(t, .28, .22, .09))
def roots(t):   # both hands driven into the earth at .34; he leans on them and pulls
    k = keys(t, [(0, REST), (.20, HIGH, .8), (.34, GROUND, 2.2), (.64, GROUND), (1.04, REST)]); on = sst(.33, .36, t) * (1 - sst(.60, .70, t)); add(k, 'hip', 0, -.05 * on, -.06 * on * sst(.36, .6, t)); add(k, 'chestR', 0, .025 * np.sin(t * 55) * on + .05 * shake(t, .34, 1.), .03 * np.sin(t * 41) * on); add(k, 'headR', 0, .05 * np.sin(t * 50) * on, 0); k['ClawL'], k['ClawR'] = (0, 0, -.05 - .6 * on), (0, 0, .05 + .6 * on); return drape(k, puff(t, .34, .40, .10))
def bloom(t): k = keys(t, [(0, REST), (.28, CURL, .8), (.46, BLOOM, .7), (1.0, BLOOM), (1.4, REST)]); on = sst(.46, .5, t) * (1 - sst(.95, 1.05, t)); add(k, 'chestR', .03 * np.sin(t * 9) * on, .03 * np.sin(t * 46) * on, 0); add(k, 'headR', .04 * np.sin(t * 52) * on, .05 * np.sin(t * 38) * on, 0); add(k, 'chestR', 0, .02 * np.sin(t * 60) * sst(.1, .28, t) * (t < .30), 0); return drape(k, puff(t, .5, .45, .14))
def stun(t):   # rocks like a tree that has taken the axe; the top of him goes round last
    a = t / 1.6 * 2 * pi; k = body((.20 * np.sin(a), .58 + .08 * np.cos(a), .24 * np.cos(a)), (.58, .80, .24 + .14 * np.sin(a - 1)), (-.58, .80, .24 - .14 * np.sin(a - 1)), (.1, .1), .55, hip=(.11 * np.cos(a + .3), -.20, .05 * np.sin(a)), hipR=(0, .16, .11 * np.cos(a + .3)), headR=(.36 * np.sin(a - .7), .55, .34 * np.cos(a - .7))); return drape(k, .05, .14 * np.cos(a - .5))
def die(t):   # creaks, and comes down stiff like a felled tree
    give = .10 * creak(t, .03, .30, 1., 3); g = max(t - .27, 0); th = min(give + .10 * (np.cosh(g * 5.9) - 1), 1.50); hit = .85; b = t - hit; th -= .10 * abs(np.sin(b * 13)) * np.exp(-b * 8) * (b > 0) if th >= 1.49 else 0
    s = sst(0, .3, t); k = body((.05, .30 * (1 - s) + th + .10 * s, .05), (.66, 1.28, .30), (-.66, 1.40, .26), (-.3, -.3), .5 * s, hip=(0, -.06 - .90 * (1 - np.cos(th)) + .03, .80 * np.sin(th)), hipR=(0, th, .04), headR=(.25 * sst(.8, .9, t), th - .25 * s + .2 * sst(.84, .95, t), .1)); add(k, 'chestR', .03 * shake(t, .05, 1.) + .03 * shake(t, .2, 1.), 0, .05 * shake(t, hit, 1.))
    k['footL'] = ((.05, .10 * np.sin(th), .10), .28, th); k['footR'] = ((-.06, .10 * np.sin(th), -.06), -.38, th); return drape(k, .35 * np.sin(min(g * 5, pi)))
ROAR = body((-.04, .12, 0), (.50, 1.60, .50), (-.52, 1.62, .46), (-.35, -.35), .80, hip=(0, -.10, .05), hipR=(0, .04, 0), headR=(-.16, .0, 0), axL=(.3, 1., .3), axR=(-.3, 1., .3), poleL=(1., -.8, -.2), poleR=(-1., -.8, -.2))
def streak(t):   # he folds up, bursts open and roars, and his claws go on working
    k = keys(t, [(0, CURL), (.20, CURL), (.45, ROAR, .7), (9., ROAR)]); s = t - 1.; w = pi * s; on = sst(.40, .48, np.float64(t)); add(k, 'hip', .02 * np.sin(w), .010 * np.sin(2 * w), 0); add(k, 'chestR', .07 * np.sin(w), .02 * np.sin(2 * w) + .012 * np.sin(s * 2 * pi * 9) * on, .05 * np.sin(w + .5)); add(k, 'headR', .16 * np.sin(w - .5), .03 * np.sin(2 * w) + .020 * np.sin(s * 2 * pi * 11) * on, .16 * np.sin(w - .9)); k['Jaw'] = (0, k['Jaw'][1] + (-.14 + .14 * np.cos(2 * w) + .05 * np.sin(s * 2 * pi * 11)) * on, 0)
    for n, x, d in (('L', 1, 0.), ('R', -1, 1.7)): a = np.sin(2 * w - d) * on; f = k['free' + n]; k['free' + n] = (f[0] - .05 * x * a, f[1] + .05 * np.sin(w - d) * on, f[2] + .05 * a); k['Claw' + n] = (0, 0, k['Claw' + n][2] - x * (.28 + .28 * a) * on)
    return drape(k, puff(t, .46, .4, .12), .06 * np.sin(w - .7))
CLIPS = dict(idle=(7., 30, idle), walk=(STEP, 60, walk), attack=(.82, 60, fling(.15, .22, .42, .82)), ability_q=(.90, 60, fling(.20, .30, .54, .90)), ability_w=(.76, 60, offer), ability_e=(1.04, 60, roots), ability_r=(1.4, 60, bloom), stun=(1.6, 30, stun), streak=(3.0, 30, streak), die=(1.5, 60, die))
STILL = {}   # what he grows does not move by itself
