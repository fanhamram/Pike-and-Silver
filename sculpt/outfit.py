"""Outfits: other clothes for a finished hero, for the player to pick on the first screen. An outfit is the hero's own sculpt with some pieces left out,
some dyed, and new ones put on. It has the hero's bones, so it moves as they do without any animations of its own (see `_wearer` in scripts/figures.gd).
python outfit.py jacques_royal            builds outfits/jacques_royal.py into ../models/jacques_royal.glb
python outfit.py jacques_royal quick      the same with a small texture, for a look in the game

An outfit's file has build(), which starts with dress() and ends by giving back the kit:
    K = dress('jacques', without=['coat', 'cuff*'])      every piece but these. A * stands for anything, so cuff* is both cuffs
    dye(K, ['breech*'], black='azure')                   what was black on these pieces is now painted in azure
    K.add(...)                                           new pieces, as in the hero's own file. Use only the bones the hero has
The new pieces must not change how tall or wide the hero is where it matters: the game gives the outfit the size of the usual look, hat or no hat."""
import fnmatch, importlib, multiprocessing as mp
import common
from common import *
from kratt import tube, turnm
from surface import MATERIAL, FEEL

# colours that outfits share
FEEL['ice'] = (.16, 0); FEEL['snow'] = (.95, 0)
RAMPS.update(snow=['24345e', '5672a8', '8fb0da', 'c2daf0', 'e2f0fb', 'f5fbff', 'ffffff'], ice=['0c2a58', '1c5c9c', '3c9cd4', '78ccf0', 'b4e8fc', 'e4f9ff', 'ffffff'], fir=['04101c', '0a2230', '123c40', '1e5a4c', '35785a', '68a47a', 'b4d8a8'], ember=['5a0c04', 'a82408', 'e84c0c', 'ff8420', 'ffb84c', 'ffe49a', 'ffffff'], berry=['2c0414', '64081c', 'a81020', 'dc2c24', 'f65a38', 'ff9c70', 'ffe0c8'])
MATERIAL.update(snow='snow', ice='ice', fir='leaf', berry='ice', ember='leaf')
RAMPS.update(silver=['23233f', '5a6284', '95a0ba', 'c4ccd8', 'e6eaee', 'f8fafa', 'ffffff'], crimson=['22061a', '520a26', '8c1430', 'be2636', 'de4a44', 'f48a70', 'ffd0b4'], jet=['06050c', '100e18', '1c1a26', '302c3a', '4c4858', '7c788a', 'c0bccc'], royal=['0a0d38', '131c6a', '1a34a0', '2450cc', '3f78e6', '86b2f6', 'd8e8ff'], cream=['4a3a44', '8a7464', 'bca888', 'e0d0ac', 'f4ead0', 'fdf8ea', 'ffffff'])
MATERIAL.update(silver='gold', crimson='wool', jet='felt', royal='wool', cream='linen')

class Names(tuple):
    def __contains__(s, n): return any(fnmatch.fnmatchcase(n, p) for p in s)
def dress(hero, without=(), **S):
    "the hero without these pieces. S: proportions to change, which are best left alone, because the animations were made for them"
    m = importlib.import_module(hero); m.S.update(S); m.S['skip'] = Names(without); K = m.build(); m.S['skip'] = (); K.S = m.S; K.hero = hero; K.kept = 0 if S else {p['name'] for p in K.parts}; K.skip = (); K.py = lambda x, y, z: A([x, y + K.up, z]); return K
def pick(K, names): return [p for p in K.parts if p['name'] in Names(names)]
def dye(K, names, **to):
    "red='azure': what these pieces paint in red is painted in azure. red=('azure', 'damask'): and made of damask"
    to = {a: (b, MATERIAL[b]) if isinstance(b, str) else b for a, b in to.items()}
    for p in pick(K, names):
        def paint(t, old=p['paint']):
            was = {a: RAMPS[a] for a in to}; RAMPS.update({a: now[b[0]] for a, b in to.items()})
            try: return old(t)
            finally: RAMPS.update(was)
        now = {b[0]: RAMPS[b[0]] for b in to.values()}; p['paint'] = paint; p['stuff'] = {**p['stuff'], **{a: b[1] for a, b in to.items()}}
    return K
def drop(K, names): K.parts[:] = [p for p in K.parts if p['name'] not in Names(names)]   # for a piece that was only needed to measure by
def inner(K, part, name, of='f'):
    "a function or a number the hero's file keeps to itself, found through the shape (or the 'paint') of one of its pieces: inner(K, 'shirt', 'body')"
    f = next(p for p in K.parts if p['name'] == part)[of]; return dict(zip(f.__code__.co_freevars, f.__closure__))[name].cell_contents
def over(K, names, f):
    "paints something more on these pieces: f(t, colour) gives the new colour"
    for p in pick(K, names): p['paint'] = lambda t, old=p['paint']: f(t, old(t))
def slim(K, names, by):
    "these pieces that much thinner, to keep them under what is now worn over them. by: a number, or a function of the place"
    for p in pick(K, names): p['f'] = lambda P, old=p['f']: old(P) + (by(P) if callable(by) else by)
def knees(K, names, much=.45):
    "lets the front of a skirt ride on the knee behind it, so that no knee comes through on a long step"
    J = K.J; L, R = K.Wt(Thigh_L=1), K.Wt(Thigh_R=1)
    def g(P):
        th = np.arctan2(P[:, 0], P[:, 2]); return (much * sst(J['thigh'][1] - .02, J['knee'][1] + .08, P[:, 1]) * sst(-.25, .55, np.cos(th)))[:, None], sst(-.45, .45, np.sin(th))[:, None]
    for p in pick(K, names):
        def w(P, old=p['w']): o = old(P); m, l = g(P); return o * (1 - m) + m * (l * L(P) + (1 - l) * R(P))
        p['w'] = w
def sec(P, f=.80): return np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f)   # angle round the body (0 is the front) and how far out
def side(P): X = P.copy(); X[:, 0] = np.abs(X[:, 0]); return X

# ---------------------------------------------------------------- things that many outfits wear
def feather(K, name, pts, wd, col, w, tris=620, h=.0055, tip=None, lean=.30, droop=0., barbs=15.):
    "an ostrich plume along these places: soft barbs in clumps on a pale spine. wd: half its width. tip: another colour toward its end"
    cv = curve(pts, 26); sd = nrm(np.cross(nrm(cv[12] - cv[0]), nrm(cv[-1] - cv[12]))); L = np.linalg.norm(np.diff(cv, axis=0), axis=1).sum()
    def at(P): T, O, D = along(P, cv); s = O @ sd; n = np.einsum('ij,ij->i', O, np.cross(D, sd)); a = np.abs(s) / wd; return T, s, n, a, T * L * barbs - a * 1.1 + .15 * np.sign(s), np.einsum('ij,ij->i', O, D)
    def f(P):
        T, s, n, a, ph, e = at(P); clump = np.abs((ph % 1) - .5) * 2; w_ = wd * prof(T, [(0, .20), (.12, .60), (.45, 1.), (.8, 1.), (1, .72)]) * (1 - .26 * clump ** 3 * sst(.3, .8, a)); th = .013 + .013 * (1 - np.clip(np.abs(s) / w_, 0, 1)) + .006 * (1 - clump ** 2) * sst(.12, .4, a) + .006 * np.exp(-(s / .007) ** 2)
        return (np.sqrt((s / w_) ** 2 + ((n + lean * s * s / wd) / th) ** 2 + (e / .05) ** 2) - 1) * th * .72
    def paint(t):
        T, s, n, a, ph, e = at(t['P']); k = K.value(t) + .04 + .12 * np.cos(ph * 2 * pi) * sst(.1, .5, a) + .05 * np.sin(ph * 6 * pi) * sst(.2, .6, a) - .10 * sst(.35, .05, a) + .10 * sst(.6, 1., a); c = tone(k, col)
        if tip: c = mix(c, tone(k, tip), sst(.55, .85, T + .1 * a))
        return mix(c, tone(k + .24, 'white'), sst(.075, .040, a))
    lo, hi = around(cv, wd * 1.1 + .01); K.add(name, f, lo, hi, tris, w(cv) if callable(w) and getattr(w, 'curve', False) else w, paint, h=h, stuff={'*': 'feather'})
def fur(K, name, pts, r, col, w, tris=900, h=.0062, flat=1., res=1.1, shag=1.):
    "a roll of fur along these places. r: [(share of its length, how thick)]"
    C = curve(pts, 40); big = max(x[1] for x in r)
    def f(P): T, O, D = along(P, C); n = noise(P * [1, .55, 1], 62) - .5; m = noise(P * [1, .6, 1], 170) - .5; return (np.sqrt((O * O).sum(1)) * flat - prof(T, r) - shag * (.016 * n + .007 * m)) * .7
    lo, hi = around(C, big * 1.3 / min(flat, 1) + .02); K.add(name, f, lo, hi, tris, w, lambda t: pelt(K, t, col), h=h, res=res)
def pelt(K, t, col, k0=0.):
    n = .45 * noise(t['P'] * [1, .28, 1], 120) + .55 * noise(t['P'] * [1, .22, 1], 290) - .5; return tone(K.value(t) - .10 + k0 + .36 * n + .12 * sst(-.1, .5, t['cv']), col)
def strip(P, C, up, w, d):
    "a strap along a curve: w is half its width, d half its thickness. up: what its face looks toward. Gives the distance, the share of its length, and the place across it"
    T, O, D = along(P, C); n = nrm(np.broadcast_to(A(up, float), P.shape) if not callable(up) else up(P)); s = np.einsum('ij,ij->i', O, nrm(np.cross(D, n))); o = np.sqrt(np.maximum((O * O).sum(1) - s * s, 0)); return smax(np.abs(s) - w, o - d, .004), T, s
def leg(K, x, lo='thigh', hi='knee', up=.02):
    "along a leg: how far down (0 to 1), how far out, and the angle round it, 0 in front and a quarter turn on the outside. And the Limb"
    L = Limb(K.J[lo] * [x, 1, 1] + [0, up, 0], K.J[hi] * [x, 1, 1])
    def at(P): t, r, th = L(P); return t, r, -th * x
    return at, L
def boot(K, s, x, col='leather', top=.02, wide=.10, cuff=None, trim=None, sole='jet', stuff='leather', tris=900, toe=.19, spur=None):
    "a riding boot from below the knee. top: how far down the shin it begins, wide: its radius there. cuff: another colour for the turned down top"
    Kn, An = K.J['knee'] * [x, 1, 1], K.J['ankle'] * [x, 1, 1]; Q = Limb(Kn, An); fo = A([An[0], 0, An[2]]); tu = nrm(A([.16 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu); m = K.metal(spur or 'steel')
    def fl(P): q = P - fo; return q @ su, q[:, 1], q @ tu
    def f(P):
        t, r, th = Q(P); a, y, z = fl(P); w = np.abs(np.sin(t * 22 + 1.3 * np.sin(th + .6))) ** .8 * (sst(.72, .95, t) + .4 * sst(.4, .1, t)); R = prof(t, [(top - .05, wide), (top + .10, wide * .92)] + [q for q in ((.34, .083), (.72, .060), (1.0, .058), (1.2, .058)) if q[0] > top + .16]) * (1 + .05 * w); d = smax((r - R) * .85, np.maximum(t - 1.12, top - t) * Q.L, .01)
        if cuff: d = np.minimum(d, smax(np.abs(r - prof(t, [(top, wide + .016), (top + .26, wide + .030)]) - .004 * np.sin(th * 5)) * .8 - .008, np.maximum(top - t, t - top - .25 - .03 * np.cos(2 * th)) * Q.L, .006))
        wd = prof(z, [(-.075, .044), (0, .052), (.10, .062), (.17, .060), (toe + .04, .034)]); hg = prof(z, [(-.08, .10), (0, .115), (.08, .092), (.16, .066), (toe + .05, .046)]); X = np.stack([a / wd, np.maximum(y, -.02) / hg, (z - toe * .42) / (toe * .58 + .065)], 1); g = (np.sum(np.abs(X) ** 2.8, 1) ** (1 / 2.8) - 1) * .050; d = blend(.025, d, g)
        d = np.minimum(d, smax(g - .008, y - .020, .004)); d = np.minimum(d, smax(g - .009, np.abs(z - .055 - .3 * (y - .08)) - .020, .004))
        if spur: q = np.stack([a, y, z], 1); d = np.minimum(d, np.minimum(cap(q, (0, .085, -.07), (0, .095, -.125), .008, .006), smax(np.abs(np.hypot(y - .095, z + .135)) - .022, np.abs(a) - .005, .003)))
        return smax(d, -y, .006)
    def paint(t):
        a, y, z = fl(t['P']); u, r, th = Q(t['P']); k = K.value(t) + .03; c = tone(k, col)
        if cuff: o = (r > prof(u, [(top, wide + .006), (top + .26, wide + .020)])) * (u < top + .30); c = mix(c, tone(k + .05, cuff), o)
        if trim: e = sst(.045, .035, np.abs(u - top - (.235 + .03 * np.cos(2 * th) if cuff else .03))) * (r > wide * .9); c = dark(mix(c, tone(k + .1, trim), e), e, .4)
        c = mix(c, tone(k - .12, sole), sst(.022, .018, y)); return mix(c, m(t), (z < -.078) * (np.abs(y - .095) < .035)) if spur else c
    lo, hi = around([Q.at(top - .05), fo - tu * .10, fo + tu * (toe + .06), fo + [0, .17, 0]], wide + .06); lo[1] = -.02; K.add('boots' + s, f, lo, hi, tris, K.Wt(**{'Shin_' + s: lambda P: sst(1.08, .88, Q(P)[0]) + .02, 'Foot_' + s: lambda P: sst(.88, 1.08, Q(P)[0])}), paint, h=.0055, stuff={col: stuff, sole: 'leather', **({cuff: stuff} if cuff else {})})
def snowed(K, names, k0=.0, lo=.25, hi=.60, col='snow'):
    "snow on whatever looks up"
    def f(t, c): up = t['N'][:, 1] + .9 * (noise(t['P'], 21) - .5) + .35 * (noise(t['P'], 75) - .5); return mix(c, tone(K.value(t) + .16 + k0, col), sst(lo, hi, up))
    over(K, names, f)
def icicles(K, name, L, w, tris=500, h=.0046, col='ice'):
    "L: (where from, how long, how thick)"
    L = [(A(p, float), l, r) for p, l, r in L]
    def each(P): return [(smax((np.hypot(P[:, 0] - p[0] - .05 * r * np.sin(9 * v), P[:, 2] - p[2]) - r * prof(v, [(-.10, .5), (.0, 1.), (.15, .86), (.5, .50), (.85, .20), (1., .02)]) * (1 + .10 * np.sin(v * l * 190))) * .9, np.maximum(-.10 - v, v - 1) * l, .004), v) for p, l, r in L for v in [(p[1] - P[:, 1]) / l]]
    def f(P): return np.min([e[0] for e in each(P)], 0)
    def paint(t): E = each(t['P']); i = np.stack([e[0] for e in E]).argmin(0); v = np.choose(i % 32, [e[1] for e in E]) if len(E) < 32 else np.stack([e[1] for e in E])[i, np.arange(len(i))]; k = K.value(t); return mix(tone(k + .10 + .12 * np.sin(v * 9), col), tone(k + .20, 'snow'), sst(.12, .0, v))
    q = A([p for p, _, _ in L]); l, r = max(x[1] for x in L), max(x[2] for x in L); K.add(name, f, q.min(0) - [r * 1.3, l + .01, r * 1.3], q.max(0) + r * 1.3 + .01, tris, w, paint, h=h)
def bough(K, name, pts, wd, w, tris=620, h=.0060, snow=.6, dens=26., col='fir', lean=.9):
    "a branch of fir along these places, with needles to both sides and snow lying on it. It should bend downward"
    cv = curve(pts, 22); sd = nrm(np.cross(nrm(cv[10] - cv[0]), nrm(cv[-1] - cv[10]))); L = np.linalg.norm(np.diff(cv, axis=0), axis=1).sum()
    def at(P): T, O, D = along(P, cv); s = O @ sd; n = np.einsum('ij,ij->i', O, np.cross(D, sd)); a = np.abs(s) / wd; return T, s, n, a, T * L * dens - a * wd * dens * .75 + .5 * (s > 0), np.einsum('ij,ij->i', O, D)
    def body(P):
        T, s, n, a, ph, e = at(P); tw = np.abs((T * L * 7.5 - a * .8 + .35 * (s > 0)) % 1 - .5) * 2; w_ = wd * prof(T, [(0, .25), (.10, .75), (.40, 1.), (.75, .72), (1, .12)]) * (1 - .42 * sst(.35, 1, tw)); comb = np.abs(ph % 1 - .5) * 2; m = n + lean * s * s / wd
        d = (np.sqrt((s / w_) ** 2 + (m / .0135) ** 2 + (e / .05) ** 2) - 1) * .0135 * .7 + .0035 * comb; d = np.minimum(d, np.sqrt(s * s + n * n + e * e) - .012 * (1 - .6 * T))
        lump = noise(P, 24); top = (np.sqrt((s / (w_ * .78)) ** 2 + ((m - .010) / (.008 + .030 * np.clip(lump - 1 + snow, 0, 1))) ** 2 + (e / .05) ** 2) - 1) * .018 * .7; return d, top + .05 * (lump < 1 - snow), T, a, comb, ph
    def f(P): d, top, *_ = body(P); return smin(d, top, .006)
    def paint(t): d, top, T, a, comb, ph = body(t['P']); k = K.value(t); c = tone(k - .02 - .10 * comb - .30 * sst(.45, .95, np.abs((ph * 3.5) % 1 - .5) * 2) * sst(.08, .2, a) + .10 * sst(.3, 1., a) + .10 * T, col); return mix(c, tone(k + .18, 'snow'), sst(.0015, -.0015, top - d))
    lo, hi = around(cv, wd * 1.1 + .03); K.add(name, f, lo, hi, tris, w, paint, h=h)
def rapier(K, name, hilt, tip, w, grip='black', metal='steel', cup=True, tris=900, sheath='black'):
    "a sword in its sheath, with a hilt of bars. hilt: where the guard is"
    a, b = A(hilt, float), A(tip, float); B = Limb(a, b, (0, 0, 1.)); m = K.metal(metal)
    def at(P): q = P - a; return q @ B.x, q @ B.y, q @ B.z
    def f(P):
        x, y, z = at(P); r = np.hypot(x, z); d = smax((np.hypot(x / .55, z) - np.interp(y, [0, B.L], [.0185, .0105])) * .6, np.maximum(-y, y - B.L), .004); d = np.minimum(d, smax(r - .0125 - .0015 * np.sin(y * 420), np.maximum(-.125 - y, y), .003)); d = np.minimum(d, ell(np.stack([x, y, z], 1), (0, -.142, 0), (.021, .025, .021)))
        q = np.stack([x, y, z], 1); d = np.minimum(d, cap(q, (0, -.004, -.110), (0, -.004, .110), .0070, .0070)); d = np.minimum(d, np.minimum(ell(q, (0, -.004, .114), (.0125,) * 3), ell(q, (0, -.004, -.114), (.0125,) * 3))); bow = curve([(0, -.004, .070), (0, -.05, .088), (0, -.10, .060), (0, -.136, .006)], 12); d = np.minimum(d, tube(q, bow, [(0, .0062), (1, .0052)]))
        if cup: d = np.minimum(d, smax(np.abs(ell(q, (0, .012, 0), (.060, .055, .060))) - .0042, y + .004, .003)); d = np.minimum(d, smax(np.abs(r - .058) - .006, np.abs(y + .004) - .006, .003))
        return np.minimum(d, smax((np.hypot(x / .55, z) - .0165) * .6, np.abs(y - B.L + .035) - .035, .004))
    def paint(t):
        x, y, z = at(t['P']); c = K.cloth(sheath, k0=.02)(t); c = mix(c, K.cloth(grip)(t), (y < 0) * (np.hypot(x, z) < .0155)); return mix(c, m(t), np.maximum.reduce([(y < .002) * (np.hypot(x, z) > .0155), y < -.122, y > B.L - .07, (y > 0) * (y < .022)]))
    lo, hi = around([a - B.y * .15, b], .12); K.add(name, f, lo, hi, tris, w, paint, h=.0044, stuff={'black': 'leather'})
def lily_cross(x, y, s):
    "the cross of the King's Musketeers: arms that end in lilies, and flames between them. How much of each, from 0 to 1"
    u, v = np.abs(x) / s, np.abs(y) / s; a, b = np.maximum(u, v), np.minimum(u, v); e = .012 / (s / .15)
    on = lambda d: sst(e, -e, d); arm = np.maximum(b - .105 - .05 * (1 - a), a - .66); bar = np.maximum(np.abs(a - .60) - .035, b - .20); mid = np.hypot((a - .80) / .235, b / .115) - 1; g = np.hypot((a - .735) / .155, (b - .185) / .105) - 1; hook = np.maximum(g, .055 - np.hypot(a - .665, b - .235))
    white = on(np.minimum(np.minimum(arm, bar), np.minimum(mid * .11, hook * .10))); r = np.hypot(u, v); an = np.arctan2(y, x); q = ((an / (pi / 2) - .5 + .5) % 1 - .5) * (pi / 2)   # how far off the diagonal
    tongue = np.minimum.reduce([np.abs(q - o + .10 * np.sin(r * 15 + 3 * o)) * r - .060 * np.sin(pi * np.clip((r - .10) / (m - .10), 0, 1)) ** .7 * (1 - .5 * np.clip(r / m, 0, 1)) + 9 * (r > m) for o, m in ((0, .86), (.33, .62), (-.33, .62))]); return white, on(tongue) * (1 - white)

# ---------------------------------------------------------------- from the file to the game
def _go(i): return _real(*_P[i])
_real = common.mesh
def make(name, out, quick=False):
    "sculpts four pieces at a time, bakes, paints, and writes the file without animations"
    global _P
    import rig; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outfits')); m = importlib.import_module(name); hero = name.split('_')[0]; pkl = os.path.join(os.environ.get('TMPDIR', '/tmp'), name + '.pkl'); size = (1536, 1024) if quick else (3072, 2048)
    if 'REPAINT' not in os.environ:
        _P = []; common.mesh = lambda *q: (_P.append(q), (None, None))[1]; m.build()
        with mp.get_context('fork').Pool(4) as pool: M = iter(pool.map(_go, range(len(_P)), 1))
        common.mesh = lambda *q: next(M)
    common.finish(hero.capitalize(), m.build, pkl, *size, moves=None); rig.write(pickle.load(open(pkl, 'rb')), out)
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); make(sys.argv[1], os.path.join(here, '../models/%s.glb' % sys.argv[1]), 'quick' in sys.argv)
