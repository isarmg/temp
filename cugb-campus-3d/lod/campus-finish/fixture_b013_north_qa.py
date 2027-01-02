"""Local working QA copy of actual official B013 and all neighboring original data."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[-1]).resolve()
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B013" for o in s.objects))
bpy.context.window.scene=s;bpy.context.view_layer.update()
roots=[o for o in s.objects if o.get("档案编号")=="B013" and o.get("地图ID")=="w244249223"];assert len(roots)==1
keep=set(roots)
for o in roots:keep.update(o.children_recursive)
for c in s.collection.children_recursive:
 if any(k in c.name for k in ("B013","学18")):keep.update(c.all_objects)
for o in s.objects:
 if o.type not in ("MESH","CURVE","FONT","EMPTY"):continue
 if any(k in o.name for k in ("B013","学18","OSM 校园地表")):keep.add(o);continue
 v=[o.matrix_world@Vector(q) for q in o.bound_box]
 if max(q.x for q in v)>=-175 and min(q.x for q in v)<=-110 and max(q.y for q in v)>=260 and min(q.y for q in v)<=310:keep.add(o)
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
print("FIXTURE",initial,len(s.objects),"root",roots[0].name,"children",len(roots[0].children),flush=True)
for c in s.collection.children_recursive:
 if any(k in c.name for k in ("B013","学18")):print("RETAINED",c.name,len(c.all_objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
