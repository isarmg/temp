"""B015 east landing: two stone planting boxes corroborated from opposite viewpoints."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm10_east113 import ROOT,COL,point,T,N,L,check as old_east
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP="B015 · 学10东阶 · 双石花池"
TAG="学10东阶双石池113"
SOURCE1="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820832/imgs/mobile_r.jpg"
SOURCE2="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820833/imgs/mobile_f.jpg"
RANGES=((2.65,3.94),(7.12,8.41));D0=.29;D1=1.98;BOTTOM=-.021;TOP=.36;WALL=.13
Z=Vector((0,0,1))
MATS={"stone":("暖灰石池",(.48,.43,.33)),"soil":("灰褐植土",(.18,.12,.07)),"leaf":("低位概括植被",(.19,.28,.09))}
def pt(s,d,z):return Vector(point(s,d,z))
def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
def mat(k):
    name=GROUP+" · "+MATS[k][0];m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.diffuse_color=(*MATS[k][1],1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=m.diffuse_color;p.inputs["Roughness"].default_value=.86
    return m
class Batch:
    def __init__(self):self.v=[];self.f=[]
    def box(self,a,b,c,d,e,f):
        k=len(self.v);self.v.extend(pt(s,y,z) for z in (e,f) for s,y in ((a,c),(b,c),(b,d),(a,d)))
        self.f.extend(tuple(k+i for i in q)for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def tuft(self,s,d,z,rx,ry,rz):
        # Coarse low planting mass, not a species or seasonal flower claim.
        k=len(self.v);n=8
        self.v.append(pt(s,d,z-rz))
        self.v.extend(pt(s+rx*math.cos(i*math.tau/n),d+ry*math.sin(i*math.tau/n),z)for i in range(n))
        self.v.append(pt(s,d,z+rz))
        for i in range(n):
            j=1+i;q=1+(i+1)%n
            self.f.extend(((k,k+q,k+j),(k+n+1,k+j,k+q)))
    def install(self,c,n,m,i,j):
        me=bpy.data.meshes.new(n);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        ob=bpy.data.objects.new(n,me);c.objects.link(ob);me.materials.append(m)
        ob[TAG]=True;ob["编号"]=i;ob["部件"]=j;ob["依据"]=SOURCE1+" ; "+SOURCE2
        return ob
def parts(a,b):
    stone=Batch();soil=Batch();leaf=Batch()
    stone.box(a,b,D0,D1,BOTTOM,.055)
    for lo,hi in ((a,a+WALL),(b-WALL,b)):stone.box(lo,hi,D0,D1,.055,TOP)
    for lo,hi in ((D0,D0+WALL),(D1-WALL,D1)):stone.box(a+WALL,b-WALL,lo,hi,.055,TOP)
    soil.box(a+WALL,b-WALL,D0+WALL,D1-WALL,.055,.295)
    for i in range(3):
        for j in range(4):
            x=a+WALL+.16+i*.33+(j%2)*.028;d=D0+WALL+.15+j*.35
            rz=(.085,.12,.10,.14)[(i+j)%4]
            leaf.tuft(x,d,.295+rz*.45,.14,.13,rz)
    return stone,soil,leaf
def apply(scene):
    old_east(scene);assert not bpy.data.collections.get(GROUP)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["来源"]=SOURCE1+" ; "+SOURCE2
    c["限制"]="仅两个固定低石花池和可见绿色植被体块；不建花种/花色/招贴/设施，尺寸按既有台阶估配、非实测。"
    for i,(a,b) in enumerate(RANGES,1):
        for j,(part,k) in enumerate(zip(parts(a,b),("stone","soil","leaf"))):
            part.install(c,f"学10东阶石池 · {i:02d} · {MATS[k][0]}",mat(k),i,j)
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    old=old_east(scene);root=scene.objects[ROOT];step=scene.objects["B015 东端113 · 首层入口宽阶"]
    c=scene.collection.children[GROUP];assert len(c.objects)==6
    ground=scene.objects["OSM 校园地表"];gt=bvh(ground);st=bvh(step)
    sat=scene.objects.get("S2B_50TMK_20260923_0_L2A")
    if sat is not None:assert satellite_overlay(sat)
    support=opening=route=neighbors=join=0
    face=bvh(root)
    for i,(a,b) in enumerate(RANGES,1):
        o=sorted([q for q in c.objects if q["编号"]==i],key=lambda q:q["部件"]);assert len(o)==3
        stone,soil,leaf=map(bvh,o)
        for ob,p in zip(o,parts(a,b)):
            assert ob[TAG] and len(ob.data.vertices)==len(p.v) and all((ob.matrix_world@v.co-q).length<.00008 for v,q in zip(ob.data.vertices,p.v))
            bm=bmesh.new();bm.from_mesh(ob.data)
            try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
            finally:bm.free()
        # Probe actual grade and exact new solid footing from below.
        for s in (a+.07,(a+b)/2,b-.07):
            for d in (D0+.07,(D0+D1)/2,D1-.07):
                g=gt.ray_cast(pt(s,d,.25),-Z,.4)[0];q=stone.ray_cast(pt(s,d,BOTTOM-.04),Z,.1)[0]
                assert g is not None and q is not None and abs(g.z+.02)<.001 and abs(q.z-BOTTOM)<.001
                support+=1
        # Real open-topped cavity, filled with soil below visible stone rim.
        for s in (a+.20,(a+b)/2,b-.20):
            for d in (D0+.2,D1-.2):
                p=pt(s,d,.8);q=stone.ray_cast(p,-Z,1)[0];g=soil.ray_cast(p,-Z,1)[0]
                assert q is not None and g is not None and abs(q.z-.055)<.001 and abs(g.z-.295)<.001
                opening+=1
        for s in (a+.055,b-.055):
            p=pt(s,(D0+D1)/2,.8);q=stone.ray_cast(p,-Z,1)[0];assert q is not None and abs(q.z-TOP)<.001
            join+=1
        for ob in o:
            t=bvh(ob);bounds=[ob.matrix_world@Vector(p)for p in ob.bound_box]
            lo=[min(v[k]for v in bounds)for k in range(3)];hi=[max(v[k]for v in bounds)for k in range(3)]
            for n in scene.objects:
                if n.type!="MESH" or n.get(TAG) or n in (sat,ground) or n.hide_render:continue
                v=[n.matrix_world@Vector(p)for p in n.bound_box]
                if any(max(p[k]for p in v)<lo[k]-.0005 or min(p[k]for p in v)>hi[k]+.0005 for k in range(3)):continue
                q=t.overlap(bvh(n));assert not q,(ob.name,n.name,len(q));neighbors+=1
    # Original centered stair remains entirely clear: its three successive
    # treads still appear at their own heights, no added planting intersects.
    new=[bvh(o)for o in c.objects]
    for s in (4.15,5.50,6.90):
        for d,z in ((.7,.35),(1.65,.24),(1.97,.13)):
            p=pt(s,d,.9);q=st.ray_cast(p,-Z,1)[0];assert q is not None and abs(q.z-z)<.001
            assert all(t.ray_cast(p,-Z,1)[0] is None for t in new);route+=1
    return {"new_meshes":6,"permanent_planters":2,"ground_contact_rays":support,"cavity_soil_rays":opening,"rim_rays":join,"unchanged_stair_access_rays":route,"local_collision_checks":neighbors,"old_east_group":old["objects"],"no_species_claim":True}
