"""How the towers and guardians move. The game turns whatever hangs from Turret toward the target, and tips Mirror at it; these clips come on top.
An attack starts as the shot leaves, because the game holds the wind-up ("aim") just before it. "beam" loops while the second tower burns."""
from rig import *
from troop_moves import flap
S = lambda t, T, n=1, o=0.: np.sin(2 * pi * n * t / T + o)
def pop(t, a, b): return np.clip(t / a, 0, 1) * np.exp(-np.maximum(t - a, 0) / b)   # up quickly, then dying away

# ---- the fire bowl rocks back as it throws
def rock(t): a = pop(t, .03, .10) * np.cos(np.maximum(t - .03, 0) * 26); return dict(Turret=(0, -.16 * a, 0), at=dict(Turret=(0, -.035 * abs(a), -.05 * a)))
def gather(t): u = np.clip(t / .25, 0, 1) ** 2; return dict(Turret=(0, .07 * u, 0), at=dict(Turret=(0, .02 * u, .02 * u)))
BRAZIER = dict(idle=(2., 6, lambda t: {}), aim=(.30, 24, gather), attack=(.50, 30, rock))

# ---- the mirror basks in the sun, face up, and comes down to aim
def bask(t): return dict(Turret=(.10 * S(t, 6), 0, 0), Mirror=(0, -.62 + .05 * S(t, 6, 1, 1.), 0))
def level(t): u = keys(t, [(0, (-.62,)), (.16, (.10,)), (.28, (0,)), (9, (0,))])[0]; return dict(Mirror=(0, u, 0))
def shake(a): return lambda t: dict(Mirror=(a * S(t, .5, 5), a * .8 * S(t, .5, 7, 1), a * .6 * S(t, .5, 6, 2)), at=dict(Turret=(0, 0, -.012 - .004 * S(t, .5, 4))))
MIRROR = dict(idle=(6., 10, bask), aim=(.30, 30, level), beam=(.5, 30, shake(.012)))

# ---- the winged eye rests with its wings folded back and throws them open to look at someone
def wings(f, v=0., q=0.): return dict(WingL=(1.12 * f + q, 0, -.50 * f + v), WingR=(-1.12 * f - q, 0, .50 * f - v), WingL2=(.35 * f + .6 * q, 0, -.25 * f + .6 * v), WingR2=(-.35 * f - .6 * q, 0, .25 * f - .6 * v))
def rest(t): return dict(wings(1., .05 * S(t, 6, 2)), Turret=(.10 * S(t, 6), 0, 0), Mirror=(0, -.42 + .05 * S(t, 6, 1, 1.), 0), at=dict(Mirror=(0, .012 * S(t, 6, 2, .5), 0)))
def wake(t): f, m = keys(t, [(0, (1., -.42)), (.15, (-.20, .10)), (.30, (0., 0.)), (9, (0., 0.))]); return dict(wings(f, .10 * (1 - f) * np.exp(-t * 5)), Mirror=(0, m, 0))
def gaze(t): return dict(wings(0., .05 * S(t, .5, 2), .05 * S(t, .5, 4, 1)), Mirror=(.010 * S(t, .5, 5), .010 * S(t, .5, 7, 1), 0), at=dict(Turret=(0, 0, -.012 - .004 * S(t, .5, 4))))
EYE = dict(idle=(6., 10, rest), aim=(.32, 30, wake), beam=(.5, 30, gaze))

# ---- the cobra sways, rears back, and strikes
def snake(n1=0., n2=0., h=0., jaw=0., r=0., y=0., hy=0.): return dict(Neck1=(y * .4, n1, r), Neck2=(y * .6, n2, -1.5 * r), Head=(hy, h, .6 * r), Jaw=(0, jaw, 0))
def sway(t): r = .13 * S(t, 4); q = .05 * S(t, 4, 2, .6); return snake(q, -.6 * q, -.4 * q, .05 + .25 * np.exp(-((t - 2.9) / .10) ** 2), r, .16 * S(t, 4, 1, .9), -.10 * S(t, 4, 1, .4))
CR, CB, CH = (0, 0, 0, .05), (-.30, -.34, .58, .30), (.50, .46, -.72, .85)
def rear(t): return snake(*keys(t, [(0, CR), (.18, CB), (9, CB)]))
def lunge(t): return snake(*keys(t, [(0, CB), (.07, CH, 1.6), (.17, tuple(A(CH) * [.8, .8, .8, 1.])), (.50, (-.08, -.08, .12, .1)), (.62, CR)]))
COBRA = dict(idle=(4., 15, sway), aim=(.30, 30, rear), attack=(.62, 30, lunge))

# ---- Jupiter, after the Artemision Bronze: one arm out to measure the throw, the other drawn back behind his head
JS = dict(footL=((.06, 0, .10), .20, 0), footR=((-.05, 0, -.10), -.45, 0), rg=0., lg=0.)
JI = dict(JS, hip=(-.03, -.03, 0), hipR=(-.10, 0, .05), chestR=(-.06, -.02, -.04), headR=(.06, .10, 0), hal=((-.43, .97, .20), (.12, .50, .86), (1., 0, 0)), poleR=(-.15, -.7, -.8), freeL=(.43, 1.10, .32), axL=(-.5, .9, .3), poleL=(.2, -.9, -.4), Cape=(0, .04, 0), CapeTip=(0, .03, 0))
JW = dict(JS, hip=(-.02, -.10, -.07), hipR=(-.55, -.02, 0), chestR=(-.95, -.10, .06), headR=(-.02, .04, 0), hal=((-.60, 1.60, .02), (.80, .12, .58), (0, 1., 0)), poleR=(-.7, -.1, -.9), freeL=(.66, 1.50, .24), axL=(.2, 1., .1), poleL=(.3, -.9, -.4), footL=((.05, 0, .27), .05, 0), footR=((-.05, .02, -.27), -.9, .15), Cape=(.1, .16, 0), CapeTip=(.1, .10, 0))
JH = dict(JS, hip=(.03, -.15, .10), hipR=(.30, .12, 0), chestR=(.62, .36, -.05), headR=(.02, .08, 0), hal=((-.16, 1.18, .58), (.30, -.50, .80), (0, 1., 0)), poleR=(-.9, .1, -.1), freeL=(.44, 1.02, -.06), axL=(0, -.3, 1.), poleL=(.8, -.2, -.8), footL=((.06, 0, .27), .05, 0), footR=((-.07, .07, -.26), -.5, .55), Cape=(-.2, .50, 0), CapeTip=(-.1, .45, 0))
def breathe(P, T, a=1.): return lambda t: dict(P, hip=tuple(A(P['hip']) + [.010 * a * S(t, T), .008 * a * S(t, T, 2), 0]), chestR=tuple(A(P['chestR']) + [.03 * a * S(t, T), -.025 * a * S(t, T, 2, .4), 0]), headR=tuple(A(P['headR']) + [.16 * a * S(t, T, 1, -.8), 0, 0]), Cape=(.03 * S(t, T, 1, -.5), P.get('Cape', (0, 0, 0))[1] + .04 * S(t, T, 2), 0), CapeTip=(.04 * S(t, T, 1, -1), P.get('CapeTip', (0, 0, 0))[1] + .05 * S(t, T, 2, -.8), 0))
JUPITER = dict(idle=(4., 15, breathe(JI, 4.)), aim=(.24, 30, lambda t: keys(t, [(0, JI), (.20, JW), (9, JW)])), attack=(.90, 30, lambda t: keys(t, [(0, JW), (.11, JH, 1.8), (.27, lerp(JH, JI, .06)), (.90, JI)])))

# ---- Anubis lifts his sceptre off the stone, thrusts its flower at them, and plants it again. The scales swing behind his hand
AI = dict(JS, hip=(.02, -.02, 0), hipR=(.05, 0, -.03), chestR=(.02, 0, .02), headR=(.04, .10, 0), hal=((-.52, 1.08, .26), (.0, 1., .03), (0, 0, 1.)), poleR=(-.35, -.9, -.5), freeL=(.44, 1.22, .38), axL=(0, 0, 1.), poleL=(.25, -1., -.3), footL=((.04, 0, .05), .12, 0), footR=((-.04, 0, -.05), -.12, 0), scales=(.1, 0, 0))
AW = dict(AI, hip=(-.02, -.08, -.06), hipR=(-.35, -.03, 0), chestR=(-.62, -.10, .04), headR=(.0, .05, 0), hal=((-.50, 1.34, -.02), (.16, .92, -.36), (0, .3, 1.)), poleR=(-1., -.2, -.4), freeL=(.50, 1.30, .28), footL=((.05, 0, .22), .05, 0), footR=((-.05, 0, -.24), -.7, 0), scales=(.0, .25, .10))
AH = dict(AI, hip=(.03, -.14, .10), hipR=(.22, .08, 0), chestR=(.46, .24, 0), headR=(.0, .08, 0), hal=((-.20, 1.26, .50), (-.10, .36, .93), (0, -.9, .4)), poleR=(-.9, -.1, -.2), freeL=(.52, 1.12, .14), footL=((.05, 0, .24), .05, 0), footR=((-.06, .05, -.25), -.5, .45), scales=(.3, -.50, -.20))
def weigh(t): a = .14 * S(t, 4, 2); return dict(breathe(AI, 4., .7)(t), scales=(.1 + .1 * S(t, 4), .05 * S(t, 4, 2, .5), a))
def plant(t): k = keys(t, [(0, AW), (.10, AH, 1.8), (.26, lerp(AH, AI, .05)), (.62, AI), (.9, AI)]); w = np.exp(-np.maximum(t - .1, 0) * 3.5); k['scales'] = (k['scales'][0], k['scales'][1] + .5 * w * np.sin(t * 15), .4 * w * np.sin(t * 13 + 1)); return k
ANUBIS = dict(idle=(4., 15, weigh), aim=(.24, 30, lambda t: keys(t, [(0, AI), (.20, AW), (9, AW)])), attack=(.90, 30, plant))

MARBLE_RUIN = SAND_RUIN = dict(idle=(1., 2, lambda t: {}))
