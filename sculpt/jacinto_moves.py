"""Jacinto's animations. He carries himself as Cromwell does in the film: stiff-backed, chest out, chin down, looking at people from under his brows, still for a long time and then sudden.
He has no doubts, so he never fidgets and never hurries. At rest one pistol hangs by his thigh and the other points at heaven, and with it he makes the sign of the cross.
He comes on upright, with a real man's legs under him (human.py), his head level and his eyes on the one he wants, the cloak standing out behind.
He shoots like a judge: the arm goes out straight, all the way, and comes back to its place. `attack` is his right hand and `attack_left` his left, so that the two can take turns.
He dies as friars lie down before the altar: on his knees first, then on his face with his arms stretched out, so that he makes a cross.
Places and directions here are in the figure's own space, in metres, with the ground at 0. What hangs on him (sleeves, scapular and skirts; the beads and the book go with the skirt) is worked out from the pose in wear()."""
from rig import *
from jacinto import S, own, hold, gunframe, BUTT
from common import joints, kit
import human
MAN = human.Body(S); TALL = 2.05; PACE = 330 / (152 / TALL)   # metres a second he walks: his speed in the game over the size he is drawn at
J = joints(S); UP = J['hips'][1] - .98; RIG = Rig(dict(bones=kit(S, own).bones, grips={s: hold(J, s) for s in 'LR'})); REST = {s: gunframe(J, s)[1] for s in 'LR'}
FORE = {s: nrm((J['wrist'] - J['elbow']) * A([x, 1, 1])) for s, x in (('L', 1), ('R', -1))}; DROP = {s: nrm(A([0, -1., 0]) + FORE[s] * FORE[s][1]) for s in 'LR'}   # along the forearm, and where the wide sleeve hangs from it
def chest(k):
    "where his chest is in a pose, and how it is turned"
    R = turn(*k['hipR']); c = turn(*k['chestR']); mid = Ro.from_matrix(np.stack([R, c])).mean().as_matrix(); return J['hips'] + A(k['hip'], float) + R @ (J['spine'] - J['hips']) + mid @ (J['chest'] - J['spine']), c
def ypr(m): return tuple(Ro.from_matrix(m).as_euler('YXZ'))
def fit(k):
    "turns a pose given in the figure's space into what rig.py wants. gunL, gunR: where the fist is, where the barrel points, and where the top of the barrel faces"
    k = dict(k); X, c = chest(k); k['hal'], k['rg'] = ((0, 1, 0), (0, 1, 0), (1, 0, 0)), 0.; want = {}
    for s in 'LR':
        p, b, u = [A(v, float) for v in k.pop('gun' + s)]; b = nrm(b); u = nrm(u - b * (u @ b)); want[s] = np.stack([b, u, np.cross(b, u) * (-1 if s == 'L' else 1)], 1); k['free' + s] = tuple(c.T @ (p - X) + J['chest'] - [0, UP, 0]); k['ax' + s] = tuple(c.T @ (b * np.cos(BUTT) + u * np.sin(BUTT)))
    R, X = RIG.solve(k); return wear(k, R, X, want)
def wear(k, R, X, want):
    back, sway, lag = k.pop('back', 0.), k.pop('sway', 0.), k.pop('lag', 0.)
    for s, x in (('L', 1), ('R', -1)):
        v = Ro.from_matrix(R['Hand.' + s].T @ want[s] @ REST[s].T).as_rotvec(); k['Pistol' + s] = ypr(Ro.from_rotvec(v * min(1, .60 / max(np.linalg.norm(v), 1e-6))).as_matrix())   # the pistol points where it should, as far as the fist allows
        f = R['Forearm.' + s] @ FORE[s]; d = R['Forearm.' + s] @ DROP[s]; w = A([0, -1., 0]) + A([0, 0, -1.]) * lag; w = w - f * (w @ f); n = np.linalg.norm(w); w = w / max(n, 1e-6); a = np.arctan2(f @ np.cross(d, w), d @ w) * min(1, 1.6 * n); k['Sleeve' + s] = ypr(Ro.from_rotvec(FORE[s] * np.clip(a, -1.5, 1.5)).as_matrix())
    h = R['Hips'].T; fw = {s: (lambda v: np.arctan2(v[2], -v[1]))(h @ (X['Shin.' + s] - X['Thigh.' + s])) for s in 'LR'}; up = max(fw['L'], fw['R'], 0); rear = max(-fw['L'], -fw['R'], 0); lean = k['hipR'][1]   # how far each thigh is forward
    def put(n, y, p, r): a = k.get(n, (0, 0, 0)); k[n] = (a[0] + y, a[1] + p, a[2] + r)
    flat = sst(.5, 1.2, np.float64(lean)); low = np.clip((-k['hip'][1] - .15) / .4, 0, 1) * (1 - flat); put('Scap', 0, (-.66 * up - .5 * lean * (up < .3)) * (1 - flat) + .26 * flat, .10 * np.clip(fw['R'] - fw['L'], -1, 1) * (1 - flat) + sway * .4); put('ScapTip', 0, .54 * up + .30 * back, sway * .5); put('SkirtB', 0, .45 * rear + .35 * back - .7 * flat * max(min(fw['L'], fw['R']), 0), sway * .4)
    for s, x in (('L', 1), ('R', -1)): put('Skirt' + s, 0, -(.42 + .58 * flat) * max(fw[s], 0) + .5 * max(-fw[s], 0) + .2 * back, (.04 + .16 * max(fw[s], 0) - .06 * flat) * x + sway * .3)
    b = k['chestR'][1]; lie = np.clip(b, 0, .4) * sst(1.2, .5, np.float64(b)); put('Cloak', -.3 * sway, .5 * back - .55 * lie + max(-b, 0) + .09 * sst(.9, 1.5, np.float64(b)), .5 * sway); over = sst(.9, 1.5, np.float64(b)); put('CloakMid', 0, .52 * back - .30 * lie + .25 * low - .15 * over, .5 * sway); put('CloakTip', 0, .35 * back + .9 * low - .20 * over, .6 * sway); return k

# ---------------------------------------------------------------- poses
def pose(**k): return dict(dict(hip=(0, 0, 0), hipR=(0, 0, 0), chestR=(0, 0, 0), headR=(0, 0, 0), poleL=(.9, -.6, -.5), poleR=(-.9, -.6, -.5), back=.10), **k)
LOWL = ((.435, .945, .170), (.05, -.80, .60), (0, .6, .8))                    # the left pistol, hanging by his thigh
HIGHR = ((-.390, 1.400, .300), (-.10, 1., -.02), (.12, 0, -1.))              # the right one, held up beside his shoulder
STAND = pose(hip=(-.030, -.012, 0), hipR=(-.10, -.02, -.04), chestR=(-.06, -.07, .03), headR=(.05, .13, 0), footL=((.05, 0, .11), .38, 0), footR=((-.04, 0, -.06), -.34, 0), gunL=LOWL, gunR=HIGHR, poleL=(1., -.2, -.6), poleR=(-.8, -.9, -.2))
READY = pose(hip=(0, -.095, -.01), hipR=(-.18, .05, 0), chestR=(-.05, .04, 0), headR=(0, .12, 0), footL=((.03, 0, .22), .12, 0), footR=((-.08, 0, -.20), -.60, 0), gunL=((.300, 1.250, .430), (-.06, .04, 1.), (0, 1., 0)), gunR=((-.330, 1.330, .330), (.06, .06, 1.), (0, 1., 0)), poleL=(1., -.7, -.2), poleR=(-1., -.7, -.2))
AIM = pose(hip=(-.01, -.085, .05), hipR=(.18, .05, 0), chestR=(.46, .04, .02), headR=(-.02, .10, -.03), footL=((.03, 0, .24), .12, 0), footR=((-.08, .01, -.22), -.55, .08), gunL=((.300, 1.220, .250), (.05, .10, 1.), (0, 1., 0)), gunR=((-.115, 1.640, .780), (.02, .0, 1.), (-.10, 1., 0)), poleL=(1., -.7, -.5), poleR=(-.7, -1., 0))
KICK = dict(AIM, hip=(-.01, -.070, -.01), chestR=(.36, -.10, .03), headR=(-.02, .04, -.03), gunR=((-.160, 1.790, .590), (-.04, .80, .75), (-.10, .6, -.8)), poleR=(-.9, -.9, 0))
REEL = pose(hip=(.01, -.10, -.14), hipR=(.20, -.12, .04), chestR=(.34, -.34, .10), headR=(.25, -.40, .14), footL=((.00, .03, .16), .15, -.25), footR=((-.06, 0, -.36), -.60, 0), gunL=((.620, 1.330, .220), (.60, .40, .60), (-.3, 1., 0)), gunR=((-.560, 1.240, .260), (-.50, .1, .80), (0, 1., 0)), back=.06)
KNEES = pose(hip=(0, -.560, -.02), hipR=(0, .06, 0), chestR=(0, .16, 0), headR=(0, .50, .05), footL=((-.02, .17, -.40), .08, 1.40), footR=((.02, .17, -.42), -.08, 1.40), gunL=((.450, .80, .22), (.25, -.5, .8), (0, 1., .4)), gunR=((-.450, .80, .22), (-.25, -.5, .8), (0, 1., .4)), back=.0)
WIDE = dict(KNEES, chestR=(0, -.10, 0), headR=(0, -.30, 0), gunL=((.800, 1.10, .10), (1., .1, .15), (0, 1., 0)), gunR=((-.800, 1.10, .10), (-1., .1, .15), (0, 1., 0)), poleL=(.3, -1., -.3), poleR=(-.3, -1., -.3))
PRONE = dict(KNEES, hip=(0, -.920, .12), hipR=(0, 1.44, 0), chestR=(0, 1.53, 0), headR=(.9, 1.48, 0), footL=((.03, .02, -.84), .30, 2.60), footR=((-.03, .02, -.87), -.24, 2.66), gunL=((.800, .070, .640), (1., 0, .12), (0, 1., 0)), gunR=((-.800, .070, .640), (-1., 0, .12), (0, 1., 0)), poleL=(.2, .1, -1.), poleR=(-.2, .1, -1.))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def shift(k, s, at=(0, 0, 0), to=(0, 0, 0)): p, b, u = k['gun' + s]; k['gun' + s] = (tuple(A(p) + at), tuple(nrm(A(b, float)) + to), u)
def mirror(k):
    "the same pose with left and right changed over"
    fl = lambda v: (-v[0], v[1], v[2]); o = dict(k)
    for n in ('hip',): o[n] = fl(k[n])
    for n in ('hipR', 'chestR', 'headR'): o[n] = (-k[n][0], k[n][1], -k[n][2])
    for a, b in ('LR', 'RL'): o['foot' + a] = (fl(k['foot' + b][0]), -k['foot' + b][1], k['foot' + b][2]); o['gun' + a] = tuple(fl(v) for v in k['gun' + b]); o['pole' + a] = fl(k['pole' + b])
    o['sway'] = -k.get('sway', 0.); return o

def idle(t):   # he looks over those before him, one side and then the other, and then signs himself with the pistol: brow, breast, left shoulder, right shoulder
    T = 8.; w = t / T * 2 * pi; b = np.sin(3 * w); at = lambda x, y, z, tilt=0.: ((x, y, z), (-.10 + tilt, 1., -.02), (.10, 0, -1.))
    k = keys(t, [(0, STAND), (3.9, STAND), (4.45, dict(STAND, gunR=at(-.060, 1.560, .330))), (4.75, dict(STAND, gunR=at(-.060, 1.570, .330))), (5.15, dict(STAND, gunR=at(-.050, 1.330, .345))), (5.35, dict(STAND, gunR=at(-.050, 1.330, .345))), (5.72, dict(STAND, gunR=at(.120, 1.440, .345, .22))), (5.88, dict(STAND, gunR=at(.120, 1.440, .345, .22))), (6.30, dict(STAND, gunR=at(-.240, 1.440, .330, -.12))), (6.50, dict(STAND, gunR=at(-.240, 1.440, .330, -.12))), (7.2, STAND), (8.1, STAND)])
    look = go(t, (.5, .55, .55), (1.9, .7, -1.05), (3.3, .55, .50)); bow = go(t, (3.95, .5, 1.), (6.4, .7, -1.)); add(k, 'hip', -.010 * look, .005 * b - .004 * bow, 0); add(k, 'hipR', .05 * look, 0, .01 * np.sin(w)); add(k, 'chestR', .16 * look, -.020 * b + .05 * bow, .008 * np.sin(w + 1)); add(k, 'headR', look, .012 * b + .26 * bow, 0)
    shift(k, 'R', (.07 * look * (1 - bow), .008 * b, 0)); shift(k, 'L', (0, .006 * b, .01 * np.sin(w))); k['sway'] = .025 * np.sin(w * 2 - .6); k['back'] = .20 + .03 * np.sin(w * 3 - 1); return fit(k)
def ready(t): w = t / 1.4 * 2 * pi; b = np.sin(w); c = np.cos(2 * w); k = dict(READY); add(k, 'hip', .010 * b, -.008 + .008 * c, 0); add(k, 'chestR', .02 * b, .010 * c, 0); shift(k, 'L', (.006 * b, .010 * np.cos(2 * w - .5), .01 * b)); shift(k, 'R', (.006 * b, .010 * np.cos(2 * w - .9), -.01 * b)); k['sway'] = .03 * b; k['back'] = .16 + .03 * c; return fit(k)
RUN = MAN.time('run', PACE); CARRY = pose(hipR=(0, 0, 0), chestR=(-.04, .10, 0), headR=(0, .08, 0), gunL=((.430, 1.090, .250), (-.02, -.50, 1.), (0, 1., .5)), gunR=((-.370, 1.420, .310), (-.06, 1., .16), (.1, .16, -1.)), poleL=(1., -.2, -.8), poleR=(-.9, -.9, -.2))
def walk(t):   # from the waist up he might be standing in a pulpit; the legs and the cloak do the work
    u = t / RUN; p = human.at('run', u); ph = 2 * pi * u; s1, s2, c2 = np.sin(ph), np.sin(2 * ph + .6), np.cos(2 * ph); k = dict(CARRY); k.update(MAN.legs(p, wide=1.15, ahead=.02, lift=.90, low=.06)); h = k['hip']; k['hip'] = (.010 * s1, -.075 + .70 * (h[1] + .06), 0); h = k['hipR']; k['hipR'] = (1.25 * h[0], h[1] + .02, 1.1 * h[2])
    k['chestR'] = (.65 * p['chestR'][0], .09 + .6 * (p['chestR'][1] - .2), .6 * p['chestR'][2]); k['headR'] = (0, .10 + .02 * c2, .01 * s1); y = k['hip'][1] + .075; shift(k, 'L', (.010 * s1, y + .020 * s2, -.10 * np.sin(ph + .5)), (0, .10 * np.sin(ph + .5), 0)); shift(k, 'R', (.012 * s1, y + .016 * s2, .03 * np.sin(ph + .5)), (0, 0, .05 * s2)); k['back'] = .66 + .12 * np.sin(2 * ph + .8); k['sway'] = .10 * np.sin(ph - .4); k['lag'] = .7; return fit(k)
FIRE = .20
def shoot(t):   # the ball leaves at FIRE
    k = keys(t, [(0, READY), (.13, AIM, .55), (FIRE, AIM), (FIRE + .045, KICK, .5), (.38, AIM), (.46, AIM), (.68, READY)]); add(k, 'hip', 0, 0, .012 * sst(.13, .20, np.float64(t)) * (t < FIRE)); k['back'] = .16 + puff(t, FIRE + .09, -.06, .07) + puff(t, .13, .16, .06); k['lag'] = puff(t, .10, .8, .06); return k
def attack(t): return fit(shoot(t))
def attack_left(t): return fit(mirror(shoot(t)))
def stun(t):
    a = t / 1.2 * 2 * pi; s, c = np.sin(a), np.cos(a); k = dict(READY, hip=(.08 * c, -.15, .05 * s), hipR=(-.15, .10, .08 * c), chestR=(-.05 + .18 * s, .32, .17 * c), headR=(.38 * np.sin(a + .5), .46, .30 * np.cos(a + .5)), gunL=((.440 + .05 * c, 1.02 + .02 * s, .30), (.15, -.75, .6 + .1 * s), (0, .6, 1.)), gunR=((-.430 + .05 * c, 1.04 - .02 * s, .30), (-.15, -.70, .6 - .1 * s), (0, .6, 1.)), back=.34, sway=.07 * c, SkirtL=(0, 0, .09), SkirtR=(0, 0, -.19)); return fit(k)
def die(t):   # struck, he goes down on both knees, his arms open and the pistols drop out of them, and he falls forward onto his face
    k = keys(t, [(0, READY), (.11, REEL, .6), (.36, KNEES, 1.5), (.58, WIDE), (.72, WIDE), (1.04, PRONE, 2.1), (3, PRONE)]); add(k, 'hip', 0, .03 * abs(np.sin((t - 1.04) * 20)) * np.exp(-(t - 1.04) * 12) * (t > 1.04) - puff(t, .38, .02, .04), 0); k['back'] = k['back'] + puff(t, .38, .20, .10) + puff(t, .95, .45, .10) ; k = fit(k); fall = lambda t0, T: np.clip((t - t0) / T, 0, 1) ** 1.6
    if t > .56:
        for s, x in (('L', 1), ('R', -1)): f = fall(.56, .36); b = abs(np.sin((t - .92) * 22)) * np.exp(-(t - .92) * 11) * .05 * (t > .92); k.setdefault('loose', {})['Pistol' + s] = (A([x * 1.02, .050 + b, .22 if s == 'L' else .02]), turn(x * 1.1 + (x < 0) * .5) @ turn(0, pi / 2, 0) @ np.diag([1, 1, -x]) @ REST[s].T, f, A([0, 0, 0.]))
    return k
# ---------------------------------------------------------------- abilities. Each lands at its `cast` in HEROES in scripts/data.gd
DUEL = pose(hip=(-.04, -.235, .17), hipR=(.52, .06, 0), chestR=(.98, .05, .03), headR=(-.56, .10, -.05), footL=((-.06, .070, -.52), 1.05, .30), footR=((.08, 0, .42), -.05, 0), gunL=((.285, 1.060, -.330), (.25, -.55, -.80), (0, .8, -.55)), gunR=((-.070, 1.475, .965), (.02, .0, 1.), (-.10, 1., 0)), poleL=(1., -.3, -.9), poleR=(-.7, -1., 0), back=.34, SkirtL=(0, .26, .20))
BRACE = pose(hip=(.02, -.160, .03), hipR=(-.42, .07, 0), chestR=(-.66, .10, -.02), headR=(.50, .13, .07), footL=((.05, 0, .20), .30, 0), footR=((-.11, 0, -.26), -.85, 0), gunL=((.085, 1.595, .700), (-.03, .0, 1.), (.10, 1., 0)), gunR=((.135, 1.415, .490), (1., .22, .30), (0, 1., 0)), poleL=(1., -.8, 0), poleR=(-1., -.9, .2), back=.16, SkirtR=(0, 0, -.15))
HUSH = pose(hip=(0, -.030, -.03), hipR=(-.08, .0, 0), chestR=(.06, .02, 0), headR=(.03, .20, 0), footL=((.03, 0, .10), .22, 0), footR=((-.05, 0, -.10), -.42, 0), gunL=((.395, 1.030, .220), (.06, -.60, .80), (0, .8, .6)), gunR=((-.030, 1.490, .365), (.02, 1., -.04), (.0, 0, -1.)), poleL=(1., -.3, -.5), poleR=(-.8, -1., .1), back=.10)
SPEAK = pose(hip=(.01, -.165, .14), hipR=(.10, .10, 0), chestR=(.04, -.06, 0), headR=(-.02, -.06, 0), footL=((-.02, .02, -.36), .45, .18), footR=((.03, 0, .32), -.12, 0), gunL=((.720, 1.500, .360), (.80, .18, .56), (0, 1., 0)), gunR=((-.720, 1.500, .360), (-.80, .18, .56), (0, 1., 0)), poleL=(.5, -1., -.4), poleR=(-.5, -1., -.4), back=.55)
CROSS = pose(hip=(0, .018, -.02), hipR=(0, -.05, 0), chestR=(0, -.15, 0), headR=(0, -.24, 0), footL=((-.02, .03, .05), .15, .22), footR=((.02, .03, -.07), -.20, .22), gunL=((.155, 2.085, .165), (-.72, .69, .02), (.69, .72, 0)), gunR=((-.155, 2.085, .215), (.72, .69, .02), (-.69, .72, 0)), poleL=(1., .1, .1), poleR=(-1., .1, .1), back=.02)
BAN = pose(hip=(0, -.215, .05), hipR=(-.10, .26, 0), chestR=(0, .44, 0), headR=(0, -.10, 0), footL=((.05, 0, .20), .22, 0), footR=((-.08, .110, -.42), -.50, .50), gunL=((.500, .900, .580), (.40, -.88, .36), (0, .4, .9)), gunR=((-.500, .900, .580), (-.40, -.88, .36), (0, .4, .9)), poleL=(1., -.2, -.5), poleR=(-1., -.2, -.5), back=.62, SkirtR=(0, .20, -.15))
def kicked(k, s, up=.15, turn_=.75):
    "the same pose a moment after that pistol went off"
    p, b, u = k['gun' + s]; b = nrm(A(b, float)); x = -1 if s == 'R' else 1; return dict(k, **{'gun' + s: (tuple(A(p) + [x * .03, up, -.17]), tuple(b * .75 + A([x * .04, turn_, 0])), (-.10 * -x, .6, -.8))})
EASED = dict(READY, SkirtL=(0, 0, 0), SkirtR=(0, 0, 0))   # so that the skirt starts from its usual place, and not where the next pose wants it
def ability_q(t):   # Penance: he steps into it like a duellist, side on, the other pistol behind his back, and shoots from the whole length of his arm
    L = .28; k = keys(t, [(0, EASED), (.17, DUEL, .6), (L, DUEL), (L + .05, kicked(DUEL, 'R'), .5), (.46, DUEL), (.58, DUEL), (.84, EASED)]); add(k, 'hip', 0, 0, .03 * sst(.17, L, np.float64(t)) * (t < L)); k['back'] += puff(t, .16, .30, .07) + puff(t, L + .08, -.10, .07); k['lag'] = puff(t, .12, .9, .08); return fit(k)
def ability_w(t):   # Tithe: the left one, laid across his right forearm and aimed with care, as one does with something that cost silver
    L = .28; k = keys(t, [(0, EASED), (.16, BRACE, .6), (L, BRACE), (L + .05, kicked(BRACE, 'L', .12, .6), .5), (.45, BRACE), (.56, BRACE), (.82, EASED)]); k['back'] += puff(t, .14, .18, .07) + puff(t, L + .08, -.08, .07); k['lag'] = puff(t, .12, .8, .08); return fit(k)
def ability_e(t):   # Vow of Silence: a barrel to his lips, as others lay a finger there, and then the order goes out with both arms
    L = .30; k = keys(t, [(0, EASED), (.12, HUSH, .6), (.20, HUSH), (L, SPEAK, 1.7), (.60, SPEAK), (.90, EASED)]); q = sst(L - .04, L + .03, np.float64(t)) * sst(.60, .40, np.float64(t)); add(k, 'headR', .012 * np.sin(t * 70) * q, .012 * np.cos(t * 62) * q, 0); k['back'] += puff(t, L + .06, .35, .09); k['lag'] = puff(t, L, 1., .08); return fit(k)
def ability_r(t):   # Interdict: the two barrels make a cross over his head, and he casts it down on the ground
    L = .50; k = keys(t, [(0, EASED), (.24, CROSS, .7), (.38, dict(CROSS, hip=(0, .045, -.03), chestR=(0, -.20, 0))), (L, BAN, 1.9), (.86, BAN), (1.25, EASED)]); add(k, 'hip', 0, -.025 * np.sin((t - L) * 26) * np.exp(-(t - L) * 10) * (t > L), 0); k['back'] += puff(t, L + .05, .55, .10); k['lag'] = puff(t, L - .03, 1., .09); return fit(k)
FOLDED = pose(hip=(0, -.012, -.01), hipR=(0, -.02, 0), chestR=(0, -.05, 0), headR=(-.22, .10, 0), footL=((.05, 0, .11), .38, 0), footR=((-.04, 0, -.06), -.34, 0), gunL=((-.150, 1.400, .330), (-.34, .94, .04), (.1, 0, -1.)), gunR=((.150, 1.400, .410), (.34, .94, .04), (-.1, 0, -1.)), poleL=(1., -.6, .1), poleR=(-1., -.6, .1), back=.12)
def streak(t):   # he lays both pistols crosswise on his breast, as the dead are laid out, bows his head, and looks up from under his brows
    k = keys(t, [(0, STAND), (.38, FOLDED, .8), (.55, dict(FOLDED, headR=(.0, .48, 0), chestR=(0, .03, 0))), (.75, dict(FOLDED, headR=(.0, .48, 0), chestR=(0, .03, 0))), (1.10, FOLDED), (9., FOLDED)]); s = t - 1.2; w = pi * s; add(k, 'hip', .005 * np.sin(w), .004 * np.sin(2 * w), 0); add(k, 'chestR', .015 * np.sin(w), -.020 * np.sin(2 * w), 0); add(k, 'headR', .05 * np.sin(w), .05 * np.cos(w), .03 * np.sin(w)); [shift(k, x, (0, .008 * np.sin(2 * w), 0)) for x in 'LR']; k['sway'] = .05 * np.sin(w - .6); k['back'] = .22 + .10 * np.sin(w - 1); k['lag'] = puff(t, .30, .7, .10); return fit(k)
CLIPS = dict(idle=(8., 30, idle), ready=(1.4, 30, ready), walk=(RUN, 60, walk), attack=(.68, 60, attack), attack_left=(.68, 60, attack_left), ability_q=(.84, 60, ability_q), ability_w=(.82, 60, ability_w), ability_e=(.90, 60, ability_e), ability_r=(1.25, 60, ability_r), stun=(1.2, 30, stun), streak=(3.2, 30, streak), die=(1.5, 60, die))
