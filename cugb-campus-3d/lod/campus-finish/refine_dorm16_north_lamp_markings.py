"""B028 west apron: distinct northern globe lamp and visible ground markings."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="学16西庭118l · 北侧双球灯及地面标记"
ROAD="residential · w1478721486"
OLD="学16西庭118 · 双球庭院灯"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCES=(PANO+"63820837/imgs/mobile_l.jpg ; "+PANO+"63820836/imgs/mobile_b.jpg ; "
         "https://www.cugb.edu.cn/u/cms/www/202404/03181608509a.jpg ; "
         "https://www.cugb.edu.cn/u/cms/www/202404/03181642wzbt.jpg")
# Approximate reverse projection from original station estimate (81.7,67.6),
# facing 30 degrees east of north, assumed 1.65 m eye height, 2500 square cube face.
LAMP=(86.79,80.33)
LINES=(((87.37,80.86),(87.03,72.63)),
       ((87.03,72.63),(89.04,72.57)),
       ((90.92,72.57),(91.60,72.56)))
COVERS=((89.35,72.67),(90.47,72.63))
WIDTH=.065
RIM=.36
RED=.315

def material(name,rgb,metal=0,rough=.67):
    ma=bpy.data.materials.new(COL+" · "+name)
    ma.diffuse_color=(*rgb,1);ma.use_nodes=True
    p=ma.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    return ma

class Batch:
    def __init__(self):
        self.v=[];self.f=[]
    def bmesh(self,bm):
        bm.verts.index_update();k=len(self.v)
        self.v.extend(v.co.copy() for v in bm.verts)
        self.f.extend(tuple(k+v.index for v in f.verts) for f in bm.faces)
        bm.free()
    def box(self,p,d):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:v.co=Vector(p)+Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
        self.bmesh(bm)
    def sphere(self,p,r):
        bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=r)
        for v in bm.verts:v.co+=Vector(p)
        self.bmesh(bm)
    def tube(self,a,b,r,segments=16):
        a,b=Vector(a),Vector(b);axis=(b-a).normalized()
        u=axis.cross(Vector((0,1,0)))
        if u.length<.001:u=axis.cross(Vector((1,0,0)))
        u.normalize();v=axis.cross(u).normalized();n=segments;k=len(self.v)
        for p in (a,b):
            self.v.extend(p+r*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n)) for i in range(n))
        self.f.extend([tuple(k+i for i in range(n-1,-1,-1)),
                       tuple(k+n+i for i in range(n)),
                       *[(k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n) for i in range(n)]])
    def strip(self,a,b,z0,z1,w):
        a,b=Vector(a),Vector(b);u=(b-a).normalized()
        n=Vector((-u.y,u.x))*w/2;ring=(a-n,b-n,b+n,a+n);k=len(self.v)
        self.v.extend(Vector((p.x,p.y,z)) for z in (z0,z1) for p in ring)
        self.f.extend(tuple(k+i for i in f) for f in ((0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)))
    def install(self,col,name,mat):
        mesh=bpy.data.meshes.new(COL+" · "+name);mesh.from_pydata(self.v,[],self.f);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        ob=bpy.data.objects.new(mesh.name,mesh);col.objects.link(ob);mesh.materials.append(mat)
        ob["依据"]=SOURCES
        return ob

def footprint_samples():
    x,y=LAMP
    for dx,dy in ((0,0),(-.14,-.13),(-.14,.13),(.14,-.13),(.14,.13)):
        yield x+dx,y+dy
    for a,b in LINES:
        a,b=Vector(a),Vector(b);u=(b-a).normalized();n=Vector((-u.y,u.x))*WIDTH/2
        for j in range(17):
            for sign in (-1,0,1):
                p=a+(b-a)*j/16+n*sign;yield p.x,p.y
    for x,y in COVERS:
        yield x,y
        for i in range(16):
            yield x+RIM*math.cos(i*math.tau/16),y+RIM*math.sin(i*math.tau/16)

def foundation(scene):
    assert any(o.get("档案编号")=="B028" for o in scene.objects)
    road=scene.objects[ROAD]
    old=bpy.data.collections.get(OLD)
    assert old and "灯脚坐标" in old
    oldfoot=Vector(old["灯脚坐标"])
    assert (Vector(LAMP)-oldfoot.to_2d()).length>18
    inv=road.matrix_world.inverted()
    dg=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(road,dg)
    d=inv.to_3x3()@Vector((0,0,-1));hits=[]
    for x,y in footprint_samples():
        p=tree.ray_cast(inv@Vector((x,y,.5)),d,.8)[0]
        assert p is not None,(x,y)
        z=(road.matrix_world@p).z;assert abs(z-.05)<.001,(x,y,z)
        hits.append(z)
    return sum(hits)/len(hits),len(hits),oldfoot

def apply(scene):
    assert bpy.data.collections.get(COL) is None
    z,n,oldfoot=foundation(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["来源"]=SOURCES
    c["北灯足位估配"]=list(LAMP)
    c["旧南灯保持"]=list(oldfoot)
    c["限制"]="仅实见北灯、白色边线及两个红色圆盖表面；不制造车辆、临时摆设、看不清的其余边界或地下功能。位置和尺寸为反投影估配，不是现场测绘。"
    steel=material("深灰金属",(.10,.105,.11),.38)
    white=material("乳白球罩",(.88,.88,.83),0,.38)
    q=Vector((*LAMP,z));base=Batch();post=Batch();cups=Batch();globes=Batch()
    base.box(q+Vector((0,0,.029)),(.28,.25,.058))
    base.box(q+Vector((0,0,.28)),(.14,.12,.48))
    post.tube(q+Vector((0,0,.45)),q+Vector((0,0,2.74)),.042)
    horizontal=Vector((.866,-.5,0))
    for side,h in ((-1,3.04),(1,3.23)):
        def p(u,zz):return q+horizontal*(side*u)+Vector((0,0,zz))
        chain=[p(0,1.90 if side==1 else 2.13),p(.07,2.38),
               p(.12,h-.14),p(.28,h-.35),p(.44,h-.32),p(.49,h-.22)]
        for a,b in zip(chain,chain[1:]):post.tube(a,b,.025)
        for a in chain[1:-1]:post.sphere(a,.025)
        cups.tube(p(.49,h-.22),p(.49,h-.14),.065,20)
        globes.sphere(p(.49,h+.005),.185)
    for b,name,m in ((base,"北灯地脚",steel),(post,"北灯双曲臂",steel),(cups,"北灯球罩座",steel),(globes,"北灯两乳白球罩",white)):
        b.install(c,name,m)

    paint=material("白色地面标线",(.72,.73,.69),0,.90)
    rim=material("圆盖灰金属边",(.26,.25,.24),.30,.88)
    red=material("红色圆盖表面",(.52,.08,.075),0,.85)
    marking=Batch();rims=Batch();discs=Batch()
    # 0.8 mm effective raised mark prevents z-fighting without claiming
    # actual pavement relief. No geometry is cut out of the old slab.
    for a,b in LINES:marking.strip(a,b,z+.0003,z+.0012,WIDTH)
    for x,y in COVERS:
        rims.tube((x,y,z+.0002),(x,y,z+.0030),RIM,48)
        discs.tube((x,y,z+.0030),(x,y,z+.0050),RED,48)
    marking.install(c,"实见白标线",paint);rims.install(c,"红盖浅灰外缘",rim);discs.install(c,"两个红表面圆片",red)
    bpy.context.view_layer.update()
    return c

def check(scene):
    c=scene.collection.children[COL];z,n,oldfoot=foundation(scene)
    assert len(c.objects)==7 and len(c["北灯足位估配"])==2
    assert (Vector(c["旧南灯保持"])-oldfoot).length<.0001
    for o in c.objects:
        assert o.get("依据")==SOURCES and o.type=="MESH"
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
    return {"new_meshes":7,"distinct_north_lamp":1,"two_globes":2,
            "visible_white_segments":3,"red_cover_faces":2,
            "native_paving_support_samples":n,
            "distance_to_existing_south_lamp_m":round((Vector(LAMP)-oldfoot.to_2d()).length,2)}
