"""B021 northern lawn, located between the recorded north door and NE corner."""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

COL = "学17楼北侧 · 草带与石缘"
LAWN = "学17北院 · 连续低草"
CURB = "学17北院 · 圆弧低灰石缘"
X0,X1=63.30,94.05
Y0,Y1=318.34,320.52
R=.46
W=.115
BOTTOM=-.026
Z_GRASS=.087
Z_CURB=.15
SOURCE="校方学院路全景090/63820809/f和091/63820810/l反向互证；楼侧北门台阶和东北墙定位"


def outline(inset=0):
    """Round the two near-road returns and all four corners at model scale."""
    x0,x1=X0+inset,X1-inset
    y0,y1=Y0+inset,Y1-inset
    r=R-inset
    pts=[]
    for cx,cy,a0 in ((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):
        for j in range(9):
            a=math.radians(a0+90*j/8)
            x=cx+r*math.cos(a);y=cy+r*math.sin(a)
            # Follow the longitudinal mild rise of the model's south apron edge.
            y+=.006*max(0.,min(26.6,x-62.9))
            pts.append((x,y))
    return pts


def mat(name,c,grass=False):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get("Principled BSDF")
    p.inputs["Roughness"].default_value=.93
    geo=n.new("ShaderNodeNewGeometry")
    noise=n.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=26 if grass else 13
    noise.inputs["Detail"].default_value=2.0
    l.new(geo.outputs["Position"],noise.inputs["Vector"])
    ramp=n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(*tuple(v*.58 for v in c),1)
    ramp.color_ramp.elements[1].color=(*tuple(min(1,v*1.45) for v in c),1)
    l.new(noise.outputs["Fac"],ramp.inputs["Fac"]);l.new(ramp.outputs["Color"],p.inputs["Base Color"])
    bump=n.new("ShaderNodeBump");bump.inputs["Distance"].default_value=.015 if grass else .004
    bump.inputs["Strength"].default_value=.28
    l.new(noise.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m


def obj(col,name,v,f,m):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(m)
    o["实景依据"]=SOURCE
    o["尺寸说明"]="按既有铺面边界、墙脚和照片比例估配，非现场测绘。"
    return o


def build(scene,data=None):
    assert not scene.objects.get(LAWN) and not scene.objects.get(CURB)
    assert scene.objects.get("学17楼北侧 · 连续灰石砖")
    col=bpy.data.collections.new(COL);scene.collection.children.link(col)
    col["依据"]=SOURCE
    col["范围"]="仅重建两向可辨的楼侧低草带及石缘，未添加车辆、锥桶、快递柜、其它草坪。"
    outer,inner=outline(),outline(W);n=len(outer)
    # Closed grass prism inside its stone border.
    vv=[(x,y,z) for z in (BOTTOM,Z_GRASS) for x,y in inner]
    ff=[]
    p=[Vector((x,y,Z_GRASS)) for x,y in inner]
    for t in tessellate_polygon([p]):
        ix=tuple(q if isinstance(q,int) else p.index(q) for q in t)
        ff.extend((tuple(j+n for j in ix),tuple(reversed(ix))))
    ff.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    obj(col,LAWN,vv,ff,mat("学17北院 · 青绿草地",(.11,.27,.055),True))
    # Closed stone annulus: contiguous inner and outer ring sides.
    vv=[(x,y,z) for z in (BOTTOM,Z_CURB) for pts in (outer,inner) for x,y in pts]
    ff=[]
    for i in range(n):
        j=(i+1)%n
        ff.extend(((i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),
                   (i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)))
    obj(col,CURB,vv,ff,mat("学17北院 · 浅灰缘石",(.49,.48,.44)))
    bpy.context.view_layer.update()
    return check(scene,data)


def check(scene,data=None):
    for name in (LAWN,CURB):
        o=scene.objects[name]
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
    # sample grass top and adjacent clear paved route (not between the old stair and its door)
    dg=bpy.context.evaluated_depsgraph_get()
    for x in (65,74,82,89,92):
        hit,loc,_,_,o,_=scene.ray_cast(dg,Vector((x,319.25,.35)),Vector((0,0,-1)),distance=.5)
        assert hit and o.name==LAWN and abs(loc.z-Z_GRASS)<.001,(x,o.name if o else None)
        hit,loc,_,_,o,_=scene.ray_cast(dg,Vector((x,322.3,.35)),Vector((0,0,-1)),distance=.5)
        assert hit and o.name=="学17楼北侧 · 连续灰石砖",(x,o.name if o else None)
    return {"new_meshes":2,"closed_solids":2,"grass_and_free_apron_probes":10,"approximate_length_m":X1-X0,"estimated_width_m":Y1-Y0}
