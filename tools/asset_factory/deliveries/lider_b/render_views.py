import bpy, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from core import render as R, geo
src, out = sys.argv[-2:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ms = [o for o in bpy.data.objects if o.type == 'MESH']
lo, hi = geo.bounds(ms); c = (lo + hi) / 2; r = (hi - lo).length / 2
R.rig_lookdev(r)
ld = bpy.data.lights.new('alt_dolgu', 'AREA'); ld.energy = 1.6e5 if False else 9000 * r * r / 100; ld.size = r * 1.6; ld.color = (0.75, 0.85, 1.0)
lo_ = bpy.data.objects.new('alt_dolgu', ld); bpy.context.scene.collection.objects.link(lo_); lo_.location = c + Vector((0, 0.3, -r * 2.2)); lo_.rotation_euler = (3.14159, 0, 0)
for nm, d in (('ust', (0, 0, 1)), ('yan', (1, 0, 0)), ('on', (0, 1, 0))):
    cam = R.camera('o_' + nm, tuple(c + Vector(d) * r * 5), tuple(c), ortho_scale=r * 2.1)
    R.render(f'{out}/{nm}.png', cam, (1600, 1000), 24, view='Standard', transparent=True, bounces=2)
cam = R.camera('p', tuple(c + Vector((-0.55, 0.75, 0.45)).normalized() * r * 2.9), tuple(c), 32)
R.render(f'{out}/ucceyrek.png', cam, (1600, 1000), 32, view='Standard', transparent=False, bounces=2)
