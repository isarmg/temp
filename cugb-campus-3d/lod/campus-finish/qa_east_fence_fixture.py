import bpy
from pathlib import Path
p=Path('qa/official15.blend').resolve();s=bpy.context.scene
keys=('东操场北侧','东场北','东篮球场','东篮球','东操场主场','东操场东缘','东操场 ·','金石坪','摇篮路','44 · 摇篮路东段','47 · 金石坪')
with bpy.data.libraries.load(str(p),link=False)as(src,dst):
 dst.collections=[n for n in src.collections if n.startswith(keys)]
 dst.objects=[n for n in src.objects if n.startswith(('pitch · w171762250','residential · ','service · ','footway · ','unclassified · '))or n in ('OSM 校园地表','摇篮路','路沿石 · 与地图道路轮廓一致','自然分枝树干','自然分枝树冠','分段绿篱（非逐株定位）','原生树冠','逸夫楼 · 折叶原型 21','逸夫楼 · 折叶原型 68')]
 print('LOAD',len(dst.objects),len(dst.collections),dst.collections,flush=True)
for c in dst.collections:
 if c and not any(c.name in k.children for k in dst.collections if k):s.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
assert len(s.objects)>=807,len(s.objects)
print('FIX',len(s.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('qa/fixture.blend').resolve()),compress=True)
