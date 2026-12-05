"""buz/hurda atlas yeniden kurulumu: AYNI geometri/uc.bütçe; UV -> 512 karo (>=10 px pay), siyah zemin yok (kaya rengi dolgu),
renk eski dokudan Cycles ile yeniden yansıtılır (selected-to-active), normal harita albedo yüksekliğinden türetilir, AO pişirilmez.
Kullanım: blender -b -P regen.py -- <eski.glb> <çıktı.glb> <tur>"""
import os, sys, math, io
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/tmp/astwt/tools/asset_factory')
import numpy as np, bpy, bmesh
from PIL import Image, ImageFilter
from core import geo, export, bake as B
src_glb, dst_glb, TUR = sys.argv[sys.argv.index('--') + 1:][:3]
ATLAS, TILE = 1024, 512
PADPX = 10
geo.reset_scene()
bpy.ops.import_scene.gltf(filepath=src_glb)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
order = sorted(meshes, key=lambda o: (o.name.startswith('PICK'), o.name))
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4; sc.cycles.use_denoising = False
# eski albedo ortalaması (siyah olmayan)
oldimg = None
for im in bpy.data.images:
    if 'base' in im.name: oldimg = im
oa = np.array(oldimg.pixels[:]).reshape(-1, 4)[:, :3]
lum = oa.mean(1); good = lum > 0.03
mean_lin = oa[good].mean(0)
print('ortalama(lin)', mean_lin)

def samp(img, u, v):
    H, W = img.shape[:2]; x = u * W - 0.5; y = v * H - 0.5
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = (x - x0)[:, None]; fy = (y - y0)[:, None]
    def g(yy, xx): return img[np.clip(yy, 0, H - 1), np.clip(xx, 0, W - 1)]
    return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy
oldemit = [im for im in bpy.data.images if 'emit' in im.name][0]
OLD = {'c': np.array(oldimg.pixels[:]).reshape(oldimg.size[1], oldimg.size[0], 4)[::-1, :, :3],
       'e': np.array(oldemit.pixels[:]).reshape(oldemit.size[1], oldemit.size[0], 4)[::-1, :, :3]}

from PIL import ImageFilter as _IF
def hash3(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0
def vnoise(p, seed):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                r = r + w * hash3(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return r
def fbm(p, seed, oct=4, lac=2.0):
    a, s_, t = 0.5, 1.0, 0
    for o in range(oct):
        t = t + a * vnoise(p * s_, seed + o * 17); a *= 0.5; s_ *= lac
    return t
# detay örneği: eski dokunun disk ortasından (kenar saçağı/ışık gradyanı dışarıda), yüksek geçiren oran
CROP = {'buz': (70, 50, 185, 165), 'hurda': (60, 55, 170, 150)}[TUR]
sw = Image.fromarray((np.clip(OLD['c'], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).crop(CROP)
swa = np.asarray(sw, np.float32) / 255 + 1e-3
blr = np.asarray(sw.filter(_IF.GaussianBlur(7)), np.float32) / 255 + 1e-3
RAT = np.clip(swa / blr, 0.35, 2.2)
RAT = np.concatenate([RAT, RAT[:, ::-1]], 1); RAT = np.concatenate([RAT, RAT[::-1]], 0)   # aynalı döşeme -> dikişsiz
def tri(pos, nrm, scale):
    w = np.abs(nrm) ** 4; w = w / w.sum(-1, keepdims=True); H, W = RAT.shape[:2]; acc = 0
    for ax, (a_, b_) in enumerate(((1, 2), (0, 2), (0, 1))):
        acc = acc + w[:, ax:ax + 1] * samp(RAT, (pos[:, a_] * scale / 1.0) % 1.0, (pos[:, b_] * scale) % 1.0)
    return acc
def color(pos, nrm, vid):
    q = pos * 1.6
    n1 = fbm(q + vid * 7, 5 + vid, 4); n2 = fbm(q * 2.3 + 40, 21, 3)
    rat = tri(pos, nrm, 1.1) ** 0.95 * tri(pos + 0.37, nrm, 0.5) ** 0.7
    if TUR == 'buz':
        t = np.clip((n1 - 0.42) * 5.0, 0, 1)[:, None]
        ice_w = np.array([0.88, 0.92, 0.96]); ice_b = np.array([0.22, 0.38, 0.56])
        base = ice_b * (1 - t) + ice_w * t
        base = base * (0.8 + 0.4 * n2[:, None])
    else:
        a_ = np.clip((n1 - 0.42) * 6, 0, 1)[:, None]; r_ = np.clip((n2 - 0.52) * 5, 0, 1)[:, None]
        steel = np.array([0.50, 0.50, 0.52]); char = np.array([0.11, 0.105, 0.105]); rust = np.array([0.42, 0.20, 0.09])
        base = char * (1 - a_) + steel * a_
        base = base * (1 - r_) + rust * r_ * (0.7 + 0.6 * n2[:, None])
    ck = np.exp(-(np.abs(fbm(q * 2.6 + 60 + vid, 123, 3) - 0.5) / 0.03) ** 1.5)[:, None]
    base = base * (1 - (0.3 if TUR == 'buz' else 0.6) * ck)
    return np.clip(base * rat, 0, 1)
atlas_c = np.zeros((ATLAS, ATLAS, 3), np.float32); atlas_e = np.zeros((ATLAS, ATLAS, 3), np.float32)
tiles = [(0, 0), (0, 1), (1, 0), (1, 1)]
news = []
for k, src in enumerate(order):
    r, c = tiles[k]
    tgt = src.copy(); tgt.data = src.data.copy(); tgt.name = src.name + '_N'; bpy.context.scene.collection.objects.link(tgt)
    while tgt.data.uv_layers: tgt.data.uv_layers.remove(tgt.data.uv_layers[0])
    tgt.data.uv_layers.new(name='UVMap')
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = tgt; tgt.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=0.02, rotate=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # karo içine >=PADPX pay
    uvs = np.array([lp.uv[:] for lp in tgt.data.uv_layers.active.data]); lo = uvs.min(0); hi = uvs.max(0)
    s = (1 - 2 * PADPX / TILE) / max(hi - lo)
    cen = (lo + hi) / 2
    for lp in tgt.data.uv_layers.active.data:
        u, v = lp.uv; lp.uv = (0.5 + (u - cen[0]) * s, 0.5 + (v - cen[1]) * s)
    # CPU yansıtma: aynı geometri/yüz sırası -> eski UV ile yeni UV üçgen üçgen eşlenir
    srcuv = src.data.uv_layers.active.data; newuv = tgt.data.uv_layers.active.data
    out = {}
    for key, tex in (('c', OLD['c']), ('e', OLD['e'])):
        out[key] = np.zeros((TILE, TILE, 3), np.float32)
    mask = np.zeros((TILE, TILE), bool)
    for poly in tgt.data.polygons:
        li = list(poly.loop_indices)
        for t in range(1, len(li) - 1):
            ids = [li[0], li[t], li[t + 1]]
            P = np.array([[newuv[i].uv[0] * TILE, (1 - newuv[i].uv[1]) * TILE] for i in ids])
            vi = [tgt.data.loops[i].vertex_index for i in ids]
            V3 = np.array([tgt.data.vertices[v].co[:] for v in vi]); fn = np.array(poly.normal[:])
            x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int)
            x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, TILE - 1); y1 = min(y1, TILE - 1)
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (P[1, 1] - P[2, 1]) * (P[0, 0] - P[2, 0]) + (P[2, 0] - P[1, 0]) * (P[0, 1] - P[2, 1])
            if abs(d) < 1e-9: continue
            w0 = ((P[1, 1] - P[2, 1]) * (xs - P[2, 0]) + (P[2, 0] - P[1, 0]) * (ys - P[2, 1])) / d
            w1 = ((P[2, 1] - P[0, 1]) * (xs - P[2, 0]) + (P[0, 0] - P[2, 0]) * (ys - P[2, 1])) / d
            w2 = 1 - w0 - w1
            inside = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
            if not inside.any(): continue
            pos = (w0[inside, None] * V3[0] + w1[inside, None] * V3[1] + w2[inside, None] * V3[2])
            xi = (xs[inside] - 0.5).astype(int); yi = (ys[inside] - 0.5).astype(int)
            nrmv = np.tile(fn, (len(pos), 1))
            cc = color(pos, nrmv, k)
            if k == 3 and TUR == 'buz': cc = np.clip(cc * np.array([0.55, 0.85, 1.25]), 0, 1)
            out['c'][yi, xi] = cc
            if TUR == 'hurda':
                sp = np.clip((fbm(pos * 5.5 + 3 + k, 71, 3) - 0.66) * 14, 0, 1)
                out['e'][yi, xi] = sp[:, None] * np.array([1.0, 0.45, 0.12]) * 0.8
            mask[yi, xi] = True
    # kenar uzatma (dilation) 16 px, kalan = kaya rengi
    for key in ('c', 'e'):
        a = out[key]; m = mask.copy()
        for _ in range(16):
            na = a.copy(); nm_ = m.copy()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sh = np.roll(m, (dy, dx), (0, 1)); sa = np.roll(a, (dy, dx), (0, 1))
                take = sh & ~nm_; na[take] = sa[take]; nm_ |= take
            a, m = na, nm_
        fill = (a[mask].mean(0) if key == 'c' else np.zeros(3))
        a[~m] = fill; out[key] = a
    atlas_c[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE] = out['c']
    atlas_e[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE] = out['e']
    for lp in tgt.data.uv_layers.active.data:
        u, v = lp.uv; lp.uv = ((c + u) / 2.0, 1.0 - (r + 1 - v) / 2.0)
    tgt.data.materials.clear()
    news.append((src, tgt))
# --- dokular
base8 = (np.clip(atlas_c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
Image.fromarray(base8).save('/tmp/uvr/%s_atlas_base.png' % TUR)
# normal: albedo parlaklığından yükseklik (tangent, OpenGL)
L = np.asarray(Image.fromarray(base8).convert('L'), np.float32) / 255.0
h = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
gx = np.zeros_like(h); gy = np.zeros_like(h)
gx[:, 1:-1] = (h[:, 2:] - h[:, :-2]) / 2; gy[1:-1, :] = (h[2:, :] - h[:-2, :]) / 2
K = 11.0
n = np.stack([-gx * K, gy * K, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
nrm8 = ((n * 0.5 + 0.5) * 255).astype(np.uint8)
Image.fromarray(nrm8).save('/tmp/uvr/%s_atlas_normal.png' % TUR)
OS = 512
orm = np.zeros((OS, OS, 3), np.float32); Ls = np.asarray(Image.fromarray(base8).convert('L').resize((OS, OS), Image.LANCZOS), np.float32) / 255
oldorm = [im for im in bpy.data.images if 'orm' in im.name][0]
oo = np.array(oldorm.pixels[:]).reshape(-1, 4)
rough = float(np.median(oo[:, 1])); metal = float(np.median(oo[:, 2]))
orm[..., 0] = 1.0; orm[..., 1] = np.clip(rough - 0.18 * (Ls - 0.4), 0.3, 1); orm[..., 2] = metal
em = np.asarray(Image.fromarray((np.clip(atlas_e, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((OS, OS), Image.LANCZOS), np.float32) / 255
def mk(name, arr, nc=False):
    im = bpy.data.images.new(name, arr.shape[1], arr.shape[0], alpha=False)
    if nc: im.colorspace_settings.name = 'Non-Color'
    a = np.concatenate([arr, np.ones(arr.shape[:2] + (1,), np.float32)], -1)[::-1]
    im.pixels = a.astype(np.float32).ravel().tolist(); im.pack(); return im
for _im in list(bpy.data.images): bpy.data.images.remove(_im)
base_img = mk('sd_ast_base', (atlas_c.clip(0, 1)))
nm_img = mk('sd_ast_nrm', nrm8 / 255.0, True)
orm_img = mk('sd_ast_orm', orm, True)
em_img = mk('sd_ast_emit', (em ** 2.2), False)
mat = B.gltf_body_material('ast_' + TUR + '_atlas', base_img, orm_img, nm_img, em_img)
for _o in list(bpy.data.objects):
    if _o.type == 'EMPTY' and _o.name.startswith('SD_ast_'): bpy.data.objects.remove(_o, do_unlink=True)   # .001 eki olmasın
root = bpy.data.objects.new('SD_ast_' + TUR, None); bpy.context.scene.collection.objects.link(root)
keep = []
for src, tgt in news:
    name = src.name.split('.')[0]
    bpy.data.objects.remove(src, do_unlink=True)
    tgt.name = name; tgt.data.name = name
    B.assign_single(tgt, mat); geo.set_smooth_by_angle(tgt, 75)
    tgt.parent = root; keep.append(tgt)
print(export.export_glb(dst_glb, keep + [root]), [(o.name, len(o.data.polygons)) for o in keep])
