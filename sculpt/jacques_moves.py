"""Jacques's animations. The musket points up in his arms when he is at ease and comes to the shoulder to fire."""
from rig import *
F1 = dict(footL=((.03, 0, .12), .10, 0), footR=((-.08, 0, -.15), -.75, 0))
def gun(chestR, at, d, u, **k):
    "a pose with the musket at a place on the chest, pointing along d with its top toward u, both given in the body's own space"
    c = turn(*chestR); return dict(F1, chestR=chestR, hal=(at, tuple(c.T @ nrm(A(d, float))), tuple(c.T @ A(u, float))), rg=0., **{'lg': .46, **k})
REST = gun((-.42, .02, 0), (-.13, 1.13, .22), (.52, .62, .42), (-.3, .8, -.3), hip=(0, -.04, 0), hipR=(-.28, .0, 0), headR=(.05, .02, 0), poleR=(-.9, -.6, -.4), poleL=(.6, -.9, .1))
CARRY = gun((-.16, .20, 0), (-.16, 1.12, .20), (.62, .72, .30), (-.4, .6, .2), hip=(0, -.05, 0), hipR=(-.05, .12, 0), headR=(0, .04, 0), poleR=(-.9, -.6, -.4), poleL=(.7, -.8, .1))
AIM = gun((-.78, .08, 0), (-.085, 1.435, .345), (0, .01, 1.), (0, 1., 0), hip=(.01, -.09, .03), hipR=(-.55, .04, 0), headR=(-.10, .12, .20), poleR=(-.9, -.35, -.1), poleL=(.35, -1., .1), footL=((.02, 0, .22), .05, 0), footR=((-.10, 0, -.26), -.85, 0))
KICK = gun((-.90, -.10, 0), (-.095, 1.455, .285), (0, .16, 1.), (0, 1., -.1), hip=(0, -.08, -.05), hipR=(-.60, -.02, 0), headR=(-.12, .0, .16), poleR=(-.9, -.35, -.1), poleL=(.35, -1., .1), footL=((.02, .015, .22), .05, -.10), footR=((-.10, 0, -.26), -.85, 0))
LOW = gun((-.10, .55, 0), (-.20, 1.10, .16), (-.50, .80, .10), (-.6, -.4, .4), hip=(.02, -.26, .06), hipR=(-.12, .35, 0), headR=(.05, .30, 0), freeL=(.22, .95, .52), poleR=(-.9, -.6, -.3), poleL=(.7, -.5, .1), footL=((.04, 0, .28), .10, 0), footR=((-.10, .05, -.28), -.55, .4))
REACH = gun((-.45, .15, 0), (-.18, 1.10, .20), (-.30, .90, .20), (-.6, -.3, .4), hip=(0, -.08, -.02), hipR=(-.3, .05, 0), headR=(.02, .1, 0), freeL=(.40, 1.05, -.12), poleR=(-.9, -.6, -.3), poleL=(.8, -.4, -.5))
def drape(k, back=0., sway=0.): return dict(k, Cape=(sway, .05 + back, 0), CapeTip=(sway * 1.4, .03 + back * .9, 0), TailL=(0, .03 + back * .6, sway * .5), TailR=(0, .03 + back * .6, sway * .5))
def idle(t): b = np.sin(t * pi); k = dict(REST, hip=(0, -.04 + .010 * b, 0), headR=(.05 + .10 * np.sin(t * pi - .6), .02 + .02 * b, 0), plume=(.05 * np.sin(t * pi - 1), .04 * np.sin(t * pi))); return drape(k, .02 * np.sin(t * pi - 1), .03 * np.sin(t * pi - .5))
def walk(t): ph = t / .64 * 2 * pi; return drape(run(ph, CARRY, step=.47, lift=.30, bob=.042, tw=.16, low=.05), .34 + .10 * np.sin(2 * ph + .8), .10 * np.sin(ph))
def recoil(t): k = keys(t, [(0, AIM), (.05, KICK, .6), (.22, AIM), (.30, AIM), (.42, REST)]); k['plume'] = (.30 * np.exp(-((t - .09) / .05) ** 2), 0); return drape(k, .20 * np.exp(-((t - .10) / .07) ** 2))
def shoulder(T):
    def f(t): k = keys(t, [(0, REST), (T, AIM, .7), (9, AIM)]); h = k['hip']; k['hip'] = (h[0], h[1] + .004 * np.sin(t * 7) * (t > T), h[2]); return drape(k, .03)
    return f
def trap(t): return drape(keys(t, [(0, REST), (.08, REACH), (.25, LOW, .8), (.34, LOW), (.55, REST)]), .10)
def stun(t): a = t / 1.2 * 2 * pi; k = gun((-.30 + .10 * np.sin(a), .40, .12 * np.cos(a)), (-.16, 1.06, .20), (.25, .95, .20), (-.5, .2, .4), hip=(.05 * np.cos(a), -.16, 0), hipR=(-.2, .10, .05 * np.cos(a)), headR=(.25 * np.sin(a), .55, .22 * np.cos(a)), plume=(.12 * np.sin(a), .1 * np.cos(a))); return drape(k, .05, .08 * np.cos(a))
CLIPS = dict(idle=(2., 20, idle), walk=(.64, 30, walk), attack=(.42, 40, recoil), aim=(.20, 30, shoulder(.16)), ability_q=(.55, 30, shoulder(.20)), ability_w=(.55, 30, trap), ability_e=(.20, 30, shoulder(.14)), ability_r=(1.0, 30, shoulder(.25)), stun=(1.2, 20, stun))
