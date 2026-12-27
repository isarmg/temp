"""B095 west-side visible enclosure and grounded canopy lattice.

Only broad forms from independent public panorama stations are reconstructed.
Station spacing follows the existing roof model, not a dimension survey.
"""
import bpy
import bmesh

from refine_grandstand import CODE, KEY, CANOPY_WEIGHTS, PLINTH, ROW0, ROWS, RISE
from refine_grandstand_north_stair import footprint

GROUP = "B095 · 西侧浅色围合与落地棚架"
SOURCE = "校方全景 10100533/69064699-b 与 10100538/69066646-b"
WALL = "B095 西侧浅色连续墙"
POST = "B095 西侧落地管柱 · 模型估设"
BRACE = "B095 西侧竖向格构斜撑 · 模型估设"
BEAM = "B095 西侧水平格构 · 模型估设"
WALL_D = -15.62
WALL_Z = ROW0+(ROWS-1)*RISE+.01
OUTER, INNER = -16.91, -16.06

def stations(axis):
    left = .35
    result = [left]
    for weight in CANOPY_WEIGHTS:
        left += (axis.w-.70)*weight/sum(CANOPY_WEIGHTS)
        result.append(left)
    return result

def apply_grandstand_west_shell(scene, parent, data):
    from build_east_gate import Batches
    axis = footprint(data)
    root = next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    if bpy.data.collections.get(GROUP):
        raise RuntimeError("B095 west shell already present")
    group=bpy.data.collections.new(GROUP)
    parent.children.link(group)
    group["实景"]=SOURCE
    group["范围"]="浅色连续墙与落地管架有独立视角支持；跨距、截面及架高依据既有模型估设。门窗逐一位置未测绘，此版不补造。"
    wall=bpy.data.materials["看台台基浅米灰墙"]
    steel=bpy.data.materials["棚下奶灰格构"]
    g=Batches(group)
    axis.box(g,WALL,wall,axis.w/2,WALL_D,(PLINTH+WALL_Z)/2,axis.w-1.4,.22,WALL_Z-PLINTH)
    us=stations(axis)
    def pipe(name,a,b,r):
        g.tube(name,steel,axis.p(*a),axis.p(*b),r,r,12)
    for u in us:
        for d in (OUTER,INNER):
            pipe(POST,(u,d,PLINTH),(u,d,6.32),.125)
            pipe(BRACE,(u,d,6.32),(u,-15.12,6.32),.105)
        for j in range(4):
            z0=PLINTH+j*(6.32-PLINTH)/4
            z1=PLINTH+(j+1)*(6.32-PLINTH)/4
            d0,d1=(OUTER,INNER) if j%2==0 else (INNER,OUTER)
            pipe(BRACE,(u,d0,z0),(u,d1,z1),.068)
    for a,b in zip(us,us[1:]):
        for z in (5.55,6.32):
            pipe(BEAM,(a,OUTER,z),(b,OUTER,z),.076)
        pipe(BEAM,(a,OUTER,5.55),((a+b)/2,OUTER,6.32),.043)
        pipe(BEAM,((a+b)/2,OUTER,6.32),(b,OUTER,5.55),.043)
    for obj in g.flush():
        bm=bmesh.new();bm.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        bm.to_mesh(obj.data);bm.free()
        obj.parent=root
        obj.matrix_parent_inverse=root.matrix_world.inverted()
    bpy.context.view_layer.update()
    return group

def check_grandstand_west_shell(scene,data):
    axis=footprint(data);us=stations(axis)
    group=bpy.data.collections[GROUP]
    root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    assert group["实景"]==SOURCE
    assert set(o.name for o in group.objects)=={WALL,POST,BRACE,BEAM}
    for o in group.objects:
        assert o.parent==root and not o.hide_render and not o.library and o.type=="MESH"
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(edge.is_manifold for edge in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
    posts=group.objects[POST]
    pts=[posts.matrix_world@v.co-axis.a for v in posts.data.vertices]
    assert len(pts)==len(us)*2*24
    assert abs(min(v.z for v in pts)-PLINTH)<.002
    assert abs(max(v.z for v in pts)-6.32)<.002
    assert all(-17.2<v.dot(axis.n)<-15.8 for v in pts)
    wall=group.objects[WALL]
    pts=[wall.matrix_world@v.co-axis.a for v in wall.data.vertices]
    assert abs(min(v.z for v in pts)-PLINTH)<.002
    assert abs(max(v.z for v in pts)-WALL_Z)<.002
    assert max(v.dot(axis.n) for v in pts)<-15.4
    return {"editable_meshes":4,"roof_model_support_stations":len(us),"closed_meshes":4,"unsurveyed_openings_omitted":True}
