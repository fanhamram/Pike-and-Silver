"""The troops' animations. An attack starts at the blow or the shot, because the game holds the wind-up ("aim") just before it."""
from rig import *
F0 = dict(footL=((.05, 0, .12), .12, 0), footR=((-.06, 0, -.12), -.45, 0))

# ---- hoplite: shield up, spear thrust
SHL = dict(shield=((.13, 1.13, .44), (.22, .05, 1.)), freeL=(.25, 1.12, .19), poleL=(.9, -.7, -.1))
HR = dict(F0, **SHL, hip=(0, -.05, 0), hipR=(-.15, .05, 0), chestR=(-.22, .08, 0), headR=(.0, .05, 0), hal=((-.42, 1.06, .16), (.02, 1., .16), (1., 0, .2)), rg=0., lg=0., poleR=(-.9, -.6, -.4))
HC_ = dict(HR, chestR=(-.10, .20, 0), hipR=(0, .12, 0), hal=((-.40, 1.02, .16), (.06, .62, .78), (1., 0, 0)))
HW = dict(HR, hip=(0, -.09, -.05), hipR=(-.4, .02, 0), chestR=(-.60, .02, 0), hal=((-.30, 1.30, .05), (.50, .04, .84), (0, 1., 0)), poleR=(-.9, .1, -.5), footL=((.05, 0, .20), .05, 0), footR=((-.08, 0, -.22), -.7, 0), shield=((.17, 1.14, .43), (.62, .05, .8)))
HH = dict(HR, hip=(.02, -.15, .13), hipR=(.2, .10, 0), chestR=(.42, .26, 0), headR=(.05, .1, 0), hal=((-.24, 1.26, .46), (-.36, .16, .92), (0, 1., 0)), poleR=(-.9, .1, -.3), footL=((.06, 0, .30), .05, 0), footR=((-.08, .03, -.30), -.5, .3), shield=((.26, 1.10, .38), (.35, .05, 1.)), freeL=(.31, 1.10, .15))
def swayer(P): return lambda t: dict(P, hip=(P['hip'][0], P['hip'][1] + .012 * np.sin(t * pi), P['hip'][2]), chestR=(P['chestR'][0], P['chestR'][1] - .03 * np.sin(t * pi), 0), headR=(P['headR'][0] + .07 * np.sin(t * pi - .7), P['headR'][1], 0), plume=(.05 * np.sin(t * pi - 1), .04 * np.sin(t * pi)), Cape=(0, .06 + .02 * np.sin(t * pi - 1), 0), CapeTip=(0, .04, 0))
def marcher(P, T, step, lift):
    def f(t): ph = t / T * 2 * pi; k = run(ph, P, step=step, lift=lift, bob=.05, tw=.15, low=.03); k['Cape'] = (.08 * np.sin(ph), .38 + .1 * np.sin(2 * ph), 0); k['CapeTip'] = (.1 * np.sin(ph), .28 + .1 * np.sin(2 * ph + 1), 0); return k
    return f
def blow(W, H, R): return lambda t: dict(keys(t, [(0, W), (.10, H, 1.7), (.20, H), (.42, R)]), plume=(.3 * np.exp(-((t - .14) / .06) ** 2), 0), Cape=(0, .1 + .4 * np.exp(-((t - .16) / .08) ** 2), 0), CapeTip=(0, .3 * np.exp(-((t - .2) / .08) ** 2), 0))
def ready(R, W): return lambda t: keys(t, [(0, R), (.18, W), (9, W)])
def dizzy(P): return lambda t: dict(P, hip=(.05 * np.cos(t / 1.2 * 2 * pi), P['hip'][1] - .08, 0), chestR=(P['chestR'][0] + .1 * np.sin(t / 1.2 * 2 * pi), P['chestR'][1] + .25, .12 * np.cos(t / 1.2 * 2 * pi)), headR=(.25 * np.sin(t / 1.2 * 2 * pi), .5, .2 * np.cos(t / 1.2 * 2 * pi)))
HOPLITE = dict(idle=(2., 15, swayer(HR)), walk=(.60, 24, marcher(HC_, .60, .34, .20)), attack=(.42, 30, blow(HW, HH, HR)), aim=(.18, 24, ready(HR, HW)), stun=(1.2, 12, dizzy(HR)))

# ---- jackal trooper: tall shield, sickle sword swung from above
JR = dict(HR, shield=((.17, 1.08, .43), (.25, .02, 1.)), freeL=(.27, 1.10, .18), hal=((-.40, 1.02, .24), (-.06, .80, .55), (.1, -.5, .8)))
JC = dict(JR, chestR=(-.08, .22, 0), hipR=(0, .14, 0), hal=((-.42, .98, .10), (-.25, .55, .80), (0, -.8, .5)))
JW = dict(JR, hip=(0, -.05, -.05), hipR=(-.4, 0, 0), chestR=(-.65, -.06, 0), hal=((-.34, 1.60, .02), (-.10, .75, -.60), (.2, .6, .8)), poleR=(-1., .1, -.2), footL=((.05, 0, .20), .05, 0), footR=((-.08, 0, -.22), -.7, 0), shield=((.20, 1.10, .41), (.70, .05, .75)))
JH = dict(JR, hip=(.02, -.17, .12), hipR=(.25, .12, 0), chestR=(.50, .34, 0), headR=(.05, .1, 0), hal=((-.10, 1.02, .46), (.10, -.12, .95), (.35, -.9, 0)), poleR=(-.9, -.2, -.2), footL=((.06, 0, .30), .05, 0), footR=((-.08, .03, -.30), -.5, .3), shield=((.30, 1.05, .33), (.5, .05, .9)), freeL=(.33, 1.08, .11))
JACKAL = dict(idle=(2., 15, swayer(JR)), walk=(.64, 24, marcher(JC, .64, .42, .24)), attack=(.42, 30, blow(JW, JH, JR)), aim=(.18, 24, ready(JR, JW)), stun=(1.2, 12, dizzy(JR)))

# ---- putto: hovers, draws a bow
def flap(ph, a=.45, mid=.15): u = mid + a * np.sin(ph); v = .30 * np.sin(ph - .9); return dict(WingL=(u, .75, .05), WingR=(-u, .75, -.05), WingL2=(v, 0, 0), WingR2=(-v, 0, 0))
def bow(chestR, pull, aim=1., **k):
    "both hands on the bow: aim 0 holds it low at his side, 1 at the shoulder; pull draws the string"
    c = turn(*chestR); d = c.T @ nrm(A([.0, .55 * (aim - 1), 1.])); up = nrm(c.T @ nrm(A([.35 * (1 - aim), 1., .4 * (1 - aim)]))); g = A([.19, 1.42, 0]) + (.36 + .02 * aim) * nrm(d + A([.5, -.75, 0]) * (1 - aim)); r = g - d * (.115 + pull); r = r * aim + A([-.24, 1.08, .24]) * (1 - aim)
    return dict(chestR=chestR, hal=(tuple(g), tuple(up), tuple(d)), rg=0., lg=0., freeR=tuple(r), draw=pull * aim, poleR=(-1., -.1, -.2), poleL=(.7, -.8, 0), **k)
def fly(k, t, T, lean=.12, kick=0.):
    ph = t / T * 2 * pi; y = .46 - .045 * np.sin(ph * 2 + .8); k = dict(k, hip=(0, y, 0), hipR=(k['chestR'][0] * .35, lean, 0), footL=((.02, y - .02 + .02 * np.sin(ph), -.10 - kick), .1, .55), footR=((-.02, y + .05 + .02 * np.sin(ph + 1), -.22 - kick), -.1, .75), Cape=(.12 * np.sin(ph), .1 + .5 * kick, 0), CapeTip=(.2 * np.sin(ph - 1), 0, 0), **flap(ph * 2)); return k
PR, PA, PL = bow((-.35, .10, 0), 0., .25, headR=(.0, .05, 0)), bow((-.95, .02, 0), .20, 1., headR=(-.12, .02, .08)), bow((-1.0, -.06, 0), 0., 1., headR=(-.12, -.04, .06)); PL['freeR'] = tuple(A(PA['freeR']) + [-.06, .03, -.10])
PUTTO = dict(idle=(1.0, 24, lambda t: fly(PR, t, 1.)), walk=(.8, 24, lambda t: fly(dict(PR, chestR=(-.2, .30, 0)), t, .8, .38, .10)), attack=(.42, 30, lambda t: dict(fly(keys(t, [(0, PA), (.04, PL), (.20, PL), (.42, PR)]), t, .84), draw=max(.2 - t * 9, 0) - .03 * np.sin(t * 90) * np.exp(-t * 18))), aim=(.18, 24, lambda t: fly(keys(t, [(0, PR), (.16, PA), (9, PA)]), t, 1.)), stun=(1.2, 12, lambda t: fly(dizzy(dict(PR, hip=(0, 0, 0)))(t), t, 1.2)))

# ---- ba-bird: no arms, so a simple chain of bones
class Bird:
    def __init__(s, d): s.B = d['bones']; s.id = {b[0]: i for i, b in enumerate(s.B)}
    def solve(s, k):
        R, X = {}, {}; J = {b[0]: b[2] for b in s.B}
        for n, p, j in s.B:
            if p is None: R[n], X[n] = np.eye(3), A([0, 0, 0.]); continue
            R[n] = R[p] @ turn(*k.get(n, (0, 0, 0))); X[n] = X[p] + R[p] @ (j - J[p]) + (A(k.get('hip', (0, 0, 0)), float) if n == 'Hips' else 0)
        return R, X
def soar(t, T, pitch=1.10, a=.55, n=2, look=0., back=0.):
    ph = t / T * 2 * pi * n; u = .12 + a * np.sin(ph); v = .38 * np.sin(ph - .9); return dict(hip=(0, .52 - .055 * np.sin(ph + .8), back), Hips=(0, pitch + .04 * np.sin(ph), .04 * np.sin(ph / n)), Head=(.12 * np.sin(ph / n), -pitch + look, 0), WingL=(u, .20, .0), WingR=(-u, .20, 0), WingL2=(v, 0, 0), WingR2=(-v, 0, 0), Tail=(0, .15 - .12 * np.sin(ph), 0), LegL=(0, .7 + .1 * np.sin(ph), 0), LegR=(0, .8 + .1 * np.sin(ph + 1), 0))
def spit(t):
    a = np.interp(t, [0, .06, .18, .42], [-.40, .38, .30, 0]); return soar(t, .84, 1.05 + .25 * a, .45, 2, .55 * a, .22 * a)
BA = dict(idle=(1.0, 24, lambda t: soar(t, 1.)), walk=(.7, 24, lambda t: soar(t, .7, 1.30, .62)), attack=(.42, 30, spit), aim=(.18, 24, lambda t: soar(t, 1., 1.05 - .10 * min(t / .16, 1), .5, 2, -.22 * min(t / .16, 1), -.09 * min(t / .16, 1))), stun=(1.2, 12, lambda t: soar(t, 1.2, .8, .25, 3, .3 * np.sin(t * 5.236))))
