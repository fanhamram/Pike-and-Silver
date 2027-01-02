"""The boulder the Golem tears out of the ground and bowls at people. Hard grey stone from the bed of the Vltava, rounded by the river and then broken, so that it has both smooth sides and flat ones, with the earth it
lay in still sticking to one side and a seam of his own fire where his fingers went in. About a metre across, its middle at 0: the game rolls it.
python golem_boulder.py out.pkl [final], then python rig.py out.pkl ../models/golem_boulder.glb"""
from golem import *
from masonry import made, plain
MATERIAL['cobble'] = 'cobble'   # the pebbles on his knuckles are polished, a boulder is not
@made('cobble', .96)
def _(s): P = s.P; e, c, d = cells(P, .020); return .10 * (noise(P, 120) - .5) + .16 * (noise(P, 14) - .5) + .07 * (c > .82) + .22 * sst(.25, .8, s.t['cv']), plain(s)
LOOM = nrm(A([-.35, -.80, .30]))   # the side it lay on
def boulder(K):
    r = np.random.default_rng(11); W = K.Wt(Root=1); n = nrm(r.normal(size=(13, 3))); far = r.uniform(.375, .475, 13); seam = curve([nrm(A(q, float)) * .47 for q in ((-.9, .3, .5), (-.3, .55, .75), (.25, .35, .9), (.8, .5, .35), (.9, .1, -.4))], 40)
    def rough(P):
        d = np.linalg.norm(P * [1, 1.06, .96], axis=1) - .485
        for a, b in zip(n, far): d = smax(d, P @ a - b + .010 * (noise(P + b, 9) - .5), .030)
        return d + .022 * (noise(P + 3, 5) - .5) + .010 * (noise(P, 19) - .5)
    def split(P): T, O, _ = along(P + .016 * np.stack([noise(P + i, 15) - .5 for i in (2, 6, 3)], 1) * 2, seam); return sst(1., .1, np.linalg.norm(O, axis=1) / (.040 * (.35 + .65 * np.sin(pi * np.clip(T, 0, 1)))))
    def stone(P): return rough(P) + .045 * split(P)
    def earth(P): e, c, d = cells(P, .11); return smax(rough(P) - .030 - .030 * (c - .4) * sst(.0, .2, e) - .03 * (noise(P + 5, 8) - .5), .17 - P @ LOOM + .12 * (noise(P + 1, 7) - .5), .03)
    def p_stone(t):
        P = t['P']; k = K.value(t); k = .36 + 1.05 * (k - .47); e, c_, _ = cells(P + .03 * np.stack([noise(P + i, 11) - .5 for i in (2, 6, 3)], 1), .24); g = split(P)
        bed = noise(P @ A([[.9, .3, .1], [-.25, .85, .45], [.1, -.42, .88]]) * [1., 6.5, 1.], 3.2) - .5; vein = sst(.020, .004, np.abs(noise(P @ A([[.7, .1, .7], [.1, 1, 0], [-.7, 0, .7]]) * [1, 2.6, 1] + 9, 2.3) - .5))
        c = tone(k + .16 * bed + .09 * (noise(P, 6) - .5) + .07 * (c_ - .5), 'cobble') * mix(np.ones_like(P), A([1.06, .96, .84]), sst(.35, .65, noise(P + 4, 4))); c = mix(c, tone(k + .22, 'cobble'), .65 * sst(.25, .8, t['cv']))
        c = mix(c, tone(k + .24, 'cobble'), .55 * vein); c = mix(c, tone(k - .24, 'cobble'), .85 * sst(.030, .004, e) * sst(.35, .55, noise(P + 8, 7))); c = mix(c, tone(k - .16, 'cobble'), .6 * sst(.66, .74, noise(P + 2, 34)))
        c = mix(c, tone(k - .02, 'loam'), .75 * sst(-.02, .16, P @ LOOM + .14 * (noise(P + 1, 9) - .5)))
        return mix(c, tone(.12 + .80 * sst(.35, 1., g), 'kiln'), sst(.30, .52, g))
    def p_earth(t): P = t['P']; k = K.value(t); return mix(tone(.40 + 1.1 * (k - .47) + .12 * (noise(P, 21) - .5), 'mud'), tone(k + .04, 'loam'), sst(.42, .60, noise(P + 2, 11)))
    K.add('stone', stone, (-.56, -.56, -.56), (.56, .56, .56), 1500, W, p_stone, h=.009); K.add('earth', earth, (-.60, -.60, -.60), (.60, .60, .60), 700, W, p_earth, h=.010)
def build(): K = kit(dict(S, tris=1.), lambda J, HC: []); K.skip = (); boulder(K); return K
STILL = {}
if __name__ == '__main__': finish('Golem_boulder', build, sys.argv[1], *((1024, 512) if 'final' in sys.argv else (768, 512)), moves='golem_boulder:STILL')
