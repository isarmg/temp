import bpy,sys,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;f=Path(sys.argv[-1]);h=hashlib.sha256()
with f.open('rb') as st:
 for b in iter(lambda:st.read(1<<20),b''):h.update(b)
assert h.hexdigest()=='5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4'
s=bpy.context.scene
with bpy.data.libraries.load(str(f),link=False) as (src,dst):
 dst.collections=[n for n in src.collections if 'B095' in n or '西操场' in n or '西运动场' in n]
 dst.objects=[n for n in src.objects if ('B095' in n or 'OSM 校园地表' in n)]
 print('SELECT',len(dst.collections),len(dst.objects),flush=True)
for c in dst.collections:
 if c and c.name not in s.collection.children:s.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update();print('SCENE',len(s.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'base.blend'),compress=True)
