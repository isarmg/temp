"""Close the clipping void under B013 without extending the west campus."""
import bpy
from mathutils import Vector
from build_blender import collection,prism

COL="B013 · 北院与西墙脚局部承托"
PAD="B013 · 中性连续局部地面 · 北院与西墙脚"
FOOT="B013 · 原八点屋壳下暗灰接地带"
GROUND=-.0205
BASE=.045

def material(name,color):
    a=bpy.data.materials.new(name)
    a.diffuse_color=(*color,1)
    a.use_nodes=True
    b=a.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Roughness'].default_value=.87
    return a

def extent(ring,scope):
    p=[Vector(v) for v in ring]
    east=(p[2]-p[1]).normalized()
    north=Vector((-east.y,east.x))
    # Only follow the west perimeter and fill the narrow north-facing recess.
    sw=p[1]-.66*east+.16*north
    nw=p[0]-.66*east+.69*north
    se=p[2]+.16*north
    ne=p[3]+.69*north
    # Join the existing campus surface at the clipped eastern edge, not a new route.
    cut=lambda y:scope["boundary_x_at_y_zero_m"]+y*scope["x_per_y_slope"]
    se.x=cut(se.y)+.055
    ne.x=cut(ne.y)+.055
    return [tuple(x) for x in (nw,sw,se,ne)]

def apply_dorm18_support(scene,parent,scoped,full):
    assert not bpy.data.collections.get(COL)
    source,=[x for x in full["buildings"] if x["key"]=="w244249223"]
    ring=source["polygon"][0]
    root,=[x for x in scene.objects if x.get("档案编号")=="B013" and x.get("地图ID")==source["key"]]
    assert len(ring)==8 and len(root.data.vertices)==16 and root.get("档案檐高 m")==55.70
    group=collection(COL,parent)
    group["范围"]="仅学18单栋原8点足迹下、北凹院与贴西北外缘。不恢复西区道路或地物。"
    group["现场证据"]="55.70m档案檐高不变；局部承托边界、材质及灰色均为补齐模型裁切的估设，不代表实际铺法。"
    outer=extent(ring,scoped["scope"])
    mat=material("B013 · 估设中灰连续地面",(.213,.214,.194))
    side=material("B013 · 承托板边深灰",(.101,.101,.086))
    foundation=material("B013 · 底脚暗灰贴地层",(.114,.121,.121))
    pad=prism(PAD,[outer],-.185,GROUND+.185,group,side,mat)
    # Exact footprint: preserve the U opening and original roof and transform.
    foot=prism(FOOT,[ring],-.037,BASE+.037,group,foundation,foundation)
    for o in (pad,foot):
        mw=o.matrix_world.copy()
        o.parent=root
        o.matrix_parent_inverse=root.matrix_world.inverted()
        o.matrix_world=mw
    bpy.context.view_layer.update()
    return group
