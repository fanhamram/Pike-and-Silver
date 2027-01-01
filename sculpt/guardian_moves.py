"""How the base guardians move. As with the towers, the game turns Turret toward the target, and an attack starts as the shot leaves."""
from rig import *
from tower_moves import S, pop
def bump(t, a, b, e=.15): "0, then 1 from a to b, then 0 again, easing over e"; return sst(a, a + e, t) * sst(b, b - e, t)
def rush(t, a, b): return sst(a, b, t)

# ---- the brazen bull: all that weight on its forelegs. It breathes like bellows, paws the grate with its head low, as bulls do before they
#      charge, rears, and comes down on its hooves to bellow fire
def beast(y=0., z=0., body=0., chest=0., neck=0., head=0., jaw=0., ny=0., hy=0., tail=(0, 0, 0), ty=0., ears=(0, 0), fl=(0, 0, 0, 0), fr=(0, 0, 0, 0), roll=0.):
    "body, chest, neck, head: nose down, each on the one before. fl, fr: how far a forehoof is off its place, and how it is tipped"
    return dict(Body=(0, body, roll), Chest=(0, chest, 0), Neck=(ny, neck, 0), Head=(hy, head, -.5 * hy), Jaw=(0, jaw, 0), Tail1=(ty, tail[0], ty * .5), Tail2=(ty * .8, tail[1], ty), Tail3=(ty, tail[2], ty * 1.2), EarL=(ears[0], 0, ears[1]), EarR=(-ears[0], 0, -ears[1]), at=dict(Body=(0, y, z)), step=dict(Fore3L=(tuple(fl[:3]), (0, fl[3], 0)), Fore3R=(tuple(fr[:3]), (0, fr[3], 0))))
def graze(t):
    T = 6.; b = S(t, T, 2); low = bump(t, 1.7, 5.0, .7); toss = bump(t, 2.0, 2.9, .3) * np.sin((t - 2.0) * 11); sw = S(t, T, 2, 1.1)
    def paw(a):   # lifted, set down in front, and dragged back hard
        u = np.clip((t - a) / .85, 0, 1); return keys(u, [(0, (0, 0, 0, 0)), (.28, (0, .13, .03, .7)), (.45, (0, .03, .11, .1)), (.72, (0, .01, -.13, .35)), (.86, (0, .06, -.06, .5)), (1, (0, 0, 0, 0))])
    f = tuple(A(paw(2.95)) + A(paw(3.85))); flick = .5 * np.exp(-((t - 1.2) / .09) ** 2) + .4 * np.exp(-((t - 5.5) / .09) ** 2)
    return beast(y=.006 * b - .015 * low, z=.01 * low, body=.006 * b + .02 * low, chest=.020 * b + .03 * low, neck=-.03 * b + .20 * low, head=.02 * b + .10 * low, jaw=.05 + .05 * max(b, 0), ny=.05 * S(t, T, 1) + .14 * toss, hy=.07 * S(t, T, 1, -.6) + .12 * toss, tail=(.10 + .04 * sw, .05 * sw, 0), ty=.22 * sw * (1 + .6 * low), ears=(.08 * b + flick, -.15 * low), fr=f, roll=.012 * low)
B0 = graze(0.)
BR = beast(y=-.03, z=-.05, body=-.33, chest=-.06, neck=-.06, head=.46, jaw=.04, tail=(.55, .30, .2), ears=(-.5, .2), fl=(0, .24, .03, .75), fr=(0, .30, .06, .95))
BH = beast(y=-.06, z=.11, body=.07, chest=.05, neck=.10, head=-.44, jaw=.62, tail=(1.1, .5, .3), ears=(-.8, .25), fl=(.01, 0, .03, 0), fr=(-.01, 0, .05, 0))
def rears(t): return keys(t, [(0, B0), (.21, BR), (9, BR)])
def bellow(t):
    k = keys(t, [(0, BR), (.08, BH, 1.7), (.30, lerp(BH, B0, .14)), (.66, lerp(B0, BH, -.05)), (.90, B0)]); a = np.exp(-t * 5.) * sst(.05, .08, t); k['Head'] = tuple(A(k['Head']) + A([.030 * np.sin(t * 74), .035 * np.sin(t * 61), 0]) * a); k['Jaw'] = (0, k['Jaw'][1] + .07 * np.sin(t * 58) * a, 0); k['at'] = dict(Body=tuple(A(k['at']['Body']) + A([0, -.022 * np.cos(np.maximum(t - .08, 0) * 34) * np.exp(-np.maximum(t - .08, 0) * 9) * (t > .07), 0]))); return k
BULL = dict(idle=(6., 15, graze), aim=(.24, 30, rears), attack=(.90, 30, bellow))

# ---- the scarab: Khepri turning the sun over between his forelegs. To throw it he rears up on four legs and his wing cases fly open, and only
#      then do the wings unfold, tip last, as a beetle's do; afterwards the cases press them shut again
def khepri(y=0., z=0., pitch=-.14, roll=0., yaw=0., front=0., head=0., case=0., wing=0., lift=0., sun=(0, .06, -.04), spin=0., pat=0., ant=0., steps={}):
    "case: how far the wing cases are open. wing: 0 folded, 1 spread. lift: how far the wings are raised. sun: how far it is from where it was modelled; both forefeet follow it"
    c, w = case, np.clip(wing, 0, 1.2); inn = np.clip(w * 1.6, 0, 1); out = np.clip(w * 1.6 - .6, 0, 1.3); k = dict(Body=(yaw, pitch, roll), Front=(-.5 * yaw, front, 0), Head=(-.5 * yaw, head, 0), Sun=(0, spin, 0), at=dict(Body=(0, y, z), Sun=sun, Wing1L=A([0, -.080, -.07]) * (1 - inn), Wing1R=A([0, -.080, -.07]) * (1 - inn)), step=dict(steps))
    for s, x in (('L', 1), ('R', -1)):
        k['Ant' + s] = (x * .25 * ant, -.35 * ant, x * .2 * ant); k['Case' + s] = (-x * 1.02 * c, .50 * c, x * .42 * c); k['Wing1' + s] = (x * (1.53 * (1 - inn) - .10 * inn), .04 * (1 - inn), x * (.24 * inn + lift)); k['Wing2' + s] = (0, 0, x * (3.12 * (1 - out) + .5 * lift * out))
        k['step']['Fore3' + s] = ((sun[0], sun[1] + .05 * pat * x, sun[2] + .03 * abs(pat)), (0, 0, 0))
    return k
def tread(t, a, d, up=.07): u = np.clip((t - a) / d, 0, 1); return ((0, up * np.sin(u * pi), .03 * np.sin(u * 2 * pi)), (0, .3 * np.sin(u * pi), 0))
def roll_sun(t):
    T = 6.; o = .20 * bump(t, 2.9, 3.9, .22); sh = .03 * np.sin(t * 40) * bump(t, 3.0, 3.8, .2)
    return khepri(y=.008 * S(t, T, 2), pitch=-.14 + .02 * S(t, T, 2, 1.) - .05 * bump(t, 2.8, 4.1, .3), roll=.018 * S(t, T, 1), yaw=.05 * S(t, T, 1, .8), front=.02 * S(t, T, 2, .4), head=.06 * S(t, T, 2, 2.), case=o, lift=sh, sun=(0, .06 + .015 * S(t, T, 2, .5), -.04), spin=2 * pi * t / T, pat=S(t, T, 4), ant=.5 * S(t, T, 3) + .4 * S(t, T, 5, 1.), steps=dict(Mid3L=tread(t, 1.1, .4), Hind3R=tread(t, 1.35, .4), Mid3R=tread(t, 4.5, .4), Hind3L=tread(t, 4.75, .4)))
K0 = roll_sun(0.); ST = {n: ((0, 0, 0), (0, 0, 0)) for n in ('Mid3L', 'Mid3R', 'Hind3L', 'Hind3R')}
KR = khepri(y=.04, z=-.07, pitch=-.50, front=-.10, head=-.22, case=1., wing=1., lift=.34, sun=(0, .40, -.34), spin=-.9, ant=-1., steps=ST)
KH = khepri(y=-.03, z=.12, pitch=.10, front=.06, head=.16, case=1.08, wing=1.05, lift=-.30, sun=(0, -.06, .17), spin=1.2, ant=1.3, steps=ST)
def unfold(t):   # the cases first, then the wings
    k = keys(t, [(0, K0), (.21, KR), (9, KR)]); c, w = sst(0, .11, t), sst(.05, .23, t); q = khepri(case=1.08 * c, wing=w, lift=.34 * w); k.update({n: v for n, v in q.items() if n[:4] in ('Case', 'Wing')}); return k
def hurl(t):
    k = keys(t, [(0, KR), (.08, KH, 1.7), (.26, lerp(KH, KR, .22)), (.52, khepri(y=.02, pitch=-.06, head=.10, sun=(0, -.10, -.02), steps=ST)), (.74, K0), (.90, K0)])   # the next sun is rolled up from below
    w = 1 - sst(.60, .80, t); c = 1.05 - 1.05 * sst(.74, .88, t); up = keys(t, [(0, (.34,)), (.08, (-.34,)), (.16, (.25,)), (.9, (.10,))])[0] + .34 * np.sin(2 * pi * 7.5 * t) * sst(.12, .2, t) * sst(.66, .40, t); q = khepri(case=c, wing=w, lift=up * w); k.update({n: v for n, v in q.items() if n[:4] in ('Case', 'Wing')}); return k
SCARAB = dict(idle=(6., 15, roll_sun), aim=(.24, 30, unfold), attack=(.90, 30, hurl))
