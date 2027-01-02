"""Real local Blender fixture or whole exterior: add/save, then cold verify.
Use the official integrated release or a selected actual-object fixture.
blender -b <official or fixture> -t 1 --python-exit-code 1 --python test_teach12_north_reveals.py -- apply <output.blend>
blender -b <output.blend> -t 1 --python-exit-code 1 --python test_teach12_north_reveals.py -- check
"""
from pathlib import Path
import hashlib,json,gzip,struct,sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent))
from teach12_east_reveals import apply,check,P,MOD,MASK
from teach12_north_reveals import check as north_check
from check_teach12_sign import check_teach12_sign
import refine_teach12_roof_fields
from mathutils import Vector
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
scene=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B019" for o in s.objects))
bpy.context.window.scene=scene
bpy.context.view_layer.update()
def signature():
    sig={}
    for o in scene.objects:
        if o.name.startswith(P) or o.type!='MESH':continue
        h=hashlib.sha256()
        for v in o.data.vertices:h.update(struct.pack("3f",*v.co))
        for p in o.data.polygons:
            h.update(struct.pack("i",p.material_index))
            for i in p.vertices:h.update(struct.pack("i",i))
        sig[o.name]=(h.hexdigest(),tuple(round(x,8) for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers if m.name not in (MOD,MASK)),tuple(g.name for g in o.vertex_groups if g.name!=MASK))
    return hashlib.sha256(repr(sorted(sig.items())).encode()).hexdigest(),len(sig)
def oldchecks():
    dg=bpy.context.evaluated_depsgraph_get()
    root=next(o for o in scene.objects if o.get("档案编号")=="B019")
    assert not root.evaluated_get(dg).data.vertices
    return {"north_window":north_check(scene,data),"north_sign":check_teach12_sign(scene,data),"roof_fields":refine_teach12_roof_fields.check(scene)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    sig=signature();old=oldchecks();new=apply(scene,data)
    assert signature()==sig
    assert oldchecks()==old
    scene["teach12_east_reveals_preexisting_signature"]=sig[0]
    scene["teach12_east_reveals_preexisting_count"]=sig[1]
    scene["teach12_east_reveals_old_checks"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    sig=signature();old=oldchecks();new=check(scene,data)
    assert sig==(scene["teach12_east_reveals_preexisting_signature"],scene["teach12_east_reveals_preexisting_count"])
    assert json.dumps(old,ensure_ascii=False,sort_keys=True)==scene["teach12_east_reveals_old_checks"]
print("TEACH12_EAST_REVEALS_RESULT",json.dumps({"mode":args[0],"signature":sig,"new":new,"old":old},ensure_ascii=False,sort_keys=True),flush=True)
