import bpy
from pathlib import Path
p=Path('qa/official15.blend').resolve();s=bpy.context.scene
keys=('淼园','07 · 淼园','B011','B007','教13','教1 ·','教1楼','教1南','教1西侧')
names=('OSM 校园地表','花园','花园 · 原边界草皮','自然分枝树干','自然分枝树冠','分段绿篱（非逐株定位）','原生树冠','逸夫楼 · 折叶原型 21','逸夫楼 · 折叶原型 68','路沿石 · 与地图道路轮廓一致','B011 · 综合教学楼（教13楼） · w244249221','东侧入口局部灰石前场','东侧侧门 · 台阶','B007 · 教1楼 · w171762553','立面脚窄灰石散水带','教1西侧 · 浅灰慢行侧铺面')
with bpy.data.libraries.load(str(p),link=False)as(src,dst):
 dst.collections=[n for n in src.collections if n.startswith(keys)]
 dst.objects=[n for n in src.objects if n.startswith(('树干 ','树冠 ','溪','淼园','校园长椅','residential · ','service · ','footway · ','unclassified · '))or n in names]
 print('LOAD',len(dst.objects),len(dst.collections),dst.collections,flush=True)
for c in dst.collections:
 if c and not any(c.name in k.children for k in dst.collections if k):s.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
for name in names[:4]+names[-6:]: assert name in s.objects,name
print('FIX',len(s.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('qa/fixture.blend').resolve()),compress=True)
