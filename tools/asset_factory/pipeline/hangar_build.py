"""Hangar giriş koridoru modülü + kapı (6 istasyon). Mevcut sanat dili: kapı = oyundaki xdoor_<istasyon> çizimi, koridor = prosedürel gri-çelik panel.
r8 (Mehmet: "hangarlar çok basit; sade ve düzenli ama her istasyonun rengi ve deseni farklı"): ortak hangar dili korunur (aynı ölçü, aynı kompozisyon,
aynı düğüm adları ve kapı kayma sözleşmesi); her istasyonun KİMLİĞİ = renk paleti + duvar paneli deseni + zemin kenar şeridi deseni + duvar frizi deseni
+ tavan armatür düzeni/rengi + kaburga/kiriş stili. Hepsi doku (tek atlas) ve küçük kutu geometrisidir: oyun kodunda değişiklik gerekmez (aynı dosya adları).
Ölçüler oyun koduyla aynı: OW=9, OH=5,2, segment uzunluğu XSEG=7,6 (koridor 6 segment).
Çıktı: hangar_koridor_<ist>.glb (1 modül), hangar_kapi_<ist>.glb. Eksen: oyun uzayı, koridor boyu +Z, yukarı +Y; birim = oyun birimi.
Kullanım: python pipeline/hangar_build.py <çıktı_klasörü> [ankora|demirhan|ice|kristal|kara|lonca]"""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFilter
from core import geo, export, bake as B, glbpack, render as R

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
out = sys.argv[1]
ST = sys.argv[2] if len(sys.argv) > 2 else 'ankora'      # istasyon: ankora, demirhan, ice, kara, kristal, lonca
os.makedirs(out, exist_ok=True)
IC = len(sys.argv) > 3 and sys.argv[3] == 'ic'      # iç hangar kabuğu + iç kapı (Parti 2 / I3)
OW, OH, XSEG = 9.0, 5.2, (15.0 if IC else 7.6)
L = XSEG
TEX = 1024
T = TEX // 2      # 4 karo 512²: 0 kapı, 1 duvar, 2 zemin, 3 tavan
t_start = time.time()

# ------------------------------------------------------------------ istasyon kimliği
# duvar/zemin/tavan ana tonları (sRGB), vurgu (şerit/friz/armatür sınırı), armatür ışık rengi, doygunluk çarpanı
PAL = {
    'ankora':   dict(wall=(118, 124, 130), floor=(62, 66, 70), ceil=(96, 102, 108), acc=(232, 178, 22), light=(255, 236, 190), sat=0.9),
    'demirhan': dict(wall=(150, 108, 80), floor=(78, 58, 46), ceil=(116, 84, 64), acc=(242, 112, 24), light=(255, 188, 118), sat=1.7),
    'ice':      dict(wall=(116, 146, 178), floor=(60, 76, 96), ceil=(104, 128, 156), acc=(70, 205, 248), light=(215, 242, 255), sat=1.7),
    'kristal':  dict(wall=(142, 100, 140), floor=(74, 54, 80), ceil=(114, 84, 120), acc=(238, 64, 150), light=(255, 196, 232), sat=1.9),
    'kara':     dict(wall=(86, 74, 76), floor=(46, 38, 40), ceil=(64, 54, 56), acc=(228, 40, 36), light=(255, 128, 108), sat=1.5),
    'lonca':    dict(wall=(152, 138, 92), floor=(84, 74, 48), ceil=(124, 112, 76), acc=(242, 190, 40), light=(255, 232, 158), sat=1.8),
}
# desen anahtarları: friz/zemin şeridi motifi, kesikli çizgi (periyot sayısı, doluluk), duvar paneli, zemin deseni
KIM = {
    'ankora':   dict(motif='hazard',  dash=(12, 0.60), wall='plates',  floor='plain',   rib=(0.16, 0.10), rib2=None,          beams=(2, 0.12, 0.14), lights='twin'),
    'demirhan': dict(motif='chevron', dash=(14, 0.55), wall='xbrace',  floor='tread',   rib=(0.34, 0.16), rib2=None,          beams=(2, 0.22, 0.30), lights='wide'),
    'ice':      dict(motif='capsule', dash=(30, 0.28), wall='slats',   floor='grid',    rib=(0.06, 0.07), rib2=(0.14, 0.06),  beams=(0, 0.0, 0.0),   lights='center'),
    'kristal':  dict(motif='diamond', dash=(20, 0.35), wall='facets',  floor='hatch',   rib=(0.12, 0.10), rib2=(0.30, 0.05),  beams=(3, 0.10, 0.12), lights='stagger'),
    'kara':     dict(motif='cross',   dash=(9, 0.80),  wall='louver',  floor='dots',    rib=(0.10, 0.22), rib2=None,          beams=(2, 0.16, 0.18), lights='sparse'),
    'lonca':    dict(motif='checker', dash=(16, 0.72), wall='inlay',   floor='pinstripe', rib=(0.22, 0.06), rib2=None,        beams=(2, 0.10, 0.12), lights='cross'),
}
P = PAL.get(ST, PAL['ankora'])
K = KIM.get(ST, KIM['ankora'])
ACC, LIGHTC = P['acc'], P['light']

# ------------------------------------------------------------------ atlas yerleşimi (piksel)
SY0, SY1 = int(T + 0.92 * T), int(T + 0.99 * T)      # zemin kenar şeridi satırları (sol alt karo, 35 px)
HH = SY1 - SY0
FX0, FGW = 4, 448                                    # zemin şeridi: x aralığı (sağ uçta 44 px koyu zemin bloğu var)
DY0, DY1 = 926, 948                                  # kesikli kılavuz çizgi satırı (sol alt karo; zemin dokusu 922'de biter)
FY0, FY1 = 926, 980                                  # duvar frizi satırı (sağ alt karo, 54 px)
FRX0, FRGW = T + 16, 480                             # friz x aralığı
DX0, DGW = 4, 504


def tint(rgb, k):
    return tuple(int(max(0, min(255, c * k))) for c in rgb)


# ------------------------------------------------------------------ dokular
def steel_tile(seed, base_rgb, plates=(4, 3), dark=0.55, sat=1.0, vdiv=None):
    """sade gri-çelik panel dokusu: ince panel dikişi, perçin, hafif çizik; bakır/lif YOK"""
    rng = np.random.RandomState(seed)
    n = T
    img = np.ones((n, n, 3), np.float32) * np.array(base_rgb, np.float32) / 255.0
    px, py = n // plates[0], n // plates[1]
    for j in range(plates[1]):
        for i in range(plates[0]):
            tone = 1.0 + rng.uniform(-0.07, 0.07)
            if rng.rand() < 0.22:
                tone *= dark
            img[j * py:(j + 1) * py, i * px:(i + 1) * px] *= tone
    for i in range(plates[0] + 1):
        x = min(i * px, n - 1); img[:, max(0, x - 1):x + 2] *= 0.35
    for j in range(plates[1] + 1):
        y = min(j * py, n - 1); img[max(0, y - 1):y + 2, :] *= 0.35
    for j in range(plates[1]):
        for i in range(plates[0]):
            for dx, dy in ((9, 9), (px - 10, 9), (9, py - 10), (px - 10, py - 10)):
                cx, cy = i * px + dx, j * py + dy
                img[cy - 2:cy + 3, cx - 2:cx + 3] *= 0.6
                img[cy - 2:cy - 1, cx - 2:cx + 1] *= 1.5
    for _ in range(40):         # ince çizikler (yatay/dikey, nötr ton)
        if rng.rand() < 0.5:
            y = rng.randint(0, n); x0 = rng.randint(0, n - 60); img[y, x0:x0 + rng.randint(20, 60)] *= rng.uniform(0.75, 1.25)
        else:
            x = rng.randint(0, n); y0 = rng.randint(0, n - 60); img[y0:y0 + rng.randint(20, 60), x] *= rng.uniform(0.75, 1.25)
    img *= (1.0 + rng.normal(0, 0.012, (n, n, 1))).astype(np.float32)
    g = img.mean(-1, keepdims=True); img = g + (img - g) * sat
    return Image.fromarray((np.clip(img, 0, 255 / 255.0) * 255).astype(np.uint8))


def wall_tile():
    """duvar paneli (bir panel = bir karo): istasyonun deseni"""
    kind = K['wall']
    plates = {'plates': (4, 3), 'xbrace': (2, 2), 'slats': (8, 1), 'facets': (1, 1), 'louver': (1, 1), 'inlay': (3, 2)}[kind]
    im = steel_tile(1, P['wall'], plates, 0.55 if kind in ('plates', 'xbrace', 'inlay') else 0.9, P['sat'])
    a = np.array(im).astype(np.float32) / 255.0
    rng = np.random.RandomState(11)
    n = T
    acc = np.array(ACC, np.float32) / 255.0
    if kind == 'xbrace':      # ağır çapraz payanda + isli üst
        yy = np.linspace(0, 1, n)[:, None, None]
        a *= (0.72 + 0.28 * yy)
        pil = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(pil)
        for (x0, y0, x1, y1) in ((0, 0, n // 2, n // 2), (n // 2, 0, n, n // 2), (0, n // 2, n // 2, n), (n // 2, n // 2, n, n)):
            d.line([(x0 + 12, y0 + 12), (x1 - 12, y1 - 12)], fill=tint(P['wall'], 0.28), width=9)
            d.line([(x1 - 12, y0 + 12), (x0 + 12, y1 - 12)], fill=tint(P['wall'], 0.28), width=9)
            d.line([(x0 + 12, y0 + 12), (x1 - 12, y1 - 12)], fill=tint(ACC, 0.45), width=2)
        a = np.array(pil).astype(np.float32) / 255.0
    elif kind == 'slats':     # dikey ince lamel + soğuk ışık dikişleri + alt kırağı
        pil = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(pil)
        for i in range(8):
            x = i * (n // 8)
            d.line([(x + 4, 0), (x + 4, n)], fill=tint(P['wall'], 1.25), width=2)
        for x in (n // 4, 3 * n // 4):
            d.rectangle([x - 2, 40, x + 2, n - 40], fill=tint(ACC, 0.62))
        a = np.array(pil).astype(np.float32) / 255.0
        frost = np.clip((np.linspace(0, 1, n)[:, None, None] - 0.72) / 0.28, 0, 1) * (0.35 + 0.65 * rng.rand(n, n, 1))
        a = a * (1 - 0.45 * frost) + np.array([0.80, 0.90, 1.0], np.float32) * 0.45 * frost
    elif kind == 'facets':    # kristal yüzeyler: köşegen ve eksen çizgileriyle üçgen yüzler
        pil = Image.new('RGB', (n, n)); d = ImageDraw.Draw(pil)
        c = n // 2
        tris = [[(0, 0), (c, 0), (c, c)], [(c, 0), (n, 0), (c, c)], [(n, 0), (n, c), (c, c)], [(n, c), (n, n), (c, c)],
                [(n, n), (c, n), (c, c)], [(c, n), (0, n), (c, c)], [(0, n), (0, c), (c, c)], [(0, c), (0, 0), (c, c)]]
        for k, t in enumerate(tris):
            d.polygon(t, fill=tint(P['wall'], 0.78 + 0.07 * ((k * 5) % 7) / 3))
        for t in tris:
            d.line(t + [t[0]], fill=tint(P['wall'], 0.28), width=6)
            d.line(t + [t[0]], fill=tint(ACC, 0.40), width=1)
        a = np.array(pil).astype(np.float32) / 255.0 * (a.mean(-1, keepdims=True) / max(1e-3, a.mean())) * 1.0
    elif kind == 'louver':    # yatay jaluzi + kırmızı gösterge çentikleri
        pil = Image.new('RGB', (n, n)); d = ImageDraw.Draw(pil)
        ns = 14; sh = n // ns
        for i in range(ns):
            y = i * sh
            d.rectangle([0, y, n, y + sh - 6], fill=tint(P['wall'], 1.0 + 0.1 * (i % 2)))
            d.rectangle([0, y, n, y + 3], fill=tint(P['wall'], 1.35))
            d.rectangle([0, y + sh - 6, n, y + sh], fill=tint(P['wall'], 0.22))
        for i in (2, 6, 10):
            d.rectangle([n - 70, i * sh + 8, n - 22, i * sh + 14], fill=tint(ACC, 0.78))
        a = np.array(pil).astype(np.float32) / 255.0 * (0.9 + 0.2 * a.mean(-1, keepdims=True))
    elif kind == 'inlay':     # pirinç çerçeve ve baklava kakma
        pil = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(pil)
        for m_ in (22, 34):
            d.rectangle([m_, m_, n - m_, n - m_], outline=tint(ACC, 0.72 if m_ == 22 else 0.42), width=3)
        c = n // 2
        for r_ in (110, 80):
            d.polygon([(c, c - r_), (c + r_ * 0.75, c), (c, c + r_), (c - r_ * 0.75, c)], outline=tint(ACC, 0.7 if r_ == 110 else 0.4), width=3)
        a = np.array(pil).astype(np.float32) / 255.0
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def floor_tile():
    im = steel_tile(2, P['floor'], (3, 3), 0.7, P['sat'])
    pil = im.copy(); d = ImageDraw.Draw(pil); n = T
    kind = K['floor']
    f = P['floor']
    if kind == 'tread':        # elmas tırtıl
        for y in range(0, n, 22):
            for x in range(0, n, 22):
                xo = x + (11 if (y // 22) % 2 else 0)
                d.polygon([(xo, y + 3), (xo + 7, y + 11), (xo, y + 19), (xo - 7, y + 11)], fill=tint(f, 1.45))
    elif kind == 'grid':       # ince buzlu ızgara
        for k in range(0, n, 32):
            d.line([(k, 0), (k, n)], fill=tint(f, 1.35), width=1); d.line([(0, k), (n, k)], fill=tint(f, 1.35), width=1)
    elif kind == 'hatch':      # çapraz tarama
        for k in range(-n, n, 26):
            d.line([(k, 0), (k + n, n)], fill=tint(f, 1.38), width=1)
    elif kind == 'dots':       # nokta matrisi
        for y in range(13, n, 26):
            for x in range(13, n, 26):
                d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=tint(f, 0.45))
    elif kind == 'pinstripe':  # pirinç ince çizgi
        for x in range(0, n, 64):
            d.line([(x + 30, 0), (x + 30, n)], fill=tint(ACC, 0.34), width=2)
    return pil


def draw_motif(kind, draws, ox, cw, ch, m):
    """tek hücre: draws = [(ImageDraw, vurgu_rengi, oyuk_rengi), ...]; m = üst/alt boşluk oranı"""
    y0, y1 = m * ch, ch - m * ch
    hh = y1 - y0
    ym = (y0 + y1) / 2
    for d, a, k in draws:
        if kind == 'hazard':
            d.polygon([(ox, y1), (ox + cw / 2, y0), (ox + cw, y0), (ox + cw / 2, y1)], fill=a)
        elif kind == 'chevron':
            d.polygon([(ox + .10 * cw, y0), (ox + .45 * cw, y0), (ox + .90 * cw, ym), (ox + .45 * cw, y1), (ox + .10 * cw, y1), (ox + .55 * cw, ym)], fill=a)
        elif kind == 'capsule':
            d.rounded_rectangle([ox + .12 * cw, y0 + .18 * hh, ox + .88 * cw, y1 - .18 * hh], radius=.2 * hh, fill=a)
        elif kind == 'diamond':
            d.polygon([(ox + cw / 2, y0), (ox + .92 * cw, ym), (ox + cw / 2, y1), (ox + .08 * cw, ym)], fill=a)
            d.polygon([(ox + cw / 2, y0 + .30 * hh), (ox + .66 * cw, ym), (ox + cw / 2, y1 - .30 * hh), (ox + .34 * cw, ym)], fill=k)
        elif kind == 'cross':
            w = max(2, int(.17 * hh))
            d.line([(ox + .16 * cw, y0 + .06 * hh), (ox + .84 * cw, y1 - .06 * hh)], fill=a, width=w)
            d.line([(ox + .84 * cw, y0 + .06 * hh), (ox + .16 * cw, y1 - .06 * hh)], fill=a, width=w)
        elif kind == 'checker':
            xa, xb, xc = ox + .10 * cw, ox + .50 * cw, ox + .90 * cw
            d.rectangle([xa, y0, xb, ym], fill=a); d.rectangle([xb, ym, xc, y1], fill=a)


def band_img(kind, n, w, h, bg, margin, border=False):
    """n hücreli şerit; kare hücrelerle (4x örneklemeli) çizilir, (w,h) piksele indirilir. Dönüş: RGB dizi, maske (0..1)"""
    S = 4
    cw = ch = h * S
    im = Image.new('RGB', (n * cw, ch), bg); mk = Image.new('L', (n * cw, ch), 0)
    d1, d2 = ImageDraw.Draw(im), ImageDraw.Draw(mk)
    for i in range(n):
        draw_motif(kind, [(d1, ACC, bg), (d2, 255, 0)], i * cw, cw, ch, margin)
    im = im.resize((w, h), Image.LANCZOS); mk = mk.resize((w, h), Image.LANCZOS)
    if border:
        bd, bm = ImageDraw.Draw(im), ImageDraw.Draw(mk)
        for yy in (0, 1, h - 2, h - 1):
            bd.line([(0, yy), (w, yy)], fill=tint(ACC, 0.8)); bm.line([(0, yy), (w, yy)], fill=200)
    return np.array(im).astype(np.float32) / 255.0, np.array(mk).astype(np.float32) / 255.0


# atlas
atlas = Image.new('RGB', (TEX, TEX))
door_src = Image.open(os.path.join(REPO, 'assets/img/xdoor_%s.webp' % ST)).convert('RGB')
atlas.paste(door_src.resize((T, T), Image.LANCZOS), (0, 0))                              # 0: kapı (istasyonun kendi kapı çizimi)
atlas.paste(wall_tile(), (T, 0))                                                         # 1: duvar paneli
atlas.paste(floor_tile(), (0, T))                                                        # 2: zemin
atlas.paste(steel_tile(3, P['ceil'], (4, 4), 0.55, P['sat']), (T, T))                    # 3: tavan
DARKC = tint(P['floor'], 0.38)
# zemin kenar şeridi (istasyon motifi, 15 hücre = bir modül boyu)
fl_rgb, fl_mask = band_img(K['motif'], 15, FGW, HH - 2, DARKC, 0.0 if K['motif'] == 'hazard' else 0.10)
haz = Image.new('RGB', (T, HH), DARKC)
haz.paste(Image.fromarray((fl_rgb * 255).astype(np.uint8)), (FX0, 1))
ImageDraw.Draw(haz).rectangle([T - 44, 0, T - 1, HH], fill=(26, 24, 21))
atlas.paste(haz, (0, SY0))
# kesikli kılavuz çizgisi
dash = Image.new('RGB', (T, DY1 - DY0), DARKC); dd = ImageDraw.Draw(dash)
dm_ = Image.new('L', (T, DY1 - DY0), 0); dmd = ImageDraw.Draw(dm_)
nd, duty = K['dash']
per = DGW / nd
for i in range(nd):
    x0 = DX0 + i * per + per * (1 - duty) / 2
    dd.rectangle([x0, 4, x0 + per * duty, DY1 - DY0 - 5], fill=ACC); dmd.rectangle([x0, 4, x0 + per * duty, DY1 - DY0 - 5], fill=255)
atlas.paste(dash, (0, DY0))
# duvar frizi (istasyon motifi; üst/alt ince vurgu çizgisi)
fri_bg = tint(P['wall'], 0.22)
fr_rgb, fr_mask = band_img(K['motif'], 15, FRGW, FY1 - FY0 - 2, fri_bg, 0.16)
fri = Image.new('RGB', (T, FY1 - FY0), fri_bg)
fri.paste(Image.fromarray((fr_rgb * 255).astype(np.uint8)), (16, 1))
fd = ImageDraw.Draw(fri)
fd.line([(0, 0), (T, 0)], fill=tint(ACC, 0.8)); fd.line([(0, FY1 - FY0 - 1), (T, FY1 - FY0 - 1)], fill=tint(ACC, 0.8))
atlas.paste(fri, (T, FY0))
# armatür paneli (tam emissive, istasyon ışık rengi)
lit = Image.new('RGB', (T, HH), LIGHTC)
atlas.paste(lit, (T, SY0))
base = np.array(atlas).astype(np.float32) / 255.0


# ------------------------------------------------------------------ geometri
class Mesh:
    def __init__(self):
        self.bm = bmesh.new()
        self.uvl = self.bm.loops.layers.uv.verify()

    def _cube(self, c, s):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*s, 1.0)), verts=r['verts'])
        return r['verts']

    def _uvpx(self, lp, px, py):
        lp[self.uvl].uv = (px / TEX, 1.0 - py / TEX)

    def strip(self, c, s, which, face=None, uax='z', vax='x', flip=False):
        """şerit kutusu. which: haz (zemin kenar şeridi, 2B), fri (duvar frizi, 2B), dash (kesikli çizgi; boy ekseni z), lit (armatür/lamba), dark (iniş yastığı).
        face=(eksen, işaret): yalnız o yöne bakan yüz 2B eşlenir (uax boy, vax en); diğer yüzler düz renk örneği"""
        vs = self._cube(c, s)
        lo = {'x': c[0] - s[0] / 2, 'y': c[1] - s[1] / 2, 'z': c[2] - s[2] / 2}
        sz = {'x': s[0], 'y': s[1], 'z': s[2]}
        ci = {'haz': (T - 22, SY0 + HH // 2), 'fri': (T + 8, FY0 + (FY1 - FY0) // 2), 'dash': (DX0 + 3, DY0 + (DY1 - DY0) // 2),
              'lit': (T + T // 2, SY0 + HH // 2), 'dark': (T - 22, SY0 + HH // 2)}[which]
        for f in self.bm.faces:
            if not all(v in vs for v in f.verts):
                continue
            f.normal_update()
            n = f.normal
            comp = {'x': n.x, 'y': n.y, 'z': n.z}
            hit = (face is not None and comp[face[0]] * face[1] > 0.9)
            for lp in f.loops:
                p = lp.vert.co
                if which in ('haz', 'fri') and hit:
                    u = (p[{'x': 0, 'y': 1, 'z': 2}[uax]] - lo[uax]) / sz[uax]
                    v = (p[{'x': 0, 'y': 1, 'z': 2}[vax]] - lo[vax]) / sz[vax]
                    if flip: v = 1 - v
                    if which == 'haz':
                        self._uvpx(lp, FX0 + u * FGW, SY0 + 1 + v * (HH - 3))
                    else:
                        self._uvpx(lp, FRX0 + u * FRGW, FY0 + 2 + (1 - v) * (FY1 - FY0 - 4))
                elif which == 'dash':
                    u = (p.z - lo['z']) / sz['z'] if sz['z'] > max(sz['x'], sz['y']) else (p.x - lo['x']) / max(sz['x'], 1e-3)
                    self._uvpx(lp, DX0 + u * DGW, DY0 + (DY1 - DY0) // 2)
                else:
                    self._uvpx(lp, ci[0], ci[1])

    def box(self, c, s, tile, proj=None, ext=None, rot=None):
        """kutu; kaynak karo yüz bazlı üç eksenli, dünya ölçekli (m/karo) izdüşümle yerleşir"""
        ext = (1.2, 1.2) if tile == 0 else (2.4, 2.4)
        vs = self._cube(c, s)
        tx, ty = (tile % 2) * 0.5, (tile // 2) * 0.5
        for f in self.bm.faces:
            if not all(v in vs for v in f.verts):
                continue
            f.normal_update()
            nrm = f.normal
            pr = 'x' if abs(nrm.x) >= max(abs(nrm.y), abs(nrm.z)) else ('y' if abs(nrm.y) >= abs(nrm.z) else 'z')
            for lp in f.loops:
                p = lp.vert.co
                if pr == 'z':
                    u, v = p.x / ext[0], p.y / ext[1]
                elif pr == 'x':
                    u, v = p.z / ext[0], p.y / ext[1]
                else:
                    u, v = p.x / ext[0], p.z / ext[1]
                lp[self.uvl].uv = (tx + 0.02 + 0.46 * (u % 1.0), 1.0 - (ty + 0.02 + (0.38 if tile >= 2 else 0.46) * (1 - (v % 1.0))))


def cyl_x(m, p0, p1, r, tile, seg=10):
    c_x, c_y = p0[0], p0[1]
    d = Vector(p1) - Vector(p0)
    M = Matrix.Translation((Vector(p0) + Vector(p1)) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    res = bmesh.ops.create_cone(m.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=d.length, matrix=M)
    tx, ty = (tile % 2) * 0.5, (tile // 2) * 0.5
    for v in res['verts']:
        for lp in v.link_loops:
            lp[m.uvl].uv = (tx + 0.02 + 0.46 * ((v.co.z / 2.4) % 1.0), 1.0 - (ty + 0.02 + 0.46 * ((math.atan2(v.co.y - c_y, v.co.x - c_x) / (2 * math.pi) * (2 * math.pi * r / 2.4) % 1.0))))


def octa_frame(m, z, w, h, th, depth, tile, ch=1.1):
    """kapı kasası: iç boşluk w×h, kalınlık th, derinlik (Z) depth; köşe dolguları"""
    m.box((0, h / 2 + th / 2, z), (w + 2 * th, th, depth), tile)
    m.box((0, -h / 2 - th / 2, z), (w + 2 * th, th, depth), tile)
    m.box((w / 2 + th / 2, 0, z), (th, h, depth), tile)
    m.box((-w / 2 - th / 2, 0, z), (th, h, depth), tile)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((sx * (w / 2 - ch / 2), sy * (h / 2 - ch / 2), z), (ch, ch, depth * 0.92), tile)


def light_layout(style):
    """armatür düzeni: [(x, z, genişlik, boy)]; ana z listesi (kiriş aralıkları için) ile birlikte"""
    z4 = [0.95 + k * (L - 1.9) / 3 for k in range(4)]
    z3 = [1.3, L / 2, L - 1.3]
    if style == 'twin':
        return [(sx * 1.9, z, 0.9, 1.5) for sx in (-1, 1) for z in z4], z4
    if style == 'wide':
        return [(sx * 2.7, z, 1.3, 2.0) for sx in (-1, 1) for z in z3], z3
    if style == 'center':
        return [(0.0, z, 1.0, 1.4) for z in z4] + [(sx * 3.4, L / 2, 0.22, L - 0.8) for sx in (-1, 1)], z4
    if style == 'stagger':
        z6 = [0.8 + k * (L - 1.6) / 5 for k in range(6)]
        return [((-1.7 if k % 2 == 0 else 1.7), z, 0.6, 1.1) for k, z in enumerate(z6)], z6
    if style == 'sparse':
        return [(sx * 2.4, z, 0.62, 0.95) for sx in (-1, 1) for z in z3], z3
    return [(sx * 2.1, z, 0.8, 1.3) for sx in (-1, 1) for z in z4] + [(0.0, z, 0.5, 0.5) for z in (1.9, L / 2, L - 1.9)], z4      # cross


def corridor():
    m = Mesh()
    # zemin: dolu plaka; orta bölge (iniş yastığı) sade; kenarlarda istasyon motifli şerit ve kesikli kılavuz
    m.box((0, -OH / 2 - 0.15, L / 2), (OW + 1.2, 0.3, L), 2)
    m.strip((0, -OH / 2 + 0.006, L / 2), (4.4, 0.012, L - 0.1), 'dark')
    for sx in (-1, 1):
        for k in range(4):
            for cx, w in ((2.95, 0.95), (3.95, 0.95)):
                m.box((sx * cx, -OH / 2 + 0.02, 0.1 + 0.95 + k * 1.85), (w, 0.04, 1.75), 2)
        m.strip((sx * (OW / 2 - 0.35), -OH / 2 + 0.005, L / 2), (0.5, 0.012, L - 0.1), 'haz', face=('y', 1), uax='z', vax='x')
        m.strip((sx * 2.25, -OH / 2 + 0.005, L / 2), (0.12, 0.012, L - 0.1), 'dash')
    # tavan: dolu plaka, enine kirişler, armatür gövdesi + emissive panel
    m.box((0, OH / 2 + 0.15, L / 2), (OW + 1.2, 0.3, L), 3)
    lst, zmain = light_layout(K['lights'])
    nb, bh, bz = K['beams']
    gaps = [(zmain[i] + zmain[i + 1]) / 2 for i in range(len(zmain) - 1)]      # kirişler armatürlerin arasına
    if nb and gaps:
        for idx in sorted(set(int(round(i)) for i in np.linspace(0, len(gaps) - 1, min(nb, len(gaps))))):
            m.box((0, OH / 2 - bh / 2, gaps[idx]), (OW - 0.4, bh, bz), 1)
    for (x, zz, w, ln) in lst:
        m.box((x, OH / 2 - 0.1, zz), (w + 0.2, 0.14, ln + 0.2), 1)
        m.strip((x, OH / 2 - 0.185, zz), (w, 0.02, ln), 'lit')
    # duvarlar: panel plakaları + dikey kaburga + frizi + alt kesikli çizgi; segment başına tek ince boru hattı
    for sx in (-1, 1):
        m.box((sx * (OW / 2 + 0.1), 0, L / 2), (0.2, OH + 0.6, L), 1)
        for k in range(4):
            zc = 0.1 + 0.95 + k * 1.85
            m.box((sx * (OW / 2 - 0.05), -1.35, zc), (0.1, 2.3, 1.75), 1)
            m.box((sx * (OW / 2 - 0.05), 1.05, zc), (0.1, 2.9, 1.75), 1)
        m.strip((sx * (OW / 2 - 0.12), -OH / 2 + 0.3, L / 2), (0.06, 0.26, L - 0.1), 'dash')
        m.strip((sx * (OW / 2 - 0.12), -0.3, L / 2), (0.06, 0.5, L - 0.1), 'fri', face=('x', -sx), uax='z', vax='y')
        rw, rd = K['rib']
        for k in range(4):      # kaburgalar panel aralıklarında: düzenli ritim
            zr = 1.975 + 1.85 * k
            m.box((sx * (OW / 2 - 0.1 - rd / 2), 0, zr), (rd, OH - 0.2, rw), 1)
            if K['rib2']:
                w2, d2 = K['rib2']
                m.box((sx * (OW / 2 - 0.1 - d2 / 2), 0, zr + (0.5 if ST == 'kristal' else 0.0) + (0.22 if ST == 'ice' else 0.0)), (d2, OH - 0.2, w2), 1)
    cyl_x(m, (-(OW / 2 - 0.30), 1.6, 0.0), (-(OW / 2 - 0.30), 1.6, L), 0.07, 1, 8)
    for k in range(5):
        m.box((-(OW / 2 - 0.30), 1.6, 0.4 + k * (L - 0.8) / 4), (0.18, 0.18, 0.08), 1)
    return m


def door_frame():
    """sabit kasa: derin çerçeve (istasyon çelik dokusu), alt rayda istasyon şeridi, istasyon renkli lamba şeritleri, kilit/menteşe kutuları, bulon sıraları"""
    m = Mesh()
    octa_frame(m, 0.0, OW, OH, 0.7, 1.0, 1, ch=0.55)
    for sx in (-1, 1):
        for zs in (1, -1):
            m.box((sx * 2.3, OH / 2 - 0.15, zs * 0.55), (0.9, 0.22, 0.18), 1)                    # uyarı lambası kutuları (iki yüzde)
            m.strip((sx * 2.3, OH / 2 - 0.15, zs * 0.66), (0.7, 0.10, 0.03), 'lit')              # istasyon rengi lamba
        for yy in (-1.8, 0, 1.8):
            for zs in (1, -1):
                m.box((sx * (OW / 2 - 0.15), yy, zs * 0.52), (0.38, 0.55, 0.24), 1)             # menteşe/raylı kutular
    for xx in np.linspace(-OW / 2 + 0.5, OW / 2 - 0.5, 14):                                    # üst ve alt bulon sıraları
        for yy in (OH / 2 + 0.35, -OH / 2 - 0.35):
            for zs in (1, -1):
                m.box((xx, yy, zs * 0.52), (0.1, 0.1, 0.07), 1)
    for zs in (1, -1):
        m.box((0, OH / 2 - 0.45, zs * 0.5), (OW - 1.2, 0.18, 0.12), 1)                           # üst ray
        m.strip((0, -OH / 2 + 0.2, zs * 0.5), (OW - 1.2, 0.3, 0.12), 'haz', face=('z', zs), uax='x', vax='y')     # alt ray: istasyon şeridi
    return m


def door_leaf(sx):
    """kanat: kendi yarı dokusuna hizalı (kaynak çizim yarısı), yükseltilmiş çerçeveli paneller, bulon/kilit ayrıntıları; yerel koordinat = kanat merkezi"""
    m = Mesh()
    LW = OW / 2 - 0.04

    def add(c, size, back=False, pad=0.0):
        r = bmesh.ops.create_cube(m.bm, size=1.0)
        bmesh.ops.transform(m.bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*size, 1.0)), verts=r['verts'])
        for f in m.bm.faces:
            if not all(v in r['verts'] for v in f.verts):
                continue
            for lp in f.loops:
                p = lp.vert.co
                gx = p.x + sx * (OW / 4)           # kapı uzayında x
                u = (gx + OW / 2) / OW             # 0..1 çizim yatay
                v = (p.y + OH / 2) / OH
                lp[m.uvl].uv = (0.02 + 0.46 * u, 1.0 - (0.02 + 0.46 * (1 - v)))
    add((0, 0, 0.1), (LW, OH - 0.05, 0.5))
    for py in (0.95, -0.95):
        add((0, py, 0.38), (LW * 0.72, 1.85, 0.10))
        add((0, py, 0.43), (LW * 0.60, 1.55, 0.05))
    for xx in (-LW / 2 + 0.12, LW / 2 - 0.12):
        add((xx, 0, 0.4), (0.16, OH - 0.4, 0.12))
        for yy in np.linspace(-OH / 2 + 0.4, OH / 2 - 0.4, 9):
            add((xx, yy, 0.48), (0.09, 0.09, 0.06))
    inner = -sx * (LW / 2 - 0.1)
    for yy in (-1.5, 0, 1.5):
        add((inner, yy, 0.45), (0.28, 0.5, 0.2))
    add((0, OH / 2 - 0.28, 0.42), (LW - 0.3, 0.26, 0.08))
    add((0, -OH / 2 + 0.28, 0.42), (LW - 0.3, 0.26, 0.08))
    bmesh.ops.translate(m.bm, vec=(sx * OW / 4, 0, 0), verts=m.bm.verts)      # kapalı konum: geometri dünya konumunda, düğüm başlangıcı 0 (kayma = düğüm ±X)
    return m


def finish(mesh, name, extra_scale=1.0):
    bmesh.ops.recalc_face_normals(mesh.bm, faces=mesh.bm.faces)
    me = bpy.data.meshes.new(name)
    mesh.bm.to_mesh(me)
    mesh.bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


geo.reset_scene()
cor = finish(corridor(), 'LOD0_koridor')
dorF = finish(door_frame(), 'FRAME')
dorL = finish(door_leaf(-1), 'DOOR_L')
dorR = finish(door_leaf(1), 'DOOR_R')
dor = dorF
if IC:      # iç kapı koridor/kabuk sonunda (z = XSEG)
    for ob_ in (dorF, dorL, dorR):
        for v_ in ob_.data.vertices:
            v_.co.z += XSEG
        ob_.data.update()
# doku türetme
rgb = base
lum = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
mx, mn = rgb.max(-1), rgb.min(-1)
sat = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
metal = np.clip((0.55 - sat) * 1.4, 0, 1) * np.clip((lum - 0.12) * 4, 0, 1) * 0.55
rough = np.clip(0.80 - 0.34 * lum + 0.12 * sat, 0.30, 0.95)
orm = np.ones((TEX, TEX, 3), np.float32)
orm[..., 1] = rough
orm[..., 2] = metal
# emisyon: yalnız kapı çizimi (parlak doygun ışıklar), friz vurgusu, kesikli çizgi ve armatür paneli. Duvar/zemin/tavan ve zemin şeridi emissive değil.
em = np.zeros((TEX, TEX), np.float32)
em[:T, :T] = ((mx[:T, :T] > 0.70) & (sat[:T, :T] > 0.45)).astype(np.float32)
em[:T, :T] = np.array(Image.fromarray((em[:T, :T] * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) / 255.0
em[FY0 + 1:FY1 - 1, FRX0:FRX0 + FRGW] = np.maximum(em[FY0 + 1:FY1 - 1, FRX0:FRX0 + FRGW], fr_mask * 0.75)
em[FY0:FY0 + 1, T:] = 0.45; em[FY1 - 1:FY1, T:] = 0.45
em[DY0:DY1, :T] = np.array(dm_).astype(np.float32) / 255.0 * 0.65
em[SY0:SY1, T:] = 1.0                       # armatür paneli tam emissive
emis = rgb * em[..., None]


def mkimg(name, arr3, non_color):
    h, w = arr3.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False)
    if non_color:
        im.colorspace_settings.name = 'Non-Color'
    a4 = np.concatenate([np.clip(arr3, 0, 1), np.ones((h, w, 1), np.float32)], -1)[::-1]
    im.pixels = a4.astype(np.float32).ravel().tolist()
    return im


img_b = mkimg('sd_hangar_base', base, False)
orm_s = np.array(Image.fromarray((np.clip(orm, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)).astype(np.float32) / 255.0
img_o = mkimg('sd_hangar_orm', orm_s, True)
e_s = np.array(Image.fromarray((np.clip(emis, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)).astype(np.float32) / 255.0
img_e = mkimg('sd_hangar_emit', e_s, False)
Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'atlas_base.png'))
mat = B.gltf_body_material('MAT_hangar_' + ST, img_b, img_o, None, img_e)
tris = {}
metas = {}
parts = {'koridor': [cor], 'kapi': [dorF, dorL, dorR]}
LWIDTH = OW / 2 - 0.04
for nm, obs in parts.items():
    for ob in obs:
        B.assign_single(ob, mat)
        geo.set_smooth_by_angle(ob, 40)
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    tris[nm] = sum(len(o.data.polygons) for o in obs)
for nm, obs in parts.items():
    # oyun uzayı: koridorda (x yanal, y yukarı, z boy) kuruldu → Blender (x, −z, y) (glTF dönüşümü ile oyun uzayı)
    for ob in obs:
        for v in ob.data.vertices:
            v.co = Vector((v.co.x, -v.co.z, v.co.y))
        ob.data.update()
    root = export.empty('SD_hangar_' + nm)
    for ob in obs:
        ob.parent = root
        if ob.name in ('DOOR_L', 'DOOR_R'):      # Lead sözleşmesi: dışa kayma ±X, mesafe = kanat genişliğinin %95'i, süre 1,2 sn, ease-in-out; kasa sabit
            ob['slide'] = round(LWIDTH * 0.95, 3)
            ob['axis'] = 'x'
            ob['dir'] = -1 if ob.name == 'DOOR_L' else 1
            ob['dur'] = 1.2
            ob['ease'] = 'inOut'
    objs = [root] + obs
    for o in objs:
        for k in [k for k in o.keys() if k.startswith('sd_')]:
            del o[k]
    glb = os.path.join(out, 'hangar_%s%s_%s.glb' % ('ic_' if IC else '', nm, ST))
    export.export_glb(glb, objs, quality=90)
    sz, rec = glbpack.recompress_textures(glb)
    metas[nm] = {'bytes': sz, 'tris': tris[nm]}
# önizleme (Blender: koridor boyu −Y, yukarı Z)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'model.blend'), compress=True)
sc = bpy.context.scene
R.rig_neutral()
cd = bpy.data.cameras.new('c'); cd.type = 'PERSP'; cd.lens = 28
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
# önizleme: koridor modülü 3 kez tekrarlanır + sonda kapı (oyundaki 6 segment yerine kısa); GLB'de tek modül
for i_ in (1, 2):
    c2 = cor.copy(); c2.data = cor.data; bpy.context.scene.collection.objects.link(c2); c2.location = (0, -XSEG * i_, 0); c2.name = 'prev_cor%d' % i_
d2s = []
for o_ in (dorF, dorL, dorR):
    c3 = o_.copy(); c3.data = o_.data; bpy.context.scene.collection.objects.link(c3); c3.location = (0, -XSEG * 3, 0); c3.name = 'prev_door_' + o_.name; d2s.append(c3)
dorF.hide_render = dorL.hide_render = dorR.hide_render = True
cor.hide_render = False
cam.location = (1.8, 0.8, -1.2)
cam.rotation_euler = (Vector((-0.06, -1, 0.03))).to_track_quat('-Z', 'Y').to_euler()
R.render(os.path.join(out, 'm_koridor.png'), cam, (1000, 560), 24, view='Standard', transparent=False, bounces=1)
cam.location = (-2.8, 0.8, -0.2)      # ikinci bakış: sağ duvar ve friz yakın
cam.rotation_euler = (Vector((0.55, -1, -0.15))).to_track_quat('-Z', 'Y').to_euler()
R.render(os.path.join(out, 'm_koridor_yan.png'), cam, (1000, 560), 24, view='Standard', transparent=False, bounces=1)
for o_ in bpy.data.objects:
    if o_.name.startswith('prev_cor'): o_.hide_render = True
cor.hide_render = True; dorF.hide_render = dorL.hide_render = dorR.hide_render = False
for c3 in d2s: c3.hide_render = True
cam.location = (0, 9.5, 0.0)
cam.rotation_euler = Vector((0, -1, 0)).to_track_quat('-Z', 'Y').to_euler()
R.render(os.path.join(out, 'm_kapi.png'), cam, (1000, 560), 24, view='Standard', transparent=False, bounces=1)
cam.location = (7.5, 8, 3.5)
cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
R.render(os.path.join(out, 'm_kapi_aci.png'), cam, (1000, 560), 24, view='Standard', transparent=False, bounces=1)
json.dump({'parcalar': metas, 'seconds': round(time.time() - t_start, 1)}, open(os.path.join(out, 'meta.json'), 'w'), indent=1)
print('RESULT', json.dumps({'parcalar': metas, 'seconds': round(time.time() - t_start, 1)}))
