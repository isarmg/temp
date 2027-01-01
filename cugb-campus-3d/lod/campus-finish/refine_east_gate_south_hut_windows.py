"""Evidence-limited exterior finish of south-side low volume at East Gate.

033/f is the clear western elevation view; 061/b is a second camera.
2026-01-11 imagery confirms roof persistence, not recent pane-by-pane changes.
No interior, equipment, access mechanism, lettering, or uncertain other windows.
"""
from collections import defaultdict
import bpy
from mathutils import Vector
from refine_east_gate_south_hut import (
    COL as OLD, MARK as OLD_MARK, X0,X1,Y0,Y1,DECK,UPPER,ROOF,
    check_east_gate_south_hut,
)
COL="东门南低房 · 实见玻璃分格与浅砖外皮"
MARK="东门南低房西窗实证"
PREFIX="东门南低房精修 · "
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
PHOTOS=(PANO+"63820752/imgs/mobile_f.jpg",PANO+"63820780/imgs/mobile_b.jpg",PANO+"63820781/imgs/mobile_l.jpg")
A,B,C,D=X0+.16,X1-.16,Y0+.16,Y1-.16
# West opening supported by the previous phase. View from west: north
# edge is left in 033/f, and rightmost observed pane ends before unknown
# glazing hidden by the temporary green barrier. Keep the rest dark/unspecified.
GLASS_YN=D-1.06
SPLIT=(GLASS_YN,GLASS_YN-1.18,GLASS_YN-1.85,GLASS_YN-3.12)
Z0,Z1=.41,UPPER
FW=.047
PANE_X=(A+.060,A+.073)
FRAME_X=(A+.032,A+.060)
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def mat_simple(name,color,rough,metal=0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True;m.diffuse_color=(*color,1)
    n=m.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value=m.diffuse_color
    n.inputs["Roughness"].default_value=rough;n.inputs["Metallic"].default_value=metal
    return m

def brick_material():
    name="东门南低房 · 浅米错缝砖程序饰面"
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True;m.diffuse_color=(.67,.64,.55,1)
    nodes=m.node_tree.nodes;links=m.node_tree.links
    n=nodes["Principled BSDF"]
    # True metre-scaled UV; no photograph and no tiny brick meshes.
    t=nodes.new("ShaderNodeTexCoord")
    k=nodes.new("ShaderNodeTexBrick")
    links.new(t.outputs["UV"],k.inputs["Vector"])
    k.offset=.5;k.offset_frequency=2
    k.inputs["Scale"].default_value=1
    k.inputs["Color1"].default_value=(.66,.63,.555,1)
    k.inputs["Color2"].default_value=(.72,.69,.617,1)
    k.inputs["Mortar"].default_value=(.43,.415,.38,1)
    k.inputs["Mortar Size"].default_value=.007
    k.inputs["Mortar Smooth"].default_value=.004
    k.inputs["Brick Width"].default_value=.242
    k.inputs["Row Height"].default_value=.076
    links.new(k.outputs["Color"],n.inputs["Base Color"])
    b=nodes.new("ShaderNodeBump")
    b.invert=True;b.inputs["Strength"].default_value=.32;b.inputs["Distance"].default_value=.005
    links.new(k.outputs["Fac"],b.inputs["Height"]);links.new(b.outputs["Normal"],n.inputs["Normal"])
    n.inputs["Roughness"].default_value=.82
    return m

def bounds(ob):
    p=[ob.matrix_world@v.co for v in ob.data.vertices]
    return tuple(x for axis in zip(*p) for x in (min(axis),max(axis)))

def baseline(scene):
    col=bpy.data.collections.get(OLD);assert col and len(col.objects)==8
    obs={o.name.removeprefix("东门南低房 · "):o for o in col.objects}
    assert set(obs)=={"落地浅灰基座","未核内侧实体","西侧南实墙","西侧北实墙","西侧低实墙","西侧深灰外观面","浅米连续宽檐肩","封闭平屋顶"}
    assert all(o.get(OLD_MARK) and o.type=="MESH" for o in obs.values())
    checks={"西侧深灰外观面":(A+.075,A+.17,C+.37,D-1.06,Z0,Z1),
            "浅米连续宽檐肩":(X0+.035,X1-.035,Y0+.035,Y1-.035,UPPER,ROOF-.12)}
    for k,expected in checks.items():
        assert all(abs(x-y)<.0003 for x,y in zip(bounds(obs[k]),expected)),(k,bounds(obs[k]))
    return col

def box_mesh(boxes,uvaxis):
    v=[];f=[]
    for x0,x1,y0,y1,z0,z1 in boxes:
        assert x0<x1 and y0<y1 and z0<z1
        i=len(v)
        v.extend((x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)))
        f.extend(tuple(i+j for j in p) for p in CUBE)
    return v,f

def make(col,name,boxes,m,key,uvaxis="west"):
    name=PREFIX+name
    v,f=box_mesh(boxes,uvaxis)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
    mesh.materials.append(m)
    uv=mesh.uv_layers.new(name="砖尺度 米制")
    for p in mesh.polygons:
        for i in p.loop_indices:
            pt=mesh.vertices[mesh.loops[i].vertex_index].co
            u=(pt.y-Y0) if uvaxis=="west" else (pt.x-X0)
            uv.data[i].uv=(u,pt.z)
    o=bpy.data.objects.new(name,mesh);col.objects.link(o);o[MARK]=True;o["外观用途"]=key
    return o

def apply_east_gate_south_hut_windows(scene,parent):
    if bpy.data.collections.get(COL):return check_east_gate_south_hut_windows(scene)
    baseline(scene)
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col["照片依据"]=" | ".join(PHOTOS)
    col["边界"]="旧全景033/f与061/b确认清楚的西向宽-窄-宽玻璃及连续浅米错缝砖；062/l只旁证外观，不能据其确定其他面门窗。北弧翼是另一低房。"
    col["时相"]="2026-01-11原正射屋面确认本低房仍在，未取得无遮挡的近期逐窗照片；分格、尺寸和材质视觉估配。"
    brick=brick_material()
    shades=[mat_simple("东门南低房 · "+n,c,.32,.10) for n,c in (
        ("暗青灰玻璃",(.125,.205,.225)),("窄幅暗绿灰玻璃",(.095,.145,.149)),("偏绿青灰玻璃",(.118,.188,.186)))]
    frame=mat_simple("东门南低房 · 哑灰窗框",(.34,.355,.324),.45,.35)
    # Preserve the original block and place thin finish skins fully inside the
    # existing roof footprint. Do not remodel unrelated faces.
    make(col,"西檐肩浅米砖饰面",[(X0+.027,X0+.036,Y0+.035,Y1-.035,UPPER,ROOF-.121)],brick,"浅砖")
    make(col,"北檐肩可见返面浅米砖饰面",[(X0+.037,X1-.036,Y1-.036,Y1-.027,UPPER,ROOF-.121)],brick,"浅砖","north")
    for lab,y0,y1,z0,z1 in (
        ("西侧北实墙",D-1.06,D,DECK,UPPER),
        ("西侧南实墙",C,C+.37,DECK,UPPER),
        ("西侧低实墙",C+.37,D-1.06,DECK,Z0)):
        make(col,lab+"浅砖外皮",[(A-.008,A+.001,y0,y1,z0,z1)],brick,"浅砖")
    for i,(yn,ys) in enumerate(zip(SPLIT,SPLIT[1:])):
        make(col,f"西侧实见玻璃分段{i+1}",[(PANE_X[0],PANE_X[1],ys+FW/2,yn-FW/2,Z0+.015,Z1-FW)],shades[i],"青灰玻璃")
    # Three panes including the visually narrow centre only; no handle,
    # lock, threshold or assumption that any one panel is an operable door.
    bars=[(FRAME_X[0],FRAME_X[1],y-FW/2,y+FW/2,Z0+.005,Z1-.002) for y in SPLIT]
    bars.append((FRAME_X[0],FRAME_X[1],SPLIT[-1]-FW/2,SPLIT[0]+FW/2,Z1-FW,Z1-.002))
    make(col,"西侧四竖框及上横框",bars,frame,"窄框")
    scene.view_layers[0].update()
    return check_east_gate_south_hut_windows(scene)

def check_east_gate_south_hut_windows(scene):
    old=baseline(scene)
    col=bpy.data.collections[COL];obs=list(col.objects)
    assert len(obs)==9 and all(o.type=="MESH" and o.get(MARK) and not o.hide_render for o in obs)
    assert sum(o["外观用途"]=="青灰玻璃" for o in obs)==3
    for o in obs:
        p=bounds(o)
        assert p[0]>=X0 and p[1]<=X1 and p[2]>=Y0 and p[3]<=Y1 and p[4]>=DECK-.001 and p[5]<=ROOF
        ec=defaultdict(int)
        for f in o.data.polygons:
            for e in f.edge_keys:ec[tuple(sorted(e))]+=1
        assert all(i==2 for i in ec.values()),o.name
        if o["外观用途"]=="浅砖":
            assert o.data.uv_layers and any(n.type=="TEX_BRICK" for n in o.active_material.node_tree.nodes)
    with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0]):
        scene.view_layers[0].update()
        dep=bpy.context.evaluated_depsgraph_get()
        def ray(x,y,z,direction,tag,depth=None,distance=.26):
            ok,p,n,idx,o,mat=scene.ray_cast(dep,Vector((x,y,z)),Vector(direction),distance=distance)
            assert ok and o.get(MARK) and o["外观用途"]==tag,(x,y,z,tag,p,o)
            if depth is not None:assert abs(p.x-depth)<.001,(p,depth)
            return p
        glass=0;frame=0;bricks=0
        for i,(yn,ys) in enumerate(zip(SPLIT,SPLIT[1:])):
            for y in ((yn+ys)/2,yn-(yn-ys)*.28,yn-(yn-ys)*.72):
                for z in (.86,1.45,2.08):
                    ray(A-.03,y,z,(1,0,0),"青灰玻璃",PANE_X[0]);glass+=1
        for y in SPLIT[1:]: # northern-most lies half in actual solid pier
            for z in (.88,1.42,2.10):
                ray(A-.03,y,z,(1,0,0),"窄框",FRAME_X[0]);frame+=1
        # Upper frame points well inside each pane width.
        for yn,ys in zip(SPLIT,SPLIT[1:]):
            ray(A-.03,(yn+ys)/2,Z1-.028,(1,0,0),"窄框",FRAME_X[0]);frame+=1
        for y in (Y0+.12,(Y0+Y1)/2,Y1-.12):
            for z in (2.40,2.70,2.88):
                ray(X0-.07,y,z,(1,0,0),"浅砖",X0+.027);bricks+=1
        for x in (X0+.16,(X0+X1)/2,X1-.16):
            for z in (2.40,2.70,2.88):
                p=ray(x,Y1+.07,z,(0,-1,0),"浅砖")
                assert abs(p.y-(Y1-.027))<.001;bricks+=1
    return {"editable_meshes":len(obs),"observed_glass_panels":3,"native_scene_glass_probes":glass,
            "native_scene_frame_probes":frame,"brick_cladding_probes":bricks,
            "prior_hut":check_east_gate_south_hut(scene)}
