"""v2 GLB -> oyun yükleyici sözleşmesine uyumlu paket: AST_demir_1..3 (LOD0 geometri), PICK_demir (cevher 1), ORE_demir_2/3, kök SD_ast_demir; LOD1 çıkarılır.
Kullanım: python oyun_paketi.py <v2.glb> <çıktı.glb>"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
from core import export
src, dst = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
root = bpy.data.objects.new('SD_ast_demir', None); bpy.context.scene.collection.objects.link(root)
keep = []
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    n = o.name.split('.')[0]
    if n.endswith('_LOD1'): bpy.data.objects.remove(o, do_unlink=True); continue
    o.name = n.replace('_LOD0', '').replace('ORE_demir_1', 'PICK_demir'); o.data.name = o.name
    o.location = (0, 0, 0); o.scale = (1, 1, 1); o.parent = root; keep.append(o)
print(export.export_glb(dst, keep + [root]), [o.name for o in keep])
