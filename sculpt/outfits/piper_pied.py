"""MacCrimmon as the Pied Piper of Hamelin, who in 1284 rid the town of its rats and, when he was not paid, came back for the children. Richard Verstegan told the story to the English in 1605 and was the first to call him
the "pied" piper, for a coat of many colours; the travelling painter Augustin von Moersperg had copied the church window with him on it in 1592. So everything he wears is halved: red where the other side is yellow.
Over it a green hood, thrown back, its hem cut into leaves and its long tail hanging down behind, and a hat with a peak like a beak. Three of the rats did not drown."""
from outfit import *
from surface import FEEL
RAMPS.update({'pied red': ['2a0612', '5e0c1a', '9c1a20', 'cc3226', 'ea5a3c', 'fb9876', 'ffe0cc'], 'pied yellow': ['4a2408', '8a4c0a', 'c47c10', 'e8a81e', 'f8ca44', 'fde48a', 'fff8d8'], 'pied green': ['08201a', '103c2c', '1c5e3a', '2f8248', '58a85e', '9cd294', 'e8fadc'],
              'rat grey': ['120e16', '2a2430', '48404c', '6c626a', '948a8c', 'c0b8b4', 'f0ece6'], 'rat pink': ['4c1a26', '8c4048', 'c87472', 'eca096', 'fac4b6', 'ffe2d8', 'ffffff']})
MATERIAL.update({'pied red': 'wool', 'pied yellow': 'wool', 'pied green': 'wool', 'rat grey': 'hair', 'rat pink': 'skin'})
RED, YEL, GRN = 'pied red', 'pied yellow', 'pied green'

def rat(K, name, at, face, up, s, tail, w, tris=560):
    "a rat that sits at a place, looks along face, and is s long without its tail. tail: where that goes"
    f = nrm(A(face, float)); u = A(up, float); u = nrm(u - f * (u @ f)); r = np.cross(u, f); at = A(at, float); M = np.stack([r, u, f], 1); tl = curve([at - f * s * .30 + u * s * .16] + [A(p, float) for p in tail], 20); value = K.value
    def q_(P): q = (P - at) @ M / s; X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return q, X
    def f_(P):
        q, X = q_(P); d = blend(.10, ell(q, (0, .22, -.14), (.20, .22, .27)), ell(q, (0, .30, .16), (.135, .145, .19))); d = blend(.06, d, cap(q, (0, .34, .26), (0, .285, .50), .115, .045)); d = np.minimum(d, smax(ell(X, (.125, .47, .24), (.085, .095, .035)), -ell(X, (.125, .475, .275), (.055, .065, .03)), .01)); d = np.minimum(d, ell(X, (.072, .375, .375), (.026, .028, .026)))
        d = np.min([d, ell(q, (0, .29, .535), (.024, .022, .02)), cap(X, (.085, .15, .16), (.06, .06, .28), .038, .024), cap(X, (.16, .05, -.16), (.155, .025, .03), .05, .032)], 0) * s; T, O, D = along(P, tl); return np.minimum(d, (np.sqrt((O * O).sum(1)) - s * (.040 * (1 - T) + .010)) * .9)
    def p_(t):
        q, X = q_(t['P']); k = value(t); hair = noise((t['P'] - at) @ M * [1, 1, .3], 330) - .5; c = tone(k - .02 + .30 * hair + .10 * sst(.2, .0, q[:, 1]), 'rat grey'); T, O, D = along(t['P'], tl); pink = ((O * O).sum(1) < (s * .052) ** 2) & (np.abs(q[:, 0]) < 9) & ((q[:, 2] < -.34) | (ell(q, (0, .22, -.14), (.20, .22, .27)) > .03) & (q[:, 2] < .0)) | (q[:, 2] > .512) | (ell(X, (.125, .475, .275), (.07, .08, .05)) < 0) | (q[:, 1] < .085) & ((q[:, 2] > .2) | (q[:, 2] > -.12) & (X[:, 0] > .10))
        c = mix(c, tone(k + .04 + .05 * np.sin(T * 120), 'rat pink'), pink * 1.); e = np.linalg.norm(X - [.072, .375, .375], axis=1); c = mix(c, tone(0 * k + .02, 'night'), sst(.036, .031, e)); return mix(c, A([1., 1, 1]), sst(.013, .009, np.linalg.norm(X - [.088, .388, .392], axis=1)) * .9)
    lo, hi = around(np.vstack([tl] + [at + M @ A(p) * s for p in ((.2, 0, -.4), (-.2, 0, -.4), (.2, .55, .5), (-.2, .55, .55))]), s * .09); K.add(name, f_, lo, hi, tris, w, p_, h=max(.0034, s * .019), res=1.5)

def build():
    K = dress('piper'); J, HC, H, hk, add, Wt, value, metal, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal, K.up, K.py; import piper as M_
    hq = inner(K, 'bonnet', 'hq', 'paint'); HO = H(0, .070, -.014); RH = M_.turn(0, -.10, .12); wPo = pick(K, ['pouch'])[0]['w']; wFl = pick(K, ['fly'])[0]['w']; pO = inner(K, 'pouch', 'uq'); O_ = dict(zip(pO.__code__.co_freevars, pO.__closure__))['O'].cell_contents; trunk = K.trunk; SL = [pick(K, ['sleeve' + s])[0] for s in 'LR']
    drop(K, ['sash', 'fly', 'brooch', 'sprig', 'bonnet', 'hatband', 'feather', 'pin', 'garter?'])
    # ------------------------------------------------------------ halved in red and yellow, and above the belt the other way round than below
    over(K, ['jerkin'], lambda t, c: (lambda k, x: mix(mix(tone(k, RED), tone(k, YEL), sst(-.0022, .0022, x)), mix(tone(k, YEL), tone(k, RED), sst(-.0022, .0022, x)), sst(.212, .216, np.abs(x))))(value(t) + .04, t['P'][:, 0])); skirt = inner(K, 'kilt', 'skirt'); HEM = M_.HEM
    def dag(P): th, r = sec(P); u = (th / (2 * pi) * 18) % 1 - .5; return P[:, 1] - dy - (HEM + .012 + .075 * (2 * np.abs(u)) ** 1.5)
    clip(K, ['kilt'], lambda P: -dag(P)); 
    def kiltp(t, c): P = t['P']; th, r, y, v, R, s = skirt(P); inn = (t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2]) < -.02 * r; k = value(t) - .03 - .05 * np.cos(2 * pi * s) * (np.abs(th) > .9); u = P[:, 0]; c = mix(tone(k, YEL), tone(k, RED), sst(-.0025, .0025, u)); e = dag(P); c = mix(c, tone(k + .04, GRN), sst(.017, .015, e)); return np.where(inn[:, None], tone(k - .12, GRN), c)
    over(K, ['kilt'], kiltp)
    for s, a, b in (('L', RED, YEL), ('R', YEL, RED)): dye(K, ['sleeve' + s, 'cuff' + s], saffron=a); dye(K, ['knee' + s], ruddy=b, ginger=b); dye(K, ['hose' + s], russet=b, oat=b); dye(K, ['shoe' + s, 'lace' + s], tan=YEL)
    dye(K, ['kerchief'], oat=GRN); dye(K, ['bag'], tan=GRN, umber='pied green'); dye(K, ['ribbon'], azure=RED, saffron=YEL); dye(K, ['cord'], saffron=YEL); dye(K, ['belt'], ebony='umber')
    # ------------------------------------------------------------ the hood lies on his shoulders, its hem cut into leaves
    NC = py(0, 1.50, -.005); under = lambda P: smin(trunk(P) - .016, np.minimum(SL[0]['f'](P), SL[1]['f'](P)) - .008, .05)
    def rch(P): q = P - NC; a = np.arctan2(q[:, 0], q[:, 2]); return np.sqrt((q[:, 0] * 1.06) ** 2 + (q[:, 1] * 1.02) ** 2 + (q[:, 2] * 1.18) ** 2), a
    def edge(P): m, a = rch(P); u = np.abs((a / (2 * pi) * 17) % 1 - .5) * 2; return .300 + .020 * np.cos(2 * a) - .062 * u ** 1.6 - m
    def cape(P): m, a = rch(P); e = edge(P); d = under(P); f = .010 * np.sin(a * 8.5 + .6) * sst(.14, .28, m); return smax(smax(np.abs(d - .020 - f) * .80 - .0095 - .003 * np.exp(-((e - .010) / .006) ** 2), -e, .006), np.maximum(.101 - np.hypot(P[:, 0], P[:, 2] - .006), NC[1] - .40 - P[:, 1]), .008)
    def capep(t): e = edge(t['P']); k = value(t); c = tone(k - .02, GRN); m, a = rch(t['P']); vein = np.abs((a / (2 * pi) * 17 + .5) % 1 - .5) * m; c = mix(c, tone(k - .22, GRN), .7 * sst(.0035, .0015, vein) * sst(.20, .26, m)); return mix(c, tone(k + .05, YEL), sst(.0125, .0105, e))
    def wCape(P): g = (.55 * sst(.215, .285, np.abs(P[:, 0])))[:, None]; l = P[:, 0] > 0; return Wt(Chest=1)(P) * (1 - g) + np.where(l[:, None], SL[0]['w'](P), SL[1]['w'](P)) * g   # it lies on the shoulders and leaves the arms alone
    add('cape', cape, (-.46, NC[1] - .40, -.34), (.46, NC[1] + .12, .36), 3000, wCape, capep, h=.0064, res=1.1)
    LT = curve([py(0, 1.525, -.115), py(.02, 1.47, -.235), py(.045, 1.30, -.285), py(.06, 1.08, -.325), py(.05, .86, -.365), py(.075, .70, -.385)], 30)
    add('tail', lambda P: (lambda T, O, D: (np.sqrt((O[:, 0]) ** 2 + O[:, 1] ** 2 + (O[:, 2] * 1.25) ** 2) - prof(T, [(0, .070), (.12, .052), (.4, .034), (.9, .026), (1, .014)]) * (1 + .10 * np.sin(np.arctan2(O[:, 0], O[:, 2]) * 3 + T * 14))) * .8)(*along(P, LT)), *around(LT, .085), 900, wFl, lambda t: (lambda T: mix(tone(value(t) - .02, GRN), tone(value(t) + .05, YEL), sst(.925, .935, T)))(along(t['P'], LT)[0]), h=.0060)
    # ------------------------------------------------------------ the hat, with a peak in front and turned up behind
    wH = Wt(Head=1); tp = A([0, .165, -.075])
    def crown(q): v = np.clip((q[:, 1] - .005) / .160, -.2, 1); c = np.maximum(v, 0) ** 1.5 * tp[2]; R = prof(v, [(-.2, .130), (0, .131), (.35, .121), (.7, .082), (.92, .040), (1, .016)]); return smax((np.hypot(q[:, 0], (q[:, 2] - c) / 1.10) - R - .003 * np.sin(v * 15 + 3 * q[:, 0] * 20)) * .78, np.maximum(-.016 - q[:, 1], q[:, 1] - .168), .010)
    def brim(q):
        th, r = np.arctan2(q[:, 0], q[:, 2] / 1.10), np.hypot(q[:, 0], q[:, 2] / 1.10); c = np.cos(th); sl = prof(np.abs(th), [(0, .02), (.35, .10), (1.0, 1.0), (1.8, 2.2), (pi, 2.6)]); out = prof(np.abs(th), [(0, .238), (.16, .215), (.5, .180), (1.0, .166), (2.0, .154), (pi, .152)]); y = q[:, 1] - .004 - (r - .126) * sl; n = np.sqrt(1 + sl * sl); return smax(np.abs(y) / n * .8 - .0070, np.maximum((r - out) * .8, .118 - r), .005), (out - r) * n, y
    def hat(P): q = hq(P)[0]; return np.minimum(crown(q), brim(q)[0]) * hk
    def hatp(t): q = hq(t['P'])[0]; b, e, y = brim(q); on = b < crown(q); k = value(t) - .03; c = np.where(on[:, None], mix(tone(k + .02, GRN), tone(k + .06, YEL), sst(.016, .013, e)), tone(k, GRN)); return mix(c, tone(k + .05, RED), sst(.021, .019, np.abs(q[:, 1] - .022)) * ~on)
    add('hat', hat, HO - A([.21, .05, .22]) * hk, HO + A([.21, .20, .29]) * hk, 1900, wH, hatp, h=.0056, res=1.1, stuff={GRN: 'felt'})
    at_ = lambda x, y, z: HO + RH @ A([x, y, z]) * hk; B0 = at_(.136, .035, .030)
    feather(K, 'plume', [B0, at_(.165, .100, -.030), at_(.190, .165, -.120), at_(.200, .190, -.235), at_(.195, .165, -.330)], .036, RED, Wt(Feather=1), tris=520, tip=YEL, lean=.2, barbs=22.)
    add('badge', lambda P: smax(np.linalg.norm((P - B0) * [.7, 1, 1], axis=1) - .019, -9 + 0 * P[:, 0], .001), B0 - .03, B0 + .03, 160, wH, metal('gold', k0=.06), h=.0036)
    # ------------------------------------------------------------ and the rats: on his shoulder, in his pouch, and on the tail of his hood
    sh = J['shoulder'] * [-1, 1, 1]; z = np.linspace(.35, 0, 300); top = A([-.215, 0, .030]); top[1] = (sh[1] + z)[int(np.argmax((lambda Q: np.minimum(cape(Q), np.minimum(SL[1]['f'](Q), trunk(Q) - .011)))(np.stack([0 * z + top[0], sh[1] + z, 0 * z + top[2]], 1)) < 0))] - .008
    rat(K, 'rat', top, (-.25, .0, 1), (.0, 1, .0), .185, [top + [.005, .010, -.100], top + [-.055, -.010, -.145], top + [-.110, -.070, -.120]], lambda P: wCape(np.tile(top, (len(P), 1))), tris=900)
    po = O_ + [-.012, -.100, .030]; rat(K, 'ratling', po + [0, .0, .012], (-.25, .95, .55), (-.1, -.3, 1), .145, [po + [.0, -.05, .0], po + [.0, -.06, -.01]], wPo)
    e = LT[24]; rat(K, 'rattler', e + [.0, -.01, -.022], (.10, 1, .05), (0, .0, -1), .165, [e + [.0, -.13, -.055], e + [-.035, -.18, -.060], e + [-.06, -.17, -.10]], wFl, tris=700)
    return K
