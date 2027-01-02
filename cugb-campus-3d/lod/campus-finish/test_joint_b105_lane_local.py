import bpy,sys,gzip,json
from pathlib import Path
# Blender --background <actual lane candidate> --python-exit-code 1 --python this.py -- apply <out.blend>
# Blender --background <out.blend> --python-exit-code 1 --python this.py -- check
P=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index("--")+1:]
sys.path[:0]=[str(P),str(P.parent)]
# Optional support source directory for historical selected fixture only.
if len(args)>2:
 S=Path(args[2]).resolve()
 sys.path.extend([str(S),str(S.parent)])
import refine_b066_east_lane_brick059 as lane
import teach14_north_stair_recess as north
import teach14_north_display_shelters as boards
import teach14_west_service_door as west
import refine_teach14_roof_projections as roof
from check_b066_east_facade import check_b066_east_facade
from check_b066_south_facade import check_b066_south_facade
from check_teaching import check_north_plaque
from mathutils import Vector
data=json.loads(gzip.decompress((P.parent/"conference-east/scope-layers.json.gz").read_bytes()))
s=bpy.context.scene
def old():
 return {"east_lane":lane.check(s),"b066_east":check_b066_east_facade(s),"b066_south":check_b066_south_facade(s),"north":north.check(s,data),"boards":boards.check(s,data),"roof":roof.check(s),"plaque":check_north_plaque(s,data)}
mode=args[0]
if mode=="apply":
 print("BASE LANE",lane.check(s),flush=True)
 if north.COL not in bpy.data.collections:north.apply(s,data)
 if boards.COL not in bpy.data.collections:boards.apply(s,data)
 state=old();print("PRE",json.dumps(state,ensure_ascii=False,sort_keys=True),flush=True)
 print("WEST",west.apply(s,data),flush=True)
 assert old()==state
 s["joint_b105_lane_old"]=json.dumps(state,ensure_ascii=False,sort_keys=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
 state=old();assert json.dumps(state,ensure_ascii=False,sort_keys=True)==s["joint_b105_lane_old"]
 print("WEST",west.check(s,data),flush=True)
print("JOINT_OLD",json.dumps(state,ensure_ascii=False,sort_keys=True),flush=True)
