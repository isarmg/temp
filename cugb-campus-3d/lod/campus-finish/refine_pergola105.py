"""Correct only the old Summer Plaza southern wisteria pergola, not surveyed."""
import bpy,bmesh,math,random,hashlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_summer_plaza import Geometry,mat,check_bands
from summer_plaza_steps import check as check_steps,SECTIONS
from refine_southbeds105 import FEET
ROOT="夏日广场精化 · 铺装、廊架、植物"
STR="02 · 廊架与长椅"
VEG="03 · 紫藤枝条、叶片和花序"
P="夏广南廊105 · "
MARK="南廊105两段独立纠错"
SOURCE="校方2022-10-31照片 https://www.cugb.edu.cn/u/cms/www/202210/311305316h1n.jpg；校方103/6664815f、105/6664813f,l、106/6664812f,r；Esri Wayback 34007/41468/49999。仅模型估配，非测绘。"
FLOOR=.46
YA,YB=165.25,170.2
BEAM_Z=3.255
# Old native south stairs run -29.7 to -22.0. Preserve outer model envelope;
# no inferred side-return length, exact column inventory, or survey precision.
SEGMENTS={
 "西段":(-41.30,-30.05,(-40.5,-34.1,-31.7)),
 "东段":(-21.45,-12.60,(-21.3,-14.9)),
}
OLD_STRUCT=("方柱足部 · 深石基座","细双柱 · 暖红褐色","承梁处深色连接帽",
 "廊架两根连续纵梁","可编辑排栅横料","廊架局部拉条")
OLD_SEATS=("檐下座椅 · 木板","檐下座椅 · 靠背","檐下座椅 · 石支座","檐下座椅 · 靠背支架")
BASE="承重细柱独立基座"
POST="暗色细方柱"
CAP="承梁连接件"
BEAM="两侧独立纵梁"
CROSS="独立排栅"
TIE="段内拉条"
SEAT="浅灰无靠背长石坐面"
SUP="独立浅石支脚"
VINE="木质老藤有根主茎"
BRANCH="段内受托主藤"
TWIG="连接季生枝与叶轴"
LEAF="密实独立复叶"
PALETTE=((.068,.143,.034),(.10,.203,.044),(.16,.275,.061),(.235,.34,.082))

def name(side,part):return P+side+" · "+part

def freeze_mesh(o,retain):
    vs=[tuple(v.co) for v in o.data.vertices]
    keep=[i for i,v in enumerate(vs) if retain(v)]
    index={i:k for k,i in enumerate(keep)}
    faces=[]
    for f in o.data.polygons:
        flags=[i in index for i in f.vertices]
        assert all(flags) or not any(flags),(o.name,f.index)
        if all(flags):faces.append(tuple(index[i] for i in f.vertices))
    return [vs[i] for i in keep],faces

def signature(v,f):
    return hashlib.sha256(json.dumps([v,f],separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def preserve_north_seats(scol):
    # The old batch included one unrelated northern plaza bench at y=202.2.
    # Preserve that exact submesh, material, transforms and object identity.
    records={}
    for n in OLD_SEATS:
        o=scol.objects[n]
        v,f=freeze_mesh(o,lambda p:p[1]>200)
        assert v and f
        materials=list(o.data.materials)
        o.data.clear_geometry();o.data.from_pydata(v,[],f);o.data.update()
        assert list(o.data.materials)==materials
        assert signature(*freeze_mesh(o,lambda p:p[1]>200))==signature(v,f)
        records[n]=signature(v,f)
    return records

def materials():
    return dict(
      dark=mat(P+"深灰棕细柱",(.106,.090,.068),(.046,.039,.033),13,.003,.86),
      beam=mat(P+"老化暗棕木色梁架",(.185,.122,.071),(.087,.057,.042),11,.006,.84),
      foot=mat(P+"深灰石柱基",(.245,.238,.225),(.151,.151,.145),9,.005,.92),
      cap=mat(P+"低反光深灰连接",(.11,.105,.096),(.052,.052,.048),12,.002,.69),
      seat=mat(P+"冷浅灰石坐面",(.57,.562,.535),(.40,.397,.38),9,.004,.92),
      support=mat(P+"浅灰石支脚",(.63,.61,.575),(.405,.394,.371),9,.004,.92),
      vine=mat(P+"老藤木质褐灰",(.205,.139,.087),(.073,.048,.036),17,.005,.94),
      leaves=[mat(P+"盛夏复叶色阶"+str(i+1),c,tuple(x*.56 for x in c),23,.001,.83) for i,c in enumerate(PALETTE)]
    )

def front_y(x):
    # Existing southern soil has a genuine excluded historical foot hole at
    # x=-31.7, y=164.64..165.16. Add the inner west post entirely inside it;
    # all other south foot centres and their old cutouts are left untouched.
    return 165.025 if x==-31.7 else YA

def base_size(x,y):
    return (.42,.23) if x==-31.7 and y==front_y(x) else (.52,.53)

def benches(side):
    return ((-38.05,3.5),(-33.45,3.2)) if side=="西段" else ((-19.55,2.9),(-15.65,3.2))

def structure(side,a,b,posts,M):
    g=Geometry()
    N=lambda q:name(side,q)
    for x in posts:
        for y in (front_y(x),YB):
            sx,sy=base_size(x,y)
            g.box(N(BASE),M["foot"],x,y,.56,sx,sy,.20)
            for dx in (-.095,.095):
                g.box(N(POST),M["dark"],x+dx,y,1.94,.098,.112,2.56)
            # The west inner foot is 0.225 m forward to respect its existing
            # hole; this actual upper transverse cap reaches the beam row.
            cap_y=(y+YA)/2 if y!=YB else y
            cap_depth=.43 if x==-31.7 and y!=YB else .32
            g.box(N(CAP),M["cap"],x,cap_y,3.19,.31,cap_depth,.10)
    for y in (YA,YB):
        for off in (-.125,.125):
            g.box(N(BEAM),M["beam"],(a+b)/2,y+off,BEAM_Z,b-a,.135,.25)
    n=math.ceil((b-a)/.46)+1
    for i in range(n):
        x=a+.065+i*(b-a-.13)/(n-1)
        g.box(N(CROSS),M["beam"],x,(YA+YB)/2,3.411,.09,YB-YA+.63,.11)
    for y in (166.55,168.88):
        g.box(N(TIE),M["beam"],(a+b)/2,y,3.492,b-a,.075,.07)
    # Representative seating only, not a purported on-site item count.
    for x,l in benches(side):
        for y in (166.48,170.11):
            g.box(N(SEAT),M["seat"],x,y,.912,l,.40,.098)
            count=3
            for i in range(count):
                xx=x-l/2+.24+i*(l-.48)/(count-1)
                g.box(N(SUP),M["support"],xx,y,.661,.18,.32,.402)
    return g

def foliage(side,a,b,posts,M):
    g=Geometry();N=lambda q:name(side,q)
    rng=random.Random(105541 if side=="西段" else 105542)
    vine=M["vine"]
    lo=a-.10 if side=="西段" else a-.17
    hi=b+.10 if side=="东段" else b+.17
    def within(x,y,z):
        return (max(lo+.012,min(hi-.012,x)),max(YA-.51,min(YB+.51,y)),z)
    def stem(key,A,B,r,s,steps=6):
        g.stem(N(key),vine,within(*A),within(*B),r,s,steps)
    # Roots in or beside actual historical foot zones, supported by posts.
    for i,x in enumerate(posts):
        for j,y in enumerate((front_y(x),YB)):
            if (i+j)%2==0:
                prev=(x-.19,y-.08,FLOOR+.10)
                for k in range(1,18):
                    t=k/17
                    cur=(x+.15*math.sin(4.5*math.pi*t+i),y+.12*math.cos(3.8*math.pi*t+j),
                        FLOOR+.1+t*2.95)
                    stem(VINE,prev,cur,.073-.031*t,.069-.031*t,8);prev=cur
                cur=(x,y,3.56)
                stem(VINE,prev,cur,.042,.034)
                for sign in (-1,1):
                    prev=cur
                    for k in range(1,7):
                        xx=max(a+.13,min(b-.13,x+sign*k*.54))
                        end=(xx,y+.14*math.sin(k+i),3.57+.06*math.sin(k*.8+i))
                        stem(BRANCH,prev,end,.037-k*.003,.033-k*.003);prev=end
    # True thin intertwined longitudinal branches laid on the trellis:
    # connect every row to transverse woody supports before leaf shoots.
    rows=[YA+.12+j*(YB-YA-.24)/9 for j in range(10)]
    for j,y in enumerate(rows):
        n=math.ceil((b-a)/.47)
        p=(a+.14,y,3.58+.08*math.sin(j))
        for i in range(1,n+1):
            q=(a+.14+(b-a-.28)*i/n,y+.07*math.sin(i*.78+j),
               3.58+.10*math.sin(i*.62+j))
            stem(BRANCH,p,q,.018,.014);p=q
    for x in posts:
        p=(x,YA,3.59)
        for j,y in enumerate(rows):
            q=(x+.12*math.sin(j*.8),y,3.59+.06*math.sin(j*.9))
            stem(BRANCH,p,q,.025,.019);p=q
        stem(BRANCH,p,(x,YB,3.59),.022,.018)
    # Dense genuine folded compound leaflets. Every shoot starts on a
    # supported row and has its own stalk, leaflet direction and fall.
    # Outer fringe naturally droops; no canopy proxy volume or texture plane.
    nx=math.ceil((b-a-.36)/.28);ny=math.ceil((YB-YA+.18)/.28)
    for i in range(nx):
        x=a+.18+(i+.5)*(b-a-.36)/nx
        for j in range(ny):
            y=YA-.09+(j+.5)*(YB-YA+.18)/ny
            row=min(rows,key=lambda yy:abs(yy-y))
            domain=min(x-a,b-x,y-(YA-.14),(YB+.14)-y)
            fringe=max(0,1-domain/.62)
            h=3.83+.14*math.sin(x*1.4+y*.7)+.07*math.cos(x*2.2-y)
            for k in range(4):
                angle=k*math.pi/2+rng.uniform(-.34,.34)
                start=(x+rng.uniform(-.085,.085),row,3.58)
                # Shoots lean across cell and down along the dense fringe.
                xx=x+rng.uniform(-.10,.10);yy=y+rng.uniform(-.10,.10)
                zz=h+rng.uniform(-.10,.16)-fringe*rng.uniform(.04,.40)
                tip=within(xx+.23*math.cos(angle),yy+.23*math.sin(angle),zz)
                start=within(*start)
                stem(TWIG,start,tip,.006,.0025,5)
                for t in range(8):
                    f=(t+1)/9
                    p=tuple(start[d]*(1-f)+tip[d]*f for d in range(3))
                    theta=angle+(1 if t%2 else -1)*rng.uniform(.83,1.45)
                    size=rng.uniform(.235,.345)
                    # Constrain the entire physical leaf to its actual side
                    # rather than clipping tip geometry across the opening.
                    xx=max(lo+size+.02,min(hi-size-.02,p[0]))
                    yy=max(YA-.30,min(YB+.30,p[1]))
                    z=p[2]-fringe*.13+rng.uniform(-.045,.11)
                    g.leaflet(N(LEAF),rng.choice(M["leaves"]),xx,yy,z,size,theta,rng.uniform(.035,.17)+fringe*.06)
    # The actual school photographs show a rounded, thick overhang, not
    # merely a thin flat green layer on the top of the beams. Keep the
    # already dense core and grow real supported elevated branchlets and
    # asymmetrical hanging tendrils around each independent roof perimeter.
    extra=random.Random(105911 if side=="西段" else 105912)
    def leaf_at(x,y,z,size,theta,drop):
        x=max(lo+size+.02,min(hi-size-.02,x))
        g.leaflet(N(LEAF),extra.choice(M["leaves"]),x,y,z,size,theta,drop)
    nx=math.ceil((b-a-.56)/.48);ny=math.ceil((YB-YA-.44)/.48)
    for i in range(nx):
        x=a+.28+(i+.5)*(b-a-.56)/nx
        for j in range(ny):
            y=YA+.22+(j+.5)*(YB-YA-.44)/ny
            rr=min(rows,key=lambda yy:abs(yy-y))
            crest=4.22+.13*math.sin(x*.75+y*.85)+.10*math.cos(x*1.7-y*.8)
            for k in range(4):
                angle=k*math.pi/2+extra.uniform(-.45,.45)
                start=within(x,rr,3.58)
                elbow=within(x+.11*math.cos(angle),y+.11*math.sin(angle),3.92+extra.uniform(-.09,.09))
                tip=within(x+.31*math.cos(angle),y+.31*math.sin(angle),crest+extra.uniform(-.14,.13))
                stem(TWIG,start,elbow,.010,.006,5);stem(TWIG,elbow,tip,.006,.0025,5)
                for n in range(8):
                    f=(n+1)/9
                    q=[elbow[d]+f*(tip[d]-elbow[d]) for d in range(3)]
                    theta=angle+(1 if n%2 else -1)*extra.uniform(.75,1.65)
                    leaf_at(q[0],q[1],q[2],extra.uniform(.25,.36),theta,extra.uniform(.05,.17))
    perimeter=[]
    for y,dy in ((YA,-1),(YB,1)):
        n=math.ceil((b-a-.44)/.23)
        perimeter.extend((a+.22+(i+.5)*(b-a-.44)/n,y,0,dy) for i in range(n))
    for x,dx in ((a,-1),(b,1)):
        n=math.ceil((YB-YA-.44)/.23)
        perimeter.extend((x,YA+.22+(i+.5)*(YB-YA-.44)/n,dx,0) for i in range(n))
    for x,y,dx,dy in perimeter:
        # Attached to the original top lattice. Uneven fringe lengths and
        # tips hang below the beam, but no crossing of the central stair.
        for k in range(7):
            tx,ty=-dy,dx
            offset=extra.uniform(-.13,.13)
            base=within(x-.06*dx,y-.06*dy,3.66+extra.uniform(-.08,.10))
            elbow=within(x+dx*extra.uniform(.13,.28)+tx*offset,
                         y+dy*extra.uniform(.13,.28)+ty*offset,3.78+extra.uniform(.03,.26))
            down=extra.uniform(.54,.94)
            end=within(x+dx*extra.uniform(.28,.49)+tx*offset,
                       y+dy*extra.uniform(.28,.49)+ty*offset,3.74-down)
            stem(TWIG,base,elbow,.012,.008,5);stem(TWIG,elbow,end,.008,.0025,5)
            angle=math.atan2(dy,dx)
            for n in range(12):
                f=(n+1)/13
                q=[elbow[d]+f*(end[d]-elbow[d]) for d in range(3)]
                theta=angle+(1 if n%2 else -1)*extra.uniform(.6,1.4)
                leaf_at(q[0],q[1],q[2],extra.uniform(.225,.33),theta,extra.uniform(.07,.20))
    return g

def apply(s):
    root=bpy.data.collections[ROOT];scol=root.children[STR];vcol=root.children[VEG]
    assert not root.get(MARK)
    # Original entire construction remains the deterministic source for
    # unrelated planted trees (same old RNG stream). Replace only active
    # southern pergola geometry after all prior refinements and stairs.
    assert set(o.name for o in scol.objects)==set(OLD_STRUCT+OLD_SEATS)
    north=preserve_north_seats(scol)
    for n in OLD_STRUCT:bpy.data.objects.remove(scol.objects[n],do_unlink=True)
    for o in list(vcol.objects):bpy.data.objects.remove(o,do_unlink=True)
    M=materials()
    for side,(a,b,posts) in SEGMENTS.items():
        for o in structure(side,a,b,posts,M).flush(scol)+foliage(side,a,b,posts,M).flush(vcol):
            o["依据"]=SOURCE;o["仅校正"]=MARK
    root[MARK]=SOURCE
    root["北侧未涉及长椅子网格SHA256"]=json.dumps(north,ensure_ascii=False,sort_keys=True)
    bpy.context.view_layer.update()
    return check(s)

def check(s):
    root=bpy.data.collections[ROOT];scol=root.children[STR];vcol=root.children[VEG]
    roof_span=None
    if root.get("红瓦西端实体修缮"):
        import refine_summer_west_roof as actual_roof
        actual_roof.check(s)
        roof_span=actual_roof.is_covered_x
    assert root.get(MARK)==SOURCE and len(root.children)==5
    old_bands=check_bands(root);old_steps=check_steps(root)
    assert not any(n in s.objects for n in OLD_STRUCT)
    assert set(o.name for o in scol.objects if not o.name.startswith(P))==set(OLD_SEATS)
    for n,h in json.loads(root["北侧未涉及长椅子网格SHA256"]).items():
        o=scol.objects[n]
        assert all(v.co.y>200 for v in o.data.vertices)
        assert h==signature(*freeze_mesh(o,lambda p:p[1]>200))
    target=[o for o in (*scol.objects,*vcol.objects) if o.name.startswith(P)]
    assert all(o.type=="MESH" and len(o.data.polygons)>0 and not o.hide_render for o in target)
    db=bpy.context.evaluated_depsgraph_get()
    bvh={o.name:BVHTree.FromObject(o,db) for o in target}
    _,gap_a,gap_b,*_=SECTIONS["南侧"]
    # No vertex anywhere crosses into the documented stair opening.
    for o in target:
        assert o.get("仅校正")==MARK
        x=[(o.matrix_world@v.co).x for v in o.data.vertices]
        if "西段" in o.name:assert max(x)<gap_a,(o.name,max(x))
        else:assert min(x)>gap_b,(o.name,min(x))
    # Native physical rays through both entire pergola roof volumes and
    # actual site approach at multiple human heights (not metadata alone).
    probes=site=0
    for i in range(15):
        x=gap_a+.22+i*(gap_b-gap_a-.44)/14
        for j in range(18):
            y=164.18+j*.39
            for tree in bvh.values():assert tree.ray_cast(Vector((x,y,5.2)),Vector((0,0,-1)),5)[0] is None
            probes+=1
        for z in (.65,1.2,1.8,2.35):
            hit,point,*_=s.ray_cast(db,Vector((x,164.04,z)),Vector((0,1,0)),distance=7.16)
            assert not hit,(x,z,point)
            site+=1
    solid=struct_rays=foot_rays=seat_rays=0;cov={};side_cov={}
    for side,(a,b,posts) in SEGMENTS.items():
        N=lambda q:name(side,q)
        structural=[o for o in scol.objects if o.name.startswith(P+side)]
        for o in structural:
            bm=bmesh.new();bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges),o.name
            bm.free();solid+=1
        beam=bvh[N(BEAM)]
        for i in range(21):
            x=a+.05+(b-a-.10)*i/20
            for y in (YA-.125,YA+.125,YB-.125,YB+.125):
                q,_,_,_=beam.ray_cast(Vector((x,y,4.5)),Vector((0,0,-1)),2.)
                assert q and abs(q.z-(BEAM_Z+.125))<.001
                struct_rays+=1
        for x in posts:
            for y in (front_y(x),YB):
                q,_,_,_=bvh[N(BASE)].ray_cast(Vector((x,y,1.4)),Vector((0,0,-1)),1.)
                assert q and abs(q.z-.66)<.001
                foot_rays+=1
                for dx in (-.095,.095):
                    q,_,_,_=bvh[N(POST)].ray_cast(Vector((x+dx,y,4.)),Vector((0,0,-1)),2.)
                    assert q and abs(q.z-3.22)<.002
                    foot_rays+=1
        for x,l in benches(side):
            for y in (166.48,170.11):
                for xx in (x-l/2+.05,x,x+l/2-.05):
                    q,_,_,_=bvh[N(SEAT)].ray_cast(Vector((xx,y,1.5)),Vector((0,0,-1)),1.)
                    assert q and abs(q.z-.961)<.002
                    seat_rays+=1
        # Physical leaf coverage within the roof core, separate from tall
        # preexisting ginkgo crowns and main beam. Check actual leaf polygons.
        trees=[v for n,v in bvh.items() if n.startswith(N(LEAF))]
        hit=total=0
        for i in range(math.ceil((b-a-.62)/.38)+1):
            for j in range(12):
                x=a+.31+i*(b-a-.62)/math.ceil((b-a-.62)/.38)
                y=YA+.27+j*(YB-YA-.54)/11
                if side=="西段" and roof_span and roof_span(x):continue
                total+=1
                if any(t.ray_cast(Vector((x,y,5.1)),Vector((0,0,-1)),2.9)[0] is not None for t in trees):hit+=1
        assert hit/total>=.90,(side,hit,total)
        cov[side]={"leaf_hits":hit,"leaf_probes":total}
        leafobjs=[o for o in target if o.name.startswith(N(LEAF))]
        zb=[(o.matrix_world@v.co).z for o in leafobjs for v in o.data.vertices]
        assert min(zb)<3.2 and max(zb)>4.15 and max(zb)-min(zb)>1.1
        # True front/back horizontal leaf hits near the beam band validate
        # the new physical hanging fringe, rather than a flat top mask.
        h2=t2=0
        for i in range(math.ceil((b-a-.7)/.38)+1):
            x=a+.35+i*(b-a-.7)/math.ceil((b-a-.7)/.38)
            for y,dy in ((YA-1.05,1),(YB+1.05,-1)):
                for z in (3.30,3.48,3.66,3.84):
                    if side=="西段" and roof_span and roof_span(x):continue
                    t2+=1
                    if any(t.ray_cast(Vector((x,y,z)),Vector((0,dy,0)),1.20)[0] is not None for t in trees):h2+=1
        assert h2/t2>=.78,(side,h2,t2)
        side_cov[side]={"side_leaf_hits":h2,"side_leaf_probes":t2,
                        "model_leaf_vertical_range_m":[round(min(zb),4),round(max(zb),4)]}
    return {"segments":2,"clear_model_stair_span_m":gap_b-gap_a,"target_editable_meshes":len(target),
     "closed_structural_meshes":solid,"clear_vertical_roof_probes":probes,"actual_site_clear_human_height_rays":site,
     "beam_surface_probes":struct_rays,"foot_and_post_probes":foot_rays,"stone_seat_probes":seat_rays,
     "actual_wisteria_leaf_coverage":cov,"actual_hanging_fringe_coverage":side_cov,"untouched_north_bench_submeshes":4,
     "preserved_band_audit":old_bands,"preserved_stair_audit":old_steps}
