"""Real local Blender fixture or whole exterior: add/save, then cold verify.
Use the official integrated release or a selected actual-object fixture.
blender -b <official or fixture> -t 1 --python-exit-code 1 --python test_b023_se_east_slot_recess.py -- apply <output.blend>
blender -b <output.blend> -t 1 --python-exit-code 1 --python test_b023_se_east_slot_recess.py -- check
"""
from pathlib import Path
import hashlib,json,gzip,struct,sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent))
from b023_se_east_slot_recess import apply,check,P,MOD,MASK
import b023_sw_slot_recess as sw
from check_conference_north import check_conference_north
import refine_conference_atrium_grid as atrium
import refine_conference_roof_fields as roof
import refine_conference_south_roof_cover as southroof
from mathutils import Vector
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
scene=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B023" for o in s.objects))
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
        sig[o.name]=(h.hexdigest(),tuple(round(x,8) for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers if not ((m.name==MOD and o.name in ("B023 · 北楼 · 东南角石材","B023 · 东南角东立面 · 石缝")) or (m.name==MASK and o.name.startswith("B023 · 东南角东立面 · 竖向窄窗")))),tuple(g.name for g in o.vertex_groups if not (g.name==MASK and o.name.startswith("B023 · 东南角东立面 · 竖向窄窗"))))
    return hashlib.sha256(repr(sorted(sig.items())).encode()).hexdigest(),len(sig)
def oldchecks():
    bpy.context.view_layer.update()
    # The existing west high sign test is an ordinary script and checks
    # actual sign positions and three original wall support rays.
    import runpy
    runpy.run_path(str(HERE/"check_conference_west_high_sign.py"))
    return {"southwest_slots":sw.check(scene,data), "west_high_sign":"2 editable, 3 backing rays", "north":check_conference_north(scene,data), "atrium":atrium.check(scene),"roof":roof.check(scene),"southroof":southroof.check(scene)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    if bpy.data.collections.get(southroof.GROUP) is None:southroof.apply(scene)
    if bpy.data.collections.get(atrium.GROUP) is None:atrium.apply(scene)
    sig=signature();old=oldchecks();new=apply(scene,data)
    assert signature()==sig
    assert oldchecks()==old
    scene["b023_se_east_slot_recess_preexisting_signature"]=sig[0]
    scene["b023_se_east_slot_recess_preexisting_count"]=sig[1]
    scene["b023_se_east_slot_recess_old_checks"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    sig=signature();old=oldchecks();new=check(scene,data)
    assert sig==(scene["b023_se_east_slot_recess_preexisting_signature"],scene["b023_se_east_slot_recess_preexisting_count"])
    assert json.dumps(old,ensure_ascii=False,sort_keys=True)==scene["b023_se_east_slot_recess_old_checks"]
print("B023_SE_EAST_SLOT_RECESS_RESULT",json.dumps({"mode":args[0],"signature":sig,"new":new,"old":old},ensure_ascii=False,sort_keys=True),flush=True)
