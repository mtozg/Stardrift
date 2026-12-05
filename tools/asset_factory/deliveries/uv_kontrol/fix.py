"""UV güvenlik payı: tüm TEXCOORD_0 verisine dosya genelinde tek bir afin dönüşüm (paylaşılan adalar tutarlı kalır). Doku, şekil, düğümler aynı."""
import sys, io, json
sys.path.insert(0, '/tmp/astwt/tools/asset_factory')
import numpy as np
from core import glbpack
src, dst = sys.argv[1], sys.argv[2]
umap = (float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]))   # umin umax -> a b
vmap = (float(sys.argv[7]), float(sys.argv[8]), float(sys.argv[9]), float(sys.argv[10]))
j, b = glbpack.read(src)
views = [bytearray(b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]) for v in j['bufferViews']]
done = set()
def aff(x, m): lo, hi, a, bb = m; return a + (x - lo) * (bb - a) / (hi - lo)
for nd in j['nodes']:
    if 'mesh' not in nd: continue
    for prim in j['meshes'][nd['mesh']]['primitives']:
        ai = prim['attributes']['TEXCOORD_0']
        if ai in done: continue
        done.add(ai); a = j['accessors'][ai]; bi = a['bufferView']; off = a.get('byteOffset', 0)
        uv = np.frombuffer(bytes(views[bi][off:off + a['count'] * 8]), dtype='<f4').reshape(-1, 2).copy()
        uv[:, 0] = aff(uv[:, 0], umap); uv[:, 1] = aff(uv[:, 1], vmap)
        views[bi][off:off + a['count'] * 8] = uv.astype('<f4').tobytes()
        a['min'] = uv.min(0).tolist(); a['max'] = uv.max(0).tolist()
print(glbpack.write(dst, j, [bytes(v) for v in views]))
