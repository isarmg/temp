import bpy,sys,os,hashlib,gzip,json
from pathlib import Path
p=Path(__file__).resolve().parent
s=Path(os.environ["CUGB_CAMPUS_SOURCE"])
sys.path[:0]=[str(p),str(s),str(s.parent),str(s.parent.parent)]
import refine_b038_northeast_red as m
from refine_b038_northwest_belt import check_b038_northwest_belt
from refine_b038_west_corner import check_b038_west_corner
from check_b038_south import check_b038_south
from refine_b038_east import check_b038_east
from refine_b038_north_street import check_b038_north_street
from refine_b038_roof import check_b038_roof
layers=json.load(gzip.open(s.parent/"conference-east/scope-layers.json.gz","rt"))
scene=next(sc for sc in bpy.data.scenes if any(o.get('档案编号')=='B038' for o in sc.objects))
bpy.context.window.scene=scene
bpy.context.view_layer.update()
from refine_b038_height import rootof,MARK as HEIGHT_MARK,current_check
if rootof(scene).get(HEIGHT_MARK):
    result=current_check(scene,layers)
    print("B038_CURRENT_REOPEN_PASS",json.dumps(result,ensure_ascii=False),flush=True)
    if os.environ.get("CUGB_BELT_OUT"):bpy.ops.wm.save_as_mainfile(filepath=os.environ["CUGB_BELT_OUT"])
    raise SystemExit(0)
def sig(o):
    h=hashlib.sha256(str((o.name,tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_viewport)).encode())
    if o.type=='MESH':
        for v in o.data.vertices:h.update(str((tuple(v.co),[(g.group,g.weight) for g in v.groups])).encode())
        for f in o.data.polygons:h.update(str(tuple(f.vertices)).encode())
        for mm in o.modifiers:h.update(str((mm.name,mm.type,mm.show_render,mm.show_viewport)).encode())
    return h.hexdigest()
def oldchecks():
    return {"south":check_b038_south(scene,layers),"east":check_b038_east(scene,layers),
            "north":check_b038_north_street(scene,layers),"roof":check_b038_roof(scene,layers),"red":check_b038_west_corner(scene,layers),"northwestbelt":check_b038_northwest_belt(scene,layers)}
bpy.context.view_layer.update()
if not bpy.data.collections.get(m.COL):
    before={o.name:sig(o) for o in scene.objects}
    oldbefore=oldchecks();print("OLD BEFORE",oldbefore,flush=True)
    n=len(scene.objects)
    print("APPLY",m.apply_b038_northeast_red(scene,None,layers),flush=True)
    bpy.context.view_layer.update()
    assert len(scene.objects)==n+6
    assert before=={name:sig(scene.objects[name]) for name in before}
    print("UNCHANGED OBJECTS",len(before),flush=True)
    assert oldchecks()==oldbefore
print("NEW",m.check_b038_northeast_red(scene,layers),flush=True)
print("OLD AFTER",oldchecks(),flush=True)
print("PASS",len(scene.objects),len(bpy.data.scenes),flush=True)
if os.environ.get("CUGB_BELT_OUT"):bpy.ops.wm.save_as_mainfile(filepath=os.environ["CUGB_BELT_OUT"])
