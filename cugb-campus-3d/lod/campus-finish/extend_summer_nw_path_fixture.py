import bpy
from pathlib import Path
p=Path('campus-ci-repair-0102/official15.blend').resolve();s=bpy.context.scene
keys=('北马路098 · 连续实景铺面校正','教工餐厅 B022 · 东南实景石铺面','B022东南广场 · 连续实景铺面校正')
with bpy.data.libraries.load(str(p),link=False)as(src,dst):
 dst.collections=[n for n in src.collections if n in keys]
 assert len(dst.collections)==len(keys),dst.collections
for c in dst.collections:s.collection.children.link(c)
bpy.context.view_layer.update();print('EXTEND',len(s.objects),[c.name for c in dst.collections],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('summer-nw-recover/fixture-joint.blend').resolve()),compress=True)
