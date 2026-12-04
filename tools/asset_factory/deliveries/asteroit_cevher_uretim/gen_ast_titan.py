"""ast_demir: 3 asteroit varyantı (LOD0 ~1500 / LOD1 ~400 üçgen), 3 cevher parçası (<=300 üçgen), tek atlas (base1024 + normal1024 + ORM256).
Kullanım: python gen_ast_tur.py <çıktı_klasörü> [--tur demir|kristal] [--fast]
Yöntem: yüksek poligon ikosfer (fbm kaydırma + kraterler + elipsoid) -> Decimate (LOD0, LOD1) -> smart UV -> atlas karosu -> Cycles bake (normal + renk)."""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import numpy as np
import bpy, bmesh
from mathutils import Vector
from PIL import Image
from core import geo, export, bake as B, render as R

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
TUR = sys.argv[sys.argv.index('--tur') + 1] if '--tur' in sys.argv else 'demir'
PAL = {
    'demir': dict(rock=[0.17, 0.125, 0.09], rust=[0.36, 0.215, 0.105], steel=[0.43, 0.38, 0.33], steel_k=1.0, metal=0.5, shard=0.0,
                  ore=([0.22, 0.14, 0.08], [0.38, 0.25, 0.13], [0.52, 0.43, 0.33])),     # cevher: pas-kahve
    'titan': dict(rock=[0.075, 0.08, 0.10], rust=[0.17, 0.18, 0.22], steel=[0.45, 0.46, 0.50], steel_k=1.0, metal=0.0, shard=0.0,
                  ore=([0.12, 0.11, 0.20], [0.30, 0.24, 0.50], [0.78, 0.70, 0.98])),     # titan: koyu gunmetal + gümüş titanyum + mor damar
    'kristal': dict(rock=[0.06, 0.055, 0.07], rust=[0.15, 0.09, 0.12], steel=[0.72, 0.035, 0.10], steel_k=1.0, metal=0.0, shard=0.22,
                    ore=([0.40, 0.04, 0.08], [0.55, 0.07, 0.12], [0.95, 0.55, 0.58])),   # cevher: kırmızı kristal
}[TUR]
FAST = '--fast' in sys.argv
ATLAS, TILE = 1024, 512
HI_SUB = 5 if FAST else 6


def hash3(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def vnoise(p, seed):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                r = r + w * hash3(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return r


def fbm(p, seed, oct=5, lac=2.0):
    a, s, t = 0.5, 1.0, 0
    for o in range(oct):
        t = t + a * vnoise(p * s, seed + o * 17); a *= 0.5; s *= lac
    return t


def shape(dirs, vid):
    """birim yön -> yarıçap (nesne uzayı) + renk alanları"""
    rng = np.random.default_rng((900 if TUR == 'demir' else 1300) + vid)
    ax = np.array([1.0, rng.uniform(0.5, 0.8), rng.uniform(0.4, 0.7)]) * (1.0, 1.0, 1.0)
    ax = ax[rng.permutation(3)]
    q = dirs * ax
    base = 1.0 + (fbm(q * (1.3 + 0.5 * vid) + vid * 5.1, 11 + vid, 4) - 0.5) * 0.85
    ridge = 1 - np.abs(fbm(q * 3.0 + 9.7, 31 + vid, 3) * 2 - 1)
    r = base + (ridge - 0.5) * 0.16
    # kraterler
    cr = np.zeros(len(dirs))
    for _ in range(14):
        c = rng.normal(size=3); c /= np.linalg.norm(c)
        rad = rng.uniform(0.2, 0.5); dep = rng.uniform(0.08, 0.2)
        cos = dirs @ c; ang = np.arccos(np.clip(cos, -1, 1))
        t = ang / rad
        bowl = np.where(t < 1, -dep * (1 - t ** 2), 0)
        rim = np.where((t >= 1) & (t < 1.35), dep * 0.35 * (1 - (t - 1) / 0.35), 0)
        cr += bowl + rim
    r = r + cr
    # kırık yüzler: rastgele düzlemler (min) -> keskin kırık kenarlar, düz facet yerine kaya bloğu
    for _ in range(7):
        n_ = rng.normal(size=3); n_ /= np.linalg.norm(n_); off = rng.uniform(0.62, 0.8) * ax.max()
        dn_ = dirs @ n_
        lim = np.where(dn_ > 0.05, off / np.maximum(dn_, 0.05), 1e9)
        r = np.minimum(r * ax.max(), lim) / ax.max()
    if '--m4' in sys.argv:
        for _ in range(5 if TUR != 'titan' else 5):                              # ek kırık düzlemler (sert kenarlar)
            n_ = rng.normal(size=3); n_ /= np.linalg.norm(n_); off = rng.uniform(0.7, 0.88) * ax.max()
            dn_ = dirs @ n_; lim = np.where(dn_ > 0.05, off / np.maximum(dn_, 0.05), 1e9)
            r = np.minimum(r * ax.max(), lim) / ax.max()
        for _ in range(9 if TUR != 'titan' else 2):                              # sivri kırık çıkıntılar (koni/kama)
            c = rng.normal(size=3); c /= np.linalg.norm(c)
            ang = np.arccos(np.clip(dirs @ c, -1, 1)); rad = rng.uniform(0.16, 0.30); hh = rng.uniform(0.10, 0.22)
            t = np.clip(ang / rad, 0, 1); r += hh * (1 - t) ** 1.3 * (1.0 + 0.25 * np.sin(ang * 31 + rng.uniform(0, 6)))
    r += (fbm(q * 14 + 3.3, 51 + vid, 3) - 0.5) * 0.025
    ck = np.exp(-(np.abs(fbm(q * 4.2 + 60, 123 + vid, 3) - 0.5) / 0.018) ** 1.5)   # ince keskin çatlaklar
    r -= 0.04 * ck
    if PAL['shard'] > 0:
        cm = np.clip((fbm(q * 7 + 40 + vid, 91, 4) - 0.56) * 6, 0, 1) * (0.5 + 0.5 * np.clip((ridge - 0.5) * 3, 0, 1))
        r += PAL['shard'] * cm * (0.6 + 0.8 * ridge)
    return r * ax.max(), cr, ridge, fbm(q * 4.0 + 20, 77 + vid, 3), ck


def build_hi(vid):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=HI_SUB, radius=1.0)
    co = np.array([v.co[:] for v in bm.verts]); n = np.linalg.norm(co, axis=1, keepdims=True); dirs = co / n
    r, cr, ridge, cn, ck = shape(dirs, vid)
    for v, d, rr in zip(bm.verts, dirs, r):
        v.co = Vector(d * rr)
    me = bpy.data.meshes.new(f'hi{vid}'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f'hi{vid}', me); bpy.context.scene.collection.objects.link(ob)
    geo.set_smooth_by_angle(ob, 80)
    # renk: pas-kahve taş + metalik demir lekeleri (renk niteliği -> hi malzeme)
    d2 = np.array([v.co[:] for v in ob.data.vertices]); dn = d2 / np.linalg.norm(d2, axis=1, keepdims=True)
    _, cr2, ridge2, cn2, ck2 = shape(dn, vid)
    iron = np.clip((fbm(dn * 7 + 40 + vid, 91, 4) - 0.56) * 6, 0, 1) * (0.5 + 0.5 * np.clip((ridge2 - 0.5) * 3, 0, 1))
    dark = np.clip(0.5 + cr2 * 4, 0, 1)
    rock = np.array(PAL['rock']); rust = np.array(PAL['rust']); steel = np.array(PAL['steel'])
    mix = np.clip((cn2 - 0.35) * 2.2, 0, 1)[:, None]
    col = rock * (1 - mix) + rust * mix
    col = col * (1 - iron[:, None]) + steel * iron[:, None]
    col = col * (0.5 + 0.7 * dark[:, None]) * (0.8 + 0.45 * ridge2[:, None])
    col = col * (1 - 0.65 * ck2[:, None])
    att = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(col):
        att.data[i].color = (*np.clip(c, 0, 1), 1)
    m = bpy.data.materials.new(f'himat{vid}'); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']; ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
    nt.links.new(ca.outputs['Color'], bs.inputs['Base Color']); ob.data.materials.append(m)
    return ob


def decimate_copy(ob, tris, name):
    c = ob.copy(); c.data = ob.data.copy(); c.name = name; bpy.context.scene.collection.objects.link(c)
    bpy.context.view_layer.objects.active = c
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(c.data); bm.free()
    dc = c.modifiers.new('d', 'DECIMATE'); dc.decimate_type = 'COLLAPSE'; dc.ratio = tris / len(c.data.polygons)
    geo.apply_modifier(c, dc)
    return c


def ore_chunk(vid):
    """cevher parçası: gövdeden kırılmış sivri kaya (<=300 üçgen), düz-kenarlı (facet) gölgeleme"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    rng = np.random.default_rng(500 + vid)
    ax = np.array([1.0, rng.uniform(0.6, 0.85), rng.uniform(0.5, 0.75)])
    for v in bm.verts:
        d = np.array(v.co[:]); d /= np.linalg.norm(d)
        k = 0.8 + 0.5 * vnoise(np.array([d * 2.2 + vid * 3.1]), 5)[0] + 0.25 * (hash3(int(d[0] * 50), int(d[1] * 50), int(d[2] * 50), vid) - 0.5)
        v.co = Vector(d * ax * k)
    me = bpy.data.meshes.new(f'ore{vid}'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f'ore{vid}', me); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    dc = ob.modifiers.new('d', 'DECIMATE'); dc.decimate_type = 'COLLAPSE'; dc.ratio = 260 / len(ob.data.polygons)
    geo.apply_modifier(ob, dc)
    return ob


geo.reset_scene()
res = {}
his, lod0, lod1, ores = [], [], [], []
atlas_base = np.zeros((ATLAS, ATLAS, 3), np.uint8); atlas_base[:] = (60, 40, 30)
atlas_nrm = np.zeros((ATLAS, ATLAS, 3), np.uint8); atlas_nrm[:] = (128, 128, 255)
for vid in range(3):
    hi = build_hi(vid); his.append(hi)
    l0 = decimate_copy(hi, 1500, f'AST_{TUR}_{vid + 1}_LOD0')
    l0.data.materials.clear()
    # UV
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = l0; l0.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.012); bpy.ops.object.mode_set(mode='OBJECT')
    # tek malzeme + hedef görüntü, bake
    m = bpy.data.materials.new(f'lo{vid}'); m.use_nodes = True; l0.data.materials.append(m)
    nrm = B.bake_normal_from_high(l0, hi, TILE, cage=0.06, ray=0.2, samples=2 if FAST else 8)
    # renk: hi renk niteliğinden bake (DIFFUSE/COLOR)
    imgc = bpy.data.images.new(f'col{vid}', TILE, TILE, alpha=False)
    nt = m.node_tree; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = imgc
    for n in nt.nodes: n.select = False
    tn.select = True; nt.nodes.active = tn
    sc = bpy.context.scene; bk = sc.render.bake
    bk.use_selected_to_active = True; bk.cage_extrusion = 0.06; bk.max_ray_distance = 0.2; bk.margin = 12; bk.margin_type = 'EXTEND'; bk.use_clear = True
    bk.use_pass_direct = bk.use_pass_indirect = False; bk.use_pass_color = True
    for o in bpy.context.view_layer.objects: o.select_set(False)
    hi.select_set(True); l0.select_set(True); bpy.context.view_layer.objects.active = l0
    sc.cycles.samples = 2
    with bpy.context.temp_override(active_object=l0, object=l0, selected_objects=[l0, hi], selected_editable_objects=[l0, hi]):
        bpy.ops.object.bake(type='DIFFUSE')
    bk.use_selected_to_active = False
    pc = np.array(imgc.pixels[:]).reshape(TILE, TILE, 4)[..., :3]
    pn = np.array(nrm.pixels[:]).reshape(TILE, TILE, 4)[..., :3]
    r, c = divmod(vid, 2)
    # Blender görüntüsü alttan başlar: atlas satır 0 = üst
    def to_img(p): return (np.clip(p, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1] if False else None
    cs = (np.clip(pc, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]
    ns = (np.clip(pn, 0, 1) * 255).astype(np.uint8)[::-1]
    atlas_base[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE] = cs
    atlas_nrm[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE] = ns
    # UV'yi atlas karosuna taşı (Blender v yukarı: üst satır r=0 -> v aralığı [1-(r+1)/2, 1-r/2])
    uvl = l0.data.uv_layers.active.data
    for lp in uvl:
        u, v = lp.uv; lp.uv = ((c + u) / 2.0, 1.0 - (r + 1 - v) / 2.0)
    l0.data.materials.clear()
    l1 = decimate_copy(l0, 400, f'AST_{TUR}_{vid + 1}_LOD1')
    lod0.append(l0); lod1.append(l1)
    res[f'AST_{TUR}_{vid + 1}'] = {'LOD0': len(l0.data.polygons), 'LOD1': len(l1.data.polygons)}
# ---- m3 malzeme turu: kabuk plakaları, pas lekeleri, çıplak çelik, sert kenarlar (şekil değişmez; yalnız doku + normal)
def _cells(shape_, scale, seed, warp=0.0, stretch=1.0, shear=0.0):
    rng_ = np.random.RandomState(seed); n_ = int(scale)
    pts = rng_.rand(n_, n_, 2); ids = rng_.rand(n_, n_)
    ys_, xs_ = np.mgrid[0:shape_, 0:shape_] / shape_ * n_
    if warp > 0:
        g = np.mgrid[0:shape_, 0:shape_] / shape_
        def _w(sd):
            return (fbm(np.stack([g[1].ravel() * 3.0, g[0].ravel() * 3.0, np.full(g[0].size, float(sd))], 1), sd, 3).reshape(shape_, shape_) - 0.5) * 2 * warp
        xs_ = xs_ + _w(seed + 1); ys_ = ys_ + _w(seed + 2)
    xs_, ys_ = xs_ + shear * ys_, ys_ * stretch
    f1 = np.full((shape_, shape_), 9.0); f2 = np.full((shape_, shape_), 9.0); cid = np.zeros((shape_, shape_))
    ci, cj = np.floor(ys_).astype(int), np.floor(xs_).astype(int)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            ii, jj = (ci + di) % n_, (cj + dj) % n_
            py = ci + di + pts[ii, jj, 0]; px = cj + dj + pts[ii, jj, 1]
            d = np.hypot(ys_ - py, xs_ - px)
            upd = d < f1
            f2 = np.where(upd, f1, np.minimum(f2, d)); cid = np.where(upd, ids[ii, jj], cid); f1 = np.where(upd, d, f1)
    return f1, f2, cid
def _sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def m3_detail(col_u8, nrm_u8, seed):
    T = col_u8.shape[0]
    lin = (col_u8.astype(np.float32) / 255.0) ** 2.2
    yy, xx = np.mgrid[0:T, 0:T] / T
    def nz(sc, sd, oc=4): return fbm(np.stack([xx.ravel() * sc, yy.ravel() * sc, np.full(xx.size, float(sd))], 1), sd, oc).reshape(T, T)
    if '--m4' in sys.argv:                                               # m4: düzensiz plaka boyutu (3 ölçek, alçak frekanslı maskeyle karışık), bükülmüş + gerilmiş hücreler
        A = _cells(T, 9, seed, 1.1, 1.5, 0.35); Bc = _cells(T, 16, seed + 3, 1.0, 0.8, -0.5); Cc = _cells(T, 29 if TUR != 'titan' else 13, seed + 6, 0.8, 1.2, 0.2)
        sel = nz(2.2, seed + 31, 3)
        wA = (sel < 0.42)[..., None]; wC = (sel > 0.58)[..., None]
        def pick(i): return np.where(wA[..., 0], A[i], np.where(wC[..., 0], Cc[i], Bc[i]))
        f1, f2, cid = pick(0), pick(1), pick(2)
        g1, g2, gid = _cells(T, 52, seed + 50, 0.6, 1.0, 0.0)
    else:
        f1, f2, cid = _cells(T, 19, seed); g1, g2, gid = _cells(T, 46, seed + 50)
    edge = f2 - f1; edge2 = g2 - g1
    rust = np.array([0.34, 0.145, 0.06]); oxide = np.array([0.045, 0.038, 0.034]); steel = np.array([0.36, 0.355, 0.35]); sand = np.array([0.15, 0.105, 0.075])
    if TUR == 'titan':
        rust = np.array([0.12, 0.125, 0.15]); oxide = np.array([0.022, 0.024, 0.03]); steel = np.array([0.34, 0.35, 0.38]); sand = np.array([0.22, 0.20, 0.28])
    tint = lin.copy()
    for lo_, hi2, c_ in ((0.0, 0.22, rust), (0.22, 0.5, oxide), (0.5, 0.8, None), (0.8, 0.92, sand), (0.92, 1.01, steel)):
        msk = ((cid >= lo_) & (cid < hi2))[..., None]
        if c_ is not None:
            vary = c_ * (0.75 + 0.5 * nz(9, seed + 3)[..., None])
            tint = np.where(msk, lin * 0.55 + vary * 0.45, tint)
    # küçük plaka tonu
    tint = tint * ((0.78 + 0.5 * gid[..., None]) if TUR != 'titan' else (0.93 + 0.14 * gid[..., None]))
    # çıplak çelik fırçalı çizgiler (plakaların bir kısmında)
    brush = nz(2, seed + 9, 2)
    streak = fbm(np.stack([xx.ravel() * 3, yy.ravel() * 90, np.full(xx.size, 5.0 + seed)], 1), 21 + seed, 3).reshape(T, T)
    is_steel = (cid >= 0.92)[..., None]
    tint = np.where(is_steel, tint * (0.7 + 0.6 * streak[..., None]), tint)
    # pas lekeleri (turuncu-kırmızı, alçak frekans)
    bl = np.clip((nz(4.5, seed + 11) - 0.5) * 5, 0, 1)[..., None]
    bcol = np.array([0.40, 0.16, 0.06]) if TUR != 'titan' else np.array([0.10, 0.11, 0.16])
    tint = tint * (1 - 0.4 * bl) + bcol * 0.4 * bl
    if TUR == 'titan':                                                   # mor titanyum damarları (ince, dallı)
        vn = nz(6.5, seed + 41, 4); vein = np.clip(1 - np.abs(vn - 0.5) / 0.015, 0, 1) ** 1.1; halo = np.clip(1 - np.abs(vn - 0.5) / 0.06, 0, 1) ** 2
        vn2 = nz(11, seed + 43, 3); vein2 = np.clip(1 - np.abs(vn2 - 0.5) / 0.011, 0, 1)
        vn3 = nz(17, seed + 53, 3); vein3 = np.clip(1 - np.abs(vn3 - 0.5) / 0.009, 0, 1)
        vm = np.clip(vein + 0.8 * vein2 + 0.6 * vein3, 0, 1)[..., None] * np.clip((nz(2.5, seed + 47) - 0.15) * 3, 0, 1)[..., None]
        hm = (halo * np.clip((nz(2.5, seed + 47) - 0.15) * 3, 0, 1))[..., None]
        tint = tint * (1 - 0.18 * hm) + np.array([0.16, 0.08, 0.34]) * 0.18 * hm
        tint = tint * (1 - 0.95 * vm) + np.array([0.80, 0.50, 1.0]) * 0.95 * vm
    # kenar çizgisi: koyu çatlak + yanında açık dudak
    cm_ = np.clip((nz(7, seed + 23) - 0.38) * 4, 0.15, 1); crack = (1 - _sm(0.015, 0.05, edge)) * cm_; lip = _sm(0.05, 0.09, edge) * (1 - _sm(0.09, 0.18, edge)) * cm_
    tint = tint * (1 - 0.65 * crack[..., None]) * (1 + 0.3 * lip[..., None])
    crack2 = (1 - _sm(0.025, 0.07, edge2)) * cm_
    tint = tint * (1 - (0.35 if TUR != 'titan' else 0.08) * crack2[..., None])
    if TUR == 'titan':                                                   # mat taş: ince gren + leke
        gr = nz(70, seed + 61, 2)[..., None]; sp = nz(24, seed + 63, 3)[..., None]
        tint = tint * (0.78 + 0.45 * gr) * (0.85 + 0.3 * sp)
    # kontrast
    tint = np.clip((tint - 0.12) * 1.18 + 0.12, 0, 1)
    out_col = (np.clip(tint, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    # yükseklik: plakalar kabarık, kenarda oyuk + ince gren; normal = baked + gradyan
    h = _sm(0.0, 0.35, edge) * 1.0 + (0.35 if TUR != 'titan' else 0.06) * _sm(0.0, 0.3, edge2) + (0.12 if TUR != 'titan' else 0.55) * nz(60, seed + 17, 3)
    gy, gx = np.gradient(h)
    k = (4.0 if TUR != 'titan' else 2.6) * T / 512
    nt = nrm_u8.astype(np.float32) / 255.0 * 2 - 1
    nt[..., 0] -= gx * k; nt[..., 1] += gy * k
    nt /= np.maximum(np.linalg.norm(nt, axis=-1, keepdims=True), 1e-4)
    out_n = ((nt * 0.5 + 0.5) * 255).astype(np.uint8)
    return out_col, out_n
if '--m3' in sys.argv or '--m4' in sys.argv:
    for vid in range(3):
        r_, c_ = divmod(vid, 2); sl = (slice(r_ * TILE, (r_ + 1) * TILE), slice(c_ * TILE, (c_ + 1) * TILE))
        atlas_base[sl], atlas_nrm[sl] = m3_detail(atlas_base[sl], atlas_nrm[sl], 100 + vid * 7)
# cevher parçaları: atlasın 4. karosu (r=1,c=1): düz turuncu-demir doku + parlak damar
r4, c4 = 1, 1
ys, xs = np.mgrid[0:TILE, 0:TILE] / TILE
ng = fbm(np.stack([xs.ravel() * 6, ys.ravel() * 6, np.full(xs.size, 2.0)], 1), 7, 4).reshape(TILE, TILE)
o0, o1, ov = [np.array(c) for c in PAL['ore']]
ore_col = o0 + (o1 - o0) * ng[..., None]
vein = np.clip((fbm(np.stack([xs.ravel() * 3, ys.ravel() * 3, np.full(xs.size, 9.0)], 1), 3, 3).reshape(TILE, TILE) - 0.58) * 8, 0, 1)
ore_col = ore_col * (1 - 0.7 * vein[..., None]) + ov * 0.7 * vein[..., None]
atlas_base[r4 * TILE:(r4 + 1) * TILE, c4 * TILE:(c4 + 1) * TILE] = (np.clip(ore_col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
if '--m3' in sys.argv or '--m4' in sys.argv:
    _sl = (slice(r4 * TILE, (r4 + 1) * TILE), slice(c4 * TILE, (c4 + 1) * TILE))
    atlas_base[_sl], atlas_nrm[_sl] = m3_detail(atlas_base[_sl], atlas_nrm[_sl], 177)
for vid in range(3):
    o = ore_chunk(vid); o.name = f'ORE_{TUR}_{vid + 1}'
    o.scale = Vector((0.5, 0.5, 0.5)) * 1.0
    for ob_ in bpy.context.view_layer.objects: ob_.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0.02); bpy.ops.object.mode_set(mode='OBJECT')
    for lp in o.data.uv_layers.active.data:
        u, v = lp.uv; lp.uv = (0.5 + u * 0.5, v * 0.5)
    geo.set_smooth_by_angle(o, 50)
    ores.append(o)
    res[o.name] = {'LOD0': len(o.data.polygons)}
# malzeme
base_img = bpy.data.images.new('sd_ast_base', ATLAS, ATLAS, alpha=False)
bp = np.concatenate([(atlas_base / 255.0) ** 2.2, np.ones((ATLAS, ATLAS, 1))], -1)[::-1]
base_img.pixels = bp.astype(np.float32).ravel().tolist(); base_img.pack()
Image.fromarray(atlas_base).save(os.path.join(out, 'atlas_base.png'))
nm_img = bpy.data.images.new('sd_ast_nrm', ATLAS, ATLAS, alpha=False); nm_img.colorspace_settings.name = 'Non-Color'
nm_img.pixels = np.concatenate([atlas_nrm / 255.0, np.ones((ATLAS, ATLAS, 1))], -1)[::-1].astype(np.float32).ravel().tolist(); nm_img.pack()
Image.fromarray(atlas_nrm).save(os.path.join(out, 'atlas_normal.png'))
OS = 512
sm_ = np.array(Image.fromarray(atlas_base).resize((OS, OS), Image.LANCZOS)).astype(np.float32) / 255.0
mx_, mn_ = sm_.max(-1), sm_.min(-1); sat_ = (mx_ - mn_) / np.maximum(mx_, 1e-3)
metal = np.clip((0.45 - sat_) * 3, 0, 1) * np.clip((mx_ - 0.45) * 5, 0, 1)
orm = np.zeros((OS, OS, 3), np.float32); orm[..., 0] = 1; orm[..., 1] = (0.88 if PAL['shard'] == 0 else 0.62) - (0.3 if TUR != 'titan' else -0.06) * metal; orm[..., 2] = 0.04 + PAL['metal'] * metal
orm_img = bpy.data.images.new('sd_ast_orm', OS, OS, alpha=False); orm_img.colorspace_settings.name = 'Non-Color'
orm_img.pixels = np.concatenate([orm, np.ones((OS, OS, 1), np.float32)], -1).ravel().tolist(); orm_img.pack()
mat = B.gltf_body_material('ast_' + TUR + '_atlas', base_img, orm_img, nm_img)
allobs = lod0 + lod1 + ores
for ob in allobs:
    B.assign_single(ob, mat)
    geo.set_smooth_by_angle(ob, 75)
for h in his:
    bpy.data.objects.remove(h, do_unlink=True)
# yerleşim (önizleme dışında GLB'de hepsi orijinde; oyun örnekler)
for i, o in enumerate(lod0): o.location = (i * 2.6, 0, 0)
for i, o in enumerate(lod1): o.location = (i * 2.6, 0, -2.6)
for i, o in enumerate(ores): o.location = (i * 1.2 + 8.5, 0, 0)
for o in allobs: o['sd_role'] = 'body'
size = export.export_glb(os.path.join(out, 'ast_' + TUR + '_v2.glb'), allobs)
res['glb_bytes'] = size
json.dump(res, open(os.path.join(out, 'sayilar.json'), 'w'), indent=1)
# önizleme
lo, hi_ = geo.bounds(allobs); c = (lo + hi_) / 2; rr = (hi_ - lo).length / 2
R.rig_lookdev(rr)
cam = R.camera('p', tuple(c + Vector((0.0, -1.0, 0.45)).normalized() * rr * 2.2), tuple(c), 30)
R.render(os.path.join(out, 'onizleme.png'), cam, (1800, 700), 24 if FAST else 48, view='Standard', transparent=False, bounces=2)
print('TAMAM', json.dumps(res))
# oyun içi benzetim (Lead kadrajı): yakın 11 m, uzak 45 m; asteroit çapı ~5 m varsayımı
import bpy as _b
for o in allobs:
    o.location = (0, 0, 0)
keep = [lod0[0], lod1[0], ores[0]]
for o in allobs:
    o.hide_render = o not in (lod0[1], ores[1])
lod0[1].scale = (2.5, 2.5, 2.5); ores[1].scale = (0.5, 0.5, 0.5); ores[1].location = (2.2, 0, -1.6)
R.rig_lookdev(10)
for nm, d in (('oyun_yakin_11m', 11), ('oyun_uzak_45m', 45)):
    cam = R.camera(nm, (0, -d, 1.2), (0.5, 0, -0.3), 40)
    R.render(os.path.join(out, nm + '.png'), cam, (1280, 720), 24, view='Standard', transparent=False, bounces=2)
