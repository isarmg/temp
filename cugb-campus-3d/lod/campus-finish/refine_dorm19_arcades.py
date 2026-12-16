"""B012: retain archived raw volume and restore the two visible public pass-throughs."""
from __future__ import annotations
import hashlib
import struct
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCOPE="23b · 学19楼 · 东西侧有柱架空"
ROOT_CODE="B012"
ROOT_OSM="w244249222"
PANO_PATH="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
EVIDENCE=tuple(PANO_PATH+f"{p}/imgs/mobile_{t}.jpg" for p,t in
               ((63820795,"l"),(63820795,"f"),(63820794,"b"),(63820797,"f"),(63820807,"r")))
# 076 cubeface/heading fit against the two fixed inward courtyard corners.
# Outer offsets, column depth, net height and pitches are visual estimates, not a survey.
WEST=(145.65,171.30,287.15,298.20,293.22,(147.57,157.94,168.94))
EAST=(204.70,229.00,288.70,298.94,294.24,(207.04,217.18,227.13))
SIDES={"西":WEST,"东":EAST}
TOP={"西":5.05,"东":4.80}
SITED_WEST_WALL="学19南门 B 层侧梯 · 西 · 西井接翼橙墙"
GROUND=-.027
VIEWS={
    "dorm19-west-arcade":("学19楼 · 从南庭朝西侧柱间通透", (188.0,286.6,1.65),(167.0,293.1,2.9),29),
    "dorm19-east-arcade":("学19楼 · 从南庭朝东侧柱间通透", (187.5,286.2,1.65),(208.0,294.0,2.8),29),
}

def root_of(scene):
    root,=[o for o in scene.objects if o.get("档案编号")==ROOT_CODE and o.get("地图ID")==ROOT_OSM]
    return root

def geometry_signature(o):
    p=bytearray()
    for v in o.data.vertices:p.extend(struct.pack("<fff",*v.co))
    for f in o.data.polygons:
        p.extend(struct.pack("<h",len(f.vertices)))
        p.extend(struct.pack("<"+"i"*len(f.vertices),*f.vertices))
    return hashlib.sha256(p).hexdigest()

def box(collection,name,boxes,material=None):
    v=[];f=[]
    for xa,xb,ya,yb,za,zb in boxes:
        o=len(v)
        v.extend((x,y,z) for z in (za,zb) for x,y in ((xa,ya),(xb,ya),(xb,yb),(xa,yb)))
        f.extend(tuple(o+j for j in i) for i in ((3,2,1,0),(4,5,6,7),(0,1,5,4),
                  (1,2,6,5),(2,3,7,6),(3,0,4,7)))
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f);m.update()
    ob=bpy.data.objects.new(name,m);collection.objects.link(ob)
    if material is not None:m.materials.append(material)
    return ob

def add_difference(o,cutter,label):
    b=o.modifiers.new("B012 "+label+" · 可逆架空","BOOLEAN")
    b.object=cutter
    b.solver="EXACT"
    b.operation="DIFFERENCE"
    return b

def bounds(o):
    return list(zip(*[o.matrix_world@Vector(v) for v in o.bound_box]))

def box_overlaps(o,shape,top):
    b=bounds(o)
    return all(min(q)<h and max(q)>l for q,l,h in
               zip(b,(shape[0],shape[2],-.24),(shape[1],shape[3],top)))

def mask_archived_windows(o):
    masks=[]
    above=set()
    for p in o.data.polygons:
        vs=[o.matrix_world@o.data.vertices[j].co for j in p.vertices]
        if any(all(x0<v.x<x1 for v in vs) and max(v.y for v in vs)>ya and min(v.y for v in vs)<yb
               and min(v.z for v in vs)<TOP[side] and max(v.z for v in vs)<6.30
               for side,(x0,x1,ya,yb,_,_) in SIDES.items()):
            masks.extend(p.vertices)
        if max(v.z for v in vs)>=6.30:above.update(p.vertices)
    assert not above.intersection(masks)
    if masks:
        g=o.vertex_groups.new(name="B012 · 架空跨移开示意窗")
        g.add(sorted(set(masks)),1.0,"REPLACE")
        m=o.modifiers.new("B012 · 不在柱间显示示意窗","MASK")
        m.vertex_group=g.name
        m.invert_vertex_group=True
    return len(masks)//4

def mask_low_bay_components(ob,shape,top):
    coords=[ob.matrix_world@v.co for v in ob.data.vertices]
    neighbor=[[] for _ in coords]
    for e in ob.data.edges:
        i,j=e.vertices;neighbor[i].append(j);neighbor[j].append(i)
    pending=set(range(len(coords)));remove=[]
    x0,x1,y0,y1,_,_=shape
    while pending:
        a=pending.pop(); connected=[a]; queue=[a]
        while queue:
            for b in neighbor[queue.pop()]:
                if b in pending:
                    pending.remove(b);connected.append(b);queue.append(b)
        x,y,z=zip(*(coords[i] for i in connected))
        if min(x)<x1 and max(x)>x0 and min(y)<y1 and max(y)>y0 and min(z)<top+.10 and max(z)<6.30:
            remove.extend(connected)
    if remove:
        g=ob.vertex_groups.new(name="B012 · 架空跨原假窗")
        g.add(remove,1.0,"REPLACE")
        m=ob.modifiers.new("B012 · 不保留架空跨的假窗条","MASK")
        m.vertex_group=g.name;m.invert_vertex_group=True
    return len(remove)

def attach(o,root):
    # Procedural mesh is written in global coordinates; keep them when parenting.
    o.parent=root
    o.matrix_parent_inverse=root.matrix_world.inverted()

def apply_dorm19_arcades(scene,parent,data=None):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("学19楼架空已存在")
    root=root_of(scene)
    if data is not None:
        row,=[b for b in data["buildings"] if b["key"]==ROOT_OSM]
        assert row["archive_code"]==ROOT_CODE and len(row["polygon"][0])==12
    scene.view_layers[0].update()
    col=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(col)
    col["依据"]="用户现场指正+校方 076/l、076/f、075/b 和 078/f；两条下部贯通柱廊。088/r 保留相邻围合段。"
    col["原体量签名"]=geometry_signature(root)
    col["精度边界"]="开口高、外侧偏移、柱网和空深是视觉估设。只确认一处连续明洞，未认定实际楼层口径或开洞多层。"
    col["证据链接"]="\n".join(EVIDENCE)
    hidden=0
    warm=bpy.data.materials.new("学19 · 柱廊暖橙方柱")
    warm.diffuse_color=(.44,.23,.117,1)
    warm.use_nodes=True
    p=warm.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=warm.diffuse_color
    p.inputs["Roughness"].default_value=.83
    old_children=list(root.children)
    for side,shape in SIDES.items():
        x0,x1,y0,y1,cy,cx=shape
        top=TOP[side]
        cutter=box(col,f"B012 · 架空 {side} · 隐藏刀体",[(x0,x1,y0,y1,-.245,top)])
        cutter.display_type="WIRE";cutter.hide_render=True;cutter.hide_set(True,view_layer=scene.view_layers[0])
        cutter["作用"]="可编辑差集刀体；重新开洞时保留原档案体量"
        attach(cutter,root)
        add_difference(root,cutter,f"{side}侧真实贯通")
        expected=f"B012 · 南庭外观板块 {8 if side=='西' else 6}"
        for ob in old_children:
            if ob.type!="MESH" or not any(c.name==expected for c in ob.users_collection):
                continue
            if not box_overlaps(ob,shape,top):continue
            if ob.name.startswith(("红砖整面","底座深灰横段","层间浅色窄线")) or "红砖暗背" in ob.name:
                add_difference(ob,cutter,side+"侧保留洞上原砖墙")
            else:
                hidden+=mask_low_bay_components(ob,shape,top)
        batt=box(col,f"B012 · 架空 {side} · 裸方柱",
                 [(x-.46,x+.46,cy-.48,cy+.48,GROUND,top+.072) for x in cx],warm)
        attach(batt,root)
        # The ceiling is the exact cut slab underside, not a new false overhang or floor plate.
    old=next(o for o in old_children if "示意门窗" in o.name)
    col["仅遮罩柱间旧示意窗面数"]=mask_archived_windows(old)
    col["局部旧窗栏遮罩顶点"]=hidden
    root["东西侧架空"]="按076双向、075与078局部：保留两端与中央，仅两段有柱的地面明洞。"
    return col

def _surface(o,deps):
    q=o.evaluated_get(deps)
    m=q.to_mesh()
    try:
        if not m.polygons:return None
        return BVHTree.FromPolygons([q.matrix_world@v.co for v in m.vertices],
                 [tuple(p.vertices) for p in m.polygons],all_triangles=False,epsilon=0)
    finally:q.to_mesh_clear()

def check_dorm19_arcades(scene,data=None):
    view=scene.view_layers[0]
    view.update()
    deps=view.depsgraph
    col=bpy.data.collections[SCOPE]
    root=root_of(scene)
    assert geometry_signature(root)==col["原体量签名"]
    if data is not None:
        r,=[b for b in data["buildings"] if b["key"]==ROOT_OSM]
        vs={tuple(round(s,3) for s in (root.matrix_world@v.co)[:2]) for v in root.data.vertices}
        assert vs=={tuple(round(s,3) for s in q) for q in r["polygon"][0]}
    assert len(col.objects)==4 and sum(m.type=="BOOLEAN" and m.object is not None and col.objects.get(m.object.name)==m.object for m in root.modifiers)==2
    index={}
    for o in [root,*root.children]:
        if o.hide_render or o.hide_viewport or o.type!="MESH":continue
        bvh=_surface(o,deps)
        if bvh:index[o.name]=bvh
    grounds=_surface(scene.objects["OSM 校园地表"],deps)
    def cast(a,b,which=None):
        ray=Vector(b)-Vector(a)
        for key,tree in index.items():
            if which and key not in which:continue
            if tree.ray_cast(a,ray.normalized(),ray.length)[0] is not None: return key
        return None
    confirmed_field_wall=SITED_WEST_WALL if SITED_WEST_WALL in index else None
    passages=[];columns=[];known_west_corner_probes=0
    for side,(x0,x1,y0,y1,cy,cx) in SIDES.items():
        top=TOP[side]
        ys=(y0+.34,y0+1.12,(y0+cy)/2,(cy+y1)/2,y1-.34)
        if side=="西" and confirmed_field_wall:
            # Recent on-site photos prove a solid orange wall in the
            # innermost strip formerly modeled and checked as open. Check
            # that local closure explicitly, then measure both retained lanes.
            for y in ys[-2:]:
                for z in (.22,1.20,2.30,top-.18):
                    a,b=(x0,y,z),(x1,y,z)
                    assert cast(a,b,{confirmed_field_wall})==confirmed_field_wall
                    assert cast(b,a,{confirmed_field_wall})==confirmed_field_wall
                    known_west_corner_probes+=2
            ys=(*ys[:3],cy-1.155,cy+.824)
        for y in ys:
            for z in (.22,1.20,2.30,top-.18):
                a,b=(x0,y,z),(x1,y,z)
                assert not cast(a,b),(side,a,b,cast(a,b))
                assert not cast(b,a),(side,b,a,cast(b,a))
                passages.append((side,y,z))
        for x in cx:
            name=f"B012 · 架空 {side} · 裸方柱"
            for z in (.25,1.25,top-.18):
                assert cast((x-.70,cy,z),(x+.70,cy,z),{name})==name
            p=index[name].ray_cast((x,cy,.04),(0,0,-1),.20)[0]
            ground=grounds.ray_cast((x,cy,.28),(0,0,-1),.40)[0]
            assert p is not None and ground is not None and p.z<ground.z<.03,(side,x,p,ground)
            for z in (top+.10,10.0,30.0,44.0):
                assert cast((x0,y0+1.04,z),(x1,y0+1.04,z),{root.name})==root.name,(side,z)
            columns.append((side,x))
        for y in (y0-.45,y1+.45,315.5):
            assert cast((x0,y,1.2),(x1,y,1.2),{root.name})==root.name,(side,y)
    assert cast((182.3,295,1.7),(182.3,311,1.7),{root.name})==root.name
    return dict(raw_footprint_vertices=len(root.data.vertices)//2, bidirectional_clear_rays=2*len(passages),
                column_contacts=len(columns),closed_end_and_central_control_probes=7,
                archived_windows_masked=col["仅遮罩柱间旧示意窗面数"],clearance_m=TOP,
                west_documented_closed_corner_probes=known_west_corner_probes)
