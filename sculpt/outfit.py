"""Outfits: other clothes for a finished hero, for the player to pick on the first screen. An outfit is the hero's own sculpt with some pieces left out,
some dyed, and new ones put on. It has the hero's bones, so it moves as they do without any animations of its own (see `_wearer` in scripts/figures.gd).
python outfit.py jacques_royal            builds outfits/jacques_royal.py into ../models/jacques_royal.glb
python outfit.py jacques_royal quick      the same with a small texture, for a look in the game

An outfit's file has build(), which starts with dress() and ends by giving back the kit:
    K = dress('jacques', without=['coat', 'cuff*'])      every piece but these. A * stands for anything, so cuff* is both cuffs
    dye(K, ['breech*'], black='azure')                   what was black on these pieces is now painted in azure
    K.add(...)                                           new pieces, as in the hero's own file. Use only the bones the hero has
What a hero throws or builds can match an outfit too: outfits/golem_boulder_stove.py is what the Golem bowls when he wears the stove.
The new pieces must not change how tall or wide the hero is where it matters: the game gives the outfit the size of the usual look, hat or no hat.
Keep hats modest: a brim about twice as wide as the head, and nothing much higher than one more head on top. smaller() shrinks what came out too big."""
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
RAMPS.setdefault('gilt', ['1c0c14', '4a2818', '8a5a22', 'c08a34', 'e6bc5c', 'fae6a0', 'fffbe0']); MATERIAL.setdefault('gilt', 'gold')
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
    for p in pick(K, names): p['f'] = lambda P, old=p['f']: old(P) + (by(P) if callable(by) else by); K.kept = K.kept and K.kept - {p['name']}
def clip(K, names, f, soft=.006):
    "these pieces only where f is below 0, so that hair stays inside a hood"
    for p in pick(K, names): p['f'] = lambda P, old=p['f']: smax(old(P), f(P), soft); K.kept = K.kept and K.kept - {p['name']}
def smaller(K, names, at, by):
    "these pieces shrunk toward a place, for a hat that came out too big. by: a share of what it was, or one each for across, up and along"
    at, by = A(at, float), np.ones(3) * by; back = lambda P: at + (P - at) / by; much = by.min()
    for p in pick(K, names):
        p['f'] = lambda P, old=p['f']: old(back(P)) * much; p['paint'] = lambda t, old=p['paint']: old({**t, 'P': back(t['P'])}); p['w'] = lambda P, old=p['w']: old(back(P)); K.kept = K.kept and K.kept - {p['name']}
        p['lo'], p['hi'] = [at + (A(e, float) - at) * by for e in (p['lo'], p['hi'])]
        if p['high']: p['high'] = p['low'] = (p['f'], p['lo'], p['hi']) + tuple(p['high'][3:])
def knees(K, names, much=.45):
    "lets the front of a skirt ride on the knee behind it, so that no knee comes through on a long step"
    J = K.J; L, R = K.Wt(Thigh_L=1), K.Wt(Thigh_R=1)
    def g(P):
        th = np.arctan2(P[:, 0], P[:, 2]); return (much * sst(J['thigh'][1] - .02, J['knee'][1] + .08, P[:, 1]) * sst(-.25, .55, np.cos(th)))[:, None], sst(-.45, .45, np.sin(th))[:, None]
    for p in pick(K, names):
        def w(P, old=p['w']): o = old(P); m, l = g(P); return o * (1 - m) + m * (l * L(P) + (1 - l) * R(P))
        p['w'] = w
def girdle(f, L, out=.02, at=(0, 0), n=70, far=.60):
    "a curve that lies on f: L is places round the body, (angle, height) or (angle, height, how far out), with 0 in front and a quarter turn on the left"
    z = np.linspace(far, 0, 500); P = []
    for q in L: a, y = q[:2]; d = A([np.sin(a), 0, np.cos(a)]); W = A([at[0], y, at[1]]) + z[:, None] * d; P.append(W[int(np.argmax(f(W) < 0))] + d * (q[2] if len(q) > 2 else out))
    return curve(P, n)
def sash(K, name, C, w, col, trim='gold', wide=.047, tris=900, stuff='damask', tails=None, tw=None, L=(.30, .24), to=None):
    "a silk sash along a curve. tails: how far along it the bow with two fringed ends is tied. tw: what those move with"
    rad = lambda P: nrm(P * [1, .25, 1] - [0, .25 * C[:, 1].mean(), 0]); k0 = K.cloth(col, k0=.04)
    lo, hi = around(C, wide + .025); K.add(name, lambda P: (lambda d, T, s: d * .9 + .0035 * np.sin(s * 210 + 2.5 * np.sin(T * 40)) * sst(wide + .003, wide - .017, np.abs(s)))(*strip(P, C, rad, wide, .010)), lo, hi, tris, w, lambda t: mix(k0(t), tone(K.value(t) + .10, trim), sst(wide * .82, wide * .86, np.abs(strip(t['P'], C, rad, wide, .01)[2]))), h=.0058, res=1.1, stuff={col: stuff})
    if tails is None: return
    kn = C[int(tails * (len(C) - 1))]; out = nrm(to if to is not None else kn * [1, 0, 1]); kn = kn + out * .018; u = nrm(np.cross(A([0, 1., 0]), out))
    def knot(P):
        d = ell(P, kn, (.030, .030, .030))
        for sg in (1, -1): d = np.minimum(d, ring(P, kn + u * sg * .050 + A([0, -.012, 0]), nrm(out * .5 + A([0, .75, 0]) + u * .3 * sg), .034, .0125, 1.5))
        for sg, l in ((1, L[0]), (-.55, L[1])):
            T, O, D = along(P, curve([kn, kn + u * sg * .03 + out * .045 + A([0, -l * .35, 0]), kn + u * sg * .05 + out * .060 + A([0, -l * .7, 0]), kn + u * sg * .055 + out * .050 + A([0, -l, 0])], 12)); x = O @ u; o = np.sqrt(np.maximum((O * O).sum(1) - x * x, 0)); d = np.minimum(d, smax(np.abs(x + .004 * np.sin(T * 9)) - .016 - .026 * T, o - .0065, .004))
        return d
    lo, hi = around([kn, kn + out * .05 + [0, -max(L), 0]], .09); ends = lambda P: np.where((P - kn) @ u > .004, kn[1] - L[0] * .74, kn[1] - L[1] * .74); K.add(name + 'knot', knot, lo, hi, 700, tw or w, lambda t: mix(k0(t), tone(K.value(t) + .10 + .10 * np.sin((t['P'] @ u) * 900), trim), sst(0, -.006, t['P'][:, 1] - ends(t['P']))), h=.005, stuff={col: stuff})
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
# kinds of flower: petals, how deep the clefts between them are, how much it is a cup, its colour, its heart's colour
BLOOM = dict(daisy=(11, .34, .10, 'petal white', 'petal yellow'), rose=(5, .16, .45, 'petal pink', 'petal yellow'), corn=(8, .46, .55, 'petal blue', 'petal violet'), prim=(5, .26, .22, 'petal yellow', 'petal orange'), poppy=(4, .10, .75, 'petal red', 'jet'), haw=(5, .22, .30, 'petal white', 'petal pink'), violet=(5, .30, .25, 'petal violet', 'petal yellow'), marigold=(13, .22, .35, 'petal orange', 'petal red'))
RAMPS.update({'petal white': ['4a5080', '9a9cc0', 'd2d2e2', 'f2f0f2', 'fffdf8', 'ffffff', 'ffffff'], 'petal pink': ['4c0a34', '981c58', 'd84484', 'f47ca8', 'ffacc6', 'ffd8e2', 'ffffff'], 'petal blue': ['0c0c50', '1a1e94', '2c40d4', '5274f4', '88a8ff', 'c4d6ff', 'f4f8ff'], 'petal yellow': ['5c3004', 'a86a08', 'e8a810', 'ffd028', 'ffe45c', 'fff4a4', 'fffce4'], 'petal orange': ['541404', 'a03408', 'e06010', 'ff8c20', 'ffb04c', 'ffd68c', 'fff2d4'], 'petal red': ['30040c', '780814', 'c0141c', 'ee3428', 'ff6450', 'ffa48c', 'ffe0d4'], 'petal violet': ['1c0840', '421480', '6c2cb8', '9654dc', 'bc8cf2', 'dcc2fc', 'f8f0ff']})
MATERIAL.update({'petal ' + c: 'leaf' for c in ('white', 'pink', 'blue', 'yellow', 'orange', 'red', 'violet')})
def flowers(K, name, L, w, each=90, h=.0046, res=1.5):
    "flowers. L: [(the middle of each, which way it looks, how wide from the middle out, its kind)]. each: about how many triangles one gets"
    from scipy.spatial import cKDTree
    C = A([l[0] for l in L], float); N = nrm(A([l[1] for l in L], float)); R = A([l[2] for l in L], float); tree = cKDTree(C); u = nrm(np.cross(N, A([.31, .57, .76]))); v = np.cross(N, u); B = [BLOOM[l[3]] for l in L]; pe, cl, cu = [A([b[i] for b in B], float) for i in range(3)]; n = min(4, len(L))
    def one(P, i):
        q = P - C[i]; x, y, z = (q * u[i]).sum(1), (q * v[i]).sum(1), (q * N[i]).sum(1); ro = np.hypot(x, y); ph = np.arctan2(y, x) + i * 1.7; r = R[i]; lobe = np.abs(np.cos(ph * pe[i] / 2)); return ro, ph, z, r, lobe
    def dist(P, i):
        ro, ph, z, r, lobe = one(P, i); z0 = cu[i] * r * (np.minimum(ro / r, 1.1) ** 2 - .1) + .05 * r * lobe; d = smax(np.abs(z - z0) * .8 - .0052, (ro - r * (1 - cl[i] * (1 - lobe ** .7))) * .8, .003); return np.minimum(d, (np.sqrt((ro / .30) ** 2 + ((z - .02 * r) / .24) ** 2) - r) * .24)
    def f(P): _, I = tree.query(P, k=n); I = np.reshape(I, (len(P), n)); return np.min([dist(P, I[:, j]) for j in range(n)], 0)
    def paint(t):
        P = t['P']; _, I = tree.query(P, k=n); I = np.reshape(I, (len(P), n)); i = I[np.arange(len(P)), np.argmin([dist(P, I[:, j]) for j in range(n)], 0)]; ro, ph, z, r, lobe = one(P, i); k = K.value(t) + .05; c = np.zeros((len(P), 3)); s_ = ro / r
        for b in set(B):
            m = A([q == b for q in B])[i]
            if not m.any(): continue
            a = tone(k - .16 * sst(.45, .15, s_) - .12 * sst(.35, .05, lobe) + .05 * np.sin(ph * pe[i] * 4), b[3]); c[m] = mix(a, tone(k + .04 + .08 * np.sin(ph * 9) * np.sin(s_ * 50), b[4]), sst(.33, .28, s_))[m]
        return c
    lo, hi = C.min(0) - R.max() * 1.2, C.max(0) + R.max() * 1.2; K.add(name, f, lo, hi, int(each * len(L)), w, paint, h=h, res=res)
RAMPS.update({'barley': ['4a2410', '8c5216', 'cc8c22', 'f2be3c', 'ffdc6c', 'fff0a8', 'fffce4'], 'awn': ['6a4018', 'ac7a28', 'e0b040', 'fad868', 'ffee9c', 'fff8cc', 'fffdf0']}); MATERIAL.update(barley='straw', awn='straw')
def ears(K, name, L, w, each=100, h=.0046, res=1.25, col='barley', k0=0.):
    "ears of barley, with their long bristles. L: [(where its stalk begins, which way it grows, how long the ear is without the bristles, how it bends)]"
    from scipy.spatial import cKDTree
    B = A([l[0] for l in L], float); D = nrm(A([l[1] for l in L], float)); N = A([l[2] for l in L], float); G = A([l[3] for l in L], float); S_ = np.linspace(0, 1.5, 9); at = lambda i, t: B[i] + (D[i] * t[:, None] + G[i] * (t * t)[:, None]) * N[i][:, None]
    Q = np.concatenate([at(np.full(9, i), S_) for i in range(len(L))]); own = np.repeat(np.arange(len(L)), 9); tree = cKDTree(Q); E1 = nrm(np.cross(D, A([.31, .57, .76]))); AW = [(np.sin(a), np.cos(a), t0) for a, t0 in zip(np.arange(7) * 2.4, (.45, .55, .62, .70, .78, .86, .94))]
    def one(P, i):
        t = np.einsum('ij,ij->i', P - B[i], D[i]) / N[i]
        for _ in range(2): c = at(i, t); d = nrm(D[i] + 2 * G[i] * t[:, None]); t = t + np.einsum('ij,ij->i', P - c, d) / N[i]
        t = np.clip(t, 0, 1.6); c = at(i, t); d = nrm(D[i] + 2 * G[i] * t[:, None]); o = P - c; e1 = nrm(E1[i] - d * np.einsum('ij,ij->i', E1[i], d)[:, None]); e2 = np.cross(d, e1); return t, np.einsum('ij,ij->i', o, e1), np.einsum('ij,ij->i', o, e2), np.sqrt((o * o).sum(1)), i
    def dist(P, i):
        t, x, y, r, i = one(P, i); n = N[i]; an = np.arctan2(x, y); row = np.cos(an * 3); g = np.abs(np.sin((t * n / .0155 + .5 * (row > 0)) * pi)); R = np.where(t < .32, .0055, prof(t, [(.30, .0055), (.38, .0155), (.55, .0205), (.80, .0180), (.97, .0090), (1.02, .0)])) * (1 + .16 * g * np.abs(row) * (t > .33)); d = np.where(t > 1.02, 9., r - R)
        for a, b, t0 in AW: u = np.clip((t - t0) / (1.50 - t0), 0, 1); q = .014 + .034 * u; d = np.minimum(d, np.where((t > t0) & (t < 1.55), np.hypot(x - a * q, y - b * q) - .0040 * (1 - .6 * u), 9.))
        return d * .8
    def near(P): _, I = tree.query(P, k=5); I = own[I]; return I, np.stack([dist(P, I[:, j]) for j in range(5)], 1)
    def paint(t): I, d = near(t['P']); i = I[np.arange(len(I)), d.argmin(1)]; u, x, y, r, i = one(t['P'], i); k = K.value(t) + .03 + k0 + .05 * np.sin(i * 7.); g = np.abs(np.sin((u * N[i] / .0155 + .5 * (np.cos(np.arctan2(x, y) * 3) > 0)) * pi)); c = tone(k - .10 + .20 * g, col); return mix(c, tone(k + .08, 'awn'), np.maximum(sst(.0215, .0235, r), u > 1.))
    lo, hi = Q.min(0) - .06, Q.max(0) + .06; K.add(name, lambda P: near(P)[1].min(1), lo, hi, int(each * len(L)), w, paint, h=h, res=res)
def straw(K, t, u, v, k0=0., col='barley'):
    "the colour of straw that lies along v, u being across it, in metres"
    a = np.sin(u * 900 + 2 * np.sin(v * 12)) ; b = noise(np.stack([u * 60, v * 2.5, 0 * u], 1), 3.); return tone(K.value(t) + k0 + .09 * a * .6 + .34 * (b - .5), col)
def ribbon(K, name, pts, out, wide, col, w, tris=180, h=.0050, edge=None, twist=0.):
    "a ribbon along these places, its flat side toward out, its end cut like a swallow's tail. wide: half its width. edge: another colour along both edges"
    c = curve(A(pts, float), 24); out = A(out, float); ln = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
    def at(P): T, O, D = along(P, c); o = nrm(out - D * (D @ out)[:, None]); s = np.cross(D, o); a = twist * (T - .3); wv = s * np.cos(a)[:, None] + o * np.sin(a)[:, None]; x = (O * wv).sum(1); return T, x, np.sqrt(np.maximum((O * O).sum(1) - x * x, 0)), (O * D).sum(1)
    def f(P): T, x, n, e = at(P); L = 1 - .10 * (1 - np.abs(x) / wide); return smax(smax(np.abs(x) - wide * (.75 + .25 * sst(0, .3, T)), n - .0058, .004), np.where(np.abs(e) > .0015, np.abs(e), (T - L) * ln), .003)
    def paint(t): T, x, n, e = at(t['P']); k = K.value(t) + .04; c = tone(k, col); return mix(c, tone(k + .04, edge), sst(wide * .62, wide * .68, np.abs(x))) if edge else c
    lo, hi = around(c, wide + .03); K.add(name, f, lo, hi, tris, w, paint, h=h)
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
    "sculpts four pieces at a time, bakes, paints, and writes the file without animations. A piece is only sculpted once the outfit is done with it: see slim"
    global _P
    import rig; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outfits')); m = importlib.import_module(name); hero = name.split('_')[0]; pkl = os.path.join(os.environ.get('TMPDIR', '/tmp'), name + '.pkl'); size = (1536, 1024) if quick else getattr(m, 'SIZE', (3072, 2048)); build = m.build   # SIZE: for something small that goes with an outfit
    if 'REPAINT' not in os.environ:
        common.mesh = lambda *q: (q, q); later = lambda K: [p for p in K.parts if p['high'] and len(p['high']) == 5]; _P = [(p['f'],) + tuple(p['high'][1:]) for p in later(m.build())]
        with mp.get_context('fork').Pool(4) as pool: M = pool.map(_go, range(len(_P)), 1)
        def build():
            K = m.build()
            for p, r in zip(later(K), M): p['high'], p['low'] = r
            return K
    common.finish(hero.capitalize(), build, pkl, *size, moves=None); rig.write(pickle.load(open(pkl, 'rb')), out)
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); make(sys.argv[1], os.path.join(here, '../models/%s.glb' % sys.argv[1]), 'quick' in sys.argv)
