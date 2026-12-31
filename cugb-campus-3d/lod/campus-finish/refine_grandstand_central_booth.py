"""B095 central framed enclosure, observed in 2023 and two 2026 events."""
import bpy
import bmesh
from mathutils import Vector
from refine_grandstand import CODE, KEY, GROUP as STAND_GROUP
from refine_grandstand_north_stair import footprint

GROUP = "B095 · 中央看台玻璃围合"
SOURCE = "https://www.cugb.edu.cn/u/cms/www/202304/21203608nt0w.jpg ; https://www.cugb.edu.cn/u/cms/www/202611/01143452m4f7.jpg ; https://sgit.cugb.edu.cn/upload/resources/image/2026/09/04/313869.jpg?r=1788499931403"
FRONT, REAR = -9.10, -11.25
WIDTH = 3.25
BASE, FLOOR, TOP = 5.10, 5.80, 8.30
PLINTH = "B095 中央围合 · 深灰台座"
ROOF = "B095 中央围合 · 薄顶"
BACK = "B095 中央围合 · 灰后壁"
FRAME = "B095 中央围合 · 浅色金属分格"
GLASS = "B095 中央围合 · 青灰玻璃"
SHADOW = "B095 中央围合 · 台座深色面板"
SEAT = "分区独立低靠翻边座 · 中区浅红翻边独立座"
RAIL = "分区扶手"

def _bounds(axis, ob, vs):
    pts=[ob.matrix_world @ v.co-axis.a for v in vs]
    us=[p.dot(axis.v) for p in pts]; ds=[p.dot(axis.n) for p in pts]
    zs=[p.z for p in pts]
    return (min(us),max(us),min(ds),max(ds),min(zs),max(zs))

def _components(bm):
    remain=set(bm.verts)
    while remain:
        v=remain.pop(); stack=[v]; vs=[v]
        while stack:
            q=stack.pop()
            for e in q.link_edges:
                r=e.other_vert(q)
                if r in remain:
                    remain.remove(r);stack.append(r);vs.append(r)
        yield vs

def _overlap(axis, bounds):
    u0,u1,d0,d1,z0,z1=bounds
    c=axis.w/2
    return (u1>c-WIDTH/2-.025 and u0<c+WIDTH/2+.025 and
            d1>REAR-.025 and d0<FRONT+.025 and z1>BASE-.025 and z0<TOP)

def _trim(axis, ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    cut=[]
    for vs in _components(bm):
        if _overlap(axis,_bounds(axis,ob,vs)):
            cut.append(vs)
    if cut:
        bmesh.ops.delete(bm,geom=[v for vs in cut for v in vs],context="VERTS")
        bm.to_mesh(ob.data);ob.data.update()
    bm.free()
    return len(cut)

def _material(name,rgba,rough,metal=0.0):
    m=bpy.data.materials.new(name);m.diffuse_color=rgba;m.use_nodes=True
    shader=m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=rgba
    shader.inputs["Roughness"].default_value=rough
    shader.inputs["Metallic"].default_value=metal
    return m

def apply(scene, parent, data):
    from build_east_gate import Batches
    axis=footprint(data); c=axis.w/2
    root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    stand=bpy.data.collections[STAND_GROUP]
    assert not bpy.data.collections.get(GROUP)
    old={o.name:o for o in stand.all_objects}
    group=bpy.data.collections.new(GROUP);parent.children.link(group)
    group["时相与证据"]=SOURCE
    group["范围"]="三期图证中央玻璃围合，不假定房间用途或内部；宽深标高为基于看台尺寸的视觉估设。"
    for name in (SEAT,RAIL):
        ob=old[name]; group[("removed_seat_parts" if name==SEAT else "removed_rail_parts")]=_trim(axis,ob)
    m={
        "dark":_material("中央围合深灰",(.22,.23,.24,1),.78),
        "light":_material("中央围合浅灰铝框",(.61,.63,.62,1),.44,.28),
        "glass":_material("中央围合青灰玻璃",(.17,.25,.27,1),.24,.20),
        "shadow":_material("中央围合底板暗灰",(.07,.08,.08,1),.81),
    }
    g=Batches(group)
    def box(name,key,u,d,z,dx,dy,dz):
        axis.box(g,name,m[key],c+u,d,z,dx,dy,dz)
    mid=(FRONT+REAR)/2;depth=FRONT-REAR;half=WIDTH/2;zmid=(FLOOR+TOP)/2
    box(PLINTH,"dark",0,mid,(BASE+FLOOR)/2,WIDTH,depth,FLOOR-BASE)
    box(SHADOW,"shadow",0,FRONT+.012,BASE+.22,WIDTH*.58,.024,.31)
    box(ROOF,"light",0,mid,TOP-.034,WIDTH,depth,.068)
    box(BACK,"dark",0,REAR+.045,zmid,WIDTH-.10,.09,TOP-FLOOR-.12)
    # Glazed front three vertical bays, outer narrower than centre.
    ux=(-half,-1.10,1.10,half)
    zz=(FLOOR+.06,FLOOR+.68,TOP-.07)
    for i in range(3):
        for j in range(2):
            a,b=ux[i:i+2];z0,z1=zz[j:j+2]
            box(GLASS,"glass",(a+b)/2,FRONT-.038,(z0+z1)/2,b-a-.055,.029,z1-z0-.052)
    for u in ux:
        box(FRAME,"light",u,FRONT-.029,zmid,.052,.084,TOP-FLOOR-.045)
    for z in zz:
        box(FRAME,"light",0,FRONT-.025,z,WIDTH,.085,.052)
    # Visible side surfaces: two vertically separated glazed panels.
    for side in (-1,1):
        for y0,y1 in ((REAR+.06,mid),(mid,FRONT-.06)):
            for z0,z1 in zip(zz[:-1],zz[1:]):
                box(GLASS,"glass",side*(half-.038),(y0+y1)/2,(z0+z1)/2,.029,y1-y0-.055,z1-z0-.052)
        for d in (REAR+.045,mid,FRONT-.045):
            box(FRAME,"light",side*(half-.025),d,zmid,.084,.052,TOP-FLOOR-.045)
        for z in zz:
            box(FRAME,"light",side*(half-.025),mid,z,.084,depth,.052)
    for ob in g.flush():
        mesh=bmesh.new();mesh.from_mesh(ob.data);bmesh.ops.recalc_face_normals(mesh,faces=mesh.faces);mesh.to_mesh(ob.data);mesh.free()
        mx=ob.matrix_world.copy();ob.parent=root;ob.matrix_parent_inverse=root.matrix_world.inverted();ob.matrix_world=mx
    bpy.context.view_layer.update()
    return group

def check(scene,data):
    axis=footprint(data);c=axis.w/2;group=bpy.data.collections[GROUP]
    root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    objs={o.name:o for o in group.objects}
    assert set(objs)=={PLINTH,ROOF,BACK,FRAME,GLASS,SHADOW}
    assert group["时相与证据"]==SOURCE
    for o in objs.values():
        assert o.parent==root and not o.hide_render and not o.library
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
    stand=bpy.data.collections[STAND_GROUP];old={o.name:o for o in stand.all_objects}
    cut=0
    for name in (SEAT,RAIL):
        count=group[("removed_seat_parts" if name==SEAT else "removed_rail_parts")];assert 0<count<70;cut+=count
        bm=bmesh.new();bm.from_mesh(old[name].data)
        assert all(not _overlap(axis,_bounds(axis,old[name],vs)) for vs in _components(bm));bm.free()
    graph=bpy.context.evaluated_depsgraph_get()
    # Frontal rays hit real glass within all six visible cells; clearance from canopy.
    n=0
    for u in (-1.35,0,1.35):
        for z in (FLOOR+.34,FLOOR+1.3):
            origin=axis.p(c+u,FRONT+.20,z)
            hit,loc,_,_,obj,_=scene.ray_cast(graph,origin,-axis.n,distance=.4)
            assert hit and obj==objs[GLASS],(u,z,obj.name if obj else None)
            n+=1
    for u in (-1.35,0,1.35):
        for d in (REAR+.1,(REAR+FRONT)/2,FRONT-.1):
            origin=axis.p(c+u,d,TOP+.03)
            hit,loc,_,_,obj,_=scene.ray_cast(graph,origin,Vector((0,0,-1)),distance=.10)
            assert hit and obj==objs[ROOF],(u,d,obj.name if obj else None)
            # The existing roof/canopy must remain above the new object.
            hit,loc,_,_,obj,_=scene.ray_cast(graph,origin,Vector((0,0,1)),distance=4)
            assert hit and loc.z>TOP+.04,(u,d,loc,obj.name if obj else None)
            n+=1
    return {"editable_meshes":len(objs),"localized_old_components_removed":cut,"geometry_probes":n}
