"""GLB'yi Blender'a alıp tek görünüm render eder (oyun-dışı hızlı kıyas).
Kullanım: python qc/glb_view.py <model.glb> <çıkış.png> [yön x,y,z] [samples] [genişlik,yükseklik]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector
from core import geo, render as R
src, out = sys.argv[1], sys.argv[2]
d = tuple(float(x) for x in sys.argv[3].split(',')) if len(sys.argv) > 3 else (-0.55, -0.75, 0.40)
smp = int(sys.argv[4]) if len(sys.argv) > 4 else 16
size = tuple(int(x) for x in sys.argv[5].split(',')) if len(sys.argv) > 5 else (800, 500)
geo.reset_scene()
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
lo, hi = geo.bounds(meshes)
c = (lo + hi) / 2; r = (hi - lo).length / 2
R.rig_lookdev(r)
cam = R.camera('c_v', tuple(c + Vector(d).normalized() * r * 2.9), tuple(c), 30)
R.render(out, cam, size, smp, transparent=False)
