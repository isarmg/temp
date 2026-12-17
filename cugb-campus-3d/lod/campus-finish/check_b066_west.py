"""Re-open B066 and verify geometry, visible rhythmic variation and flush thresholds."""
import bpy
from mathutils import Vector
from ground_rough_masses import terrain_geometry,samples
from refine_b066_west import CODE,KEY,SCOPE,MARK,ROWS,NORTH_BAYS,ENTRIES,basis,xyz
from refine_b066_north_door import REMOVED as NORTH_DOOR_REPLACED


def check_b066_west(scene,layers):
    r,=[o for o in scene.objects if o.get("档案编号")==CODE]
    row,=[b for b in layers["buildings"] if b["archive_code"]==CODE]
    assert r["地图ID"]==KEY==row["key"] and r["地图名称"]==row["name"]
    v=[r.matrix_world@q.co for q in r.data.vertices]
    floor=min(q.z for q in v);roof=max(q.z for q in v)
    assert abs(floor+.027)<.0001 and abs(roof-15.24)<.0001
    xy={(round(p[0],3),round(p[1],3)) for ring in row["polygon"] for p in ring}
    for h in (floor,roof):
        assert {(round(q.x,3),round(q.y,3)) for q in v if abs(q.z-h)<.0001}==xy
    terrain=terrain_geometry(scene)
    ground=list(samples(terrain,r,floor))
    assert all(abs(z-floor-.007)<.00012 for z in ground) and len(ground)>=8
    col=bpy.data.collections[SCOPE]
    parts=list(col.objects)
    assert len(parts)==10 and all(o.type=="MESH" and o.parent==r and o.library is None and o.get(MARK) for o in parts)
    start,t,n,w=basis()
    assert n.x<-.99
    for o in parts:
        for v in o.data.vertices:
            q=o.matrix_world@v.co-start
            assert .015<q.dot(t)<w-.015 and -.019<q.dot(n)<.77 and floor-.00004<q.z<roof+.00004,(o.name,tuple(q))
    old,=[o for o in r.children if "示意门窗" in o.name]
    assert len(old.data.polygons)+col["被取代西面窗片"]+r.get("B066南转角被取代窗片",0)+r.get(NORTH_DOOR_REPLACED,0)==col["原示意窗面"]
    assert col["被取代西面窗片"]>0
    for poly in old.data.polygons:
        q=old.matrix_world@poly.center-start
        assert not(-.135<q.dot(n)<.135 and .001<q.dot(t)<w-.001)
    dg=bpy.context.evaluated_depsgraph_get()
    stats={}
    def ray(u,z,g):
        h,q,nn,i,o,m=scene.ray_cast(dg,xyz(u,z,1.2),-n,distance=1.28)
        assert h and o.get(MARK)==g,(u,z,g,o.name if o else None)
        stats[g]=stats.get(g,0)+1
    for z in ROWS:
        for u in (2.03,6.2,13.56,21.83,NORTH_BAYS[0]-.23,NORTH_BAYS[6]-.23):
            ray(u,z+.70,"上部玻璃")
        ray(NORTH_BAYS[2]+.05,z-.085,"北段独立挑板")
    for c,w in ENTRIES:
        ray(c+.20,1.47,"首层深绿玻璃")
        ray(c,2.61,"双入口阈石与黑框")
        ray(c-w*.5-1.55,1.41,"入口木格栅")
        for u in (c-.42,c+.42):
            q=xyz(u,.75,.60)
            h,loc,normal,i,o,m=scene.ray_cast(dg,q,Vector((0,0,-1)),distance=.83)
            assert h and o.get(MARK)=="双入口阈石与黑框" and abs(loc.z-.066)<.0001,(u,o.name if o else None)
        q=xyz(c,.70,.59)
        loc,*_=terrain.ray_cast(q,Vector((0,0,-1)),.80)
        assert loc is not None and abs(loc.z+.02)<.00012
    for i in (1,220,510):ray(.14+i*.105+.02,3.42,"黑檐下通长木条")
    return {"editable_meshes":len(parts),"original_roof_m":round(roof,3),
            "unchanged_footprint_vertices":len(xy),"base_grounding_rays":len(ground),
            "threshold_exact_height_rays":4,"threshold_ground_datum_rays":2,
            "frontal_material_rays":stats,"west_old_quads_replaced":col["被取代西面窗片"]}
