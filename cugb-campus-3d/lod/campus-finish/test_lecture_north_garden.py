"""Real local Blender fixture or whole exterior: add/save, then cold verify.
Use the official integrated release or a selected actual-object fixture.
blender -b <official or fixture> -t 1 --python-exit-code 1 --python test_lecture_north_garden.py -- apply <output.blend>
blender -b <output.blend> -t 1 --python-exit-code 1 --python test_lecture_north_garden.py -- check
"""
from pathlib import Path
import hashlib,json,gzip,struct,sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent))
from lecture_north_garden import apply,check,COL
from check_lecture_hall import check_lecture_hall
from check_lecture_north import check_lecture_north
import refine_lecture_east_return
import refine_lecture_roof_pairs
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
scene=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B020" for o in s.objects))
bpy.context.window.scene=scene
bpy.context.view_layer.update()
def signature():
    sig={}
    for o in scene.objects:
        if o.name.startswith("阶梯教室北园") or o.type!='MESH':continue
        h=hashlib.sha256()
        for v in o.data.vertices:h.update(struct.pack("3f",*v.co))
        for p in o.data.polygons:
            h.update(struct.pack("i",p.material_index))
            for i in p.vertices:h.update(struct.pack("i",i))
        sig[o.name]=(h.hexdigest(),tuple(round(x,8) for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)
    return hashlib.sha256(repr(sorted(sig.items())).encode()).hexdigest(),len(sig)
def oldchecks():
    return {"B020_main":check_lecture_hall(scene,data),
        "B020_north":check_lecture_north(scene,data),
        "B020_east_return":refine_lecture_east_return.check(scene),
        "B020_roof":refine_lecture_roof_pairs.check(scene)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    sig=signature();old=oldchecks();new=apply(scene,data)
    assert signature()==sig
    assert oldchecks()==old
    scene["lecture_north_garden_preexisting_signature"]=sig[0]
    scene["lecture_north_garden_preexisting_count"]=sig[1]
    scene["lecture_north_garden_old_checks"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    sig=signature();old=oldchecks();new=check(scene,data)
    assert sig==(scene["lecture_north_garden_preexisting_signature"],scene["lecture_north_garden_preexisting_count"])
    assert json.dumps(old,ensure_ascii=False,sort_keys=True)==scene["lecture_north_garden_old_checks"]
print("LECTURE_NORTH_GARDEN_RESULT",json.dumps({"mode":args[0],"signature":sig,"new":new,"old":old},ensure_ascii=False,sort_keys=True),flush=True)
