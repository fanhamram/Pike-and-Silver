"""What the Golem bowls at people when he is a tiled stove: the great glazed ball from the top of one, ribbed like the domes on his shoulders, with a belt of cut diamonds and the fire still in it. As large as his boulder, see golem_boulder.py."""
from golem_stove import *
import golem
SIZE = (1024, 512)
def build():
    K = kit(dict(golem.S, tris=1.), lambda J, HC: []); K.skip = (); K.kept = set(); W = K.Wt(Root=1); N, M = 16, 11; R = .470
    def at(P): x, y, z = P.T; ro = np.hypot(x, z); ph = np.arctan2(x, z); w = 2 * pi * R / M; i = np.floor(ph / (2 * pi) * M + .5); a = (ph / (2 * pi) * M - i) * w; return y, ro, ph, a, w, i.astype(int)
    def ball(P):
        y, ro, ph, a, w, i = at(P); r = np.sqrt((P * P).sum(1)); belt = sst(.118, .106, np.abs(y)); rib = np.abs(np.cos(ph * N / 2)) ** .6 * sst(.05, .14, ro); d = r - R + .010 - .016 * rib * (1 - belt); h, *_ = tile(a, np.clip(y, -.1, .1), w, .200, np.full(len(y), GEM)); d = d - belt * (.006 + h); d = smin(d, np.hypot(np.maximum(np.abs(np.abs(y) - .120) - .006, 0), np.maximum(ro - .470, 0)) - .012, .006)
        for s in (1, -1): d = np.minimum(d, np.linalg.norm(P - A([0, .462 * s, 0]), axis=1) - .050); d = np.minimum(d, np.hypot(np.maximum(np.abs(y - .440 * s) - .008, 0), np.maximum(ro - .085, 0)) - .012)
        return d * .88
    def ballp(t):
        P = t['P']; y, ro, ph, a, w, i = at(P); k = .46 + 1.05 * (K.value(t) - .47); run = noise(P, 9) - .5; rib = np.abs(np.cos(ph * N / 2)); belt = np.abs(y) < .109; h, jo, ri, pc = tile(a, np.clip(y, -.1, .1), w, .200, np.full(len(y), GEM)); c = mix(tone(k + .02 + .1 * run, 'stove green'), tone(k - .14, 'stove green'), sst(.35, 0., rib) * (ro > .1))
        c = np.where(belt[:, None], np.where((i % 2 == 0)[:, None], tone(k + .05, 'stove cream'), tone(k + .02 + .06 * run, 'stove green')), c); c = mix(c, tone(k + .04, 'stove honey'), belt * ri); hot = np.maximum(belt * jo, sst(.16, .05, rib) * (ro > .16) * sst(.42, .58, noise(P + 3, 4.5)) * ~belt); c = mix(c, tone(.28 + .55 * hot, 'kiln'), sst(.3, .6, hot)); glow(c, sst(.3, .6, hot))
        return mix(c, tone(k + .03, 'stove honey'), np.maximum((np.abs(np.abs(y) - .120) < .0135) * (ro > .44), (np.abs(y) > .428) * (ro < .105)) * 1.)
    K.add('stove_ball', ball, (-.56, -.56, -.56), (.56, .56, .56), 2100, W, ballp, h=.0085); return K
