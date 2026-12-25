"""Bounded third Summer Plaza entrance verified from the 098/103 school stations."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import mat,obj,Pieces
from refine_b022_court import prism,rectclip,area
from refine_northroad_link import ROWS,clean,level
COL="夏日广场北缘 · 098东北三级石阶"
P="夏广北阶098 · "
STAIR=P+"三级石阶实心连续断面"
BASE=P+"北马路接步闭合基层"
TILES=tuple(P+"浅灰错缝铺石 · "+c for c in ("浅","中","暖"))
SOURCE="098/6664820 l 与独立103/6664815 b；098相机交会与实际原平台边。三阶及近接道，照片估配非测绘。"
A,B=-17.2,-14.05
N0=(-44.1347084,225.6407471);N1=(-6.56386995,226.3370056)
UP=.460
LOW=.072
D1,D2,D3=.10,.68,1.26
H=(UP-LOW)/3
# 3 physical risers incl. short top threshold continuous with old paving.
PROFILE=((0,-.025),(0,UP),(D1,UP),(D1,UP-H),(D2,UP-H),(D2,UP-2*H),(D3,UP-2*H),(D3,-.025))
def edge(x):return N0[1]+(N1[1]-N0[1])*(x-N0[0])/(N1[0]-N0[0])
def road(x):
    for (a,l,_),(b,r,_) in zip(ROWS,ROWS[1:]):
        if a<=x<=b:return l+(r-l)*(x-a)/(b-a)
    raise ValueError(x)
def foot_w(y):
    # West side of the actual existing 1.8 m footway w1046074500,
    # extracted from the mapped vertices (wider than just a centerline).
    if y<=231.256:return -13.202+(.079)*(y-226.307)/(231.256-226.307)
    return -13.123+.121*(y-231.256)/(239.557-231.256)
def foot_intersect(which):
    # Intersect the surveyed-model polygon boundaries, not a guessed
    # rectangle. Iteration converges immediately (both slopes small).
    x=foot_w(228 if which=="south" else 232)
    for _ in range(12):
        y=edge(x)+D3 if which=="south" else road(x)
        x=foot_w(y)
    return (x,y)
def approach():
    # Fill only the missing local strip up to the old footway west edge and
    # exact North Road south edge, without any overlap/replacement of either.
    f=foot_intersect("south");r=foot_intersect("north")
    return [(A,edge(A)+D3),f,(-13.123,231.256),r,(-18.5,road(-18.5))]
def height(s,x,y):
    t=max(0.,min(1.,(y-edge(x)-D3)/(road(x)-edge(x)-D3)))
    z=LOW+(level(s,x)-LOW)*t
    if x>B:
        # Side landing blends gently into the existing .045m footway;
        # at its north termination, return to the road's .063m datum.
        w=max(0,min(1,(x-B)/(foot_w(y)-B)))
        q=max(0,min(1,(y-road(x)+.55)/.55))
        z=z*(1-w)+(.045+(level(s,x)-.045)*q)*w
    return z
def emit(c,n,g,m):
    o=obj(c,n,g.v,g.f,m);o["依据"]=SOURCE
    return o
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
    c["范围"]="仅东北入口照片可辨三级踏步及接北马路局部灰石，不改广场原网格、树位或原东/南阶。两侧花床、活动展板及另一北口未纳入。"
    v=[(x,edge(x)+d,z)for x in (A,B)for d,z in PROFILE]
    n=len(PROFILE);f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
    stone=bpy.data.materials["广场石板 · 主灰"]
    facing=bpy.data.materials["石级立面 · 中灰花岗岩"]
    o=obj(c,STAIR,v,f,stone);o["依据"]=SOURCE
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.materials.append(facing)
    for p in o.data.polygons:p.material_index=0 if p.normal.z>.9 else 1
    g=Pieces();p=approach()
    # Plane top varies with real road edge. Subdivide every tile into a
    # watertight prism; continuous separate foundation avoids seam holes.
    parts=[Pieces()for _ in TILES]
    xmin,xmax=min(x for x,y in p),max(x for x,y in p);ymin,ymax=min(y for x,y in p),max(y for x,y in p)
    for j in range(math.floor(ymin/.31),math.ceil(ymax/.31)):
        y=j*.31;phase=(j%2)*.31
        for i in range(math.floor((xmin-phase)/.62),math.ceil((xmax-phase)/.62)):
            x=i*.62+phase
            q0=clean(rectclip(p,x,x+.62,y,y+.31))
            if q0:prism(q0,lambda x,y:height(s,x,y)-.0032,lambda x,y:-.025,g)
            q=clean(rectclip(p,x+.0015,x+.6185,y+.0015,y+.3085))
            if q:prism(q,lambda x,y:height(s,x,y),lambda x,y:height(s,x,y)-.0031,parts[(i*313+j*557)%3])
    emit(c,BASE,g,mat(BASE,(.34,.34,.33)))
    for n,g,rgb in zip(TILES,parts,((.61,.62,.60),(.55,.57,.56),(.58,.58,.55))):
        emit(c,n,g,mat(n,rgb))
    return c
def check(s):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={STAIR,BASE,*TILES}
    from refine_plaza_surface import COL as FLATCOL, LANDING
    flat=FLATCOL in bpy.data.collections
    active=(LANDING,)if flat else (BASE,*TILES)
    for o in c.objects:
        assert o.type=="MESH" and o.hide_render==bool(flat and o.name in (BASE,*TILES))
        if flat:assert o.hide_viewport==o.hide_render
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
        assert all(len(p.vertices)>=3 for p in o.data.polygons),o.name
    ob=s.objects[STAIR];assert len(ob.data.vertices)==16 and len(ob.data.polygons)==10
    expected=[Vector((x,edge(x)+d,z))for x in (A,B)for d,z in PROFILE]
    assert all((a-b.co).length<.00003 for a,b in zip(expected,ob.data.vertices))
    # actual evaluated ray hits, local solid tread levels and retained plaza.
    bpy.context.window.scene=s; d=bpy.context.evaluated_depsgraph_get()
    def hit(x,y):
        ok,p,_,_,o,_=s.ray_cast(d,Vector((x,y,1.4)),Vector((0,0,-1)));assert ok,(x,y)
        return o.name,p.z
    nr=0
    for i in range(13):
        x=A+.10+(B-A-.20)*i/12
        for off,z in ((.048,UP),(.30,UP-H),(.60,UP-H),(.80,UP-2*H),(1.15,UP-2*H)):
            n,v=hit(x,edge(x)+off);assert n==STAIR and abs(v-z)<.00015,(x,off,n,v,z);nr+=1
        n,v=hit(x,edge(x)-.12);assert n!=STAIR and .425<v<.470,(n,v);nr+=1
        for y in (edge(x)+D3+.045,(edge(x)+D3+road(x))*.5,road(x)-.035):
            n,v=hit(x,y);assert n in active and abs(v-height(s,x,y))<.0041,(x,y,n,v);nr+=1
        n,v=hit(x,road(x)+.035);assert n.startswith("北马路098 · ") and abs(v-level(s,x))<.0035,(x,n,v);nr+=1
        # Horizontal ray from north into face of each riser, not just top probes.
        for off,z in ((D3,LOW+.5*H),(D2,LOW+1.5*H),(D1,LOW+2.5*H)):
            ok,p,_,_,o,_=s.ray_cast(d,Vector((x,edge(x)+off+.025,z)),Vector((0,-1,0)),distance=.05)
            assert ok and o.name==STAIR and abs(p.y-edge(x)-off)<.00015,(x,off,o.name if ok else None,p);nr+=1
    # Direct connection to the retained footway: no exposed bare-ground
    # strip between it and the new pavers. Probe inside both actual meshes.
    join=0
    for i in range(17):
        y=228.0+i*.2; x=foot_w(y)
        for dx in (-.25,-.10,-.020):
            n,v=hit(x+dx,y);assert n in active and abs(v-height(s,x+dx,y))<.0045,(x+dx,y,n,v);nr+=1;join+=1
        for dx in (.020,.10):
            n,v=hit(x+dx,y);assert n=="footway · w1046074500" and abs(v-.045)<.003,(x+dx,y,n,v);nr+=1;join+=1
        n0,z0=hit(x-.02,y);n1,z1=hit(x+.02,y)
        assert abs(z0-z1)<.009,(x,y,z0,z1)
    # No new edge wrap or extra stairs; neighboring unrefined exposed
    # control points remain original objects, and old stairs stay untouched.
    for x in (-20.,-19.,-11.,-9.):
        n,z=hit(x,edge(x)+.45);assert n not in {STAIR,*active},(x,n,z);nr+=1
    return {"objects":len(c.objects),"closed_solids":len(c.objects),"actual_vertical_horizontal_rays":nr,"retained_footway_join_probes":join,"riser_count":3,"model_width_m":B-A,"model_step_rise_m":H,"estimated_not_survey":True}
