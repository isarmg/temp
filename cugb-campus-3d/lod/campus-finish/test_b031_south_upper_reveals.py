"""Actual official15-derived local fixture, prior releases installed then saved/cold-open check."""
from pathlib import Path
import hashlib,json,gzip,sys,bpy
from array import array
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from b031_south_upper_reveals import apply,check,P,MOD,MASK,BODY,authenticated_modifiers
from check_health_center import check_health_center
from check_health_north import check_health_north
import refine_b031_hip_roof as roof
import refine_b031_south_canopy as canopy
data=json.loads(gzip.decompress((HERE.parent.parent/"model/campus-layers.json.gz").read_bytes()))
scoped=json.loads(gzip.decompress((HERE.parent/"conference-east/scope-layers.json.gz").read_bytes()))
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B031" for o in s.objects));bpy.context.window.scene=s
bpy.context.view_layer.update()
def sig():
    ret={}
    for o in s.objects:
        if o.type!="MESH"or o.name.startswith(P):continue
        h=hashlib.sha256()
        for seq,prop,t,n in ((o.data.vertices,"co","f",3),(o.data.loops,"vertex_index","i",1),(o.data.polygons,"loop_total","i",1),(o.data.polygons,"material_index","i",1)):
            values=array(t,[0])*(len(seq)*n);seq.foreach_get(prop,values);h.update(values)
        ret[o.name]=(h.hexdigest(),tuple(round(x,8)for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers if m.name not in(MOD,MASK)),tuple(g.name for g in o.vertex_groups if g.name!=MASK))
    return hashlib.sha256(repr(sorted(ret.items())).encode()).hexdigest(),len(ret)
def old():
    return {"south_before":check_health_center(s,scoped,data),"north":check_health_north(s,data),"roof":roof.check(s),"canopy":canopy.check(s)}
def negative():
    o=s.objects[BODY];m=o.modifiers[MOD];m.show_render=False
    try:
        try:authenticated_modifiers(s)
        except AssertionError:pass
        else:raise AssertionError("disabled exact new boolean accepted")
    finally:m.show_render=True
    extra=o.modifiers.new("qa temporary unrelated modifier","TRIANGULATE")
    try:
        try:canopy.check(s)
        except AssertionError as e:assert str(e)==BODY,e
        else:raise AssertionError("unrelated modifier signature accepted")
    finally:o.modifiers.remove(extra)
    bpy.context.view_layer.update()
    assert len(authenticated_modifiers(s))==6
    return 2
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    if not bpy.data.collections.get(roof.COL):roof.apply(s)
    if not bpy.data.collections.get(canopy.COL):canopy.apply(s)
    a=sig();b=old();print("OLD",b,flush=True);c=apply(s,data);assert sig()==a and old()==b
    s["b031_south_reveals_sign"]=a[0];s["b031_south_reveals_count"]=a[1];s["b031_south_reveals_old"]=json.dumps(b,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    a=sig();b=old();c=check(s,data)
    assert a==(s["b031_south_reveals_sign"],s["b031_south_reveals_count"])and json.dumps(b,ensure_ascii=False,sort_keys=True)==s["b031_south_reveals_old"]
print("B031 SOUTH REAL WINDOW",json.dumps({"mode":args[0],"new":c,"old":b,"unchanged":a,"negative_cases":negative()},ensure_ascii=False,sort_keys=True),flush=True)
