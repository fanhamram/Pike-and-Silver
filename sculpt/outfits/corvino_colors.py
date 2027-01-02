"""Corvino in the full dress of the papal guard, in the colours of the first picture of him: crimson sleeves, breeches striped in gold and orange, violet stockings, and an armor with gold lines.
The guards of Julius II wore the colours of his family, blue and gold; the Medici popes added red. An ostrich plume in each of his colours stands on the helmet, as it does on theirs at Easter."""
from outfit import *
RAMPS.update({'papal red': ['30040e', '6c0a18', 'aa1420', 'dc2c28', 'f6523c', 'ff9478', 'ffdccc'], 'papal gold': ['54280a', '9a5a10', 'd8941c', 'f8c434', 'ffe066', 'fff2b0', 'fffdee'], 'papal orange': ['6a1c06', 'a83a0a', 'e06414', 'fa8c28', 'ffb254', 'ffd896', 'fff4dc'], 'papal violet': ['1a0836', '36126a', '5a24a4', '7e42d4', 'a470f0', 'cca8fa', 'f0e4ff'], 'kid white': ['5a4c58', '8e8088', 'c0b4b2', 'e2dad2', 'f6f0e8', 'ffffff', 'ffffff']})
MATERIAL.update({'papal red': 'damask', 'papal gold': 'damask', 'papal orange': 'damask', 'papal violet': 'wool', 'kid white': 'hide'})

def build():
    K = dress('corvino', ['rose?']); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py
    gold = dict(gilt='gold'); dye(K, ['*'], **gold)
    dye(K, ['sleeve?', 'roll?', 'shirt'], sleeve='papal red', lining='papal gold', piping='papal gold', band='papal gold', ribbon='papal gold', trunk='papal red'); dye(K, ['breech?', 'seat'], trunk='papal gold', lining='papal red', piping='papal red', band='papal red', ribbon='papal red', sleeve='papal gold')
    dye(K, ['calf?', 'garter?'], hose='papal violet', band='papal gold', ribbon='papal red', piping='papal gold'); dye(K, ['shoe?'], ribbon='papal red', hose='papal violet', piping='papal gold', band='papal gold'); dye(K, ['glove?', 'hand?'], kid='kid white', piping='papal gold', band='papal gold'); dye(K, ['fauld', 'tasset?', 'hangers?', 'strap', 'plate'], piping='papal red', band='papal red', lining='papal red', ribbon='papal gold')
    # ------------------------------------------------------------ stripes: on the breeches gold and orange, on the cape all three colours, as on their flag
    for s, x in (('L', 1), ('R', -1)):
        L = Limb(J['thigh'] * [x, 1, 1], J['knee'] * [x, 1, 1])
        def legs(t, c, L=L): u, r, a = L(t['P']); q = (c @ A([.3, .59, .11])); gold_ = sst(.02, .12, c[:, 1] - c[:, 2]) * sst(.25, .45, c[:, 1] / np.maximum(c[:, 0], 1e-3)); i = np.floor(a / (2 * pi) * 12).astype(int) % 2; return mix(c, tone(value(t) + .02, 'papal orange'), gold_ * (i == 0))
        over(K, ['breech' + s], legs)
    import corvino
    def cape_(t, c):
        P = t['P']; v = (corvino.CAPE_Y[0] - P[:, 1]) / (corvino.CAPE_Y[0] - corvino.CAPE_Y[1]); u = np.arctan2(P[:, 0], -P[:, 2] / .8) / np.maximum(corvino.cape_w(v), .2); R = np.hypot(P[:, 0], P[:, 2] / .8); out = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2]) > 0; k = value(t); s = u * 4.3 + .5; i = np.floor(s).astype(int) % 3; e = np.abs(s - np.round(s)); edge = (np.abs(u) > 1.03) | (v > .955)
        col = np.select([(i == 0)[:, None], (i == 1)[:, None]], [tone(k + .02, 'papal red'), tone(k - .02, 'papal gold')], tone(k + .02, 'papal violet')); col = mix(col, col * [.45, .35, .45], .7 * sst(.030, .012, e)); col = mix(col, gold_m(t), edge * 1.); return np.where(out[:, None], col, tone(k - .12, 'papal red'))
    gold_m = K.metal('gold'); over(K, ['cape'], cape_)
    # ------------------------------------------------------------ three plumes behind the comb of the helmet, in a gilt holder, and a ruff that stands out further
    b0 = H(0, .040, -.185); add('plumeholder', lambda P: smin(cap(P, b0 + [0, -.02, .02], b0 + [0, .05, -.03], .017, .023), ell(P, b0 + [0, -.02, .015], (.028, .024, .018)), .006), b0 - .06, b0 + .09, 220, Wt(Head=1), gold_m, h=.0044)
    for i, (x, col, L) in enumerate(((0, 'papal red', .46), (.055, 'papal gold', .38), (-.055, 'papal violet', .38))): p = b0 + A([x * .1, .03, -.02]); feather(K, 'plume%d' % i, [p, p + A([x * .8, L * .42, -.020]), p + A([x * 1.9, L * .70, -.10]), p + A([x * 2.8, L * .66, -.21]), p + A([x * 3.2, L * .42, -.275])], .062, col, Wt(Head=1), 620, lean=.22)
    return K
