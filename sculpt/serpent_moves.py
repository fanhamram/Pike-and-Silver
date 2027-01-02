"""How Jormungandr moves. The body never leaves the water, so everything comes from the neck, which bends joint by joint, and from the two bends of the body that rise and sink one after the other as if it were sliding through.
"attack" is the bite and lands at .45 s, "spit" throws venom at .55 s, "wave" comes down on the water at .80 s, "rise" is how it comes, "die" is the end of it."""
from rig import *
S = lambda t, T, n=1, o=0.: np.sin(2 * pi * n * t / T + o)
N7 = ['Neck%d' % i for i in range(7)]
def pose(neck, head=(0, 0, 0), jaw=0., swing=(0, 0), tongue=(0, 0), bends=(0, 0), tail=(0, 0, 0), y=0., hips=(0, 0, 0), ahead=0., lean=(0, 0)):
    """neck: [sideways, forward] for each joint. head: which way the head looks, whatever the neck does. jaw: how far it opens beyond a small gape. swing: the line with the ox's head. bends: how high the two bends of the body stand.
    lean: how the bends tilt. y, ahead: the whole of it up or down, forward or back"""
    k = {}; R = turn(*hips); k['Hips'] = hips
    for n, (a, p) in zip(N7, neck): k[n] = (a * .35, p, -a); R = R @ turn(*k[n])
    Hd = turn(*head); k['Head'] = tuple(Ro.from_matrix(R.T @ Hd).as_euler('YXZ')); k['Jaw'] = (0, jaw, 0); k['Tongue'] = (tongue[0], tongue[1], 0)
    k['Line'] = tuple(Ro.from_matrix(Hd.T @ turn(0, swing[0], swing[1])).as_euler('YXZ')); k['Bait'] = (0, swing[0] * .8, swing[1] * .8); k['End'] = (0, swing[0], swing[1])
    k['BendA'] = (0, lean[0], lean[0] * .5); k['BendB'] = (0, lean[1], -lean[1] * .5)
    for i in range(4): k['Tail%d' % i] = (tail[0] * .4, tail[1], tail[0] + tail[2] * (i == 3))
    k['at'] = dict(Neck0=(0, y, ahead), BendA=(0, y + bends[0], 0), BendB=(0, y + bends[1], 0), Tail0=(0, y, 0)); return k
def wave_(t, T, a=.05, n=1, o=0., lag=.62): return [a * S(t, T, n, o - i * lag) for i in range(7)]
def add(k, j): return [(a + b, p + q) for (a, p), (b, q) in zip(k, j)]
def flick(t, at): u = np.clip((t - at) / .5, 0, 1); return np.sin(pi * u) * (1 + .3 * np.sin(u * 30))

def idle(t):   # it sways, and the sway runs up the neck. The head stays where it looks
    T = 8.; w = wave_(t, T, .085); p = [.020 * S(t, T, 2, -i * .5) for i in range(7)]; f = flick(t, 2.2) + flick(t, 6.1)
    return pose(add(REST, list(zip(w, p))), (.16 * S(t, T, 1, -2.4), -.02 + .03 * S(t, T, 2, 1.), .05 * S(t, T, 1, -2.)), -.20 + .05 * S(t, T, 2) + .10 * min(f, 1), (.05 * S(t, T, 4), .10 * S(t, T, 4, .8)), (.25 * np.sin(t * 24) * min(f, 1), -.10 * f), (.055 * S(t, T, 2, 1.), .050 * S(t, T, 2, 2.6)), (.10 * S(t, T, 2, .5), .05 * S(t, T, 2, 1.5), 0), .018 * S(t, T, 2), lean=(.03 * S(t, T, 2, .4), .03 * S(t, T, 2, 2.)))
REST = [(0, -.03), (0, -.05), (0, -.05), (0, .01), (0, .07), (0, .09), (0, .05)]
BACK = [(0, -.10), (0, -.13), (0, -.13), (0, -.08), (0, .06), (0, .20), (0, .22)]
DOWN = [(0, .22), (0, .26), (0, .28), (0, .24), (0, .08), (0, -.10), (0, -.22)]
def by(t, ks): return keys(t, ks)
def attack(t):   # draws back with the mouth open, strikes down at the ground before it, and shuts on what is there
    n = by(t, [(0, tuple(REST)), (.28, tuple(BACK)), (.34, tuple(BACK)), (.45, tuple(DOWN), 2.), (.56, tuple(DOWN)), (1.05, tuple(REST)), (9, tuple(REST))])
    h = by(t, [(0, (0, -.02, 0)), (.28, (0, .10, .06)), (.34, (0, .10, .06)), (.45, (0, .62, 0), 2.), (.56, (0, .52, -.10)), (1.05, (0, -.02, 0)), (9, (0, -.02, 0))])
    j = by(t, [(0, (-.20,)), (.26, (.42,)), (.40, (.50,)), (.455, (-.34,), 1.5), (.60, (-.34,)), (1.05, (-.20,)), (9, (-.20,))])[0]; s = np.exp(-max(t - .45, 0) * 3.5) * (t > .30)
    return pose(n, h, j, (.9 * np.sin((t - .40) * 11) * s, .3 * np.sin(t * 9) * s), (0, 0), (.07 * np.sin(pi * np.clip(t / .5, 0, 1)), -.05 * np.sin(pi * np.clip(t / .7, 0, 1))), (.18 * np.sin(pi * t / 1.05), 0, 0), .03 * np.sin(pi * np.clip(t / .34, 0, 1)), ahead=.10 * sst(.34, .45, t) * sst(1.0, .56, t))
def spit(t):   # rears up high, the throat works, and it throws the head forward with the mouth wide
    up = [(0, -.10), (0, -.12), (0, -.14), (0, -.14), (0, -.10), (0, -.02), (0, .08)]; fw = [(0, .06), (0, .08), (0, .10), (0, .10), (0, .06), (0, .02), (0, 0)]
    n = by(t, [(0, tuple(REST)), (.38, tuple(up)), (.46, tuple(up)), (.56, tuple(fw), 1.6), (.82, tuple(fw)), (1.25, tuple(REST)), (9, tuple(REST))]); g = .03 * np.sin(t * 46) * sst(.2, .3, t) * sst(.5, .45, t); n = [(a, p + g * np.sin(i)) for i, (a, p) in enumerate(n)]
    h = by(t, [(0, (0, -.02, 0)), (.38, (0, -.46, .08)), (.46, (0, -.50, .08)), (.56, (0, .26, 0), 1.6), (.82, (0, .20, 0)), (1.25, (0, -.02, 0)), (9, (0, -.02, 0))]); j = by(t, [(0, (-.20,)), (.36, (-.30,)), (.46, (-.10,)), (.54, (.62,)), (.80, (.50,)), (1.25, (-.20,)), (9, (-.20,))])[0]
    return pose(n, h, j, (.7 * np.sin((t - .46) * 10) * np.exp(-max(t - .46, 0) * 3) * (t > .4), .2 * np.sin(t * 8)), (0, .15 * sst(.5, .56, t) * sst(.9, .8, t)), (.05 * np.sin(pi * t / 1.25), .06 * np.sin(pi * t / 1.25)), (.12 * np.sin(2 * pi * t / 1.25), 0, 0), .07 * sst(.1, .38, t) * sst(.56, .46, t))
def wave(t):   # the whole of it heaves up out of the water and comes down flat
    up = [(0, -.05), (0, -.06), (0, -.08), (0, -.10), (0, -.08), (0, 0), (0, .10)]; dn = [(0, .26), (0, .30), (0, .28), (0, .16), (0, -.04), (0, -.22), (0, -.30)]; n = by(t, [(0, tuple(REST)), (.55, tuple(up)), (.64, tuple(up)), (.80, tuple(dn), 2.), (1.05, tuple(dn)), (1.7, tuple(REST)), (9, tuple(REST))])
    h = by(t, [(0, (0, -.02, 0)), (.55, (0, -.50, 0)), (.64, (0, -.50, 0)), (.80, (0, .28, 0), 2.), (1.05, (0, .18, 0)), (1.7, (0, -.02, 0)), (9, (0, -.02, 0))]); e = by(t, [(0, (0,)), (.55, (.30,)), (.64, (.32,)), (.80, (-.14,), 2.), (1.05, (-.10,)), (1.7, (0,)), (9, (0,))])[0]; j = by(t, [(0, (-.20,)), (.5, (.50,)), (.78, (.36,)), (.84, (-.30,)), (1.7, (-.20,)), (9, (-.20,))])[0]
    return pose(n, h, j, (.8 * np.sin((t - .6) * 9) * np.exp(-max(t - .8, 0) * 2.5) * (t > .5), 0), bends=(e * 1.25, e * 1.5), tail=(.0, -.16 * e * 3, 0), y=e * .9)
def gone(u, t, out):
    "u: 1 below the water, 0 up"
    n = add(REST, [(.10 * np.sin(t * 5 - i * .6) * u, (.17 - .04 * i) * -u) for i in range(7)]); return pose(n, (.25 * np.sin(t * 3.4) * u, (-.75 if out else .45) * sst(0, .35, u) * sst(1.2, .5, u), 0), -.20 + .66 * out * sst(.05, .4, u) * sst(1., .6, u), (.5 * np.sin(t * 8) * u, .3 * np.sin(t * 6) * u))
def under(k, main, a, b, c): k['at'] = dict(Neck0=(0, -2.75 * main, 0), BendA=(0, -1.05 * a, 0), BendB=(0, -.90 * b, 0), Tail0=(0, -1.15 * c, 0)); return k
def rise(t):   # first a bend, then another, and then the head bursts out roaring
    u = by(t, [(0, (1.,)), (.55, (1.,)), (1.25, (-.055,), 1.), (1.6, (.015,)), (2.2, (0,)), (9, (0,))])[0]; return under(gone(max(u, 0) + .28 * sst(2.1, 1.3, t) * sst(.6, 1.2, t), t, 1), u, sst(.65, .1, t), sst(.95, .35, t), sst(1.5, .8, t))
def die(t):   # it throws its head back and roars, thrashes, and then the neck falls forward its whole length and the water closes over it
    up = [(0, -.09), (0, -.10), (0, -.12), (0, -.12), (0, -.10), (0, -.06), (0, -.02)]; d1 = [(.16, .30), (.10, .34), (.05, .30), (0, .22), (-.04, .08), (-.08, -.04), (-.08, -.10)]; d2 = [(.20, .36), (.12, .38), (.06, .32), (0, .24), (-.05, .10), (-.10, -.02), (-.10, -.06)]
    n = by(t, [(0, tuple(REST)), (.35, tuple(up)), (1.05, tuple(up)), (1.55, tuple(d1), 2.4), (1.8, tuple(d2)), (9, tuple(d2))]); th = sst(.3, .45, t) * sst(1.25, .95, t); n = [(a + .11 * th * np.sin(t * 15 - i * .8), p + .03 * th * np.sin(t * 19 - i)) for i, (a, p) in enumerate(n)]
    h = by(t, [(0, (0, -.02, 0)), (.35, (0, -.85, 0)), (1.05, (.1, -.80, .1)), (1.55, (.25, .62, .30), 2.4), (1.8, (.28, .50, .45)), (9, (.28, .50, .45))]); h = (h[0] + .3 * th * np.sin(t * 13), h[1], h[2] + .2 * th * np.sin(t * 15)); j = by(t, [(0, (-.20,)), (.3, (.60,)), (1.1, (.62,)), (1.6, (.10,)), (2.1, (.24,)), (9, (.24,))])[0]; s = sst(1.75, 3.1, t)
    k = pose(n, h, j, (.8 * np.sin(t * 8) * sst(2.2, .4, t), .5 * np.sin(t * 7) * sst(2.2, .4, t)), (0, .1)); k['at'] = dict(Neck0=(0, -.10 * sst(1.3, 1.55, t) - 1.35 * s, .08 * sst(1.2, 1.6, t)), BendA=(0, .14 * th * np.sin(t * 12) - 1.05 * sst(1.1, 2.3, t), 0), BendB=(0, .14 * th * np.sin(t * 12 + 1.5) - .9 * sst(.9, 1.9, t), 0), Tail0=(0, .10 * th * np.sin(t * 11) - 1.1 * sst(1.4, 2.6, t), 0)); k['Tail1'] = (0, 0, .4 * th * np.sin(t * 14)); return k
CLIPS = dict(idle=(8., 24, idle), attack=(1.05, 40, attack), spit=(1.25, 40, spit), wave=(1.7, 40, wave), rise=(2.2, 30, rise), die=(3.2, 30, die))
