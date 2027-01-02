import bpy
from pathlib import Path
p=Path('campus-ci-repair-0102/official15.blend').resolve();s=bpy.context.scene
prefixes=('11 · B036 餐饮中心','B036 ·','B036 餐饮中心','北马路 · 餐饮中心北门接道','餐饮中心北门 · 西侧临楼石铺','餐饮西北转口 ·','餐饮中心东南弧廊 ·','夏日广场','夏广','北马路 · 新生代广场南侧','森园')
with bpy.data.libraries.load(str(p),link=False) as(src,dst):
 dst.collections=[n for n in src.collections if n.startswith(prefixes)]
 dst.texts=[n for n in src.texts if n=='B036 字牌替代字形 · SIL OFL']
 dst.objects=[n for n in src.objects if n.startswith(('B036 · 餐饮中心 · w627109330','错缝花岗岩板 · ','residential · ','service · ','footway · ')) or n in ('OSM 校园地表','夏日广场 · 连续平面石板与炭灰嵌带','B036 · 灰蓝双片屋面及连续中缝','自然分枝树干','自然分枝树冠','分段绿篱（非逐株定位）','原生树冠')]
 print('LOAD',len(dst.objects),len(dst.collections),flush=True)
for c in dst.collections:
 if c and not any(c.name in k.children for k in dst.collections if k):s.collection.children.link(c)
for t in dst.texts:t.use_fake_user=True
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
print('FIX',len(s.objects),[c.name for c in dst.collections],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('summer-nw-recover/fixture.blend').resolve()),compress=True)
