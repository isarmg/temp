"""B014 rear court: four visible four-story groups of shallow metal-colored awnings."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP="B014 · 学14凹庭后墙104 · 可见挑罩"
TAG="B014后墙104实见罩"
PHOTO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820823/imgs/mobile_b.jpg"
PHOTO2="https://swre.cugb.edu.cn/upload/resources/image/2026/03/24/301480.jpeg"
A=Vector((16.999,211.247,0));B=Vector((17.855,182.725,0));L=(B-A).length;UP=Vector((0,0,1));U=(B-A).normalized();N=U.cross(UP)
PITCH=(L-.68)/9
AXES=tuple(.34+(i+.5)*PITCH for i in (4,5,6,7))  # nearest old modeled apertures, not surveyed
ROWS=tuple(1.73+f*2.91 for f in range(1,5))
W=2.15;D0=.083;D1=.58;BACK=.84;FRONT=.60;THICK=.055
MAINMAT="浅灰乳白铝分格"
RIBMATERIAL=GROUP+" · 浅灰横纹"
F=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def pt(s,d,z):return A+U*s+N*d+UP*z
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
def old(scene):
    root,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B014","w244249225")]
    w=[root.matrix_world@v.co for v in root.data.vertices]
    assert all(min((Vector((q.x,q.y,0))-p).length for q in w)<.003 for p in (A,B))
    oldgroup=bpy.data.collections["B014 · 宿舍公开外立面"]
    assert len(oldgroup.all_objects)==49
    x=scene.objects["庭内离散矩形墙窗 · 横扇"];g=scene.objects["庭内离散矩形墙窗 · 玻璃"]
    wall=scene.objects["庭院墙体 · 暖红砖薄壳"]
    assert all(o.parent==root and o in oldgroup.all_objects[:] for o in (x,g,wall))
    return root,oldgroup,x,g,wall
def upper(z,d):return z+BACK+(FRONT-BACK)*(d-D0)/(D1-D0)
def geom(ribs=False):
    v=[];f=[]
    def box(s0,s1,d0,d1,z,th,shift):
        k=len(v)
        v.extend(pt(s,d,upper(z,d)+shift-h) for h in (th,0) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
        f.extend(tuple(i+k for i in q) for q in F)
    for s in AXES:
        for z in ROWS:
            if not ribs:box(s-W/2,s+W/2,D0,D1,z,THICK,0)
            else:
                # Minimal parallel raised seams, only four per confirmed hood.
                for d in (.20,.32,.44,.55):
                    box(s-W/2+.025,s+W/2-.025,d-.012,d+.012,z,.014,.009)
    return v,f
def make(c,name,ribs=False):
    v,f=geom(ribs);m=bpy.data.meshes.new(GROUP+" · "+name);m.from_pydata(v,[],f);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(m.name,m);c.objects.link(o);o[TAG]=2 if ribs else 1;o["档案关联"]="B014/w244249225";o["依据"]=PHOTO+" ; "+PHOTO2
    if ribs:
        ma=bpy.data.materials.get(RIBMATERIAL)
        if not ma:
            ma=bpy.data.materials.new(RIBMATERIAL);ma.diffuse_color=(.48,.51,.49,1);ma.use_nodes=True;p=ma.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=ma.diffuse_color;p.inputs["Roughness"].default_value=.62
    else:ma=bpy.data.materials[MAINMAT]
    m.materials.append(ma);return o
def apply(scene):
    old(scene);assert not bpy.data.collections.get(GROUP)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["来源"]=PHOTO+" ; "+PHOTO2
    c["限定"]="四列、四层直接可辨罩体，按原四个最近窗轴估配，不移窗，不建未知部位；两期照片交叉确认，尺寸非实测。"
    make(c,"16个灰白斜挑罩");make(c,"64处简化横纹",True)
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    root,oldgroup,frame,glass,wall=old(scene);c=scene.collection.children[GROUP];assert len(c.objects)==2
    obs=[next(o for o in c.objects if o.get(TAG)==i+1) for i in range(2)]
    for i,o in enumerate(obs):
        vs,fs=geom(bool(i))
        assert o.parent is None and len(o.data.vertices)==len(vs) and len(o.data.polygons)==len(fs)
        assert all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,vs))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
    ts,tr,tf,tg,tw=map(tree,(*obs,frame,glass,wall))
    supports=window=shade=ribs=clear=0
    for s in AXES:
        for z in ROWS:
            # Exact old upper frame top and middle glass location: no guessed positioning.
            for dx in (-.65,.65):
                h=tf.ray_cast(pt(s+dx,1,z+.68),-N,1.2)
                assert h[0] is not None and .15<h[3]<1.0
                assert abs(h[3]-(1.-.1765))<.003,(s,z,h)
                window+=1
                h=tg.ray_cast(pt(s+dx,1,z),-N,1.2)
                assert h[0] is not None and abs(h[3]-(1.-.1245))<.003
                assert ts.ray_cast(pt(s+dx,1,z),-N,1.2)[0] is None
                window+=1
            # Rear edge embeds within actual original wall skin, ray confirms real support.
            for dx in (-.75,0,.75):
                h=tw.ray_cast(pt(s+dx,1,z+.81),-N,1.3)
                k=ts.ray_cast(pt(s+dx,1,z+.81),-N,1.3)
                assert h[0] and abs(h[3]-(1-.09))<.003 and k[0] and k[3]<h[3]
                supports+=1
            for d in (.16,.36,.52):
                h=ts.ray_cast(pt(s,d,z+1.3),-UP,1.5)
                assert h[0] is not None and abs(h[0].z-upper(z,d))<.002
                shade+=1
            for d in (.20,.32,.44,.55):
                h=tr.ray_cast(pt(s,d,z+1.3),-UP,1.5)
                assert h[0] is not None and abs(h[0].z-(upper(z,d)+.009))<.002
                ribs+=1
    for s in (.34+(3+.5)*PITCH,.34+(8+.5)*PITCH):
        for z in ROWS:
            assert ts.ray_cast(pt(s,.4,z+1.3),-UP,1.5)[0] is None
            clear+=1
    # Actual BVH intersections of new awning skin with all already modeled window
    # detail/AC. Brick skin is the intended attachment; no old window/AC interpenetration.
    tested=0
    for o in oldgroup.all_objects:
        if o.name.startswith(("庭内离散矩形墙窗","庭面可见外机")):
            assert not ts.overlap(tree(o)),("old geometry collision",o.name)
            tested+=1
    return {"new_meshes":2,"observed_hoods":16,"estimated_existing_window_axes_m":[round(s,3) for s in AXES],"actual_old_window_rays":window,"old_wall_support_rays":supports,"hood_surface_rays":shade,"rib_rays":ribs,"unmodeled_axes_clear_rays":clear,"old_mesh_collision_checks":tested,"old_window_relocation":False}
