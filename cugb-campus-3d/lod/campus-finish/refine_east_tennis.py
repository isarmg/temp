"""Replace the generic east tennis enclosure lines by three mapped courts."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

from refine_east_courts import area, material, source_perimeter

BASE = "地质大学网球场"
LEGACY = BASE + " · 运动划线示意"
LABEL = BASE + " · 三块蓝场及白线"
SURFACE = ("网球场 · 浅蓝外围", "网球场 · 深蓝场内", "网球场 · 浅色标线")
COLORS = ((.145,.300,.427),(.083,.171,.263),(.69,.74,.78))
Z = .15
# NW, NE, SE, SW from primary imagery, converted to local UTM.
COURTS = (
    ((280.35,-79.77),(290.89,-79.62),(291.85,-103.58),(281.09,-103.73)),
    ((295.70,-79.20),(305.77,-79.05),(306.75,-102.78),(296.44,-102.93)),
    ((310.59,-78.63),(320.66,-78.47),(321.64,-102.20),(311.56,-102.36)),
)
LINE_U, LINE_V = .0075, .0032  # approx. 8 cm, visual estimate, not surveyed
SINGLE = (.126,.874)
SERVICE = (.225,.775)

def point(court,u,v):
    a,b,c,d=court
    return tuple((1-v)*((1-u)*a[i]+u*b[i])+v*((1-u)*d[i]+u*c[i]) for i in (0,1))

def painted(u,v):
    return (
        min(u,1-u)<LINE_U or min(v,1-v)<LINE_V
        or any(abs(u-s)<LINE_U/2 for s in SINGLE)
        or (SINGLE[0]<u<SINGLE[1] and any(abs(v-s)<LINE_V/2 for s in SERVICE))
        or (SERVICE[0]<v<SERVICE[1] and abs(u-.5)<LINE_U/2)
    )

def grid(court):
    us=sorted({0,1,LINE_U,1-LINE_U,*[s+d for s in (*SINGLE,.5) for d in (-LINE_U/2,0,LINE_U/2)]})
    vs=sorted({0,1,LINE_V,1-LINE_V,*[s+d for s in SERVICE for d in (-LINE_V/2,LINE_V/2)]})
    u_count=len(us)
    xy=[point(court,u,v) for v in vs for u in us]
    faces=[]
    for j,(v0,v1) in enumerate(zip(vs,vs[1:])):
        for i,(u0,u1) in enumerate(zip(us,us[1:])):
            k=j*u_count+i
            faces.append(((k,k+u_count,k+u_count+1,k+1),2 if painted((u0+u1)/2,(v0+v1)/2) else 1))
    return xy,faces

def mesh_parts(outline):
    xy=[]; edges=[]; shapes=[]
    for ring in (outline,*COURTS):
        ring=list(ring)
        if area(ring)<0:
            ring.reverse()
        start=len(xy)
        xy.extend(map(Vector,ring))
        ids=list(range(start,start+len(ring)))
        shapes.append(ids)
        edges.extend(zip(ids,ids[1:]+ids[:1]))
    points,_,triangles,_,_,membership=delaunay_2d_cdt(xy,edges,shapes,1,1e-6)
    verts=[tuple(p) for p in points]
    faces=[(f,0) for f,m in zip(triangles,membership) if set(m)=={0}]
    for court in COURTS:
        grid_points,grid_faces=grid(court)
        offset=len(verts)
        verts+=grid_points
        faces.extend((tuple(i+offset for i in f),region) for f,region in grid_faces)
    return verts,faces

def apply_east_tennis(scene):
    existing=scene.objects.get(LABEL)
    if existing:
        return existing
    base,old=scene.objects[BASE],scene.objects[LEGACY]
    verts,faces=mesh_parts(source_perimeter(base))
    mesh=bpy.data.meshes.new(LABEL)
    mesh.from_pydata([(*p,Z) for p in verts],[],[f for f,_ in faces])
    for name,color in zip(SURFACE,COLORS):
        mesh.materials.append(material(name,color))
    for polygon,(_,region) in zip(mesh.polygons,faces):
        polygon.material_index=region
    mesh.update()
    obj=bpy.data.objects.new(LABEL,mesh)
    base.users_collection[0].objects.link(obj)
    obj["实景核对"]="Esri World Imagery Wayback 41468、34007、49999、12718；学校田径运动场介绍。"
    obj["复原范围"]="原网球场外边界内的三块蓝色球场与场线；无网柱、围栏或外围改造。"
    for o in (base,old):
        o.hide_render=o.hide_viewport=True
    check_east_tennis(scene)
    return obj

def check_east_tennis(scene):
    a,b,o=(scene.objects[n] for n in (BASE,LEGACY,LABEL))
    assert a.hide_render and a.hide_viewport and b.hide_render and b.hide_viewport
    assert not o.hide_render and not o.hide_viewport
    mesh=o.data
    assert tuple(m.name for m in mesh.materials)==SURFACE
    assert all(abs(v.co.z-Z)<1e-6 for v in mesh.vertices)
    areas=[sum(f.area for f in mesh.polygons if f.material_index==m) for m in range(3)]
    assert all(a>0 for a in areas),(areas,len(mesh.polygons),len(mesh.vertices),[tuple(c) for c in source_perimeter(a)])
    assert abs(sum(areas)-area(source_perimeter(a)))<.02,areas
    assert abs(sum(areas[1:])-sum(abs(area(list(court))) for court in COURTS))<.02
    bvh=BVHTree.FromPolygons([v.co for v in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons])
    count=0
    def probe(xy,expected):
        nonlocal count
        loc,_,idx,_=bvh.ray_cast(Vector((*xy,1)),Vector((0,0,-1)))
        assert loc is not None and mesh.polygons[idx].material_index==expected,(xy,expected,idx)
        count+=1
    for court in COURTS:
        for u in (.003,.075,.126,.23,.38,.5,.62,.77,.874,.925,.997):
            for v in (.0015,.09,.225,.34,.49,.63,.775,.9,.9985):
                probe(point(court,u,v),2 if painted(u,v) else 1)
    for a,b in zip(COURTS,COURTS[1:]):
        for v in (.13,.39,.61,.84):
            p,q=point(a,1,v),point(b,0,v)
            probe(tuple((x+y)/2 for x,y in zip(p,q)),0)
    return {"courts":len(COURTS),"ray_probes":count,"area_m2":[round(a,3) for a in areas]}
