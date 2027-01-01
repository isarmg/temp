"""B008: the photographed north return of the west wing only."""
from __future__ import annotations
import bpy
from mathutils import Vector
from build_east_gate import Batches
from refine_teaching_east import Edge
from refine_teach3_west import BAND, COL as WEST

COL = "B008 · 教3楼西翼北折边"
MARK = "B008西翼北折边石带实景"
PHOTO = "https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314527.jpg"
END_GAP = .014  # Stop within the original eastern edge; do not wrap onto its door face.


def edge(scene,layers):
    src, = [x for x in layers["buildings"] if x.get("archive_code")=="B008"]
    root, = [x for x in scene.objects if x.get("档案编号")=="B008" and x.get("地图ID")]
    assert root["地图ID"]==src["key"]=="w171762555"
    p=src["polygon"][0]
    assert len(p)==8 and abs(p[7][0]-436.039)<.01 and abs(p[0][0]-451.990)<.01
    e=Edge(p[7],p[0],1)
    assert 15.94<e.l<15.97 and e.ny>.99 and e.x>.99
    return root,e,Edge(p[0],p[1],1)


# top edges and material are shared with the built western continuation;
# the attached corner tongue closes the small orthogonal mitre without
# displacing the existing west shells.
COURSES = (
 ("深灰连续勒脚","通长深色石基",.613,1.280,.2205,.232),
 ("石勒脚上薄压沿","深石与红砖间短压沿",1.257,.070,.2715,.277),
 ("浅色连续腰带","与南侧同高的通长浅腰线",BAND,.560,.2865,.293),
 ("腰带上缘细线","腰线上沿浅细边",BAND+.263,.060,.290,.293),
)


def apply_teach3_west_wing_return(scene,parent,layers):
    root,e,other=edge(scene,layers)
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);parent.children.link(c)
    c["影像依据"]=PHOTO+"；校方全景015/b与016/b反向复核"
    c["范围"]="两张反向全景看得到的西翼北短墙；两组线脚止于墙角，不转入东侧门面。非测绘。"
    old=bpy.data.collections[WEST]
    b=Batches(c)
    limit=e.l-END_GAP
    for name,source,z,h,depth,corner in COURSES:
        material=old.objects["教3西 · "+source].active_material
        left=-corner
        e.box(b,"教3西翼北 · "+name,material,(limit+left)/2,(depth-.026)/2,z,limit-left,depth+.026,h)
    out=b.flush()
    inv=root.matrix_world.inverted()
    for o in out:
        pose=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=pose
        o[MARK]=True;o["立面归属"]="B008，西翼北折边"
    bpy.context.view_layer.update()
    return {"editable_meshes":len(out),"footprint_length_m":round(e.l,3)}


def check_teach3_west_wing_return(scene,layers):
    bpy.context.view_layer.update()
    root,e,other=edge(scene,layers)
    c=bpy.data.collections[COL]
    members=set(c.objects)
    assert len(members)==4 and members=={o for o in scene.objects if o.get(MARK)}
    old=bpy.data.collections[WEST]
    n=Vector((e.nx,e.ny,0))
    dg=bpy.context.evaluated_depsgraph_get()
    covered=outside=original=0
    limit=e.l-END_GAP
    assert other.nx>.99
    def ray(u,z):
        return scene.ray_cast(dg,Vector(e.p(u,.52,z)),-n,distance=.55)
    for name,source,z,h,depth,corner in COURSES:
        o=c.objects["教3西翼北 · "+name]
        assert o.parent==root and o.type=="MESH" and o.visible_get() and not o.hide_render
        assert not o.library and not o.data.library and o.active_material==old.objects["教3西 · "+source].active_material
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            u=(p.x-e.ax)*e.x+(p.y-e.ay)*e.y
            d=(p.x-e.ax)*e.nx+(p.y-e.ay)*e.ny
            assert -corner-.0003<u<limit+.0003 and -.0263<d<depth+.0003
            assert abs(p.z-z)<h/2+.0001
        # Choose a band point away from adjacent trim where projections overlap.
        sample_z=z if name not in {"浅色连续腰带","深灰连续勒脚"} else z-.12
        for u in (-.09,.42,2.87,5.29,11.05,limit-.27):
            ok,p,normal,_,found,_=ray(u,sample_z)
            assert ok and found==o and normal.dot(n)>.999,(name,u,sample_z,found.name if found else None)
            assert abs((p-Vector(e.p(u,0,sample_z))).dot(n)-depth)<.0003,(name,u,p)
            covered+=1
        tangent=Vector((other.nx,other.ny,0))
        for u in (.61,4.43):
            ok,p,normal,_,found,_=scene.ray_cast(dg,Vector(other.p(u,.52,sample_z)),-tangent,distance=.55)
            # The separately proven inner-door trim supersedes the former blank-wall expectation only here.
            if bpy.data.collections.get("B008 · 西翼内东门实景定位修正 2027"):
                target="教3内东门 · "+name
                assert ok and found.name.startswith(target) and normal.dot(tangent)>.999,(name,u,found.name if found else None)
            else:
                assert ok and found==root and normal.dot(tangent)>.999,(name,u,found.name if found else None)
            outside+=1
    for u in (.62,3.17,7.2,11.1,e.l-.52):
        ok,p,normal,_,found,_=ray(u,8.29)
        assert ok and found==root and normal.dot(n)>.999,(u,found.name if found else None)
        original+=1
    return {"editable_meshes":len(members),"new_front_and_corner_rays":covered,
            "perpendicular_wall_unchanged_rays":outside,"original_upper_wall_rays":original}
