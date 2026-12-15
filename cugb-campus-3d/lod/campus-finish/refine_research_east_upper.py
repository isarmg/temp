"""B010 east return above the podium, only the measured-in-model first 16 m.
New relief native meshes; older shared east/west detail gets reversible vertex-group masks.
"""
import sys
from pathlib import Path
from collections import Counter

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_east_gate import Batches
from refine_research import frame as research_frame
from refine_teaching_east import Edge

COL="B010 · 科研楼 | 东返上部实证南段"
MARK="B010东返上部图证"
MASK="东返南段局部遮罩 · 恢复旧件可关闭"
LEGACY="B010 · 低精度侧面 · "
A,B=.323,16.282
Z0,Z1=12.897,40.688
AXIS,SW,SH=3.218,.714,1.762
# Only the five dark apertures individually visible in the school's photo.
# The other levels behind the foreground lamp and branches are NOT counted.
SLOT_Z=tuple(round(14.015+3.282*j,3) for j in (2,3,4,5,7))
RIBS=(6.422,8.487,10.561,12.617,14.685)
RIB_D=.348
SOURCE="校方科研楼档案 18092041bqqs.png 右返；071/l+u 佐证东面朝向，树冠与过曝不作窗数证据。"
LIMIT="仅东返南段约16 m，高位五窗与竖肋节奏；肋距、截面按视觉拟合，北端仍为旧低精度体量。"


def basis(scene,layers):
    c,u,v,W,D=research_frame(layers)
    root,=[o for o in scene.objects if o.get("档案编号")=="B010"]
    assert root["地图ID"]=="w244249220" and root.get("南立面全景")
    a=c+u*W*.5
    e=Edge(tuple(a.xy),tuple((a+v*D).xy),-1)
    assert 29.87<e.l<29.93 and e.nx>.99 and B<17.
    assert abs(root["可见南墙估高 m"]-40.7)<.01
    return root,e


def check_coordinates(e,p):
    x,y=p.x-e.ax,p.y-e.ay
    return (x*e.x+y*e.y,x*e.nx+y*e.ny,p.z)


def components(o):
    points=o.data.vertices
    links=[set() for v in points]
    for pair in o.data.edges:
        a,b=pair.vertices
        links[a].add(b);links[b].add(a)
    left=set(range(len(points)))
    while left:
        a=min(left);left.remove(a);seen={a};stack=[a]
        while stack:
            for b in links[stack.pop()]:
                if b not in seen:
                    seen.add(b);left.remove(b);stack.append(b)
        assert len(seen)==8,(o.name,len(seen))
        yield frozenset(seen)


def masks_plan(root,e):
    # Original Batches meshes combine both sides, so never hide the whole object.
    groups={}
    labels=("窗轴","竖向窗间","遮阳肋")
    counter=Counter()
    for o in root.children:
        if o.type!="MESH" or not o.name.startswith(LEGACY):
            continue
        tag=o.name[len(LEGACY):].split(".")[0]
        if tag not in labels:continue
        selected=[]
        for island in components(o):
            axes,bounds,heights=zip(*(check_coordinates(e,o.matrix_world @ o.data.vertices[i].co) for i in island))
            if min(bounds)>-.075 and max(bounds)<.445 and min(axes)>A and max(axes)<B and min(heights)>12.80:
                selected.append(island)
        assert 0<len(selected)<len(o.data.vertices)/8
        groups[o]=selected
        counter[tag]+=len(selected)
    assert len(groups)==4 and dict(counter)=={"窗轴":32,"竖向窗间":32,"遮阳肋":4},counter
    return groups


def install_masks(plan):
    for o,items in plan.items():
        assert o.type=="MESH" and not o.hide_viewport and not o.hide_render
        assert o.vertex_groups.get(MASK) is None and o.modifiers.get(MASK) is None
        grp=o.vertex_groups.new(name=MASK)
        grp.add(sorted(i for island in items for i in island),1.0,"REPLACE")
        mod=o.modifiers.new(MASK,"MASK")
        mod.vertex_group=grp.name
        mod.invert_vertex_group=True
        mod.use_smooth=False


def mat(label,rgba,rough,metal=0.):
    name="科研楼东返 · "+label
    m=bpy.data.materials.get(name)
    if m is not None:return m
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgba,1)
    m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*rgba,1)
    p["Roughness"].default_value=rough
    p["Metallic"].default_value=metal
    return m


def palette(scene):
    # Re-use the catalogue stone tone with the south principal elevation.
    return {
      "sand":scene.objects["B010 · 上部 · 浅色石板"].active_material,
      "recess":mat("石肋之间中灰青暗槽",(.440,.482,.477),.80),
      "slot":mat("小窗深青灰非通透后衬",(.090,.155,.166),.38,.06),
      "trim":mat("暖灰石内返",(.501,.506,.483),.76),
      "frame":mat("小窗石后青灰金属",(.154,.194,.190),.49,.22),
    }


def make_stonefield(e,g,m):
    head="科研楼东返 · "
    def prism(label,mat,u,v,z,Z,d,D):
        assert D>d and Z>z and v>u
        e.box(g,head+label,m[mat],(u+v)/2,(d+D)/2,(z+Z)/2,v-u,D-d,Z-z)
    left,right=AXIS-SW/2,AXIS+SW/2
    prism("靠南转角浅石整条","sand",A,left,Z0,Z1,-.023,.104)
    prism("窄窗北侧浅石","sand",right,5.79,Z0,Z1,-.023,.104)
    floor=Z0
    for i,z in enumerate(SLOT_Z,1):
        low,hi=z-SH/2,z+SH/2
        prism("可见小窗之间浅石","sand",left,right,floor,low,-.023,.104)
        floor=hi
        k=f"窄窗 {i}"
        prism(k+" · 后退暗衬","slot",left+.025,right-.025,low+.015,hi-.015,.006,.031)
        for a,b in ((left,left+.045),(right-.045,right)):
            prism(k+" · 两侧石返","trim",a,b,low,hi,.020,.108)
        prism(k+" · 浅石窗台","sand",left-.034,right+.035,low-.034,low+.052,.015,.129)
        prism(k+" · 窄金属上沿","frame",left+.034,right-.033,hi-.048,hi-.017,.023,.066)
        prism(k+" · 窄金属竖框","frame",left+.074,left+.107,low+.065,hi-.046,.026,.065)
    prism("可见小窗之间浅石","sand",left,right,floor,Z1,-.023,.104)
    prism("竖肋后连续石墙","sand",5.79,B,Z0,Z1,-.027,.098)

    for x,y in zip(RIBS,RIBS[1:]):
        mid=(x+y)*.5
        prism("竖肋之间退后暗槽","recess",mid-.330,mid+.330,Z0+.067,Z1-.047,.080,.111)
    for i,u in enumerate(RIBS,1):
        # Closed bevel-nosed extrusion. Positive local (d,u,z) orientation.
        p=((.048,u-.252),(.261,u-.252),(RIB_D,u-.175),
           (RIB_D,u+.175),(.261,u+.252),(.048,u+.252))
        ring=[e.p(s,d,z) for z in (Z0+.020,Z1-.010) for d,s in p]
        n=len(p)
        faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
        g.surf(head+f"石肋 {i}",m["sand"],ring,faces)
    prism("上缘短收边","sand",5.80,B,Z1-.080,Z1,.078,.188)


def apply_research_east_upper(scene,parent,layers):
    bpy.context.view_layer.update()
    root,e=basis(scene,layers)
    assert COL not in bpy.data.collections and not any(o.get(MARK) for o in root.children)
    plan=masks_plan(root,e)
    c=bpy.data.collections.new(COL)
    parent.children.link(c)
    c["档案图"],c["可信范围"]=SOURCE,LIMIT
    b=Batches(c); make_stonefield(e,b,palette(scene))
    children=b.flush()
    inv=root.matrix_world.inverted()
    for o in children:
        w=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=w
        o[MARK]=True;o["档案归属"]="B010"
    install_masks(plan)
    bpy.context.view_layer.update()
    return {"editable_meshes":len(children),"actual_visible_slits":len(SLOT_Z),
            "approx_ribs_in_selected_strip":len(RIBS),"old_source_meshes_preserved":len(plan),
            "masked_boxes":sum(len(items) for items in plan.values())}


def read_layers(path):
    import gzip,json
    with gzip.open(path,"rt",encoding="utf-8") as f:
        return json.load(f)


if __name__=="__main__":
    layers,path=sys.argv[sys.argv.index("--")+1:]
    p=Path(path).resolve()
    if p.exists() or p.suffix!=".blend":
        raise ValueError("A new output .blend path is required. The input stays unchanged.")
    data=read_layers(layers)
    sc=bpy.context.scene
    print("RESEARCH_EAST_UPPER",apply_research_east_upper(sc,sc.collection,data))
    from check_research_east_upper import check_research_east_upper
    print("RESEARCH_EAST_UPPER_QA",check_research_east_upper(sc,data))
    assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
