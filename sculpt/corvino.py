"""Corvino, a guardsman of the Pope: a black helmet with a tall comb, a cloth mask he breathes through, black armor over a close suit of slit silk, and a musket with two locks.
python corvino.py out.pkl [final]

Jason's picture shows a troop of them, and every man in it wears his own mix of crimson, orange, yellow and purple. In those he looked too much
like Augustine, so he wears what his name and the cardinal in the same picture suggest (corvino: raven black): black silk slashed over cardinal red, red stockings and gloves, and silver for gold.
The men in the picture wear breeches and sleeves as wide as Augustine's. His are cut close to the arm and the leg, so that he has a lean outline of his own, and his armor is shaped to that.
From the references. The helmet is a foot soldier's burgonet of about 1580: a one-piece skull with a high comb, a peak, a flaring neck guard, and hinged cheek pieces pierced with
five holes in a cross, as on one from the arsenal of Solothurn. The keys of Saint Peter are beaten into its sides, where the Pope's guards still wear a badge today. The breastplate is
a peascod, drawn to a ridge and a point at the waist, its edges rolled over and filed like rope. Papal guards wore theirs blued almost black with gilt lines; his lines are silver. Plates on the thighs (tassets) hang from
it by straps. The gun follows a German one of 1581, made to fire twice: two wheel locks one behind the other, each with a brass cover over its wheel, and a walnut stock inlaid with
stag's horn. That one puts both charges in one barrel. This one has two barrels, one over the other as on Charles V's pistol, so that you can see it has two shots.
The mask is the picture's own: sewn linen with two small panes of glass, a gathered snout, a stopper, and a tube down to a bag on his chest that fills and empties as he breathes."""
from common import *
from kratt import tube, turnm
from surface import MATERIAL, FEEL
S = dict(hand=1.10, head=1.05, leg=1.12, wide=1.02, arm=1.0, sunk=.010, ahead=.014, tris=.80)
RAVEN = ['040409', '0a0a15', '131424', '1e2036', '2d304c', '484d70', '8a93b6']; CARDINAL = ['1e040a', '480815', '7c0d1b', 'a81525', 'cc2a34', 'ec625c', 'ffc4b8']; SILVER = ['1a1a28', '3a3e54', '646c86', '949eb6', 'c2cadc', 'e8eef8', 'ffffff']; JET = ['08060c', '16121a', '28222c', '3e3642', '5c5260', '8c8290', 'd0c8d4']
RAMPS.update(sleeve=RAVEN, trunk=RAVEN, piping=CARDINAL, band=CARDINAL, ribbon=CARDINAL, hose=CARDINAL, gilt=SILVER, shoe=JET, leather=JET)   # his outfit, by what each colour is for: another set of colours here dresses him anew
RAMPS['lining'] = ['6a0716', 'a00e20', 'c8162a', 'e42a38', 'f44a4e', 'ff847c', 'ffd2ca']; RAMPS['kid'] = ['1c040a', '40070f', '6c0c18', '941622', 'b62a30', 'dc625a', 'ffc8ba']   # lit from within, because the slashes lie in shade
RAMPS['blued'] = ['040408', '0a0c13', '131722', '202636', '384156', '707c96', 'd4dcec']; RAMPS['gauze'] = ['2c1e24', '5a463a', '8a724e', 'b49c6e', 'd5c492', 'eee2b8', 'fffae2']; RAMPS['walnut'] = ['1a0a14', '38181a', '5e2e20', '8a4a2c', 'b47044', 'dca272', 'fad8ae']
MATERIAL.update(blued='steel', gilt='gold', sleeve='damask', lining='wool', trunk='wool', piping='wool', band='wool', ribbon='damask', hose='wool', kid='hide', gauze='linen', shoe='leather', walnut='wood'); FEEL.update(steel=(.40, .78))   # his armor was blacked in the fire and oiled, not polished
DOG = [A([.020, y, -.047]) for y in (.196, .332)]   # where each lock's dog, the arm that holds the flint, turns. +Y runs toward the muzzle, +X is up, his right is -Z

def own(J, HC):
    "his own bones: the bag he breathes from and its front, which swells, the two dogs of the gun, and what swings at his belt"
    h, c = J['hips'], J['chest']; return [('Bag', 'Chest', BAG(J)), ('Breath', 'Bag', BAG(J) + A([0, .0, -.01])), ('Sword', 'Hips', h + A([.215, .060, .040])), ('Flask', 'Hips', h + A([-.250, .060, -.020])), ('DogA', 'Weapon', DOG[0]), ('DogB', 'Weapon', DOG[1])] + [('Cape%s%d' % (c, i + 1), 'Cape%s%d' % (c, i) if i else 'Chest', cape_at(u, CAPE_V[i])) for c, u in zip('LMR', CAPE_U) for i in range(4)]
def BAG(J): return A([.050, J['chest'][1] + .135, .262])

# the cape: a piece of a cone round his back. How far down it is, v, from 0 at the neck to 1 at the hem behind his knees, gives how far out it hangs and how far round him it reaches
CAPE_Y, CAPE_V, CAPE_U = (1.666, .640), (.10, .33, .56, .78, 1.), (.85, 0., -.85)   # where its bones are: three strings of four
def cape_r(v): return prof(v, [(0, .150), (.045, .205), (.10, .262), (.16, .276), (.26, .282), (.36, .290), (.50, .306), (1., .410), (1.2, .45)])
def cape_w(v): return prof(v, [(0, .98), (.05, .90), (.10, .84), (.17, .78), (.30, .81), (.45, .88), (.60, .93), (.80, .97), (1., 1.), (1.2, 1.)])
def cape_fold(u, v): return prof(v, [(.06, 0), (.16, .004), (.30, .008), (.50, .016), (1., .036), (1.2, .040)]) * (.72 * np.cos(u * 10.5 + .35 + .5 * np.sin(v * 3)) + .28 * np.sin(u * 17 + 1.1 - v * 2))
def cape_at(u, v): a = u * cape_w(A([v]))[0]; r = cape_r(A([v]))[0]; return A([r * np.sin(a), CAPE_Y[0] + (CAPE_Y[1] - CAPE_Y[0]) * v, -.80 * r * np.cos(a)])

def build():
    K = kit(S, own); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P, f=.80: (np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f))
    armor(K); cape(K); belt(K); head(K); arms(K); legs(K); musket(K); return K

def rope(a, b, r, turns): return np.hypot(a, b) - r * (1 + .04 * np.sin(turns))   # an edge turned over and filed like rope, along where two surfaces meet
def roped(c, k, turns, w): s = sst(-.5, .5, np.sin(turns)); return mix(c, mix(tone(k + .30, 'blued'), tone(k - .22, 'blued'), s), .85 * np.clip(w, 0, 1))   # the strands of it, painted
def keys_(X, Y, k=1.):
    "the crossed keys of Saint Peter, flat: how far from each of the two, the wards up and outward, the bows below"
    out = []
    for s in (1, -1):
        c, n = np.cos(.70), np.sin(.70) * s; u, v = (X * c - Y * n) / k * s, (X * n + Y * c) / k   # along the key v, and across it u
        d = np.maximum(np.abs(u) - .0062, np.abs(v) - .050); b = np.maximum(np.abs(u - .0190) - .0165, np.abs(v - .0385) - .0175); b = np.maximum(b, -np.minimum(np.maximum(np.abs(u - .020) - .0035, np.abs(v - .0385) - .0120), np.maximum(np.abs(u - .020) - .0100, np.abs(v - .0385) - .0032))); d = np.minimum(d, b)
        for a, e in ((0, -.068), (-.0155, -.0555), (.0155, -.0555)): d = np.minimum(d, np.abs(np.hypot(u - a, v - e) - .0098) - .0040)
        out.append(np.minimum(d, np.maximum(np.abs(u) - .0098, np.abs(v + .040) - .0035)) * k)
    return out

def armor(K):
    J, HC, hk, add, Wt, value, metal, dy, py, sec = K.J, K.HC, K.hk, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec; blued = metal('blued')
    # ------------------------------------------------------------ breast and back: one outline, the front lying a little over the back at the sides
    pp = [(1.015, .206), (1.035, .189), (1.065, .171), (1.11, .175), (1.20, .203), (1.30, .234), (1.39, .245), (1.455, .228), (1.505, .175), (1.545, .126), (1.60, .112)]; SH = J['shoulder']
    def pl(P):
        th, r = sec(P); a = np.abs(th); y = P[:, 1] - dy; y1 = y + .050 * np.exp(-(a / .42) ** 2) * sst(1.20, 1.06, y); pod = np.exp(-(a / .62) ** 2); R = prof(y1, pp) + .032 * pod * sst(1.00, 1.11, y) * sst(1.44, 1.16, y) + .010 * np.exp(-(a / .075) ** 2) * sst(1.02, 1.08, y) * sst(1.50, 1.40, y) + .006 * sst(1.66, 1.62, a)
        return th, r, y, y1, R
    def body(P): th, r, y, y1, R = pl(P); return (r - R) * .80
    def hole(P): X = np.abs(P[:, 0]); return np.where(X > .10, .110 - np.hypot(P[:, 1] - SH[1] + .022, (P[:, 2] - SH[2]) * 1.05 - .004) - .05 * np.maximum(.20 - X, 0), -.1)   # the armholes: above 0 inside them
    def plate(P):
        th, r, y, y1, R = pl(P); b = (r - R) * .80; d = smax(b, np.maximum(1.020 - y1, y - 1.600), .004); h_ = hole(P); d = smax(d, h_, .004); an = np.arctan2(P[:, 1] - SH[1], P[:, 2] - SH[2])
        d = np.minimum(d, np.where(np.abs(P[:, 0]) > .13, rope(b + .002, h_, .0105, an * 26), 9.)); return np.minimum(d, rope(b - .001, y1 - 1.022, .0085, th * 60))
    def platep(t):
        P = t['P']; th, r, y, y1, R = pl(P); k = value(t); c = metal('blued', k0=.02)(t); a = np.abs(th); h_ = hole(P); ln = np.zeros(len(k))
        for e in (np.abs(h_ + .026) * 1., np.abs(y1 - 1.046), np.abs(np.abs(P[:, 0]) - .030) + .2 * (P[:, 2] < 0) + .2 * (y > 1.43) + .2 * (y1 < 1.046)): ln = np.maximum(ln, sst(.0036, .0022, e))
        ed = np.maximum(sst(-.012, -.004, h_) * (np.abs(P[:, 0]) > .13), sst(1.032, 1.028, y1)); c = roped(c, k, np.where(h_ > -.02, np.arctan2(P[:, 1] - SH[1], P[:, 2] - SH[2]) * 26 + 90 * P[:, 0], th * 60 + 200 * y1), ed); c = dark(mix(c, metal('gilt', k0=-.02)(t), ln), ln, .45)
        se = np.exp(-((a - 1.64) / .016) ** 2) * (y < 1.42); return mix(c, c * [.35, .35, .45], .9 * se)
    wP = Wt(Spine=lambda P: .75 * sst(1.20 + dy, 1.02 + dy, P[:, 1]), Chest=lambda P: 1 - .75 * sst(1.20 + dy, 1.02 + dy, P[:, 1]), Hips=lambda P: .35 * sst(1.07 + dy, 1.00 + dy, P[:, 1]))
    add('plate', plate, (-.32, .955 + dy, -.26), (.32, 1.61 + dy, .29), 2100, wP, platep, h=.0052, res=1.15); K.body = body
    # a shirt under it, seen only in the armholes, and the seat of the breeches
    add('shirt', lambda P: np.minimum(ell(P, py(0, 1.38, 0), (.228, .15, .15)), cap(np.abs(P) * [1, 1, 0] + P * [0, 0, 1], py(.12, 1.47, -.01), SH * [1, 1, 1], .075, .085)), (-.36, 1.25 + dy, -.18), (.36, 1.56 + dy, .18), 200, Wt(Chest=1), K.cloth('sleeve', k0=-.10), h=.008, res=.6)
    def seat(P): x = np.abs(P[:, 0]); th = np.arctan2(P[:, 0], P[:, 2]); d = smax(blend(.05, ell(P, J['hips'] + A([0, -.030, -.018]), (.176, .128, .146)), ell(P, J['hips'] + A([0, .04, -.006]), (.158, .09, .132))), body(P) + .014 - .10 * sst(1.000, .945, P[:, 1] - dy), .012); return d + .010 * np.exp(-(x / .012) ** 2) - .004 * np.sin(th * 26) * sst(-.04, .05, P[:, 1] - J['hips'][1])
    def seatp(t): k = value(t) - .03; x = t['P'][:, 0]; c = tone(k, 'trunk'); return mix(c, tone(k * .9 - .02, 'lining'), .8 * np.exp(-(x / .0055) ** 2))
    add('seat', seat, (-.22, .80 + dy, -.215), (.22, 1.10 + dy, .19), 380, Wt(Hips=1), seatp, h=.0074, res=1.)
    # ------------------------------------------------------------ the ruff: a long strip of starched linen set in figures of eight, higher behind
    N = 21; RC = py(0, 1.577, .014)
    def rf(P): q = P - RC; th = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2]); return th, r, q[:, 1] + .010 * np.cos(th) * sst(.05, .18, r) + .004
    def ruff(P):
        th, r, y = rf(P); a = .0055 + .0165 * sst(.092, .148, r); w = np.sin(N * th); w = np.sign(w) * np.abs(w) ** .8; R = .165 + .004 * np.cos(N * th * 2); sl = 1 / np.sqrt(1 + (a * N / np.maximum(r, .05) * np.cos(N * th)) ** 2); return smax((np.abs(y - a * w) * sl - .0052) * .8, np.maximum(r - R, .078 - r), .004)
    def ruffp(t): th, r, y = rf(t['P']); k = value(t); k = .30 + .72 * k - .20 * sst(.148, .095, r); c = tone(k, 'white'); return mix(c, tone(k + .2, 'white'), .6 * sst(.0035, .002, np.abs(r - .155)))
    add('ruff', ruff, RC - [.20, .065, .20], RC + [.20, .065, .20], 1520, Wt(Neck=.55, Chest=.45), ruffp, h=(.0046, .0040, .0046), res=1.15)
    # ------------------------------------------------------------ the strap his sword hangs by: over the right shoulder, across the breast to the left hip, and back up
    def onto(x, y, out, back=False):
        z = np.linspace(.42, 0, 420) * (-1 if back else 1); i = int(np.argmax(body(np.stack([0 * z + x, 0 * z + y + dy, z], 1)) < out)); return A([x, y + dy, z[i]])
    strap = curve([py(-.150, 1.528, -.010)] + [onto(x, y, .008) for x, y in ((-.140, 1.475), (-.085, 1.385), (-.020, 1.290), (.060, 1.195), (.135, 1.115), (.180, 1.075))] + [py(.206, 1.055, .030), py(.206, 1.055, -.040)] + [onto(x, y, .008, True) for x, y in ((.165, 1.095), (.075, 1.215), (-.020, 1.335), (-.105, 1.450))] + [py(-.150, 1.528, -.010)], 84)
    def sl(P): T, O, D = along(P, strap); q = P - py(0, 1.25, 0); n = nrm(q * [1, 0, 1] + np.outer(sst(1.44 + dy, 1.56 + dy, P[:, 1]), [0, .25, 0])); s = np.einsum('ij,ij->i', O, nrm(np.cross(D, n))); return T, s, np.sqrt(np.maximum((O * O).sum(1) - s * s, 0))
    def strp(t): T, s, n = sl(t['P']); k = value(t); c = tone(k, 'leather') * [.92, .84, .84]; c = mix(c, tone(k + .22, 'leather'), .7 * sst(.0026, .0014, np.abs(np.abs(s) - .0155)) * (np.sin(T * 1050) > -.1)); r = np.hypot(((T * 46) % 1 - .5) / 46 * 2.35, s); return dark(mix(c, tone(k + .18 + 6 * (.007 - r), 'gilt'), sst(.0078, .0064, r)), sst(.0092, .0052, r), .4)
    lo, hi = around(strap, .05); add('strap', lambda P: (lambda T, s, n: smax(np.abs(s) - .0225, n - .0085 - .002 * np.exp(-((np.abs(s) - .018) / .004) ** 2), .004))(*sl(P)), lo, hi, 640, wP, strp, h=.0052)

def cape(K):
    "a soldier's cape of black wool lined with cardinal red, as long as his knees. It hangs from the shoulders behind, so that his arms and his waist stay clear of it. On its back it has the keys of Saint Peter, one silver and one gold: the Pope's soldiers were called clavisignati, those signed with the keys, for wearing them on their clothes"
    add, Wt, value, metal = K.add, K.Wt, K.value, K.metal; gold = metal('gilt')
    def uv(P): a = np.arctan2(P[:, 0], -P[:, 2] / .80); v = (CAPE_Y[0] - P[:, 1]) / (CAPE_Y[0] - CAPE_Y[1]); return a / cape_w(v), v, np.hypot(P[:, 0], P[:, 2] / .80)
    def hem(u): return 1. - .060 * np.abs(u) ** 3
    def f(P):
        u, v, r = uv(P); d = np.abs(r - cape_r(v) - cape_fold(u, v)) * .64 - .0075; e = np.maximum((np.abs(u) - 1) * .20, np.maximum(-v, v - hem(u)) * .9); return smax(d, e, .008)
    def paint(t):
        u, v, r = uv(t['P']); k = value(t); out = r > cape_r(v) + cape_fold(u, v); e = np.minimum((1 - np.abs(u)) * .20, (hem(u) - v) * 1.0)   # how far from the edge
        c = tone(k + .01, 'sleeve'); band = sst(.040, .037, e) * sst(.0135, .0165, e); c = mix(c, tone(k + .02, 'band'), band); ln = np.maximum(sst(.0035, .0020, np.abs(e - .0125)), sst(.0030, .0016, np.abs(e - .0410)))
        X, Y = t['P'][:, 0], 1.318 - t['P'][:, 1]; a, b = keys_(X, -Y, 2.35); m0, m1 = sst(.0022, -.0012, a), sst(.0022, -.0012, b); rim = sst(.0100, .0070, np.minimum(a, b)); c = mix(c, tone(k * .6 - .05, 'sleeve'), rim)   # sewn on, with a dark edge
        c = mix(c, tone(k + .16, 'gilt'), m0); c = mix(c, tone(k + .16, 'gold'), np.where(a < .004, 0., m1)); c = mix(c, tone(k + .10, 'gilt'), ln); inn = mix(tone(k + .04, 'lining'), tone(k + .05, 'gilt'), sst(.0100, .0080, e)); return np.where(out[:, None], c, inn)
    def rows(v): m = A([(a + b) / 2 for a, b in zip(CAPE_V, CAPE_V[1:])]); m = np.r_[.085, m]; return np.stack([np.interp(v, m, np.eye(5)[i]) for i in range(5)], 1)   # the chest, then the four bones of a string
    def cols(u): q = np.clip(np.abs(u) / .85, 0, 1); return dict(L=np.where(u > 0, q, 0), M=1 - q, R=np.where(u < 0, q, 0))
    w = {'Cape%s%d' % (c, i): (lambda P, c=c, i=i: (lambda u, v, r: cols(u)[c] * rows(v)[:, i])(*uv(P))) for c in 'LMR' for i in range(1, 5)}
    add('cape', f, (-.40, .58, -.40), (.40, 1.685, .03), 2300, Wt(Chest=lambda P: rows(uv(P)[1])[:, 0], **w), paint, h=.0062, res=.95, stuff=dict(sleeve='wool', lining='damask'))
    # a silver rose on each shoulder holds it to the backplate, clear of where the butt of the musket goes
    for s, x in (('L', 1), ('R', -1)):
        n = nrm(A([.50 * x, .45, -.74])); c = cape_at(.86 * x, .078) + n * .0085; e1 = nrm(np.cross(n, [0, 0, 1.])); e2 = np.cross(n, e1)
        def rose(P, c=c, n=n, e1=e1, e2=e2): q = P - c; h = q @ n; a, b = q @ e1, q @ e2; r = np.hypot(a, b); th = np.arctan2(a, b); R = .0245 + .0022 * np.abs(np.cos(2.5 * th)) - .0016; d = smax(r - R, np.abs(h) - .0070 - .0045 * np.sqrt(np.clip(1 - (r / .026) ** 2, 0, 1)) * (.55 + .45 * np.abs(np.cos(2.5 * th))), .004); return np.minimum(d, ell(P, c + n * .0100, (.0085,) * 3))
        add('rose' + s, rose, c - .042, c + .042, 190, Wt(Chest=1), gold, h=.0036, res=1.1)

def belt(K):
    "round the waist of the armor, and what hangs there: the sword, a powder flask, and a dagger across the small of his back"
    J, add, Wt, value, metal, dy, py, sec = K.J, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec; gold, steel, leather = metal('gilt'), metal('steel', k0=-.08), K.cloth('leather')
    Y0 = 1.066
    def bl(P): th, r = sec(P); y = P[:, 1] - dy - Y0 + .030 * np.exp(-(th / .5) ** 2) - .008 * np.cos(th); return th, r, y
    def f(P): th, r, y = bl(P); return smax(np.abs((r - .1845 - .034 * np.exp(-(th / .60) ** 2) - .010 * np.exp(-(th / .08) ** 2) - .15 * np.abs(y)) * .80) - .010 - .002 * np.exp(-((np.abs(y) - .019) / .004) ** 2), np.abs(y) - .0240, .004)
    def fp(t): th, r, y = bl(t['P']); k = value(t); c = tone(k - .04, 'leather') * [.86, .78, .80]; return mix(c, tone(k + .2, 'leather'), .7 * sst(.0026, .0014, np.abs(np.abs(y) - .0165)) * (np.sin(th * 150) > 0))
    wB = Wt(Hips=.5, Spine=.5); add('belt', f, (-.25, 1.00 + dy, -.21), (.25, 1.12 + dy, .25), 380, wB, fp, h=.005)
    bz = .199; bc = py(0, Y0 - .022, bz)
    def buckle(P): q = P - bc; d = smax(rbox(P, bc, (.040, .034, .010), .008), -rbox(P, bc + [0, 0, .01], (.026, .020, .03), .005), .003); d = np.minimum(d, cap(P, bc + [-.032, 0, .005], bc + [.034, 0, .011], .0055, .004)); return np.minimum(d, np.min([ell(P, bc + [a * .038, b * .032, .004], (.009, .009, .009)) for a in (-1, 1) for b in (-1, 1)], 0))
    add('buckle', buckle, bc - .07, bc + .07, 260, wB, gold, h=.0036, res=1.2)
    # ---- the sword: slim, a swept guard, a fluted pommel. It points back and down
    g0 = py(.246, 1.045, .075); sd = nrm(A([.24, -.80, -.55])); L = Limb(g0, g0 + sd, (1., 0, .2)); sx, sz = L.x, L.z
    def loc(P): q = P - g0; return q @ sx, q @ sd, q @ sz
    def blade(P):
        a, y, b = loc(P); d = smax(np.hypot(a / 1.0, b / .62) - prof(y, [(.0, .0225), (.45, .0185), (.66, .0120), (.70, .0070)]), np.maximum(.004 - y, y - .700), .004) * .7
        for c, w in ((.030, .020), (.150, .009), (.660, .032)): d = np.minimum(d, smax(np.hypot(a, b / .66) - prof(y, [(.0, .0262), (.45, .022), (.66, .0165), (.70, .0120)]), np.abs(y - c) - w, .003) * .7)
        d = np.minimum(d, smax(np.hypot(a, b) - .0125 - .0016 * np.sin(y * 420 + 2 * np.arctan2(a, b)), np.maximum(-.108 - y, y), .003)); d = np.minimum(d, ell(np.stack([a, y, b], 1), (0, -.128, 0), (.0215, .0240, .0215)) + .0018 * np.cos(np.arctan2(a, b) * 8)); return d
    def bladep(t): a, y, b = loc(t['P']); k = value(t); c = tone(k - .04, 'black'); c = mix(c, tone(k + .05, 'leather') * [.7, .6, .6], (y < 0) * (y > -.106)); m = np.maximum.reduce([y < -.106, np.abs(y - .030) < .0205, np.abs(y - .150) < .0095, y > .6275]); return mix(c, steel(t), m * 1.)
    lo, hi = around([g0 - sd * .15, g0 + sd * .70], .055); add('sword', blade, lo, hi, 620, Wt(Sword=1), bladep, h=.0046, stuff=dict(black='leather'))
    at_ = lambda a, y, b: g0 + sx * a + sd * y + sz * b
    G = [curve([at_(0, .000, -.088), at_(0, -.006, -.045), at_(0, .004, 0), at_(0, .010, .045), at_(0, .004, .090)], 14), curve([at_(0, .004, .030), at_(0, -.030, .064), at_(0, -.085, .056), at_(0, -.120, .020)], 14), curve([at_(0, .004, -.036), at_(.040, .012, -.022), at_(.048, .014, .010), at_(.006, .006, .040)], 14), curve([at_(.006, .012, -.030), at_(.034, .046, 0), at_(.006, .014, .034)], 12)]
    lo, hi = around(np.vstack(G), .03); add('guard', lambda P: np.minimum(np.min([tube(P, g, [(0, .0062), (1, .0062)]) for g in G], 0), np.minimum(ell(P, G[0][0], (.0115,) * 3), ell(P, G[0][-1], (.0115,) * 3))), lo, hi, 530, Wt(Sword=1), steel, h=.0038, res=1.1)
    # ---- the flask: a wedge of horn in a brass frame, with a spout that measures the powder, on a cord
    fc = py(-.292, .930, -.045); fn = nrm(A([-1., .05, -.12])); fu = nrm(A([0, 1., 0]) - fn * fn[1]); fs = np.cross(fu, fn)
    def fl(P): q = P - fc; return q @ fs, q @ fu, q @ fn
    def flask(P):
        a, y, n = fl(P); w = prof(y, [(-.085, .066), (.055, .030)]); d = smax(smax(np.abs(a) - w, np.abs(y + .012) - .070, .012), np.abs(n) - .0165 - .010 * sst(.06, 0, np.hypot(a, y + .03)), .008); fr = smax(np.hypot(np.maximum(np.abs(a) - w, np.abs(y + .012) - .070), np.maximum(np.abs(n) - .012, 0)) - .0075, 0 * a - 1, .001)
        sp = smax(np.hypot(a, n) - prof(y, [(.050, .0160), (.072, .0130), (.078, .0165), (.084, .0120), (.125, .0070)]), np.maximum(.050 - y, y - .126), .003); lev = cap(np.stack([a, y, n], 1), (.006, .080, .010), (.036, .068, .014), .0042, .0032); return np.minimum(np.minimum(d, fr), np.minimum(sp, lev))
    def flaskp(t):
        a, y, n = fl(t['P']); k = value(t); w = prof(y, [(-.085, .066), (.055, .030)]); c = tone(k + .02 + .06 * np.sin(y * 90 + 5 * noise(t['P'], 20)), 'bone') * [.92, .84, .70]; m = np.maximum(sst(-.0095, -.0075, np.maximum(np.abs(a) - w, np.abs(y + .012) - .070)), y > .049); ca = np.minimum(np.maximum(np.abs(a) - .0042, np.abs(y + .030) - .024), np.maximum(np.abs(a) - .0155, np.abs(y + .022) - .0042)); m = np.maximum(m, sst(.0010, -.0004, ca)); return dark(mix(c, gold(t), m), m, .5)   # a cross let into the horn
    add('flask', flask, fc - .13, fc + .15, 560, Wt(Flask=1), flaskp, h=.0044, res=1.1, stuff=dict(bone='bone'))
    cd = [curve([fc + fs * s * .040 + fu * .050, fc + fs * s * .060 + fu * .10 - fn * .03, py(-.204, Y0 - .002, -.020 + .05 * s)], 12) for s in (1, -1)]; lo, hi = around(np.vstack(cd), .02); add('cord', lambda P: np.min([tube(P, c, [(0, .0048), (1, .0048)]) for c in cd], 0), lo, hi, 180, Wt(Flask=lambda P: sst(Y0 + dy, Y0 + dy - .05, P[:, 1]) + .02, Hips=lambda P: sst(Y0 + dy - .05, Y0 + dy, P[:, 1])), K.cloth('ribbon', k0=.04), h=.0040, res=.8)
    # ---- the dagger: a red sheath, a black grip wound with wire
    d0, d1 = py(-.185, 1.100, -.158), py(.160, 1.012, -.178); D = Limb(d1, d0, (0, 0, -1.))
    def dag(P):
        t, r, th = D(P); y = t * D.L; q = P - D.a; a, b = q @ D.x, q @ D.z; s = smax(np.hypot(a, b / .55) - prof(y, [(0, .0110), (.05, .0190), (.235, .0245)]), np.maximum(-y, y - .238), .004) * .7; g = smax(np.hypot(a, b) - prof(y, [(.245, .0115), (.29, .0145), (.335, .0115)]) - .0014 * np.sin(y * 480), np.maximum(.238 - y, y - .338), .003); cr = cap(P, D.at(.245 / D.L, -.050), D.at(.245 / D.L, .050), .0078, .0078); return np.min([s, g, cr, ell(P, D.at(.348 / D.L), (.018, .016, .016)), ell(P, D.at(.245 / D.L, -.052), (.0105,) * 3), ell(P, D.at(.245 / D.L, .052), (.0105,) * 3)], 0)
    def dagp(t): u, r, th = D(t['P']); y = u * D.L; k = value(t); c = tone(k, 'ribbon'); c = mix(c, tone(k, 'black'), (y > .252) * (y < .336)); return mix(c, gold(t), np.maximum.reduce([y < .046, (y > .214) * (y < .2525), y > .3355]) * 1.)
    lo, hi = around([d0, d1], .065); add('dagger', dag, lo, hi, 390, Wt(Hips=.55, Spine=.45), dagp, h=.0044, stuff=dict(ribbon='leather', black='leather'))

def head(K):
    J, HC, H, hk, add, Wt, value, metal, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal, K.up, K.py; gold = metal('gilt'); wH = Wt(Head=1)
    # ------------------------------------------------------------ the mask: a linen bag cut to his head, drawn together in front into a snout. All in shares of his head, from its middle
    SN = A([0, -.064, .176])   # the end of the snout, where the tube is tied on
    def win(q): x = np.abs(q[:, 0]); return np.maximum(np.abs(x - .0455 - .04 * (q[:, 1] - .010)) - .0285, np.abs(q[:, 1] - .008 + .10 * (x - .045)) - .0165)   # the panes: below 0 inside them
    def folds(q):
        x, y, z = q.T; r = np.hypot(x, y + .040); rad = np.sin(np.arctan2(x, -(y + .040)) * 11 + 1.5 * np.sin(r * 50)) * np.exp(-((r - .045) / .030) ** 2) * (z > .05); sag = np.sin(y * 120 + 30 * np.abs(x) + 2 * np.sin(x * 40)) * sst(-.050, -.100, y); return .0024 * rad + .0026 * sag
    def sack(P):
        q = (P - HC) / hk; X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = blend(.05, ell(X, (0, .020, -.002), (.110, .126, .126)), rbox(X, (0, -.066, .040), (.076, .062, .066), .040)); d = blend(.030, d, ell(X, (.050, -.040, .075), (.040, .034, .038))); d = blend(.030, d, cap(X, (0, -.10, .0), (0, -.20, -.01), .080, .078))
        d = blend(.022, d, cap(q, (0, -.006, .112), (0, -.040, .146), .018, .029), cap(q, (0, -.040, .146), SN, .029, .0165)); w = win(q); fr = (z_ := q[:, 2]) > .06
        d = d + folds(q); d = d - np.where(fr, .0042 * sst(.0105, .0080, w), 0) + np.where(fr, .0070 * sst(.0012, -.0012, w), 0); return d * hk * .9
    def sackp(t):
        q = (t['P'] - HC) / hk; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = z > .06; k = value(t) + .05; k = k + .05 * np.exp(-((y + .03) / .05) ** 2); c = tone(k, 'gauze'); c = mix(c, c * [.80, .68, .56], .55 * sst(.45, .8, noise(t['P'], 16)) + .35 * sst(-.02, -.10, y)); w = win(q); patch = fr * sst(.0100, .0085, w)
        c = mix(c, tone(k - .16, 'leather') * [.80, .78, .76], patch); c = mix(c, c * [.5, .42, .40], .8 * fr * np.exp(-((w - .0102) / .0014) ** 2)); st = fr * sst(.0016, .0008, np.abs(w - .0070)) * (np.sin((q[:, 0] + q[:, 1]) * 1500) > -.1); c = mix(c, tone(k + .22, 'gauze'), .85 * st)
        gl = fr * sst(-.0006, -.0018, w); g = tone(.16 + .55 * np.exp(-(((q[:, 0] - .0455 * np.sign(q[:, 0]) + .008) + .7 * (y - .012)) / .0055) ** 2) + .22 * sst(.000, .022, y), 'teal'); c = mix(c, g, gl); c = glow(c, .95 * gl)
        se = fr * (w > .011) * np.maximum(sst(.0017, .0008, np.abs(q[:, 0])) * (y > -.005), sst(.0017, .0008, np.abs(y + .085 - .5 * x)) * (x > .03)); return mix(c, c * [.50, .40, .36], .7 * se)
    add('mask', sack, H(-.13, -.22, -.14), H(.13, .15, .215), 1890, Wt(Head=lambda P: sst(HC[1] - .19, HC[1] - .11, P[:, 1]) + .02, Neck=lambda P: sst(HC[1] - .11, HC[1] - .19, P[:, 1])), sackp, h=.0036, res=2.1, stuff=dict(teal='none'), soft=.0035)
    sn = H(*SN); sdir = nrm(A([0, -.45, .9]))
    def tied(P): return np.minimum(np.min([ring(P, sn - sdir * (.010 - .0085 * i), sdir, .0175 * hk, .0052) for i in (0, 1)], 0), np.min([cap(P, sn + [.012 * s, .006, .006], sn + [.030 * s, -.022 + .008 * s, .022], .0042, .0034) for s in (1, -1)], 0))
    add('tie', tied, sn - .05, sn + .05, 240, wH, K.cloth('leather', k0=-.06), h=.0036, res=1.1)
    pg = H(.046, -.082, .112); pn = nrm(A([.45, -.25, .9]))
    def peg(P): q = P - pg; u = q @ pn; r = np.linalg.norm(q - u[:, None] * pn, axis=1); return smax(r - prof(u, [(-.02, .0105), (.012, .0120), (.018, .0155), (.040, .0135)]), np.maximum(-.02 - u, u - .040), .003)
    add('stopper', peg, pg - .05, pg + .05, 170, wH, K.cloth('walnut', k0=.02), h=.0036)
    bg = BAG(J); hose = curve([sn - sdir * .004, sn + sdir * .020, sn + A([.006, -.055, .040]), A([.026, bg[1] + .100, .288]), A([.045, bg[1] + .045, .284]), bg + [0, .004, 0]], 40); HL = np.linalg.norm(np.diff(hose, axis=0), axis=1).sum()
    def tub(P): T, O, D = along(P, hose); r = np.sqrt((O * O).sum(1)); a = np.arctan2(O @ A([1., 0, 0]), np.einsum('ij,ij->i', O, np.cross(D, A([1., 0, 0])))); return T, r, a, T * HL / .0165 + a / (2 * pi)
    def tubf(P): T, r, a, w = tub(P); return (r - .0170 - .0030 * np.abs(np.sin(pi * w)) ** .7) * .85   # linen wound round a wire
    def tubp(t): T, r, a, w = tub(t['P']); k = value(t) + .04; c = tone(k, 'gauze'); return mix(c, c * [.52, .42, .40], .8 * np.exp(-((np.abs((w + .5) % 1 - .5)) / .10) ** 2))
    lo, hi = around(hose, .03); add('hose', tubf, lo, hi, 600, Wt(Head=lambda P: sst(.85, .10, along(P, hose)[0]) + 1e-3, Chest=lambda P: sst(.10, .85, along(P, hose)[0]) * sst(1.02, .9, along(P, hose)[0]), Bag=lambda P: sst(.80, 1.0, along(P, hose)[0])), tubp, h=.0040, res=1.1)
    def bag(P):   # gathered at the neck, widening to a hem. It is soft, and its front moves as he breathes
        q = P - bg; y = -q[:, 1]; a = np.arctan2(q[:, 0], q[:, 2]); w = prof(y, [(-.012, .020), (.006, .0215), (.014, .0175), (.030, .0330), (.085, .0560), (.138, .0620), (.150, .0580)]); fz = prof(y, [(0, 1.), (.03, .80), (.10, .66), (.15, .58)]); r = np.hypot(q[:, 0], q[:, 2] / fz); pl_ = .0035 * np.sin(a * 11 + 2 * np.sin(y * 30)) * sst(.150, .03, y) * sst(.01, .03, y)
        d = smax((r - w - pl_ - .0028 * np.exp(-((y - .139) / .007) ** 2)) * .68, np.maximum(-.012 - y, y - .150), .010); return np.minimum(d, ring(P, bg - [0, .014, 0], (0, 1, 0), .0195, .0050))
    def bagp(t): q = t['P'] - bg; y = -q[:, 1]; k = value(t) + .05; c = tone(k, 'gauze'); c = mix(c, c * [.80, .68, .56], .6 * sst(.45, .8, noise(t['P'], 18))); h_ = np.exp(-((y - .129) / .0022) ** 2); c = mix(c, c * [.5, .4, .38], .8 * h_); return mix(c, tone(k - .05, 'leather'), sst(.0062, .0050, np.abs(y - .014)))
    add('bag', bag, bg - [.085, .17, .075], bg + [.085, .03, .075], 760, Wt(Bag=1, Breath=lambda P: 2.2 * sst(-.035, .035, P[:, 2] - bg[2]) * sst(.01, .07, bg[1] - P[:, 1])), bagp, h=.0044, res=1.25, stuff=dict(gauze='burlap'))
    co = [curve([bg + [.004 * s, -.012, .004], bg + [.055 * s - .01, .060, -.016], A([.125 * s, 1.560 + dy, .135]), A([.120 * s, 1.600 + dy, .05])], 14) for s in (1, -1)]; lo, hi = around(np.vstack(co), .02); add('cords', lambda P: np.min([tube(P, c, [(0, .0046), (1, .0046)]) for c in co], 0), lo, hi, 300, Wt(Chest=1), K.cloth('gauze', k0=-.10), h=.0038, res=.8)
    # ------------------------------------------------------------ the helmet, worn a little forward
    HO = H(0, .016, -.006); RH = turnm(0, .03, 0); hl = lambda P: (P - HO) @ RH / hk
    def shellr(q): return ell(q, (0, .018, -.004), (.134, .150, .156))
    def rim(q): a = np.abs(np.arctan2(q[:, 0], q[:, 2])); return prof(a, [(0, .050), (.75, .048), (1.15, .018), (1.6, -.030), (2.2, -.072), (pi, -.084)])   # the lower edge: over the brow, past the ears, down to the nape
    def arc(q):   # how far outside the outline of the comb: it springs from the brow, stands highest over the crown, and sweeps down to the nape
        y, z = q[:, 1] - .018, q[:, 2] + .004; a = np.arctan2(z, y); return np.hypot(y, z) - 1 / np.sqrt((np.cos(a) / .150) ** 2 + (np.sin(a) / .156) ** 2) - prof(a, [(-2.25, -.030), (-1.95, .004), (-1.55, .050), (-.9, .096), (-.1, .112), (.55, .094), (1.0, .050), (1.30, .006), (1.55, -.030)])
    def helm(P):
        q = hl(P); x = np.abs(q[:, 0]); s = shellr(q); rm = rim(q); an = np.arctan2(q[:, 0], q[:, 2]); d = smax(s, rm - q[:, 1], .004); d = np.minimum(d, rope(s - .001, q[:, 1] - rm, .0062, an * 52)); e = arc(q); base = sst(-.115, 0, e); cm = smax(x - .0155 + .0105 * base, e, .003); cm = np.minimum(cm, np.where(e > -.05, rope(e, x, .0085, np.arctan2(q[:, 1] - .018, q[:, 2]) * 60), 9.)); d = blend(.016, d, np.where(q[:, 1] > rm - .006, cm, 9.)); kx = np.sign(q[:, 0]); g, s2 = keys_((q[:, 2] + .012) * -kx, q[:, 1] - .050, .92); d = d - .0042 * np.maximum(sst(.0014, -.0010, g), sst(.0014, -.0010, s2)) * (x > .06) * (s < .02); return d * hk
    def helmp(t):
        P = t['P']; q = hl(P); x = np.abs(q[:, 0]); k = value(t); c = metal('blued', k0=.03)(t); e = arc(q); rm = rim(q); s = shellr(q); top = sst(-.011, -.006, e) * (x < .02); ed = np.maximum(sst(.0100, .006, np.abs(q[:, 1] - rm)) * (s > -.012), top); c = roped(c, k, np.where(top > 0, np.arctan2(q[:, 1] - .018, q[:, 2]) * 60 + 180 * q[:, 0], np.arctan2(q[:, 0], q[:, 2]) * 52 + 200 * (q[:, 1] - rm)), ed)
        ln = np.maximum(sst(.0030, .0018, np.abs(q[:, 1] - rm - .0165)) * (s > -.01) * (s < .006), sst(.0030, .0018, np.abs(e + .0210)) * (x < .022) * (s > .004)); g, s2 = keys_((q[:, 2] + .012) * -np.sign(q[:, 0]), q[:, 1] - .050, .92); on = (x > .06) * (s < .02); a_, b_ = sst(.0012, -.0008, g) * on, sst(.0012, -.0008, s2) * on; c = mix(c, c * [.40, .38, .50], .7 * on * np.exp(-(np.maximum(np.minimum(g, s2), 0) / .0028) ** 2)); c = mix(c, tone(k + .22, 'steel'), b_); return dark(mix(mix(c, metal('gold', k0=.10)(t), a_), metal('gilt', k0=.10)(t), ln), ln, .45)
    add('helmet', helm, HO - A([.165, .125, .245]) * hk, HO + A([.165, .30, .225]) * hk, 2400, wH, helmp, h=.0048, res=1.7)
    def nap(P): q = hl(P); a = np.abs(np.arctan2(q[:, 0], q[:, 2])); return q, a, np.hypot(q[:, 0], q[:, 2]), q[:, 1]
    def nape(P):   # two plates that flare out over the ruff behind
        q, a, r, y = nap(P); d = np.full(len(P), 9.)
        for y0, r0, r1, h_ in ((-.060, .128, .158, .040), (-.096, .152, .190, .034)): v = (y0 - y) / h_; d = np.minimum(d, smax(np.abs((r - r0 - (r1 - r0) * np.clip(v, 0, 1) ** 1.4) * .75) - .0042 - .0030 * np.exp(-((v - .93) / .10) ** 2), np.maximum(-v, v - 1) * h_, .003))
        return smax(d, (1.62 + .3 * sst(-.09, -.13, y) - a) * .13, .005) * hk
    def napep(t): q, a, r, y = nap(t['P']); k = value(t); c = metal('blued', k0=.02)(t); g = np.hypot((np.abs(a - 2.35) - .55) * .15, y + .086); return dark(mix(c, tone(k + .22 + 7 * (.006 - g), 'gilt'), sst(.0070, .0055, g)), sst(.0085, .0045, g), .4)
    add('nape', nape, HO - A([.20, .145, .205]) * hk, HO + A([.20, -.05, .04]) * hk, 620, Wt(Head=.85, Neck=.15), napep, h=.0046, res=1.1)
    def pk(P): q = hl(P); x = q[:, 0]; return q, x, q[:, 2] - .020, .064 - .95 * np.abs(x) ** 1.7 - .22 * np.maximum(q[:, 2] - .10, 0) + .9 * np.maximum(q[:, 2] - .175, 0) ** 1.5 + .010 * np.exp(-(x / .012) ** 2) * sst(.12, .16, q[:, 2])
    def edge(x, z): return (np.hypot(x / .146, np.maximum(z, 0) / (.204 + .012 * np.exp(-(x / .035) ** 2))) - 1) * .15
    def peak(P): q, x, z, y = pk(P); e = edge(x, z); d = smax(np.abs(q[:, 1] - y) * .8 - .0045, np.maximum(e, -.004 - z), .003); d = smax(d, -(shellr(q) + .012), .004); return np.minimum(d, np.where(z > .0, rope((q[:, 1] - y) * .8, e + .002, .0062, np.arctan2(x, z) * 46), 9.)) * hk
    def peakp(t): q, x, z, y = pk(t['P']); k = value(t); e = edge(x, z); un = t['N'][:, 1] < -.2; c = metal('blued', k0=.04)(t); c = roped(c, k, np.arctan2(x, z) * 46 + 220 * e, sst(-.009, -.005, e)); ln = sst(.0030, .0018, np.abs(e + .0165)) * ~un; c = dark(mix(c, metal('gilt', k0=.06)(t), ln), ln, .45); return np.where(un[:, None], c * .62, c)
    add('peak', peak, HO + A([-.165, -.02, .0]) * hk, HO + A([.165, .10, .250]) * hk, 620, wH, peakp, h=.0044, res=1.25)
    def ck(P): q = hl(P); return q, np.abs(q[:, 0]), q[:, 1] + .030, q[:, 2] - .040
    def cheek(P):   # hinged at the temple, curved to the jaw, its foot turned outward over the ruff
        q, x, y, z = ck(P); s = ell(q, (0, -.010, -.004), (.131, .170, .150)); out_ = .018 * sst(-.055, -.095, y); hw = prof(y, [(-.100, .030), (-.070, .040), (-.01, .050), (.045, .046), (.062, .036)]); zc = .012 * sst(.02, -.08, y); b = smax(np.abs(z - zc) - hw, np.maximum(-.098 - y, y - .060), .018); d = smax(np.abs((s - .006 - out_) * .9) - .0048 - .0028 * np.exp(-((b + .006) / .004) ** 2), b, .003)
        bo = np.hypot(y + .016, z - .006); d = d - .0050 * sst(.030, .024, bo) * (np.abs(s) < .03); ho = np.min([np.hypot(y + .016 - a, z - .006 - c) for a, c in ((0, 0), (.0125, 0), (-.0125, 0), (0, .0125), (0, -.0125))], 0); d = smax(d, np.where(s > -.004, .0038 - ho, -1.), .0015); return np.where(x > .03, d, 9.) * hk
    def cheekp(t):
        q, x, y, z = ck(t['P']); k = value(t); c = metal('blued', k0=.02)(t); ho = np.min([np.hypot(y + .016 - a, z - .006 - b) for a, b in ((0, 0), (.0125, 0), (-.0125, 0), (0, .0125), (0, -.0125))], 0); c = mix(c, A([.02, .02, .04]), sst(.0046, .0036, ho)); bo = np.hypot(y + .016, z - .006); ln = sst(.0024, .0013, np.abs(bo - .0265)); c = mix(c, metal('gilt', k0=.06)(t), ln)
        for a, b in ((.046, -.020), (.046, .022), (-.072, .012)): r = np.hypot(y - a, z - b); c = dark(mix(c, tone(k + .20 + 7 * (.006 - r), 'gilt'), sst(.0068, .0054, r)), sst(.0085, .0045, r), .4)
        return c
    add('cheeks', cheek, HO - A([.165, .150, .06]) * hk, HO + A([.165, .055, .12]) * hk, 760, wH, cheekp, h=.0042, res=1.3)
    add('pivots', lambda P: np.min([ell(hl(P) * [s, 1, 1], (.1325, .046, .056), (.0100, .0125, .0125)) * hk for s in (1, -1)], 0), HO - A([.165, -.02, -.03]) * hk, HO + A([.165, .07, .08]) * hk, 160, wH, gold, h=.0036)

def slashes(th, t, n, off, t0, t1, wide=.20):
    "silk cut in strips: each slash is a long leaf. Gives how deep in the slash a place is (1 inside), how full the strip is there, and its piped edge"
    u = (th / (2 * pi) * n + off) % 1; s = np.abs(u - .5) * 2; c, h = (t0 + t1) / 2, (t1 - t0) / 2; w = wide * np.clip(1 - ((t - c) / h) ** 2, 0, 1) ** .6; e = 1 - s - w; return sst(.035, -.035, e) * (w > .02), np.sqrt(np.clip(1 - s * s * .88, 0, 1)), np.exp(-((e - .060) / .035) ** 2) * (w > .03), np.floor(th / (2 * pi) * n + off)

GL = [(-.20, .056), (-.10, .061), (.02, .0655), (.22, .0670), (.55, .0590), (.88, .0530), (1.0, .0545)]   # how thick his gloved forearm is
def arms(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; gold = metal('gilt')
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); ua, fa = 'UpperArm_' + s, 'Forearm_' + s
        # a narrow wing of loops at the shoulder, then a close sleeve, slit so that the red shows when he moves
        def rl(P, U=U): t, r, th = U(P); return t, r, th, slashes(th, 0 * t, 11, .2, -1, 1, .25)
        def roll(P, rl=rl, U=U): t, r, th, (c, b, e, _) = rl(P); return (np.hypot((r - .090) * .80, (t + .045) * U.L * 1.05) - .0195 - .0050 * (b - .75) + .007 * c - .0018 * e) * .75
        def rollp(t, rl=rl): u, r, th, (c, b, e, _) = rl(t['P']); k = value(t); q = tone(k, 'sleeve'); q = mix(q, tone(k + .06, 'piping'), .75 * sst(.5, .9, e)); return dark(mix(q, tone(k * .9 - .03, 'lining'), c), c, .4)
        lo, hi = around([U.at(-.045)], .145); add('roll' + s, roll, lo, hi, 760, Wt(Chest=lambda P, U=U: .55 * sst(.10, -.25, U(P)[0]) + .1, **{ua: .6}), rollp, h=.0048)
        PR = [(-.22, .055), (-.05, .094), (.14, .0910), (.38, .0855), (.64, .0780), (.84, .0735), (.95, .0735), (1.04, .0745), (1.10, .065)]
        def sv(P, U=U, x=x): t, r, th = U(P); return t, r, th, slashes(th + .25 * np.sin(t * 3) * x, t, 6, .1, .14, .80, .17)
        def sleeve(P, sv=sv, U=U): t, r, th, (c, b, e, _) = sv(P); R = prof(t, PR); g = sst(.66, .86, t); return smax((r - R * (1 + .05 * (b - .75)) + .0075 * c - .0024 * e - .0030 * np.sin(t * 46 + 2.2 * np.sin(th - .9 * x)) * g * sst(1.02, .94, t) - .006 * (noise(P, 26) - .5)) * .66, np.maximum(-.24 - t, t - 1.07) * U.L, .016)
        def sleevep(t, sv=sv): u, r, th, (c, b, e, _) = sv(t['P']); k = value(t); q = tone(k, 'sleeve'); q = mix(q, tone(k + .06, 'piping'), .8 * sst(.5, .9, e)); q = dark(mix(q, tone(k * .9 - .02, 'lining'), c), c, .45); bd = sst(.965, .975, u); return dark(mix(q, tone(k + .03, 'band'), bd), bd, .45)
        lo, hi = around([U.at(-.25), U.at(1.08)], .135); add('sleeve' + s, sleeve, lo, hi, 1150, Wt(**{ua: lambda P, U=U: 1 - .55 * sst(.80, 1.08, U(P)[0]), fa: lambda P, U=U: .55 * sst(.80, 1.08, U(P)[0]), 'Chest': lambda P, U=U: .5 * sst(.10, -.25, U(P)[0])}), sleevep, h=.0052, res=1.1)
        # long gloves of kid, up under the sleeve
        def gl(P, F=F, x=x):
            t, r, th = F(P); w = np.sin(t * 24 + 1.6 * np.sin(th + .6 * x)) * (sst(.45, .10, t) + .7 * sst(.72, .95, t)) + .5 * np.sin(t * 13 + 2 * np.sin(th * 2)); R = prof(t, GL); return smax((r - R - .0036 * w ) * .8, np.maximum(-.185 - t, t - 1.0) * F.L, .030)
        def glp(t, F=F, x=x): u, r, th = F(t['P']); k = value(t) + .02; c = tone(k, 'kid'); c = mix(c, c * [.80, .70, .66], .5 * sst(.5, .8, noise(t['P'], 15))); se = np.abs(((th - x * 2.2 + pi) % (2 * pi)) - pi) * r; c = mix(c, c * [.55, .48, .52], .8 * sst(.0030, .0016, se)); return mix(c, tone(k + .18, 'kid'), .7 * sst(.0026, .0014, np.abs(se - .0055)) * (np.sin(u * 260) > 0))
        lo, hi = around([F.at(-.2), F.at(1.)], .125); add('glove' + s, gl, lo, hi, 640, Wt(**{fa: lambda P, F=F: sst(-.20, .10, F(P)[0]) + .05, ua: lambda P, F=F: .9 * sst(.10, -.20, F(P)[0])}), glp, h=.0056, res=1.05)
        K.fist(s, x, F, Wr, 'kid', 600)
    # a rosary wound twice round his left wrist, the cross hanging at the back of the hand
    F = Limb(J['elbow'], J['wrist']); bd = []
    for j, (t0, tl) in enumerate(((.77, .035), (.86, -.030))):
        for i in range(19): a = i / 19 * 2 * pi; tt = t0 + tl * np.sin(a + .6); R = prof(A([tt]), GL)[0] + .0075; bd.append(F.at(tt, R * np.sin(a), R * np.cos(a)))
    bd = A(bd); ca = 1.25; n_ = F.at(0, np.sin(ca), np.cos(ca)) - F.a; cc = F.at(.81) + n_ * .0650; cy = F.y; cx = np.cross(cy, n_)
    def ros(P):
        d = np.full(len(P), 9.); near = np.linalg.norm(P - F.at(.815), axis=1) < .14; Q = P[near]; d[near] = np.min([np.linalg.norm(Q - b, axis=1) for b in bd], 0) - .0088; return d
    lo, hi = around(bd, .02); add('beads', ros, lo, hi, 570, Wt(Forearm_L=1), K.cloth('walnut', k0=.06), h=.0036, res=.9, stuff=dict(walnut='none'))
    def cr(P): q = (P - cc) @ np.stack([cx, cy, n_], 1); return smax(np.minimum(np.maximum(np.abs(q[:, 0]) - .0050, np.abs(q[:, 1] - .010) - .034), np.maximum(np.abs(q[:, 0]) - .0195, np.abs(q[:, 1] + .006) - .0050)), np.abs(q[:, 2]) - .0045, .002)
    lo, hi = around([cc], .055); add('cross', cr, lo, hi, 150, Wt(Forearm_L=1), gold, h=.0032)

def legs(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal; gold = metal('gilt')
    BR = [(-.30, .03), (-.16, .100), (.06, .1220), (.24, .1210), (.48, .1075), (.72, .0940), (.86, .0905), (.95, .0925), (1.02, .0910), (1.07, .05)]
    def tuck(P): return K.body(P) + .010 - .13 * sst(1.004, .925, P[:, 1] - K.up)   # above his hips everything stays under the breastplate
    # ------------------------------------------------------------ a plate round the front of the hips, hung from the breastplate, which the thigh plates are buckled to
    TT = Limb(J['thigh'] + A([0, .02, 0]), J['knee']); EY = A([.952, 1.030]) + K.up
    def fa(P):
        th, r = K.sec(P); a = np.abs(th); y = P[:, 1] + .044 * np.exp(-(a / .42) ** 2) - .040 * sst(.80, 1.75, a); M = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); t, q, h = TT(M); leg = q - prof(t, BR) * (1 + .09 * np.clip(-np.cos(h), 0, 1)) - .0120
        return a, y, blend(.06, smax(leg, tuck(P), .02), (r - prof(P[:, 1] - K.up, [(.90, .198), (.96, .195), (1.00, .189), (1.04, .178)])) * .8)
    def fauld(P):
        a, y, s_ = fa(P); e = smax(np.maximum(EY[0] - y, y - EY[1]), (a - 1.55) * .19, .030); q = np.abs(s_) - .0042
        return np.minimum(smax(q, e, .003), np.where(y < EY[0] + .05, rope(s_ - .0015, e + .001, .0066, a * 46), 9.))
    def fauldp(t):
        a, y, s_ = fa(t['P']); k = value(t); c = metal('blued', k0=.03)(t); e = np.where(y > EY[1] - .03, 1., y - EY[0]); ln = sst(.0034, .0020, np.abs(e - .0185)); c = roped(c, k, a * 46, sst(.0085, .0045, e)); c = dark(mix(c, metal('gilt')(t), ln), ln, .4)
        return c
    def fleg(x): return lambda P: sst(-.12, .28, TT(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1))[0]) * sst(-.05, .05, P[:, 0] * x) * .8 + 1e-4
    lo, hi = A([-.29, EY[0] - .06, -.06]), A([.29, EY[1] + .05, .23]); add('fauld', fauld, lo, hi, 760, Wt(Hips=lambda P: 1 - fleg(1)(P) - fleg(-1)(P), Thigh_L=fleg(1), Thigh_R=fleg(-1)), fauldp, h=.0042, res=1.1)
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        AC, n = .68 * x, 5; TE = A([.00, .17, .27, .37, .47, .69])   # the thigh plates: the middle of them, and where each of the five ends
        def off(th, AC=AC): return (th - AC + pi) % (2 * pi) - pi
        def wide(t): return prof(t, [(-.10, 1.16), (.20, 1.18), (.45, 1.10)])
        def under(t, a): return sst(1.16, .98, np.abs(a) / wide(t)) * sst(.71, .62, t)   # the cloth lies flat beneath them
        def full(t, th, x=x): return prof(t, BR) * (1 - .10 * np.clip(-np.sin(th) * x, 0, 1) * sst(-.1, .1, t)) * (1 + .09 * np.clip(-np.cos(th), 0, 1) * sst(.55, .10, t))
        def bv(P, T=T): t, r, th = T(P); return t, r, th, slashes(th, t, 7, .5, .06, .80, .15)
        def breech(P, bv=bv, T=T, full=full, off=off, under=under, x=x): t, r, th, (c, b, e, _) = bv(P); u = under(t, off(th)); return smax((r - full(t, th) * (1 + .05 * (b - .75)) + .0080 * c * (1 - u) + .0060 * u - .0024 * e - .0017 * np.sin(t * 44 + 3.4 * np.sin(th + .5 * x)) * sst(.70, .88, t) * sst(1.00, .93, t) - .005 * (noise(P, 22) - .5)) * .70, np.maximum(np.maximum(-.30 - t, t - 1.05) * T.L, tuck(P)), .012)
        def breechp(t, bv=bv): u, r, th, (c, b, e, i) = bv(t['P']); k = value(t); q = tone(k, 'trunk'); q = mix(q, tone(k + .04, 'piping'), .8 * sst(.5, .9, e)); q = dark(mix(q, tone(k * .9 - .02, 'lining'), c), c, .45); bd = sst(.955, .965, u); return dark(mix(q, tone(k + .02, 'band'), bd), bd, .45)
        lo, hi = around([T.at(-.3), T.at(1.07)], .165); add('breech' + s, breech, lo, hi, 1250, Wt(**{'Hips': lambda P, T=T: sst(.28, -.12, T(P)[0]), th_: lambda P, T=T: sst(-.12, .28, T(P)[0]) + .02, sh_: lambda P, T=T: .5 * sst(.84, 1.06, T(P)[0])}), breechp, h=.0056, res=1.05)
        # ---- five plates over the front and outside of the thigh, as close as the cloth, each slid under the one above it. The last is the deepest and round as a tongue
        def tas(P, T=T, full=full, off=off): t, r, th = T(P); return t, r, off(th), full(t, th) + .0075 + .004 * sst(.45, .65, t)
        def rim(t, a, wide=wide):   # below 0 inside their outline
            A_, B = np.abs(a) / wide(t), np.maximum(t - .44, 0) / (TE[-1] - .44); return ((A_ ** 2.6 + B ** 2.6) ** (1 / 2.6) - 1) * .125
        def tasset(P, tas=tas, rim=rim):
            t, r, a, R = tas(P); d = np.full(len(P), 9.); e = rim(t, a)
            for i in range(n):
                t0, t1 = TE[i] - .030, TE[i + 1] + (0 if i == n - 1 else .012 * np.cos(a * 1.4)); v = np.clip((t - t0) / (t1 - t0), 0, 1); R1 = R + .0042 * v ** 1.5 - .0016 + .0022 * np.sin(pi * v)
                q = np.abs((r - R1) * .88) - .0036 - .0022 * np.exp(-(((t - t1) * T.L + .006) / .0045) ** 2) * (i < n - 1); d = np.minimum(d, smax(q, np.maximum(np.maximum(t0 - t, t - t1) * T.L, e), .003))
            return np.minimum(d, np.where(t > TE[-2] - .02, rope((r - R - .0022) * .88, e + .001, .0062, a * 44 - np.sign(a) * t * 130), 9.))
        def tassetp(t, tas=tas, rim=rim, T=T):
            u, r, a, R = tas(t['P']); k = value(t); c = metal('blued', k0=.03)(t); e = rim(u, a); i = np.clip(np.searchsorted(TE, u) - 1, 0, n - 1); c = mix(c, c * [.35, .35, .45], .75 * np.exp(-((u - TE[np.clip(i, 1, n - 1)] - .020) * T.L / .005) ** 2) * (i > 0))
            ln = sst(.0034, .0020, np.abs(e + .0165)); rp = sst(-.0075, -.0040, e) * (u > TE[-2] - .01); c = roped(c, k, a * 44 - np.sign(a) * u * 130, rp); c = dark(mix(c, metal('gilt')(t), ln), ln, .4)
            g = np.hypot((np.abs(a) - np.where(i == n - 1, .70, wide(u) - .24)) * r, (u - TE[i] - .062) * T.L); m = sst(.0074, .0058, g); c = dark(mix(c, tone(k + .22 + 6 * (.0065 - g), 'gilt'), m), sst(.0094, .0046, g), .4)
            inn = (t['N'] * (t['P'] - T.at(0) - T.y * ((t['P'] - T.a) @ T.y)[:, None])).sum(1) < 0; return np.where(inn[:, None], tone(k - .2, 'leather'), c)
        cloth_ = {'Hips': lambda P, T=T: sst(.28, -.12, T(P)[0]), th_: lambda P, T=T: sst(-.12, .28, T(P)[0]) + .02}   # they bend as the cloth under them does
        lo, hi = around([T.at(-.04), T.at(.71)], .160); add('tasset' + s, tasset, lo, hi, 1080, Wt(**cloth_), tassetp, h=.0044, res=1.1)
        # ---- two straps to each, buckled to the plate at his waist
        def straps(P, T=T, tas=tas):
            t, r, a, R = tas(P); d = np.full(len(P), 9.)
            for c in (-.46, .46):
                w = (a - c) * r; d = np.minimum(d, smax(np.abs((r - R - .0125) * .9) - .0040, np.maximum(np.abs(w) - .0125, np.maximum(.02 - t, t - .215) * T.L), .003)); q = np.maximum(np.abs(w) - .0165, np.abs(t - .135) * T.L - .0140); d = np.minimum(d, np.hypot(np.abs(q + .0030), (r - R - .0185) * .9) - .0038)
            return d
        def strapsp(t, tas=tas, T=T): u, r, a, R = tas(t['P']); w = np.minimum(np.abs(a - .46), np.abs(a + .46)) * r; q = np.maximum(w - .0165, np.abs(u - .135) * T.L - .0140); return mix(K.cloth('leather', k0=-.02)(t), gold(t), (q > -.0070) * (np.abs(u - .135) * T.L < .019) * ((r - R) > .0155))
        lo, hi = around([T.at(.01), T.at(.22)], .165); add('hangers' + s, straps, lo, hi, 420, Wt(**cloth_), strapsp, h=.0040)
        # ---- a plain strap buckled under the knee
        GT = .055; bk = 1.15 * x
        def garter(P, Q=Q, bk=bk): t, r, th = Q(P); y = (t - GT) * Q.L; w = ((th - bk + pi) % (2 * pi) - pi) * r; d = smax(np.abs(r - .0820 - .0016 * np.exp(-((np.abs(y) - .010) / .003) ** 2)) - .0052, np.abs(y) - .0135, .004); q = np.maximum(np.abs(w) - .0165, np.abs(y) - .0175); return np.minimum(d, np.hypot(np.abs(q + .0032), (r - .0890) * .9) - .0042)
        def garterp(t, Q=Q, bk=bk): u, r, th = Q(t['P']); y = (u - GT) * Q.L; w = ((th - bk + pi) % (2 * pi) - pi) * r; q = np.maximum(np.abs(w) - .0165, np.abs(y) - .0175); k = value(t); return mix(mix(tone(k, 'leather'), tone(k + .2, 'leather'), .6 * sst(.0024, .0012, np.abs(np.abs(y) - .0095))), gold(t), (q > -.0072) * (q < .006) * (r > .0865))
        lo, hi = around([Q.at(GT)], .105); add('garter' + s, garter, lo, hi, 360, Wt(**{sh_: 1}), garterp, h=.0044)
        def calf(P, Q=Q, x=x):
            t, r, th = Q(P); R = prof(t, [(-.10, .050), (-.03, .066), (.02, .0755), (.14, .0740), (.32, .0795), (.55, .0670), (.80, .0540), (1.0, .0520), (1.15, .052)]); R = R * (1 + .17 * np.clip(-np.cos(th - .25 * x), 0, 1) * np.exp(-((t - .30) / .22) ** 2) - .05 * np.clip(np.cos(th), 0, 1) * np.exp(-((t - .4) / .3) ** 2)); w = np.sin(t * 34 + 1.8 * np.sin(th + x)) * (sst(.74, .96, t) + .5 * sst(.20, .08, t)); return smax((r - R - .0030 * w) * .85, np.maximum(t - 1.12, -.05 - t) * Q.L, .01)
        def calfp(t, Q=Q, x=x): u, r, th = Q(t['P']); k = value(t) + .01; c = tone(k, 'hose'); a = np.abs(((th - x * 1.45 + pi) % (2 * pi)) - pi) * r; w = np.where(u > .60, np.abs(a), np.abs(np.abs(a) + (u - .565) * Q.L * .5 - .007) + .004 * (u < .50)); cl = sst(.0034, .0020, w) * (u > .50); return mix(c, tone(k + .10, 'band'), np.clip(cl, 0, 1) * .9)   # a clock: gold thread sewn up the outside of the ankle
        lo, hi = around([Q.at(-.12), Q.at(1.14)], .125); add('calf' + s, calf, lo, hi, 620, Wt(**{sh_: lambda P, Q=Q: sst(1.10, .90, Q(P)[0]) + .05, ft: lambda P, Q=Q: sst(.90, 1.10, Q(P)[0])}), calfp, h=.0060)
        # ---- latchet shoes: open at the sides, two straps tied over a long tongue, a low heel
        fo = A([An[0], 0, An[2]]); tu = nrm(A([.16 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu) * x
        def fl(P, fo=fo, tu=tu, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu
        def shoe(P, fl=fl):
            a, y, z = fl(P); y = y - .020; w = prof(z, [(-.085, .042), (-.02, .053), (.08, .064), (.165, .067), (.220, .056), (.250, .034)]); hg = prof(z, [(-.09, .098), (0, .106), (.07, .096), (.14, .076), (.21, .058), (.25, .036)]); X = np.stack([(a + .004) / w, np.maximum(y, -.03) / hg, (z - .080) / .172], 1); f = (np.sum(np.abs(X) ** 2.7, 1) ** (1 / 2.7) - 1) * .050; side = np.hypot((y - .070) / .030, (z - .010) / .034) - 1; f = f + .008 * sst(.15, -.15, side) * (np.abs(a) > .02) - .0025 * np.sin(z * 95) * np.exp(-((z - .120) / .025) ** 2) * (y > .04)
            d = smax(f, -y - .004, .004); tg = smax(smax(np.abs(f) - .006, np.abs(a) - .030, .004), np.maximum(.040 - z, z - .125), .004); q = np.stack([a, y, z], 1); tong = cap(q * [.55, 1, 1], (0, .094, .066), (0, .142, .052), .0155, .0150); st_ = smax(smax(np.abs(f - .0035) - .0055, np.abs(z - .046 - .32 * (y - .09)) - .0125, .003), .045 - y, .003); d = np.min([d, st_, tong], 0)
            for k in (1, -1): d = np.minimum(d, np.minimum(ring(q, (k * .019, .117, .074), (.3 * k, .7, .6), .0135, .0048, 1.5), cap(q, (k * .004, .114, .074), (k * .030, .094, .098), .0052, .0060)))
            sole = smax(f - .0070, np.maximum(y - .006, -y - .020), .003); sole = smax(sole, -np.maximum(np.abs(z - .010) - .024, y + .004), .003); return smax(np.minimum(d, sole), -(y + .020), .003)
        def shoep(t, fl=fl):
            a, y, z = fl(t['P']); k = value(t) + .03; y = y - .020; c = tone(k, 'shoe'); c = mix(c, c * [.78, .68, .66], .5 * sst(.05, .0, y + .04 * (noise(t['P'], 20) - .5))); side = np.hypot((y - .070) / .030, (z - .010) / .034) - 1; op = sst(.05, -.10, side) * (np.abs(a) > .02); c = dark(mix(c, tone(k - .06, 'hose'), op), op, .5); bow = (y > .103) * (np.abs(z - .078) < .032) * (y + .0 * a > .088 + .0 * z) * (np.hypot(a * .55, y - .12) < .05) * (z > .063); c = mix(c, tone(k + .04, 'ribbon'), bow * 1.); return mix(c, tone(k - .20, 'leather'), sst(.0070, .0045, y))
        lo, hi = around([fo - tu * .09, fo + tu * .255, fo + [0, .17, 0]], .075); lo[1] = -.0215; add('shoe' + s, shoe, lo, hi, 800, Wt(**{ft: 1}), shoep, h=.0046, res=1.05)

def musket(K):
    "+Y toward the muzzles, +X up, his right is -Z. The right hand holds it at 0, the left at .50"
    add, value, metal = K.add, K.value, K.metal; hb = K.Wt(Weapon=1); gold, steel = metal('gilt'), metal('steel', k0=-.10); UPB, LOB = .0660, .0215; END = 1.220
    def stock(P):
        X, Y, Z = P.T; ax = prof(Y, [(-.44, -.082), (-.30, -.072), (-.14, -.038), (-.02, -.014), (.08, -.006), (.20, -.002), (.40, -.004), (1.0, -.006)]); hx = prof(Y, [(-.44, .086), (-.36, .078), (-.20, .050), (-.06, .029), (.01, .027), (.08, .036), (.34, .036), (.44, .030), (1., .026)]); hz = prof(Y, [(-.44, .032), (-.25, .029), (-.02, .0245), (.06, .030), (.36, .031), (.46, .0275), (1., .0250)])
        q = (np.abs((X - ax) / hx) ** 2.5 + np.abs(Z / hz) ** 2.5) ** (1 / 2.5); d = (q - 1) * np.minimum(hx, hz) * .9; d = smax(d, np.maximum(-.440 - Y + .35 * (X + .08) ** 2 * 4, Y - .985), .008); return d + .0016 * np.sin(Y * 30) * (Y < -.1)
    def spiral(X, Y, cx, cy, r0, tn, a0, f): r = np.hypot(X - cx, Y - cy); an = (np.arctan2(X - cx, Y - cy) * f - a0) / (2 * pi); return np.where(r < r0, np.abs(((r / r0 * tn - an + .5) % 1) - .5) / tn * r0, 9)
    def stockp(t):
        X, Y, Z = t['P'].T; k = value(t) + .05 + .05 * np.sin(Y * 50 + X * 80 + 4 * noise(t['P'] * [1, .3, 1], 14)); c = tone(k, 'walnut'); s_ = np.abs(Z) > .013; w = np.full(len(k), 9.)
        for a in ((-.090, -.300, .050, 2.1, 0, 1), (-.056, -.205, .030, 1.6, 2, -1), (-.128, -.385, .024, 1.3, 1, -1), (-.040, -.385, .026, 1.4, 3, 1), (-.036, -.125, .019, 1.3, 0, 1)): w = np.minimum(w, spiral(X, Y, *a))
        w = np.minimum(w, np.where((Y > .40) & (Y < .96), np.abs(X + .010 - .0085 * np.sin(Y * 44)), 9)); lf = np.where((Y > .40) & (Y < .96), np.hypot(((Y * 44 / pi) % 1 - .5) * pi / 44, X + .010 + .0085 * np.sign(np.sin(Y * 44)) * -.3) , 9.); m = s_ * np.maximum(sst(.0034, .0018, w), sst(.0060, .0045, lf)); c = dark(mix(c, tone(k + .30, 'bone'), m), m, .35); pl = Y < -.418; c = mix(c, tone(k + .16, 'bone'), pl * 1.); ln = sst(.003, .0018, np.abs(Y + .408)); return mix(c, tone(k + .30, 'bone'), ln)
    add('stock', stock, (-.20, -.46, -.05), (.06, 1.00, .05), 1000, hb, stockp, h=(.0046, .0065, .0042), group=1, res=1.25)
    def one(P, x, y0, y1):
        X, Y, Z = P[:, 0] - x, P[:, 1], P[:, 2]; r, th = np.hypot(X, Z), np.arctan2(X, Z); R = prof(Y, [(.03, .0265), (.40, .0250), (.46, .0222), (1.12, .0200), (1.16, .0225), (1.20, .0245), (1.22, .0240)]) * np.where(Y < .43, poly(th, 8, 1.), 1.) + .0032 * (np.exp(-((Y - .44) / .008) ** 4) + np.exp(-((Y - 1.13) / .007) ** 4)); d = smax((r - R) * .92, np.maximum(y0 - Y, Y - y1), .003); return smax(d, -np.maximum(r - .0128, y1 - .09 - Y), .002)
    def barrels(P):
        d = np.minimum(one(P, UPB, .030, END), one(P, LOB, .060, END)); X, Y, Z = P.T; rib = smax(np.abs(Z) - .0060, np.maximum(np.abs(X - (UPB + LOB) / 2) - .016, np.maximum(.45 - Y, Y - END + .012)), .002); tang = rbox(P, (UPB + .006, .020, 0), (.010, .045, .010), .004); sight = np.minimum(smax(rbox(P, (UPB + .032, .415, 0), (.010, .007, .010), .002), -rbox(P, (UPB + .044, .415, 0), (.008, .02, .0028), .001), .001), rbox(P, (UPB + .030, 1.185, 0), (.011, .010, .0032), .002)); return np.minimum(np.minimum(d, rib), np.minimum(tang, sight))
    def barp(t):
        X, Y, Z = t['P'].T; c = metal('blued', k0=.10)(t); r1, r2 = np.hypot(X - UPB, Z), np.hypot(X - LOB, Z); g = np.maximum.reduce([np.abs(Y - .44) < .0105, np.abs(Y - 1.13) < .0095, Y > 1.190, (X > UPB + .024) * (Y > 1.17)]) * 1.; k = value(t); v = np.abs(Z) - .006 * np.sin(Y * 90); et = (Y > .20) * (Y < .41) * (X > UPB) * sst(.0022, .0012, np.abs(v - .004)); g = np.maximum(g, .9 * et); c = dark(mix(c, gold(t), g), g, .4); return mix(c, A([.03, .02, .05]), (np.minimum(r1, r2) < .0138) * (Y > 1.10))
    add('barrels', barrels, (-.035, .01, -.045), (.118, 1.235, .045), 1100, hb, barp, h=(.0042, .0072, .0042), group=1, res=1.15)
    def bands(P):   # brass bands that hold barrels and stock together, and the ramrod below
        X, Y, Z = P.T; q = (np.abs((X - .0285) / .0640) ** 2.6 + np.abs(Z / .0305) ** 2.6) ** (1 / 2.6); d = np.full(len(P), 9.)
        for y, w in ((.545, .010), (.760, .010), (.965, .022)): d = np.minimum(d, smax((q - 1) * .030, np.abs(Y - y) - w, .003) - .0010 * np.cos((Y - y) * 500))
        return np.min([d, cap(P, (-.0355, .440, 0), (-.0330, 1.090, 0), .0062, .0062), smax(np.hypot(X + .033, Z) - .0095, np.abs(Y - 1.095) - .014, .003)], 0)
    add('bands', bands, (-.055, .42, -.04), (.108, 1.12, .04), 480, hb, lambda t: np.where((t['P'][:, 0] < -.0265)[:, None] & (np.min([np.abs(t['P'][:, 1] - y) for y in (.545, .760, .965, 1.095)], 0) > .023)[:, None], K.cloth('wood')(t), gold(t)), h=(.0042, .0060, .0042), group=1)
    # ------------------------------------------------------------ the two wheel locks on one long plate, the first a hand's breadth behind the second
    WH = [d[1] - .062 for d in DOG]; ZP = -.0325
    def plate(P):
        X, Y, Z = P.T; h_ = .0235 + .0060 * sum(np.exp(-((Y - w) / .030) ** 2) for w in WH); d = smax(smax(np.abs(X + .002) - h_, np.maximum(.050 - Y, Y - .400 + .5 * np.abs(X + .002)), .010), np.abs(Z - ZP) - .0065, .003)
        for w in WH:
            r = np.hypot(X + .004, Y - w); z = -(Z - ZP); d = np.minimum(d, smax(r - .0335, np.abs(z - .009) - .0060 - .0035 * sst(.032, .020, r), .003)); d = np.minimum(d, np.hypot(r - .0345, z - .010) - .0062); d = np.minimum(d, smax(np.maximum(np.abs(X + .004), np.abs(Y - w)) - .0070, np.abs(z - .020) - .011, .002))   # the wheel, its cover's rim, the square end that the key turns
            pan = rbox(P, (.0350, w + .004, ZP - .012), (.0085, .0220, .0140), .004); pan = smax(pan, -ell(P, (.0450, w + .004, ZP - .013), (.0085, .0155, .0090)), .002); d = np.minimum(d, pan)
        for p in DOG: d = np.minimum(d, smax(np.hypot(X - p[0], Y - p[1]) - .0135, np.abs(Z - ZP + .006) - .0085, .003))   # where the dogs turn
        sp = curve([(-.016, WH[1] + .060, ZP - .009), (-.020, WH[1] + .100, ZP - .010), (-.004, WH[1] + .135, ZP - .010), (.008, WH[1] + .095, ZP - .010)], 14); d = np.minimum(d, tube(P, sp, [(0, .0048), (.6, .0062), (1, .0040)]))
        g = curve([(-.030, -.005, 0), (-.066, .030, 0), (-.074, .100, 0), (-.068, .165, 0), (-.034, .215, 0)], 18); T, O, D = along(P, g); d = np.minimum(d, smax(np.abs(O[:, 2]) - .0095, np.sqrt(np.maximum((O * O).sum(1) - O[:, 2] ** 2, 0)) - .0045, .003))
        for y in (.075, .120): d = np.minimum(d, tube(P, curve([(-.030, y, 0), (-.046, y + .004, 0), (-.060, y - .006, 0)], 8), [(0, .0050), (1, .0040)]))
        return d
    def platep(t):
        X, Y, Z = t['P'].T; c = steel(t); k = value(t); g = np.zeros(len(k)); z = -(Z - ZP)
        for w in WH: r = np.hypot(X + .004, Y - w); a = np.arctan2(X + .004, Y - w); g = np.maximum(g, sst(.0265, .0280, r) * sst(.0425, .0415, r) * (z > .006)); c = mix(c, tone(k - .14 + .12 * np.cos(a * 16) * sst(.008, .012, r), 'steel'), (r < .0265) * (r > .0085) * (z > .006) * 1.)
        for y, x_ in ((.064, 0), (.385, 0), (.212, -.016)): r = np.hypot(X - x_, Y - y); g = np.maximum(g, sst(.0062, .0050, r) * (z > .004))
        return dark(mix(c, gold(t), g), g, .4)
    add('locks', plate, (-.085, -.02, -.075), (.055, .43, .02), 1370, hb, platep, h=.0036, group=1, res=1.35)
    for n_, p in zip('AB', DOG):   # a dog: a curved arm with a jaw that holds the pyrites, and a tail to cock it by. It stands up, and drops on the wheel to fire
        arm = curve([p, p + A([.020, .014, -.003]), p + A([.044, .012, -.004]), p + A([.062, -.006, -.002]), p + A([.066, -.020, 0])], 18); tail = curve([p + A([.040, .013, -.004]), p + A([.060, .021, -.004]), p + A([.078, .034, -.004]), p + A([.090, .050, -.004])], 12)
        def dog(P, p=p, arm=arm, tail=tail): d = np.minimum(tube(P, arm, [(0, .0095), (.5, .0068), (1, .0072)]), tube(P, tail, [(0, .0060), (.7, .0036), (1, .0062)])); d = np.minimum(d, smax(np.hypot(P[:, 0] - p[0], P[:, 1] - p[1]) - .0120, np.abs(P[:, 2] - p[2]) - .0065, .002)); j = p + A([.064, -.030, 0]); d = np.minimum(d, smax(rbox(P, j, (.0125, .0130, .0080), .003), -rbox(P, j - A([0, .006, 0]), (.0055, .0130, .02), .001), .001)); return np.min([d, rbox(P, j - A([0, .012, 0]), (.0068, .0110, .0068), .002), cap(P, j + A([.010, 0, 0]), j + A([.021, .0, 0]), .0038, .0048)], 0)
        def dogp(t, p=p): j = p + A([.064, -.030, 0]); q = t['P'] - j; c = metal('steel', k0=-.04)(t); py_ = (q[:, 1] < -.0110) * (np.abs(q[:, 0]) < .0080); return mix(c, tone(value(t) - .10, 'gilt'), py_ * 1.)
        lo, hi = around([p, p + A([.090, .050, 0]), p + A([.064, -.045, 0])], .022); add('dog' + n_, dog, lo, hi, 420, K.Wt(**{'Dog' + n_: 1}), dogp, h=.0032, group=1, res=1.1)

if __name__ == '__main__': finish('Corvino', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1536, 1024)))
