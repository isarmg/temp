"""B024 SE short face: winter photograph shows a continuous stone foot and gray corner."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_ne_lower084 import root_for,pt,bvh,make_geom,EU,EN,L
GROUP="B024 · 学9东南 · 2025低石脚"
TAG="学9东南2025低部"
PHOTO="https://www.cugb.edu.cn/u/cms/www/202512/15213147qwgh.jpg"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820804/imgs/mobile_f.jpg"
NE="B024 · 学9东北084 · 可见低部"
UPPER="B024 · 学9东短面085 · 可见上层"
PARTS=(
 ("低灰石脚","学9 · 暗灰蓝石脚",(.42,8.92,-.008,.17,-.021,1.28)),
 ("灰石脚压边","学9 · 暗灰蓝石脚",(.42,8.92,-.008,.205,1.28,1.35)),
 ("东南角灰柱下段","学9 · 浅灰框架梁柱",(.06,.42,-.008,.235,-.021,6.72)),
)
Z=Vector((0,0,1))
def prior(scene):
    root=root_for(scene);old=scene.collection.children[NE];up=scene.collection.children[UPPER]
    nc,=[o for o in old.objects if len(o.data.vertices)==16 and o.data.materials[0].name=="学9 · 浅灰框架梁柱"]
    uc,=[o for o in up.objects if "上层灰柱" in o.name]
    assert len(old.objects)==5 and len(up.objects)==6
    return root,nc,uc
def apply(scene):
    root,nc,uc=prior(scene)
    assert bpy.data.collections.get(GROUP) is None
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["来源"]=PHOTO+" ; "+PANO
    c["限制"]="冬季近景可辨连续灰石脚及东南角灰柱；平面范围接续原东北石脚及旧上部轴；非测绘。未复建中央树石遮挡窗、外机、门、高层梁。"
    for k,(label,material,box) in enumerate(PARTS):
        v,f=make_geom("east",[box]);m=bpy.data.meshes.new(GROUP+" · "+label);m.from_pydata(v,[],f);m.update()
        bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
        o=bpy.data.objects.new(m.name,m);c.objects.link(o);m.materials.append(bpy.data.materials[material]);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted()
        o[TAG]=True;o["分件"]=k;o["依据"]=PHOTO
    bpy.context.view_layer.update()
    return check(scene)

def satellite_overlay(o):
    # Exact published 2026 Sentinel reference plane: nonphysical optical
    # overlay at z=.32 above the OSM terrain, transparent shader. Never
    # ignore other surfaces or a changed/misidentified object by name alone.
    assert o.name=="S2B_50TMK_20260923_0_L2A"
    assert o.type=="MESH" and len(o.data.vertices)==4 and len(o.data.polygons)==1
    assert o.get("native_resolution_m")==10 and o.get("acquired_utc")=="2026-09-23T03:16:43.722000Z"
    assert o.get("stac_item")=="https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_50TMK_20260923_0_L2A"
    v=[o.matrix_world@p.co for p in o.data.vertices]
    assert all(abs(p.z-.32)<.0001 for p in v)
    assert abs(max(p.x for p in v)-min(p.x for p in v)-750)<.001 and abs(max(p.y for p in v)-min(p.y for p in v)-570)<.001
    m,=o.data.materials
    assert m.name=="Sentinel-2 真彩色 · 不插值" and m.use_nodes
    assert {n.type for n in m.node_tree.nodes}=={"TEX_IMAGE","EMISSION","MIX_SHADER","OUTPUT_MATERIAL","BSDF_TRANSPARENT"}
    return True

def check(scene):
    root,nc,uc=prior(scene);c=scene.collection.children[GROUP];assert len(c.objects)==3
    root_tree=bvh(root);near_tree=bvh(nc);upper_tree=bvh(uc);counts=0;ground=0;join=0;compared=0
    ground_name="OSM 校园地表"
    sat=scene.objects.get("S2B_50TMK_20260923_0_L2A")
    if sat is not None:assert satellite_overlay(sat)
    ground_obj=scene.objects.get(ground_name)
    if not ground_obj:
        ground_obj,=[o for o in scene.objects if o.name.startswith(ground_name) and o.type=="MESH"]
    gt=bvh(ground_obj)
    for o in c.objects:
        k=o["分件"];label,material,box=PARTS[k];a,b,d0,d1,z0,z1=box
        v,_=make_geom("east",[box]);assert o.parent==root and o[TAG] and not o.hide_render
        assert o.data.materials[0].name==material and len(o.data.vertices)==len(v) and all((o.matrix_world@p.co-q).length<.00008 for p,q in zip(o.data.vertices,v))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
        t=bvh(o)
        for frac in (.08,.27,.5,.73,.92):
            s=a+(b-a)*frac
            for f in (.15,.5,.85):
                p=pt("east",s,.9,z0+(z1-z0)*f);new=t.ray_cast(p,-EN,1.2);old=root_tree.ray_cast(p,-EN,1.2)
                assert new[0] is not None and old[0] is not None
                assert abs(new[3]-(.9-d1))<.003 and abs(old[3]-.9)<.003
                counts+=1
            if k!=1:
                p=pt("east",s,d1*.7,1.0);g=gt.ray_cast(p,-Z,2.)
                assert g[0] is not None and abs(g[0].z-z0)<.003 and z0<=g[0].z,(label,s,g[0])
                bottom=t.ray_cast(pt("east",s,d1*.7,z0-.05),Z,.1)
                assert bottom[0] is not None and abs(bottom[0].z-z0)<.001
                ground+=1
        # Connected seam at east north column; no old geometry is edited.
        if k==2:
            for zz,tree in ((6.719,t),(6.721,upper_tree)):
                q=tree.ray_cast(pt("east",.24,.9,zz),-EN,1.2);assert q[0] is not None and abs(q[3]-(.9-.235))<.003;join+=1
        else:
            z=(z0+z1)/2
            for ss,tree,d in ((8.918,t,d1),(8.922,near_tree,.235)):
                q=tree.ray_cast(pt("east",ss,.9,z),-EN,1.2);assert q[0] is not None and abs(q[3]-(.9-d))<.003;join+=1
        # Only shell and known touching previous column are intended contacts.
        qmin=[min(p[i] for p in v) for i in range(3)];qmax=[max(p[i] for p in v) for i in range(3)]
        for n in scene.objects:
            if n.type!="MESH" or n==root or n.get(TAG) or n in (nc,uc) or n==ground_obj or n==sat or n.hide_render:continue
            if n.name.startswith("B024 · 学9楼 · w312370921 · 示意门窗"):continue
            bounds=[n.matrix_world@Vector(p) for p in n.bound_box]
            if any(max(p[i] for p in bounds)<qmin[i]-.0005 or min(p[i] for p in bounds)>qmax[i]+.0005 for i in range(3)):continue
            hits=t.overlap(bvh(n))
            assert not hits,(label,n.name,len(hits))
            compared+=1
    return {"new_meshes":3,"east_stone_foot_length_m":8.5,"actual_shell_rays":counts,"ground_contact_rays":ground,"existing_column_join_rays":join,"local_collision_checks":compared,"old_windows_untouched":True,"unconfirmed_ac_omitted":True}
