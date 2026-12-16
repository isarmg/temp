"""True two-flight, independently parameterized outdoor L stairs for B012.

Both upper mouths face the south court. Descend north, then turn inward
toward the centre of the facade. The user confirmed the green route, not
surveyed dimensions; fit each side separately without obstructing the arcades.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot
import bpy
from refine_dorm19_south_entry import HALF_WIDTH,PANO,Parts,frame,mat,root_of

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
    Plan("西",(-15.50,4.365),(-15.50,1.625),(-10.83,1.625),(5,8),1.39),
    Plan("东",(15.84,4.322),(15.84,1.601),(10.97,1.601),(5,8),1.36),
)
# The bottom pad remains outside the facade. No guessed B1 door/interior.
BOTTOM_FORWARD=.860
GUARD_SETBACK=.072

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
    lower=rect(low_start,low_end,r)
    upper=rect(top_before,a0,r)
    turning=square(p.corner,r)
    spans=((a0,knee_in,d0,p.steps[0],GRADE),(knee_out,low_start,d1,p.steps[1],p.knee_z))
    # The head landing is at grade. Do not excavate a hole under this
    # part of the original court, or invent a curb across its approach.
    layers=[turning,lower,*[rect(a,b,r) for a,b,*_ in spans]]
    assert min(x[2] for x in layers)>.80 and max(x[3] for x in layers)<4.70
    assert abs(p.bottom[0])-BOTTOM_FORWARD>HALF_WIDTH+GUARD_SETBACK
    return upper,turning,lower,spans,layers

def approach(p):
    # A straight, unobstructed approach from the south court onto the pad.
    x,y=p.start
    return ((x,5.64),(x,y+.32),(x,y+.075))

def guard_path(p):
    # A single continuous grade guard follows the outside of the L. Its
    # ONLY open side lies between the two posts at the upper mouth.
    k=-1 if p.start[0]<0 else 1
    half=p.width/2+GUARD_SETBACK
    outer=p.start[0]+k*half
    inner=p.start[0]-k*half
    end=p.bottom[0]-k*(BOTTOM_FORWARD+GUARD_SETBACK)
    back=p.corner[1]-half
    front=p.corner[1]+half
    return ((inner,p.start[1]),(inner,front),(end,front),
            (end,back),(outer,back),(outer,p.start[1]))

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
                # The y/x bound skirt is outside the path, even around the inside elbow.
                bb=(min(x0-.001,x0+nx*.030),max(x1+.001,x1+nx*.030),
                    min(y0-.001,y0+ny*.030),max(y1+.001,y1+ny*.030))
                box(g,name,"inner",bb,LOW-.237,GRADE-.004)

def box(g,name,m,b,z0,z1):
    g.box(name,m,*b,z0,z1)

def guard(g,p):
    # Grade rails protect the exposed well; do not run one across the descent.
    root=TAG+p.label+" · "
    path=guard_path(p)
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
    # Both flights have real slope, independent of exposed level guard.
    for n in (-1,1):
        e=translate(a,q,n*(width/2-.093));f=translate(b,q,n*(width/2-.093))
        e_bar=translate(e,d,head_clearance)
        begin=top+(low-top)*head_clearance/span
        g.rod(root+"实坡扶手","slope",(*e_bar,begin+.897),(*f,low+.897),.025,10)
        for j in range(0,steps,2):
            t=(j+.5)/steps;xy=translate(e,d,t*span)
            h0=top+(low-top)*(j+1)/steps
            g.rod(root+"坡栏真实下脚","slope",(*xy,h0),(*xy,top+.892+(low-top)*t),.020,8)

def draw(g,p):
    up,knee,low,spans,cuts0=route(p);root=TAG+p.label+" · ";width=p.width
    # A small collision margin is inside the curbs, for clean face contacts.
    knife=[(a-.020,b+.020,c-.020,d+.020) for a,b,c,d in cuts0]
    # The ground floor is -0.020 m. Keep the cutter above it by only
    # a few millimetres; a taller knife leaves a false side lip in the
    # terrain foundation at the open stair well in the east model.
    mesh_union(g,BLADE,None,knife,LOW-.397,GRADE+.011)
    mesh_union(g,root+"井下真实底板","core",cuts0,LOW-.276,LOW-.161)
    open_rims(g,root+"只沿L形开口的低井壁",cuts0)
    # 4 mm above the native surface avoids a coplanar render, yet
    # retains a traversable join and never covers a step.
    box(g,root+"贴庭院起步板","walk",up,GRADE-.051,GRADE+.004)
    box(g,root+"可步行转向平台","walk",knee,LOW-.161,p.knee_z)
    box(g,root+"B层下平台","walk",low,LOW-.161,LOW)
    for k,(a,b,d,steps,z) in enumerate(spans):
        part=root+("竖向首跑 · " if k==0 else "沿墙后跑 · ")
        length=hypot(b[0]-a[0],b[1]-a[1]);go=length/steps
        assert .18<go<.54,(p.label,k,go)
        for i in range(steps):
            x=translate(a,d,i*go);y=translate(a,d,(i+1)*go)
            h=z-(i+1)*p.rise
            box(g,part+"实心踏步体","core",rect(x,y,width/2),LOW-.163,h-.025)
            box(g,part+"防滑踏面","walk",rect(x,y,width/2),h-.026,h)
            box(g,part+"踏鼻","nose",rect(translate(y,d,-.032),translate(y,d,.005),width/2-.026),h-.022,h+.002)
        _rail(g,part,a,b,d,width,z,z-steps*p.rise,steps,.072 if k==0 else 0.)
    # Two unblocked sides of the true landing are open to the running
    # surfaces. The other sides receive edging only where neither rail runs.
    open0=unit(p.corner,p.start);open1=unit(p.corner,p.bottom)
    for d in ((-open0[0],-open0[1]),(-open1[0],-open1[1])):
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
    g=Parts(f,c,r,materials)
    for p in PLANS:draw(g,p)
    objects=g.flush()
    blade=objects[BLADE];blade.hide_render=True;blade.display_type="WIRE";blade.hide_set(True,view_layer=v)
    for host in surfaces:
        cut=host.modifiers.new(CUT,"BOOLEAN")
        cut.operation="DIFFERENCE";cut.solver="EXACT";cut.use_hole_tolerant=True;cut.object=blade
    c["依据"]="\n".join(EVIDENCE)
    c["实景识别"]="按用户确认的绿箭头：从南庭两侧外端朝楼（北）下行，转九十度沿南墙往中央下行；西梯向东、东梯向西。"
    c["当前设计说明"]="两个外侧上口是开放的；首跑、转台、横跑及下平台均已实体下沉。银色护栏沿井口折返，不横挡上口。中央八阶向上，B2 西侧车口独立。"
    c["非实测"]="位置避让两侧架空；梯宽、分级、深度、护栏与下平台是视觉估配。不推断 B1 门、室内或通往 B2 的关系。"
    c["落空切层"]=len(surfaces)
    v.update();return c
