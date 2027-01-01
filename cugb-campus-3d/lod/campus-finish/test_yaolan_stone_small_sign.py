"""Select exact actual fifth-model stone/ground/paths/tree family; preserve and reopen."""
import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import refine_yaolan_stone_small_sign as r
a=sys.argv[sys.argv.index("--")+1:]
def signature(scene):
    out={}
    for o in scene.objects:
        if o.get(r.TAG) or o.type not in ("MESH","FONT"):continue
        q=(o.name,o.type,o.hide_render,o.hide_viewport,tuple(tuple(row)for row in o.matrix_world),o.parent.name if o.parent else None,[(p.name,p.type)for p in o.modifiers])
        if o.type=="MESH":q+=(tuple(tuple(v.co)for v in o.data.vertices),tuple(tuple(p.vertices)for p in o.data.polygons),tuple(m.name if m else "" for m in o.data.materials))
        else:q+=(o.data.body,o.data.font.name)
        out[o.name]=hashlib.sha256(repr(q).encode()).hexdigest()
    return out
def legacy(scene,path):
    sys.path.insert(0,path)
    from refine_yaolan_stone import check_yaolan_stone
    from refine_yaolan_stone_pavers import check
    # Collision-neighbor counts may rise if a valid disjoint new mesh enters old AABB.
    reports=[check_yaolan_stone(scene),check(scene)]
    for p in reports:
        for k in list(p):
            if "compared" in k:p.pop(k)
    return reports
if a[0]=="fixture":
    scene=bpy.context.scene;before=legacy(scene,a[2]);old=signature(scene);result=r.apply(scene)
    assert signature(scene)==old and legacy(scene,a[2])==before
    print("ACTUAL RETAINED FIXTURE old mesh/font signatures",len(old),"PRIOR",json.dumps(before,ensure_ascii=False))
    print("PASS",json.dumps(result,ensure_ascii=False));Path(a[1]+".json").write_text(json.dumps(old,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=a[1],compress=True)
elif a[0]=="append":
    scene=bpy.context.scene;bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    groups=["摇篮路口 · 摇篮石","摇篮石前 · 草缝汀步"]
    with bpy.data.libraries.load(a[1],link=False) as (src,dst):
        assert set(groups)<=set(src.collections)
        wanted=[n for n in src.objects if any(k in n for k in ("摇篮石","西侧 · 树下疏草","西侧 · 倒角分块缘石","西侧 · 林下步道","西侧 · 日常步道","摇篮路口 · 连续实景路幅","摇篮路口 · 过街落坡","摇篮路口 · 接驳平坡","摇篮路树池","摇篮路高杨","中北路 · 西侧","学9楼 · w312370921","OSM 校园地表","树干","主干","行道树 · 自然主叉","行道树 · 老树皮","刷白树干"))]
        dst.objects=wanted;dst.collections=groups
    for c in dst.collections:
        if c and c.name not in scene.collection.children:scene.collection.children.link(c)
    for o in dst.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    # Retain appended true old named geometry, including all trunk aggregates;
    # only use the actual scene support for the proposed marker.
    before=legacy(scene,a[3]);old=signature(scene);result=r.apply(scene)
    assert signature(scene)==old and legacy(scene,a[3])==before
    print("ACTUAL SOURCE FIXTURE",len(wanted),"old mesh/font signatures",len(old),"PRIOR",json.dumps(before,ensure_ascii=False))
    print("PASS",json.dumps(result,ensure_ascii=False))
    Path(a[2]+".json").write_text(json.dumps(old,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
elif a[0]=="reopen":
    scene=bpy.context.scene;old=json.loads(Path(a[1]+".json").read_text());assert signature(scene)==old
    print("REOPEN PASS",len(old),json.dumps(r.check(scene),ensure_ascii=False),"PRIOR",json.dumps(legacy(scene,a[2]),ensure_ascii=False))
else:raise RuntimeError(a)
