"""Jormungandr, the serpent that lies round all lands, come up in the river where both sides can fight it.  python serpent.py out.pkl [final], then python rig.py out.pkl ../models/serpent.glb
Only what is above the water is there: the neck and head, two bends of the body, and the tip of the tail. The water is at y = 0, and one unit here is two metres.

It follows how the people who told of it drew serpents, on rune stones and church doors of the eleventh century: a ribbon of a body that carries an inscription between two lines, an almond eye that points forward,
lips that run out into curls, a spiral at the hinge of the jaw, and tendrils along the neck (the Ringerike and Urnes styles). The runes are real ones, of the younger row, and say what the poem calls it: "iurmunkantr umkiurth alra lanta",
Jormungandr, girdle of all lands (Hymiskvida 22). The hook still in its jaw, the torn line and the head of the ox on it are Thor's: he rowed out with Hymir to catch it with that bait, and Hymir cut the line. The stone at Altuna in Sweden shows it."""
from common import *
from common import RAMPS, NOW
from surface import MATERIAL, FEEL, cells
from masonry import shade
S = dict(hand=1., head=1., leg=1., wide=1., tris=1.)
RAMPS['eitr'] = ['06100f', '10292a', '1d4a45', '34725f', '63a183', 'a4cfa4', 'e4f2cc']; RAMPS['belly'] = ['2a2436', '5a5058', '94846f', 'c4b088', 'e2d3a6', 'f6ecc8', 'fffdee']; RAMPS['rune'] = ['083c34', '0e7a5c', '1fb883', '54ecac', 'a4ffd2', 'dcffec', 'ffffff']
RAMPS['gums'] = ['1c0612', '420c22', '74182e', 'a83040', 'd05a58', 'eC9884', 'fcd8c4']; RAMPS['amber'] = ['7a2c04', 'c05c08', 'f09418', 'ffc43c', 'ffe67c', 'fff6c0', 'ffffff']
MATERIAL.update(eitr='hide', belly='bone', rune='none', gums='skin', amber='none'); FLOOR = -.24
# ---------------------------------------------------------------- where everything is
NECK = curve([(0, -.34, -.40), (0, .12, -.62), (0, .60, -.68), (0, 1.04, -.54), (0, 1.40, -.26), (0, 1.63, .06), (0, 1.70, .36)], 46); NR = [(0, .262), (.25, .250), (.5, .215), (.75, .172), (.92, .148), (1, .140)]
def arch(a, b, h): a, b = A(a), A(b); m = (a + b) / 2; return curve([a, a * .86 + b * .14 + [0, h * .56 + .10, 0], m + [0, h + .28, 0], a * .14 + b * .86 + [0, h * .56 + .10, 0], b], 30)
LA = arch((.44, -.30, -.84), (1.22, -.30, -.16), .62); LB = arch((-.52, -.30, -.90), (-1.24, -.30, -.40), .42); TAIL = curve([(-1.26, -.34, .06), (-1.25, .10, .14), (-1.14, .46, .22), (-.96, .66, .34), (-.78, .66, .48), (-.70, .54, .56)], 34)
def level(C): d = (C[-1] - C[0]) * [1, 0, 1]; return nrm(np.cross(A([0, 1., 0]), d))      # which way the side of a bend faces
BODY = dict(neck=(NECK, NR, A([1., 0, 0])), bendA=(LA, [(0, .222), (.5, .226), (1, .205)], level(LA)), bendB=(LB, [(0, .190), (.5, .190), (1, .170)], level(LB)), tail=(TAIL, [(0, .150), (.45, .104), (.8, .058), (1, .030)], level(TAIL)))
H = A([0, 1.70, .36]); PITCH = .20; HX = np.stack([A([1., 0, 0]), A([0, np.cos(PITCH), np.sin(PITCH)]), A([0, -np.sin(PITCH), np.cos(PITCH)])], 1)   # the head looks down a little
BIG = 1.24                                        # the head is sculpted smaller than it is, and grown about the neck's end
def out_(q): return H + HX @ A(q, float)          # from the head's own space to the figure's
def grown_(P): return H + (A(P) - H) * BIG
GAPE = .34                                        # how far the jaw hangs open as it is sculpted
HINGE = A([0, -.045, .03]); JX = np.stack([A([1., 0, 0]), A([0, np.cos(GAPE), np.sin(GAPE)]), A([0, -np.sin(GAPE), np.cos(GAPE)])], 1)
def jaw_(q): return out_(HINGE + JX @ A(q, float))
NT = np.linspace(0, .94, 7); TT = [0, .36, .62, .84]
def at(C, t): x = np.linspace(0, 1, len(C)); return A([np.interp(t, x, C[:, i]) for i in range(3)])
BITE = (.118, -.045, .33)                         # where the hook went in
def bones():
    b = [('Root', None, A([0, 0, 0.])), ('Hips', 'Root', A([0, 0, NECK[0][2]]))]   # in the game the neck turns about this
    b += [('Neck%d' % i, 'Neck%d' % (i - 1) if i else 'Hips', at(NECK, t)) for i, t in enumerate(NT)]; b += [('Head', 'Neck6', H), ('Jaw', 'Head', grown_(out_(HINGE))), ('Tongue', 'Jaw', grown_(jaw_((0, .012, .16))))]
    q = grown_(out_(BITE)); b += [('Line', 'Head', q), ('Bait', 'Line', q - [0, .22, 0]), ('End', 'Bait', q - [0, .50, 0]), ('BendA', 'Hips', (LA[0] + LA[-1]) / 2), ('BendB', 'Hips', (LB[0] + LB[-1]) / 2)]; return b + [('Tail%d' % i, 'Tail%d' % (i - 1) if i else 'Hips', at(TAIL, t)) for i, t in enumerate(TT)]
# ---------------------------------------------------------------- runes: each is a stave and a few strokes, as [x0, y0, x1, y1] with the stave from 0 to 1
ST = (0, 0, 0, 1)
RUNE = dict(i=[ST], u=[ST, (0, 1, .42, .70), (.42, .70, .42, 0)], r=[ST, (0, 1, .36, .78), (.36, .78, 0, .54), (0, .54, .40, 0)], m=[ST, (0, .46, -.34, .96), (0, .46, .34, .96)], n=[ST, (-.27, .64, .27, .36)], k=[ST, (0, .40, .40, .92)], a=[ST, (-.27, .36, .27, .64)],
            t=[ST, (0, 1, -.32, .70), (0, 1, .32, .70)], th=[ST, (0, .80, .34, .56), (.34, .56, 0, .32)], l=[ST, (0, 1, .36, .70)], x=[(0, .30, 0, .31), (0, .66, 0, .67)])
SAYS = ['i', 'u', 'r', 'm', 'u', 'n', 'k', 'a', 'n', 't', 'r', 'x', 'u', 'm', 'k', 'i', 'u', 'r', 'th', 'x', 'a', 'l', 'r', 'a', 'x', 'l', 'a', 'n', 't', 'a', 'x']
def runes(s, v, w=.098, h=.120, first=0):
    "how far from a stroke: s runs along the body, v across the band from its middle"
    i = np.floor(s / w).astype(int); x = s - (i + .42) * w; y = v + h / 2; i = (i + first) % len(SAYS); d = np.full(len(s), 9.)
    for c in set(SAYS):
        m = np.isin(i, [j for j, o in enumerate(SAYS) if o == c])
        if not m.any(): continue
        q = np.stack([x[m], y[m]], 1)
        for a, b, e, f in RUNE[c]: p0, p1 = A([a * h * .78, b * h]), A([e * h * .78, f * h]); ab = p1 - p0; t = np.clip((q - p0) @ ab / max(ab @ ab, 1e-9), 0, 1); d[m] = np.minimum(d[m], np.linalg.norm(q - p0 - t[:, None] * ab, axis=1))
    return d
# ---------------------------------------------------------------- the body: where a place is on it
LEN = {n: np.linalg.norm(np.diff(C, axis=0), axis=1).sum() for n, (C, r, s) in BODY.items()}
def skin(P, n):
    "how far along, how far out, and the angle round it: 0 on the back, pi under the belly"
    C, R, side = BODY[n]; T, O, D = along(P, C); b = np.cross(D, side); return T, np.linalg.norm(O, axis=1), np.arctan2(O @ side, (O * b).sum(1)), prof(T, R)
BAND = 1.22                                       # the angle the inscription runs at, on both flanks
def parts_of(T, a, R, n):
    "scales, belly plates and the band, in one go: relief, band across, runes, belly, scale tone"
    s = T * LEN[n]; u = np.abs(a); v = (u - BAND) * R; half = np.minimum(.088, .44 * R); tail = n == 'tail'; band = half - np.abs(v); belly = sst(2.05, 2.20, u) if not tail else sst(2.2, 2.35, u); sc = .050; j = np.floor(s / sc); rows = np.round(2 * pi * R / .062); th = a * rows / (2 * pi) + .5 * (j % 2)
    x = (th % 1 - .5); y = (s / sc) % 1; tile = np.hypot(x * 1.25, (y - .42) * .92); num = np.sin(j * 12.99 + np.floor(th) * 78.2) * 43758.5; num = num - np.floor(num); d = runes(s + (.0 if n == 'neck' else 1.15 if n == 'bendA' else 2.3), v * np.where(a > 0, 1, -1), h=.112 if not tail else .05) if not tail else np.full(len(T), 9.); plate = (s / .066) % 1
    return s, v, band, d, belly, tile, num, plate
def body(n):
    C, R_, side = BODY[n]; tail = n == 'tail'
    def f(P):
        T, r, a, R = skin(P, n); s, v, band, d, belly, tile, num, plate = parts_of(T, a, R, n); on = 0 if tail else sst(-.004, .010, band)
        h = (1 - on) * (1 - belly) * (.0085 * (sst(.60, .30, tile) - .5)) + belly * (.010 * (plate - .5) - .012 * sst(.10, .0, plate)) + (0 if tail else .010 * np.exp(-((band - .004) / .0075) ** 2) - .0085 * sst(.0125, .0065, d) * on)
        flat = 1 - .07 * np.cos(2 * a); rr = R * flat; return smax((r - rr - h) * .82, FLOOR - P[:, 1], .01)
    def paint(t):
        P = t['P']; T, r, a, R = skin(P, n); s, v, band, d, belly, tile, num, plate = parts_of(T, a, R, n); k = VALUE(t) + .02; back = sst(1.1, .1, np.abs(a)); c = tone(k + .10 * (num - .5) - .10 * back + .12 * sst(.62, .1, tile) * sst(.9, .3, T if tail else 0 * T) - .05, 'eitr'); c = shade(c, .50 * sst(.44, .58, tile))
        sp = sst(.56, .64, noise(P + 3, 5.) * .7 + .3 * noise(P, 22)) * back; c = mix(c, tone(k - .20, 'eitr'), .7 * sp)       # dark saddles on the back
        c = mix(c, tone(k + .02 + .06 * (plate - .5), 'belly'), belly); c = shade(c, belly * .5 * sst(.13, .0, plate))
        if not tail:
            on = sst(-.002, .004, band); c = mix(c, tone(k + .06, 'belly'), on); ln = np.exp(-((band - .003) / .0055) ** 2) + .8 * np.exp(-((band - .0165) / .0035) ** 2); c = mix(c, tone(k * .5 - .05, 'eitr'), np.clip(ln, 0, 1) * .92); g = sst(.0130, .0080, d) * on; c = mix(c, tone(k * .35 + .52, 'rune'), g); glow(c, g)
        wet = sst(.14, -.02, P[:, 1] + .05 * (noise(P, 9) - .5)); c = shade(c, .40 * wet); return mix(c, tone(k + .05, 'moss'), .55 * sst(.58, .66, noise(P + 8, 12)) * sst(.20, .02, P[:, 1]))
    return f, paint

def curl(pts, r0, r1, n=26, flat=1.): C = curve(pts, n); return C, r0, r1, flat
def tendrils(L, k=.010):
    "L: curls. A ribbon that thins toward its tip, and a small ball where it ends"
    def f(P):
        d = np.full(len(P), 9.)
        for C, r0, r1, fl in L:
            lo, hi = C.min(0) - .12, C.max(0) + .12; m = ((P > lo) & (P < hi)).all(1)
            if not m.any(): continue
            T, O, D = along(P[m], C); q = O.copy(); q[:, 0] /= fl; e = np.linalg.norm(q, axis=1) - (r0 + (r1 - r0) * T ** .75); e = np.minimum(e * .85, np.linalg.norm(P[m] - C[-1], axis=1) - r1 * 1.35); d[m] = smin(d[m], e, k)
        return d
    return f
def curled(col='belly', dark_=0.):
    return lambda t: (lambda k, e: mix(tone(k + .05 - dark_, col), tone(k - .28, 'eitr'), .55 * sst(.75, .25, e)))(VALUE(t), t['ao'])
# ---------------------------------------------------------------- the head, in its own space: +z runs out along the snout
W_ = [(-.10, .100), (.02, .148), (.12, .146), (.22, .120), (.34, .096), (.46, .082), (.56, .088), (.63, .076), (.69, .030)]; TOP_ = [(-.10, .10), (.02, .145), (.12, .140), (.22, .108), (.34, .078), (.46, .066), (.56, .086), (.63, .070), (.69, .012)]; LOW_ = [(-.10, -.10), (.02, -.065), (.10, -.040), (.22, -.018), (.34, -.030), (.46, -.018), (.56, -.040), (.63, -.052), (.69, -.030)]
EYE = A([.098, .062, .165])
def headspace(P): return (P - H) @ HX
def head():
    LIP = curl([(0, .020, .630), (0, .085, .715), (0, .190, .745), (0, .272, .690), (0, .272, .605), (0, .205, .575), (0, .165, .625)], .048, .017, 30, 1.25)
    def f(P):
        q = headspace(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; X = np.stack([x, y, z], 1); w, hi, lo = prof(z, W_), prof(z, TOP_), prof(z, LOW_); m, hh = (hi + lo) / 2, (hi - lo) / 2; e = (((x / w) ** 2.5 + (np.abs(y - m) / hh) ** 2.5 + 1e-9) ** .4 - 1) * np.minimum(w, hh) * .8; d = smax(e, np.maximum(-.10 - z, z - .692), .02)
        d = blend(.05, d, ell(X, (0, .020, -.02), (.140, .125, .150))); d = blend(.035, d, ell(X, (.100, -.010, .050), (.066, .088, .105)))                     # the skull, and the muscle that shuts the jaw
        d = blend(.018, d, cap(X, (.052, .102, .285), (.118, .108, .060), .020, .031)); d = blend(.012, d, cap(X, (.118, .108, .060), (.150, .150, -.045), .030, .012))   # a brow that sweeps back into a point
        d = smax(d, -ell(X, EYE + [.030, 0, 0], (.040, .026, .062)), .008); d = smin(d, ell(X, EYE, (.030, .024, .050)), .003)
        d = blend(.012, d, smax(ell(X, (.060, .072, .590), (.036, .034, .046)), -ell(X, (.082, .078, .606), (.026, .018, .020)), .006))                  # nostrils
        d = d + .0055 * np.sin(z * 74) * sst(.24, .30, z) * sst(.58, .50, z) * sst(.02, .05, y) * sst(.085, .05, x)                                   # wrinkles over the snarl
        rim = np.hypot(x - w * .93, (y - lo) * 1.) - .0155; d = blend(.008, d, np.maximum(rim, np.maximum(.06 - z, z - .66)))
        d = smax(d, -np.maximum(ell(X, (0, -.065, .37), (.066, .062, .290)), -9. * (z > 9)), .010)                                                   # the roof of the mouth
        r = np.hypot(y + .004, z - .048); th = np.arctan2(y + .004, z - .048); sp = np.abs((r / .030 - th / (2 * pi)) % 1 - .5) * .030; d = d + .007 * sst(.0085, .0045, sp) * (r < .072) * (x > .10)     # the spiral at the hinge
        T, O, D = along(q, LIP[0]); O[:, 0] /= 1.25; cu = np.linalg.norm(O, axis=1) - (.050 - .033 * T ** .8); cu = np.minimum(cu * .85, np.linalg.norm(q - LIP[0][-1], axis=1) - .024); return blend(.016, d, cu)
    def paint(t):
        P = t['P']; q = headspace(P); sx = q[:, 0]; x, y, z = np.abs(sx), q[:, 1], q[:, 2]; w, lo = prof(z, W_), prof(z, LOW_); k = VALUE(t) + .03; e, n, _ = cells(P, .036); c = tone(k + .10 * (n - .5), 'eitr'); c = shade(c, .40 * sst(.16, .03, e)); c = mix(c, tone(k - .18, 'eitr'), .7 * sst(.05, .09, y) * sst(.07, .03, x) * sst(.5, .3, z))
        T, O, D = along(q, LIP[0]); on = (np.linalg.norm(O, axis=1) < .066) * sst(.10, .16, T); c = mix(c, tone(k + .06, 'belly'), on)
        rim = np.hypot(x - w * .93, y - lo); rm = sst(.030, .020, rim) * (z > .05) * (z < .67); c = dark(mix(c, tone(k + .07, 'belly'), rm), rm, .5); c = dark(mix(c, tone(k + .05, 'belly'), (bw := sst(.040, .028, seg2(q, (.052, .102, .285), (.118, .108, .060), (.150, .150, -.045))))), bw, .5)
        r = np.hypot(y + .004, z - .048); th = np.arctan2(y + .004, z - .048); sp = np.abs((r / .030 - th / (2 * pi)) % 1 - .5) * .030; g = sst(.0095, .0055, sp) * (r < .074) * (x > .085); c = mix(c, tone(k * .35 + .50, 'rune'), g); glow(c, g)
        mouth = (t['N'] @ HX[:, 1] < -.05) * (y < lo + .050) * (x < w * .84) * (z > .07) * 1. ; c = mix(c, tone(k + .10 * np.sin(z * 95), 'gums'), np.maximum(mouth, 0)); nn = ell(np.stack([x, y, z], 1), (.082, .078, .606), (.028, .020, .022)); c = mix(c, tone(.05 + 0 * k, 'gums'), sst(.004, -.004, nn))
        i = ell(np.stack([x, y, z], 1), EYE, (.0315, .0255, .0515)) < .003; u, v_ = (z - EYE[2]) / .050, (y - EYE[1]) / .024; c = mix(c, tone(.62 + .25 * v_, 'amber'), i * 1.); glow(c, i * .95); c = mix(c, A([.02, .01, .03]), i * sst(.24, .15, np.hypot((u - .15) * 1.1, v_ * .22))); ed = np.abs(ell(np.stack([x, y, z], 1), EYE, (.036, .030, .060))); return mix(c, tone(.02 + 0 * k, 'eitr'), sst(.0060, .0025, ed) * (x > .07) * (1 - i))
    return f, paint
def seg2(q, a, b, c): X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); return np.minimum(cap(X, a, b, 0.), cap(X, b, c, 0.))
# ---------------------------------------------------------------- the jaw, in its own space, from the hinge
JW = [(-.05, .085), (.04, .122), (.16, .112), (.30, .084), (.44, .070), (.53, .058), (.60, .022)]; JT = [(-.05, .03), (.04, .028), (.16, .010), (.30, .016), (.44, .006), (.53, .026), (.60, .020)]; JB = [(-.05, -.040), (.04, -.082), (.16, -.090), (.30, -.072), (.44, -.056), (.53, -.046), (.60, -.012)]
def jawspace(P): return (headspace(P) - HINGE) @ JX
CHIN = curl([(0, -.015, .545), (0, -.050, .625), (0, -.130, .655), (0, -.200, .605), (0, -.190, .530), (0, -.135, .520), (0, -.118, .565)], .038, .014, 28, 1.2)
def jaw():
    def f(P):
        q = jawspace(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; w, hi, lo = prof(z, JW), prof(z, JT), prof(z, JB); m, hh = (hi + lo) / 2, (hi - lo) / 2; d = (((x / w) ** 2.4 + (np.abs(y - m) / hh) ** 2.4 + 1e-9) ** (1 / 2.4) - 1) * np.minimum(w, hh) * .8; d = smax(d, np.maximum(-.05 - z, z - .60), .015)
        d = blend(.008, d, np.maximum(np.hypot(x - w * .92, y - hi) - .014, np.maximum(.10 - z, z - .575))); d = smax(d, -ell(np.stack([x, y, z], 1), (0, .030, .33), (.060, .048, .25)), .010)
        T, O, D = along(q, CHIN[0]); O[:, 0] /= 1.2; cu = np.linalg.norm(O, axis=1) - (.040 - .027 * T ** .8); return blend(.014, d, np.minimum(cu * .85, np.linalg.norm(q - CHIN[0][-1], axis=1) - .020))
    def paint(t):
        P = t['P']; q = jawspace(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; w, hi, lo = prof(z, JW), prof(z, JT), prof(z, JB); k = VALUE(t) + .03; e, n, _ = cells(P, .036); c = shade(tone(k + .10 * (n - .5), 'eitr'), .40 * sst(.16, .03, e)); un = sst(.4, .75, -(t['N'] @ HX @ JX)[:, 1]); pl = (z / .05) % 1; c = mix(c, shade(tone(k + .02, 'belly'), .5 * sst(.14, 0, pl)), un)
        T, O, D = along(q, CHIN[0]); c = mix(c, tone(k + .06, 'belly'), (np.linalg.norm(O, axis=1) < .055) * sst(.08, .14, T)); rm = sst(.028, .018, np.hypot(x - w * .92, y - hi)) * (z > .09); c = dark(mix(c, tone(k + .07, 'belly'), rm), rm, .5); ins = (y > hi - .055) * (x < w * .80) * ((t['N'] @ HX @ JX)[:, 1] > .1) * (z > .08) * (z < .575); return mix(c, tone(k, 'gums'), ins * 1.)
    return f, paint
def fangs(rows, back):
    "rows: [z, how far out, length, lean]. back: from a tooth's own place to the figure's"
    def f(P):
        q = back(P); X = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); d = np.full(len(P), 9.)
        for a, b, r in rows: m = (np.abs(X - (A(a) + b) / 2) < np.abs(A(a) - b) / 2 + .05).all(1); d[m] = np.minimum(d[m], cap(X[m], a, b, r, .0015))
        return d * .9
    return f
UP = [((np.interp(z, *zip(*W_)) * .90, np.interp(z, *zip(*LOW_)) + .012, z), (np.interp(z, *zip(*W_)) * .84, np.interp(z, *zip(*LOW_)) - l, z - .25 * l), r) for z, l, r in ((.17, .042, .012), (.225, .050, .013), (.28, .050, .013), (.39, .055, .013), (.445, .050, .013), (.50, .060, .014), (.575, .150, .022), (.635, .060, .013))]
DN = [((np.interp(z, *zip(*JW)) * .90, np.interp(z, *zip(*JT)) - .010, z), (np.interp(z, *zip(*JW)) * .86, np.interp(z, *zip(*JT)) + l, z - .20 * l), r) for z, l, r in ((.19, .040, .012), (.25, .046, .012), (.31, .046, .012), (.37, .046, .012), (.43, .050, .012), (.515, .115, .019), (.560, .045, .010))]

VALUE = None
def build():
    global VALUE
    K = kit(S, lambda J, HC: []); K.bones[:] = bones(); K.ids.clear(); K.ids.update({b[0]: i for i, b in enumerate(K.bones)}); K.grips.clear(); Wt, add = K.Wt, K.add; VALUE = K.value
    def chainW(C, ts, names):
        "each place follows the two joints it lies between"
        def w(P):
            T, O, D = along(P, C); o = np.zeros((len(P), len(K.bones)))
            for i, (t, n) in enumerate(zip(ts, names)):
                a = np.ones(len(P)) if i == 0 else sst(-.5, .5, (T - t) / (ts[i] - ts[i - 1])); b = sst(-.5, .5, (T - ts[i + 1]) / (ts[i + 1] - t)) if i + 1 < len(ts) else 0; o[:, K.ids[n]] = np.clip(a - b, 0, 1)
            return o / np.maximum(o.sum(1, keepdims=True), 1e-9)
        return w
    NW = chainW(NECK, list(NT) + [1.02], ['Neck%d' % i for i in range(7)] + ['Head']); WW = dict(neck=NW, bendA=Wt(BendA=1), bendB=Wt(BendB=1), tail=chainW(TAIL, TT, ['Tail%d' % i for i in range(4)]))
    for n, tris, h in (('neck', 3300, .0125), ('bendA', 1250, .0120), ('bendB', 1000, .0115), ('tail', 1000, .0100)):
        C, R, side = BODY[n]; f, p = body(n); m = max(r for _, r in R) + .03; lo, hi = C.min(0) - m, C.max(0) + m; lo[1] = FLOOR - .01; add(n, f, lo, hi, tris, WW[n], p, h=h, res=1.15 if n == 'neck' else .95)
    def addh(name, f, lo, hi, tris, w, paint, **more): add(name, lambda P: BIG * f(H + (P - H) / BIG), grown_(lo), grown_(hi), tris, lambda P: w(H + (P - H) / BIG), lambda t: paint(dict(t, P=H + (t['P'] - H) / BIG)), **more)
    f, p = head(); addh('skull', f, (-.20, 1.44, .18), (.20, 1.98, 1.16), 3000, Wt(Head=1), p, h=.0075, res=1.7); f, p = jaw(); addh('jaw', f, (-.16, 1.14, .30), (.16, 1.74, .98), 1500, Wt(Jaw=1), p, h=.0072, res=1.35)
    ivory = lambda t: tone(VALUE(t) + .14, 'belly'); addh('fangs', fangs(UP, headspace), (-.14, 1.36, .45), (.14, 1.72, 1.06), 900, Wt(Head=1), ivory, h=.0048, res=.8); addh('teeth', fangs(DN, jawspace), (-.14, 1.24, .45), (.14, 1.66, .98), 760, Wt(Jaw=1), ivory, h=.0048, res=.8)
    G = [curve([jaw_(q) for q in ((0, -.020, .08), (0, .012, .24), (0, .030, .40), (x * .012, .020, .54), (x * .040, .035, .66), (x * .058, .070, .73))], 24) for x in (-1, 1)]
    def tongue(P): return np.minimum(*[(np.linalg.norm(O / [1.25, 1, 1], axis=1) - prof(T, [(0, .034), (.5, .026), (.75, .014), (1, .003)])) * .8 for T, O, D in (along(P, c) for c in G)])
    a, b = around(np.concatenate(G), .05); addh('tongue', tongue, a, b, 420, lambda P: (lambda z: (lambda o: (o.__setitem__((slice(None), K.ids['Tongue']), sst(.10, .24, z)), o.__setitem__((slice(None), K.ids['Jaw']), 1 - sst(.10, .24, z)), o)[2])(np.zeros((len(P), len(K.bones)))))(jawspace(P)[:, 2]), lambda t: tone(VALUE(t) + .10, 'gums'), h=.0058, res=.7)
    # curls that sweep back from the skull, two on a side
    NP = [[(.10, .105, .00), (.185, .190, -.12), (.250, .255, -.28), (.262, .350, -.400), (.205, .405, -.400), (.180, .355, -.345)], [(.13, .000, -.03), (.235, .020, -.14), (.320, .010, -.28), (.345, .070, -.390), (.285, .115, -.390), (.262, .075, -.335)]]
    L = [curl([out_((x * p[0], p[1], p[2])) for p in N], r, .015, 26) for N, r in zip(NP, (.056, .046)) for x in (-1, 1)]; a, b = around(np.concatenate([l[0] for l in L]), .06); addh('lappets', tendrils(L), a, b, 1100, Wt(Head=1), curled(), h=.0072, res=.9)
    # and along the nape
    L = []
    for t, s in ((.90, .82), (.765, .98), (.625, 1.10), (.480, 1.16), (.335, 1.08), (.195, .90)):
        c, e = at(NECK, t), at(NECK, t + .01); d = nrm(e - c); u = np.cross(d, A([1., 0, 0])); r = float(prof(A([t]), NR)[0]); o = c + u * r * .90; L.append(curl([o + (u * a - d * b) * s for a, b in ((-.03, -.03), (.10, .035), (.185, .130), (.195, .245), (.125, .290), (.080, .225))], .066 * s, .0135, 26, .82))
    a, b = around(np.concatenate([l[0] for l in L]), .07); add('mane', tendrils(L), a, b, 1500, lambda P: NW(NECK[np.argmin(((P[:, None] - NECK[None]) ** 2).sum(2), 1)]), curled(), h=.0085, res=.9)
    # the tail ends in three of them
    E = TAIL[-1]; d = nrm(TAIL[-1] - TAIL[-3]); sd = BODY['tail'][2]; u = np.cross(d, sd); L = [curl([E - d * .05, E + d * .07 + (u * y + sd * x) * .05, E + d * .15 + (u * y + sd * x) * .13, E + d * .13 + (u * y + sd * x) * .22, E + d * .05 + (u * y + sd * x) * .20], .032, .013, 22) for y, x in ((1, 0), (-.5, .87), (-.5, -.87))]; a, b = around(np.concatenate([l[0] for l in L]), .05); add('tip', tendrils(L), a, b, 560, Wt(Tail3=1), curled(), h=.0068, res=.7)
    # ------------------------------------------------------------ Thor's tackle: an iron hook through the corner of the mouth, the torn line, and the ox's head
    B = grown_(out_(BITE)); HK = curve([B + q for q in ((-.050, .060, .0), (.010, .075, .0), (.045, .030, .0), (.040, -.045, .0), (-.005, -.085, .0), (-.055, -.055, .0), (-.050, -.010, .0))], 26); add('hook', lambda P: np.minimum(cap(P, HK[-1], HK[-1] + [-.004, .030, 0], .020, .002), (lambda T, O, D: np.linalg.norm(O, axis=1) - .0125)(*along(P, HK))), *around(HK, .035), 420, Wt(Head=1), K.metal('steel', k0=-.10), h=.0052, res=.7)
    LN = curve([B + q for q in ((.030, -.075, 0), (.032, -.20, .006), (.022, -.34, -.006), (.034, -.46, .010), (.016, -.56, .02))], 26); lw = chainW(LN, [0, .36, .78], ['Line', 'Bait', 'End'])
    def line(P): T, O, D = along(P, LN); a = np.arctan2(O[:, 0], O[:, 2]); r = np.linalg.norm(O, axis=1); return (r - .0125 - .0035 * np.sin(3 * a + P[:, 1] * 230) * (T < .93) - .010 * sst(.90, 1, T) * np.sin(a * 5) ** 2) * .8
    add('line', line, *around(LN, .035), 380, lw, lambda t: tone(VALUE(t) + .10 + .10 * np.sin(t['P'][:, 1] * 230), 'straw'), h=.0055, res=.7); O_ = B + [.026, -.345, 0]
    def ox(P):
        q = P - O_; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; X = np.stack([x, y, z], 1); w = prof(-y, [(-.075, .050), (-.04, .070), (.02, .066), (.08, .040), (.14, .034), (.185, .026)]); d = smax((((x / w) ** 2.4 + (np.abs(z) / (w * .80)) ** 2.4 + 1e-9) ** (1 / 2.4) - 1) * w * .75, np.maximum(-.185 - y, y - .075), .014)
        d = smax(d, -ell(X, (.056, .005, .040), (.021, .024, .028)), .006); d = smax(d, -ell(X, (.014, -.135, .034), (.010, .036, .022)), .004); return blend(.010, d, np.minimum(cap(X, (.045, .055, 0), (.130, .070, .010), .024, .018), cap(X, (.130, .070, .010), (.185, .150, .030), .018, .003)))
    def oxp(t): q = t['P'] - O_; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; k = VALUE(t) + .24; c = tone(k, 'bone'); c = mix(c, tone(k - .28, 'oldwood'), sst(.066, .085, x)); return mix(c, A([.05, .03, .05]), np.maximum(sst(.006, -.004, ell(np.stack([x, y, z], 1), (.056, .005, .040), (.021, .024, .028))), sst(.004, -.002, ell(np.stack([x, y, z], 1), (.014, -.135, .034), (.010, .036, .022)))))
    add('ox', ox, O_ - [.21, .20, .09], O_ + [.21, .17, .09], 760, Wt(Bait=1), oxp, h=.0062, res=1.1); return K
if __name__ == '__main__': big = 'final' in sys.argv; finish('Serpent', build, sys.argv[1], 3072 if big else 1024, 2048 if big else 1024)
