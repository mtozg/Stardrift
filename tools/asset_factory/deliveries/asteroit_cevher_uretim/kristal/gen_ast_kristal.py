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
    'kristal': dict(rock=[0.115, 0.066, 0.058], rust=[0.24, 0.10, 0.075], steel=[0.50, 0.03, 0.08], steel_k=1.0, metal=0.0, shard=0.0,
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
    rng = np.random.default_rng(900 + vid)
    ax = np.array([1.0, rng.uniform(0.5, 0.8), rng.uniform(0.4, 0.7)]) * (1.0, 1.0, 1.0)
    ax = ax[rng.permutation(3)]
    q = dirs * ax
    base = 1.0 + (fbm(q * (1.3 + 0.5 * vid) + vid * 5.1, 11 + vid, 4) - 0.5) * 0.85
    ridge = 1 - np.abs(fbm(q * 3.0 + 9.7, 31 + vid, 3) * 2 - 1)
    r = base + (ridge - 0.5) * 0.16
    # kraterler
    cr = np.zeros(len(dirs))
    for _ in range(22 if TUR == 'kristal' else 14):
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
    r += (fbm(q * 14 + 3.3, 51 + vid, 3) - 0.5) * (0.06 if TUR == 'kristal' else 0.025) + (fbm(q * 34 + 1.1, 61 + vid, 2) - 0.5) * (0.035 if TUR == 'kristal' else 0.0)
    ck = np.exp(-(np.abs(fbm(q * 4.2 + 60, 123 + vid, 3) - 0.5) / (0.03 if TUR == 'kristal' else 0.018)) ** 1.5)   # ince keskin çatlaklar
    r -= (0.09 if TUR == 'kristal' else 0.04) * ck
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
    col = col * (1 - 0.8 * ck2[:, None])
    col = col * (0.75 + 0.5 * np.clip(0.5 + cr2 * 5, 0, 1)[:, None]) * (0.9 + 0.2 * np.clip((ridge2 - 0.5) * 4, 0, 1)[:, None])      # krater içi koyu, kenar açık, tozlu sırtlar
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


def prism(bm, uvl, org, ax_, length, rad, sides, chamfer, strip=0, collar=False, broken=False):
    """altıgen kristal: taban halkası, gövde, (isteğe bağlı) pah halkası, sivri uç. UV: atlas karosu 4 (sağ alt); v = yükseklik (taban koyu -> uç parlak)"""
    a = Vector(ax_).normalized(); t = Vector((0, 0, 1)) if abs(a.z) < 0.9 else Vector((1, 0, 0))
    u_ = a.cross(t).normalized(); v_ = a.cross(u_).normalized()
    def ring(h, r, rot=0.0):
        return [bm.verts.new(Vector(org) + a * h + (u_ * math.cos(2 * math.pi * (i + rot) / sides) + v_ * math.sin(2 * math.pi * (i + rot) / sides)) * r) for i in range(sides)]
    rings = [(ring(-0.12 * length, rad), 0.0), (ring(0.74 * length, rad * 0.94), 0.62)]
    if chamfer: rings.append((ring(0.90 * length, rad * 0.58), 0.84))
    apex = bm.verts.new(Vector(org) + a * length * (0.86 if broken else 1.0) + (u_ * 0.55 * rad if broken else Vector((0, 0, 0))))
    def uvset(f, hs, ks):
        for lp, (h, k) in zip(f.loops, zip(hs, ks)):
            lp[uvl].uv = (0.5 + 0.5 * ((strip + k) / 5.0), 0.5 * h)
    for (r0, h0), (r1, h1) in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            f = bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            uvset(f, [h0, h0, h1, h1], [i / sides, (i + 1) / sides, (i + 1) / sides, i / sides])
    rl, hl = rings[-1]
    for i in range(sides):
        j = (i + 1) % sides
        f = bm.faces.new([rl[i], rl[j], apex])
        uvset(f, [hl, hl, (0.5 if broken else 1.0)], [i / sides, (i + 1) / sides, (i + 0.5) / sides])
    if collar:   # kırık yuva: taban çevresinde koyu kaya yakası (kristal yüzeye yapışık durmasın)
        cb = ring(-0.16 * length, rad * 2.0, 0.5); ct = ring(0.14 * length, rad * 1.3, 0.5)
        for i in range(sides):
            j = (i + 1) % sides
            f = bm.faces.new([cb[i], cb[j], ct[j], ct[i]])
            for lp in f.loops: lp[uvl].uv = (0.5 + 0.5 * (0.15 + 0.7 * ((i * 7 + strip) % 5) / 5.0), 0.5 * (0.02 + 0.05 * (lp.vert.co - Vector(org)).dot(a) / length + 0.03))
    cap = bm.faces.new(rings[0][0][::-1])
    for lp in cap.loops: lp[uvl].uv = (0.5 + 0.25, 0.01)


def cluster_dirs(vid):
    rng = np.random.default_rng(700 + vid)
    out_ = []
    for i_ in range(4):
        d = rng.normal(size=3)
        if i_ < 2: d = d + np.array([0.0, -1.8, 0.5])
        d /= np.linalg.norm(d); out_.append(d)
    return out_


def add_crystals(obj, vid, lite):
    rng = np.random.default_rng(710 + vid)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    for d in cluster_dirs(vid):
        rr = shape(d[None], vid)[0][0] * 0.9
        base = d * rr
        n = 3 if lite else 5
        for k in range(n):
            tilt = 0.0 if k == 0 else rng.uniform(0.35, 0.7)
            ph = rng.uniform(0, 6.28)
            t = np.array([1, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1, 0])
            p1 = np.cross(d, t); p1 /= np.linalg.norm(p1); p2 = np.cross(d, p1)
            ax_ = d * math.cos(tilt) + (p1 * math.cos(ph) + p2 * math.sin(ph)) * math.sin(tilt)
            sc = [1.0, 0.78, 0.66, 0.52, 0.42][k]
            prism(bm, uvl, base + (p1 * math.cos(ph + 1.0) + p2 * math.sin(ph + 1.0)) * (0.0 if k == 0 else 0.10) , ax_, 0.95 * sc * rng.uniform(0.9, 1.1), 0.165 * (0.55 + 0.45 * sc), 5 if lite else 6, not lite, int(rng.integers(0, 5)), (k == 0 and not lite), bool(rng.random() < 0.4))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new('cr'); bm.to_mesh(me); bm.free()
    co = bpy.data.objects.new('cr', me); bpy.context.scene.collection.objects.link(co)
    for ob_ in bpy.context.view_layer.objects: ob_.select_set(False)
    co.select_set(True); obj.select_set(True); bpy.context.view_layer.objects.active = obj
    with bpy.context.temp_override(active_object=obj, object=obj, selected_objects=[obj, co], selected_editable_objects=[obj, co]):
        bpy.ops.object.join()
    return obj


def ore_crystal(vid):
    rng = np.random.default_rng(800 + vid)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.42)
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (0.5 + 0.5 * rng.uniform(0.05, 0.95), 0.5 * rng.uniform(0.0, 0.09))
    for v in bm.verts:
        v.co = Vector((v.co.x * 1.15, v.co.y * 0.85, v.co.z * 0.7)) * (0.8 + 0.4 * hash3(int(v.co.x * 99), int(v.co.y * 99), int(v.co.z * 99), vid))
    for k in range(6):
        ang = rng.uniform(0, 6.28); tilt = rng.uniform(0.0, 0.7) if k else 0.0
        ax_ = np.array([math.sin(tilt) * math.cos(ang), math.sin(tilt) * math.sin(ang), math.cos(tilt)])
        sc = [1.0, 0.8, 0.65, 0.55, 0.45, 0.4][k]
        prism(bm, uvl, np.array([rng.uniform(-0.2, 0.2), rng.uniform(-0.12, 0.12), 0.05]), ax_, 0.95 * sc, 0.17 * (0.6 + 0.4 * sc), 6, True, int(rng.integers(0, 5)), k == 0, bool(rng.random() < 0.4))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f'ore{vid}'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f'ore{vid}', me); bpy.context.scene.collection.objects.link(ob)
    return ob


geo.reset_scene()
res = {}
his, lod0, lod1, ores = [], [], [], []
atlas_base = np.zeros((ATLAS, ATLAS, 3), np.uint8); atlas_base[:] = (60, 40, 30)
atlas_nrm = np.zeros((ATLAS, ATLAS, 3), np.uint8); atlas_nrm[:] = (128, 128, 255)
for vid in range(3):
    hi = build_hi(vid); his.append(hi)
    l0 = decimate_copy(hi, 772, f'AST_{TUR}_{vid + 1}_LOD0')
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
    ns = (np.clip(0.5 + (pn - 0.5) * np.array([1.0, 1.0, 1.0]), 0, 1) * 255).astype(np.uint8)[::-1]      # kristal kayası: yumuşatılmış normal (ıslak/plastik parlaklık yok)
    atlas_base[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE] = cs
    atlas_nrm[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE] = ns
    # UV'yi atlas karosuna taşı (Blender v yukarı: üst satır r=0 -> v aralığı [1-(r+1)/2, 1-r/2])
    uvl = l0.data.uv_layers.active.data
    for lp in uvl:
        u, v = lp.uv; lp.uv = ((c + u) / 2.0, 1.0 - (r + 1 - v) / 2.0)
    l0.data.materials.clear()
    l1 = decimate_copy(l0, 184, f'AST_{TUR}_{vid + 1}_LOD1')
    add_crystals(l0, vid, False); add_crystals(l1, vid, True)
    lod0.append(l0); lod1.append(l1)
    res[f'AST_{TUR}_{vid + 1}'] = {'LOD0': len(l0.data.polygons), 'LOD1': len(l1.data.polygons)}
# cevher parçaları: atlasın 4. karosu (r=1,c=1): düz turuncu-demir doku + parlak damar
r4, c4 = 1, 1
ys, xs = np.mgrid[0:TILE, 0:TILE] / TILE
ng = fbm(np.stack([xs.ravel() * 6, ys.ravel() * 6, np.full(xs.size, 2.0)], 1), 7, 4).reshape(TILE, TILE)
hp = (1 - ys)                                   # karo içi: üst satır = uç (hp=1)
col0 = np.array([0.10, 0.008, 0.02]); col1 = np.array([0.62, 0.03, 0.08]); col2 = np.array([0.98, 0.30, 0.38])
t_ = np.clip(hp, 0, 1)[..., None]
cr_col = np.where(t_ < 0.6, col0 + (col1 - col0) * (t_ / 0.6), col1 + (col2 - col1) * ((t_ - 0.6) / 0.4))
NS = 5
strip = np.floor(xs * NS).astype(int); facet = np.floor(xs * NS * 6).astype(int); ff = (xs * NS * 6) % 1.0
fam = np.array([[0.0, 0.0, 0.0], [0.0, -0.02, 0.12], [0.22, 0.08, -0.04], [0.30, 0.22, 0.24], [-0.22, -0.01, 0.0]])   # yakut / karmin-magenta / turuncu-kırmızı / soluk pembe kuvars / koyu garnet
cr_col = cr_col + fam[strip] * np.clip(t_, 0, 1)
rngb = np.random.default_rng(5); shade = rngb.uniform(0.65, 1.2, NS * 6)[facet]
glow = 1.0 + 0.3 * (1 - np.abs(ff - 0.5) * 2) * np.clip(hp * 1.6, 0, 1)
streak = 0.78 + 0.44 * fbm(np.stack([xs.ravel() * 60, ys.ravel() * 4, np.full(xs.size, 4.0)], 1), 9, 3).reshape(TILE, TILE)
cloud = 0.7 + 0.6 * fbm(np.stack([xs.ravel() * 18, ys.ravel() * 9, np.full(xs.size, 7.0)], 1), 21, 4).reshape(TILE, TILE)      # bulutlu inklüzyonlar
cr_col = cr_col * (shade * streak * glow * cloud)[..., None]
fr = (np.abs(hp - 0.5) < 0.04)                                                   # kırık uç bandı: mat, soluk
cr_col[fr] = cr_col[fr] * 0.55 + 0.22 * np.array([0.9, 0.7, 0.7])
crk = np.clip((0.5 - np.abs(fbm(np.stack([xs.ravel() * 14, ys.ravel() * 14, np.full(xs.size, 3.0)], 1), 31, 3).reshape(TILE, TILE) - 0.5) / 0.03), 0, 1) * 0.5 * (hp > 0.1)
cr_col = cr_col * (1 - crk[..., None] * 0.8) + crk[..., None] * 0.15 * np.array([1.0, 0.8, 0.8])      # iç çatlaklar (açık çizgiler)
dk = hp < 0.1
cr_col[dk] = (np.array([0.10, 0.07, 0.08]) + 0.07 * ng[dk][:, None] * np.array([1.0, 0.7, 0.7]))      # kırık kaya / yuva (kırmızımsı koyu)
atlas_base[r4 * TILE:(r4 + 1) * TILE, c4 * TILE:(c4 + 1) * TILE] = (np.clip(cr_col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
for vid in range(3):
    o = ore_crystal(vid); o.name = f'ORE_{TUR}_{vid + 1}'
    o.scale = Vector((0.8, 0.8, 0.8))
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
orm = np.zeros((OS, OS, 3), np.float32); orm[..., 0] = 1; orm[..., 1] = 1.0 - 0.1 * metal; orm[:OS // 2, OS // 2:, 1] = 0.34; orm[..., 2] = 0.04 + PAL['metal'] * metal
orm_img = bpy.data.images.new('sd_ast_orm', OS, OS, alpha=False); orm_img.colorspace_settings.name = 'Non-Color'
orm_img.pixels = np.concatenate([orm, np.ones((OS, OS, 1), np.float32)], -1).ravel().tolist(); orm_img.pack()
mat = B.gltf_body_material('ast_' + TUR + '_atlas', base_img, orm_img, nm_img)
allobs = lod0 + lod1 + ores
for ob in allobs:
    B.assign_single(ob, mat)
    geo.set_smooth_by_angle(ob, 45)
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
json.dump({'ast_dim': max(lod0[1].dimensions) * 2.5, 'ore_dim': max(ores[1].dimensions) * 0.5}, open(os.path.join(out, 'sim.json'), 'w')); lod0[1].scale = (2.5, 2.5, 2.5); ores[1].scale = (0.5, 0.5, 0.5); ores[1].location = (2.2, 0, -1.6)
R.rig_lookdev(10)
for nm, d in (('oyun_yakin_11m', 11), ('oyun_uzak_45m', 45)):
    cam = R.camera(nm, (0, -d, 1.2), (0.5, 0, -0.3), 40)
    R.render(os.path.join(out, nm + '.png'), cam, (1280, 720), 24, view='Standard', transparent=False, bounces=2)
