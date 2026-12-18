"""Calibrate the Qiuzhen opening east of Zhongbei without replacing older road meshes."""
from bisect import bisect_right
from functools import lru_cache
from math import ceil,pi,sin,cos,sqrt
import bpy
from mathutils import Vector

COL="求真路西口 · 中北路至学19前"
OLD="residential · w437731462"
OLD_MAIN="北向接驳 · 中段连续沥青"
OLD_WALK="中北路北段 · 两侧灰砖人行空间"
A,B=132.79,163.40
PAVING="求真路西口 · 浅灰通达铺面"
SOUTH="求真路西口 · 锅炉房前的窄砖步道"
NORTH="求真路西口 · 贴既有人行道的缓接"
CURB_S="求真路西口 · 南侧浅赭缘石"
CURB_N="求真路西口 · 北侧灰色短缘石"
PAINT="求真路西口 · 近缘磨旧黄边"
BALLS=tuple(f"求真路西口 · 浅石隔球 {i:02d}" for i in range(1,5))
NAMES={PAVING,SOUTH,NORTH,CURB_N,CURB_S,PAINT,*BALLS}
BALL_LAYOUT=((136.67,265.56,.278),(136.49,267.66,.291),(136.32,269.79,.282),(136.16,271.94,.295))
SRC=("校方077/6664841(f,l,r)与078/6664840(f,r)及079/6664839；"
     "Google z19、Esri Wayback 34007 同范围原生片；工程拟合，不作为测绘。")
# 077/f,l show the curb and yellow edge on a straight datum parallel to
# B066's north wall. The corner at the stone row is a separate movement.
# Native aerial hard-edge anchors are used on the visible north side;
# the shadowed end only returns to the extant service road, without tracing
# a roof shadow. Offsets are approximate, not new surveyed curb coordinates.
WALL_W=(141.953,260.583)
WALL_E=(171.105,261.112)
WALL_SLOPE=(WALL_E[1]-WALL_W[1])/(WALL_E[0]-WALL_W[0])
S_W,S_E=137.8,153.3
N_W,N_E=137.55,151.2
N_SLOPE=-.008
ALIGN_STATIONS=(S_W,N_W,N_E,S_E)
CURVE_SURFACES=frozenset((PAVING,SOUTH,NORTH,CURB_N,CURB_S,PAINT))
SRC+=" 校正：保留实景直边，平滑转口；不把东侧阴影当路缘。"

def step(x):
    t=max(0.,min(1.,x))
    return t*t*(3.-2.*t)

def mix(a,b,t):return a+(b-a)*t

def stations(a,b,step0=.2,knots=()):
    n=max(1,ceil((b-a)/step0))
    x=sorted((*(mix(a,b,k/n)for k in range(n+1)),*(k for k in knots if a<k<b)))
    return tuple(q for j,q in enumerate(x) if j==0 or q-x[j-1]>.00021)

def world(o):return tuple(o.matrix_world@p.co for p in o.data.vertices)

def old_profile(scene):
    o=scene.objects[OLD]
    assert o.type=='MESH' and 390<=len(o.data.vertices)<=425
    vv=world(o); assert max(p.x for p in vv)>300.
    pairs=[(vv[e.vertices[0]],vv[e.vertices[1]]) for e in o.data.edges]
    def xy(x):
        yy=[a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x) for a,b in pairs
            if min(a.x,b.x)<=x<max(a.x,b.x)]
        assert yy,('No existing Qiuzhen polygon spanning',x)
        low,hi=min(yy),max(yy)
        assert 4.98<hi-low<5.025,(x,low,hi)
        return low,hi
    assert .051<vv[0].z<.053
    assert all(scene.objects.get(n) for n in (OLD_MAIN,OLD_WALK))
    return xy,vv[0].z

def wall_y(x):
    return WALL_W[1]+WALL_SLOPE*(x-WALL_W[0])


def hermite(e0,e1,x):
    a,y0,m0=e0; b,y1,m1=e1
    h=b-a
    t=max(0.,min(1.,(x-a)/h))
    # m0 and m1 are world-space tangents, in metres / metre.
    # A straight interval has its exact same derivative at both ends.
    return mix(y0,y1,t*t*(3.-2.*t))+h*t*(1.-t)*((1.-t)*m0-t*m1)


@lru_cache(maxsize=8)
def _rows(old):
    b=old(B)
    l=old(B-.09);r=old(B+.09)
    slopes=tuple((y1-y0)/.18 for y0,y1 in zip(l,r))
    assert all(-.03<m<.07 for m in slopes),slopes
    return (
        ((A,266.28,0.),
         (S_W,wall_y(S_W)+3.876,WALL_SLOPE),
         (S_E,wall_y(S_E)+3.876,WALL_SLOPE),
         (B,b[0],slopes[0])),
        ((A,272.96,0.),
         (N_W,273.455,N_SLOPE),
         (N_E,273.455+N_SLOPE*(N_E-N_W),N_SLOPE),
         (B,b[1],slopes[1])),
    )


def bounds(x,old):
    result=[]
    for rows in _rows(old):
        if x<=rows[1][0]:j=0
        elif x<=rows[2][0]:j=1
        else:j=2
        result.append(hermite(rows[j],rows[j+1],x))
    return tuple(result)

def h(x,ref):
    # In the old north–south road extent this stays below its .056 m surface.
    # At the opposite end it matches the preserved service road without a lip.
    return ref+.0030*step((x-A+.72)/2.15)*(1.-.94*step((x-159.8)/(B-159.8)))

def material(s,name):
    o=s.objects[name]
    assert o.type=='MESH' and o.data.materials and o.data.materials[0]
    return o.data.materials[0]

def mesh(c,name,verts,faces,mats,ms=()):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    if m.validate(verbose=False):raise ValueError(("Invalid Qiuzhen opening mesh",name))
    for q in mats:m.materials.append(q)
    if ms:
        assert len(ms)==len(m.polygons)
        for p,j in zip(m.polygons,ms):p.material_index=j
    m.update()
    o=bpy.data.objects.new(name,m);c.objects.link(o);o["来源"]=SRC
    return o

def strip(c,name,xs,section,mat,close=False):
    verts=[];faces=[];N=None
    for i,x in enumerate(xs):
        t=section(x)
        if i==0:N=len(t)
        assert len(t)==N
        verts.extend((x,y,z)for y,z in t)
        if i:
            k=(i-1)*N
            faces.extend((k+j,k+N+j,k+N+j+1,k+j+1)for j in range(N-1))
    if close:
        n=len(verts)
        verts.extend((x,y,-.033)for x,y,z in verts.copy())
        faces.extend(tuple(n+k for k in reversed(f))for f in faces.copy())
        border=(*range(0,n,N),*range(n-N+1,n),*range(n-N-1,0,-N),*range(N-2,0,-1))
        faces.extend((j,i,i+n,j+n)for i,j in zip(border,(*border[1:],border[0])))
    return mesh(c,name,verts,faces,(mat,))

def shoulder(side,x,old):
    lo,hi=bounds(x,old)
    edge=(lo,hi)[side>0]
    if side<0:
        start=135.36; tangent=139.18; fade=152.9; end=161.90
        line=wall_y(x)+.991
        if x<tangent:
            outer=hermite((start,265.67,-.43),(tangent,wall_y(tangent)+.991,WALL_SLOPE),x)
        else:
            outer=mix(line,edge-.041,step((x-fade)/(end-fade)))
    else:
        start=133.08; tangent=137.55; fade=152.4; end=161.83
        ns=-.0165
        line=275.064+ns*(x-tangent)
        if x<tangent:
            outer=hermite((start,274.10,.29),(tangent,275.064,ns),x)
        else:
            outer=mix(line,edge+.041,step((x-fade)/(end-fade)))
    # A smoothly limited shoulder never folds through the paved edge.
    minimum=.035
    raw=(outer-edge)*side
    gap=.5*(raw+minimum+sqrt((raw-minimum)**2+.006**2))
    return edge,edge+side*gap

def stone(c,n,x,y,z,r,mat):
    # Slightly flattened granite spheroid on a low purpose-built round foot.
    sections=19;around=36;rz=.282 if r>.28 else .266
    v=[(x,y,z+.302-rz),(x,y,z+.302+rz)];f=[]
    for n0 in range(1,sections):
        a=pi*n0/sections;v.extend((x+r*sin(a)*cos(2*pi*k/around),y+r*sin(a)*sin(2*pi*k/around),
                                   z+.302-rz*cos(a)) for k in range(around))
    for k in range(around):
        j=(k+1)%around; f.append((0,2+j,2+k))
        for row in range(sections-2):
            m=2+row*around;f.append((m+k,m+j,m+around+j,m+around+k))
        m=2+(sections-2)*around;f.append((1,m+k,m+j))
    # Stone sits on a 48mm tall circular seat, not on one mesh point.
    e=len(v);nseg=24
    for t,R in ((0.,.172),(.014,.184),(.043,.156)):
        v.extend((x+R*cos(2*pi*k/nseg),y+R*sin(2*pi*k/nseg),z+t)for k in range(nseg))
    f.extend((e+k,e+(k+1)%nseg,e+nseg+(k+1)%nseg,e+nseg+k)for k in range(nseg))
    f.extend((e+nseg+k,e+nseg+(k+1)%nseg,e+2*nseg+(k+1)%nseg,e+2*nseg+k)for k in range(nseg))
    f.extend((tuple(e+k for k in reversed(range(nseg))),tuple(e+2*nseg+k for k in range(nseg))))
    o=mesh(c,n,v,f,(mat,))
    for p in list(o.data.polygons)[:around*sections]:p.use_smooth=True
    return o

def _properties(c):
    c["范围"]="校正原西口6块铺面、路缘与黄边；四个石球、中北路主线、B066、学19 L梯原位保留。"
    c["口径"]="原模板 5m；有证据常段约8.7–9.1m，为铺装宽度、不是车道宽，东端向既有道路渐接。"
    c["参考"]=SRC


def _surfaces(s,c,old,z):
    mat0=bpy.data.materials.get("求真西口 · 实景浅中灰地坪")
    if not mat0:
        mat0=bpy.data.materials.new("求真西口 · 实景浅中灰地坪");mat0.diffuse_color=(.385,.378,.348,1.)
        mat0.use_nodes=True;b=mat0.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value=mat0.diffuse_color;b.inputs['Roughness'].default_value=.85
    xx=stations(A,B,.18,ALIGN_STATIONS)
    strip(c,PAVING,xx,lambda x: ((bounds(x,old)[0],h(x,z)),(bounds(x,old)[1],h(x,z))),mat0,True)
    mats={-1:material(s,OLD_WALK),1:material(s,OLD_WALK)}
    edge_mat=material(s,"中北路北段 · 外缘低道牙 · 斑马线降口")
    for side,n,kn,aa,bb in ((-1,SOUTH,CURB_S,135.36,161.90),(1,NORTH,CURB_N,133.08,161.83)):
        def surface(x):
            ae,outer=shoulder(side,x,old)
            u=step((x-aa)/1.7)*(1.-step((x-(152.60 if side<0 else 154.60))/1.70))
            lip=.058*u if side<0 else .048*u
            # A paved return without a wall crossing either the street mouth or recess.
            return tuple(sorted(((ae-side*.014,h(x,z)+.00011),(ae+side*min(.18,abs(outer-ae)*.32),
                                 h(x,z)+lip),(outer,h(x,z)+lip*.71))))
        strip(c,n,stations(aa,bb,.204),surface,mats[side])
        def kline(x):
            a,b=shoulder(side,x,old)
            u=step((x-p)/.85)*step((q-x)/.95)
            # Keep the original B066 entrance step and its approach unobstructed.
            B066clear=(1.-step((x-144.80)/.53)*step((147.88-x)/.49)) if side<0 else 1.
            top=h(x,z)+((.074 if side<0 else .054)*u*B066clear)
            pts=((a-side*.012,h(x,z)-.003),(a+side*.025,top),(a+side*.176,top-.007))
            return pts if side>0 else pts[::-1]
        # The convergence nose at the existing Zhongbei sidewalk stays flat.
        p,q=(137.15,153.42) if side<0 else (137.66,155.42)
        strip(c,kn,stations(p,q,.16),kline,edge_mat)
    def paint(x):
        y=bounds(x,old)[0]+.225
        return ((y-.039,h(x,z)+.0035),(y+.039,h(x,z)+.0035))
    strip(c,PAINT,stations(141.48,S_E,.188),paint,material(s,"中北路北段 · 中轴双黄线"))
    assert CURVE_SURFACES <= {o.name for o in c.objects}


def apply_qiuzhen_west_mouth(s):
    if s.collection.children.get(COL):raise ValueError("Qiuzhen west already present")
    old,z=old_profile(s)
    assert abs(old(143.)[0]-266.47)<.16,(old(143.))
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    _properties(c)
    _surfaces(s,c,old,z)
    edge_mat=material(s,"中北路北段 · 外缘低道牙 · 斑马线降口")
    for n,(x,y,r) in zip(BALLS,BALL_LAYOUT):
        assert 264.85<y<272.85 and bounds(x,old)[0]+r<y<bounds(x,old)[1]-r
        stone(c,n,x,y,h(x,z),r,edge_mat)
    assert {o.name for o in c.objects}==NAMES
    bpy.context.view_layer.update()
    return c


def realign_saved_qiuzhen_west_mouth(s):
    """Upgrade the six scoped meshes in a copy of an already generated model."""
    c=s.collection.children.get(COL)
    assert c and {o.name for o in c.objects}==NAMES
    old,z=old_profile(s)
    for name in CURVE_SURFACES:
        o=c.objects[name]
        assert len(o.users_collection)==1 and o.type=="MESH" and o.data.users==1,name
        m=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.meshes.remove(m)
    _properties(c)
    _surfaces(s,c,old,z)
    assert {o.name for o in c.objects}==NAMES
    bpy.context.view_layer.update()
    return c


def proved_middle_interface(s):
    """Allow only the precisely reconstructed pavement and four evidenced stones at the older cross check."""
    c=s.collection.children.get(COL)
    if c is None and all(s.objects.get(n) is None for n in (PAVING,*BALLS)):
        return (),()
    assert c and {o.name for o in c.objects}==NAMES
    assert all(c.objects.get(n)==s.objects.get(n) for n in (PAVING,*BALLS))
    old,z=old_profile(s)
    o=s.objects[PAVING];v=world(o);xs=stations(A,B,.18,ALIGN_STATIONS)
    assert len(v)==4*len(xs) and min(q.x for q in v)>A-.00004 and max(q.x for q in v)<B+.00004
    for j,x in enumerate(xs):
        for i,y in enumerate(bounds(x,old)):
            q=v[2*j+i]
            assert abs(q.x-x)<.00005 and abs(q.y-y)<.00005 and abs(q.z-h(x,z))<.00005
            q=v[2*(len(xs)+j)+i]
            assert abs(q.x-x)<.00005 and abs(q.y-y)<.00005 and abs(q.z+.033)<.00005
    for n,(x,y,r) in zip(BALLS,BALL_LAYOUT):
        o=s.objects[n];pts=world(o);floor=h(x,z)
        assert len(pts)==722,(n,len(pts))
        assert o.data.materials[0]==material(s,"中北路北段 · 外缘低道牙 · 斑马线降口")
        for q in pts:
            assert ((q.x-x)**2+(q.y-y)**2)**.5<r+.00004 and floor-.00004<q.z<floor+.585
        assert abs(min(q.z for q in pts)-floor)<.00005 and max(q.z for q in pts)>floor+.566
    return (PAVING,),BALLS
