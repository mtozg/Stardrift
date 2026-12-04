"""Gezegen dokuları v2 (Lira yöntemi: ressam haritası korunur + prosedürel ince ayrıntı + normal). Eski dosyalar silinmez; çıktı tex_v2/ (*_v2).
python gen_v2.py <çıktı> [veyra|marzan|buzay|orrin ...]   Çıktı: <ad>_albedo_hd_v2.webp (2048x1024), <ad>_albedo_std_v2.webp (1024x512), <ad>_normal_{std,hd}_v2.webp"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_planets as G
A = '/tmp/gezuret/assets/img/'; o = sys.argv[1]; os.makedirs(o, exist_ok=True)
want = sys.argv[2:] or ['veyra', 'marzan', 'buzay', 'orrin']
W, H = 2048, 1024
LON, LAT, P = G.grid(W, H)


def load(f):
    return Image.open(A + f).convert('RGB').resize((W, H), Image.LANCZOS)


def sharpen(im, r=2.0, pct=90):
    return im.filter(ImageFilter.UnsharpMask(radius=r, percent=pct, threshold=2))


def lum(a): return a @ np.array([0.30, 0.55, 0.15], np.float32)


def bil(img, x, y):
    h, w = img.shape[:2]
    x = np.mod(x, w); y = np.clip(y, 0, h - 1.001)
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    x1 = (x0 + 1) % w; y1 = y0 + 1
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x1] * fx * (1 - fy) + img[y1, x0] * (1 - fx) * fy + img[y1, x1] * fx * fy)


def save(name, alb, h):
    im = Image.fromarray((np.clip(alb, 0, 1) * 255).astype(np.uint8))
    im.save(f'{o}/{name}_albedo_hd_v2.webp', 'WEBP', quality=88, method=5)
    im.resize((1024, 512), Image.LANCZOS).save(f'{o}/{name}_albedo_std_v2.webp', 'WEBP', quality=86, method=5)
    if h is not None:
        ST = {'veyra': 0.07, 'marzan': 0.12, 'buzay': 0.07}[name]
        if h is not None: h = np.array(Image.fromarray(((h - h.min()) / (np.ptp(h) + 1e-6) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6 if name != 'marzan' else 0.8))).astype(np.float32) / 255.0
        for tag, size, st in (('hd', (2048, 1024), ST), ('std', (1024, 512) if name == 'veyra' else (512, 256), ST * 0.8)):
            hh = np.array(Image.fromarray(((h - h.min()) / (np.ptp(h) + 1e-6) * 255).astype(np.uint8)).resize(size, Image.LANCZOS)).astype(np.float32) / 255.0
            la = np.linspace(-np.pi / 2, np.pi / 2, size[1])[:, None] * np.ones((1, size[0]))
            n = G.normal_from_h(hh, st, la)
            Image.fromarray((np.clip(n, 0, 1) * 255).astype(np.uint8)).save(f'{o}/{name}_normal_{tag}_v2.webp', 'WEBP', quality=90, method=5)


def veyra():
    im = sharpen(load('pmap_0.webp'), 2.2, 110); a = np.array(im).astype(np.float32) / 255
    water = np.clip((a[..., 2] - a[..., 0] - 0.03) * 7, 0, 1)[..., None]
    fine = G.fbm(P, 45, 6, 101); mid = G.fbm(P, 14, 5, 102); mnt = G.ridged(P, 18, 5, 103)
    land = 1 + 0.55 * (fine - 0.5) + 0.35 * (mid - 0.5) - 0.28 * np.clip(mnt - 0.45, 0, 1)
    sea = 1 + 0.10 * (G.fbm(P, 9, 4, 104) - 0.5)
    k = (land[..., None] * (1 - water) + sea[..., None] * water)
    alb = a * k
    alb[..., 1] += (1 - water[..., 0]) * 0.02 * (mid - 0.5)          # kara: hafif yeşil-kahve dalgalanma
    h = lum(a) * (1 - water[..., 0]) * 0.6 + (1 - water[..., 0]) * (0.5 * mnt + 0.25 * fine) + 0.25 * water[..., 0]
    save('veyra', alb, h)


def marzan():
    im = sharpen(load('pmap_mars.webp'), 2.0, 120); a = np.array(im).astype(np.float32) / 255
    grain = G.fbm(P, 70, 6, 111); streak = G.ridged(G.warp(P, 6, 0.4, 112), 22, 5, 113); mid = G.fbm(P, 16, 5, 114)
    hm, br = G.craters(P, LAT, 24, 700, 115, 0.5)
    k = 1 + 0.50 * (grain - 0.5) + 0.30 * (mid - 0.5) - 0.22 * np.clip(streak - 0.5, 0, 1) + 0.9 * br - 0.35 * np.clip(-hm, 0, 1)
    alb = a * k[..., None]
    alb[..., 0] += 0.025 * (mid - 0.5); alb[..., 2] -= 0.015 * (mid - 0.5)                # dem-rengi ve soluk dalgalanma
    h = lum(a) * 0.5 + hm * 0.9 + 0.2 * mid + 0.15 * grain
    save('marzan', alb, h)


def buzay():
    im = sharpen(load('pmap_buzay.webp'), 2.0, 100); a = np.array(im).astype(np.float32) / 255
    crack = np.clip(G.ridged(G.warp(P, 5, 0.5, 121), 20, 5, 122) - 0.62, 0, 1) * 3.0           # ince çatlak ağı
    grain = G.fbm(P, 90, 5, 123); frost = G.fbm(P, 6, 5, 124); hm, br = G.craters(P, LAT, 14, 350, 125, 0.4)
    alb = a * (1 + 0.18 * (grain - 0.5) + 0.20 * (frost - 0.5) + 0.5 * br)[..., None]
    alb = alb * (1 - 0.20 * np.clip(crack, 0, 1))[..., None] * np.array([0.95, 1.0, 1.04])    # çatlaklar koyu-mavi
    alb = alb + 0.05 * np.clip(-hm, 0, 1)[..., None] * np.array([0.5, 0.8, 1.0])
    h = lum(a) * 0.4 + hm * 0.8 - 0.5 * np.clip(crack, 0, 1) + 0.1 * grain
    save('buzay', alb, h)


def orrin():
    im = sharpen(load('env_giant.webp'), 2.0, 80); a = np.array(im).astype(np.float32) / 255
    # bant türbülansı: yatay yer değiştirme (jet akışı), enlemle hızlı, boylamda yavaş değişen gürültü
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lat = (yy / H - 0.5) * np.pi
    Q = np.stack([np.cos(LON) * 2.5, np.sin(LON) * 2.5, lat * 9.0], -1).astype(np.float32)
    dx = (G.fbm(Q, 1.0, 5, 131) - 0.5) * 70.0 * (0.4 + np.abs(np.sin(lat * 6.5)))
    dy = (G.fbm(Q + 7.3, 1.2, 4, 132) - 0.5) * 7.0
    d = bil(a, xx + dx, yy + dy)
    grain = G.fbm(np.stack([np.cos(LON) * 6, np.sin(LON) * 6, lat * 60.0], -1).astype(np.float32), 1.0, 5, 133)
    d = d * (1 + 0.16 * (grain - 0.5))[..., None]
    # küçük girdaplar/fırtına lekeleri
    rs = np.random.RandomState(134)
    for _ in range(10):
        cx, cy = rs.uniform(0, W), rs.uniform(H * 0.25, H * 0.75); r = rs.uniform(14, 40)
        dxs = (xx - cx + W / 2) % W - W / 2; dys = (yy - cy) * 1.8
        rr = np.sqrt(dxs ** 2 + dys ** 2) / r; m = np.exp(-rr ** 2 * 1.6)[..., None]
        ang = np.arctan2(dys, dxs) + rr * 2.2; sw = 0.5 + 0.5 * np.sin(ang * 3)
        tint = np.array([1.08, 1.0, 0.82]) if rs.rand() < 0.5 else np.array([0.92, 0.95, 1.05])
        d = d * (1 - m * 0.55) + (d * tint * (0.85 + 0.3 * sw[..., None])) * m * 0.55 + d * m * 0.0
    save('orrin', d, None)


for n in want:
    {'veyra': veyra, 'marzan': marzan, 'buzay': buzay, 'orrin': orrin}[n](); print('ok', n, flush=True)
