import bpy,sys
from pathlib import Path
p=Path('campus-ci-repair-0102/official15.blend').resolve()
prefixes=('11 · B036 餐饮中心','B036 ·','B036 餐饮中心','北马路 · 餐饮中心北门接道','餐饮中心北门 · 西侧临楼石铺','餐饮西北转口 ·','餐饮中心东南弧廊 ·','夏日广场 · 连续平面铺装校正','夏日广场 · 花岗岩板、树池和紫藤廊架')
with bpy.data.libraries.load(str(p),link=False) as (src,dst):
 dst.collections=[n for n in src.collections if n.startswith(prefixes)]
 dst.texts=[n for n in src.texts if n=='B036 字牌替代字形 · SIL OFL']
 dst.objects=[n for n in src.objects if n.startswith('B036 · 餐饮中心 · w627109330') or n in ('residential · w627111142','residential · w1478721513','OSM 校园地表','夏日广场 · 连续平面石板与炭灰嵌带','B036 · 灰蓝双片屋面及连续中缝') or n.startswith('错缝花岗岩板 · ')]
for c in dst.collections:bpy.context.scene.collection.children.link(c)
for t in dst.texts:t.use_fake_user=True
for o in dst.objects:
 if o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
print('FULLFIX',len(bpy.context.scene.objects),[c.name for c in dst.collections],flush=True)
for t in dst.texts:t.use_fake_user=True
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(Path('b036-realign-new/fixture-full.blend').resolve()),compress=True)
