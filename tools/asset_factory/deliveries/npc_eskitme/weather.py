"""NPC eskitme: yalnız dokular (base/orm/normal); şekil, UV, düğümler, emisyon aynı. Kullanım: python weather.py <in.glb> <out.glb> [seed] [guc]"""
import sys, io, os
sys.path.insert(0, '/tmp/astwt/tools/asset_factory')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from core import glbpack
src, dst = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
K = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
rng = np.random.RandomState(seed)
j, b = glbpack.read(src)
views = [b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in j['bufferViews']]
def load(i):
    bv = j['images'][i]['bufferView']; return np.array(Image.open(io.BytesIO(views[bv])).convert('RGB')), bv
nm = {im['name'].split('_')[-1]: i for i, im in enumerate(j['images'])}
base, bv_b = load(nm['base']); orm, bv_o = load(nm['orm']); nrm, bv_n = load(nm['normal']); emit, _ = load(nm['emit'])
H = base.shape[0]; O = orm.shape[0]
def fbm(shape, cells, oct=4, seed_=0, aniso=(1, 1)):
    r = np.random.RandomState(seed + seed_); out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(oct):
        gy = max(2, int(cells * aniso[0] * 2 ** o)); gx = max(2, int(cells * aniso[1] * 2 ** o))
        g = r.rand(gy, gx).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(g).resize((shape[1], shape[0]), Image.BICUBIC)); tot += amp; amp *= 0.5
    return np.clip(out / tot, 0, 1)
def sm(a, b_, x): t = np.clip((x - a) / (b_ - a), 0, 1); return t * t * (3 - 2 * t)
lin = (base.astype(np.float32) / 255) ** 2.2
# emisyon (pencere/ışık) bölgelerine dokunma
em = np.asarray(Image.fromarray(emit).resize((H, H), Image.BILINEAR)).max(-1) > 28
em = np.asarray(Image.fromarray((em * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))).astype(np.float32) / 255
free = (1 - em)[..., None]
# kenar: normal haritanın eğimi + AO
tilt = np.hypot(nrm[..., 0] / 127.5 - 1, nrm[..., 1] / 127.5 - 1)
tilt = np.asarray(Image.fromarray((np.clip(tilt, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
edge = np.clip(tilt * 2.2, 0, 1)
ao = np.asarray(Image.fromarray(orm[..., 0]).resize((H, H), Image.BILINEAR)).astype(np.float32) / 255
cre = np.clip((0.97 - ao) * 6, 0, 1)
g_lo = fbm((H, H), 3, 5, 1); g_hi = fbm((H, H), 24, 3, 2)
# 1) kir/ton çeşitliliği + girinti kirlenmesi
tone = 0.80 + 0.32 * g_lo
lin2 = lin * tone[..., None] * (1 - 0.35 * cre[..., None])
# 2) kir/pas izleri (dikey şeritler)
st = fbm((H, H), 3, 4, 3, aniso=(1, 14)); streak = sm(0.55, 0.78, st) * (0.4 + 0.6 * g_lo)
lin2 = lin2 * (1 - 0.35 * streak[..., None] * K)
rustm = sm(0.55, 0.72, fbm((H, H), 4, 5, 4)) * (0.5 + 0.8 * edge + 0.5 * cre)
rustc = np.array([0.30, 0.13, 0.055]) * (0.7 + 0.6 * g_hi[..., None])
lin2 = lin2 * (1 - 0.7 * rustm[..., None] * K) + rustc * 0.7 * rustm[..., None] * K
# 3) boya yıpranması: kenarlarda ve rastgele yamalarda çıplak metal
chipn = fbm((H, H), 38, 3, 5)
chip = sm(0.62, 0.655, chipn) * np.clip(0.10 + 1.3 * edge, 0, 1) * (0.7 + 0.6 * g_hi) * K
chip = np.clip(chip, 0, 1)
bare = np.array([0.17, 0.165, 0.17]) * (0.7 + 0.7 * g_hi[..., None])
lin2 = lin2 * (1 - chip[..., None]) + bare * chip[..., None]
# 4) çizikler
S = Image.new('L', (H, H), 0); d = ImageDraw.Draw(S)
for _ in range(int(1500 * K)):
    x, y = rng.rand(2) * H; a = rng.rand() * np.pi; ln = rng.uniform(4, 40)
    d.line([x, y, x + np.cos(a) * ln, y + np.sin(a) * ln], fill=int(rng.uniform(90, 230)), width=1)
S = S.filter(ImageFilter.GaussianBlur(0.6)); sc = np.asarray(S).astype(np.float32) / 255
sc = np.clip(sc * 1.4, 0, 1)
lin2 = lin2 * (1 - 0.40 * sc[..., None]) + np.array([0.40, 0.40, 0.42]) * 0.40 * sc[..., None]
lin2 = np.where(free > 0.5, lin2, lin)
lin2 = np.clip(lin2, 0, 1)
new_base = (lin2 ** (1 / 2.2) * 255).astype(np.uint8)
# ORM: pürüzlülük çeşitliliği + metalik (çıplak metal/çizik)
def up(a): return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((O, O), Image.BILINEAR)).astype(np.float32) / 255
chipO, scO, rustO, g_loO, g_hiO, emO, edgeO = up(chip), up(sc), up(rustm), up(g_lo), up(g_hi), up(em), up(edge)
rough0 = orm[..., 1].astype(np.float32) / 255; met0 = orm[..., 2].astype(np.float32) / 255
rough = np.clip(rough0 * 0.82 + 0.16 * (g_hiO - 0.5) + 0.14 * (g_loO - 0.5) - 0.30 * chipO - 0.15 * scO + 0.15 * rustO + 0.08, 0.30, 0.97)
met = np.clip(met0 + 0.65 * chipO + 0.30 * scO + 0.06 * edgeO * (1 - chipO) + 0.03, 0, 0.80)
rough = rough * (1 - emO) + rough0 * emO; met = met * (1 - emO) + met0 * emO
new_orm = orm.copy(); new_orm[..., 1] = (rough * 255).astype(np.uint8); new_orm[..., 2] = (met * 255).astype(np.uint8)
# normal: çizik/aşınma kabartması
hgt = (0.5 * sc + 0.1 * g_hi) * free[..., 0]
gy, gx = np.gradient(hgt.astype(np.float32))
nt = nrm.astype(np.float32) / 127.5 - 1
nt[..., 0] -= gx * 2.5; nt[..., 1] += gy * 2.5
nt /= np.maximum(np.linalg.norm(nt, axis=-1, keepdims=True), 1e-4)
new_nrm = ((nt * 0.5 + 0.5) * 255).astype(np.uint8)
def enc(a, q=90):
    bio = io.BytesIO(); Image.fromarray(a).save(bio, 'WEBP', quality=q, method=6); return bio.getvalue()
views[bv_b] = enc(new_base); views[bv_o] = enc(new_orm); views[bv_n] = enc(new_nrm, 92)
print(os.path.basename(dst), glbpack.write(dst, j, views), 'B',
      'metal ort', round(float(met.mean()), 2), 'pürüz ort/std', round(float(rough.mean()), 2), round(float(rough.std()), 2), 'çıplak %', round(float(chip.mean() * 100), 1))
