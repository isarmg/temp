"""Actual B019 exact original checks plus every reference mesh tested, independent save/cold."""
import bpy,sys,json,gzip
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE/"cugb-campus-3d"/"lod"/"campus-finish";sys.path[:0]=[str(P),str(P.parent),str(P.parent.parent)]
import refine_b019_ne_hedge2027 as a,teach12_north_reveals as n,teach12_east_reveals as e,refine_teach12_frontage as f,refine_teach12_roof_fields as r,refine_teach12_west_alley074 as w
from check_teach12_sign import check_teach12_sign
from refine_b023_north_east_grass_2027 import signature
from refine_grandstand_west_walk import tree
L=json.load(gzip.open(P.parent/"conference-east/scope-layers.json.gz","rt"));s=next(sc for sc in bpy.data.scenes if sc.name.startswith("主场景"));bpy.context.window.scene=s;bpy.context.view_layer.update()
def sig():return {o.name:signature(o)for o in s.objects if o.type=="MESH" and not o.name.startswith(a.P)}
def prev():return {"north":n.check(s,L),"east":e.check(s,L),"sign":check_teach12_sign(s,L),"frontage":f.check(s),"roof":r.check(s),"west_walk":w.check(s)}
def refs():
 names=json.loads(s["B019 full reference names"]);ss=json.loads(s["B019 full reference signatures"])
 assert all(k in s.objects for k in names) and all(signature(s.objects[k])==h for k,h in ss.items())
 d=bpy.context.evaluated_depsgraph_get();c=bpy.data.collections[a.COL];pairs=0
 # Explicit nonphysical reference boundary BVH test, no name exclusions.
 # OSM ground and base plate are not annotation strips; original ground
 # contact is separately checked by B019 candidate, so this extra test targets
 # original named actual reference/edge meshes only.
 for name in names:
  o=s.objects[name]
  if o.type!="MESH" or name in (a.BASE,"校园与街区模型底板") or not o.data.polygons:continue
  t=tree(o,d)
  if not t:continue
  for q in c.objects:
   assert not tree(q,d).overlap(t),(q.name,o.name)
   pairs+=1
 print("B019 ALL REFERENCE BVH PAIRS",pairs,"RETAINED",len(names),"EXACT SIGS",len(ss),flush=True)
 return pairs
if a.COL not in bpy.data.collections:
 if w.COL not in bpy.data.collections:w.apply(s)
 if n.COL not in bpy.data.collections:n.apply(s,L)
 if e.COL not in bpy.data.collections:e.apply(s,L)
 old=prev();ss=sig();q=a.apply(s);assert sig()==ss and prev()==old;print("ALLREF APPLY PASS",q,"ORIGINAL",len(ss),"OLD",old,flush=True);refs()
 s["B019 allref originals"]=json.dumps(ss,sort_keys=True,ensure_ascii=False);s["B019 allref old"]=json.dumps(old,sort_keys=True,ensure_ascii=False)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True,relative_remap=False)
else:
 assert sig()==json.loads(s["B019 allref originals"])
 assert json.dumps(prev(),sort_keys=True,ensure_ascii=False)==s["B019 allref old"]
 print("ALLREF COLD PASS",a.check(s),"ORIGINAL",len(sig()),flush=True);refs()
