"""How the towers move; the guardians are in guardian_moves.py. The game turns whatever hangs from Turret toward the target, and tips Mirror at it; these clips come on top.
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

MARBLE_RUIN = SAND_RUIN = dict(idle=(1., 2, lambda t: {}))
