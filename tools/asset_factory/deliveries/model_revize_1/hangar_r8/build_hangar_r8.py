"""Hangar koridoru r8: istasyon kimliği (renk + desen) kaplama varyantları.
Girdi : models/glb/hangar_koridor_<istasyon>.glb (r7, DEĞİŞMEZ; yalnız okunur)
Çıktı : <çıktı>/hangar_koridor_<istasyon>_r8.glb  (geometri, düğümler, UV, malzeme AYNI; yalnız 3 doku değişir)
Atlas 1024²: karo 0 (sol üst) = kapı çizimi (istasyonun kendi kapısı, dokunulmaz), karo 1 = duvar, karo 2 = zemin, karo 3 = tavan; karo 2 alt şeridi = uyarı bandı, karo 3 alt şeridi = armatür paneli (emissive).
UV kullanımı (hangar_build.py r7): u,v = 0.02 + 0.46*(frac)  -> karo içinde 20..491 px aralığı bir periyottur; desen bu aralığa periyodik çizilir, kenar boşlukları wrap ile doldurulur.
Kapı GLB'leri (hangar_kapi_*) yalnız karo 0'ı kullanır; DEĞİŞMEZ.
Kullanım: python build_hangar_r8.py <repo_kökü> <çıktı_klasörü>"""
import io, json, math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
T = 512
SY0, SY1 = int(T + 0.92 * T), int(T + 0.99 * T)       # r7 ile aynı şerit satırları (mutlak piksel)
M0 = 20                                               # periyodun karo içindeki başlangıcı
WI, HW, HF = 471, 471, 389                            # periyot boyutu: duvar 471x471, zemin/tavan 471x389
SS = 2                                                # süper örnekleme
STATIONS = ['demirhan', 'ice', 'kristal', 'kara', 'lonca']      # ankora: referans istasyon, r7 kaplaması AYNEN kalır (yeni dosya üretilmez)


def rng(seed): return np.random.RandomState(seed)


def canvas(w, h, rgb): return Image.new('RGB', (w * SS, h * SS), tuple(rgb))


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)


def grain(img, seed, amt=0.03):
    a = np.asarray(img).astype(np.float32)
    n = rng(seed).normal(0, amt * 255, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def finish(img, w, h, seed, amt=0.025):
    img = img.resize((w, h), Image.LANCZOS)
    return grain(img, seed, amt)


def rivet(d, x, y, r, dark, light):
    d.ellipse([x - r, y - r, x + r, y + r], fill=dark)
    d.ellipse([x - r * 0.7, y - r * 0.8, x + r * 0.5, y + r * 0.4], fill=light)


def streaks(img, seed, n, color, alpha, h_frac=1.0, vertical=True):
    r = rng(seed)
    W, H = img.size
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(n):
        x = r.randint(0, W)
        y0 = r.randint(0, int(H * 0.5)); ln = r.randint(int(H * 0.15), int(H * h_frac * 0.6))
        wd = r.randint(2, 7) * SS // 2
        d.rectangle([x, y0, x + wd, y0 + ln], fill=color + (int(alpha * r.uniform(0.4, 1.0)),))
    ov = ov.filter(ImageFilter.GaussianBlur(3 * SS))
    img.paste(ov, (0, 0), ov)


# ---------------------------------------------------------------- DEMİRHAN: oksitli ağır demir, çapraz (X) kirişli çerçeveler, iri perçin, turuncu ışık
def demirhan(kind, w, h):
    base = {'wall': (122, 78, 52), 'floor': (84, 62, 48), 'ceil': (104, 72, 54)}[kind]
    im = canvas(w, h, base); d = ImageDraw.Draw(im)
    W, H = w * SS, h * SS
    seam, beam, edge = (38, 24, 18), (62, 40, 30), (160, 108, 72)
    if kind == 'wall':
        d.rectangle([14 * SS, 14 * SS, W - 14 * SS, H - 14 * SS], fill=shade(base, 1.08))
        for (x0, y0, x1, y1) in ((14 * SS, 14 * SS, W - 14 * SS, H - 14 * SS),):
            for (a, b, c, e) in ((x0, y0, x1, y1), (x0, y1, x1, y0)):
                d.line([a, b, c, e], fill=beam, width=26 * SS)
                d.line([a, b - 9 * SS, c, e - 9 * SS], fill=edge, width=3 * SS)
        for (x, y) in ((14, 14), (w - 14, 14), (14, h - 14), (w - 14, h - 14), (w // 2, h // 2)):
            for k in range(4):
                a = k * math.pi / 2
                rivet(d, (x + 20 * math.cos(a)) * SS, (y + 20 * math.sin(a)) * SS, 5 * SS, (30, 20, 16), (190, 140, 100))
            rivet(d, x * SS, y * SS, 9 * SS, (30, 20, 16), (200, 150, 110))
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=12 * SS)
        d.rectangle([12 * SS, 12 * SS, W - 12 * SS, H - 12 * SS], outline=shade(base, 0.6), width=3 * SS)
        streaks(im, 11, 22, (150, 74, 30), 120)
        g = Image.linear_gradient('L').resize((W, H)); sh = Image.new('RGB', (W, H), (18, 12, 10))
        im = Image.composite(sh, im, g.point(lambda v: int(max(0, v - 150) * 1.0)))
    elif kind == 'floor':      # elmas tırtıklı (tread) levha
        step = 34
        for j in range(0, h // step + 2):
            for i in range(0, w // step + 2):
                cx, cy = i * step + (step // 2 if j % 2 else 0), j * step
                ang = math.pi / 4 if (i + j) % 2 else -math.pi / 4
                dx, dy = math.cos(ang) * 11, math.sin(ang) * 11
                d.line([(cx - dx) * SS, (cy - dy) * SS, (cx + dx) * SS, (cy + dy) * SS], fill=(120, 92, 72), width=5 * SS)
                d.line([(cx - dx) * SS, (cy - dy + 2) * SS, (cx + dx) * SS, (cy + dy + 2) * SS], fill=(40, 28, 22), width=2 * SS)
        for k in (0, 1):
            d.line([0, (k * h // 2) * SS, W, (k * h // 2) * SS], fill=seam, width=8 * SS)
            d.line([(k * w // 2) * SS, 0, (k * w // 2) * SS, H], fill=seam, width=8 * SS)
    else:                       # ağır I-kiriş kaburgaları
        for y in (h // 4, 3 * h // 4):
            d.rectangle([0, (y - 26) * SS, W, (y + 26) * SS], fill=(58, 38, 30))
            d.rectangle([0, (y - 26) * SS, W, (y - 20) * SS], fill=(150, 104, 72))
            d.rectangle([0, (y + 20) * SS, W, (y + 26) * SS], fill=(28, 18, 14))
            for x in range(18, w, 52):
                rivet(d, x * SS, y * SS, 5 * SS, (26, 18, 14), (180, 132, 96))
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=10 * SS)
        streaks(im, 12, 14, (140, 70, 30), 90)
    return finish(im, w, h, 101 + len(kind))


# ---------------------------------------------------------------- BUZUL (ice): beyaz-mavi, düz oluklu (flüt) paneller, kırağı, camgöbeği şerit
def ice(kind, w, h):
    base = {'wall': (152, 178, 206), 'floor': (112, 134, 160), 'ceil': (190, 210, 230)}[kind]
    im = canvas(w, h, base); d = ImageDraw.Draw(im)
    W, H = w * SS, h * SS
    seam = (44, 62, 88)
    if kind == 'wall':
        n = 3
        fw = W // n
        for i in range(n):          # yuvarlatılmış flüt: ortası açık, kenarı koyu
            for x in range(fw):
                t = abs((x / fw) - 0.5) * 2
                c = shade(base, 1.12 - 0.34 * t ** 2)
                d.line([i * fw + x, 8 * SS, i * fw + x, H - 8 * SS], fill=c)
            d.line([i * fw, 0, i * fw, H], fill=seam, width=5 * SS)
        d.rectangle([0, 0, W, 30 * SS], fill=(206, 228, 244)); d.rectangle([0, H - 40 * SS, W, H], fill=(206, 228, 244))
        d.rectangle([0, 30 * SS, W, 34 * SS], fill=(90, 190, 240)); d.rectangle([0, H - 44 * SS, W, H - 40 * SS], fill=(90, 190, 240))
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=8 * SS)
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)      # kırağı: alt kısımda beyaz bulut
        r = rng(31)
        for _ in range(90):
            x, y = r.randint(0, W), r.randint(int(H * 0.62), H); rr = r.randint(8, 34) * SS
            od.ellipse([x - rr, y - rr // 2, x + rr, y + rr // 2], fill=(235, 245, 255, r.randint(30, 80)))
        ov = ov.filter(ImageFilter.GaussianBlur(6 * SS)); im.paste(ov, (0, 0), ov)
    elif kind == 'floor':      # pürüzsüz soğuk levha, kaymaz nokta ızgarası
        for j in range(5, h, 22):
            for i in range(5, w, 22):
                d.ellipse([(i - 3) * SS, (j - 3) * SS, (i + 3) * SS, (j + 3) * SS], fill=(160, 188, 214))
        for k in (0, 1):
            d.line([0, (k * h // 2) * SS, W, (k * h // 2) * SS], fill=seam, width=6 * SS)
            d.line([(k * w // 2) * SS, 0, (k * w // 2) * SS, H], fill=seam, width=6 * SS)
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=8 * SS)
    else:                       # beyaz tavan, yuvarlak köşeli panel, camgöbeği ince çizgi
        pw, ph = W // 2, H // 2
        for j in range(2):
            for i in range(2):
                d.rounded_rectangle([i * pw + 14 * SS, j * ph + 14 * SS, (i + 1) * pw - 14 * SS, (j + 1) * ph - 14 * SS], radius=26 * SS, fill=shade(base, 1.06), outline=(150, 176, 204), width=3 * SS)
                d.line([i * pw + 40 * SS, j * ph + ph // 2, (i + 1) * pw - 40 * SS, j * ph + ph // 2], fill=(110, 200, 240), width=3 * SS)
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=8 * SS)
    return finish(im, w, h, 201 + len(kind), 0.018)


# ---------------------------------------------------------------- KRİSTAL: mor, baklava (eşkenar dörtgen) kristal ağı, ışıyan dikiş
def kristal(kind, w, h):
    base = {'wall': (120, 66, 116), 'floor': (62, 34, 66), 'ceil': (140, 82, 132)}[kind]
    im = canvas(w, h, base); d = ImageDraw.Draw(im)
    W, H = w * SS, h * SS
    r = rng(41)
    nx, ny = (4, 4) if kind == 'wall' else (4, 3)
    cw, ch = W / nx, H / ny
    line = (50, 20, 52)
    cents = []
    for jj in range(-1, ny + 1):
        for ii in range(-1, nx + 2):
            cents.append((ii * cw, (jj + 0.5) * ch)); cents.append(((ii + 0.5) * cw, jj * ch))
    for (cx, cy) in cents:        # eşkenar dörtgen kristal yüzleri (periyodik): üst yarı açık, alt yarı koyu
        tone = r.uniform(0.84, 1.16)
        d.polygon([(cx, cy - ch / 2), (cx + cw / 2, cy), (cx, cy + ch / 2), (cx - cw / 2, cy)], fill=shade(base, tone))
        d.polygon([(cx, cy - ch / 2), (cx + cw / 2, cy), (cx, cy), (cx - cw / 2, cy)], fill=shade(base, tone * 1.13))
    for i in range(-ny - 1, nx + ny + 2):         # dikiş çizgileri: iki eğik aile, aralık cw
        x0 = i * cw
        d.line([x0, 0, x0 + H * cw / ch, H], fill=line, width=4 * SS)
        d.line([x0, 0, x0 - H * cw / ch, H], fill=line, width=4 * SS)
    d.rectangle([0, 0, W - 1, H - 1], outline=(34, 12, 36), width=10 * SS)
    return finish(im, w, h, 301 + len(kind))


# ---------------------------------------------------------------- KARA LİMAN: kömür siyahı, balıksırtı (chevron) plaka, kırmızı bant, yama kaynak
def kara(kind, w, h):
    base = {'wall': (74, 68, 72), 'floor': (46, 42, 44), 'ceil': (66, 60, 62)}[kind]
    im = canvas(w, h, base); d = ImageDraw.Draw(im)
    W, H = w * SS, h * SS
    r = rng(51)
    seam = (18, 16, 18)
    red = (176, 38, 34)
    if kind == 'wall':
        rows, cols = 8, 4
        rh, cw = H / rows, W / cols
        for j in range(rows):
            for i in range(cols):
                x0, y0 = i * cw, j * rh
                off = cw * 0.35
                tone = r.uniform(0.86, 1.14)
                if (i + j) % 2:
                    pts = [(x0, y0 + off * 0.0), (x0 + cw, y0 + rh * 0.45), (x0 + cw, y0 + rh), (x0, y0 + rh * 0.55)]
                else:
                    pts = [(x0, y0 + rh * 0.45), (x0 + cw, y0), (x0 + cw, y0 + rh * 0.55), (x0, y0 + rh)]
                d.polygon(pts, fill=shade(base, tone), outline=seam)
                d.line(pts + [pts[0]], fill=seam, width=3 * SS)
        d.rectangle([0, int(H * 0.60), W, int(H * 0.69)], fill=red)               # kırmızı bant
        d.rectangle([0, int(H * 0.60), W, int(H * 0.60) + 3 * SS], fill=(40, 10, 10)); d.rectangle([0, int(H * 0.69) - 3 * SS, W, int(H * 0.69)], fill=(40, 10, 10))
        for k in range(8):          # şablon (stencil) çubukları
            d.rectangle([(30 + k * 16) * SS, int(H * 0.625), (36 + k * 16) * SS, int(H * 0.665)], fill=(30, 10, 10))
        for (px, py, pw, ph) in ((60, 70, 90, 64), (300, 150, 100, 70), (200, 340, 120, 60)):       # kaynaklı yama
            d.rectangle([px * SS, py * SS, (px + pw) * SS, (py + ph) * SS], fill=shade(base, 0.7), outline=(20, 18, 20), width=4 * SS)
            for (qx, qy) in ((px + 6, py + 6), (px + pw - 6, py + 6), (px + 6, py + ph - 6), (px + pw - 6, py + ph - 6)):
                d.ellipse([(qx - 3) * SS, (qy - 3) * SS, (qx + 3) * SS, (qy + 3) * SS], fill=(150, 140, 130))
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=10 * SS)
        streaks(im, 52, 24, (20, 14, 12), 130)
    elif kind == 'floor':      # ızgara (grating) levha + kırmızı kenar
        for j in range(0, h, 28):
            for i in range(0, w, 56):
                d.rectangle([(i + 6) * SS, (j + 6) * SS, (i + 50) * SS, (j + 22) * SS], fill=(22, 20, 22), outline=(86, 80, 84), width=2 * SS)
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=8 * SS)
        d.line([0, int(H * 0.5), W, int(H * 0.5)], fill=red, width=6 * SS)
    else:                       # tavan: koyu panel, ortada kırmızı çizgi, kafesli kablo kanalı
        for i in range(0, w, 118):
            d.line([i * SS, 0, i * SS, H], fill=seam, width=6 * SS)
        d.rectangle([0, int(H * 0.45), W, int(H * 0.55)], fill=(34, 30, 32)); d.line([0, int(H * 0.5), W, int(H * 0.5)], fill=red, width=5 * SS)
        for i in range(0, w, 24):
            d.line([i * SS, int(H * 0.45), (i + 12) * SS, int(H * 0.55)], fill=(80, 74, 78), width=2 * SS)
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=8 * SS)
    return finish(im, w, h, 401 + len(kind))


# ---------------------------------------------------------------- LONCA: krem-zeytin, yatay kuşaklar, altın/pirinç inci dizisi, dama zemin
def lonca(kind, w, h):
    base = {'wall': (150, 140, 106), 'floor': (92, 84, 60), 'ceil': (164, 152, 116)}[kind]
    im = canvas(w, h, base); d = ImageDraw.Draw(im)
    W, H = w * SS, h * SS
    gold, dgold, seam = (212, 168, 54), (120, 88, 24), (58, 50, 32)
    if kind == 'wall':
        n = 4
        bh = H / n
        for j in range(n):
            tone = 1.07 if j % 2 == 0 else 0.94
            d.rectangle([0, j * bh, W, (j + 1) * bh], fill=shade(base, tone))
            d.rectangle([0, j * bh + 6 * SS, W, j * bh + 11 * SS], fill=gold)                    # altın inlay çizgisi
            d.rectangle([0, j * bh + 11 * SS, W, j * bh + 13 * SS], fill=dgold)
            d.line([0, (j + 1) * bh, W, (j + 1) * bh], fill=seam, width=4 * SS)
            for i in range(0, w, 39):                                                            # elmas inci dizisi
                cx, cy = (i + 20) * SS, int(j * bh + bh * 0.55)
                d.polygon([(cx, cy - 9 * SS), (cx + 9 * SS, cy), (cx, cy + 9 * SS), (cx - 9 * SS, cy)], fill=gold, outline=dgold)
                d.polygon([(cx, cy - 4 * SS), (cx + 4 * SS, cy), (cx, cy + 4 * SS), (cx - 4 * SS, cy)], fill=shade(base, 0.8))
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=8 * SS)
    elif kind == 'floor':      # dama
        nx, ny = 6, 5
        cw, ch = W / nx, H / ny
        for j in range(ny):
            for i in range(nx):
                d.rectangle([i * cw, j * ch, (i + 1) * cw, (j + 1) * ch], fill=(138, 114, 58) if (i + j) % 2 else (70, 64, 46))
        for i in range(nx + 1):
            d.line([i * cw, 0, i * cw, H], fill=dgold, width=3 * SS)
        for j in range(ny + 1):
            d.line([0, j * ch, W, j * ch], fill=dgold, width=3 * SS)
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=8 * SS)
    else:                       # kasetli (coffer) tavan, altın kaburga
        nx, ny = 3, 2
        cw, ch = W / nx, H / ny
        for j in range(ny):
            for i in range(nx):
                d.rectangle([i * cw + 12 * SS, j * ch + 12 * SS, (i + 1) * cw - 12 * SS, (j + 1) * ch - 12 * SS], fill=shade(base, 1.08), outline=gold, width=4 * SS)
                d.rectangle([i * cw + 26 * SS, j * ch + 26 * SS, (i + 1) * cw - 26 * SS, (j + 1) * ch - 26 * SS], outline=dgold, width=2 * SS)
        d.rectangle([0, 0, W - 1, H - 1], outline=seam, width=8 * SS)
    return finish(im, w, h, 501 + len(kind), 0.02)


GEN = {'demirhan': demirhan, 'ice': ice, 'kristal': kristal, 'kara': kara, 'lonca': lonca}

# istasyon uyarı bandı (alt şerit) ve armatür paneli: renk çifti + biçim
HAZ = {'demirhan': ((238, 120, 22), 'slash'), 'ice': ((90, 190, 240), 'block'), 'kristal': ((236, 96, 168), 'diamond'), 'kara': ((206, 44, 38), 'chevron'), 'lonca': ((240, 192, 44), 'check')}
LIGHT = {'demirhan': (255, 170, 96), 'ice': (206, 240, 255), 'kristal': (255, 160, 200), 'kara': (255, 96, 76), 'lonca': (255, 224, 140)}
# karo 1-3 ve ORM çarpanları: (metal çarpanı, pürüzlülük kaydırma)
SURF = {'demirhan': (1.1, 0.04), 'ice': (0.5, -0.20), 'kristal': (0.9, -0.05), 'kara': (1.0, 0.06), 'lonca': (1.25, -0.02)}


def hazard_strip(st):
    col, shape = HAZ[st]
    hh = SY1 - SY0
    im = Image.new('RGB', (T * SS, hh * SS), (18, 18, 15)); d = ImageDraw.Draw(im)
    H = hh * SS
    if shape == 'slash':
        for k in range(-hh, T + hh, 2 * hh):
            d.polygon([(k * SS, H), ((k + hh) * SS, 0), ((k + hh * 3 // 2) * SS, 0), ((k + hh // 2) * SS, H)], fill=col)
    elif shape == 'block':
        for k in range(0, T, 44):
            d.rectangle([k * SS, 4 * SS, (k + 28) * SS, H - 4 * SS], fill=col)
            d.rectangle([(k + 30) * SS, 4 * SS, (k + 38) * SS, H - 4 * SS], fill=(214, 232, 246))
    elif shape == 'diamond':
        for k in range(0, T, hh * 2):
            cx = (k + hh) * SS
            d.polygon([(cx, 2 * SS), (cx + hh * SS * 0.9, H // 2), (cx, H - 2 * SS), (cx - hh * SS * 0.9, H // 2)], fill=col)
    elif shape == 'chevron':
        for k in range(-hh, T + hh, hh * 2):
            d.polygon([(k * SS, 0), ((k + hh // 2) * SS, 0), ((k + hh) * SS, H // 2), ((k + hh // 2) * SS, H), (k * SS, H), ((k + hh // 2) * SS, H // 2)], fill=col)
    else:      # check
        for k in range(0, T, 17):
            for q in range(2):
                if ((k // 17) + q) % 2 == 0:
                    d.rectangle([k * SS, q * (hh // 2) * SS, (k + 17) * SS, (q + 1) * (hh // 2) * SS], fill=col)
    d.rectangle([(T - 44) * SS, 0, T * SS, H], fill=(26, 24, 21))       # r7 ile aynı koyu işaret (iniş yastığı UV'si buraya bakar)
    return im.resize((T, hh), Image.LANCZOS)


def tile(arr, ox, oy, w, h):
    """periyodik desen (w x h) -> 512x512 karo: (M0, M0) konumuna yerleştir, kenarları wrap ile doldur"""
    pad = np.pad(arr, ((M0, T - M0 - h), (M0, T - M0 - w), (0, 0)), mode='wrap')
    return pad


def read_glb(p):
    b = open(p, 'rb').read()
    jl = struct.unpack_from('<I', b, 12)[0]
    j = json.loads(b[20:20 + jl]); o = 20 + jl
    bl = struct.unpack_from('<I', b, o)[0]
    return j, b[o + 8:o + 8 + bl]


def write_glb(p, j, binb):
    js = json.dumps(j, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    binb = bytes(binb) + b'\0' * (-len(binb) % 4)
    total = 12 + 8 + len(js) + 8 + len(binb)
    open(p, 'wb').write(struct.pack('<III', 0x46546C67, 2, total) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(binb), 0x004E4942) + binb)


def img_bytes(im, q):
    buf = io.BytesIO(); im.save(buf, 'WEBP', quality=q, method=6); return buf.getvalue()


def main():
    sheet = Image.new('RGB', (3 * 512, 2 * 512 * 1))
    report = {}
    for st in STATIONS:
        src = os.path.join(REPO, 'models', 'glb', 'hangar_koridor_%s.glb' % st)
        j, b = read_glb(src)
        imgs = {}
        for im in j['images']:
            bv = j['bufferViews'][im['bufferView']]
            imgs[im['name']] = Image.open(io.BytesIO(b[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGB')
        base, orm, emit = imgs['sd_hangar_base'].copy(), imgs['sd_hangar_orm'].copy(), imgs['sd_hangar_emit'].copy()
        if st in GEN:
            g = GEN[st]
            wall = np.asarray(g('wall', WI, HW)); floor = np.asarray(g('floor', WI, HF)); ceil = np.asarray(g('ceil', WI, HF))
            base.paste(Image.fromarray(tile(wall, 0, 0, WI, HW)), (T, 0))
            base.paste(Image.fromarray(tile(floor, 0, 0, WI, HF)), (0, T))
            base.paste(Image.fromarray(tile(ceil, 0, 0, WI, HF)), (T, T))
            base.paste(hazard_strip(st), (0, SY0))
            lc = LIGHT[st]
            lit = Image.new('RGB', (T, SY1 - SY0), lc); ld = ImageDraw.Draw(lit)
            ld.rectangle([0, 0, T - 1, 3], fill=shade(lc, 0.5)); ld.rectangle([0, SY1 - SY0 - 4, T - 1, SY1 - SY0 - 1], fill=shade(lc, 0.5))
            base.paste(lit, (T, SY0))
            # ORM (512): R=AO, G=pürüzlülük, B=metaliklik; r7 formülü + istasyon çarpanı
            a = np.asarray(base.resize((512, 512), Image.LANCZOS)).astype(np.float32) / 255.0
            lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
            mx, mn = a.max(-1), a.min(-1)
            sat = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
            mk, rk = SURF[st]
            metal = np.clip((0.55 - sat) * 1.4, 0, 1) * np.clip((lum - 0.12) * 4, 0, 1) * 0.55 * mk
            if st == 'lonca':      # altın şeritler: metal
                metal = np.maximum(metal, ((sat > 0.5) & (lum > 0.45)).astype(np.float32) * 0.75)
            rough = np.clip(0.80 - 0.34 * lum + 0.12 * sat + rk, 0.25, 0.95)
            o2 = np.asarray(orm).astype(np.float32) / 255.0
            o2[256:, :, :] = np.stack([np.ones_like(rough), rough, metal], -1)[256:, :, :]         # alt yarı: zemin + tavan + şerit
            o2[:256, 256:, :] = np.stack([np.ones_like(rough), rough, metal], -1)[:256, 256:, :]   # sağ üst: duvar
            orm = Image.fromarray((np.clip(o2, 0, 1) * 255).astype(np.uint8))
            # emissive (512): kapı karosu aynen; armatür paneli istasyon ışık rengi; destek: ince vurgu çizgisi (düşük)
            e = np.asarray(emit).astype(np.float32)
            e[SY0 // 2:SY1 // 2, T // 2:] = np.array(lc, np.float32)
            emit = Image.fromarray(np.clip(e, 0, 255).astype(np.uint8))
        # GLB: yalnız 3 görüntü değişir
        enc = {'sd_hangar_base': img_bytes(base, 88), 'sd_hangar_orm': img_bytes(orm, 92), 'sd_hangar_emit': img_bytes(emit, 88)}
        views = []
        imgv = {im['bufferView']: im['name'] for im in j['images']}
        newbin = bytearray()
        for i, bv in enumerate(j['bufferViews']):
            while len(newbin) % 4:
                newbin.append(0)
            o = bv.get('byteOffset', 0)
            data = enc[imgv[i]] if i in imgv else b[o:o + bv['byteLength']]
            bv['byteOffset'] = len(newbin); bv['byteLength'] = len(data)
            newbin += data
        j['buffers'][0]['byteLength'] = len(newbin)
        dst = os.path.join(OUT, 'hangar_koridor_%s_r8.glb' % st)
        write_glb(dst, j, newbin)
        report[st] = {'bytes': os.path.getsize(dst), 'base': base.size, 'orm': orm.size, 'emit': emit.size}
        base.save(os.path.join(OUT, 'atlas_%s_r8.png' % st))
    json.dump(report, open(os.path.join(OUT, 'build_report.json'), 'w'), indent=1)
    print(json.dumps(report))


main()
