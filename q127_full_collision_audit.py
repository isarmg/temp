"""Full official15 collision-risk audit of B013, B019, B025. In-memory only: no deletion, no save or original hide changes."""
import bpy,sys,json,gzip,traceback
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent;P=HERE/"cugb-campus-3d"/"lod"/"campus-finish";sys.path[:0]=[str(P),str(P.parent),str(P.parent.parent)]
import refine_b013_north_facade2027 as b13,refine_b013_west_roof_blocks as roof13
import refine_b019_ne_hedge2027 as b19,teach12_north_reveals as n19,teach12_east_reveals as e19,refine_teach12_west_alley074 as w19
import refine_b025_roof_fields as b25,refine_testing_south_upper_2027 as s25
from check_dorm18_eave import check_dorm18_eave
from check_dorm18_east_crown import check_dorm18_east_crown
from check_dorm18_south_crown import check_dorm18_south_crown
from check_dorm18_east_returns import check_dorm18_east_returns
from check_dorm18_canopy_row import check_dorm18_canopy_row
from refine_b023_north_east_grass_2027 import signature
L=json.load(gzip.open(P.parent/"conference-east/scope-layers.json.gz","rt"));F=json.load(gzip.open(P.parent.parent/"model/campus-layers.json.gz","rt"))
scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"));bpy.context.window.scene=scene;bpy.context.view_layer.update()
initial=set(scene.objects);print("FULL ORIGINAL SCENE OBJECTS",len(initial),flush=True)
def bound(o,dg=None):
 q=o.evaluated_get(dg) if dg else o
 pts=[q.matrix_world@Vector(v)for v in q.bound_box]
 return [(round(min(v[i]for v in pts),5),round(max(v[i]for v in pts),5))for i in range(3)]
refs=[o for o in initial if o.type=="MESH" and any(k in o.name for k in ("参考","边界","outline","boundary","reference","Reference","界线","占位"))]
print("ALL REFERENCE CANDIDATES",len(refs),flush=True)
for o in sorted(refs,key=lambda o:o.name):
 print("REFERENCE",o.name,bound(o),o.hide_render,o.hide_viewport,o.hide_get(),o.visible_get(),list(o.keys()),flush=True)
def check_ref_kept():
 assert initial.issubset(set(scene.objects)) and all(o.name in scene.objects for o in refs)
 print("ORIGINAL SCENE KEPT",len(initial),len(refs),flush=True)
def b13_old():
 return {"eave":check_dorm18_eave(scene,F),"east_crown":check_dorm18_east_crown(scene,F),"south_crown":check_dorm18_south_crown(scene,F),"east_returns":check_dorm18_east_returns(scene,F),"canopy":check_dorm18_canopy_row(scene,F),"roof":roof13.check(scene)}
def run13():
 if roof13.COL not in bpy.data.collections:roof13.apply(scene)
 prev=b13_old();b13.apply(scene);q=b13.check(scene);assert b13_old()==prev
 dg=bpy.context.evaluated_depsgraph_get();root=b13.root_of(scene);c=bpy.data.collections[b13.COL];cnt=0
 for o in c.objects:
  a=bound(o,dg);bt=b13.bvh(o,dg)
  for old in scene.objects:
   if old==root or old.get(b13.TAG) or old.type!="MESH" or old.hide_get() or old.hide_viewport or old.hide_render:continue
   b=bound(old,dg)
   if any(x[1]<y[0] or x[0]>y[1]for x,y in zip(a,b)):continue
   e=old.evaluated_get(dg)
   if not e.data.polygons:continue
   print("B013 ACTUAL OLD PAIR",o.name,old.name,flush=True)
   assert not bt.overlap(b13.bvh(old,dg)),(o.name,old.name)
   cnt+=1
 print("B013 FULL COLLISIONS",cnt,"OLD",prev,"NEW",q,flush=True)
def run19():
 if w19.COL not in bpy.data.collections:w19.apply(scene)
 if n19.COL not in bpy.data.collections:n19.apply(scene,L)
 if e19.COL not in bpy.data.collections:e19.apply(scene,L)
 prev={o.name:signature(o) for o in b19.old(scene)}
 print("B019 OLD NAMES",len(prev),json.dumps(sorted(prev),ensure_ascii=False),flush=True)
 print("B019 REFERENCE INTERSECTION",[(o.name,bound(o)) for o in refs if o.name in prev],flush=True)
 old={"north":n19.check(scene,L),"east":e19.check(scene,L),"west":w19.check(scene)}
 q=b19.apply(scene);assert old=={"north":n19.check(scene,L),"east":e19.check(scene,L),"west":w19.check(scene)}
 assert all(signature(scene.objects[n])==h for n,h in prev.items())
 print("B019 FULL INITIAL",q,flush=True)
 # Only actual later road-mutating module(s) if their original named object is in the actual recorded signature.
 # Their q127 build order is after B019.
 import refine_teach14_east_apron2027 as a14,refine_admin_east_apron2027 as a18
 if a14.R in prev or a18.ROAD in prev:
  print("B019 LATER SHARED ROAD",a14.R,a18.ROAD,flush=True)
  if a14.COL not in bpy.data.collections:a14.apply(scene)
  if a18.COL not in bpy.data.collections:a18.apply(scene)
 print("B019 FULL AFTER RELEVANT LATER",b19.check(scene),flush=True)
def run25():
 if s25.COL not in bpy.data.collections:s25.apply_testing_south_upper_2027(scene,L)
 print("B025 ORIGINAL PIPE",len(bpy.data.collections[b25.PIPE_COL].objects),flush=True)
 q=b25.apply(scene,L);print("B025 FULL NEW",q,flush=True)
 print("B025 FULL READBACK",b25.check(scene,L),flush=True)
results={}
for tag,test in (("B013",run13),("B019",run19),("B025",run25)):
 try:
  test();check_ref_kept();results[tag]="PASS"
 except Exception as ex:
  results[tag]="FAIL "+repr(ex);traceback.print_exc();check_ref_kept()
print("FULL COLLISION AUDIT RESULTS",json.dumps(results,ensure_ascii=False),flush=True)
# Keep the job successful for evidence capture even if a genuine candidate assertion was caught:
# parent must read the explicit per-target results; no verified pass if any FAIL.
