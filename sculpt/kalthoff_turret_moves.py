"""How Kalthoff's turret moves: by clockwork. Its wheels go round in steps, a tick at a time, and the plumb bob under it keeps swinging. Nobody reloads it: after each shot the spring turns the wheels
and the next ball drops in by itself. "plant" is its legs falling open and biting into the ground, "die" is the spring letting go of everything at once.
An attack starts as the shot leaves, as the towers' do, because the wind-up before it is "aim"."""
from rig import *
from kalthoff_turret import leg, SPREAD
S = lambda t, T, n=1, o=0.: np.sin(2 * pi * n * t / T + o)
def tick(t, n):
    "turns in n steps a second: a quick jump, a small bounce back, and a rest"
    i = np.floor(t * n); u = t * n - i; return i + sst(0, .22, u) + .10 * np.sin(np.clip((u - .22) / .3, 0, 1) * pi)
def pop(t, a, b): return np.clip(t / a, 0, 1) * np.exp(-np.maximum(t - a, 0) / b)
def wheels(a, key=None): return dict(GearA=(0, a, 0), GearB=(0, -a * 1.3, 0), Drum=(0, a * .5, 0), Key=(0, 0, a * .35 if key is None else key))
def legs(f, each=(1, 1, 1)):
    "f: 0 as it stands, 1 folded together, less than 0 further apart"
    o = {}
    for i, s in enumerate(SPREAD):   # each turns about the line across it
        ax = A([np.cos(s), 0, -np.sin(s)]); o['Leg%d' % i] = tuple(Ro.from_rotvec(ax * f * each[i]).as_euler('YXZ'))
    return o
def sag(k, y, z=0.): k.setdefault('at', {}); k['at'] = dict(k['at'], Stand=(0, y, 0), Swivel=(0, y, z)); return k

def idle(t):   # it looks slowly from side to side, and ticks
    T = 8.; st = tick(t, 2); a = st * 2 * pi / 16; y = .34 * keys(t, [(0, (0,)), (1.2, (1,)), (2.8, (1,)), (5.2, (-1,)), (6.8, (-1,)), (8, (0,))])[0]; j = np.exp(-((t * 2) % 1) * 9) * .006
    return dict(wheels(a * 4, a), Swivel=(y, 0, 0), Gun=(0, .03 * S(t, T, 2, .6) + j, 0), Dog=(0, -.10 - .02 * S(t, T, 8), 0), Bob=(0, .10 * S(t, T, 6), .05 * S(t, T, 6, 1.2)))
def aim(t): u = keys(t, [(0, (0,)), (.16, (1.1,)), (.24, (1,)), (9, (1,))])[0]; return dict(wheels(-.9 * u), Dog=(0, -.10 - .42 * u, 0), Gun=(0, .05 * u, 0), at=dict(Gun=(0, 0, -.012 * u)), Bob=(0, .06 * np.sin(t * 20), 0))
def attack(t):   # the kick runs back along the barrel and down into the hind leg, then the wheels spin and cock it again
    a = pop(t, .025, .070); b = a * np.cos(max(t - .025, 0) * 30); sp = sst(.10, .40, t) ; w = -.9 * (1 - sp) + 2 * pi * sp * 1.; dog = .62 * sst(0, .02, t) * (1 - sst(.16, .34, t)) - .52 * sst(.16, .34, t)
    k = dict(wheels(w, -.315 + (.315 + pi) * sp), Dog=(0, dog, 0), Gun=(0, -.13 * a + .05 * (1 - sst(0, .1, t)) + .05 * sst(.3, .45, t), 0), Bob=(0, .35 * np.sin(t * 15) * np.exp(-t * 4), 0)); k['at'] = dict(Gun=(0, 0, -.075 * b), Swivel=(0, -.010 * a, -.010 * a), Stand=(0, 0, 0)); k.update(legs(-.030 * a, (1, 1, 1.6))); return k
def plant(t):   # set down folded, it drops its legs, bites into the ground, and the gun comes up
    f = keys(t, [(0, (.46,)), (.12, (.46,)), (.34, (-.05,), 2.), (.42, (.02,)), (.52, (0,)), (9, (0,))])[0]; l = leg(0); h = l.a[1] - l.b[1]; L = l.L; r0 = np.arccos(h / L); y = L * (np.cos(max(r0 - f, 0)) - np.cos(r0)); up = keys(t, [(0, (.95,)), (.34, (.95,)), (.56, (-.14,)), (.70, (.04,)), (.80, (0,)), (9, (0,))])[0]
    k = dict(wheels(6 * sst(.2, .8, t) ** 1.5 - 6), Swivel=(0, 0, 0), Gun=(0, up, 0), Dog=(0, -.10 * sst(.5, .8, t) + .35 * (1 - sst(.5, .8, t)), 0), Bob=(0, .5 * np.sin(t * 13) * np.exp(-t * 2.5) * sst(0, .1, t), 0)); k.update(legs(f)); return sag(k, y)
def die(t):   # the spring goes: the wheels race, the key flies round, the head jumps, and then the legs give way one after the other
    g = sst(.34, .62, t); e = t - .62; b = abs(np.sin(e * 16)) * np.exp(-e * 8) * (e > 0); rat = np.sin(t * 90) * sst(0, .05, t) * sst(.36, .26, t); race = 26 * (1 - np.exp(-3.2 * t)); hop = .05 * np.sin(pi * np.clip((t - .22) / .16, 0, 1))
    k = dict(wheels(race, race * 1.1), Swivel=(.10 * rat + .55 * g, .10 * g, -.34 * g + .05 * b), Gun=(0, .06 * rat - .25 * np.sin(pi * np.clip((t - .2) / .2, 0, 1)) + .52 * sst(.40, .74, t) - .10 * b, 0), Dog=(0, .9 * sst(.1, .2, t), 0), Bob=(0, 1.42 * g, .25 * g)); k.update(legs(-.86 * g, (1., .80, .92))); k['at'] = dict(Swivel=(.02 * g, hop - .300 * g ** 1.6 + .03 * b, 0), Stand=(0, hop - .300 * g ** 1.6 + .03 * b, 0), GearA=(.03 * g, 0, 0)); return k
CLIPS = dict(idle=(8., 30, idle), aim=(.30, 30, aim), attack=(.60, 60, attack), plant=(.90, 60, plant), die=(1.3, 60, die))
