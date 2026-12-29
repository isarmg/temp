"""B008 northwest recess: photographed raised lawn edge and adjoining grey brick apron.
The original tree locations, door, road and terminal wall are not changed.
"""
import math
import bpy
from mathutils import Vector
COL="B008 · 教3北院西侧草岛与灰砖"
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820735/imgs/mobile_r.jpg"
RING=((454.3,169.0),(464.2,169.2),(465.6,173.9),(459.6,177.5),(454.8,175.3))
# Only foreground photographed apron returns; do not extend across the old access lane.
APRONS=(((465.6,173.9),(466.70,174.90),(459.65,179.0),(459.6,177.5)),
         ((459.6,177.5),(459.65,179.0),(454.10,176.60),(454.8,175.3)),
         ((454.8,175.3),(454.10,176.60),(452.9,169.0),(454.3,169.0)))
GROUND=-.02
LAWN=.104
PAVE=.016
KERB=.130
FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def inside(x,y,ring):
    result=False
    for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:result=not result
    return result

def signed_area(p):
    return sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))*.5

def controls(data):
    root,=[o for o in data["buildings"] if o["archive_code"]=="B008"]
    assert root["key"]=="w171762555" and root["campus"]
    rings=[a["polygon"][0] for k in ("buildings","road_surfaces") for a in data[k]]
    n=0
    for i in range(57):
        for j in range(41):
            x=452.9+i*.25;y=169+j*.25
            if not (inside(x,y,RING) or any(inside(x,y,p) for p in APRONS)):continue
            assert inside(x,y,data["campus"][0]) and not any(inside(x,y,r) for r in rings),(x,y)
            assert y<179.50
            n+=1
    assert n>500
    return n

def mat(name,color,rough):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough
    return m

def apply_teach3_north_lawn(scene,parent,data):
    assert controls(data)>0 and not bpy.data.collections.get(COL)
    root,=[o for o in scene.objects if o.get("档案编号")=="B008"];assert root.get("地图ID")=="w171762555"
    c=bpy.data.collections.new(COL);parent.children.link(c)
    c["取景"]=SOURCE+"；016站左右面及2026教2教3夹道定位已有记录"
    c["限界"]="016/r可见草岛折角、浅灰低缘与灰砖两向连续铺地；位置与尺寸估配，不建未证草岛外缘、树位和电气物。原建筑入口、夹道端墙、道路保持。"
    grass=mat("教3北院 · 低草绿面",(.145,.265,.067),.92)
    t=grass.node_tree;p=t.nodes.get("Principled BSDF")
    coord=t.nodes.new("ShaderNodeTexCoord");noise=t.nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=13
    color=t.nodes.new("ShaderNodeValToRGB");color.color_ramp.elements[0].color=(.085,.155,.041,1)
    color.color_ramp.elements[1].color=(.23,.36,.095,1)
    t.links.new(coord.outputs["Object"],noise.inputs["Vector"]);t.links.new(noise.outputs["Fac"],color.inputs[0]);t.links.new(color.outputs[0],p.inputs["Base Color"])
    curb=mat("教3北院 · 浅灰石缘",(.43,.44,.41),.82)
    brick=mat("教3北院 · 灰砖错缝铺面",(.31,.33,.33),.85)
    t=brick.node_tree; p=t.nodes.get("Principled BSDF")
    tc=t.nodes.new("ShaderNodeTexCoord");sep=t.nodes.new("ShaderNodeSeparateXYZ");comb=t.nodes.new("ShaderNodeCombineXYZ")
    tex=t.nodes.new("ShaderNodeTexBrick");tex.offset=.5;tex.inputs["Scale"].default_value=1;tex.inputs["Brick Width"].default_value=.25
    tex.inputs["Row Height"].default_value=.126;tex.inputs["Mortar Size"].default_value=.004;tex.inputs["Mortar Smooth"].default_value=.001
    tex.inputs["Color1"].default_value=(.32,.34,.33,1);tex.inputs["Color2"].default_value=(.24,.27,.28,1)
    tex.inputs["Mortar"].default_value=(.18,.195,.19,1)
    t.links.new(tc.outputs["Object"],sep.inputs[0]);t.links.new(sep.outputs["X"],comb.inputs["X"]);t.links.new(sep.outputs["Y"],comb.inputs["Y"])
    t.links.new(comb.outputs[0],tex.inputs["Vector"]);t.links.new(tex.outputs[0],p.inputs["Base Color"])
    def mesh(name,v,f,material,bevel=0):
        o=bpy.data.objects.new("教3北院 · "+name,bpy.data.meshes.new(name));c.objects.link(o)
        o.data.from_pydata(v,[],f);o.data.update();o.data.materials.append(material)
        if bevel:
            mod=o.modifiers.new("实体边缘细倒角","BEVEL");mod.width=bevel;mod.segments=2
        return o
    def slab(name,ring,top,material):
        if signed_area(ring)<0:ring=ring[::-1]
        n=len(ring);v=[(x,y,z) for z in (GROUND-.012,top) for x,y in ring]
        faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return mesh(name,v,faces,material,.003)
    slab("有厚度的五边草岛",RING,LAWN,grass)
    for j,p in enumerate(APRONS,1):slab(f"灰色错缝砖接地带 {j}",p,PAVE,brick)
    # Approximate straight foreground granite curb in separately editable stones.
    nstones=0
    for a,b in zip(RING[2:5],RING[3:]+RING[:1]):
        a,b=Vector(a),Vector(b);v=b-a;L=v.length;t=v.normalized();n=Vector((t.y,-t.x))
        count=max(1,round(L/.66))
        for i in range(count):
            x=a+v*((i+.5)/count);h=L/count*.5-.006;w=.082
            ring=tuple(tuple(x+t*dx+n*dy) for dx,dy in ((-h,-w),(h,-w),(h,w),(-h,w)))
            slab("独立分段浅石缘",ring,KERB,curb);nstones+=1
    c["石缘块数"]=nstones
    return c

def check_teach3_north_lawn(scene,data):
    c=bpy.data.collections.get(COL);assert c and controls(data)>500
    grass,=[o for o in c.objects if "五边草岛" in o.name]
    assert len([o for o in c.objects if "灰色错缝砖接地带" in o.name])==3
    stones=[o for o in c.objects if "独立分段浅石缘" in o.name];assert len(stones)==c["石缘块数"]
    assert all(o.type=="MESH" and o.data.polygons for o in c.objects)
    bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
    # Use probes well inside the preserved lawn/apron, not near ring joins.
    rays=0
    for x,y,z,prefix in ((458,172,LAWN,"教3北院 · 有厚度"),(462,173,LAWN,"教3北院 · 有厚度"),
                         (463.4,176.0,PAVE,"教3北院 · 灰色"),(457.3,177.15,PAVE,"教3北院 · 灰色"),
                         (453.68,172.8,PAVE,"教3北院 · 灰色")):
        # Use geometry-local BVH readback to avoid counting existing mature tree canopy.
        from mathutils.bvhtree import BVHTree
        for o in c.objects:
            verts=[o.matrix_world@v.co for v in o.data.vertices]
            tree=BVHTree.FromPolygons(verts,[tuple(f.vertices) for f in o.data.polygons])
            p=tree.ray_cast(Vector((x,y,1)),Vector((0,0,-1)),2)[0]
            if p is not None and o.name.startswith(prefix):
                assert abs(p.z-z)<.004; rays+=1;break
        else:raise AssertionError((x,y,prefix))
    return {"editable_meshes":len(c.objects),"kerb_stones":len(stones),"ground_aprons":3,"ground_probes":rays,"clear_site_samples":controls(data)}
