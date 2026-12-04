"""Hangar koridoru - Öneri D (kapı dili): kapının gunmetal/koyu tonu + pirinç şerit + amber lamba + uyarı bandı; kaburga ritmi segment başına 4.
Palet istasyonun kendi kapı dokusundan (xdoor_<ist>.webp) ölçülür. Dokular yıpranmış: çizik, kenar kiri, akıntı, lekeli pirinç, boya kırığı. Düz renk yok.
Yalnız koridor modülü üretilir (kapı GLB'sine dokunulmaz). Aynı ölçü/eksen/düğüm adı sözleşmesi: OW=9, OH=5.2, XSEG=7.6, boy +Z, yukarı +Y.
Kullanım: python pipeline/hangar_build_d.py <çıktı> <istasyon>"""
import os, sys, json, math, time, colorsys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFilter
from core import geo, export, bake as B, glbpack

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
out = sys.argv[1]
ST = sys.argv[2]
os.makedirs(out, exist_ok=True)
OW, OH, L = 9.0, 5.2, 7.6
RIB = L / 4
TEX = 1024
T = TEX // 2
t0 = time.time()
NUMS = {'ankora': ('14', '27'), 'demirhan': ('31', '58'), 'ice': ('12', '46'), 'kristal': ('07', '73'), 'kara': ('66', '19'), 'lonca': ('24', '81')}[ST]

# ------------------------------------------------------------------ palet: kapı dokusundan ölçüm
def door_palette():
    im = np.array(Image.open(os.path.join(REPO, 'assets/img/xdoor_%s.webp' % ST)).convert('RGB').resize((192, 192))).reshape(-1, 3).astype(np.float32)
    lum = im @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    o = np.argsort(lum); body = im[o[:int(len(o) * 0.97)]]; n = len(body)
    q = lambda a, b: body[int(n * a):int(n * b)].mean(0)
    rib, wall, wall2 = q(0.18, 0.36), q(0.55, 0.72), q(0.80, 0.93)
    hsv = np.array([colorsys.rgb_to_hsv(*(p / 255)) for p in im[o[-int(len(o) * 0.012):]]])
    top = im[o[-int(len(o) * 0.012):]]
    w = hsv[:, 2]
    lamp = top[np.argsort(w)[-max(6, len(top) // 3):]].mean(0)
    g = float(lamp @ np.array([0.2126, 0.7152, 0.0722]))
    brass = (lamp * 0.62 + g * 0.38) * 0.78
    haz = lamp * np.array([0.84, 0.78, 0.74])
    return {k: tuple(int(max(0, min(255, c))) for c in v) for k, v in dict(rib=rib, wall=wall, wall2=wall2, lamp=lamp, brass=brass, haz=haz).items()}

PAL = door_palette()
OVR = {'ice': dict(brass=(104, 140, 156), haz=(138, 184, 200))}      # ice: pirinç/uyarı kapının buz-mavi çerçeve tonuna sabit (lamba turkuazından türemesin)
PAL.update(OVR.get(ST, {}))
print('PALET', ST, PAL)
lampc = PAL['lamp']
lightc = tuple(int(c * 0.45 + 255 * 0.55) for c in lampc)


# ------------------------------------------------------------------ yıpranmış doku üreticileri
def noise(rng, n, cells, amp):
    g = rng.uniform(-1, 1, (cells, cells)).astype(np.float32)
    im = Image.fromarray(((g * 0.5 + 0.5) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
    return (np.array(im).astype(np.float32) / 255 - 0.5) * 2 * amp


def worn(seed, base, n, plates=(4, 3), seams=True, scratches=140, streak=0.5, rust=(0.55, 0.38, 0.22)):
    """dönüş: rgb[0..1], grime[0..1], scratch[0..1]. panel dikişi + perçin + düşük frekanslı leke + kenar kiri + dikey akıntı + çizik + boya kırığı"""
    rng = np.random.RandomState(seed)
    img = np.ones((n, n, 3), np.float32) * np.array(base, np.float32) / 255
    px, py = n // plates[0], n // plates[1]
    for j in range(plates[1]):
        for i in range(plates[0]):
            img[j * py:(j + 1) * py, i * px:(i + 1) * px] *= 1 + rng.uniform(-0.09, 0.09)
    grime = np.zeros((n, n), np.float32)
    if seams:
        for i in range(plates[0] + 1):
            x = min(i * px, n - 1); img[:, max(0, x - 1):x + 2] *= 0.38; grime[:, max(0, x - 6):x + 7] += 0.35
        for j in range(plates[1] + 1):
            y = min(j * py, n - 1); img[max(0, y - 1):y + 2, :] *= 0.38; grime[max(0, y - 6):y + 7, :] += 0.35
        for j in range(plates[1]):
            for i in range(plates[0]):
                for dx, dy in ((9, 9), (px - 10, 9), (9, py - 10), (px - 10, py - 10)):
                    cx, cy = i * px + dx, j * py + dy
                    img[cy - 2:cy + 3, cx - 2:cx + 3] *= 0.6; img[cy - 2:cy - 1, cx - 2:cx + 1] *= 1.55
    img *= (1 + noise(rng, n, 6, 0.24) + noise(rng, n, 24, 0.11))[..., None]       # leke
    # kenar kiri (karo kenarı = bindirme)
    ar = np.arange(n); ex = np.minimum(ar, n - 1 - ar).astype(np.float32); e = np.minimum(ex[None, :], ex[:, None])
    edge = np.clip(1 - e / 38, 0, 1) ** 1.6
    grime += edge * 0.8
    # dikey akıntı
    for _ in range(int(30 * streak * 2)):
        x = rng.randint(0, n); w = rng.randint(2, 9); y0 = rng.randint(0, n // 2); ln = rng.randint(n // 4, n - y0)
        fade = np.linspace(1, 0, ln)[:, None] ** 1.5 * rng.uniform(0.3, 0.8)
        grime[y0:y0 + ln, x:x + w] += fade
    # büyük lekeler
    grime += np.clip(noise(rng, n, 5, 1.0) - 0.35, 0, 1) * 0.9
    grime = np.clip(grime, 0, 1)
    tintc = np.array(rust, np.float32) * float(np.mean(base)) / 255 * 1.3
    img = img * (1 - 0.7 * grime[..., None]) + tintc[None, None] * 0.35 * grime[..., None]
    # çizikler
    sc = Image.new('L', (n, n), 0); d = ImageDraw.Draw(sc)
    for _ in range(scratches):
        x, y = rng.randint(0, n), rng.randint(0, n); a = rng.uniform(0, math.pi)
        if rng.rand() < 0.6: a = rng.choice([0, math.pi / 2]) + rng.normal(0, 0.06)
        ln = rng.randint(24, 150)
        d.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], fill=int(rng.uniform(90, 255)), width=1)
    scm = np.array(sc).astype(np.float32) / 255
    img = img * (1 + 0.95 * scm[..., None])
    # boya kırığı: kenarda açık çelik benekleri
    for _ in range(90):
        side = rng.randint(0, 4); t = rng.randint(0, n); dpt = rng.randint(1, 26)
        cx, cy = [(t, dpt), (t, n - 1 - dpt), (dpt, t), (n - 1 - dpt, t)][side]
        r = rng.randint(1, 4)
        img[max(0, cy - r):cy + r, max(0, cx - r):cx + r] = np.array(base, np.float32) / 255 * 1.9 + 0.04
    img *= (1 + rng.normal(0, 0.012, (n, n, 1))).astype(np.float32)
    return np.clip(img, 0, 1), grime, scm


def swatch(seed, base, w, h, stain=0.5, brass=False):
    """küçük numune: şerit/lamba/uyarı bandı için yıpranmış renk (leke + çizik + akıntı)"""
    rng = np.random.RandomState(seed)
    img = np.ones((h, w, 3), np.float32) * np.array(base, np.float32) / 255
    img *= (1 + rng.uniform(-0.12, 0.12, (1, w, 1)) * 0.6 + noise(rng, max(w, h), 5, 0.18)[:h, :w, None])
    for _ in range(int(4 * stain) + 1):
        x = rng.randint(0, w); ww = rng.randint(2, 7)
        img[:, x:x + ww] *= rng.uniform(0.55, 0.85)
    for _ in range(10):
        y = rng.randint(0, h); x0 = rng.randint(0, w - 12); img[y, x0:x0 + rng.randint(10, 40)] *= rng.uniform(0.7, 1.45)
    if brass:                       # yeşilimsi/kahverengi oksit lekeleri
        for _ in range(5):
            cx, cy, r = rng.randint(0, w), rng.randint(0, h), rng.randint(3, 9)
            yy, xx = np.ogrid[:h, :w]; m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
            img *= (1 - 0.45 * m[..., None]) * 1.0
            img[..., 1] += 0.012 * m
    img[0, :] *= 0.55; img[-1, :] *= 0.55
    return np.clip(img, 0, 1)


def draw_band(n_cells, w, h, bg, fg, kind):
    S = 4; cw = ch = h * S
    im = Image.new('RGB', (n_cells * cw, ch), bg); d = ImageDraw.Draw(im)
    for i in range(n_cells):
        ox = i * cw
        if kind == 'diag':
            d.polygon([(ox, ch), (ox + cw / 2, 0), (ox + cw, 0), (ox + cw / 2, ch)], fill=fg)
        else:
            if i % 2 == 0: d.rectangle([ox, 0, ox + cw, ch], fill=fg)
    return np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255


# atlas yerleşimi
SY0, SY1 = int(T + 0.92 * T), int(T + 0.99 * T); HH = SY1 - SY0
FX0, FGW = 4, 448
FY0, FY1 = 926, 980
FRX0, FRGW = T + 16, 480
SW_Y0, SW_Y1 = 928, 946
SW = {k: i for i, k in enumerate(['brass', 'rib', 'lamp', 'haz', 'light', 'steel'])}
SW_COL = {'brass': PAL['brass'], 'rib': PAL['rib'], 'lamp': lampc, 'haz': PAL['haz'], 'light': lightc, 'steel': PAL['wall2']}


def sw_rect(name):
    i = SW[name]; return (i * 64 + 3, SW_Y0, i * 64 + 61, SW_Y1)


atlas = np.zeros((TEX, TEX, 3), np.float32)
grimeA = np.zeros((TEX, TEX), np.float32); scrA = np.zeros((TEX, TEX), np.float32)
for ti, (nm, base, pl, seed) in enumerate([('wall2', PAL['wall2'], (2, 2), 21), ('wall', PAL['wall'], (4, 3), 22), ('floor', tuple(int(c * 0.78) for c in PAL['wall']), (3, 3), 23), ('ceil', tuple(int(c * 0.9) for c in PAL['wall']), (4, 4), 24)]):
    rgb, gr, sc = worn(seed, base, T, pl, scratches=180 if nm in ('floor', 'wall') else 120)
    x0, y0 = (ti % 2) * T, (ti // 2) * T
    atlas[y0:y0 + T, x0:x0 + T] = rgb; grimeA[y0:y0 + T, x0:x0 + T] = gr; scrA[y0:y0 + T, x0:x0 + T] = sc
# zemin dokusuna ince elmas tırtıl (kapı alt rayı gibi koyu çelik; hafif)
for name in SW:
    r = sw_rect(name)
    arr = swatch(100 + SW[name], SW_COL[name], r[2] - r[0], r[3] - r[1], brass=(name == 'brass'))
    if name in ('lamp', 'light'):
        arr = np.clip(np.array(SW_COL[name], np.float32) / 255 * (1 + 0.0 * arr) * (0.93 + 0.07 * arr / max(arr.mean(), 1e-3)), 0, 1)
    atlas[r[1]:r[3], r[0]:r[2]] = arr
# zemin kenar şeridi (çapraz uyarı) ve tavan bandı (bloklu uyarı), yıpranmış
hz = draw_band(15, FGW, HH - 2, tuple(PAL['rib']), tuple(PAL['haz']), 'diag')
rng_ = np.random.RandomState(5)
hz = hz * (1 + noise(rng_, 512, 8, 0.2)[:HH - 2, :FGW, None]) * (1 - 0.25 * np.clip(noise(rng_, 512, 30, 1.0)[:HH - 2, :FGW, None] - 0.2, 0, 1))
atlas[SY0 + 1:SY1 - 1, FX0:FX0 + FGW] = np.clip(hz, 0, 1)
atlas[SY0:SY1, 0:FX0] = np.array(PAL['rib'], np.float32) / 255
bandh = FY1 - FY0 - 4
fb = draw_band(16, FRGW, bandh, tuple(PAL['rib']), tuple(PAL['haz']), 'block')
fb = fb * (1 + noise(rng_, 512, 10, 0.22)[:bandh, :FRGW, None]) * (1 - 0.3 * np.clip(noise(rng_, 512, 40, 1.0)[:bandh, :FRGW, None] - 0.15, 0, 1))
atlas[FY0 + 2:FY1 - 2, FRX0:FRX0 + FRGW] = np.clip(fb, 0, 1)
# armatür (ışık) bandı
atlas[SY0:SY1, T:] = np.array(lightc, np.float32) / 255
base = atlas

# ------------------------------------------------------------------ geometri
class Mesh:
    def __init__(self):
        self.bm = bmesh.new(); self.uvl = self.bm.loops.layers.uv.verify()

    def _cube(self, c, s):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*s, 1.0)), verts=r['verts'])
        return r['verts']

    def _uvpx(self, lp, px, py):
        lp[self.uvl].uv = (px / TEX, 1.0 - py / TEX)

    def tile(self, c, s, tile):
        ext = (1.6, 1.6) if tile == 0 else (2.4, 2.4)
        vs = self._cube(c, s); tx, ty = (tile % 2) * 0.5, (tile // 2) * 0.5
        for f in self.bm.faces:
            if not all(v in vs for v in f.verts): continue
            f.normal_update(); n = f.normal
            pr = 'x' if abs(n.x) >= max(abs(n.y), abs(n.z)) else ('y' if abs(n.y) >= abs(n.z) else 'z')
            for lp in f.loops:
                p = lp.vert.co
                u, v = (p.x / ext[0], p.y / ext[1]) if pr == 'z' else ((p.z / ext[0], p.y / ext[1]) if pr == 'x' else (p.x / ext[0], p.z / ext[1]))
                lp[self.uvl].uv = (tx + 0.02 + 0.46 * (u % 1.0), 1.0 - (ty + 0.02 + (0.38 if tile >= 2 else 0.46) * (1 - (v % 1.0))))

    def sw(self, c, s, name):
        """numune: yüz bazlı iki büyük eksene orantılı eşleme"""
        vs = self._cube(c, s); r = sw_rect(name)
        lo = (c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2)
        for f in self.bm.faces:
            if not all(v in vs for v in f.verts): continue
            f.normal_update(); n = f.normal
            ax = [0, 1, 2]; m = max(range(3), key=lambda i: abs(n[i])); ax.remove(m)
            a, b = (ax[0], ax[1]) if s[ax[0]] >= s[ax[1]] else (ax[1], ax[0])
            for lp in f.loops:
                p = lp.vert.co
                u = (p[a] - lo[a]) / max(s[a], 1e-4); v = (p[b] - lo[b]) / max(s[b], 1e-4)
                self._uvpx(lp, r[0] + u * (r[2] - r[0]), r[1] + v * (r[3] - r[1]))

    def band(self, c, s, which, face, uax='z', vax='x'):
        vs = self._cube(c, s)
        lo = {'x': c[0] - s[0] / 2, 'y': c[1] - s[1] / 2, 'z': c[2] - s[2] / 2}; sz = {'x': s[0], 'y': s[1], 'z': s[2]}
        for f in self.bm.faces:
            if not all(v in vs for v in f.verts): continue
            f.normal_update(); n = f.normal
            comp = {'x': n.x, 'y': n.y, 'z': n.z}
            hit = comp[face[0]] * face[1] > 0.9
            for lp in f.loops:
                p = lp.vert.co
                if hit:
                    u = (p[{'x': 0, 'y': 1, 'z': 2}[uax]] - lo[uax]) / sz[uax]; v = (p[{'x': 0, 'y': 1, 'z': 2}[vax]] - lo[vax]) / sz[vax]
                    if which == 'haz': self._uvpx(lp, FX0 + u * FGW, SY0 + 1 + v * (HH - 3))
                    else: self._uvpx(lp, FRX0 + u * FRGW, FY0 + 2 + (1 - v) * (FY1 - FY0 - 4))
                else:
                    r = sw_rect('rib'); self._uvpx(lp, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def tube(self, p0, p1, r, name, seg=10):
        d = Vector(p1) - Vector(p0)
        M = Matrix.Translation((Vector(p0) + Vector(p1)) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=d.length, matrix=M)
        rc = sw_rect(name)
        for v in res['verts']:
            for lp in v.link_loops:
                u = (v.co.z - p0[2]) / max(d.length, 1e-4) if abs(d.z) > 0.5 else (v.co.x - p0[0]) / max(abs(d.x), 1e-4)
                lp[self.uvl].uv = ((rc[0] + (u % 1.0) * (rc[2] - rc[0])) / TEX, 1.0 - (rc[1] + 0.5 * (rc[3] - rc[1])) / TEX)


SEG = {'0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}


def seg7(m, text, c, h, face):
    """pirinç yedi-parçalı rakam; duvar yüzü +x/-x: face=işaret (kutu yüzü içeri doğru)"""
    w = h * .55; t = h * .13; gap = w * .7; tot = len(text) * w + (len(text) - 1) * gap
    sg = {'a': (0, h / 2, w, t), 'g': (0, 0, w, t), 'd': (0, -h / 2, w, t), 'b': (w / 2, h / 4, t, h / 2), 'c': (w / 2, -h / 4, t, h / 2), 'f': (-w / 2, h / 4, t, h / 2), 'e': (-w / 2, -h / 4, t, h / 2)}
    for i, chh in enumerate(text):
        u0 = -tot / 2 + i * (w + gap) + w / 2
        for s_ in SEG[chh]:
            du, dv, su, sv = sg[s_]
            z = c[2] + (-(u0 + du) if face > 0 else (u0 + du))
            m.sw((c[0] + face * 0.012, c[1] + dv, z), (0.03, sv, su), 'brass')


def corridor():
    m = Mesh()
    m.tile((0, -OH / 2 - 0.15, L / 2), (OW + 1.2, 0.3, L), 2)                      # zemin
    m.tile((0, OH / 2 + 0.15, L / 2), (OW + 1.2, 0.3, L), 3)                        # tavan
    for k in range(4):                                                              # tavan kaburgaları (duvar ritmiyle aynı)
        m.sw((0, OH / 2 - 0.08, k * RIB), (OW - 0.2, 0.14, 0.16), 'rib')
        z = 0.95 + k * RIB
        for sx in (-1, 1):
            m.tile((sx * 1.9, OH / 2 - 0.1, z), (1.0, 0.12, 1.6), 1)
            m.sw((sx * 1.9, OH / 2 - 0.172, z), (0.8, 0.02, 1.4), 'light')           # armatür (emissive)
    for sx in (-1, 1):
        xin = sx * (OW / 2)
        m.tile((sx * (OW / 2 + 0.1), 0, L / 2), (0.2, OH + 0.6, L), 1)               # duvar gövdesi (kapı gunmetal)
        for k in range(4):
            zc = k * RIB + RIB / 2
            m.tile((xin - sx * 0.04, 0.0, zc), (0.08, 3.9, RIB - 0.3), 0)             # ikinci ton panel dolgusu
            m.sw((xin - sx * 0.11, 0.0, k * RIB), (0.14, OH - 0.3, 0.16), 'rib')       # kaburga: segment başına 4
            hatch = (k % 2 == 0) if sx < 0 else (k % 2 == 1)
            if hatch:
                m.sw((xin - sx * 0.07, -0.6, zc), (0.05, 1.9, 1.05), 'rib')           # bakım kapağı
                m.sw((xin - sx * 0.10, -0.6, zc), (0.025, 1.6, 0.8), 'steel')          # kapak iç paneli
                m.sw((xin - sx * 0.12, -0.25, zc + 0.30), (0.02, 0.10, 0.10), 'haz')  # kapak kilit işareti
                seg7(m, NUMS[0 if sx < 0 else 1], (xin - sx * 0.09, 0.78, zc), 0.42, -sx)
                m.sw((xin - sx * 0.05, 1.35, zc + 0.5), (0.03, 0.14, 0.14), 'lamp'); m.sw((xin - sx * 0.05, 1.35, zc - 0.5), (0.03, 0.14, 0.14), 'lamp')
            else:
                m.sw((xin - sx * 0.05, 0.9, zc), (0.03, 0.16, 0.16), 'lamp')            # kapıdaki gibi küçük amber lambalar
                m.sw((xin - sx * 0.05, -0.5, zc), (0.03, 0.16, 0.16), 'lamp')
            m.sw((xin - sx * 0.26, -1.0, zc), (0.40, 0.05, 0.05), 'brass')             # korkuluk dikmesi
        m.sw((xin - sx * 0.07, 1.95, L / 2), (0.05, 0.09, L), 'brass')                  # pirinç üst şerit
        m.sw((xin - sx * 0.07, -1.9, L / 2), (0.05, 0.09, L), 'brass')                  # pirinç alt şerit
        m.tube((xin - sx * 0.45, -1.0, 0.0), (xin - sx * 0.45, -1.0, L), 0.04, 'brass')   # korkuluk
        m.band((xin - sx * 0.30, OH / 2 - 0.12, L / 2), (0.40, 0.05, L), 'fri', ('y', -1), uax='z', vax='x')   # tavan-duvar uyarı bandı
        m.band((sx * (OW / 2 - 0.9), -OH / 2 + 0.006, L / 2), (0.5, 0.012, L), 'haz', ('y', 1), uax='z', vax='x')   # zemin kenar çapraz bandı
    for k in range(4):                                                                # iniş pedi işaretleri
        z = 0.95 + k * RIB
        m.sw((0.0, -OH / 2 + 0.008, z), (4.4, 0.016, 0.9), 'haz' if k % 2 == 0 else 'rib')
        for sx in (-1, 1):
            m.sw((sx * 2.5, -OH / 2 + 0.03, k * RIB + 0.3), (0.18, 0.04, 0.18), 'lamp')
    return m


def finish(mesh, name):
    bmesh.ops.recalc_face_normals(mesh.bm, faces=mesh.bm.faces)
    me = bpy.data.meshes.new(name); mesh.bm.to_mesh(me); mesh.bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


geo.reset_scene()
cor = finish(corridor(), 'LOD0_koridor')
rgb = base
orm = np.ones((TEX, TEX, 3), np.float32)
orm[..., 1] = np.clip(0.50 + 0.38 * grimeA - 0.22 * scrA, 0.25, 0.95)
orm[..., 2] = np.clip(0.34 * (1 - 0.7 * grimeA) + 0.18 * scrA, 0.0, 0.7)
for name, (rg, mt) in {'brass': (0.38, 0.62), 'rib': (0.52, 0.40), 'lamp': (0.6, 0.0), 'haz': (0.62, 0.08), 'light': (0.6, 0.0), 'steel': (0.5, 0.35)}.items():
    r = sw_rect(name); orm[r[1]:r[3], r[0]:r[2], 1] = rg; orm[r[1]:r[3], r[0]:r[2], 2] = mt
orm[SY0:SY1, :T, 1] = 0.6; orm[SY0:SY1, :T, 2] = 0.08
orm[FY0 + 2:FY1 - 2, FRX0:FRX0 + FRGW, 1] = 0.6; orm[FY0 + 2:FY1 - 2, FRX0:FRX0 + FRGW, 2] = 0.08
em = np.zeros((TEX, TEX), np.float32)
for name in ('lamp',):
    r = sw_rect(name); em[r[1]:r[3], r[0]:r[2]] = 1.0
r = sw_rect('light'); em[r[1]:r[3], r[0]:r[2]] = 1.0
em[SY0:SY1, T:] = 1.0
emis = rgb * em[..., None]


def mkimg(name, arr3, non_color):
    h, w = arr3.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False)
    if non_color: im.colorspace_settings.name = 'Non-Color'
    a4 = np.concatenate([np.clip(arr3, 0, 1), np.ones((h, w, 1), np.float32)], -1)[::-1]
    im.pixels = a4.astype(np.float32).ravel().tolist(); return im


def rs(a, k=512): return np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((k, k), Image.LANCZOS)).astype(np.float32) / 255
img_b = mkimg('sd_hangar_base', base, False); img_o = mkimg('sd_hangar_orm', rs(orm), True); img_e = mkimg('sd_hangar_emit', rs(emis), False)
Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'atlas_base_%s.png' % ST))
mat = B.gltf_body_material('MAT_hangar_' + ST, img_b, img_o, None, img_e)
B.assign_single(cor, mat); geo.set_smooth_by_angle(cor, 40)
bm = bmesh.new(); bm.from_mesh(cor.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(cor.data); bm.free()
ntri = len(cor.data.polygons)
for v in cor.data.vertices: v.co = Vector((v.co.x, -v.co.z, v.co.y))
cor.data.update()
root = export.empty('SD_hangar_koridor'); cor.parent = root
for o in (root, cor):
    for k in [k for k in o.keys() if k.startswith('sd_')]: del o[k]
glb = os.path.join(out, 'hangar_koridor_%s.glb' % ST)
export.export_glb(glb, [root, cor], quality=90)
sz, rec = glbpack.recompress_textures(glb)
json.dump({'istasyon': ST, 'palet': PAL, 'bytes': sz, 'tris': ntri, 'seconds': round(time.time() - t0, 1)}, open(os.path.join(out, 'meta_%s.json' % ST), 'w'), indent=1)
print('RESULT', ST, sz, ntri, round(time.time() - t0, 1))
