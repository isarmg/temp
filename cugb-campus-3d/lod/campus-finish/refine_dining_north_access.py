"""Recover the paved approach to the dining centre's north entrance."""
from bisect import bisect_right
from math import floor
import random
import bpy

COL = "北马路 · 餐饮中心北门接道"
OLD = "residential · w627111142"
STAIRS = "北门 · 每级灰石踏沿"
TREAD = "北门 · 四级石板踏步"
ROAD, LANDING, STONE, BRICK = (f"北门接道 · {k}" for k in
    ("连续铺装基层", "餐饮中心门前接坡", "错缝灰石路面", "北缘浅色步行带"))
NEW = {ROAD, LANDING, STONE, BRICK}

# x, south edge and north edge in the UTM-based scene. Both endpoint
# sections come from the preserved road mesh, not from a guessed centre line.
PLAN = (
    (-103.40, None, None),
    (-96.10, 231.52, 240.49),
    (-86.20, 231.46, 240.78),
    (-75.60, 231.36, 241.48),
    (-66.10, 231.13, 242.19),
    (-58.80, 231.03, 242.42),
    (-50.50, 231.28, 242.83),
    (-40.35, 231.42, 243.11),
    (-33.30, 231.65, 243.13),
    (-25.90, 231.81, 243.18),
    (-21.00, None, None),
)
A, B = PLAN[0][0], PLAN[-1][0]
TLEFT, TRIGHT = (-67.628743, 223.471725), (-55.088760, 223.597183)


def mix(a,b,t):
    return a+(b-a)*t


def old_section(o,x):
    v=[o.matrix_world@p.co for p in o.data.vertices]
    found=[]
    ends=[]
    for e in o.data.edges:
        a,b=(v[i] for i in e.vertices)
        if abs(a.x-b.x)<1e-7 or (a.x-x)*(b.x-x)>0:
            continue
        t=(x-a.x)/(b.x-a.x)
        y,z=mix(a.y,b.y,t),mix(a.z,b.z,t)
        if 233.2<y<244.4:
            found.append(y); ends.append(z)
    if not found or not (4.91<max(found)-min(found)<5.09 and
                         all(.050<z<.056 for z in ends)):
        raise ValueError(f"Unexpected preserved north road section at {x}: {found}")
    return min(found),max(found),sum(ends)/len(ends)


def sections(old):
    out=[]
    for x,lo,hi in PLAN:
        a,b,z=old_section(old,x)
        if lo is not None and not (lo<a and hi>b):
            raise ValueError(f"Observed stone would not cover the schematic roadway at {x}")
        out.append((x,a if lo is None else lo,b if hi is None else hi,
                    z+(.00072 if lo is None else .0062)))
    return out


def at(rows,x):
    xs=[a[0] for a in rows]
    i=min(len(xs)-2,max(0,bisect_right(xs,x)-1))
    a,b=rows[i:i+2]; t=(x-a[0])/(b[0]-a[0])
    return tuple(mix(a[k],b[k],t) for k in (1,2,3))


def stair_edge(x):
    return mix(TLEFT[1],TRIGHT[1],(x-TLEFT[0])/(TRIGHT[0]-TLEFT[0]))


def landing_pos(rows,u,t):
    x=mix(mix(TLEFT[0]+.10,TRIGHT[0]-.10,u),mix(-69.58,-51.55,u),t)
    a,_,h=at(rows,x)
    return (x,mix(stair_edge(x)-.012,a+.102,t),mix(-.0139,h-.00088,t))


def material(name,rgb):
    m=bpy.data.materials.get(name)
    if m is None:
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*rgb,1)
        m.roughness=.86
        m.use_nodes=True
        p=m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=(*rgb,1)
        p.inputs["Roughness"].default_value=.86
    return m


def make(c,name,verts,faces,mats,indices=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh);c.objects.link(obj)
    for m in mats:mesh.materials.append(m)
    if indices:
        mesh.polygons.foreach_set("material_index",indices)
    return obj


def solid(c,name,pairs,m):
    # Per-station order: left-top, right-top, left-bottom, right-bottom.
    v=[]; face=[]
    for a,b in pairs:v.extend((a,b,(a[0],a[1],-.063),(b[0],b[1],-.063)))
    face.append((0,2,3,1))
    for k in range(0,len(v)-4,4):
        face.extend(((k,k+1,k+5,k+4),(k+2,k+6,k+7,k+3),
                     (k,k+4,k+6,k+2),(k+1,k+3,k+7,k+5)))
    k=len(v)-4;face.append((k,k+1,k+3,k+2))
    return make(c,name,v,face,[m])


def clip(poly,distance):
    if not poly:return []
    pts=[];a=poly[-1];da=distance(*a)
    for b in poly:
        db=distance(*b)
        if (da>=0)!=(db>=0):
            t=da/(da-db);pts.append((mix(a[0],b[0],t),mix(a[1],b[1],t)))
        if db>=0:pts.append(b)
        a,da=b,db
    return pts


def tiling(c,name,rows,mats,north=False):
    rng=random.Random(53671 if north else 53670)
    face=[];ve=[];idx=[]
    dx,dy=(.49,.25) if north else (1.17,.643)
    g=.0068 if north else .0085
    # Same face planes as the underlying segmented surface; tile clips keep
    # their seams from protruding beyond the photographic evidence envelope.
    for j in range(-23,26):
        y0=237.+j*dy+g*.5;y1=y0+dy-g
        phase=(j%3)*dx/3
        for i in range(floor((A+70.)/dx)-2,floor((B+70.)/dx)+3):
            x0=-70.+i*dx+phase+g*.5;x1=x0+dx-g
            q0=y0+.024*(x0+65.);q1=y0+.024*(x1+65.)
            p0=[(x0,q0),(x1,q1),(x1,q1+y1-y0),(x0,q0+y1-y0)]
            material_index=rng.choices(range(len(mats)),(.53,.30,.10,.07))[0]
            for a,b in zip(rows,rows[1:]):
                if x1<=a[0] or x0>=b[0]:continue
                def k(x):return (x-a[0])/(b[0]-a[0])
                def limits(x):
                    lo=mix(a[1],b[1],k(x));hi=mix(a[2],b[2],k(x))
                    band=min(.82,max(.0,(hi-lo-5.)*.16))
                    return ((hi-band,hi) if north else (lo,hi-band))
                p=p0
                for d in (lambda x,y:x-a[0],lambda x,y:b[0]-x,
                          lambda x,y:y-limits(x)[0],lambda x,y:limits(x)[1]-y):
                    p=clip(p,d)
                if len(p)<3 or abs(sum(x*e-d*y for (x,y),(d,e) in zip(p,p[1:]+p[:1])))<1e-5:
                    continue
                n=len(ve);face.append(tuple(range(n,n+len(p))));idx.append(material_index)
                ve.extend((x,y,mix(a[3],b[3],k(x))+.00063) for x,y in p)
    return ve,face,idx


def apply_dining_north_access(scene):
    if scene.collection.children.get(COL):
        raise ValueError("North dining access is already present.")
    old=scene.objects.get(OLD)
    st=scene.objects.get(STAIRS)
    if old is None or st is None or not scene.objects.get(TREAD):
        raise ValueError("Missing original north road or dining entrance.")
    actual=[st.matrix_world@p.co for p in st.data.vertices]
    for x,y in (TLEFT,TRIGHT):
        if not any(abs(q.x-x)<.009 and abs(q.y-y)<.009 and abs(q.z-.14)<.006
                   for q in actual):
            raise ValueError(f"Dining plinth moved, re-fit north approach: {(x,y)}")
    r=sections(old)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    grout=material("北门接道 · 灰色灰缝基层",(.279,.282,.274))
    grey=[material(f"北门接道 · 灰石 {i+1}",rgb) for i,rgb in enumerate(
        ((.386,.393,.378),(.407,.414,.400),(.430,.431,.412),(.349,.358,.351)))]
    warm=[material(f"北门接道 · 暖石 {i+1}",rgb) for i,rgb in enumerate(
        ((.467,.443,.375),(.492,.469,.401),(.458,.442,.397),(.419,.407,.362)))]
    road=solid(c,ROAD,[((x,hi,z),(x,lo,z)) for x,lo,hi,z in r],grout)
    road["road_width_class"]="照片覆盖的连续硬质铺装宽度，不是机动车道净宽"
    road["legacy_road_source"]=OLD
    road["source_panoramas"]="100/6664818; 101/6664817; 104–106/6664814–6664812"
    road["source_native_aerial"]="z19 Google x431575–431577; Esri Wayback release 34007 shared x431575–431576; y198501–198502"
    path_ts=(.0,.12,.26,.42,.57,.72,.87,1.)
    solid(c,LANDING,[(landing_pos(r,0,t),landing_pos(r,1,t)) for t in path_ts],grout)
    v,f,ix=tiling(c,STONE,r,grey)
    # The entry uses the same horizontal palette and actual split joints.
    # Match the ramp's row stations so no tile bridges a facet crease.
    rng=random.Random(120036)
    for j,(ta,tb) in enumerate(zip(path_ts,path_ts[1:])):
        dt=(tb-ta)/2
        for half in range(2):
            a=ta+dt*half+.00052;b=a+dt-.00104
            for i in range(-1,15):
                u0=max(0.,(i+(j+half)%2*.5)/14.+.00032)
                u1=min(1.,(i+1+(j+half)%2*.5)/14.-.00032)
                if u1<=u0:continue
                points=[landing_pos(r,u,t)for u,t in ((u0,a),(u1,a),(u1,b),(u0,b))]
                n=len(v);f.append(tuple(range(n,n+4)));ix.append(rng.choices(range(4),(.55,.29,.10,.06))[0])
                v.extend((x,y,z+.00048) for x,y,z in points)
    make(c,STONE,v,f,grey,ix)
    v,f,ix=tiling(c,BRICK,r,warm,north=True)
    make(c,BRICK,v,f,warm,ix)
    c["source_scope"]="北马路 x -103.4 至 -21.0；学14、新生代广场绿地、餐饮楼和外部沥青原状保留"
    return c
