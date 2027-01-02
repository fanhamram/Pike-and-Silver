"""The turret to go with the court gunmaker: ivory legs with mulberry bands, as the hafts on his back, and a plume on the funnel. The grease is the same."""
from kalthoff_court import *
import kalthoff_turret as T
SIZE = (1536, 1024)
def build():
    K = T.build(); K.skip = (); K.kept = set(); K.S = dict(tris=.74); dye(K, ['leg?', 'hub'], wood=('ivory', 'wood'), madder=('mulberry', 'linen')); dye(K, ['bob'], sack=('mulberry', 'silk'))
    dy = T.LOW; f = A([.060, 1.055 - dy, -.175]); feather(K, 'plume', [f, f + [.045, .075, -.030], f + [.060, .135, -.095], f + [.040, .140, -.165], f + [.015, .100, -.205]], .050, 'ivory', K.Wt(Gun=1), 420, droop=.02); dye(K, ['plume'], ivory=('ivory', 'feather')); return K
