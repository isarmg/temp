"""Validate unchanged footprint and contact, editable south slabs, and visible paint/glass."""
import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b038_south import CODE,KEY,SCOPE,MARK,ROOF,ESTIMATED_TOP,axes


def check_b038_identity(root,row):
    # The raw OSM row is unnamed; the integrated builder enriches only the
    # in-memory layer name from the checked official plan. Preserve both
    # independent facts, not a fallback for arbitrary names or changed keys.
    confirmed=json.loads(Path(__file__).with_name("verified-building-names.json").read_text(encoding="utf8"))
    verified,=[r for r in confirmed["corrections"] if r["id"]==CODE]
    assert verified["id"]==CODE=="B038" and verified["osm"]==KEY=="w658096480"
    assert verified["prior"]=="" and verified["name"]=="家属区29号楼"
    assert verified["alias"]=="高三楼" and verified["plan_label"]=="眷29楼"
    assert verified["alias_source"]=="https://hqjt.cugb.edu.cn/c/2021-08-13/701006.shtml"
    assert confirmed["official_tour"]=="https://www.cugb.edu.cn/pano/qjxy/b/"
    assert verified["crosscheck_plan"]=="https://cgtp.cugb.edu.cn/site.html"
    assert root["档案编号"]==row["archive_code"]==CODE and root["地图ID"]==row["key"]==KEY
    assert root["地图名称"]==verified["prior"]==""
    assert row["name"] in (verified["prior"],verified["name"]),(row["key"],row["name"])
    assert root["原底图标签"]==verified["prior"] and root["来源 · 原校方平面"]==confirmed["official_tour"]
    assert root["校方平面图建筑名"]==verified["name"] and root["楼栋别称"]==verified["alias"]
    assert root["平面图标识"]==verified["plan_label"] and root["别称出处"]==verified["alias_source"]
    assert root["楼名交叉校核"]==verified["crosscheck_plan"]
    assert root.name==f"{CODE} · {verified['name']} · {KEY}"
    return "raw-osm" if row["name"]==verified["prior"] else "verified-official-plan"


def check_b038_south(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE]
    row,=[r for r in layers["buildings"] if r["archive_code"]==CODE]
    identity=check_b038_identity(root,row)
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
    return {"identity_layer_name_state":identity,"archived_ground_rays":len(points),"south_panel_and_glass_rays":tests,
            "south_editable_meshes":len(details),"unchanged_outline_vertices":len(xy),
            "legacy_transverse_north_window_quads":len(legacy.data.polygons),
            "estimated_roof_world_m":round(top,3)}
