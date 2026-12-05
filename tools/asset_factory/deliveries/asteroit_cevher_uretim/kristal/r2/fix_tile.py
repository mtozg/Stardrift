"""Karo-başına içe ölçek (kenar payı): her üçgen kendi 512 karosunun (çeyrek) merkezine göre s ile küçültülür -> kenar payı = (1-s)/2*512 px."""
import sys
sys.path.insert(0, '/tmp/astwt/tools/asset_factory')
import numpy as np
from core import glbpack
src, dst, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
j, b = glbpack.read(src)
views = [bytearray(b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]) for v in j['bufferViews']]
done = set()
for nd in j['nodes']:
    if 'mesh' not in nd: continue
    for prim in j['meshes'][nd['mesh']]['primitives']:
        ai = prim['attributes']['TEXCOORD_0']
        if ai in done: continue
        done.add(ai); a = j['accessors'][ai]; bi = a['bufferView']; off = a.get('byteOffset', 0)
        uv = np.frombuffer(bytes(views[bi][off:off + a['count'] * 8]), dtype='<f4').reshape(-1, 2).astype(np.float64)
        ix = j['accessors'][prim['indices']]; dt = {5121: 'u1', 5123: '<u2', 5125: '<u4'}[ix['componentType']]
        ind = np.frombuffer(bytes(views[ix['bufferView']][ix.get('byteOffset', 0):ix.get('byteOffset', 0) + ix['count'] * np.dtype(dt).itemsize]), dtype=dt).reshape(-1, 3)
        quad = np.full(len(uv), -1)
        for t in ind:
            c = uv[t].mean(0); q = int(c[0] >= 0.5) + 2 * int(c[1] >= 0.5)
            for v in t:
                assert quad[v] in (-1, q), 'köşe iki karoda'
                quad[v] = q
        new = uv.copy()
        for q in range(4):
            m = quad == q
            if not m.any(): continue
            cen = np.array([0.25 + 0.5 * (q % 2), 0.25 + 0.5 * (q // 2)])
            new[m] = cen + (uv[m] - cen) * s
        views[bi][off:off + a['count'] * 8] = new.astype('<f4').tobytes()
        a['min'] = new.min(0).tolist(); a['max'] = new.max(0).tolist()
print(glbpack.write(dst, j, [bytes(v) for v in views]))
