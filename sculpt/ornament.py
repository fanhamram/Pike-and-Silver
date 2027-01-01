"""Ottoman ornament, drawn once and then used both as relief and as paint: a running vine with split leaves, a corner piece, an ogee medallion and a
four-lobed plate. The shapes follow 16th and 17th century work on leather, silk and arms: split leaves (rumi), ogee arches, rosettes, and the three
balls and two stripes (cintamani) of court kaftans. Each pattern tells how far a place is from its lines."""
import numpy as np, scipy.ndimage as ni
from PIL import Image, ImageDraw
A = np.array; pi = np.pi; N = 640

class Pattern:
    "draw(pen) fills a square from 0 to 1. wrap: it repeats along u"
    def __init__(s, draw, wrap=False):
        im = Image.new('L', (N * 2, N * 2)); pen = Pen(ImageDraw.Draw(im), N * 2, wrap); draw(pen); on = A(im.resize((N, N), Image.LANCZOS)) > 127
        if wrap: on = np.tile(on, (1, 3))
        d = (ni.distance_transform_edt(~on) - ni.distance_transform_edt(on)) / N; s.d = ni.gaussian_filter(d[:, N:2 * N] if wrap else d, .8); s.wrap = wrap
    def __call__(s, u, v):
        "how far outside the drawn lines u, v is, in shares of the square; less than 0 on them"
        u = np.asarray(u, float); v = np.asarray(v, float); far = 0 if s.wrap else np.hypot(u - np.clip(u, 0, 1), v - np.clip(v, 0, 1)); far = np.maximum(far, np.abs(v - np.clip(v, 0, 1)))
        x = (u % 1) * N - .5 if s.wrap else np.clip(u, 0, 1) * (N - 1); return ni.map_coordinates(s.d, [np.clip(v, 0, 1) * (N - 1), x], order=1, mode='grid-wrap' if s.wrap else 'nearest') + far

class Pen:
    def __init__(s, d, n, wrap): s.d, s.n, s.wrap = d, n, wrap
    def line(s, pts, w0, w1=None, on=255):
        "a stroke that swells or thins"
        p = A(pts, float); w = np.interp(np.linspace(0, 1, len(p)), *zip(*w0)) if isinstance(w0, list) else np.linspace(w0, w0 if w1 is None else w1, len(p))
        for o in ((-1, 0, 1) if s.wrap else (0,)):
            for (x, y), r in zip(p, w / 2): s.d.ellipse([(x + o - r) * s.n, (y - r) * s.n, (x + o + r) * s.n, (y + r) * s.n], fill=on)
    def fill(s, pts, on=255):
        for o in ((-1, 0, 1) if s.wrap else (0,)): s.d.polygon([((x + o) * s.n, y * s.n) for x, y in pts], fill=on)
    def dot(s, x, y, r, on=255): s.line([(x, y)], r * 2, on=on)
    def leaf(s, x, y, a, L, w, bend=.5, cut=True):
        "a split leaf: fat at the stem, its tip curled over"
        t = np.linspace(0, 1, 60); an = a + bend * t ** 1.5 * 2; c = np.stack([x + np.cumsum(np.cos(an)) * L / 60, y + np.cumsum(np.sin(an)) * L / 60], 1); s.line(c, [(0, w * .35), (.25, w), (.6, w * .62), (1, w * .10)])
        if cut: s.line(c[6:34], w * .10, w * .22, on=0)

def spiral(x, y, r, a, turns, n=160, end=.12):
    "from its rim at angle a inward"
    t = np.linspace(0, 1, n); R = r * (1 - (1 - end) * t); th = a + turns * 2 * pi * t; return np.stack([x + R * np.cos(th), y + R * np.sin(th)], 1)
def bez(*p, n=90):
    p = A(p, float); t = np.linspace(0, 1, n)[:, None]; q = [np.repeat(a[None], n, 0) for a in p]
    while len(q) > 1: q = [a * (1 - t) + b * t for a, b in zip(q, q[1:])]
    return q[0]

def _vine(d):
    u = np.linspace(0, 1, 400); w = .045; d.line(np.stack([u, .5 + .30 * np.sin(2 * pi * u)], 1), w)
    for x, s in ((.25, 1), (.75, -1)):   # a spiral in each bend, ending in a flower, and leaves off its back
        c = (x, .5 - .02 * s); d.line(spiral(*c, .225, (-.15 if s > 0 else .15) * pi + (0 if s > 0 else 0), 1.15 * s, end=.25), w, w * .8); d.dot(*c, .062)
        for k in range(5): a = k * 2 * pi / 5 + .3; d.dot(c[0] + .072 * np.cos(a), c[1] + .072 * np.sin(a), .030)
        d.leaf(x - .17, .5 + .24 * s, (.35 if s > 0 else -.35) * pi, .22, .085, .55 * -s); d.leaf(x + .20, .5 + .17 * s, (.10 if s > 0 else -.10) * pi, .20, .075, .7 * s); d.leaf(x + .02, .5 - .22 * s, (-.05 if s > 0 else .05) * pi, .22, .080, .5 * s)
VINE = Pattern(_vine, True)

def _corner(d):   # the corner is at 0, 0
    w = .020
    for k in (0, 1):
        f = (lambda p: p) if not k else (lambda p: A(p)[:, ::-1]); edge = bez((.0, .96), (.10, .90), (.13, .80), (.11, .70)), bez((.11, .70), (.24, .72), (.33, .64), (.30, .52)), bez((.30, .52), (.38, .54), (.46, .52), (.47, .47))
        for e in edge: d.line(f(e), w * 1.3)
        d.line(f(bez((.05, .05), (.06, .28), (.20, .36), (.19, .50))), w * 1.2, w); d.line(f(spiral(.125, .50, .065, 0, -1.4)), w, w * .7); d.line(f(bez((.08, .26), (.02, .34), (.05, .52), (.045, .66))), w, w * .6)
        p = f([(.16, .34)])[0]; d.leaf(*p, (.10 if k else .40) * pi, .17, .055, -.5 if k else .5); p = f([(.06, .58)])[0]; d.leaf(*p, (-.02 if k else .52) * pi, .20, .050, .25 if k else -.25); p = f([(.20, .47)])[0]; d.leaf(*p, (.42 if k else .08) * pi, .13, .046, .35 if k else -.35)
    d.fill([(0, 0), (.13, 0), (.10, .10), (0, .13)]); d.line(bez((.08, .08), (.22, .22), (.34, .34)), w * 1.4)
    for r, a in ((.15, .25), (.13, .02), (.13, .48)): d.leaf(.27, .27, a * pi, r, .060, 0, a == .25)
    d.dot(.27, .27, .040); d.dot(.27, .27, .016, 0)
CORNER = Pattern(_corner)

def ogee(w, h, n=60, lobes=True):
    "one quarter of a pointed, lobed outline round the middle; mirrored into all four"
    q = np.concatenate([bez((0, h), (.03 * w, h * .84), (.16 * w, h * .78), (.28 * w, h * .70), n=n), bez((.28 * w, h * .70), (.40 * w, h * .74), (.60 * w, h * .62), (.60 * w, h * .46), n=n), bez((.60 * w, h * .46), (.80 * w, h * .46), (.86 * w, h * .18), (w, 0), n=n)] if lobes else [bez((0, h), (.10 * w, h * .70), (.95 * w, h * .55), (w, 0), n=n)]); m = q[::-1]; return .5 + np.concatenate([q, m * [1, -1], q * [-1, -1], m * [-1, 1]])
def _plate(d):   # a four-lobed plate for a brooch or a buckle: border, petals, and a seat for a stone in the middle
    d.fill(ogee(.47, .49)); d.fill(ogee(.415, .435), 0); d.fill(ogee(.385, .405)); d.fill(ogee(.33, .345), 0)
    for k in range(4):
        a = k * pi / 2; c, s = np.cos(a), np.sin(a); R = lambda p: .5 + A(p) @ A([[c, s], [-s, c]]); d.fill(R(np.concatenate([bez((.08, 0), (.10, .10), (.20, .12), (.30, 0)), bez((.30, 0), (.20, -.12), (.10, -.10), (.08, 0))]))); d.fill(R(np.concatenate([bez((.12, 0), (.14, .05), (.20, .06), (.25, 0)), bez((.25, 0), (.20, -.06), (.14, -.05), (.12, 0))])), 0); d.dot(*R([(.185, 0)])[0], .018)
        q = R([(.13, .13), (.20, .20)]); d.line(bez(q[0], q[1]), .030, .012); e = R([(.17, .17)])[0]; d.dot(*e, .028)
    d.dot(.5, .5, .115); d.dot(.5, .5, .085, 0)
PLATE = Pattern(_plate)
def _medal(d):   # an ogee with a tulip and a pair of saz leaves, for cloth
    d.fill(ogee(.34, .48, lobes=False)); d.fill(ogee(.295, .43, lobes=False), 0)
    for x in (1, -1):
        d.line(.5 + bez((0, .34), (.02 * x, .18), (.10 * x, .12), (.15 * x, .0)) * [1, 1], .018, .014); d.leaf(.5 + .03 * x, .5 + .20, (-.5 + .17 * x) * pi, .22, .060, .35 * x); d.leaf(.5 + .10 * x, .5 + .02, (-.5 + .02 * x) * pi, .20, .050, -.3 * x)
        d.fill(.5 + np.concatenate([bez((0, .02), (.10 * x, .0), (.12 * x, -.14), (.055 * x, -.27)), bez((.055 * x, -.27), (.045 * x, -.18), (.02 * x, -.12), (0, -.08))]))
    d.fill(.5 + np.concatenate([bez((0, -.30), (.05, -.20), (.04, -.10), (0, -.02)), bez((0, -.02), (-.04, -.10), (-.05, -.20), (0, -.30))])); d.line([(.5, .84), (.5, .52)], .018)
MEDAL = Pattern(_medal)
def _balls(d):   # cintamani: three balls over two waving stripes
    for x, y in ((.25, .32), (.13, .14), (.37, .14), (.75, .82), (.63, .64), (.87, .64)):
        d.dot(x, y, .085); d.dot(x + .012, y + .022, .050, 0); d.dot(x + .016, y + .034, .026)
    for x, y in ((.75, .18), (.25, .68)):
        for o in (0, .10): u = np.linspace(-.17, .17, 90); d.line(np.stack([x + u, y + o + .030 * np.sin(u * 26)], 1), [(0, .008), (.5, .050), (1, .008)])
BALLS = Pattern(_balls, True)
if __name__ == '__main__':
    import sys; v, u = np.mgrid[0:1:400j, 0:1:400j]; Image.fromarray(np.hstack([np.uint8(255 * (p(u.ravel(), v.ravel()).reshape(u.shape) > 0)) for p in (VINE, CORNER, PLATE, MEDAL, BALLS)])).save(sys.argv[1])
