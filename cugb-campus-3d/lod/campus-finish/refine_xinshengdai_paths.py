"""Xinshedai Plaza: continuous winding pedestrian routes seen in three aerial releases."""
import math
from collections import Counter
import bpy,bmesh
from mathutils import Vector
import refine_dining_north_access as road

COL="新生代广场 · 实景曲径网络"
FLOOR="新生代广场 · 连续曲径"
SRC="校方100/6664818 b南口近景；Esri Wayback 34007、41468、49999原生z19/x431576–431577/y198500–198501；航片估配非测绘"
J=(-36.804,263.579)
K=(-17.129,261.153)
# 41468 centreline pixels converted EPSG:3857 -> EPSG:32650 relative
# to official project origin, with end trims before obscured areas.
PATHS=(
 ((-53.905,242.721),(-53.879,246.142),(-52.941,249.101),(-52.007,251.603),(-50.389,253.644),(-47.404,254.762),(-43.504,255.646),(-40.522,256.308),(-38.224,257.431),(-37.294,259.249),(-36.816,261.983),J),
 (J,(-40.46,264.747),(-42.512,265.903),(-46.156,268.667),(-48.881,271.652),(-51.38,274.408),(-53.88,276.935),(-55.468,279.0)),
 (J,(-32.004,262.403),(-27.206,260.999),(-24.008,259.835),(-21.26,259.815),(-18.736,260.48),K),
 (K,(-15.515,262.51),(-14.588,264.099),(-13.886,266.147),(-13.872,267.972),(-14.542,270.258),(-15.25,271.4)),
 (K,(-15.773,258.634),(-14.645,256.344),(-13.281,254.966),(-11.683,254.27),(-6.646,254.232),(-.692,254.188),(1.825,253.942),(2.50,253.55)),
)
HALF=.53
COLLAR=1.05

def material():
    m=bpy.data.materials.new("新生代曲径 · 浅灰石砖");m.diffuse_color=(.63,.63,.59,1);m.use_nodes=True
    t=m.node_tree;n=t.nodes;l=t.links;p=n.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(.63,.63,.59,1);p.inputs["Roughness"].default_value=.88
    geo=n.new("ShaderNodeNewGeometry");geo.location=(-500,100)
    brick=n.new("ShaderNodeTexBrick");brick.location=(-275,100)
    brick.inputs["Brick Width"].default_value=.46;brick.inputs["Row Height"].default_value=.23
    brick.inputs["Scale"].default_value=1.;brick.inputs["Mortar Size"].default_value=.0015
    brick.inputs["Mortar Smooth"].default_value=.001
    brick.inputs["Color1"].default_value=(.61,.61,.56,1);brick.inputs["Color2"].default_value=(.66,.66,.62,1)
    brick.inputs["Mortar"].default_value=(.38,.39,.36,1)
    l.new(geo.outputs["Position"],brick.inputs["Vector"]);l.new(brick.outputs["Color"],p.inputs["Base Color"])
    return m
def spline(points):
    """Dense, smooth centreline; ends are exactly the picked stations."""
    out=[]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        p=points[i-1] if i else 2*a-b
        q=points[i+2] if i+2<len(points) else 2*b-a
        count=max(3,math.ceil((b-a).length/.25))
        for k in range(count):
            t=k/count
            out.append(.5*((2*a)+(-p+b)*t+(2*p-5*a+4*b-q)*t*t+(-p+3*a-3*b+q)*t*t*t))
    out.append(points[-1].copy());return out

def network(paths,entry_y):
    verts=[];ids={};faces=[];caps={J:[],K:[]}
    def vi(p):
        key=(round(float(p.x),6),round(float(p.y),6))
        if key not in ids:ids[key]=len(verts);verts.append(key)
        return ids[key]
    for j,raw in enumerate(paths):
        pts=[Vector(p) for p in raw]
        if j==0:pts[0].y=entry_y
        first=raw[0] if raw[0] in caps else None
        last=raw[-1] if raw[-1] in caps else None
        if first:pts[0]+=(pts[1]-pts[0]).normalized()*COLLAR
        if last:pts[-1]+=(pts[-2]-pts[-1]).normalized()*COLLAR
        curve=spline(pts);left=[];right=[]
        for i,p in enumerate(curve):
            a=curve[max(0,i-1)];b=curve[min(len(curve)-1,i+1)]
            u=(b-a).normalized();n=Vector((-u.y,u.x))
            left.append(vi(p+n*HALF));right.append(vi(p-n*HALF))
        for i in range(len(curve)-1):faces.append((left[i],right[i],right[i+1],left[i+1]))
        if first:caps[first].extend((left[0],right[0]))
        if last:caps[last].extend((left[-1],right[-1]))
    # A real joined collar at each fork uses exactly the neighbouring strip
    # endpoints. This is one union mesh rather than overlapping road ribbons.
    for loc,ends in caps.items():
        assert len(ends)==6 and len(set(ends))==6
        f=tuple(sorted(ends,key=lambda k:math.atan2(verts[k][1]-loc[1],verts[k][0]-loc[0])))
        faces.append(f)
    ec=Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]))
    assert max(ec.values())==2
    for ends in caps.values():
        for a,b in zip(ends[::2],ends[1::2]):
            assert ec[tuple(sorted((a,b)))]==2,("Junction gap",a,b)
    return verts,faces,ec

def apply(scene):
    if scene.collection.children.get(COL):raise ValueError("Duplicate Xinshedai path network")
    assert scene.objects.get("新生代广场 · 原边界草皮"),"Original park turf prerequisite"
    # Join exactly to the actual previously reconstructed north road shoulder.
    data=road.sections(scene.objects[road.OLD]);_,y,z=road.at(data,PATHS[0][0][0])
    assert abs(y-242.72)<.5,(y,z)
    verts,faces,ec=network(PATHS,y+.001)
    n=len(verts);top=z+.00045
    v=[(x,y,top)for x,y in verts]+[(x,y,-.027)for x,y in verts]
    f=list(faces)+[tuple(i+n for i in reversed(face))for face in faces]
    for (a,b),count in ec.items():
        if count==1:f.append((a,b,b+n,a+n))
    me=bpy.data.meshes.new(FLOOR);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1.
    bm.to_mesh(me);bm.free();me.update()
    me.materials.append(material())
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SRC
    c["范围"]="南口北接草坪，两处三向真分岔；只做三期航影共同显见弯曲步道；树遮止步、不补墙外连接"
    c["宽度 m"]=2*HALF;c["顶标高 m"]=top
    c["可辨中心线长度 m"]=sum(math.dist(a,b)for path in PATHS for a,b in zip(path,path[1:]))
    o=bpy.data.objects.new(FLOOR,me);c.objects.link(o);o["依据"]=SRC
    return c
def check(scene):
    c=scene.collection.children.get(COL);assert c and {o.name for o in c.objects}=={FLOOR}
    o=scene.objects[FLOOR];bm=bmesh.new()
    try:
        bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1.
    finally:bm.free()
    assert all(v.co.x>=-105.427784-.039920623*v.co.y+.1 for v in o.data.vertices)
    assert scene.objects.get("新生代广场 · 原边界草皮")
    return {"editable_meshes":1,"real_joined_forks":2,"witnessed_centreline_m":round(c["可辨中心线长度 m"],1),"nominal_width_m":c["宽度 m"],"grass_and_road_preserved":True}
