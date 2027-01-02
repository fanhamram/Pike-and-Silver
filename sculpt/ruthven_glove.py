"""The glove Ruthven throws at people. Whoever a glove was thrown at had to fight or be called a coward.
python ruthven_glove.py out.pkl [final], then python rig.py out.pkl ../models/ruthven_glove.glb
A gentleman's glove of about 1620: pale kid, and a deep cuff of ivory silk worked all over in gold and red, with a fringe of gold at the edge. Gloves that gallants wore cost more than the coat of the man who made them.
Empty, its fingers loose and bent, as it is in the air. It lies along Z, the fingers ahead. It is small in the game, so the cuff is wide and the fingers are fat."""
from common import *
S = dict(hand=1., head=1., leg=1., wide=1., tris=1.)
RAMPS['kid'] = ['3c2c2c', '7a6050', 'b09474', 'd6bf98', 'eedfc0', 'fbf3de', 'ffffff']; RAMPS['ivory'] = ['4c3c48', '8c7668', 'bea98c', 'e0cfae', 'f3e8cf', 'fdf7e8', 'ffffff']; RAMPS['gilt'] = ['1c0c14', '4a2818', '8a5a22', 'c08a34', 'e6bc5c', 'fae6a0', 'fffbe0']; RAMPS['blood'] = ['1c0412', '48081e', '82102a', 'b41e32', 'd8443e', 'f08a68', 'ffd4b0']
from surface import MATERIAL; MATERIAL.update(kid='hide', ivory='damask', gilt='gold', blood='damask')
def build():
    K = kit(S, lambda J, HC: []); add, value = K.add, K.value; W = K.Wt(Root=1)
    FN = []
    for x, l, b, sp in ((-.118, .80, .9, -.30), (-.040, .98, .5, -.08), (.040, 1.0, .75, .07), (.116, .88, .35, .26)):
        p = A([x, 0, .17]); pts = [p]; an = 0.
        for s, u in ((.125, .25), (.100, .75), (.085, .80)): an += u * b; p = p + A([sp * np.cos(an), -np.sin(an), np.cos(an)]) * s * l; pts.append(p)
        FN.append(pts)
    TH = [A([.115, -.02, -.07]), A([.195, -.045, .02]), A([.225, -.085, .115]), A([.205, -.130, .180])]
    def hand(P):
        d = blend(.05, rbox(P, (0, 0, .045), (.145, .050, .130), .045), ell(P, (0, 0, -.10), (.110, .066, .09)))
        for f in FN:
            for i, (a, b) in enumerate(zip(f, f[1:])): d = smin(d, cap(P, a, b, .044 - .003 * i, .041 - .003 * i), .014)
            d = smax(d, -ell(P, f[1] + [0, .046, 0], (.030, .007, .010)), .006)
        for a, b in zip(TH, TH[1:]): d = smin(d, cap(P, a, b, .046, .040), .02)
        for x in (-.05, 0, .05): d = smin(d, cap(P, (x * .9, .050, -.06), (x * 1.5, .046, .13), .0075, .006), .006)   # three raised seams on the back
        return d + .004 * np.sin(P[:, 2] * 60 + 2 * np.sin(P[:, 0] * 20)) * sst(.05, -.1, P[:, 2])
    def handp(t): P = t['P']; k = value(t) + .05; c = tone(k, 'kid'); s = np.exp(-((np.abs(P[:, 0] / np.where(P[:, 2] > .03, 1.3, 1.) ) - .05) / .006) ** 2) * (P[:, 1] > .02) * (P[:, 2] < .16); return mix(c, tone(k + .1, 'gilt'), .8 * s)
    add('hand', hand, (-.28, -.34, -.22), (.30, .10, .56), 760, W, handp, h=.0100)
    def cu(P): z = -P[:, 2]; v = (z - .13) / .30; a = np.arctan2(P[:, 0], P[:, 1]); R = prof(v, [(-.2, .096), (0, .101), (.3, .138), (.7, .190), (1, .225), (1.2, .245)]); r = np.hypot(P[:, 0] / 1.15, P[:, 1] / prof(v, [(0, .70), (.5, .80)])); return v, a, R + .010 * np.sin(a * 5 + 1) * np.clip(v, 0, 1.3), r
    def cuff(P): v, a, R, r = cu(P); return smax(np.abs(r - R) * .8 - .0125, np.maximum(-.05 - v, v - 1.) * .30, .008)
    def cuffp(t):
        P = t['P']; v, a, R, r = cu(P); k = value(t) + .06; c = tone(k, 'ivory'); g = tone(k + .10 + .1 * np.sin(a * 160), 'gilt'); u = a * 6 / (2 * pi); w = (u % 1) - .5; q = np.hypot(w * 1.5, (v - .48) * .9); ros = sst(.20, .18, q) * sst(.10, .12, q); c = mix(c, tone(k, 'blood'), sst(.11, .09, q)); vine = sst(.045, .025, np.abs(v - .48 - .22 * np.sin(u * 2 * pi))) ; c = mix(c, g, np.maximum.reduce([ros, .9 * vine, sst(.05, .04, np.abs(v - .05)), sst(.035, .025, np.abs(v - .84))])); return np.where((r < R)[:, None], tone(k - .05, 'blood'), c)
    add('cuff', cuff, (-.34, -.26, -.46), (.34, .26, -.08), 620, W, cuffp, h=.0100)
    def fringe(P): v, a, R, r = cu(P); s = np.abs(np.sin(a * 17)); return smax(np.abs(r - R - .004) * .8 - .0100 - .004 * s, np.maximum(.95 - v, v - 1.10 - .09 * s) * .30, .008)
    add('fringe', fringe, (-.36, -.28, -.52), (.36, .28, -.38), 520, W, lambda t: tone(value(t) + .05 + .14 * np.abs(np.sin(np.arctan2(t['P'][:, 0], t['P'][:, 1]) * 17)), 'gilt'), h=.0100)
    return K
STILL = {}
if __name__ == '__main__': finish('Glove', build, sys.argv[1], *((512, 512) if sys.argv[2:] == ['final'] else (512, 256)), moves='ruthven_glove:STILL')
