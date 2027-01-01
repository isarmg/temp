"""Standalone actual integrated Blender before/after save-reopen QA.

blender -b BASE.blend -t 1 --python check_b038_roof.py -- SOURCE_ROOT OUTPUT.blend
blender -b OUTPUT.blend -t 1 --python check_b038_roof.py -- SOURCE_ROOT
"""
import bpy,sys,json,gzip,hashlib
from array import array
from pathlib import Path
HERE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
assert len(args) in (1,2)
root_dir=Path(args[0])
sys.path[:0]=[str(HERE),str(root_dir/"cugb-campus-3d/lod/campus-finish")]
from refine_b038_roof import COL,MARK,apply_b038_roof,check_b038_roof
from check_b038_south import check_b038_south
from refine_b038_east import check_b038_east
from refine_b038_north_street import check_b038_north_street
with gzip.open(root_dir/"cugb-campus-3d/lod/conference-east/scope-layers.json.gz","rt",encoding="utf-8") as f:
    layers=json.load(f)
scene,=[s for s in bpy.data.scenes if any(o.get("档案编号")=="B038" for o in s.objects)]
bpy.context.window.scene=scene
bpy.context.view_layer.update()
from refine_b038_height import rootof,MARK as HEIGHT_MARK,current_check
if rootof(scene).get(HEIGHT_MARK):
    assert len(args)==1,"B038 roof was already built; use the single-argument reopen QA for the current model"
    result=current_check(scene,layers)
    print("B038_CURRENT_REOPEN_PASS",json.dumps(result,ensure_ascii=False,sort_keys=True),flush=True)
    raise SystemExit(0)
def fingerprint(o):
    h=hashlib.sha256(repr((o.name,o.type,o.hide_render,o.hide_viewport,
                         tuple(tuple(row) for row in o.matrix_world),
                         o.parent.name if o.parent else None,
                         tuple(sorted(c.name for c in o.users_collection)),
                         tuple((m.name,m.type) for m in o.modifiers))).encode())
    if o.type=="MESH":
        for coll,key,kind,dim in ((o.data.vertices,"co","f",3),(o.data.loops,"vertex_index","i",1),
                                  (o.data.polygons,"loop_start","i",1),(o.data.polygons,"loop_total","i",1),
                                  (o.data.polygons,"material_index","i",1)):
            buf=array(kind,[0])*(len(coll)*dim)
            coll.foreach_get(key,buf);h.update(buf.tobytes())
        h.update(repr(tuple(m.name if m else None for m in o.data.materials)).encode())
    return h.hexdigest()
def old_test():
    return [check_b038_south(scene,layers),check_b038_east(scene,layers),check_b038_north_street(scene,layers)]
if len(args)==2:
    print("B038_FINGERPRINT_BEGIN",len(scene.objects),flush=True)
    before={o.name:fingerprint(o) for o in scene.objects}
    print("B038_FINGERPRINT_DONE",len(before),flush=True)
    other={s.name:tuple(sorted(o.name for o in s.objects)) for s in bpy.data.scenes if s!=scene}
    old=old_test()
    print("B038_OLD_TEST_DONE",flush=True)
    assert COL not in bpy.data.collections
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    result=apply_b038_roof(scene,parent,layers)
    print("B038_APPLY_DONE",result,flush=True)
    check=check_b038_roof(scene,layers)
    print("B038_ROOF_TEST_DONE",check,flush=True)
    assert {o.name:fingerprint(o) for o in scene.objects if not o.get(MARK)}==before
    assert {s.name:tuple(sorted(o.name for o in s.objects)) for s in bpy.data.scenes if s!=scene}==other
    assert old==old_test()
    assert len(scene.objects)==len(before)+result["meshes"]
    bpy.ops.wm.save_as_mainfile(filepath=args[1])
    print("B038_ACTUAL_TEST_PASS",json.dumps({"created":result,"surface":check,"original_objects_byte_fingerprint_equal":len(before),"other_scenes_unchanged":len(other),"old_wall_tests":old},ensure_ascii=False,sort_keys=True),flush=True)
else:
    print("B038_REOPEN_PASS",json.dumps({"surface":check_b038_roof(scene,layers),"wall_tests":old_test()},ensure_ascii=False,sort_keys=True),flush=True)
