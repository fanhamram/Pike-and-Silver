"""The Green Man as John Barleycorn. The ballad was printed in London in about 1624 and is older than that: three men swear that John Barleycorn must die, plough him under, mow him down and grind him between
two stones, and he gets up again every time and proves the strongest man at last. He is the barley. At harvest the last sheaf was cut with care, because the spirit of the field lived in it, and was
plaited into a man or a wife and kept until spring. So he is bound out of straw, has a beard of barley, carries the last sheaf on his back, and wears the sickle that cut him in his belt."""
from outfit import *
from foliage import grad
RAMPS.update({'straw rope': ['3c1c10', '7a4618', 'b47c28', 'e0ac44', 'f6d078', 'fee8ac', 'fffbe2'], 'husk': ['2e1810', '5e3818', '946224', 'c29440', 'e2be6e', 'f6e0a4', 'fffbe4'], 'earth': ['180c10', '36201a', '5c3c26', '86603a', 'b08c5a', 'd8ba88', 'f4e6c4']})
MATERIAL.update({'straw rope': 'straw', 'husk': 'bark', 'earth': 'bark'})

def build():
    K = dress('greenman', ['mouthvines', 'leaves', 'leavesback', 'belt', 'lash?'], tris=.80); J, HC, H, hk, add, Wt, value, dy, py = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up, K.py
    dye(K, ['*'], vinegrey='straw rope', vinebrown='husk', vineolive='straw rope', leafolive='barley', rind='earth', barkgrey='husk', leafred='barley', leaforange='barley', leafgold='barley', leafrust='husk'); rg = np.random.default_rng(5)
    def on(f, p, out=.0): p = A(p, float); g = grad(f, p[None], .01)[0]; q = p - g * (f(p[None])[0] - out); return q, grad(f, q[None], .01)[0]
    top = lambda P: blend(.05, K.body(P), K.L['L'].arm(P), K.L['R'].arm(P)); wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    jag = lambda a, n, s=0: (noise(np.stack([np.cos(a) * n, np.sin(a) * n, 0 * a + s], 1), 1.) - .5)
    # ------------------------------------------------------------ a kilt of straw in two layers, and a rope of straw over it
    def kq(P): th = np.arctan2(P[:, 0], P[:, 2] / .86); r = np.hypot(P[:, 0], P[:, 2] / .86); return th, r, P[:, 1] - dy
    def layer(P, y1, y0, r1, r0, s): th, r, y = kq(P); v = np.clip((y1 - y) / (y1 - y0), -.1, 1.2); R = r1 + (r0 - r1) * np.maximum(v, 0) ** .85 + .016 * v * np.sin(th * 9 + s) + .0045 * np.sin(th * 58 + 3 * np.sin(th * 5 + s)) * sst(0, .2, v); return smax(np.abs(r - R) * .8 - .0125 * (1 - .45 * sst(.6, 1.1, v)), np.maximum(y - y1, y0 + .11 * jag(th, 9, s) + .05 * jag(th, 30, s + 2) - y), .006)
    def kilt(P): return np.minimum(layer(P, 1.075, .70, .205, .315, 0), layer(P, 1.075, .84, .225, .315, 2))
    def kiltp(t): th, r, y = kq(t['P']); l = layer(t['P'], 1.075, .84, .225, .315, 2) < .002; return straw(K, t, th * .26, y, .02 - .14 * (~l) * sst(.80, .95, y))
    lw = lambda P: sst(1.03, .84, P[:, 1] - dy); fr = lambda P: sst(-.12, .12, P[:, 2]); add('strawkilt', kilt, py(-.38, .60, -.35), py(.38, 1.10, .35), 2300, Wt(Hips=lambda P: 1.02 - lw(P), KiltF=lambda P: lw(P) * fr(P), KiltB=lambda P: lw(P) * (1 - fr(P))), kiltp, h=.0070, res=1.1); knees(K, ['strawkilt'], .70)
    def rope(P, C, r, n): T, O, D = along(P, C); e = nrm(np.cross(D, A([.3, .5, .2]))); a = np.arctan2((O * e).sum(1), (O * np.cross(D, e)).sum(1)); w = a * 2 / (2 * pi) + T * n; return np.sqrt((O * O).sum(1)) - r * (.86 + .22 * np.abs(np.cos(w * pi)) ** .7), w
    def ropes(name, L, tris, w, h=.0056):   # L: (places, how thick, how many turns)
        C = [(curve(A(p), 60), r, n) for p, r, n in L]; lo, hi = around(np.vstack([c for c, _, _ in C]), .05)
        def paint(t): q = [rope(t['P'], *c) for c in C]; i = np.stack([a for a, _ in q]).argmin(0); w = np.stack([b for _, b in q])[i, np.arange(len(i))]; return tone(value(t) + .02 - .20 * (np.abs(np.cos(w * pi)) < .30) + .08 * np.sin(w * 2 * pi * 7), 'straw rope')
        add(name, lambda P: np.min([rope(P, *c)[0] for c in C], 0), lo, hi, tris, w, paint, h=h, res=1.1)
    ring_ = lambda y, a0=0, n=17, out=.045, amp=.0: [on(K.body, py(np.sin(a) * .25, y + amp * np.sin(a * 2), np.cos(a) * .2), out)[0] for a in np.linspace(a0, a0 + 2 * pi, n)]
    knot = on(K.body, py(.07, 1.045, .2), .075)[0]
    ropes('ropebelt', [(ring_(1.060, out=.070), .020, 30), (ring_(1.022, 1., out=.078), .018, 30), ([knot + [-.03, .02, 0], knot + [.0, .025, .025], knot + [.03, 0, .02], knot + [.0, -.02, .015], knot + [-.03, .02, 0]], .016, 6), ([knot, knot + [-.03, -.09, .045], knot + [-.045, -.20, .060]], .013, 5), ([knot, knot + [.035, -.08, .045], knot + [.050, -.15, .055]], .013, 4)], 1500, Wt(Hips=lambda P: 1 - .75 * sst(1.0, .88, P[:, 1] - dy), KiltF=lambda P: .75 * sst(1.0, .88, P[:, 1] - dy), Spine=lambda P: .2 * (P[:, 1] > 1.02 + dy)))
    ropes('chestrope', [([on(K.body, py(x, y, z), .030)[0] for x, y, z in ((.20, 1.53, .02), (.17, 1.47, .15), (.08, 1.36, .2), (-.03, 1.25, .2), (-.14, 1.15, .15), (-.21, 1.10, .0), (-.17, 1.14, -.15), (-.05, 1.25, -.2), (.08, 1.38, -.2), (.17, 1.49, -.12), (.20, 1.53, .02))], .020, 30), ([on(K.body, py(x * -1, y, z), .046)[0] for x, y, z in ((.20, 1.53, .02), (.17, 1.47, .15), (.08, 1.36, .2), (-.03, 1.25, .2), (-.14, 1.15, .15), (-.21, 1.10, .0), (-.17, 1.14, -.15), (-.05, 1.25, -.2), (.08, 1.38, -.2), (.17, 1.49, -.12), (.20, 1.53, .02))], .020, 30)], 1300, wT)
    for s, x in (('L', 1), ('R', -1)):
        l = K.L[s]; f = lambda P, l=l: np.minimum(l.arm(P), l.leg(P)); wind = lambda Lm, t, out, f=f: [on(f, Lm.at(t, .09 * np.cos(a), .09 * np.sin(a)), out)[0] for a in np.linspace(0, 2 * pi, 11)]
        ropes('wristrope' + s, [(wind(l.F, .84, .020), .0165, 13), (wind(l.F, .70, .022), .0165, 13)], 420, Wt(**{'Forearm_' + s: 1})); ropes('shinrope' + s, [(wind(l.Q, .22, .024), .0165, 15), (wind(l.Q, .84, .022), .0165, 12)], 420, Wt(**{'Shin_' + s: 1}))
        # a cape of straw over each shoulder, like thatch
        U = l.U
        def cap_(P, l=l, x=x):
            q = P - (l.Sh + A([-.010 * x, .030, 0])); a = np.arctan2(q[:, 2], q[:, 0] * x); e = np.sqrt((q[:, 0] / .205) ** 2 + (np.minimum(q[:, 1], 0) / .250) ** 2 + (q[:, 2] / .205) ** 2); under = blend(.05, K.body(P), l.arm(P)); d = 9. + 0 * e
            for E, o, s_ in ((1.0, .030, 1), (.66, .052, 4)): d = np.minimum(d, smax(np.abs(under - o - .030 * e * E - .004 * np.sin(a * 46 + 2 * np.sin(a * 7)) * sst(.1, .4, e)) * .8 - .0115, (e - E - .34 * jag(a, 8, s_) - .16 * jag(a, 26, s_)) * .2, .006))
            return d, a, e
        sh = lambda P, x=x: .88 * sst(.17, .34, P[:, 0] * x); lo, hi = around([l.Sh + A([-.06 * x, .03, 0])], .33); add('thatch' + s, lambda P, c=cap_: c(P)[0], lo, hi, 1250, Wt(Chest=lambda P, h_=sh: 1 - h_(P), **{'UpperArm_' + s: sh}), lambda t, c=cap_: (lambda d, a, e: straw(K, t, a * .20, e * .25, .01 - .14 * sst(.05, .0, np.abs(e - .70))))(*c(t['P'])), h=.0072, res=1.05)
    # ------------------------------------------------------------ the last sheaf, tied across his back, spreading above his shoulders
    c = py(0, 1.30, -.300); sheaf = lambda P: P - c
    def bundle(P): q = P - c; y = q[:, 1]; a = np.arctan2(q[:, 0], q[:, 2]); R = prof(y, [(-.34, .125), (-.20, .085), (-.02, .062), (.16, .088), (.30, .135)]); e = np.hypot(q[:, 0] / 1.15, q[:, 2] / .80); return smax((e - R) * .75 - .005 * np.sin(a * 24 + 6 * y), np.maximum(y - .27 - .08 * jag(a, 7, 1), -.32 - .10 * jag(a, 9, 3) - y), .012), a, y
    wS = Wt(Chest=lambda P: 1 - .8 * sst(1.20 + dy, 1.0 + dy, P[:, 1]), CapeTip=lambda P: .8 * sst(1.20 + dy, 1.0 + dy, P[:, 1])); add('sheaf', lambda P: bundle(P)[0], c - [.19, .42, .15], c + [.19, .36, .15], 1100, wS, lambda t: (lambda d, a, y: straw(K, t, a * .09, y, -.03))(*bundle(t['P'])), h=.0070)
    ropes('sheafrope', [([c + [1.15 * .068 * np.sin(a), o, .80 * .072 * np.cos(a)] for a in np.linspace(0, 2 * pi, 13)], .0155, 12) for o in (-.035, .0)], 420, wS)
    E = []
    for i in range(15): a = (i / 14 - .5) * 2.3; z = (-.055, .01, .065)[i % 3]; E.append((c + A([np.sin(a) * .09, .20 + .05 * np.cos(a), z]), A([np.sin(a) * 1., np.cos(a) * .95, z * 2.4 - .10]), .285 + .02 * (i % 2), A([np.sin(a) * .18, -.10, -.10])))
    for i in range(7): a = (i / 6 - .5) * 1.9; E.append((c + A([np.sin(a) * .06, .22, -.04]), A([np.sin(a) * .8, .95, -.55]), .25, A([np.sin(a) * .15, -.22, -.12])))
    ears(K, 'sheafears', E, Wt(Chest=1), each=92)
    # ------------------------------------------------------------ the crown, the hair and the beard
    c0 = HC + A([0, .055, -.02]) * hk; E = []
    for i in range(17): a = i / 17 * 2 * pi + .18; E.append((c0 + A([np.sin(a) * .165, .030, np.cos(a) * .172]) * hk, A([np.sin(a) * .62, 1., np.cos(a) * .62]), .205 + .03 * np.cos(a * 1), A([np.sin(a) * .16, -.05, np.cos(a) * .16])))
    ears(K, 'crownears', E, Wt(Head=1), each=92)
    ropes('crownrope', [([c0 + A([np.sin(a) * .176, o + .012 * np.sin(a * 2 + o * 40), np.cos(a) * .184]) * hk for a in np.linspace(0, 2 * pi, 19)], .0200, 16) for o in (.012, .050)], 760, Wt(Head=1))
    def hq(P): q = (P - HC) / hk; return q, np.arctan2(q[:, 0], -q[:, 2])
    def hair(P): q, a = hq(P); sk = ell(q, (0, .020, -.014), (.140, .160, .158)); fl = .035 * sst(.0, -.20, q[:, 1]); low = -.215 + .10 * jag(a, 8, 5) + .06 * jag(a, 24, 6); nk_ = np.hypot(q[:, 0], q[:, 2] + .01) - .140 - fl; d = np.where(q[:, 1] > .02, sk, np.maximum(nk_, -9)); d = np.abs(smin(sk, smax(nk_, q[:, 1] - .03, .02), .02) - .004 * np.sin(a * 40 + 3 * np.sin(q[:, 1] * 20))) - .013; return smax(smax(d, low - q[:, 1], .008), np.where(q[:, 1] > .09, -9., q[:, 2] - .035 + .02 * np.abs(np.sin(a * 9))), .012) * hk * .8
    add('strawhair', hair, H(-.24, -.31, -.23), H(.24, .21, .20), 1100, Wt(Head=lambda P: sst(HC[1] - .24, HC[1] - .12, P[:, 1]) + .05, Chest=lambda P: .6 * sst(HC[1] - .12, HC[1] - .24, P[:, 1])), lambda t: (lambda q, a: straw(K, t, a * .15, q[:, 1], .0))(*hq(t['P'])), h=.0062)
    m = lambda X, Y, Z: K.FC.m((X, Y, Z)); E = []
    for X, Y, Z, l, sx in [(-9.0, 1., 4.0, .17, -.55), (9.0, 1., 4.0, .17, .55), (-8.4, -3.5, 6.2, .19, -.42), (8.4, -3.5, 6.2, .19, .42), (-6.6, -7.2, 8.0, .20, -.30), (6.6, -7.2, 8.0, .20, .30), (-4.2, -9.4, 9.2, .22, -.18), (4.2, -9.4, 9.2, .22, .18), (-1.6, -10.4, 9.8, .24, -.06), (1.8, -10.2, 9.8, .24, .07), (-3.0, -11., 7.6, .26, -.10), (3.2, -11., 7.6, .26, .12), (0, -11.5, 8.2, .28, 0)]: E.append((m(X, Y + 1.5, Z - .8), A([sx, -1., .42]), l, A([sx * .1, -.10, -.16])))
    for sx in (-1, 1): E.append((m(1.0 * sx, -4.6, 10.2), A([sx * 1., -.42, .25]), .125, A([sx * .05, -.16, -.12])))
    be = lambda P: .85 * sst(-.10, -.34, P[:, 1] - HC[1]); ears(K, 'barleybeard', E, Wt(Head=lambda P: 1 - be(P), Beard=lambda P: be(P) + 1e-4), each=92, k0=.05)
    # ------------------------------------------------------------ poppies and cornflowers, which grow among the barley, and the sickle
    FW = [(c0 + A([np.sin(a) * .196, .030, np.cos(a) * .204]) * hk, A([np.sin(a), .35, np.cos(a)]), r, k_) for a, r, k_ in ((.38, .058, 'poppy'), (-.15, .046, 'corn'), (-.62, .054, 'poppy'), (.85, .042, 'corn'), (2.3, .052, 'poppy'), (3.3, .044, 'corn'), (4.2, .052, 'poppy'))]; flowers(K, 'crownflowers', FW, Wt(Head=1), each=90)
    p, n = on(K.body, py(-.10, 1.345, .2), .060); p2, n2 = on(K.body, py(-.065, 1.31, .2), .060); p3, n3 = on(K.body, py(-.02, 1.38, .2), .058); flowers(K, 'chestflowers', [(p, n, .058, 'poppy'), (p2 + [.03, -.02, .01], n2, .044, 'corn'), (p3, n3, .042, 'daisy')], Wt(Chest=1), each=90)
    a0 = py(.265, 1.06, .055); up = nrm(A([.10, 1., -.10])); ou = nrm(A([.9, -.05, .35])); fw = np.cross(ou, up); RS = np.stack([fw, up, ou], 1); iron = K.metal('steel'); wood = K.cloth('earth')
    arc = curve([a0 + RS @ A(q) for q in ((0, -.055, 0), (.010, -.120, 0), (.085, -.200, .004), (.190, -.205, .008), (.265, -.130, .010), (.275, -.030, .010), (.235, .045, .008))], 50)
    def sick(P): q = (P - a0) @ RS; T, O, D = along(P, arc); z = O @ ou; w = np.sqrt(np.maximum((O * O).sum(1) - z * z, 0)); bl = smax(w - prof(T, [(0, .010), (.2, .020), (.6, .022), (1, .003)]), np.abs(z) - .0060 + .10 * w, .002); gr = smax(np.hypot(q[:, 0], q[:, 2]) - prof(q[:, 1], [(-.06, .0165), (.0, .0190), (.06, .0165), (.10, .0215)]), np.abs(q[:, 1] - .02) - .085, .008); return np.minimum(bl, gr), gr < bl
    lo, hi = around(np.vstack([arc, [a0 + up * .11]]), .03); add('sickle', lambda P: sick(P)[0], lo, hi, 520, Wt(Hips=1), lambda t: np.where(sick(t['P'])[1][:, None], wood(t), iron(t)), h=.0044, res=1.2)
    return K
