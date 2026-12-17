"""B009 north-facing west head (edge i11): only the independently photographed low register."""
import bpy
from mathutils import Vector
from refine_teaching_east import Edge
from build_east_gate import Batches, noise_mat
from check_teach2_north import bvh

SCOPE = "B009 · 西短翼朝北勒脚和低窗"
MARK = "B009西短翼朝北底段实证"
LOW_WINDOWS = (2.10, 4.72, 7.34)
WINDOW_Z = 2.42

def edge(data):
    row = next(b for b in data["buildings"] if b["archive_code"]=="B009")
    assert row["key"]=="w171762556"
    ring = row["polygon"][0]
    e = Edge(ring[11], ring[0], 1)
    assert 15.2 < e.l < 15.4 and e.ny > .99
    return e

def apply_teach2_nw_wing(scene, parent, data):
    root, = (o for o in scene.objects if o.get("档案编号")=="B009")
    assert root["地图ID"]=="w171762556" and SCOPE not in bpy.data.collections
    e = edge(data)
    grp = bpy.data.collections.new(SCOPE)
    parent.children.link(grp)
    grp["参照"] = "068 / 6664850 / 63820787 b；校建处 212400.jpg；066 / 6664852 / 63820785 l 仅复核位置"
    grp["边界"] = "仅 i11 低窗、暖红墙基、灰石勒脚及浅色腰带。落位为比例估配；树遮窗、上部、回墙及任何门洞均不补。"
    m = {}
    for k, pair in {
        "gray":("414b4a","606769"), "red":("844c43","a36557"),
        "belt":("afa999","cecaba"), "shadow":("292b28","383e3a"),
        "glass":("314950","435d65"), "frame":("272f2d","3c4845"),
    }.items():
        m[k] = noise_mat("教2西翼北 · "+k,*pair,.29 if k=="glass" else .81,9,145,.002)
    g = Batches(grp)
    def box(label, key, x, d, z, w, dep, h):
        e.box(g,"教2西翼北 · "+label,m[key],x,d,z,w,dep,h)
    w = e.l-.30
    box("灰石勒脚","gray",e.l/2,.073,.65,w,.171,1.33)
    box("暖红首层墙基","red",e.l/2,.066,2.40,w,.152,2.18)
    box("浅色腰带","belt",e.l/2,.123,3.635,w,.24,.32)
    for n,u in enumerate(LOW_WINDOWS,1):
        k=f"低窗{n} · "
        box(k+"暗底","shadow",u,.155,WINDOW_Z,1.56,.069,1.21)
        box(k+"灰蓝玻璃","glass",u,.195,WINDOW_Z,1.45,.037,1.11)
        for x in (-.73,0,.73):
            box(k+"竖梃","frame",u+x,.221,WINDOW_Z,.041,.043,1.17)
        for z in (-.57,.57):
            box(k+"横梃","frame",u,.221,WINDOW_Z+z,1.52,.043,.046)
    bpy.context.view_layer.update()
    inv = root.matrix_world.inverted()
    for ob in g.flush():
        tr=ob.matrix_world.copy()
        ob.parent=root
        ob.matrix_parent_inverse=inv
        ob.matrix_world=tr
        ob[MARK]=True
    return grp

def check_teach2_nw_wing(scene, data):
    root, = (o for o in scene.objects if o.get("档案编号")=="B009")
    grp=bpy.data.collections[SCOPE]
    e=edge(data)
    n=Vector((e.nx,e.ny,0))
    assert len(grp.objects)==15
    assert all(o.parent==root and o.type=="MESH" and o.get(MARK) and not o.hide_render for o in grp.objects)
    old=bvh([root])
    new=bvh(grp.objects)
    visible=bvh([root]+[o for o in root.children_recursive if o.type=="MESH" and not o.hide_render and not o.hide_viewport])
    for u in LOW_WINDOWS:
        for dx,k in ((-.3,"灰蓝玻璃"),(0,"竖梃")):
            _,ob=new(e.p(u+dx,1,WINDOW_Z),-n)
            assert ob and k in ob.name,(u,dx,ob)
            _,near=visible(e.p(u+dx,1,WINDOW_Z),-n)
            assert near==ob,(u,dx,near,ob)
        p,ob=old(e.p(u,1,WINDOW_Z),-n)
        assert ob==root and abs((p-Vector(e.p(u,0,WINDOW_Z))).dot(n))<.02
    for u in (1,5.8,12,14.3):
        for z,k in ((.7,"灰石勒脚"),(3.635,"浅色腰带")):
            _,ob=new(e.p(u,1,z),-n)
            assert ob and k in ob.name,(u,z,ob)
    for u,z in ((-.02,2.4),(e.l+.02,2.4),(5,5),(7.5,12)):
        _,ob=new(e.p(u,1,z),-n)
        assert ob is None,(u,z,ob)
    return {"editable_meshes":len(grp.objects),"windows":3,
            "glass_and_frame_rays":6,"receiver_rays":3,"belt_and_plinth_rays":8,
            "outside_rays":4,"edge_length_m":round(e.l,2)}
