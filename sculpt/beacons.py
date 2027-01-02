"""The towers of the four signal fires in the jungle: a round Greek watchtower, and a small lighthouse for the Egyptian bank.
python beacons.py greek|egypt out.pkl      One unit is 100 in the game. The door looks along +Z.

Greeks passed news from hill to hill by fire, from towers they called phryctoriae: so the watchman in Aeschylus hears that Troy has fallen. The Pharos of Alexandria stood in three steps,
square, then eight-sided, then round, and its little copy at Taposiris Magna still does. Both of these are old, and nobody has lit them for a while: the paint is worn and the bowls are cold."""
from shrines import *

def embers(K, y, R):
    "burnt logs and ash in a bowl. The fire itself is drawn by the game"
    g = np.random.default_rng(5); L = [(a := i * 2.399 + g.uniform(-.3, .3), R * g.uniform(.25, .62), g.uniform(.5, .8) * R, g.uniform(.030, .046)) for i in range(9)]
    def logs(P):
        d = ell(P, (0, y - .02, 0), (R, .045, R))
        for i, (a, r, l, w) in enumerate(L): m = A([r * .45 * np.sin(a), y + .035 + .022 * (i % 3), r * .45 * np.cos(a)]); q = A([np.cos(a * 1.7), .22 * (-1) ** i, np.sin(a * 1.7)]) * l; d = np.minimum(d, cap(P, m - q, m + q, w, w * .8) - .004 * np.sin(P[:, 1] * 90 + i))
        return smax(d, np.hypot(P[:, 0], P[:, 2]) - R * .98, .01)
    def logp(t): P = t['P']; k = .16 + .50 * light(t) + .20 * (noise(P, 22) - .5); c = mix(tone(k, 'wood'), tone(k * .6, 'black'), sst(.40, .62, noise(P + 8, 7))); ash = sst(.52, .66, noise(P + 3, 14)) * sst(.2, .8, t['N'][:, 1]); return mix(c, tone(.55 + .3 * noise(P, 40), 'marble'), .55 * ash)
    K.add('logs', logs, (-R, y - .07, -R), (R, y + .17, R), 420, K.Wt(Root=1), logp, h=.0095)

def greek():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal(), metal('brass'); w = Wt(Root=1)
    def steps(P): return np.minimum(drum(P, .565, 0, .09, .016), drum(P, .490, .08, .175, .014))
    def stepp(t): P = t['P']; y = P[:, 1]; k = value(t); c = tone(k, 'parian'); d, n = courses(angle(P) * .5, y - .001, .088, .24); c = joint(shade(c, .12 * (n - .5)), d, t['N'][:, 1] < .5); return grown(t, c, k, y, .34)
    add('steps', steps, (-.60, -.01, -.60), (.60, .20, .60), 500, w, stepp, h=.0105, flat=True, low=joined(turned(block(.565, 0, .09, .46), 32), turned(block(.49, .08, .175, .36), 32)))
    R = lambda y: prof(y, [(.17, .405), (.75, .372), (1.42, .345)]); DW = lambda y: .118 - .035 * (y - .17) / .44
    def door(P): return np.maximum(np.maximum(np.abs(P[:, 0]) - DW(P[:, 1]), np.maximum(.10 - P[:, 1], P[:, 1] - .61)), -P[:, 2])
    def slit(P, grow=0.):
        d = np.full(len(P), 9.)
        for a, y in ((.0, 1.06), (2.2, .98), (-2.0, 1.12)): u = P[:, 0] * np.cos(a) - P[:, 2] * np.sin(a); v = P[:, 0] * np.sin(a) + P[:, 2] * np.cos(a); d = np.minimum(d, np.maximum(np.maximum(np.abs(u) - .026 - grow, np.abs(P[:, 1] - y) - .095 - grow), -v))
        return d
    def wall(P):   # courses of rough-faced blocks, a belt half way up, and a frame round the door
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; cd, n = courses(angle(P) * .375, y - .175, .1038, .2356); d = r - R(y) - .010 * sst(.0, .022, cd) * (n * .7 + .3) + .006 * (noise(P, 14) - .5); d = smax(d * .95, np.maximum(.16 - y, y - 1.44), .008); d = np.minimum(d, torus(P, .366, .800, .030, 1.2))
        fr = np.maximum(np.maximum(np.maximum(np.abs(P[:, 0]) - DW(y) - .045, y - .665), r - R(y) - .034), np.maximum(-P[:, 2], .17 - y)); lt = rbox(P, (0, .672, .39), (.190, .030, .055), .008); d = np.min([d, fr, lt], 0); d = smax(d, -np.maximum(door(P), R(y) - .075 - r), .006); return smax(d, -np.maximum(slit(P), R(y) - .06 - r), .005)
    def wallp(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .02; c = tone(k, 'parian'); cd, n = courses(angle(P) * .375, y - .175, .1038, .2356); c = joint(shade(c, .20 * (n - .5)), cd, .8, s=.006); c = mix(c, tone(k - .02, 'ochre'), .22 * sst(.5, .7, noise(P * [1, .35, 1] + 4, 7)))
        bd = band(y, 1.262, 1.392); c = coat(t, c, k - .02, bd, 'redpaint', 1.5); m = meander(angle(P) * 18 / (2 * pi), (y - 1.285) / .085) < .125; c = mix(c, tone(k + .08, 'parian'), m * band(y, 1.276, 1.378, .002) * .9); fr = (np.abs(P[:, 0]) < .195) * (P[:, 2] > .30) * (y < .71); c = np.where((fr > 0)[:, None], tone(k + .04, 'parian'), c); c = coat(t, c, k, fr * band(y, .645, .70), 'redpaint', .9)
        hole = np.maximum(sst(.008, -.004, door(P)), sst(.006, -.002, slit(P))) * (r < R(y) - .012); c = mix(c, tone(.05 + .10 * sst(.60, .17, y), 'black'), hole); c = dark(c, hole); c = shade(c, .16 * sst(.52, .70, noise(P * [1, .22, 1] + 2, 11)) * sst(.5, 1.25, y)); return grown(t, c, k, y - .17, .85)
    add('wall', wall, (-.46, .15, -.46), (.46, 1.46, .46), 2300, w, wallp, h=(.0095, .011, .0095), res=1.15)
    g = np.random.default_rng(8); cut = [1., 1., .45, 1., 1., .9, .20, 1.]; NM = 8
    def top(P):   # the platform on its brackets, and a parapet that has lost a tooth or two
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = smax((r - prof(y, [(1.40, .345), (1.44, .360), (1.50, .440), (1.53, .452), (1.58, .452)])) * .8, np.maximum(1.39 - y, y - 1.58), .007); a, b, i = wedge(P, 24); d = np.minimum(d, rbox(np.stack([a, y, b], 1), (0, 1.455, .375), (.018, .045, .055), .006)); u, v, j = wedge(P, NM); hi = 1.685 + .145 * A(cut)[j.astype(int) % NM] * (np.abs(u) < .098) + .018 * (noise(P, 12) - .5) * (A(cut)[j.astype(int) % NM] < 1)
        return np.minimum(d, smax(np.maximum(r - .440, .362 - r), np.maximum(1.56 - y, (y - hi) * .9), .008))
    def topp(t): P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .02; c = tone(k, 'parian'); d, n = courses(angle(P) * .44, y - 1.56, .125, .1728, .5); sd = (y > 1.585) * (t['N'][:, 1] < .5); c = joint(shade(c, .14 * (n - .5) * sd), d, sd * .7); fl = (r < .365) * (y > 1.56); c = shade(c, .18 * fl); c = coat(t, c, k, band(y, 1.515, 1.570) * (r > .44), 'redpaint', 1.2); return mix(c, tone(k * .7 + .1, 'lichen'), .7 * sst(.60, .68, noise(P, 13)) * sst(.3, .9, t['N'][:, 1]))
    add('top', top, (-.48, 1.37, -.48), (.48, 1.87, .48), 1500, w, topp, h=.0095, flat=True)
    def bowl(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = drum(P, .155, 1.57, 1.68, .012); d = np.minimum(d, smax((r - prof(y, [(1.67, .11), (1.72, .065), (1.78, .070), (1.83, .16), (1.90, .265), (1.96, .300)])) * .75, np.maximum(1.67 - y, y - 1.965), .007)); d = smax(d, -ell(P, (0, 2.0, 0), (.272, .145, .272)), .007); d = np.minimum(d, torus(P, .296, 1.962, .022)); a, b, i = wedge(P, 4, .5); return np.minimum(d, smax(np.abs(np.hypot(a, y - 1.975) - .055) - .013, np.abs(b - .312) - .014, .005))
    def bowlp(t): P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; c = bronze(t); ver = sst(.50, .66, .7 * noise(P, 9) + .4 * (1 - t['ao'])); c = mix(c, tone(value(t) + .02, 'greenpaint'), .55 * ver * (y > 1.68)); gd = near(y - 1.962, .020, .003) * (r > .27); c = np.where((gd > .5)[:, None], gold(t), dark(c, gd)); c = np.where((y < 1.685)[:, None], tone(value(t) + .03, 'parian'), c); inn = (r < .268) * (y > 1.85); return mix(c, tone(.12 + .1 * noise(P, 20), 'black'), .85 * inn)
    add('bowl', bowl, (-.37, 1.55, -.37), (.37, 2.06, .37), 900, w, bowlp, h=.0085); embers(K, 1.905, .255)
    a0, b0 = A([.66, .0, .30]), A([.395, 1.66, .175]); sd = nrm(A([-.16, 0, .36])); rung = [a0 + (b0 - a0) * (i + .6) / 11 for i in range(11)]
    def ladder(P): d = np.minimum(cap(P, a0 - sd * .075, b0 - sd * .060, .019, .016), cap(P, a0 + sd * .075, b0 + sd * .060, .019, .016)); return np.min([d] + [cap(P, q - sd * .078, q + sd * .078, .0125) for i, q in enumerate(rung) if i != 6], 0)
    add('ladder', ladder, (.28, -.02, .05), (.74, 1.72, .46), 700, w, lambda t: tone(value(t) - .06 + .10 * (noise(t['P'] - np.outer((t['P'] - a0) @ nrm(b0 - a0), nrm(b0 - a0)) * .9, 50) - .5), 'wood'), h=.0085, res=.8); return K

def egypt():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal(), metal('brass'); w = Wt(Root=1)
    def look(t, c, k, a, b, u, y, f, on):   # a door under the winged sun in front, and worn bands of signs on the other sides
        c = niches(t, c, k, a, b, on * (f != 0), .30); c = coat(t, c, k, on * (f != 0) * band(b, .36, .40, .004), 'redpaint', 1.2); c = winged(t, c, k, on * (f != 0) * 1., u * .95, y - .66); c = winged(t, c, k, on * (f == 0) * 1., u * .95, y - .735)
        fr = (f == 0) * box2(u, y - .38, .128, .235); dr = (f == 0) * 1. * (box2(u, y - .36, .088, .205) < 0); jam = (f == 0) * 1. * (fr < 0); c = np.where((jam > .5)[:, None], tone(k + .05, 'limestone'), c); c = coat(t, c, k, jam * band(y, .580, .612), 'redpaint', 1.); c = mix(c, tone(.05 + .12 * sst(.55, .17, y), 'black'), dr); return dark(c, dr)
    y1 = pylon(K, .425, .365, .17, .80, .062, look, 1100); OC = pi / 8
    def octo(P, r0): a, b, i = wedge(P, 8); return b - r0
    R2 = lambda y: prof(y, [(y1, .262), (1.44, .236)])
    def mid(P):
        y = P[:, 1]; d = smax(octo(P, R2(y)) * .97, np.maximum(y1 - .03 - y, y - 1.46), .008); a, b, i = wedge(P, 8); nc = np.maximum(np.maximum(np.abs(a) - .052, np.maximum(1.10 - y, np.hypot(np.minimum(0, 0 * y), 0) + y - 1.33)), .215 - b); d = smax(d, -nc, .004); return np.min([d, smax(octo(P, .236 + .055 * np.clip((y - 1.42) / .09, 0, 1) ** 2) * .9, np.maximum(1.41 - y, y - 1.53), .006), smax(octo(P, .300), np.maximum(1.52 - y, y - 1.56), .006), smax(octo(P, .288), np.maximum(y1 - .02 - y, y - y1 - .035), .006)], 0)
    def midp(t):
        P = t['P']; y = P[:, 1]; a, b, i = wedge(P, 8); k = value(t) + .02; c = tone(k, 'limestone'); d, n = courses(a + .3 * i, y - y1, .098, .17); c = joint(shade(c, .16 * (n - .5)), d, band(y, y1 + .04, 1.41)); ni_ = (np.abs(a) < .056) * band(y, 1.095, 1.335) * (b < .236); c = coat(t, c, k - .06, ni_, 'bluepaint', .6); c = shade(c, .25 * ni_); ed = (np.abs(box2(a, y - 1.215, .062, .127)) < .009) * (b > .228); c = coat(t, c, k + .02, ed, 'ochre', .5)
        lv = band(y, 1.430, 1.515) * (b > .236); x = angle(P) / (2 * pi) * 32; j = np.floor(x).astype(int) % 3; e = sst(.44, .38, np.abs(x % 1 - .5)) * lv
        for q, col in enumerate(('redpaint', 'bluepaint', 'greenpaint')): c = coat(t, c, k + .02, e * (j == q), col, .8)
        g = near(y - 1.540, .018, .003) * (b > .29); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('mid', mid, (-.34, y1 - .03, -.34), (.34, 1.58, .34), 1000, w, midp, h=.0085, flat=True)
    def last(P): r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = smax((r - prof(y, [(1.55, .165), (1.68, .150), (1.71, .150)])) * .95, np.maximum(1.54 - y, y - 1.72), .006); return np.minimum(d, torus(P, .152, 1.69, .018))
    def lastp(t): P = t['P']; y = P[:, 1]; k = value(t) + .03; c = tone(k, 'limestone'); c = coat(t, c, k, band(y, 1.575, 1.655) * (np.abs((angle(P) / (2 * pi) * 12) % 1 - .5) < .34), 'redpaint', .8); g = near(y - 1.69, .020, .003); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('last', last, (-.20, 1.53, -.20), (.20, 1.74, .20), 300, w, lastp, h=.0085)
    def bowl(P):   # a lotus that has opened: its petals stand up round the fire
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; a, b, i = wedge(P, 12); q = np.clip((y - 1.71) / .28, 0, 1); pt = prof(y, [(1.70, .085), (1.76, .120), (1.84, .215), (1.92, .285), (2.00, .325)]); hi = 2.015 - 2.9 * np.abs(a) ** 1.55 * 4.2; d = smax((r - pt) * .8, np.maximum(1.70 - y, (y - hi) * .7), .006); return smax(d, -np.maximum(ell(P, (0, 2.02, 0), (.285, .175, .285)), 1.5 - y), .006)
    def bowlp(t): P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; a, b, i = wedge(P, 12); k = value(t) + .02; q = np.clip((y - 1.72) / .28, 0, 1); ed = sst(.030, .050, np.abs(a) + .05 * (1 - q)); c = mix(tone(k + .02, 'bluepaint'), tone(k + .06, 'greenpaint'), sst(.45, .1, q)); c = mix(c, tone(k + .10, 'ochre'), near(np.abs(a), .008, .003) * (q < .9)); g = (y > 1.985 - 2.9 * np.abs(a) ** 1.55 * 4.2) * 1.; c = np.where((g > .5)[:, None], gold(t), dark(c, g)); inn = (r < .283) * (y > 1.85) * (t['N'][:, 1] > -.2) * (r < prof(y, [(1.84, .19), (1.92, .262), (2.0, .300)])); return mix(c, tone(.12 + .1 * noise(P, 20), 'black'), .85 * inn)
    add('bowl', bowl, (-.36, 1.69, -.36), (.36, 2.04, .36), 1000, w, bowlp, h=.008, res=1.1); embers(K, 1.895, .235); return K

ALL = dict(greek=greek, egypt=egypt)
if __name__ == '__main__': T = int(os.environ.get('T', 1024)); finish('Beacon', ALL[sys.argv[1]], sys.argv[2], T, T // 2, moves='shrine_moves:STILL')
