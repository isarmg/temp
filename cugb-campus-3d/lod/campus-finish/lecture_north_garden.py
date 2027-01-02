"""B020 north garden: conservative earth, low timber fence and photographed tree groups."""
import bpy,bmesh,math,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches,noise_mat
from refine_teach12_frontage import south as road_south
COL="阶梯教室北园 · 实景木栅与疏林"
GROUND="阶梯教室北园 · 植床"
CURB="阶梯教室北园 · 两段石缘"
FENCE="阶梯教室北园 · 木栅竖片"
RAILS="阶梯教室北园 · 双横木"
OLD="OSM 校园地表"
X0,X1,Y0,Y1=217.6,236.2,256.,263.5
Z=.080
SITES=((235.55,258.4,7.0,2.45),(232.7,261.8,8.1,2.85),(228.5,261.4,7.3,2.60))
SOURCE="校方074/l实见北东角、低木栅及三清晰粗树干；075/l另一站核同一北庭；Esri 49999与12718树冠共识。估配，非测绘。"
def mat(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=.89
    return m
def zprobe(s,x,y,expect,z=None):
    ok,p,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,.60)),Vector((0,0,-1)),distance=.7)
    assert ok and o.name==expect and (z is None or abs(p.z-z)<.0002),(x,y,expect,o.name if o else None,p.z)
def old_protection(s):
    # Do not duplicate real mapped trees even if this module is composed with
    # additional later detail. Read old combined meshes, not nominal bbox only.
    for o in s.objects:
        if o.type!="MESH" or o.hide_render or o.hide_get() or o.name.startswith("阶梯教室北园"):continue
        if not any(k in o.name for k in ("树干","枝干","主干","分叉","树根","乔木")):continue
        a=[o.matrix_world@Vector(p)for p in o.bound_box]
        lo=[min(q[i]for q in a)for i in range(3)];hi=[max(q[i]for q in a)for i in range(3)]
        if hi[2]<1.0 or lo[2]>.8:continue
        for x,y,_,_ in SITES:
            if not(lo[0]-.8<x<hi[0]+.8 and lo[1]-.8<y<hi[1]+.8):continue
            assert not any(q.z<.9 and math.hypot(q.x-x,q.y-y)<.65 for q in (o.matrix_world@v.co for v in o.data.vertices)),(o.name,x,y)
    for x in (218.,221.,224.,227.,230.,233.,235.8):
        for y in (256.3,257.5,259.,260.5,262.,263.2):zprobe(s,x,y,OLD,-.02)
    assert all(Y1+.16<road_south(x)-.35 for x in (X0,220.,230.,X1))
def fence(c):
    g=Batches(c);earth=noise_mat("阶梯教室北园 · 疏绿覆土","51472c","6d7843",.94,4.5,110,.007)
    stone=noise_mat("阶梯教室北园 · 浅石","9b9583","bbb3a0",.91,9,120,.002)
    wood=noise_mat("阶梯教室北园 · 暖褐木栅","8b6236","bb8e51",.92,7,130,.004)
    g.box(GROUND,earth,(X0+X1)/2,(Y0+Y1)/2,(Z-.026)/2,X1-X0,Y1-Y0,Z+.026)
    g.box(CURB,stone,(X0+X1)/2,Y1+.07,.040,X1-X0,.14,.13)
    g.box(CURB,stone,X1+.07,(Y0+Y1+.14)/2,.040,.14,Y1-Y0+.14,.13)
    # Only the two explicitly visible rails: no guessed west/south enclosure.
    n=math.ceil((X1-X0-.08)/.115);e=math.ceil((Y1-Y0-.08)/.115)
    for i in range(n):
        x=X0+.04+(X1-X0-.08)*(i+.5)/n
        g.box(FENCE,wood,x,Y1-.055,Z+.145,.048,.038,.29)
    for i in range(e):
        y=Y0+.04+(Y1-Y0-.08)*(i+.5)/e
        g.box(FENCE,wood,X1-.055,y,Z+.145,.038,.048,.29)
    for zz in (Z+.067,Z+.209):
        g.box(RAILS,wood,(X0+X1)/2,Y1-.078,zz,X1-X0-.04,.032,.045)
        g.box(RAILS,wood,X1-.078,(Y0+Y1)/2,zz,.032,Y1-Y0-.04,.045)
    for o in g.flush():o["依据"]=SOURCE
    return n+e
def tree(c,i,site):
    x,y,h,R=site;g=Batches(c);rng=random.Random(20270102+i*91)
    bark=noise_mat("阶梯教室北园 · 灰褐木皮","4b4136","746553",.88,9,120,.008) if i==1 else bpy.data.materials["阶梯教室北园 · 灰褐木皮"]
    white=bpy.data.materials.get("阶梯教室北园 · 白涂树基")or mat("阶梯教室北园 · 白涂树基",(.72,.70,.65))
    gold=bpy.data.materials.get("阶梯教室北园 · 黄色短标")or mat("阶梯教室北园 · 黄色短标",(.63,.43,.08))
    leafmat=bpy.data.materials.get("阶梯教室北园 · 乔木叶片")or noise_mat("阶梯教室北园 · 乔木叶片","244326","638044",.82,5,100,.001)
    name=f"阶梯教室北园 树{i:02}"
    a=Vector((x,y,Z));up=Vector((0,0,1))
    p=a+Vector((.04,-.025,.74));q=p+up*.12;u=q+Vector((.07,.04,h*.28-.86))
    g.tube(name+" · 白树基",white,a,p,.17,.135,12)
    g.tube(name+" · 黄色标带",gold,p,q,.135,.128,12)
    g.tube(name+" · 分枝树干",bark,q,u,.128,.087,11)
    leaves=[];faces=[]
    def leaf(q):
        ang=rng.uniform(0,math.tau);u=Vector((math.cos(ang),math.sin(ang),rng.uniform(-.35,.35))).normalized()
        v=u.cross(up).normalized();l=rng.uniform(.065,.125);w=l*.54;idx=len(leaves)
        leaves.extend((q-u*l,q+v*w,q+u*l,q-v*w,q+up*.020));faces.extend((idx+j,idx+(j+1)%4,idx+4)for j in range(4))
    for j in range(8):
        ang=j*math.tau/8+rng.uniform(-.15,.15);d=Vector((math.cos(ang),math.sin(ang),0));lat=Vector((-d.y,d.x,0))
        m=u+d*R*.32+up*h*.21;t=u+d*R*rng.uniform(.60,.82)+up*h*rng.uniform(.45,.58)
        g.tube(name+" · 分枝树干",bark,u,m,.068,.038,10);g.tube(name+" · 分枝树干",bark,m,t,.038,.013,9)
        for k in range(7):
            st=m.lerp(t,.2+.76*k/6);en=st+(d*.44+lat*((-1)**k)*.55+up*.38).normalized()*R*rng.uniform(.22,.36)
            g.tube(name+" · 分枝树干",bark,st,en,.013,.004,7)
            for _ in range(50):
                f=rng.random();a0=rng.uniform(0,math.tau);rad=R*rng.uniform(.03,.2)
                leaf(st.lerp(en,f)+Vector((rad*math.cos(a0),rad*math.sin(a0),rng.uniform(-.22,.22))))
    for o in g.flush():o["依据"]=SOURCE;o["根"]=(x,y,Z)
    m=bpy.data.meshes.new(name+" · 枝梢折叶");m.from_pydata(leaves,[],faces);m.update();m.materials.append(leafmat)
    o=bpy.data.objects.new(m.name,m);c.objects.link(o);o["依据"]=SOURCE
def apply(scene,data=None):
    assert COL not in bpy.data.collections;old_protection(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE
    c["木栅竖片数"]=fence(c)
    for i,site in enumerate(SITES,1):tree(c,i,site)
    bpy.context.view_layer.update();return check(scene,data)
def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons])
def check(scene,data=None):
    c=bpy.data.collections[COL];solid=0;leaf_faces=0
    for o in c.objects:
        if o.name.endswith("枝梢折叶"):leaf_faces+=len(o.data.polygons);continue
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        bm.free();solid+=1
    g=scene.objects[GROUND];f=scene.objects[FENCE];n=c["木栅竖片数"]
    assert len(f.data.vertices)==n*8
    # Sample actual garden surfaces away from tree-site trunks, and
    # original asphalt outside the garden.
    count=0
    for x in (218.,221.,224.,227.,230.,233.,235.8):
        for y in (256.3,257.5,259.,260.5,262.,263.2):
            if any(math.hypot(x-a,y-b)<.35 for a,b,_,_ in SITES):continue
            zprobe(scene,x,y,GROUND,Z);count+=1
    for x,y in ((236.5,260.),(217.3,260.),(220.,263.8),(232.,263.8),(229.,255.7)):
        assert bvh(g).ray_cast(Vector((x,y,.6)),Vector((0,0,-1)),.8)[0]is None
    # Individual pickets form real gaps, unlike a single opaque fence.
    q=bvh(f);north=math.ceil((X1-X0-.08)/.115);east=math.ceil((Y1-Y0-.08)/.115)
    for countseg,delta,start,isnorth in ((north,(X1-X0-.08)/north,X0+.04,True),(east,(Y1-Y0-.08)/east,Y0+.04,False)):
        for k in range(2,countseg-1,3):
            h=start+(k+.5)*delta;gap=start+(k+1)*delta
            a=Vector((h,Y1+.18,Z+.255))if isnorth else Vector((X1+.18,h,Z+.255))
            b=Vector((gap,Y1+.18,Z+.255))if isnorth else Vector((X1+.18,gap,Z+.255))
            d=Vector((0,-1,0))if isnorth else Vector((-1,0,0))
            assert q.ray_cast(a,d,.30)[0]is not None and q.ray_cast(b,d,.30)[0]is None
            count+=2
    for i,(x,y,h,R)in enumerate(SITES,1):
        o=scene.objects[f"阶梯教室北园 树{i:02} · 白树基"];b=bvh(o)
        q0=b.ray_cast(Vector((x,y,1.0)),Vector((0,0,-1)),1.2)[0];assert q0 and abs(q0.z-(Z+.74))<.01
        count+=1
    return {"closed_solid_meshes":solid,"visible_leaf_faces":leaf_faces,"wooden_pickets":n,"garden_area_m2":round((X1-X0)*(Y1-Y0),2),"actual_geometry_probes":count,"outside_no_garden_probes":5}
