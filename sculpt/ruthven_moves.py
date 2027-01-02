"""Ruthven's animations. An officer: upright, his bare left hand behind his back, and his head stays level while the rest of him gives a little, as if the ground were a deck.
He has all the time in the world, so nothing leads up to a blow. He is still, and then it has happened. He fights as Swetnam taught in 1617, the year this was the newest book on it: right foot forward,
the sword arm low and out, the point high and at the other man's face. He parries with that other hand still behind him.
When he falls he goes stiff first. Then he goes over backward like a plank with his arms crossed on his breast, the way he sleeps.
His coat is never posed by hand: it is a piece of stiff cloth that hangs from his hips, swings, drags in the wind he runs into and lies over his legs and the ground (hang). So do the lock, the whistle, the sash and the plume.
Places and directions are in the figure's own space, in metres, with the ground at 0. Only the left hand, L, is given as it lies when he stands straight, and goes with his chest."""
from rig import *
from ruthven import S, own, STRINGS, SKIRT_V, SKIRT_U, coat_at, palm, TIP
from common import joints, kit
import human
MAN = human.Body(S); TALL = 2.21; PACE = 345 / (172 / TALL)   # metres a second he runs: his speed in the game over the size he is drawn at
J = joints(S); UP = J['hips'][1] - .98; K_ = kit(S, own); LA, LG, LP, LW = palm(J, 'L')
def _grips():
    G = {}
    for s, x in (('L', 1), ('R', -1)): a, g, p, W = palm(J, s); G[s] = (W + a * .088 * S['hand'], a, g, p)
    return G
RIG = Rig(dict(bones=K_.bones, grips=_grips())); RJ = RIG.J; ARM = palm(J, 'R')[0]
def body(k):
    "where his hips and his chest are in a pose, and how they are turned"
    R, X = turn(*k['hipR']), J['hips'] + A(k['hip'], float); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return R, X, c, X + R @ (J['spine'] - J['hips']) + mid @ (J['chest'] - J['spine'])
def ypr(v): return tuple(Ro.from_rotvec(v).as_euler('YXZ'))
OFF = np.cos(np.radians(52))   # a fist does not close along its own forearm. Where the sword goes on in line with the arm, as in a thrust, it lies slantwise in the hand, and the hilt hides that
def fit(k):
    "turns a pose given in the figure's space into what rig.py wants. sword: where the right hand holds it, and where it points. claw: how far the fingers of the left are closed, 0 to 1, less than 0 spread"
    k = dict(k); R, H, c, X = body(k); on = lambda v: tuple(c.T @ (A(v, float) - X) + J['chest'] - [0, UP, 0]); p, d = k.pop('sword'); d = nrm(A(d, float)); k['hal'] = (on(p), tuple(c.T @ d), tuple(c.T @ nrm(np.cross(d, [.3, .5, .2])))); gone = k.pop('dropped', None); k['rg'] = k['lg'] = 0.; k['freeR'] = on(p); ax = d
    q, f, pl, el = [A(v, float) for v in k.pop('L')]; k['plantL'] = (X + c @ (q - J['chest']), c @ f, c @ pl, c @ el); w = k.pop('claw', .25); k['FingL'], k['TipL'], k['ThumbL'] = ypr(np.cross(LA, LP) * .95 * w), ypr(np.cross(LA, LP) * 1.15 * max(w, -.1)), ypr(np.cross(LA, LP) * .5 * w - LP * .25 * w)
    for _ in range(3):
        k['axR'] = tuple(c.T @ ax); R_, X_ = RIG.solve(k); f = nrm(X_['Hand.R'] - X_['Forearm.R']); m = f @ d; s = nrm(d - f * m); ax = d if abs(m) < OFF else nrm(f * OFF * np.sign(m) + s * np.sqrt(1 - OFF * OFF))
    h = R_['Hand.R'] @ ARM; u = h - d * (h @ d); k['hal'] = (k['hal'][0], k['hal'][1], tuple(c.T @ nrm(u)))
    if gone: p, d, u = gone; d = nrm(A(d, float)); k['hal'] = (on(p), tuple(c.T @ d), tuple(c.T @ nrm(u - d * (u @ d))))   # out of his hand
    return k
def hand_(a, b, u):
    "the left hand on its way from one place to another. It turns the short way round"
    F = [frame(A(f, float), A(p, float)) for _, f, p, _ in (a, b)]; M = F[0] @ Ro.from_rotvec(Ro.from_matrix(F[0].T @ F[1]).as_rotvec() * u).as_matrix(); return (lerp(a[0], b[0], u), tuple(M[:, 0]), tuple(M[:, 2]), lerp(a[3], b[3], u))
def keys(t, ks):
    for (t0, a, *_), (t1, b, *e) in zip(ks, ks[1:]):
        if t <= t1: u = np.clip((t - t0) / (t1 - t0), 0, 1); u = u * u * (3 - 2 * u) if not e else u ** e[0]; return dict(lerp({n: v for n, v in a.items() if n != 'L'}, {n: v for n, v in b.items() if n != 'L'}, u), L=hand_(a['L'], b['L'], u))
    return dict(ks[-1][1])
def feet(l, r): return dict(footL=l, footR=r)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def sw(k, at=(0, 0, 0), to=(0, 0, 0)): p, d = k['sword']; k['sword'] = (tuple(A(p, float) + at), tuple(nrm(A(d, float)) + to))

# ---------------------------------------------------------------- poses
BACK = ((.045, 1.250, -.268), (-1., -.10, .05), (.05, .12, -1.), (1., -.45, -.75))   # the left hand in the small of his back
CLAW = ((.330, 1.500, .330), (.10, .90, .55), (-.25, -.20, .95), (.9, -.9, -.1))   # or up beside his breast, spread, as others hold a dagger
STAND = dict(sword=((-.315, 1.128, .270), (.0, -1., .03)), L=BACK, claw=.35, hip=(.022, -.012, 0), hipR=(-.10, -.02, .03), chestR=(.02, -.06, -.02), headR=(.10, .02, -.02), poleR=(-.9, -.2, -.7), **feet(((.02, 0, -.05), .42, 0), ((-.05, 0, .10), -.20, 0)))
READY = dict(sword=((-.230, 1.270, .430), (.16, .30, 1.)), L=BACK, claw=.35, hip=(.0, -.080, -.02), hipR=(.42, .03, 0), chestR=(.50, -.02, 0), headR=(.02, .06, 0), poleR=(-.9, -.9, -.2), **feet(((.02, 0, -.24), .95, 0), ((.05, 0, .26), .05, 0)))
CARRY = dict(READY)
THRUST = dict(sword=((-.075, 1.450, 1.080), (.030, -.02, 1.)), L=((.560, 1.330, -.300), (.55, -.15, -.85), (.1, -1., .1), (.6, .2, -1.)), claw=.05, hip=(-.01, -.260, .220), hipR=(.62, .10, 0), chestR=(.95, .14, .04), headR=(.02, .06, .02), poleR=(-.8, -1., 0), **feet(((.02, .0, -.34), 1.05, .10), ((.06, 0, .72), .0, 0)))
COIL = dict(READY, sword=((-.300, 1.330, .200), (.16, .12, 1.)), hip=(.01, -.130, -.070), hipR=(.50, .02, 0), chestR=(.42, .03, -.02), headR=(.0, .10, 0))

def sway(t, T): w = 2 * pi * t / T; return np.sin(w), np.cos(w)
def idle(t):   # the deck goes up and down under him. Once he turns his head to where somebody bleeds, and breathes in
    T = 7.2; s, c = sway(t, T / 2); b = np.sin(2 * pi * t / 2.4); k = dict(STAND); look = go(t, (1.1, .50, .62), (3.9, .9, -.62)); smell = go(t, (1.75, .55, 1.), (3.1, .7, -1.)); add(k, 'hip', .016 * s, -.004 * abs(s), .004 * c); add(k, 'hipR', 0, 0, .028 * s); add(k, 'chestR', .20 * look, -.014 * b - .06 * smell, -.020 * s); add(k, 'headR', look, .008 * b - .16 * smell, .10 * smell)
    sw(k, (0, 0, 0), (.010 * s, 0, .006 * c)); q, f, p, e = k['L']; k['claw'] = .35 + .25 * puff(t, 5.4, 1., .10) + .25 * puff(t, 5.75, 1., .10) + .3 * smell; return k
def ready(t): T = 1.8; s, c = sway(t, T); s2 = np.sin(4 * pi * t / T); k = dict(READY); add(k, 'hip', .006 * c, -.010 + .010 * c, .018 * s); add(k, 'chestR', .03 * s, .010 * c, 0); sw(k, (.004 * s, .012 * np.cos(2 * pi * t / T - .5), .020 * s), (.030 * np.cos(4 * pi * t / T), .030 * s2, 0)); return k
RUN = MAN.time('run', PACE)
def walk(t):   # the legs run. The rest of him glides
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; k = MAN.legs(p, wide=1.05, ahead=.03, lift=.80, low=.05); h = k['hip']; k['hip'] = (0, -.065 + .45 * (h[1] + .06), 0); r = k['hipR']; k['hipR'] = (1.1 * r[0], .5 * r[1] + .06, .8 * r[2]); c = p['chestR']; k['chestR'] = (.10 + .45 * c[0], .150 + .3 * (c[1] - .2), .4 * c[2]); k['headR'] = (.0, .05, 0); k['L'] = BACK; k['claw'] = .35
    _, _, ch, X = body(k); s = np.sin(ph + .6); at = X + ch @ (A([-.400, 1.180 + .012 * np.cos(2 * ph), .020 - .030 * s]) - J['chest']); k.update(sword=(tuple(at), (-.30, -.20 + .03 * np.sin(2 * ph), 1.)), poleR=(-.9, .1, -.9)); return k
HIT = .18
def attack(t):   # the point is there at HIT
    k = keys(t, [(0, READY), (.085, COIL, .8), (HIT, dict(THRUST, sword=((-.085, 1.510, 1.000), (.030, -.02, 1.)), hip=(-.01, -.190, .150), footR=((.06, 0, .55), .0, 0)), 2.2), (HIT + .07, dict(THRUST, sword=((-.085, 1.500, 1.020), (.030, -.03, 1.)), hip=(-.01, -.200, .165), footR=((.06, 0, .55), .0, 0))), (.62, READY)]); lift = puff(t, .14, .07, .035) + puff(t, .42, .05, .07); (a, b, c), y, p = k['footR']; k['footR'] = ((a, b + lift, c), y, p - lift * 2.5); return k
FLY = dict(THRUST, sword=((-.070, 1.420, 1.240), (.03, -.01, 1.)), L=((.520, 1.420, -.420), (.45, .15, -.95), (.1, -1., .1), (.6, .3, -1.)), hip=(0, -.240, .240), hipR=(.66, .26, 0), chestR=(1.00, .36, .04), headR=(.02, .02, .02), claw=-.2, **feet(((.02, .16, -.62), 1.0, .85), ((.05, .13, .66), .0, -.35)))
def lunge(t):   # he leaves the ground at .10
    k = keys(t, [(0, READY), (.085, dict(COIL, hip=(.01, -.190, -.110)), .8), (.165, FLY, .7), (.33, FLY), (.42, dict(THRUST, hip=(-.01, -.320, .230)), .7), (.54, THRUST), (.85, READY)]); return k
# the parry: the blade upright before him, and nobody has seen it move there
GUARD = dict(sword=((-.110, 1.330, .400), (.10, 1., .05)), L=BACK, claw=.45, hip=(0, -.030, -.02), hipR=(.10, .0, 0), chestR=(.16, -.05, 0), headR=(.0, .03, 0), poleR=(-.9, -.9, -.1), **feet(((.0, 0, -.10), .62, 0), ((-.01, 0, .12), -.06, 0)))
def guard(t): T = 1.6; s, c = sway(t, T); k = dict(GUARD); add(k, 'hip', .005 * s, .004 * c, 0); add(k, 'chestR', 0, .008 * c, 0); sw(k, (0, .005 * s, 0), (.012 * s, 0, .010 * c)); return k
TURNED = dict(GUARD, sword=((-.200, 1.400, .430), (-.55, .75, .45)), hipR=(.0, .0, 0), chestR=(-.10, -.04, .03))
def riposte(t):   # a turn of the wrist, and the point is where the other man was open
    k = keys(t, [(0, GUARD), (.045, TURNED, .6), (.120, dict(THRUST, sword=((-.080, 1.490, 1.045), (.030, .0, 1.)), hip=(-.01, -.215, .190), footR=((.06, 0, .62), .0, 0)), 1.6), (.22, dict(THRUST, sword=((-.080, 1.482, 1.060), (.030, -.01, 1.)), hip=(-.01, -.222, .200), footR=((.06, 0, .62), .0, 0))), (.56, READY)]); lift = puff(t, .085, .07, .03) + puff(t, .40, .05, .06); (a, b, c), y, p = k['footR']; k['footR'] = ((a, b + lift, c), y, p - lift * 2.5); return k
def lift_(t):   # nobody came. He lets the point fall, almost bored
    k = keys(t, [(0, GUARD), (.16, dict(GUARD, sword=((-.300, 1.320, .330), (-.75, .25, .70)), chestR=(.02, -.05, .02), headR=(.0, .0, .06)), .8), (.42, READY)]); return k
# the glove: out of his sash and into their face, from the back of the hand
TUCK = dict(READY, sword=((-.380, 1.150, .180), (-.35, -.35, 1.)), L=((.085, 1.290, .300), (-.55, -.55, -.35), (.1, -.1, -1.), (1., -.2, -.1)), claw=.7, hip=(.0, -.045, -.01), hipR=(.10, .02, 0), chestR=(-.06, .05, 0), headR=(.0, .12, 0), poleR=(-.9, .0, -.9), **feet(((.02, 0, -.14), .60, 0), ((.0, 0, .14), -.10, 0)))
CROSS = dict(TUCK, L=((-.060, 1.600, .330), (-.85, .45, .10), (.2, .2, -1.), (.7, -.7, .6)), claw=.9, hipR=(-.12, .0, 0), chestR=(-.44, -.02, .03), headR=(.06, .04, 0))
FLUNG = dict(TUCK, L=((.380, 1.580, .560), (.55, .10, .85), (-.5, -.75, .5), (1., -.5, -.2)), claw=-.2, hip=(.0, -.060, .05), hipR=(.16, .05, 0), chestR=(.30, .08, -.03), headR=(.0, .0, .02), **feet(((.02, 0, -.16), .60, 0), ((.0, 0, .24), -.10, 0)))
SALUTE = dict(GUARD, sword=((-.060, 1.600, .290), (.02, 1., .05)), hip=(0, .0, -.01), chestR=(.10, -.06, 0), headR=(.0, .10, 0))
def glove(t):   # it leaves his hand at .22. Then the salute that is due before a duel
    return keys(t, [(0, READY), (.07, TUCK, .7), (.145, CROSS), (.22, FLUNG, 1.5), (.29, dict(FLUNG, chestR=(.36, .09, -.03))), (.45, SALUTE, .9), (.54, SALUTE), (.66, dict(SALUTE, sword=((-.420, 1.250, .300), (-.80, -.35, .80)), headR=(.0, .22, 0), chestR=(.0, .06, 0))), (.84, READY)])
# a fair exchange: the hand goes out as if it had somebody by the throat, and what it takes goes to his own heart
REACH = dict(GUARD, sword=((-.420, 1.180, -.040), (-.60, -.45, .60)), L=((.110, 1.640, .560), (-.05, .28, 1.), (-.12, -1., .28), (.9, -.7, -.3)), claw=.20, hip=(.0, -.050, .09), hipR=(-.20, .06, 0), chestR=(-.46, .08, .0), headR=(.0, -.02, .0), poleR=(-.9, .3, -.8), **feet(((.02, 0, .22), .10, 0), ((-.05, 0, -.20), -.75, 0)))
GRASP = dict(REACH, L=((.100, 1.690, .540), (-.05, .55, .85), (-.10, -.85, .55), (.9, -.7, -.3)), claw=.55, hip=(.0, -.015, .10), headR=(.0, -.10, .03))
DRINK = dict(REACH, L=((.215, 1.530, .285), (-.85, .25, .15), (-.1, .1, -1.), (1., -.5, .1)), claw=.95, hip=(.0, .030, .0), hipR=(-.10, -.06, 0), chestR=(-.12, -.28, 0), headR=(.0, -.52, .06), sword=((-.560, 1.250, .080), (-.95, -.30, .35)), **feet(((.02, .035, .12), .20, .35), ((-.05, .035, -.14), -.60, .35)))
def exchange(t):   # it is done at .45
    k = keys(t, [(0, READY), (.15, REACH, .7), (.30, GRASP), (.43, GRASP), (.58, DRINK, .8), (.80, dict(DRINK, chestR=(-.10, -.31, 0), headR=(.0, -.56, .06))), (1.10, READY)]); sh = np.sin(t * 95) * sst(.20, .34, np.float64(t)) * sst(.50, .44, np.float64(t)); q, f, p, e = k['L']; k['L'] = (tuple(A(q) + [.004 * sh, .003 * sh, 0]), f, p, e); return k
def stun(t):   # a man who has been at sea for twenty years, and now the land moves
    T = 1.3; a = 2 * pi * t / T; s, c = np.sin(a), np.cos(a); k = dict(READY, sword=((-.440 + .03 * c, 1.170 + .02 * s, .200), (-.45, -.55 + .10 * s, .85)), L=((.300 + .02 * s, 1.690, .215), (-.55, .75, -.05), (-.6, -.1, -.8), (1., -.3, .3)), claw=.55, hip=(.07 * c, -.100, .045 * s), hipR=(-.05, .05, .07 * c), chestR=(-.05 + .16 * s, .20 + .05 * c, .15 * c), headR=(.30 * np.sin(a + .5), .34, .24 * np.cos(a + .5)), poleR=(-.9, .1, -.9), **feet(((.03, 0, -.10), .45, 0), ((-.05, 0, .13), -.30, 0))); return k
STRUCK = dict(READY, sword=((-.470, 1.300, .240), (-.60, .30, .80)), L=((.480, 1.600, .260), (.45, .75, .35), (-.4, -.3, .9), (1., -.6, -.2)), claw=-.2, hip=(0, -.030, -.05), hipR=(.10, -.06, 0), chestR=(.14, -.24, .05), headR=(.05, -.30, .05), **feet(((.02, 0, -.10), .45, 0), ((-.02, 0, .10), -.25, 0)))
LAID = ((-.085, 1.560, .245), (-.80, .58, -.05), (.05, -.05, -1.), (.9, -.8, .5))   # the hand on the other shoulder
STIFF = dict(STRUCK, sword=((.085, 1.530, .262), (-.45, .85, .1)), L=LAID, claw=.10, hip=(0, .004, 0), hipR=(0, 0, 0), chestR=(0, 0, 0), headR=(0, 0, 0), poleR=(-.9, -.8, .5), **feet(((-.05, 0, .0), .16, 0), ((.05, 0, .0), -.16, 0)))
def die(t):
    k = keys(t, [(0, READY), (.09, STRUCK, .6), (.16, STRUCK), (.34, STIFF, .9), (3, STIFF)]); u = np.clip((t - .40) / .52, 0, 1); b = t - .92; f = (pi / 2) * (u ** 2.3) - (b > 0) * .055 * abs(np.sin(b * 17)) * np.exp(-max(b, 0) * 9); c, s = np.cos(f), np.sin(f)
    if t > .34:
        z0 = .60 * np.clip(f / (pi / 2), 0, 1) ** 1.5; h = J['hips'][1] - .03; k['hip'] = (0, .03 + h * c + .165 * s - J['hips'][1], z0 - h * s + .03 * s); T = turn(0, -f, 0)
        for n in ('hipR', 'chestR', 'headR'): k[n] = (0, -f, 0)
        for n, x in (('footL', 1), ('footR', -1)): (a, _, _), y, _ = k[n]; an = J['ankle'] * [x, 1, 1]; q = T @ A([0, an[1], an[2]]); k[n] = ((a, max(.0, q[1] + .03 * s + .005) - an[1] + .02 * s, z0 + q[2] - an[2]), y * (1 + .9 * s), -f + .25 * s)
        H = J['hips'] + A(k['hip']); p, d = k['sword']; k['sword'] = (tuple(H + T @ (A(p) - J['hips'])), tuple(T @ A(d, float))); k['poleR'] = (-.9, -.8, .5); k['Hat'] = (0, .42 * sst(.7, 1.5, np.float64(f)), 0)
    if t > .14:
        k['dropped'] = (*STRUCK['sword'], RIG.solve(fit(STRUCK))[0]['Weapon'][:, 0]); v = np.clip((t - .14) / .42, 0, 1); w = t - .56; k['loose'] = dict(Weapon=(A([-.72, .050 + .05 * abs(np.sin(max(w, 0) * 20)) * np.exp(-max(w, 0) * 9), -.10]), turn(-.55) @ turn(0, pi / 2, 0) @ turn(pi / 2, 0, 0), v ** 1.5, A([0, .35, 0.])))
    return k

# ---------------------------------------------------------------- what hangs on him
PIN = A([[coat_at(*u, v) for u in SKIRT_U] for v in SKIRT_V]); NC = len(SKIRT_U)   # four rows of six points
_m = lambda p, x: p * A([x, 1, 1])
SOLID = [e for s, x in (('L', 1), ('R', -1)) for e in (('Thigh.' + s, _m(J['thigh'], x) + [0, .03, 0], _m(J['knee'], x), .112, .104), ('Shin.' + s, _m(J['knee'], x) + [0, .07, 0], _m(J['ankle'], x) + [0, .25, 0], .116, .088), ('Shin.' + s, _m(J['ankle'], x) + [0, .25, 0], _m(J['ankle'], x), .085, .066), ('Foot.' + s, _m(J['ankle'], x) - [0, .03, .05], _m(J['ankle'], x) + [0, -.05, .12], .070, .055))]
SIDE = (((0, 1), (1, 2)), ((3, 4), (4, 5)))
def _links():
    "pairs of points, how far apart they are at rest, and how much nearer they may come. In groups in which no point comes twice"
    i = lambda r, c: r * NC + c; L = [(i(r, c), i(r + 1, c), 1.) for r in range(3) for c in range(NC)] + [(i(r, a), i(r, b), .62) for r in range(1, 4) for g in SIDE for a, b in g] + [(i(r, a), i(r + 1, b), .70) for r in range(3) for g in SIDE for p, q in g for a, b in ((p, q), (q, p))] + [(i(r, c), i(r + 2, c), .90) for r in range(2) for c in range(NC)]; G = []
    for l in L:
        for g in G:
            if g[0][2] == l[2] and not any(set(l[:2]) & set(m[:2]) for m in g): g.append(l); break
        else: G.append([l])
    Q = PIN.reshape(-1, 3); return [(A([g[0] for g in q]), A([g[1] for g in q]), A([np.linalg.norm(Q[g[0]] - Q[g[1]]) for g in q]), A([g[2] for g in q])) for q in G]
LINKS = _links(); FREE = (np.arange(4 * NC) >= NC) * 1.
def _spots():
    "places all over the cloth, each between four of the points; how thick it is there with its folds; and which way is out"
    W, T, O = [], [], []
    for r in np.linspace(.3, 3, 11):
        for g in SIDE:
            for a, b in g:
                for e in np.linspace(0, 1, 4 if b != g[0][1] else 3): i = min(int(r), 2); f = r - i; w = np.zeros(4 * NC); w[i * NC + a] += (1 - f) * (1 - e); w[i * NC + b] += (1 - f) * e; w[(i + 1) * NC + a] += f * (1 - e); w[(i + 1) * NC + b] += f * e; W.append(w); T.append(.016 + .010 * r); q = w @ PIN.reshape(-1, 3); O.append(nrm(q * [1, 0, 1]))
    return A(W), A(T), A(O)
SPOT, THICK, OUT = _spots()
def _frame(d, x): y = -d / np.linalg.norm(d, axis=-1, keepdims=True); x = x - y * (x * y).sum(-1, keepdims=True); x = x / np.linalg.norm(x, axis=-1, keepdims=True); return np.stack([x, y, np.cross(x, y)], -1)
def _strings(P): a = np.stack([P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], P[:, 2] - P[:, 1], P[:, 4] - P[:, 3], P[:, 5] - P[:, 3], P[:, 5] - P[:, 4]], 1); return _frame(P[1:] - P[:-1], a[1:] + a[:-1])
REST0 = _strings(PIN)
# the small things: the bone, its parent, from there to its end, how strongly it is held in its place, whether it is heavy, and how soon it comes to rest
SWING = [('Sash', 'Hips', A([.0, -.27, .03]), 14., 1., 3.5), ('Whistle', 'Chest', A([0, -.085, .004]), 5., 1., 2.5), ('Lock', 'Chest', A([-.012, -.205, .050]), 40., 1., 4.), ('Feather', 'Hat', A([-.16, .03, -.24]), 210., 0., 5.)]
def hang(clip, T, loop=False, head=0., air=.0, settle=0., stiff=1., fps=60):
    "lets everything hang, drag and fall through a whole clip. head: metres a second he runs. air: how much the wind stirs it. settle: from when on it comes to rest before the clip ends. stiff: how well the coat keeps its cut. Gives the turns of its bones at a moment"
    n = max(8, int(round(T * fps))); ts = np.linspace(0, T, n + 1); pose = [RIG.solve(clip(t)) for t in ts]; sub = 5; dt = T / n / sub
    top = A([[X['Hips'] + R['Hips'] @ (p - RJ['Hips']) for p in PIN[0]] for R, X in pose]); E0, E1 = [A([[X[b] + R[b] @ (A(e[k], float) - RJ[b]) for b, *e in SOLID] for R, X in pose]) for k in (0, 1)]; r0, r1 = [A([e[k] for e in SOLID]) for k in (3, 4)]
    cut = A([[X['Hips'] + R['Hips'] @ (p - RJ['Hips']) for p in PIN.reshape(-1, 3)] for R, X in pose]); out = A([OUT @ R['Hips'].T for R, X in pose]); hold = np.repeat([0, .012, .0042, .0022], NC) * stiff; P = cut[0].copy(); V = 0 * P; laps = []
    piv = A([[X[b] for b, *_ in SWING] for R, X in pose]); own_ = A([[X[b] + R[p] @ v for b, p, v, *_ in SWING] for R, X in pose]); lens = A([np.linalg.norm(v) for _, _, v, *_ in SWING]); ks, hv, dm = [A([e[i] for e in SWING]) for i in (3, 4, 5)]; fw = A([[R[p][:, 2] for b, p, *_ in SWING] for R, X in pose]); zr = A([v[2] for _, _, v, *_ in SWING]); q = own_[0].copy(); qv = 0 * q
    def step(s, t, drag, calm=0.):
        nonlocal P, V, q, qv
        i = min(int(s), n - 1); f = s - i; at = lambda a: a[i] * (1 - f) + a[i + 1] * f; w = 2 * pi * t / T; row = np.repeat(np.arange(4), NC); col = np.tile(np.arange(NC), 4); ou = at(out)
        k = max(1, round(T / 2.1)) if loop else T / 2.1; g1 = air * (np.sin(k * w - row * .8 + col * .5) + .5 * np.sin(2 * k * w - row * 1.3 - col)); gust = np.stack([.45 * g1, .0 * g1, -.35 * air + .7 * g1], 1); wind = A([.3 * air * np.sin(k * w), 0, -.3 * air + .6 * air * np.sin(k * w + 1)])
        if callable(head): gust = gust + A([0, .12, -1.]) * head(t)
        elif head: gust = np.stack([.45 * np.sin(w - row * .9) + .20 * np.sin(3 * w - row + col), .40 + .45 * np.sin(2 * w - row * 1.15 + col * .5), -head * (1 + .16 * np.sin(2 * w - row * 1.2 + .8) + .12 * np.sin(3 * w + col * 1.7 - row))], 1); wind = A([.5 * np.sin(w), .5 * np.sin(2 * w), -head * .8])
        V = V + (A([0, -9.8, 0]) + drag * (gust - V)) * dt * FREE[:, None]; V *= np.exp(-calm * dt); Q = P + V * dt * FREE[:, None]; Q += (at(cut) - Q) * hold[:, None]; Q[:NC] = at(top); a, b = at(E0), at(E1); ab = b - a; L2 = (ab * ab).sum(1)
        for it in range(5):
            for p, r, l, lo in LINKS:
                d = Q[r] - Q[p]; m = np.linalg.norm(d, axis=1) + 1e-9; e = np.where(m > l, m - l, np.minimum(m - l * lo, 0)) / m * (1. if lo[0] == 1. else .7); wp, wq = FREE[p], FREE[r]; g = d * (e / np.maximum(wp + wq, 1))[:, None]; Q[p] += g * wp[:, None]; Q[r] -= g * wq[:, None]
            S_ = SPOT @ Q; d = S_[:, None] - a; u = np.clip((d * ab).sum(2) / L2, 0, 1); o = d - u[..., None] * ab; fwd = np.minimum(np.einsum('sbk,sk->sb', o, ou), 0); m = np.linalg.norm(o, axis=2) + 1e-9; deep = r0 + (r1 - r0) * u + THICK[:, None] - m; nn = o / m[..., None]
            nn = np.where((fwd < -.02)[..., None], nrm_(o - 1.6 * fwd[..., None] * ou[:, None]), nn); j = deep.argmax(1); k_ = np.arange(len(j)); push = nn[k_, j] * np.maximum(deep[k_, j], 0)[:, None]; gy = np.maximum(.020 - S_[:, 1], 0); push[:, 1] += gy
            ww = SPOT * (np.abs(push).sum(1) > 0)[:, None]; Q += ((ww / np.maximum((ww * ww).sum(1, keepdims=True), .2)).T @ push) / np.maximum(ww.sum(0), 1.)[:, None] * FREE[:, None]
        Vn = (Q - P) / dt; sp = np.linalg.norm(Vn, axis=1, keepdims=True); V = Vn * np.minimum(1, 9. / np.maximum(sp, 1e-9)); P = Q
        c, h = at(piv), at(own_); z = at(fw); qv = qv + (A([0, -9.8, 0]) * hv[:, None] + ks[:, None] * (h - q) + dm[:, None] * (wind - qv)) * dt; qv *= np.exp(-calm * dt); nq = q + qv * dt; d = nq - c; d = d * (lens / (np.linalg.norm(d, axis=1) + 1e-9))[:, None]; dz = (d * z).sum(1); d = d + z * (np.maximum(zr - .004 - dz, 0) * hv)[:, None]   # never into his body
        for _ in range(2):   # the sash lies over his thighs
            e = c[0] + d[0] * .75; o = e - a; u = np.clip((o * ab).sum(1) / L2, 0, 1); o = o - u[:, None] * ab; m = np.linalg.norm(o, axis=1) + 1e-9; dp = r0 + (r1 - r0) * u + .022 - m; j = dp.argmax()
            if dp[j] > 0: d[0] += o[j] / m[j] * dp[j] / .75
        d = d * (lens / (np.linalg.norm(d, axis=1) + 1e-9))[:, None]; nq = c + d; qv = np.clip((nq - q) / dt, -9, 9); q = nq
    drag = 2.5 if head else 2.0
    for i in range(int(1.6 / dt) if not loop else int(.8 / dt)): step(0, 0, drag, 2.)   # hangs still first
    for lap in range(max(2, int(np.ceil(2.4 / T)) + 1) if loop else 1):
        rec = [(P.copy(), q.copy())]
        for i in range(n * sub): step((i + 1) / sub, (i + 1) * dt, drag, .6); (i + 1) % sub == 0 and rec.append((P.copy(), q.copy()))
        laps.append(rec)
    M, N = A([a for a, _ in laps[-1]]), A([b for _, b in laps[-1]])
    if loop: g = sst(.0, 1., np.linspace(0, 1, n + 1))[:, None, None]; M = M + (M[:1] - M[-1:]) * g; N = N + (N[:1] - N[-1:]) * g   # the end of a lap joins its beginning
    if settle:
        for i in range(int(1.2 / dt)): step(n, T, drag, 4.)
        g = sst(settle, T, ts)[:, None, None]; M = M + (P - M) * g; N = N + (q - N) * g
    res = {}
    for (R, X), P_, q_ in zip(pose, M, N):
        F = _strings(P_.reshape(4, NC, 3))
        for c, nm in enumerate(STRINGS):
            up = R['Hips']
            for i in range(3): w_ = F[i, c] @ REST0[i, c].T; res.setdefault('Coat%s%d' % (nm, i + 1), []).append(Ro.from_matrix(up.T @ w_)); up = w_
        for (b, p, v, *_), e in zip(SWING, q_): x, y = nrm(v), nrm(R[p].T @ (e - X[b])); ax = np.cross(x, y); sn = np.linalg.norm(ax); res.setdefault(b, []).append(Ro.from_rotvec(ax / max(sn, 1e-9) * np.arctan2(sn, x @ y)))
    res = {b: np.unwrap(A([r.as_euler('YXZ') for r in e]), axis=0) for b, e in res.items()}; return lambda t: {b: tuple(np.interp(t, ts, e[:, c]) for c in range(3)) for b, e in res.items()}
def nrm_(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def worn(pose, T, **k):
    "a clip with everything that hangs on him"
    memo = []; clip = lambda t: fit(pose(t))
    def f(t):
        if not memo: memo.append(hang(clip, T, **k))
        return dict(clip(t), **memo[0](t))
    return f
CLIPS = dict(idle=(7.2, 30, worn(idle, 7.2, loop=True, air=.9)), ready=(1.8, 30, worn(ready, 1.8, loop=True, air=.7)), walk=(RUN, 60, worn(walk, RUN, loop=True, head=PACE, stiff=.45)), attack=(.62, 60, worn(attack, .62)), ability_q=(.85, 60, worn(lunge, .85, stiff=.6, head=lambda t: 15. * sst(.09, .14, np.float64(t)) * sst(.40, .33, np.float64(t)))), guard=(1.6, 30, worn(guard, 1.6, loop=True, air=.7)), riposte=(.56, 60, worn(riposte, .56)), lift=(.42, 60, worn(lift_, .42)),
    ability_e=(.84, 60, worn(glove, .84)), ability_r=(1.10, 60, worn(exchange, 1.10, air=1.5)), stun=(1.3, 30, worn(stun, 1.3, loop=True)), die=(1.4, 60, worn(die, 1.4, settle=1.0, stiff=.5)))
