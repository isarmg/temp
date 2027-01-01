"""B064 south wall: visible middle windows and second grey entry, local 2026 evidence."""
GROUP="学1楼 B064 · 南墙中段实景"
PHOTO="https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314449.jpg"
SOUTH=((62.099,202.533),(116.900,203.427))
# Distance west from the SE corner. Photographic fitting, not surveyed.
ROWS=((8.12,(9.5,14.8,17.6,20.5,23.0,28.8)),
      (5.08,(9.5,14.8,17.6,20.5,23.0,28.8)),
      (1.98,(14.8,17.6,20.5,28.8)))
PORTAL=25.7

def apply_b064_south_middle(scene,parent,data):
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_east_pair import attach,materials,window
    from refine_teaching_1 import Front
    b=next(a for a in data["buildings"] if a["archive_code"]=="B064")
    assert b["key"]=="w980542745" and tuple(tuple(a) for a in b["polygon"][0][2:0:-1])==SOUTH
    root=next(o for o in scene.objects if o.get("档案编号")=="B064" and o.get("地图ID")==b["key"])
    f=Front(*SOUTH);assert f.n.y<-.99 and 54.7<f.w<54.9
    c=collection(GROUP,parent)
    c["2026照片"]=PHOTO
    c["范围"]="东南转角向西9.5–28.8m，16可辨窗与第二灰石门套；不补西端遮挡细节。"
    c["尺寸说明"]="照片相对估配，未测绘；门内叶及内部不推断。"
    g=Batches(c);m=materials(noise_mat)
    m["stone"]=noise_mat("学1南门 · 灰石门套","808282","a2a39d",.84,10,157,.003)
    m["shade"]=noise_mat("学1南门 · 暗退入","2c3032","3a4044",.85,10,156,.002)
    for z,xs in ROWS:
        for x in xs:window(f,g,m,f.w-x,z,1.38,1.44)
    u=f.w-PORTAL
    for t in (-1,1):
        f.box(g,"南中第二门 · 灰石侧垛",m["stone"],u+t*1.15,.275,1.52,.52,.42,3.04)
    f.box(g,"南中第二门 · 灰石门楣",m["stone"],u,.275,3.34,2.84,.42,.64)
    # An opaque recessed dark entry representation, not a claim about doors or internal volume.
    # Keep the previous continuous wall/plinth intact behind the new mesh.
    f.box(g,"南中第二门 · 暗退入面",m["shade"],u,.222,1.62,1.82,.026,2.92)
    f.box(g,"南中第二门 · 低门槛",m["stone"],u,.44,.132,2.84,.88,.264)
    attach(g,root)
    return c

def check_b064_south_middle(scene,data=None):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from refine_teaching_1 import Front
    c=bpy.data.collections.get(GROUP)
    assert c is not None
    os=list(c.objects);assert len(os)==9,[(o.name,o.type) for o in os]
    root=next(o for o in scene.objects if o.get("档案编号")=="B064" and o.get("地图ID")=="w980542745")
    assert all(o.parent==root and not o.hide_render for o in os)
    assert all(o.type=="MESH" and o.data.polygons for o in os)
    f=Front(*SOUTH); dg=bpy.context.evaluated_depsgraph_get()
    def ray(x,z,part,negative=False):
        hit,loc,_,_,ob,_=scene.ray_cast(dg,f.p(f.w-x,.95,z),-f.n,distance=1.10)
        assert hit,(x,z)
        if negative:assert ob not in os,(x,z,ob.name)
        else:assert ob in os and part in ob.name,(x,z,part,ob.name)
    for z,xs in ROWS:
        for x in xs:
            ray(x-.30,z+.07,"灰蓝玻璃")
            ray(x-.075,z,"银白竖框")
    for d in (-1.15,1.15):ray(PORTAL+d,1.3,"灰石侧垛")
    ray(PORTAL,2.2,"暗退入面")
    ray(PORTAL,1.46,"暗退入面")
    ray(PORTAL,3.34,"灰石门楣")
    ray(PORTAL,.13,"低门槛")
    for x,z in ((1.2,8.12),(12.1,2.2),(40,8.12),(49,5.08),(25.7,5.08),(25.7,8.12),(9.5,1.98)):
        ray(x,z,"",True)
    # Every vertex must be on the south face and outside the old solid wall envelope.
    for o in os:
        for v in o.data.vertices:
            p=o.matrix_world@v.co;u=(p-f.a).dot(f.v)
            d=(p-f.a).dot(f.n)
            assert 8.65<=f.w-u<=29.65 and -.01<=d<=.89 and -.001<=p.z<=9.1,(o.name,u,d,p.z)
    return {"meshes":len(os),"windows":sum(len(xs) for _,xs in ROWS),"second_entry":1,"scene_rays":45}
