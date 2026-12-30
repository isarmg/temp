"""B010 western upper return, from two 2019-02 Chengfu Rd panoramas.
Only external relief, not survey measurements or inferred ground-floor rooms.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_research import frame
from facade_landmarks import Batches
from refine_teaching_east import Edge
from refine_research_east_upper import components,check_coordinates,LEGACY

COL="B010 · 科研楼 | 西返上部街景实证"
MARK="科研楼西返街景模型"
MASK="西返上部旧示意遮罩 · 可恢复"
Z0,Z1=12.89,40.68
A,B=.40,29.46
# From north to south: individually visible narrow window band, closely
# spaced stone ribs, far-end dark vertically recessed strip.
SLOT=3.22
FAR=27.34
RIBS=(6.14,8.30,10.46,12.62,14.78,16.94,19.10,21.26,23.42)
ROWS=tuple(14.015+3.282*j for j in range(8))
SOURCE="百度地图成府路2019年02月 09002200121902081309540817N、09002200121902081309552197N 西北斜视"
def west_basis(scene,layers):
    c,u,v,w,d=frame(layers)
    root,=[o for o in scene.objects if o.get("档案编号")=="B010"]
    assert root["地图ID"]=="w244249220" and root.get("南立面全景")
    nw=c-u*w/2+v*d
    e=Edge(tuple(nw.xy),tuple((nw-v*d).xy),-1)
    assert e.nx<-.99 and 29.87<e.l<29.93
    return root,e

def west_plan(root,e):
    labels=("窗轴","竖向窗间","遮阳肋")
    plan={}
    for o in root.children:
        if o.type!="MESH" or not o.name.startswith(LEGACY):continue
        if o.name[len(LEGACY):].split(".")[0] not in labels:continue
        chosen=set()
        for island in components(o):
            axis,depth,height=zip(*(check_coordinates(e,o.matrix_world@o.data.vertices[i].co) for i in island))
            # Only all selected west-side original upper isolated boxes. Near-
            # north/south corner finish and podium are different original labels.
            if min(depth)>-.075 and max(depth)<.445 and min(height)>12.80:
                chosen.update(island)
        assert chosen and len(chosen)%8==0
        plan[o]=chosen
    assert len(plan)==4 and sum(len(v)//8 for v in plan.values())==120
    return plan

def apply_research_west_street(scene,parent,layers):
    bpy.context.view_layer.update()
    root,e=west_basis(scene,layers)
    plan=west_plan(root,e)
    assert COL not in bpy.data.collections and all(not o.modifiers.get(MASK) for o in plan)
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col["参考证据"]=SOURCE
    col["范围"]="只改西侧裙房腰线以上的窄窗、密竖石肋、远端暗槽。节奏/距离/深度/层高为照片估配，南北墙及低部未改。"
    m={}
    for k,n in {"sand":"上部浅桃灰石板","pod":"基座暖灰花岗石","joint":"填缝砂浆","shade":"框内阴影","mull":"蓝灰铝框","glass":"反射玻璃 03"}.items():
        m[k]=bpy.data.materials.get("科研楼 · "+n);assert m[k],n
    b=Batches(col)
    prefix="B010 · 西返 · "
    def box(label,key,a,bb,z,Z,d,D):
        if min(bb-a,Z-z,D-d)<.001:return
        e.box(b,prefix+label,m[key],(a+bb)/2,(d+D)/2,(z+Z)/2,bb-a,D-d,Z-z)
    # Continuous stone fields, interrupted only at the observed narrow column
    # and far-end dark band. The original solid shell remains underneath.
    a,bb=SLOT-.43,SLOT+.43
    fa,fb=FAR-.45,FAR+.45
    box("北端浅石墙","sand",A,a,Z0,Z1,.009,.10)
    box("中段浅石背板","sand",bb,fa,Z0,Z1,.009,.10)
    box("南端浅石墙","sand",fb,B,Z0,Z1,.009,.10)
    low=Z0
    for z in ROWS:
        l,h=z-.90,z+.90
        box("窄窗间石板","sand",a,bb,low,l,.009,.10)
        box("北端窄窗玻璃","glass",a+.015,bb-.015,l,h,.015,.035)
        for x in (a+.035,bb-.035):
            box("窄窗竖框","mull",x-.021,x+.021,l,h,.038,.073)
        box("窄窗下石台","pod",a-.04,bb+.04,l-.035,l+.018,.03,.15)
        low=h
    box("窄窗间石板","sand",a,bb,low,Z1,.009,.10)
    # Dark far-edge vertical recess is visible behind the return ribs; separate
    # window row division cannot be read, so it is not subdivided speculatively.
    box("南端贯通暗带","shade",fa,fb,Z0+.02,Z1-.04,.013,.045)
    for x in RIBS:
        # Closed rectangular protrusions with bevelled nose profile, like the
        # crisp view of projecting pale stone fins from the west obliques.
        p=[(x-.265,.085),(x-.265,.274),(x-.192,.352),(x+.192,.352),(x+.265,.274),(x+.265,.085)]
        q=[e.p(x,d,z) for z in (Z0+.02,Z1-.02) for x,d in p]
        n=len(p)
        # Local (u,d) ring is clockwise; mirrored Edge basis makes it CCW
        # in world XY. Reverse bottom winding, keep outward side normals.
        faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
        b.surf(prefix+f"石肋 {RIBS.index(x)+1}",m["sand"],q,faces)
    for x,y in zip(RIBS,RIBS[1:]):
        mid=(x+y)/2
        box("石肋间暗槽","joint",mid-.20,mid+.20,Z0+.035,Z1-.035,.10,.124)
    children=b.flush();inv=root.matrix_world.inverted()
    for o in children:
        w0=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=w0
        o[MARK]=True;o["档案归属"]="B010"
    for o,chosen in plan.items():
        vg=o.vertex_groups.new(name=MASK);vg.add(sorted(chosen),1,"REPLACE")
        md=o.modifiers.new(MASK,"MASK");md.vertex_group=vg.name;md.invert_vertex_group=True;md.use_smooth=False
    bpy.context.view_layer.update()
    return {"meshes":len(children),"visual_ribs":len(RIBS),"window_rows_estimated":len(ROWS),"masked_west_boxes":120}

def check_research_west_street(scene,layers):
    from check_research_east_upper import faces
    from refine_research_east_upper import MASK as EAST_MASK
    root,e=west_basis(scene,layers);plan=west_plan(root,e)
    new=[o for o in root.children if o.get(MARK)]
    col=bpy.data.collections[COL]
    assert set(new)==set(col.objects) and all(o.type=="MESH" and len(o.data.polygons)>0 and not o.data.validate() for o in new)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o,chosen in plan.items():
        vg=o.vertex_groups[MASK];md=o.modifiers[MASK]
        assert md.type=="MASK" and md.invert_vertex_group and not md.use_smooth and md.vertex_group==vg.name
        assert md.show_viewport and md.show_render and not o.hide_viewport and not o.hide_render
        actual={v.index for v in o.data.vertices for gp in v.groups if gp.group==vg.index and gp.weight>.8}
        assert actual==chosen
        east=o.vertex_groups.get(EAST_MASK)
        east_indices={v.index for v in o.data.vertices for gp in v.groups if east and gp.group==east.index and gp.weight>.8}
        assert not chosen & east_indices
        assert faces(o.evaluated_get(dg).data)==faces(o.data,chosen|east_indices)
    names=[];verts=[];surfaces=[]
    for o in new:
        i=len(verts);verts.extend(o.matrix_world@p.co for p in o.data.vertices)
        for p in o.data.polygons:
            surfaces.append(tuple(i+j for j in p.vertices));names.append(o.name)
    tree=BVHTree.FromPolygons(verts,surfaces)
    def hit(u,z,match,dep):
        loc,n,i,dist=tree.ray_cast(Vector(e.p(u,.75,z)),Vector((-e.nx,-e.ny,0)),.77)
        assert i is not None and match in names[i],(u,z,names[i] if i is not None else None)
        assert abs(check_coordinates(e,loc)[1]-dep)<.002,(u,z,dep,loc)
        assert n.dot(Vector((e.nx,e.ny,0)))>.8,(u,z,n)
    for i,x in enumerate(RIBS,1):
        for z in (15.4,25.5,35.4):
            hit(x,z,f"石肋 {i}",.352)
    for z in ROWS:hit(SLOT+.11,z,"北端窄窗玻璃",.035)
    for z in (15.4,25.5,35.4):hit(FAR,z,"南端贯通暗带",.045)
    for x,y in zip(RIBS,RIBS[1:]):hit((x+y)/2,27.3,"石肋间暗槽",.124)
    return {"meshes":len(new),"masked_west_boxes":120,"surface_rays":46,"visual_ribs":len(RIBS)}
