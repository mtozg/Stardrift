"""Gökyüzü panoraması + sis sprite'ları (Asset Factory). python gen_sky_fog.py <çıktı> [sky|fog]
Panorama: seamless eşdikdörtgen, galaktik bant + toz şeritleri + emisyon bölgeleri + yıldız alanı (4096x2048 masaüstü, 2048x1024 mobil).
Sis: 512x512 siyah zeminli (additive) bulut sprite'ları, 6 palet."""
import os, sys, math
import numpy as np
from PIL import Image
import noise_lib as G

out = sys.argv[1]; what = sys.argv[2:] or ['sky', 'fog']
os.makedirs(out, exist_ok=True)


def sky(w, h, name):
    LON, LAT, P = G.grid(w, h)
    # galaktik düzlem: normal n, bant enlemi b = asin(P·n)
    n = np.array([0.30, 0.82, 0.48]); n /= np.linalg.norm(n)
    b = np.arcsin(np.clip(P @ n, -1, 1))
    q = G.warp(P, 1.6, 0.55, 11)
    band = np.exp(-(b / 0.30) ** 2) * (0.35 + 0.9 * G.fbm(q, 2.2, 6, 3))
    core = np.exp(-(b / 0.11) ** 2) * G.fbm(q, 4.0, 5, 8)
    lum = 0.55 * band + 0.55 * core
    dust = G.ridged(G.warp(P, 3.0, 0.5, 21), 3.2, 5, 5)            # toz şeritleri (parlaklığı keser)
    dmask = np.clip((dust - 0.42) * 2.6, 0, 1) * np.exp(-(b / 0.22) ** 2)
    lum = lum * (1 - 0.85 * dmask)
    # renk: bant merkezi sıcak krem-mavi, kenarları mavi-mor; emisyon bölgeleri (kırmızı/pembe + mavi yansıma)
    em = np.clip((G.fbm(G.warp(P, 2.4, 0.6, 31), 3.0, 5, 41) - 0.58) * 4.5, 0, 1) * np.exp(-(b / 0.35) ** 2)
    rf = np.clip((G.fbm(G.warp(P, 2.0, 0.6, 51), 3.4, 5, 61) - 0.60) * 4.0, 0, 1) * np.exp(-(b / 0.4) ** 2)
    base = np.stack([0.060 + 0 * b, 0.075 + 0 * b, 0.140 + 0 * b], -1)                      # derin mavi zemin
    col = np.stack([0.58, 0.62, 0.84], -1)[None, None] * lum[..., None]
    col = col + em[..., None] * np.array([0.55, 0.10, 0.17]) * 0.55 * (1 - 0.6 * dmask[..., None])
    col = col + rf[..., None] * np.array([0.12, 0.28, 0.60]) * 0.55
    col = col + G.fbm(P, 1.1, 4, 71)[..., None] * np.array([0.020, 0.026, 0.052])         # bant dışı hafif bulutsu
    img = base * 0.35 + col * 0.36
    # yıldızlar
    rs = np.random.RandomState(3)
    ns = int(w * h * 0.0065)
    xs = rs.randint(0, w, ns); ys = (np.arccos(1 - 2 * rs.rand(ns)) / np.pi * h).astype(int).clip(0, h - 1)    # küre-düzgün dağılım
    mag = rs.pareto(2.2, ns) + 0.15
    dens = np.exp(-(b[ys, xs] / 0.45) ** 2) * 0.5 + 0.5
    keep = rs.rand(ns) < dens
    xs, ys, mag = xs[keep], ys[keep], np.clip(mag[keep], 0.15, 6)
    T = rs.rand(len(xs))
    tc = np.where(T[:, None] < 0.5, np.array([0.85, 0.92, 1.0]), np.where(T[:, None] < 0.85, np.array([1.0, 0.97, 0.9]), np.array([1.0, 0.72, 0.55])))
    star = np.zeros((h, w, 3), np.float32)
    for x, y, m, c in zip(xs, ys, mag, tc):
        v = c * min(m * 0.17, 1.0)
        star[y, x] += v
        if m > 1.2:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                star[(y + dy) % h, (x + dx) % w] += v * 0.35
        if m > 3.5:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                star[(y + dy) % h, (x + dx) % w] += v * 0.12
    img = img + star * 0.9
    Image.fromarray((np.clip(img, 0, 1) ** 1.0 * 255).astype(np.uint8)).save(os.path.join(out, name), quality=90, method=6)
    return img


def fog(idx, name, stops, seed):
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); u = (xx / S - 0.5) * 2; v = (yy / S - 0.5) * 2
    r = np.sqrt(u * u + v * v)
    P = np.stack([u * 1.6, v * 1.6, np.full_like(u, seed * 0.37)], -1)
    Pw = G.warp(P, 1.3, 0.9, seed)
    d = G.fbm(Pw, 1.7, 6, seed + 3)
    d2 = G.ridged(Pw, 2.4, 4, seed + 9)
    dens = (0.65 * d + 0.35 * d2)
    fall = np.clip(1 - r / (0.82 + 0.12 * G.fbm(P, 1.5, 3, seed + 4)), 0, 1) ** 1.3          # kenarda sıfıra iner (kare sınır görünmez)
    a = np.clip((dens - 0.27) * 3.0, 0, 1) * fall
    c = G.ramp(dens, stops)
    rgb = c * a[..., None]
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, name), quality=88, method=6)
    return rgb


if 'sky' in what:
    sky(4096, 2048, 'sky_hd_4096.webp'); sky(2048, 1024, 'sky_std_2048.webp')
if 'fog' in what:
    pal = [('mavi_gri', [(0, (40, 60, 80)), (0.5, (110, 140, 165)), (1, (200, 220, 235))]),
           ('kehribar', [(0, (70, 40, 20)), (0.5, (180, 120, 60)), (1, (240, 200, 130))]),
           ('gul_mor', [(0, (70, 30, 60)), (0.5, (190, 90, 130)), (1, (170, 150, 230))]),
           ('zumrut', [(0, (15, 55, 35)), (0.5, (60, 160, 100)), (1, (170, 235, 190))]),
           ('kizil', [(0, (70, 12, 10)), (0.5, (190, 50, 35)), (1, (255, 170, 110))]),
           ('buz_cam', [(0, (20, 70, 90)), (0.5, (80, 190, 210)), (1, (215, 250, 255))])]
    for i, (n, st) in enumerate(pal):
        fog(i, f'sis_{i:02d}_{n}.webp', st, 100 + i * 17)
