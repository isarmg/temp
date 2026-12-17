"""Close the unmeasured break between Zhongbei's two surveyed frontage patches."""
from bisect import bisect_right
from math import ceil
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="中北路 · 校史馆北至求真路连续段"
ROAD="北向接驳 · 中段连续沥青"
CURBS=("中北路中段 · 西缘石","中北路中段 · 东缘石")
EDGES=("中北路中段 · 西侧白色边线","中北路中段 · 东侧白色边线")
RAILENDS={-1:259.68,1:261.01}
RAIL="中北路中段 · 两侧低护栏"
RAILBASE=RAIL+"深色脚座"
RAILBLUE=RAIL+"蓝漆底段"
PAINT=("中北路中段 · 续双黄线","中北路中段 · 双黄外白边")
BUMP="中北路中段 · 原位减速带"
BUMPY=BUMP+"黄嵌条"
BASE="中北路"
PREV="北向接驳 · 可编辑沥青路幅"
S_CURB={-1:"北向接驳 · 两侧缘石·西",1:"北向接驳 · 两侧缘石·东"}
S_PAINT={-1:"北向接驳 · 白色边线·西",1:"北向接驳 · 白色边线·东"}
S_GUIDE=("慢行低护栏 · 边线","慢行低护栏 · 下边","慢行低护栏 · 立柱","护栏蓝漆底段")
N_WALKS=("中北路北段 · 两侧灰砖人行空间","中北路北段 · 外缘低道牙 · 斑马线降口",
         "中北路北段 · 人行步道 · 保留银杏树穴")
MUTABLE={*S_CURB.values(),*S_PAINT.values(),*S_GUIDE,*N_WALKS,
         *("北向接驳 · 西侧短护栏 · "+n for n in S_GUIDE)}
S0,S1,N0,N1=227.25,239.,271.85,277.15
GATEW={-1:1.40,1:1.43}
BM_Y=257.04
LINE_END=260.47
MOUTH={-1:(259.68,265.52),1:(266.05,274.0)}
WIDTHS=((S0,4.52,4.52),(238.,4.47,4.52),(248.,4.45,4.49),(255.8,4.44,4.49),
        (258.7,4.58,4.50),(262.12,4.88,4.52),(266.75,4.62,4.56),
        (270.30,4.25,4.36),(273.65,4.15,4.21),(N1,4.15,4.18))
SRC=("CUGB 学院路场景 079/6664839 (l,r,f)、078/6664840 (b,f,l)；"
     "Google z19/198501–198502/431579 实读，Wayback 34007 南片；非测绘")
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def mix(a,b,t):return a+(b-a)*t
def smooth(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)
def breaks(a,b,step):
    n=max(1,ceil((b-a)/step))
    return [mix(a,b,i/n) for i in range(n+1)]
def sorted_rows(a,b,step,more=()):
    return sorted(set(breaks(a,b,step)+[p for p in more if a<p<b]))
def world(o):
    return [o.matrix_world@v.co for v in o.data.vertices]
def crossfn(o):
    vs=world(o)
    e=[(vs[l.vertices[0]],vs[l.vertices[1]]) for l in o.data.edges]
    def f(y):
        x=[mix(a.x,b.x,(y-a.y)/(b.y-a.y)) for a,b in e if min(a.y,b.y)<=y<max(a.y,b.y)]
        if not x:raise ValueError(("Base axis absent",o.name,y))
        return min(x),max(x)
    return f
def middle(bounds,y):
    lo,hi=bounds(y)
    if abs(hi-lo-5.5)>.12:raise ValueError(("Legacy road changed",y,lo,hi))
    return (lo+hi)*.5

def width(side,y):
    i=max(0,min(len(WIDTHS)-2,bisect_right([c[0] for c in WIDTHS],y)-1))
    a,b=WIDTHS[i:i+2]
    j=1+(side==1)
    return mix(a[j],b[j],smooth((y-a[0])/(b[0]-a[0])))

def old_south_half(y):
    return mix(4.52,2.75,smooth((y-227.)/12.))
def old_gate_half(side,y):
    return 2.75+GATEW[side]*smooth((y-N0)/(N1-N0))

def shell_top(y,z_base):
    # Gradual matching to existing slopes. Remain below the already placed
    # paint in the south and the untouched zebra north of this low join.
    if y<S1:
        return mix(.06125,z_base+.0008,smooth((y-213.1)/(S1-213.1)))+.00075
    return mix(z_base+.00155,.05645,smooth((y-S1)/6.0))

def cut_volume(scene,name,rng,section,mat):
    p=[(x,y,z) for y in rng for x,z in section(y)]
    faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rng)-1)]
    return p,faces

def add_volume(p,f,bottom=-.045):
    m=len(p)
    points=list(p)+[(x,y,bottom)for x,y,z in p]
    out=list(f)
    out.extend(tuple(m+j for j in reversed(q))for q in f)
    contour=[*range(0,m,2),*range(m-1,0,-2)]
    for a,b in zip(contour,contour[1:]+contour[:1]):
        out.append((a,b,b+m,a+m))
    return points,out
def mesh(c,n,v,f,m):
    b=bpy.data.meshes.new(n)
    b.from_pydata(v,[],f)
    if b.validate(verbose=False):raise ValueError(("Invalid patch connectivity",n))
    b.materials.append(m);b.update()
    o=bpy.data.objects.new(n,b);c.objects.link(o);o["来源"]=SRC
    return o

def box(v,f,x,y,wx,wy,z0,z1):
    n=len(v)
    v.extend((x+wx*a*.5,y+wy*b*.5,z)for z in (z0,z1)for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)))
    f.extend(tuple(n+i for i in q)for q in CUBE)
def bar(v,f,x0,x1,y0,y1,w,z,t):
    i=len(v)
    v.extend((x,y,zz)for zz in (z-t/2,z+t/2)for x,y in
             ((x0-w/2,y0),(x0+w/2,y0),(x1+w/2,y1),(x1-w/2,y1)))
    f.extend(tuple(i+j for j in q)for q in CUBE)

def mat(s,n):
    o=s.objects[n]
    if not (o.type=="MESH" and o.data.materials and o.data.materials[0]):
        raise ValueError(("Missing reference material",n))
    return o.data.materials[0]

def verify_input(s):
    o=s.objects[BASE]; cb=crossfn(o)
    for y in (S0,240.,250.,264.,N1):
        middle(cb,y)
    prior=s.objects[PREV]
    v=world(prior); a,b=min(p.y for p in v),max(p.y for p in v)
    if abs(a-210.56)>.003 or abs(b-239.)>.003:
        raise ValueError(("Expected assessed museum approach and its old taper",a,b))
    north=s.objects["中北路北段 · 车行带 · 原5.5m轴线"]
    q=world(north)
    if abs(min(p.y for p in q)-N0)>.003 or abs(max(p.y for p in q)-324.55)>.003:
        raise ValueError("Northern tie-in changed")
    if not all(s.objects.get(n)and s.objects[n].type=="MESH" for n in MUTABLE):
        raise ValueError("Approach guard/walk objects absent")
    return cb,o.matrix_world@o.data.vertices[0].co

def shift(s,o,adjust):
    v=world(o); actions={}
    for i,p in enumerate(v):
        dx=adjust(p)
        if abs(dx)>.000025:
            q=p.copy();q.x+=dx;actions[i]=q
    if not actions:return 0
    old=o.data
    new=old.copy()
    new.name=old.name+" · 中段接口"
    un=o.matrix_world.inverted()
    for i,q in actions.items():new.vertices[i].co=un@q
    o.data=new
    new.update()
    return len(actions)

def tie_south(s):
    n=0
    for j in (-1,1):
        for suffix in (*S_GUIDE,S_CURB[j],S_PAINT[j]):
            label=("北向接驳 · 西侧短护栏 · "+suffix) if j<0 and suffix in S_GUIDE else suffix
            def adjust(p):
                y=p.y
                if not S0+.0001<y<=S1+.0001:return 0.
                now,old=width(j,y),old_south_half(y)
                if suffix==S_PAINT[j]:now,old=min(4.25,now-.24),min(4.25,old-.24)
                return j*(now-old)*smooth((y-S0)/.53)
            n+=shift(s,s.objects[label],adjust)
    return n

def tie_north(s,center):
    n=0
    for name in N_WALKS:
        def adjust(p):
            y=p.y
            if not N0-.00015<=y<N1-.00012:return 0.
            rel=p.x-center(y)
            if 2.74>abs(rel):raise ValueError(("Existing path is not on side of road",name,p))
            j=1 if rel>0 else -1
            return j*(width(j,y)-old_gate_half(j,y))
        n+=shift(s,s.objects[name],adjust)
    return n

def append_old_tracks(c,s,name,source,center,top):
    q=world(s.objects[source])
    end=max(v.y for v in q)
    if abs(end-234.80)>.015:raise ValueError(("Paint suffix changed",source,end))
    x=end-.002
    measured=sorted(set(round(v.x,5)for v in q if abs(v.y-end)<.002))
    if len(measured)!=4:raise ValueError(("Expected two paired stripes",source,measured))
    mo=s.objects[source].data.materials[0]
    h=max(v.z for v in q if abs(v.y-end)<.002)
    rr=breaks(float(end),LINE_END,.205)
    points=[];faces=[]
    for i in (0,2):
        u,v=[k-center(end)for k in measured[i:i+2]]
        vs,fs=cut_volume(s,name,rr,lambda y:((center(y)+u,mix(h,top(y)+.0043,smooth((y-end)/1.1))),
                                           (center(y)+v,mix(h,top(y)+.0043,smooth((y-end)/1.1)))),mo)
        k=len(points);points+=vs;faces.extend(tuple(k+i for i in f)for f in fs)
    mesh(c,name,points,faces,mo)

def apply_zhongbei_middle_link(s):
    if bpy.data.collections.get(COL):
        raise ValueError("Middle link already added")
    bounds,base=verify_input(s)
    center=lambda y:middle(bounds,y)
    top=lambda y:shell_top(y,base.z)
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["范围"]="旧南北渐收段和中间约33m未细化路面；原中轴、两头已标定段、交叉道路保留。"
    c["宽度口径"]="中段约8.9m为含两侧近护栏的铺装带，不是仅机动车净宽。低栏和支口按两机位。"
    c["南端接口平移点"]=tie_south(s)
    c["北端接口平移点"]=tie_north(s,center)
    rr=sorted_rows(S0,N1,.164,[*(z[0]for z in WIDTHS),S1,N0,250.,BM_Y,*MOUTH[-1],*MOUTH[1]])
    grade=mat(s,PREV)
    v,f=cut_volume(s,ROAD,rr,lambda y:((center(y)-width(-1,y),top(y)),(center(y)+width(1,y),top(y))),grade)
    mesh(c,ROAD,*add_volume(v,f),grade)
    for j in (-1,1):
        label=CURBS[j>0]; matc=mat(s,S_CURB[j])
        ee=MOUTH[j][0]+.02
        cr=breaks(S1,ee,.16);points=[];faces=[]
        for i,y in enumerate(cr):
            x=center(y)+j*width(j,y)
            z=top(y)+.003+.092*smooth((y-S1)/1.88)*smooth((ee-y)/.98)
            points.extend([(x,y,-.031),(x,y,z-.012),(x+.021*j,y,z),(x+.151*j,y,z),(x+.184*j,y,z-.027),
                           (x+.237*j,y,-.029)])
            if i:
                for k in range(5):
                    a=(i-1)*6+k; face=(a,a+1,a+7,a+6)
                    faces.append(face if j>0 else face[::-1])
        mesh(c,label,points,faces,matc)
        wm=mat(s,S_PAINT[j]);l=EDGES[j>0]
        end=RAILENDS[j]-.62
        qr=breaks(232.00012,end,.192)
        def paint(y):
            x=center(y)+j*(width(j,y)-.282)
            z=top(y)+.0046
            return ((x-.053,z),(x+.053,z))
        pv,pf=cut_volume(s,l,qr,paint,wm);mesh(c,l,pv,pf,wm)
    append_old_tracks(c,s,PAINT[0],"断口清楚的两道黄线",center,top)
    append_old_tracks(c,s,PAINT[1],"中心线两侧白色收边",center,top)
    white=mat(s,S_GUIDE[0]);blue=mat(s,S_GUIDE[3]);shoe=mat(s,"橡胶减速带 · 黄黑分块")
    stuff={RAIL:([],[],white),RAILBASE:([],[],shoe),RAILBLUE:([],[],blue)}
    for j in (-1,1):
        # Both original rail ends are retained. Span the next photographed
        # runs without a crossbar into either side street.
        old=s.objects[S_GUIDE[0] if j>0 else "北向接驳 · 西侧短护栏 · "+S_GUIDE[0]]
        w=world(old)
        end=max(p.y for p in w); sx=[p.x for p in w if abs(p.y-end)<.003]
        if abs(end-232.)>.008 or not sx:raise ValueError(("No terminal rail edge",old.name,end))
        xanchor=(min(sx)+max(sx))*.5
        xx=lambda y:mix(xanchor,center(y)+j*(width(j,y)-.193),smooth((y-end)/.80))
        posts=breaks(end,RAILENDS[j],2.01)
        v,f,m=stuff[RAIL];g,k,_=stuff[RAILBASE];b,l,_=stuff[RAILBLUE]
        for a,d in zip(posts,posts[1:]):
            stations=breaks(a,d,.14)
            for p,q in zip(stations,stations[1:]):
                for z,t in ((.479,.042),(.172,.032)):
                    bar(v,f,xx(p),xx(q),p,q,.030,z,t)
            for j_ in range(1,6):
                y=mix(a,d,j_/6)
                box(v,f,xx(y),y,.022,.028,.178,.478)
                box(b,l,xx(y),y,.024,.032,.179,.255)
        for y in posts:
            box(g,k,xx(y),y,.151,.185,top(y),top(y)+.055)
            box(v,f,xx(y),y,.049,.055,.106,.526)
    for name,(v,f,m) in stuff.items():mesh(c,name,v,f,m)
    dark=shoe; yellow=mat(s,"橡胶减速带 · 每块五枚黄嵌条")
    v=[];f=[];q=[];z=[];a=top(BM_Y)
    cx=center(BM_Y)
    for i in range(-12,13):
        x=cx+i*.325
        box(v,f,x,BM_Y,.313,.396,a,a+.041)
        if i%2!=0:
            for j in range(-2,3):box(q,z,x,BM_Y+j*.066,.226,.052,a+.041,a+.043)
    mesh(c,BUMP,v,f,dark);mesh(c,BUMPY,q,z,yellow)
    bpy.context.view_layer.update()
    return c
