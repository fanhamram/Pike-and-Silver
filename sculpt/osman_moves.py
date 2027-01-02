"""Osman's animations. He was an officer of the Sultan's household for thirty years, has been dead for longer, and is proud of both.
He holds himself as the efe of western Anatolia do in the zeybek, and as the janissaries' own band did when it marched: the body always upright, the chest out, the chin up,
the eyes straight ahead, nothing hurried. Standing, he has one fist on his hip and his bow upright beside him like a staff. He does not breathe; what moves of itself is the
cloth and the plume, and now and then his bones, which settle with a rattle that runs up him from the hips.
He never runs, he walks: long, straight-legged steps that come down on the heel, one foot always on the ground, his shoulders rolling over each step and his free arm swinging
wide. The walk is a real man's swagger, measured (human.py), its steps made longer and the rest of him held straighter. Every other move is a drill: it starts sharply, arrives exactly,
and stops dead, and only then the bones catch up. He shoots as Ottoman archers did, and as the measured ones do: side on, the bow arm straight, the string hooked by the thumb and
brought to the jaw with the elbow high, and at the loose the string hand flies back and open. The next arrow comes from the flat quiver at his right hip. Stunned, his joints go
slack. Dying, he simply comes apart: nothing was holding him up but the will to stand."""
from types import SimpleNamespace
from rig import *
from osman import S
from common import joints
import human
MAN = human.Body(S); 
J = joints(S); UP = J['hips'][1] - .98; C0 = A([0, 1.29, 0.])
ql_ = Limb((-.215, 1.045, -.030), (-.285, .600, -.205)); QUIVER = (tuple(ql_.at(-.42, .01, 0)), tuple(ql_.y))

def st(chestR, g, up, d, pull=.0, r=None, arrow=2., **k):
    "a pose. Everything is given in the body's own space, as if the chest were not turned: g, where the left hand holds the bow; up, which way its top points; d, where it aims. r: the right hand, unless it is on the string"
    c = turn(*chestR); l = lambda v: tuple(c.T @ A(v, float)); at = lambda v: tuple(c.T @ (A(v, float) - C0) + C0); d = nrm(A(d, float)); up = A(up, float); up = nrm(up - d * (up @ d)); on = r is None; r = A(g, float) - d * (.115 + pull) if on else r
    o = dict(chestR=chestR, hal=(at(g), l(up), l(d)), rg=0., lg=0., freeR=at(r), draw=pull if on else 0., arrow=arrow, hip=(0, 0, 0), hipR=(0, 0, 0), headR=(0, 0, 0), footL=((.0, 0, .04), .22, 0), footR=((.0, 0, -.04), -.30, 0), quiver=QUIVER)
    o.update(k); o['poleL'], o['poleR'], o['axR'], o['held'] = [l(k.get(n, v)) for n, v in (('poleL', (.7, -.6, -.3)), ('poleR', (-.8, -.2, -.6)), ('axR', tuple(up + A([-.25, 0, .15])) if on else (0, .3, 1.)), ('held', (.35, -.45, .8)))]; return o
# at ease: his fist on his hip, his weight on one leg and the other foot set out before him, the bow upright at his side like a staff, his chin up
STAND = st((-.10, -.10, .025), (.465, .985, .170), (-.10, 1., -.08), (.45, .0, 1.), r=(-.300, 1.060, .040), arrow=0., axR=(-.25, .35, .9), poleR=(-1., .1, -.35), poleL=(.9, -.3, -.4), hip=(-.045, .0, .0), hipR=(.06, .03, -.05), headR=(.04, -.07, 0), footL=((.05, 0, .17), .42, 0), footR=((.01, 0, -.05), -.34, 0))
LOOK = dict(STAND, headR=(.66, -.10, .02), chestR=(.06, -.11, .02))
SIDE = dict(footL=((-.05, 0, .20), .20, 0), footR=((.0, 0, -.20), -1.05, 0))
READY = st((-.78, -.03, 0), (.185, 1.225, .56), (-.42, 1., .06), (.0, -.30, 1.), pull=.05, hip=(0, -.035, -.01), hipR=(-.60, .02, 0), headR=(-.10, -.04, 0), **SIDE)
RAISE = st((-.98, -.05, 0), (.150, 1.66, .62), (-.16, 1., -.10), (.0, .12, 1.), pull=.16, hip=(0, -.045, -.03), hipR=(-.74, .0, 0), headR=(-.06, -.03, 0), poleR=(-.9, .35, -.5), poleL=(.8, -.5, 0), **SIDE)
FULL = st((-1.16, -.02, .02), (.120, 1.520, .78), (-.12, 1., .02), (.0, .0, 1.), pull=.50, hip=(0, -.065, -.01), hipR=(-.86, .0, 0), headR=(-.04, .02, .05), poleR=(-.5, .42, -1.), poleL=(.8, -.5, 0), **SIDE)
def loosed(P, back=(-.50, 1.60, -.50), lift=.012): g = A(P['hal'][0]); return dict(P, draw=0., arrow=0., freeR=tuple(turn(*P['chestR']).T @ (A(back) - C0) + C0), axR=tuple(turn(*P['chestR']).T @ A([-.3, .9, .35])), chestR=(P['chestR'][0] - .07, P['chestR'][1] - .03, P['chestR'][2]), hal=(tuple(g + turn(*P['chestR']).T @ A([.02, lift, .03])),) + P['hal'][1:])
LOOSE = loosed(FULL)
FETCH = st((-.62, .08, .0), (.20, 1.25, .54), (-.40, 1., .05), (.0, -.28, 1.), r=(-.245, 1.245, .015), arrow=0., axR=(-.35, .55, .75), poleR=(-1., .5, -.55), hip=(-.01, -.06, -.02), hipR=(-.52, .03, 0), headR=(-.10, .10, .0), **SIDE)
CARRYIN = dict(FETCH, arrow=1.)
NOCK = dict(READY, arrow=2.)
# Q: the bow goes up as an officer's sword does, and he and his archers shoot at the sky as one
ORDER = st((-.86, -.16, .0), (.10, 1.90, .50), (-.10, .95, -.30), (.0, .45, .9), pull=.10, hip=(0, .0, -.03), hipR=(-.62, -.03, 0), headR=(-.08, -.16, 0), poleR=(-.9, .3, -.4), poleL=(.8, -.4, 0), footL=((-.05, .0, .17), .20, 0), footR=((.0, 0, -.17), -1.0, 0))
SKY = st((-1.16, -.40, .02), (.12, 1.93, .56), (-.12, .60, -.78), (.0, .78, .62), pull=.46, hip=(0, -.05, .01), hipR=(-.86, -.10, 0), headR=(-.04, -.40, .05), poleR=(-.5, .1, -1.), poleL=(.8, -.5, 0), footL=((-.05, 0, .25), .16, 0), footR=((.0, 0, -.22), -1.10, .0))
# E: an open claw to the ground, and up with what it has taken hold of
REACH = st((.36, .44, -.05), (.36, 1.10, .06), (-.25, 1., -.35), (.5, .1, .8), r=(-.06, .78, .56), arrow=0., axR=(.9, .1, .3), poleR=(-.9, -.1, .2), hip=(.02, -.24, .05), hipR=(.20, .12, 0), headR=(.02, .24, 0), footL=((.0, .0, -.20), .35, .0), footR=((-.02, 0, .26), -.15, 0))
HEAVE = st((-.10, -.20, .06), (.40, 1.12, .0), (-.25, 1., -.35), (.5, .1, .8), r=(-.34, 1.78, .40), arrow=0., axR=(.9, .25, .1), poleR=(-1., -.2, .2), hip=(-.01, .0, -.02), hipR=(-.02, -.05, 0), headR=(.02, -.10, 0), footL=((.0, .0, -.18), .35, .1), footR=((-.02, 0, .22), -.15, 0))
# R: a fist to the sky, and down on one knee as the staff goes in
CALLUP = st((.10, -.22, .0), (.42, 1.10, .02), (-.20, 1., -.30), (.5, .1, .8), r=(-.20, 2.10, .10), arrow=0., axR=(.1, .9, .2), poleR=(-1., .1, .2), hip=(0, .03, .0), hipR=(.05, -.04, 0), headR=(.0, -.34, 0), footL=((.0, 0, -.06), .30, .15), footR=((.0, 0, .06), -.30, .15))
PLANT = st((.12, .42, .0), (.45, 1.02, -.02), (-.25, 1., -.40), (.5, .1, .8), r=(-.17, .96, .56), arrow=0., axR=(.0, 1., .1), poleR=(-.9, .1, .1), hip=(.0, -.50, .06), hipR=(.08, .10, 0), headR=(.0, .18, 0), footL=((.02, 0, .32), .20, 0), footR=((-.02, .03, -.42), -.10, 1.25))
RISEN = st((-.05, -.10, .0), (.42, 1.04, .08), (-.10, 1., -.25), (.4, .1, .9), r=(-.44, 1.20, .30), arrow=0., axR=(.9, .2, .4), poleR=(-.9, -.5, .0), hip=(0, -.02, .0), hipR=(-.02, -.03, 0), headR=(.0, -.12, 0), footL=((.0, 0, .12), .20, 0), footR=((.0, 0, -.14), -.40, 0))
SLACK = st((.08, .34, .06), (.335, .935, .20), (-.35, .9, .35), (.45, -.35, .8), r=(-.315, .945, .14), arrow=0., axR=(0., .3, 1.), poleR=(-.5, .0, -.9), poleL=(.5, 0, -.9), hip=(0, -.14, .0), hipR=(.05, .05, 0), headR=(.10, .50, .24), footL=((.03, 0, .12), .45, 0), footR=((-.03, 0, -.10), -.55, 0))
HITUP = st((-.30, -.30, .05), (.44, 1.36, .22), (-.35, 1., .0), (.3, .2, .9), r=(-.52, 1.46, .12), arrow=0., axR=(.2, .6, .8), poleR=(-1., -.3, -.2), hip=(0, .02, -.06), hipR=(-.15, -.12, 0), headR=(-.10, -.42, .10), footL=((.0, 0, .16), .2, 0), footR=((.0, 0, -.16), -.5, .1))
DROP = dict(SLACK, hip=(0, -.66, .03), hipR=(.05, .10, 0), chestR=(.05, .22, -.04), headR=(.0, .50, -.10), freeR=(-.36, .96, .16), footL=((.02, .03, -.38), .15, 1.45), footR=((-.02, .03, -.42), -.2, 1.45))
HEAP = dict(DROP, hip=(.03, -.93, .06), hipR=(.20, .62, .10), chestR=(.35, 1.36, .22), headR=(.4, 1.5, .3), freeR=(-.50, 1.34, .34), axR=(.9, .3, 0), footL=((.10, .03, -.48), .5, 1.50), footR=((-.10, .03, -.46), -.55, 1.50))

def puff(t, at, a, w): return a * np.exp(-((t - at) / w) ** 2)
def add(k, n, *d): k[n] = tuple(x + y for x, y in zip(k.get(n, (0, 0, 0)), d))
def go(t, *ks): return sum(a * sst(s, s + d, np.float64(t)) for s, d, a in ks)
def swing(t, at, a, f=1.5, fade=3.2): return a * np.exp(-(t - at) * fade) * np.sin((t - at) * 2 * pi * f) if t > at else 0.
def rattle(k, t, at, a, f=13., fade=9.):
    "the bones catching up after he has stopped: it starts at the hips and runs up to the head"
    for n, lag, s in (('hipR', 0, .35), ('chestR', .035, .8), ('headR', .075, 1.5)):
        u = t - at - lag
        if u > 0: e = s * a * np.exp(-u * fade); add(k, n, e * np.sin(u * 2 * pi * f), .6 * e * np.sin(u * 2 * pi * f * 1.17 + 1), .8 * e * np.sin(u * 2 * pi * f * .87 + 2))
    return k
def knees(k):
    "where the knees and the middles of the shins are, seen from the hips"
    R, X = dict(Hips=turn(*k.get('hipR', (0, 0, 0)))), dict(Hips=J['hips'] + A(k.get('hip', (0, 0, 0)), float)); out = []; me = SimpleNamespace(J={})
    for s, x in (('L', 1), ('R', -1)):
        n = [b + s for b in ('T', 'K', 'F')]; me.J.update(zip(n, [J[b] * [x, 1, 1] for b in ('thigh', 'knee', 'ankle')])); fp, yaw, _ = k['foot' + s]; X[n[0]] = X['Hips'] + R['Hips'] @ (me.J[n[0]] - J['hips']); Rig.limb(me, R, X, n, A(fp, float) + me.J[n[2]], A([.12 * x, 0, 1.]), A([0, 0, 1.])); a, b = [R['Hips'].T @ (X[i] - X['Hips']) for i in n[1:]]; out += [a, a + (b - a) * .5]
    return out
def dress(k, veil=(0, 0), back=0., sway=0., wide=0., clink=0.):
    "the coat's skirts lie on whichever leg pushes them. veil: the flap of his cap, and his plume, which is lighter and bends the other way, being above and not below; clink: the sabre and the quiver"
    f, b, o = [0., 0.], [0., 0.], [0., 0.]
    for i, p in enumerate(knees(k)):
        s = i // 2; d = max(.02 - p[1], .10); lean = lambda q, rest: max(np.arctan2(q + .125 - .15, d) - np.arctan2(rest - .15, d), 0.); f[s] = max(f[s], lean(p[2], (.185, .215)[i % 2])); b[s] = max(b[s], lean(-p[2], (.235, .28)[i % 2])); o[s] = max(o[s], lean(p[0] * (1 - 2 * s), (.255, .265)[i % 2]))
    c = k['chestR']; v, w = veil; hang = lambda x: (0, -c[1] + .9 * back + .5 * v * (v > 0), -c[2] * .8 + sway * 1.2 + .06 * x + x * wide); up = (w * .5, -.55 * v + .03, -.5 * w)
    return dict(k, plume=veil, Feather=(w * .2, .35 * up[1], .5 * up[2]), FeatherMid=up, FeatherTip=(w * .3, -1.0 * v, -.5 * w), SleeveL=hang(1), SleeveR=hang(-1), SashR=(0, -f[1] * .95 + .4 * back * (f[1] < .2), sway * 1.1), SkirtL=(0, .8 * b[0] + .4 * back, .8 * o[0] + wide + sway * .6), SkirtR=(0, .8 * b[1] + .4 * back, -.8 * o[1] - wide + sway * .6), SkirtB=(0, .85 * max(b) + .8 * back, sway * .7), SkirtBT=(0, .7 * back, sway * .6), Blade=(.10 * clink, .5 * clink, .15 * clink), Quiver=(0, .45 * clink, -.12 * clink))

def idle(t):   # he looks along his post, once to the left, as if it were all his; his bones settle, and his chin goes up again
    T = 7.; w = t / T * 2 * pi; a = go(t, (1.5, .70, 1.), (3.5, .70, -1.)); k = lerp(STAND, LOOK, a); k = rattle(k, t, 2.20, .010); k = rattle(k, t, 4.20, .010); s = t - 5.1
    if 0 < s < 1.5: k = rattle(k, t, 5.1, .050, 11., 4.2); add(k, 'hip', 0, .008 * np.sin(s * 70) * np.exp(-s * 5), 0); add(k, 'headR', 0, -.10 * sst(.55, .80, s) * sst(1.5, 1.1, s), .12 * sst(0, .08, s) * sst(.85, .55, s)); add(k, 'chestR', 0, -.05 * sst(.55, .85, s) * sst(1.5, 1.1, s), 0)   # a rattle from the hips up, and then he draws himself up
    return dress(k, (.045 * np.sin(w * 2) + .02, .06 * np.sin(w * 3 + 1) + .25 * (swing(t, 1.8, -.3, 1., 2.5) + swing(t, 3.8, .3, 1., 2.5))), back=.03 * np.sin(w * 2 + .6), sway=.035 * np.sin(w * 3), clink=swing(t, 5.12, .12, 5., 4.))
def ready(t):
    w = t / 1.6 * 2 * pi; k = dict(READY); add(k, 'hip', .010 * np.sin(w), .007 * np.cos(2 * w), 0); add(k, 'chestR', .020 * np.sin(w), 0, 0); add(k, 'headR', -.02 * np.sin(w), 0, 0); k = rattle(k, (t + .8) % 1.6, .8, .010); return dress(k, (.05 * np.sin(w), .05 * np.cos(w)), sway=.03 * np.sin(w + .5), back=.03 * np.cos(w))
WALK = .64; LONG = 1.30   # seconds for two steps, and how much longer they are than the measured man's. He covers more ground than any walk does, so his feet slide a little
CARRY = st((0, -.10, 0), (.440, 1.02, .20), (-.12, 1., -.22), (.30, .10, 1.), r=(-.30, 1.1, .2), arrow=0., poleL=(.9, -.3, -.5), headR=(0, 0, 0))
HOLD = .53   # the share of the time that each foot is on the ground; it was .67 for him, who was in no hurry
def sole(u, side):
    "one measured foot, u of the way through two steps, with its time on the ground cut short"
    o = 0. if side == 'L' else .5; u = (u - o + .02) % 1; v = .93 + (u / HOLD * .68 if u < HOLD else .68 + (u - HOLD) / (1 - HOLD) * .32); q = [human.at('swagger', (v + e + o) % 1) for e in (-.02, 0, .02)]; return [sum(x[n + side] for x in q) / 3 for n in ('foot', 'feet')]
def walk(t):   # heel, straight leg, and the whole man carried over it
    u = t / WALK; ph = 2 * pi * u; p, m = human.at('swagger', u), human.still('swagger'); q = dict(p)
    for s in 'LR': f, e = sole(u, s); q['foot' + s] = A([f[0] * .55 + (.085 if s == 'L' else -.085), .02 + (f[1] - .02) * .62, f[2] * LONG - .035]); q['feet' + s] = A([e[0], e[1] * .85, 0])
    k = dict(CARRY); k.update(MAN.legs(q, wide=1.)); roll = p['chestR'] - m['chestR']; n = np.cos
    k['hip'] = (.018 * np.sin(ph), -.034 - .038 * n(2 * ph - .30), 0); k['hipR'] = (-.20 * n(ph), .05, .045 * np.sin(ph)); c = (.62 * roll[0] + .10 * n(ph), -.115 + .020 * n(2 * ph + .6), .42 * roll[2]); g, y, d = CARRY['hal']; M = turn(*c).T; k['chestR'] = c
    sw = np.sin(ph - .9); k['hal'] = ((g[0] + .015 * sw, g[1] + .020 * n(2 * ph), g[2] + .15 * sw), tuple(M @ turn(.0, -.10 * sw, 0) @ turn(*CARRY['chestR']) @ A(y)), tuple(M @ turn(*CARRY['chestR']) @ A(d)))   # the bow goes with him like a staff
    a = n(ph - .25); k['freeR'] = (-.455 - .035 * n(2 * ph), 1.005 + .060 * max(a, 0) + .035 * max(-a, 0), .075 + .33 * a); k['poleR'] = (-.75, -.15, -.75); k['axR'] = (.10, .45, 1.)   # his right arm swings against his right leg
    k['headR'] = (.12 * c[0], -.075 + .018 * n(2 * ph + 1.2), .10 * c[2]); hit = (u * 2 + .96) % 1; k = rattle(k, hit * WALK / 2, 0., .012, 15., 14.)
    return dress(k, (.20 + .10 * n(2 * ph + 2.2), .16 * np.sin(ph - .6)), back=.17 + .08 * n(2 * ph + 2.4), sway=.10 * np.sin(ph - .5), wide=.04, clink=.08 * np.sin(2 * ph + 1.2))
def nocking(a, z):
    "fetches the next arrow: to the quiver, out, and onto the string"
    d = z - a; return [(a, None), (a + .36 * d, FETCH, .8), (a + .62 * d, CARRYIN), (z, NOCK)]
def shoot(t, full, loose, T, free, hold, before):
    n = nocking(free + hold, T); n[0] = (n[0][0], loose); return keys(t, before + [(free, full), (free + .020, loose, .6)] + n)
def attack(t):   # the arrow leaves at .22
    k = shoot(t, FULL, LOOSE, .84, .22, .14, [(0, READY), (.085, RAISE, .8), (.185, FULL, 1.1)]); k = rattle(k, t, .235, .050); k['draw'] = k['draw'] + (.030 * np.sin((t - .24) * 190) * np.exp(-(t - .24) * 26) if t > .24 else 0.)
    return dress(k, (swing(t, .22, .30, 1.7, 4.), swing(t, .10, .45, 1.6, 4.)), sway=swing(t, .10, .12, 1.6, 4.), back=puff(t, .26, .10, .08), clink=swing(t, .22, .18, 4., 6.))
def volley(t):   # the order, the draw, and .40 the loose
    L = loosed(SKY, (-.56, 1.30, -.46)); k = shoot(t, SKY, L, 1.10, .40, .24, [(0, READY), (.13, ORDER, .6), (.18, ORDER), (.33, SKY, 1.2)]); k = rattle(k, t, .135, .022); k = rattle(k, t, .415, .065); k['draw'] = k['draw'] + (.034 * np.sin((t - .42) * 190) * np.exp(-(t - .42) * 24) if t > .42 else 0.)
    return dress(k, (swing(t, .08, -.35, 1.6, 4.) + swing(t, .40, .45, 1.7, 3.5), swing(t, .22, .35, 1.6, 4.)), sway=swing(t, .22, .14, 1.6, 3.5), back=puff(t, .46, .16, .10), clink=swing(t, .40, .22, 4., 6.))
def raise_(t):   # the claw closes at .17, and at .30 he has it out of the ground
    k = keys(t, [(0, dict(READY, arrow=0.)), (.13, REACH, .7), (.18, REACH), (.30, HEAVE, 1.6), (.52, HEAVE), (.92, READY)]); k = rattle(k, t, .315, .055); add(k, 'chestR', .03 * np.sin(t * 60) * sst(.14, .18, t) * sst(.28, .22, t), 0, 0); return dress(k, (swing(t, .05, .4, 1.6, 3.5) - swing(t, .22, .5, 1.6, 3.5), swing(t, .10, .35, 1.5, 3.5)), sway=swing(t, .12, .16, 1.5, 3.5), wide=puff(t, .32, .12, .10), clink=swing(t, .14, .2, 3.5, 5.))
def banner(t):   # down on one knee at .45
    k = keys(t, [(0, dict(READY, arrow=0.)), (.22, CALLUP, .7), (.33, CALLUP), (.45, PLANT, 2.2), (.72, PLANT), (1.10, RISEN), (1.25, RISEN), (1.60, READY)]); k = rattle(k, t, .46, .075); add(k, 'hip', 0, puff(t, .475, -.035, .035), 0); return dress(k, (swing(t, .40, .75, 1.5, 3.) - .10 * sst(0, .22, t) * sst(.42, .3, t), swing(t, .40, .25, 1.5, 3.)), sway=swing(t, .40, .14, 1.5, 3.), wide=puff(t, .52, .28, .12), back=puff(t, .40, .25, .07), clink=swing(t, .45, .30, 3.5, 4.))
def stun(t):   # every joint slack, and all of it shaking
    a = t / 1.6 * 2 * pi; k = dict(SLACK); sh = np.sin(a * 11) * (.6 + .4 * np.sin(a)); add(k, 'hip', .035 * np.sin(a), .012 * np.cos(2 * a) + .004 * sh, 0); add(k, 'hipR', .05 * np.sin(a), .0, .05 * np.cos(a) + .012 * sh); add(k, 'chestR', .10 * np.sin(a + .5), .04 * np.cos(a), .07 * np.cos(a + .6) + .016 * sh); add(k, 'headR', .28 * np.sin(a + 1.1) + .03 * sh, .06 * np.cos(2 * a) + .03 * np.cos(a * 11), .16 * np.cos(a + 1.3)); g = k['freeR']; k['freeR'] = (g[0] + .02 * np.sin(a), g[1], g[2] + .03 * np.cos(a)); return dress(k, (.20 + .06 * np.cos(a), .10 * np.sin(a)), sway=.05 * np.sin(a - .6), clink=.05 * np.sin(a * 4))
SKULL = A([0, .10, .02])
def die(t):   # struck upright; then the bones let go of one another, and his head rolls
    k = keys(t, [(0, READY), (.08, HITUP, .5), (.24, HITUP), (.50, DROP, 1.9), (.60, DROP), (.86, HEAP, 1.7), (2, HEAP)]); k = rattle(k, t, .09, .10, 15., 5.); k = rattle(k, t, .50, .09, 14., 6.); k = rattle(k, t, .86, .05, 15., 7.); add(k, 'hip', 0, .03 * abs(np.sin((t - .86) * 20)) * np.exp(-(t - .86) * 13) * (t > .86), 0); loose = {}
    if t > .26: u = min((t - .26) / .56, 1.); loose['Weapon'] = (A([.62, .07, .20]), turn(.4) @ turn(0, pi / 2 - .06, 0) @ turn(0, 0, .6), u ** 1.9, A([0, 0., 0.]))
    if t > .44:   # falls in front of him and rolls half over
        u = min((t - .44) / .36, 1.); roll = sst(.78, 1.35, t); loose['Head'] = (A([.10 + .24 * roll, .20 + .11 * abs(np.sin((t - .80) * 9)) * np.exp(-(t - .80) * 6) * (t > .8), .62 + .20 * roll]), turn(.5 + .5 * roll) @ turn(0, 1.35, 0) @ turn(0, 0, .25 + .9 * roll), u ** 1.7, SKULL)
    if loose: k['loose'] = loose
    return dress(k, (swing(t, .06, -.5, 2., 4.) * (t < .5) + .15 * sst(.5, .8, t), 0), wide=puff(t, .46, .30, .12) + .10 * sst(.6, .9, t), clink=swing(t, .5, .3, 4., 4.))
SALUTE = st((-.06, -.13, .02), (.455, 1.19, .24), (-.06, 1., -.06), (.45, .0, 1.), r=(.045, 1.335, .255), arrow=0., axR=(.95, .35, .05), poleR=(-1., -.25, .15), poleL=(.9, -.6, -.3), hip=(-.03, .0, 0), hipR=(.04, .02, -.04), headR=(-.16, -.10, 0), footL=((.05, 0, .17), .42, 0), footR=((.01, 0, -.05), -.34, 0))
def streak(t):   # the bow upright beside him like a standard, a fist on his breast, as the sultan's own guard salutes; and all his bones laugh
    k = keys(t, [(0, STAND), (.10, STAND), (.34, SALUTE, 1.6), (9., SALUTE)]); s = t - .6; w = pi * s; k = rattle(k, t, .34, .030); q = s % 2 if s > 0 else 0.; ha = sst(.50, .62, np.float64(q)) * sst(1.55, 1.05, np.float64(q)); add(k, 'hip', .008 * np.sin(w), .004 * np.sin(2 * w) + .008 * ha * np.sin(q * 62), 0); add(k, 'chestR', .03 * np.sin(w), -.05 * ha + .022 * ha * np.sin(q * 62), .010 * ha * np.sin(q * 53)); add(k, 'headR', .16 * np.sin(w), -.16 * ha + .050 * ha * np.sin(q * 62 - 1.), .05 * np.sin(w) + .030 * ha * np.sin(q * 53 - 1.)); return dress(k, (.06 * np.sin(w) + .03 + .10 * ha * np.sin(q * 31), .07 * np.sin(w + 1)), back=.03 * np.sin(w), sway=.03 * np.sin(w), clink=.10 * ha * np.sin(q * 44))
CLIPS = dict(idle=(7., 30, idle), ready=(1.6, 30, ready), walk=(WALK, 60, walk), attack=(.84, 60, attack), ability_q=(1.10, 60, volley), ability_e=(.92, 60, raise_), ability_r=(1.60, 60, banner), stun=(1.6, 40, stun), streak=(2.6, 40, streak), die=(1.7, 60, die))
