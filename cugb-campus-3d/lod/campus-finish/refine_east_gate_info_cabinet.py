"""East-gate south island freestanding map cabinet from official panorama 061/r.
Geometry is editable, non-photogrammetric and does not reconstruct text or map.
"""
import math
import bpy
from mathutils import Vector

NAME="东门南绿岛 · 深蓝顶盖信息栏（全景061）"
CENTER=(496.4,-13.4)
GROUND=.163
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820780/imgs/mobile_r.jpg"

def mat(name,color,metal=0.,rough=.5):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metal
    p.inputs["Roughness"].default_value=rough
    return m

def mesh(col,name,verts,faces,material,bevel=0):
    ob=bpy.data.objects.new(name,bpy.data.meshes.new(name));col.objects.link(ob)
    ob.data.from_pydata([(CENTER[0]+x,CENTER[1]+y,GROUND+z) for x,y,z in verts],[],faces)
    ob.data.update();ob.data.materials.append(material)
    if bevel:
        mod=ob.modifiers.new("实体细倒角","BEVEL");mod.width=bevel;mod.segments=3
    return ob

def box(col,name,center,size,material,bevel=.004):
    x,y,z=center;a,b,c=[v/2 for v in size]
    v=[(x+dx*a,y+dy*b,z+dz*c) for dz in (-1,1)
       for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return mesh(col,name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material,bevel)

def apply_east_gate_info_cabinet(scene,parent):
    assert scene.objects.get("校门内绿岛 · 2") is not None
    col=bpy.data.collections.new(NAME);parent.children.link(col)
    col["证据"]=SOURCE
    col["估配说明"]="按061/r可见深蓝色金属顶、窄框和浅色展板，位于南绿岛球状灌木后的两树之间；照片透视估配，柱脚与遮挡细节不声称实测。"
    col["内容范围"]="不抄地图、文字、标志或照片像素；仅做可替换的无字浅板。"
    dark=mat("东门信息栏 · 深蓝钢框",(.024,.045,.089),.32,.37)
    roof=mat("东门信息栏 · 蓝灰金属帽檐",(.058,.086,.157),.45,.32)
    backing=mat("东门信息栏 · 浅灰未印刷背板",(.62,.64,.60),0,.8)
    border=mat("东门信息栏 · 浅银展框",(.32,.36,.37),.45,.42)
    foot=mat("东门信息栏 · 灰基脚",(.21,.22,.21),0,.84)
    # Two separate grounded posts, with narrow mounting feet concealed by grass.
    for side,sign in (("西",-1),("东",1)):
        x=sign*.83
        box(col,"信息栏 · "+side+"灰基脚",(x,0,.055),(.22,.22,.11),foot)
        box(col,"信息栏 · "+side+"立柱",(x,0,1.04),(.105,.12,1.96),dark,.008)
    box(col,"信息栏 · 有厚度的封闭箱体",(0,0,1.32),(1.69,.106,1.29),dark,.011)
    box(col,"信息栏 · 银灰嵌框",(0,.06,1.32),(1.55,.024,1.15),border)
    box(col,"信息栏 · 无字可替换板面",(0,.08,1.32),(1.48,.016,1.08),backing,.001)
    # A dark shallow folded cap, broad in elevation and with projecting front lip.
    xs=(-1.02,1.02)
    profile=[(-.24,2.015),(-.19,2.10),(.07,2.10),(.24,2.035),(.24,2.008),(.07,2.071),(-.175,2.071),(-.24,1.987)]
    pts=[(x,y,z) for x in xs for y,z in profile];n=len(profile)
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    faces += [(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    mesh(col,"信息栏 · 折面薄板顶盖",pts,faces,roof,.009)
    return col

def check_east_gate_info_cabinet(scene):
    col=bpy.data.collections.get(NAME);assert col and len(col.objects)==8
    objs=list(col.objects);assert all(o.type=="MESH" for o in objs)
    bpy.context.view_layer.update()
    def ext(o,axis,func):
        return func((o.matrix_world@Vector(v))[axis] for v in o.bound_box)
    lower=min(ext(o,2,min) for o in objs);upper=max(ext(o,2,max) for o in objs)
    assert abs(lower-GROUND)<.001 and 2.08<upper-GROUND<2.12
    assert len([o for o in objs if o.name.endswith("立柱")])==2
    assert len([o for o in objs if "无字可替换" in o.name])==1
    assert abs(max(ext(o,0,max) for o in objs)-min(ext(o,0,min) for o in objs)-2.04)<.001
    return {"freestanding_board":1,"editable_parts":len(objs),"estimated_width_m":2.04,"estimated_height_m":round(upper-lower,2),"blank_replaceable_panel":1}
