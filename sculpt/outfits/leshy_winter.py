"""Leshy in the dead of winter. The forest sleeps, and so does everything that grew on him: the moss has frozen stiff, the mushrooms are gone, and only the firs are still green.
He wears their boughs over his shoulders and down his back, bent under the snow, with icicles on his jaw, his arms and his antlers. In Slavic tales the forest's lord in winter is
Morozko, the frost himself. The berries of the rowan, which hang on until spring, are the only color left."""
from outfit import *
RAMPS['rime'] = ['0c1230', '233062', '46609a', '7594c2', 'a8c4e0', 'd8e8f5', 'ffffff']; RAMPS['cold light'] = ['0a2a6a', '1458b8', '1f8fe8', '45c0ff', '8fe4ff', 'd0f8ff', 'ffffff']; RAMPS['frost moss'] = ['16284a', '34587e', '5f8cae', '93b9d0', 'c0dae6', 'e4f2f8', 'ffffff']
MATERIAL.update({'rime': 'bone', 'cold light': 'leaf', 'frost moss': 'moss'})

def build():
    K = dress('leshy', ['shrooms*', 'rot*', 'shelf*', 'growship*', 'mantle', 'cape']); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up
    dye(K, ['*'], ivory='rime', usnea='frost moss', spirit='cold light'); dye(K, ['beard*'], usnea='ice'); dye(K, ['hood'], usnea='snow')
    snowed(K, ['hood', 'antler*', 'skull', 'skirt', 'hoops*', 'gauntlet*', 'greave*', 'foot*', 'knee*', 'tassets', 'hand*', 'blades', 'belt', 'fox', 'forearm*'])
    # ------------------------------------------------------------ boughs over the shoulders, in two rows, and a cape of them down the back
    def arm(P): return .55 * sst(.20, .42, np.abs(P[:, 0])) * sst(1.25, 1.45, P[:, 1])
    wS = Wt(Chest=lambda P: 1 - arm(P), UpperArm_L=lambda P: arm(P) * (P[:, 0] > 0), UpperArm_R=lambda P: arm(P) * (P[:, 0] < 0))
    c = A([0, 1.585 + dy, -.060])
    for i, (a, r, drop, wd, y0) in enumerate([(.95, .40, .30, .115, 0), (1.45, .46, .28, .125, .01), (1.95, .46, .30, .125, .01), (2.45, .42, .34, .120, 0), (2.95, .37, .36, .115, -.01), (-.95, .40, .29, .115, 0), (-1.45, .46, .30, .125, .01), (-1.95, .46, .28, .125, .01), (-2.45, .42, .35, .120, 0), (1.2, .31, .14, .100, .045), (1.75, .34, .13, .105, .05), (2.3, .31, .15, .100, .045), (-1.2, .31, .13, .100, .045), (-1.75, .34, .14, .105, .05), (-2.3, .31, .14, .100, .045), (3.14, .28, .16, .100, .04)]):
        e = A([np.sin(a), 0, np.cos(a) * .84]); p = lambda u, v: c + e * u * r + A([0, y0 - v * drop, 0]); bough(K, 'bough%d' % i, [p(.18, -.18), p(.45, -.28), p(.75, -.05), p(.96, .42), p(1.06, 1.)], wd, wS, 620, snow=.62)
    def cp(P): return sst(1.45 + dy, .62 + dy, P[:, 1])
    wC = Wt(Chest=lambda P: sst(.40, .02, cp(P)) + 1e-3, Cape=lambda P: sst(.02, .40, cp(P)) * sst(.95, .45, cp(P)), CapeTip=lambda P: sst(.45, .95, cp(P)))
    for i, (x, y0, y1, out, wd) in enumerate([(-.20, 1.36, .86, .33, .105), (.20, 1.36, .84, .33, .105), (0, 1.38, .80, .36, .115), (-.13, 1.14, .60, .38, .100), (.13, 1.14, .57, .38, .100), (0, 1.02, .50, .41, .105), (-.27, 1.12, .72, .32, .085), (.27, 1.12, .70, .32, .085)]):
        y = lambda v: (y0 + (y1 - y0) * v) + dy; bough(K, 'capebough%d' % i, [(x * .8, y(0), -out + .13), (x * .92, y(.18), -out + .045), (x, y(.5), -out), (x * 1.06, y(.8), -out - .012), (x * 1.1, y(1.), -out + .004)], wd, wC, 700, snow=.52, lean=.5)
    # ------------------------------------------------------------ ice: a beard of it, and more on the arms and along the belt
    rg = np.random.default_rng(4); icicles(K, 'icebeard', [(H(x, y, z), l, r) for x, y, z, l, r in [(0, -.158, .245, .20, .024), (.035, -.155, .215, .15, .019), (-.035, -.155, .215, .17, .020), (.055, -.150, .165, .12, .017), (-.055, -.150, .165, .10, .016), (.020, -.160, .180, .11, .015), (-.018, -.160, .285, .10, .014)]], Wt(Jaw=1), 560)
    for s, x in (('L', 1), ('R', -1)):
        F = Limb(J['elbow'] * [x, 1, 1], J['wrist'] * [x, 1, 1]); icicles(K, 'icearm' + s, [(F.at(t) + A([.02 * x * np.sin(i * 2), -.085 + .012 * t, .05 * np.cos(i * 2.4)]), l, r) for i, (t, l, r) in enumerate([(.0, .20, .022), (.16, .13, .017), (.30, .17, .020), (.44, .11, .016), (.58, .14, .017), (.72, .09, .013)])], Wt(**{'Forearm_' + s: 1}), 560)
        q = [(p, l, r) for p, l, r in [((.33 * x, 1.33 + dy, .13), .12, .017), ((.40 * x, 1.33 + dy, .03), .16, .020), ((.44 * x, 1.32 + dy, -.08), .13, .018), ((.40 * x, 1.31 + dy, -.20), .17, .020), ((.29 * x, 1.29 + dy, -.29), .14, .018)]]; icicles(K, 'icemantle' + s, q, wS, 460)
    # ------------------------------------------------------------ rowan: a wreath of berries round the foot of the antlers
    B = []
    for i in range(11):
        a = (i - 5) * .50; e = A([np.sin(a) * .135, .128 - .055 * np.cos(a) - .02 * abs(np.sin(a)), np.cos(a) * .100 - .050]); n = nrm(e * [1, .8, 1])
        for j in range(6): b = j * 1.05 + i; B.append((H(*(e + n * .018 + .0175 * (np.cos(b) * nrm(np.cross(n, [0, 1., .1])) + np.sin(b) * A([0, 1., 0])) * (j > 0))), (.0145 + .002 * np.sin(i * 3 + j)) * hk))
    Bc, Br = A([b[0] for b in B]), A([b[1] for b in B]); from scipy.spatial import cKDTree; tr = cKDTree(Bc)
    def near(P): d, i = tr.query(P, k=4, workers=1); return (d - Br[i]), i
    add('rowan', lambda P: near(P)[0].min(1), Bc.min(0) - .04, Bc.max(0) + .04, 1900, Wt(Head=1), lambda t: mix(tone(value(t) + .06, 'berry'), tone(value(t) + .2, 'snow'), sst(.85, 1.05, t['N'][:, 1] + .6 * (noise(t['P'], 40) - .5))), h=.0052, res=1.1)
    for i, a in enumerate([-2.2, -1.5, -.75, .75, 1.5, 2.2, 3.1]):
        e = A([np.sin(a), 0, np.cos(a) * .8]); q = lambda u, v: H(*(e * u + A([0, v, -.045]))); bough(K, 'sprig%d' % i, [q(.09, .085), q(.14, .105), q(.19, .095), q(.235, .055)], .050, Wt(Head=1), 260, h=.0052, snow=.45, dens=34)
    return K
