import bpy
from pathlib import Path
p=Path('campus-ci-repair-0102/official15.blend').resolve()
with bpy.data.libraries.load(str(p),link=False) as (src,dst):
 dst.collections=[n for n in src.collections if n.startswith(('B018','政楼','B016 ·','B016 图书馆','B016图书馆','01 · B016','B016西','B016东','B016屋顶','秋时','金石坪','森园','摇篮路'))]
 dst.objects=[n for n in src.objects if n.startswith(('B018','政楼','B016 ·','residential · ','service · ','footway · ','政楼 · 东','秋时','金石坪','森园','摇篮路')) or n in ('OSM 校园地表','自然分枝树干','分段绿篱（非逐株定位）','自然分枝树冠','原生树冠')]
 print('collections',[n for n in dst.collections],flush=True)
for c in dst.collections:
 if not any(c.name in k.children for k in dst.collections):bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
print('FIX',len(bpy.context.scene.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('b016-sw-recover/fixture-joint.blend').resolve()),compress=True)
