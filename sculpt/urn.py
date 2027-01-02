"""The golden urn that heroes carry from one altar to the other, and the two altars.
python urn.py urn|greek|egypt out.pkl, then python rig.py out.pkl ../models/urn.glb (or altar_0.glb, altar_1.glb)      One unit is 100 in the game.

Apuleius saw the urn in the procession that launched the ship of Isis, held to the chest of the last priest of all (Metamorphoses 11.11): a small urn of shining gold, skilfully hollowed, its bottom quite
round, marvellous Egyptian figures on the outside. Its mouth was not raised very high and ran out into a long channel of a spout. On the other side a handle swept far back in a wide curve, and on top of it,
in a twisted knot, sat an asp, rearing up the striped and scaly swelling of its neck. In it was the water of the Nile.
The Greek altar is a round one with ox skulls and garlands, as hundreds stood on Delos. The Egyptian one lies in the middle of four signs for "offering", a loaf on a mat, which point to the four
quarters, like the great altar of the sun temple at Abu Ghurob."""
from shrines import *

# ---------------------------------------------------------------- the urn. Its spout points along +Z
SPOUT = curve([(0, .25, .14), (0, .31, .27), (0, .42, .39), (0, .52, .49), (0, .565, .60)], 24)
GRIP = curve([(0, .17, -.17), (0, .22, -.31), (0, .38, -.41), (0, .54, -.37), (0, .585, -.24), (0, .52, -.085)], 30)
KNOT = curve([(.046 * np.cos(a), .50 + .0135 * a, -.345 + .046 * np.sin(a) + .010 * a) for a in np.linspace(0, 4 * pi, 26)] + [(.030, .715, -.29), (0, .775, -.325), (0, .855, -.325), (0, .925, -.265), (0, .945, -.19)], 74)
HEAD = A([0, .950, -.165]); UP0 = .62   # where along its body the swelling of the neck begins

def urn():
    K = site([]); add, Wt = K.add, K.Wt; w = Wt(Root=1); gold, pale = gild('gilt', .05, .25), gild('gilt', .16, .2)
    def body(P):
        r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = ell(P, (0, .21, 0), (.222, .21, .222)); d = blend(.045, d, drum(P, .088, .32, .485, .01)); d = np.minimum(d, torus(P, .098, .488, .019, .9)); d = smax(d, -np.maximum(r - .078, .40 - y), .006)
        for q in (.128, .298): d = np.minimum(d, torus(P, .222 * np.sqrt(1 - ((q - .21) / .21) ** 2), q, .0105))
        a, b, i = wedge(P, 16); leaf = near(np.abs(a) - .030 * np.sin(pi * np.clip(y / .125, 0, 1)) ** .7 * 1.25, .003, .003) * (y < .118); return d - .005 * leaf * (r > .03)
    def bodyp(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; c = gold(t); k = light(t); u = angle(P) / (2 * pi) * 12; on = band(y, .145, .282, .003) * (r > .12); c = mix(c, tone(k - .16, 'bluepaint'), on)
        c = written(t, c, k + .16, on, u * .110, y - .1585, .110, .110, .098, 2, 'gilt'); a, b, i = wedge(P, 16); leaf = sst(.004, -.002, np.abs(a) - .030 * np.sin(pi * np.clip(y / .125, 0, 1)) ** .7 * 1.25) * (y < .116) * (r > .05); c = mix(c, tone(k - .02, 'greenpaint'), leaf * (i % 2)); c = mix(c, tone(k - .04, 'redpaint'), leaf * (1 - i % 2))
        z = np.abs(((angle(P) / (2 * pi) * 20) % 1) - .5) * 2; sh = band(y, .318, .385, .003) * (r > .10); c = mix(c, tone(k, 'bluepaint'), sh * sst(.06, -.06, (y - .318) / .067 - z)); inn = (r < .080) * (y > .39); return np.where((inn > 0)[:, None], tone(.25 + 0 * k, 'gilt'), c)
    add('body', body, (-.25, -.01, -.25), (.25, .52, .25), 1000, w, bodyp, h=.0062, res=1.25)
    add('water', lambda P: drum(P, .081, .43, .455, .004), (-.09, .42, -.09), (.09, .47, .09), 90, w, lambda t: glow(tone(.55 + .35 * noise(t['P'], 30), 'orb'), np.ones(len(t['P']))), h=.005, res=.7)
    def spout(P): T, O, D = along(P, SPOUT); r = np.linalg.norm(O, axis=1); d = r - prof(T, [(0, .066), (.25, .046), (.75, .034), (.93, .036), (1, .050)]); d = smax(d, -ell(P, SPOUT[-1] + A([0, .016, .046]), (.033, .033, .052)), .004); return np.minimum(d, np.maximum(np.abs(T - .30) * .6 - .010, r - .056)) * .9
    def spoutp(t): P = t['P']; T, O, D = along(P, SPOUT); k = light(t); s = np.arctan2(O[:, 0], O[:, 1]); c = gold(t); c = mix(c, tone(k - .02, 'bluepaint'), band(T, .36, .88, .01) * sst(.52, .60, ((T * 9 + s / (2 * pi)) % 1))); lip = np.linalg.norm(P - SPOUT[-1] - A([0, .022, .01]), axis=1) < .036; return glow(mix(c, tone(.75 + 0 * k, 'orb'), lip * (T > .95) * 1.), lip * (T > .95) * 1.)
    add('spout', spout, (-.08, .17, .06), (.08, .65, .68), 480, w, spoutp, h=.0062)
    def grip(P): T, O, D = along(P, GRIP); return np.linalg.norm(O, axis=1) - prof(T, [(0, .040), (.12, .025), (.85, .023), (1, .036)])
    add('grip', grip, (-.06, .11, -.46), (.06, .64, -.03), 420, w, pale, h=.0062)
    def asp(P):
        T, O, D = along(P, KNOT); hood = prof(T, [(0, 0), (UP0, 0), (.80, 1.), (.90, .55), (1, 0)]); r0 = prof(T, [(0, .007), (.10, .017), (UP0, .021), (1, .022)]); d = (np.hypot(O[:, 0] / (1 + 2.5 * hood), np.hypot(O[:, 1], O[:, 2]) * (1 + .15 * hood)) - r0) * .55
        return blend(.014, d, ell(P, HEAD, (.031, .022, .046)))
    def aspp(t):   # striped across, with a gold belly, and the eyes of an asp that is meant to be looked at
        P = t['P']; T, O, D = along(P, KNOT); k = light(t) + .04; c = tone(k - .05, 'greenpaint'); c = mix(c, tone(k + .06, 'ochre'), sst(.55, .68, (T * 34) % 1) * (T < .97)); up = T > UP0; fr = up * (P[:, 2] > KNOT[np.clip((T * (len(KNOT) - 1)).astype(int), 0, len(KNOT) - 1), 2] + .002); c = mix(c, tone(k - .02, 'redpaint'), fr * (np.abs(P[:, 0]) > .026) * (T < .95)); c = mix(c, pale(t), fr * (np.abs(P[:, 0]) < .022) * (T < .95))
        q = P - HEAD; e = np.hypot(q[:, 2] - .012, q[:, 1] - .008); on = (np.abs(q[:, 0]) > .012); c = mix(c, tone(k + .25, 'ember'), on * sst(.0125, .0095, e)); c = mix(c, A([.05, .02, .05]), on * sst(.0055, .004, e)); return glow(c, on * sst(.0125, .0095, e))
    add('asp', asp, (-.10, .44, -.45), (.10, 1.0, -.09), 1100, w, aspp, h=.0056, res=1.25); return K

# ---------------------------------------------------------------- the altars. The middle is left flat for the urn, at .46
TOP = .46; OUT = 1.06
def block_(P, R, lip=.33):
    "the round block: a foot, a waist, a cornice and a hollow top"
    r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; d = np.min([drum(P, .36, .05, .115, .012), torus(P, .315, .130, .026), smax((r - R(y)) * .9, np.maximum(.10 - y, y - .40), .006), smax((r - prof(y, [(.365, .275), (.405, lip)])) * .8, np.maximum(.36 - y, y - TOP), .008)], 0); return smax(d, -np.maximum(r - .235, TOP - .022 - y), .006)
def ground(rows): return lambda P: np.min([drum(P, r, 0, y, .010) for r, y in rows], 0)
ROWS = [(OUT, .040), (.93, .072)]
LOWG = lambda: joined(turned([(OUT, .0), (OUT, .030), (OUT - .01, .040), (.90, .040)], 56), turned([(.93, .038), (.93, .062), (.92, .072), (.30, .072)], 56))

def greek():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; w = Wt(Root=1); gold = metal()
    def floorp(t):   # slabs, and round the block a band of waves, blue on white
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .04; c = tone(k, 'parian'); u = angle(P) / (2 * pi); top = t['N'][:, 1] > .5; out = r > .932; row = np.where(out, 0, np.where(r > .80, 1, 2)); n_ = A([22, 16, 12])[row]; d, n = courses(u * n_ + row * .5, y * 0 + .5, 1., 1., 0.); d = np.minimum(d * r * 2 * pi / n_, np.minimum(np.abs(r - .80), 9.)); c = joint(shade(c, .12 * (n - .5)), d, top * ((r > .795) | (r < .50)) * 1.)
        on = top * band(r, .535, .775, .003); c = coat(t, c, k - .05, on, 'bluepaint', .6); W = 20; x = ((u * W) % 1 - .5) * 2 * pi * .655 / W; v = r - .655; a = np.arctan2(v - .004, x - .006); s = np.hypot(x - .006, v - .004); curl = np.abs(s - .020 - .052 * (((a - 1.1) / (2 * pi)) % 1)) - .0115; foot = np.maximum(v + .050 - .030 * np.cos(x * W / .655), -.13 - v); m = on * np.maximum(sst(.004, -.003, curl) * (s < .084), sst(.004, -.003, foot)); c = mix(c, tone(k + .10, 'parian'), np.clip(m, 0, 1) * band(r, .552, .758, .002))
        g = top * np.max([near(r - .535, .008, .003), near(r - .775, .008, .003)], 0); c = coat(t, c, k, (y < .034) * (r > 1.04) * 1., 'redpaint', 1.3); c = grown(t, c, k, (OUT - r) * .9 + .03 * (y > .05), .17); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('floor', ground(ROWS), (-1.08, -.01, -1.08), (1.08, .09, 1.08), 900, w, floorp, h=(.012, .0065, .012), flat=True, low=LOWG())
    R = lambda y: .272 + 0 * y; N = 4
    def relief(P):
        "on the wall of the drum: an ox's skull, and half a garland to each side. Which of them, and how far outside it"
        a, b, i = wedge(P, N); y = P[:, 1]; x = np.abs(np.arcsin(np.clip(a / .285, -1, 1)) * .285); half = pi * .285 / N; v = y - .285
        skull = np.minimum((np.hypot(x / .046, (v - .012) / .036) - 1) * .036, np.maximum(x - .030 + .22 * (-v - .0) * .5, np.maximum(v, -.082 - v))); eye = np.hypot((x - .025) / .013, (v - .004) / .010) - 1
        horn = np.minimum(seg2(x, v, (.036, .030), (.072, .034)), seg2(x, v, (.072, .034), (.086, .066))) - .0095; q = np.clip((x - .050) / (half - .050), 0, 1); sag = .024 - .108 * np.sin(q * pi / 2) ** .8; swag = (np.abs(v - sag) - (.016 + .016 * q)) * .8; swag = np.where(x < .048, 9., swag); return skull, horn, swag, eye, x, v, half
    def alt(P):
        sk, ho, sw, ey, x, v, half = relief(P); r = np.hypot(P[:, 0], P[:, 2]); d = block_(P, R); on = np.maximum(r - .272, 0); wall = (P[:, 1] > .165) * (P[:, 1] < .365); raise_ = np.max([.030 * sst(.004, -.016, sk), .026 * sst(.003, -.006, ho), .034 * sst(.004, -.016, sw) * (1 + .25 * (noise(P, 46) - .5))], 0) - .018 * sst(.3, -.3, ey) * (sk < 0); return np.minimum(d, np.where(wall, (r - .270 - raise_) * .6, 9.))
    def altp(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .05; c = tone(k, 'parian'); wall = band(y, .158, .372, .002) * (r > .255) * (r < .32); c = mix(c, tone(k - .07, 'redpaint'), wall); sk, ho, sw, ey, x, v, half = relief(P); m = wall * sst(.003, -.002, sw); f = noise(P, 42); leaf = mix(tone(k - .02 + .25 * (f - .5), 'greenpaint'), tone(k + .05, 'redpaint'), sst(.60, .66, noise(P + 5, 30))); leaf = mix(leaf, tone(k + .08, 'ochre'), sst(.63, .68, noise(P + 11, 32))); c = dark(mix(c, leaf, m), m)
        m = wall * sst(.003, -.002, sk); c = dark(mix(c, tone(k + .08, 'bone'), m), m); c = mix(c, tone(.10 + 0 * k, 'black'), m * sst(.15, -.15, ey)); g = np.max([wall * sst(.003, -.002, ho), near(y - .130, .022, .003) * (r > .30), near(y - .418, .010, .003) * (r > .30), near(r - .245, .008, .003) * (y > TOP - .03)], 0)
        u = angle(P) / (2 * pi) * 36; tooth = (y > .372) * (y < .404) * (r > .27); c = coat(t, c, k - .02, tooth * sst(.45, .55, np.abs((u % 1) - .5) * 2), 'bluepaint', .5); c = grown(t, c, k, y - .05, .12); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('altar', alt, (-.38, .05, -.38), (.38, .48, .38), 2600, w, altp, h=.0062, res=1.25); return K

def egypt():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; w = Wt(Root=1); gold = metal()
    def hotep(P):
        "a mat with a loaf on it, seen from above, one to each quarter: the mat lies round the block and the loaf points out"
        a, b, i = wedge(P, 4); mat = box2(a, b - .455, .300, .048); loaf = np.maximum((np.hypot(a / .135, (b - .50) / .275) - 1) * .135, .503 - b); return mat, loaf, a, b
    def floorf(P): m, l, a, b = hotep(P); d = ground(ROWS)(P); y = np.abs(P[:, 1] - .072) < .03; return d - .012 * y * sst(.006, -.006, np.minimum(m, l))
    def floorp(t):
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .03; c = tone(k, 'limestone'); u = angle(P) / (2 * pi); top = t['N'][:, 1] > .5; out = r > .932; d, n = courses(np.where(out, u * 22, u * 16 + .5), y * 0 + .5, 1., 1., 0.); c = joint(shade(c, .12 * (n - .5)), d * r * 2 * pi / np.where(out, 22, 16), top * (r > .79) * 1.)
        m, l, a, b = hotep(P); inn = top * (r < .785); c = coat(t, c, k - .07, inn * 1., 'bluepaint', .45); tri = np.abs(((r * 15) % 1) - .5) * 4 - 1; wv = (u * 48 + .16 * tri); z = np.abs(((u * 40) % 1) - .5) * 4 - 1; wave = near(((r * 17 + .17 * z) % 1) - .5, .13, .05) * inn * sst(.012, .030, np.minimum(m, l)); c = mix(c, tone(k + .10, 'bluepaint'), .75 * wave)
        mm = inn * sst(.003, -.003, m); ll = inn * sst(.003, -.003, l); c = mix(c, tone(k + .02, 'greenpaint'), mm); c = mix(c, tone(k + .10, 'parian'), mm * sst(.62, .74, np.abs(((a * 13) % 1) - .5) * 2)); c = mix(c, tone(k + .08, 'parian'), ll); c = shade(c, .18 * ll * near(np.hypot(a / .135, (b - .50) / .275) - .62, .035, .02)); ed = np.maximum(near(m, .007, .003), near(l, .007, .003) * (m > .004))
        g = np.maximum(ed * inn, top * near(r - .785, .009, .003)); blk = (u * 64) % 4; side = (y < .034) * (r > 1.04); c = coat(t, c, k - .02, side * (blk < 1) * 1., 'bluepaint', .8); c = coat(t, c, k - .02, side * (blk >= 2) * (blk < 3) * 1., 'redpaint', .8); c = drifted(t, c, k, (OUT - r) * .9 + .03 * (y > .05), .17); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('floor', floorf, (-1.08, -.01, -1.08), (1.08, .10, 1.08), 1500, w, floorp, h=(.0115, .0065, .0115), flat=True)
    R = lambda y: prof(y, [(.13, .288), (.20, .255), (.30, .252), (.40, .300)])
    def alt(P): a, b, i = wedge(P, 20); y = P[:, 1]; return block_(P, R, .345) - .010 * band(y, .315, .395, .004) * sst(.004, -.004, np.abs(a) - .034) * (np.hypot(P[:, 0], P[:, 2]) > .24)
    def altp(t):   # lotus petals above and below, and between them signs in gold on blue
        P = t['P']; r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; k = value(t) + .04; c = tone(k, 'limestone'); wall = (r > .235) * (r < .37); u = angle(P) / (2 * pi); on = wall * band(y, .192, .300, .002); c = mix(c, tone(k - .12, 'bluepaint'), on); c = written(t, c, k + .16, on, u * 16 * .100, y - .196, .100, .100, .090, 5, 'gilt')
        a, b, i = wedge(P, 20); h = np.clip((y - .312) / .088, 0, 1); pet = wall * (y > .312) * (y < .405); s = np.abs(a) / .046; c = np.where((pet > 0)[:, None], tone(k - .05, 'greenpaint'), c); c = mix(c, tone(k + .02, 'bluepaint'), pet * sst(.05, -.02, s - .95 * np.sqrt(np.clip(1 - h ** 2, 0, 1)))); c = mix(c, tone(k + .10, 'parian'), pet * sst(.05, -.02, s - .45 * np.sqrt(np.clip(1 - (h * 1.25) ** 2, 0, 1))))
        low = (y > .05) * (y < .112) * (r > .33); c = coat(t, c, k - .02, low * (i % 2), 'redpaint', .7); c = coat(t, c, k - .02, low * (1 - i % 2), 'bluepaint', .7); g = np.max([near(y - .130, .022, .003) * (r > .29), wall * near(y - .188, .007, .002), wall * near(y - .305, .007, .002), (y > .408) * (r > .325) * (t['N'][:, 1] < .6), near(r - .245, .009, .003) * (y > TOP - .03)], 0); c = drifted(t, c, k, y - .05, .12); return np.where((g > .5)[:, None], gold(t), dark(c, g))
    add('altar', alt, (-.38, .05, -.38), (.38, .48, .38), 1900, w, altp, h=.0066, res=1.25); return K

ALL = dict(urn=urn, greek=greek, egypt=egypt)
if __name__ == '__main__': n = sys.argv[1]; T = int(os.environ.get('T', 1024 if n == 'urn' else 2048)); finish('Urn', ALL[n], sys.argv[2], T, T if n == 'urn' else T // 2, moves='shrine_moves:STILL')
