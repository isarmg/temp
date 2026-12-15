"""Photo-supported eight east galleries on B011; no east entry or roof edit."""
import bpy
from mathutils import Vector
from build_east_gate import Batches
from refine_teach13_entry_steps import placements

MARK="B011东廊证据组件"
SCOPE="B011 · 东面八层外挑廊"
LEVELS=tuple(round(5.15+i*3.21,3) for i in range(8))
START,END_INSET=.84,.89
DEPTH=2.15
SLAB=.29
SKIRT=.386
TOP_RAIL=1.037
LIGHTS=(.11,.24,.37,.50,.63,.76,.89)
UP=Vector((0,0,1))


def material(name,c,r=.62,m=0):
    mat=bpy.data.materials.new("教13东廊 · "+name)
    mat.diffuse_color=(*c,1);mat.use_nodes=True
    p=mat.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*c,1)
    p["Roughness"].default_value=r;p["Metallic"].default_value=m
    return mat


def tile_material():
    mat=material("浅灰蓝小方砖",(.67,.731,.753),.70)
    tr=mat.node_tree;n=tr.nodes;l=tr.links
    geo=n.new("ShaderNodeNewGeometry"); ch=n.new("ShaderNodeSeparateXYZ")
    wrap=n.new("ShaderNodeMath");wrap.operation="ADD"
    combine=n.new("ShaderNodeCombineXYZ"); grid=n.new("ShaderNodeTexBrick")
    grid.offset=0
    for k,a in {"Scale":1,"Brick Width":.106,"Row Height":.106,
            "Mortar Size":.0022,"Mortar Smooth":.0013,"Color1":(.673,.735,.76,1),
            "Color2":(.629,.695,.73,1),"Mortar":(.52,.57,.588,1)}.items():
        grid.inputs[k].default_value=a
    l.new(geo.outputs["Position"],ch.inputs[0])
    l.new(ch.outputs["X"],wrap.inputs[0]);l.new(ch.outputs["Y"],wrap.inputs[1])
    l.new(wrap.outputs[0],combine.inputs["X"]);l.new(ch.outputs["Z"],combine.inputs["Y"])
    l.new(combine.outputs[0],grid.inputs["Vector"])
    l.new(grid.outputs["Color"],n["Principled BSDF"].inputs["Base Color"])
    return mat


def walks(layers):
    _,e,_=placements(layers)[1]
    return e,START,e.l-END_INSET


def member(b,e,key,m,x0,x1,d0,d1,z0,z1):
    e.box(b,key,m,(x0+x1)/2,(d0+d1)/2,(z0+z1)/2,x1-x0,d1-d0,z1-z0)


def between(b,e,key,m,x0,d0,x1,d1,z0,z1,span=.037):
    if abs(x0-x1)<1e-5:
        member(b,e,key,m,x0-span/2,x0+span/2,d0,d1,z0,z1)
    else:
        member(b,e,key,m,x0,x1,d0-span/2,d0+span/2,z0,z1)


def rails(b,e,key,m,l,u,z):
    outer=DEPTH-.075
    for h in (SKIRT+.052,TOP_RAIL-.037):
        between(b,e,key,m,l,outer,u,outer,z+h,z+h+.034)
        for x in (l,u):
            between(b,e,key,m,x,.061,x,outer,z+h,z+h+.034)
    top=z+TOP_RAIL
    n=round((u-l)/.128)
    for i in range(n+1):
        x=l+(u-l)*i/n
        width=.036 if i%19==0 or i==n else .020
        member(b,e,key,m,x-width/2,x+width/2,outer-.012,outer+.012,z+SKIRT-.012,top)
    for x in (l,u):
        n=round((outer-.066)/.124)
        for i in range(1,n):
            d=.066+(outer-.066)*i/n
            member(b,e,key,m,x-.013,x+.013,d-.010,d+.010,z+SKIRT-.012,top)


def apply_teach13_east_galleries(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert root["地图ID"]=="w244249221" and not root.get(MARK)
    e,l,u=walks(layers)
    assert e.nx>.99 and e.l>30
    w=u-l
    grp=bpy.data.collections.new(SCOPE)
    parent.children.link(grp)
    grp["原图依据"]="064/6664854 f,l,u（同站向上重投影）、065/6664853 b,u（淼园对面独立核对）"
    grp["只处理"]="东向、近全长、八层可见挑廊；背板旧规则窗不视为实测，屋顶、其他墙和入口不变。"
    wall=tile_material()
    concrete=material("乳灰板底",(.614,.630,.618),.80)
    cap=material("挑廊上沿浅石",(.68,.715,.713),.70)
    railing=material("偏白银灰细竖栏",(.657,.712,.729),.47,.34)
    trim=material("圆形灯圈",(.445,.475,.488),.48,.3)
    lens=material("乳白灯罩（不人为发光）",(.764,.769,.72),.49)
    batch=Batches(grp)
    bpy.context.view_layer.update()
    for i,z in enumerate(LEVELS,1):
        k=f"东廊 {i:02d}"
        member(batch,e,k+" · 连续挑板",concrete,l,u,-.132,DEPTH-.035,z-SLAB,z)
        member(batch,e,k+" · 外沿厚方砖裙",wall,l,u,DEPTH-.235,DEPTH,z-SLAB,z+SKIRT)
        # A short return closes off the gallery platform cross-section; no balcony on the adjacent facade.
        for a,c in ((l,l+.138),(u-.138,u)):
            member(batch,e,k+" · 外沿厚方砖裙",wall,a,c,.005,DEPTH-.213,z-SLAB+.008,z+SKIRT)
        member(batch,e,k+" · 浅边压顶",cap,l+.014,u-.014,DEPTH-.244,DEPTH+.010,z+SKIRT-.022,z+SKIRT)
        for a,c in ((l,l+.149),(u-.149,u)):
            member(batch,e,k+" · 浅边压顶",cap,a,c,.018,DEPTH-.234,z+SKIRT-.022,z+SKIRT)
        rails(batch,e,k+" · 护栏和竖梃",railing,l+.066,u-.066,z)
        for t in LIGHTS:
            x=l+w*t
            e.tube(batch,k+" · 圆灯圈",trim,(x,1.32,z-SLAB-.024),(x,1.32,z-SLAB+.009),.111,.111,16)
            e.tube(batch,k+" · 圆灯罩",lens,(x,1.32,z-SLAB-.028),(x,1.32,z-SLAB-.011),.083,.083,16)
    objects=batch.flush()
    inv=root.matrix_world.inverted()
    for o in objects:
        world=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=world
        o[MARK]=True;o["立面归属"]="B011"
    root[MARK]="新增可编辑八层东挑廊；不改西/南/北立面、东入口或屋面。"
    return {"east_galleries":len(LEVELS),"editable_meshes":len(objects),"approx_projection_m":DEPTH}
