"""Senyuan garden: two interpretable summer ginkgos on existing tree anchors."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_zhongbei_ginkgos import shape_tree,sectors_number
from refine_dongxu_sward import signed_clearance

SEN="森园 · 原树位银杏示意"
TURF="小花园 · 原边界草皮"
DOC="https://www.cugb.edu.cn/xynews/43236.jhtml"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
# Former generic tree numbers only, NOT official tree numbers or a tree census.
PLAN={42:7.62,48:8.81}
LOOKS=(("senyuan-south",(324.0,169.0,2.03),(317.3,179.2,4.6),28),
       ("senyuan-fans",(319.9,174.0,5.00),(316.3,176.8,5.6),45))
def ring(scene):
    o=scene.objects[TURF]
    poly=[o.matrix_world@v.co for v in o.data.vertices]
    assert len(poly)==4 and all(abs(p.z-.024)<1e-5 for p in poly)
    return [(p.x,p.y) for p in poly]

def _anchor(scene,i):
    old=[scene.objects[f"{kind} {i:03d}"] for kind in ("树干","树冠")]
    a,b=old
    assert len(a.data.vertices)==14 and len(b.data.vertices)==42 and b["source"]=="概念绿化"
    v=a.matrix_world@Vector((0,0,min(pt.co.z for pt in a.data.vertices)))
    assert (v.xy-b.matrix_world.translation.xy).length<.0002 and abs(v.z)<1e-5
    v.z=.024
    assert signed_clearance(v.x,v.y,ring(scene))>4.4
    return old,v

def apply_senyuan_ginkgos(scene,parent=None,data=None):
    if SEN in bpy.data.collections:raise ValueError("森园银杏已加入")
    view=scene.view_layers[0];view.update()
    c=bpy.data.collections.new(SEN);(parent or scene.collection).children.link(c)
    c["园内物种依据"]=DOC+" · 森园段明确提到秋季银杏"
    c["园址判读"]=PANO+" 012/6664906 b 可读森园牌，沿 011—013 教4以北、教13以南；064 则明确向东指淼园。"
    c["精度边界"]="对 w437731466 原有两株概念树做代表性替换，按同一季节做夏绿扇叶。不证明照片中某一棵是银杏，不是两株实地计数，不重用中北门树位。"
    mats=[bpy.data.materials[f"中北银杏 · {s}"] for s in ("灰褐纵纹木皮","淡灰涂白树脚")]
    leaves=[bpy.data.materials[f"中北银杏 · 夏季扇叶 {i}"] for i in range(1,5)]
    for i,h in PLAN.items():
        old,foot=_anchor(scene,i)
        name=f"森园 · 示意银杏 {i:03d}"
        ob=bpy.data.objects.new(name,None);c.objects.link(ob);ob.location=foot
        ob["物种"]="银杏 Ginkgo biloba";ob["原树位"]=i;ob["证据单位"]="园区级，株数和尺寸按场景拟合"
        wood,leaf=shape_tree(h,6664906+i*23,i==48)
        wood.object(name+" · 主干及侧枝",c,ob,mats)
        canopy=leaf.object(name+" · 缺刻扇叶",c,ob,leaves)
        canopy["扇叶数"]=sectors_number()
        for o in old:
            o.hide_render=True;o.hide_set(True,view_layer=view)
    view.update()
    return c

def check_senyuan_ginkgos(scene,data=None):
    c=bpy.data.collections[SEN];v=scene.view_layers[0];v.update()
    assert len(c.objects)==6
    polygon=ring(scene);n=0;dist=1e3
    ground=scene.objects[TURF]
    turf=BVHTree.FromPolygons([ground.matrix_world@p.co for p in ground.data.vertices],
                              [tuple(p.vertices) for p in ground.data.polygons])
    for root in (o for o in c.objects if o.type=="EMPTY"):
        i=root["原树位"];old,foot=_anchor(scene,i)
        assert (foot-root.matrix_world.translation).length<.0001
        assert all(o.hide_render and o.hide_get(view_layer=v) for o in old)
        assert len(root.children)==2
        leaf,=[o for o in root.children if "扇叶" in o.name]
        trunk,=[o for o in root.children if "主干" in o.name]
        assert len(leaf.data.vertices)==15*sectors_number()
        assert len(leaf.data.polygons)==14*sectors_number()
        for k in range(0,len(leaf.data.vertices),15*29):
            p=[j.co for j in leaf.data.vertices[k:k+15]]
            assert (p[7]-p[0]).length<min((p[j]-p[0]).length for j in (5,9))
            n+=1
        hit=turf.ray_cast(foot+Vector((0,0,.20)),(0,0,-1),.5)[0]
        assert hit and abs(hit.z-foot.z)<.0001
        assert min(p.co.z for p in trunk.data.vertices)<-.03
        for obj in root.children:
            assert not obj.hide_render and not obj.hide_get(view_layer=v)
            for q in obj.data.vertices:
                p=obj.matrix_world@q.co
                dist=min(dist,signed_clearance(p.x,p.y,polygon))
    assert dist>1.25
    for i in set(range(41,61))-PLAN.keys():
        for key in ("树干","树冠"):
            o=scene.objects[f"{key} {i:03d}"]
            assert not o.hide_render and not o.hide_get(view_layer=v)
    return dict(reused_tree_sites=len(PLAN),sampled_leaf_notches=n,
                native_summer_fan_leaves=len(PLAN)*sectors_number(),
                min_turf_edge_m=round(dist,3),same_garden_other_basic_sites=18)
