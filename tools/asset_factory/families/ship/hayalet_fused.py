"""Hayalet r004 — BÜTÜNLEŞİK gövde (Mehmet 2026-11-29: "gövdesi plaka plaka kaplanmış gibi, diğer gemiler gibi daha bütün olmalı").
r003 (hayalet_ext) sorunu: gövde üstüne tek tek yapıştırılmış kutu/levha parçaları (sırt plakası, kapaklar, panjur, kanat paneli, perçin kutuları) + hi-poly'de
rastgele yüz kabartması ('plaka' hissi). Çözüm (Yük r011 yöntemi): büyük kütleler Boolean UNION ile TEK yüzey; hava girişi / karın yuvası / sırt ızgarası gövdeden OYULUR;
yüzey ayrıntısı yalnız hi-poly oluklardan (normal haritası) gelir. Silüet, palet (koyu gri-siyah gövde, mor ışık çizgileri, mor cam, amber/kırmızı seyir ışığı), boy (6 m),
ikiz motor ve soket adları r003 ile aynı. Kurulum uzayı: oyun (x yanal, y yukarı, z burun +), L=1; ×S metre, g2b ile Blender."""
import math
import bpy, bmesh
from mathutils import Vector, Matrix
from core import geo
from families.ship.yuk_ext import orient_outward
from families.ship.yuk_fused import loft_bm, box_bm, cyl_bm, tbox_bm, boolean, union_all, diff_all

MATS = ['hayalet_hull', 'hayalet_panel', 'hay_dark', 'hayalet_glass', 'emit_violet2', 'steel_dark', 'gunmetal', 'yuk_rubber', 'yuk_soot', 'emit_violet', 'emit_amber', 'emit_red']
SLOT = {m: i for i, m in enumerate(MATS)}
S = 6.0
M = {'gri': 'hayalet_hull', 'panel': 'hayalet_panel', 'koyu': 'hay_dark', 'cam': 'hayalet_glass', 'mor': 'emit_violet2', 'celik': 'steel_dark', 'metal': 'gunmetal',
     'lastik': 'yuk_rubber', 'is': 'yuk_soot', 'cekirdek': 'emit_violet', 'isik': 'emit_amber', 'kirmizi_isik': 'emit_red'}

HULL = [(-0.46, 0.120, 0.040, 0.030, 0.018, 0.0), (-0.30, 0.160, 0.050, 0.038, 0.024, 0.0), (-0.05, 0.176, 0.056, 0.040, 0.028, 0.0),
        (0.15, 0.156, 0.052, 0.036, 0.026, 0.0), (0.30, 0.100, 0.040, 0.028, 0.020, 0.0), (0.43, 0.044, 0.024, 0.016, 0.012, 0.0), (0.50, 0.012, 0.010, 0.006, 0.004, 0.0)]


def _lin(tab, z, k):
    """HULL tablosundan z'de doğrusal ara değer (k: sütun)"""
    for a, b in zip(tab, tab[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return a[k] + (b[k] - a[k]) * t
    return tab[0][k] if z < tab[0][0] else tab[-1][k]


def hu(z): return _lin(HULL, z, 2)
def hw(z): return _lin(HULL, z, 1) / 2


def _obj(name, bm, mat, mats, role='body'):
    orient_outward(bm)
    for v in bm.verts:
        v.co = geo.g2b(Vector(v.co) * S)
    for f in bm.faces:
        f.material_index = SLOT[M.get(mat, mat)]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in MATS:
        me.materials.append(mats[m])
    ob = bpy.data.objects.new(name, me)
    geo.collection('Asset').objects.link(ob)
    ob['sd_role'] = role
    return ob


def wing_bm(sx, th=0.020):
    """yarı-delta kanat: üst yüz tek düzlem (y yalnız x'e bağlı), ince levha"""
    def yt(x): return -0.012 - 0.008 * (abs(x) - 0.07) / 0.24
    pts = [(0.07, 0.07), (0.31, -0.22), (0.31, -0.34), (0.10, -0.21), (0.07, -0.15)]
    bm = bmesh.new()
    top = [bm.verts.new((sx * x, yt(x), z)) for x, z in pts]
    bot = [bm.verts.new((sx * x, yt(x) - th, z)) for x, z in pts]
    bm.faces.new(top); bm.faces.new(bot[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([top[j], top[i], bot[i], bot[j]])
    return bm


def flap_bm(sx):
    """kanat arka kenarı kumanda yüzeyi: kanat dış hattını 1,5 mm sarar, kalınlık kanatla aynı (+0,0015 her yüz); koyu grafit"""
    def yt(x): return -0.012 - 0.008 * (abs(x) - 0.07) / 0.24 + 0.0015
    pts = [(0.10, -0.145), (0.3115, -0.275), (0.3115, -0.3415), (0.10, -0.2115)]
    bm = bmesh.new()
    top = [bm.verts.new((sx * x, yt(x), z)) for x, z in pts]
    bot = [bm.verts.new((sx * x, yt(x) - 0.023, z)) for x, z in pts]
    bm.faces.new(top); bm.faces.new(bot[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([top[j], top[i], bot[i], bot[j]])
    return bm


def strip_bm(sx, th=0.012, lift=0.0012):
    """kanat hücum kenarı mor şeridi: kanat üst yüzeyinden yalnız 'lift' kadar çıkar (gömme ışık şeridi)"""
    def yt(x): return -0.012 - 0.008 * (abs(x) - 0.07) / 0.24 + lift
    pts = [(0.075, 0.062), (0.305, -0.215), (0.300, -0.205), (0.072, 0.07)]
    bm = bmesh.new()
    top = [bm.verts.new((sx * x, yt(x), z)) for x, z in pts]
    bot = [bm.verts.new((sx * x, yt(x) - th, z)) for x, z in pts]
    bm.faces.new(top); bm.faces.new(bot[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new([top[j], top[i], bot[i], bot[j]])
    return bm


def fin_bm(pts_yz, x, th):
    bm = bmesh.new()
    a = [bm.verts.new((x - th / 2, y, z)) for y, z in pts_yz]
    b = [bm.verts.new((x + th / 2, y, z)) for y, z in pts_yz]
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(len(pts_yz)):
        j = (i + 1) % len(pts_yz)
        bm.faces.new([a[j], a[i], b[i], b[j]])
    return bm


def build(spec, mats):
    P = spec['params']
    D = P.get('groove_depth', 0.0016)       # hi-poly olukların derinliği (L birimi)
    GW = P.get('groove_w', 0.0030)
    # ---------------- çekirdek kütleler (hepsi tek yüzeye UNION)
    hull = _obj('hull', loft_bm(HULL), 'gri', mats)
    parts = []
    canopy = [(0.17, 0.052, 0.060, 0.050, 0.008, 0.0), (0.24, 0.064, 0.074, 0.054, 0.010, 0.0), (0.33, 0.046, 0.060, 0.048, 0.008, 0.0), (0.38, 0.024, 0.048, 0.040, 0.006, 0.0)]
    parts.append(_obj('canopy', loft_bm(canopy), 'cam', mats))                                               # cam gövdeyle aynı yüzeyde (kutu gibi çıkmıyor)
    spine = [(-0.40, 0.052, hu(-0.40) + 0.0, 0.040, 0.014, 0.0), (-0.33, 0.072, hu(-0.33) + 0.008, 0.040, 0.020, 0.0), (-0.05, 0.084, hu(-0.05) + 0.010, 0.040, 0.026, 0.0),
             (0.14, 0.074, hu(0.14) + 0.008, 0.040, 0.022, 0.0), (0.27, 0.030, hu(0.27) + 0.0, 0.030, 0.012, 0.0)]
    parts.append(_obj('spine', loft_bm(spine), 'gri', mats))                                                   # sırt: gövdeyle sürekli, yumuşak yükselen omurga (ayrı plaka değil)
    parts.append(_obj('nacelle_blk', box_bm((0, 0.0, -0.40), (0.10, 0.045, 0.06)), 'gri', mats))
    for sx in (-1, 1):
        parts.append(_obj('wing', wing_bm(sx), 'gri', mats))
        parts.append(_obj('wstrip', strip_bm(sx), 'mor', mats))
        parts.append(_obj('flap', flap_bm(sx), 'koyu', mats))
        parts.append(_obj('wfin', box_bm((sx * 0.31, -0.016, -0.28), (0.012, 0.040, 0.12)), 'gri', mats))       # uç fin (kanatla tek parça)
        parts.append(_obj('wtip', box_bm((sx * 0.31, -0.012, -0.34), (0.012, 0.014, 0.012)), 'mor', mats))
        parts.append(_obj('hline', box_bm((sx * 0.0865, 0.012, -0.08), (0.003, 0.005, 0.24)), 'mor', mats))     # gövde yanı mor çizgi (yüzeyden çok az taşar)
        parts.append(_obj('sline', box_bm((sx * 0.0605, 0.0305, 0.22), (0.004, 0.005, 0.18)), 'mor', mats))
        parts.append(_obj('sline2', box_bm((sx * 0.012, 0.0, 0.40), (0.004, 0.004, 0.08)), 'mor', mats))
    parts.append(_obj('fin', fin_bm([(0.030, -0.20), (0.030, -0.36), (0.092, -0.375), (0.092, -0.335)], 0.0, 0.008), 'gri', mats))   # dikey kuyruk gövdeye gömülü kökle
    parts.append(_obj('fincap', fin_bm([(0.083, -0.335), (0.092, -0.34), (0.092, -0.375), (0.082, -0.37)], 0.0, 0.0105), 'mor', mats))
    ENG = [(-0.045, 0.0), (0.045, 0.0)]
    r = 0.030
    for x, y in ENG:
        parts.append(_obj('nac', cyl_bm((x, y, -0.40), (x, y, -0.485), r * 1.10, r * 1.04, 20), 'koyu', mats))
        parts.append(_obj('collar', cyl_bm((x, y, -0.452), (x, y, -0.440), r * 1.20, r * 1.20, 20, cap=True), 'gri', mats))
    for p in parts:
        boolean(hull, p, 'UNION')
        bpy.data.objects.remove(p)
    core = hull
    # ---------------- oyuklar (gövdeden OYULUR): yan hava girişleri, sırt ızgarası, karın iniş yuvası
    cuts = []
    for sx in (-1, 1):
        cuts.append(_obj('intake', box_bm((sx * 0.0865, 0.016, 0.06), (0.014, 0.022, 0.075)), 'koyu', mats))
    cuts.append(_obj('dvent', box_bm((0.0, hu(-0.10) - 0.002, -0.10), (0.05, 0.008, 0.055)), 'koyu', mats))
    cuts.append(_obj('gear', box_bm((0.0, -0.040, 0.05), (0.05, 0.012, 0.10)), 'koyu', mats))
    diff_all(core, cuts)
    adds = []
    for sx in (-1, 1):
        for i in range(3):                                                  # hava girişi içinde ızgara çubukları (oyuğa oturur)
            adds.append(_obj('gbar', box_bm((sx * 0.0845, 0.007 + i * 0.008, 0.06), (0.0035, 0.0035, 0.07)), 'lastik', mats))
    for i in range(5):                                                      # sırt ızgarası çubukları (oyuk içinde)
        adds.append(_obj('vbar', box_bm((0.0, hu(-0.10) - 0.006, -0.122 + i * 0.011), (0.05, 0.0035, 0.004)), 'lastik', mats))
    adds.append(_obj('gearplate', box_bm((0.0, -0.0425, 0.05), (0.040, 0.0035, 0.08)), 'metal', mats))
    union_all(core, adds)
    # ---------------- hi-poly: oluklu çekirdek kopyası (panel çizgileri YALNIZ normal haritasında; plaka gibi kabartma yok)
    hi_core = core.copy()
    hi_core.data = core.data.copy()
    geo.collection('Asset').objects.link(hi_core)
    hi_core.name = 'hi_core'
    hi_core['sd_role'] = 'hi'
    grv = []
    for z in (-0.36, -0.24, -0.10, 0.02, 0.14, 0.26):                       # sırtta enine dikişler (gövde genişliğinde, kesintisiz)
        if abs(z + 0.10) < 0.04:
            continue
        w = max(hw(z) * 2 - 0.06, 0.02)
        grv.append(_obj('gz', box_bm((0, hu(z) - D + 0.010, z), (w, 0.02, GW)), 'koyu', mats))
    for x in (-0.034, 0.034):                                               # boyuna dikişler
        grv.append(_obj('gl', box_bm((x, hu(-0.1) - D + 0.010, -0.11), (GW, 0.02, 0.54)), 'koyu', mats))
    for sx in (-1, 1):
        for z in (-0.32, -0.18, -0.02, 0.20):                               # yanlarda dikey dikişler
            grv.append(_obj('gs', box_bm((sx * (hw(z) - D + 0.010), 0.008, z), (0.02, 0.055, GW)), 'koyu', mats))
        for t, zc in ((0.30, -0.14), (0.60, -0.22)):                        # kanatta enine dikişler (kanatla aynı eğimde)
            x = 0.07 + 0.24 * t
            yt = -0.012 - 0.008 * t
            grv.append(_obj('gw', box_bm((sx * x, yt - D + 0.010, zc - 0.03), (GW, 0.02, 0.16)), 'koyu', mats))
        grv.append(_obj('gw2', box_bm((sx * 0.20, -0.0125 - 0.005 - D + 0.010, -0.20), (0.15, 0.02, GW)), 'koyu', mats))
    for z in (-0.30, -0.10, 0.12):                                          # karında dikişler
        grv.append(_obj('gb', box_bm((0.0, -0.040 + D - 0.010, z), (0.08, 0.02, GW)), 'koyu', mats))
    diff_all(hi_core, grv)
    # ---------------- renk bölgeleri (çekirdek yüzlerine, ışık hattı): kanat arka kenarı + gövde altı koyu
    bm = bmesh.new()
    bm.from_mesh(core.data)
    cut_len = P.get('split_len', 0.1)
    for _ in range(2):
        groups = {}
        for e in bm.edges:
            Lg = (e.verts[0].co - e.verts[1].co).length / S
            c = int(Lg / cut_len)
            if c >= 1 and any(f.calc_area() / (S * S) > (cut_len * 0.6) ** 2 for f in e.link_faces):
                groups.setdefault(min(c, 8), []).append(e)
        for c, es in groups.items():
            es = [e for e in es if e.is_valid]
            if es:
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=c, use_grid_fill=True)
    for f in bm.faces:
        cb = f.calc_center_median()
        gx, gy, gz = cb.x / S, cb.z / S, -cb.y / S
        if MATS[f.material_index] != 'hayalet_hull':
            continue
        if gz < -0.215 and abs(gx) > 0.10 and gy < -0.010:                 # kanat arka kenarı (flap): koyu grafit
            f.material_index = SLOT['hay_dark']
        elif gy < -0.040 and abs(gx) < 0.06:                                # karın ortası: koyu
            f.material_index = SLOT['hay_dark']
    bm.to_mesh(core.data)
    bm.free()
    # ---------------- düşük poligon çekirdek
    bm = bmesh.new()
    bm.from_mesh(core.data)
    if P.get('dissolve_deg', 4.0) > 0:
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(P.get('dissolve_deg', 4.0)), verts=bm.verts, edges=bm.edges, use_dissolve_boundaries=False)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(core.data)
    bm.free()
    if P.get('core_ratio', 1.0) < 1.0:
        m = core.modifiers.new('dec', 'DECIMATE')
        m.decimate_type = 'COLLAPSE'
        m.ratio = P['core_ratio']
        with bpy.context.temp_override(object=core, active_object=core, selected_objects=[core], selected_editable_objects=[core]):
            bpy.ops.object.modifier_apply(modifier=m.name)
    if P.get('bevel_m', 0) > 0:
        mb = core.modifiers.new('bev', 'BEVEL')
        mb.width = P['bevel_m']; mb.segments = P.get('bevel_seg', 2); mb.limit_method = 'ANGLE'; mb.angle_limit = math.radians(P.get('bevel_angle', 20))
        with bpy.context.temp_override(object=core, active_object=core, selected_objects=[core], selected_editable_objects=[core]):
            bpy.ops.object.modifier_apply(modifier=mb.name)
    geo.set_smooth_by_angle(core, 38)
    geo.set_smooth_by_angle(hi_core, 38)
    core.name = 'core'
    core['sd_role'] = 'body'
    out_body, out_hi = [core], [hi_core]

    def small(name, bm, mat):
        o = _obj(name, bm, mat, mats)
        geo.set_smooth_by_angle(o, 35)
        out_body.append(o)
        h = o.copy(); h.data = o.data.copy(); geo.collection('Asset').objects.link(h); h['sd_role'] = 'hi'; out_hi.append(h)
        return o
    # ---------------- cam çerçeve kemerleri (ince, camın üstünde) + orta bölme
    for z, w in ((0.175, 0.062), (0.245, 0.076), (0.325, 0.054)):
        pts = [(-w / 2 + 0.006, 0.046, z), (-w / 2 + 0.006, 0.054, z), (-w / 2 + 0.018, 0.061, z), (w / 2 - 0.018, 0.061, z), (w / 2 - 0.006, 0.054, z), (w / 2 - 0.006, 0.046, z)]
        for p, q in zip(pts, pts[1:]):
            small('arch', cyl_bm(p, q, 0.0018, None, 6), 'celik')
    small('ridge', box_bm((0, 0.0615, 0.28), (0.003, 0.002, 0.20)), 'celik')
    # ---------------- ikiz motor donanımı: çan, mor-beyaz çekirdek, is, kaburga
    for x, y in ENG:
        small('bell0', cyl_bm((x, y, -0.48), (x, y, -0.495), r * 1.16, None, 16, cap=False), 'metal')
        small('bell1', cyl_bm((x, y, -0.495), (x, y, -0.520), r * 1.04, r * 1.14, 16, cap=False), 'celik')
        small('bell2', cyl_bm((x, y, -0.520), (x, y, -0.545), r * 1.14, r * 1.26, 16, cap=False), 'is')
        small('bell3', cyl_bm((x, y, -0.545), (x, y, -0.552), r * 1.34, None, 16, cap=False), 'celik')
        small('core', cyl_bm((x, y, -0.510), (x, y, -0.516), r * 0.80, None, 16), 'cekirdek')
        for a_ in range(6):
            ang = a_ * math.pi / 3
            small('rib', box_bm((x + math.cos(ang) * r * 1.12, y + math.sin(ang) * r * 1.12, -0.52), (0.006, 0.006, 0.060)), 'metal')
    # ---------------- burun pitot, anten, seyir ışıkları
    small('pitot', cyl_bm((0.0, 0.0, 0.50), (0.0, 0.0, 0.545), 0.0035, None, 6), 'celik')
    small('tail_lamp', box_bm((0, 0.094, -0.378), (0.012, 0.008, 0.008)), 'kirmizi_isik')
    socks = []
    for i, (x, y) in enumerate(ENG, 1):
        socks.append({'name': 'ANCH_ENG_%d' % i, 'loc': tuple(geo.g2b(Vector((x, y, -0.512)) * S)), 'dir': (0.0, 1.0, 0.0), 'extras': {'kind': 'engine'}})
    for i, p in enumerate(((0.31, -0.012, -0.34), (-0.31, -0.012, -0.34), (0.0, 0.094, -0.378)), 1):
        socks.append({'name': 'ANCH_NAV_%d' % i, 'loc': tuple(geo.g2b(Vector(p) * S)), 'dir': (0.0, 0.0, 1.0), 'extras': {'kind': 'nav'}})
    socks.append({'name': 'ANCH_MUZ_1', 'loc': tuple(geo.g2b(Vector((0.0, 0.0, 0.545)) * S)), 'dir': (0.0, -1.0, 0.0), 'extras': {'kind': 'muzzle'}})
    return {'objects': out_body + out_hi, 'sockets': socks}
