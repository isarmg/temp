"""Evidence-backed paired roof cover on B036 dining centre, NE roof.

Two dated, independently acquired aerial views. Existing root, walls, access and
indoor scenes unchanged. Relief is a conservative estimate, not a survey.
"""
import hashlib
import struct
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="B036 · 餐饮中心东北双片屋面"
NAME="B036 · 灰蓝双片屋面及连续中缝"
SOURCE="Esri Wayback 49999/12718, actual B036 roof crops. Nominal aerial fit, not surveyed elevation."
POLY=((-51.343,221.964),(-50.944,182.501),(-54.125,174.922),(-63.192,169.117),(-74.644,169.89),(-77.094,166.445),(-100.054,166.227),(-100.601,221.474))
A=Vector((*POLY[0],0))
Z=Vector((0,0,1))
U=(Vector((*POLY[-1],0))-A).normalized()
V=Z.cross(U)
# u points west, v south. The common aerial footprint is inset from the
# original wall edges. No claim of measured slope, equipment type or material.
U0,U1=2.1,15.6
V0,V1=6.5,27.5
UC=(U0+U1)/2
US=(U0,U0+.15,UC-.23,UC+.23,U1-.15,U1)
VS=(V0,V0+.18,V1-.18,V1)
RELIEF=(.18,.187,.46,.46,.187,.18)

def point(u,v,z):return A+U*u+V*v+Z*z

def old_shell(scene):
    r,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B036","w627109330")]
    verts=[r.matrix_world@v.co for v in r.data.vertices]
    for x,y in POLY:
        assert min((Vector((q.x,q.y))-Vector((x,y))).length for q in verts)<.08,(x,y)
    top=max(v.z for v in verts)
    assert abs(top-15.6)<.20,(r.name,top)
    bvh=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in r.data.polygons],all_triangles=False)
    sig=hashlib.sha256()
    for v in verts:sig.update(struct.pack("<3f",*v))
    for f in r.data.polygons:
        sig.update(struct.pack("<I",len(f.vertices)))
        sig.update(struct.pack("<"+"I"*len(f.vertices),*f.vertices))
    return r,top,bvh,sig.hexdigest()

def expected(u):
    for i in range(len(US)-1):
        if US[i]<=u<=US[i+1]:
            f=(u-US[i])/(US[i+1]-US[i])
            return RELIEF[i]*(1-f)+RELIEF[i+1]*f
    raise ValueError(u)

def inner_probes():
    # Include both panels and the narrow middle/edge strips, never land on
    # triangulation boundaries by using strictly interior subinterval points.
    return [(a+(b-a)*t,V0+(V1-V0)*s/16)
            for a,b in zip(US,US[1:]) for t in (.2,.5,.8) for s in range(1,16)]

def outer_probes():
    for v in range(7,28,2):
        yield U0-.2,v
        yield U1+.2,v
    for i in range(1,13):
        u=U0+(U1-U0)*i/13
        yield u,V0-.2
        yield u,V1+.2

def sample_scene(scene,u,v,top):
    d=bpy.context.evaluated_depsgraph_get()
    hit,p,n,i,o,m=scene.ray_cast(d,point(u,v,top+3),-Z,distance=5)
    assert hit,(u,v,"no old roof under panel")
    return o.name,round(p.z,5)

def material(name,rgb,roughness=.64):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=roughness
    p.inputs['Metallic'].default_value=.15
    return m

def apply(scene):
    assert COL not in bpy.data.collections
    root,top,base,sig=old_shell(scene)
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    # Actual old root must underlie every patch point. No clipping into old
    # rooftop hardware or extending onto the outside wall.
    for u,v in inner_probes():
        p,*_=base.ray_cast(point(u,v,top+3),-Z,5)
        assert p is not None and abs(p.z-top)<.01,(u,v,p)
        nm,z=sample_scene(scene,u,v,top)
        assert nm==root.name and abs(z-top)<.01,(u,v,nm,z)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SOURCE;c["旧壳SHA256"]=sig;c["原屋顶标高 m"]=top
    c["估配范围 m"]=[U0,U1,V0,V1]
    c["高度说明"]="低矮连续覆面；0.18m薄边及0.46m中部名义高差仅为可编辑估配；照片不证明准确高程、屋面用途与材料。"
    c["旧周界"]=str([sample_scene(scene,u,v,top)for u,v in outer_probes()])
    nu=len(US);nv=len(VS)
    verts=[point(u,v,top+RELIEF[i]) for j,v in enumerate(VS) for i,u in enumerate(US)]
    idx=lambda i,j:j*nu+i
    perimeter=[idx(i,0)for i in range(nu)]+[idx(nu-1,j)for j in range(1,nv)]+[idx(i,nv-1)for i in range(nu-2,-1,-1)]+[idx(0,j)for j in range(nv-2,0,-1)]
    k=len(verts);verts+=[Vector((verts[a].x,verts[a].y,top-.025))for a in perimeter]
    faces=[];tags=[]
    for j in range(nv-1):
        for i in range(nu-1):
            faces.append((idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)))
            tags.append(2 if i in (0,2,4) or j in (0,nv-2) else (0 if i==1 else 1))
    for i,a in enumerate(perimeter):
        j=(i+1)%len(perimeter);b=perimeter[j]
        faces.append((a,b,k+j,k+i));tags.append(2)
    faces.append(tuple(range(k,k+len(perimeter))));tags.append(2)
    me=bpy.data.meshes.new(NAME);me.from_pydata(verts,[],faces);me.update()
    me.materials.append(material("B036 屋面偏浅灰蓝",(.39,.46,.49)))
    me.materials.append(material("B036 屋面偏中灰蓝",(.34,.40,.43)))
    me.materials.append(material("B036 屋面中缝及外缘深灰",(.22,.26,.27),.72))
    for p,t in zip(me.polygons,tags):p.material_index=t
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(NAME,me);c.objects.link(o);o["档案关联"]="B036/w627109330";o["依据"]=SOURCE
    bpy.context.view_layer.update();return c

def check(scene):
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    root,top,base,sig=old_shell(scene)
    c=bpy.data.collections[COL];assert c["旧壳SHA256"]==sig
    assert len(c.objects)==1
    o,=c.objects;assert o.type=="MESH" and o.name==NAME and not o.modifiers
    bm=bmesh.new();bm.from_mesh(o.data)
    try:
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        seen=set();stack=[next(iter(bm.verts))]
        while stack:
            v=stack.pop()
            if v not in seen:
                seen.add(v);stack.extend(e.other_vert(v)for e in v.link_edges)
        assert len(seen)==len(bm.verts)
    finally:bm.free()
    bvh=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
    n=0
    for u,v in inner_probes():
        p,*_=bvh.ray_cast(point(u,v,top+3),-Z,5)
        assert p is not None and abs(p.z-top-expected(u))<.001,(u,v,p,top+expected(u))
        name,z=sample_scene(scene,u,v,top)
        assert name==o.name and abs(z-top-expected(u))<.001,(u,v,name,z)
        n+=1
    outside=list(outer_probes())
    for u,v in outside:
        p,*_=bvh.ray_cast(point(u,v,top+3),-Z,5)
        assert p is None,(u,v,p)
    assert str([sample_scene(scene,u,v,top)for u,v in outside])==c["旧周界"]
    assert len(set(p.material_index for p in o.data.polygons))==3
    assert all(not any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes) for m in o.data.materials)
    return {"new_meshes":1,"roof_panels":2,"top_probes":n,"outside_probes":len(outside),"model_footprint_m2":(U1-U0)*(V1-V0),"base_roof_m":top,"nominal_cover_max_m":top+.46}
