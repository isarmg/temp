"""B015 southwest: the photographed short raised lawn and L-return wooden fence."""
import bpy,bmesh,math
from mathutils import Vector
COL="学10西南角 · 矮栏草床"
NAMES=("学10西南 · 连续草床","学10西南 · L形低石缘","学10西南 · 透空木栏竖条","学10西南 · 木栏横档")
SRC="校方108/6664810 l近角清楚；111/6664807 b仅区域绿带辅助；轴位尺寸估配非测绘"
A=Vector((-93.388,129.149))
B=Vector((-58.102,130.153))
U=(B-A).normalized();V=Vector((U.y,-U.x))
# Both bands remain in front of the building, south of its west entrance.
XWEST=-1.70; YRETURN=-4.0; XEND=14.0; OUTSIDE=2.45
INNER=.20
TURF=((-1.70,-4.0),(-.20,-4.0),(-.20,.20),(14.0,.20),(14.0,2.45),(-1.70,2.45))
CURB=((-1.70,-4.),(-1.55,-4.),(-1.55,2.30),(14.,2.30),(14.,2.45),(-1.70,2.45))
def p(x,y,z):
    q=A+U*x+V*y;return (q.x,q.y,z)
def material(name,rgb,wood=False,grass=False):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    t=m.node_tree;n=t.nodes;l=t.links;pr=n.get("Principled BSDF")
    pr.inputs["Base Color"].default_value=(*rgb,1);pr.inputs["Roughness"].default_value=.88
    if grass or wood:
        geo=n.new("ShaderNodeNewGeometry")
        noise=n.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=18 if grass else 32
        noise.inputs["Detail"].default_value=2.5
        ramp=n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color=(*(a*.62 for a in rgb),1)
        ramp.color_ramp.elements[1].color=(*(min(a*1.35,1) for a in rgb),1)
        l.new(geo.outputs["Position"],noise.inputs["Vector"]);l.new(noise.outputs["Fac"],ramp.inputs[0]);l.new(ramp.outputs[0],pr.inputs["Base Color"])
    return m
def prism(parts,poly,z0,z1):
    v,f=parts;k=len(v);n=len(poly)
    v.extend(p(x,y,z) for z in (z0,z1) for x,y in poly)
    f.append(tuple(k+i for i in reversed(range(n))));f.append(tuple(k+i+n for i in range(n)))
    f.extend((k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n) for i in range(n))
def box(parts,x0,x1,y0,y1,z0,z1):prism(parts,((x0,y0),(x1,y0),(x1,y1),(x0,y1)),z0,z1)
def picket(parts,s,t,side):
    # Closed pentagonal face with a shallow peaked top, not a continuous wall.
    # Side is direction of the fence, and (s,t) is its centre in the local frame.
    prof=((-0.032,.138),(.032,.138),(.032,.400),(0.,.445),(-.032,.400))
    v,f=parts;k=len(v)
    for d in (-.027,.027):
        for a,z in prof:
            x,y=(s+a,t+d) if side=="east" else (t+d,s+a)
            v.append(p(x,y,z))
    f.extend((tuple(k+i for i in reversed(range(5))),tuple(k+i+5 for i in range(5))))
    f.extend((k+i,k+(i+1)%5,k+(i+1)%5+5,k+i+5) for i in range(5))
def emit(c,name,parts,m):
    v,f=parts;me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);o["依据"]=SRC
    return o
def apply(scene):
    root,=[o for o in scene.objects if (o.get("档案编号"),o.get("地图ID"))==("B015","w244249226")]
    v=[root.matrix_world@q.co for q in root.data.vertices]
    for a in (A,B):
        assert min(math.hypot(q.x-a.x,q.y-a.y) for q in v)<.065,("B015 south edge",a)
    if scene.collection.children.get(COL):raise ValueError("Duplicate southwest B015 lawn")
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SRC
    c["范围"]="仅西南角可见短床：沿南墙向东14m、沿西短面由角北返4m；不封西门、不外推其余墙面绿化"
    c["正式范围核对"]="scope x >= -105.427784 - .039920623*y；本块最西约x=-95.2m，完整保留"
    grass=material("学10南 · 矮草",( .23,.35,.115),grass=True)
    stone=material("学10南 · 暖灰石",( .52,.51,.47))
    wood=material("学10南 · 深棕栅木",( .24,.21,.13),wood=True)
    turf=([],[]);prism(turf,TURF,-.025,.119)
    edges=([],[]);prism(edges,CURB,-.025,.140)
    # Wood posts are positioned only on the exterior two visible runs.
    rails=([],[]);posts=([],[])
    t=-1.625;q=2.375
    for z in (.220,.355):
        box(rails,-1.652,-1.598,YRETURN,q,z-.019,z+.019)
        box(rails,t,XEND,q-.027,q+.027,z-.019,z+.019)
    def steps(a,b):
        n=max(1,round((b-a)/.165))
        return [a+(b-a)*j/n for j in range(n+1)]
    west=steps(YRETURN+.075,q-.10)
    south=steps(t+.10,XEND-.075)
    for y in west:picket(posts,y,t,"north")
    for x in south:picket(posts,x,q,"east")
    for n,parts,m in zip(NAMES,(turf,edges,posts,rails),(grass,stone,wood,wood)):emit(c,n,parts,m)
    c["实形竖条数"]=len(west)+len(south)
    return c
def check(scene):
    c=scene.collection.children.get(COL);assert c and {o.name for o in c.objects}==set(NAMES)
    for o in c.objects:
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        assert all(q.co.x>=-105.427784-.039920623*q.co.y+.1 for q in o.data.vertices)
    return {"editable_meshes":4,"actual_open_pickets":c["实形竖条数"],"visible_south_extent_m":XEND,"short_west_return_m":abs(YRETURN)}
