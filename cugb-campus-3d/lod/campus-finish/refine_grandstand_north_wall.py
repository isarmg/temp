"""The photographed blank north gable of B095, between the seating and north stair."""
import bpy
import bmesh
from mathutils import Vector

from refine_grandstand import CODE, KEY, ROW0, ROWS, RISE
from refine_grandstand_north_stair import footprint

GROUP = "B095 · 北端浅色斜顶实墙"
SOURCE = "校方全景 10100537/69066375-l 与 10100538/69066646-b"
WALL = "看台北端 · 外梯内侧浅色实墙"
OUTER, INNER = .16, .43
BACK, FRONT = -14.72, -2.20
LOW = -.027
HIGH_WEST = ROW0 + (ROWS - 1)*RISE + .32
HIGH_EAST = ROW0 + .03


def apply_grandstand_north_wall(scene, parent, data):
    axis = footprint(data)
    root = next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    if bpy.data.collections.get(GROUP):
        raise RuntimeError("B095 north wall already present")
    group = bpy.data.collections.new(GROUP)
    parent.children.link(group)
    group["实景"] = SOURCE
    group["范围"] = "北端已见实墙斜顶；保留既有外梯、后立面未知门窗、棚及道路。标高为配合座阶的模型估设。"

    profile=((BACK,LOW),(FRONT,LOW),(FRONT,HIGH_EAST),(BACK,HIGH_WEST))
    points=[tuple(axis.p(u,d,z)) for u in (axis.w-INNER,axis.w-OUTER) for d,z in profile]
    faces=[(0,1,2,3),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
    mesh=bpy.data.meshes.new(WALL)
    mesh.from_pydata(points,[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(bpy.data.materials["看台台基浅米灰墙"])
    obj=bpy.data.objects.new(WALL,mesh)
    group.objects.link(obj)
    obj.parent=root
    obj.matrix_parent_inverse=root.matrix_world.inverted()
    bpy.context.view_layer.update()
    return group


def check_grandstand_north_wall(scene, data):
    axis=footprint(data)
    root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    group=bpy.data.collections[GROUP]
    obj,=group.objects
    assert group["实景"]==SOURCE and not group.children
    assert obj.type=="MESH" and obj.parent==root and not obj.hide_render and not obj.library
    assert len(obj.data.vertices)==8 and len(obj.data.polygons)==6
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.free()
    prior=axis.a
    world=[obj.matrix_world@p.co-prior for p in obj.data.vertices]
    assert abs(max(v.dot(axis.v) for v in world)-(axis.w-OUTER))<.001
    assert abs(min(v.z for v in world)-LOW)<.001
    assert abs(max(v.dot(axis.n) for v in world)-FRONT)<.001
    graph=bpy.context.evaluated_depsgraph_get()
    def hit(u,d,z,vec,distance):
        return scene.ray_cast(graph,axis.p(u,d,z),vec,distance=distance)
    hits=0
    for d in (-14.3,-12.5,-10.0,-7.8,-5.0,-2.6):
        top=HIGH_WEST+(HIGH_EAST-HIGH_WEST)*(d-BACK)/(FRONT-BACK)
        # Top of the known stair can occlude the final wall probe from outside.
        u=axis.w-.03 if d>-3 else axis.w+.51
        h,p,normal,_,o,_=hit(u,d,top-.19,-axis.v,1.0)
        assert h and o==obj and normal.dot(axis.v)>.99,(d,top,o)
        h,p,normal,_,o,_=hit(axis.w+.51,d,top+.19,-axis.v,.82)
        assert o!=obj,(d,top,o)
        hits+=2
    # No new wall in the field-side passage or across the stair opening.
    for d in (-2.08,-1.1,-.38):
        assert hit(axis.w+.51,d,3.12,-axis.v,1.0)[4]!=obj
    return {"editable_meshes":1,"north_face_and_top_probes":hits,"unchanged_access_probes":3}
