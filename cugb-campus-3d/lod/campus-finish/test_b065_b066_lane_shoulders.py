"""Real local Blender fixture or whole exterior: add/save, then cold verify.
Use the official integrated release or a selected actual-object fixture.
blender -b <official or fixture> -t 1 --python-exit-code 1 --python test_b065_b066_lane_shoulders.py -- apply <output.blend>
blender -b <output.blend> -t 1 --python-exit-code 1 --python test_b065_b066_lane_shoulders.py -- check
"""
from pathlib import Path
import hashlib,json,gzip,struct,sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent))
from b065_b066_lane_shoulders import apply,check,NORTH,SOUTH,ROAD,GROUND
from check_b066_south_facade import check_b066_south_facade
from qc_history_museum_north import check_museum_north
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
scene=next(s for s in bpy.data.scenes if ROAD in s.objects and GROUND in s.objects)
bpy.context.window.scene=scene
bpy.context.view_layer.update()
def signature():
    sig={}
    for o in scene.objects:
        if o.name in (SOUTH,NORTH) or o.type!='MESH':continue
        h=hashlib.sha256()
        for v in o.data.vertices:h.update(struct.pack("3f",*v.co))
        for p in o.data.polygons:
            h.update(struct.pack("i",p.material_index))
            for i in p.vertices:h.update(struct.pack("i",i))
        sig[o.name]=(h.hexdigest(),tuple(round(x,8) for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)
    return hashlib.sha256(repr(sorted(sig.items())).encode()).hexdigest(),len(sig)
def oldchecks():
    return {"B066_south":check_b066_south_facade(scene),
        "B065_north":check_museum_north(scene)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    sig=signature();old=oldchecks();new=apply(scene,data)
    assert signature()==sig
    assert oldchecks()==old
    scene["b065_b066_lane_shoulders_preexisting_signature"]=sig[0]
    scene["b065_b066_lane_shoulders_preexisting_count"]=sig[1]
    scene["b065_b066_lane_shoulders_old_checks"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    sig=signature();old=oldchecks();new=check(scene,data)
    assert sig==(scene["b065_b066_lane_shoulders_preexisting_signature"],scene["b065_b066_lane_shoulders_preexisting_count"])
    assert json.dumps(old,ensure_ascii=False,sort_keys=True)==scene["b065_b066_lane_shoulders_old_checks"]
print("B065_B066_LANE_RESULT",json.dumps({"mode":args[0],"signature":sig,"new":new,"old":old},ensure_ascii=False,sort_keys=True),flush=True)
