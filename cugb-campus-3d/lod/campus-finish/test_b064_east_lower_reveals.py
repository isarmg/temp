"""Actual official selective fixture with previous east1/2 closures and roof; save/cold reopen."""
import bpy,gzip,json,sys,hashlib,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from b064_east_lower_reveals import apply,check,P,MASK
from check_b064_corner import check_b064_corner
from check_b059_north import check_b059_north
from refine_b059_west import check_b059_west
from refine_b059_east import check_b059_east
import refine_b064_south_middle as south
import refine_b064_east_low_trees as garden
import refine_east_pair_hip_roofs as roof
data=json.loads(gzip.decompress((HERE.parent/"conference-east/scope-layers.json.gz").read_bytes()))
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B064" for o in s.objects));bpy.context.window.scene=s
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
    out[o.name]=(h.hexdigest(),tuple(round(x,8)for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple(m.name for m in o.modifiers if m.name!=MASK),tuple(g.name for g in o.vertex_groups if g.name!=MASK))
 return hashlib.sha256(repr(sorted(out.items())).encode()).hexdigest(),len(out)
def oldchecks():
 return {"corner":check_b064_corner(s),"south":south.check_b064_south_middle(s,data),"garden":garden.check_b064_east_low_trees(s,data),"roof":roof.check_east_pair_hip_roofs(s,data),"b059east":check_b059_east(s,data),"b059west":check_b059_west(s,data),"b059north":check_b059_north(s)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
 if roof.COL not in bpy.data.collections:roof.apply_east_pair_hip_roofs(s,s.collection,data)
 if south.GROUP not in bpy.data.collections:south.apply_b064_south_middle(s,s.collection,data)
 sig=signature();old=oldchecks();new=apply(s,data);assert signature()==sig and oldchecks()==old
 s["b064_east_lower_signature"]=sig[0];s["b064_east_lower_count"]=sig[1];s["b064_east_lower_old"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
 sig=signature();old=oldchecks();new=check(s,data)
 assert sig==(s["b064_east_lower_signature"],s["b064_east_lower_count"])
 assert json.dumps(old,ensure_ascii=False,sort_keys=True)==s["b064_east_lower_old"]
print("B064_EAST_LOWER_RESULT",json.dumps({"mode":args[0],"new":new,"old":old,"signature":sig},ensure_ascii=False,sort_keys=True),flush=True)
