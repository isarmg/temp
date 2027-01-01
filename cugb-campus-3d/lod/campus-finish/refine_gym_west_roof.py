"""Two independently dated imagery views of B005's west roof cover.
The existing volume and every earlier facade component are intentionally unchanged.
Coordinates and the low rise are visual fitting estimates, not a survey.
"""
import bpy, math, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL = "B005 · 体育馆西屋面长形覆面"
NAME = "B005 · 西屋面灰边长形覆面"
ROOF = "B005 · 银灰卷檐与屋面"
NW = Vector((-108.618,100.446))
NE = Vector((17.765,104.817))
SW = Vector((-106.597,42.480))
U = (NE-NW).normalized()
V = (SW-NW).normalized()
U0,U1,V0,V1 = 16.0,50.0,13.0,20.2
BORDER = .30
STEP = .5

def xy(u,v):
    return NW+U*u+V*v

def roof_bvh(scene):
    o=scene.objects.get(ROOF)
    assert o and o.type=='MESH' and not o.hide_render, "original visible gym roof missing"
    vertices=[o.matrix_world@p.co for p in o.data.vertices]
    polys=[tuple(p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vertices,polys,all_triangles=False)

def surface(bvh,u,v):
    q=xy(u,v)
    hit,*_=bvh.ray_cast(Vector((q.x,q.y,30)),Vector((0,0,-1)),30)
    assert hit is not None, ("roof support absent",u,v)
    assert 10.0 < hit.z < 15.2, ("unexpected support height",hit.z)
    return hit.z

def stations():
    n=math.ceil((U1-U0)/STEP)
    return [U0+(U1-U0)*i/n for i in range(n+1)]

def top_height(bvh):
    return max(surface(bvh,u,v) for u in stations() for v in (V0,V1))+0.30

def material(name,color):
    mat=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1); mat.roughness=.64
    return mat

def add_mesh(scene,bvh):
    us=stations(); t=top_height(bvh)
    # closed outer base tailored to actual roof surface. Top is planar;
    # contour is divided at the cover border and segmented longitudinally.
    # lower ring, upper ring, inset ring, all cyclic.
    perimeter=[(u,V0) for u in us]+[(u,V1) for u in reversed(us)]
    # NW basis east/south is clockwise in world; bmesh corrects normals.
    inset=[(U0+BORDER+(u-U0)/(U1-U0)*(U1-U0-2*BORDER), V0+BORDER if v==V0 else V1-BORDER) for u,v in perimeter]
    n=len(perimeter); verts=[]
    for i,ring in enumerate((perimeter,perimeter,inset)):
        for u,v in ring:
            q=xy(u,v);z=surface(bvh,u,v)-.025 if i==0 else t
            verts.append((q.x,q.y,z))
    faces=[]; indices=[]
    def face(vertices,mat=0):faces.append(tuple(vertices));indices.append(mat)
    # lower face strip tessellation, side walls, frame strip, central fill
    for i in range(len(us)-1):
        j=n-1-i;face((i,j,j-1,i+1))
    for i in range(n):
        j=(i+1)%n;face((i,j,n+j,n+i));face((n+i,n+j,2*n+j,2*n+i))
    for i in range(len(us)-1):
        j=n-1-i;face((2*n+i,2*n+i+1,2*n+j-1,2*n+j),1)
    mesh=bpy.data.meshes.new(NAME);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(NAME,mesh)
    mesh.materials.append(material("B005 · 屋面覆面灰色边缘",(.24,.26,.25)))
    mesh.materials.append(material("B005 · 屋面覆面灰绿色",(.25,.36,.32)))
    for p,i in zip(mesh.polygons,indices):p.material_index=i
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh);bm.free();mesh.update()
    col=bpy.data.collections.new(COL); scene.collection.children.link(col);col.objects.link(obj)
    obj["依据"]="Esri Wayback 49999 (2025-04-23), 12718 (2026-01-11): western elongated blue-green roof cover; purpose/material unconfirmed."
    obj["尺寸"]="名义 34.0m x 7.2m; top 0.30m above maximum original roof in this footprint. Visual estimate, not surveyed."
    return obj

def apply(scene):
    if scene.objects.get(NAME):return
    assert bpy.data.collections.get(COL) is None
    add_mesh(scene,roof_bvh(scene))

def check(scene):
    bvh=roof_bvh(scene);o=scene.objects.get(NAME);assert o and o.type=='MESH'
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold for e in bm.edges)
    vol=bm.calc_volume(signed=True);assert vol>0;bm.free()
    t=top_height(bvh)
    assert abs(max((o.matrix_world@v.co).z for v in o.data.vertices)-t)<.003
    local=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
    d=bpy.context.evaluated_depsgraph_get()
    def ray(u,v):
        q=xy(u,v); return scene.ray_cast(d,Vector((q.x,q.y,30)),Vector((0,0,-1)),distance=30)
    checks=0;boundary=0
    for i in range(35):
        u=U0+.11+(U1-U0-.22)*i/34
        for j in range(9):
            v=V0+.11+(V1-V0-.22)*j/8
            q=xy(u,v);hit,loc,n,idx,obj,_=ray(u,v)
            assert hit and obj.name==NAME and abs(loc.z-t)<.005,(u,v,loc,obj.name if obj else None)
            mi=o.data.polygons[idx].material_index
            exp=int(U0+BORDER<u<U1-BORDER and V0+BORDER<v<V1-BORDER)
            assert mi==exp,(u,v,mi,exp)
            below,*_=local.ray_cast(Vector((q.x,q.y,5)),Vector((0,0,1)),25)
            assert below is not None
            assert abs(below.z-(surface(bvh,u,v)-.025))<.035,(u,v,below.z,surface(bvh,u,v))
            checks+=1
    for i in range(35):
        u=U0+(U1-U0)*i/34
        for v in (V0-.40,V1+.40):
            hit,loc,n,idx,obj,_=ray(u,v)
            assert hit and obj.name!=NAME and abs(loc.z-surface(bvh,u,v))<.16,(u,v,loc,obj.name if obj else None)
            boundary+=1
    print("B005 west rooftop cover",checks,"top/material/support probes,",boundary,"outside roofer probes; positive volume",round(vol,3),"height",round(t,3))
    return {"cover_probes":checks,"outside_probes":boundary,"volume_m3":round(vol,3),"top_z":round(t,3)}
