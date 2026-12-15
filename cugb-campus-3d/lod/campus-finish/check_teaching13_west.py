"""Validate the west intervention without requiring any photo asset."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teaching13_west import SCOPE, west_edge

def check_teaching13_west(scene, layers):
    col=bpy.data.collections[SCOPE]
    objs=list(col.objects)
    target=next(o for o in scene.objects if o.get("档案编号")=="B011")
    assert target.get("地图ID")=="w244249221"
    assert objs and all(o.name in scene.objects and o.parent==target and o.type=="MESH"
                        and o.animation_data is None and len(o.data.polygons)>0
                        and not o.hide_render and not o.hide_viewport for o in objs)
    assert all(o.library is None and o.data.library is None for o in objs)
    assert len([o for o in scene.objects if o.get("档案编号")=="B011"])==1
    e=west_edge(next(r for r in layers["buildings"] if r["archive_code"]=="B011"))

    def tree(o):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                    [list(p.vertices) for p in o.data.polygons],all_triangles=False)

    def find(n):
        return next(o for o in objs if o.name.startswith(n))
    floors=[]
    for i in (1,2,3):
        o=find(f"西走廊可见层 {i} · 悬挑楼板")
        coords=[o.matrix_world@v.co for v in o.data.vertices]
        floors.append(round(max(v.z for v in coords),3))
        assert max(v.x for v in coords)-min(v.x for v in coords)>2.25
        assert find(f"西走廊可见层 {i} · 通长栏杆")
    assert floors==[5.15,8.35,11.55],floors
    slope=tree(find("西入口 · 北侧沿立面坡道"))
    ramp_heights=[]
    for u in (4.24,5.80,7.35,9.0,10.72):
        hit,normal,*_=slope.ray_cast(Vector(e.p(u,1.46,2.0)),Vector((0,0,-1)))
        assert hit is not None and normal.z>.95
        ramp_heights.append(hit.z)
    assert .08<ramp_heights[0]<.12 and .72<ramp_heights[-1]<.76
    assert all(a<b for a,b in zip(ramp_heights,ramp_heights[1:]))
    stairs=tree(find("西入口 · 石台阶"))
    for i,v in enumerate((4.43,4.09,3.75,3.41,3.07),1):
        hit,*_=stairs.ray_cast(Vector(e.p(14.2,v,2)),Vector((0,0,-1)))
        assert hit is not None and abs(hit.z-(.069+(.75-.069)*i/5))<.005
    platform=tree(find("西入口 · 平台"))
    posts=find("西入口阶梯斜栏杆 · 竖杆")
    vertices=[posts.matrix_world@v.co for v in posts.data.vertices]
    assert len(vertices)==12*12, len(vertices)
    contact=[]
    for i in range(0,len(vertices),12):
        bottom=vertices[i:i+6]
        for point in bottom+[sum(bottom,Vector())/6]:
            origin=point.copy()
            origin.z=2
            hits=[mesh.ray_cast(origin,Vector((0,0,-1)))[0] for mesh in (stairs,platform)]
            top=max((p.z for p in hits if p is not None),default=-99)
            assert .004 < top-point.z < .009, (i,tuple(point),top)
        contact.append(round(bottom[0].z,3))
    assert len(set(contact))==5, contact
    view=bpy.context.evaluated_depsgraph_get()
    door=[]
    for j in range(4):
        u=14.2+(j-1.5)*.94
        point=Vector(e.p(u,.69,2.20))
        far=Vector(e.p(u,8,2.20))
        ray=point-far
        ok,_,_,_,o,_=scene.ray_cast(view,far,ray.normalized(),distance=ray.length+.08)
        assert ok and o.name.startswith(f"西入口玻璃 {j+1}"),(j,o.name if o else '')
        door.append(o.name)
    return {"editable_meshes":len(objs),"balcony_tops_m":floors,"door_rays":len(door),
            "ramp_heights_m":[round(x,3) for x in ramp_heights],"treads":5,"supported_stair_posts":len(contact),"tested_post_foot_rays":len(contact)*7}

if __name__=="__main__":
    import gzip,json
    p=Path(sys.argv[sys.argv.index("--")+1])
    root=p.resolve().parents[2]; sys.path[:0]=[str(root),str(root/"lod"),str(root/"lod/campus-finish")]
    with gzip.open(p,"rt") as f: layers=json.load(f)
    print("B011_WEST_QA",json.dumps(check_teaching13_west(bpy.context.scene,layers),ensure_ascii=False))
