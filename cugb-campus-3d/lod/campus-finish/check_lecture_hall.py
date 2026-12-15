"""Verify B020's preserved identity, cited facade materials and door on readback."""
import gzip,json,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_lecture_hall import KEY,SCOPE,study_faces

def check_lecture_hall(scene,layers):
    s,w=study_faces(layers)
    owner,=[o for o in scene.objects if o.get("档案编号")=="B020"]
    assert owner["地图ID"]==KEY and owner["地图名称"]=="阶梯教室" and owner["高度 m"]==7
    assert not owner.hide_viewport and not owner.hide_render
    assert owner["占地 m²"]==465.83
    group=bpy.data.collections[SCOPE]
    assert len(group.children)==2 and all(o.parent==owner for o in group.all_objects)
    assert all(o.type=="MESH" and not o.library and not o.animation_data and len(o.data.polygons)>0
               and not o.hide_render and not o.hide_viewport for o in group.all_objects)
    assert not any(o.get("地图ID") or o.get("档案编号") for o in group.all_objects)
    old,=[o for o in owner.children if "示意门窗" in o.name]
    assert old.hide_render and old.hide_viewport
    dg=bpy.context.evaluated_depsgraph_get()
    def ray(f,u,z,key):
        ok,pt,_,_,o,_=scene.ray_cast(dg,f.p(u,1.10,z),-f.n,distance=1.10)
        assert ok and o.name.startswith(key) and o in group.all_objects[:],(u,z,o.name if o else None)
        return o
    for i in range(9):
        u=.33+(i+.5)*(s.w-.80)/9
        ray(s,u,3.12,"阶梯教室南面 · 暗青玻璃通高上栏")
        ray(s,u,.75,"阶梯教室南面 · 暗青玻璃下栏")
    for i in (2.,6.,10.,13.):
        o=ray(w,i,2.08,"阶梯教室西面 · 无窗小方砖墙")
        mat=o.data.materials[0]
        b,=[n for n in mat.node_tree.nodes if n.bl_idname=="ShaderNodeTexBrick"]
        assert b.offset==0 and abs(b.inputs["Brick Width"].default_value-.133)<.0001
    u=w.w-1.81
    for j in (-1.,1.):
        ray(w,u+j*.575,1.4,"阶梯教室西南 · 银框双扇门玻璃")
    ray(w,u+.4,4.08,"阶梯教室西南 · 门上通高青玻璃")
    assert all(not o.name.startswith(("北","东")) for o in group.all_objects)
    return {"archive":"B020","way":KEY,"editable_meshes":len(group.all_objects),
            "south_glass_rays":18,"west_tile_rays":4,"west_closed_leaf_rays":2,"west_upper_glass_rays":1}

if __name__=="__main__":
    p=Path(sys.argv[sys.argv.index("--")+1]).resolve();r=p.parents[2]
    sys.path[:0]=[str(r),str(r/"lod"),str(r/"lod/campus-finish")]
    with gzip.open(p,"rt") as f:scoped=json.load(f)
    print("B020_LECTURE_QA",json.dumps(check_lecture_hall(bpy.context.scene,scoped),ensure_ascii=False))
