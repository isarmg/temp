"""B013 north candidate actual local apply/save, then independent cold readback."""
import bpy,sys,json,gzip,hashlib,struct
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
import refine_b013_north_facade2027 as n
from check_dorm18_eave import check_dorm18_eave
from check_dorm18_east_crown import check_dorm18_east_crown
from check_dorm18_south_crown import check_dorm18_south_crown
from check_dorm18_east_returns import check_dorm18_east_returns
from check_dorm18_canopy_row import check_dorm18_canopy_row
from refine_b013_west_roof_blocks import check as check_roof,apply as apply_roof,COL as ROOF_COL
from refine_b023_north_east_grass_2027 import signature
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B013" for o in s.objects));bpy.context.window.scene=s;bpy.context.view_layer.update()
with gzip.open(HERE.parent.parent/"model"/"campus-layers.json.gz","rt") as f:full=json.load(f)
def old():
 return {"eave":check_dorm18_eave(s,full),"east_crown":check_dorm18_east_crown(s,full),"south_crown":check_dorm18_south_crown(s,full),"east_returns":check_dorm18_east_returns(s,full),"canopy":check_dorm18_canopy_row(s,full),"roof":check_roof(s)}
def sig():
 h={}
 for o in s.objects:
  if o.type!="MESH" or o.get(n.TAG):continue
  z=hashlib.sha256()
  if o.data.shape_keys:
   for k in o.data.shape_keys.key_blocks:
    z.update(k.name.encode())
    for q in k.data:z.update(struct.pack("<3f",*q.co))
  h[o.name]=(signature(o),o.hide_get(),z.hexdigest(),[(m.name,m.type,m.show_render,m.show_viewport,getattr(getattr(m,"object",None),"name",None))for m in o.modifiers])
 return json.loads(json.dumps(h,ensure_ascii=False))
def collisions():
 root=n.root_of(s);c=bpy.data.collections[n.COL];dg=bpy.context.evaluated_depsgraph_get();counts=0
 def bounds(o):
  e=o.evaluated_get(dg);p=[e.matrix_world@Vector(v)for v in e.bound_box];return [(min(v[i]for v in p),max(v[i]for v in p))for i in range(3)]
 # root is a deliberate thin seating overlap; all other old physical objects
 # whose real world boxes meet the new bounds are individually tested.
 for o in c.objects:
  bb=bounds(o);a=n.bvh(o,dg)
  for q in s.objects:
   if q==root or q.get(n.TAG) or q.type!="MESH" or q.hide_get() or q.hide_viewport:continue
   b=bounds(q)
   if any(x[1]<y[0] or x[0]>y[1]for x,y in zip(bb,b)):continue
   e=q.evaluated_get(dg)
   if not e.data.polygons:continue
   assert not a.overlap(n.bvh(q,dg)),(o.name,q.name)
   counts+=1
 return counts
if n.COL not in bpy.data.collections:
 if ROOF_COL not in bpy.data.collections:apply_roof(s)
 before=old();ss=sig();print("OLD",json.dumps(before,ensure_ascii=False),flush=True)
 n.apply(s);result=n.check(s);assert old()==before and sig()==ss
 result["actual_existing_collision_pairs"]=collisions()
 s["B013 north QA old"]=json.dumps(before,sort_keys=True,ensure_ascii=False);s["B013 north QA signatures"]=json.dumps(ss,sort_keys=True,ensure_ascii=False)
 print("APPLY PASS",json.dumps(result,ensure_ascii=False),"all old meshes",len(ss),flush=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True,relative_remap=False)
else:
 assert sig()==json.loads(s["B013 north QA signatures"])
 assert json.dumps(old(),sort_keys=True,ensure_ascii=False)==s["B013 north QA old"]
 result=n.check(s);result["actual_existing_collision_pairs"]=collisions()
 print("COLD PASS",json.dumps(result,ensure_ascii=False),"all old meshes",len(sig()),flush=True)
