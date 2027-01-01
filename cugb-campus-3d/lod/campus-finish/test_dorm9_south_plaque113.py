"""Actual selected B024 modules, exact legacy geometry signature and re-open."""
import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import refine_dorm9_south_plaque113 as r
a=sys.argv[sys.argv.index("--")+1:]
def signature(scene):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,o.hide_get(),tuple(tuple(row) for row in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type) for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
if a[0]=="append":
    scene=bpy.context.scene;bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    groups=[r.OLD_GROUP,r.WEST_ROOF,"B024 · 学9楼红色四坡屋顶","B024 · 学9东短面085 · 可见上层","B024 · 学9东北084 · 可见低部"]
    with bpy.data.libraries.load(a[1],link=False) as (src,dst):
        assert set(groups)<=set(src.collections)
        wanted=[n for n in src.objects if any(k in n for k in ("学9","B024","w312370921"))]
        dst.objects=wanted;dst.collections=groups
    for c in dst.collections:
        if c and c.name not in scene.collection.children:scene.collection.children.link(c)
    for o in dst.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    sys.path.insert(0,a[3])
    from refine_dorm9_north_corner import check as c1
    from refine_dorm9_hip_roof import check as c2
    from refine_dorm9_east_upper085 import check as c3
    from refine_dorm9_ne_lower084 import check as c4
    checks=(c1,c2,c3,c4);before=[c(scene) for c in checks];old=signature(scene);result=r.apply(scene)
    assert signature(scene)==old and [c(scene) for c in checks]==before
    print("ACTUAL SOURCE FIXTURE",len(wanted),"old meshes",len(old),"prior four group tests",json.dumps(before,ensure_ascii=False))
    print("PASS",json.dumps(result,ensure_ascii=False))
    Path(a[2]+".json").write_text(json.dumps(old,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
elif a[0]=="reopen":
    scene=bpy.context.scene;old=json.loads(Path(a[1]+".json").read_text());assert signature(scene)==old
    sys.path.insert(0,a[2]);from refine_dorm9_north_corner import check as c1;from refine_dorm9_hip_roof import check as c2;from refine_dorm9_east_upper085 import check as c3;from refine_dorm9_ne_lower084 import check as c4
    print("REOPEN PASS",len(old),json.dumps(r.check(scene),ensure_ascii=False),"PRIOR",json.dumps([c(scene) for c in (c1,c2,c3,c4)],ensure_ascii=False))
else:raise RuntimeError(a)
