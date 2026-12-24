"""South Summer Plaza / north B015: actual continuous stone and brick roadway."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import mat,obj,Pieces
from refine_b022_court import prism,rectclip,area
from refine_northroad_link import clean,halfplane
from refine_southspur104 import subtract_convex,GRAY as OLDGRAY,WARM as OLDWARM
COL="夏日广场南缘 · 学10北面105-106灰石通道"
P="夏广南缘105 · "
SRC="校方105/6664813 b,f,l,r、独立106/6664812 b,f,l,r；三期Esri Wayback 34007、41468、49999。场地估配非测绘。"
BASE=P+"灰石闭合基层";GRAY=tuple(P+"错缝灰石 "+n for n in ("浅灰","中灰","暖灰"));WBASE=P+"两侧暖砖闭合基层";WARM=tuple(P+"暖灰小砖 "+n for n in ("浅色","中灰","暖色"));CURB=P+"两侧独立低石缘";LIDS=P+"方形与圆形实盖";RING=P+"圆盖周围石环";GRID=P+"两个实缝格栅";LINE=P+"学10侧可见浅色停车边界线"
XL=-51.17;XR=.572;P0=(-42.96464,163.98328);P1=(-5.3938,164.69051);NJOIN=164.7;NNEW=164.62;XJOIN=-4.4287;W=.11
# Two clearly witnessed distinct stations, approximate geometry positions.
CIRC=(-43.85,156.60,.27);SQUARE=(-27.05,157.02,.27);GRATES=((-43.20,157.94,.30),(-26.23,158.25,.30))
HOLES=tuple((x-r,x+r,y-r,y+r)for x,y,r in (CIRC,SQUARE,*GRATES))
def plaza(x):return P0[1]+(P1[1]-P0[1])*(x-P0[0])/(P1[0]-P0[0])
def outer_n(x):
    retained=.08*max(0,min(1,(x-P1[0])/(XJOIN-P1[0])))
    return max(P0[1],min(NJOIN-retained,plaza(x)))
def outer_s(x):return 154.007+(x+64.235)*1.904/66.626+.085
def straight_n(x):return plaza(x)-2.40
def gray_s(x):return straight_n(x)-4.10
# Rounded curb approaches are bounded by two old junction edges. The photo
# gives the curve type; radius is a model-only estimate, not measured.
def gray_n(x):
    a,b=-46.15,-41.2
    if x<=a:return outer_n(x)
    if x<b:
        t=math.sqrt((x-a)/(b-a));return outer_n(x)+(straight_n(x)-outer_n(x))*(2*t-t*t)
    a,b=-8.0,XJOIN
    if x<a:return straight_n(x)
    if x<b:
        t=1-math.sqrt((b-x)/(b-a));return straight_n(x)+(outer_n(x)-straight_n(x))*t*t
    return NNEW
def north_curb(x):return min(W,max(0,outer_n(x)-gray_n(x)))
def west_end(y):return -51.004-(y-156.713)*.763/(193.281-156.713)
def edge_factor(x):return min(1,max(0,(x-XL)/.65),max(0,(XR-x)/.65))
def top(x,y):
    # Lower at the exact shared old104 southern lip, and near bare old road ends.
    z=.0527+(.063-.0527)*edge_factor(x)
    join=max(0,min(1,(y-163.7)/(NNEW-163.7)))*max(0,min(1,(x+5.6)/1.1))
    z=z+(.0508-z)*join
    far=max(0,min(1,(y-(P0[1]-.85))/.85))*max(0,min(1,(-45.55-x)/.6))
    return z+(.0507-z)*far
def tiledepth(x,y):
    z=top(x,y); datum=.0506 if x>-5.6 and y>163.7 else .0505 if x<-45.55 and y>P0[1]-.85 else .05232
    return min(.0031,max(.000035,(z-datum)*.62))
def southtop(x,y):
    # Narrow actual lower opening near known B015 door, preserve door threshold.
    u=gray_s(x)-y
    lower=max(0,1-abs(x+12.85)/1.75)*max(0,min(1,1-u/.65))
    return .108+(top(x,y)-.108)*lower
def northtop(x,y):
    # Old photo-confirmed south step lower landing is 0.094m; unchanged.
    gap=max(0,outer_n(x)-gray_n(x))
    factor=min(1,gap/.48)
    return top(x,y)+(.094-top(x,y))*factor
def oldstep(s):
    o=s.objects["夏日广场 · 南侧 · 三级石阶与接步带"];p=[o.matrix_world@v.co for v in o.data.vertices]
    return [tuple(p[i][:2])for i in (0,8,17,9)]
def sections():
    return sorted({XL,XL+.65,-46.15,-41.2,*[-46.15+4.95*i/16 for i in range(1,16)],-14.60,-12.85,-11.10,-8.,*[-8.+(XJOIN+8.)*i/16 for i in range(1,16)],P0[0],P1[0],XJOIN,XR-.65,XR})
def regs(s):
    for a,b in zip(sections(),sections()[1:]):
        sl,sr=gray_s(a),gray_s(b);nl,nr=gray_n(a),gray_n(b)
        for k,p in (("gray",[(a,sl),(b,sr),(b,nr),(a,nl)]),
                    ("scurb",[(a,sl-W),(b,sr-W),(b,sr),(a,sl)]),
                    ("south",[(a,outer_s(a)),(b,outer_s(b)),(b,sr-W),(a,sl-W)]),
                    ("ncurb",[(a,nl),(b,nr),(b,nr+north_curb(b)),(a,nl+north_curb(a))]),
                    ("north",[(a,nl+north_curb(a)),(b,nr+north_curb(b)),(b,outer_n(b)),(a,outer_n(a))])):
            p=clean(p)
            if p:p=halfplane(p,lambda v:v[0]-west_end(v[1]))
            if not p:continue
            if k in ("north","ncurb","gray"):
                pieces=subtract_convex(p,oldstep(s))
            else:pieces=[p]
            for q in pieces:
                if not q or abs(area(q))<1e-6:continue
                # explicitly break the z transition near exact old north join.
                if k=="gray" and min(v[0]for v in q)<-45.55:
                    for h in (halfplane(q,lambda v:v[1]-(P0[1]-.85)),halfplane(q,lambda v:P0[1]-.85-v[1])):
                        if h and abs(area(h))>1e-6:yield k,h
                elif k=="gray" and max(v[0]for v in q)>-5.6:
                    for h in (halfplane(q,lambda v:v[1]-163.7),halfplane(q,lambda v:163.7-v[1])):
                        if h and abs(area(h))>1e-6:yield k,h
                else:yield k,q
def emit(c,n,b,m):
    assert b.v and b.f,n
    o=obj(c,n,b.v,b.f,m);o["依据"]=SRC;o["实体件数"]=getattr(b,"component_count",0);return o
def block(b,x0,x1,y0,y1,z0,z1):
    prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lambda x,y:z1,lambda x,y:z0,b)
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC;c["范围"]="105与106独立实景可见学10北前庭、夏广南侧灰石通道，东接原104道路南口，保留8cm旧实体沥青接唇，西暂止旧西侧接道；旧南阶、门槛及原平台不动。"
    base=Pieces();stone=[Pieces()for _ in GRAY];wbase=Pieces();brick=[Pieces()for _ in WARM];curb=Pieces()
    for k,p in regs(s):
        surf=top if k=="gray" else southtop if k in ("south","scurb")else northtop
        l,r=min(x for x,y in p),max(x for x,y in p);a,b=min(y for x,y in p),max(y for x,y in p)
        if k.endswith("curb"):
            for i in range(math.floor(l/.72),math.ceil(r/.72)):
                q=clean(rectclip(p,i*.72+.0015,(i+1)*.72-.0015,a-.01,b+.01))
                if q and abs(area(q))>1e-7:prism(q,surf,lambda x,y:-.025,curb)
            continue
        gg=k=="gray";sx,sy=(.62,.31)if gg else (.21,.105);gap=.0015 if gg else .0012
        xx=sorted({l,r,*[x for h in HOLES for x in h[:2]if l<x<r]});yy=sorted({a,b,*[y for h in HOLES for y in h[2:]if a<y<b]})
        for x0,x1 in zip(xx,xx[1:]):
            for y0,y1 in zip(yy,yy[1:]):
                q=clean(rectclip(p,x0,x1,y0,y1))
                if not q or any(h[0]<(x0+x1)/2<h[1]and h[2]<(y0+y1)/2<h[3]for h in HOLES):continue
                prism(q,lambda x,y:surf(x,y)-(tiledepth(x,y)+.00001 if gg else .0032),lambda x,y:-.025,base if gg else wbase)
                for j in range(math.floor(y0/sy),math.ceil(y1/sy)):
                    y=j*sy;ph=(j%2)*sx/2
                    for i in range(math.floor((x0-ph)/sx),math.ceil((x1-ph)/sx)):
                        x=i*sx+ph;qq=clean(rectclip(q,x+gap,x+sx-gap,y+gap,y+sy-gap))
                        if qq and abs(area(qq))>1e-7:prism(qq,surf,lambda x,y:surf(x,y)-(tiledepth(x,y) if gg else .0031),(stone if gg else brick)[(i*313+j*557)%3])
    emit(c,BASE,base,mat(BASE,(.34,.34,.33)))
    for n,p,q in zip(GRAY,stone,OLDGRAY):emit(c,n,p,s.objects[q].data.materials[0])
    emit(c,WBASE,wbase,mat(WBASE,(.38,.37,.31)))
    for n,p,q in zip(WARM,brick,OLDWARM):emit(c,n,p,s.objects[q].data.materials[0])
    emit(c,CURB,curb,mat(CURB,(.57,.56,.51)))
    lids=Pieces();ring=Pieces();grid=Pieces()
    x,y,r=CIRC;z=southtop(x,y);N=32;R=r-.025
    circ=[(x+R*math.cos(math.tau*i/N),y+R*math.sin(math.tau*i/N))for i in range(N)];square=[]
    for i in range(N):
        a=i*math.tau/N;h=r/max(abs(math.cos(a)),abs(math.sin(a)));square.append((x+h*math.cos(a),y+h*math.sin(a)))
    prism(circ,lambda x,y:z+.0005,lambda x,y:z-.04,lids)
    for i in range(N):prism([square[i],square[(i+1)%N],circ[(i+1)%N],circ[i]],lambda x,y:z,lambda x,y:z-.06,ring)
    x,y,r=SQUARE;z=southtop(x,y);block(lids,x-r,x+r,y-r,y+r,z-.04,z+.001)
    for x,y,r in GRATES:
        z=top(x,y);w=.023
        for aa,b,c0,d in ((x-r,x-r+w,y-r,y+r),(x+r-w,x+r,y-r,y+r),(x-r+w,x+r-w,y-r,y-r+w),(x-r+w,x+r-w,y+r-w,y+r)):
            block(grid,aa,b,c0,d,z-.035,z+.001)
        for i in range(1,12):
            xx=x-r+i*2*r/12;block(grid,xx-.007,xx+.007,y-r+w,y+r-w,z-.03,z+.001)
        for i in range(1,5):
            yy=y-r+i*2*r/5;block(grid,x-r+w,x+r-w,yy-.006,yy+.006,z-.04,z-.013)
    emit(c,LIDS,lids,mat(LIDS,(.25,.24,.22)));emit(c,RING,ring,mat(RING,(.48,.45,.38)));emit(c,GRID,grid,mat(GRID,(.16,.15,.14)))
    line=Pieces()
    for a,b in ((-43.0,-14.40),(-11.22,-5.6)):
        for i in range(math.ceil((b-a)/.75)):
            l=a+i*.75;r=min(b,l+.75)
            if l>=r:continue
            q=[(l,outer_s(l)+1.10-.027),(r,outer_s(r)+1.10-.027),(r,outer_s(r)+1.10+.027),(l,outer_s(l)+1.10+.027)]
            prism(q,lambda x,y:southtop(x,y)+.001,lambda x,y:southtop(x,y)+.0001,line)
    emit(c,LINE,line,mat(LINE,(.73,.70,.59)))
    print("FRONTAGE105",check(s),flush=True);return c
def check(s):
    c=bpy.data.collections.get(COL);assert c and c.name in {x.name for x in s.collection.children_recursive}
    dg=bpy.context.evaluated_depsgraph_get();n=0
    for x in (-47.,-44.,-40.,-36.,-32.,-29.,-25.,-21.,-17.,-13.,-9.,-6.,-3.,-.3):
        for f in (.10,.25,.50,.75,.9):
            y=gray_s(x)+(gray_n(x)-gray_s(x))*f
            if any(a-.03<x<b+.03 and d-.03<y<e+.03 for a,b,d,e in HOLES):continue
            hit,p,nn,i,o,m=s.ray_cast(dg,Vector((x,y,.35)),Vector((0,0,-1)))
            assert hit and o.name in (BASE,*GRAY),(x,y,p,o)
            assert abs(p.z-top(x,y))<.008,(x,y,p,top(x,y));n+=1
        if x>-42 and x<-9 and not -14.4<x<-11.2:
            y=(outer_s(x)+gray_s(x)-W)/2;hit,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,.34)),Vector((0,0,-1)))
            assert hit and o.name in (WBASE,*WARM),(x,y,o);assert abs(p.z-southtop(x,y))<.008;n+=1
    for x in (-40,-35,-30,-25,-20,-15,-10):
        y=gray_n(x)+.18
        hit,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,.35)),Vector((0,0,-1)))
        assert hit and o.name in (WBASE,*WARM),(x,y,o);assert abs(p.z-northtop(x,y))<.008;n+=1
    # Exact 104 join: new lower lip and old upper lip match.
    for x in (-4.20,-3.,-2.,-1.,0.,.45):
        # Keep the prior old104 acceptance band at y=164.66 physically unchanged.
        # Three surfaces: new, retained original asphalt lip, former 104 stone.
        for y,expected in ((NNEW-.018,P),((NNEW+NJOIN)/2,"residential · w1478721514"),(NJOIN+.018,"学14西侧104")):
            hit,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,.22)),Vector((0,0,-1)))
            assert hit and abs(p.z-.0506)<.008,(x,y,p,o)
            assert o.name.startswith(expected),(x,y,o);n+=1
    # Dense three-part physical continuity, including real old asphalt lip.
    # Every 5 mm has a surface, and no height jump exceeds 1.8 mm.
    joinmax=0.;joinsamples=0
    for x in (-4.20,-3.,-2.,-1.,0.,.45):
        zs=[]
        for i in range(33):
            y=164.59+i*.005;hit,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,.22)),Vector((0,0,-1)))
            assert hit and .048<p.z<.053,(x,y,p,o)
            if 164.625<y<164.695:assert o.name=="residential · w1478721514",(x,y,o)
            zs.append(p.z);joinsamples+=1
        jump=max(abs(a-b)for a,b in zip(zs,zs[1:]));assert jump<.0018,(x,jump,zs);joinmax=max(joinmax,jump)
    # Western full branch cross-section, actual old slanted west limit and height.
    for x in (-50.8,-49.5,-47.7,-46.5):
        for delta in (-.018,.018):
            y=P0[1]+delta;hit,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,.22)),Vector((0,0,-1)))
            assert hit and abs(p.z-.0505)<.006,(x,y,p,o)
            assert o.name.startswith(P) if delta<0 else o.name=="residential · w1478721513",(x,y,o)
            n+=1
    for x in (-41.0,-36,-31,-26,-21,-16,-10):
        y=outer_s(x)+1.10;hit,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,.25)),Vector((0,0,-1)))
        assert hit and o.name==LINE and abs(p.z-(southtop(x,y)+.001))<.002,(x,y,p,o);n+=1
    for x in (-40.,-35.,-30.,-25.,-20.,-15.,-10.):
        assert abs(gray_n(x)-gray_s(x)-4.1)<1e-7
    o=s.objects["夏日广场 · 南侧 · 三级石阶与接步带"]
    for x in (-29,-27,-25,-23):
        y=162.8932+(x+29.67478)*.14495/7.7+.12
        hit,p,_,_,a,_=s.ray_cast(dg,Vector((x,y,.5)),Vector((0,0,-1)))
        assert hit and a==o and abs(p.z-.094)<.001,(x,y,p,a);n+=1
    hit,p,_,_,a,_=s.ray_cast(dg,Vector((-13.,156.25,.25)),Vector((0,0,-1)))
    assert hit and a.name=="北面已见门口 · 门槛" and abs(p.z-.1195)<.001;n+=1
    for x,y,r in (CIRC,SQUARE):
        hit,p,_,_,a,_=s.ray_cast(dg,Vector((x,y,.2)),Vector((0,0,-1)));assert hit and a.name==LIDS,(x,y,a);n+=1
    ob=s.objects[GRID];bv=BVHTree.FromObject(ob,dg);slots=0
    for x,y,r in GRATES:
        for i in range(1,11):
            xx=x-r+i*2*r/12
            p,_,_,_=bv.ray_cast(Vector((xx,y,.2)),Vector((0,0,-1)));assert p is not None
            xx+=r/12;p,_,_,_=bv.ray_cast(Vector((xx,y+.026,.2)),Vector((0,0,-1)));assert p is None or p.z<top(x,y)-.010;slots+=1
    closed=0
    for a in c.objects:
        assert a.type=="MESH" and len(a.data.polygons)>0
        bm=bmesh.new();bm.from_mesh(a.data);assert all(e.is_manifold for e in bm.edges),a.name;bm.free();closed+=1
    return dict(editable_meshes=len(c.objects),closed_meshes=closed,surface_and_old_probes=n,real_grate_slots=slots,protected_lip_dense_samples=joinsamples,protected_lip_max_step_m=round(joinmax,6),confirmed_covers=2,nominal_gray_width_m=4.1)
