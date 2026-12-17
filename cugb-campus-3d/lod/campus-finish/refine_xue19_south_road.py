"""Evidence-bounded east-west frontage south of B012 (学19楼)."""
from math import ceil
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OLD="residential · w437731462"
BRANCH="residential · w437731463"
COL="学19南侧 · 教14对面实景断面"
ROAD="学19南侧 · 连续校准车行铺面"
NORTH="学19南侧 · 北缘石"
SOUTH="学19南侧 · 南缘石"
WALK_N="学19南侧 · 北侧蓝边步行铺面"
WALK_S="学19南侧 · 南侧浅灰步道"
SOURCE=("校方总图/217688 第3页；校方实景074/6664844与075/6664843（北、西、南面）；"
        "Wayback 34007/41468及当前World Imagery；非施工测量")
A,B=181.2,209.80
CA,CB=194.0,200.05
WA,WB=192.45,201.65
NOMINAL=7.65
SLOW=2.18
ZW=.143
OLDZ=.052

def clamp(t):
    return max(0., min(1.,t))

def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)

def coords(o):
    return [o.matrix_world@v.co for v in o.data.vertices]

def crosscut(p,x):
    found=[]
    for f in p:
        for v,w in zip(f,f[1:]+f[:1]):
            if (v.x<=x<w.x) or (w.x<=x<v.x):
                found.append(v.y+(w.y-v.y)*(x-v.x)/(w.x-v.x))
    if not found:raise ValueError(f"Original pavement bounds unavailable at {x:g}")
    return min(found),max(found)

def old_polys(ob):
    pts=coords(ob)
    return [[pts[i] for i in p.vertices] for p in ob.data.polygons]

def plerp(x,a,b,t):
    return a*(1.-t)+b*t

def full(x):
    north=276.51+.023*(x-197.0)
    return (north-NOMINAL,north)

def weight(x):
    return smooth((x-A)/(CA-A))*smooth((B-x)/(B-CB))

def profile(x,old):
    w=weight(x)
    v=full(x)
    o=crosscut(old,x)
    return tuple(plerp(x,o[i],v[i],w) for i in (0,1))

def clip_old(poly,x,left):
    vertices=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        a_in=(a.x<=x) if left else (a.x>=x)
        b_in=(b.x<=x) if left else (b.x>=x)
        if a_in:vertices.append(a)
        if a_in!=b_in:
            vertices.append(a+(b-a)*((x-a.x)/(b.x-a.x)))
    cleaned=[]
    for v in vertices:
        if not cleaned or (cleaned[-1]-v).length>1e-7:cleaned.append(v)
    if len(cleaned)>1 and (cleaned[0]-cleaned[-1]).length<=1e-7:cleaned.pop()
    return cleaned

def newmesh(name,verts,faces,mats):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    if m.validate(verbose=False):raise ValueError(f"Invalid mesh: {name}")
    for mat in mats:m.materials.append(mat)
    m.update()
    return m

def mesh_object(c,n,v,f,mats):
    data=newmesh(n,v,f,mats)
    o=bpy.data.objects.new(n,data);c.objects.link(o)
    o["来源"]=SOURCE
    return o

def clip_reference(ob):
    wp=coords(ob)
    inv=ob.matrix_world.inverted()
    old=ob.data
    v=[];f=[];inds=[]
    for p in old.polygons:
        poly=[wp[i] for i in p.vertices]
        for x,left in ((A,True),(B,False)):
            sub=clip_old(poly,x,left)
            if len(sub)<3:continue
            k=len(v)
            v.extend(inv@q for q in sub)
            f.append(tuple(range(k,k+len(sub))))
            inds.append(p.material_index)
    m=newmesh(old.name+" · 保留西东接线",v,f,old.materials)
    for p,i in zip(m.polygons,inds):p.material_index=i
    return m

def seq(a,b,d=.24):
    count=ceil((b-a)/d)
    return [a+(b-a)*i/count for i in range(count+1)]

def mat(name,color):
    m=bpy.data.materials.get(name)
    if m is not None:return m
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1.)
    m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs["Base Color"].default_value=(*color,1.)
    n.inputs["Roughness"].default_value=.90
    return m

def strip(c,name,L,limits,elev,m):
    v=[];f=[]
    for x in L:
        a,b=limits(x)
        v.extend(((x,a,elev(x)),(x,b,elev(x))))
    for i in range(0,len(v)-2,2):f.append((i,i+2,i+3,i+1))
    return mesh_object(c,name,v,f,[m])

def slab(c,name,L,limits,elev,m):
    v=[]
    for x in L:
        a,b=limits(x);z=elev(x)
        v.extend(((x,a,z),(x,b,z),(x,a,-.036),(x,b,-.036)))
    f=[(0,1,3,2),tuple(len(v)-i for i in (4,2,1,3))]
    for i in range(0,len(v)-4,4):
        f.extend(((i,i+4,i+5,i+1),(i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3),(i+2,i+3,i+7,i+6)))
    return mesh_object(c,name,v,f,[m])

def top(x):
    return OLDZ+.0012*weight(x)

def walk_top(x):
    end=smooth((x-WA)/.49)*smooth((WB-x)/.49)
    return top(x)+end*(ZW-top(x))

def curb_shape(north, x):
    # The curb toe is outside measured open paving. The curb block is 15 cm
    # wide as a modeling detail; the finished road width excludes its top.
    low,high=full(x)
    if north:
        return high+.001,high+.151
    return low-.151,low-.001

def apron(c,name,north,old,material):
    # The actual north curb borders the continuous tiled front court, not
    # a separate raised island. Extend the supported hardstand inward into
    # its blank existing grade, without editing or approaching stair mesh.
    a,b=(182.8,205.85) if north else (181.8,202.50)
    V=[];F=[]
    depth = 7.60 if north else 2.55
    across=(0.,.08,.15,.24,.31,.41,.51,.65,.78,.89,1.)
    zeros= -.0195
    for x in seq(a,b,.23):
        l,u=profile(x,old)
        ext=smooth((x-a)/5.8)*smooth((b-x)/4.45)
        e=smooth((x-a)/3.05)*smooth((b-x)/1.42)
        w=.16+depth*ext
        toe=(u+.141) if north else (l-.142)
        for t in (across if north else across[::-1]):
            y=toe+w*t*(1 if north else -1)
            z=zeros+e*(ZW-zeros)*smooth((1.-t)/(.66 if north else .72))
            V.append((x,y,z))
    size=len(across)
    for r in range(len(V)//size-1):
        z=r*size
        for k in range(size-1):
            n=z+k
            F.append((n,n+size,n+size+1,n+1))
    return mesh_object(c,name,V,F,[material])

def curb(c,name,xa,xb,north,M,join_mat):
    blocks=max(1,round((xb-xa)/.60))
    V=[];F=[];inds=[]
    for i in range(blocks):
        x=xa+(xb-xa)*i/blocks
        e=xa+(xb-xa)*(i+1)/blocks
        a,b=curb_shape(north,x)
        y,z=curb_shape(north,e)
        k=len(V)
        for xx,l,u in ((x,a,b),(e,y,z)):
            # Small vertical butt seams, not gaps across the route.
            V.extend(((xx,l,.023),(xx,u,.023),(xx,l+.012,.152),(xx,u-.012,.152)))
        F.extend(tuple(k+j for j in reversed(face)) for face in ((0,1,3,2),(4,6,7,5),(0,4,5,1),
                                                        (0,2,6,4),(1,5,7,3),(2,3,7,6)))
        inds.extend((1,1,0,0,0,0))
    o=mesh_object(c,name,V,F,[M,join_mat]);o["断面边界"]="车行铺面结束位置，不含青石缘石本体宽"
    for p,j in zip(o.data.polygons,inds):p.material_index=j
    mod=o.modifiers.new("实景石缘轻倒角","BEVEL");mod.width=.012;mod.segments=2;mod.affect="EDGES";mod.limit_method="ANGLE"
    return o

def raised_trim(x,d,e):
    lo,hi=full(x)
    return (hi+d,hi+e)

def qa_bvh(s, ignore=()):
    faces=[];pts=[];who=[]
    for o in s.objects:
        if o.type!="MESH" or not o.visible_get() or o.hide_render or o.name in ignore:continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box]
        if (max(v.x for v in bb)<A-3 or min(v.x for v in bb)>B+3 or
            max(v.y for v in bb)<265 or min(v.y for v in bb)>280 or
            min(v.z for v in bb)>.211 or max(v.z for v in bb)<-.11):continue
        v=coords(o)
        mp={}
        for f in o.data.polygons:
            q=[v[i] for i in f.vertices]
            if (max(p.x for p in q)<A-3 or min(p.x for p in q)>B+3 or
                max(p.y for p in q)<265 or min(p.y for p in q)>280 or
                min(p.z for p in q)>.21 or max(p.z for p in q)<-.11):continue
            p=[]
            for i in f.vertices:
                if i not in mp:mp[i]=len(pts);pts.append(v[i])
                p.append(mp[i])
            faces.append(p);who.append(o.name)
    return BVHTree.FromPolygons(pts,faces),who

def probe(q,x,y):
    mesh,names=q
    p,n,i,t=mesh.ray_cast(Vector((x,y,.211)),Vector((0,0,-1)),.318)
    return (names[i],p.z,n.z) if p is not None else (None,None,None)

def apply_xue19_south(s):
    if s.collection.children.get(COL):return verify_xue19_south(s)
    old=s.objects.get(OLD)
    if old is None or not old.data.materials or not any(o.get("档案编号")=="B012" for o in s.objects):
        raise ValueError("Need the official B012 scene and its original 5 m mapped frontage")
    p=old_polys(old)
    for x in (A,193.5,197.0,200.5,B):
        y0,y1=crosscut(p,x)
        if not 4.97<y1-y0<5.02:raise ValueError(("Old baseline width differs",x,y1-y0))
    zmin,zmax=min(v.z for f in p for v in f),max(v.z for f in p for v in f)
    if max(abs(zmin-OLDZ),abs(zmax-OLDZ))>.0004:raise ValueError("Old frontage is not the same elevation")
    group=bpy.data.collections.new(COL);s.collection.children.link(group)
    group["来源"]=SOURCE
    group["可核局部"]="194.0≤x≤200.05 m。其西东侧短段只是接现有路，不由此认定其他路段宽。"
    group["局部石缘间净铺面 m"]=NOMINAL
    group["黄线间通行区约 m"]=round(NOMINAL-SLOW-.16,2)
    original=old.data
    try:
        asphalt=old.data.materials[0]
        paths=mat("学19 · 岩灰细格步道",(0.48,.46,.425))
        court=mat("学19 · 米灰方砖浅铺面",(.54,.53,.48))
        blue=mat("学19 · 青蓝方砖嵌条",(.189,.344,.433))
        stone=mat("学19 · 低青灰花岗岩缘石",(.322,.332,.319))
        seam=mat("学19 · 石缘竖缝",(.185,.189,.173))
        paint=mat("学19 · 实景土黄边涂",(.66,.463,.077))
        old.data=clip_reference(old)
        o=strip(group,ROAD,seq(A,B),lambda x:profile(x,p),top,asphalt)
        o["原道路对象"]=OLD
        o["新增车道线"]="未新增中心分道线，南侧窄带性质没有按车道登记"
        curb(group,NORTH,CA,CB,True,stone,seam)
        curb(group,SOUTH,CA,CB,False,stone,seam)
        apron(group,WALK_N,True,p,court)
        apron(group,WALK_S,False,p,paths)
        strip(group,"学19南侧 · 广场边蓝砖（非车道线）",seq(CA,CB),lambda x:raised_trim(x,.82,1.065),
              lambda x:walk_top(x)+.0014,blue)
        strip(group,"学19南侧 · 北侧紧贴路缘黄线",seq(CA+.10,CB-.08),lambda x:raised_trim(x,-.249,-.071),
              lambda x:top(x)+.0015,paint)
        strip(group,"学19南侧 · 南侧外缘黄短线",seq(199.31,200.01),lambda x:(full(x)[0]+SLOW-.073,full(x)[0]+SLOW+.073),
              lambda x:top(x)+.0015,paint)
        bpy.context.view_layer.update()
        return verify_xue19_south(s)
    except Exception:
        tmp=old.data;old.data=original
        if tmp!=original and tmp.users==0:bpy.data.meshes.remove(tmp)
        for o in list(group.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(group)
        raise

def verify_xue19_south(s):
    c=s.collection.children[COL]
    assert len(c.objects)==8
    q=qa_bvh(s,tuple(o.name for o in c.objects if "黄" in o.name or "蓝砖" in o.name))
    probes=0;side=0;ties=0
    for x in seq(CA+.14,CB-.14,.18):
        l,u=full(x)
        for t in (.025,.099,.22,.33,.5,.65,.78,.91,.975):
            n,z,nz=probe(q,x,l+(u-l)*t)
            assert n==ROAD and abs(z-top(x))<.002 and nz>.99,(x,t,n,z)
            probes+=1
        for y,name in ((l-.070,SOUTH),(u+.070,NORTH),(l-.38,WALK_S),(u+.38,WALK_N),(u+1.62,WALK_N)):
            n,z,nz=probe(q,x,y)
            assert n==name and z and z>.114 and nz>.94,(x,y,n,z,nz,name)
            side+=1
        for y in (l-.20,u+.20):
            # The 0.2 m outside-edge control must not read carriageway
            n,z,nz=probe(q,x,y)
            assert n!=ROAD,(x,y,n)
    for edge in (A,B):
        for x in (edge-.55,edge-.13,edge-.022,edge+.022,edge+.13,edge+.55):
            q0=full(x)
            center=270.5+.021*(x-187)
            for dy in (-1.48,0.,1.48):
                n,z,nz=probe(q,x,center+dy)
                assert n in (ROAD,OLD,BRANCH) and .05<z<.057 and nz>.94,(x,n,z,nz)
                ties+=1
    return dict(curb_width_m=NOMINAL,inner_yellow_m=round(NOMINAL-SLOW-.16,2),
                continuous_carriageway=probes,curb_and_walk=side,outside_ties=ties)
if __name__=="__main__":
    import sys
    a=sys.argv[sys.argv.index("--")+1:]
    s=bpy.context.scene
    if a[0]=="verify":
        print("XUE19 ROAD REOPEN",verify_xue19_south(s),flush=True)
    else:
        if a[0]==bpy.data.filepath:raise ValueError("Will not overwrite input")
        print("XUE19 ROAD APPLIED",apply_xue19_south(s),flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=a[0],compress=True)
