"""Augustine's animations: how long each lasts, frames a second, and the pose at any moment."""
from rig import *
GUARD = dict(F0, hip=(0, -.05, 0), hipR=(-.25, .04, 0), chestR=(-.38, .10, 0), headR=(.02, .06, 0), hal=((-.34, 1.0, .20), (.82, .40, .46), (.3, -.75, .5)), rg=-.36, lg=.18)
CARRY = dict(GUARD, hipR=(-.06, .12, 0), chestR=(-.18, .22, 0), headR=(0, .05, 0), hal=((-.33, 1.02, .14), (.56, .66, .50), (.7, -.5, -.2)), rg=-.36, lg=.18)
LANCE = dict(GUARD, hipR=(-.30, .25, 0), chestR=(-.45, .42, 0), headR=(0, .10, 0), hal=((-.30, .98, .02), (.34, .40, .86), (.8, -.6, 0)), rg=-.34, lg=.14, hip=(0, -.10, .05))
WIND = dict(GUARD, hip=(0, -.04, -.04), hipR=(-.5, 0, 0), chestR=(-.85, -.08, 0), headR=(-.05, .05, 0), hal=((-.20, 1.40, .30), (-.45, .80, -.40), (.2, .5, 1.)), rg=-.05, lg=-.50, footR=((-.10, 0, -.26), -.6, 0))
HIT = dict(GUARD, hip=(.03, -.16, .12), hipR=(.35, .12, 0), chestR=(.60, .34, 0), headR=(.05, .15, 0), hal=((-.05, 1.16, .46), (.15, .30, .94), (.1, -1., 0)), rg=-.02, lg=-.44, footR=((-.10, .03, -.34), -.5, .3), footL=((.07, 0, .30), .15, 0))
SPIN = dict(GUARD, hip=(0, -.14, 0), hipR=(0, .10, 0), chestR=(.10, .22, 0), headR=(.35, .05, 0), hal=((.05, 1.14, .46), (.96, .02, .12), (.0, 0, 1.)), rg=-.10, lg=.24, footL=((.16, 0, .06), .4, 0), footR=((-.16, 0, -.04), -.4, 0))
RAISE = dict(GUARD, hip=(0, .0, .03), hipR=(-.05, -.05, 0), chestR=(-.10, -.20, 0), headR=(.0, -.30, 0), hal=((-.36, 1.98, .16), (.10, 1., .10), (.4, 0, 1.)), rg=-.05, lg=0., freeL=(.62, 1.72, .22), poleL=(.8, -.8, -.2), poleR=(-.9, -.4, .1))
DOWN = dict(GUARD, lg=.24, freeL=(.34, 1.20, .34))
def idle(t): b = np.sin(t * pi); return dict(GUARD, hip=(0, -.05 + .012 * b, 0), chestR=(-.38 + .02 * np.sin(t * pi + 1), .10 - .025 * b, 0), headR=(.02 + .05 * np.sin(t * pi - .7), .06 + .02 * b, 0), plume=(.05 * np.sin(t * pi - 1), .04 * np.sin(t * pi)))
def attack(t): k = keys(t, [(0, WIND), (.13, HIT, 1.6), (.22, HIT), (.42, GUARD)]); k['plume'] = (.35 * np.exp(-((t - .17) / .07) ** 2) - .2 * np.exp(-((t - .06) / .05) ** 2), 0); return k
def spin(t): k = dict(SPIN); k['root'] = -2 * pi * (t / .42) - pi / 2; k['plume'] = (-.35, -.25); return k
def charge(t): return run(t / .44 * 2 * pi, LANCE, step=.56, lift=.34, bob=.05, tw=.14, low=.05)
def cry(t): k = keys(t, [(0, DOWN), (.12, dict(DOWN, hip=(0, -.16, 0))), (.32, RAISE), (1.1, RAISE)]); k['chestR'] = (k['chestR'][0], k['chestR'][1] + .02 * np.sin(t * 30) * (t > .3), 0); k['plume'] = (.25 * np.exp(-((t - .33) / .08) ** 2), 0); return k
def stun(t): a = t / 1.2 * 2 * pi; return dict(GUARD, hip=(.05 * np.cos(a), -.17, 0), hipR=(-.2, .10, .05 * np.cos(a)), chestR=(-.3 + .10 * np.sin(a), .42, .12 * np.cos(a)), headR=(.25 * np.sin(a), .62, .22 * np.cos(a)), hal=((-.33, .96, .27), (.35, .92, .20), (.3, 0, 1.)), plume=(.12 * np.sin(a), .1 * np.cos(a)))
CLIPS = dict(idle=(2., 20, idle), walk=(.62, 30, lambda t: run(t / .62 * 2 * pi, CARRY)), attack=(.42, 40, attack), ability_q=(.42, 40, spin), ability_e=(.44, 30, charge), ability_r=(1.1, 30, cry), stun=(1.2, 20, stun))
