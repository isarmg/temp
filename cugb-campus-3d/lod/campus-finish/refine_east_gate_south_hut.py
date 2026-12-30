"""Single low external volume south of East Gate, visible on 2026-01-11 imagery.
Historic panorama informs overall colour and proportions only. No function inferred.
"""
import bpy
from mathutils import Vector
from southwing_north_garden import RING as GARDEN

COL='东门南翼 · 实证浅色低小房'
MARK='东门南侧20260111屋顶定位'
X0,X1,Y0,Y1=515.36,519.94,-17.17,-10.67
BASE,DECK,UPPER,ROOF=-.045,.12,2.30,3.06
PHOTO='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820780/imgs/mobile_b.jpg'
ORTHO='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198506/431586'
META='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/identify?f=pjson&geometry=116.34670615196228%2C39.98856554894256&geometryType=esriGeometryPoint&sr=4326&layers=all&tolerance=2&mapExtent=116.34570615196228%2C39.98756554894256%2C116.34770615196229%2C39.98956554894256&imageDisplay=512%2C512%2C96&returnGeometry=false'
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))


def rectangle(s,t,u,v):return ((s,u),(t,u),(t,v),(s,v))


def ground_probe(scene):
    # Native evaluated-scene rays avoid copying every campus mesh into another
    # BVH (large tree batches). Temporarily hide only this addition, restoring
    # the view-layer state even when a ground probe fails.
    layer=scene.view_layers[0]
    own=[(o,o.hide_get(view_layer=layer)) for o in scene.objects if o.get(MARK)]
    try:
        for o,_ in own:o.hide_set(True,view_layer=layer)
        layer.update()
        with bpy.context.temp_override(scene=scene,view_layer=layer):
            dep=bpy.context.evaluated_depsgraph_get();levels=[]
            for x in (X0+.22,(X0+X1)/2,X1-.22):
                for y in (Y0+.22,(Y0+Y1)/2,Y1-.22):
                    hit,loc,_,_,obj,_=scene.ray_cast(dep,Vector((x,y,.26)),Vector((0,0,-1)),distance=.40)
                    assert hit and -.1<loc.z<.20 and not obj.get(MARK),(x,y,loc,obj)
                    levels.append(loc.z)
            return levels
    finally:
        for o,was in own:o.hide_set(was,view_layer=layer)
        layer.update()

def apply_east_gate_south_hut(scene,parent):
    if any(q.name==COL for q in scene.collection.children_recursive):return check_east_gate_south_hut(scene)
    levels=ground_probe(scene)
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col['现行脚印']=ORTHO+'；采集元数据 '+META
    col['实景外观依据']=PHOTO+'；早期全景只支持低矮平檐浅色体量与可见深色玻璃侧面。'
    col['限制']='2026-01-11 Vantor WV02，原始分辨率0.5m；现行影像确认屋顶，不确认窗格、用途或旧立面是否更新。'
    col['估配尺寸']='屋顶4.58×6.50m，整体约3.06m高，原位视觉拟合；四面无文字，不建内部。'
    ground=min(levels)-.025
    def mat(name,colr,rough):
        m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*colr,1);m.use_nodes=True
        p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough
        return m
    palette={'cream':mat('东门低房 · 浅米外皮',(.67,.64,.55),.8),'top':mat('东门低房 · 淡灰屋面',(.72,.72,.67),.86),'dark':mat('东门低房 · 深灰玻璃外观',(.10,.15,.16),.3),'stone':mat('东门低房 · 暖灰脚边',(.34,.35,.32),.85)}
    def box(name,key,a,b,c,d,z0,z1):
        assert a<b and c<d and z0<z1
        v=[(x,y,z) for z in (z0,z1) for x,y in rectangle(a,b,c,d)]
        name='东门南低房 · '+name
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],CUBE);mesh.update();mesh.materials.append(palette[key])
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o[MARK]=True
        return o
    a,b,c,d=X0+.16,X1-.16,Y0+.16,Y1-.16
    box('落地浅灰基座','stone',a,b,c,d,ground,DECK)
    # Plain rear and returns, no guessed windows. West side old photo shows
    # dark glazed broad zone; low LOD expresses it without a door schedule.
    box('未核内侧实体','cream',a+.23,b,c,d,DECK,UPPER)
    box('西侧南实墙','cream',a,a+.23,c,c+.37,DECK,UPPER)
    box('西侧北实墙','cream',a,a+.23,d-1.06,d,DECK,UPPER)
    box('西侧低实墙','cream',a,a+.23,c+.37,d-1.06,DECK,.41)
    box('西侧深灰外观面','dark',a+.075,a+.17,c+.37,d-1.06,.41,UPPER)
    box('浅米连续宽檐肩','cream',X0+.035,X1-.035,Y0+.035,Y1-.035,UPPER,ROOF-.12)
    box('封闭平屋顶','top',X0,X1,Y0,Y1,ROOF-.12,ROOF)
    return check_east_gate_south_hut(scene)


def check_east_gate_south_hut(scene):
    col=bpy.data.collections[COL];obs=list(col.objects)
    assert len(obs)==8 and all(o.type=='MESH' and o.get(MARK) and not o.hide_render for o in obs)
    # The established stone platform ends no further south than y=-9.6;
    # the real B104 open-garden mesh begins south of y=-19.98.
    assert Y1<-9.6 and Y0>max(y for x,y in GARDEN)
    pts=[o.matrix_world@p.co for o in obs for p in o.data.vertices]
    assert abs(min(v.x for v in pts)-X0)<.002 and abs(max(v.x for v in pts)-X1)<.002
    assert abs(min(v.y for v in pts)-Y0)<.002 and abs(max(v.y for v in pts)-Y1)<.002
    assert abs(max(v.z for v in pts)-ROOF)<.002
    ground=ground_probe(scene)
    assert min(v.z for v in pts)<min(ground)
    return {'low_structure':1,'editable_meshes':len(obs),'ground_probes':len(ground),'roof_size_m':[round(X1-X0,2),round(Y1-Y0,2)],'B104_open_garden_clearance_m':round(Y0-max(y for x,y in GARDEN),2)}
