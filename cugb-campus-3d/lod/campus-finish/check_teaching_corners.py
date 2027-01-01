"""Check the two new photographed sides, independently of existing grading."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teaching_corners import SCOPE,corners

def check_teaching_corners(scene,layers):
    group=bpy.data.collections[SCOPE]
    a,e,n=corners(layers)
    sub={c.name[:4]:c for c in group.children}
    assert set(sub)=={"B007","B008"}
    owner={}
    for code,parts in sub.items():
        owner[code],=[o for o in scene.objects if o.get("档案编号")==code]
        assert all(o.parent==owner[code] and o.name in scene.objects
                   and not o.hide_render and not o.hide_viewport and o.library is None
                   and o.animation_data is None and o.type in {"MESH","FONT"} for o in parts.all_objects)
        assert all(len(o.data.vertices)>0 and len(o.data.polygons)>0
                   for o in parts.all_objects if o.type=="MESH")
    assert not any(o.type=="FONT" or "门" in o.name for o in sub["B007"].all_objects)
    east7={o.name:o for o in sub["B007"].objects}
    assert any("菱格" in name for name in east7) and any("直格" in name for name in east7)
    assert any("外机分组" in name for name in east7)

    dg=bpy.context.evaluated_depsgraph_get()
    for f in (0,1,3):
        x=.63+(a.w-1.26)*(f+.5)/6
        start=a.p(x+.31,1.25,5.08)
        ok,_,_,_,obj,_=scene.ray_cast(dg,start,-a.n,distance=1.17)
        assert ok and obj.name.startswith("东面楼上 · 窗面玻璃"),(f,obj.name if obj else '')
    for u in (5.89,9.69,13.34):
        ok,_,_,_,obj,_=scene.ray_cast(dg,e.p(u,1.11,5.75),-e.n,distance=1.0)
        assert ok and obj.name.startswith("教3东翼 · 深青框窗 · 玻璃"),(u,obj.name if obj else "")
    mouth=e.w-3.75; doorface=e; stair_depth=1.0
    if bpy.data.collections.get("B008 · 西翼内东门实景定位修正 2027"):
        from refine_teach3_side_entry_relocate_2027 import face,DEPTH
        doorface,mouth=face(layers);stair_depth=DEPTH
    for i in (1,2):
        u=mouth+(i-1.5)*.795
        ok,_,_,_,obj,_=scene.ray_cast(dg,doorface.p(u,3.8,2.00),-doorface.n,distance=3.58)
        assert ok and obj.name.startswith(f"教3东门 · 玻璃门扇 {i}"),(i,obj.name if obj else '')
    stair=next(o for o in sub["B008"].objects if o.name.startswith("教3东门 · 独立石踏面"))
    tree=BVHTree.FromPolygons([stair.matrix_world@v.co for v in stair.data.vertices],
                               [list(p.vertices) for p in stair.data.polygons])
    for i,d in enumerate((2.95,2.52,2.12,1.73),1):
        hit,*_=tree.ray_cast(doorface.p(mouth,d*stair_depth,1.8),Vector((0,0,-1)))
        assert hit is not None and abs(hit.z-(.031+.215*i))<.004
    signs=[o for o in sub["B008"].all_objects if o.type=="FONT"]
    assert sorted(o.data.body for o in signs)==["3","教3楼"]
    font=bpy.data.objects["楼牌 · 中文（编辑文字）"].data.font
    assert all(o.data.font==font and font.packed_file and o.matrix_world.to_3x3().determinant()>0 for o in signs)
    for ob in signs:
        text_faces=ob.evaluated_get(dg).to_mesh()
        assert len(text_faces.polygons)>10
        ob.evaluated_get(dg).to_mesh_clear()
    return {"B007_east_meshes":len(sub["B007"].objects),"B007_window_rays":3,
            "B008_east_meshes":sum(o.type=="MESH" for o in sub["B008"].all_objects),
            "B008_window_rays":3,"B008_stair_risers":4,"B008_door_rays":2,"B008_editable_glyph_runs":len(signs)}

if __name__=="__main__":
    import gzip,json
    args=sys.argv[sys.argv.index("--")+1:]
    p=Path(args[args.index("--layers")+1] if "--layers" in args else args[0]).resolve()
    root=p.parents[2];sys.path[:0]=[str(root),str(root/"lod"),str(root/"lod/campus-finish")]
    with gzip.open(p,"rt") as f: layers=json.load(f)
    print("TEACHING_CORNERS_QA",json.dumps(check_teaching_corners(bpy.context.scene,layers),ensure_ascii=False))
