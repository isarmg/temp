"""B015: one confirmed permanent rectangular roof projection, not an inferred function."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP="B015 · 学10北坡2025 · 单一可辨凸体"
TAG="学10北坡2025凸体"
ROOF="B015 · 三段相接四坡红瓦"
PHOTO="https://www.cugb.edu.cn/u/cms/www/202509/26173902n5p7.jpg"
AIR=("https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198503/431577",
     "https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198503/431577")
A=Vector((-64.235,154.007,0));UP=Vector((0,0,1));U=(Vector((2.391,155.911,0))-A).normalized();V=U.cross(UP)
S,D=56.2,6.2
# Dimensions are photo-estimated; all surfaces attach to the actual existing mesh.
SKIRT=(1.75,1.45);BODY=(1.18,.94);TOP=(1.30,1.06);H=.74;CAP=.085
NAMES=("灰色顺坡泛水底","深棕砖色凸体","深灰薄压盖")
MATS=(("泛水浅灰",(.43,.45,.43),.84),("竖体暗棕砖色",(.165,.093,.071),.88),("盖板深灰",(.23,.23,.21),.79))
FACES=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def pt(s,d,z):return A+U*s+V*d+UP*z
def corners(w,l):return ((S-w/2,D-l/2),(S+w/2,D-l/2),(S+w/2,D+l/2),(S-w/2,D+l/2))
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
def source(scene):
    root,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B015","w244249226")]
    roof=scene.objects[ROOF]
    assert roof.get("档案关联")=="B015/w244249226" and roof.type=="MESH" and not roof.modifiers
    assert abs(max((root.matrix_world@v.co).z for v in root.data.vertices)-15.24)<.08
    assert abs(max((roof.matrix_world@v.co).z for v in roof.data.vertices)-17.75)<.08
    return root,roof,tree(roof)
def height(b,s,d):
    hit=b.ray_cast(pt(s,d,23),-UP,10)
    assert hit[0] is not None,(s,d)
    return hit[0].z
def material(name,rgb,rough):
    full=GROUP+" · "+name
    m=bpy.data.materials.get(full)
    if m:return m
    m=bpy.data.materials.new(full);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=rough
    return m
def parts(b):
    # Gray flared footprint stays planar on the measured existing north slope.
    # The four lower corners embed 3.5 cm into the old tile (never flatten old roof).
    low=[pt(s,d,height(b,s,d)-.035) for s,d in corners(*SKIRT)]
    inner=corners(BODY[0]+.12,BODY[1]+.12)
    top=max(height(b,s,d) for s,d in inner)+.065
    upper=[pt(s,d,top) for s,d in inner]
    body=[pt(s,d,z) for z in (top-.018,top+H) for s,d in corners(*BODY)]
    cap=[pt(s,d,z) for z in (top+H-.012,top+H+CAP) for s,d in corners(*TOP)]
    return (low+upper,body,cap),top
def apply(scene):
    root,roof,b=source(scene)
    assert not bpy.data.collections.get(GROUP)
    co=bpy.data.collections.new(GROUP);scene.collection.children.link(co)
    co["来源"]=PHOTO+" ; "+" ; ".join(AIR)
    co["限定"]="实照只见一处永久砖色凸体、浅灰泛水底和灰薄盖；不推设备用途。照片及双期相对屋面估位非测绘，原屋瓦及檐线不动。"
    arrays,_=parts(b)
    for i,(n,vs,matarg) in enumerate(zip(NAMES,arrays,MATS)):
        m=bpy.data.meshes.new(GROUP+" · "+n);m.from_pydata(vs,[],FACES);m.update()
        bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
        o=bpy.data.objects.new(m.name,m);co.objects.link(o);m.materials.append(material(*matarg))
        o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o[TAG]=i+1;o["来源"]=PHOTO
    bpy.context.view_layer.update()
    return check(scene)
def check(scene):
    root,roof,b=source(scene);c=scene.collection.children[GROUP]
    assert len(c.objects)==3
    arrays,top=parts(b)
    obs=[next(o for o in c.objects if o.get(TAG)==i+1) for i in range(3)]
    for o,expected in zip(obs,arrays):
        assert o.parent==root and o.get("来源")==PHOTO and len(o.data.vertices)==8 and len(o.data.polygons)==6
        assert all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,expected))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
    trees=[tree(o) for o in obs];support=0
    # Intersect the actual old tile support from below and the new skirt from
    # above at an interior grid. Its bottom plane follows the roof exactly.
    for i in range(1,6):
        for j in range(1,6):
            s=S-SKIRT[0]/2+SKIRT[0]*i/6;d=D-SKIRT[1]/2+SKIRT[1]*j/6
            z=height(b,s,d)
            bottom=trees[0].ray_cast(pt(s,d,z-.5),UP,2)[0]
            upper=trees[0].ray_cast(pt(s,d,23),-UP,10)[0]
            assert bottom is not None and upper is not None and abs(bottom.z-(z-.035))<.0015 and upper.z>z,(s,d,z,bottom,upper)
            support+=1
    join=0
    for w,l,t0,t1,jz in ((BODY[0],BODY[1],trees[0],trees[1],top),(BODY[0],BODY[1],trees[1],trees[2],top+H)):
        for i in (-.35,0,.35):
            for j in (-.35,0,.35):
                s=S+i*w;d=D+j*l
                h0=t0.ray_cast(pt(s,d,23),-UP,10)[0]
                h1=t1.ray_cast(pt(s,d,jz-.40),UP,.8)[0]
                assert h0 and h1 and abs(h0.z-jz)<.001 and h1.z<=h0.z+.001
                join+=1
    # Outside the exact footprint, no mesh extends into neighboring roof field.
    for s,d in ((S-1.1,D),(S+1.1,D),(S,D-.94),(S,D+.94)):
        assert b.ray_cast(pt(s,d,23),-UP,10)[0]
        assert all(t.ray_cast(pt(s,d,23),-UP,10)[0] is None for t in trees)
    return {"new_meshes":3,"confirmed_roof_projection_count":1,"old_roof_support_rays":support,"component_join_rays":join,"outside_clear_rays":4,"center_local_s_d_m":[S,D],"roof_z_at_center_m":round(height(b,S,D),3),"cap_top_m":round(top+H+CAP,3),"function_unassigned":True}
