"""What stands on the two terraces where heroes arrive, heal and shop: the shops and who keeps them, who watches over the springs, and the low walls.
python market.py forge|kiosk|asclepius|cippus|parapet|screen|pier|pillar|bench|kerb out.pkl

The shops are kept by the two craftsmen among the gods. Hephaestus stands at his anvil in the blue cap that Porphyry says he was given, before a small treasury such as cities built
for their offerings at Delphi. Ptah, whom Greeks in Memphis took for the same god, has his close cap, his straight beard and the sceptre he holds with both hands, and stands on the sign for what is right.
Beside him gold is weighed against a stone, as in the tombs of Thebes. The springs belong to Asclepius, with the snake on his staff, and to Horus the child, who stands on crocodiles on a healing stela:
water poured over its signs was drunk as medicine. One unit is 100 in the game, and every front looks along +Z."""
from temples import *
from temples import _attr
import gods, towers
from gods import put, grip, fist, limb, elbow, frame3, near_to, ridged
from guardians import mir

RAMPS.update(iron=['0a0c18', '1c2234', '343d52', '56627a', '8290a4', 'b8c4d0', 'f4faff'], tan=['3c1420', '78342c', 'b0603c', 'd48e58', 'ecb888', 'f8dab6', 'fff4e0'], felt_blue=['0c1440', '1a2c7c', '2850b4', '4680d8', '78ace8', 'b4d4f6', 'eaf6ff'],
    curl=['140a10', '2c1618', '4a2820', '6c402a', '946040', 'c0906a', 'ecd0b0'], hide=['1e0e12', '40201c', '683826', '905636', 'b87c50', 'dcae80', 'f8e0c0'], timber_=['28121a', '52281e', '804426', 'a86638', 'cc8e58', 'e8bc8c', 'fce6c8'],
    basalt=['06080e', '10161e', '1e2a32', '34454a', '54686a', '86989a', 'd0dcda'], scale=['06200e', '0c4420', '1c7434', '44a44c', '86cc68', 'c8ec9c', 'f8ffdc'])
MATERIAL.update(iron='polish', tan='glaze', felt_blue='plaster', curl='plaster', hide='plaster', timber_='plaster', basalt='glaze', scale='glaze')

def parts_of(make):
    "the pieces another sculpt is made of, without building it"
    out, first = {}, gods.site
    def watch(bones):
        K = first(bones)
        def add(name, f, lo, hi, tris, w, paint, h=.0065, low=None, **k): out[name] = (f, A(lo, float), A(hi, float), tris, paint, h, k)
        K.add = add; return K
    gods.site = watch; make(); gods.site = first; return out
def lend(K, name, part, bone, at, S, flip=False, turn=0., tris=.5, h=1.6, paint=None, **swap):
    "one of those pieces, sized, turned and moved. swap: other colours for its own"
    f, lo, hi, n, own, h0, k = part; R = turn3(turn, 0, 0); m = A([-1, 1, 1]) if flip else A([1, 1, 1]); at = A(at, float); back = lambda P: ((P - at) @ R) / S * m
    c = A([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) * m * S @ R.T + at
    def painted(t):
        t = {**t, 'P': back(t['P']), 'N': (t['N'] @ R) * m}; was = {c_: RAMPS[c_] for c_ in swap}
        for c_, v in swap.items(): RAMPS[c_] = RAMPS[v]
        try: return (paint or own)(t)
        finally: RAMPS.update(was)
    K.add(name, lambda P: f(back(P)) * S, c.min(0) - .005, c.max(0) + .005, int(n * tris), K.Wt(**{bone: 1}), painted, h=tuple(np.broadcast_to(A(h0, float), 3) * S * h), **{a: b for a, b in k.items() if a in ('res', 'soft')})
def borrow(K, all_, names, bone, *a, **k):
    for n in names: lend(K, n, all_[n], bone, *a, **k)
def gilded(c, g, gold, t): return np.where((g > .5)[:, None], gold(t), dark(c, np.clip(g, 0, 1)))
def planks(t, k, u, v, w=.11): i = np.floor(u / w); f = u / w - i; return shade(tone(k + .10 * (np.sin(i * 12.9) * .5) + .10 * (noise(t['P'] * [2, 2, 2] + i[:, None], 9) - .5), 'timber_'), .45 * sst(.07, .02, np.minimum(f, 1 - f)))

# ---------------------------------------------------------------- what both shops have
def chest(K, at, turn, gold, greek):
    "an open chest full of gold"
    R = turn3(turn, 0, 0); at = A(at, float); W, H, D = .23, .17, .15; back = lambda P: (P - at) @ R
    def heap(q): e, c, d = cells(q + 5, .045); return np.maximum(ell(q, (0, H - .01, 0), (W * .97, .095, D * .97)) - .010 * (1 - d), .10 - q[:, 1])
    def body(P): q = back(P); d = np.maximum(bx(q, (0, H / 2 + .01, 0), (W, H / 2 + .01, D), .012), -bx(q, (0, H, 0), (W - .03, .07, D - .03), .004)); l = (q - A([0, H + .015, -D])) @ turn3(0, -1.15, 0); return np.min([d, bx(l, (0, .025, D), (W + .008, .026, D), .016), heap(q)], 0)
    def paint(t):
        q = back(t['P']); k = K.value(t) + .03; c = planks(t, k, q[:, 1] + .02, q[:, 0], .075); x, y, z = q.T; he = heap(q) < .004; g = np.max([near(np.abs(x) - W * .62, .018, .003), near(np.abs(x) - W, .010, .003), (near(y - H - .01, .014, .003)) * (z > -D + .01), he * 1.], 0)
        return gilded(c if greek else mix(c, tone(k, 'bluepaint'), near(y - .09, .035, .003) * (np.abs(x) < W * .55)), g, gold, t)
    c = A([(x, y, z) for x in (-W - .04, W + .04) for y in (-.01, H + .36) for z in (-D - .10, D + .03)]) @ R.T + at; K.add('chest', body, c.min(0), c.max(0), 620, K.Wt(Root=1), paint, h=.0078)
def jar(P, at, s, pr): q = (P - A(at)) / s; r = np.hypot(q[:, 0], q[:, 2]); return smax(np.abs(r - prof(q[:, 1], pr) + .018) * .8 - .018, np.maximum(q[:, 1] - pr[-1][0], .01 - q[:, 1]), .008) * s
AMPHORA = [(0, .07), (.05, .09), (.34, .21), (.56, .22), (.72, .13), (.80, .075), (.95, .07), (1., .10)]; POT = [(0, .10), (.12, .22), (.34, .28), (.54, .20), (.64, .13), (.72, .16)]

def forge():
    K = site([('Chest', 'Root', (0, 1.0, .02)), ('ArmR', 'Chest', (-.27, 1.43, -.06))]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal(), metal('brass'); w = Wt(Root=1)
    # ---- a step, a small treasury with two columns in front, and its tiled gable
    HX, HZ, Y0 = 1.16, .80, .085; WX, WZ0, WZ1, WY = 1.0, -.72, -.20, 1.50
    def step(P): return np.minimum(bx(P, (0, .02, 0), (HX, .022, HZ)), bx(P, (0, .055, -.01), (HX - .05, .030, HZ - .05)))
    def stepp(t): P = t['P']; k = value(t) + .03; c = tone(k, 'parian'); top = t['N'][:, 1] > .5; d, n = courses(P[:, 0], P[:, 2], .26, .36); c = joint(shade(c, .12 * (n - .5) * top), d, top); e = np.minimum(HX - .05 - np.abs(P[:, 0]), HZ - .05 - np.abs(P[:, 2] + .01)); c = coat(t, c, k, top * band(e, .025, .060, .002), 'redpaint', .6); return grown(t, c, k, P[:, 1] * 2 + e * .5, .3)
    add('step', step, (-1.18, -.01, -.82), (1.18, .10, .82), 120, w, stepp, h=.012, flat=True, low=joined(squared((0, 0), HX, HZ, [(0, 0), (0, .036), (-.006, .042), (-.2, .042)]), squared((0, -.01), HX - .05, HZ - .05, [(0, .03), (0, .079), (-.006, .085), (-.5, .085)])))
    def cella(P): d = bx(P, (0, (Y0 + WY) / 2, WZ0 + .05), (WX, (WY - Y0) / 2, .05)); return np.minimum(d, bx(mir(P), (WX - .05, (Y0 + WY) / 2, (WZ0 + WZ1) / 2), (.05, (WY - Y0) / 2, (WZ1 - WZ0) / 2)))
    def cellap(t):   # the inside is red, and shields and swords hang on it
        P, N = t['P'], t['N']; x, y, z = P.T; u = wallwise(P, N, 0, 0); k = value(t) + .03; c = tone(k, 'parian'); d, n = courses(u, y - Y0, .16, .30); c = joint(shade(c, .12 * (n - .5)), d); inn = (z > WZ0 + .09) * (np.abs(x) < WX - .09) * 1.; c = coat(t, c, k, inn, 'redpaint', .25); c = coat(t, c, k - .02, band(y, Y0, .28) * (1 - inn), 'bluepaint', .7)
        m = (meander(u * 7.5, (y - 1.36) / .10) < .115) * band(y, 1.36, 1.46, .002); c = mix(c, tone(k + .08, 'ochre'), m * inn); return gilded(c, np.maximum(near(y - 1.34, .010, .002), near(y - .30, .008, .002)) * 1., gold, t)
    add('cella', cella, (-1.02, Y0 - .02, -.74), (1.02, WY + .01, -.18), 200, w, cellap, h=.012, flat=True, low=joined(squared((0, WZ0 + .05), WX, .05, [(0, Y0), (0, WY)]), *[squared((s * (WX - .05), (WZ0 + WZ1) / 2), .05, (WZ1 - WZ0) / 2, [(0, Y0), (0, WY)]) for s in (-1, 1)]))
    CX = .93; CZ = -.13
    def cols(P): q = mir(P) - A([CX, 0, CZ]); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; an = np.arctan2(q[:, 0], q[:, 2]); d = smax((r - prof(y, [(Y0, .088), (.6, .084), (1.34, .066)]) + .007 * np.abs(np.sin(an * 7))) * .9, np.maximum(Y0 - y, y - 1.36), .004); d = np.minimum(d, smax(r - prof(y, [(1.34, .068), (1.42, .105)]), np.maximum(1.34 - y, y - 1.43), .004)); return np.minimum(d, slab(q, .112, 1.425, WY, .005))
    def colp(t): q = mir(t['P']) - A([CX, 0, CZ]); y = q[:, 1]; an = np.arctan2(q[:, 0], q[:, 2]); k = value(t) + .04 - .10 * (1 - sst(0, .5, np.abs(np.sin(an * 7)))) * (y < 1.33); c = tone(k, 'parian'); c = coat(t, c, k, band(y, 1.43, 1.50), 'bluepaint', .6); return gilded(c, near(y - 1.35, .012, .003), gold, t)
    add('columns', cols, (-1.05, Y0 - .01, -.25), (1.05, WY + .01, 0), 620, w, colp, h=.0095, flat=True, low=joined(*[turned(r, n, (s * CX, CZ)) for s in (-1, 1) for r, n in (([(.086, Y0), (.082, .6), (.064, 1.34), (.104, 1.425)], 14), ([(.112, 1.425), (.112, WY)], 0))]))
    EX, EZ0, EZ1, RH = 1.10, -.80, .02, .42; zm, zh = (EZ0 + EZ1) / 2, (EZ1 - EZ0) / 2; ys = lambda x: 1.62 + RH * (1 - np.abs(x) / EX)
    def roof(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], np.abs(P[:, 2] - zm); beam = bx(P, (0, 1.565, zm), (EX - .05, .07, zh - .03)); sl = (y - ys(x)) * .93; rib = .012 * np.abs(np.cos(P[:, 2] * pi / .103)) ** 6; s = smax(smax(sl - .035 - rib, -sl - .016, .004), np.maximum(z - zh, x - EX - .02), .004); g = np.maximum(np.maximum(sl, 1.62 - y), z - zh + .07); return np.min([beam, s, g, smax(np.abs(P[:, 0]) - .035, np.maximum(np.abs(y - 1.62 - RH - .03) - .03, z - zh - .01), .01)], 0)
    def roofp(t):   # tiles, a painted gable with his hammer in gold on it, and red and blue blocks under the eaves
        P, N = t['P'], t['N']; x, y, z = P.T; k = value(t); sl = (y - ys(x)) * .93; c = tone(k + .04, 'parian'); D = (EX - np.abs(x)) / .93; rw = np.floor(D / .125); f = D / .125 - rw; u = z / .103; n = np.abs(np.sin(np.floor(u + .5) * 12.9 + rw * 78.2) * 437.5) % 1; cov = np.abs(u % 1 - .5) * 2
        on = (sl > .012) * (N[:, 1] > .3); kt = k + .02 + .15 * (n - .5) + .10 * (cov - .4) - .20 * sst(.84, 1., f) - .12 * sst(.25, .0, np.abs(cov - .30)); c = mix(c, tone(np.minimum(kt, .80), 'tile'), on * 1.); ga = (np.abs(z - zm) < zh - .03) * (y > 1.64) * (sl < -.01) * (N[:, 2] > .5); c = coat(t, c, k, ga * 1., 'bluepaint', .3); h = _attr(x / .165, (y - 1.80) / .165, np.full(len(x), 9)) * .165
        be = band(y, 1.495, 1.64) * (N[:, 1] < .5); i = np.floor(wallwise(P, N, 0, 0) / .105 + 50) % 2; c = coat(t, c, k, be * (i == 0), 'redpaint', .5); c = coat(t, c, k, be * (i == 1), 'bluepaint', .5); g = np.max([ga * sst(.004, -.002, h), near(y - 1.630, .012, .002) * (N[:, 1] < .7), near(y - 1.50, .010, .002), (np.abs(x) < .040) * (y > 1.62 + RH + .02) * 1., (sl < .03) * (sl > -.02) * (N[:, 2] > .6) * (y > 1.64)], 0)
        return gilded(c, g, gold, t)
    add('roof', roof, (-1.14, 1.48, -.83), (1.14, 2.14, .05), 1500, w, roofp, h=.0098, res=1.2, flat=True)
    # ---- wares on the wall and on the table: two shields, a helmet, a sword and spears
    SH = [(A([-.52, .40, -.535]), .25), (A([.50, .40, -.535]), .25)]
    def shields(P): return np.min([near_to(put(lambda q, r=r: np.minimum(smax(ell(q, (0, 0, -.06), (r, r, .13)), -q[:, 2], .006), np.hypot(np.hypot(q[:, 0], q[:, 1]) - r * .93, q[:, 2] - .008) - .016), c, turn3(0, -.38, 0)), P, c - .34, c + .34) for c, r in SH], 0)
    def shieldp(t):
        P = t['P']; i = P[:, 0] > 0; c0 = np.where(i[:, None], SH[1][0], SH[0][0]); q = (P - c0) @ turn3(0, -.38, 0); r = np.hypot(q[:, 0], q[:, 1]); k = value(t) + .05; h = np.where(i, _attr(q[:, 0] / .15, q[:, 1] / .15, np.zeros(len(r))), _attr(q[:, 0] / .15, q[:, 1] / .15, np.full(len(r), 4))) * .15; c = np.where(i[:, None], tone(k, 'bluepaint'), tone(k, 'redpaint')); return gilded(c, np.maximum(sst(.004, -.002, h), (r > .195) * 1.), bronze, t)
    add('shields', shields, (-.86, .08, -.70), (.86, .76, -.30), 520, w, shieldp, h=.0085)
    TB = A([-.74, 0, .36]); TH = .50
    def table(P): q = P - TB; return np.min([bx(q, (0, TH - .03, 0), (.30, .030, .23), .008), *[cap(q, (x, .06, z), (x * .94, TH - .04, z * .92), .030, .036) for x in (-.24, .24) for z in (-.17, .17)], bx(q, (0, .20, 0), (.24, .016, .17), .006)], 0)
    add('table', table, (-1.08, .06, .10), (-.40, TH + .01, .62), 260, w, lambda t: planks(t, value(t) + .05, t['P'][:, 2], t['P'][:, 0]), h=.0095, flat=True)
    HC = TB + A([-.10, TH + .005, -.04])
    def helm(q):   # a Corinthian helmet: a hood with a slit for the face, and a crest from front to back
        X = mir(q); d = blend(.03, ell(X, (0, .20, -.01), (.118, .135, .150)), ell(X, (0, .08, .01), (.108, .12, .135))); d = smax(np.abs(d + .010) - .010, .004 - q[:, 1], .004); eye = ell(X, (.050, .155, .15), (.036, .018, .10)); slit = np.maximum(np.maximum(np.abs(q[:, 0]) - .012, q[:, 1] - .12), .05 - q[:, 2]); d = np.maximum(d, -np.minimum(eye, slit)); return d
    def crest(q): r = np.hypot(q[:, 1] - .17, q[:, 2] + .02); a = np.arctan2(q[:, 2] + .02, q[:, 1] - .17); return smax(np.maximum(np.abs(r - .225) - .050 - .006 * np.sin(a * 26), np.abs(a + .25) * .2 - .30), np.abs(q[:, 0]) - .020, .010)
    T0 = turn3(.5, 0, 0); two = lambda q: np.minimum(helm(q), crest(q)); add('helmet', put(two, HC, T0, 1.05), HC + [-.34, -.01, -.34], HC + [.34, .50, .34], 900, w, lambda t: (lambda q: np.where((crest(q) < helm(q))[:, None], tone(value(t) + .06 - .10 * (np.sin(np.arctan2(q[:, 2], q[:, 1] - .17) * 26) > .2), 'redpaint'), bronze(t)))((t['P'] - HC) @ T0 / 1.05), h=.0070)
    SW = TB + A([.13, TH + .018, .02]); SR = turn3(-.25, 0, 0)
    def sword(q): bl = smax(np.abs(q[:, 1]) - .010, np.abs(q[:, 0]) - prof(q[:, 2], [(-.02, .020), (.12, .030), (.20, .024), (.27, .002)]), .004); return np.min([np.maximum(bl, np.maximum(-.05 - q[:, 2], q[:, 2] - .27)), bx(q, (0, 0, -.055), (.048, .014, .012), .005), cap(q, (0, 0, -.05), (0, 0, -.15), .013), ell(q, (0, 0, -.165), (.022, .018, .018))], 0)
    add('sword', put(sword, SW, SR, 1.05), SW + [-.18, -.02, -.24], SW + [.18, .05, .32], 240, w, lambda t: (lambda q: np.where((q[:, 2] > -.04)[:, None], tone(value(t) + .12, 'iron'), gold(t)))((t['P'] - SW) @ SR / 1.05), h=.0062)
    SP = [(A([1.10, .08, .10 + .0 * i]), A([.99 - .05 * i, 1.75 - .12 * i, -.02])) for i in (0,)] + [(A([1.00, .08, .16]), A([1.07, 1.62, .02]))]
    def spears(P): return np.min([np.minimum(cap(P, a, b, .014), smax(np.linalg.norm(np.cross(P - b, nrm(b - a)), axis=1) - prof((P - b) @ nrm(b - a), [(0, .018), (.05, .034), (.19, .002)]), np.maximum(-((P - b) @ nrm(b - a)), (P - b) @ nrm(b - a) - .19), .003)) for a, b in SP], 0)
    add('spears', spears, (.90, .07, -.08), (1.16, 1.98, .22), 260, w, lambda t: np.where((np.min([np.abs((t['P'] - b) @ nrm(b - a) - .1) for a, b in SP], 0) < .1)[:, None], bronze(t), tone(value(t) + .04, 'timber_')), h=.0078)
    chest(K, (-.28, .085, .60), .35, gold, True)
    def amph(P): d = jar(P, (.42, .085, .58), .50, AMPHORA); X = P - A([.42, .085, .58]); X = np.stack([np.abs(X[:, 0]), X[:, 1], X[:, 2]], 1) / .5; c = curve([(.075, .90, 0), (.17, .88, 0), (.21, .72, 0), (.19, .58, 0)], 12); T, O, D = along(X, c); return np.minimum(d, (np.linalg.norm(O, axis=1) - .022) * .5)
    def amphp(t): q = (t['P'] - A([.42, .085, .58])) / .5; y = q[:, 1]; th = angle(q) / (2 * pi); k = value(t) + .04; c = tone(k, 'tile'); bl = np.maximum(band(y, .62, 1.1), (y < .14) * 1.); m = (meander(th * 22, (y - .50) / .10) < .115) * band(y, .50, .60, .002); c = mix(c, tone(k - .12, 'iron'), np.maximum(bl, m)); fg = band(y, .22, .46) * (np.abs(((th * 6) % 1) - .5) < .30) * (_attr((((th * 6) % 1) - .5) * 5, (y - .34) * 9, np.floor(th * 6 + 12)) < 0); return mix(c, tone(k - .12, 'iron'), fg)
    add('amphora', amph, (.26, .08, .42), (.58, .60, .74), 420, w, amphp, h=.0072)
    # ---- the hearth with its coals, the anvil on its block, and what he is making
    HH = A([.74, 0, .26])
    def hearth(P): q = P - HH; r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; d = smax(r - prof(y, [(.06, .30), (.40, .27), (.44, .31), (.52, .31)]), np.maximum(.06 - y, y - .52), .010); d = smax(d, -np.maximum(r - .235, .42 - y), .008); e, c, dd = cells(q + 3, .060); return np.minimum(d, smax(ell(q, (0, .43, 0), (.235, .085, .235)) - .016 * (1 - dd), .40 - y, .004))
    def hearthp(t): q = t['P'] - HH; r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; k = value(t) + .02; c = tone(k, 'limestone'); d, n = courses(angle(q) / (2 * pi) * 9, (y - .06) / .115, 1., 1.); c = joint(shade(c, .2 * (n - .5)), d * .1); c = shade(c, .5 * sst(.30, .22, r) * (y > .40)); inn = (r < .232) * (y > .405); e, c_, dd = cells(q + 3, .060); h = np.clip(.95 - dd * 1.1 + .25 * (noise(t['P'], 20) - .5), 0, 1); return glow(mix(c, tone(h * .9, 'ember'), inn * 1.), inn * sst(.2, .7, h))
    add('hearth', hearth, (.40, .05, -.08), (1.08, .56, .60), 640, w, hearthp, h=.0085)
    AN = A([0, 0, .42])
    def anvil(P): q = P - AN; y = q[:, 1]; b = smax(np.hypot(q[:, 0], q[:, 2]) - .165 + .012 * np.abs(np.sin(angle(q) * 5)), np.maximum(.07 - y, y - .46), .012); return np.minimum(b, smax(np.maximum(np.abs(q[:, 0]) - prof(y, [(.45, .13), (.53, .10), (.60, .16), (.67, .175)]), np.abs(q[:, 2]) - prof(y, [(.45, .11), (.53, .08), (.60, .105), (.67, .105)])), np.maximum(.45 - y, y - .68), .008))
    def anvilp(t): q = t['P'] - AN; y = q[:, 1]; k = value(t); i = y > .455; c = np.where(i[:, None], tone(k + .10 + .16 * (y > .672), 'iron'), planks(t, k + .03, angle(q) * .165, y, .09)); return gilded(c, near(y - .38, .018, .003) * ~i, bronze, t)
    add('anvil', anvil, (-.20, .06, .24), (.20, .70, .62), 420, w, anvilp, h=.0082)
    IN = A([.03, .705, .43]); add('work', lambda P: bx(P - IN, (0, 0, 0), (.115, .020, .026), .008), IN - [.14, .04, .05], IN + [.14, .04, .05], 40, w, lambda t: glow(tone(.60 + .35 * sst(.1, -.1, t['P'][:, 0]) , 'ember'), np.ones(len(t['P']))), h=.007)
    # ---- Hephaestus: the arms, chest and head of the Zeus across the court, seen in a mirror, in a smith's tunic and apron
    S = .60; AT = A([0, .015, .13]); Z = parts_of(gods.zeus); Q = lambda P: (P - AT) / S * A([-1, 1, 1]); to = lambda *p: A(p) * A([-1, 1, 1]) * S + AT; skin = dict(ivory='tan', gilt='brass')
    torso = Z['torso'][0]
    def legs(P): X = mir(Q(P)); d = blend(.05, cap(X, (.17, 1.42, -.22), (.20, .80, -.16), .165, .115), cap(X, (.20, .80, -.16), (.20, .30, -.24), .112, .070)); return np.minimum(d, blend(.03, cap(X, (.20, .26, -.24), (.21, .185, .02), .085, .060), ell(X, (.20, .22, -.26), (.075, .10, .09))))
    def legp(t): X = mir(Q(t['P'])); k = value(t) + .05; y = X[:, 1]; bo = y < .52 + .03 * np.sin(X[:, 0] * 30); c = np.where(bo[:, None], tone(k, 'hide'), tone(k, 'tan')); return c
    add('legs', legs, to(.45, .11, -.45), to(-.45, 1.5, .18), 520, Wt(Root=1), legp, h=.0078)
    def tunic(P):
        q = Q(P); x, y, z = q.T; an = np.arctan2(x, z + .22); r = np.hypot(x / 1.12, z + .22); u = an * 9 / pi; sk = np.abs(r - prof(y, [(.80, .44), (1.2, .375), (1.62, .285), (1.74, .27)]) - .030 * sst(1.7, 1.1, y) * ridged(u)) * .8 - .020; sk = smax(sk, np.maximum(.82 + .02 * np.sin(an * 14) - y, y - 1.72), .012)
        body = np.abs(torso(q) * .8 - .030 - .012 * ridged((x + y) * 9)) - .018; cut = np.maximum(y - 2.04 - .95 * (-x), np.maximum(y - 2.50, 1.60 - y)); belt = np.hypot(np.maximum(np.abs(y - 1.70) - .035, 0), (r - .292) * 1.0) - .022; return np.min([sk, smax(body, cut, .02), belt], 0) * S
    def tunicp(t): q = Q(t['P']); x, y, z = q.T; k = value(t) + .04; c = tone(k, 'banner'); e = band(y, .86, .93, .004) * 1.; b = near(y - 1.70, .050, .004) * (np.hypot(x / 1.12, z + .22) > .285); g = np.maximum(e, near(y - 2.04 + .95 * x, .035, .004) * (y > 1.78)); c = gilded(c, g, gold, t); return np.where((b > .5)[:, None], tone(k, 'hide'), c)
    add('tunic', tunic, (-.34, .48, -.34), (.34, 1.54, .30), 1500, Wt(Chest=1), tunicp, h=.0078)
    def apron(P): q = Q(P); x, y, z = q.T; an = np.arctan2(x, z + .22); r = np.hypot(x / 1.12, z + .22); return smax(np.abs(r - prof(y, [(.70, .50), (1.2, .43), (1.62, .335), (1.74, .318)])) * .8 - .016, np.maximum(np.abs(an) - .62 - .10 * sst(1.7, .9, y), np.maximum(.68 - y, y - 1.68)) * .4, .010) * S
    add('apron', apron, (-.30, .38, -.0), (.30, 1.05, .34), 260, Wt(Chest=1), lambda t: (lambda q: tone(value(t) + .03 - .12 * (noise(t['P'], 22) > .62), 'hide'))(Q(t['P'])), h=.0078)
    L = lambda names, bone, **k: borrow(K, Z, names, bone, AT, S, True, **k)
    bare = lambda t: tone(value(t) + .05, 'tan'); L(['torso'], 'Chest', tris=.4, paint=bare); L(['head'], 'Chest', tris=.6, **skin); L(['armR', 'handR'], 'Chest', tris=.6, **skin); L(['handL'], 'ArmR', tris=.6, **skin)
    f, U, F = limb(*[A(gods.ZJ[n + 'L']) for n in ('Arm', 'Fore', 'Hand')], [(0, .146), (.25, .136), (.5, .118), (.8, .096), (1, .090)], [(0, .092), (.22, .108), (.5, .094), (.82, .066), (1, .062)])   # the other one has a robe over it
    add('arm', lambda P: f(Q(P)) * S, to(1.03, 1.64, -.40), to(.28, 2.50, .42), 420, Wt(ArmR=1), bare, h=.0078)
    hairp = lambda t: tone(value(t) + .02, 'curl'); L(['brows', 'beard'], 'Chest', tris=.45, paint=hairp); under = Z['hair'][0]; Z['hair'] = (lambda P: smax(under(P), P[:, 1] - 3.0, .02),) + Z['hair'][1:]; L(['hair'], 'Chest', tris=.35, paint=hairp)
    def cap_(P): q = Q(P) - A([0, 2.98, -.145]); r = np.hypot(q[:, 0], q[:, 2] * .94); y = q[:, 1]; return np.minimum(smax(np.abs(r - prof(y, [(-.02, .318), (.10, .300), (.22, .245), (.33, .150), (.40, .060), (.43, .01)])) * .8 - .016, np.maximum(-.03 - y, y - .44), .01), np.hypot(r - .326, np.maximum(np.abs(y + .005) - .020, 0)) - .018) * S
    add('pilos', cap_, to(.42, 2.92, -.58), to(-.42, 3.42, .28), 460, Wt(Chest=1), lambda t: (lambda q: gilded(tone(value(t) + .05, 'felt_blue'), (q[:, 1] < 3.005) * 1., gold, t))(Q(t['P'])), h=.0076)
    # his hammer, and the tongs that hold the iron
    GL, GR = gods.zhand('L')[2], gods.zhand('R')[2]; gh = to(*GL); fw = nrm(A([.30, .12, 1.])); up = nrm(A([0, 1, -.12]) - fw * (A([0, 1, -.12]) @ fw)); HM = np.stack([np.cross(up, fw), up, fw], 1)
    def hammer(q): return np.min([cap(q, (0, -.16, 0), (0, .30, 0), .020, .017), bx(q, (0, .31, .02), (.046, .050, .125), .012), np.maximum(ell(q, (0, .31, -.10), (.05, .052, .12)), q[:, 2] + .02)], 0)
    add('hammer', put(hammer, gh, HM), *around([gh + HM @ A(v) for v in ((0, -.2, 0), (0, .38, .2), (0, .38, -.2))], .08), 300, Wt(ArmR=1), lambda t: np.where((((t['P'] - gh) @ HM)[:, 1] > .24)[:, None], tone(value(t) + .12, 'iron'), tone(value(t) + .05, 'timber_')), h=.0068)
    g2 = to(*GR); e2 = IN + A([.11, .0, 0]); d2 = nrm(e2 - g2); sd = nrm(np.cross(d2, [0, 1, 0]))
    def tongs(P): return np.min([np.minimum(cap(P, g2 - d2 * .12 + sd * s * .030, g2 + d2 * .22 - sd * s * .004, .012), cap(P, g2 + d2 * .22 - sd * s * .004, e2 + sd * -s * .024, .012)) for s in (-1, 1)], 0)
    add('tongs', tongs, *around([g2 - d2 * .15, e2], .05), 220, Wt(Chest=1), lambda t: tone(value(t) + .08, 'iron'), h=.0066)
    return K
def kiosk():
    S = .60; AT = A([0, .17, .12]); SB = .52; bt = turn3(pi / 2, 0, 0); BAT = A([-.72, .085 - .44 * SB, .30]) - (A([gods.SC[0], 0, gods.SC[2]]) * SB) @ bt.T; bal = lambda *p: tuple((A(p) * SB) @ bt.T + BAT)   # where the scales stand
    SX, SY, SZ = gods.SC[0], gods.SCH, gods.SC[2]
    K = site([('Beam', 'Root', bal(SX, SY, SZ)), ('PanF', 'Beam', bal(SX, SY - .03, SZ + gods.ARMZ)), ('PanB', 'Beam', bal(SX, SY - .03, SZ - gods.ARMZ))]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal(), metal('brass'); w = Wt(Root=1)
    HX, HZ, Y0, WX, WZ0, WZ1, WY = 1.16, .80, .085, 1.0, -.74, -.20, 1.46
    def step(P): return bx(P, (0, .04, 0), (HX, .046, HZ), .008)
    def stepp(t): P = t['P']; k = value(t) + .02; c = tone(k, 'limestone'); top = t['N'][:, 1] > .5; d, n = courses(P[:, 0], P[:, 2], .26, .40); c = joint(shade(c, .13 * (n - .5) * top), d, top); e = np.minimum(HX - np.abs(P[:, 0]), HZ - np.abs(P[:, 2])); f = np.abs(((P[:, 0] + P[:, 2]) / .09) % 1 - .5); bo = top * band(e, .035, .075, .002); c = coat(t, c, k, bo * (f < .25), 'bluepaint', .6); c = coat(t, c, k, bo * (f >= .25), 'redpaint', .6); return drifted(t, c, k, P[:, 1] * 2 + e * .5, .28)
    add('step', step, (-1.18, -.01, -.82), (1.18, .10, .82), 60, w, stepp, h=.012, flat=True, low=squared((0, 0), HX, HZ, [(0, 0), (0, .078), (-.008, .086), (-.8, .086)]))
    # ---- the shrine behind him: three walls with signs, a front of two papyrus columns under a cornice, and striped linen for a roof
    def cella(P): d = bx(P, (0, (Y0 + WY) / 2, WZ0 + .05), (WX, (WY - Y0) / 2, .05)); return np.minimum(d, bx(mir(P), (WX - .05, (Y0 + WY) / 2, (WZ0 + WZ1) / 2), (.05, (WY - Y0) / 2, (WZ1 - WZ0) / 2)))
    def cellap(t):
        P, N = t['P'], t['N']; x, y, z = P.T; u = wallwise(P, N, 0, 0); k = value(t) + .02; c = tone(k, 'limestone'); inn = (z > WZ0 + .09) * (np.abs(x) < WX - .09) * 1.; d, n = courses(u, y - Y0, .17, .34); c = joint(shade(c, .12 * (n - .5)), d, 1 - inn); c = mix(c, tone(k + .06, 'ochre'), inn * .75)
        c = written(t, c, k, inn * band(y, .36, 1.10), u + 2., y - .38, .145, .15, .125, 3, 'bluepaint'); c = written(t, c, k, (1 - inn) * band(y, .45, 1.30), u + 2., y - .45, .17, .17, .145, 5, 'redpaint'); c = coat(t, c, k - .02, band(y, Y0, .30), 'bluepaint', .6); return gilded(c, np.maximum(near(y - .32, .010, .002), near(y - 1.34, .010, .002)) * 1., gold, t)
    add('cella', cella, (-1.02, Y0 - .02, -.76), (1.02, WY + .01, -.18), 200, w, cellap, h=.012, flat=True, low=joined(squared((0, WZ0 + .05), WX, .05, [(0, Y0), (0, WY)]), *[squared((s * (WX - .05), (WZ0 + WZ1) / 2), .05, (WZ1 - WZ0) / 2, [(0, Y0), (0, WY)]) for s in (-1, 1)]))
    CX, CZ = .93, -.13; rows = [(Y0, .10), (.13, .10), (.14, .070), (.24, .088), (1.02, .066), (1.08, .066), (1.20, .096), (1.33, .128), (1.345, .124), (1.36, .07)]
    def cols(P): q = mir(P) - A([CX, 0, CZ]); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; an = np.arctan2(q[:, 0], q[:, 2]); d = smax((r - prof(y, rows) + .006 * np.abs(np.sin(an * 4)) * band(y, .2, 1.02, .02)) * .85, np.maximum(Y0 - y, y - 1.36), .005); return np.minimum(d, slab(q, .070, 1.35, WY, .004))
    def colp(t):
        q = mir(t['P']) - A([CX, 0, CZ]); y = q[:, 1]; an = np.arctan2(q[:, 0], q[:, 2]); k = value(t) + .03; c = tone(k, 'limestone'); l = np.abs(((an / (2 * pi) * 8) % 1) - .5) * 2; cp = y > 1.09; c = mix(c, np.where((l < (1.36 - y) * 4)[:, None], tone(k, 'greenpaint'), tone(k, 'bluepaint')), cp * (y < 1.345) * 1.); ft = (y < .36) * (y > .14); c = mix(c, tone(k, 'greenpaint'), ft * (l < (.38 - y) * 5)); b = np.floor((y - 1.02) / .018) % 2; c = mix(c, np.where((b > 0)[:, None], tone(k, 'redpaint'), tone(k + .05, 'ochre')), band(y, 1.00, 1.09) * 1.)
        c = written(t, c, k, band(y, .42, .96) * (np.abs(q[:, 0]) < .055) * (q[:, 2] > 0), q[:, 0] + .055, y - .42, .11, .135, .095, 1, 'bluepaint'); return gilded(c, near(y - 1.345, .008, .002), gold, t)
    add('columns', cols, (-1.08, Y0 - .01, -.28), (1.08, WY + .01, .02), 700, w, colp, h=.0095, flat=True, low=joined(*[turned(r, n, (s * CX, CZ)) for s in (-1, 1) for r, n in (([(b, a) for a, b in rows], 14), ([(.070, 1.35), (.070, WY)], 0))]))
    Y1, CH = 1.60, .15; flare = lambda q: .075 * np.clip(q, 0, 1) ** 2.2
    def front(P):
        a, y, z = np.abs(P[:, 0]), P[:, 1], np.abs(P[:, 2] - CZ); beam = bx(P, (0, (WY + Y1) / 2, CZ), (1.06, (Y1 - WY) / 2, .10), .004); o = np.maximum(a - 1.06, z - .10); q = (y - Y1) / CH; cor = smax((o - flare(q)) * .8, np.maximum(Y1 - y, y - Y1 - CH), .005); top = smax(o - .090, np.abs(y - Y1 - CH - .018) - .020, .004); roll = np.hypot(np.maximum(o, -.02), y - Y1) - .022
        sun = smax(np.hypot(P[:, 0], y - Y1 - .05) - .115, z - .175, .02); return np.min([beam, cor, top, roll, sun], 0)
    def frontp(t):   # the winged sun over the way in, and the coloured leaves of the cornice
        P, N = t['P'], t['N']; x, y, z = P.T; u = wallwise(P, N, 0, 0); k = value(t) + .03; c = tone(k, 'limestone'); q = (y - Y1) / CH; v = u / .075 + 50.5; i = np.floor(v) % 3; e = np.abs(v % 1 - .5); m = (q > .12) * (q < .98) * (np.abs(N[:, 1]) < .75) * sst(.44, .38, np.where(q > .7, np.hypot(e, (q - .7) * 1.5), e)); col = np.where((i == 0)[:, None], tone(k, 'redpaint'), np.where((i == 1)[:, None], tone(k, 'bluepaint'), tone(k, 'greenpaint'))); c = mix(c, col, m)
        be = band(y, WY + .01, Y1 - .022); c = coat(t, c, k, be * 1., 'bluepaint', .3); c = written(t, c, k + .2, be * (np.abs(x) > .0), u + 2., y - WY - .010, .115, .118, .095, 7, 'ochre'); d = np.hypot(x, y - Y1 - .05); tp = (y > Y1 + CH + .030) * (N[:, 1] > .5) * (a_ := np.minimum(1.13 - np.abs(x), .175 - np.abs(z - CZ)) > .012); xs, zs = (x / .16 + .5 * (np.floor((z - CZ) / .11 + .5) % 2)) % 1 - .5, ((z - CZ) / .11 + .5) % 1 - .5; c = coat(t, c, k - .05, tp * 1., 'bluepaint', .25); c = mix(c, tone(k + .1, 'ochre'), tp * sst(.006, -.004, star5(xs * .16, zs * .11, .036))); su = (d < .118) * (z > CZ + .165); c = np.where(su[:, None], tone(k + .10 + .1 * sst(.1, 0, d), 'redpaint'), c); wg = (z > CZ + .05) * (y > WY) * (np.abs(x) > .11) * (np.abs(x) < .62) * (np.abs(y - Y1 - .05 + .05 * np.abs(x)) < .065 * (1.1 - np.abs(x) * .9)); fe = np.floor(np.abs(x) / .030) % 3
        c = np.where((wg > 0)[:, None], np.where((fe == 0)[:, None], tone(k + .04, 'ochre'), np.where((fe == 1)[:, None], tone(k, 'bluepaint'), tone(k, 'greenpaint'))), c); return gilded(c, np.max([near(y - Y1, .020, .003) * (~(wg > 0)) * (d > .12), (y > Y1 + CH) * (np.abs(N[:, 1]) < .6) * 1., su * near(d - .108, .012, .003)], 0), gold, t)
    add('front', front, (-1.18, WY - .01, -.36), (1.18, Y1 + .20, .10), 900, w, frontp, h=.0092, flat=True)
    def linen(P): x, y, z = P.T; u = np.clip((z + .80) / .55, 0, 1); ys = 1.58 + .17 * u - .055 * np.sin(u * pi) * (1 + .25 * np.cos(x * 2 * pi / .70)) ; s = smax(np.abs(y - ys) * .9 - .016, np.maximum(np.abs(x) - 1.07, np.maximum(-.80 - z, z + .22)), .008); v = smax(np.abs(z + .795) - .016, np.maximum(np.abs(x) - 1.07, np.maximum(y - 1.59, 1.44 + .05 * np.abs(np.sin(x * pi / .214)) - y)), .008); return np.minimum(s, v)
    def linenp(t): P = t['P']; k = value(t) + .06; i = np.floor(P[:, 0] / .214 + .5).astype(int) % 2; c = np.where((i == 0)[:, None], tone(k, 'bluepaint'), tone(k + .05, 'parian')); f = np.abs((P[:, 0] / .214) % 1 - 0.) ; return mix(c, tone(k + .08, 'ochre'), near(np.abs((P[:, 0] / .214 + .5) % 1 - .5) - .5, .07, .01))
    add('linen', linen, (-1.10, 1.40, -.83), (1.10, 1.80, -.20), 900, w, linenp, h=.0098)
    # ---- Ptah on the sign for what is right
    def maat(P): q = P - A([0, 0, .12]); return smax(np.maximum(np.abs(q[:, 0]) - .24, np.maximum(-.26 - q[:, 2], (q[:, 2] - .36 + 1.1 * (q[:, 1] - .09)) * .7)), np.maximum(.06 - q[:, 1], q[:, 1] - .235), .008)
    add('maat', maat, (-.26, .05, -.16), (.26, .25, .52), 90, w, lambda t: gilded(tone(value(t) + .03, 'greenpaint'), near(t['P'][:, 1] - .215, .012, .002) * (np.abs(t['N'][:, 1]) < .8), gold, t), h=.0085, flat=True)
    O = parts_of(gods.osiris); Q = lambda P: (P - AT) / S; to = lambda *p: A(p) * S + AT
    def body(P):
        x, y, z = Q(P).T; wx = prof(y, [(.10, .235), (.35, .215), (.85, .265), (1.35, .345), (1.60, .315), (1.75, .30)]); wz = prof(y, [(.10, .20), (.35, .175), (.85, .215), (1.35, .245), (1.60, .215), (1.75, .20)]); r = (np.sqrt((x / wx) ** 2 + ((z + .20) / wz) ** 2) - 1) * np.minimum(wx, wz) * .9; r = r + .012 * np.exp(-(x / .035) ** 2) * sst(1.2, .9, y) * (z > -.2)
        return blend(.05, smax(r, np.maximum(.10 - y, y - 1.78), .03), smax(ell(Q(P), (0, .15, .02), (.20, .085, .22)), .10 - y, .01)) * S
    def strips(t, k): y = Q(t['P'])[:, 1]; x = Q(t['P'])[:, 0]; f = ((y - .30 * np.abs(x)) / .085) % 1; return shade(tone(k, 'linen'), .16 * sst(.14, .0, f))
    def bodyp(t): q = Q(t['P']); x, y, z = q.T; k = value(t) + .06; c = strips(t, k); g = np.max([near(x, .060, .003) * (z > -.1) * (y > .25), near(y - .62, .035, .003), near(y - 1.12, .035, .003)], 0); c = gilded(c, g, gold, t); return written(t, c, k - .05, near(x, .055, .003) * (z > -.1) * (y > .3), x + .058, y - .30, .116, .130, .092, 1, 'bluepaint')
    add('body', body, to(-.40, .08, -.50), to(.40, 1.80, .28), 520, w, bodyp, h=.0080)
    lend_ = lambda names, **k: borrow(K, O, names, 'Root', AT, S, **k); lend_(['torso'], tris=.5, paint=lambda t: (lambda k, y: shade(tone(k, 'linen'), .16 * sst(.14, 0., ((y - .30 * np.abs(t['P'][:, 0])) / .085) % 1)))(value(t) + .06, t['P'][:, 1])); lend_(['collar'], tris=.6); lend_(['head'], tris=.6, jade='gilt'); lend_(['godbeard'], tris=.6)
    for s, x in (('L', 1), ('R', -1)):
        S_, E_, W_ = A([.40 * x, 2.235, -.18]), A([.50 * x, 1.80, .02]), A([.155 * x, 1.99 if x > 0 else 1.76, .235]); f, U, F = limb(S_, E_, W_, [(0, .140), (.3, .128), (.7, .106), (1, .098)], [(0, .100), (.3, .104), (.7, .084), (1, .072)]); R = grip(W_ - E_, (0, 1, 0), x); PALM = gods.PALM * .9
        add('arm' + s, lambda P, f=f: f(Q(P)) * S, *[v * S + AT for v in around([S_, E_, W_], .18)], 420, w, lambda t, F=F: (lambda k, u: gilded(tone(k, 'linen'), band(u, .82, 1.06, .004), gold, t))(value(t) + .05, F(Q(t['P']))[0]), h=.0078)
        h0 = W_ + 0.; add('hand' + s, lambda P, x=x, R=R, h0=h0: put(lambda q: fist(q, x, gods.HS * .92), h0, R)(Q(P)) * S, *[v * S + AT for v in around([h0, h0 + R[:, 0] * .2], .20)], 300, w, lambda t: tone(value(t) + .05, 'gilt'), h=.0070)
    G0 = A([0, 0, .335])   # and the one sceptre that is three: strength, life and lasting
    def rod(P):
        q = Q(P) - G0; r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; d = smax(r - .026, np.maximum(.10 - y, y - 2.44), .004); d = np.minimum(d, np.min([smax(r - .075, np.abs(y - v) - .014, .006) for v in (2.14, 2.20, 2.26, 2.32)], 0)); an = np.hypot(np.hypot(q[:, 0] / .8, y - 2.50) - .070, q[:, 2]) - .022; d = np.minimum(d, np.minimum(an, cap(q, (-.10, 2.40, 0), (.10, 2.40, 0), .020))); return np.minimum(d, np.minimum(cap(q, (0, .08, 0), (.03, .11, .05), .018), np.minimum(cap(q, (0, 2.58, -.03), (0, 2.60, .07), .034, .026), cap(q, (0, 2.60, .07), (0, 2.55, .16), .024, .012)))) * S
    add('sceptre', rod, to(-.14, .08, .20), to(.14, 2.68, .53), 520, w, lambda t: (lambda y, k: np.where((band(y, 2.12, 2.34) > .5)[:, None], tone(k, 'bluepaint'), np.where((((y % .16) < .08) & (y < 2.0))[:, None], tone(k, 'bluepaint'), gold(t))))(Q(t['P'])[:, 1], value(t) + .05), h=.0062)
    def skullcap(P): q = (Q(P) - gods.OH) / gods.ZK; d = np.maximum(ell(q, (0, 3.9, -3.9), (8.5, 10.3, 10.4)), np.maximum(-ell(q, (0, 3.9, -3.9), (7.4, 9.2, 9.2)), .62 * (6.6 - q[:, 1]) + .62 * (q[:, 2] - 2.) * (1.0))); return smax(d, -6.5 - q[:, 1], .4) * gods.ZK * S * .9
    add('cap', skullcap, to(-.27, 2.55, -.47), to(.27, 3.20, .20), 420, w, lambda t: (lambda q: gilded(tone(value(t) + .05, 'felt_blue'), (.62 * (6.6 - q[:, 1]) + .62 * (q[:, 2] - 2.) > -.9) * 1., gold, t))((Q(t['P']) - gods.OH) / gods.ZK), h=.0070)
    # ---- gold weighed against a stone, and what he has made: a curved sword, a broad collar, a mirror and jars
    for n, b in (('post', 'Root'), ('beam', 'Beam'), ('panF', 'PanF'), ('panB', 'PanB')): lend(K, n, O[n], b, BAT, SB, turn=pi / 2, tris=.7)
    for n, z, b in (('rings', gods.ARMZ, 'PanF'), ('weight', -gods.ARMZ, 'PanB')):
        c0 = A(bal(SX, 1.52, SZ + z)); f = (lambda P, c0=c0: np.min([np.hypot(np.hypot(P[:, 0] - c0[0] - dx, P[:, 2] - c0[2] - dz) - .030, P[:, 1] - c0[1] - dy) - .010 for dx, dz, dy in ((-.022, 0, 0), (.024, .018, .006), (.004, -.024, .020))], 0)) if n == 'rings' else (lambda P, c0=c0: ell(P, c0 + [0, .012, 0], (.050, .034, .042)))
        add(n, f, c0 - [.08, .03, .08], c0 + [.08, .07, .08], 260 if n == 'rings' else 60, Wt(**{b: 1}), (lambda t: gold(t)) if n == 'rings' else (lambda t: tone(value(t) + .05, 'basalt')), h=.0060)
    TB = A([.74, 0, .34]); TH = .50
    def table(P): q = P - TB; return np.min([bx(q, (0, TH - .03, 0), (.32, .030, .24), .006), *[bx(q, (x, TH / 2, z), (.026, TH / 2 - .03, .026), .004) for x in (-.27, .27) for z in (-.19, .19)], bx(q, (0, .30, .19), (.27, .018, .016), .004), bx(q, (0, .30, -.19), (.27, .018, .016), .004)], 0)
    add('table', table, (.40, .06, .08), (1.08, TH + .01, .60), 220, w, lambda t: (lambda q, k: gilded(np.where((q[:, 1] > TH - .062)[:, None], np.where(((np.abs(q[:, 0]) < .28) & (np.abs(q[:, 2]) < .20) & (t['N'][:, 1] > .5))[:, None], tone(k + .05, 'parian'), tone(k, 'bluepaint')), planks(t, k, q[:, 1], q[:, 0] + q[:, 2])), near(np.maximum(np.abs(q[:, 0]) - .28, np.abs(q[:, 2]) - .20), .006, .002) * (t['N'][:, 1] > .5), gold, t))(t['P'] - TB, value(t) + .05), h=.0092, flat=True)
    CO = TB + A([-.12, TH + .012, .02])
    def coll(P): q = P - CO; r = np.hypot(q[:, 0], q[:, 2] + .05); a = np.arctan2(q[:, 0], q[:, 2] + .05); return smax(np.maximum(np.abs(r - .115) - .058, np.abs(q[:, 1] - .01) - .014), np.abs(a) - 2.45, .006)
    add('collar2', coll, CO - [.20, .03, .24], CO + [.20, .05, .16], 260, w, lambda t: (lambda q: (lambda r, a: np.where((near(r - .095, .010, .002) > .5)[:, None], tone(value(t) + .06, 'bluepaint'), np.where((near(r - .130, .010, .002) > .5)[:, None], tone(value(t) + .05, 'redpaint'), gold(t))))(np.hypot(q[:, 0], q[:, 2] + .05), 0))(t['P'] - CO), h=.0066)
    KH = TB + A([.17, TH + .018, .03]); kc = curve([(-.02, 0, .24), (-.01, 0, .10), (-.03, 0, .0), (.045, 0, -.09), (.05, 0, -.19), (-.02, 0, -.28)], 30)
    def khop(P): T, O_, D = along(P - KH, kc); return np.maximum(np.linalg.norm(O_ * [1, 1.0, 1], axis=1) - prof(T, [(0, .019), (.30, .016), (.34, .024), (.40, .016), (.50, .026), (.9, .030), (1, .006)]), (np.abs(O_[:, 1]) - .014))
    add('khopesh', khop, KH - [.10, .03, .33], KH + [.12, .04, .29], 260, w, lambda t: (lambda T: np.where((T > .32)[:, None], bronze(t), np.where((T > .27)[:, None], gold(t), tone(value(t), 'ebony'))))(along(t['P'] - KH, kc)[0]), h=.0060)
    JR = [(A([.36, .085, .62]), .50), (A([.17, .085, .70]), .36)]
    add('jars', lambda P: np.min([jar(P, c, s, POT) for c, s in JR], 0), (.02, .08, .46), (.54, .48, .84), 420, w, lambda t: (lambda q, k: (lambda y, th: mix(mix(tone(k, 'sand'), tone(k, 'bluepaint'), np.maximum(near(y - .46, .035, .004), sst(.02, -.02, np.abs(y - .28) - .10 * np.abs(np.cos(th * 5)) ** 2) * (y > .12))), tone(k, 'redpaint'), near(y - .40, .014, .003)))(q[:, 1], np.arctan2(q[:, 0], q[:, 2])))(np.where((np.linalg.norm(t['P'][:, [0, 2]] - JR[0][0][[0, 2]], axis=1) < .17)[:, None], (t['P'] - JR[0][0]) / JR[0][1], (t['P'] - JR[1][0]) / JR[1][1]), value(t) + .04), h=.0075)
    chest(K, (-.26, .085, .62), .30, gold, False); return K

# ---------------------------------------------------------------- who watches over the springs
def asclepius():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); w = Wt(Root=1); W = .46; H = .34
    def base(P): return np.min([bx(P, (0, .045, 0), (W, .05, W), .006), bx(P, (0, .19, 0), (W - .07, .15, W - .07), .004), bx(P, (0, H - .03, 0), (W - .03, .03, W - .03), .006)], 0)
    def basep(t):   # a snake round a staff on each side of it
        P, N = t['P'], t['N']; u = wallwise(P, N, 0, 0); y = P[:, 1]; k = value(t) + .04; c = tone(k, 'parian'); m = band(y, .105, .275) * (np.abs(N[:, 1]) < .5); c = coat(t, c, k, m * (np.abs(u) < .35), 'greenpaint', .3); v = (y - .19) / .075; st = np.abs(u) - .006; sn = np.abs(u - .026 * np.sin(v * 4.2)) - .007; g = np.max([m * (st < 0), m * (sn < 0), near(y - .102, .006, .002), near(y - .280, .006, .002), m * near(np.abs(u) - .33, .005, .002)], 0); return gilded(grown(t, c, k, y, .14), g, gold, t)
    add('base', base, (-.48, -.01, -.48), (.48, H + .01, .48), 90, w, basep, h=.0095, flat=True, low=joined(squared((0, 0), W, W, [(0, 0), (0, .088), (-.006, .095), (-.1, .095)]), squared((0, 0), W - .07, W - .07, [(0, .04), (0, .34)]), squared((0, 0), W - .03, W - .03, [(-.03, H - .06), (0, H - .06), (0, H - .006), (-.006, H), (-.3, H)])))
    S = .575; AT = A([-.085, H - .14 * S, .05]); Z = parts_of(gods.zeus); Q = lambda P: (P - AT) / S; to = lambda *p: A(p) * S + AT
    def skirt(P):
        x, y, z = Q(P).T; an = np.arctan2(x / 1.10, z + .17); r = np.hypot(x / 1.10, z + .17); u = an * 8 / pi + .35 * np.sin(y * 2.2) + .5 * y; rr = prof(y, [(.18, .36), (.5, .335), (1.0, .345), (1.45, .365), (1.72, .345)]) + .05 * np.exp(-((an - .45) / .5) ** 2) * sst(1.3, .8, y); d = (r - rr + .040 * (ridged(u) - .6) * sst(1.75, 1.3, y) * -1 * -1) * .8; return smax(d, np.maximum(.20 + .02 * np.sin(an * 9) - y, y - 1.74), .02) * S
    def skirtp(t): q = Q(t['P']); y = q[:, 1]; an = np.arctan2(q[:, 0], q[:, 2] + .17); k = value(t) + .07; c = tone(k, 'parian'); e = band(y, .27, .40, .004); c = coat(t, c, k, e, 'greenpaint', 0.); return gilded(c, np.maximum(near(y - .265, .012, .003), near(y - .405, .012, .003)), gold, t)
    add('skirt', skirt, to(-.50, .16, -.62), to(.50, 1.76, .34), 1300, w, skirtp, h=.0082)
    def feet(P): X = mir(Q(P)); return smax(blend(.03, ell(X, (.13, .17, .16), (.075, .060, .13)), ell(X, (.14, .155, .27), (.065, .040, .06))), .14 - X[:, 1], .01) * S
    add('feet', feet, to(-.24, .12, -.02), to(.24, .28, .36), 160, w, lambda t: tone(value(t) + .05, 'ivory'), h=.0072)
    cloth = dict(paint=lambda t: tone(value(t) + .07, 'parian')); L = lambda names, **k: borrow(K, Z, names, 'Root', AT, S, **k)
    L(['torso'], tris=.45, paint=lambda t: tone(value(t) + .05, 'ivory')); L(['cloak', 'roll'], tris=.55, **cloth); L(['head'], tris=.6); L(['brows', 'hair', 'beard'], tris=.45); L(['olive'], tris=.5); L(['handL', 'handR'], tris=.7)
    for s in 'LR':
        f, U, F = limb(*[A(gods.ZJ[n + s]) for n in ('Arm', 'Fore', 'Hand')], [(0, .146), (.25, .132), (.5, .110), (.8, .094), (1, .088)], [(0, .090), (.22, .102), (.5, .090), (.82, .066), (1, .062)]); lo, hi = Z['arm' + s][1:3]; add('arm' + s, lambda P, f=f: f(Q(P)) * S, to(*lo), to(*hi), 420, w, lambda t: tone(value(t) + .05, 'ivory'), h=.0078)
    # his staff, with the snake winding up it, and a bowl for it to drink from
    gl, gr = gods.zhand('L')[2], gods.zhand('R')[2]; B = A([gl[0] - .02, .14, gl[2] + .02]); Tp = A([gl[0], 2.78, gl[2] - .01]); wob = lambda P: P
    def staff(P): q = Q(P); d = cap(q, B, Tp, .040, .046); return np.min([d + .006 * np.sin(q[:, 1] * 17) , ell(q, Tp + [0, .03, 0], (.075, .060, .075)), ell(q, B + (Tp - B) * .35 + [.03, 0, 0], (.050, .045, .045)), ell(q, B + (Tp - B) * .60 + [-.03, 0, 0], (.048, .045, .045))], 0) * S
    add('staff', staff, to(*(B - [.10, .02, .10])), to(*(Tp + [.10, .12, .10])), 320, w, lambda t: gold(t), h=.0068)
    tt = np.linspace(0, 1, 90); hx = lambda s: B + (Tp - B) * (.06 + .80 * s) + .088 * np.stack([np.cos(s * 4.6 * 2 * pi), 0 * s, np.sin(s * 4.6 * 2 * pi)], -1); sc = np.concatenate([[hx(s) for s in tt], [A(Tp + [-.02, -.10, .17]), A(Tp + [-.10, .03, .27]), A(Tp + [-.16, .05, .36])]])
    def snake(P): T, O_, D = along(Q(P), sc); return (np.linalg.norm(O_, axis=1) - prof(T, [(0, .008), (.15, .040), (.6, .046), (.90, .042), (.95, .050), (.985, .046), (1, .022)])) * S
    def snakep(t): T, O_, D = along(Q(t['P']), sc); k = value(t) + .05; c = tone(k, 'scale'); f = (T * 46) % 1; c = mix(c, tone(k + .12, 'ochre'), near(f - .5, .16, .05)); return c
    add('snake', snake, to(*(B - [.16, .05, .16])), to(*(Tp + [.16, .16, .44])), 1500, w, snakep, h=.0064)
    BW = gr + A([.0, .115, .03])
    def bowl(P): q = Q(P) - BW; r = np.hypot(q[:, 0], q[:, 2]); y = q[:, 1]; return np.minimum(smax(np.abs(ell(q, (0, .07, 0), (.20, .095, .20))) - .012, y - .072, .006), smax(r - .190, np.abs(y - .050) - .004, .003)) * S
    add('bowl', bowl, to(*(BW - [.24, .06, .24])), to(*(BW + [.24, .10, .24])), 300, w, lambda t: (lambda q: glow(np.where((np.hypot(q[:, 0], q[:, 2]) < .182)[:, None] & (q[:, 1] > .035)[:, None] & (t['N'][:, 1] > .8)[:, None], tone(value(t) + .30, 'greenpaint'), gold(t)), (np.hypot(q[:, 0], q[:, 2]) < .182) * (q[:, 1] > .035) * (t['N'][:, 1] > .8) * .8))(Q(t['P']) - BW), h=.0062); return K

def cippus():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); w = Wt(Root=1); W = .40
    def base(P):   # steps with a basin let into the front, where the water gathers
        d = np.minimum(bx(P, (0, .06, 0), (W, .065, W), .006), bx(P, (0, .17, -.10), (W - .05, .13, W - .13), .006)); tub = np.maximum(np.maximum(np.abs(P[:, 0]) - .20, np.abs(P[:, 2] - .285) - .075), .075 - P[:, 1]); return smax(d, -tub, .006)
    def basep(t): P, N = t['P'], t['N']; k = value(t) + .02; y = P[:, 1]; u = wallwise(P, N, 0, 0); c = tone(k, 'limestone'); c = written(t, c, k, (np.abs(N[:, 1]) < .5) * band(y, .145, .28) * 1., u + 1., y - .145, .125, .135, .11, 3, 'bluepaint'); tub = (np.abs(P[:, 0]) < .21) * (np.abs(P[:, 2] - .285) < .085); wt = tub * (y < .10); c = glow(mix(c, tone(k + .25, 'eye'), wt * 1.), wt * .7); g = np.maximum((N[:, 1] > .5) * near(np.maximum(np.abs(P[:, 0]) - .225, np.abs(P[:, 2] - .285) - .10), .010, .002) * (y > .11), near(y - .288, .008, .002)); return gilded(drifted(t, c, k, y, .10), g, gold, t)
    add('base', base, (-.42, -.01, -.42), (.42, .32, .42), 160, w, basep, h=.0090, flat=True)
    TL = turn3(0, .10, 0); O0 = A([0, .29, -.12]); q_ = lambda P: (P - O0) @ TL; HW, HH = .33, 1.02   # the stela leans back a little
    def slab_(q): d = np.maximum(np.abs(q[:, 0]) - HW, -.04 - q[:, 1]); arch = np.where(q[:, 1] > HH, np.hypot(q[:, 0], (q[:, 1] - HH) * .95) - HW, np.abs(q[:, 0]) - HW); return smax(np.maximum(arch, -.04 - q[:, 1]), np.abs(q[:, 2] + .05) - .085, .016)
    def stela(P): q = q_(P); return np.minimum(slab_(q), bx(q, (0, .02, .07), (.33, .055, .09), .008))
    def stelap(t):
        P = t['P']; q = q_(P); x, y, z = q.T; k = value(t) + .05; c = tone(k, 'basalt'); N = t['N'] @ TL; fr = (np.abs(N[:, 2]) > .6) * 1.; c = written(t, c, k + .28, fr * (y > .10) * (y < 1.0) * (np.abs(x) < .30), x + .3, y - .1, .086, .09, .075, 3, 'ochre'); c = written(t, c, k + .28, (np.abs(N[:, 0]) > .6) * (y > .08) * (y < 1.), z + .2, y - .1, .13, .13, .11, 5, 'ochre'); e = np.where(y > HH, HW - np.hypot(x, (y - HH) * .95), HW - np.abs(x)); return gilded(c, np.maximum(fr * near(e - .018, .008, .002), (z > .06) * near(y - .06, .008, .002)), gold, t)
    add('stela', stela, (-.36, .22, -.46), (.36, 1.74, .14), 420, w, stelap, h=.0085, flat=True)
    def child(P):   # Horus, a naked child with one lock of hair, stands on two crocodiles and holds snakes by the neck
        q = q_(P) - A([0, .10, .10]); X = mir(q); d = blend(.03, ell(X, (0, .46, 0), (.085, .12, .065)), ell(X, (0, .33, .0), (.085, .09, .065)), cap(X, (.045, .30, 0), (.05, .03, .0), .046, .030)); d = blend(.015, d, ell(X, (.052, .018, .035), (.030, .022, .055))); d = blend(.02, d, cap(X, (.085, .55, 0), (.185, .43, .025), .032, .026), cap(X, (.185, .43, .025), (.215, .535, .035), .026, .024)); d = blend(.015, d, cap(X, (0, .56, 0), (0, .63, .01), .035), ell(X, (0, .70, .015), (.082, .090, .082)), ell(X, (.085, .69, .0), (.014, .028, .018))); return np.minimum(d, cap(q, (-.078, .74, -.01), (-.115, .60, .01), .022, .014))
    def childp(t): q = q_(t['P']) - A([0, .10, .10]); k = value(t) + .06; x, y, z = q.T; c = tone(k, 'gilt'); lock = (x < -.07) * (y > .58) * (np.abs(x) < .15) * 1.; ey = (np.hypot((np.abs(x) - .032) / .018, (y - .705) / .010) < 1) * (z > .05); c = np.where((lock > 0)[:, None], tone(k, 'bluepaint'), c); return np.where(ey[:, None], tone(k * .2, 'ebony'), c)
    add('child', child, (-.27, .36, -.20), (.27, 1.24, .22), 900, w, childp, h=.0064)
    def beasts(P):   # the crocodiles below, turned away from each other, and the snakes
        q = q_(P) - A([0, .075, .115]); X = mir(q); cr = blend(.02, cap(X, (-.02, .020, .0), (.20, .022, .0), .036, .030), cap(X, (.20, .026, .0), (.345, .012, .0), .028, .012), ell(X, (.20, .045, 0), (.028, .020, .028))); q2 = mir(q_(P) - A([0, .10, .135])); C = curve([(.215, .10, .0), (.235, .22, .02), (.205, .34, .01), (.225, .46, .02), (.215, .58, .015), (.245, .68, .03), (.215, .74, .05)], 30); T, O_, D = along(q2, C); return np.minimum(cr, np.linalg.norm(O_, axis=1) - prof(T, [(0, .006), (.3, .016), (.85, .018), (.93, .026), (1, .010)]))
    add('beasts', beasts, (-.38, .28, -.14), (.38, 1.24, .26), 1100, w, lambda t: (lambda q: mix(tone(value(t) + .05, 'scale'), tone(value(t) + .12, 'ochre'), near((q[:, 1] * 22 + q[:, 0] * 14) % 1 - .5, .14, .05)))(q_(t['P'])), h=.0062)
    def bes(P):   # and over him the broad face of Bes, who keeps harm from children
        q = q_(P) - A([0, 1.10, .07]); X = mir(q); d = blend(.03, ell(q, (0, 0, 0), (.125, .115, .080)), ell(X, (.055, -.030, .065), (.045, .036, .030)), ell(X, (0, .0, .085), (.030, .026, .028))); th = np.arctan2(q[:, 0], q[:, 1]); r = np.hypot(q[:, 0], q[:, 1]); mane = smax(r - .165 - .012 * np.cos(th * 16), np.abs(q[:, 2] + .005) - .030, .01) ; ear = ell(X, (.140, .075, .03), (.036, .036, .020)); cr = np.min([smax(ell(q, (x, .27 - abs(x) * .25, 0), (.030, .125, .020)), .10 - q[:, 1], .006) for x in (-.10, -.05, 0, .05, .10)], 0); return np.min([d, mane, ear, cr], 0)
    def besp(t):
        q = q_(t['P']) - A([0, 1.10, .07]); x, y, z = q.T; r = np.hypot(x, y); k = value(t) + .05; face = (ell(q, (0, 0, 0), (.13, .12, .10)) < .004); c = np.where(face[:, None], tone(k, 'greenpaint'), tone(k, 'ochre')); pl = y > .135; i = np.floor((x + .125) / .05).astype(int) % 2; c = np.where(pl[:, None], np.where((i == 0)[:, None], tone(k, 'bluepaint'), tone(k, 'redpaint')), c); ax = np.abs(x); ey = (np.hypot((ax - .050) / .026, (y - .030) / .015) < 1) * (z > .03); pu = (np.hypot((ax - .050) / .010, (y - .030) / .012) < 1) * (z > .03); mo = (z > .05) * (np.hypot(x / .045, (y + .072) / .020) < 1); c = np.where(ey[:, None], tone(.9 + 0 * x, 'parian'), c); c = np.where(pu[:, None], tone(.1 + 0 * x, 'ebony'), c); return np.where(mo[:, None], tone(k, 'redpaint'), c)
    add('bes', bes, (-.20, 1.16, -.26), (.20, 1.86, .12), 900, w, besp, h=.0064); return K

# ---------------------------------------------------------------- the low wall round a terrace, the piers at its door, and the seat round the old tree
def length(L, rows):
    "a straight piece of wall from rows of (how deep, how high), closed at both ends"
    m = len(rows); ring = [(z, y) for z, y in rows] + [(-z, y) for z, y in rows[::-1]]; n = len(ring); v = A([(x, y, z) for x in (-L, L) for z, y in ring]); q = np.arange(n - 1); I = np.concatenate([np.stack([q, q + n, q + n + 1], 1), np.stack([q, q + n + 1, q + 1], 1)]); e = []
    for i in range(m - 1): a, b, c, d = i, i + 1, n - 2 - i, n - 1 - i; e += [(a, b, c), (a, c, d)]
    e = A(e); I = np.concatenate([I, e + n, e[:, ::-1]]); 
    if (np.cross(v[I[:n - 1, 1]] - v[I[:n - 1, 0]], v[I[:n - 1, 2]] - v[I[:n - 1, 0]])[:, 1]).sum() < 0: I = I[:, ::-1]
    return v, I
def run(make):
    "the same outline all along x"
    return lambda P: make(np.abs(P[:, 2]), P[:, 1])
LONG = .547   # half of 109.4 units: five of them make half of the wall
def parapet():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); w = Wt(Root=1)
    def f(P): z, y = np.abs(P[:, 2]), P[:, 1]; d = np.min([np.maximum(z - .215, y - .09), np.maximum(z - .140, y - .42), smax(z - .205, np.maximum(.40 - y, y - .50), .020)], 0); return np.maximum(np.maximum(d, -.01 - y), np.abs(P[:, 0]) - LONG)
    def p(t):   # a red key along its flanks, eggs in red and blue on top
        P, N = t['P'], t['N']; x, y, z = P.T; k = value(t) + .04; c = tone(k, 'parian'); sd = np.abs(N[:, 2]) > .6; m = sd * (np.abs(z) < .16) * band(y, .125, .365); c = coat(t, c, k, m, 'redpaint', .25); ky = (meander(x * 2 * 2.0 / .547 * .547 * 1.37, (y - .145) / .20) < .115) * m * band(y, .145, .345, .002); c = mix(c, tone(k + .10, 'parian'), ky * 1.); u = x / (2 * LONG) * 8; i = np.floor(u).astype(int) % 2; e = (np.hypot(((u % 1) - .5) * .137 / .050, z / .105) - 1) * .05; on = (N[:, 1] > .5) * (y > .45); c = coat(t, c, k, on * sst(.004, -.002, e) * (i == 0), 'redpaint', .6); c = coat(t, c, k, on * sst(.004, -.002, e) * (i == 1), 'bluepaint', .6)
        d = np.minimum(np.abs(((x + LONG) / (LONG) ) % 1 - 0) * LONG, 1); c = joint(c, np.abs(np.abs(x) - LONG)); return gilded(grown(t, c, k, y, .16), np.maximum(on * near(np.abs(z) - .165, .010, .002), sd * np.maximum(near(y - .112, .007, .002), near(y - .378, .007, .002)) * (np.abs(z) < .16)), gold, t)
    add('wall', f, (-LONG - .01, -.01, -.23), (LONG + .01, .52, .23), 60, w, p, h=.0095, flat=True, low=length(LONG, [(.215, 0), (.215, .085), (.208, .09), (.140, .09), (.140, .40), (.190, .40), (.205, .415), (.205, .485), (.190, .50), (.0, .50)])); return K
def screen():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); w = Wt(Root=1); fl = lambda y: .145 + .070 * np.clip((y - .345) / .11, 0, 1) ** 2
    def f(P): z, y = np.abs(P[:, 2]), P[:, 1]; d = np.min([np.maximum(z - .190, y - .05), np.maximum((z - .165 + .055 * y) * .98, y - .34), np.hypot(np.maximum(z - .145, -.02), y - .335) - .022, smax((z - fl(y)) * .85, np.maximum(.335 - y, y - .455), .004), smax(z - .222, np.abs(y - .475) - .025, .006)], 0); return np.maximum(np.maximum(d, -.01 - y), np.abs(P[:, 0]) - LONG)
    def p(t):   # lotus flowers and buds along its flanks, and the leaves of a cornice
        P, N = t['P'], t['N']; x, y, z = P.T; k = value(t) + .03; c = tone(k, 'limestone'); sd = np.abs(N[:, 1]) < .75; n = 8; u = (x + LONG) / (2 * LONG) * n; i = np.floor(u).astype(int); a = (u % 1 - .5) * 2 * LONG / n; b = y - .075; m = sd * (y < .31) * (y > .05); c = coat(t, c, k, m, 'bluepaint', .15); stem = np.abs(a) - .006; fl_ = np.where(i % 2 == 0, np.maximum(np.abs(a) - .012 - .46 * np.maximum(b - .10, 0), np.abs(b - .145) - .045), (np.hypot(a / .020, (b - .13) / .050) - 1) * .02); pe = np.abs(((a + .5) / .022) % 1 - .5); gs = m * ((stem < 0) * (b < .11) | (fl_ < -.0)); c = mix(c, np.where((fl_ < 0)[:, None], tone(k + .13 - .12 * (pe > .36), 'parian'), tone(k, 'greenpaint')), gs * 1.)
        q = (y - .345) / .11; v = (x + LONG) / (2 * LONG) * 18; j = np.floor(v) % 3; e = np.abs(v % 1 - .5); l = sd * (q > .15) * (q < .97) * sst(.44, .38, np.where(q > .7, np.hypot(e, (q - .7) * 1.5), e)); c = mix(c, np.where((j == 0)[:, None], tone(k, 'redpaint'), np.where((j == 1)[:, None], tone(k, 'bluepaint'), tone(k, 'greenpaint'))), l); top = (N[:, 1] > .5) * (y > .44); f3 = (x / .0684) % 2; c = coat(t, c, k, top * near(np.abs(z) - .120, .020, .002) * (f3 < 1), 'bluepaint', .5); c = coat(t, c, k, top * near(np.abs(z) - .120, .020, .002) * (f3 >= 1), 'redpaint', .5); c = joint(c, np.abs(np.abs(x) - LONG)); return gilded(drifted(t, c, k, y, .14), np.maximum(sd * near(y - .335, .016, .003), sd * near(y - .475, .015, .003)), gold, t)
    add('wall', f, (-LONG - .01, -.01, -.24), (LONG + .01, .51, .24), 60, w, p, h=.0090, flat=True, low=length(LONG, [(.190, 0), (.190, .05), (.163, .05), (.147, .315), (.165, .325), (.165, .345), (.148, .36), (.170, .41), (.215, .452), (.222, .455), (.222, .495), (.216, .50), (.0, .50)])); return K
def pier():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); w = Wt(Root=1); W = .215
    def f(P): return np.min([slab(P, W + .065, -.02, .10, .006), slab(P, W, .08, .76, .006), slab(P, W + .035, .745, .80, .006), slab(P, W + .075, .79, .87, .010)], 0)
    def p(t): P, N = t['P'], t['N']; u = wallwise(P, N, 0, 0); y = P[:, 1]; k = value(t) + .04; c = tone(k, 'parian'); sd = np.abs(N[:, 1]) < .5; m = sd * band(y, .17, .67) * (np.abs(u) < W - .05); c = coat(t, c, k, m, 'bluepaint', .2); q = _attr(u / .135, (y - .42) / .19, np.zeros(len(y))) * .135; c = coat(t, c, k, sd * band(y, .75, .80), 'redpaint', .4); return gilded(grown(t, c, k, y, .2), np.max([m * sst(.005, -.002, q), sd * near(np.maximum(np.abs(u) - W + .05, np.abs(y - .42) - .25), .007, .002) * (y > .12) * (y < .72), near(y - .745, .007, .002) * sd], 0), gold, t)
    add('pier', f, (-.31, -.01, -.31), (.31, .88, .31), 120, w, p, h=.0090, flat=True, low=joined(turned([(W + .065, 0), (W + .065, .094), (W + .059, .10), (.1, .10)]), turned([(W, .09), (W, .75)]), turned([(W + .035, .745), (W + .035, .795), (W + .075, .795), (W + .075, .86), (W + .065, .87), (.02, .87)]))); return K
def pillar():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); w = Wt(Root=1); W = lambda y: .235 - .035 * y; fl = lambda y: W(.66) + .085 * np.clip((y - .68) / .13, 0, 1) ** 2.1
    def f(P): a, y = np.maximum(np.abs(P[:, 0]), np.abs(P[:, 2])), P[:, 1]; return np.maximum(np.min([np.maximum(a - .27, y - .06), np.maximum(a - W(y), y - .68), np.hypot(np.maximum(a - W(.66), -.02), y - .675) - .024, smax((a - fl(y)) * .85, np.maximum(.675 - y, y - .81), .004), smax(a - .300, np.abs(y - .840) - .032, .006)], 0), -.01 - y)
    def p(t):   # the eye of Horus on each side
        P, N = t['P'], t['N']; u = wallwise(P, N, 0, 0); y = P[:, 1]; k = value(t) + .03; c = tone(k, 'limestone'); sd = np.abs(N[:, 1]) < .75; m = sd * band(y, .11, .62) * (np.abs(u) < .17); c = coat(t, c, k, m, 'redpaint', .25); wh, ir, ko = towers.horus(u / .62 - .02, (y - .40) / .62); wh, ir, ko = [np.asarray(v) for v in (wh, ir, ko)]; c = mix(c, tone(k + .18, 'parian'), m * sst(.001, .012, wh)); c = mix(c, tone(k + .1, 'eye'), m * sst(.055, .045, ir)); c = mix(c, tone(k * .35, 'bluepaint'), m * sst(.020, .008, ko)); c = written(t, c, k + .2, m * band(y, .13, .24), u + .17, y - .125, .113, .115, .095, 2, 'ochre')
        q = (y - .69) / .12; v = u / .066 + 30.5; j = np.floor(v) % 3; e = np.abs(v % 1 - .5); l = sd * (q > .12) * (q < .97) * sst(.44, .38, np.where(q > .7, np.hypot(e, (q - .7) * 1.5), e)); c = mix(c, np.where((j == 0)[:, None], tone(k, 'redpaint'), np.where((j == 1)[:, None], tone(k, 'bluepaint'), tone(k, 'greenpaint'))), l); return gilded(drifted(t, c, k, y, .2), np.max([sd * near(y - .675, .018, .003), sd * near(y - .840, .020, .003), sd * near(np.maximum(np.abs(u) - .17, np.abs(y - .365) - .255), .006, .002) * (y < .64)], 0), gold, t)
    add('pillar', f, (-.32, -.01, -.32), (.32, .89, .32), 140, w, p, h=.0088, flat=True, low=turned([(.27, 0), (.27, .06), (W(.06), .06), (W(.655), .655), (W(.66) + .022, .665), (W(.66) + .022, .688), (fl(.70), .70), (fl(.76), .76), (fl(.806), .808), (.300, .810), (.300, .868), (.294, .872), (.02, .872)], corner=.008)); return K
def round_(stone, col, paint_):
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); w = Wt(Root=1)
    def f(P): r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = np.minimum(np.maximum(smax(np.abs(r - .87) - .165, y - .30, .020), .235 - y), np.minimum(np.maximum(np.abs(r - .87) - .135, y - .23), np.maximum(np.abs(r - .875) - .19, y - .05))); return np.maximum(d, -.01 - y) + .0 * r
    def p(t): P, N = t['P'], t['N']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .04; c = tone(k, stone); u = angle(P) / (2 * pi) * 16; d, n = courses(u, y * 0 + .5, 1., 1., 0.); c = joint(shade(c, .12 * (n - .5)), d * .34, (y > .22) * 1.); return paint_(K, t, c, k, r, y, u, gold)
    add('seat', f, (-1.08, -.01, -1.08), (1.08, .32, 1.08), 1500, w, p, h=(.012, .0085, .012), flat=True, low=turned([(1.065, 0), (1.065, .05), (1.005, .05), (1.005, .235), (1.035, .235), (1.035, .282), (1.018, .30), (.722, .30), (.705, .282), (.705, .12)], 36))
    def soil(P): r = np.hypot(P[:, 0], P[:, 2]); return np.maximum(r - .735, P[:, 1] - .20 - .05 * (noise(P, 6) - .5) - .035 * np.cos(r * 4)) * .8
    add('soil', soil, (-.75, .10, -.75), (.75, .30, .75), 260, w, lambda t: (lambda k: mix(tone(k - .05, col), tone(k + .05, 'lichen'), sst(.48, .54, noise(t['P'], 7))))(value(t) + .02), h=.014); return K
def bench():
    def p(K, t, c, k, r, y, u, gold): top = (t['N'][:, 1] > .5) * (y > .25); sd = (r > .95) * (np.abs(t['N'][:, 1]) < .5); c = coat(t, c, k, top * near(r - .87, .050, .002) * (np.abs(u % 1 - .5) < .42), 'bluepaint', .6); c = mix(c, tone(k + .10, 'parian'), top * (meander(u * 4.5, (r - .835) / .07) < .115) * band(r, .835, .905, .002)); c = coat(t, c, k, sd * band(y, .08, .21) * (np.abs(u % 1 - .5) < .44), 'redpaint', .4); return gilded(grown(t, c, k, y, .16), sd * near(y - .255, .010, .002), gold, t)
    return round_('parian', 'hide', p)
def kerb():
    def p(K, t, c, k, r, y, u, gold):
        top = (t['N'][:, 1] > .5) * (y > .25); sd = (r > .95) * (np.abs(t['N'][:, 1]) < .5); w_ = (u * 3) % 1; s = np.floor(u * 3).astype(int) % 4
        for j, q in enumerate(('bluepaint', 'redpaint', 'greenpaint', 'ochre')): c = coat(t, c, k, top * near(r - .87, .060, .002) * (np.abs(w_ - .5) < .42) * (s == j), q, .6)
        c = coat(t, c, k, sd * band(y, .07, .22), 'bluepaint', .4); c = written(t, c, k + .22, sd * band(y, .07, .22), angle(t['P']) * 1.0 + 4, y - .075, .131, .140, .115, 3, 'ochre'); return gilded(drifted(t, c, k, y, .14), sd * near(y - .255, .010, .002), gold, t)
    return round_('limestone', 'sand', p)
ALL = dict(forge=forge, kiosk=kiosk, asclepius=asclepius, cippus=cippus, parapet=parapet, screen=screen, pier=pier, pillar=pillar, bench=bench, kerb=kerb)
if __name__ == '__main__':
    n, T = sys.argv[1], int(os.environ.get('T', 2048)); finish('Market', ALL[n], sys.argv[2], T, T // 2, moves='market_moves:' + n.upper())
