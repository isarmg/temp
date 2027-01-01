"""Actual B015 mesh-family append, prior-roof verify, signature save/reopen."""
import bpy,sys,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import refine_dorm10_north_roof_block2025 as r
a=sys.argv[sys.argv.index("--")+1:]
def sig(scene):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(row) for row in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type) for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
if a[0]=="append":
    scene=bpy.context.scene;bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    with bpy.data.libraries.load(a[1],link=False) as (src,dst):
        wanted=[n for n in src.objects if ('学10' in n or 'B015' in n or 'w244249226' in n)]
        dst.objects=wanted
    for o in dst.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    # Append all children of B015 by parent relationship if object names are generic.
    # Original native source also includes the roof group itself, re-link for old check.
    oldgroup=bpy.data.collections.new("B015 · 学10楼三段四坡屋顶");scene.collection.children.link(oldgroup);oldgroup.objects.link(scene.objects[r.ROOF])
    sys.path.insert(0,a[3]);import refine_dorm10_hip_roofs as oldroof
    before=oldroof.check(scene)
    old=sig(scene);result=r.apply(scene);assert old==sig(scene)
    assert oldroof.check(scene)==before
    print("ACTUAL FIXTURE",len(wanted),"old mesh hashes",len(old),"OLD ROOF",json.dumps(before,ensure_ascii=False))
    print("PASS",json.dumps(result,ensure_ascii=False))
    Path(a[2]+".json").write_text(json.dumps(old,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
elif a[0]=="reopen":
    scene=bpy.context.scene;old=json.loads(Path(a[1]+".json").read_text());assert sig(scene)==old
    sys.path.insert(0,a[2]);import refine_dorm10_hip_roofs as oldroof
    print("REOPEN PASS",len(old),json.dumps(r.check(scene),ensure_ascii=False),"OLD ROOF",json.dumps(oldroof.check(scene),ensure_ascii=False))
else:raise RuntimeError(a)
