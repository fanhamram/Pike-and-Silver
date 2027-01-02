"""How Griet moves. She is strong, no longer young, and carries a gun as heavy as a child: the weight leads and she goes after it. At ease it lies over her shoulder like an axe, a fist on her hip.
In a fight it hangs at her right hip, her mailed hand on the dolphin on top, and every shot throws it up and her back a step. She lobs a bomb with the butt on the ground and a knee beside it, the way a mortar stands,
and after the hook has gone out she lets go of the handle and hauls on the rope.
Everything is given in the figure's own space, in metres, with the ground at 0. The gun is placed first and both hands follow it. 'pole': where the right hand holds it and which way the muzzle points;
'edge': the way the top of the barrel faces; 'plantL' and 'plantR' take a hand off the gun."""
from types import SimpleNamespace
from rig import *
from griet import S, ON, own, frame_of, MUZZLE, AX
from common import kit
import human
MAN = human.Body(S); TALL = 2.00; PACE = 322 / (158 / TALL)   # metres a second she runs: her speed in the game over the size she is drawn at
K_ = kit(S, own); J = {b[0]: b[2] for b in K_.bones}; JJ = K_.J; UP = K_.up
def _rig():
    G = {}
    for s, x in (('L', 1), ('R', -1)): R_ = frame_of(J['Hand.' + s], J['Forearm.' + s], x); G[s] = (J['Hand.' + s] + R_[:, 0] * .088 * S['hand'], R_[:, 0], R_[:, 1], R_[:, 2])
    return Rig(dict(bones=K_.bones, grips=G))
RIG = _rig()
def body(k): R = turn(*k['hipR']); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return c, J['Hips'] + A(k['hip'], float) + R @ (J['Spine'] - J['Hips']) + mid @ (J['Chest'] - J['Spine'])
def gun(k):
    "where the gun is, and how it is turned"
    q, d = k['pole']; y = nrm(A(d, float)); b = A(k['edge'], float); x = nrm(b - y * (y @ b)); return A(q, float), np.stack([x, y, np.cross(x, y)], 1)
def held(k, hands='LR'):
    "the same pose, with the place of each hand on the gun worked out, unless the pose says where that hand is"
    k = dict(k); c, _ = body(k); g, W = gun(k)
    for s in hands:
        if 'plant' + s not in k: R, w = ON[s]; k['plant' + s] = (tuple(g + W @ w), tuple(W @ R[:, 0]), tuple(W @ R[:, 2]), tuple(c @ A(k['pole' + s], float)))
    return k
def knees(k):
    "where the knees, the middles of the shins and the ankles are, seen from the hips"
    R, X = dict(Hips=turn(*k['hipR'])), dict(Hips=JJ['hips'] + A(k['hip'], float)); out = []; me = SimpleNamespace(J={})
    for s, x in (('L', 1), ('R', -1)):
        n = [b + s for b in ('T', 'K', 'F')]; me.J.update(zip(n, [JJ[b] * [x, 1, 1] for b in ('thigh', 'knee', 'ankle')])); fp, yaw, _ = k['foot' + s]; X[n[0]] = X['Hips'] + R['Hips'] @ (me.J[n[0]] - JJ['hips']); Rig.limb(me, R, X, n, A(fp, float) + me.J[n[2]], A(k.get('knee' + s, (.12 * x, 0, 1.)), float), A([0, 0, 1.])); a, b = [R['Hips'].T @ (X[i] - X['Hips']) for i in n[1:]]; out += [a, a + (b - a) * .55, a + (b - a) * .95]
    return out
def dress(k, back=0., wide=0., sway=0., hang=0., low=0.):
    "the skirt lies on whichever leg pushes it. back: how far it blows back, wide: how far it stands out, sway: to her left, hang: how far what is at her belt swings, low: how far the skirt is kept from hanging, when she kneels or lies"
    f, b, o = [0., 0.], [0., 0.], [0., 0.]
    for i, p in enumerate(knees(k)):
        s, n = divmod(i, 3); d = max(.03 - p[1], .12); rz = (.215, .27, .33)[n]; lean = lambda q, rest: max(np.arctan2(q + (.155, .130, .085)[n] - .09, d) - np.arctan2(rest - .09, d), 0.); f[s] = max(f[s], lean(p[2], rz)); b[s] = max(b[s], lean(-p[2], rz)); o[s] = max(o[s], lean(p[0] * (1 - 2 * s), rz + .05))
    F, B = min(max(f), 1.35), min(max(b), 1.1); u = -k['hipR'][1]; h = 1 - low   # it hangs down whichever way the hips lean
    k = dict(k, SkirtF=(0, -1.25 * F + back * .25 * (F < .1) + .35 * u * h, sway * .6), SkirtB=(0, 1.35 * B + back + wide + .5 * u * h, sway * .6), SkirtBT=(0, .6 * back, sway * .5), SkirtL=(0, .3 * back - 1.3 * min(f[0], 1.35) + 1.0 * min(b[0], 1.) + .4 * u * h, min(1.0 * o[0], .7) + wide + sway), SkirtR=(0, .3 * back - 1.3 * min(f[1], 1.35) + 1.0 * min(b[1], 1.) + .4 * u * h, -min(1.0 * o[1], .7) - wide + sway))
    l, r = k['SkirtL'], k['SkirtR']; k['Sash'] = (sway, k['SkirtF'][1] * .9 - .10 * hang + back * .5, .5 * l[2] + sway); k['Bombs'] = (0, .55 * l[1] + .6 * hang + .5 * back, .85 * max(l[2], 0) + .5 * sway); k['Bag'] = (0, .8 * r[1] - .5 * hang + .4 * back, .8 * min(r[2], 0) + .5 * sway); k['Coil'] = (0, .55 * max(k['SkirtB'][1], 0) + .5 * max(r[1], 0) + .5 * hang + .4 * back, .7 * min(r[2], 0) + .8 * sway); return k
def fit(k):
    "turns a pose given in the figure's space into what rig.py wants"
    k = held(k); c, X = body(k); p, W = gun(k); del k['pole'], k['edge']; k['hal'] = (tuple(c.T @ (p - X) + J['Chest'] - [0, UP, 0]), tuple(c.T @ W[:, 1]), tuple(c.T @ W[:, 0])); k['rg'] = k['lg'] = 0.; return k

# ---------------------------------------------------------------- poses
def pose(**k): return dict(dict(hip=(0, 0, 0), hipR=(0, 0, 0), chestR=(0, 0, 0), headR=(0, 0, 0), poleL=(.9, -.55, .1), poleR=(-.9, -.25, -.8), edge=(0, 1., 0)), **k)
HIPHAND = ((.318, 1.150, .085), (-.62, -.66, .10), (-.55, .10, -.80), (.9, .1, -.75))   # a fist on her hip: its wrist, the way its fingers and its palm face, and the elbow
SHOULDERED = dict(pole=((-.285, 1.335, .245), (.05, .84, -.50)), edge=(-.20, .50, .84), poleR=(-.75, -1., .0))
STAND = pose(hip=(-.050, -.015, 0), hipR=(.10, .02, -.07), chestR=(.06, -.05, .05), headR=(.06, .03, -.03), footL=((.08, 0, .09), .45, 0), footR=((-.03, 0, -.05), -.35, 0), plantL=HIPHAND, **SHOULDERED)
DOWN = pose(hip=(-.02, -.045, -.01), hipR=(.0, .03, -.02), chestR=(.02, .10, .02), headR=(-.06, .30, .02), footL=((.07, 0, .12), .35, 0), footR=((-.05, 0, -.08), -.40, 0), pole=((-.170, 1.070, .300), (.14, .96, .02)), edge=(.45, -.05, .9), poleR=(-.9, -.9, -.1))
PEER = dict(DOWN, chestR=(.04, .30, .02), headR=(-.10, .62, .06), pole=((-.155, 1.050, .300), (.10, .97, .05)))
READY = pose(hip=(.01, -.095, -.02), hipR=(-.34, .06, 0), chestR=(-.34, .14, .03), headR=(-.02, .04, 0), footL=((.05, 0, .22), .12, 0), footR=((-.09, 0, -.22), -.75, 0), pole=((-.245, 1.095, .085), (.17, .06, 1.)), edge=(-.10, 1., 0))
HEFT = dict(READY, hip=(-.01, -.120, -.06), hipR=(-.42, .06, .0), chestR=(-.48, .10, .05), pole=((-.265, 1.055, -.010), (.20, -.02, 1.)), edge=(-.16, 1., 0))
AIM = dict(READY, hip=(.02, -.135, .05), hipR=(-.34, .11, 0), chestR=(-.30, .22, .02), pole=((-.235, 1.075, .145), (.14, .03, 1.)))
KICK = dict(READY, hip=(-.02, -.075, -.10), hipR=(-.44, -.05, .02), chestR=(-.56, -.20, .07), headR=(-.06, -.06, .02), footL=((.05, .03, .20), .12, -.22), footR=((-.09, 0, -.27), -.75, 0), pole=((-.275, 1.150, -.060), (.12, .55, .85)), edge=(-.15, .9, -.55))
SETTLE = dict(READY, hip=(-.01, -.115, -.05), hipR=(-.38, .04, 0), chestR=(-.42, .08, .04), pole=((-.255, 1.085, .035), (.18, .0, 1.)))
FREE = {n: v for n, v in READY.items() if n != 'pole'}
PORT = pose(pole=((-.215, 1.075, .235), (.60, .34, .72)), edge=(-.28, .94, -.20), poleL=(.9, -.5, .1), poleR=(-1., -.4, -.5))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def shift(k, n, at=(0, 0, 0), by=(0, 0, 0)): p, r, *e = k[n]; k[n] = (tuple(A(p) + at), tuple(A(r) + by), *e)

def idle(t):   # the gun on her shoulder, a fist on her hip; then she takes it down, looks into it, blows out the soot, and puts it back
    T = 8.4; w = t / T * 2 * pi; b = np.sin(3 * w); k = keys(t, [(0, held(STAND)), (2.6, held(STAND)), (3.35, held(DOWN)), (3.75, held(PEER)), (4.9, held(PEER)), (5.25, held(DOWN)), (6.1, held(STAND)), (T, held(STAND))]); off = sst(.5, 1.0, t) * sst(2.3, 1.8, t); off2 = sst(6.6, 7.0, t) * sst(8.2, 7.7, t); blow = puff(t, 4.45, 1., .11); cough = puff(t, 4.78, 1., .07)
    add(k, 'hip', .012 * np.sin(w), .005 * b, 0); add(k, 'chestR', .02 * np.sin(w), -.018 * b - .05 * puff(t, 4.2, 1., .14) + .07 * blow, 0); add(k, 'headR', .50 * off - .42 * off2, .012 * b + .03 * off - .12 * puff(t, 4.2, 1., .14) + .10 * blow - .20 * cough, .05 * off - .03 * off2 + .06 * cough); k['plume'] = (.04 * b + .30 * sst(3.3, 3.8, t) * sst(5.3, 4.9, t) - .12 * cough, .05 * np.sin(2 * w) - .16 * off + .14 * off2)
    h = np.sin((t - 3.2) * 9) * np.exp(-max(t - 3.2, 0) * 2.2) * (t > 3.2) * .25 + np.sin((t - 6.1) * 9) * np.exp(-max(t - 6.1, 0) * 2.2) * (t > 6.1) * .22; return dress(k, sway=.014 * np.sin(2 * w), hang=.03 * np.sin(2 * w) + h)
def ready(t):
    w = t / 1.5 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(READY); add(k, 'hip', .012 * b, -.008 + .009 * c, .008 * b); add(k, 'chestR', .03 * b, .014 * c, .010 * b); add(k, 'headR', .0, -.01 * c, 0); shift(k, 'pole', (.004 * b, .006 * c, .006 * b), (.03 * b, .020 * c, 0)); k['plume'] = (.06 + .03 * c, .05 * b); return dress(k, back=.02 * c, sway=.02 * b, hang=.05 * b)
RUN = MAN.time('run', PACE)
def sole(f): (_, y, _), _, p = f; a = J['Foot.L'][1]; return max(0., -(y + a + min(-a * np.cos(p) - z * np.sin(p) for z in (-.08, .17, .275))))
def walk(t):   # she runs with the gun across her, and it drags her from side to side
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; s2, c2, s1, c1 = np.sin(2 * ph + .6), np.cos(2 * ph), np.sin(ph), np.cos(ph); k = dict(PORT); k.update(MAN.legs(p, wide=1.30, ahead=.02, lift=.64, low=.05)); h = k['hip']; [k.update({n: ((k[n][0][0], k[n][0][1] + sole(k[n]), k[n][0][2]), *k[n][1:])}) for n in ('footL', 'footR')]
    k['hip'] = (.030 * np.sin(ph + .5), -.06 + 1.1 * (h[1] + .06), 0); h = k['hipR']; k['hipR'] = (1.2 * h[0], h[1] + .05, 1.5 * h[2]); k['chestR'] = (-.10 + .9 * p['chestR'][0], .17 + .8 * (p['chestR'][1] - .2), 1.2 * p['chestR'][2] + .05 * np.sin(ph + .4)); k['headR'] = (.02 * s1, .02 + .03 * c2, -.03 * np.sin(ph + .4)); y = k['hip'][1] + .06
    sway = p['chestR'][0]; shift(k, 'pole', (.11 * sway + .020 * s1, 1.1 * y - .026 * np.sin(2 * ph - .5), .04 * c1), (.15 * s1, .10 * np.sin(2 * ph - .7), .12 * c1)); k['plume'] = (.34 + .16 * s2, .20 * np.sin(ph + .4)); return dress(k, back=.20 + .07 * np.sin(2 * ph + .9), wide=.02, sway=.08 * np.sin(ph + .3), hang=.24 * np.sin(2 * ph - .3))
def attack(t):   # it goes off at .26
    k = keys(t, [(0, READY), (.15, HEFT, .8), (.26, AIM, 1.5), (.305, KICK, .5), (.50, SETTLE, .8), (.78, READY)]); j = puff(t, .30, 1., .04); add(k, 'headR', .03 * j, -.10 * j, .04 * j); k['plume'] = (.06 + .40 * puff(t, .35, 1., .08) - .16 * puff(t, .50, 1., .08), .10 * puff(t, .18, 1., .07)); return dress(k, back=.24 * puff(t, .38, 1., .10), hang=.40 * puff(t, .38, 1., .10) - .15 * puff(t, .18, 1., .08))
# Q: a whole bag of shot at once. She squats behind it, and it throws her back on her heels
SQUAT = dict(READY, hip=(.0, -.235, .03), hipR=(-.30, .16, 0), chestR=(-.24, .34, .02), headR=(.0, .10, .02), footL=((.08, 0, .28), .18, 0), footR=((-.13, 0, -.24), -.80, 0), pole=((-.225, .965, .150), (.12, .10, 1.)))
BLAST = dict(READY, hip=(-.02, -.02, -.20), hipR=(-.48, -.20, .03), chestR=(-.66, -.36, .10), headR=(-.10, -.02, .03), footL=((.07, .13, .24), .12, -.45), footR=((-.11, .0, -.34), -.80, 0), pole=((-.300, 1.215, -.130), (.05, .88, .50)), edge=(-.2, .5, -.85))
STAGGER = dict(READY, hip=(-.03, -.17, -.17), hipR=(-.46, .02, .0), chestR=(-.52, .10, .04), headR=(-.02, .0, .0), footL=((.06, 0, .12), .15, 0), footR=((-.13, 0, -.40), -.85, 0), pole=((-.275, 1.060, -.060), (.16, .18, 1.)))
def grape(t):   # it goes off at .26
    k = keys(t, [(0, READY), (.16, SQUAT, .8), (.26, SQUAT), (.31, BLAST, .5), (.50, STAGGER, 1.2), (.62, STAGGER), (.90, READY)]); j = puff(t, .30, 1., .04); add(k, 'headR', .03 * j, -.16 * j, .05 * j); k['plume'] = (.06 + .55 * puff(t, .36, 1., .09) - .2 * puff(t, .54, 1., .08), 0); return dress(k, back=.42 * puff(t, .40, 1., .11) - .15 * puff(t, .58, 1., .08), wide=.08 * puff(t, .42, 1., .12), hang=.65 * puff(t, .40, 1., .11) - .3 * puff(t, .60, 1., .10))
# W: the hook. She lifts the gun to look along it, and when the iron is in something she hauls on the rope, hand over her own weight
SIGHT = dict(READY, hip=(.01, -.110, .02), hipR=(-.46, .08, 0), chestR=(-.50, .10, .05), headR=(-.06, .10, .12), pole=((-.205, 1.345, .165), (.10, .10, 1.)), edge=(-.12, 1., 0), poleR=(-1., -.35, -.3))
SHOT = dict(SIGHT, hip=(-.01, -.085, -.09), hipR=(-.50, .0, .0), chestR=(-.62, -.14, .07), headR=(-.08, -.04, .06), footL=((.05, .02, .21), .12, -.18), pole=((-.235, 1.360, .020), (.08, .40, .92)))
def haul(z, y, lean): return dict(READY, hip=(.0, -.16 - .05 * lean, -.02 - .16 * lean), hipR=(-.30 + .18 * lean, .08 - .18 * lean, 0), chestR=(-.34 + .62 * lean, .26 - .46 * lean, .02), headR=(-.04 - .10 * lean, .02 + .10 * lean, .0), footL=((.06, 0, .34), .10, 0), footR=((-.12, 0, -.24), -.85, 0), pole=((-.255, 1.075, .060 - .08 * lean), (.14, .05 + .10 * lean, 1.)), plantL=((.02 + .15 * lean, y, z), (-.75, -.25, .60 - .2 * lean), (-.45, -.20, -.85), (1., -.5, -.2)))
OUT, IN = haul(.700, 1.235, 0.), haul(.250, 1.180, 1.)
def hook(t):   # the iron leaves at .34; from .62 on she pulls, twice
    k = keys(t, [(0, held(READY)), (.20, held(SIGHT), .9), (.34, held(SIGHT)), (.385, held(SHOT), .5), (.62, held(OUT)), (.68, held(OUT)), (.90, held(IN), .8), (.97, held(IN)), (1.12, held(OUT)), (1.34, held(IN), .8), (1.42, held(IN)), (1.72, held(READY))]); j = puff(t, .38, 1., .045); add(k, 'headR', .02 * j, -.10 * j, .04 * j); tug = puff(t, .82, 1., .08) + puff(t, 1.25, 1., .08)
    add(k, 'hip', 0, -.02 * tug, 0); k['plume'] = (.06 + .40 * puff(t, .43, 1., .08) + .22 * puff(t, .95, 1., .09) + .22 * puff(t, 1.38, 1., .09), .10 * tug); return dress(k, back=.24 * puff(t, .46, 1., .10) - .10 * tug, hang=.45 * puff(t, .46, 1., .10) + .35 * tug)
# E: one knee down, the butt on the ground beside it, and the mouth up
def mortar(up, y=0., lean=0.): d = nrm(A([.10, np.sin(up), np.cos(up)])); e = nrm(A([0, np.cos(up), -np.sin(up)])); b = A([-.265, .0, .100]); q = b + d * .345 + e * .125 + [0, y, 0]; return dict(pole=(tuple(q), tuple(d)), edge=tuple(e))
KNEEL = pose(hip=(.02, -.455, -.02), hipR=(-.16, .22, .0), chestR=(-.18, .52, .03), headR=(-.02, .02, .0), footL=((.06, 0, .30), .15, 0), footR=((-.07, .06, -.46), -.15, .95), kneeR=(-.25, -.5, 1.), poleL=(1., -.3, .1), poleR=(-1., -.1, -.5), **mortar(1.10))
DUCK = dict(KNEEL, hip=(.03, -.49, -.05), chestR=(-.05, .62, -.04), headR=(.30, .30, .10), **mortar(1.14, -.012))
THUMP = dict(KNEEL, hip=(.01, -.420, -.08), hipR=(-.18, .10, .0), chestR=(-.26, .34, .05), headR=(.02, -.20, .0), **mortar(1.28, .030))
LOOKUP = dict(KNEEL, hip=(.02, -.44, -.03), chestR=(-.16, .42, .03), headR=(-.02, -.18, .0), **mortar(1.12))
def bomb(t):   # it goes off at .40
    k = keys(t, [(0, READY), (.24, KNEEL, 1.1), (.34, DUCK), (.40, DUCK), (.445, THUMP, .5), (.58, LOOKUP), (.74, LOOKUP), (1.06, READY)]); j = puff(t, .44, 1., .04); add(k, 'hip', 0, .018 * j, 0); k['plume'] = (.10 + .36 * puff(t, .48, 1., .08), 0); lo = sst(.10, .26, t) * sst(1.0, .78, t); return dress(k, back=.16 * puff(t, .50, 1., .09) - .22 * puff(t, .18, 1., .09), wide=.10 * puff(t, .22, 1., .10) + .05 * puff(t, .50, 1., .1), hang=.35 * puff(t, .50, 1., .10) - .3 * puff(t, .25, 1., .08), low=.6 * lo)
# R: everything she has. Butt down hard, a bomb off her belt and into the mouth, and away
REACH = dict(KNEEL, hip=(.02, -.43, -.02), chestR=(.16, .36, .05), headR=(.30, .34, .0), plantL=((.300, .760, .100), (.15, -.95, -.10), (-.95, -.10, -.2), (1., .2, -.5)), **mortar(1.24))
LOADS = dict(KNEEL, hip=(.0, -.38, .0), chestR=(-.34, .34, .02), headR=(-.22, .12, .04), plantL=((-.105, 1.215, .395), (-.35, -.85, .15), (-.55, .30, -.75), (1., .2, .2)), **mortar(1.24))
STUFF = dict(LOADS, chestR=(-.34, .42, .02), plantL=((-.115, 1.110, .385), (-.35, -.85, .15), (-.55, .30, -.75), (1., .2, .2)))
GREAT = dict(THUMP, hip=(.03, -.33, -.20), hipR=(-.20, -.10, .0), chestR=(-.30, -.06, .07), headR=(.0, -.38, .0), footL=((.08, .05, .24), .2, -.3), **mortar(1.34, .075))
def barrage(t):   # the first goes off at .80, two more right after it
    k = keys(t, [(0, held(READY)), (.20, held(KNEEL), 1.2), (.34, held(REACH)), (.52, held(LOADS)), (.60, held(STUFF)), (.72, held(DUCK)), (.80, held(DUCK)), (.845, held(GREAT), .5), (1.00, held(LOOKUP)), (1.05, held(THUMP), .5), (1.20, held(LOOKUP)), (1.25, held(THUMP), .5), (1.42, held(LOOKUP)), (1.62, held(LOOKUP)), (1.95, held(READY))]); j = puff(t, .84, 1., .05) + .6 * puff(t, 1.05, 1., .04) + .6 * puff(t, 1.25, 1., .04); lo = sst(.08, .24, t) * sst(1.9, 1.64, t)
    add(k, 'headR', 0, -.06 * j, .05 * puff(t, .84, 1., .05)); k['plume'] = (.10 + .42 * puff(t, .90, 1., .09) + .2 * puff(t, 1.1, 1., .07) + .2 * puff(t, 1.3, 1., .07), 0); return dress(k, back=.34 * puff(t, .92, 1., .11) - .22 * puff(t, .15, 1., .08) + .12 * puff(t, 1.12, 1., .06) + .12 * puff(t, 1.32, 1., .06), wide=.10 * puff(t, .18, 1., .1) + .10 * puff(t, .92, 1., .12), hang=.55 * puff(t, .92, 1., .11) - .35 * puff(t, .22, 1., .08), low=.6 * lo)
def stun(t):   # the cap rings: she holds it with the mailed hand and the gun hangs
    a = t / 1.2 * 2 * pi; s, c = np.sin(a), np.cos(a); k = dict(FREE, hip=(.08 * c, -.13, .05 * s), hipR=(-.10, .06, .08 * c), chestR=(-.06 + .16 * s, .30, .16 * c), headR=(.30 * np.sin(a + .5), .40, .26 * np.cos(a + .5)), footL=((.08, 0, .12), .35, 0), footR=((-.08, 0, -.14), -.50, 0), pole=((-.36 + .05 * c, .94, .13 + .04 * s), (.10 + .10 * c, -.66, .74)), edge=(0, .8, .6), poleR=(-1., -.3, -.4), plantL=((.2, 1.7, .2), (-.62, .62, -.35), (-.70, -.35, -.55), (1., -.3, .5))); R, X = RIG.solve(fit(k)); H = R['Head']; k['plantL'] = (tuple(X['Head'] + H @ A([.235, .150, .075])), tuple(H @ A([-.55, .80, -.15])), tuple(H @ A([-.80, -.50, -.30])), (1., -.3, .5)); k['plume'] = (.15 + .18 * s, .20 * c); return dress(k, sway=.08 * c, hang=.18 * s)
# she goes down on both knees, holds on to the gun as to a post, and slides off it
HIT = dict(FREE, hip=(.0, -.10, -.10), hipR=(-.24, -.10, .03), chestR=(-.10, -.26, .06), headR=(.10, -.34, .10), footL=((.05, 0, .16), .15, 0), footR=((-.09, 0, -.24), -.60, 0), pole=((-.300, 1.090, .120), (.10, .55, .85)))
def post(tilt=0., x=0.): return dict(pole=((-.060 + x, .375, .400), (.05 + tilt, .99, -.06)), edge=(.1, .1, 1.))
HOLDS = ((.105, .935, .345), (-.60, -.10, .75), (-.35, -.75, -.30), (1., -.3, .0)), ((-.175, .925, .330), (.55, -.10, .80), (.35, -.80, -.30), (-1., -.3, .0))
KNEES = dict(HIT, hip=(.0, -.585, .00), hipR=(.0, .12, .0), chestR=(.02, .40, .0), headR=(.05, .50, .06), footL=((-.02, .03, -.48), .1, 1.45), footR=((.02, .03, -.50), -.1, 1.45), plantL=HOLDS[0], plantR=HOLDS[1], **post())
SINK = dict(KNEES, hip=(.0, -.625, -.02), chestR=(.0, .62, -.04), headR=(-.06, .95, .14), **post(.02))
SLIDE = dict(SINK, hip=(.14, -.78, .02), hipR=(.20, .55, -.50), chestR=(.25, .75, -.80), headR=(.30, .85, -1.00), plantL=((.52, .30, .36), (.4, -.5, .7), (-.1, -1., -.1), (1., .4, .2)), plantR=((.02, .60, .46), (.5, -.3, .8), (.2, -.9, -.2), (-.6, .6, .1)), **post(.55, .10))
FLAT = dict(SLIDE, hip=(.20, -.885, .02), hipR=(.30, .95, -1.15), chestR=(.45, .98, -1.30), headR=(.60, .98, -1.45), footL=((.12, -.03, -.52), .35, 1.35), footR=((.20, .05, -.44), .10, 1.30), plantL=((.92, .085, .50), (.72, -.02, .70), (.1, -1., .1), (.6, .5, -.6)), plantR=((.66, .100, .62), (.60, -.10, .80), (.1, -1., 0), (-.3, 1., .1)), pole=((-.060, .115, .560), (.96, .03, .28)), edge=(.1, .55, -.84))
def die(t):
    k = keys(t, [(0, held(READY)), (.12, held(HIT), .6), (.46, held(KNEES), 1.5), (.80, held(SINK)), (1.00, held(SINK)), (1.42, held(SLIDE), 1.8), (1.64, held(FLAT), 1.5), (3, held(FLAT))]); b = t - 1.64; add(k, 'hip', 0, .030 * abs(np.sin(b * 16)) * np.exp(-b * 9) * (b > 0) - .02 * puff(t, .50, 1., .04), 0); k['plume'] = (.1 + .35 * sst(.5, .9, t) * sst(1.6, 1.2, t) + .3 * puff(t, 1.6, 1., .08), -.5 * sst(1.2, 1.7, t)); return dress(k, back=-.2 * puff(t, .36, 1., .09), wide=.22 * puff(t, .50, 1., .12), hang=.4 * puff(t, .52, 1., .09), low=.8 * sst(.3, .5, t))
def clip(f): return lambda t: fit(f(t))
CLIPS = dict(idle=(8.4, 30, clip(idle)), ready=(1.5, 30, clip(ready)), walk=(RUN, 60, clip(walk)), attack=(.78, 60, clip(attack)), ability_q=(.90, 60, clip(grape)), ability_w=(1.72, 60, clip(hook)), ability_e=(1.06, 60, clip(bomb)), ability_r=(1.95, 60, clip(barrage)), stun=(1.2, 30, clip(stun)), die=(1.9, 60, clip(die)))
