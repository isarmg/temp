"""QA working copy only. Retain actual original objects, parents, visibility, and local neighbors."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[-1]).resolve()
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B015" for o in s.objects))
bpy.context.window.scene=s;bpy.context.view_layer.update()
roots=[o for o in s.objects if o.get("档案编号") in ("B014","B015")]
assert len(roots)==2
keep=set(roots)
for o in roots:keep.update(o.children_recursive)
for c in s.collection.children_recursive:
 if any(k in c.name for k in ("B014","B015","学14","学10")):keep.update(c.all_objects)
for o in s.objects:
 if o.type not in ("MESH","CURVE","FONT","EMPTY"):continue
 if any(k in o.name for k in ("B014","B015","学14","学10","OSM 校园地表","w544569994","S2B_50TMK_20260923_0_L2A")):
  keep.add(o);continue
 v=[o.matrix_world@Vector(q) for q in o.bound_box]
 if max(q.x for q in v) >=-112 and min(q.x for q in v)<=39 and max(q.y for q in v)>=125 and min(q.y for q in v)<=236:keep.add(o)
# Preserve parent chains and modifier operands of retained objects.
while True:
 n=len(keep)
 for o in list(keep):
  if o.parent:keep.add(o.parent)
  for m in o.modifiers:
   q=getattr(m,"object",None)
   if q:keep.add(q)
 if len(keep)==n:break
initial=len(s.objects)
for o in list(s.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
assert all(o.name in s.objects for o in roots)
print("FIXTURE",initial,len(s.objects),"root names",[o.name for o in roots],flush=True)
for c in s.collection.children_recursive:
 if any(k in c.name for k in ("B014","B015","学14","学10")):print("RETAINED",c.name,len(c.all_objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
