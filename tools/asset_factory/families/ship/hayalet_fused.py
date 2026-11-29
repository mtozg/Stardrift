"""Hayalet r004 — BÜTÜNLEŞİK gövde (Mehmet 2026-11-29: "plaka plaka kaplanmış gibi duruyor; diğer gemiler gibi daha bütün, tek parça").
r003'ün (hayalet_ext) silueti, oranları, paleti ve soketleri korunur; fark yapısal: üstüne yapıştırılmış kutu plakalar YOK.
Yöntem (Yük/Kaşif bütünleşik hattıyla aynı): süper-elips kesitli tek gövde loft'u, kanat kökü, kuyruk, ikiz motor kovanı ve balon kanopi Boolean UNION ile tek yüzeye
birleştirilir; hava girişleri/panjurlar/nozul gövdeden OYULUR; panel hatları hi-poly olukla (normal haritası) verilir, geometriyle yapıştırılmaz.
Kurulum uzayı: oyun (x yanal, y yukarı, z burun +), L=1; ×S; g2b."""
import math
import bpy, bmesh
from mathutils import Vector
from core import geo
from families.ship.yuk_ext import orient_outward
from families.ship.yuk_fused import box_bm, cyl_bm, tbox_bm
from families.ship.kasif_fused import sloft_bm, sring_bm, super_pts

MATS = ['hayalet_hull', 'hayalet_panel', 'hay_dark', 'hayalet_glass', 'emit_violet2', 'steel_dark', 'gunmetal', 'yuk_soot', 'emit_violet', 'emit_red', 'emit_amber']
SLOT = {m: i for i, m in enumerate(MATS)}
S = 6.0

# gövde kesitleri: (z, yarı genişlik a, üst yükseklik hu, alt yükseklik hd, süper-elips n)
SEC = [(-0.46, 0.072, 0.040, 0.034, 3.0), (-0.38, 0.084, 0.047, 0.039, 3.2), (-0.26, 0.092, 0.052, 0.042, 3.4), (-0.05, 0.094, 0.055, 0.043, 3.5),
       (0.10, 0.086, 0.052, 0.041, 3.4), (0.22, 0.068, 0.045, 0.034, 3.2), (0.33, 0.046, 0.036, 0.026, 3.0), (0.42, 0.026, 0.024, 0.016, 2.8),
       (0.48, 0.011, 0.012, 0.008, 2.6), (0.505, 0.004, 0.005, 0.004, 2.4)]


def _sec_at(z):
    for s0, s1 in zip(SEC, SEC[1:]):
        if s0[0] <= z <= s1[0]:
            t = (z - s0[0]) / (s1[0] - s0[0])
            return [s0[i] + (s1[i] - s0[i]) * t for i in range(1, 5)]
    s = SEC[0] if z < SEC[0][0] else SEC[-1]
    return list(s[1:5])


def hull_x(z, y):
    """gövde yüzeyinin (z, y) noktasındaki yarı genişliği"""
    a, hu, hd, n = _sec_at(z)
    h = hu if y >= 0 else hd
    r = min(abs(y) / h, 0.999)
    return a * (1 - r ** n) ** (1 / n)


def _vol(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    v = bm.calc_volume(signed=True); bm.free()
    return v


def boolean(target, other, op):
    """Exact Boolean; hacim beklenmedik düşerse (eş düzlemli/kayan nokta kaynaklı yanlış sonuç) kesici parçayı mikron düzeyinde kaydırıp yeniden dener."""
    v0 = _vol(target)
    backup = target.data.copy()
    jit = [(0, 0, 0), (0.0007, 0.0003, -0.0005), (-0.0004, 0.0006, 0.0008), (0.0009, -0.0007, 0.0004), (-0.0008, -0.0005, -0.0009)]
    for j in jit:
        other.location = j
        m = target.modifiers.new('bool', 'BOOLEAN')
        m.operation = op; m.object = other; m.solver = 'EXACT'
        with bpy.context.temp_override(object=target, active_object=target, selected_objects=[target], selected_editable_objects=[target]):
            bpy.ops.object.modifier_apply(modifier=m.name)
        v1 = _vol(target)
        ok = (v1 > v0 * 0.97) if op == 'UNION' else (v1 < v0 * 1.001 and v1 > v0 * 0.85)
        if ok:
            bpy.data.meshes.remove(backup)
            return
        old = target.data
        target.data = backup.copy()
        bpy.data.meshes.remove(old)
    raise RuntimeError('boolean başarısız: %s %s (hacim %.4f -> %.4f)' % (op, other.name, v0, v1))


def union_all(target, others):
    for o in others:
        boolean(target, o, 'UNION')
        bpy.data.objects.remove(o)


def diff_all(target, others):
    for o in others:
        boolean(target, o, 'DIFFERENCE')
        bpy.data.objects.remove(o)


def _obj(name, bm, mat, mats, role='body'):
    orient_outward(bm)
    for v in bm.verts:
        v.co = geo.g2b(Vector(v.co) * S)
    for f in bm.faces:
        f.material_index = SLOT[mat]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in MATS:
        me.materials.append(mats[m])
    ob = bpy.data.objects.new(name, me)
    geo.collection('Asset').objects.link(ob)
    ob['sd_role'] = role
    return ob


def wing_solid(sx, le0, te0, le1, te1, h0, h1, u0=0.0, u1=1.0, infl=0.0):
    """Mercek kesitli (keskin hücum kenarı, ince firar kenarı) kanat gövdesi. le0/te0: kök, le1/te1: uç (x, y, z). h: en büyük yarı kalınlık. u: veter aralığı."""
    prof = lambda u: (u / 0.32 if u < 0.32 else 1.0 - 0.80 * (u - 0.32) / 0.68)
    us = [u0 + (u1 - u0) * k / 3 for k in range(4)]
    bm = bmesh.new()
    rings = []
    for le, te, h in ((le0, te0, h0), (le1, te1, h1)):
        top, bot = [], []
        for u in us:
            p = [le[i] + (te[i] - le[i]) * u for i in range(3)]
            hh = h * prof(u) + infl
            top.append(bm.verts.new((sx * p[0], p[1] + hh, p[2])))
            bot.append(bm.verts.new((sx * p[0], p[1] - hh, p[2])))
        rings.append(top + bot[::-1])
    n = len(rings[0])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([rings[0][i], rings[0][j], rings[1][j], rings[1][i]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[1])
    return bm


def fin_bm(pts_zy, th, x=0.0):
    bm = bmesh.new()
    a = [bm.verts.new((x - th / 2, y, z)) for z, y in pts_zy]
    b = [bm.verts.new((x + th / 2, y, z)) for z, y in pts_zy]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    n = len(pts_zy)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([a[i], a[j], b[j], b[i]])
    return bm


def build(spec, mats):
    P = spec['params']
    D = 0.0045      # hi-poly panel olukları derinliği (L=1)
    # ---------------- çekirdek: tek gövde loft'u
    hull = _obj('hull', sloft_bm([(z, a, hu, hd, n, 0, 0.002) for z, a, hu, hd, n in SEC], N=20), 'hayalet_hull', mats)
    parts, cparts = [], []
    # ---------------- balon kanopi: gövdeden taşan mor camlı kabarcık (r003 ile aynı konum: z 0.17-0.38), A-direkleri ve omurga ince
    cparts.append(_obj('canopy', sloft_bm([(0.165, 0.030, 0.062, 0.030, 2.6, 0, 0.012), (0.215, 0.040, 0.070, 0.032, 2.7, 0, 0.014), (0.265, 0.040, 0.073, 0.032, 2.7, 0, 0.014),
                                          (0.325, 0.032, 0.062, 0.028, 2.5, 0, 0.012), (0.375, 0.016, 0.044, 0.022, 2.3, 0, 0.010)], 16), 'hayalet_glass', mats))
    for sx in (-1, 1):
        cparts.append(_obj('apil', cyl_bm((sx * 0.034, 0.050, 0.200), (sx * 0.010, 0.080, 0.300), 0.0042, 0.0038, 6), 'steel_dark', mats))
    cparts.append(_obj('hdr', box_bm((0, 0.0830, 0.262), (0.004, 0.003, 0.150)), 'steel_dark', mats))
    cparts.append(_obj('arch', box_bm((0, 0.0735, 0.215), (0.060, 0.0035, 0.004)), 'steel_dark', mats))
    # ---------------- kanatlar: yarı-delta, mercek kesit, hafif aşağı eğimli; kök gövdeye gömülü + kök kaporta (blended root)
    for sx in (-1, 1):
        parts.append(_obj('wroot', tbox_bm((sx * 0.085, -0.002), 0.075, 0.045, 0.040, 0.030, -0.22, 0.045), 'hayalet_hull', mats))      # kanat-gövde birleşim kaportası
        parts.append(_obj('wing', wing_solid(sx, (0.045, -0.004, 0.10), (0.050, -0.004, -0.21), (0.31, -0.019, -0.22), (0.31, -0.019, -0.345), 0.0165, 0.0050), 'hayalet_hull', mats))
        parts.append(_obj('tfin', tbox_bm((sx * 0.310, -0.004), 0.0095, 0.0075, 0.050, 0.038, -0.345, -0.235), 'hayalet_hull', mats))     # uç fin
    # ---------------- dikey kuyruk: küçük, geriye süpürmeli (r003: z -0.20/-0.375, tepe y 0.092)
    parts.append(_obj('vtail', fin_bm([(-0.20, 0.030), (-0.20, 0.052), (-0.335, 0.092), (-0.376, 0.092), (-0.376, 0.040), (-0.30, 0.030)], 0.0095), 'hayalet_hull', mats))
    # ---------------- ikiz motor kovanı: gövdeye gömülü kaide + dışarı çıkan çan
    ENG = [(-0.045, 0.0), (0.045, 0.0)]
    for x, y in ENG:
        parts.append(_obj('nac', sloft_bm([(-0.34, 0.032, 0.032, 0.032, 2.3, x, y), (-0.44, 0.034, 0.034, 0.034, 2.3, x, y), (-0.505, 0.0335, 0.0335, 0.0335, 2.3, x, y),
                                           (-0.528, 0.0365, 0.0365, 0.0365, 2.3, x, y), (-0.552, 0.0405, 0.0405, 0.0405, 2.3, x, y)], 20), 'gunmetal', mats))
    union_all(hull, parts)
    union_all(hull, cparts)       # kanopi en son (yapısal birleşimler temiz kalsın)
    core = hull
    # ---------------- oyuklar: nozul boşluğu, yan hava girişi, sırt panjuru
    cuts = [_obj('noz', cyl_bm((x, y, -0.565), (x, y, -0.470), 0.0345, 0.027, 20), 'hay_dark', mats) for x, y in ENG]
    for sx in (-1, 1):
        cuts.append(_obj('intake', box_bm((sx * (hull_x(0.06, 0.016) - 0.001), 0.016, 0.06), (0.011, 0.022, 0.075)), 'hay_dark', mats))
    for i in range(6):
        cuts.append(_obj('louver', box_bm((0, 0.0562, -0.255 + i * 0.012), (0.050, 0.008, 0.0045)), 'hay_dark', mats))
    diff_all(core, cuts)
    adds = []
    for x, y in ENG:
        adds.append(_obj('liner', cyl_bm((x, y, -0.4935), (x, y, -0.4715), 0.0285, 0.0285, 20, cap=False), 'steel_dark', mats))
    union_all(core, adds)
    # ---------------- hi-poly: panel olukları (yalnız normal haritasına pişer)
    hi_core = core.copy(); hi_core.data = core.data.copy(); geo.collection('Asset').objects.link(hi_core); hi_core.name = 'hi_core'; hi_core['sd_role'] = 'hi'
    grv = []
    for z in (-0.33, -0.27, -0.205, -0.14, -0.075, -0.01, 0.055, 0.12, 0.185):
        a, hu, hd, n = _sec_at(z)
        grv.append(_obj('ring', sring_bm(z, 0.0045, a, hu, hd, n, D, grow=0.010, N=20), 'hay_dark', mats))
    for x in (-0.05, 0.05):
        grv.append(_obj('lg', box_bm((x, 0.054 - D + 0.02, -0.08), (0.0045, 0.04, 0.46)), 'hay_dark', mats))
    for sx in (-1, 1):
        for y in (-0.018, 0.020):
            grv.append(_obj('ls', box_bm((sx * (0.093 - D + 0.02), y, -0.10), (0.04, 0.0045, 0.40)), 'hay_dark', mats))
        # kanat üstünde veter ve açıklık çizgileri
        for t in (0.35, 0.65):
            grv.append(_obj('wg', box_bm((sx * (0.05 + 0.26 * t), -0.004 - 0.015 * t + 0.0165 * (1 - t) * 0.8 - 0.0015, 0.0 - 0.205 * t - 0.06), (0.0045, 0.012, 0.17)), 'hay_dark', mats))
    diff_all(hi_core, grv)
    # ---------------- düşük poligon: ızgara bölme (yüz bazlı renk bölgeleri için) + bölge renkleri
    bm = bmesh.new(); bm.from_mesh(core.data)
    cut_len = P.get('split_len', 0.07)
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
        nz_up = f.normal.z      # Blender z = oyun y
        if gy < -0.030 and abs(gx) < 0.10 and gz < 0.40:                 # karın: koyu grafit
            f.material_index = SLOT['hay_dark']
        elif abs(gx) > 0.10 and nz_up < -0.3:                             # kanat altı: koyu
            f.material_index = SLOT['hay_dark']
        elif gy > 0.046 and abs(gx) < 0.034 and -0.36 < gz < 0.12:         # sırt orta şeridi: açık panel tonu
            f.material_index = SLOT['hayalet_panel']
        elif abs(gx) > 0.12 and nz_up > 0.3 and gz < -0.20 and abs(gx) < 0.30 and (abs(gx) - 0.12) < (-gz - 0.20) * 1.1 + 0.02:     # kanat arka bölmesi (flap): açık ton
            f.material_index = SLOT['hayalet_panel']
    bm.to_mesh(core.data); bm.free()
    if P.get('bevel_m', 0) > 0:
        mb = core.modifiers.new('bev', 'BEVEL'); mb.width = P['bevel_m']; mb.segments = 2; mb.limit_method = 'ANGLE'; mb.angle_limit = math.radians(25)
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
    # motor çekirdeği + is, mor ışık şeritleri (yüzeye gömük), seyir ışıkları, pitot
    for x, y in ENG:
        small('core', cyl_bm((x, y, -0.4985), (x, y, -0.5055), 0.0235, None, 16), 'emit_violet')
        small('soot', cyl_bm((x, y, -0.5490), (x, y, -0.5330), 0.0372, 0.0398, 18, cap=False), 'yuk_soot')
    for sx in (-1, 1):
        zb = -0.08
        small('strip', box_bm((sx * (hull_x(zb, 0.012) + 0.0004), 0.012, zb), (0.0042, 0.0050, 0.24)), 'emit_violet2')
        zc = 0.22
        small('strip2', box_bm((sx * (hull_x(zc, 0.026) + 0.0004), 0.026, zc), (0.0042, 0.0050, 0.18)), 'emit_violet2')
        # kanat hücum kenarı ışık şeridi: LE çizgisi boyunca ince mercek
        W = ((0.045, -0.004, 0.10), (0.050, -0.004, -0.21), (0.31, -0.019, -0.22), (0.31, -0.019, -0.345))
        lerp = lambda p, q, t: tuple(p[i] + (q[i] - p[i]) * t for i in range(3))
        t0, t1 = 0.30, 0.97      # kök kaportasının dışından uca yakın
        small('wle', wing_solid(sx, lerp(W[0], W[2], t0), lerp(W[1], W[3], t0), lerp(W[0], W[2], t1), lerp(W[1], W[3], t1), 0.0165 + (0.0050 - 0.0165) * t0, 0.0165 + (0.0050 - 0.0165) * t1,
                                u0=0.035, u1=0.12, infl=0.0010), 'emit_violet2')
        small('tlamp', box_bm((sx * 0.31, -0.004, -0.347), (0.007, 0.012, 0.004)), 'emit_violet2')
    small('tail_lamp', box_bm((0, 0.094, -0.378), (0.008, 0.007, 0.007)), 'emit_red')
    small('pitot', cyl_bm((0.0, 0.0, 0.50), (0.0, 0.0, 0.545), 0.0035, 0.0020, 6), 'steel_dark')
    socks = []
    for i, (x, y) in enumerate(ENG, 1):
        socks.append({'name': 'ANCH_ENG_%d' % i, 'loc': tuple(geo.g2b(Vector((x, y, -0.512)) * S)), 'dir': (0.0, 1.0, 0.0), 'extras': {'kind': 'engine'}})
    for i, p in enumerate(((0.31, -0.012, -0.34), (-0.31, -0.012, -0.34), (0.0, 0.094, -0.378)), 1):
        socks.append({'name': 'ANCH_NAV_%d' % i, 'loc': tuple(geo.g2b(Vector(p) * S)), 'dir': (0.0, 0.0, 1.0), 'extras': {'kind': 'nav'}})
    socks.append({'name': 'ANCH_MUZ_1', 'loc': tuple(geo.g2b(Vector((0.0, 0.0, 0.545)) * S)), 'dir': (0.0, -1.0, 0.0), 'extras': {'kind': 'muzzle'}})
    return {'objects': out_body + out_hi, 'sockets': socks}
