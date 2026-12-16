"""B029: one photographed north wall rainwater drop; no inferred copies."""
import bpy
from refine_teach4_north import Meshes, frame, root_of, PANO

SCOPE = 'B029 · 教4楼 | 北院东侧落水管'
TAG = '教4北院东段落水 · '
U = 10.34  # Estimated from the eastern verified window and the visible brick pier.
W = .144
D = .405
Z_BOTTOM, Z_HEAD = .225, 14.10
PHOTO = PANO + '63820732/imgs/mobile_f.jpg'

def material(name, rgb, metal):
    m=bpy.data.materials.new(TAG+name)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=.58
    bs.inputs['Metallic'].default_value=metal
    return m

def apply_teach4_north_drain(scene,parent,layers):
    if bpy.data.collections.get(SCOPE):
        raise RuntimeError('B029 north drain already exists')
    north=frame(layers)[0]
    root=root_of(scene)
    col=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(col)
    col['证据']=PHOTO
    col['范围']='013 正视图中红砖墩上最完整的一列深色雨水管，连檐下集水斗和靠地排口。'
    col['精度']='位置沿已核实北窗及砖墩估配；其他管线和檐内接法不作推断。'
    m=material('深灰涂层',(.058,.073,.080),.32)
    lip=material('斗口折边',(.085,.101,.105),.30)
    end=material('排口暗面',(.013,.018,.022),.05)
    g=Meshes(north,col,root)
    def box(name,mat,x,y,d0,d1,z0,z1):
        g.box(TAG+name,mat,x,y,d0,d1,z0,z1)
    box('主立管',m,U-W/2,U+W/2,D,D+.115,Z_BOTTOM,Z_HEAD)
    box('上沿斗背',m,U-.21,U+.21,.230,.282,14.02,14.38)
    for a,b in ((U-.21,U-.178),(U+.178,U+.21)):
        box('集水斗侧壁',m,a,b,.282,.533,14.02,14.38)
    box('集水斗前板',m,U-.178,U+.178,.492,.533,14.02,14.38)
    box('斗口前沿',lip,U-.22,U+.22,.475,.548,14.337,14.387)
    box('斗底及短节',m,U-.103,U+.103,.344,.524,13.943,14.075)
    for z in (1.60,6.07,8.41,12.43):
        box('壁装管箍',m,U-.092,U+.092,.362,.541,z,z+.047)
        box('贴墙支座',m,U-.041,U+.041,.074,D+.006,z,z+.047)
    box('低位排口短节',m,U-.098,U+.098,.385,.564,.152,.299)
    box('低位排口暗面',end,U-.063,U+.063,.563,.567,.181,.240)
    g.flush()
    scene.view_layers[0].update()
    return col
