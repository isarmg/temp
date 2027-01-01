"""B024 south-facing blue-white school9 plaque; separate from existing west plaque."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP="B024 · 学9南墙113 · 实见蓝白牌"
TAG="学9南墙113楼牌"
PHOTO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820832/imgs/mobile_b.jpg"
CHECK="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820834/imgs/mobile_b.jpg"
A=Vector((51.05,129.634,0));B=Vector((111.681,131.362,0));UP=Vector((0,0,1));U=(B-A).normalized();N=U.cross(UP)
S=2.18;Z=5.875;W=1.48;H=.45
OLD_GROUP="31 · 学9楼 · 主路所见南长墙"
WEST_ROOF="B024 · 学9西北转角 · 楼牌与灰梁"
GLYPHS={
 "学":[[(.18,.92),(.29,.80)],[(.44,.99),(.52,.84)],[(.79,1),(.68,.82)],[(.12,.58),(.12,.75),(.90,.75),(.90,.59)],[(.23,.58),(.77,.58),(.52,.40)],[(.52,.43),(.52,.10),(.45,.06),(.35,.10)],[(.08,.36),(.94,.36)]],
 "9":[[(.19,.67),(.19,.93),(.72,.93),(.81,.82),(.81,.23),(.65,.09),(.35,.04)],[(.81,.55),(.30,.55),(.19,.67)]],
 "楼":[[(.13,.71),(.39,.71)],[(.26,.93),(.26,.11)],[(.29,.60),(.43,.46)],[(.50,.89),(.58,.77)],[(.82,.9),(.76,.78)],[(.47,.73),(.91,.73)],[(.68,.98),(.68,.49)],[(.64,.71),(.46,.52)],[(.71,.71),(.94,.54)],[(.47,.43),(.94,.43)],[(.70,.51),(.58,.27),(.88,.12)],[(.82,.42),(.73,.25),(.57,.11),(.45,.09)]],
}
def pt(s,d,z):return A+U*s+N*d+UP*z
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
def old(scene):
    root,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B024","w312370921")]
    for p in (A,B):assert min((Vector(((root.matrix_world@v.co).x,(root.matrix_world@v.co).y,0))-p).length for v in root.data.vertices)<.003
    group=bpy.data.collections[OLD_GROUP];assert len(group.all_objects)>16
    wall,=[o for o in group.all_objects if o.name.startswith("南面微凸暖砖")]
    assert root==wall.parent and bpy.data.collections.get(WEST_ROOF)
    return root,group,wall
def material(key,rgb):
    prefix=WEST_ROOF+" · "
    exact={"白":"牌面米白","蓝":"校牌深蓝","深":"号牌数字蓝黑"}[key]
    m=bpy.data.materials.get(prefix+exact)
    if m:return m
    n=GROUP+" · "+key;m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=.65
    return m
class Mesh:
    def __init__(self):self.v=[];self.f=[]
    def prism(self,ring,d0,d1):
        n=len(ring);k=len(self.v)
        self.v.extend(pt(s,d,z)for d in (d0,d1)for s,z in ring)
        self.f.extend(tuple(i+k for i in q)for q in [tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))])
    def roundrect(self,s0,s1,z0,z1,r,d0,d1):
        q=[]
        for x,y,ang in ((s1-r,z1-r,0),(s0+r,z1-r,90),(s0+r,z0+r,180),(s1-r,z0+r,270)):
            q.extend((x+r*math.cos(math.radians(ang+90*i/6)),y+r*math.sin(math.radians(ang+90*i/6)))for i in range(7))
        self.prism(q,d0,d1)
    def stroke(self,p0,p1,width,d0,d1):
        a,b=Vector(p0),Vector(p1);u=(b-a).normalized();q=Vector((-u.y,u.x))*width*.5
        self.prism((a-q,b-q,b+q,a+q),d0,d1)
    def glyph(self,ch,s,z,w,h,th,d0,d1):
        for path in GLYPHS[ch]:
            for a,b in zip(path,path[1:]):self.stroke((s+w*a[0],z+h*a[1]),(s+w*b[0],z+h*b[1]),th,d0,d1)
    def ring(self,s,z,r0,r1,d0,d1):
        # A deliberately simplified circular emblem, not a traced or invented seal.
        n=24;k=len(self.v)
        self.v.extend(pt(s+r*math.cos(2*math.pi*i/n),d,z+r*math.sin(2*math.pi*i/n))for d in (d0,d1)for r in (r0,r1)for i in range(n))
        for i in range(n):
            j=(i+1)%n
            self.f.extend(tuple(k+x for x in q)for q in ((i,j,j+n,i+n),(i+2*n,i+3*n,j+3*n,j+2*n),(i,i+2*n,j+2*n,j),(i+n,j+n,j+3*n,i+3*n)))
    def emit(self,c,name,m,index):
        me=bpy.data.meshes.new(GROUP+" · "+name);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(me.name,me);c.objects.link(o);me.materials.append(m)
        o[TAG]=index;o["档案关联"]="B024/w312370921";o["来源"]=PHOTO+" ; "+CHECK;return o
def parts():
    x0,x1=S-W/2,S+W/2;z0,z1=Z-H/2,Z+H/2
    white,blue,letters,num=Mesh(),Mesh(),Mesh(),Mesh()
    white.roundrect(x0,x1,z0,z1,.055,.082,.135)
    blue.roundrect(x0+.016,x1-.318,z0+.022,z1-.022,.058,.135,.153)
    for i,ch in enumerate("学9楼"):
        letters.glyph(ch,x0+.080+i*.215,Z-.023,.205,.195,.018,.153,.163)
    letters.ring(x1-.485,Z+.058,.064,.085,.153,.163)
    num.glyph("9",x1-.29,Z-.17,.235,.338,.035,.135,.148)
    return white,blue,letters,num
def apply(scene):
    old(scene);assert not bpy.data.collections.get(GROUP)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["依据"]=PHOTO+" ; "+CHECK
    c["限制"]="仅南向SW附近实际蓝白学9楼牌，可读中文、大号9和简化圆形图样；不复制模糊小字或精描校徽。独立于旧西面楼牌，原窗梁不动。"
    for m,name,ma,i in zip(parts(),("米白圆角实体牌板","深蓝圆角牌面","学9楼与简化圆环","浅底清晰9号"),(material("白",(.79,.83,.79)),material("蓝",(.06,.17,.34)),material("白",(.79,.83,.79)),material("深",(.035,.067,.094))),range(1,5)):m.emit(c,name,ma,i)
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    root,oldgroup,wall=old(scene);c=scene.collection.children[GROUP];assert len(c.objects)==4
    obs=[next(o for o in c.objects if o.get(TAG)==i+1) for i in range(4)]
    for o,shape in zip(obs,parts()):
        assert o.parent is None and len(o.data.vertices)==len(shape.v) and len(o.data.polygons)==len(shape.f)
        assert all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,shape.v))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
    b,bl,g,n=map(tree,obs);walltree=tree(wall);support=0
    for ds in (-.52,0,.52):
        for dz in (-.15,0,.15):
            orig=pt(S+ds,1,Z+dz)
            r=b.ray_cast(orig,-N,1.2)[0];a=walltree.ray_cast(orig,-N,1.2)[0]
            assert r and a and abs((r-A).dot(N)-.135)<.002 and abs((a-A).dot(N)-.086)<.003
            support+=1
    # Direct checks through the blue and white areas and representative text stroke centers.
    assert bl.ray_cast(pt(S-.30,1,Z-.12),-N,1.2)[0] is not None
    assert bl.ray_cast(pt(S+.62,1,Z),-N,1.2)[0] is None
    r=parts()[2];hits=0
    # Each letter/ring mesh component has a front-facing contour; sample face centers.
    for o,t in ((obs[2],g),(obs[3],n)):
        for f in o.data.polygons:
            if f.normal.dot(N)>.99:
                q=o.matrix_world@f.center
                assert t.ray_cast(q+N*.3,-N,.35)[0] is not None
                hits+=1
    collision=0
    for o in oldgroup.all_objects:
        if o!=wall:
            assert not b.overlap(tree(o)),("plaque intersects visible old geometry",o.name)
            collision+=1
    assert not any(obs[i].get("档案编号") for i in range(4))
    return {"new_meshes":4,"south_plaque_count":1,"existing_west_plaque_preserved":True,"old_wall_support_rays":support,"letter_symbol_rays":hits,"old_south_geometry_collision_checks":collision,"plaque_s_center_m":S,"plaque_z_center_m":Z}
