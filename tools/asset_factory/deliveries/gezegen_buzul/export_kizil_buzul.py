"""Kızıl Geçit A 'Lav Çatlakları' -> pmap_1_{hd,std,n,glow}.webp ; Buzul Halka A 'Buz Kabuğu' -> pmap_2_{hd,std,n}.webp
python3 export_kizil_buzul.py <çıktı>   (gen_kizil_buzul.py ile aynı klasörde)"""
import sys, os
out = sys.argv[1]; sys.argv = [sys.argv[0], out]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_kizil_buzul.py')).read().split("for nm, f in")[0])
from PIL import ImageFilter
u8 = lambda x: (np.clip(x, 0, 1) * 255).astype(np.uint8)
def small(h, s=1.2):
    h = (h - h.min()) / (np.ptp(h) + 1e-6)
    return np.array(Image.fromarray(u8(h)).resize((1024, 512), Image.LANCZOS).filter(ImageFilter.GaussianBlur(s))).astype(np.float32) / 255
la = np.linspace(-np.pi / 2, np.pi / 2, 512)[:, None] * np.ones((1, 1024))
def save(a, pre, hgt, k):
    Image.fromarray(u8(a)).save(f'{out}/{pre}_hd.webp', 'WEBP', quality=88, method=5)
    Image.fromarray(u8(a)).resize((1024, 512), Image.LANCZOS).save(f'{out}/{pre}_std.webp', 'WEBP', quality=86, method=5)
    Image.fromarray(u8(G.normal_from_h(small(hgt), k, la))).save(f'{out}/{pre}_n.webp', 'WEBP', quality=90, method=5)
# Kızıl: kabartma = parlaklık + magma çukurları içeri, kraterler
a, g = kizil_A(); lum = a @ np.array([0.30, 0.55, 0.15], np.float32)
hm, _ = G.craters(P, LAT, 14, 220, 920, 0.6)
save(a, 'pmap_1', 0.6 * lum + 0.35 * hm - 0.25 * g, 0.08)
gl = np.clip(g, 0, 1) * 0.55   # lav damarları belirgin, v1 parıltı düzeyine yakın
Image.fromarray(u8(np.stack([gl, gl * 0.42, gl * 0.10], -1))).resize((1024, 512), Image.LANCZOS).save(f'{out}/pmap_1_glow.webp', 'WEBP', quality=84, method=5)
# Buzul: kabartma = buz plakası yüksekliği, çatlaklar çukur, kraterler
a, g = buzul_A(); lum = a @ np.array([0.30, 0.55, 0.15], np.float32)
hm, _ = G.craters(P, LAT, 6, 90, 1140, 0.4)
save(a, 'pmap_2', 0.5 * lum + 0.3 * hm - 0.8 * g, 0.06)
print('ok')
