"""Readback checks on the photographed patch, not claims about the entire building."""
import bpy
from mathutils import Vector
from ground_rough_masses import geometry,samples
from refine_b047_north import AXES,ROWS,CODE,KEY,SCOPE,MARK,X0,X1,geometry as north_axes,current_point


def check_b047_north(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE]
    orig,=[x for x in layers["buildings"] if x["archive_code"]==CODE]
    assert orig["key"]==root["地图ID"]==KEY and orig["name"]==root["地图名称"]==""
    v=[root.matrix_world@v.co for v in root.data.vertices]
    floor=min(q.z for q in v);roof=max(q.z for q in v)
    assert abs(floor+.027)<.0001 and abs(roof-15.24)<.0001
    expected={(round(q[0],3),round(q[1],3)) for poly in orig["polygon"] for q in poly}
    for h in (floor,roof):
        assert {(round(q.x,3),round(q.y,3)) for q in v if abs(q.z-h)<.0001}==expected
    terrain,roots=geometry(scene)
    contacts=list(samples(terrain,root,floor))
    assert all(abs(h-floor-.007)<.00012 for h in contacts) and len(contacts)>=8
    col=bpy.data.collections[SCOPE]
    details=list(col.objects)
    assert len(details)==6 and all(x.type=="MESH" and x.parent==root and x.library is None for x in details)
    assert col["常规窗层"]==5 and col["可辨窗轴"]==13
    a,t,n=north_axes()
    a_bounds=[]
    for o in details:
        for v in o.data.vertices:
            p=o.matrix_world@v.co; d=(p-a).dot(n)
            x=(p-d*n).x
            assert X0-.00004<=x<=X1+.00004 and floor-.00004<=p.z<=roof+.00004
            assert -.031<d<.405
            a_bounds.append(d)
    old,=[o for o in root.children if "示意门窗" in o.name]
    assert len(old.data.polygons)+col["替换示意窗面数"]==col["原窗总面数"]
    assert col["替换示意窗面数"]>0
    for plane in old.data.polygons:
        p=[old.matrix_world@old.data.vertices[i].co for i in plane.vertices]
        c=sum(p,Vector())/len(p)
        assert not (-.08<(c-a).dot(n)<.08 and max(q.x for q in p)>X0 and min(q.x for q in p)<X1)
    dg=bpy.context.evaluated_depsgraph_get()
    ray_count=0
    for x,w,mode,rows in AXES:
        for j in rows:
            p=current_point(x-w*.25,ROWS[j]+.50,.68)
            h,point,n2,idx,o,m=scene.ray_cast(dg,p,-n,distance=.72)
            assert h and o.get(MARK)=="实证窗槽",(x,j,o.name if o else None)
            ray_count+=1
    for x,w,mode,rows in AXES:
        if mode!="red":continue
        for j in rows:
            p=current_point(x,ROWS[j]-.45,.58)
            h,point,n2,idx,o,m=scene.ray_cast(dg,p,-n,distance=.64)
            assert h and o.get(MARK)=="红色窗下板",(x,j,o.name if o else None)
            ray_count+=1
    return {"editable_meshes":len(details),"archive_ground_rays":len(contacts),
            "glass_and_red_belt_rays":ray_count,"removed_only_local_template_quads":col["替换示意窗面数"],
            "original_roof_m":round(roof,3),"unchanged_footprint_vertices":len(expected)}
