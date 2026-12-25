"""Witnessed stone footway between Summer Plaza and Dorm 14, 098/104/114."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import mat,obj,Pieces
from refine_b022_court import area,rectclip,prism
from refine_northroad_link import clean,halfplane
COL="学14西侧 · 夏日广场东缘104灰石支道"
P="学14西侧104 · "
SOURCE="校方098/6664820 l、104/6664814 f,b,l,r、独立114/6664804 f,b,l,r；三期Esri 34007、41468、49999。场景坐标估配非测绘。"
BASE=P+"路面闭合石板基层"
GRAY=tuple(P+"错缝灰石 · "+x for x in ("浅灰","中灰","暖灰"))
WBASE=P+"两侧暖砖闭合基层"
WARM=tuple(P+"暖灰小砖 · "+x for x in ("浅色","中灰","暖色"))
CURB=P+"东侧独立低石缘与降口"
COVERS=P+"两处圆形盖及方形检修面"
RINGS=P+"圆盖实孔周边石环"
GRID=P+"104方格栅框及实缝钢条"
# y, exact-or-conservative western boundary, eastern paved edge, gray left,
# gray edge (before separate 0.11 m curb). Cross-section width is fitted to
# the existing model and independent photographs, not actual measurements.
ROWS=((164.70,-4.4287,.572,-4.4287,.572),
      (169.6,-5.486,1.53,-4.94,.40),
      (180.0,-5.674,1.32,-5.12,.32),
      (182.30,-5.719,1.23,-5.16,.30),
      (194.0,-5.947,1.14,-5.32,.27),
      (203.02762,-6.119,1.14,-5.48,.24),
      (210.775,-6.265,1.14,-5.65,.10),
      (218.0,-6.400,.91,-5.83,-.08),
      (226.337,-6.565,.68,-6.03,-.13),
      (227.2,-6.700,.68,-6.55,.34),
      (229.5,-6.950,.68,-6.95,.68),
      (232.0,-7.10,.68,-7.10,.68))
# Two photographed covers and one grate near 104 middle; one square and one
# circular cover seen near north mouth in 098/l. Only those identifiable.
ROUND=((-3.74,205.42,.36),(-6.33,229.29,.29))
SQUARE=(-4.65,232.29,.35)
GRATE=(-2.04,205.36,.295)
HOLES=tuple((x-r,x+r,y-r,y+r) for x,y,r in (*ROUND,SQUARE,GRATE))
CURB_END=229.5
# exact old 098 southern boundary, so no overlap or uncovered triangular edge
def north_edge(x):
    if x<-5.:return 232.65+(x+10.)*1.2/5.
    if x<0.:return 233.85+(x+5.)*1.65/5.
    return 235.5
def row(y):
    if y<=ROWS[0][0]:return ROWS[0][1:]
    if y>=ROWS[-1][0]:return ROWS[-1][1:]
    a,b=next((a,b)for a,b in zip(ROWS,ROWS[1:])if a[0]<=y<=b[0]);t=(y-a[0])/(b[0]-a[0]);return tuple(a[i]+t*(b[i]-a[i])for i in range(1,5))
def h(y):
    # Southern join to exact preserved old road. North 098 surface .063.
    return .0506+.0124*max(0,min(1,(y-164.7)/.85))
def curb_h(y):
    # Only low end observed in 104/b, taper is local and explicitly model-only.
    if y<166.:return .082*max(0,(y-164.7)/1.3)
    if y>227.2:return .082*max(0,(229.5-y)/2.3)
    if 194.6<y<198.8:return .082*min(1,abs(y-196.7)/1.4)
    return .082
def area_ring(p):
    return area(p)
def subtract_convex(p,clipper):
    """Exact partition into convex fragments exterior to convex old plan."""
    if area_ring(clipper)<0:clipper=list(reversed(clipper))
    left=p;out=[]
    for a,b in zip(clipper,clipper[1:]+clipper[:1]):
        if not left:break
        d=lambda v:(b[0]-a[0])*(v[1]-a[1])-(b[1]-a[1])*(v[0]-a[0])
        q=halfplane(left,lambda v:-d(v))
        if q:out.append(q)
        left=halfplane(left,d)
    return out
def old_step(scene):
    o=scene.objects["夏日广场 · 东侧 · 三级石阶与接步带"];v=[o.matrix_world@q.co for q in o.data.vertices]
    return [tuple(v[i][:2])for i in (0,8,17,9)]
def regions(scene):
    step=old_step(scene)
    # Split at all row changes and actual tilted end bounds, so stone/curb
    # surfaces conform to the old stair's quadrilateral without overlap.
    ys=sorted({*[r[0]for r in ROWS],194.027405,203.0,194.6,195.3,196.7,198.1,198.8,166.0,164.7+.85})
    out=[]
    for a,b in zip(ys,ys[1:]):
        l0,r0,g0,e0=row(a);l1,r1,g1,e1=row(b)
        # West warm strip keeps .098 existing toe; right curb has no width
        # at mouth. Mid stair old toe occupies the west part of gray path.
        w0=min(.11,max(0,r0-e0));w1=min(.11,max(0,r1-e1))
        for k,p in (("gray",[(g0,a),(e0,a),(e1,b),(g1,b)]),
                    ("west",[(l0,a),(g0,a),(g1,b),(l1,b)]),
                    ("curb",[(e0,a),(e0+w0,a),(e1+w1,b),(e1,b)]),
                    ("east",[(e0+w0,a),(r0,a),(r1,b),(e1+w1,b)])):
            p=clean(p)
            if not p:continue
            if k in ("gray","west"):regs=subtract_convex(p,step)
            else:regs=[p]
            for q in regs:
                if not q or abs(area_ring(q))<=1e-6:continue
                if k=="gray" and a>=194.027405 and b<=203.02762:
                    # split the real slab surface along the exact 0.30m toe
                    # transition so that Blender interpolates the prescribed
                    # piecewise plane, not a shallow slope across whole lane.
                    for v in (halfplane(q,lambda v:stair_distance(*v)-.30),halfplane(q,lambda v:.30-stair_distance(*v))):
                        if v and abs(area_ring(v))>1e-6:out.append((k,v))
                else:out.append((k,q))
    for a,b in ((-7.10,-5.),(-5.,0.),(0.,.68)):
        q=clean([(a,232.),(b,232.),(b,north_edge(b)),(a,north_edge(a))])
        if q:out.append(("gray",q))
    return out
def stair_distance(x,y):
    # Outer toe exact line for actual stair vertices; its top edge is .098
    # and foot = .0506. New gray taper contacts old concrete at the foot.
    return x-(-4.498034+(y-194.027405)*(-.171425)/(9.000213))
def surface(x,y):
    if 194.027405<=y<=203.027618:
        return .0506+(h(y)-.0506)*max(0,min(1,stair_distance(x,y)/.30))
    return h(y)
def westtop(x,y):
    # Stairs are old object; new side strip outside it reaches same nominal
    # height and ends as real sloped transition at open north mouth.
    if y>226.337:return surface(x,y)+(.098-h(y))*max(0,(229.5-y)/(229.5-226.337))
    return .098 if y>=166. else surface(x,y)+(.098-surface(x,y))*max(0,(y-164.7)/1.3)
def curbtop(x,y):return surface(x,y)+curb_h(y)
def emit(c,n,b,m):
    assert b.v and b.f
    o=obj(c,n,b.v,b.f,m);o["依据"]=SOURCE;o["实体件数"]=getattr(b,"component_count",0);return o
def block(b,x0,x1,y0,y1,z0,z1):prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lambda x,y:z1,lambda x,y:z0,b)
def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE
    c["范围"]="学14西侧、原夏日广场东梯外脚，北口接原098石面；南止夏日广场东南角，未建庭院深处及未证南接道。"
    base=Pieces();stone=[Pieces()for _ in GRAY];wbase=Pieces();brick=[Pieces()for _ in WARM];curb=Pieces()
    for kind,p in regions(scene):
        if kind=="curb":
            # Each curb portion independent, true joints at .72m along y.
            x0,x1=min(x for x,y in p),max(x for x,y in p);y0,y1=min(y for x,y in p),max(y for x,y in p)
            for j in range(math.floor(y0/.72),math.ceil(y1/.72)):
                q=clean(rectclip(p,x0-.01,x1+.01,j*.72+.0015,(j+1)*.72-.0015))
                if q:prism(q,curbtop,lambda x,y:-.025,curb)
            continue
        gray=kind=="gray";top=surface if gray else westtop if kind=="west" else curbtop
        x0,x1=min(x for x,y in p),max(x for x,y in p);y0,y1=min(y for x,y in p),max(y for x,y in p)
        xx=sorted({x0,x1,*[x for hole in HOLES for x in hole[:2] if gray and x0<x<x1]})
        yy=sorted({y0,y1,*[y for hole in HOLES for y in hole[2:] if gray and y0<y<y1]})
        a,b=(.62,.31) if gray else (.21,.105);gap=.0015 if gray else .0012
        for l,r in zip(xx,xx[1:]):
            for v,t in zip(yy,yy[1:]):
                q=clean(rectclip(p,l,r,v,t))
                if not q:continue
                if gray and any(hole[0]<(l+r)/2<hole[1]and hole[2]<(v+t)/2<hole[3] for hole in HOLES):continue
                prism(q,lambda x,y:top(x,y)-.0032,lambda x,y:-.025,base if gray else wbase)
                for j in range(math.floor(v/b),math.ceil(t/b)):
                    y=j*b;ph=(j%2)*a/2
                    for i in range(math.floor((l-ph)/a),math.ceil((r-ph)/a)):
                        x=i*a+ph
                        qq=clean(rectclip(q,x+gap,x+a-gap,y+gap,y+b-gap))
                        if qq:prism(qq,top,lambda x,y:top(x,y)-.0031,(stone if gray else brick)[(i*313+j*557)%3])
    emit(c,BASE,base,mat(BASE,(.34,.34,.33)))
    # Match actual adjoining 098 material precisely; direct reuse of old
    # material slots, no mutation. Avoids visible arbitrary color seam.
    from refine_northroad_link import TILES
    for n,b,q in zip(GRAY,stone,TILES[:3]):emit(c,n,b,scene.objects[q].data.materials[0])
    emit(c,WBASE,wbase,mat(WBASE,(.38,.37,.31)))
    for n,b,rgb in zip(WARM,brick,((.56,.54,.45),(.50,.49,.41),(.53,.52,.44))):emit(c,n,b,mat(n,rgb))
    emit(c,CURB,curb,mat(CURB,(.57,.56,.51)))
    lids=Pieces();ring=Pieces();grid=Pieces()
    for x,y,r in ROUND:
        rr=r-.025;N=32;circle=[(x+rr*math.cos(math.tau*i/N),y+rr*math.sin(math.tau*i/N))for i in range(N)]
        square=[]
        for i in range(N):
            a=math.tau*i/N;k=r/max(abs(math.cos(a)),abs(math.sin(a)));square.append((x+k*math.cos(a),y+k*math.sin(a)))
        z=surface(x,y)
        prism(circle,lambda x,y:z+.0005,lambda x,y:z-.040,lids)
        for i in range(N):prism([square[i],square[(i+1)%N],circle[(i+1)%N],circle[i]],lambda x,y:z,lambda x,y:z-.06,ring)
        for j in range(-5,6):
            yy=y+j*.055
            for i in range(-5,6):
                xx=x+i*.055
                if math.dist((xx,yy),(x,y))<rr-.025:
                    prism([(xx-.012,yy),(xx,yy-.009),(xx+.012,yy),(xx,yy+.009)],lambda x,y:z+.002,lambda x,y:z+.0005,lids)
    x,y,r=SQUARE;z=surface(x,y);block(lids,x-r,x+r,y-r,y+r,z-.05,z+.0005)
    x,y,r=GRATE;z=surface(x,y);q=.045;l=x-r;u=x+r;b=y-r;t=y+r
    for a,bb,cc,dd in ((l,u,b,b+q),(l,u,t-q,t),(l,l+q,b+q,t-q),(u-q,u,b+q,t-q)):block(grid,a,bb,cc,dd,z-.05,z+.0007)
    for k in range(-5,6):
        xx=x+k*.047;block(grid,xx-.009,xx+.009,b+q,t-q,z-.04,z+.0005)
    for yy in (y-.17,y+.17):block(grid,l+q,u-q,yy-.009,yy+.009,z-.047,z-.041)
    emit(c,COVERS,lids,mat(COVERS,(.24,.23,.19)));emit(c,RINGS,ring,scene.objects[TILES[1]].data.materials[0]);emit(c,GRID,grid,mat(GRID,(.20,.20,.18)))
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    c=bpy.data.collections[COL];d=bpy.context.evaluated_depsgraph_get()
    assert {o.name for o in c.objects}=={BASE,*GRAY,WBASE,*WARM,CURB,COVERS,RINGS,GRID}
    for o in c.objects:
        assert o.type=="MESH" and o["依据"]==SOURCE
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    from refine_southspur_surface import active as gray_active,local_bvh
    gray=gray_active(scene)
    bv={o.name:local_bvh(o)for o in c.objects}
    def z(name,x,y,h=.35):
        p,_,_,_=bv[name].ray_cast(Vector((x,y,h)),Vector((0,0,-1)),h+.15);return None if p is None else p.z
    def hit(x,y,h=.32):
        ok,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,h)),Vector((0,0,-1)),distance=h+.13)
        return (o.name,p.z)if ok else(None,None)
    def level(y):return h(y)
    tests=joins=old_control=0
    # Direct native cross section samples along entire corridor.
    for m in range(138):
        y=165.+m*.48
        if y>231.5:break
        l,r,a,b=row(y)
        if 194.03<y<203.027:a=max(a,x0:=(-4.498034+(y-194.027405)*(-.171425)/9.000213))
        for i in range(8):
            x=a+(b-a)*(i+.5)/8
            if any(l<x<r and b<y<t for l,r,b,t in HOLES):continue
            q=z(BASE,x,y);assert q is not None and abs(q-(surface(x,y)-.0032))<.0018,(x,y,q)
            if m%4==0 and i%2==0:
                n,u=hit(x,y);assert n in gray and abs(u-surface(x,y))<.0036,(x,y,n,u)
            tests+=1
    # True north seams onto previous 098 proven by actual whole-scene rays.
    from refine_northroad_link import BASE as NBASE,TILES as NTILES
    from refine_northroad_surface import COL as NFLAT,FLOOR as NFLOOR
    north_active=(NFLOOR,)if NFLAT in bpy.data.collections else (NBASE,*NTILES)
    for x in [-7.0,-6.75,-6.2,-5.6,-5.1,-4.5,-3.9,-3.2,-2.5,-1.8,-.8,-.05,.5]:
        y=north_edge(x)
        for dy in (-.075,-.012,.012,.075):
            n,u=hit(x,y+dy);assert n in (gray if dy<0 else north_active),(x,y,dy,n,u)
            assert abs(u-.063)<.0036,(x,y,dy,u);joins+=1
    for y in (194.35,195.9,197.45,199.25,201.,202.85):
        x=-4.498034+(y-194.027405)*(-.171425)/9.000213
        oldn,oldz=hit(x-.025,y);assert oldn=="夏日广场 · 东侧 · 三级石阶与接步带" and abs(oldz-.098)<.002,(x,y,oldn,oldz)
        newn,newz=hit(x+.018,y);assert newn in gray and abs(newz-.0506)<.0036,(x,y,newn,newz);joins+=2;old_control+=1
    for x in(-4.27,-3.5,-2.5,-1.5,-.5,0.):
        for y in(164.66,164.71,164.8,165.0):
            n,u=hit(x,y);assert n in ("residential · w1478721514",*gray), (x,y,n,u)
            assert .047<u<.0631;joins+=1
    # curb and side strips must be solid above actual former asphalt; local
    # low segment remains lowered, without an arbitrary high obstruction.
    for y in (168.1,176.3,185.3,190.4,196.7,200.3,205.8,215.3,225.3):
        l,r,a,b=row(y);x=b+.055
        u=z(CURB,x,y);assert u is not None and abs(u-curbtop(x,y))<.001,(x,y,u)
        n,v=hit(x,y);assert n==CURB,(x,y,n);tests+=2
        x=(b+.11+r)/2;n,v=hit(x,y);assert n in(WBASE,*WARM) and abs(v-curbtop(x,y))<.0036,(x,y,n,v);tests+=1
    for x,y,r in (*ROUND,SQUARE):
        assert z(BASE,x,y) is None and all(z(n,x,y)is None for n in GRAY)
        n,u=hit(x,y);assert n==COVERS,(x,y,n);tests+=5
    x,y,r=GRATE;assert all(z(n,x,y)is None for n in(BASE,*GRAY));tests+=4
    for i in range(-4,5):
        assert z(GRID,x+i*.047,y) is not None and z(GRID,x+(i+.5)*.047,y) is None;tests+=2
    # Preserve old plaza and floor areas outside observed corridor, and old
    # NorthRoad outside this bounded branch.
    for x,y in ((-8,168),(-8,180),(-8,201),(-8,220),(-8,226),(-10,228),(3,190),(3,201),(1.7,215),(3,230),(0,240),(-3,162)):
        n,u=hit(x,y);assert n not in bv and n not in gray,(x,y,n);old_control+=1
    return {"editable_meshes":len(c.objects),"actual_pavement_and_fitting_probes":tests,"old_join_probes":joins,"outside_or_preserved":old_control,"two_round_covers_one_square_one_grate":4,"bounded_model_y_m":[164.70,235.5],"existing_stair_untouched":True}
