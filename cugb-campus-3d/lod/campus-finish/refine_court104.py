"""B014 west-open courtyard: observed warm small-stone pavement and square tree seat."""
import bpy,bmesh,math,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import mat,obj,Pieces
from refine_b022_court import prism,rectclip,area
from refine_northroad_link import clean
from refine_southspur104 import row,curbtop,WARM
from refine_rose096 import folded_leaf
from build_east_gate import Batches,noise_mat
COL="B014 · 学14楼西开凹庭 | 暖砖与环树座椅"
P="学14凹庭104 · "
SRC="校方104/6664814 b,r，独立103/6664815 l；Esri Wayback 34007、41468、49999。照片及原模型约束估配，非测绘。"
BASE=P+"铺砖闭合基层";BRICK=tuple(P+"暖灰小砖 "+x for x in ("浅色","中灰","暖色"))
RIM=P+"树池灰石开口基座";SOIL=P+"树穴真实露土";WOOD=P+"木条座面与斜靠背";FRAME=P+"座背固定支撑"
TREE=P+"高乔木主干与分枝";FOL=P+"高乔木分层原生阔叶";WHITE=P+"树干近地段"
BARK=P+"墙边下垂绿色枝茎";LEAF=P+"墙边下垂绿叶"
# Wall envelope as read from original B014 footprint, using margin under existing facade.
# Warm pavement joins the exact pre-existing east edge of the western walk;
# all slabs are new, no old mesh is altered or hidden.
SY=182.237;NY=210.775
TX,TY=3.45,207.1;H=.145
def left(y):return row(y)[1]
def right(y):return 17.855+(16.999-17.855)*(y-182.725)/(211.247-182.725)
def south(x):return SY+(182.725-SY)*(x-1.271)/(17.855-1.271)+.07
def north(x):return NY+(211.247-NY)*(x-1.183)/(16.999-1.183)-.09
def top(x,y):return H+(curbtop(left(y),y)-H)*max(0,1-(x-left(y))/.8)
def box(b,l,r,s,n,z0,z1):
    if r>l and n>s and z1>z0:prism([(l,s),(r,s),(r,n),(l,n)],lambda x,y:z1,lambda x,y:z0,b)
def emit(c,n,p,m):
    assert p.v and p.f
    o=obj(c,n,p.v,p.f,m);o["依据"]=SRC;return o
def zones():
    from refine_northroad_link import halfplane
    cuts=[182.25,194.,194.6,195.3,196.7,198.1,198.8,203.02762,210.775,211.247]
    for a,b in zip(cuts,cuts[1:]):
        a=max(a,SY);b=min(b,NY+.42)
        if b<=a:continue
        q=clean([(left(a),a),(right(a)-.12,a),(right(b)-.12,b),(left(b),b)])
        for f in (lambda v:v[1]-south(v[0]),lambda v:north(v[0])-v[1]):q=halfplane(q,f)
        if not q:continue
        # Separately tessellate the old curb-to-courtyard transition, avoiding a
        # hidden diagonal interpolation across the broad warm slab.
        for r in (halfplane(q,lambda v:v[0]-left(v[1])-.8),halfplane(q,lambda v:left(v[1])+.8-v[0])):
            if r and abs(area(r))>1e-6:yield r
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC
    c["范围"]="仅现有B014三面围合院地和104/r实见树基木条座椅、近壁下垂绿量；不新制临时晾衣或车辆。"
    base=Pieces();bs=[Pieces()for _ in BRICK]
    hole=(TX-.40,TX+.40,TY-.40,TY+.40)
    for q in zones():
        l,r=min(x for x,y in q),max(x for x,y in q);a,b=min(y for x,y in q),max(y for x,y in q)
        xx=sorted({l,r,*[x for x in hole[:2]if l<x<r]});yy=sorted({a,b,*[y for y in hole[2:]if a<y<b]})
        for t,u in zip(xx,xx[1:]):
            for v,w in zip(yy,yy[1:]):
                if hole[0]<(t+u)/2<hole[1]and hole[2]<(v+w)/2<hole[3]:continue
                p=clean(rectclip(q,t,u,v,w))
                if not p:continue
                prism(p,lambda x,y:top(x,y)-.0032,lambda x,y:-.024,base)
                for j in range(math.floor(v/.105),math.ceil(w/.105)):
                    ry=j*.105;ph=j%2*.105
                    for i in range(math.floor((t-ph)/.21),math.ceil((u-ph)/.21)):
                        rx=i*.21+ph;qq=clean(rectclip(p,rx+.0012,rx+.2088,ry+.0012,ry+.1038))
                        if qq and abs(area(qq))>1e-7:prism(qq,top,lambda x,y:top(x,y)-.0031,bs[(i*313+j*557)%3])
    emit(c,BASE,base,mat(BASE,(.38,.37,.31)))
    for k,p,old in zip(BRICK,bs,WARM):emit(c,k,p,s.objects[old].data.materials[0])
    ring=Pieces();soil=Pieces();wood=Pieces();frames=Pieces()
    # Open square grey plinth with true interior soil and annular slat bench.
    # Four-sided continuation is a symmetric interpretation, two faces seen.
    for l,r,a,b in ((-1.14,-.40,-1.14,1.14),(.40,1.14,-1.14,1.14),(-.40,.40,-1.14,-.40),(-.40,.40,.40,1.14)):
        box(ring,TX+l,TX+r,TY+a,TY+b,H-.005,H+.43)
    box(soil,TX-.40,TX+.40,TY-.40,TY+.40,-.021,H+.27)
    # Rotate a set of full seat/sloped-back boards around the tree aperture.
    def local(b,u0,u1,v0,v1,z0,z1,angle):
        pts=[(TX+u*math.cos(angle)-v*math.sin(angle),TY+u*math.sin(angle)+v*math.cos(angle))for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
        prism(pts,lambda x,y:z1,lambda x,y:z0,b)
    for k in range(4):
        th=k*math.pi/2
        for i in range(6):
            u=.44+i*.119;local(wood,u,u+.108,-u+.012,u-.012,H+.431,H+.471,th)
        for i in range(4):
            u=.69-i*.052;z=H+.52+i*.108
            local(wood,u,u+.052,-u+.012,u-.012,z,z+.081,th)
        for v in (-.49,.49):
            local(frames,.51,.72,v-.025,v+.025,H+.418,H+.95,th)
    emit(c,RIM,ring,noise_mat(RIM,"70706b","a1a19a",.91,3,140,.002));emit(c,SOIL,soil,mat(SOIL,(.16,.12,.077)))
    emit(c,WOOD,wood,noise_mat(WOOD,"885224","c3894b",.68,7,120,.003));emit(c,FRAME,frames,mat(FRAME,(.20,.13,.07)))
    vegetation(c)
    print("B014 COURT",check(s),flush=True);return c
def vegetation(c):
    g=Batches(c);rng=random.Random(1042026)
    bark=noise_mat(TREE,"5c4940","89745a",.94,4,95,.013);white=noise_mat(WHITE,"655d53","918578",.94,5,110,.004)
    leaves=[noise_mat(FOL+str(i),a,b,.84,24,190,.002)for i,(a,b)in enumerate((("294621","53763c"),("2d4f23","6b8a3d"),("3e652b","789749")))]
    root=Vector((TX,TY,H+.26));coat=root+Vector((.035,-.026,.82));fork=root+Vector((.12,-.12,3.15));crown=root+Vector((.26,-.25,6.45))
    g.tube(WHITE,white,root,coat,.29,.24,14);g.tube(TREE,bark,coat,fork,.24,.19,14);g.tube(TREE,bark,fork,crown,.19,.04,12)
    for i in range(17):
        th=i*2.39996+rng.uniform(-.3,.3);q=fork.lerp(crown,.1+i*.043);reach=2.7*(1-i*.032)
        tip=q+Vector((math.cos(th)*reach,math.sin(th)*reach*.71,rng.uniform(.85,1.65)))
        g.tube(TREE,bark,q,tip,.08,.02,8)
        for j in range(8):
            a=th+rng.uniform(-1.1,1.1);t=tip+Vector((math.cos(a)*rng.uniform(.15,.85),math.sin(a)*rng.uniform(.15,.66),rng.uniform(-.3,.62)))
            g.tube(TREE,bark,tip,t,.024,.005,6)
            for h in range(125):
                p=t+Vector((rng.gauss(0,.32),rng.gauss(0,.29),rng.gauss(0,.31)))
                if p.y>210.2:continue
                folded_leaf(g,FOL,leaves[rng.randrange(3)],p,rng.uniform(0,math.tau),rng.uniform(.085,.165),rng.uniform(.024,.054),rng.uniform(-.8,.9))
    # The two photos show near-wall rounded, draping greenery, not exact tree inventory.
    leaf=[noise_mat(LEAF+str(i),a,b,.87,24,180,.002)for i,(a,b)in enumerate((("34531f","6e9140"),("315326","7c9a40")))]
    sb=mat(BARK,(.20,.16,.09));inner=mat(LEAF+"内层密叶",(0.085,.18,.038))
    for x,y in ((7.5,184.55),(10.7,184.7),(13.8,185.0),(8.1,209.),(11.3,209.05)):
        p=Vector((x,y,H));q=p+Vector((0,0,1.74));g.ellipsoid(LEAF,inner,x,y,1.73+H,1.03,.63,.40,18,12)
        for h in range(1600):
            a=rng.uniform(0,math.tau);z=rng.uniform(-1,1);rr=math.sqrt(1-z*z)*rng.uniform(.78,1.10);v=q+Vector((math.cos(a)*rr*1.32,math.sin(a)*rr*.79,z*.54))
            folded_leaf(g,LEAF,leaf[h%2],v,a+rng.uniform(-1.,1.),rng.uniform(.073,.133),rng.uniform(.024,.048),rng.uniform(-.7,.7))
        g.tube(BARK,sb,p,q,.08,.045,9)
        for j in range(18):
            a=j*2.39996;tip=q+Vector((math.cos(a)*1.23,math.sin(a)*.74,.22))
            g.tube(BARK,sb,q,tip,.018,.005,6)
            for h in range(100):
                aa=rng.uniform(0,math.tau);v=tip+Vector((rng.gauss(0,.18),rng.gauss(0,.15),-rng.random()*.72))
                folded_leaf(g,LEAF,leaf[h%2],v,aa,rng.uniform(.073,.127),rng.uniform(.02,.044),rng.uniform(-.6,.6))
    for o in g.flush():o["依据"]=SRC
def check(s):
    c=bpy.data.collections.get(COL);assert c and c.name in {a.name for a in s.collection.children_recursive}
    from refine_court104_fragments import COL as FCOL,FLOOR
    active=(BASE,FLOOR)if FCOL in bpy.data.collections else (BASE,*BRICK)
    dg=bpy.context.evaluated_depsgraph_get();probes=0
    for x in (2.,4.5,6.2,8.7,11.1,14.2,16.5):
        for y in (183.7,186.7,189.7,192.7,195.7,198.7,201.7,204.7,207.7,209.7):
            if abs(x-TX)<1.3 and abs(y-TY)<1.3:continue
            if x>16.3 and 195.4<y<198.5:continue
            hit,p,n,i,o,m=s.ray_cast(dg,Vector((x,y,.32)),Vector((0,0,-1)));assert hit and o.name in active,(x,y,p,o)
            assert abs(p.z-top(x,y))<.006,(x,y,p.z,top(x,y));probes+=1
    for y in (185,190,195,200,205,209):
        for side in (-.025,.025):
            x=left(y)+side;hit,p,n,i,o,m=s.ray_cast(dg,Vector((x,y,.30)),Vector((0,0,-1)));assert hit and abs(p.z-curbtop(left(y),y))<.014,(x,y,p,o);probes+=1
    for x,y in ((TX-1,TY),(TX+1,TY),(TX,TY-1),(TX,TY+1)):
        hit,p,n,i,o,m=s.ray_cast(dg,Vector((x,y,H+.54)),Vector((0,0,-1)));assert hit and o.name in (WOOD,RIM),(x,y,o);probes+=1
    # old gray stone remains visually and geometrically independent.
    for x,y in ((-2,190),(-2,200),(-2,205)):
        hit,p,n,i,o,m=s.ray_cast(dg,Vector((x,y,.2)),Vector((0,0,-1)));assert hit and o.name.startswith("学14西侧104"),(x,y,o);probes+=1
    hit,p,n,i,o,m=s.ray_cast(dg,Vector((16.5,195.7,.32)),Vector((0,0,-1)));assert hit and o.name=="凹庭入口 · 石门槛" and abs(p.z-.178)<.001;probes+=1
    # Added after visual review: probe physical solid inner foliage and broadened
    # sloping timber back. The former hollow crown is expressly rejected.
    inner=next(o for o in c.objects if any(m.name==LEAF+"内层密叶" for m in o.data.materials))
    bv=BVHTree.FromObject(inner,dg)
    for x,y in ((7.5,184.55),(10.7,184.7),(13.8,185.0),(8.1,209.),(11.3,209.05)):
        for dx,dy in ((0,0),(.40,0),(-.40,0),(0,.38),(0,-.38)):
            p,n,i,d=bv.ray_cast(Vector((x+dx,y+dy,3)),Vector((0,0,-1)))
            assert p is not None and 1.98<p.z<2.40,(x,y,dx,dy,p);probes+=1
    wood=BVHTree.FromObject(s.objects[WOOD],dg)
    for i in range(4):
        a=i*math.pi/2;d=Vector((math.cos(a),math.sin(a),0))
        p,n,j,dist=wood.ray_cast(Vector((TX,TY,H+.56))+d*1.08,-d)
        assert p is not None and .68<math.dist((p.x,p.y),(TX,TY))<.75,(i,p);probes+=1
    closed=0
    for o in c.objects:
        assert o.type=="MESH" and len(o.data.polygons)>0
        if o.name in (BASE,*BRICK,RIM,SOIL,WOOD,FRAME):
            bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free();closed+=1
    return dict(editable_meshes=len(c.objects),closed_meshes=closed,physical_probes=probes,confirmed_tree_seat=1)
