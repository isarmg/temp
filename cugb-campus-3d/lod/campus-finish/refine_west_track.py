"""Editable, explicitly idealized west athletics track on the existing pitch axis."""
import math
from mathutils import Vector
from build_blender import collection
from build_east_gate import Batches,noise_mat

PITCH="w992619537"
STAND="w1046049776"
SCOPE="西运动场 · 红色跑道与西操场标线（估设）"
SCHOOL="https://www.cugb.edu.cn/xyfg2/39104.jhtml"
EVENT="https://www.cugb.edu.cn/xynews/52635.jhtml"
STANDARD="https://worldathletics.org/download/download?filename=7d39b677-8043-45f4-89f4-6c8814023057.pdf&urlslug=Track+and+Field+Facilities+Manual+2019+Edition+-+Chapters+1-3#page=28"
RADIUS=36.5
STRAIGHT=84.39
LANES=8
LANE_WIDTH=1.22
BASE=-.027
TOP=.060
STRIPE=.064
VIEW=("西运动场 · 椭圆跑道与看台",(333,114,89),(218,-6,3.0),28)

def axes(data):
    event,=[v for v in data["area_surfaces"] if v["key"]==PITCH]
    assert event["name"]=="西操场"
    ring=[Vector((x,y,0)) for x,y in event["polygon"][0]]
    directions=[b-a for a,b in zip(ring,ring[1:]+ring[:1])]
    length=max(d.length for d in directions)
    long=max(directions,key=lambda v:v.length).normalized()
    if long.y<0:long=-long
    assert long.y>.998 and 105.8<length<107.1
    flank=Vector((long.y,-long.x,0))
    pitch_width=(directions[0].length+directions[2].length)/2
    assert 66.0<pitch_width<68
    return sum(ring,Vector())/4,flank,long,pitch_width,length


def oval(radius,n=100):
    for s in (1,-1):
        for j in range(n+1):
            t=(j/n+(s<0))*math.pi
            yield radius*math.cos(t),s*STRAIGHT/2+radius*math.sin(t)


def band(g,name,m,frame,a,b,z,base=None):
    A=list(oval(a));B=list(oval(b))
    n=len(A)
    local=[*A,*B]
    def vertices(h):
        c,u,v=frame[:3]
        return [tuple(c+u*x+v*y+Vector((0,0,h))) for x,y in local]
    top=[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)]
    vs=vertices(z)
    if base is None:
        g.surf(name,m,vs,top)
        return
    fs=top+[(a+2*n,b+2*n,c+2*n,d+2*n) for d,c,b,a in top]
    for off in (0,n):
        for j in range(n):
            k=off+j; l=off+(j+1)%n
            f=(k,l,l+2*n,k+2*n)
            fs.append(f if off else tuple(reversed(f)))
    g.surf(name,m,vs+vertices(base),fs)


def trace(g,name,m,frame,points,z,width=.095,closed=False):
    c,u,v=frame[:3]
    ps=[c+u*x+v*y+Vector((0,0,z)) for x,y in points]
    for a,b in zip(ps,ps[1:]+(ps[:1] if closed else [])):
        q=b-a
        n=Vector((-q.y,q.x,0)).normalized()*width/2
        g.surf(name,m,[tuple(a-n),tuple(b-n),tuple(b+n),tuple(a+n)],[(0,1,2,3)])


def infield_caps(g,m,frame,radius,a,b):
    # Photo shows red sports surfacing behind each goal, not an unbounded
    # rectangle. Clip the visual cap to the ideal running oval and pitch ends.
    c,u,v=frame[:3]
    th=math.asin((a-STRAIGHT/2)/radius)
    for s in (-1,1):
        r=[]
        for i in range(100):
            t=th+(math.pi-2*th)*i/99
            x=radius*math.cos(t);y=s*(STRAIGHT/2+radius*math.sin(t))
            r.append(tuple(c+u*x+v*y+Vector((0,0,b))))
        if s<0:r=r[::-1]
        g.surf("西场两端 · 场内红色扇区",m,r,[tuple(range(len(r)))])


def hide_old_pitch_surfaces(scene):
    # Original built-in pitch is at z=.15 and would cover the more detailed
    # new grass and markings. Preserve it and its guides for reversible editing.
    for name in ("西操场","西操场 · 运动划线示意"):
        o=scene.objects[name]
        o.hide_viewport=o.hide_render=True


def apply_west_track(scene,parent,data):
    hide_old_pitch_surfaces(scene)
    frame=axes(data)
    c,u,v,pitch_w,pitch_l=frame
    r=collection(SCOPE,parent)
    r["证据"]=SCHOOL+" ; "+EVENT
    r["模型边界"]="学校照片仅证实红色跑道、白线、绿色球场和原看台关系。环跑道按原足球场方向居中，8道、400米标准模板、边道宽及球场白线均为比例建模，不是现地测量或赛事认证。"
    r["原始范围"]=PITCH
    r["标准模板"]=STANDARD
    r["未补"]="未核实的起跑错位、交接棒区、跨栏点、小字及校徽不猜写；东运动场不在本组件。"
    g=Batches(r)
    red=noise_mat("西场环形面 · 橙红颗粒橡胶","8e4e3e","b97256",.85,24,200,.003)
    caps=noise_mat("西场弯道内 · 暖红面层","8f5043","a96451",.87,23,200,.003)
    turf=noise_mat("西场 · 原足球场方向与内草地","557942","729256",.91,13,230,.006)
    line=noise_mat("西场标线 · 微磨白色","d2cfc0","f1ead5",.77,31,235,.001)
    band(g,"西场 · 不压原球场的连续橡胶跑道",red,frame,RADIUS,RADIUS+LANES*LANE_WIDTH,TOP,BASE)
    ir=list(oval(RADIUS))
    nv=len(ir)
    gv=[tuple(c+u*x+v*y+Vector((0,0,z))) for z in (.054,BASE) for x,y in ir]
    gf=[tuple(range(nv)),tuple(reversed(range(nv,nv*2)))]
    gf.extend((i,i+nv,(i+1)%nv+nv,(i+1)%nv) for i in range(nv))
    g.surf("西场 · 内草地与原球场中轴",turf,gv,gf)
    infield_caps(g,caps,frame,RADIUS,pitch_l/2+.18,TOP-.002)
    for i in range(LANES+1):
        q=RADIUS+i*LANE_WIDTH
        h=.025 if i not in (0,LANES) else .038
        band(g,f"西场 · 环形白分道线 {i+1:02}",line,frame,q-h,q+h,STRIPE)
    # Keep interior lines within the supplied OSM footprint. Markings and wall
    # widths are visual conventions; no additional competition capabilities assumed.
    w=pitch_w/2-.87; l=pitch_l/2-.88
    trace(g,"西场球场 · 白边线与中线",line,frame,[(-w,-l),(w,-l),(w,l),(-w,l)],.071,.105,True)
    trace(g,"西场球场 · 白边线与中线",line,frame,[(-w,0),(w,0)],.071,.105)
    trace(g,"西场球场 · 中圈",line,frame,[(9.15*math.cos(t*math.tau/96),9.15*math.sin(t*math.tau/96)) for t in range(96)],.071,.095,True)
    for s in (-1,1):
        for width,depth in ((20.16,16.5),(9.16,5.5)):
            trace(g,"西场球场 · 两端禁区",line,frame,[(-width,s*l),(-width,s*(l-depth)),(width,s*(l-depth)),(width,s*l)],.071,.095)
    g.flush()
    return r
