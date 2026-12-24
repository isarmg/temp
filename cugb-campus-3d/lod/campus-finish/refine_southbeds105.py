"""105/106 independent Summer Plaza south stairs flanking raised stone and trees."""
import math,random,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import Pieces,obj,mat
from refine_b022_court import prism,area
from refine_southspur104 import subtract_convex
from refine_frontage105 import plaza
from refine_rose096 import folded_leaf
from build_east_gate import Batches,noise_mat
COL="夏日广场南缘 · 105-106南阶两侧暖石花床"
P="夏广南阶105 · "
SOURCE="校方105/6664813 f,l与106/6664812 f,r（西转角）、Esri Wayback 34007/41468/49999南缘植被。各尺寸为已有模型估配非测绘，植物为可见群落代表，非现场株数。"
FRONT=P+"暖灰石连续临街挡墙";PANEL=P+"独立错缝石立面";CAP=P+"花床石压顶";ENDS=P+"南阶两端真实短回壁与微凸端柱";SOIL=P+"窄缘可辨土面及根际"
TREE=P+"真实乔木树干分枝";WHITE=P+"树基浅色涂层";LEAF=P+"自然树冠具折叶";SHRUB=P+"圆灌木实际枝条";SHLEAF=P+"圆灌木叶片";HERB=P+"低脉络地被折叶"
BEDS=((-42.88,-29.83,1),(-21.84,-5.52,-1))
FLOOR=.461;SOILTOP=.612;TOP=.675;WALLTOP=.648;LOW=.094
# Preserve both original pergola systems exactly. Bound their physical feet
# from saved scene; exclude them and old vine base from the bounded soil.
FEET=tuple((x-.28,x+.28,164.64,165.16)for x in(-40,-31.7,-15.1))+tuple((x-.39,x+.39,164.87,165.66)for x in(-40.5,-34.1,-21.3,-14.9))
TREES=((-41.66,.32,.16,8.1),(-35.57,.31,.14,8.7),(-19.48,.30,.14,8.4),(-8.1,.52,.18,8.9))
SHRUBS=((-38.4,1.05,.55,.78),(-32.8,1.14,.49,.68),(-18.0,1.1,.52,.72),(-11.4,1.04,.57,.82),(-7.25,1.12,.38,.52))
def xy(x,u):return x,plaza(x)+u
def plan(a,b,l,r):return [xy(a,l),xy(b,l),xy(b,r),xy(a,r)]
def box(g,a,b,l,r,z0,z1):
    assert b>a and r>l and z1>z0
    prism(plan(a,b,l,r),lambda x,y:z1,lambda x,y:z0,g)
def emit(c,n,g,m):
    o=obj(c,n,g.v,g.f,m);o["依据"]=SOURCE;return o
def soil_regions(a,b):
    # only observable near-front root zone, no imaginary far-side perimeter
    regions=[plan(a+.21,b-.21,.145,1.22),plan(a+.21,b-.21,1.22,1.65)]
    for x0,x1,y0,y1 in FEET:
        clip=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        regions=[q for p in regions for q in subtract_convex(p,clip) if abs(area(q))>1e-6]
    return regions
def soil_top(x,y):
    u=y-plaza(x)
    return SOILTOP-(SOILTOP-.464)*max(0,min(1,(u-1.22)/.43))
def ground(c):
    front=Pieces();pan=Pieces();cap=Pieces();ends=Pieces();soil=Pieces()
    for a,b,sg in BEDS:
        # Existing platform is retained. Thin external facing touches its
        # exact sloping south boundary; the upper rim is a true closed stone.
        box(front,a,b,-.018,0,LOW,WALLTOP)
        box(front,a,b,0,.13,FLOOR-.003,WALLTOP)
        n=math.ceil((b-a)/.85)
        for i in range(n):
            l=a+(b-a)*i/n;r=a+(b-a)*(i+1)/n
            box(pan,l+.0017,r-.0017,-.031,-.018,LOW+.003,WALLTOP)
            box(cap,l+.0015,r-.0015,-.037,.145,WALLTOP,TOP)
        # Both stair-facing short walls and projecting terminal pier have 
        # positive spacing from old steps and visibly meet the front rim.
        e=b if sg>0 else a
        l,r=(e-.165,e)if sg>0 else(e,e+.165)
        box(ends,l,r,.13,1.51,FLOOR-.003,TOP)
        l,r=(e-.31,e+.065)if sg>0 else(e-.065,e+.31)
        box(ends,l,r,-.043,.20,LOW,TOP+.018)
        # bounded soil support with actual excluded historical pillar bases
        for p in soil_regions(a,b):
            prism(p,soil_top,lambda x,y:FLOOR-.003,soil)
    emit(c,FRONT,front,noise_mat(FRONT,"8c8170","b0a28b",.92,2.8,123,.003))
    emit(c,PANEL,pan,noise_mat(PANEL,"a69a86","c4b69d",.92,2.8,153,.003))
    emit(c,CAP,cap,noise_mat(CAP,"a79d87","d0c1a5",.88,2.9,155,.0025))
    emit(c,ENDS,ends,noise_mat(ENDS,"9b8d78","c5b79b",.91,2.8,140,.003))
    emit(c,SOIL,soil,noise_mat(SOIL,"514432","77694c",.96,5.1,122,.006))
def vegetation(c):
    rng=random.Random(105721);g=Batches(c)
    bark=noise_mat(TREE,"53463b","81745b",.94,3.4,95,.013);white=noise_mat(WHITE,"aba9a0","d3cfc5",.93,5,110,.003)
    leaves=[noise_mat(LEAF+str(i),a,b,.83,25,170,.002)for i,(a,b)in enumerate((("2c4927","597740"),("365b2b","719448"),("426a31","83a14b")))]
    for ti,(x,u,r,h) in enumerate(TREES):
        x,y=xy(x,u);root=Vector((x,y,SOILTOP-.012));lean=(-1 if ti%2 else 1)
        coat=root+Vector((.018*lean,-.015,.96));mid=root+Vector((.11*lean,-.16,2.45));fork=root+Vector((.22*lean,-.13,3.52))
        g.tube(WHITE,white,root,coat,r,r*.83,12);g.tube(TREE,bark,coat,mid,r*.83,r*.68,12);g.tube(TREE,bark,mid,fork,r*.68,r*.55,11)
        # Real asymmetric multi-leader crown, with off-axis short internodes
        # and dense folded leaves rather than visible ellipsoid proxy balls.
        stems=[]
        for k in range(3):
            a=(k*math.tau/3)+.55*ti+rng.uniform(-.25,.35)
            end=root+Vector((math.cos(a)*rng.uniform(.46,.92),math.sin(a)*rng.uniform(.45,.90)-.15,h*rng.uniform(.74,.89)))
            joint=fork if k!=1 else mid+Vector((0,-.07,.44));bend=joint.lerp(end,.56)+Vector((math.cos(a)*.22,math.sin(a)*.24,0))
            g.tube(TREE,bark,joint,bend,r*.34,r*.21,9);g.tube(TREE,bark,bend,end,r*.21,.013,8);stems.append((joint,bend,end,a))
        for k,(joint,bend,end,a0) in enumerate(stems):
            for i in range(10):
                tval=.24+i*.077+rng.uniform(-.035,.035);q=joint.lerp(bend,tval*2) if tval<.5 else bend.lerp(end,(tval-.5)*2)
                th=a0+(i%2*2-1)*rng.uniform(.48,1.55)+rng.uniform(-.23,.23)
                # Low branches are biased towards outer south so that the
                # old pergola seating and human circulation remain below.
                if q.z<4.25:th=-math.pi/2+rng.uniform(-1.15,1.15)
                length=(2.05-.70*i/10)*rng.uniform(.68,1.24)
                tip=q+Vector((math.cos(th)*length,math.sin(th)*length,rng.uniform(.65,1.16)))
                g.tube(TREE,bark,q,tip,(.041-.019*i/10),.009,8)
                for j in range(8):
                    th2=th+(j%2*2-1)*rng.uniform(.27,1.5);base=q.lerp(tip,.43+j*.067)
                    t=base+Vector((math.cos(th2)*rng.uniform(.30,.76),math.sin(th2)*rng.uniform(.30,.76),rng.uniform(.05,.64)))
                    g.tube(TREE,bark,base,t,.011,.0025,6)
                    for kk in range(83):
                        # Overlapping foliage from each physical twig, not
                        # independent spheres or sparse floating tip clouds.
                        v=t+Vector((rng.gauss(0,.245),rng.gauss(0,.245),rng.gauss(0,.245)))
                        if v.z<3.30:continue
                        folded_leaf(g,LEAF,leaves[(k+i+j+kk)%3],v,rng.uniform(0,math.tau),rng.uniform(.115,.205),rng.uniform(.042,.075),rng.uniform(-.9,.9))
        saved_rng_state=rng.getstate()
        # Fill the naturally inhabited inner crown with connected short
        # living twigs. Looking down should see continuous irregular foliage,
        # not a radially empty ring and not a solid artificial leaf proxy.
        for k,(joint,bend,end,a0) in enumerate(stems):
            for i in range(15):
                q=bend.lerp(end,.18+i*.052)
                th=a0+i*2.39996+rng.uniform(-.38,.38)
                length=rng.uniform(.30,.65)
                tip=q+Vector((math.cos(th)*length,math.sin(th)*length,rng.uniform(.12,.54)))
                g.tube(TREE,bark,q,tip,.013,.0025,6)
                for j in range(108):
                    v=tip+Vector((rng.gauss(0,.23),rng.gauss(0,.23),rng.gauss(0,.24)))
                    folded_leaf(g,LEAF,leaves[(k+i+j)%3],v,rng.uniform(0,math.tau),rng.uniform(.10,.185),rng.uniform(.037,.065),rng.uniform(-.85,.85))
        rng.setstate(saved_rng_state)
    sb=mat(SHRUB,(.21,.18,.10));sh=[noise_mat(SHLEAF+str(i),a,b,.86,25,180,.002)for i,(a,b)in enumerate((("2a4820","5b7636"),("365926","6b8738"),("45652a","829d43")))]
    dark=mat(SHLEAF+"内部叶团",(.08,.145,.033))
    for x,u,r,h in SHRUBS:
        x,y=xy(x,u);root=Vector((x,y,SOILTOP-.01));center=root+Vector((0,0,h*.53))
        g.tube(SHRUB,sb,root,center,.039,.018,8);g.ellipsoid(SHLEAF,dark,x,y,center.z,r*.57,r*.57,h*.29,14,10)
        for i in range(42):
            a=i*2.399963;q=(i+.5)/42;rr=r*math.sqrt(1-q*q)*.88;tip=root+Vector((math.cos(a)*rr,math.sin(a)*rr,h*(.29+.62*q)))
            g.tube(SHRUB,sb,root+Vector((0,0,.08)),tip,.011,.003,6)
        for i in range(1850):
            a=rng.uniform(0,math.tau);q=rng.uniform(-.48,1);rr=r*(.78+.21*rng.random())*math.sqrt(1-q*q);p=(x+rr*math.cos(a),y+rr*math.sin(a),center.z+q*h*.48)
            folded_leaf(g,SHLEAF,sh[i%3],p,a+rng.uniform(-1.4,1.4),rng.uniform(.044,.089),rng.uniform(.017,.028),rng.uniform(-.65,.7))
    turf=[mat(HERB+str(i),rgb)for i,rgb in enumerate(((.105,.18,.035),(.16,.26,.05)))]
    for a,b,_ in BEDS:
        for i in range(850):
            x=rng.uniform(a+.3,b-.3);u=rng.uniform(.25,1.20);x,y=xy(x,u)
            if any(x0-.06<x<x1+.06 and y0-.06<y<y1+.06 for x0,x1,y0,y1 in FEET):continue
            if any(math.hypot(x-tx,y-plaza(tx)-tu)<tr+.05 for tx,tu,tr,h in TREES):continue
            # photographed patchy earth: no fictitious continuous grass mat
            if math.sin(x*2.9+u*7)+math.cos(x*5.1-u*3.1)<.25:continue
            p=Vector((x,y,soil_top(x,y)+.038))
            for j in range(3):folded_leaf(g,HERB,turf[j%2],p+Vector((rng.uniform(-.035,.035),rng.uniform(-.035,.035),rng.uniform(-.014,.024))),rng.uniform(0,math.tau),rng.uniform(.045,.095),rng.uniform(.012,.023),rng.uniform(-.6,.7))
    for o in g.flush():o["依据"]=SOURCE
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE;c["范围"]="可辨南阶两侧暖石挡墙、短回壁、端柱，近缘土带及乔灌木代表；原廊架、广场台阶、105石路均不移动。"
    ground(c);vegetation(c);bpy.context.view_layer.update();return check(s)
def check(s):
    c=bpy.data.collections[COL];dg=bpy.context.evaluated_depsgraph_get();bv={o.name:BVHTree.FromObject(o,dg)for o in c.objects}
    assert all(o.type=="MESH" and o["依据"]==SOURCE for o in c.objects)
    closed=(FRONT,PANEL,CAP,ENDS,SOIL,TREE,WHITE,SHRUB)
    for n in closed:
        bm=bmesh.new();bm.from_mesh(c.objects[n].data);assert all(e.is_manifold for e in bm.edges),n;bm.free()
    def z(n,x,u,h=1.2,d=.8):
        x,y=xy(x,u);q,_,_,_=bv[n].ray_cast(Vector((x,y,h)),Vector((0,0,-1)),d);return None if q is None else q.z
    def hit(x,u,h=1.2,d=1.2):
        x,y=xy(x,u);ok,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,h)),Vector((0,0,-1)),distance=d);return (o.name,p.z)if ok else(None,None)
    n=old=0
    for a,b,sg in BEDS:
        k=math.ceil((b-a)/.85)
        for i in range(k):
            x=a+(b-a)*(i+.5)/k
            assert abs(z(FRONT,x,.055)-WALLTOP)<2e-5 and abs(z(CAP,x,.055)-TOP)<2e-5
            assert abs(z(PANEL,x,-.025)-WALLTOP)<2e-5
            n+=3
        for i in range(1,k):
            x=a+(b-a)*i/k
            assert z(CAP,x,.055) is None and abs(z(FRONT,x,.055)-WALLTOP)<2e-5;n+=2
        e=b if sg>0 else a
        assert abs(z(ENDS,e-sg*.095,.65)-TOP)<2e-5;n+=1
        assert abs(z(ENDS,e-sg*.095,.04)-(TOP+.018))<2e-5;n+=1
        for i in range(22):
            x=a+(b-a)*(i+.5)/22
            for u in (.28,.84,1.38):
                xx,yy=xy(x,u)
                if x<a+.21 or x>b-.21 or any(x0<xx<x1 and y0<yy<y1 for x0,x1,y0,y1 in FEET):continue
                assert abs(z(SOIL,x,u)-soil_top(xx,yy))<2e-5,(x,u,z(SOIL,x,u),soil_top(xx,yy));n+=1
    for x,u,r,h in TREES:
        assert abs(z(SOIL,x,u)-SOILTOP)<2e-5
        assert z(WHITE,x,u,2.2,2)>1.53;n+=2
    # Real top-down leaf hits across each center, not a canopy bbox.
    # The initial preview's exposed core ring hit only 21–35 of 81, despite
    # acceptable eye-level appearance. Require coverage in every center.
    crown_bvs=[v for name,v in bv.items()if name.startswith(LEAF)]
    core_hits=[]
    for x,u,r,h in TREES:
        x,y=xy(x,u);hits=0
        for ix in range(-4,5):
            for iy in range(-4,5):
                v=Vector((x+ix*.12,y+iy*.12,12.5))
                if any(t.ray_cast(v,Vector((0,0,-1)),8.)[0] is not None for t in crown_bvs):hits+=1
        assert hits>=77,(x,hits)
        core_hits.append(hits)
    for x0,x1,y0,y1 in FEET:
        x=(x0+x1)/2;y=(y0+y1)/2
        assert z(SOIL,x,y-plaza(x)) is None;old+=1
    # Clear entire old south stair flight at human-height and adjacent walk.
    for x in (-29.65,-29.3,-28.1,-26.5,-25.2,-23.6,-22.3,-22.03):
        for u in (-1.12,-.8,-.45,-.1,.14,.58):
            k,v=hit(x,u,1.65,1.62);assert k not in bv,(x,u,k,v);old+=1
    for x in (-42,-38,-33,-29,-26,-22,-18,-14,-10,-6):
        for u in (-.11,-.31,-.7,-1.5):
            k,v=hit(x,u,.88,.86);assert k not in bv,(x,u,k,v);old+=1
    return {"editable_meshes":len(c.objects),"closed_meshes":len(closed),"two_actual_stair_flanking_faces":2,"representative_trees_not_inventory":len(TREES),"representative_round_shrubs_not_inventory":len(SHRUBS),"physical_mesh_probes":n,"old_steps_footings_and_road_probes":old,"actual_central_foliage_hits_per_81_rays":core_hits}
