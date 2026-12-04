"""Mevcut ast_<tür>.glb'nin PICK_<tür> cevher parçasının atlas karosunu hedef tona boyar (yalnız o karo; asteroit karoları değişmez).
Kullanım: python cevher_renk.py <in.glb> <out.glb> <tür> <hue 0-1> <sat_min>   (buz: 0.58 0.55, kristal: 0.99 0.65)"""
import sys, io, json, colorsys
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'))
import numpy as np
from PIL import Image
from core import glbpack
src, dst, tur, hue, smin = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
j, bin_ = glbpack.read(src)
views = [bin_[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']] for bv in j['bufferViews']]
node = next(n for n in j['nodes'] if n['name'] == f'PICK_{tur}')
prim = j['meshes'][node['mesh']]['primitives'][0]
acc = j['accessors'][prim['attributes']['TEXCOORD_0']]
import numpy as _np
_bv = j['bufferViews'][acc['bufferView']]; _o = _bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
_uv = _np.frombuffer(views[acc['bufferView']][acc.get('byteOffset', 0):], dtype='<f4', count=acc['count'] * 2).reshape(-1, 2) if not _bv.get('byteStride') else None
u0, v0 = _uv.min(0); u1, v1 = _uv.max(0)
print('PICK UV', u0, v0, u1, v1)
mat = j['materials'][prim['material']]
ti = mat['pbrMetallicRoughness']['baseColorTexture']['index']
tex = j['textures'][ti]; src_i = tex.get('source', tex.get('extensions', {}).get('EXT_texture_webp', {}).get('source'))
bvi = j['images'][src_i]['bufferView']
im = Image.open(io.BytesIO(views[bvi])).convert('RGB'); W, H = im.size
a = np.array(im, np.float32) / 255.0
x0, x1 = int(np.floor(u0 * W)) - 2, int(np.ceil(u1 * W)) + 2
y0, y1 = int(np.floor(v0 * H)) - 2, int(np.ceil(v1 * H)) + 2
x0, y0 = max(x0, 0), max(y0, 0)
reg = a[y0:y1, x0:x1]
mx = reg.max(-1); mn = reg.min(-1)
V = mx; S = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
S2 = np.clip(np.maximum(S, smin) * 1.0, 0, 1)
V2 = np.clip(V * 1.0, 0, 1)
h = np.full(V.shape, hue)
i = np.floor(h * 6).astype(int) % 6; f = h * 6 - np.floor(h * 6)
p = V2 * (1 - S2); q = V2 * (1 - f * S2); t = V2 * (1 - (1 - f) * S2)
out = np.zeros_like(reg)
for k, (r_, g_, b_) in enumerate([(V2, t, p), (q, V2, p), (p, V2, t), (p, q, V2), (t, p, V2), (V2, p, q)]):
    m = i == k; out[m, 0] = r_[m]; out[m, 1] = g_[m]; out[m, 2] = b_[m]
a[y0:y1, x0:x1] = out
bio = io.BytesIO(); Image.fromarray((a * 255).astype(np.uint8)).save(bio, 'WEBP', quality=90, method=6)
views[bvi] = bio.getvalue()
print(glbpack.write(dst, j, views), 'bayt; karo', (x0, y0, x1, y1), 'görüntü', (W, H))
