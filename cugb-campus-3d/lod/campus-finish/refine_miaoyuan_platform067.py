"""One located Miaoyuan rounded stone plate with two observed curved seat spans."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL="淼园 · 067圆形石板休憩平台"
PAVE="淼园067 · 连续石板平台"
SEATS="淼园067 · 两段弧形石座"
WOOD="淼园067 · 两段暖木座面"
PANO=(428.18407827,234.71183888)
A=math.radians(-16.31)
F=(math.sin(A),math.cos(A))
R=(math.cos(A),-math.sin(A))
CX=PANO[0]+.85*R[0]+.9*F[0]
CY=PANO[1]+.85*R[1]+.9*F[1]
RX,RY=5.65,5.90
Z=.085
# Segments only where wood cap is visible in the four cardinal faces.
ARCS=((-69,40),(111,161))

def xy(t,offset=0.):
    x=(RX-offset)*math.cos(t);y=(RY-offset)*math.sin(t)
    return CX+x*R[0]+y*F[0],CY+x*R[1]+y*F[1]

def ring():
    return [xy(math.tau*i/80) for i in range(80)]

def mat(name,color,stone=False):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links
    p=n.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1);p.inputs["Roughness"].default_value=.84
    if stone:
        g=n.new("ShaderNodeNewGeometry")
        brick=n.new("ShaderNodeTexBrick");brick.offset=.5;brick.offset_frequency=2
        for key,value in [('Color1',(*color,1)),('Color2',(*(c*.91 for c in color),1)),('Mortar',(.23,.225,.22,1)),('Scale',1.),('Brick Width',.76),('Row Height',.64),('Mortar Size',.004),('Mortar Smooth',.0025)]:
            brick.inputs[key].default_value=value
        l.new(g.outputs["Position"],brick.inputs["Vector"]);l.new(brick.outputs["Color"],p.inputs["Base Color"])
        bump=n.new("ShaderNodeBump");bump.invert=True;bump.inputs["Strength"].default_value=.18;bump.inputs["Distance"].default_value=.003
        l.new(brick.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m

def solid_batch(col,name,polys,z0,z1,material):
    vs=[];faces=[]
    for poly in polys:
        n=len(poly);k=len(vs)
        vs.extend((x,y,z) for z in (z0,z1) for x,y in poly)
        # n-gon tessellation in Blender; outlines have no holes/self-crossings.
        faces.extend([tuple(k+i for i in reversed(range(n))),tuple(k+i+n for i in range(n))])
        faces.extend((k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n) for i in range(n))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);col.objects.link(o);mesh.materials.append(material)
    return o

def ccw(p):
    a=sum(x*v-u*y for (x,y),(u,v) in zip(p,p[1:]+p[:1]))
    return p if a>0 else p[::-1]

def arcs(outer,inner):
    out=[]
    for a,b in ARCS:
        angles=[math.radians(a+(b-a)*i/32) for i in range(33)]
        out.append(ccw([xy(t,outer) for t in angles]+[xy(t,inner) for t in reversed(angles)]))
    return out

def apply_miaoyuan_platform067(scene,layers):
    assert not bpy.data.collections.get(COL)
    garden,=[g for g in layers["area_surfaces"] if g["key"]=="w437945145"]
    assert garden["kind"]=="park" and scene.objects.get("花园 · 原边界草皮")
    assert max(x for x,y in garden["polygon"][0])>CX+RX and min(y for x,y in garden["polygon"][0])<CY-RY
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["定位"]="校方067/6664851全景地图标记 + 既有七锚仿射；世界坐标属模型估配。"
    c["边界"]="四向可见的单座石坪及两段暖木石座；非测绘，不复制未定位水系或其余平台；原树及道路保留。"
    solid_batch(c,PAVE,[ccw(ring())],.010,Z,mat("淼园067 · 浅灰大石板",(.53,.52,.48),True))
    solid_batch(c,SEATS,arcs(.04,.48),Z,Z+.34,mat("淼园067 · 灰石弧形座基",(.36,.36,.343)))
    solid_batch(c,WOOD,arcs(.012,.506),Z+.34,Z+.385,mat("淼园067 · 暖棕弧木座面",(.43,.185,.080)))
    return c

def check_miaoyuan_platform067(scene,layers):
    c=bpy.data.collections[COL];assert len(c.objects)==3
    p=c.objects[PAVE]
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
    def bvh(o):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
    pb=bvh(p);seat=bvh(c.objects[WOOD]);inside=outside=0
    for frac in (0,.45,.86):
        for i in range(12):
            x,y=xy(i*math.tau/12,(1-frac)*RX) if frac else (CX,CY)
            q=pb.ray_cast(Vector((x,y,.6)),Vector((0,0,-1)),1)[0]
            assert q is not None and abs(q.z-Z)<1e-5
            inside+=1
    for i in range(12):
        x,y=xy(i*math.tau/12,-.25)
        assert pb.ray_cast(Vector((x,y,.6)),Vector((0,0,-1)),1)[0] is None
        outside+=1
    for a,b in ARCS:
        x,y=xy(math.radians((a+b)/2),.25)
        q=seat.ray_cast(Vector((x,y,.9)),Vector((0,0,-1)),1)[0];assert q and abs(q.z-(Z+.385))<1e-5
    # No unrelated original ground movement; source landscape has no exact tree survey.
    return {"editable_meshes":3,"approx_area_m2":round(math.pi*RX*RY,1),"platform_probes":inside,"outside":outside,"seat_spans":2}
