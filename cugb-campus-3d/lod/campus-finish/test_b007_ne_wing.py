import bpy,sys,os,hashlib,gzip,json
from pathlib import Path
p=Path(__file__).resolve().parent
s=Path(os.environ["CUGB_CAMPUS_SOURCE"])
sys.path[:0]=[str(p),str(p.parent.parent.parent/"fifth"/"candidate"),str(p.parent.parent.parent/"sixth"/"candidate"),str(s),str(s.parent),str(s.parent.parent)]
import refine_b007_ne_wing as m
from refine_b007_nw_wing import check_b007_nw_wing
from refine_b007_north_top import check_b007_north_top
from check_teaching_1 import check as check_teaching_1
from check_teaching_corners import check_teaching_corners
from check_teach1_west import check_teach1_west
from refine_b007_north_recess import check_b007_north_recess,MOD
layers=json.load(gzip.open(s.parent/"conference-east/scope-layers.json.gz","rt"))
scene=next(sc for sc in bpy.data.scenes if any(o.get('档案编号')=='B007' for o in sc.objects))
def sig(o):
    h=hashlib.sha256(str((o.name,tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_viewport,o.hide_get())).encode())
    if o.type=='MESH':
        for v in o.data.vertices:h.update(str((tuple(v.co),[(g.group,g.weight) for g in v.groups])).encode())
        for f in o.data.polygons:h.update(str(tuple(f.vertices)).encode())
        for mm in o.modifiers:h.update(str((mm.name,mm.type,mm.show_render,mm.show_viewport)).encode())
    return h.hexdigest()
def oldchecks():
    return {"south":check_teaching_1(scene),"east":check_teaching_corners(scene,layers),
            "west":check_teach1_west(scene,layers),"recess":check_b007_north_recess(scene,layers),"north_top":check_b007_north_top(scene,layers),"northwest":check_b007_nw_wing(scene,layers)}
root,=[o for o in scene.objects if o.get("档案编号")=="B007"]
# Blender's selective append can't preserve per-ViewLayer object's hide state.
# It remains a hidden render-only cutter in the actual source file.
root.modifiers[MOD].object.hide_set(True)
bpy.context.view_layer.update()
if not bpy.data.collections.get(m.COL):
    before={o.name:sig(o) for o in scene.objects}
    oldbefore=oldchecks();print("OLD BEFORE",oldbefore,flush=True)
    n=len(scene.objects)
    print("APPLY",m.apply_b007_ne_wing(scene,None,layers),flush=True)
    bpy.context.view_layer.update()
    assert len(scene.objects)==n+11
    assert before=={name:sig(scene.objects[name]) for name in before}
    print("UNCHANGED OBJECTS",len(before),flush=True)
    assert oldchecks()==oldbefore
print("NEW",m.check_b007_ne_wing(scene,layers),flush=True)
print("OLD AFTER",oldchecks(),flush=True)
print("PASS",len(scene.objects),len(bpy.data.scenes),flush=True)
if os.environ.get("CUGB_WING_OUT"):bpy.ops.wm.save_as_mainfile(filepath=os.environ["CUGB_WING_OUT"])
