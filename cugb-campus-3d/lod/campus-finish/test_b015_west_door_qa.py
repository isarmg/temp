"""Actual west door and original adjacent modules, independent save/cold."""
import bpy,sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
import refine_b015_west_door_walk2027 as a
import refine_dorm10_south_lawn as south,refine_dorm10_northwest_apron107 as apron,refine_dorm10_west_road_stone107 as stone,refine_conference_east_lawn107 as grass,refine_conference_road108_marking as road
import refine_dorm10_south_visible as face
from check_dorm_east import check_dorm_east
from check_dorm10_west_entry import check_dorm10_west_entry
from refine_b023_north_east_grass_2027 import signature
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B015" for o in s.objects));bpy.context.window.scene=s;bpy.context.view_layer.update()
def old():
 return {"dorms":check_dorm_east(s),"entry":check_dorm10_west_entry(s),"south_wall":face.check(s),"south_lawn":south.check(s),"north_apron":apron.check(s),"north_road_shading":stone.check(s),"opposite_road_lawn":grass.check(s),"centerline_road":road.check(s)}
def sig():
 h={}
 for o in s.objects:
  if o.type!="MESH" or o.name.startswith(a.P):continue
  h[o.name]=(signature(o),[(m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers])
 return json.loads(json.dumps(h,ensure_ascii=False))
if a.COL not in bpy.data.collections:
 if stone.SIG not in s.objects[stone.ROAD].data.materials[0]:stone.apply(s)
 before=old();ss=sig();print("OLD",json.dumps(before,ensure_ascii=False),flush=True)
 v=a.apply(s);assert old()==before and sig()==ss
 s["B015 west approach QA signatures"]=json.dumps(ss,sort_keys=True,ensure_ascii=False)
 s["B015 west approach QA old"]=json.dumps(before,sort_keys=True,ensure_ascii=False)
 print("APPLY PASS",json.dumps(v,ensure_ascii=False),"all old meshes",len(ss),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True,relative_remap=False)
else:
 assert sig()==json.loads(s["B015 west approach QA signatures"])
 assert json.dumps(old(),sort_keys=True,ensure_ascii=False)==s["B015 west approach QA old"]
 print("COLD PASS",json.dumps(a.check(s),ensure_ascii=False),"all old meshes",len(sig()),flush=True)
