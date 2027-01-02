"""Osman's dead: the swordsman he raises, the two archers who shoot beside him, and the banner that calls more of them.   python dead.py risen|archer|banner out.pkl

They were janissaries of the line, so they wear the plain white felt cap with its flap and a brass plate, and what is left of a red coat; the swordsman still has his sabre and
his round shield, the archer his bow. They are seen small and in crowds, so bones are thicker than real ones and there are fewer ribs. The skull is built as one is: a long
dome, a ridge over two squarish pits, cheekbones that stand off the sides, a nose like an upturned heart, two rows of teeth and a separate jaw.
The banner is a horse-tail standard: a pole with a crescent and ball, tails of dyed hair under it, and a split red flag."""
from common import *
from kratt import tube, turnm
from osman import RAMPS   # his colours
from ornament import PLATE, VINE
from condamne import lay
S = dict(hand=1.34, head=1.36, leg=.98, wide=.95, arm=1., tris=.60)

def man(bow):
    own = lambda J, HC: [('Plume', 'Head', HC + A([0, .24, -.12])), ('PlumeTip', 'Plume', HC + A([0, -.02, -.20])), ('SkirtF', 'Hips', J['hips'] + A([0, .0, .10])), ('SkirtB', 'Hips', J['hips'] + A([0, .0, -.10]))] + ([('String', 'Weapon', A([-.115, 0, 0.])), ('Nock', 'String', A([-.115, 0, 0.]))] if bow else [('Shield', 'Root', A([1.4, 1., 0]))])
    K = kit(S, own); J, HC, H, hk, add, Wt, metal, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.metal, K.value, K.up; py = lambda x, y, z: A([x, y + dy, z]); gold = lambda t, k0=.0: metal('gilt', k0=k0)(t)
    def bonep(t, k0=.06): k = value(t) + k0; c = tone(k, 'bone'); return mix(c, c * [.62, .52, .50], .6 * sst(.65, .30, t['ao']))
    # ---- the skull
    def skull(P):
        q = (P - HC) / hk; X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); d = blend(.045, ell(X, (0, .034, -.020), (.110, .112, .130)), ell(X, (0, .020, .045), (.088, .085, .075))); d = blend(.022, d, rbox(X, (0, -.058, .070), (.040, .040, .040), .028)); d = blend(.014, d, cap(X, (.012, .034, .116), (.078, .036, .082), .0150, .0120))
        d = blend(.012, d, cap(X, (.050, -.030, .096), (.098, -.022, .040), .0165, .0100), cap(X, (.098, -.022, .040), (.108, -.008, -.015), .0100, .0090)); d = smax(d, -ell(X, (.118, -.004, .050), (.026, .040, .032)), .014)
        d = smax(d, -rbox(X, (.043, .004, .125), (.0275, .0235, .050), .018, turnm(0, 0, -.18)), .010); d = smax(d, -np.maximum(np.minimum(ell(X, (.0085, -.036, .115), (.0105, .0140, .040)), cap(X, (0, -.018, .09), (0, -.014, .13), .0075)), -9), .006)
        ty = X[:, 0] * 1.; d = blend(.006, d, smax(smax(np.abs(np.hypot(X[:, 0], (X[:, 2] - .050) * .80) - .046) - .0085, np.abs(X[:, 1] + .081) - .0135, .005), -X[:, 2] + .040, .01)); d = d + .0050 * np.exp(-((((np.arctan2(X[:, 0], X[:, 2] - .050) * 5.2 + .5) % 1 - .5) / .13) ** 2)) * np.exp(-((X[:, 1] + .083) / .013) ** 2) * (X[:, 2] > .05)
        j = blend(.012, cap(X, (.094, -.030, -.005), (.082, -.108, .012), .0140, .0130), cap(X, (.082, -.108, .012), (.030, -.136, .088), .0135, .0165), cap(X, (0, -.138, .094), (.030, -.136, .088), .0185, .0165)); lt = smax(smax(np.abs(np.hypot(X[:, 0], (X[:, 2] - .046) * .80) - .043) - .0075, np.abs(X[:, 1] + .112) - .0120, .005), -X[:, 2] + .040, .01); j = blend(.005, j, lt) + .0045 * np.exp(-((((np.arctan2(X[:, 0], X[:, 2] - .046) * 5.2) % 1 - .5) / .13) ** 2)) * np.exp(-((X[:, 1] + .108) / .011) ** 2) * (X[:, 2] > .05); return np.minimum(d, j) * hk * .9
    def skullp(t):
        q = (t['P'] - HC) / hk; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; c = bonep(t, .12); pit = sst(1.15, .85, np.hypot((x - .043) / .0275, (y - .004) / .0240)) * (z > .03) * sst(.108, .098, z + .0 * x); c = mix(c, A([.05, .03, .07]), pit); nose = sst(1.2, .8, np.hypot((x - .006) / .0135, (y + .032) / .0170)) * (z > .05) * sst(.108, .100, z); c = mix(c, A([.10, .05, .07]), nose)
        tt = ((np.abs(y + .081) < .0125) | (np.abs(y + .112) < .011)) * (z > .055) * 1.; c = mix(c, tone(value(t) + .20, 'bone'), .6 * tt); c = mix(c, A([.10, .05, .06]), sst(.0045, .0025, np.abs(y + .0965)) * (z > .055)); e = np.hypot((x - .043) / .0160, (y - .003) / .0145); f = sst(1.25, .2, e) * (z > .03) * pit; c = mix(c, tone(.35 + .6 * f, 'soul'), sst(0, .5, f)); return glow(c, f)
    add('skull', skull, H(-.135, -.175, -.165), H(.135, .165, .155), 1350, Wt(Head=1), skullp, h=.0050, res=1.9, stuff=dict(soul='none'))
    # ---- the cap of white felt, its top folded over behind
    def cap_(P):
        q = (P - HC) / hk; x, y, z = q.T; zc = prof(y, [(.03, -.008), (.15, -.018), (.30, -.060)]); w = prof(y, [(.03, .122), (.10, .120), (.22, .108), (.31, .116)]); b = prof(y, [(.03, .138), (.10, .134), (.22, .098), (.31, .070)]); zz = z - zc; r = (np.sqrt((x / w) ** 2 + (zz / b) ** 2) - 1) * np.minimum(w, b); low = .052 - .10 * sst(.06, -.08, z); d = smax(r - .006 * np.exp(-((y - low - .016) / .012) ** 2) - .003 * np.sin(y * 60 + 5 * x), np.maximum(low - y, y - .305), .018)
        fl = curve([(0, .285, -.065), (0, .300, -.135), (0, .190, -.190), (0, .020, -.205), (0, -.170, -.215), (0, -.300, -.235)], 24); T, O, D = along(q, fl); f = smax(np.hypot(O[:, 1], O[:, 2]) - .0135 - .005 * np.sin(x * 50 + 1), np.abs(O[:, 0]) - prof(T, [(0, .105), (.4, .096), (1, .125)]) + .018 * np.abs(np.sin(x * 46)) * sst(.85, 1, T), .008); return blend(.014, d, f) * hk * .85
    def capp(t):
        q = (t['P'] - HC) / hk; x, y, z = q.T; k = value(t); c = tone(k - .02, 'white') * [1.0, .96, .88]; stain = sst(.50, .75, noise(t['P'], 11)) * .5; c = mix(c, c * [.72, .62, .54], stain); low = .052 - .10 * sst(.06, -.08, z); b = sst(.034, .030, y - low) * (z > -.15); c = dark(mix(c, tone(k - .02, 'madder'), b), b, .3); p = np.hypot(x / .030, (y - .125) / .052); on = (z > .05) * sst(1.06, .98, p); pl = gold(t, .08); pl = mix(pl, tone(k - .18, 'gilt'), sst(.12, .05, np.abs(p - .66))); return dark(mix(c, pl, on), on, .4)
    yv = lambda P: (P[:, 1] - HC[1]) / hk; bk = lambda P: sst(-.10, -.17, (P[:, 2] - HC[2]) / hk); add('cap', cap_, H(-.145, -.33, -.26), H(.145, .33, .16), 620, Wt(Head=lambda P: 1 - bk(P) * sst(.28, .10, yv(P)) + .01, Plume=lambda P: bk(P) * sst(.28, .10, yv(P)) * sst(-.22, -.02, yv(P)), PlumeTip=lambda P: bk(P) * sst(-.02, -.22, yv(P))), capp, h=.0070, res=1.2, stuff=dict(white='felt'))
    # ---- spine, ribs, hips
    RC = [curve([py(.02, y, -.090), py(.55 * a, y + .002, -.120), py(a, y - .28 * d, -.045), py(a * .96, y - .72 * d, .050), py(a * .50, y - .92 * d, .105), py(.016, y - .55 * d, .118)], 22) for y, a, d in ((1.500, .115, .065), (1.432, .150, .088), (1.362, .160, .105), (1.290, .155, .112))]
    def trunk(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); d = tube(P, curve([py(0, 1.63, -.02), py(0, 1.50, -.085), py(0, 1.30, -.095), py(0, 1.12, -.040), py(0, .98, -.035)], 20), [(0, .030), (1, .036)]) + .007 * np.cos(P[:, 1] * 150)
        for c in RC: d = blend(.006, d, tube(X, c, [(0, .018), (.6, .0195), (1, .0165)]))
        d = blend(.010, d, rbox(P, py(0, 1.40, .122), (.022, .075, .012), .010), tube(X, curve([py(.01, 1.505, .105), py(.10, 1.525, .085), J['shoulder'] + [0, .02, 0]], 10), [(0, .018), (1, .022)])); d = blend(.02, d, tube(X, curve([py(.02, 1.47, -.11), py(.12, 1.44, -.125), py(.20, 1.49, -.06)], 8), [(0, .016), (.5, .026), (1, .020)]))
        return blend(.02, d, smax(ell(X, py(.085, .99, -.01), (.085, .085, .080)), -ell(X, py(.060, 1.02, .07), (.075, .075, .085)), .015))
    wB = Wt(Hips=lambda P: sst(1.12 + dy, 1.03 + dy, P[:, 1]), Spine=lambda P: sst(1.03 + dy, 1.12 + dy, P[:, 1]) * sst(1.26 + dy, 1.16 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.16 + dy, 1.26 + dy, P[:, 1]) * sst(1.60 + dy, 1.54 + dy, P[:, 1]), Neck=lambda P: sst(1.54 + dy, 1.60 + dy, P[:, 1]))
    add('trunk', trunk, py(-.30, .88, -.17), py(.30, 1.66, .16), 1900, wB, bonep, h=.0066)
    def neck(P): return tube(P, curve([py(0, 1.57, -.045), H(0, -.07, -.03)], 6), [(0, .034), (1, .034)]) + .006 * np.cos(P[:, 1] * 150)
    add('neck', neck, py(-.06, 1.52, -.10), H(.06, .0, .06), 110, Wt(Neck=1), bonep, h=.007)
    # ---- what is left of his coat: one shoulder, a sash, torn skirts before and behind
    def sec(P): return np.arctan2(P[:, 0], P[:, 2] / .80), np.hypot(P[:, 0], P[:, 2] / .80)
    def rag(P):
        th, r = sec(P); y = P[:, 1] - dy; a = np.abs(th); n = noise(P * [1, 1, 1], 22); R = prof(y, [(1.02, .172), (1.20, .178), (1.38, .200), (1.50, .185), (1.56, .12)]); op = .55 + .75 * sst(1.12, 1.35, y) - .35 * sst(1.44, 1.54, y) + .5 * (n - .5) + .30 * (P[:, 0] > 0) * sst(1.2, 1.4, y); hole = .030 - 9 * (n < .70) * 1.; d = np.abs((r - R) * .8 - .006 * np.sin(th * 9 + y * 20)) - .0095; return smax(smax(d, (op - a) * r, .006), np.maximum(y - 1.55, 1.04 - y), .008)
    def ragp(t): th, r = sec(t['P']); inn = sst(.1, -.2, (t['N'] * nrm(t['P'] * [1, 0, 1.2])).sum(1)); k = value(t) - .02; c = mix(tone(k, 'madder'), tone(k - .1, 'hide2'), inn); w = sst(.48, .75, noise(t['P'], 15)); return mix(c, c * [.62, .58, .60], .6 * w)
    add('rag', rag, py(-.27, 1.0, -.21), py(.27, 1.58, .20), 620, Wt(Hips=lambda P: sst(1.10 + dy, 1.02 + dy, P[:, 1]), Spine=lambda P: sst(1.02 + dy, 1.10 + dy, P[:, 1]) * sst(1.25 + dy, 1.14 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.14 + dy, 1.25 + dy, P[:, 1])), ragp, h=.0076, res=.9, stuff=dict(madder='wool'))
    def sash(P): th, r = sec(P); y = P[:, 1] - dy - 1.045 - .02 * np.sin(th + .6); return smax(np.abs((r - .176 - .008 * np.abs(np.sin(y * 60 + np.sin(th * 3)))) * .8) - .018, np.abs(y) - .050, .014)
    add('sash', sash, py(-.23, .95, -.19), py(.23, 1.14, .19), 260, Wt(Hips=.8, Spine=.2), lambda t: tone(value(t) + .04, 'sky'), h=.0085)
    def sk(P): th = np.arctan2(P[:, 0], P[:, 2] / .86); r = np.hypot(P[:, 0], P[:, 2] / .86); y = P[:, 1] - dy * .5; v = np.clip((1.03 - y) / .5, 0, 1.2); return th, r, y, v, prof(y, [(.40, .285), (.70, .235), (.92, .195), (1.04, .178)]) + v * .016 * np.sin(th * 7 + 1)
    def skirt(P): th, r, y, v, R = sk(P); a = np.abs(th); hem = .50 + .10 * np.abs(np.sin(th * 4.3)) + .11 * np.abs(np.sin(th * 9.7 + 1)) + .05 * np.sin(th * 23); return smax(smax(np.abs(r - R) * .8 - .0095, (np.abs(a - pi / 2) * -1 + .34 + .10 * v) * r, .006), np.maximum(y - 1.03, (hem - y) * .75), .007)
    fb = lambda P: sst(-.05, .05, P[:, 2]); dn = lambda P: sst(1.0 + dy, .78 + dy, P[:, 1]); add('skirt', skirt, A([-.33, .36, -.28]), A([.33, 1.10, .28]), 620, Wt(Hips=lambda P: 1 - dn(P), SkirtF=lambda P: dn(P) * fb(P), SkirtB=lambda P: dn(P) * (1 - fb(P))), lambda t: mix(ragp(t), tone(value(t) + .02, 'hide2'), sst(.64, .56, t['P'][:, 1] - dy * .5) * .7), h=.0080, res=.9, stuff=dict(madder='wool'))
    # ---- limbs
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr, Th, Kn, An = [J[k] * m for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle')]; knob = lambda a, b, r, e0=.15, e1=.15: [(0, r * 1.75), (e0, r), (1 - e1, r), (1, r * 1.75)]
        L = Limb(Sh, El); add('humerus' + s, lambda P, L=L: tube(P, A([L.at(-.02), L.at(.5, .006), L.at(.97)]), knob(0, 0, .0235)), *around([Sh, El], .06), 210, Wt(**{'UpperArm_' + s: 1}), bonep, h=.0066)
        F = Limb(El, Wr); add('radius' + s, lambda P, F=F: np.minimum(tube(P, A([F.at(.0, .012), F.at(.5, .024), F.at(1., .012)]), knob(0, 0, .0165)), tube(P, A([F.at(-.03, -.010), F.at(.5, -.020), F.at(.98, -.012)]), [(0, .030), (.2, .0165), (1, .020)])), *around([El, Wr], .06), 260, Wt(**{'Forearm_' + s: 1}), bonep, h=.0062)
        L = Limb(Th, Kn); add('femur' + s, lambda P, L=L: tube(P, A([L.at(-.03), L.at(.5, .0, .012), L.at(.97)]), knob(0, 0, .0285)), *around([Th, Kn], .07), 240, Wt(**{'Thigh_' + s: 1}), bonep, h=.0070)
        G = Limb(Kn, An)
        def shin(P, G=G, An=An, x=x):   # a shinbone in the remains of a boot
            d = tube(P, A([G.at(-.02), G.at(.5), G.at(1.)]), [(0, .046), (.18, .026), (1, .024)]); q = (P - An) @ turnm(.28 * x, 0, 0); X, Y, Z = q[:, 0], q[:, 1] + An[1], q[:, 2]; t, r, a = G(P); top = .46 + .09 * np.sin(a * 3 + x) + .04 * np.sin(a * 8); b = smax(np.abs(r - prof(t, [(.4, .066), (.8, .052), (1.1, .056)])) - .011, np.maximum(top - t, t - 1.05) * G.L, .008); w = prof(Z, [(-.08, .034), (.06, .056), (.15, .042), (.215, .012)]); f = smax((np.sqrt((X / w) ** 2 + (np.maximum(Y - .018, 0) / np.maximum(prof(Z, [(-.08, .08), (-.01, .105), (.06, .090), (.14, .058), (.22, .046)]), .01)) ** 2) - 1) * np.minimum(w, .04) * .8, np.maximum(-Y, np.maximum(-.085 - Z, Z - .220)), .008); return np.minimum(d, blend(.012, b, f))
        lo, hi = around([Kn, An], .11); lo[1] = -.01; hi[2] = An[2] + .26; add('shin' + s, shin, lo, hi, 430, Wt(**{'Shin_' + s: lambda P: sst(.085, .15, P[:, 1]), 'Foot_' + s: lambda P: sst(.15, .085, P[:, 1])}), lambda t, G=G: (lambda q: mix(bonep(t), tone(value(t) + .0, 'hide2'), np.maximum(sst(.038, .044, q[1]) * (q[0] > .3), t['P'][:, 1] < .10)))(G(t['P'])), h=.0076)
        K.fist(s, x, F, Wr, 'bone', tris=210)
    wW = Wt(Weapon=1)
    if bow:
        bw = curve([(-.030, -.605, 0), (-.062, -.555, 0), (-.112, -.500, 0), (-.085, -.400, 0), (-.022, -.270, 0), (.018, -.140, 0), (.004, 0, 0), (.018, .140, 0), (-.022, .270, 0), (-.085, .400, 0), (-.112, .500, 0), (-.062, .555, 0), (-.030, .605, 0)], 40)
        add('bow', lambda P: (lambda T, O, D: np.sqrt(O[:, 0] ** 2 + O[:, 1] ** 2 + (O[:, 2] * .7) ** 2) - prof(np.abs(T - .5) * 2, [(0, .021), (.15, .016), (.7, .0165), (1, .011)]))(*along(P, bw)), (-.16, -.64, -.05), (.06, .64, .05), 380, wW, lambda t: mix(tone(value(t) + .04, 'wine'), tone(value(t) + .05, 'hide2'), (np.abs(t['P'][:, 1]) < .07) * 1.), h=(.006, .009, .006), group=1, stuff=dict(wine='leather'))
        u = lambda P: np.clip(np.abs(P[:, 1]) / .53, 0, 1); add('string', lambda P: np.minimum(cap(P, (-.088, -.53, 0), (-.115, 0, 0), .0055), cap(P, (-.088, .53, 0), (-.115, 0, 0), .0055)), (-.14, -.55, -.02), (-.07, .55, .02), 110, Wt(Weapon=u, String=lambda P: 1 - u(P)), lambda t: tone(value(t) + .2, 'bone'), h=(.004, .010, .004), group=1, res=.6)
        def arr(P): X = P[:, 0] + .115; r = np.hypot(P[:, 1], P[:, 2]); return np.minimum(smax(r - .008, np.maximum(-X, X - .6), .003), np.minimum(smax(np.abs(P[:, 1]) - prof(X, [(.57, .010), (.62, .022), (.72, .001)]), np.maximum(np.abs(P[:, 2]) - .010, np.maximum(.57 - X, X - .72)), .003), smax(np.minimum(np.abs(P[:, 1]), np.abs(P[:, 2])) - .004, np.maximum(r - .030, np.maximum(.02 - X, X - .17)), .003)))
        add('arrow', arr, (-.13, -.04, -.04), (.62, .04, .04), 320, Wt(Nock=1), lambda t: glow(np.where((t['P'][:, 0] > .445)[:, None], tone(value(t) + .2, 'soul'), np.where((t['P'][:, 0] < .06)[:, None], tone(value(t) + .1, 'bone'), tone(value(t), 'wood'))), .8 * (t['P'][:, 0] > .445)), h=.0055, group=1); return K
    # ---- a sabre with a broad end, and a round shield of wound cane with a brass boss
    kc = curve([(0, -.05, 0), (0, .12, 0), (.010, .35, 0), (-.020, .62, 0), (-.110, .90, 0), (-.215, 1.08, 0)], 30)
    def kil(P):
        T, O, D = along(P, kc); nn = np.stack([D[:, 1], -D[:, 0], 0 * T], 1); s = np.einsum('ij,ij->i', O, nn); w = prof(T, [(0, .026), (.14, .028), (.60, .032), (.74, .046), (.90, .038), (1, .004)]); d = smax(np.abs(P[:, 2]) - .0135 * np.clip(1.05 - (s / w + 1) / 2 * .85, .12, 1), np.maximum(np.abs(s) - w, .10 - P[:, 1]), .003); r = np.hypot(P[:, 0], P[:, 2]); h_ = np.minimum(smax(r - .022, np.maximum(-.11 - P[:, 1], P[:, 1] - .09), .005), cap(P, (-.02, -.12, 0), (.045, -.135, 0), .026, .018)); return np.minimum(d, np.minimum(h_, blend(.006, cap(P, (-.10, .095, 0), (.10, .095, 0), .014, .014), ell(P, (0, .095, 0), (.034, .030, .026)))))
    add('sabre', kil, (-.26, -.18, -.04), (.13, 1.12, .04), 460, wW, lambda t: np.where((t['P'][:, 1] > .125)[:, None], mix(metal('steel', k0=-.02)(t), metal('rust')(t), .7 * sst(.45, .7, noise(t['P'], 16))), np.where((t['P'][:, 1] > .065)[:, None], gold(t), tone(value(t) + .04, 'hide2'))), h=(.0055, .008, .0050), group=1, res=1.1)
    sc = A([1.4, 1., 0]); R = .30
    def shield(P): q = P - sc; r = np.hypot(q[:, 0], q[:, 1]); z = q[:, 2] + .9 * r * r; return np.minimum(smax(np.abs(z) - .015 - .005 * np.abs(np.sin(r * 130)) * (r > .09) - .010 * sst(R - .035, R - .022, r), r - R, .008), ell(P, sc + [0, 0, .008], (.072, .072, .045)))
    def shieldp(t):
        q = t['P'] - sc; r = np.hypot(q[:, 0], q[:, 1]); a = np.arctan2(q[:, 0], q[:, 1]); k = value(t); c = tone(k, 'madder'); st = np.abs(((a / (2 * pi) * 8) % 1) - .5) * 2; c = mix(c, tone(k + .06, 'sack'), sst(.55, .45, st + .9 * np.abs(r / R - .62))); c = mix(c, gold(t, .04), np.maximum(sst(.076, .072, r), sst(R - .032, R - .027, r))); return mix(c, tone(k - .08, 'hide2'), t['N'][:, 2] < -.2)
    add('shield', shield, sc - [.33, .33, .13], sc + [.33, .33, .07], 430, Wt(Shield=1), shieldp, h=(.0085, .0085, .0065), group=1, res=1.1, stuff=dict(madder='straw')); return K

def banner():
    Sb = dict(hand=1., head=1., leg=1., wide=1., tris=.9); K = kit(Sb, lambda J, HC: []); add, value, metal = K.add, K.value, K.metal; gold = lambda t, k0=.05: metal('gilt', k0=k0)(t)
    TOP, L, N = 2.78, 1.16, 5; y1, y0 = 2.50, 1.30; bones = [('Root', None, A([0, 0, 0.])), ('Hips', 'Root', A([0, .04, 0.]))] + [('Flag%d' % i, 'Flag%d' % (i - 1) if i else 'Hips', A([.04 + L * i / N, (y0 + y1) / 2, 0.])) for i in range(N)] + [('Tail%d' % i, 'Hips', A([.07 * np.sin(i * 2.1), 2.52, .07 * np.cos(i * 2.1)])) for i in range(3)]
    K.bones[:] = bones; K.ids.clear(); K.ids.update({b[0]: i for i, b in enumerate(bones)}); K.grips.clear(); Wt = K.Wt
    def pole(P): r = np.hypot(P[:, 0], P[:, 2]); y = P[:, 1]; d = smax(r - .028 - .0035 * np.cos(np.arctan2(P[:, 0], P[:, 2]) * 2 + y * 22), np.maximum(-.1 - y, y - TOP + .1), .006); return np.min([d] + [smax(r - .040, np.abs(y - q) - .022, .004) for q in (.95, 1.24, 2.54)], 0)
    add('pole', pole, (-.06, -.1, -.06), (.06, TOP, .06), 700, Wt(Hips=1), lambda t: mix(mix(tone(value(t) + .02, 'wine'), tone(value(t) + .05, 'gilt'), sst(.35, .6, np.sin(np.arctan2(t['P'][:, 0], t['P'][:, 2]) * 2 + t['P'][:, 1] * 22))), gold(t), np.max([sst(.025, .022, np.abs(t['P'][:, 1] - q)) for q in (.95, 1.24, 2.54)], 0)), h=(.0062, .011, .0062), stuff=dict(wine='wood'))
    def top(P):
        q = P - [0, TOP, 0]; x, y, z = q.T; d = blend(.01, ell(P, (0, TOP - .08, 0), (.062, .050, .062)), ell(P, (0, TOP + .02, 0), (.044, .058, .044)), cap(P, (0, TOP - .15, 0), (0, TOP + .09, 0), .020, .014)); m = smax(np.hypot(x, y - .225) - .140, .112 - np.hypot(x, y - .258), .006); return blend(.008, d, smax(m * .9, np.abs(z) - .019, .006))
    add('top', top, (-.17, TOP - .18, -.09), (.17, TOP + .40, .09), 620, Wt(Hips=1), lambda t: gold(t), h=.0068, res=1.2)
    def flag(P): x, y, z = P[:, 0] - .03, P[:, 1], P[:, 2]; u = np.clip(x / L, -.1, 1.2); m = (y0 + y1) / 2; h_ = (y1 - y0) / 2 * (1 - .10 * u); cut = L - .42 * np.clip(1 - np.abs(y - m) / h_, 0, 1) ** 1.1 - .045 * np.abs(np.sin(y * 21)) - .02 * np.sin(y * 57); return smax(np.abs(z) - .0115, np.maximum(np.abs(y - m) - h_, np.maximum(-x, x - cut)), .006)
    def flagp(t):
        x, y = t['P'][:, 0] - .03, t['P'][:, 1]; m = (y0 + y1) / 2; h_ = (y1 - y0) / 2 * (1 - .10 * x / L); k = value(t) + .02 + .05 * np.sin(x * 16); c = tone(k, 'madder'); e = h_ - np.abs(y - m); b = sst(.105, .100, e); c = mix(c, tone(k - .02, 'sky'), b); g = lambda c, o: dark(mix(c, tone(k + .10, 'gilt'), o), o, .4); c = g(c, sst(.02, -.02, VINE(x * 4.6, .5 + (e - .050) / .085)) * sst(.095, .09, e) * sst(.006, .012, e)); c = g(c, np.maximum(sst(.008, .006, np.abs(e - .102)), sst(.012, .009, e)))
        # a moon with a skull in its arms
        X, Y = x - .36, y - m; cr = np.maximum(np.hypot(X, Y - .02) - .225, .180 - np.hypot(X - .055, Y - .02)); c = g(c, sst(.005, -.003, cr)); s = A([X - .035, Y - .02]); sk = np.minimum(np.hypot(s[0] / 1., (s[1] - .025) / .92) - .078, np.maximum(np.abs(s[0]) - .042, np.abs(s[1] + .060) - .038)); ey = np.minimum(np.hypot(np.abs(s[0]) - .032, s[1] - .012) - .0215, np.minimum(np.hypot(s[0] / .7, s[1] + .030) - .011, np.maximum(np.abs(np.abs(s[0]) - .013) - .003, np.abs(s[1] + .078) - .018))); c = dark(mix(c, tone(k + .22, 'bone'), sst(.004, -.004, sk)), sst(.004, -.004, sk), .5); c = mix(c, tone(.12 + 0 * k, 'night'), sst(.003, -.003, ey)); w = sst(.55, .80, noise(t['P'] * [1, 1, 0], 9)); return mix(c, c * [.66, .62, .62], .5 * w + .35 * sst(.75, 1.1, x))
    def fw(i): a = lambda P: np.clip((P[:, 0] - .04) / L * N - .5, 0, N - 1); return lambda P: np.clip(1 - np.abs(a(P) - i), 0, 1) + 1e-5 * (i == 0)
    add('flag', flag, (.0, y0 - .05, -.03), (.06 + L, y1 + .05, .03), 900, Wt(**{'Flag%d' % i: fw(i) for i in range(N)}), flagp, h=(.0095, .0095, .0060), res=1.5)
    for i in range(3):
        a = i * 2.1; b = A([.05 * np.sin(a), 2.55, .05 * np.cos(a)]); o = A([np.sin(a), 0, np.cos(a)]); c = curve([b, b + o * .055 + [0, .03, 0], b + o * .085 + [0, -.16, 0], b + o * .080 + [0, -.42, 0], b + o * .060 + [0, -.66, 0]], 20)
        add('tail%d' % i, lambda P, c=c: (lambda T, O, D: np.sqrt((O * O).sum(1)) - prof(T, [(0, .016), (.25, .034), (.7, .044), (.95, .022), (1, .004)]) * (1 + .16 * np.sin(np.arctan2(O[:, 0], O[:, 2]) * 7 + T * 9)))(*along(P, c)), *around(c, .07), 300, Wt(**{'Tail%d' % i: 1}), lambda t, i=i: tone(value(t) + .03 + .12 * np.sin(t['P'][:, 0] * 300 + t['P'][:, 1] * 30), ('wine', 'bone', 'wine')[i]), h=.0080, stuff=dict(wine='hair', bone='hair'))
    # a heap of earth, with the heads of those it has called before
    SK = [(A([.20, .14, .17]), .6, -.1, .2), (A([-.23, .12, .12]), -.9, .0, -.3), (A([.02, .13, -.25]), 2.9, .1, .1)]
    def heads(P):
        d = np.full(len(P), 9.)
        for c, y, p, r in SK: q = (P - c) @ turnm(y, p, r); X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); e = blend(.03, ell(X, (0, .03, -.01), (.088, .088, .104)), rbox(X, (0, -.045, .055), (.040, .038, .034), .02)); e = blend(.012, e, cap(X, (.045, -.020, .07), (.082, -.014, .02), .014)); e = smax(e, -ell(X, (.036, .006, .10), (.025, .023, .040)), .008); e = smax(e, -ell(X, (0, -.028, .10), (.011, .016, .03)), .005); d = np.minimum(d, e)
        return np.minimum(d, np.minimum(tube(P, A([(-.34, .05, -.10), (-.14, .10, -.20), (.02, .07, -.38)]), [(0, .032), (.15, .018), (.85, .018), (1, .032)]), tube(P, A([(.36, .05, -.06), (.24, .09, .04), (.10, .06, .36)]), [(0, .030), (.15, .017), (.85, .017), (1, .030)])))
    def headsp(t):
        c = tone(value(t) + .08, 'bone'); c = mix(c, c * [.55, .45, .45], .7 * sst(.65, .3, t['ao']))
        for p, y, a, r in SK: q = (t['P'] - p) @ turnm(y, a, r); e = np.hypot((np.abs(q[:, 0]) - .036) / .022, (q[:, 1] - .006) / .020); on = sst(1.1, .5, e) * (q[:, 2] > .02) * (q[:, 2] < .095); c = glow(mix(c, tone(.9 - .5 * e, 'soul'), on), on)
        return c
    add('heads', heads, (-.42, -.02, -.44), (.42, .28, .40), 900, Wt(Root=1), headsp, h=.0075, res=1.2)
    def heap(P): r = np.hypot(P[:, 0], P[:, 2]); n = noise(P, 16) * .05 + noise(P, 45) * .022; return (P[:, 1] - .135 * np.exp(-(r / .24) ** 2) * 1.15 - n + .055 + .10 * sst(.34, .50, r)) * .7
    add('heap', lambda P: smax(heap(P), -.03 - P[:, 1], .01), (-.52, -.03, -.52), (.52, .26, .52), 520, Wt(Root=1), lambda t: tone(value(t) - .04, 'bark') * [1.08, .92, .80], h=.011, res=.7, stuff=dict(bark='sandstone')); return K
ALL = dict(risen=(lambda: man(False), 'RISEN'), archer=(lambda: man(True), 'ARCHER'), banner=(banner, 'BANNER'))
if __name__ == '__main__': f, m = ALL[sys.argv[1]]; finish(sys.argv[1].capitalize(), f, sys.argv[2], 1536, 1024, moves='dead_moves:' + m)
