"""Augustine's animations: how long each lasts, frames a second, and the pose at any moment.
He swaggers. His run, his shoulders and the way he chops are a real man's, measured (human.py) and then made bigger: chest out, chin up,
halberd over the shoulder, the free arm swinging wide. Standing about, he plants the halberd and puts a fist on his hip. Only in a fight does he take it in both hands."""
from rig import *
from augustine import S
import human
MAN = human.Body(S); PACE = 345 / 84.9   # metres a second he runs: his speed in the game over the size he is drawn at
def held(chestR, at, d, b, **k):
    "a pose with the halberd at a place on the chest, pointing along d with its edge toward b, both given in the body's own space"
    c = turn(*chestR); return dict(F0, chestR=chestR, hal=(at, tuple(c.T @ nrm(A(d, float))), tuple(c.T @ A(b, float))), **{'rg': -.36, 'lg': .18, 'headR': (0, 0, 0), 'hipR': (0, 0, 0), 'hip': (0, 0, 0), **k})
GUARD = dict(F0, hip=(0, -.10, 0), hipR=(-.30, .05, 0), chestR=(-.46, .14, 0), headR=(.02, .04, 0), hal=((-.34, 1.0, .22), (.82, .34, .50), (.3, -.75, .5)), rg=-.36, lg=.18, footL=((.06, 0, .20), .25, 0), footR=((-.10, 0, -.22), -.55, 0))
PLANT = held((-.16, -.10, .07), (-.31, 1.20, .24), (.03, 1., .03), (.5, 0, 1.), rg=.40, lg=.4, freeL=(.31, .97, .03), poleL=(1., .1, -.45), axL=(-.6, .1, .8), poleR=(-.8, -.7, -.1), hip=(-.055, -.02, 0), hipR=(-.06, -.04, -.08), headR=(.10, -.10, -.03), footL=((.13, 0, .16), .50, 0), footR=((-.04, 0, -.06), -.35, 0))
COCK = dict(GUARD, hip=(-.02, -.05, -.10), hipR=(-.55, -.05, .06), chestR=(-.95, -.22, .18), headR=(-.10, .04, 0), hal=((-.16, 1.46, .26), (-.42, .70, -.58), (.2, .5, 1.)), rg=-.05, lg=-.50, footL=((.06, .05, .16), .25, -.25), footR=((-.12, 0, -.30), -.65, 0))
HIT = dict(GUARD, hip=(.04, -.24, .20), hipR=(.30, .22, -.04), chestR=(.42, .58, -.06), headR=(.05, .12, 0), hal=((-.03, 1.18, .50), (.10, .22, .97), (.1, -1., 0)), rg=-.02, lg=-.44, footL=((.07, 0, .42), .15, 0), footR=((-.10, .06, -.36), -.45, .5))
THROUGH = dict(HIT, hip=(.06, -.27, .20), hipR=(.48, .24, -.06), chestR=(.85, .62, -.14), headR=(.15, .06, .05), hal=((.10, .98, .46), (.60, -.34, .72), (-.5, -.8, 0)))
CROUCH = dict(GUARD, hip=(-.03, -.20, -.04), hipR=(-.45, .12, 0), chestR=(-.75, .26, .08), headR=(-.25, .08, 0), hal=((-.12, 1.10, .40), (.50, .05, .86), (.0, 0, 1.)), rg=-.10, lg=.24, footL=((.16, 0, .10), .4, 0), footR=((-.16, 0, -.12), -.4, 0))
SPIN = dict(GUARD, hip=(0, -.17, 0), hipR=(0, .10, 0), chestR=(.10, .24, .10), headR=(.35, -.02, 0), hal=((.06, 1.16, .50), (.96, .02, .12), (.0, 0, 1.)), rg=-.10, lg=.24, footL=((.14, 0, .04), .4, 0), footR=((-.22, .10, -.24), -.4, .7))
BRACE = dict(GUARD, hip=(0, -.24, -.16), hipR=(-.35, .28, 0), chestR=(-.60, .40, 0), headR=(-.05, .02, 0), hal=((-.28, 1.0, .02), (.34, .22, .92), (.8, -.6, 0)), rg=-.34, lg=.14, footL=((.05, .04, .22), .1, -.2), footR=((-.10, .04, -.46), -.5, .5))
LANCE = dict(GUARD, hipR=(-.20, .42, 0), chestR=(-.42, .84, 0), headR=(0, .10, 0), hal=((-.28, .99, .06), (.34, .72, .62), (.8, -.6, 0)), rg=-.34, lg=.14)
DOWN = dict(GUARD, hip=(0, -.30, -.03), hipR=(-.1, .28, 0), chestR=(-.20, .52, 0), headR=(0, .30, 0), hal=((-.28, 1.02, .34), (.20, .92, .20), (.4, 0, 1.)), rg=-.05, lg=.24, freeL=(.26, 1.10, .40), poleL=(.9, -.3, -.2))
RAISE = dict(DOWN, hip=(0, .03, .05), hipR=(-.05, -.10, 0), chestR=(-.06, -.30, .04), headR=(.0, -.48, 0), hal=((-.38, 2.02, .12), (.06, 1., .06), (.4, 0, 1.)), freeL=(.68, 1.62, .10), poleL=(.8, -.8, -.2), poleR=(-.9, -.4, .1), footL=((.16, 0, .16), .35, 0), footR=((-.16, 0, -.14), -.45, 0))
KNEEL = held((.08, .26, -.10), (-.18, 1.16, .46), (-.02, 1., .06), (.5, 0, 1.), rg=-.14, lg=.22, hip=(0, -.55, .05), hipR=(0, .10, 0), headR=(.1, .45, -.1), footL=((.02, .03, -.42), .1, 1.45), footR=((-.02, .03, -.46), -.1, 1.45), poleR=(-.9, -.5, 0), poleL=(.9, -.5, 0))
PROUD = dict(KNEEL, chestR=(-.06, -.12, .04), headR=(-.1, -.28, 0), hip=(0, -.50, .06), hipR=(0, -.05, 0))
FLAT = dict(KNEEL, hip=(.04, -.97, .52), hipR=(.05, 1.46, .05), chestR=(.20, 1.52, 0), headR=(.9, 1.40, 0), hal=((-.36, 1.30, .22), (.10, .99, .12), (.5, 0, 1.)), rg=-.20, lg=.3, freeL=(.46, 1.66, .10), footL=((.06, .02, -.50), .1, 1.6), footR=((-.08, .02, -.56), -.1, 1.6))
def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def idle(t):   # chest out, a fist on his hip; once a while he lifts the halberd and thumps it down
    T = 5.; w = t / T * 2 * pi; k = dict(PLANT); b = np.sin(3 * w); add(k, 'chestR', .03 * np.sin(w), -.025 * b, .015 * np.sin(w + 1)); add(k, 'hip', .012 * np.sin(w), .006 * b, 0)
    turn_ = .42 * (np.clip((t - .6) / .3, 0, 1) * np.clip((1.9 - t) / .3, 0, 1)) - .34 * (np.clip((t - 2.2) / .3, 0, 1) * np.clip((3.3 - t) / .3, 0, 1)); up = np.clip((t - 3.75) / .22, 0, 1) * np.clip((4.12 - t) / .07, 0, 1); hit = puff(t, 4.14, 1., .05); add(k, 'headR', turn_, .02 * b - .10 * up + .07 * hit, 0); g, d, e = k['hal']; k['hal'] = ((g[0], g[1] + .11 * up, g[2]), d, e); add(k, 'hip', 0, -.015 * hit, 0); add(k, 'chestR', .25 * turn_, .05 * hit, 0); k['plume'] = (.05 * np.sin(w * 2 - 1) + .22 * hit - .1 * up, .05 * np.sin(w) - .3 * turn_); return k
def ready(t): w = t / 1.1 * 2 * pi; b = np.sin(w); k = dict(GUARD); add(k, 'hip', .02 * np.sin(w / 1), -.02 + .022 * np.cos(2 * w), .015 * b); add(k, 'chestR', .05 * b, .02 * np.cos(2 * w), .02 * b); add(k, 'headR', -.03 * b, .0, 0); g, d, e = k['hal']; k['hal'] = ((g[0], g[1] + .02 * np.cos(2 * w - .6), g[2] + .02 * b), d, e); k['plume'] = (.10 * np.cos(2 * w - 1), .05 * b); return k
RUN = MAN.time('run', PACE)
def walk(t):
    u = t / RUN; p, q, m = human.at('run', u), human.at('swagger', u), human.still('swagger'); roll = (q['chestR'] - m['chestR']); c = (1.0 * p['chestR'][0] + .55 * roll[0], -.07 + .6 * (p['chestR'][1] - .2), .62 * roll[2] + p['chestR'][2]); ph = 2 * pi * u
    k = held(c, (-.27, 1.16 + .025 * np.sin(2 * ph), .20), (-.24, .80, -.60), (.4, .5, 1.), rg=.34, lg=.34); k.update(MAN.legs(p, wide=1.5, ahead=.10, lift=.82)); k.update(MAN.hand(p, 'L', (.22, -.02, .0))); h = k['hipR']; k['hipR'] = (1.9 * h[0], .5 * h[1] - .02, 1.5 * h[2]); add(k, 'hip', .035 * np.sin(ph + .5), 0, 0)
    k['headR'] = (.25 * c[0], -.12 + .05 * np.cos(2 * ph), .35 * c[2]); k['poleR'] = (-.9, -.5, -.3); k['plume'] = (-.22 + .22 * np.sin(2 * ph + .4), .12 * np.sin(ph)); return k
def attack(t):   # the blade lands at .24
    k = keys(t, [(0, GUARD), (.15, COCK, .7), (.24, HIT, 1.9), (.31, THROUGH, .6), (.42, THROUGH), (.66, GUARD)]); p = human.at('chop', human.warp(t, [(0, .05), (.15, .34), (.24, .55), (.42, .72), (.66, .0)])); s = np.sin(pi * np.clip(t / .5, 0, 1)); add(k, 'headR', .5 * s * p['headR'][0], .3 * s * (p['headR'][1] - .4), s * p['headR'][2])
    add(k, 'chestR', 0, puff(t, .29, .10, .04), 0); k['plume'] = (puff(t, .28, .55, .06) - puff(t, .12, .35, .05), puff(t, .34, .3, .07)); return k
WHIRL = .12   # the wind-up, then one turn in .42, then the momentum carries him on
def spin(t):
    if t < WHIRL: k = keys(t, [(0, GUARD), (WHIRL, CROUCH, .7)]); k['root'] = -pi / 2 * (t / WHIRL) ** 3 * .5; return k
    u = (t - WHIRL) / .42; k = lerp(CROUCH, SPIN, min(u / .12, 1)) if u < 1 else keys(t - WHIRL - .42, [(0, SPIN), (.12, THROUGH, .6), (.30, GUARD)]); r = -2 * pi * u - pi / 2 if u < 1 else -2 * pi - pi / 2 - (pi * 1.5) * (1 - (1 - min((u - 1) * .42 / .24, 1)) ** 2); k['root'] = r; k['plume'] = (-.5, -.4) if u < 1 else (.2, -.2 * np.cos((u - 1) * 9)); return k
def brace(t): k = keys(t, [(0, GUARD), (.13, BRACE, .6), (.18, BRACE)]); k['plume'] = (-.3 * t / .18, 0); return k
DASH = .44
def charge(t):
    u = t / DASH; p = human.at('run', u); ph = 2 * pi * u; k = dict(LANCE); k.update(MAN.legs(p, wide=1.3, ahead=-.04, lift=1.05, low=.06)); c = LANCE['chestR']; k['chestR'] = (c[0] + 1.2 * p['chestR'][0], c[1] + .05 * np.cos(2 * ph), .5 * p['chestR'][2]); h = k['hipR']; k['hipR'] = (1.6 * h[0] - .15, h[1] + .40, h[2]); k['headR'] = (.02 * np.sin(ph), .10, 0); k['plume'] = (-.55 + .2 * np.sin(2 * ph), .15 * np.sin(ph))
    for s in 'LR': f, y, a = k['foot' + s]; k['foot' + s] = ((f[0], f[1], f[2] * 1.25), y, a)
    return k
def cry(t):   # down, up with the blade to the sky at .32, and three great shakes of it
    k = keys(t, [(0, GUARD), (.16, DOWN, .7), (.32, RAISE, .8), (1.0, RAISE), (1.25, GUARD)]); on = np.clip((t - .30) / .06, 0, 1) * np.clip((1.02 - t) / .1, 0, 1); s = np.sin((t - .32) * 2 * pi / .23); g, d, e = k['hal']; k['hal'] = ((g[0], g[1] - .15 * on * max(-s, 0), g[2]), d, e); add(k, 'chestR', .06 * on * s, .035 * np.sin(t * 60) * on, 0); add(k, 'headR', .10 * on * s, .03 * np.sin(t * 66) * on, 0); add(k, 'hip', 0, -.03 * on * max(-s, 0), 0); k['plume'] = (puff(t, .36, .5, .08) + .25 * on * s, .1 * on * s); return k
def stun(t): a = t / 1.2 * 2 * pi; return dict(GUARD, hip=(.10 * np.cos(a), -.20, .05 * np.sin(a)), hipR=(-.2, .10, .09 * np.cos(a)), chestR=(-.3 + .18 * np.sin(a), .45, .20 * np.cos(a)), headR=(.40 * np.sin(a + .5), .55, .34 * np.cos(a + .5)), hal=((-.33, .96, .27), (.35, .92, .20), (.3, 0, 1.)), plume=(.2 * np.sin(a), .16 * np.cos(a)))
def die(t):   # to his knees on the halberd; lifts his head, too proud for it; then over on his face
    k = keys(t, [(0, GUARD), (.10, dict(GUARD, hip=(0, -.14, -.12), chestR=(.25, -.30, .1), headR=(.2, -.4, .1))), (.34, KNEEL, 1.4), (.60, PROUD), (.72, PROUD), (1.05, FLAT, 2.2), (2, FLAT)]); add(k, 'hip', 0, .03 * abs(np.sin((t - 1.05) * 20)) * np.exp(-(t - 1.05) * 12) * (t > 1.05) - puff(t, .36, .02, .04), 0); k['plume'] = (puff(t, .36, .4, .07) + puff(t, 1.08, -.5, .08), .1); return k
SHOULDERED = held((-.10, -.08, .02), (-.30, 1.17, .20), (-.22, .82, -.52), (.4, .5, 1.), rg=.34, freeL=(.27, 1.33, .46), axL=(.9, .3, .1), poleL=(1., -.2, .1), poleR=(-.9, -.5, -.3), hip=(-.04, -.02, 0), hipR=(-.06, -.04, -.06), headR=(-.14, -.06, 0), footL=((.13, 0, .16), .50, 0), footR=((-.04, 0, -.06), -.35, 0))
def streak(t):   # the halberd over his shoulder, two blows with his fist on his own breastplate, and he throws back his head and laughs
    k = dict(SHOULDERED); s = (t - .6) % 2 if t >= .6 else -1.; w = pi * (t - .6); add(k, 'hip', .010 * np.sin(w), .005 * np.sin(2 * w), 0); beat = [puff(s, a, 1., .10) for a in (.34, .72)]; hit = sum(np.exp(-(s - a) / .07) * (s > a) for a in (.34, .72)); ha = sst(.95, 1.20, np.float64(s)) * sst(2., 1.75, np.float64(s))
    f = k['freeL']; u = sum(beat); k['freeL'] = (f[0] - .19 * u, f[1] + .07 * u, f[2] - .145 * u); add(k, 'chestR', .03 * np.sin(w), .045 * hit - .10 * ha + .028 * ha * np.sin(s * 2 * pi * 4.5), 0); add(k, 'headR', .04 * np.sin(w), .07 * hit - .34 * ha + .045 * ha * np.sin(s * 2 * pi * 4.5 - .8), .05 * np.sin(w) - .08 * ha); add(k, 'hip', 0, .010 * ha * np.sin(s * 2 * pi * 4.5), 0); k['plume'] = (.12 * np.sin(2 * w) + .2 * hit - .12 * ha, .08 * np.sin(w)); return k
CLIPS = dict(idle=(5., 30, idle), ready=(1.1, 30, ready), walk=(RUN, 60, walk), attack=(.66, 60, attack), ability_q=(WHIRL + .42 + .30, 60, spin), ability_e=(.18, 60, brace), charge=(DASH, 60, charge), ability_r=(1.25, 60, cry), stun=(1.2, 30, stun), streak=(2.6, 30, streak), die=(1.5, 60, die))
