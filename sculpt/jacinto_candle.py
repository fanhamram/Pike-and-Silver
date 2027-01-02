"""One of the candles that stand round Jacinto's Interdict. When the Church put someone under its ban, twelve priests stood in a ring with lit candles, and dashed them out at the end of it: bell, book and candle.
python jacinto_candle.py out.pkl [final], then python rig.py out.pkl ../models/jacinto_candle.glb
A pricket of black wrought iron, as stood in every church: three feet that curl up at the toe, a twisted stem, a pan to catch the wax, and a thick candle of yellow beeswax that has burned for a while and run down one side.
The game draws the flame, at the top of the wick, and puts it out. It is seen from above and is small, so the pan is wide and the drips are fat."""
from common import *
S = dict(hand=1., head=1., leg=1., wide=1., tris=1.)
RAMPS['pricket'] = ['08080e', '171922', '2c303c', '4a505e', '747c8a', 'a8b0ba', 'e2e8ee']; RAMPS['beeswax'] = ['4a2418', '84502a', 'bd8844', 'e2b96c', 'f4dc9c', 'fdf0c8', 'fffdf0']
from surface import MATERIAL; MATERIAL.update(pricket='steel', beeswax='none')
PAN, TIP = .40, 1.00            # how high the pan is, and the top of the wax
def build():
    K = kit(S, lambda J, HC: []); add, value, metal = K.add, K.value, K.metal; W = K.Wt(Root=1)
    FEET = []
    for i in range(3):
        a = i * 2 * pi / 3 + .5; d = A([np.cos(a), 0, np.sin(a)]); FEET.append(curve([A([0, .205, 0]), d * .10 + [0, .175, 0], d * .205 + [0, .055, 0], d * .285 + [0, .018, 0], d * .325 + [0, .052, 0], d * .305 + [0, .080, 0]], 15))
    def iron(P):
        d = np.full(len(P), 9.)
        for c in FEET:
            for i in range(len(c) - 1): d = smin(d, cap(P, c[i], c[i + 1], .026 - .0006 * i, .026 - .0006 * (i + 1)), .012)
        r = np.hypot(P[:, 0], P[:, 2]); y = P[:, 1]; a = np.arctan2(P[:, 2], P[:, 0]); stem = smax(r - .030 - .007 * np.cos(4 * a + y * 46), np.maximum(.16 - y, y - PAN), .008); knob = ell(P, (0, .285, 0), (.058, .034, .058)); d = smin(smin(d, stem, .018), knob, .014)
        rim = .215; dish = smax(np.abs(y - PAN - .20 * r * r - .030 * sst(.16, rim, r)) - .013, r - rim - .008 * np.cos(8 * a), .008); return smin(d, dish, .02)
    add('pricket', iron, (-.36, -.02, -.36), (.36, PAN + .09, .36), 900, W, lambda t: dark(metal('pricket', k0=.10)(t), sst(.06, .0, t['P'][:, 1]), .25), h=.0095)
    r_ = np.random.default_rng(4); DR = [(a, R, y) for a, R, y in zip([.3, .9, 1.5, 2.7, 3.5, 4.6, 5.5], [.040, .030, .034, .024, .032, .028, .026], [.46, .62, .50, .74, .56, .66, .78])]
    def wax(P):
        x, y, z = P.T; r = np.hypot(x, z); body = smax(r - .108 - .006 * noise(P, 7) - .020 * sst(PAN + .10, PAN, y), np.maximum(PAN - y, y - TIP + .035 * (x + .1) * 4 * .25 - .018), .020); d = smax(body, -ell(P, (.012, TIP + .030, 0), (.072, .050, .072)), .018)   # hollowed by the flame
        for a, R, y0 in DR: q = A([np.cos(a), 0, np.sin(a)]) * .108; d = smin(d, cap(P, q + [0, y0, 0], q * .96 + [0, TIP - .03, 0], R, R * .62), .016)
        pool = ell(P, (.05, PAN + .030, .05), (.155, .026, .140)); return smin(d, pool, .03)
    def waxp(t):
        P = t['P']; up = sst(PAN, TIP, P[:, 1]); k = value(t) + .06 + .16 * up; c = tone(k, 'beeswax'); return mix(c, A([1., .80, .46]) * np.ones_like(c), .55 * sst(TIP - .16, TIP, P[:, 1]))   # lit from inside near the flame
    add('wax', wax, (-.20, PAN - .01, -.20), (.24, TIP + .05, .24), 620, W, waxp, h=.0085)
    add('wick', lambda P: cap(P, (.010, TIP - .03, 0), (.022, TIP + .055, .004), .0125, .0095), (-.02, TIP - .05, -.03), (.06, TIP + .08, .03), 40, W, lambda t: np.ones_like(t['P']) * A([.07, .05, .06]), h=.005)
    return K
STILL = {}
if __name__ == '__main__': finish('Candle', build, sys.argv[1], *((512, 512) if sys.argv[2:] == ['final'] else (512, 256)), moves='jacinto_candle:STILL')
