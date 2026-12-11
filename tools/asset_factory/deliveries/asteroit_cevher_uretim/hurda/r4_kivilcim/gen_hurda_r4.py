"""hurda r4: yalniz kivilcim noktalarini parlat (emit dokusu). Geometri/ad/ucgen/taban-ORM-normal ayni.
python3 gen_hurda_r4.py <kaynak ast_hurda.glb> <cikti ast_hurda.glb>   (tools/asset_factory icinden)"""
import sys, io, numpy as np
sys.path.insert(0, '.')
from core import glbpack as g
from PIL import Image, ImageFilter
j, b = g.read(sys.argv[1])
views = [b[v.get('byteOffset', 0):][:v['byteLength']] for v in j['bufferViews']]
ei = [i for i in j['images'] if i['name'] == 'sd_ast_emit'][0]['bufferView']
a = np.array(Image.open(io.BytesIO(views[ei])).convert('RGB')).astype(np.float32) / 255
m = a.max(2, keepdims=True)
peak = float(m.max())
mask = np.clip((m - 0.03) / 0.07, 0, 1)                     # koyu zemin (<~8/255) tamamen 0
curve = (np.clip(m / peak, 0, 1)) ** 0.55                    # sönük kenarlar da yükselsin, doruk 1.0
core = a / np.maximum(m, 1e-4) * curve * mask                # renk tonu korunur (turuncu)
core = core * 1.0 + np.array([0.0, 0.20, 0.06], np.float32) * (curve * mask) ** 3   # çekirdek sıcak (sarıya kayar)
# hafif hale: kıvılcım biraz büyüsün (yalniz noktalar etrafinda), zemin degil
big = np.array(Image.fromarray((np.clip(core, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32) / 255
out = np.clip(np.maximum(core, big * 1.6), 0, 1)
out[(mask[..., 0] == 0) & (big.max(2) < 0.06)] = 0           # uzak zemin temiz
buf = io.BytesIO(); Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(buf, 'WEBP', quality=94, method=5)
views[ei] = buf.getvalue()
n = g.write(sys.argv[2], j, views)
o8 = (out * 255); print('bytes', n, 'max', o8.max(), 'cover>20', float((o8.max(2) > 20).mean()), 'mean', float(o8.mean()))
