"""What the Golem bowls at people when he is made of fruit: the biggest pumpkin of the year, pulled up with its stalk, a leaf and some of the vine. As large as his boulder, see golem_boulder.py, and as round as a pumpkin can be that has to roll."""
from golem_vertumnus import *
import golem
SIZE = (1024, 512)
def build():
    K = kit(dict(golem.S, tris=1.), lambda J, HC: []); K.skip = (); K.kept = set(); W = K.Wt(Root=1); N = 13
    def at(P): x, y, z = P.T; ro = np.hypot(x, z); return x, y, z, ro, np.arctan2(x, z) + .10 * np.sin(y * 5)
    def rind(P): x, y, z, ro, ph = at(P); r = np.sqrt(ro * ro + (y / .90) ** 2); g = groove(ph, N) * sst(.04, .22, ro); return (r - .492 - .010 * (noise(P, 4) - .5) + .034 * g + .060 * np.exp(-(ro / .12) ** 2)) * .85
    def rindp(t):
        P = t['P']; x, y, z, ro, ph = at(P); k = .47 + 1.02 * (K.value(t) - .47); g = groove(ph, N); c = tone(k + .03 + .05 * np.sin(ph * 41 + 4 * noise(P, 9)), 'pumpkin'); c = mix(c, tone(k - .16, 'pumpkin'), sst(.45, .95, g) * .8); c = mix(c, tone(k + .04, 'fruit gold'), .75 * sst(.46, .66, noise(P + 2, 3.2)) * (1 - g)); c = mix(c, tone(k, 'melon'), .85 * np.maximum(sst(.20, .07, ro), sst(.9, .6, g) * 0) * (y > 0))
        c = mix(c, tone(k - .25, 'husk'), .8 * sst(.64, .70, noise(P, 30)) * sst(.45, .6, noise(P + 6, 5))); return mix(c, tone(k - .1, 'twig'), .8 * sst(-.30, -.46, y + .10 * (noise(P, 12) - .5)) * sst(.35, .6, noise(P + 1, 16)))   # earth, where it lay
    K.add('pumpkin', rind, (-.56, -.52, -.56), (.56, .50, .56), 1500, W, rindp, h=.009)
    S = curve([(0, .36, 0), (.01, .44, .0), (.05, .50, .02), (.10, .52, .03)], 14); V = curve([(.01, .42, .0), (-.08, .46, .07), (-.19, .44, .12), (-.27, .385, .10), (-.33, .34, .16), (-.38, .25, .20), (-.36, .20, .28)], 34)
    def stem(P): T, O, D = along(P, S); d = np.sqrt((O * O).sum(1)) - prof(T, [(0, .075), (.3, .046), (.8, .040), (1, .046)]) * (1 + .14 * np.cos(np.arctan2(O[:, 0], O[:, 2]) * 5)); T, O, D = along(P, V); return np.minimum(d, np.sqrt((O * O).sum(1)) - prof(T, [(0, .020), (1, .009)])) * .85
    lo, hi = around(np.concatenate([S, V]), .085); K.add('stalk', stem, lo, hi, 420, W, lambda t: tone(K.value(t) + .04 + .10 * np.sin(np.arctan2(t['P'][:, 0], t['P'][:, 2]) * 15), 'husk'), h=.008)
    o = A([-.20, .455, -.10]); n = nrm(A([-.35, 1., -.25])); u = nrm(A([-.8, -.2, -.5])); u = nrm(u - n * (u @ n)); s = np.cross(n, u)
    def leaf(P):
        q = P - o; a, b, h = q @ u, q @ s, q @ n; r = np.hypot(a, b); th = np.arctan2(b, a); R = .155 * (1 + .18 * np.cos(th * 5) - .5 * np.exp(-((np.abs(th) - pi) / .30) ** 2)) + .006 * np.cos(th * 31); return smax(np.abs(h + .9 * r * r - .014 * np.cos(th * 5) * r / .15) - .010, r - R, .008) * .8
    def leafp(t): q = t['P'] - o; a, b = q @ u, q @ s; th = np.arctan2(b, a); v = np.abs(((th / (2 * pi) * 5) + .5) % 1 - .5) * np.hypot(a, b); k = K.value(t) + .04; return mix(tone(k, 'fruit green'), tone(k + .18, 'fruit green'), sst(.0035, .0015, v))
    K.add('leaf', leaf, o - .20, o + .20, 260, W, leafp, h=.009); return K
