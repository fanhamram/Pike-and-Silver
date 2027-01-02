"""What stands on the walls of the two bases: birds of the two gods, fire bowls beside the gates, and flagpoles with their flags.
python ramparts.py eagle|falcon|bowl|lotus|pole|mast out.pkl      python ramparts.py flags ../scenery

An eagle is Zeus's bird. A falcon with the double crown is Horus, the son of Osiris, as he stands before his temple at Edfu. Egyptian temples flew long pennants from masts
before their gates. One unit is 100 in the game, and everything stands at 0 on top of a wall."""
from shrines import *
from guardians import mir
import springs
from shrines import _attr

def plinth(w, h): return lambda P: np.minimum(rbox(P, (0, h * .30, 0), (w, h * .32, w * .80), .012), rbox(P, (0, h * .78, 0), (w * .84, h * .24, w * .66), .010))
def eagle():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); S = 2.5; Y = .158; R0 = turn3(.12, 0, 0)
    def basep(t): P = t['P']; k = value(t) + .03; c = tone(k, 'parian'); return grown(t, coat(t, c, k, band(P[:, 1], .070, .098, .003) * (t['N'][:, 1] < .5), 'redpaint', .6), k, P[:, 1] - .02, .1)
    add('base', plinth(.24, .16), (-.27, -.02, -.24), (.27, .19, .24), 120, Wt(Root=1), basep, h=.011, flat=True)
    def wing(X): w = X - A([.045, .225, -.010]); return w @ turn3(-.35, 0, 0)
    def bird(P):   # the one on his sceptre, grown up
        q = (P - A([0, Y, 0])) @ R0 / S; X = mir(q); d = blend(.03, ell(X, (0, .145, -.005), (.066, .110, .078), turn3(0, .35, 0)), ell(X, (0, .225, .040), (.046, .060, .046))); d = blend(.014, d, ell(X, (0, .292, .066), (.036, .037, .044))); d = blend(.006, d, cap(X, (0, .293, .090), (0, .286, .116), .023, .017), cap(X, (0, .286, .116), (0, .276, .128), .017, .010)); d = blend(.004, d, cap(X, (0, .277, .127), (0, .256, .128), .010, .002)); d = blend(.008, d, cap(X, (.020, .309, .094), (.030, .305, .066), .0075, .005)); th = np.arctan2(X[:, 0], X[:, 2]); d = d - .0045 * np.abs(np.sin(th * 4 + X[:, 1] * 62) * np.sin(th * 4 - X[:, 1] * 62)) * band(X[:, 1], .05, .250, .02); d = blend(.01, d, cap(X, (.034, .08, .005), (.036, .02, .012), .026, .016)); d = blend(.006, d, *[cap(X, (.036, .012, .012), (.036 + a, .004, b), .010, .007) for a, b in ((-.016, .050), (.004, .056), (.022, .046), (0, -.030))])
        ta = X - A([0, .07, -.075]); ta = ta @ turn3(0, -.95, 0); d = np.minimum(d, smax(ell(ta, (0, -.07, 0), (.061, .115, .016)) - .004 * np.sin(ta[:, 0] * 190), ta[:, 1] - .02, .01)); w = wing(X); u, v = w[:, 0], w[:, 1]; top = .04 + .245 * np.sin(np.clip(u / .30, 0, 1.15) * pi * .62) - 7.5 * np.maximum(u - .22, 0) ** 1.5; tip = -.135 - .10 * np.sin(np.clip(u / .30, 0, 1) * pi * .5) + 1.75 * np.maximum(u - .10, 0) ** 1.35 - .022 * np.abs(((u / .034) % 1) - .5) * 2 * (u > .05); th_ = .017 - .030 * u + .004 * np.sin(u / .034 * 2 * pi); pl = smax(np.maximum(v - top, tip - v) * .85, np.maximum(-.02 - u, u - .315), .02); return np.minimum(d, smax(pl, np.abs(w[:, 2] + .25 * u * u) - np.maximum(th_, .007), .005)) * S
    def birdp(t):   # short feathers in rows along the front of a wing, then the long ones
        q = (t['P'] - A([0, Y, 0])) @ R0 / S; c = gold(t); X = mir(q); w = wing(X); u, v = w[:, 0], w[:, 1]; top = .04 + .245 * np.sin(np.clip(u / .30, 0, 1.15) * pi * .62) - 7.5 * np.maximum(u - .22, 0) ** 1.5; on = (u > .03) * (np.abs(w[:, 2] + .25 * u * u) < .03) * (np.hypot(X[:, 0], X[:, 2]) > .062) * 1.; down = (top - v) / .052 - .25 * np.abs(np.sin(u / .026 * pi)); short = sst(3.15, 3.05, down); row = np.abs(down % 1 - .5)
        c = shade(c, on * (.34 * short * sst(.38, .49, row) * (down > .5) + .36 * (1 - short) * sst(.33, .48, np.abs(((u + .10 * (top - v)) / .034) % 1 - .5)))); th = np.arctan2(X[:, 0], X[:, 2]); c = shade(c, .26 * (1 - on) * band(q[:, 1], .05, .250, .02) * sst(.30, .05, np.abs(np.sin(th * 4 + q[:, 1] * 62) * np.sin(th * 4 - q[:, 1] * 62)))); ey = np.hypot(X[:, 1] - .298, X[:, 2] - .086) < .0085; return np.where((ey * (X[:, 0] > .015))[:, None], dark(c, ey * 1.), c)
    add('bird', bird, (-.97, .12, -.72), (.97, 1.66, .55), 1700, Wt(Root=1), birdp, h=.0125, res=1.2); return K
def falcon():
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal()
    def basep(t): P = t['P']; k = value(t) + .03; c = tone(k, 'limestone'); return drifted(t, coat(t, c, k, band(P[:, 1], .070, .098, .003) * (t['N'][:, 1] < .5), 'bluepaint', .6), k, P[:, 1] - .02, .1)
    add('base', plinth(.24, .16), (-.27, -.02, -.24), (.27, .19, .24), 120, Wt(Root=1), basep, h=.011, flat=True); BT = turn3(0, .30, 0)
    def parts(P):
        X = mir(P - A([0, .16, 0])); body = blend(.05, ell(X, (0, .300, -.010), (.140, .270, .150), BT), ell(X, (0, .470, .045), (.110, .120, .110))); legs = blend(.02, cap(X, (.066, .13, .045), (.066, .02, .075), .052, .030), *[cap(X, (.066, .018, .075), (.066 + a, .012, .150), .020, .014) for a in (-.030, 0, .030)]); head = blend(.03, ell(X, (0, .600, .075), (.092, .090, .105)), ell(X, (0, .520, .050), (.088, .080, .085)))
        beak = blend(.010, cap(X, (0, .600, .165), (0, .580, .215), .034, .020), cap(X, (0, .580, .212), (0, .545, .222), .018, .004)); q = (X - A([.085, .33, -.03])) @ turn3(0, .30, 0); wing = smax(ell(q, (.030, -.02, -.010), (.060, .300, .135)), -.42 - q[:, 1], .01); tail = smax(rbox((X - A([0, .07, -.155])) @ turn3(0, .42, 0), (0, 0, 0), (.062, .150, .018), .010), -X[:, 1] - .0, .005); return X, body, legs, head, beak, wing, tail
    def bird(P): X, body, legs, head, beak, wing, tail = parts(P); return np.min([blend(.02, blend(.03, body, head), legs), beak, wing, tail], 0)
    def birdp(t):
        P = t['P']; X, body, legs, head, beak, wing, tail = parts(P); k = value(t) + .03; x, y, z = X.T; which = np.argmin([body, legs, head, beak, wing, tail], 0); v = (y * 17 + .5 * (np.floor(x * 20) % 2)) % 1; c = mix(tone(k + .06, 'limestone'), tone(k - .02, 'bluepaint'), .75 * (sst(.16, .10, np.hypot((x * 20) % 1 - .5, (v - .5) * .9)) * (z > 0))); c = mix(c, tone(k - .04, 'bluepaint'), (z < -.03) * (which == 0) * 1.)
        f = (y * 11 + 2.2 * np.abs(z + .04)) % 1; wi = (which == 4); bandy = np.floor(y * 5.5).astype(int) % 3; wc = np.where((bandy == 0)[:, None], tone(k + .03, 'bluepaint'), np.where((bandy == 1)[:, None], tone(k + .03, 'greenpaint'), tone(k + .05, 'redpaint'))); wc = np.where((y < .20)[:, None], tone(k, 'bluepaint'), wc); ed = np.maximum(near((y * 5.5) % 1 - .04, .06, .02) * (y > .19), near((z * 24) % 1 - .5, .07, .03) * (y < .19)); c = np.where(wi[:, None], np.where((ed > .5)[:, None], gold(t), dark(wc, ed)), c)
        ti = which == 5; c = np.where(ti[:, None], tone(k - .12 * (np.sin(y * 70) > .3), 'bluepaint'), c); c = np.where(((which == 1) | (which == 3))[:, None], gold(t), c); hd = (which == 2) * (y > .505); c = np.where(hd[:, None], tone(k + .05, 'parian'), c); cap_ = hd * ((y > .645 - .5 * np.maximum(z - .08, 0)) | (z < .02)); c = np.where((cap_ > 0)[:, None], tone(k - .02, 'bluepaint'), c)
        e = np.hypot((z - .118) / .026, (y - .612) / .020); tear = hd * (np.abs(z - .100 - .25 * (.60 - y)) < .012) * (y < .60) * (y > .525); c = mix(c, tone(np.full(len(x), .14), 'bluepaint'), np.clip(hd * sst(1.35, 1.2, e) + tear, 0, 1)); c = mix(c, tone(k + .15, 'ochre'), hd * sst(1.0, .86, e)); c = mix(c, tone(np.full(len(x), .10), 'bluepaint'), hd * sst(.55, .45, e)); col = near(y - .490 + .10 * z, .018, .004) * (which != 4) * (which != 5); return np.where((col > .5)[:, None], gold(t), dark(c, col))
    add('bird', bird, (-.24, .12, -.34), (.24, .90, .26), 1300, Wt(Root=1), birdp, h=.0085, res=1.3)
    def crown(P): X = P - A([0, .84, .06]); r = np.hypot(X[:, 0], X[:, 2] * .95); red = smax(r - prof(X[:, 1], [(-.05, .080), (.02, .092), (.12, .118)]), np.maximum(-.06 - X[:, 1], X[:, 1] - .12), .006); back = smax(np.maximum(np.abs(X[:, 0]) - .040, np.abs(X[:, 2] + .100 + .12 * X[:, 1]) - .014), np.maximum(.05 - X[:, 1], X[:, 1] - .30), .006); return np.minimum(red, back)
    add('red', crown, (-.14, .77, -.12), (.14, 1.15, .20), 300, Wt(Root=1), lambda t: (lambda k, g: np.where((g > .5)[:, None], gold(t), dark(tone(k, 'redpaint'), g)))(value(t) + .04, near(t['P'][:, 1] - .80, .014, .003)), h=.0085)
    def white(P): X = P - A([0, .90, .06]); r = np.hypot(X[:, 0], X[:, 2] + .10 * X[:, 1]); return np.minimum((r - prof(X[:, 1], [(0, .088), (.12, .084), (.22, .050), (.27, .034)])) * .85 + 9 * np.maximum(X[:, 1] - .27, 0), ell(X, (0, .300, -.030), (.040, .050, .040))) + 9 * np.maximum(-X[:, 1], 0)
    add('white', white, (-.12, .88, -.10), (.12, 1.27, .17), 340, Wt(Root=1), lambda t: tone(value(t) + .08, 'parian'), h=.0085); return K

def alone(kit, names, S):
    "one lamp from the kerb of a spring, by itself and S times as large"
    first, all_ = springs.site, springs.LAMPS; C = A([0, .11, -springs.LR])
    def one(bones):
        K = first(bones); put = K.add
        def add(name, f, lo, hi, tris, w, paint, h=.0065, low=None, **k):
            if name in names: put(name, lambda P: f(P / S + C) * S, (-.17 * S, max(lo[1] - .11, -.02) * S, -.17 * S), (.17 * S, (hi[1] - .11) * S, .17 * S), tris // 5, w, lambda t: paint({**t, 'P': t['P'] / S + C}), h=tuple(A(h) * S) if np.ndim(h) else h * S, low=low and ((low[0] - C) * S, low[1]), **k)
        K.add = add; return K
    springs.site, springs.LAMPS = one, np.radians([180.]); K = kit(); springs.site, springs.LAMPS = first, all_; return K
def staff(top, paint_, H=2.30):
    K = site([]); add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal(); foot = [(0, .085), (.05, .080), (.08, .048), (.14, .036)]
    def pole(P): r, y = np.hypot(P[:, 0], P[:, 2]), P[:, 1]; return np.minimum(smax(r - prof(y, foot + [(H - .30, .026), (H - .27, .042), (H - .22, .042), (H - .19, .026), (H, .024)]), np.maximum(-.02 - y, y - H), .006), top(P - A([0, H, 0])))
    def polep(t): y = t['P'][:, 1]; k = value(t) + .03; g = np.max([(y < .12) * 1., band(y, H - .285, H - .205), (y > H - .03) * 1.], 0); return np.where((g > .5)[:, None], gold(t), dark(paint_(t, k, y), g))
    add('pole', pole, (-.16, -.02, -.16), (.16, H + .34, .16), 620, Wt(Root=1), polep, h=(.0085, .014, .0085)); return K
def pole():   # a spiral of red and white, and a pine cone such as the staffs of Dionysus carried
    def cone(X): r, y = np.hypot(X[:, 0], X[:, 2]), X[:, 1]; th = np.arctan2(X[:, 0], X[:, 2]); return np.minimum((r - prof(y, [(.0, .02), (.05, .075), (.12, .078), (.22, .035), (.26, .004)]) + .010 * np.abs(np.sin(th * 4 + y * 40)) * np.abs(np.sin(th * 4 - y * 40))) * .8 + 9 * np.maximum(y - .26, 0) + 9 * np.maximum(-y, 0), np.hypot(r - .035, y - .01) - .014)
    return staff(cone, lambda t, k, y: np.where(((y * 3.2 + np.arctan2(t['P'][:, 0], t['P'][:, 2]) / (2 * pi)) % 1 < .5)[:, None], tone(k, 'redpaint'), tone(k + .05, 'parian')))
def mast():   # cedar banded with blue, its tip sheathed in pale gold
    def tip(X): r, y = np.hypot(X[:, 0], X[:, 2]), X[:, 1]; w = np.maximum(np.abs(X[:, 0]), np.abs(X[:, 2])); return np.minimum(smax(w * .97 + y * .24 - .062, -y, .004), smax(w - .070, np.abs(y + .012) - .014, .004))
    return staff(tip, lambda t, k, y: np.where((((y * 1.9) % 1) < .22)[:, None], tone(k, 'bluepaint'), np.where((((y * 1.9) % 1) < .30)[:, None], tone(k + .05, 'ochre'), tone(k - .02, 'redpaint'))))

# ---------------------------------------------------------------- the flags
def flags(folder):
    from PIL import Image
    import scipy.ndimage as ni
    from scenery_bands import ramp_, meander
    h, w = 192, 384; y, x = (np.mgrid[0:h, 0:w] + .5) / h; v = y * 2 - 1; L = w / h
    for name in ('greek', 'desert'):
        greek = name == 'greek'; weave = .5 + .03 * np.sin(x * h * 1.6) * np.sin(y * h * 1.6) + .06 * (ni.gaussian_filter(np.random.default_rng(3).random((h, w)), 9) - .5) * 9; c = ramp_(weave - .02, 'red' if greek else 'lapis'); gold = ramp_(weave + .10, 'gold'); pale = ramp_(weave + .28, 'marble' if greek else 'stone')
        def lay(sd, col, c): m = np.clip(.5 - sd * h / 2, 0, 1)[..., None]; e = np.exp(-(sd * h / 3.2) ** 2)[..., None]; return (c * (1 - .35 * e)) * (1 - m) + col * m
        c = lay(-(np.abs(v) - .70), pale, c)
        if greek: c = lay((meander(x * 3.9, (np.abs(v) - .74) / .22) - .12) * .22, ramp_(weave - .05, 'red'), c)
        else: tri = np.abs(((x * 8) % 1) - .5) * 4 - 1; [c := lay(np.abs(np.abs(v) - k - .035 * tri) * .6 - .016, ramp_(weave, q), c) for k, q in ((.79, 'lapis'), (.90, 'aqua'))]
        c = lay(np.abs(np.abs(v) - .69) - .018, gold, c); u, q = (x - .80) / .52, v / .62
        if greek: c = lay(_attr(q.ravel(), -u.ravel() * .98, np.zeros(h * w, int)).reshape(h, w) * .34 - .012, gold, c)      # the thunderbolt, lying
        else:
            X, Y = (x - .76) / 1.35, v * .5 / 1.35 + .035; eye = np.maximum(np.hypot(X, Y + .09) - .215, np.hypot(X, Y - .125) - .215); ring = np.abs(eye) - .014; iris = np.hypot(X, Y + .0) - .058; brow = np.maximum(np.maximum(np.abs(np.hypot(X, Y - .18) - .345) - .014, np.abs(X) - .21), Y + .05); tear = np.maximum(np.abs(X - .02 - .10 * (Y - .07)) - .016, np.maximum(.07 - Y, Y - .25)); curl = np.minimum(np.abs(np.hypot(X + .165, Y - .150) - .045) - .013, np.hypot((X + .05 + .9 * (Y - .07)) * .72, 0) - .013 + 9 * np.maximum(np.maximum(.07 - Y, Y - .165), 0)); c = lay(eye, pale, c); [c := lay(s, gold, c) for s in (ring, brow, tear, curl)]; c = lay(iris, ramp_(weave - .1, 'lapis'), c)
        cut = (x > L - .34) * (np.abs(v) < (x - (L - .34)) / .34 * (.95 if greek else .55)); a = 1. - cut; a = ni.gaussian_filter(a, .7); rag = x > L - .02 - .03 * np.abs(np.sin(y * 40)); a = a * ~rag; Image.fromarray((np.clip(np.concatenate([c, a[..., None]], -1), 0, 1) * 255 + .5).astype(np.uint8)).save(f'{folder}/flag_{name}.webp', quality=92, exact=True); print(name)
ALL = dict(eagle=eagle, falcon=falcon, bowl=lambda: alone(springs.healing, ('stands', 'bowls'), 1.5), lotus=lambda: alone(springs.sacred, ('stems', 'petals', 'hearts'), 1.6), pole=pole, mast=mast)
if __name__ == '__main__':
    n, T = sys.argv[1], int(os.environ.get('T', 1536))
    if n == 'flags': flags(sys.argv[2])
    else: finish('Rampart', ALL[n], sys.argv[2], T, T // 2, moves='shrine_moves:STILL')
