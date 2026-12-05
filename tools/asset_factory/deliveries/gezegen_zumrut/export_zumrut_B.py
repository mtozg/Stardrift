"""Zümrüt Sis B 'Sis Örtüsü' -> pmap_3_hd.webp (2048x1024), pmap_3_std.webp (1024x512), pmap_3_n.webp (1024x512 normal), pmap_3_glow.webp (1024x512)
python3 export_zumrut_B.py <çıktı>"""
import sys, os, numpy as np
sys.argv = [sys.argv[0], sys.argv[1]]
exec(open('/tmp/gz/gen_zumrut.py').read().split("for nm, f in")[0])
a, g = B()
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(o + '/pmap_3_hd.webp', 'WEBP', quality=88, method=5)
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((1024, 512), Image.LANCZOS).save(o + '/pmap_3_std.webp', 'WEBP', quality=86, method=5)
# kabartma: sis bantlarının yoğunluğu + kristal sırtlar
Pw = G.warp(P, 1.4, 0.9, 800)
lum = a @ np.array([0.30, 0.55, 0.15], np.float32)
h = 0.6 * lum + 0.5 * G.ridged(G.warp(P, 2.6, 0.3, 830), 4.5, 5, 831) * (g > 0.05) + 0.25 * g
h = np.array(Image.fromarray(((h - h.min()) / (np.ptp(h) + 1e-6) * 255).astype(np.uint8)).resize((1024, 512), Image.LANCZOS).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(1.2))).astype(np.float32) / 255
la = np.linspace(-np.pi / 2, np.pi / 2, 512)[:, None] * np.ones((1, 1024))
n = G.normal_from_h(h, 0.07, la)
Image.fromarray((np.clip(n, 0, 1) * 255).astype(np.uint8)).save(o + '/pmap_3_n.webp', 'WEBP', quality=90, method=5)
gl = np.clip(g, 0, 1) * 0.25   # eski v1 parıltı ortalamasına yakın tutuldu
Image.fromarray((np.stack([gl * 0.55, gl, gl * 0.92], -1).clip(0, 1) * 255).astype(np.uint8)).resize((1024, 512), Image.LANCZOS).save(o + '/pmap_3_glow.webp', 'WEBP', quality=84, method=5)
print('ok')
