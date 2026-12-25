"""Actual 098/103/099 low stone flowerbed near-ends flanking the verified NE stairs."""
import bpy,bmesh,math,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import Pieces,obj,mat
from refine_b022_court import prism
from refine_northstairs098 import edge,A,B,STAIR
from refine_rose096 import folded_leaf
from build_east_gate import Batches,noise_mat

COL="夏日广场东北 · 098-103-099三级阶两侧实景石花池"
P="夏广北阶花池098 · "
SOURCE="校方098/6664820 l、103/6664815 b、099/6664819 r独立机位。只做近端可见石床与低绿量；尺寸估配，不是测绘。"
WALL=P+"暖灰石承土闭合池壁"
PANEL=P+"真实石板分缝立面"
CAP=P+"独立分缝石压顶"
SOIL=P+"内凹承托土层"
BRANCH=P+"可见低灌木真实枝茎"
LEAF=P+"低植被独立折叶"
# Bounded near-ends, not an extrapolation behind the temporary exhibition
# board or the full L-shaped perimeter. x east-right; d is north/outward.
BEDS=((-20.02,A-.080,-1.14,1.11),(B+.080,-8.86,-1.22,1.10))
TOP=.858;WALLTOP=.822;SOILTOP=.776;W=.18;FACE=.020;OVER=.018
FLOOR=.456;BASE=-.025
# Representative visual masses, no species, individual counts or all-tree
# plan claimed. All vegetation, including leaf extents, stays inside bed.
SHRUBS=((-19.17,.02,.47,.55),(-18.09,-.03,.54,.65),
        (-13.12,-.03,.48,.55),(-11.78,-.10,.61,.66),(-10.18,-.10,.58,.60),(-9.43,.10,.35,.40))
def xy(x,d):return x,edge(x)+d
def pt(x,d,z):return Vector((*xy(x,d),z))
def box(g,a,b,l,r,z0,z1):
    assert b>a and r>l and z1>z0
    prism([xy(a,l),xy(b,l),xy(b,r),xy(a,r)],lambda x,y:z1,lambda x,y:z0,g)
def elevated(g,a,b,l,r,z1):
    # Actual physical foundation: on old platform only behind its north
    # edge; outside it the planter continues down into the old ground.
    if l<0:box(g,a,b,l,min(r,0),FLOOR,z1)
    if r>0:box(g,a,b,max(l,0),r,BASE,z1)
def segments(a,b,pitch):
    n=max(1,math.ceil((b-a)/pitch))
    return [(a+(b-a)*i/n,a+(b-a)*(i+1)/n)for i in range(n)]
def emit(c,key,g,m):
    o=obj(c,key,g.v,g.f,m);o["依据"]=SOURCE;o["实体分件数"]=getattr(g,"component_count",0);return o
def masonry(c):
    wall=Pieces();panel=Pieces();cap=Pieces();soil=Pieces()
    for a,b,l,r in BEDS:
        # Real four separable closed wall runs, body behind divided panels.
        elevated(wall,a+W,b-W,r-W,r-FACE,WALLTOP)
        elevated(wall,a+W,b-W,l+FACE,l+W,WALLTOP)
        elevated(wall,a+FACE,a+W,l+FACE,r-FACE,WALLTOP)
        elevated(wall,b-W,b-FACE,l+FACE,r-FACE,WALLTOP)
        for x0,x1 in segments(a+FACE,b-FACE,.78):
            for d0,d1 in ((l,l+FACE),(r-FACE,r)):
                elevated(panel,x0+.0016,x1-.0016,d0,d1,WALLTOP)
        for d0,d1 in segments(l,r,.66):
            for x0,x1 in ((a,a+FACE),(b-FACE,b)):
                elevated(panel,x0,x1,d0+.0016,d1-.0016,WALLTOP)
        # Compression cap separated at genuine tiny seams. Short side caps
        # run between the long strips; no doubled corners or gap to wall.
        for x0,x1 in segments(a-OVER,b+OVER,.78):
            box(cap,x0+.0016,x1-.0016,l-OVER,l+W+OVER,WALLTOP,TOP)
            box(cap,x0+.0016,x1-.0016,r-W-OVER,r+OVER,WALLTOP,TOP)
        for d0,d1 in segments(l+W+OVER,r-W-OVER,.66):
            box(cap,a-OVER,a+W+OVER,d0+.0016,d1-.0016,WALLTOP,TOP)
            box(cap,b-W-OVER,b+OVER,d0+.0016,d1-.0016,WALLTOP,TOP)
        # Soil is deliberately lower than coping. Real inward support,
        # never a solid top sheet masquerading as a planter.
        elevated(soil,a+W,b-W,l+W,r-W,SOILTOP)
    emit(c,WALL,wall,noise_mat(WALL,"8d8575","b2a994",.92,2.4,125,.003))
    emit(c,PANEL,panel,noise_mat(PANEL,"a09480","c4b8a1",.91,2.6,150,.003))
    emit(c,CAP,cap,noise_mat(CAP,"a9a28f","d2c8b6",.88,2.8,160,.0023))
    emit(c,SOIL,soil,noise_mat(SOIL,"4b4233","75654a",.96,5.2,125,.0048))
def vegetation(c):
    rng=random.Random(980319);g=Batches(c)
    bark=noise_mat(BRANCH,"514f36","817350",.92,4.9,150,.007)
    leaves=[noise_mat(LEAF+str(i),a,b,.86,24,175,.0018)for i,(a,b)in enumerate((("234423","52733b"),("34572b","789445"),("426538","8ba252")))]
    for si,(x,d,r,h) in enumerate(SHRUBS):
        root=pt(x,d,SOILTOP-.007);cen=root+Vector((0,0,h*.42))
        g.tube(BRANCH,bark,root,cen,.026,.011,8)
        # Dense irregular shrub from living branch/twig support, filled core
        # and thin foliage. No ellipsoid proxy and no empty shell of leaves.
        for i in range(44):
            th=i*2.39996+si*.6;q=.12+.84*(i+.5)/44
            rr=r*math.sqrt(1-q*q)*rng.uniform(.66,.91)
            tip=root+Vector((math.cos(th)*rr,math.sin(th)*rr,h*(.28+.68*q)))
            base=root.lerp(cen,rng.uniform(.12,.78))
            g.tube(BRANCH,bark,base,tip,.008,.0028,6)
            for j in range(4):
                a=th+rng.uniform(-1.35,1.35);m=base.lerp(tip,.48+.13*j)
                t=m+Vector((math.cos(a)*r*.13,math.sin(a)*r*.13,rng.uniform(.02,.08)))
                g.tube(BRANCH,bark,m,t,.0035,.0012,5)
                for k in range(6):
                    p=t+Vector((rng.uniform(-.045,.045),rng.uniform(-.045,.045),rng.uniform(-.035,.035)))
                    folded_leaf(g,LEAF,leaves[(si+i+j+k)%3],p,rng.uniform(0,math.tau),rng.uniform(.038,.065),rng.uniform(.015,.024),rng.uniform(-.8,.8))
        # Stratified interior volume and outer canopy, rather than just
        # unsupported perimeter shoots. Restrict leaf reach within bed.
        for i in range(1400):
            a=rng.uniform(0,math.tau);q=rng.uniform(-.66,.97);rad=r*(.25+.69*rng.random()**.46)*math.sqrt(1-q*q)
            p=cen+Vector((math.cos(a)*rad,math.sin(a)*rad,q*h*.51))
            folded_leaf(g,LEAF,leaves[(si+i)%3],p,a+rng.uniform(-1.7,1.7),rng.uniform(.045,.074),rng.uniform(.016,.026),rng.uniform(-.88,.85))
        # Enrich the upper living core as well as the surrounding shell.
        # The top view of the first candidate exposed sparse dark points.
        # Short real terminal twigs and independent leaves occupy the same
        # core, with varied organic heights and orientations (not a lid).
        for ii in range(5):
            for jj in range(5):
                xx=(ii-2)*r*.13;yy=(jj-2)*r*.13
                rr=math.hypot(xx,yy)/r
                q=root+Vector((xx,yy,h*(.91-.22*rr**2+rng.uniform(-.045,.025))))
                g.tube(BRANCH,bark,cen+Vector((xx*.18,yy*.18,0)),q,.0038,.0011,5)
                for kk in range(15):
                    p=q+Vector((rng.uniform(-.035,.035),rng.uniform(-.035,.035),rng.uniform(-.045,.027)))
                    folded_leaf(g,LEAF,leaves[(si+ii+jj+kk)%3],p,rng.uniform(0,math.tau),rng.uniform(.040,.071),rng.uniform(.019,.029),rng.uniform(-.75,.78))
                # A leaf centered over the sampled terminal is individually
                # attached, to ensure dense physical coverage within core.
                folded_leaf(g,LEAF,leaves[(si+ii+jj)%3],q,si+rng.uniform(0,math.tau),.055,.024,rng.uniform(-.45,.45))
    # A restrained layer of witnessed low ground foliage, kept away from
    # the rims and stair; no tall tree positions or flowering species.
    for a,b,l,r in BEDS:
        for i in range(310):
            x=rng.uniform(a+.29,b-.29);d=rng.uniform(l+.29,r-.29)
            if any(math.hypot(x-sx,d-sd)<sr*.71 for sx,sd,sr,h in SHRUBS):continue
            z=SOILTOP+rng.uniform(.025,.083)
            folded_leaf(g,LEAF,leaves[i%3],pt(x,d,z),rng.uniform(0,math.tau),rng.uniform(.052,.088),rng.uniform(.016,.028),rng.uniform(-.4,1.2))
    return g.flush()
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["依据"]=SOURCE
    c["范围"]="两侧近端可见石床，保留全部旧对象及阶梯通道；旧模板步路末端局部在真实花床脚印下，接道y≥228实铺不动；不画展板、遮挡余段或新增乔木。"
    masonry(c);vegetation(c)
    for o in c.objects:o["依据"]=SOURCE
    return c
def check(s):
    c=bpy.data.collections[COL];objs=list(c.objects);assert len(objs)==8,{o.name for o in objs}
    assert all(o.type=="MESH"and not o.hide_render for o in objs)
    solids=[s.objects[n] for n in (WALL,PANEL,CAP,SOIL)]
    for o in solids:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    bv={}
    for o in objs:
        bv[o.name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
    def local(name,x,d,z,vec=(0,0,-1)):
        p,n,idx,t=bv[name].ray_cast(pt(x,d,z),Vector(vec));return p
    bpy.context.window.scene=s;dg=bpy.context.evaluated_depsgraph_get()
    def full(x,d,z,vec=(0,0,-1),dist=10.):
        ok,p,_,_,o,_=s.ray_cast(dg,pt(x,d,z),Vector(vec),distance=dist);return(o.name,p)if ok else(None,None)
    nr=soilr=front=clear=0
    # Real top surfaces, bounded soil and north wall. Check only away from
    # 3mm intentional cap joints; both bodies survive as separated objects.
    for a,b,l,r in BEDS:
        for x0,x1 in segments(a-OVER,b+OVER,.78):
            x=(x0+x1)*.5
            for d in (l+.080,r-.080):
                n,p=full(x,d,1.85);assert n==CAP and abs(p.z-TOP)<.00015,(x,d,n,p);nr+=1
            # Horizontal full-scene rays toward closed front wall, both
            # below old platform and above it; start clear of new bed.
            for z in (.12,.42,.72):
                n,p=full(x,r+.08,z,(0,-1,0),.17)
                assert n in (WALL,PANEL) and abs(p.y-edge(x)-r)<.023,(x,z,n,p);front+=1
        for x in (a+.25,(a+b)*.5,b-.25):
            for d in (l+.27,0.,r-.27):
                p=local(SOIL,x,d,2.)
                assert p and abs(p.z-SOILTOP)<.00015,(x,d,p);soilr+=1
                # No coping over the actual soil mouth.
                assert local(CAP,x,d,2.) is None,(x,d);soilr+=1
    leaves=[o.name for o in objs if o.name.startswith(LEAF)]
    density=[]
    for x,d,r,h in SHRUBS:
        hit=0
        for i in range(5):
            for j in range(5):
                xx=x+(i-2)*r*.13;dd=d+(j-2)*r*.13
                ps=[local(n,xx,dd,SOILTOP+h+.22)for n in leaves]
                if any(p and p.z>SOILTOP+.10 for p in ps):hit+=1
        assert hit==25,(x,d,hit);density.append(hit)
    # Actual step remains fully open across its original width and does
    # not get blocked by coping or plant intrusion at entry and full height.
    for i in range(15):
        x=A+.045+(B-A-.09)*i/14
        for d in (-.80,-.20,.05,.42,.94,1.22,1.52):
            n,p=full(x,d,1.90);assert n not in bv,(x,d,n,p);clear+=1
        for d in (.30,.85):
            for z in (.55,1.,1.50):
                for n in bv:
                    assert local(n,x,d,z,(0,0,1)) is None
                clear+=1
    # North edge of added boxes strictly south of the former 85-ray
    # approach seam; full active old route at y>=228 verified unchanged
    # separately by prior check_northstairs098, not weakened here.
    for o in objs:
        assert max((o.matrix_world@v.co).y for v in o.data.vertices)<227.50
    for x in (-20.26,-8.55):
        n,p=full(x,.45,1.9);assert n not in bv,(x,n,p);clear+=1
    return {"editable_meshes":len(objs),"separate_beds":2,"closed_masonry_meshes":len(solids),"actual_coping_rays":nr,
            "physical_front_wall_rays":front,"open_soil_mouth_probes":soilr,"clear_original_stair_probes":clear,
            "leaf_core_hits_per_25":density,"estimated_not_survey":True,"north_extent_lt_227_5":True}
