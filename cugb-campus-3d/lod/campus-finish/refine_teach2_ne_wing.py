"""B009 north-facing east head (edge i3): only the independently photographed low register."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import bpy
from mathutils import Vector
from refine_teaching_east import Edge
from build_east_gate import Batches, noise_mat
from check_teach2_north import bvh

SCOPE = "B009 · 东短翼朝北勒脚和低窗"
MARK = "B009东短翼朝北底段实证"
LOW_WINDOWS = (6.45, 9.20, 12.05)
WINDOW_Z = 2.42
OPEN_W, OPEN_H = 1.66, 1.24

def edge(data):
    row = next(b for b in data["buildings"] if b["archive_code"]=="B009")
    assert row["key"]=="w171762556"
    ring = row["polygon"][0]
    e = Edge(ring[3], ring[4], 1)
    assert 16.1 < e.l < 16.3 and e.ny > .99
    return e

def apply_teach2_ne_wing(scene, parent, data):
    root, = (o for o in scene.objects if o.get("档案编号")=="B009")
    assert root["地图ID"]=="w171762556" and SCOPE not in bpy.data.collections
    e = edge(data)
    grp = bpy.data.collections.new(SCOPE)
    parent.children.link(grp)
    grp["参照"] = "067 / 6664851 / 63820786 b；065 / 6664853 / 63820784 r"
    grp["边界"] = "仅 i3 低窗、暖红墙基、灰石勒脚及浅色腰带。落位为比例估配；树遮窗、上部、回墙及任何门洞均不补。"
    m = {}
    for k, pair in {
        "gray":("414b4a","606769"), "red":("844c43","a36557"),
        "belt":("afa999","cecaba"), "shadow":("292b28","383e3a"),
        "glass":("314950","435d65"), "frame":("272f2d","3c4845"),
    }.items():
        m[k] = noise_mat("教2东翼北 · "+k,*pair,.29 if k=="glass" else .81,9,145,.002)
    g = Batches(grp)
    def box(label, key, x, d, z, w, dep, h):
        e.box(g,"教2东翼北 · "+label,m[key],x,d,z,w,dep,h)
    w = e.l-.24
    box("灰石勒脚","gray",e.l/2,.1175,.675,w,.25,1.35)
    floor, cap = 1.35, 3.38
    zlo, zhi = WINDOW_Z-OPEN_H/2, WINDOW_Z+OPEN_H/2
    for z0,z1 in ((floor,zlo),(zhi,cap)):
        box("暖红首层墙基","red",e.l/2,.093,(z0+z1)/2,w,.214,z1-z0)
    west = .12
    for east in (*[u-OPEN_W/2 for u in LOW_WINDOWS], e.l-.12):
        box("暖红首层墙基","red",(west+east)/2,.093,WINDOW_Z,east-west,.214,OPEN_H)
        west = east+OPEN_W
    box("浅色腰带","belt",e.l/2,.171,3.608,w,.358,.46)
    for n,u in enumerate(LOW_WINDOWS,1):
        k=f"低窗{n} · "
        box(k+"暗底","shadow",u,.097,WINDOW_Z,OPEN_W,.069,OPEN_H)
        box(k+"灰蓝玻璃","glass",u,.146,WINDOW_Z,1.55,.037,1.14)
        for x in (-.78,0,.78):
            box(k+"竖梃","frame",u+x,.178,WINDOW_Z,.041,.043,1.17)
        for z in (-.59,.59):
            box(k+"横梃","frame",u,.178,WINDOW_Z+z,1.61,.043,.046)
    bpy.context.view_layer.update()
    inv = root.matrix_world.inverted()
    for ob in g.flush():
        tr=ob.matrix_world.copy()
        ob.parent=root
        ob.matrix_parent_inverse=inv
        ob.matrix_world=tr
        ob[MARK]=True
    return grp

def check_teach2_ne_wing(scene, data):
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
            hit,ob=new(e.p(u+dx,1,WINDOW_Z),-n)
            assert ob and k in ob.name,(u,dx,ob)
            if dx:
                dist=(hit-Vector(e.p(u+dx,0,WINDOW_Z))).dot(n)
                assert .163 < dist < .166,(u,dist)
                rim,rim_ob=new(e.p(u+OPEN_W/2+.08,1,WINDOW_Z),-n)
                assert rim_ob and "暖红首层墙基" in rim_ob.name
                behind=(rim-Vector(e.p(u+OPEN_W/2+.08,0,WINDOW_Z))).dot(n)-dist
                assert .034 < behind < .037,(u,behind)
            _,near=visible(e.p(u+dx,1,WINDOW_Z),-n)
            assert near==ob,(u,dx,near,ob)
        p,ob=old(e.p(u,1,WINDOW_Z),-n)
        assert ob==root and abs((p-Vector(e.p(u,0,WINDOW_Z))).dot(n))<.02
    for u in (1,5.1,11.2,14.8):
        for z,k in ((.7,"灰石勒脚"),(3.635,"浅色腰带")):
            _,ob=new(e.p(u,1,z),-n)
            assert ob and k in ob.name,(u,z,ob)
    for u in (1.50, 3.50, 14.55):
        _,ob=visible(e.p(u,1,WINDOW_Z),-n)
        assert ob and ob.get(MARK) and "暖红首层墙基" in ob.name,(u,ob)
    for u,z in ((-.02,2.4),(e.l+.02,2.4),(5,5),(7.5,12)):
        _,ob=new(e.p(u,1,z),-n)
        assert ob is None,(u,z,ob)
    return {"editable_meshes":len(grp.objects),"windows":3,
            "glass_and_frame_rays":6,"receiver_rays":3,"belt_and_plinth_rays":8,"blank_wall_rays":3,"reveal_depth_rays":3,
            "outside_rays":4,"edge_length_m":round(e.l,2)}

if __name__ == "__main__":
    import argparse
    import gzip
    import json
    parser=argparse.ArgumentParser()
    parser.add_argument("--layers", required=True)
    parser.add_argument("--out")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    with gzip.open(args.layers,"rt",encoding="utf-8") as file:
        data=json.load(file)
    root, = (o for o in bpy.data.objects if o.get("档案编号")=="B009")
    scene, = (sc for sc in bpy.data.scenes if sc.objects.get(root.name))
    if args.out:
        parent, = (grp for grp in bpy.data.collections if any(col.name.startswith("B009 · 西短翼朝北") for col in grp.children))
        apply_teach2_ne_wing(scene,parent,data)
        bpy.ops.wm.save_as_mainfile(filepath=args.out)
    print("B009_NE_WING",json.dumps(check_teach2_ne_wing(scene,data),ensure_ascii=False))
