"""Seven photo-resolved openings at the south-west end of B011, not a full wall."""
import bpy
from mathutils import Vector
from build_east_gate import Batches
from refine_teaching_east import Edge

MARK="B011南墙西段实景"
SCOPE="B011 · 南墙西段可见窗组"
# West→east position and height are photointerpretation, not a survey.
X=(5.55,8.75,11.95,15.15)
Z=(28.65,25.44,22.23)
VISIBLE=((0,0),(0,1),(0,2),(0,3),(1,0),(1,1),(2,0))
# Only count units whose full adapter/shape can be separated from foliage.
UNITS=((0,0),(0,1),(1,0),(2,0))
W,H=2.56,1.88

def edge(layers):
    p=next(b for b in layers["buildings"] if b["archive_code"]=="B011")["polygon"][0]
    e=Edge(p[2],p[1],-1)
    assert e.ny<-.99 and e.l>35
    return e

def material(label,rgb,rough=.59,metal=0):
    m=bpy.data.materials.new("教13南墙 · "+label)
    m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*rgb,1);p["Roughness"].default_value=rough;p["Metallic"].default_value=metal
    return m

def apply_teach13_south(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert root["地图ID"]=="w244249221" and not root.get(MARK)
    e=edge(layers)
    g=bpy.data.collections.new(SCOPE);parent.children.link(g)
    g["全景主证"]="012/6664906 b：森园后方，西挑廊连接的南墙上段"
    g["独立方位旁证"]="002/6664916 b：西侧挑廊及楼顶高端轮廓，不为南窗添加证据"
    g["明确局限"]="树冠遮挡：只精修西邻南墙上三层可辨7组，不做其余窗口、圆板或南入口；尺寸为照片估设。"
    mats={k:material(*params) for k,params in {
        "frame":("乳灰铝框",(.76,.8,.802),.43,.33),
        "reveal":("浅灰石质窗边",(.617,.68,.709),.71),
        "panel":("阴影止口",(.165,.225,.244),.8),
        "glass":("参考雾蓝玻璃",(.181,.282,.313),.28,.07),
        "band":("浅蓝层间窄线",(.52,.616,.667),.70),
        "unit":("旧外机乳灰外壳",(.535,.593,.534),.77),
        "vent":("外机格栅深灰",(.193,.235,.203),.7)
    }.items()}
    b=Batches(g)
    def box(key,m,x,d,z,w,dep,h):e.box(b,key,mats[m],x,d,z,w,dep,h)
    for row,col in VISIBLE:
        x,z=X[col],Z[row]
        k=f"南墙 {row+1}-{col+1}"
        box(k+" · 窗洞止口","panel",x,.016,z,W+.124,.069,H+.106)
        box(k+" · 蓝灰玻璃","glass",x,.053,z,W-.08,.03,H-.09)
        for dx in (-W/2,W/2):
            box(k+" · 石边","reveal",x+dx,.09,z,.093,.165,H+.147)
        for dz in (-H/2,H/2):
            box(k+" · 石边","reveal",x,.09,z+dz,W,.165,.09)
            box(k+" · 铝横框","frame",x,.171,z+dz*.947,W,.079,.055)
        box(k+" · 铝横框","frame",x,.146,z+.46,W-.084,.063,.050)
        for dx in (-W/2+.054,-.69,0,.69,W/2-.054):
            box(k+" · 铝竖梃","frame",x+dx,.151,z,.045,.068,H-.101)
        box(k+" · 细滴水窗台","reveal",x,.144,z-1.013,W+.16,.25,.087)
        if (row,col) in UNITS:
            a=x+(.33 if col==0 else .20)
            box(k+" · 空调外机","unit",a,.247,z-1.258,.65,.359,.394)
            for dx in (-.23,.23):
                box(k+" · 外机托座","reveal",a+dx,.167,z-1.46,.053,.27,.084)
            for j in range(6):
                box(k+" · 外机格栅","vent",a,.431,z-1.357+j*.037,.425,.018,.015)
    # Follow only the short wall runs not hidden by the tree canopy.
    for z,x1 in ((27.07,16.6),(23.86,10.05),(20.65,6.75)):
        box("南墙可辨 · 浅蓝层间细带","band",(.09+x1)/2,.024,z,x1-.09,.066,.092)
    bpy.context.view_layer.update()
    inv=root.matrix_world.inverted()
    objects=b.flush()
    for o in objects:
        world=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=world
        o[MARK]=True;o["立面归属"]="B011"
    root[MARK]="森园全景可辨的西邻南墙，七组上部窗；仅此局部。"
    return {"verified_window_groups":len(VISIBLE),"external_AC_units":len(UNITS),"editable_meshes":len(objects)}
