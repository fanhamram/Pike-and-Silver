"""The werewolf in the red hood: the same hood, burst at the seams and hanging down his back, and the grandmother's nightcap and eyeglasses. He got to the house first.
Eyeglasses without side pieces, held by a springy bridge of leather or wire, were sold by peddlers all over Germany by 1600."""
from outfit import *
from wolfe_redhood import RAMPS
import werewolf
from werewolf import re, un, rad, tri, down, HS, HW
RAMPS.update({'nightcap': ['5c587c', '9c98b4', 'd0ccd8', 'efeaec', 'fdf9f4', 'ffffff', 'ffffff']}); MATERIAL.update({'nightcap': 'linen'})

def build():
    K = dress('werewolf', ['clasp', 'scarfend']); J, add, Wt, value = K.J, K.add, K.Wt, K.value; dye(K, ['coat', 'torn*'], loden='coal cloth'); dye(K, ['mantle'], hide='hood red', deer='hood red'); dye(K, ['scarf'], blood='hood red')
    ins = inner(K, 'mantle', 'inside')
    def trim(t, c): P = t['P']; th, r, R, s = rad(P); i, e = ins(P, th, s); a = th * .34; zz = np.abs(((a / .034) % 1) - .5) * .028; on = (1 - e) * .32; return mix(c, tone(value(t) + .10, 'cream'), np.maximum(sst(.0042, .0028, np.abs(on - .078 - zz)), sst(.0036, .0022, np.abs(on - .070))) * (i > .002) * (s < 1.66))
    over(K, ['mantle'], trim)
    # ------------------------------------------------------------ the hood, thrown back over the mane, its point torn off short
    c = re(0, 1.560, -.325); n_ = nrm(re(0, 1.565, -1.) - re(0, 1.565, 0)); dn = down(1.565); R_ = np.stack([A([1., 0, 0]), -dn, n_], 1); loc2 = lambda P: (P - c) @ R_; tipc = curve([c + dn * .05 + n_ * .01, c + dn * .17 + n_ * .035 + [.015, 0, 0], c + dn * .27 + n_ * .030 + [.045, 0, 0]], 16)
    def bag(P): q = loc2(P); return blend(.05, ell(q, (0, 0, 0), (.235, .150, .095)), (lambda T, O, D: np.sqrt((O * O).sum(1)) - prof(T, [(0, .080), (.5, .046), (1, .026)]))(*along(P, tipc)))
    def hoodf(P): q = loc2(P); hang = np.hypot(q[:, 0] * .9, q[:, 1] - .20); d = bag(P) - .010 * np.sin(hang * 62 + .7 * np.sin(q[:, 0] * 11)) * sst(.08, .2, hang); d = smax(d, -ell(q, (0, .125, .012), (.175, .115, .070)), .016); T, O, D = along(P, tipc); return smax(d, np.where(T > .97, (P - tipc[-1]) @ nrm(tipc[-1] - tipc[-3]) + .016 * tri(np.arctan2(O[:, 0], O @ n_) / (2 * pi), 4), -1.), .004)
    def hoodp(t): q = loc2(t['P']); k = value(t); inn = ell(q, (0, .125, .012), (.181, .121, .076)) < 0; c_ = tone(k + .02 + .10 * np.clip(t['cv'], -1, 1), 'hood red'); m = ell(q, (0, .125, .012), (.175, .115, .070)); z = np.abs(((q[:, 0] / .034) % 1) - .5) * .028; c_ = mix(c_, tone(k + .10, 'cream'), sst(.0042, .0026, np.abs(m - .038 - z)) * (q[:, 2] > -.02)); return np.where(inn[:, None], tone(k - .22, 'hood red'), c_)
    lo, hi = around(np.vstack([[c + R_ @ A(p) for p in ((-.24, 0, 0), (.24, 0, 0), (0, .15, 0), (0, -.1, .08), (0, 0, -.08))], tipc]), .06); add('redhood', hoodf, lo, hi, 1500, Wt(Chest=1, Spine=lambda P: .6 * sst(1.45, 1.25, un(P)[0])), hoodp, h=.0070, res=1.05)
    # ------------------------------------------------------------ the nightcap, between his ears
    loc = lambda P: (lambda q: q + .05 * np.maximum(q[:, 2:] - .06, 0) * [0, 0, 1.])((P - HW) / HS); W = lambda p: HW + A(p) * HS; RC = turnm(0, -.46, .0); C0 = A([0, .062, -.040])   # the plane of its edge leans back toward the nape
    def cq(P): q = (loc(P) - C0) @ RC; a = np.arctan2(q[:, 0] / .92, q[:, 2]); return q, a, np.hypot(q[:, 0] / .92, q[:, 2]), q[:, 1]
    RI = lambda a: .1000 + .004 * np.cos(2 * a)
    def capf(P):
        q, a, r, y = cq(P); puff = .0045 * np.sin(a * 15 + 2 * np.sin(y * 40)) * sst(.10, .02, y) * sst(.004, .02, y); dome = smax(np.sqrt((q[:, 0] / .110) ** 2 + (np.maximum(y, 0) / .122) ** 2 + ((q[:, 2] + .010) / .120) ** 2) * .1 - .1 - puff, -.004 - y, .008); w = .0115 * np.sin(a * 17) * sst(.094, .125, r); rf = smax(np.abs(y - .002 - w - .18 * (r - .10)) - .0042 - .0016 * np.exp(-((r - .137) / .003) ** 2), np.maximum(r - .140 - .004 * np.cos(a * 34), .080 - r), .003); band = smax(np.abs(r - RI(a) - .0035) - .0065, np.abs(y - .008) - .0085, .003); return blend(.004, dome, rf * .8, band) * HS * .85
    def capp(t): q, a, r, y = cq(t['P']); k = value(t) + .06; c_ = tone(k, 'nightcap'); on = sst(.0165, .0150, y) * sst(-.002, .0, y) * (r > RI(a) + .001) * (r < RI(a) + .0135); c_ = mix(c_, tone(k - .02, 'hood red'), on); fl = (r > .112); lace_ = np.abs(np.sin(a * 51) * np.sin((r - .11) * 420)); return mix(c_, c_ * [.60, .54, .66], .7 * fl * sst(.45, .7, lace_))
    add('nightcap', capf, W((-.16, -.05, -.20)), W((.16, .20, .13)), 2100, Wt(Head=1), capp, h=.0056, res=1.35)
    # a bow on its band, a little to one side
    bq = lambda p: HW + (C0 + RC @ A(p)) * HS; a0 = .55; at = lambda u, v, o: bq((np.sin(a0) * (.106 + o) + np.cos(a0) * u, .014 + v, np.cos(a0) * (.106 + o) - np.sin(a0) * u)); loops = [(at(s * .024, .006, .010), at(s * .008, .0, .008)) for s in (1, -1)]; e_ = [np.stack([nrm(at(1, 0, 0) - at(0, 0, 0)), nrm(at(0, 1, 0) - at(0, 0, 0)), nrm(at(0, 0, 1) - at(0, 0, 0))], 1)]
    def bow(P): q = (P - at(0, 0, .010)) @ e_[0] / HS; X = np.abs(q[:, 0]); w = .004 + .55 * np.minimum(X, .034) ; d = smax(np.maximum(np.abs(q[:, 1]) - w, np.abs(q[:, 2]) - .0065 - .006 * np.sin(np.clip(X / .034, 0, 1) * pi)), X - .034, .004); d = np.minimum(d, ell(q, (0, 0, .003), (.0085, .0095, .0095))); tl = smax(np.maximum(np.abs(X - .010 - .5 * np.maximum(-q[:, 1], 0)) - .0068, np.abs(q[:, 2] + .002) - .0042), np.maximum(-.046 - q[:, 1] + .6 * np.abs(X - .010 - .5 * np.maximum(-q[:, 1], 0)), q[:, 1]), .002); return np.minimum(d, tl) * HS * .8
    add('capbow', bow, *around([at(s * .03, v, .01) for s in (1, -1) for v in (-.045, .02)], .03), 420, Wt(Head=1), lambda t: tone(value(t) + .03 + .1 * np.clip(t['cv'], -1, 1), 'hood red'), h=.0042, res=1.2)
    # ------------------------------------------------------------ her eyeglasses, far down his snout
    LR, G0 = .0245, A([0, .0420, .1180]); gx = nrm(A([0, .42, .90])); GU = np.cross(gx, A([1., 0, 0])); GR = np.stack([A([1., 0, 0]), GU, gx], 1); gold = K.metal('gold')
    def gq(P): q = (loc(P) - G0) @ GR; X = np.abs(q[:, 0]) - .0300; return q, X, np.hypot(X, q[:, 1] - .006), q[:, 2] + .16 * np.abs(q[:, 0])
    br = curve([(-.0105, .012, 0), (-.006, .0200, .002), (0, .0225, .003), (.006, .0200, .002), (.0105, .012, 0)], 14)
    def glasses(P): q, X, r, z = gq(P); d = np.hypot(r - LR, z) - .0036; d = np.minimum(d, np.maximum(r - LR, np.abs(z) - .0016)); return np.minimum(d, tube(q, br, [(0, .0034), (1, .0034)])) * HS
    def glassp(t): q, X, r, z = gq(t['P']); g = r < LR - .0030; c_ = tone(.50 + .35 * sst(-.012, .018, q[:, 1] + .5 * X) + .3 * sst(.005, .003, np.abs(X + .5 * q[:, 1] - .004)), 'ice'); return np.where(g[:, None], glow(c_, .25 + 0 * r), gold(t))
    add('eyeglasses', glasses, W((-.062, -.0, .085)), W((.062, .085, .150)), 760, Wt(Head=1), glassp, h=.0032, res=1.5)
    return K
