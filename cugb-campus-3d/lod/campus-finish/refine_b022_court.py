"""B022 south and east court: bounded grey stone pavement and physical tree-well grilles."""
import math,random,bmesh,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches
from leiyuan_north_walk import mat,obj,Pieces
COL="教工餐厅 B022 · 东南实景石铺面"
PFX="B022东南广场 · "
SOURCE="校方094/6664824 f,b,l,r；097/6664821 l,b,f,r；096/6664822 f,b,l,r；Esri 34007、41468、49999；照片和航影估配，非测绘。"
# Nonoverlapping y bands; left and right x endpoints fitted to visible hard
# surface, preserving the original two lawn islands and the prior door strips.
BANDS=(
(230.5,235.5,35.9,43.0,35.7,43.5),
(235.5,237.8,35.7,43.5,35.3,43.9),
(235.5,237.8,10.6,24.6,10.6,25.4),
(237.8,242.25,10.6,43.9,10.6,44.5),
(242.25,244.90,10.6,44.5,13.5,45.0),
(244.90,245.70,13.5,45.0,32.15,45.1),
(245.70,249.5,32.15,45.1,32.0,45.9),
(249.5,252.8,32.0,45.9,32.1,45.6),
(252.8,254.4,32.1,45.6,36.30,44.7),
(254.4,261.0,36.30,44.7,36.00,44.6),
(261.0,265.6,36.00,44.6,35.80,44.8),
(265.6,271.6,35.80,44.8,35.55,44.1))
TREES=((28.2,239.15,.68,6.8),(31.05,239.45,.68,7.35))
LID=(19.9,240.9,.31)
ROUND=(40.6,263.35,.31)
HOLES=tuple((x-r,x+r,y-r,y+r) for x,y,r,*_ in (*TREES,LID,ROUND))
STRIPES=((18.1,18.39,237.8,242.1),(24.35,24.64,237.8,242.15),
         (32.4,32.69,239.8,243.8),(36.55,44.15,258.2,258.49))
BASE=PFX+"闭合基层"
TILES=tuple(PFX+"实体错缝板 · "+v for v in ("浅灰","中灰","暖灰","深色嵌条"))
FRAME=PFX+"两处树池框"
BARS=PFX+"树池真开缝格栅"
LIDS=PFX+"方检修盖与圆盖"
LIDFRAME=PFX+"圆盖边框与补石"
BARK=PFX+"乔木枝干估形"
WHITE=PFX+"可见白涂树基"
LEAF=PFX+"乔木折叶估量"
def area(p):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))*.5
def clip(p,axis,value,above):
    out=[]
    for a,b in zip(p,p[1:]+p[:1]):
        aa=(a[axis]-value)*(1 if above else -1);bb=(b[axis]-value)*(1 if above else -1)
        if aa>=-1e-9:out.append(a)
        if (aa>1e-9 and bb<-1e-9) or (aa<-1e-9 and bb>1e-9):
            t=(value-a[axis])/(b[axis]-a[axis]);out.append(tuple(a[j]+t*(b[j]-a[j]) for j in (0,1)))
    q=[]
    for a in out:
        if not q or math.dist(a,q[-1])>1e-7:q.append(a)
    if len(q)>1 and math.dist(q[0],q[-1])<1e-7:q.pop()
    return q if len(q)>=3 and abs(area(q))>1e-7 else []
def rectclip(p,l,r,b,t):
    for ax,z,side in ((0,l,True),(0,r,False),(1,b,True),(1,t,False)):
        if not p:break
        p=clip(p,ax,z,side)
    return p
def pieces():
    # Every hole and stripe divides the band, producing actual nonoverlap
    # and preserving uninterrupted oriented paved faces, not painted stripes.
    out=[]
    for y0,y1,l0,r0,l1,r1 in BANDS:
        p=[(l0,y0),(r0,y0),(r1,y1),(l1,y1)]
        ys=sorted({y0,y1,*[q for q in (231.5,270.6) if y0<q<y1],*[y for box in HOLES+STRIPES for y in box[2:] if y0<y<y1]})
        for b,t in zip(ys,ys[1:]):
            m=(b+t)*.5;active=[q for q in HOLES+STRIPES if q[2]<m<q[3]]
            xx=sorted({min(l0,l1),max(r0,r1),*[x for q in active for x in q[:2] if min(l0,l1)<x<max(r0,r1)]})
            for l,r in zip(xx,xx[1:]):
                u=(l+r)*.5
                if any(q[0]<u<q[1] and q[2]<m<q[3] for q in HOLES):continue
                poly=rectclip(p,l,r,b,t)
                if poly:out.append((poly,any(q[0]<u<q[1] and q[2]<m<q[3] for q in STRIPES)))
    return out
def surface(x,y):
    # Tube-old road top exact at both bounded approaches. Interior tiles
    # stay below existing .066m apron and .09m door-path/readback controls.
    return .0522+.0108*max(0,min(1,(y-230.5)/1.0,(271.6-y)/1.0))
def prism(p,top,base,batches):
    if area(p)<0:p=p[::-1]
    n=len(p);v=[(x,y,base(x,y)) for x,y in p]+[(x,y,top(x,y)) for x,y in p]
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    batches.add(v,f);batches.component_count=getattr(batches,"component_count",0)+1
def block(b,l,r,y0,y1,z0,z1):
    prism([(l,y0),(r,y0),(r,y1),(l,y1)],lambda x,y:z1,lambda x,y:z0,b)
def emit(c,name,b,m):
    assert b.v and b.f
    o=obj(c,name,b.v,b.f,m);o["依据"]=SOURCE;o["实体件数"]=getattr(b,"component_count",0);return o
def pave(c):
    base=Pieces();parts=[Pieces() for _ in TILES]
    regs=pieces()
    for p,dark in regs:
        prism(p,lambda x,y:surface(x,y)-.0032,lambda x,y:-.024,base)
        l,r=min(x for x,y in p),max(x for x,y in p);b,t=min(y for x,y in p),max(y for x,y in p)
        # Visible large staggered limestone slabs. Model sizes are estimates.
        for j in range(math.floor(b/.31),math.ceil(t/.31)):
            yy=j*.31;phase=(j%2)*.31
            for i in range(math.floor((l-phase)/.62),math.ceil((r-phase)/.62)):
                x=i*.62+phase;q=rectclip(p,x+.0015,x+.6185,yy+.0015,yy+.3085)
                if q:
                    idx=3 if dark else (i*313+j*557)%3
                    prism(q,surface,lambda x,y:surface(x,y)-.0031,parts[idx])
    emit(c,BASE,base,mat(PFX+"板缝灰基",(.34,.34,.33)))
    for n,b,rgb in zip(TILES,parts,((.61,.62,.60),(.55,.57,.56),(.58,.58,.55),(.27,.29,.29))):
        emit(c,n,b,mat(n,rgb))
def details(c):
    frame=Pieces();bars=Pieces();lids=Pieces();ring=Pieces()
    for x,y,r,h in TREES:
        l,u,b,t=x-r,x+r,y-r,y+r;w=.055
        for q in ((l,l+w,b,t),(u-w,u,b,t),(l+w,u-w,b,b+w),(l+w,u-w,t-w,t)):
            block(frame,*q,.023,.063)
        # Two gridded wings with central open trunk square, actual bar gaps.
        for z in range(-9,10):
            xx=x+z*.067
            if abs(xx-x)<.245:
                for a,bb in ((b+w,y-.245),(y+.245,t-w)):block(bars,xx-.013,xx+.013,a,bb,.025,.061)
            else:block(bars,xx-.013,xx+.013,b+w,t-w,.025,.061)
        for yy in (y-.245,y+.245):block(bars,l+w,u-w,yy-.015,yy+.015,.022,.047)
        for xx in (x-.245,x+.245):block(bars,xx-.015,xx+.015,y-.245,y+.245,.022,.061)
    x,y,r=LID
    block(lids,x-r,x+r,y-r,y+r,.027,.064)
    # Round cover inside a real square recess; the annulus uses four sides
    # projected to a circular border, not a floating black icon.
    x,y,r=ROUND;cr=r-.033;n=32
    circle=[(x+cr*math.cos(math.tau*i/n),y+cr*math.sin(math.tau*i/n)) for i in range(n)]
    square=[]
    for i in range(n):
        a=math.tau*i/n;v=r/max(abs(math.cos(a)),abs(math.sin(a)))
        square.append((x+v*math.cos(a),y+v*math.sin(a)))
    prism(circle,lambda x,y:.064,lambda x,y:.025,lids)
    for i in range(n):
        j=(i+1)%n
        prism([circle[i],square[i],square[j],circle[j]],lambda x,y:.063,lambda x,y:.023,ring)
    emit(c,FRAME,frame,mat(FRAME,(.13,.14,.135)))
    emit(c,BARS,bars,mat(BARS,(.19,.185,.17)))
    emit(c,LIDS,lids,mat(LIDS,(.24,.23,.20)))
    emit(c,LIDFRAME,ring,mat(LIDFRAME,(.42,.43,.42)))
def vegetation(c):
    b=Batches(c);rng=random.Random(22097)
    bark=mat(BARK,(.25,.20,.15));white=mat(WHITE,(.70,.69,.64))
    leaves=[mat(LEAF+" "+str(i),rgb) for i,rgb in enumerate(((.10,.23,.054),(.16,.32,.075),(.25,.39,.105)))]
    for x,y,r,h in TREES:
        root=Vector((x,y,-.02));w=Vector((x+.055,y-.04,1.03));stem=Vector((x+.14,y+.03,2.66));crown=Vector((x+.07,y+.14,h*.77))
        b.tube(WHITE,white,root,w,.195,.158,12);b.tube(BARK,bark,w,stem,.158,.118,12);b.tube(BARK,bark,stem,crown,.118,.045,10)
        for i in range(13):
            th=i*2.39996+rng.uniform(-.22,.22)
            q=stem.lerp(crown,.21+i*.045)
            reach=2.14*(1-i*.047)
            tip=q+Vector((math.cos(th)*reach,math.sin(th)*reach,rng.uniform(.65,1.75)))
            b.tube(BARK,bark,q,tip,.061,.019,8)
            for j in range(7):
                a=th+rng.uniform(-1.25,1.25);t=tip+Vector((math.cos(a)*rng.uniform(.2,.72),math.sin(a)*rng.uniform(.2,.72),rng.uniform(-.25,.72)))
                b.tube(BARK,bark,tip,t,.022,.005,6)
                for k in range(95):
                    p=t+Vector((rng.gauss(0,.29),rng.gauss(0,.29),rng.gauss(0,.28)))
                    th2=rng.uniform(0,math.tau);v=Vector((math.cos(th2),math.sin(th2),rng.uniform(-.8,.8)))*rng.uniform(.05,.125);w=Vector((-v.y,v.x,rng.uniform(-.07,.07)))*.45
                    b.surf(LEAF,leaves[rng.randrange(3)],[p-v,p+w,p+v,p-w,p+Vector((0,0,.024))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
    b.flush()
    for o in c.objects:o["依据"]=SOURCE
def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE;c["说明"]="可编辑石板闭合实体与真缝、两树池，树位/尺寸拟合，不推断地下管线。"
    pave(c);details(c);vegetation(c);bpy.context.view_layer.update()
    return check(scene)
def check(scene):
    c=bpy.data.collections[COL];d=bpy.context.evaluated_depsgraph_get()
    assert all(o["依据"]==SOURCE and o.type=='MESH' for o in c.objects)
    names={o.name for o in c.objects};assert {BASE,*TILES,FRAME,BARS,LIDS,LIDFRAME,BARK,WHITE}<=names
    for o in c.objects:
        if o.name.startswith(LEAF):continue
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    from refine_b022_surface import COL as FLATCOL, FLOOR, local_bvh
    flat=FLATCOL in bpy.data.collections
    active={FLOOR} if flat else {BASE,*TILES}
    # Readback of preserved archived solid meshes uses their original
    # vertices (not the hidden object's unevaluated depsgraph cache).
    bv={o.name:(local_bvh(o) if flat and o.name in {BASE,*TILES} else BVHTree.FromObject(o,d))for o in c.objects}
    def z(name,x,y):
        p,n,i,dist=bv[name].ray_cast(Vector((x,y,.20)),Vector((0,0,-1)),.24)
        return p.z if p is not None else None
    n=0
    for p,dark in pieces():
        # Interior grid positions of each nonoverlapping region; require stone
        # or a true grout recess, not bare earth or the old road at the test point.
        lo,hi=min(x for x,y in p),max(x for x,y in p);b,t=min(y for x,y in p),max(y for x,y in p)
        for j in range(3):
            for i in range(3):
                x=lo+(hi-lo)*(i+.5)/3;y=b+(t-b)*(j+.5)/3
                if any((v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])<-1e-7 for u,v in zip(p,p[1:]+p[:1])):continue
                zz=z(BASE,x,y)
                assert zz is not None,(x,y)
                assert abs(zz-(surface(x,y)-.0032))<2e-5,(x,y,zz)
                v=[z(k,x,y) for k in TILES];v=[k for k in v if k is not None]
                if v:assert abs(max(v)-surface(x,y))<2e-5
                else:assert any(abs((y/.31)-round(y/.31))<.006 or abs(((x-((math.floor(y/.31)%2)*.31))/.62)-round((x-((math.floor(y/.31)%2)*.31))/.62))<.004 for _ in (0,))
                n+=1
    for x,y,r,h in TREES:
        assert z(BASE,x,y) is None and all(z(k,x,y) is None for k in TILES)
        assert z(FRAME,x-r+.025,y) is not None and z(BARS,x+.335,y+.33) is not None
        assert z(BARS,x+.366,y+.33) is None and z(BARS,x,y) is None
        assert z(WHITE,x,y) is not None;n+=6
    for x,y,r in (LID,ROUND):
        assert z(BASE,x,y) is None and abs(z(LIDS,x,y)-.064)<2e-5;n+=2
    for x,y in ((18.24,239.1),(24.49,240.1),(32.55,240.5),(39.2,258.34)):
        # Test at least one point near the central stripe, away from real grout.
        assert any(z(TILES[3],x+dx,y+dy) is not None for dx in (-.018,0,.018) for dy in (-.018,0,.018));n+=1
    for x,y,key in ((23.15,244.2,"B022 · 南接道"),(34.,262.6,"B022 · 入口石道"),(33.,258.,"B022 · 双侧草坪"),(33.,267.,"B022 · 双侧草坪"),(33.,288.5,"B027 · 东门前石板"),(35.5,250.4,"B022 · 侧翼接道")):
        hit,loc,normal,idx,o,m=scene.ray_cast(d,Vector((x,y,.6)),Vector((0,0,-1)),distance=.7)
        assert hit and o.name==key,(x,y,key,o.name if hit else None);n+=1
    for x,y in ((12.3,236.8),(16.4,239.2),(23.7,240.7),(34.3,240.2),(38.4,232.1),(39.6,238.8),(38.5,250.4),(43.,250.6),(39.5,258.7),(41.7,262.2),(42.2,270.4)):
        hit,loc,normal,idx,o,m=scene.ray_cast(d,Vector((x,y,.20)),Vector((0,0,-1)),distance=.24)
        assert hit and o.name in active and .049<loc.z<.064,(x,y,o.name if hit else None,loc);n+=1
    # Old curb and doorway outer vertices in world space, actual measured
    # geometry of the baseline. No exposed strip of legacy asphalt remains
    # between the new court and either lawn or original entry walkway.
    joins=(("B022 · 草坪端缘",(36.37520,254.18338),(36.06346,261.56387),.1655),
           ("B022 · 入口石道",(36.15411,261.59772),(36.05705,263.89569),.09),
           ("B022 · 草坪端缘",(35.96387,263.92178),(35.65213,271.30228),.1655))
    for old,a,b,h in joins:
        o=scene.objects[old];world=[o.matrix_world@v.co for v in o.data.vertices]
        for x,y in (a,b):assert min((q-Vector((x,y,h))).length for q in world)<2e-5
        for i in range(1,20):
            t=i/20;x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t
            for delta in (.022,.06,.12):
                xx=x+delta;hit,loc,normal,idx,o0,m=scene.ray_cast(d,Vector((xx,y,.20)),Vector((0,0,-1)),distance=.24)
                assert hit and o0.name in active and .049<loc.z<.064,(old,xx,y,o0.name if hit else None,loc);n+=1
    for x,y in ((36.7,229.9),(45.2,231.),(39.,272.2),(9.9,240.),(46.8,250.),(28.,260.)):
        assert z(BASE,x,y) is None;n+=1
    return {"editable_meshes":len(c.objects),"closed_paving_and_fittings":sum(not o.name.startswith(LEAF) for o in c.objects),"probes":n,"stone_tile_pieces":sum(c.objects[k]["实体件数"] for k in TILES),"stone_faces":sum(len(c.objects[k].data.polygons) for k in TILES),"tree_grilles":2,"physical_recessed_covers":2,"estimated_stripes":4,"bounded_y_m":[230.5,271.6]}
