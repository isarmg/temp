"""Real pinned local joint model test. Independent cold branch must read candidate."""
import bpy,sys,json,gzip,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
import refine_b014_south_west_2027 as a
import refine_dorm14_south_upper114 as e
import refine_dorm14_south_paving114 as paving
import refine_dorm14_south_louver_boxes114 as louvers
import refine_dorm14_east_ends as ends
import refine_dorm14_northwing_inner_glazing104 as inner
import refine_dorm14_west_undercroft104 as west
import refine_b014_roof_fields2027 as roof
from check_dorm_east import check_dorm_east
from check_dorm14_north import verify as northcheck
from refine_dorm14_north import COL as NORTH
from refine_b023_north_east_grass_2027 import signature
from refine_grandstand_west_walk import tree
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B014" for o in s.objects));bpy.context.window.scene=s;bpy.context.view_layer.update()
data=json.load(gzip.open(HERE.parent/"conference-east"/"scope-layers.json.gz","rt"))
def old():
 return {"original_dorms":check_dorm_east(s),"north":northcheck(s,bpy.data.collections[NORTH]),"east_upper":e.check(s),"east_ends":ends.check(s),"south_paving":paving.check(s),"south_louvers":louvers.check(s),"old_inner":inner.check(s),"old_undercroft":west.check(s),"old_roof":roof.check(s,data)}
def sig():
 h={}
 for o in s.objects:
  if o.type!="MESH" or o.name.startswith(a.P):continue
  h[o.name]=(signature(o),[(m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers])
 return json.loads(json.dumps(h,ensure_ascii=False))
def physicalcheck():
 # Actual world-space BVH intersection with every visible old mesh in region.
 dg=bpy.context.evaluated_depsgraph_get();n=0
 for ob in bpy.data.collections[a.COL].objects:
  bb=[ob.matrix_world@Vector(x)for x in ob.bound_box];lo=[min(v[k]for v in bb)for k in range(3)];hi=[max(v[k]for v in bb)for k in range(3)]
  tr=tree(ob,dg)
  for other in s.objects:
   if other.type!="MESH" or other.name.startswith(a.P) or other.hide_render or other.hide_viewport or not other.visible_get():continue
   bb2=[other.matrix_world@Vector(x)for x in other.bound_box]
   if any(max(v[k]for v in bb2)<lo[k] or min(v[k]for v in bb2)>hi[k]for k in range(3)):continue
   assert not tr.overlap(tree(other,dg)),(ob.name,other.name)
   n+=1
 return n
if a.COL not in bpy.data.collections:
 # Official15 contains historic sections. Reinstall only missing later queue121 features
 # in their established chronological order, not the unrelated campus.
 for m,attr in ((e,"COL"),(paving,"COL"),(ends,"COL"),(louvers,"GROUP"),(inner,"GROUP"),(west,"GROUP"),(roof,"COL")):
  if getattr(m,attr) not in bpy.data.collections:
   print("INSTALL OLDER",m.__name__,flush=True)
   if m==roof:m.apply(s,layers=data)
   else:m.apply(s)
 before=old();ss=sig();print("OLD",json.dumps(before,ensure_ascii=False),flush=True)
 res=a.apply(s);assert old()==before and sig()==ss
 physical=physicalcheck();s["B014 southwest QA protected"]=json.dumps(ss,sort_keys=True,ensure_ascii=False)
 s["B014 southwest QA history"]=json.dumps(before,sort_keys=True,ensure_ascii=False);s["B014 southwest physical"]=physical
 print("APPLY PASS",json.dumps(res,ensure_ascii=False),"all old meshes",len(ss),"actual collision candidates",physical,flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True,relative_remap=False)
else:
 assert sig()==json.loads(s["B014 southwest QA protected"])
 assert json.dumps(old(),sort_keys=True,ensure_ascii=False)==s["B014 southwest QA history"]
 res=a.check(s);physical=physicalcheck();assert physical==s["B014 southwest physical"]
 print("COLD PASS",json.dumps(res,ensure_ascii=False),"all old meshes",len(sig()),"actual collision candidates",physical,flush=True)
