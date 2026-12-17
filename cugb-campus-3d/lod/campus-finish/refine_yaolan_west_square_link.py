"""Extend the evidence-backed west arm to the north edge of Dongri Square."""
from bisect import bisect_right
from math import ceil
import bpy
from mathutils import Vector
import refine_yaolan_junction as join

COL="摇篮路西段 · 冬日广场北缘接续"
ROAD="摇篮路西段 · 连续沥青"
WINGS={-1:"摇篮路西段 · 旧路口南肩接续",1:"摇篮路西段 · 旧路口北肩接续"}
CURBS={-1:"摇篮路西段 · 南缘石",1:"摇篮路西段 · 北缘石"}
WALK={-1:"摇篮路西段 · 园侧步行铺面",1:"摇篮路西段 · 楼侧步行铺面"}
RAIL="摇篮路西段 · 白色栏杆"
FEET="摇篮路西段 · 栏杆脚座"
BLUE="摇篮路西段 · 栏杆蓝段"
PAINT="摇篮路西段 · 黄虚线与园侧黄边"
GROUP="摇篮路西段 · 十块原道牙保留分组"
MASK="摇篮路西段 · 冬日广场北沿旧道牙遮罩"
OLD_WEST_CURBS={-1:"摇篮路西口 · 缘石·南",1:"摇篮路西口 · 缘石·北"}
A,C,B=54.,99.,110.75
BRANCH=(84.66,92.06)
PROFILES=((A,2.751,2.751),(64.,3.78,3.64),(75.,3.91,3.67),(85.8,3.93,3.65),
          (96.6,3.86,3.71),(103.5,3.805,3.80),(B,3.80,3.80))
SOURCE=("校方学院路全景 115/6664803 r,b 与 119/6664799 f,b,l；"
        "Google z19/198504/431578 与 Esri Wayback 34007 对接；模型拟合")
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def smooth(t):
    a=max(0.,min(1.,t));return a*a*(3.-2.*a)
def mix(a,b,t):return a+(b-a)*t
def rows(a,b,step=.18,knots=()):
    n=max(1,ceil((b-a)/step))
    points=sorted([mix(a,b,i/n) for i in range(n+1)]+[x for x in knots if a<x<b])
    return [x for i,x in enumerate(points)if not i or x-points[i-1]>2.e-4]
def shoulder(s,x):
    i=max(0,min(len(PROFILES)-2,bisect_right([p[0]for p in PROFILES],x)-1))
    a,b=PROFILES[i:i+2];j=1+(s>0)
    return mix(a[j],b[j],smooth((x-a[0])/(b[0]-a[0])))
def center(line,x):
    p,q=line(x)
    if not 5.48<q-p<5.52:raise ValueError(("Original west road section changed",x,p,q))
    return (p+q)*.5
def edge(line,s,x):
    return center(line,x)+s*shoulder(s,x)
def wear(x,z):
    if x>=C:return join.surf_z(x,z)+.00052
    return z+mix(.00055,.00132,smooth((x-(C-1.5))/1.5))
def rail_offset(side,x):
    regular=3.17 if side<0 else 3.24
    # The fixed western street corridor eases outward towards the earlier
    # measured 085 approach; its feet remain clear of that old road core.
    outer=3.50 if side<0 else 3.53
    return min(shoulder(side,x)-.255,mix(regular,outer,smooth((x-99.)/7.0)))

def proved_junction_paint(s):
    c=s.collection.children.get(COL)
    o=s.objects.get(PAINT)
    if c is None and o is None:return ()
    assert c and o and c.objects.get(PAINT)==o and o.type=='MESH'
    assert o.data.materials[0]==s.objects["断口清楚的两道黄线"].data.materials[0]
    l,z=join.axis(s.objects[join.OLD])
    for v in join.world(o):
        assert 62.39<v.x<109.58 and abs(v.z-wear(v.x,z)-.0038)<.00012,v
        assert min(abs(v.y-center(l,v.x)),abs(v.y-edge(l,-1,v.x)-.246))<.0502,v
    return (o.name,)

def blocks(o):
    found=[];old=join.targeted_west_curb(o)
    for ids,p in join.islands(o):
        x,y,z=zip(*(tuple(q)for q in p))
        if A-.0023<=min(x)<C-2. and max(x)<=C+.0023 and 114.9<min(y)<121.6:
            if len(ids)!=8 or old.intersection(ids) or min(z)<.015 or max(z)>.222:
                raise ValueError(("Unexpected western curb island",min(x),max(x),min(y),len(ids)))
            found.append(ids)
    if len(found)!=10 or len({i for j in found for i in j})!=80:
        raise ValueError(("Expected native x54–99 ten curb islands",[(min(s),max(s))for s in found]))
    return frozenset(i for j in found for i in j)

def checked_legacy_mask(s,o):
    """Prove the second mask cannot mask any junction/east/raw survey geometry."""
    c=s.collection.children.get(COL)
    g=o.vertex_groups.get(GROUP);m=o.modifiers.get(MASK)
    if c is None and g is None and m is None:return frozenset()
    if not(c and g and m and m.type=='MASK' and m.mode=='VERTEX_GROUP' and m.vertex_group==g.name
           and m.show_render and m.show_viewport and m.invert_vertex_group and abs(m.threshold-.5)<1.e-6):
        raise ValueError("Malformed Dongri west curb mask")
    actual={v.index for v in o.data.vertices if any(k.group==g.index and abs(k.weight-1)<1e-6 for k in v.groups)}
    expect=blocks(o)
    assert actual==expect,(len(actual),len(expect))
    return expect

def mat(s,n):
    o=s.objects[n]
    if not(o.type=='MESH'and o.data.materials and o.data.materials[0]):
        raise ValueError(("No existing compatible pavement/furniture material",n))
    return o.data.materials[0]
def mesh(c,n,p,f,m):
    a=bpy.data.meshes.new(n)
    a.from_pydata(p,[],f)
    if a.validate(verbose=False):raise ValueError(("Invalid west link component",n))
    a.materials.append(m);a.update()
    o=bpy.data.objects.new(n,a);c.objects.link(o);o["来源"]=SOURCE
    return o
def strip(c,n,rr,sect,material,bottom=None):
    p=[];f=[];ncol=None
    for x in rr:
        row=sect(x)
        if ncol is None:ncol=len(row)
        if ncol!=len(row):raise ValueError("Inconsistent section")
        p.extend((x,y,z)for y,z in row)
        i=len(p)-2*ncol
        if i>=0:f.extend((i+j,i+ncol+j,i+ncol+j+1,i+j+1)for j in range(ncol-1))
    if bottom is not None:
        count=len(p);p.extend((x,y,bottom)for x,y,z in p.copy())
        f.extend(tuple(count+i for i in reversed(face))for face in f.copy())
        per=[*range(0,count,ncol),*(count-ncol+j for j in range(1,ncol)),
             *range(count-ncol-1,0,-ncol),*range(ncol-2,0,-1)]
        f.extend((j,i,i+count,j+count)for i,j in zip(per,per[1:]+per[:1]))
    return mesh(c,n,p,f,material)
def block(p,f,x,y,u,v,z0,z1):
    i=len(p)
    p.extend((x+a*u/2,y+b*v/2,z)for z in (z0,z1)for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)))
    f.extend(tuple(i+j for j in q)for q in CUBE)
def beam(p,f,a,b,ay,by,w,z,h):
    i=len(p)
    p.extend((x,y,d)for d in (z-h/2,z+h/2)for x,y in
             ((a,ay-w/2),(b,by-w/2),(b,by+w/2),(a,ay+w/2)))
    f.extend(tuple(i+j for j in u)for u in CUBE)
def remap_curbs(s,line,kind):
    n=0
    for side,name in OLD_WEST_CURBS.items():
        o=s.objects[name];p=join.world(o)
        assert abs(min(v.x for v in p)-C)<.002 and abs(max(v.x for v in p)-117.)<.002
        new=o.data.copy();new.name=o.data.name+" · 冬日广场侧接口"
        iv=o.matrix_world.inverted()
        for i,v in enumerate(p):
            if v.x<C-.001 or v.x>=B-.0001:continue
            old=join.band(line,v.x)[side>0]
            v.y+=edge(line,side,v.x)-old
            new.vertices[i].co=iv@v;n+=1
        o.data=new;new.update()
    return n
def curb_height(side,x,ztop):
    ht=mix(.111,.218,max(1-smooth((x-A)/4.6),smooth((x-(C-4.2))/4.2)))
    if side<0:
        a,b=BRANCH
        ht=mix(ztop+.004,ht,max(1-smooth((x-a+1.15)/1.15),smooth((x-b)/1.20)))
    return ht

def apply_yaolan_west_square_link(s):
    if s.collection.children.get(COL):raise ValueError("Dongri west link already built")
    old=s.objects[join.WEST_STONES]
    if not old.modifiers.get(join.WEST_MASK):raise ValueError("Require existing verified Yaolan junction")
    if not s.objects.get("residential · w1478721486"):raise ValueError("Mapped B028 branch missing")
    cut=blocks(old)
    line,z=join.axis(s.objects[join.OLD]);track=s.objects[join.ROAD]
    got=join.world(track)
    if abs(min(p.x for p in got)-C)>.002:raise ValueError("Earlier east approach has changed")
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["边界"]="保留 x≥110.75 已证中北路口西臂及过街。x=54–99 新铺面，x=99–110.75 仅补原铺面外肩。"
    c["尺度"]="常规中央沥青及近缘宽约7.4–7.6m；栏内宽约6.2–6.6m，区别于靠园步道。"
    g=old.vertex_groups.new(name=GROUP);g.add(sorted(cut),1.,'REPLACE')
    m=old.modifiers.new(MASK,'MASK');m.mode='VERTEX_GROUP';m.vertex_group=g.name
    m.invert_vertex_group=True;m.threshold=.5
    c["已平移接头顶点"]=remap_curbs(s,line,"edge")
    asphalt=mat(s,join.ROAD)
    extra=tuple(x[0]for x in PROFILES)+BRANCH
    strip(c,ROAD,rows(A,C,.17,extra),lambda x:tuple((edge(line,k,x),wear(x,z))for k in (-1,1)),asphalt,-.047)
    for side in (-1,1):
        def wing(x):
            u=join.band(line,x)[side>0]-side*.013
            v=edge(line,side,x)
            return tuple((y,wear(x,z))for y in sorted((u,v)))
        strip(c,WINGS[side],rows(C,B,.154,extra),wing,asphalt,-.047)
        def edge_section(x):
            y=edge(line,side,x);h=curb_height(side,x,wear(x,z))
            vals=[(y,-.023),(y,h),(y+side*.20,h),(y+side*.297,-.023)]
            return tuple(vals[::-1]) if side<0 else tuple(vals)
        # No residual bevel crosses the B028 spur. Only taper the separate
        # terminal stones on its flanks, exposing the original paved return.
        curb_ranges=((A,BRANCH[0]),(BRANCH[1],C)) if side<0 else ((A,C),)
        points=[];faces=[]
        for l0,l1 in curb_ranges:
            offset=len(points)
            for i,x in enumerate(rows(l0,l1,.17,extra)):
                points.extend((x,y,zz)for y,zz in edge_section(x))
                if i:
                    j0=offset+(i-1)*4
                    for k in range(3):
                        a=j0+k
                        faces.append((a,a+4,a+5,a+1))
        mesh(c,CURBS[side],points,faces,old.data.materials[0])
        walkway_mat=mat(s,"连续浅暖人行道")
        walkway_ranges=((58.8,82.9),(93.1,107.5)) if side<0 else ((58.8,107.5),)
        pp=[];ff=[]
        for a,b in walkway_ranges:
            rr=rows(a,b,.29)
            k=len(pp)
            for i,x in enumerate(rr):
                t=smooth((x-a)/2.15)*smooth((b-x)/2.15)
                base=edge(line,side,x)+side*.209
                w=.013+t*(1.06 if side<0 else 1.22)
                y=[base,base+side*w]
                v=[.023+t*.089,.014+t*.050]
                yv=sorted(zip(y,v));pp.extend((x,u,zz)for u,zz in yv)
                if i:
                    h=k+(i-1)*2;ff.append((h,h+2,h+3,h+1))
        mesh(c,WALK[side],pp,ff,walkway_mat)
    white=mat(s,"慢行低护栏 · 边线")
    dark=mat(s,"橡胶减速带 · 黄黑分块")
    blue=mat(s,"护栏蓝漆底段")
    v,f,g,j,h,k=[],[],[],[],[],[]
    for side,ranges in ((-1,((62.,83.83),(92.92,107.22))), (1,((61.75,107.46),))):
        # Rail envelope is narrower than the paved envelope; the park side
        # retains the outer wear strip and the south branch stays open.
        yy=lambda x:center(line,x)+side*rail_offset(side,x)
        for l,r in ranges:
            stations=rows(l,r,1.92)
            for i,(a,b)in enumerate(zip(stations,stations[1:])):
                for zz,t in ((.483,.047),(.176,.036)):
                    beam(v,f,a,b,yy(a),yy(b),.029,zz,t)
                for k0 in range(1,6):
                    x=mix(a,b,k0/6.)
                    block(v,f,x,yy(x),.026,.025,.177,.486)
                    block(h,k,x,yy(x),.029,.027,.178,.250)
            for x in stations:
                ys=yy(x)
                block(v,f,x,ys,.060,.054,.111,.536)
                block(g,j,x,ys,.204,.182,wear(x,z),.124)
    for n,a,b,m in ((RAIL,v,f,white),(FEET,g,j,dark),(BLUE,h,k,blue)):mesh(c,n,a,b,m)
    yellow=mat(s,"断口清楚的两道黄线")
    v,f=[],[]
    for a,b,side in [*((64.4+i*5.27,min(64.4+i*5.27+2.35,109.56),0)for i in range(9)),
                      (62.4,83.75,-1),(93.08,105.30,-1)]:
        if b-a<.10:continue
        rr=rows(a,b,.19);ix=len(v)
        for i,x in enumerate(rr):
            yy=center(line,x) if not side else edge(line,side,x)+.246
            v.extend((x,yy+u,wear(x,z)+.0038)for u in (-.049,.049))
            if i:
                a=ix+(i-1)*2;f.append((a,a+2,a+3,a+1))
    mesh(c,PAINT,v,f,yellow)
    bpy.context.view_layer.update()
    assert checked_legacy_mask(s,old)==cut
    return c
