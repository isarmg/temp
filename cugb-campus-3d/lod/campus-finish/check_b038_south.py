"""Validate unchanged footprint and contact, editable south slabs, and visible paint/glass."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b038_south import CODE,KEY,SCOPE,MARK,ROOF,ESTIMATED_TOP,axes


def check_b038_south(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE]
    row,=[r for r in layers["buildings"] if r["archive_code"]==CODE]
    assert root["地图ID"]==KEY==row["key"] and root["地图名称"]==row["name"]==""
    assert root["校方平面图建筑名"]=="家属区29号楼" and root["楼栋别称"]=="高三楼"
    assert root["平面图标识"]=="眷29楼"
    assert root["别称出处"]=="https://hqjt.cugb.edu.cn/c/2021-08-13/701006.shtml"
    assert root.name==f"{CODE} · 家属区29号楼 · {KEY}"
    world=[root.matrix_world@v.co for v in root.data.vertices]
    floor=min(p.z for p in world);top=max(p.z for p in world)
    assert abs(floor+.027)<.0001
    assert abs(top-ESTIMATED_TOP)<.0001 and root[ROOF]==ESTIMATED_TOP
    xy={(round(x,3),round(y,3)) for ring in row["polygon"] for x,y in ring}
    for z in (floor,top):
        assert {(round(p.x,3),round(p.y,3)) for p in world if abs(p.z-z)<.0001}==xy
    col=bpy.data.collections[SCOPE]
    details=set(col.objects)
    assert len(details)==6 and all(x.type=="MESH" and x.parent==root and x.library is None and x.data.library is None and x.get(MARK) for x in details)
    assert col["可见窗带级数"]==8 and col["替换旧南窗示意面"]>0
    a,t,n,w=axes()
    for ob in details:
        q=[ob.matrix_world@v.co-a for v in ob.data.vertices]
        assert min(v.dot(t) for v in q)>.0 and max(v.dot(t) for v in q)<w
        assert min(v.dot(n) for v in q)>-.031 and max(v.dot(n) for v in q)<.401
        assert min(v.z for v in q)>=floor-.00003 and max(v.z for v in q)<=top+.00003
    legacy,=[o for o in root.children if "示意门窗" in o.name]
    assert len(legacy.data.polygons)+col["替换旧南窗示意面"]==312
    for p in legacy.data.polygons:
        mid=legacy.matrix_world@p.center-a
        assert not (-.12<mid.dot(n)<.12 and 0<mid.dot(t)<w)
    terrain=scene.objects["OSM 校园地表"]
    bvh=BVHTree.FromPolygons([terrain.matrix_world@v.co for v in terrain.data.vertices],
                            [tuple(p.vertices) for p in terrain.data.polygons])
    from ground_rough_masses import samples
    points=list(samples(bvh,root,floor))
    assert len(points)>=8 and all(abs(z-floor-.007)<.00012 for z in points)
    dg=bpy.context.evaluated_depsgraph_get()
    tests=0
    pitch=(w-2.25)/20
    for i in (0,9,19):
        u=1.125+pitch*i+.21+.40
        for j in (0,3,7):
            z=3.75+3.05*j
            for shift,group in ((.21,"浅灰封阳台实体"),(.90,"阳台窗洞与分窗")):
                k=a+u*t+Vector((0,0,z+shift))
                ok,q,norm,idx,ob,_=scene.ray_cast(dg,k+.80*n,-n,distance=.83)
                assert ok and ob.get(MARK)==group,(i,j,group,ob.name if ob else None)
                tests+=1
    return {"archived_ground_rays":len(points),"south_panel_and_glass_rays":tests,
            "south_editable_meshes":len(details),"unchanged_outline_vertices":len(xy),
            "legacy_transverse_north_window_quads":len(legacy.data.polygons),
            "estimated_roof_world_m":round(top,3)}
