"""The turret that Kalthoff puts up: a small gun on three legs that loads, winds and fires itself by clockwork.  python kalthoff_turret.py out.pkl [final]
It is made from what he carries on his back: three oak legs with iron points and a red band, and a brass clock wheel. Between two open brass plates a steel drum with the spring in it drives the wheels,
a big winding key stands out behind, lead balls wait in a brass funnel on top, and a lens like the ones he wears looks along the barrel. He has just been at it with the grease pot.

Bones. What stands still hangs from Stand (Leg0 in front on its left, Leg1 in front on its right, Leg2 behind, Bob the plumb bob), and what turns to face someone hangs from Swivel (Gun tips up and down and
kicks; GearA, GearB, Drum and Key turn; Dog strikes; Muzzle is where the shots leave). scripts/turret.gd turns everything that hangs from Root, so it has to leave Stand out when these are used in the game."""
import sys
from common import *
import kalthoff
from kalthoff import smut, shade
HUB, AXLE, LOW = .585, .860, .125   # how high the legs meet, how high the gun tips, and where the ground is: everything here is drawn that much too high, and set down at the end
SPREAD = (.95, -.95, pi)   # which way each leg stands: two in front, one behind to take the kick
GA, GB, KEY, DOG = A([.104, .842, -.135]), A([-.104, .842, -.135]), A([0, .842, -.262]), A([0, .935, .010])
MOUTH = .520
def leg(i): a = SPREAD[i]; o = A([np.sin(a), 0, np.cos(a)]); return Limb(o * .070 + [0, HUB, 0], o * .395 + [0, LOW, 0], o)
def bones():
    "each as its name, what it hangs from, and where it is, already set down on the ground"
    b = [('Root', None, A([0, 0, 0.])), ('Stand', 'Root', A([0, 0, 0.]))] + [('Leg%d' % i, 'Stand', leg(i).a) for i in range(3)] + [('Bob', 'Stand', A([0, HUB - .05, 0]))]
    b = b + [('Swivel', 'Root', A([0, HUB + .07, 0])), ('Gun', 'Swivel', A([0, AXLE, 0])), ('GearA', 'Gun', GA), ('GearB', 'Gun', GB), ('Drum', 'Gun', A([0, .842, -.135])), ('Key', 'Gun', KEY), ('Dog', 'Gun', DOG), ('Muzzle', 'Gun', A([0, AXLE + .012, MOUTH]))]; return [(n, p, j - [0, LOW * (n not in ('Root', 'Stand')), 0]) for n, p, j in b]
def wheel(u, v, R, n, tooth, arms, rim, hub):
    "a clock wheel seen from the front: how far outside its teeth, and how far inside one of its openings"
    r, a = np.hypot(u, v), np.arctan2(u, v); out = r - R - tooth * sst(-.35, .35, np.cos(a * n)); w = 2 * pi / arms; q = np.abs((a + w / 2) % w - w / 2) * r; return out, smax(smax(r - R + rim, hub - r, .004), .0075 - (w / 2 * r - q), .004), r

def build():
    K = kit(dict(hand=1., head=1., leg=1., tris=.74, wide=1.), lambda J, HC: []); K.bones[:] = bones(); K.ids.clear(); K.ids.update({b[0]: i for i, b in enumerate(K.bones)}); K.grips.clear(); Wt = K.Wt; D = A([0, LOW, 0])
    def add(name, f, lo, hi, tris, w, paint, **more): K.add(name, lambda P: f(P + D), A(lo) - D, A(hi) - D, tris, w, lambda t: paint(dict(t, P=t['P'] + D)), **more)
    value = lambda t: K.value(t) + .28 * (sst(-.02, 1.1, t['P'][:, 1]) - sst(-.1, 1.95, t['P'][:, 1])) - .02; brass, steel, blued = K.metal('gold', k0=-.03), K.metal('steel', k0=-.05), K.metal('steel', k0=-.13); xyz = lambda P: (P[:, 0], P[:, 1], P[:, 2])
    def greasy(c, t, a=.6, b=.7, s=26.): P = t['P']; n = .55 * noise(P + 7, s) + .30 * noise(P + 2, s * 3) + .15 * noise(P, s * 9); return smut(c, value(t), P, a * sst(.46, .68, noise(P + 3, s)) + .5 * sst(.85, .35, t['ao']), b * sst(.585, .625, n))

    # ---- three legs: the same as the ones on his back
    for i in range(3):
        L = leg(i); wL = Wt(**{'Leg%d' % i: 1})
        def wood(P, L=L):
            t, r, a = L(P); y = t * L.L; e = L.L; R = prof(y, [(-.035, .026), (.02, .0315), (e - .200, .0265), (e - .135, .0255), (e - .130, .0320), (e - .070, .0285), (e - .050, .0200), (e + .004, .0020)]) * np.where(y < e - .13, poly(a, 8, .9), 1.); d = smax(r - R, np.maximum(-.035 - y, y - e - .004), .004)
            for c, h in ((.085, .012), (.030, .009)): d = np.minimum(d, smax(r - .0355, np.abs(y - c) - h, .003))   # iron hoops
            return d
        def woodp(t, L=L):
            u, r, a = L(t['P']); y = u * L.L; e = L.L; k = value(t) + .06; c = tone(k + .03 * np.sin(y * 70 + 3 * np.sin(y * 17)), 'wood'); c = mix(c, tone(k + .08, 'madder'), .9 * sst(.0135, .0120, np.abs(y - e + .172))); c = mix(c, tone(k + .08, 'madder'), .9 * sst(.0050, .0038, np.abs(y - e + .202)))
            c = greasy(c, t, .7, .9, 22.); ir = np.maximum.reduce([y > e - .1325, np.abs(y - .085) < .0135, np.abs(y - .030) < .0105]) * 1.; c = mix(c, steel(t), ir); return shade(c, [.62, .50, .40], .75 * sst(.060, .010, t['P'][:, 1] - LOW + .02 * (noise(t['P'], 30) - .5)))   # mud on the points
        lo, hi = around([L.at(-.06), L.b], .05); lo[1] = LOW - .012; add('leg%d' % i, wood, lo, hi, 640, wL, woodp, h=.0048, stuff=dict(grain=lambda P, L=L: np.stack([(P + D - L.a) @ L.x, (P + D - L.a) @ L.y, (P + D - L.a) @ L.z], 1)))
        def hinge(P, L=L):   # an iron strap on each side of it, a pin through them, and a wing nut of brass
            q = P - L.a; x, y, z = q @ L.x, q @ A([0, 1., 0]), q @ nrm(A([L.y[0], 0, L.y[2]])); d = rbox(np.stack([np.abs(x), y, z], 1), (.0335, .002, -.004), (.0050, .030, .030), .006); d = np.minimum(d, smax(np.hypot(y, z) - .0095, np.abs(x) - .0480, .003)); n = np.stack([x - .054, y, z], 1); return np.minimum(d, np.minimum(ell(n, (0, 0, 0), (.0085, .012, .012)), np.minimum(ell(n, (.004, .017, .004), (.0045, .014, .0095)), ell(n, (.004, -.017, -.004), (.0045, .014, .0095)))))
        def hingep(t, L=L): x = (t['P'] - L.a) @ L.x; return greasy(mix(steel(t), brass(t), (x > .0485) * 1.), t, .6, .8)
        lo, hi = around([L.a], .072); add('hinge%d' % i, hinge, lo, hi, 300, Wt(Stand=1), hingep, h=.0042)

    # ---- where they meet: an oak block between iron rings, with a brass collar on it. Under it hangs his plumb bob
    def hub(P):
        X, Y, Z = xyz(P); r, y = np.hypot(X, Z), Y - HUB; R = prof(y, [(-.060, .030), (-.048, .046), (-.030, .060), (0, .058), (.030, .070), (.046, .070), (.050, .050), (.062, .046), (.070, .046)]); d = smax((r - R) * .9, np.maximum(-.060 - y, y - .070), .004)
        return np.minimum(d, np.minimum(np.hypot(r - .0705, y - .038) - .0085, np.hypot(r - .049, y + .044) - .0065))
    def hubp(t):
        X, Y, Z = xyz(t['P']); r, y = np.hypot(X, Z), Y - HUB; k = value(t) + .03; c = greasy(tone(k + .03 * np.sin(np.arctan2(X, Z) * 23), 'wood'), t, .7, .8); c = mix(c, steel(t), np.maximum(np.abs(y - .038) < .0095, np.abs(y + .044) < .0075) * 1.); return mix(c, greasy(brass(t), t, .5, .5), (y > .0475) * 1.)
    add('hub', hub, (-.09, HUB - .07, -.09), (.09, HUB + .08, .09), 620, Wt(Stand=1), hubp, h=.0046)
    def bob(P): X, Y, Z = xyz(P); r, y = np.hypot(X, Z), Y - .345; return np.minimum(smax(r - .0042 - .0010 * np.sin(Y * 420 + np.arctan2(X, Z)), np.maximum(.395 - Y, Y - HUB + .050), .002), smax(r - prof(y, [(-.072, .001), (-.030, .020), (.012, .0315), (.026, .0300), (.030, .0150), (.040, .0130), (.046, .0160), (.056, .0060)]), np.maximum(-.073 - y, y - .056), .002))
    def bobp(t): Y = t['P'][:, 1]; return mix(mix(greasy(brass(t), t, .4, .4), steel(t), (Y < .318) * 1.), tone(value(t) + .05, 'sack'), (Y > .402) * 1.)
    add('bob', bob, (-.04, .262, -.04), (.04, HUB - .045, .04), 300, Wt(Bob=1), bobp, h=(.0038, .0056, .0038))

    # ---- what turns: an iron fork that carries the gun
    def fork(P):
        X, Y, Z = xyz(P); x = np.abs(X); d = smax(np.hypot(X, Z) - prof(Y, [(.655, .040), (.668, .052), (.690, .050), (.700, .030)]), np.maximum(.655 - Y, Y - .700), .004); c = curve([(.0, .690, 0), (.055, .698, 0), (.100, .728, 0), (.120, .790, 0), (.120, AXLE, 0)], 20); T, O, D = along(np.stack([x, Y, Z], 1), c); w = prof(T, [(0, .030), (.45, .020), (.85, .018), (1, .024)]); n = np.sqrt(np.maximum((O * O).sum(1) - O[:, 2] ** 2, 0)); d = np.minimum(d, smax(np.abs(O[:, 2]) - w, n - .0085, .004))
        d = np.minimum(d, smax(np.hypot(Y - AXLE, Z) - .027, np.abs(x - .120) - .0105, .004)); return np.minimum(d, smax(np.hypot(Y - AXLE, Z) - .0125, x - .140, .004))   # with the pins it tips on
    def forkp(t): X, Y, Z = xyz(t['P']); return greasy(mix(steel(t), brass(t), np.maximum(np.hypot(Y - AXLE, Z) < .0135, Y < .672) * (np.abs(X) > .128) + (Y < .670) * 1.), t, .7, .9)
    add('fork', fork, (-.155, .645, -.065), (.155, AXLE + .04, .065), 760, Wt(Swivel=1), forkp, h=.0044)

    # ---- the works, between two open plates of brass
    g = Wt(Gun=1)
    def outline(y, z):
        "the shape of a plate: a frame with a bow at the back and a step at the front"
        d = smax(np.abs(y - .850) - prof(z, [(-.250, .066), (-.19, .086), (-.05, .088), (.04, .074), (.105, .046)]), np.abs(z + .072) - .178, .016); return d
    def plates(P):
        X, Y, Z = xyz(P); x = np.abs(X); o = outline(Y, Z); hole = smax(o + .0165, .0125 - np.abs(Z + .046), .010); hole = smax(hole, -(np.hypot(Y - .842, Z + .135) - .030), .006); hole = smax(hole, -(np.hypot(Y - AXLE, Z) - .030), .006); hole = smax(hole, -(np.abs((Y - .842) - .55 * (Z + .135)) - .0070), .005) ; d = smax(smax(o, -hole, .003), np.abs(x - .0800) - .0060, .003)
        for y, z in ((.915, -.215), (.785, -.215), (.920, -.020), (.786, -.020), (.868, .085)): d = np.minimum(d, smax(np.hypot(Y - y, Z - z) - (.0085 + .0045 * (x > .0875) + .0030 * np.exp(-((x % .04 - .02) / .007) ** 2)), x - .0950, .003))   # the pillars between them, and their nuts
        return np.minimum(np.minimum(d, smax(np.hypot(Y - .842, Z + .135) - .0085, x - .118, .003)), bridge(P))   # the arbor the wheels sit on
    def bridge(P): X, Y, Z = xyz(P); z = np.abs(Z + .215); return np.minimum(smax(np.maximum(np.abs(X) - .0110, np.abs(Y - .850) - .066), z - .0055, .003), smax(np.hypot(X, Y - .842) - .0200, z - .0090, .003))   # stands between two of the pillars and holds the key
    def platesp(t): X, Y, Z = xyz(t['P']); x = np.abs(X); c = brass(t); c = shade(c, [.62, .46, .40], .7 * sst(.0035, .0010, np.abs(outline(Y, Z) + .0085)) * (x > .083)); return greasy(mix(c, steel(t), np.maximum(x > .0875, x < .070) * 1.), t, .75, .9, 30.)
    add('plates', plates, (-.125, .755, -.262), (.125, .950, .118), 2020, g, platesp, h=.0042, res=1.2)
    def drum(P): X, Y, Z = xyz(P); r = np.hypot(Y - .842, Z + .135); a = np.arctan2(Y - .842, Z + .135); d = smax(r - .0600 - .0045 * (np.abs(X) > .050) + .0035 * (np.abs(np.sin(X * 95)) < .22), np.abs(X) - .0600, .003); return np.minimum(d, smax(smax(np.hypot((r - .0600), ((a / (2 * pi) * 6) % 1 - .5) * 2 * pi / 6 * .06) - .0095, np.abs(X) - .018, .002), -9. + 0 * r, .001))
    add('drum', drum, (-.07, .765, -.212), (.07, .920, -.058), 480, Wt(Drum=1), lambda t: greasy(mix(steel(t), brass(t), (np.abs(t['P'][:, 0]) > .0495) * 1.), t, .6, .8), h=.0046)
    for s, c, x in (('A', GA, 1), ('B', GB, -1)):
        def gear(P, c=c, x=x):   # the big one sticks out above the plate, a small one drives it
            q = P - c; n = np.abs(q[:, 0]); o, hole, r = wheel(q[:, 1], q[:, 2], .0905, 26 if x > 0 else 20, .0075 if x > 0 else .0095, 5 if x > 0 else 4, .0185, .0240); d = smax(smax(o, n - .0070, .0025), -hole, .003); return np.minimum(d, smax(r - .0170, n - .0140, .004))
        add('gear' + s, gear, c - [.018, .108, .108], c + [.018, .108, .108], 980, Wt(**{'Gear' + s: 1}), lambda t, c=c: greasy(mix(brass(t), steel(t), (np.hypot(*(t['P'] - c)[:, 1:].T) < .0180) * 1.), t, .7, .9, 34.), h=.0040, res=1.1)

    # ---- the key that winds it
    def key(P):
        q = P - KEY; x, y, z = np.abs(q[:, 0]), q[:, 1], -q[:, 2]; d = smax(np.hypot(q[:, 0], y) - prof(z, [(-.076, .0170), (-.060, .0170), (-.057, .0100), (.008, .0100), (.010, .0160), (.022, .0160), (.026, .0110), (.070, .0110), (.078, .0150), (.100, .0140)]), np.maximum(-.076 - z, z - .102), .003)
        u, v = (x - .052) / 1.0, (z - .098); e = np.hypot(u / .050, v / .040) - 1; bow = np.hypot(np.hypot(u, v * 1.22) - .0330, y * 1.15) - .0130; return np.minimum(d, blend(.010, bow, ell(np.stack([x, y, z], 1), (.008, 0, .098), (.020, .0120, .018))))
    add('key', key, KEY + [-.115, -.03, -.155], KEY + [.115, .03, .088], 860, Wt(Key=1), lambda t: greasy(brass(t), t, .6, .6), h=.0044)

    # ---- the barrel: as thick as his own gun's, and shorter. It sits in a brass breech with the flint above it
    BY = AXLE + .012
    def barrel(P):
        X, Y, Z = P[:, 0], P[:, 1] - BY, P[:, 2]; r, a = np.hypot(X, Y), np.arctan2(X, Y); R = prof(Z, [(.06, .0450), (.20, .0420), (.34, .0375), (.430, .0355), (.465, .0450), (.505, .0610), (MOUTH, .0635)]) * np.where(Z < .432, poly(a, 8, 1.), 1.); b = .0055 * sum(np.exp(-((Z - c) / .0115) ** 4) for c in (.130, .285, .425)); d = smax((r - R - b) * .9, np.maximum(.03 - Z, Z - MOUTH), .004)
        return smax(d, -np.maximum(r - .0260 - .0200 * sst(.465, MOUTH, Z), .40 - Z), .003)
    def barrelp(t): X, Y, Z = xyz(t['P']); r = np.hypot(X, Y - BY); c = blued(t); c = mix(c, brass(t), np.maximum(Z > .448, np.max([np.abs(Z - c_) < .0135 for c_ in (.130, .285, .425)], 0)) * 1.); c = shade(c, [.48, .42, .48], .8 * sst(.36, .50, Z + .06 * (noise(t['P'], 26) - .5))); c = greasy(c, t, .5, .8, 20.); return mix(c, A([.03, .02, .04]), (r < .0270 + .0200 * sst(.465, MOUTH, Z)) * (Z > .44) * (Z < MOUTH - .002) * 1.)
    add('barrel', barrel, (-.075, BY - .075, .02), (.075, BY + .075, MOUTH + .012), 1300, g, barrelp, h=(.0044, .0044, .0060), res=1.15)
    def breech(P):
        d = rbox(P, (0, .868, .015), (.0600, .052, .062), .008); d = np.minimum(d, rbox(P, (0, .923, .060), (.026, .012, .030), .004)); d = np.minimum(d, rbox(P, (0, .920, -.006), (.020, .020, .018), .004)); return smax(d, -smax(np.maximum(np.abs(P[:, 1] - .868) - .030, np.abs(P[:, 2] - .015) - .040), .0565 - np.abs(P[:, 0]), .002), .002)
    def breechp(t): X, Y, Z = xyz(t['P']); c = mix(brass(t), steel(t), (Y > .9215) * 1.); return greasy(c, t, .7, .8)
    add('breech', breech, (-.07, .80, -.06), (.07, .95, .10), 460, g, breechp, h=.0046)
    def dog(P):   # holds the flint and throws it down onto the pan
        q = P - DOG; c = curve([(0, 0, 0), (0, .030, -.012), (0, .062, .004), (0, .072, .030)], 14); T, O, D = along(q, c); d = np.sqrt((O * O).sum(1)) - prof(T, [(0, .0120), (.3, .0085), (1, .0095)]); d = np.minimum(d, rbox(q, (0, .068, .038), (.0130, .0110, .0120), .003)); d = np.minimum(d, rbox(q, (0, .0615, .054), (.0090, .0055, .0120), .003)); return np.minimum(d, smax(np.hypot(q[:, 1], q[:, 2]) - .0125, np.abs(q[:, 0]) - .024, .003))
    add('dog', dog, DOG + [-.03, -.02, -.035], DOG + [.03, .095, .08], 340, Wt(Dog=1), lambda t: greasy(mix(steel(t), tone(value(t) + .02, 'bark'), ((t['P'] - DOG)[:, 2] > .0505) * 1.), t, .5, .6), h=.0040, stuff=dict(bark='marble'))

    # ---- the balls wait in a brass funnel, and his lens looks along the barrel
    F = Limb((0, .925, -.120), (.0, 1.085, -.150), (0, 0, 1.)); RF = [(-.10, .0200), (.10, .0210), (.22, .0300), (.62, .0780), (.92, .0860), (1., .0885)]
    def funnel(P): t, r, a = F(P); R = prof(t, RF); d = smax(r - R, np.maximum(-.10 - t, t - 1.) * F.L, .003); d = smax(d, -np.maximum(r - R + .0075, (.16 - t) * F.L), .003); return np.minimum(d, np.minimum(np.hypot(r - .0875, (t - .985) * F.L) - .0070, np.hypot(r - .0275, (t - .17) * F.L) - .0065))
    def funnelp(t): u, r, a = F(t['P']); R = prof(u, RF); c = brass(t); c = shade(c, [.50, .36, .32], .8 * sst(.0030, .0015, np.abs(((a / (2 * pi) * 12) % 1 - .5) * 2 * pi / 12 * r)) * (u > .28) * (u < .90)); return greasy(shade(c, [.40, .32, .34], .9 * (r < R - .005) * (u < .94)), t, .6, .8, 30.)
    lo, hi = around([F.a, F.b], .098); add('funnel', funnel, lo, hi, 900, g, funnelp, h=.0044, res=1.1)
    rng = np.random.default_rng(4); spots = [(0, .0, .98)] + [(.036 * np.sin(a), .036 * np.cos(a), .90 + .02 * np.sin(a * 3)) for a in np.arange(5) * 2 * pi / 5 + .3] + [(.060 * np.sin(a), .060 * np.cos(a), .80 + .05 * (i % 2)) for i, a in enumerate(np.arange(8) * 2 * pi / 8)]; B = [F.at(y, x, z) for x, z, y in spots]
    add('balls', lambda P: np.min([np.linalg.norm(P - b, axis=1) for b in B], 0) - .0205, *around([F.at(.78), F.at(.98)], .088), 760, g, lambda t: greasy(tone(value(t) + .06 + .25 * sst(.3, .9, t['N'] @ nrm(A([.4, .9, .2]))), 'iron') * [.90, .96, 1.06], t, .3, .5), h=.0052, stuff=dict(iron='steel'))
    E = A([.0, .985, .088]); EN = nrm(A([0, .10, 1.])); EX = A([1., 0, 0]); EY = np.cross(EN, EX)
    def le(P): q = P - E; return q @ EX, q @ EY, q @ EN
    def eye(P): u, v, n = le(P); r = np.hypot(u, v); d = smax(np.abs(r - .0445) - .0080, np.abs(n) - .0125, .004); return np.minimum(d, np.minimum(cap(P, E - EY * .050, (0, .925, .070), .0085, .0100), ell(np.stack([u, v, n], 1), (0, .056, 0), (.0080, .0090, .0080))))
    add('eye', eye, E - [.065, .085, .035], E + [.065, .075, .035], 560, g, lambda t: greasy(brass(t), t, .4, .5), h=.0040)
    def glass(P): u, v, n = le(P); return smax(np.hypot(u, v) - .0400, np.abs(n + .002) - .0075 + 2.6 * (u * u + v * v), .002)
    def glassp(t): u, v, n = le(t['P']); k = .44 + 4.2 * v + .10 * (t['N'] @ EY); c = tone(k, 'glass'); w = u * .8 + v; gl = np.maximum(sst(.0060, .0035, np.abs(w - .022)), sst(.0025, .0010, np.abs(w - .011))) * (np.hypot(u, v) < .034); c = mix(c, tone(.97 + 0 * k, 'glass'), .75 * gl * (n > 0)); return shade(c, [.5, .5, .6], .7 * sst(.030, .040, np.hypot(u, v)))
    add('glass', glass, E - .048, E + .048, 200, g, glassp, h=.0036)
    return K

if __name__ == '__main__': finish('KalthoffTurret', build, sys.argv[1], *((1536, 1024) if 'final' in sys.argv else (768, 1024)), only=os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None, moves='kalthoff_turret_moves:CLIPS')
