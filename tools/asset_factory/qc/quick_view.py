"""Hızlı önizleme: model.blend'den (bake yok) üç çeyrek + yan + üst görünüm. Kullanım: python qc/quick_view.py <model.blend> <çıkış_prefix> [samples]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector
from core import geo, render as R
src, out = sys.argv[1], sys.argv[2]
smp = int(sys.argv[3]) if len(sys.argv) > 3 else 20
bpy.ops.wm.open_mainfile(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('sd_role') != 'hi' and not o.hide_render]
for o in bpy.data.objects:
    if o.get('sd_role') == 'hi':
        o.hide_render = True
lo, hi = geo.bounds(meshes)
c = (lo + hi) / 2; r = (hi - lo).length / 2
R.rig_lookdev(r)
for k, d in {'on34': (-0.55, -0.75, 0.40), 'yan': (1.0, 0.0, 0.08), 'ust': (0.0, 0.001, 1.0)}.items():
    cam = R.camera('c_' + k, tuple(c + Vector(d).normalized() * r * 2.9), tuple(c), 30)
    R.render('%s_%s.png' % (out, k), cam, (800, 500), smp, transparent=False)
