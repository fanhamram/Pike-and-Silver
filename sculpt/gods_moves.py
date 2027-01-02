"""How the two gods move. Until all four shrines of their side are broken they are statues ("idle"). Then they wake, sit alive ("ready") and strike at whoever comes near.
The blow of "attack" lands 1.05 seconds in, as in _tick_thrones in scripts/game.gd. The game turns Chest and Head toward whom they look at. "die" is worked out in falling.py."""
from rig import *
from tower_moves import S, pop
from falling import Fall
def bump(t, a, b, e=.15): return sst(a, a + e, t) * sst(b, b - e, t)
def god(chest=(0, 0, 0), head=(0, 0, 0), y=0., R=((0, 0, 0), (0, 0, 0)), L=((0, 0, 0), (0, 0, 0)), **more):
    "R, L: how far each hand is from where it rests, and how it is turned. Turns are (round, nose down, sideways)"
    at = {'Chest': (0, y, 0), **more.pop('at', {})}; return dict(Chest=chest, Head=head, at=at, step=dict(HandR=R, HandL=L), **more)
def add_(a, b): return {k: add_(a.get(k, {}), b.get(k, {})) if isinstance(a.get(k, b.get(k)), dict) else plus(a.get(k), b.get(k)) for k in {**a, **b}}
def plus(a, b):
    if a is None or b is None: return a if b is None else b
    return tuple(plus(x, y) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + b
def shiver(t, a, f=37.): return (a * np.sin(t * f * 1.3), a * np.sin(t * f), a * .7 * np.sin(t * f * .8 + 1))

# ---------------------------------------------------------------- Zeus
ZS = god(head=(0, .16, 0), chest=(0, .02, 0))
def zbreath(t):
    T = 6.; b = S(t, T, 2); return god(chest=(.012 * S(t, T, 1), -.03 - .012 * b, 0), y=.006 * b, head=(.05 * S(t, T, 1, .6), -.07 + .012 * b + .02 * S(t, T, 1), .015 * S(t, T, 1, 2.)), R=((0, .05 + .012 * b, .03), (.05 * S(t, T, 1), -.12 + .03 * b, 0)), Eagle=(.35 * bump(t, 1.2, 2.4, .12) - .4 * bump(t, 3.9, 5.0, .12), .03 * S(t, T, 3), 0))
Z0 = zbreath(0.)
def zwake(t):   # the head comes up first, as if out of a long sleep, then the thunderbolt
    k = keys(t, [(0, ZS), (.25, ZS), (.55, god(head=(0, -.02, .03), chest=(0, .0, 0))), (.95, god(head=(0, -.26, 0), chest=(0, -.07, 0), y=.02, R=((-.03, .20, .02), (0, -.35, 0)), Eagle=(0, -.25, 0))), (1.5, Z0), (1.7, Z0)]); a = bump(t, .08, .85, .15); return add_(k, dict(Head=shiver(t, .012 * a), Chest=shiver(t, .006 * a, 31.)))
ZR = god(chest=(-.30, -.11, .05), head=(.16, .02, 0), y=.03, R=((-.20, 1.30, -.55), (0, -1.45, .15)), Eagle=(0, -.35, 0))
ZT = god(chest=(.24, .15, -.03), head=(-.10, .10, 0), y=-.01, R=((.22, .42, .46), (.2, -.10, 0)), Eagle=(0, .25, 0))
def zsmite(t): k = keys(t, [(0, Z0), (.55, ZR), (.90, lerp(ZR, ZT, -.06)), (1.05, ZT, 1.8), (1.28, lerp(ZT, Z0, .12)), (1.9, Z0)]); return add_(k, dict(Chest=shiver(t, .010 * bump(t, .5, .95, .1)), at=dict(HandR=(0, 0, 0))))
Z_BOXES = [((0, .22, .15), (.86, .22, .95)), ((0, .80, -.13), (.60, .42, .50)), ((0, .95, .15), (.38, .40, .55)), ((0, .07, 0), (1.25, .075, 1.25))]
def zshock(t): a = sst(0, .1, t) * sst(1.6, .6, t); return add_(lerp(Z0, god(head=(.1, -.38, .05), chest=(0, -.10, 0), R=((-.05, .25, -.05), (0, -.5, 0))), sst(0, .35, t)), dict(Head=shiver(t, .018 * a), Chest=shiver(t, .012 * a), Lap=shiver(t, .004 * a), Seat=shiver(t, .005 * a), Back=shiver(t, .010 * a)))
ZF = Fall(zshock, [(('HandR',), .45, (-.3, .6, .5), (2., -1., 1.5)), (('ArmR',), .62, (-.5, .1, .2), (1.5, 0, 1.2)), (('Sceptre',), .55, (.55, .1, .25), (.55, 0, -.9)), (('ArmL',), .80, (.5, .1, .3), (1.5, 0, -1.4)), (('Head',), .70, (-.10, .5, .55), (2.6, .5, .6)), (('Back',), 1.0, (0, .1, -.35), (-1.1, 0, .15)), (('Chest',), 1.05, (.25, .2, -.15), (-.5, .4, -1.3)), (('SideL',), 1.1, (.5, .1, .1), (0, .2, -1.6)), (('SideR',), 1.15, (-.5, .1, -.1), (0, -.3, 1.5))], Z_BOXES, 3.6)
def sink(t, a, b): return sst(a, b, t) ** 2
def zdie(t): k = zshock(t); u, v = sink(t, 1.15, 1.75), sink(t, 1.35, 1.9); k['Lap'] = plus(k['Lap'], (.06 * u, .30 * u, -.16 * u)); k['Seat'] = plus(k['Seat'], (-.04 * v, -.10 * v, .12 * v)); k['at'] = {**k['at'], 'Lap': (.04 * u, -.20 * u, .10 * u), 'Seat': (0, -.16 * v, 0)}; k['fall'] = (ZF, t); return k
ZEUS = dict(idle=(1., 2, lambda t: ZS), wake=(1.7, 30, zwake), ready=(6., 15, zbreath), attack=(1.9, 30, zsmite), die=(3.6, 30, zdie))

# ---------------------------------------------------------------- Osiris
def scales(a): return dict(Beam=(0, a, 0), PanF=(0, -a, 0), PanB=(0, -a, 0))
OS = dict(god(head=(0, .13, 0), chest=(0, .02, 0)), **scales(.0))
def obreath(t): T = 6.; b = S(t, T, 2); return dict(god(chest=(.010 * S(t, T, 1), -.02 - .010 * b, 0), y=.005 * b, head=(.05 * S(t, T, 1, .6), -.04 + .010 * b, .02 * S(t, T, 1, 2.)), R=((0, .004 * b, .004 * b), (0, 0, 0)), L=((0, .004 * b, .004 * b), (0, 0, 0)), Lash=(.05 * S(t, T, 2, 1.), 0, .05 * S(t, T, 1))), **scales(.055 * S(t, T, 1, .8)))
O0 = obreath(0.)
def owake(t): k = keys(t, [(0, OS), (.25, OS), (.55, dict(god(head=(0, .02, .03)), **scales(.16))), (.95, dict(god(head=(0, -.22, 0), chest=(0, -.06, 0), y=.02, L=((-.03, .06, .05), (0, 0, .10)), R=((.02, .03, .06), (0, 0, -.10))), **scales(-.20))), (1.3, lerp(dict(god(), **scales(.12)), O0, .6)), (1.7, O0)]); a = bump(t, .08, .85, .15); return add_(k, dict(Head=shiver(t, .012 * a), Chest=shiver(t, .006 * a, 31.)))
OR = dict(god(chest=(-.26, -.10, .04), head=(.14, .02, 0), y=.02, R=((-.53, 1.12, -.30), (-.10, 0, 1.45)), L=((-.05, .02, .04), (-.15, 0, 0)), Lash=(0, -.2, -.5)), **scales(.20))
OT = dict(god(chest=(.24, .13, -.03), head=(-.10, .10, 0), y=-.01, R=((-.20, .12, .56), (-1.40, .10, -1.05)), L=((.03, .0, -.02), (.12, 0, 0)), Lash=(0, .1, .9)), **scales(-.22))
def osmite(t): k = keys(t, [(0, O0), (.55, OR), (.90, lerp(OR, OT, -.06)), (1.05, OT, 1.8), (1.28, lerp(OT, O0, .12)), (1.9, O0)]); return add_(k, dict(Chest=shiver(t, .010 * bump(t, .5, .95, .1)), Lash=(0, 0, .5 * pop(t - 1.05, .04, .2) if t > 1.05 else 0.)))
O_BOXES = [((0, .22, .18), (.84, .22, .92)), ((0, .80, -.15), (.43, .40, .45)), ((0, .95, .15), (.30, .40, .55)), ((0, .07, 0), (1.25, .075, 1.25))]
def oshock(t): a = sst(0, .1, t) * sst(1.6, .6, t); return add_(lerp(O0, dict(god(head=(.1, -.34, .05), chest=(0, -.09, 0), R=((-.05, .03, .08), (0, 0, 0)), L=((.05, .03, .08), (0, 0, 0))), **scales(.3)), sst(0, .35, t)), dict(Head=shiver(t, .018 * a), Chest=shiver(t, .012 * a), Lap=shiver(t, .004 * a), Seat=shiver(t, .004 * a), Back=shiver(t, .008 * a)))
OF = Fall(oshock, [(('Post',), .45, (-.25, .0, .25), (.5, 0, .9)), (('Crown',), .55, (.10, .6, -.50), (-2.2, .3, .5)), (('HandR',), .62, (-.5, .5, .5), (1.5, -1., 2.)), (('HandL',), .70, (.5, .5, .5), (1.5, 1., -2.)), (('Head',), .85, (.10, .3, .55), (2.4, .5, -.6)), (('ArmR',), .85, (-.5, .1, .2), (1.2, 0, 1.4)), (('ArmL',), .95, (.5, .1, .2), (1.2, 0, -1.4)), (('Back',), 1.0, (0, .1, -.35), (-1.1, 0, .15)), (('Chest',), 1.10, (-.25, .2, -.1), (-.4, -.4, 1.3)), (('Lotus',), .9, (.5, .1, .3), (.8, 0, -.9))], O_BOXES, 3.6)
def odie(t): k = oshock(t); u, v = sink(t, 1.15, 1.75), sink(t, 1.35, 1.9); k['Lap'] = plus(k['Lap'], (-.06 * u, .30 * u, .14 * u)); k['Seat'] = plus(k['Seat'], (.05 * v, -.08 * v, -.10 * v)); k['at'] = {**k['at'], 'Lap': (-.03 * u, -.20 * u, .10 * u), 'Seat': (0, -.14 * v, 0)}; k['fall'] = (OF, t); return k
OSIRIS = dict(idle=(1., 2, lambda t: OS), wake=(1.7, 30, owake), ready=(6., 15, obreath), attack=(1.9, 30, osmite), die=(3.6, 30, odie))
