"""once/sonra kivilcim lookdev render (Blender, oyun ici degil). python3 render_kivilcim.py <glb> <cikti_prefix>   (tools/asset_factory icinden)"""
import sys, math, bpy
from mathutils import Vector
sys.path.insert(0, '.')
from core import geo
src, pre = sys.argv[1], sys.argv[2]
geo.reset_scene(); bpy.ops.import_scene.gltf(filepath=src)
ms = [o for o in bpy.data.objects if o.type == 'MESH']
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in ms:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
ctr = (mn + mx) / 2; R = (mx - mn).length / 2
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
sc.render.resolution_x = 900; sc.render.resolution_y = 700
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.005, 0.008, 1); sc.world = w
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.0; so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(35))
for nm, mult in (('uzak', 4.1), ('yakin', 1.7)):
    cam = bpy.data.cameras.new('c'); cam.angle = math.radians(35); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
    co.location = ctr + Vector((0.3, -1, 0.35)).normalized() * R * mult
    co.rotation_euler = (ctr - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    sc.render.filepath = f'{pre}_{nm}.png'; bpy.ops.render.render(write_still=True)
