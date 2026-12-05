import bpy, sys, math, os
from mathutils import Vector
alb, glow, out, rot = sys.argv[-4], sys.argv[-3], sys.argv[-2], float(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 1000; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.006, 0.012, 1)
def img(p, nc=False):
    i = bpy.data.images.load(p)
    if nc: i.colorspace_settings.name = 'Non-Color'
    return i
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=128, ring_count=64); ob = bpy.context.active_object; bpy.ops.object.shade_smooth()
ob.rotation_euler = (math.radians(15), 0, math.radians(rot))
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(alb); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
e = nt.nodes.new('ShaderNodeTexImage'); e.image = img(glow, True); nt.links.new(e.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = float(os.environ.get('EMS','0.7'))
ob.data.materials.append(m)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.05, segments=96, ring_count=48); a = bpy.context.active_object; bpy.ops.object.shade_smooth()
am = bpy.data.materials.new('a'); am.use_nodes = True; n2 = am.node_tree; n2.nodes.clear()
lw = n2.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
inv = n2.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; n2.links.new(lw.outputs['Facing'], inv.inputs[1])
pw = n2.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 5.0; n2.links.new(lw.outputs['Facing'], pw.inputs[0])
em = n2.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*[float(x) for x in os.environ.get('ATM','0.3,1.0,0.7').split(',')], 1); em.inputs['Strength'].default_value = 0.9
tr = n2.nodes.new('ShaderNodeBsdfTransparent'); mx = n2.nodes.new('ShaderNodeMixShader'); oo = n2.nodes.new('ShaderNodeOutputMaterial')
n2.links.new(pw.outputs[0], mx.inputs[0]); n2.links.new(tr.outputs[0], mx.inputs[1]); n2.links.new(em.outputs[0], mx.inputs[2]); n2.links.new(mx.outputs[0], oo.inputs[0]); a.data.materials.append(am)
ld = bpy.data.lights.new('s', 'SUN'); ld.energy = 3.0; lo = bpy.data.objects.new('s', ld); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(80), 0, math.radians(50))
cd = bpy.data.cameras.new('c'); cd.lens = 70; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -6.2, 0.6); cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
