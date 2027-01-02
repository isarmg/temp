"""Real local Blender fixture or whole exterior: add/save, then cold verify.
Use the official integrated release or a selected actual-object fixture.
blender -b <official or fixture> -t 1 --python-exit-code 1 --python test_b065_south_ribbon.py -- apply <output.blend>
blender -b <output.blend> -t 1 --python-exit-code 1 --python test_b065_south_ribbon.py -- check
"""
from pathlib import Path
import hashlib,json,gzip,struct,sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent))
from b065_south_ribbon import apply,check,P,MOD
from qc_history_museum_east import check_museum_east
from qc_history_museum_north import check_museum_north
from refine_b065_roof_transition import check as roofcheck
import qc_history_museum as westqa
from collections import Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
scene=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B065" for o in s.objects))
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
        sig[o.name]=(h.hexdigest(),tuple(round(x,8) for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers if m.name!=MOD),tuple(g.name for g in o.vertex_groups))
    return hashlib.sha256(repr(sorted(sig.items())).encode()).hexdigest(),len(sig)
def oldchecks():
    root=next(o for o in scene.objects if o.get("档案编号")=="B065")
    # Scoped actual original west QC: skip only full-campus counts, whose
    # fixture deliberately lacks distant archive roots and gym scenes.
    items=list(bpy.data.collections[westqa.TITLE].all_objects);types=Counter(o.type for o in items)
    assert types=={"MESH":118,"CURVE":3,"CAMERA":3}
    glyphs=sorted((o for o in items if o.type=="CURVE"),key=lambda o:o.matrix_world.translation.z,reverse=True)
    assert "".join(o["馆名原字"]for o in glyphs)=="校史館"
    dg=bpy.context.evaluated_depsgraph_get();counters=0;vis=0
    for o in glyphs:
        ev=o.evaluated_get(dg);gm=ev.to_mesh()
        plate=BVHTree.FromPolygons([v.co for v in gm.vertices],[tuple(p.vertices)for p in gm.polygons])
        for spline,(hole,_) in zip(o.data.splines,westqa.LETTERS[o["馆名原字"]]):
            if not hole:continue
            center=sum((pt.co for pt in spline.bezier_points),Vector((0,0,0)))/len(spline.bezier_points)
            assert plate.ray_cast(center+westqa.UP*.10,-westqa.UP,.20)[0] is None;counters+=1
        front=max((p for p in gm.polygons if p.normal.z>.99),key=lambda p:p.area);point=o.matrix_world@front.center;ev.to_mesh_clear()
        for k in ("museum-sign","museum"):
            cam=scene.objects["校史馆 · "+westqa.VIEW_NAMES[k]];eye=cam.matrix_world.translation
            hit,_,_,_,found,_=scene.ray_cast(dg,eye,(point-eye).normalized(),distance=(point-eye).length+.002)
            assert hit and found==o;vis+=1
    assert counters==9 and vis==6
    return {"west_glyph_visibility":vis,"west_true_holes":counters,"north":check_museum_north(scene),"east":check_museum_east(scene),"roof":roofcheck(scene)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
    sig=signature();old=oldchecks();new=apply(scene,data)
    assert signature()==sig
    assert oldchecks()==old
    scene["b065_south_ribbon_preexisting_signature"]=sig[0]
    scene["b065_south_ribbon_preexisting_count"]=sig[1]
    scene["b065_south_ribbon_old_checks"]=json.dumps(old,ensure_ascii=False,sort_keys=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
    sig=signature();old=oldchecks();new=check(scene,data)
    assert sig==(scene["b065_south_ribbon_preexisting_signature"],scene["b065_south_ribbon_preexisting_count"])
    assert json.dumps(old,ensure_ascii=False,sort_keys=True)==scene["b065_south_ribbon_old_checks"]
print("B065_SOUTH_RIBBON_RESULT",json.dumps({"mode":args[0],"signature":sig,"new":new,"old":old},ensure_ascii=False,sort_keys=True),flush=True)
