"""B014 south toe: five observed independent white horizontal-louver enclosures."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm14_south_paving114 import pt,A,B,U,N,L,SLAB,CURB
from refine_dorm14_south_upper114 import original,Shape
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP="B014 · 学14南墙114 · 白色百叶罩"
TAG="学14南墙五白百叶罩"
P1="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820833/imgs/mobile_r.jpg"
P2="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820824/imgs/mobile_r.jpg"
# East to west. All on already-confirmed 14.08m warm paving.
OFFSETS=(2.20,4.65,7.18,10.10,12.58)
W=.79; BACK=.037; FRONT=.535; HEIGHT=.96; BASE=.089; POST=.040
Z=Vector((0,0,1))
MATERIAL="学14南墙 · 米白横百叶外罩"
def mesh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
def material():
    m=bpy.data.materials.get(MATERIAL)
    if m:return m
    m=bpy.data.materials.new(MATERIAL);m.diffuse_color=(.76,.75,.66,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=m.diffuse_color;p.inputs["Roughness"].default_value=.64
    return m
def parts(s):
    frame=Shape();slat=Shape();x0=s-W/2;x1=s+W/2;z0=BASE;z1=BASE+HEIGHT
    # Four independent corner/posts and lower/upper rails. No hidden equipment.
    for a,b in ((x0,x0+POST),(x1-POST,x1)):
        for d,e in ((BACK,BACK+POST),(FRONT-POST,FRONT)):
            frame.box(a,b,d,e,z0,z1)
    for z in (z0,z1-POST):
        frame.box(x0+POST,x1-POST,FRONT-POST,FRONT,z,z+POST)
        for a,b in ((x0,x0+POST),(x1-POST,x1)):
            frame.box(a,b,BACK+POST,FRONT-POST,z,z+POST)
    # Real narrow spaces between 17 horizontal bands on three visible sides.
    for j in range(17):
        z=z0+.060+j*.050
        slat.box(x0+POST,x1-POST,FRONT-.025,FRONT,z,z+.025)
        for a,b in ((x0,x0+.025),(x1-.025,x1)):
            slat.box(a,b,BACK+POST,FRONT-POST,z,z+.025)
    return frame,slat
def piece_name(i,j):return f"学14南墙114白百叶 · {i:02d} · {('边框','横叶')[j]}"
def apply(scene):
    original(scene);assert scene.objects[SLAB] and scene.objects[CURB] and not bpy.data.collections.get(GROUP)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["来源"]=P1+" ; "+P2
    c["限制"]="两相反机位可见5个落地横百叶白罩；按已建步带及可见相对比例估配，未知内部及功能不制作；非测绘。"
    for i,d in enumerate(OFFSETS,1):
        for j,(p,label) in enumerate(zip(parts(L-d),("立柱边框","横百叶条"))):
            o=p.install(c,f"{i:02d} · {label}",material());o.name=piece_name(i,j);o.data.name=o.name;o[TAG]=True;o["编号"]=i;o["部件"]=j;o["依据"]=P1+" ; "+P2
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    root=original(scene);c=scene.collection.children[GROUP];assert len(c.objects)==10
    slab=scene.objects[SLAB];st=mesh(slab);rt=mesh(root)
    sat=scene.objects.get("S2B_50TMK_20260923_0_L2A")
    if sat is not None:assert satellite_overlay(sat)
    counts={"support":0,"slat":0,"slit":0,"wall":0,"window":0,"neighbors":0}
    old_low=[o for o in scene.objects if o.type=="MESH" and o.name.startswith("学14南外墙首层")]
    assert len(old_low)==7,[(o.name)for o in old_low]
    win=next(o for o in old_low if "玻璃" in o.name);wt=mesh(win)
    for i,d in enumerate(OFFSETS,1):
        s=L-d;x0=s-W/2;x1=s+W/2
        objs=sorted([o for o in c.objects if o["编号"]==i],key=lambda o:o["部件"]);assert len(objs)==2
        ft,lt=map(mesh,objs)
        for o,p in zip(objs,parts(s)):
            assert o[TAG] and not o.hide_render and len(o.data.vertices)==len(p.v) and all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,p.v))
            bm=bmesh.new();bm.from_mesh(o.data)
            try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
            finally:bm.free()
        # Four actual post footing points on existing narrow slab.
        for x in (x0+POST/2,x1-POST/2):
            for y in (BACK+POST/2,FRONT-POST/2):
                p=pt(x,y,BASE+.01);floor=st.ray_cast(p,-Z,.20);bottom=ft.ray_cast(pt(x,y,BASE-.05),Z,.1)
                assert floor[0] is not None and bottom[0] is not None
                assert abs(floor[0].z-.09)<.001 and abs(bottom[0].z-BASE)<.001
                counts["support"]+=1
        for j in (0,4,8,12,16):
            z=BASE+.060+j*.050
            for a,v,dir in ((s,FRONT+.3,-N),(x0-.3,(BACK+FRONT)/2,U),(x1+.3,(BACK+FRONT)/2,-U)):
                for h,solid in ((z+.0125,True),(z+.0375,False)):
                    q=lt.ray_cast(pt(a,v,h),dir,.9)[0]
                    assert bool(q is not None)==solid,(i,j,h,solid,q)
                    counts["slat" if solid else "slit"]+=1
        q=rt.ray_cast(pt(s,.9,.6),-N,1.2)
        assert q[0] is not None and abs(q[3]-.9)<.004;counts["wall"]+=1
        if d<6.28:
            p=pt(s,.9,1.91);q=wt.ray_cast(p,-N,1.2)
            assert q[0] is not None and all(t.ray_cast(p,-N,1.2)[0] is None for t in (ft,lt));counts["window"]+=1
        for o in objs:
            bounds=[o.matrix_world@Vector(v)for v in o.bound_box];lo=[min(v[k]for v in bounds)for k in range(3)];hi=[max(v[k]for v in bounds)for k in range(3)]
            t=mesh(o)
            for n in scene.objects:
                if n.type!="MESH" or n.get(TAG) or n in (slab,sat) or n.hide_render:continue
                v=[n.matrix_world@Vector(p)for p in n.bound_box]
                if any(max(p[k]for p in v)<lo[k]-.0005 or min(p[k]for p in v)>hi[k]+.0005 for k in range(3)):continue
                overlap=t.overlap(mesh(n));assert not overlap,(o.name,n.name,len(overlap))
                counts["neighbors"]+=1
    return {"new_meshes":10,"visible_enclosures":5,"horizontal_slats_each_face":17,"existing_paving_contact_rays":counts["support"],"slat_and_actual_gap_rays":[counts["slat"],counts["slit"]],"original_wall_rays":counts["wall"],"unchanged_window_rays":counts["window"],"local_collision_checks":counts["neighbors"],"unknown_interiors_omitted":True}
