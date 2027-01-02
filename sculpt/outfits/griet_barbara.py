"""Griet dressed up as Saint Barbara for the feast of the fourth of December, when gunners and miners carry their patron through the streets. Painters know Barbara by the tower her father shut her up in, with three windows,
here as a crown; by a peacock's feather; by a cannon at her feet; and by the lightning that struck her father down, which is why everybody who works with powder prays to her."""
from outfit import *
RAMPS['peacock'] = ['04181c', '0a3a3c', '10685a', '1c9a72', '5cc884', 'a8e8a0', 'eefcd8']; RAMPS['gown'] = ['24061c', '560a26', '941430', 'c42a38', 'e2544a', 'f59478', 'ffd8be']; RAMPS['azurite'] = ['0a0d38', '14206c', '1c40a4', '2e66c8', '5c98e0', 'a0c8f2', 'e0f0ff']; RAMPS['halo'] = ['2c1410', '6a3a16', 'a86c1e', 'd8a030', 'f4c95a', 'fdeaa4', 'fffbe0']
MATERIAL.update(peacock='feather', gown='damask', azurite='damask', halo='gold')

def build():
    K = dress('griet', ['cap', 'match', 'bag']); J, HC, H, hk, add, Wt, value, dy = K.J, K.HC, K.H, K.hk, K.add, K.Wt, K.value, K.up; cm, sm = K.FC.cm, K.sm; gold = K.metal('halo', k0=.03)
    sk = inner(K, 'skirt', 'sk')
    dye(K, ['skirt'], woad='gown', ochre='halo', white='halo'); dye(K, ['bodice'], woad='gown'); dye(K, ['sleeve*', 'roll*'], woad='cream'); dye(K, ['plate'], steel='halo', rust='halo'); dye(K, ['sash', 'sashend'], ochre='azurite', white='halo'); dye(K, ['cuffL', 'platesL'], steel='halo'); dye(K, ['breech*'], buff='cream'); dye(K, ['boottop*'], buff='azurite')
    # ------------------------------------------------------------ lightning round the hem, and stars above it
    def bolts(t, c):
        th, r, y, v, b, hem, a = sk(t['P']); e = y - hem; out = (t['N'][:, 0] * np.sin(th) + t['N'][:, 2] * np.cos(th)) > 0; n = 11; u = ((th * n / (2 * pi)) % 1 - .5) * 2 * pi / n * r; s = np.clip((e - .085) / .20, 0, 1); zig = .030 * (np.abs(((s * 1.5 + .25) % 1) - .5) * 4 - 1); w = .019 * (.25 + s) * (1 - b)
        on = sst(.0025, -.0010, np.abs(u - zig) - w) * sst(.083, .088, e) * sst(.290, .282, e) * out; k = value(t); c = dark(mix(c, tone(k + .10, 'halo'), on), on, .45)
        u2 = (((th * n / (2 * pi)) + .5) % 1 - .5) * 2 * pi / n * r; q = np.hypot(u2, e - .36); st = .017 * (.55 + .45 * np.cos(np.arctan2(u2, e - .36) * 6)); o2 = sst(.002, -.001, q - st) * out * (b < .4); return mix(c, tone(k + .10, 'halo'), o2)
    over(K, ['skirt'], bolts)
    # ------------------------------------------------------------ the tower, a crown of masonry with three windows and a battlement
    RC = turnm(0, -.06, -.04); C0 = A([0, 4.6, -3.8]); WI = (0., .46, -.46); n_ = 13
    def cp(P): q = (cm(P) - C0) @ RC; x, y, z = q.T; a = np.arctan2(x / 9.2, z / 10.9); r = np.hypot(x / 9.2, z / 10.9); return q, a, r, y
    def wall(y): return prof(y, [(.3, 1.02), (1.6, .985), (5.5, .965), (7.0, 1.03), (10, 1.05)])
    def crown(P):
        q, a, r, y = cp(P); k = 9.9; R = wall(y) + .030 * np.exp(-((y - .9) / .5) ** 4) + .030 * np.exp(-((y - 6.9) / .38) ** 4); d = np.abs(r - R) * k - .48
        m = np.abs(((a * n_ / (2 * pi)) % 1) - .5) * 2 * pi / n_ * k; top = np.where(m < 1.45, 9.5, 7.9); d = smax(d, np.maximum(y - top, .3 - y), .14); d = smax(d, -(np.maximum(.55 - np.abs(m - 1.45) - .6, 7.9 - y)), .1)
        for w in WI:   # the windows, round above
            u = ((a - w + pi) % (2 * pi) - pi) * k; v = y - 3.9; hole = np.maximum(np.where(v > 0, np.hypot(u, v), np.abs(u)) - .92, -v - 1.75); d = smax(d, -np.maximum(hole, .02 - (r - R + .012) * k), .10); d = np.minimum(d, np.maximum(np.abs(hole - .18) - .16, np.abs(r - R) * k - .70))
        for w in (1.02, -1.02, 2.2, -2.2):   # four turrets that stand out from it
            c = A([np.sin(w) * 9.5, 0, np.cos(w) * 11.2]); ro = np.hypot(q[:, 0] - c[0], q[:, 2] - c[2]); d = np.minimum(d, smax(ro - prof(y, [(.6, 1.0), (1.8, 1.55), (7.2, 1.5), (8.0, 1.95), (10.2, 2.0)]), np.maximum(y - 9.9 + .9 * (np.cos(np.arctan2(q[:, 0] - c[0], q[:, 2] - c[2]) * 4) < 0) * (ro > .8) + .9 * (ro < 1.2), .6 - y), .12))
        return d * sm * .85
    def crownp(t):
        q, a, r, y = cp(t['P']); k = value(t); c = gold(t); row = np.floor((y - 1.5) / 1.15); jo = np.minimum(np.abs(((y - 1.5) / 1.15) % 1 - .5) * -1.15 + .575, np.abs((a * 9.9 / 2.5 + .5 * (row % 2)) % 1 - .5) * -2.5 + 1.25); c = mix(c, c * [.50, .40, .40], .75 * sst(.11, .04, jo) * (y > 1.6) * (y < 6.3)); R = wall(y)
        for w in WI: u = ((a - w + pi) % (2 * pi) - pi) * 9.9; v = y - 3.9; hole = np.maximum(np.where(v > 0, np.hypot(u, v), np.abs(u)) - .92, -v - 1.75); c = mix(c, tone(k - .16, 'azurite'), (hole < .0) * (q[:, 2] > 0) * 1.)
        return mix(c, tone(k - .20, 'halo'), (r < R - .03) * .7)
    add('crown', crown, H(-.16, -.01, -.19), H(.16, .26, .15), 2300, Wt(Head=1), crownp, h=.0040, res=1.5)
    # ------------------------------------------------------------ the peacock's feather behind it
    f = K.FC.m; pts = [f(A([-4.6, 8.5, -12.2])), f(A([-6.2, 14.5, -15.5])), f(A([-7.4, 20.5, -19.5])), f(A([-7.6, 25.5, -25.]))]; feather(K, 'peacock', pts, .056, 'peacock', Wt(Head=1), tris=620, tip='peacock', lean=.1, barbs=22.)
    c0, c1 = curve(pts, 26)[22], curve(pts, 26)[25]; out = nrm(c1 - c0); up = nrm(np.cross(out, A([1., 0, 0]))); sd = np.cross(up, out); eye = curve(pts, 26)[21]
    def eyes(t, c): o = t['P'] - eye; d = np.hypot(o @ sd / .038, o @ out / .050); k = value(t) + .1; c = mix(c, tone(k + .10, 'halo'), sst(1.02, .94, d)); c = mix(c, tone(k + .05, 'azurite'), sst(.68, .60, d)); return mix(c, tone(k - .30, 'azurite'), sst(.34, .28, d))
    over(K, ['peacock'], eyes); return K
