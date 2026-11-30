"""KAŞİF r007 — yeniden biçimlenmiş keşif gemisi (Mehmet/Lead onayı 2026-11-30: pilot_r006 kutumsu, burun/kanopi zayıf). Referans Şahin r005 gerçekçilik seviyesi.
Kimlik (oyundaki shipart_kasif): uzun yuvarlak gövde, burunda çok panelli cam kanopi, süpürmeli kanatlar, arkada 2x2 motor kapsülü (beyaz koni kaportalı), camgöbeği ışık şeritleri, sırtta çanak anten + kapak kubbesi + arka hizmet bölmesi.
Zincir: 16 kenarlı loft gövde → UNION (kapsüller, kanatlar, kaporta) → nozul oyma → ızgara bölme → bölge malzeme → hi-poly kabartma → bake. Birim metre, burun +z."""
import math
import bpy, bmesh
from mathutils import Vector
from core import geo
from families.ship.yuk_ext import orient_outward
from families.ship.yuk_fused import box_bm, boolean, union_all, diff_all, ring_bm
from families.ship.sahin_catal import loft, plate, tube

MATS = ['kas_blue', 'kas_grey', 'kas_dark', 'cat_titan', 'cat_gun', 'cat_heat', 'sahin_glass', 'emit_cyan', 'emit_pinkhot', 'emit_red']
SLOT = {m: i for i, m in enumerate(MATS)}
N = 16          # gövde kesiti kenar sayısı (14–16 hedefi)
D = 0.014


def _obj(name, bm, mat, mats, role='body'):
    if len(bm.faces) == 6 and len(bm.verts) == 8:           # kutuları kır (LEGO hissi)
        xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
        m = min(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
        if m > 0.02:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(0.03, m * 0.22), segments=1, affect='EDGES')
    orient_outward(bm)
    for v in bm.verts:
        v.co = geo.g2b(Vector(v.co))
    for f in bm.faces:
        f.material_index = SLOT[mat]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in MATS:
        me.materials.append(mats[m])
    ob = bpy.data.objects.new(name, me); geo.collection('Asset').objects.link(ob); ob['sd_role'] = role
    return ob


def build(spec, mats):
    P = spec['params']
    hs = [(-4.4, 1.05, 0.78, 0.72, 3.2), (-3.2, 1.45, 1.00, 0.92, 3.4), (-1.0, 1.58, 1.08, 0.98, 3.4), (1.0, 1.52, 1.08, 0.95, 3.4), (2.6, 1.32, 1.00, 0.86, 3.2),
          (4.2, 0.96, 0.78, 0.66, 3.0), (5.6, 0.56, 0.48, 0.42, 2.8), (6.6, 0.24, 0.22, 0.20, 2.5), (7.1, 0.06, 0.06, 0.06, 2.1)]

    def hw(z):
        for a, b in zip(hs, hs[1:]):
            if a[0] <= z <= b[0]:
                t = (z - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t
        return hs[0][1], hs[0][2], hs[0][3]
    hull = _obj('hull', loft(hs, N), 'kas_blue', mats)
    parts = []
    ENG = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 1.50, sy * 0.80
            ENG.append((x, y))
            pod = [(-7.0, 0.52, 0.52, 0.52, 2.0, x, y), (-6.6, 0.66, 0.66, 0.66, 2.0, x, y), (-3.8, 0.70, 0.70, 0.70, 2.0, x, y), (-3.0, 0.62, 0.62, 0.62, 2.0, x, y), (-2.2, 0.28, 0.28, 0.28, 2.0, x, y), (-1.9, 0.08, 0.08, 0.08, 2.0, x, y)]
            parts.append(_obj('pod', loft(pod, 28), 'cat_titan', mats))
    # süpürmeli kanatlar (kök gövde içine gömülü, ince kesit)
    for sx in (-1, 1):
        wb = bmesh.new()
        def V(x, y, z): return wb.verts.new((sx * x, y, z))
        rt = [V(1.2, 0.12, 1.6), V(1.2, 0.12, -1.8)]; rb = [V(1.2, -0.12, 1.6), V(1.2, -0.12, -1.8)]
        tt = [V(6.3, -0.28, -2.4), V(6.3, -0.28, -4.1)]; tb = [V(6.3, -0.34, -2.4), V(6.3, -0.34, -4.1)]
        for q in [(rt[0], rt[1], tt[1], tt[0]), (rb[1], rb[0], tb[0], tb[1]), (rt[0], tt[0], tb[0], rb[0]), (rt[1], rb[1], tb[1], tt[1]), (rt[0], rb[0], rb[1], rt[1]), (tt[0], tt[1], tb[1], tb[0])]:
            wb.faces.new(q if sx > 0 else q[::-1])
        parts.append(_obj('wing', wb, 'kas_blue', mats))
    union_all(hull, parts)
    core = hull
    diff_all(core, [_obj('noz', tube((x, y, -7.2), (x, y, -6.3), 0.46, 0.40, 32), 'cat_heat', mats) for x, y in ENG])
    cuts = [_obj('hat', box_bm((0.0, 1.06, z), (0.55, 0.05, 0.45)), 'cat_gun', mats) for z in (-2.4, -1.2, 0.2)]
    diff_all(core, cuts)
    hi_core = core.copy(); hi_core.data = core.data.copy(); geo.collection('Asset').objects.link(hi_core); hi_core.name = 'hi_core'; hi_core['sd_role'] = 'hi'
    grv = []
    for z in (-3.6, -2.6, -1.6, -0.6, 0.4, 1.4, 2.2):
        w, hu, hd = hw(z)
        grv.append(_obj('rg', ring_bm(z, 0.014, w * 2, hu, hd, 0.4, D), 'cat_gun', mats))
    for sx in (-1, 1):
        grv.append(_obj('lg', box_bm((sx * 0.62, 1.04 - D, -1.5), (0.014, 0.08, 4.4)), 'cat_gun', mats))
    diff_all(hi_core, grv)
    bm = bmesh.new(); bm.from_mesh(core.data)
    cl = P.get('split_len', 0.5)
    for _ in range(2):
        groups = {}
        for e in bm.edges:
            Lg = (e.verts[0].co - e.verts[1].co).length
            c = int(Lg / cl)
            if c >= 1 and any(f.calc_area() > (cl * 0.6) ** 2 for f in e.link_faces):
                groups.setdefault(min(c, 8), []).append(e)
        for c, es in groups.items():
            es = [e for e in es if e.is_valid]
            if es:
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=c, use_grid_fill=True)
    for f in bm.faces:
        cb = f.calc_center_median(); gx, gy, gz = cb.x, cb.z, -cb.y
        cur = MATS[f.material_index]
        if cur not in ('kas_blue', 'cat_titan'):
            continue
        if cur == 'cat_titan':
            if gz > -3.2 or abs(gx) < 1.2:
                pass
            continue
        h = (int((gx + 4.0) / 0.6) * 73856093 ^ int((gz + 8.0) / 0.55) * 19349663 ^ int((gy + 2.0) / 0.4) * 83492791) % 12
        if gz > 5.2:
            f.material_index = SLOT['kas_grey']                                   # burun: açık gri
        elif gy < -0.2:
            f.material_index = SLOT['kas_dark']                                   # karın
        elif h == 0:
            f.material_index = SLOT['kas_grey']                                   # açık gri panel (az)
        elif h == 1:
            f.material_index = SLOT['kas_dark']
        elif h == 2:
            f.material_index = SLOT['cat_titan']                                  # bakım kapağı
    bm.to_mesh(core.data); bm.free()
    if P.get('bevel_m', 0) > 0:
        mb = core.modifiers.new('bev', 'BEVEL'); mb.width = P['bevel_m']; mb.segments = 2; mb.limit_method = 'ANGLE'; mb.angle_limit = math.radians(30)
        with bpy.context.temp_override(object=core, active_object=core, selected_objects=[core], selected_editable_objects=[core]):
            bpy.ops.object.modifier_apply(modifier=mb.name)
    geo.set_smooth_by_angle(core, 40); geo.set_smooth_by_angle(hi_core, 40)
    core.name = 'core'; core['sd_role'] = 'body'
    out_body, out_hi = [core], [hi_core]

    def small(name, bm_, mat):
        o = _obj(name, bm_, mat, mats)
        geo.set_smooth_by_angle(o, 35)
        out_body.append(o)
        h = o.copy(); h.data = o.data.copy(); geo.collection('Asset').objects.link(h); h['sd_role'] = 'hi'; out_hi.append(h)
        return o
    # kanopi: burunda uzun çok panelli cam, gövdeye gömülü (kasa + cam kasadan düşük) + enine kemerler
    zc0, zc1 = 2.9, 6.0
    cy = lambda z: hw(z)[1] - 0.12
    small('cframe', loft([(zc0, 0.50, 0.10, 0.16, 3.0, 0, cy(zc0)), (3.6, 0.76, 0.17, 0.20, 3.2, 0, cy(3.6)), (4.6, 0.62, 0.15, 0.20, 3.2, 0, cy(4.6)), (5.5, 0.34, 0.09, 0.14, 3.0, 0, cy(5.5)), (zc1, 0.12, 0.04, 0.08, 2.6, 0, cy(zc1))], 20), 'cat_titan')
    small('glass', loft([(3.0, 0.38, 0.12, 0.0, 3.0, 0, cy(3.0) + 0.04), (3.6, 0.62, 0.15, 0.0, 3.2, 0, cy(3.6) + 0.04), (4.6, 0.50, 0.13, 0.0, 3.2, 0, cy(4.6) + 0.04), (5.5, 0.26, 0.08, 0.0, 3.0, 0, cy(5.5) + 0.04), (5.9, 0.08, 0.04, 0.0, 2.6, 0, cy(5.9) + 0.04)], 20), 'sahin_glass')
    for z in (3.5, 4.1, 4.7, 5.3):                                                    # cam kemerleri
        w_ = 0.6 - (z - 3.5) * 0.17
        small('mull', box_bm((0.0, cy(z) + 0.17, z), (w_ * 1.6, 0.03, 0.05)), 'cat_titan')
    small('spine', box_bm((0.0, cy(4.3) + 0.2, 4.4), (0.05, 0.03, 2.6)), 'cat_titan')
    # motor ayrıntıları: nozul, çekirdek, kaporta koni (beyaz), kafes
    for x, y in ENG:
        small('bell', tube((x, y, -7.2), (x, y, -6.4), 0.52, 0.44, 36, cap=False), 'cat_heat')
        small('inner', tube((x, y, -7.1), (x, y, -7.06), 0.36, None, 32), 'cat_gun')
        small('ncore', tube((x, y, -7.08), (x, y, -7.05), 0.26, None, 28), 'emit_pinkhot')
        small('lip', tube((x, y, -7.28), (x, y, -7.2), 0.58, 0.56, 36, cap=False), 'cat_titan')
        for q in range(4):
            small('rib', box_bm((x + math.cos(q * math.pi / 2 + 0.78) * 0.66, y + math.sin(q * math.pi / 2 + 0.78) * 0.66, -5.2), (0.06, 0.06, 1.4)), 'cat_gun')
        small('cone', tube((x, y, -3.0), (x, y, -2.2), 0.64, 0.30, 32, cap=False), 'kas_grey')
    for sx in (-1, 1):                                                               # pod bağlantı kirişi
        small('pmnt', box_bm((sx * 1.5, 0.0, -4.6), (0.5, 1.6, 0.8)), 'cat_titan')
    # sırt: çanak anten, kapak kubbesi, hizmet bölmesi + 2 silah, anten, kırmızı nav
    small('dish', tube((0.4, 1.12, -0.4), (0.4, 1.18, -0.4), 0.42, 0.12, 28), 'kas_grey')
    small('dstem', tube((0.4, 1.08, -0.4), (0.4, 1.14, -0.4), 0.07, None, 10), 'cat_gun')
    small('dome', tube((-0.5, 1.06, 0.7), (-0.5, 1.30, 0.7), 0.34, 0.26, 28), 'kas_grey')
    small('domering', tube((-0.5, 1.06, 0.7), (-0.5, 1.12, 0.7), 0.40, None, 28, cap=False), 'cat_titan')
    small('bay', box_bm((0.0, 1.04, -3.0), (1.3, 0.06, 1.6)), 'cat_gun')
    for sx in (-1, 1):
        small('gun', tube((sx * 0.3, 1.18, -3.4), (sx * 0.3, 1.18, -2.3), 0.07, 0.06, 12), 'cat_gun')
        small('gunb', box_bm((sx * 0.3, 1.12, -3.6), (0.22, 0.14, 0.4)), 'cat_titan')
    small('mast', tube((-0.9, 1.06, -2.0), (-0.9, 1.9, -2.0), 0.02, 0.01, 6), 'cat_gun')
    small('nav1', box_bm((-0.9, 1.92, -2.0), (0.12, 0.12, 0.12)), 'emit_red')
    # camgöbeği ışık şeritleri (gövde yanı + kanat kenarı)
    for sx in (-1, 1):
        small('lstrip', box_bm((sx * (hw(0.0)[0] + 0.002), 0.18, -0.4), (0.04, 0.045, 5.4)), 'emit_cyan')
        small('lstrip2', box_bm((sx * (hw(0.0)[0] + 0.002), -0.32, -0.4), (0.04, 0.03, 3.8)), 'emit_cyan')
        small('wstrip', box_bm((sx * 3.8, -0.2, -2.2), (3.4, 0.02, 0.05)), 'emit_cyan')
    # ölçek ipuçları: pencere sırası, bakım kapakları+tutamak, korkuluk, giriş kapağı, iniş ayakları
    for sx in (-1, 1):
        for k in range(6):
            z = 0.8 + k * 0.35
            small('win', box_bm((sx * (hw(z)[0] - 0.004), 0.25, z), (0.03, 0.11, 0.2)), 'emit_cyan')
        for z in (-1.6, -0.2):
            small('hatchp', box_bm((sx * (hw(z)[0] - 0.008), -0.08, z), (0.035, 0.34, 0.46)), 'cat_titan')
            small('hatchh', box_bm((sx * (hw(z)[0] + 0.012), -0.08, z + 0.15), (0.02, 0.12, 0.03)), 'cat_gun')
        for q in range(4):
            small('post', tube((sx * (0.5 + q * 0.3), 1.06, 1.8), (sx * (0.5 + q * 0.3), 1.24, 1.8), 0.014, None, 6), 'cat_gun')
    small('rail', tube((-1.4, 1.24, 1.8), (1.4, 1.24, 1.8), 0.012, None, 6), 'cat_gun')
    small('door', box_bm((hw(2.0)[0] - 0.012, 0.05, 2.0), (0.03, 0.7, 0.55)), 'cat_gun')
    small('doorh', box_bm((hw(2.0)[0] + 0.012, 0.05, 2.2), (0.02, 0.14, 0.03)), 'cat_titan')
    for q in range(3):
        small('step', box_bm((hw(2.0)[0] + 0.004, -0.32 - q * 0.17, 2.0), (0.05, 0.03, 0.3)), 'cat_titan')
    for (x, z) in ((-0.9, 1.4), (0.9, 1.4), (0.0, -2.6)):
        small('gleg', tube((x, -hw(z)[2] * 0.85, z), (x, -hw(z)[2] * 0.85 - 0.45, z), 0.08, 0.09, 10), 'cat_titan')
        small('gfoot', box_bm((x, -hw(z)[2] * 0.85 - 0.47, z), (0.34, 0.04, 0.42)), 'cat_gun')
    for z in (-2.2, -0.6, 1.0):
        small('bplate', box_bm((0.0, -hw(z)[2] * 0.97, z), (1.3, 0.03, 1.1)), 'cat_heat')
    small('tray', tube((0.5, -hw(0)[2] * 0.97, -3.8), (0.5, -hw(0)[2] * 0.97, 3.0), 0.025, None, 8), 'cat_gun')
    for z in (4.0, 4.8):
        small('mark', box_bm((0.0, hw(z)[1] + 0.003, z), (0.5, 0.012, 0.14)), 'cat_titan')
    # soketler
    socks = []
    for i, (x, y) in enumerate(ENG, 1):
        socks.append({'name': 'ANCH_ENG_%d' % i, 'loc': tuple(geo.g2b(Vector((x, y, -7.08)))), 'dir': (0.0, 1.0, 0.0), 'extras': {'kind': 'engine'}})
    for i, p in enumerate(((6.3, -0.31, -3.3), (-6.3, -0.31, -3.3), (-0.9, 1.92, -2.0)), 1):
        socks.append({'name': 'ANCH_NAV_%d' % i, 'loc': tuple(geo.g2b(Vector(p))), 'dir': (0.0, 0.0, 1.0), 'extras': {'kind': 'nav'}})
    for i, sx in enumerate((-1, 1), 1):
        socks.append({'name': 'ANCH_MUZ_%d' % i, 'loc': tuple(geo.g2b(Vector((sx * 0.3, 1.18, -2.3)))), 'dir': (0.0, -1.0, 0.0), 'extras': {'kind': 'muzzle'}})
    return {'objects': out_body + out_hi, 'sockets': socks}
