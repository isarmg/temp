"""Real local Blender fixture or whole exterior: add/save, then cold verify.
Use the official integrated release or a selected actual-object fixture.
blender -b <official or fixture> -t 1 --python-exit-code 1 --python test_dorm17_nw_turn.py -- apply <output.blend>
blender -b <output.blend> -t 1 --python-exit-code 1 --python test_dorm17_nw_turn.py -- check
"""
from pathlib import Path
import hashlib,json,gzip,struct,sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent))
from dorm17_nw_turn import apply,check,NAME,MAIN,PAVING
import dorm17_west_path
import dorm17_west_lawn
import dorm17_north_apron
import dorm17_north_lawn
import dorm17_ne_forecourt
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
scene=next(s for s in bpy.data.scenes if MAIN in s.objects and PAVING in s.objects)
bpy.context.window.scene=scene
bpy.context.view_layer.update()
def signature():
    sig={}
    for o in scene.objects:
        if o.name==NAME or o.type!='MESH':continue
        h=hashlib.sha256()
        for v in o.data.vertices:h.update(struct.pack("3f",*v.co))
        for p in o.data.polygons:
            h.update(struct.pack("i",p.material_index))
            for i in p.vertices:h.update(struct.pack("i",i))
        sig[o.name]=(h.hexdigest(),tuple(round(x,8) for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)
    return hashlib.sha256(repr(sorted(sig.items())).encode()).hexdigest(),len(sig)
def oldchecks():
    return {"B021_north_apron":dorm17_north_apron.check(scene,data),
        "B021_north_lawn":dorm17_north_lawn.check(scene,data),
        "B021_ne_forecourt":dorm17_ne_forecourt.check_dorm17_ne_forecourt(scene,data),
        "B021_west_path":dorm17_west_path.check(scene,data),
        "B021_west_lawn":dorm17_west_lawn.check(scene)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    sig=signature();old=oldchecks();new=apply(scene,data)
    assert signature()==sig
    assert oldchecks()==old
    scene["dorm17_nw_turn_preexisting_signature"]=sig[0]
    scene["dorm17_nw_turn_preexisting_count"]=sig[1]
    scene["dorm17_nw_turn_old_checks"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    sig=signature();old=oldchecks();new=check(scene,data)
    assert sig==(scene["dorm17_nw_turn_preexisting_signature"],scene["dorm17_nw_turn_preexisting_count"])
    assert json.dumps(old,ensure_ascii=False,sort_keys=True)==scene["dorm17_nw_turn_old_checks"]
print("NW_TURN_RESULT",json.dumps({"mode":args[0],"signature":sig,"new":new,"old":old},ensure_ascii=False,sort_keys=True),flush=True)
