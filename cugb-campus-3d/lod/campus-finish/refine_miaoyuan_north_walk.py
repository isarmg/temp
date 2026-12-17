"""Teaching 1 south stone walk along the northern edge of Miaoyuan.
Sources: two independent CUGB panorama stations 070 and 071 and the
exposed park strip in World Imagery archive 34007 + the current footprint
context. This is an alignment-model repair, not cadastral measurement.
"""
from bisect import bisect_right
from math import ceil
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="淼园北缘 · 教1南侧石板步道"
WALK="淼园北缘 · 连续石板步道"
EDGES=("淼园北缘 · 园侧平石边带","淼园北缘 · 楼侧平石边带")
OLD="教1西侧 · 浅灰慢行侧铺面"
TERRAIN="OSM 校园地表"
PARK="花园 · 原边界草皮"
DRIP="立面脚窄灰石散水带"
SOURCE="中国地质大学(北京)学校全景 070/6664848(f,r,b) 与 071/6664847(r)；Esri Wayback 34007 / World Imagery z19；模型拟合"
Y0,Y1=277.80,280.28
# Measured appearance: narrow entry widens to the regular stone walk;
# the final extent stops at the panorama neighbourhood, not the entire park.
STATIONS=((357.7,278.19,2.50),(365.,277.65,2.83),(374.,276.77,3.13),
          (385.,275.92,3.30),(396.,275.76,3.27),(403.,275.91,3.20),
          (409.6,276.08,3.19))
XMAX=STATIONS[-1][0]
X0=STATIONS[0][0]
ZC=.073
TRIM=.127
DROP=.039

def lerp(a,b,t):return a+(b-a)*t

def smooth(x):
    x=max(0.,min(1.,x))
    return x*x*(3.-2.*x)

def sections(a,b,step=.175):
    n=ceil((b-a)/step)
    return [lerp(a,b,k/n) for k in range(n+1)]

def mesh_tree(o):
    v=[o.matrix_world@p.co for p in o.data.vertices]
    f=[tuple(p.vertices) for p in o.data.polygons]
    return v,f,BVHTree.FromPolygons(v,f)

def cast(t,x,y,z=2):
    r,n,i,d=t.ray_cast(Vector((x,y,z)),Vector((0,0,-1)),3.)
    return r,n,i,d

def x_at_y(v,f,y):
    x=[]
    for poly in f:
        for i,j in zip(poly,poly[1:]+poly[:1]):
            a,b=v[i],v[j]
            if a.y<=y<b.y or b.y<=y<a.y:
                x.append(a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y))
    if not x:raise ValueError(("No back side of current west apron at seam y=",y))
    return max(x)

def pavement_at(x):
    i=min(len(STATIONS)-2,max(0,bisect_right([a[0] for a in STATIONS],x)-1))
    l,r=STATIONS[i:i+2]
    t=min(1.,max(0.,(x-l[0])/(r[0]-l[0])))
    return tuple(lerp(l[j],r[j],t) for j in (1,2))

def natural_z(g,p,x,y):
    a,_,_,_=cast(g,x,y)
    if a is None or not -.065<=a.z<=.03:raise ValueError(("No known support surface",x,y,a))
    b,_,_,_=cast(p,x,y)
    return max(a.z,b.z if b is not None else -.075)

def indexes(scene):
    prev=scene.objects.get(OLD)
    soil=scene.objects.get(TERRAIN)
    grass=scene.objects.get(PARK)
    if not all(o is not None and o.type=="MESH" for o in (prev,soil,grass)):
        raise ValueError("This patch needs the already surveyed teaching-1 west apron and the known park grade.")
    if scene.objects.get(DRIP) is None:raise ValueError("Teaching-1 south wall anchor not found.")
    av,af,at=mesh_tree(prev)
    gt=mesh_tree(soil)[2]
    pt=mesh_tree(grass)[2]
    return av,af,at,gt,pt

def seam_profile(a,fs,at,y):
    x=x_at_y(a,fs,y)-.022
    p,_,_,_=cast(at,x,y)
    if p is None or not .063<=p.z<=.176 or not 349.1<=x<=355.7:
        raise ValueError(("Unexpected west apron hinge",x,y,p))
    return x,p.z

def point(a,fs,at,g,p,s,j):
    """s < X0 is a warped seam to a fixed x station; j is 0..1 across the walk."""
    c0,w0=pavement_at(X0)
    h=lambda y:seam_profile(a,fs,at,y)
    if s<X0:
        t=max(0.,s)
        y_seam=lerp(Y0,Y1,j)
        x0,z=h(y_seam)
        x=lerp(x0,X0,t)
        y=lerp(y_seam,c0+(j-.5)*w0,t)
        return (x,y,lerp(z+.0017,ZC,smooth(t)))
    c,w=pavement_at(s)
    x=s;y=c+(j-.5)*w
    # Base soil and the pre-existing park lawn meet near the end. Follow the
    # higher supporting surface for the last cross-section instead of creating
    # a spurious transverse step where the two meshes overlap.
    natural_z(g,p,x,y)
    tip=smooth((XMAX-x)/1.65)
    return (x,y,lerp(.0265,ZC,tip))

def material(name,base,stone=False):
    m=bpy.data.materials.get(name)
    if m is not None:return m
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*base,1)
    m.use_nodes=True
    n=m.node_tree.nodes
    l=m.node_tree.links
    bs=n.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*base,1)
    bs.inputs["Roughness"].default_value=.88
    if stone:
        source=n.new("ShaderNodeNewGeometry")
        brick=n.new("ShaderNodeTexBrick")
        brick.offset=.49
        brick.offset_frequency=2
        brick.inputs["Color1"].default_value=(*base,1)
        brick.inputs["Color2"].default_value=(*(c*.906 for c in base),1)
        brick.inputs["Mortar"].default_value=(.175,.168,.159,1)
        brick.inputs["Mortar Size"].default_value=.007
        brick.inputs["Mortar Smooth"].default_value=.0025
        brick.inputs["Scale"].default_value=1.
        brick.inputs["Brick Width"].default_value=.91
        brick.inputs["Row Height"].default_value=.53
        l.new(source.outputs["Position"],brick.inputs["Vector"])
        l.new(brick.outputs["Color"],bs.inputs["Base Color"])
        bump=n.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=.16
        bump.inputs["Distance"].default_value=.005
        l.new(brick.outputs["Fac"],bump.inputs["Height"])
        bump.invert=True
        l.new(bump.outputs["Normal"],bs.inputs["Normal"])
    return m

def surface(c,name,rows,mat,bottom=None):
    n=len(rows[0])
    count=len(rows)
    v=[q for r in rows for q in r]
    # cross-rows run south->north; longitudinal direction is west->east.
    f=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1)
       for i in range(count-1) for j in range(n-1)]
    if bottom is not None:
        nn=len(v)
        v.extend((x,y,bottom) for x,y,z in list(v))
        f.extend(tuple(nn+i for i in reversed(t)) for t in list(f))
        perimeter=list(range(n))
        perimeter.extend(i*n+n-1 for i in range(1,count))
        perimeter.extend((count-1)*n+i for i in range(n-2,-1,-1))
        perimeter.extend(i*n for i in range(count-2,0,-1))
        for i,j in zip(perimeter,perimeter[1:]+perimeter[:1]):
            f.append((i,j,nn+j,nn+i))
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f)
    if m.validate(verbose=False):raise ValueError(("invalid pavement topology",name))
    m.materials.append(mat)
    m.update()
    o=bpy.data.objects.new(name,m)
    o["来源"]=SOURCE
    c.objects.link(o)
    return o

def apply_miaoyuan_north_walk(scene):
    if bpy.data.collections.get(COL):raise ValueError("Miaoyuan northern walk patch already present.")
    a,f,at,g,p=indexes(scene)
    stations=[i/28 for i in range(28)]+sections(X0,XMAX)
    body=[[point(a,f,at,g,p,s,j/16) for j in range(17)] for s in stations]
    # Stone edging is flush; it neither acts as a tall road kerb nor blocks the entry.
    trim={}
    eds=[i/22 for i in range(2,22)]+sections(X0,408.9)
    for side,name in enumerate(EDGES):
        flank=[]
        for s in eds:
            row=[]
            y_range=(Y1-Y0) if s<X0 else pavement_at(s)[1]
            for k in ((.006,TRIM/y_range) if side==0 else (1.-TRIM/y_range,.994)):
                x,y,z=point(a,f,at,g,p,s,k)
                row.append((x,y,z+.003))
            flank.append(row)
        trim[name]=flank
    c=bpy.data.collections.new(COL)
    scene.collection.children.link(c)
    c["范围"]="只补教1南侧的东西向步道；保留既有教1西侧铺面、南墙散水、园井与廊架。"
    c["尺寸等级"]="沿入园后可见位置拟合；非施工测量，不新增未知的支路。"
    surface(c,WALK,body,material("淼园北缘 · 暖浅灰错缝石板",(.447,.444,.420),True),bottom=-DROP)
    edging=material("淼园北缘 · 浅灰平缘石",(.50,.492,.474))
    for name,rows in trim.items():
        surface(c,name,rows,edging)
    return c
