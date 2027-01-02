"""The two thrones: each side's god, sitting in the middle of its base.
python gods.py zeus|osiris out.pkl

Zeus is the one Pheidias made for Olympia, as Pausanias saw it: ivory for the skin, gold for the robe and sandals, a garland of olive shoots, a sceptre
with an eagle on it, sphinxes under the arms of the throne, dancing Victories at its feet and golden lions on the footstool. In his right hand, where that
one held a Victory, he has the thunderbolt, as on many coins, because he throws it.
Osiris judges the dead: green skin, white wrappings, the atef crown, crook and flail, on the block throne of the painted tombs. Beside him stand the scales
on which a heart is weighed against the feather of Maat, which is the balance his side is named after.
Every limb and every large part of a throne has a bone of its own, so that it can all come apart (gods_moves.py). Arms are listed in K.grips['legs'] as
(upper, lower, hand, which way the elbow points), so that the moves can say where a hand is."""
from towers import *
from towers import turn3
from face import Face, AVERAGE, ringed, inside
from surface import cells
from guardians import mir
from masonry import _box
from shrines import SEG

RAMPS.update(ivory=['4c2436', '8c5650', 'c6906e', 'e8c29a', 'f8e2c2', 'fff4e2', 'ffffff'], ebony=['0c0716', '1c1222', '33202c', '523634', '7c523e', 'b48a64', 'e8ccaa'], jade=['041c28', '0a3e40', '147050', '34a062', '6cc880', 'b0ecaa', 'f0ffe0'], linen=['3a3048', '6e6478', 'a8a09c', 'd6cebe', 'eee8d8', 'fbf8ee', 'ffffff'], night=RAMPS['bluepaint'])
MATERIAL.update(ivory='glaze', ebony='glaze', jade='glaze', linen='plaster', eye='none')
def ridged(u, deep=.97): "round folds with narrow valleys: 1 on top of each, 0 between"; f = np.abs(u % 1 - .5) * 2; return np.sqrt(np.clip(1 - f * f * deep, 0, 1))
def frame3(y, z): "columns x, y, z of something standing along y and looking along z"; y = nrm(A(y, float)); z = A(z, float); z = nrm(z - y * (y @ z)); return np.stack([np.cross(y, z), y, z], 1)
def put(f, at, R=np.eye(3), s=1.): "a shape made at 0, moved, turned and sized"; return lambda P: f((P - A(at, float)) @ R / s) * s
def near_to(f, P, lo, hi, far=.3):
    "works the formula out only inside its box"
    o = np.full(len(P), far); m = ((P > A(lo)) & (P < A(hi))).all(1); o[m] = f(P[m]); return o
def fist(P, x, hs):
    "a closed hand from the wrist at 0: fingers along +X of its own, what it holds along +Y, x: 1 for the left"
    q = P / hs * [1, 1, 1]; d = blend(.02, rbox(q, (.055, 0, -.030), (.048, .050, .024), .02), cap(q, (-.03, 0, -.01), (.03, 0, -.02), .036, .038))
    for i, gy in enumerate((-.042, -.014, .014, .042)):
        l = (.92, 1., 1.02, .96)[i]; fr = .0162; pts = [(.090, gy, -.036), (.122 * l, gy, -.012), (.124 * l, gy, .022), (.096, gy, .040), (.066, gy, .034)]
        for u, v in zip(pts, pts[1:]): d = smin(d, cap(q, u, v, fr), .004)
        d = blend(.008, d, ell(q, (.092, gy, -.048), (.015, .0125, .010)))
    th = np.minimum(cap(q, (.020, .045, -.010), (.050, .064, .028), .021, .019), cap(q, (.050, .064, .028), (.098, .048, .058), .019, .015)); return smin(d, th, .010) * hs
def grip(a, g, x):
    "how a fist is turned: a: along the forearm, g: along what it holds"
    g = nrm(A(g, float)); a = A(a, float); a = nrm(a - g * (a @ g)); p = np.cross(a, g) * x; return np.stack([a, g, p], 1)
HS = 2.05; PALM = .088 * HS   # the gods' hands, and how far from the wrist they close
def limb(S, E, W, up, fore, more=None):
    "one bare arm: rows of (share of its length, how thick)"
    U, F = Limb(S, E), Limb(E, W)
    def f(P):
        t, r, _ = U(P); d = smax(r - prof(t, up), np.maximum(-t, t - 1) * U.L, .05); d = blend(.05, d, ell(P, S, A([1, 1.12, 1]) * up[0][1])); t, r, _ = F(P); d = blend(.05, d, smax(r - prof(t, fore), np.maximum(-t - .05, t - 1.02) * F.L, .02)); d = blend(.04, d, ell(P, E, (fore[0][1],) * 3)); return more(P, d) if more else d
    return f, U, F
def elbow(U, F): return {0: lambda P: sst(1.10, .88, U(P)[0] - .0) * (F(P)[0] < .25) + 1e-4, 1: lambda P: sst(.88, 1.10, U(P)[0]) * (F(P)[0] > -.3) + sst(.0, .2, F(P)[0])}

def pole(J, s): S_, E_, W_ = [A(J[n + s]) for n in ('Arm', 'Fore', 'Hand')]; v = nrm(W_ - S_); return 'Arm' + s, 'Fore' + s, 'Hand' + s, tuple(nrm(E_ - S_ - v * ((E_ - S_) @ v)))

# ---------------------------------------------------------------- Zeus
ZJ = dict(Chest=(0, 1.66, -.22), Head=(0, 2.52, -.16), ArmL=(.47, 2.31, -.20), ForeL=(.845, 1.84, -.10), HandL=(.795, 2.28, .225), ArmR=(-.47, 2.31, -.20), ForeR=(-.735, 1.80, -.14), HandR=(-.545, 1.765, .375))
ZH = A([0, 2.845, -.075]); ZK = .0262   # the middle of his head, and metres to a centimetre of the measured face
PL = .44   # the top of the plinth
BOLT = nrm(A([.16, .97, .20]))   # how the thunderbolt stands in his hand
def zhand(s):
    x = 1 if s == 'L' else -1; W, E = A(ZJ['Hand' + s]), A(ZJ['Fore' + s]); R = grip(W - E, (0, 1, 0) if s == 'L' else BOLT, x); return W, R, W + R[:, 0] * PALM
def zeus():
    gl, gr = zhand('L')[2], zhand('R')[2]
    K = site([('Seat', 'Root', (0, 1.0, -.1)), ('Back', 'Root', (0, 1.3, -.62)), ('SideL', 'Root', (.60, 1.4, -.1)), ('SideR', 'Root', (-.60, 1.4, -.1)), ('Lap', 'Root', (0, 1.3, .1)), ('Chest', 'Root', ZJ['Chest']), ('Head', 'Chest', ZJ['Head'])] + [(b + s, p + (s if p != 'Chest' else ''), ZJ[b + s]) for s in 'LR' for b, p in (('Arm', 'Chest'), ('Fore', 'Arm'), ('Hand', 'Fore'))] + [('Sceptre', 'HandL', gl), ('Eagle', 'Sceptre', (gl[0], 3.44, gl[2])), ('Muzzle', 'HandR', gr)])
    K.grips['legs'] = [pole(ZJ, s) for s in 'LR']
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, hairgold = metal(), metal('gilt', k0=-.06)
    # ---- the ground he sits on: two round steps, and a plinth of dark stone with golden figures let into it
    def steps(P): return np.minimum(drum(P, 1.45, -.06, .075, .012), drum(P, 1.34, .05, .150, .012))
    def stepsp(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .02; c = tone(k, 'parian'); u = angle(P) / (2 * pi); out = r > 1.345; top = t['N'][:, 1] > .5; d, n = courses(np.where(out, u * 26, u * 20 + .5), y * 0 + .5, 1., 1., 0.); c = joint(shade(c, .10 * (n - .5)), d * r * 2 * pi / 24, (r > .9) * 1.)
        fr = top * band(r, 1.135, 1.235, .003) * (y > .1); c = coat(t, c, k - .01, fr, 'redpaint', .8); m = (meander(u * 46, (r - 1.142) / .086) < .115) * fr * band(r, 1.140, 1.230, .002); c = mix(c, tone(k + .09, 'parian'), np.clip(m, 0, 1)); g = np.maximum(near(r - 1.120, .012, .003), near(r - 1.250, .010, .003)) * top * (y > .1); c = grown(t, c, k, (1.46 - r) * .9 + .03 * (y > .08), .15); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('steps', steps, (-1.47, -.01, -1.47), (1.47, .17, 1.47), 1100, Wt(Root=1), stepsp, h=(.014, .0075, .014), flat=True, low=joined(turned([(1.45, 0), (1.45, .063), (1.438, .075), (1.30, .075)], 64), turned([(1.34, .074), (1.34, .138), (1.328, .150), (.70, .150)], 64)))
    PW, PZ0, PZ1 = .86, -.80, 1.10; pz = (PZ0 + PZ1) / 2; ph = (PZ1 - PZ0) / 2
    bx = lambda P, e, y0, y1, k=.010: smax(np.maximum(np.abs(P[:, 0]) - PW - e, np.abs(P[:, 2] - pz) - ph - e), np.maximum(y0 - P[:, 1], P[:, 1] - y1), k)
    def sq(P):
        "on the plinth's four walls: across, and how far out"
        x, z = P[:, 0], P[:, 2] - pz; s = np.abs(x) - PW > np.abs(z) - ph; return np.where(s, z * np.sign(x), x * -np.sign(z)), np.where(s, np.abs(x) - PW, np.abs(z) - ph), np.where(s, ph, PW)
    def plinth(P): return np.minimum(np.minimum(bx(P, .035, .10, .205), bx(P, 0., .19, .40)), bx(P, .030, .385, PL))
    def plinthp(t):   # suns, for Helios, whose chariot was on that base, between upright palm leaves
        P = t['P']; y = P[:, 1]; k = value(t); u, o, w = sq(P); side = t['N'][:, 1] < .5; c = tone(k - .02, 'ebony'); fz = side * band(y, .215, .375) * (o < .02); n = np.where(w > .9, 9, 8); q = (u / (2 * w) + .5) * n; i = np.floor(q); a = (q - i - .5) * 2 * w / n; b = y - .295; r = np.hypot(a, b); th = np.arctan2(a, b)
        sun = np.minimum(r - .026, np.maximum(np.abs(r - .050) - .020, .10 - np.abs(np.abs((th / (2 * pi) * 12) % 1 - .5) - .0) * .9)); pal = np.min([np.hypot((a * np.cos(s) - (b + .05) * np.sin(s)) / .0095, (a * np.sin(s) + (b + .05) * np.cos(s) - .055) / .042) for s in (-1.05, -.55, 0, .55, 1.05)], 0) - 1
        g = np.where(i % 2 == 0, sun < 0, pal < 0) * fz; g = np.maximum(g, side * np.maximum(near(y - .222, .006, .002), near(y - .368, .006, .002)) * (o < .02)); top = np.maximum(t['N'][:, 1] > .5, 0.) * (y > PL - .02); g = np.maximum(g, side * (o > .015) * 1.); g = np.maximum(g, top * near(o + .030, .010, .003)); c = np.where(((y < .21) * (o > .015))[:, None], tone(k, 'parian'), c); g = g * (y > .21); c = mix(c, tone(k - .08, 'redpaint'), top * (o < -.045)); return np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1)))
    add('plinth', plinth, (-.92, .09, PZ0 - .06), (.92, PL + .01, PZ1 + .06), 700, Wt(Root=1), plinthp, h=(.012, .008, .012), flat=True, low=joined(*[turned([(1 + e / PW, y0), (1 + e / PW, y1 - .009), (1 + (e - .009) / PW, y1), (.3, y1)], 0, (0, pz), (PW, ph), corner=.010) for e, y0, y1 in ((.035, .10, .205), (0., .19, .39), (.030, .385, PL))]))
    # ---- the throne: ebony and gold, its legs turned, its panels painted
    LX, LZ0, LZ1, ST = .565, -.60, .335, 1.215; bar = lambda P, c, h, k=.010: rbox(P, c, h, k); M4 = lambda P: np.stack([np.abs(P[:, 0]) - LX, P[:, 1], np.abs(P[:, 2] - (LZ0 + LZ1) / 2) - (LZ1 - LZ0) / 2], 1); zc = (LZ0 + LZ1) / 2; zh = (LZ1 - LZ0) / 2
    def leg(q, y0, y1):
        "a turned post with square ends"
        r = np.hypot(q[:, 0], q[:, 2]); u = (q[:, 1] - y0) / (y1 - y0); w = np.maximum(np.abs(q[:, 0]), np.abs(q[:, 2])); d = r - prof(u, [(.0, .060), (.14, .060), (.18, .040), (.24, .062), (.30, .044), (.60, .060), (.72, .040), (.78, .064), (.84, .044), (.88, .060), (1, .060)]); return smax(np.minimum(d, w - np.where((u < .15) | (u > .87), .066, -1.)) * .8, np.maximum(y0 - q[:, 1], q[:, 1] - y1), .008)
    def seat(P):
        q = M4(P); d = np.minimum(leg(q, PL - .01, 1.12), bar(P, (0, 1.160, zc), (LX + .085, .055, zh + .085), .014)); d = np.minimum(d, bar(P, (0, .675, zc), (LX + .030, .035, zh + .030), .008)); d = np.minimum(d, bar(P, (0, .90, zc), (LX - .012, .24, zh - .012), .006)); return np.minimum(d, rbox(P, (0, ST, zc + .01), (LX + .02, .055, zh + .03), .045))
    def seatp(t):
        P = t['P']; y = P[:, 1]; k = value(t); q = M4(P); lg = np.maximum(np.abs(q[:, 0]), np.abs(q[:, 2])) < .070; c = tone(k + .02, 'ebony'); g = np.zeros(len(y)); u = (y - PL) / (1.12 - PL)
        g = np.maximum(g, lg * (y < 1.10) * np.max([band(u, .155, .27), band(u, .74, .83), (u < .045) * 1.], 0)); sl = band(y, 1.100, 1.220) * (np.maximum(q[:, 0], q[:, 2]) > .06); g = np.maximum(g, sl * np.maximum(near(y - 1.112, .010, .002), near(y - 1.206, .010, .002))); qm = np.maximum(q[:, 0], q[:, 2]); gem = np.abs(((np.where(np.abs(P[:, 0]) > LX + .05, P[:, 2] - zc, P[:, 0]) / .105) % 1) - .5) * .105; jw = np.hypot(gem, y - 1.159) < .024; g = np.maximum(g, sl * band(np.hypot(gem, y - 1.159), .022, .034, .002)); c = mix(c, tone(k + .10, 'bluepaint'), sl * jw)
        rl = band(y, .636, .714) * ~lg * (qm > -.01); g = np.maximum(g, rl); pan = ~lg * (band(y, .715, 1.098) + band(y, .44, .636)) * (qm < .0); c = np.where((pan > .5)[:, None], tone(k + .03, 'redpaint'), c); a = np.where(np.abs(P[:, 0]) > LX - .03, P[:, 2] - zc, P[:, 0]); b = y - .905; rs = np.hypot(a, b); th = np.arctan2(a, b); ro = np.maximum(rs - .060 - .055 * np.abs(np.cos(th * 4)), .030 - rs); g = np.maximum(g, pan * (y > .7) * np.maximum(ro < 0, rs < .020)); g = np.maximum(g, pan * (y > .7) * near(np.maximum(np.abs(b) - .165, np.abs(a) - np.where(np.abs(P[:, 0]) > LX - .03, zh, LX) + .085), .007, .003))
        cu = (y > 1.217) * 1.; c = np.where((cu > .5)[:, None], tone(k + .03, 'banner'), c); return np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1)))
    add('seat', seat, (-.67, PL - .02, LZ0 - .10), (.67, 1.29, LZ1 + .10), 2000, Wt(Seat=1), seatp, h=.0095, flat=True)
    # its back: two posts with golden palm leaves on them, and a red cloth hung between
    BT = 2.16
    def backw(P): return .014 * np.cos(P[:, 0] * 34) * sst(.0, .25, BT - .05 - P[:, 1]) * (np.abs(P[:, 0]) < LX - .08)
    def back(P):
        q = np.stack([np.abs(P[:, 0]) - LX, P[:, 1], P[:, 2] - LZ0], 1); d = np.minimum(leg(q, 1.20, BT), bar(P, (0, BT - .05, LZ0), (LX, .040, .034), .008)); d = np.minimum(d, bar(P, (0, 1.60, LZ0), (LX - .03, .44, .018), .005)); d = np.minimum(d, smax(np.abs(P[:, 2] - LZ0 - backw(P)) - .034, np.maximum(np.abs(P[:, 0]) - .41, np.abs(P[:, 1] - 1.66) - .44), .010))
        r = np.hypot(q[:, 0], q[:, 1] - BT - .02); th = np.arctan2(q[:, 0], q[:, 1] - BT - .02); pal = smax(r - .13 * (.72 + .28 * np.abs(np.cos(th * 3.5))) * np.clip(1.25 - np.abs(th) * .35, .3, 1.2), np.abs(q[:, 2]) - .020, .010); return np.minimum(d, pal)
    def backp(t):
        P = t['P']; x, y = np.abs(P[:, 0]), P[:, 1]; k = value(t); q = np.stack([x - LX, y, P[:, 2] - LZ0], 1); lg = np.maximum(np.abs(q[:, 0]), np.abs(q[:, 2])) < .070; u = (y - 1.20) / (BT - 1.20); c = tone(k + .02, 'ebony'); g = lg * np.max([band(u, .155, .27), band(u, .74, .83), (u > .97) * 1.], 0); g = np.maximum(g, ~lg * (np.maximum(near(y - BT + .080, .009, .002), near(y - BT + .020, .009, .002))) * (np.abs(q[:, 2]) > .03)); g = np.maximum(g, (y > BT + .002) * 1.)
        cl = (x < .412) * (y < 2.095) * (np.abs(q[:, 2] - backw(P)) > .022); c = np.where(cl[:, None], tone(k + .03 + 4. * backw(P), 'banner'), c); e = np.minimum(.41 - x, np.minimum(y - 1.22, 2.10 - y)); g = np.maximum(g, cl * np.maximum(near(e - .012, .012, .002), near(e - .050, .006, .002))); r = np.hypot(x, y - 1.70); th = np.arctan2(x, y - 1.70); ray = r < .10 + .16 * np.clip(1 - np.abs(((th / (2 * pi) * 12 + .5) % 1) - .5) * 5.2, 0, 1); g = np.maximum(g, cl * ray * (1 - near(r - .082, .006, .002))); return np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1)))
    add('back', back, (-.72, 1.18, LZ0 - .08), (.72, BT + .17, LZ0 + .08), 1300, Wt(Back=1), backp, h=.0095, flat=True)
    # its arms, each carried by a sphinx
    def sphinx(q):
        X = mir(q); d = blend(.03, ell(X, (.030, .085, -.105), (.042, .085, .085)), ell(X, (0, .17, -.01), (.050, .085, .085)), ell(X, (0, .205, .045), (.046, .075, .045))); d = blend(.015, d, cap(X, (.030, .19, .060), (.030, .015, .070), .021, .017), cap(X, (.030, .012, .065), (.030, .012, .100), .018, .016), cap(X, (.042, .030, -.06), (.042, .014, .03), .022, .016)); d = blend(.015, d, cap(X, (0, .24, .04), (0, .30, .05), .026)); d = blend(.008, d, ell(X, (0, .325, .058), (.036, .046, .040)))
        d = np.minimum(d, smax(ell(X, (0, .325, .040), (.052, .056, .046)), X[:, 2] - .062, .01)); w = X - A([.060, .235, -.055]); w = w @ turn3(.10, -.75, -.16); d = np.minimum(d, smax(ell(w, (0, .045, -.03), (.016, .130, .080)), -.10 - w[:, 1], .01) - .004 * np.sin(w[:, 2] * 90)); T, O, D = along(X, curve([(0, .06, -.18), (0, .05, -.215), (0, .12, -.235), (0, .17, -.205)], 10)); return np.minimum(d, np.linalg.norm(O, axis=1) - .012)
    for s, x in (('L', 1), ('R', -1)):
        SA = A([.60 * x, 1.268, .165]); SS = 1.04
        def arm_(P, x=x, SA=SA): return np.min([bar(P, (.60 * x, 1.655, -.145), (.058, .032, .475), .012), smax(ell(P, (.60 * x, 1.655, .325), (.062, .050, .050)), -np.hypot(P[:, 1] - 1.655, P[:, 2] - .325) + .016, .008), near_to(put(sphinx, SA, s=SS), P, SA - [.14, .05, .30], SA + [.14, .45, .15])], 0)
        def armp(t, x=x, SA=SA):
            P = t['P']; k = value(t); q = (P - SA) / SS; rail = P[:, 1] > 1.622; c = gold(t); c = np.where((rail * (P[:, 2] < .29) * (np.maximum(np.abs(P[:, 0] - .60 * x) - .040, 0) == 0))[:, None], tone(k + .03, 'ebony'), c); fa = (q[:, 1] > .285) * (q[:, 1] < .37) * (q[:, 2] > .066) * (np.abs(q[:, 0]) < .037); return np.where(fa[:, None], tone(k + .05, 'ivory'), c)
        add('side' + s, arm_, (.60 * x - .13, 1.24, -.65), (.60 * x + .13, 1.72, .39), 900, Wt(**{'Side' + s: 1}), armp, h=.0066)
    # four Victories dancing, two before the front legs of the throne and two on its flanks
    def nike(q):
        X = mir(q); y = q[:, 1]; r = np.hypot(q[:, 0] - .012 * np.sin(y * 12), q[:, 2]); th = np.arctan2(q[:, 0], q[:, 2]); d = smax(r - prof(y, [(0, .085), (.05, .070), (.13, .052), (.20, .032), (.26, .045), (.31, .036), (.335, .014)]) - .006 * np.sin(th * 9 + y * 20) * sst(.20, .05, y), np.maximum(-y, y - .335), .008); d = blend(.012, d, ell(q, (.003, .365, .003), (.027, .033, .029))); d = blend(.01, d, cap(X, (.036, .305, 0), (.095, .345, .025), .014, .011), cap(X, (.095, .345, .025), (.085, .430, .035), .011, .009))
        w = (X - A([.03, .27, -.03])) @ turn3(-.45, 0, -.50); return np.minimum(d, smax(ell(w, (0, .07, 0), (.060, .165, .016)) - .003 * np.sin(w[:, 0] * 160), -.055 - w[:, 1], .01))
    NK = [(A([.565 * x, PL - .004, .435]), turn3(0, 0, 0)) for x in (1, -1)] + [(A([.668 * x, PL - .004, -.13]), turn3(pi / 2 * x, 0, 0)) for x in (1, -1)]
    add('victories', lambda P: np.min([near_to(put(nike, a, R, 1.18), P, a - .24, a + [.24, .70, .24]) for a, R in NK], 0), (-.80, PL - .01, -.34), (.80, 1.12, .56), 1100, Wt(Seat=1), lambda t: gold(t, ), h=.0066)
    # the footstool on two golden lions
    def stool(P):
        X = mir(P) - A([.265, PL, .80]); d = rbox(P, (0, .600, .79), (.385, .030, .255), .012); d = np.minimum(d, rbox(P, (0, .560, .79), (.345, .020, .215), .006)); e, c_, dd = cells(P, .034)
        L = blend(.025, ell(X, (0, .060, -.05), (.052, .055, .15)), ell(X, (0, .075, .10), (.064, .066, .070))) - .006 * (X[:, 2] > .05) * (1 - dd); L = blend(.012, L, ell(X, (0, .070, .165), (.040, .042, .050)), ell(X, (0, .055, .205), (.026, .024, .024))); q = np.stack([np.abs(X[:, 0]), X[:, 1], X[:, 2]], 1); L = blend(.010, L, cap(q, (.045, .030, .10), (.045, .016, .225), .022, .019), cap(q, (.050, .035, -.15), (.055, .016, -.06), .030, .018), ell(q, (.040, .110, .150), (.014, .016, .010))); return np.minimum(d, L)
    def stoolp(t): P = t['P']; k = value(t); c = gold(t); tp = (P[:, 1] > .571); e = np.maximum(np.abs(P[:, 0]) - .385, np.abs(P[:, 2] - .79) - .255); c = np.where((tp * (t['N'][:, 1] > .5) * (e < -.035))[:, None], tone(k + .02, 'bluepaint'), c); return np.where((tp * (t['N'][:, 1] < .5) * (P[:, 1] < .622) * (P[:, 1] > .580))[:, None], tone(k + .04, 'ebony'), c)
    add('stool', stool, (-.41, PL - .012, .51), (.41, .65, 1.07), 900, Wt(Root=1), stoolp, h=.0080)
    # ---- his gold robe over the lap and legs, with lilies on it
    KN, AN = A([.285, 1.475, .585]), A([.265, .74, .665])
    def under(X): return blend(.09, cap(X, (.17, 1.425, -.20), KN, .205, .158), cap(X, KN, AN, .150, .092), ell(X, (0, 1.44, -.26), (.43, .23, .31)))
    def lapf(P):
        X = mir(P); x, y, z = X.T; w = prof(y, [(.62, .33), (1.0, .345), (1.40, .33)]); fill = rbox(P, (0, 1.05, .46), (.34, .44, .235), .12) + .10 * np.exp(-(x / .13) ** 2) * sst(.3, .6, z); d = blend(.13, under(X) - .022, fill); th = np.arctan2(P[:, 0], P[:, 2] - .30)
        low = sst(1.42, 1.18, y) * sst(.15, .40, z + .5 * (x > .3)); taut = 1 - .72 * np.exp(-((x - .285) / .085) ** 2) * sst(.55, .68, z); u = P[:, 0] * 10.5 + .55 * np.sin(y * 4.2 + P[:, 0] * 5) + .25 * np.sin(y * 9) ; side = sst(.36, .44, x); u = np.where(x > .41, z * 11 + .5 * np.sin(y * 5), u); a = .050 * low * taut * (1 - .25 * side)
        mid = np.exp(-(x / .24) ** 4) * sst(.35, .55, z) * sst(.78, 1.0, y) * sst(1.52, 1.44, y); v = (y - 2.3 * P[:, 0] ** 2 + .10 * P[:, 0]) * 9.5; d = d - a * (ridged(u) - .6) * (1 - .8 * mid) - .055 * mid * (ridged(v) - .6)
        top = sst(1.42, 1.50, y) * sst(.66, .5, z) * sst(-.35, -.1, z); r = (z * .8 + x * 1.1 + .35 * np.sin(x * 7)) * 7.5; d = d - .026 * top * (ridged(r) - .5); hem = .665 + .022 * np.sin(P[:, 0] * 31) + .05 * sst(.5, .2, z) ; return smax(d * .82, hem - y, .018)
    LIL = [(A([x, y]), q) for x, y, q in ((-.29, 1.22, .1), (-.27, .92, -.2), (.29, 1.14, -.1), (.27, .84, .25), (0, .80, 0), (.02, 1.06, .1))]
    def lapp(t):   # in gold, with lilies in white enamel and a dark red border with a key
        P = t['P']; X = mir(P); x, y, z = X.T; k = value(t) + .02; c = gold(t); fr = (z > .45) * 1.; e = y - .665 - .022 * np.sin(P[:, 0] * 31) - .05 * sst(.5, .2, z); u = np.where(x > .40, z, P[:, 0]); bo = band(e, .030, .115, .003); c = mix(c, tone(k, 'redpaint'), bo); m = (meander(u / .105, (e - .036) / .072) < .12) * band(e, .034, .111, .002); c = mix(c, gold(t), np.clip(m, 0, 1))
        for (px, py), q in [(l[0], l[1]) for l in LIL] + [((x0, z0), q) for x0, z0, q in ((-.27, .30, .4), (.27, .22, -.3), (-.22, .02, -.5), (.30, .46, .2))]:
            tp = abs(q) >= .2 and py < .6; a, b = P[:, 0] - px, (P[:, 2] if tp else y) - py; a, b = a * np.cos(q) - b * np.sin(q), a * np.sin(q) + b * np.cos(q); r, th = np.hypot(a, b), np.arctan2(a, b); on = (t['N'][:, 1] > .5) * (y > 1.45) if tp else fr * (t['N'][:, 1] < .75); f = on * (r < .016 + .058 * np.abs(np.cos(th * 3)) ** 1.5); c = np.where((f > .5)[:, None], tone(k + .12, 'parian'), dark(c, on * sst(.06, .0, r - .016 - .058 * np.abs(np.cos(th * 3)) ** 1.5) * .5)); c = np.where(((on > .5) * (r < .016))[:, None], tone(k + .02, 'redpaint'), c)
        return c
    add('robe', lapf, (-.53, .60, -.62), (.53, 1.72, .88), 3000, Wt(Lap=1), lapp, h=.0088, res=1.15)
    def feet(P):
        X = mir(P) - A([.265, .615, .66]); X = X @ turn3(.10, 0, 0); d = blend(.03, ell(X, (0, .052, -.005), (.062, .070, .085)), cap(X, (0, .085, .03), (.0, .042, .17), .056, .042)); d = blend(.02, d, ell(X, (.004, .030, .165), (.070, .032, .075)), cap(X, (0, .08, -.0), (0, .22, 0), .066, .07)); toes = np.min([cap(X, (a, .026, .20), (a * 1.06, .022, b), .021 - .002 * i, .018 - .002 * i) for i, (a, b) in enumerate(((-.046, .268), (-.010, .272), (.022, .262), (.048, .246), (.070, .226)))], 0); d = blend(.008, d, toes)
        return np.minimum(d, smax(np.maximum(np.abs(X[:, 1] + .004) - .012, 0) + np.minimum(ell(X, (.008, 0, .11), (.092, .5, .185)), ell(X, (0, 0, .0), (.078, .5, .10))) * .8, np.abs(X[:, 1] + .002) - .014, .004))
    def feetp(t): P = t['P']; X = mir(P) - A([.265, .615, .66]); X = X @ turn3(.10, 0, 0); k = value(t) + .04; st = np.max([near(X[:, 2] - .155 - .25 * np.abs(X[:, 0]), .013, .003), near(X[:, 2] - .085 + .2 * np.abs(X[:, 0]), .012, .003), near(X[:, 0], .009, .003) * (X[:, 2] > .08) * (X[:, 2] < .21), near(X[:, 1] - .105, .014, .003) * (X[:, 2] < .09)], 0) * (X[:, 2] < .22); g = np.maximum(st, X[:, 1] < .012); return np.where((g > .5)[:, None], gold(t), dark(tone(k, 'ivory'), np.clip(g, 0, 1)))
    add('feet', feet, (-.40, .595, .52), (.40, .85, .97), 700, Wt(Lap=1), feetp, h=.0068)
    # ---- his body, in ivory
    def torso(P):
        X = mir(P); x, y, z = X.T; d = blend(.10, ell(X, (0, 1.52, -.24), (.30, .20, .21)), ell(X, (0, 1.76, -.215), (.265, .24, .190)), ell(X, (0, 2.07, -.225), (.345, .33, .225))); d = blend(.06, d, ell(X, (.29, 2.05, -.26), (.115, .27, .15))); d = blend(.07, d, cap(X, (.08, 2.33, -.21), (.42, 2.315, -.21), .125, .140)); d = blend(.045, d, ell(X, (.165, 2.165, -.065), (.180, .125, .085)), ell(X, (.23, 2.10, -.08), (.11, .10, .08))); d = blend(.08, d, cap(X, (.04, 2.54, -.205), (.34, 2.41, -.22), .095, .065)); d = blend(.05, d, cap(X, (0, 2.38, -.19), (0, 2.70, -.13), .132, .122)); d = blend(.05, d, cap(X, (.035, 2.425, -.062), (.36, 2.445, -.145), .020, .018))
        fr = sst(-.16, -.08, z); g = .016 * np.exp(-(x / .018) ** 2) * sst(1.58, 1.66, y) * sst(2.22, 2.10, y) + .012 * np.exp(-((x - .135 - .10 * (y - 1.75)) / .018) ** 2) * sst(1.55, 1.65, y) * sst(2.05, 1.98, y) + sum(.012 * np.exp(-((y - q - .12 * x * x) / .014) ** 2) * (x < .15) for q in (1.735, 1.855, 1.965)) + .013 * np.exp(-((y - 2.035 + .32 * (x - .17) ** 2 * 8 * .5) / .022) ** 2) * (x < .34) * (x > .02); g = g + .006 * np.exp(-((x - .165) / .018) ** 2 - ((y - 1.70) / .03) ** 2) * 0; sr = .010 * (np.sin((y - .7 * x) * 62) > .2) * band(x, .24, .33, .03) * band(y, 1.78, 2.0, .03); d = d + fr * g - sr * fr; d = d - .010 * np.exp(-(np.hypot(x - .195, y - 2.125) / .016) ** 2) * fr
        bk = sst(-.28, -.34, z); return d + bk * .022 * np.exp(-(x / .022) ** 2) * sst(1.5, 1.7, y) * sst(2.5, 2.3, y)
    def torsop(t): P = t['P']; X = mir(P); k = value(t) + .05; c = np.where(((P[:, 0] > .24) & (P[:, 1] > 2.22))[:, None], gold(t), tone(k, 'ivory')); nb = np.hypot(X[:, 0] - .195, X[:, 1] - 2.125) < .020; return mix(c, tone(k - .16, 'ivory'), nb * (X[:, 2] > -.1) * .8)
    add('torso', torso, (-.60, 1.36, -.50), (.60, 2.72, .08), 1900, Wt(Chest=1), torsop, h=.0088)
    # the robe's end, from his left shoulder down his back and round his hips in a thick roll
    def off(P): d = torso(P); m = np.abs(d) < .10; G = np.ones(len(d)); q = P[m]; G[m] = np.linalg.norm(np.stack([torso(q + v * .004) - torso(q - v * .004) for v in np.eye(3)], 1) / .008, axis=1); return d / np.maximum(G, .4)
    def reg(P):
        x, y, z = P.T; f = np.abs(x - prof(y, [(1.6, .32), (2.0, .325), (2.3, .335), (2.5, .30)])) - prof(y, [(1.6, .17), (2.1, .135), (2.45, .115)]); b = smax(y - 2.44 + .50 * (.40 - x), z + .26, .05); return smin(f, b, .05)
    def cloak(P): x, y, z = P.T; m = reg(P); bk = sst(-.18, -.30, z); u = np.where(bk > .5, (x * .75 + y * .55) * 9 + .3 * np.sin(y * 6), (x + .10 * np.sin(y * 4)) * 15); return smax(np.abs(off(P) - .030 - .034 * ridged(u)) - .020, np.maximum(m, y - 2.50), .016) * .85
    def cloakp(t): P = t['P']; k = value(t); c = gold(t); m = reg(P); e = band(m, -.040, -.008, .003); return mix(c, tone(k + .02, 'redpaint'), e)
    add('cloak', cloak, (-.52, 1.50, -.60), (.62, 2.56, .14), 1500, Wt(Chest=1), cloakp, h=.0092)
    RC = curve([(.44, 1.70, -.05), (.30, 1.655, .11), (.02, 1.60, .17), (-.28, 1.60, .09), (-.43, 1.60, -.14), (-.34, 1.60, -.40), (0, 1.62, -.50), (.34, 1.66, -.42), (.465, 1.70, -.22), (.44, 1.70, -.05)], 60)
    def roll(P): T, O, D = along(P, RC); up = A([0, 1., 0]); n = np.cross(D, up); a = np.arctan2(O[:, 1], (O * n).sum(1)); r = np.linalg.norm(O * [1, .82, 1], axis=1); return (r - .070 - .026 * ridged(a / (2 * pi) * 5 + T * 9)) * .8
    add('roll', roll, (-.58, 1.44, -.64), (.60, 1.84, .30), 1100, Wt(Lap=1), lambda t: gold(t), h=.0088)
    # ---- arms. The right one holds the thunderbolt, the left the sceptre
    for s, x in (('L', 1), ('R', -1)):
        S_, E_, W_ = [A(ZJ[n + s]) for n in ('Arm', 'Fore', 'Hand')]; U0 = nrm(E_ - S_); f0 = nrm(np.cross(U0, np.cross(nrm(W_ - E_), U0)))   # the biceps is on the side the arm bends to
        def more(P, d, S_=S_, E_=E_, f0=f0, U0=U0): m = S_ + (E_ - S_) * .48; return blend(.05, d, ell(P, m + f0 * .035, (.078, .135, .078), frame3(U0, f0)), ell(P, S_ + (E_ - S_) * .55 - f0 * .030, (.075, .15, .075), frame3(U0, f0)))
        f, U, F = limb(S_, E_, W_, [(0, .146), (.25, .136), (.5, .110), (.8, .094), (1, .090)], [(0, .092), (.22, .108), (.5, .094), (.82, .066), (1, .062)], more); w = elbow(U, F)
        def armf(P, f=f, U=U, F=F, x=x):
            d = f(P)
            if x > 0: u, r, th = U(P); q = F(P); m = sst(.44, .36, u + .05 * np.cos(th)) * ((q[0] < 0) | (q[1] > .2)); return d - m * (.022 + .022 * ridged(u * 5 + .25 * np.cos(th * 2) + .1 * th)) - .012 * sst(.040, .032, np.abs(F(P)[0] - .86) * .55)
            a = np.abs(U(P)[0] - .50) * .6; b = np.abs(F(P)[0] - .86) * .55; return d - .014 * sst(.036, .028, a) * (F(P)[0] < .02) - .012 * sst(.040, .032, b)
        def armp(t, U=U, F=F, x=x): P = t['P']; k = value(t) + .05; u, r, th = U(P); up_ = near(u - .50, .055, .006) if x < 0 else (u + .05 * np.cos(th) < .40) * 1.; q = F(P); g = np.maximum(up_ * ((q[0] < .02) | (q[1] > .2)), near(F(P)[0] - .86, .066, .006)); return np.where((g > .5)[:, None], gold(t), dark(tone(k, 'ivory'), np.clip(g, 0, 1)))
        lo, hi = around([S_, E_, W_], .18); add('arm' + s, armf, lo, hi, 900, Wt(**{'Arm' + s: w[0], 'Fore' + s: w[1]}), armp, h=.0078)
        W0, R0, G0 = zhand(s); lo, hi = around([W0, W0 + R0[:, 0] * .2], .19); add('hand' + s, put(lambda q, x=x: fist(q, x, HS), W0, R0), lo, hi, 480, Wt(**{'Hand' + s: 1}), lambda t: tone(value(t) + .05, 'ivory'), h=.0072, res=1.1)
    # ---- the sceptre, banded with every kind of metal, and the eagle
    gx, gz = gl[0], gl[2]; SY = 3.40
    def rod(P): q = P - A([gx, 0, gz]); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; return smax(r - prof(y, [(PL - .01, .030), (.50, .044), (.56, .026), (1.0, .026), (1.02, .038), (1.06, .038), (1.08, .026), (1.75, .027), (1.77, .040), (1.82, .040), (1.84, .027), (2.72, .027), (2.74, .042), (2.80, .042), (2.82, .027), (3.24, .026), (3.27, .045), (3.31, .030), (3.35, .060), (3.39, .068), (SY, .060)]), np.maximum(PL - .01 - y, y - SY), .006)
    def rodp(t): y = t['P'][:, 1]; k = value(t); c = gold(t); bn = np.floor(y / .11).astype(int) % 2; sp = (bn == 0) * (np.abs(y - 1.05) > .07) * (np.abs(y - 1.79) > .07) * (np.abs(y - 2.77) > .07) * (y > .60) * (y < 3.22); return np.where(sp[:, None], tone(k + .05, 'ivory'), c)
    add('sceptre', rod, (gx - .09, PL - .02, gz - .09), (gx + .09, SY + .01, gz + .09), 420, Wt(Sceptre=1), rodp, h=(.0075, .0095, .0075))
    EA = A([gx, SY - .005, gz]); ER = turn3(.35, 0, 0)
    def eagle(q):
        X = mir(q); d = blend(.03, ell(X, (0, .145, -.005), (.066, .110, .078), turn3(0, .35, 0)), ell(X, (0, .225, .040), (.046, .060, .046))); d = blend(.014, d, ell(X, (0, .292, .066), (.036, .037, .044))); d = blend(.006, d, cap(X, (0, .292, .098), (0, .280, .132), .017, .011), cap(X, (0, .280, .130), (0, .258, .136), .010, .003)); d = blend(.010, d, cap(X, (.022, .308, .078), (.030, .300, .100), .012, .008)); d = blend(.01, d, cap(X, (.034, .08, .005), (.036, .02, .012), .026, .016)); d = blend(.006, d, *[cap(X, (.036, .016, .012), (.036 + a, .008, b), .010, .007) for a, b in ((-.016, .050), (.004, .056), (.022, .046), (0, -.030))])
        ta = X - A([0, .07, -.075]); ta = ta @ turn3(0, -.95, 0); d = np.minimum(d, smax(ell(ta, (0, -.07, 0), (.016 + .5 * .09, .115, .016)) - .004 * np.sin(ta[:, 0] * 190), ta[:, 1] - .02, .01))
        w = X - A([.045, .225, -.010]); w = w @ turn3(-.35, 0, 0); u, v = w[:, 0], w[:, 1]; top = .04 + .245 * np.sin(np.clip(u / .30, 0, 1.15) * pi * .62) - 7.5 * np.maximum(u - .22, 0) ** 1.5; tip = -.135 - .10 * np.sin(np.clip(u / .30, 0, 1) * pi * .5) + 1.25 * np.maximum(u - .10, 0) ** 1.35 * 1.4 - .022 * np.abs(((u / .034) % 1) - .5) * 2 * (u > .05); th_ = .017 - .030 * u + .004 * np.sin(u / .034 * 2 * pi); pl = smax(np.maximum(v - top, tip - v) * .85, np.maximum(-.02 - u, u - .315), .02); return np.minimum(d, smax(pl, np.abs(w[:, 2] + .25 * u * u) - np.maximum(th_, .007), .005))
    def eaglep(t): q = (t['P'] - EA) @ ER; c = gold(t); X = mir(q); w = X - A([.045, .225, -.010]); w = w @ turn3(-.35, 0, 0); u, v = w[:, 0], w[:, 1]; c = shade(c, .28 * (u > .02) * sst(.35, .5, np.abs(((v / .050 + .3 * u) % 1) - .5)) * (v > -.06)); ey = np.hypot(X[:, 1] - .300, X[:, 2] - .086) < .010; return glow(np.where((ey * (X[:, 0] > .015))[:, None], tone(.8 + 0 * u, 'ember'), c), ey * (X[:, 0] > .015) * 1.)
    add('eagle', put(eagle, EA, ER), EA + [-.37, -.02, -.24], EA + [.37, .50, .24], 1100, Wt(Eagle=1), eaglep, h=.0062, res=1.1)
    # ---- the thunderbolt: two buds of flame, with a pair of curling tongues at either end
    BR = frame3(BOLT, (1., 0, 0)); tg = [curve([(0, .07, 0), (.085, .13, 0), (.115, .22, 0), (.085, .31, 0), (.100, .385, 0)], 14), curve([(0, .09, 0), (.055, .20, 0), (.050, .33, 0), (.018, .44, 0)], 12)]
    def bolt(q):
        y = np.abs(q[:, 1]); r = np.hypot(q[:, 0], q[:, 2]); th = np.arctan2(q[:, 0], q[:, 2]); d = (r - prof(y, [(0, .036), (.085, .036), (.100, .052), (.115, .040), (.18, .066), (.25, .058), (.36, .026), (.47, .003)]) * (1 + .22 * np.cos(th * 3 + y * 16) * sst(.10, .16, y))) * .8; d = smax(d, y - .47, .004); X = np.stack([np.abs(q[:, 0]), y, q[:, 2]], 1); Z = np.stack([np.abs(q[:, 2]), y, q[:, 0]], 1)
        for V, C, w_ in ((X, tg[0], .021), (Z, tg[1], .018)): T, O, D = along(V, C); d = np.minimum(d, np.linalg.norm(O, axis=1) - w_ * (1 - T) ** .6 - .003)
        return d
    def boltp(t): q = (t['P'] - gr) @ BR; y = np.abs(q[:, 1]); r = np.hypot(q[:, 0], q[:, 2]); c = gold(t); m = sst(.13, .20, y); c = mix(c, tone(.62 + .38 * sst(.05, .0, r) + .1 * sst(.3, .45, y), 'ember'), m * .85); return glow(c, m)
    add('bolt', put(bolt, gr, BR), gr - [.23, .50, .23], gr + [.23, .50, .23], 1000, Wt(Muzzle=1), boltp, h=.0066)
    # ---- his head: the face in ivory, hair and beard in gold, and the garland of olive
    D = {9: (0, -.1, .7), 8: (0, -.2, .8), 168: (0, 0, .7), 6: (0, 0, .7), 195: (0, 0, .5), 5: (0, 0, .35), 4: (0, -.1, .35), 1: (0, -.3, .3), 336: (0, -.45, .9), 296: (0, -.35, .9), 334: (.1, -.15, .7), 300: (.2, 0, .4), 10: (0, .2, .1), 151: (0, 0, .2), 345: (.1, 0, .25), 397: (.3, .2, .2), 365: (.3, 0, .3), 152: (0, .2, .5), 454: (0, 0, 0), 356: (0, 0, 0), 263: (.05, -.05, -.1), 362: (0, -.05, -.15), 386: (0, .05, -.15), 374: (0, -.05, -.1), 291: (-.1, 0, .1), 0: (0, 0, .2), 17: (0, .1, .3)}
    crown = lambda q: blend(3.5, ell(q, (0, 3.8, -3.8), (7.5, 9.7, 9.3)), ell(mir(q), (0, -3.6, -.6), (5.6, 5.0, 4.8))); FC = Face(ZH + [0, 0, .09], ZK, {i: AVERAGE[i] + A(v) for i, v in D.items()}, crown); cm = FC.cm; HD = lambda *p: FC.m(p)
    LID = ringed(A([(1.75, 2.45), (2.35, 2.95), (3.1, 3.12), (3.9, 2.98), (4.5, 2.55), (3.9, 2.20), (3.1, 2.02), (2.35, 2.15)]), 60)
    def headf(P): q = cm(P); X = mir(q); d = FC.raw(q); d = blend(.5, d, ell(X, (3.15, 2.56, 2.55), (1.45, 1.45, 1.45))); i = inside(X[:, :2], LID); d = d - .14 * np.exp(-((i + .12) / .16) ** 2) * (q[:, 2] > 0); ear = smax(ell(X, (7.6, 1.2, -2.6), (.75, 1.8, 1.15)), -ell(X, (8.2, 1.3, -2.4), (.5, 1.1, .6)), .2); d = np.minimum(d, ear); return smin(d * ZK, cap(P, (0, 2.50, -.175), HD(0, -5.5, -2.6), .124, .118), .03)
    def facep(t):
        q = cm(t['P']); X = mir(q); x, y, z = X.T; k = value(t) + .06; c = tone(k, 'ivory'); fr = z > .5; i = inside(X[:, :2], LID); eye = fr * sst(-.05, .05, i); c = mix(c, tone(.86 + 0 * x, 'parian'), eye); r = np.hypot(x - 3.12, y - 2.62); iris = eye * sst(.62, .54, r); c = mix(c, tone(.66 + .3 * sst(.5, .1, r), 'ember'), iris); c = mix(c, tone(.04 + 0 * x, 'ebony'), eye * sst(.25, .20, r)); c = shade(c, .55 * fr * near(i + .02, .05, .05) * (y > 2.3)); lip = (z > 3) * (np.hypot(x / 2.3, (y + 4.5) / .75) < 1); c = mix(c, tone(k - .02, 'redpaint') * [1., .85, .8], .55 * lip); return glow(c, np.maximum(iris, eye * .55))
    add('head', headf, HD(-9, -14, -12), HD(9, 11, 9.5), 1500, Wt(Head=1), facep, h=.0092, res=1.5, soft=.006)
    for_ = lambda ps, n=12: curve(ps, n); BRW = for_([(.9, 4.0, 6.2), (2.2, 4.75, 6.1), (4.0, 5.05, 5.0), (5.9, 4.2, 2.9)])
    add('brows', lambda P: (lambda X: (lambda T, O, D_: (np.linalg.norm(O, axis=1) - prof(T, [(0, .50), (.4, .62), (1, .12)])) * ZK * .9)(*along(X, BRW)))(mir(cm(P))), HD(-6.8, 3, 2), HD(6.8, 6, 7.4), 220, Wt(Head=1), hairgold, h=.0078)
    def waves(a, y, n, lean=.34): f = np.abs((a * n + lean * np.sin(y * .95 + 1.4 * np.sin(a * 19))) % 1 - .5) * 2; return 1 - f ** 1.8   # a: share of the way round
    def side_locks():   # springing up from the middle of his brow and falling to either side, as on every head of his
        L = []
        for i, (a, up, out) in enumerate(((.10, 3.0, .6), (.42, 2.9, 1.5), (.78, 2.5, 2.3), (1.12, 1.9, 2.7), (1.42, 1.2, 2.7), (1.70, .6, 2.5), (1.95, 0., 2.2))):
            c, s_ = np.cos(a), np.sin(a); b = A([7.0 * s_, 8.4 - 2.6 * (1 - c) * 1.5, 4.6 * c - 1.2]); o = A([s_, 0, c * .8]); L.append(curve([b, b + o * (.9 + .4 * out) + [0, up, 0], b + o * (1.5 + .5 * out) + [s_ * .8, up * .7 - 1.3, 0], b + o * (1.3 + .35 * out) + [s_ * .9, -2.2 - .6 * i, 0], b + o * (1.0 + .3 * out) + [s_ * .5, -3.3 - .9 * i, .4]], 10))
        return L
    LOCK = side_locks()
    def hair(P):
        q = cm(P); X = mir(q); x, y, z = X.T; a = np.arctan2(q[:, 0], q[:, 2] + 3.6); d = blend(1.6, ell(q, (0, 4.5, -3.9), (9.1, 10.3, 10.2)), ell(q, (0, -4.6, -7.6), (8.6, 9.6, 5.2)), ell(X, (7.4, -1.6, -4.0), (2.4, 6.4, 3.2))); d = smax(d, z - 2.6 - .62 * np.maximum(y - 6.4, 0) + .30 * np.maximum(1.5 - y, 0), .8); d = d + .95 * (1 - waves(a / (2 * pi), y, 19)) * sst(14.6, 12.5, y) + .25 * (1 - waves(a / (2 * pi) + .3, y, 47, .6))
        e, cv_, dd = cells(q + 40, 3.0); d = d - .7 * (1 - dd * 1.3) * sst(1.5, -2.5, y)
        for i, C in enumerate(LOCK): T, O, D_ = along(X, C); d = blend(.35, d, np.linalg.norm(O * [1, 1, 1], axis=1) - prof(T, [(0, .9), (.35, 1.15), (.75, .95), (1, .25)]) + .16 * np.cos(np.arctan2(O[:, 1], O[:, 0]) * 3))
        return d * ZK * .85
    add('hair', hair, HD(-12.5, -15, -15.5), HD(12.5, 16.5, 8.5), 2400, Wt(Head=1), hairgold, h=.0105)
    BL = [curve([(a, -6.2, 4.4 - .09 * a * a), (a * 1.18 + .3, -8.6, 5.3 - .10 * a * a), (a * 1.1 - .35, -11.0, 5.2 - .08 * a * a), (a * .92 + .25, -12.9 + .12 * a * a, 4.6 - .05 * a * a)], 10) for a in (0., 1.75, 3.4, 4.9)]
    def beard(P):
        q = cm(P); X = mir(q); x, y, z = X.T; d = blend(1.2, ell(q, (0, -8.6, 2.9), (5.2, 4.3, 3.2)), cap(X, (7.1, .2, -1.2), (6.3, -4.5, .6), .9, 1.5), cap(X, (6.3, -4.5, .6), (3.6, -8.0, 2.8), 1.5, 1.9)); d = smax(d, -ell(q, (0, -4.55, 6.2), (2.2, .72, 2.4)), .3)
        for i, C in enumerate(BL): T, O, D_ = along(X if i else q, C); d = blend(.3, d, np.linalg.norm(O, axis=1) - prof(T, [(0, .8), (.4, 1.15), (.8, .8), (1, .12)]) + .14 * np.cos(np.arctan2(O[:, 2], O[:, 0]) * 3))
        T, O, D_ = along(X, curve([(.15, -2.75, 6.7), (1.5, -3.25, 6.3), (3.1, -4.6, 5.3), (4.0, -6.6, 4.5), (3.6, -8.1, 4.9)], 12)); return np.minimum(d, np.linalg.norm(O, axis=1) - prof(T, [(0, .42), (.35, .80), (.7, .66), (1, .12)]) + .10 * np.cos(np.arctan2(O[:, 1], O[:, 2]) * 4)) * ZK * .9
    add('beard', beard, HD(-9, -14, -3), HD(9, 2, 8.5), 1500, Wt(Head=1), hairgold, h=.0088)
    OL = []
    for i in range(13):
        a = .10 + i * .225
        for s_ in (1, -1): p = A([9.35 * np.sin(a) * s_, 7.9 + 1.1 * np.cos(a), -3.7 + 10.4 * np.cos(a)]); tn = nrm(A([-np.cos(a) * s_, .0, np.sin(a)])); out = nrm(A([np.sin(a) * s_, .55 if i % 2 else -.15, np.cos(a)])); d_ = nrm(tn + .62 * out + A([0, .25 if i % 2 else -.25, 0])); OL.append((p + d_ * 1.5, frame3(d_, nrm(out + A([0, .6, 0])))))
    OC = A([o[0] for o in OL]); OR_ = A([o[1] for o in OL])
    def olive(P):
        q = cm(P); tw = np.hypot(np.hypot(q[:, 0] / 9.35, (q[:, 2] + 3.7) / 10.4) * 9.9 - 9.9, q[:, 1] - 7.9 - .1 * (q[:, 2] + 3.7)) - .48; o = tw.copy(); D2 = ((q[:, None] - OC) ** 2).sum(2)
        for j in np.argsort(D2, 1)[:, :3].T: w = np.einsum('ni,nij->nj', q - OC[j], OR_[j]); o = np.minimum(o, ((np.sqrt((w[:, 0] / .88) ** 2 + (w[:, 1] / 2.45) ** 2 + ((w[:, 2] + .06 * w[:, 1] ** 2) / .30) ** 2) - 1) * .42))
        return o * ZK
    def olivep(t): q = cm(t['P']); k = value(t) + .10; D2 = ((q[:, None] - OC) ** 2).sum(2); j = D2.argmin(1); w = np.einsum('ni,nij->nj', q - OC[j], OR_[j]); rib = near(w[:, 0], .13, .06) * (np.abs(w[:, 1]) < 2.2); return np.where((rib > .5)[:, None], gold(t), dark(tone(k - .16 + .05 * (j % 3), 'greenpaint'), rib))
    add('olive', olive, HD(-14, 4, -18), HD(14, 13, 11), 2100, Wt(Head=1), olivep, h=.0082, res=1.1)
    return K

# ---------------------------------------------------------------- Osiris
OJ = dict(Chest=(0, 1.66, -.20), Head=(0, 2.48, -.15), ArmL=(.40, 2.235, -.18), ForeL=(.590, 1.80, -.02), HandL=(.045, 1.985, .205), ArmR=(-.40, 2.235, -.18), ForeR=(-.590, 1.78, .0), HandR=(-.065, 1.845, .245))
OH = A([0, 2.795, -.070])
CROOK, FLAIL = nrm(A([-.34, .93, -.02])), nrm(A([.38, .92, .02]))
SC = A([-.665, PL, .60]); SCH = 2.18; ARMZ = .44   # the scales: where the post stands, how high the beam is, and how long each half of it
def ohand(s): x = 1 if s == 'L' else -1; W, E = A(OJ['Hand' + s]), A(OJ['Fore' + s]); R = grip(W - E, CROOK if s == 'L' else FLAIL, x); return W, R, W + R[:, 0] * PALM
def osiris():
    gl, gr = ohand('L')[2], ohand('R')[2]; FT = gr + FLAIL * .50   # where the three strings of the flail hang from
    K = site([('Seat', 'Root', (0, .85, -.1)), ('Back', 'Root', (0, 1.25, -.54)), ('Lap', 'Root', (0, 1.3, .1)), ('Chest', 'Root', OJ['Chest']), ('Head', 'Chest', OJ['Head']), ('Crown', 'Head', OH + [0, .14, -.06])] + [(b + s, p + (s if p != 'Chest' else ''), OJ[b + s]) for s in 'LR' for b, p in (('Arm', 'Chest'), ('Fore', 'Arm'), ('Hand', 'Fore'))] + [('Crook', 'HandL', gl), ('Flail', 'HandR', gr), ('Lash', 'Flail', FT), ('Muzzle', 'Lash', FT + A([.15, -.35, 0])),
        ('Post', 'Root', SC), ('Beam', 'Post', SC + [0, SCH - PL, 0]), ('PanF', 'Beam', SC + [0, SCH - PL - .01, ARMZ]), ('PanB', 'Beam', SC + [0, SCH - PL - .01, -ARMZ]), ('Lotus', 'Root', (.60, PL, .80))])
    K.grips['legs'] = [pole(OJ, s) for s in 'LR']
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, brass = metal(), metal('brass')
    def steps(P): return np.minimum(drum(P, 1.45, -.06, .075, .012), drum(P, 1.34, .05, .150, .012))
    def stepsp(t):   # a ring of water, and the coloured strokes of a cornice outside it
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .02; c = tone(k, 'limestone'); u = angle(P) / (2 * pi); out = r > 1.345; top = t['N'][:, 1] > .5; d, n = courses(np.where(out, u * 24, u * 20 + .5), y * 0 + .5, 1., 1., 0.); c = joint(shade(c, .12 * (n - .5)), d * r * 2 * pi / 22, (r > .9) * 1.)
        wa = top * band(r, 1.135, 1.235, .003) * (y > .1); tri = np.abs(((u * 80) % 1) - .5) * 4 - 1; c = coat(t, c, k - .04, wa, 'bluepaint', .8); ln = np.max([near(r - j - .0085 * tri, .0050, .002) for j in (1.157, 1.186, 1.215)], 0) * wa; c = mix(c, tone(k + .16, 'parian'), ln)
        s = np.floor(u * 108) % 4; f = (u * 108) % 1; st = out * top * band(r, 1.360, 1.432, .003) * sst(.10, .16, np.minimum(f, 1 - f)); c = coat(t, c, k, st * (s == 0), 'bluepaint'); c = coat(t, c, k, st * (s == 2), 'redpaint'); c = coat(t, c, k, st * (s % 2 == 1), 'greenpaint', .9); c = drifted(t, c, k, (1.46 - r) * .8 + .02 * (y > .08), .15)
        g = np.maximum(near(r - 1.120, .012, .003), near(r - 1.250, .010, .003)) * top * (y > .1); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('steps', steps, (-1.47, -.01, -1.47), (1.47, .17, 1.47), 1100, Wt(Root=1), stepsp, h=(.014, .0075, .014), flat=True, low=joined(turned([(1.45, 0), (1.45, .063), (1.438, .075), (1.30, .075)], 64), turned([(1.34, .074), (1.34, .138), (1.328, .150), (.70, .150)], 64)))
    # ---- the plinth has the sloping front of the sign for maat, what is right, and its top is the water that his throne stands on in the Book of the Dead
    PW, PZ0, PZ1 = .84, -.76, 1.16
    def plinth(P): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; return smax(np.maximum(np.maximum(x - PW, PZ0 - z), (z - PZ1 + .62 * (y - .15)) * .85), np.maximum(.10 - y, y - PL), .012)
    def plinthp(t):
        P = t['P']; x, y, z = P.T; k = value(t); top = (t['N'][:, 1] > .7) * (y > PL - .03); sd = ~(t['N'][:, 1] > .7); fr = z > PZ1 - .62 * (y - .15) - .03; u = np.where(fr, x, np.where(np.abs(x) > PW - .03, z, x)); c = tone(k, 'limestone'); e = np.minimum(PW - np.abs(x), np.minimum(z - PZ0, PZ1 - .62 * (PL - .15) - z))
        wv = np.abs((((z * .9) / .092 - .28 * (np.abs(((x / .075) % 1) - .5) * 4 - 1)) % 1) - .5) * .092; wt = top * (e > .055); c = mix(c, tone(k - .04, 'bluepaint'), wt); c = mix(c, tone(k + .14, 'parian'), wt * sst(.012, .007, wv)); g = top * near(e - .040, .012, .003); w_ = sd * band(y, .185, .375); c = coat(t, c, k - .02, w_, 'bluepaint', .7); c = written(t, c, k + .10, w_ * band(y, .195, .365), u + 5., y - .190, .170, .180, .155, 3, 'ochre'); g = np.maximum(g, sd * np.maximum(near(y - .178, .008, .002), near(y - .383, .008, .002))); s = np.floor(u / .045) % 4; f = (u / .045) % 1; st = sd * band(y, .396, .432, .002) * (np.minimum(f, 1 - f) > .1)
        for q, col in ((0, 'redpaint'), (1, 'greenpaint'), (2, 'bluepaint'), (3, 'greenpaint')): c = coat(t, c, k, st * (s == q), col, .5)
        return np.where((g > .5)[:, None], gold(t), dark(c, g))
    za, zb = PZ1 + .62 * .05, PZ1 - .62 * (PL - .15); bl = (A([(x, y, z) for x in (-PW, PW) for y, z in ((.10, PZ0), (.10, za), (PL - .010, zb + .006), (PL, zb - .008), (PL, PZ0 + .010), (PL - .010, PZ0))], float), None); m_ = 6
    I = [[i, (i + 1) % m_, m_ + (i + 1) % m_] for i in range(m_)] + [[i, m_ + (i + 1) % m_, m_ + i] for i in range(m_)] + [[m_, m_ + i, m_ + i + 1] for i in range(1, m_ - 1)] + [[0, i + 1, i] for i in range(1, m_ - 1)]; I = A(I); vv = bl[0]
    if (np.cross(vv[I[:, 1]], vv[I[:, 2]]) * vv[I[:, 0]]).sum() < 0: I = I[:, [0, 2, 1]]
    add('plinth', plinth, (-PW - .01, .09, PZ0 - .01), (PW + .01, PL + .01, PZ1 + .05), 60, Wt(Root=1), plinthp, h=(.012, .008, .012), flat=True, low=(vv, I))
    # ---- the block throne: a low back, a border of coloured stripes, feathers on its flanks, and in the lower corner the two lands tied together
    SX, SZ0, SZ1, SY1 = .435, -.60, .30, 1.235
    def sema(u, v): x = np.abs(u); return np.min([np.hypot(u / .16, (v + .55) / .30) - 1, (np.maximum(x - .07, np.maximum(-.3 - v, v - .85))) * 4, (_box(u, v, 0, .15, .26, .07)) * 4, (SEG(x, v, (.0, .05), (.34, -.30), (.52, .20), (.46, .78)) - .06) * 4, (np.hypot((x - .46) / .20, (v - .86) / .16) - 1)], 0)
    def block_(P): d = rbox(P, (0, (PL + SY1) / 2 - .02, (SZ0 + SZ1) / 2), (SX, (SY1 - PL) / 2 + .02, (SZ1 - SZ0) / 2), .010); return d
    def blockp(t):
        P = t['P']; x, y, z = P.T; k = value(t) + .02; fl = np.abs(t['N'][:, 0]) > .6; u = np.where(fl, z - (SZ0 + SZ1) / 2, x); hw = np.where(fl, (SZ1 - SZ0) / 2, SX); v = y - PL; H_ = SY1 - PL; e = np.minimum(hw - np.abs(u), np.minimum(v, H_ - v)); c = tone(k, 'limestone'); i = np.floor(np.where(hw - np.abs(u) < np.minimum(v, H_ - v), v, u) / .040) % 4; f = (np.where(hw - np.abs(u) < np.minimum(v, H_ - v), v, u) / .040) % 1; bo = band(e, .022, .074, .002) * (np.minimum(f, 1 - f) > .09)
        for q, col in ((0, 'bluepaint'), (1, 'greenpaint'), (2, 'redpaint'), (3, 'greenpaint')): c = coat(t, c, k, bo * (i == q), col, .5)
        sq_ = .30; cu, cv = u + hw - .088 - sq_ / 2, v - .088 - sq_ / 2; cor = (np.maximum(np.abs(cu), np.abs(cv)) < sq_ / 2) * fl; inn = (e > .088) * ~(cor > 0); w = .078; r = np.floor((v) / (w * .62)); uu = u / w + .5 * (r % 2); a = ((uu % 1) - .5) * w; b = (v % (w * .62)); tip = np.hypot(a, np.maximum(b - 0., 0)) ; d1 = np.hypot(a, b - .0) ; up = d1 < w * .5; rr = np.where(up, r, r - 1); col_ = rr % 3; c = np.where(((inn > 0) & (col_ == 0))[:, None], tone(k - .02, 'bluepaint'), c); c = np.where(((inn > 0) & (col_ == 1))[:, None], tone(k - .02, 'greenpaint'), c); c = np.where(((inn > 0) & (col_ == 2))[:, None], tone(k - .02, 'redpaint'), c); edge = near(d1 - w * .5, .0035, .0015); g = np.maximum(inn * edge, near(e - .016, .007, .002)); g = np.maximum(g, near(e - .081, .007, .002)); c = mix(c, tone(k + .05, 'parian'), cor * 1.); g = np.maximum(g, cor * near(np.maximum(np.abs(cu), np.abs(cv)) - sq_ / 2 + .006, .006, .002)); sm = sema(cu / (sq_ * .46), cv / (sq_ * .46)); c = mix(c, tone(k - .02, 'bluepaint'), cor * (sm < 0) * 1.)
        return np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1)))
    add('block', block_, (-SX - .01, PL - .02, SZ0 - .01), (SX + .01, SY1 + .01, SZ1 + .01), 240, Wt(Seat=1), blockp, h=.0095, flat=True)
    def backr(P): y = P[:, 1]; top = smax(np.maximum(np.abs(P[:, 0]) - SX, np.abs(P[:, 2] - SZ0 - .070) - .070), y - 1.60, .02); cu = smax(np.hypot(y - 1.60, (P[:, 2] - SZ0 - .055)) - .085, np.abs(P[:, 0]) - SX - .012, .010); return np.minimum(top, cu)
    def backrp(t): P = t['P']; y = P[:, 1]; k = value(t) + .02; c = tone(k, 'limestone'); e = np.minimum(SX - np.abs(P[:, 0]), y - 1.24); c = coat(t, c, k, (y < 1.52) * (e > .045) * 1., 'redpaint', .5); n = np.floor(y / .035) % 3; cu = y > 1.535; g = np.maximum(near(e - .038, .008, .002) * (y < 1.52), near(y - 1.525, .010, .002)); s = np.floor(P[:, 0] / .05 + 40) % 2; c = np.where(cu[:, None], np.where((s > 0)[:, None], tone(k, 'bluepaint'), tone(k + .05, 'ochre')), c); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('backrest', backr, (-SX - .02, 1.22, SZ0 - .05), (SX + .02, 1.70, SZ0 + .16), 260, Wt(Back=1), backrp, h=.0095, flat=True)
    # ---- his wrapped body. Gold bands with signs run down and across it, as on a coffin
    def legs(P):
        X = mir(P); d = blend(.13, cap(X, (.13, 1.415, -.22), (.150, 1.465, .56), .205, .160), cap(X, (.150, 1.455, .56), (.130, .74, .66), .150, .108), ell(P, (0, 1.43, -.26), (.37, .23, .30))); d = blend(.10, d, rbox(P, (0, 1.07, .565), (.15, .40, .115), .09)); d = blend(.09, d, ell(P, (0, .60, .80), (.215, .105, .245))); d = blend(.05, d, ell(X, (.10, .665, .93), (.085, .075, .085)))
        return np.maximum(d, PL - P[:, 1])
    def bands(P):
        x, y, z = P.T; lap = (z < .52) * (y > 1.42); dwn = near(x, .066, .003) * ((z > .3) | (y > 1.3)); s1 = np.where(lap, z * 1. , 0); cr = np.where(lap, np.maximum(near(z - .30, .042, .003), near(z + .02, .042, .003)), np.max([near(y - q, .042, .003) for q in (.86, 1.10, 1.34)], 0)); return dwn, cr * (1 - dwn), lap
    def wrap(t, c, k):
        "the strips of linen it is wound in"
        P = t['P']; v = P[:, 1] * 1.0 - .35 * P[:, 2] + .10 * np.sin(P[:, 0] * 5); f = (v / .060) % 1; return shade(c, .17 * sst(.16, .0, f) - .05 * sst(.7, 1., f))
    def legsp(t):
        P = t['P']; x, y, z = P.T; k = value(t) + .05; c = wrap(t, tone(k, 'linen'), k); dw, cr, lap = bands(P); b = np.maximum(dw, cr); c = np.where((b > .5)[:, None], gold(t), dark(c, b)); w = np.where(lap, z, y); c = written(t, c, k - .05, (dw > .9) * 1., x + .066, w + 1., .132, .120, .098, 1, 'bluepaint'); c = np.where(((dw > .5) * (np.abs(np.abs(x) - .056) < .005))[:, None], tone(k - .08, 'bluepaint'), c); q = np.where(lap, z, y); mid = np.where(lap, np.where(np.abs(z - .30) < np.abs(z + .02), z - .30, z + .02), (q - .86 + .12) % .24 - .12); ge = (np.hypot((((np.where(np.abs(x) > .2, z, x)) / .085) % 1 - .5) * .085, mid) < .019) * cr; return np.where((ge > .5)[:, None], tone(k, 'bluepaint'), c)
    add('wrapping', legs, (-.42, PL - .01, -.60), (.42, 1.70, 1.07), 1700, Wt(Lap=1), legsp, h=.0100)
    def torso(P):
        X = mir(P); d = blend(.14, ell(X, (0, 1.52, -.23), (.30, .24, .22)), ell(X, (0, 1.78, -.205), (.275, .26, .200)), ell(X, (0, 2.04, -.215), (.345, .31, .225))); d = blend(.09, d, cap(X, (.08, 2.25, -.19), (.37, 2.235, -.19), .125, .135)); d = blend(.06, d, ell(X, (.15, 2.11, -.06), (.165, .12, .08))); return blend(.07, d, cap(X, (0, 2.32, -.17), (0, 2.46, -.14), .15, .115))
    def torsop(t): P = t['P']; k = value(t) + .05; c = wrap(t, tone(k, 'linen'), k); y = P[:, 1]; sa = band(y, 1.665, 1.765, .004); c = coat(t, c, k, sa, 'redpaint', .4); g = np.maximum(near(y - 1.660, .009, .002), near(y - 1.770, .009, .002)); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('torso', torso, (-.54, 1.36, -.49), (.54, 2.48, .08), 1100, Wt(Chest=1), torsop, h=.0098)
    def off(P): d = torso(P); m = np.abs(d) < .10; G = np.ones(len(d)); q = P[m]; G[m] = np.linalg.norm(np.stack([torso(q + v * .004) - torso(q - v * .004) for v in np.eye(3)], 1) / .008, axis=1); return d / np.maximum(G, .4)
    def col(P): q = P - A([0, 2.43, -.155]); return np.sqrt((q[:, 0] * .92) ** 2 + q[:, 1] ** 2 + (q[:, 2] * .9) ** 2), np.arctan2(q[:, 0], q[:, 2])
    def collar(P): r, a = col(P); lob = .012 * np.abs(np.cos(a * 15)); return smax(np.abs(off(P) - .012) - .016, r - .385 - lob, .010)
    def collarp(t):   # rows of beads, and drops along the edge
        P = t['P']; r, a = col(P); k = value(t) + .04; c = gold(t); rows = [('bluepaint', .165, .195, 30), ('redpaint', .202, .228, 36), ('greenpaint', .235, .265, 36), ('bluepaint', .272, .302, 42), ('ochre', .309, .331, 48)]
        for cl, r0, r1, n in rows: f = np.abs(((a / (2 * pi) * n) % 1) - .5); m = band(r, r0, r1, .002) * (f < .42); c = mix(dark(c, band(r, r0, r1, .002) * .5), tone(k, cl), m)
        f = (((a / pi) * 15 + .5) % 1 - .5) * r * pi / 15; dr = np.hypot(f / .019, (r - .362) / .022) < 1; c = np.where(dr[:, None], tone(k + .06, 'eye'), c); return glow(c, dr * .9)
    add('collar', collar, (-.46, 1.96, -.50), (.46, 2.50, .14), 1100, Wt(Chest=1), collarp, h=.0088)
    for s, x in (('L', 1), ('R', -1)):
        S_, E_, W_ = [A(OJ[n + s]) for n in ('Arm', 'Fore', 'Hand')]; f, U, F = limb(S_, E_, W_, [(0, .140), (.3, .128), (.7, .106), (1, .098)], [(0, .100), (.3, .104), (.7, .084), (1, .072)]); w = elbow(U, F)
        def armp(t, F=F): P = t['P']; k = value(t) + .05; c = wrap(t, tone(k, 'linen'), k); u = F(P)[0]; b = band(u, .84, 1.06, .004); c = np.where((b > .5)[:, None], gold(t), dark(c, b)); return np.where(((near(u - .895, .016, .004) + near(u - .965, .016, .004)) > .5)[:, None], tone(k, 'bluepaint'), c)
        lo, hi = around([S_, E_, W_], .17); add('arm' + s, f, lo, hi, 620, Wt(**{'Arm' + s: w[0], 'Fore' + s: w[1]}), armp, h=.0088); W0, R0, G0 = ohand(s); lo, hi = around([W0, W0 + R0[:, 0] * .2], .19); add('hand' + s, put(lambda q, x=x: fist(q, x, HS * .94), W0, R0), lo, hi, 460, Wt(**{'Hand' + s: 1}), lambda t: tone(value(t) + .04, 'jade'), h=.0072, res=1.1)
    # ---- the crook, a herdsman's, and the flail, both banded in gold and blue
    def hoops(t, y): k = value(t); b = (np.floor(y / .060) % 2 == 0); return np.where(b[:, None], gold(t), tone(k, 'bluepaint'))
    CR = frame3(CROOK, (-1., -.35, .15)); cc = curve([(0, -.42, 0), (0, 0, 0), (0, .40, 0), (0, .55, .005), (0, .645, .060), (0, .655, .135), (0, .590, .185), (0, .530, .170), (0, .515, .205)], 34)
    def crook(q): T, O, D = along(q, cc); return np.linalg.norm(O, axis=1) - prof(T, [(0, .030), (.06, .024), (.8, .025), (.95, .021), (1, .012)])
    lo, hi = around([gl + CR @ A(v) for v in cc], .05); add('crook', put(crook, gl, CR), lo, hi, 420, Wt(Crook=1), lambda t: hoops(t, along((t['P'] - gl) @ CR, cc)[0] * 1.25), h=.0072)
    FR = frame3(FLAIL, (0., 0, 1.)); rod = lambda q: np.minimum(cap(q, (0, -.34, 0), (0, .50, 0), .024), np.minimum(ell(q, (0, -.34, 0), (.034, .030, .034)), ell(q, (0, .50, 0), (.040, .030, .040)))); lo, hi = around([gr + FR @ A(v) for v in ((0, -.36, 0), (0, .52, 0))], .05); add('flail', put(rod, gr, FR), lo, hi, 260, Wt(Flail=1), lambda t: hoops(t, ((t['P'] - gr) @ FR)[:, 1] + 3), h=.0072)
    LS = [curve([FT, FT + A([.075 + .01 * i, .005, .055 * i]), FT + A([.135 + .012 * abs(i), -.13, .090 * i]), FT + A([.150 + .012 * abs(i), -.37, .105 * i])], 12) for i in (-1, 0, 1)]
    def lash(P):
        o = np.full(len(P), .3)
        for C in LS: T, O, D = along(P, C); b = .5 + .5 * np.cos(T * 2 * pi * 9); o = np.minimum(o, np.linalg.norm(O, axis=1) - .013 - .006 * b - .016 * sst(.74, .82, T))
        return o * .8
    lo, hi = around(np.concatenate(LS), .05); add('lash', lash, lo, hi, 620, Wt(Lash=1), lambda t: (lambda T: np.where((T > .76)[:, None], gold(t), np.where((np.floor(T * 9 + .5) % 2 == 0)[:, None], tone(value(t), 'bluepaint'), gold(t))))(np.min([np.where(np.linalg.norm(along(t['P'], C)[1], axis=1) < .05, along(t['P'], C)[0], 9.) for C in LS], 0)), h=.0066)
    # ---- his head: green, as things grow again, with the curled beard of a god
    D = {334: (0, .1, .1), 1: (0, .05, -.1), 358: (.15, 0, 0), 291: (.15, .25, .1), 0: (0, 0, .35), 17: (0, .05, .35), 152: (0, .6, -.1), 397: (-.45, .2, .1), 288: (-.4, 0, 0), 365: (-.4, .2, .1), 345: (.1, .1, .2), 263: (.25, .1, -.1), 386: (.05, .15, 0), 374: (.05, -.1, 0), 10: (0, 0, 0), 168: (0, 0, .2), 454: (-.2, 0, 0), 356: (-.1, 0, 0)}
    crown_ = lambda q: blend(3.5, ell(q, (0, 3.8, -3.8), (7.4, 9.4, 9.2)), ell(mir(q), (0, -3.4, -.6), (5.2, 4.8, 4.8))); FC = Face(OH + [0, 0, .09], ZK, {i: AVERAGE[i] + A(v) for i, v in D.items()}, crown_); cm = FC.cm; HD = lambda *p: FC.m(p)
    LID = ringed(A([(1.65, 2.35), (2.35, 3.00), (3.2, 3.20), (4.1, 3.00), (4.95, 2.45), (4.0, 2.08), (3.1, 1.95), (2.3, 2.08)]), 60); BRW = curve([(.9, 4.15, 0), (2.2, 4.75, 0), (4.0, 4.85, 0), (6.6, 4.15, 0)], 24); KOH = curve([(4.7, 2.45, 0), (5.8, 2.30, 0), (7.1, 2.35, 0)], 10); STR = curve([(6.9, .5, -.6), (6.3, -4.0, .6), (4.6, -7.0, 2.2), (.4, -9.0, 4.3)], 20)
    def headf(P): q = cm(P); X = mir(q); d = FC.raw(q); d = blend(.5, d, ell(X, (3.2, 2.56, 2.45), (1.5, 1.45, 1.45))); i = inside(X[:, :2], LID); d = d - .12 * np.exp(-((i + .12) / .16) ** 2) * (q[:, 2] > 0); ear = smax(ell(X, (7.5, 1.6, -2.4), (.8, 2.1, 1.25)), -ell(X, (8.2, 1.7, -2.1), (.5, 1.3, .7)), .2); d = np.minimum(d, ear); return smin(d * ZK, cap(P, (0, 2.42, -.155), HD(0, -5.5, -2.6), .116, .112), .03)
    def facep(t):
        q = cm(t['P']); X = mir(q); x, y, z = X.T; k = value(t) + .05; c = tone(k, 'jade'); fr = z > .5; i = inside(X[:, :2], LID); F2 = np.stack([x, y, 0 * x], 1); eye = fr * sst(-.05, .05, i); c = mix(c, tone(.90 + 0 * x, 'parian'), eye); r = np.hypot(x - 3.2, y - 2.60); iris = eye * sst(.66, .58, r); c = mix(c, tone(.55 + .4 * sst(.5, .1, r), 'eye'), iris); c = mix(c, tone(.03 + 0 * x, 'ebony'), eye * sst(.26, .20, r)); ln = np.max([near(i + .16, .15, .05), near(np.linalg.norm(along(F2, KOH)[1], axis=1), .17, .05), near(np.linalg.norm(along(F2, BRW)[1], axis=1), .24, .05)], 0) * (z > -2); c = mix(c, tone(k * .3, 'bluepaint'), ln * (1 - eye)); st = near(np.linalg.norm(along(X, STR)[1], axis=1), .34, .08); c = np.where((st > .5)[:, None], tone(k - .1, 'bluepaint'), c); lip = (z > 3) * (np.hypot(x / 2.4, (y + 4.35) / .85) < 1); c = shade(c, .16 * lip); return glow(c, np.maximum(iris, eye * .55))
    add('head', headf, HD(-9, -14, -12), HD(9, 11, 9.5), 1500, Wt(Head=1), facep, h=.0092, res=1.5, soft=.006)
    GB = curve([(0, -8.6, 4.2), (0, -11.5, 5.0), (0, -14.5, 6.0), (0, -16.6, 7.6), (0, -17.0, 9.2)], 18)
    def gbeard(P): T, O, D_ = along(cm(P), GB); return (np.linalg.norm(O * [.86, 1, 1], axis=1) - prof(T, [(0, 1.05), (.6, 1.25), (.9, 1.05), (1, .7)]) + .10 * np.cos(T * 2 * pi * 13)) * ZK * .9
    add('godbeard', gbeard, HD(-2.2, -19, 2), HD(2.2, -7, 11), 300, Wt(Head=1), lambda t: np.where((np.floor(along(cm(t['P']), GB)[0] * 13) % 2 == 0)[:, None], gold(t), tone(value(t), 'bluepaint')), h=.0070)
    # ---- the atef: the white crown of the south between two ostrich feathers, a golden cobra on its front
    def hed(P): q = cm(P) - A([0, 0, -3.5]); y = q[:, 1]; lean = -.05 * np.maximum(y - 8, 0) - .004 * np.maximum(y - 8, 0) ** 2; R = prof(y, [(3.0, 8.55), (7.0, 8.95), (11, 8.6), (16, 7.1), (21, 5.0), (25, 3.35), (27.5, 2.95), (30, 3.35), (32.2, 2.9), (33.6, 1.2)]); cut = 4.7 + .12 * q[:, 2] - .9 * np.exp(-((np.abs(q[:, 0]) - 8) / 2.2) ** 2) * (np.abs(q[:, 2]) < 4); return smax((np.hypot(q[:, 0], (q[:, 2] - lean) * .90) - R) * .88, np.maximum(cut - y, y - 33.4), .5) * ZK
    def hedp(t): q = cm(t['P']) - A([0, 0, -3.5]); k = value(t) + .06; c = tone(k, 'parian'); cut = 4.7 + .12 * q[:, 2] - .9 * np.exp(-((np.abs(q[:, 0]) - 8) / 2.2) ** 2) * (np.abs(q[:, 2]) < 4); g = band(q[:, 1] - cut, -.5, 1.1, .08); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('hedjet', hed, HD(-9.6, 2.5, -14.5), HD(9.6, 34.2, 8), 900, Wt(Crown=1), hedp, h=.0098)
    add('disc', lambda P: ell(cm(P), (0, 35.0, -6.6), (2.3, 2.3, 2.3)) * ZK, HD(-2.8, 32.4, -9.4), HD(2.8, 37.8, -3.8), 160, Wt(Crown=1), lambda t: glow(mix(gold(t), tone(.75 + 0 * t['Y'], 'eye'), .45 + 0 * t['Y']), .8 + 0 * t['Y']), h=.0080)
    def plume(P):
        q = cm(P); X = mir(q) - A([7.6, 5.5, -4.4]); u, v, w = X[:, 0], X[:, 1], X[:, 2]; mid = prof(v, [(0, .6), (6, 1.3), (14, 1.3), (20, 2.2), (25, 5.0)]); hw = prof(v, [(0, 1.2), (5, 2.6), (14, 3.3), (20, 3.2), (23.5, 2.4), (25.5, .6)]); e = np.abs(u - mid) - hw + .22 * np.cos((v - .5 * np.abs(u - mid)) * 4.4); return u - mid, v, w, e
    def plumef(P): u, v, w, e = plume(P); return smax(np.maximum(e, np.maximum(-v, v - 25.4)) * .75, np.abs(w + .035 * u * u) - .62 - .25 * np.exp(-(u / .5) ** 2), .25) * ZK
    def plumep(t): u, v, w, e = plume(t['P']); k = value(t) + .03; s = np.floor((v - .7 * np.abs(u)) / 1.9) % 3; c = np.where((s == 0)[:, None], tone(k, 'bluepaint'), np.where((s == 1)[:, None], tone(k, 'greenpaint'), tone(k, 'redpaint'))); ln = near(((v - .7 * np.abs(u)) / 1.9 % 1 - .5) * 1.9 - .95, .10, .04) + near(((v - .7 * np.abs(u)) / 1.9 % 1 - .5) * 1.9 + .95, .10, .04); g = np.max([near(u, .42, .05), near(e + .30, .34, .05), ln, (v < 1.) * 1.], 0); c = np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1))); return glow(c, near(u, .42, .05) * .55)
    add('plumes', plumef, HD(-17.5, 5, -7.5), HD(17.5, 31.4, -1.5), 900, Wt(Crown=1), plumep, h=(.0082, .0082, .0066))
    def cobra_(P): X = mir(cm(P)) - A([0, 5.0, 5.4]); d = smax(ell(X, (0, 2.6, .8), (1.5, 2.3, .55)), -.2 - X[:, 1], .2); d = blend(.3, d, ell(X, (0, 5.0, 1.4), (.72, .70, 1.05)), cap(X, (0, 3.6, .7), (0, 5.0, .9), .55)); T, O, D_ = along(X, curve([(0, .6, .6), (.0, 3.2, -.9), (0, 6.2, -2.4), (0, 9.2, -4.0)], 12)); return np.minimum(d, np.linalg.norm(O, axis=1) - prof(T, [(0, .55), (1, .22)])) * ZK * .9
    add('uraeus', cobra_, HD(-2.2, 4.2, .2), HD(2.2, 15.5, 8.4), 320, Wt(Crown=1), lambda t: (lambda X: np.where((np.hypot(X[:, 0] / .55, (X[:, 1] - 2.6) / 1.5) < 1)[:, None], tone(value(t), 'bluepaint'), gold(t)))(mir(cm(t['P'])) - A([0, 5.0, 5.4])), h=.0066)
    # ---- the scales: in one pan a heart in its jar, in the other the feather it has to be as light as. A taller feather stands on the post
    def post(P): q = P - SC; r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; H_ = SCH - PL; return smax((r - prof(y, [(-.01, .115), (.035, .110), (.06, .045), (.12, .036), (H_ - .20, .030), (H_ - .15, .060), (H_ - .09, .036), (H_ - .02, .030), (H_ + .05, .036)])) * .8, np.maximum(-.01 - y, y - H_ - .05), .006)
    def feather(q):   # upright, its tip curling over
        v = q[:, 1]; mid = prof(v, [(0, 0), (.20, .006), (.30, .030), (.36, .070)]); hw = prof(v, [(0, .012), (.05, .050), (.18, .068), (.28, .060), (.345, .030), (.37, .006)]); e = np.abs(q[:, 2] - mid) - hw + .004 * np.cos((v - .5 * np.abs(q[:, 2] - mid)) * 130); return q[:, 2] - mid, v, e
    def featherf(q): u, v, e = feather(q); return smax(np.maximum(e, np.maximum(-.01 - v, v - .365)) * .8, np.abs(q[:, 0]) - .012 - .007 * np.exp(-(u / .010) ** 2), .005)
    def featherp(t, q): u, v, e = feather(q); k = value(t) + .10; c = tone(k - .05 * (np.sin((v - .7 * np.abs(u)) * 150) > .3), 'parian'); g = near(u, .009, .002); c = mix(c, tone(k - .1, 'eye'), sst(.020, .006, -e) * .7); return glow(np.where((g > .5)[:, None], gold(t), c), np.clip(.55 + .45 * (sst(.02, .006, -e)), 0, 1))
    top_ = SC + A([0, SCH - PL + .04, 0]); add('post', post, SC - [.13, .02, .13], SC + [.13, SCH - PL + .06, .13], 380, Wt(Post=1), lambda t: (lambda y: np.where(((np.floor(y / .11) % 2 == 0) * (y > .15) * (y < SCH - PL - .22))[:, None], tone(value(t) + .02, 'bluepaint'), gold(t)))(t['P'][:, 1] - PL), h=(.0078, .0098, .0078))
    add('truth', lambda P: featherf(P - top_), top_ - [.03, .02, .09], top_ + [.03, .38, .13], 300, Wt(Post=1), lambda t: featherp(t, t['P'] - top_), h=(.0052, .0062, .0062))
    bc = SC + A([0, SCH - PL, 0]); beam = lambda P: (lambda q: np.min([cap(q, (0, 0, 0), (0, .0, ARMZ), .026, .017), ell(q, (0, 0, 0), (.050, .050, .050)), ell(q, (0, 0, ARMZ), (.026, .030, .026)), cap(q, (0, .035, 0), (0, .012, ARMZ * .7), .012, .006)], 0))(np.stack([P[:, 0] - bc[0], P[:, 1] - bc[1], np.abs(P[:, 2] - bc[2])], 1)); add('beam', beam, bc - [.06, .06, ARMZ + .04], bc + [.06, .07, ARMZ + .04], 300, Wt(Beam=1), lambda t: gold(t), h=.0068)
    for n, sg in (('F', 1), ('B', -1)):
        at = bc + A([0, -.01, ARMZ * sg]); DR = .66
        def pan(P, at=at):
            q = P - at; r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1] + DR; a, b, _ = wedge(q, 3); s = np.stack([a, q[:, 1], b], 1); d = smax(np.abs(r - prof(y, [(-.05, .02), (-.035, .09), (-.005, .140), (.02, .155)])) * .7 - .009, np.maximum(-.052 - y, y - .02), .004); d = np.minimum(d, smax(r - .09, np.abs(y + .042) - .009, .003)); return np.minimum(d, cap(s, (0, -.02, .004), (0, -DR + .015, .150), .0065))
        add('pan' + n, pan, at - [.17, DR + .07, .17], at + [.17, .02, .17], 520, Wt(**{'Pan' + n: 1}), lambda t, at=at: np.where(((t['P'] - at)[:, 1] > -DR + .03)[:, None], brass(t), gold(t)), h=.0068)
    pf = bc + A([0, -.01 - DR - .035, ARMZ]); FQ = turn3(pi / 2, 0, 0) @ turn3(0, 0, 0); add('feather', lambda P: featherf((P - pf) @ FQ * 1.05) / 1.05, pf - [.13, .02, .10], pf + [.13, .38, .10], 300, Wt(PanF=1), lambda t: featherp(t, (t['P'] - pf) @ FQ * 1.05), h=.0062)
    pb = bc + A([0, -.01 - DR - .035, -ARMZ]); jar = lambda P: (lambda q: np.minimum(smax(np.hypot(q[:, 0], q[:, 2]) - prof(q[:, 1], [(-.0, .030), (.05, .072), (.10, .080), (.145, .050), (.165, .034), (.19, .046), (.205, .044)]), np.maximum(-q[:, 1], q[:, 1] - .205), .006), ell(mir(q), (.078, .110, 0), (.030, .034, .018))))(P - pb); add('heart', jar, pb - [.12, .01, .10], pb + [.12, .22, .10], 300, Wt(PanB=1), lambda t: (lambda q: np.where((q[:, 1] > .160)[:, None], gold(t), tone(value(t) + .02, 'redpaint')))(t['P'] - pb), h=.0062)
    # ---- the four sons of Horus on a lotus that grows out of the water before him
    LO = A([.600, PL, .800])
    def lotus(q): r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; a, b, _ = wedge(q, 9); p = smax(np.abs(r - prof(y, [(.10, .03), (.14, .10), (.20, .175), (.24, .205)])) - .012, np.maximum(.10 - y, y - .245 + 3.2 * np.maximum(np.abs(a) - .012, 0) * (r > .08)) * .7, .006); st = cap(q, (0, -.01, 0), (0, .13, 0), .022, .030); return np.min([p, st, smax(r - .150, np.abs(y - .195) - .012, .005)], 0)
    def lotusp(t): q = t['P'] - LO; r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; k = value(t) + .04; a, b, _ = wedge(q, 9); c = tone(k - .05 + .20 * sst(.12, .24, y), 'bluepaint'); c = np.where((y < .125)[:, None], tone(k, 'greenpaint'), c); return np.where(((r < .150) * (y > .18) * (t['N'][:, 1] > .5))[:, None], tone(k + .05, 'ochre'), c)
    add('lotus', lambda P: lotus(P - LO), LO - [.23, .02, .23], LO + [.23, .26, .23], 620, Wt(Lotus=1), lotusp, h=.0078)
    SP = [(A([sx * .062, .203, sz * .062]), i) for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1)))]
    def sons(P):
        o = np.full(len(P), .3)
        for at, i in SP:
            q = P - LO - at; X = mir(q); y = q[:, 1]; d = smax((np.hypot(q[:, 0], q[:, 2] * 1.15) - prof(y, [(0, .036), (.03, .030), (.12, .046), (.17, .050), (.195, .024)])), np.maximum(-y, y - .20), .006); h = ell(q, (0, .235, .004), (.030, .034, .032)); wg = ell(q, (0, .228, -.010), (.042, .046, .034)); d = np.minimum(d, wg); d = np.minimum(d, h)
            if i == 1: d = blend(.01, d, ell(q, (0, .228, .036), (.018, .016, .022)))
            if i == 2: d = np.min([d, cap(q, (0, .235, .02), (0, .225, .066), .018, .009), cap(X, (.018, .255, -.004), (.022, .300, -.008), .012, .004)], 0)
            if i == 3: d = np.minimum(d, cap(q, (0, .238, .024), (0, .222, .046), .014, .004))
            o = np.minimum(o, d)
        return o
    def sonsp(t):
        P = t['P']; k = value(t) + .05; i = np.argmin([np.linalg.norm((P - LO - a)[:, [0, 2]], axis=1) for a, _ in SP], 0); q = P - LO - A([a for a, _ in SP])[i]; y = q[:, 1]; c = tone(k, 'linen'); b = near(y - .08, .010, .002) + near(y - .13, .010, .002) + near(q[:, 0], .009, .002) * (q[:, 2] > 0) * (y < .15); c = np.where((b > .5)[:, None], tone(k, 'redpaint'), c); hd = y > .190; fa = hd * (q[:, 2] > .008); cols = ['redpaint', 'greenpaint', 'ebony', 'ochre']; c = np.where(hd[:, None], tone(k, 'bluepaint'), c)
        for j, cl in enumerate(cols): c = np.where(((fa > 0) * (i == j))[:, None], tone(k, cl), c)
        return c
    add('sons', sons, LO + [-.13, .19, -.13], LO + [.13, .52, .14], 1000, Wt(Lotus=1), sonsp, h=.0060)
    return K

ALL = dict(zeus=zeus, osiris=osiris)
if __name__ == '__main__': T = int(os.environ.get('T', 3072)); n = sys.argv[1]; finish('Throne', ALL[n], sys.argv[2], T, 2048 if T > 2000 else 1024, moves='gods_moves:' + n.upper())
