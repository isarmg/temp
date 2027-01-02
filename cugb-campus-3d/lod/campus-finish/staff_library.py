"""Evidence-based details for existing B022 east-side self-service library cabinet.
Original cabinet, footprint, canopy, door and landscaped route are retained.
"""
from pathlib import Path
import math
import bpy,bmesh
from mathutils import Vector
from refine_east_signs import basis, metal, text

GROUP="教工餐厅东侧 · 24小时自助图书馆"
PREFIX="自助图书馆 · "
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/"
OPENING="https://tsfwzx.cugb.edu.cn/c/2021-03-05/659827.shtml"
CURRENT="https://tsfwzx.cugb.edu.cn/dwgk/bmjj/"
LABEL="24小时自助图书馆"
def frame(data):
    # Identical right-hand strip / rear segment construction as refine_canteens.Hall.
    rec,=[r for r in data["buildings"] if r.get("archive_code")=="B022"]
    a,r,rb,ab=(Vector((*rec["polygon"][0][i],.066)) for i in (3,2,1,0))
    w=(r-a).length; length=((rb-r).length+(ab-a).length)*.5
    def at(x,d):
        return a.lerp(ab,d/length).lerp(r.lerp(rb,d/length),.5+x/w)
    q0,q1=at(w*.5,25.1),at(w*.5,length)
    u=(q1-q0).normalized();v=Vector((0,0,1)).cross(u);c=(q0+q1)*.5
    return c,u,v
def local(data,x,y,z):
    c,u,v=frame(data); return c+u*x+v*y+Vector((0,0,z))
def box(col,data,n,m,x,y,z,w,d,h):
    c,u,v=frame(data);p=c+u*x+v*y+Vector((0,0,z))
    verts=[p+u*(a*w*.5)+v*(b*d*.5)+Vector((0,0,k*h*.5)) for k in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mm=bpy.data.meshes.new(PREFIX+n);mm.from_pydata(verts,[],faces);mm.update()
    o=bpy.data.objects.new(PREFIX+n,mm);col.objects.link(o);mm.materials.append(m)
    return o
def build(scene,data):
    assert not bpy.data.collections.get(GROUP)
    root,=[o for o in scene.objects if o.get("档案编号")=="B022"]
    for name in ("廊下浅柜","柜体蓝侧板","柜侧暗窗","东边木色柱","东边平篷","东边檐下浅板"):
        assert scene.objects["B022 · "+name].parent==root
    col=bpy.data.collections.new(GROUP);scene.collection.children.link(col)
    col["证据"]=SOURCE+" 094/6664824/f 与095/6664823/l 两独立机位；093/f只定位棚与东门。"
    col["校方功能及位置"]=OPENING+" ; "+CURRENT
    col["说明"]="原有廊下柜体精修；两侧蓝面、玻璃面、操作区、棚下格梁及红色标识。字串采用校方公布的名称，不宣称照片逐字读取；尺寸为模型估设。"
    blue=scene.objects["B022 · 柜体蓝侧板"].data.materials[0]
    wood=scene.objects["B022 · 东边廊架搁栅"].data.materials[0]
    metalwarm=metal("自助图书馆 · 浅暖金属",(.57,.54,.46),.36,.41)
    silver=metal("自助图书馆 · 灰银框",(.68,.70,.70),.30,.42)
    ink=metal("自助图书馆 · 深色屏幕玻璃",(.034,.055,.057),.2,.24)
    glazed=metal("自助图书馆 · 书窗暗玻璃",(.056,.10,.088),.17,.29)
    seam=metal("自助图书馆 · 玻璃内暗隔条",(.10,.15,.13),.12,.6)
    dark=metal("自助图书馆 · 标识暗背梁",(.12,.043,.035),.0,.73)
    red=metal("自助图书馆 · 红色名称",(.71,.023,.015),.0,.48)
    bs=red.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Emission Color"].default_value=(.82,.009,.005,1)
    bs.inputs["Emission Strength"].default_value=.45
    # Existing south end blue panel & dark window remain. Other end now has the observed matching panel.
    box(col,data,"北端蓝色侧板",blue,.762,-1.79,1.177,.024,.805,2.186)
    box(col,data,"北端设备窗银框",silver,.785,-1.79,1.41,.022,.449,.384)
    box(col,data,"北端设备窗暗面",ink,.799,-1.79,1.41,.010,.34,.278)
    box(col,data,"北端浅色窄铭条",silver,.785,-1.79,1.95,.020,.52,.11)
    # Main face lies just beyond existing silver cabinet, never extends into walking lane.
    box(col,data,"正面金属面板",metalwarm,-.09,-2.237,1.177,1.60,.024,2.17)
    box(col,data,"可见书窗银框",silver,.255,-2.257,1.50,.82,.016,1.03)
    box(col,data,"可见书窗暗面",glazed,.255,-2.27,1.50,.74,.013,.95)
    for j,z in enumerate((1.20,1.41,1.62,1.83),1):
        box(col,data,f"书窗暗横格{j}",seam,.255,-2.278,z,.73,.007,.012)
    box(col,data,"操作区台面",metalwarm,-.55,-2.272,1.28,.38,.045,.67)
    box(col,data,"操作显示屏银框",silver,-.55,-2.30,1.43,.27,.018,.34)
    box(col,data,"操作显示屏暗面",ink,-.55,-2.312,1.43,.225,.008,.285)
    box(col,data,"操作区窄槽",ink,-.55,-2.30,1.10,.18,.009,.028)
    # Under the retained roof: transverse members in the photo; intentionally land on old longitudinal members.
    for j,y in enumerate((-1.46,-2.2,-2.94),1):
        box(col,data,f"棚下横梁{j}",wood,0,y,3.035,2.72,.118,.105)
    box(col,data,"入口标识支承梁",dark,0,-3.33,2.90,2.18,.14,.20)
    c,u,v=frame(data)
    pose=basis(local(data,0,-3.403,2.90),u)
    font=bpy.data.fonts.load(str(Path(__file__).with_name("StaffLibrarySign.otf")),check_existing=True)
    if not font.packed_file:font.pack()
    sign=text(col,PREFIX+"红色名称（活字）",LABEL,font,red,pose,.18,0,0,0,maxw=1.98)
    sign["文字依据"]="校方公开设施名称；底照红字模糊，不作为原牌逐字识读。"
    for o in col.objects:
        o["模型依据"]="校方094/f、095/l；尺寸以原柜体局部估配"
        mat=o.matrix_world.copy();o.parent=root;o.matrix_world=mat
    bpy.context.view_layer.update()
    return check(scene,data)
def check(scene,data):
    col=scene.collection.children[GROUP]
    names={o.name for o in col.objects}
    root,=[o for o in scene.objects if o.get("档案编号")=="B022"]
    assert len(names)==20,len(names)
    # An independently evidence-backed rigid lift may be present after
    # the original library build. Verify the exact common correction,
    # then retain all original local bounds relative to the lifted base.
    mark="自助图书馆平台垂直修正 m"
    group=scene.collection.children.get("B022自助图书馆 · 实景共用台基")
    dz=.10 if group and not group.hide_viewport else 0.
    assert all(abs(o.get(mark,0.)-dz)<1e-7 for o in col.objects)
    for o in col.objects:
        assert o.parent==root and not o.hide_render and not o.hide_viewport
        if o.type=="MESH":
            b=bmesh.new();b.from_mesh(o.data)
            assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0,o.name
            b.free()
            c,u,v=frame(data)
            coords=[o.matrix_world@p.co-c-Vector((0,0,dz)) for p in o.data.vertices]
            assert min(q.z for q in coords)>=(-1e-6 if dz else 0) and max(q.z for q in coords)<=3.11,o.name
            assert min(q.dot(u) for q in coords)>=-1.49 and max(q.dot(u) for q in coords)<=1.49,o.name
            assert min(q.dot(v) for q in coords)>=-3.41 and max(q.dot(v) for q in coords)<=-.98,o.name
    f,=[o for o in col.objects if o.type=="FONT"]
    assert f.data.body==LABEL and f.data.font.packed_file
    dg=bpy.context.evaluated_depsgraph_get()
    # Traces from close positions within the clear approach: actual front glass, screen, side dark window.
    probes=[((.255,-3.0,1.5),(0,1,0),"可见书窗暗面"),((-.55,-3.0,1.43),(0,1,0),"操作显示屏暗面"),((1.04,-1.79,1.41),(-1,0,0),"北端设备窗暗面")]
    c,u,v=frame(data);n=0
    for (x,y,z),(i,j,k),label in probes:
        p=local(data,x,y,z+dz);d=u*i+v*j+Vector((0,0,k))
        ok,hit,normal,idx,obj,_=scene.ray_cast(dg,p,d,distance=1.0)
        assert ok and obj.name==PREFIX+label,(label,obj.name if ok else None)
        n+=1
    # Preserve actual old walking strip and old door path.
    for x,y in ((34,262.6),(35,262.6),(33.8,273.1),(35.2,275.2)):
        ok,hit,norm,idx,obj,_=scene.ray_cast(dg,Vector((x,y,.7)),Vector((0,0,-1)),distance=.9)
        assert ok and obj.name not in names,(x,y,obj.name if ok else None)
    return {"objects":len(names),"mesh_solids":len(names)-1,"editable_title":1,"visible_surface_probes":n,"old_route_probes":4}
