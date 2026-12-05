"""Zümrüt Sis gezegeni KONSEPT (2 varyant): eşdikdörtgen albedo + parıltı haritası + küre önizleme (Blender).
python3 gen_zumrut.py <çıktı>"""
import sys, os, numpy as np
sys.path.insert(0, '/tmp/gz/tools/asset_factory/deliveries/gezegen_ay_uretim')
import gen_planets as G
from PIL import Image
o = sys.argv[1]; os.makedirs(o, exist_ok=True)
LON, LAT, P = G.grid()

def A():
    Pw = G.warp(P, 1.6, 0.35, 700)
    h = G.fbm(Pw, 1.7, 6, 710)
    sea = 0.52
    land = np.clip((h - sea) * 7, 0, 1)
    depth = np.clip((sea - h) * 4, 0, 1)
    ocean = G.ramp(depth, [(0, (22, 120, 112)), (0.35, (14, 84, 90)), (1, (6, 38, 56))])
    ridge = G.ridged(G.warp(P, 3.0, 0.25, 720), 5.0, 5, 721)
    hl = np.clip(G.fbm(P, 3.4, 5, 730), 0, 1)
    landc = G.ramp(hl * 0.7 + ridge * 0.35, [(0, (24, 92, 52)), (0.45, (44, 150, 84)), (0.8, (120, 214, 140)), (1, (190, 245, 200))])
    col = ocean * (1 - land[..., None]) + landc * land[..., None]
    # kristal damarlar: kıtada ince parlayan çizgiler
    vein = np.zeros_like(h)
    for k in range(3):
        n = np.abs(G.fbm(G.warp(P, 2.2 + k, 0.5, 740 + k * 9), 2.4 + k * 1.1, 3, 750 + k) - 0.5)
        vein = np.maximum(vein, np.clip(1 - n / 0.010, 0, 1) * (1 - 0.2 * k))
    vein *= (land > 0.3) * (0.6 + 0.4 * ridge)
    glow = vein
    col = col * (1 - vein[..., None] * 0.6) + np.array([0.35, 1.0, 0.95], np.float32) * vein[..., None] * 0.9
    # kutup kristal başlığı
    pol = np.clip((np.abs(LAT) - 1.12) * 9, 0, 1) * (0.6 + 0.4 * G.fbm(P, 6, 4, 760))
    col = col * (1 - pol[..., None]) + np.array([0.75, 0.98, 0.9], np.float32) * pol[..., None]
    glow = np.maximum(glow, pol * 0.5)
    # sis bulutları (yarı saydam yeşil-beyaz)
    cl = np.clip((G.fbm(G.warp(P, 2.0, 0.6, 770), 3.0, 6, 780) - 0.5) * 3.2, 0, 1)
    col = col * (1 - cl[..., None] * 0.7) + np.array([0.78, 0.97, 0.86], np.float32) * cl[..., None] * 0.7
    col *= (0.93 + 0.14 * G.fbm(P, 22, 3, 790))[..., None]
    return col, glow

def B():
    Pw = G.warp(P, 1.4, 0.9, 800)
    bands = 0.5 + 0.5 * np.sin(P[..., 1] * 9 + G.fbm(Pw, 2.2, 5, 810) * 7)
    t = np.clip(bands * 0.6 + G.fbm(Pw, 4, 5, 820) * 0.5, 0, 1)
    col = G.ramp(t, [(0, (8, 54, 46)), (0.3, (22, 108, 80)), (0.6, (74, 176, 118)), (0.85, (168, 232, 178)), (1, (226, 252, 232))])
    ridge = G.ridged(G.warp(P, 2.6, 0.3, 830), 4.5, 5, 831)
    gaps = np.clip((0.46 - G.fbm(Pw, 2.8, 5, 840)) * 6, 0, 1)
    crys = np.clip((ridge - 0.55) * 4, 0, 1) * gaps
    col = col * (1 - crys[..., None] * 0.5) + np.array([0.3, 0.95, 0.9], np.float32) * crys[..., None] * 0.9
    swirl = np.clip(G.fbm(G.warp(P, 3, 1.1, 850), 5.5, 5, 860) - 0.5, 0, 1) * 2
    col = col * (1 - swirl[..., None] * 0.3) + np.array([0.9, 1.0, 0.94], np.float32) * swirl[..., None] * 0.3
    pol = np.clip((np.abs(LAT) - 1.2) * 10, 0, 1)
    col = col * (1 - pol[..., None] * 0.7) + np.array([0.8, 0.99, 0.93], np.float32) * pol[..., None] * 0.7
    return col, crys
for nm, f in (('A', A), ('B', B)):
    a, g = f(); G.save(a, f'{o}/zumrut_{nm}_albedo.png'.replace('.png', '.webp')); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{o}/zumrut_{nm}_albedo.png')
    Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)).save(f'{o}/zumrut_{nm}_glow.png'); print('ok', nm)
