import bpy
from pathlib import Path
p=Path('campus-ci-repair-0102/official15.blend').resolve()
prefixes=('B023 ·','64 · B023','01 · B023','B036 ·','11 · B036','B036 餐饮中心','餐饮西北转口','国际会议中心南沿108','北马路 ·','北马路098','会议中心东侧')
with bpy.data.libraries.load(str(p),link=False) as (src,dst):
 dst.collections=[n for n in src.collections if n.startswith(prefixes)]
 dst.objects=[n for n in src.objects if n.startswith(('B023 · 地大国际会议中心 ·','B036 · 餐饮中心 · w627109330','residential · ','service · ','footway · ')) or n in ('OSM 校园地表','摇篮路')]
for c in dst.collections:
 if c.name not in bpy.context.scene.collection.children and not any(c.name in k.children for k in dst.collections):
  bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
print('FIX',len(bpy.context.scene.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('b023-east-new/fixture.blend').resolve()),compress=True)
