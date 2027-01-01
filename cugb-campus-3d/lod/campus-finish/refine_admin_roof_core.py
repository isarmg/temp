"""B018: stable low rectangular rooftop volume plus one pale cover.
Photographic fit to two dated satellite views; no claim of function or true height.
Original admin shell and all facade geometry are preserved.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SE=Vector((205.429,135.221))
NE=Vector((204.731,196.952))
SW=Vector((172.731,134.263))
N=(NE-SE).normalized()
W=(SW-SE).normalized()
COL="B018 · 综合办公楼屋面实见凸体"
ROOT="政楼 · 原界屋面"
BODY="综合办公楼屋面 · 东翼灰色矩形主体"
CAP="综合办公楼屋面 · 主体上浅色小盖"
A=(8.5,24.,6.3,14.4)
B=(16.0,17.0,7.6,8.6)
RISE=.72
LID=.28

def point(u,v,z):
    p=SE+N*u+W*v;return (p.x,p.y,z)

def mk_mat(name,rgb):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1);m.use_nodes=True
    q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*rgb,1);q.inputs['Roughness'].default_value=.76
    return m

def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)

def down(t,u,v):
    return t.ray_cast(Vector(point(u,v,32)),Vector((0,0,-1)),32)[0]

def roof_z(scene):
    o=scene.objects.get(ROOT);assert o and not o.hide_render
    t=bvh(o);r=[]
    for u in (A[0],(A[0]+A[1])/2,A[1]):
        for v in (A[2],(A[2]+A[3])/2,A[3]):
            p=down(t,u,v);assert p and abs(p.z-22.74)<.002
            r.append(p.z)
    return max(r)

def mesh(c,name,extent,z0,z1,side,top):
    u0,u1,v0,v1=extent
    vs=[point(u,v,z)for z in (z0,z1)for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
    fs=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
    m.materials.append(side);m.materials.append(top);m.polygons[1].material_index=1
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(name,m);c.objects.link(o)
    o['依据']='Esri Wayback 49999 2025-04-23 & 12718 2026-01-11, independent views; nominal fitted shape only.'
    return o

def apply(scene):
    assert not bpy.data.collections.get(COL)
    z=roof_z(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['实景说明']='只补两期可辨的低矮灰色矩形及浅色小盖；用途、材质及高度未测。保留原屋面全部轮廓和立面。'
    mesh(c,BODY,A,z,z+RISE,mk_mat('综合办公楼屋面 · 灰色侧边',(.27,.28,.27)),mk_mat('综合办公楼屋面 · 深灰顶部',(.34,.35,.34)))
    mesh(c,CAP,B,z+RISE,z+RISE+LID,mk_mat('综合办公楼屋面 · 浅灰小盖侧',(.56,.57,.54)),mk_mat('综合办公楼屋面 · 浅色小盖顶',(.69,.71,.67)))
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    c=bpy.data.collections[COL];assert len(c.objects)==2
    z=roof_z(scene);root=bvh(scene.objects[ROOT]);body=bvh(c.objects[BODY]);cap=bvh(c.objects[CAP])
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    # Dense true mesh probes; sparse live scene checks catch interference from
    # original models that would be absent in a mesh-only fixture.
    d=bpy.context.evaluated_depsgraph_get()
    count=0;live=0;out=0
    for i in range(17):
        u=A[0]+.08+(A[1]-A[0]-.16)*i/16
        for j in range(10):
            v=A[2]+.08+(A[3]-A[2]-.16)*j/9
            assert abs(down(root,u,v).z-z)<.002 and abs(down(body,u,v).z-(z+RISE))<.002
            count+=1
            if i in (1,5,9,13,15) and j in (1,5,8):
                ok,p,no,idx,obj,_=scene.ray_cast(d,Vector(point(u,v,32)),Vector((0,0,-1)),distance=32)
                expected=CAP if B[0]<u<B[1] and B[2]<v<B[3] else BODY
                assert ok and obj.name==expected,(u,v,obj.name if obj else None)
                live+=1
    for u in (B[0]+.05,(B[0]+B[1])/2,B[1]-.05):
        for v in (B[2]+.05,(B[2]+B[3])/2,B[3]-.05):
            assert abs(down(cap,u,v).z-z-RISE-LID)<.002
            assert abs(down(body,u,v).z-z-RISE)<.002
            ok,p,no,idx,obj,_=scene.ray_cast(d,Vector(point(u,v,32)),Vector((0,0,-1)),distance=32)
            assert ok and obj.name==CAP
            live+=1
    for i in range(7):
        u=A[0]+(A[1]-A[0])*i/6
        for v in (A[2]-.40,A[3]+.40):
            ok,p,no,idx,obj,_=scene.ray_cast(d,Vector(point(u,v,32)),Vector((0,0,-1)),distance=32)
            assert ok and obj.name==ROOT and abs(p.z-z)<.002,(u,v,obj.name if obj else None)
            out+=1
    r={"new_editable_meshes":2,"body_support_top_probes":count,"live_cover_probes":live,"outer_unchanged_roof_probes":out,"nominal_roof_height":round(z,3)}
    print("B018 rooftop",r,flush=True);return r
