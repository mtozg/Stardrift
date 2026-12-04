"""Gezegen/ay önizleme: python render_body.py <ad> <before|after> <çıktı.png>  (Blender/bpy, Cycles). before = oyundaki mevcut harita, after = yeni STD haritalar"""
import bpy, sys, math, os
from mathutils import Vector
R0 = '/tmp/gezuret'; T = os.path.dirname(os.path.abspath(__file__)) + '/tex/'
A = R0 + '/assets/img/'
name, var, out = sys.argv[-3:]
CFG = {  # before-harita, atmosfer rengi, yarıçap payı, eğiklik
 'veyra': (A + 'pmap_0.webp', (0.42, 0.7, 1.0), 0.07),
 'orrin': (A + 'env_giant.webp', (1.0, 0.77, 0.54), 0.05),
 'lira': (A + 'env_moon.webp', None, 0),
 'marzan': (A + 'pmap_mars.webp', (1.0, 0.6, 0.4), 0.04),
 'buzay': (A + 'pmap_buzay.webp', (0.67, 0.82, 1.0), 0.04)}
bef, atm, ar = CFG[name]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 900; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.005, 0.01, 1)
def img(p, nc=False):
    i = bpy.data.images.load(p)
    if nc: i.colorspace_settings.name = 'Non-Color'
    return i
def mk_mat(alb, nrm=None, rough=0.9, emit=None, nstr=1.0):
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(alb); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if nrm:
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img(nrm, True); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstr
        nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    if emit:
        e = nt.nodes.new('ShaderNodeTexImage'); e.image = img(emit); nt.links.new(e.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.5
    return m
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=128, ring_count=64); ob = bpy.context.active_object; bpy.ops.object.shade_smooth()
ob.rotation_euler = (math.radians(15), 0, math.radians(-30))
if var == 'before':
    ob.data.materials.append(mk_mat(bef))
elif var == 'after2':
    T2 = os.path.dirname(os.path.abspath(__file__)) + '/tex_v2/'
    n = lambda s: T2 + name + '_' + s + '_v2.webp'
    nr = n('normal_hd') if os.path.exists(n('normal_hd')) else None
    ob.data.materials.append(mk_mat(n('albedo_hd'), nr, 0.85, None, 1.0))
else:
    n = lambda s: T + name + '_' + s + '.webp'
    nr = n('normal_std') if os.path.exists(n('normal_std')) else None
    em = None
    ob.data.materials.append(mk_mat(n('albedo_std'), nr, 0.85, em, 1.0 if name != 'lira' else 1.4))
    if False and name == 'veyra':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.012, segments=96, ring_count=48); cl = bpy.context.active_object; bpy.ops.object.shade_smooth(); cl.rotation_euler = ob.rotation_euler
        m = bpy.data.materials.new('c'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(n('cloud_std'), True)
        dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); dif.inputs[0].default_value = (1, 1, 1, 1); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); o_ = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(t.outputs['Color'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(dif.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0]); cl.data.materials.append(m)
if False and atm:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1 + ar, segments=96, ring_count=48); a = bpy.context.active_object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('a'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.2; em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*atm, 1)
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0; sc2 = nt.nodes.new('ShaderNodeMath'); sc2.operation = 'MULTIPLY'; sc2.inputs[1].default_value = 3.0
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); o_ = nt.nodes.new('ShaderNodeOutputMaterial')
    lw.inputs['Blend'].default_value = 0.5
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(lw.outputs['Facing'], mu.inputs[0]); nt.links.new(inv.outputs[0], mu.inputs[1])
    m4 = nt.nodes.new('ShaderNodeMath'); m4.operation = 'MULTIPLY'; m4.inputs[1].default_value = 4.0; nt.links.new(mu.outputs[0], m4.inputs[0])
    pw.inputs[1].default_value = 2.0; nt.links.new(m4.outputs[0], pw.inputs[0]); nt.links.new(pw.outputs[0], mx.inputs[0])
    em.inputs['Strength'].default_value = 1.6
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0]); a.data.materials.append(m)
ld = bpy.data.lights.new('s', 'SUN'); ld.energy = 4.5; lo = bpy.data.objects.new('s', ld); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(75), 0, math.radians(115))
cd = bpy.data.cameras.new('c'); cd.lens = 70; cd.clip_start = 0.01; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (1.5, -2.2, 0.3) if os.environ.get('NEAR') else (0, -6.2, 0.6); cam.rotation_euler = ((Vector((0.75, 0, 0)) if os.environ.get('NEAR') else Vector((0, 0, 0))) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
