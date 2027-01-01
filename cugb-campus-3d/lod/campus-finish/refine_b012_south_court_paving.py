"""B012 observed south court cream square paving and blue inlaid grid (075/076)."""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm19_south_entry import frame,root_of
from refine_xue19_south_road import WALK_N,mat
GROUP="学19楼 B012 · 南凹庭奶白砖与实见蓝格"
BASE="学19南庭 · 连续灰缝承铺层"
CREAM="学19南庭 · 实体奶白方砖"
BLUE="学19南庭 · 实体浅蓝嵌砖"
U0,U1=-18.4,18.4
V0,V1=6.4,19.8
STEP=.20; GAP=.006
NX,NY=184,67
U_BANDS=(-7.0,.8,8.4)
V_BANDS=(7.6,14.4,18.8)
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_f.jpg"

def supports(scene):
    walk=scene.objects[WALK_N]
    vs=[walk.matrix_world@v.co for v in walk.data.vertices]
    bvh=BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in walk.data.polygons])
    def support(x,y):
        point,_,_,_=bvh.ray_cast(Vector((x,y,.6)),Vector((0,0,-1)),1.0)
        return max(-.020,point.z if point is not None else -.020)
    return support

def mesh(c,name,v,f,mats,indices=None):
    data=bpy.data.meshes.new(name);data.from_pydata(v,[],f);data.update()
    assert not data.validate(verbose=False),name
    for m in mats:data.materials.append(m)
    if indices is not None:
        for p,i in zip(data.polygons,indices):p.material_index=i
    o=bpy.data.objects.new(name,data);c.objects.link(o);o["照片"]=SOURCE;return o

def color(i,j):
    u=U0+(i+.5)*STEP;v=V0+(j+.5)*STEP
    return 1 if min(abs(u-k) for k in U_BANDS)<.201 or min(abs(v-k) for k in V_BANDS)<.201 else 0

def apply_b012_south_court_paving(scene,parent,data=None):
    assert bpy.data.collections.get(GROUP) is None
    f=frame(root_of(scene));s=supports(scene)
    c=bpy.data.collections.new(GROUP);(parent or scene.collection).children.link(c)
    c["范围"]="南凹庭中南部分：37.486m原后墙轴线坐标 u±18.4m，v6.4–19.8m。保留门阶、梯井、架空及既有道路。"
    c["比例"]="原相片相对拟合，不是测绘；名义砖0.2m，蓝带两砖宽；局部高程随既有铺地衔接。"
    c["照片"]=SOURCE
    c["面积m²"]=(U1-U0)*(V1-V0)
    def at(u,v,d):
        p=f.p(u,v,0);p.z=s(p.x,p.y)+d;return p
    N=(NX+1)*(NY+1);verts=[]
    for d in (-.012,.003):
        for j in range(NY+1):
            for i in range(NX+1):verts.append(at(U0+i*STEP,V0+j*STEP,d))
    faces=[]
    row=NX+1
    for j in range(NY):
        for i in range(NX):
            a=j*row+i;b=a+1;c0=a+row;d=c0+1
            faces.extend(((a,b,d,c0),(N+a,N+c0,N+d,N+b)))
    # Boundary walls join the identical grid vertices; mesh is closed.
    border=list(range(NX+1))+[j*row+NX for j in range(1,NY+1)]+[NY*row+i for i in range(NX-1,-1,-1)]+[j*row for j in range(NY-1,0,-1)]
    for a,b in zip(border,border[1:]+border[:1]):faces.append((b,a,N+a,N+b))
    mesh(c,BASE,verts,faces,[mat("学19南庭 · 浅灰细砖缝",(.37,.37,.31))])
    # Physically separate closed tiles, only two mesh objects for editing efficiency.
    # The original facing is preserved; material variation is deterministic rather than copied from a photo.
    materials=([mat("学19南庭 · 奶白方砖",(.73,.72,.61)),mat("学19南庭 · 奶白微暖方砖",(.69,.68,.57)),mat("学19南庭 · 奶白微灰方砖",(.76,.75,.65))],
               [mat("学19南庭 · 浅蓝嵌砖",(.30,.48,.57)),mat("学19南庭 · 浅蓝微灰嵌砖",(.32,.49,.56))])
    groups=[([],[],[]),([],[],[])]
    loops=((0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4))
    for j in range(NY):
        for i in range(NX):
            k=color(i,j);vs,fs,is0=groups[k]
            u=U0+i*STEP;v=V0+j*STEP;e=GAP/2
            q=((u+e,v+e),(u+STEP-e,v+e),(u+STEP-e,v+STEP-e),(u+e,v+STEP-e))
            n=len(vs)
            for dz in (.003,.015):vs.extend(at(a,b,dz) for a,b in q)
            fs.extend(tuple(n+l for l in t) for t in loops)
            shade=(1 if (i*17+j*13)%19 in (1,6) else (2 if not k and (i*11+j*7)%23 in (0,5) else 0))
            is0.extend([shade]*6)
    for k,name in enumerate((CREAM,BLUE)):
        v,fs,idx=groups[k];o=mesh(c,name,v,fs,materials[k],idx);o["独立实体砖数"]=len(v)//8
    return c

def check_b012_south_court_paving(scene,data=None):
    from collections import Counter
    c=bpy.data.collections[GROUP]
    f=frame(root_of(scene));s=supports(scene);dg=bpy.context.evaluated_depsgraph_get()
    assert len(c.objects)==3
    def bvh(o):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
    def closed(o):
        edges=Counter(tuple(sorted((a,b))) for p in o.data.polygons for a,b in zip(p.vertices,list(p.vertices)[1:]+list(p.vertices)[:1]))
        assert set(edges.values())=={2},o.name
    trees={o.name:bvh(o) for o in c.objects}
    for o in c.objects:closed(o)
    ns=[sum(color(i,j)==k for i in range(NX) for j in range(NY)) for k in (0,1)]
    assert [len(c.objects[n].data.vertices)//8 for n in (CREAM,BLUE)]==ns
    def expect(u,v,name,delta):
        p=f.p(u,v,.70);hit,_,ix,_=trees[name].ray_cast(p,Vector((0,0,-1)),.9)
        assert hit is not None and abs(hit.z-s(p.x,p.y)-delta)<.005,(u,v,name,hit)
    # Dense physical tile sample, each 5th row/column (not a flat texture).
    dense=0;actual=0
    for j in range(0,NY,4):
        for i in range(0,NX,4):
            k=color(i,j);u=U0+(i+.5)*STEP;v=V0+(j+.5)*STEP
            name=(CREAM,BLUE)[k];expect(u,v,name,.015);dense+=1
            if i%16==0 and j%12==0:
                p=f.p(u,v,.70);h,loc,_,_,ob,_=scene.ray_cast(dg,p,Vector((0,0,-1)),distance=.9)
                assert h and ob.name==name and abs(loc.z-s(p.x,p.y)-.015)<.005,(u,v,ob.name if h else None,loc)
                actual+=1
    # Exact location of each confirmed blue band has independent real scenes and mesh ray.
    for u,v in [(u,v) for u in U_BANDS for v in (8.3,11.7,16.1,19.3)]+[(u,v) for v in V_BANDS for u in (-16.3,-10.3,-3.3,3.3,12.3,17.3)]:
        p=f.p(u+.04,v+.04,.70)
        h,loc,_,_,ob,_=scene.ray_cast(dg,p,Vector((0,0,-1)),distance=.9)
        assert h and ob.name==BLUE,(u,v,ob.name if h else None,loc)
        actual+=1
    for u,v in ((0,5.9),(-12,5.5),(12,5.5),(0,20.2),(-18.65,12),(18.65,12)):
        p=f.p(u,v,.7)
        assert all(t.ray_cast(p,Vector((0,0,-1)),.9)[0] is None for t in trees.values()),(u,v)
    return {"area_m2":round((U1-U0)*(V1-V0),2),"tiles":ns,"editable_meshes":3,"dense_BVH":dense,"scene_rays":actual,"outside_scope":6}
