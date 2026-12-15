"""Complete the frame removals above B012's existing real openings; no new massing."""
import bpy
from mathutils import Vector
from refine_dorm19_arcades import SIDES,TOP,attach,check_dorm19_arcades,root_of,_surface

SCOPE="23c · 学19楼 · 架空口过梁收边"
PATCH_GROUP="B012 · 整跨清理孤立窗框"
OLD_PATCH_GROUP="B012 · 架空跨原假窗"
WALLS={"西":(8,(169.362,280.705),(168.959,300.055),1),
       "东":(6,(206.849,281.572),(206.445,300.833),-1)}
STRIP="B012 · 架空 {} · 连续浅色檐线"

def batch_key(o):
    return o.name.rsplit(".",1)[0] if o.name.rsplit(".",1)[-1].isdigit() else o.name

def blocks(o):
    adjacent=[[] for _ in o.data.vertices]
    for e in o.data.edges:
        a,b=e.vertices;adjacent[a].append(b);adjacent[b].append(a)
    coords=[o.matrix_world@v.co for v in o.data.vertices]
    pending=set(range(len(coords)))
    while pending:
        v=pending.pop(); ids=[v];queue=[v]
        while queue:
            for t in adjacent[queue.pop()]:
                if t in pending:pending.remove(t);ids.append(t);queue.append(t)
        yield ids,tuple((min(axis),max(axis)) for axis in zip(*(coords[i] for i in ids)))

def is_masked(o,ids,group_name):
    if not (g:=o.vertex_groups.get(group_name)):return False
    return any(w.group==g.index and w.weight>.5 for w in o.data.vertices[ids[0]].groups)

def orphan_blocks(side):
    collection=bpy.data.collections[f"B012 · 南庭外观板块 {WALLS[side][0]}"]
    glass={}
    for ob in collection.objects:
        n=batch_key(ob)
        if ob.type!='MESH' or not n.endswith(" · 玻璃"):continue
        for ids,(_,y,z) in blocks(ob):
            if is_masked(ob,ids,OLD_PATCH_GROUP):
                glass.setdefault(n.rsplit(" · ",1)[0],[]).append((y,z))
    for ob in collection.objects:
        n=batch_key(ob)
        if ob.type!='MESH' or not n.endswith((" · 竖框"," · 横框")):continue
        spans=glass.get(n.rsplit(" · ",1)[0],())
        for ids,(_,y,z) in blocks(ob):
            if is_masked(ob,ids,OLD_PATCH_GROUP):continue
            if any(m[0]-.078<=y[0]<=y[1]<=m[1]+.078 and h[0]-.110<=z[0]<=z[1]<=h[1]+.110
                   for m,h in spans):
                yield ob,ids,z

def profile(side):
    _,a,b,sign=WALLS[side]
    y0,y1=SIDES[side][2:4]
    return y0-.17,y1+.17,TOP[side]+(.33 if side=='西' else .22),a,b,sign

def make_strip(col,side,root,material):
    y0,y1,z,a,b,sign=profile(side)
    # Native wall front is ~0.09 m proud of archive, so the thin profile
    # keys into the old warm wall instead of hanging visibly in front.
    def at(y,d,h):
        x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
        return (x+d*sign,y,h)
    v=[at(y,d,h) for h in (z-.024,z+.024) for y,d in ((y0,.072),(y0,.113),(y1,.113),(y1,.072))]
    f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    if sign<0:f=[tuple(reversed(q)) for q in f]
    mesh=bpy.data.meshes.new(STRIP.format(side));mesh.from_pydata(v,[],f);mesh.update()
    mesh.materials.append(material)
    ob=bpy.data.objects.new(mesh.name,mesh);col.objects.link(ob);attach(ob,root)
    return ob

def apply_dorm19_lintels(scene,parent,data=None):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("过梁收边已存在")
    scene.view_layers[0].update()
    root=root_of(scene)
    col=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(col)
    col["证据"]="076/6664842 l 与 f：方柱顶过梁暖橙，浅线连续。不修改建筑层数、开口、柱网。"
    col["估设"]="细线的尺寸仅视觉近似。遮罩按已移除的原玻璃所属完整窗框计算。"
    for side in SIDES:
        matches={}
        for ob,ids,_ in orphan_blocks(side):matches.setdefault(ob,[]).extend(ids)
        assert matches,side
        for ob,ids in matches.items():
            group=ob.vertex_groups.new(name=PATCH_GROUP);group.add(ids,1.0,"REPLACE")
            m=ob.modifiers.new(PATCH_GROUP,"MASK");m.vertex_group=group.name;m.invert_vertex_group=True
        col[f"{side}侧孤立窗框块数"]=sum(len(ids)//8 for ids in matches.values())
        make_strip(col,side,root,bpy.data.materials["学19 浅色水平带"])
    return col

def check_dorm19_lintels(scene,data=None):
    view=scene.view_layers[0];view.update()
    deps=view.depsgraph
    control=check_dorm19_arcades(scene,data)
    col=bpy.data.collections[SCOPE]
    passes=0; full_windows=0; side_total={}
    for side in SIDES:
        target=col.objects[STRIP.format(side)]
        bvh=_surface(target,deps)
        y0,y1,z,a,b,sign=profile(side)
        for i in range(21):
            y=y0+.06+(y1-y0-.12)*i/20
            x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
            assert bvh.ray_cast((x+.29*sign,y,z),(-sign,0,0),.24)[0] is not None,(side,y)
            passes+=1
        q={}
        for ob,ids,_ in orphan_blocks(side):
            assert is_masked(ob,ids,PATCH_GROUP)
            q[ob]=q.get(ob,0)+len(ids)//8
        side_total[side]=sum(q.values())
        assert side_total[side]==col[f"{side}侧孤立窗框块数"]
        scene_layer=scene.view_layers[0]
        # A full undisturbed tier above the lintel remains in the old frame/glass groups.
        side_glass=bpy.data.collections[f"B012 · 南庭外观板块 {WALLS[side][0]}"]
        for ob in list(side_glass.objects):
            if not batch_key(ob).startswith("凹庭白框封窗 · 玻璃"): continue
            face_bvh=_surface(ob,scene_layer.depsgraph)
            for ids,(x,y,z) in blocks(ob):
                if 6.8<z[0]<7.4 and y[1]>y0 and y[0]<y1:
                    mid=Vector(tuple((lo+hi)/2 for lo,hi in (x,y,z)))
                    assert face_bvh.ray_cast(mid+Vector((sign*.8,0,0)),(-sign,0,0),.9)[0] is not None
                    full_windows+=1
    assert passes==42 and full_windows>=4
    return dict(root_portals=control["bidirectional_clear_rays"],continuous_line_passes=passes,
                orphan_frame_blocks_hidden=side_total,upper_glass_panes_retained=full_windows)
