"""The kerbs of the two springs heroes return to, and the lamps on them.
python springs.py healing|sacred out.pkl

The Pantheon's is a spring of Asclepius, as at Epidaurus and Kos, where the sick slept beside the water. The Balance's is a sacred lake, as every Egyptian temple had for its priests to wash in.
Only the kerb and the lamps are here. The water and what shows through it are drawn by shaders/spring.gdshader, and the kerb is low enough to walk over.
The open side (+Z) looks at the throne; the lamps stand on the others."""
from shrines import *

LAMPS = np.radians([90, 135, 180, 225, 270]); LR, OUT = 2.312, 2.47
def at_lamp(P):
    "a place measured from the lamp nearest to it, +Z pointing out"
    a = angle(P) % (2 * pi); i = np.abs((a[:, None] - LAMPS + pi) % (2 * pi) - pi).argmin(1); s, c = np.sin(LAMPS[i]), np.cos(LAMPS[i]); x, z = P[:, 0], P[:, 2]; return np.stack([x * c - z * s, P[:, 1], x * s + z * c - LR], 1), i
def kerb(P):
    r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; n = (angle(P) / (2 * pi) * 40) % 1; gap = .006 * near((n - .5) * .367 - .1835 * np.sign(n - .5), .006, .006)
    top = smax(np.abs(r - 2.315) - .110, y - .125, .030); step = smax(np.abs(r - 2.3375) - .1325, y - .055, .010); return np.maximum(np.minimum(top + gap, step), -.01 - y)
LOW = lambda: turned([(OUT, .0), (OUT, .046), (OUT - .010, .055), (2.425, .056), (2.425, .096), (2.398, .124), (2.232, .124), (2.206, .098), (2.206, .0)], 80)
def healing():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold, bronze = metal(), metal('brass')
    def kerbp(t):   # blocks of marble with a red and a blue egg on each, and a gold lip over the water
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .03; c = tone(k, 'parian'); u = angle(P) / (2 * pi) * 40; d, n = courses(u, y * 0 + .5, 1., 1., 0.); top = t['N'][:, 1] > .6; c = joint(shade(c, .10 * (n - .5)), d * .367, 1.); f = (u % 1 - .5) * .367
        egg = (np.hypot(f / .085, (r - 2.315) / .038) - 1) * .038; on = top * (r < 2.41) * 1.; i = np.floor(u).astype(int) % 2; c = coat(t, c, k - .02, on * sst(.004, -.002, egg) * (i == 0), 'redpaint', .8); c = coat(t, c, k - .02, on * sst(.004, -.002, egg) * (i == 1), 'bluepaint', .8); c = shade(c, .4 * on * near(egg - .010, .004, .003)); dart = on * np.maximum(near(np.abs(f) - .135, .006, .003) * band(r, 2.27, 2.36), 0); c = mix(c, tone(k - .05, 'ochre'), dart)
        g = near(r - 2.224, .012, .003) * (y > .07); c = grown(t, c, k, (OUT - r) * .8 + .04 * (y > .06), .15); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('kerb', kerb, (-2.5, -.01, -2.5), (2.5, .15, 2.5), 2600, Wt(Root=1), kerbp, h=(.0165, .0065, .0165), flat=True, low=LOW())
    R = lambda y: prof(y, [(.10, .118), (.14, .105), (.17, .078), (.30, .070), (.34, .088)])
    def stand(P): q, i = at_lamp(P); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; th = np.arctan2(q[:, 0], q[:, 2]); return np.minimum(smax((r - R(y) + .008 * np.sqrt(np.clip(1 - (1 - np.abs(np.sin(th * 6))) ** 2, 0, 1)) * band(y, .18, .30, .01)) * .85, np.maximum(.05 - y, y - .345), .006), slab(q, .112, .345, .378, .007))
    def standp(t): q, i = at_lamp(t['P']); y = q[:, 1]; th = np.arctan2(q[:, 0], q[:, 2]); k = value(t) + .03 - .10 * (1 - sst(0, .55, np.abs(np.sin(th * 6)))) * band(y, .19, .29); c = tone(k, 'parian'); c = coat(t, c, k, band(y, .315, .342), 'redpaint', .5); g = near(y - .155, .016, .003); c = grown(t, c, k, y - .09, .10); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    lows = lambda p, n: [turned(p, n, (0, LR), by=a) for a in LAMPS]
    add('stands', stand, (-2.5, .04, -2.5), (2.5, .39, 2.5), 2000, Wt(Root=1), standp, h=(.0085, .0085, .0085), flat=True, low=joined(*lows([(.118, .10), (.105, .142), (.076, .172), (.070, .30), (.086, .342)], 10), *lows([(.112, .345), (.112, .372), (.104, .378), (.02, .378)], 0)))
    def bowl(P):
        q, i = at_lamp(P); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; b = np.maximum(r - prof(y, [(.370, .050), (.395, .062), (.43, .118), (.475, .142)]), np.maximum(.37 - y, y - .475)) * .8; b = smax(b, -ell(q, (0, .505, 0), (.126, .080, .126)), .005); b = np.minimum(b, np.hypot(r - .139, y - .475) - .012); a, e, j = wedge(q, 3, 0.); return np.minimum(b, smax(np.abs(np.hypot(a, y - .512) - .030) - .009, np.abs(e - .140) - .009, .004))
    def bowlp(t): q, i = at_lamp(t['P']); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; c = bronze(t); g = np.maximum(near(y - .475, .014, .003) * (r > .12), (y > .49) * 1.); c = np.where((g > .5)[:, None], gold(t), dark(c, g)); inn = (r < .122) * (y > .40) * (t['N'][:, 1] > .3); h = np.clip(1.3 * noise(t['P'], 24) - .1, 0, 1); return glow(mix(c, tone(h, 'ember'), inn * 1.), inn * (.5 + .5 * h))
    add('bowls', bowl, (-2.5, .36, -2.5), (2.5, .57, 2.5), 2200, Wt(Root=1), bowlp, h=.0085, res=1.1); return K
def sacred():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal()
    def kerbp(t):   # the coloured blocks of a painted frame, and a gold lip over the water
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .03; c = tone(k, 'limestone'); u = angle(P) / (2 * pi) * 40; d, n = courses(u, y * 0 + .5, 1., 1., 0.); top = t['N'][:, 1] > .6; c = joint(shade(c, .12 * (n - .5)), d * .367, 1.); w = (u * 2) % 1; s = np.floor(u * 2).astype(int) % 4; on = top * band(r, 2.258, 2.372, .003) * sst(.12, .16, np.minimum(w, 1 - w)) * sst(.035, .055, np.abs(w - .5))
        for j, col in enumerate(('bluepaint', 'redpaint', 'greenpaint', 'ochre')): c = coat(t, c, k - .03, on * (s == j), col, .8)
        ed = np.minimum(np.abs(np.minimum(w, 1 - w) - .13) * .183, np.minimum(np.abs(r - 2.256), np.abs(r - 2.374))); c = shade(c, .25 * top * (r < 2.38) * near(ed, .003, .003)); tri = np.abs(((u * 3) % 1) - .5) * 4 - 1; side = (r > 2.43) * (t['N'][:, 1] > .5); c = mix(c, tone(k - .04, 'bluepaint'), side * near(r - 2.449 - .007 * tri, .0045, .002))
        g = near(r - 2.224, .012, .003) * (y > .07); c = drifted(t, c, k, (OUT - r) * .8 + .04 * (y > .06), .15); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('kerb', kerb, (-2.5, -.01, -2.5), (2.5, .15, 2.5), 2600, Wt(Root=1), kerbp, h=(.0165, .0065, .0165), flat=True, low=LOW())
    R = lambda y: prof(y, [(.10, .105), (.125, .100), (.15, .050), (.24, .042), (.30, .050)])
    def stem(P): q, i = at_lamp(P); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; return smax((r - R(y)) * .85, np.maximum(.05 - y, y - .31), .006)
    def stemp(t): q, i = at_lamp(t['P']); y = q[:, 1]; th = np.arctan2(q[:, 0], q[:, 2]); k = value(t); c = tone(k + .02 - .12 * near(np.sin(th * 5), .25, .2), 'greenpaint'); g = np.maximum((y < .135) * 1., near(y - .292, .012, .003)); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('stems', stem, (-2.5, .04, -2.5), (2.5, .32, 2.5), 900, Wt(Root=1), stemp, h=.0085, flat=True, low=joined(*[turned([(.105, .10), (.100, .125), (.050, .15), (.042, .24), (.050, .305)], 10, (0, LR), by=a) for a in LAMPS]))
    def petals_(P):   # an open lotus: two rows of petals round a cup of light
        q, i = at_lamp(P); r, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]; o = np.full(len(P), 9.); row = np.zeros(len(P))
        for n_, off, H, lean in ((8, 0., .235, .62), (8, .5, .215, 1.02)):
            a, b, j = wedge(q, n_, off); s = np.clip((y - .285) / H, 0, 1); mid = .030 + lean * .165 * s ** 1.5; w = .066 * np.sin(pi * np.clip(s * .86 + .14, 0, 1)) ** .8; d = smax(np.abs(b - mid) - .010, np.maximum(np.abs(a) - w, np.maximum(.285 - y, y - .285 - H)), .006) * .75; row = np.where(d < o, off, row); o = np.minimum(o, d)
        return o, row, q
    def petalp(t): d, row, q = petals_(t['P']); y = q[:, 1]; k = value(t) + .04; s = np.clip((y - .285) / .22, 0, 1); c = mix(tone(k - .06, 'greenpaint'), tone(k - .02, 'bluepaint'), np.where(row > .2, sst(.55, .15, 1 - s), 1.)); c = mix(c, tone(k + .10, 'parian'), (row < .2) * sst(.72, .98, s) * .8); return glow(c, (row < .2) * .45 * sst(.3, .9, s))
    add('petals', lambda P: petals_(P)[0], (-2.6, .27, -2.6), (2.6, .54, 2.6), 3400, Wt(Root=1), petalp, h=.0058, res=1.1)
    def heart(P): q, i = at_lamp(P); return ell(q, (0, .395, 0), (.056, .088, .056))
    add('hearts', heart, (-2.45, .28, -2.45), (2.45, .50, 2.45), 500, Wt(Root=1), lambda t: glow(tone(.70 + .25 * t['N'][:, 1], 'parian') * [.80, .95, 1.], np.ones(len(t['P']))), h=.0085, res=.7); return K
ALL = dict(healing=healing, sacred=sacred)
if __name__ == '__main__':
    n, T = sys.argv[1], int(os.environ.get('T', 3072)); finish('Spring', ALL[n], sys.argv[2], T, T // 2, moves='shrine_moves:STILL')
