import bpy, sys, math, os
from mathutils import Vector
sys.path.insert(0, '/tmp/hgwt/tools/asset_factory')
from core import geo, render as R
W = '/tmp/hgwt/models/glb/'
OUT = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
XSEG = 7.6; OW, OH = 9.0, 5.2
def imp(path, dy):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None: o.location.y += dy
    return new
for i in range(3): imp(W + 'hangar_koridor_ankora.glb', -XSEG * i)
imp(W + 'hangar_kapi_ankora.glb', -XSEG * 3)
M = {}
def mat(n, c, e=None, metal=0.0, rough=0.6):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if e: b.inputs['Emission Color'].default_value = (*e, 1); b.inputs['Emission Strength'].default_value = 6.0
    return m
M['dark'] = mat('dark', (0.06, 0.07, 0.085), rough=0.7); M['steel'] = mat('steel', (0.34, 0.36, 0.40), metal=0.3, rough=0.5)
M['amber'] = mat('amber', (1, .6, .2), e=(1.0, 0.55, 0.15)); M['cyan'] = mat('cyan', (.4, .8, 1), e=(0.45, 0.8, 1.0)); M['yellow'] = mat('yellow', (.8, .6, .05), rough=0.6)
M['light'] = mat('light', (0.58, 0.62, 0.68), rough=0.55); M['num'] = mat('num', (0.85, 0.85, 0.8), rough=0.7)
def g2b(p): return Vector((p[0], -p[2], p[1]))     # oyun uzayı (x, y yukarı, z boy) → Blender
def box(c, s, key):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.scale = (s[0], s[2], s[1]); o.location = g2b(c); o.data.materials.append(M[key]); return o
def tubez(p0, p1, r, key):
    d = g2b(p1) - g2b(p0); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=12); o = bpy.context.active_object
    o.location = (g2b(p0) + g2b(p1)) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(M[key]); return o
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def seg7(text, c, h, key, face):
    w = h * .55; t = h * .13; gap = w * .4; tot = len(text) * w + (len(text) - 1) * gap
    sg = {'a': (0, h / 2, w, t), 'g': (0, 0, w, t), 'd': (0, -h / 2, w, t), 'b': (w / 2, h / 4, t, h / 2), 'c': (w / 2, -h / 4, t, h / 2), 'f': (-w / 2, h / 4, t, h / 2), 'e': (-w / 2, -h / 4, t, h / 2)}
    for i, ch in enumerate(text):
        u0 = -tot / 2 + i * (w + gap) + w / 2
        for s in SEG[ch]:
            du, dv, su, sv = sg[s]; z = c[2] + (-(u0 + du) if face > 0 else (u0 + du))
            box((c[0] + face * 0.01, c[1] + dv, z), (0.015, sv, su), key)
def variant(name):
    L = XSEG * 3
    for sx in (-1, 1):
        xw = sx * (OW / 2 - 0.12)
        if name == 'A':                          # malzeme/doku kontrastı: koyu alt şerit, açık üst panel hattı, amber çizgi, kapı rengiyle uyum
            box((xw, -1.55, L / 2), (0.05, 1.5, L), 'dark')
            box((xw, 1.35, L / 2), (0.05, 0.16, L), 'amber')
            box((xw, 0.2, L / 2), (0.05, 0.08, L), 'cyan')
            for k in range(8):
                box((xw, 0.9, 0.4 + k * (L - 0.8) / 7), (0.06, 1.9, 0.07), 'steel')
        if name == 'B':                          # ölçek ipuçları: numaralı bakım kapakları, korkuluk, kablo kanalı, tavan boruları
            for k in range(4):
                z = 1.4 + k * 5.4
                box((xw, -0.6, z), (0.06, 1.9, 1.1), 'steel'); box((xw - sx * 0.04, -0.2, z + 0.4), (0.05, 0.1, 0.06), 'dark')
                seg7('%d%d' % (k + 1, 4 + k), (xw - sx * 0.045, 0.7, z), 0.3, 'num', -sx)
            tubez((xw - sx * 0.3, -1.0, 0.2), (xw - sx * 0.3, -1.0, L - 0.2), 0.04, 'steel')
            for k in range(12): tubez((xw - sx * 0.3, -1.0, 0.5 + k * 1.9), (xw - sx * 0.3, -2.0, 0.5 + k * 1.9), 0.03, 'steel')
            tubez((sx * 2.4, 2.45, 0.2), (sx * 2.4, 2.45, L - 0.2), 0.12, 'steel')
            box((sx * 3.2, -2.55, L / 2), (0.9, 0.06, L), 'dark')
    if name == 'C':                              # gemi yerleşimi/ışık: iniş pedi işaretleri + sıra iniş ışıkları + tavan şerit ışığı
        for k in range(10):
            box((0.0, -2.58, 1.0 + k * 2.3), (4.4, 0.012, 0.9), 'yellow' if k % 2 == 0 else 'dark')
        for k in range(10):
            for sx in (-1, 1): box((sx * 2.5, -2.55, 1.2 + k * 2.3), (0.18, 0.04, 0.18), 'amber')
        box((0, 2.55, L / 2), (0.3, 0.05, L), 'cyan')
def render(path, cool=False):
    sc = bpy.context.scene
    R.rig_neutral()
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    cd = bpy.data.cameras.new('c'); cd.lens = 28
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (1.8, 0.8, -1.2); cam.rotation_euler = (Vector((-0.06, -1, 0.03))).to_track_quat('-Z', 'Y').to_euler()
    R.render(path, cam, (1000, 560), 24, view='Standard', transparent=False, bounces=1)
name = sys.argv[-2]
if name != 'before': variant(name)
render(os.path.join(OUT, name + '.png'))
