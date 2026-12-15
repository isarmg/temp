"""B015 ginkgo planting cohorts: NE six and historic NW two; not a live-tree survey."""
from __future__ import annotations
import bpy, math, random
from mathutils import Vector
from build_blender import in_ring
from build_east_gate import Batches, noise_mat
from refine_east_tree_crowns import _instances, make_leaf_bundle

SCOPE="学10楼 · 东北西北银杏分区"
PREVIOUS="学10楼 · 北侧六株银杏（估设）"
PARENT_SOURCE="https://www.cugb.edu.cn/jdxw/42595.jhtml"
OTHER_SOURCES=("https://www.cugb.edu.cn/xynews/43760.jhtml","https://www.cugb.edu.cn/xynews/45983.jhtml",
 "https://bm.cugb.edu.cn/info/upload/resources/file/2023/11/09/234375.pdf#page=4")
ARCHIVE="B015"
WAY="w244249226"
# The two side groups are explicit in the April 2022 report. These plan
# references fit the modeled narrow verges; the pictures carry no surveyed XY.
NE=tuple((x,151.05+i*.115,h) for i,(x,h) in enumerate(
    ((5.62,5.89),(10.51,6.27),(15.39,5.21),(20.28,5.79),(25.12,6.15),(30.01,5.47))))
NW=((-90.81,149.05,6.10),(-85.89,149.21,6.27))
LOCATIONS=NE+NW
VIEW=("学10楼东北侧 · 有据记载的六株银杏",(19.7,162.5,2.55),(18.0,150.7,3),21)

def assert_clear(data):
    row,=[b for b in data["buildings"] if b["archive_code"]==ARCHIVE and b["key"]==WAY]
    assert row['name']=="学10楼"
    scope=data["scope"]
    obstacles=[r["polygon"] for k in ("buildings","road_surfaces") for r in data[k]]
    tests=0
    for x,y,_ in LOCATIONS:
        assert x>scope["boundary_x_at_y_zero_m"]+scope["x_per_y_slope"]*y+2.3
        for i in range(33):
            a=2*math.pi*i/32
            p=(x+1.41*math.cos(a),y+1.41*math.sin(a)) if i<32 else (x,y)
            assert not any(in_ring(*p,s[0]) and not any(in_ring(*p,h) for h in s[1:]) for s in obstacles),(x,y,p)
            tests+=1
    return tests

def apply_b015_ginkgo(scene,parent,data):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("学10楼银杏已经存在")
    assert_clear(data)
    if previous:=bpy.data.collections.get(PREVIOUS):
        # Reopening an already-built v36: replace the temporary representative row,
        # without deleting any prior source geometry. Clean rebuild has no old row.
        view=scene.view_layers[0]
        for o in list(previous.all_objects):
            o.hide_render=True;o.hide_set(True,view_layer=view)
        previous["替代说明"]="被东北六株和西北旧补种两株的分区校正替代；关闭这两组可恢复旧估布。"
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    lib=bpy.data.collections.new("北五楼银杏叶母版（仅供实例）")
    lib.use_fake_user=True
    mat=[
        noise_mat("学10银杏 · "+str(i),aa,bb,.82,5,173,.001)
        for i,(aa,bb) in enumerate((("3a5430","7a933f"),("59682f","9cab56"),
                                   ("657532","afbc60"),("425837","86a150")))]
    bark=bpy.data.materials.get("浅沟棕灰树皮") or bpy.data.materials["东门粗沟树皮"]
    prototypes=[make_leaf_bundle("北五楼 · 扇叶带浅缺刻 "+str(i),mat,lib,344+i*37,"fan")
                for i in range(3)]
    plants=[[],[],[]]
    s=scene.view_layers[0];s.update()
    ground=bpy.context.evaluated_depsgraph_get()
    earth=scene.objects["OSM 校园地表"]
    from refine_dorm19_arcades import _surface
    floor=_surface(earth,ground)
    c["报告"]=PARENT_SOURCE
    c["其余报告和楼名核对"]="\n".join(OTHER_SOURCES)
    c["精度边界"]="2022同篇分开记录东北新植6株和早年西北补植2株。2023同六不另加；2024两个地点合计2株，不另加。两组是植树事件的代表布置，不作当前存活树普查，株高/坐标仅为避路估设。"
    c["模型分区计数"]=(len(NE),len(NW))
    c["几何说明"]="原生扇叶母版、独立树干与短枝，不改原路、草或墙；季节颜色近夏绿。"
    tube=Batches(c)
    for i,(x,y,h) in enumerate(LOCATIONS):
        r=random.Random(244249226+i*3853)
        hit=floor.ray_cast((x,y,.20),(0,0,-1),.42)[0]
        assert hit is not None,(x,y)
        ground_z=hit.z-.015
        p0=Vector((x,y,ground_z))
        drift=Vector((r.uniform(-.19,.16),r.uniform(-.17,.20),0))
        keys=[p0+drift*(t**1.3)+Vector((0,0,h*t)) for t in (0,.27,.58,.79,1.0)]
        radii=(.118,.089,.057,.029,.006)
        def leaves(q,scale,angle):
            d=math.hypot(q.x-x,q.y-y)
            if d>1.35:
                q.x=x+(q.x-x)*(1.35/d);q.y=y+(q.y-y)*(1.35/d)
            leaf_scale=scale*r.uniform(.71,1.34)
            plants[r.randrange(len(plants))].append((q,(leaf_scale,leaf_scale*.88,leaf_scale*.71),
                  (r.uniform(-.56,.55),r.uniform(-.46,.51),angle+r.uniform(-.8,.80))))
        for k,(a,b) in enumerate(zip(keys,keys[1:])):
            tube.tube("学10银杏 · 原生树干",bark,a,b,radii[k],radii[k+1],9)
        for k in range(14):
            t=.35+.042*k;angle=(k*2.39996+i*.82)

            p0=Vector((x,y,ground_z))+drift*t+Vector((0,0,h*t))
            d=Vector((math.cos(angle),math.sin(angle),.65+.29*r.random())).normalized()
            L=(.78+.60*r.random())*(1-.32*abs(k-6)/7)
            p1=p0+d*L*.54
            p2=p1+(d+Vector((0,0,r.uniform(.12,.33)))).normalized()*L*.49
            tube.tube("学10银杏 · 向上弯曲的可编辑枝",bark,p0,p1,.041,.020,7)
            tube.tube("学10银杏 · 向上弯曲的可编辑枝",bark,p1,p2,.020,.006,6)
            for k0 in range(8):
                q=p1.lerp(p2,r.uniform(-.28,1.25))+Vector((r.uniform(-.26,.26),r.uniform(-.25,.25),r.uniform(-.18,.31)))
                leaves(q,.34+.13*r.random(),angle)
        for k in range(14):
            v=keys[-2].lerp(keys[-1],r.uniform(.08,1.07))+Vector((r.uniform(-.35,.35),r.uniform(-.35,.35),r.uniform(-.22,.16)))
            leaves(v,.29+.11*r.random(),k*2.39)
    tube.flush()
    for i,(f,p) in enumerate(zip(prototypes,plants)):
        _instances("学10银杏 · 原生扇叶实例 "+str(i+1),p,f,c)
    return c

def check_b015_ginkgo(scene,data):
    c=bpy.data.collections[SCOPE]
    assert len(c.objects)==5 and all(o.type=="MESH" for o in c.objects)
    v=scene.view_layers[0];v.update()
    stems,=[o for o in c.objects if o.name.startswith("学10银杏 · 原生树干")]
    previous=bpy.data.collections.get(PREVIOUS)
    if previous:
        assert all(o.hide_render and o.hide_get(view_layer=v) for o in previous.all_objects)
    from refine_dorm19_arcades import _surface
    bs=_surface(stems,v.depsgraph)
    earth=_surface(scene.objects["OSM 校园地表"],v.depsgraph)
    for x,y,h in LOCATIONS:
        hit=earth.ray_cast((x,y,.10),(0,0,-1),.21)[0]
        foot=bs.ray_cast((x,y,hit.z-.10),(0,0,1),.14)[0]
        assert foot is not None and foot.z<hit.z
    rows=[o for o in c.objects if "原生扇叶实例" in o.name]
    expected=sum(len(o.data.vertices) for o in rows)
    names={o.name for o in rows}
    actual=sum(1 for i in v.depsgraph.object_instances if i.is_instance and i.parent and i.parent.original.name in names)
    assert actual==expected and expected>600
    return dict(documented_planting_NE=6,documented_earlier_planting_NW=2,planting_layout_mode="estimated, not current live-tree census",
                foliage_instances=expected,fans=3,geographic_clearance_probes=assert_clear(data))
