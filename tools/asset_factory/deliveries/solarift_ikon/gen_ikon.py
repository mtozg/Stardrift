"""Solarift uygulama ikonu — iki seçenek (A: altın yıldızlı A, B: koyu gradyan kare, beyaz A + altın yıldız + dünya ufku).
python gen_ikon.py  → A_{180,192,512}.png, B_{180,192,512}.png, apple-touch-icon_{A,B}.png (180), once_sonra.png
Yıldız: mevcut a8_i_logo.webp (kaynak_yildiz_logo.webp) emblemi ya da çizilen 5 köşeli altın yıldız."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
N = 2048


def vgrad(c0, c1, n=N):
    t = np.linspace(0, 1, n)[:, None, None]
    a = np.array(c0, float)[None, None]; b = np.array(c1, float)[None, None]
    return Image.fromarray((a * (1 - t) + b * t).repeat(n, 1).astype(np.uint8))


def radial(c_in, c_out, cx=0.5, cy=0.4, rad=0.8, n=N):
    y, x = np.mgrid[0:n, 0:n] / n
    r = np.clip(np.hypot(x - cx, y - cy) / rad, 0, 1)[..., None]
    return Image.fromarray((np.array(c_in) * (1 - r) + np.array(c_out) * r).astype(np.uint8))


def a_polys(cx, top, bot, w, th, bar_y, bar_th):
    """geometrik A: dış üçgen + iç üçgen (açıklık) + çapraz bar. Döndürür: dış poligon, açıklık poligonu, bar dikdörtgeni."""
    h = bot - top
    outer = [(cx, top), (cx + w / 2, bot), (cx + w / 2 - th * 1.25, bot), (cx, top + th * 1.9), (cx - w / 2 + th * 1.25, bot), (cx - w / 2, bot)]
    def xat(y, side):     # iç kenar x(y)
        t = (y - top) / h
        return cx + side * (w / 2 * t - th * 1.25 * t * 0 - th * 0.62 * (1.0))  # yaklaşık
    # bar
    y0, y1 = bar_y, bar_y + bar_th
    def edge(y, side): return cx + side * (w / 2 * ((y - top) / h) - th * 0.62)
    bar = [(edge(y0, -1), y0), (edge(y0, 1), y0), (edge(y1, 1), y1), (edge(y1, -1), y1)]
    return outer, bar


def star_pts(cx, cy, R, r=None, rot=-90):
    r = r or R * 0.4
    return [(cx + (R if i % 2 == 0 else r) * math.cos(math.radians(rot + i * 36)), cy + (R if i % 2 == 0 else r) * math.sin(math.radians(rot + i * 36))) for i in range(10)]


def gold_star(R, glow=True):
    S = int(R * 3.2)
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); c = S / 2
    if glow:
        g = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon(star_pts(c, c, R * 1.05), fill=(255, 170, 40, 255))
        g = g.filter(ImageFilter.GaussianBlur(R * 0.22)); im = Image.alpha_composite(im, g)
    d = ImageDraw.Draw(im); d.polygon(star_pts(c, c, R), fill=(255, 196, 70, 255))
    # kenar ışığı: iç yüzler (4 yüz ayrımı)
    for i in range(5):
        p = star_pts(c, c, R); q = star_pts(c, c, R * 0.4)
        a = p[2 * i]; b = p[(2 * i + 2) % 10]; m = q[2 * i + 1]
        d.polygon([a, m, (c, c)], fill=(255, 214, 110, 255) if i % 2 else (238, 164, 38, 255))
    return im


def steel_A(size_box, cx, top, bot, w, th, bar_y, bar_th, rim=True):
    outer, bar = a_polys(cx, top, bot, w, th, bar_y, bar_th)
    m = Image.new('L', (N, N), 0); d = ImageDraw.Draw(m); d.polygon(outer, fill=255); d.polygon(bar, fill=255)
    return m


def finish(img, name):
    for s in (180, 192, 512):
        img.convert('RGB').resize((s, s), Image.LANCZOS).save(f'{name}_{s}.png')
    img.convert('RGB').resize((180, 180), Image.LANCZOS).save(f'apple-touch-icon_{name}.png')


def make_A():
    bg = radial((26, 30, 52), (3, 5, 12), 0.5, 0.42, 0.85).convert('RGBA')
    cx, top, bot, w, th = N * 0.5, N * 0.17, N * 0.83, N * 0.60, N * 0.115
    m = steel_A(None, cx, top, bot, w, th, N * 0.60, N * 0.06)
    # altın dış hat (ışıma) + çelik dolgu
    glow = m.filter(ImageFilter.GaussianBlur(N * 0.012)); gl = Image.new('RGBA', (N, N), (255, 170, 40, 0)); gl.putalpha(glow.point(lambda v: min(255, v * 2)))
    bg = Image.alpha_composite(bg, gl)
    steel = vgrad((196, 202, 214), (92, 98, 112)).convert('RGBA'); steel.putalpha(m)
    bg = Image.alpha_composite(bg, steel)
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(25)))
    ed = Image.new('RGBA', (N, N), (255, 190, 60, 0)); ed.putalpha(edge); bg = Image.alpha_composite(bg, ed)
    star = gold_star(N * 0.105); bg.alpha_composite(star, (int(cx - star.width / 2), int(N * 0.50 - star.height / 2)))
    return bg


def make_B():
    bg = vgrad((12, 22, 58), (2, 3, 10)).convert('RGBA')
    # yıldız tozu
    rs = np.random.RandomState(5); d = ImageDraw.Draw(bg)
    for _ in range(140):
        x, y = rs.randint(0, N), rs.randint(0, int(N * 0.62)); v = rs.randint(120, 255); r = rs.choice([2, 2, 3, 4]); d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, min(255, v + 20), 255))
    # dünya ufku: büyük daire üstü, mavi atmosfer parıltısı
    cxp, cyp, R = N * 0.5, N * 1.42, N * 0.78
    glow = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([cxp - R * 1.04, cyp - R * 1.04, cxp + R * 1.04, cyp + R * 1.04], fill=(70, 140, 255, 255))
    glow = glow.filter(ImageFilter.GaussianBlur(N * 0.03)); bg = Image.alpha_composite(bg, glow)
    pl = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ImageDraw.Draw(pl).ellipse([cxp - R, cyp - R, cxp + R, cyp + R], fill=(8, 14, 34, 255))
    # gün ışığı kenarı
    rim = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ImageDraw.Draw(rim).ellipse([cxp - R, cyp - R, cxp + R, cyp + R], outline=(150, 205, 255, 255), width=int(N * 0.006))
    bg = Image.alpha_composite(bg, pl); bg = Image.alpha_composite(bg, rim.filter(ImageFilter.GaussianBlur(2)))
    cx, top, bot, w, th = N * 0.5, N * 0.15, N * 0.66, N * 0.46, N * 0.09
    m = steel_A(None, cx, top, bot, w, th, N * 0.50, N * 0.05)
    wa = Image.new('RGBA', (N, N), (255, 255, 255, 0)); wa.putalpha(m); bg = Image.alpha_composite(bg, wa)
    star = gold_star(N * 0.085); bg.alpha_composite(star, (int(N * 0.72 - star.width / 2), int(N * 0.20 - star.height / 2)))
    return bg


A, B = make_A(), make_B()
finish(A, 'A'); finish(B, 'B')
cur = Image.open('/home/user/Stardrift/assets/img/app_512.png').convert('RGB')
sheet = Image.new('RGB', (512 * 3 + 40, 512 + 40), (24, 24, 24))
for i, im in enumerate((cur, A.convert('RGB').resize((512, 512), Image.LANCZOS), B.convert('RGB').resize((512, 512), Image.LANCZOS))):
    sheet.paste(im, (10 + i * 522, 20))
sheet.save('once_sonra.png')
