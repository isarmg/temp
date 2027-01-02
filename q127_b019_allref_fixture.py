"""B019 fallback fixture: retain all reference boundary objects from true full file, local actual mesh/instances and old model."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent/"cugb-campus-3d"/"lod"/"campus-finish";sys.path[:0]=[str(P),str(P.parent),str(P.parent.parent)]
from refine_b023_north_east_grass_2027 import signature
scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"));bpy.context.window.scene=scene;bpy.context.view_layer.update()
roots=[o for o in scene.objects if o.get("档案编号")=="B019"];assert len(roots)==1
refs=[o for o in scene.objects if any(k in o.name for k in ("参考","边界","outline","boundary","reference","Reference","界线","占位")) or o.name in ("校园与街区模型底板","OSM 校园地表")]
assert any(o.name=="校区参考边界" for o in refs)
keep=set(roots)|set(refs)
for o in roots:keep.update(o.children_recursive)
for c in scene.collection.children_recursive:
 if any(k in c.name for k in ("B019","教12","探工")):keep.update(c.all_objects)
for o in scene.objects:
 if o.type not in ("MESH","CURVE","FONT","EMPTY"):continue
 if any(k in o.name for k in ("B019","教12","探工","w437731465","OSM 校园地表","校园与街区模型底板")):keep.add(o);continue
 q=[o.matrix_world@Vector(v)for v in o.bound_box]
 if max(v.x for v in q)>=225 and min(v.x for v in q)<=311 and max(v.y for v in q)>=220 and min(v.y for v in q)<=292:keep.add(o)
while True:
 n=len(keep)
 for o in list(keep):
  if o.parent:keep.add(o.parent)
  for m in o.modifiers:
   q=getattr(m,"object",None)
   if q:keep.add(q)
 if n==len(keep):break
before=len(scene.objects)
rnames=[x.name for x in refs];refsig={x.name:signature(x) for x in refs if x.type=="MESH"}
for o in list(scene.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
assert all(n in scene.objects for n in rnames)
assert all(signature(scene.objects[n])==h for n,h in refsig.items())
scene["B019 full reference names"]=json.dumps(rnames,ensure_ascii=False)
scene["B019 full reference signatures"]=json.dumps(refsig,ensure_ascii=False)
print("B019 REFERENCE COMPLETE FIXTURE",before,len(scene.objects),"ALL REFS",len(refs),json.dumps(rnames,ensure_ascii=False),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True,relative_remap=False)
