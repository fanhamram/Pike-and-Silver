"""The werewolf as a hound of God: the white skin has closed over him. The coat of indigo wool has burst, the woven belt with its red figures has held, another band ties the sheaf he won back across his
shoulders, and somebody has hung a wreath of barley round his neck. In Livonia people were glad to see one of these come home."""
from outfit import *
from wolfe_hound import RAMPS, band, strip, hanging, sheaf, chainwhip
from werewolf import re, un, rad, down, tufts

def build():
    K = dress('werewolf', ['clasp', 'scarf', 'scarfend', 'horn', 'buckle', 'lace']); J, add, Wt, value = K.J, K.add, K.Wt, K.value; drop(K, ['cord', 'mantle', 'belt'])
    dye(K, ['coat', 'torn*'], loden='indigo wool', hide='band red', deer='band red'); dye(K, ['breech*'], deer='grey cloth', hide='grey cloth'); dye(K, ['rag*'], hide='wrap linen', deer='band red'); dye(K, ['*'], pelt='white pelt', grizzle='white pelt')
    body = lambda P: np.minimum(K.fur(P), K.coat(P)); w0 = K.wT
    def onto(x, s, sg=1, o=.016):
        v = np.linspace(.48, .03, 220) * sg; Q = np.stack([re(x, s, a) for a in v]); return Q[int(np.argmax(body(Q) < o))]
    def across(P, C):   # which way a belt faces: away from the line down the middle of him
        s = un(P)[0]; return nrm(P - np.stack([0 * s, np.interp(s, SS, SP[:, 1]), np.interp(s, SS, SP[:, 2])], 1))
    SS = np.linspace(.6, 1.95, 80); SP = np.stack([re(0, s, 0) for s in SS])
    def belt(name, C, wide, w, tris):
        ln = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); out = lambda P: across(P, C); add(name, lambda P: strip(P, C, out, wide, .0100)[0], *around(C, wide + .03), tris, w, lambda t: (lambda d, T, s: band(K, t, T * ln, s, wide))(*strip(t['P'], C, out, wide, .0100)), h=.0062, res=1.2)
    # ------------------------------------------------------------ the belt, and its ends
    BE = 1.115; Q = []
    for a in np.linspace(-pi, pi, 29):
        r_ = np.linspace(.48, .03, 220); W = np.stack([re(np.sin(a) * r, BE - .014 * np.cos(a + .5), np.cos(a) * r) for r in r_]); Q.append(W[int(np.argmax(body(W) < .010))])
    C = curve(Q, 90); wB = Wt(Hips=.6, Spine=.4); belt('band', C, .046, wB, 1000)
    kn = onto(-.07, BE - .01, 1, .030); o = nrm(kn - re(0, BE, 0)); sd = nrm(np.cross(A([0, 1., 0]), o)); add('bandknot', lambda P: smin(ell(P, kn, (.032, .042, .030)), cap(P, kn + sd * .025, kn - sd * .025, .025, .025), .01) + .002 * np.sin((P @ sd) * 260), kn - .06, kn + .06, 220, wB, lambda t: band(K, t, (t['P'] - kn) @ sd + .04, t['P'][:, 1] - kn[1], .046), h=.0054)
    for i, (dx, l) in enumerate(((.030, .34), (-.040, .26))): hanging(K, 'bandend%d' % i, [kn + o * .012, kn + sd * dx + o * .040 - A([0, l * .35, 0]), kn + sd * dx * 1.6 + o * .065 - A([0, l * .7, 0]), kn + sd * dx * 2. + o * .070 - A([0, l, 0])], o, Wt(Hips=.45, Thigh_R=.55), .030)
    # ------------------------------------------------------------ the sheaf on his back, and the band that holds it
    c = re(0, 1.44, -.395); up = nrm(re(.34, 1.72, -.36) - re(-.34, 1.16, -.36)); sheaf(K, 'grain', c, up, .088, .36, Wt(Chest=.75, Spine=.25), Wt(Chest=1), 24, .29, 1150, cords=(-.18, .0, .18), spread=.60)
    def ron(a, s, o=.012): W = np.stack([re(np.sin(a) * r, s, np.cos(a) * r) for r in np.linspace(.48, .03, 220)]); return W[int(np.argmax(body(W) < o))]
    L = [onto(x, s) for x, s in ((.20, 1.24), (.10, 1.33), (.0, 1.42), (-.10, 1.51), (-.19, 1.60))] + [re(-.285, 1.68, -.02)] + [onto(x, s, -1, .016) for x, s in ((-.20, 1.60),)] + [c + nrm(c - re(0, 1.44, 0)) * .100 + up * -.02 + A([-.05, .04, 0]), c + nrm(c - re(0, 1.44, 0)) * .100 + up * .02 + A([.05, -.04, 0])] + [onto(x, s, -1, .016) for x, s in ((.19, 1.27),)] + [ron(pi / 2 + .25, 1.235)]
    belt('carry', curve(L + [L[0]], 110), .034, w0, 1100)
    # ------------------------------------------------------------ a wreath of barley round his neck
    E = []; n = 26
    for i in range(n):
        a = i / n * 2 * pi; d = A([np.sin(a), 0, np.cos(a)]); s0 = 1.745 + .035 * np.cos(a); R = .205 + .012 * (i % 2); p = re(d[0] * R, s0 - .035, d[2] * R); t_ = nrm(re(np.cos(a), s0, -np.sin(a)) - re(0, s0, 0)); oo = nrm(re(d[0], s0, d[2]) - re(0, s0, 0)); dn = down(s0); E.append((p, t_ * .55 * (1 if i % 2 else -1) + oo * .62 + dn * .75, .165 + .02 * (i % 3), dn * .18))
    wN = Wt(Neck=.5, Chest=.5); ears(K, 'wreathears', E, wN, each=92)
    def ropef(P): th, r, R, s = rad(P); w = s - 1.745 - .035 * np.cos(th); q = np.hypot(r - .200, w + .030); tw = np.arctan2(w + .030, r - .200); return (q - .034 * (.86 + .18 * np.abs(np.cos(1.5 * tw + th * 14)))) * .75
    add('wreath', ropef, (-.30, 1.42, -.26), (.30, 1.94, .52), 900, wN, lambda t: (lambda th, r, R, s: straw(K, t, r * .8, th * .2, .03))(*rad(t['P'])), h=.0064)
    # ------------------------------------------------------------ the iron whip at his hip
    hp = re(.262, 1.04, .02); chainwhip(K, 'whip', hp + A([.035, -.11, 0]), A([1., .05, .10]), Wt(Horn=1), R=.098)
    return K
