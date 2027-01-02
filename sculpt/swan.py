"""Swan, a soldier of the old Hussite faith: a kettle hat, mail over a dagged hood, a quilted coat, a threshing flail made for war, and a painted shield as tall as his chest.
python swan.py out.pkl [final]

From the references. He dresses two hundred years behind everyone else on purpose: what he wears is what his people wore when they beat five crusades, from 1420 to 1434.
Most of them were farmers and craftsmen, with no uniform. They wore a thick quilted coat, and over it whatever could be taken from the knights who came: here a hood of mail, worn
over a cloth one whose edge is cut into tongues (dags). The kettle hat is the common helmet of German and Czech foot soldiers, a bowl with a wide sloping brim, its lining held
by a row of rivets. The flail is a farmer's: the short beater hangs from the pole by a chain. The one in the army museum in Prague has a beater 67 cm long and 7 cm thick, of wood,
with iron rods along it and sleeves round it that hold the spikes. The shield is a Bohemian pavise: wood, with linen or leather glued over it and painted, taller than it is wide,
and with a hollow ridge down the middle where the hand that carries it goes. What is painted on it is in swan_arms.py.
His coat is straw gold, his hose plum, and the shield blue and red, so from above he is a steel disk beside a blue one."""
from common import *
from kratt import tube, turnm
from face import Face, inside, ringed
from swan_arms import SWAN, QUILL, BEAK, CUP, SCROLL
S = dict(hand=1.12, head=1.07, leg=1.11, wide=1.04, arm=1.0, sunk=.012, ahead=.016, tris=.80)
RAMPS['straw2'] = ['2a1018', '5a2c1e', '905528', 'be823a', 'dea95a', 'f4d092', 'fff2d6']; RAMPS['mail'] = ['08080f', '15161f', '262832', '40444f', '686e7a', '9ea6b0', 'e6ecf0']; RAMPS['plum'] = ['180518', '340c2c', '581a40', '7c2a50', 'a04a68', 'c87e90', 'f0c4c4']
RAMPS['azure'] = ['0a1244', '123284', '1a62be', '2c8edc', '5cbaf2', 'a6e0fe', 'e6f8ff']; RAMPS['hide3'] = ['180a14', '381a1c', '5e3022', '88502e', 'b27642', 'd8a468', 'f6d8a8']; RAMPS['weather'] = ['481626', '8c3c38', 'c07450', 'e09c74', 'f2bc94', 'fcd8b8', 'fff0e0']; RAMPS['grizzle'] = ['1c1420', '362a34', '5a4c52', '82746e', 'a89a8c', 'cec4b2', 'f2ece0']
from surface import MATERIAL, FEEL; FEEL.update(mail=(.58, .55)); MATERIAL.update(straw2='linen', mail='mail', plum='wool', azure='leather', hide3='leather', weather='skin', grizzle='hair')
SHIELD = A([1.5, 1., 0.])            # where the shield's middle lies while he is sculpted
TOP, LINK, BEAT = .735, .735, .880   # along the flail: the eye at the top of the pole, where the chain begins, where the beater does

def quilt(a, b):
    "cloth sewn in diamonds: how full each place is, from 0 on a seam to 1, and how far it is from the nearest seam"
    u, v = np.abs((a + b) - np.round(a + b)), np.abs((a - b) - np.round(a - b)); return sst(0, .34, u) * sst(0, .34, v), np.minimum(u, v)
def quilted(k, full, seam, along_, col='straw2', k0=0.):
    "its colour: light where it is full, a dark seam, and the thread that holds it"
    c = tone(k + k0 + .10 * (full - .5), col); c = mix(c, c * [.52, .40, .42], .85 * np.exp(-(seam / .045) ** 2)); return mix(c, tone(k + .26, col), .55 * sst(.030, .018, seam) * (np.sin(along_) > .1))

def own(J, HC):
    "his own bones: the coat's skirts, what hangs from his belt, the two joints of the flail, and the shield"
    h = J['hips']; return [('SkirtF', 'Hips', h + A([0, .0, .10])), ('SkirtB', 'Hips', h + A([0, .0, -.10])), ('Bag', 'Hips', h + A([-.235, .035, .060])), ('Blade', 'Hips', h + A([.185, .035, -.040])), ('Chain', 'Weapon', A([0, LINK, 0.])), ('Flail', 'Chain', A([0, BEAT, 0.])), ('Shield', 'Root', SHIELD)]

def build():
    K = kit(S, own); K.py = lambda x, y, z: A([x, y + K.up, z]); K.sec = lambda P, f=.80: (np.arctan2(P[:, 0], P[:, 2] / f), np.hypot(P[:, 0], P[:, 2] / f))
    coat(K); head(K); arms(K); legs(K); flail(K); shield(K); return K

def coat(K):
    J, HC, hk, add, Wt, value, metal, dy, py, sec = K.J, K.HC, K.hk, K.add, K.Wt, K.value, K.metal, K.up, K.py, K.sec; leather = K.cloth('hide3')
    wT = Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]))
    hem = .715 + dy; BELT = 1.045 + dy
    cp_ = [(hem - .03, .300), (hem + .08, .288), (.88 + dy, .272), (.97 + dy, .238), (1.045 + dy, .188), (1.12 + dy, .200), (1.24 + dy, .240), (1.35 + dy, .262), (1.44 + dy, .246), (1.51 + dy, .180), (1.56 + dy, .115)]
    def fall(P):   # how far down the skirt, and its few big folds
        th, r = sec(P); y = P[:, 1]; v = np.clip((1.03 + dy - y) / (1.03 + dy - hem), 0, 1.15); return th, r, y, v, .020 * v ** .9 * np.cos(th * 5 + .4) + .006 * v * np.sin(th * 9 + 1)
    def q_(th, y): return quilt(th / (2 * pi) * 15 + .25, (y - dy) / .112)
    def slit(P, v): return np.where(P[:, 2] > 0, .004 + .060 * np.clip(v - .18, 0, 1) - np.abs(P[:, 0] - .012), -1.)
    def jack(P):
        th, r, y, v, fo = fall(P); full, _ = q_(th, y); ed = np.exp(-((y - hem - .012) / .010) ** 2); R = prof(y, cp_) + fo + .0125 * (full - .4) * sst(1.55 + dy, 1.50 + dy, y) * (1 - ed) + .003 * ed; d = (r - R) * .74; d = smax(d, -(d + .026) - 3. * np.maximum(y - .96 - dy, 0), .008)
        d = smax(d, slit(P, v) * (v > .15) - .2 * (v <= .15), .008); return smax(d, np.maximum(y - 1.55 - dy, hem - y), .010)
    def jackp(t):
        P = t['P']; th, r, y, v, fo = fall(P); full, seam = q_(th, y); k = value(t); inn = ((t['N'][:, 0] * P[:, 0] + t['N'][:, 2] * P[:, 2]) < -.02 * r) * (y < .99 + dy); c = quilted(k - .02, full, seam, (y + th * .3) * 620); c = mix(c, c * [.84, .74, .70], .5 * sst(.5, .8, noise(P, 12)) + .45 * sst(.45, 1.05, v))
        e = np.maximum(sst(hem + .024, hem + .020, y), sst(-.018, -.014, slit(P, v)) * (v > .15) * (P[:, 2] > 0)); c = dark(mix(c, tone(k - .02, 'hide3'), e), e, .5); return np.where(inn[:, None], tone(k - .22, 'sack'), c)
    def leg_(x): return lambda P: 1.25 * sst(.08, .75, fall(P)[3]) * sst(-.03, .07, P[:, 0] * x) * sst(-.20, .04, P[:, 2] + .06)
    # ------------------------------------------------------------ the mail hood: it lies on the coat and the shoulders like a wet cloth. Under its edge, the tongues of a cloth hood
    def under(P):   # everything that the mail lies on
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); th, r = sec(P); d = (r - prof(P[:, 1], cp_[3:])) * .78; d = smax(d, P[:, 1] - 1.56 - dy, .04); d = blend(.10, d, cap(X, py(.10, 1.475, -.01), J['shoulder'] + [.01, -.012, 0], .080, .104), cap(P, py(0, 1.50, -.012), HC + [0, -.03, -.01], .092, .085))
        d = np.minimum(d, 9); a, b = J['shoulder'] + [.01, -.012, 0], J['elbow']; return blend(.03, d, cap(X, a, b, .104, .085))
    def skull_(P): return blend(.03, ell(P, HC + A([0, .018, -.012]) * hk, A([.108, .128, .124]) * hk), ell(P, HC + A([0, -.075, .020]) * hk, A([.080, .068, .088]) * hk))
    def cowl(P): return blend(.055, under(P), skull_(P))
    MC = py(0, 1.60, -.01)
    def reach(P, rx, ry, rz, lower=0.):
        "how far down the shoulders a place is: 1 at the edge"
        q = P - MC; return np.sqrt((q[:, 0] / rx) ** 2 + (np.minimum(q[:, 1], 0) / ry) ** 2 + (q[:, 2] / rz) ** 2), np.arctan2(q[:, 0] / rx, q[:, 2] / rz)
    def mr(P): return reach(P, .395, .215, .315)
    def top_(x): return lambda P: sh(x)(P) * sst(1.34 + dy, 1.44 + dy, P[:, 1])   # its shoulders go as the mail on them does, so that it never comes through
    K.hid = lambda P: .028 * sst(.90, .72, mr(P)[0]) * sst(1.36 + dy, 1.42 + dy, P[:, 1])   # what lies deep under the mail is pressed in, so that it never comes through
    add('coat', lambda P: jack(P) + K.hid(P), (-.37, hem - .02, -.33), (.37, 1.57 + dy, .33), 3700, Wt(Hips=lambda P: sst(1.12 + dy, 1.0 + dy, P[:, 1]) * (1 - .9 * sst(.05, .6, fall(P)[3])), Spine=lambda P: sst(1.0 + dy, 1.12 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1]), Thigh_L=leg_(1), Thigh_R=leg_(-1), UpperArm_L=top_(1), UpperArm_R=top_(-1), SkirtF=lambda P: .5 * sst(.08, .6, fall(P)[3]) * sst(.05, .16, P[:, 2]) * sst(.10, .02, np.abs(P[:, 0])), SkirtB=lambda P: sst(.08, .6, fall(P)[3]) * sst(.02, -.12, P[:, 2])), jackp, h=.0062, res=1.05)
    def gape(P): q = (P - HC) / hk; return (np.hypot(q[:, 0] / .074, (q[:, 1] + .012) / .121) - 1) * .07 * hk   # the opening for his face
    def hug(P): return .017 * np.exp(-(np.maximum(gape(P) - .004, 0) / .020) ** 2) * sst(0, .03, P[:, 2] - HC[2]) * sst(-.105, -.050, (P[:, 1] - HC[1]) / hk)   # round his face it is drawn in against the cheeks
    def mail(P):
        e, a = mr(P); y = P[:, 1]; d = np.abs(cowl(P) - .0195 + hug(P) - .006 * np.exp(-((e - .97) / .035) ** 2)) - .0085 - .0035 * np.exp(-((gape(P) - .006) / .007) ** 2) * (P[:, 2] > HC[2]); d = smax(d, (e - 1) * .20, .006); d = smax(d, np.where(P[:, 2] > HC[2] + .0, -gape(P), -1.), .006); return smax(d, y - HC[1] - .085 * hk, .01)
    def mailp(t):
        P = t['P']; e, a = mr(P); up_ = P[:, 1] > 1.575 + dy; row = np.where(up_, (P[:, 1] - dy) / .0155, (.62 * np.hypot(P[:, 0] / .395, P[:, 2] / .315) + .55 * np.maximum(MC[1] - P[:, 1], 0) / .215) * 25.); n = np.where(up_, 42, 92.); i = np.floor(row); u = (a / (2 * pi) * n + .5 * (i % 2)) % 1 - .5; v = row - i - .5; rr = np.hypot(u * .92, v); ring_ = np.exp(-((rr - .36) / .12) ** 2); hole = sst(.24, .10, rr)
        k = .42 * value(t) + .58 * (value(t) - .04); sh = sst(-.3, .5, v) ; c = tone(k - .13 + .26 * ring_ * (.55 + .6 * sh) - .16 * hole, 'mail'); inn = cowl(P) + hug(P) < .0165; c = np.where(inn[:, None], tone(k - .2, 'hide3'), c); fe = sst(.0145, .0125, gape(P)) * (P[:, 2] > HC[2] + .01) * (gape(P) > -.02); c = dark(mix(c, tone(k + .02, 'hide3'), fe), fe, .5); br = sst(.945, .955, e); return dark(mix(c, tone(k + .02 + .16 * np.sin(a * 210) * sst(.5, .2, np.abs(e - .975) * 30), 'bronze'), br), br, .5)   # the last rows are of brass
    hd = lambda P: np.maximum(sst(HC[1] - .195, HC[1] - .125, P[:, 1]), sst(.045, .012, gape(P)) * sst(-.01, .03, P[:, 2] - HC[2])); nk = lambda P: sst(1.53 + dy, 1.61 + dy, P[:, 1]) * (np.hypot(P[:, 0], P[:, 2]) < .17)   # the edge round his face goes with his head
    def sh(x): return lambda P: .55 * sst(.60, 1.05, mr(P)[0]) * sst(.16, .30, P[:, 0] * x)
    wM = Wt(Head=hd, Neck=lambda P: nk(P) * (1 - hd(P)), Chest=lambda P: (1 - nk(P)) * (1 - hd(P)) + 1e-3, UpperArm_L=sh(1), UpperArm_R=sh(-1))
    add('mail', mail, (-.42, 1.37 + dy, -.34), (.42, HC[1] + .11 * hk, .34), 2900, wM, mailp, h=.0060, res=1.25, soft=.004)
    def dr(P):
        e, a = reach(P, .405, .222, .325); u = (a / (2 * pi) * 17 + .5) % 1 - .5; e1 = 1.20 + .165 * np.sqrt(np.clip(1 - (u / .41) ** 2, 0, 1)); return e, a, u, e1
    def dags(P):
        e, a, u, e1 = dr(P); d = np.abs(blend(.02, cowl(P), jack(P) + .004 + 9 * (e < .9)) - .0115 - .005 * sst(.98, 1.06, e) - .011 * sst(.98, 1.2, e) * (1 - (2 * u) ** 2) - .003 * np.exp(-((e - e1 + .05) / .03) ** 2)) - .0068; d = smax(d, (e - e1) * .18, .005); d = smax(d, (np.abs(u) - .41 - 1.2 * np.maximum(1.07 - e, 0)) * .13, .004); return smax(d, (.86 - e) * .25, .004)
    def dagp(t): e, a, u, e1 = dr(t['P']); k = value(t) - .07; c = tone(k, 'wine') * [.96, .80, .86]; b = np.minimum((e1 - e) * .25, (.41 - np.abs(u)) * .13); ln = sst(.0125, .0105, b) * (e > 1.0); c = dark(mix(c, tone(k + .12, 'wine'), ln), ln, .5); return mix(c, tone(k + .30, 'wine'), .6 * sst(.0026, .0014, np.abs(b - .0155)) * (np.sin((e * 3 + a) * 190) > 0) * (e > 1.))
    def along_(x):   # each tongue goes as one piece with the arm or with the chest; under the mail they go as the mail does
        def f(P): e, a, u, _ = dr(P); mid = np.sin(np.round(a / (2 * pi) * 17) / 17 * 2 * pi) * .405 * 1.12 * x; w = sst(.94, 1.01, e); return sh(x)(P) * (1 - w) + 3. * sst(.28, .43, mid) * w
        return f
    add('dags', dags, (-.58, 1.22 + dy, -.45), (.58, 1.60 + dy, .45), 2200, Wt(Chest=lambda P: 1 + 0 * P[:, 0], UpperArm_L=along_(1), UpperArm_R=along_(-1)), dagp, h=.0058, res=1.1, stuff=dict(wine='felt'))
    # ------------------------------------------------------------ belt, bag, and the strap it hangs by
    def outer(P): return np.minimum(jack(P), np.where(mr(P)[0] < 1, cowl(P) - .028, 9.))
    def onto(x, y, out=0., back=False):
        z = np.linspace(.40, 0, 320) * (-1 if back else 1); d = outer(np.stack([0 * z + x, 0 * z + y, z], 1)); i = int(np.argmax(d < out)); return A([x, y, z[i] if d[i] < out else 0.])
    def belt(P): th, r = sec(P); y = P[:, 1] - BELT - .010 * np.cos(th - .6); return smax(np.abs((r - .2045 - .05 * np.abs(y)) * .8) - .0085 - .0022 * np.exp(-((np.abs(y) - .0195) / .004) ** 2), np.abs(y) - .0250, .004)
    def beltp(t): th, r = sec(t['P']); y = t['P'][:, 1] - BELT - .010 * np.cos(th - .6); c = leather(t); k = value(t); return mix(c, tone(k + .22, 'hide3'), .7 * sst(.0026, .0014, np.abs(np.abs(y) - .0150)) * (np.sin(th * 130) > 0))
    add('belt', belt, (-.25, BELT - .05, -.21), (.25, BELT + .05, .21), 420, Wt(Hips=.65, Spine=.35), beltp, h=.0052)
    bk = A([.030, BELT + .008, .176]); tg = curve([bk + [.030, 0, -.002], bk + [.060, -.012, .004], bk + [.072, -.070, .030], bk + [.066, -.160, .058], bk + [.072, -.235, .076]], 20)
    def buckle(P):   # an iron ring, its pin, and the long end of the belt tucked through and hanging
        f = np.minimum(ring(P, bk, (.1, 0, 1), .0300, .0070, 1.2), cap(P, bk + [-.030, 0, .005], bk + [.031, .002, .009], .0050, .0036)); T, O, D = along(P, tg); w = np.abs(O[:, 0] + .35 * O[:, 1] * (T < .25)); n = np.sqrt(np.maximum((O * O).sum(1) - O[:, 0] ** 2, 0)); return np.minimum(f, smax(w - .0165 * prof(T, [(0, .9), (.85, 1), (1, .35)]), n - .0065, .003))
    lo, hi = around(np.vstack([tg, bk[None]]), .05); add('buckle', buckle, lo, hi, 420, Wt(Hips=lambda P: 1 - .7 * sst(BELT - .05, BELT - .18, P[:, 1]), SkirtF=lambda P: .7 * sst(BELT - .05, BELT - .18, P[:, 1])), lambda t: mix(leather(t), metal('steel', k0=-.05)(t), sst(.0445, .0420, np.linalg.norm((t['P'] - bk) * [1, 1, .6], axis=1)) * (t['P'][:, 1] > BELT - .034)), h=.0040, res=1.2)
    bn = nrm(A([-.86, 0, .50])); bu = A([0, 1., 0]); bs = np.cross(bu, bn); bc = py(-.262, .885, .118); RB = np.stack([bs, bu, bn], 1)   # across, up, out from him
    ends = bc + RB @ A([.100, .085, .005]), bc + RB @ A([-.100, .085, .005])
    strap = curve([ends[0]] + [onto(x, y + dy, .006) for x, y in ((-.165, 1.06), (-.090, 1.17), (-.010, 1.28), (.070, 1.385), (.130, 1.475))] + [py(.172, 1.585, .035), py(.180, 1.605, -.040)] + [onto(x, y + dy, .006, True) for x, y in ((.140, 1.47), (.060, 1.34), (-.040, 1.20), (-.140, 1.07))] + [ends[1]], 80)
    def sl(P): T, O, D = along(P, strap); q = P - py(0, 1.25, 0); n = nrm(q * A([1, 0, 1]) + np.outer(sst(1.42 + dy, 1.60 + dy, P[:, 1]), [0, .30, 0])); s = np.einsum('ij,ij->i', O, nrm(np.cross(D, n))); return T, s, np.sqrt(np.maximum((O * O).sum(1) - s * s, 0))
    lo, hi = around(strap, .05); add('strap', lambda P: (lambda T, s, n: smax(np.abs(s) - .0190, n - .0085 - .0022 * np.exp(-((np.abs(s) - .0145) / .004) ** 2), .004))(*sl(P)), lo, hi, 760, Wt(Hips=lambda P: sst(1.10 + dy, .98 + dy, P[:, 1]), Spine=lambda P: sst(.98 + dy, 1.10 + dy, P[:, 1]) * sst(1.32 + dy, 1.18 + dy, P[:, 1]) + 1e-4, Chest=lambda P: sst(1.18 + dy, 1.32 + dy, P[:, 1])), lambda t: (lambda T, s, n: mix(leather(t), tone(value(t) + .22, 'hide3'), .7 * sst(.0026, .0014, np.abs(np.abs(s) - .0115)) * (np.sin(T * 1100) > -.1)))(*sl(t['P'])), h=.0052)
    def bl(P): return (P - bc) @ RB
    def flap(q): return -.020 - .050 * np.sqrt(np.clip(1 - (q[:, 0] / .118) ** 2, 0, 1))   # the flap's round edge
    def bag(P):
        q = bl(P); x, y, z = q.T; w = prof(y, [(-.115, .098), (-.04, .112), (.06, .098), (.09, .088)]); d = smax(smax(np.abs(x) - w, np.abs(y + .008) - .098, .045), np.abs(z + .004) - prof(y, [(-.11, .040), (-.05, .046), (.09, .026)]), .030) + .003 * np.sin(x * 46) * sst(-.02, -.10, y); f = smax(d - .0085 - .002 * np.exp(-((y - flap(q) - .008) / .006) ** 2), np.maximum(flap(q) - y, -z - .030), .005)
        tie = np.min([cap(q, (s * .046, -.040, .048), (s * .050, -.066, .056), .0060, .0050) for s in (-1, 1)] + [cap(q, (s * .050, -.066, .056), (s * .058 + .006, -.128 - .010 * s, .054), .0050, .0068) for s in (-1, 1)], 0); return np.minimum(np.minimum(d, f), tie)
    def bagp(t): q = bl(t['P']); k = value(t) + .02; c = tone(k, 'hide3'); f = (q[:, 1] > flap(q)) * (q[:, 2] > -.02); c = mix(c, tone(k + .07, 'hide3') * [1.08, .92, .84], f * 1.); e = q[:, 1] - flap(q); c = mix(c, c * [.45, .38, .42], np.exp(-((e + .004) / .005) ** 2) * (q[:, 2] > 0)); return mix(c, tone(k + .28, 'hide3'), .7 * f * sst(.0026, .0014, np.abs(e - .013)) * (np.sin(q[:, 0] * 620) > -.1))
    lo, hi = around([bc], .175); add('bag', bag, lo, hi, 1000, Wt(Bag=1), bagp, h=.0052, res=1.1)
    # ------------------------------------------------------------ a falchion behind his left hip, as plain as a kitchen knife
    b0, b1 = py(.222, 1.075, .060), py(.262, .560, -.400); BL = Limb(b0, b1, (1., 0, 0))
    def blade(P):
        q = P - b0; y = q @ BL.y; X, Z = q @ BL.x, q @ BL.z; bow = .018 * (y / .5) ** 2; w = prof(y, [(.14, .0240), (.45, .0270), (.60, .0300), (.66, .0215), (.69, .004)]); s = smax(np.hypot(np.maximum(np.abs(X - bow) - w + .011, 0), Z) - .0125, np.maximum(.125 - y, y - .690), .004); h_ = smax(np.hypot(X, Z * 1.25) - .0155 - .0020 * np.sin(y * 260), np.maximum(-.012 - y, y - .115), .004); g = cap(P, BL.at(.118 / BL.L, -.062), BL.at(.122 / BL.L, .058), .0095, .0095)
        for yy in (.17, .42): s = np.minimum(s, smax(np.hypot(np.maximum(np.abs(X - .018 * (yy / .5) ** 2) - .0150, 0), Z) - .0155, np.abs(y - yy) - .011, .003))
        return np.minimum(np.minimum(s, h_), np.minimum(g, ell(P, BL.at(-.022 / BL.L), (.022, .020, .018))))
    def bladep(t): y = (t['P'] - b0) @ BL.y; k = value(t); c = tone(k - .06, 'black'); m = np.maximum.reduce([sst(.590, .594, y), sst(.0120, .0108, np.abs(y - .17)), sst(.0120, .0108, np.abs(y - .42)), sst(.132, .130, y) * sst(.104, .107, y), sst(-.006, -.008, y)]); c = mix(c, tone(k + .06, 'wood'), (y < .105) * 1.); return mix(c, metal('steel', k0=-.03)(t), m)
    lo, hi = around([b0 - BL.y * .05, b0 + BL.y * .70], .09); add('falchion', blade, lo, hi, 720, Wt(Blade=1), bladep, h=.0048, res=.9)

def head(K):
    J, HC, H, hk, add, Wt, value, metal = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.metal
    # his face: lean and weathered, a big bent nose, hollow cheeks, a long chin. All of it in centimetres, as in face.py
    MOVE = {10: (0, 8.6, 4.2), 152: (0, -9.7, 5.0), 377: (1.5, -9.5, 4.7), 400: (2.9, -8.7, 3.6), 1: (0, -1.75, 8.15), 2: (0, -2.75, 6.0), 358: (1.62, -1.55, 4.7), 327: (1.25, -2.35, 5.35), 168: (0, 3.3, 5.5), 6: (0, 1.5, 7.35), 0: (0, -4.25, 5.95), 17: (0, -5.95, 5.75), 291: (2.55, -4.95, 4.1), 13: (0, -4.80, 5.6), 14: (0, -5.0, 5.6),
            397: (5.1, -6.2, -.2), 288: (6.0, -4.2, -1.9), 365: (4.2, -7.5, 1.2), 454: (7.1, .7, -2.4), 356: (7.2, 2.5, -2.0), 345: (6.5, .55, 2.1), 362: (1.80, 2.20, 3.7), 263: (5.15, 2.55, 2.6), 386: (3.45, 3.15, 4.2), 374: (3.5, 1.85, 3.85), 285: (1.25, 3.55, 5.7), 334: (4.2, 4.75, 4.9), 300: (6.3, 4.2, 2.8), 425: (3.9, -3.3, 2.9)}
    def crown(q): X = q.copy(); X[:, 0] = np.abs(X[:, 0]); return blend(3.5, ell(q, (0, 3.8, -3.8), (7.5, 9.6, 9.0)), ell(X, (0, -3.6, -.6), (5.2, 4.8, 4.6)))
    FC = Face(H(0, .004, .052), .0116 * hk, MOVE, crown); cm, sm = FC.cm, .0116 * hk
    LID = ringed(A([(1.76, 2.10), (2.25, 2.62), (3.00, 2.98), (3.80, 3.02), (4.55, 2.76), (5.05, 2.40), (4.55, 2.08), (3.85, 1.84), (3.05, 1.80), (2.25, 1.92)]), 90); BALL, RB = A([3.42, 2.42, 2.20]), 1.86
    part = lambda x: prof(x, [(0, -4.92), (.8, -4.86), (1.7, -4.98), (2.6, -5.12)]); bow = lambda x: prof(x, [(0, -4.42), (.5, -4.32), (1.3, -4.52), (2.1, -4.86), (2.6, -5.12)]); low = lambda x: prof(x, [(0, -5.78), (.8, -5.74), (1.7, -5.46), (2.6, -5.12)])
    FOLD = curve([(1.95, -1.6, 0), (2.75, -3.0, 0), (3.25, -4.6, 0), (3.15, -5.9, 0)], 24)
    def two(X, c): T, O, D = along(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0]], 1), c); return T, np.sqrt((O * O).sum(1))
    def skull(P):
        q = cm(P); X = q.copy(); X[:, 0] = np.abs(X[:, 0]); d = FC.raw(q); near = (X[:, 2] > 0) & (X[:, 1] < 7.5) & (X[:, 1] > -9.5); e = X[near]; f = d[near]
        f = blend(.5, f, ell(e, BALL, A([1, 1, 1.]) * (RB + .22))); f = blend(.9, f, cap(e, (1.3, 3.75, 5.35), (4.6, 4.50, 4.0), .62, .45)); ins = inside(e[:, :2], LID); f = f + .09 * np.exp(-((ins + .55) / .12) ** 2) * (e[:, 1] > 2.5) * (e[:, 2] > 1.5) + .07 * np.exp(-((ins + .75) / .18) ** 2) * (e[:, 1] < 2.1) * (e[:, 2] > 1.5); f = np.where(e[:, 2] > 1.2, smax(f, ins, .10), f)
        f = blend(.35, f, cap(e, (0, -4.62, 5.50), (1.9, -4.86, 4.72), .40, .18), cap(e, (0, -5.38, 5.42), (1.7, -5.30, 4.72), .50, .22)); f = f + .14 * np.exp(-((e[:, 1] - part(e[:, 0])) / .13) ** 2) * sst(2.7, 2.1, e[:, 0]) * (e[:, 2] > 2.5); T, g = two(e, FOLD); f = f + .20 * np.exp(-(g / .30) ** 2) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)) - .10 * np.exp(-((g - .75) / .45) ** 2) * (e[:, 0] > 2.6)
        for yy in (5.55, 6.45): f = f + .07 * np.exp(-((e[:, 1] - yy + .03 * e[:, 0] ** 2) / .14) ** 2) * sst(4.2, 3., e[:, 0])
        f = f + .10 * np.exp(-((e[:, 0] - .48 - .06 * (e[:, 1] - 4)) / .15) ** 2) * sst(3.1, 3.6, e[:, 1]) * sst(5.4, 4.7, e[:, 1]); f = blend(.35, f, ell(e, (1.15, -1.75, 5.4), (.62, .55, .72))); f = smax(f, -ell(e, (.66, -2.38, 5.75), (.36, .24, .62)), .12); d[near] = f
        return smax(d, -2.6 - q[:, 2], .3) * sm
    def facep(t):
        q = cm(t['P']); sx, x, y, z = q[:, 0], np.abs(q[:, 0]), q[:, 1], q[:, 2]; fr = sst(.3, 2., z); spot = lambda X, Y, a, b: np.exp(-(((x - X) / a) ** 2 + ((y - Y) / b) ** 2)); k = value(t); k = .46 + .88 * (k - .46) + .075; c = tone(k, 'weather'); P = t['P']
        m = lambda c, to, w: mix(c, c * A(to), np.clip(w, 0, 1)); drawn = lambda d, w: np.exp(-(d / w) ** 2)
        c = m(c, [1.05, .74, .66], fr * (.55 * spot(4.9, -.2, 1.9, 1.3) + .60 * spot(0, -1.5, 1.3, 1.2) + .2 * spot(0, -8.8, 1.6, 1.2))); c = m(c, [1.06, 1.05, 1.0], .5 * fr * spot(0, 6.0, 3.5, 1.5)); c = m(c, [.74, .66, .72], .50 * fr * spot(4.6, -3.9, 1.6, 2.1))   # wind-burnt cheeks and nose, hollows below the cheekbones
        st = sst(-2.6, -3.9, y + .9 * np.exp(-(x / 2.) ** 2) * (y > -4.6) * 1.) * sst(6.9, 5.4, x) * (1 - .8 * np.exp(-(x / 2.3) ** 4 - ((y + 5.05) / .62) ** 2)); dots = noise(P, 520) * .6 + noise(P + 3, 300) * .4; c = m(c, [.66, .68, .78], .62 * fr * st); c = mix(c, tone(k - .12 + .5 * (dots - .5), 'grizzle'), .42 * fr * st * sst(.38, .62, dots))   # two days' beard, grey
        c = m(c, [.66, .46, .52], fr * (.62 * spot(3.4, 3.15, 2.1, .75) + .42 * spot(1.5, 2.6, .75, 1.3))); c = m(c, [.72, .54, .60], .5 * fr * np.exp(-(((x - 3.4) / 1.6) ** 2 + ((y - 1.00 + .06 * (x - 3.4) ** 2) / .26) ** 2)))
        c = m(c, [.62, .40, .40], fr * (.55 * spot(0, -2.95, 1.1, .36) + .6 * drawn(np.hypot((x - 1.15) / .58, (y + 1.72) / .66) - 1, .18) * sst(1.25, 1.5, x) + .40 * spot(0, -6.35, 1.2, .30))); c = m(c, [.26, .13, .18], .85 * fr * np.exp(-(((x - .68) / .36) ** 2 + ((y + 2.38) / .18) ** 2)) * (z > 4.6)); T, g = two(np.stack([x, y], 1), FOLD); c = m(c, [.58, .38, .40], .62 * fr * drawn(g, .17) * np.sin(pi * np.clip(T * .9 + .1, 0, 1)))
        for i, yy in enumerate((5.55, 6.45)): c = m(c, [.66, .48, .48], .5 * fr * drawn(y - yy + .03 * x ** 2, .12) * sst(4.4, 3., x))
        c = m(c, [.60, .42, .44], .6 * fr * drawn(x - .48 - .06 * (y - 4), .12) * sst(3.1, 3.6, y) * sst(5.5, 4.8, y))
        for a in (-.25, .12, .45): u, v = x - 5.35, y - 2.4; c = m(c, [.66, .48, .50], .45 * fr * drawn(v - a * u - .5 * a, .07) * sst(.1, .4, u) * sst(1.5, .9, u))   # lines at the corner of the eye
        c = m(c, [1.14, 1.16, 1.16], fr * (.6 * np.exp(-((sx - .12) / .26) ** 2) * sst(-1.9, -1.2, y) * sst(3.2, 2.2, y) + .8 * np.exp(-(((sx - .16) / .34) ** 2 + ((y + 1.35) / .28) ** 2)) + .4 * spot(4.9, 1.0, 1.0, .35)))
        mo = (z > 2.5) * sst(2.66, 2.4, x); up = mo * sst(-.05, .05, bow(x) - y) * sst(-.03, .03, y - part(x)); lo = mo * sst(-.07, .07, y - low(x)) * sst(-.03, .03, part(x) - y); lip = tone(k, 'weather'); c = mix(c, lip * [.78, .48, .46], .8 * up); c = mix(c, lip * [.90, .60, .56], .7 * lo); c = mix(c, A([.20, .07, .09]), .9 * mo * drawn(y - part(x), .075))
        i = inside(np.stack([x, y], 1), LID); eye = z > 1.2; top_ = sst(2.2, 2.5, y - .10 * (x - 3.4)); c = m(c, [.50, .30, .36], .75 * eye * drawn(i + .52, .10) * top_); c = mix(c, A([.16, .07, .09]), eye * top_ * sst(-.19, -.11, i)); c = m(c, [.56, .34, .36], .75 * eye * (1 - top_) * sst(-.16, -.05, i))
        yb = prof(x, [(.9, 3.62), (2.4, 4.08), (4.3, 4.62), (6.2, 3.95)]); w_ = prof(x, [(.9, .42), (1.8, .58), (4.0, .50), (6.2, .10)]); stroke = .5 + .5 * np.sin((x * 1.5 - (y - yb) * 2.0) * 7 + 3 * noise(P, 60)); w = sst(1.3, .55, np.abs(y - yb) / w_ + .34 * stroke) * sst(.75, 1.2, x) * sst(6.4, 5.9, x); return mix(c, tone(k - .30 + .26 * stroke, 'grizzle'), .93 * fr * w)
    wH = Wt(Head=1); add('head', skull, H(-.115, -.155, -.02), H(.115, .125, .165), 3000, wH, facep, h=.0026, res=3.0, squash=(1, 1, .45), soft=.0055)
    for s, x in (('L', 1), ('R', -1)):
        at_ = FC.m(BALL * [x, 1, 1])
        def eyep(t, x=x):
            q = cm(t['P']) * [x, 1, 1]; X, Y = q[:, 0], q[:, 1]; ix, iy = 3.40, 2.44; r = np.hypot(X - ix, Y - iy); i = inside(np.stack([X, Y], 1), LID); a = np.arctan2(Y - iy, X - ix); c = np.tile(A([.95, .90, .86]), (len(X), 1)); c = mix(c, c * [.93, .70, .66], .6 * sst(1.1, 1.7, np.abs(X - ix))); ir = mix(np.tile(hexc('2f6f9c'), (len(X), 1)), hexc('9fdcf4'), sst(.25, -.6, Y - iy) * .9) * (1 + .16 * np.sin(a * 17) * sst(.35, .6, r))[:, None]
            c = mix(c, hexc('182438'), sst(.84, .78, r)); c = mix(c, ir, sst(.74, .64, r)); c = glow(c, .8 * sst(.74, .64, r) * sst(.34, .44, r)); c = mix(c, A([.03, .03, .05]), sst(.40, .34, r)); c = c * (1 - .50 * sst(.55, .0, i) * sst(2.0, 2.6, Y))[:, None]; return mix(c, A([1, 1, 1.]), sst(.19, .13, np.hypot(X - ix - .30 * x, Y - iy - .28)))
        add('eye' + s, lambda P, at_=at_: ell(P, at_, A([1, 1, 1.]) * RB * sm), at_ - RB * sm * 1.1, at_ + RB * sm * 1.1, 200, wH, eyep, h=.0022, res=2.4, stuff={'*': 'none'})
    # ------------------------------------------------------------ the kettle hat: one sheet of steel, beaten into a bowl with a wide brim that slopes down. It sits a little back on his head
    HO = H(0, .070, -.014); RH = turnm(.02, -.13, .025); hl = lambda P: (P - HO) @ RH / hk
    BOWL = [(-.050, .233), (-.032, .217), (-.006, .193), (.018, .170), (.038, .151), (.056, .1405), (.095, .134), (.130, .1180), (.158, .092), (.178, .058), (.190, .024), (.194, .001)]
    def hr(q): return np.hypot(q[:, 0], (q[:, 2] - .004) / 1.10), np.arctan2(q[:, 0], q[:, 2] / 1.10)
    def hat(P):
        q = hl(P); r, a = hr(q); y = q[:, 1] + .012 * np.cos(2 * a) * sst(.15, .25, r); dent = .0022 * (noise(P, 26) - .5) + .0012 * (noise(P, 60) - .5); d = smax((r - prof(y, BOWL)) * .60, (y - .190) * .9, .012) + dent * 1.5; comb = smax(np.abs(q[:, 0]) - .0065, (np.hypot((y - .05) / .154, (q[:, 2] - .004) / .158) - 1) * .15, .006); d = blend(.022, d, smax(comb, .09 - y, .01))
        d = smax(d, -(d + .0095) - 3. * np.maximum(y - .045, 0), .002); d = smax(d, -.052 - y, .003); d = np.minimum(d, np.hypot(r - .2310, y + .0485) - .0085); return d * hk
    def rivets(P): q = hl(P); r, a = hr(q); y = q[:, 1]; rv = (a / (2 * pi) * 14 % 1 - .5) * 2 * pi / 14 * .142; return (np.sqrt(rv ** 2 + (y - .067) ** 2 + (np.minimum(r - .1385, .05) * 1.25) ** 2) - .0125) * hk * .8
    def hatp(t):
        q = hl(t['P']); r, a = hr(q); y = q[:, 1] + .012 * np.cos(2 * a) * sst(.15, .25, r); k = value(t); inn = (r - prof(y, BOWL)) * .60 < -.0055; c = metal('steel', k0=.03)(t); e, cc, d = cells(t['P'], .034); c = c * (1 + .10 * (cc - .5) * sst(0, .2, e))[:, None]   # hammer marks
        st = sst(.56, .80, noise(t['P'], 15) + .22 * noise(t['P'], 60)); c = mix(c, c * [.78, .66, .58], .55 * st); ln = np.exp(-((y - .046) / .0045) ** 2); c = mix(c, c * [.50, .48, .58], .7 * ln); rv = np.abs((a / (2 * pi) * 14 % 1 - .5) * 2 * pi / 14 * .142); ro = np.hypot(rv, y - .066); c = mix(c, c * [.42, .40, .50], .8 * np.exp(-((ro - .0125) / .0032) ** 2) * (y > .045)); return np.where(inn[:, None], tone(k - .18, 'hide3'), c)
    from surface import cells
    add('hat', hat, HO - .33 * hk, HO + .33 * hk, 1900, wH, hatp, h=.0052, res=1.35, soft=.0035)
    add('rivets', rivets, HO - .19 * hk, HO + .19 * hk, 420, wH, metal('bronze', k0=.10), h=.0040, res=1.1)

def arms(K):
    J, add, Wt, value, dy = K.J, K.add, K.Wt, K.value, K.up
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Sh, El, Wr = [J[k] * m for k in ('shoulder', 'elbow', 'wrist')]; U, F = Limb(Sh, El), Limb(El, Wr); ua, fa = 'UpperArm_' + s, 'Forearm_' + s
        def at(P, U=U, F=F):
            "along the whole arm in metres from the shoulder, and round it"
            t, r, a = U(P); t2, r2, a2 = F(P); far = sst(-.10, .10, t2); return (t * U.L) * (1 - far) + (U.L + t2 * F.L) * far, np.where(far < .5, a, a2), t, r, t2, r2
        def full(l, a): return quilt(a / (2 * pi) * 7 + .25, l / .104)
        def sleeve(P, at=at, U=U, F=F):   # thick, ringed with folds at the elbow, drawn in at a cuff
            l, a, t, r, t2, r2 = at(P); u, _ = full(l, a); pf = .0115 * (u - .4); d = smax((r - prof(t, [(-.30, .052), (-.10, .088), (.15, .104), (.55, .096), (1.0, .084), (1.15, .070)]) - pf - .005 * np.sin(t * 24 + 2 * np.sin(a)) * sst(.55, .9, t)) * .78, np.maximum(-.32 - t, t - 1.10) * U.L, .02)
            e = smax((r2 - prof(t2, [(-.2, .066), (0, .084), (.30, .082), (.70, .066), (.86, .056), (.90, .060), (1.0, .059)]) - pf * sst(.90, .80, t2) - .005 * np.sin(t2 * 26 + 2 * np.sin(a + 1)) * sst(.5, .1, t2)) * .78, np.maximum(-.16 - t2, t2 - .97) * F.L, .010); return blend(.035, d, e) + K.hid(P)
        def sleevep(t, at=at): l, a, u_, r, t2, r2 = at(t['P']); u, seam = full(l, a); k = value(t); c = quilted(k - .01, u, seam, (l + a * .05) * 620); cu = sst(.872, .880, t2); c = dark(mix(c, tone(k - .02, 'hide3'), cu), cu, .5); return mix(c, c * [.84, .74, .70], .5 * sst(.55, .8, noise(t['P'], 12)) + .3 * sst(.3, .8, t2) * (t2 < .87))
        lo, hi = around([U.at(-.32), El, F.at(1.)], .135); add('sleeve' + s, sleeve, lo, hi, 1250, Wt(**{ua: lambda P, U=U, F=F: sst(.14, -.14, F(P)[0]) * sst(-.35, .05, U(P)[0]) + 1e-3, fa: lambda P, F=F: sst(-.14, .14, F(P)[0]), 'Chest': lambda P, U=U: 2. * sst(.06, -.20, U(P)[0])}), sleevep, h=.0060, res=1.05)
        add('wrist' + s, lambda P, F=F: smax(F(P)[1] - prof(F(P)[0], [(.8, .038), (1., .036), (1.2, .040)]), np.maximum(.84 - F(P)[0], F(P)[0] - 1.16) * F.L, .01), *around([F.at(.84), F.at(1.16)], .05), 120, Wt(**{fa: .5, 'Hand_' + s: .5}), lambda t: tone(value(t) - .02, 'weather'), h=.0055)
        K.fist(s, x, F, Wr, 'weather', 860); a_, g_, p_ = K.grips[s][1:]; hs = S['hand']
        def bare(t, Wr=Wr, R_=np.stack([a_, g_, p_], 1), hs=hs):   # a farmer's hands
            q = (t['P'] - Wr) @ R_ / hs; k = .52 + .62 * (value(t) - .46); c = tone(k, 'weather'); gy = np.min([np.abs(q[:, 1] - v) for v in (-.042, -.014, .014, .042)], 0); kn = np.exp(-((q[:, 0] - .092) / .016) ** 2 - (gy / .011) ** 2) * (q[:, 2] < -.02); c = mix(c, c * [1.0, .68, .60], .6 * kn); c = mix(c, c * [.66, .46, .46], .5 * np.exp(-((gy - .014) / .0030) ** 2) * (q[:, 0] > .06) * (q[:, 2] < .03)); return mix(c, c * [.74, .60, .58], .45 * sst(.55, .78, noise(t['P'], 45)))
        K.parts[-1]['paint'] = bare

def legs(K):
    J, add, Wt, value, metal = K.J, K.add, K.Wt, K.value, K.metal
    for s, x in (('L', 1), ('R', -1)):
        m = A([x, 1, 1]); Th, Kn, An = [J[k] * m for k in ('thigh', 'knee', 'ankle')]; T, Q = Limb(Th + A([0, .02, 0]), Kn), Limb(Kn, An); th_, sh_, ft = 'Thigh_' + s, 'Shin_' + s, 'Foot_' + s
        def hose(P, T=T, Q=Q, x=x):   # wool hose gone slack at the knee, three deep folds where they meet the boots
            t, r, a = T(P); fo = .008 * np.sin(t * 15 + 2.4 * np.sin(a + .8 * x) + .5) * sst(.45, .95, t) - .005 * np.cos(a * 2 + 5 * t); d = smax((r - prof(t, [(-.20, .045), (.02, .078), (.25, .110), (.60, .104), (.90, .083), (1.1, .070)]) - fo) * .82, np.maximum(-.22 - t, t - 1.10) * T.L, .02); t, r, a = Q(P); g = (np.abs(np.sin(t * 12.5 + 1.5 * np.sin(a + x * .7) + .6 * np.sin(2 * a))) ** .7 - .5) * (.75 + .35 * np.cos(a - .5 * x)); e = smax((r - prof(t, [(-.15, .068), (0, .081), (.14, .080), (.34, .086), (.46, .078), (.56, .05)]) - .014 * g * sst(.02, .22, t)) * .78, np.maximum(-.18 - t, t - .56) * Q.L, .016); return blend(.035, d, e)
        def hosep(t, T=T): u, r, a = T(t['P']); k = value(t); c = tone(k - .01, 'plum'); se = np.abs(np.abs(a) - pi) * r; return mix(c, c * [.5, .42, .5], .8 * sst(.0035, .0018, se))
        lo, hi = around([T.at(-.2), Kn, Q.at(.56)], .135); add('hose' + s, hose, lo, hi, 1050, Wt(**{'Hips': lambda P, T=T: sst(.22, -.14, T(P)[0]), th_: lambda P, T=T, Q=Q: sst(-.14, .22, T(P)[0]) * sst(.12, -.12, Q(P)[0]), sh_: lambda P, Q=Q: sst(-.12, .12, Q(P)[0])}), hosep, h=.0066, res=.9)
        fo = A([An[0], 0, An[2]]); tu_ = nrm(A([.15 * x, 0, 1.])); su = np.cross(A([0, 1., 0]), tu_) * x
        def fl(P, fo=fo, tu_=tu_, su=su): q = P - fo; return q @ su, q[:, 1], q @ tu_   # outward, up, forward
        yt = lambda a: .335 + .020 * np.cos(a)   # the top of the boot
        def boot(P, Q=Q, fl=fl):
            t, r, a = Q(P); y = P[:, 1]; R = prof(y, [(.02, .066), (.10, .068), (.16, .072), (.25, .092), (.32, .106), (.37, .112)]); cr = .0050 * np.sin(y * 110 + 1.6 * np.sin(a * 2 + 1)) * np.exp(-((y - .135) / .055) ** 2); b = (r - R - cr) * .86; b = smax(b, -(b + .016) - 2. * np.maximum(.24 - y, 0), .005); b = b - .0045 * np.exp(-((y - yt(a) + .012) / .009) ** 2); b = smax(b, np.maximum(y - yt(a), .03 - y), .006)
            u, v, z = fl(P); w = prof(z, [(-.085, .040), (-.02, .050), (.08, .060), (.165, .061), (.225, .052), (.250, .034)]); hg = prof(z, [(-.09, .10), (0, .135), (.07, .108), (.15, .080), (.22, .062), (.25, .04)]); X = np.stack([(u + .004) / w, np.maximum(v - .020, -.03) / hg, (z - .078) / .172], 1); f = (np.sum(np.abs(X) ** 2.7, 1) ** (1 / 2.7) - 1) * .050 - .0035 * np.sin(z * 90 + 1) * np.exp(-((z - .115) / .030) ** 2) * (v > .04)
            d = blend(.028, b, f); sole = smax(f - .0090, np.maximum(v - .024, -v), .004); sole = smax(sole, -np.maximum(np.abs(z - .010) - .022, v - .010), .004); return smax(np.minimum(d, sole), -v, .003)
        ST = (.175, .228, .281)   # three straps across the front, each with its buckle on the outer side
        def straps(P, Q=Q, x=x):
            t, r, a = Q(P); y = P[:, 1]; a = a * x; R = prof(y, [(.10, .068), (.16, .072), (.25, .092), (.32, .106)]); d = np.full(len(P), 9.)
            for h_ in ST: yy = h_ + .010 * np.sin(a * 1.2); d = np.minimum(d, smax(smax(np.abs((r - R - .0075) * .9) - .0062, np.abs(y - yy) - .0125, .003), (np.abs(a - .30) - 1.25) * .08, .003)); b = Q.a + Q.y * ((Kn[1] - h_ - .004)) ; an = .70 * x; n = A([np.sin(an), 0, np.cos(an)]); c = A([b[0], h_ + .008, b[2]]) + n * (prof(A([h_]), [(.10, .068), (.16, .072), (.25, .092), (.32, .106)])[0] + .0165); d = np.minimum(d, ring(P, c, n, .0165, .0048, 1.1))
            return d
        def bootp(t, Q=Q, fl=fl):
            u, r, a = Q(t['P']); o, v, z = fl(t['P']); y = t['P'][:, 1]; k = value(t) + .01; c = tone(k, 'hide3'); inn = (y > .24) * (r < prof(y, [(.25, .092), (.32, .106), (.37, .112)]) - .006); c = mix(c, c * [.74, .66, .66], .55 * sst(.16, .02, y + .05 * (noise(t['P'], 20) - .5))); e = yt(a) - y; c = mix(c, tone(k + .09, 'hide3'), sst(.027, .024, e) * 1.); c = mix(c, c * [.5, .42, .44], np.exp(-((e - .028) / .004) ** 2)); ty = np.abs(v - .066 + .16 * np.abs(z - .06)); c = mix(c, c * [.5, .40, .42], .8 * sst(.0030, .0016, ty) * (z > .06)); c = mix(c, tone(k - .24, 'hide3'), sst(.0265, .0235, v)); return np.where(inn[:, None], tone(k - .2, 'sack'), c)
        wB = Wt(**{sh_: lambda P: sst(.085, .165, P[:, 1]), ft: lambda P: sst(.165, .085, P[:, 1])}); lo, hi = around([Q.at(.2), fo - tu_ * .09, fo + tu_ * .25], .12); lo[1] = -.02; hi[1] = .375; add('boot' + s, boot, lo, hi, 1250, wB, bootp, h=.0056)
        lo, hi = around([Q.at(.35), Q.at(1.)], .145); lo[1], hi[1] = .14, .32; add('straps' + s, straps, lo, hi, 620, wB, lambda t, x=x, Q=Q: mix(tone(value(t) - .08, 'hide3'), metal('bronze', k0=.0)(t), sst(.0140, .0155, Q(t['P'])[1] - prof(t['P'][:, 1], [(.10, .068), (.16, .072), (.25, .092), (.32, .106)])) * (np.abs(Q(t['P'])[2] * x - .70) < .32)), h=.0042, res=1.1)

def flail(K):
    "+Y runs up the pole, along the chain and down the beater, as if it were swung straight out. The right hand holds the pole at 0"
    add, value, metal, Wt = K.add, K.value, K.metal, K.Wt; iron = metal('steel', k0=-.12); BOT = -.600
    def pole(P):
        y = P[:, 1]; bx, bz = .005 * np.sin(y * 4 + 1), .004 * np.sin(y * 5.3); a = np.arctan2(P[:, 0] - bx, P[:, 2] - bz); r = np.hypot(P[:, 0] - bx, P[:, 2] - bz); wr = sst(-.150, -.140, y) * sst(.150, .140, y); d = smax(r - prof(y, [(BOT, .0200), (-.2, .0215), (.3, .0210), (.60, .0225)]) * (1 + (poly(a, 8, .6) - 1) * (1 - wr)) - wr * (.0035 + .0018 * np.sin(y * 300 + a)), np.maximum(y - .70, BOT - y), .005)
        sock = smax(r - prof(y, [(.560, .0262), (.58, .0285), (.68, .0275), (.705, .0235)]) - .003 * (np.exp(-((y - .572) / .007) ** 2) + np.exp(-((y - .690) / .007) ** 2)), np.maximum(.560 - y, y - .707), .004); lang = smax(smax(np.abs(P[:, 0]) - .0095, np.abs(np.abs(P[:, 2]) - .0225) - .0045, .002), np.maximum(.40 - y, y - .57), .003); riv = np.min([ell(np.stack([P[:, 0], y, np.abs(P[:, 2])], 1), (0, yy, .0275), (.0055, .0055, .0035)) for yy in (.43, .50, .63)], 0)
        fer = smax(r - prof(y, [(BOT - .018, .016), (BOT, .0245), (BOT + .07, .0245)]), np.maximum(BOT - .018 - y, y - BOT - .07), .004); return np.min([d, sock, lang, riv, fer, ring(P, (0, TOP - .008, 0), (1., 0, 0), .0175, .0075)], 0)
    def polep(t):
        y, P = t['P'][:, 1], t['P']; k = value(t) + .04; c = tone(k, 'wood'); c = mix(c, c * [.66, .56, .56], .5 * sst(.55, .8, noise(P * [1, .3, 1], 16))); wr = sst(-.149, -.145, y) * sst(.149, .145, y); c = dark(mix(c, tone(k - .02 + .10 * np.sin(y * 300 + np.arctan2(P[:, 0], P[:, 2])), 'hide3'), wr), wr, .5); lang = (y > .398) * (np.abs(P[:, 0]) < .0100) * (np.abs(P[:, 2]) > .0222); return mix(c, iron(t), np.maximum.reduce([(y > .557) * 1., (y < BOT + .071) * 1., lang * 1.]))
    add('pole', pole, (-.04, BOT - .03, -.04), (.04, TOP + .03, .04), 1000, Wt(Weapon=1), polep, h=(.0040, .0068, .0040), group=1, res=1.15)
    def links(P):
        d = np.full(len(P), 9.); n = 4; l = (BEAT - TOP + .018) / n
        for i in range(n): c = A([0, TOP + l * (i + .5) - .008, 0]); q = P - c; q[:, 1] -= np.clip(q[:, 1], -.0095, .0095); d = np.minimum(d, ring(q, (0, 0, 0), ((0, 0, 1.), (1., 0, 0))[i % 2], .0150, .0066))
        return d
    add('links', links, (-.035, TOP - .03, -.035), (.035, BEAT + .03, .035), 720, Wt(Chain=1), metal('steel', k0=-.04), h=.0036, group=1, res=1.1)
    b0, b1 = BEAT + .022, BEAT + .490; ROW = [b0 + .065 + .088 * i for i in range(5)]; SP = [(y, i * pi / 4 + j * pi / 2) for i, y in enumerate(ROW) for j in range(4)]
    def beater(P):   # an oak club, eight-sided, thicker toward its end. Iron rods lie along it, and five sleeves hold them and the spikes
        y = P[:, 1]; a = np.arctan2(P[:, 0], P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); R = prof(y, [(b0, .0320), (b0 + .03, .0385), (b1 - .05, .0475), (b1, .0420)]); d = smax(r - R * poly(a, 8, .8), np.maximum(y - b1, b0 - y), .008); d = np.minimum(d, smax(np.hypot(r - R, ((a / (2 * pi) * 4 + .125) % 1 - .5) * 2 * pi / 4 * r) - .0062, np.maximum(y - b1 + .01, b0 + .01 - y), .004))
        for yy in ROW: d = np.minimum(d, smax(np.abs(r - R * poly(a, 8, .5) - .0042) - .0060, np.abs(y - yy) - .0135, .003))
        capn = smax(r - prof(y, [(b1 - .028, .0490), (b1, .0460), (b1 + .020, .0230), (b1 + .105, .0015)]) , np.maximum(b1 - .028 - y, y - b1 - .105), .003); neck = smax(r - prof(y, [(b0 - .016, .016), (b0, .034), (b0 + .022, .0400)]), np.maximum(b0 - .016 - y, y - b0 - .022), .003); d = np.minimum(np.minimum(d, capn), np.minimum(neck, ring(P, (0, BEAT + .002, 0), ((0, 0, 1.)), .0155, .0070)))
        for yy, an in SP: n = A([np.sin(an), 0, np.cos(an)]); R_ = prof(A([yy]), [(b0, .032), (b1, .0475)])[0]; d = np.minimum(d, cap(P, A([0, yy, 0]) + n * (R_ - .002), A([0, yy, 0]) + n * (R_ + .066), .0115, .0012))
        return d
    def beatp(t):
        P = t['P']; y = P[:, 1]; a = np.arctan2(P[:, 0], P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); R = prof(y, [(b0, .0320), (b0 + .03, .0385), (b1 - .05, .0475), (b1, .0420)]) * poly(a, 8, .8); k = value(t) + .05; c = tone(k - .02, 'wood') * [1., .94, .90]; rod = np.abs(((a / (2 * pi) * 4 + .125) % 1 - .5) * 2 * pi / 4 * r) < .0066; sl_ = np.min([np.abs(y - yy) for yy in ROW], 0) < .0138; i = np.maximum.reduce([rod * (r > R + .0005), sl_, y > b1 - .029, y < b0 + .0225, r > R + .0085]) * 1.; c = mix(c, c * [.40, .32, .36], .8 * np.exp(-((np.min([np.abs(y - yy) for yy in ROW], 0) - .0165) / .0035) ** 2)); o = mix(c, iron(t), i); return mix(o, metal('steel', k0=.16)(t), sst(.066, .105, r) + sst(b1 + .05, b1 + .10, y))   # bright at the points
    add('beater', beater, (-.125, b0 - .05, -.125), (.125, b1 + .12, .125), 2300, Wt(Flail=1), beatp, h=(.0040, .0046, .0040), group=1, res=1.3)

def shield(K):
    "its own space: +X to his left as he looks over it, +Y up, +Z toward the enemy"
    add, value, metal, Wt = K.add, K.value, K.metal, K.Wt; HT = .630
    W = [(-HT, .205), (-.45, .228), (0, .270), (.35, .298), (.52, .302), (HT, .292)]; loc = lambda P: P - SHIELD
    def out(q):   # how far outside its edge; the top is a flat arch and the corners are round
        X = np.abs(q[:, 0]); return smax(smax((X - prof(q[:, 1], W)) * .995, q[:, 1] - HT + .32 * X ** 2, .13), -HT + .25 * X ** 2 - q[:, 1], .11)
    def rw(y): return .050 + .020 * sst(-.5, .6, y)
    def front(q): X = np.abs(q[:, 0]); w = rw(q[:, 1]); return -.62 * X ** 2 - .05 * (q[:, 1] / HT) ** 2 + (.056 + .010 * sst(.40, .62, np.abs(q[:, 1]))) * sst(w + .020, w - .014, X)   # bent round him, and the ridge
    SX, SY, CX, CY = .470, .150, .235, -.300
    def signs(q): u, v = q[:, 0] / SX + .5, (q[:, 1] - SY) / SX + .5; a, b = q[:, 0] / CX + .5, (q[:, 1] - CY) / CX + .5; return SWAN(u, v) * SX, QUILL(u, v) * SX, BEAK(u, v) * SX, CUP(a, b) * CX
    BW = .066   # the red border
    def board(P):
        q = loc(P); o = out(q); z = front(q); sw, qu, bk, cp = signs(q); z = z + .0050 * sst(.003, -.006, np.minimum(sw, cp)) - .0018 * sst(.002, -.002, qu) * (sw < 0) + .0030 * np.exp(-((o + BW) / .0045) ** 2); d = np.abs(q[:, 2] - z + .0085) * .74 - .0085; return smax(d, o + .004, .004)
    def rim(P): q = loc(P); o = out(q); z = front(q) - .0085; e = A([.002, 0, 0]); st = np.minimum(.95 / np.sqrt(1 + ((front(q + e) - front(q - e)) / .004) ** 2), .74); return np.maximum(np.abs(o + .004) * .8, np.abs(q[:, 2] - z) * st) * .6 + np.hypot(np.maximum(np.abs(o + .004) - .008, 0), np.maximum(np.abs(q[:, 2] - z) - .008, 0) * st) * .6 - .0085   # as thick on the sides of the ridge as on the flat
    def boardp(t):
        q = loc(t['P']); x, y = q[:, 0], q[:, 1]; X = np.abs(x); o = out(q); k = value(t); k = .10 + .80 * k + .10 * (y / HT) * .6; sw, qu, bk, cp = signs(q); back = t['N'][:, 2] < -.05
        # the blue field, with a net of silver lines that fades out round the swan
        hx, hy = x / .036, y / .0415; r0 = np.round(hy); best = np.full(len(x), 9.); sec_ = best.copy()
        for dr_ in (-1, 0, 1):
            j = r0 + dr_
            for di in (-1, 0, 1): c_ = np.round(hx - .5 * (j % 2)) + di + .5 * (j % 2); d = np.hypot((hx - c_) * .036, (hy - j) * .0415); lo = d < best; sec_ = np.where(lo, best, np.minimum(sec_, d)); best = np.where(lo, d, best)
        net = sst(.0052, .0030, sec_ - best) * sst(.008, .030, np.minimum(sw, cp)); c = tone(k + .02, 'azure'); c = mix(c, tone(k + .16, 'white') * [.82, .92, 1.0], .50 * net); halo = np.exp(-(np.maximum(np.minimum(sw, cp), 0) / .010) ** 2); c = mix(c, c * [.34, .36, .50], .75 * halo)
        bd = sst(-BW - .002, -BW + .002, o); red = tone(k + .02, 'red') * [.92, .86, .90]; c = mix(c, red, bd); v = (o + BW * .5 + .002) / (BW * .80) + .5; side = X > prof(y, W) - BW * 1.6; side = np.abs((X - prof(y, W)) - o) < np.abs(np.maximum(y - HT, -HT - y) - o); u = np.where(side, y / .152 + .25, x / .152); sc = SCROLL(u, v) * .060; g = sst(.0008, -.0012, sc) * bd
        for sy, sx_ in ((HT - .040, .238), (-HT + .038, .158)): g0 = np.hypot(X - sx_, y - sy); c = mix(c, red, sst(.036, .033, g0) * bd); g = np.where(g0 < .036, np.maximum(sst(.0035, .0020, np.abs(g0 - .026)), sst(.013, .0115, g0)) * bd, g)   # a boss at each corner, where the scrolls meet
        gold = tone(k + .14, 'gold'); c = mix(c, c * [.50, .34, .44], .55 * sst(.006, .0, sc) * bd); c = mix(c, gold, g); c = dark(mix(c, tone(k + .18, 'gold'), sst(.0052, .0040, np.abs(o + BW))), sst(.0052, .0040, np.abs(o + BW)), .4)
        w = sst(.0010, -.0010, sw); wh = tone(k + .24, 'white'); c = mix(c, wh, w); c = mix(c, tone(k - .02, 'white') * [.80, .88, 1.02], .85 * w * sst(.0014, -.0006, qu)); nk = np.sqrt(np.min([(x - (p[0] - .5) * SX) ** 2 + (y - SY - (p[1] - .5) * SX) ** 2 for p in NK], 0)); c = mix(c, tone(k + .05, 'white') * [.80, .86, 1.], .75 * w * np.exp(-((nk - .0225) / .0035) ** 2) * (y < SY + .075)); c = mix(c, tone(k + .04, 'ember') * [1., .86, .7], sst(.0010, -.0010, bk)); e = np.hypot(x - (.468 - .5) * SX, y - SY - (.866 - .5) * SX); c = mix(c, A([.06, .05, .12]), sst(.0046, .0034, e))
        cu = sst(.0010, -.0010, cp); gl = metal('gold', k0=.06)(t) if not NOW['skin'].feel else tone(k, 'gold'); c = mix(c, gl, cu); c = mix(c, gl * [.56, .36, .40], .7 * cu * np.exp(-((y - CY - .078) / .004) ** 2)); c = glow(c, .85 * np.maximum(w * (1 - sst(.0014, -.0006, qu)) * .55, cu) * ~back)
        # wear: cuts across the paint down to the wood, and chips along the ridge
        for a, b in (((-.20, .33), (-.085, .215)), ((.10, -.10), (.205, -.17)), ((-.17, -.28), (-.10, -.33)), ((.13, .42), (.21, .36))): a, b = A(a), A(b); p = np.stack([x, y], 1); tt = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(p - a - tt[:, None] * (b - a), axis=1) / (.0040 * np.sin(pi * np.clip(tt, .04, .96)) + .0006); c = mix(c, tone(k + .10, 'wood'), sst(1.1, .8, d)); c = mix(c, c * [.45, .38, .45], .6 * np.exp(-((d - 1.5) / .4) ** 2))
        ch = sst(.60, .68, noise(t['P'], 42) * .6 + noise(t['P'], 120) * .4) * np.exp(-((X - rw(y) + .010) / .009) ** 2); c = mix(c, tone(k + .06, 'wood'), .85 * ch); pl = np.abs((x / .085 + .5) % 1 - .5) * .085; kb = k - .10; hog = tone(kb, 'hide3') * [1., .95, .92]; hog = mix(hog, hog * [.5, .42, .45], .7 * sst(.0035, .0018, pl)); return np.where(back[:, None], hog, c)
    from swan_arms import NECK as NK; NK = NK[::4]
    wS = Wt(Shield=1); lo, hi = SHIELD - [.35, HT + .03, .16], SHIELD + [.35, HT + .03, .10]; paints = dict(red='leather', white='leather', gold='gold', wood='wood', ember='leather')
    add('board', board, lo, hi, 2300, wS, boardp, h=(.0055, .0060, .0048), group=1, res=1.12, stuff=paints, soft=.004)
    add('rim', rim, lo, hi, 1150, wS, lambda t: (lambda q, c: mix(c, c * [.45, .42, .5], .8 * np.exp(-((np.abs(((q[:, 1] + .03) / .135) % 1 - .5) * .135 - .0085) / .0025) ** 2)))(loc(t['P']), metal('steel', k0=.04)(t)), h=(.0055, .0060, .0052), group=1, res=.9)
    def grip(P):   # behind: a wooden bar across the hollow of the ridge, and two straps for the forearm
        q = loc(P); X = np.abs(q[:, 0]); d = smax(cap(q, (0, -.105, GZ), (0, .105, GZ), .0170), np.abs(q[:, 1]) - .10, .01)
        for yy in (-.10, .10): d = np.minimum(d, rbox(q, (0, yy, GZ + .002), (.082, .013, .008), .004)); d = np.minimum(d, rbox(np.stack([X, q[:, 1], q[:, 2]], 1), (.080, yy, -.0330), (.009, .015, .016), .004))
        return d
    add('grip', grip, SHIELD + [-.11, -.14, GZ - .05], SHIELD + [.11, .14, .03], 420, wS, lambda t: mix(tone(value(t), 'hide3'), tone(value(t) + .05, 'wood'), (np.abs(loc(t['P'])[:, 0]) < .020) * (np.abs(loc(t['P'])[:, 1]) < .086)), h=.0048, group=1)
GZ = -.035   # how far behind the shield's middle the bar for his hand is

if __name__ == '__main__': finish('Swan', build, sys.argv[1], *((3072, 2048) if 'final' in sys.argv else (1280, 1024)))
