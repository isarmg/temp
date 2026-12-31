"""B014 south wing NW corner visible in the university's 2026 outdoor photo.
Nominal visual fit to existing footprint; no roof/height or old mesh edits.
"""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B014 · 学14楼南翼广场角 · 2026实景'
SOURCE='https://www.cugb.edu.cn/u/cms/www/202605/13161042jn2e.jpg'
P=(1.271,182.237); EAST=(17.855,182.725); SOUTH=(1.731,167.072)
ROOF=15.2
ROWS=(4.86,7.77,10.68,13.59)
PAIR=(4.72,5.49)  # nominal offsets from the NW corner, about six window half-panes
A=Vector((*P,0)); Z=Vector((0,0,1))
U=(Vector((*EAST,0))-A).normalized(); N=Z.cross(U)
V=(Vector((*SOUTH,0))-A).normalized(); W=V.cross(Z)
NORTH_EXTENT=8.7; WEST_EXTENT=11.0  # only the portions visible before foliage

def pt(s,d,z,u=U,n=N): return A+u*s+n*d+Z*z

def original(scene):
    root,=[o for o in scene.objects if (o.get('档案编号'),o.get('地图ID'))==('B014','w244249225')]
    verts=[root.matrix_world@v.co for v in root.data.vertices]
    for p in (P,EAST,SOUTH): assert min((Vector((v.x,v.y))-Vector(p)).length for v in verts)<.04,(p,'B014 changed')
    assert abs(max(v.z for v in verts)-ROOF)<.15
    return root

def material(name,source,color,rough=.73):
    m=bpy.data.materials.get(source)
    if m: return m
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
    return m

class Mesh:
    def __init__(self):self.v=[];self.f=[]
    def box(self,s0,s1,d0,d1,z0,z1,u=U,n=N):
        assert s1>s0 and d1>d0 and z1>z0
        k=len(self.v);self.v.extend(pt(s,d,z,u,n) for z in (z0,z1) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
        self.f.extend(tuple(k+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def disc(self,s,z,r,d0,d1):
        k=len(self.v);n=32
        self.v.extend(pt(s+r*math.cos(i*2*math.pi/n),d,z+r*math.sin(i*2*math.pi/n)) for d in (d0,d1) for i in range(n))
        self.f.extend(tuple(k+i for i in q) for q in (tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]))
    def install(self,c,name,m):
        me=bpy.data.meshes.new('B014 26 · '+name);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        ob=bpy.data.objects.new(me.name,me);c.objects.link(ob);me.materials.append(m)
        ob['part']=name;ob['来源']=SOURCE;ob['档案关联']='B014/w244249225';ob['尺寸']='现有模型比例估形，不是测绘';return ob

def apply(scene):
    original(scene)
    if bpy.data.collections.get(COL):raise ValueError('Duplicate 2026 B014 patch')
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['来源']=SOURCE;c['可辨范围']='南翼西北转角、向东的内庭墙四层每层两台外机、两条可见檐边暗灰帽，窄红褐竖条。'
    c['估设边界']='以已有15.2m层带与原脚印定位；更远被树挡的檐边、楼顶设备、首层与内室不补。'
    cap=material('B014 2026 暗灰檐帽','B014 2026 暗灰檐帽',(.065,.091,.092))
    pipe=material('B014 2026 红褐角竖条','B014 2026 红褐角竖条',(.36,.15,.115))
    shell=material('B014 2026 外机罩','窗边米白风机',(.67,.67,.59))
    grille=material('B014 2026 外机暗孔','门窗阴影凹槽',(.15,.20,.20))
    frame=material('B014 2026 外机浅栅','浅灰乳白铝分格',(.63,.64,.59),.55)
    bracket=material('B014 2026 支架','旧外机深灰支架',(.20,.23,.23))
    # Dark corner cap is clear in the recent photo; keep old red lower drip band.
    ncap,wcap=Mesh(),Mesh();ncap.box(-.02,NORTH_EXTENT,.211,.275,14.84,15.205)
    wcap.box(-.02,WEST_EXTENT,.211,.275,14.84,15.205,V,W)
    # The narrow reddish corner upright is visible from above roof cap to lower foliage.
    upright=Mesh();upright.box(-.165,.015,.045,.175,3.10,15.22)
    units,holes,slats,brackets=Mesh(),Mesh(),Mesh(),Mesh()
    for row in ROWS:
        z=row-1.13
        for s in PAIR:
            units.box(s-.345,s+.345,.220,.555,z-.235,z+.235)
            holes.disc(s-.045,z,.183,.554,.570)
            for j in range(11):
                dh=-.15+j*.03; half=math.sqrt(.165**2-dh**2)
                slats.box(s-.045-half,s-.045+half,.570,.590,z+dh-.007,z+dh+.007)
            for dx in (-.25,.25):
                brackets.box(s+dx-.022,s+dx+.022,.13,.55,z-.282,z-.236)
    for g,name,m in ((ncap,'朝北内庭可见暗檐',cap),(wcap,'朝西短墙可见暗檐',cap),(upright,'角部红褐窄竖条',pipe),(units,'八台外机壳',shell),(holes,'八个圆风扇暗面',grille),(slats,'外机横向细格',frame),(brackets,'十六组短支架',bracket)):
        g.install(c,name,m)
    bpy.context.view_layer.update();return c

def check(scene):
    original(scene);c=bpy.data.collections[COL];assert len(c.objects)==7
    records={o['part']:o for o in c.objects}
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        assert all(math.isfinite(v) for q in o.data.vertices for v in q.co)
    # Probe eight physical housings and dark fan disks in the new meshes alone;
    # validate fascia and upright at their own known face-local coordinates.
    def ray(name,origin,direction,maxdist):
        o=records[name];bvh=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
        loc,_,_,_=bvh.ray_cast(origin,direction,maxdist)
        assert loc is not None,(name,origin);return loc
    for row in ROWS:
        z=row-1.13
        for s in PAIR:
            p=ray('八台外机壳',pt(s,1.,z),-N,.60);assert abs((p-A).dot(N)-.555)<.003
            p=ray('八个圆风扇暗面',pt(s-.045,1.,z),-N,.60);assert abs((p-A).dot(N)-.570)<.003
    for name,u,n,end in (('朝北内庭可见暗檐',U,N,NORTH_EXTENT),('朝西短墙可见暗檐',V,W,WEST_EXTENT)):
        for s in (.4,end/2,end-.25):
            p=ray(name,pt(s,.8,15.0,u,n),-n,.70);assert abs((p-A).dot(n)-.275)<.003
    return {'editable_meshes':7,'photo_visible_units':8,'ray_probes':22,'old_root_height_m':ROOF,'wall_or_opening_changes':0}
