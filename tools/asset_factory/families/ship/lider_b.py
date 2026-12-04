"""Lider B "Kenet" — korsan lideri, çift gövdeli (katamaran) H silüet: aralarında köprü + komuta kapsülü, önde kıskaç kolları, dışta motor kapsülleri, radyatör yüzgeçleri.
Konsept: concepts/leader_concepts.py build_B (birim = konsept birimi, boy ≈ 28.4 → ×S ile 120 m). Düşman palet ailesi (dus: koyu gunmetal + kan kırmızısı vurgu).
Yük r011 yöntemi: büyük kütleler Boolean UNION ile tek yüzey; çekirdek low-poly, hi-poly'de oluklar; küçük parçalar ayrı. Kurulum uzayı: oyun (x yanal, y yukarı, z burun +)."""
import math
import bpy, bmesh
from mathutils import Vector
from core import geo
from families.ship.yuk_ext import orient_outward
from families.ship.yuk_fused import box_bm, cyl_bm, boolean, union_all, diff_all

MATS = ['pal_dus_la', 'pal_dus_lb', 'pal_dus_acc', 'gunmetal', 'steel_dark', 'hay_dark', 'emit_pal_dus', 'emit_redhot', 'pal_dus_ld', 'pir_rust', 'pir_titan', 'pir_dgray', 'pir_white']
SLOT = {m: i for i, m in enumerate(MATS)}
M = {'hull': 'pal_dus_la', 'plate': 'pal_dus_lb', 'crim': 'pal_dus_acc', 'gun': 'gunmetal', 'steel': 'steel_dark', 'hang': 'hay_dark', 'win': 'emit_pal_dus', 'hot': 'emit_redhot'}
S = 120.0 / 28.4          # konsept birimi → metre


def sup(v, p): return math.copysign(abs(v) ** (2.0 / p), v)


def loft_bm(secs, n=28):
    bm = bmesh.new(); rings = []
    for s in secs:
        z, wx, hu, hd, p = s[:5]; cx = s[5] if len(s) > 5 else 0.0; cy = s[6] if len(s) > 6 else 0.0
        rings.append([bm.verts.new((cx + wx * sup(math.cos(2 * math.pi * i / n), p), cy + (hu if math.sin(2 * math.pi * i / n) > 0 else hd) * sup(math.sin(2 * math.pi * i / n), p), z)) for i in range(n)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return bm


def _obj(name, bm, mat, mats, role='body'):
    orient_outward(bm)
    for v in bm.verts:
        v.co = geo.g2b(Vector(v.co) * S)
    for f in bm.faces:
        f.material_index = SLOT[M.get(mat, mat)]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in MATS:
        me.materials.append(mats[m])
    ob = bpy.data.objects.new(name, me)
    geo.collection('Asset').objects.link(ob)
    ob['sd_role'] = role
    return ob


HSEC = [(-12, 1.0, 1.0, 1.0, 3.0), (-9, 1.9, 1.6, 1.4, 3.4), (2, 1.9, 1.7, 1.5, 3.4), (8, 1.4, 1.2, 1.0, 3.0), (12.5, 0.3, 0.25, 0.25, 2.4)]


def hsec(z):
    for a, b in zip(HSEC, HSEC[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * t for i in range(1, 5)]
    return list(HSEC[0][1:]) if z < HSEC[0][0] else list(HSEC[-1][1:])


def surf_up(z, xo):
    """gövde kesitinin (merkeze göre) xo yatay konumundaki üst yüzey y'si"""
    w, hu, hd, p = hsec(z)
    r = min(abs(xo) / w, 0.999)
    return hu * (1 - r ** p) ** (1.0 / p)


def rot_y(bm, ang, c):
    bmesh.ops.rotate(bm, cent=c, matrix=__import__('mathutils').Matrix.Rotation(ang, 3, 'Y'), verts=bm.verts)
    return bm


def build(spec, mats):
    P = spec['params']
    D = P.get('groove_depth', 0.05); GW = P.get('groove_w', 0.06)
    hull = None
    core_parts = []
    for sx in (-1, 1):
        hs = [(-12, 1.0, 1.0, 1.0, 3.0, sx * 5.2, 0), (-9, 1.9, 1.6, 1.4, 3.4, sx * 5.2, 0), (2, 1.9, 1.7, 1.5, 3.4, sx * 5.2, 0), (8, 1.4, 1.2, 1.0, 3.0, sx * 5.2, 0), (12.5, 0.3, 0.25, 0.25, 2.4, sx * 5.2, 0)]
        o = _obj('hullL' if sx < 0 else 'hullR', loft_bm(hs), 'hull', mats)
        if hull is None:
            hull = o
        else:
            core_parts.append(o)
        core_parts.append(_obj('rad', box_bm((sx * 7.5, 0.0, -2.0), (0.12, 3.8, 6.0)), 'plate', mats))
        core_parts.append(_obj('poded', cyl_bm((sx * 8.2, -0.4, -11.0), (sx * 8.2, -0.4, -6.0), 0.55, None, 20), 'steel', mats))
        core_parts.append(_obj('strut', box_bm((sx * 2.85, 0.2, -4.0), (1.3, 1.8, 6.5)), 'plate', mats))
        core_parts.append(_obj('strutO', box_bm((sx * 6.9, -0.2, -8.5), (1.6, 0.4, 0.5)), 'plate', mats))   # dış motor kapsülünü gövdeye bağlar
    core_parts.append(_obj('bridge', box_bm((0, 0.2, -4.0), (4.6, 1.8, 6.5)), 'hull', mats))          # köprü iki gövdeye bindirir (tek yüzey)
    hc = [(-2.0, 1.2, 0.8, 0.6, 2.6, 0, 1.2), (0.5, 1.8, 1.4, 0.8, 2.8, 0, 1.2), (3.5, 1.4, 1.0, 0.7, 2.6, 0, 1.2), (6.0, 0.4, 0.3, 0.3, 2.4, 0, 1.2)]
    core_parts.append(_obj('pod', loft_bm(hc, 24), 'plate', mats))
    core_parts.append(_obj('gantry', box_bm((0, 0.0, 9.5), (4.0, 0.3, 0.5)), 'plate', mats))
    for sx in (-1, 1):                                                   # kıskaç kolları: gövde ön ucundan çıkar
        core_parts.append(_obj('arm', cyl_bm((sx * 1.7, 0.0, 0.5), (sx * 1.9, 0.0, 13.2), 0.35, None, 14), 'steel', mats))
    for p in core_parts:
        boolean(hull, p, 'UNION')
        bpy.data.objects.remove(p)
    # oyuklar: hangar/ışık boşlukları
    cuts = []
    for sx in (-1, 1):
        cuts.append(_obj('bay', box_bm((sx * 7.0, 0.1, 4.0), (0.35, 1.0, 3.5)), 'hang', mats))
    import random
    rng = random.Random(61)
    for sx in (-1, 1):                                                   # kenar çentikleri (gövde üst-dış kenarı, köprü kenarı): geometrik hasar
        for _ in range(16):
            z = rng.uniform(-8.5, 8.0); xo = rng.choice((-1, 1)) * hsec(z)[0] * rng.uniform(0.72, 0.8)
            cuts.append(_obj('notch', box_bm((sx * 5.2 + xo, surf_up(z, xo) - 0.03, z), (rng.uniform(0.18, 0.4), 0.16, rng.uniform(0.22, 0.5))), 'hang', mats))
    for _ in range(8):
        cuts.append(_obj('bnotch', box_bm((rng.choice((-1, 1)) * 2.3, rng.uniform(0.8, 1.1), rng.uniform(-7.0, -1.2)), (0.22, 0.2, rng.uniform(0.3, 0.6))), 'hang', mats))
    diff_all(hull, cuts)
    core = hull
    # hi-poly
    hi = core.copy(); hi.data = core.data.copy(); geo.collection('Asset').objects.link(hi); hi.name = 'hi_core'; hi['sd_role'] = 'hi'
    grv = []
    for sx in (-1, 1):
        for so in (-1, 1):
            for z in range(-9, 4, 2):
                grv.append(_obj('gs', box_bm((sx * 5.2 + so * 1.9, 0.0, z + 0.4), (0.3, 2.4, GW)), 'hang', mats))
            grv.append(_obj('gh', box_bm((sx * 5.2 + so * 1.9, 0.38, -1.0), (0.3, GW, 20.0)), 'hang', mats))
    for z in (-6.5, -4.0, -1.8):
        grv.append(_obj('gb', box_bm((0.0, 1.1 - D + 0.2, z), (6.0, 0.4, GW)), 'hang', mats))
    diff_all(hi, grv)
    # renk bölgeleri
    bm = bmesh.new(); bm.from_mesh(core.data)
    for _ in range(2):
        groups = {}
        cut_len = P.get('split_len', 1.5)
        for e in bm.edges:
            c = int(((e.verts[0].co - e.verts[1].co).length / S) / cut_len)
            if c >= 1 and any(f.calc_area() / (S * S) > (cut_len * 0.6) ** 2 for f in e.link_faces):
                groups.setdefault(min(c, 8), []).append(e)
        for c, es in groups.items():
            es = [e for e in es if e.is_valid]
            if es:
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=c, use_grid_fill=True)
    for f in bm.faces:
        cb = f.calc_center_median()
        gx, gy, gz = cb.x / S, cb.z / S, -cb.y / S
        if MATS[f.material_index] != 'pal_dus_la':
            continue
        hh = (int((gx + 20) / 0.45) * 73856093 ^ int((gz + 20) / 0.55) * 19349663 ^ int((gy + 5) / 0.4) * 83492791) % 23
        if gz < -10.8 and abs(gy) < 2.2:
            f.material_index = SLOT['pal_dus_ld']                                # motor çevresi is/kurum
        elif gy < -0.55 and abs(gx) < 4.0:
            f.material_index = SLOT['pir_white'] if int((gz + 20) / 0.9) % 5 == 0 else SLOT['pir_dgray']     # köprü altı: açık gri ayırt edilebilir (r010)
        elif gy < -0.55:
            f.material_index = SLOT['pal_dus_ld'] if int((gz + 20) / 1.3) % 3 == 0 else SLOT['pal_dus_lb']      # alt yüz: yağ/kir birikimi şeritleri
        elif abs(gx) > 7.2 and abs(gy) < 1.2:
            f.material_index = SLOT['pal_dus_lb']
        elif gz > 9.0 and abs(gx) < 5.0:
            f.material_index = SLOT['pal_dus_lb']
        elif hh == 0:
            f.material_index = SLOT['pir_titan']                              # boya kırığı (çıplak çelik)
        elif hh in (1, 2):
            f.material_index = SLOT['pal_dus_lb']
        elif hh == 3 and gy < 0.4:
            f.material_index = SLOT['pir_rust']                               # oksidasyon lekesi (alt-orta gövde)
    bm.to_mesh(core.data); bm.free()
    bm = bmesh.new(); bm.from_mesh(core.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(P.get('dissolve_deg', 3.0)), verts=bm.verts, edges=bm.edges, use_dissolve_boundaries=False)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)     # r011: boolean sonrası ters sarımlı üçgenler (köprü güvertesi/iç duvar siyah görünüyordu)
    bm.to_mesh(core.data); bm.free()
    if P.get('bevel_m', 0) > 0:
        mb = core.modifiers.new('bev', 'BEVEL'); mb.width = P['bevel_m']; mb.segments = 2; mb.limit_method = 'ANGLE'; mb.angle_limit = math.radians(20)
        with bpy.context.temp_override(object=core, active_object=core, selected_objects=[core], selected_editable_objects=[core]):
            bpy.ops.object.modifier_apply(modifier=mb.name)
    geo.set_smooth_by_angle(core, 38); geo.set_smooth_by_angle(hi, 38)
    core.name = 'core'; core['sd_role'] = 'body'
    out_body, out_hi = [core], [hi]

    def small(name, bm, mat, hi_copy=True):
        o = _obj(name, bm, mat, mats)
        geo.set_smooth_by_angle(o, 35)
        out_body.append(o)
        if not hi_copy:
            return o
        h = o.copy(); h.data = o.data.copy(); geo.collection('Asset').objects.link(h); h['sd_role'] = 'hi'; out_hi.append(h)
        return o
    # r008: kaplama panelleri (hafif kabarık, farklı yükseklik/hafif eğik) — büyük sade yüzeyi kırar
    for sx in (-1, 1):
        for zc in [-8.3 + k * 2.25 for k in range(8)]:
            for xo in (-0.95, 0.0, 0.95):
                if rng.random() < 0.2:
                    continue
                y = surf_up(zc, xo) + 0.005
                h_ = rng.uniform(0.07, 0.13)
                bmp = box_bm((sx * 5.2 + xo, y, zc), (rng.uniform(0.7, 0.9), h_, rng.uniform(1.5, 1.9)))
                bmesh.ops.rotate(bmp, cent=(sx * 5.2 + xo, y, zc), matrix=__import__('mathutils').Matrix.Rotation(rng.uniform(-0.03, 0.03), 3, 'Z'), verts=bmp.verts)
                small('skin', bmp, rng.choice(('plate', 'pir_dgray', 'hull', 'steel', 'pir_dgray')))
        for zc in [-7.5 + k * 2.4 for k in range(7)]:                       # yan kaplamalar (dış yüz)
            wd = hsec(zc)[0]
            small('sskin', box_bm((sx * (5.2 + wd * 0.99), -0.1, zc), (rng.uniform(0.05, 0.1), rng.uniform(0.9, 1.3), rng.uniform(1.4, 1.8))), rng.choice(('plate', 'hull')))
    for zc in (-6.4, -4.0, -1.6):                                         # r009: köprü altı yüzey ışıkları (sıcak, emissive) — alt yüz okunur olsun
        for xo in (-1.9, 0.0, 1.9):
            small('ulamp', box_bm((xo, -0.74, zc), (1.1, 0.06, 0.6)), 'win')
    # kanopi + köprü cam şeridi
    small('canopy', loft_bm([(1.0, 0.9, 0.5, 0.05, 2.4, 0, 2.4), (3.0, 1.0, 0.55, 0.05, 2.4, 0, 2.4), (4.4, 0.4, 0.25, 0.05, 2.4, 0, 2.3)], 20), 'steel')
    small('bridgewin', box_bm((0, 1.12, -2.2), (3.0, 0.12, 0.25)), 'win')
    # kıskaç halkaları ve pençeler
    for sx in (-1, 1):
        for k in range(5):
            small('ring', cyl_bm((sx * 1.7, 0.0, 4.0 + k * 1.9), (sx * 1.78, 0.0, 4.25 + k * 1.9), 0.5, None, 16), 'gun')
        small('claw', rot_y(box_bm((sx * 1.6, 0.0, 13.6), (0.5, 0.9, 1.8)), sx * 0.3, (sx * 1.6, 0.0, 13.6)), 'crim')
        small('claw2', rot_y(box_bm((sx * 1.1, 0.0, 14.8), (0.4, 0.8, 1.5)), -sx * 0.45, (sx * 1.1, 0.0, 14.8)), 'crim')
        small('radp', box_bm((sx * 7.58, 0.0, -2.0), (0.04, 3.2, 5.2)), 'steel')
        small('radstripe', box_bm((sx * 7.6, 1.4, -2.0), (0.05, 0.22, 5.2)), 'crim')
        small('radstripe2', box_bm((sx * 7.6, -1.4, -2.0), (0.05, 0.22, 5.2)), 'crim')
        small('baymark', box_bm((sx * 7.2, 1.2, 4.0), (0.12, 0.25, 6.0)), 'crim')
    # ---------------- r006: ölçek ipuçları + işlevsel mühendislik (insan ölçeği: 1 birim ≈ 4,2 m)
    for sx in (-1, 1):
        zs = [-8.4 + k * 1.1 for k in range(3)] + [2.6 + k * 1.15 for k in range(7)]     # radyatörün önü/arkası (radyatör dış yüzü kapatıyor)
        for z in zs:
            wd = 1.9 if z < 2 else (1.9 + (1.4 - 1.9) * (z - 2) / 6.0 if z < 8 else 1.4 + (0.3 - 1.4) * (z - 8) / 4.5)
            for yy in ((0.55, 0.05) if z < 8 else (0.3,)):
                xo = sx * (5.2 + wd * 0.955)
                small('wfr', box_bm((xo, yy, z), (0.07, 0.34, 0.66)), 'hang')
                small('win', box_bm((xo + sx * 0.03, yy, z), (0.06, 0.22, 0.50)), 'win')
        for z in (-7.0, -1.0, 4.5):                                       # bakım kapakları (çerçeve + tutamak) gövde yanında
            small('hatchf', box_bm((sx * 5.2 + sx * 1.84, -0.35, z), (0.06, 0.55, 0.45)), 'steel')
            small('hatchh', box_bm((sx * 5.2 + sx * 1.89, -0.35, z + 0.12), (0.04, 0.04, 0.16)), 'gun')
        for z in (-6.0, -3.0, -0.2):                                      # gövde sırtı kapakları
            small('phatch', box_bm((sx * 5.2, 1.70, z), (0.9, 0.06, 0.7)), 'steel', hi_copy=False)
            small('phandle', box_bm((sx * 5.2, 1.76, z), (0.3, 0.06, 0.06)), 'gun', hi_copy=False)
        for so in (-1, 1):                                                # korkuluk: direkler + üst bar
            x = sx * 5.2 + so * 1.12
            for k in range(11):
                small('post', cyl_bm((x, 1.50, -6.9 + k * 0.76), (x, 1.95, -6.9 + k * 0.76), 0.03, None, 6), 'gun', hi_copy=False)
            small('rail', cyl_bm((x, 1.95, -6.9), (x, 1.95, 0.7), 0.02, None, 6), 'gun', hi_copy=False)
        for k in range(6):                                                # radyatör kaburgaları + soğutucu hatlar
            small('rrib', box_bm((sx * 7.62, -1.5 + k * 0.6, -2.0), (0.10, 0.07, 5.8)), 'gun')
        for z0 in (-3.2, -0.8):
            small('cool', cyl_bm((sx * 7.35, 1.0, z0), (sx * 7.35, 1.0, z0 - 2.4), 0.07, None, 8), 'steel')
        small('fuel', cyl_bm((sx * 4.2, 1.72, -8.0), (sx * 4.2, 1.72, 6.5), 0.06, None, 8), 'steel')      # yakıt hattı (gövde sırtı)
        for z in (-6.0, -2.0, 2.0, 5.5):
            small('clamp', cyl_bm((sx * 4.2, 1.72, z), (sx * 4.2, 1.72, z + 0.12), 0.095, None, 8), 'gun')
        for k in range(6):                                                # ana nozul kaburgaları
            a = k * math.pi / 3
            small('nrib', box_bm((sx * 5.2 + math.cos(a) * 1.28, math.sin(a) * 1.28, -12.4), (0.12, 0.12, 0.8)), 'gun')
        small('hyd', cyl_bm((sx * 2.2, 0.0, 3.0), (sx * 2.2, 0.0, 8.5), 0.12, None, 10), 'gun')            # kıskaç hidroliği
        small('piston', cyl_bm((sx * 2.2, 0.0, 8.5), (sx * 2.0, 0.0, 11.5), 0.07, None, 8), 'steel')
        small('navl', box_bm((sx * 5.2, 0.0, 12.3), (0.1, 0.1, 0.1)), 'hot')                                # seyir ışığı (gövde ucu)
        small('navr', box_bm((sx * 7.7, 1.9, -2.0), (0.1, 0.1, 0.1)), 'hot')
        small('pdbase', cyl_bm((sx * 2.0, 1.1, -6.6), (sx * 2.0, 1.32, -6.6), 0.36, None, 14), 'steel')      # savunma taret (köprü üstü)
        small('pdbarrel', cyl_bm((sx * 2.0, 1.45, -6.6), (sx * 2.0, 1.45, -5.2), 0.06, None, 8), 'gun')
        small('pdbarrel2', cyl_bm((sx * 2.0 + 0.14, 1.45, -6.6), (sx * 2.0 + 0.14, 1.45, -5.2), 0.06, None, 8), 'gun')
    for k in range(6):                                                    # köprü üstü havalandırma panjuru
        small('louv', box_bm((0, 1.14, -5.8 + k * 0.28), (1.4, 0.05, 0.1)), 'gun', hi_copy=False)
    for k in range(4):
        small('ulamp', box_bm((-1.5 + k * 1.0, -0.74, -4.0 + (k % 2) * 1.8 - 0.9), (0.5, 0.05, 0.22)), 'win')
    small('bhatch', box_bm((0, 1.12, -3.4), (0.9, 0.05, 0.8)), 'steel', hi_copy=False)
    small('dish', cyl_bm((0.9, 1.1, -6.2), (0.9, 1.5, -6.2), 0.35, 0.05, 14), 'steel')                  # iletişim çanağı
    for x in (-0.9, 0.0):
        small('ant', cyl_bm((x, 1.1, -7.0), (x, 2.2, -7.0), 0.03, 0.015, 6), 'steel')
    for k in range(7):                                                    # komuta kapsülü kapı + merdiven basamakları
        small('rung', box_bm((1.62, 0.55 + k * 0.17, 0.2), (0.04, 0.05, 0.5)), 'steel')
    small('pdoor', box_bm((1.74, 1.2, 1.3), (0.06, 0.8, 0.6)), 'hang')
    # ana ve dış motor nozulları
    noz = []
    for sx in (-1, 1):
        noz.append((sx * 5.2, 0.0, 1.1)); noz.append((sx * 8.2, -0.4, 0.7))
    socks = []
    for i, (x, y, r) in enumerate(noz, 1):
        z0 = -12.0 if r > 1 else -11.0
        small('bell', cyl_bm((x, y, z0), (x, y, z0 - 0.9), r * 1.05, r * 1.25, 20, cap=False), 'steel')
        small('ncore', cyl_bm((x, y, z0 - 0.35), (x, y, z0 - 0.4), r * 0.8, None, 20), 'hot')
        socks.append({'name': 'ANCH_ENG_%d' % i, 'loc': tuple(geo.g2b(Vector((x, y, z0 - 0.5)) * S)), 'dir': (0.0, 1.0, 0.0), 'extras': {'kind': 'engine'}})
    for z in (-6.8, -1.5):
        small('stripe', box_bm((0, 1.12, z), (4.4, 0.06, 0.6)), 'crim')
    small('antenna', cyl_bm((0, 2.1, 0.0), (0, 3.9, 0.0), 0.05, 0.03, 6), 'steel')
    socks.append({'name': 'ANCH_MUZ_1', 'loc': tuple(geo.g2b(Vector((0.0, 0.0, 16.4)) * S)), 'dir': (0.0, -1.0, 0.0), 'extras': {'kind': 'muzzle'}})
    for i, p in enumerate(((7.0, 0.0, -2.0), (-7.0, 0.0, -2.0), (0.0, 1.2, 6.0)), 1):
        socks.append({'name': 'ANCH_NAV_%d' % i, 'loc': tuple(geo.g2b(Vector(p) * S)), 'dir': (0.0, 0.0, 1.0), 'extras': {'kind': 'nav'}})
    return {'objects': out_body + out_hi, 'sockets': socks}
