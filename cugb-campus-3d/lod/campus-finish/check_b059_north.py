"""Surface and scope checks on a saved/reopened east campus exterior."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b059_north import GROUP,EDGE,PORTALS
from refine_teaching_1 import Front

def check_b059_north(scene):
    c=bpy.data.collections[GROUP]
    root=next(o for o in scene.objects if o.get("档案编号")=="B059" and o.get("地图ID")=="w743552440")
    e=Front(*EDGE)
    tagged=[o for o in c.objects if o.type=="MESH"]
    if not tagged or any(o.parent!=root or o.hide_render or o.hide_viewport for o in tagged):
        raise AssertionError("New facade must be visible and parented only to B059")
    assert all(o.hide_render and o.hide_viewport for o in root.children_recursive
               if "示意门窗" in o.name)
    result={}
    for o in tagged:
        assert all((o.matrix_world@v.co-e.a).dot(e.n)>-.04 for v in o.data.vertices),o.name
        result[o.name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
    def see(tag,x,z):
        hits=[(t, key) for key,b in result.items() if key.startswith(tag) and (t:=b.ray_cast(e.p(x,2,z),-e.n,2.1)[3]) is not None]
        assert hits,(tag,x,z)
        return min(hits)[0]
    for x,w in PORTALS:
        assert see("北门 · 暗退入开口",x,1.80)>see("北门 · 灰石侧垛",x+w/2-.20,1.80)
        see("北门 · 灰石门楣",x,3.90)
        for d,z in ((.50,.405),(.75,.270),(1.00,.135)):
            hits=[b.ray_cast(e.p(x,d,1),Vector((0,0,-1)),1.1)[0]
                  for key,b in result.items() if key.startswith("北门 · 三级石阶")]
            assert abs(max(p.z for p in hits if p is not None)-z)<.0001
    for x in (4.38,19.12,39.89,53.00):
        for z in (2.18,5.12,8.19):
            see("北窗 · 灰蓝玻璃",x-.21,z)
        see("北墙 · 浅灰勒脚",x,.30)
    other=next(o for o in scene.objects if o.get("档案编号")=="B021" and o.type=="MESH")
    neighbor=[o for o in (other,*other.children_recursive)
              if o.type=="MESH" and not o.hide_render and not o.hide_viewport]
    step=next(b for key,b in result.items() if key.startswith("北门 · 三级石阶"))
    for o in neighbor:
        b=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                              [tuple(p.vertices) for p in o.data.polygons])
        assert not step.overlap(b),o.name
    return {"mesh_groups":len(tagged),"surface_probes":2*6+4*4,
            "B021_near_meshes_checked":len(neighbor),"scope":"B059 north only"}
