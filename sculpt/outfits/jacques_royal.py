"""Jacques as one of the King's Musketeers, the company that Louis XIII armed with muskets in 1622, the year this war is fought.
What made a musketeer was the casaque: a short cloak of blue cloth in four pieces, one in front, one behind and one over each shoulder, edged in silver, with a white
cross on every piece whose arms end in lilies and whose corners are full of flames. Under it each man wore what he liked. Here that is crimson, with gauntlets, riding boots,
a rapier at the left hip, and a black felt hat pinned up at one side under white ostrich plumes."""
from outfit import *
RAMPS['royal'] = ['0a0d38', '131c6a', '1a34a0', '2450cc', '3f78e6', '86b2f6', 'd8e8ff']; RAMPS['silver'] = ['23233f', '5a6284', '95a0ba', 'c4ccd8', 'e6eaee', 'f8fafa', 'ffffff']; RAMPS['crimson'] = ['22061a', '520a26', '8c1430', 'be2636', 'de4a44', 'f48a70', 'ffd0b4']; RAMPS['jet'] = ['06050c', '100e18', '1c1a26', '302c3a', '4c4858', '7c788a', 'c0bccc']
MATERIAL.update(royal='wool', silver='gold', crimson='wool', jet='felt')

def build():
    K = dress('jacques', ['coat', 'sash', 'knot', 'trap', 'roll', 'shouldercape', 'cape', 'brim', 'lockbow', 'buttons']); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    dye(K, ['sleeve*'], green='crimson', gold='silver'); dye(K, ['breech*'], black='crimson', gold='silver'); dye(K, ['cuff*'], yellow='leather', gold='silver'); dye(K, ['boottop*', 'boot*'], gold='silver'); dye(K, ['crown'], leather='jet'); dye(K, ['band'], red='crimson', gold='silver'); dye(K, ['badge'], gold='silver')
    def edged(c, k, e, w=.012):   # two lines of silver braid, the outer one broad
        b = np.maximum(sst(w, w - .002, e), sst(w + .0115, w + .0100, e) * sst(w + .0055, w + .0070, e)); return dark(mix(c, tone(k + .06, 'silver'), b), b, .5)
    def cross(c, k, x, y, s):
        w, f = lily_cross(x, y, s); c = mix(c, mix(tone(k + .02, 'red'), tone(k + .10, 'yellow'), sst(.62, .15, np.hypot(x, y) / s)), f); c = mix(c, c * [.35, .35, .55], .75 * np.clip(lily_cross(x, y, s * 1.045)[0] - w, 0, 1)); return mix(c, tone(k + .12, 'silver'), w)
    # ------------------------------------------------------------ front and back: one piece of cloth with a slit down each side
    hem = .69 + dy; cp_ = [(hem - .02, .338), (hem + .10, .318), (.86 + dy, .300), (.95 + dy, .272), (1.03 + dy, .222), (1.12 + dy, .200), (1.25 + dy, .222), (1.36 + dy, .238), (1.45 + dy, .222), (1.52 + dy, .152), (1.56 + dy, .112)]
    def co(P):
        th, r = sec(P); y = P[:, 1]; v = np.clip((1.05 + dy - y) / (1.05 + dy - hem), 0, 1.1); gap = (np.abs(np.abs(th) - 1.62) - .03 - .20 * v) * r; low = hem + .012 * np.cos(th * 2); return th, r, y, v, gap, low
    def casaque(P):
        th, r, y, v, gap, low = co(P); e = np.minimum(np.where(v > 0, gap, 9.), y - low); fold = .026 * v ** .9 * np.cos(th * 6 + .5 * v) * sst(.0, .10, gap) + .007 * v * np.sin(th * 13 + 1); R = prof(y, cp_) + fold + .0045 * np.exp(-((e - .007) / .006) ** 2) + .006 * np.sin(y * 62 + 3 * np.sin(th * 2)) * np.exp(-((y - 1.06 - dy) / .07) ** 2)
        d = smax(np.abs((r - R) * .70) - .0105, -gap * sst(-.02, .05, v) - .02 * sst(.05, -.02, v), .008); return smax(d, np.maximum(y - 1.548 - dy, low - y), .008)
    def casp(t):
        P = t['P']; th, r, y, v, gap, low = co(P); k = value(t); inn = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2]) < -.02 * r; c = tone(k - .04 - .06 * v, 'royal'); f = P[:, 2] > 0; c = cross(c, k, np.where(f, P[:, 0], P[:, 0]), y - np.where(f, 1.265, 1.185) - dy, np.where(f, .150, .205)); c = edged(c, k, np.minimum(np.where(v > .02, gap, 9.), y - low)); c[inn] = tone(k - .12, 'crimson')[inn]; return c
    def wing(x, f): return lambda P: sst(.05, .75, co(P)[3]) * sst(-.04, .06, P[:, 0] * x) * (sst(-.04, .08, P[:, 2]) if f else sst(.08, -.04, P[:, 2]))
    add('casaque', casaque, (-.42, hem - .03, -.35), (.42, 1.58 + dy, .35), 2500, Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]) * (1 - .8 * sst(.05, .7, co(P)[3])), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]), Thigh_L=wing(1, True), Thigh_R=wing(-1, True), TailL=wing(1, False), TailR=wing(-1, False)), casp, h=.0066, res=1.2)
    # ------------------------------------------------------------ the two over his shoulders, down to the elbows
    for s, x in (('L', 1), ('R', -1)):
        sh = J['shoulder'] * [x, 1, 1]; sc = sh + A([-.045 * x, 0, -.008])
        def at(P, sc=sc, x=x): q = P - sc; return np.arctan2(q[:, 2], q[:, 0] * x), np.hypot(q[:, 0] * .96, q[:, 2] * .94), (.128 - q[:, 1]) / .345
        def R(th, v): return prof(v, [(0, .040), (.10, .104), (.25, .146), (.5, .168), (1., .196), (1.2, .206)]) * (1 + .80 * np.clip(np.cos(th), 0, 1) ** 2 * np.clip(v, 0, 1) + .14 * np.clip(np.cos(th), 0, 1)) + .013 * np.clip(v - .15, 0, 1) * np.sin(th * 7 + .8)
        def low(th): return .97 - .13 * (1 - np.cos(th)) * .5
        def cape(P, at=at, sh=sh, x=x): th, r, v = at(P); e = (low(th) - v) * .345; return smax(smax(np.abs(r - R(th, v) - .004 * np.exp(-((e - .007) / .006) ** 2)) * .62 - .0095, np.maximum(-v, v - low(th)) * .30, .008), -((P[:, 0] - sh[0]) * x + .125), .008)
        def capep(t, at=at, sh=sh, x=x):
            th, r, v = at(t['P']); k = value(t); inn = r < R(th, v) - .002; c = tone(k - .05, 'royal'); c = cross(c, k, th * .215, (.545 - v) * .345, .112); c = edged(c, k, np.minimum((low(th) - v) * .345, (t['P'][:, 0] - sh[0]) * x + .125)); c[inn] = tone(k - .12, 'crimson')[inn]; return c
        out = lambda P, sh=sh, x=x: .85 * sst(-.03, .11, (P[:, 0] - sh[0]) * x); lo, hi = np.minimum(sh + A([-.20 * x, -.27, -.27]), sh + A([.44 * x, .16, .27])), np.maximum(sh + A([-.20 * x, -.27, -.27]), sh + A([.44 * x, .16, .27]))
        add('shoulder' + s, cape, lo, hi, 1250, Wt(**{'Chest': lambda P, o=out: 1 - o(P), 'UpperArm_' + s: out}), capep, h=.0062, res=1.15)
    # ------------------------------------------------------------ the hat: his own crown and band, a wider brim, and two plumes that start under the pin
    from jacques import turnm as tm
    RH = tm(-.16, -.10, .12); HO = H(.0, .072, -.010); hl = lambda P: (P - HO) @ RH / hk
    def brim_(P):
        q = hl(P); th, r = np.arctan2(q[:, 0], q[:, 2]), np.hypot(q[:, 0], q[:, 2]); up = np.exp(-((((th - 1.9 + pi) % (2 * pi)) - pi) / .80) ** 2); R = .322 - .085 * up + .006 * np.sin(th * 3); return q, th, r, R, .010 + .050 * sst(.13, .32, r) * (.15 + .6 * np.cos(2 * th + .3)) + up * .34 * np.maximum(r - .15, 0) ** .9 * 1.6 - .030 * sst(.15, .32, r) * np.exp(-(th / .6) ** 2)
    def brim(P): q, th, r, R, y = brim_(P); lip = .0060 * np.exp(-((r - R + .009) / .008) ** 2); return smax((np.abs(q[:, 1] - y) - .0085 - lip) * .75, np.maximum(r - R, .05 - r) * .9, .010) * hk
    def brimp(t): q, th, r, R, y = brim_(t['P']); k = value(t) - .02 + .02 * np.sin(r * 90); e = np.maximum(sst(R - .018, R - .014, r), sst(R - .032, R - .029, r) * sst(R - .024, R - .027, r)); return dark(mix(tone(k, 'jet'), tone(k + .06, 'silver'), e), e, .4)
    add('brim', brim, HO - .37, HO + .37, 1250, Wt(Head=1), brimp, h=(.0058, .005, .0058), res=1.15)
    feather(K, 'plumeA', [H(.165, .070, .080), H(.215, .190, .030), H(.190, .295, -.080), H(.105, .300, -.215), H(.020, .215, -.325), H(-.035, .080, -.385), H(-.055, -.030, -.385)], .105, 'white', Wt(Head=1), 900)
    feather(K, 'plumeB', [H(.170, .060, .040), H(.245, .130, -.020), H(.265, .145, -.130), H(.235, .080, -.245), H(.190, -.030, -.315), H(.165, -.120, -.325)], .078, 'white', Wt(Head=1), 620, tip='royal')
    # ------------------------------------------------------------ a rapier
    rapier(K, 'rapier', (.238, 1.005 + dy, .135), (.400, .430 + dy, -.520), Wt(Hips=.55, TailL=.45), metal='silver', tris=900); return K
