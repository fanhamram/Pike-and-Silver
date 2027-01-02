"""The turret to go with the Jack of the Clock, painted in the same colors: a red leg, a blue one and a striped one. The funnel is a bell turned upside down."""
from kalthoff_jack import *
import kalthoff_turret as T
SIZE = (1536, 1024)
def build():
    K = T.build(); K.skip = (); K.kept = set(); K.S = dict(tris=.74)
    for n, a, b in (('leg0', 'jack red', 'jack cream'), ('leg1', 'jack blue', 'jack cream')): dye(K, [n], wood=a, madder=b)
    p = pick(K, ['leg2'])[0]; L = T.leg(2)
    def striped(t, old=p['paint']): u, r, a = L(t['P'] + A([0, T.LOW, 0])); was = RAMPS['wood'], RAMPS['madder']; RAMPS['wood'], RAMPS['madder'] = RAMPS['jack cream'], RAMPS['jack blue']; c = old(t); RAMPS['wood'] = RAMPS['jack red']; d = old(t); RAMPS['wood'], RAMPS['madder'] = was; return mix(c, d, sst(-.12, .12, np.sin(u * L.L * 62 + a)))
    p['paint'] = striped; p['stuff'] = {**p['stuff'], 'wood': 'enamel', 'madder': 'enamel'}
    dye(K, ['hub'], wood='jack blue'); dye(K, ['barrel', 'drum'], steel='jack blue'); dye(K, ['funnel'], gold='bell'); dye(K, ['bob'], sack=('jack cream', 'linen')); return K
