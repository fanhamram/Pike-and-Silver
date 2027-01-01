"""Leshy's animations. He stoops, his arms hang almost to his knees, and his claws and jaw move on their own."""
from rig import *
FEET = dict(footL=((.05, 0, .10), .28, 0), footR=((-.06, 0, -.12), -.38, 0))
def body(chestR, freeL, freeR, claw=(0., 0.), jaw=0., **k):
    "claw: how far each hand is closed, left and right. jaw: how far it drops"
    return dict(FEET, chestR=chestR, freeL=freeL, freeR=freeR, hal=((0, 1.2, -.3), (0, 1., 0), (0, 0, 1.)), rg=0., lg=0., ClawL=(0, 0, -claw[0]), ClawR=(0, 0, claw[1]), Jaw=(0, jaw, 0), **{'axL': (.25, .1, 1.), 'axR': (-.25, .1, 1.), 'poleL': (.9, -.1, -.7), 'poleR': (-.9, -.1, -.7), **k})
REST = body((.06, .36, 0), (.60, .92, .22), (-.58, .88, .20), (.35, .40), .05, hip=(0, -.10, -.04), hipR=(-.06, .08, 0), headR=(.02, .10, 0))
MARCH = body((.0, .46, 0), (.56, .98, .20), (-.56, .98, .20), (.30, .30), .05, hip=(0, -.08, -.02), hipR=(0, .16, 0), headR=(0, .08, 0))
BACK = body((-.55, .20, .05), (.50, 1.02, .30), (-.66, 1.52, -.10), (.3, -.25), .15, hip=(-.02, -.10, -.06), hipR=(-.30, .06, 0), headR=(-.05, .02, 0), poleR=(-.8, .2, -.9), axR=(-.2, 1., .4))
FLING = body((.50, .46, 0), (.52, .92, .05), (-.16, 1.20, .92), (.5, .25), .35, hip=(.03, -.16, .10), hipR=(.22, .14, 0), headR=(.05, .12, 0), poleR=(-.9, -.2, -.3), axR=(-1., .2, -.1), footL=((.06, 0, .26), .12, 0), footR=((-.08, .02, -.26), -.45, .25))
GATHER = body((.0, .50, 0), (.20, 1.12, .44), (-.20, 1.12, .44), (.75, .75), .10, hip=(0, -.16, -.03), hipR=(0, .18, 0), headR=(0, .28, 0), axL=(.8, .2, .5), axR=(-.8, .2, .5), poleL=(1., -.1, -.2), poleR=(-1., -.1, -.2))
OFFER = body((.0, .20, 0), (.30, 1.36, .80), (-.30, 1.36, .80), (-.25, -.25), .40, hip=(0, -.09, .07), hipR=(0, .08, 0), headR=(0, -.04, 0), axL=(1., .1, .1), axR=(-1., .1, .1), poleL=(1., -.6, -.1), poleR=(-1., -.6, -.1), footL=((.05, 0, .22), .15, 0), footR=((-.07, 0, -.22), -.35, 0))
HIGH = body((-.1, .02, 0), (.66, 1.95, .16), (-.66, 1.95, .16), (-.2, -.2), .45, hip=(0, .0, -.02), hipR=(-.05, .0, 0), headR=(-.03, -.22, 0), poleL=(1., -.1, -.6), poleR=(-1., -.1, -.6))
GROUND = body((.0, .98, 0), (.30, 1.00, .80), (-.30, 1.00, .80), (.05, .05), .30, hip=(0, -.40, .0), hipR=(0, .50, 0), headR=(0, .30, 0), poleL=(1., .2, -.3), poleR=(-1., .2, -.3), footL=((.10, 0, .24), .25, 0), footR=((-.10, .02, -.26), -.35, .35))
CURL = body((.0, .80, 0), (.18, 1.10, .46), (-.18, 1.10, .46), (.9, .9), .0, hip=(0, -.32, -.02), hipR=(0, .36, 0), headR=(0, .62, 0), axL=(.8, .2, .5), axR=(-.8, .2, .5), poleL=(1., -.1, -.2), poleR=(-1., -.1, -.2))
BLOOM = body((.0, -.14, 0), (.92, 1.66, .18), (-.92, 1.66, .18), (-.35, -.35), .55, hip=(0, .02, .02), hipR=(0, -.06, 0), headR=(0, -.42, 0), axL=(.3, 1., .3), axR=(-.3, 1., .3), poleL=(.6, -1., -.3), poleR=(-.6, -1., -.3))
def drape(k, back=0., sway=0.): return dict(k, Cape=(sway, .03 + back - .75 * max(k['chestR'][1], 0), 0), CapeTip=(sway * 1.5, .02 + back * .9 - .15 * max(k['chestR'][1], 0), 0), TailL=(0, .03 + back * .6, sway * .5), TailR=(0, .03 + back * .6, sway * .5))
def idle(t):
    b, w = np.sin(t * pi * .8), t * pi * .8; k = dict(REST); c = k['chestR']; k['chestR'] = (c[0] + .03 * np.sin(w * .5), c[1] - .035 * b, c[2]); k['hip'] = (.012 * np.sin(w), -.10 + .012 * b, -.04); k['headR'] = (.02 + .12 * np.sin(w - .8), .10 + .03 * np.sin(w - .5), .05 * np.sin(w - .3)); k['ClawL'] = (0, 0, -.35 - .16 * np.sin(w * 2 - 1)); k['ClawR'] = (0, 0, .40 + .16 * np.sin(w * 2 + .4)); k['Jaw'] = (0, .05 + .05 * max(np.sin(w - 1.4), 0), 0); f = k['freeL']; k['freeL'] = (f[0], f[1] + .015 * b, f[2]); f = k['freeR']; k['freeR'] = (f[0], f[1] + .015 * b, f[2]); return drape(k, .02 * np.sin(w - 1), .04 * np.sin(w - .5))
def walk(t):
    ph = t / .84 * 2 * pi; k = run(ph, MARCH, step=.42, lift=.20, bob=.030, tw=.20, low=.03); s = np.sin(ph + .5); f = MARCH['freeL']; k['freeL'] = (f[0], f[1] + .05 * max(s, 0), f[2] + .24 * s); f = MARCH['freeR']; k['freeR'] = (f[0], f[1] + .05 * max(-s, 0), f[2] - .24 * s); k['headR'] = (.05 * np.sin(ph), .08 + .03 * np.cos(2 * ph), .04 * np.sin(ph)); return drape(k, .30 + .08 * np.sin(2 * ph + .8), .12 * np.sin(ph))
def fling(a, b, end, hold=.06): return lambda t: drape(keys(t, [(0, REST), (a, BACK), (b, FLING, 1.5), (b + hold, FLING), (end, REST)]), .25 * np.exp(-((t - b) / .08) ** 2))
def offer(t): return drape(keys(t, [(0, REST), (.12, GATHER), (.26, OFFER, .7), (.42, OFFER), (.62, REST)]), .15 * np.exp(-((t - .26) / .08) ** 2))
def roots(t): return drape(keys(t, [(0, REST), (.18, HIGH), (.34, GROUND, 1.7), (.56, GROUND), (.84, REST)]), .30 * np.exp(-((t - .34) / .10) ** 2))
def bloom(t): k = keys(t, [(0, REST), (.24, CURL), (.46, BLOOM, .6), (1.0, BLOOM), (1.3, REST)]); c = k['chestR']; k['chestR'] = (c[0], c[1] + .02 * np.sin(t * 34) * (t > .46) * (t < 1.), c[2]); return drape(k, .35 * np.exp(-((t - .5) / .14) ** 2))
def stun(t): a = t / 1.2 * 2 * pi; k = body((.12 * np.sin(a), .62, .12 * np.cos(a)), (.55, .84, .24 + .08 * np.sin(a)), (-.55, .84, .24 - .08 * np.sin(a)), (.15, .15), .40, hip=(.05 * np.cos(a), -.18, -.02), hipR=(0, .16, .05 * np.cos(a)), headR=(.28 * np.sin(a), .52, .20 * np.cos(a))); return drape(k, .05, .08 * np.cos(a))
CLIPS = dict(idle=(2.5, 20, idle), walk=(.84, 30, walk), attack=(.44, 40, fling(.14, .22, .44)), ability_q=(.60, 30, fling(.18, .30, .60, .10)), ability_w=(.62, 30, offer), ability_e=(.84, 30, roots), ability_r=(1.3, 30, bloom), stun=(1.2, 20, stun))
STILL = {}   # what he grows does not move by itself
