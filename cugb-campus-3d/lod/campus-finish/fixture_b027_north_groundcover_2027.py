import bpy,sys,hashlib
from pathlib import Path
f=Path(sys.argv[-1]);h=hashlib.sha256()
with f.open('rb')as st:
 for b in iter(lambda:st.read(1<<20),b''):h.update(b)
assert h.hexdigest()=='5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4'
s=bpy.context.scene
keys=('B027','B038','清真','家属29','高三楼','穆斯林','OSM 校园地表','service ·','footway ·','步道','人行','自然分枝树干','树干','草皮','草地','草坪','绿地','绿篱','乔木','树池')
with bpy.data.libraries.load(str(f),link=False)as(src,dst):
 dst.objects=[n for n in src.objects if any(k in n for k in keys)]
 dst.collections=[n for n in src.collections if any(k in n for k in ('B027','B038','清真餐厅','家属29'))]
 print('SELECT',len(dst.objects),len(dst.collections),flush=True)
for c in dst.collections:
 if c and c.name not in s.collection.children:s.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'base.blend'),compress=True)
