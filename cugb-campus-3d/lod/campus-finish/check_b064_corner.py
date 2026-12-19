"""Checks evaluated geometry of photo-supported 学1 southeast corner."""
from refine_b064_corner import GROUP, EAST, SOUTH, EAST_ROWS, SOUTH_ROWS, PORTAL

def check_b064_corner(scene):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from refine_teaching_1 import Front
    c=next(c for c in scene.collection.children_recursive if c.name==GROUP)
    e,s=Front(*EAST),Front(*SOUTH)
    root=next(o for o in scene.objects if o.get("档案编号")=="B064" and o.get("地图ID")=="w980542745")
    assert all(o.type=="MESH" and o.parent==root for o in c.objects)
    assert c.objects and len(c.objects)>=18
    b={}
    for o in c.objects:
        b[o.name]=BVHTree.FromPolygons([o.matrix_world@p.co for p in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
    def ray(f,x,z,desired,min_depth=0):
        parts=[(h,n) for n,t in b.items() if (h:=t.ray_cast(f.p(x,2.0,z),-f.n,2.0)[3]) is not None]
        assert parts,(x,z,desired)
        dist,n=min(parts); assert n.startswith(desired) and 2-dist>=min_depth,(x,z,desired,n,2-dist)
        return 2-dist
    for f,rows,mirror in ((e,EAST_ROWS,False),(s,SOUTH_ROWS,True)):
        for z,xs in rows:
            for x in xs: ray(f,(f.w-x if mirror else x)-.23,z,"新窗 · 灰蓝玻璃",.120)
    u=s.w-PORTAL
    d=ray(s,u,1.89,"南门 · 暗退入面")
    assert ray(s,u+1.34,1.89,"南门 · 灰石侧垛")>d
    assert ray(s,u,3.42,"南门 · 灰石高门楣")>d
    ray(s,u,.09,"南门 · 落地浅石门槛",.45)
    ray(e,1.32-.07,6.95,"东面 · 楼牌蓝底",.16)
    ray(e,1.79,6.83,"东面 · 楼牌白底",.15)
    assert any(n.startswith("楼牌可编辑字形 · 学1楼") for n in b)
    assert any(n.startswith("楼牌可编辑字形 · 1") for n in b)
    # Stop at the surveyed east footprint corner and do not wrap onto the passage.
    for o in c.objects:
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            assert p.y<=max(EAST[1][1],float(SOUTH[1][1]))+.05,(o.name,p)
    ray(e,.24,4.02,"转角 · 暖红面砖",.10)
    ray(s,s.w-.63,4.02,"转角 · 暖红面砖",.10)
    return {"mesh_groups":len(b),"window_glass_positions":sum(len(x) for _,x in EAST_ROWS+SOUTH_ROWS),
            "stone_portal_and_threshold":4,"plaque_surfaces":2,"north_passage_untouched":True}
