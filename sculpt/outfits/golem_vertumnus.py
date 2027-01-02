"""The Golem as Vertumnus, the Roman god who changes with the seasons. In 1591 Giuseppe Arcimboldo painted the emperor Rudolf II as Vertumnus, out of fruit, vegetables and flowers, and sent the picture to Prague;
the emperor, who kept a lion and two astronomers, was delighted. In the picture his nose is a pear, his cheeks are an apple and a peach, his eyes a cherry and a mulberry under lids of peapods, his beard is chestnut husks,
his hair grapes and grain, and a garland of flowers hangs across his chest. This is the same man, as big as a gate.
Everything here grew in the gardens of 1591, maize and pumpkins included, which had been in Europe for two or three generations."""
from outfit import *
from foliage import onto
from scipy.spatial import cKDTree
RAMPS.update({'twig': ['1e100c', '42261a', '6c4228', '946440', 'bc8e62', 'e0c098', 'fff4e0'], 'apple red': ['2c0614', '6a0c1e', 'b01c20', 'e0402a', 'f8744a', 'ffb488', 'ffeedc'], 'fruit gold': ['5a2c08', 'a06410', 'dc9c1c', 'f8c83c', 'ffe070', 'fff0ac', 'fffce8'], 'fruit green': ['10281c', '28501e', '4c8426', '80b438', 'b4d864', 'dcf0a0', 'fafee4'], 'pumpkin': ['3c1008', '842c08', 'cc560c', 'f48420', 'ffac4c', 'ffd490', 'fff4dc'], 'plum': ['100824', '28104a', '4c2274', '783ca0', 'a66cc4', 'd4a8e0', 'f8ecfc'],
              'cabbage': ['0c2a2c', '1e5044', '3c8260', '70b080', 'a8d4a0', 'd8eec8', 'fafff0'], 'melon': ['08241c', '144426', '286c30', '4e9840', '88c464', 'c4e49c', 'f6fce4'], 'beet': ['26061e', '5a0e3a', '942058', 'c4427c', 'e078a4', 'f4b4cc', 'fff0f4'], 'peach': ['5c1c14', 'ac4424', 'e87c40', 'ffac60', 'ffcc88', 'ffe4b8', 'fff8ea'], 'husk': ['1e180c', '46401a', '787428', 'a8a644', 'd0cc74', 'ece8ac', 'fcfce8'], 'leafbed': ['06160e', '0e3018', '1c5020', '38742c', '609a44', '9cc47c', 'e0f0c8']})
from masonry import made, plain
@made('fruit', .64)
def _(s): P = s.P; return .05 * (noise(P, 60) - .5) + .05 * (noise(P, 15) - .5) + .08 * sst(.3, .9, s.t['cv']), plain(s)   # a smooth rind with a little bloom on it
MATERIAL.update({k: 'fruit' for k in ('twig', 'apple red', 'fruit gold', 'fruit green', 'pumpkin', 'plum', 'cabbage', 'melon', 'beet', 'peach', 'husk', 'leafbed')})
# what grows here. Its shape in its own space: y is where the stalk is, 1 about as far as it is wide from the middle out; and its colour
def sph(x, y, z, sy=1.): return np.sqrt(x * x + (y / sy) ** 2 + z * z) - 1
def turned(ro, y, p): return np.maximum((ro - prof(y, p)) * .8, np.maximum(p[0][0] - y, y - p[-1][0]))
groove = lambda ph, n: 1 - np.abs(np.cos(ph * n / 2)) ** .45
stalk = lambda ro, y, r, a, b: np.maximum(ro - r, np.maximum(a - y, y - b))
PEAR = [(-1.02, .05), (-.96, .36), (-.75, .74), (-.35, 1.), (.05, .94), (.50, .62), (.95, .42), (1.35, .33), (1.52, .18), (1.56, .05)]; ROOT = [(-2.5, .03), (-1.7, .20), (-.8, .38), (.1, .50), (.55, .50), (.72, .36), (.78, .1)]; EARC = [(-1.5, .10), (-1.3, .30), (-.6, .43), (.3, .45), (1.1, .33), (1.5, .08)]
SHAPE = dict(apple=lambda x, y, z, ro, ph: np.minimum(sph(x, y, z, .94) + .30 * np.exp(-(ro / .32) ** 2) * (y > 0) + .14 * np.exp(-(ro / .25) ** 2) * (y < 0), stalk(ro, y, .055, .5, 1.12)), peach=lambda x, y, z, ro, ph: sph(x, y, z) + .09 * np.exp(-(ph / .20) ** 2) * sst(.1, .5, ro) + .16 * np.exp(-(ro / .3) ** 2) * (y > 0),
             pear=lambda x, y, z, ro, ph: np.minimum(turned(ro, y, PEAR), stalk(ro, y, .05, 1.3, 1.9)), melon=lambda x, y, z, ro, ph: sph(x, y, z, 1.28) + .055 * groove(ph, 10), water=lambda x, y, z, ro, ph: sph(x, y, z, 1.35), pumpkin=lambda x, y, z, ro, ph: np.minimum(sph(x, y, z, .74) + .15 * groove(ph, 11) * sst(0, .5, ro) + .22 * np.exp(-(ro / .32) ** 2), stalk(ro, y, .11 + .02 * np.cos(ph * 5), .2, .88)),
             cabbage=lambda x, y, z, ro, ph: (lambda g: sph(x, y, z, .92) - .11 * (g - .4) + .05 * np.exp(-((g - .5) / .05) ** 2) * sst(.1, .5, ro) - .018 * np.sin(ph * 31 + y * 9))((ph / (2 * pi) * 5 + .55 * ro * (y > 0) + .9 * np.arccos(np.clip(y, -1, 1)) / pi) % 1), onion=lambda x, y, z, ro, ph: np.minimum(sph(x, y, z, .88), turned(ro, y, [(.55, .62), (.85, .34), (1.1, .14), (1.5, .07), (1.56, .01)])), ball=lambda x, y, z, ro, ph: sph(x, y, z), eye=lambda x, y, z, ro, ph: sph(x, y, z),
             cuke=lambda x, y, z, ro, ph: turned(np.hypot(x + .16 * y * y - .2, z), y, EARC) - .035 * np.cos(ph * 7) * np.cos(y * 13), corn=lambda x, y, z, ro, ph: turned(ro, y, EARC) - .055 * np.abs(np.cos(ph * 6)) ** .5 * np.abs(np.cos(y * 11)) ** .5, pod=lambda x, y, z, ro, ph: (np.sqrt(((x + .16 * y * y - .2) / .34) ** 2 + (y / 1.62) ** 2 + (z / .25) ** 2) - 1) * .25 - .055 * np.cos(y * 5.6) * sst(1.4, .9, np.abs(y)),
             lemon=lambda x, y, z, ro, ph: np.minimum(sph(x, y, z, 1.12), turned(ro, y, [(-1.42, .05), (-1.34, .16), (-1.0, .42), (1.0, .42), (1.34, .16), (1.42, .05)])), fig=lambda x, y, z, ro, ph: turned(ro, y, [(-.95, .05), (-.88, .50), (-.5, .92), (-.1, 1.), (.4, .78), (.9, .36), (1.3, .17), (1.42, .05)]) + .03 * np.cos(ph * 9) * sst(-.5, .3, y), choke=lambda x, y, z, ro, ph: (lambda a: sph(x, y, z, 1.08) - .14 * (1 - ((a + np.arccos(np.clip(y, -1, 1)) * 2.4) % 1)) * sst(.0, .25, ro))(np.abs(((ph / (2 * pi) * 7 + .5 * np.floor(np.arccos(np.clip(y, -1, 1)) * 2.4)) % 1) - .5) ** 2 * 1.6),
             burr=lambda x, y, z, ro, ph: sph(x, y, z) - .26 * np.abs(np.sin(ph * 6 + 2 * np.floor(y * 5)) * np.sin(y * 15.7)) ** .8, root=lambda x, y, z, ro, ph: np.minimum(turned(ro, y, ROOT) + .03 * np.cos(y * 17 + np.sin(ph * 2)), stalk(ro, y, .13, .5, 1.25)), beet=lambda x, y, z, ro, ph: np.minimum(turned(ro, y, [(-2., .02), (-1.3, .12), (-.85, .48), (-.4, .90), (.1, 1.), (.6, .78), (.82, .3), (.84, .1)]), stalk(ro, y, .26 + .06 * np.cos(ph * 4), .5, 1.35)))
LONG = dict(pear=(-.4, .8), water=(-.6, .6), cuke=(-1., 0, 1.), corn=(-1., 0, 1.), pod=(-1.1, 0, 1.1), root=(-1.7, -.8, .2), beet=(0, -1.1), fig=(0, .7), onion=(0, .9))
def skin(kind, k, x, y, z, ro, ph, n, own):
    k = k - .05 - .07 * (kind in ('melon', 'cabbage', 'water', 'root', 'onion'))   # the sun of the game is strong, and pale rind goes white in it
    m = lambda a, b, s: mix(tone(a[1] + k, a[0]), tone(b[1] + k, b[0]), np.clip(s, 0, 1)); fl = n - .5; st = np.sin(ph * 23 + 3 * fl)
    if kind == 'apple': return mix(m(('apple red', .02 + .05 * st), ('fruit gold', .06), .9 * sst(.45, .85, .5 + .5 * np.cos(ph + own * 6) * .8 + .5 * fl + .5 * (ro < .35) * (y > 0)) + .0), tone(k - .1, 'twig'), (ro < .07) * (y > .55))
    if kind == 'peach': return m(('peach', .05), ('apple red', .10), sst(.45, .95, .5 + .6 * np.cos(ph + own * 6) + .6 * fl))
    if kind == 'pear': return mix(m(('fruit gold', .02), ('fruit green', .06), sst(.3, .8, .5 + .5 * np.cos(ph + own * 6) + .8 * fl)), tone(k - .1, 'twig'), np.maximum((y > 1.53) * 1., .5 * sst(.62, .7, n)))
    if kind == 'melon': return m(('fruit gold', -.04 + .2 * sst(.5, .62, np.abs(np.sin(x * 21 + 3 * np.sin(y * 9)) * np.sin(z * 21 + 3 * np.sin(x * 9))))), ('fruit green', -.10), .9 * sst(.35, .9, groove(ph, 10)))
    if kind == 'water': return m(('melon', -.10), ('melon', .24), sst(.35, .6, .5 + .5 * np.cos(ph * 9 + 1.6 * np.sin(y * 7 + own * 9) + 2.5 * fl)))
    if kind == 'pumpkin': return mix(m(('pumpkin', .06 + .05 * np.sin(ph * 33)), ('pumpkin', -.20), sst(.4, .95, groove(ph, 11))), tone(k, 'husk'), (ro < .15) * (y > .25))
    if kind == 'cabbage': g = (ph / (2 * pi) * 5 + .55 * ro * (y > 0) + .9 * np.arccos(np.clip(y, -1, 1)) / pi) % 1; v = np.abs(np.sin(ph * 14 + 5 * np.arccos(np.clip(y, -1, 1)))); red = own > .72; a = 'plum' if red else 'cabbage'; return mix(m((a, -.08 + .16 * g), (a, .26), sst(.22, .05, v) * .8), tone(k + .22, a), sst(.5, .9, y) * .5)
    if kind == 'onion': c = 'plum' if own > .6 else 'peach'; return m((c, .05 + .10 * st), (c, .28), sst(.9, 1.3, y))
    if kind == 'ball': c = ('plum', 'fruit green', 'apple red')[int(own * 2.99)]; return m((c, .0 if c != 'fruit green' else .10), (c, .25), sst(.55, .68, n) * .7)
    if kind == 'eye': c = mix(tone(k + .10, 'petal white'), tone(k - .02, 'apple red'), sst(.66, .60, ro)); c = mix(c, np.tile(A([.03, .01, .03]), (len(ro), 1)), sst(.36, .30, ro)); return mix(c, np.ones((len(ro), 3)), sst(.20, .14, np.hypot(x - .22, z - .26)))
    if kind == 'cuke': return m(('melon', .02 + .08 * np.cos(ph * 7)), ('fruit green', .12), sst(.6, 1.4, np.abs(y)))
    if kind == 'corn': return m(('fruit gold', .10), ('fruit gold', -.22), np.maximum(sst(.45, .15, np.abs(np.cos(ph * 6))), sst(.45, .15, np.abs(np.cos(y * 11)))) * .8)
    if kind == 'pod': return m(('fruit green', .0 + .1 * np.cos(y * 5.6)), ('fruit green', -.24), sst(.05, .02, np.abs(z)) * .7)
    if kind == 'lemon': return m(('fruit gold', .12 + .08 * fl), ('fruit green', .10), sst(1.1, 1.4, np.abs(y)) * .7)
    if kind == 'fig': return m(('plum', -.06 + .06 * np.cos(ph * 9)), ('fruit green', -.02), sst(.5, 1.3, y))
    if kind == 'choke': a = np.arccos(np.clip(y, -1, 1)) * 2.4; e = (np.abs(((ph / (2 * pi) * 7 + .5 * np.floor(a)) % 1) - .5) ** 2 * 1.6 + a) % 1; return m(('fruit green', -.14 + .2 * e), ('plum', .08), sst(.35, .05, e) * .8)
    if kind == 'burr': return m(('husk', -.06), ('husk', .20), np.abs(np.sin(ph * 6 + 2 * np.floor(y * 5)) * np.sin(y * 15.7)))
    if kind == 'root': c = ('pumpkin', .06) if own < .7 else ('petal white', .0); return mix(m((c[0], c[1] - .10 * (np.cos(y * 17 + np.sin(ph * 2)) > .8)), (c[0], c[1] - .1), sst(-1, -2.4, y)), tone(k + .08, 'fruit green'), (y > .56) * (ro < .2))
    return mix(m(('beet', -.02 + .05 * np.sin(y * 20)), ('beet', .15), sst(-.6, -1.6, y)), tone(k, 'fruit green'), (y > .7) * (ro < .36))

def heap(K, name, L, base, w, tris, h=.0062, res=1.05, rigid=True, bed='leafbed'):
    "a heap of fruit on a bed of leaves. L: [(kind, middle, where the stalk points, how big)]; each moves all of a piece with the spot it lies on"
    kinds = A([l[0] for l in L]); C = A([l[1] for l in L], float); Y = nrm(A([l[2] for l in L], float)); R = A([l[3] for l in L], float); X = nrm(np.cross(Y, A([.27, .33, .9]))); Z = np.cross(X, Y); own = np.random.default_rng(len(L)).random(len(L)); own[:] = [l[4] if len(l) > 4 else o for l, o in zip(L, own)]
    sp, si = [], []
    for i, l in enumerate(L):
        for t in LONG.get(l[0], (0,)): sp.append(C[i] + Y[i] * t * R[i]); si.append(i)
    tree, si = cKDTree(A(sp)), A(si); large = np.nonzero(R > .45 * R.max())[0]; n = min(9, len(si)); Wi = w(C) if rigid else None
    def local(P, i): q = (P - C[i]) / R[i][:, None]; x, y, z = [np.einsum('ij,ij->i', q, B[i]) for B in (X, Y, Z)]; return x, y, z, np.hypot(x, z), np.arctan2(x, z)
    def near(P):
        d = base(P) + .010 * np.sin(P[:, 0] * 60 + 3 * np.sin(P[:, 1] * 40)) * np.sin(P[:, 1] * 70 + P[:, 2] * 50); who = np.full(len(P), -1); _, I = tree.query(P, k=n, workers=1); I = si[np.reshape(I, (len(P), n))]
        for j in [*range(n), *(-1 - i for i in large)]:   # the large ones always count: many small ones may lie nearer than the middle of a large one
            i = I[:, j] if j >= 0 else np.full(len(P), -1 - j)
            for kd in np.unique(kinds[i]):
                m = np.nonzero(kinds[i] == kd)[0]; m = m[np.linalg.norm(P[m] - C[i[m]], axis=1) < R[i[m]] * 2.9 + .02]
                if not len(m): continue
                e = SHAPE[kd](*local(P[m], i[m])) * R[i[m]] * .88; b = e < d[m]; d[m[b]] = e[b]; who[m[b]] = i[m[b]]
        return d, who
    def paint(t):
        P = t['P']; d, who = near(P); k = K.value(t); c = tone(k + .02 + .3 * (noise(P, 60) - .5), bed); nn = noise(P * 1., 26)
        for i in np.unique(who):
            if i < 0: continue
            m = who == i; x, y, z, ro, ph = local(P[m], np.full(m.sum(), i)); c[m] = skin(kinds[i], k[m] + .03, x, y, z, ro, ph, nn[m], own[i])
        return c
    def ww(P):
        if not rigid: return w(P)
        who = near(P)[1]; return np.where((who < 0)[:, None], w(P), Wi[np.maximum(who, 0)])
    pad = R.max() * 1.2; lo, hi = C.min(0), C.max(0); ext = np.stack([np.minimum(c - r * 1.15, c + y * s * r - .5 * r) for c, r, y, kd in zip(C, R, Y, kinds) for s in LONG.get(kd, (0,))] + [np.maximum(c + r * 1.15, c + y * s * r + .5 * r) for c, r, y, kd in zip(C, R, Y, kinds) for s in LONG.get(kd, (0,))])
    K.add(name, lambda P: near(P)[0], ext.min(0) - .03, ext.max(0) + .03, tris, ww, paint, h=h, res=res); return near
def fill(base, L, lo, hi, sizes, kinds, seed, keep=lambda P: np.ones(len(P), bool), n=900, close=.74):
    "puts more fruit wherever there is still room, the big ones first"
    rg = np.random.default_rng(seed); P = onto(base, rg.uniform(lo, hi, (n, 3)), .0, 9); ok = (np.abs(base(P)) < .01) & keep(P); P = P[ok]; N = grad(base, P, .02); L = list(L); C = [A(l[1], float) for l in L]; R = [l[3] * (1.15 if l[0] in LONG else 1.) for l in L]; i = 0
    for r, ks in zip(sizes, kinds):
        for p, m in zip(P, N):
            c = p - m * r * .15
            if C and (np.linalg.norm(A(C) - c, axis=1) < close * (A(R) + r)).any(): continue
            t = nrm(np.cross(m, rg.normal(size=3))); kd = ks[i % len(ks)]; i += 1; up = t if kd in ('cuke', 'corn', 'pod', 'root', 'water') else nrm(m * rg.uniform(.2, 1.) + t); L.append((kd, c, up, r * rg.uniform(.92, 1.08))); C.append(c); R.append(r)
    return L

def build():
    K = dress('golem', ['strip', 'plug', 'eye?', 'tiles', 'hoop*', 'girdle', 'stones?']); J, Wt, HC, hk, low = K.J, K.Wt, K.HC, K.hk, K.low; H = lambda x, y, z: HC + A([x, y, z]) * hk; wf = {s: pick(K, ['foot' + s])[0] for s in 'LR'}; wh = {s: pick(K, ['hand' + s])[0] for s in 'LR'}; drop(K, ['trunk', 'arm?', 'leg?', 'foot?', 'hand?', 'face'])
    FIL = [('melon', 'pumpkin', 'cabbage', 'water'), ('apple', 'choke', 'pear', 'onion', 'lemon', 'beet', 'peach'), ('apple', 'lemon', 'peach', 'fig', 'corn', 'onion', 'cuke'), ('fig', 'apple', 'lemon', 'pod', 'ball'), ('ball',)]
    # ------------------------------------------------------------ the trunk: a pumpkin for a belly, two cabbages for a chest
    p = lambda *a: A(a) + low; L = [('pumpkin', p(0, .965, .090), (.05, .10, 1.), .228), ('cabbage', p(.170, 1.215, .105), (.30, .20, 1), .152, .1), ('cabbage', p(-.170, 1.215, .105), (-.30, .20, 1), .152, .9), ('melon', p(.215, 1.365, -.060), (1, .1, 0), .105), ('melon', p(-.215, 1.365, -.060), (-1, .1, 0), .105), ('water', p(.02, 1.19, -.185), (1, .12, 0), .185), ('pumpkin', p(.125, .80, -.120), (.2, -.2, -1), .125), ('pumpkin', p(-.125, .80, -.120), (-.2, -.2, -1), .125), ('choke', p(0, .775, .135), (0, -.8, .6), .085), ('melon', p(.185, .800, .055), (.1, 1, 0), .100), ('melon', p(-.185, .800, .055), (-.1, 1, 0), .100), ('cabbage', p(.02, 1.00, -.205), (0, -.1, -1), .120, .3)]
    bulk = lambda P: K.bulk(P) + .046; L = fill(bulk, L, p(-.45, .68, -.34), p(.45, 1.46, .30), (.075, .055, .038, .022), FIL[1:], 3, lambda P: P[:, 1] > .72 + low[1]); trunk = heap(K, 'fruit_trunk', L, bulk, K.wT, 5600)
    # ------------------------------------------------------------ arms and legs
    for s, x in (('L', 1), ('R', -1)):
        l = K.L[s]; U, F = l.U, l.F; L = [('cabbage', l.Sh + A([.018 * x, .022, 0]), (.9 * x, .55, .1), .190, .2 + .6 * (x < 0)), ('pumpkin' if x < 0 else 'water', F.at(.50), F.y, .178 if x > 0 else .200), ('onion', l.El + A([.03 * x, -.01, -.06]), (.3 * x, -.2, -1), .085)]; base = lambda P, l=l: l.arm(P) + .050
        lo, hi = around([U.at(.1), l.El, F.at(.95)], .16); L = fill(base, L, lo, hi, (.072, .052, .036, .022), FIL[1:], 5 + x, lambda P, F=F, l=l: (F(P)[0] < .98) & (np.linalg.norm(P - l.Sh, axis=1) > .15)); heap(K, 'fruit_arm' + s, L, base, l.wA, 2700)
        hs = S_ = K.S['hand'] * (1. if x > 0 else 1.05); a = nrm(l.Wr - l.El); u_ = A([0, .15, 1.]); g = nrm(u_ - a * (a @ u_)); pn = np.cross(a, g) * x; R_ = np.stack([a, g, pn], 1); q = lambda *v: l.Wr + R_ @ (A(v) * hs); L = []
        for y, k in zip((-.0495, -.0165, .0165, .0485), (.90, 1.0, 1.02, .94)): d = q(.190 * k, y * 1.05, .010) - q(.066, y, -.008); ln = np.linalg.norm(d); L.append(('root', q(.066, y, -.008) + d * .22, -d, ln / 3.05, .3))
        d = q(.100, .088, .046) - q(.004, .050, .008); L.append(('root', q(.004, .050, .008) + d * .22, -d, np.linalg.norm(d) / 3.0, .95)); L += [('apple', q(.050, yy, -.030), -pn, .042) for yy in (-.040, .004, .044)] + [('ball', q(.076, yy, -.022), -pn, .020, .2) for yy in (-.058, -.033, 0, .033, .058)]
        palm = lambda P, R_=R_, l=l, hs=hs: (lambda v: blend(.022, rbox(v, (.046, 0, -.006), (.046, .060, .026), .024), cap(v, (-.05, 0, 0), (.01, 0, -.002), .046, .048)) * hs)((P - l.Wr) @ R_ / hs)
        L += [('pod', q(.030, .0, .026), g, .050), ('pod', q(.056, .0, .026), g, .045), ('lemon', q(-.022, .030, -.030), g, .036), ('lemon', q(-.022, -.026, -.030), g, .036), ('fig', q(-.020, .050, .012), -a, .034), ('fig', q(-.020, -.050, .008), -a, .034)]; heap(K, 'fruit_hand' + s, L, palm, wh[s]['w'], 1750, h=.0056, res=1.1, rigid=False)
        T, Q = l.T, l.Q; L = [('water', T.at(.42) + A([0, 0, .015]), T.y, .176), ('pumpkin', l.Kn + A([.004 * x, .012, .070]), (0, .1, 1), .125), ('cabbage', Q.at(.58), Q.y, .186, .2 + .6 * (x > 0))]; base = lambda P, l=l: l.leg(P) + .050; lo, hi = around([T.at(.0), l.Kn, Q.at(.95)], .17); lo[1] = .09
        L = fill(base, L, lo, hi, (.070, .050, .034, .022), FIL[1:], 11 + x, lambda P, Q=Q: P[:, 1] > .13); heap(K, 'fruit_leg' + s, L, base, l.wL, 2300)
        f = wf[s]['f']; yaw = .20 * x; fd = A([np.sin(yaw), 0, np.cos(yaw)]); fn = np.cross([0, 1., 0], fd) * x; o = A([l.An[0], 0, l.An[2]]); at = lambda u, v, y: o + fd * u + fn * v + A([0, y, 0]); base = lambda P, f=f: np.maximum(f(P) + .022, .006 - P[:, 1]); L = [('beet', at(.178, v, .052), fd * -1. + A([0, .25, 0]), .046) for v in (-.096, -.032, .034, .096)] + [('onion', at(-.11, 0, .075), (0, .6, -1) @ np.eye(3), .075)]
        L = fill(base, L, *[b + A(c) for b, c in zip(around([at(.05, 0, .06)], .20), ((0, .05, 0), (0, 0, 0)))], (.055, .040, .024), FIL[2:], 23 + x, lambda P: P[:, 1] > .05); heap(K, 'fruit_foot' + s, [(a_, A([c[0], max(c[1], r * .9), c[2]]), *r_) for a_, c, *r_ in L for r in [r_[1]]], base, wf[s]['w'], 1150)
    # ------------------------------------------------------------ the emperor's face
    skull = lambda P: blend(.05, ell((P - HC) / hk, (0, .045, -.015), (.104, .112, .116)), ell((P - HC) / hk, (0, -.070, .020), (.078, .070, .074)), cap((P - HC) / hk, (0, -.06, -.03), (0, -.26, -.06), .09, .09)) * hk
    L = [('melon', H(0, .088, .024), (0, 1, .12), .120 * hk), ('pear', H(0, -.046, .146), (0, 1, -.32), .036 * hk), ('apple', H(.078, -.062, .086), (.6, .5, .7), .050 * hk, .55), ('peach', H(-.078, -.062, .086), (-.6, .5, .7), .050 * hk, .9), ('eye', H(.050, -.012, .126), (-.10, .0, 1), .0200 * hk), ('eye', H(-.050, -.012, .126), (.10, .0, 1), .0200 * hk),
         ('choke', H(.0, -.205, .030), (0, -.6, 1), .060 * hk), ('onion', H(.075, -.215, .0), (.5, -.4, .6), .055 * hk), ('onion', H(-.075, -.215, .0), (-.5, -.4, .6), .055 * hk), ('pumpkin', H(.01, .205, -.030), (.1, 1, -.1), .088 * hk)]
    for sx in (1, -1): L += [('pod', H(.053 * sx, .010, .130), (sx, -.10, -.35), .030 * hk), ('pod', H(.053 * sx, -.033, .124), (-sx, -.05, .35), .025 * hk), ('corn', H(.058 * sx, .034, .128), (sx, .22, -.45), .034 * hk), ('corn', H(.128 * sx, -.020, .0), (.25 * sx, 1, 0), .046 * hk), ('pod', H(.036 * sx, -.086, .136), (sx, -.42, -.35), .030 * hk), ('ball', H(.011 * sx, -.104, .134), (0, 0, 1), .0140 * hk, .9), ('burr', H(.040 * sx, -.136, .098), (sx, -.5, .6), .030 * hk), ('burr', H(.074 * sx, -.116, .066), (sx, -.3, .5), .029 * hk), ('burr', H(.100 * sx, -.085, .035), (sx, 0, .5), .027 * hk), ('burr', H(.022 * sx, -.168, .098), (sx, -1, .5), .030 * hk), ('apple', H(.105 * sx, .150, .020), (sx, 1, .4), .044 * hk, .2), ('lemon', H(.075 * sx, .170, .085), (sx, .5, .6), .032 * hk), ('fig', H(.060 * sx, .165, -.120), (sx, .6, -.6), .045 * hk)]
    L += [('ball', H(0, -.112, .136), (0, 0, 1), .0130 * hk, .9), ('burr', H(0, -.145, .112), (0, -.5, 1), .032 * hk), ('burr', H(0, -.196, .088), (0, -1, .5), .026 * hk)]
    hair = lambda P: (lambda q: ((q[:, 2] < .035) | (q[:, 1] > .135)) & (q[:, 1] > -.10))((P - HC) / hk); L = fill(skull, L, H(-.15, -.12, -.17), H(.15, .20, .12), (.024 * hk,), (('ball',),), 31, hair, 2600, .80); heap(K, 'fruit_face', L, skull, Wt(Head=1), 5200, h=.0046, res=1.5)
    E = [(H(np.sin(a) * .105, .150 + .03 * np.cos(a), -.03 + np.cos(a) * .09), A([np.sin(a), 1.1, np.cos(a) * .8]), .125 * hk, A([np.sin(a) * .25, -.05, np.cos(a) * .2])) for a in np.linspace(0, 2 * pi, 15)[:-1]]; ears(K, 'grain', E, Wt(Head=1), each=92)
    # ------------------------------------------------------------ the garland of flowers across his chest
    hug = lambda P: trunk(P)[0]; C = girdle(hug, [(.95, 1.30 + low[1]), (.55, 1.22 + low[1]), (.1, 1.11 + low[1]), (-.35, 1.02 + low[1]), (-.80, .93 + low[1]), (-1.25, .86 + low[1])], .012, (0, -.02), n=60); rg = np.random.default_rng(9); F = []
    for i, c in enumerate(C[::2]):
        for v in (-.045, .045): n_ = nrm(c * [1, 0, 1] + [0, .25, 0]); F.append((c + A([0, v, 0]) + n_ * .012 * rg.random(), n_ + rg.normal(0, .22, 3), rg.uniform(.038, .052), ('rose', 'daisy', 'marigold', 'violet', 'poppy', 'corn', 'prim', 'marigold')[int(rg.random() * 8)]))
    flowers(K, 'garland', F, K.wT, each=70)
    return K
