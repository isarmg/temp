import bpy,sys,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent; f=Path(sys.argv[-1]); h=hashlib.sha256()
with f.open('rb') as st:
 for b in iter(lambda:st.read(1<<20),b''):h.update(b)
assert h.hexdigest()=='5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4'
s=bpy.context.scene
with bpy.data.libraries.load(str(f),link=False) as (src,dst):
 dst.collections=[n for n in src.collections if 'B016' in n or 'B018' in n]
 dst.objects=[n for n in src.objects if any(t in n for t in ('B016','B018','政楼 · 东','OSM 校园地表','自然分枝树干','分段绿篱','草地','草坪','绿化','树穴','绿岛','w43773146'))]
 print('SELECT',len(dst.collections),len(dst.objects),flush=True)
for c in dst.collections:
 if c and c.name not in s.collection.children:s.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update();print('SCENE',len(s.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'base.blend'),compress=True)
