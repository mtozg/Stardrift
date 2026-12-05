"""Kızıl Geçit (sistem 1) ve Buzul Halka (sistem 2) gezegen KONSEPTLERİ (her biri 2 varyant): albedo + parıltı. python3 gen_kizil_buzul.py <çıktı>"""
import sys, os, numpy as np
sys.path.insert(0, '/tmp/gz/tools/asset_factory/deliveries/gezegen_ay_uretim')
import gen_planets as G
from PIL import Image
o = sys.argv[1]; os.makedirs(o, exist_ok=True)
LON, LAT, P = G.grid()
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
def veins(seed, n=3, w=0.010, f0=2.0):
    v = np.zeros(P.shape[:2], np.float32)
    for k in range(n):
        d = np.abs(G.fbm(G.warp(P, f0 + k, 0.5, seed + k * 9), f0 + 0.4 + k * 1.1, 3, seed + 50 + k) - 0.5)
        v = np.maximum(v, np.clip(1 - d / w, 0, 1) * (1 - 0.18 * k))
    return v
def kizil_A():   # Lav Çatlakları: koyu bazalt kabuk, parlayan magma damarları, kraterler
    Pw = G.warp(P, 1.8, 0.4, 900)
    h = G.fbm(Pw, 2.2, 6, 910); hm, br = G.craters(P, LAT, 14, 220, 920, 0.6)
    t = np.clip(h * 0.8 + hm * 0.35 + 0.1, 0, 1)
    col = G.ramp(t, [(0, (26, 14, 12)), (0.4, (58, 34, 28)), (0.75, (104, 62, 46)), (1, (150, 96, 70))])
    lav = veins(930, 4, 0.012, 1.8) * (0.55 + 0.45 * G.fbm(P, 5, 3, 940))
    pool = np.clip((G.fbm(P, 3.0, 5, 950) - 0.62) * 9, 0, 1)
    glow = np.clip(np.maximum(lav, pool), 0, 1)
    col = col * (1 - glow[..., None] * 0.7) + np.array([1.0, 0.42, 0.10], np.float32) * glow[..., None] * 0.9
    col *= (0.92 + 0.16 * G.fbm(P, 24, 3, 960))[..., None]
    return col, glow
def kizil_B():   # Kül Fırtınası: kızıl-gri kül bantları, aralardan magma ışığı
    Pw = G.warp(P, 1.4, 1.0, 970)
    bands = 0.5 + 0.5 * np.sin(P[..., 1] * 7 + G.fbm(Pw, 2.0, 5, 980) * 6)
    t = np.clip(bands * 0.55 + G.fbm(Pw, 3.6, 5, 990) * 0.5, 0, 1)
    col = G.ramp(t, [(0, (30, 14, 10)), (0.3, (92, 38, 24)), (0.6, (170, 82, 46)), (0.85, (222, 150, 98)), (1, (244, 214, 170))])
    gaps = np.clip((0.44 - G.fbm(Pw, 2.6, 5, 1000)) * 6, 0, 1)
    glow = np.clip(gaps * (0.5 + 0.5 * G.ridged(P, 5, 4, 1010)), 0, 1)
    col = col * (1 - glow[..., None] * 0.6) + np.array([1.0, 0.36, 0.08], np.float32) * glow[..., None] * 0.9
    return col, glow
def buzul_A():   # Buz Kabuğu: kırık buz plakaları, mavi çatlak/aralıklar, buz tanesi dokusu
    Pw = G.warp(P, 2.0, 0.3, 1100); h = G.fbm(Pw, 2.0, 6, 1110)
    t = np.clip(h * 0.9 + 0.1, 0, 1)
    col = G.ramp(t, [(0, (92, 148, 196)), (0.4, (160, 204, 232)), (0.7, (214, 234, 246)), (1, (246, 251, 254))])
    cr = veins(1120, 4, 0.008, 2.2)
    lead = np.clip((G.fbm(G.warp(P, 3, 0.7, 1130), 4.0, 4, 1131) - 0.64) * 8, 0, 1)
    col = col * (1 - cr[..., None] * 0.7) + np.array([0.16, 0.34, 0.58], np.float32) * cr[..., None] * 0.7
    col = mix(col, np.broadcast_to(np.array([0.08, 0.22, 0.42], np.float32), col.shape), lead * 0.8)
    hm, br = G.craters(P, LAT, 6, 90, 1140, 0.4); col = col * (1 + 0.15 * np.clip(hm, -1, 0.5)[..., None])
    col *= (0.94 + 0.12 * G.fbm(P, 22, 3, 1150))[..., None]
    return col, cr * 0.4
def buzul_B():   # Don Okyanusu: koyu mavi okyanus + buz/kar kıtaları + kristalleşme (don) desenleri, kutup beyaz
    Pw = G.warp(P, 1.6, 0.35, 1200); h = G.fbm(Pw, 1.7, 6, 1210)
    land = np.clip((h - 0.5) * 7, 0, 1); depth = np.clip((0.5 - h) * 4, 0, 1)
    ocean = G.ramp(depth, [(0, (70, 128, 184)), (0.5, (30, 70, 128)), (1, (10, 28, 68))])
    ice = G.ramp(G.fbm(P, 5, 5, 1220), [(0, (176, 210, 236)), (0.6, (226, 240, 250)), (1, (252, 254, 255))])
    col = mix(ocean, ice, land)
    fr = np.clip((G.ridged(G.warp(P, 3, 0.3, 1230), 9, 4, 1231) - 0.6) * 4, 0, 1) * (1 - land * 0.4)
    col = col * (1 - fr[..., None] * 0.5) + np.array([0.82, 0.93, 1.0], np.float32) * fr[..., None] * 0.5
    pol = np.clip((np.abs(LAT) - 1.1) * 9, 0, 1); col = mix(col, np.broadcast_to(np.array([0.95, 0.98, 1.0], np.float32), col.shape), pol)
    return col, fr * 0.2
for nm, f in (('kizil_A', kizil_A), ('kizil_B', kizil_B), ('buzul_A', buzul_A), ('buzul_B', buzul_B)):
    a, g = f()
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{o}/{nm}_albedo.png'); Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)).save(f'{o}/{nm}_glow.png'); print('ok', nm, flush=True)
