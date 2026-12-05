import bpy, sys, os
from mathutils import Vector
sys.path.insert(0,'/tmp/astwt/tools/asset_factory')
from core import render as R, geo
src,out,tag=sys.argv[-3:]
os.makedirs(out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
ms=[o for o in bpy.data.objects if o.type=='MESH']
for o in ms:
    if 'LOD1' in o.name or (o.parent and 'LOD1' in o.parent.name): o.hide_render=True
vis=[o for o in ms if not o.hide_render]
lo,hi=geo.bounds(vis); c=(lo+hi)/2; r=(hi-lo).length/2
R.rig_lookdev(r)
for nm,d in (('yakin',1.9),('uzak',9.0)):
    cam=R.camera(nm,tuple(c+Vector((-0.55,0.75,0.45)).normalized()*r*d),tuple(c),32)
    R.render(f'{out}/{tag}_{nm}.png',cam,(1280,720),24,view='Standard',transparent=False,bounces=2)
