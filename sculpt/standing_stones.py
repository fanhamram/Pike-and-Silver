"""The stones of the two rings in the river, which carry heroes across the map at night. Three of them: two tall ones that stand in pairs as gates, and a low broad one.
python standing_stones.py 0|1|2 out.pkl, then python rig.py out.pkl ../scenery/menhir_0.glb

The oldest stone ring known to follow the sky stands in the Egyptian desert, at Nabta Playa: small, with taller slabs set in pairs as gates toward the north and the midsummer sunrise.
What is carved on these is older than any of the gods of this war, and is found on such stones from Galicia to the Orkneys: spirals, and cups with rings round them. The marks are what lights up at night."""
from common import *
from common import RAMPS
from surface import MATERIAL
import masonry as M
from masonry import shade, grown
S = dict(hand=1., head=1., leg=1., wide=1., tris=1.)
RAMPS['menhir'] = ['2a2432', '4c4450', '726870', '988c8c', 'beb2a8', 'ded4c4', 'f6f0e2']; RAMPS['moon'] = ['3a2c78', '5c48b0', '8a72e0', 'b4a0fa', 'd4c8ff', 'ece6ff', 'ffffff']; MATERIAL.update(menhir='limestone', moon='none')
def coil(x, y, R, b, turn=0.):
    "how far from the line of a spiral"
    r = np.hypot(x, y); th = np.arctan2(y, x) + turn; u = (r / b - th / 2 / pi) % 1; return np.where(r < R, np.abs(u - .5) * b, (r - R) + .02)
def rings_(x, y, n, b): r = np.hypot(x, y); return np.where(r < (n + .25) * b, np.minimum(np.abs((r / b) % 1 - .5) * b * 1., 9.), r) * (r > b * .5) + (r <= b * .5) * np.maximum(r - b * .30, 0)
WHICH = dict(zip('012', [
    dict(half=(.40, 1.16, .235), seed=3, lean=(.03, .05), marks=lambda x, y: np.min([coil(x + .015, y - .46, .235, .078), coil(x - .03, y + .10, .165, .070, 2.), np.abs(y + .42 - .045 * np.abs(((x / .11) % 2) - 1)) + 9 * (np.abs(x) > .24), np.abs(y + .53 - .045 * np.abs(((x / .11) % 2) - 1)) + 9 * (np.abs(x) > .24)], 0)),
    dict(half=(.36, 1.24, .25), seed=12, lean=(-.04, .02), marks=lambda x, y: np.min([rings_(x, y - .58, 3, .068), rings_(x + .08, y - .10, 2, .066), rings_(x - .10, y + .22, 2, .060), np.hypot((x - .01) , np.maximum(np.abs(y - .335) - .06, 0))], 0)),
    dict(half=(.52, .80, .25), seed=20, lean=(.02, -.04), marks=lambda x, y: np.min([coil(x + .20, y - .18, .175, .070), coil(-(x - .20), y - .18, .175, .070), rings_(x, y + .20, 2, .066)], 0))]))
def stone(i):
    w = WHICH[i]; hx, hy, hz = w['half']; g = np.random.default_rng(w['seed']); N = []
    for k in range(20):   # split from the rock: a few flat sides
        a = k * 2.399 + g.uniform(-.3, .3); up = g.uniform(-.25, .55) if k < 13 else g.uniform(.5, 1.2); n = nrm(A([np.cos(a), up, np.sin(a) * 1.25])); N.append((n, np.sqrt(((n * [hx, hy, hz]) ** 2).sum()) * g.uniform(.80, .98)))
    N += [(nrm(A([.03, .06, 1.])), hz * .86), (nrm(A([-.04, .08, -1.])), hz * .84)]
    def lean(P): Q = P - [0, hy * .92, 0]; Q = Q.copy(); Q[:, 0] -= w['lean'][0] * P[:, 1]; Q[:, 2] -= w['lean'][1] * P[:, 1]; return Q
    def mark(Q): s = np.where(Q[:, 2] > 0, 1., -1.); d = w['marks'](Q[:, 0] * s, Q[:, 1]); e = np.abs(Q[:, 0]) / hx; return d + .05 * sst(.72, .84, e) + 9 * (np.abs(Q[:, 2]) < hz * .45)
    def f(P):
        Q = lean(P); d = np.full(len(P), -9.)
        for n, r in N: d = smax(d, Q @ n - r, .035)
        d = np.maximum(d, -P[:, 1] - .15); d = d - .050 * (noise(P + 2, 4.5) - .5) - .016 * (noise(P, 17) - .5) - .010 * np.sin(P[:, 1] * 21 + 5 * noise(P, 3)) * sst(.4, .7, noise(P + 7, 5)); return d + .017 * sst(.022, .010, mark(Q))
    def paint(t):
        P = t['P']; Q = lean(P); m = mark(Q); k = M.light(t) + .02 + .16 * (noise(P + 5, 5) - .5); c = tone(k, 'menhir'); wet = sst(.34, .16, P[:, 1] + .10 * (noise(P, 8) - .5)); c = shade(c, .42 * wet); c = grown(t, c, k, P[:, 1], 1.5, .85); L = sst(.60, .67, .7 * noise(P + 11, 15) + .3 * noise(P, 50)) * sst(.3, .6, P[:, 1]); c = mix(c, tone(k + .10, 'ochre'), .45 * L)
        on = sst(.024, .012, m); c = mix(c, tone(k + .22, 'moon'), on * .80); glow(c, on); return c
    def build():
        K = kit(S, lambda J, HC: []); K.add('stone', f, (-hx - .16, -.16, -hz - .20), (hx + .16, 2 * hy + .1, hz + .20), 1500, K.Wt(Root=1), paint, h=.0125, res=1.); return K
    return build
if __name__ == '__main__': finish('Stone', stone(sys.argv[1]), sys.argv[2], 1024, 512, moves='leshy_moves:STILL')
