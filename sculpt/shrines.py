"""The shrines troops are summoned at, one for each lane in both bases, and what is left when one is broken.
python shrines.py twelve|stars|twelve_ruin|stars_ruin out.pkl

The Pantheon's is an altar of the twelve gods, as Athens and Olympia had: a sun with twelve rays laid in gold, and round it what each god is known by.
The Balance's is a round ceiling laid on the ground, after the zodiac of the temple at Dendera: a blue lotus opening in a ring of five-pointed stars, and a ring of signs.
Six posts stand round each, columns that carry bronze tripods, such as were given to Apollo at Delphi, and obelisks with gilded tips. The side the troops march out of is left open (+Z).
Whatever hangs from the bone Disk turns. Everything flat is low enough to walk over."""
from towers import *
from surface import cells
from masonry import _box

POSTS = np.radians([52, 106, 158, 202, 254, 308]); RING = 1.065   # where the posts stand
SEG = lambda u, v, *ps: np.min([seg2(u, v, a, b) for a, b in zip(ps, ps[1:])], 0)
def at_post(P, h=0.):
    "a place measured from the post nearest to it, +Z pointing out from the middle, and which post that is"
    a = angle(P) % (2 * pi); i = np.abs((a[:, None] - POSTS + pi) % (2 * pi) - pi).argmin(1); s, c = np.sin(POSTS[i]), np.cos(POSTS[i]); x, z = P[:, 0], P[:, 2]; return np.stack([x * c - z * s, P[:, 1] - h, x * s + z * c - RING], 1), i

# ---------------------------------------------------------------- what the twelve gods are known by
def _attr(u, v, i):
    "one of twelve drawings in a cell from -1 to 1, its head outward: how far outside its lines"
    R, x = np.hypot, np.abs(u); y = np.abs(v); E = lambda cx, cy, a, b: (R((u - cx) / a, (v - cy) / b) - 1) * min(a, b); EX = lambda cx, cy, a, b: (R((x - cx) / a, (v - cy) / b) - 1) * min(a, b); m = lambda *d: np.min(d, 0)
    arc = lambda cx, cy, r, w, px=None: np.abs(R((x if px is None else px) - cx, v - cy) - r) - w
    L = [m(E(0, 0, .17, .30), SEG(x, y, (0, .2), (0, .92)) - .065, SEG(x, y, (.10, .22), (.34, .48), (.26, .86)) - .06),                                                              # Zeus: the thunderbolt
         m(np.maximum(E(0, .34, .44, .52), -E(0, .30, .30, .34)), E(0, .24, .17, .20), SEG(u, v, (0, -.10), (0, -.94)) - .055, *[SEG(x, v, (.0, k), (.24, k + .18)) - .035 for k in (-.38, -.62, -.84)]),   # Hera: a peacock's feather
         m(SEG(u, v, (0, -.95), (0, .90)) - .07, SEG(x, v, (.0, .12), (.34, .14), (.46, .34), (.44, .86)) - .065, SEG(x, v, (.34, .68), (.44, .90), (.54, .68)) - .04, SEG(x, v, (0, .92), (.10, .68)) - .04),   # Poseidon: the trident
         m(SEG(u, v, (0, -.95), (0, .55)) - .045, E(0, .80, .10, .18), *[(R((.80 * (x - .17) + .60 * (v - k)) / .11, (-.60 * (x - .17) + .80 * (v - k)) / .20) - 1) * .11 for k in (.52, .24, -.04, -.32)]),   # Demeter: an ear of wheat
         m(np.maximum(E(0, -.12, .44, .66), -EX(.19, .24, .125, .125)), EX(.19, .24, .06, .06), SEG(x, v, (.18, .50), (.38, .68)) - .09, SEG(x, v, (.14, -.80), (.24, -.92)) - .06),   # Athena: her owl
         m(SEG(x, v, (.20, -.60), (.44, -.30), (.46, .10), (.30, .44), (.44, .84)) - .075, SEG(x, v, (0, .56), (.50, .56)) - .065, E(0, -.66, .36, .22), *[SEG(x, v, (k, -.5), (k, .52)) - .028 for k in (.0, .15)]),   # Apollo: the lyre
         m(np.maximum(np.abs(R(u + .62, v) - .92) - .06, -.18 - u), SEG(u, v, (.01, .66), (-.20, 0), (.01, -.66)) - .028, SEG(u, v, (-.55, 0), (.72, 0)) - .045, SEG(u, y, (.58, .18), (.86, 0)) - .05, SEG(u, y, (-.72, .16), (-.52, 0)) - .04),   # Artemis: the bow
         m(np.abs(R(u, v) - .50) - .09, E(0, 0, .17, .17), np.maximum(SEG(u, v, (-.72, -.72), (.66, .66)) - .05, .56 - R(u, v)), np.maximum(np.abs(u - v) * .7 - .16 * np.clip((1.90 - u - v) / .55, 0, 1), np.maximum(1.30 - u - v, u + v - 1.90))),   # Ares: shield and spear
         np.maximum(m(np.maximum(E(0, -.52, .78, 1.24), -.50 - v), SEG(x, v, (0, -.62), (.26, -.62)) - .13), -np.where(v > -.34, np.abs(((np.arctan2(u, v + .72) / .225 + .5) % 1) - .5) * .30 * (v + .9) - .035 + .0 * u, -1.)),   # Aphrodite: the shell
         m(_box(u, v, 0, .46, .52, .22), SEG(u, v, (0, .3), (0, -.92)) - .085, SEG(u, v, (-.50, .46), (-.68, .30)) - .10),                                                                # Hephaestus: the hammer
         m(SEG(u, v, (0, -.95), (0, .78)) - .05, E(0, .84, .11, .11), np.abs(R(u, v + .46) - .22) - .05, np.abs(R(u, v - .02) - .27) - .05, SEG(x, v, (.06, .50), (.62, .80)) - .07, SEG(x, v, (.06, .44), (.50, .60)) - .05),   # Hermes: the herald's staff
         m(np.maximum(E(0, .42, .46, .74), v - .46), SEG(u, v, (0, -.3), (0, -.78)) - .07, _box(u, v, 0, -.84, .30, .07), np.maximum(np.abs(R((x - .46) / .26, (v - .30) / .46) - 1) * .26 - .05, .40 - x))]   # Dionysus: the two-handled cup
    return np.choose(i.astype(int) % 12, L)
def star5(u, v, r):
    "a five-pointed star with thin arms, as on the ceilings of Egyptian tombs: below zero inside"
    a = np.arctan2(u, v); w = 2 * pi / 5; q = np.abs((a + w / 2) % w - w / 2); d = np.hypot(u, v); return np.maximum(np.abs(d * np.sin(q)) * .97 - .23 * r * (1 - d * np.cos(q) / r), d * np.cos(q) - r)
def cell(P, n, r0, r1, off=0.):
    "a ring cut into n: across and outward from -1 to 1 in each, how far from its sides in metres, and its number"
    a, b, i = wedge(P, n, off); mid = (r0 + r1) / 2; h = (r1 - r0) / 2; r = np.hypot(P[:, 0], P[:, 2]); th = a / np.maximum(r, .01); w = pi / n; return np.arcsin(np.clip(th, -1, 1)) * mid / h, (r - mid) / h, np.minimum((w - np.abs(np.arcsin(np.clip(th, -1, 1)))) * r, np.minimum(r - r0, r1 - r)), i

# ---------------------------------------------------------------- broken ground
def heaved(P, on):
    "how far each piece of a broken floor has sunk or tipped, and how near a crack"
    if not on: return np.zeros(len(P)), np.ones(len(P))
    Q = P * [1, 0, 1] + .05 * np.stack([noise(P * [1, 0, 1] + k, 5) - .5 for k in (0, 0, 7)], 1) * [1, 0, 1]; e, c, d = cells(Q + [3.1, .2, 1.7], .30); return .060 * (c - .62) + .07 * (c - .5) * (d - .3), e * .30
def floor(P, rows, gone):
    "a low stepped disc. rows: (how wide, how high)"
    dy, e = heaved(P, gone); q = P - np.stack([dy * 0, np.minimum(dy, .012), dy * 0], 1); d = np.min([drum(q, r, -.06, y, .010) for r, y in rows], 0); d = np.maximum(d, -.0 - P[:, 1] - .012) if gone else d; return smax(d, -np.maximum(e - .012, .018 - P[:, 1]), .006) if gone else d
def sooty(t, c, gone):
    "what a broken shrine has gone through"
    if not gone: return c
    P = t['P']; dy, e = heaved(P, True); r = np.hypot(P[:, 0], P[:, 2]); s = sst(1.0, .15, r + .5 * (noise(P, 4) - .5)) * .55 + .35 * sst(.55, .75, noise(P + 2, 7)); return shade(shade(c, np.clip(s, 0, .75)), .6 * sst(.030, .010, e) * (t['N'][:, 1] > .3))
HIGH = [.62, .18, .44, .09, .30, .55]   # where each post of a broken one snapped
def lying_posts(): return [(A([1.02, .080, .62]), A([.42, .085, .86])), (A([-.95, .080, -.36]), A([-.42, .085, -.10])), (A([.25, .080, -1.06]), A([-.28, .085, -.92]))]

# ---------------------------------------------------------------- the Pantheon: the altar of the twelve gods
def twelve(gone=False):
    K = site([('Disk', 'Root', (0, .06, 0))]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal(), metal('brass'); disk = Wt(Root=1) if gone else Wt(Disk=1)
    def stone(P): d = floor(P, [(1.18, .040), (1.09, .078)], gone); return smax(d, -np.maximum(np.hypot(P[:, 0], P[:, 2]) - .905, .030 - P[:, 1]), .006)
    def stonep(t):   # slabs with a red band and a pale key round them
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .02; c = tone(k, 'parian'); u = angle(P) / (2 * pi); top = t['N'][:, 1] > .5; out = r > 1.092; d, n = courses(np.where(out, u * 20, u * 24 + .5), y * 0 + .5, 1., 1., 0.); c = joint(shade(c, .10 * (n - .5)), d * r * 2 * pi / 22, (r > .93) * (out | (r > 1.055)) * 1.)
        fr = top * (r < 1.06) * band(r, .948, 1.036, .003); c = coat(t, c, k - .01, fr, 'redpaint', .8); m = (meander(u * 44, (r - .955) / .074) < .115) * fr * band(r, .953, 1.031, .002); c = mix(c, tone(k + .09, 'parian'), np.clip(m, 0, 1)); c = grown(t, c, k, (1.20 - r) * .9 + .03 * (y > .05), .16 if not gone else .40)
        g = np.max([near(r - .925, .013, .003), near(r - 1.046, .006, .003) * top], 0) * (r < 1.06) * (1 - .6 * gone); return sooty(t, np.where((g > .5)[:, None], gold(t), dark(c, g)), gone)
    add('steps', stone, (-1.2, -.01, -1.2), (1.2, .10, 1.2), 1500 if not gone else 2600, Wt(Root=1), stonep, h=(.012, .0065, .012), flat=True, low=None if gone else joined(turned([(1.18, .0), (1.18, .030), (1.170, .040), (1.05, .040)], 72), turned([(1.09, .039), (1.09, .068), (1.080, .078), (.910, .078), (.905, .072), (.905, .030)], 72)))
    RAY = 12; CR0, CR1 = .655, .880   # the ring of the gods
    def ray(P):
        r = np.hypot(P[:, 0], P[:, 2]); o = []; sd = []
        for n_, off, L, w in ((RAY, .0, .565, .060), (RAY, .5, .430, .040)): a, b, i = wedge(P, n_, off); s = (b - .13) / (L - .13); o.append(np.maximum(np.abs(a) - w * np.clip(1 - s, 0, 1) * np.clip(.25 + 3.2 * np.clip(s, 0, 1), 0, 1), np.maximum(.10 - b, b - L))); sd.append(np.sign(a))
        return o[0], o[1], r, np.where(o[0] < o[1], sd[0], sd[1])
    def god(P): u, v, e, i = cell(P, 12, CR0, CR1); return _attr(u * 1.02, v * 1.02, i) * (CR1 - CR0) / 2 / 1.02, e, i
    def face_(P):
        d = floor(P, [(.898, .074)], gone); a, b, r, sd = ray(P); y = np.abs(P[:, 1] - .07) < .03; d = d - .009 * y * sst(.004, -.008, np.minimum(a, b)) - .010 * y * sst(.15, .05, r); g, e, i = god(P); on = (r > CR0) * (r < CR1) * y
        return d + .008 * on * sst(.005, -.005, g) - .005 * y * (near(r - CR0, .010) + near(r - CR1, .010) + near(r - .605, .008))
    def facep(t):
        P = t['P']; k = value(t) + .03; a, b, r, sd = ray(P); c = tone(k - .20 - .10 * sst(.60, .30, r), 'bluepaint'); g, e, i = god(P); on = (r > CR0) * (r < CR1) * 1.
        c = mix(c, tone(k - .06 + .03 * (i % 2), 'redpaint'), on); c = np.where((r > .886)[:, None], tone(k, 'parian'), c)
        u = angle(P) / (2 * pi); sc = band(r, .612, .648, .002); w = (u * 48) % 1; wave = np.hypot((w - .42) * .085, r - .630) ; run = np.maximum(near(wave - .0085, .0035, .002), near(r - .630 - .010 * np.sin(u * 48 * 2 * pi), .004, .002)); c = mix(c, tone(k + .05, 'parian'), sc); c = mix(c, tone(k - .05, 'greenpaint'), sc * run)
        st = sst(.014, .010, star_dots(P)) * (r < .59) * (r > .2); c = mix(c, tone(k + .16, 'parian'), st * .8)
        rings = np.max([near(r - CR0, .010, .003), near(r - CR1, .010, .003), near(r - .605, .008, .003)], 0); spoke = on * sst(.007, .004, np.where(np.minimum(r - CR0, CR1 - r) > e + 1e-5, e, 9.)); sun = np.maximum(sst(.004, -.002, a), sst(.004, -.002, b)) * (r < .60); hub = sst(.135, .131, r)
        gl = on * sst(.004, -.004, g); m = np.max([rings, spoke, sun, hub], 0); c = np.where((m > .5)[:, None], gold(t), dark(c, m)); c = shade(c, sun * (r > .135) * (.17 + .20 * sd))   # every ray is cut like a gem: one side in light, one in shade
        c = mix(c, tone(k + (-.02 if gone else .18), 'ochre'), gl); c = shade(c, .5 * on * near(g - .007, .004, .004)); pet = np.abs(((u * 8) % 1) - .5) * 2; c = mix(c, tone(k - .08, 'redpaint'), hub * near(r - .078 - .022 * (1 - pet), .006, .003)); c = mix(c, tone(k + .1, 'ember'), sst(.040, .034, r))
        if gone: return sooty(t, c, True)
        return glow(c, np.clip(gl * 1. + .75 * sun * sst(.12, .30, r) + .9 * sst(.040, .034, r) + .30 * hub, 0, 1))
    add('disk', face_, (-.91, .0 if gone else .025, -.91), (.91, .105, .91), 2600 if not gone else 3000, disk, facep, h=(.0085, .0060, .0085), flat=True, res=1.25, low=None if gone else joined(turned([(.898, .030), (.898, .070), (.894, .074), (.20, .0765), (.02, .080)], 64)))
    # six slender columns, each with a bronze tripod and a fire
    TOP = .545; R = lambda y: prof(y, [(.13, .050), (.34, .049), (.50, .041)])
    def post(P):
        q, i = at_post(P); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; th = np.arctan2(q[:, 0], q[:, 2]); d = np.minimum(slab(q, .082, .05, .108, .008), np.hypot(r - .055, (y - .122)) - .019); d = np.minimum(d, smax((r - R(y) + .0065 * np.sqrt(np.clip(1 - (1 - np.abs(np.sin(th * 5))) ** 2, 0, 1))) * .9, np.maximum(.10 - y, y - .52), .004)); ec = smax((r - prof(y, [(.495, .040), (.515, .052), (.535, .072)])) * .8, np.maximum(.495 - y, y - .537), .004); d = np.minimum(d, np.minimum(ec, slab(q, .078, .533, TOP + .012, .006)))
        if gone: h = A(HIGH)[i]; return smax(d, y - (.10 + h * .55 + .035 * noise(P * [1, 0, 1] + i[:, None], 24) + .35 * q[:, 0]), .006)
        return d
    def postp(t):
        q, i = at_post(t['P']); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; th = np.arctan2(q[:, 0], q[:, 2]); k = value(t) + .03 - .10 * (1 - sst(0, .55, np.abs(np.sin(th * 5)))) * band(y, .14, .49); c = tone(k, 'parian'); rd = np.maximum(band(y, .508, .534) * (r < .08), (y < .106) * (t['N'][:, 1] < .5) * band(y, .083, .100)); c = coat(t, c, k, rd, 'redpaint', .5); g = np.maximum(band(y, .106, .141) * (r < .078), band(y, .537, .560)); c = grown(t, c, k, y - .05, .12); return sooty(t, np.where((g > .5)[:, None], gold(t), dark(c, g)), gone)
    lows = lambda prof_, n: [turned(prof_, n, (0, RING), by=a) for a in POSTS]
    add('posts', post, (-1.20, .04, -1.20), (1.20, TOP + .03, 1.20), 2100 if not gone else 1800, Wt(Root=1), postp, h=(.0070, .0085, .0070), flat=True, low=None if gone else joined(*lows([(.082, .070), (.082, .100), (.074, .108), (.03, .108)], 0), *lows([(.064, .106), (.074, .122), (.064, .139), (.050, .142), (.049, .34), (.041, .498), (.052, .515), (.072, .535)], 9), *lows([(.060, .533), (.078, .533), (.078, TOP + .006), (.070, TOP + .012), (.01, TOP + .012)], 0)))
    if gone:
        L3 = lying_posts()
        def drums(P): return np.min([(lambda T, O: np.maximum(np.linalg.norm(O, axis=1) - .056 + .008 * np.abs(np.sin(np.arctan2(O[:, 1], O @ nrm(np.cross(b - a, A([0, 1., 0])))) * 5)), np.maximum(-(P - a) @ nrm(b - a), (P - b) @ nrm(b - a)) + .02 * noise(P, 22)))(*along(P, A([a - (b - a) * .1, b + (b - a) * .1]))[:2]) for a, b in L3], 0)
        add('fallen', drums, (-1.15, -.01, -1.15), (1.15, .17, 1.15), 700, Wt(Root=1), lambda t: sooty(t, grown(t, tone(value(t), 'parian'), value(t), t['P'][:, 1], .12), True), h=.0085)
        H_ = [(A([a * np.sin(b), .05, a * np.cos(b)]), A([s, s * .6, s * .8]), turn3(b * 3, .3 * np.sin(b * 5), .3 * np.cos(b * 7))) for a, b, s in ((.55, .6, .055), (.72, 1.5, .040), (.30, 2.6, .048), (.95, 3.3, .050), (.66, 4.1, .060), (.45, 5.2, .038), (1.05, .2, .042), (.85, 5.7, .050))]
        add('blocks', lambda P: blocks(P, H_), (-1.15, -.01, -1.15), (1.15, .14, 1.15), 500, Wt(Root=1), lambda t: sooty(t, tone(value(t), 'parian'), True), h=.0095)
        T3 = [(A([.60, .05, .30]), turn3(.4, 1.25, 0)), (A([-.52, .06, .40]), turn3(-1., 1.1, .3))]
        add('bowls', lambda P: np.min([(lambda q: np.maximum(np.abs(np.hypot(q[:, 0], q[:, 2]) - prof(q[:, 1], [(-.05, .01), (-.02, .062), (.03, .085)])) - .008, np.abs(q[:, 1] + .01) - .042))((P - c) @ M) for c, M in T3], 0), (-.7, -.01, .15), (.75, .18, .55), 420, Wt(Root=1), lambda t: sooty(t, bronze(t), True), h=.0060); return K
    BY_ = .735   # the fire bowls
    def tri(P):
        q, i = at_post(P); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; a, b, _ = wedge(q, 3, .5); s = np.stack([a, y, b], 1); d = np.minimum(cap(s, (0, TOP + .008, .070), (0, .700, .052), .0105, .0085), cap(s, (0, .700, .052), (0, BY_ + .015, .082), .0085, .0085)); d = np.minimum(d, cap(s, (0, .640, .012), (0, .640, .056), .006)); d = np.minimum(d, ell(s, (0, TOP + .018, .074), (.014, .012, .018)))
        bo = np.maximum(r - prof(y, [(.672, .012), (.690, .045), (.715, .070), (BY_ + .012, .082)]), np.maximum(.672 - y, y - BY_ - .012)) * .8; bo = smax(bo, -ell(q, (0, BY_ + .032, 0), (.072, .045, .072)), .004); d = np.minimum(d, bo); d = np.minimum(d, np.hypot(r - .081, y - BY_ - .012) - .0095)
        c, e, j = wedge(q, 3, 0.); return np.minimum(d, smax(np.abs(np.hypot(c, y - BY_ - .040) - .024) - .0065, np.abs(e - .083) - .0065, .003))
    def trip(t): q, i = at_post(t['P']); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; c = bronze(t); g = np.maximum(near(y - BY_ - .012, .011, .003) * (r > .068), (y > BY_ + .024) * 1.); g = np.maximum(g, (y < TOP + .030) * 1.); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); inn = (r < .070) * (y > .690) * (t['N'][:, 1] > .3); h = np.clip(1.3 * noise(t['P'], 30) - .1, 0, 1); return glow(mix(c, tone(h, 'ember'), inn * 1.), inn * (.5 + .5 * h))
    add('tripods', tri, (-1.20, TOP, -1.20), (1.20, .82, 1.20), 2700, Wt(Root=1), trip, h=.0052, res=1.1); return K

# ---------------------------------------------------------------- the Balance: the ceiling of stars
def stars(gone=False):
    K = site([('Disk', 'Root', (0, .06, 0))]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); disk = Wt(Root=1) if gone else Wt(Disk=1)
    def stone(P): d = floor(P, [(1.18, .040), (1.09, .078)], gone); return smax(d, -np.maximum(np.hypot(P[:, 0], P[:, 2]) - .905, .030 - P[:, 1]), .006)
    def stonep(t):   # a ring of water signs, and the coloured strokes of a cornice outside it
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .02; c = tone(k, 'limestone'); u = angle(P) / (2 * pi); top = t['N'][:, 1] > .5; out = r > 1.092; d, n = courses(np.where(out, u * 18, u * 24 + .5), y * 0 + .5, 1., 1., 0.); c = joint(shade(c, .12 * (n - .5)), d * r * 2 * pi / 22, (out | (r > 1.055)) * 1.)
        wa = top * (r < 1.06) * band(r, .948, 1.036, .003); tri = np.abs(((u * 72) % 1) - .5) * 4 - 1; c = coat(t, c, k - .04, wa, 'bluepaint', .8); ln = np.max([near(r - j - .0075 * tri, .0042, .002) for j in (.968, .992, 1.016)], 0) * wa; c = mix(c, tone(k + .16, 'parian'), ln)
        s = np.floor(u * 96) % 4; f = (u * 96) % 1; st = out * top * band(r, 1.105, 1.166, .003) * sst(.10, .16, np.minimum(f, 1 - f)); c = coat(t, c, k, st * (s == 0), 'bluepaint'); c = coat(t, c, k, st * (s == 2), 'redpaint'); c = coat(t, c, k, st * (s % 2 == 1), 'greenpaint', .9); c = drifted(t, c, k, (1.20 - r) * .8 + .02 * (y > .05), .16 if not gone else .5)
        g = np.max([near(r - .925, .013, .003), near(r - 1.046, .006, .003) * top], 0) * (r < 1.06) * (1 - .6 * gone); return sooty(t, np.where((g > .5)[:, None], gold(t), dark(c, g)), gone)
    add('steps', stone, (-1.2, -.01, -1.2), (1.2, .10, 1.2), 1500 if not gone else 2600, Wt(Root=1), stonep, h=(.012, .0065, .012), flat=True, low=None if gone else joined(turned([(1.18, .0), (1.18, .030), (1.170, .040), (1.05, .040)], 72), turned([(1.09, .039), (1.09, .068), (1.080, .078), (.910, .078), (.905, .072), (.905, .030)], 72)))
    SR0, SR1 = .690, .880
    def signs(P): u, v, e, i = cell(P, 18, SR0, SR1); return sign(u * 1.10, v * 1.10, (i * 7 + i // 3) % 10) * (SR1 - SR0) / 2 / 1.10, e, i
    def night(P):   # three rings of five-pointed stars
        o = np.full(len(P), 9.)
        for n_, R_, off in ((16, .625, 0.), (16, .535, .5), (12, .445, 0.)): a, b, i = wedge(P, n_, off); o = np.minimum(o, star5(a, b - R_, .043))
        return o
    def petals(P):   # a blue lotus seen from above: three rows of pointed petals, the inner on top
        r = np.hypot(P[:, 0], P[:, 2]); o = []
        for n_, off, L, w in ((10, 0., .245, .060), (10, .5, .320, .066), (10, 0., .375, .070)): a, b, i = wedge(P, n_, off); s = np.clip((b - .05) / (L - .05), 0, 1); o.append(np.maximum(np.abs(a) - w * np.sin(pi * np.clip(s * .80 + .17, 0, 1)) ** .8 * (1 - sst(.80, 1., s) * .55), b - L)); o.append(a); o.append(s)
        return o, r
    def face_(P):
        d = floor(P, [(.898, .074)], gone); y = np.abs(P[:, 1] - .07) < .03; o, r = petals(P); lift = np.max([.010 * sst(.004, -.006, o[3 * j]) * (1 - .35 * j) * (.5 + .5 * o[3 * j + 2]) for j in range(3)], 0); d = d - y * lift - .016 * y * sst(.085, .03, r); g, e, i = signs(P); on = (r > SR0) * (r < SR1) * y
        return d + .008 * on * sst(.005, -.005, g) - .005 * y * (near(r - SR0, .010) + near(r - SR1, .010) + near(r - .395, .008)) - .004 * y * sst(.003, -.003, night(P)) * (r < SR0) * (r > .40)
    def facep(t):
        P = t['P']; k = value(t) + .02; o, r = petals(P); c = tone(k - .30 + .10 * sst(.4, .7, r), 'bluepaint'); g, e, i = signs(P); on = (r > SR0) * (r < SR1) * 1.; c = mix(c, tone(k, 'limestone'), on); c = coat(t, c, k - .14, on * sst(.006, .012, e), 'bluepaint', .6); c = np.where((r > .886)[:, None], tone(k, 'limestone'), c)
        st = sst(.002, -.002, night(P)) * (r < SR0 - .01) * (r > .405); pool = (r < .387) * 1.; c = mix(c, tone(k - .16, 'greenpaint'), pool)
        for j, (col, k1) in enumerate((('parian', .06), ('bluepaint', .16), ('bluepaint', .0))[::-1]):
            q, a, s = o[3 * (2 - j):3 * (2 - j) + 3]; m = sst(.002, -.002, q) * pool; c = mix(c, tone(k + k1 - .22 * (1 - s) - .05 * np.sign(a), col), m); c = shade(c, .5 * m * near(q + .003, .002, .002) + .18 * m * near(a, .002, .002))
        rings = np.max([near(r - SR0, .010, .003), near(r - SR1, .010, .003), near(r - .395, .008, .003)], 0); spoke = on * sst(.006, .003, np.where(np.minimum(r - SR0, SR1 - r) > e + 1e-5, e, 9.)); hub = sst(.072, .068, r); gl = on * sst(.004, -.004, g); m = np.max([rings, spoke, hub, st], 0); c = np.where((m > .5)[:, None], gold(t), dark(c, m)); c = mix(c, tone(k + (-.02 if gone else .22), 'ochre'), gl); c = shade(c, .45 * on * near(g - .007, .004, .004)); dots = near(cells(P * [1, 0, 1] + [.3, .1, .2], .022)[2] * .022, .006, .002) * hub; c = shade(c, .4 * dots)
        if gone: return sooty(t, c, True)
        lit = np.max([sst(.002, -.002, o[3 * j]) * pool * sst(.1, .8, o[3 * j + 2]) * (.75 - .18 * j) for j in range(3)], 0); return glow(c, np.clip(gl * 1. + .9 * st + lit + .6 * hub, 0, 1))
    add('disk', face_, (-.91, .0 if gone else .025, -.91), (.91, .105, .91), 2600 if not gone else 3000, disk, facep, h=(.0085, .0060, .0085), flat=True, res=1.25, low=None if gone else joined(turned([(.898, .030), (.898, .070), (.894, .074), (.38, .0755), (.25, .082), (.06, .090), (.01, .092)], 64)))
    # six obelisks, their tips gilded and catching the light, as they were
    OH = .74; W_ = lambda y: .066 - .030 * np.clip((y - .11) / (OH - .11), 0, 1)
    def post(P):
        q, i = at_post(P); y = q[:, 1]; x = np.maximum(np.abs(q[:, 0]), np.abs(q[:, 2])); d = np.minimum(slab(q, .092, .05, .105, .007), smax(x - W_(y), np.maximum(.09 - y, y - OH), .005))
        if gone: h = A(HIGH)[i]; return smax(d, y - (.11 + h * .8 + .03 * noise(P * [1, 0, 1] + i[:, None], 24) + .5 * q[:, 0] + .25 * q[:, 2]), .006)
        return np.minimum(d, smax(x * .88 + (y - OH) * .40 - W_(OH) * .88 - .003, OH - .008 - y, .003))
    def postp(t):
        q, i = at_post(t['P']); y = q[:, 1]; u, w, f = face(q); k = value(t) + .03; c = tone(k, 'limestone'); sh = (y > .115) * (y < OH - .01) * (w < .07) * 1.; n = np.floor(i * 3 + f + np.floor((y - .135) / .098) * 7); v = ((y - .135) / .098) % 1; on = sh * (y > .135) * (y < .135 + .098 * 6); W0 = W_(y); d = sign(u / (W0 * .66), (v - .5) * 2 * .98 / .84, n.astype(int) % 10) * W0 * .66; m = on * sst(.0025, -.0025, d) * (t['N'][:, 1] < .45); c = mix(c, tone(k - .10, 'bluepaint'), m); ed = sh * (t['N'][:, 1] < .45) * near(np.abs(u) - W0 * .86, .0026, .0015); c = mix(c, tone(k - .02, 'redpaint'), ed * .8)
        g = np.maximum(near(y - .102, .010, .002) * (w > .07), (y > OH - .012) * 1.); c = drifted(t, c, k, y - .05, .14); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); c = sooty(t, c, gone); return c if gone else glow(c, np.clip((y > OH - .006) * .85 + .8 * m, 0, 1))
    lows = lambda prof_: [turned(prof_, 0, (0, RING), by=a, corner=.004) for a in POSTS]
    add('posts', post, (-1.20, .04, -1.20), (1.20, OH + .10, 1.20), 1100 if not gone else 1500, Wt(Root=1), postp, h=(.0060, .0085, .0060), flat=True, res=1.25, low=None if gone else joined(*lows([(.092, .070), (.092, .098), (.085, .105), (.05, .105)]), *lows([(.066, .104), (W_(OH), OH - .002)]), *lows([(W_(OH) + .004, OH - .006), (.001, OH + .088)])))
    if gone:
        L3 = lying_posts()
        def sq(P, a, b, w0, w1): q = P - a; ax = nrm(b - a); L = np.linalg.norm(b - a); sd = nrm(np.cross(ax, A([0, 1., 0]))); up = np.cross(sd, ax); s = q @ ax / L; w = w0 + (w1 - w0) * np.clip(s, 0, 1); return np.maximum(np.maximum(np.abs(q @ sd), np.abs(q @ up)) - w, np.maximum(-s - .06 * noise(P, 20), s - 1) * L), s, q @ sd / w, q @ up / w
        def shafts(P): return np.min([sq(P, a + [0, .01, 0], b + [0, -.01, 0], .058, .042)[0] for a, b in L3], 0)
        def shaftp(t):
            P = t['P']; k = value(t); c = tone(k, 'limestone')
            for a, b in L3: d, s, x, z = sq(P, a + [0, .01, 0], b + [0, -.01, 0], .058, .042); L = np.linalg.norm(b - a); on = (d < .01) * (np.abs(x) < .9); v = (s * L / .098) % 1; c = mix(c, tone(k - .08, 'bluepaint'), on * sst(.05, -.05, sign(x / .7, (v - .5) * 2.1, np.floor(s * L / .098 + 5).astype(int) % 10)))
            return sooty(t, drifted(t, c, k, P[:, 1], .14), True)
        add('fallen', shafts, (-1.15, -.01, -1.15), (1.15, .18, 1.15), 500, Wt(Root=1), shaftp, h=.0080, flat=True, res=1.1)
        TP = [(A([.52, .035, .12]), turn3(.4, 1.9, .2)), (A([-.60, .05, .50]), turn3(-1., 1.1, .3))]
        add('tips', lambda P: np.min([(lambda q: np.maximum(np.maximum(np.abs(q[:, 0]), np.abs(q[:, 2])) * .88 + q[:, 1] * .40 - .018, -.045 - q[:, 1]))((P - c) @ M) for c, M in TP], 0), (-.75, -.02, .0), (.68, .15, .65), 120, Wt(Root=1), lambda t: gold(t), h=.0060, flat=True)
        H_ = [(A([a * np.sin(b), .05, a * np.cos(b)]), A([s, s * .6, s * .8]), turn3(b * 3, .3 * np.sin(b * 5), .3 * np.cos(b * 7))) for a, b, s in ((.55, .9, .055), (.72, 1.9, .040), (.30, 2.9, .048), (.95, 3.6, .050), (.66, 4.4, .060), (.45, 5.5, .038), (1.05, .5, .042), (.85, 6.0, .050))]
        add('blocks', lambda P: blocks(P, H_), (-1.15, -.01, -1.15), (1.15, .14, 1.15), 500, Wt(Root=1), lambda t: sooty(t, tone(value(t), 'limestone'), True), h=.0095)
    return K
def star_dots(P):
    "small stars scattered between the rays: how far from the nearest"
    e, c, d = cells(P * [1, 0, 1] + [.3, .1, .2], .085); return np.where(c > .45, d * .085, 9.)

ALL = dict(twelve=twelve, stars=stars, twelve_ruin=lambda: twelve(True), stars_ruin=lambda: stars(True))
if __name__ == '__main__':
    n, T = sys.argv[1], int(os.environ.get('T', 3072)); finish('Shrine', ALL[n], sys.argv[2], T, T // 2, moves='shrine_moves:' + ('STILL' if 'ruin' in n else 'CLIPS'))
