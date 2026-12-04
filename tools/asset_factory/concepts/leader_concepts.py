"""Lider (korsan lideri, ~120 m sınıfı, oyundaki 'leader' / patron) — 3 KONSEPT (PREVIEW kütle modeli, üretim varlığı DEĞİL).
Sanat yönü: koyu gunmetal + kan kırmızısı (düşman palet ailesi, vurgu #C8323F); her konseptin kendi silüeti; jenerik uçak kanadı yok; Kurt/Yağmacı/Akbaba'dan ayrı.
A "Kale": kalın tuğla gövde, sırtta komuta kulesi, yan hangar ağızları, omuz taretleri, 4 motor, kama pruva.
B "Kenet": çift gövdeli (katamaran) H silüet, aralarında köprü + tutma kancası/kıskaç çerçevesi, dış motorlar, radyatör yüzgeçleri.
C "Omurga": çok uzun ince omurga, önde dev harpun topu, altında asılı komuta kapsülü, yanlarda açık tank çiftlikleri, arkada halka motor kümesi.
Kullanım: python leader_concepts.py <A|B|C> <çıkış_klasörü>"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import sahin_concepts as S
from sahin_concepts import loft, tube, box, plate_bm, nozzle, canopy, add, mat, MATS, lights, render, bmesh
import akbaba_concepts as AK


def setup():
    S.setup_mats()
    MATS['hullc'] = mat('hullc', (0.085, 0.07, 0.075), 0.35, 0.55)            # koyu gövde (gunmetal-kırmızımsı)
    MATS['crim'] = mat('crim', (0.50, 0.06, 0.09), 0.0, 0.5)                  # vurgu #C8323F ailesi
    MATS['steel'] = mat('steel', (0.30, 0.31, 0.33), 0.8, 0.45)
    MATS['plate'] = mat('plate', (0.20, 0.17, 0.17), 0.5, 0.55)
    MATS['hang'] = mat('hang', (0.01, 0.01, 0.012), 0.0, 0.9)
    MATS['win'] = mat('win', (1, 0.55, 0.3), 0, 0.5, emit=(1.0, 0.5, 0.2))


def rz(bm, ang, c=(0, 0, 0)): return AK.rz(bm, ang, c)


def build_A():
    hs = [(-13, 4.0, 2.4, 2.0, 4.0), (-9, 6.4, 3.2, 2.6, 4.0), (2, 6.5, 3.4, 2.7, 4.0), (8, 4.8, 2.7, 2.2, 3.6), (12.5, 1.3, 0.9, 0.8, 3.4), (14.5, 0.4, 0.3, 0.3, 3.0)]
    add(loft(hs, 40), 'hull', 'hullc', True)
    for (z0, z1, w, y) in ((-10, -3, 5.6, 3.35), (-2, 6, 4.4, 3.5), (6, 11, 2.2, 2.6)):               # basamaklı üst zırh
        add(box((0, y, (z0 + z1) / 2), (w, 0.55, z1 - z0)), 'plate', 'plate', True, 0.02)
    add(box((0, 5.3, -3.2), (3.2, 3.6, 4.4)), 'tower', 'hullc', True, 0.05)                           # komuta kulesi
    add(box((0, 6.2, -0.9), (2.6, 0.7, 0.5)), 'bridge', 'win', True)                                  # köprü cam şeridi
    add(box((0, 7.4, -3.2), (2.2, 0.5, 3.2)), 'twr_top', 'plate', True, 0.02)
    add(tube((0, 7.6, -3.2), (0, 10.4, -3.2), 0.06, 0.03, 8), 'ant', 'steel', True)
    add(tube((1.0, 7.7, -4.0), (1.0, 8.5, -4.0), 0.5, None, 20), 'dish', 'steel', True)
    for sx in (-1, 1):
        add(box((sx * 6.55, 0.2, 3.0), (0.4, 1.9, 5.5)), 'bay', 'hang', True)                         # hangar ağzı (avcı filosu)
        add(box((sx * 6.65, 1.3, 3.0), (0.2, 0.25, 5.6)), 'baymark', 'crim', True)
        add(box((sx * 6.7, -1.9, -4.5), (0.5, 0.9, 6.5)), 'sponson', 'plate', True, 0.04)
        for z in (-6.5, -2.5, 6.0):                                                                    # omuz taretleri
            add(tube((sx * 4.6, 3.5, z), (sx * 4.6, 4.2, z), 0.85, None, 24), 'tur', 'steel', True)
            add(tube((sx * 4.6, 4.2, z), (sx * 4.6, 4.2, z + 2.8), 0.16, None, 12), 'brl', 'gun', True)
        add(box((sx * 3.0, 3.2, 9.0), (0.7, 0.5, 2.2)), 'ram', 'crim', True, 0.02)
    for x, y in ((-2.2, 1.0), (2.2, 1.0), (-2.2, -1.1), (2.2, -1.1)):
        nozzle(x, y, -13.0, 1.25, 1.6)
    for z in (-8.5, 0.0, 5.5):
        add(box((0, 3.62, z), (5.2, 0.05, 0.7)), 'stripe', 'crim', True)
    for k in range(8):
        add(box((0, 2.6 - k * 0.0, 12.8 + 0.0), (0.001, 0.001, 0.001)), 'n', 'hullc', True)


def build_B():
    for sx in (-1, 1):
        hs = [(-12, 1.0, 1.0, 1.0, 3.0, 0, 0), (-9, 1.9, 1.6, 1.4, 3.4, 0, 0), (2, 1.9, 1.7, 1.5, 3.4, 0, 0), (8, 1.4, 1.2, 1.0, 3.0, 0, 0), (12.5, 0.3, 0.25, 0.25, 2.4, 0, 0)]
        hs = [(z, w, hu, hd, p, sx * 5.2, 0) for (z, w, hu, hd, p, cx, cy) in hs]
        add(loft(hs, 36), 'hull', 'hullc', True)
        add(box((sx * 5.2, 1.85, -3.0), (2.6, 0.5, 8.0)), 'plate', 'plate', True, 0.03)
        add(box((sx * 7.5, 0.0, -2.0), (0.12, 3.8, 6.0)), 'rad', 'steel', True)                       # radyatör yüzgeci (dikey)
        add(box((sx * 7.58, 0.0, -2.0), (0.04, 3.2, 5.2)), 'radp', 'crim', True)
        add(tube((sx * 5.2, 0.0, 12.0), (sx * 5.2, 0.0, 12.0), 0.01, None, 6), 'x', 'steel', True)
        nozzle(sx * 5.2, 0.0, -12.0, 1.1, 1.5)
        for dx in (-1, 1):
            nozzle(sx * 5.2 + dx * 1.35 * 0 + sx * 1.0, 1.2 * dx, -11.0, 0.5, 0.8) if False else None
        add(tube((sx * 8.2, -0.4, -11.0), (sx * 8.2, -0.4, -6.0), 0.55, None, 24), 'poded', 'steel', True)   # dış motor kapsülü
        nozzle(sx * 8.2, -0.4, -11.0, 0.7, 1.0)
        add(box((sx * 3.2, 0.0, -6.0), (0.5, 0.5, 1.2)), 'strut', 'plate', True, 0.02)
    add(box((0, 0.2, -4.0), (4.6, 1.8, 6.5)), 'bridge', 'hullc', True, 0.06)                              # köprü/gantri gövdesi
    hc = [(-2.0, 1.2, 0.8, 0.6, 2.6, 0, 1.2), (0.5, 1.8, 1.4, 0.8, 2.8, 0, 1.2), (3.5, 1.4, 1.0, 0.7, 2.6, 0, 1.2), (6.0, 0.4, 0.3, 0.3, 2.4, 0, 1.2)]
    add(loft(hc, 32), 'pod', 'plate', True)                                                              # komuta kapsülü
    canopy((1.0, 4.4), 1.9, 0.9, 0.5, 2.4)
    for sx in (-1, 1):                                                                                     # kıskaç kolları
        add(tube((sx * 1.7, 0.0, 3.0), (sx * 1.9, 0.0, 13.0), 0.35, None, 18), 'arm', 'steel', True)
        for k in range(5): add(tube((sx * 1.7, 0.0, 4.0 + k * 1.9), (sx * 1.78, 0.0, 4.25 + k * 1.9), 0.5, None, 18), 'ring', 'gun', True)
        add(box((sx * 1.2, 0.0, 14.0), (0.5, 0.9, 2.0), sx * 0.35), 'claw', 'crim', True, 0.02)
        add(box((sx * 0.6, 0.0, 15.2), (0.4, 0.8, 1.5), -sx * 0.5), 'claw2', 'crim', True, 0.02)
    add(box((0, 0.0, 9.5), (4.0, 0.3, 0.5)), 'gantry', 'plate', True)
    for z in (-6.8, -1.5): add(box((0, 1.12, z), (4.4, 0.06, 0.6)), 'stripe', 'crim', True)


def build_C():
    sp = [(-14, 1.3, 1.3, 1.3, 2.4), (-9, 1.7, 1.7, 1.7, 2.6), (6, 1.7, 1.7, 1.7, 2.6), (10, 1.1, 1.1, 1.1, 2.4), (11.5, 0.6, 0.6, 0.6, 2.2)]
    add(loft(sp, 40), 'spine', 'hullc', True)
    add(tube((0, 0, 11.0), (0, 0, 19.0), 0.95, 0.65, 32), 'harp', 'steel', True)                         # harpun topu
    for k in range(7): add(tube((0, 0, 11.5 + k * 1.0), (0, 0, 11.7 + k * 1.0), 1.22 - k * 0.02, None, 32), 'coil', 'gun', True)
    add(tube((0, 0, 19.0), (0, 0, 20.5), 0.38, 0.12, 20), 'tip', 'crim', True)
    add(box((0, 2.2, -4.0), (0.35, 2.4, 5.5)), 'fin', 'plate', True, 0.02)                                # sırt yüzgeci
    add(box((0, 2.9, 0.5), (1.6, 0.8, 2.2)), 'dome', 'hullc', True, 0.05)
    hc = [(1.0, 0.7, 0.7, 0.6, 2.6, 0, -3.0), (4.5, 1.7, 1.2, 1.0, 2.8, 0, -3.0), (8.0, 1.5, 1.1, 0.9, 2.8, 0, -3.0), (10.5, 0.4, 0.3, 0.3, 2.4, 0, -3.0)]
    add(loft(hc, 36), 'pod', 'plate', True)                                                              # asılı komuta kapsülü
    canopy((5.0, 9.5), -2.0, 0.9, 0.55, 3.2)
    add(box((0, -1.7, 4.0), (0.8, 1.9, 6.5)), 'pylon', 'hullc', True, 0.04)
    for sx in (-1, 1):                                                                                     # açık tank çiftlikleri (3'lü silindir demet)
        for dy, dz in ((0.9, 0.0), (-0.9, 0.0), (0.0, 1.6)):
            pass
        for (ox, oy) in ((3.4, 1.2), (3.4, -1.2), (5.0, 0.0)):
            add(tube((sx * ox, oy, -9.5), (sx * ox, oy, 4.0), 0.95, None, 28), 'tank', 'steel', True)
            for z in (-8.5, -5.0, -1.5, 2.0): add(tube((sx * ox, oy, z), (sx * ox, oy, z + 0.35), 1.02, None, 28), 'strap', 'crim' if z == -5.0 else 'gun', True)
        add(box((sx * 2.4, 0.0, -2.8), (1.7, 0.25, 13.5)), 'truss', 'plate', True)
        add(box((sx * 4.2, 0.0, -8.4), (3.4, 0.25, 0.6)), 'truss2', 'plate', True)
    for k in range(6):                                                                                     # halka motor kümesi
        a = k * math.pi / 3; nozzle(math.cos(a) * 2.6, math.sin(a) * 2.6, -14.0, 0.85, 1.4)
    nozzle(0, 0, -14.0, 1.2, 1.8)
    add(tube((0, 0, -9.0), (0, 0, -8.7), 2.9, None, 36), 'ring', 'plate', True)


def persp(sc):
    cd = bpy.data.cameras.new('c'); cd.lens = 36; o = bpy.data.objects.new('c', cd); bpy.context.scene.collection.objects.link(o)
    o.location = (-sc * 0.62, -sc * 0.8, sc * 0.36)
    o.rotation_euler = (Vector((0.0, 2.0, 0.0)) - o.location).to_track_quat('-Z', 'Z').to_euler()
    return o


if __name__ == '__main__':
    which, out = sys.argv[-2], sys.argv[-1]
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup()
    {'A': build_A, 'B': build_B, 'C': build_C}[which]()
    SC = 58.0
    PF = float(os.environ.get('PF', '1.05'))
    ONLY = os.environ.get('ONLY_PERSP')
    for k, sc_ in (() if ONLY else (('top', SC), ('side', SC), ('front', SC * 0.62))):
        render(os.path.join(out, 'sil_%s.png' % k), S.cam(k, sc_), (1800, 1080), 'wb')
    render(os.path.join(out, 'sil_persp.png'), persp(SC * PF), (1800, 1080), 'wb')
    bpy.context.view_layer.material_override = None
    lights()
    for k, sc_ in (() if ONLY else (('top', SC), ('side', SC), ('front', SC * 0.62))):
        render(os.path.join(out, 'c_%s.png' % k), S.cam(k, sc_), (1800, 1080), 'cycles', 32)
    render(os.path.join(out, 'c_persp.png'), persp(SC * PF), (1800, 1080), 'cycles', 48)
    print('DONE', which)
