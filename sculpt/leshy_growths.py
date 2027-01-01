"""What grows where Leshy casts: a clump of grasping roots and a cluster of mushrooms, each a small textured piece that stands still.
python leshy_growths.py roots|shrooms out.pkl, then python rig.py out.pkl ../models/leshy_roots.glb"""
from leshy import *
S0 = dict(S, tris=1.)
def piece(what):
    def build():
        K = kit(S0, lambda J, HC: []); add, value = K.add, K.value; W = K.Wt(Root=1)
        if what == 'roots':   # five roots that lean in and hook over at the top, as fingers would
            rg = np.random.default_rng(4); L = []
            for i in range(5):
                a = i * 2 * pi / 5 + rg.uniform(-.25, .25); R = rg.uniform(.34, .42); h = rg.uniform(.50, .80); e = A([np.sin(a), 0, np.cos(a)]); n = np.cross(e, [0, 1., 0]) * (-1) ** i
                L.append((curve([e * (R + .16) + [0, -.08, 0], e * (R + .05) + [0, .06, 0] + n * .03, e * R * 1.02 + [0, h * .55, 0] - n * .03, e * R * .62 + [0, h, 0] + n * .02, e * R * .20 + [0, h * .90, 0] + n * .05, e * R * .12 + [0, h * .72, 0] + n * .03], 15), rg.uniform(.050, .066)))
                b = e * R + [0, h * .50, 0]; L.append((curve([b, b + n * .09 + e * .03 + [0, .09, 0], b + n * .13 + [0, .20, 0] - e * .05], 6), .024))
            def f(P):
                d = np.full(len(P), 9.)
                for c, w in L: T, O, D = along(P, c); d = blend(.02, d, np.sqrt((O * O).sum(1)) - prof(T, [(0, w), (.4, w * .85), (.8, w * .45), (1, .004)]) * (1 + .16 * np.sin(np.arctan2(O[:, 0], O[:, 2]) * 3 + T * 14)))
                return d
            def paint(t): k = value(t) + .22 - .10 * sst(.25, .0, t['P'][:, 1]); c = tone(k, 'bark'); m = sst(.50, .60, noise(t['P'] + 2, 13)) * sst(-.2, .5, t['N'][:, 1]); c = mix(c, tone(k, 'lichen'), .8 * m); return mix(c, tone(k + .05, 'spirit'), .5 * sst(.56, .62, noise(t['P'] + 5, 24)) * sst(.55, .2, t['ao']))
            add('roots', f, (-.66, -.10, -.66), (.66, .90, .66), 1100, W, paint, h=.0095)
        else:
            growing(K)('shrooms', [((0, -.02, 0), (.10, 1., .08), .34, .25, .16), ((.20, -.02, .10), (.45, 1., .25), .20, .150, .10), ((-.19, -.02, .07), (-.40, 1., .20), .25, .165, .11), ((.05, -.02, -.20), (.10, 1., -.50), .16, .120, .08), ((-.10, -.02, .22), (-.2, 1., .55), .10, .085, .06), ((.26, -.02, -.10), (.6, 1., -.2), .09, .080, .055)], 1300, W, h=.0085)
        return K
    return build
if __name__ == '__main__': finish(sys.argv[1].capitalize(), piece(sys.argv[1]), sys.argv[2], 1024, 512, moves='leshy_moves:STILL')
