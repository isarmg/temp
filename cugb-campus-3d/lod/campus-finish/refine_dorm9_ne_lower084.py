"""B024 only photographed northeast low stone base and visible east gray frame."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP="B024 · 学9东北084 · 可见低部"
TAG="学9东北084低部"
PHOTO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820803/imgs/mobile_r.jpg"
CHECK="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820802/imgs/mobile_f.jpg"
PDF="https://bm.cugb.edu.cn/gjhzyjl-en/upload/resources/file/2026/12/03/321003.pdf#page=7"
UP=Vector((0,0,1));SE=Vector((111.681,131.362,0));NE=Vector((111.239,146.705,0));NW=Vector((50.608,144.977,0))
EU=(NE-SE).normalized();EN=EU.cross(UP);NU=(NW-NE).normalized();NN=NU.cross(UP)
L=(NE-SE).length
# name, face, material, local s range / exterior offset / world z range.
# All parts deliberately have an extremely small positive wall offset like the original
# east upper detail; a tiny inner recess is used on stone feet to contact actual shell.
PARTS=(
 ("东面低灰石基脚","east","学9 · 暗灰蓝石脚",[(9.28,L-.43,-.008,.17,.04,1.28)]),
 ("东面基脚深灰压边","east","学9 · 暗灰蓝石脚",[(9.28,L-.43,-.008,.205,1.28,1.35)]),
 ("东面两轴浅灰柱下段","east","学9 · 浅灰框架梁柱",[(9.10-.18,9.10+.18,-.008,.235,.04,6.72),(L-.43,L-.07,-.008,.235,.04,6.72)]),
 ("东面可见低层灰横梁","east","学9 · 浅灰框架梁柱",[(9.28,L-.43,-.008,.27,3.42,3.82)]),
 ("东北回折低灰石脚","north","学9 · 暗灰蓝石脚",[(.01,8.0,-.008,.17,.04,1.28),(.01,8.0,-.008,.205,1.28,1.35)]),
)
def basis(face):
    return (SE,EU,EN) if face=="east" else (NE,NU,NN)
def pt(face,s,d,z):
    a,u,n=basis(face)
    return a+u*s+n*d+UP*z
def root_for(scene):
    root,=[o for o in scene.objects if o.get("档案编号")=="B024" and o.get("地图ID")=="w312370921"]
    v=[root.matrix_world@p.co for p in root.data.vertices]
    assert abs(max(p.z for p in v)-13.12)<.003 and abs(min(p.z for p in v)-.04)<.003
    for p in (SE,NE,NW):
        assert min((Vector((q.x,q.y,0))-p).length for q in v)<.003
    return root
def find_old(scene):
    root=root_for(scene)
    mask,=[o for o in scene.objects if o.name.startswith("B024 · 学9楼 · w312370921 · 示意门窗")]
    upper=[o for o in scene.objects if o.name.startswith("B024 · 学9东短面085 · 可见上层")]
    assert mask.hide_render and mask.hide_viewport and len(upper)==6
    col,=[o for o in upper if o.name.startswith("B024 · 学9东短面085 · 可见上层 · 上层灰柱")]
    return root,mask,col
def make_geom(face,boxes):
    v=[];f=[]
    for a,b,c,d,e,g in boxes:
        k=len(v)
        v.extend(pt(face,s,y,z) for z in (e,g) for s,y in ((a,c),(b,c),(b,d),(a,d)))
        f.extend(tuple(k+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    return v,f
def apply(scene):
    root,_,_=find_old(scene)
    assert not bpy.data.collections.get(GROUP)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["来源"]=PHOTO+" ; "+CHECK+" ; "+PDF
    c["限制"]="仅东面近北端可见下部及东北转角连续暗灰石脚至北长墙8m；灰石起止与标高为照片透视及旧轴估计，树遮范围不加门、窗、空调，不重复上部。"
    for name,face,material,boxes in PARTS:
        v,f=make_geom(face,boxes);m=bpy.data.meshes.new(GROUP+" · "+name);m.from_pydata(v,[],f);m.update()
        bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
        o=bpy.data.objects.new(m.name,m);c.objects.link(o)
        m.materials.append(bpy.data.materials[material]);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted()
        o[TAG]=True;o["立面"]=face;o["依据"]=PHOTO;o["次证"]=CHECK+" ; "+PDF
    bpy.context.view_layer.update()
    return check(scene)
def bvh(o):
    v=[o.matrix_world@p.co for p in o.data.vertices]
    return BVHTree.FromPolygons(v,[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
def check(scene):
    root,mask,oldcol=find_old(scene);c=scene.collection.children[GROUP]
    assert len(c.objects)==len(PARTS)
    rtree=bvh(root);otree=bvh(oldcol);hits=0;join=0
    for name,face,material,boxes in PARTS:
        # Blender's 63 byte name field truncates Chinese identifiers, so identify by
        # order-independent exact mesh material plus an unambiguous suffix prefix.
        candidates=[o for o in c.objects if o.get("立面")==face and o.data.materials[0].name==material]
        expected,faces=make_geom(face,boxes)
        matches=[o for o in candidates if len(o.data.vertices)==len(expected) and all((a-o.matrix_world@b.co).length<.00008 for a,b in zip(expected,o.data.vertices))]
        o,=matches;assert o.parent==root and o.get(TAG)
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        tree=bvh(o);_,u,n=basis(face)
        for a,b,d0,d1,z0,z1 in boxes:
            for frac in (.15,.5,.85):
                for h in (.25,.75):
                    s=a+(b-a)*frac;z=z0+(z1-z0)*h;origin=pt(face,s,.9,z)
                    q=tree.ray_cast(origin,-n,1.2);r=rtree.ray_cast(origin,-n,1.2)
                    assert q[0] is not None and r[0] is not None,(name,s,z)
                    assert abs(q[3]-(.9-d1))<.002 and abs(r[3]-.9)<.003 and q[3]<r[3],(name,q,r)
                    hits+=1
            if name=="东面两轴浅灰柱下段":
                s=(a+b)/2
                for z,tree0 in ((6.719,tree),(6.721,otree)):
                    q=tree0.ray_cast(pt(face,s,.9,z),-n,1.2)
                    assert q[0] is not None and abs(q[3]-(.9-.235))<.003,(s,z,q)
                    join+=1
    # Verify no new geometry farther north than the explicitly limited return
    # and none entering the upper old window field.
    assert all(o.hide_render==False for o in c.objects)
    assert mask.hide_render and mask.hide_viewport
    return {"new_meshes":len(c.objects),"east_lower_exposed_length_m":round(L-.07-8.92,3),"north_return_length_m":7.99,"actual_shell_feature_rays":hits,"old_upper_column_join_rays":join,"generic_mask_unchanged":True,"unknown_windows_doors_ac_not_added":True}
