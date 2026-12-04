"""Gezegen ve ay doku üreticisi (Asset Factory, deliveries): seamless eşdikdörtgen (equirectangular) haritalar, 3B gürültüden (boylam dikişi yok).
Kullanım: python gen_planets.py <çıktı_klasörü> [veyra|orrin|lira|marzan|buzay ...]
Çıktı (WebP): <ad>_albedo_hd.webp (2048x1024) + <ad>_albedo_std.webp (1024x512), normal (varsa), gece ışığı (Veyra), bulut (Veyra)."""
import os, sys, math
import numpy as np
from PIL import Image

W, H = 2048, 1024
rs = np.random.RandomState(7)


def grid(w=W, h=H):
    lon = (np.arange(w) + 0.5) / w * 2 * np.pi - np.pi
    lat = (np.arange(h) + 0.5) / h * np.pi - np.pi / 2
    LON, LAT = np.meshgrid(lon, lat)
    X = np.cos(LAT) * np.cos(LON); Y = np.sin(LAT); Z = np.cos(LAT) * np.sin(LON)
    return LON, LAT, np.stack([X, Y, Z], -1).astype(np.float32)


def _h(ix, iy, iz, seed):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 2654435761 & 0x7fffffff)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return (h & 0xffff).astype(np.float32) / 65535.0


def vnoise(p, seed=0):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    ix, iy, iz = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64), np.floor(z).astype(np.int64)
    fx, fy, fz = x - ix, y - iy, z - iz
    sx, sy, sz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (sx if dx else 1 - sx) * (sy if dy else 1 - sy) * (sz if dz else 1 - sz)
                out = out + w * _h(ix + dx, iy + dy, iz + dz, seed)
    return out


def fbm(P, f, oct=6, seed=0, gain=0.5, lac=2.03):
    a, s, tot, norm = 1.0, f, 0, 0
    for o in range(oct):
        tot = tot + a * vnoise(P * s + o * 11.7, seed + o); norm += a; a *= gain; s *= lac
    return tot / norm


def ridged(P, f, oct=5, seed=0):
    a, s, tot, norm = 1.0, f, 0, 0
    for o in range(oct):
        n = 1 - np.abs(vnoise(P * s + o * 5.3, seed + o) * 2 - 1); tot = tot + a * n * n; norm += a; a *= 0.5; s *= 2.1
    return tot / norm


def warp(P, f, amt, seed):
    d = np.stack([fbm(P, f, 3, seed + 1) - 0.5, fbm(P, f, 3, seed + 2) - 0.5, fbm(P, f, 3, seed + 3) - 0.5], -1)
    return P + d * amt


def ramp(t, stops):
    t = np.clip(t, 0, 1); out = np.zeros(t.shape + (3,), np.float32)
    xs = [s[0] for s in stops]
    for c in range(3):
        out[..., c] = np.interp(t, xs, [s[1][c] for s in stops])
    return out / 255.0


def normal_from_h(hm, strength, lat):
    dx = np.roll(hm, -1, 1) - np.roll(hm, 1, 1); dy = np.roll(hm, -1, 0) - np.roll(hm, 1, 0)
    k = strength * np.maximum(np.cos(lat), 0.15)
    nx, ny = -dx * strength * 40 / np.maximum(np.cos(lat), 0.25) * 0.5, dy * strength * 40
    nz = np.ones_like(nx); l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], -1)


def craters(P, LAT, n_big, n_small, seed, depth=1.0):
    """3B küre üstünde krater alanı: yükseklik haritası (kase + kenar yükselmesi + ejecta)"""
    r_ = np.random.RandomState(seed); hm = np.zeros(P.shape[:2], np.float32); bright = np.zeros_like(hm)
    n = n_big + n_small
    for i in range(n):
        v = r_.normal(size=3); v /= np.linalg.norm(v)
        big = i < n_big
        ang = (r_.uniform(0.06, 0.20) if big else (r_.pareto(2.0) * 0.012 + 0.008)); ang = min(ang, 0.25)
        # pencere: enlem aralığı
        la = math.asin(v[1]); lo = math.atan2(v[2], v[0])
        j0 = int(max(0, (la - ang * 2.2 + math.pi / 2) / math.pi * P.shape[0])); j1 = int(min(P.shape[0], (la + ang * 2.2 + math.pi / 2) / math.pi * P.shape[0]) + 1)
        sub = P[j0:j1]
        d = np.arccos(np.clip(sub @ v, -1, 1)) / ang
        if d.min() > 2.2: continue
        bowl = -(1 - np.clip(d, 0, 1) ** 2) * (d < 1) * depth * (0.5 if not big else 1.0)
        rim = np.exp(-((d - 1.0) / 0.12) ** 2) * 0.35 * depth
        ej = np.clip(1 - (d - 1) / 1.2, 0, 1) * (d > 1) * 0.06 * depth
        hm[j0:j1] += (bowl * 0.8 + rim + ej).astype(np.float32)
        bright[j0:j1] += (np.exp(-((d - 1.3) / 0.7) ** 2) * (r_.rand() < 0.3) * 0.5).astype(np.float32)
    return hm, bright


def save(arr, path, q=88):
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(path, 'WEBP', quality=q, method=5)


def std(arr):
    a = (np.clip(arr, 0, 1) * 255).astype(np.uint8)
    return np.array(Image.fromarray(a).resize((1024, 512), Image.LANCZOS)).astype(np.float32) / 255


def out_set(o, name, alb, nrm=None, nrm_size=(1024, 512), extra=()):
    save(alb, f'{o}/{name}_albedo_hd.webp', 88)
    save(std(alb), f'{o}/{name}_albedo_std.webp', 86)
    if nrm is not None:
        im = Image.fromarray((np.clip(nrm, 0, 1) * 255).astype(np.uint8)).resize(nrm_size, Image.LANCZOS); im.save(f'{o}/{name}_normal_std.webp', 'WEBP', quality=90)
    for n_, a_, sz in extra:
        Image.fromarray((np.clip(a_, 0, 1) * 255).astype(np.uint8)).resize(sz, Image.LANCZOS).save(f'{o}/{name}_{n_}.webp', 'WEBP', quality=84)


def veyra(o):
    LON, LAT, P = grid()
    Pw = warp(P, 2.0, 0.35, 10)
    h = fbm(Pw, 1.7, 7, 20) * 0.78 + ridged(P, 3.0, 4, 30) * 0.22
    sea = 0.52
    t = np.abs(np.sin(LAT)); humid = fbm(P, 2.4, 4, 40) - 0.5 * np.abs(np.sin(LAT)) * 0.6
    ice = np.clip((np.abs(LAT) - 1.12 + (fbm(P, 6, 4, 50) - 0.5) * 0.35) * 14, 0, 1)
    ocean = ramp((h - 0.30) / (sea - 0.30), [(0, (4, 16, 50)), (0.55, (8, 40, 92)), (0.9, (20, 96, 146)), (1, (52, 140, 168))])
    land_t = np.clip((h - sea) / 0.28, 0, 1)
    dry = np.clip(1 - humid * 2.2, 0, 1)
    veg = ramp(1 - np.clip(humid * 1.6, 0, 1) * 0.9, [(0, (20, 70, 28)), (0.5, (60, 100, 40)), (1, (126, 118, 66))])
    desert = ramp(land_t, [(0, (150, 124, 78)), (1, (96, 80, 62))])
    land = veg * (1 - dry[..., None]) + desert * dry[..., None]
    rock = ramp(land_t, [(0, (90, 82, 70)), (1, (200, 196, 190))])
    land = land * (1 - np.clip((land_t - 0.45) * 2.4, 0, 1)[..., None]) + rock * np.clip((land_t - 0.45) * 2.4, 0, 1)[..., None]
    land *= (0.85 + 0.3 * fbm(P, 22, 3, 60))[..., None]
    isl = (h > sea)
    col = np.where(isl[..., None], land, ocean)
    shore = np.clip(1 - np.abs(h - sea) / 0.03, 0, 1) * (~isl)
    col = col + shore[..., None] * np.array([0.04, 0.07, 0.07], np.float32)
    col = col * (1 - ice[..., None]) + np.array([0.92, 0.94, 0.97], np.float32) * ice[..., None] * (0.9 + 0.1 * fbm(P, 12, 3, 70))[..., None]
    hn = np.where(isl, h + ridged(P, 9, 4, 80) * 0.06, sea - 0.01) + ice * 0.02
    nrm = normal_from_h(hn.astype(np.float32), 1.0, LAT)
    # gece şehir ışıkları: kıyıya yakın kara, seyrek nokta kümeleri
    cities = np.clip((fbm(P, 14, 4, 90) - 0.62) * 9, 0, 1) * isl * (1 - ice) * (1 - dry * 0.7) * np.clip(1 - land_t * 1.4, 0, 1)
    night = np.stack([cities * 1.0, cities * 0.72, cities * 0.38], -1)
    cl = fbm(warp(P, 3.0, 0.6, 100), 2.6, 6, 110); band = 0.5 + 0.5 * np.cos(LAT * 6 + fbm(P, 2, 3, 120) * 2)
    cloud = np.clip((cl * (0.75 + 0.35 * band) - 0.55) * 3.4, 0, 0.85)
    out_set(o, 'veyra', col, nrm, (1024, 512), extra=[('night_std', night, (512, 256)), ('cloud_std', np.stack([cloud] * 3, -1), (1024, 512))])


def orrin(o):
    LON, LAT, P = grid()
    Pw = warp(P, 2.5, 0.28, 200)
    ph = LAT * 11 + (fbm(Pw, 3.0, 5, 210) - 0.5) * 3.8 + np.sin(LAT * 3.1) * 0.8
    b = 0.5 + 0.5 * np.sin(ph); fine = 0.5 + 0.5 * np.sin(LAT * 47 + (fbm(Pw, 7, 4, 220) - 0.5) * 9)
    t = np.clip(b * 0.78 + fine * 0.2 + (fbm(Pw, 9, 4, 230) - 0.5) * 0.25, 0, 1)
    col = ramp(t, [(0, (118, 70, 44)), (0.3, (170, 108, 66)), (0.55, (226, 186, 138)), (0.8, (238, 216, 176)), (1, (246, 232, 204))])
    # fırtınalar: oval lekeler
    for (lo, la, rx, ry, c) in ((0.9, -0.38, 0.30, 0.12, (170, 66, 40)), (-1.6, 0.30, 0.16, 0.08, (236, 224, 200)), (2.5, 0.52, 0.12, 0.06, (150, 90, 60))):
        dl = np.angle(np.exp(1j * (LON - lo))); d = (dl / rx) ** 2 + ((LAT - la) / ry) ** 2
        sw = np.exp(-d * 0.9) * (0.6 + 0.4 * np.sin(np.sqrt(d + 1e-4) * 9 + np.arctan2(LAT - la, dl) * 2))
        col = col * (1 - sw[..., None] * 0.85) + np.array(c, np.float32) / 255 * sw[..., None] * 0.85
    col *= (1 - 0.45 * np.clip((np.abs(LAT) - 1.0) / 0.5, 0, 1))[..., None]
    out_set(o, 'orrin', col)


def lira(o):
    LON, LAT, P = grid()
    hm, br = craters(P, LAT, 55, 900, 300, 1.0)
    low = fbm(P, 1.5, 4, 310)
    maria = np.clip((0.46 - low) * 9, 0, 1) * np.clip(1 - (hm * -3), 0, 1)
    base = 0.62 + 0.3 * (fbm(P, 9, 5, 320) - 0.5) + hm * 0.5 + br * 0.5
    col = ramp(np.clip(base, 0, 1.2) / 1.2, [(0, (42, 40, 38)), (0.5, (128, 124, 118)), (1, (206, 202, 194))])
    col = col * (1 - maria[..., None] * 0.5) + np.array([0.10, 0.10, 0.11], np.float32) * maria[..., None] * 0.5
    hh = hm * 0.6 + fbm(P, 5, 5, 330) * 0.15 - maria * 0.08
    nrm = normal_from_h(hh.astype(np.float32), 1.4, LAT)
    out_set(o, 'lira', col, nrm, (1024, 512))


def marzan(o):
    LON, LAT, P = grid()
    Pw = warp(P, 2.0, 0.4, 400)
    h = fbm(Pw, 1.8, 7, 410) * 0.8 + ridged(P, 4, 4, 420) * 0.2
    hm, br = craters(P, LAT, 22, 380, 430, 0.8)
    # kanyon: büyük çember boyunca oluk
    ax = np.array([0.35, 0.2, 0.9], np.float32); ax /= np.linalg.norm(ax)
    dist = np.abs(P @ ax + (fbm(P, 3, 3, 440) - 0.5) * 0.16)
    canyon = np.clip(1 - dist / 0.045, 0, 1) * np.clip((P[..., 0] + 0.3) * 1.5, 0, 1)
    hh = h + hm * 0.5 - canyon * 0.22
    col = ramp(hh * 0.9 + 0.05, [(0, (84, 38, 22)), (0.35, (156, 78, 44)), (0.6, (196, 116, 70)), (1, (222, 164, 116))])
    dark = np.clip((fbm(P, 2.6, 5, 450) - 0.58) * 6, 0, 1)
    col = col * (1 - dark[..., None] * 0.6) + np.array([0.12, 0.09, 0.08], np.float32) * dark[..., None] * 0.6
    col *= (0.82 + 0.36 * fbm(P, 24, 3, 460))[..., None]
    col *= (1 - 0.35 * canyon)[..., None]
    cap = np.clip((np.abs(LAT) - 1.28 + (fbm(P, 8, 4, 470) - 0.5) * 0.2) * 20, 0, 1)
    col = col * (1 - cap[..., None]) + np.array([0.94, 0.90, 0.88], np.float32) * cap[..., None]
    nrm = normal_from_h(hh.astype(np.float32), 1.1, LAT)
    out_set(o, 'marzan', col, nrm, (512, 256))


def buzay(o):
    LON, LAT, P = grid()
    Pw = warp(P, 2.2, 0.3, 500)
    h = fbm(Pw, 2.0, 6, 510)
    crack = np.zeros_like(h)
    for k in range(3):
        n = np.abs(fbm(warp(P, 2 + k, 0.5, 520 + k * 7), 1.6 + k * 0.9, 3, 530 + k) - 0.5)
        crack = np.maximum(crack, np.clip(1 - n / 0.012, 0, 1) * (1 - 0.25 * k))
    hm, br = craters(P, LAT, 10, 160, 540, 0.5)
    t = np.clip(h * 0.9 + hm * 0.4 + 0.1, 0, 1)
    col = ramp(t, [(0, (60, 112, 160)), (0.35, (118, 170, 208)), (0.65, (190, 222, 240)), (1, (240, 248, 252))])
    patch = np.clip((fbm(P, 3.2, 5, 550) - 0.55) * 6, 0, 1)
    col = col * (1 - patch[..., None] * 0.35) + np.array([0.52, 0.62, 0.7], np.float32) * patch[..., None] * 0.35
    col = col * (1 - crack[..., None] * 0.8) + np.array([0.28, 0.2, 0.18], np.float32) * crack[..., None] * 0.8
    col *= (0.9 + 0.2 * fbm(P, 20, 3, 560))[..., None]
    hh = h * 0.5 + hm * 0.5 - crack * 0.12
    nrm = normal_from_h(hh.astype(np.float32), 0.9, LAT)
    out_set(o, 'buzay', col, nrm, (512, 256))


GEN = dict(veyra=veyra, orrin=orrin, lira=lira, marzan=marzan, buzay=buzay)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for k in (sys.argv[2:] or list(GEN)):
        GEN[k](o); print('OK', k, flush=True)
