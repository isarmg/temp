"""B012 side stair wells: widened L routes and separately placed rail runs.

Both verified arrows are literal stairs. The first run touches the
side of the well below the open arcade. The second is pressed to the
original south stone wall's physical plane, including at the turn.
No above-grade wall is added to the arcades.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot
import bpy
from refine_dorm19_south_entry import HALF_WIDTH,PANO,TARGET,Parts,frame,mat,root_of

SCOPE="23m · 学19楼 · 南门两侧下行 B 层的室外梯井"
TAG="学19南门 B 层侧梯 · "
GROUND="OSM 校园地表"
MODEL_BASE="校园与街区模型底板"
BLADE="B012 · 左右外露梯井地面差集刀"
CUT="B012 · 南门两侧地平真实梯井"
GRADE=-.020
LOW=-2.038
EVIDENCE=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in (
    (63820795,"l"),(63820795,"f"),(63820795,"r"),(63820794,"r"),(63820794,"b")
)) + ("https://www.cugb.edu.cn/xynews/48762.jhtml","https://www.cugb.edu.cn/xynews/51419.jhtml")
MATERIALS={
    "core":("贯实承台的暖烟灰石质","6b675b",.85,0.,"7f7a6e"),
    "walk":("略暖的室外灰黄踏面","8e897c",.76,0.,"a29c8d"),
    "nose":("磨白踏步鼻边","a9a293",.77,0.,None),
    "inner":("楼侧旧暖灰水泥挡壁","7e7365",.88,0.,"8c8273"),
    "rail":("原广场外沿银栏","b1b5ac",.53,.47,None),
    "slope":("直跑转角扶手暖灰银","929189",.61,.27,None),
}

@dataclass(frozen=True)
class Plan:
    label: str
    wing_x: float
    head_y: float
    turn_north: float
    last_x: float
    old_treads: tuple[float,float]

    @property
    def side(self):return -1 if self.wing_x<0 else 1
    @property
    def widths(self):return tuple(1.5*v for v in self.old_treads)
    @property
    def open_x(self):return self.wing_x-self.side*self.widths[0]
    @property
    def back_y(self):return self.turn_north
    @property
    def front_y(self):return self.back_y+self.widths[1]
    @property
    def start(self):return ((self.wing_x+self.open_x)/2,self.head_y)
    @property
    def corner(self):return (self.start[0],(self.back_y+self.front_y)/2)
    @property
    def bottom(self):return (self.last_x,self.corner[1])
    @property
    def steps(self):return (5,8)
    @property
    def rise(self):return (GRADE-LOW)/sum(self.steps)
    @property
    def knee_z(self):return GRADE-self.steps[0]*self.rise

# X east, Y south. Old slab widths are read from 696becc's actual meshes,
# excluding the 2 mm join hidden inside the old southern wall extension.
# X is registered to the real short wing face at Y=1.24 at courtyard level;
# it is not a claim that the overlying arcade has a wall along this line.
PLANS=(
    Plan("西",-18.5455,5.25,.2015,-12.4855,(1.390,1.5935)),
    Plan("东",18.5460,5.18,.2015,12.3160,(1.360,1.5585)),
)
BOTTOM_FORWARD=.860
GUARD_SETBACK=.072
WING_CHECK_Y=1.240
RAIL_RADIUS=.022
WALK_RIM="井边保留挡土面"
SOUTH_BASE="底座深灰横段"
SOUTH_BACKING="同原南墙面下接"
EDGE_JOIN=.002

def original_south_base(scene,f):
    ob,=[o for o in bpy.data.collections[TARGET].objects if o.name.split(".")[0]==SOUTH_BASE]
    assert scene.objects.get(ob.name)==ob and len(ob.data.materials)==1
    xyz=tuple(zip(*(f.local(ob.matrix_world@v.co) for v in ob.data.vertices)))
    assert all(abs(max(xyz[1])-p.back_y)<.00012 for p in PLANS)
    assert abs(min(xyz[2])+.010)<.00002
    return ob,min(xyz[2])
LEVEL_RAIL="横向直段临庭院栏杆"
LEVEL_POSTS="横栏直线立柱"
SLOPE_RAIL="竖跑斜栏随踏面下降"
SLOPE_POSTS="斜栏立柱"
SLOPE_FIX="斜栏踏面锚脚"

def grade_surfaces(scene):
    top=scene.objects[GROUND];foundation=scene.objects.get(MODEL_BASE)
    assert top.type=="MESH"
    zz=[(top.matrix_world@v.co).z for v in top.data.vertices]
    assert max(zz)-min(zz)<.00010
    return (top,foundation) if foundation else (top,)

def unit(a,b):
    x,y=b[0]-a[0],b[1]-a[1];n=hypot(x,y)
    assert n>.001
    return (x/n,y/n)

def translate(a,d,t):return (a[0]+d[0]*t,a[1]+d[1]*t)

def ortho(d):return (-d[1],d[0])

def rect(a,b,w):
    d=ortho(unit(a,b))
    xy=[translate(q,d,w*s) for q in (a,b) for s in (-1,1)]
    x,y=zip(*xy)
    return (min(x),max(x),min(y),max(y))

def route(p):
    a0=p.start
    d0,d1=(0.,-1.),(-float(p.side),0.)
    a1=translate(p.bottom,d1,-.380)
    b1=translate(p.bottom,d1,BOTTOM_FORWARD)
    k0=(p.start[0],p.front_y)
    k1=(p.open_x,p.corner[1])
    top_before=translate(a0,d0,-.603)
    w0,w1=p.widths
    upper=rect(top_before,a0,w0/2)
    lower=rect(a1,b1,w1/2)
    turning=(min(p.wing_x,p.open_x),max(p.wing_x,p.open_x),p.back_y,p.front_y)
    spans=((a0,k0,d0,p.steps[0],GRADE,w0),(k1,a1,d1,p.steps[1],p.knee_z,w1))
    layers=[turning,lower,*[rect(a,b,w/2) for a,b,_,_,_,w in spans]]
    assert min(x[2] for x in layers)==p.back_y and max(x[3] for x in layers)<5.3
    assert abs(p.bottom[0])-BOTTOM_FORWARD>HALF_WIDTH+1.0
    return upper,turning,lower,spans,layers

def approach(p):
    x,y=p.start
    return ((x,y+.955),(x,y+.42),(x,y+.075))

def straight_rails(p):
    # Two straight independent runs, one level along the court edge and
    # one sloping alongside the northbound flight. No corner bar joins them.
    _,_,end,runs,_=route(p)
    (a,b,_,_,_,w),_=runs
    x=p.open_x-p.side*.035
    level_y=p.front_y+GUARD_SETBACK
    x_end=end[1] if p.side<0 else end[0]
    return ((p.open_x-p.side*.055,level_y),(x_end,level_y)),((x,a[1]-.074),(x,b[1]+.042))

def mesh_union(g,name,mat_key,rects,z0,z1):
    """Exact rectilinear union: shared edges, no internal/coplanar cutter faces."""
    xs=sorted(set(round(a,6) for r in rects for a in r[:2]))
    ys=sorted(set(round(a,6) for r in rects for a in r[2:]))
    cells=set()
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        for j,(c,d) in enumerate(zip(ys,ys[1:])):
            x=(a+b)/2;y=(c+d)/2
            if any(lo<x<hi and back<y<front for lo,hi,back,front in rects):cells.add((i,j))
    verts=[];ids={};faces=[]
    def v(i,j,k):
        q=(i,j,k)
        if q not in ids:ids[q]=len(verts);verts.append(g.f.p(xs[i],ys[j],(z0,z1)[k]))
        return ids[q]
    for i,j in sorted(cells):
        loop=((i,j),(i,j+1),(i+1,j+1),(i+1,j))
        faces.append(tuple(v(a,b,1) for a,b in loop));faces.append(tuple(v(a,b,0) for a,b in reversed(loop)))
        for (a,b),(c,d),neighbor in zip(loop,loop[1:]+loop[:1],((i-1,j),(i,j+1),(i+1,j),(i,j-1))):
            if neighbor not in cells:faces.append((v(a,b,0),v(c,d,0),v(c,d,1),v(a,b,1)))
    assert verts and faces
    g.mesh(name,mat_key,verts,faces)

def open_rims(g,name,rects,facade_y):
    # Visible well edges need inner returns, not a black cut face into the
    # all-campus foundation. This rim follows the L union but preserves
    # the connection at grade on the start pad and the short run's end.
    X=sorted(set(round(a,5) for r in rects for a in r[:2]))
    Y=sorted(set(round(a,5) for r in rects for a in r[2:]))
    for i,(a,b) in enumerate(zip(X,X[1:])):
        for j,(c,d) in enumerate(zip(Y,Y[1:])):
            mid=((a+b)/2,(c+d)/2)
            if not any(x0<mid[0]<x1 and y0<mid[1]<y1 for x0,x1,y0,y1 in rects):continue
            edges=((a,a,c,d,(-1,0)),(b,b,c,d,(1,0)),(a,b,c,c,(0,-1)),(a,b,d,d,(0,1)))
            for x0,x1,y0,y1,(nx,ny) in edges:
                x=(x0+x1)/2+.003*nx;y=(y0+y1)/2+.003*ny
                if any(p0<x<p1 and q0<y<q1 for p0,p1,q0,q1 in rects):continue
                # At the north joint the original south facade is continued
                # downwards. There is no second fake parallel well wall there.
                if ny<0 and abs(y0-facade_y)<.000011:continue
                # The y/x bound skirt is outside the path, even around the inside elbow.
                bb=(min(x0-.001,x0+nx*.030),max(x1+.001,x1+nx*.030),
                    min(y0-.001,y0+ny*.030),max(y1+.001,y1+ny*.030))
                box(g,name,"inner",bb,LOW-.237,GRADE-.004)

def box(g,name,m,b,z0,z1):
    g.box(name,m,*b,z0,z1)

def guard(g,p):
    root=TAG+p.label+" · "
    (a,b),(u,v)=straight_rails(p)
    for z in (.115,.737,.884):
        g.rod(root+LEVEL_RAIL,"rail",(*a,z),(*b,z),.019,8)
    length=hypot(b[0]-a[0],b[1]-a[1])
    n=max(2,round(length/.18));dd=unit(a,b)
    for j in range(n+1):
        xy=translate(a,dd,length*j/n)
        g.rod(root+LEVEL_POSTS,"rail",(*xy,GRADE-.011),(*xy,.884),.023 if j%5==0 or j==n else .013,8)
    # This rail follows the real pitch rather than staying at plaza level.
    top,low=GRADE,p.knee_z
    z=lambda y:top+(low-top)*(p.head_y-y)/(p.head_y-p.front_y)
    for h,r in ((.906,RAIL_RADIUS),(.51,.016)):
        g.rod(root+SLOPE_RAIL,"slope",(*u,z(u[1])+h),(*v,z(v[1])+h),r,8)
    l=p.head_y-p.front_y;dx=-p.side
    for i in range(p.steps[0]):
        y=p.head_y-(i+.54)*l/p.steps[0]
        tread=GRADE-(i+1)*p.rise
        x=u[0]
        g.rod(root+SLOPE_POSTS,"slope",(x,y,tread+.019),(x,y,z(y)+.904),.020,8)
        # A short fitted side bracket reaches the actual step. It does not
        # create another handrail on the wall or across the starting mouth.
        g.rod(root+SLOPE_FIX,"slope",(x,y,tread+.021),(x-dx*.092,y,tread+.021),.020,8)
        fx=x-dx*.080
        g.box(root+SLOPE_FIX,"slope",fx-.029,fx+.029,y-.038,y+.038,tread-.006,tread+.024)

def draw(g,p,facade_bottom):
    up,knee,low,spans,cuts0=route(p);root=TAG+p.label+" · "
    knife=[(a-.020,b+.020,c-.020,d+.020) for a,b,c,d in cuts0]
    mesh_union(g,BLADE,None,knife,LOW-.397,GRADE+.011)
    mesh_union(g,root+"井下真实底板","core",cuts0,LOW-.276,LOW-.161)
    # Original side of the cut is retained below the arcade. At the
    # north edge, use a continuation of the actual south stone facade
    # rather than leaving a ground strip or creating a second wall.
    open_rims(g,root+WALK_RIM,cuts0,p.back_y)
    along=tuple(r for r in cuts0 if abs(r[2]-p.back_y)<.00001)
    box(g,root+SOUTH_BACKING,"foundation",
        (min(r[0] for r in along)-.020,max(r[1] for r in along)+.020,p.back_y-.185,p.back_y),
        LOW-.275,facade_bottom)
    def join(bb):return (bb[0],bb[1],p.back_y-EDGE_JOIN,bb[3])
    box(g,root+"贴庭院起步板","walk",up,GRADE-.051,GRADE+.004)
    box(g,root+"可步行转向平台","walk",join(knee),LOW-.161,p.knee_z)
    box(g,root+"B层下平台","walk",join(low),LOW-.161,LOW)
    for k,(a,b,d,steps,z,width) in enumerate(spans):
        part=root+("竖向首跑 · " if k==0 else "贴墙横跑 · ")
        length=hypot(b[0]-a[0],b[1]-a[1]);go=length/steps
        assert .18<go<.54,(p.label,k,go)
        for i in range(steps):
            x=translate(a,d,i*go);y=translate(a,d,(i+1)*go)
            h=z-(i+1)*p.rise
            tread=rect(x,y,width/2)
            nose=rect(translate(y,d,-.032),translate(y,d,.005),width/2-.026)
            if k:tread,nose=join(tread),join(nose)
            box(g,part+"实心踏步体","core",tread,LOW-.163,h-.025)
            box(g,part+"防滑踏面","walk",tread,h-.026,h)
            box(g,part+"踏鼻","nose",nose,h-.022,h+.002)
    guard(g,p)

def apply_dorm19_b1_side_stairs(scene,parent,layers=None):
    assert not bpy.data.collections.get(SCOPE)
    r=root_of(scene);v=scene.view_layers[0];v.update();f=frame(r)
    surfaces=grade_surfaces(scene);c=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(c)
    materials={k:mat(*values) for k,values in MATERIALS.items()}
    for k,m in materials.items():m.name=TAG+MATERIALS[k][0]
    facade,foot=original_south_base(scene,f)
    materials["foundation"]=facade.data.materials[0]
    g=Parts(f,c,r,materials)
    for p in PLANS:draw(g,p,foot)
    objects=g.flush()
    blade=objects[BLADE];blade.hide_render=True;blade.display_type="WIRE";blade.hide_set(True,view_layer=v)
    for host in surfaces:
        cut=host.modifiers.new(CUT,"BOOLEAN")
        cut.operation="DIFFERENCE";cut.solver="EXACT";cut.use_hole_tolerant=True;cut.object=blade
    c["依据"]="\n".join(EVIDENCE)
    c["实景识别"]="绿箭头：两外侧向楼下行，再转向中间下行；西梯向东、东梯向西。竖、横两跑均贴墙，转台是同一个内角。"
    c["竖跑与墙"]="首跑贴楼梯井壁，外缘沿旧东西内返短墙投影，但两侧地上仍架空，不增建地上墙。"
    c["横跑与墙"]="横跑、转台和下平台与既有南墙灰石基座同面；井内仅把该墙下接到梯底，不留墙边地坪条。"
    c["估配梯宽"]="原 Blender 踏面宽度乘 1.5，竖跑朝开敞侧拓宽。位置、净宽均不是现场丈量。"
    c["两直段栏杆"]="一段沿竖跑开敞边逐级下降，一段沿横跑广场前缘平直；无假横封和绕角。"
    c["非实测"]="不假定 B1 门、室内或与 B2 连通。原墙、柱、主门八阶、西车道没改。"
    c["落空切层"]=len(surfaces)
    v.update();return c
