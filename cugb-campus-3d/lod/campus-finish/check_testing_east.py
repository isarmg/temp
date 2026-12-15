"""Readback check for the B025 lower east slice; no imagined signs allowed."""
import gzip,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_testing_east import BAYS,ENTRY,KEY,SCOPE,face

def check_testing_east(scene,layers):
    e=face(layers)
    owner,=[x for x in scene.objects if x.get("档案编号")=="B025"]
    assert owner["地图ID"]==KEY and owner["地图名称"]=="教11楼"
    assert owner.get("高度 m")==19.55 and owner.get("占地 m²")==1649.19
    root=bpy.data.collections[SCOPE]
    v=[owner.matrix_world@p.co for p in owner.data.vertices]
    assert abs(min(p.z for p in v)+.027)<.001
    assert sum(abs(p.z+.027)<.001 for p in v)==root["原体量落地顶点"]==8
    assert abs(max(p.z for p in v)-19.59)<.001
    row,=[r for r in layers["buildings"] if r["archive_code"]=="B025"]
    from mathutils import Vector as Vec
    for xy in row["polygon"][0]:
        assert sum((p.xy-Vec(xy)).length<.003 for p in v)>=2
    old,=[o for o in owner.children if "示意门窗" in o.name]
    assert len(old.data.polygons)==root["保留旧示意窗"] and not old.hide_render
    before=0
    for poly in old.data.polygons:
        c=old.matrix_world@poly.center
        depth=(c-e.a).dot(e.n)
        if -.03<depth<.11 and (c-e.a).dot(e.v)>e.w*.53 and c.z>7:
            before+=1
    assert before>=8
    assert root["替换旧示意窗"]>=2
    assert all(o.type=="MESH" and not o.library and o.parent==owner and not o.animation_data
               and not o.hide_render and not o.hide_viewport and not o.get("档案编号") for o in root.objects)
    assert sum("牌" in x.name for x in root.objects)==3
    assert "不做猜测字形" in root["校方命名"]
    dg=bpy.context.evaluated_depsgraph_get()
    def ray(u,z,k,d=2.14):
        found,p,_,_,ob,_=scene.ray_cast(dg,e.p(u,d,z),-e.n,distance=d+.02)
        assert found and ob.parent==owner and ob.name.startswith(k),(u,z,k,ob.name if ob else '')
    for u in BAYS:
        ray(u+.21,4.63,"测试楼东面 · 苔青玻璃")
        ray(u+.202,1.851,"测试楼东面 · 底层菱格护网")
    for u in (ENTRY-.7,ENTRY+.7):
        ray(u,1.59,"测试楼东面 · 门厅固定深色玻璃")
        ray(u+.23,4.75,"测试楼东面 · 上部浅青高玻璃")
    ray(28.44,3.29,"测试楼东面 · 实景蓝底空牌")
    pad,=[x for x in root.objects if x.name.startswith("测试楼东面 · 入口前浅色踏缘")]
    z=min((pad.matrix_world@v.co).z for v in pad.data.vertices)
    assert z<-.028
    ok,pt,_,_,ob,_=scene.ray_cast(dg,e.p(ENTRY,1.67,.71),Vector((0,0,-1)),distance=1.)
    assert ok and ob==pad and abs(pt.z-.26)<.006
    return {"archive":"B025","way":KEY,"new_meshes":len(root.objects),
       "shadowed_template_replaced":root["替换旧示意窗"],"template_other_areas_retained":root["保留旧示意窗"],
       "existing_upper_east_panes":before,"window_and_grille_rays":6,"entry_glass_rays":4,
       "blank_blue_plate_rays":1,"tread_rays":1,"original_footpoints_grounded":8}

if __name__=="__main__":
    p=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    r=p.parents[2];sys.path[:0]=[str(r),str(r/"lod"),str(r/"lod/campus-finish")]
    with gzip.open(p,"rt") as f:scoped=json.load(f)
    print("B025_TESTING_QA",json.dumps(check_testing_east(bpy.context.scene,scoped),ensure_ascii=False))
