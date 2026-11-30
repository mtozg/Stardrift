"""Siyah silüet testi (Cycles, malzeme override siyah, beyaz zemin). Kullanım: python qc/silhouette.py <prepare_klasörü> <çıkış_prefix>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector
from core import geo, render as R
src, out = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'prepared.blend'))
for o in list(bpy.data.objects):
    if o.name.startswith('LOD1') or o.type in ('CAMERA', 'LIGHT'):
        if o.type == 'MESH':
            o.hide_render = True
        else:
            bpy.data.objects.remove(o)
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
lo, hi = geo.bounds(meshes); c = (lo + hi) / 2; r = (hi - lo).length / 2
m = bpy.data.materials.new('sil'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (0, 0, 0, 1)
nt.links.new(e_.outputs['Emission'], o_.inputs['Surface'])
w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (1, 1, 1, 1)
bpy.context.view_layer.material_override = m
for k, d in {'on34': (-0.55, -0.75, 0.40), 'yan': (1.0, 0.0, 0.08)}.items():
    cam = R.camera('c_' + k, tuple(c + Vector(d).normalized() * r * 2.9), tuple(c), 30)
    sc = bpy.context.scene; sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 1000, 625
    sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '%s_%s.png' % (out, k)
    bpy.ops.render.render(write_still=True)
