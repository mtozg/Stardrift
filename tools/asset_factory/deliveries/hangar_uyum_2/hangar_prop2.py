import bpy, sys, math, os
from mathutils import Vector
sys.path.insert(0, '/tmp/hg2wt/tools/asset_factory')
from core import geo, render as R
W = '/tmp/hg2wt/models/glb/'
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
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple((x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c)
M = {}
def mat(n, c, e=None, metal=0.0, rough=0.6):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if e: b.inputs['Emission Color'].default_value = (*e, 1); b.inputs['Emission Strength'].default_value = 6.0
    return m
M['dark'] = mat('dark', (0.06, 0.07, 0.085), rough=0.7); M['steel'] = mat('steel', (0.34, 0.36, 0.40), metal=0.3, rough=0.5)
M['amber'] = mat('amber', (1, .6, .2), e=(1.0, 0.55, 0.15)); M['cyan'] = mat('cyan', (.4, .8, 1), e=(0.45, 0.8, 1.0)); M['yellow'] = mat('yellow', (.8, .6, .05), rough=0.6)
M['light'] = mat('light', (0.58, 0.62, 0.68), rough=0.55); M['num'] = mat('num', (0.85, 0.85, 0.8), rough=0.7)
M['d_wall'] = mat('d_wall', lin('#2C2A24'), metal=0.35, rough=0.55)      # kapı gunmetal (ana)
M['d_wall2'] = mat('d_wall2', lin('#3D3B35'), metal=0.35, rough=0.55)
M['d_rib'] = mat('d_rib', lin('#1D1C18'), metal=0.4, rough=0.5)           # kaburga / koyu çerçeve
M['d_brass'] = mat('d_brass', lin('#9E8961'), metal=0.6, rough=0.4)       # pirinç şerit/numara
M['d_amber'] = mat('d_amber', lin('#D7B258'), e=lin('#D7B258'))          # amber lamba (kapı)
M['d_haz'] = mat('d_haz', lin('#B58A41'), rough=0.6)                      # uyarı şeridi sarısı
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
    RIB = XSEG / 4                                   # kapı modül ritmi: segment başına 4 kaburga
    for sx in (-1, 1):
        xw = sx * (OW / 2 - 0.12)
        box((xw, 0.0, L / 2), (0.05, OH - 0.5, L), 'd_wall')                              # duvar kaplaması: kapı gunmetal tonu
        for k in range(int(L / RIB) + 1):
            z = k * RIB
            box((xw - sx * 0.02, 0.0, z), (0.08, OH - 0.5, 0.14), 'd_rib')                 # kaburga ritmi (kapıyla aynı)
        for k in range(int(L / RIB)):
            z = RIB / 2 + k * RIB
            box((xw - sx * 0.03, 0.2, z), (0.04, 1.1, RIB - 0.5), 'd_wall2')              # panel dolgusu (iki ton)
            box((xw - sx * 0.04, 0.9, z), (0.03, 0.16, 0.16), 'd_amber')                   # kapıdaki gibi küçük amber lambalar
            box((xw - sx * 0.04, -0.5, z), (0.03, 0.16, 0.16), 'd_amber')
        box((xw - sx * 0.03, 1.95, L / 2), (0.04, 0.08, L), 'd_brass')                     # pirinç üst şerit
        box((xw - sx * 0.03, -1.9, L / 2), (0.04, 0.08, L), 'd_brass')                     # pirinç alt şerit
        for k in range(4):                                                                  # numaralı bakım kapakları (B), pirinç rakam
            z = 1.4 + k * 5.4
            box((xw - sx * 0.05, -0.6, z), (0.04, 1.9, 1.1), 'd_rib')
            seg7('%d%d' % (k + 1, 4 + k), (xw - sx * 0.07, 0.7, z), 0.3, 'd_brass', -sx)
        tubez((xw - sx * 0.3, -1.0, 0.2), (xw - sx * 0.3, -1.0, L - 0.2), 0.04, 'd_brass')    # korkuluk (B)
        for k in range(12): tubez((xw - sx * 0.3, -1.0, 0.5 + k * 1.9), (xw - sx * 0.3, -2.0, 0.5 + k * 1.9), 0.03, 'd_brass')
    # tavan-duvar birleşiminde uyarı bandı (kapı başlığındaki gibi): sarı/koyu bloklar
    for k in range(int(L / 0.5)):
        for sx in (-1, 1):
            box((sx * (OW / 2 - 0.3), OH / 2 - 0.12, 0.25 + k * 0.5), (0.4, 0.05, 0.45), 'd_haz' if k % 2 == 0 else 'd_rib')
    # iniş pedi işaretleri (C): zeminde amber-koyu bloklar + amber iniş ışıkları
    for k in range(10):
        box((0.0, -2.58, 1.0 + k * 2.3), (4.4, 0.012, 0.9), 'd_haz' if k % 2 == 0 else 'd_rib')
        for sx in (-1, 1): box((sx * 2.5, -2.55, 1.2 + k * 2.3), (0.18, 0.04, 0.18), 'd_amber')
VIEW = 'corridor'
def render(path, cool=False):
    sc = bpy.context.scene
    R.rig_neutral()
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    cd = bpy.data.cameras.new('c'); cd.lens = 28
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    if VIEW == 'door':
        cam.location = (0.0, -XSEG * 3 + 9.0, 0.3); cam.rotation_euler = (Vector((0, -1, 0.0))).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 32
    elif VIEW == 'wall':
        cam.location = (2.6, -7.0, 0.2); cam.rotation_euler = (Vector((-1.0, -0.35, 0.0))).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 30
    else:
        cam.location = (1.8, 0.8, -1.2); cam.rotation_euler = (Vector((-0.06, -1, 0.03))).to_track_quat('-Z', 'Y').to_euler()
    R.render(path, cam, (1000, 560), 24, view='Standard', transparent=False, bounces=1)
name = sys.argv[-3]; VIEW = sys.argv[-2]
if name != 'before': variant(name)
render(os.path.join(OUT, name + '_' + VIEW + '.png'))
