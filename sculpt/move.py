"""Gives a finished model new animations and leaves its shape and paint alone, so a change to a _moves.py file takes seconds, not a new sculpt.
python move.py ../models/kratt.glb [more.glb]   (heroes only)"""
import sys, json, struct, importlib
from rig import *

def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def skeleton(g, hand):
    "the bones, and where each hand holds, worked out again from the file. hand: how big the hero's hands are, or one for each where they differ (grip in S)"
    N = g['nodes']; up = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; name = lambda i: N[i]['name'].replace('_', '.'); B, at = [], {}
    def place(i): at[i] = A(N[i]['translation'], float) + (place(up[i]) if i in up else 0); return at[i]
    for i in g['skins'][0]['joints']: p = up.get(i); B.append((name(i), None if p is None else name(p), place(i)))
    B = [(n, u, p + o) for (n, u, p), o in zip(B, beside([b[0] for b in B]))]; J = {n: p for n, _, p in B}; G = {}
    for s, x in (('L', 1), ('R', -1)): W = J['Hand.' + s]; a = nrm(W - J['Forearm.' + s]); u = A([0, .15, 1.]); q = nrm(u - a * (a @ u)); G[s] = (W + a * .088 * (hand[s] if isinstance(hand, dict) else hand), a, q, np.cross(a, q) * x)
    return dict(bones=B, grips=G)
def again(path):
    g, old = read(path); hero = g['meshes'][0]['name'].lower(); rig = Rig(skeleton(g, (lambda S: S.get('grip', S['hand']))(importlib.import_module(hero).S))); gone = {s[k] for a in g['animations'] for s in a['samplers'] for k in ('input', 'output')}
    buf, views, acc, new = bytearray(), [], [], {}
    def lay(data, **more):
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(data), **more)); buf.extend(data); return len(views) - 1
    def view(i): v = g['bufferViews'][i]; return lay(old[v['byteOffset']:v['byteOffset'] + v['byteLength']], **{k: v[k] for k in ('target',) if k in v})
    for i, a in enumerate(g['accessors']):
        if i not in gone: new[i] = len(acc); acc.append(dict(a, bufferView=view(a['bufferView'])))
    def put(a, ct, ty, mm=False):
        acc.append(dict(bufferView=lay(a.tobytes()), componentType=ct, count=len(a), type=ty, **(dict(min=np.atleast_1d(a.min(0)).tolist(), max=np.atleast_1d(a.max(0)).tolist()) if mm else {}))); return len(acc) - 1
    for m in g['meshes']:
        for p in m['primitives']: p['attributes'] = {k: new[v] for k, v in p['attributes'].items()}; p['indices'] = new[p['indices']]
    g['skins'][0]['inverseBindMatrices'] = new[g['skins'][0]['inverseBindMatrices']]; clips = importlib.import_module(hero + '_moves').CLIPS; g['animations'] = moves(rig, clips, put)
    for im in g['images']: im['bufferView'] = view(im['bufferView'])
    while len(buf) % 4: buf.append(0)
    g.update(accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]); js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + buf); print(path, ' '.join('%s:%.2f' % (n, c[0]) for n, c in clips.items()), (28 + len(js) + len(buf)) // 1024, 'KB')
if __name__ == '__main__':
    for p in sys.argv[1:]: again(p)
