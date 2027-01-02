"""Kratt's animations. He is a heap of farm tools that magic jerks about, so nothing in him eases in or out like flesh: each part snaps to its next
place, knocks past it, rattles and stops dead until the next jerk, every part on a beat of its own. His feet are stilts that stab down and stay put.
His walk is calmer: it lurches from leg to leg and is stiff, but does not shake.
The wheel on his back is turned by the game (scripts/quirks.gd), so that it can keep going round from one clip to the next."""
from rig import *
PACE = 342 / 112.2   # metres a second he walks: his speed in the game over the size he is drawn at
def knock(t, a=.030, p=.085): return 0. if t <= 0 else 1 - np.exp(-t / a) * np.cos(2 * pi * t / p)   # from 0 to 1 in one jerk, past it and back
def rattle(t, a=.075, p=.066): return 0. if t <= 0 else np.exp(-t / a) * np.sin(2 * pi * t / p)
def ticks(t, T, ks, a=.030, p=.085):
    "a loop of sudden moves. ks: (when, where to), where each is a number or a tuple"
    v = A(ks[-1][1], float); w = v * 0
    for lap in (-2, -1, 0):
        for (s, b), (_, c) in zip(ks, [ks[-1]] + ks[:-1]): w = w + (A(b, float) - A(c, float)) * knock(t - s - lap * T, a, p)
    return v + w
def jerk(t, ks):
    "one pose after another. (when, pose) is a jerk; (when, pose, seconds) swings there, slow at first"
    k = ks[0][1]
    for s, b, *d in ks[1:]:
        if t > s: k = lerp(k, b, knock(t - s) if not d else min((t - s) / d[0], 1) ** 1.5)
    return k
def half(a, b, u=.5): return lerp(a, b, u)
def shiver(k, t, m):
    "every loose part trembles, each at its own rate"
    k = dict(k); w = 2 * pi * t
    for n, am, f, o in (('chestR', .035, 17, 0), ('headR', .09, 14, 1.), ('hipR', .03, 15, 2.)): q = k[n]; k[n] = (q[0] + m * am * np.sin(w * f + o), q[1] + m * am * .5 * np.sin(w * (f - 3) + o * 2), q[2] + m * am * np.sin(w * (f + 2) + o * 3))
    for n, f in (('freeL', 16), ('freeR', 13)): q = k[n]; k[n] = (q[0], q[1] + m * .03 * np.sin(w * f), q[2] + m * .03 * np.cos(w * f * .9))
    k['Yoke'] = (m * .05 * np.sin(w * 15), 0, m * .08 * np.sin(w * 18 + 1)); k['Sickle'] = (0, m * .12 * np.sin(w * 19), m * .08 * np.sin(w * 15)); k['Fork'] = (0, m * .10 * np.sin(w * 16 + 2), m * .10 * np.sin(w * 20)); k['Jaw'] = (0, k['Jaw'][1] + m * .18 * np.sin(w * 12), 0); return k
FEET = dict(footL=((.05, 0, .14), .22, 0), footR=((-.06, 0, -.16), -.30, 0))
WIDE = dict(footL=((.16, 0, .26), .30, 0), footR=((-.16, 0, -.28), -.55, .15))
def body(chestR, freeL, freeR, wheel=0., jaw=0., tilt=(.0, .10), sash=0., skirt=0., **k):
    "wheel: how far it has turned. freeL is the rake, freeR the scythe, axL and axR where their width points"
    return dict(FEET, chestR=chestR, freeL=freeL, freeR=freeR, hal=((0, 1.2, -.3), (0, 1., 0), (0, 0, 1.)), rg=0., lg=0., Wheel=(tilt[0], tilt[1], wheel), Jaw=(0, jaw + .24, 0), SashL=(0, -sash, 0), SkirtF=(0, -skirt, 0), SkirtB=(0, skirt, 0), **{'axL': (.3, .2, 1.), 'axR': (.35, -.10, 1.), 'poleL': (.9, .1, -.7), 'poleR': (-.9, .1, -.7), **k})
REST = body((.10, .30, 0), (.66, .86, .30), (-.62, .92, .22), hip=(0, -.12, -.05), hipR=(-.06, .10, 0), headR=(.04, .14, .05))
PROWL = body((.0, .52, 0), (.62, .92, .34), (-.66, .98, .06), hip=(0, -.14, -.02), hipR=(0, .20, 0), headR=(0, .10, 0), axR=(.10, .05, 1.), axL=(.2, .3, 1.), sash=.35, skirt=.16)
LOW = body((.0, .86, 0), (.50, .84, .46), (-.70, 1.16, -.16), hip=(0, -.36, .0), hipR=(0, .40, 0), headR=(0, .16, 0), axR=(.0, .45, -1.), axL=(.5, .2, .8), poleR=(-.9, .5, -.3), sash=.5, skirt=.24)   # creeping, the scythe laid back along his side
COCK = body((-.95, .16, 0), (.46, 1.04, .46), (-.82, 1.42, -.06), .0, .10, hip=(-.03, -.14, -.08), hipR=(-.55, .06, 0), headR=(-.10, .12, 0), axR=(-.5, .55, .25), poleR=(-.7, .3, -.9))
CUT = body((.62, .46, 0), (.72, .96, .02), (-.02, 1.02, .86), .0, .28, hip=(.04, -.22, .12), hipR=(.34, .16, 0), headR=(.10, .14, 0), axR=(.55, -.08, 1.), poleR=(-.9, .3, -.2), sash=-.3, **WIDE)
OVER = body((1.05, .40, 0), (.76, .96, -.10), (.34, 1.02, .66), .0, .20, hip=(.06, -.20, .08), hipR=(.60, .14, 0), headR=(.25, .14, 0), axR=(1., .0, .25), poleR=(-.8, .4, .3), sash=.2, **WIDE)
REAP0 = body((-1.25, .34, 0), (.34, 1.06, .56), (-.86, 1.10, .10), .0, .05, hip=(-.05, -.30, -.10), hipR=(-.80, .14, 0), headR=(-.05, .16, 0), axR=(-.75, .0, .55), poleR=(-.6, .6, -.8), sash=.3, **WIDE)
REAP1 = body((.0, .50, 0), (.66, 1.0, .10), (-.34, .96, .88), -.5, .40, hip=(.02, -.32, .14), hipR=(.0, .22, 0), headR=(.05, .12, 0), axR=(.05, .0, 1.), poleR=(-.9, .4, -.2), sash=-.4, skirt=.2, **WIDE)
REAP2 = body((1.20, .38, 0), (.78, 1.0, -.20), (.10, 1.00, .84), -1., .30, hip=(.07, -.26, .08), hipR=(.75, .16, 0), headR=(.35, .14, 0), axR=(.60, .0, .80), poleR=(-.8, .5, .2), sash=.2, skirt=.1, **WIDE)
REAR = body((.50, -.22, 0), (.72, 1.86, -.02), (-.72, .98, .10), .8, .55, hip=(0, -.06, -.12), hipR=(.25, -.06, 0), headR=(-.05, -.16, 0), axL=(-.7, .2, .5), poleL=(.9, .2, -.5), sash=.3)
REACH = body((-.42, .62, 0), (.26, 1.22, 1.06), (-.78, 1.02, -.16), 2.4, .65, hip=(0, -.24, .16), hipR=(-.20, .24, 0), headR=(.05, .0, 0), axL=(-1., .1, .1), poleL=(.9, .2, -.3), sash=-.5, skirt=.2, **WIDE)
HAUL = body((.55, .20, 0), (.44, 1.06, .26), (-.64, 1.00, .36), 6.2, .35, hip=(0, -.28, -.20), hipR=(.35, .02, 0), headR=(-.10, .22, 0), axL=(-.9, .1, .5), poleL=(.9, .1, -.6), sash=.5, skirt=-.1, **WIDE)
HUNCH = body((.0, .96, 0), (.24, 1.02, .50), (-.26, 1.02, .50), 1.5, .0, hip=(0, -.44, -.02), hipR=(0, .44, 0), headR=(0, .50, 0), axL=(-.6, .4, .6), axR=(.6, .4, .6), poleL=(1., .2, -.2), poleR=(-1., .2, -.2))
WHIRL = body((.0, .16, 0), (1.06, 1.40, .0), (-1.06, 1.30, .0), .0, .8, (.0, -.25), hip=(0, -.14, 0), hipR=(0, .06, 0), headR=(.0, .22, 0), axL=(.1, .2, 1.), axR=(-.72, .05, .70), poleL=(.1, 1., -.4), poleR=(-.1, 1., -.4), sash=-1.1, skirt=.75, footL=((.06, .06, .16), .5, .45), footR=((-.06, .0, -.14), -.4, .25))
def idle(t):
    "a scarecrow, dead still, until something in him twitches"
    T = 5.; k = dict(REST); h = k['headR']; tk = lambda *ks, **o: ticks(t, T, list(ks), **o)
    k['headR'] = tuple(A(h) + tk((.70, (.34, .02, .16)), (.84, (.34, .06, .30)), (1.9, (-.30, .0, -.10)), (2.75, (-.30, .10, -.34)), (2.87, (.02, .0, .04)), (4.1, (.05, .22, .0)), (4.22, (.0, .0, .0))))
    k['chestR'] = tuple(A(k['chestR']) + tk((.76, (.09, .0, .03)), (1.96, (-.12, .03, -.05)), (2.9, (.03, -.03, .02)), (4.12, (.0, .07, .0)), (4.26, (.0, .0, .0))))
    k['hip'] = tuple(A(k['hip']) + tk((1.98, (.03, -.02, 0)), (2.92, (-.015, .01, 0)), (4.12, (0, -.035, 0)), (4.28, (0, 0, 0))))
    k['freeR'] = tuple(A(k['freeR']) + tk((.80, (.0, .0, .03)), (1.3, (-.05, .07, .08)), (1.42, (-.02, .0, .02)), (3.3, (.02, .05, -.05)), (3.42, (0, 0, 0)))); k['freeL'] = tuple(A(k['freeL']) + tk((2.0, (.04, .03, .05)), (3.5, (.0, .12, .10)), (3.62, (.02, .06, .04)), (3.74, (.0, .12, .10)), (3.9, (0, 0, 0))))
    k['Jaw'] = (0, .24 + float(tk((1.00, .30), (1.08, .0), (1.16, .26), (1.24, .0), (4.14, .45), (4.3, .0), a=.02)), 0); j = sum(rattle(t - s) for s in (.72, 1.92, 2.89, 4.14, 4.25)); k['Sickle'] = (0, .16 * j, .10 * j); k['Fork'] = (0, -.12 * j, .12 * j); k['Yoke'] = (.05 * j, 0, .07 * j)
    k['SashL'] = (.05 * np.sin(t / T * 4 * pi), .03 * np.sin(t / T * 6 * pi), 0); return k
def gait(t, P, T, down, longest, v, lift, seed, far=1., low=0.):
    "down: when each foot comes down, left ones first. longest: the most it then stands still on the ground while he goes on over it"
    k = dict(P); g = np.random.default_rng(seed); land = sorted((s, side) for side in (0, 1) for s in down[side])
    for side, n, x in ((0, 'footL', 1), (1, 'footR', -1)):
        for lap in (-1, 0, 1):
            for i, s in enumerate(down[side]):
                s0 = s + lap * T; nx = (down[side] + [down[side][0] + T])[i + 1] + lap * T
                if s0 <= t < nx:
                    hold = min(longest, nx - s0 - .17); z = lambda q, s, h=hold: v * (s + h / 2 - q); wide = .03 + .03 * ((i + side) % 2)
                    if t < s0 + hold: k[n] = ((wide * x, 0, z(t, s0)), .10 * x, .0); break
                    d = nx - s0 - hold; q = t - s0 - hold; u = q / d; after = (down[side] + [down[side][0] + T, down[side][1] + T])[i + 2] + lap * T; a, b = z(s0 + hold, s0), v * min(longest, after - nx - .17) / 2; f = .25 * knock(q - .02 * d, .035, .12) + .75 * knock(q - .36 * d, .035, .12); f = f + (1 - f) * sst_(u, .70, 1.)   # folds up in one jerk, is thrown forward in the next, then stabs down
                    up = lift * sst_(u, 0, .22) * (1 - sst_(u, .72, 1.)) * (1 + .10 * np.sin(u * 22)); k[n] = ((wide * x, up, a + (b - a) * f), .10 * x, (.55 if side == 0 else .75) * sst_(u, 0, .2) * (1 - sst_(u, .55, .9)) - (.12 + .25 * side) * sst_(u, .55, .8) * (1 - sst_(u, .9, 1.))); break
    def jolts(a=.075, p=.066): return sum(rattle(t - s - l * T, a, p) * (.7 + .5 * g2) for l in (-1, 0) for (s, _), g2 in zip(land, np.random.default_rng(seed + 9).random(len(land))))
    def add(n, d): k[n] = tuple(A(k.get(n, (0, 0, 0)), float) + A(d, float))
    lean = [(s, 1 if side == 0 else -1) for s, side in land]; rnd = lambda m: g.uniform(-m, m)
    add('chestR', ticks(t, T, [(s + .012, (far * (-.27 * d + rnd(.12)), rnd(.11), far * (.19 * d + rnd(.09)))) for s, d in lean])); add('hipR', ticks(t, T, [(s, (far * .24 * d, rnd(.05), -.12 * d)) for s, d in lean]))
    dip = sum(np.exp(-(q / .05) ** 1.0) for l in (-1, 0) for s, _ in land for q in [t - s - l * T] if q > 0); add('hip', A([0, -low - .075 * dip, 0]) + ticks(t, T, [(s + .01, (.07 * d, 0, 0)) for s, d in lean])); surge = [(t - s) % T for s, _ in land]; i = int(np.argmin(surge)); step = (land[(i + 1) % len(land)][0] - land[i][0]) % T; q = surge[i] / step; z = -q if q < .45 else -.45 - (q - .45) + sst_(q, .45, .72); add('hip', (0, 0, .40 * PACE * step * (z + .1)))   # he hangs back, frozen, then lurches to catch up
    add('hip', (0, .030 * ticks(t, T, [(s + e, v_) for s, _ in land for e, v_ in ((.0, 0.), (.13, 1.))], .04, .12), 0))
    hs = sorted([(s + .035 + rnd(.02)) % T for s, _ in land] + [(s + .165 + rnd(.03)) % T for s, _ in land]); sg = [1, -1, -1, 1, 1, -1, 1, -1]
    add('headR', ticks(t, T, [(s, far * A([sg[i % 8] * g.uniform(.10, .48), rnd(.16), -sg[(i + 1) % 8] * g.uniform(.10, .46)])) for i, s in enumerate(hs)], .026, .075))
    add('freeR', ticks(t, T, [(s + .03, (rnd(.03), .04 + rnd(.07), far * .30 * d)) for s, d in lean], .035, .10)); add('freeL', ticks(t, T, [(s + .05, (rnd(.04), rnd(.10), -far * .34 * d)) for s, d in lean], .045, .13))
    j, q = jolts(), jolts(.11, .075); k['Yoke'] = (.08 * q, .05 * j, .18 * j); k['Sickle'] = (0, .34 * q, .20 * j); k['Fork'] = (0, -.28 * j, .24 * q); k['Jaw'] = (0, .30 + .22 * abs(jolts(.10, .13)) + .10 * j, 0)
    add('SashL', (.25 * q, .10 * j, 0)); add('SkirtF', (.05 * q, .10 * q, 0)); add('SkirtB', (-.05 * q, -.08 * j, 0)); return k
def settle(t, a=.085, w=15.5): return 0. if t <= 0 else 1 - np.exp(-t / a) * (np.cos(w * t) + np.sin(w * t) / a / w)   # from 0 to 1 in about a fifth of a second, a little past it and back
LEFT, RIGHT = [.0, .84, 1.62, 2.40, 3.20, 4.08, 4.84, 5.66], [.36, 1.23, 1.97, 2.80, 3.66, 4.42, 5.28, 6.02]   # when each foot comes down. He limps: no two steps are the same
WALK = 6.40
ODD = [1., .7, 1.2, .8, 1.1, .55, 1.3, .9, .6, 1.25, .75, 1.15, .5, 1., 1.35, .8]   # how far he throws himself over each foot
DIP = [.9, .2, 1.5, .0, .8, .35, .1, 1.3, .0, 1.1, .6, .0, 1.6, .25, .9, .1]           # how deep he sinks on it
NOD = [.0, 1., .0, .0, -.7, .0, 1.5, .2, .0, .0, 1.2, -.5, .0, .7, .0, .0]             # how much his head drops after it, or is thrown back
HEAD = [(.27, (.20, .05, -.20)), (1.04, (.12, -.08, -.28)), (1.33, (-.26, .14, .08)), (2.05, (-.10, -.04, .30)), (2.22, (-.20, .04, .14)), (3.02, (.04, .18, .04)), (3.41, (.32, -.06, -.10)), (4.57, (.06, .02, .32)), (5.10, (-.30, .10, -.16)), (5.38, (-.16, -.08, -.24)), (6.18, (.02, .04, .0))]   # where his head lolls, on no beat of his feet
def walk(t):
    "stiff, uneven steps. He throws his weight over each leg in turn, his body arrives after the foot, and then holds still until the next. His head lolls about on a beat of its own"
    k = dict(PROWL); hold = .37; land = sorted([(s, 1) for s in LEFT] + [(s, -1) for s in RIGHT]); T = WALK; odd = ODD
    def go(late, f, **o):   # each part goes to its next place a moment after the foot lands. f: where, from the foot and how big this step is
        ks = [(s + late, A(f(d, m), float)) for (s, d), m in zip(land, odd)]; v = ks[-1][1]; w = v * 0
        for lap in (-1, 0):
            for (s, b), (_, c) in zip(ks, [ks[-1]] + ks[:-1]): w = w + (b - c) * settle(t - s - lap * T, **o)
        return v + w
    def add(n, d): k[n] = tuple(A(k.get(n, (0, 0, 0)), float) + A(d, float))
    for down, n, x in ((LEFT, 'footL', 1), (RIGHT, 'footR', -1)):
        i = max(j for j in range(-1, 8) if (down[j] if j >= 0 else down[-1] - T) <= t); s0 = down[i] if i >= 0 else down[-1] - T; nx = down[i + 1] if i < 7 else down[0] + T; q = t - s0; far = PACE * hold / 2
        if q < hold: k[n] = ((.05 * x, .05 * sst_(q, hold - .08, hold), far - PACE * q), .10 * x, .35 * sst_(q, hold - .10, hold)); continue
        u = (q - hold) / (nx - s0 - hold); g = sst_(u, .06, .94); up = .05 * (1 - u) ** 2 + .22 * np.sin(pi * u); k[n] = (((.05 + .07 * np.sin(pi * u)) * x, up, far * (2 * g - 1)), .10 * x, .35 + .30 * np.sin(pi * min(u * 1.4, 1)) - .50 * sst_(u, .45, .95) + .15 * sst_(u, .9, 1.))
    add('hip', go(.02, lambda d, m: (.075 * d * m, 0, 0))); add('hipR', go(.0, lambda d, m: (.20 * d, 0, -.10 * d * m))); add('chestR', go(.05, lambda d, m: (-.20 * d * m, .05 * (m - 1), .15 * d * m))); add('headR', sum(((A(b) - A(c)) * settle(t - h - lap * T, .07 + .05 * (i % 3), 15.5 - 3 * (i % 2)) for lap in (-1, 0) for i, ((h, b), (_, c)) in enumerate(zip(HEAD, HEAD[-1:] + HEAD[:-1]))), A(HEAD[-1][1], float)))
    add('freeR', go(.09, lambda d, m: (0, .03 * m, .20 * d * m), a=.11, w=12.)); add('freeL', go(.11, lambda d, m: (0, .03 * m, -.22 * d * m), a=.11, w=12.))
    q = min((t - s) % T for s, _ in land); each = lambda by, late, w: sum(m * np.exp(-((r - late) / w) ** 2) for (s, _), m in zip(land, by) for r in [(t - s + .2) % T - .2]); dip = each(DIP, .09, .075); step = min((s - t) % T for s, _ in land); add('hip', (0, -.02 - .07 * dip, -.09 * max(1 - sst_(q, .0, .20), 1 - sst_(step, .0, .12)))); add('chestR', (0, .06 * dip, 0)); add('headR', (0, .17 * each(NOD, .17, .09), 0))
    sway = lambda late: sum(d * m * np.exp(-r / .16) * np.sin(2 * pi * r / .34) for (s, d), m in zip(land, odd) for r in [(t - s - late) % T] if r < 1.); a, b = sway(.03), sway(.09)   # what is tied on swings and comes to rest
    k['Yoke'] = (.03 * a, 0, .08 * a); k['Sickle'] = (0, .14 * b, .08 * b); k['Fork'] = (0, -.10 * b, .10 * b); k['Jaw'] = (0, .28 + .10 * abs(a), 0); add('SashL', (.10 * b, .05 * a, 0)); add('SkirtF', (.03 * a, .05 * b, 0)); add('SkirtB', (-.03 * a, -.05 * b, 0))
    return k
STALK = 1.18
def stalk(t): return gait(t, LOW, STALK, ([.0, .45, .74], [.17, .60, .99]), .28, PACE * 1.3, .24, 8, .6)
def attack(t):   # the blade lands at .24
    k = jerk(t, [(0, REST), (.01, half(REST, COCK, .55)), (.085, COCK), (.19, CUT, .05), (.24, OVER, .035), (.40, half(OVER, REST, .6)), (.50, REST)]); return shiver(k, t, .5 * sst_(t, .09, .17) * (1 - sst_(t, .18, .2)) + .9 * np.exp(-((t - .30) / .05) ** 2))
def reap(t):   # cranked back in three notches, then round with the sweep from .30 to .52
    k = jerk(t, [(0, REST), (.01, half(REST, REAP0, .4)), (.09, half(REST, REAP0, .75)), (.17, REAP0)]) if t < .30 else keys(t, [(.30, REAP0), (.41, REAP1, 1.3), (.52, REAP2, .8)]) if t < .52 else jerk(t, [(0, REAP2), (.62, half(REAP2, REST, .35)), (.70, half(REAP2, REST, .75)), (.77, REST)]); return shiver(k, t, .7 * sst_(t, .18, .28) * (1 - sst_(t, .29, .31)) + 1.1 * np.exp(-((t - .56) / .05) ** 2))
def slip(t): return shiver(jerk(t, [(0, REST), (.01, HUNCH), (.25, half(HUNCH, LOW, .6)), (.34, LOW)]), t, 1.2 * sst_(t, .03, .12) * (1 - sst_(t, .22, .30)))
def draw(t):   # the rake is flung out as the gust leaves at .38, then he hauls it in, heave by heave
    return shiver(jerk(t, [(0, REST), (.01, half(REST, REAR, .6)), (.11, REAR), (.28, REACH, .09), (.47, half(REACH, HAUL, .38)), (.59, half(REACH, HAUL, .70)), (.71, dict(HAUL)), (.86, half(HAUL, REST)), (.93, REST)]), t, .6 * sst_(t, .14, .27) * (1 - sst_(t, .28, .3)) + .5 * sum(np.exp(-((t - s) / .03) ** 2) for s in (.40, .50, .62, .74)))
def storm(t): return shiver(jerk(t, [(0, REST), (.01, half(REST, HUNCH, .7)), (.08, HUNCH)]), t, 2.2 * sst_(t, .03, .25))
def sst_(t, a, b): u = np.clip((t - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
# In the storm every piece comes off and flies round on its own. Each: how far out and how high it flies, where it starts on the circle, how many
# times it goes round, how fast it tumbles, and where its middle is, seen from its bone. Long sharp things fly outside, on the circle where he cuts.
STORM = 2.25
BITS = dict(Hips=(.62, .95, .3, 2.2, 5., (0, -.14, 0)), Chest=(1.02, 1.45, 3.6, 2.4, 6., (0, .02, 0)), Yoke=(1.50, 2.15, 1.9, 2.5, 7., (0, 0, 0)), Wheel=(1.72, 1.30, 5.1, 2.7, 9., (0, 0, 0)), Neck=(.50, 2.35, 0., 1.6, 1.2, (0, .20, .14)),
    Sickle=(1.95, 1.95, .8, 3.4, 13., (.12, .44, -.01)), Fork=(2.05, .85, 2.5, 3.2, 11., (-.13, .375, -.16)), **{'Hand.R': (2.25, 1.10, 4.3, 3.5, 0., (-.07, -.01, .52)), 'Hand.L': (2.10, 1.60, 1.2, 3.5, 0., (.09, -.18, .05)),
    'UpperArm.L': (1.25, 2.70, 2.2, 2.5, 8., (.17, -.19, 0)), 'UpperArm.R': (1.60, 2.55, 5.4, 2.5, 9., (-.17, -.19, 0)), 'Forearm.L': (1.35, .55, 4.9, 2.9, 10., (.14, -.16, .04)), 'Forearm.R': (1.75, 2.95, 3.3, 2.6, 9., (-.14, -.16, .04)),
    'Thigh.L': (1.15, .40, 1.5, 2.7, 8., (.02, -.26, 0)), 'Thigh.R': (1.60, .50, 3.1, 2.8, 9., (-.02, -.26, 0)), 'Shin.L': (1.00, 2.85, .9, 2.4, 8., (.01, -.26, 0)), 'Shin.R': (1.45, 1.85, 4.2, 2.6, 9., (-.01, -.26, 0)),
    'Foot.L': (1.30, .95, 5.9, 2.9, 7., (0, -.05, .08)), 'Foot.R': (1.90, .40, 5.7, 3.1, 8., (0, -.08, .08))})
GRIP = {s: np.stack([[x * .654, -.723, .224], [-x * .075, .232, .97], [-x * .753, -.651, .098]], 1) for s, x in (('L', 1), ('R', -1))}   # along the arm, along the tool, and off its face
TURN0 = np.array([.3, .8, .5]) / np.linalg.norm([.3, .8, .5])
def whirl(t):
    u = t / STORM; out = {}; k = dict(lerp(HUNCH, WHIRL, sst_(t, 0, .25)) if t < STORM * .5 else lerp(WHIRL, REST, sst_(t, STORM - .5, STORM - .15)))
    for i, (n, (r, y, a, laps, tum, mid)) in enumerate(BITS.items()):
        late = .10 * ((i * .618) % 1); w = sst_(t, late, late + .24) * (1 - sst_(t, STORM - .48 + late, STORM - .22 + late)); grow = .55 + .45 * sst_(t, .0, .50)
        b = a - laps * 2 * pi * u - .35 * np.sin(u * 2 * pi); rr = r * grow * (1 + .07 * np.sin(t * 5 + i * 2)); yy = y * (.75 + .25 * grow) + .16 * np.sin(t * 4.2 + i * 1.7); at = np.array([rr * np.sin(b), yy, rr * np.cos(b)]); face_ = turn(b)
        if n == 'Hand.R': m = face_ @ np.stack([[0, 0, 1.], [-1, 0, 0], [0, 1, 0]], 1) @ GRIP['R'].T   # the scythe lies flat and its point leads
        elif n == 'Hand.L': m = face_ @ np.stack([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]], 1) @ GRIP['L'].T   # the rake's teeth lead
        elif n == 'Neck': m = turn(.5 * np.sin(t * 5.2), .15 + .2 * np.sin(t * 6.1), .30 * np.sin(t * 4.3))   # the head always looks where he is going
        elif n == 'Wheel': m = face_ @ turn(0, pi / 2 - .35, 0) @ turn(0, 0, tum * t)
        else: ax = Ro.from_euler('YX', [i * 2.4, i * 1.1]).apply(TURN0); m = face_ @ Ro.from_rotvec(ax * (tum * t + i)).as_matrix()
        out[n] = (at, m, w, np.array(mid, float))
    k['loose'] = out; return k
DROOP = body((.0, .92, .10), (.46, .62, .30), (-.50, .64, .26), .0, .5, hip=(.03, -.34, -.03), hipR=(0, .30, .05), headR=(.10, .95, .30), axR=(-.85, .45, .30), poleL=(.9, .4, -.5), poleR=(-.9, .4, -.5), footL=((.14, 0, .14), .45, 0), footR=((-.14, 0, -.10), -.5, 0))
TRY = half(DROOP, REST, .45)
def stun(t):
    "hung up by the strings: he sags, jerks half upright, and drops again"
    T = 1.2; u = float(ticks(t, T, [(.0, 0.), (.50, .55), (.62, 1.), (.90, .35)], .035, .10)); k = lerp(DROOP, TRY, u); h = k['headR']; w = t / T * 2 * pi; k['headR'] = tuple(A(h) + ticks(t, T, [(.05, (.5, 0, .2)), (.33, (-.1, .1, -.3)), (.55, (-.5, -.1, -.1)), (.93, (.1, .1, .35))], .05, .14)); k['freeL'] = tuple(A(k['freeL']) + [0, 0, .10 * np.sin(w)]); k['freeR'] = tuple(A(k['freeR']) + [0, 0, -.12 * np.sin(w + .6)]); return shiver(k, t, .8 * sum(np.exp(-((t - s) / .05) ** 2) for s in (.06, .54, .66, .94, 1.26)))
# When the magic leaves him he falls apart. Each: where its middle comes to rest, how it lies, and when it gives way.
FLAT = turn(0, pi / 2, 0)
HEAP = {'Foot.L': ((.30, .07, .34), turn(.9), .0), 'Foot.R': ((-.34, .08, -.10), turn(-1.2, 0, 1.4), .0), 'Shin.L': ((.44, .05, .10), turn(.8) @ FLAT, .02), 'Shin.R': ((-.48, .05, .22), turn(-.5) @ FLAT, .02), 'Thigh.L': ((.16, .06, -.34), turn(1.9) @ FLAT, .06), 'Thigh.R': ((-.22, .06, .44), turn(-1.3) @ FLAT, .05),
    'Hips': ((.02, .20, .02), turn(.4, 1.2, .2), .10), 'Chest': ((-.06, .20, -.40), turn(2.5) @ FLAT, .14), 'Yoke': ((.02, .28, .36), turn(.35, .5, .12), .16), 'UpperArm.L': ((.62, .05, -.22), turn(2.3) @ FLAT, .14), 'UpperArm.R': ((-.70, .05, -.14), turn(.6) @ FLAT, .15), 'Forearm.L': ((.80, .05, .20), turn(-.4) @ FLAT, .12), 'Forearm.R': ((-.78, .05, .40), turn(1.2) @ FLAT, .11),
    'Hand.L': ((.74, .07, .58), turn(.7, 0, pi / 2) @ np.stack([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]], 1) @ GRIP['L'].T, .10), 'Hand.R': ((-.52, .06, .86), turn(-.3) @ np.stack([[0, 0, 1.], [-1, 0, 0], [0, 1, 0]], 1) @ GRIP['R'].T, .10), 'Neck': ((.10, .30, .62), turn(.25, .80, .10), .20), 'Sickle': ((.46, .06, .84), turn(1.1, .3, 1.45), .22), 'Fork': ((-.30, .06, -.72), turn(2.8) @ turn(0, 1.5, 0), .22)}
def die(t):
    k = jerk(t, [(0, REST), (.01, TRY), (.08, DROOP)]); out = {}; t = t - .09
    for i, (n, ((x, y, z), m, late)) in enumerate(HEAP.items()):
        q = t - late; fall = .22 + .55 * late; u = np.clip(q / fall, 0, 1) ** 2; b = q - fall; hop = 0. if b <= 0 else .16 * np.exp(-b * 5) * abs(np.sin(b * 11 + .001)); roll = Ro.from_euler('YXZ', [.3 * np.sin(i * 2.), .5 * np.sin(i * 1.3), .5 * np.cos(i * 1.7)]).as_rotvec() * (0. if b <= 0 else np.exp(-b * 6) * np.cos(b * 11)) * (n != 'Neck'); tw = .10 * rattle(b, .18, .14) * (n == 'Neck')
        out[n] = (A([x, y + hop * (n != 'Neck'), z]), Ro.from_rotvec(roll).as_matrix() @ turn(0, tw, tw) @ m, u, A(BITS[n][5], float))
    q = t - .08; u = np.clip(q / .26, 0, 1) ** 2; far = 1.15 * (1 - np.exp(-max(q - .1, 0) * 2.6)); a = .9; over = sst_(q, .45, .80); w = max(q - .80, 0); lie = pi / 2 * over - .16 * np.exp(-w * 5) * abs(np.sin(w * 15)) * (w > 0)   # the wheel rolls off by itself, leans, and drops
    out['Wheel'] = (A([.35 + far * np.sin(a), .47 * np.cos(lie) + .05, -.30 - far * np.cos(a) * .6]), turn(pi / 2 - a + .5 * far) @ turn(0, lie, 0) @ turn(0, 0, -far / .47), u, A([0, 0, 0.])); k['loose'] = out; return k
GLOAT = body((.06, .16, 0), (.58, 1.30, .36), (-.62, 1.42, .14), .0, .10, hip=(0, -.10, .0), hipR=(0, .06, 0), headR=(-.16, .06, .0), axL=(-.3, .9, .5), poleL=(1., -.5, -.3), axR=(1., .1, .1), poleR=(-.9, -.9, -.2))
def streak(t):   # the scythe comes up over him like a moon, his jaw claps with laughter, and his head goes over on its neck, notch by notch, as an owl's does
    k = jerk(t, [(0, HUNCH), (.01, half(HUNCH, GLOAT, .5)), (.14, GLOAT)]); s = t - .8; on = sst_(t, .14, .3); tk = lambda *ks, **o: ticks(s, 2., list(ks), **o) * on
    k['headR'] = tuple(A(k['headR']) + tk((.06, (.10, .0, -.30)), (.46, (.16, .0, .30)), (.62, (.10, .03, .62)), (.78, (.02, .0, .98)), (1.40, (.06, .06, .40)), (1.52, (-.16, .0, -.16)), (1.80, (-.10, .05, -.30)))); k['chestR'] = tuple(A(k['chestR']) + tk((.10, (.08, .0, .06)), (.80, (-.05, .03, -.08)), (1.54, (.0, .0, .0))))
    k['freeR'] = tuple(A(k['freeR']) + tk((.12, (.02, .05, .0)), (.84, (-.02, .0, .04)), (1.56, (.0, .02, .0)))); k['freeL'] = tuple(A(k['freeL']) + tk((.16, (.0, .0, .0)), (.50, (-.03, .09, .06)), (.66, (.0, .03, .02)), (.82, (-.03, .09, .06)), (1.58, (.02, .02, .0))))
    k['Jaw'] = (0, .16 + .30 * on * abs(np.sin(pi * s * 4.)) * (.55 + .45 * np.cos(pi * s)), 0); j = sum(rattle(s % 2 - q) for q in (.08, .48, .80, 1.54)) * on; k['Sickle'] = (0, .20 * j, .14 * j); k['Fork'] = (0, -.16 * j, .16 * j); k['Yoke'] = (.05 * j, 0, .09 * j); k['SashL'] = (.05 * np.sin(pi * s), .04 * np.sin(2 * pi * s), 0); return k
CLIPS = dict(idle=(5., 40, idle), walk=(WALK, 60, walk), stalk=(STALK, 60, stalk), attack=(.62, 60, attack), ability_q=(.84, 60, reap), ability_w=(.50, 60, slip), ability_e=(1.02, 60, draw), ability_r=(.25, 60, storm), whirl=(STORM, 40, whirl), stun=(1.2, 60, stun), streak=(2.8, 40, streak), die=(1.6, 60, die))
