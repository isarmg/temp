"""Select actual published official15 local roots and their real objects, preserve world transforms."""
import bpy,sys
from mathutils import Vector
from pathlib import Path
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B105" for o in s.objects));bpy.context.window.scene=s;bpy.context.view_layer.update()
roots=[o for o in s.objects if o.get("档案编号") in ("B105","B020","B018","B016","B019","B012")];assert len(roots)==6
keep=set(roots)
for o in roots:keep.update(o.children_recursive)
for c in s.collection.children_recursive:
 if any(k in c.name for k in ("B105","B020","B018","B016","B019","B012","教14","阶梯教室","政楼","图书馆","学19","教12")):keep.update(c.all_objects)
for o in s.objects:
 if o.type not in ("MESH","CURVE","FONT","EMPTY"):continue
 if any(k in o.name for k in ("w437731463","OSM 校园地表","自然分枝树干","分段绿篱","S2B_50TMK_20260923_0_L2A")):keep.add(o);continue
 v=[o.matrix_world@Vector(q)for q in o.bound_box]
 if max(q.x for q in v)>=170 and min(q.x for q in v)<=245 and max(q.y for q in v)>=160 and min(q.y for q in v)<=275:keep.add(o)
while True:
 n=len(keep)
 for o in list(keep):
  if o.parent:keep.add(o.parent)
  for m in o.modifiers:
   q=getattr(m,'object',None)
   if q:keep.add(q)
 if len(keep)==n:break
initial=len(s.objects)
for o in list(s.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
print('FIXTURE',initial,len(s.objects),[o.name for o in roots],flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('qa/fixture.blend').resolve()),compress=True,relative_remap=False)
