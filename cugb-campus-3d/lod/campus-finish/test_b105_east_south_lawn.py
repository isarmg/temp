"""Actual scene apply/save and independent cold check for B105 southern verge."""
from pathlib import Path
import hashlib,json,gzip,sys,bpy
from array import array
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from b105_east_south_lawn import apply,check,P
from check_teaching import check_north_plaque
import refine_teach14_roof_projections as roof
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B105"for o in s.objects));bpy.context.window.scene=s
bpy.context.view_layer.update()
def sig():
    ret={}
    for o in s.objects:
        if o.type!="MESH"or o.name.startswith(P):continue
        h=hashlib.sha256()
        for seq,prop,t,n in ((o.data.vertices,"co","f",3),(o.data.loops,"vertex_index","i",1),(o.data.polygons,"loop_total","i",1),(o.data.polygons,"material_index","i",1)):
            x=array(t,[0])*(len(seq)*n);seq.foreach_get(prop,x);h.update(x)
        ret[o.name]=(h.hexdigest(),tuple(round(x,8)for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers))
    return hashlib.sha256(repr(sorted(ret.items())).encode()).hexdigest(),len(ret)
def old():
    dg=bpy.context.evaluated_depsgraph_get()
    root=next(o for o in s.objects if o.get("档案编号")=="B105");assert not root.evaluated_get(dg).data.vertices
    def cast(a,b):
        d=Vector(b)-Vector(a);return s.ray_cast(dg,Vector(a),d.normalized(),distance=d.length)
    a,b=(205.1,207.02,1.65),(181.63,207.14,1.65)
    assert not cast(a,b)[0]and not cast(b,a)[0]
    h,_,_,_,o,_=cast((205.1,209.98,1.65),(181.63,210.17,1.65));assert h and o.get("立面归属")=="B105"
    ret={"original_passage_rays":3,"original_north_plaque":check_north_plaque(s,data)}
    if bpy.data.collections.get(roof.COL):ret["west_roof"]=roof.check(s)
    return ret
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    a=sig();print("SIG",a,flush=True);b=old();print("OLD",b,flush=True);c=apply(s,data);assert sig()==a and old()==b
    s["b105_east_lawn_sig"]=a[0];s["b105_east_lawn_count"]=a[1];s["b105_east_lawn_old"]=json.dumps(b,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    a=sig();b=old();c=check(s,data)
    assert a==(s["b105_east_lawn_sig"],s["b105_east_lawn_count"]) and json.dumps(b,ensure_ascii=False,sort_keys=True)==s["b105_east_lawn_old"]
print("B105 EAST SOUTH LAWN",json.dumps({"mode":args[0],"new":c,"old":b,"unchanged":a},ensure_ascii=False,sort_keys=True),flush=True)
