"""Griet as Bruegel painted her in 1563: Dulle Griet, Mad Meg, who marches to the mouth of hell in armour and comes home with her arms full of plunder. The saying was that she could rob hell itself and come back unhurt.
Behind her in the picture the women of the town fight devils with whatever hangs in the kitchen, so she wears a copper pot for a helmet and a pan on her belt. Her loot is knotted into a tablecloth on her back."""
from outfit import *
RAMPS['copper'] = ['1c0810', '4e1c16', '94401e', 'cc6c34', 'eca066', 'fbd4aa', 'fff4e4']; RAMPS['madder'] = ['260a20', '541a32', '8c3448', 'b65560', 'd8857e', 'f0bcaa', 'fff0e6']; RAMPS['moss'] = ['10120e', '26301e', '48582c', '71823c', 'a0ac5c', 'ced494', 'f6f6dc']; RAMPS['pearl'] = ['4a4666', '8c86a6', 'c4bed0', 'e8e2ea', 'faf6f4', 'ffffff', 'ffffff']; RAMPS['loot'] = ['2c1410', '6a3a16', 'a86c1e', 'd8a030', 'f4c95a', 'fdeaa4', 'fffbe0']
MATERIAL.update(copper='gold', madder='wool', moss='wool', pearl='ice', loot='gold')

def build():
    K = dress('griet', ['cap', 'match', 'bag', 'braid']); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up; cm, sm = K.FC.cm, K.sm; gold, silver, copper, iron = K.metal('loot', k0=.03), K.metal('silver'), K.metal('copper', k0=.02), K.metal('iron', k0=-.05)
    shape = inner(K, 'plate', 'shape'); wC = Wt(Chest=1)
    dye(K, ['skirt'], woad='madder', ochre='cream'); dye(K, ['bodice', 'sleeve*', 'roll*'], woad='madder'); dye(K, ['sash', 'sashend'], ochre='moss'); dye(K, ['breech*'], buff='moss')
    # ------------------------------------------------------------ the copper pot, upside down, with a dent and two ears
    RC = turnm(.04, -.10, -.09); C0 = A([0, 5.0, -3.7])
    def pq(P): q = (cm(P) - C0) @ RC; x, y, z = q.T; return q, np.hypot(x / 9.5, z / 11.3) * 10.3, y, np.arctan2(x / 9.5, z / 11.3)
    def pot(P):
        q, r, y, a = pq(P); de = .9 * np.exp(-(((a + .75) / .30) ** 2 + ((y - 7.0) / 1.9) ** 2)); R = prof(y, [(.2, 10.5), (1.2, 10.1), (5., 10.3), (9.2, 9.7), (10.2, 9.2)]) - de; d = np.abs(smax(r - R, y - 10.1 - .25 * np.cos(r * .32), .9)) - .36; d = smax(d, .2 - y, .15); d = np.minimum(d, np.hypot(r - 10.55, y - .7) - .62); d = np.minimum(d, smax(np.abs(r - R) - .48, np.abs(y - 7.9) - .22, .1))
        for s_ in (1, -1):
            e = np.stack([(q[:, 0] * s_ - 10.3), y - 4.2, q[:, 2]], 1); u = np.hypot(e[:, 2], e[:, 0] * 1.05); d = smin(d, np.hypot(u - 2.3, e[:, 1] - .22 * e[:, 0]) - .50 + 9. * (e[:, 0] < -.9), .25)
            for z_ in (2.3, -2.3): d = np.minimum(d, ell(e, (-.35, 0, z_), (.62, .9, .95)))
        return d * sm * .85
    def potp(t): q, r, y, a = pq(t['P']); k = value(t); c = copper(t); n = noise(t['P'], 15) * .7 + noise(t['P'], 44) * .3; c = mix(c, tone(k - .24, 'iron'), .80 * sst(7.2, 10.2, y + 5. * (n - .5))); return np.where(((r < prof(y, [(.2, 10.0), (5., 9.9), (9.2, 9.3)])) & (y < 9.6))[:, None], tone(k - .05, 'silver') * .7, c)
    add('pot', pot, H(-.20, .02, -.21), H(.20, .28, .16), 1650, Wt(Head=1), potp, h=.0042, res=1.35)
    # ------------------------------------------------------------ the tablecloth on her back, and what looks out of it
    O = A([.012, 1.235 + dy, -.335])
    def bq(P): q = P - O; return q, np.arctan2(q[:, 0], q[:, 2]), q[:, 1]
    def sack(P):
        q, a, y = bq(P); lump = .020 * np.exp(-(((q[:, 0] - .075) / .05) ** 2 + ((y + .06) / .05) ** 2)) + .018 * np.exp(-(((q[:, 0] + .08) / .045) ** 2 + ((y + .02) / .06) ** 2)) + .016 * np.exp(-(((q[:, 0] + .02) / .05) ** 2 + ((y + .12) / .04) ** 2)); d = ell(P, O + [0, -.02, 0], (.185, .178, .130)) - lump; gat = sst(.06, .15, y); d = d + gat * .009 * np.sin(a * 15 + 1) + .006 * np.sin(y * 42 + 3 * np.sin(a * 2)) * (1 - gat)
        ro = np.hypot(q[:, 0] / 1.25, q[:, 2]); mouth = smax(np.abs(ro - prof(y, [(.10, .075), (.145, .066), (.20, .110), (.235, .128)]) - .010 * np.sin(a * 9 + 1)) - .0085, np.maximum(.10 - y, y - .205 - .020 * np.sin(a * 4)), .006); return blend(.02, d, mouth) * .85
    def sackp(t):
        q, a, y = bq(t['P']); k = value(t) + .01; c = tone(k, 'cream'); g = np.maximum(sst(.0052, .0040, np.abs(((y + .3 * 0) / .052) % 1 - .5) * .052), sst(.0052, .0040, np.abs((a * .17 / .052) % 1 - .5) * .052)) * sst(.14, .10, y); return mix(c, tone(k, 'madder'), .8 * g)   # a checked cloth
    add('sack', sack, O - [.25, .24, .18], O + [.25, .27, .18], 1900, Wt(Chest=lambda P: sst(1.02 + dy, 1.14 + dy, P[:, 1]) + .35, Spine=lambda P: .65 * sst(1.14 + dy, 1.02 + dy, P[:, 1])), sackp, h=.0058, res=1.2)
    add('sackcord', lambda P: (lambda q, a, y: np.minimum(np.hypot(np.hypot(q[:, 0] / 1.25, q[:, 2]) - .082, (y - .142 - .006 * np.sin(a * 2)) * .9) - .0100, np.hypot(np.hypot(q[:, 0] / 1.25, q[:, 2]) - .080, (y - .124 + .006 * np.sin(a * 2 + 1)) * .9) - .0100))(*bq(P)), O + [-.14, .09, -.12], O + [.14, .18, .12], 420, wC, lambda t: tone(value(t) + .05 + .10 * np.sin(bq(t['P'])[1] * 60), 'sack'), h=.0048)
    top = O + [0, .17, 0]; PL = top + [-.045, .075, .020]; pn = nrm(A([-.25, .35, .9])); G0 = top + [.070, .020, -.020]; gu = nrm(A([.38, 1., -.25])); CS = top + [.005, .0, -.055]; cu = nrm(A([-.18, 1., -.42]))
    def plate(P): q = P - PL; h = q @ pn; r = np.sqrt(np.maximum((q * q).sum(1) - h * h, 0)); return np.maximum(np.abs(h - .012 * sst(.060, .085, r) - .004 * np.exp(-((r - .104) / .006) ** 2)) - .0048, r - .110) * .85, r
    def goblet(P): q = P - G0; h = q @ gu; r = np.sqrt(np.maximum((q * q).sum(1) - h * h, 0)); d = smax(r - prof(h, [(-.03, .030), (.030, .014), (.055, .021), (.070, .013), (.088, .034), (.115, .050), (.165, .054), (.170, .054)]), np.maximum(-.04 - h, h - .168), .003); return smax(d, -np.maximum(r - .046, .112 - h), .003), h, r
    def stick(P): q = P - CS; h = q @ cu; r = np.sqrt(np.maximum((q * q).sum(1) - h * h, 0)); return np.minimum(smax(r - prof(h, [(-.03, .016), (.05, .014), (.062, .026), (.075, .015), (.12, .013), (.135, .046), (.145, .047), (.150, .018), (.185, .021)]), np.maximum(-.04 - h, h - .190), .003), smax(r - .0135, np.maximum(.18 - h, h - .245), .004)), h
    def ropeb(P): C = curve([top + A([.085, .010, .062]), top + A([.118, .012, .075]), top + A([.135, -.045, .060]), top + A([.140, -.110, .030])], 30); T, o, D = along(P, C); return np.linalg.norm(P - C[np.clip(np.round(T * 14).astype(int) * 2 + 1, 0, 29)], axis=1) - .0125   # a string of pearls
    def loot(P): return np.minimum(np.minimum(plate(P)[0], goblet(P)[0]), np.minimum(stick(P)[0], ropeb(P)))
    def lootp(t): P = t['P']; D = np.stack([plate(P)[0], goblet(P)[0], stick(P)[0], ropeb(P)]); i = D.argmin(0); k = value(t); pr, (gd, gh, gr), (cd, ch) = plate(P)[1], goblet(P), stick(P); c = mix(silver(t), gold(t), sst(.080, .083, pr) + sst(.034, .031, pr)); c = np.where((i == 1)[:, None], mix(gold(t), tone(k - .1, 'berry'), sst(.011, .009, np.hypot((np.arctan2((P - G0) @ nrm(np.cross(gu, A([0, 0, 1.]))), (P - G0)[:, 2]) * 3 / pi % 1 - .5) * .05, gh - .132))), c); c = np.where((i == 2)[:, None], mix(gold(t), tone(k + .06, 'white'), (ch > .191) * 1.), c); return np.where((i == 3)[:, None], tone(k + .10, 'pearl'), c)
    add('loot', loot, top + [-.19, -.12, -.15], top + [.20, .28, .16], 1900, wC, lootp, h=.0042, res=1.3, stuff={'white': 'wax' if 'wax' in FEEL else 'linen'})
    f_ = girdle(shape, [(.62, 1.445 + dy), (.40, 1.395 + dy), (.05, 1.290 + dy), (-.40, 1.190 + dy), (-.95, 1.135 + dy), (-1.6, 1.120 + dy), (-2.3, 1.130 + dy)], .0135, n=60); S1 = curve(np.vstack([[O + [.055, .125, .075], (.120, 1.535 + dy, -.150), (.145, 1.612 + dy, -.02), (.140, 1.560 + dy, .095)], f_[::6], [O + [-.10, -.10, .06]]]), 90); rad = lambda P: nrm(P - A([0, 1.33 + dy, 0]))
    lo, hi = around(S1, .05); add('sling', lambda P: strip(P, S1, rad, .030, .0085)[0] + .0025 * np.sin(strip(P, S1, rad, .030, .0085)[2] * 260), lo, hi, 900, K.wT, lambda t: (lambda s: mix(tone(value(t) + .01, 'cream'), tone(value(t) + .0, 'madder'), sst(.0165, .0180, np.abs(s)) * sst(.0250, .0235, np.abs(s))))(strip(t['P'], S1, rad, .030, .0085)[2]), h=.0052, res=1.1)
    # ------------------------------------------------------------ pearls and a duke's chain over the breastplate
    N1 = girdle(shape, [(-1.10, 1.470 + dy), (-.72, 1.400 + dy), (0, 1.335 + dy), (.72, 1.400 + dy), (1.10, 1.470 + dy)], .010, n=220); ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(N1, axis=0), axis=1))]); m = int(ln[-1] / .0235); B = np.stack([np.interp(np.linspace(0, ln[-1], m), ln, N1[:, i]) for i in range(3)], 1)
    from scipy.spatial import cKDTree
    tr = cKDTree(B); lo, hi = around(B, .03); add('pearls', lambda P: tr.query(P)[0] - .0118, lo, hi, 1000, K.wT, lambda t: tone(value(t) + .10, 'pearl'), h=.0044, res=1.1)
    N2 = girdle(shape, [(-1.05, 1.445 + dy), (-.62, 1.330 + dy), (0, 1.220 + dy), (.62, 1.330 + dy), (1.05, 1.445 + dy)], .0105, n=60); md = N2[30] + A([0, -.030, .008])
    def chain(P): T, o, D = along(P, N2); g = np.abs(((T * 17) % 1) - .5) * 2; d = np.sqrt((o * o).sum(1)) - .0070 - .0068 * sst(.75, .25, g); q = P - md; r = np.hypot(q[:, 0], q[:, 1]); d = np.minimum(d, smax(np.abs(q[:, 2]) - .0075 - .003 * np.exp(-((r - .030) / .005) ** 2), r - .034, .004)); return np.minimum(d, ell(P, md + [0, 0, .008], (.014, .014, .009)))
    lo, hi = around(np.vstack([N2, md[None]]), .045); add('chain', chain, lo, hi, 760, K.wT, lambda t: mix(gold(t), tone(value(t) + .05, 'berry'), sst(.0150, .0138, np.linalg.norm(t['P'] - md - [0, 0, .008], axis=1))), h=.0046, res=1.1, stuff=dict(berry='ice'))
    # ------------------------------------------------------------ the pan at her belt
    h0 = J['hips']; c0 = h0 + A([-.262, -.205, .150]); nx = nrm(A([-.82, .05, .56])); up = nrm(A([0, 1., 0]) - nx * nx[1]); sd = np.cross(up, nx)
    def pan(P): q = P - c0; h = q @ nx; r = np.hypot(q @ up, q @ sd); d = np.maximum(np.abs(smax(r - .098 - .25 * h, -.020 - h, .008)) - .0052, h - .018) * .9; X = np.stack([q @ sd, q @ up, h], 1); d = np.minimum(d, rbox(X, (0, .165, .012), (.0125, .078, .0055), .004)); return np.minimum(d, smax(np.abs(np.hypot(X[:, 0], X[:, 1] - .252) - .0155) - .0055, np.abs(h - .012) - .005, .002))
    add('pan', pan, c0 - .15, c0 + [.15, .30, .15], 900, Wt(Bag=1), lambda t: mix(iron(t), tone(value(t) - .25, 'iron'), sst(.085, .07, np.linalg.norm(t['P'] - c0, axis=1)) * .6), h=.0044, res=1.1); return K
