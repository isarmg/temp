"""B012 side stair wells: widened L routes and separately placed rail runs.

Both arrows remain literal stairs. Two on-site West stair views now
locate the orange side wall, the B1 opening and the upper steel railing.
The east stair well and the two arcade routes are not mirrored or rebuilt.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import cos,hypot,pi,sin
from mathutils import Vector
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
    "photo_orange":("现场西内返水泥橙漆","a66b40",.88,0.,"bc814e"),
    "orange_joint":("橙墙细接缝","93623f",.82,0.,None),
    "photo_metal":("西梯拉丝不锈钢","c2beba",.32,.68,None),
    "photo_walk":("现场西梯米灰偏粉的粗花岗石","897b72",.84,0.,"a79a90"),
    "photo_pad":("西转台浅灰米色分格石板","968d81",.84,0.,"aaa496"),
    "tile_blue":("东向可见灰蓝小方格","6f8792",.68,.02,None),
    "tile_alt":("灰蓝方格少量浅色","8297a0",.68,.02,None),
    "coping_top":("临广场栏杆亮黑石压顶","26272a",.31,.07,"393941"),
    "coping_edge":("栏杆深石竖侧与踢脚","222527",.61,.03,None),
    "photo_joints":("B1深灰花岗石细石缝","5b5a57",.88,0.,None),
    "white_metal":("窗棂白银型材","c8cac0",.61,.21,None),
    "glass":("窗下淡蓝灰玻璃","586b6c",.25,.18,None),
    "glass2":("下窗较暗反光","47595c",.31,.12,None),
    "window_dark":("进气和浅窗幽暗内层","2e302d",.8,0.,None),
    "ac_case":("空调外机哑米白","c4c2ae",.71,.09,None),
    "ac_trim":("外机格栅与管线浅暖灰","a19f91",.66,.16,None),
    "ac_tray":("外机托架暗哑薄钢","545451",.78,.12,None),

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
    def slab_widths(self):
        # West wall rail projects into the treads; restore its allowance
        # on the open side so its usable width is still exactly x1.5.
        return (self.widths[0]+(WEST_RAIL_ALLOWANCE if self.side<0 else 0.),self.widths[1])
    @property
    def open_x(self):return self.wing_x-self.side*self.slab_widths[0]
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
WEST_WALL_OVER=.247
WEST_FIELD_END=-8.255
WEST_GLAZE=(-15.018,-11.820,-1.345,-.126)
WEST_ORANGE_TRIM="B012 · 西梯橙返面旧套件片裁刀"
WEST_ORANGE_MASK="B012 · 西橙返去除原概略玻璃与柱"
WEST_WALL_HR_OFF=.084
WEST_STEEL_R=.024
WEST_INNER_R=.028
WEST_RAIL_ALLOWANCE=WEST_WALL_HR_OFF+WEST_STEEL_R-(.040-WEST_INNER_R)
WEST_TOP_Z_BONUS=.040
WEST_WALL="西井接翼橙墙"
WEST_BACK_ORANGE="西转台橙墙"
WEST_ORANGE_JOINTS="橙墙磨旧水平细线"
WEST_JOIN="斜栏连广场横栏"
WEST_COPING="广场横栏黑石座"
WEST_CAP="广场横栏黑色压顶"
WEST_FASCIA="黑石座下挡土侧面"
WEST_POSTS="西连栏银色主立管"
WEST_FEET="西连栏圆形锚脚"
WEST_LEVEL_INFILL="西横栏细密竖杆"
WEST_SLOPE_INFILL="西斜栏细密填杆"
WEST_WALL_RAIL="贴橙墙斜扶手"
WEST_WALL_MOUNTS="贴橙墙扶手壁锚"
WEST_WALL_PICKETS="贴橙墙斜扶手细竖杆"
WEST_LOWER_RAIL="横跑顺阶低栏"
WEST_LOWER_POSTS="横跑低栏支撑"
WEST_WINDOW_STOP="B1下窗哑暗凹后"
WEST_WINDOW_SILL="B1下窗实体石返边"
WEST_WINDOW_GLASS="B1下窗暖蓝灰玻璃"
WEST_WINDOW_SHADE="B1下窗较暗玻璃"
WEST_WINDOW_FRAME="B1下窗白银框"
WEST_GRILLE="B1下窗浅色防护格栅"
WEST_STONE_JOINTS="B1下接石材细横缝"
WEST_SIDE_GRILLE="橙墙内墙暗格"
WEST_AC="双组双风扇机体"
WEST_AC_FANS="橙短墙外机四扇"
WEST_AC_GRILL="外机正面细网"
WEST_AC_TRAY="外机浅钢承托与托臂"
WEST_LOUVRE="双外机顶后黑百叶"
WEST_PIPES="橙墙角实见浅灰管"
WEST_TILES="西井口两排灰蓝方砖"
WEST_TILE_BRIGHT="井口浅灰蓝方砖"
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
    w0,w1=p.slab_widths
    upper=rect(top_before,a0,w0/2)
    lower=rect(a1,b1,w1/2)
    turning=(min(p.wing_x,p.open_x),max(p.wing_x,p.open_x),p.back_y,p.front_y)
    spans=((a0,k0,d0,p.steps[0],GRADE,w0),(k1,a1,d1,p.steps[1],p.knee_z,w1))
    layers=[turning,lower,*[rect(a,b,w/2) for a,b,_,_,_,w in spans]]
    if p.side<0:layers.extend((west_extension(p),west_lower_tail(p)))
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

def open_rims(g,name,rects,facade_y,west_wall_x=None):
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
                if west_wall_x is not None and nx<0 and abs(x0-west_wall_x)<.000012:continue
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


def west_pavement_guard(p):
    """Centerline, on the raised plaza edge at the first-flight mouth."""
    level_y=p.head_y+.054
    return (p.open_x+.040,level_y),(route_end_x(p),level_y)

def route_end_x(p):
    assert p.side<0 and WEST_FIELD_END<-(HALF_WIDTH+.4)
    return WEST_FIELD_END

def west_lower_tail(p):
    end=p.bottom[0]+BOTTOM_FORWARD
    return (end,route_end_x(p),p.back_y,p.front_y)

def west_extension(p):
    """The same opening continues under the long coping in field photo B."""
    _,b=west_pavement_guard(p)
    return (p.open_x,b[0],p.front_y,b[1]-.090)

def west_grade_ramp(p,y):
    return GRADE+(p.knee_z-GRADE)*(p.head_y-y)/(p.head_y-p.front_y)

def west_secondary_lip(p):
    a=p.open_x+.22
    b=p.bottom[0]-.18
    y=p.front_y+.072
    return (a,y),(b,y)

def insert_tube(g,name,key,pts,r,sections=10):
    """A single editable watertight sweep, not coincident end caps at bends."""
    q=[Vector(p) for p in pts]
    v=[];faces=[]
    for i,a in enumerate(q):
        if i==0:t=(q[1]-a).normalized()
        elif i==len(q)-1:t=(a-q[-2]).normalized()
        else:t=((a-q[i-1]).normalized()+(q[i+1]-a).normalized()).normalized()
        n=t.cross(Vector((0,0,1)))
        if n.length<.005:n=t.cross(Vector((1,0,0)))
        n.normalize();w=t.cross(n)
        ring=[a+r*(cos(i*2*pi/sections)*n+sin(i*2*pi/sections)*w) for i in range(sections)]
        v.extend(g.f.p(*p) for p in ring)
    ns=len(pts)*sections
    faces.extend((tuple(range(sections)),tuple(reversed(range(ns-sections,ns)))))
    for i in range(0,ns-sections,sections):
        for j in range(sections):
            k=(j+1)%sections
            faces.append((i+j,i+sections+j,i+sections+k,i+k))
    g.mesh(name,key,v,faces)

def bezier(a,b,c):
    return [tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(a,b,c))
            for t in (0.,.15,.30,.45,.60,.75,.90,1.)]

def guards_from_site(g,p):
    n=TAG+"西 · "
    (x,y),(xe,_)=west_pavement_guard(p)
    lo=p.front_y+.042
    # The silver open-side rail physically curls into the long plaza rail
    # at the UPPER step; the latter isn't drawn at the lower turn.
    corner_y=y-.145
    top=.954
    for dh,r in ((0.,WEST_INNER_R),(-.358,.015)):
        h=lambda j:west_grade_ramp(p,j)+top-WEST_TOP_Z_BONUS+dh
        top_h=h(y)
        turn=bezier((x,corner_y,h(corner_y)),(x,y,top_h),(x+.145,y,top_h))
        insert_tube(g,n+WEST_JOIN,"photo_metal",[(x,lo,h(lo)),*turn,(xe,y,top_h)],r)
    g.box(n+WEST_COPING,"coping_edge",x+.024,xe+.06,y-.105,y+.121,GRADE-.051,.108)
    g.box(n+WEST_CAP,"coping_top",x+.015,xe+.069,y-.122,y+.133,.108,.146)
    g.box(n+WEST_FASCIA,"coping_edge",p.open_x,route_end_x(p),y-.089,y-.065,LOW-.11,GRADE-.038)
    for j in range(10):
        px=x+.126+(xe-x-.195)*j/9
        g.rod(n+WEST_POSTS,"photo_metal",(px,y,.152),(px,y,h(y)+.358),.020,12)
        g.rod(n+WEST_FEET,"photo_metal",(px,y,.144),(px,y,.169),.043,12)
    # The small balusters in the photograph terminate at a lower stringer.
    g.rod(n+WEST_LEVEL_INFILL,"photo_metal",(x+.181,y,.240),(xe,y,.240),.013,10)
    nslots=round((xe-x-.227)/.129)
    for j in range(1,nslots):
        px=x+.188+(xe-x-.227)*j/nslots
        g.rod(n+WEST_LEVEL_INFILL,"photo_metal",(px,y,.238),(px,y,h(y)+.347),.0085,8)
    length=p.head_y-p.front_y
    step=lambda py: GRADE-(1+min(p.steps[0]-1,int((p.head_y-py)/length*p.steps[0])))*p.rise
    for j in range(15):
        py=y-.170-(y-.170-lo)*j/14
        high=west_grade_ramp(p,py)+top-WEST_TOP_Z_BONUS
        foot=step(py)
        strong=j in (0,4,8,12,14)
        if strong:
            g.rod(n+WEST_POSTS,"photo_metal",(x-.105,py,foot+.020),(x,py,foot+.020),.014,10)
        g.rod(n+WEST_POSTS if strong else n+WEST_SLOPE_INFILL,"photo_metal",
              (x,py,foot+.019 if strong else high-.65),(x,py,high-.005),.018 if strong else .0085,10)
        if strong:
            g.rod(n+WEST_FEET,"photo_metal",(x-.105,py,foot-.002),(x-.105,py,foot+.024),.034,12)
    g.rod(n+WEST_SLOPE_INFILL,"photo_metal",(x,y-.162,west_grade_ramp(p,y-.162)+.292),
          (x,lo,west_grade_ramp(p,lo)+.292),.014,10)

    # Left of the descent, a distinct rail returns into the actual plaster,
    # with the vertical pickets visible against the orange wall.
    xx=p.wing_x+WEST_WALL_HR_OFF
    wy0=p.head_y-.104;wy1=p.front_y+.080
    wz=lambda y:west_grade_ramp(p,y)+.909
    insert_tube(g,n+WEST_WALL_RAIL,"photo_metal",
        [(p.wing_x+.0003,wy0+.104,wz(wy0)+.072),
         (p.wing_x+.054,wy0+.104,wz(wy0)+.072),
         *bezier((xx,wy0+.097,wz(wy0)+.072),(xx,wy0+.078,wz(wy0)+.054),(xx,wy0,wz(wy0))),
         *bezier((xx,wy1,wz(wy1)),(xx,wy1-.056,wz(wy1)-.019),(xx-.032,wy1-.056,wz(wy1)-.022)),
         (p.wing_x+.0003,wy1-.056,wz(wy1)-.022)],WEST_STEEL_R)
    for k in (0,4,9,13):
        ay=wy0-.11-(wy0-wy1-.22)*k/13
        z=wz(ay)-.125
        g.rod(n+WEST_WALL_MOUNTS,"photo_metal",(p.wing_x-.007,ay,z),(xx,ay,z),.014,10)
        g.rod(n+WEST_WALL_MOUNTS,"photo_metal",(p.wing_x-.006,ay,z),(p.wing_x+.012,ay,z),.039,12)
    for j in range(18):
        ay=wy0-.098-(wy0-wy1-.123)*j/17
        g.rod(n+WEST_WALL_PICKETS,"photo_metal",(xx,ay,step(ay)+.006),(xx,ay,wz(ay)-.006),.0095,8)

    # The smaller lower edge handrail, visible beyond the platform, follows
    # the second flight. Its ends stay out of the two landing mouths.
    a,b=west_secondary_lip(p)
    d0=p.open_x;d1=p.bottom[0]-.380
    hz=lambda x:p.knee_z-(p.knee_z-LOW)*min(1.,max(0.,(x-d0)/(d1-d0)))
    for z,r in ((.847,.021),(.419,.012)):
        g.rod(n+WEST_LOWER_RAIL,"photo_metal",(*a,hz(a[0])+z),(*b,hz(b[0])+z),r,10)
    for j in range(21):
        xx=a[0]+(b[0]-a[0])*j/20
        h=hz(xx)
        g.rod(n+WEST_LOWER_POSTS,"photo_metal",(xx,a[1],h-.081 if j%5==0 else h+.128),
              (xx,a[1],h+.846),.018 if j%5==0 else .008,8)
        if j%5==0:
            foot=LOW if xx>=d1 else p.knee_z-(1+int((xx-d0)/(d1-d0)*p.steps[1]))*p.rise
            g.rod(n+WEST_LOWER_POSTS,"photo_metal",(xx,a[1],foot-.003),(xx,a[1],h-.040),.018,8)
            g.rod(n+WEST_LOWER_POSTS,"photo_metal",(xx,a[1]-.115,foot+.017),(xx,a[1],foot+.017),.012,8)

def west_window_sections(g,x0,x1,w0,w1,z0,z1,lo,hi,y):
    """Three-dimensional stoop: actual separate blind backing and jambs."""
    root=TAG+"西 · "
    front={SOUTH_BACKING:"foundation",WEST_STONE_JOINTS:"photo_joints"}
    for a,b,c,d in ((x0,w0,z0,z1),(w1,x1,z0,z1),(w0,w1,z0,lo),(w0,w1,hi,z1)):
        g.box(root+SOUTH_BACKING,front[SOUTH_BACKING],a,b,y-.214,y,c,d)
    g.box(root+WEST_WINDOW_STOP,"window_dark",w0,w1,y-.216,y-.190,lo,hi)
    g.box(root+WEST_WINDOW_SILL,"foundation",w0,w1,y-.196,y+.014,lo-.024,lo+.022)
    g.box(root+WEST_WINDOW_SILL,"foundation",w0,w1,y-.196,y+.006,hi-.023,hi+.013)
    for xx in (w0,w1-.021):
        g.box(root+WEST_WINDOW_SILL,"foundation",xx,xx+.021,y-.199,y,lo+.024,hi-.022)
    ax=[w0+.034+j*(w1-w0-.068)/5 for j in range(6)]
    zz=(lo+.046,lo+.391,lo+.823,hi-.048)
    for j,(a,b) in enumerate(zip(ax,ax[1:])):
        for k,(z,t) in enumerate(zip(zz,zz[1:])):
            g.box(root+(WEST_WINDOW_GLASS if (j+2*k)%4 else WEST_WINDOW_SHADE),
                  "glass" if (j+2*k)%4 else "glass2",a+.018,b-.019,y-.159,y-.150,z+.016,t-.018)
        for k in range(1,5):
            xx=a+(b-a)*k/5
            g.rod(root+WEST_GRILLE,"white_metal",(xx,y-.034,lo+.051),(xx,y-.034,hi-.052),.008,6)
        for k in (1,3,5):
            z=lo+(hi-lo)*k/6
            g.rod(root+WEST_GRILLE,"white_metal",(a+.019,y-.033,z),(b-.019,y-.033,z),.007,6)
    for xx in ax:g.box(root+WEST_WINDOW_FRAME,"white_metal",xx-.019,xx+.019,y-.150,y-.110,lo+.029,hi-.028)
    for z in zz:g.box(root+WEST_WINDOW_FRAME,"white_metal",w0+.018,w1-.021,y-.150,y-.110,z-.018,z+.020)

def west_field_wall(g,p,foot,along):
    root=TAG+"西 · "
    # Keep the original upper wing skin. The restored low wall is its
    # rectangular local continuation, joining it in volume above z=5.05.
    g.box(root+WEST_WALL,"photo_orange",p.wing_x-.308,p.wing_x,.183,p.head_y+WEST_WALL_OVER,
          LOW-.275,5.152)
    # Existing near-return stone boards are coplanar with the new orange
    # wall; an orange skim only inside the documented old low-stone band
    # prevents two surfaces fighting at the visible return and leaves the
    # structural/mapped wall behind intact.
    g.box(root+WEST_WALL,"photo_orange",p.wing_x-.001,p.wing_x+.0023,.181,1.99,-.012,3.858)
    for z in (1.18,3.25,4.46):
        g.box(root+WEST_ORANGE_JOINTS,"orange_joint",p.wing_x-.001,p.wing_x+.0006,.249,p.head_y+WEST_WALL_OVER-.008,z-.0024,z+.0024)
    a0,b0=min(r[0] for r in along)-.020,max(r[1] for r in along)+.020
    y=p.back_y
    # The turn is between an orange rear panel and the lower dark-stone return.
    split=p.open_x-.006
    g.box(root+WEST_BACK_ORANGE,"photo_orange",a0,split,y-.183,y,LOW-.275,foot)
    g.box(root+WEST_BACK_ORANGE,"photo_orange",a0,split,y-.005,y+.014,foot,4.12)
    w0,w1,z0,z1=WEST_GLAZE
    west_window_sections(g,split,b0,w0,w1,LOW-.275,foot,z0,z1,y)
    # These original illustrated panes / piers protruded through the
    # spot verified as continuous orange plaster behind the outdoor ACs.
    # Clip only the overlap in this one small zone, retaining the old
    # surface behind the gray wall and past the jamb.
    # The blank gray strip beyond the downpipe is also solid in the
    # ground photo. Restore it up to the real next dark stone jamb.
    g.box(WEST_ORANGE_TRIM,None,a0,-15.149,y+.012,.92,.014,3.055)
    for z in (-1.712,-1.350,-.748):
        splits=((split,-15.02),(-11.816,b0)) if z> -1.349 else ((split,b0),)
        for a,b in splits:
            g.box(root+WEST_STONE_JOINTS,"photo_joints",a+.004,b-.004,y-.001,y+.0008,z-.0016,z+.0016)
    # Narrow west-wall daylight vent photographed behind the wall-side rail;
    # this detail is inside the stone-panel return, not a free-standing window.
    vx=p.wing_x+.007
    va,vb=.579,.967;vz,vt=.196,1.027
    g.box(root+WEST_SIDE_GRILLE,"window_dark",vx-.004,vx+.005,va,vb,vz,vt)
    for i in range(1,8):
        yy=va+(vb-va)*i/8
        g.rod(root+WEST_SIDE_GRILLE,"photo_metal",(vx+.011,yy,vz),(vx+.011,yy,vt),.005,6)
    for i in range(1,12):
        zz=vz+(vt-vz)*i/12
        g.rod(root+WEST_SIDE_GRILLE,"photo_metal",(vx+.011,va,zz),(vx+.011,vb,zz),.005,6)

def west_service_details(g,p):
    n=TAG+"西 · "
    y=p.back_y
    # A pair of stacked two-fan outdoor units mounted on the shallow
    # corner shelf above the turn, with only observed pipes and grilles.
    wall_z=1.59
    x0=p.wing_x+.115;x1=p.open_x-.073
    g.box(n+WEST_AC_TRAY,"ac_tray",x0,x1,y+.035,y+.431,wall_z-.050,wall_z)
    for k in (.18,.96,1.68):
        x=p.wing_x+k
        g.rod(n+WEST_AC_TRAY,"ac_tray",(x,y+.057,wall_z-.280),(x,y+.357,wall_z-.034),.025,8)
    for k in (.182,1.069):
        a=p.wing_x+k;b=a+.796
        g.box(n+WEST_AC,"ac_case",a,b,y+.052,y+.398,wall_z,wall_z+1.42)
        for z in (wall_z+.343,wall_z+1.052):
            x=a+.322
            g.rod(n+WEST_AC_FANS,"window_dark",(x,y+.390,z),(x,y+.405,z),.278,24)
            for r in (.101,.152,.197,.228,.254,.272):
                for i in range(24):
                    a0=i*2*pi/24;b0=(i+1)*2*pi/24
                    g.rod(n+WEST_AC_GRILL,"ac_trim",(x+r*cos(a0),y+.413,z+r*sin(a0)),
                          (x+r*cos(b0),y+.413,z+r*sin(b0)),.0038,5)
            for i in range(12):
                t=i*2*pi/12
                g.rod(n+WEST_AC_GRILL,"ac_trim",(x+.031*cos(t),y+.414,z+.031*sin(t)),
                    (x+.267*cos(t),y+.414,z+.267*sin(t)),.0044,5)
            g.rod(n+WEST_AC_GRILL,"ac_trim",(x,y+.410,z),(x,y+.424,z),.047,12)
        g.box(n+WEST_AC_TRAY,"ac_trim",a+.055,b-.044,y+.397,y+.413,wall_z+.685,wall_z+.716)
    # Louver belongs ABOVE these ACs on the same wall (image A).
    a,b=p.wing_x+.194,p.open_x-.147
    g.box(n+WEST_LOUVRE,"window_dark",a,b,y+.020,y+.076,3.020,3.753)
    for z in (3.083+i*.063 for i in range(11)):
        g.box(n+WEST_LOUVRE,"ac_tray",a+.015,b-.016,y+.076,y+.099,z-.013,z+.014)
    px=p.open_x-.107
    insert_tube(g,n+WEST_PIPES,"ac_trim",[(px,y+.092,p.knee_z+.026),(px,y+.092,3.892)],.031,12)
    for z in (-.49,.078,.784,2.614,3.320):
        g.rod(n+WEST_PIPES,"ac_tray",(px,y+.092,z-.025),(px,y+.092,z+.025),.037,12)
    for j,k in enumerate((.386,1.234)):
        x=p.wing_x+k;z=wall_z-.064-.066*j
        insert_tube(g,n+WEST_PIPES,"ac_tray",[(x,y+.359,wall_z+.029),(x+.054,y+.355,z+.018),
            (x+.134,y+.230,z),(px-.140,y+.224,z-.028),(px-.048,y+.167,z+.025),(px,y+.097,z+.117)],.019,8)
    # Standing south end of the wall has its own exposed drain, visible
    # from the courtyard angle. Keep it against the wall, not in the mouth.
    x=p.wing_x+.051;py=p.head_y+WEST_WALL_OVER-.066
    insert_tube(g,n+WEST_PIPES,"ac_trim",[(x+.066,py+.018,GRADE+.011),(x+.005,py,.137),
                          (x,py,.292),(x,py,4.23)],.037,12)

def west_blue_threshold(g,p):
    # Only the two immediately adjacent lines of blue grid tiles in the
    # field image. Base grade stays the same and no campus texture is changed.
    root=TAG+"西 · "
    x0=p.wing_x+.006
    y0=p.head_y+.018
    for row in range(2):
        z=GRADE+.0041
        for j in range(23):
            a=x0+j*.236+.004;b=x0+(j+1)*.236-.004
            y=y0+.202*row+.004
            g.box(root+(WEST_TILES if (row+2*j)%7 else WEST_TILE_BRIGHT),
                  "tile_blue" if (row+2*j)%7 else "tile_alt",a,b,y,y+.194,z-.007,z)


def draw(g,p,facade_bottom):
    up,knee,low,spans,cuts0=route(p);root=TAG+p.label+" · "
    knife=[(a-.020,b+.020,c-.020,d+.020) for a,b,c,d in cuts0]
    if p.side<0:
        w0,w1,z0,z1=WEST_GLAZE
        # Excavate back past the recessed windows in both terrain meshes;
        # a 20-mm cut behind the wall is not enough once the real opening
        # contains steel bars, glass and a recessed dark backing.
        knife.append((w0-.006,w1+.006,p.back_y-.230,p.back_y+.033))
    mesh_union(g,BLADE,None,knife,LOW-.397,GRADE+.011)
    mesh_union(g,root+"井下真实底板","core",cuts0,LOW-.276,LOW-.161)
    # Original side of the cut is retained below the arcade. At the
    # north edge, use a continuation of the actual south stone facade
    # rather than leaving a ground strip or creating a second wall.
    open_rims(g,root+WALK_RIM,cuts0,p.back_y,p.wing_x if p.side<0 else None)
    along=tuple(r for r in cuts0 if abs(r[2]-p.back_y)<.00001)
    west=p.side<0
    if west:
        west_field_wall(g,p,facade_bottom,along)
        west_service_details(g,p)
        west_blue_threshold(g,p)
        # Gray paving visible below the edge of the playground rail; it is
        # not a separate door, corridor, or inferred link to the garage.
        box(g,root+"外侧井底浅灰铺面","photo_pad",west_extension(p),LOW-.162,LOW-.050)
        box(g,root+"西井末端外露石地","photo_pad",west_lower_tail(p),LOW-.162,LOW)
    else:
        box(g,root+SOUTH_BACKING,"foundation",
            (min(r[0] for r in along)-.020,max(r[1] for r in along)+.020,p.back_y-.185,p.back_y),
            LOW-.275,facade_bottom)
    def join(bb):return (bb[0],bb[1],p.back_y-EDGE_JOIN,bb[3])
    box(g,root+"贴庭院起步板","photo_walk" if west else "walk",up,GRADE-.051,GRADE+.004)
    box(g,root+"可步行转向平台","photo_pad" if west else "walk",join(knee),LOW-.161,p.knee_z)
    if west:
        for j in range(1,4):
            x=knee[0]+(knee[1]-knee[0])*j/4
            g.box(root+"转台分格细灰缝","photo_joints",x-.0016,x+.0016,knee[2],knee[3],p.knee_z-.001,p.knee_z+.0006)
        for j in range(1,5):
            y=knee[2]+(knee[3]-knee[2])*j/5
            g.box(root+"转台分格细灰缝","photo_joints",knee[0],knee[1],y-.0016,y+.0016,p.knee_z-.001,p.knee_z+.0006)
    box(g,root+"B层下平台","photo_pad" if west else "walk",join(low),LOW-.161,LOW)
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
            box(g,part+"防滑踏面","photo_walk" if west else "walk",tread,h-.026,h)
            box(g,part+"踏鼻","nose",nose,h-.022,h+.002)
    if west:guards_from_site(g,p)
    else:guard(g,p)

def apply_dorm19_b1_side_stairs(scene,parent,layers=None):
    assert not bpy.data.collections.get(SCOPE)
    r=root_of(scene);v=scene.view_layers[0];v.update();f=frame(r)
    surfaces=grade_surfaces(scene);c=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(c)
    materials={k:mat(*values) for k,values in MATERIALS.items()}
    for k,m in materials.items():m.name=TAG+MATERIALS[k][0]
    for k in ("photo_walk","photo_pad","photo_orange"):
        tree=materials[k].node_tree
        noise=next(n for n in tree.nodes if n.bl_idname=="ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value=96 if k=="photo_orange" else 77
        next(n for n in tree.nodes if n.bl_idname=="ShaderNodeBump").inputs["Distance"].default_value=.0022
        tree.links.new(tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"],noise.inputs["Vector"])
    facade,foot=original_south_base(scene,f)
    materials["foundation"]=facade.data.materials[0]
    g=Parts(f,c,r,materials)
    for p in PLANS:draw(g,p,foot)
    objects=g.flush()
    blade=objects[BLADE];blade.hide_render=True;blade.display_type="WIRE";blade.hide_set(True,view_layer=v)
    trim=objects[WEST_ORANGE_TRIM]
    trim.hide_render=True;trim.display_type="WIRE";trim.hide_set(True,view_layer=v)
    old_cosmetic=[o for o in bpy.data.collections[TARGET].objects if
                  o.name.startswith(("底部公开视线内玻璃","暗石立墩"))]
    assert len(old_cosmetic)==4
    for old in old_cosmetic:
        m=old.modifiers.new(WEST_ORANGE_MASK,"BOOLEAN")
        m.operation="DIFFERENCE";m.solver="EXACT";m.object=trim
    for host in surfaces:
        cut=host.modifiers.new(CUT,"BOOLEAN")
        cut.operation="DIFFERENCE";cut.solver="EXACT";cut.use_hole_tolerant=True;cut.object=blade
    c["依据"]="\n".join(EVIDENCE)
    c["实景识别"]="绿箭头：两外侧向楼下行，再转向中间下行；西梯向东、东梯向西。竖、横两跑均贴墙，转台是同一个内角。"
    c["竖跑与墙"]="西首跑紧贴现场照片所见橙色内返实体墙，自井底接上原翼。东首跑和东架空沿原已发布模型，不用西侧图镜像。"
    c["横跑与墙"]="贴原南墙灰石面；西下段只在现场证实范围内建白格防护窗，不编造下平台的门和室内。原图仅用作场景参考，不嵌入。"
    c["估配梯宽"]="原 Blender 踏面宽度乘 1.5。西竖跑向开敞侧补足壁挂扶手的占宽，保留净宽。楼梯尺寸仍为模型估配。"
    c["两直段栏杆"]="西侧开放斜扶手在上口实接黑石座上的直横护栏，另一根贴橙墙斜扶手随踏步下降。保持转台与出入口不被横封。东侧原案保留。"
    c["非实测"]="西井照片实见件已记录；未假定 B1 门、室内、与 B2 连通，也未改主门八阶、两侧方柱和西车道。"
    c["落空切层"]=len(surfaces)
    v.update();return c
