"""B010 road-facing north elevation from 2019-02 Baidu Chengfu Rd street view.
External stone/glass relief only; no surveyed floor levels, interiors or roof change.
"""
import math
import bpy
from mathutils import Vector
from refine_research import frame
from facade_landmarks import Batches
COL="B010 · 科研楼 | 北立面街景实证"
MARK="科研楼北墙街景模型"
MASK="北墙旧示意遮罩 · 可恢复"
LEGACY="B010 · 低精度背面 · "
PANO="09002200121902081309487627N"
TOWERS=(-22.8,22.8)
MIDDLE=tuple((i-5)*3.40 for i in range(11))
ENDS=(-31.5,-28.6,28.6,31.5)
ROWS=tuple(14.015+i*3.282 for i in range(8))
def apply_research_north_street(scene,parent,layers):
    c,u,v,w,d=frame(layers)
    root,=[o for o in scene.objects if o.get("档案编号")=="B010"]
    assert root["地图ID"]=="w244249220" and root.get("南立面全景")
    assert COL not in bpy.data.collections
    original=[o for o in root.children if o.name.startswith(LEGACY)]
    assert len(original)>=3 and all(not o.hide_render and not o.hide_viewport for o in original)
    for o in original:
        assert o.type=="MESH" and not o.modifiers.get(MASK)
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col["实景来源"]="百度地图成府路2019-02，"+PANO+"，heading184.24及198.18；09002200121902081306135857N东北角"
    col["边界"]="北墙连续石板、两条蓝绿玻璃竖带、中窗阵列、双深色高窗及中央柱廊；轴距、尺寸、层高依旧体量视觉估配，不是现场测绘；未改变屋顶及其他面。"
    mats={}
    for k,name in {"sand":"上部浅桃灰石板","pod":"基座暖灰花岗石","pillar":"细凿浅石柱","joint":"填缝砂浆","base":"石材基脚","drip":"檐口冷灰铝板","shade":"框内阴影","mull":"蓝灰铝框","glass":"反射玻璃 03","teal":"反射玻璃 07"}.items():
        m=bpy.data.materials.get("科研楼 · "+name)
        assert m is not None,name
        mats[k]=m
    b=Batches(col)
    angle=math.atan2(u.y,u.x)
    def box(label,mat,x0,x1,z0,z1,y0,y1):
        if min(x1-x0,z1-z0,y1-y0)<.001:return
        p=c+u*((x0+x1)/2)+v*(d+(y0+y1)/2)+Vector((0,0,(z0+z1)/2))
        b.box("B010 · 北墙 · "+label,mats[mat],*p,x1-x0,y1-y0,z1-z0,angle)
    half=w/2
    def field(label,mat,z0,z1,holes,depth):
        cuts=sorted({z0,z1}|{z for a,b,l,h in holes for z in (l,h)})
        for l,h in zip(cuts,cuts[1:]):
            open_spans=sorted((a,b) for a,b,k,m in holes if k<(l+h)/2<m)
            x=-half
            for a,bb in open_spans+[(half,half)]:
                if a>x:box(label,mat,x,a,l,h,.008,depth)
                x=max(bb,x)
    def pane(label,x,z,w,h,depth=.18,mat="glass",large=False):
        a,b=x-w/2,x+w/2;l,h=z-h/2,z+h/2
        box(label+" · 玻璃",mat,a,b,l,h,.025,depth)
        for t in (a,b):box(label+" · 竖框","mull",t-.035,t+.035,l,h,depth,depth+.035)
        for t in (l,h):box(label+" · 横框","mull",a,b,t-.035,t+.035,depth,depth+.035)
        box(label+" · 中梃","mull",x-.027,x+.027,l,h,depth,depth+.033)
        if large:
            for i in range(1,7):
                t=l+(h-l)*i/7
                box(label+" · 横隔","mull",a,b,t-.026,t+.026,depth,depth+.035)
    holes=[]
    for x in MIDDLE+ENDS:
        for z in ROWS:
            ww,hh=(2.30,2.15) if x in MIDDLE else (1.55,1.76)
            holes.append((x-ww/2,x+ww/2,z-hh/2,z+hh/2))
            pane("上部离散窗",x,z,ww,hh)
            box("浅石窄窗台","pod",x-ww/2-.07,x+ww/2+.07,z-hh/2-.055,z-hh/2,.16,.35)
    for x in TOWERS:
        a,bb=x-1.73,x+1.73;lo,hi=12.88,39.98
        holes.append((a,bb,lo,hi))
        box("贯通玻璃竖带","teal",a,bb,lo,hi,.025,.265)
        for t in (a,x,bb):box("竖带连续铝梃","mull",t-.04,t+.04,lo,hi,.265,.315)
        for i in range(33):
            z=lo+i*(hi-lo)/32
            box("竖带水平压线","mull",a,bb,z-.029,z+.029,.265,.315)
        for t in (a-.42,bb+.42):
            box("凸出浅石塔边","sand",t-.40,t+.40,12.88,40.69,.29,.65)
        # The street view shows two separated turquoise panels divided by dark belts.
        for z in (25.6,37.0):
            box("塔翼深色腰线","base",x-3.20,a,z-.36,z+.36,.30,.66)
            box("塔翼深色腰线","base",bb,x+3.20,z-.36,z+.36,.30,.66)
        box("竖带上沿浅石","sand",a-.4,bb+.4,hi,40.69,.29,.65)
    field("上墙石板","sand",12.84,40.69,holes,.30)
    # Central street-facing colonnade, two tall dark wings and windows behind
    # columns. No inference of a second public entrance or an open through route.
    lowholes=[]
    for x in TOWERS:
        lo,hi=2.1,10.5;ww=4.2
        lowholes.append((x-ww/2,x+ww/2,lo,hi))
        pane("基座两端挑高窗",x,(lo+hi)/2,ww,hi-lo,.24,"teal",True)
        for a,bb in ((x-4.0,x-ww/2),(x+ww/2,x+4.0)):
            box("深色高窗石侧框","base",a,bb,.2,12.30,.30,.47)
        for l,h in ((.2,lo),(hi,12.30)):
            box("深色高窗石横框","base",x-ww/2,x+ww/2,l,h,.30,.47)
    for x in (-15.3,-9.2,-3.2,3.2,9.2,15.3):
        for z in (2.7,6.4,9.8):
            ww=3.6;hh=2.25
            lowholes.append((x-ww/2,x+ww/2,z-hh/2,z+hh/2))
            pane("柱廊后窗",x,z,ww,hh,.15)
    field("裙房石墙","pod",.05,12.38,lowholes,.24)
    # Piers advance from the northern base, with shallower upper crossbeam.
    for x in (-18.55,-12.25,-6.25,6.25,12.25,18.55):
        box("柱廊浅石柱","pillar",x-.67,x+.67,.08,12.15,.25,1.02)
    box("柱廊上横梁","pillar",-19.25,19.25,11.62,12.28,.30,1.02)
    # Center upper broad opaque lintel visible above the low dark glass.
    box("柱廊中央宽石额板","pod",-5.95,5.95,5.5,7.75,.28,.74)
    box("中央石额板下深色窄边","drip",-5.98,5.98,5.33,5.50,.28,.84)
    objects=b.flush()
    inv=root.matrix_world.inverted()
    for o in objects:
        w0=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=w0
        o[MARK]=True;o["档案归属"]="B010"
    # All old north-detail meshes are exclusively north-facing; use full mesh
    # masks rather than hiding source objects, keeping old part audit intact.
    for o in original:
        grp=o.vertex_groups.new(name=MASK);grp.add(list(range(len(o.data.vertices))),1.0,"REPLACE")
        mod=o.modifiers.new(MASK,"MASK");mod.vertex_group=grp.name;mod.invert_vertex_group=True
    bpy.context.view_layer.update()
    return {"meshes":len(objects),"upper_window_axes_estimated":len(MIDDLE+ENDS),"window_rows_estimated":len(ROWS),"continuous_towers":len(TOWERS),"masked_old_north_meshes":len(original)}

def check_research_north_street(scene,layers):
    """Native mesh/old mask checks and 134 independent actual surface ray tests."""
    from mathutils.bvhtree import BVHTree
    root,=[o for o in scene.objects if o.get("档案编号")=="B010"]
    col=bpy.data.collections[COL];new=[o for o in root.children if o.get(MARK)]
    assert len(new)==28 and set(new)==set(col.objects)
    assert all(o.type=="MESH" and not o.data.validate() and len(o.data.polygons)>0 for o in new)
    dg=bpy.context.evaluated_depsgraph_get()
    old=[o for o in root.children if o.name.startswith(LEGACY)]
    assert len(old)==4 and all(len(o.data.vertices)>0 and not len(o.evaluated_get(dg).data.vertices) and o.modifiers.get(MASK) for o in old)
    c,u,v,w,d=frame(layers)
    names=[];verts=[];faces=[]
    for o in new:
        i=len(verts);verts.extend(o.matrix_world@p.co for p in o.data.vertices)
        for p in o.data.polygons:
            faces.append(tuple(i+j for j in p.vertices));names.append(o.name)
    tree=BVHTree.FromPolygons(verts,faces)
    def hit(x,z):
        q=c+u*x+v*(d+2)+Vector((0,0,z))
        location,n,index,dist=tree.ray_cast(q,-v,2.1)
        assert index is not None,(x,z)
        return names[index]
    for x in TOWERS:
        for z in (16.2,22.1,28.25,37.5):
            assert "竖带" in hit(x+.34,z),hit(x+.34,z)
    for x in MIDDLE+ENDS:
        for z in ROWS:
            assert "上部离散窗" in hit(x+.3,z+.17),hit(x+.3,z+.17)
    for x in (-18.55,-12.25,-6.25,6.25,12.25,18.55):
        assert "柱廊浅石柱" in hit(x,3.0),hit(x,3.0)
    return {"meshes":len(new),"masked_originals":len(old),"north_rays":134}
