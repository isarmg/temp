"""098/099 witnessed east link of North Road; preserve both verified ends."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b022_court import rectclip,prism,area
from leiyuan_north_walk import mat,obj,Pieces
import refine_dining_north_access as old
COL="北马路 · 新生代广场南侧098实景石板接道"
P="北马路098 · "
SOURCE="校方098/6664820 b,r,f,l、独立099/6664819 f,l,r，100/6664818 l；Esri Wayback 34007、41468、49999。照片估配，非测绘。"
BASE=P+"闭合连续石板基层"
TILES=tuple(P+"错缝石板 · "+k for k in ("浅灰","中灰","暖灰","深嵌石"))
LIDS=P+"两个可辨方形检修面"
GRASS=P+"浅露草坪接边"
# x, photographed hard ground south and north bounds. East triangular
# return shares B022's original left edge, without overlapping any old tile.
ROWS=((-25.90,231.81,243.18),(-21.0,231.95,243.35),(-20.79,231.95,243.35),(-10.,232.65,244.05),(-5.,233.85,244.35),(0.,235.5,244.4),(10.6,235.5,244.4))
# Narrow central inherited band -21 to -20.79 kept unchanged, independently
# checked in older DINING-NORTH-ACCESS. New lateral geometry joins it at
# precisely its old z and actual road sides; not a gap or overlapping surface.
SPLIT=-20.79
WIDE=(-7.34,-6.68,234.0,244.0, .065)
NARROW=(-2.28,-1.96,234.45,242.5,.009)
COVERS=((-8.13,-7.38,239.22,240.03),(3.35,4.02,241.88,242.52))
STRIPES=(WIDE,NARROW)
EAST=((10.6,242.25),(10.6,244.4),(13.5-(244.9-244.4)*2.9/2.65,244.4))
def pieces(s):
    dat=old.sections(s.objects[old.OLD]);oldbounds=[(x,*old.at(dat,x)[:2])for x in (-25.90,-21.)]
    a,b,z=old.old_section(s.objects[old.OLD],SPLIT);oldbounds.append((SPLIT,a,b))
    regs=[]
    for i in range(2):
        x,a,b=ROWS[i];xx,c,d=ROWS[i+1];_,lo,hi=oldbounds[i];_,l2,h2=oldbounds[i+1]
        if lo>a+1e-6 or l2>c+1e-6:regs.append([(x,a),(xx,c),(xx,l2),(x,lo)])
        if b>hi+1e-6 or d>h2+1e-6:regs.append([(x,hi),(xx,h2),(xx,d),(x,b)])
    for (x,a,b),(xx,c,d) in zip(ROWS[2:],ROWS[3:]):
        regs.append([(x,a),(xx,c),(xx,d),(x,b)])
    regs.append(list(EAST))
    return [r for r in regs if abs(area(r))>1e-6]
def level(s,x):
    if x<=-21.:
        return old.at(old.sections(s.objects[old.OLD]),x)[2]
    if x<=SPLIT:
        return .05376+(.05346-.05376)*(x+21.)/(SPLIT+21.)
    return .05346+.00954*max(0,min(1,(x-SPLIT)/1.15))
def clean(p):
    q=[]
    for v in p:
        if not q or math.dist(q[-1],v)>1e-8:q.append(v)
    if len(q)>2 and math.dist(q[0],q[-1])<1e-8:q.pop()
    # Clip can leave an exactly zero-area collinear triangle after rounding.
    while len(q)>3:
        n=len(q);ind=next((i for i in range(n) if abs(area([q[i-1],q[i],q[(i+1)%n]]))<1e-10),None)
        if ind is None:break
        q.pop(ind)
    return q if len(q)>=3 and abs(area(q))>1e-7 else []
def halfplane(p,dist):
    out=[]
    for a,b in zip(p,p[1:]+p[:1]):
        u,v=dist(a),dist(b)
        if u>=-1e-10:out.append(a)
        if (u>1e-10 and v<-1e-10)or(u<-1e-10 and v>1e-10):
            t=u/(u-v);out.append(tuple(a[i]+t*(b[i]-a[i])for i in (0,1)))
    return clean(out)
def inlays(q,y):
    regs=[(q,False)]
    for l,r,b,t,k in STRIPES:
        if not b<y<t:continue
        ll=lambda v:v[0]-(l+k*(v[1]-b))
        rr=lambda v:(r+k*(v[1]-b))-v[0]
        nex=[]
        for p,dark in regs:
            if dark:nex.append((p,dark));continue
            a=halfplane(p,lambda v:-ll(v));z=halfplane(p,ll)
            if a:nex.append((a,False))
            if z:
                d=halfplane(z,rr);e=halfplane(z,lambda v:-rr(v))
                if d:nex.append((d,True))
                if e:nex.append((e,False))
        regs=nex
    return regs
def emit(c,k,b,m):
    o=obj(c,k,b.v,b.f,m);o["依据"]=SOURCE;o["实体件数"]=getattr(b,"component_count",0);return o
def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE
    c["范围"]="仅北马路原西端至B022原东南广场边、两个可见深嵌条、两个清晰方检修面；原0.21m西端保护带留实路无重叠"
    hh=lambda x,y:level(scene,x)
    # Evaluate piecewise height once per geometry vertex; avoids running an
    # old mesh probe thousands of times.
    dat=old.sections(scene.objects[old.OLD])
    def hh(x,y):
        if x<=-21.:return old.at(dat,x)[2]
        if x<=SPLIT:return .05376-.00030*(x+21.)/(SPLIT+21.)
        return .05346+.00954*max(0,min(1,(x-SPLIT)/1.15))
    base=Pieces();tile=[Pieces() for _ in TILES];lid=Pieces()
    for p in pieces(scene):
        p=clean(p)
        if not p:continue
        x0,x1=min(x for x,y in p),max(x for x,y in p);y0,y1=min(y for x,y in p),max(y for x,y in p)
        xx=sorted({x0,x1,*[x for v in COVERS for x in v[:2] if x0<x<x1],*[x for x in (-21.,SPLIT,SPLIT+1.15) if x0<x<x1]})
        yy=sorted({y0,y1,*[y for v in STRIPES+COVERS for y in v[2:4] if y0<y<y1]})
        for l,r in zip(xx,xx[1:]):
            for b,t in zip(yy,yy[1:]):
                q=clean(rectclip(p,l,r,b,t))
                if not q:continue
                x,y=(l+r)/2,(b+t)/2
                if any(v[0]<x<v[1] and v[2]<y<v[3] for v in COVERS):continue
                for qq,dark in inlays(q,y):
                    prism(qq,lambda x,y:hh(x,y)-.0032,lambda x,y:-.025,base)
                    for j in range(math.floor(b/.31),math.ceil(t/.31)):
                        v=j*.31;phase=(j%2)*.31
                        for i in range(math.floor((l-phase)/.62),math.ceil((r-phase)/.62)):
                            u=i*.62+phase
                            pp=clean(rectclip(qq,u+.0015,u+.6185,v+.0015,v+.3085))
                            if pp:prism(pp,hh,lambda x,y:hh(x,y)-.0031,tile[3 if dark else (i*313+j*557)%3])
    emit(c,BASE,base,mat(BASE,(.34,.34,.33)))
    for n,b,rgb in zip(TILES,tile,((.61,.62,.60),(.55,.57,.56),(.58,.58,.55),(.27,.29,.29))):
        emit(c,n,b,mat(n,rgb))
    # Each metal cover seats in a real floor opening with a separate dark
    # material and actual small diamond ribs instead of a photographic decal.
    for l,r,b,t in COVERS:
        z=.0635;prism([(l,b),(r,b),(r,t),(l,t)],lambda x,y:z,lambda x,y:.018,lid)
        for i in range(math.ceil(l/.047),math.floor(r/.047)):
            for j in range(math.ceil(b/.047),math.floor(t/.047)):
                x,y=(i+.45)*.047,(j+.45)*.047
                if not(l+.025<x<r-.025 and b+.025<y<t-.025):continue
                prism([(x-.012,y),(x,y-.009),(x+.012,y),(x,y+.009)],lambda x,y:z+.0018,lambda x,y:z,lid)
    emit(c,LIDS,lid,mat(LIDS,(.27,.245,.19)))
    # Restore only the exposed narrow green transition confirmed by 098 r/f
    # and 099 f; no new shrubs, signage, cars or unobserved fixtures.
    grass=Pieces()
    upper=lambda x:243.681+(x+73.159)*(245.843-243.681)/(3.714+73.159)
    grow=tuple((x,n,upper(x))for x,_,n in ROWS if x<3.714)+((3.714,244.4,245.843),(5.45,244.4,244.4))
    for (x,b,t),(xx,c0,d) in zip(grow,grow[1:]):
        q=clean([(x,b),(xx,c0),(xx,d),(x,t)])
        if q:prism(q,lambda x,y:.029,lambda x,y:-.025,grass)
    emit(c,GRASS,grass,scene.objects["新生代广场 · 原边界草皮"].data.materials[0])
    bpy.context.view_layer.update()
    return check(scene)
def check(scene):
    c=bpy.data.collections[COL];d=bpy.context.evaluated_depsgraph_get()
    assert {o.name for o in c.objects}=={BASE,*TILES,LIDS,GRASS}
    for o in c.objects:
        assert o.type=="MESH" and o["依据"]==SOURCE
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    from refine_northroad_surface import COL as FLATCOL,FLOOR,local_bvh
    flat=FLATCOL in bpy.data.collections
    active=(FLOOR,)if flat else (BASE,*TILES)
    if flat:assert all(scene.objects[n].hide_render and scene.objects[n].hide_viewport for n in (BASE,*TILES))
    bv={o.name:local_bvh(o)for o in c.objects}
    def loc(name,x,y,h=.5):
        p,_,_,_=bv[name].ray_cast(Vector((x,y,h)),Vector((0,0,-1)),h+.15);return None if p is None else p.z
    def hit(x,y,h=.28):
        ok,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,h)),Vector((0,0,-1)),distance=h+.12)
        return (o.name,p.z)if ok else (None,None)
    tests=0
    olddat=old.sections(scene.objects[old.OLD])
    def lev(x):
        if x<=-21:return old.at(olddat,x)[2]
        if x<=SPLIT:return .05376-.00030*(x+21.)/(SPLIT+21.)
        return .05346+.00954*max(0,min(1,(x-SPLIT)/1.15))
    # Actual continuous broad cross sections, with old and new surfaces.
    for i in range(73):
        x=-20.68+i*.425
        if x>10.56:break
        for (a,lo,hi),(b,l2,h2) in zip(ROWS,ROWS[1:]):
            if a<=x<=b:break
        k=(x-a)/(b-a);so=lo+(l2-lo)*k;no=hi+(h2-hi)*k
        for j in range(11):
            y=so+(no-so)*(j+.5)/11
            if any(l<x<r and b<y<t for l,r,b,t in COVERS):continue
            n,z=hit(x,y)
            assert n in active and abs(z-lev(x))<.0035,(x,y,n,z);tests+=1
    for x,y in ((-6.85,236.9),(-6.57,241.3),(-2.13,236.7),(-2.10,241.0)):
        assert loc(TILES[3],x,y) is not None,(x,y);tests+=1
    for x,y in ((-7.29,239.55),(-7.14,239.55),(-7.27,239.80)):
        assert loc(TILES[3],x,y) is None,(x,y);tests+=1
        assert any(loc(k,x,y) is not None for k in TILES[:3]),(x,y);tests+=1
    for l,r,b,t in COVERS:
        x,y=(l+r)/2,(b+t)/2
        assert loc(BASE,x,y) is None and all(loc(k,x,y)is None for k in TILES)
        n,z=hit(x,y);assert n==LIDS and .063<z<.066,(x,y,n,z);tests+=6
    # Old protected seam at x=-21..-20.79, actual newer seam 0.21m
    # eastwards: no gap, no artificial overlay in prior control rays.
    keep=joins=0
    for i in range(9):
        a,b,_=old.old_section(scene.objects[old.OLD],-21.)
        y=a+(b-a)*(i+.5)/9;zz=[]
        for x in (-21.08,-21.02,-20.98,-20.91,-20.83,-20.795,-20.785,-20.76,-20.70):
            n,z=hit(x,y)
            assert n in (old.OLD,*old.NEW,*active),(x,y,n,z)
            if -21.<x<SPLIT:assert n==old.OLD,(x,y,n);keep+=1
            assert .050<z<.0635,(x,y,n,z);zz.append(z);joins+=1
        assert max(abs(a-b)for a,b in zip(zz,zz[1:]))<.0035,zz
    # Shoulders of old taper: walk across without bare triangle.
    for x in (-25.70,-24.7,-23.9,-22.7,-21.6,-21.08,-20.91):
        a,b,_=old.at(olddat,x) if x<=-21 else old.old_section(scene.objects[old.OLD],x)
        for y in (a-.06,a+.06,b-.06,b+.06):
            n,z=hit(x,y);assert n in (old.OLD,*old.NEW,*active),(x,y,n,z);joins+=1
    # East exact stable original edge and new west side.
    for y in (236.,237.5,238.4,239.6,240.8,242.1,242.8,243.5,244.2):
        x=10.6 if y<=242.25 else 10.6+(y-242.25)*2.9/2.65
        for v in (-.12,-.024,.024,.12):
            n,z=hit(x+v,y);assert (n in active if v<0 else n.startswith("B022东南广场 · ")),(x,y,v,n,z)
            assert abs(z-.063)<.0035;joins+=1
    for x,y in ((-23.,245.9),(-10.,245.95),(2.,246.2),(6.,246.0),(-10.,228.),(5.,232.0),(11.5,240.0),(40.5,229.0)):
        n,z=hit(x,y);assert n not in bv and n not in active,(x,y,n,z);keep+=1
    for x,y in ((-19.,243.6),(-9.,244.3),(0.,244.65)):
        n,z=hit(x,y);assert n==GRASS,(x,y,n,z);tests+=1
    return {"editable_meshes":len(c.objects),"visible_dark_inlays":2,"visible_square_covers":2,"physical_paving_probes":tests,"actual_old_join_probes":joins,"old_protected_or_outside":keep,"bounded_x_m":[-25.9,round(EAST[-1][0],2)],"all_old_objects_retained":True}
