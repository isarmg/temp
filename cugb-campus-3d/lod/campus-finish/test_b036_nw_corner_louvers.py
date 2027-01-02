"""Actual source subset or whole-model apply, save, independent cold check."""
from pathlib import Path
import hashlib,json,gzip,struct,sys,bpy
from array import array
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from b036_nw_corner_louvers import apply,check,P
from check_dining_b036 import check as old_check,check_north_west_ribs
from refine_b036_glass_core2026 import check as core_check
from refine_b036_roof_cover import check as roof_check
from refine_dining_south_highface import check as south_check
from refine_dining_southeast_lamps import check as lamps_check
from refine_dining_west_bollards import check as balls_check
from check_dining_north_access import verify_dining_north_access as road_check
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B036" for o in s.objects));bpy.context.window.scene=s
bpy.context.view_layer.update()
def sig():
    rows={}
    for o in s.objects:
        if o.type!="MESH"or o.name.startswith(P):continue
        h=hashlib.sha256()
        for seq,prop,t,n in ((o.data.vertices,"co","f",3),(o.data.loops,"vertex_index","i",1),(o.data.polygons,"loop_total","i",1),(o.data.polygons,"material_index","i",1)):
            values=array(t,[0])*(len(seq)*n);seq.foreach_get(prop,values);h.update(values)
        rows[o.name]=(h.hexdigest(),tuple(round(x,8) for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers))
    return hashlib.sha256(repr(sorted(rows.items())).encode()).hexdigest(),len(rows)
def old():
    out={}
    for name,fn in (("arc",old_check),("core",core_check),("roof",roof_check),("ribs",lambda s:check_north_west_ribs(s,data)),("southsign",south_check),("lamps",lamps_check),("balls",balls_check),("road",road_check)):
        out[name]=fn(s);print("OLD",name,out[name],flush=True)
    return out
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    a=sig();print("SIG",a,flush=True);b=old();c=apply(s,data);assert sig()==a and old()==b
    s["b036_corner_sign"]=a[0];s["b036_corner_count"]=a[1];s["b036_corner_old"]=json.dumps(b,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    a=sig();b=old();c=check(s,data)
    assert a==(s["b036_corner_sign"],s["b036_corner_count"]) and json.dumps(b,ensure_ascii=False,sort_keys=True)==s["b036_corner_old"]
print("B036 NW CORNER",json.dumps({"mode":args[0],"new":c,"old":b,"unchanged":a},ensure_ascii=False,sort_keys=True),flush=True)
