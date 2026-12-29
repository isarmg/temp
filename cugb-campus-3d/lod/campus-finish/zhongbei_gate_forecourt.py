"""North gate outside: connect existing paths and add visible zebra."""
import bpy, bmesh
from mathutils import Vector

GROUP="中北门外 · 门前接路与人行横道"
APRON="中北门外 · 灰色连通铺面"
PAINT="中北门外 · 13段白色人行横道"
X0,X1=119.95,139.00
Y0,Y1=337.35,346.25
TOP=.0445       # Under existing asphalt, footway and cycleway (.047–.054 m).
PAINT_TOP=.057  # Thin visual marking, not a raised curb.
Y_MARK=(338.14,341.05)
CX=129.47476
PITCH=1.47
WIDTH=.70
CENTERS=[CX+(i-6)*PITCH for i in range(13)]
SOURCE="校方学院路全景089/63820808/f+l；独立2023年带坐标门楼正面原图（两尊石狮间的横道）"

def material(name,rgb,scale,strength):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get("Principled BSDF")
    p.inputs["Roughness"].default_value=.91
    g=n.new("ShaderNodeNewGeometry")
    noise=n.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=scale
    noise.inputs["Detail"].default_value=2.
    l.new(g.outputs["Position"],noise.inputs["Vector"])
    ramp=n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(*tuple(v*.78 for v in rgb),1)
    ramp.color_ramp.elements[1].color=(*tuple(min(1,v*1.12) for v in rgb),1)
    l.new(noise.outputs["Fac"],ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"],p.inputs["Base Color"])
    b=n.new("ShaderNodeBump")
    b.inputs["Strength"].default_value=strength;b.inputs["Distance"].default_value=.004
    l.new(noise.outputs["Fac"],b.inputs["Height"]);l.new(b.outputs["Normal"],p.inputs["Normal"])
    return m

def box(v,f,x0,x1,y0,y1,z0,z1):
    k=len(v)
    v.extend(((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
              (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)))
    f.extend(tuple(k+i for i in face) for face in
             ((3,2,1,0),(4,5,6,7),(0,1,5,4),
              (1,2,6,5),(2,3,7,6),(3,0,4,7)))

def mesh(col,name,v,f,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(mat)
    o["实景依据"]=SOURCE
    o["尺寸说明"]="基于原门楼和两尊石狮位置、照片相对几何估配；非实地测绘。"
    return o

def apply(scene):
    assert not scene.objects.get(APRON) and not scene.objects.get(PAINT)
    assert scene.objects.get("中北门 · 西石狮 · 台脚")
    assert scene.objects.get("中北门 · 东石狮 · 台脚")
    assert scene.objects.get("成府路.001") and scene.objects.get("unclassified · w1478721483")
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["依据"]=SOURCE
    c["范围"]="仅石狮之间门外人行横道及接往原车行/慢行面的一小段灰铺面。原门楼、车道、慢行道、出入口均不改。"
    v=[];f=[]
    box(v,f,X0,X1,Y0,Y1,-.11,TOP)
    o=mesh(c,APRON,v,f,material("中北门外 · 中灰细粒料面",(.24,.245,.237),27,.18))
    o["铺面说明"]="旧面现有标高更高，新增基层只弥补裸底板的局部空隙；不是全幅成府路重建。"
    v=[];f=[]
    for x in CENTERS:
        box(v,f,x-WIDTH/2,x+WIDTH/2,*Y_MARK,TOP-.001,PAINT_TOP)
    o=mesh(c,PAINT,v,f,material("中北门外 · 浅暖白线漆",(.76,.76,.71),34,.08))
    o["标线说明"]="两幅相邻视图及冬季正面中的重复节距与可见端点估配13段，各段独立可编辑；被车辆遮挡部分按间距连续。没有画位置未证的旁边过街线、车道箭头或信号设备。"
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    for name,n in ((APRON,1),(PAINT,13)):
        o=scene.objects[name]
        bm=bmesh.new();bm.from_mesh(o.data)
        assert len(bm.verts)==8*n and all(e.is_manifold for e in bm.edges)
        assert bm.calc_volume(signed=True)>0
        bm.free()
    dg=bpy.context.evaluated_depsgraph_get()
    for x in CENTERS:
        hit,loc,_,_,o,_=scene.ray_cast(dg,Vector((x,sum(Y_MARK)/2,.35)),Vector((0,0,-1)),distance=.5)
        assert hit and o.name==PAINT and abs(loc.z-PAINT_TOP)<.001,(x,o.name if o else None)
    for x in (121,125,129,133,137):
        for y in (337.8,343.8,345.4):
            hit,loc,_,_,o,_=scene.ray_cast(dg,Vector((x,y,.35)),Vector((0,0,-1)),distance=.5)
            assert hit and .039<loc.z<.09,(x,y,loc.z if hit else None)
    return {"new_meshes":2,"closed_solids":14,"zebra_stripes":13,"paint_probes":13,"connected_surface_probes":15}
