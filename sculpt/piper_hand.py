"""The fairies' hand with MacCrimmon's sword, by itself, for when it flies at somebody.  python piper_hand.py out.pkl
The same pieces as on him, see piper.py. The blade points along +Y."""
from common import *
import piper, piper_moves as M
def build():
    K = piper.build(); K.parts = [p for p in K.parts if p['group'] == 1]; K.bones = [('Root', None, A([0, 0, 0.]))]
    for p in K.parts: p.update(group=0, w=lambda P: np.ones((len(P), 1)))
    K.parts[:] = K.parts; return K
if __name__ == '__main__': finish('PiperHand', build, sys.argv[1], 1024, 512, moves=None)
