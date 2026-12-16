"""True two-flight, independently parameterized outdoor L stairs for B012.

Both upper mouths face the south court. Descend north, then turn inward
along the south wall. The user confirmed the green route and wall contact,
not surveyed dimensions. The above-grade plinths and arcades are unchanged.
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
    start: tuple[float,float]
    corner: tuple[float,float]
    bottom: tuple[float,float]
    steps: tuple[int,int]
    width: float


    @property
    def rise(self): return (GRADE-LOW)/sum(self.steps)
    @property
    def knee_z(self):return GRADE-self.steps[0]*self.rise

# The local frame has +X east, +Y *south*. The arrow order is site-confirmed.
# The old total drop and riser count are retained; the split and positions
# fit the L under the facade and stay inside the arcade clearances.
PLANS=(
    Plan("西",(-15.50,4.365),(-15.50,1.100),(-10.83,1.100),(5,8),1.39),
    Plan("东",(15.84,4.322),(15.84,1.080),(10.97,1.080),(5,8),1.36),
)
# The bottom pad remains outside the facade. No guessed B1 door/interior.
BOTTOM_FORWARD=.860
GUARD_SETBACK=.072
# Read from the original facade mesh at build time as well: the grey
# structural strip's south face, not the projecting plinths above grade.
WALL_FACE=.2015
WALL_JOIN=.002
BACKING="南墙同平面下接"
ORIGINAL_BASE="底座深灰横段"

def original_south_base(scene,f):
    o,=[o for o in bpy.data.collections[TARGET].objects if o.name.split(".")[0]==ORIGINAL_BASE]
    assert scene.objects.get(o.name)==o and len(o.data.materials)==1
    bounds=list(zip(*(f.local(o.matrix_world @ v.co) for v in o.data.vertices)))
    assert abs(max(bounds[1])-WALL_FACE)<.00011 and abs(min(bounds[2])+.010)<.00002
    return o, min(bounds[2])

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

def square(p,w):return (p[0]-w,p[0]+w,p[1]-w,p[1]+w)

def to_wall(b,depth=WALL_FACE):
    assert depth<b[2]
    return (b[0],b[1],depth,b[3])

def route(p):
    a0,d0,d1=p.start,unit(p.start,p.corner),unit(p.corner,p.bottom)
    assert abs(d0[0]*d1[0]+d0[1]*d1[1])<1.e-9
    assert min(map(abs,(p.start[0],p.bottom[0],p.corner[0])))>HALF_WIDTH+.20
    # North followed by east on the west side, west on the east side.
    assert d0==(0.,-1.) and d1[0]*p.start[0]<0 and d1[1]==0.
    r=p.width/2
    knee_in=translate(p.corner,d0,-r)
    knee_out=translate(p.corner,d1,r)
    top_before=translate(a0,d0,-.603)
    low_start=translate(p.bottom,d1,-.380)
    low_end=translate(p.bottom,d1,BOTTOM_FORWARD)
    lower=to_wall(rect(low_start,low_end,r))
    upper=rect(top_before,a0,r)
    turning=to_wall(square(p.corner,r))
    spans=((a0,knee_in,d0,p.steps[0],GRADE),(knee_out,low_start,d1,p.steps[1],p.knee_z))
    # The head landing is at grade. Do not excavate a hole under this
    # part of the original court, or invent a curb across its approach.
    layers=[turning,lower,rect(a0,knee_in,r),to_wall(rect(knee_out,low_start,r))]
    assert min(x[2] for x in layers)==WALL_FACE and max(x[3] for x in layers)<4.70
    assert abs(p.bottom[0])-BOTTOM_FORWARD>HALF_WIDTH+GUARD_SETBACK
    return upper,turning,lower,spans,layers

def approach(p):
    # A straight, unobstructed approach from the south court onto the pad.
    x,y=p.start
    return ((x,5.64),(x,y+.32),(x,y+.075))

def guard_paths(p):
    # Only exposed edges need guardrails. At the open front mouth, the
    # two rails terminate separately; neither crosses the walking line.
    k=-1 if p.start[0]<0 else 1
    half=p.width/2+GUARD_SETBACK
    outer=p.start[0]+k*half
    inner=p.start[0]-k*half
    end=p.bottom[0]-k*(BOTTOM_FORWARD+GUARD_SETBACK)
    front=p.corner[1]+half
    # Near the centre the existing stone plinth projects to .614 m;
    # stop the outer return short of the existing low glazing too.
    return (((inner,p.start[1]),(inner,front),(end,front),(end,.626)),
            ((outer,p.start[1]),(outer,.356)))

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

def open_rims(g,name,rects):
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
                # The house wall itself bounds the north edge of this well.
                if ny<0 and abs(y0-WALL_FACE)<.00001:continue
                # The y/x bound skirt is outside the path, even around the inside elbow.
                bb=(min(x0-.001,x0+nx*.030),max(x1+.001,x1+nx*.030),
                    min(y0-.001,y0+ny*.030),max(y1+.001,y1+ny*.030))
                box(g,name,"inner",bb,LOW-.237,GRADE-.004)

def box(g,name,m,b,z0,z1):
    g.box(name,m,*b,z0,z1)

def guard(g,p):
    # Grade rails protect the exposed well; do not run one across the descent.
    root=TAG+p.label+" · "
    for path in guard_paths(p):
        for i,(a,b) in enumerate(zip(path,path[1:])):
            bar="广场银色横护栏" if i==1 else "沿井折返护栏"
            for z in (.115,.737,.884):
                g.rod(root+bar,"rail",(*a,z),(*b,z),.019,8)
            length=hypot(b[0]-a[0],b[1]-a[1])
            count=max(1,round(length/.18));d=unit(a,b)
            for j in range(count+(i==len(path)-2)):
                xy=translate(a,d,length*j/count)
                g.rod(root+"广场防护栏立杆","rail",(*xy,GRADE-.011),(*xy,.884),
                      .023 if j%5==0 or j==count else .013,8)

def _rail(g,root,a,b,d,width,top,low,steps,head_clearance=0.):
    q=ortho(d);span=hypot(b[0]-a[0],b[1]-a[1])
    # First flight has two open sides; the lower flight has only one.
    for n in (-1,1):
        if n*q[1]<0:continue
        e=translate(a,q,n*(width/2-.093));f=translate(b,q,n*(width/2-.093))
        e_bar=translate(e,d,head_clearance)
        begin=top+(low-top)*head_clearance/span
        g.rod(root+"实坡扶手","slope",(*e_bar,begin+.897),(*f,low+.897),.025,10)
        for j in range(0,steps,2):
            t=(j+.5)/steps;xy=translate(e,d,t*span)
            h0=top+(low-top)*(j+1)/steps
            g.rod(root+"坡栏真实下脚","slope",(*xy,h0),(*xy,top+.892+(low-top)*t),.020,8)

def draw(g,p,facade_bottom):
    up,knee,low,spans,cuts0=route(p);root=TAG+p.label+" · ";width=p.width
    # A small collision margin is inside the curbs, for clean face contacts.
    knife=[(a-.020,b+.020,c-.020,d+.020) for a,b,c,d in cuts0]
    # The ground floor is -0.020 m. Keep the cutter above it by only
    # a few millimetres; a taller knife leaves a false side lip in the
    # terrain foundation at the open stair well in the east model.
    mesh_union(g,BLADE,None,knife,LOW-.397,GRADE+.011)
    mesh_union(g,root+"井下真实底板","core",cuts0,LOW-.276,LOW-.161)
    open_rims(g,root+"只沿L形开口的低井壁",cuts0)
    # Expose just the below-grade portion at this well, in the same
    # material as the existing wall. Leave all above-grade facade pieces
    # (including the projecting plinths and piers) intact.
    along=[r for r in cuts0 if r[2]==WALL_FACE]
    box(g,root+BACKING,"foundation",
        (min(r[0] for r in along)-.020,max(r[1] for r in along)+.020,WALL_FACE-.188,WALL_FACE),
        LOW-.275,facade_bottom)
    # 4 mm above the native surface avoids a coplanar render, yet
    # retains a traversable join and never covers a step.
    box(g,root+"贴庭院起步板","walk",up,GRADE-.051,GRADE+.004)
    def wall_join(bb):return (bb[0],bb[1],WALL_FACE-WALL_JOIN,bb[3])
    box(g,root+"可步行转向平台","walk",wall_join(knee),LOW-.161,p.knee_z)
    box(g,root+"B层下平台","walk",wall_join(low),LOW-.161,LOW)
    for k,(a,b,d,steps,z) in enumerate(spans):
        part=root+("竖向首跑 · " if k==0 else "沿墙后跑 · ")
        length=hypot(b[0]-a[0],b[1]-a[1]);go=length/steps
        assert .18<go<.54,(p.label,k,go)
        for i in range(steps):
            x=translate(a,d,i*go);y=translate(a,d,(i+1)*go)
            h=z-(i+1)*p.rise
            tread=rect(x,y,width/2)
            nose=rect(translate(y,d,-.032),translate(y,d,.005),width/2-.026)
            if k==1:tread,nose=wall_join(tread),wall_join(nose)
            box(g,part+"实心踏步体","core",tread,LOW-.163,h-.025)
            box(g,part+"防滑踏面","walk",tread,h-.026,h)
            box(g,part+"踏鼻","nose",nose,h-.022,h+.002)
        _rail(g,part,a,b,d,width,z,z-steps*p.rise,steps,.072 if k==0 else 0.)
    # The north edge of the landing is the actual wall, not a freestanding
    # guard/curb. Keep the outside return only; never block either flight.
    d=unit(p.bottom,p.corner)
    e=translate(p.corner,d,width/2-.094);n=ortho(d)
    a,b=(translate(e,n,width*s) for s in (-.453,.453))
    g.rod(root+"转角平台外边连续平扶手","slope",(*a,p.knee_z+.896),(*b,p.knee_z+.896),.025,10)
    for q in (a,b):g.rod(root+"转角栏脚","slope",(*q,p.knee_z),(*q,p.knee_z+.900),.018,8)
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
    c["实景识别"]="按用户确认的绿箭头：从南庭两侧外端朝楼（北）下行，转九十度沿南墙往中央下行；西梯向东、东梯向西。"
    c["贴墙"]="按用户现场补充，横跑、转台和底平台紧贴实体南墙；灰石墙脚仅在两个梯井范围向下接合。靠墙侧无独立隔栏，无夹道。"
    c["当前设计说明"]="两个外侧上口开放，先朝楼下行再向中间。栏杆只沿临空边，不横挡上口。中央八阶向上，B2 西侧车口独立。"
    c["非实测"]="梯井避让两侧架空；梯宽、分级、深度和护栏估配。保留原地上石窗台和明柱；不推断 B1 门、室内或通往 B2 的关系。"
    c["落空切层"]=len(surfaces)
    v.update();return c
