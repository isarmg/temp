"""Real B065+B066 fixture with old south aperture and alley tests; save/cold reopen."""
import bpy,gzip,json,struct,hashlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from b065_north_cladding import apply,check,P
import b065_south_ribbon as south
import b065_b066_lane_shoulders as lane
from qc_history_museum_north import check_museum_north
from qc_history_museum_east import check_museum_east
from refine_b065_roof_transition import check as roof
from check_b066_south_facade import check_b066_south_facade
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B065" for o in s.objects));bpy.context.window.scene=s
bpy.context.view_layer.update()
def signature():
 out={}
 for o in s.objects:
    if o.name.startswith(P) or o.type!="MESH":continue
    h=hashlib.sha256()
    for v in o.data.vertices:h.update(struct.pack("3f",*v.co))
    for p in o.data.polygons:
        h.update(struct.pack("i",p.material_index))
        for i in p.vertices:h.update(struct.pack("i",i))
    out[o.name]=(h.hexdigest(),tuple(round(x,8)for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple(m.name for m in o.modifiers),tuple(g.name for g in o.vertex_groups))
 return hashlib.sha256(repr(sorted(out.items())).encode()).hexdigest(),len(out)
def oldchecks():
 return {"south":south.check(s,data),"north":check_museum_north(s),"east":check_museum_east(s),"roof":roof(s),"lane":lane.check(s,data),"b066south":check_b066_south_facade(s)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
 if south.COL not in bpy.data.collections:south.apply(s,data)
 sig=signature();old=oldchecks();new=apply(s,data);assert signature()==sig and oldchecks()==old
 s["b065_north_cladding_sig"]=sig[0];s["b065_north_cladding_count"]=sig[1];s["b065_north_cladding_old"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
 sig=signature();old=oldchecks();new=check(s,data)
 assert sig==(s["b065_north_cladding_sig"],s["b065_north_cladding_count"])
 assert json.dumps(old,ensure_ascii=False,sort_keys=True)==s["b065_north_cladding_old"]
print("B065_NORTH_CLADDING_RESULT",json.dumps({"mode":args[0],"new":new,"old":old,"signature":sig},ensure_ascii=False,sort_keys=True),flush=True)
