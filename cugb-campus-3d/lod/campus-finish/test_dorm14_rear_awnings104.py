"""Actual B014/B015 selected old groups, full prior dorm test, old signatures and save/reopen."""
import bpy,sys,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import refine_dorm14_rear_awnings104 as r
a=sys.argv[sys.argv.index("--")+1:]
def sig(scene):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,o.hide_get(),tuple(tuple(row) for row in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type) for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
if a[0]=="append":
    scene=bpy.context.scene;bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    groups=("B014 · 宿舍公开外立面","B015 · 宿舍公开外立面","B014 · 学14楼 | 夏日广场北面","B015 · 学10楼 | 西门与西端实景","B015 · 学10北坡2025 · 单一可辨凸体")
    with bpy.data.libraries.load(a[1],link=False) as (src,dst):
        assert set(groups)<=set(src.collections)
        wanted=[n for n in src.objects if any(k in n for k in ("学14","B014","w244249225","学10","B015","w244249226"))]
        dst.objects=wanted;dst.collections=list(groups)
    for c in dst.collections:
        if c and c.name not in scene.collection.children:scene.collection.children.link(c)
    for o in dst.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    sys.path.insert(0,a[3])
    if len(a)>4:sys.path.insert(0,a[4])
    from check_dorm_east import check_dorm_east
    # View-layer-local hide state is not carried by append. Restore the documented
    # hidden cutter in this fixture alone, before the old signature baseline.
    from refine_dorm10_west_entry import CUTTER
    assert scene.objects[CUTTER].hide_render;scene.objects[CUTTER].hide_set(True)
    oldcheck=check_dorm_east(scene);old=sig(scene)
    result=r.apply(scene);assert old==sig(scene)
    assert check_dorm_east(scene)==oldcheck
    print("ACTUAL FIXTURE",len(wanted),"old mesh hashes",len(old),"OLD DORMS",json.dumps(oldcheck,ensure_ascii=False))
    print("PASS",json.dumps(result,ensure_ascii=False))
    Path(a[2]+".json").write_text(json.dumps(old,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
elif a[0]=="reopen":
    scene=bpy.context.scene;old=json.loads(Path(a[1]+".json").read_text());assert sig(scene)==old
    sys.path.insert(0,a[2])
    if len(a)>3:sys.path.insert(0,a[3])
    from check_dorm_east import check_dorm_east
    print("REOPEN PASS",len(old),json.dumps(r.check(scene),ensure_ascii=False),"OLD DORMS",json.dumps(check_dorm_east(scene),ensure_ascii=False))
else:raise RuntimeError(a)
