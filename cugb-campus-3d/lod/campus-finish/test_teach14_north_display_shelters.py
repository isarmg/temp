"""Real local Blender fixture or whole exterior: add/save, then cold verify.
Use the official integrated release or a selected actual-object fixture.
blender -b <official or fixture> -t 1 --python-exit-code 1 --python test_teach14_north_display_shelters.py -- apply <output.blend>
blender -b <output.blend> -t 1 --python-exit-code 1 --python test_teach14_north_display_shelters.py -- check
"""
from pathlib import Path
import hashlib,json,gzip,struct,sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent))
from teach14_north_display_shelters import apply,check,P
import teach14_north_stair_recess as stair
from refine_xue19_south_road import verify_xue19_south
from check_teaching import check_north_plaque
import refine_teach14_roof_projections
from mathutils import Vector
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
scene=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B105" for o in s.objects))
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
        sig[o.name]=(h.hexdigest(),tuple(round(x,8) for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers ),tuple(g.name for g in o.vertex_groups ))
    return hashlib.sha256(repr(sorted(sig.items())).encode()).hexdigest(),len(sig)
def oldchecks():
    dg=bpy.context.evaluated_depsgraph_get()
    root=next(o for o in scene.objects if o.get("档案编号")=="B105")
    assert not root.evaluated_get(dg).data.vertices
    def cast(a,b):
        delta=Vector(b)-Vector(a);return scene.ray_cast(dg,Vector(a),delta.normalized(),distance=delta.length)
    a,b=(205.1,207.02,1.65),(181.63,207.14,1.65)
    assert not cast(a,b)[0] and not cast(b,a)[0]
    h,_,_,_,o,_=cast((205.1,209.98,1.65),(181.63,210.17,1.65))
    assert h and o.get("立面归属")=="B105"
    return {"original_passage":"open two ways; solid adjacent wall","north_plaque":check_north_plaque(scene,data),
        "roof_projections":refine_teach14_roof_projections.check(scene),"north_stair":stair.check(scene,data),"old_road":verify_xue19_south(scene)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    if bpy.data.collections.get(stair.COL) is None:stair.apply(scene,data)
    sig=signature();old=oldchecks();new=apply(scene,data)
    assert signature()==sig
    assert oldchecks()==old
    scene["teach14_north_display_shelters_preexisting_signature"]=sig[0]
    scene["teach14_north_display_shelters_preexisting_count"]=sig[1]
    scene["teach14_north_display_shelters_old_checks"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    sig=signature();old=oldchecks();new=check(scene,data)
    assert sig==(scene["teach14_north_display_shelters_preexisting_signature"],scene["teach14_north_display_shelters_preexisting_count"])
    assert json.dumps(old,ensure_ascii=False,sort_keys=True)==scene["teach14_north_display_shelters_old_checks"]
print("TEACH14_NORTH_DISPLAY_RESULT",json.dumps({"mode":args[0],"signature":sig,"new":new,"old":old},ensure_ascii=False,sort_keys=True),flush=True)
