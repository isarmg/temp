"""B017 high wall: use the current shield, not the older panorama's round mark."""
import bpy
from mathutils import Matrix, Vector

from campus_crest import add_crest, OFFICIAL
from refine_yifu_roundel import axes
from refine_east_signs import circle, metal

MARK="B017 · 现行高墙盾徽"
WIDTH=4.46
HEIGHT_OF_BAY=6.37
WIDTH_OF_BAY=4.70
PROJECTION=.112
PHOTO="https://www.cugb.edu.cn/xyfg2/39103.jhtml"
CURRENT_PHOTO="https://www.cugb.edu.cn/u/cms/www/202511/27191336u13y.jpg"

def glass_bars(col,pose,material):
    verts=[];faces=[]
    def bar(x,y,w,h):
        k=len(verts)
        verts.extend((a,b,z) for z in (.003,.046) for a,b in
                     ((x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)))
        faces.extend(tuple(k+i for i in ring) for ring in
                     ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    for x in (-2.31,-1.55,-.77,0,.77,1.55,2.31):
        bar(x,0,.051,6.25)
    for y in (-3.125,3.125):
        bar(0,y,4.67,.072)
    mesh=bpy.data.meshes.new("逸夫高墙 · 玻璃格框")
    mesh.from_pydata(verts,[],faces);mesh.update();mesh.materials.append(material)
    ob=bpy.data.objects.new(mesh.name,mesh);col.objects.link(ob);ob.matrix_world=pose
    return ob


def apply_yifu_current_crest(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B017" and o.get("地图ID")=="w244249228"]
    assert bpy.data.collections.get(MARK) is None
    old=[o for o in root.children if "仅示意环形" in o.name or "圆徽折线简化" in o.name]
    backing,=[o for o in root.children if "圆徽背板" in o.name]
    assert len(old)==5 and all(o.type=="MESH" and o.get("立面归属")=="B017" for o in old)
    center,tangent,normal=axes(layers);up=Vector((0,0,1))
    pose=Matrix((tangent,up,normal)).transposed().to_4x4()
    pose.translation=center+normal*.002
    plate=bpy.data.collections.new(MARK);parent.children.link(plate)
    plate["现况"]="采用新版 U 形校徽（2026-12-15 现场状况校正）。"
    plate["旧像用途"]="早期校方照片仅用于同一面高墙的朝向及原坐标锚点，不证明现状徽形。"
    plate["尺寸与安装"]="据校方春景原照校配玻璃格框、蓝紫盾徽、白纹银边；宽4.46米及凸出量为估设，不是实测。"
    plate["现行官方原照"]=CURRENT_PHOTO
    plate["历史场照"]=PHOTO
    plate["标准形状"]=OFFICIAL
    glazing=metal("逸夫高墙 · 反光的灰蓝玻璃",(.070,.141,.202),.38,.23)
    lines=metal("逸夫高墙 · 深灰窄窗框",(.092,.105,.119),.59,.40)
    blue=metal("逸夫高墙 · 蓝紫烤漆盾面",(.043,.027,.309),.24,.36)
    pale=metal("逸夫高墙 · 浅色铭纹",(.86,.89,.90),.14,.45)
    silver=metal("逸夫高墙 · 淡银色徽缘",(.46,.52,.56),.65,.37)
    # The original rectangular place-holder occupies the correct bay but used
    # stone. The detail photo shows glazing with fine upright frames behind the crest.
    backing.data.materials.clear()
    backing.data.materials.append(glazing)
    backing.name="B017 · 高墙校徽后方玻璃开间"
    bars=glass_bars(plate,pose,lines)
    face_pose=pose@Matrix.Translation((0,0,PROJECTION))
    ink,paper=add_crest(plate,"逸夫南高墙 · 新版校徽",face_pose,WIDTH,blue,pale,layer_gap=.000035)
    rim_mesh=ink.data.copy()
    rim_mesh.name="逸夫高墙 · 银边"
    rim_mesh.materials.clear();rim_mesh.materials.append(silver)
    for v in rim_mesh.vertices:
        v.co.x*=1.010;v.co.y*=1.010
    rim=bpy.data.objects.new(rim_mesh.name,rim_mesh);plate.objects.link(rim)
    rim.matrix_world=pose@Matrix.Translation((0,0,PROJECTION-.012))
    # The photo shows the white globe face is solid, not transparent.
    # Normalized centre/radius of the official globe on the source PDF page.
    globe=circle(plate,"逸夫新版高墙校徽 · 白色地球面",pale,pose,.00022*WIDTH,
                 -.02709*WIDTH,.3185*WIDTH,PROJECTION-.026,.008)
    fresh=(ink,paper,rim,bars,globe)
    bpy.context.view_layer.update()
    inv=root.matrix_world.inverted()
    for o in fresh:
        w=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=w
        o["立面归属"]="B017"
    for o in old:
        mesh=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
    scene["逸夫楼 · 两处南门"]+=len(fresh)-len(old)
    assert backing in root.children
    return plate


def check_yifu_current_crest(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B017"]
    plate=bpy.data.collections[MARK]
    parts=list(plate.objects);obs=[o for o in parts if "新版校徽" in o.name]
    assert len(parts)==5 and len(obs)==2
    assert plate["现行官方原照"]==CURRENT_PHOTO
    assert not any("仅示意环形" in o.name or "圆徽折线简化" in o.name or
                   o.get("B017 旧圆校徽模型") for o in root.children)
    assert len(obs)==2 and all(o.parent==root and o.type=="MESH" and not o.library and
           not o.hide_viewport and not o.hide_render and not o.animation_data for o in obs)
    assert len({m for o in obs for m in o.data.materials})==2
    center,u,n=axes(layers)
    assert n.y<-.99 and all((o.matrix_world.translation-center-n*(PROJECTION+.002)).length<.002 for o in obs)
    assert all(o.matrix_world.to_3x3().col[2].normalized().dot(n)>.999 for o in obs)
    def q(o,p):
        wp=o.matrix_world@p-center
        return wp.dot(u),wp.z,wp.dot(n)
    coords=[q(o,v.co) for o in obs for v in o.data.vertices]
    w=max(x for x,y,d in coords)-min(x for x,y,d in coords)
    h=max(y for x,y,d in coords)-min(y for x,y,d in coords)
    assert abs(w-WIDTH)<.015 and 1.015<h/w<1.04
    assert .112<min(c[2] for c in coords) and max(c[2] for c in coords)<.117
    wall,=[o for o in root.children if "高墙校徽后方玻璃开间" in o.name]
    dg=bpy.context.evaluated_depsgraph_get()
    eye=center+n*31+Vector((0,0,-12))
    good=0
    for i,j in ((False,False),(False,True),(True,False),(True,True)):
        candidates=[]
        for o in obs:
            for p in o.data.polygons:
                x,y,_=q(o,p.center)
                if (x>0,y>0)==(i,j):
                    candidates.append((p.area,o.matrix_world@p.center))
        for _,dest in sorted(candidates,key=lambda v:v[0],reverse=True)[:20]:
            d=dest-eye
            hit,_,_,_,obj,_=scene.ray_cast(dg,eye,d.normalized(),distance=d.length+.05)
            if hit and obj in obs:good+=1;break
    assert good==4,good
    # Original wall plate remains attached; probe outside the shield margins.
    for x in (-2.14,2.14):
        p=center+u*x+Vector((0,0,2.77))+n*.18
        hit,loc,_,_,obj,_=scene.ray_cast(dg,p,-n,distance=.21)
        assert hit and obj==wall and abs((loc-center).dot(n))<.004
    globe,=[o for o in parts if "白色地球面" in o.name]
    # In two intentionally open areas of the core geometry the camera must see
    # the white face, not the glazing or mullions behind it.
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons([o.matrix_world@v.co for o in [globe] for v in o.data.vertices],
                               [tuple(f.vertices) for f in globe.data.polygons])
    for x,z in ((-.43,-.25),(.52,.26),(.25,-.62)):
        point=center+u*x+Vector((0,0,z))+n*.18
        loc,*_=tree.ray_cast(point,-n,.16)
        assert loc is not None and .08<(loc-center).dot(n)<.11
    return {"white_core_geometry":True,"native_parts":len(parts),"four_visible_zones":good,"existing_mount_probes":2,
            "visual_width_m":round(w,2),"current_U_shield":True}
