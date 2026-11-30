"""Önizleme: koridor GLB'sini 3 modül + özgün kapı GLB'si ile Blender'da çizer. Kullanım: python hangar_render.py <ist> <before|after> <corridor|door|wall> <çıktı.png>"""
import bpy, sys, os
from mathutils import Vector
R0 = '/tmp/hg2wt'
sys.path.insert(0, R0 + '/tools/asset_factory')
from core import render as R
ST, VAR, VIEW, OUT = sys.argv[1:5]
XSEG = 7.6
bpy.ops.wm.read_factory_settings(use_empty=True)
def imp(path, dy):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.parent is None: o.location.y += dy
cor = R0 + '/models/glb/hangar_koridor_%s.glb' % ST if VAR == 'before' else R0 + '/tools/asset_factory/deliveries/hangar_uyum_2/glb/hangar_koridor_%s.glb' % ST
for i in range(3): imp(cor, -XSEG * i)
imp(R0 + '/models/glb/hangar_kapi_%s.glb' % ST, -XSEG * 3)
sc = bpy.context.scene; R.rig_neutral()
cd = bpy.data.cameras.new('c'); cd.lens = 28
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
if VIEW == 'door':
    cam.location = (0.0, -XSEG * 3 + 9.0, 0.3); cam.rotation_euler = Vector((0, -1, 0.0)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 32
elif VIEW == 'wall':
    cam.location = (2.6, -7.0, 0.2); cam.rotation_euler = Vector((-1.0, -0.35, 0.0)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 30
else:
    cam.location = (1.8, 0.8, -1.2); cam.rotation_euler = Vector((-0.06, -1, 0.03)).to_track_quat('-Z', 'Y').to_euler()
R.render(OUT, cam, (1000, 560), 24, view='Standard', transparent=False, bounces=1)
