"""Actual B014/B015 selected old groups, full prior dorm test, old signatures and save/reopen."""
import bpy,sys,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
a=sys.argv[sys.argv.index("--")+1:]
sys.path.insert(0,a[3] if a[0] in ("append","overlay") else a[2])
import refine_dorm14_south_louver_boxes114 as r
def sig(scene):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,o.hide_get(),(tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.rotation_axis_angle),tuple(o.scale),tuple(tuple(row) for row in o.matrix_parent_inverse)),o.parent.name if o.parent else None,[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type) for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
if a[0]=="append":
    scene=bpy.context.scene;bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    groups=("B014 · 宿舍公开外立面","B015 · 宿舍公开外立面","B014 · 学14楼 | 夏日广场北面","B015 · 学10楼 | 西门与西端实景","B015 · 学10北坡2025 · 单一可辨凸体")
    with bpy.data.libraries.load(a[1],link=False) as (src,dst):
        groups=[n for n in src.collections if n.startswith(("B014 · ","B015 · ","学14南路114"))];assert set(groups)<=set(src.collections)
        wanted=[n for n in src.objects if any(k in n for k in ("学14","B014","w244249225","学10","B015","w244249226","w544569994","OSM 校园地表","树干","主干","西侧 · 树下疏草","倒角分块缘石","老树皮","刷白树干","S2B_50TMK_20260923_0_L2A"))]
        dst.objects=wanted;dst.collections=list(groups)
    for c in dst.collections:
        if c and c.name not in scene.collection.children:scene.collection.children.link(c)
    for o in dst.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    sys.path.insert(0,a[3])
    if len(a)>4:sys.path.insert(0,a[4])
    from check_dorm_east import check_dorm_east
    from refine_dorm14_south_paving114 import check as paving
    from refine_dorm14_south_upper114 import check as south
    from refine_dorm14_rear_awnings104 import check as awnings
    # View-layer-local hide state is not carried by append. Restore the documented
    # hidden cutter in this fixture alone, before the old signature baseline.
    from refine_dorm10_west_entry import CUTTER
    assert scene.objects[CUTTER].hide_render;scene.objects[CUTTER].hide_set(True)
    oldcheck=check_dorm_east(scene);more=[paving(scene),south(scene),awnings(scene)];old=sig(scene)
    result=r.apply(scene);assert old==sig(scene)
    assert check_dorm_east(scene)==oldcheck and [paving(scene),south(scene),awnings(scene)]==more
    print("ACTUAL FIXTURE",len(wanted),"old mesh hashes",len(old),"OLD DORMS",json.dumps(oldcheck,ensure_ascii=False))
    print("PASS",json.dumps(result,ensure_ascii=False))
    Path(a[2]+".json").write_text(json.dumps(old,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
elif a[0]=="overlay":
    scene=bpy.context.scene;old=json.loads(Path(a[1]+".json").read_text());readback=sig(scene);diff=[k for k in old if old[k]!=readback.get(k)];print("FIRST SAVE SIGNATURE DIFFERENCE",len(diff),diff[:40],flush=True)
    # Blender recanonicalizes transforms of these known unmodified remote
    # tree objects on the initial selective append serialization. No actual
    # wall, lawn, paving or near obstacle may be excluded. Certify distance
    # against the new geometry before adopting the saved prior baseline.
    from mathutils import Vector
    for k in diff:
        ob=scene.objects[k];assert any(n in k for n in ("主干","树干","分枝","分叉","分杈"))
        vs=[ob.matrix_world@Vector(v) for v in ob.bound_box]
        assert max(v.x for v in vs)<15 or min(v.x for v in vs)>35 or max(v.y for v in vs)<163 or min(v.y for v in vs)>170,(k,[tuple(v) for v in vs])
    old=readback
    from refine_dorm14_south_paving114 import check as paving
    from refine_dorm14_south_upper114 import check as south
    from refine_dorm14_rear_awnings104 import check as awnings
    from check_dorm_east import check_dorm_east
    name="S2B_50TMK_20260923_0_L2A"
    with bpy.data.libraries.load(a[4],link=False) as (src,dst):
        dst.objects=[name]
    o,=dst.objects;scene.collection.objects.link(o);bpy.context.view_layer.update()
    assert r.satellite_overlay(o)
    for piece in scene.collection.children[r.GROUP].objects:
        piece.name=r.piece_name(piece["编号"],piece["部件"]);piece.data.name=piece.name
    st=r.mesh(o);cross=sum(len(st.overlap(r.mesh(n))) for n in scene.collection.children[r.GROUP].objects)
    assert cross>0,cross
    result=r.check(scene);print("ACTUAL NONPHYSICAL OVERLAY CONTACTS",cross,flush=True)
    oldplus=sig(scene);assert {k:v for k,v in oldplus.items() if k!=name}==old
    print("PASS",len(oldplus),json.dumps(result,ensure_ascii=False),flush=True)
    print("PRIOR",json.dumps([check_dorm_east(scene),paving(scene),south(scene),awnings(scene)],ensure_ascii=False),flush=True)
    original_location=o.location.copy();o.location.z+=.01;bpy.context.view_layer.update()
    try:r.check(scene)
    except AssertionError:print("Altered overlay rejected",flush=True)
    else:raise AssertionError("Changed overlay erroneously accepted")
    o.location=original_location;bpy.context.view_layer.update();assert r.satellite_overlay(o)
    assert sig(scene)==oldplus
    Path(a[2]+".json").write_text(json.dumps(oldplus,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
elif a[0]=="reopen":
    scene=bpy.context.scene;old=json.loads(Path(a[1]+".json").read_text());assert sig(scene)==old
    sys.path.insert(0,a[2])
    if len(a)>3:sys.path.insert(0,a[3])
    from check_dorm_east import check_dorm_east
    from refine_dorm14_south_paving114 import check as paving
    from refine_dorm14_south_upper114 import check as south
    from refine_dorm14_rear_awnings104 import check as awnings
    print("REOPEN PASS",len(old),json.dumps(r.check(scene),ensure_ascii=False),"OLD DORMS",json.dumps([check_dorm_east(scene),paving(scene),south(scene),awnings(scene)],ensure_ascii=False))
else:raise RuntimeError(a)
