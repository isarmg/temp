"""B036 southeast forecourt: two photographed four-globe garden lamp fixtures."""
from math import cos,sin,pi
import bpy,bmesh
from mathutils import Vector,Matrix

COL="餐饮中心东南弧廊 · 两座四球庭院灯"
SRC="校方106/6664812 l近照可见两固定灯，107/6664811 l确认弧廊位置；以106 b圆盖为局部锚点，非测量"
BASES=((-51.64,164.81),(-72.59,164.26))
H=4.15

def material(name,color,metal,rough):
    m=bpy.data.materials.new(COL+" · "+name)
    m.diffuse_color=(*color,1);m.use_nodes=True
    nd=m.node_tree.nodes.get("Principled BSDF")
    nd.inputs["Base Color"].default_value=(*color,1)
    nd.inputs["Metallic"].default_value=metal;nd.inputs["Roughness"].default_value=rough
    return m

def mesh(c,name,v,f,m):
    data=bpy.data.meshes.new(name);data.from_pydata(v,[],f);data.update()
    o=bpy.data.objects.new(name,data);c.objects.link(o);data.materials.append(m);o["依据"]=SRC
    return o

def tube(parts,points,radii,n=16):
    """Closed cross-section sweep, following a smooth piecewise path."""
    v,f=parts;start=len(v);p=[Vector(a) for a in points]
    for j,(pt,r) in enumerate(zip(p,radii)):
        d=(p[min(j+1,len(p)-1)]-p[max(j-1,0)]).normalized()
        ref=Vector((0,0,1)) if abs(d.z)<.85 else Vector((1,0,0))
        a=d.cross(ref).normalized();b=d.cross(a).normalized()
        # Preserve phase at adjacent rings: avoid abrupt twist near ref toggle.
        if j:
            a=(old_a-d*old_a.dot(d)).normalized();b=d.cross(a).normalized()
        old_a=a
        for k in range(n):
            theta=2*pi*k/n;v.append(tuple(pt+r*(cos(theta)*a+sin(theta)*b)))
    f.append(tuple(start+k for k in range(n-1,-1,-1)))
    for j in range(len(p)-1):
        i=start+j*n
        for k in range(n):
            q=(k+1)%n;f.append((i+k,i+q,i+n+q,i+n+k))
    i=start+(len(p)-1)*n;f.append(tuple(i+k for k in range(n)))

def bezier(p0,p1,p2,p3,steps=12):
    a,b,c,d=map(Vector,(p0,p1,p2,p3))
    return [(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for t in (i/steps for i in range(steps+1))]

def spheres(c,name,centres,r,m):
    bm=bmesh.new()
    for p in centres:
        bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=r,matrix=Matrix.Translation(Vector(p)))
    data=bpy.data.meshes.new(name);bm.to_mesh(data);bm.free();data.update()
    o=bpy.data.objects.new(name,data);c.objects.link(o);data.materials.append(m)
    o["依据"]=SRC
    for p in data.polygons:p.use_smooth=True
    return o

def apply(scene):
    if scene.collection.children.get(COL):raise ValueError("Duplicate B036 garden lamps")
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SRC
    c["精度"]="仅复原两座四球庭院灯外观；轴位、杆高4.15m、球径0.36m、臂长均为照片估配"
    dark=material("暗灰金属",(.105,.115,.112),.48,.42)
    collar=material("风化暖灰底座",(.40,.39,.33),.30,.60)
    white=material("暖白灯罩",(.88,.85,.63),.03,.32)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for i,(x,y) in enumerate(BASES,1):
        ok,p,n,_,o,_=scene.ray_cast(dg,(x,y,.75),(0,0,-1),distance=1.4)
        if not ok or n.z<.65:raise ValueError(("B036 lamp ground",i,x,y))
        z=p.z
        pref=COL+" · %02d "%i
        base=([],[]);stem=([],[]);arms=([],[]);cups=([],[]);centres=[]
        tube(base,[(x,y,z-.008),(x,y,z+.035),(x,y,z+.07),(x,y,z+.10)],[.18,.18,.14,.105],24)
        tube(stem,[(x,y,z+.08),(x,y,z+.90),(x,y,z+2.75),(x,y,z+H-.29)],[.065,.052,.041,.036],20)
        # Four staggered globes observed at the head, on curled dark branches.
        for j,(angle,height,out) in enumerate(((.10,3.94,.39),(1.67,3.71,.47),(3.25,4.05,.40),(4.81,3.48,.49))):
            dx,dy=cos(angle),sin(angle)
            start=(x,y,z+height-.61)
            b=(x+dx*.05,y+dy*.05,z+height-.47)
            d=(x+dx*out,y+dy*out,z+height-.18)
            mid=(x+dx*out,y+dy*out,z+height-.49)
            pts=bezier(start,b,mid,d)
            tube(arms,pts,[.027-(.007*k/(len(pts)-1)) for k in range(len(pts))],12)
            tube(cups,[(d[0],d[1],d[2]-.018),(d[0],d[1],d[2]+.025),(d[0],d[1],d[2]+.042)],[.061,.085,.072],16)
            centres.append((d[0],d[1],z+height))
        mesh(c,pref+"基座",*base,collar)
        mesh(c,pref+"主杆",*stem,dark)
        mesh(c,pref+"弯臂",*arms,dark)
        mesh(c,pref+"球罩托座",*cups,dark)
        spheres(c,pref+"四个乳白球罩",centres,.18,white)
    return c

def check(scene):
    c=scene.collection.children.get(COL)
    assert c and len(c.objects)==10
    for o in c.objects:
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges),o.name
            assert abs(bm.calc_volume(signed=True))>1e-6,o.name
        finally:bm.free()
    return {"editable_meshes":10,"fixtures":2,"globes":8}
